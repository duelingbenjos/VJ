"""The gondola's sprite for mixer_parts/xmas_snow.py (5 Dec 2026, xmas snow): a generic 80s Alpine cable car, drawn here
pixel by pixel (our own drawing; no real maker, livery or lift). Writes ../../Bog Couture/textures/bc_xgondola.png,
64 x 64 RGBA, the car in the top-left 32 x 34 pixels (the grip at the top, its middle between columns 15 and 16), read
point by point (sampler_pc_). Pure Python (zlib), no PIL. Re-run: python3 snow_cells/make_gondola.py

The left half of each row is drawn; the right half is its mirror (a car seen side on, the hanger in the middle).
"""
import os
import struct
import zlib

PAL = {
    ".": (0, 0, 0, 0),
    "K": (24, 18, 40, 255),       # outline, a deep violet (never pure black: the room is lit)
    "R": (222, 34, 46, 255),      # the red body
    "r": (150, 18, 40, 255),      # its shade
    "W": (246, 240, 226, 255),    # the white band
    "B": (96, 176, 244, 255),     # glass
    "b": (46, 92, 186, 255),      # glass in shadow
    "L": (214, 240, 255, 255),    # glass highlight
    "G": (170, 176, 192, 255),    # metal
    "g": (92, 94, 116, 255),      # metal in shadow
    "Y": (255, 214, 72, 255),     # the lamp on the roof
    "S": (255, 255, 255, 255),    # snow on the roof
}

HALF = [
    "..........KKKKKK",   # 0  the grip's carriage on the rope
    ".........KGGGGGG",
    "........KgKGGGgG",   # 2  wheels
    "........KgKKKKKK",
    ".........KK...KG",
    ".............KGg",   # 5  the hanger
    ".............KGg",
    ".............KGg",
    ".............KGg",
    ".............KGg",
    ".............KGg",
    "............KGGg",
    "...........KGGgg",
    "....SSSSSSSKKKKK",   # 13 snow on the roof
    "...KKKKKKKKGGGGG",
    "..KGGGGGGGGGGGGG",
    "..KGGGGGGGGGGGYY",
    "..KgggggggggggKK",
    ".KRRRRRRRRRRRRRR",   # 18 the body
    ".KRKKKKKKKKKKKKK",
    ".KRKLLBBBKLBBBBB",   # 20 three windows
    ".KRKLBBBBKLBBBBB",
    ".KRKBBBBBKBBBBBB",
    ".KRKBBBBbKBBBBBb",
    ".KRKBBBbbKBBBBbb",
    ".KRKbbbbbKbbbbbb",
    ".KRKKKKKKKKKKKKK",
    ".KWWWWWWWWWWWWWW",   # 27 the white band
    ".KRRRRRRRRRRRRRR",
    ".KRRRRRRRRRRRRRR",
    ".KrrrrrrrrrrrrrK",
    "..KrrrrrrrrrrrKG",   # 31 the floor's runner
    "...KKKKKKKKKKKKK",
    "................",
]


def rows():
    out = []
    for h in HALF:
        assert len(h) == 16, h
        out.append(h + h[::-1])
    return out


def write_png(path, w, h, px):
    raw = b"".join(b"\x00" + bytes(px[y * w * 4:(y + 1) * w * 4]) for y in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


def main():
    W = H = 64
    px = [0] * (W * H * 4)
    for y, row in enumerate(rows()):
        for x, ch in enumerate(row):
            px[(y * W + x) * 4:(y * W + x) * 4 + 4] = PAL[ch]
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "..", "Bog Couture", "textures", "bc_xgondola.png")
    write_png(out, W, H, px)
    print("wrote", os.path.normpath(out))
    for r in rows():
        print(r)


if __name__ == "__main__":
    main()
