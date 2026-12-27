"""Field Mono's symbols, Greek and terminal graphics. Imported by fieldmono.py, whose tables it adds to."""
import math
from . import fieldmono as F
from .clean import Raw
from .fieldmono import P, glyph, parts, small, drawn, hv, hh, dot, comma, slope, bw, tail, bowl, arch
from .fieldmono import XH, CAP, ASC, DESC, OV, M, CM, XL, XR, CL, CR, LB, RB, AXIS

PM = 288                    # the height plus, minus and equals share in symbols built from two of them


# ---------------------------------------------------------------- quotation marks, dashes, dots

def _high(g, cx, s=1):
    """A raised comma, or the same turned over."""
    r = 58 * F.DS
    y = ASC + 20 - r if s > 0 else ASC + 20 - 186
    g.blob(cx - r, y - r, cx + r, y + r)
    w = bw(54, 76)
    g.poly((cx + s * r, y), (cx + s * (r - 66), y - s * 186), (cx + s * (r - 66 - w), y - s * 186), (cx + s * (r - 16 - w), y - s * 32), (cx, y))

@glyph('\u2019')
def _rquote(g): _high(g, 300)
@glyph('\u2018')
def _lquote(g): _high(g, 300, -1)
@glyph('\u201d')
def _rdquote(g): _high(g, 206); _high(g, 402)
@glyph('\u201c')
def _ldquote(g): _high(g, 198, -1); _high(g, 394, -1)
@glyph('\u201a')
def _lowquote(g): comma(g, 300, F.DOT)
@glyph('\u201e')
def _lowdquote(g): comma(g, 196, F.DOT); comma(g, 412, F.DOT)

def _chev(g, tip, dx, dy, y=M, wt=1.0):
    for d in (1, -1): g.S(tip + dx, y + d * dy, wt=wt).L(tip, y).trim1(x=tip)

@glyph('\u2039')
def _lsaquo(g): _chev(g, 190, 200, 184)
@glyph('\u203a')
def _rsaquo(g): _lsaquo(g); g.mirror()
@glyph('\u00ab', bwt=0.86)
def _laquo(g): _chev(g, 72, 180, 184); _chev(g, 306, 180, 184)
@glyph('\u00bb', bwt=0.86)
def _raquo(g): _laquo(g); g.mirror()

@glyph('\u2010\u2011\u00ad')
def _hyphens(g): g.bar(112, 488, AXIS)
@glyph('\u2013')
def _endash(g): g.bar(48, 552, AXIS)
@glyph('\u2014\u2015')
def _emdash(g): g.bar(-5, 605, AXIS)
@glyph('\u2026')
def _ellipsis(g):
    for x in (100, 300, 500): dot(g, x, F.DOT, 60)
@glyph('\u00b7\u2219')
def _middot(g): dot(g, 300, AXIS)
@glyph('\u2022')
def _bullet(g): dot(g, 300, AXIS, bw(120, 112))
@glyph('\u00a6')
def _brokenbar(g): g.stem(300, -140, 250); g.stem(300, 410, 800)
@glyph('\u00a0\u202f\u2009')
def _nbsp(g): pass

# the accents on their own
for _ch, _m in {'\u00b4': F._m_acute, '\u02c6': F._m_circ, '\u02c7': F._m_caron, '\u02dc': F._m_tilde, '\u00af': F._m_macron,
                '\u02d8': F._m_breve, '\u02d9': F._m_dot, '\u00a8': F._m_dieresis, '\u02da': F._m_ring, '\u02dd': F._m_dblacute,
                '\u00b8': F._m_cedilla, '\u02db': F._m_ogonek}.items():
    glyph(_ch, wt=0.84)(lambda g, m=_m: m(g, 300, *F.LOW))


# ---------------------------------------------------------------- mathematics

@glyph('\u2212')
def _minus(g): g.bar(78, 522, AXIS)
@glyph('\u00d7')
def _times(g):
    for d in (1, -1): g.S(300 - 172, AXIS - 172 * d).L(300 + 172, AXIS + 172 * d)
@glyph('\u00f7')
def _divide(g):
    g.bar(78, 522, AXIS)
    for d in (1, -1): dot(g, 300, AXIS + d * 190, 62)
@glyph('\u00b1')
def _plusminus(g): g.bar(78, 522, 370); g.stem(300, 168, 572); g.bar(78, 522, 38)
@glyph('\u2260')
def _notequal(g): F._equal(g); g.diag(176, 40, 424, 580, bw(0.94, 0.82))
@glyph('\u2261')
def _identical(g):
    for y in (AXIS + 168, AXIS, AXIS - 168): g.bar(84, 516, y, bw(1, 0.92))

def _wave(g, y, a=60, wt=1.0):
    g.S(88, y - a, wt=wt).L(88, y - a + 26).A(180, y + a, 'v').C((262, y + a), (338, y - a), (420, y - a)).A(512, y + a - 26, 'h').L(512, y + a)

