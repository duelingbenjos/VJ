#!/bin/bash
# The rig's queue (common.sh), from outside the tools.
#   rig.sh status                    who has the rig, who is waiting, and any hold
#   rig.sh run <command> [args]      run a command (your own script, or bash -c '...') holding the rig all through:
#                                    every tool it starts inherits the rig, so nobody gets in between the steps
#   rig.sh hold [idle s] [max min]   hold the rig across separate shell calls. Waits its turn, then prints a pid and
#                                    returns; run tools with BOG_RIG_HOLD=<pid> in front. The hold ends by itself after
#                                    <idle> seconds (default 120) with none of its tools running, or after <max>
#                                    minutes (default 15, at most 30), never in the middle of a tool.
#   rig.sh release [pid]             end a hold (default: $BOG_RIG_HOLD), once none of its tools is running
BOG_RIG_NOLOCK=1; BOG_RIG_SETUP=1; source "$(dirname "$0")/common.sh"; unset BOG_RIG_NOLOCK BOG_RIG_SETUP
cmd="${1:-status}"; [ $# -eq 0 ] || shift
case "$cmd" in
  status)
    head=$(_rig_head); n=0
    for f in "$RIG/queue/"[0-9]*; do
      [ -f "$f" ] || continue; p=${f##*.}; kill -0 "$p" 2>/dev/null || continue
      what=$(sed -n 2p "$f"); since=$(( $(date +%s) - $(sed -n 3p "$f") ))
      if [ "$f" = "$head" ]; then state="HAS THE RIG"; else n=$((n + 1)); state="waiting #$n"; fi
      [ -f "$RIG/hold.$p/held" ] && what="$what (a hold: BOG_RIG_HOLD=$p)"
      printf "%-12s pid %-6s %4d s  %s\n" "$state" "$p" "$since" "$what"
    done
    _rig_old_locks | while read -r l p; do [ "$p" = "${head##*.}" ] || echo "old-style lock $l held by pid $p (not in the queue)"; done
    [ -n "$head" ] || [ -n "$(_rig_old_locks)" ] || echo "the rig is free"
    ;;
  run)
    [ $# -gt 0 ] || { echo "usage: rig.sh run <command> [args]"; exit 1; }
    rig_lock "run $*"
    "$@"
    ;;
  hold)
    idle="${1:-120}"; max="${2:-15}"; [ "$max" -le 30 ] || max=30
    mkdir -p "$RIG"
    # the holder runs on in the background in its own session, so it outlives this shell
    python3 -c 'import os, sys; os.setsid(); os.execv(sys.argv[1], sys.argv[1:])' "$HERE/rig.sh" _holder "$idle" "$max" \
      < /dev/null >> "$RIG/holds.log" 2>&1 &
    hp=$!; said=""
    while kill -0 "$hp" 2>/dev/null && [ ! -f "$RIG/hold.$hp/held" ]; do
      msg=$(tail -1 "$RIG/holds.log" 2>/dev/null | grep "^rig: waiting")
      [ -z "$msg" ] || [ "$msg" = "$said" ] || { echo "$msg"; said=$msg; }
      sleep 0.2
    done
    [ -f "$RIG/hold.$hp/held" ] || { echo "the hold ended before it got the rig (see $RIG/holds.log)"; exit 1; }
    echo "holding the rig: pid $hp. It ends after ${idle} s with none of its tools running, after ${max} min, or with"
    echo "\"rig.sh release $hp\". Run tools under it like this:"
    echo "BOG_RIG_HOLD=$hp"
    ;;
  _holder)
    idle="$1"; max="$2"
    rig_lock "hold (idle ${idle} s, max ${max} min)"
    mkdir -p "$RIG/hold.$$/users"; date +%s > "$RIG/hold.$$/held"
    trap '_rig_release; rm -rf "$RIG/hold.$$"' EXIT
    echo "$(date +%T) hold $$: has the rig"
    start=$SECONDS; last=$SECONDS
    while :; do
      busy=0
      for u in "$RIG/hold.$$/users/"*; do
        [ -e "$u" ] || continue
        if kill -0 "${u##*/}" 2>/dev/null; then busy=1; else rm -f "$u"; fi
      done
      if [ "$busy" -eq 1 ]; then last=$SECONDS
      elif [ -e "$RIG/hold.$$/release" ]; then echo "$(date +%T) hold $$: released"; break
      elif [ $((SECONDS - last)) -ge "$idle" ]; then echo "$(date +%T) hold $$: idle ${idle} s, let go"; break
      elif [ $((SECONDS - start)) -ge $((max * 60)) ]; then echo "$(date +%T) hold $$: ${max} min up, let go"; break
      fi
      sleep 1
    done
    ;;
  release)
    p="${1:-${BOG_RIG_HOLD:-}}"
    [ -n "$p" ] || { echo "usage: rig.sh release <pid> (rig.sh status shows the holds)"; exit 1; }
    [ -d "$RIG/hold.$p" ] || { echo "no hold $p"; exit 1; }
    : > "$RIG/hold.$p/release"
    for i in $(seq 1 30); do [ -d "$RIG/hold.$p" ] || break; sleep 0.2; done
    if [ -d "$RIG/hold.$p" ]; then echo "hold $p ends when its tool that is running now finishes"; else echo "released hold $p"; fi
    ;;
  *) sed -n '2,10p' "$0"; exit 1 ;;
esac
