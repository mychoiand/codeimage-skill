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
