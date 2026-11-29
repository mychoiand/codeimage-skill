---
name: codeimage
description: Make images without paying for image generation. (1) Free AI pictures — public Hugging Face Spaces (Qwen-Image, Krea-2, FLUX.2, MiniMax-H3) on free shared GPUs, anonymously; AI Horde only when asked. (2) Code images — scenes drawn in HTML/CSS/SVG and captured as PNG by headless Chrome (thumbnail, cover, flow diagram, bar chart, comparison, stat card, quote, list, background). Combine them so Korean titles are set exactly in code over an AI picture. Never uses paid or subscription image generation (ChatGPT/Codex images, Gemini images). Use for requests like '이미지 만들어줘', '썸네일', '표지 이미지', '배너', '카드 뉴스', '도식 그림', '흐름도 이미지', '그래프 이미지', '배경 이미지', '무료로 그림', 'AI 없이 이미지', '코드로 그림', 'SVG 로 그려줘', "make a thumbnail", "draw a diagram image".
---

# codeimage — free images

Korean version: `SKILL.ko.md`. Answer the user in their language.

```
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py preflight          # first time: Node · Chrome · fonts · a real render (if missing: codeimg.py setup)
```

## Choose a route

| What | Route | Why |
| --- | --- | --- |
| Text, numbers, diagrams are the point (titles, flows, charts, comparisons, summary cards) | **Code template** | Exact Korean, no limit, no cost, same input → same image |
| Mood, photo-like, illustration (backgrounds, cover art) | **Free AI** | Texture and light code cannot make |
| Both (picture + exact title) | **AI picture → template slot** | AI cannot write text → set it in code |
| A special scene no template covers | **Freehand HTML/SVG** | Start from `codeimg.py new` |

## 1. Code templates — one shot list (spec.json)

```json
{"outdir": "out", "size": "16:9", "theme": {"mode": "light", "accent": "#2563eb", "font": "sans"},
 "shots": [
  {"id": "art", "prompt": "a glowing neural network made of paper", "style": "editorial", "space": "left", "model": "qwen"},
  {"id": "thumb", "template": "thumbnail", "data": {"title": "…", "highlight": "…", "image": "@art"}},
  {"id": "steps", "template": "flow", "data": {"title": "…", "steps": [{"label": "…", "note": "…"}]}}
 ]}
```
```
python3 $K/codeimg.py render spec.json                 # AI shots first → then templates
python3 $K/codeimg.py sheet out --out out/_sheet.png   # one contact sheet for review (saves tokens)
```
- Templates: `thumbnail` `plate` (text-free background) `flow` `bars` `compare` `stat` `quote` `list` — fields: `codeimg.py templates` or `references/templates.md`.
- Sizes: `16:9` `9:16` `1:1` `4:5` `4:3` `og` `yt` `a4` or `1600x900`. `scale` 2 (default) = retina sharpness.
- theme: `mode` (light·dark) `accent` `accent2` `accent3` `bg` `fg` `font` (sans·serif·impact·num). Image refs: `"@shotId"` or a path relative to the spec.
- Text shrinks to fit its box. If it still overflows the report shows `△ text does not fit its box` — shorten the text.

## 2. Free AI pictures — no account, no payment

```
python3 $K/codeimg.py gen "scene description (English works best)" --out out/bg.png --size 16:9 --style editorial --space left [--model qwen] [--variants 2] [--seed 7]
```
- `provider`: `hf` (default) · `horde` (slow) · `auto` (hf → horde when blocked). When the free quota is used up, a code background (`plate`) is usually the better substitute.
- **Hugging Face (best quality, a few per day)**: anonymous free GPU stops after about 3 runs a day ("ZeroGPU quota exceeded"). Spend it on the most important picture. Models: `qwen` (follows composition and empty-space instructions best, measured) `krea2` (default, texture) `flux2-klein` (fast) `flux2` `minimax` (4 MP, uses most quota).
- **AI Horde (unlimited, very slow)**: anonymous requests wait minutes to 20+ minutes and the safety filter sometimes returns a blank image (measured). SDXL-class (`illust` `photo` `real` `flux`) with free 2× upscale. Only for non-urgent backgrounds.
- `style` adds a tested style phrase, `space` leaves room for text, and "no text" is added by default. `grade` matches the theme colour (`{"tint": "#2563eb", "amount": 0.1, "vignette": 0.2, "grain": 0.02}`).
- Prompts go to public services — **never put personal or private material in them.**
- Provider comparison, limits, quality tips: `references/providers.md`.

