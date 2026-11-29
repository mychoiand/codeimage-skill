#!/bin/bash
# 자체 점검(약 30초): 8개 템플릿을 세 크기로 찍고, 경고·실패가 없는지 본다. AI 공급자는 부르지 않는다(무료 한도 보호).
#   --ai 를 주면 AI Horde 로 한 장(느림, 수 분)까지 확인한다.
set -u
K="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d "$K/../.selftest.XXXX")"
trap 'rm -rf "$T"' EXIT
python3 "$K/codeimg.py" preflight >/dev/null || { echo "✗ preflight 실패 — codeimg.py preflight 로 확인"; exit 1; }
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
 {"id": "list", "template": "list", "data": {"title": "목록", "items": ["하나", "둘", "셋"]}}
]}
JSON
out=$(python3 "$K/codeimg.py" render "$T/spec.json" 2>&1)
echo "$out" | tail -3
n=$(ls "$T/out"/*.png 2>/dev/null | wc -l | tr -d ' ')
bad=$(echo "$out" | grep -c -E "^✗|△ ")
if [ "$n" -eq 9 ] && [ "$bad" -eq 0 ]; then echo "✓ 템플릿 9장 · 경고 0"; else echo "✗ PNG $n/9 · 경고·실패 $bad"; echo "$out" | grep -E "△|✗"; exit 1; fi
if [ "${1:-}" = "--ai" ]; then
  python3 "$K/codeimg.py" gen "a small potted plant on a wooden desk, soft morning light" --provider horde --model real --size 1:1 --out "$T/ai.png" \
    && echo "✓ AI Horde 한 장" || { echo "✗ AI Horde 실패"; exit 1; }
fi
echo "✓ selftest 끝"
