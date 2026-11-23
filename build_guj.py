"""The Gujarati part of Field Sans: the glyph set, its spacing, and the rules that make the script work.

Gujarati needs more than one glyph per character. A consonant followed by the joining sign (virama) and another
consonant loses its stem and leans on the next one (a half form); ra before a consonant becomes a hook above it
(reph) and after one a stroke under it (rakar); a few pairs have shapes of their own; and vowel signs are placed
on the consonant's stem. glyphs() draws all of that for one weight, features() writes the rules."""
import math
from fieldtype import mono, sans, gujarati, guj_m
from fieldtype.engine import Glyph
from fieldtype.gujarati import LETTERS, HALF, GH

VIRAMA, RA = 'uni0ACD', 'uni0AB0'
REPH = 'reph.guj'
CONS = [c for c in map(chr, range(0x0A95, 0x0ABA)) if c in LETTERS]
SPECIAL_RA = {'ત': 't_ra', 'શ': 'sh_ra'}
HEAVIEST = (140, 116)      # the Gujarati stroke at Black, against the Latin's 168 and 122
E_SHIFT = 56          # the dot moves this far right when a slanting vowel sign already sits on the stem


def uni(ch):
    return 'uni%04X' % ord(ch)


def _path(fns, wt=1.0, slant=0):
    P = mono.P
    P.SL = slant
    try:
        g = Glyph(P, wt); g.K = P.K
        for f in fns:
            f(g)
        return g.path()
    finally:
        P.SL = 0


_cache = {}

def _measure(ch):
    """(stem x, x under the foot, x under the head) of a letter as it stands upright at the current weight."""
    key = (ch, mono.P.V, mono.P.H)
    if key not in _cache:
        path = _path([LETTERS[ch]])
        mid = lambda rows: next(((r[0] + r[1]) / 2 for r in rows if r), sum(path.bounds[::2]) / 2)
        _cache[key] = (path.bounds[2] - mono.P.V / 2, mid(sans.profile(path, 0, 40, 20)),
                       mid(sans.profile(path, GH - 50, GH - 10, 20)))
    return _cache[key]


def specs():
    """[(name, codepoint or None, kind, drawing functions, weight, top x, bottom x)] for the current weight.
    Kinds: base, half, mark. The x of an anchor is None where the glyph takes no signs."""
    V = mono.P.V
    out = []
    stemmed = lambda ch: ch in HALF or ch == 'અ'
    for ch, fn in LETTERS.items():
        sx, bx, tx = _measure(ch)
        out.append((uni(ch), ord(ch), 'base', [fn], 1.0, sx if stemmed(ch) else tx, sx if stemmed(ch) else bx))
        if ch in HALF:
            out.append((uni(ch) + '.half', None, 'half', [lambda g, fn=fn: fn(g, half=True)], 1.0, None, None))
    # the vowels that are અ with a sign
    a, ax = LETTERS['અ'], _measure('અ')[0]
    ax2 = ax + V + 118
    aa = lambda g: (a(g), g.stem(ax2, 0, GH))
    for ch, body, x, mark, shift in (('આ', aa, ax2, None, 0), ('એ', a, ax, guj_m._e, E_SHIFT), ('ઐ', a, ax, guj_m._ai, E_SHIFT),
                                     ('ઍ', a, ax, guj_m._candra, 0), ('ઓ', aa, ax2, guj_m._e, E_SHIFT),
                                     ('ઔ', aa, ax2, guj_m._ai, E_SHIFT), ('ઑ', aa, ax2, guj_m._candra, 0)):
        fns = [body] + ([lambda g, m=mark, x=x: m(g, x)] if mark else [])
        out.append((uni(ch), ord(ch), 'base', fns, 1.0, x + shift, x))
    for key, (fn, kind) in guj_m.SIGNS.items():
        name, cp = (REPH, None) if key == 'reph' else (uni(key), ord(key))
        if kind in ('above', 'below'):
            out.append((name, cp, 'mark', [fn], guj_m.MW, None, None))
        else:
            shift = E_SHIFT if key in 'ોૌ' else 0
            out.append((name, cp, 'base', [fn], 1.0 if key in 'ા।॥' else guj_m.MW,
                        None if key in 'િઃ।॥' else shift, None if key in 'િઃ।॥' else 0))
    for ch in CONS:
        if ch == 'ર' or ch in SPECIAL_RA:
            continue
        sx, bx, tx = _measure(ch)
        if ch in HALF:
            ra = lambda g, x=sx: guj_m.rakar(g, x)
        elif ch in guj_m.CARET:
            ra = lambda g, x=bx: guj_m.rakar_caret(g, x)
        else:
            ra = lambda g, x=bx: guj_m.rakar_tick(g, x)
        s = ch in HALF
        out.append((uni(ch) + '_rakar', None, 'base', [LETTERS[ch], ra], 1.0, sx if s else tx, sx if s else None))
    for name, fn in guj_m.CONJ.items():
        sx = _path([fn]).bounds[2] - V / 2
        out.append((name, None, 'base', [fn], 1.0, sx, sx))
        out.append((name + '.half', None, 'half', [lambda g, fn=fn: fn(g, half=True)], 1.0, None, None))
    return out


