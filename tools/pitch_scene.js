/* A field at dusk, in WebGL. Every stalk is the program that draws one letter, with that letter as its seed head.
   Distances are in metres. x runs right, y up and z away from the camera. */
function makeScene(cv, programs, still) {
const gl = cv.getContext('webgl2', { alpha: false, antialias: true, powerPreference: 'high-performance' });
if (!gl) return null;
cv.addEventListener('webglcontextlost', e => e.preventDefault());
const FONT = '"Field Mono"', letters = Object.keys(programs), SEG = 9, LONG = 64;
const phone = innerWidth < 700, TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, ease = t => (t = clamp(t), t * t * (3 - 2 * t));
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

/* ---- shaders */
const WIND = `
float gust(vec2 p, float t) {
  float a = .5 + .5 * sin(p.x * .55 + p.y * .13 - t * 1.25 + 1.5 * sin(p.y * .17 + t * .21));
  float b = .5 + .5 * sin(p.x * 1.3 - p.y * .4 - t * 2.3 + sin(p.x * .4 + t * .3));
  float c = .55 + .45 * sin(t * .21 + sin(t * .13) * 2.);
  return a * a * (.55 + .45 * b) * c;
}`;
const windAt = (x, y, t) => { const a = .5 + .5 * Math.sin(x * .55 + y * .13 - t * 1.25 + 1.5 * Math.sin(y * .17 + t * .21)), b = .5 + .5 * Math.sin(x * 1.3 - y * .4 - t * 2.3 + Math.sin(x * .4 + t * .3)), c = .55 + .45 * Math.sin(t * .21 + Math.sin(t * .13) * 2); return a * a * (.55 + .45 * b) * c };
const LIGHT = `
uniform float night;
vec3 haze(float x) { return mix(mix(vec3(.93, .47, .27), vec3(1., .70, .36), exp(-pow(x * 1.3, 2.))), vec3(.055, .085, .15), night); }
vec3 grade(vec3 c) { c = max(c, 0.); return c; }`;
const program = (vs, fs) => { const p = gl.createProgram(); for (const [k, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(k); gl.shaderSource(o, '#version 300 es\nprecision highp float;\n' + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o) } gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n) } return { p, u } };

const sky = program(`out vec2 q; void main() { q = vec2(gl_VertexID % 2, gl_VertexID / 2) * 2. - 1.; gl_Position = vec4(q, 0, 1); }`, `
in vec2 q; out vec4 o; uniform vec2 size; uniform float horizon, time; uniform vec3 sun; ${LIGHT}
float h1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + 1.), f.x), f.y); }
float fbm(vec2 p) { return .5 * noise(p) + .25 * noise(p * 2.1 + 3.) + .125 * noise(p * 4.3 + 7.) + .0625 * noise(p * 8.7); }
void main() {
  vec2 px = vec2(q.x * size.x, (q.y * .5 + .5) * size.y - horizon) / size.y; px.x *= .5;   // screen heights from the horizon
  float x = px.x - sun.x, y = px.y;
  vec3 c = mix(vec3(1., .69, .34), vec3(.93, .46, .25), smoothstep(0., .11, y));
  c = mix(c, vec3(.60, .33, .29), smoothstep(.07, .23, y)); c = mix(c, vec3(.25, .245, .28), smoothstep(.17, .36, y)); c = mix(c, vec3(.050, .125, .165), smoothstep(.29, .60, y));
  c = mix(c, c * vec3(.62, .60, .78), smoothstep(.1, 1.1, abs(x)) * .7);
  // long thin cloud, lit from below
  float cl = fbm(vec2(px.x * 2.2 + time * .004, y * 15. - px.x * .7)); float band = smoothstep(.45, .72, cl) * smoothstep(.02, .12, y) * smoothstep(.55, .18, y);
  c = mix(c, mix(vec3(1., .58, .30), vec3(.46, .25, .27), smoothstep(.05, .3, y)), band * .55);
  float d = length(vec2(x, y - sun.y));
  c += vec3(1., .50, .20) * (.38 * exp(-d * 4.5) + .30 * exp(-d * 14.));
  // the sun is a full stop: the same squarish dot
  vec2 s = abs(vec2(x, y - sun.y)) / sun.z; float r = pow(pow(s.x, 3.6) + pow(s.y, 3.6), 1. / 3.6); float e = 1.4 / size.y / sun.z;
  c = mix(c, vec3(1., .90, .62), 1. - smoothstep(1. - e, 1. + e, r));
  vec3 n = mix(vec3(.10, .15, .23), vec3(.018, .030, .068), smoothstep(0., .5, y)); 
  vec2 g = floor(px * 210.); float st = step(.9965, h1(g)) * (.4 + .6 * h1(g + 9.)); vec2 gp = abs(fract(px * 210.) - .5); n += st * step(max(gp.x, gp.y), .16) * smoothstep(.05, .3, y);
  c = mix(c, n, night);
  // hills, then the plain
  float hill = .018 + .028 * fbm(vec2(px.x * 3. + 4., 1.)) + .008 * noise(vec2(px.x * 90., 2.)) ;
  c = mix(c, mix(haze(x) * vec3(.62, .46, .56), vec3(.02, .035, .07), night), smoothstep(hill + .0015, hill - .0015, y));
  c = mix(c, haze(x) * mix(.72, .8, night), smoothstep(.012, -.004, y));
  c = mix(c, mix(vec3(.075, .060, .035), vec3(.010, .017, .027), night), smoothstep(0., -.16, y));
  o = vec4(grade(c), 1);
}`);

