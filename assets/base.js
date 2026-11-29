/* codeimage shared helpers. Scene code goes inside CI.run(() => { ... }) (runs after fonts load → captured when it returns).
 *   CI.data / CI.theme / CI.W / CI.H / CI.u (1% of the short side, px) / CI.shape('wide'|'tall'|'square')
 *   CI.h(tag, attrs, ...children)      HTML element. attrs: class, style (object), text, anything else as attributes
 *   CI.s(tag, attrs, ...children)      SVG element
 *   CI.rand(seed)                       same seed → same random sequence (0–1)
 *   CI.fit(el, {max, min})              shrink font size until text fits its box (px); warns if it cannot
 *   CI.mark(text, part)                 pieces of text with part wrapped in <em class="hl">
 *   CI.mix(c1, c2, t) / CI.alpha(c, a)  colour mix · alpha
 *   CI.warn(msg)                        add a warning to the render report
 */
(function () {
  const CI = (window.CI = {});
  CI.data = window.__CI_DATA || {};
  CI.theme = window.__CI_THEME || {};
  CI.W = window.__CI_W || 1920;
  CI.H = window.__CI_H || 1080;
  CI.u = Math.min(CI.W, CI.H) / 100;
  CI.shape = CI.W / CI.H > 1.15 ? 'wide' : CI.H / CI.W > 1.15 ? 'tall' : 'square';
  CI.warn = (m) => (window.__CI_WARN = window.__CI_WARN || []).push(String(m));

  const root = document.documentElement.style;
  root.setProperty('--W', CI.W + 'px');
  root.setProperty('--H', CI.H + 'px');
  root.setProperty('--u', CI.u + 'px');
  const t = CI.theme;
  const vars = { accent: '--accent', accent2: '--accent2', accent3: '--accent3', bg: '--bg', fg: '--fg', dim: '--dim', card: '--card', line: '--line' };
  const fonts = { sans: 'var(--sans)', serif: 'var(--serif)', impact: 'var(--impact)', num: 'var(--num)' };

  // colour and font overrides go on body (so they beat the body.dark defaults)
  document.addEventListener('DOMContentLoaded', () => {
    const b = document.body;
    b.classList.add(t.mode === 'dark' ? 'dark' : 'light', CI.shape);
    if (t.transparent) b.classList.add('transparent');
    for (const [k, v] of Object.entries(vars)) if (t[k]) b.style.setProperty(v, t[k]);
    if (t.font && fonts[t.font]) b.style.setProperty('--display', fonts[t.font]);
    if (t.font === 'impact' || t.font === 'num') b.style.setProperty('--display-weight', '400');
    if (t.font === 'serif') b.style.setProperty('--display-weight', '900');
  });

  CI.css = (name) => getComputedStyle(document.body).getPropertyValue(name).trim();

  CI.h = function (tag, attrs, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'style' && typeof v === 'object') { for (const [sk, sv] of Object.entries(v)) { if (sk.startsWith('--')) el.style.setProperty(sk, sv); else el.style[sk] = sv; } }
      else if (k === 'text') el.textContent = v;
      else el.setAttribute(k, v);
    }
    for (const c of kids.flat(Infinity)) {
      if (c == null || c === false) continue;
      el.append(c instanceof Node ? c : document.createTextNode(String(c)));
    }
    return el;
  };
  CI.s = function (tag, attrs, ...kids) {
    const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'text') el.textContent = v; else el.setAttribute(k, v);
    }
    for (const c of kids.flat(Infinity)) if (c != null && c !== false) el.append(c);
    return el;
  };
  CI.svgRoot = (w, h, attrs) => CI.s('svg', { width: w, height: h, viewBox: `0 0 ${w} ${h}`, ...(attrs || {}) });

  CI.rand = function (seed) {
    let s = 2166136261;
    for (const ch of String(seed ?? 1)) { s ^= ch.charCodeAt(0); s = Math.imul(s, 16777619); }
    s = s >>> 0 || 1;
    return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  };

  CI.fit = function (el, opt) {
    const o = opt || {};
    let hi = o.max || parseFloat(getComputedStyle(el).fontSize);
    let lo = o.min || 10;
    // measure the real text range (Range) — avoids scrollHeight inflating by a few px with flex alignment / line height
    // with line-height ~1.1 glyphs poke slightly outside the line box → tolerate up to 15% of the font size
    const fits = (sz) => {
      el.style.fontSize = sz + 'px';
      const tol = Math.max(2, sz * 0.15);
      const box = el.getBoundingClientRect();
      const rg = document.createRange(); rg.selectNodeContents(el);
      const t = rg.getBoundingClientRect();
      return t.top >= box.top - tol && t.bottom <= box.bottom + tol && t.left >= box.left - 2 && t.right <= box.right + 2
             && el.scrollWidth <= el.clientWidth + 2 && el.scrollHeight <= el.clientHeight + tol;
    };
    if (fits(hi)) return hi;
    if (!fits(lo)) { CI.warn(`text does not fit its box (min ${Math.round(lo)}px): "${el.textContent.slice(0, 40)}"`); return lo; }
    for (let i = 0; i < 16; i++) { const mid = (lo + hi) / 2; if (fits(mid)) lo = mid; else hi = mid; }
    fits(lo);
    return lo;
  };

  CI.mark = function (text, part) {
    text = String(text ?? '');
    if (!part || !text.includes(part)) return [text];
    const i = text.indexOf(part);
    return [text.slice(0, i), CI.h('em', { class: 'hl', text: part }), text.slice(i + part.length)];
  };

  const hex = (c) => { c = c.replace('#', ''); if (c.length === 3) c = [...c].map((x) => x + x).join(''); return [0, 2, 4].map((i) => parseInt(c.slice(i, i + 2), 16)); };
  CI.mix = (a, b, t) => { const A = hex(a), B = hex(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
  CI.alpha = (c, a) => { const [r, g, b] = hex(c); return `rgba(${r},${g},${b},${a})`; };

  CI.stage = () => document.getElementById('stage');
  CI.run = function (fn) {
    const go = async () => {
      // fonts load only when text appears, so load every declared font before measuring
      try { await Promise.all([...document.fonts].map((f) => f.load().catch(() => null))); await document.fonts.ready; await fn(); }
      catch (e) { CI.warn('scene code error: ' + (e && e.stack || e)); console.error(e); }
      finally { window.__CI_DONE = true; }
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  };
})();

/* ── kit: decorative parts and an isometric parts library (all code, no images) ──
 *   CI.grain(opacity)                    paper/film grain over the whole stage
 *   CI.chip(text, {sub, color})          rounded "token chip" (optional small value under it)
 *   CI.sticker(text, {rotate, color})    tilted sticker badge
 *   CI.bubble(text, {tail: 'left'|'right'|'down'})  speech bubble
 *   CI.arrowSvg(x1, y1, x2, y2, {color, curve})     curved arrow (SVG element, place in an absolute SVG)
 *   CI.subject(src, {shadow, tilt})      cut-out subject <img> with a soft drop shadow
 *   CI.iso(svg, {x, y, k})               isometric drawer: .box .server .laptop .desk .person .cup .plant
 */
(function () {
  const CI = window.CI;
  CI.grain = function (opacity = 0.07) {
    const n = `<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1.2 0'/></filter><rect width='100%' height='100%' filter='url(#n)'/></svg>`;
    const el = CI.h('div', { class: 'grain', style: { position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 50, opacity,
      mixBlendMode: 'multiply', backgroundImage: `url("data:image/svg+xml;utf8,${encodeURIComponent(n)}")`, backgroundSize: '240px 240px' } });
    CI.stage().append(el);
    return el;
  };
  CI.chip = (text, o = {}) => CI.h('div', { class: 'chip', style: o.color ? { '--chip': o.color } : null },
    CI.h('span', { class: 'chip-t', text }), o.sub != null && CI.h('span', { class: 'chip-s', text: o.sub }));
  CI.sticker = (text, o = {}) => CI.h('div', { class: 'sticker', text, style: { transform: `rotate(${o.rotate ?? -6}deg)`, ...(o.color ? { '--st': o.color } : {}) } });
  CI.bubble = (text, o = {}) => CI.h('div', { class: 'bubble tail-' + (o.tail || 'down'), text });
  CI.arrowSvg = function (x1, y1, x2, y2, o = {}) {
    const c = o.curve ?? 0.25, mx = (x1 + x2) / 2 - (y2 - y1) * c, my = (y1 + y2) / 2 + (x2 - x1) * c;
    const col = o.color || 'var(--accent)', w = o.width || CI.u * 0.6;
    const ang = Math.atan2(y2 - my, x2 - mx), L = w * 4;
    const g = CI.s('g', { fill: 'none', stroke: col, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
    g.append(CI.s('path', { d: `M${x1} ${y1} Q${mx} ${my} ${x2} ${y2}` }),
      CI.s('path', { d: `M${x2 - L * Math.cos(ang - 0.5)} ${y2 - L * Math.sin(ang - 0.5)} L${x2} ${y2} L${x2 - L * Math.cos(ang + 0.5)} ${y2 - L * Math.sin(ang + 0.5)}` }));
    return g;
  };
  CI.subject = function (src, o = {}) {
    const img = CI.h('img', { src, alt: '', class: 'subject' });
    if (o.tilt) img.style.transform = `rotate(${o.tilt}deg)`;
    if (o.shadow !== false) img.style.filter = 'drop-shadow(0 calc(var(--u) * 1.6) calc(var(--u) * 2.4) rgba(15,20,30,.28))';
    return img;
  };
  // isometric drawer: x→ right-down, y→ left-down, z→ up (units of k px)
  CI.iso = function (svg, o = {}) {
    const ox = o.x ?? CI.W / 2, oy = o.y ?? CI.H / 2, k = o.k ?? CI.u * 3.2, s = CI.s;
    const P = (x, y, z) => [ox + (x - y) * k * 0.866, oy + (x + y) * k * 0.5 - z * k];
    const poly = (pts, fill, extra) => s('polygon', { points: pts.map((p) => p.join(',')).join(' '), fill, ...(extra || {}) });
    const shade = (c, t) => CI.mix(c, t > 0 ? '#ffffff' : '#000000', Math.abs(t));
    const api = { P };
    api.box = (x, y, z, w, d, h, color = '#e8ecf3', g = svg) => {
      const grp = s('g');
      grp.append(poly([P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)], shade(color, -0.12)),
        poly([P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)], shade(color, -0.26)),
        poly([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], shade(color, 0.08)));
      g.append(grp); return grp;
    };
    api.shadow = (x, y, w, d, blur = 0.35) => {
      const [cx, cy] = P(x + w / 2, y + d / 2, 0);
      svg.append(s('ellipse', { cx, cy: cy + k * 0.2, rx: (w + d) * k * 0.55, ry: (w + d) * k * 0.22, fill: 'rgba(20,25,35,.18)', style: `filter: blur(${k * blur}px)` }));
    };
    api.desk = (x, y, w, d, color = '#c98f57') => { api.shadow(x, y, w, d, 0.6); api.box(x, y, -0.5, w, d, 0.5, color); };
    api.server = (x, y, h = 3.2, color = '#e9edf4', lights = ['#38bdf8', '#f59e0b']) => {
      api.box(x, y, 0, 1.6, 1.2, h, color);
      const r = CI.rand(`${x},${y}`);
      for (let z = 0.3; z < h - 0.2; z += 0.42) {
        svg.append(poly([P(x + 0.12, y + 1.2, z), P(x + 1.48, y + 1.2, z), P(x + 1.48, y + 1.2, z + 0.26), P(x + 0.12, y + 1.2, z + 0.26)], '#363e4e'));
        const [lx, ly] = P(x + 0.3, y + 1.2, z + 0.13);
        if (r() < 0.8) svg.append(s('circle', { cx: lx, cy: ly, r: k * 0.07, fill: lights[r() < 0.6 ? 0 : 1] }));
      }
    };
    api.laptop = (x, y, color = '#cfd6e2', screen = '#1e293b', glow = 'var(--accent)') => {
      api.box(x, y, 0, 2.2, 1.6, 0.12, color);
      svg.append(poly([P(x, y, 0.12), P(x + 2.2, y, 0.12), P(x + 2.2, y, 1.6), P(x, y, 1.6)], CI.mix(color, '#000000', 0.25)));
      svg.append(poly([P(x + 0.1, y - 0.02, 0.22), P(x + 2.1, y - 0.02, 0.22), P(x + 2.1, y - 0.02, 1.5), P(x + 0.1, y - 0.02, 1.5)], screen));
      for (let i = 0; i < 4; i++) {
        const hgt = 0.25 + i * 0.22;
        svg.append(poly([P(x + 0.35 + i * 0.4, y - 0.03, 0.35), P(x + 0.6 + i * 0.4, y - 0.03, 0.35), P(x + 0.6 + i * 0.4, y - 0.03, 0.35 + hgt), P(x + 0.35 + i * 0.4, y - 0.03, 0.35 + hgt)], glow, { opacity: 0.55 + i * 0.1 }));
      }
    };
    api.cup = (x, y, color = '#fafafa', drink = '#6b4226') => {
      const [cx, cy] = P(x, y, 0), r = k * 0.42, hh = k * 0.95;
      svg.append(s('path', { d: `M${cx - r} ${cy - hh} L${cx - r * 0.85} ${cy} Q${cx} ${cy + r * 0.45} ${cx + r * 0.85} ${cy} L${cx + r} ${cy - hh} Z`, fill: color, stroke: 'rgba(0,0,0,.08)' }));
      svg.append(s('ellipse', { cx, cy: cy - hh, rx: r, ry: r * 0.36, fill: drink }));
      svg.append(s('path', { d: `M${cx + r} ${cy - hh * 0.75} q ${r * 0.7} ${r * 0.1} ${r * 0.45} ${r * 0.75} q -${r * 0.15} ${r * 0.35} -${r * 0.6} ${r * 0.3}`, fill: 'none', stroke: color, 'stroke-width': k * 0.14, 'stroke-linecap': 'round' }));
    };
    api.plant = (x, y, pot = '#e07a5f', leaf = '#4caf7a') => {
      api.box(x, y, 0, 0.8, 0.8, 0.8, pot);
      const [cx, cy] = P(x + 0.4, y + 0.4, 0.8), r = CI.rand(`${x}${y}p`);
      for (let i = 0; i < 7; i++) {
        const a = -Math.PI / 2 + (i - 3) * 0.42, len = k * (1 + r() * 0.6);
        svg.append(s('ellipse', { cx: cx + Math.cos(a) * len * 0.55, cy: cy + Math.sin(a) * len * 0.55, rx: len * 0.55, ry: len * 0.2, fill: CI.mix(leaf, '#000000', r() * 0.25), transform: `rotate(${a * 57.3} ${cx + Math.cos(a) * len * 0.55} ${cy + Math.sin(a) * len * 0.55})` }));
      }
    };
    api.person = (x, y, shirt = 'var(--accent)', skin = '#f2c7a5', hair = '#2b2b33') => {
      const [bx, by] = P(x, y, 0), u = k;
      svg.append(s('ellipse', { cx: bx, cy: by, rx: u * 0.55, ry: u * 0.2, fill: 'rgba(20,25,35,.18)' }));
      svg.append(s('rect', { x: bx - u * 0.36, y: by - u * 2.3, width: u * 0.72, height: u * 1.5, rx: u * 0.3, fill: shirt }));
      svg.append(s('rect', { x: bx - u * 0.3, y: by - u * 0.95, width: u * 0.24, height: u * 0.95, rx: u * 0.1, fill: '#334155' }),
        s('rect', { x: bx + u * 0.06, y: by - u * 0.95, width: u * 0.24, height: u * 0.95, rx: u * 0.1, fill: '#334155' }));
      svg.append(s('circle', { cx: bx, cy: by - u * 2.7, r: u * 0.38, fill: skin }), s('path', { d: `M${bx - u * 0.4} ${by - u * 2.72} a ${u * 0.4} ${u * 0.4} 0 0 1 ${u * 0.8} 0 q -${u * 0.4} -${u * 0.18} -${u * 0.8} 0 z`, fill: hair }));
    };
    return api;
  };
})();

/* load fx.js (shaders · textures · canvas effects · mockups · sketch · 3D) and an import map for the local three.js */
(function () {
  const me = document.currentScript && document.currentScript.src;
  if (!me || document.readyState !== 'loading') return;
  const vendor = new URL('../scripts/node_modules/three/', me).href;
  const map = { imports: { three: vendor + 'build/three.module.min.js', 'three/addons/': vendor + 'examples/jsm/' } };
  document.write('<script type="importmap">' + JSON.stringify(map) + '<\/script><script src="' + new URL('gl-core.js', me).href + '"><\/script><script src="' + new URL('fx.js', me).href + '"><\/script>');
})();
