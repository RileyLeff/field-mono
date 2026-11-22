"""Measure reference monospace fonts: metrics, stem weights, and bowl squareness."""
import sys, math, glob, os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import BasePen

class Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs); self.contours = []; self.cur = None
    def _moveTo(self, p): self.cur = [p]; self.contours.append(self.cur)
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]
        for i in range(1, 33):
            t = i / 32; m = 1 - t
            self.cur.append((m**3*p0[0]+3*m*m*t*a[0]+3*m*t*t*b[0]+t**3*c[0], m**3*p0[1]+3*m*m*t*a[1]+3*m*t*t*b[1]+t**3*c[1]))
    def _qCurveToOne(self, a, c):
        p0 = self.cur[-1]
        for i in range(1, 33):
            t = i / 32; m = 1 - t
            self.cur.append((m*m*p0[0]+2*m*t*a[0]+t*t*c[0], m*m*p0[1]+2*m*t*a[1]+t*t*c[1]))

def flat(font, ch):
    gs = font.getGlyphSet(); name = font.getBestCmap()[ord(ch)]
    p = Flat(gs); gs[name].draw(p); return p.contours, gs[name].width

def crossings(contours, y=None, x=None):
    out = []
    for c in contours:
        for i in range(len(c)):
            (x0, y0), (x1, y1) = c[i], c[(i + 1) % len(c)]
            if y is not None and (y0 - y) * (y1 - y) < 0: out.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
            if x is not None and (x0 - x) * (x1 - x) < 0: out.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return sorted(out)

def bbox(contours):
    xs = [p[0] for c in contours for p in c]; ys = [p[1] for c in contours for p in c]
    return min(xs), min(ys), max(xs), max(ys)

def squareness(contours):
    """Superellipse exponent of the outer contour of an o-like glyph, from its diagonal reach."""
    outer = max(contours, key=lambda c: (max(p[0] for p in c) - min(p[0] for p in c)))
    x0, y0, x1, y1 = bbox([outer]); cx, cy, a, b = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2
    m = max(min(abs(p[0]-cx)/a, abs(p[1]-cy)/b) for p in outer)   # normalised diagonal point
    return math.log(2) / -math.log(m) if m < 1 else float('inf'), m

def report(path, num=0):
    f = TTFont(path, fontNumber=num); upm = f['head'].unitsPerEm; s = 1000 / upm
    r = {}
    o, adv = flat(f, 'o'); n, _ = flat(f, 'n'); H, _ = flat(f, 'H'); d, _ = flat(f, 'd'); p, _ = flat(f, 'p'); O, _ = flat(f, 'O')
    ob = bbox(o); xh = bbox(flat(f, 'x')[0])[3]; cap = bbox(H)[3]
    r['adv'] = adv * s; r['xh'] = xh * s; r['cap'] = cap * s; r['asc'] = bbox(d)[3] * s; r['desc'] = bbox(p)[1] * s
    xs = crossings(n, y=xh * 0.3 + 0.37); r['stem_n'] = (xs[1] - xs[0]) * s
    xs = crossings(H, y=cap * 0.25 + 0.37); r['stem_H'] = (xs[1] - xs[0]) * s
    ys = crossings(H, x=(bbox(H)[0] + bbox(H)[2]) / 2 + 0.37); r['bar_H'] = (ys[1] - ys[0]) * s
    ys = crossings(o, x=(ob[0] + ob[2]) / 2 + 0.37); r['o_horiz'] = (ys[1] - ys[0]) * s
    xs = crossings(o, y=(ob[1] + ob[3]) / 2 + 0.37); r['o_vert'] = (xs[1] - xs[0]) * s
    r['o_w'] = (ob[2] - ob[0]) * s; r['o_lsb'] = ob[0] * s; r['o_over'] = -ob[1] * s
    r['o_n'], r['o_m'] = squareness(o); r['O_n'], _ = squareness(O); r['O_w'] = (bbox(O)[2] - bbox(O)[0]) * s
    nb = bbox(n); r['n_w'] = (nb[2] - nb[0]) * s; r['n_lsb'] = nb[0] * s
    hh = f['hhea']; r['hhea'] = (hh.ascent * s, hh.descent * s, hh.lineGap * s)
    return r

if __name__ == '__main__':
    fonts = sys.argv[1:]
    rows = [(os.path.basename(p)[:24], report(p)) for p in fonts]
    keys = [k for k in rows[0][1] if k != 'hhea']
    print(f"{'':12}" + ''.join(f"{n:>26}" for n, _ in rows))
    for k in keys: print(f"{k:12}" + ''.join(f"{r[k]:26.1f}" if abs(r[k]) > 9 else f"{r[k]:26.2f}" for _, r in rows))
    print(f"{'hhea':12}" + ''.join(f"{str(tuple(round(v) for v in r['hhea'])):>26}" for _, r in rows))
