# Moving to other AI tools — Gemini (Antigravity) · ChatGPT (Codex) handover guide

**English** · [한국어](handover-agents.ko.md)

codeimage started as a Claude Code skill, but **nothing in it is tied to one AI**. The skill is `SKILL.md` (rules) + `scripts/` (commands), and the pictures are drawn by the Chrome on your computer. Any agent that can run shell commands gets the same result. This guide covers moving to Gemini or ChatGPT on the same computer (macOS); for Windows see the [Windows guide](handover-windows.md).

## 1. Where each tool looks, and status

| Tool | Reads the skill from | Linked by the installer | Status |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/codeimage` | yes | in use, verified |
| **Codex** (ChatGPT account) — CLI and app | `~/.codex/skills/codeimage-skill` | yes (when `~/.codex` exists) | linked; same `SKILL.md` format |
| ChatGPT chat (web, desktop) | — | — | cannot run commands on your computer → **use Codex** |
| **Antigravity** (Google, Gemini) — IDE and `agy` CLI | `~/.gemini/config/skills/codeimage` | yes (when `~/.gemini` exists) | linked; same `SKILL.md` format (name + description front matter) |
| Gemini CLI | `GEMINI.md` (repo root, or `~/.gemini/GEMINI.md`) | `GEMINI.md` ships in the repo | add the one line in section 3 |
| Other agents (Cursor, …) | `AGENTS.md` | `AGENTS.md` ships in the repo | points to `SKILL.md` |

Whatever the tool, there is one program: `~/codeimage-skill/scripts/codeimg.py`.

## 2. Steps (same Mac)

1. Run the installer once more so it links the new tool's skill folder.
   ```bash
   curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
   ```
   Lines `✓ Codex: …` and `✓ Antigravity / Gemini: …` mean the links are in place.
2. Check — identical for every tool.
   ```bash
   python3 ~/codeimage-skill/scripts/codeimg.py preflight
   ```
3. Open the new tool and paste the handover text from section 4 as the first message.
4. Confirm with a first request: "Using the codeimage skill, make a thumbnail with an aurora background — title 'Test'".

### Per-tool checks (these use each tool's account allowance)

```bash
codex exec "List only the names of the skills you can use"              # Codex — should include codeimage-skill
~/.gemini/bin/agy -p "List only the names of the skills you can use"     # Antigravity CLI — should include codeimage
```

## 3. Gemini CLI

Gemini CLI reads `GEMINI.md`. To use the skill from any folder, add one line to the global file:

```bash
echo '- When making images, read ~/codeimage-skill/SKILL.md and follow it (codeimage skill, drawing in code).' >> ~/.gemini/GEMINI.md
```

## 4. Handover text to paste into the new tool

```text
This computer has the codeimage image skill installed at ~/codeimage-skill (rules: SKILL.md; Korean: SKILL.ko.md).
When making images, read SKILL.md first and follow it. Key rules:
1. Draw in code by default: write the scene with HTML · CSS · SVG, GPU shaders (CI.shader), three.js 3D (CI.three), textures (CI.texture), mockups (CI.mockup) and sketch lines (CI.sketch), and make the PNG with python3 ~/codeimage-skill/scripts/codeimg.py render.
2. Text (Korean especially) is always set in code, never generated inside a picture.
3. Use an AI image service only when I ask for an AI picture (gen, render --ai). Never paid or subscription image generation.
4. Start with codeimg.py preflight. Review results by building one contact sheet with codeimg.py sheet and opening it yourself; bring text overflow (△) and failures (✗) to zero before reporting.
5. Keep outputs in the working folder (no /tmp). Report absolute file paths and the route per shot (template · shader · 3D · mockup · freehand).
6. After changing the skill, python3 ~/codeimage-skill/scripts/codeimg.py selftest must end with 0 warnings, and the docs (README · CHANGELOG · references) change in the same commit.
```

## 5. Good to know

- **Results do not depend on the AI.** Chrome draws the picture, so the same template and data give the same PNG whether Claude, Codex or Gemini wrote the code; the only difference is how well each AI writes scene code.
- **Usage is billed to each tool's account** (writing the code and looking at results). Drawing itself runs locally at no cost.
- **Command approval**: Codex and Antigravity have modes that ask before each terminal command. `codeimg.py render` launches Chrome, so if a sandbox blocks it, allow that command or run in a mode that can write to the working folder.
- **Viewing images**: the review step has the agent open the contact-sheet PNG. With a tool that cannot read images, open `out/_sheet.png` yourself.
- **Not the same as codex-imagegen**: `~/.claude/skills/codex-imagegen` is a separate skill that draws with the ChatGPT plan's allowance.

## 6. Verification status

- Verified: Codex and Antigravity read the same `SKILL.md` format (per Antigravity's built-in guide), the installer links, `preflight` and `selftest` on this Mac.
- Not yet done: making an actual image from inside Codex or Antigravity (not run because it uses those accounts' allowance). Use the checks in section 2 and a first request.
