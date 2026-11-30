# codeimage — 코드로 그리는 이미지

[English](SKILL.md) · **한국어** — Claude 가 실제로 읽는 것은 영어 `SKILL.md` 이고, 이 파일은 같은 내용의 한국어 번역이다.

```
K=~/codeimage-skill/scripts              # 이 SKILL.md 옆의 scripts/ 폴더(어느 에이전트든 같다)
python3 $K/codeimg.py preflight          # 처음 한 번: Node·Chrome·three.js·글꼴·실제 렌더·WebGL 점검 (없으면 codeimg.py setup)
```
Windows(PowerShell): `$K="$HOME\codeimage-skill\scripts"`, `python3` 대신 `python`(또는 `py`). spec.json 경로는 `/` 를 써도 된다.

아래는 모두 이 컴퓨터 안에서 돈다. 에이전트가 코드를 쓰고, 내 Chrome 이 그 코드를 그림으로 찍는다. Claude Code·Codex·Antigravity(Gemini) 등 셸 명령을 실행할 수 있는 에이전트라면 macOS·Linux·Windows 어디서나 똑같이 동작한다. **사용자가 AI 그림을 원한다고 하지 않으면 AI 이미지 서비스를 부르지 않는다**(5절).

## 길 고르기

| 만들 것 | 길 |
| --- | --- |
| 글자·숫자·도식이 주인공(썸네일 제목, 흐름도, 그래프, 비교, 정리 카드) | **템플릿**(1절) |
| 분위기 있는 배경(빛·질감·색) | **`plate` 의 GPU 셰이더 스타일** 또는 `thumbnail` 의 `background`(1–2절) |
| 사물·제품·작은 세계·입체 아이콘 | **진짜 3D** — `CI.three`(2절) |
| 앱·웹 화면, 대시보드 | **목업** — 화면은 HTML 로 그리고 `CI.mockup` 에 넣기(2절) |
| 칠판 설명·노트 느낌 | **손그림** — 배치 위에 `CI.sketch` 선(2절) |
| 그 밖의 장면 | **직접 그리기** — `codeimg.py new`(3절) |
| 사용자가 AI 그림을 콕 집어 원할 때(실사 인물, 회화풍) | **선택 사항 AI**(5절) |

## 1. 템플릿 — 샷 목록(spec.json) 하나로

```json
{"outdir": "out", "size": "16:9", "theme": {"mode": "light", "accent": "#2563eb", "font": "sans"},
 "shots": [
  {"id": "thumb", "template": "thumbnail", "data": {"title": "…", "highlight": "…", "layout": "bold", "background": "aurora"}},
  {"id": "bg", "template": "plate", "data": {"style": "silk", "texture": "paper"}},
  {"id": "steps", "template": "flow", "data": {"title": "…", "steps": [{"label": "…", "note": "…"}]}},
  {"id": "scene", "html": "scenes/s01.html", "data": {"title": "…"}}
 ]}
```
```
python3 $K/codeimg.py render spec.json                 # 코드로만 그린다. 외부 호출 없음
python3 $K/codeimg.py sheet out --out out/_sheet.png   # 검수용 모아 보기 한 장(토큰 절약)
```
- 템플릿: `thumbnail` `plate`(글자 없는 배경) `flow` `bars` `compare` `stat` `quote` `list` — 필드는 `codeimg.py templates` 또는 `references/templates.ko.md`.
- 크기: `16:9` `9:16` `1:1` `4:5` `4:3` `og` `yt` `a4` 또는 `1600x900`. `scale` 2(기본)는 레티나 선명도.
- theme: `mode`(light·dark) `accent` `accent2` `accent3` `bg` `fg` `font`(sans·serif·impact·num). 이미지 참조: `"@샷id"` 또는 spec 기준 상대 경로.
- 썸네일 연출 — `layout`: `split` · `bold` · `center` · `poster`, `title_style`: `shadow` · `outline` · `marker` · `plain`, `background`(셰이더), `texture`, `chips`, `sticker`, `subject`(누끼 PNG), `grain`.
- `plate` 스타일 — SVG: `mesh` `waves` `grid` `rings` `dots` `rays` `blocks`, GPU 셰이더: `gradient` `aurora` `silk` `nebula` `liquid` `topo`(`aurora`·`nebula` 는 `mode: dark` 와 어울린다). `texture` 로 표면 질감을 더한다.
- 글자는 상자에 맞춰 줄어든다. 그래도 넘치면 보고에 `△ text does not fit its box` 가 뜬다 — 글을 줄인다.

## 2. 브라우저가 그릴 수 있는 것(assets/fx.js, 자동으로 불러옴)

