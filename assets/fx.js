/* codeimage fx — what the browser can draw beyond plain HTML/CSS/SVG. Loaded automatically by base.js.
 * Everything runs locally inside the headless Chrome (GPU via WebGL); no network, no images needed.
 *
 *   CI.shader(name | glsl, {seed, k, quiet, grain, uniforms, el, z})   WebGL2 fragment-shader background → <canvas>
 *        presets in CI.shaders: gradient · aurora · silk · nebula · liquid · topo   (colours from the theme)
 *   CI.texture(kind, {opacity, scale, seed, light, z})                  SVG-filter surface: paper · linen · concrete · noise · clouds · marble
 *   CI.canvas2d({w, h, z, el})                                         a DPR-sharp 2D canvas → {cv, ctx}
 *   CI.bokeh({n, size, colors, seed, area, opacity}) · CI.stars({n, seed}) · CI.rays({x, y, n, color, opacity}) · CI.spot(x, y, r, color, opacity)
 *   CI.mockup(kind, content, {x, y, w, tilt, rz, title, radius})       CSS-3D device frames: browser · phone · laptop · card
 *   CI.sketch(svg, {seed, rough, stroke, width})                       hand-drawn lines: .line .rect .ellipse .arrow .path .underline (hachure fills)
 *   CI.three(async (t) => { … }, {camera, view, fov, pos, target, ground, env, key, el, z})   real 3D (three.js, local)
 *        t: THREE · scene · camera · renderer · mat · box · sphere · cyl · cone · torus · capsule · extrude · group · add · toScreen
 */
