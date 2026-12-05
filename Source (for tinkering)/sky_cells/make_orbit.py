"""bc_skyorbit.png (2048 x 2048), the orbit source's sheet:
    A  top, 2048 x 1024: NASA's Black Marble 2016 (VIIRS night lights, public domain; GIBS layer VIIRS_Black_Marble),
       equirectangular, lon 52 W .. 44 E, lat 74 N .. 26 N (pixel edges), 0.047 deg a pixel
    B  bottom left, 1024 x 1024: the same, Ireland at its own resolution (500 m), lon 11 W .. 5 W, lat 55.5 N .. 51.2 N
    C  bottom right: the Brown Mountain Diamond's lights (512 x 512, from textures/bc_bmd.png, the venue's own photograph),
       eight County Kilkenny town names (512 x 64 strips, Futura Bold, white on black, left-aligned), the approved line
       LIVE FROM THE BROWN MOUNTAIN (1024 x 128), and a strip of the real sky (1024 x 384: NASA SVS Deep Star Maps 2020,
       Cygnus and the Rift, RA 19h-23h, Dec +27..+49.5, levelled)
usage: make_orbit.py <work dir> <out.png>"""
import json, os, subprocess, sys
W, OUT = sys.argv[1], sys.argv[2]
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Bog Couture", "textures")   # this pack's
TOWNS = ["KILKENNY", "CASTLECOMER", "BALLYRAGGET", "GOWRAN", "PAULSTOWN", "FRESHFORD", "THOMASTOWN", "CALLAN"]
ops = [
    {"op": "image", "path": W + "/dl/gibs/regA.png", "dst": [0, 0, 2048, 1024]},
    {"op": "image", "path": W + "/dl/gibs/regB.png", "dst": [0, 1024, 1024, 1024]},
    {"op": "image", "path": TEX + "/bc_bmd.png", "src": [1024, 0, 1024, 1024], "dst": [1024, 1024, 512, 512]},
    {"op": "image", "path": W + "/stars_cyg.png", "dst": [1024, 1664, 1024, 384]},
]
for i, t in enumerate(TOWNS):
    ops.append({"op": "text", "t": t, "x": 1536 + 10, "y": 1024 + i * 64 + 48, "s": 42, "font": "Futura-Bold", "c": [1, 1, 1]})
ops.append({"op": "text", "t": "LIVE FROM THE BROWN MOUNTAIN", "x": 1024 + 44, "y": 1536 + 82, "s": 48, "font": "Futura-Bold", "c": [1, 1, 1]})
json.dump({"w": 2048, "h": 2048, "bg": [0, 0, 0], "ops": ops}, open(W + "/orbit_ops.json", "w"))
subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), "draw"), W + "/orbit_ops.json", OUT], check=True)
