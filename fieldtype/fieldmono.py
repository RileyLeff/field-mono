"""Field Mono, drawn for clean outlines (clean.py). mono.py holds the earlier drawings, which the sans and serif drafts
still build on.

Every glyph is drawn in a 600 cell centred on x=300 and set in a 610 advance. Letters and figures are widened a little
about the centre (P.XS), with their stems kept at the full weight."""
import math, unicodedata
from .clean import Glyph, _cross


class P:
    W, ADV = 600, 610
    V, H = 84, 76              # stem and horizontal stroke
    K, KC = 0.69, 0.67         # squareness of lowercase bowls, and of capitals and figures (0.55 is round, 1 is a box)
    XS = 466 / 444
    XH, CAP, ASC, DESC, OV = 520, 700, 740, -220, 10


XH, CAP, ASC, DESC, OV = P.XH, P.CAP, P.ASC, P.DESC, P.OV
M, CM = XH / 2, CAP / 2
REG, BOLD = (P.V, P.H, P.XS), (124, 110, 1.03)
WEIGHTS = {'Light': 300, 'Regular': 400, 'Medium': 500, 'Semibold': 600, 'Bold': 700}
SLANT = 10
XL, XR, CL, CR, LB, RB = 134, 466, 120, 480, 78, 522       # stem centres and the outer edges of round lowercase
BL, BR, IX = 140, 460, 316                             # the stems of b p and d q, set in so two in a row do not crowd, and of i
LINE = (-260, 960)         # the line box, which box drawing fills
AXIS = 310                 # the height operators are centred on
GLYPHS, NAMES, LIGATURES = {}, {}, {}
ITALIC = {'a': '\ue001', 'd': '\ue002', 'f': '\ue003', 'i': '\ue004', 'u': '\ue005', '\u0131': '\ue006'}
ALT = {v: k for k, v in ITALIC.items()}


def set_weight(v, h, xs):
    global T, TF, B, BF, CT, CTF, HH, DS, BT, FOLD, DOT, DOT2
    P.V, P.H, P.XS = v, h, xs
    HH = h / 2
    T, TF, B, BF = XH + OV - HH, XH - HH, HH - OV, HH       # centrelines at the x-height and baseline: round, flat
    CT, CTF = CAP + OV - HH, CAP - HH                       # and at cap height
    DS = (v / REG[0]) ** 0.75                               # dots grow more slowly than stems
    DOT, DOT2 = 72 * DS - 6, XH + 6 - 72 * DS               # the centres of a full stop and of the dot above it in a colon
    BT = (v - REG[0]) / (BOLD[0] - REG[0])                  # 0 at Regular, 1 at Bold
    b = max(0, BT)
    P.K, P.KC = 0.79 - 0.085 * b, 0.77 - 0.08 * b           # the Bold turns softer: a thick stroke squares off the inside of a curve
    FOLD = v / 2 + 30                                       # a folded corner keeps an inside radius of 30 at every weight


def weight(w):
    t = (w - 400) / 300
    return tuple(r + (b - r) * t for r, b in zip(REG, BOLD))


def bw(reg, bold): return reg + (bold - reg) * BT


def spread(n=10):
    """How far the outer edges of round letters move out as they get heavier, so their insides stay open."""
    return max(0, bw(0, n))


def rnd(g, x0, y0, x1, y1, **kw): g.ring(x0 - spread(), y0, x1 + spread(), y1, **kw)


set_weight(*REG)


def glyph(chars, wt=1.0, bwt=None, k=None):
    """wt lightens a crowded glyph; bwt is the same for the Bold, where crowded glyphs need more relief."""
    def deco(fn):
        for ch in chars:
            GLYPHS[ch] = (fn, wt, wt if bwt is None else bwt, k)
        return fn
    return deco


def hv(g, wt=1.0): return P.V * g.wt * wt / 2
def hh(g, wt=1.0): return P.H * g.hs * g.wt * wt / 2


def dot(g, cx, cy, r=72):
    g.blob(cx - r * DS, cy - r * DS, cx + r * DS, cy + r * DS)


def idot(g, x):
    """The dot of i and j over a stem at x: a little left of it, because the bar at the top reaches left only."""
    dot(g, x - 14, bw(680, 684), 56)


def slope(g, x0, x1, dy, wt=1.0):
    """Level width of a diagonal that fits, edges included, between x0 and x1 and rises (or falls) by dy."""
    w = P.V * g.wt * wt
    for _ in range(12):
        w = g.across(x1 - x0 - w, dy, wt)
    return w


# ---------------------------------------------------------------- lowercase

def join(g, x, side, w=0.5):
    """Where the thinned stroke of a bowl or shoulder leaves a stem at x, toward side (1 right, -1 left).

    Its inner edge runs along the edge of the stem, so the curve flows out of it and only the outside has a notch.
    It stands 0.4 clear of that edge: two edges on one line can make the union drop the hole."""
    return x + side * ((1 - w) * hv(g) + 0.4)


def bowl(g, xs, xfar, w=0.5):
    """A bowl on a stem at xs: one closed loop, with every corner the same kind of turn."""
    s, xm, mid, d = join(g, xs, 1 if xfar > xs else -1, w), xs + (xfar - xs) * 0.54, (T + B) / 2, (T - B) * 0.4
    (g.S(s, T - d, w=w).A(xm, T, 'v', w=1).A(xfar, mid, 'h').A(xm, B, 'v').A(s, B + d, 'h', w=w).L(s, T - d).close())


def arch(g, x0, x1, branch=330, drop=1.1, w=0.5):
    """A shoulder from the stem at x0 over to a leg at x1."""
    s, xm = join(g, x0, 1, w), x0 + (x1 - x0) * 0.53
    g.S(s, 0, w=w).L(s, branch).A(xm, T, 'v', w=1).A(x1, T - (x1 - xm) * drop, 'h').L(x1, 0)


def tail(g, x, ytop, out=None):
    """The exit stroke of the italic: a stem that turns out to the right along the baseline."""
    g.S(x, ytop).L(x, BF + FOLD).A(x + FOLD, BF, 'v').L(x + (out or bw(90, 112)), BF)


def open_e(g, x0, x1, ytop, ybot, bar, gap):
    """The round part of e: a bowl that starts at the right end of its bar and stops short of closing at gap."""
    l, r, b, t = g.box(x0, ybot, x1, ytop)
    cx, cy = (l + r) / 2, (b + t) / 2
    (g.S(r, bar - hh(g)).L(r, cy).A(cx, t, 'v').A(l, cy, 'h').A(cx, b, 'v').A(r, gap + 60, 'h').trim1(y=gap))
    return r


