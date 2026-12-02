"""Split a soundtrack into a REPEATING part (the music loop) and a NON-REPEATING part (sound effects, risers, fills).

    python separate.py <video-or-audio> <outdir> <name> [k=12] [mindist_s=0.4]

REPET-SIM (Rafii & Pardo 2012): every analysis frame is compared with every other; the median of its k most similar
frames (at least mindist apart) models what repeats there. Loop-based music repeats bar after bar, so it is kept in the
model; one-off sounds are not, so they fall into the remainder. Writes <name>_music.wav, <name>_sfx.wav and
<name>_sep.json (energy shares, sfx energy per 100 ms). Fills, risers, intros and edits in the music land in "sfx" too:
read the sfx stem as "everything that does not repeat"."""
import sys, os, json, subprocess, warnings, numpy as np
warnings.filterwarnings('ignore')   # numpy+Accelerate prints spurious matmul overflow warnings on macOS; results are checked below
from scipy import signal as sg
import scipy.io.wavfile as wv

SR = 48000; N = 4096; HOP = 1024


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def separate(x, k=8, mindist=.3):
    _, _, Z = sg.stft(x.T, SR, nperseg=N, noverlap=N - HOP)          # (2, F, T)
    V = np.abs(Z).mean(0)                                                # mono magnitude for the model
    f = np.fft.rfftfreq(N, 1 / SR); e = np.geomspace(30, 16000, 129)
    Wl = np.stack([((f >= e[i]) & (f < e[i + 1])).astype(np.float32) for i in range(128)]); Wl[Wl.sum(1) == 0, np.argmin(np.abs(f - 30))] = 1
    feat = np.log1p(1e3 * (Wl @ V)); feat = feat / (np.linalg.norm(feat, axis=0, keepdims=True) + 1e-9)
    assert np.isfinite(feat).all(); Sim = feat.T @ feat; T = Sim.shape[0]; d = max(1, int(mindist * SR / HOP))
    Wm = np.empty_like(V)
    for j in range(T):
        row = Sim[j].copy(); row[max(0, j - d):j + d + 1] = -1
        pk, _ = sg.find_peaks(row, distance=d)
        nb = pk[np.argsort(row[pk])[::-1][:k]] if len(pk) else np.array([j])
        nb = np.r_[j, nb]
        Wm[:, j] = np.median(V[:, nb], axis=1)
    Wm = np.minimum(Wm, V); M = Wm / (V + 1e-12)
    _, music = sg.istft(Z * M[None], SR, nperseg=N, noverlap=N - HOP); _, sfx = sg.istft(Z * (1 - M)[None], SR, nperseg=N, noverlap=N - HOP)
    n = len(x); return music.T[:n], sfx.T[:n]


if __name__ == '__main__':
    src, out, name = sys.argv[1:4]; k = int(sys.argv[4]) if len(sys.argv) > 4 else 8; md = float(sys.argv[5]) if len(sys.argv) > 5 else .3   # best on our film's true stems
    os.makedirs(out, exist_ok=True); x = load(src); mu, fx = separate(x, k, md)
    wv.write(f'{out}/{name}_music.wav', SR, mu.astype(np.float32)); wv.write(f'{out}/{name}_sfx.wav', SR, fx.astype(np.float32))
    e = lambda s: float((s ** 2).sum()); w = SR // 10
    env = lambda s: [round(float(10 * np.log10((s[i:i + w] ** 2).mean() + 1e-12)), 1) for i in range(0, len(s) - w, w)]
    info = dict(name=name, sfx_energy_share=round(e(fx) / (e(fx) + e(mu)), 3), music_rms_db=round(10 * np.log10(e(mu) / len(mu) + 1e-12), 1),
                sfx_rms_db=round(10 * np.log10(e(fx) / len(fx) + 1e-12), 1), sfx_env_db_100ms=env(fx.mean(1)), music_env_db_100ms=env(mu.mean(1)))
    json.dump(info, open(f'{out}/{name}_sep.json', 'w'))
    print(name, 'sfx share of energy', info['sfx_energy_share'], '| music rms', info['music_rms_db'], 'dB | sfx rms', info['sfx_rms_db'], 'dB')
