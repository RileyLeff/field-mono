/* A pen drawing with a 3D model hidden inside it. The model is never shown: it only decides where the lines go.
   Distances are in metres. x runs right, y up and z away from the camera. */
// Where a paw is, p of the way through a step. Mostly it stands still.
function paw(p, stride) {
  const down = .72, reach = stride * down; if (p < down) return [reach * (.5 - p / down), 0];
  const q = (p - down) / (1 - down); return [reach * (q * q * (3 - 2 * q) - .5), .10 * Math.sin(Math.PI * q)];
}
function makeScene(cv, programs, tint) {
const gl = cv.getContext('webgl2', { alpha: false, antialias: true });
if (!gl) return null;
cv.addEventListener('webglcontextlost', e => e.preventDefault());
const FONT = '"Field Mono"', letters = Object.keys(programs), LONG = 64, TAU = Math.PI * 2, RING = 22;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, ease = t => (t = clamp(t), t * t * (3 - 2 * t)), hash = n => { n = Math.sin(n * 91.7 + 3.1) * 4375.5; return n - Math.floor(n) };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);

/* ---- shaders */
const HEAD = `uniform vec2 size; uniform float f, horizon, time, boil; uniform vec3 cam, paper, pen, white, gold;
float h1(float n) { return fract(sin(n * 91.7) * 4375.5); }
float wob(float x, float k) { float i = floor(x), t = fract(x); t = t * t * (3. - 2. * t); return mix(h1(i + k * 7.1), h1(i + 1. + k * 7.1), t) * 2. - 1.; }
vec4 see(vec3 P) { float z = P.z - cam.z; return vec4(2. * f * (P.x - cam.x) / size.x, 2. * f * (P.y - cam.y) / size.y + (2. * horizon / size.y - 1.) * z, (z - 11.) / 40. * z, z); }
`;
const GRAIN = `
float g2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float grain(vec2 p) { vec2 i = floor(p), t = fract(p); t = t * t * (3. - 2. * t); return mix(mix(g2(i), g2(i + vec2(1, 0)), t.x), mix(g2(i + vec2(0, 1)), g2(i + 1.), t.x), t.y); }`;
const WIND = `
float gust(vec2 p, float t) { float a = .5 + .5 * sin(p.x * .55 + p.y * .13 - t * 1.25 + 1.5 * sin(p.y * .17 + t * .21)), b = .5 + .5 * sin(p.x * 1.3 - p.y * .4 - t * 2.3 + sin(p.x * .4 + t * .3)), c = .55 + .45 * sin(t * .21 + sin(t * .13) * 2.); return a * a * (.55 + .45 * b) * c; }`;
const windAt = (x, y, t) => { const a = .5 + .5 * Math.sin(x * .55 + y * .13 - t * 1.25 + 1.5 * Math.sin(y * .17 + t * .21)), b = .5 + .5 * Math.sin(x * 1.3 - y * .4 - t * 2.3 + Math.sin(x * .4 + t * .3)), c = .55 + .45 * Math.sin(t * .21 + Math.sin(t * .13) * 2); return a * a * (.55 + .45 * b) * c };
const program = (vs, fs) => { const p = gl.createProgram(); for (const [k, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(k); gl.shaderSource(o, '#version 300 es\nprecision highp float;\n' + HEAD + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o) } gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n) } return { p, u } };

// paper, and a sun shaped like the font's full stop
const sheet = program(`void main() { gl_Position = vec4(vec2(gl_VertexID % 2, gl_VertexID / 2) * 2. - 1., 0, 1); }`, `out vec4 o; uniform vec3 sun; ${GRAIN}
void main() { vec2 p = gl_FragCoord.xy; float g = grain(p * .55) * .6 + grain(p * .13) * .4; vec3 c = paper;
  vec2 q = vec2(p.x - size.x * sun.x, p.y - horizon - sun.y * size.y) / (sun.z * size.y); vec2 s = pow(abs(q), vec2(3.6)); float r = pow(s.x + s.y, 1. / 3.6) + (grain(p * .045) - .5) * .012;
  float in_ = 1. - smoothstep(1. - 1.2 / (sun.z * size.y), 1. + 1.2 / (sun.z * size.y), r); float cut = smoothstep(-1.5, 1.5, p.y - horizon - (wob(p.x * .012, 3.) * .7 + wob(p.x * .07, 5.) * .3) * size.y * .004);
  c = mix(c, white, in_ * cut); o = vec4(c - (g - .5) * .035, 1); }`);

