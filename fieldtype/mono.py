"""Field Mono: glyph skeletons. Every curve is a quarter turn with one shared tension (P.K)."""
import math
from .engine import Glyph, blob_contours


class P:
    W = 600        # the cell the glyphs are drawn in, centred on x=300
    ADV = 610      # advance: the built font sets each glyph centred in this wider cell, for looser spacing
    V = 84         # vertical stem weight
    H = 76         # horizontal stroke weight
    K = 0.69       # curve tension of lowercase centerlines: 0.55 is a circle, 1.0 is a box
    KC = 0.67      # the same for capitals and figures, whose larger bowls need less
    XS = 466 / 444 # letters and figures are drawn on a 444 bowl and widened to 466 at build time, stems kept at V
    # @ and & are the one deliberate exception: they carry their own squarer tensions (0.92-0.96).
    XH = 520
    CAP = 700
    ASC = 740
    DESC = -220
    OV = 10        # overshoot of round shapes past flat ones


GLYPHS = {}
BIG = 3000


def glyph(chars, wt=1.0, k=None, bwt=None):
    """wt lightens a crowded glyph; bwt is the same for the bold, where crowded glyphs need more relief."""
    def deco(fn):
        for ch in chars:
            GLYPHS[ch] = (fn, wt, k, wt if bwt is None else bwt)
        return fn
    return deco


def top(s, y): return s.cut(-BIG, y, BIG, BIG)
def bot(s, y): return s.cut(-BIG, -BIG, BIG, y)
def lft(s, x): return s.cut(-BIG, -BIG, x, BIG)
def rgt(s, x): return s.cut(x, -BIG, BIG, BIG)
def tb(s, y1, y0=0): return bot(top(s, y1), y0)


XH, CAP, ASC, DESC, OV = P.XH, P.CAP, P.ASC, P.DESC, P.OV
M, CM = XH / 2, CAP / 2
REG = (P.V, P.H, P.XS)     # the regular weight: V, H, XS
BOLD = (124, 110, 1.03)    # the bold: stems between Commit Mono 700 (120) and SF Mono Bold (134)


def set_weight(v, h, xs):
    """Set the stroke weights and the build-time widening, and move the centerlines that sit half a stroke inside
    the x-height, cap height and baseline. HH is half a horizontal stroke; DS scales dots with the stems."""
    global T, TF, B, BF, CT, CTF, HH, DS, BT, FOLD
    P.V, P.H, P.XS = v, h, xs
    HH = h / 2
    T, TF, B, BF = XH + OV - HH, XH - HH, HH - OV, HH       # lowercase centerlines
    CT, CTF = CAP + OV - HH, CAP - HH                       # capital centerlines
    DS = (v / REG[0]) ** 0.75
    FOLD = v / 2 + 20      # centreline radius of the tight corner where a stem folds into a flat terminal (Q, g, j, f, t,
                           # l, ?): the inside of the corner keeps a radius of 20 at every weight
    BT = (v - REG[0]) / (BOLD[0] - REG[0])      # 0 at regular, 1 at bold


WEIGHTS = {'Light': 300, 'Regular': 400, 'Medium': 500, 'Semibold': 600, 'Bold': 700}


def weight(wght):
    """(V, H, XS) for a weight on the usual 100-900 scale, on the line through the regular (400) and the bold (700)."""
    t = (wght - 400) / 300
    return tuple(r + (b - r) * t for r, b in zip(REG, BOLD))


def bw(reg, bold):
    """A value that differs between the weights, interpolated by the current weight."""
    return reg + (bold - reg) * BT


set_weight(*REG)
XL, XR = 134, 466          # lowercase stem centres
CL, CR = 120, 480          # capital stem centres
LB, RB = 78, 522           # outer edges of round lowercase


def _blob(g, x0, y0, x1, y1):
    """A dot, grown about its centre in heavier weights."""
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 * DS, (y1 - y0) / 2 * DS
    return g.blob(cx - rx, cy - ry, cx + rx, cy + ry)


def _zdiag(g, x0, x1, ybot, ytop):
    """Diagonal of z/Z: its upper edge leaves the bottom bar's left end, its lower edge meets the top bar's right end."""
    dx, dy = x1 - x0, ytop - ybot
    w = P.H + (P.V - P.H) * 0.55
    for _ in range(4):
        a = math.atan2(dy, dx) + math.asin(w * g.wt / math.hypot(dx, dy))
        w = P.H + (P.V - P.H) * math.sin(a) ** 2
    c, s_ = math.cos(a), math.sin(a)
    h = w * g.wt / 2
    p0, p1 = (x0 + s_ * h, ybot - c * h), (x1 - s_ * h, ytop + c * h)
    return lft(rgt(g.line(p0[0], p0[1], p1[0], p1[1], ext=120), x1), x0)


# ---------------------------------------------------------------- lowercase

def _bowl(g, xs, xfar, top_, bot_, w=0.58, deep=None):
    """Bowl attached to a stem at xs, bulging to xfar. Thins where it meets the stem.
    deep='top' or 'bottom' makes that junction branch deeper and thinner and the other one shallower, so b/p
    (stem first, branch at the top) are not mirror images of d/q (bowl first)."""
    xm = xs + (xfar - xs) * 0.54
    mid = (top_ + bot_) / 2
    h = top_ - bot_
    brt, wt_ = (h * 0.37, 0.5) if deep == 'top' else (h * 0.21, 0.72) if deep == 'bottom' else (h * 0.3, w)
    brb, wb = (h * 0.37, 0.5) if deep == 'bottom' else (h * 0.21, 0.72) if deep == 'top' else (h * 0.3, w)
    hx = (xm - xs) * 0.62
    return (g.S(xs, top_ - brt, w=wt_).C((xs, top_ - brt * 0.3), (xm - hx, top_), (xm, top_), w=1)
            .A(xfar, mid, 'h').A(xm, bot_, 'v').C((xm - hx, bot_), (xs, bot_ + brb * 0.3), (xs, bot_ + brb), w=wb))