@glyph('\u2248')
def _approx(g): _wave(g, AXIS + 112, 48, bw(0.96, 0.84)); _wave(g, AXIS - 112, 48, bw(0.96, 0.84))
@glyph('\u2264')
def _lessequal(g): _chev(g, 112, 386, bw(222, 210), bw(372, 394)); g.bar(100, 500, 38)
@glyph('\u2265')
def _greaterequal(g): _lessequal(g); g.mirror()
@glyph('\u00ac')
def _not(g): g.bar(78, 508, AXIS + 60); g.stem(508 - hv(g), 150, AXIS + 60 + hh(g))
@glyph('\u221e', wt=0.92, bwt=0.84)
def _infinity(g):
    l, r = 24 + hv(g), 576 - hv(g)
    t, b = AXIS + 150, AXIS - 150
    (g.S(l, AXIS).A(150, t, 'v').C((248, t), (352, b), (450, b)).A(r, AXIS, 'h').A(450, t, 'v')
      .C((352, t), (248, b), (150, b)).A(l, AXIS, 'h').close())
@glyph('\u221a')
def _radical(g):
    w, n = g.across(-140, -760, 0.94), g.across(100, -330, 0.94)
    x, h = 254 - n / 2, 2 * hh(g)
    a, b = 144 - n / 2, 254 + w / 2             # outer edges at the notch's top and at the foot
    inner = F._cross((a + n, 330), (110, -330), (b - w, 0), (140, 760))
    top = 780
    k = 140 / 760
    g.poly((40, 330), (a + n, 330), inner, (b - w + k * top, top), (590, top), (590, top - h), (b + k * (top - h), top - h), (b, 0), (x, 0), (a + (330 - 330 + h) * 110 / 330, 330 - h), (40, 330 - h))
@glyph('\u222b')
def _integral(g):
    f = F.FOLD + 24
    g.S(470, 800 - F.HH).L(300 + f, 800 - F.HH).A(300, 800 - F.HH - f, 'h').L(300, -140 + F.HH + f).A(300 - f, -140 + F.HH, 'v').L(130, -140 + F.HH)
@glyph('\u2202')
def _partial(g):
    g.ring(82, -OV, 518, 440)
    x = 518 - hv(g)
    g.S(x, 215).L(x, 450).A(300, F.CT, 'v').A(150, bw(590, 556), 'h', 0.6)
@glyph('\u2211')
def _summation(g): _sigma(g, -100, 760)
@glyph('\u220f')
def _product(g): g.bar(56, 544, 760 - F.HH); g.stem(136, -100, 760); g.stem(464, -100, 760)
@glyph('\u25ca')
def _lozenge(g):
    x0, x1, y0, y1 = 96, 504, -20, 720
    ux, uy = F.P.V * 1.18, F.P.V * 1.18 * (y1 - y0) / (x1 - x0)
    out = [(300, y0), (x1, CM), (300, y1), (x0, CM)]
    inn = [(300, y0 + uy), (x0 + ux, CM), (300, y1 - uy), (x1 - ux, CM)]
    g.shapes.append(Raw(g, [[out[0]] + [('L', p) for p in out[1:]], [inn[0]] + [('L', p) for p in inn[1:]]]))
@glyph('\u2205')
def _emptyset(g): g.ring(70, 80, 530, 540); g.S(96, 78, wt=0.86).L(504, 542)
@glyph('\u2208')
def _element(g):
    t, b = 540 - F.HH, 80 + F.HH
    g.S(500, t).L(330, t).A(104, AXIS, 'h').A(330, b, 'v').L(500, b); g.bar(104, 480, AXIS)
@glyph('\u2200')
def _forall(g): g.vee(80, 520, CAP, 300, 0); g.bar(170, 430, CAP - 214)
@glyph('\u2203')
def _exists(g): F._E(g); g.mirror()
@glyph('\u2227')
def _and(g): g.vee(100, 500, 60, 300, 560)
@glyph('\u2228')
def _or(g): g.vee(100, 500, 560, 300, 60)
@glyph('\u222a')
def _union(g): g.S(110, 560).L(110, 250).A(300, 60 + F.HH, 'v').A(490, 250, 'h').L(490, 560)
@glyph('\u2229')
def _intersection(g): g.S(110, 60).L(110, 370).A(300, 560 - F.HH, 'v').A(490, 370, 'h').L(490, 60)
@glyph('\u00b0')
def _degree(g): g.ring(176, 480, 424, CAP + 28, wt=bw(0.84, 0.72))


# ---------------------------------------------------------------- small figures

_SUP = {'\u2070': '0', '\u00b9': '1', '\u00b2': '2', '\u00b3': '3', **{chr(0x2070 + i): str(i) for i in range(4, 10)}}
_SUB = {chr(0x2080 + i): str(i) for i in range(10)}
F.PLAIN.update(_SUP, _SUB, '\u00aa\u00ba')

