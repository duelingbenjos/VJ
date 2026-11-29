"""Vol. 3: raid-category silhouettes + signed-distance-field (SDF) atlases for morphing.

Every shape in the pack becomes an SDF cell (256px, 4x4 per atlas): value 0.5 on the edge, >0.5 inside,
<0.5 outside, spread ~24px.  Shaders lerp two SDFs and threshold at 0.5 -> smooth shape-to-shape morphs,
crisp edges at any size, and free neon outlines/glows, for two texture reads per pixel."""
import math
import os

import numpy as np
from PIL import Image, ImageFont
from scipy import ndimage

from textures import Canvas, catmull, taper, tracked_text, F, OUT, SS
from textures2 import ellipse_poly, xf

CELL = 512           # drawing size
SDF_CELL = 256       # stored size
SPREAD = 48          # px at CELL resolution (= 24px stored)


def C():
    return Canvas(CELL)


def text_center(c, txt, font, size, y, fill=0, x=0.5):
    f = ImageFont.truetype(F[font], int(size * c.N))
    tw = c.d.textlength(txt, font=f)
    bb = f.getbbox(txt)
    c.d.text((x * c.N - tw / 2, y * c.N - (bb[1] + bb[3]) / 2), txt, font=f, fill=fill)


# ---------------------------------------------------------------- the Good Room (90s pantry)
def g_teapot(c):
    c.ellipse((0.48, 0.60), 0.26, 0.20)
    c.poly(catmull([(0.70, 0.62), (0.82, 0.52), (0.90, 0.40), (0.94, 0.41), (0.86, 0.55), (0.74, 0.70)], closed=True, n=6))
    c.circle((0.22, 0.58), 0.10, fill=255)
    c.circle((0.22, 0.58), 0.06, fill=0)
    c.ellipse((0.48, 0.40), 0.15, 0.04)
    c.circle((0.48, 0.34), 0.045, fill=255)
    for y in (0.50, 0.58, 0.66, 0.74):
        c.line([(0.25, y), (0.71, y)], 0.012, fill=0, caps=False)


def g_mug(c):
    c.rect(0.28, 0.40, 0.66, 0.84, r=0.05)
    c.circle((0.70, 0.60), 0.11, fill=255)
    c.circle((0.70, 0.60), 0.065, fill=0)
    c.rect(0.28, 0.40, 0.66, 0.84, r=0.05)
    c.ellipse((0.47, 0.42), 0.17, 0.03, fill=0)
    for x in (0.38, 0.47, 0.56):
        c.stroke(catmull([(x, 0.34), (x - 0.03, 0.27), (x + 0.02, 0.20), (x - 0.01, 0.12)], closed=False, n=8), 0.022)


def g_sliced_pan(c):
    c.poly(catmull([(0.12, 0.80), (0.12, 0.46), (0.20, 0.34), (0.40, 0.30), (0.62, 0.30), (0.80, 0.34), (0.88, 0.46), (0.88, 0.80)], closed=True, n=6))
    for x in (0.30, 0.42, 0.54, 0.66):
        c.line([(x, 0.36), (x, 0.80)], 0.01, fill=0, caps=False)
    c.poly([(0.88, 0.50), (0.97, 0.42), (0.97, 0.70), (0.88, 0.62)])


def g_spud(c):
    pts = []
    rng = np.random.default_rng(5)
    for i in range(14):
        a = 2 * math.pi * i / 14
        r = 1.0 + rng.uniform(-0.08, 0.08)
        pts.append((0.5 + 0.36 * r * math.cos(a), 0.55 + 0.24 * r * math.sin(a)))
    c.poly(catmull(pts, closed=True, n=8))
    for (x, y) in [(0.34, 0.50), (0.55, 0.45), (0.66, 0.60), (0.45, 0.65), (0.75, 0.50)]:
        c.circle((x, y), 0.016, fill=0)


def g_biscuit_tin(c):
    c.rect(0.16, 0.42, 0.84, 0.80)
    c.ellipse((0.50, 0.80), 0.34, 0.07)
    c.ellipse((0.50, 0.42), 0.34, 0.07)
    c.ellipse((0.50, 0.38), 0.36, 0.08)
    c.line(catmull([(0.16, 0.48), (0.50, 0.55), (0.84, 0.48)], closed=False, n=10), 0.012, fill=0, caps=False)
    for i in range(6):
        c.circle((0.24 + i * 0.105, 0.66), 0.03, fill=0)


def g_milk_bottle(c):
    c.poly(catmull([(0.40, 0.14), (0.60, 0.14), (0.60, 0.28), (0.70, 0.46), (0.70, 0.86), (0.30, 0.86), (0.30, 0.46), (0.40, 0.28)], closed=True, n=5))
    c.line([(0.40, 0.20), (0.60, 0.20)], 0.012, fill=0, caps=False)
    c.line([(0.32, 0.56), (0.68, 0.56)], 0.01, fill=0, caps=False)


def g_immersion(c):
    c.rect(0.20, 0.18, 0.80, 0.82, r=0.04)
    c.rect(0.33, 0.30, 0.67, 0.62, fill=0, r=0.02)
    c.rect(0.36, 0.33, 0.64, 0.47, r=0.01)
    c.circle((0.50, 0.72), 0.04, fill=0)
    text_center(c, "ON", "black", 0.07, 0.545, fill=255)


def g_hot_water_bottle(c):
    c.rect(0.26, 0.34, 0.74, 0.88, r=0.10)
    c.rect(0.42, 0.20, 0.58, 0.36)
    c.rect(0.39, 0.13, 0.61, 0.21, r=0.02)
    for i in range(7):
        y = 0.44 + i * 0.06
        c.line([(0.32, y), (0.68, y)], 0.01, fill=0, caps=False)


