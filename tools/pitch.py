"""Write build/field-mono/pitch.html, the page that sells Field Mono, from tools/pitch.html and the built web fonts.

Everything it shows comes from the font itself: the code in the opening picture, the drawing of each letter, and the
word that turns from round to square.

    PYTHONPATH=. uv run python tools/pitch.py
"""
import base64, inspect, json, os, re, sys, textwrap, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from fontTools.ttLib import TTFont
from fieldtype import fieldmono as F
from fieldtype.clean import Glyph, Stroke

OUT = os.path.join(ROOT, 'build', 'field-mono')
BASIC = [chr(c) for c in range(33, 127)]


def faces():
    out = ''
    for style, name in (('normal', 'FieldMono-Variable'), ('italic', 'FieldMono-Italic-Variable')):
        data = base64.b64encode(open(os.path.join(OUT, 'web', name + '.woff2'), 'rb').read()).decode()
        out += '@font-face{font-family:"Field Mono";font-weight:300 700;font-style:%s;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (style, data)
    return out


def source(ch):
    """The function that draws ch, without the line that registers it."""
    lines = textwrap.dedent(inspect.getsource(F.GLYPHS[ch][0])).rstrip().split('\n')
    while lines[0].startswith('@'): lines.pop(0)
    return '\n'.join(lines)


def path(cs, dx=0):
    n = lambda p: '%d %d' % (round(p[0] + dx), round(F.CAP - p[1]))
    return ''.join('M' + n(c[0]) + ''.join(('L' if s[0] == 'L' else 'C') + ' '.join(map(n, s[1:])) for s in c[1:]) + 'Z' for c in cs)


def spine(ch):
    """The centrelines a glyph is drawn from, in the same place as its outline, and the points the code names."""
    fn, wt, _, k = F.GLYPHS[ch]
    outline = [q for c in F.contours(ch) for q in [c[0]] + [p for e in c[1:] for p in e[1:]]]
    g = Glyph(F.P, wt, k or (F.P.KC if ch.isupper() or ch.isdigit() or ch in '$&?@' else F.P.K))
    fn(g)
    raw = [q for c in g.contours() for q in [c[0]] + [p for e in c[1:] for p in e[1:]]]
    s = (max(q[0] for q in outline) - min(q[0] for q in outline)) / (max(q[0] for q in raw) - min(q[0] for q in raw))
    at = lambda p: (300 + (p[0] - 300) * s + 5, p[1])
    lines, dots = [], []
    for sh in g.shapes:
        if not isinstance(sh, Stroke): continue
        pts = [at(sh.segs[0][1][0])] + [at(seg[3]) for _, seg in sh.segs]
        lines.append('M%d %d' % (round(pts[0][0]), round(F.CAP - pts[0][1])) + ''.join(
            ('L%d %d' % (round(at(c[3])[0]), round(F.CAP - c[3][1]))) if kind == 'L' else
            'C' + ' '.join('%d %d' % (round(at(p)[0]), round(F.CAP - p[1])) for p in c[1:]) for kind, c in sh.segs))
        dots += [(round(x), round(F.CAP - y)) for x, y in pts if -400 < y < 1200 and -200 < x < 800]
    return ''.join(lines), sorted(set(dots))


def squareness(word, ks):
    keep, out = (F.P.K, F.P.KC), []
    for k in ks:
        F.P.K = F.P.KC = k
        out.append(''.join(path(F.contours(ch), i * F.P.ADV) for i, ch in enumerate(word) if ch != ' '))
    F.P.K, F.P.KC = keep
    return out


F.set_weight(*F.REG)
glyphs = {}
for ch in BASIC:
    line, dots = spine(ch)
    glyphs[ch] = dict(src=source(ch), d=path(F.contours(ch)), spine=line, dots=dots)
stream = ' '.join(re.sub(r'\s+', ' ', re.sub(r'""".*?"""', '', re.sub(r'\s+#.*', '', glyphs[c]['src']), flags=re.S)).strip() for c in sorted(filter(str.isalnum, BASIC), key=lambda c: (c.isdigit(), c.isupper(), c)))
cmap = sorted(TTFont(os.path.join(OUT, 'variable', 'FieldMono[wght].ttf')).getBestCmap())
wall = ''.join(chr(c) for c in cmap if c > 0x20 and c != 0x2800 and not 0xE000 <= c < 0xF900 and unicodedata.category(chr(c)) not in ('Zs', 'Cf', 'Cc', 'Mn'))
KS = [round(0.55 + 0.024 * i, 3) for i in range(19)]
size = [len(glyphs[c]['src'].split('\n')) - 1 for c in BASIC if c.isalpha()]
print('lines per letter:', sorted(size), ' three or fewer:', sum(s <= 3 for s in size), 'of', len(size), ' squareness', F.P.K, F.P.KC)
data = dict(glyphs=glyphs, stream=stream, word=squareness('good code', KS), ks=KS, wall=wall, count=len(cmap))
page = open(os.path.join(ROOT, 'tools', 'pitch.html')).read()
page = page.replace('/*FACES*/', faces()).replace('/*DATA*/', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
have = set(map(chr, cmap))
missing = {c for c in re.sub(r'<style>.*?</style>', '', open(os.path.join(ROOT, 'tools', 'pitch.html')).read(), flags=re.S) if c > '~'} - have
if missing: sys.exit('not in the font: ' + ' '.join(sorted(missing)))
open(os.path.join(OUT, 'pitch.html'), 'w').write(page)
print('build/field-mono/pitch.html', len(page) // 1024, 'KB,', len(cmap), 'characters,', len(wall), 'shown')
