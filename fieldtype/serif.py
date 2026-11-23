"""Field Serif: the sans's letters with stroke contrast and wedge serifs.

The engine already makes horizontals lighter than verticals, so a serif weight is a sans weight with a much lighter
horizontal: bowls and arches take a vertical stress from that alone. What is drawn here is the rest: slab-like wedge
serifs on the feet and tops of stems, a flag on the top left of lowercase stems, beaks on the arms of E F L T Z,
and diagonals in thick and thin (the stroke falling to the right is the heavy one). Letters not redrawn here are the
sans's. Proportions are set against Charter, Georgia and Iowan: narrower lowercase, wider and heavier capitals."""
import contextlib
import math
from . import mono, sans
from .engine import Raw
from .mono import P, XH, CAP, ASC, DESC, OV, BIG, XL, XR, CL, CR, top, bot, lft, rgt, tb
from .sans import w3

DRAWN = {}
GUJARATI = False
# (wght, (V, H, XS)): stems a sixth of the x-height, thins about six tenths of a stem
REG, BOLD = (88, 52, 0.98), (128, 70, 1.0)
_at = lambda t: tuple(r + (b - r) * t for r, b in zip(REG, BOLD))
WEIGHTS = {'Light': (300, _at(-1 / 3)), 'Regular': (400, REG), 'Medium': (500, _at(1 / 3)), 'Semibold': (600, _at(2 / 3)),
           'Bold': (700, BOLD)}
SB = (80, 66, 54)          # sidebearing of a stem, measured from the stem; the serifs reach into it
CAPWT = 1.07               # capitals are drawn a little heavier than lowercase
LEN, CLEN, DLEN = 56, 64, 40      # how far a serif runs past its stem: lowercase, capitals, on a diagonal
RISE = 20                  # a serif is this much thicker where it meets the stem than at its tip


def glyph(chars, wt=1.0, k=None, bwt=None):
    def deco(fn):
        for ch in chars:
            DRAWN[ch] = (fn, wt, k, wt if bwt is None else bwt)
        return fn
    return deco


# ---------------------------------------------------------------- parts

def tip(): return 0.62 * mono.P.H                      # thickness of a serif at its tip
def thin(): return 1.22 * mono.P.H / mono.P.V          # weight of a thin diagonal, as a share of a thick one
def hv(g, wt=1.0): return mono.P.V * g.wt * wt / 2

def _raw(g, pts):
    g.shapes.append(Raw([[pts[0]] + [('L', q) for q in pts[1:]]]))

def slab(g, xa, xb, y, sides='lr', d=1, l=None):
    """A wedge serif across the end of a stroke whose edges at y are xa and xb. d=1 stands on y (a foot), d=-1
    hangs from it (a top)."""
    l = LEN if l is None else l
    t0, t1 = tip(), tip() + RISE
    L, R = (l if 'l' in sides else 0), (l if 'r' in sides else 0)
    pts = [(xa - L, y), (xb + R, y)]
    pts += [(xb + R, y + d * t0), (xb, y + d * t1)] if R else [(xb, y + d * t1)]
    pts += [(xa, y + d * t1), (xa - L, y + d * t0)] if L else [(xa, y + d * t1)]
    _raw(g, pts)

def feet(g, x, y=0, sides='lr', d=1, l=None, wt=1.0):
    h = hv(g, wt)
    slab(g, x - h, x + h, y, sides, d, l)

def flag(g, x, y, side=-1, l=None, wt=1.0):
    """The serif at the top of a lowercase stem: a wedge to the left whose upper edge falls away from the stem."""
    l = LEN * 0.9 if l is None else l
    e = x + side * hv(g, wt)
    a = 16
    _raw(g, [(e, y), (e + side * l, y - a), (e + side * l, y - a - tip()), (e, y - a - tip() - RISE - 8)])

def beak(g, x, yc, d, side=1, h=64):
    """The end of an arm: a wedge standing on the bar (d=1) or hanging from it (d=-1), flat on the outside."""
    hh = mono.P.H * g.wt * g.hs / 2
    _raw(g, [(x, yc - d * hh), (x, yc + d * (hh + h)), (x - side * 16, yc + d * (hh + h)), (x - side * 62, yc + d * hh)])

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
    sans._r(g); flag(g, 220, XH)
    if not mono.ITAL: feet(g, 220)

@glyph('ı')
def _dotless_i(g):
    flag(g, 300, XH); leg(g, 300, XH)

@glyph('i')
def _i(g): _dotless_i(g); sans._idot(g)

@glyph('ȷ')
def _dotless_j(g): sans._dotless_j(g); flag(g, 300, XH)

