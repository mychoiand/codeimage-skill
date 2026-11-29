# codeimage-skill

**English** · [한국어](README.ko.md)

A Claude Code / Codex skill that **draws images in code**. Claude writes the scene; the local headless Chrome (playwright-core) captures it as PNG. No external service, account or image model — and Korean text is always exact.

- **Templates** — thumbnail, flow diagram, bar chart, comparison, stat card, quote, list, background (eight), with layouts, title effects, chips and stickers.
- **Beyond HTML · CSS · SVG** — the same browser also draws GPU shader backgrounds (WebGL: gradient, aurora, silk, nebula, liquid, topo), **real 3D** with soft shadows and reflections (three.js, installed locally), Canvas light effects (bokeh, stars, rays), SVG-filter textures (paper, linen, concrete, marble, clouds), CSS-3D device mockups (browser, phone, laptop) and hand-drawn sketch lines.
- **Freehand scenes** — a blank scene for anything else; all helpers are in `assets/base.js` and `assets/fx.js`.
- **Local finishing** — background removal (ISNet), upscale, contact sheets and a benchmark set.
- **Optional AI** — only when you ask for one: an AI picture from a public Hugging Face Space (`gen`, or `render --ai`).

## Install

One line (download → link into the skill folders → dependencies and fonts → check):

```bash
curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
```

Manual:

```bash
git clone https://github.com/mychoiand/codeimage-skill ~/codeimage-skill
ln -s ~/codeimage-skill ~/.claude/skills/codeimage
ln -s ~/codeimage-skill ~/.codex/skills/codeimage-skill        # if you also use Codex
python3 ~/codeimage-skill/scripts/codeimg.py setup             # playwright-core + three.js + fonts
python3 ~/codeimage-skill/scripts/codeimg.py preflight
```

Requirements: macOS or Linux · Python 3.9+ · Pillow · Node 18+ · Google Chrome (WebGL on, which is the default). Fonts (Pretendard, Noto Serif KR, Black Han Sans, Anton, JetBrains Mono — all SIL OFL) are not bundled; they are downloaded into a shared cache (`~/.cache/studio/fonts`) on first setup.

## Quick examples

```bash
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py render --template thumbnail --data '{"title": "Tokens are not characters", "highlight": "characters", "background": "aurora"}' --theme '{"mode": "dark"}' --out thumb.png
python3 $K/codeimg.py render --template plate --data '{"style": "silk", "texture": "paper"}' --out bg.png
python3 $K/codeimg.py render ~/codeimage-skill/examples/three_scene.html --size 16:9 --out scene3d.png
```

Or just ask Claude: *"make a thumbnail titled …"*, *"turn these four steps into a flow diagram image"*.

## Layout

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Rules Claude reads (kept short) · Korean: `SKILL.ko.md` |
| `scripts/codeimg.py` | Entry point: preflight · setup · templates · new · render · sheet · cutout · enhance · bench (+ optional gen · bank) |
| `scripts/render.mjs` | HTML → PNG with the system Chrome |
| `scripts/hf_image.py` | Optional AI: public Hugging Face Spaces (Gradio API) |
| `scripts/horde_image.py` | Optional AI: AI Horde, anonymous |
| `scripts/post.py` | Optional AI: prompt director · style presets · colour grading |
| `scripts/cutout.py` | Local background removal (ISNet, onnxruntime) · upscale + sharpen |
| `assets/base.css` · `assets/base.js` | Shared scene styles and helpers (`CI.fit` auto-fits text, kit parts) |
| `assets/fx.js` | Shaders · 3D (three.js) · textures · Canvas effects · mockups · sketch lines |
| `assets/templates/*.html` | The eight templates |
| `references/` | Template fields · provider comparison · freehand drawing tips (each with a `.ko.md` pair) |
| `docs/concepts-and-usage.md` | Concepts · usage · where tokens are spent · architecture (Korean: `.ko.md`) |
| `install.sh` | One-line installer |
| `bench/` | Fixed benchmark set + reference images (`codeimg.py bench`) |
| `examples/` | `three_scene.html` (3D) · `fx_scene.html` (mockups, sketch) · `iso_scene.html` (SVG isometric) · `gallery.json` · `demo.json` (with an optional AI shot) · `bank_queue.json` |

## Check

```bash
scripts/selftest.sh          # 13 renders (~45 s): templates, shader plates, 3D, mockup/sketch — no external calls
scripts/selftest.sh --ai     # + one optional AI Horde image (minutes)
```

## License and notes

Code is under the [MIT License](LICENSE). Fonts are downloaded at setup and follow SIL OFL. three.js is MIT. Optional AI pictures follow each model's own licence (some, e.g. FLUX.2 dev and Krea-2, are non-commercial), and their prompts go to public services — never include personal data.
