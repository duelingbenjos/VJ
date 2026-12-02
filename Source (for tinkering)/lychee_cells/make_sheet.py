"""The two sheets for mixer_parts/lychee.py (2 Dec 2026, the Y2K chrome side), all pre-rendered here with SceneKit
(make_lychee.swift) so the presets only read pictures: no 3D runs at the gig.

    textures/bc_lychee.png     2048 x 2048, four cells of 1024, PREMULTIPLIED (put over a ground as g * (1 - a) + rgb)
        0 (top left)     the hero: a sliotar in cling film, barcode and a lime sticker, tilted, its hard shadow down-right
        1 (top right)    a second hero: a can of orange (not used until HEROES in lychee.py names it)
        2 (bottom left)  the neon chrome barbed tribal spikes, radiating, mint glow and light streaks (a = 0 in the glow)
        3 (bottom right) stucco, tileable (mirrored): r the relief lit from the top left, g the height, b grit; a = 1
    textures/bc_lyc_words.png  2048 x 4096, cells of 1024 x 256 (2 across, 16 down), PREMULTIPLIED
        slogan k (0..7), frame f (0..3, the word turning -14, -5, +5, +14 degrees): column f % 2, row 2k + f // 2.
        Our own spiky stroke lettering (make_lychee.swift GLYPHS), pearl chrome, dark teal sides, cyan glow.

The words are taken ONLY from the APPROVED list in SLOGANS.txt (checked here, the run stops on any other line). To
add a hero: draw it in make_lychee.swift (renderHero), put it in a free cell here, and add its cell to HEROES in
mixer_parts/lychee.py. A new slogan: change WORDS (eight lines, each on the approved list) and run again.

Run:  python3 -I make_sheet.py        (needs Xcode's command-line tools; about half a minute)
"""
import os
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
PACK = os.path.dirname(SRC)
TEX = os.path.join(PACK, "Bog Couture", "textures")

WORDS = ["ANY CRAIC", "SURE G'WAN", "LET'S GO", "FIERCE MILD", "AMEN LADS", "TRAIN!!!", "CLASS", "GET STUCK IN"]
HEROES = ["sliotar", "can"]      # cells 0 and 1 of bc_lychee.png


def approved():
    out, on = set(), False
    for line in open(os.path.join(PACK, "SLOGANS.txt"), encoding="utf-8"):
        s = line.strip()
        if s == "== APPROVED SLOGANS ==":
            on = True
        elif s == "== END ==":
            on = False
        elif on and s and not s.startswith("#"):
            out.add(s.split("@")[0].strip())
    return out


def write_png(path, w, h, rgba):
    raw = b"".join(b"\x00" + rgba[y * w * 4:(y + 1) * w * 4] for y in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    tmp = path + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, path)


def paste(sheet, sw, cell, cw, ch, cx, cy):
    for y in range(ch):
        o = ((cy * ch + y) * sw + cx * cw) * 4
        sheet[o:o + cw * 4] = cell[y * cw * 4:(y + 1) * cw * 4]


if __name__ == "__main__":
    ok = approved()
    bad = [w for w in WORDS if w not in ok]
    if bad:
        raise SystemExit("not on the APPROVED list in SLOGANS.txt: %s" % ", ".join(bad))
    if any("BOG" in w.upper() for w in WORDS):
        raise SystemExit("no BOG on screen")
    with tempfile.TemporaryDirectory() as tmp:
        exe = os.path.join(tmp, "make_lychee")
        subprocess.run(["swiftc", "-O", os.path.join(HERE, "make_lychee.swift"), "-o", exe], check=True)
        subprocess.run([exe, tmp, "all"] + WORDS, check=True)

        def cell(name):
            return open(os.path.join(tmp, name + ".rgba"), "rb").read()
        sheet = bytearray(2048 * 2048 * 4)
        for k, h in enumerate(HEROES):
            paste(sheet, 2048, cell("hero_" + h), 1024, 1024, k % 2, k // 2)
        paste(sheet, 2048, cell("spikes"), 1024, 1024, 0, 1)
        paste(sheet, 2048, cell("stucco"), 1024, 1024, 1, 1)
        write_png(os.path.join(TEX, "bc_lychee.png"), 2048, 2048, bytes(sheet))
        words = bytearray(2048 * 4096 * 4)
        for k in range(len(WORDS)):
            for f in range(4):
                paste(words, 2048, cell("word_%d_%d" % (k, f)), 1024, 256, f % 2, 2 * k + f // 2)
        write_png(os.path.join(TEX, "bc_lyc_words.png"), 2048, 4096, bytes(words))
    print("bc_lychee.png, bc_lyc_words.png: %d heroes, %d slogans" % (len(HEROES), len(WORDS)))
