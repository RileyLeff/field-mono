"""Field Sans: the mono's skeletons set on proportional widths.

Most letters are the mono's own drawings, which were already near a sans's proportions. The ones the fixed cell had
bent out of shape are redrawn here: i j l f t r I J 1 lose the slabs that filled their cells, m w M W take the room
they need, and the zero loses its slash. Everything is still drawn about x = 300; the build measures each glyph and
gives it its own sidebearings (see metrics)."""
import contextlib
import unicodedata
from fontTools.pens.basePen import BasePen
from . import mono
from .mono import P, XH, CAP, ASC, DESC, OV, BIG, top, bot, lft, rgt, tb, bw

DRAWN = {}
# The mono's five weights, and a Black for headlines that the mono's cell could never hold: (wght, (V, H, XS))
BLACK = (172, 134, 1.08)      # stem a third of the x-height, as in other sans Blacks; see HEAVY for the round letters
EXTRABOLD = tuple((a + b) / 2 for a, b in zip(mono.BOLD, BLACK))      # halfway there: also keeps the variable font honest between the two
WEIGHTS = {**{n: (w, mono.weight(w)) for n, w in mono.WEIGHTS.items()}, 'Extrabold': (800, EXTRABOLD), 'Black': (900, BLACK)}


def w3(reg, bold, black):
    """A value set at three weights: the mono's two, and the Black beyond them."""
    t = mono.BT
    tb_ = (BLACK[0] - mono.REG[0]) / (mono.BOLD[0] - mono.REG[0])
    return reg + (bold - reg) * t if t <= 1 else bold + (black - bold) * (t - 1) / (tb_ - 1)


def glyph(chars, wt=1.0, k=None, bwt=None):
    def deco(fn):
        for ch in chars:
            DRAWN[ch] = (fn, wt, k, wt if bwt is None else bwt)
        return fn
    return deco


# ---------------------------------------------------------------- redrawn letters

def _rf():
    """The radius of a fold. The mono turns its terminals as tightly as the stem allows; with room to spare the
    sans lets them round out a little, which reads softer in text."""
    return mono.FOLD + 44

def _foot(g, x, ytop, out):
    """A stem that turns out to the right along the baseline (l, t)."""
    r = _rf()
    return g.S(x, ytop).L(x, mono.BF + r).A(x + r, mono.BF, 'v').L(x + out, mono.BF)

def _hook(g, x, ytop, out):
    """A stem that turns back to the left under the baseline (g, j)."""
    y, r = DESC + mono.HH, _rf()
    return g.S(x, ytop).L(x, y + r).A(x - r, y, 'v').L(x - out, y)

@glyph('ı')
def _dotless_i(g): g.stem(300, 0, XH)

def _idot(g):
    """The dot grows with the stem, but never much wider than it."""
    r = min(62 * mono.DS, P.V * 0.56)
    g.blob(300 - r, 684 - r, 300 + r, 684 + r)

@glyph('i')
def _i(g): _dotless_i(g); _idot(g)

@glyph('ȷ')
def _dotless_j(g):
    _hook(g, 300, XH, 150)

@glyph('j')
def _j(g): _dotless_j(g); _idot(g)

@glyph('l')
def _l(g):
    """Keeps the mono's foot, so it is never mistaken for I or 1."""
    _foot(g, 300, ASC, bw(128, 142))

@glyph('t')
def _t(g):
    _foot(g, 300, 680, 172); g.bar(300 - 138, 300 + 152, mono.TF)

@glyph('f')
def _f(g):
    y, f = ASC - mono.HH, _rf()
    g.S(300 + 176, y).L(300 + f, y).A(300, y - f, 'h').L(300, 0)
    g.bar(300 - 138, 300 + 152, mono.TF)

@glyph('g')
def _g(g):
    t, b, _ = _lean(g, 0.88)
    mono._bowl(g, mono.XR, 120, t, b); _hook(g, mono.XR, XH, mono.XR - 150)

