"""Gujarati: consonants, second half."""
from . import mono
from .mono import top, bot, lft, rgt, tb, bw, BIG
from .gujarati import letter, GH, GX, OV, gt, gtf, knot, hooktop


def _hook(g, x0=110, x1=360, y=300, tail=70):
    """The top of ra: a hook that opens to the left and closes on a flat bar at y, which runs out to x = tail."""
    xm = (x0 + x1) / 2
    return g.S(x0, gt() - 88).A(xm, gt(), 'v').A(x1, (gt() + y) / 2, 'h').A(xm, y, 'v').L(tail, y)

@letter('દ')      # da
def _gu_da(g):
    g.S(396, gt() - 88).A(250, gt(), 'v').A(96, 440, 'h').A(236, 300, 'v').L(350, 300)
    g.S(240, 300).A(92, 160, 'h').A(270, mono.B, 'v').A(446, mono.B + 92, 'h')

@letter('ધ', half=True)      # dha
def _gu_dha(g, half=False):
    X = 500
    g.S(290, 646).C((200, 590), (100, 540), (100, 456)).A(226, 340, 'v').L(310, 340)
    g.S(230, 340).A(100, 214, 'h').A(280, 88, 'v').A(X, 250, 'h')
    if not half: g.stem(X, 0, GH)

@letter('ફ')      # pha
def _gu_pha(g):
    g.S(448, gt() - 88).A(320, gt(), 'v').A(196, 460, 'h').C((196, 344), (468, 320), (468, 176)).A(300, mono.B, 'v').A(124, mono.B + 92, 'h')
    g.line(60, 250, 530, 350, ext=0)
    g.line(236, 30, 404, -104, ext=0)

@letter('બ', half=True)      # ba
def _gu_ba(g, half=False):
    X = 620
    g.S(450, gt() - 88).A(280, gt(), 'v').A(96, 340, 'h').A(256, 112, 'v').A(410, 260, 'h').L(410, 400)
    g.bar(410, X, 330)
    if not half: g.stem(X, 0, GH)

@letter('ભ', half=True)      # bha
def _gu_bha(g, half=False):
    X = 650
    g.S(340, 300).L(340, 440).A(216, gt(), 'v').A(86, 300, 'h').A(270, mono.BF, 'v').L(400, mono.BF)
    g.bar(340, X, 320); knot(g, 328, 288)
    if not half: g.stem(X, 0, GH)

@letter('ય', half=True)      # ya
def _gu_ya(g, half=False):
    X = 520
    _hook(g, 112, 328, 300, 76)
    g.S(210, 300).A(130, 200, 'h').A(290, 88, 'v').A(X, 250, 'h')
    if not half: g.stem(X, 0, GH)

@letter('લ', half=True)      # la
def _gu_la(g, half=False):
    X = 520
    g.S(370, gtf()).L(290, gtf()).A(86, 300, 'h').A(290, mono.BF, 'v').L(370, mono.BF)
    g.bar(270, X, 310)
    if not half: g.stem(X, 0, GH)

@letter('ળ')      # lla
def _gu_lla(g):
    g.S(214, 580).C((140, 500), (96, 390), (96, 290)).A(236, 120, 'v').A(374, 280, 'h').L(374, 440).A(500, gt(), 'v').A(626, 440, 'h').L(626, 0)

@letter('શ', half=True)      # sha
def _gu_sha(g, half=False):
    g.S(108, 410).L(108, 470).A(240, gt(), 'v').A(376, 430, 'h').A(240, 300, 'v').L(60, 300)
    g.S(220, 300).A(116, 170, 'h').A(270, mono.B, 'v').A(404, mono.B + 88, 'h')
    if not half: g.stem(580, 0, GH)

@letter('ષ', half=True)      # ssa
def _gu_ssa(g, half=False):
    hooktop(g, 140).L(140, 330).A(300, 190, 'v').A(GX, 340, 'h')
    tb(lft(rgt(g.line(176, 556, GX, bw(294, 276), ext=(160, 60)), GX), 96), GH, 0)
    if not half: g.stem(GX, 0, GH)

@letter('સ', half=True)      # sa
def _gu_sa(g, half=False):
    X = 570
    _hook(g, 112, 360, 310, 70)
    g.bar(236, X, 310)
    g.S(220, 310).A(116, 170, 'h').A(270, mono.B, 'v').A(404, mono.B + 88, 'h')
    if not half: g.stem(X, 0, GH)

@letter('હ')      # ha
def _gu_ha(g):
    lft(tb(g.line(440, 600, 276, 470, ext=120), GH, 470 - mono.HH), 236)
    g.S(236, 470).L(340, 470).A(452, 374, 'h').A(340, 278, 'v').L(bw(214, 240), 278)
    g.S(104, 410).A(330, mono.B, 'v').A(548, mono.B + 110, 'h')
