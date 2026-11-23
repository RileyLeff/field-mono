"""Build Field Mono into build/FieldMono-Regular.otf."""
import math
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.agl import UV2AGL
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fieldtype import mono

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build')


def glyph_name(ch):
    if ch in mono.NAMES:
        return mono.NAMES[ch]
    return UV2AGL.get(ord(ch), 'uni%04X' % ord(ch)) if ord(ch) < 0xE000 else 'uni%04X' % ord(ch)


def _draw(ch, pen, xscale, slant=0):
    """Draw one glyph. xscale widens letters and figures about the cell centre, keeping stems at their weight.
    slant (the tangent of the italic angle) is applied to the skeleton, not the outline, so the engine can keep
    curves round and strokes even."""
    P = mono.P
    if xscale == 1.0 or not mono.ALT.get(ch, ch).isalnum():
        s = 1.0
    else:
        bp = BoundsPen(None); mono.build_glyph(ch).path().draw(bp)      # measured upright
        s = min(xscale, max(1.0, 268 / max(300 - bp.bounds[0], bp.bounds[2] - 300)))   # the clamp only limits widening
    v = P.V
    P.V, P.SL = v / s, slant / s      # the widening scales the slant with it, so draw that much less
    try:
        path = mono.build_glyph(ch).path()
        path.draw(pen if s == 1.0 else TransformPen(pen, (s, 0, 0, 1, 300 * (1 - s), 0)))
    finally:
        P.V, P.SL = v, 0


def build(family='Field Mono', style='Regular', xscale=None, K=None, KC=None, swap=None, advance=None, weight=None,
          italic=False):
    """xscale / K / KC build exploratory variants (wider bowls, squarer curves) without touching the drawings.
    swap maps characters to the candidate glyphs drawn in their place. advance sets a different cell width, with
    every glyph kept centred in it.
    The style name picks the weight (mono.WEIGHTS); weight overrides it with (V, H, XS).
    italic slants the outlines by mono.SLANT degrees and swaps in the italic letterforms (mono.ITALIC)."""
    P = mono.P
    mono.set_weight(*(weight or mono.weight(mono.WEIGHTS.get(style, 400))))
    xscale = P.XS if xscale is None else xscale
    saved = (P.K, P.KC)
    P.K, P.KC = K or P.K, KC or P.KC
    P.KMIN = min(P.K, P.KC) if (K or KC) else 0
    mono.ITAL = italic
    try:
        swap = {**(mono.ITALIC if italic else {}), **(swap or {})}
        return _build(family, style, xscale, swap, advance or P.ADV, italic)
    finally:
        P.K, P.KC = saved; P.KMIN = 0; mono.ITAL = False; mono.set_weight(*mono.REG)


def _build(family, style, xscale, swap, adv, italic=False):
    P = mono.P
    dx = (adv - P.W) / 2
    sl = math.tan(math.radians(mono.SLANT)) if italic else 0
    wght = mono.WEIGHTS.get(style, 400); bold = wght == 700
    names, cmap, charstrings = ['.notdef'], {}, {}
    pen = T2CharStringPen(adv, None)
    for c in ([(60, 0), (540, 0), (540, 700), (60, 700)], [(120, 60), (120, 640), (480, 640), (480, 60)]):
        c = [(x + dx, y) for x, y in c]
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    charstrings['.notdef'] = pen.getCharString()
    for ch in sorted(set(mono.GLYPHS) - set(mono.ALT)):
        name = glyph_name(ch)
        pen = T2CharStringPen(adv, None, roundTolerance=0.5)
        _draw(swap.get(ch, ch), TransformPen(pen, (1, 0, 0, 1, dx, 0)), xscale, sl)
        charstrings[name] = pen.getCharString()
        names.append(name)
        if ch not in mono.NAMES:
            cmap[ord(ch)] = name
    charstrings['LIG'] = T2CharStringPen(adv, None).getCharString(); names.append('LIG')      # ligature spacer
    if italic:
        style = 'Italic' if style == 'Regular' else style + ' Italic'
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    ps = family.replace(' ', '') + '-' + style.replace(' ', '')
    fb.setupCFF(ps, {'FullName': family + ' ' + style, 'FamilyName': family, 'Weight': style}, charstrings, {})
    fb.setupHorizontalMetrics({n: (adv, 0) for n in names})
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    fb.setupNameTable({'familyName': family, 'styleName': style, 'psName': ps, 'fullName': family + ' ' + style})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=260,
                sxHeight=P.XH, sCapHeight=P.CAP, xAvgCharWidth=round(adv),
                usWeightClass=wght, fsSelection=(0x20 if bold else 0x40 if wght == 400 and not italic else 0) | (1 if italic else 0))
    fb.font['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    fb.setupPost(isFixedPitch=1, italicAngle=-mono.SLANT if italic else 0, underlinePosition=-120, underlineThickness=round(P.H))
    addOpenTypeFeaturesFromString(fb.font, mono.ligature_features())
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, ps + '.otf')
    fb.save(path)
    return path


if __name__ == '__main__':
    for style in mono.WEIGHTS:
        print(build(style=style)); print(build(style=style, italic=True))
