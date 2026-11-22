"""Build Field Mono into build/FieldMono-Regular.otf."""
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.agl import UV2AGL
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fieldtype import mono

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build')


def _draw(ch, pen, xscale):
    """Draw one glyph. xscale widens letters and figures about the cell centre, keeping stems at their weight."""
    P = mono.P
    path = mono.build_glyph(ch).path()
    if xscale == 1.0 or not mono.ALT.get(ch, ch).isalnum():
        return path.draw(pen)
    bp = BoundsPen(None); path.draw(bp)
    s = min(xscale, max(1.0, 268 / max(300 - bp.bounds[0], bp.bounds[2] - 300)))   # the clamp only limits widening
    if s == 1.0:
        return path.draw(pen)
    v = P.V
    P.V = v / s
    try:
        mono.build_glyph(ch).path().draw(TransformPen(pen, (s, 0, 0, 1, 300 * (1 - s), 0)))
    finally:
        P.V = v


def build(family='Field Mono', style='Regular', xscale=None, K=None, KC=None, swap=None, advance=None, hook=None, weight=None):
    """xscale / K / KC build exploratory variants (wider bowls, squarer curves) without touching the drawings.
    swap maps characters to the candidate glyphs drawn in their place. advance sets a different cell width, with
    every glyph kept centred in it. hook sets the corner radius of the folded terminals of g, j, f, t, l.
    The style name picks the weight (mono.WEIGHTS); weight overrides it with (V, H, XS)."""
    P = mono.P
    mono.set_weight(*(weight or mono.weight(mono.WEIGHTS.get(style, 400))))
    xscale = P.XS if xscale is None else xscale
    saved = (P.K, P.KC, P.HOOK)
    P.K, P.KC, P.HOOK = K or P.K, KC or P.KC, hook or P.HOOK
    P.KMIN = min(P.K, P.KC) if (K or KC) else 0
    try:
        return _build(family, style, xscale, swap or {}, advance or P.ADV)
    finally:
        P.K, P.KC, P.HOOK = saved; P.KMIN = 0; mono.set_weight(*mono.REG)


def _build(family, style, xscale, swap, adv):
    P = mono.P
    dx = (adv - P.W) / 2
    wght = mono.WEIGHTS.get(style, 400); bold = wght == 700
    names, cmap, charstrings = ['.notdef'], {}, {}
    pen = T2CharStringPen(adv, None)
    for c in ([(60, 0), (540, 0), (540, 700), (60, 700)], [(120, 60), (120, 640), (480, 640), (480, 60)]):
        c = [(x + dx, y) for x, y in c]
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    charstrings['.notdef'] = pen.getCharString()
    for ch in sorted(mono.GLYPHS):
        name = UV2AGL.get(ord(ch), 'uni%04X' % ord(ch)) if ord(ch) < 0xE000 else 'uni%04X' % ord(ch)
        pen = T2CharStringPen(adv, None, roundTolerance=0.5)
        _draw(swap.get(ch, ch), TransformPen(pen, (1, 0, 0, 1, dx, 0)) if dx else pen, xscale)
        charstrings[name] = pen.getCharString()
        names.append(name); cmap[ord(ch)] = name
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    ps = family.replace(' ', '') + '-' + style
    fb.setupCFF(ps, {'FullName': family + ' ' + style, 'FamilyName': family, 'Weight': style}, charstrings, {})
    fb.setupHorizontalMetrics({n: (adv, 0) for n in names})
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    fb.setupNameTable({'familyName': family, 'styleName': style, 'psName': ps, 'fullName': family + ' ' + style})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=260,
                sxHeight=P.XH, sCapHeight=P.CAP, xAvgCharWidth=round(adv),
                usWeightClass=wght, fsSelection=0x20 if bold else 0x40 if wght == 400 else 0)
    fb.font['head'].macStyle = 1 if bold else 0
    fb.setupPost(isFixedPitch=1, underlinePosition=-120, underlineThickness=round(P.H))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, ps + '.otf')
    fb.save(path)
    return path


if __name__ == '__main__':
    for style in mono.WEIGHTS:
        print(build(style=style))
