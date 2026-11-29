#!/usr/bin/env python3
"""AI picture quality helpers (free, local): prompt presets + colour grading.

Prompt presets (style) — tested style phrases that free models follow well
  editorial    calm explanatory illustration with a paper-craft feel (default)
  isometric    isometric 3D illustration, soft gradients
  flat         flat vector illustration, simple shapes
  photo        cinematic photograph, shallow depth of field
  watercolor   watercolour
  tech         glowing lines and particles on deep navy (tech background)
  none         add nothing
space (left | right | top | bottom | center) — asks to leave empty space on that side for text
Text: free models cannot write Korean and misspell English, so "no text" is added by default. Set text with templates (code).

Colour grade (grade) — {"tint": "#2563eb", "amount": 0.12, "vignette": 0.25, "grain": 0.02, "contrast": 1.05, "saturation": 1.0}
"""
from pathlib import Path

STYLES = {
    "editorial": "editorial illustration made of layered paper craft, soft diffused studio light, subtle realistic shadows, "
                 "muted harmonious palette, clean uncluttered composition, high detail, professional magazine quality",
    "isometric": "isometric 3D illustration, soft gradients, clean geometry, gentle global illumination, pastel palette, "
                 "crisp details, polished product render quality",
    "flat": "flat vector illustration, bold simple shapes, limited harmonious palette, crisp edges, generous whitespace, modern minimal design",
    "photo": "cinematic photograph, 35mm lens, shallow depth of field, natural soft light, rich but natural color grading, "
             "high detail, sharp focus on subject",
    "watercolor": "delicate watercolor illustration on textured paper, soft bleeding edges, airy light palette, hand-painted feel",
    "tech": "abstract technology background, glowing thin lines and particles, depth and bokeh, deep navy and cyan palette, elegant and calm",
    "none": "",
}
SPACE = {
    "left": "generous empty negative space on the left side of the frame for text, main subject placed on the right",
    "right": "generous empty negative space on the right side of the frame for text, main subject placed on the left",
    "top": "generous empty negative space at the top of the frame for text, main subject in the lower part",
    "bottom": "generous empty negative space at the bottom of the frame for text, main subject in the upper part",
    "center": "centered subject with balanced symmetric composition",
}
NO_TEXT = "no text, no letters, no words, no watermark, no logo"
NEGATIVE = "text, letters, watermark, logo, signature, blurry, low resolution, jpeg artifacts, deformed, extra fingers, cluttered"


# Prompt director: a structured prompt (dict) is joined in a fixed order that free models follow well.
FIELDS = ["subject", "action", "setting", "material", "camera", "light", "color", "composition", "mood", "detail"]
# Model routing by purpose (Hugging Face models in hf_image.SPACES)
PURPOSE_MODEL = {"composition": "qwen", "layout": "qwen", "space": "qwen", "texture": "krea2", "photo": "krea2",
                 "detail": "flux2", "fast": "flux2-klein", "hero": "minimax", "text": "qwen"}
STYLE_MODEL = {"photo": "krea2", "editorial": "qwen", "isometric": "qwen", "flat": "qwen", "watercolor": "krea2", "tech": "flux2-klein"}


def pick_model(model=None, purpose=None, style=None, space=None):
    """model "auto" (or None) → by purpose, else by style; empty-space requests go to Qwen (measured best)."""
    if model and model != "auto":
        return model
    if purpose in PURPOSE_MODEL:
        return PURPOSE_MODEL[purpose]
    if space:
        return "qwen"
    return STYLE_MODEL.get(style or "editorial", "krea2")


def join_prompt(prompt):
    if isinstance(prompt, dict):
        return ", ".join(str(prompt[k]).strip().rstrip(".") for k in FIELDS if prompt.get(k))
    return str(prompt).strip().rstrip(".")


def build_prompt(prompt, style="editorial", space=None, text=False):
    parts = [join_prompt(prompt)]
    if style and STYLES.get(style):
        parts.append(STYLES[style])
    if space and space in SPACE:
        parts.append(SPACE[space])
    if not text:
        parts.append(NO_TEXT)
    return ", ".join(p for p in parts if p)


def grade(path, opt):
    """Colour match: light tint toward the theme colour · contrast · saturation · vignette · film grain. Deterministic."""
    if not opt:
        return
    from PIL import Image, ImageEnhance, ImageChops, ImageDraw, ImageFilter
    import random
    im = Image.open(path).convert("RGB")
    if opt.get("contrast"):
        im = ImageEnhance.Contrast(im).enhance(float(opt["contrast"]))
    if opt.get("saturation"):
        im = ImageEnhance.Color(im).enhance(float(opt["saturation"]))
    if opt.get("tint"):
        c = opt["tint"].lstrip("#")
        rgb = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
        layer = Image.new("RGB", im.size, rgb)
        soft = ImageChops.soft_light(im, layer)
        im = Image.blend(im, soft, float(opt.get("amount", 0.12)) * 3)
    if opt.get("vignette"):
        w, h = im.size
        mask = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(mask)
        d.ellipse((-w * 0.15, -h * 0.15, w * 1.15, h * 1.15), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(min(w, h) * 0.18))
        dark = Image.new("RGB", (w, h), (0, 0, 0))
        im = Image.composite(im, Image.blend(im, dark, float(opt["vignette"])), mask)
    if opt.get("grain"):
        rnd = random.Random(7)
        w, h = im.size
        small = Image.new("L", (w // 2, h // 2))
        small.putdata([128 + int(rnd.gauss(0, 255 * float(opt["grain"]))) for _ in range((w // 2) * (h // 2))])
        noise = small.resize((w, h)).convert("RGB")
        im = Image.blend(im, ImageChops.overlay(im, noise), 0.5)      # overlay mid-grey (128) noise so only grain remains
    im.save(path)


if __name__ == "__main__":
    import sys
    print(build_prompt(" ".join(sys.argv[1:]) or "a desk", "editorial", "left"))
