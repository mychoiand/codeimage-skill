# codeimage-skill

[English](README.md) · **한국어**

**코드로 이미지를 그리는** 스킬. 에이전트가 장면을 코드로 쓰고, 내 컴퓨터의 헤드리스 Chrome(playwright-core)이 PNG 로 찍는다. 외부 서비스·계정·이미지 모델이 필요 없고, 한글은 언제나 정확하다.

처음에는 Claude Code 용으로 만들었지만, 셸 명령을 실행할 수 있는 에이전트라면 **Claude Code·Codex(ChatGPT)·Antigravity(Gemini)**·Gemini CLI·Cursor 어디서나, **macOS·Linux·Windows** 에서 동작한다. 다른 도구나 OS 로 옮길 때: [에이전트 인수인계](docs/handover-agents.ko.md) · [Windows 인수인계](docs/handover-windows.ko.md).

- **템플릿**: 썸네일·흐름도·막대 그래프·비교·숫자 카드·인용·목록·배경 8개. 배치·제목 효과·칩·스티커 포함.
- **HTML·CSS·SVG 너머**: 같은 브라우저로 GPU 셰이더 배경(WebGL: 그러데이션·오로라·실크·성운·리퀴드·등고선), 부드러운 그림자와 반사가 있는 **진짜 3D**(three.js, 로컬 설치), Canvas 빛 효과(보케·별·빛줄기), SVG 필터 질감(종이·린넨·콘크리트·대리석·구름), CSS 3D 기기 목업(브라우저·휴대폰·노트북), 손그림 선까지 그린다.
- **직접 그리기**: 그 밖의 장면은 빈 틀에서. 도우미는 `assets/base.js`·`assets/fx.js` 에 있다.
- **로컬 마무리**: 배경 제거(ISNet), 확대, 모아 보기, 비교 기준 세트.
- **선택 사항 AI**: 원할 때만 Hugging Face 공개 Space 로 AI 그림(`gen`, 또는 `render --ai`).

## 샘플

여섯 장 모두 이 컴퓨터에서 코드로만 그렸다(이미지 모델 없음). 다시 만들려면 `codeimg.py render examples/samples/spec.json`.

| | |
| --- | --- |
| ![오로라 썸네일](docs/samples/1_aurora_thumb.jpg) **썸네일 + 오로라 셰이더** — `thumbnail` · `background: aurora` · 칩 · 스티커 | ![3D GPU 표지](docs/samples/2_gpu_3d.jpg) **진짜 3D** — `CI.three`(등각 카메라, 금속 방열판, 빛나는 팬) + 3D 위치에 고정한 HTML 라벨 |
| ![목업과 손그림](docs/samples/3_todo_mockup.jpg) **목업 + 손그림** — HTML 로 그린 브라우저·휴대폰 화면, `CI.mockup`, `CI.sketch` 화살표, 종이 질감, 보케 | ![실크 인용](docs/samples/5_silk_quote.jpg) **실크 셰이더 위 인용** — `plate` `silk` → `quote` 의 `shade` |
| ![리퀴드 썸네일](docs/samples/6_liquid_thumb.jpg) **액체 금속 셰이더** — `thumbnail` · `background: liquid` · 노이즈 질감 | <img src="docs/samples/4_nebula_stat.jpg" width="240" alt="성운 숫자 카드"> **성운 위 9:16 숫자 카드** — `plate` `nebula` → `stat` |

## 움직이는 버전 — 같은 셰이더를 영상으로

셰이더 배경이 시간을 받아서, studio 스킬의 영상 엔진이 움직이는 배경으로 재생하고 3D 장면을 돌린다(`GL.background`, `GL.three` — 같은 코어 `assets/gl-core.js` 라 같은 seed 면 이미지와 영상이 같은 그림).

![움직이는 셰이더 배경 6종](docs/samples/shaders_animated.webp)

![영상 속 진짜 3D](docs/samples/gl_three.webp)

[▶ 41초 데모 영상(MP4, 1280×720)](docs/samples/codeimage_studio_demo.mp4) — 셰이더 6종, three.js 장면, `codeimage` 공급자로 만든 정지 컷까지 모두 코드로 그렸다.

## 설치

한 줄 설치(내려받기 → 스킬 폴더 연결 → 의존성·글꼴 → 점검):

```bash
curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
```

Windows(PowerShell) — 자세한 것은 [Windows 가이드](docs/handover-windows.ko.md):

```powershell
irm https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.ps1 | iex
```

직접 설치:

