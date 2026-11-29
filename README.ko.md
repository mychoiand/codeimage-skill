# codeimage-skill

[English](README.md) · **한국어**

결제 없이 이미지를 만드는 Claude Code / Codex 스킬.

- **코드 그림**: 장면을 HTML·CSS·SVG 로 그리고 헤드리스 Chrome(playwright-core)으로 PNG 를 찍는다. 썸네일·흐름도·막대 그래프·비교·숫자 카드·인용·목록·추상 배경 8개 템플릿 + 직접 그리기.
- **무료 AI 그림**: Hugging Face 공개 Space(Krea-2·FLUX.2·MiniMax-H3·Qwen-Image, 익명 무료 GPU, 하루 약 3회). 직접 고르면 AI Horde(자원봉사 GPU, 매우 느림). 계정·키·결제 없음.
- **합성**: AI 그림(또는 내 컴퓨터에서 오린 피사체)을 템플릿에 끼우고 제목·숫자는 코드로 얹는다(무료 모델은 한글을 못 쓴다).
- **품질 도구**: 썸네일 배치 4종, 제목 효과, 토큰 칩, 스티커, 종이 질감, 등각 부품, 프롬프트 감독·모델 자동 선택, 하루 한도를 메우는 그림 창고, 내 컴퓨터 확대, Codex 참조와의 비교 기준 세트.

## 설치

한 줄 설치(내려받기 → 스킬 폴더 연결 → 의존성·글꼴 → 점검):

```bash
curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
```

직접 설치:

```bash
git clone https://github.com/mychoiand/codeimage-skill ~/codeimage-skill
ln -s ~/codeimage-skill ~/.claude/skills/codeimage
ln -s ~/codeimage-skill ~/.codex/skills/codeimage-skill        # Codex 도 쓸 때
python3 ~/.claude/skills/codeimage/scripts/codeimg.py setup      # playwright-core 설치 + 글꼴
python3 ~/.claude/skills/codeimage/scripts/codeimg.py preflight
```

필요한 것: Python 3.9+ · Pillow · Node 18+ · Google Chrome. 글꼴(Pretendard·Noto Serif KR·Black Han Sans·Anton·JetBrains Mono, 모두 SIL OFL)은 studio 스킬과 같은 캐시(`~/.cache/studio/fonts`)를 쓰고, 없으면 내려받는다.

## 빠른 예

```bash
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py render --template thumbnail --data '{"title": "토큰은 글자가 아니다", "highlight": "글자"}' --out thumb.png
python3 $K/codeimg.py gen "a cozy desk at night, laptop with charts" --style photo --space left --out bg.png
python3 $K/codeimg.py render examples/demo.json
```

## 구성

| 파일 | 하는 일 |
| --- | --- |
| `SKILL.md` · `SKILL.ko.md` | Claude 가 읽는 사용 규칙(영어 원본 · 한국어 번역) |
| `scripts/codeimg.py` | 명령 진입점: preflight · setup · templates · new · render · gen · sheet · cutout · enhance · bank · bench |
| `scripts/render.mjs` | HTML → PNG (시스템 Chrome) |
| `scripts/hf_image.py` | Hugging Face 공개 Space(Gradio API) 호출 |
| `scripts/horde_image.py` | AI Horde 익명 호출 + 무료 확대 |
| `scripts/post.py` | 프롬프트 감독(항목별 프롬프트·모델 고르기) · 화풍 프리셋 · 색 맞춤 |
| `scripts/cutout.py` | 내 컴퓨터 배경 제거(ISNet, onnxruntime) · 확대 + 선명도 |
| `assets/base.css` · `assets/base.js` | 장면 공통 스타일·도우미(`CI.fit` 글자 맞춤 등) |
| `assets/templates/*.html` | 8개 템플릿 |
| `references/` | 템플릿 항목 · 공급자 비교 · 직접 그리기 요령(영어 · `.ko.md` 한국어) |
| `bench/` | 고정 비교 시험지 + 참조 그림(`codeimg.py bench`) |
| `examples/` | `demo.json` · `gallery.json` · `iso_scene.html`(등각 부품) · `bank_queue.json`(그림 창고 대기열) |
| `docs/concepts-and-usage.ko.md` | 개념 · 사용법 · 토큰이 드는 곳 · 구조도 |

## 점검

```bash
scripts/selftest.sh          # 템플릿 9장(약 30초), AI 는 부르지 않음
scripts/selftest.sh --ai     # + AI Horde 한 장(수 분)
```

## 라이선스·주의

코드는 [MIT 라이선스](LICENSE). 글꼴(Pretendard·Noto Serif KR·Black Han Sans·Anton·JetBrains Mono)은 저장소에 들어 있지 않고 설치 때 내려받으며 각각 SIL OFL 을 따른다. 무료 AI 그림의 사용 조건은 각 모델 라이선스(FLUX.2 dev·Krea-2 등 비상업 조건이 있는 것 포함)를 따른다 — 상업적으로 쓰려면 모델 라이선스를 먼저 확인한다. 프롬프트는 공개 서비스로 전송되므로 개인 정보를 넣지 않는다.
