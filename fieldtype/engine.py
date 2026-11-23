"""Stroke-to-outline engine.

A glyph is a set of centerline strokes. Each stroke is expanded into a filled outline whose
thickness depends on the direction of travel (vertical strokes get the stem weight V, horizontal
strokes the thinner weight H) and on an optional per-node scale (for thinning at joins). Offset
curves are fitted with cubics, then shapes are cut and unioned with skia-pathops.
"""
import math
from pathops import Path, PathOp, op
from fontTools.pens.transformPen import TransformPen


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _bez(s, t):
    m = 1 - t
    a, b, c, d = m * m * m, 3 * m * m * t, 3 * m * t * t, t * t * t
    return (a * s[0][0] + b * s[1][0] + c * s[2][0] + d * s[3][0], a * s[0][1] + b * s[1][1] + c * s[2][1] + d * s[3][1])


def _dbez(s, t):
    m = 1 - t
    a, b, c = 3 * m * m, 6 * m * t, 3 * t * t
    return (a * (s[1][0] - s[0][0]) + b * (s[2][0] - s[1][0]) + c * (s[3][0] - s[2][0]),
            a * (s[1][1] - s[0][1]) + b * (s[2][1] - s[1][1]) + c * (s[3][1] - s[2][1]))


def _split(s, t):
    p01, p12, p23 = _lerp(s[0], s[1], t), _lerp(s[1], s[2], t), _lerp(s[2], s[3], t)
    a, b = _lerp(p01, p12, t), _lerp(p12, p23, t)
    m = _lerp(a, b, t)
    return (s[0], p01, a, m), (m, b, p23, s[3])


def _unit(v):
    d = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / d, v[1] / d)


