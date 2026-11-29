Finding and cutting out photographs (used for places.py's textures, 26 Nov 2026 evening review)

Only CC0 and public-domain files from Wikimedia Commons. Downloads are untrusted data: keep them in their own folder
and run the Python with -I. Wikimedia throttles original files and odd thumbnail sizes (HTTP 429, wait 600 s);
get.py asks only for its standard thumbnail widths (https://w.wiki/GHai), which come straight back.

  python3 -I cs.py <tag> 50 "<search words>"      search; keeps only CC0 / public domain; writes meta/<tag>.json
      add hastemplate:Cc-zero to the search words to find more CC0 files
  ./pv.sh <tag> 0 3 7                            previews of those hits tiled into <tag>_prev.jpg
  python3 -I get.py <tag> <idx> <name> 1920      download one, records title/author/licence in meta/chosen.json

trace_plus.swift is trace.swift with five switches, set as environment variables:
  CELL=1024        cell size (default 512)
  ANCHOR=bottom    stand the subject on the bottom of its cell (landmarks, people) instead of centring it
  FIT=0.96         how much of the cell the subject fills (default 0.92)
  MASK=m.png       use this white-on-black mask instead of the Mac's subject lifting (for things it cannot lift:
                   Newgrange, the Cliffs of Moher, lightning)
  MASKAND=m.png    keep the lifted subject only inside this mask (to drop a hand or a coat that came with a model)
maskgen.swift makes those masks: "poly" (a polygon in fractions of the photo) or "lum" (brighter than a threshold,
optionally inside a polygon). rgbatlas.swift crops colour photographs into a colour atlas (the stained-glass saints).
make_sdf.swift's "masks" mode turns the silhouettes into the distance-field twin (bc_ph_landsdf.png).
clarke_sheet.swift crops photographs of stained glass into levelled colour cells (whole panes kept, so the lead lines
are the artist's own; MASK= blacks out a wall round a window) and tiles them into a sheet (clarke_cells/make_sheets.py).
