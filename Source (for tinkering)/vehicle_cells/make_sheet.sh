#!/bin/bash
# The vehicle cells (mixer_parts/vehicles.py) and how they were made, 30 Nov 2026. Sources: "ARTWORK SOURCES.txt".
# Each photograph was downloaded into its own empty folder (a Wikimedia Commons thumbnail, 1920 px or the original),
# cut out by the Mac's subject lifting into a 512 px colour cell:
#     FIT=0.96 couture_cut colour <photo> <cell>.png          (photo_tools/couture_cut.swift)
# then edited with photo_tools/vehicle_cut.swift (positions in fractions of the cell, y down):
#   civic_f    blur 0.05 0.575 0.105 0.645 (number plate), blur 0.405 0.39 0.445 0.42 (parking ticket on the windscreen)
#   civic_r    blur 0.735 0.47 0.845 0.545 (number plate)
#   frv_f      blur 0.165 0.70 0.415 0.795 (number plate, blank in the photo)
#   frv_r      blur 0.585 0.49 0.80 0.575 (number plate, blank in the photo)
#   focus_f    blur 0.035 0.55 0.135 0.605 (number plate)
#   focus_r    blur 0.77 0.475 0.905 0.515 (number plate)
#   transit_f  poly 0 0 0 0.30,0.10 0.47,0.10 0.47,0.199 0.30,0.207 (the roof ladder's ends, above the roof)
#              fillh 0.315 0.19 0.455 0.335 (the roof ladder across the windscreen)
#              fillh 0.14 0.415 0.37 0.455 (sign-writing on the bonnet)
#              fillv 0.825 0.255 0.955 0.43 (sign-writing and phone number on the side)
#              poly 0.30 0.31 0.34 0.818,0.255 0.925,0.24 0.925,0.385 0.818,0.41 (a second-row window: the photo is a
#              panel van, Benji's is a double cab-in-van)
#   transit_r  blur 0.055 0.645 0.16 0.705 (number plate)
#   bus_f      fillh 0.165 0.685 0.245 0.72 (registration), fillh 0.545 0.455 0.80 0.535 (side lettering and logo),
#              fillh 0.11 0.585 0.30 0.615 (front lettering and logo). Its destination display is redrawn by the shader.
#   dest1      vehicle_cut text dest1.png 512 512 DINCondensed-Bold "4 WATERFORD" "4 DUBLIN AIRPORT" "4 THOMASTOWN"
#   dest2      vehicle_cut text dest2.png 512 512 DINCondensed-Bold "BACK IN SERVICE" "4 CARLOW" "4 GOWRAN"
#   blank      black
# The sheet (4 x 3 cells, colour):
set -e
cd "$(dirname "$0")"
T=../photo_tools
[ -x /tmp/couture_cut ] || swiftc -O "$T/couture_cut.swift" -o /tmp/couture_cut
COLOUR=1 /tmp/couture_cut atlas "../../Bog Couture/textures/bc_vehicles.png" 4 3 civic_f.png civic_r.png frv_f.png frv_r.png \
    focus_f.png focus_r.png transit_f.png transit_r.png bus_f.png dest1.png dest2.png blank.png
