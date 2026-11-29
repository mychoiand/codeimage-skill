#!/usr/bin/env python3
"""codeimage — 결제 없이 이미지를 만든다. ① 코드 그림: 장면을 HTML·CSS·SVG 로 그려 헤드리스 Chrome 으로 PNG
② 무료 AI 그림: Hugging Face 공개 Space(익명 무료 GPU) → 막히면 AI Horde(자원봉사 GPU). 둘을 합쳐 AI 그림 위에 글자를 코드로 얹는다.

사용법
  codeimg.py preflight                              Node·playwright-core·Chrome·글꼴·실제 렌더 점검
  codeimg.py setup                                  playwright-core 설치 + 글꼴 확보(처음 한 번)
  codeimg.py templates                              템플릿 목록과 data 항목
  codeimg.py new <scene.html> [--size 16:9]         직접 그릴 장면의 빈 틀(HTML)
  codeimg.py render <spec.json> [--only a,b] [--force]   샷 목록 렌더(AI 샷 먼저 → 템플릿·HTML 샷)
  codeimg.py render <scene.html> [--size 16:9] [--out x.png] [--data '{..}'] [--theme '{..}']
  codeimg.py render --template thumbnail --data '{"title": "…"}' [--size 1:1] [--out x.png]
  codeimg.py gen "<영어 장면 묘사>" --out x.png [--size 16:9] [--provider auto|hf|horde] [--model qwen]
                 [--style editorial] [--space left] [--variants 3] [--seed 7] [--grade '{..}']
  codeimg.py sheet <폴더|png…> --out sheet.png      검수용 모아 보기(이미지 한 장으로 여러 장 확인)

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
크기 이름: 16:9(1920×1080) 9:16(1080×1920) 1:1(1080) 4:5(1080×1350) 4:3(1600×1200) og(1200×630) yt(1280×720) a4(1240×1754)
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
FONT_CACHE = Path(os.environ.get("CODEIMG_FONT_CACHE", Path.home() / ".cache" / "studio" / "fonts"))   # studio 와 같은 캐시
FONTS_CSS = Path.home() / ".cache" / "codeimage" / "fonts.css"
PRETENDARD_URL = "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/woff2/PretendardVariable.woff2"
GOOGLE_CSS = ("https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@500;700;900&family=Black+Han+Sans"
              "&family=Anton&family=JetBrains+Mono:wght@400;500;700&display=block")
DEFAULT_THEME = {"mode": "light", "accent": "#2563eb", "accent2": "#f59e0b", "accent3": "#10b981", "font": "sans"}


def die(msg, code=1):
    print("✗ " + msg, file=sys.stderr)
    sys.exit(code)


# ── 실행 환경 ─────────────────────────────────────────────
def node_bin():
    for c in (os.environ.get("CODEIMG_NODE"), shutil.which("node"), str(Path.home() / ".local/node/bin/node"),
              "/opt/homebrew/bin/node", "/usr/local/bin/node"):
        if c and Path(c).exists():
            return c
    return None


def npm_bin():
    n = node_bin()
    if n and (Path(n).parent / "npm").exists():
        return str(Path(n).parent / "npm")
    return shutil.which("npm")


# ── 글꼴: studio 와 같은 공용 캐시를 쓰고 없으면 내려받는다(모두 SIL OFL) ──
def cached(url, suffix):
    FONT_CACHE.mkdir(parents=True, exist_ok=True)
    key = FONT_CACHE / (hashlib.sha1(url.encode()).hexdigest()[:20] + suffix)
    if not (key.exists() and key.stat().st_size):
        r = subprocess.run(["curl", "-sfL", "--max-time", "90", "-A", "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36",
                            "-o", str(key), url], capture_output=True)
        if r.returncode != 0 or not key.exists() or not key.stat().st_size:
            key.unlink(missing_ok=True)
            return None
    return key


def ensure_fonts(quiet=False):
    faces, notes = [], []
    local = [p for d in (Path.home() / "Library/Fonts", Path("/Library/Fonts")) if d.exists() for p in d.glob("PretendardVariable.*")]
    pv = local[0] if local else cached(PRETENDARD_URL, ".woff2")
    if pv:
        faces.append(("Pretendard", "45 920", pv, "woff2" if pv.suffix == ".woff2" else "truetype"))
    else:
        notes.append("Pretendard 를 못 구함 — 시스템 고딕으로 대체")
    css = cached(GOOGLE_CSS, ".css")
    if css:
        for block in re.findall(r"@font-face\s*{(.*?)}", css.read_text(errors="ignore"), re.S):
            fam = re.search(r"font-family:\s*'([^']+)'", block)
            wt = re.search(r"font-weight:\s*(\d+)", block)
            url = re.search(r"url\((https://[^)]+)\)", block)
            if not (fam and wt and url):
                continue
            f = cached(url.group(1), ".ttf")
            if f:
                faces.append((fam.group(1), wt.group(1), f, "truetype"))
            else:
                notes.append(f"{fam.group(1)} {wt.group(1)} 내려받기 실패")
    else:
        notes.append("Google Fonts(Noto Serif KR·Black Han Sans·Anton·JetBrains Mono) 를 못 구함")
    FONTS_CSS.parent.mkdir(parents=True, exist_ok=True)
    lines = ["/* codeimg.py 가 만든다. 글꼴 파일은 공용 캐시를 가리킨다. */"]
    for fam, wt, path, fmt in faces:
        lines.append(f'@font-face {{ font-family: "{fam}"; src: url("{path.as_uri()}") format("{fmt}"); '
                     f'font-weight: {wt}; font-display: block; }}')
    FONTS_CSS.write_text("\n".join(lines) + "\n")
    if not quiet:
        fams = sorted({f[0] for f in faces})
        print(f"✓ 글꼴 {len(faces)}개({', '.join(fams)}) → {FONTS_CSS}")
        for n in notes:
            print("  △ " + n)
    return faces


# ── 장면 HTML 조립 ─────────────────────────────────────────
def parse_size(s):
    if not s:
        return SIZES["16:9"]
    if s in SIZES:
        return SIZES[s]
    m = re.fullmatch(r"(\d+)[x×](\d+)", str(s))
    if not m:
        die(f"크기 '{s}' 를 모르겠다. {', '.join(SIZES)} 또는 1600x900")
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
        print(f"  △ {src_html.name}: base.js 를 불러오지 않는다(codeimg.py new 로 만든 틀을 쓰면 크기·색·CI.run 이 맞춰진다)")
    # 직접 그린 장면이 상대 경로로 그림을 부르면 원래 폴더 기준이 되도록 <base> 를 넣는다
    if "<base " not in text and "<head>" in text:
        text = text.replace("<head>", f'<head>\n<base href="{src_html.parent.as_uri()}/">', 1)
    build.parent.mkdir(parents=True, exist_ok=True)
    build.write_text(text, encoding="utf-8")
    return build


def template_info(p: Path):
    m = re.search(r"<!--\s*codeimage-template\s*(.*?)-->", p.read_text(encoding="utf-8"), re.S)
    return m.group(1).strip() if m else ""


# ── 렌더 ───────────────────────────────────────────────────
def run_jobs(jobs):
    node = node_bin()
    if not node:
        die("node 를 찾지 못했다. Node 18+ 를 설치하거나 CODEIMG_NODE 로 지정하라")
    if not (SCRIPTS / "node_modules" / "playwright-core").exists():
        die("playwright-core 가 없다. 먼저: codeimg.py setup")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=jobs[0]["out_dir"]) as f:
        json.dump([{k: v for k, v in j.items() if k != "out_dir"} for j in jobs], f, ensure_ascii=False)
        jf = f.name
    p = subprocess.Popen([node, str(SCRIPTS / "render.mjs"), jf], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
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
            print("    △ 내용이 화면 밖으로 넘친다(스크롤 크기 > 화면)")
    err = p.stderr.read()
    p.wait()
    os.unlink(jf)
    if p.returncode not in (0, None) and not results:
        die(err.strip() or "렌더 실패")
    return results


def resolve_refs(v, outdir, base=None):
    """data 안의 그림 참조를 브라우저가 읽을 파일 주소로 바꾼다.
    "@샷id" → 같은 spec 의 그 샷 결과 PNG · 상대 경로(./ ../ 또는 그림 확장자) → spec 폴더 기준 절대 경로."""
    if isinstance(v, str) and v.startswith("@") and re.fullmatch(r"@[\w.-]+", v):
        p = outdir / f"{v[1:]}.png"
        if not p.exists():
            print(f"  △ {v}: 결과 그림이 아직 없다({p})")
        return p.as_uri()
    if isinstance(v, str) and re.search(r"\.(png|jpe?g|webp|svg|gif)$", v, re.I) and not re.match(r"^[a-z]+://", v, re.I):
        p = Path(v).expanduser()
        if not p.is_absolute():
            p = ((base or Path.cwd()) / p).resolve()
        if not p.exists():
            print(f"  △ 그림 파일이 없다: {p}")
        return p.as_uri()
    if isinstance(v, dict):
        return {k: resolve_refs(x, outdir, base) for k, x in v.items()}
    if isinstance(v, list):
        return [resolve_refs(x, outdir, base) for x in v]
    return v


def run_ai(sid, s, w, h, outdir, force):
    """무료 AI 그림. provider: hf(Hugging Face 공개 Space, 기본) | horde(AI Horde, 느림) | auto(hf → 막히면 horde).
    결제·계정이 필요한 공급자는 없다. 이미 있으면 건너뛴다.
    s: prompt · style(post.STYLES) · space(left·right·top·bottom·center) · text(그림 속 글자 허용, 기본 false)
       model · horde_model · seed · negative · variants(후보 장수, 기본 1) · grade(색 맞춤) · fit(cover | none) · upscale(horde)"""
    import hf_image
    import horde_image
    import post
    out = outdir / f"{sid}.png"
    if out.exists() and not force:
        print(f"- {sid:<14} 이미 있음(다시 만들려면 --force)  {out}")
        return True
    prov = s.get("provider", "hf")
    order = {"hf": ["hf"], "horde": ["horde"], "auto": ["hf", "horde"]}.get(prov)
    if not order:
        print(f"✗ {sid:<14} 모르는 provider '{prov}' — hf | horde | auto")
        return False
    prompt = post.build_prompt(s["prompt"], s.get("style", "editorial"), s.get("space"), s.get("text", False))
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
                    info = hf_image.generate(prompt, str(target), w, h, s.get("model") or hf_image.DEFAULT_MODEL, seed, negative)
                else:
                    hm = s.get("horde_model") or (s.get("model") if prov == "horde" and s.get("model") else
                                                   ("photo" if s.get("style") == "photo" else "illust"))
                    info = horde_image.generate(prompt, str(target), w, h, hm, seed, negative, upscale=s.get("upscale", True), log=print)
                if s.get("fit", "cover") == "cover":
                    hf_image.fit_cover(target, w * int(s.get("scale", 1)), h * int(s.get("scale", 1)))
                post.grade(target, s.get("grade"))
                print(f"✓ {target.stem:<14} {info['sec']:5.1f}s  {target}  [{p}:{info['model']} seed {info.get('seed')}]")
                made.append(target)
                break
            except Exception as e:
                errs.append(str(e))
                if p != order[-1]:
                    print(f"  △ {target.stem}: {p} 실패 → 다음 공급자로 ({str(e)[:120]})")
        else:
            print(f"✗ {target.stem:<14} " + " / ".join(errs)[:400])
            if prov == "hf":
                print("    → 무료 한도면 몇 시간 뒤 다시, 또는 코드 배경(template plate)으로 대신하거나 --provider horde(느림: 익명 대기 수 분~20분+)")
    if n > 1 and made:
        print(f"  → 후보 {len(made)}장: 모아 보기(codeimg.py sheet)로 비교해 가장 좋은 것을 {sid}.png 로 둔다")
    return bool(made) and out.exists()


def cmd_gen(a):
    sys.path.insert(0, str(SCRIPTS))
    w, h = parse_size(a.size)
    out = Path(a.out).resolve()
    ok = run_ai(out.stem, {"prompt": a.prompt, "provider": a.provider, "model": a.model, "seed": a.seed, "negative": a.negative,
                           "style": a.style, "space": a.space, "text": a.text, "variants": a.variants,
                           "grade": json.loads(a.grade) if a.grade else None, "fit": "none" if a.keep else "cover"},
                w, h, out.parent, True)
    if ok:
        print("결과를 열어 눈으로 확인할 것(손가락·이상한 물체·글자처럼 보이는 얼룩). --seed 로 같은 결과를 다시 낼 수 있다")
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
        # 1) AI 그림(prompt)을 먼저 만든다 — 템플릿이 "@id" 로 끼워 쓸 수 있게
        ai_fail = []
        for s in shots:
            if "prompt" in s:
                w, h = parse_size(s.get("size", spec.get("size")))
                if not run_ai(s["id"], s, w, h, outdir, a.force):
                    ai_fail.append(s["id"])
        # 2) 코드 장면(template·html)
        for s in shots:
            if "prompt" in s:
                continue
            w, h = parse_size(s.get("size", spec.get("size")))
            theme = {**base_theme, **s.get("theme", {})}
            if s.get("transparent"):
                theme["transparent"] = True
            if "template" in s:
                src = TEMPLATES / f"{s['template']}.html"
                if not src.exists():
                    die(f"{s['id']}: 템플릿 '{s['template']}' 가 없다(codeimg.py templates)")
            else:
                src = (sp.parent / s["html"]).resolve()
                if not src.exists():
                    die(f"{s['id']}: {src} 가 없다")
            build = assemble(src, resolve_refs(s.get("data", {}), outdir, sp.parent), theme, w, h, outdir / ".build" / f"{s['id']}.html")
            jobs.append({"id": s["id"], "html": str(build), "out": str(outdir / f"{s['id']}.png"), "width": w, "height": h,
                         "scale": s.get("scale", spec.get("scale", a.scale)), "transparent": bool(s.get("transparent")),
                         "out_dir": str(outdir)})
    else:
        if a.template:
            src = TEMPLATES / f"{a.template}.html"
            if not src.exists():
                die(f"템플릿 '{a.template}' 가 없다(codeimg.py templates)")
            sid = a.template
        elif a.target:
            src = Path(a.target).resolve()
            if not src.exists():
                die(f"{src} 가 없다")
            sid = src.stem
        else:
            die("spec.json, 장면 HTML, 또는 --template 중 하나가 필요하다")
        w, h = parse_size(a.size)
        theme = {**base_theme, **(json.loads(a.theme) if a.theme else {})}
        if a.transparent:
            theme["transparent"] = True
        out = Path(a.out).resolve() if a.out else (src.parent if not a.template else Path.cwd()) / f"{sid}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        build = assemble(src, resolve_refs(json.loads(a.data) if a.data else {}, out.parent, Path.cwd()), theme, w, h, out.parent / ".build" / f"{sid}.html")
        jobs.append({"id": sid, "html": str(build), "out": str(out), "width": w, "height": h, "scale": a.scale,
                     "transparent": a.transparent, "out_dir": str(out.parent)})
    ai_fail = locals().get("ai_fail", [])
    if not jobs:
        if a.target and a.target.endswith(".json"):
            print(f"\nAI 그림만 있는 spec — 실패 {', '.join(ai_fail) or '없음'}")
            sys.exit(1 if ai_fail else 0)
        die("렌더할 샷이 없다")
    Path(jobs[0]["out_dir"]).mkdir(parents=True, exist_ok=True)
    res = run_jobs(jobs)
    bad = [r["id"] for r in res if not r["ok"]] + ai_fail
    warn = [r["id"] for r in res if r["ok"] and (r.get("warn") or r.get("errors") or r.get("overflow"))]
    ok_n = sum(1 for r in res if r["ok"])
    print(f"\n완료 {ok_n}/{len(jobs)}" + (f" · AI 실패 {', '.join(ai_fail)}" if ai_fail else "") + (f" · 경고 {', '.join(warn)}" if warn else "") +
          " — 결과 PNG 를 열어(또는 codeimg.py sheet) 눈으로 확인할 것")
    if bad:
        sys.exit(1)


SCAFFOLD = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<!-- codeimage 장면. codeimg.py render 가 {{…}} 를 채운다. 크기 단위 var(--u) = 짧은 변의 1%. -->
<link rel="stylesheet" href="{{FONTS_CSS}}">
<link rel="stylesheet" href="{{ASSETS}}/base.css">
<script>window.__CI_DATA = {{DATA}}; window.__CI_THEME = {{THEME}}; window.__CI_W = {{W}}; window.__CI_H = {{H}};</script>
<script src="{{ASSETS}}/base.js"></script>
<style>
  /* 이 장면만의 스타일 */
  .title { position: absolute; left: calc(var(--u) * 7); top: calc(var(--u) * 8); width: 60%; height: calc(var(--u) * 30); font-size: calc(var(--u) * 9); }
</style>
</head><body><div id="stage">
  <!-- 정적인 요소는 여기에 직접 쓴다. 배경 도형은 SVG 로. -->
  <svg class="fill" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <circle cx="88" cy="20" r="34" fill="var(--accent)" opacity=".12"></circle>
  </svg>
  <div class="title display fit" id="title"></div>
</div>
<script>
CI.run(() => {
  const { data, h, s, u } = CI;
  const t = document.getElementById('title');
  t.append(...CI.mark(data.title || '장면 제목', data.highlight));
  CI.fit(t, { max: u * 9, min: u * 3.5 });
});
</script>
</body></html>
"""


