#!/bin/bash
# pick2.sh <tag> idx:name ...   download each pick (get2.py) and cut it out to cells/<name>.png
T="$(cd "$(dirname "$0")" && pwd)"; R="$(dirname "$T")"; tag="$1"; shift
for p in "$@"; do
  i="${p%%:*}"; n="${p##*:}"
  python3 -I "$T/get2.py" "$tag" "$i" "$n" || continue
  f=$(ls "$R/raw/$n".* | head -1)
  "$T/trace" subject "$f" "$R/cells/$n.png" 2>&1 | grep -v "^instance"
  sleep 1
done
