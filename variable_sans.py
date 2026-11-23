"""Build Field Sans as variable fonts: build/FieldSans-Variable.ttf and FieldSans-Italic-Variable.ttf.

One weight axis, Light (300) to Black (900). The outlines are matched across the masters by variable.py, as for
the mono; here each master also carries its own advance widths, and the kerning varies along the axis."""
import math
import os
import sys
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen
from fontTools import varLib
import build_sans
import build_guj
import variable
from build import OUT, glyph_name
from fieldtype import mono, sans

MASTERS = list(sans.WEIGHTS)       # style names; their weights are the axis positions


def _master(glyphs, adv, family, wght, italic, named):
    P = mono.P
    names = ['.notdef'] + [glyph_name(ch) for ch in sorted(glyphs)] + list(named)
    sl = math.tan(math.radians(mono.SLANT)) if italic else 0
    box = lambda c: [[('L', p, q) for p, q in zip(c, c[1:] + c[:1])]]
    sh = lambda c: [(x + sl * (y - P.XH / 2), y) for x, y in c]
    nd = box(sh([(60, 0), (540, 0), (540, 700), (60, 700)])) + box(sh([(120, 60), (120, 640), (480, 640), (480, 60)]))
    glyf = {'.notdef': variable._glyph(nd)}
    glyf.update({glyph_name(ch): variable._glyph(g) for ch, g in glyphs.items()})
    glyf.update({n: variable._glyph(g) for n, (g, _, _) in named.items()})
    widths = {'.notdef': 600, **{glyph_name(ch): round(adv[ch]) for ch in glyphs}, **{n: round(a) for n, (_, a, _) in named.items()}}
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({**{ord(ch): glyph_name(ch) for ch in glyphs}, **{u: n for n, (_, _, u) in named.items() if u}})
    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics({n: (widths[n], glyf[n].xMin if glyf[n].numberOfContours else 0) for n in names})
    fb.setupHorizontalHeader(ascent=960, descent=-260, lineGap=0)
    fb.setupNameTable({'familyName': family, 'styleName': 'Italic' if italic else 'Regular'})
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=260,
                sxHeight=P.XH, sCapHeight=P.CAP, xAvgCharWidth=round(sum(widths.values()) / len(widths)),
                usWeightClass=wght, fsSelection=1 if italic else 0x40)
    fb.font['head'].macStyle = 2 if italic else 0
    fb.setupPost(isFixedPitch=0, italicAngle=-mono.SLANT if italic else 0, underlinePosition=-120,
                 underlineThickness=round(mono.REG[1]))
    return fb.font


def kern_feature(upright):
    """Kerning that varies with the weight. The classes and the set of pairs are the Regular's; every master
    gives its own value for each."""
    ref = upright[MASTERS.index('Regular')]
    groups = sans.kern_groups(ref)
    values = []
    for style, glyphs in zip(MASTERS, upright):
        mono.set_weight(*sans.WEIGHTS[style][1])
        try:
            values.append(sans.kerning(glyphs, groups) if style == 'Regular' else None)
        finally:
            mono.set_weight(*mono.REG)
    pairs = list(values[MASTERS.index('Regular')])
    for i, (style, glyphs) in enumerate(zip(MASTERS, upright)):
        if style != 'Regular':
            mono.set_weight(*sans.WEIGHTS[style][1])
            try:
                values[i] = sans.kerning(glyphs, groups, pairs)
            finally:
                mono.set_weight(*mono.REG)
    cls = lambda key: '[' + ' '.join(glyph_name(c) for c in groups[key]) + ']'
    lines = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem gjr2 dflt;', 'feature kern {']
    for a, b in pairs:
        ks = [v[a, b] for v in values]
        val = '%d' % ks[0] if len(set(ks)) == 1 else '(%s)' % ' '.join(
            'wght=%d:%d' % (sans.WEIGHTS[s][0], k) for s, k in zip(MASTERS, ks))
        lines.append('    pos %s %s %s;' % (cls(a), cls(b), val))
    return '\n'.join(lines + ['} kern;'])


def build_variable(family='Field Sans', italic=False):
    drawn = [build_sans.glyphs(s, italic) for s in MASTERS]
    upright = [build_sans.glyphs(s, italic, slanted=False) for s in MASTERS] if italic else drawn
    glyphs, failed = [dict() for _ in MASTERS], {}
    for ch in sorted(drawn[0]):
        raw = []
        for d in drawn:
            path, dx, _ = d[ch]
            rec = RecordingPen(); path.draw(rec)
            raw.append(variable.structure(rec, dx))
        r = variable.common(raw)
        if isinstance(r, str):
            failed[ch] = r
            continue
        for k in range(len(MASTERS)):
            glyphs[k][ch] = r[k]
    guj = [build_guj.glyphs(s, italic) for s in MASTERS]
    named = [dict() for _ in MASTERS]
    for name in guj[0]:
        raw = []
        for g in guj:
            rec = RecordingPen(); g[name]['path'].draw(rec)
            raw.append(variable.structure(rec, g[name]['dx']))
        r = variable.common(raw)
        if isinstance(r, str):
            failed[name] = r
            continue
        for k in range(len(MASTERS)):
            named[k][name] = (r[k], guj[k][name]['adv'], guj[k][name]['uni'])
    if failed:
        for ch, why in failed.items():
            print('  %r: %s' % (ch, why), file=sys.stderr)
        raise SystemExit('%d glyphs do not share a structure across the weights' % len(failed))
    doc = DesignSpaceDocument()
    ws = [sans.WEIGHTS[s][0] for s in MASTERS]
    axis = AxisDescriptor(); axis.name, axis.tag, axis.minimum, axis.default, axis.maximum = 'Weight', 'wght', ws[0], 400, ws[-1]
    doc.addAxis(axis)
    for k, (style, w) in enumerate(zip(MASTERS, ws)):
        s = SourceDescriptor()
        s.font = _master(glyphs[k], {ch: d[2] for ch, d in drawn[k].items()}, family, w, italic, named[k])
        s.location = {'Weight': w}; s.name = 'master %d' % w
        doc.addSource(s)
    for name, w in zip(MASTERS, ws):
        if italic:
            name = 'Italic' if name == 'Regular' else name + ' Italic'
        i = InstanceDescriptor(); i.familyName, i.styleName, i.location = family, name, {'Weight': w}
        i.postScriptFontName = family.replace(' ', '') + '-' + name.replace(' ', '')
        doc.addInstance(i)
    vf, _, _ = varLib.build(doc)
    addOpenTypeFeaturesFromString(vf, kern_feature(upright) + '\n' + build_guj.features(
        [(sans.WEIGHTS[s][0], g) for s, g in zip(MASTERS, guj)]))
    path = os.path.join(OUT, family.replace(' ', '') + ('-Italic' if italic else '') + '-Variable.ttf')
    os.makedirs(OUT, exist_ok=True)
    vf.save(path)
    return path


if __name__ == '__main__':
    print(build_variable()); print(build_variable(italic=True))
