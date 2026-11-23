"""Field Serif: a book face on the family's skeletons.

Set against Times New Roman and New Computer Modern: strong contrast with a vertical stress, round bowls, long thin
bracketed serifs, ball terminals, a smaller x-height under tall capitals and ascenders. The engine makes horizontals
lighter than verticals, so most of the contrast is the weight itself (a horizontal about four tenths of a stem);
what is drawn here is everything that rule cannot give: serifs, terminals, diagonals in thick and thin, and the
letters whose stress does not follow the direction of the stroke (s, S) or whose form a serif changes (g, c, e, f, r).
Letters not redrawn here are the sans's."""
import contextlib
import math
from . import mono, sans
from .engine import Raw
from .mono import P, XH, CAP, DESC, OV, BIG, XL, XR, CL, CR, LB, RB, top, bot, lft, rgt, tb
from .sans import w3

DRAWN = {}
GUJARATI = False
# (wght, (V, H, XS)), as drawn; the build then sets everything at SIZE
REG, BOLD = (95, 31, 0.99), (144, 42, 1.03)
_at = lambda t: tuple(r + (b - r) * t for r, b in zip(REG, BOLD))
WEIGHTS = {'Light': (300, _at(-1 / 3)), 'Regular': (400, REG), 'Medium': (500, _at(1 / 3)), 'Semibold': (600, _at(2 / 3)),
           'Bold': (700, BOLD)}
SIZE = 0.93                # the x-height comes down to 484
CAPY = 1.10                # capitals and figures stand 1.48 x-heights tall
ASC = 800                  # ascenders a little taller than the capitals
K, KC = 0.585, 0.58        # round bowls: the mono's squareness is what made the first draft read as a slab
SB = (66, 57, 48)          # sidebearing of a stem, measured from the stem; the serifs reach into it
CAPWT = 1.08               # capitals are drawn a little heavier than lowercase
LEN, CLEN, DLEN = 72, 88, 54      # how far a serif runs past its stem: lowercase, capitals, on a diagonal


def glyph(chars, wt=1.0, k=None, bwt=None):
    def deco(fn):
        for ch in chars:
            DRAWN[ch] = (fn, wt, k, wt if bwt is None else bwt)
        return fn
    return deco


# ---------------------------------------------------------------- parts

def tip(): return 0.84 * mono.P.H                      # thickness of a serif at its tip
def thin(): return 1.45 * mono.P.H / mono.P.V          # weight of a thin diagonal, as a share of a thick one
def hv(g, wt=1.0): return mono.P.V * g.wt * wt / 2
def ballr(g): return 0.53 * mono.P.V * g.wt

def _raw(g, pts):
    """pts: points, or (c1, c2, p) triples for curves."""
    g.shapes.append(Raw([[pts[0]] + [('C',) + tuple(q) if isinstance(q[0], tuple) else ('L', q) for q in pts[1:]]]))

def slab(g, xa, xb, y, sides='lr', d=1, l=None):
    """A bracketed serif across the end of a stroke whose edges at y are xa and xb. d=1 stands on y (a foot),
    d=-1 hangs from it (a top). Thin and flat to the tip, curving up into the stem."""
    l = LEN if l is None else l
    t = tip()
    L, R = (l if 'l' in sides else 0), (l if 'r' in sides else 0)
    br = lambda n: min(0.5 * n, 36)                    # height of the bracket
    pts = [(xa - L, y), (xb + R, y)]
    if R:
        pts += [(xb + R, y + d * t), (xb + R * 0.6, y + d * t),
                ((xb + R * 0.25, y + d * t), (xb, y + d * (t + br(R) * 0.45)), (xb, y + d * (t + br(R))))]
    else:
        pts += [(xb, y + d * t)]
    if L:
        pts += [(xa, y + d * (t + br(L))),
                ((xa, y + d * (t + br(L) * 0.45)), (xa - L * 0.25, y + d * t), (xa - L * 0.6, y + d * t)), (xa - L, y + d * t)]
    else:
        pts += [(xa, y + d * t)]
    _raw(g, pts)

def feet(g, x, y=0, sides='lr', d=1, l=None, wt=1.0):
    h = hv(g, wt)
    slab(g, x - h, x + h, y, sides, d, l)

def flag(g, x, y, side=-1, l=None, wt=1.0):
    """The serif at the top of a lowercase stem: a wedge whose upper edge falls away from the top of the stem
    and whose underside curves back into it."""
    l = LEN * 0.82 if l is None else l
    e = x + side * hv(g, wt)
    a, t, b = l * 0.42, 9, 58
    _raw(g, [(e, y), (e + side * l, y - a), (e + side * l, y - a - t),
             ((e + side * l * 0.4, y - a - t - 4), (e, y - a - t - b * 0.5), (e, y - a - t - b))])

