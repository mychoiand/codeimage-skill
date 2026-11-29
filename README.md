# codeimage-skill

**English** · [한국어](README.ko.md)

A skill that **draws images in code**. The agent writes the scene; the local headless Chrome (playwright-core) captures it as PNG. No external service, account or image model — and Korean text is always exact.

Built first for Claude Code, it works with any agent that can run shell commands — **Claude Code, Codex (ChatGPT), Antigravity (Gemini)**, Gemini CLI, Cursor — on **macOS, Linux and Windows**. Moving to another tool or OS: [agents handover](docs/handover-agents.md) · [Windows handover](docs/handover-windows.md).

- **Templates** — thumbnail, flow diagram, bar chart, comparison, stat card, quote, list, background (eight), with layouts, title effects, chips and stickers.
- **Beyond HTML · CSS · SVG** — the same browser also draws GPU shader backgrounds (WebGL: gradient, aurora, silk, nebula, liquid, topo), **real 3D** with soft shadows and reflections (three.js, installed locally), Canvas light effects (bokeh, stars, rays), SVG-filter textures (paper, linen, concrete, marble, clouds), CSS-3D device mockups (browser, phone, laptop) and hand-drawn sketch lines.
- **Freehand scenes** — a blank scene for anything else; all helpers are in `assets/base.js` and `assets/fx.js`.
- **Local finishing** — background removal (ISNet), upscale, contact sheets and a benchmark set.
- **Optional AI** — only when you ask for one: an AI picture from a public Hugging Face Space (`gen`, or `render --ai`).

## Samples

All six are drawn in code on this computer — no image model. Reproduce them with `codeimg.py render examples/samples/spec.json`.

| | |
| --- | --- |
| ![Aurora thumbnail](docs/samples/1_aurora_thumb.jpg) **Thumbnail + aurora shader** — `thumbnail` · `background: aurora` · chips · sticker | ![3D GPU cover](docs/samples/2_gpu_3d.jpg) **Real 3D** — `CI.three` (isometric camera, metal fins, glowing fans) + an HTML label pinned to a 3D point |
| ![Mockup and sketch](docs/samples/3_todo_mockup.jpg) **Mockups + sketch** — browser and phone screens built in HTML, `CI.mockup`, `CI.sketch` arrows, paper texture, bokeh | ![Silk quote](docs/samples/5_silk_quote.jpg) **Quote on a silk shader** — `plate` `silk` → `quote` with `shade` |
| ![Liquid thumbnail](docs/samples/6_liquid_thumb.jpg) **Liquid-metal shader** — `thumbnail` · `background: liquid` · noise texture | <img src="docs/samples/4_nebula_stat.jpg" width="240" alt="Nebula stat card"> **9:16 stat card on a nebula** — `plate` `nebula` → `stat` |

## Animated — the same shaders in video

The shader backgrounds take time, so the studio skill's video engine plays them as moving backgrounds and spins 3D scenes (`GL.background`, `GL.three` — same core `assets/gl-core.js`, so a seed gives the same picture in an image and in a video).

![Six animated shader backgrounds](docs/samples/shaders_animated.webp)

![Real 3D in video](docs/samples/gl_three.webp)

[▶ 41-second demo video (MP4, 1280×720)](docs/samples/codeimage_studio_demo.mp4) — six shaders, a three.js scene, and still images made with the `codeimage` provider, all drawn in code.

## Install

One line (download → link into the Claude Code / Codex / Antigravity skill folders → dependencies and fonts → check):

```bash
curl -fsSL https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.sh | bash
```

Windows (PowerShell) — details in the [Windows guide](docs/handover-windows.md):

```powershell
irm https://raw.githubusercontent.com/mychoiand/codeimage-skill/main/install.ps1 | iex
```

Manual:

```bash
git clone https://github.com/mychoiand/codeimage-skill ~/codeimage-skill
ln -s ~/codeimage-skill ~/.claude/skills/codeimage
ln -s ~/codeimage-skill ~/.codex/skills/codeimage-skill        # if you also use Codex
python3 ~/codeimage-skill/scripts/codeimg.py setup             # playwright-core + three.js + fonts
python3 ~/codeimage-skill/scripts/codeimg.py preflight
```

Requirements: macOS, Linux or Windows · Python 3.9+ · Pillow · Node 18+ · Google Chrome (WebGL on, which is the default). Fonts (Pretendard, Noto Serif KR, Black Han Sans, Anton, JetBrains Mono — all SIL OFL) are not bundled; they are downloaded into a shared cache (`~/.cache/studio/fonts`) on first setup.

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
| `assets/gl-core.js` | Shared GPU core (shader presets with time, three.js kit) — also used by the studio skill's video engine for animated backgrounds and 3D |
| `assets/templates/*.html` | The eight templates |
| `references/` | Template fields · provider comparison · freehand drawing tips (each with a `.ko.md` pair) |
| `docs/concepts-and-usage.md` | Concepts · usage · where tokens are spent · architecture (Korean: `.ko.md`) |
| `install.sh` · `install.ps1` | One-line installers (macOS · Linux / Windows) |
| `AGENTS.md` · `GEMINI.md` | Entry notes for Codex, Antigravity, Gemini CLI, Cursor and other agents |
| `docs/handover-agents.md` · `docs/handover-windows.md` | Moving to Gemini / ChatGPT (Codex) · moving to Windows (Korean: `.ko.md`) |
| `bench/` | Fixed benchmark set + reference images (`codeimg.py bench`) |
| `examples/samples/` · `docs/samples/` | The six sample images above: spec + scenes, and JPG previews; animated previews (WebP) and the demo video (MP4) |
| `examples/` | `three_scene.html` (3D) · `fx_scene.html` (mockups, sketch) · `iso_scene.html` (SVG isometric) · `gallery.json` · `demo.json` (with an optional AI shot) · `bank_queue.json` |

## Check

```bash
python3 scripts/codeimg.py selftest        # 13 renders (~45 s): templates, shader plates, 3D, mockup/sketch — no external calls (any OS)
python3 scripts/codeimg.py selftest --ai   # + one optional AI Horde image (minutes)
```

## License and notes

Code is under the [MIT License](LICENSE). Fonts are downloaded at setup and follow SIL OFL. three.js is MIT. Optional AI pictures follow each model's own licence (some, e.g. FLUX.2 dev and Krea-2, are non-commercial), and their prompts go to public services — never include personal data.