@glyph('Q')
def _Q(g):
    """A plain diagonal tail in place of the mono's folded one."""
    g.ring(62, -OV, 538, CAP + OV)
    bot(g.line(336, 178, 498, -62, ext=(0, 40)), -78)

@glyph('r')
def _r(g):
    """At Black the arm is drawn fatter than a horizontal and hangs lower, so it ends in a block, not a flag."""
    a = w3(1, 1, 1.3)
    t = mono.T - mono.P.H * (a - 1) / 2
    hh = mono.P.H * a / 2
    g.stem(220, 0, XH)
    (g.S(220, 340, w=w3(0.55, 0.55, 0.85)).C((220, w3(430, 430, 476)), (w3(290, 290, 258), t), (w3(344, 344, 330), t), w=a).A(w3(446, 446, 436), 344, 'h', w=1)
      .cut(w3(320, 320, 232), -BIG, BIG, min(398, t - hh - w3(54, 20, 30))))

def _lean(g, k, round_=None):
    """Lighten the horizontals of a crowded letter at Black (to k of their weight there; nothing changes up to
    Bold). Returns the centrelines of a round top and bottom for the lighter stroke, lowercase then capital."""
    g.hs = w3(1, 1, k)
    if round_:      # and its turns rounder: a square turn tighter than the stroke is wide buckles
        g.K = w3(g.K, g.K, min(g.K, round_))
    d = mono.P.H * (1 - g.hs) / 2
    return mono.T + d, mono.B - d, mono.CT + d

@glyph('s')
def _s(g):
    """The mono's s, built so it survives Black: the three horizontals go lighter there, the bowls turn at their
    own middles, and the terminals are full quarter turns cut off flat (as on c and a) instead of short hooks,
    which have no room to turn in once the stroke is wider than the hook is tall."""
    t, b, _ = _lean(g, 0.86, 0.6)
    side = w3(1, 1, 0.8)      # the sides of the bowls are lighter than a stem at Black, as the horizontals are
    hh = mono.P.H * g.hs / 2
    ym = w3(262, 262, (t + b) / 2 + 4)
    r = w3(110, 120, 132)
    if mono.BT > 1.2:      # past Bold the terminals are plain bars cut square: a hanging lip would close the counter
        g.S(w3(470, 470, 462), t).L(300, t)
    else:
        g.S(484, t - r).A(300, t, 'v').cut(300, -BIG, BIG, t - hh - 3)
    g.S(300, t).A(134, w3(378, 378, (t + ym) / 2), 'h', w=side).A(300, ym, 'v', w=1).A(472, w3(142, 142, (ym + b) / 2), 'h', w=side).A(300, b, 'v', w=1)
    if mono.BT > 1.2:
        g.S(300, b).L(w3(130, 130, 138), b)
    else:
        g.S(300, b).A(110, b + r, 'h').cut(-BIG, b + hh + w3(50, 44, 44), 300, BIG)

@glyph('S')
def _S(g):
    _, b, ct = _lean(g, 0.88, 0.66)
    side = w3(1, 1, 0.92)
    (g.S(484, w3(540, 540, 524), w=side).A(300, ct, 'v', w=1).A(110, 506, 'h', w=side).A(300, 356, 'v', w=1).A(494, 192, 'h', w=side)
      .A(300, b, 'v', w=1).A(100, w3(154, 154, 170), 'h', w=side))

@glyph('e')
def _e(g):
    _lean(g, 0.8)
    y = w3(268, 276, 266)
    wt = w3(1, 1, 0.88)
    g.ring(mono.LB, -OV, mono.RB, XH + OV).cut(300, w3(112, 112, 100), BIG, w3(230, 221, y - mono.P.H * g.hs * wt / 2))
    g.bar(120, 480, y, wt=wt)

