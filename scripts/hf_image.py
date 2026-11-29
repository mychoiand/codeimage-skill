#!/usr/bin/env python3
"""무료 AI 이미지: Hugging Face 공개 Space(Gradio API)로 그림을 만든다. 결제 없음.

- 로그인 없이(익명) 부를 수 있다. 무료 GPU(ZeroGPU) 사용 한도가 있어 많이 쓰면 잠시 막힌다
  → 환경 변수 HF_TOKEN(무료 계정의 read 토큰)을 넣으면 한도가 늘어난다. 유료 플랜·유료 API 는 쓰지 않는다.
- 프롬프트는 Hugging Face 의 공개 Space 로 전송된다. 개인 정보·비공개 자료를 프롬프트에 넣지 않는다.
- Space 는 공개 데모라 바뀌거나 내려갈 수 있다. 실패하면 다른 model 로 바꾸거나 코드 그리기(템플릿)를 쓴다.

모델(--model) — 모두 Hugging Face 무료 GPU(ZeroGPU)에서 도는 공개 데모. 위쪽이 2026년 최신·고품질
  krea2       Krea-2 Turbo(8단계) — 사진·일러스트 질감이 좋고 빠름(기본)        krea/Krea-2
  flux2-klein FLUX.2 klein 9B(4단계) — 빠르고 지시를 잘 따름                   black-forest-labs/FLUX.2-klein-9B
  flux2       FLUX.2 dev(28단계) — 가장 정교한 FLUX, 느리고 한도를 많이 씀       black-forest-labs/FLUX.2-dev
  minimax     MiniMax-H3-Image(4MP) — 최고 해상도·품질, 한 장에 한도를 많이 씀   MiniMaxAI/minimax-h3-image
  qwen        Qwen-Image — 구도·여백 지시를 잘 따르고 영문 글자에 강함           mcp-tools/Qwen-Image
  qwen-fast   Qwen-Image 빠른 판                                               mcp-tools/Qwen-Image-Fast
  krea        FLUX.1 Krea dev(2025)                                            mcp-tools/FLUX.1-Krea-dev
  flux        FLUX.1 schnell(2024) — 가장 빠름, 품질은 낮은 편                  evalstate/flux1_schnell

무료 GPU 한도: 로그인 없이(익명)는 하루 몇 장이면 막힌다. Hugging Face 무료 계정의 read 토큰을 주면
하루 GPU 몇 분(공식 문서 기준 무료 5분)으로 늘어난다 — 토큰은 HF_TOKEN 환경 변수 또는
설정 파일(CODEIMG_API_CONFIG, 기본 ~/.config/codeimage/api.config)의 "Huggingface token:" 줄에서 읽는다(값은 출력하지 않는다).
유료 플랜·유료 크레딧은 쓰지 않는다.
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
    """HF_TOKEN 환경 변수 → 설정 파일의 Huggingface token 줄. 없으면 None(익명). 값은 어디에도 출력하지 않는다."""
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
    """요청 크기를 Space 한도 안으로 줄이고 16의 배수로."""
    k = min(1.0, mx / max(w, h))
    return max(256, int(w * k) // 16 * 16), max(256, int(h * k) // 16 * 16)


def _ar(w, h, table=None):
    table = table or QWEN_AR
    r = w / h
    return min(table, key=lambda k: abs(table[k] - r))


def generate(prompt, out, width=1920, height=1080, model=DEFAULT_MODEL, seed=None, negative=None, timeout=420):
    """그림 한 장을 만들어 out(PNG)으로 저장하고, 결과 정보를 돌려준다. 실패하면 RuntimeError."""
    sp = SPACES.get(model)
    if not sp:
        raise RuntimeError(f"모르는 model '{model}' — {', '.join(SPACES)}")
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
        raise RuntimeError(f"{model}: 요청 거절 HTTP {e.code} — Space 가 잠들었거나 바뀌었을 수 있다")
    except Exception as e:
        raise RuntimeError(f"{model}: 접속 실패 — {e}")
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
        msg = payload if payload and payload != "null" else "Space 가 오류만 돌려줬다(대개 무료 GPU 한도 초과 또는 Space 재시작 중)"
        if re.search(r"quota|GPU|exceeded", msg, re.I):
            msg += (" — 무료 GPU 한도. 잠시 뒤 다시" + ("" if hf_token() else ", 또는 Hugging Face 무료 계정 토큰 지정(HF_TOKEN)"))
        raise RuntimeError(f"{model}: 생성 실패 — {msg[:300]}")
    res = json.loads(payload)
    url = res[0]["url"] if isinstance(res[0], dict) else None
    if not url:
        raise RuntimeError(f"{model}: 결과에 그림 주소가 없다")
    raw = urllib.request.urlopen(_req(url), timeout=120).read()
    from io import BytesIO
    from PIL import Image
    im = Image.open(BytesIO(raw)).convert("RGB")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    used_seed = res[1] if len(res) > 1 else sd
    return {"model": model, "space": sp["host"], "size": im.size, "seed": used_seed, "sec": round(time.time() - t0, 1)}


def fit_cover(path, width, height):
    """결과를 요청한 크기로 가운데 맞춰 자른다(비율이 다르면 넘치는 쪽을 잘라냄)."""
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