// one stalk: a pen stroke, or up close a line of code
const grass = program(`
layout(location=0) in vec3 v;                 // along, side, 1 for the seed head
layout(location=1) in vec4 a;                 // x, z, length, lean
layout(location=2) in vec4 b;                 // which letter, characters (0 for a plain stroke), random, head size
const int which[${letters.length}] = int[${letters.length}](${letters.map(c => c.charCodeAt(0) - 33)});
uniform float plucked, hot; uniform vec4 hand, cat; ${WIND}
out vec2 uv; flat out vec4 m;
void main() {
  float z = a.y - cam.z, s = v.x, id = float(gl_InstanceID), px = f / max(z, .05);
  float g = gust(a.xy, time), bend = a.w * 1.6 + .06 + .85 * g * (.7 + .6 * b.z) + .04 * sin(time * (3. + 4. * b.z) + b.z * 40.);
  vec2 h = a.xy - hand.xy; h.y *= .5; bend += hand.z * exp(-dot(h, h) * 2.2);
  vec2 c = a.xy - cat.xy; c.y *= 1.5; bend += exp(-dot(c * vec2(.75, 1.), c) * 2.6) * cat.w * cat.z * .7;
  bend = clamp(bend, -1.5, 1.5); if (abs(bend) < .01) bend = .01;
  float ang = bend * (v.z < .5 ? s : 1.); vec2 p = a.z * vec2(1. - cos(ang), sin(ang)) / bend, t = vec2(sin(ang), cos(ang)), n = vec2(t.y, -t.x);
  float lift = b.y > 0. ? 0. : (wob(s * 2.6, id + boil * 13.) * .012 + wob(s * 6., id + boil * 5.) * .004) * a.z;
  if (v.z < .5) { float w = b.y > 0. ? a.z / b.y / .61 * .5 : max(.75 * size.y / 900., px * .0052) * (.55 + .8 * b.z) * (1.05 - s * .85) * (1. + .35 * wob(s * 5., id)) / px; p += n * (v.y * w + lift); uv = vec2(s, v.y); }
  else { p += (vec2(cos(ang * .3), -sin(ang * .3)) * v.y * .305 + vec2(sin(ang * .3), cos(ang * .3)) * (s * 1.25 - .24)) * b.w; uv = vec2(v.y * .5 + .5, s); }
  gl_Position = id == plucked || (v.z > .5 && b.w == 0.) ? vec4(9, 9, 9, 1) : see(vec3(a.x + p.x, p.y, a.y)); gl_Position.z = 0.;
  m = vec4(v.z < .5 ? b.x : float(which[int(b.x)]), b.y, v.z, id == hot ? 1. : 0.);
}`, `in vec2 uv; flat in vec4 m; out vec4 o; uniform sampler2D lines, heads;
void main() {
  if (m.z > .5) { float k = texture(heads, (vec2(mod(m.x, 16.), floor(m.x / 16.)) + vec2(uv.x, 1. - uv.y)) / vec2(16., 6.)).g; o = vec4(m.w > .5 ? pen : white, 1) * k; return; }
  if (m.y > 0.) { vec2 t = texture(lines, vec2(uv.x * m.y / ${LONG}. * .99, (m.x + clamp(uv.y, -1., 1.) * .5 + .5) / ${letters.length}.), -.4).rg; o = vec4(m.w > .5 ? white : pen, 1) * mix(t.r, t.g, m.w > .5 ? 1. : .45); return; }
  o = vec4(m.w > .5 ? white : pen, 1) * (1. - smoothstep(1. - fwidth(uv.y) * 1.3, 1., abs(uv.y)));
}`);

// the animal: paper-coloured skin that hides what is behind it, with letters for stripes
const skin = program(`layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 t; out vec3 N, P; out vec4 T; void main() { N = n; P = p; T = t; gl_Position = see(p); }`, `
in vec3 N, P; in vec4 T; out vec4 o; uniform sampler2D heads; uniform float facing; ${GRAIN}
const int flank[14] = int[14](7, 50, 8, 90, 7, 41, 8, 7, 50, 92, 8, 7, 41, 7);   // ( S ) { ( J ) ( S } ) ( J (
float letter(int g, vec2 q, vec2 dx, vec2 dy) { if (q.x < 0. || q.x > 1. || q.y < 0. || q.y > 1.) return 0.; vec2 k = vec2(1. / 16., .76 / 6.); return textureGrad(heads, vec2(float(g % 16) / 16., (float(g / 16) + .20) / 6.) + q * k, dx * k, dy * k).g; }
void main() {
  float part = T.w, s = T.x, a = T.y, side = abs(a); vec3 n = normalize(N); if (n.z > 0.) n = -n;
  vec2 q = vec2(0), d1, d2, px = gl_FragCoord.xy / size.y * 900.; float black = 0., pale = 0., dark = 0.;
  if (part < .5) {
    float c = s * 7.2 * facing; q = vec2(c, (side - .06) / 2.05); d1 = dFdx(q); d2 = dFdy(q); float id = floor(c); int k = int(mod(id, 14.)); q.x = fract(c);
    float tall = .82 + .26 * fract(sin(id * 7.3) * 91.7); q.y = (q.y - .10 * fract(sin(id * 3.1) * 47.)) / tall; black = letter(flank[k], (q - vec2(.5, 0)) * vec2(.86, 1) + vec2(.5, 0), d1, d2); pale = smoothstep(2.05, 2.2, side + .16 * wob(s * 9., 2.));
    dark = smoothstep(-.25, -.95, n.y);
  } else if (part < 1.5) {
    float c = s * 9.; q = vec2(side / 3.1, c); d1 = dFdx(q); d2 = dFdy(q); q.y = fract(c); q.y = .5 + (q.y - .5) * .36; black = letter(93, q, d1 * vec2(1, .36), d2 * vec2(1, .36)) * step(s, .62) * step(.16, s);
    dark = T.z > .5 ? .75 : smoothstep(.35, .95, -n.x * facing) * .6;
  } else if (part < 2.5) { float r = s * 8.5; black = max(step(abs(fract(r) - .5) * 2., .45), step(.77, s)); dark = smoothstep(-.1, -.8, n.y) * .7;
  } else if (part < 3.5) {
    float up = T.x, across = abs(T.y), fwd = T.z, v = (up - fwd) * .7071; q = vec2(T.y / .20 + .5, .5); float c = (.150 - v) / .052; d1 = vec2(dFdx(q.x), dFdx(c) * .5); d2 = vec2(dFdy(q.x), dFdy(c) * .5); q.y = fract(c) * .5; if (c > 0. && c < 3. && fwd < .17) black = letter(61, q, d1, d2);
    q = vec2((fwd + .135) / .062 * facing, (.135 - up) / .29); d1 = dFdx(q); d2 = dFdy(q); q.x = fract(q.x); if (fwd > -.135 && fwd < .055 && across > .085) black = max(black, letter(facing > 0. ? 8 : 7, q, d1, d2));
    pale = step(up, -.058) * step(fwd, .17) + step(.17, fwd) * step(up, -.040) + step(length(vec2((up - .082) * 30., (across - .078) * 24.)), 1.) + step(length(vec2((up + .012) * 36., (across - .115) * 26.)), 1.);
    black = max(black, smoothstep(1.12, 1., length(vec2((up - .030) * 36., (across - .104) * 24.))) * step(.08, fwd));
    float nose = step(.225, fwd) * step(across, .040 * smoothstep(-.085, -.045, up)) * step(up, -.022); float lip = step(.2, fwd) * step(abs(up + .098 - .35 * across + 2.2 * across * across), .0045) + step(.24, fwd) * step(across, .004) * step(up, -.075) * step(-.10, up); black = max(black, max(nose, lip)); dark = smoothstep(-.45, -1., n.y) * .7;
  } else { black = step(.42, s); pale = 1.; }
  // hatching, in the plane of the page like a real pen would
  float h = px.x * .80 + px.y * .60 + wob((px.x * -.60 + px.y * .80) * .03, boil + 2.) * 1.6, w = fwidth(h), line = abs(fract(h / 7.) - .5) * 14.; float hatch = dark > .02 ? 1. - smoothstep(dark * 2.5 - w, dark * 2.5 + w, line) : 0.; hatch *= step(.12, grain(px * vec2(.05, .09) + 3.));
  float dry = step(.10, grain(gl_FragCoord.xy * .9) * .5 + grain(px * .25) * .5);
  vec3 c = mix(paper, white, clamp(pale, 0., 1.)); float k = px.x * .55 - px.y * .84 + wob((px.x * .84 + px.y * .55) * .045, boil + 4.) * 1.8, kw = fwidth(k), fill = 1. - smoothstep(1.95 - kw, 1.95 + kw, abs(fract(k / 4.6) - .5) * 4.6), rim = smoothstep(.36, .5, black) * (1. - smoothstep(.66, .92, black));
  c = mix(c, pen, max(hatch, max(rim, smoothstep(.42, .58, black) * max(fill, .25 * dry)))); o = vec4(c, 1);
}`);

