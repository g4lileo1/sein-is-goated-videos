"""How the music is built, measured from the separated music stem (and how loud and what kind the effects are).

    python music_profile.py <an.json> <music_stem.wav> <sfx_stem.wav> <out.json>

Reports, using the beat grid from av_analyze.py:
  drum_grid    16 steps per bar for kick (30-120 Hz), snare/clap (1.5-5 kHz) and hats (7-16 kHz): average onset strength
               at each 16th, as a text bar ('#' strong, '=', '-', '.', ' ' none) plus numbers
  bass         sub (30-90 Hz) level folded over one beat: pump depth in dB (side-chain) and whether the sub is sustained
  bars         per bar: loudness, band balance, chord (triad match on chroma), bass note
  sfx          confident effects (non-repeating energy dominates and jumps): time, pitch/note if tonal, centroid,
               length, pitch sweep, pan, level above the music
Times are seconds in the video."""
import sys, json, numpy as np, scipy.io.wavfile as wv
from scipy import signal as sg
import warnings; warnings.filterwarnings('ignore')

N_ = 'C C# D D# E F F# G G# A A# B'.split()


def rd(p):
    sr, x = wv.read(p); x = x.astype(np.float64)
    return sr, (x if x.ndim == 2 else np.stack([x, x], 1))


def bandenv(P, f, lo, hi):
    return 10 * np.log10(P[(f >= lo) & (f < hi)].sum(0) + 1e-12)


