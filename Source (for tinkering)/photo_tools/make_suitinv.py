#!/usr/bin/env python3
"""make_suitinv.py: the pixel sprites of the Mixer's suit invaders (mixer_parts/suitinvaders.py), 10 Dec 2026.

Writes "Bog Couture/textures/bc_suitinv.png": 256 x 256 RGB, read in the shader one texel per pixel. Every sprite is
drawn here by hand, as the rows of characters below (nothing is copied from any game, or from any deck of cards).
The three colour channels are three inks, mixed in the shader, so one sheet holds sprites of up to three colours:

    red    the sprite's own colour (a suit's colour, an officer's robe, the joker's cap)     '#' full, 'o' dark
    green  white (faces, ermine, the bells)                                                 'w' full, 'v' grey
    blue   gold (crowns, hair, trim)                                                        'y' full, 'u' dark
    '.' is off (black shows through: that is how the eyes are made)

Layout (x, y of the top left texel; see SHEET in mixer_parts/suitinvaders.py):
    y 0     the four suit invaders, two frames each, in cells of 16 x 16: spade, heart, diamond, club (x = 32 suit + 16 frame)
    y 16    the four suits as pieces, 7 x 7, in cells of 8 (x = 8 suit): what a hit invader bursts into
    y 24    the four suits as crumbs, 5 x 5, in cells of 8 (x = 8 suit)
    y 32    the officers, our own pixel jack, queen and king, two frames each, 24 x 20 in cells of 32 (x = 64 officer + 32 frame)
    y 64    the joker, two frames, 15 x 15 in cells of 16
Run:  python3 make_suitinv.py            (the standard library only, Python 3.9 and up; the same bytes every time)
      python3 make_suitinv.py --preview out.png     also a x8 preview in the four-colour deck's colours
"""
import os
import struct
import sys
import zlib

N = 256
INK = {"#": (255, 0, 0), "o": (120, 0, 0), "w": (0, 255, 0), "v": (0, 140, 0), "y": (0, 0, 255), "u": (0, 0, 130),
       ".": (0, 0, 0)}

# ---------------------------------------------------------------- the suit invaders: 13 x 13 in a 16 x 16 cell
# a suit with eyes, and feet that step (frame 0, frame 1)
SPADE = ["......#......",
         ".....###.....",
         "....#####....",
         "...#######...",
         "..#########..",
         ".###########.",
         "###..###..###",
         "###..###..###",
         "#############",
         ".####.#.####.",
         "......#......",
         ".....###.....",
         "...#######..."]
SPADE_F1 = SPADE[:11] + ["....#####....",
                         "..###...###.."]
HEART = ["..###...###..",
         ".#####.#####.",
         "#############",
         "###..###..###",
         "###..###..###",
         "#############",
         "#############",
         ".###########.",
         "..#########..",
         "...#######...",
         "....#####....",
         ".....###.....",
         "....#...#...."]
HEART_F1 = HEART[:11] + ["....#####....",
                         "..##.....##.."]
DIAMOND = ["......#......",
           ".....###.....",
           "....#####....",
           "...#######...",
           "#.#########.#",
           ".###..#..###.",
           ".###..#..###.",
           "..#########..",
           "...#######...",
           "....#####....",
           ".....###.....",
           "......#......",
           ".....#.#....."]
DIAMOND_F1 = DIAMOND[:4] + ["..#########..",
                            ".###..#..###.",
                            ".###..#..###.",
                            "#.#########.#"] + DIAMOND[8:11] + ["......#......",
                                                                 "....##.##...."]
CLUB = [".....###.....",
        "....#####....",
        "....#####....",
        "....#####....",
        ".###.###.###.",
        "#############",
        "##..#####..##",
        "##..#####..##",
        ".###.###.###.",
        "......#......",
        ".....###.....",
        "....#####....",
        "...##...##..."]
CLUB_F1 = CLUB[:11] + ["...#######...",
                       ".###.....###."]
SUITS = [(SPADE, SPADE_F1), (HEART, HEART_F1), (DIAMOND, DIAMOND_F1), (CLUB, CLUB_F1)]

