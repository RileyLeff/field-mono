"""Write build/field-sans-specimen.html: Field Sans, upright and italic, from its two variable fonts."""
import base64, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from fieldtype import mono, sans, serif
from samples import CODE, HL_JS

enc = lambda path: base64.b64encode(open(path, 'rb').read()).decode()
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
WEIGHTS = {n: w for n, (w, _) in sans.WEIGHTS.items()}
FACES = ''.join('@font-face { font-family:"Field Sans"; font-weight:300 900; font-style:%s; src:url(data:font/ttf;base64,%s) format("truetype"); }\n'
                % (st, enc(os.path.join(ROOT, 'build', f))) for st, f in (('normal', 'FieldSans-Variable.ttf'), ('italic', 'FieldSans-Italic-Variable.ttf')))
MONO = ''.join('@font-face { font-family:"Field Mono"; font-weight:300 700; font-style:%s; src:url(data:font/woff2;base64,%s) format("woff2"); }\n'
               % (st, enc(os.path.join(ROOT, 'build', 'field-mono', 'web', f))) for st, f in (('normal', 'FieldMono-Variable.woff2'), ('italic', 'FieldMono-Italic-Variable.woff2')))
SERIF = ''.join('@font-face { font-family:"Field Serif"; font-weight:%d; font-style:%s; src:url(data:font/otf;base64,%s) format("opentype"); }\n'
                % (w, st, enc(os.path.join(ROOT, 'build', 'FieldSerif-%s.otf' % (n + suf if n != 'Regular' or not suf else 'Italic'))))
                for n, (w, _) in serif.WEIGHTS.items() for st, suf in (('normal', ''), ('italic', 'Italic')))
MONOMAX = 700      # the mono stops at Bold
WBTN = ''.join('<button type="button" data-w="%d" aria-pressed="%s"%s>%s</button>' % (w, 'true' if w == 400 else 'false', ' class="so"' if w > MONOMAX else '', n)
               for n, w in WEIGHTS.items())
PAIRS = [('i j l', 'the slabs that filled their cells are gone; l keeps its foot'), ('f t r', 'shorter bars and a shorter arm'),
         ('g j Q', 'folds round out a little; Q takes a plain diagonal tail'),
         ('m w', 'room for three stems and four diagonals'), ('M W', 'the same for the capitals'),
         ('I J 1 0', 'no serifs, no slash')]
PAIRROWS = ''.join('<div class="pr"><div class="m">%s</div><div class="s">%s</div><p>%s</p></div>' % (esc(a), esc(a), esc(b)) for a, b in PAIRS)
WATER = ''.join('<div class="wl%s" style="font-weight:%d"><span class="eyebrow">%s %d</span>Sap rises through the xylem at dawn</div>' % (' so' if w > MONOMAX else '', w, n, w)
                for n, w in WEIGHTS.items())
TEXT = ('Sap moves upward through the xylem when water evaporates from the leaves. A heated probe and an unheated one sit '
        'a few centimetres apart in the trunk, and the temperature difference between them falls as flow rises. Over a day '
        'the curve follows the sun: flat before dawn, a steep climb through the morning, a long plateau, and a slow return '
        'after dusk. Typical values for a mature oak run from 0 to 45 g per square metre per second.')
SIZES = ''.join('<div class="tx" style="font-size:%dpx"><span class="eyebrow">%d px</span><p>%s</p></div>' % (s, s, TEXT) for s in (28, 20, 16, 13))
GUJ = [('ગુજરાતી', 'Gujarati'), ('નમસ્તે, કેમ છો?', 'Hello, how are you?'), ('પ્રેમ અને શાંતિ', 'Love and peace'),
       ('ક્ષેત્ર · જ્ઞાન · શ્રી · ત્રણ', 'Conjuncts with shapes of their own')]
