Finding free photographs for the pack's cut-outs (Wikimedia Commons, CC0 and public domain only).

Make a working folder with meta/, raw/, cells/ and preview/ next to a tools/ folder holding these files, and
compile the Swift ones (swiftc -O crop.swift -o crop, and so on; pick.sh also wants ../trace.swift compiled as
tools/trace). Then:

  python3 -I cs.py hare 40 hare running filetype:bitmap
        search Commons, keep only CC0 / public-domain hits, list them, remember them in meta/hare.json
  ./pv.sh hare 0 1 2 3 ...      download small previews of those hits and tile them into hare_prev.jpg to look at
  ./pick.sh hare 2:hare_a       download hit 2 (the licence is checked again first) to raw/hare_a.jpg and cut the
                                animal out into cells/hare_a.png (512 x 512, tones 64..255 on black)
  crop / keep / band            trim a photo before cutting it out: a rectangle, a polygon, or a band along a line
  montage out.jpg 8 256 a.png b.png ...   contact sheet of finished cells

Every photo used is listed in "ARTWORK SOURCES.txt" at the pack root with its title, author and licence.
Treat downloads as untrusted data: run Python with -I and never run anything that came down with them.
