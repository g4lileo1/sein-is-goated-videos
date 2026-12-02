"""python pops.py video.mp4 [cut seconds, comma-separated] : finds GLITCHES, frame by frame (320x180 gray).
  - a pop: one frame changes far more than its neighbours (> 4x the median of the 12 around it) away from a planned cut;
  - a flicker: big change, almost none, big change again (something blinks for one frame);
  - a blank: a frame that is almost uniformly the ground colour between two busy frames.
Planned cuts (scene starts) are passed so they are not reported; anything within 1 frame of one is ignored.
  - empty cuts: for every planned cut, how many frames open on near-uniform ground before content appears (target 0;
    a light window ground can fool it, so look at the frames too)."""
import sys, cv2, numpy as np
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS); prev = None; d = []; sd = []
cuts = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[2] else []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    sd.append(float(g.std()))
    if prev is not None: d.append(float(np.abs(g - prev).mean()))
    prev = g
d = np.array(d); sd = np.array(sd); n = len(d)
def near_cut(i): return any(abs((i + 1) / fps - c) <= 1.5 / fps for c in cuts)
out = []
for i in range(n):
    lo, hi = max(0, i - 6), min(n, i + 7); nb = np.concatenate([d[lo:i], d[i + 1:hi]]); med = float(np.median(nb)) if len(nb) else 0
    if d[i] > max(4 * med, 1.5) and not near_cut(i): out.append(((i + 1) / fps, 'pop', d[i], med))
for i in range(1, n - 1):   # flicker: the change goes up, down, up (something blinks for one frame)
    if d[i - 1] > 2.0 and d[i + 1] > 2.0 and d[i] < .35 * min(d[i - 1], d[i + 1]) and not near_cut(i - 1) and not near_cut(i + 1):
        out.append(((i + 1) / fps, 'flick', d[i - 1], d[i + 1]))
for i in range(1, len(sd) - 1):
    if sd[i] < 2.0 and sd[i - 1] > 6 and sd[i + 1] > 6 and not near_cut(i - 1): out.append((i / fps, 'blank', sd[i], 0))
empty = []
for c in cuts:   # frames after each cut before any content shows (std of the gray frame under 6)
    i = int(round(c * fps)); k = 0
    while i + k < len(sd) and sd[i + k] < 6 and k < 30: k += 1
    empty.append(k)
for t_, k, a, b in sorted(out): print(f'{t_:7.3f} s  {k:6s} change {a:6.2f} (neighbours {b:5.2f})')
if cuts: print('empty frames after each cut:', ', '.join(f'{c:.2f}s {k}' for c, k in zip(cuts, empty)))
print(f'{sys.argv[1].split("/")[-1]}: {n / fps:.1f} s, {len(out)} suspects')
