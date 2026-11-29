# CHANGELOG

[English](CHANGELOG.md) · **한국어**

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
