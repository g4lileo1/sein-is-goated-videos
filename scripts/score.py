"""Score a film: arrange a music take to the picture + synthesize every sound effect (no samples, no bells, no dings).

    python score.py film.py style.json mix.wav

style.json = {"take": "gen/night_1.wav", "bpm": 120, "bar1": 0.405, "root": 146.83,
              "own_drop": null,      # or the take's own drop time (s) if it has a real intro + drop: used as is
              "intro_db": 0}         # trim for the drumless intro (pad-rich takes need -1.5 to -3 dB for the drop to read)
The film module must define FILM (timeline.Film at this bpm; BPM is exported before it is imported) and may define
cues(c, at): place its sounds with c.click(at(scene, u)), c.whoosh(...), ... (see SoundKit). Automatic cues: a sub boom on
frame 1, riser + half-beat gap + impact at the drop, a slam on the claim card (break), a ring-out hit on the end card.

Arrangement: intro = the same take with its drums removed (median-filter harmonic part), high-passed ~120 Hz (no sub before the
drop) and low-passed from 700 Hz opening toward 3 kHz, ~6 dB under | half a beat of silence | DROP: the full take from one of its
bar lines | groove | half a beat of hard stop before the claim card | end card: drums cut, the chord rings (harmonic part + long
reverb) and fades. Takes shorter than the film get their 8-bar phrase from the drop repeated, seams on bar lines.

Layer mode (Mark's way, style.json "arrange": "layers", "stems": dir with Demucs drums/bass/other .wav of the take - make them with
stems.sh): bass and harmony play from frame 1, the DRUMS arrive on the drop scene's first frame (put the drop scene on an action:
a click's release, the logo snapping, the first typed letter), thin on the claim card ("claim_drums_db", default -14), and leave
0.65 s before the end card, which gets one low hit and a fade. Optional "pre_silence": s of near-silence (-30 dB) before the drop
while a logo snaps. The film may script more moves: LAYERS = [(when, layer, db or None, fade_s), ...] with when = seconds or
(scene, u), layer = drums | bass | other | all, None = off (e.g. the stop on "Introducing": (('intro', 0), 'drums', None, .01)).
Voice-over (either mode): "vo": wav path, "vo_at": s (default 0), "vo_db": the bed's level under the voice (default -9). The
bed is set once from the voice's active level and never ducked; arrange it with LAYERS instead."""
import os, sys, json, importlib.util, numpy as np, scipy.io.wavfile as wv, scipy.signal as sg, warnings
from scipy.ndimage import median_filter
warnings.filterwarnings('ignore')
FILMPATH, STYLE, OUT = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
os.environ['BPM'] = str(STYLE['bpm']); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(FILMPATH)))
_sp = importlib.util.spec_from_file_location('film', FILMPATH); FM = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(FM); F = FM.FILM
SR = 48000; DUR = F.DUR; N = int(round(DUR * SR)); B = 60 / STYLE['bpm']; GAP = B / 2; ROOT = STYLE.get('root', 130.81)
T_DROP, T_BRK, T_END = F.T_DROP, F.T_BRK, F.T_END

# ------------------------------------------------------------------ music
def read(path):
    """any wav -> float stereo at SR (Demucs writes 44.1 kHz int16; Lyria takes are 48 kHz float)"""
    sr_, x = wv.read(path); x = x.astype(np.float64) / ({'int16': 32768., 'int32': 2. ** 31}.get(str(x.dtype), 1.))
    if x.ndim == 1: x = np.stack([x, x], 1)
    if sr_ != SR: from math import gcd; k = gcd(SR, sr_); x = sg.resample_poly(x, SR // k, sr_ // k, axis=0)
    return x[:, :2]


LAYERED = STYLE.get('arrange') == 'layers'
tk = read(STYLE['take'])
bar = 4 * B
G0 = STYLE['own_drop'] if STYLE.get('own_drop') else STYLE['bar1'] + bar * np.ceil((T_DROP + .05 - STYLE['bar1']) / bar)
s0 = int(round((G0 - T_DROP) * SR))


def place(x):
    """the take (or one of its stems) from bar G0 put on the film's drop; an 8-bar phrase repeated if it runs short"""
    if s0 + N + SR > len(x):
        g = int(round(G0 * SR)); xf = int(.015 * SR); L = int(round(8 * bar * SR))
        if g + L + xf > len(x): L = int(round(4 * bar * SR))
        fin = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]; fout = np.cos(np.linspace(0, np.pi / 2, xf))[:, None]; ext = [x[:g + L]]; n_ = g + L
        while n_ < s0 + N + SR:
            nw = x[g:g + L].copy(); nw[:xf] = nw[:xf] * fin + x[g + L:g + L + xf] * fout; ext.append(nw); n_ += L
        x = np.concatenate(ext)
    out = np.zeros((N + SR, 2)); seg = x[max(0, s0):s0 + N + SR]; out[max(0, -s0):max(0, -s0) + len(seg)] = seg
    return out