@parts(''.join(_SUP))
def _superior(ch, sl): return small(_SUP[ch], sl, 0.58, 300, 312, bw(0.76, 0.68))
@parts(''.join(_SUB))
def _inferior(ch, sl): return small(_SUB[ch], sl, 0.58, 300, -120, bw(0.76, 0.68))
@parts('\u00aa\u00ba')
def _ordinal(ch, sl):
    return small('a' if ch == '\u00aa' else 'o', sl, 0.66, 300, 370, bw(0.8, 0.7)) + drawn(lambda g: g.bar(170, 430, 270, bw(0.8, 0.7)), sl)

_FRAC = {'\u00bd': '12', '\u00bc': '14', '\u00be': '34', '\u2153': '13', '\u2154': '23', '\u215b': '18', '\u215c': '38', '\u215d': '58', '\u215e': '78'}
F.PLAIN.update(_FRAC)

@parts(''.join(_FRAC))
def _fraction(ch, sl):
    a, b = _FRAC[ch]
    r = bw(0.66, 0.56)
    return (small(a, sl, 0.48, 138, 374, r) + small(b, sl, 0.48, 462, -10, r)
            + drawn(lambda g: g.diag(92, -10, 508, 710, r), sl))


# ---------------------------------------------------------------- currency and text marks

@glyph('\u20ac')
def _euro(g):
    l, r, b, t = g.box(112, -OV, 556, CAP + OV)
    cx = (l + r) / 2 + 14
    g.S(r, 520).A(cx, t, 'v').A(l, CM, 'h').A(cx, b, 'v').A(r, 180, 'h').trim0(y=550).trim1(y=150)
    w = bw(0.92, 0.72)
    for y in (CM + 68, CM - 68): g.bar(30, 420, y, w)
@glyph('\u00a3')
def _sterling(g):
    g.S(496, 530).A(350, F.CT, 'v').A(210, 540, 'h').L(210, 200).C((210, 120), (180, 80), (110, F.BF))
    g.bar(84, 520, F.BF); g.bar(84, 430, 344)
@glyph('\u00a5')
def _yen(g):
    g.stem(300, 0, 340); _arms_y(g)
    w = bw(0.92, 0.74)
    g.bar(104, 496, 293 - F.HH * w, w); g.bar(104, 496, 118, w)

def _arms_y(g):
    for x in (84, 516): g.S(x, CAP).L(300, 320).trim0(y=CAP).trim1(x=300)

@glyph('\u00a2')
def _cent(g): F._c(g); g.stem(306, -104, 624, wt=0.8)
@glyph('\u0192')
def _florin(g): F._f_italic(g)
@glyph('\u00a4')
def _currency(g):
    g.ring(120, 130, 480, 490)
    for a in (1, -1):
        for b in (1, -1): g.S(300 + a * 118, AXIS + b * 118).L(300 + a * 214, AXIS + b * 214)

@glyph('\u00a7', wt=0.92, bwt=0.8)
def _section(g):
    top, bot, a, b = 730 - hh(g), -110 + hh(g), 484, 136         # a ring, with a hook leaving it at each end
    g.ring(108, b, 492, a)
    g.S(456, 610).A(300, top, 'v').A(146, (top + a - hh(g)) / 2, 'h').A(300, a - hh(g), 'v')
    g.S(144, 10).A(300, bot, 'v').A(454, (bot + b + hh(g)) / 2, 'h').A(300, b + hh(g), 'v')
@glyph('\u00b6')
def _pilcrow(g):
    g.stem(474, -100, CAP, 0.86); g.stem(322, -100, CAP, 0.86)
    b = 322 + hv(g, 0.86)
    g.shapes.append(Raw(g, [[(b, CAP), ('L', (250, CAP)), ('C', (120, CAP), (56, 640), (56, 510)), ('C', (56, 380), (120, 320), (250, 320)), ('L', (b, 320))]]))
    g.bar(300, 474 + hv(g, 0.86), CAP - hh(g, 0.86), 0.86)
@glyph('\u2020')
def _dagger(g): g.stem(300, -100, CAP); g.bar(100, 500, 490)
@glyph('\u2021')
def _daggerdbl(g): g.stem(300, -100, CAP); g.bar(100, 500, 490); g.bar(100, 500, 110)
@glyph('\u2030', wt=0.94, bwt=0.86)
def _permille(g):
    r = bw(0.66, 0.56)
    g.ring(20, 400, 220, CAP + OV, wt=r)
    for x in (204, 408): g.ring(x - 16, -OV, x + 178, 290, wt=r)
    g.diag(60, 0, 420, CAP, r)

