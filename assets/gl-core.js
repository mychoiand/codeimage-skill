/* codeimage gl-core — GPU shader backgrounds and three.js 3D, shared by codeimage (still images) and the
 * studio skill's video engine (animated). No dependencies; defines window.CIGL.
 *
 *   CIGL.shaders                      presets: gradient · aurora · silk · nebula · liquid · topo (GLSL fragment bodies)
 *   CIGL.shader(canvas, src, o)       compile once → { draw(time, uniforms?) }. src = preset name or own GLSL body.
 *        o: seed · k (strength) · grain · quiet ('left'|'right'|'top'|'bottom'|'none') · quietK · speed (time scale, 1)
 *           colors {bg, c1, c2, c3, fg} (CSS colours or theme names 'bg' 'accent' 'accent2' 'accent3' 'fg' 'ink') · uniforms
 *        Time enters as u_time; every preset is identical to its still at time 0, so stills and videos match.
 *   CIGL.rgb(colour) / CIGL.hex(colour) any CSS colour or theme name → [r,g,b] 0–1 / '#rrggbb'
 *   CIGL.three(build, o)              real 3D (three.js via the import map "three"): soft shadows, studio reflections,
 *        returns a kit { THREE, scene, camera, renderer, canvas, root, mat, add, box, sphere, cyl, cone, torus, capsule,
 *        extrude, group, toScreen, render() }. o: w h pixelRatio camera('iso'|perspective) view fov pos target key keyPos
 *        fill env exposure shadow ground shadowOpacity. The caller places kit.canvas and calls kit.render() (per frame in video).
 * Own GLSL gets u_res u_time u_seed u_k u_bg u_c1 u_c2 u_c3 u_fg, T (= u_time * u_speed), noise fbm hash pal3 luma finish.
 */