@glyph('j')
def _j(g): _dotless_j(g); sans._idot(g)

@glyph('l')
def _l(g):
    flag(g, 300, ASC); leg(g, 300, ASC)

@glyph('k')
def _k(g):
    first(g, XL, ASC)
    a, ha = diag(g, 165, 232, 474, XH, wt=thin(), ext=50); lft(top(a, XH), XL)
    b, hb = diag(g, 262, 352, 494, 0, ext=(0, 50)); bot(b, 0)
    dslab(g, 474, XH, ha, -1, l=30)
    if not mono.ITAL: dslab(g, 494, 0, hb, l=30)

@glyph('b')
def _b(g): mono._b(g); flag(g, XL, ASC)

@glyph('d')
def _d(g): mono._d(g); flag(g, XR, ASC); feet(g, XR, 0, 'r', l=40)

@glyph('')
def _d_italic(g): sans._d_italic(g); flag(g, XR, ASC)

@glyph('p')
def _p(g): mono._p(g); flag(g, XL, XH); feet(g, XL, DESC)

@glyph('q')
def _q(g): mono._q(g); feet(g, XR, DESC)

@glyph('a')
def _a(g): sans._a(g); feet(g, XR, 0, 'r', l=36)

@glyph('g')
def _g(g): sans._g(g); flag(g, XR, XH, side=1, l=44)

@glyph('f')
def _f(g): sans._f(g); feet(g, 300)

@glyph('e')
def _e(g):
    y = 262
    g.ring(mono.LB, -OV, mono.RB, XH + OV).cut(300, 104, BIG, y - mono.P.H / 2)
    g.bar(120, 480, y)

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
def _W(g): _vv(g, w3(-78, -86, -120), w3(116, 114, 100), CAP, w3(0.97, 0.92, 0.82), 50)

def _ex(g, xl, xr, h, l):
    a, ha = diag(g, xl, h, xr, 0); tb(a, h)
    b, hb = diag(g, xr, h, xl, 0, wt=thin()); tb(b, h)
    dslab(g, xl, h, ha, -1, l=l); dslab(g, xr, 0, ha, l=l); dslab(g, xr, h, hb, -1, l=l); dslab(g, xl, 0, hb, l=l)

@glyph('x')
def _x(g): _ex(g, 104, 496, XH, 34)

@glyph('X')
def _X(g): _ex(g, 88, 512, CAP, 44)

@glyph('y')
def _y(g):
    a, ha = diag(g, 104, XH, 300, 0); tb(a, XH)
    b, hb = diag(g, 496, XH, 216, DESC, wt=thin()); tb(b, XH, DESC)
    dslab(g, 104, XH, ha, -1); dslab(g, 496, XH, hb, -1)
    dslab(g, 216, DESC, hb, 1, 'l', l=56)

@glyph('z')
def _z(g): mono._z(g); beak(g, 92, mono.TF, -1, side=-1, h=44); beak(g, 508, mono.BF, 1, h=44)


# ---------------------------------------------------------------- capitals

def cstem(g, x, top_='lr', bot_='lr', wt=1.0, y1=CAP):
    g.stem(x, 0, y1, wt=wt)
    if top_: feet(g, x, y1, top_, -1, CLEN, wt)
    if bot_: feet(g, x, 0, bot_, 1, CLEN, wt)

@glyph('A')
def _A(g):
    a, ha = diag(g, 300, CAP, 80, 0, wt=thin()); tb(a, CAP)
    b, hb = diag(g, 300, CAP, 520, 0); tb(b, CAP)
    g.bar(150, 450, 205)
    dslab(g, 80, 0, ha, l=52); dslab(g, 520, 0, hb, l=52)

@glyph('B')
def _B(g): mono._B(g); feet(g, CL, CAP, 'l', -1, CLEN); feet(g, CL, 0, 'l', 1, CLEN)

@glyph('D')
def _D(g): mono._D(g); feet(g, CL, CAP, 'l', -1, CLEN); feet(g, CL, 0, 'l', 1, CLEN)

@glyph('E')
def _E(g):
    cstem(g, 148, 'l', 'l'); g.bar(148, 516, mono.CTF); g.bar(148, 440, mono.CM + 8); g.bar(148, 516, mono.BF)
    beak(g, 516, mono.CTF, -1); beak(g, 516, mono.BF, 1, h=78)

@glyph('F')
def _F(g):
    cstem(g, 156, 'l', 'lr'); g.bar(156, 520, mono.CTF); g.bar(156, 444, mono.CM - 4)
    beak(g, 520, mono.CTF, -1)

