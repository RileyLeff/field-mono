"""Check the built Field Mono fonts, and fail on anything that should not ship.

    PYTHONPATH=. uv run python tools/check_mono.py [-v]

Outlines: no join that bends by a few degrees (a kink that was meant to be smooth), no sliver next to a corner,
          no hole filled in.
Fonts:    one width, ink inside the line box, every expected character, names, hints, no ligatures unless asked for.
Variable: at weights between the masters the font matches a drawing made at that weight.
"""
import glob
import math
import os
import sys
import unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from concurrent.futures import ProcessPoolExecutor
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fieldtype import fieldmono as F
from fieldtype.engine import _bez
from build_mono import MASTERS

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build', 'field-mono')
KINK = (1.5, 16)            # degrees: less cannot be seen, more is a corner someone drew
STEP = 0.6                  # and only if it moves the edge by more than this, in drawing units: a sixth of a pixel at 260 px
SLIVER = 4.5                # drawing units
FREE = 2.5                  # how far a weight between masters may stray from its own drawing, in drawing units
LATIN1 = ''.join(map(chr, [*range(0x20, 0x7F), *range(0xA0, 0x100)]))
EXTA = ''.join(chr(c) for c in range(0x100, 0x180) if c not in (0x132, 0x133, 0x149))      # less three deprecated ligature-like letters
CP1252 = bytes(b for b in range(0x80, 0x100) if b not in (0x81, 0x8D, 0x8F, 0x90, 0x9D)).decode('cp1252')
MACROMAN = bytes(range(0x80, 0x100)).decode('mac_roman').replace('\uf8ff', '').replace('\ufb01', '').replace('\ufb02', '').replace('\u2044', '')
HOLES = {**dict.fromkeys('abdegopqADOPQR469', 1), **dict.fromkeys('B8', 2)}      # what each letter must enclose, at least; accents may add more
TERMINAL = ''.join(map(chr, [*range(0x2500, 0x25A0), *range(0x2800, 0x2900), *range(0xE0B0, 0xE0B4)]))
NEED = {'Latin-1': LATIN1, 'Latin Extended-A': EXTA, 'Windows 1252': CP1252, 'Mac Roman': MACROMAN, 'terminal graphics': TERMINAL}


def segments(gs, name):
    """[[points of a line or a quadratic], ...] for each contour."""
    pen = DecomposingRecordingPen(gs); gs[name].draw(pen)
    out, cur, start = [], None, None
    for op, a in pen.value:
        if op == 'moveTo': start = cur = a[0]; out.append([])
        elif op == 'lineTo': out[-1].append([cur, a[0]]); cur = a[0]
        elif op == 'qCurveTo':
            if a[-1] is None:
                raise ValueError('contour without on-curve points')
            for c, p in decomposeQuadraticSegment(a): out[-1].append([cur, c, p]); cur = p
        elif op == 'closePath' and cur != start: out[-1].append([cur, start])
    return [[s for s in c if s[0] != s[-1]] for c in out]


def angle(p, q): return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


def outline_faults(gs, name, u):
    """Kinks and slivers, as (what, amount, place)."""
    out = []
    for c in segments(gs, name):
        n = len(c)
        bend = [abs((angle(c[(i + 1) % n][0], next(p for p in c[(i + 1) % n][1:] if p != c[(i + 1) % n][0]))
                     - angle(next(p for p in c[i][-2::-1] if p != c[i][-1]), c[i][-1]) + 180) % 360 - 180) for i in range(n)]
        for i in range(n):
            at = tuple(round(x * u) for x in c[i][-1])
            a, b = c[i][-2], c[(i + 1) % n][1]
            if KINK[0] < bend[i] < KINK[1] and math.sin(math.radians(bend[i])) * min(math.dist(a, c[i][-1]), math.dist(b, c[i][-1])) * u > STEP: out.append(('kink', round(bend[i], 1), at))
            l = math.dist(c[i][0], c[i][-1]) * u
            if l < SLIVER and max(bend[i], bend[i - 1]) >= KINK[1]: out.append(('sliver', round(l, 1), at))
    return out


def holes(gs, name):
    """How many contours run against the outside one."""
    areas = [sum(p[0] * q[1] - q[0] * p[1] for s in c for p, q in zip(s, s[1:])) for c in segments(gs, name)]
    out = max(areas, key=abs)
    return sum(a * out < 0 for a in areas)


