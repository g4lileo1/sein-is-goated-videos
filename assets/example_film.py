"""Example film: the whole Leo structure in ~18 s. Copy this file, rename it, and replace the scenes with your product.
    Feature card (the app's own control, clicked) -> Hook (an abstract object made of the product's data) -> 'introducing' + name
    (THE DROP) -> Showcase (real UI on a 3D camera, a reading pause) -> Claim card (after a half-beat hard stop) -> End card
Run:  BPM=120 python <skill>/scripts/render.py example_film.py still 1 3 5 8 12 16
      BPM=120 python <skill>/scripts/render.py example_film.py picture.mp4
      python <skill>/scripts/score.py example_film.py style.json mix.wav && bash <skill>/scripts/master.sh mix.wav picture.mp4 film.mp4"""
import os, sys, math
_UP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')   # this skill's folder when the file sits in assets/; else the usual install
SKILL = os.environ.get('SKILL_DIR') or (_UP if os.path.exists(os.path.join(_UP, 'scripts', 'kit.py')) else os.path.expanduser('~/.claude/skills/sein-is-goated-videos'))
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from kit import *
from timeline import Film, LIVE, push, idle

NAME = 'Smart Reports'                       # the feature
ROWS = [('Ava Morgan', 4210), ('Mason Reed', 3180), ('Sofia Hayes', 2961)]   # sample data (tagged on screen)


def button(cv, x, y, label, press=0., a=1., dark_=True):
    w = tw(label, 500, 15) + 44; s = 1 - .05 * press; cv.save(); cv.translate(x + w / 2, y + 20); cv.scale(s, s)
    rr(cv, -w / 2, -20, w, 40, 10, K0 if dark_ else WH, a, None if dark_ else L1, 1.2, a); t(cv, label, 0, 5, 500, 15, WH if dark_ else K0, a, .5); cv.restore(); return w


def feature(cv, u, d):
    """the app's own control, on black, clicked; the camera dives into it"""
    dark(cv)

    def body():
        k = E(u, 0, .5, SET); s = 3.2 * (1 + .02 * u); m = film_rect(220, 60, s, 110, 30, 8 - 3 * u, -10 + 4 * u, 0, 260 * (1 - k))
        cv.save(); cv.concat(m); rr(cv, 0, 0, 220, 60, 14, (30, 30, 31), 1, (70, 70, 72), 1.2); w = button(cv, 30, 10, '+  New report', tap(u, 1.4, .06), 1, False); cv.restore()
        p = m.mapXY(110, 30); cx, cy = glide(u, [(.4, W * .7, H * 1.05), (1.2, p.x(), p.y()), (d, p.x() + 6, p.y() + 8)]); cursor(cv, cx, cy, 1.4, tap(u, 1.4, .06))
    rush(cv, u, d, body, .4)


def hook(cv, u, d):
    """abstract: the product's own data as a glowing line that draws itself, a number counting"""
    dark(cv)

    def body():
        p = skia.Path()
        for i in range(40): (p.moveTo if i == 0 else p.lineTo)(140 + i * 42, 760 - 240 * (.5 + .35 * math.sin(i * .42) + .12 * math.sin(i * 1.3)) - i * 7)
        m = skia.PathMeasure(p, False); k = E(u, .1, 2.6, OUT); q = skia.Path(); m.getSegment(0, m.getLength() * k, q, True)
        cv.drawPath(q, P(WH, .14, 10, 10)); cv.drawPath(q, P(WH, .85, 0, 3)); e, _ = m.getPosTan(max(1, m.getLength() * k)); cv.drawCircle(e.x(), e.y(), 9, P(WH)); cv.drawCircle(e.x(), e.y(), 26, P(WH, .25, 14))
        num(cv, '${:,.0f}'.format(412700 * E(u, .3, 2.6, (.2, .6, .3, 1))), W / 2, 360, 600, 120, WH, E(u, .2, .4), -.03, .5)
        caption(cv, 'Every dollar, traced.', 150, 150, 56, u - 1.2, E(u, 1.2, 1.3), WH)
    rush(cv, u, d, body, .4)


def intro(cv, u, d):
    """THE DROP lands on this cut: 'introducing' + the name"""
    dark(cv); s = 1.04 - .03 * u; cv.save(); cv.translate(W / 2, H / 2); cv.scale(s, s)
    t(cv, 'introducing', 0, -150, 500, 38, (150, 150, 152), E(u, 0, .12), .5, -.02); words(cv, NAME, 0, 30, 170, u + .03)
    rise(cv, 'Your one-line promise, in plain words.', 0, 150, 40, u - .6, c=(160, 160, 162)); cv.restore()


PW, PH = 900, 520