const grass = program(`
layout(location=0) in vec3 v;                 // along, side, 1 for the seed head
layout(location=1) in vec4 a;                 // x, z, length, lean
layout(location=2) in vec4 b;                 // which letter, characters, random, head size
const int which[${letters.length}] = int[${letters.length}](${letters.map(c => c.charCodeAt(0) - 33)});
uniform vec2 size; uniform float f, horizon, time, focus, plucked, hot; uniform vec3 cam; uniform vec4 hand, cat; uniform float sunx; ${WIND}
out vec2 uv; out vec4 w; out vec3 m; flat out float isHead, lit; out float shut;
void main() {
  float z = a.y - cam.z, s = v.x, id = float(gl_InstanceID);
  float g = gust(a.xy, time);
  float bend = a.w + .10 + 1.05 * g * (.75 + .5 * b.z) + .05 * sin(time * (3. + 4. * b.z) + b.z * 40.) * (.4 + g);
  vec2 h = a.xy - hand.xy; h.y *= .5; float near = exp(-dot(h, h) * 2.2); bend += hand.z * near;
  vec2 c = a.xy - cat.xy; c.y *= 1.5; float part = exp(-dot(c * vec2(.75, 1.), c) * 2.6) * cat.w; bend += part * (cat.z * .55 + .25 * sin(time * 9. + b.z * 30.) * abs(cat.z));
  bend = clamp(bend, -1.5, 1.5); if (abs(bend) < .01) bend = .01;
  float px = f / max(z, .05), coc = abs(1. / max(z, .3) - 1. / focus) * f * .0065;
  float wide = a.z / b.y / .61 * .92, half_ = wide * .5 * mix(1., .72, s);
  float soft = min(coc / (wide * px), .8), thin = max(1., 1.1 / (wide * px));
  vec2 p; float ang;
  if (v.z < .5) { ang = bend * s; p = a.z * vec2((1. - cos(ang)), sin(ang)) / bend; float tip = 1. - .82 * smoothstep(.90, 1., s); p += vec2(cos(ang), -sin(ang)) * v.y * half_ * tip * (1. + soft) * thin; uv = vec2(s, v.y * (1. + soft) * tip); shut = tip; }
  else { ang = bend; p = a.z * vec2((1. - cos(ang)), sin(ang)) / bend; vec2 up = vec2(sin(ang * .55), cos(ang * .55)), rt = vec2(up.y, -up.x); p += (rt * v.y * .305 + up * (s * 1.25 - .22)) * b.w; uv = vec2(v.y * .5 + .5, s); }
  vec3 P = vec3(a.x + p.x, p.y, z);
  float show = smoothstep(.55, 1.5, z) * (id == plucked ? 0. : 1.); if (v.z > .5 && b.w == 0.) show = 0.;
  gl_Position = show <= 0. ? vec4(9, 9, 9, 1) : vec4(2. * f * (P.x - cam.x) / size.x, 2. * f * (P.y - cam.y) / size.y + (2. * horizon / size.y - 1.) * z, 0., z);
  w = vec4(z, g + near * abs(hand.z) * .5 + part * abs(cat.z) * .4, soft, show * min(1., 1. / thin)); m = vec3(b.x, b.y, coc); isHead = v.z < .5 ? 0. : 2. + float(which[int(b.x)]);
  lit = id == hot ? 1. : 0.;
}`, `
in vec2 uv; in vec4 w; in vec3 m; flat in float isHead, lit; in float shut; out vec4 o; uniform sampler2D lines, heads; uniform vec2 size; uniform float dive, sunx; ${LIGHT}
void main() {
  float x = (gl_FragCoord.x / size.x - .5) * size.x / size.y - sunx, glow = exp(-x * x * 2.2), gust = clamp(w.y, 0., 1.);
  float fog = 1. - exp(-max(0., w.x - 3.) * .030); vec3 hz = haze(x) * mix(.86, .9, night);
  float bias = log2(1. + m.z * 1.2);
  if (isHead > .5) {
    vec2 cell = vec2(mod(isHead - 2., 16.), floor((isHead - 2.) / 16.)); vec2 t = texture(heads, (cell + vec2(uv.x, 1. - uv.y)) / vec2(16., 6.), bias).rg;
    float k = mix(t.r, t.g, .35 + .65 * gust);
    vec3 c = mix(vec3(.98, .72, .34), vec3(1., .93, .70), .25 + .5 * gust + .4 * glow); c = mix(c, vec3(.24, .36, .46) * (.7 + .8 * gust), night); c = mix(c, hz * 1.12, fog * .80); c = mix(c, vec3(1., .98, .88), lit); k = mix(k, t.g, lit);
    o = vec4(c, 1) * k * w.w; return;
  }
  float s = uv.x, edge = 1. - smoothstep(1. - w.z * 1.9 - fwidth(uv.y) * 1.2, 1. + w.z * .6, abs(uv.y) / max(shut, .05)); if (abs(s - .5) > .5) discard;
  float row = clamp(uv.y, -1., 1.) * .375 + .53;
  vec2 t = texture(lines, vec2(s * m.y / ${LONG}. * .99, (m.x + row) / ${letters.length}.), bias).rg;
  float k = mix(t.r, t.g, clamp(.1 + gust * 1.5, 0., 1.));
  // leaf: dark at the root, lit through from behind towards the tip
  float close = smoothstep(9., 3., w.x); vec3 leaf = mix(vec3(.022, .022, .016), vec3(.20, .130, .036), pow(s, 1.25)); leaf = mix(leaf, vec3(.62, .30, .070), pow(s, 2.2) * (.35 + .65 * glow)); leaf *= (.75 + .9 * gust * s) * mix(1., .42, close);
  vec3 ink = mix(vec3(.26, .22, .09), vec3(.95, .66, .24), smoothstep(0., .75, s)); ink = mix(ink, vec3(1., .88, .56), clamp(gust * 1.3 * s + .35 * glow * s, 0., 1.));
  leaf = mix(leaf, mix(vec3(.008, .014, .022), vec3(.035, .070, .092), s), night); ink = mix(ink, mix(vec3(.05, .09, .12), vec3(.26, .43, .54), s) * (.6 + .9 * gust), night);
  ink = mix(ink, vec3(1., .97, .82), lit); k = mix(k, t.g, lit); vec3 c = mix(leaf, ink, k); c = mix(c, hz, fog * mix(.35, 1., s));
  c *= 1. - .45 * dive * smoothstep(20., 3., w.x);
  o = vec4(grade(c), 1) * edge * w.w * mix(mix(.96, .50, close), 1., k);
}`);

