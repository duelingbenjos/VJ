#!/bin/bash
# VJ combos: double-click while VJ is running. Puts the tested Mixer Lab combos on screen through VJ's own phone
# remote (on this computer), so nothing has to be dialled in by hand. Keys: 1-4 a combo, c cycle them, g gate, q quit.
# It reads the remote's PIN and port from VJ's settings (VJ makes the PIN on its first run). Bash 3.2 (macOS) safe.
# VJ_PORT and VJ_PIN override what it finds (the Linux test rig uses them).

SETDIRS="$HOME/Library/Application Support/Bog Couture
${XDG_CONFIG_HOME:-$HOME/.config}/bog-couture"
PIN="${VJ_PIN:-}"; PORT="${VJ_PORT:-}"
while IFS= read -r d; do
  for f in "$d"/*.properties; do
    [ -f "$f" ] || continue
    [ -n "$PIN" ] || PIN=$(sed -n 's/^[[:space:]]*bogCouture\.remotePin[[:space:]]*=[[:space:]]*//p' "$f" | tail -1 | tr -d '[:space:]')
    [ -n "$PORT" ] || PORT=$(sed -n 's/^[[:space:]]*bogCouture\.remotePort[[:space:]]*=[[:space:]]*//p' "$f" | tail -1 | tr -d '[:space:]')
  done
done <<EOF
$SETDIRS
EOF
PORT="${PORT:-8766}"
URL="http://127.0.0.1:$PORT/api"

send() { curl -s --max-time 5 -H "X-Bog-Pin: $PIN" -H 'Content-Type: application/json' --data-binary "$1" "$URL/cmd"; }
ok() { case "$1" in *'"ok":true'*) return 0;; esac; return 1; }

if ! curl -s --max-time 3 -H "X-Bog-Pin: $PIN" "$URL/hello" | grep -q '"ok"'; then
  echo "VJ isn't answering on port $PORT. Start VJ first (its phone remote must be on, which is the default)."
  [ -z "$PIN" ] && echo "No remote PIN found in VJ's settings yet: start VJ once, then run this again."
  echo "Press Return to close."; read -r _; exit 1
fi

HYPER='{"source":"hyperspace","motion":"none","back":"globes","backstyle":"giant","backswap":"both","backpal":"same","look":"clean","palette":"bangface","folds":["kaleido","stutter","amenchop"],"posts":[]}'
RETICLE='{"source":"reticle","motion":"none","back":"orbrow","backstyle":"giant","look":"clean","palette":"original","folds":["stutter"],"posts":[]}'
DANCE='{"source":"dancefloor","motion":"tunnel","back":"slerp","backstyle":"double","backswap":"both","backpal":"same","look":"clean","palette":"bangface","folds":["mirror","barflip","stutter","amenchop"],"posts":[]}'
ORBS='{"source":"orbrow","motion":"none","back":"none","look":"clean","palette":"original","folds":["stutter"],"posts":[]}'

pick() {  # $1 name, $2 combo, $3 gate length (or empty)
  send '{"cmd":"lab","on":true}' > /dev/null
  r=$(send "{\"cmd\":\"combo\",\"combo\":$2}")
  if ok "$r"; then echo "  on screen: $1"; else echo "  VJ said: $r"; fi
  if [ -n "$3" ]; then send "{\"cmd\":\"gate.toggle\",\"on\":true}" > /dev/null; send "{\"cmd\":\"gate.length\",\"length\":\"$3\"}" > /dev/null; echo "  gate on, $3"; fi
}

echo "VJ combos (tested at 60 fps). VJ's own keys still work: Shift+V gate, Shift+' gate length, H HUD, Tab lab off."
echo "  1  Hyper stutter    hyperspace, globes behind, kaleido + stutter + amenchop (gate on, long)"
echo "  2  Reticle cut      reticle, orb swarm behind, stutter"
echo "  3  Dancefloor cuts  dancefloor, tunnel, slerp behind, mirror + barflip + stutter + amenchop"
echo "  4  Orb swarm        orb swarm, stutter"
echo "  c  cycle 1-4, 45 s each (Ctrl+C stops the cycle)"
echo "  g  gate on/off      q  quit"
while true; do
  printf "> "; read -r k || exit 0
  case "$k" in
    1) pick "Hyper stutter" "$HYPER" long ;;
    2) pick "Reticle cut" "$RETICLE" "" ;;
    3) pick "Dancefloor cuts" "$DANCE" "" ;;
    4) pick "Orb swarm" "$ORBS" "" ;;
    g|G) r=$(send '{"cmd":"gate.toggle"}'); echo "$r" | sed -n 's/.*"said":"\([^"]*\)".*/  \1/p' ;;
    c|C) trap 'echo "  cycle stopped"' INT
         ( trap - INT; while true; do
             pick "Hyper stutter" "$HYPER" long; sleep 45; pick "Reticle cut" "$RETICLE" ""; sleep 45
             pick "Dancefloor cuts" "$DANCE" ""; sleep 45; pick "Orb swarm" "$ORBS" ""; sleep 45
           done )
         trap - INT ;;
    q|Q) exit 0 ;;
    "") ;;
    *) echo "  1-4, c, g or q" ;;
  esac
done
