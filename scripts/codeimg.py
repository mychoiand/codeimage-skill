#!/usr/bin/env python3
"""codeimage — draw images in code.
Scenes are written in HTML · CSS · SVG and captured as PNG by the local headless Chrome. No external service.
Optional, only when asked: AI pictures from public Hugging Face Spaces (`gen`, or spec AI shots with `render --ai`),
which can then sit in a template slot with the text set in code.

Usage
  codeimg.py preflight                              check Node · playwright-core · Chrome · fonts · a real render
  codeimg.py setup                                  install playwright-core + fetch fonts (once)
  codeimg.py templates                              list templates and their data fields
  codeimg.py new <scene.html> [--size 16:9]         blank scene (HTML) for freehand drawing
  codeimg.py render <spec.json> [--only a,b] [--ai] [--force]   render a shot list (code shots; AI shots only with --ai)
  codeimg.py render <scene.html> [--size 16:9] [--out x.png] [--data '{..}'] [--theme '{..}']
  codeimg.py render --template thumbnail --data '{"title": "…"}' [--size 1:1] [--out x.png]
  codeimg.py gen "<English scene description>" --out x.png   (optional AI picture) [--size 16:9] [--provider hf|horde|auto] [--model qwen]
                 [--style editorial] [--space left] [--variants 3] [--seed 7] [--grade '{..}']
  codeimg.py sheet <folder|png…> --out sheet.png    contact sheet for review (many images in one)
  codeimg.py cutout in.png --out subject.png        remove the background locally (transparent PNG)
  codeimg.py enhance in.png --out big.png [--scale 2]   local upscale + sharpen
  codeimg.py bank add|list|fill …                   image bank (tags) — use in data as "bank:tag1,tag2"
  codeimg.py bench                                  fixed benchmark set vs reference images (bench/)

spec.json
{
  "outdir": "out", "size": "16:9", "scale": 2,
  "theme": {"mode": "light", "accent": "#2563eb", "accent2": "#f59e0b", "font": "sans"},
  "shots": [
    {"id": "art", "prompt": "…", "style": "editorial", "space": "left", "model": "qwen", "variants": 1, "grade": {"tint": "#2563eb"}},
    {"id": "thumb", "template": "thumbnail", "data": {"title": "…", "highlight": "…", "image": "@art"}},
    {"id": "s03", "html": "scenes/s03.html", "data": {…}, "theme": {"mode": "dark"}, "transparent": true}
  ]
}
Size names: 16:9(1920×1080) 9:16(1080×1920) 1:1(1080) 4:5(1080×1350) 4:3(1600×1200) og(1200×630) yt(1280×720) a4(1240×1754)
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
TEMPLATES = ASSETS / "templates"
SCRIPTS = SKILL / "scripts"
SIZES = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "4:3": (1600, 1200),
         "og": (1200, 630), "yt": (1280, 720), "a4": (1240, 1754)}
FONT_CACHE = Path(os.environ.get("CODEIMG_FONT_CACHE", Path.home() / ".cache" / "studio" / "fonts"))   # same cache as the studio skill
FONTS_CSS = Path.home() / ".cache" / "codeimage" / "fonts.css"
PRETENDARD_URL = "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/woff2/PretendardVariable.woff2"
GOOGLE_CSS = ("https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@500;700;900&family=Black+Han+Sans"
              "&family=Anton&family=JetBrains+Mono:wght@400;500;700&display=block")
DEFAULT_THEME = {"mode": "light", "accent": "#2563eb", "accent2": "#f59e0b", "accent3": "#10b981", "font": "sans"}


def die(msg, code=1):
    print("✗ " + msg, file=sys.stderr)
    sys.exit(code)


# ── runtime ──────────────────────────────────────────────
WIN = os.name == "nt"


def node_bin():
    pf = [os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    win = [str(Path(d) / sub / "node.exe") for d in pf if d for sub in ("nodejs", r"Programs\nodejs")] if WIN else []
    for c in (os.environ.get("CODEIMG_NODE"), shutil.which("node"), str(Path.home() / ".local/node/bin/node"),
              "/opt/homebrew/bin/node", "/usr/local/bin/node", *win):
        if c and Path(c).exists():
            return c
    return None


def npm_bin():
    n = node_bin()
    for name in (("npm.cmd", "npm") if WIN else ("npm",)):   # Windows needs npm.cmd (the plain "npm" file is a shell script)
        if n and (Path(n).parent / name).exists():
            return str(Path(n).parent / name)
    return shutil.which("npm")


def chrome_path():
    """System Chrome (or Chromium) location, or None. CODEIMG_CHROME_PATH wins."""
    env = os.environ.get("CODEIMG_CHROME_PATH")
    if env:
        return env if Path(env).exists() else None
    cands = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if os.environ.get(k):
            cands.append(str(Path(os.environ[k]) / "Google" / "Chrome" / "Application" / "chrome.exe"))
    for c in cands:
        if Path(c).exists():
            return c
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        if shutil.which(n):
            return shutil.which(n)
    return None


def download(url, dest, timeout=90):
    """Download with Python only (no curl needed — works the same on macOS, Linux and Windows)."""
    import urllib.request
    dest = Path(dest)
    tmp = dest.with_name(dest.name + ".part")
    try:
        # a plain agent string makes Google Fonts answer with one TTF per weight (a modern browser string gets
        # hundreds of woff2 slices split by unicode-range, which this simple @font-face writer does not keep)
        req = urllib.request.Request(url, headers={"User-Agent": "codeimage/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
        tmp.replace(dest)
        return dest.stat().st_size > 0
    except Exception:
        tmp.unlink(missing_ok=True)
        return False


# ── fonts: shared cache with the studio skill, downloaded if missing (all SIL OFL) ──
def cached(url, suffix):
    FONT_CACHE.mkdir(parents=True, exist_ok=True)
    key = FONT_CACHE / (hashlib.sha1(url.encode()).hexdigest()[:20] + suffix)
    if not (key.exists() and key.stat().st_size):
        if not download(url, key) or not key.exists() or not key.stat().st_size:
            key.unlink(missing_ok=True)
            return None
    return key


def ensure_fonts(quiet=False):
    faces, notes = [], []
    font_dirs = [Path.home() / "Library/Fonts", Path("/Library/Fonts"), Path.home() / ".local/share/fonts", Path("/usr/share/fonts"),
                 Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts", Path(os.environ.get("LOCALAPPDATA", "~")) / "Microsoft/Windows/Fonts"]
    local = [p for d in font_dirs if d.exists() for p in d.glob("PretendardVariable.*")]
    pv = local[0] if local else cached(PRETENDARD_URL, ".woff2")
    if pv:
        faces.append(("Pretendard", "45 920", pv, "woff2" if pv.suffix == ".woff2" else "truetype"))
    else:
        notes.append("could not get Pretendard — falling back to the system sans-serif")
    css = cached(GOOGLE_CSS, ".css")
    if css:
        for block in re.findall(r"@font-face\s*{(.*?)}", css.read_text(encoding="utf-8", errors="ignore"), re.S):
            fam = re.search(r"font-family:\s*'([^']+)'", block)
            wt = re.search(r"font-weight:\s*(\d+)", block)
            url = re.search(r"url\((https://[^)]+)\)", block)
            if not (fam and wt and url):
                continue
            f = cached(url.group(1), ".ttf")
            if f:
                faces.append((fam.group(1), wt.group(1), f, "truetype"))
            else:
                notes.append(f"{fam.group(1)} {wt.group(1)} download failed")
    else:
        notes.append("could not get Google Fonts (Noto Serif KR · Black Han Sans · Anton · JetBrains Mono)")
    FONTS_CSS.parent.mkdir(parents=True, exist_ok=True)
    lines = ["/* written by codeimg.py — font files point at the shared cache */"]
    for fam, wt, path, fmt in faces:
        lines.append(f'@font-face {{ font-family: "{fam}"; src: url("{path.as_uri()}") format("{fmt}"); '
                     f'font-weight: {wt}; font-display: block; }}')
    FONTS_CSS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not quiet:
        fams = sorted({f[0] for f in faces})
        print(f"✓ {len(faces)} font faces ({', '.join(fams)}) → {FONTS_CSS}")
        for n in notes:
            print("  △ " + n)
    return faces


# ── scene HTML assembly ─────────────────────────────────
def parse_size(s):
    if not s:
        return SIZES["16:9"]
    if s in SIZES:
        return SIZES[s]
    m = re.fullmatch(r"(\d+)[x×](\d+)", str(s))
    if not m:
        die(f"unknown size '{s}' — use {', '.join(SIZES)} or WxH like 1600x900")
    return int(m.group(1)), int(m.group(2))


def js_json(v):
    return json.dumps(v, ensure_ascii=False).replace("</", "<\\/")


def assemble(src_html: Path, data, theme, w, h, build: Path):
    if not FONTS_CSS.exists():
        ensure_fonts(quiet=True)
    text = src_html.read_text(encoding="utf-8")
    rep = {"{{ASSETS}}": ASSETS.as_uri(), "{{FONTS_CSS}}": FONTS_CSS.as_uri(), "{{DATA}}": js_json(data or {}),
           "{{THEME}}": js_json(theme), "{{W}}": str(w), "{{H}}": str(h)}
    for k, v in rep.items():
        text = text.replace(k, v)
    if "base.js" not in text:
        print(f"  △ {src_html.name}: does not load base.js (start from `codeimg.py new` to get size, theme and CI.run)")
    # add <base> so relative image paths in a freehand scene resolve against its own folder
    if "<base " not in text and "<head>" in text:
        text = text.replace("<head>", f'<head>\n<base href="{src_html.parent.as_uri()}/">', 1)
    build.parent.mkdir(parents=True, exist_ok=True)
    build.write_text(text, encoding="utf-8")
    return build


def template_info(p: Path):
    m = re.search(r"<!--\s*codeimage-template\s*(.*?)-->", p.read_text(encoding="utf-8"), re.S)
    return m.group(1).strip() if m else ""


# ── render ──────────────────────────────────────────────
def run_jobs(jobs):
    node = node_bin()
    if not node:
        die("node not found — install Node 18+ or set CODEIMG_NODE")
    if not (SCRIPTS / "node_modules" / "playwright-core").exists():
        die("playwright-core missing — run: codeimg.py setup")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=jobs[0]["out_dir"]) as f:
        json.dump([{k: v for k, v in j.items() if k != "out_dir"} for j in jobs], f, ensure_ascii=False)
        jf = f.name
    env = dict(os.environ)
    if not env.get("CODEIMG_CHROME_PATH") and chrome_path():
        env["CODEIMG_CHROME_PATH"] = chrome_path()   # the exact browser found by preflight (Chrome or Chromium, any OS)
    p = subprocess.Popen([node, str(SCRIPTS / "render.mjs"), jf], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", env=env)
    results = []
    for line in p.stdout:
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        results.append(r)
        mark = "✓" if r["ok"] and not r.get("warn") and not r.get("errors") and not r.get("overflow") else ("△" if r["ok"] else "✗")
        print(f"{mark} {r['id']:<14} {r['ms'] / 1000:4.1f}s  {r['out']}")
        for w in r.get("warn", []):
            print(f"    △ {w}")
        for e in r.get("errors", [])[:5]:
            print(f"    ✗ {e[:300]}")
        if r.get("overflow"):
            print("    △ content overflows the canvas (scroll size > viewport)")
    err = p.stderr.read()
    p.wait()
    os.unlink(jf)
    if p.returncode not in (0, None) and not results:
        die(err.strip() or "render failed")
    return results


def resolve_refs(v, outdir, base=None):
    """Turn image references in data into file URLs the browser can load.
    "@shotId" → that shot's PNG in the same spec · relative paths (image extensions) → absolute, relative to the spec folder."""
    if isinstance(v, str) and (v.startswith("bank:") or v.startswith("bankcut:")):
        cut = v.startswith("bankcut:")
        hit = bank_find([t.strip() for t in v.split(":", 1)[1].split(",") if t.strip()], cut=cut)
        if not hit:
            print(f"  △ {v}: nothing in the image bank with these tags")
            return v
        return Path(hit["path"]).as_uri()
    if isinstance(v, str) and v.startswith("@") and re.fullmatch(r"@[\w.-]+", v):
        p = outdir / f"{v[1:]}.png"
        if not p.exists():
            print(f"  - {v}: no image yet (AI shot skipped without --ai, or the shot failed) — rendering without it")
            return None
        return p.as_uri()
    if isinstance(v, str) and re.search(r"\.(png|jpe?g|webp|svg|gif)$", v, re.I) and not re.match(r"^[a-z]+://", v, re.I):
        p = Path(v).expanduser()
        if not p.is_absolute():
            p = ((base or Path.cwd()) / p).resolve()
        if not p.exists():
            print(f"  △ image file not found: {p}")
        return p.as_uri()
    if isinstance(v, dict):
        return {k: resolve_refs(x, outdir, base) for k, x in v.items()}
    if isinstance(v, list):
        return [resolve_refs(x, outdir, base) for x in v]
    return v


