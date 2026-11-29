# GEMINI.md — codeimage (same as AGENTS.md)

This folder is the **codeimage** skill: images drawn in code (HTML · CSS · SVG, GPU shaders, three.js 3D, textures,
mockups, sketch lines) and captured as PNG by the local Chrome. It works with any agent that can run shell commands —
Claude Code, Codex, Antigravity / Gemini, Cursor and others.

- How to use it: read [`SKILL.md`](SKILL.md) and follow it (Korean: `SKILL.ko.md`).
- Entry point: `python3 scripts/codeimg.py` (`preflight` → `render` → `sheet`). Windows: `python` instead of `python3`.
- Draw in code by default; call an AI image service only when the user asks for an AI picture.
- Moving between agents or to Windows: `docs/handover-agents.md`, `docs/handover-windows.md`.
- After changing anything: `python3 scripts/codeimg.py selftest` must end with `0 warnings`, and update the docs in the same commit.
