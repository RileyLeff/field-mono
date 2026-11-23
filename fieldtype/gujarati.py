"""Gujarati for the proportional Field families.

No headline: letters stand GH tall, between the Latin x-height and capitals, and most hang off a full-height stem
on the right. Built from the same strokes and the same squareness as the Latin. Each letter is drawn at its own
natural width, starting near x = 80; the build measures it and adds the sidebearings.

Drawing functions take a Glyph (fieldtype/engine.py). Stroke weights follow the current weight (mono.P.V vertical,
mono.P.H horizontal); centrelines that sit half a stroke inside an edge must be computed when the function runs
(gt(), gtf(), mono.B, mono.BF, mono.HH), never at import time, because they move with the weight."""
from . import mono
from .mono import top, bot, lft, rgt, tb, bw, BIG

LETTERS = {}       # char -> drawing function
HALF = set()       # letters whose function takes half=True and then leaves off the right-hand stem


def letter(chars, half=False):
    """half=True marks a letter that ends in the full-height stem on the right. Its function is fn(g, half=False):
    called with half=True it must draw everything but that stem, which is the form the letter takes when it
    joins the next consonant."""
    def deco(fn):
        for ch in chars:
            LETTERS[ch] = fn
            if half:
                HALF.add(ch)
        return fn
    return deco


GH = 600           # letter height
GX = 470           # the right-hand stem of the narrower letters
OV = mono.OV

def gt(): return GH + OV - mono.HH             # centreline of a round top
def gtf(): return GH - mono.HH                 # and of a flat one

def knot(g, x, y):
    """The filled knot that ends a stroke on the left."""
    g.blob(x - 62, y - 92, x + 58, y + 62, k=0.7)

def hooktop(g, x):
    """A stem that starts with a short flag to the left."""
    return g.S(x - 62, gtf()).L(x - 44, gtf()).A(x, gtf() - 44, 'h')

@letter('\u0a97', half=True)      # ga
def _gu_ga(g, half=False):
    g.S(92, 528).A(212, gt(), 'v').A(350, 386, 'h').A(212, 204, 'v').A(84, 304, 'h')
    if not half: g.stem(GX + bw(8, 48), 0, GH)

@letter('\u0aae', half=True)      # ma
def _gu_ma(g, half=False):
    hooktop(g, 140).L(140, 290); g.bar(140, GX, 290); knot(g, 128, 258)
    if not half: g.stem(GX, 0, GH)

@letter('\u0aa8', half=True)      # na
def _gu_na(g, half=False):
    g.bar(150, GX, 330); knot(g, 140, 300)
    if not half: g.stem(GX, 0, GH)

@letter('\u0aaa', half=True)      # pa
def _gu_pa(g, half=False):
    hooktop(g, 140).L(140, 330).A(300, 190, 'v').A(GX, 340, 'h')
    if not half: g.stem(GX, 0, GH)

@letter('\u0ab0')      # ra
def _gu_ra(g):
    g.S(118, 500).A(268, gt(), 'v').A(424, 444, 'h').A(280, 300, 'v').L(96, 300)
    g.S(250, 300).A(136, 168, 'h').A(296, mono.B, 'v').A(458, 100, 'h')

@letter('\u0ab5', half=True)      # va
def _gu_va(g, half=False):
    g.S(GX, gtf()).L(288, gtf()).A(104, 378, 'h').A(288, 182, 'v').A(GX, 256, 'h')
    if not half: g.stem(GX, 0, GH)

@letter('\u0a9f')      # tta
def _gu_tta(g):
    g.S(104, 500).A(262, gt(), 'v').A(420, 452, 'h').C((420, 330), (100, 286), (100, 152)).A(268, mono.B, 'v').A(446, 92, 'h')

@letter('\u0aa1')      # dda
def _gu_dda(g):
    g.S(448, 500).A(276, gt(), 'v').A(106, 446, 'h').C((106, 316), (452, 290), (452, 154)).A(276, mono.B, 'v').A(96, 96, 'h')

@letter('\u0a95')      # ka
def _gu_ka(g):
    _gu_dda(g); g.line(70, 250, 530, 340, ext=0)

@letter('\u0aa4', half=True)      # ta
def _gu_ta(g, half=False):
    g.S(GX, 440).L(290, 440).A(110, 240, 'h').A(290, mono.BF, 'v').L(352, mono.BF)
    if not half: g.stem(GX, 0, GH)


from . import guj_a, guj_b, guj_c, guj_m      # the rest of the letters and the signs, registered on import
