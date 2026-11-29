# CHANGELOG

**English** · [한국어](CHANGELOG.ko.md)

## 2026-11-29 — quality upgrade
- Local cut-out (`cutout`, ISNet via onnxruntime, no quota) and `enhance` (upscale + sharpen); `setup --cutout`.
- Thumbnail: layouts `split` · `bold` · `center` · `poster`, title effects (`shadow` · `outline` · `marker`), `subject` cut-outs, coloured token `chips`, `sticker`, soft glow and paper grain.
- Kit in `base.js`/`base.css`: grain, chip, sticker, speech bubble, curved arrow, subject image, isometric parts (desk · server · laptop · cup · plant · person · box). Example `examples/iso_scene.html`.
- Flow template: bigger, bolder labels; formulas stay on one line.
- Prompt director: structured prompts and model routing (`model: auto`, `purpose`).
- Image bank (`bank add|list|fill`, `bank:` / `bankcut:` references) with a starter queue.
- Benchmark set `bench/` with Codex reference images (`codeimg.py bench`).
- Fixes: CSS custom properties in `CI.h` styles; contact sheets include JPG/WebP.
- All CLI output and template field docs in English.

## 2026-11-29 — English docs with Korean pairs
- English is now the default for every document; each has a Korean pair (`*.ko.md`): README, SKILL, CHANGELOG, references (providers · templates · freehand), docs/concepts-and-usage.
- `SKILL.md` (what Claude reads) is in English; `SKILL.ko.md` is its Korean translation.

## 2026-11-29 — report count fix
- The completion count no longer goes negative when AI shots fail; AI failures are listed separately.

## 2026-11-29 — MIT licence
- Added `LICENSE` (MIT); README licence section separates fonts (SIL OFL) and AI model licences.

## 2026-11-29 — installer
- `install.sh`: download (or update) → link `~/.claude/skills/codeimage` and `~/.codex/skills/codeimage-skill` → `codeimg.py setup` · `preflight`.

## 2026-11-29 — first release
- Code images: HTML · CSS · SVG scenes → headless Chrome PNG (`render.mjs`), eight templates (thumbnail · plate · flow · bars · compare · stat · quote · list), freehand scaffold (`new`), contact sheet (`sheet`).
- Text fitting (`CI.fit`): measures the real text range with a 15% font-size tolerance; all declared fonts are loaded before measuring.
- Free AI pictures: eight Hugging Face public Space models (krea2 · flux2-klein · flux2 · minimax · qwen · qwen-fast · krea · flux) by default; anonymous AI Horde (+ RealESRGAN ×2) only when chosen — measured ~20 min wait then a filter false positive, so it is not an automatic fallback (`auto` falls through).
- Quality helpers: six style presets · empty-space phrases · "no text" by default · candidates (`variants`) · colour grading (`grade`).
- Researched and excluded: Pollinations (payment required), Gemini and ChatGPT images (paid / subscription), Cloudflare and HF tokens (account needed — user chose no account), local generation (Intel CPU, disk).