(function () {
  const CI = window.CI;
  const dpr = () => window.devicePixelRatio || 1;

  // any CSS colour (hex, rgb(), var(--x), theme names) → [r, g, b] 0–1
  const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  CI.rgb = function (c) {
    if (typeof c === 'string' && /^(accent|accent2|accent3|bg|fg|dim|card|line)$/.test(c)) c = `var(--${c})`;
    if (typeof c === 'string' && c.startsWith('var(')) c = CI.css(c.slice(4, -1).trim()) || '#888';
    probe.clearRect(0, 0, 1, 1);
    probe.fillStyle = '#000'; probe.fillStyle = c; probe.fillRect(0, 0, 1, 1);
    const d = probe.getImageData(0, 0, 1, 1).data;
    return [d[0] / 255, d[1] / 255, d[2] / 255];
  };
  CI.hex = (c) => '#' + CI.rgb(c).map((v) => Math.round(v * 255).toString(16).padStart(2, '0')).join('');
  const seedNum = (s) => CI.rand(s ?? 1)() * 97 + 3;
  const layer = (el, z) => ({ position: 'absolute', left: 0, top: 0, zIndex: z, pointerEvents: 'none' });

  // ── WebGL2 shader backgrounds ──────────────────────────────────────────────
  const HEAD = `#version 300 es
precision highp float;
uniform vec2 u_res; uniform float u_seed, u_k, u_grain, u_quietK; uniform vec2 u_quiet;
uniform vec3 u_bg, u_c1, u_c2, u_c3, u_fg;
out vec4 outColor;
uint pcg(uint v) { uint s = v * 747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u; return (w >> 22u) ^ w; }
// integer hash of the cell containing p (stable at any scale, no float precision seams)
float hash(vec2 p) { ivec2 i = ivec2(floor(p)) + 65536; return float(pcg(uint(i.x) + pcg(uint(i.y) + uint(u_seed * 977.0)))) / 4294967295.0; }
vec2 grad(vec2 p) { float a = 6.2831853 * hash(p); return vec2(cos(a), sin(a)); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p), u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  float a = dot(grad(i), f), b = dot(grad(i + vec2(1, 0)), f - vec2(1, 0));
  float c = dot(grad(i + vec2(0, 1)), f - vec2(0, 1)), d = dot(grad(i + vec2(1, 1)), f - vec2(1, 1));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y) * 0.5 + 0.5;
}
float fbm(vec2 p) { float v = 0.0, a = 0.5; mat2 m = mat2(1.6, 1.2, -1.2, 1.6); for (int i = 0; i < 6; i++) { v += a * noise(p); p = m * p; a *= 0.5; } return v; }
vec3 pal3(float t) { t = clamp(t, 0.0, 1.0); return t < 0.5 ? mix(u_c1, u_c2, t * 2.0) : mix(u_c2, u_c3, (t - 0.5) * 2.0); }
float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
vec3 quiet(vec3 col, vec2 uv) {
  if (u_quietK <= 0.0) return col;
  float s = 1.0 - (dot(uv - 0.5, u_quiet) + 0.5);
  float m = s < 0.42 ? mix(0.92, 0.75, s / 0.42) : mix(0.75, 0.0, clamp((s - 0.42) / 0.28, 0.0, 1.0));
  return mix(col, u_bg, m * u_quietK);
}
vec4 finish(vec3 col, vec2 uv) {
  col = quiet(col, uv);
  col += (hash(gl_FragCoord.xy + 7.0) - 0.5) * (2.0 / 255.0 + u_grain);
  return vec4(col, 1.0);
}
`;
  // p: aspect-correct coords centred at 0 (short side = 1), uv: 0–1 with y up
  const MAIN = (body) => `void main() { vec2 uv = gl_FragCoord.xy / u_res; vec2 p = (gl_FragCoord.xy - 0.5 * u_res) / min(u_res.x, u_res.y);
${body}
}`;
  CI.shaders = {
    // soft gradient mesh: warped colour blobs over the background
    gradient: MAIN(`
  vec2 w = p + 0.32 * vec2(fbm(p * 1.4 + 3.1) - 0.5, fbm(p * 1.4 + 9.7) - 0.5);
  vec3 col = u_bg;
  for (int i = 0; i < 6; i++) {
    float fi = float(i);
    vec2 c = vec2(hash(vec2(fi, 1.0)) * 1.9 - 0.95, hash(vec2(fi, 2.0)) * 1.0 - 0.5) * vec2(u_res.x / min(u_res.x, u_res.y), 1.0);
    float r = 0.28 + 0.3 * hash(vec2(fi, 3.0));
    vec3 cc = i % 3 == 0 ? u_c1 : i % 3 == 1 ? u_c2 : u_c3;
    col = mix(col, cc, exp(-dot(w - c, w - c) / (r * r)) * 0.85 * u_k);
  }
  outColor = finish(col, uv);`),
    // aurora curtains (best on a dark theme)
    aurora: MAIN(`
  vec3 col = u_bg + u_c1 * 0.06 * u_k * smoothstep(0.8, -0.5, p.y);
  for (int i = 0; i < 3; i++) {
    float fi = float(i);
    float x = p.x * (0.9 + fi * 0.25) + fi * 4.1;
    float y = 0.18 * sin(x * 1.3 + u_seed) + 0.22 * (fbm(vec2(x * 0.7, u_seed + fi)) - 0.5) + (fi - 1.0) * 0.16 - 0.08;
    float d = p.y - y;
    float rays = 0.25 + 1.1 * pow(fbm(vec2(x * 14.0, 0.3 * fi + u_seed)), 2.0);
    float presence = smoothstep(0.3, 0.55, fbm(vec2(x * 0.55 + 7.0, fi * 2.3 + u_seed)));
    float curtain = smoothstep(-0.015, 0.015, d) * exp(-max(d, 0.0) * (1.7 + fi * 0.6)) * rays;
    float edge = exp(-abs(d) * 60.0) * 0.9;
    vec3 cc = i == 0 ? u_c1 : i == 1 ? u_c2 : u_c3;
    col += cc * (curtain * 1.25 + edge * 0.9) * presence * u_k;
  }
  vec2 g = gl_FragCoord.xy / (3.0 * ${'${DPR}'});
  float h = hash(floor(g));
  col += vec3(1.0) * step(0.9965, h) * smoothstep(0.45, 0.0, length(fract(g) - 0.5)) * 0.8 * smoothstep(-0.2, 0.5, p.y) * (1.0 - luma(u_bg));
  outColor = finish(col, uv);`),
    // folded silk with a soft sheen
    silk: MAIN(`
  vec2 q = p * 2.8;
  #define SN(V) (noise(V) * 0.7 + noise((V) * 2.1 + 3.7) * 0.3)
  #define SH(V) (0.55 * sin(((V).x * 0.8 + (V).y * 0.6) * 2.6 + 6.0 * SN((V) * 0.5)) + 0.35 * sin(((V).y - (V).x * 0.4) * 2.2 + 4.5 * SN((V) * 0.42 + 5.0)))
  float e = 0.003;
  float hc = SH(q);
  vec3 n = normalize(vec3(-(SH(q + vec2(e, 0.0)) - SH(q - vec2(e, 0.0))) / (2.0 * e) * 0.55, -(SH(q + vec2(0.0, e)) - SH(q - vec2(0.0, e))) / (2.0 * e) * 0.55, 1.0));
  vec3 l = normalize(vec3(-0.5, 0.6, 0.65));
  float diff = max(dot(n, l), 0.0);
  float spec = pow(max(dot(reflect(-l, n), vec3(0.0, 0.0, 1.0)), 0.0), 22.0);
  vec3 base = mix(u_c1, u_c2, smoothstep(0.3, 0.7, SN(q * 0.25 + 9.0)));
  vec3 col = base * (0.22 + 0.95 * diff) + mix(vec3(1.0), u_c3, 0.25) * spec * 0.55;
  col = mix(u_bg, col, u_k);
  outColor = finish(col, uv);`),
    // space clouds and stars (dark theme)
    nebula: MAIN(`
  float n = fbm(p * 1.4 + u_seed);
  float n2 = fbm(p * 2.8 + n * 2.4 + u_seed * 1.7);
  float n3 = fbm(p * 5.5 - n2 * 1.8);
  vec3 col = u_bg;
  col += pal3(n2 * 1.3 - 0.15) * pow(n2, 1.5) * 1.9 * u_k;
  col += u_c3 * pow(n3, 3.0) * 1.1 * u_k;
  col += mix(u_c2, vec3(1.0), 0.5) * exp(-dot(p - vec2(0.35, 0.05), p - vec2(0.35, 0.05)) * 6.0) * 0.35 * u_k;
  col *= 0.7 + 0.6 * smoothstep(0.25, 0.75, n);
  vec2 g = gl_FragCoord.xy / (2.5 * ${'${DPR}'});
  float h = hash(floor(g));
  col += vec3(0.9, 0.95, 1.0) * step(0.996, h) * smoothstep(0.5, 0.0, length(fract(g) - 0.5)) * (0.5 + h * 0.5);
  outColor = finish(col, uv);`),
    // glossy liquid metal lit from the top left
    liquid: MAIN(`
  vec2 q = p * 1.05;
  #define LN(V) (noise(V) * 0.65 + noise((V) * 2.0 + 1.3) * 0.25 + noise((V) * 4.1 + 2.9) * 0.1)
  #define HF(V) LN((V) + 1.7 * vec2(LN((V) * 0.8 + u_seed * 0.01), LN((V) * 0.8 + 4.2)))
  float e = 0.003;
  float hc = HF(q);
  vec3 n = normalize(vec3(-(HF(q + vec2(e, 0.0)) - HF(q - vec2(e, 0.0))) / (2.0 * e) * 0.5, -(HF(q + vec2(0.0, e)) - HF(q - vec2(0.0, e))) / (2.0 * e) * 0.5, 1.0));
  vec3 l = normalize(vec3(-0.45, 0.55, 0.75));
  float diff = max(dot(n, l), 0.0);
  float spec = pow(max(dot(reflect(-l, n), vec3(0.0, 0.0, 1.0)), 0.0), 60.0);
  vec3 env = pal3(0.5 + 0.9 * n.x + 0.5 * n.y);
  vec3 col = env * (0.45 + 0.7 * diff) + vec3(spec) * 0.95 + u_c3 * pow(1.0 - n.z, 1.5) * 1.2;
  col = mix(u_bg, col, u_k);
  outColor = finish(col, uv);`),
    // topographic contour lines
    topo: MAIN(`
  float f = fbm(p * 2.0 + u_seed) * 18.0;
  float w = fwidth(f);
  float d = 0.5 - abs(fract(f) - 0.5);
  float line = 1.0 - smoothstep(w * 1.0, w * 2.2, d);
  float d5 = (0.5 - abs(fract(f / 5.0) - 0.5)) * 5.0;
  float major = 1.0 - smoothstep(w * 2.0, w * 3.6, d5);
  vec3 lc = mix(u_c1, u_c2, smoothstep(5.0, 9.0, f));
  vec3 col = mix(u_bg, lc, max(line * 0.6, major * 0.95) * u_k);
  outColor = finish(col, uv);`),
  };

  const QUIET = { left: [-1, 0], right: [1, 0], top: [0, 1], bottom: [0, -1] };
  CI.shader = function (src, o = {}) {
    const w = o.w || CI.W, h = o.h || CI.H, r = dpr();
    const cv = CI.h('canvas', { width: Math.round(w * r), height: Math.round(h * r), class: 'fx-shader', style: { ...layer(null, o.z ?? 0), width: w + 'px', height: h + 'px' } });
    const gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false, premultipliedAlpha: false });
    if (!gl) { CI.warn('WebGL2 not available — shader skipped'); return null; }
    const body = (CI.shaders[src] || src).split('${DPR}').join(r.toFixed(2));
    const code = body.includes('#version') ? body : HEAD + body;
    const sh = (type, txt) => { const s = gl.createShader(type); gl.shaderSource(s, txt); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('shader: ' + gl.getShaderInfoLog(s)); return s; };
    const prog = gl.createProgram();
    try {
      gl.attachShader(prog, sh(gl.VERTEX_SHADER, '#version 300 es\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }'));
      gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, code));
      gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error('link: ' + gl.getProgramInfoLog(prog));
    } catch (e) { CI.warn(String(e).slice(0, 400)); return null; }
    gl.useProgram(prog);
    const U = (n) => gl.getUniformLocation(prog, n);
    gl.uniform2f(U('u_res'), cv.width, cv.height);
    gl.uniform1f(U('u_seed'), seedNum(o.seed));
    gl.uniform1f(U('u_k'), o.k ?? 1);
    gl.uniform1f(U('u_grain'), o.grain ?? 0.025);
    const q = o.quiet && o.quiet !== 'none' ? QUIET[o.quiet] : null;
    gl.uniform2f(U('u_quiet'), ...(q || [0, 0]));
    gl.uniform1f(U('u_quietK'), q ? (o.quietK ?? 1) : 0);
    const cols = o.colors || {};
    for (const [n, c] of [['u_bg', cols.bg || 'bg'], ['u_c1', cols.c1 || 'accent'], ['u_c2', cols.c2 || 'accent2'], ['u_c3', cols.c3 || 'accent3'], ['u_fg', cols.fg || 'fg']])
      gl.uniform3f(U(n), ...CI.rgb(c));
    for (const [n, v] of Object.entries(o.uniforms || {})) {
      const a = [].concat(v);
      gl['uniform' + a.length + 'f'](U(n), ...a);
    }
    gl.viewport(0, 0, cv.width, cv.height);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    (o.el || CI.stage()).append(cv);
    return cv;
  };

  // ── SVG filter textures and lighting ───────────────────────────────────────
  CI.texture = function (kind = 'paper', o = {}) {
    const { s, W, H } = CI;
    const sc = o.scale ?? 1, seed = Math.floor(seedNum(o.seed));
    const id = 'tx' + Math.floor(Math.random() * 1e9).toString(36);
    const light = (scale, el = 55) => [s('feDiffuseLighting', { in: 'n', 'lighting-color': '#ffffff', surfaceScale: scale, result: 'lit' },
      s('feDistantLight', { azimuth: 225, elevation: o.light ?? el }))];
    const turb = (bf, oct, type = 'fractalNoise', result = 'n') => s('feTurbulence', { type, baseFrequency: bf, numOctaves: oct, seed, stitchTiles: 'stitch', result });
    const K = {
      paper:    { blend: 'multiply', op: 0.55, f: [turb(`${0.9 / sc}`, 4), ...light(1.6)] },
      linen:    { blend: 'multiply', op: 0.5,  f: [turb(`${0.012 / sc} ${0.9 / sc}`, 2, 'fractalNoise', 'a'), turb(`${0.9 / sc} ${0.012 / sc}`, 2, 'fractalNoise', 'b'),
                                                    s('feComposite', { in: 'a', in2: 'b', operator: 'arithmetic', k1: 0, k2: 0.5, k3: 0.5, k4: 0, result: 'n' }), ...light(2.2)] },
      concrete: { blend: 'multiply', op: 0.6,  f: [turb(`${0.045 / sc}`, 5), ...light(3.2, 48)] },
      noise:    { blend: 'overlay',  op: 0.35, f: [turb(`${1.1 / sc}`, 2), s('feColorMatrix', { type: 'saturate', values: 0 })] },
      clouds:   { blend: 'screen',   op: 0.55, f: [turb(`${0.0045 / sc}`, 6), s('feColorMatrix', { values: '0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.6 0 0 0 -0.55' })] },
      marble:   { blend: 'multiply', op: 0.45, f: [turb(`${0.004 / sc} ${0.012 / sc}`, 5, 'turbulence'),
                                                    s('feColorMatrix', { values: '0 0 0 0 0.35  0 0 0 0 0.36  0 0 0 0 0.4  -2.2 0 0 0 1.1' })] },
    }[kind];
    if (!K) { CI.warn(`unknown texture '${kind}' — paper · linen · concrete · noise · clouds · marble`); return null; }
    const svg = CI.svgRoot(W, H, { class: 'fx-texture', style: `position:absolute;left:0;top:0;pointer-events:none;z-index:${o.z ?? 40};mix-blend-mode:${o.blend || K.blend};opacity:${o.opacity ?? K.op}` });
    svg.append(s('filter', { id, x: 0, y: 0, width: '100%', height: '100%', 'color-interpolation-filters': 'sRGB' }, ...K.f),
      s('rect', { width: W, height: H, filter: `url(#${id})` }));
    (o.el || CI.stage()).append(svg);
    return svg;
  };

  // ── Canvas 2D effects ──────────────────────────────────────────────────────
  CI.canvas2d = function (o = {}) {
    const w = o.w || CI.W, h = o.h || CI.H, r = dpr();
    const cv = CI.h('canvas', { width: Math.round(w * r), height: Math.round(h * r), class: 'fx-canvas', style: { ...layer(null, o.z ?? 1), width: w + 'px', height: h + 'px' } });
    const ctx = cv.getContext('2d');
    ctx.scale(r, r);
    (o.el || CI.stage()).append(cv);
    return { cv, ctx, w, h };
  };
  CI.spot = function (x, y, rad, color = 'accent', opacity = 0.6, ctx) {
    const c = ctx || CI.canvas2d({ z: 0 }).ctx;
    const [r, g, b] = CI.rgb(color).map((v) => Math.round(v * 255));
    const gr = c.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, `rgba(${r},${g},${b},${opacity})`); gr.addColorStop(0.45, `rgba(${r},${g},${b},${opacity * 0.4})`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`);
    c.fillStyle = gr; c.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    return c;
  };
  CI.bokeh = function (o = {}) {
    const { ctx, w, h } = CI.canvas2d({ z: o.z ?? 1 });
    const rnd = CI.rand(o.seed ?? 'bokeh'), u = CI.u;
    const cols = (o.colors || ['accent', 'accent2', 'accent3', '#ffffff']).map((c) => CI.rgb(c).map((v) => Math.round(v * 255)));
    const [s0, s1] = o.size || [2, 10];
    const area = o.area || 'all';
    for (let i = 0; i < (o.n ?? 28); i++) {
      let x = rnd() * w, y = rnd() * h;
      if (area === 'right') x = w * (0.45 + rnd() * 0.6); else if (area === 'left') x = w * (rnd() * 0.55 - 0.05);
      else if (area === 'top') y = h * (rnd() * 0.5); else if (area === 'bottom') y = h * (0.5 + rnd() * 0.5);
      const rad = u * (s0 + (s1 - s0) * Math.pow(rnd(), 1.6)), [r, g, b] = cols[i % cols.length];
      const a = (o.opacity ?? 0.5) * (0.35 + rnd() * 0.65);
      ctx.filter = `blur(${(rnd() < 0.5 ? rad * 0.25 : rad * 0.04).toFixed(1)}px)`;
      const gr = ctx.createRadialGradient(x, y, rad * 0.2, x, y, rad);
      gr.addColorStop(0, `rgba(${r},${g},${b},${a * 0.55})`); gr.addColorStop(0.86, `rgba(${r},${g},${b},${a * 0.75})`); gr.addColorStop(1, `rgba(${r},${g},${b},${a})`);
      ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill();
    }
    ctx.filter = 'none';
    return ctx;
  };
  CI.stars = function (o = {}) {
    const { ctx, w, h } = CI.canvas2d({ z: o.z ?? 0 });
    const rnd = CI.rand(o.seed ?? 'stars');
    for (let i = 0; i < (o.n ?? 420); i++) {
      const x = rnd() * w, y = rnd() * h * (o.height ?? 1), m = Math.pow(rnd(), 6), rad = 0.4 + m * 2.2;
      ctx.fillStyle = `rgba(255,255,255,${0.25 + m * 0.75})`; ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill();
      if (m > 0.55) { ctx.strokeStyle = `rgba(255,255,255,${m * 0.35})`; ctx.lineWidth = 0.8; ctx.beginPath(); ctx.moveTo(x - rad * 6, y); ctx.lineTo(x + rad * 6, y); ctx.moveTo(x, y - rad * 6); ctx.lineTo(x, y + rad * 6); ctx.stroke(); }
    }
    return ctx;
  };
  CI.rays = function (o = {}) {
    const { ctx, w, h } = CI.canvas2d({ z: o.z ?? 1 });
    const rnd = CI.rand(o.seed ?? 'rays');
    const x = o.x ?? w * 0.85, y = o.y ?? -h * 0.1, M = Math.hypot(w, h) * 1.2;
    const [r, g, b] = CI.rgb(o.color || '#ffffff').map((v) => Math.round(v * 255));
    const dir = Math.atan2(h * 0.6 - y, w * 0.4 - x), spread = o.spread ?? 0.9;
    ctx.filter = `blur(${CI.u * 1.2}px)`;
    ctx.globalCompositeOperation = o.blend || 'screen';
    for (let i = 0; i < (o.n ?? 9); i++) {
      const a = dir + (rnd() - 0.5) * spread, wd = 0.012 + rnd() * 0.04, op = (o.opacity ?? 0.22) * (0.4 + rnd() * 0.6);
      const gr = ctx.createRadialGradient(x, y, 0, x, y, M);
      gr.addColorStop(0, `rgba(${r},${g},${b},${op})`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`);
      ctx.fillStyle = gr; ctx.beginPath(); ctx.moveTo(x, y);
      ctx.lineTo(x + Math.cos(a - wd) * M, y + Math.sin(a - wd) * M); ctx.lineTo(x + Math.cos(a + wd) * M, y + Math.sin(a + wd) * M); ctx.closePath(); ctx.fill();
    }
    ctx.filter = 'none'; ctx.globalCompositeOperation = 'source-over';
    return ctx;
  };

  // ── CSS-3D device mockups ──────────────────────────────────────────────────
  const css = document.createElement('style');
  css.textContent = `
  .mk { position: absolute; transform-style: preserve-3d; }
  .mk-body { position: relative; transform-origin: 50% 50%; }
  .mk-screen { position: relative; overflow: hidden; background: #0b0f17; }
  .mk-screen > img, .mk-screen > .mk-fill { display: block; width: 100%; height: 100%; object-fit: cover; }
  .mk-glare { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(115deg, rgba(255,255,255,.28) 0%, rgba(255,255,255,.06) 32%, rgba(255,255,255,0) 46%); }
  .mk-browser .mk-body { border-radius: var(--mk-r); background: #fff; box-shadow: 0 1px 2px rgba(0,0,0,.12), 0 calc(var(--u)*3) calc(var(--u)*7) rgba(15,23,42,.28); overflow: hidden; border: 1px solid rgba(15,23,42,.08); }
  body.dark .mk-browser .mk-body { background: #1c2230; border-color: rgba(255,255,255,.08); }
  .mk-bar { height: calc(var(--mk-w) * .045); display: flex; align-items: center; gap: calc(var(--mk-w) * .008); padding: 0 calc(var(--mk-w) * .018); background: rgba(127,127,127,.08); border-bottom: 1px solid rgba(127,127,127,.15); }
  .mk-dot { width: calc(var(--mk-w) * .011); height: calc(var(--mk-w) * .011); border-radius: 50%; }
  .mk-url { flex: 1; margin: 0 calc(var(--mk-w) * .05); height: 52%; border-radius: 999px; background: rgba(127,127,127,.14); font: 500 calc(var(--mk-w) * .014)/1 var(--sans); color: var(--dim); display: flex; align-items: center; justify-content: center; letter-spacing: .01em; }
  .mk-phone .mk-body { border-radius: calc(var(--mk-w) * .16); padding: calc(var(--mk-w) * .035); background: linear-gradient(145deg, #3a3f4a, #12151b 55%, #2a2e36); box-shadow: inset 0 0 0 2px rgba(255,255,255,.08), 0 calc(var(--u)*3) calc(var(--u)*8) rgba(10,14,25,.42); }
  .mk-phone .mk-screen { border-radius: calc(var(--mk-w) * .125); }
  .mk-island { position: absolute; top: calc(var(--mk-w) * .07); left: 50%; width: 30%; height: calc(var(--mk-w) * .085); transform: translateX(-50%); background: #05070a; border-radius: 999px; z-index: 2; }
  .mk-laptop .mk-lid { border-radius: calc(var(--mk-w) * .025) calc(var(--mk-w) * .025) 0 0; padding: calc(var(--mk-w) * .022); padding-bottom: calc(var(--mk-w) * .03); background: linear-gradient(180deg, #2c313b, #15181e); box-shadow: inset 0 0 0 1px rgba(255,255,255,.07); }
  .mk-laptop .mk-base { position: relative; height: calc(var(--mk-w) * .032); margin: 0 -7%; border-radius: 0 0 calc(var(--mk-w) * .03) calc(var(--mk-w) * .03); background: linear-gradient(180deg, #d9dde4, #a9afba 70%, #7e8592); box-shadow: 0 calc(var(--u)*2.4) calc(var(--u)*5) rgba(10,14,25,.35); }
  .mk-laptop .mk-base::before { content: ''; position: absolute; left: 50%; top: 0; width: 16%; height: 38%; transform: translateX(-50%); background: rgba(0,0,0,.18); border-radius: 0 0 8px 8px; }
  .mk-card .mk-body { border-radius: var(--mk-r); overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.12), 0 calc(var(--u)*3) calc(var(--u)*8) rgba(15,23,42,.3); }
  `;
  document.head.append(css);
  CI.mockup = function (kind = 'browser', content, o = {}) {
    const { h } = CI;
    const w = o.w || CI.W * 0.5;
    const ratio = o.ratio || { browser: 16 / 10, phone: 9 / 19.5, laptop: 16 / 10, card: 4 / 3 }[kind] || 16 / 10;
    const fill = typeof content === 'string' ? h('img', { src: content }) : content instanceof Node ? content : h('div', { class: 'mk-fill', style: { background: 'linear-gradient(135deg, var(--accent), var(--accent2))' } });
    const screen = h('div', { class: 'mk-screen' }, fill, h('div', { class: 'mk-glare' }));
    let body;
    if (kind === 'browser') {
      const bar = h('div', { class: 'mk-bar' }, ['#ff5f57', '#febc2e', '#28c840'].map((c) => h('span', { class: 'mk-dot', style: { background: c } })), h('div', { class: 'mk-url', text: o.title || '' }));
      screen.style.aspectRatio = String(ratio);
      body = h('div', { class: 'mk-body' }, bar, screen);
    } else if (kind === 'phone') {
      screen.style.aspectRatio = String(ratio);
      body = h('div', { class: 'mk-body' }, h('div', { class: 'mk-island' }), screen);
    } else if (kind === 'laptop') {
      screen.style.aspectRatio = String(ratio);
      body = h('div', { class: 'mk-body' }, h('div', { class: 'mk-lid' }, screen), h('div', { class: 'mk-base' }));
    } else {
      screen.style.aspectRatio = String(ratio);
      body = h('div', { class: 'mk-body' }, screen);
    }
    const [ry, rx] = o.tilt || [0, 0];
    body.style.transform = `perspective(${o.perspective || CI.W * 1.4}px) rotateY(${ry}deg) rotateX(${rx}deg) rotateZ(${o.rz || 0}deg)`;
    const el = h('div', { class: `mk mk-${kind}`, style: { left: (o.x ?? 0) + 'px', top: (o.y ?? 0) + 'px', width: w + 'px', zIndex: o.z ?? 5,
      '--mk-w': w + 'px', '--mk-r': (o.radius ?? CI.u * 1.2) + 'px' } }, body);
    (o.el || CI.stage()).append(el);
    if (fill.tagName === 'IMG') fill.decode().catch(() => CI.warn('mockup image failed to load: ' + fill.src));
    return el;
  };

  // ── hand-drawn (sketchy) SVG lines ─────────────────────────────────────────
  CI.sketch = function (svg, opt = {}) {
    const { s, u } = CI;
    const rnd = CI.rand(opt.seed ?? 'sketch');
    const J = (amt) => (rnd() - 0.5) * 2 * amt;
    const base = { rough: 1, stroke: 'var(--fg)', width: u * 0.32, ...opt };
    const st = (o) => `fill:none;stroke:${o.stroke};stroke-width:${o.width};stroke-linecap:round;stroke-linejoin:round;opacity:${o.opacity ?? 1}`;
    const seg = (x1, y1, x2, y2, o) => {
      const len = Math.hypot(x2 - x1, y2 - y1), r = o.rough * Math.min(u * 0.9, len * 0.04 + u * 0.15);
      const bow = J(len * 0.02 * o.rough);
      const nx = -(y2 - y1) / (len || 1), ny = (x2 - x1) / (len || 1);
      const mx = (x1 + x2) / 2 + nx * bow + J(r * 0.5), my = (y1 + y2) / 2 + ny * bow + J(r * 0.5);
      return `M${x1 + J(r)} ${y1 + J(r)} Q${mx} ${my} ${x2 + J(r)} ${y2 + J(r)}`;
    };
    const put = (d, o, g) => { const p = s('path', { d }); p.setAttribute('style', st(o)); (g || svg).append(p); return p; };
    const hachure = (clip, bbox, o) => {
      const id = 'sk' + Math.floor(rnd() * 1e9).toString(36);
      const cp = s('clipPath', { id }, clip);
      svg.append(cp);
      const g = s('g', { 'clip-path': `url(#${id})` });
      const gap = o.gap ?? u * 1.4, ang = (o.angle ?? -41) * Math.PI / 180;
      const [x, y, w, h] = bbox, cx = x + w / 2, cy = y + h / 2, R = Math.hypot(w, h) / 2 + gap;
      const fo = { ...o, stroke: o.fill, width: o.fillWidth ?? o.width * 0.7, rough: o.rough * 0.6 };
      for (let t = -R; t <= R; t += gap) {
        const px = cx + Math.cos(ang + Math.PI / 2) * t, py = cy + Math.sin(ang + Math.PI / 2) * t;
        put(seg(px - Math.cos(ang) * R, py - Math.sin(ang) * R, px + Math.cos(ang) * R, py + Math.sin(ang) * R, fo), fo, g);
      }
      svg.append(g);
    };
    const api = {
      line(x1, y1, x2, y2, o = {}) { o = { ...base, ...o }; const g = s('g'); for (let i = 0; i < (o.passes ?? 2); i++) put(seg(x1, y1, x2, y2, o), o, g); svg.append(g); return g; },
      path(pts, o = {}) { o = { ...base, ...o }; const g = s('g'); for (let i = 0; i + 1 < pts.length; i++) for (let k = 0; k < (o.passes ?? 2); k++) put(seg(...pts[i], ...pts[i + 1], o), o, g); svg.append(g); return g; },
      rect(x, y, w, h, o = {}) {
        o = { ...base, ...o };
        if (o.fill) o.solid ? svg.append(s('rect', { x, y, width: w, height: h, style: `fill:${o.fill};opacity:${o.fillOpacity ?? 1}` })) : hachure(s('rect', { x, y, width: w, height: h }), [x, y, w, h], o);
        return api.path([[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]], o);
      },
      ellipse(cx, cy, rx, ry, o = {}) {
        o = { ...base, ...o };
        if (o.fill) o.solid ? svg.append(s('ellipse', { cx, cy, rx, ry, style: `fill:${o.fill};opacity:${o.fillOpacity ?? 1}` })) : hachure(s('ellipse', { cx, cy, rx, ry }), [cx - rx, cy - ry, rx * 2, ry * 2], o);
        const g = s('g');
        for (let k = 0; k < (o.passes ?? 2); k++) {
          const a0 = J(0.4) - 0.2, n = 28, over = 0.12 + rnd() * 0.18;
          let d = '';
          for (let i = 0; i <= n; i++) {
            const a = a0 + (Math.PI * 2 + over) * (i / n), rr = 1 + J(0.025 * o.rough);
            const px = cx + Math.cos(a) * rx * rr, py = cy + Math.sin(a) * ry * rr;
            d += (i ? ' L' : 'M') + px.toFixed(1) + ' ' + py.toFixed(1);
          }
          put(d, o, g);
        }
        svg.append(g); return g;
      },
      arrow(x1, y1, x2, y2, o = {}) {
        o = { ...base, ...o };
        const g = api.line(x1, y1, x2, y2, o), a = Math.atan2(y2 - y1, x2 - x1), hl = o.head ?? u * 2.4;
        for (const sgn of [-1, 1]) api.line(x2, y2, x2 - Math.cos(a + sgn * 0.45) * hl, y2 - Math.sin(a + sgn * 0.45) * hl, { ...o, passes: 1 });
        return g;
      },
      underline(el, o = {}) {
        o = { ...base, stroke: 'var(--accent)', width: u * 0.6, ...o };
        const r = el.getBoundingClientRect(), sr = svg.getBoundingClientRect();
        const y = r.bottom - sr.top + (o.offset ?? u * 0.4);
        return api.path([[r.left - sr.left, y], [r.right - sr.left, y + J(u * 0.4)]], o);
      },
    };
    return api;
  };

  // ── real 3D with three.js (local copy in scripts/node_modules) ─────────────
  CI.three = async function (build, o = {}) {
    let THREE, RoomEnvironment, RoundedBoxGeometry;
    try {
      THREE = await import('three');
      ({ RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'));
      ({ RoundedBoxGeometry } = await import('three/addons/geometries/RoundedBoxGeometry.js'));
    } catch (e) { CI.warn('three.js not found — run: codeimg.py setup  (' + e + ')'); return null; }
    const w = o.w || CI.W, h = o.h || CI.H;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(dpr());
    renderer.setSize(w, h);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.NeutralToneMapping;
    renderer.toneMappingExposure = o.exposure ?? 1;
    renderer.shadowMap.enabled = o.shadow !== false;
    renderer.shadowMap.type = THREE.VSMShadowMap;
    const scene = new THREE.Scene();
    const pm = new THREE.PMREMGenerator(renderer);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = o.env ?? 0.9;
    const aspect = w / h, view = o.view ?? 6;
    let camera;
    const target = new THREE.Vector3(...(o.target || [0, view * 0.12, 0]));
    if (o.camera === 'iso') {
      camera = new THREE.OrthographicCamera(-view * aspect / 2, view * aspect / 2, view / 2, -view / 2, 0.1, 200);
      const d = 30; camera.position.set(target.x + d, target.y + d * 0.816, target.z + d);
    } else {
      camera = new THREE.PerspectiveCamera(o.fov ?? 30, aspect, 0.1, 200);
      const dist = view / 2 / Math.tan((o.fov ?? 30) * Math.PI / 360);
      camera.position.set(...(o.pos || [dist * 0.62, dist * 0.5, dist * 0.62]));
    }
    camera.lookAt(target);
    const key = new THREE.DirectionalLight(0xffffff, o.key ?? 2.2);
    key.position.set(...(o.keyPos || [-4, 9, 6]));
    key.castShadow = o.shadow !== false;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.radius = 14; key.shadow.blurSamples = 20; key.shadow.bias = -0.0004;
    const sc = key.shadow.camera; sc.left = sc.bottom = -view * 1.5; sc.right = sc.top = view * 1.5; sc.near = 0.5; sc.far = 60;
    scene.add(key, new THREE.HemisphereLight(0xffffff, 0x8899aa, o.fill ?? 0.6));
    if (o.ground !== false) {
      const g = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShadowMaterial({ opacity: o.shadowOpacity ?? 0.2 }));
      g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
    }
    const col = (c) => new THREE.Color(CI.hex(c ?? 'accent'));   // hex is sRGB; three converts to its linear working space
    const mat = (c, m = {}) => {
      if (c && c.isMaterial) return c;
      const p = { color: col(c), roughness: m.rough ?? 0.42, metalness: m.metal ?? 0, clearcoat: m.clearcoat ?? 0.35, clearcoatRoughness: 0.35 };
      if (m.glass) Object.assign(p, { transmission: 1, thickness: m.thickness ?? 0.6, roughness: m.rough ?? 0.06, ior: 1.45, clearcoat: 1 });
      if (m.emissive) Object.assign(p, { emissive: col(m.emissive === true ? c : m.emissive), emissiveIntensity: m.glow ?? 1.4 });
      return new THREE.MeshPhysicalMaterial(p);
    };
    const root = new THREE.Group(); scene.add(root);
    const add = (geo, m = {}) => {
      const mesh = geo.isObject3D ? geo : new THREE.Mesh(geo, mat(m.color, m));
      if (!geo.isObject3D && m.sit !== false) { geo.computeBoundingBox(); mesh.userData.lift = -geo.boundingBox.min.y; }
      const [x, y, z] = m.at || [0, 0, 0];
      mesh.position.set(x, y + (mesh.userData.lift || 0), z);
      if (m.rot) mesh.rotation.set(...m.rot.map((d) => d * Math.PI / 180));
      if (m.scale) mesh.scale.setScalar(m.scale);
      mesh.traverse((n) => { if (n.isMesh) { n.castShadow = m.shadow !== false; n.receiveShadow = true; } });
      (m.parent || root).add(mesh);
      return mesh;
    };
    const t = {
      THREE, scene, camera, renderer, root, mat, add,
      box: (w = 1, h = 1, d = 1, m = {}) => add(new RoundedBoxGeometry(w, h, d, 5, m.radius ?? Math.min(w, h, d) * 0.12), m),
      sphere: (r = 0.5, m = {}) => add(new THREE.SphereGeometry(r, 64, 48), m),
      cyl: (rt = 0.5, rb = 0.5, hh = 1, m = {}) => add(new THREE.CylinderGeometry(rt, rb, hh, 72), m),
      cone: (r = 0.5, hh = 1, m = {}) => add(new THREE.ConeGeometry(r, hh, 72), m),
      torus: (R = 0.6, tube = 0.18, m = {}) => add(new THREE.TorusGeometry(R, tube, 48, 128), { sit: false, ...m }),
      capsule: (r = 0.3, len = 0.8, m = {}) => add(new THREE.CapsuleGeometry(r, len, 12, 32), m),
      extrude: (pts, depth = 0.3, m = {}) => {
        const sh = pts.isShape ? pts : new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
        const bev = m.bevel ?? depth * 0.25;
        const geo = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: bev > 0, bevelThickness: bev, bevelSize: bev * 0.8, bevelSegments: 6, curveSegments: 48 });
        geo.center();
        return add(geo, { sit: true, ...m });
      },
      group: (m = {}) => add(new THREE.Group(), { sit: false, ...m }),
      toScreen: (x, y, z) => { const v = new THREE.Vector3(x, y, z).project(camera); return [(v.x + 1) / 2 * w, (1 - v.y) / 2 * h]; },
    };
    await build(t);
    renderer.render(scene, camera);
    const cv = renderer.domElement;
    Object.assign(cv.style, { ...layer(null, o.z ?? 2), width: w + 'px', height: h + 'px', left: (o.x ?? 0) + 'px', top: (o.y ?? 0) + 'px' });
    cv.classList.add('fx-three');
    (o.el || CI.stage()).append(cv);
    return t;
  };
})();
