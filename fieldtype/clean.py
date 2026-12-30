"""Clean outlines from strokes.

Every segment of a centreline becomes exactly one curve (or line) on each side, sharing the centreline's tangents at its
ends, so:

  - joins are smooth by construction, and at the extremes the handles are exactly horizontal or vertical, which survives
    rounding to the font's grid;
  - a glyph has the same points at every weight, so the variable font interpolates the drawing itself;
  - ends are trimmed on the curve (trim0, trim1), not cut out of the finished shape.

A glyph is a list of overlapping closed contours. The static fonts merge them; the variable font keeps them.
"""
import math
from pathops import Path

FAR = 4000.0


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


def _cross(p, d, q, e):
    """Where the line through p along d meets the line through q along e, or None if they are parallel."""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-9:
        return None
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return (p[0] + d[0] * t, p[1] + d[1] * t)


def _turn(f, p0, p3, t0, t1):
    """One curve for the edge of a turn: it leaves p0 along t0, reaches p3 along t1, and passes through the edge's
    midpoint. The handles take the same share of each leg, as in the centreline."""
    q = _cross(p0, t0, p3, t1)
    m = _lerp(p0, p3, 0.5)
    ax, ay = q[0] - m[0], q[1] - m[1]
    p = f(0.5)
    k = ((p[0] - m[0]) * ax + (p[1] - m[1]) * ay) / (ax * ax + ay * ay) * 4 / 3
    k = min(max(k, 0.30), 0.985)
    return ('C', _lerp(p0, q, k), _lerp(p3, q, k), p3)


def _free(f, p0, p3, t0, t1):
    """One least-squares curve for any other edge, with its end directions fixed."""
    n = 32
    P = [f(i / n) for i in range(n + 1)]
    chord = math.dist(p0, p3)
    d = [0.0]
    for a, b in zip(P, P[1:]):
        d.append(d[-1] + math.dist(a, b))
    us = [x / d[-1] for x in d]
    a = b = chord / 3
    for _ in range(12):
        s11 = s12 = s22 = r1 = r2 = 0.0
        for u, p in zip(us, P):
            m = 1 - u
            b0, b1, b2, b3 = m ** 3, 3 * m * m * u, 3 * m * u * u, u ** 3
            A1, A2 = (t0[0] * b1, t0[1] * b1), (-t1[0] * b2, -t1[1] * b2)
            R = (p[0] - p0[0] * (b0 + b1) - p3[0] * (b2 + b3), p[1] - p0[1] * (b0 + b1) - p3[1] * (b2 + b3))
            s11 += A1[0] ** 2 + A1[1] ** 2; s12 += A1[0] * A2[0] + A1[1] * A2[1]; s22 += A2[0] ** 2 + A2[1] ** 2
            r1 += A1[0] * R[0] + A1[1] * R[1]; r2 += A2[0] * R[0] + A2[1] * R[1]
        det = s11 * s22 - s12 * s12
        if abs(det) < 1e-9:
            break
        a, b = max((r1 * s22 - r2 * s12) / det, chord * 0.05), max((s11 * r2 - s12 * r1) / det, chord * 0.05)
        c = (p0, (p0[0] + t0[0] * a, p0[1] + t0[1] * a), (p3[0] - t1[0] * b, p3[1] - t1[1] * b), p3)
        new = []
        for u, p in zip(us, P):         # move each sample to the nearest place on the curve, one Newton step
            q, dq = _bez(c, u), _dbez(c, u)
            l2 = dq[0] ** 2 + dq[1] ** 2
            new.append(min(1.0, max(0.0, u + ((p[0] - q[0]) * dq[0] + (p[1] - q[1]) * dq[1]) / l2)) if l2 > 1e-9 else u)
        us = [0.0] + new[1:-1] + [1.0]
    return ('C', (p0[0] + t0[0] * a, p0[1] + t0[1] * a), (p3[0] - t1[0] * b, p3[1] - t1[1] * b), p3)