def _arch(g, x0, x1, ybot=0, branch=350, drop=1.1):
    """Shoulder from a stem at x0 over to a leg at x1."""
    xm = x0 + (x1 - x0) * 0.53
    yq = T - (x1 - xm) * drop
    return g.S(x0, branch, w=0.55).C((x0, branch + 90), (xm - (xm - x0) * 0.6, T), (xm, T), w=1).A(x1, yq, 'h').L(x1, ybot)


@glyph('o')
def _o(g): g.ring(LB, -OV, RB, XH + OV)

@glyph('c')
def _c(g): g.ring(LB + 8, -OV, RB + 8, XH + OV).cut(308, 128, BIG, 392)

@glyph('e')
def _e(g):
    g.ring(LB, -OV, RB, XH + OV).cut(300, 112, BIG, bw(230, 221))
    g.bar(120, 480, bw(268, 276))

@glyph('n')
def _n(g):
    g.stem(XL, 0, XH); _arch(g, XL, XR)

@glyph('h')
def _h(g):
    g.stem(XL, 0, ASC); _arch(g, XL, XR)

@glyph('u')
def _u(g):
    _n(g); g.rot180()

@glyph('m', wt=0.95, bwt=0.88)
def _m(g):
    x = bw(104, 91)      # the bold spreads to the cell edge, so its stems can stay heavy
    g.stem(x, 0, XH); g.stem(300, 0, XH - 40)
    _arch(g, x, 300, branch=370, drop=1.0); _arch(g, 300, 600 - x, branch=370, drop=1.0)

@glyph('r')
def _r(g):
    g.stem(186, 0, XH)
    g.S(186, 340, w=0.55).C((186, 430), (280, T), (362, T), w=1).A(500, 330, 'h').cut(300, -BIG, BIG, 382)

@glyph('a')
def _a(g):
    g.S(XR, 0).L(XR, 340).A(304, T, 'v').A(140, 356, 'h').cut(-BIG, -BIG, 304, bw(430, 404))
    y = bw(302, 278)     # top of the bowl: lower in the bold, to keep the opening above it
    (g.S(XR, 180, w=0.58).C((XR, y - 46), (372, y), (296, y), w=1).A(116, y / 2 + 12, 'h').A(280, B, 'v')
      .C((352, B), (404, 84), (XR - 24, 196), w=0.5))

# ---- italic forms (drawn upright, slanted by the build)

def _tail(g, x, ytop, out=88):
    """A stem that turns out to the right along the baseline: the exit stroke of the italic."""
    return g.S(x, ytop).L(x, BF + FOLD).A(x + FOLD, BF, 'v').L(x + out, BF)

@glyph('\ue001')
def _a_italic(g):
    """One storey: the bowl of d and q on a stem that stops at the x-height."""
    _tail(g, XR, XH); _bowl(g, XR, 120, T, B, deep='bottom')

@glyph('\ue002')
def _d_italic(g):
    _tail(g, XR, ASC); _bowl(g, XR, 120, T, B, deep='bottom')

@glyph('\ue003')
def _f_italic(g):
    """The stem runs on through the baseline and hooks left, answering the hook at the top."""
    (g.S(500, ASC - HH).L(278 + FOLD, ASC - HH).A(278, ASC - HH - FOLD, 'h')
      .L(278, DESC + HH + FOLD).A(278 - FOLD, DESC + HH, 'v').L(120, DESC + HH))
    g.bar(100, 490, TF)

@glyph('\ue004')
def _i_italic(g):
    """The foot of l in place of the base bar."""
    _dotless_i_italic(g); _blob(g, 214, 622, 338, 746)

@glyph('\ue006')
def _dotless_i_italic(g):
    _tail(g, 276, XH, out=220); g.bar(110, 318, TF)

@glyph('\ue005')
def _u_italic(g):
    g.S(XL, 0).L(XL, TF - FOLD).A(XL - FOLD, TF, 'v').L(XL - 88, TF); _arch(g, XL, XR)
    g.rot180()

@glyph('b')
def _b(g):
    g.stem(XL, 0, ASC); _bowl(g, XL, 480, T, B, deep='top')

@glyph('d')
def _d(g):
    g.stem(XR, 0, ASC); _bowl(g, XR, 120, T, B, deep='bottom')

@glyph('p')
def _p(g):
    g.stem(XL, DESC, XH); _bowl(g, XL, 480, T, B, deep='top')

@glyph('q')
def _q(g):
    g.stem(XR, DESC, XH); _bowl(g, XR, 120, T, B, deep='bottom')

@glyph('g')
def _g(g):
    _bowl(g, XR, 120, T, B)
    g.S(XR, XH).L(XR, DESC + HH + FOLD).A(XR - FOLD, DESC + HH, 'v').L(140, DESC + HH)

@glyph('s')
def _s(g):
    g.S(468, 402).A(300, T, 'v').A(134, 378, 'h').A(300, 262, 'v').A(472, 142, 'h').A(300, B, 'v').A(126, 118, 'h')

@glyph('i')
def _i(g):
    _dotless_i(g); _blob(g, 238, 622, 362, 746)

@glyph('\u0131')
def _dotless_i(g):
    g.stem(300, 0, XH); g.bar(134, 342, TF); g.bar(104, 504, BF)

@glyph('j')
def _j(g):
    _dotless_j(g); _blob(g, 304, 622, 428, 746)

@glyph('\u0237')
def _dotless_j(g):
    g.S(366, XH).L(366, DESC + HH + FOLD).A(366 - FOLD, DESC + HH, 'v').L(116, DESC + HH)
    g.bar(176, 408, TF)