# ---------------------------------------------------------------- bog bodies & archaeology
def b_torc(c):
    pts = []
    for i in range(61):
        a = math.radians(115 + 310 * i / 60)
        pts.append((0.5 + 0.30 * math.cos(a), 0.5 + 0.28 * math.sin(a)))
    c.stroke(pts, 0.065)
    for a in (115, 425):
        r = math.radians(a)
        c.circle((0.5 + 0.30 * math.cos(r), 0.5 + 0.28 * math.sin(r)), 0.06, fill=255)
    for i in range(14):
        a = math.radians(130 + 280 * i / 13)
        x, y = 0.5 + 0.30 * math.cos(a), 0.5 + 0.28 * math.sin(a)
        c.line([(x - 0.02 * math.sin(a), y + 0.02 * math.cos(a)), (x + 0.02 * math.sin(a), y - 0.02 * math.cos(a))], 0.008, fill=0, caps=False)


def b_lunula(c):
    c.circle((0.5, 0.5), 0.38, fill=255)
    c.circle((0.5, 0.36), 0.32, fill=0)
    c.rect(0.0, 0.0, 1.0, 0.30, fill=0)
    for i in range(5):
        c.d.arc([(0.5 - 0.34 + i * 0.012) * c.N, (0.5 - 0.34 + i * 0.012) * c.N, (0.5 + 0.34 - i * 0.012) * c.N, (0.5 + 0.34 - i * 0.012) * c.N],
                start=40, end=140, fill=0, width=int(0.006 * c.N)) if i % 2 == 0 else None


def b_arrowhead(c):
    c.poly(catmull([(0.50, 0.08), (0.62, 0.40), (0.68, 0.70), (0.60, 0.74), (0.55, 0.66), (0.55, 0.90), (0.45, 0.90), (0.45, 0.66), (0.40, 0.74), (0.32, 0.70), (0.38, 0.40)], closed=True, n=4))
    for (a, b) in [((0.50, 0.15), (0.44, 0.40)), ((0.50, 0.15), (0.56, 0.40)), ((0.44, 0.40), (0.50, 0.62)), ((0.56, 0.40), (0.50, 0.62))]:
        c.line([a, b], 0.007, fill=0, caps=False)


def b_butter_keg(c):
    c.poly(catmull([(0.28, 0.36), (0.72, 0.36), (0.78, 0.60), (0.72, 0.86), (0.28, 0.86), (0.22, 0.60)], closed=True, n=6))
    for y in (0.44, 0.60, 0.78):
        c.line([(0.24, y), (0.76, y)], 0.014, fill=0, caps=False)
    c.poly(catmull([(0.30, 0.37), (0.34, 0.24), (0.46, 0.17), (0.60, 0.19), (0.70, 0.28), (0.70, 0.37)], closed=True, n=8))


def b_canoe(c):
    c.poly(catmull([(0.04, 0.50), (0.20, 0.60), (0.50, 0.64), (0.80, 0.60), (0.96, 0.50), (0.90, 0.68), (0.70, 0.74), (0.30, 0.74), (0.10, 0.68)], closed=True, n=8))
    c.ellipse((0.50, 0.56), 0.36, 0.03, fill=0)
    c.stroke([(0.62, 0.22), (0.40, 0.86)], 0.022)
    c.ellipse((0.38, 0.88), 0.03, 0.06)
    c.stroke(catmull([(0.0, 0.84), (0.25, 0.81), (0.5, 0.84), (0.75, 0.81), (1.0, 0.84)], closed=False, n=8), 0.012)


def b_crannog(c):
    c.poly([(0.20, 0.42), (0.50, 0.14), (0.80, 0.42)])
    c.rect(0.26, 0.42, 0.74, 0.62)
    c.rect(0.44, 0.50, 0.56, 0.62, fill=0)
    c.rect(0.14, 0.62, 0.86, 0.66)
    for x in (0.18, 0.32, 0.46, 0.60, 0.74, 0.84):
        c.rect(x - 0.012, 0.66, x + 0.012, 0.88)
    c.stroke(catmull([(0.0, 0.80), (0.25, 0.77), (0.5, 0.80), (0.75, 0.77), (1.0, 0.80)], closed=False, n=8), 0.014)
    for i in range(6):
        c.line([(0.28 + i * 0.09, 0.20 + abs(i - 2.5) * 0.06 + 0.06), (0.24 + i * 0.1, 0.42)], 0.006, fill=0, caps=False)


def b_ogham(c):
    c.poly(catmull([(0.36, 0.92), (0.34, 0.30), (0.40, 0.10), (0.52, 0.06), (0.62, 0.14), (0.66, 0.40), (0.64, 0.92)], closed=True, n=6))
    rng = np.random.default_rng(2)
    y = 0.22
    for i in range(16):
        n = rng.integers(1, 4)
        side = rng.integers(0, 2)
        for k in range(n):
            yy = y + k * 0.018
            if side:
                c.line([(0.40, yy), (0.50, yy)], 0.009, fill=0, caps=False)
            else:
                c.line([(0.50, yy), (0.60, yy)], 0.009, fill=0, caps=False)
        y += 0.018 * n + 0.02
        if y > 0.86:
            break
    c.line([(0.50, 0.18), (0.50, 0.88)], 0.008, fill=0, caps=False)