const beast = program(`
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 t;
uniform vec2 size; uniform float f, horizon; uniform vec3 cam; out vec3 N, P; out vec4 T;
void main() { float z = p.z - cam.z; N = n; P = p; T = t; gl_Position = vec4(2. * f * (p.x - cam.x) / size.x, 2. * f * (p.y - cam.y) / size.y + (2. * horizon / size.y - 1.) * z, (z - 11.) / 40. * z, z); }`, `
in vec3 N, P; in vec4 T; out vec4 o; uniform sampler2D coat, heads; uniform vec2 size; uniform float sunx, facing, still; uniform vec3 cam; ${LIGHT}
const int flank[14] = int[14](7, 50, 8, 90, 7, 41, 8, 7, 50, 92, 8, 7, 41, 7);   // ( S ) { ( J ) ( S } ) ( J (
float letter(int g, vec2 q, vec2 dx, vec2 dy) {                    // q runs 0 to 1 across and down one letter
  if (q.x < 0. || q.x > 1. || q.y < 0. || q.y > 1.) return 0.;
  vec2 k = vec2(1. / 16., .76 / 6.); return textureGrad(heads, vec2(float(g % 16) / 16., (float(g / 16) + .20) / 6.) + q * k, dx * k, dy * k).g;
}
void main() {
  float part = T.w, s = T.x, a = T.y, side = abs(a);               // metres along, and the angle round (0 is the back)
  vec3 n = normalize(N); if (n.z > 0.) n = -n;
  vec2 q = vec2(0), d1, d2; float black = 0., white = 0.;
  if (part < .5) {                                                 // trunk and neck: one tall letter after another, top at the spine
    float c = s * 7.2 * facing; q = vec2(c, (side - .06) / 2.05); d1 = dFdx(q); d2 = dFdy(q); float id = floor(c); int k = int(mod(id, 14.));
    q.x = fract(c); float tall = .82 + .26 * fract(sin(id * 7.3) * 91.7); q.y = (q.y - .10 * fract(sin(id * 3.1) * 47.)) / tall; black = letter(flank[k], (q - vec2(.5, 0)) * vec2(.86, 1) + vec2(.5, 0), d1, d2);
    white = smoothstep(2.0, 2.7, side);
  } else if (part < 1.5) {                                         // legs: tildes, lying across
    float c = s * 9.; q = vec2(side / 3.1, c); d1 = dFdx(q); d2 = dFdy(q); q.y = fract(c); q.y = .5 + (q.y - .5) * .36; black = letter(93, q, d1 * vec2(1, .36), d2 * vec2(1, .36)) * smoothstep(.60, .52, s) * smoothstep(.06, .12, s); white = smoothstep(1.9, 2.8, side) * .6;
  } else if (part < 2.5) { float q = s * 8.5, w = fwidth(q); black = max(1. - smoothstep(.45 - w, .45 + w, abs(fract(q) - .5) * 2.), smoothstep(.76, .79, s));   // tail
  } else if (part < 3.5) {                                         // head: a caret or two on the brow, brackets on the cheeks
    float up = T.x, across = abs(T.y), fwd = T.z;                  // the face, seen from the front
    float v = (up - fwd) * .7071; q = vec2(T.y / .20 + .5, .5); float c = (.150 - v) / .052; d1 = vec2(dFdx(q.x), dFdx(c) * .5); d2 = vec2(dFdy(q.x), dFdy(c) * .5); q.y = fract(c) * .5; if (c > 0. && c < 3. && fwd < .17) black = letter(61, q, d1, d2);
    q = vec2((fwd + .135) / .062 * facing, (.135 - up) / .29); d1 = dFdx(q); d2 = dFdy(q); q.x = fract(q.x); if (fwd > -.135 && fwd < .055 && across > .085) black = max(black, letter(facing > 0. ? 8 : 7, q, d1, d2));
    white = smoothstep(-.045, -.075, up) * smoothstep(.20, .10, fwd) + smoothstep(.17, .20, fwd) * smoothstep(-.030, -.050, up);
    white += exp(-pow((up - .078) * 38., 2.) - pow((across - .078) * 32., 2.)) * 1.2 + .8 * exp(-pow((up + .02) * 36., 2.) - pow((across - .13) * 30., 2.));
    black = max(black, smoothstep(1.35, 1.0, length(vec2((up - .030) * 36., (across - .104) * 24.))) * step(.08, fwd));
    float nose = step(.225, fwd) * smoothstep(.004, .0, across - .040 * smoothstep(-.085, -.045, up)) * smoothstep(-.022, -.027, up) * step(-.082, up); float lip = step(.2, fwd) * smoothstep(.0045, .003, abs(up + .098 - .35 * across + 2.2 * across * across)) + step(.24, fwd) * smoothstep(.004, .003, across) * step(up, -.075) * step(-.10, up);
    black = max(black, clamp(max(nose * .82, lip), 0., 1.)); white = clamp(white, 0., 1.) * (1. - black);
  } else { black = smoothstep(.45, .6, s) * .9; white = .7; }
  vec2 g = part < 2.5 && part > .5 ? vec2(s * 1.4, a * .13) : part > 2.5 ? vec2(T.x * 1.1, (T.z - T.y * .4) * 1.0) : vec2(a * .27, s * 1.05);
  vec2 t = texture(coat, g).rg; float ink = mix(t.r, t.g, .35) * (part > 2.5 ? .45 : 1.);
  float x = (gl_FragCoord.x / size.x - .5) * size.x / size.y - sunx, h = smoothstep(.05, .95, P.y);
  float rim = pow(1. - abs(n.z), 2.) * smoothstep(.1, .8, n.y + .3), light = .55 + .60 * pow(clamp(n.y * .5 + .5, 0., 1.), 1.5);
  // the body wears the colours of the grass, warmer while it moves
  vec3 ground = mix(mix(vec3(.17, .115, .035), vec3(.50, .29, .085), h), vec3(.60, .245, .05), .55 * (1. - still) * h); ground = mix(ground, vec3(.80, .64, .42), white * mix(.55, .85, step(2.5, part)) * h);
  vec3 c = mix(ground, mix(vec3(.62, .42, .14), vec3(1., .74, .34), h), ink * .8) * light + vec3(1., .60, .26) * rim * .75;
  c = mix(c, vec3(.020, .012, .012) + vec3(.30, .13, .06) * rim, black);
  c = mix(c, (vec3(.030, .055, .072) + ink * vec3(.13, .22, .27)) * light + rim * vec3(.10, .17, .22), night); c = mix(c, vec3(.004, .007, .012), black * night);
  c = mix(c, haze(x) * .8, 1. - exp(-max(0., P.z - cam.z - 3.) * .010));
  o = vec4(c, 1);
}`);