if LAYERED:   # take the stems from the take's FULL groove (past any intro of its own), drop on one of its bar lines
    raw = {k: read(os.path.join(STYLE['stems'], k + '.wav')) for k in ('drums', 'bass', 'other')}   # the vocals stem is left out
    gs = STYLE.get('groove')
    if gs is None:   # the first 0.25 s window where drums AND bass both play near their usual level
        w_ = int(.25 * SR); lvl = {}
        for k in ('drums', 'bass'): y = raw[k].mean(1); nw_ = len(y) // w_; lvl[k] = 10 * np.log10((y[:nw_ * w_] ** 2).reshape(nw_, w_).mean(1) + 1e-12)
        on = (lvl['drums'] > np.percentile(lvl['drums'], 90) - 10) & (lvl['bass'] > np.percentile(lvl['bass'], 90) - 10)
        gs = float(np.argmax(on) * .25) if on.any() else 0.
    G0 = STYLE['bar1'] + bar * np.ceil((T_DROP + gs - STYLE['bar1']) / bar); s0 = int(round((G0 - T_DROP) * SR))
    stem = {k: place(v) for k, v in raw.items()}
src = place(tk)
t = np.arange(N + SR) / SR
def ramp(x, a, w=.006): return np.clip((x - a) / w + .5, 0, 1)


def layer_envs():
    """Mark's arrangement: per-stem gain curves (dB events ramped linearly) from the film's markers + its LAYERS"""
    off = -90.; ev = {k: [] for k in ('drums', 'bass', 'other', 'all')}
    start = dict(drums=off, bass=0., other=0., all=0.); start.update({k: (off if v is None else v) for k, v in STYLE.get('start', {}).items()})
    ps = STYLE.get('pre_silence', 0)
    ev['drums'].append((T_DROP, 0., .003))
    if ps: ev['all'] += [(T_DROP - ps, -30., .02), (T_DROP, 0., .003)]
    if T_BRK < T_END: ev['drums'].append((T_BRK, STYLE.get('claim_drums_db', -14.), .05))
    ev['drums'].append((T_END - .65, off, .01))
    for when, layer, db, fd in getattr(FM, 'LAYERS', []):
        tm = F.at(*when) if isinstance(when, (tuple, list)) else float(when); ev[layer].append((tm, off if db is None else float(db), float(fd)))
    env = {}
    for k, es in ev.items():
        d = np.full(len(t), start[k]); cur = start[k]
        for tm, db, fd in sorted(es):
            i0 = int(max(0, tm) * SR); i1 = min(len(t), i0 + max(1, int(fd * SR))); d[i0:i1] = np.linspace(cur, db, i1 - i0); d[i1:] = db; cur = db
        env[k] = np.where(d <= off + 1, 0., 10 ** (d / 20))
    fl = min(1.5, max(.5, DUR - T_END)); tail = np.clip((t - (DUR - .1 - fl)) / fl, 0, 1)
    env['all'] = env['all'] * (1 - tail) ** 2 * np.clip(t / .02, 0, 1)
    return env


