"""Build Field Mono into build/FieldMono-Regular.otf."""
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.agl import UV2AGL
from fieldtype import mono

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build')


def build(family='Field Mono', style='Regular'):
    P = mono.P
    names, cmap, charstrings = ['.notdef'], {}, {}
    pen = T2CharStringPen(P.W, None)
    for c in ([(60, 0), (540, 0), (540, 700), (60, 700)], [(120, 60), (120, 640), (480, 640), (480, 60)]):
        pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
    charstrings['.notdef'] = pen.getCharString()
    for ch in sorted(mono.GLYPHS):
        name = UV2AGL.get(ord(ch), 'uni%04X' % ord(ch)) if ord(ch) < 0xE000 else 'uni%04X' % ord(ch)
        pen = T2CharStringPen(P.W, None, roundTolerance=0.5)
        mono.build_glyph(ch).path().draw(pen)
        charstrings[name] = pen.getCharString()
        names.append(name); cmap[ord(ch)] = name
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    ps = family.replace(' ', '') + '-' + style
    fb.setupCFF(ps, {'FullName': family + ' ' + style, 'FamilyName': family, 'Weight': style}, charstrings, {})
    fb.setupHorizontalMetrics({n: (P.W, 0) for n in names})
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    fb.setupNameTable({'familyName': family, 'styleName': style, 'psName': ps, 'fullName': family + ' ' + style})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=260,
                sxHeight=P.XH, sCapHeight=P.CAP, xAvgCharWidth=P.W)
    fb.setupPost(isFixedPitch=1, underlinePosition=-120, underlineThickness=P.H)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, ps + '.otf')
    fb.save(path)
    return path


if __name__ == '__main__':
    print(build())
