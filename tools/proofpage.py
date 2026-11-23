"""Write build/field-mono-proof.html: Field Mono embedded, next to locally installed reference monos."""
import base64, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build
enc = lambda path: base64.b64encode(open(path, 'rb').read()).decode()
# The same drawings at other roundness levels, for comparison. The font itself is the old C2 step (2.40). (name, K, KC, bowl width, squareness of o)
STEPS = [('Square', 0.87, 0.86, 460, '3.26'), ('C1.5', 0.735, 0.715, 463, '2.57'), ('C3', 0.60, 0.58, 472, '2.08')]
FACES = ''.join('@font-face { font-family: "Field Mono %s"; src: url(data:font/otf;base64,%s) format("opentype"); }\n'
                % (n, enc(build.build('Field Mono ' + n.replace('.', 'p'), 'Regular', xscale=w / 444, K=k, KC=kc))) for n, k, kc, w, _ in STEPS)
STEP_OPTS = ''.join("<option value='\"Field Mono %s\"' data-s='%s'>Field Mono %s, squareness %s</option>" % (n, n, n, sq) for n, *_, sq in STEPS)
# Field Mono itself is embedded as the variable font; the viewer's weight slider runs along its weight axis.
WNAMES = json.dumps({w: n for n, w in build.mono.WEIGHTS.items()})
build.build()
import variable
b64 = enc(variable.build_variable())
b64i = enc(variable.build_variable(italic=True))

RUST = """impl<'a, T: Deref<Target = [u8]> + ?Sized> Probe<'a, T> {
    pub fn sap_flux(&self, dt: f64, k: f64) -> Result<f64, Error> {
        // Granier 1985: Fd = 119e-6 * K^1.231
        if dt <= 0.0 { return Err(Error::Probe(0x1F)); }
        Ok(119e-6 * k.powf(1.231))
    }
}

fn map<F, U>(self, f: F) -> Option<U>
where F: FnOnce(T) -> U + Send + 'static, U: Into<Box<dyn Any>> {}"""
PY = '''def sap_flux(dt, dt_max, k=119e-6):
    """Granier (1985) sap flux density."""
    K = (dt_max - dt) / dt
    return k * K ** 1.231

for probe in probes:
    print(probe.id, sap_flux(probe.dt, probe.dt_max))'''
