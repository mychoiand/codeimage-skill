# codeimage — 개념 · 사용법 · 토큰이 드는 곳 · 구조

[English](concepts-and-usage.md) · **한국어**

![구조도](구조도.png)

## 1. 개념

codeimage 는 **결제 없이** 이미지를 만드는 스킬이다. 그림을 만드는 방법은 셋이다.

| 방법 | 무엇이 그리나 | 잘하는 것 | 못하는 것 |
| --- | --- | --- | --- |
| **코드 그림** | 내 컴퓨터의 Chrome 이 HTML·CSS·SVG 를 PNG 로 찍는다 | 정확한 한글, 숫자, 도식, 그래프, 일정한 디자인, 무제한·즉시 | 사진·붓질 같은 질감 |
| **무료 AI 그림** | Hugging Face 공개 Space(무료 GPU) 또는 AI Horde(자원봉사 GPU) | 사진·일러스트·분위기 | 글자(특히 한글), 숫자, 장수(익명 한도) |
| **합성** | AI 그림을 템플릿 칸에 끼우고 글자는 코드로 | 둘의 장점을 합친 썸네일·표지 | — |

핵심 원칙
1. **글자는 항상 코드로.** 무료 모델은 한글을 쓰지 못하고 영문도 틀린다. 그래서 AI 에게는 "글자 없음"을 기본으로 지시하고, 제목·숫자는 템플릿이 얹는다.
2. **AI 는 고품질 몇 장, 코드는 무제한.** Hugging Face 익명 한도는 하루 약 3회 실행이다. 가장 중요한 그림(표지 그림·배경 하나)에만 쓰고, 나머지 도식·카드는 코드로 만든다.
3. **같은 입력 → 같은 그림.** 템플릿은 결정적이고, AI 는 seed 를 적어 두면 다시 낼 수 있다.
4. **결제 0원.** ChatGPT·Codex 이미지(구독), Gemini 이미지(유료), 계정이 필요한 무료 할당은 쓰지 않는다.

## 2. 사용법

처음 한 번
```bash
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py setup        # playwright-core 설치 + 글꼴
python3 $K/codeimg.py preflight    # Node · Chrome · 글꼴 · 실제 렌더 점검
```

Claude 에게는 그냥 이렇게 말하면 된다
- "이 영상 썸네일 만들어줘 — 제목 '토큰은 글자가 아니다'"
- "DDPM 4단계를 흐름도 이미지로"
- "이 표를 막대 그래프 이미지로(1:1)"
- "쇼츠 표지 9:16, 배경은 무료 AI 그림으로"

직접 쓸 때

| 하고 싶은 것 | 명령 |
| --- | --- |
| 템플릿 한 장 | `codeimg.py render --template thumbnail --data '{"title": "…", "highlight": "…"}' --size 16:9 --out thumb.png` |
| 여러 장(세트) | `codeimg.py render spec.json` (예: `examples/demo.json`) |
| 무료 AI 그림 | `codeimg.py gen "영어 장면 묘사" --style editorial --space left --out bg.png` |
| 후보 여러 장 | `codeimg.py gen "…" --variants 2 --out bg.png` (익명 한도 안에서) |
| 직접 그리기 | `codeimg.py new scene.html` → 편집 → `codeimg.py render scene.html --out s.png` |
| 검수용 모아 보기 | `codeimg.py sheet out --out out/_sheet.png` |
| 템플릿 항목 | `codeimg.py templates` |

spec.json 한 장으로 "AI 그림 → 템플릿 합성"
```json
{"outdir": "out", "size": "16:9", "theme": {"accent": "#2563eb"},
 "shots": [
  {"id": "art", "prompt": "a glowing neural network made of paper", "style": "editorial", "model": "qwen", "seed": 7},
  {"id": "thumb", "template": "thumbnail", "data": {"title": "종이로 접은 신경망", "highlight": "신경망", "image": "@art"}}
 ]}
```
AI 샷이 먼저 만들어지고, `"@art"` 가 그 결과 파일로 바뀌어 썸네일 오른쪽 칸에 들어간다. 이미 만든 AI 그림은 다시 만들지 않는다(`--force` 로 다시).

## 3. 토큰이 드는 곳

그림을 만드는 일(Chrome 렌더, 외부 무료 GPU, 색 보정)은 **Claude 토큰을 쓰지 않는다.** 토큰은 Claude 가 읽고·쓰고·보는 데만 든다. 아래는 대략값이다(한글 1자 ≈ 0.85토큰, 영문·기호 약 3.5자 ≈ 1토큰).

