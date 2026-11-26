"""Build build/FieldMono-Variable.ttf: Field Mono as one font with a weight axis (300 to 700).

The static weights come straight out of the stroke engine, whose outlines have a different point structure at each
weight (curves are fitted adaptively, shapes are cut and merged). A variable font needs the same structure in every
master, so each glyph is re-described here in a common form: its contours are matched across the masters, split at
their corners, and every stretch between two corners is refitted with the same number of curves in every master.
"""
import math, os, sys
from fontTools import cu2qu, varLib
from fontTools.agl import UV2AGL
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.scaleUpem import scale_upem
import build
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fieldtype import mono

MASTERS = [300, 400, 500, 600, 700]
REF = MASTERS.index(400)
CORNER = math.radians(18)     # a node whose direction turns more than this is a corner
TOL = 0.5                     # refitted curves stay within this distance of the engine's outline
QTOL = 0.5                    # and their quadratic form within this of the cubics


# ---------------------------------------------------------------- geometry

def _sub(a, b): return (a[0] - b[0], a[1] - b[1])
def _add(a, b): return (a[0] + b[0], a[1] + b[1])
def _mul(a, k): return (a[0] * k, a[1] * k)
def _dot(a, b): return a[0] * b[0] + a[1] * b[1]
def _len(a): return math.hypot(a[0], a[1])
def _unit(a):
    n = _len(a)
    return (a[0] / n, a[1] / n) if n > 1e-9 else (0.0, 0.0)


def _pt(s, t):
    if s[0] == 'L':
        return _add(s[1], _mul(_sub(s[2], s[1]), t))
    u = 1 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return (a * s[1][0] + b * s[2][0] + c * s[3][0] + d * s[4][0], a * s[1][1] + b * s[2][1] + c * s[3][1] + d * s[4][1])


def _tan0(s):
    for q in s[2:]:
        if _len(_sub(q, s[1])) > 1e-3:
            return _unit(_sub(q, s[1]))
    return (0.0, 0.0)


def _tan1(s):
    for q in reversed(s[1:-1]):
        if _len(_sub(s[-1], q)) > 1e-3:
            return _unit(_sub(s[-1], q))
    return (0.0, 0.0)


def _split(s, t):
    if s[0] == 'L':
        m = _pt(s, t)
        return ('L', s[1], m), ('L', m, s[2])
    lerp = lambda a, b: _add(a, _mul(_sub(b, a), t))
    p0, p1, p2, p3 = s[1:]
    a, b, c = lerp(p0, p1), lerp(p1, p2), lerp(p2, p3)
    d, e = lerp(a, b), lerp(b, c)
    f = lerp(d, e)
    return ('C', p0, a, d, f), ('C', f, e, c, p3)


def _rev(c):
    return [(s[0],) + tuple(reversed(s[1:])) for s in reversed(c)]


def _area(c):
    a = 0.0
    for s in c:
        pts = [_pt(s, i / 8) for i in range(9)]
        for p, q in zip(pts, pts[1:]):
            a += p[0] * q[1] - q[0] * p[1]
    return a / 2


def _box(c):
    xs = [p[0] for s in c for p in s[1:]]; ys = [p[1] for s in c for p in s[1:]]
    return (min(xs), min(ys), max(xs), max(ys))


def _apart(a, b):
    """How unlike two contours are in place and size: an outer contour and its counter share a centre."""
    return sum(abs(x - y) for x, y in zip(_box(a), _box(b)))


# ---------------------------------------------------------------- one master's outline, as contours of segments

def contours(ch, dx, sl=0):
    """The glyph as the static build draws it at the current weight: a list of closed contours, each a list of
    ('L', p0, p1) and ('C', p0, c1, c2, p3) segments. sl slants it (the italic), pivoting at half x-height."""
    rec = RecordingPen()
    build._draw(ch, rec, mono.P.XS, sl)
    return structure(rec, dx)