def _roundel(g): g.ring(12, 62, 588, 638, wt=bw(0.62, 0.52), k=0.66)
@parts('\u00a9\u00ae')
def _copyright(ch, sl):
    return drawn(_roundel, sl) + small('C' if ch == '\u00a9' else 'R', sl, 0.47, 300 + (0 if ch == '\u00a9' else 6), 350 - 0.47 * CM, bw(0.66, 0.56))
@parts('\u2122')
def _trademark(ch, sl): return small('T', sl, 0.52, 148, 336, bw(0.66, 0.5)) + small('M', sl, 0.52, 446, 336, bw(0.66, 0.5))


# ---------------------------------------------------------------- arrows and shapes

def _arrow(g, both=False, y=AXIS):
    g.bar(300 if both else 44, 540, y); F.head(g, 566, 206, 206, y)
    if both:
        g.bar(60, 300, y)
        for d in (1, -1): g.S(34 + 206, y + d * 206, wt=1.04).L(34, y).trim1(x=34)

@glyph('\u2192')
def _right(g): _arrow(g)
@glyph('\u2190')
def _left(g): _arrow(g); g.mirror()
@glyph('\u2194')
def _leftright(g): _arrow(g, True)

def _uparrow(g, top, bottom, two=False):
    g.stem(300, bottom + (40 if two else 0), top - 40)
    for y, d in ((top, 1), (bottom, -1))[:2 if two else 1]:
        for s in (1, -1): g.S(300 + s * 206, y - d * 206, wt=1.04).L(300, y).trim1(y=y)

@glyph('\u2191')
def _up(g): _uparrow(g, 640, 0)
@glyph('\u2193')
def _down(g): _uparrow(g, 640, 0); g.rot180(300, 320)
@glyph('\u2195')
def _updown(g): _uparrow(g, 680, -40, True)
@glyph('\u21d2')
def _rightdouble(g):
    for y in (AXIS + 82, AXIS - 82): g.S(34, y).L(500, y).trim1(line=((570, AXIS), (570 - 244, AXIS + (244 if y > AXIS else -244))))
    F.head(g, 570, 244, 244)
@glyph('\u21d0')
def _leftdouble(g): _rightdouble(g); g.mirror()
@glyph('\u21b5')
def _return(g):
    g.stem(520 - hv(g), 200, 560); g.bar(60, 520, 200)
    for d in (1, -1): g.S(34 + 176, 200 + d * 176, wt=1.04).L(34, 200).trim1(x=34)
@glyph('\u2713')
def _check(g):
    a, b = g.across(150, -240), g.across(-250, -500)
    x, y = 236, 40
    inner = F._cross((x - a / 2 - 150 + a, y + 240), (150, -240), (x + b / 2 - b, y), (250, 500))
    g.poly((x - a / 2, y), (x + b / 2, y), (x + b / 2 + 270, y + 540), (x - b / 2 + 270, y + 540), inner, (x + a / 2 - 150, y + 240), (x - a / 2 - 150, y + 240))
@glyph('\u2717')
def _ballot(g): g.diag(116, 110, 484, 510); g.diag(116, 510, 484, 110)

def _shape(ch):
    def deco(fn):
        for c in ch: F.UPRIGHT.add(c)
        return glyph(ch)(fn)
    return deco

@_shape('\u25cf')
def _disc(g): g.blob(80, 90, 520, 530, 0.6)
@_shape('\u25cb')
def _circle(g): g.ring(80, 90, 520, 530, wt=0.86, k=0.58)
@_shape('\u25a0')
def _square(g): g.rect(80, 90, 520, 530)
@_shape('\u25a1')
def _sqopen(g):
    h = P.V * 0.86
    g.rect(80, 90, 80 + h, 530); g.rect(520 - h, 90, 520, 530); g.rect(80, 90, 520, 90 + h); g.rect(80, 530 - h, 520, 530)
@_shape('\u25aa')
def _smallsq(g): g.rect(170, 180, 430, 440)
@_shape('\u25c6')
def _diamond(g): g.poly((300, 40), (570, 310), (300, 580), (30, 310))
@_shape('\u25b6')
def _tri_r(g): g.poly((70, 60), (550, 310), (70, 560))
@_shape('\u25c0')
def _tri_l(g): g.poly((530, 60), (530, 560), (50, 310))
@_shape('\u25b2')
def _tri_u(g): g.poly((40, 80), (560, 80), (300, 550))
@_shape('\u25bc')
def _tri_d(g): g.poly((40, 540), (300, 70), (560, 540))
@_shape('\u25b8')
def _tri_sr(g): g.poly((160, 130), (470, 310), (160, 490))
@_shape('\u25c2')
def _tri_sl(g): g.poly((440, 130), (440, 490), (130, 310))
@_shape('\u25b4')
def _tri_su(g): g.poly((110, 160), (490, 160), (300, 480))
@_shape('\u25be')
def _tri_sd(g): g.poly((110, 460), (300, 140), (490, 460))


