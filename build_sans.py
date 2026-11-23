"""Build Field Sans into build/FieldSans-<Style>.otf."""
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from pathops import Path
from fieldtype import mono, sans
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from build import OUT, glyph_name
import build_guj


def kern_feature(glyphs):
    """The kern feature, as class pairs."""
    groups = sans.kern_groups(glyphs)
    pairs = sans.kerning(glyphs, groups)
    cls = lambda key: '[' + ' '.join(glyph_name(c) for c in groups[key]) + ']'
    lines = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem gjr2 dflt;', 'feature kern {']
    lines += ['    pos %s %s %d;' % (cls(a), cls(b), k) for (a, b), k in pairs.items()]
    return '\n'.join(lines + ['} kern;']), pairs


def outline(ch, slant=0):
    """One glyph, widened about the centre by its own factor with stems kept at their weight. In an italic the
    letters with italic forms are drawn as those; slant is the tangent of the angle, applied to the skeleton."""
    P = mono.P
    s = sans.scale(ch)
    v = P.V
    P.V, P.SL = v / s, slant / s
    try:
        src = mono.build_glyph(sans.ITALIC.get(ch, ch) if mono.ITAL else ch).path()
    finally:
        P.V, P.SL = v, 0
    path = Path()
    u = sans.SIZE      # the whole design can be drawn smaller, and its capitals and figures taller
    src.draw(TransformPen(path.getPen(), (s * u, 0, 0, u * sans.yscale(ch), 300 * (1 - s * u), 0)))
    return path


def glyphs(style='Regular', italic=False, slanted=True, design=sans):
    """{char: (path, dx, advance)} for one weight. An italic is spaced and kerned as it stands upright
    (slanted=False gives those outlines), then slanted about the middle of the x-height."""
    import math
    mono.set_weight(*design.WEIGHTS[style][1])
    mono.ITAL = italic
    try:
        with design.active():
            paths = {ch: outline(ch) for ch in sans.chars()}
            met = {ch: sans.metrics(ch, p) for ch, p in paths.items() if sans.base(ch) == ch}
            if italic and slanted:
                sl = math.tan(math.radians(mono.SLANT))
                paths = {ch: outline(ch, sl) for ch in paths}
            return {ch: (p, *met[sans.base(ch)]) for ch, p in paths.items()}
    finally:
        mono.set_weight(*mono.REG); mono.ITAL = False


def build(style='Regular', family='Field Sans', italic=False, design=sans):
    """design is the module that holds the family's weights and drawings: sans, or serif on top of it."""
    P = mono.P
    wght, master = design.WEIGHTS[style]; bold = wght == 700
    gujarati = design is sans
    names, cmap, charstrings, widths = ['.notdef'], {}, {}, {'.notdef': 600}
    pen = T2CharStringPen(600, None)
    for c in ([(60, 0), (540, 0), (540, 700), (60, 700)], [(120, 60), (120, 640), (480, 640), (480, 60)]):
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    charstrings['.notdef'] = pen.getCharString()
    drawn = glyphs(style, italic, design=design)
    for ch, (path, dx, adv) in drawn.items():
        name = glyph_name(ch)
        pen = T2CharStringPen(round(adv), None, roundTolerance=0.5)
        path.draw(TransformPen(pen, (1, 0, 0, 1, dx, 0)))
        charstrings[name] = pen.getCharString()
        names.append(name); cmap[ord(ch)] = name; widths[name] = round(adv)
    guj = build_guj.glyphs(style, italic) if gujarati else {}
    for name, g in guj.items():
        pen = T2CharStringPen(round(g['adv']), None, roundTolerance=0.5)
        g['path'].draw(TransformPen(pen, (1, 0, 0, 1, g['dx'], 0)))
        charstrings[name] = pen.getCharString()
        names.append(name); widths[name] = round(g['adv'])
        if g['uni']:
            cmap[g['uni']] = name
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    upright = glyphs(style, italic, slanted=False, design=design) if italic else drawn
    if italic:
        style = 'Italic' if style == 'Regular' else style + ' Italic'
    ps = family.replace(' ', '') + '-' + style.replace(' ', '')
    fb.setupCFF(ps, {'FullName': family + ' ' + style, 'FamilyName': family, 'Weight': style}, charstrings, {})
    fb.setupHorizontalMetrics({n: (widths[n], 0) for n in names})
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    fb.setupNameTable({'familyName': family, 'styleName': style, 'psName': ps, 'fullName': family + ' ' + style})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=260,
                sxHeight=P.XH, sCapHeight=P.CAP, xAvgCharWidth=round(sum(widths.values()) / len(widths)),
                usWeightClass=wght, fsSelection=(0x20 if bold else 0x40 if wght == 400 and not italic else 0) | (1 if italic else 0))
    fb.font['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    fb.setupPost(isFixedPitch=0, italicAngle=-mono.SLANT if italic else 0, underlinePosition=-120, underlineThickness=round(mono.REG[1]))
    mono.set_weight(*master)
    try:
        with design.active():
            fea, pairs = kern_feature(upright)
    finally:
        mono.set_weight(*mono.REG)
    addOpenTypeFeaturesFromString(fb.font, fea + ('\n' + build_guj.features([(wght, guj)]) if gujarati else ''))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, ps + '.otf')
    fb.save(path)
    return path


if __name__ == '__main__':
    for style in sans.WEIGHTS:
        print(build(style)); print(build(style, italic=True))
