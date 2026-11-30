# CHANGELOG

**English** · [한국어](CHANGELOG.ko.md)

## 2026-12-01 — review pass
- Docs use the tool-neutral path `~/codeimage-skill/scripts` everywhere (README, concepts); `gl-core.js` is in SKILL.md and the architecture tables with its studio link; optional-AI wording in the AI helpers.

## 2026-11-30 — animated previews
- README: animated WebP of the six shaders and of a 3D scene in video, plus a 41-second demo MP4 (`docs/samples/`), rendered with the studio skill's GL layer.

## 2026-11-30 — shared GPU core for images and video
- `assets/gl-core.js` (new, `window.CIGL`): the shader presets and the three.js kit moved out of `fx.js` into one dependency-free file. `CI.shader` / `CI.three` keep their API and now call it; stills are pixel-identical to before (checked on the six samples).
- Shaders take time (`u_time`, `T` in GLSL, `speed`): gradient blobs drift, aurora curtains sway, silk folds flow, nebula and liquid drift, contours flow. Time 0 = the same still.
- The studio skill's video engine uses this core for animated shader backgrounds and 3D (`GL.background`, `GL.three`), and `codeimage` became one of its image providers.
- Fix: `render --template` wrote its build file as `.build/<template>.html`, so parallel renders into one folder overwrote each other (wrong data and size). It is now named after the output file.

## 2026-11-29 — any agent, any OS
- Works beyond Claude Code: the installer also links Antigravity / Gemini (`~/.gemini/config/skills/codeimage`) next to Claude Code and Codex; `AGENTS.md` and `GEMINI.md` point other agents to `SKILL.md`; `SKILL.md` uses a tool-neutral path (`~/codeimage-skill/scripts`).
- Windows: `install.ps1` (junctions, update with backup branch, real-Python check, stops without closing the window); Chrome, Node and `npm.cmd` found at Windows locations; downloads use Python instead of curl; files and console output are UTF-8; contact sheets fall back to Malgun Gothic; Chrome may fall back to software WebGL.
- `codeimg.py selftest` replaces the bash-only self-test logic (`selftest.sh` is now a wrapper).
- Font downloads keep one TTF per weight (Google Fonts answers a plain agent string that way).
- Handover guides: `docs/handover-agents.md` (Gemini / ChatGPT on the same OS) and `docs/handover-windows.md`, each with a Korean pair.

## 2026-11-29 — samples
- Six sample images drawn in code (aurora thumbnail, 3D GPU cover, mockups + sketch, nebula stat card, silk quote, liquid thumbnail): gallery in the README, previews in `docs/samples/`, reproducible spec and scenes in `examples/samples/`.
- `render` now renders code shots in dependency order, so a `plate` can be used as another shot's `"@id"` background in the same spec.
- `quote` gains `shade` (how dark the overlay on the background image is).

## 2026-11-29 — code first, beyond HTML/SVG
- Drawing in code is now the default and the whole story; AI pictures are optional. `render` skips a spec's `prompt` shots unless `--ai` is given (an existing file is reused, nothing is called); `@id` references to a missing picture render without it.
- New `assets/fx.js` (loaded by base.js): WebGL2 shader backgrounds (`CI.shader`: gradient · aurora · silk · nebula · liquid · topo, or your own GLSL), real 3D with three.js installed locally (`CI.three`: rounded boxes, spheres, cylinders, extruded outlines, soft shadows, studio reflections, glossy/metal/emissive materials, `toScreen` labels), SVG-filter textures (`CI.texture`: paper · linen · concrete · noise · clouds · marble), Canvas effects (`CI.bokeh` · `stars` · `rays` · `spot`), CSS-3D device mockups (`CI.mockup`: browser · phone · laptop · card), hand-drawn lines (`CI.sketch`).
- `plate` gains the six shader styles and `texture`; `thumbnail` gains `background` (shader) and `texture`.
- Examples `three_scene.html` (3D) and `fx_scene.html` (mockups + sketch); the benchmark background is now a code-drawn 3D desk (`bench/background.html`).
- `setup` installs three.js; `preflight` checks three.js and WebGL; the self-test renders 13 scenes.
- Docs rewritten code-first (SKILL, README, concepts, freehand tips); the provider notes are marked optional.
- `install.sh` updates copies installed before the history rewrite: when a fast-forward is impossible and there are no local edits, the old commits are kept on a `backup-…` branch and the copy moves to the latest version; local edits stop the installer instead.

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
