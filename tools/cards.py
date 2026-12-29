"""Write build/field-mono/cards.html, the trading cards in one file that works on its own, with no connection.

The fronts are the three moving places from tools/pitch_scene.js, the backs are drawn by tools/cards.js, tools/deck.js turns
them over, and the font inside holds only the characters they use. With --png, also save every face as a 2100 by 1200 picture in build/field-mono/cards.

    PYTHONPATH=. uv run python tools/cards.py
    PYTHONPATH=. uv run --with playwright python tools/cards.py --png
"""
import base64, io, os, re, sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'build', 'field-mono')
ASCII = {chr(c) for c in range(32, 127)}


def face(style, name, chars):
    font = TTFont(os.path.join(OUT, 'variable', name))
    missing = chars - set(map(chr, font.getBestCmap()))
    if missing: sys.exit('not in the font: ' + ' '.join(sorted(missing)))
    o = subset.Options(flavor='woff2', hinting=False, layout_features=['kern', 'calt', 'ccmp'], notdef_outline=True)
    s = subset.Subsetter(o); s.populate(unicodes=map(ord, chars)); s.subset(font)
    subset.save_font(font, b := io.BytesIO(), o)
    return '@font-face{font-family:"Field Mono";font-weight:300 700;font-style:%s;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (style, base64.b64encode(b.getvalue()).decode())


read = lambda name: open(os.path.join(ROOT, 'tools', name)).read()
page, scene, cards = read('cards.html'), read('pitch_scene.js'), read('cards.js') + read('deck.js')
used = {c for c in re.sub(r'/\*.*?\*/', '', scene + cards, flags=re.S) if c > '~'} | ASCII
faces = face('normal', 'FieldMono[wght].ttf', used | {chr(0x2800 + i) for i in range(256)}) + face('italic', 'FieldMono-Italic[wght].ttf', {c for c in ASCII if c.isalpha()} | {' '})
page = page.replace('/*FACES*/', faces).replace('/*SCENE*/', scene).replace('/*CARDS*/', cards).replace('/*DECK*/', read('deck.css'))
path = os.path.join(OUT, 'cards.html')
open(path, 'w').write(page)
print('build/field-mono/cards.html', len(page.encode()) // 1024, 'KB, of which the font is', len(faces) // 1024, 'KB')

if '--png' in sys.argv:
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.join(OUT, 'cards'), exist_ok=True)
    DRAW = """([k, back]) => { const c = document.createElement('canvas'); c.width = 2100; c.height = 1200; if (back) drawBack(k, c); else {
      Object.defineProperty(window, 'devicePixelRatio', { value: 2, configurable: true });
      const w = makeWorld({ querySelector: () => c, clientWidth: 1050, clientHeight: 600, card: true }); w.show(WORLDS[k]); w.draw(START[k]) } return c.toDataURL().split(',')[1] }"""
    with sync_playwright() as p:
        tab = p.chromium.launch(channel='chrome').new_page(); tab.goto('file://' + path); tab.wait_for_timeout(600)
        for k in 'YTi':
            for back in (False, True):
                name = '%s-%s.png' % (k, 'back' if back else 'front')
                open(os.path.join(OUT, 'cards', name), 'wb').write(base64.b64decode(tab.evaluate(DRAW, [k, back])))
        print('build/field-mono/cards: six pictures')
