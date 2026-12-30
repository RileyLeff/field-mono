"""Write build/field-mono/pitch.html, the page that sells Field Mono, from tools/pitch.html, tools/pitch_scene.js,
tools/pitch_station.js, the trading cards (tools/cards.js, tools/deck.js, tools/deck.css) and the built web fonts.

Everything it shows comes from the font itself. The three landscapes at the top are typed on one character grid, and each
letter below appears with the function that draws it. The programs are shown without their comments.

    PYTHONPATH=. uv run python tools/pitch.py
"""
import base64, inspect, json, math, os, re, sys, textwrap, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from fontTools.ttLib import TTFont
from pathops import Path
from fieldtype import fieldmono as F
from fieldtype.clean import Glyph, Stroke, _bez, _cross, _free, _unit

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
    code = re.sub(r'""".*?"""', '', '\n'.join(re.sub(r'(^|\s+)#.*', '', l) for l in lines), flags=re.S)
    return '\n'.join(l.rstrip() for l in code.split('\n') if l.strip())


def path(cs, dx=0):
    n = lambda p: '%d %d' % (round(p[0] + dx), round(F.CAP - p[1]))
    return ''.join('M' + n(c[0]) + ''.join(('L' if s[0] == 'L' else 'C') + ' '.join(map(n, s[1:])) for s in c[1:]) + 'Z' for c in cs)


mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)


class Traced(Glyph):
    """A glyph that also keeps the line down the middle of each shape it is given as an outline: runs of straight lines,
    curves, and dots as (centre, half width, half height)."""
    def __init__(self, *a):
        super().__init__(*a); self.runs, self.curves, self.spots = [], [], []

    def run(self, *pts): self.runs += [list(e) for e in zip(pts, pts[1:])]

    def vee(self, xl, xr, y, xa, ya, wt=1.0):
        n = len(self.runs); super().vee(xl, xr, y, xa, ya, wt); del self.runs[n:]
        self.run((xl, y), (xa, ya), (xr, y))

    def bent(self, pts, wt=1.0, flat=None):
        n = len(self.runs); super().bent(pts, wt, flat); del self.runs[n:]
        self.run(*pts)

    def poly(self, *p):
        super().poly(*p)
        m = lambda i, j: mid(p[i], p[j])
        if len(p) == 4:                                 # a bar or a diagonal: from the middle of one end to the other
            a, b = max((m(0, 1), m(2, 3)), (m(1, 2), m(3, 0)), key=lambda e: math.dist(*e))
            if math.dist(a, b) > 60: self.run(a, b)     # shorter ones only fill a corner
        elif len(p) == 5:                               # the flag of the 1, run on into its stem
            a, (dx, dy) = m(1, 2), (p[0][0] - p[1][0], p[0][1] - p[1][1])
            self.run(a, (310, a[1] + (310 - a[0]) * dy / dx))
        elif len(p) == 7: self.run(m(0, 1), m(5, 6), m(3, 4))                               # the V of the M
        elif len(p) == 8: self.run(*(m(k, 7 - k) for k in range(4)))                        # the tilde
        elif len(p) == 13: self.run(m(0, 1), m(11, 12), m(3, 4), m(8, 9), m(6, 7))          # w and W

    def blob(self, x0, y0, x1, y1, k=0.86):
        super().blob(x0, y0, x1, y1, k); self.spots.append((mid((x0, y0), (x1, y1)), (x1 - x0) / 2, (y1 - y0) / 2))

    def outline(self, start, *segs):
        """The comma: a dot, as in blob, and the middle of the tail between its straight left side and its curved right one."""
        super().outline(start, *segs)
        c, r = (segs[0][2][0], start[1]), abs(start[0] - segs[0][2][0])
        top, foot, end, right = segs[2][2], segs[3], segs[4], (segs[4],) + segs[5]
        side = [_bez(right, i / 400) for i in range(401)]

        def middle(u):
            y = top[1] + (foot[1] - top[1]) * u
            return (top[0] + (foot[0] - top[0]) * u + min(side, key=lambda q: abs(q[1] - y))[0]) / 2, y

        a, b, z = middle(0), middle(0.05), middle(1)
        _, c1, c2, _ = _free(middle, a, z, _unit((b[0] - a[0], b[1] - a[1])), _unit((z[0] - middle(0.95)[0], z[1] - middle(0.95)[1])))
        k = 0.4 * r / math.dist(a, c1)
        self.curves.append([('C', (c, mid(c, (a[0], c[1])), (a[0] - (c1[0] - a[0]) * k, a[1] - (c1[1] - a[1]) * k), a)), ('C', (a, c1, c2, z))])


def corners(g, inside, strokes):
    """The runs of g with their ends taken to where the lines meet: into the bar a diagonal stops at, then onto the line
    that ends beside it."""
    for r in g.runs:
        (ax, ay), (bx, by) = r
        if abs(ax - bx) < 1 or abs(ay - by) < 1: continue
        dx, dy = (bx - ax) * F.HH / abs(by - ay), math.copysign(F.HH, by - ay)
        for i, q in ((0, (ax - dx, ay - dy)), (1, (bx + dx, by + dy))):
            if inside(q): r[i] = q
    straight = [[s.segs[0][1][0], s.segs[0][1][3]] for s in strokes if len(s.segs) == 1 and s.segs[0][0] == 'L']
    for i, r in enumerate(g.runs):
        for o in g.runs[:i] + straight:
            at = _cross(r[0], (r[1][0] - r[0][0], r[1][1] - r[0][1]), o[0], (o[1][0] - o[0][0], o[1][1] - o[0][1]))
            if not at: continue
            m, n = (min((0, 1), key=lambda e: math.dist(v[e], at)) for v in (r, o))
            if math.dist(r[m], at) < 62 and math.dist(o[n], at) < 62: r[m] = o[n] = at
    return g.runs