# ---------------------------------------------------------------- more letters

@glyph('\u014b')
def _eng(g): _eta(g, True)
@glyph('\u014a')
def _Eng(g):
    g.stem(CL, 0, CAP)
    xm = 320
    (g.S(CL, 500, w=0.6).C((CL, 610), (200, F.CT), (xm, F.CT), w=1).A(CR, 500, 'h')
      .L(CR, -100 + F.FOLD).A(CR - F.FOLD, -100, 'v').L(300, -100))
@glyph('\u1e9e')
def _Germandbls(g):
    x = CL
    g.S(x, 0).L(x, 520).A(290, F.CT, 'v').L(300, F.CT).C((400, F.CT), (440, 660), (440, 590)).C((440, 530), (400, 500), (240, 407)).trim1(x=285)
    g.S(285, 412).L(320, 412).A(490, 212, 'h').A(320, F.BF, 'v').L(250, F.BF)
@glyph('\u0138')
def _kra(g): g.stem(XL, 0, XH); F._kay(g, XL, (165, 232, 474), (262, 352, 494), XH)
@glyph('\u0140')
def _ldot(g): F._l(g); dot(g, 460, 400, 58)
@glyph('\u013f')
def _Ldot(g): F._L(g); dot(g, 400, 390, 62)
@glyph('\u017f')
def _longs(g): g.S(500, ASC - F.HH).L(278 + F.FOLD, ASC - F.HH).A(278, ASC - F.HH - F.FOLD, 'h').L(278, 0); g.bar(130, 278, F.TF)


# ---------------------------------------------------------------- Greek

for _g, _l in zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧοκν', 'ABEZHIKMNOPTYXoĸv'):
    F.GLYPHS[_g] = F.GLYPHS[_l]

@glyph('Γ')
def _Gamma(g): g.stem(156, 0, CAP); g.bar(156, 520, F.CTF)
@glyph('Δ\u2206')
def _Delta(g):
    a, b = g.across(230, CAP), g.across(-230, CAP)
    h = 2 * hh(g)
    x0, x1 = 300 - 236 - a / 2, 300 + 236 + b / 2
    ka, kb = (300 - a / 2 - x0) / CAP, (x1 - 300 - b / 2) / CAP
    top = F._cross((x0 + a, 0), (ka, 1), (x1 - b, 0), (-kb, 1))
    out = [(x0, 0), (x1, 0), (300 + b / 2, CAP), (300 - a / 2, CAP)]
    inn = [(x0 + a + ka * h, h), top, (x1 - b - kb * h, h)]
    g.shapes.append(Raw(g, [[out[0]] + [('L', p) for p in out[1:]], [inn[0]] + [('L', p) for p in inn[1:]]]))
@glyph('Θ')
def _Theta(g): g.ring(62, -OV, 538, CAP + OV); g.bar(206, 394, CM, bw(1, 0.86))
@glyph('Λ')
def _Lambda(g): g.vee(80, 520, 0, 300, CAP)
@glyph('Ξ')
def _Xi(g): g.bar(88, 512, F.CTF); g.bar(130, 470, CM); g.bar(88, 512, F.BF)
@glyph('Π')
def _Pi(g): g.stem(CL, 0, CAP); g.stem(CR, 0, CAP); g.bar(CL, CR, F.CTF)

def _sigma(g, y0, y1):
    """The two diagonals and the bars of a sigma, as one shape."""
    h, x0, x1, m, xm = 2 * hh(g), 84, 516, (y0 + y1) / 2, 336
    a, b = g.across(xm - x0, m - y1), g.across(xm - x0, m - y0)
    ka, kb = (xm - x0 - a / 2) / (y1 - m), (xm - x0 - b / 2) / (m - y0)
    tip = F._cross((x0 + a, y1), (ka, -1), (x0 + b, y0), (kb, 1))
    inn = F._cross((x0, y1 - h * 0.3), (ka, -1), (x0, y0 + h * 0.3), (kb, 1))
    g.poly((x0, y1), (x1, y1), (x1, y1 - h), (x0 + a + ka * h, y1 - h), tip, (x0 + b + kb * h, y0 + h), (x1, y0 + h), (x1, y0), (x0, y0),
           (x0, y0 + h * 0.3), inn, (x0, y1 - h * 0.3))
@glyph('Σ')
def _Sigma(g): _sigma(g, 0, CAP)
@glyph('Φ', bwt=0.92)
def _Phi(g): g.ring(44, 110, 556, 590); g.stem(300, 0, CAP)
@glyph('Ψ', bwt=0.92)
def _Psi(g): g.S(84, CAP).L(84, 420).A(300, 200, 'v').A(516, 420, 'h').L(516, CAP); g.stem(300, 0, CAP)
@glyph('Ω\u2126')
def _Omega(g):
    l, r, b, t = g.box(66, 0, 534, CAP + OV)
    for s in (lambda x: x, lambda x: 600 - x):
        g.S(300, t).A(s(l), 390, 'h').C((s(l), 230), (s(214), 190), (s(214), 40)).L(s(214), 0)
        g.bar(*sorted((s(52), s(214))), F.BF)

