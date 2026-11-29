# codeimage — concepts · usage · where tokens go · architecture

**English** · [한국어](concepts-and-usage.ko.md)

![Architecture](구조도.png)

*(The diagram labels are in Korean. Purple = where Claude tokens are spent, green = runs free on your computer, orange = free external GPUs.)*

## 1. Concepts

codeimage makes images **without paying for image generation**, in three ways.

| Way | Who draws | Good at | Weak at |
| --- | --- | --- | --- |
| **Code image** | Chrome on your computer captures HTML · CSS · SVG as PNG | exact Korean, numbers, diagrams, charts, consistent design, unlimited and instant | photo or brush-stroke texture |
| **Free AI picture** | public Hugging Face Spaces (free GPU) or AI Horde (volunteer GPUs) | photos, illustration, mood | text (especially Korean), numbers, volume (anonymous quota) |
| **Composition** | AI picture in a template slot, text in code | thumbnails and covers with both strengths | — |

Principles
1. **Text always in code.** Free models cannot write Korean and misspell English, so AI is told "no text" by default and templates set titles and numbers.
2. **AI for a few hero images, code for everything else.** The anonymous Hugging Face quota is about 3 runs a day — spend it on the most important picture and make diagrams and cards in code.
3. **Same input → same image.** Templates are deterministic; AI pictures can be reproduced by noting the seed.
4. **Zero cost.** No ChatGPT/Codex images (subscription), Gemini images (paid) or account-bound free allowances.

## 2. Usage

First time
```bash
K=~/.claude/skills/codeimage/scripts
python3 $K/codeimg.py setup        # playwright-core + fonts
python3 $K/codeimg.py preflight    # Node · Chrome · fonts · a real render
```

Just ask Claude
- "Make a thumbnail for this video — title '토큰은 글자가 아니다'"
- "Turn the four DDPM steps into a flow diagram image"
- "Make this table into a bar chart image (1:1)"
- "A 9:16 shorts cover with a free AI background"

Direct commands

| Want | Command |
| --- | --- |
| One template image | `codeimg.py render --template thumbnail --data '{"title": "…", "highlight": "…"}' --size 16:9 --out thumb.png` |
| A set | `codeimg.py render spec.json` (see `examples/demo.json`, `examples/gallery.json`) |
| Free AI picture | `codeimg.py gen "English scene description" --style editorial --space left --out bg.png` |
| Several candidates | `codeimg.py gen "…" --variants 2 --out bg.png` (within the anonymous quota) |
| Freehand | `codeimg.py new scene.html` → edit → `codeimg.py render scene.html --out s.png` |
| Contact sheet | `codeimg.py sheet out --out out/_sheet.png` |
| Template fields | `codeimg.py templates` |

"AI picture → template" in one spec
```json
{"outdir": "out", "size": "16:9", "theme": {"accent": "#2563eb"},
 "shots": [
  {"id": "art", "prompt": "a glowing neural network made of paper", "style": "editorial", "model": "qwen", "seed": 7},
  {"id": "thumb", "template": "thumbnail", "data": {"title": "종이로 접은 신경망", "highlight": "신경망", "image": "@art"}}
 ]}
```
AI shots run first, then `"@art"` is replaced by that file and placed in the thumbnail's right column. Existing AI pictures are not regenerated (`--force` to redo).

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
| `assets/base.js` | `CI.run` (run after fonts load) · `CI.fit` (binary-search text fitting) · `CI.rand` (seeded random) · `CI.h`/`CI.s` (element builders) · colour mixing |
| `assets/base.css` | Colour and font variables, `--u` unit (1% of the short side), card and accent styles |
| `assets/templates/*.html` | Eight templates; the header comment documents the data fields (= `codeimg.py templates`) |
| `scripts/hf_image.py` | Calls eight public Spaces with the right argument order, downloads the result, interprets quota errors |
| `scripts/horde_image.py` | Anonymous key (0000000000) → wait → fetch, RealESRGAN ×2 |
| `scripts/post.py` | Six style presets · empty-space phrases · negative prompt · colour grading |

## 5. Limits and next options

- Anonymous Hugging Face is limited to about 3 runs a day. A free account token (no payment details) raises it to about 5 GPU minutes a day — provide it via `HF_TOKEN` or a `Huggingface token:` line in `~/.config/codeimage/api.config`.
- AI Horde is unlimited but very slow anonymously (about 20 min measured), has filter false positives and is SDXL class — only when chosen explicitly.
- Cloudflare Workers AI gives a free account (no card) hundreds of FLUX.1 schnell images a day — it can be added as a provider once an account exists.
- Some free AI models (FLUX.2 dev, Krea-2, …) have non-commercial licences. Check the model licence before commercial use.
