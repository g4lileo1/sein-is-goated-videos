"""Drawing kit for Leo-style product films: Skia at 1920x1080, motion curves measured from the reference films, a 3D camera,
text with variable-font weights, the cursor, captions. Import it from a film module:  from kit import *

Fonts: FONT (env) = a variable font file with a 'wght' axis (default: the bundled Inter). Use the PRODUCT'S OWN font when you can
(take it from the app's build, e.g. .next/static/media/*.woff2) so the redrawn UI matches the real one pixel for pixel."""
import os, math, functools, skia, numpy as np

HERE_KIT = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
_FONT = os.environ.get('FONT', os.path.join(HERE_KIT, '..', 'assets', 'Inter.woff2'))
_tf = skia.Typeface.MakeFromFile(_FONT); _VP = skia.FontArguments.VariationPosition; TF = {}
for _w in (300, 400, 500, 600, 700, 800):
    _fa = skia.FontArguments(); _fa.setVariationDesignPosition(_VP(_VP.Coordinates([_VP.Coordinate(0x77676874, _w)]))); TF[_w] = _tf.makeClone(_fa)
MONO = skia.Typeface('Menlo') or TF[500]
SERIF = skia.Typeface('Charter') or TF[400]; SERIFB = skia.Typeface('Charter', skia.FontStyle.Bold()) or TF[700]

# ------------------------------------------------------------------ colour
K0 = (12, 12, 12); TXT = (61, 61, 61); G6 = (107, 107, 107); G8 = (138, 138, 138); G9 = (170, 170, 170)
L1 = (231, 231, 231); L2 = (236, 236, 236); L3 = (244, 244, 244); WH = (255, 255, 255)

# ------------------------------------------------------------------ curves (cubic-bezier, After Effects style). Measured on the
# FOMO films: SET = fast in, long settle (the default for anything arriving); OUT = ease-out; IO = camera moves; IN = exits;
# THRU = a push that keeps moving through a cut; LOGO = logo draw-on
SET = (.01, .96, .18, .86); LOGO = (.01, .59, .08, .89); THRU = (0, .50, .95, .14); OUT = (.08, .75, .2, 1); IO = (.62, 0, .18, 1); IN = (.7, 0, .95, .35)


def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k


def bez(u, x1, y1, x2, y2):
    if u <= 0: return 0.
    if u >= 1: return 1.
    lo, hi = 0., 1.
    for _ in range(26):
        m = (lo + hi) / 2
        if 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3 < u: lo = m
        else: hi = m
    m = (lo + hi) / 2; return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3


def E(u, a, b, c=OUT):
    """eased 0..1 progress of u through [a, b]"""
    return bez((u - a) / (b - a), *c)


def tap(u, t0, w=.07): return math.exp(-((u - t0) / w) ** 2)


# ------------------------------------------------------------------ paint, shapes, text
def P(c, a=1., blur=0., stroke=0.):
    p = skia.Paint(AntiAlias=True); p.setColor4f(skia.Color4f(c[0] / 255, c[1] / 255, c[2] / 255, clamp(a)))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur > .15: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def rr(cv, x, y, w, h, r, fill=None, a=1., line=None, lw=1.5, la=1., blur=0.):
    R = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    if fill is not None: cv.drawRRect(R, P(fill, a, blur))
    if line is not None: cv.drawRRect(R, P(line, la, 0, lw))


def shadow(cv, x, y, w, h, r, s=30, a=.14, dy=18): rr(cv, x, y + dy, w, h, r, (0, 0, 0), a, blur=s)


def layer(cv, sig=0., a=1.):
    """push a layer (blur sigma, alpha); pair with cv.restore()"""
    p = skia.Paint(); p.setAlphaf(clamp(a))
    if sig > .15: p.setImageFilter(skia.ImageFilters.Blur(sig, sig))
    cv.saveLayer(None, p)


def grad(cv, c0, c1, y0=0, y1=H):
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(*c0), skia.Color(*c1)])); cv.drawPaint(p)


def dark(cv):
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial((W / 2, H * .46), 1250, [skia.Color(30, 30, 32), skia.Color(10, 10, 11)])); cv.drawPaint(p)


def ground(cv): grad(cv, (246, 246, 245), (233, 233, 232))


@functools.lru_cache(None)
def font(w, s, tf=None):
    f = skia.Font(tf or TF[w], s); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); f.setHinting(skia.FontHinting.kNone); return f