def b_gold_boat(c):
    c.poly(catmull([(0.08, 0.52), (0.30, 0.62), (0.70, 0.62), (0.92, 0.52), (0.84, 0.70), (0.60, 0.76), (0.40, 0.76), (0.16, 0.70)], closed=True, n=8))
    c.rect(0.49, 0.18, 0.51, 0.62)
    c.rect(0.36, 0.30, 0.64, 0.32)
    for i in range(7):
        x = 0.22 + i * 0.09
        c.stroke([(x, 0.64), (x - 0.06, 0.86)], 0.012)
    c.circle((0.5, 0.17), 0.02, fill=255)


# ---------------------------------------------------------------- Irish landmarks
def l_poolbeg(c):
    for x in (0.38, 0.62):
        c.poly([(x - 0.06, 0.88), (x + 0.06, 0.88), (x + 0.035, 0.08), (x - 0.035, 0.08)])
        for y in (0.14, 0.28, 0.42, 0.56, 0.70):
            c.poly([(x - 0.07, y), (x + 0.07, y), (x + 0.07, y + 0.05), (x - 0.07, y + 0.05)], fill=0)
            c.poly([(x - 0.045 - (0.88 - y) * 0.03, y + 0.004), (x + 0.045 + (0.88 - y) * 0.03, y + 0.004),
                    (x + 0.045 + (0.88 - y) * 0.03, y + 0.046), (x - 0.045 - (0.88 - y) * 0.03, y + 0.046)], fill=0)
    c.rect(0.15, 0.86, 0.85, 0.92)


def l_round_tower(c):
    c.poly([(0.42, 0.92), (0.58, 0.92), (0.56, 0.24), (0.44, 0.24)])
    c.poly([(0.43, 0.25), (0.50, 0.06), (0.57, 0.25)])
    c.rect(0.475, 0.50, 0.525, 0.58, fill=0)
    for y in (0.32, 0.72):
        c.rect(0.49, y, 0.51, y + 0.04, fill=0)
    c.rect(0.30, 0.90, 0.70, 0.94)


def l_castle_rock(c):
    c.poly(catmull([(0.04, 0.92), (0.10, 0.70), (0.30, 0.60), (0.70, 0.58), (0.90, 0.68), (0.96, 0.92)], closed=True, n=6))
    c.rect(0.22, 0.38, 0.62, 0.62)
    c.poly([(0.30, 0.38), (0.42, 0.24), (0.54, 0.38)])
    c.rect(0.62, 0.22, 0.74, 0.62)
    for i in range(4):
        c.rect(0.62 + i * 0.03, 0.19, 0.62 + i * 0.03 + 0.015, 0.23)
    c.rect(0.10, 0.30, 0.18, 0.62)
    c.poly([(0.10, 0.30), (0.14, 0.16), (0.18, 0.30)])
    for x in (0.30, 0.40, 0.50):
        c.rect(x, 0.44, x + 0.03, 0.54, fill=0)


def l_lighthouse(c):
    c.poly([(0.40, 0.86), (0.60, 0.86), (0.56, 0.30), (0.44, 0.30)])
    for y in (0.40, 0.58, 0.76):
        c.poly([(0.43 - (y - 0.3) * 0.07, y), (0.57 + (y - 0.3) * 0.07, y), (0.57 + (y + 0.06 - 0.3) * 0.07, y + 0.06), (0.43 - (y + 0.06 - 0.3) * 0.07, y + 0.06)], fill=0)
    c.rect(0.42, 0.22, 0.58, 0.30)
    c.rect(0.445, 0.24, 0.555, 0.29, fill=0)
    c.poly([(0.42, 0.22), (0.50, 0.13), (0.58, 0.22)])
    c.poly([(0.585, 0.25), (0.95, 0.15), (0.95, 0.33)])
    c.poly([(0.415, 0.25), (0.05, 0.15), (0.05, 0.33)])
    c.poly(catmull([(0.20, 0.94), (0.30, 0.84), (0.70, 0.84), (0.82, 0.94)], closed=True, n=4))


