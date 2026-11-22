"""Write build/field-mono-proof.html: Field Mono embedded, next to locally installed reference monos."""
import base64, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b64 = base64.b64encode(open(os.path.join(ROOT, 'build', 'FieldMono-Regular.otf'), 'rb').read()).decode()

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
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

HTML = r"""<title>Field Mono Proof</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Layout: one column; each test is the same text set three times, ours first, so the eye can drop straight down. */
@font-face { font-family: "Field Mono"; src: url(data:font/otf;base64,__B64__) format("opentype"); }
:root { --bg:#F2F4F1; --surface:#FBFCFA; --ink:#18211D; --muted:#5A6760; --rule:#D3DAD5; --accent:#0F5E8C; --no:#A63D2F;
  --ui:"IBM Plex Sans",system-ui,sans-serif; --label:"IBM Plex Mono",ui-monospace,Menlo,monospace; --sz:13px; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; --no:#E88A7A; color-scheme:dark } }
:root[data-theme="dark"] { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; --no:#E88A7A; color-scheme:dark }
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
.bar fieldset { display:flex; gap:12px; align-items:center; border:0; padding:0; margin:0; } .bar legend { float:left; padding:0; margin-right:12px; color:var(--muted); }
.bar label { color:var(--muted); } .bar fieldset label { color:var(--ink); display:flex; gap:5px; align-items:center; cursor:pointer; }
select { font:500 13px var(--label); color:var(--ink); background:var(--surface); border:1px solid var(--rule); border-radius:2px; padding:5px 8px; }
input[type=radio] { accent-color:var(--accent); margin:0; }
.vfont, .vfont pre { font-family:var(--vf,"Field Mono"),monospace; } #viewer pre, #viewer textarea { font-size:var(--vsz,16px); }
#viewer .missing { margin:8px 0 0; min-height:1em; } pre.wrapit { white-space:pre-wrap; overflow-wrap:anywhere; }
textarea { width:100%; box-sizing:border-box; min-height:260px; margin-top:18px; padding:12px 14px; line-height:1.5; color:var(--ink); background:var(--surface); border:1px solid var(--rule); border-radius:2px; resize:vertical; }
textarea:focus-visible, input:focus-visible, select:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
.tw { overflow-x:auto; margin:18px 0; }
table { border-collapse:collapse; font:13px/1.4 var(--label); font-variant-numeric:tabular-nums; min-width:560px; }
th, td { text-align:right; padding:6px 12px; border-bottom:1px solid var(--rule); white-space:nowrap; }
th:first-child, td:first-child { text-align:left; } th { color:var(--muted); font-weight:500; } tr.ours td { color:var(--accent); font-weight:500; }
ul { margin:0 0 12px; padding-left:20px; max-width:68ch; } li { margin-bottom:6px; }
</style>
<div class="wrap">
<header>
  <p class="eyebrow">Field type family · mono · draft 2</p>
  <h1>Field Mono Proof</h1>
  <p>The first full draft: all 95 ASCII characters, one weight. Field Mono is always on top, then Berkeley Mono, then Commit Mono, so you can compare straight down.</p>
  <p>Berkeley's trial font deliberately swaps a few characters (0 becomes O, / becomes \, * becomes #). That is the trial, not a bug here.</p>
</header>

<section id="viewer">
  <p class="eyebrow">Viewer</p>
  <h2>One font at a time</h2>
  <p>Pick a font and a text. Fonts other than Field Mono and IBM Plex Mono are read from this device, so they only show where they are installed.</p>
  <div class="bar">
    <label for="vfont">font</label>
    <select id="vfont">
      <option value='"Field Mono"'>Field Mono</option>
      <option value='"Berkeley Mono Trial","Berkeley Mono"'>Berkeley Mono</option>
      <option value='"CommitMono","Commit Mono"'>Commit Mono</option>
      <option value='"Geist Mono"'>Geist Mono</option>
      <option value='"SF Mono","SFMono-Regular"'>SF Mono</option>
      <option value='"IBM Plex Mono"'>IBM Plex Mono</option>
    </select>
    <fieldset><legend>text</legend>
      <label><input type="radio" name="vset" value="premade" checked> premade</label>
      <label><input type="radio" name="vset" value="custom"> custom</label>
    </fieldset>
    <label for="vsz">size</label><input type="range" id="vsz" min="10" max="72" step="1" value="16"><output id="vszo" for="vsz">16px</output>
  </div>
  <p class="missing" id="vmiss" role="status"></p>
  <div id="vpre" class="vfont">
    <div class="stack">
      <div class="cell"><p class="eyebrow">Rust</p><pre>__RUST__</pre></div>
      <div class="cell"><p class="eyebrow">Python</p><pre>__PY__</pre></div>
      <div class="cell"><p class="eyebrow">Lookalikes</p><pre>0O 1lI| oce bdpq &lt;'a&gt; :: -&gt; {} rn m  5S 2Z 8B  ,;.: '"`</pre></div>
      <div class="cell"><p class="eyebrow">Every character</p><pre class="wrapit">abcdefghijklm nopqrstuvwxyz
ABCDEFGHIJKLM NOPQRSTUVWXYZ
0123456789 .,:;!? '"` ()[]{}&lt;&gt; /\|-_+= *#%&amp;@$^~</pre></div>
    </div>
  </div>
  <div id="vcus" hidden>
    <textarea id="try" class="vfont" aria-label="Custom text" spellcheck="false">The quick brown fox jumps over the lazy dog.
let flux: Vec&lt;f64&gt; = probes.iter().map(|p| p.sap_flux()).collect();
TX-02 sap flux sensor, SN 00421, 3.3 V</textarea>
  </div>
</section>

<section>
  <p class="eyebrow">Test 1 · the hard case</p>
  <h2>Dense Rust type signatures</h2>
  <p>This is the test we agreed on. Is ours easier to parse, and does it still look square?</p>
  <div class="ctl"><label for="sz">size</label><input type="range" id="sz" min="10" max="22" step="1" value="13"><output id="szo" for="sz">13px</output></div>
  <div class="stack">
    <div class="cell ours"><p class="eyebrow">Field Mono</p><pre class="field">__RUST__</pre></div>
    <div class="cell"><p class="eyebrow">Berkeley Mono <span class="missing" data-font="Berkeley Mono Trial"></span></p><pre class="berk">__RUST__</pre></div>
    <div class="cell"><p class="eyebrow">Commit Mono <span class="missing" data-font="CommitMono"></span></p><pre class="commit">__RUST__</pre></div>
  </div>
</section>

<section>
  <p class="eyebrow">Test 2 · the easy case</p>
  <h2>A Python demo</h2>
  <div class="stack">
    <div class="cell ours"><p class="eyebrow">Field Mono</p><pre class="field">__PY__</pre></div>
    <div class="cell"><p class="eyebrow">Berkeley Mono</p><pre class="berk">__PY__</pre></div>
    <div class="cell"><p class="eyebrow">Commit Mono</p><pre class="commit">__PY__</pre></div>
  </div>
</section>

<section>
  <p class="eyebrow">Test 3 · lookalikes</p>
  <h2>Characters that get confused</h2>
  <div class="big3">
    <div class="cell ours"><p class="eyebrow">Field Mono</p><div class="s field">0O 1lI| oce bdpq &lt;'a&gt; :: -&gt; {}</div></div>
    <div class="cell"><p class="eyebrow">Berkeley Mono</p><div class="s berk">0O 1lI| oce bdpq &lt;'a&gt; :: -&gt; {}</div></div>
    <div class="cell"><p class="eyebrow">Commit Mono</p><div class="s commit">0O 1lI| oce bdpq &lt;'a&gt; :: -&gt; {}</div></div>
  </div>
</section>

<section>
  <p class="eyebrow">The whole set</p>
  <h2>Every character, large</h2>
  <p>Large sizes show the flaws. Point at any letter that looks wrong.</p>
  <div class="sheet">abcdefghijklm nopqrstuvwxyz ABCDEFGHIJKLM NOPQRSTUVWXYZ 0123456789 .,:;!? '"` ()[]{}&lt;&gt; /\|-_+= *#%&amp;@$^~</div>
</section>

<section>
  <p class="eyebrow">Where the numbers came from</p>
  <h2>Measured, not guessed</h2>
  <p>I measured the monos on your Mac before drawing. All values are in thousandths of the font size. Squareness is the superellipse exponent of the lowercase o, the same number as the slider on the tour: 2 is an ellipse.</p>
  <div class="tw"><table>
    <tr><th>font</th><th>x-height</th><th>cap</th><th>ascender</th><th>descender</th><th>stem</th><th>o width</th><th>squareness</th></tr>
    <tr class="ours"><td>Field Mono</td><td>520</td><td>700</td><td>740</td><td>−220</td><td>84</td><td>460</td><td>3.26</td></tr>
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
    <li>Same squareness, stem weight and letter width as Berkeley, so it should feel like the same kind of font.</li>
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
  var sz = document.getElementById('sz'), out = document.getElementById('szo');
  sz.addEventListener('input', function () { document.documentElement.style.setProperty('--sz', sz.value + 'px'); out.textContent = sz.value + 'px'; });
  var cv = document.createElement('canvas').getContext('2d');
  function has(name) {
    var s = 'mmmmmmmmlliWW@#0Oag', ok = false;
    ['monospace', 'serif'].forEach(function (b) { cv.font = '72px ' + b; var a = cv.measureText(s).width; cv.font = '72px "' + name + '", ' + b; if (cv.measureText(s).width !== a) ok = true; });
    return ok;
  }
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  var root = document.documentElement, vf = document.getElementById('vfont'), vs = document.getElementById('vsz'), vo = document.getElementById('vszo');
  var pre = document.getElementById('vpre'), cus = document.getElementById('vcus'), miss = document.getElementById('vmiss'), ta = document.getElementById('try');
  function font() {
    root.style.setProperty('--vf', vf.value); put('fm-font', vf.selectedIndex);
    var names = vf.value.split(',').map(function (n) { return n.replace(/"/g, ''); });
    var apply = function () { miss.textContent = names.some(has) ? '' : names[0] + ' is not installed on this device, showing a fallback.'; };
    document.fonts && document.fonts.load ? document.fonts.load('16px ' + vf.value).then(apply, apply) : apply();
  }
  function size() { root.style.setProperty('--vsz', vs.value + 'px'); vo.textContent = vs.value + 'px'; put('fm-size', vs.value); }
  function set(v) { pre.hidden = v !== 'premade'; cus.hidden = v === 'premade'; put('fm-set', v); }
  var i = get('fm-font'), z = get('fm-size'), t = get('fm-set'), c = get('fm-text');
  if (i !== null && vf.options[i]) vf.selectedIndex = i;
  if (z) vs.value = z;
  if (c !== null) ta.value = c;
  if (t === 'custom') document.querySelector('input[name=vset][value=custom]').checked = true;
  vf.addEventListener('change', font); vs.addEventListener('input', size);
  ta.addEventListener('input', function () { put('fm-text', ta.value); });
  document.querySelectorAll('input[name=vset]').forEach(function (r) { r.addEventListener('change', function () { set(r.value); }); });
  font(); size(); set(t === 'custom' ? 'custom' : 'premade');
  document.querySelectorAll('.missing').forEach(function (el) {
    var s = 'mmmmmmmmlliWW@#0Oag', ok = false;
    ['monospace', 'serif'].forEach(function (b) { cv.font = '72px ' + b; var a = cv.measureText(s).width; cv.font = '72px "' + el.dataset.font + '", ' + b; if (cv.measureText(s).width !== a) ok = true; });
    if (!ok) el.textContent = '· not installed on this device, showing a fallback';
  });
})();
</script>
"""
out = os.path.join(ROOT, 'build', 'field-mono-proof.html')
open(out, 'w').write(HTML.replace('__B64__', b64).replace('__RUST__', esc(RUST)).replace('__PY__', esc(PY)))
print(out, os.path.getsize(out))