@glyph('a')
def _a(g):
    t, b, _ = _lean(g, 0.84)
    XR = mono.XR
    g.S(XR, 0).L(XR, 340).A(304, t, 'v').A(140, 356, 'h').cut(-BIG, -BIG, 304, w3(430, 404, 398))
    y = w3(302, 278, 276)
    (g.S(XR, 180, w=0.58).C((XR, y - 46), (372, y), (296, y), w=1).A(116, y / 2 + 12, 'h', w=w3(1, 1, 0.8)).A(280, b, 'v', w=1)
      .C((352, b), (404, 84), (XR - 24, 196), w=0.5))

@glyph('G')
def _G(g):
    """The mono's G with lighter horizontals at Black; the bowl is cut exactly at the top of the bar."""
    _lean(g, 0.86)
    wt = w3(1, 1, 0.9)
    g.ring(64, -OV, 536, CAP + OV).cut(300, 307 + mono.P.H * g.hs * wt / 2, BIG, 495)
    g.bar(306, 500, 307, wt=wt)

@glyph('2')
def _two(g):
    """The mono's 2; at Black the neck runs straight into the foot, where a short upright would stand proud."""
    x = 82 + mono.P.V / 2
    (g.S(112, 524).A(300, mono.CT, 'v').A(486, 506, 'h').C((486, 360), (x, w3(290, 290, 210)), (x, w3(70, 70, 10)))
      .L(x, w3(mono.HH, mono.HH, 0)))
    g.bar(82, 512, mono.BF)

@glyph('6')
def _six(g):
    _, _, ct = _lean(g, 0.82)
    mono._six(g, ct, w3(440, 440, 452))

@glyph('9')
def _nine(g):
    _six(g); g.rot180(300, CAP / 2)

@glyph('&')
def _amp(g, k=0.93, kb=0.96):
    """The mono's ampersand, lighter all over at Black, where its two counters would otherwise close."""
    _, b, ct = _lean(g, 0.9)
    w = w3(0.93, 0.93, 0.8)
    hv, hh = mono.P.V * w / 2, mono.P.H * g.hs * w / 2
    st = (g.S(500, b, wt=w).L(280, b).A(98, 220, 'h', kb).L(98, 240)
          .C((98, 290), (126, 314), (166, 340)).L(310, 433.6).C((350, 460), (366, 486), (366, 530))
          .A(232, ct, 'v', k).A(98, 530, 'h', k).L(98, 510).C((98, 462), (115, 444.9), (138, 420)).L(536, -11))
    st.cut(-BIG, -BIG, BIG, b - hh); st.cut(500 + hv, -BIG, BIG, BIG)
    g.S(500, b - hh, wt=w).L(500, 320)

@glyph('#')
def _hash(g):
    r = w3(1, 0.8, 0.78)      # the mono thins these toward Bold; past it they hold
    for d in (-112, 112):
        g.stem(300 + d, 80, 600, wt=r * 78 / mono.REG[0]); g.bar(40, 560, 340 + d, wt=r * 78 / mono.REG[1])

@glyph('%')
def _percent(g):
    r, d = w3(0.74, 0.65, 0.72), bw(0, 16)
    g.ring(44 - d, 400, 272 + d, CAP + OV, wt=r); g.ring(328 - d, -OV, 556 + d, 300, wt=r)
    tb(g.line(116, 0, 484, CAP, wt=w3(0.74, 0.68, 0.78)), CAP)

@glyph('\ue001')
def _a_italic(g):
    mono._tail(g, mono.XR, XH, _tail_out()); mono._bowl(g, mono.XR, 120, mono.T, mono.B, deep='bottom')

@glyph('\ue002')
def _d_italic(g):
    mono._tail(g, mono.XR, ASC, _tail_out()); mono._bowl(g, mono.XR, 120, mono.T, mono.B, deep='bottom')

def _tail_out():
    """How far the italic foot runs: always past its own fold."""
    return max(88, mono.FOLD + 36)

