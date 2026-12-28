"""Field Mono's keyboard, prompt and maths signs: what command-line tools print beyond letters and boxes.
Without them a terminal borrows the sign from another font, at another width. Imported by fieldmono.py."""
import math
from . import fieldmono as F
from .clean import Raw
from .fieldmono import zigzag, P, glyph, parts, small, drawn, hv, hh, dot, bw, XH, CAP, OV, CL, CR, AXIS
from .fieldmono_symbols import _shape, _chev, _arrow

_same = lambda new, old: F.GLYPHS.__setitem__(new, F.GLYPHS[old]) or (old in F.UPRIGHT and F.UPRIGHT.add(new))


def hollow(g, pts, t):
    """A straight-sided shape drawn in outline, its line t wide and inside its edge. pts run anticlockwise."""
    n, inner = len(pts), []
    def edge(i):
        p, q = pts[i % n], pts[(i + 1) % n]
        l = math.dist(p, q); d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
        return (p[0] - d[1] * t, p[1] + d[0] * t), d
    for i in range(n):
        (p, d), (q, e) = edge(i - 1), edge(i)
        inner.append(F._cross(p, d, q, e))
    g.shapes.append(Raw(g, [[c[0]] + [('L', p) for p in c[1:]] for c in (list(pts), inner[::-1])]))

def _line(k=0.86): return 2 * hv_(k)
def hv_(k): return P.V * k / 2


# ---------------------------------------------------------------- raised and lowered signs

_UP = dict(zip('⁺⁻⁼⁽⁾ⁿⁱ', '+-=()ni'))
_DOWN = dict(zip('₊₋₌₍₎', '+-=()'))
F.PLAIN.update(_UP, _DOWN)
@parts(''.join(_UP))
def _raised(ch, sl): return small(_UP[ch], sl, 0.58, 300, 312, bw(0.76, 0.58 if ch == 'ⁿ' else 0.68))
@parts(''.join(_DOWN))
def _lowered(ch, sl): return small(_DOWN[ch], sl, 0.58, 300, -120, bw(0.76, 0.68))


# ---------------------------------------------------------------- arrows

def _corner(g, sx, sy):
    """A diagonal arrow into the corner of the arrow box on side (sx, sy)."""
    x, y = 300 + sx * (220 - hv(g)), AXIS + sy * (220 - hh(g))
    g.S(300 - sx * 210, AXIS - sy * 210).L(x, y)
    g.stem(x, *sorted((AXIS + sy * 220, AXIS - sy * 80))); g.bar(*sorted((300 + sx * 220, 300 - sx * 80)), y)
for _c, _sx, _sy in (('↖', -1, 1), ('↗', 1, 1), ('↘', 1, -1), ('↙', -1, -1)):
    glyph(_c)(lambda g, a=_sx, b=_sy: _corner(g, a, b))

def _left_head(g, tip, r, y):
    for d in (1, -1): g.S(tip + r, y + d * r, wt=1.04).L(tip, y).trim1(x=tip)

@glyph('↩')
def _hookleft(g):
    g.S(60, 180).L(380, 180).A(510, 320, 'h').A(380, 460, 'v').L(190, 460); _left_head(g, 34, 166, 180)
@glyph('↪')
def _hookright(g): _hookleft(g); g.mirror()
@glyph('↳')
def _downright(g): g.stem(120, 200 - hh(g), 600); g.bar(120, 540, 200); F.head(g, 566, 176, 176, 200)
@glyph('↱')
def _upright(g): g.stem(120, 20, 420 + hh(g)); g.bar(120, 540, 420); F.head(g, 566, 176, 176, 420)
@glyph('↰')
def _upleft(g): _upright(g); g.mirror()
_same('↲', '↵'); _same('⏎', '↵')

@glyph('⇑')
def _updouble(g):
    for d in (1, -1):
        g.S(300 + d * 82, 0).L(300 + d * 82, 580).trim1(line=((300, 640), (300 + d * 244, 396)))
        g.S(300 + d * 244, 396, wt=1.04).L(300, 640).trim1(y=640)
@glyph('⇓')
def _downdouble(g): _updouble(g); g.rot180(300, 320)
@glyph('⇔')
def _bothdouble(g):
    for s in (1, -1):
        tip = 300 + s * 280
        for d in (1, -1):
            g.S(300 - s * 40, AXIS + d * 82).L(tip - s * 60, AXIS + d * 82).trim1(line=((tip, AXIS), (tip - s * 210, AXIS + d * 210)))
            g.S(tip - s * 210, AXIS + d * 210, wt=1.04).L(tip, AXIS).trim1(x=tip)