@glyph('α')
def _alpha(g):
    l = LB - 6 + hv(g)
    (g.S(506, XH + 40).C((452, 230), (400, F.B), (262, F.B)).A(l, M, 'h').A(262, F.T, 'v').C((400, F.T), (452, 290), (506, -40))
      .trim0(y=XH).trim1(y=0))
@glyph('β')
def _beta(g):
    at = ASC + OV - F.HH
    g.S(XL, DESC).L(XL, 560).A(290, at, 'v').A(436, (at + 424) / 2, 'h').A(310, 424, 'v').L(250, 424)
    g.S(250, 424).L(310, 424).A(480, 212, 'h').A(300, F.B, 'v').A(XL, 160, 'h')
@glyph('γ')
def _gamma(g):
    g.stem(300, DESC, 90)
    for x in (100, 500): g.S(x, XH).L(300, 40).trim0(y=XH).trim1(x=300)
@glyph('δ')
def _delta(g):
    l, x, b, t = g.box(LB, -OV, RB, 486)
    cx, cy = (l + x) / 2, (b + t) / 2
    g.S(cx, t).A(x, cy, 'h', 0.56).A(cx, b, 'v').A(l, cy, 'h').A(cx, t, 'v').close()    # rounder where the stroke covers it
    g.S(456, ASC - F.HH).L(270, ASC - F.HH).A(180, ASC - F.HH - 84, 'h').C((180, 506), (x, 536), (x, cy))
@glyph('ε')
def _epsilon(g):
    g.S(462, bw(402, 384)).A(300, F.T, 'v').A(142, 390, 'h').A(280, 270, 'v').L(390, 270)
    g.S(390, 270).L(280, 270).A(124, 138, 'h').A(300, F.B, 'v').A(476, bw(118, 138), 'h')
@glyph('ζ')
def _zeta(g):
    g.bar(124, 480, ASC - F.HH)
    g.S(480 - g.across(120, 90) / 2 + 20, ASC - F.HH + 15).C((300, 600), (122, 420), (122, 230)).A(290, F.BF, 'v').L(360, F.BF).A(456, F.BF - 88, 'h').L(456, -160).trim0(y=ASC - 2 * F.HH + 4)
@glyph('η')
def _eta(g, hook=False):
    g.stem(XL, 0, XH); arch(g, XL, XR)
    if hook: g.S(XR, 10).L(XR, DESC + F.HH + F.FOLD).A(XR - F.FOLD, DESC + F.HH, 'v').L(300, DESC + F.HH)
    else: g.stem(XR, DESC, 10)
@glyph('θ')
def _theta(g): g.ring(94, -OV, 506, ASC + OV); g.bar(120, 480, ASC / 2)
@glyph('ι')
def _iota(g): tail(g, 262, XH, 200)
@glyph('λ')
def _lambda(g):
    g.diag(172, ASC, 512, 0)
    y = 370
    g.S(172 + 340 * (ASC - y) / ASC, y).L(92, 0).trim0(line=((172, ASC), (512, 0))).trim1(y=0)
@glyph('μ\u00b5')
def _mu(g): F._u(g); g.stem(600 - XL, XH - 250, XH - DESC)      # u is an n turned over, so down is up here

@glyph('ξ')
def _xi(g):
    g.bar(300, 470, ASC - F.HH)
    g.S(300, ASC - F.HH).A(150, 580, 'h', 0.6).A(300, 440, 'v').L(420, 440)
    g.S(420, 440).L(300, 440).A(116, 220, 'h').A(290, F.BF, 'v').L(360, F.BF).A(456, F.BF - 88, 'h').L(456, -160)
@glyph('π')
def _pi(g): g.bar(60, 540, F.TF); g.stem(170, 0, XH); g.stem(430, 0, XH)
@glyph('ρ')
def _rho(g):
    g.ring(LB, -OV, RB, XH + OV); g.stem(LB + hv(g), DESC, M)
@glyph('ς')
def _sigmafinal(g):
    g.S(484, bw(402, 384)).A(306, F.T, 'v').A(118, 240, 'h').A(290, F.BF, 'v').L(360, F.BF).A(456, F.BF - 88, 'h').L(456, -160)
@glyph('σ')
def _sigmalc(g):
    g.ring(66, -OV, 500, XH); g.bar(283, 556, XH - hh(g))
