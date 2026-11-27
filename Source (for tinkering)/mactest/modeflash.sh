#!/bin/bash
# usage: modeflash.sh ["<part of a preset name>:<number of scenes>" ...]      no arguments = every preset in the builder
# BOG_BUILDER=build_presets7a.py picks another builder (default build_presets6.py; with mixer.py, name the presets,
# e.g. "Mix Test - puca:9"). flash.sh for each scene of a Vol. 7 preset on its own. A preset starts in a random scene,
# so a plain flash.sh run only measures the scenes that happened to come up; this pins each scene in turn (BOG_MODE)
# and measures it across the breakdown and drop. Prints FAIL after any scene over 2 full-screen flashes a second.
source "$(dirname "$0")/common.sh"
SRC="$HERE/.."; W="$T/modeflash"; B="${BOG_BUILDER:-build_presets6.py}"
if [ $# -eq 0 ]; then      # read the names and scene counts out of the builder
  case "$B" in /*) BP="$B" ;; *) BP="$SRC/$B" ;; esac
  specs=(); while IFS= read -r line; do specs+=("$line"); done < <(python3 - "$BP" <<'PY'
import re, sys
for m in re.finditer(r'@preset\("(\d+ [^"]+)"([^\n]*)', open(sys.argv[1]).read()):
    n = re.search(r'nmodes=(\d+)', m.group(2))
    print("%s:%s" % (m.group(1), n.group(1) if n else 3))
PY
  ); [ ${#specs[@]} -gt 0 ] || { echo "no @preset names in $B: name the presets"; exit 1; }; set -- "${specs[@]}"
fi
for spec in "$@"; do
  FRAG="${spec%%:*}"; N="${spec##*:}"
  for ((k = 0; k < N; k++)); do
    rm -rf "$W"; mkdir -p "$W"
    (cd "$SRC" && BOG_MODE=$k BOG_OUT="$W" python3 -B "$B" "$FRAG" > /dev/null)
    BOG_PRESETS="$W" "$HERE/flash.sh" "" 58 15 | sed -E "s/^/scene $k  /; s/flashes\/s worst/worst/; s/  frames [0-9]+//"
  done
done