def panel(cv, u):
    shadow(cv, 0, 0, PW, PH, 18, 50, .16, 26); rr(cv, 0, 0, PW, PH, 18, WH, 1, L1, 1)
    t(cv, 'Top customers, last 7 days', 36, 56, 600, 22, K0, 1, 0, -.02); cv.drawLine(0, 84, PW, 84, P(L3, 1, 0, 1))
    for j, (n, g) in enumerate(ROWS):
        k = E(u, .5 + j * .15, 1.0 + j * .15, SET)
        if k <= 0: continue
        y = 110 + j * 74 + 12 * (1 - k); rr(cv, 36, y, 44, 44, 22, (226, 214, 200), k); t(cv, n, 96, y + 28, 500, 17, K0, k)
        rr(cv, 330, y + 14, 380, 16, 8, L3, k); rr(cv, 330, y + 14, max(16, 380 * g / ROWS[0][1] * E(u, .6 + j * .15, 1.4 + j * .15)), 16, 8, K0, k)
        num(cv, '${:,.0f}'.format(g * E(u, .6 + j * .15, 1.5 + j * .15, (.2, .6, .3, 1))), PW - 36, y + 28, 600, 18, K0, k, -.01, 1.)
    button(cv, 36, PH - 76, 'Share report', tap(u, 3.0, .06)); ok = E(u, 3.1, 3.4)
    if ok > 0: check(cv, 236, PH - 56, 16, (31, 157, 87), ok, 3); t(cv, 'Shared with your team', 256, PH - 50, 500, 15, (26, 127, 69), ok)


def demo(cv, u, d):
    """real UI on a 3D camera; the camera runs on REAL time (LIVE.RT) so the reading pause never freezes"""
    ground(cv); m = push(film_rect(PW, PH, 1.38 * (1 + .012 * LIVE.RT), PW / 2, PH / 2 + 95, 9 - 1.5 * LIVE.RT, -12 + 2.4 * LIVE.RT), LIVE.RT - u)   # keep the UI above the caption (y < 650)
    cv.save(); cv.concat(m); panel(cv, u); cv.restore()
    b = m.mapXY(110, PH - 56); ix, iy = idle(); cx, cy = glide(u, [(1.6, W * .8, H * 1.05), (2.7, b.x(), b.y()), (d, b.x() + 6, b.y() + 8)]); cursor(cv, cx + ix, cy + iy, 1.3, tap(u, 3.0, .06))
    lower(cv, 'Ask once. Share with everyone.', u - .3, E(u, .3, .4) * (1 - E(u, d - .2, d))); tag(cv)


def claim(cv, u, d):
    ground(cv); out = E(u, d - .25, d, IN); z = 1 + .018 * u; cv.translate(W / 2, H / 2); cv.scale(z, z); cv.translate(-W / 2, -H / 2)
    for l, y, k, c in (('Accurate to the cent.', H / 2 - 30, 0, K0), ('Shared in one click.', H / 2 + 90, .45, (150, 150, 152))):
        caption(cv, l, W / 2 - tw(l, 600, 96, -.04) / 2 - 30, y, 96, u - k, 1 - out, c)


def end(cv, u, d):
    dark(cv); s = 1.05 - .03 * u; cv.save(); cv.translate(W / 2, H / 2); cv.scale(s, s)
    words(cv, NAME, 0, -20, 170, u + .02); rise(cv, 'Your one-line promise, in plain words.', 0, 74, 44, u - .3, c=(160, 160, 162))
    t(cv, 'yourbrand', 0, 300, 600, 34, WH, E(u, .8, 1.0), .5, -.03); cv.restore()


FILM = Film([(feature, 2.0), (hook, 3.2), (intro, 2.4), (demo, 4.2), (claim, 2.2), (end, 2.4)], drop=2, brk=4, end=5,
            bpm=float(os.environ.get('BPM', '120')), holds={3: [(1.75, 1.0)]})   # pause once the rows have landed


def cues(c, at):
    """one sound per thing that happens; levels are dB over the groove (see SoundKit)"""
    c.whoosh(at(0, .45), .5, -3, 400, 3000); c.click(at(0, 1.4)); c.whoosh(at(1, 0), .45, -2)
    c.counter(at(1, .3), at(1, 2.6), -9); c.whoosh(at(1, 1.25), .3, -6, 900, 5000)
    for i in range(3): c.tick(at(2, .5 + i * .07), -4, -.4 + .4 * i)
    c.whoosh(at(3, 0), .45, -2)
    for j in range(3): c.knock(at(3, .8 + j * .15), -2, -.2 + .2 * j)
    c.counter(at(3, .6), at(3, 1.5), -10); c.click(at(3, 3.0), pan=.3); c.softclick(at(3, 3.15), 1)