@glyph('o')
def _o(g): rnd(g, LB, -OV, RB, XH + OV)

@glyph('c')
def _c(g):
    l, r, b, t = g.box(LB + 8 - spread(), -OV, RB + 8 + spread(), XH + OV)
    cx = (l + r) / 2
    e = bw(200, 210)           # the ends turn sooner than the back, so they are nearly upright where they are cut
    g.S(r, XH - e).A(cx, t, 'v').A(l, M, 'h').A(cx, b, 'v').A(r, e, 'h').trim0(y=XH - bw(130, 146)).trim1(y=bw(130, 146))

@glyph('e')
def _e(g):
    bar = bw(268, 276)
    l = LB - spread()
    r = open_e(g, l, RB + spread(), XH + OV, -OV, bar, bw(116, 138))
    g.bar(l + hv(g), r, bar)

@glyph('n')
def _n(g): g.stem(XL, 0, XH); arch(g, XL, XR)

@glyph('h')
def _h(g): g.stem(XL, 0, ASC); arch(g, XL, XR)

@glyph('u')
def _u(g): _n(g); g.rot180()

@glyph('m', wt=0.94, bwt=0.88)
def _m(g):
    x = bw(95, 85)             # the Bold spreads to the cell edge, so its stems can stay heavy
    g.stem(x, 0, XH)
    arch(g, x, 300, bw(336, 316), 1.0); arch(g, 300, 600 - x, bw(350, 336), 1.0)

@glyph('r')
def _r(g):
    g.stem(174, 0, XH)
    s = join(g, 174, 1)
    g.S(s, 0, w=0.5).L(s, 320).A(326, T, 'v', w=1).L(340, T).A(488, 330, 'h').trim1(y=382)

@glyph('a')
def _a(g):
    g.S(XR, 0).L(XR, 340).A(304, T, 'v').A(146, bw(362, 330), 'h').trim1(y=bw(410, 378))
    y = bw(300, 266)           # top of the bowl: lower in the Bold, to keep the opening above it
    w = bw(0.7, 0.8) if P.XS != 1 else 0.5            # the small one, for the ordinal, needs a deeper notch at the foot
    s, m = join(g, XR, -1, w), (y + B) / 2
    g.S(s, m, w=w).A(292, y, 'v', w=1).A(116, m, 'h').A(292, B, 'v').A(s, m, 'h', w=w).close()

@glyph('b')
def _b(g): g.stem(BL, 0, ASC); bowl(g, BL, 486)

@glyph('d')
def _d(g): g.stem(BR, 0, ASC); bowl(g, BR, 114)

@glyph('p')
def _p(g): g.stem(BL, DESC, XH); bowl(g, BL, 486)

@glyph('q')
def _q(g): g.stem(BR, DESC, XH); bowl(g, BR, 114)

@glyph('g')
def _g(g):
    bowl(g, XR, 120)
    g.S(XR, XH).L(XR, DESC + HH + FOLD).A(XR - FOLD, DESC + HH, 'v').L(140, DESC + HH)

@glyph('s')
def _s(g):
    g.S(468, bw(402, 384)).A(300, T, 'v').A(134, 378, 'h').A(300, 262, 'v').A(472, 142, 'h').A(300, B, 'v').A(126, bw(118, 138), 'h')

@glyph('\u0131')
def _dotless_i(g):
    """The stem stands right of centre: with nothing on its right above the base, a centred one looks far from the next letter."""
    g.stem(IX, 0, XH); g.bar(IX - 166, IX + hv(g), TF); g.bar(108, 510, BF)

@glyph('i')
def _i(g): _dotless_i(g); idot(g, IX)

@glyph('\u0237')
def _dotless_j(g):
    g.S(366, XH).L(366, DESC + HH + FOLD).A(366 - FOLD, DESC + HH, 'v').L(116, DESC + HH)
    g.bar(176, 366 + hv(g), TF)

@glyph('j')
def _j(g): _dotless_j(g); idot(g, 366)

@glyph('l')
def _l(g):
    g.S(270, ASC).L(270, BF + FOLD).A(270 + FOLD, BF, 'v').L(505, BF)
    g.bar(100, 270 + hv(g), ASC - HH)

@glyph('t')
def _t(g):
    g.S(250, 680).L(250, BF + FOLD).A(250 + FOLD, BF, 'v').L(500, BF)
    g.bar(84, 480, TF)

@glyph('f')
def _f(g):
    g.S(500, ASC - HH).L(278 + FOLD, ASC - HH).A(278, ASC - HH - FOLD, 'h').L(278, 0)
    g.bar(100, 490, TF)

def _kay(g, x, arm, leg, ytop):
    (ax, ay, bx), (cx, cy, dx) = arm, leg
    line = ((ax, ay), (bx, ytop))
    g.S(ax, ay).L(bx, ytop).trim0(x=x).trim1(y=ytop)
    g.S(cx, cy).L(dx, 0).trim0(line=line).trim1(y=0)

@glyph('k')
def _k(g): g.stem(XL, 0, ASC); _kay(g, XL, (165, 232, 474), (262, 352, 494), XH)

@glyph('v')
def _v(g): g.vee(104, 496, XH, 300, 0)

def _vv(g, xo, xb, top, mid):
    """w and W, as one shape. The inner strokes thin with the weight and leave from the edge of the feet, so the top
    counters stay open."""
    r = min(1, bw(1, 0.76))
    out, wi = [], [P.V, P.V]
    wo = [g.across(d * (xb - xo), -top) for d in (1, -1)]
    foot = [300 - d * (300 - xb - w / 2) for d, w in zip((1, -1), wo)]          # the inner edge of each foot
    for _ in range(10):
        m = sum(wi) / 2                                                         # the middle point's flat top
        tip = [300 - d * (m / 2 - w) for d, w in zip((1, -1), wi)]              # where each inner edge would reach it
        wi = [g.across(t - f, mid, r) for t, f in zip(tip, foot)]
    for i, d in enumerate((1, -1)):
        x0, x1 = 300 - d * (300 - xo), 300 - d * (300 - xb)
        o = d * wo[i] / 2
        u = (tip[i] - foot[i], mid)
        c = _cross((x0 + o, top), (x1 - x0, -top), (foot[i] - d * wi[i], 0), u)
        out.append([(x0 - o, top), (x0 + o, top), c, (300 - d * m / 2, mid), (x1 - o, 0), (foot[i], 0)])
    inner = _cross((foot[0], 0), (tip[0] - foot[0], mid), (foot[1], 0), (tip[1] - foot[1], mid))
    l, q = out
    g.poly(l[0], l[1], l[2], l[3], q[3], q[2], q[1], q[0], q[4], q[5], inner, l[5], l[4])

