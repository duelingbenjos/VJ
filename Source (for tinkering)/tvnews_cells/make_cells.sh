#!/bin/bash
# The pictures in the six o'clock news's over-the-shoulder box (1 Dec 2026), one per headline, story0-7.png, 96 x 72.
# Cut from photographs (links in ARTWORK SOURCES.txt, "The six o'clock news pictures"); the downloads are not kept
# here. usage: make_cells.sh <folder holding the downloads as <name>.jpg/.png>
# Then: swiftc -O ../make_tvnews.swift -o /tmp/make_tvnews && /tmp/make_tvnews "../../Bog Couture/textures/bc_tvnews.png" .
set -e
cd "$(dirname "$0")"; R="$1"; C=../photo_tools/crop.swift; T=$(mktemp -d)
cut() { swift "$C" "$R/$2" "$T/$1.png" $3 $4 $5 $6 && sips -z 72 96 "$T/$1.png" --out "story$1.png" >/dev/null; }
cut 0 inistioge_bridge.jpg   0.0 0.12 0.85 0.97     # INISTIOGE IS COUNTY'S TIDIEST TOWN: the bridge over the Nore
cut 1 castlecomer.jpg        0.02 0.0 0.5686 1.0    # FESTIVAL OF LIGHT BACK IN CASTLECOMER (dusk and bulbs: make_tvnews.swift)
cut 2 stop_go.jpg            0.33 0.2 0.977 0.8     # STOP/GO ON THE R704 AT LISTERLIN: the GO side of the board
cut 3 carnegie_library.jpg   0.0 0.0 1.0 1.0        # FREE BEDTIME BOOKS AT LIBRARIES: Kilkenny's Carnegie library
cut 4 bus_f.png              0.05 0.14 0.97 0.83    # BUS ROUTE 4 REINSTATED: the coach (vehicle_cells/bus_f.png, names painted out)
cut 5 all_ireland_2009.jpg   0.0 0.18 0.55 0.73     # BALLYHALE BEAT KILMACUD CROKES: teams marching before a final
cut 6 roadworks.jpg          0.1 0.2 0.9 1.0        # WATERFORD ROAD WORKS TO CONTINUE: a roundabout dug up
cut 7 kilkenny_castle.jpg    0.0 0.0 0.751 1.0      # CHRISTMAS MARKET OPENS ON THE PARADE: the castle off the Parade