// contour lines and flicks of fur
const nib = program(`layout(location=0) in vec2 v; layout(location=1) in vec3 a; layout(location=2) in vec3 b; layout(location=3) in vec2 k; uniform float pass; out vec3 uv;
void main() {
  vec4 A = see(a), B = see(b); vec2 pa = A.xy / A.w * size * .5, pb = B.xy / B.w * size * .5, d = pb - pa; float l = max(length(d), .001), u = size.y / 900.; d /= l; vec2 n = vec2(-d.y, d.x);
  vec2 P = v.x < 0. ? pa : pb; vec3 W = v.x < 0. ? a : b; float seed = k.x + boil * 3. + pass * 17.;
  float where_ = W.x * 5. + W.y * 7.; float w = u * (k.y > .5 ? 1.15 + .95 * (wob(where_ * .9, k.x) * .5 + .5) : v.x < 0. ? 1.15 : .15) * (pass > .5 ? .55 : 1.);
  vec2 loose = vec2(wob(where_, seed), wob(where_ + 40., seed)) * u * (pass > .5 ? 3.6 : 1.0) + vec2(wob(where_ * .3, seed + 9.), wob(where_ * .3 + 20., seed)) * u * (pass > .5 ? 3. : .6);
  float cap = k.y > .5 ? w : 0.; P += loose + n * v.y * (w + .6) + d * v.x * cap; uv = vec3(v.y * (w + .6), w, pass); float zz = v.x < 0. ? A.w : B.w, dz = v.x < 0. ? A.z : B.z;
  gl_Position = vec4(P / (size * .5) * zz, dz, zz); }`, `in vec3 uv; out vec4 o; void main() { o = vec4(pen, 1) * (1. - smoothstep(uv.y - .6, uv.y + .6, abs(uv.x))) * (uv.z > .5 ? .6 : 1.); }`);

const glyph = program(`layout(location=0) in vec2 v; layout(location=1) in vec4 a; layout(location=2) in vec4 b; layout(location=3) in vec4 c; out vec2 uv; out vec4 col;
void main() { vec2 r = b.xy, u = vec2(-r.y, r.x) * b.z, p = a.xy + (r * v.x * .305 + u * (v.y * .625)) * a.w; uv = (vec2(mod(b.w, 16.), floor(b.w / 16.)) + vec2(v.x * .5 + .5, .5 - v.y * .5)) / vec2(16., 6.); col = c; gl_Position = see(vec3(p, a.z)); gl_Position.z = 0.; }`, `in vec2 uv; in vec4 col; out vec4 o; uniform sampler2D heads; void main() { o = vec4(col.rgb, 1) * texture(heads, uv).g * col.a; }`);

/* ---- textures: red holds Light and green holds Bold. They can share a cell because they share a width */
const texture = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, w, h); x.globalCompositeOperation = 'lighter'; for (const [weight, color] of [[300, '#f00'], [700, '#0f0']]) { x.fillStyle = color; draw(x, weight) }
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t };
const lineOf = c => programs[c].line.slice(0, LONG), rowH = 64, fs = 2048 * .99 / LONG / .61;
const lines = texture(2048, rowH * letters.length, (x, w) => { x.font = `${w} ${fs}px ${FONT}`; letters.forEach((c, i) => x.fillText(lineOf(c), 0, i * rowH + rowH * .68)) });
const all = []; for (let i = 33; i < 127; i++) all.push(String.fromCharCode(i));
const heads = texture(1952, 1500, (x, w) => { x.font = `${w} 200px ${FONT}`; all.forEach((c, i) => x.fillText(c, i % 16 * 122, (i >> 4) * 250 + 206)) });