@glyph('l')
def _l(g):
    g.S(270, ASC).L(270, BF + FOLD).A(270 + FOLD, BF, 'v').L(505, BF)
    g.bar(100, 312, ASC - HH)

@glyph('t')
def _t(g):
    g.S(250, 680).L(250, BF + FOLD).A(250 + FOLD, BF, 'v').L(500, BF)
    g.bar(84, 480, TF)

@glyph('f')
def _f(g):
    g.S(500, ASC - HH).L(278 + FOLD, ASC - HH).A(278, ASC - HH - FOLD, 'h').L(278, 0)
    g.bar(100, 490, TF)

@glyph('k')
def _k(g):
    g.stem(XL, 0, ASC)
    lft(top(g.line(165, 232, 474, XH, ext=50), XH), XL)
    bot(g.line(262, 352, 494, 0, ext=(0, 50)), 0)

@glyph('v')
def _v(g):
    tb(g.line(104, XH, 300, 0), XH); tb(g.line(496, XH, 300, 0), XH)

def _vv(g, xo, xb, top, a, lift):
    """w and W. In the bold the outer strokes stand up, the middle apex rises to a flat top and the inner
    strokes thin, so the two top counters stay open; the thinner inner strokes shift to stay flush with
    the feet."""
    r = bw(1, 0.76)
    hw = lambda dx, h, wt: P.V * g.wt * wt / 2 * math.hypot(dx, h) / h      # horizontal half-width of a stroke
    xi = xb + bw(0, hw(xb - xo, top, 1) - hw(300 - xb, a, r))
    tb(g.line(xo, top, xb, 0), top); tb(g.line(600 - xo, top, 600 - xb, 0), top)
    tb(g.line(300, a, xi, 0, wt=r), a + lift); tb(g.line(300, a, 600 - xi, 0, wt=r), a + lift)

@glyph('w', wt=0.93, bwt=0.84)
def _w(g): _vv(g, bw(82, 70), bw(186, 164), XH, bw(420, 520), bw(20, 0))

@glyph('x')
def _x(g):
    tb(g.line(104, XH, 496, 0), XH); tb(g.line(496, XH, 104, 0), XH)

@glyph('y')
def _y(g):
    tb(g.line(104, XH, 300, 0), XH)
    tb(g.line(496, XH, 216, DESC), XH, DESC)

@glyph('z')
def _z(g):
    g.bar(92, 508, TF); g.bar(92, 508, BF)
    tb(_zdiag(g, 92, 508, P.H, XH - P.H), XH)


# ---------------------------------------------------------------- capitals

@glyph('A')
def _A(g):
    tb(g.line(300, CAP, 80, 0), CAP); tb(g.line(300, CAP, 520, 0), CAP)
    g.bar(160, 440, 205)

@glyph('B')
def _B(g):
    g.stem(CL, 0, CAP)
    g.S(CL, CTF).L(296, CTF).A(454, 516, 'h').A(296, 372, 'v').L(CL, 372)
    g.S(CL, 372).L(310, 372).A(486, 205, 'h').A(310, BF, 'v').L(CL, BF)

@glyph('C')
def _C(g): g.ring(72, -OV, 544, CAP + OV).cut(308, 185, BIG, 515)

@glyph('D')
def _D(g):
    g.stem(CL, 0, CAP)
    g.S(CL, CTF).L(250, CTF).A(484, CM, 'h').A(250, BF, 'v').L(CL, BF)

@glyph('E')
def _E(g):
    g.stem(148, 0, CAP); g.bar(148, 516, CTF); g.bar(148, 474, CM + 8); g.bar(148, 516, BF)

@glyph('F')
def _F(g):
    g.stem(156, 0, CAP); g.bar(156, 520, CTF); g.bar(156, 478, CM - 4)

@glyph('G')
def _G(g):
    g.ring(64, -OV, 536, CAP + OV).cut(300, 345, BIG, 495)
    g.bar(306, 500, 307)

@glyph('H')
def _H(g):
    g.stem(CL, 0, CAP); g.stem(CR, 0, CAP); g.bar(CL, CR, CM)

@glyph('I')
def _I(g):
    g.stem(300, 0, CAP); g.bar(112, 488, CTF); g.bar(112, 488, BF)

@glyph('J')
def _J(g):
    g.S(414, CAP).L(414, 215).A(256, B, 'v').A(96, 200, 'h').cut(-BIG, 220, 256, BIG)
    g.bar(196, 456, CTF)

@glyph('K')
def _K(g):
    g.stem(CL, 0, CAP)
    lft(top(g.line(150, 300, 500, CAP, ext=50), CAP), CL)
    bot(g.line(266, 428, 516, 0, ext=(0, 50)), 0)

@glyph('L')
def _L(g):
    g.stem(162, 0, CAP); g.bar(162, 520, BF)

@glyph('M', wt=0.97, bwt=0.9)
def _M(g):
    g.stem(102, 0, CAP); g.stem(498, 0, CAP)
    for x in (102, 498):
        lft(rgt(bot(top(g.line(x, CAP, 300, 290, wt=0.94), CAP), 290), 537), 63)

@glyph('N', wt=0.97)
def _N(g):
    g.stem(CL, 0, CAP); g.stem(CR, 0, CAP)
    lft(rgt(tb(g.line(CL, CAP, CR, 0), CAP), 521), 79)

@glyph('O')
def _O(g): g.ring(62, -OV, 538, CAP + OV)

@glyph('P')
def _P(g):
    g.stem(136, 0, CAP)
    g.S(136, CTF).L(306, CTF).A(492, 490, 'h').A(306, 318, 'v').L(136, 318)

@glyph('Q')
def _Q(g):
    g.ring(62, -OV, 538, CAP + OV)
    g.S(300, B).L(300, -106 + FOLD).A(300 + FOLD, -106, 'v').L(506, -106)   # stops short of the bowl's edge, clear of a following _

