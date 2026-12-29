"""Write build/field-mono/cards.html, the trading cards in one file that works on its own, with no connection.

The fronts are the three moving places from tools/pitch_scene.js, the backs are drawn by tools/cards.js, tools/deck.js turns
them over, and the font inside holds only the characters they use. With --png, also save every face as a 2100 by 1200 picture
in build/field-mono/cards. With --video, also save each card there as a short looping film that turns itself over (needs ffmpeg).

    PYTHONPATH=. uv run python tools/cards.py
    PYTHONPATH=. uv run --with playwright python tools/cards.py --png --video
"""
import base64, io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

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

# One loop: the front moves, the card turns, the back holds still long enough to read, and it turns again. Time on the front runs
# straight through the join, so the last frame leads into the first, and the first is the moment the pictures show.
FPS, SECONDS = 30, 12
STAGE = """k => {
  const W = 1640, ground = { Y: '#00583f', T: '#2036e6', i: '#ff6a13' };
  Object.defineProperty(window, 'devicePixelRatio', { value: 2, configurable: true });
  document.body.innerHTML = '<div class="deck" style="--w:1640px;position:absolute;inset:0;display:block;padding:0;overflow:visible"><button style="position:absolute;left:140px;top:131px"><span style="transition:none"><canvas></canvas><canvas></canvas></span></button></div>';
  document.body.style.cssText = 'transition:none;background:' + ground[k];
  const [front, back] = document.querySelectorAll('canvas'), wide = Math.ceil(W * 2 / 77.78) * 77.78 / 2, world = makeWorld({ querySelector: () => front, clientWidth: wide, clientHeight: wide / 1.75, card: true });
  world.show(WORLDS[k]); back.width = front.width; back.height = front.height; drawBack(k, back);
  const ease = x => (x = Math.max(0, Math.min(1, x)), x < .5 ? 4 * x ** 3 : 1 - (2 - 2 * x) ** 3 / 2);
  window.film = s => { world.draw(START[k] + (s > 7 ? s - 12 : s) * 1000 / 260); document.querySelector('span').style.setProperty('--turn', 180 * (ease((s - 4) / .9) + ease((s - 10) / .9)) + 'deg') }
}"""


def film(k):
    from playwright.sync_api import sync_playwright
    out = os.path.join(OUT, 'cards', 'field-mono-%s.mp4' % k)
    code = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'png', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                             '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        tab = p.chromium.launch(channel='chrome').new_page(viewport={'width': 1920, 'height': 1200}); tab.goto('file://' + path); tab.wait_for_timeout(600); tab.evaluate(STAGE, k)
        for i in range(FPS * SECONDS):
            tab.evaluate('s => film(s)', i / FPS); code.stdin.write(tab.screenshot())
    code.stdin.close()
    if code.wait(): sys.exit('ffmpeg could not write ' + out)
    return 'build/field-mono/cards/field-mono-%s.mp4 %.1f MB' % (k, os.path.getsize(out) / 1e6)


if '--video' in sys.argv:
    os.makedirs(os.path.join(OUT, 'cards'), exist_ok=True)
    with ThreadPoolExecutor(3) as pool: print(*pool.map(film, 'YTi'), sep='\n')
