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
  CI.rgb = (c, fb) => window.CIGL.rgb(c, fb);
  CI.hex = (c, fb) => window.CIGL.hex(c, fb);
  const seedNum = (s) => CI.rand(s ?? 1)() * 97 + 3;
  const layer = (el, z) => ({ position: 'absolute', left: 0, top: 0, zIndex: z, pointerEvents: 'none' });

  // ── WebGL2 shader backgrounds (core in gl-core.js, shared with the studio video engine) ──
  CI.shaders = window.CIGL.shaders;
  CI.shader = function (src, o = {}) {
    const w = o.w || CI.W, h = o.h || CI.H, r = dpr();
    const cv = CI.h('canvas', { width: Math.round(w * r), height: Math.round(h * r), class: 'fx-shader', style: { ...layer(null, o.z ?? 0), width: w + 'px', height: h + 'px' } });
    try {
      const sh = window.CIGL.shader(cv, src, { ...o, pixelRatio: r });
      sh.draw(o.time ?? 0);
    } catch (e) { CI.warn(String(e).slice(0, 400)); return null; }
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

  // ── real 3D with three.js (core in gl-core.js; local three.js in scripts/node_modules) ─────────────
  CI.three = async function (build, o = {}) {
    let kit;
    try {
      kit = await window.CIGL.three(build, { ...o, w: o.w || CI.W, h: o.h || CI.H, pixelRatio: dpr() });
    } catch (e) { CI.warn(String(e).includes('three.js not found') ? 'three.js not found — run: codeimg.py setup  (' + e + ')' : 'three.js scene error: ' + e); return null; }
    const cv = kit.canvas;
    Object.assign(cv.style, { ...layer(null, o.z ?? 2), width: kit.w + 'px', height: kit.h + 'px', left: (o.x ?? 0) + 'px', top: (o.y ?? 0) + 'px' });
    cv.classList.add('fx-three');
    (o.el || CI.stage()).append(cv);
    return kit;
  };
})();
