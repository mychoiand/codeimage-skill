#!/bin/bash
# codeimage skill installer (macOS · Linux): download (or update) → link into the Claude Code / Codex / Antigravity skill folders
# → dependencies and fonts → check. Windows: install.ps1
# Usage: curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
#        or bash install.sh [install dir, default ~/codeimage-skill]
set -e
DIR="${1:-$HOME/codeimage-skill}"
REPO="https://github.com/mychoiand/codeimage-skill.git"

need() { command -v "$1" >/dev/null 2>&1 || { echo "✗ $1 is required — $2"; exit 1; }; }
need git "Xcode Command Line Tools: xcode-select --install"
need python3 "python.org or Homebrew"
NODE=$(command -v node || ls "$HOME/.local/node/bin/node" 2>/dev/null || true)
[ -n "$NODE" ] || { echo "✗ Node 18+ is required — nodejs.org"; exit 1; }
[ -d "/Applications/Google Chrome.app" ] || command -v google-chrome >/dev/null || echo "△ Google Chrome not found — install it or set CODEIMG_CHROME_PATH"
python3 -c "import PIL" 2>/dev/null || { echo "… installing Pillow"; python3 -m pip install --user pillow; }

update() {
  git -C "$DIR" fetch --quiet origin
  git -C "$DIR" merge --ff-only --quiet origin/main 2>/dev/null && return 0
  # cannot fast-forward (e.g. the published history was rewritten) — never touch local edits
  if [ -n "$(git -C "$DIR" status --porcelain --untracked-files=no)" ]; then
    echo "✗ $DIR has local edits and cannot be updated automatically — commit or stash them, then run again"; exit 1
  fi
  local keep="backup-$(date +%Y%m%d-%H%M%S)"
  git -C "$DIR" branch "$keep"
  echo "△ the published history changed — your previous commits are kept on branch '$keep'; moving to the latest version"
  git -C "$DIR" reset --hard --quiet origin/main
}

if [ -d "$DIR/.git" ]; then
  echo "… updating: $DIR"; update
else
  echo "… downloading: $DIR"; git clone "$REPO" "$DIR"
fi

mkdir -p "$HOME/.claude/skills"
ln -sfn "$DIR" "$HOME/.claude/skills/codeimage" && echo "✓ Claude Code: ~/.claude/skills/codeimage"
if [ -d "$HOME/.codex" ]; then
  mkdir -p "$HOME/.codex/skills" && ln -sfn "$DIR" "$HOME/.codex/skills/codeimage-skill" && echo "✓ Codex: ~/.codex/skills/codeimage-skill"
fi
if [ -d "$HOME/.gemini" ]; then
  mkdir -p "$HOME/.gemini/config/skills" && ln -sfn "$DIR" "$HOME/.gemini/config/skills/codeimage" && echo "✓ Antigravity / Gemini: ~/.gemini/config/skills/codeimage"
fi

PATH="$(dirname "$NODE"):$PATH" python3 "$DIR/scripts/codeimg.py" setup
PATH="$(dirname "$NODE"):$PATH" python3 "$DIR/scripts/codeimg.py" preflight
echo "Optional (local background removal, ~170 MB): python3 $DIR/scripts/codeimg.py setup --cutout"
echo "✓ Done — docs: $DIR/docs/concepts-and-usage.md (Korean: docs/concepts-and-usage.ko.md)"