@glyph('R')
def _R(g):
    g.stem(CL, 0, CAP)
    g.S(CL, CTF).L(296, CTF).A(480, 496, 'h').A(296, 330, 'v').L(CL, 330)
    bot(g.line(296, 322, 508, 0, ext=(0, 50)), 0)

@glyph('S')
def _S(g, k=None):
    (g.S(484, 540).A(300, CT, 'v', k).A(110, 506, 'h', k).A(300, 356, 'v', k).A(494, 192, 'h', k)
      .A(300, B, 'v', k).A(100, 154, 'h', k))

@glyph('T')
def _T(g):
    g.stem(300, 0, CAP); g.bar(64, 536, CTF)

@glyph('U')
def _U(g):
    g.S(CL, CAP).L(CL, 240).A(300, B, 'v').A(CR, 240, 'h').L(CR, CAP)

@glyph('V')
def _V(g):
    tb(g.line(82, CAP, 300, 0), CAP); tb(g.line(518, CAP, 300, 0), CAP)

@glyph('W', wt=0.93, bwt=0.84)
def _W(g): _vv(g, bw(50, 46), bw(172, 152), CAP, bw(500, 590), bw(25, 0))

@glyph('X')
def _X(g):
    tb(g.line(88, CAP, 512, 0), CAP); tb(g.line(512, CAP, 88, 0), CAP)

@glyph('Y')
def _Y(g):
    g.stem(300, 0, 340)
    for x in (84, 516):
        bot(top(g.line(x, CAP, 300, 300, ext=(60, 0)), CAP), 285)

@glyph('Z')
def _Z(g):
    g.bar(84, 516, CTF); g.bar(84, 516, BF)
    tb(_zdiag(g, 84, 516, P.H * g.wt, CAP - P.H * g.wt), CAP)


# ---------------------------------------------------------------- figures

@glyph('0')
def _zero(g):
    g.ring(78, -OV, 522, CAP + OV)
    g.S(150, 60, wt=0.86).L(450, 640).clip(blob_contours(100, 14, 500, 686, 0.8))

@glyph('1')
def _one(g):
    g.stem(310, 0, CAP); g.bar(116, 504, BF)
    rgt(top(g.line(318, 688, 130, 548, ext=60), CAP), 352)

@glyph('2')
def _two(g):
    g.S(112, 524).A(300, CT, 'v').A(486, 506, 'h').C((486, 360), (124, 290), (124, 70)).L(124, HH)   # down into the bar at every weight
    g.bar(82, 512, BF)

@glyph('3')
def _three(g):
    g.S(112, 540).A(300, CT, 'v').A(478, 522, 'h').A(312, 374, 'v').L(220, 374)
    g.S(220, 374).L(312, 374).A(492, 200, 'h').A(300, B, 'v').A(100, 172, 'h')

@glyph('4')
def _four(g):
    g.stem(404, 0, CAP); g.bar(62, 540, 208)
    lft(rgt(bot(top(g.line(376, CAP, 104, 215, ext=60), CAP), 170), 446), 62)

@glyph('5')
def _five(g):
    g.bar(150, 488, CTF); g.stem(150, 340, CAP)
    g.S(150, 360, w=0.8).C((150, 404), (236, 424), (304, 424), w=1).A(488, 226, 'h').A(298, B, 'v').A(108, 160, 'h')

@glyph('6')
def _six(g):
    g.ring(82, -OV, 518, 440)
    g.S(124, 215).L(124, 470).A(304, CT, 'v').A(484, 530, 'h')

@glyph('9')
def _nine(g):
    _six(g); g.rot180(300, CAP / 2)

@glyph('7')
def _seven(g):
    g.bar(84, 516, CTF)
    rgt(tb(g.line(472, CTF, 236, 0, ext=80), CAP), 516)

@glyph('8')
def _eight(g):
    g.ring(94, 312, 506, CAP + OV); g.ring(82, -OV, 518, 388)


# ---------------------------------------------------------------- punctuation

DOT = (228, -6, 372, 138)

def _dot(g, y=0, x=0): _blob(g, DOT[0] + x, DOT[1] + y, DOT[2] + x, DOT[3] + y)

@glyph('.')
def _period(g): _dot(g)

@glyph(',')
def _comma(g):
    _dot(g); bot(g.line(326, 50, 246, -150, wt=0.85, ext=30), -160)

@glyph(':')
def _colon(g):
    _dot(g); _dot(g, 388)

@glyph(';')
def _semi(g):
    _comma(g); _dot(g, 388)

@glyph('!')
def _excl(g):
    g.stem(300, 232, CAP); _dot(g)

@glyph('?')
def _quest(g):
    (g.S(116, 540).A(300, CT, 'v').A(482, 540, 'h').L(482, 400 + FOLD).A(482 - FOLD, 400, 'v')
      .L(300 + FOLD, 400).A(300, 400 - FOLD, 'h').L(300, 232))
    _dot(g)

@glyph("'")
def _quote(g): g.stem(300, 470, ASC + 20, wt=1.1)

@glyph('"')
def _dquote(g):
    g.stem(206, 470, ASC + 20); g.stem(394, 470, ASC + 20)

@glyph('`')
def _grave(g): g.S(226, 772).L(374, 606)

@glyph('(')
def _lparen(g): g.S(420, 800).C((232, 640), (232, 20), (420, -140))

@glyph(')')
def _rparen(g):
    _lparen(g); g.mirror()

@glyph('[')
def _lbrack(g):
    g.stem(236, -140, 800); g.bar(236, 440, 800 - HH); g.bar(236, 440, -140 + HH)

@glyph(']')
def _rbrack(g):
    _lbrack(g); g.mirror()

@glyph('{')
def _lbrace(g):
    lft(g.poly([(456, 762), (322, 762), (296, 420), (160, 330), (296, 240), (322, -102), (456, -102)]), 150)

