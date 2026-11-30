# CHANGELOG

[English](CHANGELOG.md) · **한국어**

## 2026-12-01 — 점검
- 문서 경로를 도구와 무관한 `~/codeimage-skill/scripts` 로 통일(README·개념 문서). `gl-core.js` 를 SKILL.md·구조 표에 studio 연동과 함께 적고, AI 보조 스크립트 설명을 '선택 사항 AI' 로.

## 2026-11-30 — 움직이는 미리보기
- README: 셰이더 6종과 영상 속 3D 장면의 움직이는 WebP, 41초 데모 MP4(`docs/samples/`). studio 스킬의 GL 레이어로 렌더했다.

## 2026-11-30 — 이미지와 영상이 같이 쓰는 GPU 코어
- `assets/gl-core.js`(새 파일, `window.CIGL`): 셰이더 프리셋과 three.js 도구를 `fx.js` 에서 의존성 없는 파일 하나로 뺐다. `CI.shader`·`CI.three` 는 같은 API 로 이 파일을 부르고, 정지 그림은 예전과 픽셀까지 같다(샘플 6장으로 확인).
- 셰이더가 시간을 받는다(`u_time`, GLSL 의 `T`, `speed`): 그러데이션 덩어리가 떠다니고, 오로라 커튼이 흔들리고, 실크 주름이 흐르고, 성운·리퀴드가 흐르고, 등고선이 흘러간다. 시간 0 이면 같은 정지 그림.
- studio 스킬의 영상 엔진이 이 코어로 움직이는 셰이더 배경과 3D(`GL.background`, `GL.three`)를 쓰고, `codeimage` 를 이미지 공급자로 쓴다.
- 고침: `render --template` 가 중간 파일을 `.build/<템플릿>.html` 로 만들어, 같은 폴더에 동시에 렌더하면 서로 덮어썼다(다른 데이터·크기). 이제 출력 파일 이름을 따른다.

## 2026-11-29 — 어느 에이전트·어느 OS 에서나
- Claude Code 밖에서도: 설치 스크립트가 Claude Code·Codex 에 더해 Antigravity / Gemini(`~/.gemini/config/skills/codeimage`)도 연결한다. `AGENTS.md`·`GEMINI.md` 가 다른 에이전트를 `SKILL.md` 로 안내하고, `SKILL.md` 는 도구와 무관한 경로(`~/codeimage-skill/scripts`)를 쓴다.
- Windows: `install.ps1`(정션 연결, 백업 브랜치를 남기는 갱신, 진짜 Python 확인, 창을 닫지 않고 멈춤). Chrome·Node·`npm.cmd` 를 Windows 경로에서 찾고, 다운로드는 curl 대신 Python, 파일·콘솔 출력은 UTF-8, 모아 보기 글꼴은 맑은 고딕으로 대신하며, GPU 가 없으면 소프트웨어 WebGL 로 그린다.
- bash 전용이던 셀프 테스트를 `codeimg.py selftest` 로 옮겼다(`selftest.sh` 는 껍데기).
- 글꼴은 굵기마다 TTF 한 파일로 받는다.
- 인수인계 가이드: `docs/handover-agents.ko.md`(같은 OS 에서 Gemini·ChatGPT 로), `docs/handover-windows.ko.md`(영어 짝 포함).

## 2026-11-29 — 샘플
- 코드로 그린 샘플 여섯 장(오로라 썸네일, 3D GPU 표지, 목업 + 손그림, 성운 숫자 카드, 실크 인용, 리퀴드 썸네일): README 갤러리, 미리보기 `docs/samples/`, 다시 만들 수 있는 spec·장면 `examples/samples/`.
- `render` 가 코드 샷을 의존 순서대로 찍는다. 같은 spec 안에서 `plate` 를 다른 샷의 `"@id"` 배경으로 쓸 수 있다.
- `quote` 에 `shade`(배경 그림 위 덮개 농도) 추가.