def cmd_new(a):
    p = Path(a.path)
    if p.exists() and not a.force:
        die(f"{p} 가 이미 있다(--force 로 덮어쓰기)")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(SCAFFOLD, encoding="utf-8")
    w, h = parse_size(a.size)
    print(f"✓ {p} — 장면을 고친 뒤: codeimg.py render {p} --size {a.size or '16:9'}   ({w}×{h})")


def cmd_templates(a):
    for p in sorted(TEMPLATES.glob("*.html")):
        info = template_info(p)
        print(f"■ {p.stem}\n  " + "\n  ".join(info.splitlines()) + "\n")


def cmd_sheet(a):
    from PIL import Image, ImageDraw, ImageFont
    files = []
    for t in a.items:
        t = Path(t)
        files += sorted(t.glob("*.png")) if t.is_dir() else [t]
    files = [f for f in files if f.resolve() != Path(a.out).resolve()]
    if not files:
        die("모을 PNG 가 없다")
    cols = a.cols or min(4, len(files))
    cw = a.width
    thumbs = []
    for f in files:
        im = Image.open(f).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        for y in range(0, im.size[1], 24):                       # 투명 PNG 는 체크무늬 위에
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
    for fp in (Path.home() / "Library/Fonts/PretendardVariable.ttf", Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")):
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
    print(f"✓ {a.out} ({len(files)}장)")


def cmd_setup(a):
    npm = npm_bin()
    if not npm:
        die("npm 을 찾지 못했다(Node 18+ 설치 필요)")
    env = dict(os.environ, PATH=str(Path(npm).parent) + os.pathsep + os.environ.get("PATH", ""))
    r = subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=SCRIPTS, env=env)
    if r.returncode:
        die("npm install 실패")
    ensure_fonts()
    print("✓ 준비 끝 — codeimg.py preflight 로 확인")


