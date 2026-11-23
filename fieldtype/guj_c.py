"""Gujarati: independent vowels and digits."""
from . import mono
from .mono import top, bot, lft, rgt, tb, bw, BIG
from .gujarati import letter, GH, GX, OV, gt, gtf, knot, hooktop


def _three(g, x=0):
    """The figure-three shape shared by digit 3, u, uu and om: two bowls open to the left, meeting in a bar."""
    g.S(x + 180, 310).L(x + 250, 310).A(x + 376, 452, 'h').A(x + 236, gt(), 'v').A(x + 90, 440, 'h', t=0.6)
    g.S(x + 180, 310).L(x + 250, 310).A(x + 400, 168, 'h').A(x + 240, mono.B, 'v').A(x + 76, 176, 'h', t=0.6)

@letter('અ')      # a
def _gu_a(g):
    g.S(84, 310).L(226, 310).A(340, 450, 'h').A(220, gt(), 'v').A(84, 440, 'h', t=0.62)
    e = bw(0, 40)      # the heavier it gets, the further the right half stands off the bowls
    g.S(200, 310).A(126, 190, 'h').A(300 + e / 2, mono.B, 'v').A(480 + e, 190, 'h').L(480 + e, 470)
    g.bar(480 + e, 740 + e, 300); g.stem(740 + e, 0, GH)

def _i_body(g):
    g.S(270, 310).L(200, 310).A(108, 448, 'h').A(206, gt(), 'v').A(330, 440, 'h', t=0.52)
    return g.S(270, 310).L(200, 310).A(104, 170, 'h').A(288, mono.B, 'v').A(470, 180, 'h')

@letter('ઇ')      # i
def _gu_i(g):
    _i_body(g).L(470, 520).C((470, 600), (500, 650), (556, 676))

@letter('ઈ')      # ii
def _gu_ii(g):
    _i_body(g).L(470, 640).A(572, 800 - mono.HH, 'v').A(680, 670, 'h', t=0.66)

def _u_inner(g, x):
    g.S(x, 505).L(x + 80, 505).A(x + 190, 405, 'h').A(x + 80, 300, 'v').L(x, 300)

@letter('ઉ')      # u
def _gu_u(g):
    _u_inner(g, 300)
    g.S(300, 300).L(390, 300).A(530, 170, 'h').A(330, mono.B, 'v').A(104, 380, 'h').A(350, 780 - mono.HH, 'v').A(620, 600, 'h', t=0.6)

@letter('ઊ')      # uu
def _gu_uu(g):
    _u_inner(g, 330)
    g.S(330, 300).L(420, 300).A(560, 170, 'h').A(360, mono.B, 'v').A(104, 380, 'h').A(420, 790 - mono.HH, 'v').A(740, 420, 'h').L(740, 0)

@letter('ઋ')      # vocalic r
def _gu_vr(g):
    g.S(70, 392).A(196, 504, 'v').C((290, 500), (330, 400), (370, 310))
    g.line(110, 100, 740, 520, ext=0)
    g.S(600, 400).C((700, 420), (800, 320), (800, 200)).A(700, 110, 'v').L(630, 110)
    g.stem(480, 0, GH)

@letter('ૐ')      # om
def _gu_om(g):
    _three(g)
    g.S(300, 310).C((450, 310), (420, 95), (556, 95)).C((686, 95), (750, 432), (900, 432)).A(1030, 262, 'h').A(900, 92, 'v').C((820, 92), (782, 170), (746, 250))
    g.S(450, 690).A(610, 580, 'v').A(770, 690, 'h'); mono._blob(g, 558, 698, 662, 802)

@letter('૦')      # digit 0
def _gu_0(g):
    g.ring(80, -OV, 480, GH + OV)

@letter('૧')      # digit 1
def _gu_1(g):
    g.ring(80, 220, 440, GH + OV)
    x = 440 - mono.P.V / 2
    g.S(x, 410).L(x, 110).A(x + 92, mono.BF, 'v')

@letter('૨')      # digit 2
def _gu_2(g):
    g.S(140, 300).L(320, 300).A(450, 446, 'h').A(306, gt(), 'v').A(160, 440, 'h', t=0.6); knot(g, 140, 268)
    g.S(300, 300).A(215, 168, 'h').A(350, mono.B, 'v').A(490, 100, 'h', t=0.6)

@letter('૩')      # digit 3
def _gu_3(g):
    _three(g)

@letter('૪')      # digit 4
def _gu_4(g):
    s = g.S(80, GH).L(250, 400).C((330, 306), (410, 240), (410, 140)).A(250, mono.B, 'v').A(90, 140, 'h').C((90, 240), (170, 306), (250, 400)).L(420, GH).extend(60, 60)
    top(s, GH)

@letter('૫')      # digit 5
def _gu_5(g):
    hooktop(g, 140).L(140, 290).A(270, 170, 'v').A(400, 300, 'h')
    g.S(400, GH).L(400, 100).A(490, mono.BF, 'v')

@letter('૬')      # digit 6
def _gu_6(g):
    g.S(400, gtf()).L(250, gtf()).A(110, 440, 'h').A(250, 310, 'v').L(360, 310)
    g.S(250, 310).A(100, 200, 'h').C((100, 60), (420, 130), (420, 0)).L(420, -40)

@letter('૭')      # digit 7
def _gu_7(g):
    s = g.S(84, GH - 10).C((100, 300), (160, mono.B), (340, mono.B)).A(544, 300, 'h').A(404, gt(), 'v').A(272, 446, 'h').A(352, 322, 'v').L(410, 322).extend(40, 0)
    top(s, GH)

@letter('૮')      # digit 8
def _gu_8(g):
    s = g.S(372, GH).L(170, 330).C((110, 250), (90, 210), (90, 160)).A(240, mono.B, 'v').A(420, 120, 'h', t=0.62).extend(60, 0)
    top(s, GH)

@letter('૯')      # digit 9
def _gu_9(g):
    g.S(390, gtf()).L(300, gtf()).A(122, 300, 'h').A(300, mono.BF, 'v').L(390, mono.BF)
    g.bar(290, 470, 300)