def beak(g, x, yc, d, side=1, h=96):
    """The end of an arm: a wedge standing on the bar (d=1) or hanging from it (d=-1), upright on the outside."""
    hh = mono.P.H * g.wt * g.hs / 2
    w = 0.34 * mono.P.V
    _raw(g, [(x, yc - d * hh), (x, yc + d * (hh + h)), (x - side * 9, yc + d * (hh + h)),
             ((x - side * w * 0.9, yc + d * (hh + h * 0.45)), (x - side * w * 1.6, yc + d * hh), (x - side * w * 3.2, yc + d * hh))])

def ball(g, cx, cy, r=None):
    r = ballr(g) if r is None else r
    g.blob(cx - r, cy - r, cx + r, cy + r, k=0.56)

def diag(g, x0, y0, x1, y1, wt=1.0, ext=60):
    """A diagonal stroke, and half its width measured along a horizontal."""
    s = g.line(x0, y0, x1, y1, wt=wt, ext=ext)
    ty = (y1 - y0) / math.hypot(x1 - x0, y1 - y0)
    hh = mono.P.H * g.hs
    return s, (hh + (mono.P.V - hh) * ty * ty) * wt * g.wt / 2 / abs(ty)

def dslab(g, x, y, hw, d=1, sides='lr', l=None):
    slab(g, x - hw, x + hw, y, sides, d, DLEN if l is None else l)

def leg(g, x, ytop=None):
    """The last stem of a lowercase letter down to the baseline: a foot serif, or in the italic the exit stroke.
    With ytop it draws the stem as well."""
    if mono.ITAL:
        mono._tail(g, x, 260 if ytop is None else ytop, sans._tail_out())
    else:
        if ytop is not None:
            g.stem(x, 0, ytop)
        feet(g, x)

def first(g, x, ytop, ybot=0):
    """A lowercase stem that something follows: flag at the top, and a foot unless it is an italic."""
    g.stem(x, ybot, ytop); flag(g, x, ytop)
    if not mono.ITAL or ybot < 0:
        feet(g, x, ybot)

def arch(g, x0, x1, **kw):
    return mono._arch(g, x0, x1, ybot=200 if mono.ITAL else 0, **kw)


# ---------------------------------------------------------------- letters drawn as outlines
# A stroke with a rule for its thickness cannot make a join that tapers, a terminal that grows out of its stroke,
# or a curve that is heavier on one side. The letters that need those are drawn here as outlines, each a list of
# nodes (x, y, direction of travel in degrees); the curve between two nodes is fitted to their directions. They
# are drawn for the Regular; other weights fall back to the strokes until they have outlines of their own.

def _rho(t, p):
    a = 2 + math.sqrt(2) * (math.sin(t) - math.sin(p) / 16) * (math.sin(p) - math.sin(t) / 16) * (math.cos(t) - math.cos(p))
    return a / (3 * (1 + 0.5 * (math.sqrt(5) - 1) * math.cos(t) + 0.5 * (3 - math.sqrt(5)) * math.cos(p)))

def _norm(a):
    return (a + math.pi) % (2 * math.pi) - math.pi

def curve(nodes):
    """A closed contour through nodes: (x, y) is a corner, (x, y, a) a smooth point travelling at a degrees,
    (x, y, a_in, a_out) a corner with a direction on each side (None for straight to the neighbour)."""
    n = []
    for q in nodes:
        x, y = q[0], q[1]
        i, o = (None, None) if len(q) == 2 else (q[2], q[2]) if len(q) == 3 else (q[2], q[3])
        n.append(((x, y), None if i is None else math.radians(i), None if o is None else math.radians(o)))
    out = [n[0][0]]
    for (p0, _, a0), (p1, a1, _) in zip(n, n[1:] + n[:1]):
        if a0 is None and a1 is None:
            out.append(('L', p1)); continue
        c = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        a0 = c if a0 is None else a0; a1 = c if a1 is None else a1
        t, f = _norm(a0 - c), _norm(c - a1)
        l0, l1 = _rho(t, f) * d, _rho(f, t) * d
        out.append(('C', (p0[0] + l0 * math.cos(a0), p0[1] + l0 * math.sin(a0)), (p1[0] - l1 * math.cos(a1), p1[1] - l1 * math.sin(a1)), p1))
    return out

def fine(ch):
    """Whether ch is to be drawn from its outline: only at the Regular's weight."""
    return abs(mono.P.V * sans.scale(ch) - REG[0]) < 0.5

