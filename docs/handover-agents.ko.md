# 다른 AI 도구로 옮기기 — Gemini(Antigravity)·ChatGPT(Codex) 인수인계 가이드

[English](handover-agents.md) · **한국어**

codeimage 는 처음에 Claude Code 용으로 만들었지만 **특정 AI 에 묶인 부분이 없다**. 스킬은 `SKILL.md`(사용 규칙) + `scripts/`(실행 명령) 묶음이고, 그림은 내 컴퓨터의 Chrome 이 그린다. 셸 명령을 실행할 수 있는 에이전트라면 어디서든 같은 결과가 나온다. 이 문서는 같은 컴퓨터(macOS)에서 Gemini·ChatGPT 쪽으로 옮길 때의 안내다(Windows 는 [Windows 가이드](handover-windows.ko.md)).

## 1. 도구별 위치와 상태

| 도구 | 스킬을 읽는 곳 | 설치 스크립트가 연결 | 상태 |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/codeimage` | 예 | 사용 중·확인됨 |
| **Codex** (ChatGPT 계정) — CLI·앱 | `~/.codex/skills/codeimage-skill` | 예(`~/.codex` 가 있을 때) | 연결됨. 같은 `SKILL.md` 형식 |
| ChatGPT 대화창(웹·데스크톱) | — | — | 내 컴퓨터에서 명령을 실행할 수 없다 → **Codex 로 쓴다** |
| **Antigravity** (Google, Gemini) — IDE·`agy` CLI | `~/.gemini/config/skills/codeimage` | 예(`~/.gemini` 가 있을 때) | 연결됨. 같은 `SKILL.md` 형식(이름·설명 머리말) |
| Gemini CLI | `GEMINI.md` (저장소 루트, 또는 `~/.gemini/GEMINI.md`) | 저장소에 `GEMINI.md` 포함 | 아래 3절의 한 줄 추가 |
| 그 밖의 에이전트(Cursor 등) | `AGENTS.md` | 저장소에 `AGENTS.md` 포함 | `SKILL.md` 를 따르라고 안내 |

어느 도구든 실제 실행 파일은 하나다: `~/codeimage-skill/scripts/codeimg.py`.

## 2. 옮기는 순서 (같은 Mac)

1. 설치 스크립트를 한 번 더 실행해 새 도구의 스킬 폴더를 연결한다.
   ```bash
   curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
   ```
   `✓ Codex: …`, `✓ Antigravity / Gemini: …` 줄이 나오면 연결된 것이다.
2. 점검 — 어느 도구에서 쓰든 같다.
   ```bash
   python3 ~/codeimage-skill/scripts/codeimg.py preflight
   ```
3. 새 도구를 열고 아래 4절의 인수인계 문장을 첫 메시지로 붙여 넣는다.
4. 첫 요청으로 확인한다: "codeimage 스킬로 오로라 배경 썸네일 하나 만들어 줘 — 제목 '테스트'".

### 도구별 확인 명령 (각 도구 계정의 사용량이 든다)

```bash
codex exec "사용 가능한 스킬 이름만 나열해 줘"              # Codex — codeimage-skill 이 보여야 한다
~/.gemini/bin/agy -p "사용 가능한 스킬 이름만 나열해 줘"      # Antigravity CLI — codeimage 가 보여야 한다
```

## 3. Gemini CLI 를 쓸 때

Gemini CLI 는 `GEMINI.md` 를 읽는다. 어느 폴더에서든 쓰려면 전역 파일에 한 줄을 넣는다.

```bash
echo '- 이미지를 만들 때는 ~/codeimage-skill/SKILL.md 를 읽고 그대로 따른다(codeimage 스킬, 코드로 그리기).' >> ~/.gemini/GEMINI.md
```

## 4. 새 도구에 붙여 넣을 인수인계 문장

```text
이 컴퓨터에는 codeimage 이미지 스킬이 설치되어 있다. 위치: ~/codeimage-skill (사용 규칙: SKILL.md, 한국어: SKILL.ko.md).
이미지를 만들 때는 SKILL.md 를 먼저 읽고 그대로 따른다. 핵심 규칙:
1. 기본은 코드로 그린다. 장면을 HTML·CSS·SVG, GPU 셰이더(CI.shader), three.js 3D(CI.three), 질감(CI.texture), 목업(CI.mockup), 손그림(CI.sketch)으로 쓰고 python3 ~/codeimage-skill/scripts/codeimg.py render 로 PNG 를 만든다.
2. 글자(특히 한글)는 항상 코드로 얹는다. 그림 속에 글자를 생성하지 않는다.
3. AI 이미지 서비스는 내가 "AI 그림"을 원한다고 할 때만 쓴다(gen, render --ai). 유료·구독 이미지 생성은 쓰지 않는다.
4. 처음에는 codeimg.py preflight 로 점검한다. 결과는 codeimg.py sheet 로 모아 보기 한 장을 만들어 직접 열어 보고, 글자 넘침(△)·실패(✗)를 0 으로 만든 뒤 보고한다.
5. 결과물은 작업 폴더에 둔다(/tmp 금지). 보고할 때는 파일 절대 경로와 샷별 방법(템플릿·셰이더·3D·목업·직접 그리기)을 적는다.
6. 스킬을 고치면 python3 ~/codeimage-skill/scripts/codeimg.py selftest 가 0 warnings 로 끝나야 하고, 문서(README·CHANGELOG·references)도 같이 고친다.
```

## 5. 알아 둘 것

- **결과는 도구와 무관하다.** 그림은 Chrome 이 그리므로 Claude·Codex·Gemini 어느 쪽이 코드를 써도 같은 템플릿·같은 데이터면 같은 PNG 가 나온다. 차이는 각 AI 가 장면 코드를 얼마나 잘 쓰느냐뿐이다.
- **사용량은 각 도구 계정에서** 든다(코드를 쓰고 결과를 보는 몫). 그림을 그리는 일 자체는 무료로 내 컴퓨터에서 돈다.
- **명령 승인**: Codex·Antigravity 는 터미널 명령마다 승인을 묻는 모드가 있다. `codeimg.py render` 가 Chrome 을 띄우므로, 샌드박스가 막으면 그 명령을 허용하거나 작업 폴더 쓰기를 허용하는 모드로 실행한다.
- **이미지 보기**: 검수는 모아 보기 PNG 를 에이전트가 직접 열어 보는 단계다. 이미지를 읽지 못하는 도구라면 사용자가 `out/_sheet.png` 를 열어 확인한다.
- **codex-imagegen 스킬과 헷갈리지 않기**: `~/.claude/skills/codex-imagegen` 은 ChatGPT 플랜 사용량으로 그리는 별도 스킬이다. codeimage 와는 다르다.

## 6. 검증 상태

- 확인됨: 같은 `SKILL.md` 형식을 Codex·Antigravity 가 읽는다는 점(Antigravity 내장 안내서 기준), 설치 스크립트의 연결, 이 Mac 의 `preflight`·`selftest`.
- 아직 안 함: Codex·Antigravity 안에서 실제로 이미지 한 장을 만드는 시험(각 계정 사용량이 들어 실행하지 않았다). 2절의 확인 명령과 첫 요청으로 확인한다.
