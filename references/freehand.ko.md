# 직접 그리기 — HTML·CSS·SVG 장면 요령

[English](freehand.md) · **한국어**

`codeimg.py new scene.html --size 16:9` 가 만든 틀에서 시작한다. `codeimg.py render` 가 `{{FONTS_CSS}}` `{{ASSETS}}` `{{DATA}}` `{{THEME}}` `{{W}}` `{{H}}` 를 채운다.

## 뼈대
```html
<div id="stage"> … </div>            <!-- 화면 크기 = W×H, 배경 var(--bg) -->
<script>
CI.run(async () => {                  // 글꼴을 모두 불러온 뒤 실행 → 끝나면 찍힌다
  const { data, h, s, u, W, H } = CI; // u = 짧은 변의 1% px
  CI.stage().append(h('div', { class: 'title display fit', style: { … } }, CI.mark(data.title, data.highlight)));
  CI.fit(document.querySelector('.title'), { max: u * 9, min: u * 4 });
});
</script>
```
- 크기는 모두 `calc(var(--u) * N)` 로 — 같은 장면이 16:9·9:16·1:1 에서 비율대로 커진다. `body.wide | .tall | .square` 로 배치를 바꾼다.
- 색은 `var(--accent)` `var(--accent2)` `var(--fg)` `var(--dim)` `var(--card)` `var(--line)` 만 — theme 하나로 세트 전체 색이 바뀐다.
- 글꼴: `var(--sans)`(Pretendard) `var(--serif)`(Noto Serif KR) `var(--impact)`(Black Han Sans) `var(--num)`(Anton, 큰 숫자) `var(--mono)`.
- 글자 상자는 **높이를 정하고** `.fit` + `CI.fit()` — 넘치면 줄여 주고, 최소 크기로도 넘치면 경고를 남긴다.
- 그림: `<img src="./photo.png">` 처럼 장면 파일 기준 상대 경로, 또는 data 로 `"@샷id"`. `await img.decode()` 후 계속.
- 난수는 `CI.rand(seed)` 만(같은 입력 → 같은 그림). `Math.random` 금지.

## 품질을 올리는 요소(코드로 낼 수 있는 것)
- **깊이**: 카드 그림자 2겹(`0 2px 6px` + `0 24px 60px` 옅게), 배경에 흐린 큰 원(SVG `feGaussianBlur`).
- **질감**: 점 패턴(`<pattern>`), 아주 옅은 격자, 그라데이션 메시(흐린 원 4~6개).
- **위계**: 제목 1개만 크게(6~12u), 본문 2.4~3.4u, 보조 1.8~2.2u. 강조색은 한 화면에 한두 곳.
- **여백**: 바깥 여백 6~8u. 요소 사이 간격은 2~3u 로 통일.
- **등각(아이소메트릭) 도형**: 마름모 윗면 + 두 옆면을 같은 색의 밝기 3단계로 — `CI.mix(accent, '#ffffff', .35)` 등.
- **아이콘**: 24×24 viewBox 의 선 아이콘(stroke 2, 둥근 끝)을 직접 그린다. 외부 아이콘 글꼴을 부르지 않는다(네트워크 없음).

## 하지 말 것
- 외부 CDN·웹 글꼴·원격 그림을 부르지 않는다(렌더는 네트워크 없이 같은 결과가 나와야 한다).
- 그림 속 사실(로고·실존 인물 얼굴)을 흉내 내지 않는다.

## 부품 (base.js)
`CI.grain(투명도)` 종이 질감 · `CI.chip(글, {sub, color})` 토큰 칩 · `CI.sticker(글, {rotate})` · `CI.bubble(글, {tail})` 말풍선 · `CI.arrowSvg(x1, y1, x2, y2, {curve})` 곡선 화살표 · `CI.subject(src, {tilt})` 그림자 있는 누끼 그림 · `CI.iso(svg, {x, y, k})` → `.desk .server .laptop .cup .plant .person .box .shadow` 등각 부품. 제목 효과: `.display` 요소에 `t-shadow` · `t-outline` · `t-marker`. 전체 예시: `examples/iso_scene.html`.