def X(ch, x):
    """Outlines are drawn at their final width; the build will widen the glyph, so they go in narrowed."""
    return 300 + (x - 300) / sans.scale(ch)

def shape(g, ch, *contours):
    g.shapes.append(Raw([[(X(ch, q[0]), q[1]) if not isinstance(q[0], str) else
                          (q[0],) + tuple((X(ch, p[0]), p[1]) for p in q[1:]) for q in curve(c)] for c in contours]))


def _r_fine(g):
    """The arm leaves the stem as a hairline and swells into a drop."""
    g.stem(220, 0, XH); flag(g, 220, XH)
    if not mono.ITAL: feet(g, 220)
    e = 220 + hv(g)
    x = lambda v: e + (v - 267)
    shape(g, 'r', [(240, 352), (240, 400), (267, 428, None, 72), (352, 530, 0), (424, 507, -50), (444, 466, -90),
                   (406, 420, 180), (374, 466, 95, 205), (318, 448, 230), (267, 352, 258, None)])

def _a_fine(g):
    feet(g, X('a', 377), 0, 'r', l=44)
    shape(g, 'a',
          [(425, 0), (425, 370, None, 90), (290, 530, 180), (150, 474, 232), (98, 404, 270), (142, 352, 0), (188, 396, 90),
           (180, 432, 100, 55), (282, 494, 0), (330, 400, 270, None), (330, 316, None, 180), (250, 300, 192), (52, 140, 270),
           (166, -10, 0), (296, 44, 38), (330, 92, 70, None), (330, 0)],
          [(330, 284, None, None), (330, 122, None, 240), (282, 56, 215), (214, 26, 180), (148, 138, 90), (250, 268, 12)])

def _s_fine(g):
    shape(g, 's',
          [(338, 518, None, 150), (205, 530, 180), (52, 385, 270), (120, 256, -32), (215, 197, -32), (280, 135, 270),
           (190, 22, 180), (84, 96, 112), (62, 180, 100, None), (44, 2, None, 18), (190, -12, 0), (368, 140, 90),
           (290, 268, 148), (200, 324, 148), (140, 398, 90), (212, 498, 0), (300, 436, -68), (324, 350, -80, None)])

def _y_fine(g):
    slab(g, X('y', 78), X('y', 182), XH, 'lr', -1, DLEN); slab(g, X('y', 428), X('y', 464), XH, 'lr', -1, DLEN)
    shape(g, 'y', [(78, 520), (182, 520), (296, 105), (258, -17)])
    shape(g, 'y', [(428, 520), (464, 520), (294, -17, None, 250), (250, -122, 240), (170, -208, 180), (94, -152, 90),
                   (136, -102, 0), (172, -132, -70, 50), (222, -88, 62), (252, -36, 70, None)])

def _g_fine(g):
    """The link runs into the top of the loop, which is heaviest at the lower right; the ear is a flag."""
    shape(g, 'g', [(210, 530, 0), (372, 358, 270), (210, 186, 180), (50, 358, 90)],
                  [(210, 498, 180), (142, 358, 270), (210, 218, 0), (280, 358, 90)])
    shape(g, 'g', [(325, 430), (318, 496, None, 20), (396, 520, 6), (478, 526, 0, None), (480, 482, None, 180), (434, 486, 186),
                   (382, 468, 218), (352, 424, 250, None)])
    shape(g, 'g', [(140, 216), (86, 140, 268), (112, 84, -42, 205), (28, -100, 270), (250, -214, 0), (474, -80, 90),
                   (360, 52, 172), (214, 68, 180), (160, 86, 140), (130, 134, 80), (180, 206, 52, None)],
                  [(388, -84, 270), (250, -182, 180), (88, -100, 90), (146, 0, 8), (330, 2, 0)])


# ---------------------------------------------------------------- lowercase

@glyph('n')
def _n(g): first(g, XL, XH); arch(g, XL, XR); leg(g, XR)

@glyph('h')
def _h(g): first(g, XL, ASC); arch(g, XL, XR); leg(g, XR)

@glyph('m', bwt=0.95)
def _m(g):
    x = 8
    first(g, x, XH); g.stem(300, 200 if mono.ITAL else 0, XH - 40)
    if not mono.ITAL: feet(g, 300)
    arch(g, x, 300); arch(g, 300, 600 - x); leg(g, 600 - x)

