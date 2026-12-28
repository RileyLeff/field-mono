"""Write build/field-mono/specimen.html from the web fonts that build_mono.py made.

    PYTHONPATH=. uv run python tools/monopage.py
"""
import base64, json, os, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from fontTools.ttLib import TTFont
from fieldtype import fieldmono as F
from samples import CODE, HL_JS

OUT = os.path.join(ROOT, 'build', 'field-mono')
enc = lambda name: base64.b64encode(open(os.path.join(OUT, 'web', name), 'rb').read()).decode()
FACES = ''.join('@font-face{font-family:"Field Mono";font-weight:300 700;font-style:%s;src:url(data:font/woff2;base64,%s) format("woff2")}\n' % (st, enc(f))
                for st, f in (('normal', 'FieldMono-Variable.woff2'), ('italic', 'FieldMono-Italic-Variable.woff2')))
CMAP = sorted(TTFont(os.path.join(OUT, 'variable', 'FieldMono[wght].ttf')).getBestCmap())


def group(c):
    ch = chr(c)
    if 0x2800 <= c < 0x2900: return 'Braille'
    if 0x2500 <= c < 0x25A0 or 0xE000 <= c < 0xF900: return 'Boxes and blocks'
    if 0x21 <= c < 0x7F: return 'Basic'
    if 0x370 <= c < 0x400: return 'Greek'
    if unicodedata.category(ch)[0] == 'L' and c != 0xAA and c != 0xBA: return 'Accented'
    return 'Symbols'


GROUPS = {k: '' for k in ('Basic', 'Accented', 'Greek', 'Symbols', 'Boxes and blocks', 'Braille')}
for c in CMAP:
    if c > 0x20 and unicodedata.category(chr(c)) not in ('Zs', 'Cf', 'Cc') and c != 0x2800: GROUPS[group(c)] += chr(c)
NAMES = {chr(c): unicodedata.name(chr(c), 'Powerline symbol').lower() for c in CMAP}
WEIGHTS = {'Light': 300, 'Regular': 400, 'Medium': 500, 'Semibold': 600, 'Bold': 700}
LEFT = ['▸ src/', '  ├── clean.py', '  ├── fieldmono.py', '  ├── fieldmono_signs.py', '  └── fieldmono_symbols.py', '▾ tools/', '  └── check_mono.py  ✓']
RIGHT = ['sap flux  g m⁻² s⁻¹', '40 ┤           ⣀⣤⣶⣿⣿⣶⣤⣀', '20 ┤       ⢀⣠⣾⣿⣿⣿⣿⣿⣿⣿⣿⣷⣄⡀', ' 0 ┼──┴──┴──┴──┴──┴──┴──┴──┴──', '      06    12    18    24', '', '❯ λ x → ∑ xᵢ ≥ 0'.replace('ᵢ', '²')]
STAT = [('build ██████████████████ 100%', 'cpu ▁▂▃▅▇█▇▅▃▂▁▂▃▅▇█▇▅▃▂ 62%'), ('check ████████████▓▒░░░░  72%', 'mem ▂▂▃▃▄▄▅▅▆▆▇▇▇▆▆▅▅▄▄▃ 48%')]
A, B = 32, 34
row = lambda l, r: '│ %s │ %s │' % (l.ljust(A - 2), r.ljust(B - 2))
TERM = '\n'.join(['┌─ field ' + '─' * (A - 8) + '┬' + '─' * B + '┐', *map(row, LEFT, RIGHT), '├' + '─' * A + '┼' + '─' * B + '┤',
                  *(row(*x) for x in STAT), '└' + '─' * A + '┴' + '─' * B + '┘'])