def structure(rec, dx=0):
    """A recorded outline as contours of segments, moved dx to the right and cleaned of pathops' debris."""
    out, cur, start, pos = [], None, None, None
    for op, a in rec.value:
        if op == 'moveTo':
            cur, start, pos = [], a[0], a[0]
        elif op == 'lineTo':
            cur.append(('L', pos, a[0])); pos = a[0]
        elif op == 'curveTo':
            cur.append(('C', pos, a[0], a[1], a[2])); pos = a[2]
        elif op in ('closePath', 'endPath'):
            if _len(_sub(pos, start)) > 1e-6:
                cur.append(('L', pos, start))
            out.append(cur)
    clean = []
    for c in out:
        c = [tuple([s[0]] + [(p[0] + dx, p[1]) for p in s[1:]]) for s in c]
        # drop the specks pathops leaves behind, closing the gap by moving the next segment's start back
        keep = []
        for s in c:
            if _len(_sub(s[-1], s[1])) < 0.6 and (s[0] == 'L' or max(_len(_sub(q, s[1])) for q in s[2:]) < 0.6):
                continue
            keep.append(s)
        for i, s in enumerate(keep):
            prev = keep[i - 1]
            if prev[-1] != s[1]:
                keep[i] = (s[0], prev[-1]) + s[2:]
        if len(keep) >= 2 and abs(_area(keep)) > 20:      # and the slivers
            clean.append(keep)
    return clean


def corners(c):
    """Indices of the segments that start at a corner."""
    out = []
    for i, s in enumerate(c):
        a, b = _tan1(c[i - 1]), _tan0(s)
        if math.acos(max(-1.0, min(1.0, _dot(a, b)))) > CORNER:
            out.append(i)
    return out


def _start_smooth(c):
    """A contour with no corners starts at its topmost point (rightmost of them if the top is flat)."""
    best = None
    for i, s in enumerate(c):
        for j in range(65):
            t = j / 64; p = _pt(s, t); v = p[1] + 1e-3 * p[0]
            if best is None or v > best[0] + 1e-9:
                best = (v, i, t)
    _, i, t = best
    if t < 1e-6:
        return c[i:] + c[:i]
    if t > 1 - 1e-6:
        return c[i + 1:] + c[:i + 1]
    a, b = _split(c[i], t)
    return [b] + c[i + 1:] + c[:i] + [a]


def own_spans(c):
    """The stretches between a contour's own corners, each (start point, segments); None if it has no corners."""
    idx = corners(c)
    if not idx:
        return None
    out = []
    for k, i in enumerate(idx):
        n = (idx[(k + 1) % len(idx)] - i) % len(c) or len(c)
        segs = (c[i:] + c[:i])[:n]
        out.append((segs[0][1], segs))
    return out


def _nearest(segs, q):
    """(segment index, t) of the point on the segments nearest to q."""
    best = (1e18, 0, 0.0)
    for i, s in enumerate(segs):
        if s[0] == 'L':
            ab = _sub(s[2], s[1]); l2 = _dot(ab, ab)
            t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, _dot(_sub(q, s[1]), ab) / l2))
        else:
            t = min((j / 32 for j in range(33)), key=lambda t: _len(_sub(_pt(s, t), q)))
            lo, hi = max(0.0, t - 1 / 32), min(1.0, t + 1 / 32)
            for _ in range(30):
                a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
                if _len(_sub(_pt(s, a), q)) < _len(_sub(_pt(s, b), q)): hi = b
                else: lo = a
            t = (lo + hi) / 2
        d = _len(_sub(_pt(s, t), q))
        if d < best[0] - 1e-9:
            best = (d, i, t)
    return best[1], best[2]


def _length(segs):
    return sum(_len(_sub(_pt(s, (j + 1) / 8), _pt(s, j / 8))) for s in segs for j in range(8))


def _cut(span, q, frac=None):
    """Split a stretch at its point nearest q. Either half may come out empty: a corner that has closed up.
    When the stretch is a whole loop its two ends are the same point, and if q falls there frac (how far round the
    cut is expected) says which end is meant."""
    start, segs = span
    if not segs:
        return (start, []), (start, [])
    i, t = _nearest(segs, q)
    if frac is not None and _len(_sub(segs[-1][-1], start)) < 1 and _len(_sub(_pt(segs[i], t), start)) < 3:
        return ((start, segs), (start, [])) if frac > 0.5 else ((start, []), (start, segs))
    if t < 1e-4: a, b = segs[:i], segs[i:]
    elif t > 1 - 1e-4: a, b = segs[:i + 1], segs[i + 1:]
    else:
        x, y = _split(segs[i], t); a, b = segs[:i] + [x], [y] + segs[i + 1:]
    return (start, a), ((a[-1][-1] if a else start), b)


