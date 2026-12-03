"""The two sheets of the Mixer's space sources (mixer_parts/space.py, 3 Dec 2026), cut from NASA photographs (all public
domain; listed in "ARTWORK SOURCES.txt"). Keep the downloads outside the repo, in a folder of their own, named:

    pillars.jpg      the Pillars of Creation, Hubble 2014 (Commons: Pillars of creation 2014 HST WFC3-UVIS full-res denoised.jpg)
    cliffs.jpg       the Cosmic Cliffs in Carina, Webb 2022 (NASA's Webb Reveals Cosmic Cliffs, Glittering Landscape of Star Birth.jpg)
    mystic.jpg       Mystic Mountain, Hubble 2010 (HH 901 and HH 902 in the Carina nebula (captured by the Hubble Space Telescope).jpg)
    lagoon.png       the Lagoon Nebula, Hubble 2018 (Lagoon Nebula (Visible-light View) (2018-21-4150).png)
    orion.jpg        the Orion Nebula, Hubble 2006 (Orion Nebula - Hubble 2006 mosaic.jpg)
    tarantula.jpg    the Tarantula Nebula, Webb 2022 (Tarantula Nebula by JWST.jpg)
    carinadark.jpg   the dark clouds of Carina, Hubble 2007 (Dark Clouds of the Carina Nebula.jpg)
    jupiter.jpg      Jupiter from Cassini, 2000 (Portrait of Jupiter from Cassini.jpg)
    neptune.jpg      Neptune from Voyager 2, 1989 (Neptune Full (original).jpg)
    saturn.jpg       Saturn at equinox, Cassini 2008 (Saturn during Equinox.jpg)
    earthsunset.jpg  the Earth's limb at sunset from the ISS, 2010 (Sunset from the ISS.JPG)
    ngc1300.jpg      NGC 1300, Hubble 2005 (Hubble2005-01-barred-spiral-galaxy-NGC1300.jpg)
    sombrero.jpg     the Sombrero galaxy, Hubble 2003 (M104 ngc4594 sombrero galaxy hi-res.jpg)
    jwstar.jpg       Webb's alignment evaluation image, 2022 (JWST Telescope alignment evaluation image labeled.jpg; only
                     the star is used, the caption is far outside the crop)

each at the 1920 px thumbnail width Commons serves (photo_tools/get.py's way: the standard widths are not throttled);
the crops, keys, discs and polygons in photo_tools/space_cut.swift are fractions of those (or pixels of them, said there).

    textures/bc_spaceneb.png  2048 x 2304 (nebula): the Pillars, the Cliffs, Mystic Mountain, the Lagoon in 1024 cells
        (RGB the photograph, brought to about the same brightness; A its dust, keyed inside a polygon traced by hand),
        their far glows (256 cells under them, the photograph blurred wide) and the two star sprites (256, R G B)
    textures/bc_spacehyp.png  2048 x 2048 (hyperspace): Jupiter and Neptune (the disc inscribed in a 1024 cell, A the disc),
        Saturn and the Earth's limb (1024 x 512, A the planet), the Carina gas (1024 x 512; its A holds the Webb and
        Hubble star sprites, 512 each, lifted off their sky along their own spikes), NGC 1300, the Sombrero, Orion and
        the Tarantula (512 x 256, A their light, faded out towards the edge)

The PNGs are written with straight (not premultiplied) alpha, so the colour under a clear alpha is kept: the shaders
read it (the nebula's gas is the photograph where its dust alpha is 0).

Run:  python3 -I make_sheet.py <folder holding the photographs> [preview folder]   (compiles photo_tools/space_cut.swift;
needs Xcode's command-line tools; about a minute)"""
import os
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
TEX = os.path.join(os.path.dirname(SRC), "Bog Couture", "textures")


def png(raw, w, h, out):
    """8-bit RGBA rows (top first, straight alpha) to a PNG, as they are."""
    assert len(raw) == w * h * 4
    rows = b"".join(b"\x00" + raw[y * w * 4:(y + 1) * w * 4] for y in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(out, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) +
                          chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    photos = os.path.abspath(sys.argv[1])
    prev = [os.path.abspath(sys.argv[2])] if len(sys.argv) > 2 else []
    with tempfile.TemporaryDirectory() as tmp:
        cut = os.path.join(tmp, "space_cut")
        subprocess.run(["swiftc", "-O", os.path.join(SRC, "photo_tools", "space_cut.swift"), "-o", cut], check=True)
        for mode, name, w, h in (("neb", "bc_spaceneb.png", 2048, 2304), ("hyp", "bc_spacehyp.png", 2048, 2048)):
            raw = os.path.join(tmp, mode + ".rgba")
            subprocess.run([cut, mode, photos, raw] + prev, check=True)
            png(open(raw, "rb").read(), w, h, os.path.join(TEX, name))
            print(name, w, "x", h)