JS_TEXT = '''const total = items.reduce((sum, { price, qty }) => sum + price * qty, 0);
export async function load(id: string): Promise<Probe | null> {
  const res = await fetch(`/api/probes/${id}?fields=dt,k`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return (await res.json()) as Probe;
}'''
SHELL = '''$ git log --oneline | head -3
9c583ed Carry flat-fold terminals into g, j, f, t, l, r
215da87 Readability pass
$ rg -n "fn \\w+<" src/ | wc -l && echo "ok: 100%" || exit 1
~/dev/font  main*  ->  uv run python build.py  # 0.42s'''
SETS = [
    ('glyphs', 'all glyphs', 'abcdefghijklm\nnopqrstuvwxyz\nABCDEFGHIJKLM\nNOPQRSTUVWXYZ\n0123456789\n.,:;!? \'"` ()[]{}<>\n/\\|-_+= *#%&@$^~'),
    ('fox', 'quick brown fox', 'The quick brown fox jumps over the lazy dog.\nSphinx of black quartz, judge my vow.\nPACK MY BOX WITH FIVE DOZEN LIQUOR JUGS.\n0123456789'),
    ('rust', 'rust', RUST, 'rust'), ('python', 'python', PY, 'py'), ('ts', 'typescript', JS_TEXT, 'ts'), ('shell', 'shell', SHELL, 'sh'),
    ('accents', 'accents', 'ÀÁÂÃÄÅ ÇÈÉÊË ÌÍÎÏ Ñ ÒÓÔÕÖØ ÙÚÛÜ Ý\nàáâãäå çèéêë ìíîï ñ òóôõöø ùúûü ýÿ\nĄĆĘŁŃÓŚŹŻ ąćęłńóśźż  ČĎĚŇŘŠŽŮ čěňřšžů\nĞİŞ ğış  ŐŰ őű  Đđ ¡¿  ß æÆ œŒ ð þÞ  ďťľ șț ģķļņ\n\nZażółć gęślą jaźń. Příliš žluťoučký kůň úpěl ďábelské ódy.\nEl pingüino Wenceslao hizo kilómetros bajo exhaustiva lluvia y frío.\nPortez ce vieux whisky au juge blond qui fume: déjà, où, naïve, garçon.\nFalsches Üben von Xylophonmusik quält jeden größeren Zwerg.\nPijamalı hasta yağız şoföre çabucak güvendi. Blåbærsyltetøy på flåten.'),
    ('liga', 'ligatures', 'Tick "ligatures" above to turn these on.\n\n->  =>  <-  ==  !=  ===  !==  <=  >=  ::  |>\n\nlet f = |x: u32| -> bool { x >= 10 && x != 42 };\nmatch std::env::var("HOME") { Ok(v) => v, Err(_) => exit(1) }\nif (a === b || c !== d) { xs.map(x => x * 2); }\nwhile i <= n { ch <- next(); data |> parse |> render; }\n\n====  ->>  <--  ::: stay as they are'),
    ('look', 'lookalikes', "0O 1lI| oce bdpq\nrn m  5S 2Z 8B 6b 9g\n<'a> :: -> => != <= {}\n,;.: '\"` ()[]{}"),
    ('prose', 'prose', 'Sap moves upward through the xylem when water evaporates from the leaves. A heated probe and an unheated one sit a few centimetres apart in the trunk, and the temperature difference between them falls as flow rises.\n\nTX-02 sap flux sensor, SN 00421, 3.3 V, 2026-11-22 14:05'),
]
# Open comparisons: (title, note, sample, [(label, {char in the sample: candidate glyph})]). The first option is the font as it is.
OPEN = [
]
def open_html():
    out = []
    for title, note, sample, opts in OPEN:
        chars = ''.join(dict.fromkeys(c for _, m in opts for c in m))
        cells = ''
        for i, (lab, m) in enumerate(opts):
            sub = lambda t: esc(''.join(m.get(c, c) for c in t))
            cells += ('<div class="cell%s"><p class="eyebrow">%s</p><div class="g field">%s</div><pre class="field c1">%s</pre><pre class="field c2">%s</pre></div>'
                      % (' ours' if i == 0 else '', esc(lab), sub(chars), sub(sample), sub(sample)))
        out.append('<h3>%s</h3><p>%s</p><div class="big3 open">%s</div>' % (esc(title), esc(note), cells))
    return ''.join(out) or '<p><em>Nothing is open right now.</em></p>'
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