@glyph('w', wt=0.9, bwt=0.84)
def _w(g): _vv(g, bw(52, 62), bw(172, 158), XH, bw(440, 520))

@glyph('x')
def _x(g):
    for x in (104, 496): g.diag(x, XH, 600 - x, 0)

@glyph('y')
def _y(g):
    g.diag(496, XH, 216, DESC)
    g.S(104, XH).L(300, 0).trim0(y=XH).trim1(line=((496, XH), (216, DESC)))

def _zed(g, x0, x1, top):
    h = 2 * hh(g)
    g.rect(x0, 0, x1, h); g.rect(x0, top - h, x1, top)
    w = slope(g, x0, x1, top - 2 * h)
    g.poly((x0, h), (x0 + w, h), (x1, top - h), (x1 - w, top - h))

@glyph('z')
def _z(g): _zed(g, 92, 508, XH)


# ---------------------------------------------------------------- italic forms, drawn upright

@glyph('\ue001')
def _a_italic(g): tail(g, XR, XH); bowl(g, XR, 120)

@glyph('\ue002')
def _d_italic(g): tail(g, XR, ASC); bowl(g, XR, 120)

@glyph('\ue003')
def _f_italic(g):
    (g.S(500, ASC - HH).L(278 + FOLD, ASC - HH).A(278, ASC - HH - FOLD, 'h')
      .L(278, DESC + HH + FOLD).A(278 - FOLD, DESC + HH, 'v').L(120, DESC + HH))
    g.bar(100, 490, TF)

@glyph('\ue006')
def _dotless_i_italic(g): tail(g, 276, XH, 220); g.bar(110, 276 + hv(g), TF)

@glyph('\ue004')
def _i_italic(g): _dotless_i_italic(g); idot(g, 276)

@glyph('\ue005')
def _u_italic(g):
    g.S(XL, 0).L(XL, TF - FOLD).A(XL - FOLD, TF, 'v').L(XL - bw(90, 112), TF); arch(g, XL, XR)
    g.rot180()


# ---------------------------------------------------------------- capitals

@glyph('A')
def _A(g):
    g.vee(80, 520, 0, 300, CAP)
    g.bar(170, 430, 205)

@glyph('B')
def _B(g):
    g.stem(CL, 0, CAP)
    g.S(CL, CTF).L(296, CTF).A(454, 536, 'h').A(296, 372, 'v').L(CL, 372)
    g.S(CL, 372).L(310, 372).A(486, 205, 'h').A(310, BF, 'v').L(CL, BF)

@glyph('C')
def _C(g):
    l, r, b, t = g.box(72 - spread(), -OV, 544 + spread(4), CAP + OV)
    cx = (l + r) / 2
    g.S(r, CM).A(cx, t, 'v').A(l, CM, 'h').A(cx, b, 'v').A(r, CM, 'h').trim0(y=515).trim1(y=185)

@glyph('D')
def _D(g):
    g.stem(CL, 0, CAP)
    g.S(CL, CTF).L(250, CTF).A(484, CM, 'h').A(250, BF, 'v').L(CL, BF)

@glyph('E')
def _E(g): g.stem(148, 0, CAP); g.bar(148, 516, CTF); g.bar(148, 474, CM + 8); g.bar(148, 516, BF)

@glyph('F')
def _F(g): g.stem(156, 0, CAP); g.bar(156, 520, CTF); g.bar(156, 478, CM - 4)

@glyph('G')
def _G(g):
    l, r, b, t = g.box(64 - spread(), -OV, 536 + spread(), CAP + OV)
    cx = (l + r) / 2
    y = 307 + hh(g)            # the bowl stops flush with the top of its bar
    g.S(r, CM).A(cx, t, 'v').A(l, CM, 'h').A(cx, b, 'v').A(r, 222, 'h').L(r, y).trim0(y=495)      # upright under the bar, like the U
    g.bar(306, r, 307)

@glyph('H')
def _H(g): g.stem(CL, 0, CAP); g.stem(CR, 0, CAP); g.bar(CL, CR, CM)

@glyph('I')
def _I(g): g.stem(300, 0, CAP); g.bar(112, 488, CTF); g.bar(112, 488, BF)

@glyph('J')
def _J(g):
    g.S(414, CAP).L(414, 215).A(256, B, 'v').A(96, 200, 'h')
    g.bar(196, 414 + hv(g), CTF)

@glyph('K')
def _K(g): g.stem(CL, 0, CAP); _kay(g, CL, (150, 300, 500), (266, 428, 516), CAP)

@glyph('L')
def _L(g): g.stem(162, 0, CAP); g.bar(162, 520, BF)

@glyph('M', wt=0.97, bwt=0.9)
def _M(g):
    g.stem(102, 0, CAP); g.stem(498, 0, CAP)
    e, y = 102 - hv(g), 290
    a, b = (max(2 * hv(g), g.across(d * 198, y - CAP, 0.94)) for d in (1, -1))      # never narrower than the stem it leaves
    f = (a + b) / 4            # half the flat of the point
    top = _cross((e + a, CAP), (300 - f - e, y - CAP), (600 - e - b, CAP), (300 + f - 600 + e, y - CAP))
    g.poly((e, CAP), (e + a, CAP), top, (600 - e - b, CAP), (600 - e, CAP), (300 + f, y), (300 - f, y))

@glyph('N', wt=0.97)
def _N(g):
    g.stem(CL, 0, CAP); g.stem(CR, 0, CAP)
    a, b = CL - hv(g), CR + hv(g)
    w = slope(g, a, b, -CAP)
    g.poly((a, CAP), (a + w, CAP), (b, 0), (b - w, 0))

@glyph('O')
def _O(g): rnd(g, 62, -OV, 538, CAP + OV)

@glyph('P')
def _P(g):
    g.stem(136, 0, CAP)
    g.S(136, CTF).L(306, CTF).A(492, (CTF + 318) / 2, 'h').A(306, 318, 'v').L(136, 318)

@glyph('Q')
def _Q(g):
    rnd(g, 62, -OV, 538, CAP + OV)
    g.S(300, B).L(300, -106 + FOLD).A(300 + FOLD, -106, 'v').L(506, -106)     # clear of a following _

