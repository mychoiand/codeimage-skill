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