@glyph('}')
def _rbrace(g):
    _lbrace(g); g.mirror()

@glyph('<')
def _less(g):
    for y in (584, 36): lft(g.line(498, y, 112, 310, wt=1.04, ext=(0, 60)), 112)

@glyph('>')
def _greater(g):
    _less(g); g.mirror()

@glyph('/')
def _slash(g): bot(top(g.line(128, -120, 472, 780), 780), -120)

@glyph('\\')
def _bslash(g):
    _slash(g); g.mirror()

@glyph('|')
def _pipe(g): g.stem(300, -140, 800)

@glyph('-')
def _hyphen(g): g.bar(112, 488, 310)

@glyph('_')
def _under(g): g.bar(40, 560, -110)

@glyph('+')
def _plus(g):
    g.bar(78, 522, 310); g.stem(300, 88, 532)

@glyph('=')
def _equal(g):
    g.bar(84, 516, 412); g.bar(84, 516, 208)

@glyph('*')
def _aster(g):
    # five arms from a shared centre, one pointing up: bigger and more open than a six-arm star at code sizes
    cx, cy, r = 300, 288, 225
    for i in range(5):
        t = math.radians(90 + 72 * i)
        g.S(cx, cy, wt=0.9).L(cx + r * math.cos(t), cy + r * math.sin(t))

@glyph('#')
def _hash(g):
    r = bw(1, 0.8)      # relief in the bold, to keep the middle open
    for d in (-112, 112):
        g.stem(300 + d, 80, 600, wt=r * 78 / REG[0]); g.bar(40, 560, 340 + d, wt=r * 78 / REG[1])

@glyph('%')
def _percent(g):
    r, d = bw(0.74, 0.65), bw(0, 16)      # the bold rings widen and lighten to keep their counters open
    g.ring(44 - d, 400, 272 + d, CAP + OV, wt=r); g.ring(328 - d, -OV, 556 + d, 300, wt=r)
    tb(g.line(116, 0, 484, CAP, wt=bw(0.74, 0.68)), CAP)

@glyph('&')
def _amp(g, k=0.93, kb=0.96):
    """Boxed: flat base, and the leg lands in a sharp bottom-right corner that the upright arm rises from."""
    w = 0.93
    hv, hh = P.V * w / 2, P.H * w / 2
    st = (g.S(500, B, wt=w).L(280, B).A(98, 220, 'h', kb).L(98, 240)
          .C((98, 290), (126, 314), (166, 340)).L(310, 433.6).C((350, 460), (366, 486), (366, 530))
          .A(232, CT, 'v', k).A(98, 530, 'h', k).L(98, 510).C((98, 462), (115, 444.9), (138, 420)).L(536, -11))
    st.cut(-BIG, -BIG, BIG, B - hh); st.cut(500 + hv, -BIG, BIG, BIG)
    g.S(500, B - hh, wt=w).L(500, 320)

@glyph('@')
def _at(g, ko=0.94, ki=0.92):
    w = 0.8
    g.ring(40, -56, 560, CAP + OV, wt=w, k=ko).cut(440, -BIG, BIG, 327)
    g.ring(188, 138, 560, 516, wt=w, k=ki)

@glyph('$')
def _dollar(g):
    _S(g); g.stem(300, -100, 800, wt=0.72)

@glyph('^')
def _caret(g):
    for x in (146, 454): bot(top(g.line(x, 420, 300, 716), 716), 410)

@glyph('~')
def _tilde(g): g.S(88, 250).L(88, 290).A(180, 372, 'v').C((262, 372), (338, 248), (420, 248)).A(512, 330, 'h').L(512, 370)

@glyph(' ')
def _space(g): pass


@glyph('\u00a1')
def _exclamdown(g): _excl(g); g.rot180()

@glyph('\u00bf')
def _questiondown(g): _quest(g); g.rot180()


# ---------------------------------------------------------------- letters beyond the basic alphabet

@glyph('\u00df')
def _germandbls(g):
    at = ASC + OV - HH
    g.S(XL, 0).L(XL, 560).A(290, at, 'v').A(432, 588, 'h').A(318, 424, 'v')
    g.S(300, 424).L(318, 424).A(482, 214, 'h').A(318, BF, 'v').L(236, BF)

@glyph('\u00e6', wt=0.9, bwt=0.8)
def _ae(g):
    g.S(300, 60).L(300, 350).A(196, T, 'v').A(88, 372, 'h').cut(-BIG, -BIG, 196, bw(430, 410))
    g.S(300, 300).L(196, 300).A(80, 156, 'h').A(196, B, 'v').L(300, B)
    g.S(300, 150).A(410, B, 'v').A(522, 150, 'h').cut(410, bw(118, 112), BIG, BIG)
    g.S(300, 350).A(410, T, 'v').A(522, 350, 'h').L(522, 268).L(300, 268)

@glyph('\u00c6', wt=0.94, bwt=0.86)
def _AE(g):
    tb(g.line(300, CAP, 56, 0), CAP); g.stem(318, 0, CAP); g.bar(150, 318, 205)
    g.bar(300, 540, CTF); g.bar(318, 510, CM + 8); g.bar(318, 540, BF)

@glyph('\u0153', wt=0.9, bwt=0.8)
def _oe(g):
    g.ring(40, -OV, 336, XH + OV)
    g.ring(264, -OV, 560, XH + OV).cut(412, 112, BIG, bw(230, 221)); g.bar(300, 520, bw(268, 276))

@glyph('\u0152', wt=0.94, bwt=0.86)
def _OE(g):
    g.S(318, CTF).L(230, CTF).A(84, 520, 'h').L(84, 180).A(230, BF, 'v').L(318, BF)
    g.stem(318, 0, CAP); g.bar(318, 540, CTF); g.bar(318, 510, CM + 8); g.bar(318, 540, BF)