@glyph('R')
def _R(g):
    g.stem(CL, 0, CAP)
    g.S(CL, CTF).L(296, CTF).A(480, (CTF + 330) / 2, 'h').A(296, 330, 'v').L(CL, 330)
    g.S(296, 322).L(508, 0).trim0(y=330).trim1(y=0)

@glyph('S')
def _S(g):
    (g.S(484, 540).A(300, CT, 'v').A(110, 520, 'h').A(300, 356, 'v').A(494, 192, 'h').A(300, B, 'v').A(100, 154, 'h'))

@glyph('T')
def _T(g): g.stem(300, 0, CAP); g.bar(64, 536, CTF)

@glyph('U')
def _U(g): g.S(CL, CAP).L(CL, 240).A(300, B, 'v').A(CR, 240, 'h').L(CR, CAP)

@glyph('V')
def _V(g): g.vee(82, 518, CAP, 300, 0)

@glyph('W', wt=0.93, bwt=0.84)
def _W(g): _vv(g, bw(50, 57), bw(172, 158), CAP, bw(510, 590))

@glyph('X')
def _X(g):
    for x in (88, 512): g.diag(x, CAP, 600 - x, 0)

@glyph('Y')
def _Y(g):
    g.stem(300, 0, 330)
    for x in (84, 516): g.S(x, CAP).L(300, 300).trim0(y=CAP).trim1(x=300)

@glyph('Z')
def _Z(g): _zed(g, 84, 516, CAP)


# ---------------------------------------------------------------- figures

def _on_curve(p0, corner, p1, k):
    """The middle of a quarter turn, and a second point along its tangent there."""
    c1, c2 = (p0[0] + (corner[0] - p0[0]) * k, p0[1] + (corner[1] - p0[1]) * k), (p1[0] + (corner[0] - p1[0]) * k, p1[1] + (corner[1] - p1[1]) * k)
    m = tuple((a + 3 * b + 3 * c + d) / 8 for a, b, c, d in zip(p0, c1, c2, p1))
    t = tuple(d + c - b - a for a, b, c, d in zip(p0, c1, c2, p1))
    return m, (m[0] + t[0], m[1] + t[1])

@glyph('0')
def _zero(g):
    rnd(g, 78, -OV, 522, CAP + OV)
    l, r, b, t = g.box(78 - spread(), -OV, 522 + spread(), CAP + OV)
    cx, cy = (l + r) / 2, (b + t) / 2
    p, tp = _on_curve((cx, t), (r, t), (r, cy), g.K)           # the slash runs into the middle of the ring's stroke
    q, tq = _on_curve((cx, b), (l, b), (l, cy), g.K)
    g.S(*q, wt=0.86).L(*p).trim0(line=(q, tq)).trim1(line=(p, tp))

@glyph('1')
def _one(g):
    g.stem(310, 0, CAP); g.bar(116, 504, BF)
    x, d = 310 - hv(g), (0.68, 0.73)                           # the flag falls from the stem's top left corner
    n, l = 2 * hh(g), 244
    a, b = (x + 20, CAP + 15), (x - d[0] * l, CAP - d[1] * l)
    g.poly((x, CAP), b, (b[0] + d[1] * n, b[1] - d[0] * n), (x + 30, CAP - n / d[0] + 30 * d[1] / d[0]), (x + 30, CAP))

@glyph('2')
def _two(g):
    l, r = bw(80, 76), bw(477, 464)      # the bowl comes in as it gets bolder, so the base always carries it
    x = l + hv(g)                        # flush with the end of the bar at every weight
    g.S(bw(116, 127), 524).A(300, CT, 'v').A(r, 520, 'h').C((r, 350), (x, 330), (x, 2 * hh(g) + 24)).L(x, 0)
    g.bar(l, bw(529, 533), BF)

@glyph('3')
def _three(g):
    d = bw(18, 26)             # open on the left, so it is drawn narrower than the 8 to look as wide
    g.S(112 + d, 540).A(300, CT, 'v').A(478 - d, 536, 'h').A(312 - d, 374, 'v').L(220, 374)
    g.S(220, 374).L(312 - d, 374).A(492 - d, 200, 'h').A(300, B, 'v').A(100 + d, 172, 'h')

@glyph('4')
def _four(g):
    g.stem(404, 0, CAP); g.bar(62, 540, 208)
    y, r = 208 + hh(g), 404 + hv(g)
    w = slope(g, 62, r, CAP - y)
    g.poly((62, y), (62 + w, y), (r, CAP), (r - w, CAP)); g.rect(62, 208, 100, y)

@glyph('5')
def _five(g):
    l, r = 150, bw(468, 462)                # the top reaches nearly as far as the bowl
    x = l + hv(g)
    b = (g.S(l, 326, w=0.8).C((l, 392), (l + 76, 424), (304, 424), w=1)
          .A(r, 226, 'h').A(298, B, 'v').A(bw(128, 134), 160, 'h'))
    foot = b.right_edge_at(x)               # the stem ends exactly where the bowl's underside leaves it
    b.trim0(y=foot)
    g.stem(l, foot, CAP); g.bar(l - hv(g), bw(486, 484), CTF)

@glyph('6')
def _six(g):
    """The side of the bowl runs up into a straight leg: a curl would clash with the flat g and close up like an 8."""
    x = 82 - spread() + hv(g)
    rnd(g, 82, -OV, 518, 440)
    g.S(x, 215).C((x, 334), (141, 400), (186, 456)).L(383, CAP).trim1(y=CAP)      # 141, 400 is in line with the leg

@glyph('9')
def _nine(g): _six(g); g.rot180(300, CAP / 2)

@glyph('7')
def _seven(g):
    y = CAP - 2 * hh(g)
    g.rect(84, y, 516, CAP)
    w = g.across(516 - 236 - P.V / 2, y)
    g.poly((516, y), (516 - w, y), (236 - w / 2, 0), (236 + w / 2, 0))
    g.bar(150, 516, 350, wt=bw(0.94, 0.8))      # ends under the end of the flag

@glyph('8')
def _eight(g): rnd(g, 94, 388 - 2 * hh(g), 506, CAP + OV); rnd(g, 82, -OV, 518, 388)


# ---------------------------------------------------------------- punctuation

@glyph('.')
def _period(g): dot(g, 300, DOT)

@glyph(':')
def _colon(g): dot(g, 300, DOT); dot(g, 300, DOT2)

