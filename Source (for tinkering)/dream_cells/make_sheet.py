"""The sheet for the Mixer's dreamy sources (mixer_parts/dreamy.py, 1 Dec 2026), keyed out of four photographs (listed
in "ARTWORK SOURCES.txt"; keep the downloads outside the repo, each in its own folder):

    field.jpg    a backlit field of common cottongrass at Haroldswick, Unst (geograph 8357918)
    puffs.jpg    white cumulus against blue sky (Commons: White Cumulus Clouds against Blue Sky (4).jpg)
    cloudrow.jpg a row of cumulus against blue sky (Commons: White Cumulus Clouds against Blue Sky (2).jpg)
    heads.jpg    two heads of cottongrass, close (geograph 6502235)

    textures/bc_dream.png  2048 x 2048, four cells of 1024, stretched (the shader puts each photograph's aspect back):
        0 (top left)     the field: R the tufts (keyed off the dark grass, their own shading kept), G the grass's
                         brightness where there is no tuft, B how green it is (the blades)          aspect 1.365
        1 (top right)    the puffs: R the cloud's shading, G how much cloud (sky keyed out)          aspect 1.553
        2 (bottom left)  the row of cumulus, as 1                                                  aspect 1.778
        3 (bottom right) the two heads on their stems, cut out by the Mac (Vision): R brightness, G the cut-out,
                         B the green of the stems                                                   square, fitted

Run:  python3 -I make_sheet.py <folder holding the four photographs>   (compiles photo_tools/dream_key.swift and
couture_cut.swift; needs Xcode's command-line tools)"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
TEX = os.path.join(os.path.dirname(SRC), "Bog Couture", "textures")

if __name__ == "__main__":
    photos = os.path.abspath(sys.argv[1])
    with tempfile.TemporaryDirectory() as tmp:
        key, cut = os.path.join(tmp, "dream_key"), os.path.join(tmp, "couture_cut")
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "dream_key.swift"), "-o", key], check=True)
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "couture_cut.swift"), "-o", cut], check=True)
        cells = [os.path.join(tmp, "%d.png" % k) for k in range(4)]
        subprocess.run([key, "field", os.path.join(photos, "field.jpg"), cells[0]], check=True)
        subprocess.run([key, "sky", os.path.join(photos, "puffs.jpg"), cells[1]], check=True)
        subprocess.run([key, "sky", os.path.join(photos, "cloudrow.jpg"), cells[2]], check=True)
        heads = os.path.join(tmp, "heads_cut.png")
        subprocess.run([cut, "colour", os.path.join(photos, "heads.jpg"), heads], check=True, env=dict(os.environ, CELL="1024", FIT="0.96"))
        subprocess.run([key, "lifted", heads, cells[3]], check=True)
        subprocess.run([cut, "atlas", os.path.join(TEX, "bc_dream.png"), "2", "2"] + cells, check=True,
                       env=dict(os.environ, CELL="1024", COLOUR="1"))
    print("bc_dream.png: 4 cells")