@glyph('\u00f0')
def _eth(g):
    g.ring(LB, -OV, RB, 480)
    g.S(RB - P.V / 2, 230).C((RB - P.V / 2, 470), (420, 640), (218, 736))
    tb(g.line(236, 598, 452, 716, wt=0.8, ext=30), 740, 574)

@glyph('\u00fe')
def _thorn(g):
    g.stem(XL, DESC, ASC); _bowl(g, XL, 480, T, B, deep='top')

@glyph('\u00de')
def _Thorn(g):
    g.stem(136, 0, CAP)
    g.S(136, 556).L(306, 556).A(492, 372, 'h').A(306, 188, 'v').L(136, 188)


# ---------------------------------------------------------------- Gujarati
# No headline: letters stand GH tall, between the Latin x-height and capitals, and most hang off a full-height
# stem on the right. Built from the same strokes and the same squareness as the Latin.
# Held for the proportional families, where letters can take their natural widths: these are kept in their own
# table and are not built into the mono. GLYPHS.update(GUJARATI) brings them in.

GUJARATI = {}

def gujarati(chars):
    def deco(fn):
        for ch in chars:
            GUJARATI[ch] = (fn, 1.0, None, 1.0)
        return fn
    return deco

GH = 600
GX = 470                                   # the right-hand stem

def _gt(): return GH + OV - HH             # centreline of a round top
def _gtf(): return GH - HH                 # and of a flat one

def _knot(g, x, y):
    """The filled knot that ends a stroke on the left."""
    g.blob(x - 62, y - 92, x + 58, y + 62, k=0.7)

def _hooktop(g, x):
    """A stem that starts with a short flag to the left."""
    return g.S(x - 62, _gtf()).L(x - 44, _gtf()).A(x, _gtf() - 44, 'h')

@gujarati('\u0a97')      # ga
def _gu_ga(g):
    g.S(92, 528).A(212, _gt(), 'v').A(350, 386, 'h').A(212, 204, 'v').A(84, 304, 'h')
    g.stem(GX + 8, 0, GH)

@gujarati('\u0aae')      # ma
def _gu_ma(g):
    _hooktop(g, 140).L(140, 290); g.bar(140, GX, 290); _knot(g, 128, 258)
    g.stem(GX, 0, GH)

@gujarati('\u0aa8')      # na
def _gu_na(g):
    g.bar(150, GX, 330); _knot(g, 140, 300)
    g.stem(GX, 0, GH)

@gujarati('\u0aaa')      # pa
def _gu_pa(g):
    _hooktop(g, 140).L(140, 330).A(300, 190, 'v').A(GX, 340, 'h')
    g.stem(GX, 0, GH)

@gujarati('\u0ab0')      # ra
def _gu_ra(g):
    g.S(118, 500).A(268, _gt(), 'v').A(424, 444, 'h').A(280, 300, 'v').L(96, 300)
    g.S(250, 300).A(136, 168, 'h').A(296, B, 'v').A(458, 100, 'h')

@gujarati('\u0ab5')      # va
def _gu_va(g):
    g.S(GX, _gtf()).L(288, _gtf()).A(104, 378, 'h').A(288, 182, 'v').A(GX, 256, 'h')
    g.stem(GX, 0, GH)

@gujarati('\u0a9f')      # tta
def _gu_tta(g):
    g.S(104, 500).A(262, _gt(), 'v').A(420, 452, 'h').C((420, 330), (100, 286), (100, 152)).A(268, B, 'v').A(446, 92, 'h')

@gujarati('\u0aa1')      # dda
def _gu_dda(g):
    g.S(448, 500).A(276, _gt(), 'v').A(106, 446, 'h').C((106, 316), (452, 290), (452, 154)).A(276, B, 'v').A(96, 96, 'h')

@gujarati('\u0a95')      # ka
def _gu_ka(g):
    _gu_dda(g); g.line(70, 250, 530, 340, ext=0)

@gujarati('\u0aa4')      # ta
def _gu_ta(g):
    g.S(GX, 440).L(290, 440).A(110, 240, 'h').A(290, BF, 'v').L(352, BF)
    g.stem(GX, 0, GH)


# ---------------------------------------------------------------- accents
# Each mark is drawn about a centre x inside a band (y0, y1): just above the x-height for lowercase, above the
# capitals, or above an ascender. An accented letter is its base letter plus marks, so it follows the base
# through every weight and into the italic.

LOW, CAPS, TALL = (612, 752), (772, 902), (812, 942)

def _m_acute(g, x, y0, y1, d=1):
    tb(g.line(x - 52 * d, y0, x + 62 * d, y1, ext=40), y1, y0)

def _m_grave(g, x, y0, y1): _m_acute(g, x, y0, y1, -1)

def _m_dblacute(g, x, y0, y1):
    for dx in (-88, 82):
        tb(g.line(x + dx - 44, y0, x + dx + 50, y1, ext=40), y1, y0)

def _m_circ(g, x, y0, y1, up=True):
    a, b = (y1, y0) if up else (y0, y1)
    for d in (-1, 1):
        tb(g.line(x, a, x + 128 * d, b, ext=40), y1, y0)

def _m_caron(g, x, y0, y1): _m_circ(g, x, y0, y1, False)

def _m_tilde(g, x, y0, y1):
    m, a = (y0 + y1) / 2, (y1 - y0) / 2 - HH * 0.8
    (g.S(x - 146, m - a).C((x - 146, m + a * 0.3), (x - 120, m + a), (x - 76, m + a))
      .C((x - 26, m + a), (x + 26, m - a), (x + 76, m - a)).C((x + 120, m - a), (x + 146, m - a * 0.3), (x + 146, m + a)))