class Stroke:
    """A centreline with a weight. w scales the thickness at a node, wt the whole stroke."""

    def __init__(self, g, x, y, w=1.0, wt=1.0):
        self.g, self.wt, self.pt = g, wt, (x, y)
        self.segs, self.ws, self.closed, self.t0, self.t1 = [], [w], False, None, None

    def _add(self, kind, seg, w):
        self.segs.append((kind, seg)); self.ws.append(self.ws[-1] if w is None else w); self.pt = seg[3]
        return self

    def L(self, x, y, w=None):
        p, q = self.pt, (x, y)
        return self._add('L', (p, _lerp(p, q, 1 / 3), _lerp(p, q, 2 / 3), q), w)

    def C(self, c1, c2, p, w=None):
        return self._add('C', (self.pt, c1, c2, p), w)

    def A(self, x, y, first, k=None, w=None):
        """Quarter turn to (x, y): first='h' leaves horizontally and arrives vertically, 'v' the reverse."""
        k = self.g.K if k is None else k
        x0, y0 = self.pt
        if first == 'h':
            seg = ((x0, y0), (x0 + k * (x - x0), y0), (x, y - k * (y - y0)), (x, y))
        else:
            seg = ((x0, y0), (x0, y0 + k * (y - y0)), (x - k * (x - x0), y), (x, y))
        return self._add('A', seg, w)

    def close(self):
        self.closed = True
        return self

    def trim0(self, x=None, y=None, line=None):
        """End the start of the stroke on a vertical line, a horizontal one, or one through two points."""
        self.t0 = self._cutline(x, y, line)
        return self

    def trim1(self, x=None, y=None, line=None):
        self.t1 = self._cutline(x, y, line)
        return self

    @staticmethod
    def _cutline(x, y, line):
        return line or (((x, -FAR), (x, FAR)) if x is not None else ((-FAR, y), (FAR, y)))

    def edges(self):
        g, P = self.g, self.g.P
        V, H, sl = P.V, P.H * g.hs, g.slant()
        mult = self.wt * g.wt
        cosa = 1 / math.hypot(1, sl)
        segs = [(k, _slant_seg(s, g) if sl else s) for k, s in self.segs]

        def edge(i, sgn):
            s, w0, w1 = segs[i][1], self.ws[i], self.ws[i + 1]

            def f(t):
                c = _bez(s, t); T = _unit(_dbez(s, min(max(t, 1e-4), 1 - 1e-4)))
                sc = (w0 + (w1 - w0) * (t * t * (3 - 2 * t))) * mult
                if not sl:
                    hw = 0.5 * (H + (V - H) * T[1] * T[1]) * sc
                    return (c[0] - T[1] * hw * sgn, c[1] + T[0] * hw * sgn)
                # Slanted: offset along the slanted image of the upright normal, so stems keep their width and flat
                # ends, then rescale so the thickness depends only on how steep the stroke is, not on which way it
                # leans. A plain slant fattens strokes leaning back and thins those leaning forward.
                U = _unit(g.lin(T, -1))
                hw = 0.5 * (H + (V - H) * U[1] * U[1]) * sc
                o = g.lin((-U[1] * hw * sgn, U[0] * hw * sgn))
                u = min(1.0, T[1] * T[1] / (cosa * cosa))
                want = 0.5 * (H + (V * cosa - H) * u) * sc
                have = abs(o[0] * T[1] - o[1] * T[0])
                q = want / have if have > 1e-9 else 1.0
                return (c[0] + o[0] * q, c[1] + o[1] * q)
            return f

        out = []
        for sgn in (1, -1):
            nodes, prev = [], None
            for i, (kind, s) in enumerate(segs):
                f = edge(i, sgn)
                p0, p3 = f(0), f(1)
                if prev is not None:            # the two segments share a direction here, so they share the point
                    p0 = prev
                T0, T1 = _unit(_dbez(s, 1e-6)), _unit(_dbez(s, 1 - 1e-6))
                if kind == 'L' and abs(self.ws[i] - self.ws[i + 1]) < 1e-9:
                    e = ('L', p3)
                elif kind == 'A':
                    e = _turn(f, p0, p3, T0, T1)
                else:
                    e = _free(f, p0, p3, T0, T1)
                nodes.append((p0, e)); prev = p3
            if self.closed:
                nodes[0] = (prev, nodes[0][1])
            out.append(nodes)
        return out

    def right_edge_at(self, x):
        """The height at which the right edge of the stroke's first segment passes x (as drawn, before any slant)."""
        g = self.g
        p0, e = self.edges()[1][0]
        c, sl = (p0,) + e[1:], g.slant()
        lo, hi = 0.0, 1.0
        for _ in range(50):
            m = (lo + hi) / 2
            q = _bez(c, m)
            if q[0] - sl * (q[1] - g.P.XH / 2) < x: lo = m
            else: hi = m
        return _bez(c, lo)[1]

    def contours(self):
        g = self.g
        sides = self.edges()
        if self.closed:
            res = []
            for n, nodes in enumerate(sides):
                c = [nodes[0][0]] + [e for _, e in nodes]
                res.append(_turned(c) if n else c)
            return res
        for nodes in sides:
            for end, line in ((0, self.t0), (1, self.t1)):
                if line is None:
                    continue
                a, b = g.sh(line[0]), g.sh(line[1])
                i = -1 if end else 0
                p0, e = nodes[i]
                if e[0] == 'L':
                    q = _cross(p0, (e[1][0] - p0[0], e[1][1] - p0[1]), a, (b[0] - a[0], b[1] - a[1]))
                    nodes[i] = (p0, ('L', q)) if end else (q, e)
                    continue
                side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                c = (p0,) + e[1:]
                N = 200
                vals = [side(_bez(c, j / N)) for j in range(N + 1)]
                hits = [j for j in range(N) if vals[j] * vals[j + 1] <= 0]
                if not hits:
                    raise ValueError('trim line misses the end of the stroke')
                j = hits[-1] if end else hits[0]
                lo, hi = j / N, (j + 1) / N
                for _ in range(50):
                    m = (lo + hi) / 2
                    if side(_bez(c, lo)) * side(_bez(c, m)) <= 0: hi = m
                    else: lo = m
                h0, h1 = _split(c, (lo + hi) / 2)
                nodes[i] = (h0[0], ('C',) + h0[1:]) if end else (h1[0], ('C',) + h1[1:])
        left, right = sides
        l = [left[0][0]] + [e for _, e in left]
        r = _turned([right[0][0]] + [e for _, e in right])
        return [l + [('L', r[0])] + r[1:]]