def main(anp, mup, sfp, outp):
    an = json.load(open(anp)); sr, mu = rd(mup); _, fx = rd(sfp); n = min(len(mu), len(fx)); mu, fx = mu[:n], fx[:n]
    m = mu.mean(1); hop = 240; fps = sr / hop
    f, t, Z = sg.stft(m, sr, nperseg=2048, noverlap=2048 - hop); P = np.abs(Z) ** 2
    bpm = an['tempo']['bpm']; B = 60 / bpm; ph = an['tempo']['first_beat_s']; bp = an['tempo']['bar_phase']; dur = n / sr
    bar0 = ph + bp * B
    while bar0 - 4 * B > -B: bar0 -= 4 * B
    bars = np.arange(bar0, dur - 4 * B * .5, 4 * B)
    on = lambda env: np.r_[0, np.maximum(0, np.diff(env))]
    lanes = {'kick': on(bandenv(P, f, 30, 120)), 'snare': on(bandenv(P, f, 1500, 5000)), 'hats': on(bandenv(P, f, 7000, 16000))}
    grid = {}
    for k, e in lanes.items():
        v = np.zeros(16); c = np.zeros(16)
        for b0 in bars:
            for s in range(16):
                tt = b0 + s * B / 4; i = int(tt * fps)
                if 2 <= i < len(e) - 4: v[s] += e[i - 2:i + 4].max(); c[s] += 1
        v = v / np.maximum(c, 1); base = np.median(e); v = np.maximum(0, v - base); v = v / (v.max() + 1e-9)
        grid[k] = dict(pattern=''.join('#' if a > .75 else '=' if a > .5 else '-' if a > .3 else '.' if a > .15 else ' ' for a in v), strength=[round(float(a), 2) for a in v])
    # sub-bass pump folded over a beat
    sub = bandenv(P, f, 30, 90); fold = np.zeros(24); cf = np.zeros(24)
    for b in np.arange(ph % B, dur - B, B):
        for j in range(24):
            i = int((b + j * B / 24) * fps)
            if i < len(sub): fold[j] += sub[i]; cf[j] += 1
    fold = fold / np.maximum(cf, 1)
    subdb = sub[sub > sub.max() - 60]
    bass = dict(pump_depth_db=round(float(fold.max() - fold.min()), 1), dip_at_beat_fraction=round(float(np.argmin(fold) / 24), 2),
                sub_level_spread_db=round(float(np.percentile(subdb, 90) - np.percentile(subdb, 10)), 1) if len(subdb) else None,
                sub_share=an['band_energy_share']['sub'], bass_share=an['band_energy_share']['bass'])
    # chords and energy per bar
    f2, t2, Z2 = sg.stft(m, sr, nperseg=8192, noverlap=8192 - 2048); P2 = np.abs(Z2) ** 2; ok = (f2 > 80) & (f2 < 1000); okb = (f2 > 35) & (f2 < 160)
    pc = (np.round(12 * np.log2(f2[ok] / 440) + 9) % 12).astype(int); pcb = (np.round(12 * np.log2(f2[okb] / 440) + 9) % 12).astype(int)
    tmpl = [(N_[r] + q, np.roll(v, r)) for r in range(12) for q, v in (('', np.array([1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0.])), ('m', np.array([1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0.])))]
    xm = an.get('ltas_db_rel_lufs')
    out_bars = []
    for b0 in bars:
        sel = (t2 >= b0) & (t2 < b0 + 4 * B)
        if not sel.any(): continue
        ch = np.array([P2[ok][pc == k][:, sel].sum() for k in range(12)]); ch = ch / (ch.max() + 1e-12)
        sc = sorted(((float(np.dot(ch, v) / np.linalg.norm(v) / (np.linalg.norm(ch) + 1e-12)), nm) for nm, v in tmpl), reverse=True)
        cb = np.array([P2[okb][pcb == k][:, sel].sum() for k in range(12)])
        i0, i1 = int(b0 * sr), int(min(n, (b0 + 4 * B) * sr)); seg = mu[i0:i1]
        out_bars.append(dict(t=round(float(b0), 2), music_rms_db=round(float(10 * np.log10((seg ** 2).mean() + 1e-12)), 1),
                             sfx_rms_db=round(float(10 * np.log10((fx[i0:i1] ** 2).mean() + 1e-12)), 1),
                             chord=sc[0][1], chord_fit=round(sc[0][0], 2), bass_note=N_[int(np.argmax(cb))]))
    # confident effects and their fingerprint
    w = int(.08 * sr); sfx = []
    for e in an['events']:
        if e['rise_db'] < 4: continue
        i = int(e['t'] * sr); a = (fx[i:i + w] ** 2).sum(); b = (mu[i:i + w] ** 2).sum(); p = (fx[max(0, i - w):i] ** 2).sum()
        r = 10 * np.log10((a + 1e-12) / (b + 1e-12)); j = 10 * np.log10((a + 1e-12) / (p + 1e-12))
        if not (r > -3 and j > 3): continue
        seg = fx[i:i + int(.6 * sr)].mean(1); sp = np.abs(np.fft.rfft(seg[:int(.15 * sr)] * np.hanning(len(seg[:int(.15 * sr)])))) ** 2; ff = np.fft.rfftfreq(len(seg[:int(.15 * sr)]), 1 / sr)
        band = (ff > 80) & (ff < 9000); pkf = float(ff[band][np.argmax(sp[band])]); tonal = float(sp[band].max() / (np.median(sp[band]) + 1e-12))
        cen = float((sp * ff).sum() / (sp.sum() + 1e-12))
        env = np.array([(seg[k:k + 480] ** 2).mean() for k in range(0, len(seg) - 480, 480)]); envd = 10 * np.log10(env + 1e-12)
        L_ = next((k for k in range(int(np.argmax(envd)), len(envd)) if envd[k] < envd.max() - 20), len(envd)) * .01
        c1 = []
        for k in range(0, int(.3 * sr) - 2048, 1024):
            s2 = np.abs(np.fft.rfft(seg[k:k + 2048] * np.hanning(2048))) ** 2; f3 = np.fft.rfftfreq(2048, 1 / sr); c1.append((s2 * f3).sum() / (s2.sum() + 1e-12))
        sweep = float(np.polyfit(np.arange(len(c1)), np.log2(np.array(c1) + 1), 1)[0] * len(c1)) if len(c1) > 2 else 0.
        lr = fx[i:i + w]; pan = float(10 * np.log10(((lr[:, 1] ** 2).sum() + 1e-12) / ((lr[:, 0] ** 2).sum() + 1e-12)))
        note = N_[int(round(12 * np.log2(pkf / 440) + 9)) % 12] + str(int((round(12 * np.log2(pkf / 440) + 9) + 48) // 12)) if tonal > 30 else None
        sfx.append(dict(t=e['t'], measured=e['label'], sfx_vs_music_db=round(float(r), 1), jump_db=round(float(j), 1), peak_hz=round(pkf), note=note, tonal_ratio=round(tonal),
                        centroid_hz=round(cen), length_s=round(L_, 2), centroid_sweep_oct=round(sweep, 2), pan_db_R_minus_L=round(pan, 1), on_beat=e['on_beat']))
    res = dict(bpm=bpm, drum_grid=grid, bass=bass, bars=out_bars, confident_sfx=sfx,
               confident_sfx_per_min=round(len(sfx) / dur * 60, 1),
               chord_sequence=' '.join(b['chord'] for b in out_bars), bass_sequence=' '.join(b['bass_note'] for b in out_bars))
    json.dump(res, open(outp, 'w'), indent=1)
    print(f"{an['name']}: {bpm} BPM | kick [{grid['kick']['pattern']}] snare [{grid['snare']['pattern']}] hats [{grid['hats']['pattern']}]")
    print(f"   bass: pump {bass['pump_depth_db']} dB, sub share {bass['sub_share']}, bass share {bass['bass_share']} | chords: {res['chord_sequence']}")
    print(f"   bass notes: {res['bass_sequence']} | confident sfx {len(sfx)} ({res['confident_sfx_per_min']}/min): " + ', '.join(f"{s['t']:.2f}s {s['note'] or str(s['peak_hz'])+'Hz'} {s['length_s']}s" for s in sfx[:10]))


if __name__ == '__main__':
    main(*sys.argv[1:5])
