"""Vol. 4 'Neo-Rave Bog' textures, inspired by the look of the footage but all original:
woodcut screaming faces (the Mammy, the Farmer, the Druid, the Gurner), Irish-officialdom parody
posters, horror-film pun titles with drips, and rave-pun slogans."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from textures import Canvas, catmull, tracked_text, F, OUT, SS

CREAM = (238, 228, 200)
RED = (214, 30, 36)
INK = (14, 12, 12)


def C():
    return Canvas(512)


# ---------------------------------------------------------------- woodcut faces (cream on black)
def face_mammy(c):
    head = [(0.5, 0.17), (0.68, 0.23), (0.745, 0.42), (0.72, 0.62), (0.64, 0.80), (0.5, 0.88), (0.36, 0.80), (0.28, 0.62), (0.255, 0.42), (0.32, 0.23)]
    for ring, r0 in ((0, 0.33), (1, 0.27)):
        for i in range(15):
            a = math.radians(180 + i * 12.86 + ring * 6)
            x, y = 0.5 + r0 * 1.05 * math.cos(a), 0.44 + r0 * math.sin(a)
            if y < 0.62:
                c.circle((x, y), 0.038, outline=255, w=0.012)
    c.poly(catmull(head, closed=True, n=8), fill=255)
    c.poly([(0.43, 0.84), (0.57, 0.84), (0.60, 1.0), (0.40, 1.0)], fill=255)
    c.line([(0.43, 0.86), (0.47, 0.97)], 0.008, fill=0, caps=False)
    for (x0, s) in ((0.42, -1), (0.58, 1)):
        c.stroke(catmull([(x0 - 0.07 * s * -1 - 0.0, 0.335), (x0, 0.30), (x0 + 0.07 * s, 0.33)], closed=False, n=8), 0.022, fill=0)
        c.poly(catmull([(x0 - 0.065, 0.42), (x0, 0.385), (x0 + 0.065, 0.42), (x0, 0.45)], closed=True, n=8), fill=0)
        c.poly(catmull([(x0 - 0.05, 0.42), (x0, 0.398), (x0 + 0.05, 0.42), (x0, 0.437)], closed=True, n=8), fill=255)
        c.circle((x0, 0.418), 0.017, fill=0)
        for k in range(5):
            a = math.radians(200 + k * 35)
            c.line([(x0 + 0.06 * math.cos(a), 0.415 + 0.035 * math.sin(a)), (x0 + 0.085 * math.cos(a), 0.41 + 0.05 * math.sin(a))], 0.006, fill=0, caps=False)
    for y in (0.24, 0.27):
        c.stroke(catmull([(0.40, y + 0.01), (0.5, y), (0.60, y + 0.01)], closed=False, n=8), 0.008, fill=0)
    c.stroke(catmull([(0.5, 0.45), (0.485, 0.52), (0.47, 0.555)], closed=False, n=6), 0.01, fill=0)
    c.ellipse((0.47, 0.565), 0.022, 0.013, fill=0)
    c.ellipse((0.53, 0.565), 0.022, 0.013, fill=0)
    c.stroke(catmull([(0.43, 0.55), (0.38, 0.62), (0.385, 0.70)], closed=False, n=8), 0.012, fill=0)
    c.stroke(catmull([(0.57, 0.55), (0.62, 0.62), (0.615, 0.70)], closed=False, n=8), 0.012, fill=0)
    c.ellipse((0.5, 0.705), 0.105, 0.095, fill=0)
    c.rect(0.425, 0.617, 0.575, 0.645, fill=255, r=0.006)
    for x in np.linspace(0.445, 0.555, 6):
        c.line([(x, 0.617), (x, 0.645)], 0.005, fill=0, caps=False)
    c.ellipse((0.5, 0.765), 0.05, 0.022, fill=200)
    for x in (0.255, 0.745):
        c.circle((x, 0.62), 0.04, outline=255, w=0.012)


def face_farmer(c):
    head = [(0.5, 0.26), (0.68, 0.30), (0.745, 0.46), (0.72, 0.66), (0.62, 0.84), (0.5, 0.89), (0.38, 0.84), (0.28, 0.66), (0.255, 0.46), (0.32, 0.30)]
    for s in (-1, 1):
        c.ellipse((0.5 + s * 0.25, 0.53), 0.045, 0.07)
    c.poly(catmull(head, closed=True, n=8), fill=255)
    for s in (-1, 1):
        c.stroke(catmull([(0.5 + s * 0.235, 0.50), (0.5 + s * 0.255, 0.54), (0.5 + s * 0.24, 0.58)], closed=False, n=6), 0.008, fill=0)
    cap = [(0.20, 0.36), (0.28, 0.18), (0.50, 0.11), (0.72, 0.15), (0.80, 0.25), (0.88, 0.35), (0.70, 0.335), (0.50, 0.32), (0.30, 0.34)]
    c.poly(catmull(cap, closed=True, n=8), fill=255)
    c.stroke(catmull([(0.20, 0.36), (0.50, 0.325), (0.88, 0.35)], closed=False, n=10), 0.014, fill=0)
    for i in range(9):
        x = 0.30 + i * 0.05
        c.line([(x, 0.15 + abs(x - 0.5) * 0.15), (x + 0.04, 0.30)], 0.005, fill=0, caps=False)
    for (x0, s) in ((0.41, -1), (0.59, 1)):
        pts = [(x0 - 0.075 * s, 0.395), (x0 - 0.03 * s, 0.375), (x0 + 0.0, 0.39), (x0 + 0.03 * s, 0.37), (x0 + 0.06 * s, 0.40)]
        c.stroke(pts, 0.026, fill=0)
        c.stroke([(x0 - 0.05, 0.44), (x0 + 0.05, 0.445)], 0.02, fill=0)
        c.circle((x0 + 0.01 * s, 0.452), 0.012, fill=0)
    c.circle((0.5, 0.575), 0.06, fill=0)
    c.circle((0.5, 0.57), 0.048, fill=255)
    c.ellipse((0.475, 0.605), 0.014, 0.009, fill=0)
    c.ellipse((0.525, 0.605), 0.014, 0.009, fill=0)
    c.poly(catmull([(0.39, 0.665), (0.61, 0.665), (0.58, 0.80), (0.42, 0.80)], closed=True, n=6), fill=0)
    c.rect(0.43, 0.765, 0.57, 0.79, fill=255)
    for x in np.linspace(0.45, 0.55, 5):
        c.line([(x, 0.765), (x, 0.79)], 0.005, fill=0, caps=False)
    rng = np.random.default_rng(4)
    for _ in range(70):
        x, y = rng.uniform(0.32, 0.68), rng.uniform(0.66, 0.86)
        if abs(x - 0.5) > 0.12 or y > 0.81:
            c.circle((x, y), 0.004, fill=0)
    c.poly([(0.42, 0.86), (0.58, 0.86), (0.62, 1.0), (0.38, 1.0)], fill=255)


def face_druid(c):
    hood = [(0.5, 0.04), (0.66, 0.20), (0.80, 0.42), (0.84, 0.70), (0.78, 1.0), (0.22, 1.0), (0.16, 0.70), (0.20, 0.42), (0.34, 0.20)]
    c.poly(catmull(hood, closed=True, n=8), fill=255)
    for s in (-1, 1):
        c.stroke(catmull([(0.5 + s * 0.05, 0.10), (0.5 + s * 0.20, 0.35), (0.5 + s * 0.27, 0.70), (0.5 + s * 0.24, 0.98)], closed=False, n=10), 0.01, fill=0)
    c.poly(catmull([(0.5, 0.25), (0.64, 0.32), (0.68, 0.48), (0.64, 0.62), (0.5, 0.68), (0.36, 0.62), (0.32, 0.48), (0.36, 0.32)], closed=True, n=8), fill=0)
    face = [(0.5, 0.28), (0.62, 0.34), (0.65, 0.48), (0.61, 0.60), (0.5, 0.65), (0.39, 0.60), (0.35, 0.48), (0.38, 0.34)]
    c.poly(catmull(face, closed=True, n=8), fill=255)
    for x0 in (0.44, 0.56):
        c.stroke(catmull([(x0 - 0.04, 0.43), (x0, 0.455), (x0 + 0.04, 0.43)], closed=False, n=8), 0.012, fill=0)
        for k in range(4):
            xx = x0 - 0.03 + k * 0.02
            c.line([(xx, 0.45), (xx - 0.005, 0.47)], 0.005, fill=0, caps=False)
        c.stroke([(x0 - 0.05, 0.38), (x0 + 0.04, 0.395)], 0.014, fill=0)
    c.stroke([(0.5, 0.45), (0.49, 0.52)], 0.01, fill=0)
    beard = [(0.36, 0.56), (0.44, 0.60), (0.56, 0.60), (0.64, 0.56), (0.66, 0.72), (0.58, 0.88), (0.5, 0.98), (0.42, 0.88), (0.34, 0.72)]
    c.poly(catmull(beard, closed=True, n=8), fill=255)
    for i in range(7):
        x = 0.38 + i * 0.04
        c.stroke(catmull([(x, 0.63), (x + 0.015, 0.72), (x - 0.01, 0.80), (0.5 + (x - 0.5) * 0.4, 0.92)], closed=False, n=8), 0.006, fill=0)
    c.ellipse((0.5, 0.585), 0.035, 0.05, fill=0)
    c.stroke(catmull([(0.40, 0.56), (0.46, 0.545), (0.5, 0.535)], closed=False, n=6), 0.012, fill=0)
    c.stroke(catmull([(0.60, 0.56), (0.54, 0.545), (0.5, 0.535)], closed=False, n=6), 0.012, fill=0)
    for (x, y) in [(0.36, 0.18), (0.30, 0.28), (0.64, 0.18), (0.70, 0.28)]:
        c.poly(catmull([(x, y - 0.03), (x + 0.02, y), (x, y + 0.03), (x - 0.02, y)], closed=True, n=6), fill=0)


def face_gurner(c):
    head = [(0.5, 0.24), (0.68, 0.28), (0.745, 0.45), (0.72, 0.64), (0.64, 0.82), (0.5, 0.88), (0.36, 0.82), (0.28, 0.64), (0.255, 0.45), (0.32, 0.28)]
    c.poly(catmull(head, closed=True, n=8), fill=255)
    hat = [(0.30, 0.30), (0.34, 0.12), (0.50, 0.09), (0.66, 0.12), (0.70, 0.30)]
    c.poly(catmull(hat, closed=True, n=8), fill=255)
    c.poly(catmull([(0.14, 0.36), (0.30, 0.27), (0.50, 0.25), (0.70, 0.27), (0.86, 0.36), (0.70, 0.33), (0.50, 0.32), (0.30, 0.33)], closed=True, n=8), fill=255)
    for k in range(3):
        y = 0.15 + k * 0.045
        c.stroke(catmull([(0.33, y + 0.02), (0.5, y), (0.67, y + 0.02)], closed=False, n=8), 0.005, fill=0)
    c.stroke(catmull([(0.16, 0.355), (0.50, 0.30), (0.84, 0.355)], closed=False, n=10), 0.01, fill=0)
    for x0 in (0.41, 0.59):
        c.circle((x0, 0.45), 0.065, fill=0)
        pts = []
        for t in np.linspace(0, 1, 60):
            a = t * 3.2 * 2 * math.pi
            r = 0.055 * (1 - t)
            pts.append((x0 + r * math.cos(a), 0.45 + r * math.sin(a)))
        c.stroke(pts, 0.009, fill=255)
        c.stroke(catmull([(x0 - 0.06, 0.36), (x0, 0.34), (x0 + 0.06, 0.36)], closed=False, n=8), 0.018, fill=0)
    c.ellipse((0.47, 0.585), 0.02, 0.012, fill=0)
    c.ellipse((0.53, 0.585), 0.02, 0.012, fill=0)
    c.rect(0.31, 0.64, 0.69, 0.77, fill=0, r=0.05)
    c.rect(0.33, 0.655, 0.67, 0.755, fill=255, r=0.035)
    c.line([(0.33, 0.705), (0.67, 0.705)], 0.008, fill=0, caps=False)
    for x in np.linspace(0.37, 0.63, 8):
        c.line([(x, 0.655), (x, 0.755)], 0.005, fill=0, caps=False)
    for s in (-1, 1):
        c.stroke(catmull([(0.5 + s * 0.20, 0.60), (0.5 + s * 0.215, 0.70), (0.5 + s * 0.19, 0.78)], closed=False, n=6), 0.01, fill=0)
    for (x, y) in [(0.27, 0.42), (0.74, 0.50)]:
        c.poly(catmull([(x, y - 0.035), (x + 0.018, y + 0.01), (x, y + 0.025), (x - 0.018, y + 0.01)], closed=True, n=6), fill=255)
        c.d.line(c.P(catmull([(x, y - 0.035), (x + 0.018, y + 0.01), (x, y + 0.025), (x - 0.018, y + 0.01), (x, y - 0.035)], closed=False, n=6)), fill=0, width=int(0.006 * c.N))
    c.poly([(0.42, 0.86), (0.58, 0.86), (0.62, 1.0), (0.38, 1.0)], fill=255)


FACES = [face_mammy, face_farmer, face_druid, face_gurner]


def face_image(fn, size=512):
    c = Canvas(size)
    fn(c)
    return c.final()


# ---------------------------------------------------------------- text helpers (RGB posters)
def font(name, px):
    return ImageFont.truetype(F[name], int(px))


def centered(d, cx, y, txt, f, fill):
    w = d.textlength(txt, font=f)
    d.text((cx - w / 2, y), txt, font=f, fill=fill)


def fit_font(d, txt, name, max_w, max_px):
    px = max_px
    while px > 8:
        f = font(name, px)
        if d.textlength(txt, font=f) <= max_w:
            return f
        px *= 0.94
    return font(name, 8)


def brackets(d, x0, y0, x1, y1, L, w, fill):
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(x, y), (x + sx * L, y)], fill=fill, width=w)
        d.line([(x, y), (x, y + sy * L)], fill=fill, width=w)


def poster(kind):
    W, H = 512 * SS, 768 * SS
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    m = 22 * SS
    d.rectangle([m, m, W - m, H - m], outline=CREAM, width=3 * SS)
    d.rectangle([m + 8 * SS, m + 8 * SS, W - m - 8 * SS, H - m - 8 * SS], outline=CREAM, width=1 * SS)
    cx = W / 2
    f1 = fit_font(d, "AN ROINN RAVEÁLA", "cardo", W * 0.7, 40 * SS)
    centered(d, cx, 46 * SS, "AN ROINN RAVEÁLA", f1, CREAM)
    f2 = fit_font(d, "DEPARTMENT OF RAVING, HERITAGE & THE GAELTACHT", "cardo", W * 0.8, 20 * SS)
    centered(d, cx, 96 * SS, "DEPARTMENT OF RAVING, HERITAGE & THE GAELTACHT", f2, CREAM)
    d.line([(70 * SS, 128 * SS), (W - 70 * SS, 128 * SS)], fill=CREAM, width=1 * SS)
    if kind in (0, 3):
        fc = face_image(FACES[0 if kind == 0 else 1], 300 * SS).convert("L")
        tint = Image.new("RGB", fc.size, CREAM)
        im.paste(tint, (int(cx - 150 * SS), 150 * SS), fc)
        brackets(d, cx - 170 * SS, 150 * SS, cx + 170 * SS, 455 * SS, 34 * SS, 4 * SS, RED)
        if kind == 0:
            fa = fit_font(d, "THE MAMMY IS", "anton", W * 0.82, 70 * SS)
            centered(d, cx, 470 * SS, "THE MAMMY IS", fa, CREAM)
            fb = fit_font(d, "WATCHING YOU", "anton", W * 0.82, 90 * SS)
            centered(d, cx, 555 * SS, "WATCHING YOU", fb, RED)
        else:
            fa = fit_font(d, "REPORT ALL", "anton", W * 0.82, 62 * SS)
            centered(d, cx, 470 * SS, "REPORT ALL", fa, CREAM)
            fb = fit_font(d, "UNATTENDED SPUDS", "anton", W * 0.84, 80 * SS)
            centered(d, cx, 550 * SS, "UNATTENDED SPUDS", fb, RED)
    elif kind == 1:
        fs = fit_font(d, "REMINDING YOU THAT RAVING IS BETTER WITH:", "cardo", W * 0.78, 22 * SS)
        centered(d, cx, 150 * SS, "REMINDING YOU THAT RAVING IS BETTER WITH:", fs, CREAM)
        y = 200 * SS
        for line in ("TEA, TOAST", "& TOTAL", "SURVEILLANCE"):
            fl = fit_font(d, line, "anton", W * 0.80, 110 * SS)
            centered(d, cx, y, line, fl, CREAM)
            y += 112 * SS
        bx, by = cx - 70 * SS, 545 * SS
        d.rectangle([bx, by, bx + 120 * SS, by + 44 * SS], fill=CREAM)
        d.ellipse([bx + 105 * SS, by + 4 * SS, bx + 145 * SS, by + 40 * SS], fill=CREAM, outline=INK, width=4 * SS)
        d.ellipse([bx + 116 * SS, by + 14 * SS, bx + 134 * SS, by + 30 * SS], fill=INK)
        d.rectangle([bx + 40 * SS, by + 44 * SS, bx + 56 * SS, by + 80 * SS], fill=CREAM)
        d.rectangle([bx + 20 * SS, by + 78 * SS, bx + 76 * SS, by + 88 * SS], fill=CREAM)
    else:
        tri = [(cx, 150 * SS), (cx + 120 * SS, 360 * SS), (cx - 120 * SS, 360 * SS)]
        d.polygon(tri, fill=RED)
        d.polygon([(cx, 185 * SS), (cx + 92 * SS, 343 * SS), (cx - 92 * SS, 343 * SS)], fill=INK)
        d.rectangle([cx - 9 * SS, 225 * SS, cx + 9 * SS, 300 * SS], fill=CREAM)
        d.ellipse([cx - 11 * SS, 312 * SS, cx + 11 * SS, 334 * SS], fill=CREAM)
        fa = fit_font(d, "STATUS RED:", "anton", W * 0.8, 80 * SS)
        centered(d, cx, 380 * SS, "STATUS RED:", fa, RED)
        fb = fit_font(d, "RAVE WARNING", "anton", W * 0.82, 90 * SS)
        centered(d, cx, 470 * SS, "RAVE WARNING", fb, CREAM)
        fs = fit_font(d, "Gusts of 200 BPM. Do not travel unless absolutely raving.", "cardo_i", W * 0.8, 24 * SS)
        centered(d, cx, 580 * SS, "Gusts of 200 BPM. Do not travel unless absolutely raving.", fs, CREAM)
    d.rectangle([60 * SS, 650 * SS, W - 60 * SS, 692 * SS], fill=RED)
    fbar = fit_font(d, "GURNING IS NOT OPTIONAL", "black", W * 0.7, 28 * SS)
    centered(d, cx, 657 * SS, "GURNING IS NOT OPTIONAL", fbar, CREAM)
    fr = fit_font(d, "Regulated by the Céilí Quality Board", "cardo_i", W * 0.6, 18 * SS)
    centered(d, cx, 705 * SS, "Regulated by the Céilí Quality Board", fr, CREAM)
    return im.resize((512, 768), Image.LANCZOS)


# ---------------------------------------------------------------- horror pun titles with drips
HORROR = ["SILAGE OF THE LAMBS", "THE WICKER BALE", "NIGHT OF THE LIVING DEBS", "THE SHAMROCKING",
          "PEAT SEMATARY", "28 BALES LATER", "CHILDREN OF THE CORNCRAKE", "DAWN OF THE DOLMEN",
          "THE BOG THAT DRIPPED", "FLEADH THE 13TH", "A NIGHTMARE ON THE N11", "THE EXORCIST'S MAMMY",
          "I KNOW WHAT YOU DID LAST SAMHAIN", "INVASION OF THE TURF SNATCHERS", "THE LAST HOUSE ON THE BOG ROAD",
          "GET OUT (OF THE GOOD ROOM)"]


def drippy(txt, w, h, seed):
    im = tracked_text(int(w * SS), int(h * 0.62 * SS), txt, F["anton"], tracking=0.03)
    a = np.asarray(im, dtype=np.float32) / 255.0
    H2 = int(h * SS)
    out = np.zeros((H2, a.shape[1]), np.float32)
    top = int(h * 0.10 * SS)
    out[top:top + a.shape[0]] = a
    rng = np.random.default_rng(seed)
    mask = out > 0.5
    bottoms = []
    for x in range(0, mask.shape[1], 3):
        ys = np.nonzero(mask[:, x])[0]
        if len(ys):
            bottoms.append((x, ys.max()))
    img = Image.fromarray((out * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for (x, y) in bottoms:
        if rng.random() < 0.022:
            L = rng.uniform(0.06, 0.32) * H2
            wdt = rng.uniform(9, 16) * SS
            d.polygon([(x - wdt * 0.75, y - 4), (x + wdt * 0.75, y - 4), (x + wdt / 2, y + L * 0.5), (x + wdt / 2, y + L), (x - wdt / 2, y + L), (x - wdt / 2, y + L * 0.5)], fill=255)
            d.ellipse([x - wdt * 0.85, y + L - wdt * 0.85, x + wdt * 0.85, y + L + wdt * 0.85], fill=255)
    return img.resize((w, h), Image.LANCZOS)


WORDS4 = [("GURN FOR IRELAND", "archivo"), ("SAINT OF THE BOG", "cardo"), ("RAVE ON, MAMMY", "anton"),
          ("TEA & TEKNO", "black"), ("SMILE, YOU'RE IN THE BOG", "archivo"), ("NEO-RAVE NEWGRANGE", "anton"),
          ("BRING YOUR NAN", "black"), ("WHISTLE IF YOU'RE A CULCHIE", "archivo"), ("200 BPM OR BUST", "anton"),
          ("WELLIES ON THE DANCEFLOOR", "black"), ("FANCY DRESS: DRUID", "cardo"), ("LASERS & SPUDS", "anton"),
          ("HARDCORE HURLING", "archivo"), ("AIR HORN OPERATOR", "black"), ("INFLATABLE SEASON", "anton"),
          ("KEEP 'ER LIT", "archivo")]


def grid_atlas(images, cw, ch, cols, rows, mode="L"):
    A = Image.new(mode, (cw * cols, ch * rows), 0)
    for i, im in enumerate(images):
        A.paste(im, ((i % cols) * cw, (i // cols) * ch))
    return A


def save_both(im, name):
    im.save(os.path.join(OUT, name + ".png"), optimize=True)
    im.transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(OUT, "..", "textures_flipped", name + ".png"), optimize=True)


def line_faces(faces_im):
    """White contour drawing of every edge in the face art (the glowing line-portrait look)."""
    from scipy import ndimage
    a = np.asarray(faces_im, dtype=np.float32) / 255.0 > 0.5
    k = np.ones((5, 5), bool)
    edge = ndimage.binary_dilation(a, k) & ~ndimage.binary_erosion(a, k)
    e = ndimage.gaussian_filter(edge.astype(np.float32), 0.8)
    return Image.fromarray((np.clip(e * 1.6, 0, 1) * 255).astype(np.uint8))


def main():
    faces = grid_atlas([face_image(f) for f in FACES], 512, 512, 2, 2)
    save_both(faces, "bc_faces")
    save_both(line_faces(faces), "bc_faces_line")
    w4 = []
    for (t, fnt) in WORDS4:
        im = tracked_text(int(1024 * 0.9 * SS), int(256 * 0.62 * SS), t, F[fnt], tracking=0.03).resize((int(1024 * 0.9), int(256 * 0.62)), Image.LANCZOS)
        cell = Image.new("L", (1024, 256), 0)
        cell.paste(im, (int(1024 * 0.05), int(256 * 0.19)))
        w4.append(cell)
    save_both(grid_atlas(w4, 1024, 256, 2, 8), "bc_words4")
    print("ok")


if __name__ == "__main__":
    main()
