# Optional: AI image providers — comparison and tips (researched and measured 2026-11-29)

> codeimage draws in code by default. Use this only when the user asks for an AI picture (`gen`, `render --ai`).

**English** · [한국어](providers.ko.md)

## At a glance

| Route | Account | Cost | Quality | Volume · speed | Text |
| --- | --- | --- | --- | --- | --- |
| Code templates · freehand (Chrome) | none | 0 | Template-level design; no photo texture | unlimited, 1–3 s each | exact Korean |
| Hugging Face public Spaces (anonymous) | none | 0 | best (2026 open models) | **about 3 runs a day**, 10–60 s each | some English (Qwen), no Korean |
| AI Horde (anonymous) | none | 0 | SDXL class (2024 level) + free 2× upscale | unlimited, **minutes to 20+ min** (anonymous = back of the queue) · safety-filter false positives | none |

Researched and excluded
- Pollinations: anonymous requests returned HTTP 402 (payment required) / 503 in Nov 2026.
- Gemini image models (gemini-3.1-flash-image etc.): paid ($60 per 1M output image tokens, ≈ $0.067 per 1K image).
- ChatGPT / Codex images: subscription usage (user instruction).
- Cloudflare Workers AI: daily free allowance (10,000 neurons, hundreds of FLUX.1 schnell images) but needs an account and API token — excluded because the user chose "no account". Can be added later.
- Hugging Face free account token: raises the free GPU to about 5 min/day (official docs) but requires creating a token. If wanted, provide it via the `HF_TOKEN` env var or a `Huggingface token:` line in the config file (`CODEIMG_API_CONFIG`, default `~/.config/codeimage/api.config`). The value is never printed.
- Local generation: on an Intel Mac without a GPU, current models (several GB) take minutes to tens of minutes per image on CPU → excluded from the default route (revisit on Apple Silicon or NVIDIA).

## Hugging Face models (`--model`)

| Name | Space | Character | Quota use |
| --- | --- | --- | --- |
| `krea2` (default) | krea/Krea-2 (Turbo, 8 steps) | photo / illustration texture | low |
| `flux2-klein` | black-forest-labs/FLUX.2-klein-9B (4 steps) | fast, follows instructions | low |
| `qwen` | mcp-tools/Qwen-Image | best at composition and empty-space instructions (measured), English text | medium |
| `flux2` | black-forest-labs/FLUX.2-dev (28 steps) | most detailed FLUX | high |
| `minimax` | MiniMaxAI/minimax-h3-image (4 MP) | highest resolution | high |
| `krea` · `flux` · `qwen-fast` | 2024–25 models | fallbacks | low |

- The anonymous quota is per user (IP), not per model → switching Spaces does not help. When blocked, retry hours later or use a code background (`plate`).
- Measured on one prompt (2026-11-29): Qwen-Image followed "paper texture, empty left side" about as well as paid Gemini; FLUX.1 Krea put the empty space on the wrong side; FLUX.1 schnell ignored it.
- AI Horde measured (2026-11-29): with 1,044 queued requests and 21 workers, one SDXL image waited about 20 min and came back blank (safety-filter false positive). So the default (`hf`) never falls through to Horde automatically (`auto` does).

## Quality tips

1. **Prompt in English, concretely**: subject → material/style → composition → light → colour → mood. `style` presets fill in the middle.
2. **No text in the picture** (default). Set titles and numbers with templates — free models cannot write Korean.
3. **Leave space** (`space`) on the side where template text will go. The thumbnail `image` slot puts the picture in the right column, so `space` is optional there.
4. **Several candidates** (`variants`) when quota allows → contact sheet → pick.
5. **Fix the seed** of a picture you like to reproduce it (as long as the Space/model does not change).
6. **Colour grading** (`grade`): a light tint toward the theme colour makes pictures from different providers look like one set.
7. **Size**: results are centre-cropped to the requested ratio (`fit: cover`). If nothing may be cropped, use `fit: none` and the template's `image_fit: contain`.

## Reading errors

| Message | Meaning | Action |
| --- | --- | --- |
| `ZeroGPU quota exceeded` / `the Space returned an error only` | anonymous free GPU quota | retry hours later, or `provider: horde`, or a code background |
| `request rejected HTTP 4xx/5xx` | Space asleep or changed | another `model`, later |
| `AI Horde: not done within … — cancelled` | queue too long | `--model real` (lighter) or later |
| `blank image from the safety filter` | Horde censorship false positive | change seed/wording, or Hugging Face |

## Getting more out of the small free quota
- **Cut-out instead of a new picture**: one AI picture → `cutout` (local, unlimited) → reuse the subject in many layouts.
- **Image bank**: let a daily task run `codeimg.py bank fill <queue.json> --max 3` so pictures exist before you need them; reference them as `bank:tag` / `bankcut:tag`.
- **Prompt director + routing**: structured prompts (`subject`, `light`, `camera`, `composition` …) and `model: auto` with `purpose` send each job to the model that is measured best for it.
