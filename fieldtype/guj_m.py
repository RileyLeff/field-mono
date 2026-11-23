"""Gujarati vowel signs, other signs and the conjuncts that have shapes of their own.

Signs are drawn about x = 0, which is the stem they belong to: the stem of the consonant for the ones that sit
above or below it, their own stem for the ones that stand beside it. Kinds: 'above' and 'below' take no width and
are placed on the consonant by the font; 'post' and 'pre' are set after or before it like letters."""
from . import mono
from .mono import bw
from .gujarati import GH, gt, gtf

SIGNS = {}        # char or name -> (function, kind)
CONJ = {}         # name -> function(g, half=False): conjuncts drawn whole, all ending in a stem
MW = 0.9          # signs are a little lighter than the letters


def sign(key, kind):
    def deco(fn):
        SIGNS[key] = (fn, kind)
        return fn
    return deco


def _dot(g, x, y):
    r = bw(46, 60)
    g.blob(x - r, y - r, x + r, y + r)

def _flag_y(): return 748 - mono.HH * MW


# ---------------------------------------------------------------- beside the consonant

@sign('ા', 'post')
def _aa(g, x=0):
    g.stem(x, 0, GH)

@sign('ી', 'post')
def _ii(g, x=0):
    y = _flag_y()
    g.S(x, 0).L(x, y - 110).A(x - 110, y, 'v').L(x - 230, y).A(x - 340, y - 110, 'h').L(x - 340, 610)

@sign('િ', 'pre')
def _i(g, x=0):
    y = _flag_y()
    g.S(x, 0).L(x, y - 110).A(x + 110, y, 'v').L(x + 230, y).A(x + 340, y - 110, 'h').L(x + 340, 610)

@sign('ઃ', 'post')
def _visarga(g, x=0):
    _dot(g, x, 110); _dot(g, x, 400)

@sign('।', 'post')
def _danda(g, x=0):
    g.stem(x, 0, GH)

@sign('॥', 'post')
def _ddanda(g, x=0):
    g.stem(x, 0, GH); g.stem(x + mono.P.V + 90, 0, GH)


# ---------------------------------------------------------------- above

@sign('ે', 'above')
def _e(g, x=0):
    g.line(x - 150, 792, x - 30, 650, ext=0)

@sign('ૈ', 'above')
def _ai(g, x=0):
    _e(g, x); _e(g, x - bw(128, 168))

@sign('ૅ', 'above')
def _candra(g, x=0, y=0):
    g.S(x - 150, 772 + y).A(x - 40, 678 + y, 'v').A(x + 70, 772 + y, 'h')

@sign('ં', 'above')
def _anusvara(g, x=0):
    _dot(g, x, 716)

@sign('ઁ', 'above')
def _candrabindu(g, x=0):
    g.S(x - 110, 742).A(x, 672, 'v').A(x + 110, 742, 'h'); _dot(g, x, 806)

@sign('reph', 'above')
def _reph(g, x=0):
    g.S(x + 74, 778).L(x + 12, 778).A(x - 56, 714, 'h').A(x + 12, 650, 'v')

@sign('ો', 'post')
def _o(g, x=0):
    _aa(g, x); _e(g, x)

@sign('ૌ', 'post')
def _au(g, x=0):
    _aa(g, x); _ai(g, x)

@sign('ૉ', 'post')
def _candra_o(g, x=0):
    _aa(g, x); _candra(g, x)


# ---------------------------------------------------------------- below

@sign('ુ', 'below')
def _u(g, x=0):
    g.S(x, 30).L(x, -96).A(x - 96, -192, 'v').A(x - 192, -96, 'h').L(x - 192, -56)

@sign('ૂ', 'below')
def _uu(g, x=0):
    g.S(x, 30).L(x, -6).A(x - 84, -84, 'v').A(x - 168, -162, 'h').L(x - 168, -196)
    g.line(x - 40, -84, x + 76, -200, ext=0)

@sign('ૃ', 'below')
def _vr(g, x=0):
    g.S(x, 30).L(x, -4).A(x - 70, -66, 'v').A(x - 140, -134, 'h').A(x - 70, -202, 'v').L(x + 70, -202)

@sign('્', 'below')
def _virama(g, x=0):
    g.line(x - 6, -52, x + 66, -172, ext=0)

@sign('઼', 'below')
def _nukta(g, x=0):
    _dot(g, x - 170, -110)


# ---------------------------------------------------------------- ra after a consonant

def rakar(g, x):
    """On a stem: a stroke falling away to the left from low on it."""
    g.line(x, 196, x - 178, 18, ext=0)

def rakar_tick(g, x):
    """Under a letter with no stem: a short stroke off its foot."""
    g.line(x + 20, 40, x - 120, -120, ext=0)

def rakar_caret(g, x):
    """Under the round letters: a small roof."""
    g.line(x - 84, -196, x, -84, ext=(0, 20)); g.line(x + 84, -196, x, -84, ext=(0, 20))

CARET = 'ટઠડઢછ'


# ---------------------------------------------------------------- conjuncts with their own shapes

def conj(name):
    def deco(fn):
        CONJ[name] = fn
        return fn
    return deco

@conj('k_ssa')      # ક્ષ
def _k_ssa(g, half=False):
    x = bw(600, 650)
    g.ring(70, 236, bw(400, 440), GH + mono.OV)
    g.bar(360, x, 330)
    g.line(bw(310, 340), 262, bw(420, 462), -30, ext=0)
    if not half: g.stem(x, 0, GH)

@conj('j_nya')      # જ્ઞ
def _j_nya(g, half=False):
    x, r = bw(600, 650), bw(410, 450)
    g.S(100, gt() - 88).A(250, gt(), 'v').A(r, 458, 'h').A(270, 318, 'v').L(76, 318)
    g.bar(250, x, 318)
    g.S(300, 318).A(r + 12, 200, 'h').A(300, mono.BF + 10, 'v').L(160, mono.BF + 10)
    if not half: g.stem(x, 0, GH)

@conj('t_ra')       # ત્ર
def _t_ra(g, half=False):
    g.line(110, 452, 500, 300, ext=0); g.line(330, 360, 140, 26, ext=0)
    if not half: g.stem(500, 0, GH)

@conj('sh_ra')      # શ્ર
def _sh_ra(g, half=False):
    x = bw(566, 620)
    g.ring(150, bw(366, 330), bw(420, 476), GH + mono.OV, wt=0.86)
    g.bar(80, x, bw(318, 286))
    g.line(300, 400, 130, 20, ext=0)
    if not half: g.stem(x, 0, GH)