@glyph('H')
def _H(g): cstem(g, CL); cstem(g, CR); g.bar(CL, CR, mono.CM)

@glyph('I')
def _I(g): cstem(g, 300)

@glyph('J')
def _J(g): sans._J(g); feet(g, 414, CAP, 'lr', -1, CLEN)

@glyph('K')
def _K(g):
    cstem(g, CL)
    a, ha = diag(g, 150, 300, 500, CAP, wt=thin(), ext=50); lft(top(a, CAP), CL)
    b, hb = diag(g, 266, 428, 516, 0, ext=(0, 50)); bot(b, 0)
    dslab(g, 500, CAP, ha, -1); dslab(g, 516, 0, hb)

@glyph('L')
def _L(g):
    cstem(g, 162, 'lr', 'l'); g.bar(162, 520, mono.BF); beak(g, 520, mono.BF, 1, h=78)

@glyph('M', bwt=0.95)
def _M(g):
    a, b, t = 36, 564, 0.74
    cstem(g, a, 'l', 'lr', wt=t); cstem(g, b, 'r', 'lr')
    for x, w in ((a, 1), (b, thin())):
        lft(rgt(bot(top(g.line(x, CAP, 300, 190, wt=w), CAP), 190), b + hv(g) - 6), a - hv(g, t) + 4)

@glyph('N')
def _N(g):
    t = 0.74
    cstem(g, CL, 'l', 'lr', wt=t); cstem(g, CR, 'lr', '', wt=t)
    lft(rgt(tb(g.line(CL, CAP, CR, 0), CAP), CR + hv(g, t)), CL - hv(g, t))

@glyph('P')
def _P(g): mono._P(g); feet(g, 136, CAP, 'l', -1, CLEN); feet(g, 136, 0, 'lr', 1, CLEN)

@glyph('R')
def _R(g):
    g.stem(CL, 0, CAP); feet(g, CL, CAP, 'l', -1, CLEN); feet(g, CL, 0, 'lr', 1, CLEN)
    g.S(CL, mono.CTF).L(296, mono.CTF).A(480, 496, 'h').A(296, 330, 'v').L(CL, 330)
    s, hw = diag(g, 296, 322, 508, 0, ext=(0, 50)); bot(s, 0)
    dslab(g, 508, 0, hw, 1, 'r', l=44)

@glyph('T')
def _T(g):
    cstem(g, 300, '', 'lr'); g.bar(64, 536, mono.CTF)
    beak(g, 536, mono.CTF, -1, h=72); beak(g, 64, mono.CTF, -1, side=-1, h=72)

@glyph('U')
def _U(g): mono._U(g); feet(g, CL, CAP, 'lr', -1, CLEN); feet(g, CR, CAP, 'lr', -1, CLEN)

@glyph('V')
def _V(g):
    a, ha = diag(g, 82, CAP, 300, 0); tb(a, CAP)
    b, hb = diag(g, 518, CAP, 300, 0, wt=thin()); tb(b, CAP)
    dslab(g, 82, CAP, ha, -1, l=50); dslab(g, 518, CAP, hb, -1, l=50)

@glyph('Y')
def _Y(g):
    g.stem(300, 0, 340); feet(g, 300, 0, 'lr', 1, CLEN)
    for x, w in ((84, 1), (516, thin())):
        s, hw = diag(g, x, CAP, 300, 300, wt=w, ext=(60, 0)); bot(top(s, CAP), 285)
        dslab(g, x, CAP, hw, -1, l=46)

@glyph('Z')
def _Z(g): mono._Z(g); beak(g, 84, mono.CTF, -1, side=-1); beak(g, 516, mono.BF, 1, h=78)

@glyph('1')
def _one(g): sans._one(g); feet(g, 330, 0, 'lr', 1, 70)


# ---------------------------------------------------------------- widths

WIDE = {**sans.WIDE, **{c: sans.WIDE.get(c, 1.0) * 1.1 for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'},
        's': 0.9, 'a': 0.95, 'e': 0.95, 'c': 0.95, 'r': 0.96}


@contextlib.contextmanager
def active():
    """The sans's tables with the serif's drawings, widths and spacing on top."""
    with sans.active():
        mono.GLYPHS.update(DRAWN)
        for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            fn, wt, k, bwt = mono.GLYPHS[ch]
            mono.GLYPHS[ch] = (fn, wt * CAPWT, k, bwt * CAPWT)
        saved = sans.WIDE, sans.SB
        sans.WIDE, sans.SB = WIDE, SB
        try:
            yield
        finally:
            sans.WIDE, sans.SB = saved