@glyph('u')
def _u(g):
    """n turned over, with its own serifs: flags on both tops, a foot on the right."""
    r = lambda p: (600 - p[0], XH - p[1])
    x0, x1, br = XL, XR, 350
    xm = x0 + (x1 - x0) * 0.53
    yq = mono.T - (x1 - xm) * 1.1
    s = g.S(*r((x0, br)), w=0.55).C(r((x0, br + 90)), r((xm - (xm - x0) * 0.6, mono.T)), r((xm, mono.T)), w=1)
    s.A(*r((x1, yq)), 'h').L(*r((x1, 0)))
    flag(g, 600 - x1, XH); flag(g, 600 - x0, XH)
    if mono.ITAL: mono._tail(g, 600 - x0, XH, sans._tail_out())
    else: g.stem(600 - x0, 0, XH); feet(g, 600 - x0, 0, 'r')

@glyph('r')
def _r(g):
    """The arm is a hairline that ends in a ball."""
    if fine('r'): return _r_fine(g)
    T = mono.T
    g.stem(220, 0, XH); flag(g, 220, XH)
    if not mono.ITAL: feet(g, 220)
    g.S(220, 330, w=0.5).C((220, 430), (286, T), (356, T), w=1).L(392, T)
    r = ballr(g)
    ball(g, 404, T + mono.HH - r)

@glyph('ı')
def _dotless_i(g):
    flag(g, 300, XH); leg(g, 300, XH)

def _idot(g):
    ball(g, 296, 690, 0.57 * mono.P.V)

@glyph('i')
def _i(g): _dotless_i(g); _idot(g)

@glyph('ȷ')
def _dotless_j(g):
    y = DESC + mono.HH
    g.S(300, XH).L(300, y + 130).A(176, y, 'v').L(150, y); flag(g, 300, XH)
    ball(g, 140, y - mono.HH + ballr(g))

@glyph('j')
def _j(g): _dotless_j(g); _idot(g)

@glyph('l')
def _l(g):
    flag(g, 300, ASC); leg(g, 300, ASC)

@glyph('k')
def _k(g):
    first(g, XL, ASC)
    a, ha = diag(g, 165, 232, 474, XH, wt=thin(), ext=50); lft(top(a, XH), XL)
    b, hb = diag(g, 262, 352, 494, 0, ext=(0, 50)); bot(b, 0)
    dslab(g, 474, XH, ha, -1, l=40)
    if not mono.ITAL: dslab(g, 494, 0, hb, l=40)

@glyph('b')
def _b(g): g.stem(XL, 0, ASC); mono._bowl(g, XL, 480, mono.T, mono.B, deep='top'); flag(g, XL, ASC)

@glyph('d')
def _d(g): g.stem(XR, 0, ASC); mono._bowl(g, XR, 120, mono.T, mono.B, deep='bottom'); flag(g, XR, ASC); feet(g, XR, 0, 'r', l=46)

@glyph('')
def _a_italic(g): sans._a_italic(g)

@glyph('')
def _d_italic(g):
    mono._tail(g, XR, ASC, sans._tail_out()); mono._bowl(g, XR, 120, mono.T, mono.B, deep='bottom'); flag(g, XR, ASC)

@glyph('p')
def _p(g): mono._p(g); flag(g, XL, XH); feet(g, XL, DESC)

@glyph('q')
def _q(g): mono._q(g); feet(g, XR, DESC)

@glyph('a')
def _a(g):
    """The sans's a; the top ends in a ball and the stem in a small foot."""
    if fine('a'): return _a_fine(g)
    T, B = mono.T, mono.B
    g.S(XR, 0).L(XR, 330).A(300, T, 'v').A(146, 424, 'h', w=0.5, t=0.8)
    r = min(ballr(g), 58)
    ball(g, 158 + r * 0.25, 418, r)
    y = 296 - max(0, mono.P.V - 95) * 0.5
    (g.S(XR, 180, w=0.58).C((XR, y - 46), (372, y), (296, y), w=1).A(116, y / 2 + 12, 'h').A(280, B, 'v')
      .C((352, B), (404, 84), (XR - 24, 196), w=0.5))
    feet(g, XR, 0, 'r', l=44)

@glyph('g', bwt=0.9)
def _g(g):
    """Two storeys: a small bowl with an ear, and a wide round loop hung from it by a link."""
    if fine('g'): return _g_fine(g)
    H = mono.HH
    g.ring(96, 186, 420, XH + OV, wt=min(1, 104 / (mono.P.V * g.wt)))
    g.S(398, 456, wt=1).C((424, 500), (466, mono.TF), (510, mono.TF))                 # ear
    ball(g, 514, mono.TF + H - ballr(g) * 0.8, ballr(g) * 0.8)
    yt = 30 - H                                                                      # centreline of the loop's top
    lw = min(0.94, 90 / (mono.P.V * g.wt))          # the loop's sides must stay thinner than its turns are tight
    g.ring(70, DESC - 6, 524, 30, wt=lw)
    g.S(200, 204, w=0.6).C((150, 180), (126, 122), (150, 84), w=0.8).C((168, 54), (204, yt - 13), (242, yt - 5), w=1.0)   # link

