"""Write build/field-mono-grid.html: a 3x3 grid of Field Mono variants, bowl width by squareness."""
import base64, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build

WIDTHS = [('A', 444, 1.0), ('B', 460, 460 / 444), ('C', 476, 476 / 444)]
SQUARE = [('-1', 'roundest', 0.75, 0.72), ('0', 'rounder', 0.79, 0.76), ('1', 'current', 0.83, 0.80),
          ('2', 'squarer', 0.87, 0.86), ('3', 'squarest', 0.91, 0.91)]
RUST = """impl<'a, T: Deref<Target = [u8]> + ?Sized> Probe<'a, T> {
    pub fn sap_flux(&self, dt: f64, k: f64) -> Result<f64, Error> {
        if dt <= 0.0 { return Err(Error::Probe(0x1F)); }
        Ok(119e-6 * k.powf(1.231))
    }
}"""
BIG = "Query 0O8 &mut bdpq @a"
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

faces, cells = [], []
for sn, slabel, K, KC in SQUARE:
    for wn, wv, xs in WIDTHS:
        cid = wn + sn
        fam = cid.replace('-', 'm')
        path = build.build('Field Mono ' + fam, 'Regular', xscale=xs, K=K, KC=KC)
        b64 = base64.b64encode(open(path, 'rb').read()).decode()
        faces.append('@font-face { font-family: "F%s"; src: url(data:font/otf;base64,%s) format("opentype"); }' % (fam, b64))
        cells.append('<div class="cell" style="font-family:\'F%s\',monospace"><p class="eyebrow"><b>%s</b> · bowl %d · %s</p>'
                     '<div class="big">%s</div><pre>%s</pre></div>' % (fam, cid, wv, slabel, esc(BIG), esc(RUST)))
build.build()  # leave the regular build in place

HTML = r"""<title>Field Mono Grid</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Layout: rows are squareness (-1 roundest to 3 squarest), columns are bowl width (A current to C widest). */
__FACES__
:root { --bg:#F2F4F1; --surface:#FBFCFA; --ink:#18211D; --muted:#5A6760; --rule:#D3DAD5; --accent:#0F5E8C;
  --ui:"IBM Plex Sans",system-ui,sans-serif; --label:"IBM Plex Mono",ui-monospace,Menlo,monospace; --sz:13px; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; color-scheme:dark } }
:root[data-theme="dark"] { --bg:#121614; --surface:#1A201D; --ink:#E6EBE7; --muted:#95A39B; --rule:#2D3632; --accent:#6DB6E0; color-scheme:dark }
body { background:var(--bg); color:var(--ink); font:16px/1.55 var(--ui); }
.wrap { max-width:1500px; margin:0 auto; padding-block:40px 96px; padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); }
h1 { font:600 clamp(30px,5vw,44px)/1.1 var(--ui); letter-spacing:-0.02em; margin:0 0 14px; }
p { margin:0 0 12px; max-width:72ch; }
.eyebrow { font:500 12px/1.3 var(--label); letter-spacing:0.08em; text-transform:uppercase; color:var(--muted); margin:0 0 8px; }
.eyebrow b { color:var(--accent); font-weight:600; }
.grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1px; background:var(--rule); border:1px solid var(--rule); margin:22px 0; }
@media (max-width:1000px) { .grid { grid-template-columns:1fr; } }
.cell { background:var(--surface); padding:14px 16px; min-width:0; }
.big { font-size:clamp(30px,3.1vw,46px); line-height:1.25; overflow-wrap:anywhere; margin-bottom:10px; }
pre { margin:0; font-family:inherit; font-size:var(--sz); line-height:1.5; overflow-x:auto; }
.ctl { display:flex; flex-wrap:wrap; gap:10px 14px; align-items:center; font:500 12px var(--label); margin:14px 0 0; }
input[type=range] { width:min(260px,60vw); accent-color:var(--accent); }
input:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
</style>
<div class="wrap">
<header>
  <p class="eyebrow">Field type family · mono · proportions</p>
  <h1>Field Mono Grid</h1>
  <p>Fifteen versions of the same font. Across: bowl width, from today's (A) to Commit Mono's (C). Down: squareness, from two steps rounder than today (-1, 0), through today's (1), to the level of the @ sign (3). A1 is the font as it stands.</p>
  <p>The hand-tuned glyphs (&amp;, @, Q, 8, $) keep their own squarer curves and do not follow the width setting yet, so judge the ordinary letters and the code, not those.</p>
  <div class="ctl"><label for="sz">code size</label><input type="range" id="sz" min="10" max="22" step="1" value="13"><output id="szo" for="sz">13px</output></div>
</header>
<div class="grid">
__CELLS__
</div>
</div>
<script>
const sz = document.getElementById('sz'), szo = document.getElementById('szo');
sz.addEventListener('input', () => { document.documentElement.style.setProperty('--sz', sz.value + 'px'); szo.textContent = sz.value + 'px'; });
</script>
"""
out = os.path.join(ROOT, 'build', 'field-mono-grid.html')
open(out, 'w').write(HTML.replace('__FACES__', '\n'.join(faces)).replace('__CELLS__', '\n'.join(cells)))
print(out, os.path.getsize(out))
