#!/bin/bash
# pv.sh <tag> idx ...   fetch previews and tile them into photos/<tag>_prev.jpg
T="$(cd "$(dirname "$0")" && pwd)"; R="$(dirname "$T")"; tag="$1"; shift
python3 -I "$T/prev.py" "$tag" "$@" >/dev/null
files=(); for i in "$@"; do files+=("$R/preview/$tag/$(printf %02d "$i").jpg"); done
"$T/montage" "$R/${tag}_prev.jpg" 8 256 "${files[@]}"