def cmd_preflight(a):
    ok = True

    def row(name, good, note=""):
        nonlocal ok
        ok &= bool(good)
        print(f"  {'✓' if good else '✗'} {name:<22} {note}")
    n = node_bin()
    ver = subprocess.run([n, "--version"], capture_output=True, text=True).stdout.strip() if n else ""
    row("Node 18+", n and ver and int(ver.lstrip("v").split(".")[0]) >= 18, f"{n or '없음'} {ver}")
    row("playwright-core", (SCRIPTS / "node_modules" / "playwright-core").exists(), "없으면 codeimg.py setup")
    chrome = Path("/Applications/Google Chrome.app").exists() or os.environ.get("CODEIMG_CHROME_PATH") or shutil.which("google-chrome")
    row("Chrome", chrome, os.environ.get("CODEIMG_CHROME_PATH", "시스템 Google Chrome"))
    faces = ensure_fonts(quiet=True)
    fams = sorted({f[0] for f in faces})
    row("글꼴", "Pretendard" in fams, ", ".join(fams) or "없음")
    try:
        import PIL  # noqa: F401
        row("Pillow(모아 보기)", True)
    except ImportError:
        row("Pillow(모아 보기)", False, "pip install pillow")
    if ok and (SCRIPTS / "node_modules" / "playwright-core").exists():
        with tempfile.TemporaryDirectory(dir=SKILL) as td:
            out = Path(td) / "t.png"
            build = assemble(TEMPLATES / "stat.html", {"value": "42", "label": "점검"}, dict(DEFAULT_THEME), 400, 300, Path(td) / "t.html")
            res = run_jobs([{"id": "점검 렌더", "html": str(build), "out": str(out), "width": 400, "height": 300, "scale": 1,
                             "transparent": False, "out_dir": td}])
            row("실제 렌더", res and res[0]["ok"] and out.exists())
    print("준비됨" if ok else "부족한 것을 채운 뒤 다시 점검")
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight").set_defaults(fn=cmd_preflight)
    sub.add_parser("setup").set_defaults(fn=cmd_setup)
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
    p.add_argument("--force", action="store_true", help="이미 있는 AI 그림도 다시 만든다")
    p.set_defaults(fn=cmd_render)
    p = sub.add_parser("gen", help="무료 AI 그림 한 장(Hugging Face 공개 Space)")
    p.add_argument("prompt")
    p.add_argument("--out", required=True)
    p.add_argument("--provider", default="hf", help="hf(기본) | horde(느림) | auto(hf → 막히면 horde)")
    p.add_argument("--model", help="hf: krea2 | flux2-klein | flux2 | minimax | qwen | qwen-fast | krea | flux · horde: illust | photo | real | flux")
    p.add_argument("--size", default="16:9")
    p.add_argument("--seed", type=int)
    p.add_argument("--negative")
    p.add_argument("--keep", action="store_true", help="요청 크기로 자르지 않고 받은 그대로 둔다")
    p.add_argument("--style", default="editorial", help="editorial | isometric | flat | photo | watercolor | tech | none")
    p.add_argument("--space", help="글자 자리로 비울 쪽: left | right | top | bottom | center")
    p.add_argument("--text", action="store_true", help="그림 속 글자를 허용(기본은 글자 없음 — 글자는 템플릿으로)")
    p.add_argument("--variants", type=int, default=1, help="후보 장수(이름_v2, _v3 …)")
    p.add_argument("--grade", help='색 맞춤 JSON, 예 \'{"tint": "#2563eb", "amount": 0.1, "vignette": 0.2}\'')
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