if LAYERED:
    env = layer_envs(); music = sum(stem[k] * env[k][:, None] for k in stem) * env['all'][:, None]
    harm = stem['bass'] + stem['other']
if not LAYERED:   # Leo's arrangement from the one mixed take
    NF, HOP = 4096, 512
    f, tt, Z = sg.stft(src.T, SR, nperseg=NF, noverlap=NF - HOP); V = np.abs(Z).mean(0)
    Hm = median_filter(V, size=(1, 17)); Pm = median_filter(V, size=(17, 1)); Mh = Hm ** 2 / (Hm ** 2 + Pm ** 2 + 1e-12)
    lp_end = max(.5, T_DROP - GAP)
    if STYLE.get('own_drop'): fc = 900 * (9000 / 900) ** np.clip(tt / lp_end, 0, 1) ** 1.5; mask_i = np.ones_like(Mh)
    else: fc = 700 * (3000 / 700) ** np.clip(tt / lp_end, 0, 1) ** 1.4; mask_i = Mh
    LP = 1 / (1 + (f[:, None] / fc[None, :]) ** 4) / (1 + (120 / np.maximum(f[:, None], 1)) ** 4)
    _, intro = sg.istft(Z * (mask_i * LP)[None], SR, nperseg=NF, noverlap=NF - HOP); intro = intro.T[:N + SR]
    _, harm = sg.istft(Z * Mh[None], SR, nperseg=NF, noverlap=NF - HOP); harm = harm.T[:N + SR]
    e_intro = (1 - ramp(t, T_DROP - GAP, .012)) * 10 ** ((-7 + 3 * np.clip(t / lp_end, 0, 1)) / 20) * (1.4 if STYLE.get('own_drop') else 1.) * 10 ** (STYLE.get('intro_db', 0) / 20)
    e_groove = ramp(t, T_DROP, .003) * (1 - ramp(t, T_BRK - GAP, .008) + ramp(t, T_BRK, .003)) * (1 - ramp(t, T_END, .004))
    fade = np.clip((t - T_END) / max(.5, DUR - T_END - .15), 0, 1); e_end = ramp(t, T_END, .004) * 10 ** (-2 / 20) * (1 - fade) ** 2.2
    music = intro * e_intro[:, None] + src * e_groove[:, None] + harm * e_end[:, None]
_m, _s = (music[:, 0] + music[:, 1]) / 2, (music[:, 0] - music[:, 1]) / 2; _b, _a = sg.butter(2, 200 / (SR / 2), 'high'); _s = _s + .9 * sg.lfilter(_b, _a, _s)
music = np.stack([_m + _s, _m - _s], 1)   # wider above 200 Hz (generated takes measure narrow)


def ir(rt=1.4, pre=.018, seed=3):
    r = np.random.default_rng(seed); n = int(rt * SR); x = np.arange(n) / SR; e = np.exp(-6.9 * x / rt); out = []
    for c in range(2):
        z = r.standard_normal(n) * e; b, a = sg.butter(2, [250 / (SR / 2), 7000 / (SR / 2)], 'band'); out.append(np.r_[np.zeros(int(pre * SR)), sg.lfilter(b, a, z)])
    o = np.stack(out, 1); return o / np.sqrt((o ** 2).sum() / 2)


IRS, IRL = ir(.9, .012, 3), ir(3.4, .03, 5)
if not LAYERED:
    nr = int(.7 * SR); i0 = int(T_END * SR); ring = harm[i0:i0 + nr] * np.hanning(nr * 2)[nr:nr + len(harm[i0:i0 + nr]), None]
    ringw = np.stack([sg.fftconvolve(ring[:, c], IRL[:, c]) for c in range(2)], 1) * .5; music[i0:i0 + len(ringw)] += ringw[:len(music) - i0]
