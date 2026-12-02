"""python qa/frozen.py video.mp4 : mean absolute change between consecutive frames (160x90 gray); reports every stretch longer
than 0.25 s where the picture barely moves (a freeze), and the median motion per second."""
import sys, cv2, numpy as np
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS); prev = None; d = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    if prev is not None: d.append(float(np.abs(g - prev).mean()))
    prev = g
d = np.array(d); thr = float(sys.argv[2]) if len(sys.argv) > 2 else .08
still = d < thr; runs = []; i = 0
while i < len(still):
    if still[i]:
        j = i
        while j < len(still) and still[j]: j += 1
        if (j - i) / fps > .25: runs.append(((i + 1) / fps, (j - i) / fps))
        i = j
    else: i += 1
print(f'{sys.argv[1].split("/")[-1]}: {len(d) / fps:.1f} s, frames that barely move (<{thr}): {100 * still.mean():.1f}%')
for t, l in runs: print(f'   still from {t:6.2f}s for {l:.2f}s')
print('   motion per second:', ' '.join('%.2f' % np.median(d[int(k * fps):int((k + 1) * fps)]) for k in range(int(len(d) / fps))))
