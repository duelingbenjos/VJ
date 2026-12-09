#!/bin/bash
# checkparts.sh: every check before pushing Mixer Lab parts: Python 3.9 syntax (the Mac runs mixer.py on Apple's
# /usr/bin/python3, 3.9), --lab-check (lint, texture budget), --lab-all, and glcheck.sh on the whole lab.
# Heavy steps go through gate-slot when it's there (bmax is shared). Exit 1 on any failure.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SRC="$(cd "$HERE/.." && pwd)"; cd "$SRC" || exit 1
G=""; command -v gate-slot > /dev/null && G=gate-slot
fail=0
for f in mixer.py mixer_parts/*.py; do
  python3 -I -c "import ast,sys; ast.parse(open(sys.argv[1]).read(), feature_version=(3,9))" "$f" || { echo "PYTHON 3.9 FAIL: $f"; fail=1; }
done
[ $fail = 0 ] && echo "python 3.9 syntax: ok"
out=$($G python3 mixer.py --lab-check 2>&1 | tail -1); echo "$out"; case "$out" in OK:*) ;; *) fail=1;; esac
LAB="$(mktemp -d)"; trap 'rm -rf "$LAB"' EXIT
$G python3 mixer.py --lab-all "$LAB" > "$LAB/.log" 2>&1 || { echo "LAB-ALL FAIL"; tail -5 "$LAB/.log"; fail=1; }
$G "$HERE/glcheck.sh" "$LAB" || fail=1
[ $fail = 0 ] && echo "ALL CHECKS PASS" || echo "CHECKS FAILED"
exit $fail
