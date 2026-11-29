#!/usr/bin/env python3
"""무료 AI 이미지 ②: AI Horde(자원봉사 GPU 네트워크, aihorde.net). 계정·결제 없이 익명 키로 부른다.

- 한도 대신 대기열: 익명 요청은 순서가 뒤라 한 장에 몇 분~20분 이상 걸린다(2026-11-29 실측: 대기 1,044건·작업자 21명일 때
  약 20분 기다린 뒤 안전 필터 오탐으로 빈 그림). 장수 제한은 없지만 불안정 → 자동 대체에 넣지 않고 직접 고를 때만 쓴다.
- 모델은 커뮤니티가 올린 SDXL·SD1.5·FLUX schnell 계열. 최신 2026 모델(Krea-2·FLUX.2)보다는 한 단계 아래.
  → 무료 확대(RealESRGAN ×2)를 붙여 해상도를 올리고, 글자는 그림에 넣지 말고 코드(템플릿)로 얹는다.
- 프롬프트는 공개 자원봉사 작업자에게 전달된다. 개인 정보·비공개 자료를 넣지 않는다. 성인 그림은 거른다(censor_nsfw).

모델(--model) 별칭
  photo    Juggernaut XL — 사진 느낌(사람·사물·실내)
  illust   AlbedoBase XL (SDXL) — 일러스트·디자인·배경
  real     ICBINP - I Can't Believe It's Not Photography — 사실적 사진(SD1.5, 빠름)
  flux     Flux.1-Schnell fp8 (Compact) — 지시를 잘 따르지만 대기열이 길다
  그 밖의 이름은 그대로 모델 이름으로 쓴다(목록: horde_image.py --models)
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
    """모델이 잘 그리는 크기(약 1메가픽셀, 64의 배수)로 맞춘다. 결과는 나중에 요청 크기로 자른다."""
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
        raise RuntimeError(f"AI Horde 거절 HTTP {e.code}: {e.read()[:300].decode('utf-8', 'ignore')}")
    rid = j["id"]
    last = None
    while time.time() - t0 < timeout:
        c = _call(f"/generate/check/{rid}")
        if c.get("done"):
            break
        if c.get("faulted") or not c.get("is_possible", True):
            raise RuntimeError("AI Horde: 이 설정을 처리할 작업자가 없다(다른 model 로)")
        msg = f"대기 {c.get('queue_position', '?')}번째 · 예상 {c.get('wait_time', '?')}초"
        if log and msg != last and int(time.time() - t0) % 30 < 6:
            log(f"    … {name}: {msg}")
            last = msg
        time.sleep(6)
    else:
        try:
            urllib.request.urlopen(urllib.request.Request(f"{API}/generate/status/{rid}", headers=H, method="DELETE"), timeout=30)
        except Exception:
            pass
        raise RuntimeError(f"AI Horde: {timeout}초 안에 끝나지 않아 취소했다")
    s = _call(f"/generate/status/{rid}")
    if not s.get("generations"):
        raise RuntimeError("AI Horde: 결과가 비었다(검열·작업자 오류)")
    g = s["generations"][0]
    if g.get("censored"):
        raise RuntimeError("AI Horde: 안전 필터에 걸려 빈 그림이 왔다 — 프롬프트를 바꿀 것")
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
            print(f"{n:50} 작업자 {c:3} · 예상 {e}초")
        sys.exit()
    w, h = map(int, a.size.split("x"))
    print(generate(a.prompt, a.out, w, h, a.model, a.seed, upscale=not a.no_upscale))
