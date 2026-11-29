---
name: codeimage
description: 결제 없이 이미지를 만드는 개인 스킬. ① 무료 AI 그림 — Hugging Face 공개 Space(Krea-2·FLUX.2·MiniMax-H3·Qwen-Image, 무료 GPU)와 AI Horde(자원봉사 GPU), 계정·키 없이 익명으로 ② 코드 그림 — 장면을 HTML·CSS·SVG 로 그려 헤드리스 Chrome 으로 PNG(썸네일·표지·흐름도·막대 그래프·비교·숫자 카드·인용·목록·배경). 둘을 합쳐 AI 그림 위에 한글 글자를 코드로 정확히 얹는다. ChatGPT·Gemini 등 유료·구독 이미지 생성은 쓰지 않는다. '이미지 만들어줘', '썸네일', '표지 이미지', '배너', '카드 뉴스', '도식 그림', '흐름도 이미지', '그래프 이미지', '배경 이미지', '무료로 그림', 'AI 없이 이미지', '코드로 그림', 'SVG 로 그려줘' 같은 요청에 쓴다.
---

# codeimage — 무료 이미지 만들기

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
- 템플릿: `thumbnail` `plate`(글자 없는 배경) `flow` `bars` `compare` `stat` `quote` `list` — 항목은 `codeimg.py templates` 또는 `references/templates.md`.
- 크기: `16:9` `9:16` `1:1` `4:5` `4:3` `og` `yt` `a4` 또는 `1600x900`. `scale` 2(기본) = 레티나 선명도.
- theme: `mode`(light·dark) `accent` `accent2` `accent3` `bg` `fg` `font`(sans·serif·impact·num). 그림 참조: `"@샷id"` 또는 spec 기준 경로.
- 글자는 상자에 맞춰 자동으로 줄어든다. 못 맞추면 렌더 보고에 `△ 글자가 상자에 안 들어감` — 글을 줄인다.

## 2. 무료 AI 그림 — 계정·결제 없음

```
python3 $K/codeimg.py gen "장면 묘사(영어가 정확)" --out out/bg.png --size 16:9 --style editorial --space left [--model qwen] [--variants 3] [--seed 7]
```
- `provider`: `hf`(기본) · `horde`(느림) · `auto`(hf → 막히면 horde). 한도에 걸리면 코드 배경(`plate`)으로 대신하는 게 보통 낫다.
- **Hugging Face(고품질, 하루 몇 장)**: 익명 무료 GPU 는 하루 약 3회 실행이면 막힌다(“ZeroGPU quota exceeded”). 가장 중요한 그림에만 쓴다. 모델: `krea2`(기본, 질감) `qwen`(구도·여백 지시를 잘 따름) `flux2-klein`(빠름) `flux2` `minimax`(4MP 최고 해상도, 한도 많이 씀).
- **AI Horde(장수 무제한, 매우 느림)**: 익명은 대기열 맨 뒤라 한 장 몇 분~20분+, 안전 필터 오탐으로 빈 그림이 올 때도 있다(실측). SDXL 계열(`illust` `photo` `real` `flux`)에 무료 2배 확대. 급하지 않은 배경을 미리 뽑아 둘 때만.
- `style` 프리셋이 검증된 화풍 문구를, `space` 가 글자 자리 비우기를, 기본 "글자 없음"을 붙인다. `grade` 로 테마 색에 맞춘다(`{"tint": "#2563eb", "amount": 0.1, "vignette": 0.2, "grain": 0.02}`).
- 프롬프트는 공개 서비스로 전송된다 — **개인 정보·비공개 자료를 넣지 않는다.**
- 공급자 비교·한도·품질 요령: `references/providers.md`.

## 3. 직접 그리기

```
python3 $K/codeimg.py new scenes/s01.html --size 16:9      # 틀 → 장면을 HTML/SVG 로 그린다
python3 $K/codeimg.py render scenes/s01.html --size 16:9 --out out/s01.png
```
`CI.run(() => …)` 안에서 `CI.h`(요소)·`CI.s`(SVG)·`CI.fit`(글자 맞춤)·`CI.rand(seed)`·`CI.mix` 를 쓴다. 크기 단위 `var(--u)` = 짧은 변의 1%. 디자인 요령: `references/freehand.md`.

## 검수 — 렌더가 끝났다고 완성이 아니다

1. `codeimg.py sheet` 로 모아 보기를 만들어 **Read 로 연다**(낱장을 하나씩 열면 이미지 토큰이 장수만큼 든다).
2. 글자 잘림·겹침, AI 그림의 손가락·이상한 물체·글자처럼 보이는 얼룩, 테마 색 어울림을 본다.
3. 렌더 보고의 `△`(글자 넘침·그림 못 부름)·`✗`(실패)를 0으로.
4. 막대 그래프 값은 실제 자료에서만 쓴다(장식용 숫자 금지).

## 납품 보고

산출물 절대 경로, 샷별 길(템플릿·AI 공급자·모델·seed), 무료 한도에 걸린 것과 대신 쓴 것, 검수 결과. 비용은 0원(Claude 사용량만 듦)이라고 적는다.

## 지킬 것

- 유료·구독 이미지 생성(ChatGPT·Codex 이미지, Gemini 이미지, 유료 API)을 쓰지 않는다. 사용자가 계정·토큰을 주지 않으면 익명으로만 부른다.
- 남의 상표·실존 인물 사진처럼 보이는 그림을 만들지 않는다. AI 그림의 사실관계(로고·글자·숫자)는 믿지 않는다.
- 산출물은 작업 폴더에만. `/tmp` 금지.