@glyph('τ')
def _tau(g): g.bar(76, 520, F.TF); g.S(282, F.TF).L(282, F.BF + F.FOLD).A(282 + F.FOLD, F.BF, 'v').L(480, F.BF)
@glyph('υ')
def _upsilon(g): g.S(XL, XH).L(XL, 230).A(300, F.B, 'v').A(XR, 230, 'h').L(XR, XH)
@glyph('φ', wt=0.96, bwt=0.88)
def _phi(g): g.ring(40, -OV, 560, XH + OV); g.stem(300, DESC, 700)
@glyph('χ')
def _chi(g): g.diag(104, XH, 496, DESC); g.diag(496, XH, 104, DESC)
@glyph('ψ', wt=0.96, bwt=0.88)
def _psi(g): g.S(82, XH).L(82, 230).A(300, F.B, 'v').A(518, 230, 'h').L(518, XH); g.stem(300, DESC, 700)
@glyph('ω', wt=0.93, bwt=0.84)
def _omega(g):
    l = 46 + hv(g)
    for s in (lambda x: x, lambda x: 600 - x):
        g.S(s(180), F.T).A(s(l), 240, 'h', 0.6).A(s(176), F.B, 'v').A(s(300), 150, 'h').L(s(300), 380)


# ---------------------------------------------------------------- terminal graphics: these fill the cell and join across it

X0, X1, Y0, Y1 = -5, 605, F.LINE[0], F.LINE[1]      # the cell, in drawing coordinates (the advance adds 5 either side)
MX, MY = (X0 + X1) / 2, (Y0 + Y1) / 2

BOX = {}        # the arms of each box character (left, up, right, down): 0 none, 1 light, 2 heavy, 3 double
def _boxes():
    solid = {0x2500: '1010', 0x2501: '2020', 0x2502: '0101', 0x2503: '0202'}
    rows = {0x250C: '0011 0021 0012 0022', 0x2510: '1001 2001 1002 2002', 0x2514: '0110 0120 0210 0220', 0x2518: '1100 2100 1200 2200',
            0x251C: '0111 0121 0211 0112 0212 0221 0122 0222', 0x2524: '1101 2101 1201 1102 1202 2201 2102 2202',
            0x252C: '1011 2011 1021 2021 1012 2012 1022 2022', 0x2534: '1110 2110 1120 2120 1210 2210 1220 2220',
            0x253C: '1111 2111 1121 2121 1211 1112 1212 2211 1221 2112 1122 2221 2122 2212 1222 2222',
            0x2550: '3030 0303', 0x2552: '0031 0013 0033', 0x2555: '3001 1003 3003', 0x2558: '0130 0310 0330',
            0x255B: '3100 1300 3300', 0x255E: '0131 0313 0333', 0x2561: '3101 1303 3303', 0x2564: '3031 1013 3033',
            0x2567: '3130 1310 3330', 0x256A: '3131 1313 3333',
            0x2574: '1000 0100 0010 0001 2000 0200 0020 0002 1020 0102 2010 0201'}
    for k, v in solid.items(): BOX[k] = v
    for start, r in rows.items():
        for i, v in enumerate(r.split()): BOX[start + i] = v
_boxes()

def _bx(code):
    l, u, r, d = (int(c) for c in BOX[code])

    def draw(g):
        gap = 92                                    # half the distance between the lines of a double
        half = {0: 0, 1: P.V * 0.43, 2: P.V * 0.95, 3: P.V * 0.43}
        reach = {k: v + (gap if k == 3 else 0) for k, v in half.items()}

        def arm(k, sgn, back, a, b, mid, end, put):
            """One arm, going sgn along its axis from mid to end. back is the arm opposite; a and b the ones it crosses,
            on its positive and negative side. put draws a piece from s to e, centred o off the axis."""
            t = half[k]
            if not k:
                return
            if k != 3:
                if a == b == 3:                     # it stops at the nearer line of a double, or runs through both
                    s = mid if back else mid + sgn * (gap - half[3])
                else:
                    s = mid - sgn * max(reach[a], reach[b])
                put(s, end, 0, t)
                return
            for o, near, far in ((gap, a, b), (-gap, b, a)):
                if near == 3: s = mid + sgn * (gap - half[3])       # turns into the double's own line
                elif near: s = mid - sgn * half[near]
                else: s = mid if back else mid - sgn * reach[far]
                put(s, end, o, t)

        across_ = lambda s, e, o, t: g.rect(min(s, e), MY + o - t, max(s, e), MY + o + t)
        up_ = lambda s, e, o, t: g.rect(MX + o - t, min(s, e), MX + o + t, max(s, e))
        arm(l, -1, r, u, d, MX, X0, across_); arm(r, 1, l, u, d, MX, X1, across_)
        arm(d, -1, u, r, l, MY, Y0, up_); arm(u, 1, d, r, l, MY, Y1, up_)
    return draw

def _plain(code, fn):
    F.UPRIGHT.add(chr(code)); glyph(chr(code))(fn)

for _c in BOX: _plain(_c, _bx(_c))

