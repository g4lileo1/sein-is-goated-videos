"""Audio + picture analysis of a promo video, for studying sound design.

    python av_analyze.py <video> <outdir> <name>

Writes:
  <outdir>/<name>.json          every number (loudness, spectrum, tempo, key, events, whooshes, dropouts, cuts, sync)
  <outdir>/<name>_tl_<k>.jpg    timeline pages, 16 s each: frames every 0.5 s, log-frequency spectrogram,
                                red cut lines, beat ticks, detected hits, loudness and band lanes
  <outdir>/<name>_cs_<k>.jpg    contact sheets: one frame every 0.5 s, 5x5, timestamped
The audio measurements are objective; the event labels (boom/click/whoosh/chime/noise) are heuristics from the
spectrum and are meant to be checked against a listener (gemini_listen.py)."""
import sys, os, re, json, subprocess, numpy as np, cv2
from scipy import signal as sg
from scipy import ndimage as nd

SR = 48000; HOP = 480; N = 4096; FPS_A = SR / HOP          # 10 ms analysis frames
BANDS = [('sub', 20, 60), ('bass', 60, 250), ('lowmid', 250, 2000), ('high', 2000, 6000), ('air', 6000, 20000)]
BCOL = {'sub': (200, 80, 160), 'bass': (230, 140, 40), 'lowmid': (90, 200, 90), 'high': (40, 160, 255), 'air': (190, 140, 255)}
ECOL = {'boom': (255, 80, 200), 'kick': (255, 140, 60), 'click': (80, 230, 255), 'whoosh': (255, 255, 90), 'chime': (90, 255, 140), 'noise': (200, 200, 200), 'hit': (120, 120, 255)}
N_ = 'C C# D D# E F F# G G# A A# B'.split()