# ---------------------------------------------------------------- the suits as pieces (7 x 7) and crumbs (5 x 5)
PIECES = [["...#...", "..###..", ".#####.", "#######", "##.#.##", "...#...", "..###.."],
          [".##.##.", "#######", "#######", "#######", ".#####.", "..###..", "...#..."],
          ["...#...", "..###..", ".#####.", "#######", ".#####.", "..###..", "...#..."],
          ["..###..", "..###..", "##.#.##", "#######", "##.#.##", "...#...", "..###.."]]
CRUMBS = [["..#..", ".###.", "#####", "#.#.#", ".###."],
          [".#.#.", "#####", "#####", ".###.", "..#.."],
          ["..#..", ".###.", "#####", ".###.", "..#.."],
          [".###.", ".###.", "#####", "#.#.#", ".###."]]

# ---------------------------------------------------------------- the officers: 24 x 20 in a 32 x 32 cell
# the jack: a soft cap with a feather, bobbed hair curling out, a clean chin, a gold collar
JACK = ["...................w....",
        "..................ww....",
        "......#########..ww.....",
        "....#############w......",
        "...###############......",
        "...yyyyyyyyyyyyyyy......",
        "....uwwwwwwwwwwwu.......",
        "...uuww..www..wwuu......",
        "...uuww..www..wwuu......",
        "...uuwwwwwwwwwwwuu......",
        "...uuwwwww.wwwwwuu......",
        "..uuuwwwwwwwwwwwuuu.....",
        ".uuuuww.wwwww.wwuuuu....",
        ".uuu.www.....www.uuu....",
        ".uu...wwwwwwwww...uu....",
        ".......wwwwwww..........",
        "....yyyyywwwyyyyy.......",
        "..#####yyyyyyy#####.....",
        ".########yyy########....",
        "#####################..."]
# the queen: a crown of three points with pearls, long hair, lips, a necklace
QUEEN = ["......w.....w.....w.....",
         "......y.....y.....y.....",
         ".....yyy...yyy...yyy....",
         ".....yyyyyyyyyyyyyyy....",
         ".....y#yyyy#yyyy#yyy....",
         ".....yyyyyyyyyyyyyyy....",
         "....uuwwwwwwwwwwwwwuu...",
         "...uuuww..wwwww..wwuuu..",
         "...uuuww..wwwww..wwuuu..",
         "...uuuwwwwwwwwwwwwwuuu..",
         "...uuuwwwwww.wwwwwwuuu..",
         "...uuuwwwwwwwwwwwwwuuu..",
         "...uuuuwwww###wwwwuuuu..",
         "...uuuu.wwwwwwwww.uuuu..",
         "...uuuu..wwwwwww..uuuu..",
         "..uuuu...ywywywy...uuuu.",
         "..uuu..##wwwwwww##..uuu.",
         ".uuu.#####wwwww#####.uuu",
         ".uu.########w########.uu",
         "...###################.."]
# the king: a heavy crown with a cross, a moustache and a square beard, an ermine collar
KING = ["...........yy...........",
        "..........yyyy..........",
        "....y......yy......y....",
        "....yy....yyyy....yy....",
        "....yyy..yyyyyy..yyy....",
        "....yyyyyyyyyyyyyyyy....",
        "....y##yy##yy##yy##y....",
        "....yyyyyyyyyyyyyyyy....",
        "....wwwwwwwwwwwwwwww....",
        "....ww..wwwwwwww..ww....",
        "....ww..wwwwwwww..ww....",
        "....wwwwwww..wwwwwww....",
        "....vvvvvvvvvvvvvvvv....",
        "....vvvvv......vvvvv....",
        ".....vvvvvvvvvvvvvv.....",
        "..wwwwvvvvvvvvvvvvwwww..",
        ".wwowwwvvvvvvvvvvwwwoww.",
        "###wwowwwvvvvvvwwwowww##",
        "#####wwwowwvvwwowww#####",
        "########wwwwwwww########"]


def look(rows, eyes, dx):
    """Frame two of an officer: the eyes (the holes in the face on the given rows) moved dx pixels across, so it looks
    the way the fleet is marching."""
    out = []
    for y, r in enumerate(rows):
        if y in eyes:
            lo, hi = r.index("w"), len(r) - 1 - r[::-1].index("w")
            holes = [x for x in range(lo, hi + 1) if r[x] == "."]
            r2 = list(r)
            for x in holes:
                r2[x] = "w"
            for x in holes:
                r2[x + dx] = "."
            r = "".join(r2)
        out.append(r)
    return out