## 2026-11-29 — 코드 우선, HTML/SVG 너머로
- 기본은 코드로 그리기이고 AI 그림은 선택 사항이 됐다. `render` 는 `--ai` 가 없으면 spec 의 `prompt` 샷을 건너뛴다(이미 있는 파일은 그대로 쓰고 아무것도 부르지 않는다). 없는 그림을 가리키는 `@id` 는 그림 없이 렌더한다.
- 새 `assets/fx.js`(base.js 가 불러옴): WebGL2 셰이더 배경(`CI.shader`: gradient · aurora · silk · nebula · liquid · topo, 또는 직접 쓴 GLSL), 로컬 설치한 three.js 로 진짜 3D(`CI.three`: 둥근 상자·구·원기둥·외곽선 돌출, 부드러운 그림자, 스튜디오 반사, 광택·금속·발광 재질, `toScreen` 라벨), SVG 필터 질감(`CI.texture`: 종이·린넨·콘크리트·노이즈·구름·대리석), Canvas 효과(`CI.bokeh` · `stars` · `rays` · `spot`), CSS 3D 기기 목업(`CI.mockup`: 브라우저·휴대폰·노트북·카드), 손그림 선(`CI.sketch`).
- `plate` 에 셰이더 스타일 6종과 `texture`, `thumbnail` 에 `background`(셰이더)와 `texture` 추가.
- 예시 `three_scene.html`(3D)·`fx_scene.html`(목업 + 손그림). 비교 기준 세트의 배경은 코드로 그린 3D 책상(`bench/background.html`)으로 바꿨다.
- `setup` 이 three.js 를 설치하고, `preflight` 가 three.js·WebGL 을 점검하며, 셀프 테스트는 13장을 찍는다.
- 문서를 코드 우선으로 다시 썼다(SKILL·README·개념·직접 그리기 요령). 공급자 문서는 선택 사항으로 표시.
- `install.sh` 가 기록을 고치기 전에 설치한 사본도 갱신한다. 빨리 감기가 안 되고 로컬 수정이 없으면 이전 커밋을 `backup-…` 브랜치에 남기고 최신본으로 옮긴다. 로컬 수정이 있으면 건드리지 않고 멈춘다.

## 2026-11-29 — 품질 고도화
- 내 컴퓨터 누끼(`cutout`, onnxruntime 의 ISNet, 한도 없음)와 `enhance`(확대 + 선명도), `setup --cutout`.
- 썸네일: 배치 `split` · `bold` · `center` · `poster`, 제목 효과(`shadow` · `outline` · `marker`), 누끼 `subject`, 색깔 토큰 `chips`, `sticker`, 은은한 빛·종이 질감.
- `base.js`/`base.css` 부품: 질감, 칩, 스티커, 말풍선, 곡선 화살표, 피사체 그림, 등각 부품(책상·서버·노트북·컵·화분·사람·상자). 예시 `examples/iso_scene.html`.
- 흐름도: 단계 글자를 더 크고 굵게, 수식은 한 줄로.
- 프롬프트 감독: 항목별 프롬프트와 모델 자동 선택(`model: auto`, `purpose`).
- 그림 창고(`bank add|list|fill`, `bank:` / `bankcut:` 참조)와 시작용 대기열.
- 비교 기준 세트 `bench/`(Codex 참조 그림, `codeimg.py bench`).
- 고침: `CI.h` 스타일의 CSS 변수, 모아 보기에 JPG/WebP 포함.
- 명령 출력과 템플릿 항목 설명을 모두 영어로.

## 2026-11-29 — MIT 라이선스
- `LICENSE`(MIT) 추가, README 라이선스 절 정리(글꼴 SIL OFL·AI 모델 라이선스 구분).

## 2026-11-29 — 설치 스크립트
- `install.sh`: 내려받기(또는 갱신) → `~/.claude/skills/codeimage`·`~/.codex/skills/codeimage-skill` 연결 → `codeimg.py setup`·`preflight`.

## 2026-11-29 — 처음 만듦
- 코드 그림: HTML·CSS·SVG 장면 → 헤드리스 Chrome PNG(`render.mjs`), 8개 템플릿(thumbnail·plate·flow·bars·compare·stat·quote·list), 직접 그리기 틀(`new`), 모아 보기(`sheet`).
- 글자 맞춤(`CI.fit`): 실제 글자 범위로 재고 글자 크기 15% 까지 여유. 크기를 재기 전에 선언된 글꼴을 모두 먼저 불러 측정값이 비는 문제를 막음.
- 무료 AI 그림: Hugging Face 공개 Space 8개 모델(krea2·flux2-klein·flux2·minimax·qwen·qwen-fast·krea·flux)이 기본, AI Horde 익명(+RealESRGAN ×2)은 직접 고를 때만 — 실측 약 20분 대기 후 안전 필터 오탐이라 자동 대체에서 뺌(`auto` 를 고르면 넘어감).
- 품질 보조: 스타일 프리셋 6종·여백 지시·글자 금지 기본값·후보 여러 장(`variants`)·색 맞춤(`grade`).
- 조사 후 제외: Pollinations(결제 요구), Gemini·ChatGPT 이미지(유료·구독), Cloudflare·HF 토큰(계정 필요 — 사용자가 계정 없이를 선택), 로컬 생성(인텔 CPU·디스크 부족).
