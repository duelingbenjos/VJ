#!/bin/bash
# usage: stage.sh <builder.py> <part of a preset name> [more names...]
# Try out new or changed presets without touching the pack: builds the named presets into a staging folder,
# lints them, checks them in the real projectM and measures their flashes. When they pass, run the builder
# itself with the same names to put them in the pack.
source "$(dirname "$0")/common.sh"
B="$1"; shift; SRC="$HERE/.."; STAGE="$T/stage"; REV="${BOG_REVIEW:-$T/review_stage}"     # BOG_REVIEW=<folder> keeps the screenshots there
rm -rf "$STAGE" "$REV"; mkdir -p "$STAGE"; cd "$SRC" || exit 1
BOG_OUT="$STAGE" python3 "$B" "$@" > /dev/null || exit 1
python3 - "$STAGE" <<'PY'
import re, glob, os, sys
src = open('render.py').read(); ns = {'re': re}
exec(src[src.index('BANNED = ['):src.index('class GLW')], ns)      # the lint rules live in render.py
n = 0
for f in sorted(glob.glob(sys.argv[1] + "/*.milk")):
    L = open(f, newline='').read().split('\r\n')
    for w in ('warp', 'comp'):
        code = "\n".join(l.split('=`', 1)[1] for l in L if l.startswith(w + '_'))
        for p in set(ns['lint_hlsl'](os.path.basename(f), code)): n += 1; print("LINT", p)
    for l in L:      # projectM's per-frame language has none of these; a preset using one does not load at all
        if l.startswith("per_frame") and re.search(r"\b(frac|step|lerp|saturate|clamp|fmod)\(", l): n += 1; print("LINT per-frame shader-only function:", l[:70])
print("lint problems:", n)
PY
find . -name __pycache__ -prune -exec rm -rf {} \;
cd "$HERE" && BOG_PRESETS="$STAGE" ./check.sh "" 56 "$REV" && BOG_PRESETS="$STAGE" ./flash.sh "" 58 15
echo "screenshots: $REV"