@glyph('f')
def _f(g):
    at = ASC + OV - mono.HH
    s = g.S(300, DESC + 40 if mono.ITAL else 0).L(300, ASC - 150).A(408, at, 'v').L(430, at)
    ball(g, 446, at + mono.HH - ballr(g))
    g.bar(300 - 132, 300 + 148, mono.TF)
    if not mono.ITAL: feet(g, 300)

@glyph('')
def _f_italic(g): _f(g)

@glyph('t')
def _t(g):
    sans._foot(g, 300, 660, 172); g.bar(300 - 132, 300 + 150, mono.TF)
    e = 300 - hv(g)
    _raw(g, [(e, mono.TF), (e, 640), ((e - 6, 590), (e - 30, mono.TF + mono.HH + 6), (e - 64, mono.TF + mono.HH)), (e - 64, mono.TF)])      # the bracket from the bar up to the top

def _cee(g, x0, x1, t, b, ytop, ybot, w0=0.9):
    """An open bowl: heavy where it starts at the upper right, tapering to a point where it ends at the lower right."""
    h = hv(g); l, r, cx, m = x0 + h, x1 - h, (x0 + x1) / 2 + 8, (t + b) / 2
    return g.S(r - 6, ytop, w=w0).A(cx, t, 'v', w=1).A(l, m, 'h').A(cx, b, 'v').A(r + 14, ybot, 'h', w=0.45, t=0.66)

@glyph('c')
def _c(g):
    _cee(g, LB + 8, RB + 2, mono.T, mono.B, 396, 196, 0.6)
    ball(g, RB + 2 - hv(g) - 10, 398)

@glyph('e')
def _e(g):
    y, h = 302, hv(g)
    l, r = LB + h, RB - h
    g.bar(l, r, y)
    g.S(r, y, w=0.96).A(300, mono.T, 'v', w=1).A(l, mono.M, 'h').A(304, mono.B, 'v').A(r + 12, 176, 'h', w=0.45, t=0.66)

def _ess(g, xl, xr, t, b, cx=300, bk=40):
    """s with its weight in the spine: the engine would make the middle a hairline and the sides stems, so the
    spine is thickened by hand and the sides lightened. Both ends carry an upright beak."""
    V, H = mono.P.V, mono.P.H
    m = (t + b) / 2 + 6
    yu, yl = (t + m) / 2 + 2, (m + b) / 2 - 2
    dx, dy = (xr - xl) * 0.3, (yu - yl) * 0.16
    ty2 = dy * dy / (dx * dx + dy * dy)
    sp = 0.9 * V / (H + (V - H) * ty2)
    side, end = 0.62, 0.36
    xa, ya = xr - 10, yu + (t - yu) * 0.18              # upper end
    xb, yb = xl + 4, yl - (yl - b) * 0.22               # lower end
    (g.S(xa, ya, w=end).A(cx, t, 'v', w=1).A(xl, yu, 'h', w=side)
      .C((xl, yu - (yu - m) * 0.8), (cx - dx, m + dy), (cx, m), w=sp).C((cx + dx, m - dy), (xr, yl + (m - yl) * 0.8), (xr, yl), w=side)
      .A(cx, b, 'v', w=1).A(xb, yb, 'h', w=end))
    e = V * end * g.wt / 2
    _raw(g, [(xa + e, ya + 26), (xa + e, ya - bk), (xa + e - 8, ya - bk), ((xa, ya - bk * 0.4), (xa - e, ya - 6), (xa - e, ya + 26))])
    _raw(g, [(xb - e, yb - 26), (xb - e, yb + bk), (xb - e + 8, yb + bk), ((xb, yb + bk * 0.4), (xb + e, yb + 6), (xb + e, yb - 26))])

@glyph('s')
def _s(g):
    if fine('s'): return _s_fine(g)
    _ess(g, 140, 462, mono.T, mono.B)

@glyph('S')
def _S(g): _ess(g, 112, 490, mono.CT, mono.B, bk=56)

@glyph('o')
def _o(g): g.ring(LB - 6, -OV, RB + 6, XH + OV)

@glyph('v')
def _v(g):
    a, ha = diag(g, 104, XH, 300, 0); tb(a, XH)
    b, hb = diag(g, 496, XH, 300, 0, wt=thin()); tb(b, XH)
    dslab(g, 104, XH, ha, -1); dslab(g, 496, XH, hb, -1)

