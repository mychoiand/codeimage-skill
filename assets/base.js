/* codeimage 공통 도우미. 장면 코드는 CI.run(() => { ... }) 안에 쓴다(글꼴이 다 불린 뒤 실행 → 끝나면 찍힘).
 *   CI.data / CI.theme / CI.W / CI.H / CI.u(짧은 변의 1% px) / CI.shape('wide'|'tall'|'square')
 *   CI.h(tag, attrs, ...children)      HTML 요소. attrs: class, style(객체), text, 그 밖은 속성
 *   CI.s(tag, attrs, ...children)      SVG 요소
 *   CI.rand(seed)                       같은 seed → 같은 난수열(0~1)
 *   CI.fit(el, {max, min})              글자가 상자를 넘치지 않을 때까지 글자 크기를 줄인다(px). 못 맞추면 경고
 *   CI.mark(text, part)                 text 안의 part 를 <em class="hl"> 로 감싼 조각들
 *   CI.mix(c1, c2, t) / CI.alpha(c, a)  색 섞기 · 투명도
 *   CI.warn(msg)                        렌더 보고에 경고를 남긴다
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

  // 색·글꼴 지정은 body 에 건다(body.dark 의 기본값보다 우선하도록)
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
      else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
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
    // 실제 글자가 차지하는 범위(Range)로 잰다 — flex 정렬·줄 높이 때문에 scrollHeight 가 몇 px 부푸는 경우를 피한다
    // 줄 높이가 1.1 안팎이면 글자 윗·아랫부분이 줄 상자 밖으로 조금 나온다 → 글자 크기의 15% 까지는 봐준다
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
    if (!fits(lo)) { CI.warn(`글자가 상자에 안 들어감(최소 ${Math.round(lo)}px): "${el.textContent.slice(0, 40)}"`); return lo; }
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
      // 글꼴은 글자가 화면에 나타날 때 비로소 불리므로, 크기를 재기 전에 선언된 글꼴을 모두 먼저 불러 둔다
      try { await Promise.all([...document.fonts].map((f) => f.load().catch(() => null))); await document.fonts.ready; await fn(); }
      catch (e) { CI.warn('장면 코드 오류: ' + (e && e.stack || e)); console.error(e); }
      finally { window.__CI_DONE = true; }
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  };
})();