def _fit(f, t0, t1, out, depth=0):
    """Append cubic/line segments approximating f over [t0, t1] to out."""
    n = 12
    ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    pts = [f(t) for t in ts]
    p0, p3 = pts[0], pts[-1]
    chord = math.hypot(p3[0] - p0[0], p3[1] - p0[1])
    if chord < 1e-6:
        return
    ux, uy = (p3[0] - p0[0]) / chord, (p3[1] - p0[1]) / chord
    if max(abs((p[0] - p0[0]) * uy - (p[1] - p0[1]) * ux) for p in pts) < 0.15:
        out.append(('L', p3))
        return
    e = (t1 - t0) * 1e-3
    a0, a1 = f(t0 + e), f(t1 - e)
    T0, T1 = _unit((a0[0] - p0[0], a0[1] - p0[1])), _unit((p3[0] - a1[0], p3[1] - a1[1]))
    d = [0.0]
    for i in range(1, n + 1):
        d.append(d[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    us = [x / d[-1] for x in d]
    s11 = s12 = s22 = r1 = r2 = 0.0
    for u, p in zip(us, pts):
        m = 1 - u
        b0, b1, b2, b3 = m ** 3, 3 * m * m * u, 3 * m * u * u, u ** 3
        A1, A2 = (T0[0] * b1, T0[1] * b1), (-T1[0] * b2, -T1[1] * b2)
        R = (p[0] - p0[0] * (b0 + b1) - p3[0] * (b2 + b3), p[1] - p0[1] * (b0 + b1) - p3[1] * (b2 + b3))
        s11 += A1[0] * A1[0] + A1[1] * A1[1]; s12 += A1[0] * A2[0] + A1[1] * A2[1]; s22 += A2[0] * A2[0] + A2[1] * A2[1]
        r1 += A1[0] * R[0] + A1[1] * R[1]; r2 += A2[0] * R[0] + A2[1] * R[1]
    det = s11 * s22 - s12 * s12
    a = b = chord / 3
    if abs(det) > 1e-9:
        aa, bb = (r1 * s22 - r2 * s12) / det, (s11 * r2 - s12 * r1) / det
        if aa > chord * 0.02 and bb > chord * 0.02:
            a, b = aa, bb
    c1, c2 = (p0[0] + T0[0] * a, p0[1] + T0[1] * a), (p3[0] - T1[0] * b, p3[1] - T1[1] * b)
    seg = (p0, c1, c2, p3)
    err = max(math.hypot(_bez(seg, u)[0] - p[0], _bez(seg, u)[1] - p[1]) for u, p in zip(us, pts))
    if err > 0.5 and depth < 5:
        tm = (t0 + t1) / 2
        _fit(f, t0, tm, out, depth + 1)
        _fit(f, tm, t1, out, depth + 1)
    else:
        out.append(('C', c1, c2, p3))


def _reverse(start, segs):
    """Reverse a run of segments that starts at `start`; returns (new_start, new_segs)."""
    pts = [start] + [s[-1] for s in segs]
    out = []
    for i in range(len(segs) - 1, -1, -1):
        s = segs[i]
        out.append(('L', pts[i]) if s[0] == 'L' else ('C', s[2], s[1], pts[i]))
    return pts[-1], out


class Stroke:
    def __init__(self, g, x, y, w=1.0, wt=1.0):
        self.g, self.wt = g, wt
        self.pt = (x, y)
        self.segs, self.ws = [], [w]
        self.cuts, self.closed, self.ext = [], False, [0, 0]

    def _add(self, seg, w):
        self.segs.append(seg); self.ws.append(self.ws[-1] if w is None else w); self.pt = seg[3]
        return self

    def L(self, x, y, w=None):
        p0, p1 = self.pt, (x, y)
        return self._add((p0, _lerp(p0, p1, 1 / 3), _lerp(p0, p1, 2 / 3), p1), w)

    def C(self, c1, c2, p, w=None):
        return self._add((self.pt, c1, c2, p), w)

    def A(self, x, y, first, k=None, w=None, t=None):
        """Quarter turn to (x, y). first='h' leaves horizontally and arrives vertically; 'v' the reverse."""
        k = max(self.g.K if k is None else k, getattr(self.g.P, 'KMIN', 0))  # KMIN: floor used by variant builds
        x0, y0 = self.pt
        if first == 'h':
            seg = ((x0, y0), (x0 + k * (x - x0), y0), (x, y - k * (y - y0)), (x, y))
        else:
            seg = ((x0, y0), (x0, y0 + k * (y - y0)), (x - k * (x - x0), y), (x, y))
        if t is not None:
            seg = _split(seg, t)[0]
        return self._add(seg, w)

    def close(self):
        self.closed = True
        return self

    def extend(self, a=0, b=0):
        self.ext = [a, b]
        return self

    def cut(self, x0, y0, x1, y1):
        self.cuts.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        return self

    def cutpoly(self, pts):
        self.cuts.append(list(pts))
        return self

    def clip(self, contours):
        """Keep only the part of this stroke that lies inside the given contours."""
        self.clips = getattr(self, 'clips', []) + [contours]
        return self

    def contours(self):
        P = self.g.P
        segs, ws = list(self.segs), list(self.ws)
        if not self.closed:
            if self.ext[0]:
                p = segs[0][0]; T = _unit(_dbez(segs[0], 0)); q = (p[0] - T[0] * self.ext[0], p[1] - T[1] * self.ext[0])
                segs.insert(0, (q, _lerp(q, p, 1 / 3), _lerp(q, p, 2 / 3), p)); ws.insert(0, ws[0])
            if self.ext[1]:
                p = segs[-1][3]; T = _unit(_dbez(segs[-1], 1)); q = (p[0] + T[0] * self.ext[1], p[1] + T[1] * self.ext[1])
                segs.append((p, _lerp(p, q, 1 / 3), _lerp(p, q, 2 / 3), q)); ws.append(ws[-1])
        mult = self.wt * self.g.wt
        g = self.g
        H = P.H * g.hs
        sl = g.slant()
        if sl:
            segs = [_slant_seg(seg, g) for seg in segs]
            cosa = 1 / math.hypot(1, sl)

        def side(i, sgn):
            s, w0, w1 = segs[i], ws[i], ws[i + 1]
            def f(t):
                c = _bez(s, t); T = _unit(_dbez(s, min(max(t, 1e-4), 1 - 1e-4)))
                sc = w0 + (w1 - w0) * (t * t * (3 - 2 * t))
                if not sl:
                    hw = 0.5 * (H + (P.V - H) * T[1] * T[1]) * sc * mult
                    return (c[0] - T[1] * hw * sgn, c[1] + T[0] * hw * sgn)
                # Slanted: offset along the slanted image of the upright normal, so stems keep their width and
                # flat ends, then rescale so the thickness depends only on how steep the stroke is, not on
                # which way it leans. A plain slant fattens strokes leaning back and thins those leaning forward.
                U = _unit(g.lin(T, -1))                         # the direction this was before the slant
                hw = 0.5 * (H + (P.V - H) * U[1] * U[1]) * sc * mult
                o = g.lin((-U[1] * hw * sgn, U[0] * hw * sgn))
                u = min(1.0, T[1] * T[1] / (cosa * cosa))
                want = 0.5 * (H + (P.V * cosa - H) * u) * sc * mult
                have = abs(o[0] * T[1] - o[1] * T[0])
                k = want / have if have > 1e-9 else 1.0
                return (c[0] + o[0] * k, c[1] + o[1] * k)
            return f

        left, right = [], []
        for i in range(len(segs)):
            _fit(side(i, 1), 0, 1, left)
            _fit(side(i, -1), 0, 1, right)
        l0, r0 = side(0, 1)(0), side(0, -1)(0)
        if self.closed:
            rs, rsegs = _reverse(r0, right)
            return [[l0] + left, [rs] + rsegs]
        rs, rsegs = _reverse(r0, right)
        return [[l0] + left + [('L', rs)] + rsegs]


def _roundness(a):
    """Handle length, as a share of the tangent leg, that makes a circular arc turning through angle a."""
    return (4 / 3) * math.tan(a / 4) / math.tan(a / 2)


def _slant_seg(seg, g):
    """Slant a centreline segment. Slanting turns each quarter turn into a turn of more or less than 90 degrees;
    left alone, the tighter ones (top right, bottom left) come out pinched and the others slack. Rescaling the
    handles to the new angle keeps every corner as round as it was."""
    q = [g.sh(p) for p in seg]
    def turn(s):
        a, b = (s[1][0] - s[0][0], s[1][1] - s[0][1]), (s[3][0] - s[2][0], s[3][1] - s[2][1])
        la, lb = math.hypot(*a), math.hypot(*b)
        if la < 1e-6 or lb < 1e-6:
            return 0
        return math.acos(max(-1.0, min(1.0, (a[0] * b[0] + a[1] * b[1]) / (la * lb))))
    t0, t1 = turn(seg), turn(q)
    if t0 < 0.3 or t1 < 0.3 or t0 > 2.6 or t1 > 2.6:
        return tuple(q)
    r = _roundness(t1) / _roundness(t0)
    return (q[0], _lerp(q[0], q[1], r), _lerp(q[3], q[2], r), q[3])


class Raw:
    """A shape given directly as contours: [start, ('L', p) | ('C', c1, c2, p), ...]."""
    def __init__(self, contours):
        self._c, self.cuts = contours, []

    def contours(self):
        return self._c

    def cut(self, x0, y0, x1, y1):
        self.cuts.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        return self


def _path(contours):
    p = Path(); pen = p.getPen()
    for c in contours:
        pen.moveTo(c[0])
        for s in c[1:]:
            if s[0] == 'L': pen.lineTo(s[1])
            else: pen.curveTo(s[1], s[2], s[3])
        pen.closePath()
    return p


def blob_contours(x0, y0, x1, y1, k=0.86):
    """A filled superellipse-like shape filling the box."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    a, b = (x1 - x0) / 2 * k, (y1 - y0) / 2 * k
    return [[(cx, y1), ('C', (cx + a, y1), (x1, cy + b), (x1, cy)), ('C', (x1, cy - b), (cx + a, y0), (cx, y0)),
             ('C', (cx - a, y0), (x0, cy - b), (x0, cy)), ('C', (x0, cy + b), (cx - a, y1), (cx, y1))]]


class Glyph:
    def __init__(self, P, wt=1.0):
        self.P, self.wt, self.shapes, self.matrix, self.width = P, wt, [], None, P.W
        self.hs = 1.0      # horizontal strokes can be made lighter than the weight's own, glyph by glyph
        self.K = P.K

    def S(self, x, y, w=1.0, wt=1.0):
        s = Stroke(self, x, y, w, wt); self.shapes.append(s)
        return s

    def stem(self, x, y0, y1, wt=1.0):
        return self.S(x, y0, wt=wt).L(x, y1)

    def bar(self, x0, x1, y, wt=1.0):
        return self.S(x0, y, wt=wt).L(x1, y)

    def line(self, x0, y0, x1, y1, wt=1.0, ext=60):
        a, b = ext if isinstance(ext, tuple) else (ext, ext)
        return self.S(x0, y0, wt=wt).L(x1, y1).extend(a, b)

    def ring(self, x0, y0, x1, y1, wt=1.0, k=None):
        """Closed bowl whose OUTER edge fills the box (x0, y0, x1, y1)."""
        P = self.P; hv, hh = P.V * wt * self.wt / 2, P.H * self.hs * wt * self.wt / 2
        l, r, b, t = x0 + hv, x1 - hv, y0 + hh, y1 - hh
        cx, cy = (l + r) / 2, (b + t) / 2
        return self.S(cx, t, wt=wt).A(r, cy, 'h', k).A(cx, b, 'v', k).A(l, cy, 'h', k).A(cx, t, 'v', k).close()

    def slant(self):
        return getattr(self.P, 'SL', 0)

    def _m(self, p, linear=False):
        a, b, c, d, e, f = self.matrix
        return (a * p[0] + c * p[1] + (0 if linear else e), b * p[0] + d * p[1] + (0 if linear else f))

    def sh(self, p):
        """Slant a point. Shapes are slanted before the glyph's own mirror or rotation is applied, so the slant
        is taken through it (these matrices are their own inverses)."""
        sl = self.slant()
        if not sl:
            return p
        if self.matrix:
            p = self._m(p)
        p = (p[0] + sl * (p[1] - self.P.XH / 2), p[1])
        return self._m(p) if self.matrix else p

    def lin(self, v, sign=1):
        """Slant a direction; sign=-1 undoes it."""
        sl = self.slant() * sign
        if self.matrix:
            v = self._m(v, True)
        v = (v[0] + sl * v[1], v[1])
        return self._m(v, True) if self.matrix else v

    def _shc(self, contours):
        if not self.slant():
            return contours
        return [[self.sh(c[0])] + [(s[0],) + tuple(self.sh(q) for q in s[1:]) for s in c[1:]] for c in contours]

    def blob(self, x0, y0, x1, y1, k=0.86):
        r = Raw(blob_contours(x0, y0, x1, y1, k))
        self.shapes.append(r)
        return r

    def poly(self, pts, wt=1.0):
        """A polyline of straight strokes with sharp mitred corners."""
        P = self.P
        def side(sgn):
            lines = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                d = _unit((x1 - x0, y1 - y0))
                h = 0.5 * (P.H * self.hs + (P.V - P.H * self.hs) * d[1] * d[1]) * wt * self.wt * sgn
                lines.append(((x0 - d[1] * h, y0 + d[0] * h), (x1 - d[1] * h, y1 + d[0] * h), d))
            out = [lines[0][0]]
            for (a0, a1, da), (b0, b1, db) in zip(lines, lines[1:]):
                den = da[0] * db[1] - da[1] * db[0]
                if abs(den) < 1e-9:
                    out.append(a1)
                else:
                    t = ((b0[0] - a0[0]) * db[1] - (b0[1] - a0[1]) * db[0]) / den
                    out.append((a0[0] + da[0] * t, a0[1] + da[1] * t))
            out.append(lines[-1][1])
            return out
        l, r = side(1), side(-1)
        c = l + r[::-1]
        shape = Raw([[c[0]] + [('L', q) for q in c[1:]]])
        self.shapes.append(shape)
        return shape

    def rect(self, x0, y0, x1, y1):
        r = Raw([[(x0, y0), ('L', (x1, y0)), ('L', (x1, y1)), ('L', (x0, y1))]])
        self.shapes.append(r)
        return r

    def rot180(self, cx=None, cy=None):
        cx = self.P.W / 2 if cx is None else cx
        cy = self.P.XH / 2 if cy is None else cy
        self.matrix = (-1, 0, 0, -1, 2 * cx, 2 * cy)

    def mirror(self):
        self.matrix = (-1, 0, 0, 1, self.P.W, 0)

    def flip(self, cy):
        self.matrix = (1, 0, 0, -1, 0, 2 * cy)

    def path(self):
        total = Path()
        for s in self.shapes:
            p = _path(self._shc(s.contours()) if isinstance(s, Raw) else s.contours())
            p.simplify(fix_winding=True, keep_starting_points=False)
            for c in s.cuts:
                p = op(p, _path(self._shc([[c[0]] + [('L', q) for q in c[1:]]])), PathOp.DIFFERENCE, fix_winding=True)
            for c in getattr(s, 'clips', []):
                p = op(p, _path(self._shc(c)), PathOp.INTERSECTION, fix_winding=True)
            total = op(total, p, PathOp.UNION, fix_winding=True)
        if self.matrix:
            out = Path()
            total.draw(TransformPen(out.getPen(), self.matrix))
            out.simplify(fix_winding=True, keep_starting_points=False)
            total = out
        if any(abs(c.area) < 120 for c in total.contours):      # pinholes and specks left where strokes just touch
            keep = Path()
            for c in total.contours:
                if abs(c.area) >= 120:
                    c.draw(keep.getPen())
            total = keep
        return total