def comma(g, cx, cy, s=1, k=1.0, drop=272):
    """A dot whose right side runs on into a tail, drawn as one outline. s=-1 turns it over, k scales the dot."""
    r, w = 72 * DS * k, bw(66, 92) * k
    c, e = r * (1 - 0.86), r - 96 * k          # the dot's corners; where the tail's right side lands
    at = lambda x, y: (cx + s * x, cy + s * y)
    g.outline(at(r, 0), (at(r, r - c), at(r - c, r), at(0, r)), (at(c - r, r), at(-r, r - c), at(-r, 0)),
              (at(-r, c - r), at(c - r, -r), at(-14 * k, -r)), at(e - w, -drop), at(e, -drop),
              (at(e + 0.5 * (r - e), -0.71 * drop), at(r, -0.42 * drop), at(r, 0)))

@glyph(',')
def _comma(g): comma(g, 300, DOT, drop=DOT + 206)

@glyph(';')
def _semi(g): comma(g, 300, DOT, drop=DOT + 206); dot(g, 300, DOT2)

@glyph('!')
def _excl(g): g.stem(300, bw(236, 276), CAP); dot(g, 300, DOT)

@glyph('?')
def _quest(g):
    """The top of the 2, swept back to the middle in one curve and let down into a short neck."""
    (g.S(116, 540).A(300, CT, 'v').A(484, 528, 'h').C((484, 392), (300, bw(404, 420)), (300, bw(268, 298))).L(300, bw(232, 268)))
    dot(g, 300, DOT)

@glyph('\u00a1')
def _exclamdown(g): _excl(g); g.rot180()

@glyph('\u00bf')
def _questiondown(g): _quest(g); g.rot180()

@glyph("'")
def _quote(g): g.stem(300, 470, ASC + 20, wt=1.1)

@glyph('"')
def _dquote(g): g.stem(206, 470, ASC + 20); g.stem(394, 470, ASC + 20)

@glyph('`')
def _grave(g): g.diag(236, 768, 364, 612)

@glyph('(')
def _lparen(g): g.S(420, 800).C((232, 640), (232, 20), (420, -140))

@glyph(')')
def _rparen(g): _lparen(g); g.mirror()

@glyph('[')
def _lbrack(g):
    x = 236 - hv(g)
    g.rect(x, -140, x + 2 * hv(g), 800); g.rect(x, 800 - 2 * hh(g), 440, 800); g.rect(x, -140, 440, -140 + 2 * hh(g))

@glyph(']')
def _rbrack(g): _lbrack(g); g.mirror()

@glyph('{')
def _lbrace(g):
    """One zigzag stroke of five corners, so each still shows at code size. The middle one is cut flat."""
    w, m = bw(0.96, 0.85), 330
    a, b = 800 - HH * w, -140 + HH * w
    g.bent([(470, a), (236, a), (318, m + 128), (134, m), (318, m - 128), (236, b), (470, b)], w, flat={3: bw(30, 38)})

@glyph('}')
def _rbrace(g): _lbrace(g); g.mirror()

@glyph('<')
def _less(g):
    for d in (1, -1): g.S(498, AXIS + d * 274, wt=1.04).L(112, AXIS).trim1(x=112)

@glyph('>')
def _greater(g): _less(g); g.mirror()

@glyph('/')
def _slash(g): g.diag(128, -120, 472, 780)

@glyph('\\')
def _bslash(g): _slash(g); g.mirror()

@glyph('|')
def _pipe(g): g.stem(300, -140, 800)

@glyph('-')
def _hyphen(g): g.bar(112, 488, AXIS)

@glyph('_')
def _under(g): g.bar(40, 560, -110)

@glyph('+')
def _plus(g): g.bar(78, 522, AXIS); g.stem(300, 88, 532)

@glyph('=')
def _equal(g): g.bar(84, 516, AXIS + 102); g.bar(84, 516, AXIS - 102)

@glyph('*')
def _aster(g):
    cx, cy, r = 300, 290, 242
    for i in range(5):
        t = math.radians(90 + 72 * i)
        g.S(cx, cy, wt=0.9).L(cx + r * math.cos(t), cy + r * math.sin(t))

@glyph('#')
def _hash(g):
    v, h, lean = bw(0.88, 0.74), bw(0.92, 0.76), 34
    for d in (-104, 104):
        g.diag(300 + d - lean, 0, 300 + d + lean, CAP, v); g.bar(40, 560, CAP / 2 + d, wt=h)

@glyph('%')
def _percent(g):
    r, d = bw(0.74, 0.65), bw(0, 16)
    g.ring(44 - d, 400, 272 + d, CAP + OV, wt=r); g.ring(328 - d, -OV, 556 + d, 300, wt=r)
    g.diag(116, 0, 484, CAP, bw(0.74, 0.68))

@glyph('&')
def _amp(g):
    """The corners of the letters. The base sweeps up into an open arm, and the leg crosses it once on its way out."""
    w, xe = bw(0.96, 0.82), bw(514, 492)                       # xe: where the leg's centre line meets the baseline
    dx, q = (xe - 147) / (421 - B), (290 - 162) / (420 - 336)  # the slopes of the leg and of the neck, across per up
    (g.S(520, 380, wt=w).L(514, 330).C((490, 130), (410, B), (268, B)).A(84, 184, 'h')
      .C((84, 262), (162 - 46 * q, 290), (162, 336)).L(290, 420).C((290 + 34 * q, 454), (362, 484), (362, 540))
      .A(232, CT, 'v').A(102, 540, 'h').C((102, 500), (147 - 38 * dx, 459), (147, 421)).L(xe, B).trim0(y=344).trim1(y=0))

@glyph('@')
def _at(g):
    w, ko, ki = bw(0.86, 0.8), 0.94, 0.92
    l, r, b, t = g.box(40, -56, 560, CAP + OV, w)
    cx, cy = (l + r) / 2, (b + t) / 2
    g.S(r, cy, wt=w).A(cx, t, 'v', ko).A(l, cy, 'h', ko).A(cx, b, 'v', ko).L(456, b)
    g.ring(188, cy - 189, 560, cy + 189, wt=w, k=ki)

@glyph('$')
def _dollar(g):
    """A boxed S, squarer than the letter so the two differ at code size, and a thin bar all the way through."""
    k, rx, mid = 0.92, 118, 354
    xl, xr = 108 + bw(0, 6), 492 - bw(0, 6)
    (g.S(xr, 536).A(xr - rx, CT, 'v', k).L(xl + rx, CT).A(xl, (CT + mid) / 2, 'h', k).A(xl + rx, mid, 'v', k)
      .L(xr - rx, mid).A(xr, (mid + B) / 2, 'h', k).A(xr - rx, B, 'v', k).L(xl + rx, B).A(xl, 160, 'h', k))
    g.stem(300, -130, 830, wt=bw(0.68, 0.5))

