#!/usr/bin/env python3
"""Optional AI pictures (only when the user asks): public Hugging Face Spaces (Gradio API). No payment.

- Callable without login (anonymous). The free GPU (ZeroGPU) has a quota and blocks after a few runs
  → a free account read token in HF_TOKEN raises it. No paid plans or paid APIs are used.
- Prompts are sent to public Hugging Face Spaces. Never include personal or private material.
- Spaces are public demos and may change or go down. On failure switch model or use a code template.

Models (--model) — all public demos on the Hugging Face free GPU (ZeroGPU); newest/best first
  krea2       Krea-2 Turbo (8 steps) — good photo/illustration texture, fast (default)   krea/Krea-2
  flux2-klein FLUX.2 klein 9B (4 steps) — fast, follows instructions                    black-forest-labs/FLUX.2-klein-9B
  flux2       FLUX.2 dev (28 steps) — most detailed FLUX, slow, uses more quota          black-forest-labs/FLUX.2-dev
  minimax     MiniMax-H3-Image (4 MP) — highest resolution, uses the most quota          MiniMaxAI/minimax-h3-image
  qwen        Qwen-Image — follows composition/empty-space instructions, good English text  mcp-tools/Qwen-Image
  qwen-fast   Qwen-Image fast                                                            mcp-tools/Qwen-Image-Fast
  krea        FLUX.1 Krea dev (2025)                                                     mcp-tools/FLUX.1-Krea-dev
  flux        FLUX.1 schnell (2024) — fastest, lower quality                             evalstate/flux1_schnell

Free GPU quota: anonymous use blocks after a few pictures a day. A free account read token raises it to a few
GPU minutes a day (5 min per the official docs) — read from HF_TOKEN or the "Huggingface token:" line of the config
file (CODEIMG_API_CONFIG, default ~/.config/codeimage/api.config). The value is never printed.
No paid plans or paid credits are used.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SPACES = {
    "krea2": {"host": "krea-krea-2", "fn": "generate", "kind": "krea2", "steps": 8, "max": 1536},
    "flux2-klein": {"host": "black-forest-labs-flux-2-klein-9b", "fn": "generate", "kind": "klein", "steps": 4, "max": 1536},
    "flux2": {"host": "black-forest-labs-flux-2-dev", "fn": "infer", "kind": "flux2", "steps": 28, "guidance": 4, "max": 1536},
    "minimax": {"host": "minimaxai-minimax-h3-image", "fn": "generate", "kind": "minimax"},
    "qwen": {"host": "mcp-tools-qwen-image", "fn": "generate_image", "kind": "ar_neg", "steps": 16, "guidance": 4.0},
    "qwen-fast": {"host": "mcp-tools-qwen-image-fast", "fn": "generate_image", "kind": "ar", "steps": 8, "guidance": 1.0},
    "krea": {"host": "mcp-tools-flux-1-krea-dev", "fn": "infer", "kind": "wh_g", "steps": 24, "guidance": 4.5, "max": 1280},
    "flux": {"host": "evalstate-flux1-schnell", "fn": "infer", "kind": "wh", "steps": 4, "max": 1344},
}
MINIMAX_AR = {"1:1": 1, "5:4": 1.25, "4:3": 4 / 3, "3:2": 1.5, "16:9": 16 / 9, "21:9": 21 / 9, "4:5": 0.8, "3:4": 0.75, "2:3": 2 / 3, "9:16": 9 / 16}
DEFAULT_MODEL = "krea2"
QWEN_AR = {"1:1": 1, "16:9": 16 / 9, "9:16": 9 / 16, "4:3": 4 / 3, "3:4": 3 / 4, "3:2": 1.5, "2:3": 2 / 3}
UA = "codeimage-skill/1.0"


def hf_token():
    """HF_TOKEN env var → "Huggingface token:" line in the config file. None = anonymous. The value is never printed."""
    t = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")
    if t:
        return t.strip()
    cfg = Path(os.environ.get("CODEIMG_API_CONFIG", Path.home() / ".config/codeimage/api.config"))
    try:
        lines = cfg.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for i, ln in enumerate(lines):
        m = re.match(r"\s*(hugging\s*face|hf)[\w\s]*(token|key)\s*:\s*(\S*)", ln, re.I)
        if m:
            v = m.group(3) or (lines[i + 1].strip() if i + 1 < len(lines) else "")
            return v or None
    return None


def _req(url, data=None, timeout=60):
    h = {"User-Agent": UA}
    if data is not None:
        h["Content-Type"] = "application/json"
    tok = hf_token()
    if tok:
        h["Authorization"] = "Bearer " + tok
    return urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=h)


def _dims(w, h, mx):
    """Scale the requested size into the Space limit, multiples of 16."""
    k = min(1.0, mx / max(w, h))
    return max(256, int(w * k) // 16 * 16), max(256, int(h * k) // 16 * 16)


def _ar(w, h, table=None):
    table = table or QWEN_AR
    r = w / h
    return min(table, key=lambda k: abs(table[k] - r))


def generate(prompt, out, width=1920, height=1080, model=DEFAULT_MODEL, seed=None, negative=None, timeout=420):
    """Make one picture, save it to out (PNG) and return info. Raises RuntimeError on failure."""
    sp = SPACES.get(model)
    if not sp:
        raise RuntimeError(f"unknown model '{model}' — {', '.join(SPACES)}")
    rnd = seed is None
    sd = 0 if seed is None else int(seed)
    if sp["kind"] == "krea2":
        w, h = _dims(width, height, sp["max"])
        data = [prompt, negative or "", "Turbo", sp["steps"], 0.0, w, h, sd, rnd]
    elif sp["kind"] == "klein":
        w, h = _dims(width, height, sp["max"])
        data = [prompt, [], "Distilled (4 steps)", sd, rnd, w, h, sp["steps"], 1.0, False]
    elif sp["kind"] == "flux2":
        w, h = _dims(width, height, sp["max"])
        data = [prompt, [], sd, rnd, w, h, sp["steps"], sp["guidance"], True]
    elif sp["kind"] == "minimax":
        data = [prompt, [], _ar(width, height, MINIMAX_AR), "4 MP", sd, rnd, False, "low"]
    elif sp["kind"] == "wh":
        w, h = _dims(width, height, sp["max"])
        data = [prompt, sd, rnd, w, h, sp["steps"]]
    elif sp["kind"] == "wh_g":
        w, h = _dims(width, height, sp["max"])
        data = [prompt, sd, rnd, w, h, sp["guidance"], sp["steps"]]
    elif sp["kind"] == "ar_neg":
        data = [prompt, sd, rnd, _ar(width, height), negative or "text, watermark, copyright, blurry, low resolution", sp["guidance"], sp["steps"]]
    else:
        data = [prompt, sd, rnd, _ar(width, height), sp["guidance"], sp["steps"]]
    base = f"https://{sp['host']}.hf.space/gradio_api"
    t0 = time.time()
    try:
        ev = json.load(urllib.request.urlopen(_req(f"{base}/call/{sp['fn']}", {"data": data}), timeout=60))["event_id"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{model}: request rejected HTTP {e.code} — the Space may be asleep or changed")
    except Exception as e:
        raise RuntimeError(f"{model}: connection failed — {e}")
    kind, payload = None, None
    with urllib.request.urlopen(_req(f"{base}/call/{sp['fn']}/{ev}"), timeout=timeout) as r:
        for raw in r:
            line = raw.decode("utf-8", "ignore").strip()
            if line.startswith("event:"):
                kind = line[6:].strip()
            elif line.startswith("data:") and kind in ("complete", "error"):
                payload = line[5:].strip()
                break
    if kind != "complete":
        msg = payload if payload and payload != "null" else "the Space returned an error only (usually the free GPU quota, or the Space is restarting)"
        if re.search(r"quota|GPU|exceeded", msg, re.I):
            msg += (" — free GPU quota. Retry later" + ("" if hf_token() else ", or set a free Hugging Face account token (HF_TOKEN)"))
        raise RuntimeError(f"{model}: generation failed — {msg[:300]}")
    res = json.loads(payload)
    url = res[0]["url"] if isinstance(res[0], dict) else None
    if not url:
        raise RuntimeError(f"{model}: no image URL in the result")
    raw = urllib.request.urlopen(_req(url), timeout=120).read()
    from io import BytesIO
    from PIL import Image
    im = Image.open(BytesIO(raw)).convert("RGB")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    used_seed = res[1] if len(res) > 1 else sd
    return {"model": model, "space": sp["host"], "size": im.size, "seed": used_seed, "sec": round(time.time() - t0, 1)}


def fit_cover(path, width, height):
    """Centre-crop the result to the requested size (crops the overflowing side if the ratio differs)."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    k = max(width / im.width, height / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - width) // 2, (im.height - height) // 2
    im.crop((x, y, x + width, y + height)).save(path)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--seed", type=int)
    a = ap.parse_args()
    w, h = map(int, a.size.split("x"))
    print(generate(a.prompt, a.out, w, h, a.model, a.seed))
