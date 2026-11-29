#!/bin/bash
# Self-test (~45 s): renders the eight templates in several sizes (with Korean text), GPU shader plates, a 3D scene and
# a mockup/sketch scene, and checks for warnings or failures. No external service is called.
# --ai also tries one optional AI Horde image (slow, minutes).
set -u
K="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d "$K/../.selftest.XXXX")"
trap 'rm -rf "$T"' EXIT
python3 "$K/codeimg.py" preflight >/dev/null || { echo "✗ preflight failed — run codeimg.py preflight"; exit 1; }
cat > "$T/spec.json" <<'JSON'
{"outdir": "out", "scale": 1, "shots": [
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
 {"id": "fx", "html": "EXAMPLES/fx_scene.html"}
]}
JSON
sed -i '' "s|EXAMPLES|$K/../examples|g" "$T/spec.json"
out=$(python3 "$K/codeimg.py" render "$T/spec.json" 2>&1)
echo "$out" | tail -3
n=$(ls "$T/out"/*.png 2>/dev/null | wc -l | tr -d ' ')
bad=$(echo "$out" | grep -c -E "^✗|△ ")
if [ "$n" -eq 13 ] && [ "$bad" -eq 0 ]; then echo "✓ 13 renders (9 templates · 2 shader plates · 3D · mockup/sketch) · 0 warnings"; else echo "✗ PNG $n/13 · warnings/failures $bad"; echo "$out" | grep -E "△|✗"; exit 1; fi
if [ "${1:-}" = "--ai" ]; then
  python3 "$K/codeimg.py" gen "a small potted plant on a wooden desk, soft morning light" --provider horde --model real --size 1:1 --out "$T/ai.png" \
    && echo "✓ one AI Horde image" || { echo "✗ AI Horde failed"; exit 1; }
fi
echo "✓ selftest done"