@functools.lru_cache(8192)
def adv(ch, w, s): return font(w, s).measureText(ch)


def tw(s, w, size, track=-.01): return sum(adv(c, w, size) for c in s) + track * size * max(0, len(s) - 1)


def t(cv, s, x, y, w=500, size=14, c=K0, a=1., anchor=0., track=-.01, blur=0.):
    """text at baseline y; anchor 0 left, .5 centre, 1 right; w = weight 300..800"""
    x -= tw(s, w, size, track) * anchor; f = font(w, size); p = P(c, a, blur)
    for ch in s:
        if ch != ' ': cv.drawString(ch, x, y, f, p)
        x += adv(ch, w, size) + track * size


def num(cv, s, x, y, w, size, c=K0, a=1., track=-.01, anchor=0.):
    """tabular figures: digits take equal width so counting numbers do not jitter"""
    d = adv('0', w, size); W_ = sum((d if ch.isdigit() else adv(ch, w, size)) + track * size for ch in s) - track * size; x -= W_ * anchor; f = font(w, size); p = P(c, a)
    for ch in s:
        q = d if ch.isdigit() else adv(ch, w, size); cv.drawString(ch, x + (q - adv(ch, w, size)) / 2, y, f, p); x += q + track * size


def mtext(cv, s, x, y, size, c=K0, a=1., anchor=0.):
    f = font(0, size, MONO); w_ = f.measureText(s); cv.drawString(s, x - w_ * anchor, y, f, P(c, a)); return w_


def stext(cv, s, x, y, size, c=K0, a=1., bold=False, anchor=0.):
    f = font(1 if bold else 0, size, SERIFB if bold else SERIF); w_ = f.measureText(s); cv.drawString(s, x - w_ * anchor, y, f, P(c, a)); return w_


def wrap(s, width, size, w=400):
    out, cur = [], ''
    for word in s.split(' '):
        nx = (cur + ' ' + word).strip()
        if tw(nx, w, size) > width and cur: out.append(cur); cur = word
        else: cur = nx
    return out + [cur]


def check(cv, x, y, s, c=(31, 157, 87), k=1., lw=3.2, a=1.):
    p = skia.Path(); p.moveTo(x - .5 * s, y); p.lineTo(x - .12 * s, y + .38 * s); p.lineTo(x + .55 * s, y - .42 * s)
    m = skia.PathMeasure(p, False); q = skia.Path(); m.getSegment(0, m.getLength() * clamp(k), q, True); cv.drawPath(q, P(c, a, 0, lw))


# ------------------------------------------------------------------ titles (the FOMO type moves)
def words(cv, s, cx, y, size, u, w=600, c=WH, track=-.045, per=1 / 24, gap0=70, a=1.):
    """a centred title whose words arrive one frame apart while the gaps close"""
    ws = s.split(' '); g = size * .23 + gap0 * (1 - E(u, 0, .75, SET)); tot = sum(tw(x, w, size, track) for x in ws) + g * (len(ws) - 1); x = cx - tot / 2
    for i, v in enumerate(ws):
        k = u - i * per
        if k > 0: t(cv, v, x, y, w, size, c, a * clamp(k / .05), 0, track)
        x += tw(v, w, size, track) + g


def rise(cv, s, cx, y, size, u, w=500, c=WH, a=1., anchor=.5, track=-.03, d=44):
    """a line that rises into place while its blur clears"""
    if u <= 0: return
    k = E(u, 0, .45, OUT); t(cv, s, cx, y + d * (1 - E(u, 0, .5, OUT)), w, size, c, a * clamp(u / .1), anchor, track, blur=5 * (1 - k))


def caption(cv, s, x, y, size, u, a=1., c=K0, w=600, per=.035):
    """left-aligned caption: words one frame apart, gaps closing, blur clearing"""
    g = size * .24 + 40 * (1 - E(u, 0, .7, SET))
    for i, v in enumerate(s.split(' ')):
        k = u - i * per
        if k > 0: bl = 4 * (1 - E(k, 0, .45, OUT)); t(cv, v, x, y + 26 * (1 - E(k, 0, .5, OUT)), w, size, c, a * clamp(k / .06), 0, -.04, bl)
        x += tw(v, w, size, -.04) + g