const S = { t: 0, plucked: -1, hot: -1, hand: [0, 9, 0], cam: [0, 1.06, 0], aim: [0, 0] }, cam = S.cam;
/* ---- the field: tufts, with a lot of paper left between them */
let W, H, dpr, f, horizon, count = 0, order;
const sizeOf = () => { dpr = Math.min(devicePixelRatio || 1, 2); W = cv.width = Math.round(cv.clientWidth * dpr); H = cv.height = Math.round(cv.clientHeight * dpr); f = Math.max(Math.min(H * 3.7, W * 3.1), H * 1.5); horizon = H * (W < H ? .44 : .43) };
const sun = [.64, .10, .30]; const place = () => { sun[0] = W < H ? .60 : .655; sun[2] = W < H ? .16 : .285; sun[1] = sun[2] * .42 };
const inst = gl.createBuffer(), SEG = 10, strip = []; for (let i = 0; i < SEG; i++) for (const [a, b] of [[0, -1], [0, 1], [1, -1], [1, -1], [0, 1], [1, 1]]) strip.push((i + a) / SEG, b, 0); for (const [a, b] of [[0, -1], [0, 1], [1, -1], [1, -1], [0, 1], [1, 1]]) strip.push(a, b, 1);
const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(strip), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); for (const i of [1, 2]) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1) }
const point = first => { gl.bindBuffer(gl.ARRAY_BUFFER, inst); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, first * 32); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 32, first * 32 + 16) };
function plant() {
  seed = 11; const phone = W < H, out = [], reach = W / 2 / f, pick = () => rnd() * letters.length | 0;
  const tuft = (x, z, n, tall, spread, code) => { for (let i = 0; i < n; i++) { const u = n > 1 ? i / (n - 1) * 2 - 1 : 0, c = pick(), chars = code ? lineOf(letters[c]).length : 0; let len = tall * (.62 + .5 * rnd()) * (1 - .25 * Math.abs(u)); if (code) len = Math.min(code * chars, tall * 1.5);
    out.push([x + u * spread * .35 + (rnd() - .5) * spread * .2, z + (rnd() - .5) * .2, len, u * .34 + (rnd() - .5) * .22, c, chars, rnd(), code || rnd() < (z > 13 && z < 24 ? .16 : 0) ? (code ? 0 : (.085 + .05 * rnd()) * (1 + Math.max(0, z - 10) * .035)) : 0]) } };
  for (let z = 6.4; z < 84; z *= 1.045) { const half = reach * z + .5, path = Math.abs(z - 10.8) < 1.6 ? .45 : 1; for (let n = half * (z < 16 ? 1.9 : 1.15) * path + rnd(); n >= 1; n--) tuft((rnd() * 2 - 1) * half, z, 3 + rnd() * 6 | 0, (z < 12 ? .36 : .46) * (1 + z * .008), .16 + z * .004, 0) }
  for (let n = 0; n < (phone ? 5 : 15); n++) { const z = 4.1 + 2.1 * rnd(), half = reach * z + .1; let x = (rnd() * 2 - 1); x = Math.sign(x) * (.5 + .5 * Math.abs(x)) * half; tuft(x, z, 1 + rnd() * 2 | 0, .62, .5, .0118 + .004 * rnd()) }
  // a few tall ones at the edges, close enough to read
  const tall = letters.map((c, i) => i).filter(i => lineOf(letters[i]).length > 58);
  for (const [at, z, lean] of phone ? [[-.93, 4.6, .10], [.95, 4.4, -.22]] : [[-.97, 4.3, -.05], [-.80, 5.3, .04], [.80, 5.4, .02], [.95, 4.4, -.10]]) { const c = tall[rnd() * tall.length | 0], n = lineOf(letters[c]).length; out.push([at * reach * z, z, n * .0205, lean, c, n, rnd(), .15]) }
  out.sort((a, b) => b[1] - a[1]); order = out; count = out.length; gl.bindBuffer(gl.ARRAY_BUFFER, inst); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(out.flat()), gl.STATIC_DRAW);
}