def _turned(c):
    """The same open run of segments, travelled the other way."""
    pts = [c[0]] + [s[-1] for s in c[1:]]
    out = [pts[-1]]
    for i in range(len(c) - 2, -1, -1):
        s = c[i + 1]
        out.append(('L', pts[i]) if s[0] == 'L' else ('C', s[2], s[1], pts[i]))
    return out


class Chevron:
    """Two strokes that meet in a tip cut off upright. Slanted, one arm is cut longer than the other, which would
    leave a small step at the tip; so the arms are moved apart until the two cuts end level."""
    def __init__(self, a, b): self.arms = a, b

    def contours(self):
        a, b = (s.contours()[0] for s in self.arms)
        cut = lambda c: (c[2][1][0] - c[1][1][0], c[2][1][1] - c[1][1][1])
        v = _unit(cut(a)); d = (math.hypot(*cut(a)) - math.hypot(*cut(b))) / 4      # each arm goes half of the way
        d = abs(d) if v[0] * (a[0][0] - b[0][0]) + v[1] * (a[0][1] - b[0][1]) > 0 else -abs(d)
        move = lambda c, k: [(c[0][0] + v[0] * k, c[0][1] + v[1] * k)] + [('L', (e[1][0] + v[0] * k, e[1][1] + v[1] * k)) for e in c[1:]]
        return [move(a, d), move(b, -d)]


class Fork(Chevron):
    """Two arms that come down to one point from either side, as in Y. Their upper edges are run on to where they cross."""
    def contours(self):
        cs = [[c[0]] + [e[1] for e in c[1:]] for c in (s.contours()[0] for s in self.arms)]
        ends = [((1, 0) if c[1][1] > c[2][1] else (2, 3)) for c in cs]
        (p, q), (r, t) = ((c[i], c[j]) for c, (i, j) in zip(cs, ends))
        at = _cross(p, (q[0] - p[0], q[1] - p[1]), r, (t[0] - r[0], t[1] - r[1]))
        for c, (i, _) in zip(cs, ends): c[i] = at
        return [c[:1] + [('L', q) for q in c[1:]] for c in cs]


class Raw:
    """A shape given as contours: [start, ('L', p) | ('C', c1, c2, p), ...]."""
    def __init__(self, g, contours): self.g, self._c = g, contours

    def contours(self):
        g = self.g
        if not g.slant():
            return self._c
        return [[g.sh(c[0])] + [(s[0],) + tuple(g.sh(q) for q in s[1:]) for s in c[1:]] for c in self._c]