## HTML/SVG 너머 — fx.js (GPU·3D·Canvas·필터)

렌더러는 WebGL 이 켜진 진짜 Chrome 이라 장면에서 브라우저의 모든 그래픽 층을 쓸 수 있다. 도우미는 모두 `assets/fx.js`(base.js 가 불러옴)에 있고 오프라인으로 돈다.

**쌓는 순서**(z-index): 배경 `CI.shader`·plate(0) → Canvas 효과(1) → 3D 캔버스(2) → 목업·HTML 글자(5~7) → `CI.texture`·`CI.grain`(40~50).

**셰이더 배경**
```js
CI.shader('aurora', { seed: 3, quiet: 'left', k: 0.9 });     // gradient · aurora · silk · nebula · liquid · topo
CI.shader(`void main() { vec2 uv = gl_FragCoord.xy / u_res; vec3 col = pal3(fbm(uv * 3.0)); outColor = finish(col, uv); }`);
```
직접 쓴 GLSL 에서는 `u_res u_seed u_k u_bg u_c1 u_c2 u_c3 u_fg`, `noise(p)` `fbm(p)` `hash(p)` `pal3(t)`(accent → accent2 → accent3), `finish(col, uv)`(글자 쪽 차분하게 + 디더링으로 띠 없음)를 쓸 수 있다.

**진짜 3D (three.js)**
```js
const t = await CI.three(async ({ box, sphere, cyl, torus, extrude, mat }) => {
  box(2, 1, 1.2, { color: 'accent', radius: 0.15 });                 // 기본은 바닥(y = 0) 위에 놓인다
  sphere(0.4, { color: 'accent2', at: [1.6, 0, 0.4], clearcoat: 1 });
  box(0.6, 0.06, 0.04, { color: 'accent3', emissive: true, at: [0, 0.6, 0.62] });   // 빛나는 LED
  extrude([[0, 0], [1, 0], [0.5, 0.9]], 0.25, { color: '#f5c542', metal: 0.8 });  // 2D 외곽선 → 3D
}, { view: 6, fov: 30, target: [0, 1, 0], x: CI.W * 0.1 });          // 등각 보기는 camera: 'iso'
const [lx, ly] = t.toScreen(0, 1.2, 0);                                 // 3D 위치에 HTML 라벨 고정
```
재질: `color`(`'accent'` 같은 테마 이름 가능) · `rough` · `metal` · `clearcoat` · `emissive` · `glow` · `glass`(뒤에 불투명한 3D 장면이 있어야 한다. 투명 캔버스 위에서는 하얗게 보인다). 바닥은 그림자만 받는 투명 면이라 HTML·셰이더 배경이 그대로 비친다.

**질감과 빛** — `CI.texture('paper' | 'linen' | 'concrete' | 'noise' | 'clouds' | 'marble', { opacity })` · `CI.bokeh({ area: 'right' })` · `CI.stars()` · `CI.rays({ x, y })` · `CI.spot(x, y, r, 'accent')`.

**목업** — 화면은 HTML 로 그리고 틀에 넣는다: `CI.mockup('laptop' | 'phone' | 'browser' | 'card', 요소 또는 'shot.png', { x, y, w, tilt: [rotateY, rotateX], rz, title })`.

**손그림** — `const sk = CI.sketch(svg, { stroke: 'var(--accent)' }); sk.arrow(x1, y1, x2, y2); sk.ellipse(cx, cy, rx, ry); sk.rect(x, y, w, h, { fill: 'var(--accent2)' })`(빗금) 또는 `{ fill, solid: true }`.

예시: `examples/three_scene.html` · `examples/fx_scene.html`.

**공용 코어** — 셰이더와 3D 도구는 `assets/gl-core.js`(`window.CIGL`, 의존성 없음)에 있다. 셰이더는 시간 값(`u_time`, GLSL 에서 `T`; `CI.shader(이름, { time })`)을 받고, 시간 0 이면 여기서 만드는 정지 그림과 같다. studio 스킬의 영상 엔진이 같은 파일을 쓰므로(`GL.background`, `GL.three`) 같은 seed 면 이미지와 영상 첫 프레임이 같다.
