"""The sheets for the Mixer's Harry Clarke sources (mixer_parts/clarke.py), built from the cells in this folder:

    textures/bc_clarke.png     2048 x 2048 colour, one sheet (so each source costs one texture unit, as a front and
                               as a back):
                                 top half      windows/0_ .. 7_, panels of 512 px, 4 x 2 in file-name order
                                 bottom left   windows/8_ and 9_, whole windows of 512 x 1024 (stretched), side by side
                                 bottom right  figures/0_ .. 3_, cut-outs of 512 px, 2 x 2

How the cells were made (the photographs and scans are listed in "ARTWORK SOURCES.txt"; keep downloads outside the
repo):
    clarke_sheet cell <photo> windows/N_name.png 512 512 x0 y0 x1 y1      a panel: a crop of a photograph of the glass,
                                                                         levelled (photo_tools/clarke_sheet.swift)
    clarke_sheet cell <photo> windows/8_name.png 512 1024 x0 y0 x1 y1    a whole window; its width / height goes into
                                                                         clk_aspect in mixer_parts/clarke.py
    crop <scan> fig.png x0 y0 x1 y1, then CELL=512 couture_cut colour fig.png figures/N_name.png
                                                                         a figure cut out of an illustration
Run:  python3 make_sheets.py      (needs Xcode's command-line tools: it compiles photo_tools/clarke_sheet.swift)"""
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
TEX = os.path.join(os.path.dirname(SRC), "Bog Couture", "textures")


def cells(sub):
    fs = sorted((f for f in os.listdir(os.path.join(HERE, sub)) if f.endswith(".png")), key=lambda f: int(f.split("_")[0]))
    assert [int(f.split("_")[0]) for f in fs] == list(range(len(fs))), fs
    return [os.path.join(HERE, sub, f) for f in fs]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        tool = os.path.join(tmp, "clarke_sheet")
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "clarke_sheet.swift"), "-o", tool], check=True)
        win, fig = cells("windows"), cells("figures")
        assert len(win) == 10 and len(fig) == 4, (win, fig)
        args = []
        for i, f in enumerate(win[:8]):
            args += [f, str(512 * (i % 4)), str(512 * (i // 4))]
        args += [win[8], "0", "1024", win[9], "512", "1024"]
        for i, f in enumerate(fig):
            args += [f, str(1024 + 512 * (i % 2)), str(1024 + 512 * (i // 2))]
        subprocess.run([tool, "sheet", os.path.join(TEX, "bc_clarke.png"), "2048", "2048"] + args, check=True)
    print("bc_clarke.png: 8 panels, 2 windows, 4 figures")