@glyph('⇥')
def _tabright(g): g.bar(30, 440, AXIS); F.head(g, 470, 180, 180); g.stem(540, AXIS - 200, AXIS + 200)
@glyph('⇤')
def _tableft(g): _tabright(g); g.mirror()
@_shape('➜')
def _heavyarrow(g): g.rect(40, AXIS - 60, 330, AXIS + 60); g.poly((310, AXIS - 210), (566, AXIS), (310, AXIS + 210))

@glyph('❯')
def _prompt(g): _chev(g, 470, -270, 290, AXIS, bw(1.24, 1.1))
@glyph('❮')
def _promptleft(g): _prompt(g); g.mirror()
_same('❱', '❯'); _same('❰', '❮')


# ---------------------------------------------------------------- keys

@_shape('⇧')
def _shift(g): hollow(g, [(300, 680), (36, 380), (176, 380), (176, 20), (424, 20), (424, 380), (564, 380)], _line(0.8))
@_shape('⌘')
def _command(g):
    w = bw(0.8, 0.64); h, v = hh(g, w), hv(g, w)
    r = 190                                       # the loops, and the square they leave in the middle
    for x0, sx in ((40, 1), (560, -1)):
        for y0, sy in ((50, 1), (570, -1)):
            x1, y1 = x0 + sx * r, y0 + sy * r
            g.ring(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), wt=w, k=0.6)
    for x in (40 + r - v, 560 - r + v): g.stem(x, 50 + r / 2, 570 - r / 2, w)
    for y in (50 + r - h, 570 - r + h): g.bar(40 + r / 2, 560 - r / 2, y, w)
@_shape('⌥')
def _option(g): t, b = 520 - hh(g), 100 + hh(g); g.bent([(40, t), (206, t), (394, b), (560, b)]); g.bar(366, 560, t)
@_shape('⌃')
def _control(g): g.vee(110, 490, 300, 300, 560)
@_shape('⌫')
def _backspace(g):
    w = bw(0.8, 0.66)
    hollow(g, [(16, AXIS), (190, AXIS - 210), (584, AXIS - 210), (584, AXIS + 210), (190, AXIS + 210)], _line(w))
    for d in (1, -1): g.S(280, AXIS - d * 90, wt=w).L(460, AXIS + d * 90)
@_shape('⌦')
def _delete(g): _backspace(g); g.mirror()
@glyph('␣')
def _openbox(g): h = 2 * hh(g); g.stem(80 + hv(g), -100, 60); g.stem(520 - hv(g), -100, 60); g.rect(80, -100, 520, -100 + h)


# ---------------------------------------------------------------- marks, bullets, spinners

_same('✔', '✓'); _same('✘', '✗'); _same('ℹ', 'i')
@glyph('✕✖')
def _cross_mark(g): g.diag(96, 90, 504, 530); g.diag(96, 530, 504, 90)

def _rays(g, n, r, wt, turn=90):
    """n strokes from a common centre."""
    for i in range(n):
        t = math.radians(turn + 360 / n * i)
        g.S(300, AXIS, wt=wt).L(300 + r * math.cos(t), AXIS + r * math.sin(t))
for _c, _n, _r, _a, _b, _t in (('✢', 4, 236, .9, .84, 90), ('✳', 8, 250, .74, .62, 90), ('✻', 6, 256, .96, .84, 90), ('✽', 6, 268, 1.3, 1.08, 90), ('✱', 6, 268, 1.12, .96, 90)):
    _shape(_c)(lambda g, n=_n, r=_r, a=_a, b=_b, t=_t: _rays(g, n, r, bw(a, b), t))

def _star(n, r, k, cy=AXIS):
    return [(300 + q * math.cos(t), cy + q * math.sin(t)) for i in range(2 * n) for q, t in ((r if i % 2 == 0 else r * k, math.radians(90 + 180 / n * i)),)]
@_shape('✶')
def _sixstar(g): g.poly(*_star(6, 262, 0.46))
@_shape('★')
def _fullstar(g): g.poly(*_star(5, 300, 0.42, AXIS - 14))
@_shape('☆')
def _openstar(g): hollow(g, _star(5, 300, 0.48, AXIS - 14), _line(0.56))

@_shape('◎')
def _bullseye(g): g.ring(60, 70, 540, 550, wt=bw(0.8, 0.66), k=0.58); g.ring(190, 200, 410, 420, wt=bw(0.8, 0.6), k=0.58)
@_shape('◉')
def _fisheye(g): g.ring(60, 70, 540, 550, wt=bw(0.8, 0.66), k=0.58); g.blob(186, 196, 414, 424, 0.6)
@_shape('◇')
def _diamondopen(g): hollow(g, [(300, 40), (570, 310), (300, 580), (30, 310)], _line(0.8))
for _c, _p in {'▷': [(60, 50), (560, 310), (60, 570)], '◁': [(540, 50), (540, 570), (40, 310)], '△': [(30, 70), (570, 70), (300, 570)], '▽': [(30, 550), (300, 50), (570, 550)],
               '▹': [(130, 110), (500, 310), (130, 510)], '◃': [(470, 110), (470, 510), (100, 310)]}.items():
    _shape(_c)(lambda g, p=_p: hollow(g, p, _line(0.74)))
