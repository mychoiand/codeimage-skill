# codeimage — concepts · usage · where tokens go · architecture

**English** · [한국어](concepts-and-usage.ko.md)

![Architecture](구조도.png)

*(The diagram labels are in Korean and predate the 3D/shader helpers. Purple = where Claude tokens are spent, green = runs on your computer, orange = the optional AI path.)*

## 1. Concepts

codeimage **draws images in code**. Claude writes a scene; the Chrome on your computer draws it and saves a PNG. Nothing leaves the computer.

| Layer | What the browser does | Good for |
| --- | --- | --- |
| **HTML · CSS** | layout, exact Korean type, cards, chips, CSS-3D transforms | titles, cards, device mockups |
| **SVG** | vector shapes, isometric drawings, filters (textures, lighting), sketch lines | diagrams, icons, paper/linen/marble surfaces |
| **Canvas 2D** | pixel effects | bokeh, stars, light rays, glows |
| **WebGL shaders** | per-pixel maths on the GPU | aurora, silk, nebula, liquid metal, gradient mesh, contour backgrounds |
| **three.js (WebGL 3D)** | real 3D with soft shadows, reflections, glossy/metal/emissive materials | objects, products, small worlds, 3D icons |
| *Optional AI* | a public Hugging Face Space, only when you ask | photo-real people, painted illustration |

Principles
1. **Code by default.** Every route above except the last runs locally, is unlimited and instant, and needs no account.
2. **Text always in code.** Titles and numbers are HTML, so Korean is exact.
3. **Same input → same image.** Every helper takes a `seed`.
4. **No network at render time.** Fonts and three.js are installed locally once.

## 2. Usage

First time
```bash
K=~/codeimage-skill/scripts
python3 $K/codeimg.py setup        # playwright-core + three.js + fonts
python3 $K/codeimg.py preflight    # Node · Chrome · three.js · fonts · a real render · WebGL
```

Just ask Claude
- "Make a thumbnail for this video — title '토큰은 글자가 아니다'"
- "Turn the four DDPM steps into a flow diagram image"
- "A 3D illustration of a small server room for the cover"
- "Show our dashboard on a laptop and a phone, with hand-drawn notes"
- "A dark aurora background for a 9:16 shorts cover"

Direct commands

| Want | Command |
| --- | --- |
| One template image | `codeimg.py render --template thumbnail --data '{"title": "…", "highlight": "…"}' --size 16:9 --out thumb.png` |
| Shader background | `codeimg.py render --template plate --data '{"style": "aurora"}' --theme '{"mode": "dark"}' --out bg.png` |
| A set | `codeimg.py render spec.json` (see `examples/gallery.json`) |
| 3D / mockup / sketch scene | copy `examples/three_scene.html` or `examples/fx_scene.html` → edit → `codeimg.py render scene.html --out s.png` |
| Freehand | `codeimg.py new scene.html` → edit → `codeimg.py render scene.html --out s.png` |
| Contact sheet | `codeimg.py sheet out --out out/_sheet.png` |
| Template fields | `codeimg.py templates` |
| Optional AI picture | `codeimg.py gen "English scene description" --style photo --out bg.png`, or `render spec.json --ai` |

## 3. Where tokens are spent

Making pictures (Chrome rendering, external free GPUs, colour grading) **spends no Claude tokens.** Tokens are spent only when Claude reads, writes and looks. Rough figures (1 Korean character ≈ 0.85 token, ~3.5 Latin characters ≈ 1 token):

| Step | What | ≈ tokens | How to reduce |
| --- | --- | --- | --- |
| ① Read the skill | SKILL.md | ~1,700 input | keep it short; details live in references, read only when needed |
| ① References | providers ~1,200 · templates ~850 · freehand ~720 | when needed | `codeimg.py templates` prints the same fields |
| ② Plan | spec.json | 300–1,000 output | use templates — only data is written |
| ② Freehand | scene HTML/SVG | 2,000–6,000 output per scene | prefer templates; edit only the changed part |
| ③ Run report | render/gen lines | 100–500 input | look only at `△` warnings |
| ④ Review | reading an image | ~1,600 per image (1568 px) | **one contact sheet** for nine images (~1,600) |
| AI generation | external GPU | 0 Claude tokens | only the prompt string (50–150 tokens) is in the command |