@glyph('m', bwt=0.95)
def _m(g):
    x = 8
    g.stem(x, 0, XH); g.stem(300, 0, XH - 40)
    mono._arch(g, x, 300); mono._arch(g, 300, 600 - x)

def _vv(g, xo, xb, h, wt):
    """w and W: four even diagonals meeting at a flat-topped middle apex."""
    g.wt = wt
    for a, b in ((xo, xb), (300, xb), (300, 600 - xb), (600 - xo, 600 - xb)):
        tb(g.line(a, h, b, 0), h)

@glyph('w')
def _w(g): _vv(g, w3(-32, -40, -78), w3(128, 126, 112), XH, w3(0.97, 0.92, 0.8))

@glyph('W')
def _W(g): _vv(g, w3(-78, -86, -120), w3(116, 114, 100), CAP, w3(0.97, 0.92, 0.82))

@glyph('M', bwt=0.95)
def _M(g):
    a, b = 36, 564
    g.stem(a, 0, CAP); g.stem(b, 0, CAP)
    for x in (a, b):
        lft(rgt(bot(top(g.line(x, CAP, 300, 190, wt=0.94), CAP), 190), b + 30), a - 30)

@glyph('I')
def _I(g): g.stem(300, 0, CAP)

@glyph('J')
def _J(g): g.S(414, CAP).L(414, 215).A(256, mono.B, 'v').A(96, 200, 'h').cut(-BIG, 220, 256, BIG)

@glyph('0')
def _zero(g): g.ring(78, -OV, 522, CAP + OV)

@glyph('1')
def _one(g):
    g.stem(330, 0, CAP)
    rgt(top(g.line(338, 688, 150, 548, ext=60), CAP), 372)


# ---------------------------------------------------------------- italic
# Slanted by the build like the mono's. Fewer letters change: a goes one-storey, a and d end in the mono's
# exit stroke, and f runs through the baseline.

@glyph('\ue013')
def _f_italic(g):
    y, f = ASC - mono.HH, _rf()
    g.S(300 + 176, y).L(300 + f, y).A(300, y - f, 'h').L(300, DESC + 40)
    g.bar(300 - 138, 300 + 152, mono.TF)

ITALIC = {'a': '\ue001', 'd': '\ue002', 'f': '\ue013'}


# ---------------------------------------------------------------- punctuation for prose
# The mono stops at what a keyboard types. Text needs real quotes and dashes.

def _q9(g, x=0, dy=616):
    """A raised comma."""
    mono._dot(g, dy, x); bot(g.line(326 + x, 50 + dy, 246 + x, -150 + dy, wt=0.85, ext=30), -160 + dy)

def _q6(g, x=0, dy=616):
    """The same turned half round, on the same footprint."""
    mono._dot(g, dy - 154, x); top(g.line(274 + x, dy - 72, 354 + x, dy + 128, wt=0.85, ext=30), dy + 138)

@glyph('?')
def _quest(g):
    """The mono's, with folds that cannot grow into one another in the Black."""
    f = min(mono.FOLD, 84)
    (g.S(116, 540).A(300, mono.CT, 'v').A(482, 540, 'h').L(482, 400 + f).A(482 - f, 400, 'v')
      .L(300 + f, 400).A(300, 400 - f, 'h').L(300, 232))
    mono._dot(g)

@glyph('\u00bf')
def _quest_down(g): _quest(g); g.rot180()

@glyph('*')
def _aster(g):
    """Smaller and raised: in text it is a reference mark, not an operator."""
    import math
    cx, cy, r = 300, 548, 158
    for i in range(5):
        t = math.radians(90 + 72 * i)
        g.S(cx, cy, wt=0.82).L(cx + r * math.cos(t), cy + r * math.sin(t))

@glyph('’')
def _rsquo(g): _q9(g)

