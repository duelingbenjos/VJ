#!/bin/bash
# sidebyside.sh: a reference clip (left, cropped to the screen in it) next to one of our takes (right), the same
# length, our audio. For judging looks against footage Benji rates, before he sees them.
#
#   sidebyside.sh <ours.mp4> <our start s> <out.mp4> <reference clip> [reference crop w:h:x:y]
# e.g. Bangface IMG_6454: crop 400:300:40:0; IMG_6453: 184:128:112:130
set -euo pipefail
[ $# -ge 4 ] || { sed -n 2,7p "$0"; exit 2; }
OURS=$1; SS=$2; OUT=$3; REF=$4; CROP=${5:-}
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$REF")
C=""; [ -n "$CROP" ] && C="crop=$CROP,"
ffmpeg -hide_banner -loglevel error -y -i "$REF" -ss "$SS" -t "$D" -i "$OURS" -filter_complex \
 "[0:v]${C}scale=-2:400,pad=640:440:(ow-iw)/2:40:black,fps=30,drawtext=text='reference':x=10:y=10:fontsize=20:fontcolor=white[l];
  [1:v]scale=640:-2,pad=640:440:0:40+(400-ih)/2:black,fps=30,drawtext=text='ours':x=10:y=10:fontsize=20:fontcolor=white[r];
  [l][r]hstack=inputs=2[v]" -map "[v]" -map 1:a? -t "$D" -c:v libx264 -crf 22 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$OUT"
echo "wrote $OUT ($D s)"