const glyph = program(`
layout(location=0) in vec2 v; layout(location=1) in vec4 a; layout(location=2) in vec4 b; layout(location=3) in vec4 c;   // place and size; right vector and glyph; colour
uniform vec2 size; uniform float f, horizon; uniform vec3 cam; out vec2 uv; out vec4 col;
void main() { float z = a.z - cam.z; vec2 r = b.xy, u = vec2(-r.y, r.x) * b.z; vec2 p = a.xy + (r * v.x * .305 + u * (v.y * .625)) * a.w; uv = (vec2(mod(b.w, 16.), floor(b.w / 16.)) + vec2(v.x * .5 + .5, .5 - v.y * .5)) / vec2(16., 6.); col = c;
  gl_Position = vec4(2. * f * (p.x - cam.x) / size.x, 2. * f * (p.y - cam.y) / size.y + (2. * horizon / size.y - 1.) * z, 0., z); }`, `
in vec2 uv; in vec4 col; out vec4 o; uniform sampler2D heads; void main() { o = vec4(col.rgb, col.a > 0. ? 1. : 0.) * texture(heads, uv).g * abs(col.a); }`);

/* ---- textures: red holds Light and green holds Bold. They can share a cell because they share a width */
const texture = (w, h, draw, wrap) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, w, h); x.globalCompositeOperation = 'lighter'; x.textBaseline = 'alphabetic'; for (const [weight, color] of [[300, '#f00'], [700, '#0f0']]) { x.fillStyle = color; draw(x, weight) }
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, wrap ? gl.REPEAT : gl.CLAMP_TO_EDGE); return t };
const lineOf = c => programs[c].line.slice(0, LONG), rowH = 64, fs = 2048 * .99 / LONG / .61;
const lines = texture(2048, rowH * letters.length, (x, w) => { x.font = `${w} ${fs}px ${FONT}`; letters.forEach((c, i) => x.fillText(lineOf(c), 0, i * rowH + rowH * .70)) });
const all = []; for (let i = 33; i < 127; i++) all.push(String.fromCharCode(i));
const heads = texture(1952, 1500, (x, w) => { x.font = `${w} 200px ${FONT}`; all.forEach((c, i) => x.fillText(c, i % 16 * 122, (i >> 4) * 250 + 206)) });
const walk = paw.toString().replace(/\s*\/\/[^\n]*/g, '').replace(/\s+/g, ' ');
const coat = texture(2048, 2048, (x, w) => { const n = 14, h = 2048 / n, size = h / .98, cols = Math.floor(2048 / (size * .61)); x.font = `${w} ${size}px ${FONT}`; for (let i = 0; i < n; i++) x.fillText(walk.repeat(4).slice(i * 13 % walk.length).slice(0, cols), (2048 - cols * size * .61) / 2, i * h + h * .76) }, true);

const S = { t: 0, night: 0, dive: 0, tilt: 0, plucked: -1, hot: -1, hand: [0, 9, 0], cam: [0, 1.06, 0], aim: [0, 0] }; let cam = S.cam;