def _loop_spans(c, other):
    """A contour with no corners of its own, split at its points nearest to the corners of another weight, whose
    stretches are given."""
    qs = [s[0] for s in other]; lens = [_length(s[1]) for s in other]
    i, t = _nearest(c, qs[0])
    if t < 1e-4: segs = c[i:] + c[:i]
    elif t > 1 - 1e-4: segs = c[i + 1:] + c[:i + 1]
    else:
        a, b = _split(c[i], t); segs = [b] + c[i + 1:] + c[:i] + [a]
    out, rest = [], (segs[0][1], segs)
    for k in range(1, len(qs)):
        a, rest = _cut(rest, qs[k], lens[k - 1] / max(sum(lens[k - 1:]), 1e-9)); out.append(a)
    return out + [rest]


GAP, FAR = 30.0, 90.0     # cost of a corner with no partner at the other weight; partners are never further apart than FAR


def _fit_box(pts, src, dst):
    """Points moved from one bounding box into another."""
    sx = (dst[2] - dst[0]) / max(src[2] - src[0], 1e-9); sy = (dst[3] - dst[1]) / max(src[3] - src[1], 1e-9)
    return [(dst[0] + (x - src[0]) * sx, dst[1] + (y - src[1]) * sy) for x, y in pts]


def _align(A, B, boxA=None, boxB=None):
    """Pair up the corners of one contour at two weights, in order round the contour, leaving unpaired the ones that
    exist at only one of them. Returns ('M', i, j) / ('A', i, None) / ('B', None, j) steps, starting with a pair.
    Given the two contours' boxes, corners are compared by where they sit in their own contour, so that a letter
    which widens a great deal with the weight (the sans's w at Black) still pairs up."""
    n, m = len(A), len(B)
    if boxA and boxB:
        B = _fit_box(B, boxB, boxA)
    best = None
    for r in range(m):
        Br = [(j + r) % m for j in range(m)]
        D = [[1e18] * (m + 1) for _ in range(n + 1)]; back = [[None] * (m + 1) for _ in range(n + 1)]
        D[0][0] = 0.0
        for i in range(n + 1):
            for j in range(m + 1):
                d = D[i][j]
                if d >= 1e18: continue
                if i < n and d + GAP < D[i + 1][j]: D[i + 1][j] = d + GAP; back[i + 1][j] = ('A', i, None)
                if j < m and d + GAP < D[i][j + 1]: D[i][j + 1] = d + GAP; back[i][j + 1] = ('B', None, Br[j])
                if i < n and j < m:
                    c = _len(_sub(A[i], B[Br[j]]))
                    if c < FAR and d + c < D[i + 1][j + 1]: D[i + 1][j + 1] = d + c; back[i + 1][j + 1] = ('M', i, Br[j])
        if best is None or D[n][m] < best[0]:
            ops, i, j = [], n, m
            while (i, j) != (0, 0):
                o = back[i][j]; ops.append(o)
                if o[0] != 'B': i -= 1
                if o[0] != 'A': j -= 1
            best = (D[n][m], ops[::-1])
    ops = best[1]
    first = next((k for k, o in enumerate(ops) if o[0] == 'M'), None)
    return None if first is None else ops[first:] + ops[:first]


def _apply(spans, ops, own, target):
    """Rebuild one weight's stretches to follow the paired-up corner list: its own corners keep their stretch, and a
    corner it lacks is added where its outline passes nearest to that corner at the other weight."""
    out, cur = [], None
    for o in ops:
        if o[0] in ('M', own):
            if cur is not None: out.append(cur)
            cur = spans[o[1] if own == 'A' else o[2]]
        else:
            a, cur = _cut(cur, target(o)); out.append(a)
    return out + [cur]


