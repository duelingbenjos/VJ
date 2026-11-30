#!/bin/bash
# Tiles the cut-out animal cells (made by photo_tools/trace_plus.swift "subject" from the photographs listed in
# ARTWORK SOURCES.txt, 30 Nov 2026) into textures/bc_critters.png: 5 x 4 cells of 512 px, greyscale, 0 = background,
# 64..255 = the photograph's own tones. Cell numbers (row by row) are the k of crt_cell(p, k) in mixer_parts/critters.py.
#   0 squirrel climbing (head down: the source flips it)  1 squirrel leaping  2 squirrel face on  3 squirrel sitting
#   4 oak bark (whole photo)  5 badger face on  6 badger close up  7 badger on a night camera (whole frame)
#   8 badger sett entrance (whole photo)  9 pine marten peering  10 mink face  11 mink standing in water  12 mink upright
#   13 pine marten face on  14 pine marten on a branch (cut at the branch)  15 Friesian face (ear tag painted out)
#   16 beef cow face on  17 blackface ram  18 Donegal blackface ewe  19 mink swimming
# usage: ./make_sheet.sh <trace_plus binary>   (swiftc -O ../photo_tools/trace_plus.swift -o /tmp/trace_plus)
cd "$(dirname "$0")"
"$1" atlas "../../Bog Couture/textures/bc_critters.png" 5 4 sq_climb.png sq_leap.png sq_face.png sq_sit.png tr_bark.png \
    bd_face.png bd_close.png bd_cam.png bd_sett.png pm_peer.png mk_face.png mk_snow.png mk_up.png pm_face.png pm_branch.png \
    cw_fries.png cw_brown.png sh_ram.png sh_donegal.png mk_swim.png