@glyph('^')
def _caret(g): g.vee(146, 454, 410, 300, 716)

def zigzag(g, y, a, wt):
    """One zigzag about y, kin to the braces. Its thickness is measured straight up, so both ends are cut upright."""
    e = hh(g) * wt
    pts = [(76, y - 0.64 * a), (212, y + a), (388, y - a), (524, y + 0.64 * a)]
    g.poly(*[(x, v + e) for x, v in pts], *[(x, v - e) for x, v in pts[::-1]])

@glyph('~')
def _tilde(g): zigzag(g, AXIS, 88, bw(1.28, 1.2))

@glyph(' ')
def _space(g): pass


# ---------------------------------------------------------------- letters beyond the basic alphabet

@glyph('\u00df')
def _germandbls(g):
    at = ASC + OV - HH
    g.S(XL, 0).L(XL, 560).A(290, at, 'v').A(432, (at + 424) / 2, 'h').A(318, 424, 'v')
    g.S(290, 424).L(318, 424).A(482, 214, 'h').A(318, BF, 'v').L(236, BF)

@glyph('\u00e6', wt=0.9, bwt=0.8)
def _ae(g):
    g.S(300, 60).L(300, 350).A(196, T, 'v').A(88, 372, 'h').trim1(y=bw(430, 410))
    g.S(300, 300).L(196, 300).A(80, 156, 'h').A(196, B, 'v').A(300, 150, 'h')
    r = open_e(g, 300 - hv(g), 558, XH + OV, -OV, 268, bw(118, 132))
    g.bar(300, r, 268)

@glyph('\u0153', wt=0.9, bwt=0.8)
def _oe(g):
    v = hv(g) - 1              # the two bowls share one wall, as thick as any other stroke
    g.ring(40, -OV, 300 + v, XH + OV)
    r = open_e(g, 300 - v, 560, XH + OV, -OV, bw(268, 276), bw(116, 132))
    g.bar(300, r, bw(268, 276))

def _arms(g, x): g.stem(x, 0, CAP); g.bar(x, 540, CAP - hh(g)); g.bar(x, 510, CM + 8); g.bar(x, 540, hh(g))

@glyph('\u00c6', wt=0.94, bwt=0.86)
def _AE(g):
    x = 318 + hv(g)
    w = slope(g, 20, x, CAP)
    g.poly((20, 0), (20 + w, 0), (x, CAP), (x - w, CAP)); g.bar(140, 318, 205); _arms(g, 318)

@glyph('\u0152', wt=0.94, bwt=0.86)
def _OE(g):
    t, b = CAP - hh(g), hh(g)
    g.S(318, t).L(230, t).A(84, 520, 'h').L(84, 180).A(230, b, 'v').L(318, b); _arms(g, 318)

@glyph('\u00f0')
def _eth(g):
    rnd(g, LB, -OV, RB, 480)
    x = RB + spread() - hv(g)
    g.S(x, 235).C((x, 480), (420, 640), (218, 736))
    g.S(236, 598, wt=0.8).L(452, 716)

@glyph('\u00fe')
def _thorn(g): g.stem(BL, DESC, ASC); bowl(g, BL, 486)

@glyph('\u00de')
def _Thorn(g):
    g.stem(136, 0, CAP)
    g.S(136, 556).L(306, 556).A(492, 372, 'h').A(306, 188, 'v').L(136, 188)


# ---------------------------------------------------------------- accents: each drawn about x, inside a band (y0, y1)

LOW, CAPS, TALL = (612, 752), (772, 902), (812, 942)

def _m_acute(g, x, y0, y1, d=1): g.diag(x - 52 * d, y0, x + 62 * d, y1)
def _m_grave(g, x, y0, y1): _m_acute(g, x, y0, y1, -1)

def _m_dblacute(g, x, y0, y1):
    for dx in (-88, 82): g.diag(x + dx - 44, y0, x + dx + 50, y1)

def _m_circ(g, x, y0, y1, up=True):
    a, b = (y1, y0) if up else (y0, y1)
    g.vee(x - 128, x + 128, b, x, a)

def _m_caron(g, x, y0, y1): _m_circ(g, x, y0, y1, False)

def _m_tilde(g, x, y0, y1):
    m, a, e = (y0 + y1) / 2, (y1 - y0) / 2 - HH * 0.8, bw(6, 4)        # e: a straight end, so it is cut square
    (g.S(x - 146, m - a - e, wt=bw(1, 0.77)).L(x - 146, m - a + e).A(x - 76, m + a, 'v', 0.6)
      .C((x - 26, m + a), (x + 26, m - a), (x + 76, m - a)).A(x + 146, m + a - e, 'h', 0.6).L(x + 146, m + a + e))

def _m_macron(g, x, y0, y1): g.bar(x - 134, x + 134, (y0 + y1) / 2)
def _m_breve(g, x, y0, y1): g.S(x - 118, y1).A(x, y0 + HH * 0.8, 'v', 0.6).A(x + 118, y1, 'h', 0.6)
def _m_ring(g, x, y0, y1): g.ring(x - bw(84, 104), y0, x + bw(84, 104), y1 + bw(16, 34), wt=bw(0.85, 0.56), k=0.6)
def _m_dot(g, x, y0, y1): dot(g, x, (y0 + y1) / 2 + 2, 62)

def _m_dieresis(g, x, y0, y1):
    for dx in (-100, 100): dot(g, x + dx, (y0 + y1) / 2 + 2, 54)

def _m_cedilla(g, x, y0, y1):
    w = bw(1, 0.8)
    g.stem(x, -70, 10, w * 0.84)
    g.S(x - hv(g, w * 0.84), -70, wt=w).L(x + 16, -70).A(x + 72, -128, 'h', 0.6).A(x + 16, -186, 'v', 0.6).L(x - 70, -186)

def _m_ogonek(g, x, y0, y1):
    g.S(x - 20, BF).C((x - 20, -34), (x - 104, -50), (x - 104, -112)).A(x - 40, -176, 'v', 0.6).L(x + 40, -176)