# ── image bank: pictures made earlier (free quota is small), reused by tags ──
BANK = Path(os.environ.get("CODEIMG_BANK", Path.home() / ".cache" / "codeimage" / "bank"))


def bank_index():
    f = BANK / "index.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def bank_add(src, tags, meta=None):
    import datetime
    BANK.mkdir(parents=True, exist_ok=True)
    idx = bank_index()
    bid = f"{datetime.datetime.now():%Y%m%d-%H%M%S}-{len(idx):03d}"
    dst = BANK / f"{bid}{Path(src).suffix or '.png'}"
    shutil.copy2(src, dst)
    cut = Path(src).with_name(Path(src).stem + "_cut.png")
    item = {"id": bid, "path": str(dst), "tags": sorted({t.lower() for t in tags if t}), **(meta or {})}
    if cut.exists():
        cdst = BANK / f"{bid}_cut.png"
        shutil.copy2(cut, cdst)
        item["cut"] = str(cdst)
    idx.append(item)
    (BANK / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  ⇢ bank {bid} [{', '.join(item['tags'])}]")
    return item


def bank_find(tags, cut=False):
    want = {t.lower() for t in tags}
    hits = [i for i in bank_index() if want <= set(i["tags"])]
    if cut:
        hits = [dict(i, path=i["cut"]) for i in hits if i.get("cut")]
    return hits[-1] if hits else None


def cmd_bank(a):
    sys.path.insert(0, str(SCRIPTS))
    if a.action == "add":
        for f in a.files:
            bank_add(f, [t.strip() for t in (a.tags or "").split(",")])
    elif a.action == "list":
        want = {t.strip().lower() for t in (a.tags or "").split(",") if t.strip()}
        rows = [i for i in bank_index() if want <= set(i["tags"])]
        for i in rows:
            print(f"{i['id']}  [{', '.join(i['tags'])}]  {'cut ' if i.get('cut') else ''}{i.get('model', '')}  {i['path']}")
        print(f"{len(rows)} images in {BANK}")
    elif a.action == "fill":
        # queue.json: {"size": "16:9", "items": [{"prompt": …, "tags": [...], "style": …, "space": …, "cutout": true}]}
        # Generates items in order until the free quota stops it; done items are marked so the next run continues.
        q = Path(a.files[0])
        spec = json.loads(q.read_text(encoding="utf-8"))
        w, h = parse_size(spec.get("size", "16:9"))
        tmp = BANK / "_work"
        tmp.mkdir(parents=True, exist_ok=True)
        made = 0
        for i, it in enumerate(spec["items"]):
            if it.get("done"):
                continue
            sid = f"q{i:03d}"
            ok = run_ai(sid, {**it, "bank": it.get("tags", [])}, w, h, tmp, True)
            if not ok:
                print("stopped (probably the free quota) — the next run continues from here")
                break
            it["done"] = True
            made += 1
            q.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
            if a.max and made >= a.max:
                break
        left = sum(1 for it in spec["items"] if not it.get("done"))
        print(f"bank fill: {made} new · {left} left in the queue")


def run_ai(sid, s, w, h, outdir, force):
    """Free AI picture. provider: hf (public Hugging Face Space, default) | horde (AI Horde, slow) | auto (hf → horde when blocked).
    No provider needs payment or an account. Existing files are skipped.
    s: prompt · style (post.STYLES) · space (left·right·top·bottom·center) · text (allow text in the picture, default false)
       model · horde_model · seed · negative · variants (candidates, default 1) · grade (colour match) · fit (cover | none) · upscale (horde)"""
    import hf_image
    import horde_image
    import post
    out = outdir / f"{sid}.png"
    if out.exists() and not force:
        print(f"- {sid:<14} exists (use --force to redo)  {out}")
        return True
    prov = s.get("provider", "hf")
    order = {"hf": ["hf"], "horde": ["horde"], "auto": ["hf", "horde"]}.get(prov)
    if not order:
        print(f"✗ {sid:<14} unknown provider '{prov}' — hf | horde | auto")
        return False
    prompt = post.build_prompt(s["prompt"], s.get("style", "editorial"), s.get("space"), s.get("text", False))
    model = post.pick_model(s.get("model"), s.get("purpose"), s.get("style"), s.get("space"))
    negative = s.get("negative") or (None if s.get("text") else post.NEGATIVE)
    n = max(1, int(s.get("variants", 1)))
    base_seed = s.get("seed")
    made = []
    for v in range(n):
        target = out if v == 0 else outdir / f"{sid}_v{v + 1}.png"
        seed = None if base_seed is None else int(base_seed) + v
        errs = []
        for p in order:
            try:
                if p == "hf":
                    info = hf_image.generate(prompt, str(target), w, h, model, seed, negative)
                else:
                    hm = s.get("horde_model") or (s.get("model") if prov == "horde" and s.get("model") else
                                                   ("photo" if s.get("style") == "photo" else "illust"))
                    info = horde_image.generate(prompt, str(target), w, h, hm, seed, negative, upscale=s.get("upscale", True), log=print)
                if s.get("fit", "cover") == "cover":
                    hf_image.fit_cover(target, w * int(s.get("scale", 1)), h * int(s.get("scale", 1)))
                post.grade(target, s.get("grade"))
                if s.get("enhance"):
                    import cutout as cut
                    e = s["enhance"] if isinstance(s["enhance"], dict) else {}
                    cut.enhance(target, target, e.get("scale", 1.5), e.get("sharpen", 0.6))
                print(f"✓ {target.stem:<14} {info['sec']:5.1f}s  {target}  [{p}:{info['model']} seed {info.get('seed')}]")
                if s.get("cutout"):
                    import cutout as cut
                    cp = target.with_name(target.stem + "_cut.png")
                    ci = cut.cutout(target, cp)
                    print(f"  ✂ {cp.name}  subject {int(ci['subject_share'] * 100)}% of the frame  (use as \"@{target.stem}_cut\")")
                if s.get("bank"):
                    bank_add(target, s["bank"] if isinstance(s["bank"], list) else [t.strip() for t in str(s["bank"]).split(",")],
                             {"prompt": prompt, "model": info["model"], "seed": info.get("seed")})
                made.append(target)
                break
            except Exception as e:
                errs.append(str(e))
                if p != order[-1]:
                    print(f"  △ {target.stem}: {p} failed → trying the next provider ({str(e)[:120]})")
        else:
            print(f"✗ {target.stem:<14} " + " / ".join(errs)[:400])
            if prov == "hf":
                print("    → if the free quota is used up: retry in a few hours, use a code background (template plate), or --provider horde (slow: minutes to 20+ min anonymously)")
    if n > 1 and made:
        print(f"  → {len(made)} candidates: compare them with codeimg.py sheet and keep the best as {sid}.png")
    return bool(made) and out.exists()


def cmd_gen(a):
    sys.path.insert(0, str(SCRIPTS))
    w, h = parse_size(a.size)
    out = Path(a.out).resolve()
    ok = run_ai(out.stem, {"prompt": a.prompt, "provider": a.provider, "model": a.model, "seed": a.seed, "negative": a.negative,
                           "style": a.style, "space": a.space, "text": a.text, "variants": a.variants,
                           "purpose": a.purpose, "cutout": a.cutout, "bank": a.bank,
                           "grade": json.loads(a.grade) if a.grade else None, "fit": "none" if a.keep else "cover"},
                w, h, out.parent, True)
    if ok:
        print("Open the result and check it by eye (fingers, odd objects, text-like smudges). --seed reproduces the same picture")
    sys.exit(0 if ok else 1)


def cmd_render(a):
    jobs = []
    base_theme = dict(DEFAULT_THEME)
    if a.target and a.target.endswith(".json"):
        sys.path.insert(0, str(SCRIPTS))
        sp = Path(a.target).resolve()
        spec = json.loads(sp.read_text(encoding="utf-8"))
        outdir = (sp.parent / spec.get("outdir", "out")).resolve()
        outdir.mkdir(parents=True, exist_ok=True)
        base_theme.update(spec.get("theme", {}))
        only = set(a.only.split(",")) if a.only else None
        shots = [s for s in spec["shots"] if not only or s["id"] in only]
        pre_res = []
        # 1) optional AI pictures (prompt) — only with --ai; an existing file is reused without any call
        ai_fail, ai_skip = [], []
        for s in shots:
            if "prompt" in s:
                w, h = parse_size(s.get("size", spec.get("size")))
                if not getattr(a, "ai", False):
                    if (outdir / f"{s['id']}.png").exists():
                        print(f"- {s['id']:<14} AI picture already here, reused (no call)")
                    else:
                        ai_skip.append(s["id"])
                        print(f"- {s['id']:<14} AI shot skipped (code only by default; add --ai to generate)")
                    continue
                if not run_ai(s["id"], s, w, h, outdir, a.force):
                    ai_fail.append(s["id"])
        # 2) code scenes (template · html). A shot whose data uses "@id" of another code shot (e.g. a plate as a
        #    card background) renders after it, so shots are rendered in dependency stages.
        def build_job(s):
            w, h = parse_size(s.get("size", spec.get("size")))
            theme = {**base_theme, **s.get("theme", {})}
            if s.get("transparent"):
                theme["transparent"] = True
            if "template" in s:
                src = TEMPLATES / f"{s['template']}.html"
                if not src.exists():
                    die(f"{s['id']}: no template '{s['template']}' (see codeimg.py templates)")
            else:
                src = (sp.parent / s["html"]).resolve()
                if not src.exists():
                    die(f"{s['id']}: {src} not found")
            build = assemble(src, resolve_refs(s.get("data", {}), outdir, sp.parent), theme, w, h, outdir / ".build" / f"{s['id']}.html")
            return {"id": s["id"], "html": str(build), "out": str(outdir / f"{s['id']}.png"), "width": w, "height": h,
                    "scale": s.get("scale", spec.get("scale", a.scale)), "transparent": bool(s.get("transparent")),
                    "out_dir": str(outdir)}
        code = [s for s in shots if "prompt" not in s]
        ids = {s["id"] for s in code}
        deps = {s["id"]: {i for i in re.findall(r'"@([\w.-]+)"', json.dumps(s.get("data", {}))) if i in ids and i != s["id"]} for s in code}
        done, stages, left = set(), [], list(code)
        while left:
            ready = [s for s in left if deps[s["id"]] <= done] or left   # a cycle falls back to one stage
            stages.append(ready)
            done |= {s["id"] for s in ready}
            left = [s for s in left if s["id"] not in done]
        for st in stages[:-1]:
            pre_res += run_jobs([build_job(s) for s in st])
        jobs = [build_job(s) for s in stages[-1]] if stages else []
    else:
        if a.template:
            src = TEMPLATES / f"{a.template}.html"
            if not src.exists():
                die(f"no template '{a.template}' (see codeimg.py templates)")
            sid = a.template
        elif a.target:
            src = Path(a.target).resolve()
            if not src.exists():
                die(f"{src} not found")
            sid = src.stem
        else:
            die("give a spec.json, a scene HTML, or --template")
        w, h = parse_size(a.size)
        theme = {**base_theme, **(json.loads(a.theme) if a.theme else {})}
        if a.transparent:
            theme["transparent"] = True
        out = Path(a.out).resolve() if a.out else (src.parent if not a.template else Path.cwd()) / f"{sid}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        # build file named after the output (not the template), so parallel renders into one folder do not overwrite each other
        build = assemble(src, resolve_refs(json.loads(a.data) if a.data else {}, out.parent, Path.cwd()), theme, w, h, out.parent / ".build" / f"{out.stem}.html")
        jobs.append({"id": sid, "html": str(build), "out": str(out), "width": w, "height": h, "scale": a.scale,
                     "transparent": a.transparent, "out_dir": str(out.parent)})
    ai_fail = locals().get("ai_fail", [])
    ai_skip = locals().get("ai_skip", [])
    pre_res = locals().get("pre_res", [])
    if not jobs and not pre_res:
        if a.target and a.target.endswith(".json"):
            print(f"\nspec has AI shots only — failed: {', '.join(ai_fail) or 'none'}" + (f" · skipped (no --ai): {', '.join(ai_skip)}" if ai_skip else ""))
            sys.exit(1 if ai_fail else 0)
        die("nothing to render")
    if jobs:
        Path(jobs[0]["out_dir"]).mkdir(parents=True, exist_ok=True)
    res = pre_res + (run_jobs(jobs) if jobs else [])
    bad = [r["id"] for r in res if not r["ok"]] + ai_fail
    warn = [r["id"] for r in res if r["ok"] and (r.get("warn") or r.get("errors") or r.get("overflow"))]
    ok_n = sum(1 for r in res if r["ok"])
    print(f"\nDone {ok_n}/{len(res)}" + (f" · AI failed: {', '.join(ai_fail)}" if ai_fail else "") + (f" · AI skipped (no --ai): {', '.join(ai_skip)}" if ai_skip else "") + (f" · warnings: {', '.join(warn)}" if warn else "") +
          " — open the PNGs (or codeimg.py sheet) and check them by eye")
    if bad:
        sys.exit(1)


SCAFFOLD = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<!-- codeimage scene. codeimg.py render fills in {{…}}. Size unit var(--u) = 1% of the short side. -->
<link rel="stylesheet" href="{{FONTS_CSS}}">
<link rel="stylesheet" href="{{ASSETS}}/base.css">
<script>window.__CI_DATA = {{DATA}}; window.__CI_THEME = {{THEME}}; window.__CI_W = {{W}}; window.__CI_H = {{H}};</script>
<script src="{{ASSETS}}/base.js"></script>
<style>
  /* styles for this scene */
  .title { position: absolute; left: calc(var(--u) * 7); top: calc(var(--u) * 8); width: 60%; height: calc(var(--u) * 30); font-size: calc(var(--u) * 9); }
</style>
</head><body><div id="stage">
  <!-- static elements go here; background shapes in SVG -->
  <svg class="fill" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <circle cx="88" cy="20" r="34" fill="var(--accent)" opacity=".12"></circle>
  </svg>
  <div class="title display fit" id="title"></div>
</div>
<script>
CI.run(() => {
  const { data, h, s, u } = CI;
  const t = document.getElementById('title');
  t.append(...CI.mark(data.title || 'Scene title', data.highlight));
  CI.fit(t, { max: u * 9, min: u * 3.5 });
});
</script>
</body></html>
"""


def cmd_new(a):
    p = Path(a.path)
    if p.exists() and not a.force:
        die(f"{p} exists (use --force to overwrite)")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(SCAFFOLD, encoding="utf-8")
    w, h = parse_size(a.size)
    print(f"✓ {p} — edit the scene, then: codeimg.py render {p} --size {a.size or '16:9'}   ({w}×{h})")


def cmd_templates(a):
    for p in sorted(TEMPLATES.glob("*.html")):
        info = template_info(p)
        print(f"■ {p.stem}\n  " + "\n  ".join(info.splitlines()) + "\n")


def cmd_sheet(a):
    from PIL import Image, ImageDraw, ImageFont
    files = []
    for t in a.items:
        t = Path(t)
        files += sorted(f for f in t.iterdir() if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")) if t.is_dir() else [t]
    files = [f for f in files if f.resolve() != Path(a.out).resolve()]
    if not files:
        die("no PNGs to collect")
    cols = a.cols or min(4, len(files))
    cw = a.width
    thumbs = []
    for f in files:
        im = Image.open(f).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        for y in range(0, im.size[1], 24):                       # transparent PNGs on a checkerboard
            for x in range(0, im.size[0], 24):
                if (x // 24 + y // 24) % 2:
                    bg.paste((228, 228, 228, 255), (x, y, x + 24, y + 24))
        im = Image.alpha_composite(bg, im).convert("RGB")
        im.thumbnail((cw, cw * 2))
        thumbs.append((f.name, im))
    rows = [thumbs[i:i + cols] for i in range(0, len(thumbs), cols)]
    pad, lab = 16, 30
    H = sum(max(t[1].size[1] for t in r) + lab + pad for r in rows) + pad
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, H), (30, 32, 36))
    d = ImageDraw.Draw(sheet)
    font = None
    for fp in (Path.home() / "Library/Fonts/PretendardVariable.ttf", Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
               Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/malgun.ttf",
               Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"), Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
               *sorted(FONT_CACHE.glob("*.ttf"))):
        if fp.exists():
            try:
                font = ImageFont.truetype(str(fp), 18)
                break
            except OSError:
                pass
    y = pad
    for r in rows:
        x = pad
        for name, im in r:
            d.text((x, y + 4), name, fill=(220, 220, 220), font=font)
            sheet.paste(im, (x, y + lab))
            x += cw + pad
        y += max(t[1].size[1] for t in r) + lab + pad
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print(f"✓ {a.out} ({len(files)} images)")


def cmd_cutout(a):
    sys.path.insert(0, str(SCRIPTS))
    import cutout as cut
    r = cut.cutout(a.src, a.out, a.feather, not a.no_trim)
    print(f"✓ {a.out}  {r['size'][0]}×{r['size'][1]} · subject {int(r['subject_share'] * 100)}% of the frame")


def cmd_enhance(a):
    sys.path.insert(0, str(SCRIPTS))
    import cutout as cut
    r = cut.enhance(a.src, a.out, a.scale, a.sharpen)
    print(f"✓ {a.out}  {r['size'][0]}×{r['size'][1]}")


def cmd_bench(a):
    """Fixed benchmark set: render bench/spec.json and put it next to the reference images (e.g. Codex) in one sheet."""
    import datetime
    bench = SKILL / "bench"
    out = bench / "out" / f"{datetime.datetime.now():%Y%m%d-%H%M}"
    spec = json.loads((bench / "spec.json").read_text(encoding="utf-8"))
    spec["outdir"] = str(out)
    for sh in spec["shots"]:
        if "html" in sh:
            sh["html"] = str((bench / sh["html"]).resolve())
    tmp = out / "spec.json"
    out.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    a2 = argparse.Namespace(target=str(tmp), template=None, data=None, theme=None, size=None, out=None, only=None,
                            scale=1, transparent=False, force=a.force, ai=False)
    try:
        cmd_render(a2)
    except SystemExit:
        pass
    pair = out / "pair"
    pair.mkdir(exist_ok=True)
    for t in spec.get("topics", []):
        mine, ref = out / f"{t}.png", bench / "reference" / f"{t}.jpg"
        if mine.exists():
            shutil.copy2(mine, pair / f"{t}_A_codeimage.png")
        if ref.exists():
            shutil.copy2(ref, pair / f"{t}_B_reference.jpg")
    a3 = argparse.Namespace(items=[str(pair)], out=str(out / "bench_sheet.png"), cols=2, width=900)
    cmd_sheet(a3)
    print(f"Open {out / 'bench_sheet.png'} and compare topic by topic (left codeimage · right reference)")


def cmd_setup(a):
    npm = npm_bin()
    if not npm:
        die("npm not found (install Node 18+)")
    env = dict(os.environ, PATH=str(Path(npm).parent) + os.pathsep + os.environ.get("PATH", ""))
    r = subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=SCRIPTS, env=env)
    if r.returncode:
        die("npm install failed")
    ensure_fonts()
    if getattr(a, "cutout", False):
        sys.path.insert(0, str(SCRIPTS))
        import cutout as cut
        ok, msg = cut.ensure_model()
        print(("✓ cutout model ready: " if ok else "✗ cutout setup failed: ") + msg)
    print("✓ Ready — verify with: codeimg.py preflight")


SELFTEST_SHOTS = [
    {"id": "thumb", "template": "thumbnail", "data": {"kicker": "점검", "title": "코드로 그린 썸네일", "highlight": "코드", "subtitle": "글자는 상자에 맞춰 줄어든다", "number": "42"}},
    {"id": "thumb_t", "template": "thumbnail", "size": "9:16", "theme": {"mode": "dark"}, "data": {"title": "세로 썸네일", "number": "9:16"}},
    {"id": "plate", "template": "plate", "data": {"style": "waves", "seed": 1}},
    {"id": "flow", "template": "flow", "data": {"title": "흐름", "steps": [{"label": "하나", "note": "첫 단계"}, {"label": "둘", "note": "둘째"}, {"label": "셋", "note": "셋째"}], "active": 2}},
    {"id": "bars", "template": "bars", "size": "1:1", "data": {"title": "막대", "bars": [{"label": "A", "value": 3}, {"label": "B", "value": 5}]}},
    {"id": "compare", "template": "compare", "data": {"title": "비교", "columns": [{"title": "왼쪽", "items": ["가", "나"]}, {"title": "오른쪽", "items": ["다", "라"]}], "pick": 2}},
    {"id": "stat", "template": "stat", "size": "4:5", "data": {"value": "95%", "label": "큰 숫자"}},
    {"id": "quote", "template": "quote", "data": {"quote": "한 문장 강조", "by": "점검"}},
    {"id": "list", "template": "list", "data": {"title": "목록", "items": ["하나", "둘", "셋"]}},
    {"id": "shader", "template": "plate", "data": {"style": "gradient", "seed": 2, "texture": "paper"}},
    {"id": "aurora", "template": "plate", "theme": {"mode": "dark"}, "data": {"style": "aurora", "seed": 3}},
    {"id": "three", "html": "EXAMPLES/three_scene.html"},
    {"id": "fx", "html": "EXAMPLES/fx_scene.html"},
]


def cmd_selftest(a):
    """Cross-platform self-test (same on macOS, Linux and Windows): 13 renders, no external calls."""
    r = subprocess.run([sys.executable, str(Path(__file__)), "preflight"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print(r.stdout + r.stderr)
        die("preflight failed — run codeimg.py preflight")
    with tempfile.TemporaryDirectory(prefix=".selftest.", dir=SKILL) as td:
        shots = json.loads(json.dumps(SELFTEST_SHOTS).replace("EXAMPLES", (SKILL / "examples").as_posix()))
        spec = Path(td) / "spec.json"
        spec.write_text(json.dumps({"outdir": "out", "scale": 1, "shots": shots}, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run([sys.executable, str(Path(__file__)), "render", str(spec)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = r.stdout + r.stderr
        print("\n".join(out.strip().splitlines()[-2:]))
        n = len(list((Path(td) / "out").glob("*.png")))
        bad = [l for l in out.splitlines() if l.startswith("✗") or "△ " in l]
        if n != len(shots) or bad:
            print(f"✗ PNG {n}/{len(shots)} · warnings/failures {len(bad)}")
            print("\n".join(bad))
            sys.exit(1)
        print(f"✓ {n} renders (9 templates · 2 shader plates · 3D · mockup/sketch) · 0 warnings")
        if a.ai:
            r = subprocess.run([sys.executable, str(Path(__file__)), "gen", "a small potted plant on a wooden desk, soft morning light",
                                "--provider", "horde", "--model", "real", "--size", "1:1", "--out", str(Path(td) / "ai.png")])
            print("✓ one AI Horde image" if r.returncode == 0 else "✗ AI Horde failed")
            if r.returncode:
                sys.exit(1)
    print("✓ selftest done")


def cmd_preflight(a):
    ok = True

    def row(name, good, note=""):
        nonlocal ok
        ok &= bool(good)
        print(f"  {'✓' if good else '✗'} {name:<22} {note}")
    n = node_bin()
    ver = subprocess.run([n, "--version"], capture_output=True, text=True).stdout.strip() if n else ""
    row("Node 18+", n and ver and int(ver.lstrip("v").split(".")[0]) >= 18, f"{n or 'missing'} {ver}")
    row("playwright-core", (SCRIPTS / "node_modules" / "playwright-core").exists(), "if missing: codeimg.py setup")
    row("three.js (3D)", (SCRIPTS / "node_modules" / "three" / "build").exists(), "if missing: codeimg.py setup")
    chrome = chrome_path()
    row("Chrome", chrome, chrome or "install Google Chrome, or set CODEIMG_CHROME_PATH")
    faces = ensure_fonts(quiet=True)
    fams = sorted({f[0] for f in faces})
    row("Fonts", "Pretendard" in fams, ", ".join(fams) or "missing")
    try:
        import PIL  # noqa: F401
        row("Pillow (sheets)", True)
    except ImportError:
        row("Pillow (sheets)", False, "pip install pillow")
    if ok and (SCRIPTS / "node_modules" / "playwright-core").exists():
        with tempfile.TemporaryDirectory(dir=SKILL) as td:
            out = Path(td) / "t.png"
            build = assemble(TEMPLATES / "stat.html", {"value": "42", "label": "check"}, dict(DEFAULT_THEME), 400, 300, Path(td) / "t.html")
            gl = assemble(TEMPLATES / "plate.html", {"style": "gradient"}, dict(DEFAULT_THEME), 400, 300, Path(td) / "g.html")
            res = run_jobs([{"id": "test render", "html": str(build), "out": str(out), "width": 400, "height": 300, "scale": 1,
                             "transparent": False, "out_dir": td},
                            {"id": "webgl", "html": str(gl), "out": str(Path(td) / "g.png"), "width": 400, "height": 300, "scale": 1,
                             "transparent": False, "out_dir": td}])
            row("Real render", res and res[0]["ok"] and out.exists())
            row("WebGL (shaders, 3D)", len(res) > 1 and res[1]["ok"] and not res[1].get("warn"), "; ".join(res[1].get("warn", []))[:80] if len(res) > 1 else "")
    print("Ready" if ok else "Fix the missing items and run preflight again")
    sys.exit(0 if ok else 1)


def main():
    for s in (sys.stdout, sys.stderr):   # ✓ △ ✗ and Korean on any console (Windows defaults to a legacy code page)
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight").set_defaults(fn=cmd_preflight)
    p = sub.add_parser("selftest", help="render 13 scenes (templates, shader plates, 3D, mockup/sketch) and check for warnings")
    p.add_argument("--ai", action="store_true", help="also try one optional AI Horde image (slow)")
    p.set_defaults(fn=cmd_selftest)
    p = sub.add_parser("setup")
    p.add_argument("--cutout", action="store_true", help="also install onnxruntime + the local background-removal model (~170 MB)")
    p.set_defaults(fn=cmd_setup)
    p = sub.add_parser("cutout", help="remove the background locally → transparent PNG")
    p.add_argument("src")
    p.add_argument("--out", required=True)
    p.add_argument("--feather", type=float, default=1.2)
    p.add_argument("--no-trim", action="store_true")
    p.set_defaults(fn=cmd_cutout)
    p = sub.add_parser("enhance", help="local upscale + sharpen")
    p.add_argument("src")
    p.add_argument("--out", required=True)
    p.add_argument("--scale", type=float, default=2)
    p.add_argument("--sharpen", type=float, default=0.6)
    p.set_defaults(fn=cmd_enhance)
    p = sub.add_parser("bank", help="image bank: add · list · fill (from a prompt queue)")
    p.add_argument("action", choices=["add", "list", "fill"])
    p.add_argument("files", nargs="*")
    p.add_argument("--tags")
    p.add_argument("--max", type=int, help="fill: stop after this many new images")
    p.set_defaults(fn=cmd_bank)
    p = sub.add_parser("bench", help="render the fixed benchmark set next to the reference images")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_bench)
    sub.add_parser("templates").set_defaults(fn=cmd_templates)
    p = sub.add_parser("new")
    p.add_argument("path")
    p.add_argument("--size")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_new)
    p = sub.add_parser("render")
    p.add_argument("target", nargs="?")
    p.add_argument("--template")
    p.add_argument("--data")
    p.add_argument("--theme")
    p.add_argument("--size")
    p.add_argument("--out")
    p.add_argument("--only")
    p.add_argument("--scale", type=float, default=2)
    p.add_argument("--transparent", action="store_true")
    p.add_argument("--ai", action="store_true", help="also run the spec's AI shots (public Hugging Face Space); off by default")
    p.add_argument("--force", action="store_true", help="regenerate AI pictures that already exist")
    p.set_defaults(fn=cmd_render)
    p = sub.add_parser("gen", help="optional: one AI picture (public Hugging Face Space)")
    p.add_argument("prompt")
    p.add_argument("--out", required=True)
    p.add_argument("--provider", default="hf", help="hf (default) | horde (slow) | auto (hf → horde when blocked)")
    p.add_argument("--model", help="hf: krea2 | flux2-klein | flux2 | minimax | qwen | qwen-fast | krea | flux · horde: illust | photo | real | flux")
    p.add_argument("--size", default="16:9")
    p.add_argument("--seed", type=int)
    p.add_argument("--negative")
    p.add_argument("--keep", action="store_true", help="keep the returned image as is (no crop to the requested size)")
    p.add_argument("--style", default="editorial", help="editorial | isometric | flat | photo | watercolor | tech | none")
    p.add_argument("--space", help="side to leave empty for text: left | right | top | bottom | center")
    p.add_argument("--text", action="store_true", help="allow text in the picture (default: no text — set text with templates)")
    p.add_argument("--variants", type=int, default=1, help="number of candidates (name_v2, _v3 …)")
    p.add_argument("--purpose", help="model routing when --model is auto/empty: composition | texture | detail | fast | hero")
    p.add_argument("--cutout", action="store_true", help="also save <name>_cut.png with the background removed (local)")
    p.add_argument("--bank", help="also store the picture in the image bank with these comma-separated tags")
    p.add_argument("--grade", help='colour match JSON, e.g. \'{"tint": "#2563eb", "amount": 0.1, "vignette": 0.2}\'')
    p.set_defaults(fn=cmd_gen)
    p = sub.add_parser("sheet")
    p.add_argument("items", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--cols", type=int)
    p.add_argument("--width", type=int, default=480)
    p.set_defaults(fn=cmd_sheet)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