GUJROWS = ''.join('<div class="wl" lang="gu"><span class="eyebrow" lang="en">%s</span>%s</div>' % (b, a) for a, b in GUJ)
GUJSET = ('અ આ ઇ ઈ ઉ ઊ ઋ એ ઐ ઓ ઔ અં અઃ\nક ખ ગ ઘ ઙ ચ છ જ ઝ ઞ ટ ઠ ડ ઢ ણ\nત થ દ ધ ન પ ફ બ ભ મ ય ર લ વ\nશ ષ સ હ ળ ક્ષ જ્ઞ ૐ\n'
          'કા કિ કી કુ કૂ કૃ કે કૈ કો કૌ કં ર્ક ક્ર\n૦ ૧ ૨ ૩ ૪ ૫ ૬ ૭ ૮ ૯')
GLYPHS = ('ABCDEFGHIJKLMNOPQRSTUVWXYZ\nabcdefghijklmnopqrstuvwxyz\n0123456789 .,:;!? \'"` ‘’“” –—…·• ()[]{} /\\|-_ +=<>~^ *#%&@$\n'
          'ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞ\nàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿß\nĄĆĘŁŃŚŹŻ ąćęłńśźż ČĎĚŇŘŠŤŽŮ čďěňřšťžů ĞİŞ ğış ŐŰ őű Œœ')