Example — thumbnail + flow + bar chart set (3 templates, 1 AI picture): skill 1,700 + spec 800 + report 300 + contact-sheet review 1,600 ≈ **4,400 tokens**. Drawing each scene freehand and reviewing images one by one ≈ 1,700 + 3×4,000 + 4×1,600 ≈ **20,000 tokens**.

External "usage" (not tokens): Hugging Face anonymous free GPU time and run count (~3 a day, resets after hours); AI Horde has no cost but anonymous requests wait at the back of the queue.

## 4. Architecture

```
user request
   │
Claude ─ read SKILL.md → choose route → write spec.json / scene HTML → run codeimg.py → review a contact sheet with Read
   │
codeimg.py (your computer)
   ├─ AI route:   post.build_prompt (style · empty space · no text)
   │              → hf_image.py ── HTTPS (Gradio API: /gradio_api/call/<fn> → event stream) ── Hugging Face public Space (ZeroGPU)
   │              → (only when chosen) horde_image.py ── HTTPS (/api/v2/generate/async → check → status) ── AI Horde
   │              → PNG → fit_cover (crop to ratio) → grade (PIL colour match)
   ├─ Code route: templates/*.html · scene.html + base.css · base.js · fonts.css
   │              → assemble (fills {{DATA}} {{THEME}} {{W}} {{H}}, "@id" → file URL) → .build/*.html
   │              → render.mjs (Playwright → system Chrome headless; preload fonts → CI.run → CI.fit) → PNG
   └─ Review:     sheet (PIL) → one image
```

| File | Role |
| --- | --- |
| `scripts/codeimg.py` | Entry point: parses the spec, AI shots first → template shots, resolves "@id", reports |
| `scripts/render.mjs` | Takes a job list (JSON), launches Chrome once for many shots, waits for `CI.done`, returns warnings/errors/overflow as one JSON line each |
| `assets/base.js` | `CI.run` (run after fonts load) · `CI.fit` (binary-search text fitting) · `CI.rand` (seeded random) · `CI.h`/`CI.s` (element builders) · colour mixing · kit parts; loads fx.js and an import map for the local three.js |
| `assets/gl-core.js` | Shared GPU core (`window.CIGL`): shader presets with time (`u_time`) and the three.js kit — used by `fx.js` here and by the studio skill's video engine (`GL.background`, `GL.three`) |
| `assets/fx.js` | `CI.shader` (WebGL2) · `CI.three` (three.js 3D) · `CI.texture` (SVG filters) · `CI.bokeh`/`stars`/`rays` (Canvas) · `CI.mockup` (CSS 3D) · `CI.sketch` |
| `assets/base.css` | Colour and font variables, `--u` unit (1% of the short side), card and accent styles |
| `assets/templates/*.html` | Eight templates; the header comment documents the data fields (= `codeimg.py templates`) |
| `scripts/hf_image.py` (optional AI) | Calls eight public Spaces with the right argument order, downloads the result, interprets quota errors |
| `scripts/horde_image.py` (optional AI) | Anonymous key (0000000000) → wait → fetch, RealESRGAN ×2 |
| `scripts/post.py` (optional AI) | Six style presets · empty-space phrases · negative prompt · colour grading |

## 5. Limits

- Code cannot draw photo-real people or painterly brush work; for that the optional AI path exists.
- WebGL uses the computer's GPU (a software fallback works too, slower). Very heavy 3D scenes take a few seconds each.

Optional AI only:

- Anonymous Hugging Face is limited to about 3 runs a day. A free account token (no payment details) raises it to about 5 GPU minutes a day — provide it via `HF_TOKEN` or a `Huggingface token:` line in `~/.config/codeimage/api.config`.
- AI Horde is unlimited but very slow anonymously (about 20 min measured), has filter false positives and is SDXL class — only when chosen explicitly.
- Cloudflare Workers AI gives a free account (no card) hundreds of FLUX.1 schnell images a day — it can be added as a provider once an account exists.
- Some free AI models (FLUX.2 dev, Krea-2, …) have non-commercial licences. Check the model licence before commercial use.