def _m_macron(g, x, y0, y1): g.bar(x - 134, x + 134, (y0 + y1) / 2)

def _m_breve(g, x, y0, y1):
    g.S(x - 118, y1).A(x, y0 + HH * 0.8, 'v', 0.6).A(x + 118, y1, 'h', 0.6)

def _m_ring(g, x, y0, y1): g.ring(x - bw(84, 104), y0, x + bw(84, 104), y1 + bw(16, 34), wt=bw(0.85, 0.56), k=0.6)

def _m_dot(g, x, y0, y1):
    m = (y0 + y1) / 2 + 2
    _blob(g, x - 62, m - 62, x + 62, m + 62)

def _m_dieresis(g, x, y0, y1):
    m = (y0 + y1) / 2 + 2
    for dx in (-100, 100):
        _blob(g, x + dx - 54, m - 54, x + dx + 54, m + 54)

def _m_cedilla(g, x, y0, y1):
    g.stem(x, -70, 10)
    g.S(x - 20, -70).L(x + 16, -70).A(x + 72, -128, 'h', 0.6).A(x + 16, -186, 'v', 0.6).L(x - 70, -186)

def _m_ogonek(g, x, y0, y1):
    g.S(x, BF).C((x - 70, -20), (x - 104, -70), (x - 104, -112)).A(x - 40, -176, 'v', 0.6).L(x + 40, -176)

def _m_tick(g, x, y0, y1):           # the caron of d, t, l and L: a stroke beside the ascender
    tb(g.line(x + 16, y1, x - 16, y0, wt=0.9, ext=30), y1, y0)

def _m_commabelow(g, x, y0, y1):
    tb(g.line(x + 24, -76, x - 24, -196, ext=30), -76, -196)

def _m_commaabove(g, x, y0, y1):     # g takes its comma turned, above
    tb(g.line(x - 24, y1, x + 24, y0, ext=30), y1, y0)

def _m_slash(g, x, y0, y1):          # through o and O
    g.line(x - 196, y0, x + 196, y1, ext=0)

def _m_bar(g, x, y0, y1):            # a short bar across a stem
    g.bar(x - 120, x + 120, (y0 + y1) / 2)

def _m_lslash(g, x, y0, y1):
    g.line(x - 130, y0, x + 130, y1, ext=0)

MARKS = {0x300: _m_grave, 0x301: _m_acute, 0x302: _m_circ, 0x303: _m_tilde, 0x304: _m_macron, 0x306: _m_breve,
         0x307: _m_dot, 0x308: _m_dieresis, 0x30A: _m_ring, 0x30B: _m_dblacute, 0x30C: _m_caron,
         0x327: _m_cedilla, 0x328: _m_ogonek}
BELOW = (0x326, 0x327, 0x328)
TOPX = {'h': 200, 'l': 270, '\u0131': 300, '\ue006': 276, '\u0237': 366, 'J': 326, 'L': 190}       # where a mark sits, if not centred
CEDX = {'t': 372, 'l': 388, 'L': 330, 'r': 190}
TICK = {'d': (566, (600, 760)), 't': (424, (620, 790)), 'l': (424, (590, 760)), 'L': (300, (540, 712))}
OGOX = {'a': 470, '\ue001': 500, 'e': 400, 'A': 520, 'E': 440, 'u': 470, '\ue005': 500, 'U': 350}
DOTLESS = {'i': '\u0131', 'j': '\u0237'}

ACCENTED = ('ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝàáâãäåçèéêëìíîïñòóôõöùúûüýÿ'
            'ĀāĂăĄąĆćĈĉĊċČčĎĒēĔĕĖėĘęĚěĜĝĞğĠġĤĥĨĩĪīĬĭĮįİĴĵĹĺŃńŇňŌōŎŏŐőŔŕŘřŚśŜŝŞşŠšŢţŨũŪūŬŭŮůŰűŲųŴŵŶŷŸŹźŻżŽž'
            'ďťľĽȘșȚțĢģĶķĻļŅņŖŗ')
# letters made by striking through a base: (base, mark, x, band)
STRUCK = {'ø': ('o', _m_slash, 300, (-44, 564)), 'Ø': ('O', _m_slash, 300, (-40, 740)),
          'đ': ('d', _m_bar, 440, (600, 600)), 'Đ': ('D', _m_bar, 130, (CM, CM)), 'Ð': ('D', _m_bar, 130, (CM, CM)),
          'ł': ('l', _m_lslash, 270, (300, 470)), 'Ł': ('L', _m_lslash, 150, (270, 440))}
SHIFT = {'ď': -34}     # d moves over to leave its caron room in the cell
ITAL = False       # set by the build while it draws an italic


class Compound:
    """Several glyphs set on top of one another."""
    def __init__(self, parts, shift=0): self.parts, self.shift = parts, shift      # shift moves the first part
    def path(self):
        from pathops import Path, PathOp, op
        from fontTools.pens.transformPen import TransformPen
        total = Path()
        for i, g in enumerate(self.parts):
            p = g.path()
            if self.shift and i == 0:
                q = Path(); p.draw(TransformPen(q.getPen(), (1, 0, 0, 1, self.shift, 0))); p = q
            total = op(total, p, PathOp.UNION, fix_winding=True)
        return total


def _compose(ch):
    """(base, [(mark, x, band)]) for an accented or struck letter."""
    import unicodedata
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
    shown = ITALIC.get(base, base) if ITAL else base
    if below:
        x = OGOX.get(shown, 300) if mark == 0x328 else CEDX.get(shown, 300)
        band = (0, 0)
        if mark == 0x326 or base in 'GKkLlNnRr':        # these take a comma below, whatever Unicode calls it
            return base, [(_m_commabelow, x, band)]
    else:
        x = TOPX.get(shown, 300)
        band = CAPS if base.isupper() else TALL if base in 'bdfhklt' else LOW
    return base, [(MARKS[mark], x, band)]