def _m_tick(g, x, y0, y1): g.diag(x + 16, y1, x - 16, y0, 0.9)
def _m_commabelow(g, x, y0, y1): g.diag(x + 24, -76, x - 24, -196)
def _m_commaabove(g, x, y0, y1): g.diag(x - 24, y1, x + 24, y0)
def _m_slash(g, x, y0, y1): g.S(x - 196, y0).L(x + 196, y1)
def _m_bar(g, x, y0, y1): g.bar(x - 120, x + 120, (y0 + y1) / 2)
def _m_lslash(g, x, y0, y1): g.S(x - 130, y0).L(x + 130, y1)

MARKS = {0x300: _m_grave, 0x301: _m_acute, 0x302: _m_circ, 0x303: _m_tilde, 0x304: _m_macron, 0x306: _m_breve,
         0x307: _m_dot, 0x308: _m_dieresis, 0x30A: _m_ring, 0x30B: _m_dblacute, 0x30C: _m_caron,
         0x327: _m_cedilla, 0x328: _m_ogonek}
BELOW = (0x326, 0x327, 0x328)
TOPX = {'h': 200, 'l': 270, '\u0131': IX, '\ue006': 276, '\u0237': 366, 'J': 326, 'L': 190}       # where a mark sits, if not centred
CEDX = {'t': 372, 'l': 388, 'L': 330, 'r': 190}
TICK = {'d': (566, (600, 760)), 't': (424, (620, 790)), 'l': (424, (590, 760)), 'L': (300, (540, 712))}
OGOX = {'a': 470, '\ue001': 500, 'e': 400, 'A': 506, 'E': 440, 'u': 470, '\ue005': 500, 'U': 350}
DOTLESS = {'i': '\u0131', 'j': '\u0237'}
ACCENTED = ('ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝàáâãäåçèéêëìíîïñòóôõöùúûüýÿ'
            'ĀāĂăĄąĆćĈĉĊċČčĎĒēĔĕĖėĘęĚěĜĝĞğĠġĤĥĨĩĪīĬĭĮįİĴĵĹĺŃńŇňŌōŎŏŐőŔŕŘřŚśŜŝŞşŠšŢţŨũŪūŬŭŮůŰűŲųŴŵŶŷŸŹźŻżŽž'
            'ďťľĽȘșȚțĢģĶķĻļŅņŖŗŤẀẁẂẃẄẅỲỳẼẽ')
STRUCK = {'ø': ('o', _m_slash, 300, (-44, 564)), 'Ø': ('O', _m_slash, 300, (-40, 740)),      # base, mark, x, band
          'đ': ('d', _m_bar, 440, (612, 612)), 'Đ': ('D', _m_bar, 130, (CM, CM)), 'Ð': ('D', _m_bar, 130, (CM, CM)),
          'ł': ('l', _m_lslash, 270, (300, 470)), 'Ł': ('L', _m_lslash, 150, (270, 440)),
          'ħ': ('h', _m_bar, 160, (612, 612)), 'Ħ': ('H', lambda g, x, a, b: g.bar(20, 580, a), 300, (540, 540)),
          'ŧ': ('t', _m_bar, 260, (290, 290)), 'Ŧ': ('T', _m_bar, 300, (CM, CM))}
SHIFT = {'ď': -40}     # d moves over to leave its caron room in the cell
for _ch in ACCENTED + ''.join(STRUCK):
    GLYPHS[_ch] = None


def _compose(ch, ital):
    """(base, [(mark, x, band)]) for an accented or struck letter."""
    if ch in STRUCK:
        b, fn, x, band = STRUCK[ch]
        return b, [(fn, x, band)]
    d = unicodedata.decomposition(ch).split()
    base, mark = chr(int(d[0], 16)), int(d[1], 16)
    if mark == 0x30C and base in TICK:
        x, band = TICK[base]
        return base, [(_m_tick, x, band)]
    if base == 'g' and mark == 0x327:
        return base, [(_m_commaabove, 300, LOW)]
    below = mark in BELOW
    if not below:
        base = DOTLESS.get(base, base)
    shown = ITALIC.get(base, base) if ital else base
    if below:
        x = OGOX.get(shown, 300) if mark == 0x328 else CEDX.get(shown, 300)
        if mark == 0x326 or base in 'GKkLlNnRr':        # these take a comma below, whatever Unicode calls it
            return base, [(_m_commabelow, x, (0, 0))]
        return base, [(MARKS[mark], x, (0, 0))]
    return base, [(MARKS[mark], TOPX.get(shown, 300), CAPS if base.isupper() else TALL if base in 'bdfhklt' else LOW)]


# ---------------------------------------------------------------- code ligatures (dlig: off unless asked for)
# Each is drawn across its run of cells and stored hanging back over the cells before it. Cell k is centred on 300 + 610k.

_LIGNAME = {'-': 'hyphen', '>': 'greater', '<': 'less', '=': 'equal', '!': 'exclam', ':': 'colon', '|': 'bar'}

def ligature(seq):
    def deco(fn):
        ch, n = chr(0xF100 + len(LIGATURES)), len(seq)
        LIGATURES[ch] = seq
        NAMES[ch] = '_'.join(_LIGNAME[c] for c in seq) + '.liga'
        GLYPHS[ch] = (lambda g: fn(g, -(n - 1) * P.ADV), 1.0, 1.0, None)
        return fn
    return deco

def _flip(g, o, n): g.mirror(o + 300 + P.ADV * (n - 1) / 2)

def head(g, tip, dx=270, dy=230, y=AXIS, wt=1.04):
    for d in (1, -1): g.S(tip - dx, y + d * dy, wt=wt).L(tip, y).trim1(x=tip)

@ligature('->')
def _lig_arrow(g, o): g.bar(o + 112, o + 1068, AXIS); head(g, o + 1098)

@ligature('<-')
def _lig_arrow_left(g, o): _lig_arrow(g, o); _flip(g, o, 2)

@ligature('=>')
def _lig_fat_arrow(g, o):
    tip = o + 1098
    for d in (102, -102):
        g.S(o + 84, AXIS + d).L(tip - 100, AXIS + d).trim1(line=((tip, AXIS), (tip - 386, AXIS + (274 if d > 0 else -274))))
    head(g, tip, 386, 274)

@ligature('==')
def _lig_eq(g, o): g.bar(o + 84, o + 1126, AXIS + 102); g.bar(o + 84, o + 1126, AXIS - 102)

@ligature('!=')
def _lig_neq(g, o): _lig_eq(g, o); g.diag(o + 460, 20, o + 750, 600)

@ligature('===')
def _lig_eq3(g, o):
    for y in (480, AXIS, 140): g.bar(o + 84, o + 1736, y)

