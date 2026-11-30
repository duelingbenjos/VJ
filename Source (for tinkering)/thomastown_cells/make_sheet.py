"""The sheet for the Mixer's Thomastown sources (mixer_parts/thomastown.py), cut from four photographs (CC0 and public
domain, listed in "ARTWORK SOURCES.txt"; keep the downloads outside the repo):

    grennan.png  Grennan Castle, its east face        File:Grennan Castle view east.png (A.-K. D., CC0)
    keep.png     Sweetman's (Mullins') Castle, the     File:Thomastown64.jpg (Sarah777, public domain); taken from the
                 keep at the west end of the bridge    bridge, so the tower is seen from the river side
    bridge.png   Thomastown bridge over the Nore       File:Thomastown Bridge.png (A.-K. D., CC0)
    train.png    a 22000 Class InterCity Railcar,      File:IÉ ICR at Laytown Railway station.jpg (Sparpo, CC0, July
                 three-quarter front, current livery   2026); its number plate painted over

    textures/bc_town.png   2048 x 2048 colour, four cells of 1024 (grennan top left, keep top right, bridge bottom left
                           (stretched: the shader puts its shape back, BRIDGE_ASPECT), train bottom right). Colours
                           lifted into 0.25..1 on black: max(r, g, b) > 0.15 is the silhouette, 0.25 exactly an opening
                           (a window hole, a doorway)

The outlines were traced by hand on gridded crops of each photograph (coordinates below are in the crop's pixels, then
turned into fractions of the photograph). Run:  python3 make_sheet.py <folder holding the four photographs>
A second sheet, textures/bc_bmd.png (2048 x 2048 colour), holds the Brown Mountain Diamond (the venue: photographs from
its own site, thebrownmountain.com, chosen with no people in them; see ARTWORK SOURCES.txt), three cells of 1024
(lane top left, diamond top right, stars bottom left; bottom right empty):
    lane      the farmhouse, its wall and the lane, the wooden diamond on its post: cut out of the blue sky (SKYBLUE; sky
              seen through the trees becomes an opening, MINHOLE=1), colours lifted as above, stretched to the cell
    diamond   the diamond of coloured lights at night (a crop, levelled: black stays black)
    stars     a night of stars over the place (the whole photograph, levelled, stretched)
(file names as in PHOTOS; needs Xcode's command-line tools: it compiles photo_tools/town_cut.swift and clarke_sheet.swift)
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
TEX = os.path.join(os.path.dirname(SRC), "Bog Couture", "textures")
PHOTOS = {"grennan": "grennan_east.png", "keep": "thomastown64.jpg", "bridge": "thomastown_bridge.png", "train": "icr_laytown.jpg",
          "lane": "bmd_lane.jpg", "diamond": "bmd_diamond.jpg", "stars": "bmd_stars.jpg"}


def frac(crop, size, pts):
    """crop = (x0, y0, x1, y1) fractions of the photo; size = (w, h) of the gridded crop image; pts in its pixels."""
    x0, y0, x1, y1 = crop
    return " ".join("%.5f %.5f" % (x0 + (x1 - x0) * x / size[0], y0 + (y1 - y0) * y / size[1]) for x, y in pts)


def box(crop, size, b):
    return frac(crop, size, [b[:2], b[2:]])


CELLS = []
# Grennan Castle, east face: the walls are straight, the ragged top is left to the sky threshold; the three doorways at
# the foot show the field through them: they and the three windows above are traced as openings (OPEN)
GE = (0.36, 0.44, 0.68, 0.80), (963, 720)
CELLS.append(("grennan", 1024, 1024, dict(SKY="0.62", ANCHOR="bottom", OPEN=";".join(frac(*GE, p) for p in [
    [(203, 452), (200, 360), (210, 330), (235, 315), (262, 322), (278, 345), (282, 452)],
    [(412, 452), (415, 350), (428, 318), (445, 310), (462, 325), (468, 360), (470, 452)],
    [(615, 448), (618, 350), (630, 318), (655, 302), (685, 312), (695, 340), (690, 448)],
    [(205, 110), (250, 105), (255, 200), (225, 208), (210, 170)],
    [(405, 130), (450, 140), (452, 215), (415, 218)],
    [(600, 100), (655, 100), (658, 190), (608, 192)]])),
              "0.3826 0.370 0.6350 0.370 0.6350 0.6672 0.3826 0.6672"))
# the keep: the tower with its two horns and the two broken gables between, cut off where the barn joins on the right
KP = (0.60, 0.12, 1.00, 0.57), (1000, 750)
CELLS.append(("keep", 1024, 1024, dict(SKY="0.70", ANCHOR="bottom"),
              frac(*KP, [(222, 598), (226, 450), (238, 300), (248, 180), (250, 25), (385, 25), (470, 25), (600, 60), (670, 20),
                         (806, 20), (806, 140), (788, 200), (782, 240), (782, 600)])))
# the bridge: the deck below its railing (the railing is open lattice against houses), four arches and the start of a
# fifth cut out of it (even-odd)
BR = (0.0, 0.38, 0.68, 0.60), (1400, 304)
CELLS.append(("bridge", 1024, 1024, dict(STRETCH="1"), ";".join([
    frac(*BR, [(92, 203), (300, 186), (500, 175), (700, 170), (900, 170), (1100, 175), (1300, 189), (1399, 196), (1399, 297), (92, 297)]),
    frac(*BR, [(298, 297), (318, 262), (352, 232), (400, 212), (460, 203), (515, 212), (555, 236), (580, 268), (592, 297)]),
    frac(*BR, [(650, 297), (664, 262), (698, 226), (748, 202), (800, 196), (850, 205), (888, 234), (908, 268), (916, 297)]),
    frac(*BR, [(985, 297), (998, 258), (1036, 218), (1098, 196), (1160, 196), (1208, 220), (1238, 258), (1252, 297)]),
    frac(*BR, [(1302, 297), (1312, 266), (1342, 242), (1400, 233), (1400, 297)]),
    frac(*BR, [(100, 297), (104, 246), (138, 230), (172, 242), (184, 297)])])))
# the railcar: cab and the train curving away behind it, down to the rails; the unit number painted over
TR = (0.30, 0.08, 0.80, 0.98), (1000, 1200)
CELLS.append(("train", 1024, 1024, dict(ANCHOR="bottom", PAINT=box(*TR, (332, 918, 438, 952))),
              frac(*TR, [(100, 1145), (95, 1010), (68, 960), (60, 860), (70, 700), (88, 600), (110, 530), (150, 470), (220, 430),
                         (300, 400), (360, 378), (460, 330), (560, 268), (660, 205), (760, 130), (810, 60), (825, 20), (870, 12),
                         (905, 25), (918, 80), (920, 150), (905, 260), (875, 340), (830, 430), (790, 520), (745, 600), (700, 680),
                         (660, 760), (620, 850), (560, 930), (540, 1010), (470, 1095), (450, 1145)])))

if __name__ == "__main__":
    photos = sys.argv[1]
    with tempfile.TemporaryDirectory() as tmp:
        cut, sheet = os.path.join(tmp, "town_cut"), os.path.join(tmp, "clarke_sheet")
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "town_cut.swift"), "-o", cut], check=True)
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "clarke_sheet.swift"), "-o", sheet], check=True)
        args = []
        for k, (name, cw, ch, env, outline) in enumerate(CELLS):
            out = os.path.join(HERE, "%d_%s.png" % (k, name))
            subprocess.run([cut, "cell", os.path.join(photos, PHOTOS[name]), out, str(cw), str(ch), outline],
                           check=True, env=dict(os.environ, **env))
            args += [out, str(1024 * (k % 2)), str(1024 * (k // 2))]
        subprocess.run([sheet, "sheet", os.path.join(TEX, "bc_town.png"), "2048", "2048"] + args, check=True)
        lane, dia, stars = (os.path.join(HERE, "b%d_%s.png" % (k, n)) for k, n in enumerate(("lane", "diamond", "stars")))
        subprocess.run([cut, "cell", os.path.join(photos, PHOTOS["lane"]), lane, "1024", "1024", "0 0 1 0 1 1 0 1"],
                       check=True, env=dict(os.environ, SKY="0.30", SKYBLUE="1", STRETCH="1", MINHOLE="1"))
        subprocess.run([sheet, "cell", os.path.join(photos, PHOTOS["diamond"]), dia, "1024", "1024", "0.42", "0.22", "0.82", "0.72"], check=True)
        subprocess.run([sheet, "cell", os.path.join(photos, PHOTOS["stars"]), stars, "1024", "1024", "0", "0", "1", "1"], check=True)
        subprocess.run([sheet, "sheet", os.path.join(TEX, "bc_bmd.png"), "2048", "2048", lane, "0", "0", dia, "1024", "0",
                        stars, "0", "1024"], check=True)
    print("bc_town.png: grennan, keep, bridge, train; bc_bmd.png: lane, diamond, stars")
