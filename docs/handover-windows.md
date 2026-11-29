# Windows handover guide

**English** · [한국어](handover-windows.ko.md)

How to move codeimage from macOS to Windows 10/11. In short: **the drawing (templates, shaders, 3D, textures, mockups) does not depend on the OS**; only installing and running have a Windows path of their own.

## 1. What stays the same, what differs (OS dependency check)

| Part | On Windows | Notes |
| --- | --- | --- |
| Scene drawing `assets/base.js` · `fx.js` · templates | unchanged | runs inside Chrome; WebGL uses Direct3D on Windows |
| three.js 3D | unchanged | local copy in `scripts/node_modules` |
| Renderer `render.mjs` (playwright-core) | unchanged | finds the system Chrome |
| All `codeimg.py` commands | unchanged | Chrome, Node and npm (`npm.cmd`) are also found at Windows locations |
| Font and cut-out model downloads | unchanged | downloaded with Python (no curl needed) |
| Korean files and console output | unchanged | files are read and written as UTF-8; console output is set to UTF-8 |
| Contact-sheet (`sheet`) labels | Malgun Gothic | `C:\Windows\Fonts\malgun.ttf` when Pretendard is not installed |
| Install | **`install.ps1`** | `install.sh` is for macOS · Linux |
| Self-test | **`python codeimg.py selftest`** | `selftest.sh` is a bash wrapper for the same command |
| Skill-folder links | directory junctions | no admin rights or developer mode needed |
| No GPU / remote desktop / VM | works (slower) | Chrome falls back to software WebGL (SwiftShader) |

## 2. Prerequisites

In PowerShell (skip what you already have):

```powershell
winget install Git.Git
winget install OpenJS.NodeJS.LTS
winget install Python.Python.3.12
winget install Google.Chrome
```

Open a new PowerShell window afterwards (PATH refresh).

## 3. Install

One line:

```powershell
irm https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.ps1 | iex
```

It downloads (or updates) `%USERPROFILE%\codeimage-skill` → links the skill folders → installs playwright-core, three.js and fonts → runs the check.

| Link | For |
| --- | --- |
| `%USERPROFILE%\.claude\skills\codeimage` | Claude Code |
| `%USERPROFILE%\.codex\skills\codeimage-skill` | Codex (when `.codex` exists) |
| `%USERPROFILE%\.gemini\config\skills\codeimage` | Antigravity / Gemini (when `.gemini` exists) |

If the execution policy blocks scripts, allow it for that window only and run again:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

Optional: background removal (~170 MB)

```powershell
python $HOME\codeimage-skill\scripts\codeimg.py setup --cutout
```

## 4. Check

```powershell
python $HOME\codeimage-skill\scripts\codeimg.py preflight     # every line ✓, ends with Ready
python $HOME\codeimage-skill\scripts\codeimg.py selftest      # 13 renders · 0 warnings
```

## 5. Command differences

| macOS | Windows (PowerShell) |
| --- | --- |
| `python3` | `python` (or `py`) |
| `K=~/codeimage-skill/scripts` | `$K="$HOME\codeimage-skill\scripts"` |
| `python3 $K/codeimg.py render spec.json` | `python $K\codeimg.py render spec.json` |
| `export CODEIMG_CHROME_PATH=…` | `$env:CODEIMG_CHROME_PATH="…"` |
| `scripts/selftest.sh` | `python $K\codeimg.py selftest` |

Paths inside spec.json and scene HTML may keep using `/`.

## 6. What to bring from the Mac

| What | Move it? | How |
| --- | --- | --- |
| The skill itself | no | the installer fetches it from GitHub |
| Your work (spec.json, scenes/*.html, photos to use) | yes | copy the folder; relative paths keep working |
| Font cache `~/.cache/studio/fonts` (44 MB) | no | downloaded again on first setup |
| Cut-out model `~/.cache/codeimage/models` (170 MB) | optional | copying it skips the download (`%USERPROFILE%\.cache\codeimage\models`) |
| Image bank `~/.cache/codeimage/bank` | optional | optional AI pictures; copy to the same place if you use them |

## 7. Troubleshooting

| Symptom | Fix |
| --- | --- |
| `✗ Chrome` | install Chrome, or `$env:CODEIMG_CHROME_PATH="C:\…\chrome.exe"` |
| `✗ WebGL` | update the graphics driver; remote desktops and VMs should still work (slowly) with software WebGL |
| `npm install failed` | reinstall Node LTS, then `python …\codeimg.py setup` in a new window |
| Korean shows as `?` | open a new PowerShell window; if it persists, `$env:PYTHONIOENCODING="utf-8"` |
| `git clone` path too long | `git config --global core.longpaths true` |
| Junction creation fails | a real folder with the same name is in the way — move or delete it, then install again |

## 8. Verification status

- Checked on macOS: the Windows path lookups, downloads without curl (nine fonts into a fresh home folder), output on an ASCII-only console, the 13-render self-test.
- **Not yet run on a real Windows machine.** On the first install, look at `preflight` and `selftest`; if something fails, send that output and it will be fixed.