VO = np.zeros((N + SR, 2))
if STYLE.get('vo'):   # the bed sits vo_db under the voice's active level, set once (Mark's films: never ducked)
    v = read(STYLE['vo']); i0 = int(STYLE.get('vo_at', 0) * SR); m_ = max(0, min(len(v), len(VO) - i0)); VO[i0:i0 + m_] = v[:m_]
    fr = int(.05 * SR); nf_ = len(VO) // fr; ve = (VO[:nf_ * fr].mean(1) ** 2).reshape(nf_, fr).mean(1); act = ve > ve.max() * 10 ** (-30 / 10)
    me = (music[:nf_ * fr].mean(1) ** 2).reshape(nf_, fr).mean(1)
    music *= np.sqrt(ve[act].mean() / max(me[act].mean(), 1e-12)) * 10 ** (STYLE.get('vo_db', -9) / 20)
REF = np.sqrt((music[int(T_DROP * SR):max(int(T_DROP * SR) + SR, int(T_BRK * SR) - int(GAP * SR))] ** 2).mean()) + 1e-9


# ------------------------------------------------------------------ synthesized one-shots
def nrm(x): return x / (np.abs(x).max() + 1e-12)
def noise(n, seed): return np.random.default_rng(seed).standard_normal(n)
def bp(x, lo, hi, o=2): b, a = sg.butter(o, [lo / (SR / 2), min(.99, hi / (SR / 2))], 'band'); return sg.lfilter(b, a, x)
def lp(x, fc_, o=2): b, a = sg.butter(o, fc_ / (SR / 2)); return sg.lfilter(b, a, x)


def boom(f0=58, f1=37, tau=.5, dur=1.7, drive=1.8, seed=1):
    n = int(dur * SR); x = np.arange(n) / SR; fr = f1 + (f0 - f1) * np.exp(-x / .09); s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x / tau) * np.minimum(1, x / .003)
    s = np.tanh(drive * s) / np.tanh(drive); s += .22 * lp(noise(n, seed), 3500) * np.exp(-x / .005); return nrm(s)


def thock(fb=None, seed=2, bright=1.):
    """the click: 35 ms pitched body (tuned to the take's root), 2 ms band-passed transient, 92 Hz thump. Not a bell."""
    fb = fb or ROOT * 2; n = int(.22 * SR); x = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(fb * (1 + .55 * np.exp(-x / .006))) / SR) * np.exp(-x / .032) * np.minimum(1, x / .0008)
    return nrm(body + bp(noise(n, seed), 1500, 6500) * np.exp(-x / .0022) * .9 * bright + np.sin(2 * np.pi * 92 * x) * np.exp(-x / .028) * .55)


def tick1(seed, lo=2500, hi=7000, d=.006):
    n = int(.03 * SR); x = np.arange(n) / SR; c = np.random.default_rng(seed).uniform(lo, hi)
    return nrm(bp(noise(n, seed), c * .8, c * 1.25) * np.exp(-x / d) + .4 * noise(n, seed + 1) * np.exp(-x / .0008))


def knock(seed=4):
    n = int(.25 * SR); x = np.arange(n) / SR
    return nrm(np.sin(2 * np.pi * np.cumsum(112 + 50 * np.exp(-x / .02)) / SR) * np.exp(-x / .06) + .5 * lp(noise(n, seed), 900) * np.exp(-x / .02))


def sweep_noise(L, f_lo, f_hi, tp_frac, seed, power=2.2, fall=.08, width=.7):
    n = int(L * SR); z = noise(n + 4096, seed); fr, tq, Zq = sg.stft(z, SR, nperseg=1024, noverlap=768); tp = tp_frac * L
    prog = np.clip(tq / tp, 0, 1); fc_ = f_lo * (f_hi / f_lo) ** prog; fc_ = np.where(tq > tp, f_hi * (1 - .3 * np.clip((tq - tp) / .2, 0, 1)), fc_)
    G = np.exp(-.5 * ((np.log2(np.maximum(fr[:, None], 20)) - np.log2(fc_[None, :])) / width) ** 2)
    _, y = sg.istft(Zq * G, SR, nperseg=1024, noverlap=768); y = y[:n]; x = np.arange(n) / SR
    y = nrm(y * np.where(x < tp, (x / tp) ** power, np.exp(-(x - tp) / fall))); pan = np.linspace(-.6, .6, n)
    return np.stack([y * np.cos((pan + 1) * np.pi / 4), y * np.sin((pan + 1) * np.pi / 4)], 1) * np.sqrt(2)