def lower(cv, s, u, a, size=74):
    """the lower-third caption over a soft fade (keep important UI above y = 650 when it shows)"""
    f = skia.Paint(); f.setShader(skia.GradientShader.MakeLinear([(0, H - 430), (0, H - 235)], [skia.Color(236, 236, 235, 0), skia.Color(236, 236, 235, int(255 * clamp(a)))])); cv.drawRect(skia.Rect.MakeXYWH(0, H - 430, W, 430), f)
    caption(cv, s, 110, H - 112, size, u, a)


def tag(cv, a=1., s='Sample data'):
    """on every shot that shows invented numbers"""
    t(cv, s, W - 56, H - 40, 400, 19, (140, 140, 140), .9 * a, 1.)


# ------------------------------------------------------------------ 3D camera
def plane(w, h, rx, ry, rz, tx, ty, tz, f=1500):
    """matrix mapping a w x h rect, rotated (degrees) and moved in 3D, onto the screen (centred at W/2,H/2 + tx,ty)"""
    rx, ry, rz = [math.radians(v) for v in (rx, ry, rz)]; out = []
    for x, y in ((0, 0), (w, 0), (w, h), (0, h)):
        X, Y, Z = x - w / 2, y - h / 2, 0.
        X, Y = X * math.cos(rz) - Y * math.sin(rz), X * math.sin(rz) + Y * math.cos(rz)
        Y, Z = Y * math.cos(rx) - Z * math.sin(rx), Y * math.sin(rx) + Z * math.cos(rx)
        X, Z = X * math.cos(ry) + Z * math.sin(ry), -X * math.sin(ry) + Z * math.cos(ry)
        Z += tz; k = f / max(60, f + Z); out.append(skia.Point((X + tx) * k + W / 2, (Y + ty) * k + H / 2))
    m = skia.Matrix(); m.setPolyToPoly([skia.Point(0, 0), skia.Point(w, 0), skia.Point(w, h), skia.Point(0, h)], out); return m


def film_rect(w, h, s, px, py, rx=0., ry=0., rz=0., tz=0., ox=0., oy=0.):
    """the camera: film point (px, py) of a w x h surface at screen centre (+ox, oy), scale s, tilted rx/ry/rz degrees.
    Draw with: cv.save(); cv.concat(m); <draw the surface in its own px>; cv.restore(). Map points with m.mapXY(x, y)."""
    cx, cy = (px - w / 2) * s, (py - h / 2) * s; m = plane(w * s, h * s, rx, ry, rz, -cx + ox, -cy + oy, tz); m.preScale(s, s); return m


# ------------------------------------------------------------------ cursor
def cursor(cv, x, y, s=1.3, press=0., a=1.):
    cv.save(); cv.translate(x, y); cv.scale(s * (1 - .14 * press), s * (1 - .14 * press)); p = skia.Path()
    for j, (q, r) in enumerate([(0, 0), (0, 23), (5.4, 17.8), (9.3, 26.4), (13, 24.8), (9.2, 16.4), (16.4, 16.4)]): (p.moveTo if j == 0 else p.lineTo)(q, r)
    p.close(); cv.drawPath(p, P((0, 0, 0), .22 * a, 3.5)); cv.drawPath(p, P(WH, a, 0, 3.2)); cv.drawPath(p, P(K0, a)); cv.restore()


def glide(u, pts):
    """cursor path: pts = [(time, x, y), ...]; eased hops with a slight arc. To make a click read, ARRIVE, then hold the same
    point through the press: [(1.2, x, y), (1.35, x, y)] and tap(u, 1.3)."""
    if u <= pts[0][0]: return pts[0][1:]
    for (a, x0, y0), (b, x1, y1) in zip(pts, pts[1:]):
        if u <= b: k = E(u, a, b, (.6, 0, .15, 1)); arc = math.sin(math.pi * k) * min(40, abs(x1 - x0) * .08); return lerp(x0, x1, k), lerp(y0, y1, k) - arc
    return pts[-1][1:]


def rush(cv, u, d, fn, k0=.42):
    """zoom-through exit over the last k0 s of a scene: scale up + blur into the next shot (hides the cut)"""
    r = E(u, d - k0, d, IN)
    if r <= 0: fn(); return
    cv.save(); cv.translate(W / 2, H / 2); cv.scale(1 + 2.2 * r, 1 + 2.2 * r); cv.translate(-W / 2, -H / 2); layer(cv, 16 * r, 1 - .7 * r); fn(); cv.restore(); cv.restore()
