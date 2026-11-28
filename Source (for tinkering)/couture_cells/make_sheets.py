"""The sheets for the Mixer's couture sources (mixer_parts/couture.py), built from the cut-out cells in this folder:

    textures/bc_couture.png   4 x 2 grey cells of 512 px, from couture/ in file-name order (the number in front is
                              the cell: 0-3 the Tara Brooch, front and back, ring and pin; 4 the lipstick; 5-7 the bags)
    textures/bc_botanica.png  8 x 4 colour cells of 256 px, from botanica/, in the order botanica.txt lists them
    textures/bc_dandelion.png 2 x 1 colour cells of 512 px, from dandelion/ (0 a clock on its stem, 1 a clock)
    textures/bc_lichen.png    2 x 2 colour tiles of 512 px, from lichen/ (close-ups, not cut out: 0-1 lichen, 2-3 moss)

Run:  python3 make_sheets.py      (needs Xcode's command-line tools: it compiles photo_tools/couture_cut.swift)
A new species for "botanica": cut it out (couture_cut colour <photo> botanica/<name>.png), add a line to
botanica/botanica.txt, record the photo in "ARTWORK SOURCES.txt", run this, then build the Mixer (mixer.py reads the
count from botanica.txt)."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
TEX = os.path.join(os.path.dirname(SRC), "Bog Couture", "textures")
BOT_MAX = 32


def botanica_cells():
    """The species cells listed in botanica/botanica.txt: [(file, what it is)]."""
    out = []
    for line in open(os.path.join(HERE, "botanica", "botanica.txt"), encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        f, _, what = line.partition(" ")
        if not os.path.exists(os.path.join(HERE, "botanica", f)):
            raise SystemExit("botanica.txt names %s, which is not in couture_cells/botanica" % f)
        out.append((f, what.strip()))
    if not 1 <= len(out) <= BOT_MAX:
        raise SystemExit("botanica.txt: %d species, the sheet holds 1 to %d" % (len(out), BOT_MAX))
    return out


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        tool = os.path.join(tmp, "couture_cut")
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "couture_cut.swift"), "-o", tool], check=True)
        grey = sorted(f for f in os.listdir(os.path.join(HERE, "couture")) if f.endswith(".png"))
        assert len(grey) == 8 and [int(f.split("_")[0]) for f in grey] == list(range(8)), grey
        subprocess.run([tool, "atlas", os.path.join(TEX, "bc_couture.png"), "4", "2"] +
                       [os.path.join(HERE, "couture", f) for f in grey], check=True, env=dict(os.environ, CELL="512"))
        bot = botanica_cells()
        subprocess.run([tool, "atlas", os.path.join(TEX, "bc_botanica.png"), "8", "4"] +
                       [os.path.join(HERE, "botanica", f) for f, _ in bot], check=True,
                       env=dict(os.environ, CELL="256", COLOUR="1"))
        for name, cols, rows in (("dandelion", 2, 1), ("lichen", 2, 2)):
            cells = sorted(f for f in os.listdir(os.path.join(HERE, name)) if f.endswith(".png"))
            assert len(cells) == cols * rows, (name, cells)
            subprocess.run([tool, "atlas", os.path.join(TEX, "bc_%s.png" % name), str(cols), str(rows)] +
                           [os.path.join(HERE, name, f) for f in cells], check=True,
                           env=dict(os.environ, CELL="512", COLOUR="1"))
    print("bc_couture.png: 8 cells; bc_botanica.png: %d species (%s)" % (len(bot), ", ".join(w for _, w in bot)))