def riser(L, seed=7):
    n = int(L * SR); x = np.arange(n) / SR; k = x / L
    tone = np.sin(2 * np.pi * np.cumsum(ROOT * 2 ** (3.2 * k ** 1.6)) / SR) * (.15 + .85 * k ** 2.5)
    y = nrm((tone * .55 + sweep_noise(L, 200, 7500, 1., seed, 2.6, .01, .9).mean(1) * 1.2) * k ** 2.2); y[-int(.003 * SR):] *= np.linspace(1, 0, int(.003 * SR)); return np.stack([y, y], 1)


def swell(L, seed=8):
    n = int(L * SR); x = np.arange(n) / SR; e = np.exp(-(L - x) / (.28 * L))
    z = np.stack([nrm(bp(noise(n, seed), 1800, 11000) * e), nrm(bp(noise(n, seed + 9), 1800, 11000) * e)], 1); z[-int(.004 * SR):] *= np.linspace(1, 0, int(.004 * SR))[:, None]; return z


def shimmer(seed=9):
    n = int(2.4 * SR); x = np.arange(n) / SR; e = np.minimum(1, x / .5) * np.exp(-np.maximum(0, x - .5) / .9)
    return np.stack([nrm(bp(noise(n, seed), 6000, 13000) * e), nrm(bp(noise(n, seed + 1), 6000, 13000) * e)], 1)


class SoundKit:
    """levels are dB of PEAK over the groove's RMS, before the FXG trim (default -4 dB: effects land at 10-20 % of the energy)"""

    def __init__(self, fxg=-4.):
        self.fx = np.zeros((N + 4 * SR, 2)); self.send = np.zeros_like(self.fx); self.duck = np.ones(N + 4 * SR); self.fxg = fxg

    def put(self, tm, s, gdb, pan=0., wet=.12, dk=0.):
        if tm < 0 or tm >= DUR: return
        s = s if s.ndim == 2 else np.stack([s * np.cos((pan + 1) * np.pi / 4), s * np.sin((pan + 1) * np.pi / 4)], 1) * np.sqrt(2)
        i = int(round(tm * SR)); s = s * REF * 10 ** ((gdb + self.fxg) / 20); m = min(len(s), len(self.fx) - i)
        self.fx[i:i + m] += s[:m] * (1 - .4 * wet); self.send[i:i + m] += s[:m] * wet
        if dk:
            k = np.arange(int(.25 * SR)); dd = 1 - (1 - 10 ** (-dk / 20)) * np.minimum(1, k / (.004 * SR)) * np.exp(-np.maximum(0, k - .03 * SR) / (.12 * SR))
            self.duck[i:i + len(k)] = np.minimum(self.duck[i:i + len(k)], dd[:len(self.duck) - i])

    # --- the vocabulary a cue sheet uses
    def click(self, tm, g=11.5, pan=0.): self.put(tm, thock(None, int(tm * 997) % 991), g, pan, .1, 3)          # a real click: highlighted
    def softclick(self, tm, g=2, pan=0.): self.put(tm, thock(ROOT * 3, int(tm * 991) % 997, .6), g, pan, .1)  # a tool finishing, a paste
    def tick(self, tm, g=-3, pan=0., lo=2500, hi=7000): self.put(tm, tick1(int(tm * 7919) % 9001, lo, hi), g, pan, .06)
    def knock(self, tm, g=-2, pan=0.): self.put(tm, knock(int(tm * 101) % 97), g, pan)                     # a row / card landing
    def boom(self, tm, g=6): self.put(tm, boom(52, 36, .6, 1.8, 1.6, int(tm * 13) % 11), g, 0, .2)
    def thud(self, tm, g=3): self.put(tm, boom(76, 50, .24, .8, 1.3, int(tm * 17) % 13), g, 0, .1)          # small low hit (lock, sink)
    def whoosh(self, tpk, L=.5, g=-1, lo=350, hi=3800): self.put(tpk - .82 * L, sweep_noise(L, lo, hi, .82, int(tpk * 1000) % 9973), g, wet=.18)
    def swell_to(self, tend, L=.5, g=-4): self.put(tend - L, swell(L, int(tend * 31) % 29), g, wet=.1)

    def typing(self, t0, t1, n, g=-5, pan=.1):
        r = np.random.default_rng(int(t0 * 100))
        for i in range(n): tm = t0 + (t1 - t0) * i / max(1, n - 1) + r.uniform(-.008, .008); self.put(tm, tick1(int(tm * 7919) % 9001), g + r.uniform(-3, 1), pan + r.uniform(-.15, .15), .06)

    def stream(self, t0, t1, g=-11):
        r = np.random.default_rng(int(t0 * 77)); tm = t0
        while tm < t1: self.put(tm, tick1(int(tm * 5011) % 9001, 3500, 9000, .004), g + r.uniform(-4, 0), r.uniform(-.4, .4), .05); tm += r.uniform(.035, .07)

    def counter(self, t0, t1, g=-10):
        tm = t0; k = 0
        while tm < t1: self.put(tm, tick1(1000 + k, 4000, 8000, .003), g, .2, .04); tm += .045 - .02 * (tm - t0) / max(.1, t1 - t0); k += 1

    # --- automatic structure cues
    def drop(self):
        L = min(1.6, T_DROP - .4)
        if L > .3: self.put(T_DROP - GAP * .35 - L, riser(L), -3, wet=.08)
        self.whoosh(T_DROP, .4, -5, 500, 5000); self.put(T_DROP, boom(64, 34, .7, 2.2, 2.2, 3), 9, 0, .15, 4)
        n = int(.4 * SR); x = np.arange(n) / SR; self.put(T_DROP, nrm(lp(noise(n, 5), 6000) * np.exp(-x / .03)), 4, 0, .3)

    def endhit(self):
        self.put(T_END, boom(56, 36, .8, 2.4, 1.8, 6), 6, 0, .2, 3); self.put(T_END + .02, shimmer(), -1, wet=.5)