class Glyph:
    def __init__(self, P, wt=1.0, K=None):
        self.P, self.wt, self.K, self.shapes, self.matrix, self.hs = P, wt, P.K if K is None else K, [], None, 1.0

    # -- strokes
    def S(self, x, y, w=1.0, wt=1.0):
        s = Stroke(self, x, y, w, wt); self.shapes.append(s)
        return s

    def stem(self, x, y0, y1, wt=1.0): return self.S(x, y0, wt=wt).L(x, y1)
    def bar(self, x0, x1, y, wt=1.0): return self.S(x0, y, wt=wt).L(x1, y)

    def diag(self, x0, y0, x1, y1, wt=1.0):
        """A straight stroke whose centre runs between the two points and whose ends are level."""
        return self.S(x0, y0, wt=wt).L(x1, y1).trim0(y=y0).trim1(y=y1)

    def across(self, dx, dy, wt=1.0):
        """How wide a straight stroke in this direction is, measured level. The slant changes it, and differently for
        strokes that lean with it and against it."""
        V, H, sl = self.P.V, self.P.H * self.hs, self.slant()
        T = _unit(self.lin((dx, dy)) if sl else (dx, dy))
        cosa = 1 / math.hypot(1, sl)
        u = min(1.0, T[1] * T[1] / (cosa * cosa))
        return (H + (V * cosa - H) * u) * wt * self.wt / abs(T[1])

    def vee(self, xl, xr, y, xa, ya, wt=1.0):
        """Two straight strokes from level y that meet in a flat point at (xa, ya), as one shape."""
        a, b = self.across(xa - xl, ya - y, wt) / 2, self.across(xa - xr, ya - y, wt) / 2
        inner = _cross((xl + a, y), (xa - xl, ya - y), (xr - b, y), (xa - xr, ya - y))
        self.poly((xl - a, y), (xa - a, ya), (xa + b, ya), (xr + b, y), (xr - b, y), inner, (xl + a, y))

    def ring(self, x0, y0, x1, y1, wt=1.0, k=None):
        """A closed bowl whose outer edge fills the box."""
        l, r, b, t = self.box(x0, y0, x1, y1, wt)
        cx, cy = (l + r) / 2, (b + t) / 2
        return self.S(cx, t, wt=wt).A(r, cy, 'h', k).A(cx, b, 'v', k).A(l, cy, 'h', k).A(cx, t, 'v', k).close()

    def box(self, x0, y0, x1, y1, wt=1.0):
        """The centreline box (left, right, bottom, top) of a bowl whose outer edge fills the given one."""
        hv, hh = self.P.V * wt * self.wt / 2, self.P.H * self.hs * wt * self.wt / 2
        return x0 + hv, x1 - hv, y0 + hh, y1 - hh

    # -- shapes
    def poly(self, *pts):
        a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
        if a < 0:
            pts = pts[::-1]
        self.shapes.append(Raw(self, [[pts[0]] + [('L', p) for p in pts[1:]]]))

    def rect(self, x0, y0, x1, y1): self.poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))

    def bent(self, pts, wt=1.0, flat=None):
        """A run of straight strokes with sharp corners. flat maps the index of a corner that points left
        to how far in from its tip it is cut off upright."""
        P, sides = self.P, []
        for sgn in (1, -1):
            lines = []
            for p, q in zip(pts, pts[1:]):
                d = _unit((q[0] - p[0], q[1] - p[1]))
                h = 0.5 * (P.H * self.hs + (P.V - P.H * self.hs) * d[1] * d[1]) * wt * self.wt * sgn
                lines.append(((p[0] - d[1] * h, p[1] + d[0] * h), (q[0] - d[1] * h, q[1] + d[0] * h), d))
            sides.append([lines[0][0]] + [_cross(a[0], a[2], b[0], b[2]) for a, b in zip(lines, lines[1:])] + [lines[-1][1]])
        for i, depth in sorted((flat or {}).items(), reverse=True):
            s = min(sides, key=lambda v: v[i][0])               # the outer edge
            v = s[i]
            s[i:i + 1] = [(v[0] + depth, v[1] + (e[1] - v[1]) * depth / (e[0] - v[0])) for e in (s[i - 1], s[i + 1])]
        self.poly(*(sides[0] + sides[1][::-1]))

    def chevron(self, tip, y, dx, dy, wt=1.0):
        """An arrow head: two arms that run dx across and dy up and down from the tip."""
        self.meet(*(self.S(tip + dx, y + d * dy, wt=wt).L(tip, y).trim1(x=tip) for d in (1, -1)))

    def meet(self, a, b, kind=Chevron):
        """Make the two strokes just drawn, each cut off where they meet, end in one clean tip or fork."""
        assert self.shapes[-2:] == [a, b]
        self.shapes[-2:] = [kind(a, b)]

    def fork(self, a, b): self.meet(a, b, Fork)

    def outline(self, start, *segs):
        """A shape given by its edge: each step a corner to go straight to, or (handle, handle, point) for a curve."""
        self.shapes.append(Raw(self, [[start] + [('L', s) if len(s) == 2 else ('C',) + s for s in segs]]))

    def blob(self, x0, y0, x1, y1, k=0.86):
        self.shapes.append(Raw(self, blob_contours(x0, y0, x1, y1, k)))

    # -- whole-glyph moves. Shapes are slanted before the glyph's own mirror or rotation is applied, so the slant is taken
    #    through it (these matrices are their own inverses)
    def slant(self): return getattr(self.P, 'SL', 0)

    def rot180(self, cx=300, cy=None):
        self.matrix = (-1, 0, 0, -1, 2 * cx, 2 * (self.P.XH / 2 if cy is None else cy))

    def mirror(self, cx=300): self.matrix = (-1, 0, 0, 1, 2 * cx, 0)

    def _m(self, p, linear=False):
        a, b, c, d, e, f = self.matrix
        return (a * p[0] + c * p[1] + (0 if linear else e), b * p[0] + d * p[1] + (0 if linear else f))

    def sh(self, p):
        sl = self.slant()
        if not sl:
            return p
        if self.matrix:
            p = self._m(p)
        p = (p[0] + sl * (p[1] - self.P.XH / 2), p[1])
        return self._m(p) if self.matrix else p

    def lin(self, v, sign=1):
        sl = self.slant() * sign
        if self.matrix:
            v = self._m(v, True)
        v = (v[0] + sl * v[1], v[1])
        return self._m(v, True) if self.matrix else v

    def contours(self):
        """Every contour, overlapping, outer ones counter-clockwise."""
        out = []
        for s in self.shapes:
            cs = s.contours()
            if self.matrix:
                cs = [[self._m(c[0])] + [(e[0],) + tuple(self._m(q) for q in e[1:]) for e in c[1:]] for c in cs]
            flip = area(max(cs, key=lambda c: abs(area(c)))) < 0
            out += [_reverse(c) for c in cs] if flip else cs
        return out