/* ---- the tiger: tubes along a moving skeleton */
const verts = [], ink = []; let tubes = 0, nv = 0; const meshVao = gl.createVertexArray(), meshBuf = gl.createBuffer(), inkVao = gl.createVertexArray(), inkBuf = gl.createBuffer(), corner = gl.createBuffer();
gl.bindVertexArray(meshVao); gl.bindBuffer(gl.ARRAY_BUFFER, meshBuf); [3, 3, 4].reduce((o, n, i) => (gl.enableVertexAttribArray(i), gl.vertexAttribPointer(i, n, gl.FLOAT, false, 40, o * 4), o + n), 0);
gl.bindBuffer(gl.ARRAY_BUFFER, corner); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
const quads = (v, buf, sizes) => { gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, corner); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, buf); const step = sizes.reduce((a, b) => a + b) * 4; sizes.reduce((o, n, i) => (gl.enableVertexAttribArray(i + 1), gl.vertexAttribPointer(i + 1, n, gl.FLOAT, false, step, o * 4), gl.vertexAttribDivisor(i + 1, 1), o + n), 0) };
quads(inkVao, inkBuf, [3, 3, 2]); const gVao = gl.createVertexArray(), gBuf = gl.createBuffer(); quads(gVao, gBuf, [4, 4, 4]);
const catmull = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
const V = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l] };
/* keys: [x, y, z, height radius, width radius]; the skin is closed by letting the end radii go to nothing */
function tube(keys, sub, part, place, along, plain = 0) {
  const rows = [], n = keys.length; let s = 0, last = null;
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < sub + (i === n - 2 ? 1 : 0); j++) { const t = j / sub, k = [0, 1, 2, 3, 4].map(q => catmull(keys[Math.max(0, i - 1)][q], keys[i][q], keys[i + 1][q], keys[Math.min(n - 1, i + 2)][q], t)); if (last) s += Math.hypot(k[0] - last[0], k[1] - last[1], k[2] - last[2]); last = k; rows.push([k, s]) }
  const total = s, grid = rows.map(([k, s], i) => { const p = rows[Math.max(0, i - 1)][0], q = rows[Math.min(rows.length - 1, i + 1)][0], T = unit([q[0] - p[0], q[1] - p[1], q[2] - p[2]]); let L = cross(T, Math.abs(T[1]) > .93 ? [T[1] > 0 ? -1 : 1, 0, 0] : [0, 1, 0]); if (part === 1) L = [0, 0, 1]; L = unit(L); if (L[2] < 0 && part === 1) L = L.map(x => -x); const U = unit(cross(L, T)); const ring = [];
    for (let r = 0; r <= RING; r++) { const a = (r / RING * 2 - 1) * Math.PI, c = Math.cos(a), d = Math.sin(a), e = .9, y = Math.sign(c) * Math.abs(c) ** e * Math.max(k[3], .001), z = Math.sign(d) * Math.abs(d) ** e * Math.max(k[4], .001); ring.push({ p: V(V(k, U, y), L, z), a, s: along ? s / total : s }) } return ring });
  const N = (i, r) => { const A = grid[Math.max(0, i - 1)][r].p, B = grid[Math.min(grid.length - 1, i + 1)][r].p, C = grid[i][r === 0 ? RING - 1 : r - 1].p, D = grid[i][r === RING ? 1 : r + 1].p; return unit(cross([B[0] - A[0], B[1] - A[1], B[2] - A[2]], [D[0] - C[0], D[1] - C[1], D[2] - C[2]])) };
  const id = tubes++, m = grid.length;
  grid.forEach((ring, i) => ring.forEach((g, r) => { const [x, y, z] = g.p; g.w = place(g.p); g.n = place(N(i, r), true); g.t = part === 3 ? [y, z, x] : plain && part === 0 ? [x + .87, Math.acos(clamp((y - .635) / .235, -1, 1)) * Math.sign(z), 0] : [g.s, g.a, plain];
    let f = g.n[0] * (cam[0] - g.w[0]) + g.n[1] * (cam[1] - g.w[1]) + g.n[2] * (cam[2] - g.w[2]); g.f = f }));
  const at = (i, r) => { const g = grid[i][r]; verts.push(...g.w, ...g.n, ...g.t, part) };
  const zero = (a, b) => { const t = a.f / (a.f - b.f); return [0, 1, 2].map(k => a.w[k] + (b.w[k] - a.w[k]) * t).concat([0, 1, 2].map(k => a.n[k] + (b.n[k] - a.n[k]) * t)) };
  for (let i = 0; i < m - 1; i++) for (let r = 0; r < RING; r++) { at(i, r); at(i + 1, r); at(i, r + 1); at(i, r + 1); at(i + 1, r); at(i + 1, r + 1);
    // where the skin turns away from the eye there is a line
    const c = [grid[i][r], grid[i + 1][r], grid[i + 1][r + 1], grid[i][r + 1]], hit = []; for (let k = 0; k < 4; k++) { const a = c[k], b = c[(k + 1) % 4]; if (a.f > 0 !== b.f > 0) hit.push(zero(a, b)) }
    if (hit.length === 2) { const [a, b] = hit, len = Math.hypot(a[0] - b[0], a[1] - b[1]); if (len > .0005) { ink.push(a[0], a[1], a[2] - .035, b[0], b[1], b[2] - .035, id + .5, 1);
      // fur: a few flicks off the line, always from the same places
      const h = hash(id * 17.3 + i * 3.7 + (a[4] > 0 ? 1 : 0)), low = a[4] < .1; const fur = part === 3 ? (grid[i][r].p[0] < .08 && low ? .9 : .12) : part === 2 ? (i > m - 9 ? .9 : .25) : part === 1 ? (i < m * .45 ? .45 : .12) : part === 4 ? .5 : low ? .75 : .16;
      if (h < fur && !(plain && part === 0)) { const q = grid[Math.max(0, i - 2)][r].w, back = part === 1 ? -1 : 1, T = unit([q[0] - a[0], q[1] - a[1], q[2] - a[2]]), l = (.030 + .035 * hash(h * 99)) * (part === 4 ? .5 : 1); ink.push(a[0], a[1], a[2] - .035, a[0] + (T[0] * back * .8 + a[3] * .55) * l, a[1] + (T[1] * back * .8 + a[4] * .55) * l, a[2] - .035, id + h * 9, 0) } } }
  }
}
const bend2 = (A, C, l1, l2, dir) => { let dx = C[0] - A[0], dy = C[1] - A[1], d = clamp(Math.hypot(dx, dy), .05, (l1 + l2) * .999); const k = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - k * k)); dx /= d; dy /= d; return [A[0] + dx * k - dy * h * dir, A[1] + dy * k + dx * h * dir] };
const tiger = { x: 0, z: 10.4, dir: 1, speed: 0, step: 0, look: 0, crouch: 0, here: true, wait: 0, stopAt: .25, held: 0, turn: 0, eyes: [] };
const STRIDE = .98;
function shape(t) {
  verts.length = 0; ink.length = 0; tubes = 0; const g = tiger, low = .045 + .10 * g.crouch, breath = Math.sin(t * 1.9) * .004, yaw = (g.dir > 0 ? 0 : Math.PI) + .20 * g.dir * -1 + g.turn, cy = Math.cos(yaw), sy = Math.sin(yaw), S = 1.08;
  const place = (p, n) => { const x = p[0] * cy + p[2] * sy, z = -p[0] * sy + p[2] * cy; return n ? [x, p[1], z] : [g.x + x * S, p[1] * S, g.z + z * S] };
  const phase = i => (g.step + [0, .25, .5, .75][i]) % 1, foot = i => paw(phase(i), STRIDE);          // left hind, left fore, right hind, right fore
  const sway = Math.sin(g.step * TAU) * .012, load = i => { const p = phase(i); return p < .72 ? Math.sin(p / .72 * Math.PI) : 0 };
  const lift = (load(1) + load(3)) * .012 + breath, y = v => v - low + lift, turn = g.look, hx = 1.17 - .10 * turn, hz = -.17 * turn * g.dir, hy = y(.735) - .03 * Math.sin(g.step * TAU * 2) * .2 + .07 * turn;
  tube([[-.83, y(.64), 0, .02, .02], [-.80, y(.645), 0, .10, .08], [-.68, y(.665), 0, .175, .135], [-.46, y(.685), 0, .215, .165], [-.12, y(.655), 0, .200, .165], [.22, y(.640), 0, .225, .180], [.52, y(.655), 0, .235, .175], [.74, y(.69), hz * .1, .195, .145], [.95, mix(y(.72), hy, .5), hz * .45, .155, .130], [hx - .01, hy, hz * .95, .135, .125], [hx + .05, hy, hz, .06, .06]], 5, 0, place);
  for (const side of [-1, 1]) {
    const hi = side < 0 ? 0 : 2, fo = side < 0 ? 1 : 3;
    // shoulder blade: it rides up over the back as the leg takes the weight. That is what makes a stalk look like one
    const up = load(fo); tube([[.40, y(.55), side * .115, .02, .02], [.45, y(.64), side * .115, .10, .055], [.54, y(.735 + .055 * up), side * .098, .115, .062], [.63, y(.745 + .06 * up), side * .085, .075, .05], [.68, y(.71 + .04 * up), side * .08, .01, .01]], 3, 0, place, 0, 1);
    { const [fx, fy] = foot(fo), px = .575 + fx, A = [.60, y(.590 + .035 * up)], lean = clamp((fx) * .5, -.2, .2), Wr = [px - .035 - lean * .12 - fy * .55, .155 + fy * 1.05 - low * .1], E = bend2(A, Wr, .262, .262, -1), z = side * (.115 - .02);
      tube([[A[0] - .01, A[1] + .13, z * .35, .07, .02], [A[0], A[1] + .03, z * .8, .125, .080], [mix(A[0], E[0], .6), mix(A[1], E[1], .6), z, .098, .070], [E[0], E[1], z, .070, .056], [mix(E[0], Wr[0], .5), mix(E[1], Wr[1], .5), z, .056, .048], [Wr[0], Wr[1], z, .047, .043], [px - .01 - fy * .3, .065 + fy, z, .044, .047], [px + .055, .046 + fy * .85, z, .044, .055], [px + .115, .034 + fy * .8, z, .026, .042], [px + .13, .03 + fy * .8, z, .002, .002]], 4, 1, place, 1, side * g.dir > 0 ? 1 : 0) }
    { const [fx, fy] = foot(hi), px = -.50 + fx, A = [-.545, y(.66)], back = clamp(-fx * .35, -.1, .16), K2 = [px - .150 - back * .4 - fy * .3, .235 + fy * 1.15 + back * .25 - low * .25], N2 = bend2(A, K2, .285, .285, 1), z = side * .105;
      tube([[A[0] - .02, A[1] + .13, z * .3, .10, .02], [A[0] - .01, A[1] + .03, z * .75, .175, .100], [mix(A[0], N2[0], .55), mix(A[1], N2[1], .55), z, .150, .085], [N2[0] - .015, N2[1], z, .096, .068], [mix(N2[0], K2[0], .55), mix(N2[1], K2[1], .55), z, .062, .048], [K2[0], K2[1], z, .043, .038], [mix(K2[0], px, .6), mix(K2[1], .05 + fy, .6), z, .039, .038], [px + .01, .055 + fy, z, .043, .046], [px + .07, .040 + fy * .9, z, .040, .052], [px + .12, .032 + fy * .85, z, .004, .004]], 4, 1, place, 1, side * g.dir > 0 ? 1 : 0) }
  }
  const flick = (a, b, k, where = place) => { a = where(a); b = where(b); ink.push(a[0], a[1], a[2] - .06, b[0], b[1], b[2] - .06, 90 + k, 0) };
  for (const side of [-1, 1]) for (const [i, x0, z] of [[side < 0 ? 1 : 3, .575, side * .115], [side < 0 ? 0 : 2, -.50, side * .125]]) { const [fx, fy] = foot(i), x = x0 + fx; for (const k of [.062, .088]) flick([x + k, .062 + fy * .85, z], [x + k + .012, .018 + fy * .82, z], k * 99) }
  const w = Math.sin(t * .9) * .08 + sway * 3, tip = Math.sin(t * 1.45 + 1) * .10 + (g.speed < .05 ? Math.sin(t * 3.1) * .07 : 0);
  tube([[-.74, y(.70), 0, .05, .045], [-.86, y(.66), w * .1, .048, .045], [-1.00, y(.50), w * .4, .042, .040], [-1.12, y(.33), w * .8, .038, .036], [-1.28, y(.235), w * 1.3, .036, .034], [-1.46, y(.25) + tip * .3, w * 1.9, .035, .033], [-1.60, y(.33) + tip, w * 2.2, .030, .028], [-1.65, y(.37) + tip * 1.2, w * 2.3, .003, .003]], 4, 2, place);
  // head: its own frame, so it can turn to look at you
  const ty = -turn * 1.5 * g.dir, hc = Math.cos(ty), hs = Math.sin(ty), nod = -.13 + .10 * turn, nc = Math.cos(nod), ns = Math.sin(nod);
  const hp = p => { const x = p[0] * nc - p[1] * ns, yy = p[0] * ns + p[1] * nc; return [hx + x * hc - p[2] * hs, hy + yy, hz + x * hs + p[2] * hc] };
  const placeH = (p, n) => { if (!n) return place(hp(p)); const x = p[0] * nc - p[1] * ns, yy = p[0] * ns + p[1] * nc; return place([x * hc - p[2] * hs, yy, x * hs + p[2] * hc], true) };
  tube([[-.15, .0, 0, .05, .05], [-.10, .008, 0, .145, .145], [-.02, .012, 0, .166, .192], [.06, .004, 0, .156, .184], [.120, -.014, 0, .128, .144], [.165, -.036, 0, .098, .108], [.210, -.046, 0, .084, .096], [.246, -.050, 0, .070, .080], [.266, -.048, 0, .042, .050], [.272, -.046, 0, .004, .004]], 6, 3, placeH, 1);
  for (const q of [-1, 1]) tube([[-.045, .10, q * .098, .034, .046], [-.050, .140, q * .116, .036, .054], [-.056, .172, q * .126, .029, .046], [-.060, .192, q * .130, .015, .026], [-.061, .197, q * .131, .001, .002]], 3, 4, placeH, 1);
  for (const q of [-1, 1]) for (const k of [0, 1, 2]) flick([.215, -.062 - k * .014, q * .088], [.15 + k * .01, -.03 - k * .055, q * .27], k + q * 5, placeH);
  g.eyes = [-1, 1].map(q => ({ p: placeH([.150, .030, q * .104]), n: placeH(unit([.80, .2, q * .56]), true) })); g.nose = placeH([.268, -.04, 0]); g.head = placeH([0, .17, 0]);
  nv = verts.length / 10; gl.bindBuffer(gl.ARRAY_BUFFER, meshBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(verts), gl.DYNAMIC_DRAW);
  gl.bindBuffer(gl.ARRAY_BUFFER, inkBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(ink), gl.DYNAMIC_DRAW);
}
function prowl(dt) {
  const g = tiger, half = W / 2 / f * g.z, edge = half + 1.9, rest = g.dir * Math.min(g.dir * g.stopAt, half - 1.85);   // stop with its face in view
  if (!g.here) { g.wait -= dt; g.speed = 0; if (g.wait < 0) { g.here = true; g.dir *= -1; g.z = 9.8 + rnd() * 2.8; g.x = -g.dir * edge; g.stopAt = W < H ? 0 : g.dir * half * (.4 * rnd() - .1); g.held = 0 } return }
  const near = g.held === 0 && Math.abs(g.x - rest) < .16 || g.held > 0 && g.held < 7.5;
  if (near) g.held += dt; const want = near ? 0 : .52; g.speed += (want - g.speed) * Math.min(1, dt * 1.7); if (g.speed < .012 && near) g.speed = 0;
  g.x += g.dir * g.speed * dt; g.step = (g.step + g.speed * dt / (STRIDE * 1.06)) % 1;
  const face = g.held > 1.3 && g.held < 6.2 ? 1 : 0; g.look += (face - g.look) * Math.min(1, dt * 2.1); g.crouch += ((near ? .8 : .15) - g.crouch) * Math.min(1, dt * 1.6);
  if (g.x * g.dir > edge) { g.here = false; g.wait = 2.5 }
}


