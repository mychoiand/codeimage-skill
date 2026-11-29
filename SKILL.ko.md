# codeimage — 무료 이미지 만들기

[English](SKILL.md) · **한국어** — Claude 가 실제로 읽는 것은 영어 `SKILL.md` 이고, 이 파일은 같은 내용의 한국어 번역이다.

```
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py preflight          # 처음 한 번: Node·Chrome·글꼴·실제 렌더 점검 (없으면 codeimg.py setup)
```

## 길 고르기

| 만들 것 | 길 | 이유 |
| --- | --- | --- |
| 글자·숫자·도식이 주인공(썸네일 제목, 흐름도, 그래프, 비교, 정리 카드) | **코드 템플릿** | 한글이 정확하고 장수 제한·비용 없음, 같은 입력 → 같은 그림 |
| 분위기 그림·사진 느낌·일러스트(배경, 표지 그림) | **무료 AI** | 코드로는 못 내는 질감·빛 |
| 둘 다(그림 + 정확한 한글 제목) | **AI 그림 → 템플릿에 끼우기** | AI 는 글자를 못 쓴다 → 글자는 코드로 |
| 템플릿에 없는 특별한 장면 | **직접 그리기(HTML/SVG)** | `codeimg.py new` 틀에서 시작 |

## 1. 코드 템플릿 — 샷 목록(spec.json) 하나로

```json
{"outdir": "out", "size": "16:9", "theme": {"mode": "light", "accent": "#2563eb", "font": "sans"},
 "shots": [
  {"id": "art", "prompt": "a glowing neural network made of paper", "style": "editorial", "space": "left", "model": "qwen"},
  {"id": "thumb", "template": "thumbnail", "data": {"title": "종이로 접은 신경망", "highlight": "신경망", "image": "@art"}},
  {"id": "steps", "template": "flow", "data": {"title": "…", "steps": [{"label": "…", "note": "…"}]}}
 ]}
```
```
python3 $K/codeimg.py render spec.json            # AI 샷을 먼저 만들고 → 템플릿을 찍는다
python3 $K/codeimg.py sheet out --out out/_sheet.png   # 모아 보기 한 장으로 검수(토큰 절약)
```
- 템플릿: `thumbnail` `plate`(글자 없는 배경) `flow` `bars` `compare` `stat` `quote` `list` — 항목은 `codeimg.py templates` 또는 `references/templates.ko.md`.
- 크기: `16:9` `9:16` `1:1` `4:5` `4:3` `og` `yt` `a4` 또는 `1600x900`. `scale` 2(기본) = 레티나 선명도.
- theme: `mode`(light·dark) `accent` `accent2` `accent3` `bg` `fg` `font`(sans·serif·impact·num). 그림 참조: `"@샷id"` 또는 spec 기준 경로.
- 글자는 상자에 맞춰 자동으로 줄어든다. 못 맞추면 렌더 보고에 `△ text does not fit its box` — 글을 줄인다.

## 2. 무료 AI 그림 — 계정·결제 없음

```
python3 $K/codeimg.py gen "장면 묘사(영어가 정확)" --out out/bg.png --size 16:9 --style editorial --space left [--model qwen] [--variants 3] [--seed 7]
```
- `provider`: `hf`(기본) · `horde`(느림) · `auto`(hf → 막히면 horde). 한도에 걸리면 코드 배경(`plate`)으로 대신하는 게 보통 낫다.
- **Hugging Face(고품질, 하루 몇 장)**: 익명 무료 GPU 는 하루 약 3회 실행이면 막힌다(“ZeroGPU quota exceeded”). 가장 중요한 그림에만 쓴다. 모델: `krea2`(기본, 질감) `qwen`(구도·여백 지시를 잘 따름) `flux2-klein`(빠름) `flux2` `minimax`(4MP 최고 해상도, 한도 많이 씀).
- **AI Horde(장수 무제한, 매우 느림)**: 익명은 대기열 맨 뒤라 한 장 몇 분~20분+, 안전 필터 오탐으로 빈 그림이 올 때도 있다(실측). SDXL 계열(`illust` `photo` `real` `flux`)에 무료 2배 확대. 급하지 않은 배경을 미리 뽑아 둘 때만.
- `style` 프리셋이 검증된 화풍 문구를, `space` 가 글자 자리 비우기를, 기본 "글자 없음"을 붙인다. `grade` 로 테마 색에 맞춘다(`{"tint": "#2563eb", "amount": 0.1, "vignette": 0.2, "grain": 0.02}`).
- 프롬프트는 공개 서비스로 전송된다 — **개인 정보·비공개 자료를 넣지 않는다.**
- 공급자 비교·한도·품질 요령: `references/providers.ko.md`.