_same('⏵', '▶'); _same('⏴', '◀'); _same('⏺', '●'); _same('⏹', '■')
_same('►', '▶'); _same('◄', '◀')
@_shape('⏸')
def _pause(g): g.rect(110, 90, 250, 530); g.rect(350, 90, 490, 530)
@_shape('⚠')
def _warning(g):
    hollow(g, [(8, 10), (592, 10), (300, 610)], _line(0.72))
    g.stem(300, 224, 420, bw(0.84, 0.62)); g.blob(300 - bw(42, 46), 164 - bw(42, 46), 300 + bw(42, 46), 164 + bw(42, 46))
_same('⎯', '─'); _same('⏐', '│'); _same('⎿', '└')

@glyph('⋮')
def _vellipsis(g):
    for y in (90, AXIS, 530): dot(g, 300, y, 62)
@glyph('⋯')
def _cellipsis(g):
    for x in (100, 300, 500): dot(g, x, AXIS, 58)
@glyph('⋅')
def _dotop(g): dot(g, 300, AXIS, 58)
@glyph('′')
def _prime(g): g.diag(268, 480, 346, 740, 0.9)
@glyph('″')
def _primes(g): g.diag(178, 480, 256, 740, 0.9); g.diag(358, 480, 436, 740, 0.9)
@parts('№')
def _numero(ch, sl):
    r = bw(0.78, 0.6)
    return small('N', sl, 0.66, 186, 0, r) + small('o', sl, 0.5, 468, 216, r) + drawn(lambda g: g.bar(352, 584, 90, r), sl)


# ---------------------------------------------------------------- maths

def _cup(g, t, b): g.S(500, t).L(330, t).A(104, (t + b) / 2, 'h').A(330, b, 'v').L(500, b)
_T, _B = 540, 80
@glyph('∋')
def _contains(g): F.GLYPHS['∈'][0](g); g.mirror()
@glyph('∉')
def _notin(g): F.GLYPHS['∈'][0](g); g.diag(190, -10, 430, 630, bw(0.9, 0.76))
@glyph('⊂')
def _subset(g): _cup(g, _T - hh(g), _B + hh(g))
@glyph('⊃')
def _superset(g): _subset(g); g.mirror()
@glyph('⊆')
def _subseteq(g): _cup(g, 620 - hh(g), 200 + hh(g)); g.bar(104, 500, 38)
@glyph('⊇')
def _superseteq(g): _subseteq(g); g.mirror()
@glyph('∄')
def _notexists(g): F._E(g); g.mirror(); g.S(460, -70, wt=bw(0.86, 0.72)).L(140, 770)        # drawn mirrored with the letter
@glyph('∇')
def _nabla(g): F.GLYPHS['Δ'][0](g); g.rot180(300, CAP / 2)
@glyph('∴')
def _therefore(g): dot(g, 300, 480, 62); dot(g, 120, 150, 62); dot(g, 480, 150, 62)
@glyph('∵')
def _because(g): dot(g, 300, 150, 62); dot(g, 120, 480, 62); dot(g, 480, 480, 62)

def _circled(g, w): g.ring(36, AXIS - 264, 564, AXIS + 264, wt=w, k=0.6)
@glyph('⊕')
def _oplus(g): w = bw(0.8, 0.62); _circled(g, w); g.bar(60, 540, AXIS, w); g.stem(300, AXIS - 240, AXIS + 240, w)
@glyph('⊗')
def _otimes(g):
    w = bw(0.8, 0.62); _circled(g, w)
    for d in (1, -1): g.S(300 - 150, AXIS - d * 150, wt=w).L(300 + 150, AXIS + d * 150)
@glyph('⊥')
def _bottom(g): g.stem(300, 0, 620); g.bar(70, 530, F.BF)
@glyph('⊤')
def _top(g): _bottom(g); g.rot180(300, AXIS)
@glyph('⊢')
def _turnstile(g): g.stem(110, 0, 620); g.bar(110, 530, AXIS)
@glyph('⊣')
def _turnleft(g): _turnstile(g); g.mirror()
@glyph('⊨')
def _models(g): g.stem(110, 0, 620); g.bar(110, 530, AXIS + 96); g.bar(110, 530, AXIS - 96)
@glyph('≢')
def _notidentical(g): F.GLYPHS['≡'][0](g); g.diag(166, 10, 434, 610, bw(0.88, 0.7))
@glyph('∼')
def _similar(g): zigzag(g, AXIS, 88, bw(1.28, 1.2))
@glyph('≃')
def _asymp(g): zigzag(g, AXIS + 92, 70, bw(1.12, 0.94)); g.bar(88, 512, AXIS - 116)
@glyph('≅')
def _congruent(g):
    w = bw(0.94, 0.78); zigzag(g, AXIS + 176, 62, w * 1.14)
    g.bar(88, 512, AXIS - 18, w); g.bar(88, 512, AXIS - 196, w)