/* ---- birds and eyes */
const signs = list => { if (!list.length) return; use(glyph); gl.bindVertexArray(gVao); gl.bindBuffer(gl.ARRAY_BUFFER, gBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(list.flat()), gl.DYNAMIC_DRAW); gl.uniform1i(glyph.u.heads, 1); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, list.length) };
const code = c => c.charCodeAt(0) - 33;
function birds(t) { const out = [], z = 52, span = W / f * z; for (let i = 0; i < 11; i++) { const k = i ? (i % 2 ? 1 : -1) * Math.ceil(i / 2) : 0, x = ((t * .8 + span * .90 - Math.abs(k) * span * .032 - (k < 0 ? .3 : 0)) % (span * 1.6)) - span * .8, y = cam[1] + H / f * z * ((W < H ? .15 : .20) + k * .013 + Math.sin(t * .4 + i * 2.1) * .004), flap = .3 + .7 * Math.abs(Math.sin(t * 2.6 + i * 1.7)); out.push([x, y, z, W < H ? .75 : 1.15, 1, 0, flap, code('v'), ...C.pen, 1]) } return out }

/* ---- drawing */
const C = Object.fromEntries(Object.entries(tint).map(([k, v]) => [k, rgb(v)]));
function use(p) { gl.useProgram(p.p); const u = p.u; gl.uniform2f(u.size, W, H); gl.uniform1f(u.f, f); gl.uniform1f(u.horizon, horizon); gl.uniform1f(u.time, S.t); gl.uniform1f(u.boil, Math.floor(S.t * 6) % 5); gl.uniform3f(u.cam, ...cam); for (const k in C) if (u[k]) gl.uniform3f(u[k], ...C[k]) }
function field(first, n) { if (n <= 0) return; use(grass); const u = grass.u; gl.uniform1f(u.plucked, S.plucked < 0 ? -1 : S.plucked - first); gl.uniform1f(u.hot, S.hot < 0 ? -1 : S.hot - first); gl.uniform4f(u.hand, ...S.hand, 0); gl.uniform4f(u.cat, tiger.x + tiger.dir * .3, tiger.z, tiger.dir * clamp(tiger.speed * 2.2), tiger.here ? 1 : 0); gl.uniform1i(u.lines, 0); gl.uniform1i(u.heads, 1); gl.bindVertexArray(vao); point(first); gl.drawArraysInstanced(gl.TRIANGLES, 0, strip.length / 3, n) }
function draw() {
  gl.viewport(0, 0, W, H); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); [lines, heads].forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t) });
  use(sheet); gl.uniform3f(sheet.u.sun, ...sun); gl.bindVertexArray(gVao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); signs(birds(S.t));
  // the horizon: a few loose strokes with gaps
  { const z = 48, half = W / 2 / f * z, y = cam[1], l = []; for (let i = 0; i < 90; i++) { const a = (i / 90 * 2 - 1) * half, b = a + half / 45; if (hash(i * 3.3) < .16) continue; l.push(a, y + (hash(i) - .5) * .05, z, b, y + (hash(i + 1) - .5) * .05, z, 77, 1); for (let j = 0; j < 3; j++) if (hash(i * 7.7 + j) < .5) { const x = mix(a, b, hash(i + j * 5.1)); l.push(x, y, z, x + (hash(i * j + 2.) - .4) * .3, y + .18 + .5 * hash(i * 2.9 + j), z, 78 + j, 0) } }
    use(nib); gl.uniform1f(nib.u.pass, 0); gl.bindVertexArray(inkVao); gl.bindBuffer(gl.ARRAY_BUFFER, inkBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(l), gl.DYNAMIC_DRAW); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, l.length / 8) }
  let cut = 0; while (cut < count && order[cut][1] > tiger.z) cut++;
  if (!S.bare) field(0, cut);
  if (tiger.here) { shape(S.t); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); gl.disable(gl.BLEND); use(skin); gl.uniform1i(skin.u.heads, 1); gl.uniform1f(skin.u.facing, tiger.dir); gl.bindVertexArray(meshVao); gl.drawArrays(gl.TRIANGLES, 0, nv);
    gl.enable(gl.BLEND); gl.depthMask(false); use(nib); gl.bindVertexArray(inkVao); for (const p of [1, 0]) { gl.uniform1f(nib.u.pass, p); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, ink.length / 8) } gl.depthMask(true); gl.disable(gl.DEPTH_TEST);
    signs(tiger.eyes.filter(e => e.n[2] < -.2).map(e => [...e.p, .078, 1, 0, 1, code('o'), ...C.gold, clamp(-e.n[2] * 2.4)])) }
  if (!S.bare) field(cut, count - cut);
}
function tick(dt) { S.t += dt; prowl(dt); cam[0] += (S.aim[0] * .16 - cam[0]) * Math.min(1, dt * 2.2); S.hand[2] *= Math.exp(-dt * 2.4) }
function resize() { sizeOf(); place(); plant(); S.plucked = S.hot = -1 }