def _vv(g, xo, xb, h, wt, l):
    g.wt *= wt
    ends = []
    for (a, b), w in zip(((xo, xb), (300, xb), (300, 600 - xb), (600 - xo, 600 - xb)), (1, thin(), 1, thin())):
        s, hw = diag(g, a, h, b, 0, wt=w); tb(s, h); ends.append((a, hw))
    for i in (0, 3):
        dslab(g, ends[i][0], h, ends[i][1], -1, l=l)

@glyph('w')
def _w(g): _vv(g, w3(-32, -40, -78), w3(128, 126, 112), XH, w3(0.97, 0.92, 0.8), DLEN)

@glyph('W')
def _W(g): _vv(g, w3(-78, -86, -120), w3(116, 114, 100), CAP, w3(0.97, 0.92, 0.82), 56)

def _ex(g, xl, xr, h, l):
    a, ha = diag(g, xl, h, xr, 0); tb(a, h)
    b, hb = diag(g, xr, h, xl, 0, wt=thin()); tb(b, h)
    dslab(g, xl, h, ha, -1, l=l); dslab(g, xr, 0, ha, l=l); dslab(g, xr, h, hb, -1, l=l); dslab(g, xl, 0, hb, l=l)

@glyph('x')
def _x(g): _ex(g, 104, 496, XH, 42)

@glyph('X')
def _X(g): _ex(g, 88, 512, CAP, 52)

@glyph('y')
def _y(g):
    if fine('y'): return _y_fine(g)
    a, ha = diag(g, 104, XH, 262, 0); tb(a, XH)
    b, hb = diag(g, 496, XH, 232, DESC + 60, wt=thin(), ext=(60, 0)); top(b, XH)
    dslab(g, 104, XH, ha, -1); dslab(g, 496, XH, hb, -1)
    g.S(232, DESC + 60, wt=thin()).C((214, DESC + 26), (190, DESC + mono.HH), (160, DESC + mono.HH))
    ball(g, 150, DESC + ballr(g))

@glyph('z')
def _z(g): mono._z(g); beak(g, 92, mono.TF, -1, side=-1, h=60); beak(g, 508, mono.BF, 1, h=60)


# ---------------------------------------------------------------- capitals

def cstem(g, x, top_='lr', bot_='lr', wt=1.0, y1=CAP):
    g.stem(x, 0, y1, wt=wt)
    if top_: feet(g, x, y1, top_, -1, CLEN, wt)
    if bot_: feet(g, x, 0, bot_, 1, CLEN, wt)

@glyph('A')
def _A(g):
    a, ha = diag(g, 300, CAP, 80, 0, wt=thin()); tb(a, CAP)
    b, hb = diag(g, 300, CAP, 520, 0); tb(b, CAP)
    g.bar(150, 450, 215)
    dslab(g, 80, 0, ha, l=60); dslab(g, 520, 0, hb, l=60)

@glyph('B')
def _B(g): mono._B(g); feet(g, CL, CAP, 'l', -1, CLEN); feet(g, CL, 0, 'l', 1, CLEN)

@glyph('C')
def _C(g):
    _cee(g, 72, 540, mono.CT, mono.B, 500, 250, 0.5)
    e = mono.P.V * 0.5 * g.wt / 2; x = 540 - hv(g) - 6
    _raw(g, [(x + e, 530), (x + e, 440), (x + e - 8, 440), ((x, 470), (x - e, 496), (x - e, 530))])

@glyph('D')
def _D(g): mono._D(g); feet(g, CL, CAP, 'l', -1, CLEN); feet(g, CL, 0, 'l', 1, CLEN)

@glyph('E')
def _E(g):
    cstem(g, 148, 'l', 'l'); g.bar(148, 516, mono.CTF); g.bar(148, 430, mono.CM + 8); g.bar(148, 516, mono.BF)
    beak(g, 516, mono.CTF, -1); beak(g, 516, mono.BF, 1, h=116)
    beak(g, 430, mono.CM + 8, 1, h=44); beak(g, 430, mono.CM + 8, -1, h=44)

@glyph('F')
def _F(g):
    cstem(g, 156, 'l', 'lr'); g.bar(156, 520, mono.CTF); g.bar(156, 434, mono.CM - 4)
    beak(g, 520, mono.CTF, -1)
    beak(g, 434, mono.CM - 4, 1, h=44); beak(g, 434, mono.CM - 4, -1, h=44)

@glyph('G')
def _G(g):
    h = hv(g); l, r, cx = 64 + h, 536 - h, 308
    g.S(r - 14, 500, w=0.5).A(cx, mono.CT, 'v', w=1).A(l, mono.CM, 'h').A(cx, mono.B, 'v').A(r - 4, 200, 'h').L(r - 4, 300)
    feet(g, r - 4, 304, 'lr', -1, 46)
    e = mono.P.V * 0.5 * g.wt / 2; x = r - 14
    _raw(g, [(x + e, 530), (x + e, 440), (x + e - 8, 440), ((x, 470), (x - e, 496), (x - e, 530))])