/* ---- the field */
let detail = 1, W, H, dpr, f, horizon, count = 0, blades, order, seeds = new Int32Array(0);
const sizeOf = () => { dpr = Math.min(devicePixelRatio || 1, phone ? 2 : 1.75) * detail; W = cv.width = Math.round(cv.clientWidth * dpr); H = cv.height = Math.round(cv.clientHeight * dpr); f = Math.min(H * 3.7, W * 3.6); f = Math.max(f, H * 1.5); horizon = H * level() }, level = () => (W < H ? .60 : .585) - .15 * S.tilt;
const inst = gl.createBuffer();
const blade = SEG => { const vao = gl.createVertexArray(), strip = []; for (let i = 0; i < SEG; i++) for (const [a, b] of [[0, -1], [0, 1], [1, -1], [1, -1], [0, 1], [1, 1]]) strip.push((i + a) / SEG, b, 0); for (const [a, b] of [[0, -1], [0, 1], [1, -1], [1, -1], [0, 1], [1, 1]]) strip.push(a, b, 1);
gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(strip), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
gl.bindBuffer(gl.ARRAY_BUFFER, inst); for (const i of [1, 2]) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1) } return { vao, n: strip.length / 3 } }, near = blade(SEG), far = blade(3);
const point = first => { gl.bindBuffer(gl.ARRAY_BUFFER, inst); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, first * 32); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 32, first * 32 + 16) };
function plant() {
  seed = 11; const out = [], reach = W / 2 / f, thin = phone ? .62 : 1;
  for (let z = 2.1; z < 95; ) {
    const far = clamp((z - 16) / 50), step = .05 + z * .006 + far * .25, half = reach * z + .9 + z * .03;
    const open = ease((z - 4.2) / 2.2) * (1 - ease((z - 11.2) / 3));                          // lower grass in front of the tiger's path
    const per = (z < 5.2 ? 6 : mix(27, 15, open) * mix(1, .30, far)) * thin * (1 + far) ;
    for (let n = per * step * half * 2 + rnd(); n >= 1; n--) {
      const x = (rnd() * 2 - 1) * half, clump = .5 + .5 * Math.sin(x * 2.1 + z * 1.7) * Math.sin(x * .8 - z * .6 + 2), c = rnd() * letters.length | 0, chars = lineOf(letters[c]).length;
      if (z < 5.2 && Math.abs(x) < half * .62) continue;                                       // keep the middle clear up close
      let char = (.0195 + .009 * rnd()) * mix(1, .58 + .30 * clump, open) * mix(1, 1.7, far), len = char * chars; const top = mix(1.12, .56, open) * mix(1, 1.25, far); if (len > top) { char *= top / len; len = top } if (len < .38) { char *= .38 / len * 1.05; len = char * chars }
      const head = rnd() < (z < 9 ? .24 : z < 34 ? .20 : 0) ? (.075 + .05 * rnd()) * mix(1, .85, open) * mix(1, 1.5, far) : 0;
      out.push([x, z + rnd() * step, len, (rnd() - .5) * .34, c, chars, rnd(), head]);
    }
    z += step;
  }
  out.sort((a, b) => b[1] - a[1]); order = out; count = out.length; blades = new Float32Array(out.flat());
  // the head's glyph index is not the line's index, so remember it for picking
  gl.bindBuffer(gl.ARRAY_BUFFER, inst); gl.bufferData(gl.ARRAY_BUFFER, blades, gl.STATIC_DRAW);
}

