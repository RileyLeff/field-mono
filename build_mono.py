"""Build Field Mono: hinted static fonts, variable fonts and web fonts, into build/field-mono/.

    PYTHONPATH=. uv run python build_mono.py            everything
    PYTHONPATH=. uv run python build_mono.py variable   only the variable fonts
"""
import io
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from fontTools.agl import UV2AGL
from fontTools.cu2qu import curves_to_quadratic
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.varLib import build as varbuild
from fieldtype import fieldmono as F
from fieldtype.clean import merge

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'build', 'field-mono')


def release():
    """The version, as in '0.1.1': from the tag in RELEASE, or else the newest mono-v tag in this checkout. 0.0 means neither."""
    tag = os.environ.get('RELEASE')
    if not tag:
        found = subprocess.run(['git', 'describe', '--tags', '--abbrev=0', '--match', 'mono-v[0-9]*'], cwd=ROOT, capture_output=True, text=True)
        tag = found.stdout.strip() or 'mono-v0.0'
    return tag.removeprefix('mono-v')


def in_font(name):
    """A font's version is one number with three decimals, so 0.1.1 is 0.101 and 0.2 is 0.200."""
    parts = re.fullmatch(r'(\d+)\.(\d)(?:\.(\d\d?))?', name)
    if not parts: sys.exit(f'{name} cannot be a Field Mono version: tag it like mono-v0.2 or mono-v0.1.1, with one digit in the middle and up to two at the end')
    return '%s.%s%02d' % (parts[1], parts[2], int(parts[3] or 0))


FAMILY, RELEASE = 'Field Mono', release()
VERSION = in_font(RELEASE)
COPYRIGHT = 'Copyright 2026 RileyLeff'
LICENCE = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'
SCALE = 4                       # font units per drawing unit: a grid of 4000 to the em, so joins stay true when huge
UPM = 1000 * SCALE
ERR = 1.0                       # how far, in font units, a quadratic outline may stray from the drawn one
MASTERS = (300, 400, 550, 700)
STYLES = [(n, w, it) for it in (False, True) for n, w in F.WEIGHTS.items()]


def chars(): return sorted(c for c in F.GLYPHS if c not in F.ALT)


def name(ch):
    if ch in F.NAMES:
        return F.NAMES[ch]
    u = ord(ch)
    return UV2AGL.get(u, 'uni%04X' % u) if u < 0x2500 else 'uni%04X' % u


def style_name(style, italic): return style if not italic else 'Italic' if style == 'Regular' else style + ' Italic'


NOTDEF = [[(65, 0), ('L', (545, 0)), ('L', (545, 700)), ('L', (65, 700))], [(125, 60), ('L', (125, 640)), ('L', (485, 640)), ('L', (485, 60))]]


def ttglyphs(versions):
    """The same glyph at several weights (lists of contours that share a structure) as TrueType glyphs that do too."""
    pens = [TTGlyphPen(None) for _ in versions]
    up = lambda p: (p[0] * SCALE, p[1] * SCALE)
    for cs in zip(*versions):
        if len({tuple(s[0] for s in c[1:]) for c in cs}) != 1:
            raise ValueError('the weights do not share a structure')
        cs = [_clockwise(c) for c in cs]
        cur = [up(c[0]) for c in cs]
        for pen, p in zip(pens, cur): pen.moveTo(p)
        for segs in zip(*(c[1:] for c in cs)):
            if segs[0][0] == 'L':
                for pen, s in zip(pens, segs): pen.lineTo(up(s[1]))
            else:
                qs = curves_to_quadratic([[p] + [up(q) for q in s[1:]] for p, s in zip(cur, segs)], [ERR] * len(cs))
                for pen, q in zip(pens, qs): pen.qCurveTo(*q[1:])
            cur = [up(s[-1]) for s in segs]
        for pen in pens: pen.closePath()
    return [pen.glyph() for pen in pens]


def _clockwise(c):
    """TrueType wants outer contours clockwise, so every contour is turned round, from the same start."""
    if math.dist(c[-1][-1], c[0]) > 1e-6:
        c = c + [('L', c[0])]
    pts = [c[0]] + [s[-1] for s in c[1:]]
    out = [c[0]]
    for i in range(len(c) - 2, -1, -1):
        s = c[i + 1]
        out.append(('L', pts[i]) if s[0] == 'L' else ('C', s[2], s[1], pts[i]))
    return out