def _reverse(c):
    """A closed contour travelled the other way, from the same start."""
    if math.dist(c[-1][-1], c[0]) > 1e-6:
        c = c + [('L', c[0])]
    return _turned(c)


def area(c):
    pts, p = [c[0]], c[0]
    for s in c[1:]:
        if s[0] == 'L': pts.append(s[1])
        else: pts += [_bez((p,) + s[1:], j / 6) for j in range(1, 7)]
        p = s[-1]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def _without_specks(segs, small=2.6):
    """Where two strokes run together smoothly the union leaves a step of a unit or two. Take it out, and move the
    neighbouring curve (its end and that end's handle, so its direction holds) to close the gap."""
    segs = list(segs)
    i = 0
    while i < len(segs) and len(segs) > 2:
        s = segs[i]
        if math.dist(s[1], s[-1]) > small:
            i += 1
            continue
        del segs[i]
        j, k = i % len(segs), i - 1
        d = (s[1][0] - s[-1][0], s[1][1] - s[-1][1])
        add = lambda p, sg: (p[0] + d[0] * sg, p[1] + d[1] * sg)
        n, p = segs[j], segs[k]
        if n[0] == 'C' or p[0] == 'L':
            segs[j] = ('C', s[1], add(n[2], 1), n[3], n[4]) if n[0] == 'C' else ('L', s[1], n[2])
        else:
            segs[k] = ('C', p[1], p[2], add(p[3], -1), s[-1])
    return segs


def merge(contours):
    """The overlapping contours as one outline, without the specks and stray points the union leaves."""
    p = _path(contours)
    p.simplify(fix_winding=True, keep_starting_points=False)
    out = []
    for c in p.contours:
        if abs(c.area) < 60:
            continue
        cur, segs = None, []
        for verb, pts in c.segments:
            if verb == 'moveTo': cur = pts[0]
            elif verb == 'lineTo': segs.append(('L', cur, pts[0])); cur = pts[0]
            elif verb == 'curveTo': segs.append(('C', cur) + tuple(pts)); cur = pts[-1]
            elif verb == 'qCurveTo': raise ValueError('unexpected quadratic')
        start = segs[0][1]
        if math.dist(cur, start) > 1e-3:
            segs.append(('L', cur, start))
        segs = _without_specks(segs)
        again = True
        while again and len(segs) > 2:          # one line where the union left two
            again = False
            for i in range(len(segs)):
                a, b = segs[i - 1], segs[i]
                if a[0] == b[0] == 'L':
                    u, v = _unit((a[2][0] - a[1][0], a[2][1] - a[1][1])), _unit((b[2][0] - b[1][0], b[2][1] - b[1][1]))
                    if u[0] * v[0] + u[1] * v[1] > 0 and abs(u[0] * v[1] - u[1] * v[0]) < 0.004:
                        segs[i - 1] = ('L', a[1], b[2]); del segs[i]; again = True
                        break
        if len(segs) > 1:
            out.append([segs[0][1]] + [(s[0],) + tuple(s[2:]) for s in segs])
    return out