/* ---- the tiger: tubes along a moving skeleton */
const RING = 22, verts = []; let mesh = new Float32Array(0), nv = 0; const meshVao = gl.createVertexArray(), meshBuf = gl.createBuffer();
gl.bindVertexArray(meshVao); gl.bindBuffer(gl.ARRAY_BUFFER, meshBuf); [3, 3, 4].reduce((o, n, i) => (gl.enableVertexAttribArray(i), gl.vertexAttribPointer(i, n, gl.FLOAT, false, 40, o * 4), o + n), 0);
const catmull = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
const V = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l] };
/* keys: [x, y, z, height radius, width radius]; the skin is closed by letting the end radii go to nothing */
function tube(keys, sub, part, place, along, plain = 0) {
  const rows = [], n = keys.length; let s = 0, last = null;
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < sub + (i === n - 2 ? 1 : 0); j++) { const t = j / sub, k = [0, 1, 2, 3, 4].map(q => catmull(keys[Math.max(0, i - 1)][q], keys[i][q], keys[i + 1][q], keys[Math.min(n - 1, i + 2)][q], t)); if (last) s += Math.hypot(k[0] - last[0], k[1] - last[1], k[2] - last[2]); last = k; rows.push([k, s]) }
  const total = s, grid = rows.map(([k, s], i) => { const p = rows[Math.max(0, i - 1)][0], q = rows[Math.min(rows.length - 1, i + 1)][0], T = unit([q[0] - p[0], q[1] - p[1], q[2] - p[2]]); let L = cross(T, Math.abs(T[1]) > .93 ? [T[1] > 0 ? -1 : 1, 0, 0] : [0, 1, 0]); if (part === 1) L = [0, 0, 1]; L = unit(L); if (L[2] < 0 && part === 1) L = L.map(x => -x); const U = unit(cross(L, T)); const ring = [];
    for (let r = 0; r <= RING; r++) { const a = (r / RING * 2 - 1) * Math.PI, c = Math.cos(a), d = Math.sin(a), e = .9, y = Math.sign(c) * Math.abs(c) ** e * Math.max(k[3], .001), z = Math.sign(d) * Math.abs(d) ** e * Math.max(k[4], .001); ring.push({ p: V(V(k, U, y), L, z), a, s: along ? s / total : s }) } return ring });
  const N = (i, r) => { const A = grid[Math.max(0, i - 1)][r].p, B = grid[Math.min(grid.length - 1, i + 1)][r].p, C = grid[i][r === 0 ? RING - 1 : r - 1].p, D = grid[i][r === RING ? 1 : r + 1].p; return unit(cross([B[0] - A[0], B[1] - A[1], B[2] - A[2]], [D[0] - C[0], D[1] - C[1], D[2] - C[2]])) };
  const at = (i, r) => { const g = grid[i][r], n = N(i, r); if (!g.n) { g.w = place(g.p); g.n = place(n, true); const [x, y, z] = g.p; g.t = part === 3 ? [y, z, x] : plain ? [x + .87, Math.acos(clamp((y - .635) / .235, -1, 1)) * Math.sign(z), 0] : [g.s, g.a, 0] } verts.push(...g.w, ...g.n, ...g.t, part) };
  for (let i = 0; i < grid.length - 1; i++) for (let r = 0; r < RING; r++) { at(i, r); at(i + 1, r); at(i, r + 1); at(i, r + 1); at(i + 1, r); at(i + 1, r + 1) }
}
const bend2 = (A, C, l1, l2, dir) => { let dx = C[0] - A[0], dy = C[1] - A[1], d = clamp(Math.hypot(dx, dy), .05, (l1 + l2) * .999); const k = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - k * k)); dx /= d; dy /= d; return [A[0] + dx * k - dy * h * dir, A[1] + dy * k + dx * h * dir] };
const tiger = { x: 0, z: 10.4, dir: 1, speed: 0, step: 0, look: 0, crouch: 0, here: true, wait: 0, stopAt: phone ? .1 : .35, held: 0, turn: 0, eyes: [] };
const STRIDE = .98;
function shape(t) {
  verts.length = 0; const g = tiger, low = .045 + .10 * g.crouch, breath = Math.sin(t * 1.9) * .004, yaw = (g.dir > 0 ? 0 : Math.PI) + .20 * g.dir * -1 + g.turn, cy = Math.cos(yaw), sy = Math.sin(yaw), S = 1.08;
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
      tube([[A[0] - .01, A[1] + .13, z * .35, .07, .02], [A[0], A[1] + .03, z * .8, .125, .080], [mix(A[0], E[0], .6), mix(A[1], E[1], .6), z, .098, .070], [E[0], E[1], z, .070, .056], [mix(E[0], Wr[0], .5), mix(E[1], Wr[1], .5), z, .056, .048], [Wr[0], Wr[1], z, .047, .043], [px - .01 - fy * .3, .065 + fy, z, .044, .047], [px + .055, .046 + fy * .85, z, .044, .055], [px + .115, .034 + fy * .8, z, .026, .042], [px + .13, .03 + fy * .8, z, .002, .002]], 4, 1, place, 1) }
    { const [fx, fy] = foot(hi), px = -.50 + fx, A = [-.545, y(.66)], back = clamp(-fx * .35, -.1, .16), K2 = [px - .150 - back * .4 - fy * .3, .235 + fy * 1.15 + back * .25 - low * .25], N2 = bend2(A, K2, .285, .285, 1), z = side * .105;
      tube([[A[0] - .02, A[1] + .13, z * .3, .10, .02], [A[0] - .01, A[1] + .03, z * .75, .175, .100], [mix(A[0], N2[0], .55), mix(A[1], N2[1], .55), z, .150, .085], [N2[0] - .015, N2[1], z, .096, .068], [mix(N2[0], K2[0], .55), mix(N2[1], K2[1], .55), z, .062, .048], [K2[0], K2[1], z, .043, .038], [mix(K2[0], px, .6), mix(K2[1], .05 + fy, .6), z, .039, .038], [px + .01, .055 + fy, z, .043, .046], [px + .07, .040 + fy * .9, z, .040, .052], [px + .12, .032 + fy * .85, z, .004, .004]], 4, 1, place, 1) }
  }
  const w = Math.sin(t * .9) * .08 + sway * 3, tip = Math.sin(t * 1.45 + 1) * .10 + (g.speed < .05 ? Math.sin(t * 3.1) * .07 : 0);
  tube([[-.74, y(.70), 0, .05, .045], [-.86, y(.66), w * .1, .048, .045], [-1.00, y(.50), w * .4, .042, .040], [-1.12, y(.33), w * .8, .038, .036], [-1.28, y(.235), w * 1.3, .036, .034], [-1.46, y(.25) + tip * .3, w * 1.9, .035, .033], [-1.60, y(.33) + tip, w * 2.2, .030, .028], [-1.65, y(.37) + tip * 1.2, w * 2.3, .003, .003]], 4, 2, place);
  // head: its own frame, so it can turn to look at you
  const ty = -turn * 1.5 * g.dir, hc = Math.cos(ty), hs = Math.sin(ty), nod = -.13 + .10 * turn, nc = Math.cos(nod), ns = Math.sin(nod);
  const hp = p => { const x = p[0] * nc - p[1] * ns, yy = p[0] * ns + p[1] * nc; return [hx + x * hc - p[2] * hs, hy + yy, hz + x * hs + p[2] * hc] };
  const placeH = (p, n) => { if (!n) return place(hp(p)); const x = p[0] * nc - p[1] * ns, yy = p[0] * ns + p[1] * nc; return place([x * hc - p[2] * hs, yy, x * hs + p[2] * hc], true) };
  tube([[-.15, .0, 0, .05, .05], [-.10, .008, 0, .145, .145], [-.02, .012, 0, .166, .192], [.06, .004, 0, .156, .184], [.120, -.014, 0, .128, .144], [.165, -.036, 0, .098, .108], [.210, -.046, 0, .084, .096], [.246, -.050, 0, .070, .080], [.266, -.048, 0, .042, .050], [.272, -.046, 0, .004, .004]], 6, 3, placeH, 1);
  for (const q of [-1, 1]) tube([[-.045, .10, q * .098, .034, .046], [-.050, .140, q * .116, .036, .054], [-.056, .172, q * .126, .029, .046], [-.060, .192, q * .130, .015, .026], [-.061, .197, q * .131, .001, .002]], 3, 4, placeH, 1);
  g.eyes = [-1, 1].map(q => ({ p: placeH([.150, .030, q * .104]), n: placeH(unit([.80, .2, q * .56]), true) })); g.nose = placeH([.268, -.04, 0]); g.head = placeH([0, .17, 0]);
  const data = mesh.length === verts.length ? mesh : (mesh = new Float32Array(verts.length)); data.set(verts); nv = verts.length / 10;
  gl.bindBuffer(gl.ARRAY_BUFFER, meshBuf); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
}
function prowl(dt) {
  const g = tiger, half = W / 2 / f * g.z, edge = half + 1.9, rest = g.dir * Math.min(g.dir * g.stopAt, half - 1.85);   // stop with its face in view
  if (!g.here) { g.wait -= dt; g.speed = 0; if (g.wait < 0) { g.here = true; g.dir *= -1; g.z = 9.8 + rnd() * 2.8; g.x = -g.dir * edge; g.stopAt = phone ? 0 : g.dir * half * (.4 * rnd() - .1); g.held = 0 } return }
  const near = g.held === 0 && Math.abs(g.x - rest) < .16 || g.held > 0 && g.held < 7.5;
  if (near) g.held += dt; const want = near ? 0 : .52; g.speed += (want - g.speed) * Math.min(1, dt * 1.7); if (g.speed < .012 && near) g.speed = 0;
  g.x += g.dir * g.speed * dt; g.step = (g.step + g.speed * dt / (STRIDE * 1.06)) % 1;
  const dark = S.night > .75, stay = dark && g.here && g.x * g.dir < half - 1.7 && g.x * g.dir > -half * .8; if (stay) { g.speed *= Math.exp(-dt * 2); g.held = Math.min(g.held || .01, 1) } const face = stay || g.held > 1.3 && g.held < 6.2 ? 1 : 0; g.look += (face - g.look) * Math.min(1, dt * 2.1); g.crouch += ((near ? .8 : .15) - g.crouch) * Math.min(1, dt * 1.6);
  if (g.x * g.dir > edge) { g.here = false; g.wait = 2.5 }
}

