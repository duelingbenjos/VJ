"""The sheet for the Mixer's homeplace sources (mixer_parts/homeplace.py), from the cut-out cells in this folder:

    textures/bc_homeplace.png   4 x 4 colour cells of 512 px, in file-name order (the number in front is the cell):
        0 a white monobloc chair       1 an ash hurl                   2 a sliotar (its maker's name taken off)
        3 a knitting needle            4 Aran honeycomb stitch, close  5 an Aran cardigan
        6 a Singer 66 head (decals off) 7 a Singer treadle (names off)  8 a green slatted bench
        9 a rotary clothes line        10 a Singer Spartan (name off)  11 a skein with needles
        12 a ball of wool with needles; 13-15 empty

Each cell was cut from a photograph (listed in "ARTWORK SOURCES.txt") by photo_tools/couture_cut.swift ("colour"), the
sliotar and the needle with a hand-drawn MASK (maskgen.swift), the names painted out from the paint around them.
Run:  python3 make_sheet.py      (needs Xcode's command-line tools: it compiles photo_tools/couture_cut.swift)"""
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
TEX = os.path.join(os.path.dirname(SRC), "Bog Couture", "textures")

if __name__ == "__main__":
    cells = sorted(f for f in os.listdir(HERE) if f.endswith(".png"))
    assert [int(f.split("_")[0]) for f in cells] == list(range(len(cells))) and len(cells) <= 16, cells
    with tempfile.TemporaryDirectory() as tmp:
        tool = os.path.join(tmp, "couture_cut")
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "couture_cut.swift"), "-o", tool], check=True)
        subprocess.run([tool, "atlas", os.path.join(TEX, "bc_homeplace.png"), "4", "4"] + [os.path.join(HERE, f) for f in cells],
                       check=True, env=dict(os.environ, CELL="512", COLOUR="1"))
    print("bc_homeplace.png: %d cells" % len(cells))