def load_audio(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def ebur(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vn', '-af', 'ebur128=peak=true:framelog=verbose', '-f', 'null', '-'], capture_output=True, text=True).stderr
    rows = []
    for l in r.splitlines():
        m = re.search(r't:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+|-inf)\s+S:\s*(-?[\d.]+|-inf)', l)
        if m: rows.append((float(m.group(1)), float(m.group(2)), float(m.group(3))))
    s = r.split('Summary:')[-1]
    g = lambda pat: (lambda m: float(m.group(1)) if m else None)(re.search(pat, s))
    return dict(integrated_lufs=g(r'I:\s*(-?[\d.]+) LUFS'), lra_lu=g(r'LRA:\s*([\d.]+) LU'), true_peak_dbfs=g(r'Peak:\s*(-?[\d.]+|-inf) dBFS')), np.array(rows)


def video(path, step=.5):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    prev = None; gd = []; hd = []; thumbs = {}; big = {}; i = 0; want = 0.
    while True:
        ok, fr = cap.read()
        if not ok: break
        s = cv2.resize(fr, (96, 54), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float32)
        h = cv2.calcHist([cv2.cvtColor(s, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 4, 4], [0, 180, 0, 256, 0, 256]); h = cv2.normalize(h, h).flatten()
        if prev is not None:
            gd.append(float(np.abs(g - prev[0]).mean())); hd.append(float(cv2.compareHist(prev[1], h, cv2.HISTCMP_BHATTACHARYYA)))
        prev = (g, h); t = i / fps
        if t >= want - 1e-6:
            H, W = fr.shape[:2]
            thumbs[round(want, 2)] = cv2.resize(fr, (216, int(216 * H / W)), interpolation=cv2.INTER_AREA)
            big[round(want, 2)] = cv2.resize(fr, (384, int(384 * H / W)), interpolation=cv2.INTER_AREA)
            want += step
        i += 1
    gd = np.array(gd); hd = np.array(hd)
    cuts = []
    for k in range(len(hd)):
        lo, hi = max(0, k - 12), min(len(hd), k + 13)
        loc = np.median(hd[lo:hi]); locg = np.median(gd[lo:hi])
        strong = (hd[k] > .3 and hd[k] > 3 * loc + .05) or (gd[k] > 35 and gd[k] > 4 * locg + 5)
        if strong and hd[k] == hd[max(0, k - 3):k + 4].max():
            cuts.append(dict(t=round((k + 1) / fps, 3), hist=round(hd[k], 3), pix=round(gd[k], 1)))
    vp, _ = sg.find_peaks(gd, prominence=max(1.5, 3 * float(np.median(gd))), distance=4)
    vis = [round((k + 1) / fps, 3) for k in vp]
    return dict(fps=fps, frames=i, cuts=cuts, vis=vis, motion=gd, thumbs=thumbs, big=big)


def logbins(f, lo=30, hi=16000, n=192):
    e = np.geomspace(lo, hi, n + 1); W = np.zeros((n, len(f)), np.float32)
    for k in range(n):
        sel = (f >= e[k]) & (f < e[k + 1])
        if not sel.any(): sel = np.argmin(np.abs(f - np.sqrt(e[k] * e[k + 1]))) == np.arange(len(f))
        W[k, sel] = 1
    return W, np.sqrt(e[:-1] * e[1:])


def comb(env, bpm, a=0, e=None):
    e = e or len(env); per = 60 / bpm * FPS_A; best = (-9., 0.)
    for ph in np.arange(0, per, 1.):
        idx = (a + ph + np.arange(0, e - a - per, per)).astype(int)
        if len(idx) > 2:
            s = env[idx].mean()
            if s > best[0]: best = (s, ph / FPS_A)
    return best


def analyze(path, outdir, name):
    os.makedirs(outdir, exist_ok=True)
    loud, _ = ebur(path)
    x = load_audio(path); dur = len(x) / SR; m = x.mean(1).astype(np.float32)
    # BS.1770 K-weighting, momentary (400 ms) and short-term (3 s) loudness every 100 ms
    k = sg.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    k = sg.lfilter([1., -2., 1.], [1, -1.99004745483398, 0.99007225036621], k, axis=0); ms2 = (k ** 2).sum(1)
    cs = np.r_[0, np.cumsum(ms2)]; hop = SR // 10
    ends = np.arange(hop, len(ms2) + 1, hop)                       # each value covers the window that ENDS at that time
    lk = lambda w: np.array([-0.691 + 10 * np.log10((cs[e] - cs[max(0, e - w)]) / w + 1e-12) if e >= w else np.nan for e in ends])
    mom = np.c_[ends / SR, lk(int(.4 * SR)), lk(3 * SR)]
    f, t, Z = sg.stft(m, SR, nperseg=N, noverlap=N - HOP, boundary=None, padded=False)
    P = (np.abs(Z) ** 2).astype(np.float32); t = t.astype(np.float64)
    Wl, fc = logbins(f); L = (Wl.astype(np.float64) @ P.astype(np.float64)) + 1e-12; assert np.isfinite(L).all(); LdB = 10 * np.log10(L)
    ref = np.percentile(LdB, 99.5)
    band = {b: 10 * np.log10(P[(f >= lo) & (f < hi)].sum(0) + 1e-12) for b, lo, hi in BANDS}
    tot = P[(f >= 20)].sum(0) + 1e-12; totdB = 10 * np.log10(tot)
    share = {b: float(P[(f >= lo) & (f < hi)].sum() / P[f >= 20].sum()) for b, lo, hi in BANDS}
    cent = (P * f[:, None]).sum(0) / (P.sum(0) + 1e-12)
    # harmonic / percussive split (median filtering on the log-frequency magnitude)
    S = np.sqrt(L); Hm = nd.median_filter(S, size=(1, 31)); Pm = nd.median_filter(S, size=(9, 1))
    Mh = Hm ** 2 / (Hm ** 2 + Pm ** 2 + 1e-20); harm = (L * Mh).sum(0); perc = (L * (1 - Mh)).sum(0)
    # onset strength
    D = np.maximum(LdB, ref - 80); flux = np.maximum(0, np.diff(D, axis=1)).mean(0); flux = np.r_[0, flux]
    Dp = np.maximum(10 * np.log10(L * (1 - Mh) + 1e-12), ref - 80); pflux = np.r_[0, np.maximum(0, np.diff(Dp, axis=1)).mean(0)]
    env = (flux - flux.mean()) / (flux.std() + 1e-9)
    # tempo, beat grid, steadiness
    sc = sorted(((comb(env, b)[0], b) for b in np.arange(70, 181, .25)), reverse=True)
    bpm = sc[0][1]; alt = next((b for s, b in sc if abs(b - bpm) > 3), None)
    _, ph = comb(env, bpm); B = 60 / bpm
    win = [comb(env, bpm, int(w * FPS_A), int(min(len(env), (w + 8) * FPS_A)))[1] % B for w in np.arange(0, max(8, dur - 8), 8)]
    drift = max(abs(((w - win[0]) + B / 2) % B - B / 2) for w in win) if win else 0
    beats = np.arange(ph, dur, B)
    onb = lambda tt: np.mean([env[min(len(env) - 1, int((tt0) * FPS_A))] for tt0 in tt]) if len(tt) else 0
    bar_phase = int(np.argmax([onb(beats[j::4]) for j in range(4)]))
    # key (Krumhansl) from a long FFT of the harmonic content
    f2, _, Z2 = sg.stft(m, SR, nperseg=16384, noverlap=12288); P2 = np.abs(Z2) ** 2; ok = (f2 > 55) & (f2 < 2000)
    pc = np.round(12 * np.log2(f2[ok] / 440) + 9) % 12; ch = np.array([P2[ok][pc == k].sum() for k in range(12)]); ch = ch / ch.max()
    maj = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); mnr = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    keys = sorted(((np.corrcoef(ch, np.roll(p, r))[0, 1], N_[r] + q) for r in range(12) for p, q in ((maj, ' major'), (mnr, ' minor'))), reverse=True)
    # events: peaks of percussive onset strength
    pk, pr = sg.find_peaks(pflux, distance=6, prominence=np.median(pflux) + 2.5 * np.median(np.abs(pflux - np.median(pflux))) + .3)
    bandF = [(f >= lo) & (f < hi) for _, lo, hi in BANDS]
    ev = []
    for k in pk:
        if k < 10 or k > len(t) - 8: continue
        rise = [float(band[b][k:k + 6].max() - band[b][k - 9:k - 3].mean()) for b, _, _ in BANDS]
        tr = float(totdB[k:k + 6].max() - totdB[k - 9:k - 3].mean())
        lvl = float(totdB[k:k + 6].max() - np.percentile(totdB, 95))
        seg = L[:, k:k + 5].mean(1); flat = float(np.exp(np.mean(np.log(seg))) / seg.mean())
        bi = int(np.argmax(rise)); bname = BANDS[bi][0]
        bb = band[bname]; pkv = bb[k:k + 6].max(); dec = 0
        while k + 6 + dec < len(bb) - 1 and bb[k + 6 + dec] > pkv - 15 and dec < 300: dec += 1
        dec_s = (dec + 3) / FPS_A
        if bname in ('sub', 'bass'): lab = 'boom' if dec_s > .35 else 'kick'
        elif flat > .35 and dec_s > .25: lab = 'noise'
        elif bname in ('high', 'air') and dec_s < .15: lab = 'click'
        elif flat < .2 and dec_s > .3: lab = 'chime'
        else: lab = 'hit'
        tt = float(t[k]); db = float(np.min(np.abs(beats - tt))) if len(beats) else 9
        ev.append(dict(t=round(tt, 3), label=lab, band=bname, rise_db=round(max(rise), 1), broadband_rise_db=round(tr, 1), level_vs_p95_db=round(lvl, 1), decay_s=round(dec_s, 2), flatness=round(flat, 2), beat_dist_ms=round(db * 1000), on_beat=bool(db < .045)))
    ev = sorted(ev, key=lambda e: -e['rise_db'])[:400]; ev.sort(key=lambda e: e['t'])
    # whooshes / risers: sustained rises in 2-12 kHz noise energy
    hb = 10 * np.log10(P[(f >= 2000) & (f < 12000)].sum(0) + 1e-12); hs = nd.uniform_filter1d(hb, 7); dd = np.diff(hs)
    wh = []; k = 0
    while k < len(dd):
        if dd[k] > 0:
            j = k
            while j < len(dd) and dd[j] > -.05: j += 1
            pkk = k + int(np.argmax(hs[k:j + 1])); rise = hs[pkk] - hs[k]; dur_r = (pkk - k) / FPS_A
            if rise >= 7 and dur_r >= .15:
                seg = L[:, max(k, pkk - 10):pkk + 1].mean(1); flat = float(np.exp(np.mean(np.log(seg))) / seg.mean())
                wh.append(dict(start=round(float(t[k]), 3), peak=round(float(t[pkk]), 3), rise_db=round(float(rise), 1), dur_s=round(dur_r, 2), flatness=round(flat, 2), kind='riser' if dur_r > 1.2 else 'whoosh'))
            k = j + 1
        else: k += 1
    # dropouts (level dips well under the running median)
    lv = nd.uniform_filter1d(totdB, 5); med = nd.median_filter(lv, size=301); dip = (lv < med - 10) & (t > .5) & (t < dur - 1)
    drops = []; k = 0
    while k < len(dip):
        if dip[k]:
            j = k
            while j < len(dip) and dip[j]: j += 1
            if j - k >= 8: drops.append(dict(start=round(float(t[k]), 3), dur_s=round((j - k) / FPS_A, 2), depth_db=round(float((med[k:j] - lv[k:j]).max()), 1)))
            k = j
        else: k += 1
    # stereo
    l, r = x[:, 0], x[:, 1]; mid = (l + r) / 2; side = (l - r) / 2
    width = float(10 * np.log10((side ** 2).sum() / ((mid ** 2).sum() + 1e-12) + 1e-12)); corr = float((l * r).sum() / np.sqrt((l ** 2).sum() * (r ** 2).sum() + 1e-12))
    wn = int(SR * .1); nb = len(l) // wn
    wseries = [float(10 * np.log10((side[i * wn:(i + 1) * wn] ** 2).sum() / ((mid[i * wn:(i + 1) * wn] ** 2).sum() + 1e-12) + 1e-12)) for i in range(nb)]
    # start / end behaviour
    above = np.where(totdB > np.percentile(totdB, 95) - 30)[0]
    first_sound = float(t[above[0]]) if len(above) else 0; last_sound = float(t[above[-1]]) if len(above) else dur
    tail = totdB[t > dur - 3]; tail_slope = float(np.polyfit(np.arange(len(tail)) / FPS_A, tail, 1)[0]) if len(tail) > 10 else 0
    # picture
    V = video(path); cuts = V['cuts']
    strong_ev = [e for e in ev if e['rise_db'] >= 6]
    for c in cuts:
        dts = [e['t'] - c['t'] for e in strong_ev]; c['nearest_hit_ms'] = round(1000 * min(dts, key=abs)) if dts else None
        c['nearest_beat_ms'] = round(1000 * float((beats - c['t'])[np.argmin(np.abs(beats - c['t']))])) if len(beats) else None
        wsn = [w for w in wh if abs(w['peak'] - c['t']) < .25]; c['whoosh_into_cut'] = bool(wsn)
    nc = len(cuts)
    sync = dict(cuts=nc, cuts_per_min=round(nc / dur * 60, 1), mean_shot_s=round(dur / (nc + 1), 2),
                cuts_with_hit_50ms=round(sum(1 for c in cuts if c['nearest_hit_ms'] is not None and abs(c['nearest_hit_ms']) <= 50) / max(1, nc), 2),
                cuts_with_hit_100ms=round(sum(1 for c in cuts if c['nearest_hit_ms'] is not None and abs(c['nearest_hit_ms']) <= 100) / max(1, nc), 2),
                cuts_on_beat_60ms=round(sum(1 for c in cuts if c['nearest_beat_ms'] is not None and abs(c['nearest_beat_ms']) <= 60) / max(1, nc), 2),
                cuts_with_whoosh=round(sum(1 for c in cuts if c['whoosh_into_cut']) / max(1, nc), 2))
    vis = V['vis']; vh = [min((abs(e['t'] - v) for e in strong_ev), default=9) for v in vis]
    sync.update(visual_events=len(vis), visual_events_with_hit_50ms=round(sum(d <= .05 for d in vh) / max(1, len(vis)), 2),
                visual_events_with_hit_100ms=round(sum(d <= .1 for d in vh) / max(1, len(vis)), 2),
                hits_with_visual_event_100ms=round(sum(1 for e in strong_ev if min((abs(e['t'] - v) for v in vis), default=9) <= .1) / max(1, len(strong_ev)), 2))
    ltas = (10 * np.log10(L.mean(1)) - (loud['integrated_lufs'] or 0)).round(2).tolist()
    out = dict(name=name, file=os.path.abspath(path), duration_s=round(dur, 3), video_fps=V['fps'], loudness=loud,
               crest_db=round(float(20 * np.log10(np.abs(x).max() / (np.sqrt((x ** 2).mean()) + 1e-12))), 1),
               band_energy_share={k: round(v, 4) for k, v in share.items()}, centroid_hz_median=round(float(np.median(cent[totdB > np.percentile(totdB, 95) - 30]))),
               harmonic_share=round(float(harm.sum() / (harm.sum() + perc.sum())), 3),
               tempo=dict(bpm=round(bpm, 2), alt_bpm=alt, comb=round(sc[0][0], 2), phase_drift_ms=round(drift * 1000), first_beat_s=round(ph, 3), bar_phase=bar_phase),
               key=dict(best=keys[0][1], r=round(keys[0][0], 2), runner_up=keys[1][1], chroma={N_[i]: round(float(c), 2) for i, c in enumerate(ch)}),
               stereo=dict(side_to_mid_db=round(width, 1), lr_correlation=round(corr, 2)),
               start_end=dict(first_sound_s=round(first_sound, 2), last_sound_s=round(last_sound, 2), last3s_slope_db_per_s=round(tail_slope, 1)),
               events_per_min=round(len([e for e in ev if e['rise_db'] >= 6]) / dur * 60, 1), offbeat_strong_events=sum(1 for e in ev if e['rise_db'] >= 6 and not e['on_beat']),
               sync=sync, cuts=cuts, visual_events=V['vis'], events=ev, whooshes=wh, dropouts=drops, ltas_db_rel_lufs=ltas, ltas_hz=[round(float(v)) for v in fc])
    json.dump(out, open(f"{outdir}/{name}.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
    draw(out, V, t, LdB, ref, band, mom, beats, bar_phase, wseries, outdir, name)
    return out


def draw(o, V, t, LdB, ref, band, mom, beats, bar_phase, wseries, outdir, name, ROW=8., PER_PAGE=2):
    Wd = 1800; LM = 64; PW = Wd - LM - 16; pxs = PW / ROW; dur = o['duration_s']
    th = next(iter(V['thumbs'].values())); TH = min(130, th.shape[0]); SPH = 230; EVH = 40; LH = 80; BH = 100; AX = 20; G = 18
    rowh = TH + SPH + EVH + LH + BH + AX + G
    nrows = int(np.ceil(dur / ROW)); pages = int(np.ceil(nrows / PER_PAGE))
    X = lambda tt, r0: int(LM + (tt - r0) * pxs)
    put = lambda img, s, p, c=(220, 220, 220), sc=.42: cv2.putText(img, s, p, cv2.FONT_HERSHEY_SIMPLEX, sc, c, 1, cv2.LINE_AA)
    for pg in range(pages):
        img = np.full((rowh * PER_PAGE + 40, Wd, 3), 18, np.uint8)
        put(img, f"{name}   {dur:.1f}s   {o['loudness']['integrated_lufs']} LUFS  LRA {o['loudness']['lra_lu']}  TP {o['loudness']['true_peak_dbfs']}   ~{o['tempo']['bpm']} BPM   key~{o['key']['best']}   red=cut  orange tick=visual event  grey ticks=beats (white=bar)  markers: boom kick click whoosh chime noise hit  cyan bar=whoosh/riser", (10, 26), (255, 255, 255), .5)
        for ri in range(PER_PAGE):
            r = pg * PER_PAGE + ri
            if r >= nrows: break
            r0 = r * ROW; r1 = min(dur, r0 + ROW); y0 = 40 + ri * rowh
            # frames
            for tt, im in V['thumbs'].items():
                if r0 - 1e-6 <= tt < r1:
                    w = int(pxs * .5) - 2; h = min(TH, int(w * im.shape[0] / im.shape[1])); x0 = X(tt, r0)
                    img[y0:y0 + h, x0:x0 + w] = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
            # spectrogram
            ys = y0 + TH; sel = (t >= r0) & (t < r1)
            if sel.any():
                seg = np.clip((LdB[:, sel] - (ref - 75)) / 75, 0, 1)[::-1]
                wpx = max(1, X(r1, r0) - LM)
                img[ys:ys + SPH, LM:LM + wpx] = cv2.applyColorMap(cv2.resize((seg * 255).astype(np.uint8), (wpx, SPH), interpolation=cv2.INTER_LINEAR), cv2.COLORMAP_MAGMA)
            for hz in (50, 100, 250, 500, 1000, 2000, 5000, 10000):
                yy = ys + int(SPH * (1 - np.log(hz / 30) / np.log(16000 / 30)))
                put(img, (f'{hz // 1000}k' if hz >= 1000 else str(hz)), (8, yy + 4), (170, 170, 170), .38); cv2.line(img, (LM - 6, yy), (LM, yy), (120, 120, 120), 1)
            for bi, bt in enumerate(beats):
                if r0 <= bt < r1:
                    bar = (bi - bar_phase) % 4 == 0; cv2.line(img, (X(bt, r0), ys), (X(bt, r0), ys + (16 if bar else 8)), (255, 255, 255) if bar else (140, 140, 140), 2 if bar else 1)
            # events lane
            ye = ys + SPH; cv2.rectangle(img, (LM, ye), (Wd - 16, ye + EVH), (30, 30, 30), -1); put(img, 'hits', (8, ye + 24), (170, 170, 170), .38)
            for w in o['whooshes']:
                if w['peak'] >= r0 and w['start'] < r1:
                    cv2.rectangle(img, (max(LM, X(w['start'], r0)), ye + 2), (X(min(w['peak'], r1), r0), ye + 8), (255, 220, 0), -1)
            for e in o['events']:
                if r0 <= e['t'] < r1 and e['rise_db'] >= 4:
                    xx = X(e['t'], r0); hh = int(min(EVH - 10, 4 + e['rise_db'] * 1.4)); c = ECOL.get(e['label'], (255, 255, 255))
                    cv2.line(img, (xx, ye + EVH), (xx, ye + EVH - hh), c, 3 if not e['on_beat'] else 1)
                    if e['rise_db'] >= 9: put(img, e['label'][0].upper(), (xx + 3, ye + EVH - hh + 8), c, .36)
            # loudness lane (momentary = white, short-term = yellow), -45..-5 LUFS
            yl = ye + EVH; cv2.rectangle(img, (LM, yl), (Wd - 16, yl + LH), (26, 26, 26), -1); put(img, 'LUFS', (8, yl + 14), (170, 170, 170), .38)
            for g_ in (-10, -20, -30, -40):
                yy = yl + int(LH * (-5 - g_) / 40); cv2.line(img, (LM, yy), (Wd - 16, yy), (55, 55, 55), 1); put(img, str(g_), (30, yy + 4), (120, 120, 120), .34)
            if len(mom):
                ms = mom[(mom[:, 0] >= r0) & (mom[:, 0] < r1)]
                for col, c in ((1, (240, 240, 240)), (2, (60, 220, 255))):
                    pts = np.array([[X(a, r0), yl + int(LH * np.clip((-5 - v) / 40, 0, 1))] for a, v in zip(ms[:, 0], ms[:, col]) if np.isfinite(v)], np.int32)
                    if len(pts) > 1: cv2.polylines(img, [pts], False, c, 1, cv2.LINE_AA)
            # band lanes, dB relative to the loudest band frame, smoothed 50 ms; stereo width (side/mid) in grey
            yb = yl + LH; cv2.rectangle(img, (LM, yb), (Wd - 16, yb + BH), (22, 22, 22), -1); put(img, 'bands', (8, yb + 14), (170, 170, 170), .38)
            top = max(np.percentile(v, 99.5) for v in band.values())
            for b, v in band.items():
                vs = nd.uniform_filter1d(v, 5)[sel]; tt = t[sel]
                pts = np.array([[X(a, r0), yb + int(BH * np.clip((top - q) / 60, 0, 1))] for a, q in zip(tt[::3], vs[::3])], np.int32)
                if len(pts) > 1: cv2.polylines(img, [pts], False, BCOL[b], 1, cv2.LINE_AA)
            for i_, b in enumerate(BCOL): put(img, b, (Wd - 330 + i_ * 62, yb + 12), BCOL[b], .36)
            ws = np.array(wseries); tw = np.arange(len(ws)) * .1 + .05; sw = (tw >= r0) & (tw < r1)
            pts = np.array([[X(a, r0), yb + int(BH * np.clip((-q) / 30, 0, 1))] for a, q in zip(tw[sw], ws[sw])], np.int32)
            if len(pts) > 1: cv2.polylines(img, [pts], False, (110, 110, 110), 1, cv2.LINE_AA)
            # cuts across everything
            for c in o['cuts']:
                if r0 <= c['t'] < r1: cv2.line(img, (X(c['t'], r0), y0), (X(c['t'], r0), yb + BH), (40, 40, 255), 1)
            for v in V['vis']:
                if r0 <= v < r1: cv2.line(img, (X(v, r0), ys - 10), (X(v, r0), ys), (0, 150, 255), 2)
            # axis
            ya = yb + BH
            for s in np.arange(np.ceil(r0), r1 + 1e-6, 1.):
                xx = X(s, r0); cv2.line(img, (xx, ya), (xx, ya + 5), (200, 200, 200), 1); put(img, f'{int(s // 60)}:{int(s % 60):02d}', (xx - 12, ya + 17), (200, 200, 200), .4)
        cv2.imwrite(f'{outdir}/{name}_tl_{pg + 1}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 88])
    # contact sheets, 5x5, one frame every 0.5 s
    items = sorted(V['big'].items()); per = 25
    for s in range(0, len(items), per):
        tiles = []
        for tt, im in items[s:s + per]:
            im = im.copy(); cv2.rectangle(im, (0, 0), (84, 24), (0, 0, 0), -1); cv2.putText(im, f'{int(tt // 60)}:{tt % 60:04.1f}', (4, 18), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 255, 255), 1, cv2.LINE_AA); tiles.append(im)
        h = max(i.shape[0] for i in tiles); tiles = [cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, 0, cv2.BORDER_CONSTANT) for i in tiles]
        tiles += [np.zeros_like(tiles[0])] * (per - len(tiles))
        cv2.imwrite(f'{outdir}/{name}_cs_{s // per + 1}.jpg', np.vstack([np.hstack(tiles[r * 5:(r + 1) * 5]) for r in range(5)]), [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == '__main__':
    o = analyze(sys.argv[1], sys.argv[2], sys.argv[3])
    print(o['name'], o['duration_s'], 's |', o['loudness'], '| bpm', o['tempo']['bpm'], '| key', o['key']['best'], '| cuts', o['sync']['cuts'], '| sync', o['sync'], '| events/min', o['events_per_min'], '| whooshes', len(o['whooshes']))