c = SoundKit(float(os.environ.get('FXG', '-4')))
auto = getattr(FM, 'AUTO_CUES', dict(low_end=True) if LAYERED else dict(frame1=True, drop=True, brk=True, end=True))   # layers: the drums ARE the drop
if auto.get('frame1'): c.boom(0, 6)
if auto.get('drop'): c.drop()
if auto.get('brk'): c.boom(T_BRK, 6); c.knock(F.at(F.brk, .45), 0)
if auto.get('end'): c.endhit()
if auto.get('low_end'): c.thud(T_END, 4)   # Mark: one low hit as the name resolves, drums already out
if hasattr(FM, 'cues'): FM.cues(c, F.at)

wet = np.stack([sg.fftconvolve(c.send[:, k], IRS[:, k])[:len(c.send)] for k in range(2)], 1) * .6
sfx = (c.fx + wet)[:N]; mus = music[:N] * c.duck[:N, None]; vo = VO[:N]; mix = mus + sfx + vo; pk = np.abs(mix).max() + 1e-12; mix *= .89 / pk
wv.write(OUT, SR, mix.astype(np.float32)); es, em = (sfx ** 2).sum(), (mus ** 2).sum()
if os.environ.get('STEMS'):
    for nm, x in (('music', mus), ('sfx', sfx), ('vo', vo)): wv.write(OUT.replace('.wav', f'_{nm}.wav'), SR, (x * .89 / pk).astype(np.float32))
print(f'{os.path.basename(FILMPATH)}: {DUR:.2f}s, drop {T_DROP:.2f}, break {T_BRK - GAP:.2f}-{T_BRK:.2f}, end {T_END:.2f}; take from {G0 - T_DROP:.2f}s; effects {100 * es / (es + em):.0f}% of energy (aim 10-20 Leo, 3-8 layers)' + (' | layers' if LAYERED else '') + (f' | voice-over at {STYLE.get("vo_db", -9)} dB over the bed' if STYLE.get('vo') else ''))
