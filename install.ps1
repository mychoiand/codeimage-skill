# codeimage skill installer for Windows (PowerShell 5.1+): download (or update) -> link into the Claude Code / Codex /
# Antigravity skill folders (directory junctions, no admin needed) -> dependencies and fonts -> check.
# Usage:  irm https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.ps1 | iex
#         or  .\install.ps1 [C:\path\to\codeimage-skill]
# install folder: first argument, else $env:CODEIMG_DIR, else ~\codeimage-skill (no param block, so "irm | iex" works too)
$Dir = if ($args.Count -gt 0) { $args[0] } elseif ($env:CODEIMG_DIR) { $env:CODEIMG_DIR } else { Join-Path $HOME "codeimage-skill" }
$ErrorActionPreference = "Continue"   # native tools (git, npm) print progress on stderr; exit codes are checked instead
$Repo = "https://github.com/mychoiand/codeimage-skill.git"

# stop with "throw", not "exit": under "irm ... | iex" an exit would close the PowerShell window
function Fail($msg) { Write-Host "[x] $msg"; throw "codeimage install stopped" }
function Need($cmd, $hint) { if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { Fail "$cmd is required - $hint" } }
Need git "https://git-scm.com/download/win  (or: winget install Git.Git)"
Need node "https://nodejs.org  (or: winget install OpenJS.NodeJS.LTS)"
# "python" may be the Microsoft Store stub, so check that it really runs
$Py = $null
foreach ($c in @("python", "py")) {
  if (Get-Command $c -ErrorAction SilentlyContinue) { & $c -c "import sys; assert sys.version_info >= (3, 9)" 2>$null; if ($LASTEXITCODE -eq 0) { $Py = $c; break } }
}
if (-not $Py) { Fail "Python 3.9+ is required - https://www.python.org  (or: winget install Python.Python.3.12)" }
$Chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
            "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $Chrome -and -not $env:CODEIMG_CHROME_PATH) { Write-Host "[!] Google Chrome not found - install it (winget install Google.Chrome) or set CODEIMG_CHROME_PATH" }
& $Py -c "import PIL" 2>$null
if ($LASTEXITCODE -ne 0) { Write-Host "... installing Pillow"; & $Py -m pip install --user pillow }

if (Test-Path (Join-Path $Dir ".git")) {
  Write-Host "... updating: $Dir"
  git -C $Dir fetch --quiet origin
  git -C $Dir merge --ff-only --quiet origin/main 2>$null
  if ($LASTEXITCODE -ne 0) {
    if (git -C $Dir status --porcelain --untracked-files=no) { Fail "$Dir has local edits and cannot be updated automatically - commit or stash them, then run again" }
    $keep = "backup-" + (Get-Date -Format "yyyyMMdd-HHmmss")
    git -C $Dir branch $keep
    Write-Host "[!] the published history changed - your previous commits are kept on branch '$keep'; moving to the latest version"
    git -C $Dir reset --hard --quiet origin/main
  }
} else {
  Write-Host "... downloading: $Dir"; git clone $Repo $Dir
  if ($LASTEXITCODE -ne 0) { Fail "git clone failed" }
}

function Link($link, $label) {
  New-Item -ItemType Directory -Force -Path (Split-Path $link) | Out-Null
  if (Test-Path $link) { (Get-Item $link).Delete() }
  New-Item -ItemType Junction -Path $link -Target $Dir | Out-Null
  Write-Host "[ok] $label`: $link"
}
Link (Join-Path $HOME ".claude\skills\codeimage") "Claude Code"
if (Test-Path (Join-Path $HOME ".codex"))  { Link (Join-Path $HOME ".codex\skills\codeimage-skill") "Codex" }
if (Test-Path (Join-Path $HOME ".gemini")) { Link (Join-Path $HOME ".gemini\config\skills\codeimage") "Antigravity / Gemini" }

$env:PYTHONIOENCODING = "utf-8"
& $Py (Join-Path $Dir "scripts\codeimg.py") setup
if ($LASTEXITCODE -ne 0) { Fail "setup failed - see the messages above" }
& $Py (Join-Path $Dir "scripts\codeimg.py") preflight
Write-Host "Optional (local background removal, ~170 MB): $Py $Dir\scripts\codeimg.py setup --cutout"
Write-Host "[ok] Done - Windows guide: $Dir\docs\handover-windows.md (Korean: docs\handover-windows.ko.md)"
