#!/usr/bin/env python3
"""Optional AI pictures (2, only when the user asks): AI Horde (volunteer GPU network, aihorde.net). Called anonymously, no account or payment.

- A queue instead of a quota: anonymous requests are served last, minutes to 20+ minutes per image (measured
  2026-11-29: 1,044 queued, 21 workers → ~20 min wait, then a blank image from a filter false positive). Unlimited but
  unreliable → not an automatic fallback; only when chosen explicitly.
- Community SDXL · SD1.5 · FLUX schnell models, a step below 2026 models (Krea-2 · FLUX.2)
  → free RealESRGAN ×2 upscale is added; never put text in the picture, set it with code templates.
- Prompts go to public volunteer workers. No personal or private material. Adult content is filtered (censor_nsfw).

Model aliases (--model)
  photo    Juggernaut XL — photographic (people, objects, interiors)
  illust   AlbedoBase XL (SDXL) — illustration, design, backgrounds
  real     ICBINP - I Can't Believe It's Not Photography — realistic photo (SD1.5, fast)
  flux     Flux.1-Schnell fp8 (Compact) — follows instructions, long queue
  Any other name is used as a model name as is (list: horde_image.py --models)
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://aihorde.net/api/v2"
H = {"apikey": "0000000000", "Client-Agent": "codeimage-skill:1.0:anonymous", "Content-Type": "application/json",
     "User-Agent": "codeimage-skill/1.0"}
ALIAS = {"photo": "Juggernaut XL", "illust": "AlbedoBase XL (SDXL)", "real": "ICBINP - I Can't Believe It's Not Photography",
         "flux": "Flux.1-Schnell fp8 (Compact)"}
SDXL = {"Juggernaut XL", "AlbedoBase XL (SDXL)", "AlbedoBase XL 3.1"}


def _call(path, body=None, timeout=60):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None, headers=H)
    return json.load(urllib.request.urlopen(r, timeout=timeout))


def _dims(w, h, model):
    """Fit to the size the model draws well (~1 MP, multiples of 64); cropped to the requested size later."""
    target = 1024 * 1024 if (model in SDXL or "Flux" in model) else 768 * 768
    k = (target / (w * h)) ** 0.5
    return max(512, int(w * k) // 64 * 64), max(512, int(h * k) // 64 * 64)


def models():
    d = sorted(_call("/status/models?type=image"), key=lambda m: -m.get("count", 0))
    return [(m["name"], m.get("count", 0), m.get("eta", 0)) for m in d]


def generate(prompt, out, width=1920, height=1080, model="illust", seed=None, negative=None, upscale=True, timeout=1500, log=print):
    name = ALIAS.get(model, model)
    w, h = _dims(width, height, name)
    flux = "Flux" in name
    params = {"width": w, "height": h, "n": 1, "steps": 4 if flux else 28, "cfg_scale": 1 if flux else 6,
              "sampler_name": "k_euler" if flux else "k_dpmpp_2m", "karras": not flux}
    if seed is not None:
        params["seed"] = str(seed)
    if upscale:
        params["post_processing"] = ["RealESRGAN_x2plus"]
    full = prompt if not negative or flux else f"{prompt} ### {negative}"
    t0 = time.time()
    try:
        j = _call("/generate/async", {"prompt": full, "params": params, "models": [name], "nsfw": False, "censor_nsfw": True,
                                       "r2": True, "shared": False, "trusted_workers": False})
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"AI Horde rejected HTTP {e.code}: {e.read()[:300].decode('utf-8', 'ignore')}")
    rid = j["id"]
    last = None
    while time.time() - t0 < timeout:
        c = _call(f"/generate/check/{rid}")
        if c.get("done"):
            break
        if c.get("faulted") or not c.get("is_possible", True):
            raise RuntimeError("AI Horde: no worker can handle this request (try another model)")
        msg = f"queue position {c.get('queue_position', '?')} · ~{c.get('wait_time', '?')} s"
        if log and msg != last and int(time.time() - t0) % 30 < 6:
            log(f"    … {name}: {msg}")
            last = msg
        time.sleep(6)
    else:
        try:
            urllib.request.urlopen(urllib.request.Request(f"{API}/generate/status/{rid}", headers=H, method="DELETE"), timeout=30)
        except Exception:
            pass
        raise RuntimeError(f"AI Horde: not done within {timeout} s — cancelled")
    s = _call(f"/generate/status/{rid}")
    if not s.get("generations"):
        raise RuntimeError("AI Horde: empty result (censorship or worker error)")
    g = s["generations"][0]
    if g.get("censored"):
        raise RuntimeError("AI Horde: blank image from the safety filter — change the prompt")
    raw = urllib.request.urlopen(urllib.request.Request(g["img"], headers={"User-Agent": H["User-Agent"]}), timeout=120).read()
    from io import BytesIO
    from PIL import Image
    im = Image.open(BytesIO(raw)).convert("RGB")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return {"model": name, "size": im.size, "seed": g.get("seed"), "worker": g.get("worker_name"), "sec": round(time.time() - t0, 1)}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--model", default="illust")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--no-upscale", action="store_true")
    ap.add_argument("--models", action="store_true")
    a = ap.parse_args()
    if a.models:
        for n, c, e in models()[:40]:
            print(f"{n:50} workers {c:3} · ~{e} s")
        sys.exit()
    w, h = map(int, a.size.split("x"))
    print(generate(a.prompt, a.out, w, h, a.model, a.seed, upscale=not a.no_upscale))