def check(path):
    f = TTFont(path); cm = f.getBestCmap(); gs = f.getGlyphSet(); u = 1000 / f['head'].unitsPerEm
    bad, notes = [], {}
    var = 'fvar' in f
    if not var:                         # the variable font keeps its strokes apart; its joins are checked in the static ones
        for ch, g in sorted(cm.items()):
            for what in outline_faults(gs, g, u): notes.setdefault(chr(ch), []).append(what)
        bad += ['%s %s' % (c, v) for c, v in notes.items()]
        for ch, g in sorted(cm.items()):
            want = HOLES.get(unicodedata.normalize('NFD', chr(ch))[0], 0)
            if want and holes(gs, g) < want: bad.append('%s has a hole filled in' % chr(ch))
    if len({w for w, _ in f['hmtx'].metrics.values()}) != 1: bad.append('widths differ')
    lo, hi = F.LINE
    for ch, g in cm.items():
        q = f['glyf'][g]
        if q.numberOfContours and (q.yMin * u < lo - 1 or q.yMax * u > hi + 1): bad.append('%s leaves the line box' % chr(ch))
        if q.numberOfContours and chr(ch) not in F.UPRIGHT and (q.xMin * u < -62 or q.xMax * u > (710 if ch == 0x10F else 676)): bad.append('%s leaves its cell (%d, %d)' % (chr(ch), q.xMin * u, q.xMax * u))
    for k, v in NEED.items():
        miss = [c for c in v if ord(c) not in cm]
        if miss: bad.append('missing from %s: %s' % (k, ' '.join('%s(%04X)' % (c, ord(c)) for c in miss)))
    n = f['name']
    for i in (0, 1, 2, 3, 4, 5, 6):
        if not n.getDebugName(i): bad.append('name %d is empty' % i)
    on = {r.FeatureTag for r in f['GSUB'].table.FeatureList.FeatureRecord}
    if on & {'liga', 'calt', 'clig', 'rlig'}: bad.append('ligatures are on by default')
    if 'dlig' not in on: bad.append('no ligatures to turn on')
    if 'GPOS' not in f or {r.FeatureTag for r in f['GPOS'].table.FeatureList.FeatureRecord} != {'kern'}: bad.append('the spacing of :: is missing')
    if 'gasp' not in f: bad.append('no gasp table')
    if not var and 'fpgm' not in f: bad.append('not hinted')
    if var and 'STAT' not in f: bad.append('no STAT table')
    if not f['post'].isFixedPitch or f['OS/2'].panose.bProportion != 9: bad.append('not marked as monospaced')
    return os.path.basename(path), len(cm), bad


def walk(c, n):
    out, p = [], c[0]
    for s in c[1:]:
        q = (p,) + s[1:] if s[0] == 'C' else (p, p, s[1], s[1])
        out += [_bez(q, i / n) for i in range(n)]
        p = s[-1]
    return out + [p]


def stray(a, b):
    """How far the points of one outline lie from the other, at most."""
    line = walk(b, 24)
    def off(p):
        best = 1e9
        for q, r in zip(line, line[1:] + line[:1]):
            d = (r[0] - q[0], r[1] - q[1]); l = d[0] ** 2 + d[1] ** 2
            k = 0 if l < 1e-12 else min(1, max(0, ((p[0] - q[0]) * d[0] + (p[1] - q[1]) * d[1]) / l))
            best = min(best, math.hypot(p[0] - q[0] - k * d[0], p[1] - q[1] - k * d[1]))
        return best
    return max(off(p) for p in walk(a, 6))


def between(job):
    """The greatest distance between a drawing at weight w and what the variable font makes of the masters either side."""
    w, italic = job
    hi = next(m for m in MASTERS if m > w); lo = MASTERS[MASTERS.index(hi) - 1]
    def at(x):
        F.set_weight(*F.weight(x))
        return {c: F.contours(c, italic) for c in F.GLYPHS if c not in F.ALT}
    a, b, m = at(lo), at(hi), at(w)
    t, worst = (w - lo) / (hi - lo), {}
    mix = lambda p, q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for c in m:
        made = [[mix(ca[0], cb[0])] + [(s[0],) + tuple(map(mix, s[1:], r[1:])) for s, r in zip(ca[1:], cb[1:])] for ca, cb in zip(a[c], b[c])]
        pts = lambda cs: [p for k in cs for p in [k[0]] + [q for s in k[1:] for q in s[1:]]]
        if max((math.dist(p, q) for p, q in zip(pts(made), pts(m[c]))), default=0) < FREE:
            continue                    # the control points agree, so the outlines do
        worst[c] = max(stray(x, y) for x, y in zip(made, m[c]))
    return 'weight %d%s' % (w, ' italic' if italic else ''), ['%s strays %.1f' % (c, d) for c, d in worst.items() if d > FREE]


def main():
    verbose, failed = '-v' in sys.argv, 0
    paths = sorted(glob.glob(os.path.join(OUT, 'ttf', '*.ttf')) + glob.glob(os.path.join(glob.escape(OUT), 'variable', '*.ttf')))
    if len(paths) != 12: print('expected 12 fonts in %s, found %d' % (OUT, len(paths))); failed += 1
    with ProcessPoolExecutor() as ex:
        rows = [('%s, %d characters' % (n, k), b) for n, k, b in ex.map(check, paths)]
        rows += list(ex.map(between, [(w, it) for w in (350, 475, 625) for it in (False, True)]))
    for name, bad in rows:
        failed += bool(bad)
        print('%s  %s' % ('ok  ' if not bad else 'FAIL', name) + ('' if not bad else ': %d' % len(bad)))
        for b in bad if verbose else bad[:12]: print('        ' + b)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