def spine(ch):
    """The centrelines a glyph is drawn from, in the same place as its outline, and the points the code names."""
    fn, wt, _, k = F.GLYPHS[ch]
    points = lambda cs: [q for c in cs for q in [c[0]] + [p for e in c[1:] for p in e[1:]]]
    g = Traced(F.P, wt, k or (F.P.KC if ch.isupper() or ch.isdigit() or ch in '$&?@' else F.P.K))
    fn(g)
    shapes = []                                         # before the whole glyph is turned or mirrored, as the lines are
    for c in (c for s in g.shapes for c in s.contours()):
        shapes.append(o := Path()); o.moveTo(*c[0])
        for e in c[1:]: (o.lineTo if e[0] == 'L' else o.cubicTo)(*(v for q in e[1:] for v in q))
        o.close()
    inside = lambda p: any(o.contains(p) for o in shapes)
    strokes = [s for sh in g.shapes for s in getattr(sh, 'arms', [sh]) if isinstance(s, Stroke)]
    width = lambda cs: max(q[0] for q in points(cs)) - min(q[0] for q in points(cs))
    s = width(F.contours(ch)) / width(g.contours())

    def at(p):
        x, y = g._m(p) if g.matrix else p
        return round(300 + (x - 300) * s + 5), round(F.CAP - y)

    line = lambda a, b: ('L', (a, a, b, b))
    drawn = [st.segs for st in strokes] + [[line(*r)] for r in corners(g, inside, strokes)] + g.curves

    # a dot at each end of each piece of a line, or where the line is cut, if that comes first. An end stands on the very
    # edge of the letter, so a little beyond it still counts as on it
    on = lambda p: any(inside((p[0] + d * math.cos(a), p[1] + d * math.sin(a))) for d in (0, 6, 12) for a in range(7))
    dots = [c for c, _, _ in g.spots] + [q for c in g.curves for q in (c[0][1][0], c[-1][1][3])]
    for st, segs in zip(strokes + [None] * len(g.runs), drawn):
        for n, q in enumerate([segs[0][1][0]] + [c[3] for _, c in segs]):
            cut = st and {0: st.t0, len(segs): st.t1}.get(n)
            if cut:
                (ax, ay), (bx, by) = cut
                q = min((_bez(segs[n and -1][1], i / 200) for i in range(201)), key=lambda p: abs((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)))
            if on(q) and not (cut and any(math.dist(q, o) < 14 for o in dots)): dots.append(q)
    for (x, y), w, h in g.spots: drawn += [[line((x - w, y), (x + w, y))], [line((x, y - h), (x, y + h))]]
    out = ''.join('M%d %d' % at(segs[0][1][0]) + ''.join(
        'L%d %d' % at(c[3]) if kind == 'L' else 'C' + ' '.join('%d %d' % at(p) for p in c[1:]) for kind, c in segs) for segs in drawn)
    assert out, 'no line for ' + ch
    return out, sorted({at(q) for q in dots})


EVERYDAY = {'-': 'Hyphen', '/': 'Slash', '\\': 'Backslash', '@': 'At sign', '^': 'Caret', '_': 'Underscore', '`': 'Backtick'}


def title(ch):
    """What a swatch calls ch: its Unicode name in everyday case, or nothing if that is too long for the label."""
    s = unicodedata.name(ch, '').replace('LATIN ', '').replace('GREEK ', '')
    s = s.replace('LETTER ', '') if ' WITH ' in s else s
    s = re.sub(r'^(CAPITAL|SMALL)( LETTER)? (\w)\b', lambda m: m[1] + (m[2] or '') + ' ' + '\0' + m[3], s).capitalize()
    s = EVERYDAY.get(ch) or re.sub('\0(.)', lambda m: m[1].upper() if s.startswith('Capital') else m[1], s)
    return s if len(s) <= 24 else ''


F.set_weight(*F.REG)
glyphs = {}
for ch in BASIC:
    line, dots = spine(ch)
    glyphs[ch] = dict(src=source(ch), d=path(F.contours(ch)), spine=line, dots=dots)
cmap = sorted(TTFont(os.path.join(OUT, 'variable', 'FieldMono[wght].ttf')).getBestCmap())
size = [len(glyphs[c]['src'].split('\n')) - 1 for c in BASIC if c.isalpha()]
print('lines per letter:', sorted(size), ' three or fewer:', sum(s <= 3 for s in size), 'of', len(size))
chars = [chr(c) for c in cmap if chr(c).isprintable() and not chr(c).isspace()]
data = dict(glyphs=glyphs, count=len(cmap), chars=''.join(chars), names=[title(c) for c in chars])
read = lambda name: open(os.path.join(ROOT, 'tools', name)).read()
page = template = read('pitch.html')
scene, station, cards = read('pitch_scene.js'), read('pitch_station.js'), read('cards.js') + read('deck.js')
version = '%g' % round(TTFont(os.path.join(OUT, 'variable', 'FieldMono[wght].ttf'))['head'].fontRevision, 3)
page = page.replace('/*VERSION*/', version).replace('/*FACES*/', faces()).replace('/*SCENE*/', scene).replace('/*STATION*/', station).replace('/*CARDS*/', cards).replace('/*DECK*/', read('deck.css')).replace('/*DATA*/', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
have = set(map(chr, cmap))
missing = {c for c in re.sub(r'<style>.*?</style>', '', template, flags=re.S) + scene + station + cards if c > '~'} - have
if missing: sys.exit('not in the font: ' + ' '.join(sorted(missing)))
open(os.path.join(OUT, 'pitch.html'), 'w').write(page)
print('build/field-mono/pitch.html', len(page) // 1024, 'KB,', len(cmap), 'characters')
