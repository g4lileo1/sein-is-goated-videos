"""SVG path 'd' -> skia.Path (M L H V C S Q T A Z, absolute and relative; compact arc flags like '011.5')."""
import re, skia

_NUM = re.compile(r'-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')


class _R:
    def __init__(self, s): self.s = s; self.i = 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' ,\n\t': self.i += 1

    def num(self):
        self.ws(); m = _NUM.match(self.s, self.i); self.i = m.end(); return float(m.group())

    def flag(self):
        self.ws(); c = self.s[self.i]; self.i += 1; return c == '1'

    def more(self):
        self.ws(); return self.i < len(self.s) and (self.s[self.i].isdigit() or self.s[self.i] in '-.')


def parse(d):
    r = _R(d); p = skia.Path(); cx = cy = sx = sy = 0.; lc = None; lq = None; cmd = None
    while True:
        r.ws()
        if r.i >= len(d): break
        if d[r.i].isalpha(): cmd = d[r.i]; r.i += 1
        rel = cmd.islower(); C = cmd.upper(); ox, oy = (cx, cy) if rel else (0., 0.)
        if C not in 'QT': lq = None
        if C == 'Z':
            p.close(); cx, cy = sx, sy; lc = None; continue
        if C == 'M':
            x, y = r.num() + ox, r.num() + oy; p.moveTo(x, y); cx, cy, sx, sy = x, y, x, y; cmd = 'l' if rel else 'L'; lc = None
        elif C == 'L': x, y = r.num() + ox, r.num() + oy; p.lineTo(x, y); cx, cy = x, y; lc = None
        elif C == 'H': x = r.num() + (cx if rel else 0); p.lineTo(x, cy); cx = x; lc = None
        elif C == 'V': y = r.num() + (cy if rel else 0); p.lineTo(cx, y); cy = y; lc = None
        elif C == 'C':
            x1, y1, x2, y2, x, y = r.num() + ox, r.num() + oy, r.num() + ox, r.num() + oy, r.num() + ox, r.num() + oy
            p.cubicTo(x1, y1, x2, y2, x, y); lc = (x2, y2); cx, cy = x, y
        elif C == 'S':
            x1, y1 = (2 * cx - lc[0], 2 * cy - lc[1]) if lc else (cx, cy)
            x2, y2, x, y = r.num() + ox, r.num() + oy, r.num() + ox, r.num() + oy
            p.cubicTo(x1, y1, x2, y2, x, y); lc = (x2, y2); cx, cy = x, y
        elif C == 'Q':
            x1, y1, x, y = r.num() + ox, r.num() + oy, r.num() + ox, r.num() + oy; p.quadTo(x1, y1, x, y); lc = None; lq = (x1, y1); cx, cy = x, y
            continue
        elif C == 'T':
            x1, y1 = (2 * cx - lq[0], 2 * cy - lq[1]) if lq else (cx, cy)
            x, y = r.num() + ox, r.num() + oy; p.quadTo(x1, y1, x, y); lq = (x1, y1); lc = None; cx, cy = x, y
            continue
        elif C == 'A':
            rx, ry, rot = r.num(), r.num(), r.num(); la, sw = r.flag(), r.flag(); x, y = r.num() + ox, r.num() + oy
            p.arcTo(rx, ry, rot, skia.Path.ArcSize.kLarge_ArcSize if la else skia.Path.ArcSize.kSmall_ArcSize,
                    skia.PathDirection.kCW if sw else skia.PathDirection.kCCW, x, y); cx, cy = x, y; lc = None
        else:
            raise ValueError(cmd)
    return p