/* ---- letters that fly, and the eyes */
const gVao = gl.createVertexArray(), gBuf = gl.createBuffer(); gl.bindVertexArray(gVao); { const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, gBuf); for (const i of [1, 2, 3]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 48, (i - 1) * 16); gl.vertexAttribDivisor(i, 1) } }
const signs = list => { if (!list.length) return; gl.useProgram(glyph.p); common(glyph); gl.bindVertexArray(gVao); gl.bindBuffer(gl.ARRAY_BUFFER, gBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(list.flat()), gl.DYNAMIC_DRAW); gl.uniform1i(glyph.u.heads, 1); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, list.length) };
const code = c => c.charCodeAt(0) - 33;
function birds(t) { const out = []; for (let i = 0; i < 11; i++) { const k = i ? (i % 2 ? 1 : -1) * Math.ceil(i / 2) : 0, z = 52, span = W / f * z, x = ((t * .7 + 17 - Math.abs(k) * .95 - (k < 0 ? .3 : 0) + span * .3) % (span * 1.6)) - span * .8, y = cam[1] + H / f * z * ((phone ? .13 : .09) + k * .0085 + Math.sin(t * .3 + i * 2.1) * .003), flap = .35 + .65 * Math.abs(Math.sin(t * 3.1 + i * 1.7)); out.push([x, y, z, .72, 1, 0, flap, code('v'), (.16), .07, .10, .85 * ease((x / span + (phone ? .5 : -.17)) * 9)]) } return out }

