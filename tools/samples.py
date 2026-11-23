"""Code samples and the small syntax highlighter shared by the proof and specimen pages."""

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

CODE = [('rust', RUST, 'rust'), ('python', PY, 'py'), ('typescript', JS_TEXT, 'ts'), ('shell', SHELL, 'sh')]

# JavaScript: hl(source, language) -> HTML with spans classed hk hs hc hn ht hf (keyword, string, comment, number, type, function)
HL_JS = r"""  var C = { sl: '\\/\\/.*', hash: '#.*', dq: '"(?:\\\\.|[^"\\\\])*"', sq: "'(?:\\\\.|[^'\\\\])*'" };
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
"""