assert len({len(l) for l in TERM.split('\n')}) == 1
TERM = ''.join(ch if ord(ch) in CMAP or ch in ' \n' else sys.exit('not in the font: ' + ch) for ch in TERM)

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Field Mono specimen</title>
<meta name="claude:search" content="Type specimen for Field Mono, a monospaced font for code. Change the weight, size and slant, read code samples at real sizes, and open any character in a large close-up viewer.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
__FACES__:root{color-scheme:light dark;--bg:light-dark(#d5d2c6,#1c1d1b);--panel:light-dark(#e4e1d7,#262724);--ink:light-dark(#171815,#e6e3d8);--soft:light-dark(#55564e,#a3a297);--line:light-dark(#a9a698,#45463f);--hot:light-dark(#b83a0c,#ff7a45);
--hk:light-dark(#8a2b06,#ff9a6e);--hs:light-dark(#2d5a35,#9ac79a);--hc:light-dark(#6a6b61,#8b8b80);--hn:light-dark(#1d4f80,#8dbbe6);--ht:light-dark(#1d4f80,#8dbbe6);--hf:light-dark(#171815,#e6e3d8);--w:400;--st:normal;--sz:15px}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:400 15px/1.55 "Field Mono",ui-monospace,Menlo,monospace;font-variant-ligatures:none;overflow-x:clip}
.in{max-width:1240px;margin:0 auto;padding:0 clamp(16px,3vw,32px)}
h1{font-size:clamp(20px,2.4vw,26px);font-weight:600;line-height:1.2;margin:0}
h2{font-size:clamp(22px,2.8vw,30px);font-weight:500;line-height:1.15;margin:0 0 6px}
p{margin:0;max-width:64ch;color:var(--soft)}
header{padding:28px 0 0}
.big{font-weight:var(--w);font-style:var(--st);font-size:min(25.8vw,320px);line-height:1.06;margin:4px 0 0;padding-bottom:.06em;white-space:nowrap;display:block;outline:none;letter-spacing:0}
.big+.big{margin:0}
.ctl{position:sticky;top:0;z-index:3;background:var(--ink);color:var(--bg);margin-top:24px}
.ctl .in{display:flex;flex-wrap:wrap;gap:4px 24px;align-items:center;padding-block:6px}
.ctl label{display:flex;gap:10px;align-items:center;min-height:44px}
input[type=range]{width:min(230px,42vw);accent-color:var(--hot)}input[type=checkbox]{width:18px;height:18px;margin:0;accent-color:var(--hot)}
output{min-width:4ch}
section{padding:56px 0 0}section:last-of-type{padding-bottom:72px}
.tabs{display:flex;flex-wrap:wrap;gap:0 4px;margin:14px 0 0}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
.tabs button{min-height:44px;padding:0 14px;border-bottom:3px solid transparent}.tabs button[aria-pressed=true]{border-color:var(--hot);font-weight:600}
:focus-visible{outline:3px solid var(--hot);outline-offset:-3px}
pre{margin:0;font:inherit;overflow-x:auto;white-space:pre}
.live{font-weight:var(--w);font-style:var(--st);font-size:var(--sz)}
.box{background:var(--panel);padding:clamp(14px,2.4vw,28px)}
.hk{color:var(--hk)}.hs{color:var(--hs)}.hc{color:var(--hc)}.hn{color:var(--hn)}.ht{color:var(--ht)}
.sizes div{display:grid;grid-template-columns:64px minmax(0,1fr);align-items:baseline;border-top:1px solid var(--line);padding:9px 0}.sizes{margin-top:18px}.sizes span{color:var(--soft);font-size:14px}
.sizes pre{font-weight:var(--w);font-style:var(--st)}
.prose{margin-top:18px;font-weight:var(--w);font-style:var(--st)}.prose p{color:var(--ink);max-width:none;outline-offset:6px;text-wrap:pretty}.prose p+p{margin-top:28px}
.p1{font-size:clamp(34px,5.4vw,68px);line-height:1.16}.p2{font-size:clamp(20px,2.1vw,26px);line-height:1.45}.p3{font-size:16px;line-height:1.6}.prose .p2{max-width:58ch}.prose .p3{max-width:72ch}
.wts{margin-top:18px}.wts div{font-size:min(4.6vw,58px);line-height:1.28;white-space:pre}
.view{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:0 28px;margin-top:4px;align-items:start}
.one{position:sticky;top:68px;background:var(--panel);overflow:hidden}
.one b{display:block;text-align:center;font-weight:var(--w);font-style:var(--st);font-size:min(36vw,440px);line-height:1.22}
.one i{position:absolute;left:0;right:0;border-top:1px solid var(--hot);opacity:.55}
.one p{padding:0 16px 14px;font-size:14px;overflow-wrap:anywhere}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(46px,1fr));align-content:start;max-height:690px;overflow-y:auto}
.grid button{height:52px;font-size:25px;line-height:1;font-weight:var(--w);font-style:var(--st);padding:0}
.grid button:hover{background:var(--panel)}.grid button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
.term{background:#171815;color:#e6e3d8;font-size:min(2.18vw,27px);line-height:1.22;padding:clamp(12px,2.6vw,32px)}
@media(max-width:760px){.view{grid-template-columns:minmax(0,1fr)}.one{position:relative;top:0}.one b{font-size:62vw}.ctl{position:static}.grid{max-height:420px}}
</style></head><body>
<header><div class="in">
<h1>Field Mono</h1><p>A monospaced font for code. Five weights, upright and italic, __COUNT__ characters. Type over the letters.</p>
<span class="big" contenteditable="true" spellcheck="false" role="textbox" aria-label="Sample letters, editable">Rag2Kf</span>
</div></header>
<div class="ctl"><div class="in">
<label for="wt">Weight <input type="range" id="wt" min="300" max="700" step="1" value="400"><output id="wto" for="wt">400</output></label>
<label for="sz">Code size <input type="range" id="sz" min="9" max="40" step="1" value="15"><output id="szo" for="sz">15px</output></label>
<label for="it"><input type="checkbox" id="it"> Italic</label>
<label for="lg"><input type="checkbox" id="lg"> Ligatures</label>
</div></div>
<main class="in">
<section><h2>Code</h2><div class="tabs" id="langs" role="group" aria-label="Language"></div><div class="box"><pre class="live" id="code"></pre></div></section>
<section><h2>Small sizes</h2><p>The installed files are hinted for low-resolution screens; this page shows the variable font. The weight and italic controls apply here too.</p><div class="sizes" id="sizes"></div></section>
<section><h2>Every character</h2><p>Pick one to see it close up. The lines mark ascender, capital, lowercase, baseline and descender.</p>
<div class="tabs" id="groups" role="group" aria-label="Character set"></div>
<div class="view"><div class="one" id="one"><b id="glyph"></b><p id="gname"></p></div><div class="grid" id="grid"></div></div></section>
<section><h2>Prose</h2><p>The weight and italic controls apply here too. Type over any of it.</p><div class="prose" id="prose">
<p class="p1" contenteditable="true" spellcheck="false">Take the #7 bus to pier #42 &amp; ask for ~3 crates.</p>
<p class="p2" contenteditable="true" spellcheck="false">Issue #108 has been open since March. Somebody tagged it #wontfix, somebody else tagged it #someday, and the C# team &amp; the web team each think it belongs to the other.</p>
<p class="p3" contenteditable="true" spellcheck="false">Room #3 is quiet at that hour. The heater ticks, the window fogs, and the old terminal in the corner prints its #1 complaint: disk is ~95% full {again}. We clear the logs, note it on card #16, and go back to arguing about whether a # is a hash, a pound or a number sign. It was all three before it was a hashtag.</p>
</div></section>
<section><h2>Weights</h2><div class="wts" id="wts"></div></section>
<section><h2>Terminal</h2><p>Lines and blocks join between rows and columns.</p></section>
</main>
<div class="term"><div class="in"><pre>__TERM__</pre></div></div>
<script>{
const $=i=>document.getElementById(i),root=document.documentElement.style,CODE=__CODE__,GROUPS=__GROUPS__,NAMES=__NAMES__,W=__WEIGHTS__;
__HL__
const tabs=(box,names,pick)=>{box.innerHTML=names.map(n=>`<button type="button">${esc(n)}</button>`).join('');const bs=[...box.children];
 bs.forEach((b,i)=>b.addEventListener('click',()=>go(i)));function go(i){bs.forEach((b,j)=>b.setAttribute('aria-pressed',i===j));pick(i)}go(0)};
const set=()=>{root.setProperty('--w',$('wt').value);$('wto').textContent=$('wt').value;root.setProperty('--sz',$('sz').value+'px');$('szo').textContent=$('sz').value+'px';
 root.setProperty('--st',$('it').checked?'italic':'normal');document.querySelectorAll('.live,.sizes pre').forEach(e=>e.style.fontFeatureSettings=$('lg').checked?'"dlig"':'normal')};
$('sizes').innerHTML=[10,11,12,13,14,16,18].map(s=>`<div><span>${s}px</span><pre style="font-size:${s}px">if (count[i] != 0x1F &amp;&amp; !done) { return "O0 1lI| 5S 8B {}[]()"; }  // illicit jumps, quarterly</pre></div>`).join('');
$('wts').innerHTML=Object.entries(W).map(([n,w])=>`<div style="font-weight:${w}">${n.padEnd(9)} main() <em>italic(&amp;self)</em></div>`).join('');
tabs($('langs'),CODE.map(c=>c[0]),i=>{$('code').innerHTML=hl(CODE[i][1],CODE[i][2])});
const show=b=>{$('grid').querySelector('[aria-pressed=true]')?.setAttribute('aria-pressed','false');b.setAttribute('aria-pressed','true');const c=b.textContent;$('glyph').textContent=c;
 $('gname').textContent='U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')+'  '+NAMES[c]};
tabs($('groups'),Object.keys(GROUPS),i=>{$('grid').innerHTML=[...Object.values(GROUPS)[i]].map(c=>`<button type="button">${esc(c)}</button>`).join('');$('grid').scrollTop=0;
 show($('grid').children[i?0:32])});
$('grid').addEventListener('click',e=>{const b=e.target.closest('button');if(b)show(b)});
for(const y of [740,700,520,0,-220]){const l=document.createElement('i');l.dataset.y=y;$('one').append(l)}
// the line box is 1220 tall, from 960 above the baseline to 260 below it
const rule=()=>{const s=parseFloat(getComputedStyle($('glyph')).fontSize);document.querySelectorAll('#one i').forEach(l=>l.style.top=(960-l.dataset.y)/1000*s+'px')};
const ro=new ResizeObserver(rule);ro.observe($('glyph'));
['wt','sz','it','lg'].forEach(i=>$(i).addEventListener('input',set));set();
}</script>
<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,ids=['wt','sz','it','lg'];h?.snapshot(()=>ids.map(i=>v($(i))));h?.ready(d=>{if(Array.isArray(d))ids.forEach((i,n)=>{const e=$(i);if(typeof d[n]==='boolean')e.checked=d[n];else if(d[n])e.value=d[n];e.dispatchEvent(new Event('input',{bubbles:true}))})})</script>
</body></html>
"""

js = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
html = HTML
for k, v in (('FACES', FACES), ('COUNT', str(len(CMAP))), ('TERM', esc(TERM)), ('HL', HL_JS), ('CODE', js(CODE)), ('GROUPS', js(GROUPS)), ('NAMES', js(NAMES)), ('WEIGHTS', js(WEIGHTS))):
    html = html.replace('__%s__' % k, v)
out = os.path.join(OUT, 'specimen.html')
open(out, 'w').write(html)
print(os.path.relpath(out, ROOT), len(html))
