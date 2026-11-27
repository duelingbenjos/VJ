#!/bin/bash
# usage: mixtest.sh source=<name> [motion=<name>] [geoms=<a,b>] [look=<name>] [posts=<a,b>] [palette=<name>] [out.jpg]
# One combination of mixer parts, exactly as mixer.py --emit makes it, tried in one go: lint, whether both shaders
# translate and compile, a 2x2 sheet of four moments across the test track's breakdown and drop (1.5, 4.5, 6.7 and
# 9.2 s after the first frame) and the flash count over 12.5 s (limit 2 a second). For trying a new part without a
# test builder of your own. Part names: python3 mixer.py --list. Default sheet: $T/mixtest/<the combination>.jpg
source "$(dirname "$0")/common.sh"
SRC="$HERE/.."; W="$T/mixtest"; OUT=""; combo=()
for a in "$@"; do
  case "$a" in
    *=*) combo+=("$a") ;;
    *.jpg|*.png) OUT="$a" ;;
    *) echo "not part=name: $a"; exit 1 ;;
  esac
done
[ ${#combo[@]} -gt 0 ] || { sed -n '2,6p' "$0"; exit 1; }
rm -rf "$W/p" "$W"/_*.png; mkdir -p "$W/p"
(cd "$SRC" && python3 -B mixer.py --emit "${combo[@]}") > "$W/p/Bog Couture - Mix test.milk" || { echo "mixer.py --emit failed"; exit 1; }
OUT="${OUT:-$W/$(echo "${combo[*]}" | tr ' =,/' '_-+-').jpg}"
python3 "$HERE/lint.py" "$W/p"
start "luma fastlocale" "$W/p" 960 540 56 --fps=60
[ $? -ne 1 ] || { stop; echo "NO FRAME (projectM quit, or no display)"; exit 1; }
for k in 1.5 3.0 2.2 2.5; do sleep $k; shot "$W/_$k.png"; done
sleep 5.8; stop                                           # 15 s from the first frame, as modeflash.sh measures
w=$(grep -c "^SRC [0-9]* w" "$T/run.log"); c=$(grep -c "^SRC [0-9]* c" "$T/run.log"); fails=$(grep "^COMPILEFAIL" "$T/run.log" | cut -c1-400)
status="OK"; [ "$w" -ge 1 ] || status="WARP NOT TRANSLATED"; [ "$c" -ge 1 ] || status="$status COMP NOT TRANSLATED"; [ -z "$fails" ] || status="COMPILE FAILED"
echo "shaders  $status"; [ -z "$fails" ] || echo "    $fails"
res=$(python3 "$HERE/flashcount.py" "$T/run.log") && tag="" || tag="  FAIL"
echo "flashes  $res$tag"
ffmpeg -y -loglevel error -i "$W/_1.5.png" -i "$W/_3.0.png" -i "$W/_2.2.png" -i "$W/_2.5.png" -filter_complex \
  "[0]scale=640:-1[a];[1]scale=640:-1[b];[2]scale=640:-1[c];[3]scale=640:-1[d];[a][b]hstack[t];[c][d]hstack[u];[t][u]vstack" "$OUT" 2>/dev/null
rm -f "$W"/_*.png; echo "sheet: $OUT"