OFFICERS = [(JACK, look(JACK, (7, 8), 1)), (QUEEN, look(QUEEN, (7, 8), 1)), (KING, look(KING, (9, 10), 1))]

# ---------------------------------------------------------------- the joker: 15 x 15 in a 16 x 16 cell
# a jester's head: a cap of three points, half in his colour and half in gold, a bell on each; a wide grin; a ruff
JOKER = ["w......w......w",
         "#......#......y",
         "##....##y....yy",
         ".##...##y...yy.",
         ".###.###yy.yyy.",
         "..######yyyyy..",
         "..wwwwwwwwwww..",
         "..ww..www..ww..",
         "..ww..www..ww..",
         "..wwwwwwwwwww..",
         "..w.wwwwwww.w..",
         "..ww.......ww..",
         "...wwwwwwwww...",
         ".#y#y#y#y#y#y#.",
         "#y#y#y#y#y#y#y#"]
JOKER_F1 = [".w.....w.....w.",
            ".#.....#.....y.",
            ".##...##y...yy.",
            ".##...##y...yy.",
            ".###.###yy.yyy.",
            "..######yyyyy..",
            "..wwwwwwwwwww..",
            "..ww..www..ww..",
            "..ww..www..ww..",
            "..wwwwwwwwwww..",
            "..ww.wwwww.ww..",
            "..www.....www..",
            "...wwwwwwwww...",
            ".y#y#y#y#y#y#y.",
            "y#y#y#y#y#y#y#y"]


class Sheet:
    """An RGB picture, written as a PNG with the standard library."""
    def __init__(self, w, h, fill=(0, 0, 0)):
        self.w, self.h = w, h
        self.rows = [bytearray(bytes(fill) * w) for _ in range(h)]

    def set(self, x, y, c):
        self.rows[y][3 * x:3 * x + 3] = bytes(c)

    def get(self, x, y):
        return tuple(self.rows[y][3 * x:3 * x + 3])

    def save(self, path):
        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
        raw = b"".join(b"\x00" + bytes(r) for r in self.rows)
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def put(im, x0, y0, rows, w):
    for r in rows:
        if len(r) != w:
            raise SystemExit("a sprite row is %d wide, not %d: %r" % (len(r), w, r))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            im.set(x0 + x, y0 + y, INK[ch])


def build():
    im = Sheet(N, N)
    for k, frames in enumerate(SUITS):
        for f, rows in enumerate(frames):
            assert len(rows) == 13
            put(im, 32 * k + 16 * f + 1, 1, rows, 13)
    for k in range(4):
        put(im, 8 * k, 16, PIECES[k], 7)
        put(im, 8 * k, 24, CRUMBS[k], 5)
    for k, frames in enumerate(OFFICERS):
        for f, rows in enumerate(frames):
            assert len(rows) == 20
            put(im, 64 * k + 32 * f, 32, rows, 24)
    put(im, 0, 64, JOKER, 15)
    put(im, 16, 64, JOKER_F1, 15)
    return im


def preview(im, path):
    """The sheet's top 80 rows, x8, in the colours the shader gives them (the four-colour deck; robes green, red, blue)."""
    deck = [(245, 245, 235), (255, 33, 56), (26, 217, 255), (56, 255, 77)]
    robe = [(56, 255, 77), (255, 33, 56), (26, 158, 255)]
    out = Sheet(N * 8, 80 * 8, (6, 6, 10))
    for y in range(80):
        for x in range(N):
            r, g, b = im.get(x, y)
            if not (r or g or b):
                continue
            if y < 32:
                a = deck[(x // 32 if y < 16 else x // 8) % 4]
            elif y < 64:
                a = robe[min(x // 64, 2)]
            else:
                a = (255, 51, 217)
            c = tuple(min(255, int(a[i] * r / 255.0 + 245 * g / 255.0 + (255, 199, 51)[i] * b / 255.0)) for i in range(3))
            for yy in range(8):
                for xx in range(8):
                    out.set(x * 8 + xx, y * 8 + yy, c)
    out.save(path)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.normpath(os.path.join(here, "..", "..", "Bog Couture", "textures", "bc_suitinv.png"))
    sheet = build()
    sheet.save(out)
    print("wrote", out)
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(sheet, sys.argv[2])
        print("wrote", sys.argv[2])
