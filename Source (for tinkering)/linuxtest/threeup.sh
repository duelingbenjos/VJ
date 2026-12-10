#!/bin/bash
# threeup.sh: the 10 Dec judging split screen: the current build (left), the new version (middle) and a Bangface clip
# for direction (right, cropped to the screen in it, looped if it is shorter), the same moment of our two takes, our
# new take's audio. For the verdict before Benji sees anything.
#
#   threeup.sh <current.mp4> <new.mp4> <start s> <seconds> <out.mp4> <reference clip> [reference crop w:h:x:y] [label]
# e.g. Bangface IMG_6454: crop 400:300:40:0; IMG_6451: 480:360:0:0; IMG_6453: 184:128:112:130
set -euo pipefail
[ $# -ge 6 ] || { sed -n 2,8p "$0"; exit 2; }
CUR=$1; NEW=$2; SS=$3; T=$4; OUT=$5; REF=$6; CROP=${7:-}; LABEL=${8:-}
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
C=""; [ -n "$CROP" ] && C="crop=$CROP,"
txt() { printf "drawtext=fontfile=%s:text='%s':x=12:y=10:fontsize=22:fontcolor=white" "$F" "$1"; }
nice -n 19 ffmpeg -hide_banner -loglevel error -y -threads 4 -ss "$SS" -t "$T" -i "$CUR" -ss "$SS" -t "$T" -i "$NEW" \
  -stream_loop -1 -i "$REF" -filter_complex \
 "[0:v]scale=640:360,fps=30,pad=640:400:0:40:black,$(txt "current${LABEL:+  $LABEL}")[a];
  [1:v]scale=640:360,fps=30,pad=640:400:0:40:black,$(txt "new")[b];
  [2:v]${C}scale=-2:360,fps=30,pad=640:400:(ow-iw)/2:40:black,$(txt "Bangface (direction)")[c];
  [a][b][c]hstack=inputs=3[v]" -map "[v]" -map 1:a? -t "$T" -c:v libx264 -crf 21 -preset veryfast -pix_fmt yuv420p \
  -c:a aac -b:a 160k -movflags +faststart "$OUT"