```bash
git clone https://github.com/mychoiand/codeimage-skill ~/codeimage-skill
ln -s ~/codeimage-skill ~/.claude/skills/codeimage
ln -s ~/codeimage-skill ~/.codex/skills/codeimage-skill        # Codex 도 쓸 때
python3 ~/.claude/skills/codeimage/scripts/codeimg.py setup      # playwright-core·three.js 설치 + 글꼴
python3 ~/.claude/skills/codeimage/scripts/codeimg.py preflight
```

필요한 것: macOS·Linux·Windows · Python 3.9+ · Pillow · Node 18+ · Google Chrome(WebGL 켜짐, 기본값). 글꼴(Pretendard·Noto Serif KR·Black Han Sans·Anton·JetBrains Mono, 모두 SIL OFL)은 studio 스킬과 같은 캐시(`~/.cache/studio/fonts`)를 쓰고, 없으면 내려받는다.

## 빠른 예

```bash
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py render --template thumbnail --data '{"title": "토큰은 글자가 아니다", "highlight": "글자", "background": "aurora"}' --theme '{"mode": "dark"}' --out thumb.png
python3 $K/codeimg.py render --template plate --data '{"style": "silk", "texture": "paper"}' --out bg.png
python3 $K/codeimg.py render ~/codeimage-skill/examples/three_scene.html --size 16:9 --out scene3d.png
```

## 구성

| 파일 | 하는 일 |
| --- | --- |
| `SKILL.md` · `SKILL.ko.md` | Claude 가 읽는 사용 규칙(영어 원본 · 한국어 번역) |
| `scripts/codeimg.py` | 명령 진입점: preflight · setup · templates · new · render · sheet · cutout · enhance · bench (+ 선택 사항 gen · bank) |
| `scripts/render.mjs` | HTML → PNG (시스템 Chrome) |
| `scripts/hf_image.py` | 선택 사항 AI: Hugging Face 공개 Space(Gradio API) |
| `scripts/horde_image.py` | 선택 사항 AI: AI Horde 익명 호출 |
| `scripts/post.py` | 선택 사항 AI: 프롬프트 구성 · 화풍 프리셋 · 색 맞춤 |
| `scripts/cutout.py` | 내 컴퓨터 배경 제거(ISNet, onnxruntime) · 확대 + 선명도 |
| `assets/base.css` · `assets/base.js` | 장면 공통 스타일·도우미(`CI.fit` 글자 맞춤, 부품) |
| `assets/fx.js` | 셰이더 · 3D(three.js) · 질감 · Canvas 효과 · 목업 · 손그림 선 |
| `assets/gl-core.js` | GPU 공용 코어(시간을 받는 셰이더, three.js 도구) — studio 스킬의 영상 엔진도 움직이는 배경·3D 에 쓴다 |
| `assets/templates/*.html` | 8개 템플릿 |
| `references/` | 템플릿 항목 · 공급자 비교 · 직접 그리기 요령(영어 · `.ko.md` 한국어) |
| `bench/` | 고정 비교 시험지 + 참조 그림(`codeimg.py bench`) |
| `install.sh` · `install.ps1` | 한 줄 설치(macOS·Linux / Windows) |
| `AGENTS.md` · `GEMINI.md` | Codex·Antigravity·Gemini CLI·Cursor 등 다른 에이전트용 안내 |
| `docs/handover-agents.ko.md` · `docs/handover-windows.ko.md` | Gemini·ChatGPT(Codex)로 옮기기 · Windows 로 옮기기 |
| `examples/samples/` · `docs/samples/` | 위 샘플 여섯 장: spec·장면 파일과 JPG 미리보기, 움직이는 미리보기(WebP)와 데모 영상(MP4) |
| `examples/` | `three_scene.html`(3D) · `fx_scene.html`(목업·손그림) · `iso_scene.html`(SVG 등각) · `gallery.json` · `demo.json`(선택 사항 AI 샷 포함) · `bank_queue.json` |
| `docs/concepts-and-usage.ko.md` | 개념 · 사용법 · 토큰이 드는 곳 · 구조도 |

## 점검

```bash
python3 scripts/codeimg.py selftest        # 13장(약 45초): 템플릿·셰이더 배경·3D·목업/손그림, 외부 호출 없음(모든 OS)
python3 scripts/codeimg.py selftest --ai   # + 선택 사항 AI Horde 한 장(수 분)
```

## 라이선스·주의

코드는 [MIT 라이선스](LICENSE). 글꼴(Pretendard·Noto Serif KR·Black Han Sans·Anton·JetBrains Mono)은 저장소에 들어 있지 않고 설치 때 내려받으며 각각 SIL OFL 을 따른다. three.js 는 MIT. 선택 사항 AI 그림은 각 모델 라이선스(FLUX.2 dev·Krea-2 등 비상업 조건 포함)를 따르고, 프롬프트가 공개 서비스로 가므로 개인 정보를 넣지 않는다.