| 도우미 | 그리는 것 | 메모 |
| --- | --- | --- |
| `CI.shader(이름 또는 GLSL, {seed, quiet, k})` | GPU 셰이더 배경 | 기본 제공 `gradient` `aurora` `silk` `nebula` `liquid` `topo`, 색은 테마에서. 직접 쓴 GLSL 에서 `noise` `fbm` `pal3` `finish` 사용 가능 |
| `CI.three(async t => …, {camera, view, pos, target, x})` | 진짜 3D: 부드러운 그림자, 스튜디오 반사, 광택·금속·발광 재질 | `t.box`(둥근 모서리) `sphere` `cyl` `cone` `torus` `capsule` `extrude(점 목록)` `group`. `t.toScreen(x,y,z)` 로 3D 위치에 HTML 라벨 고정. 등각 보기는 `camera: 'iso'` |
| `CI.texture(종류)` | 종이 · 린넨 · 콘크리트 · 노이즈 · 구름 · 대리석(SVG 필터 + 조명) | 맨 위에 겹치고 multiply/overlay 로 섞는다 |
| `CI.mockup(종류, 내용, {x, y, w, tilt})` | 브라우저 · 휴대폰 · 노트북 · 카드 틀(CSS 3D) | 내용 = 이미지 경로 또는 HTML 요소(화면을 HTML 로 그린다) |
| `CI.sketch(svg).line/rect/ellipse/arrow/path/underline` | 손으로 그린 선, 빗금 채우기 | 단색 채우기는 `fill` + `solid: true` |
| `CI.bokeh` `CI.stars` `CI.rays` `CI.spot` `CI.canvas2d` | Canvas 2D 빛 효과 | |
| 부품(base.js) | `CI.grain` `CI.chip` `CI.sticker` `CI.bubble` `CI.arrowSvg` `CI.subject` `CI.iso(svg)` 부품 | SVG 평면 등각 그림 |

셰이더와 3D 도구는 `assets/gl-core.js` 에 있고 studio 스킬의 영상 엔진과 같이 쓴다(`GL.background` 는 같은 셰이더를 움직이게, `GL.three` 는 같은 3D 도구). 같은 seed 면 이미지와 영상이 같은 그림이다. 고칠 때는 studio 셀프 테스트도 같이 돌린다.

예시: `examples/three_scene.html`(3D + 셰이더 + 라벨), `examples/fx_scene.html`(목업 + 손그림 + 질감 + 보케), `examples/iso_scene.html`(SVG 등각 부품). 요령: `references/freehand.ko.md`.

## 3. 직접 그리기

```
python3 $K/codeimg.py new scenes/s01.html --size 16:9      # 틀 생성 → 장면 그리기
python3 $K/codeimg.py render scenes/s01.html --size 16:9 --out out/s01.png
```
`CI.run(async () => …)` 안에서 `CI.h`(요소) · `CI.s`(SVG) · `CI.fit`(글자 맞춤) · `CI.rand(seed)` · `CI.mix` 와 위의 도우미를 쓴다. 단위 `var(--u)` = 짧은 변의 1%. 쌓는 순서: 배경(셰이더·plate) → 사물(3D·SVG·목업) → 글자(HTML) → 질감·그레인.

## 4. 로컬 마무리 도구

- `codeimg.py cutout pic.png --out subj.png` — 내 컴퓨터에서 배경 지우기(ISNet 모델, 처음엔 `codeimg.py setup --cutout`). 사용자가 준 사진을 썸네일 `subject` 로 쓸 때.
- `codeimg.py enhance in.png --out big.png --scale 2` — 확대 + 선명하게.
- `codeimg.py bench` — `bench/` 의 고정 세트를 찍어 기준 이미지와 한 장에 나란히 놓는다. 템플릿을 고친 뒤 돌린다.

## 5. 선택 사항: AI 그림(사용자가 원할 때만)

실사 인물이나 회화풍 그림은 코드로 그리기 어렵다. 사용자가 AI 그림을 원하면 Hugging Face 공개 Space 로 계정 없이 만들 수 있다(하루 3장 안팎).
```
python3 $K/codeimg.py gen "영어 장면 설명" --out out/bg.png --size 16:9 --style photo --space left [--model qwen]
python3 $K/codeimg.py render spec.json --ai           # spec 의 "prompt" 샷도 실행
```
`--ai` 가 없으면 `render` 는 prompt 샷을 건너뛴다(이미 있는 파일은 그대로 쓰고, 아무것도 부르지 않는다). 프롬프트는 공개 서비스로 가므로 비공개 내용을 넣지 않는다. 모델·한도·이미지 저장소·프롬프트 구성: `references/providers.ko.md`.

## 검수 — 렌더가 끝났다고 일이 끝난 것이 아니다

1. `codeimg.py sheet` 로 모아 보기를 만들고 **Read 로 연다**(한 장씩 열면 장마다 이미지 토큰이 든다).
2. 잘리거나 겹친 글자, 글자와 부딪친 사물, 테마와 색이 맞는지 본다.
3. 보고의 `△`(글자 넘침, 이미지 불러오기 실패, 셰이더 오류)와 `✗`(실패)를 0 으로 만든다.
4. 막대 그래프 값은 실제 데이터만 쓴다(장식용 숫자 금지).

## 납품 보고

출력 절대 경로, 샷별 길(템플릿·셰이더·3D·목업·직접 그리기·요청 시 AI), 검수 결과.

## 규칙

- 기본은 코드로 그린다. AI 그림은 사용자가 원할 때만, 유료·구독 이미지 생성은 쓰지 않는다.
- 렌더 중 네트워크 없음: 장면에 CDN·웹 글꼴·원격 이미지를 넣지 않는다(three.js 와 글꼴은 로컬).
- 남의 상표나 실존 인물을 흉내 내지 않는다.
- 결과물은 작업 폴더에. `/tmp` 금지.