HTML = r"""<title>Field Mono Proof</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Layout: one column; each test is the same text set three times, ours first, so the eye can drop straight down. */
@font-face { font-family: "Field Mono"; font-weight: 300 700; src: url(data:font/ttf;base64,__B64__) format("truetype"); }
@font-face { font-family: "Field Mono"; font-weight: 300 700; font-style: italic; src: url(data:font/ttf;base64,__B64I__) format("truetype"); }
__FACES__
:root { --bg:#F2F4F1; --surface:#FBFCFA; --ink:#18211D; --muted:#5A6760; --rule:#D3DAD5; --accent:#0F5E8C; --no:#A63D2F; --hk:#7A3E9D; --hs:#2F6F3E; --hc:#7C8A83; --hn:#A5531B; --ht:#0F5E8C; --hf:#8A5A00;
  --ui:"IBM Plex Sans",system-ui,sans-serif; --label:"IBM Plex Mono",ui-monospace,Menlo,monospace; --sz:13px; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; --no:#E88A7A; --hk:#C79BE8; --hs:#8FCB9B; --hc:#76847C; --hn:#E8A66B; --ht:#6DB6E0; --hf:#E3C678; color-scheme:dark } }
:root[data-theme="dark"] { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; --no:#E88A7A; --hk:#C79BE8; --hs:#8FCB9B; --hc:#76847C; --hn:#E8A66B; --ht:#6DB6E0; --hf:#E3C678; color-scheme:dark }
body { background:var(--bg); color:var(--ink); font:16px/1.55 var(--ui); }
.wrap { max-width:980px; margin:0 auto; padding-block:40px 96px; padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); }
h1 { font:600 clamp(30px,5vw,44px)/1.1 var(--ui); letter-spacing:-0.02em; margin:0 0 14px; }
h2 { font:600 clamp(21px,3vw,26px)/1.2 var(--ui); margin:0 0 8px; text-wrap:balance; }
p { margin:0 0 12px; max-width:68ch; }
section { margin-top:64px; }
.eyebrow { font:500 12px/1.3 var(--label); letter-spacing:0.08em; text-transform:uppercase; color:var(--muted); margin:0 0 4px; }
.stack { display:grid; gap:1px; background:var(--rule); border:1px solid var(--rule); margin:18px 0; }
.cell { background:var(--surface); padding:14px 16px; min-width:0; }
.cell .eyebrow { margin-bottom:8px; } .cell.ours .eyebrow { color:var(--accent); }
pre { margin:0; font-size:var(--sz); line-height:1.5; overflow-x:auto; }
.field { font-family:"Field Mono",monospace; }
.berk { font-family:"Berkeley Mono Trial","Berkeley Mono",monospace; }
.commit { font-family:"CommitMono",monospace; }
.missing { font:11px var(--label); color:var(--no); }
.ctl { display:flex; flex-wrap:wrap; gap:10px 14px; align-items:center; font:500 12px var(--label); margin:14px 0 0; }
input[type=range] { width:min(260px,60vw); accent-color:var(--accent); }
.sheet { font-family:"Field Mono",monospace; font-size:clamp(26px,6.4vw,64px); line-height:1.3; overflow-wrap:anywhere; background:var(--surface); border:1px solid var(--rule); padding:16px 18px; margin:18px 0; }
.big3 { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:1px; background:var(--rule); border:1px solid var(--rule); margin:18px 0; }
.big3 .s { font-size:clamp(40px,7vw,64px); line-height:1.2; overflow-wrap:anywhere; }
.bar { position:sticky; top:0; z-index:2; display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; font:500 12px var(--label); background:var(--bg); border-bottom:1px solid var(--rule); padding:10px 0; margin:14px 0 0; }
.bar fieldset { display:flex; flex-wrap:wrap; flex-basis:100%; gap:6px 14px; align-items:center; border:0; padding:0; margin:0; } .bar legend { float:left; padding:0; margin-right:12px; color:var(--muted); }
.bar label { color:var(--muted); } .bar fieldset label { color:var(--ink); display:flex; gap:5px; align-items:center; cursor:pointer; }
select { font:500 13px var(--label); color:var(--ink); background:var(--surface); border:1px solid var(--rule); border-radius:2px; padding:5px 8px; }
input[type=radio] { accent-color:var(--accent); margin:0; }
.vfont, .vfont pre { font-family:var(--vf,"Field Mono"),monospace; } #viewer pre, #viewer textarea { font-size:var(--vsz,16px); font-weight:var(--vwt,400); font-style:var(--vst,normal); font-feature-settings:var(--vlig,normal); }
#viewer .missing { margin:8px 0 0; min-height:1em; } #vpre { white-space:pre-wrap; overflow-wrap:anywhere; overflow-x:visible; line-height:1.45; background:var(--surface); border:1px solid var(--rule); padding:16px 18px; margin-top:18px; min-height:40vh; } section#viewer { margin-top:8px; } #viewer textarea { min-height:40vh; }
textarea { width:100%; box-sizing:border-box; min-height:260px; margin-top:18px; padding:12px 14px; line-height:1.5; color:var(--ink); background:var(--surface); border:1px solid var(--rule); border-radius:2px; resize:vertical; }
textarea:focus-visible, input:focus-visible, select:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
.tw { overflow-x:auto; margin:18px 0; }
table { border-collapse:collapse; font:13px/1.4 var(--label); font-variant-numeric:tabular-nums; min-width:560px; }
th, td { text-align:right; padding:6px 12px; border-bottom:1px solid var(--rule); white-space:nowrap; }
th:first-child, td:first-child { text-align:left; } th { color:var(--muted); font-weight:500; } tr.ours td { color:var(--accent); font-weight:500; }
h3 { font:600 17px/1.3 var(--ui); margin:28px 0 4px; } .open .g { font-size:clamp(72px,12vw,120px); line-height:1.15; } .open pre { white-space:pre-wrap; overflow-wrap:anywhere; } .open .c1 { font-size:22px; margin-top:10px; } .open .c2 { font-size:14px; margin-top:6px; }
.hk { color:var(--hk); } .hs { color:var(--hs); } .hc { color:var(--hc); } .hn { color:var(--hn); } .ht { color:var(--ht); } .hf { color:var(--hf); }
.seg { display:flex; flex-wrap:wrap; flex-basis:100%; gap:4px; align-items:center; } .seg .lg { color:var(--muted); margin-right:8px; }
.seg button { font:500 12px var(--label); color:var(--ink); background:var(--surface); border:1px solid var(--rule); border-radius:2px; padding:5px 9px; cursor:pointer; }
.seg button:hover { border-color:var(--muted); } .seg button[aria-pressed=true] { background:var(--ink); color:var(--bg); border-color:var(--ink); }
.seg button:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
.bar .chk { display:flex; gap:5px; align-items:center; color:var(--ink); cursor:pointer; } input[type=checkbox] { accent-color:var(--accent); margin:0; }
ul { margin:0 0 12px; padding-left:20px; max-width:68ch; } li { margin-bottom:6px; }
</style>
<div class="wrap">
<header>
  <p class="eyebrow">Field type family · mono · draft 2</p>
  <h1>Field Mono Proof</h1>
  <p>All 95 ASCII characters, one weight. Pick a font, a size and a text. With a font button focused, the left and right arrow keys flip between fonts. Fonts other than Field Mono and IBM Plex Mono are read from this device.</p>
  <p>Field Mono now sits between Berkeley and Commit in roundness (the step that was called C2). Square is the previous, Berkeley-like version; C1.5 and C3 are one step squarer and one step rounder than the font, kept for comparison.</p>
  <p>Berkeley's trial font deliberately swaps a few characters (0 becomes O, / becomes \, * becomes #). That is the trial, not a bug here.</p>
</header>

<section id="viewer">
  <div class="bar">
    <div class="seg" id="vseg" role="group" aria-label="font"><span class="lg">font</span></div>
    <select id="vfont" hidden>
      <option value='"Field Mono"' data-s="Field">Field Mono</option>
      __STEP_OPTS__
      <option value='"Berkeley Mono Trial","Berkeley Mono"' data-s="Berkeley">Berkeley Mono</option>
      <option value='"CommitMono","Commit Mono"' data-s="Commit">Commit Mono</option>
      <option value='"Geist Mono"' data-s="Geist">Geist Mono</option>
      <option value='"SF Mono","SFMono-Regular"' data-s="SF">SF Mono</option>
      <option value='"IBM Plex Mono"' data-s="Plex">IBM Plex Mono</option>
    </select>
    <label for="vsz">size</label><input type="range" id="vsz" min="10" max="96" step="1" value="18"><output id="vszo" for="vsz">18px</output>
    <label for="vwt">weight</label><input type="range" id="vwt" min="300" max="700" step="10" value="400"><output id="vwto" for="vwt">Regular</output>
    <label class="chk"><input type="checkbox" id="vit"> italic</label>
    <label class="chk"><input type="checkbox" id="vlg"> ligatures</label>
    <label class="chk"><input type="checkbox" id="vhl" checked> syntax colors</label>
    <fieldset id="vsets"><legend>text</legend></fieldset>
  </div>
  <p class="missing" id="vmiss" role="status"></p>
  <pre id="vpre" class="vfont"></pre>
  <textarea id="try" class="vfont" aria-label="Custom text" spellcheck="false" hidden>Type anything here.</textarea>
</section>

<section id="open">
  <p class="eyebrow">Open comparisons</p>
  <h2>Glyphs still being decided</h2>
  <p>Each row shows what is in the font now next to the candidates, large and then in a line of code at 22px and 14px. These are always set in Field Mono.</p>
  __OPEN__
</section>

<section>
  <p class="eyebrow">Where the numbers came from</p>
  <h2>Measured, not guessed</h2>
  <p>I measured the monos on your Mac before drawing. All values are in thousandths of the font size. Squareness is the superellipse exponent of the lowercase o, the same number as the slider on the tour: 2 is an ellipse.</p>
  <div class="tw"><table>
    <tr><th>font</th><th>x-height</th><th>cap</th><th>ascender</th><th>descender</th><th>stem</th><th>o width</th><th>squareness</th></tr>
    <tr class="ours"><td>Field Mono</td><td>520</td><td>700</td><td>740</td><td>−220</td><td>84</td><td>466</td><td>2.40</td></tr>
    <tr><td>Berkeley Mono</td><td>522</td><td>680</td><td>728</td><td>−215</td><td>84</td><td>447</td><td>2.94</td></tr>
    <tr><td>Commit Mono</td><td>540</td><td>700</td><td>740</td><td>−200</td><td>84</td><td>472</td><td>2.08</td></tr>
    <tr><td>Geist Mono</td><td>530</td><td>710</td><td>710</td><td>−150</td><td>84</td><td>484</td><td>2.17</td></tr>
    <tr><td>SF Mono</td><td>530</td><td>705</td><td>738</td><td>−179</td><td>83</td><td>459</td><td>2.30</td></tr>
  </table></div>
  <p>Two things I learned. Your pick of 2.9 to 3.0 on the slider is almost exactly Berkeley's real number. And Commit Mono is barely squared at all: its o is close to a plain ellipse, and it feels square because the letters are wide.</p>
</section>

<section>
  <p class="eyebrow">What is different from Berkeley</p>
  <h2>The choices in this draft</h2>
  <ul>
    <li>Rounder than Berkeley and squarer than Commit, with Berkeley's stem weight and slightly wider bowls.</li>
    <li>Taller capitals and ascenders, so words have more outline.</li>
    <li>A slashed zero as wide and square as the O.</li>
    <li>Bowls on b, d, p, q, g and a thin slightly where they meet the stem, and shoulders on n, h, m and r thin where they branch.</li>
    <li>Heavier dots, colons and quote marks, and wide angle brackets that span most of the line height.</li>
    <li>The R leg keeps its full weight all the way up.</li>
  </ul>
  <p>Not done yet: only one weight, no italic, no ligatures, no accented letters, and no hinting, so it may look soft on a low-resolution monitor.</p>
</section>
</div>
<script>
(function () {
  var cv = document.createElement('canvas').getContext('2d');
  function has(name) {
    var s = 'mmmmmmmmlliWW@#0Oag', ok = false;
    ['monospace', 'serif'].forEach(function (b) { cv.font = '72px ' + b; var a = cv.measureText(s).width; cv.font = '72px "' + name + '", ' + b; if (cv.measureText(s).width !== a) ok = true; });
    return ok;
  }
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  var root = document.documentElement, vf = document.getElementById('vfont'), vs = document.getElementById('vsz'), vo = document.getElementById('vszo');
  var pre = document.getElementById('vpre'), miss = document.getElementById('vmiss'), ta = document.getElementById('try');
  function font() {
    root.style.setProperty('--vf', vf.value); put('fm-font', vf.selectedIndex);
    var names = vf.value.split(',').map(function (n) { return n.replace(/"/g, ''); });
    var apply = function () { miss.textContent = names.some(has) ? '' : names[0] + ' is not installed on this device, showing a fallback.'; };
    document.fonts && document.fonts.load ? document.fonts.load('16px ' + vf.value).then(apply, apply) : apply();
  }
  var vw = document.getElementById('vwt'), vwo = document.getElementById('vwto'), WN = __WNAMES__;
  function weight() { root.style.setProperty('--vwt', vw.value); vwo.textContent = vw.value + (WN[vw.value] ? ' ' + WN[vw.value] : ''); put('fm-weight', vw.value); }
  var vi = document.getElementById('vit');
  function ital() { root.style.setProperty('--vst', vi.checked ? 'italic' : 'normal'); put('fm-italic', vi.checked ? '1' : ''); }
  var vl = document.getElementById('vlg');
  function liga() { root.style.setProperty('--vlig', vl.checked ? '"dlig"' : 'normal'); put('fm-liga', vl.checked ? '1' : ''); }
  function size() { root.style.setProperty('--vsz', vs.value + 'px'); vo.textContent = vs.value + 'px'; put('fm-size', vs.value); }
  var SETS = __SETS__, box = document.getElementById('vsets');
  SETS.concat([['custom', 'custom', null]]).forEach(function (t) {
    var l = document.createElement('label'), r = document.createElement('input');
    r.type = 'radio'; r.name = 'vset'; r.value = t[0];
    l.appendChild(r); l.appendChild(document.createTextNode(' ' + t[1])); box.appendChild(l);
    r.addEventListener('change', function () { set(t[0]); });
  });
  var hlc = document.getElementById('vhl'), cur = null;
  var C = { sl: '\\/\\/.*', hash: '#.*', dq: '"(?:\\\\.|[^"\\\\])*"', sq: "'(?:\\\\.|[^'\\\\])*'" };
  var LANG = {
    rust: { c: C.sl, s: C.dq, x: "'[a-z_]+\\b(?!')", k: 'as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while' },
    py: { c: C.hash, s: '"{3}[\\s\\S]*?"{3}|' + C.dq + '|' + C.sq, x: '(?!)', k: 'and as assert async await break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield' },
    ts: { c: C.sl, s: '`(?:\\\\.|[^`\\\\])*`|' + C.dq + '|' + C.sq, x: '(?!)', k: 'as async await break case catch class const continue default else export extends false finally for from function if import in instanceof interface let new null of return switch this throw true try type typeof undefined var void while' },
    sh: { c: C.hash, s: C.dq + '|' + C.sq, x: '^\\$|^~\\S*', k: 'do done echo elif else esac exit fi for if in then while' }
  };
  function esc(t) { return t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function hl(src, lang) {
    var L = LANG[lang], kw = {}; L.k.split(' ').forEach(function (w) { kw[w] = 1; });
    var re = new RegExp('(' + L.c + ')|(' + L.s + ')|(' + L.x + ')|(\\b0x[0-9A-Fa-f]+\\b|\\b\\d+(?:\\.\\d+)?(?:e-?\\d+)?\\b)|([A-Za-z_]\\w*)', 'gm');
    var out = '', last = 0, m;
    while ((m = re.exec(src))) {
      if (m[0] === '') { re.lastIndex++; continue; }
      out += esc(src.slice(last, m.index)); last = re.lastIndex;
      var cls = m[1] ? 'hc' : m[2] ? 'hs' : m[3] ? 'ht' : m[4] ? 'hn' : kw[m[5]] === 1 ? 'hk' : /^[A-Z]/.test(m[5]) ? 'ht' : src.charAt(last) === '(' ? 'hf' : '';
      out += cls ? '<span class="' + cls + '">' + esc(m[0]) + '</span>' : esc(m[0]);
    }
    return out + esc(src.slice(last));
  }
  if (get('fm-hl') === '0') hlc.checked = false;
  hlc.addEventListener('change', function () { put('fm-hl', hlc.checked ? '1' : '0'); if (cur) set(cur[0]); });
  function set(v) {
    var t = SETS.filter(function (x) { return x[0] === v; })[0];
    if (!t && v !== 'custom') { v = SETS[0][0]; t = SETS[0]; }
    box.querySelector('input[value=' + v + ']').checked = true;
    cur = t; pre.hidden = !t; ta.hidden = !!t;
    if (t) { if (t[3] && hlc.checked) pre.innerHTML = hl(t[2], t[3]); else pre.textContent = t[2]; }
    put('fm-set', v);
  }
  var i = get('fm-font'), z = get('fm-size'), c = get('fm-text');
  if (i !== null && vf.options[i]) vf.selectedIndex = i;
  if (z) vs.value = z;
  if (c !== null) ta.value = c;
  var seg = document.getElementById('vseg'), btns = [];
  function pick(n) { n = (n + vf.options.length) % vf.options.length; vf.selectedIndex = n; btns.forEach(function (b, j) { b.setAttribute('aria-pressed', j === n ? 'true' : 'false'); }); font(); }
  [].forEach.call(vf.options, function (o, n) {
    var b = document.createElement('button'); b.type = 'button'; b.textContent = o.dataset.s; b.title = o.text;
    b.addEventListener('click', function () { pick(n); }); seg.appendChild(b); btns.push(b);
  });
  seg.addEventListener('keydown', function (e) {
    var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (d) { e.preventDefault(); pick(vf.selectedIndex + d); btns[vf.selectedIndex].focus(); }
  });
  vs.addEventListener('input', size); vw.addEventListener('input', weight);
  if (get('fm-weight')) vw.value = get('fm-weight');
  weight();
  vl.addEventListener('change', liga); vl.checked = !!get('fm-liga'); liga();
  vi.addEventListener('change', ital); vi.checked = !!get('fm-italic'); ital();
  ta.addEventListener('input', function () { put('fm-text', ta.value); });
  pick(vf.selectedIndex); size(); set(get('fm-set') || 'glyphs');
})();
</script>
"""
out = os.path.join(ROOT, 'build', 'field-mono-proof.html')
open(out, 'w').write(HTML.replace('__B64__', b64).replace('__B64I__', b64i).replace('__FACES__', FACES).replace('__WNAMES__', WNAMES).replace('__STEP_OPTS__', STEP_OPTS).replace('__OPEN__', open_html()).replace('__SETS__', json.dumps([list(t) for t in SETS]).replace('</', '<\\/')))
print(out, os.path.getsize(out))
