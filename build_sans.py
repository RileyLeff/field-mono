"""Build Field Sans into build/FieldSans-<Style>.otf."""
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from pathops import Path
from fieldtype import mono, sans
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from build import OUT, glyph_name


def kern_feature(glyphs):
    """The kern feature, as class pairs."""
    pairs = sans.kerning(glyphs)
    cls = lambda chars: '[' + ' '.join(glyph_name(c) for c in chars) + ']'
    lines = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'feature kern {']
    lines += ['    pos %s %s %d;' % (cls(a), cls(b), k) for (a, b), k in pairs.items()]
    return '\n'.join(lines + ['} kern;']), pairs


def outline(ch):
    """One glyph, widened about the centre by its own factor with stems kept at their weight."""
    P = mono.P
    s = sans.scale(ch)
    v = P.V
    P.V = v / s
    try:
        src = mono.build_glyph(ch).path()
    finally:
        P.V = v
    path = Path()
    src.draw(TransformPen(path.getPen(), (s, 0, 0, 1, 300 * (1 - s), 0)))
    return path


def glyphs(style='Regular'):
    """{char: (path, dx, advance)} for one weight."""
    mono.set_weight(*mono.weight(mono.WEIGHTS[style]))
    try:
        with sans.active():
            paths = {ch: outline(ch) for ch in sans.chars()}
            met = {ch: sans.metrics(ch, p) for ch, p in paths.items() if sans.base(ch) == ch}
            return {ch: (p, *met[sans.base(ch)]) for ch, p in paths.items()}
    finally:
        mono.set_weight(*mono.REG)


def build(style='Regular', family='Field Sans'):
    P = mono.P
    wght = mono.WEIGHTS[style]; bold = wght == 700
    names, cmap, charstrings, widths = ['.notdef'], {}, {}, {'.notdef': 600}
    pen = T2CharStringPen(600, None)
    for c in ([(60, 0), (540, 0), (540, 700), (60, 700)], [(120, 60), (120, 640), (480, 640), (480, 60)]):
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    charstrings['.notdef'] = pen.getCharString()
    drawn = glyphs(style)
    for ch, (path, dx, adv) in drawn.items():
        name = glyph_name(ch)
        pen = T2CharStringPen(round(adv), None, roundTolerance=0.5)
        path.draw(TransformPen(pen, (1, 0, 0, 1, dx, 0)))
        charstrings[name] = pen.getCharString()
        names.append(name); cmap[ord(ch)] = name; widths[name] = round(adv)
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    ps = family.replace(' ', '') + '-' + style
    fb.setupCFF(ps, {'FullName': family + ' ' + style, 'FamilyName': family, 'Weight': style}, charstrings, {})
    fb.setupHorizontalMetrics({n: (widths[n], 0) for n in names})
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    fb.setupNameTable({'familyName': family, 'styleName': style, 'psName': ps, 'fullName': family + ' ' + style})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=260,
                sxHeight=P.XH, sCapHeight=P.CAP, xAvgCharWidth=round(sum(widths.values()) / len(widths)),
                usWeightClass=wght, fsSelection=0x20 if bold else 0x40 if wght == 400 else 0)
    fb.font['head'].macStyle = 1 if bold else 0
    fb.setupPost(isFixedPitch=0, underlinePosition=-120, underlineThickness=round(mono.REG[1]))
    mono.set_weight(*mono.weight(wght))
    try:
        fea, pairs = kern_feature(drawn)
    finally:
        mono.set_weight(*mono.REG)
    addOpenTypeFeaturesFromString(fb.font, fea)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, ps + '.otf')
    fb.save(path)
    return path


if __name__ == '__main__':
    for style in mono.WEIGHTS:
        print(build(style))
