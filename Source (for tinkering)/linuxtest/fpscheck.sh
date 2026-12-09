#!/bin/bash
# fpscheck.sh: the 60 fps check for the combos in "VJ combos.command": one 20 s take each over a drop, gate on,
# on the test rig (record.sh), one at a time. Needs the GPU: with /dev/dri unreadable it's software GL and says so.
#
#   fpscheck.sh [out folder]    (default /tmp/vj-fpscheck)
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SRC="$(cd "$HERE/.." && pwd)"; ROOT="$(cd "$SRC/.." && pwd)"
OUT="${1:-/tmp/vj-fpscheck}"; mkdir -p "$OUT"
TR="${BOG_FPS_TRACK:-${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture-test/testset/15_Basic_Movements_Bubble_Wine.flac}"
G=""; command -v gate-slot > /dev/null && G=gate-slot
test -r /dev/dri/renderD128 || echo "WARNING: no GPU access (/dev/dri): these figures are software GL, not a GPU check"
(cd "$SRC" && $G python3 mixer.py --lab-all "${XDG_CACHE_HOME:-$HOME/.cache}/bog-couture-test/settings/Mixer Lab" | tail -1)
combo() { sed -n "s/^$1='\(.*\)'\$/\1/p" "$ROOT/VJ combos.command"; }   # the combos as the Mac script sends them
take() { name=$1; c=$(combo "$2"); [ -n "$c" ] || { echo "$name: combo $2 not found"; return; }
  BOG_REC_HUD=0 BOG_REC_NOLOOKS=1 BOG_REC_WARMUP=8 BOG_REC_FROM="${BOG_FPS_FROM:-280}" \
  BOG_REC_CMDS="{\"cmd\":\"lab\",\"on\":true};{\"cmd\":\"combo\",\"combo\":$c};{\"cmd\":\"gate.toggle\",\"on\":true}" \
  $G "$HERE/record.sh" "$TR" 20 "$OUT/$name.mp4" > "$OUT/$name.log" 2>&1
  echo "$name: $(grep -o 'min [0-9]*, max [0-9]*, mean [0-9.]*' "$OUT/$name.log" || echo "no FPS line, see $OUT/$name.log")"; }
take hyper_stutter HYPER; take reticle_cut RETICLE; take dancefloor_cuts DANCE; take orb_swarm ORBS