def shared_spans(cs):
    """cs: one contour at each master weight. Returns its stretches at each weight, the same number in the same order,
    or None if the corners cannot be paired up."""
    own = [own_spans(c) for c in cs]
    st = [None] * len(cs)
    order = list(range(REF, len(cs))) + list(range(REF - 1, -1, -1))
    done = []
    for k in order:
        if not done:
            st[k] = own[k]
        else:
            A, B = st[k - 1 if k > REF else k + 1], own[k]
            if A is None and B is not None:
                for d in done: st[d] = _loop_spans(cs[d], B)
                st[k] = B
            elif A is not None and B is None:
                st[k] = _loop_spans(cs[k], A)
            elif A is not None:
                ops = _align([s[0] for s in A], [s[0] for s in B], _box(cs[k - 1 if k > REF else k + 1]), _box(cs[k]))
                if ops is None:
                    return None
                for d in done: st[d] = _apply(st[d], ops, 'A', lambda o: B[o[2]][0])
                st[k] = _apply(B, ops, 'B', lambda o: A[o[1]][0])
        done.append(k)
    if st[REF] is None:
        st = []
        for c in cs:
            segs = _start_smooth(c); st.append([(segs[0][1], segs)])
    return st


# ---------------------------------------------------------------- refitting a stretch with a fixed number of curves

def _sample(span):
    """Dense points along a stretch, with the distance travelled to each."""
    pts = [span[0][1]]
    for s in span:
        n = 1 if s[0] == 'L' else 24
        pts += [_pt(s, j / n) for j in range(1, n + 1)]
    d = [0.0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + _len(_sub(q, p)))
    return pts, d


def _at(pts, d, x):
    """Point at distance x along the sampled stretch."""
    x = min(max(x, 0.0), d[-1])
    lo, hi = 0, len(d) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if d[m] <= x: lo = m
        else: hi = m
    seg = d[hi] - d[lo]
    return _add(pts[lo], _mul(_sub(pts[hi], pts[lo]), (x - d[lo]) / seg if seg > 1e-12 else 0.0))


def _fit_piece(P, p0, p3, t0, t1):
    """Least-squares cubic through the points P from p0 to p3, leaving along t0 and arriving along t1."""
    chord = _len(_sub(p3, p0))
    u = [0.0]
    for a, b in zip(P, P[1:]):
        u.append(u[-1] + _len(_sub(b, a)))
    if u[-1] < 1e-9:
        return ('C', p0, p0, p3, p3)
    u = [x / u[-1] for x in u]
    back = _mul(t1, -1)
    c00 = c01 = c11 = x0 = x1 = 0.0
    for p, t in zip(P, u):
        s = 1 - t
        b0, b1, b2, b3 = s * s * s, 3 * s * s * t, 3 * s * t * t, t * t * t
        a0, a1 = _mul(t0, b1), _mul(back, b2)
        r = _sub(p, _add(_mul(p0, b0 + b1), _mul(p3, b2 + b3)))
        c00 += _dot(a0, a0); c01 += _dot(a0, a1); c11 += _dot(a1, a1); x0 += _dot(r, a0); x1 += _dot(r, a1)
    det = c00 * c11 - c01 * c01
    al0 = al1 = chord / 3
    if abs(det) > 1e-9:
        s0, s1 = (x0 * c11 - x1 * c01) / det, (c00 * x1 - c01 * x0) / det
        if s0 > chord * 0.01 and s1 > chord * 0.01 and s0 < chord * 3 and s1 < chord * 3:
            al0, al1 = s0, s1
    return ('C', p0, _add(p0, _mul(t0, al0)), _add(p3, _mul(back, al1)), p3)


def _dist_to_poly(p, pts):
    best = 1e18
    for a, b in zip(pts, pts[1:]):
        ab = _sub(b, a); l2 = _dot(ab, ab)
        t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, _dot(_sub(p, a), ab) / l2))
        best = min(best, _len(_sub(p, _add(a, _mul(ab, t)))))
    return best