| 단계 | 무엇 | 대략 토큰 | 줄이는 법 |
| --- | --- | --- | --- |
| ① 스킬 읽기 | SKILL.md | 약 1,700(입력) | 짧게 유지. 자세한 내용은 references 로 나눠 필요할 때만 |
| ① 참고 읽기 | providers.md 1,200 · templates.md 850 · freehand.md 720 | 필요할 때만 | 템플릿 항목은 `codeimg.py templates` 출력(같은 내용)으로 |
| ② 계획 쓰기 | spec.json | 300~1,000(출력) | 템플릿 쓰기 — data 만 적으면 된다 |
| ② 직접 그리기 | 장면 HTML/SVG | 장면당 2,000~6,000(출력) | 템플릿으로 되는 건 템플릿으로. 고칠 때는 Edit 로 부분만 |
| ③ 실행 보고 | render·gen 결과 줄 | 100~500(입력) | 경고(△)만 보면 된다 |
| ④ 검수 | 이미지 Read | 장당 약 1,600(1568px 기준 입력) | **모아 보기 1장**으로 9장을 한 번에(약 1,600) |
| AI 생성 | 외부 GPU | Claude 토큰 0 | 프롬프트 문자열(50~150토큰)만 명령에 들어간다 |

예: 썸네일 + 흐름도 + 막대 그래프 세트(템플릿 3장, AI 그림 1장)
- 스킬 읽기 1,700 + spec 쓰기 800 + 보고 300 + 모아 보기 검수 1,600 ≈ **약 4,400토큰**
- 같은 걸 장면마다 HTML 로 직접 그리고 낱장으로 검수하면 ≈ 1,700 + 3×4,000 + 4×1,600 ≈ **약 20,000토큰**

외부 서비스 쪽 "사용량"(토큰 아님)
- Hugging Face: 익명 무료 GPU 시간·실행 횟수(하루 약 3회). 초과하면 몇 시간 뒤 풀린다.
- AI Horde: 비용 없음. 익명은 대기 순서가 맨 뒤(붐비면 15분 이상).

## 4. 기술 구조

```
사용자 요청
   │
Claude ─ SKILL.md 읽기 → 길 고르기 → spec.json / 장면 HTML 쓰기 → codeimg.py 실행 → 모아 보기 Read 로 검수
   │
codeimg.py (내 컴퓨터)
   ├─ AI 경로:  post.build_prompt(화풍·여백·글자 없음)
   │            → hf_image.py ── HTTPS(Gradio API: /gradio_api/call/<fn> → 이벤트 스트림) ── Hugging Face 공개 Space(ZeroGPU)
   │            → (직접 고를 때) horde_image.py ── HTTPS(/api/v2/generate/async → check → status) ── AI Horde
   │            → PNG → fit_cover(비율 자르기) → grade(PIL 색 맞춤)
   ├─ 코드 경로: templates/*.html · scene.html + base.css · base.js · fonts.css
   │            → assemble({{DATA}} {{THEME}} {{W}} {{H}} 채움, "@id" → 파일 주소) → .build/*.html
   │            → render.mjs(Playwright → 시스템 Chrome 헤드리스, 글꼴 선로드 → CI.run → CI.fit) → PNG
   └─ 모아 보기: sheet(PIL) → 한 장
```

파일별 역할

| 파일 | 역할 |
| --- | --- |
| `scripts/codeimg.py` | 진입점. spec 해석, AI 샷 먼저 → 템플릿 샷, "@id" 해석, 결과 보고 |
| `scripts/render.mjs` | 작업 목록(JSON)을 받아 Chrome 한 번 띄워 여러 장 촬영. `CI.done` 신호를 기다린 뒤 찍고 경고·오류·넘침을 한 줄 JSON 으로 돌려줌 |
| `assets/base.js` | `CI.run`(글꼴 선로드 후 실행) · `CI.fit`(글자 상자 맞춤, 이분 탐색) · `CI.rand`(seed 난수) · `CI.h`/`CI.s`(요소 만들기) · 색 섞기 |
| `assets/base.css` | 색·글꼴 변수, `--u`(짧은 변의 1%) 단위, 카드·강조 스타일 |
| `assets/templates/*.html` | 8개 템플릿. 머리 주석이 data 항목 설명(= `codeimg.py templates`) |
| `scripts/hf_image.py` | 공개 Space 8곳의 입력 순서를 맞춰 호출, 결과 그림 받기, 한도 오류 해석 |
| `scripts/horde_image.py` | 익명 키(0000000000)로 요청 → 대기 → 결과 받기, RealESRGAN ×2 |
| `scripts/post.py` | 화풍 프리셋 6종 · 여백 지시 · 부정 프롬프트 · 색 맞춤 |

## 5. 한계와 다음 선택지

- 익명 Hugging Face 는 하루 약 3회 실행이 한계다. 무료 계정 토큰(결제 정보 없음)을 만들면 하루 GPU 약 5분으로 늘어난다 — 원하면 `HF_TOKEN` 환경 변수나 `~/.config/codeimage/api.config` 의 `Huggingface token:` 줄로 준다.
- AI Horde 는 장수 제한이 없지만 익명이라 매우 느리고(실측 약 20분) 안전 필터 오탐이 있으며 품질은 SDXL 급이다 — 직접 고를 때만 쓴다.
- Cloudflare Workers AI 는 무료 계정(카드 없음)으로 매일 FLUX.1 schnell 수백 장을 준다 — 계정을 만들면 공급자로 붙일 수 있다.
- 무료 AI 모델 중 일부(FLUX.2 dev·Krea-2 등)는 비상업 라이선스다. 상업적으로 쓸 그림은 모델 라이선스를 먼저 확인한다.
