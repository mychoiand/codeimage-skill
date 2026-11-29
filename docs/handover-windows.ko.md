# Windows 인수인계 가이드

[English](handover-windows.md) · **한국어**

macOS 에서 쓰던 codeimage 를 Windows 10/11 에서 쓰기 위한 안내. 결론부터: **그림을 그리는 부분(템플릿·셰이더·3D·질감·목업)은 OS 와 무관**하고, 설치·실행 스크립트만 Windows 용 길이 따로 있다.

## 1. 무엇이 같고 무엇이 다른가 (OS 의존성 점검 결과)

| 부분 | Windows 에서 | 비고 |
| --- | --- | --- |
| 장면 그리기 `assets/base.js` · `fx.js` · 템플릿 | 그대로 | 브라우저(Chrome) 안에서 돈다. WebGL 은 Windows 에서 Direct3D 로 동작 |
| three.js 3D | 그대로 | `scripts/node_modules` 안의 로컬 사본 |
| 렌더러 `render.mjs` (playwright-core) | 그대로 | 시스템 Chrome 을 찾아 쓴다 |
| `codeimg.py` 명령 전체 | 그대로 | Chrome·Node·npm(`npm.cmd`) 위치를 Windows 경로에서도 찾는다 |
| 글꼴·배경 제거 모델 다운로드 | 그대로 | Python 으로 받는다(curl 불필요) |
| 한글 파일·콘솔 출력 | 그대로 | 파일은 UTF-8 로 읽고 쓰며, 콘솔 출력도 UTF-8 로 맞춘다 |
| 모아 보기(`sheet`) 글꼴 | 맑은 고딕 | Pretendard 가 없으면 `C:\Windows\Fonts\malgun.ttf` |
| 설치 | **`install.ps1`** | `install.sh` 는 macOS·Linux 용 |
| 셀프 테스트 | **`python codeimg.py selftest`** | `selftest.sh` 는 같은 명령을 부르는 bash 껍데기 |
| 스킬 폴더 연결 | 디렉터리 정션(junction) | 관리자 권한·개발자 모드가 필요 없다 |
| GPU 없는 PC·원격 데스크톱·VM | 동작(느림) | Chrome 이 소프트웨어 WebGL(SwiftShader)로 대신 그린다 |

## 2. 준비물

PowerShell 에서(이미 있으면 건너뛴다):

```powershell
winget install Git.Git
winget install OpenJS.NodeJS.LTS
winget install Python.Python.3.12
winget install Google.Chrome
```

설치 후 PowerShell 창을 새로 연다(PATH 반영).

## 3. 설치

한 줄 설치:

```powershell
irm https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.ps1 | iex
```

하는 일: `%USERPROFILE%\codeimage-skill` 로 내려받기(있으면 갱신) → 스킬 폴더 연결 → playwright-core·three.js·글꼴 설치 → 점검.

| 연결 위치 | 대상 도구 |
| --- | --- |
| `%USERPROFILE%\.claude\skills\codeimage` | Claude Code |
| `%USERPROFILE%\.codex\skills\codeimage-skill` | Codex (`.codex` 폴더가 있을 때) |
| `%USERPROFILE%\.gemini\config\skills\codeimage` | Antigravity / Gemini (`.gemini` 폴더가 있을 때) |

스크립트 실행이 막히면(실행 정책) 그 창에서만 허용하고 다시 실행한다:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

선택: 배경 제거(약 170MB)

```powershell
python $HOME\codeimage-skill\scripts\codeimg.py setup --cutout
```

## 4. 확인

```powershell
python $HOME\codeimage-skill\scripts\codeimg.py preflight     # 모든 줄 ✓, 마지막 Ready
python $HOME\codeimage-skill\scripts\codeimg.py selftest      # 13 renders · 0 warnings
```

## 5. 명령이 달라지는 곳

| macOS | Windows (PowerShell) |
| --- | --- |
| `python3` | `python` (또는 `py`) |
| `K=~/codeimage-skill/scripts` | `$K="$HOME\codeimage-skill\scripts"` |
| `python3 $K/codeimg.py render spec.json` | `python $K\codeimg.py render spec.json` |
| `export CODEIMG_CHROME_PATH=…` | `$env:CODEIMG_CHROME_PATH="…"` |
| `scripts/selftest.sh` | `python $K\codeimg.py selftest` |

spec.json·장면 HTML 안의 경로는 그대로 `/` 를 써도 된다.

## 6. Mac 에서 옮겨 올 것

| 무엇 | 옮기나 | 방법 |
| --- | --- | --- |
| 스킬 본체 | 아니오 | 설치 스크립트가 GitHub 에서 받는다 |
| 내 작업물(spec.json, scenes/*.html, 넣을 사진) | 예 | 폴더째 복사. 상대 경로라 그대로 동작 |
| 글꼴 캐시 `~/.cache/studio/fonts` (44MB) | 아니오 | 처음 setup 때 다시 받는다 |
| 배경 제거 모델 `~/.cache/codeimage/models` (170MB) | 선택 | 복사하면 다운로드를 건너뛴다(`%USERPROFILE%\.cache\codeimage\models`) |
| 이미지 저장소 `~/.cache/codeimage/bank` | 선택 | 선택 사항 AI 그림을 모아 둔 곳. 쓰면 같은 위치로 복사 |

## 7. 문제 해결

| 증상 | 조치 |
| --- | --- |
| `✗ Chrome` | Chrome 설치, 또는 `$env:CODEIMG_CHROME_PATH="C:\…\chrome.exe"` |
| `✗ WebGL` | 그래픽 드라이버 갱신. 원격 데스크톱·VM 은 소프트웨어 WebGL 로 느리게라도 동작해야 한다 |
| `npm install failed` | Node LTS 재설치 후 새 창에서 `python …\codeimg.py setup` |
| 한글이 `?` 로 보임 | 새 PowerShell 창에서 다시. 계속되면 `$env:PYTHONIOENCODING="utf-8"` |
| `git clone` 경로가 너무 김 | `git config --global core.longpaths true` |
| 정션 생성 실패 | 그 위치에 같은 이름의 진짜 폴더가 있으면 지우거나 옮긴 뒤 다시 설치 |

## 8. 검증 상태

- macOS 에서 확인: Windows 경로 탐색 코드, curl 없는 다운로드(새 홈 폴더에 글꼴 9개), ASCII 콘솔에서의 출력, 셀프 테스트 13장.
- **아직 Windows 실기에서 돌려 보지 않았다.** 처음 설치할 때 `preflight` 와 `selftest` 결과를 확인하고, 실패하면 그 출력과 함께 알려 주면 고친다.
