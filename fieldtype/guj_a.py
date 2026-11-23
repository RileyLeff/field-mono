"""Gujarati: consonants, first half."""
from . import mono
from .mono import top, bot, lft, rgt, tb, bw, BIG
from .gujarati import letter, GH, GX, OV, gt, gtf, knot, hooktop


@letter('ખ', half=True)      # kha
def _gu_kha(g, half=False):
    hooktop(g, 146).L(146, 270).A(266, 148, 'v').A(386, 270, 'h').L(386, 480)
    g.bar(386, 596, 290)
    if not half: g.stem(596, 0, GH)

@letter('ઘ', half=True)      # gha
def _gu_gha(g, half=False):
    g.S(356, gt() - 92).A(244, gt(), 'v').A(118, 454, 'h').A(240, 338, 'v').L(296, 338)
    g.S(240, 338).A(112, 220, 'h').A(300, 108, 'v').A(520, 230, 'h')
    if not half: g.stem(520, 0, GH)

@letter('ઙ')      # nga
def _gu_nga(g):
    g.S(400, gt() - 92).A(254, gt(), 'v').A(106, 446, 'h').C((106, 316), (404, 290), (404, 154)).A(254, mono.B, 'v').A(96, mono.B + 92, 'h')
    mono._blob(g, 452, 326, 556, 430)

@letter('ચ', half=True)      # ca
def _gu_ca(g, half=False):
    g.S(124, gtf()).L(226, gtf()).A(344, 452, 'h').A(236, 334, 'v').L(100, 334)
    g.S(100, 420).L(100, 300).A(304, 108, 'v').A(530, 250, 'h')
    if not half: g.stem(530, 0, GH)

@letter('છ')      # cha
def _gu_cha(g):
    g.S(288, gt() - 84).A(214, gt(), 'v').A(112, 458, 'h').A(214, 340, 'v').L(262, 340)
    g.S(214, 340).A(112, 200, 'h').A(330, mono.B, 'v').A(660, 300, 'h').A(545, gt(), 'v').A(430, 460, 'h').A(535, 340, 'v').L(660, 340)

@letter('જ')      # ja
def _gu_ja(g):
    g.S(150, 366).C((112, 396), (96, 440), (96, 480)).A(190, gt(), 'v').C((330, gt()), (520, 360), (520, 180)).A(368, mono.B, 'v').A(216, 170, 'h').C((216, 270), (290, 330), (350, 390)).L(610, 662).cut(360, GH, BIG, BIG)

@letter('ઝ')      # jha
def _gu_jha(g):
    g.S(96, gt() - 92).A(200, gt(), 'v').A(340, 400, 'h').A(206, 204, 'v').A(84, 300, 'h')
    g.S(330, 420).L(470, 420).A(650, 220, 'h').A(500, mono.B, 'v').A(376, mono.B + 88, 'h')
    tb(g.line(460, 400, 620, 600), GH, 420 - mono.P.H / 2)

@letter('ઞ', half=True)      # nya
def _gu_nya(g, half=False):
    g.S(96, gt() - 92).A(200, gt(), 'v').A(328, 400, 'h').A(206, 204, 'v').A(84, 300, 'h')
    g.bar(328, 544, 412)
    if not half: g.stem(544, 0, GH)

@letter('ઠ')      # ttha
def _gu_ttha(g):
    g.S(446, gt() - 92).A(296, gt(), 'v').A(140, 452, 'h').C((140, 330), (540, 300), (540, 150)).A(316, mono.B, 'v').A(110, 170, 'h').A(300, 322, 'v')

@letter('ઢ')      # ddha
def _gu_ddha(g):
    g.S(336, gt()).A(440, gt() - 80, 'h').C((440, 430), (110, 400), (110, 200)).A(320, mono.B, 'v').A(540, 190, 'h').A(430, 330, 'v').L(bw(376, 436), 330)

@letter('ણ', half=True)      # nna
def _gu_nna(g, half=False):
    g.S(122, GH).L(122, 190).A(310, mono.B, 'v').A(522, mono.B + 92, 'h')
    g.S(276, gtf()).L(336, gtf()).A(500, 392, 'h').A(336, 222, 'v').L(276, 222)
    if not half: g.stem(690, 0, GH)

@letter('થ', half=True)      # tha
def _gu_tha(g, half=False):
    g.S(108, 456).A(214, gt(), 'v').A(320, 474, 'h').C((320, 370), (116, 390), (116, 260)).A(300, 108, 'v').A(530, 250, 'h')
    if not half: g.stem(530, 0, GH)