## 3. Quality tools (free, local unless noted)

- **Cut-out subject** — `codeimg.py cutout pic.png --out subj.png` (local ISNet model, no quota; first time `codeimg.py setup --cutout`). In a spec, `"cutout": true` on an AI shot also writes `<id>_cut.png` → use as `"subject": "@<id>_cut"` in the thumbnail.
- **Thumbnail direction** — `layout`: `split` · `bold` · `center` · `poster`; `title_style`: `shadow` · `outline` · `marker` · `plain`; `subject` (cut-out over the layout), `chips` (token chips, optional `sub` values), `sticker`, `grain`.
- **Prompt director** — `prompt` may be a dict `{subject, action, setting, material, camera, light, color, composition, mood, detail}`; write all fields in English. Model `auto` routes by `purpose` (`composition`→qwen, `texture`/`photo`→krea2, `detail`→flux2, `fast`→flux2-klein, `hero`→minimax) or by style; empty-space requests go to Qwen.
- **Image bank** — free quota is ~3 a day, so pictures are made ahead and reused: `codeimg.py bank add|list|fill`; in data use `"bank:tag1,tag2"` (picture) or `"bankcut:tag"` (its cut-out). `"bank": "tags"` on an AI shot stores the result. A daily task can run `bank fill` on a queue (`examples/bank_queue.json`).
- **Finishing** — `codeimg.py enhance in.png --out big.png --scale 2` (Lanczos + unsharp); `"enhance": true` on an AI shot.
- **Benchmark** — `codeimg.py bench` renders the fixed set in `bench/` next to reference images (Codex) in one sheet. Run it after template changes.
- **Kit for freehand scenes** — `CI.grain` · `CI.chip` · `CI.sticker` · `CI.bubble` · `CI.arrowSvg` · `CI.subject` · `CI.iso(svg).desk/server/laptop/cup/plant/person/box` (see `examples/iso_scene.html`).

## 4. Freehand drawing

```
python3 $K/codeimg.py new scenes/s01.html --size 16:9      # scaffold → draw the scene in HTML/SVG
python3 $K/codeimg.py render scenes/s01.html --size 16:9 --out out/s01.png
```
Inside `CI.run(() => …)` use `CI.h` (elements) · `CI.s` (SVG) · `CI.fit` (fit text) · `CI.rand(seed)` · `CI.mix`. Unit `var(--u)` = 1% of the short side. Design tips: `references/freehand.md`.

## Review — a finished render is not a finished job

1. Build a contact sheet with `codeimg.py sheet` and **open it with Read** (opening images one by one costs image tokens per image).
2. Check clipped or overlapping text, AI artefacts (fingers, odd objects, text-like smudges), and colour fit with the theme.
3. Bring the report's `△` (text does not fit, image failed to load) and `✗` (failure) to zero.
4. Bar chart values come only from real data (no decorative numbers).

## Delivery report

Absolute output paths, route per shot (template · AI provider · model · seed), what hit the free quota and what replaced it, review result. Cost is 0 (only Claude usage).

## Rules

- Never use paid or subscription image generation (ChatGPT/Codex images, Gemini images, paid APIs). Without a user-provided account or token, call providers anonymously only.
- Do not imitate others' trademarks or real people. Do not trust facts (logos, text, numbers) inside AI pictures.
- Outputs stay in the working folder. No `/tmp`.
