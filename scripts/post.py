#!/usr/bin/env python3
"""AI 그림 품질 보조(무료·내 컴퓨터): 프롬프트 프리셋 + 색 맞춤 후처리.

프롬프트 프리셋(style) — 무료 모델이 잘 따르는 검증된 화풍 문구를 붙인다
  editorial    종이 공예 느낌의 차분한 설명용 일러스트(기본)
  isometric    등각 3D 일러스트, 부드러운 그라데이션
  flat         평면 벡터 일러스트, 단순한 도형
  photo        영화 같은 사진, 얕은 심도
  watercolor   수채화
  tech         어두운 남색 바탕의 빛나는 선·입자(기술 배경)
  none         붙이지 않음
space(left | right | top | bottom | center) — 글자를 올릴 빈자리를 그 쪽에 비워 두라고 지시한다
글자: 무료 모델은 한글을 못 쓰고 영문도 틀리기 쉬우므로 기본으로 "글자 없음"을 붙인다. 글자는 템플릿(코드)으로 얹는다.

색 맞춤(grade) — {"tint": "#2563eb", "amount": 0.12, "vignette": 0.25, "grain": 0.02, "contrast": 1.05, "saturation": 1.0}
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


def build_prompt(prompt, style="editorial", space=None, text=False):
    parts = [prompt.strip().rstrip(".")]
    if style and STYLES.get(style):
        parts.append(STYLES[style])
    if space and space in SPACE:
        parts.append(SPACE[space])
    if not text:
        parts.append(NO_TEXT)
    return ", ".join(p for p in parts if p)


def grade(path, opt):
    """색 맞춤: 테마 색으로 살짝 물들이기·대비·채도·가장자리 어둡게·필름 입자. 같은 입력이면 같은 결과."""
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
        im = Image.blend(im, ImageChops.overlay(im, noise), 0.5)      # 회색(128) 중심 잡음을 겹쳐 입자만 남긴다
    im.save(path)


if __name__ == "__main__":
    import sys
    print(build_prompt(" ".join(sys.argv[1:]) or "a desk", "editorial", "left"))