@glyph('‘')
def _lsquo(g): _q6(g)

@glyph('”')
def _rdquo(g): d = 72 * mono.DS + 44; _q9(g, -d); _q9(g, d)

@glyph('“')
def _ldquo(g): d = 72 * mono.DS + 44; _q6(g, -d); _q6(g, d)

@glyph('–')
def _endash(g): g.bar(70, 530, 310)

@glyph('—')
def _emdash(g): g.bar(-90, 690, 310)

@glyph('…')
def _ellipsis(g): d = w3(236, 236, 292); mono._dot(g, 0, -d); mono._dot(g); mono._dot(g, 0, d)

@glyph('·')
def _middot(g): mono._dot(g, 194)

@glyph('•')
def _bullet(g): mono._blob(g, 198, 158, 402, 362)


# ---------------------------------------------------------------- widths

# widening about the centre, as a multiple of the mono's (P.XS), stems kept at weight
WIDE = {'E': 0.93, 'F': 0.93, 'L': 0.92, 'O': 1.06, 'Q': 1.06, 'C': 1.05, 'G': 1.05, 'D': 1.05, 'H': 1.04, 'N': 1.04,
        'U': 1.03, 'S': 0.97, 's': 0.96, 'v': 0.97, 'x': 0.97, 'y': 0.97, 'z': 0.95, 'k': 0.97,
        'æ': 1.42, 'œ': 1.5, 'Æ': 1.4, 'Œ': 1.42, '-': 0.72, '%': 1.34, '@': 1.22, '#': 0.96,
        '[': 0.7, ']': 0.7, '{': 0.8, '}': 0.8, '/': 0.68, '\\': 0.68}
# glyphs the cell had lightened, given their weight back now they have room: (wt, bwt)
FULL = {'æ': (1.0, 0.94), 'œ': (1.0, 0.94), 'Æ': (1.0, 0.95), 'Œ': (1.0, 0.95), '%': (1.0, 0.92),
        'N': (1.0, 1.0)}
# Extra width at Black. A stem keeps its place as it fattens but a bowl's outer edge does not move, so a round
# letter loses its counter twice as fast as n does; these give it back.
HEAVY = {**dict.fromkeys('oecæœ', 0.09), **dict.fromkeys('OQ', 0.2), **dict.fromkeys('CG', 0.15), **dict.fromkeys('sa', -0.06), 'S': -0.02,
         **dict.fromkeys('0689', 0.22), **dict.fromkeys('2357', 0.14), **dict.fromkeys('14', 0.1), **dict.fromkeys('HNU', 0.05)}
TABULAR = '0123456789+=<>~^'       # set on one width, so columns of figures line up
FIG = 572
SPACE = 250
PSB = {'_': 0, '/': 28, '\\': 28, '(': 52, ')': 52, '[': 70, ']': 70, '{': 44, '}': 44, '|': 84, '-': 52, '*': 44,
       '@': 48, '#': 40, '&': 44, '%': 46, '$': 52, '?': 44, '¿': 44,
       '–': 44, '—': 26, '•': 70, '·': 70, '‘': 44, '’': 44, '“': 46, '”': 46}


def base(ch):
    """The letter an accented one is built on."""
    if ch in mono.STRUCK:
        return mono.STRUCK[ch][0]
    d = unicodedata.decomposition(ch).split()
    return chr(int(d[0], 16)) if len(d) == 2 and not d[0].startswith('<') else ch


SIZE = 1.0       # every glyph is scaled by this about the baseline
CAPY = 1.0       # and capitals and figures by this in height on top of it

def yscale(ch):
    b = base(ch)
    return CAPY if b.isupper() or b.isdigit() else 1.0


def scale(ch):
    b = base(ch)
    return WIDE.get(b, 1.0) * (P.XS if b.isalnum() or b in WIDE else 1.0) * (1 + w3(0, 0, HEAVY.get(b, 0)))


