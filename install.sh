#!/bin/bash
# codeimage 스킬 설치: 내려받기(또는 갱신) → Claude Code·Codex 스킬 폴더에 연결 → 의존성·글꼴 준비 → 점검
# 사용: curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
#       또는 bash install.sh [설치 폴더, 기본 ~/codeimage-skill]
set -e
DIR="${1:-$HOME/codeimage-skill}"
REPO="https://github.com/mychoiand/codeimage-skill.git"

need() { command -v "$1" >/dev/null 2>&1 || { echo "✗ $1 이 필요하다 — $2"; exit 1; }; }
need git "Xcode Command Line Tools: xcode-select --install"
need python3 "python.org 또는 Homebrew"
NODE=$(command -v node || ls "$HOME/.local/node/bin/node" 2>/dev/null || true)
[ -n "$NODE" ] || { echo "✗ Node 18+ 가 필요하다 — nodejs.org"; exit 1; }
[ -d "/Applications/Google Chrome.app" ] || command -v google-chrome >/dev/null || echo "△ Google Chrome 이 보이지 않는다 — 설치하거나 CODEIMG_CHROME_PATH 지정"
python3 -c "import PIL" 2>/dev/null || { echo "… Pillow 설치"; python3 -m pip install --user pillow; }

if [ -d "$DIR/.git" ]; then
  echo "… 갱신: $DIR"; git -C "$DIR" pull --ff-only
else
  echo "… 내려받기: $DIR"; git clone "$REPO" "$DIR"
fi

mkdir -p "$HOME/.claude/skills"
ln -sfn "$DIR" "$HOME/.claude/skills/codeimage" && echo "✓ Claude Code: ~/.claude/skills/codeimage"
if [ -d "$HOME/.codex" ]; then
  mkdir -p "$HOME/.codex/skills" && ln -sfn "$DIR" "$HOME/.codex/skills/codeimage-skill" && echo "✓ Codex: ~/.codex/skills/codeimage-skill"
fi

PATH="$(dirname "$NODE"):$PATH" python3 "$DIR/scripts/codeimg.py" setup
PATH="$(dirname "$NODE"):$PATH" python3 "$DIR/scripts/codeimg.py" preflight
echo "✓ Done / 설치 끝 — docs: $DIR/docs/concepts-and-usage.md (한국어: concepts-and-usage.ko.md)"
