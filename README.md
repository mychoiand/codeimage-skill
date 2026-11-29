# codeimage-skill

**English** · [한국어](README.ko.md)

A Claude Code / Codex skill for making images **without paying for image generation**.

- **Code images** — scenes are drawn in HTML · CSS · SVG and captured as PNG by headless Chrome (playwright-core). Eight templates (thumbnail, flow diagram, bar chart, comparison, stat card, quote, list, abstract background) plus a blank scene for freehand drawing.
- **Free AI images** — public Hugging Face Spaces (Qwen-Image · Krea-2 · FLUX.2 · MiniMax-H3) on free shared GPUs, anonymously (about 3 runs per day). AI Horde (volunteer GPUs, very slow) when chosen explicitly. No account, key or payment.
- **Composition** — put the AI picture (or a locally cut-out subject) into a template and set titles and numbers in code. Free models cannot write Korean (or reliably any) text; code can.
- **Quality tools** — four thumbnail layouts, title effects, token chips, stickers, paper grain, an isometric parts kit, a prompt director with model routing, an image bank for the small free quota, local upscale, and a benchmark against Codex references.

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
python3 ~/codeimage-skill/scripts/codeimg.py setup             # playwright-core + fonts
python3 ~/codeimage-skill/scripts/codeimg.py preflight
```

Requirements: macOS or Linux · Python 3.9+ · Pillow · Node 18+ · Google Chrome. Fonts (Pretendard, Noto Serif KR, Black Han Sans, Anton, JetBrains Mono — all SIL OFL) are not bundled; they are downloaded into a shared cache (`~/.cache/studio/fonts`) on first setup.

## Quick examples

```bash
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py render --template thumbnail --data '{"title": "Tokens are not characters", "highlight": "characters"}' --out thumb.png
python3 $K/codeimg.py gen "a cozy desk at night, laptop with charts" --style photo --space left --model qwen --out bg.png
python3 $K/codeimg.py render examples/demo.json      # AI picture → template composition set
```

Or just ask Claude: *"make a thumbnail titled …"*, *"turn these four steps into a flow diagram image"*.

## Layout

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Rules Claude reads (kept short) · Korean: `SKILL.ko.md` |
| `scripts/codeimg.py` | Entry point: preflight · setup · templates · new · render · gen · sheet · cutout · enhance · bank · bench |
| `scripts/render.mjs` | HTML → PNG with the system Chrome |
| `scripts/hf_image.py` | Public Hugging Face Spaces (Gradio API) |
| `scripts/horde_image.py` | AI Horde, anonymous + free 2× upscale |
| `scripts/post.py` | Prompt director (structured prompts, model routing) · style presets · colour grading |
| `scripts/cutout.py` | Local background removal (ISNet, onnxruntime) · upscale + sharpen |
| `assets/base.css` · `assets/base.js` | Shared scene styles and helpers (`CI.fit` auto-fits text, etc.) |
| `assets/templates/*.html` | The eight templates |
| `references/` | Template fields · provider comparison · freehand drawing tips (each with a `.ko.md` pair) |
| `docs/concepts-and-usage.md` | Concepts · usage · where tokens are spent · architecture (Korean: `.ko.md`) |
| `install.sh` | One-line installer |
| `bench/` | Fixed benchmark set + reference images (`codeimg.py bench`) |
| `examples/` | `demo.json` · `gallery.json` · `iso_scene.html` (isometric kit) · `bank_queue.json` (image-bank queue) |

## Check

```bash
scripts/selftest.sh          # 9 template renders (~30 s), no AI calls
scripts/selftest.sh --ai     # + one AI Horde image (minutes)
```

## License and notes

Code is under the [MIT License](LICENSE). Fonts are downloaded at setup and follow SIL OFL. Free AI images follow each model's own licence (some, e.g. FLUX.2 dev and Krea-2, are non-commercial) — check before commercial use. Prompts are sent to public services, so never include personal data.