HTML = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Field Sans Specimen</title>
<meta name="claude:search" content="Type specimen for the Field family: Field Sans with Gujarati, next to Field Mono and Field Serif. Change the weight, size and slant and look at any letter up close.">
<meta name="claude:viewport-fit-sides" content="cover">
<style>
__FACES__
__MONO__
__SERIF__:root { --bg:#F2F4F1; --surface:#FBFCFA; --ink:#18211D; --muted:#5A6760; --rule:#D3DAD5; --accent:#0F5E8C;
  --ui:"Field Sans",system-ui,sans-serif; --label:"Field Mono",ui-monospace,Menlo,monospace; --serif:"Field Serif",Charter,Georgia,serif; --face:var(--ui); --hk:#7A3E9D; --hs:#2F6F3E; --hc:#7C8A83; --hn:#A5531B; --ht:#0F5E8C; --hf:#8A5A00; --wt:400; --kern:normal; --ital:normal; }
:root[data-face="mono"] { --face:var(--label); } :root[data-face="serif"] { --face:var(--serif); }
:root[data-face="mono"] .so, :root[data-face="serif"] .so { display:none; }
.serif { font-family:var(--serif); } .serif .big { font-size:clamp(34px,7vw,72px); line-height:1.08; margin:0 0 14px; max-width:none; } .serif p { font-size:21px; line-height:1.45; } .serif .it { font-style:italic; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; --hk:#C79BE8; --hs:#8FCB9B; --hc:#76847C; --hn:#E8A66B; --ht:#6DB6E0; --hf:#E3C678; color-scheme:dark } }
:root[data-theme="dark"] { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; --hk:#C79BE8; --hs:#8FCB9B; --hc:#76847C; --hn:#E8A66B; --ht:#6DB6E0; --hf:#E3C678; color-scheme:dark }
body { margin:0; background:var(--bg); color:var(--ink); font:17px/1.5 var(--ui); font-kerning:var(--kern); }
.wrap { max-width:980px; margin:0 auto; padding-block:40px 96px; padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); }
h1 { font:700 clamp(56px,13vw,148px)/0.95 var(--ui); letter-spacing:-0.02em; margin:6px 0 20px; }
h2 { font:600 clamp(22px,3vw,28px)/1.2 var(--ui); margin:0 0 8px; text-wrap:balance; }
p { margin:0 0 12px; max-width:66ch; }
section { margin-top:64px; }
.eyebrow { display:block; font:500 12px/1.3 var(--label); letter-spacing:0.06em; text-transform:uppercase; color:var(--muted); margin:0 0 6px; }
.bar { position:sticky; top:0; z-index:2; display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; font:500 12px var(--label); background:var(--bg); border-bottom:1px solid var(--rule); padding:10px 0; margin-top:28px; }
.bar label { color:var(--muted); } .bar .chk { display:flex; gap:5px; align-items:center; color:var(--ink); cursor:pointer; }
.seg { display:flex; flex-wrap:wrap; gap:4px; }
.seg button { font:500 12px var(--label); color:var(--ink); background:var(--surface); border:1px solid var(--rule); border-radius:2px; padding:5px 9px; cursor:pointer; }
.seg button:hover { border-color:var(--muted); } .seg button[aria-pressed=true] { background:var(--ink); color:var(--bg); border-color:var(--ink); }
button:focus-visible, input:focus-visible, [contenteditable]:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
input[type=range] { width:min(220px,50vw); accent-color:var(--accent); } input[type=checkbox] { accent-color:var(--accent); margin:0; }
.live { font-weight:var(--wt); font-style:var(--ital); }
.live, .faced { font-family:var(--face); } [lang=gu] { font-family:var(--ui); }
.huge { font:900 clamp(64px,17vw,190px)/0.88 var(--ui); letter-spacing:-0.02em; margin:18px 0; overflow-wrap:anywhere; }
.huge i { font-style:italic; }
#try { font-size:var(--sz,56px); line-height:1.12; background:var(--surface); border:1px solid var(--rule); padding:18px 20px; margin-top:18px; min-height:3em; overflow-wrap:anywhere; white-space:pre-wrap; }
.box { background:var(--surface); border:1px solid var(--rule); padding:16px 20px; margin:18px 0; }
.pr { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:0 20px; align-items:baseline; padding:10px 0; border-bottom:1px solid var(--rule); }
.pr:last-child { border-bottom:0; } .pr .m, .pr .s { font-size:clamp(40px,9vw,84px); line-height:1.15; white-space:nowrap; overflow:hidden; }
.pr .m { font-family:"Field Mono",monospace; color:var(--muted); } .pr p { grid-column:1 / -1; font-size:14px; color:var(--muted); margin:0; }
.cols { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:0 20px; } .cols .eyebrow { margin:0; }
.wl { font-size:clamp(24px,5.4vw,52px); line-height:1.15; padding:10px 0; border-bottom:1px solid var(--rule); overflow-wrap:anywhere; } .wl:last-child { border-bottom:0; }
.tx { padding:12px 0; border-bottom:1px solid var(--rule); line-height:1.45; } .tx:last-child { border-bottom:0; } .tx p { max-width:62ch; margin:0; }
.kern { font-size:clamp(30px,6.6vw,64px); line-height:1.2; overflow-wrap:anywhere; }
#gbox { font-family:var(--gface,var(--ui)); font-weight:var(--gwt,400); font-style:var(--gital,normal); overflow-x:auto; }
#gbox pre.gl { font-size:var(--gsz,34px); line-height:1.3; }
#gbar[data-face="mono"] .gso, #gbar[data-face="serif"] .gso { display:none; }
pre.gl { font:inherit; font-size:clamp(20px,3.6vw,34px); line-height:1.45; margin:0; white-space:pre-wrap; overflow-wrap:anywhere; }
.fig { font-size:clamp(18px,3vw,26px); line-height:1.5; } .fig td { padding:0 18px 0 0; text-align:right; } .fig td:first-child { text-align:left; color:var(--muted); } table { border-collapse:collapse; }
.code { display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; font:500 12px var(--label); margin-top:14px; }
#code { font-family:var(--label); font-size:clamp(12px,1.9vw,16px); line-height:1.55; margin:0; overflow-x:auto; tab-size:4; }
.hk { color:var(--hk); } .hs { color:var(--hs); } .hc { color:var(--hc); } .hn { color:var(--hn); } .ht { color:var(--ht); } .hf { color:var(--hf); }
ul { margin:0 0 12px; padding-left:20px; max-width:66ch; } li { margin-bottom:6px; }
</style>
<div class="wrap">
<header>
  <span class="eyebrow">Field type family · sans · first draft</span>
  <h1>Field Sans</h1>
  <p>The proportional sibling of Field Mono, drawn from the same skeletons: the same squared bowls, flat terminals and stroke weights, with every letter set on the width it wants. This page is set in it; the small labels are Field Mono.</p>
  <p>Seven weights, Light to Black, upright and italic, as two variable fonts or fourteen separate files. Full accented Latin, and a first Gujarati.</p>
</header>

<section id="viewer">
  <div class="bar">
    <div class="seg" id="fseg" role="group" aria-label="family"><button type="button" data-f="sans" aria-pressed="true">Sans</button><button type="button" data-f="serif" aria-pressed="false">Serif</button><button type="button" data-f="mono" aria-pressed="false">Mono</button></div>
    <div class="seg" id="wseg" role="group" aria-label="weight">__WBTN__</div>
    <label for="sz">size</label><input type="range" id="sz" min="14" max="160" step="1" value="56"><output id="szo" for="sz">56px</output>
    <label class="chk"><input type="checkbox" id="it"> italic</label>
    <label class="chk"><input type="checkbox" id="kn" checked> kerning</label>
  </div>
  <div id="try" class="live" contenteditable="true" spellcheck="false" aria-label="type here to try the font">Type here. “Wavy” Avocado Toast, Yorkville – 1024 fjords.</div>
</section>

<section>
  <h2>Field Serif, fourth draft</h2>
  <p>A book face on the family's skeletons, set against Times New Roman and New Computer Modern: hairline thins against full stems with a vertical stress, round bowls, long flat serifs, ball terminals, wide classical capitals, figures of its own, and a smaller x-height under tall capitals and ascenders. Five weights, Light to Bold, upright and italic. Pick Serif above to set the rest of the page's samples in it.</p>
  <div class="box serif">
    <p class="big">Sap rises through the xylem <span class="it">at dawn</span></p>
    <p>__SERIFTEXT__</p>
    <p class="it">__SERIFTEXT__</p>
    <p style="font-weight:700">Typical values for a mature oak run from 0 to 45 g per square metre per second. <span class="it">Quercus robur</span>, 2026.</p>
  </div>
</section>

<section>
  <h2>Black, for headlines</h2>
  <p>A sixth weight past Bold, meant to be set enormous. Counters close down and letters pack tight.</p>
  <div class="huge">Sap rises <i>at dawn</i></div>
</section>

<section>
  <h2>What changed from the mono</h2>
  <p>Most letters are the mono's own drawings; they were already close to a sans's proportions. These are the ones the fixed cell had shaped, redrawn.</p>
  <div class="box">
    <div class="cols"><span class="eyebrow">Field Mono</span><span class="eyebrow">Field Sans</span></div>
    __PAIRROWS__
  </div>
</section>

<section>
  <h2>Weights</h2>
  <div class="box faced">__WATER__</div>
</section>

<section>
  <h2>Italic</h2>
  <p>Slanted ten degrees, with a single-storey a, a d to match and an f that descends. Every weight has one.</p>
  <div class="box faced" style="font-style:italic">__ITAL__</div>
</section>

<section>
  <h2>Text</h2>
  <p>Set in the family and weight chosen above.</p>
  <div class="box live">__SIZES__</div>
</section>

<section>
  <h2>Code</h2>
  <p>Always Field Mono, in the weight and slant chosen above (it stops at Bold).</p>
  <div class="code">
    <div class="seg" id="cseg" role="group" aria-label="language">__CBTN__</div>
    <label class="chk"><input type="checkbox" id="hl" checked> syntax colors</label>
  </div>
  <div class="box live"><pre id="code" tabindex="0" aria-label="code sample"></pre></div>
</section>

<section>
  <h2>Spacing and kerning</h2>
  <p>Nothing here is spaced by hand yet. Each letter's sidebearings are measured from the shape of its sides, and pairs whose sides fit into one another are pulled together by a rule. Untick kerning above to see what the rule does.</p>
  <div class="box kern live">AVATAR Type Wave Yo. To Ty LTD P. F, r. fjord coffee illicit minimum WAVY Tokyo Kyoto “A” ‘T’ r—T</div>
</section>

<section>
  <h2>Figures</h2>
  <p>Figures and the maths signs share one width, so columns line up without a special setting.</p>
  <div class="box fig live"><table>
    <tr><td>Oak 12</td><td>1,024.50</td><td>+18.3%</td></tr>
    <tr><td>Beech 07</td><td>911.08</td><td>-2.7%</td></tr>
    <tr><td>Pine 31</td><td>47.11</td><td>+0.0%</td></tr>
  </table></div>
</section>

<section>
  <h2>Gujarati</h2>
  <p>The same strokes and squareness, with no headline, each letter hanging from its stem. Gujarati joins letters in ways Latin does not, and the font does that itself: a consonant followed by the joining sign loses its stem and leans on the next one (સ્ત), r before a consonant becomes a hook above it (ર્ક), r after one becomes a stroke under it (પ્ર), and vowel signs sit on the consonant's stem. Past Bold it gains weight more slowly than the Latin, to keep its counters open.</p>
  <div class="box live">__GUJROWS__</div>
  <div class="box live" lang="gu"><pre class="gl">__GUJSET__</pre></div>
</section>

<section>
  <h2>Glyphs</h2>
  <div class="bar" id="gbar">
    <div class="seg" id="gfseg" role="group" aria-label="glyph family"><button type="button" data-f="sans">Sans</button><button type="button" data-f="serif">Serif</button><button type="button" data-f="mono">Mono</button></div>
    <div class="seg" id="gwseg" role="group" aria-label="glyph weight">__GWBTN__</div>
    <label for="gsz">size</label><input type="range" id="gsz" min="16" max="400" step="1" value="34"><output id="gszo" for="gsz">34px</output>
    <label class="chk"><input type="checkbox" id="git"> italic</label>
  </div>
  <div class="box" id="gbox"><pre class="gl">__GLYPHS__</pre></div>
</section>

<section>
  <h2>Rough edges</h2>
  <ul>
    <li>Spacing and kerning are automatic. About seventy pairs were checked by eye and left alone; none is corrected by hand.</li>
    <li>Black is set to the proportions of other sans Blacks (stem a third of the x-height, round letters and figures widened to keep their counters). Still rough there: small kinks inside the counters of a and s, a tick under the arm of r, heavy quotes and parentheses, and no kerning by eye.</li>
    <li>Gujarati has been checked against a system font for structure, not read by a Gujarati reader. Letters without a stem (ક ટ ડ દ હ and others) have no joined forms yet, so pairs like દ્ધ and દ્વ show the joining sign instead; રુ, રૂ, જી and હૃ use the generic signs, not their traditional shapes; the flags of િ and ી are one length whatever the letter's width.</li>
    <li>Ticks on ď ť ľ overhang their width.</li>
    <li>The serif is a fourth draft. Its a, c, e, f, g, r, s, t and y are drawn as outlines at every weight; the other letters are still strokes with serifs. Its &amp;, G and the special letters (ß, æ, þ and others) are still the sans's shapes with the serif's contrast; the italic is the upright slanted with exit strokes, not yet a cursive of its own; it has no Gujarati and no variable font.</li>
  </ul>
</section>
</div>
<script>
(function () {
  var root = document.documentElement, st = {};
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  var seg = document.getElementById('wseg'), fseg = document.getElementById('fseg'), wt = 400, sz = document.getElementById('sz'), szo = document.getElementById('szo'), kn = document.getElementById('kn');
  function weight(w) {
    wt = +w; root.style.setProperty('--wt', w); put('fs-wt', w);
    Array.prototype.forEach.call(seg.children, function (b) { b.setAttribute('aria-pressed', b.dataset.w === String(w) ? 'true' : 'false'); });
  }
  function size() { root.style.setProperty('--sz', sz.value + 'px'); szo.textContent = sz.value + 'px'; put('fs-sz', sz.value); }
  function face(f) {
    root.dataset.face = f; put('fs-face', f);
    Array.prototype.forEach.call(fseg.children, function (b) { b.setAttribute('aria-pressed', b.dataset.f === f ? 'true' : 'false'); });
    if (f !== 'sans' && wt > __MONOMAX__) weight(__MONOMAX__);
  }
  fseg.addEventListener('click', function (e) { if (e.target.dataset.f) face(e.target.dataset.f); });
  var it = document.getElementById('it');
  function ital() { root.style.setProperty('--ital', it.checked ? 'italic' : 'normal'); }
  it.addEventListener('change', ital);
  function kern() { root.style.setProperty('--kern', kn.checked ? 'normal' : 'none'); }
  seg.addEventListener('click', function (e) { if (e.target.dataset.w) weight(e.target.dataset.w); });
  sz.addEventListener('input', size); kn.addEventListener('change', kern);
  var CODE = __CODE__, cseg = document.getElementById('cseg'), pre = document.getElementById('code'), hlc = document.getElementById('hl'), lang = 0;
__HL__  function code(i) {
    lang = CODE[i] ? +i : 0; put('fs-lang', lang);
    Array.prototype.forEach.call(cseg.children, function (b) { b.setAttribute('aria-pressed', +b.dataset.c === lang ? 'true' : 'false'); });
    if (hlc.checked) pre.innerHTML = hl(CODE[lang][1], CODE[lang][2]); else pre.textContent = CODE[lang][1];
  }
  cseg.addEventListener('click', function (e) { if (e.target.dataset.c) code(e.target.dataset.c); });
  hlc.addEventListener('change', function () { put('fs-hl', hlc.checked ? '1' : '0'); code(lang); });
  if (get('fs-hl') === '0') hlc.checked = false;
  code(get('fs-lang') || 0);
  var gbar = document.getElementById('gbar'), gbox = document.getElementById('gbox'), gf = document.getElementById('gfseg'), gw = document.getElementById('gwseg'), gsz = document.getElementById('gsz'), gszo = document.getElementById('gszo'), git = document.getElementById('git'), gwt = 400;
  function press(group, key, v) { Array.prototype.forEach.call(group.children, function (b) { b.setAttribute('aria-pressed', b.dataset[key] === String(v) ? 'true' : 'false'); }); }
  function gweight(w) { gwt = +w; gbox.style.setProperty('--gwt', w); put('fs-gwt', w); press(gw, 'w', w); }
  function gface(f) {
    gbar.dataset.face = f; put('fs-gface', f); press(gf, 'f', f);
    gbox.style.setProperty('--gface', 'var(--' + { sans: 'ui', serif: 'serif', mono: 'label' }[f] + ')');
    if (f !== 'sans' && gwt > __MONOMAX__) gweight(__MONOMAX__);
  }
  function gsize() { gbox.style.setProperty('--gsz', gsz.value + 'px'); gszo.textContent = gsz.value + 'px'; put('fs-gsz', gsz.value); }
  gf.addEventListener('click', function (e) { if (e.target.dataset.f) gface(e.target.dataset.f); });
  gw.addEventListener('click', function (e) { if (e.target.dataset.w) gweight(e.target.dataset.w); });
  gsz.addEventListener('input', gsize);
  git.addEventListener('change', function () { gbox.style.setProperty('--gital', git.checked ? 'italic' : 'normal'); });
  if (get('fs-gsz')) gsz.value = get('fs-gsz');
  gweight(get('fs-gwt') || 400); gface({ mono: 'mono', serif: 'serif' }[get('fs-gface')] || 'sans'); gsize();
  if (get('fs-sz')) sz.value = get('fs-sz');
  weight(get('fs-wt') || 400); face({ mono: 'mono', serif: 'serif' }[get('fs-face')] || 'sans'); size(); kern();
})();
</script>
"""

out = os.path.join(ROOT, 'build', 'field-sans-specimen.html')
html = (HTML.replace('__FACES__', FACES).replace('__CBTN__', ''.join('<button type="button" data-c="%d">%s</button>' % (i, c[0]) for i, c in enumerate(CODE)))
        .replace('__HL__', HL_JS).replace('__CODE__', json.dumps(CODE).replace('</', '<\\/')).replace('__SERIF__', SERIF).replace('__SERIFTEXT__', TEXT).replace('__MONO__', MONO).replace('__MONOMAX__', str(MONOMAX)).replace('__WBTN__', WBTN).replace('__GWBTN__', WBTN.replace('class="so"', 'class="gso"').replace(' aria-pressed="true"', '').replace(' aria-pressed="false"', '')).replace('__PAIRROWS__', PAIRROWS)
        .replace('__WATER__', WATER).replace('__SIZES__', SIZES).replace('__GLYPHS__', esc(GLYPHS)).replace('__GUJROWS__', GUJROWS).replace('__GUJSET__', GUJSET).replace('__ITAL__', WATER))
open(out, 'w').write(html)
print(out, len(html))
