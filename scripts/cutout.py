#!/usr/bin/env python3
"""Local, free image finishing: background removal (cutout), upscale and sharpen.

- Cutout runs on your computer with onnxruntime + the ISNet general-use model (~170 MB, MIT licence,
  from the rembg project releases). No quota, nothing is uploaded.
- Upscale is local Lanczos + unsharp mask (not an AI super-resolution — it keeps edges crisp for 2× use).

Setup (once):  codeimg.py setup --cutout     (pip install --user onnxruntime numpy + model download)
Usage:         codeimg.py cutout in.png --out subject.png [--feather 1.5] [--trim]
               codeimg.py enhance in.png --out big.png [--scale 2] [--sharpen 0.6]
"""
import os
import subprocess
import sys
from pathlib import Path

MODEL_DIR = Path(os.environ.get("CODEIMG_MODEL_DIR", Path.home() / ".cache" / "codeimage" / "models"))
MODEL = MODEL_DIR / "isnet-general-use.onnx"
MODEL_URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx"
_SESSION = None


def ensure_model(quiet=False):
    """Install onnxruntime/numpy (user site) and download the model if missing. Returns (ok, message)."""
    try:
        import numpy  # noqa: F401
        import onnxruntime  # noqa: F401
    except ImportError:
        if not quiet:
            print("… installing onnxruntime + numpy (pip --user)")
        r = subprocess.run([sys.executable, "-m", "pip", "install", "--user", "-q", "onnxruntime", "numpy"])
        if r.returncode:
            return False, "pip install onnxruntime numpy failed"
    if not (MODEL.exists() and MODEL.stat().st_size > 1e8):
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        if not quiet:
            print(f"… downloading the cutout model (~170 MB) → {MODEL}")
        import shutil
        import urllib.request
        tmp = MODEL.with_name(MODEL.name + ".part")
        try:   # Python download (no curl needed — same on macOS, Linux and Windows)
            with urllib.request.urlopen(urllib.request.Request(MODEL_URL, headers={"User-Agent": "codeimage"}), timeout=900) as r, open(tmp, "wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            tmp.replace(MODEL)
        except Exception as e:
            tmp.unlink(missing_ok=True)
            return False, f"model download failed: {e}"
    return True, str(MODEL)


def _session():
    global _SESSION
    if _SESSION is None:
        import onnxruntime as ort
        ok, msg = ensure_model(quiet=True)
        if not ok:
            raise RuntimeError(msg + " — run: codeimg.py setup --cutout")
        _SESSION = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])
    return _SESSION


def mask_of(im):
    """Foreground probability mask (PIL 'L', same size as im)."""
    import numpy as np
    from PIL import Image
    sess = _session()
    x = im.convert("RGB").resize((1024, 1024), Image.BILINEAR)
    a = np.asarray(x, dtype=np.float32) / 255.0
    a = (a - 0.5) / 1.0                                   # ISNet general-use normalisation
    a = a.transpose(2, 0, 1)[None]
    out = sess.run(None, {sess.get_inputs()[0].name: a})[0][0, 0]
    lo, hi = float(out.min()), float(out.max())
    m = (out - lo) / (hi - lo + 1e-8)
    return Image.fromarray((m * 255).astype("uint8")).convert("L").resize(im.size, Image.LANCZOS)


def cutout(src, out, feather=1.2, trim=True, threshold=0.0):
    """Remove the background → transparent PNG. trim crops to the subject with a small margin."""
    from PIL import Image, ImageFilter
    im = Image.open(src).convert("RGBA")
    m = mask_of(im)
    if threshold:
        m = m.point(lambda v: 0 if v < threshold * 255 else v)
    if feather:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    im.putalpha(m)
    if trim:
        box = m.point(lambda v: 255 if v > 24 else 0).getbbox()
        if box:
            pad = int(max(im.size) * 0.02)
            box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
            im = im.crop(box)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    cover = sum(1 for v in m.getdata() if v > 128) / (m.width * m.height)
    return {"size": im.size, "subject_share": round(cover, 3)}


def enhance(src, out, scale=2.0, sharpen=0.6):
    """Local upscale (Lanczos) + unsharp mask. Keeps alpha."""
    from PIL import Image, ImageFilter
    im = Image.open(src)
    mode = "RGBA" if im.mode in ("RGBA", "LA") or "transparency" in im.info else "RGB"
    im = im.convert(mode)
    if scale and scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    if sharpen:
        rgb = im.convert("RGB").filter(ImageFilter.UnsharpMask(radius=2, percent=int(120 * sharpen), threshold=2))
        if mode == "RGBA":
            rgb.putalpha(im.getchannel("A"))
        im = rgb
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return {"size": im.size}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    print(cutout(a.src, a.out))