@glyph('H')
def _H(g): cstem(g, CL); cstem(g, CR); g.bar(CL, CR, mono.CM)

@glyph('I')
def _I(g): cstem(g, 300)

@glyph('J')
def _J(g):
    g.S(414, CAP).L(414, 200).A(270, mono.B, 'v').A(140, 130, 'h', w=0.6, t=0.8); feet(g, 414, CAP, 'lr', -1, CLEN)
    ball(g, 150, 126)

@glyph('K')
def _K(g):
    cstem(g, CL)
    a, ha = diag(g, 150, 300, 500, CAP, wt=thin(), ext=50); lft(top(a, CAP), CL)
    b, hb = diag(g, 266, 428, 516, 0, ext=(0, 50)); bot(b, 0)
    dslab(g, 500, CAP, ha, -1); dslab(g, 516, 0, hb)

@glyph('L')
def _L(g):
    cstem(g, 162, 'lr', 'l'); g.bar(162, 520, mono.BF); beak(g, 520, mono.BF, 1, h=124)

@glyph('M', bwt=0.95)
def _M(g):
    a, b, t = 36, 564, thin() * 1.1
    cstem(g, a, 'l', 'lr', wt=t); cstem(g, b, 'r', 'lr')
    for x, w in ((a, 1), (b, thin())):
        lft(rgt(bot(top(g.line(x, CAP, 300, 150, wt=w), CAP), 150), b + hv(g) - 6), a - hv(g, t) + 2)

@glyph('N')
def _N(g):
    t = thin() * 1.1
    cstem(g, CL, 'l', 'lr', wt=t); cstem(g, CR, 'lr', '', wt=t)
    lft(rgt(tb(g.line(CL, CAP, CR, 0), CAP), CR + hv(g, t)), CL - hv(g, t))

@glyph('P')
def _P(g): mono._P(g); feet(g, 136, CAP, 'l', -1, CLEN); feet(g, 136, 0, 'lr', 1, CLEN)

@glyph('R')
def _R(g):
    g.stem(CL, 0, CAP); feet(g, CL, CAP, 'l', -1, CLEN); feet(g, CL, 0, 'lr', 1, CLEN)
    g.S(CL, mono.CTF).L(296, mono.CTF).A(480, 506, 'h').A(296, 350, 'v').L(CL, 350)
    s, hw = diag(g, 296, 342, 508, 0, ext=(0, 50)); bot(s, 0)
    dslab(g, 508, 0, hw, 1, 'lr', l=44)

@glyph('T')
def _T(g):
    cstem(g, 300, '', 'lr'); g.bar(64, 536, mono.CTF)
    beak(g, 536, mono.CTF, -1, h=110); beak(g, 64, mono.CTF, -1, side=-1, h=110)

@glyph('U')
def _U(g):
    t = thin() * 1.1
    g.S(CL, CAP).L(CL, 240).A(300, mono.B, 'v').A(CR, 240, 'h', w=t).L(CR, CAP)
    feet(g, CL, CAP, 'lr', -1, CLEN); feet(g, CR, CAP, 'lr', -1, CLEN, wt=t)

@glyph('V')
def _V(g):
    a, ha = diag(g, 82, CAP, 300, 0); tb(a, CAP)
    b, hb = diag(g, 518, CAP, 300, 0, wt=thin()); tb(b, CAP)
    dslab(g, 82, CAP, ha, -1, l=56); dslab(g, 518, CAP, hb, -1, l=56)

@glyph('Y')
def _Y(g):
    g.stem(300, 0, 340); feet(g, 300, 0, 'lr', 1, CLEN)
    for x, w in ((84, 1), (516, thin())):
        s, hw = diag(g, x, CAP, 300, 300, wt=w, ext=(60, 0)); bot(top(s, CAP), 285)
        dslab(g, x, CAP, hw, -1, l=52)

@glyph('Z')
def _Z(g): mono._Z(g); beak(g, 84, mono.CTF, -1, side=-1); beak(g, 516, mono.BF, 1, h=116)

@glyph('Q')
def _Q(g):
    """O with a tail that swells as it sweeps out under the next letter."""
    g.ring(62, -OV, 538, CAP + OV)
    r = mono.P.V / mono.P.H
    g.S(238, 24, w=0.9).C((286, -50), (372, -128), (470, -132), w=0.62 * r).C((520, -134), (562, -134), (604, -122), w=0.6)


