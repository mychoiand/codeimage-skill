# Freehand drawing — HTML · CSS · SVG scene tips

**English** · [한국어](freehand.ko.md)

Start from the scaffold made by `codeimg.py new scene.html --size 16:9`. `codeimg.py render` fills in `{{FONTS_CSS}}` `{{ASSETS}}` `{{DATA}}` `{{THEME}}` `{{W}}` `{{H}}`.

## Skeleton
```html
<div id="stage"> … </div>            <!-- canvas = W×H, background var(--bg) -->
<script>
CI.run(async () => {                  // runs after all fonts are loaded → captured when it returns
  const { data, h, s, u, W, H } = CI; // u = 1% of the short side in px
  CI.stage().append(h('div', { class: 'title display fit', style: { … } }, CI.mark(data.title, data.highlight)));
  CI.fit(document.querySelector('.title'), { max: u * 9, min: u * 4 });
});
</script>
```
- Size everything with `calc(var(--u) * N)` so a scene scales across 16:9 · 9:16 · 1:1. Switch layouts with `body.wide | .tall | .square`.
- Use only `var(--accent)` `var(--accent2)` `var(--fg)` `var(--dim)` `var(--card)` `var(--line)` for colour — one theme recolours the whole set.
- Fonts: `var(--sans)` (Pretendard) `var(--serif)` (Noto Serif KR) `var(--impact)` (Black Han Sans) `var(--num)` (Anton, big numbers) `var(--mono)`.
- Give text boxes **a fixed height** and use `.fit` + `CI.fit()` — it shrinks text that overflows and warns if even the minimum size overflows.
- Images: `<img src="./photo.png">` relative to the scene file, or `"@shotId"` via data. `await img.decode()` before continuing.
- Randomness only via `CI.rand(seed)` (same input → same picture). No `Math.random`.

## What raises quality (achievable in code)
- **Depth**: two-layer card shadows (`0 2px 6px` + a faint `0 24px 60px`), large blurred circles behind (SVG `feGaussianBlur`).
- **Texture**: dot patterns (`<pattern>`), a very faint grid, gradient mesh (4–6 blurred circles).
- **Hierarchy**: one big title (6–12u), body 2.4–3.4u, captions 1.8–2.2u. One or two accent spots per screen.
- **Spacing**: outer margin 6–8u, consistent 2–3u gaps.
- **Isometric shapes**: top rhombus + two side faces in three brightness steps of one colour — e.g. `CI.mix(accent, '#ffffff', .35)`.
- **Icons**: draw 24×24 viewBox line icons (stroke 2, round caps) yourself. Do not load icon fonts (no network).

## Don't
- Load external CDNs, web fonts or remote images (renders must be identical offline).
- Imitate real logos or real people.

## Kit (in base.js)
`CI.grain(opacity)` paper grain · `CI.chip(text, {sub, color})` token chip · `CI.sticker(text, {rotate})` · `CI.bubble(text, {tail})` speech bubble · `CI.arrowSvg(x1, y1, x2, y2, {curve})` curved arrow · `CI.subject(src, {tilt})` cut-out image with shadow · `CI.iso(svg, {x, y, k})` → `.desk .server .laptop .cup .plant .person .box .shadow` isometric parts. Title effects: add `t-shadow` · `t-outline` · `t-marker` to a `.display` element. Full example: `examples/iso_scene.html`.

## Beyond HTML/SVG — fx.js (GPU, 3D, Canvas, filters)

The renderer is a real Chrome with WebGL, so a scene can use every browser graphics layer. All helpers are in `assets/fx.js` (loaded by base.js) and run offline.

**Layer order** (z-index): background `CI.shader` / plate (0) → Canvas effects (1) → 3D canvas (2) → mockups and HTML text (5–7) → `CI.texture` / `CI.grain` (40–50).

**Shader background**
```js
CI.shader('aurora', { seed: 3, quiet: 'left', k: 0.9 });     // gradient · aurora · silk · nebula · liquid · topo
CI.shader(`void main() { vec2 uv = gl_FragCoord.xy / u_res; vec3 col = pal3(fbm(uv * 3.0)); outColor = finish(col, uv); }`);
```
Own GLSL gets `u_res u_seed u_k u_bg u_c1 u_c2 u_c3 u_fg`, `noise(p)` `fbm(p)` `hash(p)` `pal3(t)` (accent → accent2 → accent3) and `finish(col, uv)` (quiet side + dithering, no banding).

**Real 3D (three.js)**
```js
const t = await CI.three(async ({ box, sphere, cyl, torus, extrude, mat }) => {
  box(2, 1, 1.2, { color: 'accent', radius: 0.15 });                 // sits on the ground (y = 0) by default
  sphere(0.4, { color: 'accent2', at: [1.6, 0, 0.4], clearcoat: 1 });
  box(0.6, 0.06, 0.04, { color: 'accent3', emissive: true, at: [0, 0.6, 0.62] });   // glowing LED
  extrude([[0, 0], [1, 0], [0.5, 0.9]], 0.25, { color: '#f5c542', metal: 0.8 });  // any 2D outline → 3D
}, { view: 6, fov: 30, target: [0, 1, 0], x: CI.W * 0.1 });          // camera: 'iso' for isometric
const [lx, ly] = t.toScreen(0, 1.2, 0);                                 // pin an HTML label to a 3D point
```
Materials: `color` (theme names like `'accent'` work) · `rough` · `metal` · `clearcoat` · `emissive` · `glow` · `glass` (needs an opaque scene behind it; on a transparent canvas it looks white). The ground is an invisible shadow catcher, so the HTML/shader background shows through.

**Textures and light** — `CI.texture('paper' | 'linen' | 'concrete' | 'noise' | 'clouds' | 'marble', { opacity })` · `CI.bokeh({ area: 'right' })` · `CI.stars()` · `CI.rays({ x, y })` · `CI.spot(x, y, r, 'accent')`.

**Mockups** — draw the screen in HTML, then frame it: `CI.mockup('laptop' | 'phone' | 'browser' | 'card', element or 'shot.png', { x, y, w, tilt: [rotateY, rotateX], rz, title })`.

**Sketch** — `const sk = CI.sketch(svg, { stroke: 'var(--accent)' }); sk.arrow(x1, y1, x2, y2); sk.ellipse(cx, cy, rx, ry); sk.rect(x, y, w, h, { fill: 'var(--accent2)' })` (hachure) or `{ fill, solid: true }`.

Examples: `examples/three_scene.html` · `examples/fx_scene.html`.

**Shared core** — the shaders and the 3D kit live in `assets/gl-core.js` (`window.CIGL`, no dependencies). Shaders take a time uniform (`u_time`, `T` in GLSL; `CI.shader(name, { time })`); every preset at time 0 is the still you get here. The studio skill's video engine uses the same file (`GL.background`, `GL.three`), so a seed gives the same picture in an image and in the first frame of a video.
