"""The film clock. Scenes are functions f(cv, u, d): u = the scene's designed second (what its EVENTS show), d = its designed
length. A Film places them on the soundtrack's beat grid and adds reading pauses that never freeze the picture.

    from timeline import Film, LIVE, push, idle
    FILM = Film([(feature, 2.0), (hook, 4.0), (intro, 2.4), (demo, 6.0), (claim, 2.2), (end, 2.6)],
                drop=2, brk=4, end=5, bpm=float(os.environ.get('BPM', 120)),
                holds={3: [(2.1, 1.2)]})        # scene 3 pauses its events at designed second 2.1 for 1.2 extra seconds

Grid: the DROP scene (the reveal) and the END card start on bar lines; every other cut is spread proportionally between those
anchors on half beats, so no scene is squashed. Pauses: events ease to a stop exactly on the mark (the cursor resting on its next
button, an answer that has landed), wait, and ease back. The CAMERA keeps running on real time meanwhile: inside a scene use
LIVE.RT (real seconds) for drift, push(m, LIVE.RT - u) to dolly in during pauses, idle() for a breathing cursor.
Never slow the whole scene to make reading time: that reads as frozen frames (the owner rejected it)."""
import numpy as np, skia
from kit import W, H


class _Live:
    RT = 0.     # the current scene's real time (seconds, pauses included)
    HOLD = 0.   # 0..1 while the scene's events are paused
    _warp = None

    def tau(self, u):
        """real scene time at which the current scene's events reach designed second u"""
        T, U, _ = self._warp; return float(T[min(len(T) - 1, np.searchsorted(U, u - 1e-9))])


LIVE = _Live()


def push(m, held, rate=.04):
    """during a pause the camera keeps dollying in toward the screen centre: `rate` per paused second"""
    if held > 1e-4: z = 1 + rate * held; S = skia.Matrix(); S.setScale(z, z, W / 2, H / 2); m.postConcat(S)
    return m


def idle(amp=2.6):
    """a resting hand: cursor offset (dx, dy) that breathes only while the scene waits"""
    import math
    return LIVE.HOLD * amp * math.sin(LIVE.RT * 2.3), LIVE.HOLD * amp * .8 * math.sin(LIVE.RT * 1.7 + 1.)


class Film:
    def __init__(self, scenes, drop, brk, end, bpm, holds=None, hold_ramp=.28, end_beats=None):
        self.scenes, self.drop, self.brk, self.end, self.bpm = scenes, drop, brk, end, bpm
        self.B = 60 / bpm; self.holds = holds or {}; self.ramp = hold_ramp
        self.D0 = [d for _, d in scenes]
        self.WARP = [self._warp(i, d) for i, d in enumerate(self.D0)]
        self.LEN = [float(w[0][-1]) for w in self.WARP]
        e = self._grid(end_beats); self.DUR = e[-1]
        self.TL = [(e[i], e[i + 1], f) for i, (f, _) in enumerate(scenes)]
        self.T_DROP, self.T_BRK, self.T_END = self.TL[drop][0], self.TL[brk][0], self.TL[end][0]

    def _warp(self, i, d):
        holds = [h for h in sorted(self.holds.get(i, [])) if h[0] < d]; dt = 1 / 600.
        T, U, Hh = [0.], [0.], [0.]; tau = u = 0.; k = 0; t0 = None; sm = lambda x: x * x * (3 - 2 * x)
        while u < d - 1e-9:
            if t0 is None and k < len(holds) and u >= holds[k][0] - min(self.ramp, holds[k][1] / 2) / 2: t0 = tau
            sp = 1.
            if t0 is not None:
                e = holds[k][1]; r = min(self.ramp, e / 2); x = tau - t0
                if x < r: sp = 1 - sm(x / r)
                elif x < e: sp = 0.
                elif x < e + r: sp = sm((x - e) / r)
                else: t0 = None; k += 1
            tau += dt; u = min(d, u + sp * dt); T.append(tau); U.append(u); Hh.append(1 - sp)
        return np.array(T), np.array(U), np.array(Hh)

    def _grid(self, end_beats):
        B = self.B; bar = 4 * B; c = [0.]
        for L in self.LEN: c.append(c[-1] + L)
        Dd, Ee = self.drop, self.end
        db = max(bar, round(c[Dd] / bar) * bar); eb = db + max(bar, round((c[Ee] - c[Dd]) / bar) * bar)
        out = [0.]
        for i in range(1, len(c) - 1):
            if i == Dd: v = db
            elif i == Ee: v = eb
            elif i < Dd: v = round(c[i] / c[Dd] * db / (B / 2)) * (B / 2)
            else: v = round((db + (c[i] - c[Dd]) / (c[Ee] - c[Dd]) * (eb - db)) / (B / 2)) * (B / 2)
            while v <= out[-1] + .9: v += B / 2
            out.append(v)
        out.append(out[-1] + (end_beats * B if end_beats else max(2.0, round(self.LEN[-1] / B) * B))); return out

    def at(self, i, u):
        """film time (s) of designed second u in scene i: use it to place sound cues"""
        a, b, f = self.TL[i]; T, U, _ = self.WARP[i]
        return a + float(T[min(len(T) - 1, np.searchsorted(U, u - 1e-9))]) * (b - a) / self.LEN[i]

    def draw(self, cv, t_):
        for i, (a, b, f) in enumerate(self.TL):
            if t_ < b - 1e-9 or b == self.DUR:
                T, U, Hh = self.WARP[i]; tq = (t_ - a) * self.LEN[i] / (b - a); LIVE._warp = self.WARP[i]
                LIVE.RT = tq; LIVE.HOLD = float(np.interp(tq, T, Hh))
                cv.save(); f(cv, float(np.interp(tq, T, U)), self.D0[i]); cv.restore(); return

    def describe(self):
        return ' | '.join('%s %.2f-%.2f' % (f.__name__, a, b) for a, b, f in self.TL) + ' | total %.2f s, drop %.2f, break %.2f, end %.2f' % (self.DUR, self.T_DROP, self.T_BRK, self.T_END)
