#!/bin/bash
# atlas.sh <name> <cols> <rows> <cell names...>   tone atlas bc_<name>.png + distance-field atlas bc_<name>_sdf.png into work/atlas
T="$(cd "$(dirname "$0")" && pwd)"; R="$(dirname "$T")"; name="$1"; cols="$2"; rows="$3"; shift 3
mkdir -p "$R/work/atlas" "$R/work/masks"
cells=(); masks=()
for n in "$@"; do cells+=("$R/cells/$n.png"); "$T/trace2" mask "$R/cells/$n.png" "$R/work/masks/$n.png"; masks+=("$R/work/masks/$n.png"); done
"$T/trace2" atlas "$R/work/atlas/bc_$name.png" "$cols" "$rows" "${cells[@]}"
python3 -I "$T/blank.py" "$R/work/atlas/bc_${name}_sdf.png" 1024 1024
"$T/make_sdf" masks "$R/work/atlas/bc_${name}_sdf.png" 0 "${masks[@]}"