/* ---- measuring and picking, in css pixels */
const project = (x, y, z) => { const d = z - cam[2]; return [(W / 2 + f * (x - cam[0]) / d) / dpr, (H - horizon - f * (y - cam[1]) / d) / dpr] };
const bendOf = (a, t) => { const g = windAt(a[0], a[1], t), h0 = a[0] - S.hand[0], h1 = (a[1] - S.hand[1]) * .5; return clamp(a[3] * 1.6 + .06 + .85 * g * (.7 + .6 * a[6]) + S.hand[2] * Math.exp(-(h0 * h0 + h1 * h1) * 2.2), -1.5, 1.5) || .01 };
function pose(i) { const a = order[i], b = bendOf(a, S.t), at = s => project(a[0] + a[2] * (1 - Math.cos(b * s)) / b, a[2] * Math.sin(b * s) / b, a[1]), k = f / (a[1] - cam[2]) / dpr; return { i, letter: letters[a[4]], z: a[1], root: at(0), mid: at(.5), tip: at(1), len: a[2] * k, char: a[2] / lineOf(letters[a[4]]).length * k, head: a[7] * k, bend: b } }
function pick(x, y, far = 46) { let best = null, score = far; for (let i = count - 1; i >= 0; i--) { const p = pose(i); let d = 1e9; const seg = (P, Q) => { const vx = Q[0] - P[0], vy = Q[1] - P[1], t = clamp(((x - P[0]) * vx + (y - P[1]) * vy) / (vx * vx + vy * vy)); d = Math.min(d, Math.hypot(x - P[0] - vx * t, y - P[1] - vy * t)) }; seg(p.root, p.mid); seg(p.mid, p.tip); if (p.head) d = Math.min(d, Math.max(0, Math.hypot(x - p.tip[0], y - p.tip[1] + p.head * .4) - p.head * .4)); if (!order[i][5]) d += 5; if (d < score) { score = d; best = p } } return best }
function stroke(x, y, dx) { const py = y * dpr - (H - horizon), z = clamp(f * (cam[1] - .4) / Math.max(py, 1), 4, 40); S.hand[0] = cam[0] + (x * dpr - W / 2) * z / f; S.hand[1] = z; S.hand[2] = clamp(S.hand[2] + dx * .02, -1.3, 1.3) }
sizeOf(); place(); plant();
return { S, C, tiger, tick, draw, resize, pick, pose, stroke, windAt, gl, get count() { return count }, get order() { return order } };
}