@ligature('!==')
def _lig_neq3(g, o): _lig_eq3(g, o); g.diag(o + 745, -20, o + 1075, 640)

@ligature('<=')
def _lig_le(g, o):
    for y in (630, 210): g.S(o + 880, y, wt=1.04).L(o + 330, 420).trim1(x=o + 330)
    g.bar(o + 330, o + 880, 60)

@ligature('>=')
def _lig_ge(g, o): _lig_le(g, o); _flip(g, o, 2)

@ligature('::')
def _lig_colons(g, o):
    for x in (404, 806): dot(g, o + x, DOT); dot(g, o + x, DOT2)

@ligature('|>')
def _lig_pipe(g, o):
    g.stem(o + 330, -140, 800)
    for d in (1, -1): g.S(o + 520, AXIS + d * 250, wt=1.04).L(o + 1060, AXIS).trim1(x=o + 1060)


def ligature_features():
    """Feature code for the ligatures: longest first, so === is taken before ==."""
    out = ['feature dlig {']
    for ch, seq in sorted(LIGATURES.items(), key=lambda kv: -len(kv[1])):
        gs, n = [_LIGNAME[c] for c in seq], len(seq)
        look = NAMES[ch].replace('.liga', '')
        out += ['  lookup %s {' % look,
                "    ignore sub %s %s' %s;" % (gs[0], gs[0], ' '.join(gs[1:])),        # part of a longer run
                "    ignore sub %s' %s %s;" % (gs[0], ' '.join(gs[1:]), gs[-1]),
                "    sub %s %s' by %s;" % (' '.join(['LIG'] * (n - 1)), gs[-1], NAMES[ch])]
        out += ["    sub %s %s' %s by LIG;" % (' '.join(['LIG'] * k), gs[k], ' '.join(gs[k + 1:])) for k in range(n - 2, -1, -1)]
        out.append('  } %s;' % look)
    return '\n'.join(out + ['} dlig;'])


PAIR = 46                  # how far each colon of :: moves towards the other, so the three gaps in d::v come out even

def pair_features(scale):
    """The spacing of ::, as a kern that moves the dots inside their cells: still two characters, two cells wide.
    Longer runs of colons keep their even step."""
    d = PAIR * scale
    return ("""
feature kern {
  lookup colon_pair {
    ignore pos colon' colon colon, colon colon' colon, colon colon colon';
    pos colon' <%d 0 0 0> colon;
    pos colon colon' <-%d 0 0 0>;
  } colon_pair;
} kern;
""" % (d, d))


# ---------------------------------------------------------------- drawing

def _shift(cs, dx, sx=1.0):
    f = lambda p: (300 + (p[0] - 300) * sx + dx, p[1])
    return [[f(c[0])] + [(s[0],) + tuple(f(q) for q in s[1:]) for s in c[1:]] for c in cs]


def _widen(ch): return ch.isalnum() and ch not in PLAIN
PLAIN = set()          # characters Python calls alphanumeric that keep their drawn width
TALL_ITALIC = set('$&?@%/\\|!()[]{}€£¥¢√∀∃∆∑∏∇₩₦ď')
UPRIGHT = set()        # characters that never slant: boxes, blocks, shapes


def _one(ch, sl):
    """One drawn glyph's contours, widened."""
    fn, wt, bwt, k = GLYPHS[ch]
    char = ALT.get(ch, ch)

    def run(v, slant):
        g = Glyph(P, bw(wt, bwt), k or (P.KC if char.isupper() or char.isdigit() or char in '$&?@' else P.K))
        keep = P.V
        P.V, P.SL = v, slant
        try:
            fn(g)
            return g.contours()
        finally:
            P.V, P.SL = keep, 0
    s = 1.0
    if P.XS != 1 and _widen(char):
        xs = [q[0] for c in run(P.V, 0) for q in [c[0]] + [p for e in c[1:] for p in e[1:]]]
        s = min(P.XS, max(1.0, 268 / max(300 - min(xs), max(xs) - 300)))       # the clamp only limits widening
    cs = run(P.V / s, sl / s)
    return _shift(cs, 0, s) if s != 1 else cs


class Parts:
    """A glyph put together from small copies of others: parts(sl) returns the contours."""
    def __init__(self, fn): self.fn = fn


def parts(chars):
    def deco(fn):
        for ch in chars: GLYPHS[ch] = Parts(lambda sl, ch=ch: fn(ch, sl))
        return fn
    return deco


def small(ch, sl, s, cx, y, r):
    """ch at scale s, centred on cx with its baseline at y, and stems r times the weight's own."""
    keep = (P.V, P.H, P.XS)
    set_weight(P.V * r / s, P.H * r / s, 1)
    try:
        cs = _one(ch, sl)
    finally:
        set_weight(*keep)
    dx = cx + sl * (y - M + s * M)
    f = lambda p: (dx + (p[0] - 300) * s, y + p[1] * s)
    return [[f(c[0])] + [(e[0],) + tuple(f(q) for q in e[1:]) for e in c[1:]] for c in cs]


def drawn(fn, sl, wt=1.0, k=None):
    """The contours of a drawing function outside the table."""
    g = Glyph(P, wt, k)
    P.SL = sl
    try:
        fn(g)
        return g.contours()
    finally:
        P.SL = 0


def contours(ch, italic=False):
    """The glyph at the current weight as overlapping contours, placed in its advance."""
    sl = math.tan(math.radians(SLANT)) if italic and ch not in UPRIGHT else 0
    if isinstance(GLYPHS[ch], Parts):
        cs = GLYPHS[ch].fn(sl)
    elif GLYPHS[ch] is None:
        base, marks = _compose(ch, italic)
        cs = _one(ITALIC.get(base, base) if italic else base, sl)
        if ch in SHIFT:
            cs = _shift(cs, SHIFT[ch])
        g = Glyph(P, 0.84)
        P.SL = sl
        try:
            for fn, x, band in marks: fn(g, x, *band)
            cs = cs + g.contours()
        finally:
            P.SL = 0
    else:
        cs = _one(ITALIC.get(ch, ch) if italic else ch, sl)
    if sl and (ch.isupper() or ch.isdigit() or ch in TALL_ITALIC):
        cs = _shift(cs, -sl * (CM - M))         # capitals and figures lean about their own middle, not the lowercase's
    return _shift(cs, (P.ADV - P.W) / 2)


from . import fieldmono_symbols  # noqa: E402,F401  (adds the symbols, Greek and terminal graphics to GLYPHS)
from . import fieldmono_signs    # noqa: E402,F401