def _refit(span, n):
    """The stretch as n cubics of equal length. Returns (cubics, worst distance from the original)."""
    pts, d = _sample(span)
    total = d[-1]
    eps = max(total / 2000, 0.02)
    def tangent(x):
        return _unit(_sub(_at(pts, d, x + eps), _at(pts, d, x - eps)))
    out, worst = [], 0.0
    for j in range(n):
        a, b = total * j / n, total * (j + 1) / n
        p0, p3 = (span[0][1] if j == 0 else _at(pts, d, a)), (span[-1][-1] if j == n - 1 else _at(pts, d, b))
        t0 = _tan0(span[0]) if j == 0 else tangent(a)
        t1 = _tan1(span[-1]) if j == n - 1 else tangent(b)
        P = [p0] + [q for q, x in zip(pts, d) if a + 1e-9 < x < b - 1e-9] + [p3]
        if len(P) < 6:
            P = [_at(pts, d, a + (b - a) * k / 8) for k in range(9)]; P[0], P[-1] = p0, p3
        c = _fit_piece(P, p0, p3, t0, t1)
        out.append(c)
        worst = max([worst] + [_dist_to_poly(_pt(c, k / 12), P) for k in range(1, 12)])
    return out, worst


def _straight(start, segs, end):
    return all(s[0] == 'L' for s in segs) or max(_dist_to_poly(p, [start, end]) for s in segs for p in s[1:]) < 0.05


def common(masters):
    """masters: the same glyph's contours at each weight. Returns the glyph at each weight as contours of pieces with
    one shared structure, each piece ('L', p0, p1) or ('Q', p0, off..., p1); or a string saying what did not match."""
    ref = masters[REF]
    if any(len(m) != len(ref) for m in masters):
        return 'contour counts ' + '/'.join(str(len(m)) for m in masters)
    matched = []
    for m in masters:
        left = list(m); row = []
        for c in ref:
            k = min(range(len(left)), key=lambda i: _apart(left[i], c))
            o = left.pop(k)
            row.append(_rev(o) if (_area(o) > 0) != (_area(c) > 0) else o)
        matched.append(row)
    out = [[] for _ in masters]
    for ci in range(len(ref)):
        st = shared_spans([row[ci] for row in matched])
        if st is None:
            return 'corners of contour %d cannot be paired up' % ci
        pieces = [[] for _ in masters]
        ns = len(st[0])
        for si in range(ns):
            group = [(m[si][0], m[si][1], m[(si + 1) % ns][0]) for m in st]
            if all(_straight(*g) for g in group):
                for k, g in enumerate(group):
                    pieces[k].append(('L', g[0], g[2]))
                continue
            n = max(len(g[1]) for g in group)
            while True:
                fits = [_refit(g[1], n) if g[1] else ([('C', g[0], g[0], g[0], g[0])] * n, 0.0) for g in group]
                if max(f[1] for f in fits) <= TOL or n >= 24:
                    break
                n += max(1, n // 3)
            for j in range(n):
                quads = cu2qu.curves_to_quadratic([f[0][j][1:] for f in fits], [QTOL] * len(fits))
                for k, q in enumerate(quads):
                    pieces[k].append(('Q',) + tuple(q))
        for k in range(len(masters)):
            out[k].append(pieces[k])
    return out


# ---------------------------------------------------------------- fonts

def _name(ch):
    return build.glyph_name(ch)


FINE = 4      # the variable font's grid: units per engine unit


def _glyph(conts, k=1):
    pen = TTGlyphPen(None)
    rp = ReverseContourPen(pen)        # the engine draws counter-clockwise outers; TrueType wants them clockwise
    up = lambda p: (p[0] * k, p[1] * k)
    for c in conts:
        rp.moveTo(up(c[0][1]))
        for s in c:
            if s[0] == 'L': rp.lineTo(up(s[-1]))
            else: rp.qCurveTo(*[up(q) for q in s[2:]])
        rp.closePath()
    return pen.glyph(dropImpliedOnCurves=False)


def fine(font, conts):
    """Put a master on a grid FINE times finer and redraw its glyphs there. The refitted curves are short, and
    rounded to whole units on a 1000 grid their joins kink by a few degrees, which shows at large sizes."""
    scale_upem(font, font['head'].unitsPerEm * FINE)
    glyf, hmtx = font['glyf'], font['hmtx']
    for name, c in conts.items():
        g = _glyph(c, FINE)
        glyf[name] = g
        if g.numberOfContours:
            g.recalcBounds(glyf)
            hmtx[name] = (hmtx[name][0], g.xMin)
    return font


def _master(glyphs, adv, family, wght, italic=False):
    P = mono.P
    names = ['.notdef'] + [_name(ch) for ch in sorted(glyphs)] + ['LIG']
    dx = (adv - P.W) / 2
    sl = math.tan(math.radians(mono.SLANT)) if italic else 0
    box = lambda c: [[('L', p, q) for p, q in zip(c, c[1:] + c[:1])]]
    sh = lambda c: [(x + dx + sl * (y - P.XH / 2), y) for x, y in c]
    nd = box(sh([(60, 0), (540, 0), (540, 700), (60, 700)])) + box(sh([(120, 60), (120, 640), (480, 640), (480, 60)]))
    glyf = {'.notdef': _glyph(nd)}
    glyf.update({_name(ch): _glyph(g) for ch, g in glyphs.items()})
    glyf['LIG'] = _glyph([])
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({ord(ch): _name(ch) for ch in glyphs if ch not in mono.NAMES})
    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics({n: (adv, glyf[n].xMin if glyf[n].numberOfContours else 0) for n in names})
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    fb.setupNameTable({'familyName': family, 'styleName': 'Italic' if italic else 'Regular'})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=260,
                sxHeight=P.XH, sCapHeight=P.CAP, xAvgCharWidth=round(adv), usWeightClass=wght, fsSelection=1 if italic else 0x40)
    fb.font['head'].macStyle = 2 if italic else 0
    fb.setupPost(isFixedPitch=1, italicAngle=-mono.SLANT if italic else 0, underlinePosition=-120, underlineThickness=round(mono.REG[1]))
    return fine(fb.font, {'.notdef': nd, **{_name(ch): g for ch, g in glyphs.items()}})