/* ---- drawing */
const sun = [.20, .052, .046]; const place = () => { sun[0] = Math.min(.20, W / H * .30) };
function common(p) { const u = p.u; gl.uniform2f(u.size, W, H); gl.uniform1f(u.f, f); gl.uniform1f(u.horizon, horizon); gl.uniform3f(u.cam, ...cam); if (u.night) gl.uniform1f(u.night, S.night); if (u.sunx) gl.uniform1f(u.sunx, sun[0]) }
function field(first, n, b = near) { if (n <= 0) return; gl.useProgram(grass.p); common(grass); const u = grass.u; gl.uniform1f(u.time, S.t); gl.uniform1f(u.focus, mix(13.5, 3.4, S.dive)); gl.uniform1f(u.dive, S.dive); gl.uniform1f(u.plucked, S.plucked < 0 ? -1 : S.plucked - first); gl.uniform1f(u.hot, S.hot < 0 ? -1 : S.hot - first); gl.uniform4f(u.hand, S.hand[0], S.hand[1], S.hand[2], 0); gl.uniform4f(u.cat, tiger.x + tiger.dir * .3, tiger.z, tiger.dir * clamp(tiger.speed * 2.2), tiger.here ? 1 : 0); gl.uniform1i(u.lines, 0); gl.uniform1i(u.heads, 1); gl.bindVertexArray(b.vao); point(first); gl.drawArraysInstanced(gl.TRIANGLES, 0, b.n, n) }
function draw() {
  gl.viewport(0, 0, W, H); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); [lines, heads, coat].forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t) });
  gl.useProgram(sky.p); common(sky); gl.uniform1f(sky.u.time, S.t); gl.uniform3f(sky.u.sun, sun[0], sun[1] - .30 * S.night, sun[2]); gl.bindVertexArray(gVao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); if (S.night < .9) signs(birds(S.t));
  let cut = 0; while (cut < count && order[cut][1] > tiger.z) cut++;
  let mid = 0; while (mid < cut && order[mid][1] > 19) mid++; if (!S.bare) { field(0, mid, far); field(mid, cut - mid) }
  if (tiger.here) { shape(S.t); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); gl.disable(gl.BLEND); gl.useProgram(beast.p); common(beast); gl.uniform1i(beast.u.coat, 2); gl.uniform1i(beast.u.heads, 1); gl.uniform1f(beast.u.facing, tiger.dir); gl.uniform1f(beast.u.still, 1 - clamp(tiger.speed / .5)); gl.bindVertexArray(meshVao); gl.drawArrays(gl.TRIANGLES, 0, nv); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND);
    const glow = mix(1, 1.6, S.night), e = tiger.eyes.filter(e => e.n[2] < -.2).map(e => [...e.p, .074, 1, 0, 1, code('o'), 1 * glow, .78 * glow, .22 * glow, -clamp(-e.n[2] * 2.2)]); signs(e) }
  if (!S.bare) field(cut, count - cut);
}
function tick(dt) { S.t += dt; horizon = H * level(); prowl(dt); const k = Math.min(1, dt * 2.2), d = ease(S.dive); cam[0] += (S.aim[0] * .22 + Math.sin(S.t * .17) * .06 - cam[0]) * k; cam[1] = mix(1.06, .80, d) + Math.sin(S.t * .23) * .008 - S.aim[1] * .03; cam[2] = mix(0, 1.2, d); S.hand[2] *= Math.exp(-dt * 2.4) }
function resize() { const w = cv.width, h = cv.height; sizeOf(); place(); if (w !== W || h !== H || !count) { plant(); S.plucked = -1 } }

/* ---- measuring and picking, in css pixels */
const project = (x, y, z) => { const d = z - cam[2]; return [(W / 2 + f * (x - cam[0]) / d) / dpr, (H - horizon - f * (y - cam[1]) / d) / dpr] };
const bendOf = (a, t) => { const g = windAt(a[0], a[1], t), h0 = a[0] - S.hand[0], h1 = (a[1] - S.hand[1]) * .5; return clamp(a[3] + .10 + 1.05 * g * (.75 + .5 * a[6]) + S.hand[2] * Math.exp(-(h0 * h0 + h1 * h1) * 2.2), -1.5, 1.5) || .01 };
function pose(i) { const a = order[i], b = bendOf(a, S.t), at = s => project(a[0] + a[2] * (1 - Math.cos(b * s)) / b, a[2] * Math.sin(b * s) / b, a[1]); return { i, letter: letters[a[4]], z: a[1], root: at(0), mid: at(.5), tip: at(1), char: a[2] / a[5] * f / (a[1] - cam[2]) / dpr, head: a[7] * f / (a[1] - cam[2]) / dpr, bend: b } }
function pick(x, y) { let best = null, score = 1e9; for (let i = count - 1; i >= 0; i--) { const a = order[i]; if (a[1] > 26) break; const p = pose(i); let d = 1e9; const seg = (P, Q) => { const vx = Q[0] - P[0], vy = Q[1] - P[1], t = clamp(((x - P[0]) * vx + (y - P[1]) * vy) / (vx * vx + vy * vy)); d = Math.min(d, Math.hypot(x - P[0] - vx * t, y - P[1] - vy * t)) }; seg(p.root, p.mid); seg(p.mid, p.tip); if (a[7]) d = Math.min(d, Math.max(0, Math.hypot(x - p.tip[0], y - p.tip[1] + p.head * .4) - p.head * .4)); const s = Math.max(0, d - p.char * .8) + a[1] * .35 + (a[1] < 3.4 ? 6 : 0); if (s < score) { score = s; best = p } } return best }
function stroke(x, y, dx) { const py = y * dpr - (H - horizon), z = clamp(f * (cam[1] - .55) / Math.max(py, 1), 2.5, 40) + cam[2]; S.hand[0] = cam[0] + (x * dpr - W / 2) * (z - cam[2]) / f; S.hand[1] = z; S.hand[2] = clamp(S.hand[2] + dx * .02, -1.3, 1.3) }
sizeOf(); place(); plant();
const lighter = () => { if (detail > .5) { detail *= .8; const keep = S.plucked, n = count; sizeOf(); place() } };
return { S, tiger, lighter, tick, draw, resize, pick, pose, project, stroke, windAt, gl, get count() { return count }, get order() { return order }, letters };
}