def _metrics(path, kind):
    """(dx, advance), from the shape of each side between the baseline and the letter height: as for the Latin,
    a stem gets the full sidebearing and a side that falls away gets less. What stands above or below that band
    (the flags of the vowel signs) overhangs."""
    if kind == 'mark':
        return 0, 0
    rows = [r for r in sans.profile(path, 0, 560)]
    ink = [r for r in rows if r]
    x0, x1 = min(r[0] for r in ink), max(r[1] for r in ink)
    n = len(rows)
    lw = sum(min(sans.DEPTH, r[0] - x0) if r else sans.DEPTH for r in rows) / n
    rw = sum(min(sans.DEPTH, x1 - r[1]) if r else sans.DEPTH for r in rows) / n
    stem = sans.w3(66, 52, 44)
    lsb, rsb = max(22, stem - sans.OPEN * lw), max(22, stem - sans.OPEN * rw)
    if kind == 'half':
        rsb = max(4, rsb - 34)
    return lsb - x0, x1 - x0 + lsb + rsb


def glyphs(style='Regular', italic=False):
    """{name: {path, dx, adv, uni, kind, top, bot}} for one weight. Anchors are in the glyph's final coordinates;
    in an italic they are left where they stand upright, which moves a sign and its letter alike."""
    v, h, xs = sans.WEIGHTS[style][1]
    if v > mono.BOLD[0]:      # the letters have smaller counters than the Latin: past Bold they gain weight more slowly
        t = (v - mono.BOLD[0]) / (sans.BLACK[0] - mono.BOLD[0])
        v, h, xs = mono.BOLD[0] + t * (HEAVIEST[0] - mono.BOLD[0]), mono.BOLD[1] + t * (HEAVIEST[1] - mono.BOLD[1]), mono.BOLD[2]
    mono.set_weight(v, h, xs)
    try:
        sl = math.tan(math.radians(mono.SLANT)) if italic else 0
        out = {}
        for name, cp, kind, fns, wt, tx, bx in specs():
            dx, adv = _metrics(_path(fns, wt), kind)
            out[name] = dict(path=_path(fns, wt, sl) if sl else _path(fns, wt), dx=dx, adv=adv, uni=cp, kind=kind,
                             top=None if tx is None else tx + dx, bot=None if bx is None else bx + dx)
        return out
    finally:
        mono.set_weight(*mono.REG)


def features(masters):
    """The shaping rules as feature code. masters is [(wght, glyphs())]: one for a static font, all of them for
    a variable one, where the anchors then move with the weight."""
    ref = masters[0][1]
    def val(name, key):
        xs = [round(g[name][key]) for _, g in masters]
        return '%d' % xs[0] if len(set(xs)) == 1 else '(%s)' % ' '.join('wght=%d:%d' % (w, x) for (w, _), x in zip(masters, xs))
    S = guj_m.SIGNS
    above = [uni(k) for k, (_, kind) in S.items() if kind == 'above' and k not in ('ં', 'ઁ', 'reph')]
    below = [uni(k) for k, (_, kind) in S.items() if kind == 'below']
    dots = [uni('ં'), uni('ઁ')]
    marks = above + below + dots + [REPH]
    bases = [n for n, g in ref.items() if g['kind'] != 'mark']
    L = ['table GDEF { GlyphClassDef [%s], , [%s], ; } GDEF;' % (' '.join(bases), ' '.join(marks)),
         'markClass [%s] <anchor 0 %d> @GTOP;' % (' '.join(above), GH),
         'markClass [%s] <anchor 0 %d> @GDOT;' % (' '.join(dots), GH),
         'markClass %s <anchor 0 %d> @GREPH;' % (REPH, GH),
         'markClass [%s] <anchor 0 0> @GBOT;' % ' '.join(below)]
    L += ['feature akhn {', '    sub %s %s %s by k_ssa;' % (uni('ક'), VIRAMA, uni('ષ')),
          '    sub %s %s %s by j_nya;' % (uni('જ'), VIRAMA, uni('ઞ')), '} akhn;']
    L += ['feature rphf {', '    sub %s %s by %s;' % (RA, VIRAMA, REPH), '} rphf;', 'feature rkrf {']
    for ch in CONS:
        lig = SPECIAL_RA.get(ch, uni(ch) + '_rakar')
        if lig in ref:
            L.append('    sub %s %s %s by %s;' % (uni(ch), VIRAMA, RA, lig))
    L += ['} rkrf;', 'feature half {']
    L += ['    sub %s %s by %s;' % (n[:-5], VIRAMA, n) for n in ref if n.endswith('.half')]
    L += ['} half;', 'feature abvm {', '    lookup gujTop {']
    for n in bases:
        if ref[n]['top'] is not None:
            a = '<anchor %s %d>' % (val(n, 'top'), GH)
            L.append('        pos base %s %s mark @GTOP %s mark @GDOT %s mark @GREPH;' % (n, a, a, a))
    L += ['    } gujTop;', '    lookup gujTopMark {',
          '        pos mark [%s %s] <anchor %d %d> mark @GDOT <anchor 64 %d> mark @GREPH;' % (uni('ે'), uni('ૈ'), E_SHIFT, GH, GH),
          '        pos mark %s <anchor -40 %d> mark @GDOT;' % (uni('ૅ'), GH + 96),
          '        pos mark %s <anchor 124 %d> mark @GDOT;' % (REPH, GH),
          '    } gujTopMark;', '} abvm;', 'feature blwm {']
    for n in bases:
        if ref[n]['bot'] is not None:
            L.append('    pos base %s <anchor %s 0> mark @GBOT;' % (n, val(n, 'bot')))
    L += ['} blwm;']
    return '\n'.join(L)