## 3. 품질 도구 (따로 적지 않으면 무료·내 컴퓨터)

- **피사체 누끼** — `codeimg.py cutout pic.png --out subj.png` (내 컴퓨터의 ISNet 모델, 한도 없음. 처음 한 번 `codeimg.py setup --cutout`). spec 의 AI 샷에 `"cutout": true` 를 주면 `<id>_cut.png` 도 만든다 → 썸네일에 `"subject": "@<id>_cut"`.
- **썸네일 연출** — `layout`: `split` · `bold` · `center` · `poster` / `title_style`: `shadow` · `outline` · `marker` · `plain` / `subject`(배치 위에 얹는 누끼) · `chips`(토큰 칩, `sub` 값 선택) · `sticker` · `grain`.
- **프롬프트 감독** — `prompt` 를 `{subject, action, setting, material, camera, light, color, composition, mood, detail}` 사전으로 줄 수 있다(모두 영어로). 모델 `auto` 는 `purpose`(`composition`→qwen, `texture`/`photo`→krea2, `detail`→flux2, `fast`→flux2-klein, `hero`→minimax) 또는 화풍으로 고르고, 여백 요청은 Qwen 으로 보낸다.
- **그림 창고** — 무료 한도가 하루 약 3장이라 미리 만들어 쌓아 두고 다시 쓴다: `codeimg.py bank add|list|fill`, data 에서 `"bank:태그1,태그2"`(그림) · `"bankcut:태그"`(누끼). AI 샷에 `"bank": "태그"` 를 주면 결과를 창고에 넣는다. 매일 예약 작업이 대기열(`examples/bank_queue.json`)로 `bank fill` 을 돌릴 수 있다.
- **후처리** — `codeimg.py enhance in.png --out big.png --scale 2`(Lanczos 확대 + 선명도), AI 샷에 `"enhance": true`.
- **비교 기준 세트** — `codeimg.py bench` 가 `bench/` 의 고정 시험지를 렌더해 참조 그림(Codex)과 한 장에 나란히 놓는다. 템플릿을 고친 뒤 돌린다.
- **직접 그리기 부품** — `CI.grain` · `CI.chip` · `CI.sticker` · `CI.bubble` · `CI.arrowSvg` · `CI.subject` · `CI.iso(svg).desk/server/laptop/cup/plant/person/box` (예: `examples/iso_scene.html`).

## 4. 직접 그리기

```
python3 $K/codeimg.py new scenes/s01.html --size 16:9      # 틀 → 장면을 HTML/SVG 로 그린다
python3 $K/codeimg.py render scenes/s01.html --size 16:9 --out out/s01.png
```
`CI.run(() => …)` 안에서 `CI.h`(요소)·`CI.s`(SVG)·`CI.fit`(글자 맞춤)·`CI.rand(seed)`·`CI.mix` 를 쓴다. 크기 단위 `var(--u)` = 짧은 변의 1%. 디자인 요령: `references/freehand.ko.md`.

## 검수 — 렌더가 끝났다고 완성이 아니다

1. `codeimg.py sheet` 로 모아 보기를 만들어 **Read 로 연다**(낱장을 하나씩 열면 이미지 토큰이 장수만큼 든다).
2. 글자 잘림·겹침, AI 그림의 손가락·이상한 물체·글자처럼 보이는 얼룩, 테마 색 어울림을 본다.
3. 렌더 보고의 `△`(text does not fit · image failed to load)·`✗`(실패)를 0으로.
4. 막대 그래프 값은 실제 자료에서만 쓴다(장식용 숫자 금지).

## 납품 보고

산출물 절대 경로, 샷별 길(템플릿·AI 공급자·모델·seed), 무료 한도에 걸린 것과 대신 쓴 것, 검수 결과. 비용은 0원(Claude 사용량만 듦)이라고 적는다.

## 지킬 것

- 유료·구독 이미지 생성(ChatGPT·Codex 이미지, Gemini 이미지, 유료 API)을 쓰지 않는다. 사용자가 계정·토큰을 주지 않으면 익명으로만 부른다.
- 남의 상표·실존 인물 사진처럼 보이는 그림을 만들지 않는다. AI 그림의 사실관계(로고·글자·숫자)는 믿지 않는다.
- 산출물은 작업 폴더에만. `/tmp` 금지.