def l_bridge(c):
    pts_top = [(0.05, 0.55), (0.30, 0.42), (0.50, 0.38), (0.70, 0.42), (0.95, 0.55)]
    top = catmull(pts_top, closed=False, n=10)
    c.stroke(top, 0.03)
    bot = catmull([(0.05, 0.62), (0.30, 0.50), (0.50, 0.46), (0.70, 0.50), (0.95, 0.62)], closed=False, n=10)
    c.stroke(bot, 0.022)
    for i in range(1, 12):
        p = top[i * len(top) // 12]
        q = bot[i * len(bot) // 12]
        c.line([p, q], 0.008, caps=False)
    for (x, y) in [(0.24, 0.45), (0.50, 0.38), (0.76, 0.45)]:
        c.stroke([(x, y), (x, y - 0.14)], 0.012)
        c.circle((x, y - 0.16), 0.025, fill=255)
    c.stroke(catmull([(0.0, 0.80), (0.25, 0.77), (0.5, 0.80), (0.75, 0.77), (1.0, 0.80)], closed=False, n=8), 0.014)


def l_spire(c):
    c.poly([(0.485, 0.90), (0.515, 0.90), (0.501, 0.03), (0.499, 0.03)])
    for (x0, x1, h) in [(0.05, 0.18, 0.70), (0.18, 0.30, 0.62), (0.30, 0.44, 0.74), (0.56, 0.70, 0.66), (0.70, 0.82, 0.72), (0.82, 0.95, 0.64)]:
        c.rect(x0, h, x1, 0.92)
        for wy in np.arange(h + 0.04, 0.88, 0.06):
            c.rect(x0 + 0.02, wy, x1 - 0.02, wy + 0.02, fill=0)


def l_cliffs(c):
    c.poly(catmull([(0.30, 0.94), (0.34, 0.60), (0.38, 0.40), (0.46, 0.28), (0.62, 0.24), (1.0, 0.22), (1.0, 0.94)], closed=True, n=4))
    for y in (0.40, 0.55, 0.70):
        c.line([(0.42, y), (1.0, y - 0.04)], 0.008, fill=0, caps=False)
    c.stroke(catmull([(0.0, 0.86), (0.12, 0.82), (0.24, 0.86), (0.36, 0.82)], closed=False, n=8), 0.016)
    for (x, y) in [(0.14, 0.30), (0.22, 0.22), (0.10, 0.18)]:
        c.line([(x - 0.04, y - 0.02), (x, y), (x + 0.04, y - 0.02)], 0.012, caps=False)


def l_skellig(c):
    c.poly(catmull([(0.08, 0.86), (0.22, 0.60), (0.32, 0.30), (0.40, 0.14), (0.48, 0.34), (0.56, 0.42), (0.64, 0.22), (0.72, 0.40), (0.86, 0.66), (0.94, 0.86)], closed=True, n=5))
    for (x, y) in [(0.44, 0.50), (0.52, 0.52), (0.60, 0.53)]:
        c.circle((x, y), 0.03, fill=0)
    c.stroke(catmull([(0.0, 0.88), (0.25, 0.85), (0.5, 0.88), (0.75, 0.85), (1.0, 0.88)], closed=False, n=8), 0.016)


# ---------------------------------------------------------------- Irish weather
def cloud_shape(c, cx, cy, s):
    for (x, y, r) in [(-0.18, 0.05, 0.12), (-0.05, -0.05, 0.16), (0.12, -0.02, 0.14), (0.24, 0.07, 0.10), (0.03, 0.08, 0.13)]:
        c.circle((cx + x * s, cy + y * s), r * s, fill=255)
    c.rect(cx - 0.18 * s, cy + 0.05 * s, cx + 0.24 * s, cy + 0.17 * s)


def w_cloud(c):
    cloud_shape(c, 0.48, 0.52, 1.5)


def w_rain(c):
    cloud_shape(c, 0.48, 0.36, 1.3)
    for i in range(6):
        x = 0.24 + i * 0.09
        c.stroke([(x, 0.62), (x - 0.05, 0.88)], 0.022)


def w_bolt(c):
    c.poly([(0.56, 0.06), (0.30, 0.52), (0.48, 0.52), (0.38, 0.94), (0.72, 0.40), (0.52, 0.40), (0.66, 0.06)])


def w_umbrella_inside_out(c):
    c.poly(catmull([(0.10, 0.20), (0.30, 0.42), (0.50, 0.50), (0.70, 0.42), (0.90, 0.20), (0.76, 0.30), (0.62, 0.26), (0.50, 0.32), (0.38, 0.26), (0.24, 0.30)], closed=True, n=6))
    c.stroke([(0.50, 0.50), (0.50, 0.86)], 0.025)
    c.d.arc([0.50 * c.N, 0.80 * c.N, 0.62 * c.N, 0.92 * c.N], start=0, end=180, fill=255, width=int(0.025 * c.N))
    for x in (0.24, 0.38, 0.62, 0.76):
        c.line([(0.50, 0.50), (x, 0.30)], 0.01, caps=False)


def w_rainbow(c):
    for i, r in enumerate((0.40, 0.33, 0.26)):
        c.d.arc([(0.5 - r) * c.N, (0.75 - r) * c.N, (0.5 + r) * c.N, (0.75 + r) * c.N], start=180, end=360, fill=255, width=int(0.05 * c.N))
    cloud_shape(c, 0.14, 0.72, 0.55)
    cloud_shape(c, 0.86, 0.72, 0.55)


def w_sun(c):
    c.circle((0.5, 0.5), 0.18, fill=255)
    for i in range(12):
        a = 2 * math.pi * i / 12
        c.stroke([(0.5 + 0.25 * math.cos(a), 0.5 + 0.25 * math.sin(a)), (0.5 + 0.40 * math.cos(a), 0.5 + 0.40 * math.sin(a))], 0.04)


def w_snowflake(c):
    for i in range(6):
        a = math.pi * i / 3
        ex, ey = 0.5 + 0.38 * math.cos(a), 0.5 + 0.38 * math.sin(a)
        c.stroke([(0.5, 0.5), (ex, ey)], 0.035)
        for t in (0.5, 0.75):
            mx, my = 0.5 + 0.38 * t * math.cos(a), 0.5 + 0.38 * t * math.sin(a)
            for s in (1, -1):
                b = a + s * 0.7
                c.stroke([(mx, my), (mx + 0.1 * math.cos(b), my + 0.1 * math.sin(b))], 0.028)


def w_wind(c):
    for (y, L, curl) in [(0.30, 0.70, 0.08), (0.50, 0.85, 0.10), (0.70, 0.60, 0.07)]:
        pts = [(0.08 + L * t, y) for t in np.linspace(0, 1, 20)]
        a0 = 0
        cx, cy = pts[-1][0], y - curl
        for k in range(1, 26):
            a = math.pi / 2 - k * 0.22
            r = curl * (1 - k / 32)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        c.stroke(pts, 0.03)


# ---------------------------------------------------------------- 90s / Y2K tech
def t_crt(c):
    c.rect(0.14, 0.26, 0.86, 0.82, r=0.04)
    c.rect(0.22, 0.33, 0.68, 0.74, fill=0, r=0.05)
    for y in (0.40, 0.48, 0.56):
        c.circle((0.77, y), 0.025, fill=0)
    c.stroke([(0.50, 0.26), (0.36, 0.08)], 0.012)
    c.stroke([(0.50, 0.26), (0.66, 0.06)], 0.012)
    c.rect(0.30, 0.82, 0.70, 0.88)


def t_vhs(c):
    c.rect(0.08, 0.28, 0.92, 0.76, r=0.02)
    c.rect(0.30, 0.38, 0.70, 0.58, fill=0, r=0.02)
    for x in (0.38, 0.62):
        c.circle((x, 0.48), 0.07, fill=255)
        c.circle((x, 0.48), 0.035, fill=0)
    c.rect(0.16, 0.64, 0.84, 0.72, fill=0)


def t_floppy(c):
    c.poly([(0.16, 0.14), (0.78, 0.14), (0.86, 0.22), (0.86, 0.86), (0.16, 0.86)])
    c.rect(0.32, 0.14, 0.68, 0.38, fill=0)
    c.rect(0.52, 0.18, 0.62, 0.34)
    c.rect(0.26, 0.50, 0.76, 0.86, fill=0)
    c.rect(0.30, 0.54, 0.72, 0.86)
    for y in (0.62, 0.70, 0.78):
        c.line([(0.34, y), (0.68, y)], 0.008, fill=0, caps=False)


def t_flip_phone(c):
    c.rect(0.36, 0.06, 0.64, 0.46, r=0.04)
    c.rect(0.40, 0.11, 0.60, 0.36, fill=0, r=0.01)
    c.rect(0.34, 0.50, 0.66, 0.94, r=0.04)
    c.rect(0.36, 0.45, 0.64, 0.51)
    for i in range(4):
        for j in range(3):
            c.rect(0.39 + j * 0.08, 0.62 + i * 0.075, 0.45 + j * 0.08, 0.67 + i * 0.075, fill=0, r=0.008)
    c.rect(0.44, 0.54, 0.56, 0.585, fill=0, r=0.01)


def t_pager(c):
    c.rect(0.14, 0.30, 0.86, 0.74, r=0.06)
    c.rect(0.22, 0.38, 0.62, 0.56, fill=0, r=0.01)
    text_center(c, "0800", "black", 0.08, 0.47, fill=255, x=0.42)
    for x in (0.70, 0.78):
        c.circle((x, 0.47), 0.03, fill=0)
    c.rect(0.30, 0.62, 0.70, 0.66, fill=0)


def t_window(c):
    c.rect(0.08, 0.16, 0.92, 0.84)
    c.rect(0.11, 0.27, 0.89, 0.81, fill=0)
    for i, x in enumerate((0.70, 0.77, 0.84)):
        c.rect(x, 0.185, x + 0.055, 0.245, fill=0)
    c.rect(0.14, 0.31, 0.86, 0.36)
    c.rect(0.30, 0.48, 0.70, 0.56)
    c.rect(0.31, 0.49, 0.31 + 0.39 * 0.62, 0.55, fill=0)
    c.rect(0.31, 0.49, 0.31 + 0.39 * 0.62, 0.55)
    c.rect(0.30, 0.49, 0.70, 0.555, fill=0)
    c.rect(0.305, 0.495, 0.55, 0.55)
    c.rect(0.40, 0.66, 0.60, 0.74)


def t_hourglass(c):
    c.rect(0.26, 0.08, 0.74, 0.14)
    c.rect(0.26, 0.86, 0.74, 0.92)
    c.poly([(0.30, 0.14), (0.70, 0.14), (0.54, 0.50), (0.70, 0.86), (0.30, 0.86), (0.46, 0.50)])
    c.poly([(0.35, 0.17), (0.65, 0.17), (0.52, 0.46), (0.48, 0.46)], fill=0)
    c.poly([(0.49, 0.56), (0.51, 0.56), (0.63, 0.83), (0.37, 0.83)], fill=0)
    c.poly([(0.42, 0.30), (0.58, 0.30), (0.52, 0.44), (0.48, 0.44)])
    c.poly([(0.50, 0.66), (0.60, 0.83), (0.40, 0.83)])


def t_cursor(c):
    c.poly([(0.30, 0.08), (0.30, 0.76), (0.44, 0.62), (0.56, 0.90), (0.66, 0.86), (0.54, 0.58), (0.74, 0.58)])
    c.poly([(0.335, 0.165), (0.335, 0.675), (0.45, 0.56), (0.575, 0.84), (0.615, 0.825), (0.49, 0.55), (0.655, 0.55)], fill=0)


# ---------------------------------------------------------------- industrial hardcore
def i_beacon(c):
    c.rect(0.30, 0.70, 0.70, 0.84)
    c.poly(catmull([(0.34, 0.70), (0.34, 0.46), (0.42, 0.36), (0.58, 0.36), (0.66, 0.46), (0.66, 0.70)], closed=True, n=6))
    c.rect(0.38, 0.50, 0.62, 0.56, fill=0)
    for a in (-35, -15, 15, 35):
        r = math.radians(a - 90)
        c.stroke([(0.5 + 0.22 * math.cos(r), 0.50 + 0.22 * math.sin(r)), (0.5 + 0.40 * math.cos(r), 0.50 + 0.40 * math.sin(r))], 0.03)


def i_hazard(c):
    c.poly(catmull([(0.50, 0.10), (0.92, 0.84), (0.08, 0.84)], closed=True, n=3))
    c.poly([(0.50, 0.24), (0.80, 0.77), (0.20, 0.77)], fill=0)
    c.poly([(0.47, 0.38), (0.53, 0.38), (0.515, 0.62), (0.485, 0.62)])
    c.circle((0.50, 0.69), 0.03, fill=255)


def i_cog(c):
    c.circle((0.5, 0.5), 0.30, fill=255)
    for i in range(10):
        a = 2 * math.pi * i / 10
        ca, sa = math.cos(a), math.sin(a)
        pts = [(0.5 + ca * r - sa * w, 0.5 + sa * r + ca * w) for (r, w) in [(0.25, -0.05), (0.42, -0.035), (0.42, 0.035), (0.25, 0.05)]]
        c.poly(pts)
    c.circle((0.5, 0.5), 0.11, fill=0)


def i_girder(c):
    c.rect(0.06, 0.30, 0.94, 0.40)
    c.rect(0.06, 0.60, 0.94, 0.70)
    c.rect(0.06, 0.40, 0.94, 0.60)
    for i in range(6):
        x = 0.10 + i * 0.15
        c.poly([(x, 0.42), (x + 0.065, 0.42), (x + 0.0325, 0.58)], fill=0)
        c.poly([(x + 0.075, 0.58), (x + 0.14, 0.58), (x + 0.1075, 0.42)], fill=0)
    for i in range(9):
        c.circle((0.10 + i * 0.1, 0.35), 0.012, fill=0)
        c.circle((0.10 + i * 0.1, 0.65), 0.012, fill=0)


def i_wrench(c):
    c.poly(taper((0.30, 0.70), (0.70, 0.30), 0.045, 0.045))
    c.circle((0.24, 0.76), 0.11, fill=255)
    c.circle((0.76, 0.24), 0.13, fill=255)
    c.poly([(0.76, 0.24), (0.98, 0.10), (0.90, 0.02)], fill=0)
    c.poly([(0.76, 0.24), (0.90, 0.02), (0.78, 0.0), (0.70, 0.12)], fill=0)
    c.circle((0.24, 0.76), 0.05, fill=0)


def i_chain(c):
    for i in range(4):
        cx = 0.17 + i * 0.22
        rot = 0.0
        if i % 2 == 0:
            c.poly(ellipse_poly(cx, 0.5, 0.15, 0.09))
            c.poly(ellipse_poly(cx, 0.5, 0.10, 0.04), fill=0)
        else:
            c.rect(cx - 0.13, 0.47, cx + 0.13, 0.53)
            c.poly(ellipse_poly(cx, 0.5, 0.15, 0.055))
            c.poly(ellipse_poly(cx, 0.5, 0.10, 0.018), fill=0)


def i_cooling_tower(c):
    pts_l, pts_r = [], []
    for t in np.linspace(0, 1, 30):
        y = 0.30 + 0.58 * t
        w = 0.14 + 0.16 * (2 * t - 1.0) ** 2 + 0.03 * t
        pts_l.append((0.5 - w, y))
        pts_r.append((0.5 + w, y))
    c.poly(pts_l + pts_r[::-1])
    for (x, y, r) in [(0.42, 0.24, 0.07), (0.52, 0.18, 0.09), (0.62, 0.12, 0.07), (0.70, 0.08, 0.05)]:
        c.circle((x, y), r, fill=255)


def i_factory(c):
    c.rect(0.06, 0.52, 0.94, 0.90)
    for i in range(4):
        x = 0.06 + i * 0.22
        c.poly([(x, 0.52), (x + 0.22, 0.36), (x + 0.22, 0.52)])
    for x in (0.70, 0.82):
        c.rect(x, 0.16, x + 0.06, 0.52)
    for i in range(6):
        c.rect(0.10 + i * 0.13, 0.64, 0.17 + i * 0.13, 0.76, fill=0)
    for (x, y, r) in [(0.73, 0.12, 0.04), (0.78, 0.06, 0.05), (0.86, 0.10, 0.045)]:
        c.circle((x, y), r, fill=255)


# ---------------------------------------------------------------- Bangface-style rave objects
def r_smiley(c):
    c.circle((0.5, 0.5), 0.40, fill=255)
    c.ellipse((0.38, 0.40), 0.045, 0.08, fill=0)
    c.ellipse((0.62, 0.40), 0.045, 0.08, fill=0)
    c.d.arc([0.25 * c.N, 0.25 * c.N, 0.75 * c.N, 0.75 * c.N], start=25, end=155, fill=0, width=int(0.05 * c.N))


def r_melty(c):
    c.circle((0.5, 0.42), 0.34, fill=255)
    for (x, L) in [(0.26, 0.20), (0.36, 0.32), (0.50, 0.24), (0.62, 0.40), (0.74, 0.18)]:
        c.stroke([(x, 0.60), (x, 0.60 + L)], 0.06)
        c.circle((x, 0.60 + L), 0.04, fill=255)
    c.circle((0.40, 0.34), 0.05, fill=0)
    c.d.line([(0.56 * c.N, 0.30 * c.N), (0.66 * c.N, 0.38 * c.N)], fill=0, width=int(0.035 * c.N))
    c.d.line([(0.56 * c.N, 0.38 * c.N), (0.66 * c.N, 0.30 * c.N)], fill=0, width=int(0.035 * c.N))
    c.d.arc([0.30 * c.N, 0.22 * c.N, 0.70 * c.N, 0.62 * c.N], start=20, end=160, fill=0, width=int(0.045 * c.N))


def r_banana(c):
    up, dn = [], []
    for t in np.linspace(0, 1, 40):
        a = math.radians(200 + 140 * t)
        x, y = 0.5 + 0.40 * math.cos(a), 0.30 - 0.40 * math.sin(a) * 0.9
        w = 0.10 * math.sin(math.pi * (0.08 + 0.84 * t)) + 0.015
        up.append((x - w * math.cos(a), y + w * math.sin(a) * 0.9))
        dn.append((x + w * math.cos(a) * 0.6, y - w * math.sin(a) * 0.6))
    c.poly(up + dn[::-1])
    c.stroke(catmull([(0.16, 0.42), (0.30, 0.60), (0.50, 0.66), (0.70, 0.60), (0.84, 0.42)], closed=False, n=10), 0.01, fill=0)
    c.rect(0.84, 0.36, 0.90, 0.44)


def r_flamingo_float(c):
    c.circle((0.48, 0.70), 0.26, fill=255)
    c.poly(ellipse_poly(0.48, 0.70, 0.13, 0.08), fill=0)
    c.stroke(catmull([(0.62, 0.62), (0.70, 0.44), (0.62, 0.28), (0.66, 0.16), (0.74, 0.14)], closed=False, n=10), 0.06)
    c.circle((0.72, 0.15), 0.05, fill=255)
    c.poly([(0.75, 0.13), (0.86, 0.18), (0.80, 0.22), (0.75, 0.19)])
    c.circle((0.71, 0.135), 0.012, fill=0)


def r_glowsticks(c):
    for a in (-0.6, 0.6):
        ca, sa = math.cos(a), math.sin(a)
        p0 = (0.5 - 0.36 * sa, 0.5 - 0.36 * ca)
        p1 = (0.5 + 0.36 * sa, 0.5 + 0.36 * ca)
        c.poly(taper(p0, p1, 0.05, 0.05))
        c.circle(p0, 0.065, fill=255)
        c.circle(p0, 0.03, fill=0)


def r_whistle(c):
    c.circle((0.38, 0.58), 0.22, fill=255)
    c.rect(0.38, 0.36, 0.88, 0.52)
    c.rect(0.50, 0.36, 0.60, 0.44, fill=0)
    c.circle((0.38, 0.58), 0.08, fill=0)
    c.circle((0.20, 0.36), 0.07, fill=255)
    c.circle((0.20, 0.36), 0.04, fill=0)


def r_airhorn(c):
    c.rect(0.10, 0.40, 0.44, 0.84, r=0.06)
    c.rect(0.16, 0.30, 0.38, 0.42)
    c.rect(0.20, 0.24, 0.34, 0.31)
    c.poly([(0.36, 0.30), (0.62, 0.24), (0.94, 0.06), (0.94, 0.44), (0.62, 0.32)])
    c.rect(0.14, 0.56, 0.40, 0.66, fill=0)
    for i in range(3):
        c.stroke([(0.96, 0.12 + i * 0.12), (0.99, 0.12 + i * 0.12)], 0.02)


def r_acid_box(c):
    c.rect(0.06, 0.30, 0.94, 0.78, r=0.02)
    for i in range(7):
        c.circle((0.16 + i * 0.115, 0.42), 0.035, fill=0)
        c.line([(0.16 + i * 0.115, 0.42), (0.16 + i * 0.115 + 0.02, 0.395)], 0.008, caps=False)
    for i in range(13):
        c.rect(0.10 + i * 0.062, 0.60, 0.15 + i * 0.062, 0.72, fill=0)


def placard(txt1, txt2, font="archivo"):
    def draw(c):
        c.rect(0.47, 0.60, 0.53, 0.96)
        c.rect(0.06, 0.12, 0.94, 0.66, r=0.02)
        size = 0.15
        for _ in range(30):
            f = ImageFont.truetype(F[font], int(size * c.N))
            if max(c.d.textlength(t, font=f) for t in (txt1, txt2)) <= 0.80 * c.N:
                break
            size *= 0.94
        text_center(c, txt1, font, size, 0.29 if txt2 else 0.39, fill=0)
        if txt2:
            text_center(c, txt2, font, size, 0.50, fill=0)
    return draw


# The PLACARDS list in SLOGANS.txt (pack root); the pack's bc_sdf_rave cells 8-15 are redrawn from it on the Mac by
# `make_sdf.swift placards`. Kept the same here so a rerun can't bring back the old ones (one said BOG).
PLACARDS = [placard("CUP OF", "SCALD"), placard("AMEN,", "LADS"), placard("ANY", "CRAIC?"), placard("SURE", "G'WAN"),
            placard("HUP OUT", "OF IT"), placard("FIERCE", "MILD"), placard("LET'S", "GO"), placard("HOW MUCH IS", "A TAXI?")]

# ---------------------------------------------------------------- SDF machinery


def to_sdf(mask):
    """mask: bool array at CELL res -> uint8 SDF at SDF_CELL res."""
    inside = ndimage.distance_transform_edt(mask)
    outside = ndimage.distance_transform_edt(~mask)
    d = inside - outside          # >0 inside
    v = np.clip(0.5 + d / (2.0 * SPREAD), 0.0, 1.0)
    f = CELL // SDF_CELL
    v = v.reshape(SDF_CELL, f, SDF_CELL, f).mean(axis=(1, 3))
    return (v * 255.0 + 0.5).astype(np.uint8)


def mask_from_fn(fn):
    c = C()
    fn(c)
    return np.asarray(c.final(), dtype=np.uint8) > 127


def masks_from_atlas(path, mode, cols=4, rows=2, cell=512):
    im = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0
    out = []
    for i in range(cols * rows):
        r, k = i // cols, i % cols
        cellim = im[r * cell:(r + 1) * cell, k * cell:(k + 1) * cell]
        R, G, B = cellim[..., 0], cellim[..., 1], cellim[..., 2]
        if mode == "L":
            m = R > 0.5
        elif mode == "carve":
            m = (np.maximum(R, G) > 0.5) & ~((B > 0.5) & (R > 0.5) & (G < 0.5))
        else:
            m = np.maximum(R, G) > 0.5
        out.append(m)
    return out


def sdf_atlas(masks, name):
    assert len(masks) == 16, name
    A = np.zeros((SDF_CELL * 4, SDF_CELL * 4), dtype=np.uint8)
    for i, m in enumerate(masks):
        r, k = i // 4, i % 4
        A[r * SDF_CELL:(r + 1) * SDF_CELL, k * SDF_CELL:(k + 1) * SDF_CELL] = to_sdf(m)
    im = Image.fromarray(A)
    im.save(os.path.join(OUT, name + ".png"), optimize=True)
    flipdir = os.path.join(OUT, "..", "textures_flipped")
    im.transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(flipdir, name + ".png"), optimize=True)
    return im


GOOD_ROOM = [g_teapot, g_mug, g_sliced_pan, g_spud, g_biscuit_tin, g_milk_bottle, g_immersion, g_hot_water_bottle]
BOG = [b_torc, b_lunula, b_arrowhead, b_butter_keg, b_canoe, b_crannog, b_ogham, b_gold_boat]
LAND = [l_poolbeg, l_round_tower, l_castle_rock, l_lighthouse, l_bridge, l_spire, l_cliffs, l_skellig]
WEATHER = [w_cloud, w_rain, w_bolt, w_umbrella_inside_out, w_rainbow, w_sun, w_snowflake, w_wind]
TECH = [t_crt, t_vhs, t_floppy, t_flip_phone, t_pager, t_window, t_hourglass, t_cursor]
INDUSTRIAL = [i_beacon, i_hazard, i_cog, i_girder, i_wrench, i_chain, i_cooling_tower, i_factory]
RAVE = [r_smiley, r_melty, r_banana, r_flamingo_float, r_glowsticks, r_whistle, r_airhorn, r_acid_box]


def main():
    T = OUT
    sets = {
        "bc_sdf_celtic": masks_from_atlas(os.path.join(T, "bc_celtic.png"), "L") + masks_from_atlas(os.path.join(T, "bc_beasts.png"), "carve"),
        "bc_sdf_fashion": masks_from_atlas(os.path.join(T, "bc_fashion.png"), "L") + masks_from_atlas(os.path.join(T, "bc_rural.png"), "union"),
        "bc_sdf_home": [mask_from_fn(f) for f in GOOD_ROOM + BOG],
        "bc_sdf_land": [mask_from_fn(f) for f in LAND + WEATHER],
        "bc_sdf_tech": [mask_from_fn(f) for f in TECH + INDUSTRIAL],
        "bc_sdf_rave": [mask_from_fn(f) for f in RAVE + PLACARDS],
    }
    for name, masks in sets.items():
        sdf_atlas(masks, name)
    print("ok")


if __name__ == "__main__":
    main()


# What the pack shows. make_words.swift redraws cells 3, 4, 5, 8, 9, 11 and 15 on the Mac (its `patches`); this list
# matches it so a rerun here draws the same lines (on-screen text audit, 29 Nov 2026: no "bog" on screen).
WORDS3 = [
    ("DID YOU LEAVE THE IMMERSION ON?", "black", 0.02),
    ("THE GOOD ROOM", "cardo", 0.25),
    ("SAVE IT FOR VISITORS", "cardo_i", 0.04),
    ("MIND THE GOOD CUPS", "chorus", 0.0),
    ("DUG UP IN GOWRAN", "cardo", 0.22),
    ("IRON AGE BUTTER · C. 400 BC", "medium", 0.10),
    ("CARBON DATED: FRESH", "thin", 0.18),
    ("MIND THE PEAT", "anton", 0.08),
    ("FIERCE MILD", "black", 0.03),
    ("DRY FOR NOW", "cardo_i", 0.03),
    ("STATUS RED: RAVE", "archivo", 0.03),
    ("I'M SURE THE WIND HAD CUT THE BOLLOCKS OFF YOU", "anton", 0.05),
    ("PLEASE WAIT · BUFFERING", "medium", 0.10),
    ("INSERT DISK 2", "archivo", 0.04),
    ("HARD HAT AREA", "anton", 0.10),
    ("AUTHORISED PERSONS ONLY", "black", 0.02),
]


def words3():
    cw, ch = 1024, 256
    A = Image.new("L", (cw * 2, ch * 8), 0)
    for i, (txt, font, tr) in enumerate(WORDS3):
        im = tracked_text(int(cw * 0.90 * SS), int(ch * 0.62 * SS), txt, F[font], tracking=tr)
        im = im.resize((int(cw * 0.90), int(ch * 0.62)), Image.LANCZOS)
        cell = Image.new("L", (cw, ch), 0)
        cell.paste(im, (int(cw * 0.05), int(ch * 0.19)))
        A.paste(cell, ((i % 2) * cw, (i // 2) * ch))
    A.save(os.path.join(OUT, "bc_words3.png"), optimize=True)
    A.transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(OUT, "..", "textures_flipped", "bc_words3.png"), optimize=True)


if __name__ == "__main__":
    words3()
