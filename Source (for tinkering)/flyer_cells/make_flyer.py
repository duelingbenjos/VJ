"""The two sheets of the Xmas flyer parts (mixer_parts/xmas_flyer.py, 5 Dec 2026), all drawn here: no photographs.

    textures/bc_xflyer.png   2048 x 2048: the chrome type LAST / CHRISTMAS as data, the robot snowman (ray-marched),
                             the flyer clutter (flyer_draw.swift says where each cell is)
    textures/bc_xpirate.png  1024 x 128: the pirate overlay's lettering in a 5 x 7 pixel font drawn from the table
                             below, one 8-pixel row each (R the letters, G the colour of each message in the ticker)

Run:  python3 -I make_flyer.py        (compiles flyer_draw.swift with swiftc -O; about half a minute)
It prints PIRATE_TICKER_PX, which mixer_parts/xmas_flyer.py must match."""
import os
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
TEX = os.path.join(os.path.dirname(SRC), "Bog Couture", "textures")


def png(raw, w, h, out, ch=4):
    """8-bit rows (top first, straight alpha) to a PNG, as they are."""
    assert len(raw) == w * h * ch
    rows = b"".join(b"\x00" + raw[y * w * ch:(y + 1) * w * ch] for y in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    ct = {4: 6, 3: 2}[ch]
    open(out, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0)) +
                          chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- the pixel font: 5 x 7, rows top first, '#' lit
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    " ": ["....."] * 7,
}
ADV = 6

# the ticker's shout-outs, made up (for Benji's approval), between stars; 2PENG is the one act named (Benji, 5 Dec)
SHOUTS = [
    "BIG UP ALL THE ELVES",
    "RUDOLPH IN THE AREA",
    "REWIND SELECTA!",
    "BIG UP 2PENG",
    "MASSIVE SHOUT TO THE NORTH POLE CREW",
    "BIG UP THE MINCE PIE MASSIVE",
    "SANTA ON THE ROOF - MIND THE AERIAL",
    "ALL THE SNOWMEN SKANKING IN THE GARDEN",
    "NUFF RESPECT TO THE REINDEER RUDE BOYS",
    "TURN YOUR STOCKINGS UP",
    "JINGLE BELLS ON THE AMEN BREAK",
    "TO ALL THE RAVERS UNDER THE MISTLETOE",
    "SNOW IS FALLING - BASS IS CALLING",
    "ONE MORE TIME FOR THE TURKEY",
    "2PENG IN THE MIX",
    "TINSEL ON THE DECKS",
    "WHEEL IT UP!",
    "STRICTLY CHRISTMAS JUNGLE",
]
# the other rows: 0 call sign, 1 ON AIR, 2 BREAKING BEAT, 3 NO SIGNAL, 4 the dial's numbers (in 20-pixel steps), 5 FM,
# 6 STEREO, 7 the stars; row 4 holds the dial's numbers, each centred on x = 12 + 24 i (88, 92, ... 108); rows 8-15 the ticker (up to 8 x 1024 pixels)
ROWS = ["XMAS FM 101.4", "ON AIR", "BREAKING BEAT", "NO SIGNAL", None, "FM", "STEREO", "*"]
DIAL = ["88", "92", "96", "100", "104", "108"]
DIAL_STEP = 24


def pixel_sheet():
    W, H = 1024, 128
    r = bytearray(W * H)
    gch = bytearray(W * H)

    def text(s, x0, y0, col=0):
        x = x0
        for ch in s:
            for yy, row in enumerate(FONT[ch]):
                for xx, v in enumerate(row):
                    if v == "#" and 0 <= x + xx < W:
                        r[(y0 + yy) * W + x + xx] = 255
            for yy in range(8):
                for xx in range(ADV):
                    if 0 <= x + xx < W:
                        gch[(y0 + yy) * W + x + xx] = col
            x += ADV
        return x
    for i, s in enumerate(ROWS):
        if s:
            text(s, 0, i * 8)
    for i, d in enumerate(DIAL):
        text(d, i * DIAL_STEP + 12 - (len(d) * ADV - 1) // 2, 4 * 8)
    # the ticker: one long line, cut into rows of 1024 (G: which colour, 1..4 per message, 0 the separators)
    line = []
    for i, s in enumerate(SHOUTS):
        line.append(("  *  ", 0))
        line.append((s, 1 + i % 4))
    total = sum(len(s) for s, _ in line) * ADV
    assert total <= 8 * W, total
    x = 0
    for s, col in line:
        for ch in s:
            for xx in range(ADV):               # column by column, so a letter can run on from one row to the next
                row, cx = divmod(x + xx, W)
                for yy in range(8):
                    lit = yy < 7 and xx < 5 and FONT[ch][yy][xx] == "#"
                    r[(64 + row * 8 + yy) * W + cx] = 255 if lit else 0
                    gch[(64 + row * 8 + yy) * W + cx] = col * 60
            x += ADV
    raw = bytearray(W * H * 3)
    raw[0::3] = r
    raw[1::3] = gch
    png(bytes(raw), W, H, os.path.join(TEX, "bc_xpirate.png"), ch=3)
    print("PIRATE_TICKER_PX = %d" % total)


if __name__ == "__main__":
    pixel_sheet()
    if "--pirate-only" not in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            exe = os.path.join(tmp, "flyer_draw")
            subprocess.run(["swiftc", "-O", "-o", exe, os.path.join(HERE, "flyer_draw.swift")], check=True)
            raw = os.path.join(tmp, "flyer.rgba")
            subprocess.run([exe, raw], check=True)
            png(open(raw, "rb").read(), 2048, 2048, os.path.join(TEX, "bc_xflyer.png"))
    print("written to", TEX)