@glyph('≪', bwt=0.86)
def _muchless(g): _chev(g, 40, 260, 220, AXIS); _chev(g, 300, 260, 220, AXIS)
@glyph('≫', bwt=0.86)
def _muchgreater(g): _muchless(g); g.mirror()
@glyph('∓')
def _minusplus(g): F.GLYPHS['±'][0](g); g.rot180(300, AXIS)
@glyph('∘')
def _compose_ring(g): g.ring(180, 190, 420, 430, wt=0.86)
@glyph('∣')
def _divides(g): g.stem(300, -100, 760)
@glyph('∥')
def _parallel(g): g.stem(190, -100, 760); g.stem(410, -100, 760)

@glyph('⌈')
def _lceil(g): x = 240 - hv(g); g.rect(x, -140, x + 2 * hv(g), 800); g.rect(x, 800 - 2 * hh(g), 450, 800)
@glyph('⌉')
def _rceil(g): _lceil(g); g.mirror()
@glyph('⌊')
def _lfloor(g): x = 240 - hv(g); g.rect(x, -140, x + 2 * hv(g), 800); g.rect(x, -140, 450, -140 + 2 * hh(g))
@glyph('⌋')
def _rfloor(g): _lfloor(g); g.mirror()
@glyph('⟨')
def _langle(g): _chev(g, 180, 230, 470, 330)
@glyph('⟩')
def _rangle(g): _langle(g); g.mirror()
@glyph('⟦', bwt=0.84)
def _lwhite(g):
    v, h = 2 * hv(g), 2 * hh(g)
    g.rect(120, -140, 120 + v, 800); g.rect(300, -140, 300 + v, 800); g.rect(120, 800 - h, 490, 800); g.rect(120, -140, 490, -140 + h)
@glyph('⟧', bwt=0.84)
def _rwhite(g): _lwhite(g); g.mirror()

# double-struck capitals: the letter in a lighter line, with its main stroke doubled
@glyph('ℕ', wt=0.76, bwt=0.56)
def _naturals(g): F._N(g); g.stem(CL + bw(108, 116), 0, CAP)
@glyph('ℝ', wt=0.76, bwt=0.56)
def _reals(g): F._R(g); g.stem(CL + bw(108, 116), 0, CAP)
@glyph('ℂ', wt=0.76, bwt=0.56)
def _complexes(g): F._C(g); g.stem(200, 56, CAP - 56)
@glyph('ℚ', wt=0.76, bwt=0.56)
def _rationals(g): F._Q(g); g.stem(200, 40, CAP - 40)
@glyph('ℤ', wt=0.76, bwt=0.56)
def _integers(g):
    h, w, d = 2 * hh(g), g.across(260, CAP), 260
    g.rect(70, 0, 530, h); g.rect(70, CAP - h, 530, CAP)
    for x in (70, 530 - d - w): g.poly((x, 0), (x + w, 0), (x + d + w, CAP), (x + d, CAP))


# ---------------------------------------------------------------- currency

@glyph('₿')
def _bitcoin(g):
    F._B(g)
    for x in (230, 360): g.stem(x, CAP - 40, CAP + 96, 0.8); g.stem(x, -96, 40, 0.8)
@glyph('₹')
def _rupee(g):
    g.bar(84, 516, F.CTF); g.bar(84, 516, F.CTF - 172, bw(0.96, 0.8))
    g.S(84, F.CTF).L(240, F.CTF).A(420, F.CTF - 172, 'h').A(240, F.CTF - 344, 'v').L(100, F.CTF - 344)
    g.S(150, F.CTF - 344).L(430, -20).trim1(y=0)
@glyph('₽')
def _ruble(g): F._P(g); g.bar(24, 390, 150, bw(0.96, 0.8))
@glyph('₩', wt=0.93, bwt=0.84)
def _won(g): F._W(g); g.bar(14, 586, bw(358, 398), bw(0.8, 0.6))
@glyph('₦')
def _naira(g): F._N(g); g.bar(10, 590, 430, bw(0.76, 0.56)); g.bar(10, 590, 270, bw(0.76, 0.56))
@glyph('₺')
def _lira(g):
    g.stem(230, 0, CAP); g.S(230, F.BF).L(310, F.BF).A(510, 300, 'h')
    for y in (330, 480): g.S(80, y, wt=bw(0.86, 0.7)).L(420, y + 130)