def font(glyf, weight, italic, style):
    """A TrueType font around the glyphs, with everything but hints."""
    order = ['.notdef'] + [name(c) for c in chars()] + ['LIG']
    if len(set(order)) != len(order):
        raise ValueError('two characters share a glyph name')
    adv = F.P.ADV * SCALE
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({ord(c): name(c) for c in chars() if c not in F.NAMES})
    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics({n: (adv, glyf[n].xMin if glyf[n].numberOfContours else 0) for n in order})
    lo, hi = F.LINE
    fb.setupHorizontalHeader(ascent=hi * SCALE, descent=lo * SCALE, lineGap=0)
    full, bold = style_name(style, italic), weight == 700
    ribbi = style in ('Regular', 'Bold')
    ps = FAMILY.replace(' ', '') + '-' + full.replace(' ', '')
    names = {'copyright': COPYRIGHT, 'familyName': FAMILY if ribbi else FAMILY + ' ' + style,
             'styleName': full if ribbi else 'Italic' if italic else 'Regular',
             'uniqueFontIdentifier': VERSION + ';' + ps, 'fullName': FAMILY + ' ' + full, 'version': 'Version ' + VERSION, 'psName': ps,
             'licenseDescription': LICENCE, 'licenseInfoURL': 'https://openfontlicense.org'}
    if not ribbi:
        names.update(typographicFamily=FAMILY, typographicSubfamily=full)
    fb.setupNameTable(names, mac=False)
    sel = 0x80 | (0x01 if italic else 0) | (0x20 if bold else 0) | (0x40 if not italic and not bold else 0)    # 0x80: use the typo metrics
    fb.setupOS2(version=4, sTypoAscender=hi * SCALE, sTypoDescender=lo * SCALE, sTypoLineGap=0, usWinAscent=hi * SCALE,
                usWinDescent=-lo * SCALE, sxHeight=F.XH * SCALE, sCapHeight=F.CAP * SCALE, xAvgCharWidth=adv, usWeightClass=weight,
                fsSelection=sel, fsType=0, yStrikeoutPosition=round((F.AXIS + F.P.H / 2) * SCALE), yStrikeoutSize=round(F.P.H * SCALE * 0.9))
    f = fb.font
    f['OS/2'].panose.bFamilyType, f['OS/2'].panose.bProportion = 2, 9        # Latin text, monospaced
    f['OS/2'].panose.bWeight = {300: 4, 400: 5, 500: 6, 600: 7, 700: 8}[weight]
    f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f)
    f['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    f['head'].fontRevision = float(VERSION)
    f['hhea'].caretSlopeRise, f['hhea'].caretSlopeRun = (1000, round(1000 * math.tan(math.radians(F.SLANT)))) if italic else (1, 0)
    fb.setupPost(isFixedPitch=1, italicAngle=-F.SLANT if italic else 0, underlinePosition=-110 * SCALE, underlineThickness=round(F.P.H * SCALE * 0.9))
    return f


def features():
    fig = 'zero one two three four five six seven eight nine'.split()
    sup = lambda t: ' '.join(name(c) for c in t)
    return (F.ligature_features() + F.pair_features(SCALE)
            + '\nfeature sups { sub [%s] by [%s]; } sups;\nfeature subs { sub [%s] by [%s]; } subs;\n'
            % (' '.join(fig), sup('⁰¹²³⁴⁵⁶⁷⁸⁹'), ' '.join(fig), sup('₀₁₂₃₄₅₆₇₈₉')))


def smooth(f):
    """Ask for smooth edges in both directions at every size, and drop-out control, where there are no hints."""
    g = newTable('gasp'); g.version = 1; g.gaspRange = {0xFFFF: 0x0F}; f['gasp'] = g
    p = newTable('prep'); p.program = Program(); p.program.fromAssembly(['PUSHW[] 511', 'SCANCTRL[]', 'PUSHB[] 4', 'SCANTYPE[]']); f['prep'] = p


def static(style, italic):
    w = F.WEIGHTS[style]
    F.set_weight(*F.weight(w))
    glyf = {'.notdef': ttglyphs([NOTDEF])[0], 'LIG': TTGlyphPen(None).glyph()}
    for ch in chars():
        glyf[name(ch)] = ttglyphs([merge(F.contours(ch, italic))])[0]
    f = font(glyf, w, italic, style)
    addOpenTypeFeaturesFromString(f, features())
    return f


def hinted(f):
    from ttfautohint import ttfautohint
    buf = io.BytesIO(); f.save(buf)
    out = ttfautohint(in_buffer=buf.getvalue(), no_info=True, hinting_range_min=8, hinting_range_max=48, hinting_limit=120)
    return TTFont(io.BytesIO(out))


def variable(italic):
    doc = DesignSpaceDocument()
    ax = AxisDescriptor(); ax.name, ax.tag, ax.minimum, ax.default, ax.maximum = 'Weight', 'wght', MASTERS[0], 400, MASTERS[-1]
    doc.addAxis(ax)
    drawn = {}
    for w in MASTERS:
        F.set_weight(*F.weight(w))
        for ch in chars(): drawn.setdefault(ch, []).append(F.contours(ch, italic))
    glyphs = {'.notdef': ttglyphs([NOTDEF] * len(MASTERS)), 'LIG': [TTGlyphPen(None).glyph() for _ in MASTERS]}
    for ch, v in drawn.items():
        try:
            glyphs[name(ch)] = ttglyphs(v)
        except ValueError as e:
            raise ValueError('%r: %s' % (ch, e))
    F.set_weight(*F.REG)
    for k, w in enumerate(MASTERS):
        s = SourceDescriptor(); s.name, s.location = 'w%d' % w, {'Weight': w}
        s.font = font({n: g[k] for n, g in glyphs.items()}, 400, italic, 'Regular')
        s.font['OS/2'].usWeightClass = w
        doc.addSource(s)
    for n, w in F.WEIGHTS.items():
        i = InstanceDescriptor(); i.familyName, i.styleName, i.location = FAMILY, style_name(n, italic), {'Weight': w}
        i.postScriptFontName = FAMILY.replace(' ', '') + '-' + style_name(n, italic).replace(' ', '')
        doc.addInstance(i)
    f, _, _ = varbuild(doc)
    f['OS/2'].usWeightClass = 400
    addOpenTypeFeaturesFromString(f, features())
    buildStatTable(f, [
        dict(tag='wght', name='Weight', ordering=0,
             values=[dict(value=w, name=n, flags=2 if w == 400 else 0, **({'linkedValue': 700} if w == 400 else {})) for n, w in F.WEIGHTS.items()]),
        dict(tag='ital', name='Italic', ordering=1,
             values=[dict(value=1, name='Italic') if italic else dict(value=0, name='Roman', flags=2, linkedValue=1)])],
        elidedFallbackName='Italic' if italic else 'Regular', macNames=False)
    for g in f['glyf'].glyphs.values():             # the strokes overlap: tell renderers to fill, not knock out
        g.expand(f['glyf'])
        if g.numberOfContours > 0:
            g.flags[0] |= 0x40
    f['name'].setName(FAMILY.replace(' ', '') + ('Italic' if italic else ''), 25, 3, 1, 0x409)
    smooth(f)
    return f


def web(f, path):
    f.flavor = 'woff2'; f.save(path); f.flavor = None


def _job(job):
    kind, style, italic = job
    if kind == 'variable':
        f, base, sub = variable(italic), 'FieldMono%s[wght]' % ('-Italic' if italic else ''), 'variable'
    else:
        f, base, sub = hinted(static(style, italic)), 'FieldMono-' + style_name(style, italic).replace(' ', ''), 'ttf'
    path = os.path.join(OUT, sub, base + '.ttf')
    f.save(path)
    web(f, os.path.join(OUT, 'web', base.replace('[wght]', '-Variable') + '.woff2'))
    return path


def main(only=None):
    for d in ('ttf', 'variable', 'web'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
    jobs = [('variable', None, it) for it in (False, True)] + [('static', s, it) for s, _, it in STYLES]
    jobs = [j for j in jobs if only in (None, j[0])]
    with ProcessPoolExecutor() as ex:
        for p in ex.map(_job, jobs): print(os.path.relpath(p, ROOT))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