# ---------------------------------------------------------------- figures

@glyph('1')
def _one(g): sans._one(g); feet(g, 330, 0, 'lr', 1, 84)

@glyph('2')
def _two(g): sans._two(g); beak(g, 512, mono.BF, 1, h=92)

@glyph('3')
def _three(g):
    g.S(118, 556, w=0.5).A(300, mono.CT, 'v', w=1).A(478, 522, 'h').A(312, 374, 'v').L(236, 374)
    g.S(236, 374).L(312, 374).A(492, 200, 'h').A(300, mono.B, 'v').A(100, 160, 'h', w=0.5, t=0.82)
    r = ballr(g)
    ball(g, 118 + r * 0.45, 548); ball(g, 112 + r * 0.4, 140)

@glyph('4')
def _four(g):
    g.stem(404, 0, CAP); feet(g, 404, 0, 'lr', 1, 58); g.bar(62, 540, 208)
    lft(rgt(bot(top(g.line(376, CAP, 104, 215, wt=thin() * 1.15, ext=60), CAP), 170), 446), 62)

@glyph('5')
def _five(g):
    g.bar(150, 478, mono.CTF); g.stem(150, 340, CAP, wt=thin() * 1.3); beak(g, 478, mono.CTF, -1, h=70)
    (g.S(150, 360, w=0.5).C((150, 404), (236, 424), (304, 424), w=1).A(488, 226, 'h').A(298, mono.B, 'v')
      .A(100, 160, 'h', w=0.5, t=0.82))
    ball(g, 112 + ballr(g) * 0.4, 140)

@glyph('6')
def _six(g):
    x = 82 + mono.P.V * g.wt / 2
    g.ring(82, -OV, 518, 440)
    g.S(x, 215).L(x, 470).A(312, mono.CT, 'v').A(500, 548, 'h', w=0.5, t=0.8)
    ball(g, 486 - ballr(g) * 0.4, 574)

@glyph('9')
def _nine(g): _six(g); g.rot180(300, CAP / 2)

@glyph('7')
def _seven(g): mono._seven(g); beak(g, 84, mono.CTF, -1, side=-1, h=84)

@glyph('?')
def _quest(g):
    g.S(126, 536, w=0.5).A(300, mono.CT, 'v', w=1).A(474, 536, 'h').C((474, 420), (300, 400), (300, 236), w=0.42)
    ball(g, 126 + ballr(g) * 0.45, 528); mono._dot(g)


# ---------------------------------------------------------------- widths

_CAPW = {'E': 0.98, 'F': 0.96, 'L': 0.96, 'B': 1.0, 'P': 1.0, 'R': 1.06, 'S': 0.92, 'T': 1.08, 'J': 0.9, 'I': 1.0,
         'O': 1.24, 'Q': 1.24, 'C': 1.14, 'G': 1.18, 'D': 1.18, 'H': 1.12, 'N': 1.12, 'U': 1.1, 'A': 1.06, 'V': 1.06,
         'M': 1.08, 'W': 1.04, 'X': 1.08, 'Y': 1.08, 'K': 1.12, 'Z': 1.02}      # classical: wide rounds, narrow E F L S
WIDE = {**sans.WIDE, **{c: w * 1.21 for c, w in _CAPW.items()},
        's': 0.9, 'a': 0.95, 'e': 0.98, 'c': 0.96, 'o': 1.03, 'g': 0.96, 'r': 0.96, 'v': 0.97, 'x': 0.97, 'y': 0.97, 'z': 0.92}


@contextlib.contextmanager
def active():
    """The sans's tables with the serif's drawings, proportions and spacing on top."""
    with sans.active():
        mono.GLYPHS.update(DRAWN)
        for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            fn, wt, k, bwt = mono.GLYPHS[ch]
            mono.GLYPHS[ch] = (fn, wt * CAPWT, k, bwt * CAPWT)
        mono.ITALIC.update({'f': ''})
        saved = sans.WIDE, sans.SB, sans.SIZE, sans.CAPY, P.K, P.KC, mono.ASC, mono.TALL, mono.DOT
        sans.WIDE, sans.SB, sans.SIZE, sans.CAPY, P.K, P.KC, mono.ASC = WIDE, SB, SIZE, CAPY, K, KC, ASC
        mono.TALL = (ASC + 72, ASC + 202)
        mono.DOT = (242, -6, 358, 110)      # full stops nearer the weight of a stem than of the sans's dot
        try:
            yield
        finally:
            sans.WIDE, sans.SB, sans.SIZE, sans.CAPY, P.K, P.KC, mono.ASC, mono.TALL, mono.DOT = saved