(function () {
  'use strict';
  const G = (window.CIGL = window.CIGL || {});
  const dpr = () => window.devicePixelRatio || 1;
  const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const host = () => document.getElementById('stage') || document.body || document.documentElement;
  const NAMES = { bg: 'bg', fg: 'fg', ink: 'ink', accent: 'accent', accent2: 'accent2', accent3: 'accent3', dim: 'dim', card: 'card', line: 'line' };
  G.rgb = function (c, fallback) {
    if (typeof c === 'string' && NAMES[c]) c = `var(--${c})`;
    if (typeof c === 'string' && c.startsWith('var(')) {
      c = getComputedStyle(host()).getPropertyValue(c.slice(4, -1).trim()).trim();
      if (!c) return fallback ? G.rgb(fallback) : [0.5, 0.5, 0.5];
    }
    probe.clearRect(0, 0, 1, 1);
    probe.fillStyle = '#000'; probe.fillStyle = c; probe.fillRect(0, 0, 1, 1);
    const d = probe.getImageData(0, 0, 1, 1).data;
    return [d[0] / 255, d[1] / 255, d[2] / 255];
  };
  G.hex = (c, fb) => '#' + G.rgb(c, fb).map((v) => Math.round(v * 255).toString(16).padStart(2, '0')).join('');
  // same first value as CI.rand(seed)() in base.js, so a seed gives the same picture in codeimage and studio
  const seedNum = (seed) => {
    let s = 2166136261;
    for (const ch of String(seed ?? 1)) { s ^= ch.charCodeAt(0); s = Math.imul(s, 16777619); }
    s = s >>> 0 || 1; s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0;
    return (s / 4294967296) * 97 + 3;
  };

  // ── shaders ────────────────────────────────────────────────────────────────
  G.HEAD = `#version 300 es
precision highp float;
uniform vec2 u_res; uniform float u_seed, u_k, u_grain, u_quietK, u_time, u_speed; uniform vec2 u_quiet;
#define T (u_time * u_speed)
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
  const MAIN = G.MAIN = (body) => `void main() { vec2 uv = gl_FragCoord.xy / u_res; vec2 p = (gl_FragCoord.xy - 0.5 * u_res) / min(u_res.x, u_res.y);
${body}
}`;
  G.shaders = {
    // soft gradient mesh: warped colour blobs over the background
    gradient: MAIN(`
  vec2 w = p + 0.32 * vec2(fbm(p * 1.4 + 3.1 + T * 0.04) - 0.5, fbm(p * 1.4 + 9.7 - T * 0.04) - 0.5);
  vec3 col = u_bg;
  for (int i = 0; i < 6; i++) {
    float fi = float(i);
    vec2 c = vec2(hash(vec2(fi, 1.0)) * 1.9 - 0.95, hash(vec2(fi, 2.0)) * 1.0 - 0.5) * vec2(u_res.x / min(u_res.x, u_res.y), 1.0)
           + 0.14 * vec2(sin(T * 0.31 + fi * 1.7) - sin(fi * 1.7), cos(T * 0.27 + fi * 2.3) - cos(fi * 2.3));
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
    float y = 0.18 * sin(x * 1.3 + u_seed + T * 0.35) + 0.22 * (fbm(vec2(x * 0.7 + T * 0.06, u_seed + fi)) - 0.5) + (fi - 1.0) * 0.16 - 0.08;
    float d = p.y - y;
    float rays = 0.25 + 1.1 * pow(fbm(vec2(x * 14.0 + T * 0.45, 0.3 * fi + u_seed + T * 0.2)), 2.0);
    float presence = smoothstep(0.3, 0.55, fbm(vec2(x * 0.55 + 7.0 + T * 0.05, fi * 2.3 + u_seed)));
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
  #define SH(V) (0.55 * sin(((V).x * 0.8 + (V).y * 0.6) * 2.6 + 6.0 * SN((V) * 0.5 + T * 0.05) + T * 0.5) + 0.35 * sin(((V).y - (V).x * 0.4) * 2.2 + 4.5 * SN((V) * 0.42 + 5.0) - T * 0.35))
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
  float n = fbm(p * 1.4 + u_seed + vec2(T * 0.02, T * 0.01));
  float n2 = fbm(p * 2.8 + n * 2.4 + u_seed * 1.7 + vec2(-T * 0.03, T * 0.02));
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
  #define HF(V) LN((V) + 1.7 * vec2(LN((V) * 0.8 + u_seed * 0.01 + T * 0.06), LN((V) * 0.8 + 4.2 - T * 0.05)))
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
  float f = fbm(p * 2.0 + u_seed + vec2(T * 0.015, 0.0)) * 18.0 + T * 0.35;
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
  G.shader = function (canvas, src, o = {}) {
    const gl = canvas.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false, premultipliedAlpha: false });
    if (!gl) throw new Error('WebGL2 not available');
    const r = o.pixelRatio || canvas.width / Math.max(1, canvas.clientWidth || canvas.width);
    const body = (G.shaders[src] || src).split('${DPR}').join((o.pixelRatio || dpr()).toFixed(2));
    const code = body.includes('#version') ? body : G.HEAD + body;
    const sh = (type, txt) => { const x = gl.createShader(type); gl.shaderSource(x, txt); gl.compileShader(x);
      if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error('shader: ' + gl.getShaderInfoLog(x)); return x; };
    const prog = gl.createProgram();
    gl.attachShader(prog, sh(gl.VERTEX_SHADER, '#version 300 es\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }'));
    gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, code));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error('link: ' + gl.getProgramInfoLog(prog));
    gl.useProgram(prog);
    const U = (n) => gl.getUniformLocation(prog, n);
    const cols = o.colors || {};
    const fixed = () => {
      gl.uniform2f(U('u_res'), canvas.width, canvas.height);
      gl.uniform1f(U('u_seed'), seedNum(o.seed));
      gl.uniform1f(U('u_k'), o.k ?? 1);
      gl.uniform1f(U('u_grain'), o.grain ?? 0.025);
      gl.uniform1f(U('u_speed'), o.speed ?? 1);
      const q = o.quiet && o.quiet !== 'none' ? QUIET[o.quiet] : null;
      gl.uniform2f(U('u_quiet'), ...(q || [0, 0]));
      gl.uniform1f(U('u_quietK'), q ? (o.quietK ?? 1) : 0);
      for (const [n, c, fb] of [['u_bg', cols.bg || 'bg'], ['u_c1', cols.c1 || 'accent'], ['u_c2', cols.c2 || 'accent2', cols.c1 || 'accent'],
                                ['u_c3', cols.c3 || 'accent3', cols.c1 || 'accent'], ['u_fg', cols.fg || 'fg', 'ink']])
        gl.uniform3f(U(n), ...G.rgb(c, fb));
    };
    fixed();
    const set = (u) => { for (const [n, v] of Object.entries(u || {})) { const a = [].concat(v); gl['uniform' + a.length + 'f'](U(n), ...a); } };
    set(o.uniforms);
    return {
      gl, canvas, ratio: r,
      draw(time = 0, uniforms) {
        gl.useProgram(prog);
        gl.uniform1f(U('u_time'), time);
        if (uniforms) set(uniforms);
        gl.viewport(0, 0, canvas.width, canvas.height);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
      },
      recolor() { gl.useProgram(prog); fixed(); },
    };
  };

  // ── real 3D (three.js through the import map "three") ─────────────────────
  G.three = async function (build, o = {}) {
    let THREE, RoomEnvironment, RoundedBoxGeometry;
    try {
      THREE = await import('three');
      ({ RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'));
      ({ RoundedBoxGeometry } = await import('three/addons/geometries/RoundedBoxGeometry.js'));
    } catch (e) { throw new Error('three.js not found (' + e + ')'); }
    const w = o.w || 1920, h = o.h || 1080;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(o.pixelRatio || dpr());
    renderer.setSize(w, h, false);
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
    const col = (c) => new THREE.Color(G.hex(c ?? 'accent'));   // hex is sRGB; three converts to its linear working space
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
    const kit = {
      THREE, scene, camera, renderer, root, mat, add, canvas: renderer.domElement, w, h,
      box: (bw = 1, bh = 1, bd = 1, m = {}) => add(new RoundedBoxGeometry(bw, bh, bd, 5, m.radius ?? Math.min(bw, bh, bd) * 0.12), m),
      sphere: (r = 0.5, m = {}) => add(new THREE.SphereGeometry(r, 64, 48), m),
      cyl: (rt = 0.5, rb = 0.5, hh = 1, m = {}) => add(new THREE.CylinderGeometry(rt, rb, hh, 72), m),
      cone: (r = 0.5, hh = 1, m = {}) => add(new THREE.ConeGeometry(r, hh, 72), m),
      torus: (R = 0.6, tube = 0.18, m = {}) => add(new THREE.TorusGeometry(R, tube, 48, 128), { sit: false, ...m }),
      capsule: (r = 0.3, len = 0.8, m = {}) => add(new THREE.CapsuleGeometry(r, len, 12, 32), m),
      extrude: (pts, depth = 0.3, m = {}) => {
        const shp = pts.isShape ? pts : new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
        const bev = m.bevel ?? depth * 0.25;
        const geo = new THREE.ExtrudeGeometry(shp, { depth, bevelEnabled: bev > 0, bevelThickness: bev, bevelSize: bev * 0.8, bevelSegments: 6, curveSegments: 48 });
        geo.center();
        return add(geo, { sit: true, ...m });
      },
      group: (m = {}) => add(new THREE.Group(), { sit: false, ...m }),
      toScreen: (x, y, z) => { const v = new THREE.Vector3(x, y, z).project(camera); return [(v.x + 1) / 2 * w, (1 - v.y) / 2 * h]; },
      render: () => renderer.render(scene, camera),
    };
    await build(kit);
    kit.render();
    return kit;
  };
})();