for _ch in ACCENTED + ''.join(STRUCK):
    GLYPHS[_ch] = None


def build_glyph(ch):
    if GLYPHS[ch] is None:
        base, marks = _compose(ch)
        bg = build_glyph(ITALIC.get(base, base) if ITAL else base)
        mg = Glyph(P, 0.84)
        mg.K = P.K
        for fn, x, band in marks:
            fn(mg, x, *band)
        return Compound([bg, mg], SHIFT.get(ch, 0))
    fn, wt, k, bwt = GLYPHS[ch]
    g = Glyph(P, bw(wt, bwt))
    g.K = k or (P.KC if ch.isupper() or ch.isdigit() or ch in '$&?@' else P.K)
    fn(g)
    return g


# ---------------------------------------------------------------- code ligatures
# Optional (the dlig feature, off unless asked for). Each is drawn across its run of cells and stored hanging
# back over the cells before it, so the font can keep one glyph per character: the earlier characters become
# blank spacers and the last one carries the drawing. Cell k is centred on x = 300 + 610k.

LIGATURES = {}       # glyph char (private use) -> the characters it replaces
NAMES = {}           # glyph char -> glyph name, for glyphs with no character of their own
AXIS = 310

def ligature(seq):
    def deco(fn):
        ch = chr(0xF100 + len(LIGATURES))
        n = len(seq)
        LIGATURES[ch] = seq
        NAMES[ch] = '_'.join(_LIGNAME[c] for c in seq) + '.liga'
        GLYPHS[ch] = (lambda g: fn(g, -(n - 1) * P.ADV), 1.0, None, 1.0)
        return fn
    return deco

_LIGNAME = {'-': 'hyphen', '>': 'greater', '<': 'less', '=': 'equal', '!': 'exclam', ':': 'colon', '|': 'bar'}

def _flip(g, o, n):
    """Mirror a ligature left to right within its run of n cells."""
    g.matrix = (-1, 0, 0, 1, 2 * (o + 300 + P.ADV * (n - 1) / 2), 0)

def _head(g, tip, dx=270, dy=230):
    for d in (1, -1):
        rgt(g.line(tip - dx, AXIS + d * dy, tip, AXIS, wt=1.04, ext=(0, 60)), tip)

@ligature('->')
def _lig_arrow(g, o):
    tip = o + 1098
    g.bar(o + 112, tip - 50, AXIS); _head(g, tip)

@ligature('<-')
def _lig_arrow_left(g, o): _lig_arrow(g, o); _flip(g, o, 2)

@ligature('=>')
def _lig_fat_arrow(g, o):
    tip = o + 1098
    g.bar(o + 84, tip - 146, 412); g.bar(o + 84, tip - 146, 208); _head(g, tip, 386, 274)

@ligature('==')
def _lig_eq(g, o):
    g.bar(o + 84, o + 1126, 412); g.bar(o + 84, o + 1126, 208)

@ligature('!=')
def _lig_neq(g, o):
    _lig_eq(g, o); tb(g.line(o + 470, 40, o + 740, 580, ext=40), 600, 20)

@ligature('===')
def _lig_eq3(g, o):
    for y in (480, AXIS, 140): g.bar(o + 84, o + 1736, y)

@ligature('!==')
def _lig_neq3(g, o):
    _lig_eq3(g, o); tb(g.line(o + 760, 10, o + 1060, 610, ext=40), 640, -20)

@ligature('<=')
def _lig_le(g, o):
    for y in (630, 210): lft(g.line(o + 880, y, o + 330, 420, wt=1.04, ext=(0, 60)), o + 330)
    g.bar(o + 330, o + 880, 60)

@ligature('>=')
def _lig_ge(g, o): _lig_le(g, o); _flip(g, o, 2)

@ligature('::')
def _lig_colons(g, o):
    for x in (104, 506):
        _dot(g, 0, o + x); _dot(g, 388, o + x)

@ligature('|>')
def _lig_pipe(g, o):
    g.stem(o + 330, -140, 800)
    for d in (1, -1): rgt(g.line(o + 520, AXIS + d * 250, o + 1060, AXIS, wt=1.04, ext=(0, 60)), o + 1060)


def ligature_features():
    """Feature code for the ligatures: longest first, so === is taken before ==."""
    out = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'feature dlig {']
    for ch, seq in sorted(LIGATURES.items(), key=lambda kv: -len(kv[1])):
        gs = [_LIGNAME[c] for c in seq]
        n = len(gs)
        out.append('  lookup %s {' % NAMES[ch].replace('.liga', ''))
        out.append("    ignore sub %s %s' %s;" % (gs[0], gs[0], ' '.join(gs[1:])))        # part of a longer run
        out.append("    ignore sub %s' %s %s;" % (gs[0], ' '.join(gs[1:]), gs[-1]))
        out.append("    sub %s %s' by %s;" % (' '.join(['LIG'] * (n - 1)), gs[-1], NAMES[ch]))
        for k in range(n - 2, -1, -1):
            out.append("    sub %s %s' %s by LIG;" % (' '.join(['LIG'] * k), gs[k], ' '.join(gs[k + 1:])))
        out.append('  } %s;' % NAMES[ch].replace('.liga', ''))
    out.append('} dlig;')
    return '\n'.join(out)


# ---------------------------------------------------------------- open alternates
# Candidates still being decided, at private-use code points so the proof page can show them side by side.
# ALT maps each to the character it would replace, so the build treats it the same way.

SLANT = 10                  # italic angle, degrees
ITALIC = {'a': '\ue001', 'd': '\ue002', 'f': '\ue003', 'i': '\ue004', 'u': '\ue005', '\u0131': '\ue006'}    # letters that change form in the italic
ALT = {v: k for k, v in ITALIC.items()}      # alternate glyph -> the character it stands in for