def _dashed(n, heavy, vertical):
    def draw(g):
        t = P.V * (0.95 if heavy else 0.43)
        a, b = (Y0, Y1) if vertical else (X0, X1)
        step = (b - a) / n
        for i in range(n):
            p, q = a + step * (i + 0.18), a + step * (i + 0.82)
            g.rect(MX - t, p, MX + t, q) if vertical else g.rect(p, MY - t, q, MY + t)
    return draw

for _i, (_n, _base) in enumerate(((3, 0x2504), (4, 0x2508), (2, 0x254C))):
    for _j, (_h, _v) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): _plain(_base + _j, _dashed(_n, _h, _v))

def _rounded(sx, sy):
    def draw(g):
        r = 250
        w = 0.86
        g.hs = P.V / P.H                            # boxes have one thickness both ways
        ex, ey = (X1 if sx > 0 else X0), (Y1 if sy > 0 else Y0)
        g.S(ex, MY, wt=w).L(MX + sx * r, MY).A(MX, MY + sy * r, 'h', 0.6).L(MX, ey)
    return draw

for _c, _sx, _sy in ((0x256D, 1, -1), (0x256E, -1, -1), (0x256F, -1, 1), (0x2570, 1, 1)): _plain(_c, _rounded(_sx, _sy))

def _cross_box(*ds):
    def draw(g):
        w = P.V * 0.86 / 2 * 2.24
        for d in ds:
            a, b = (Y0, Y1) if d > 0 else (Y1, Y0)
            g.poly((X0 - w, a), (X0 + w, a), (X1 + w, b), (X1 - w, b))
    return draw
for _c, _d in ((0x2571, (1,)), (0x2572, (-1,)), (0x2573, (1, -1))): _plain(_c, _cross_box(*_d))

def _block(*rs):
    """Rectangles given in fractions of the cell: x0, y0, x1, y1 from the bottom left."""
    def draw(g):
        for a, b, c, d in rs: g.rect(X0 + a * (X1 - X0), Y0 + b * (Y1 - Y0), X0 + c * (X1 - X0), Y0 + d * (Y1 - Y0))
    return draw

_plain(0x2580, _block((0, .5, 1, 1)))
for _i in range(1, 9): _plain(0x2580 + _i, _block((0, 0, 1, _i / 8)))
for _i in range(1, 8): _plain(0x2588 + _i, _block((0, 0, 1 - _i / 8, 1)))
_plain(0x2590, _block((.5, 0, 1, 1))); _plain(0x2594, _block((0, 7 / 8, 1, 1))); _plain(0x2595, _block((7 / 8, 0, 1, 1)))
_LL, _LR, _UL, _UR = (0, 0, .5, .5), (.5, 0, 1, .5), (0, .5, .5, 1), (.5, .5, 1, 1)
for _i, _q in enumerate(((_LL,), (_LR,), (_UL,), (_UL, _LL, _LR), (_UL, _LR), (_UL, _UR, _LL), (_UL, _UR, _LR), (_UR,), (_UR, _LL), (_UR, _LL, _LR))):
    _plain(0x2596 + _i, _block(*_q))

def _shade(level):
    """A regular screen of squares: a quarter, a half and three quarters of the cell."""
    nx, ny = 6, 12
    on = {1: lambda i, j: i % 2 == 0 and (j + i // 2) % 2 == 0, 2: lambda i, j: (i + j) % 2 == 0,
          3: lambda i, j: not (i % 2 == 0 and (j + i // 2) % 2 == 0)}[level]
    return _block(*[(i / nx, j / ny, (i + 1) / nx, (j + 1) / ny) for i in range(nx) for j in range(ny) if on(i, j)])
for _i in (1, 2, 3): _plain(0x2590 + _i, _shade(_i))

# Powerline separators
_plain(0xE0B0, lambda g: g.poly((X0, Y0), (X1, MY), (X0, Y1)))
_plain(0xE0B2, lambda g: g.poly((X1, Y0), (X1, Y1), (X0, MY)))

def _thin(sgn):
    def draw(g):
        w = P.V * 1.0
        a, b = (X0, X1) if sgn > 0 else (X1, X0)
        n = sgn * w
        g.poly((a, Y0), (a + n * .9, Y0), (b, MY), (a + n * .9, Y1), (a, Y1), (b - n * .9, MY))
    return draw
_plain(0xE0B1, _thin(1)); _plain(0xE0B3, _thin(-1))

def _braille(bits):
    def draw(g):
        r = 62
        for i in range(8):
            if bits >> i & 1:
                col, row = (i // 3, i % 3) if i < 6 else (i - 6, 3)
                x, y = MX - 135 + 270 * col, MY + 420 - 280 * row
                g.blob(x - r, y - r, x + r, y + r)
    return draw
for _i in range(256): _plain(0x2800 + _i, _braille(_i))