def outlines(italic=False):
    """Every glyph at every master weight, in the engine's own structure: {ch: [contours at each master]}.
    italic slants them and draws the italic letterforms (mono.ITALIC) in place of the upright ones."""
    P = mono.P
    dx = (P.ADV - P.W) / 2
    sl = math.tan(math.radians(mono.SLANT)) if italic else 0
    swap = mono.ITALIC if italic else {}
    out = {ch: [] for ch in mono.GLYPHS if ch not in mono.ALT}
    mono.ITAL = italic
    try:
        for w in MASTERS:
            mono.set_weight(*mono.weight(w))
            for ch in out:
                out[ch].append(contours(swap.get(ch, ch), dx, sl))
    finally:
        mono.ITAL = False; mono.set_weight(*mono.REG)
    return out


def build_variable(family='Field Mono', verbose=True, italic=False):
    raw = outlines(italic)
    glyphs, failed = [dict() for _ in MASTERS], {}
    for ch in sorted(raw):
        r = common(raw[ch])
        if isinstance(r, str):
            failed[ch] = r
            continue
        for k in range(len(MASTERS)):
            glyphs[k][ch] = r[k]
    if failed:
        for ch, why in failed.items():
            print('  %r: %s' % (ch, why), file=sys.stderr)
        raise SystemExit('%d glyphs do not share a structure across the weights' % len(failed))
    doc = DesignSpaceDocument()
    axis = AxisDescriptor(); axis.name, axis.tag, axis.minimum, axis.default, axis.maximum = 'Weight', 'wght', MASTERS[0], 400, MASTERS[-1]
    doc.addAxis(axis)
    for k, w in enumerate(MASTERS):
        s = SourceDescriptor(); s.font = _master(glyphs[k], mono.P.ADV, family, w, italic); s.location = {'Weight': w}; s.name = 'master %d' % w
        doc.addSource(s)
    for name, w in mono.WEIGHTS.items():
        if italic:
            name = 'Italic' if name == 'Regular' else name + ' Italic'
        i = InstanceDescriptor(); i.familyName, i.styleName, i.location = family, name, {'Weight': w}
        i.postScriptFontName = family.replace(' ', '') + '-' + name.replace(' ', '')
        doc.addInstance(i)
    vf, _, _ = varLib.build(doc)
    addOpenTypeFeaturesFromString(vf, mono.ligature_features())
    path = os.path.join(build.OUT, family.replace(' ', '') + ('-Italic' if italic else '') + '-Variable.ttf')
    os.makedirs(build.OUT, exist_ok=True)
    vf.save(path)
    return path


if __name__ == '__main__':
    print(build_variable()); print(build_variable(italic=True))
