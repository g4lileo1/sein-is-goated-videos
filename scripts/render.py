"""Render a film module (it must define FILM = timeline.Film(...)).

    BPM=120 python render.py film.py still 1.2 3.5 8 ...   -> still/<film>/<t>.jpg + sheet.jpg (3 per row, timestamped)
    BPM=120 python render.py film.py out.mp4 [a b]          -> 1080p60 H.264 (crf 15), sub-frame motion blur, static dither

Motion blur: each frame averages SUBS sub-frames over half a frame (180-degree shutter). Rendering uses all cores but one."""
import sys, os, subprocess, importlib.util, numpy as np, skia, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import W, H

FPS = 60; SUBS = int(os.environ.get('SUBS', '8'))
_path = os.environ.get('FILM_PATH') or (sys.argv[1] if len(sys.argv) > 1 else None)
os.environ['FILM_PATH'] = _path or ''
_spec = importlib.util.spec_from_file_location('film', _path); FM = importlib.util.module_from_spec(_spec)
sys.path.insert(0, os.path.dirname(os.path.abspath(_path))); _spec.loader.exec_module(FM); F = FM.FILM


def frame(a):
    i, blur = a; t0 = i / FPS; e = next(b for x, b, f in F.TL if t0 < b - 1e-9 or b == F.DUR); sub = SUBS if blur else 1
    acc = np.zeros((H, W, 4), np.float32); sf = skia.Surface(W, H)
    for k in range(sub):
        c = sf.getCanvas(); c.clear(skia.ColorWHITE); F.draw(c, min(t0 + k / sub * .5 / FPS, e - 1e-6)); acc += sf.toarray(colorType=skia.kBGRA_8888_ColorType)
    n = np.random.default_rng(7).random((H, W, 1), np.float32) - .5
    return np.clip(acc[..., :3] / sub + n * .9 + .5, 0, 255).astype(np.uint8).tobytes()


if __name__ == '__main__':
    print(F.describe())
    name = os.path.splitext(os.path.basename(_path))[0]; procs = max(1, (os.cpu_count() or 4) - 1)
    if sys.argv[2] == 'still':
        import cv2; d = os.path.join(os.path.dirname(os.path.abspath(_path)), 'still', name); os.makedirs(d, exist_ok=True); ts = sys.argv[3:]
        with mp.Pool(min(procs, len(ts))) as p: ims = p.map(frame, [(round(float(x) * FPS), 0) for x in ts])
        ims = [np.frombuffer(a, np.uint8).reshape(H, W, 3).copy() for a in ims]
        for x, a in zip(ts, ims): cv2.imwrite(f'{d}/{float(x):05.2f}.jpg', a, [1, 90])
        sm = [cv2.resize(x, (W // 3, H // 3), interpolation=cv2.INTER_AREA) for x in ims]
        for x, tt in zip(sm, ts): cv2.putText(x, tt, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 0, 255), 2)
        sm += [np.full_like(sm[0], 255)] * ((3 - len(sm) % 3) % 3)
        cv2.imwrite(f'{d}/sheet.jpg', np.vstack([np.hstack(sm[i:i + 3]) for i in range(0, len(sm), 3)]), [1, 88]); print('sheet:', f'{d}/sheet.jpg')
    else:
        a, b = (int(float(x) * FPS) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, int(round(F.DUR * FPS)))
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15',
                               '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        with mp.Pool(procs) as p:
            for dd in p.imap(frame, ((i, 1) for i in range(a, b)), chunksize=4): ff.stdin.write(dd)
        ff.stdin.close(); ff.wait(); print('wrote', sys.argv[2])