class _Flat(BasePen):
    def __init__(self): super().__init__(None); self.polys, self.cur = [], []
    def _moveTo(self, p): self.cur = [p]
    def _lineTo(self, p): self.cur.append(p)
    def _curveToOne(self, a, b, c):
        p = self.cur[-1]
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            self.cur.append((u ** 3 * p[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t ** 3 * c[0],
                             u ** 3 * p[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t ** 3 * c[1]))
    def _closePath(self): self.polys.append(self.cur); self.cur = []
    _endPath = _closePath


def profile(path, y0, y1, step=10):
    """The leftmost and rightmost ink on each scanline between y0 and y1: [(xmin, xmax) or None]."""
    pen = _Flat(); path.draw(pen)
    rows = []
    y = y0 + step / 2
    while y < y1:
        xs = []
        for poly in pen.polys:
            for a, b in zip(poly, poly[1:] + poly[:1]):
                if (a[1] <= y) != (b[1] <= y):
                    xs.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
        rows.append((min(xs), max(xs)) if xs else None)
        y += step
    return rows


DEPTH = 110      # how far into a glyph's side the white still counts as part of the space beside it
OPEN = 0.70      # how much of that white is taken off the sidebearing


SB = (73, 56, 46)      # the sidebearing of a straight stem at Regular, Bold and Black

def _stem(ch):
    """The sidebearing of a straight stem."""
    return w3(*SB) + (16 if ch.isupper() else 0)


def metrics(ch, path):
    """(dx, advance): how far to move the drawing, and the width to set it on. Letters are spaced by the shape of
    each side: a straight stem gets the full sidebearing, and the more a side falls away from its extreme (rounds,
    diagonals, the arm of r, the bar of T) the closer its neighbours come."""
    if ch == ' ':
        return 0, SPACE
    if ch in TABULAR:
        fig = w3(FIG, FIG, FIG + 112)
        return (fig - P.W) / 2, fig
    x0, _, x1, _ = path.bounds
    if not ch.isalpha():
        sb = PSB.get(ch, 58) + w3(0, 0, 8)
        return sb - x0, x1 - x0 + 2 * sb
    stem = _stem(ch)
    rows = profile(path, 0, CAP if ch.isupper() else XH)
    n = len(rows)
    lw = sum(min(DEPTH, r[0] - x0) if r else DEPTH for r in rows) / n
    rw = sum(min(DEPTH, x1 - r[1]) if r else DEPTH for r in rows) / n
    lsb, rsb = max(22, stem - OPEN * lw), max(22, stem - OPEN * rw)
    return lsb - x0, x1 - x0 + lsb + rsb


# ---------------------------------------------------------------- kerning

KY0, KY1, KSTEP = -240, 960, 10
REACH = 300      # the widest gap a row can count for
PULL = 0.50      # how much of a pair's extra white is taken out
NOKERN = set(TABULAR + ' _|')
STEMMED = 'bhiklmnpru\u0131'     # after r or f these are never pulled in: rn must not read as m


def _group(ch, glyphs):
    """Letters kern with their base, unless a mark can get in the way: accented lowercase is kerned apart from
    its base, and so is any letter whose mark reaches past the base's sides (by how far)."""
    b = base(ch)
    if ch == b:
        return b, None
    (x0, _, x1, _), (b0, _, b1, _) = glyphs[ch][0].bounds, glyphs[b][0].bounds
    return b, (b.islower(), round(max(0, b0 - x0) / 12), round(max(0, x1 - b1) / 12))


def _dilate(col, pick, r=2):
    """Each row takes the furthest-out ink of the rows within r of it."""
    out = []
    for i in range(len(col)):
        near = [v for v in col[max(0, i - r):i + r + 1] if v is not None]
        out.append(pick(near) if near else None)
    return out


def kern_groups(glyphs):
    """{group: [chars]} for every glyph that kerns."""
    groups = {}
    for ch in glyphs:
        if base(ch) not in NOKERN:
            groups.setdefault(_group(ch, glyphs), []).append(ch)
    return groups


def kerning(glyphs, groups=None, only=None):
    """Class kerning from the outlines: {(left group, right group): value}, the groups being kern_groups'.
    only limits it to those pairs and keeps their small values too, so several weights can share one set.
    The sidebearings space each letter as if its neighbour were a stem. A pair is kerned when its two sides fit
    into one another (T over o, A beside V, a full stop under r) and so leave more white than a pair of stems:
    part of the extra is taken out, never closer than a minimum clearance. Pairs that would touch are opened."""
    groups = groups or kern_groups(glyphs)
    left, right = {}, {}
    for key, members in groups.items():
        rs, ls = [], []
        for ch in members:
            path, dx, adv = glyphs[ch]
            rows = profile(path, KY0, KY1, KSTEP)
            rs.append([adv - dx - r[1] if r else None for r in rows])      # white right of the ink, to the advance
            ls.append([r[0] + dx if r else None for r in rows])           # white left of it
        merge = lambda cols: [min((v for v in vs if v is not None), default=None) for vs in zip(*cols)]
        left[key], right[key] = merge(rs), merge(ls)
    normal = 2 * w3(*SB) + 26
    clear = w3(26, 20, 22)
    ldil = {k: _dilate(v, min) for k, v in left.items()}
    rdil = {k: _dilate(v, min) for k, v in right.items()}
    pairs = {}
    for a, b in (only if only is not None else ((a, b) for a in groups for b in groups)):
        if True:
            gaps = [min(REACH, x + y) for x, y in zip(left[a], right[b]) if x is not None and y is not None]
            if not gaps:
                if only is not None:
                    pairs[a, b] = 0
                continue
            k = min(0, -PULL * (sum(gaps) / len(gaps) - normal))
            if not (a[0].isalpha() or b[0].isalpha()) or (a[0] in 'rf' and b[0] in STEMMED):
                k = 0      # these are only ever opened (so is punctuation against punctuation)
            tight = min(x + y for x, y in zip(ldil[a], rdil[b]) if x is not None and y is not None)
            k = max(min(0, max(k, -120, clear + 30 - tight)), clear - tight)
            if abs(k) >= 10 or only is not None:
                pairs[a, b] = round(k)
    return pairs


@contextlib.contextmanager
def active():
    """Swap the sans drawings and mark positions into the mono's tables while a sans is being built."""
    tables = (mono.GLYPHS, mono.TOPX, mono.CEDX, mono.TICK, mono.STRUCK, mono.SHIFT, mono.ITALIC)
    saved = [dict(t) for t in tables]
    mono.GLYPHS.update(DRAWN)
    for ch, (wt, bwt) in FULL.items():
        fn, _, k, _ = mono.GLYPHS[ch]
        mono.GLYPHS[ch] = (fn, wt, k, bwt)
    mono.TOPX.update({'l': 300, 'ı': 300, 'ȷ': 300, 'J': 414})
    mono.CEDX.update({'t': 378, 'l': 366})
    tick = lambda stem: stem + 0.92 * P.V + 50       # clear of the stem at every weight
    mono.TICK.update({'d': (tick(mono.XR), (600, 760)), 't': (tick(300), (620, 790)), 'l': (tick(300), (590, 760)),
                      'L': (tick(162), (540, 712))})
    mono.STRUCK['ł'] = ('l', mono._m_lslash, 300, (300, 470))
    mono.SHIFT.clear()
    mono.ITALIC.clear(); mono.ITALIC.update(ITALIC)
    try:
        yield
    finally:
        for t, s in zip(tables, saved):
            t.clear(); t.update(s)


def chars():
    return sorted(set(mono.GLYPHS) - set(mono.ALT) - set(ITALIC.values()) - set(mono.NAMES))
