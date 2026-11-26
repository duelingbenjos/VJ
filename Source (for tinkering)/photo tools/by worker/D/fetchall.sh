#!/bin/bash
cd "$(dirname "$0")"
for p in allen:14:a_newgrange allen:19:a_kellsroundel aran:0:aran_green allen:17:a_spiralL allen:18:a_spiralR allen:12:a_msspiral allen:3:a_shafts allen:4:a_cross allen:5:a_slab; do
  IFS=: read t i n <<< "$p"
  [ -n "$(ls ../raw/$n.* 2>/dev/null)" ] && continue
  python3 -I get.py "$t" "$i" "$n" 1600 2>&1 | tail -1
  sleep 20
done
echo FETCHDONE
