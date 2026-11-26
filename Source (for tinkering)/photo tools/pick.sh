#!/bin/bash
# pick.sh <tag> idx:name ...   download each pick (licence re-checked) and cut it out to cells/<name>.png
T="$(cd "$(dirname "$0")" && pwd)"; R="$(dirname "$T")"; tag="$1"; shift
for p in "$@"; do
  i="${p%%:*}"; n="${p##*:}"
  python3 -I "$T/get.py" "$tag" "$i" "$n" 1920 || continue
  f=$(ls "$R/raw/$n".* | head -1)
  "$T/trace" subject "$f" "$R/cells/$n.png"
  sleep 4
done
