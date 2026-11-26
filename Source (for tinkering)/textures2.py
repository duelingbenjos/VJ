"""Vol. 2 textures: two-tone RGB atlases.  R = main silhouette, G = fashion accent, B = detail lines.
Shaders colour each channel separately (no alpha needed)."""
import math
import os

import numpy as np
from PIL import Image

from textures import Canvas, catmull, taper, tracked_text, F, OUT, SS

CELL = 512


def xf(pts, s, tx, ty, mirror=False):
    return [((-x if mirror else x) * s + tx, y * s + ty) for x, y in pts]


STILETTO_UPPER = [(0.17, 0.33), (0.14, 0.42), (0.155, 0.50), (0.25, 0.53), (0.40, 0.60), (0.55, 0.70), (0.68, 0.76),
                  (0.86, 0.785), (0.94, 0.765), (0.955, 0.71), (0.87, 0.65), (0.71, 0.60), (0.585, 0.565), (0.45, 0.53),
                  (0.30, 0.42), (0.20, 0.335)]
STILETTO_SPIKE = [(0.15, 0.47), (0.225, 0.505), (0.208, 0.86), (0.186, 0.86)]


def tiny_heel(c, at, s, mirror=False):
    tx = at[0] - (-0.30 if mirror else 0.30) * s
    ty = at[1] - 0.40 * s
    c.poly(catmull(xf(STILETTO_UPPER, s, tx, ty, mirror), closed=True, n=8))
    c.poly(xf(STILETTO_SPIKE, s, tx, ty, mirror))


def cat_eye(c, cx, cy, w, h, tilt=0.0):
    base = [(-0.5, -0.1), (-0.2, -0.45), (0.25, -0.35), (0.5, -0.65), (0.45, 0.1), (0.15, 0.5), (-0.3, 0.45)]
    pts = []
    for x, y in base:
        X, Y = x * w, y * h
        ca, sa = math.cos(tilt), math.sin(tilt)
        pts.append((cx + X * ca - Y * sa, cy + X * sa + Y * ca))
    c.poly(catmull(pts, closed=True, n=8))


def pearls(c, cx, cy, r, a0, a1, pr, n):
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        c.circle((cx + r * math.cos(a), cy + r * math.sin(a)), pr, fill=255)


def ellipse_poly(cx, cy, rx, ry, rot=0.0, n=48):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return out


# ---------------------------------------------------------------- beasts (animals in fashion)

def raven(R, G, B):
    body = [(0.58, 0.31), (0.66, 0.36), (0.66, 0.46), (0.60, 0.56), (0.50, 0.63), (0.38, 0.65), (0.26, 0.63),
            (0.10, 0.70), (0.07, 0.66), (0.20, 0.56), (0.32, 0.46), (0.44, 0.37), (0.52, 0.32)]
    R.poly(catmull(body, closed=True, n=10))
    R.circle((0.635, 0.28), 0.085, fill=255)
    R.poly(catmull([(0.69, 0.235), (0.80, 0.265), (0.84, 0.29), (0.79, 0.31), (0.69, 0.335)], closed=True, n=6))
    R.poly([(0.60, 0.33), (0.68, 0.36), (0.62, 0.40), (0.66, 0.42), (0.58, 0.44)])
    R.line([(0.44, 0.62), (0.42, 0.79)], 0.012)
    R.line([(0.52, 0.61), (0.55, 0.78)], 0.012)
    B.stroke(catmull([(0.30, 0.50), (0.42, 0.45), (0.54, 0.47), (0.58, 0.55)], closed=False, n=10), 0.012)
    B.stroke(catmull([(0.24, 0.58), (0.36, 0.55), (0.48, 0.57)], closed=False, n=10), 0.010)
    B.circle((0.655, 0.255), 0.014, fill=255)
    tiny_heel(G, (0.42, 0.80), 0.17)
    tiny_heel(G, (0.555, 0.79), 0.17)


def hare(R, G, B):
    R.ellipse((0.56, 0.64), 0.20, 0.17)
    R.circle((0.66, 0.70), 0.15, fill=255)
    R.poly(catmull([(0.34, 0.47), (0.46, 0.43), (0.53, 0.56), (0.42, 0.67)], closed=True, n=8))
    R.ellipse((0.33, 0.40), 0.09, 0.075)
    R.poly(catmull([(0.31, 0.34), (0.28, 0.19), (0.29, 0.06), (0.33, 0.06), (0.37, 0.20), (0.38, 0.34)], closed=True, n=8))
    R.poly(catmull([(0.37, 0.34), (0.41, 0.21), (0.47, 0.09), (0.505, 0.11), (0.47, 0.25), (0.43, 0.36)], closed=True, n=8))
    R.poly(taper((0.41, 0.62), (0.38, 0.84), 0.03, 0.02))
    R.ellipse((0.35, 0.85), 0.05, 0.016)
    R.ellipse((0.70, 0.85), 0.09, 0.02)
    B.circle((0.78, 0.60), 0.04, fill=255)
    B.circle((0.245, 0.415), 0.012, fill=255)
    B.stroke(catmull([(0.315, 0.30), (0.305, 0.18), (0.31, 0.09)], closed=False, n=8), 0.012)
    cat_eye(G, 0.30, 0.385, 0.085, 0.05, 0.08)
    G.line([(0.33, 0.375), (0.40, 0.37)], 0.01)


def stag(R, G, B):
    head = [(0.40, 0.36), (0.60, 0.36), (0.62, 0.44), (0.57, 0.62), (0.54, 0.74), (0.46, 0.74), (0.43, 0.62), (0.38, 0.44)]
    R.poly(catmull(head, closed=True, n=8))
    for m in (False, True):
        ear = [(0.40, 0.40), (0.27, 0.35), (0.22, 0.39), (0.32, 0.45), (0.40, 0.45)]
        R.poly(catmull([((1 - x) if m else x, y) for x, y in ear], closed=True, n=8))
    R.poly([(0.44, 0.66), (0.56, 0.66), (0.61, 0.95), (0.39, 0.95)])
    segs = []

    def antler(x, y, ang, ln, w, depth):
        if depth == 0:
            return
        x2, y2 = x + ln * math.cos(ang), y + ln * math.sin(ang)
        segs.append(((x, y), (x2, y2), w))
        antler(x2, y2, ang + 0.18, ln * 0.82, w * 0.85, depth - 1)
        if depth % 2 == 0:
            antler(x2, y2, ang - 0.75, ln * 0.55, w * 0.7, min(2, depth - 1))
    antler(0.44, 0.37, math.radians(-120), 0.08, 0.026, 6)
    for (p0, p1, w) in list(segs):
        R.stroke([p0, p1], w)
        R.stroke([(1 - p0[0], p0[1]), (1 - p1[0], p1[1])], w)
    B.ellipse((0.50, 0.725), 0.035, 0.02)
    B.circle((0.45, 0.48), 0.014, fill=255)
    B.circle((0.55, 0.48), 0.014, fill=255)
    pearls(G, 0.5, 0.70, 0.15, 20, 160, 0.019, 13)
    G.circle((0.5, 0.865), 0.03, fill=255)


def salmon(R, G, B):
    cx, cy, rr = 0.5, 0.78, 0.40
    up, dn = [], []
    n = 60
    for i in range(n + 1):
        s = i / n
        a = math.radians(205 + 130 * s)
        px, py = cx + rr * math.cos(a), cy + rr * math.sin(a)
        nx, ny = math.cos(a), math.sin(a)
        w = 0.085 * math.sin(math.pi * (0.10 + 0.78 * s)) + 0.012
        if s > 0.92:
            w *= 1.0 - (s - 0.92) * 6
        up.append((px + nx * w, py + ny * w))
        dn.append((px - nx * w, py - ny * w))
    R.poly(up + dn[::-1])
    a = math.radians(205)
    tx, ty = cx + rr * math.cos(a), cy + rr * math.sin(a)
    R.poly([(tx + 0.02, ty - 0.01), (tx - 0.10, ty - 0.10), (tx - 0.05, ty + 0.01), (tx - 0.10, ty + 0.10), (tx + 0.02, ty + 0.03)])
    a = math.radians(205 + 130 * 0.55)
    fx, fy = cx + (rr + 0.06) * math.cos(a), cy + (rr + 0.06) * math.sin(a)
    R.poly([(fx - 0.06, fy + 0.05), (fx, fy - 0.05), (fx + 0.04, fy + 0.04)])
    a = math.radians(205 + 130 * 0.93)
    ex, ey = cx + (rr + 0.012) * math.cos(a), cy + (rr + 0.012) * math.sin(a)
    B.circle((ex, ey), 0.012, fill=255)
    for i in range(6):
        s = 0.25 + i * 0.1
        a = math.radians(205 + 130 * s)
        B.circle((cx + rr * math.cos(a), cy + rr * math.sin(a)), 0.008, fill=255)
    cat_eye(G, ex - 0.01, ey + 0.008, 0.12, 0.07, 0.6)
    G.stroke([(ex - 0.06, ey + 0.04), (ex - 0.11, ey + 0.08)], 0.01)
    for (x, y, r) in [(0.20, 0.86, 0.015), (0.27, 0.92, 0.01), (0.78, 0.88, 0.013), (0.84, 0.80, 0.009)]:
        B.circle((x, y), r, fill=255)


def swan(R, G, B):
    body = [(0.30, 0.62), (0.42, 0.56), (0.62, 0.52), (0.80, 0.44), (0.88, 0.48), (0.84, 0.62), (0.66, 0.74), (0.42, 0.75), (0.30, 0.70)]
    R.poly(catmull(body, closed=True, n=10))
    R.stroke(catmull([(0.38, 0.62), (0.30, 0.50), (0.31, 0.37), (0.37, 0.28), (0.34, 0.21)], closed=False, n=12), 0.048)
    R.ellipse((0.31, 0.195), 0.05, 0.036)
    B.poly([(0.27, 0.18), (0.18, 0.215), (0.27, 0.225)])
    B.circle((0.315, 0.185), 0.009, fill=255)
    B.stroke(catmull([(0.48, 0.60), (0.62, 0.56), (0.76, 0.50)], closed=False, n=10), 0.01)
    B.stroke(catmull([(0.50, 0.66), (0.64, 0.62), (0.78, 0.56)], closed=False, n=10), 0.01)
    B.stroke(catmull([(0.15, 0.80), (0.30, 0.78), (0.45, 0.80), (0.60, 0.78), (0.75, 0.80), (0.90, 0.78)], closed=False, n=10), 0.012)
    G.poly([(0.265, 0.155), (0.275, 0.095), (0.295, 0.135), (0.312, 0.075), (0.33, 0.135), (0.35, 0.095), (0.36, 0.155)])


def toadstool(R, G, B):
    cap = [(0.16, 0.50), (0.23, 0.35), (0.36, 0.24), (0.50, 0.21), (0.64, 0.24), (0.77, 0.35), (0.84, 0.50), (0.70, 0.535), (0.50, 0.545), (0.30, 0.535)]
    R.poly(catmull(cap, closed=True, n=10))
    R.poly(catmull([(0.43, 0.53), (0.57, 0.53), (0.58, 0.70), (0.62, 0.86), (0.38, 0.86), (0.42, 0.70)], closed=True, n=8))
    for (x, y, r) in [(0.33, 0.36, 0.035), (0.48, 0.29, 0.03), (0.63, 0.33, 0.04), (0.74, 0.44, 0.025), (0.24, 0.46, 0.025), (0.45, 0.43, 0.028), (0.58, 0.46, 0.02)]:
        G.circle((x, y), r, fill=255)
    B.ellipse((0.50, 0.605), 0.09, 0.02)
    for i in range(9):
        x = 0.24 + i * 0.065
        B.line([(x, 0.535), (0.5 + (x - 0.5) * 0.3, 0.55)], 0.005, caps=False)
    for (x0, x1) in [(0.30, 0.27), (0.34, 0.36), (0.66, 0.64), (0.70, 0.74)]:
        B.stroke([(x0, 0.87), (x1, 0.78)], 0.01)


def sheep(R, G, B):
    for (x, y, r) in [(0.40, 0.55, 0.10), (0.50, 0.49, 0.11), (0.61, 0.51, 0.10), (0.68, 0.60, 0.09), (0.59, 0.68, 0.10),
                      (0.46, 0.69, 0.10), (0.36, 0.63, 0.09), (0.52, 0.60, 0.12)]:
        R.circle((x, y), r, fill=255)
    R.poly(ellipse_poly(0.255, 0.50, 0.075, 0.05, -0.5))
    B.poly(ellipse_poly(0.255, 0.50, 0.075, 0.05, -0.5))
    B.poly(ellipse_poly(0.30, 0.44, 0.035, 0.015, -0.3))
    for x in (0.38, 0.46, 0.58, 0.66):
        B.stroke([(x, 0.74), (x - 0.005, 0.88)], 0.022)
    B.circle((0.225, 0.49), 0.006, fill=0)
    G.poly(ellipse_poly(0.27, 0.43, 0.045, 0.016, -0.35))
    G.stroke(catmull([(0.28, 0.42), (0.31, 0.33), (0.37, 0.25), (0.44, 0.22)], closed=False, n=10), 0.016)
    G.stroke(catmull([(0.29, 0.42), (0.34, 0.36), (0.42, 0.32), (0.50, 0.31)], closed=False, n=10), 0.012)
    G.circle((0.255, 0.43), 0.018, fill=255)


def owl(R, G, B):
    body = [(0.36, 0.30), (0.40, 0.17), (0.47, 0.24), (0.53, 0.24), (0.60, 0.17), (0.64, 0.30), (0.68, 0.50), (0.64, 0.72), (0.50, 0.80), (0.36, 0.72), (0.32, 0.50)]
    R.poly(catmull(body, closed=True, n=10))
    for x in (0.44, 0.56):
        B.circle((x, 0.36), 0.058, outline=255, w=0.012)
        B.circle((x, 0.36), 0.022, fill=255)
    B.poly([(0.50, 0.40), (0.475, 0.455), (0.525, 0.455)])
    for i in range(3):
        for j in range(3):
            x = 0.43 + j * 0.07 + (0.035 if i % 2 else 0)
            y = 0.58 + i * 0.06
            B.line([(x - 0.02, y), (x, y + 0.02), (x + 0.02, y)], 0.008, caps=False)
    B.stroke([(0.45, 0.80), (0.45, 0.85)], 0.015)
    B.stroke([(0.55, 0.80), (0.55, 0.85)], 0.015)
    pearls(G, 0.5, 0.36, 0.17, 35, 145, 0.017, 11)


# ---------------------------------------------------------------- rural glam

def van(R, G, B):
    body = [(0.06, 0.70), (0.06, 0.36), (0.10, 0.29), (0.70, 0.29), (0.79, 0.33), (0.90, 0.46), (0.94, 0.56), (0.94, 0.70)]
    R.poly(catmull(body, closed=True, n=3))
    for (x0, x1) in [(0.12, 0.26), (0.29, 0.43), (0.46, 0.60)]:
        B.rect(x0, 0.35, x1, 0.47, r=0.01)
    B.poly([(0.70, 0.35), (0.78, 0.37), (0.865, 0.47), (0.70, 0.47)])
    B.line([(0.635, 0.33), (0.635, 0.68)], 0.006, caps=False)
    for wx in (0.22, 0.76):
        R.circle((wx, 0.70), 0.09, fill=0)
        R.circle((wx, 0.70), 0.068, fill=255)
        B.circle((wx, 0.70), 0.068, fill=255)
        B.circle((wx, 0.70), 0.040, fill=0)
        G.circle((wx, 0.70), 0.035, fill=255)
    G.ellipse((0.925, 0.575), 0.022, 0.016)
    G.stroke([(0.10, 0.81), (0.90, 0.81)], 0.014)
    G.stroke([(0.07, 0.55), (0.93, 0.55)], 0.014)


def tractor(R, G, B):
    R.rect(0.22, 0.18, 0.48, 0.50, r=0.01)
    B.rect(0.25, 0.22, 0.45, 0.40)
    R.poly([(0.46, 0.36), (0.86, 0.38), (0.89, 0.58), (0.46, 0.58)])
    R.rect(0.70, 0.18, 0.725, 0.38)
    for (wx, wy, rr) in [(0.30, 0.64, 0.23), (0.79, 0.73, 0.13)]:
        R.circle((wx, wy), rr, fill=255)
        B.circle((wx, wy), rr, fill=255)
        B.circle((wx, wy), rr * 0.62, fill=0)
        G.circle((wx, wy), rr * 0.55, fill=255)
        G.circle((wx, wy), rr * 0.25, fill=0)
    flames = [(0.50, 0.55), (0.56, 0.44), (0.60, 0.50), (0.66, 0.41), (0.70, 0.49), (0.76, 0.42), (0.80, 0.52), (0.86, 0.55)]
    G.poly(catmull(flames, closed=True, n=6))


def silage_bag(R, G, B):
    R.circle((0.5, 0.60), 0.30, fill=255)
    N = R.N
    yy, xx = np.mgrid[0:N, 0:N] / N
    inside = np.hypot(xx - 0.5, yy - 0.60) < 0.285
    d1 = np.abs(((xx + yy) / 0.08) % 1.0 - 0.5)
    d2 = np.abs(((xx - yy) / 0.08) % 1.0 - 0.5)
    q = ((d1 < 0.06) | (d2 < 0.06)) & inside
    b = B.arr()
    b = np.maximum(b, q.astype(np.float32))
    B.set_arr(b)
    for r in (0.29,):
        B.circle((0.5, 0.60), r, outline=255, w=0.012)
    pts = catmull([(0.29, 0.44), (0.30, 0.28), (0.40, 0.15), (0.50, 0.12), (0.60, 0.15), (0.70, 0.28), (0.71, 0.44)], closed=False, n=20)
    L = len(pts)
    for i in range(0, L - 1, 4):
        x, y = pts[i]
        x2, y2 = pts[min(L - 1, i + 1)]
        ang = math.atan2(y2 - y, x2 - x)
        rot = ang if (i // 4) % 2 == 0 else ang + math.pi / 2
        G.poly(ellipse_poly(x, y, 0.024, 0.013, rot, n=20))
        G.poly(ellipse_poly(x, y, 0.012, 0.004, rot, n=12), fill=0)
    G.rect(0.46, 0.36, 0.54, 0.42, r=0.008)
    G.circle((0.5, 0.39), 0.012, fill=0)


def wellies(R, G, B):
    def boot(dx, dy, s):
        pts = [(0.20, 0.20), (0.36, 0.20), (0.37, 0.62), (0.52, 0.68), (0.57, 0.76), (0.55, 0.82), (0.18, 0.82), (0.18, 0.70)]
        return [(x * s + dx, y * s + dy) for x, y in pts]
    b2 = catmull(boot(0.30, 0.02, 1.0), closed=True, n=6)
    b1 = catmull(boot(0.02, 0.06, 1.0), closed=True, n=6)
    R.poly(b2)
    B.line(b2 + [b2[0]], 0.006, caps=False)
    R.d.line(R.P(b1 + [b1[0]]), fill=0, width=int(0.03 * R.N))
    R.poly(b1)
    for (dx, dy) in [(0.02, 0.06), (0.30, 0.02)]:
        G.rect(0.20 + dx, 0.20 + dy, 0.36 + dx, 0.25 + dy)
        G.poly([(0.28 + dx, 0.225 + dy), (0.24 + dx, 0.19 + dy), (0.24 + dx, 0.26 + dy)])
        G.poly([(0.28 + dx, 0.225 + dy), (0.32 + dx, 0.19 + dy), (0.32 + dx, 0.26 + dy)])
        B.line([(0.18 + dx, 0.80 + dy), (0.55 + dx, 0.80 + dy)], 0.012, caps=False)


def feather(c, pts, maxw):
    cp = catmull(pts, closed=False, n=16)
    up, dn = [], []
    L = len(cp)
    for i, (x, y) in enumerate(cp):
        s = i / (L - 1)
        x2, y2 = cp[min(L - 1, i + 1)] if i < L - 1 else cp[i]
        x1, y1 = cp[max(0, i - 1)]
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy) + 1e-9
        nx, ny = -dy / n, dx / n
        w = maxw * (math.sin(math.pi * min(1.0, s * 1.1)) ** 0.7) + 0.004
        up.append((x + nx * w, y + ny * w))
        dn.append((x - nx * w, y - ny * w))
    c.poly(up + dn[::-1])
    return cp


def fascinator(R, G, B):
    R.poly(ellipse_poly(0.46, 0.60, 0.22, 0.085, -0.25))
    for (pts, w) in [([(0.50, 0.57), (0.60, 0.42), (0.72, 0.25), (0.80, 0.12)], 0.036),
                     ([(0.52, 0.58), (0.66, 0.48), (0.80, 0.38), (0.92, 0.33)], 0.03),
                     ([(0.48, 0.56), (0.52, 0.40), (0.58, 0.24), (0.62, 0.10)], 0.026)]:
        cp = feather(R, pts, w * 1.3)
        B.stroke(cp, 0.006)
        for i in range(2, len(cp) - 1, 3):
            x, y = cp[i]
            B.line([(x, y), (x - 0.025, y - 0.01)], 0.004, caps=False)
            B.line([(x, y), (x + 0.012, y + 0.022)], 0.004, caps=False)
        G.circle(cp[-1], w * 0.6, fill=255)
    for i in range(8):
        x = 0.24 + i * 0.03
        B.line([(x, 0.50), (x + 0.05, 0.72)], 0.004, caps=False)
        B.line([(0.24, 0.52 + i * 0.025), (0.44, 0.50 + i * 0.03)], 0.004, caps=False)
    G.circle((0.40, 0.60), 0.035, fill=255)
    for a in range(6):
        t = a * math.pi / 3
        G.circle((0.40 + 0.05 * math.cos(t), 0.60 + 0.05 * math.sin(t)), 0.012, fill=255)


def race_hat(R, G, B):
    R.ellipse((0.5, 0.62), 0.40, 0.12)
    R.poly(catmull([(0.32, 0.62), (0.34, 0.42), (0.42, 0.33), (0.58, 0.33), (0.66, 0.42), (0.68, 0.62)], closed=True, n=8))
    G.stroke(catmull([(0.33, 0.56), (0.50, 0.60), (0.67, 0.56)], closed=False, n=10), 0.045)
    for (x, y, r) in [(0.64, 0.54, 0.035), (0.68, 0.51, 0.03), (0.61, 0.50, 0.028), (0.67, 0.57, 0.025)]:
        G.circle((x, y), r, fill=255)
    B.poly(ellipse_poly(0.5, 0.62, 0.40, 0.12, 0, 60))
    B.poly(ellipse_poly(0.5, 0.62, 0.385, 0.108, 0, 60), fill=0)
    B.circle((0.645, 0.535), 0.012, fill=255)


def flute(R, G, B):
    R.poly(catmull([(0.40, 0.12), (0.60, 0.12), (0.585, 0.40), (0.525, 0.52), (0.475, 0.52), (0.415, 0.40)], closed=True, n=8))
    R.rect(0.488, 0.52, 0.512, 0.82)
    R.ellipse((0.5, 0.835), 0.12, 0.025)
    G.poly(catmull([(0.413, 0.21), (0.587, 0.21), (0.573, 0.40), (0.52, 0.505), (0.48, 0.505), (0.427, 0.40)], closed=True, n=8))
    for (x, y, r) in [(0.47, 0.30, 0.008), (0.52, 0.36, 0.007), (0.50, 0.44, 0.006), (0.55, 0.27, 0.007), (0.49, 0.25, 0.006),
                      (0.52, 0.08, 0.009), (0.47, 0.03, 0.007), (0.56, 0.02, 0.006)]:
        B.circle((x, y), r, fill=255)
    B.stroke([(0.425, 0.16), (0.435, 0.36)], 0.008)


def gel_jar(R, G, B):
    R.rect(0.30, 0.45, 0.70, 0.86, r=0.04)
    R.rect(0.27, 0.36, 0.73, 0.46, r=0.02)
    for i in range(10):
        x = 0.30 + i * 0.045
        B.line([(x, 0.375), (x, 0.445)], 0.006, caps=False)
    G.rect(0.33, 0.54, 0.67, 0.77)
    blob = [(0.40, 0.36), (0.37, 0.27), (0.44, 0.17), (0.57, 0.14), (0.66, 0.19), (0.62, 0.23), (0.54, 0.24), (0.50, 0.30), (0.58, 0.36)]
    G.poly(catmull(blob, closed=True, n=10))
    from PIL import ImageFont
    f = ImageFont.truetype(F["anton"], int(0.07 * B.N))
    for txt, y in (("IRON AGE", 0.565), ("HAIR GEL", 0.655)):
        tw = B.d.textlength(txt, font=f)
        B.d.text((0.5 * B.N - tw / 2, y * B.N), txt, font=f, fill=255)


def rgb_atlas(icons, cols=4, rows=2):
    A = Image.new("RGB", (CELL * cols, CELL * rows), (0, 0, 0))
    for i, fn in enumerate(icons):
        R, G, B = Canvas(CELL), Canvas(CELL), Canvas(CELL)
        fn(R, G, B)
        im = Image.merge("RGB", (R.final(), G.final(), B.final()))
        A.paste(im, ((i % cols) * CELL, (i // cols) * CELL))
    return A


WORDS2 = [
    ("TÁ SÉ 200 BPM", "archivo", 0.02),
    ("GABBA GAEILGE", "anton", 0.06),
    ("MAISON MORRÍGAN", "cardo", 0.20),
    ("SILAGE & SEQUINS", "thin", 0.22),
    ("LADIES' DAY AT NEWGRANGE", "cardo_i", 0.02),
    ("HIACE HAUTE COUTURE", "black", 0.03),
    ("SALMON OF KNOWLEDGE EYEWEAR", "medium", 0.12),
    ("IRON AGE HAIR GEL", "cardo", 0.18),
    ("NOW WITH PINE RESIN", "thin", 0.20),
    ("EST. 300 BC", "cardo", 0.35),
    ("MAISON PÚCA", "cardo", 0.25),
    ("HEATHER & HARDCORE", "anton", 0.06),
    ("THE TURF ACCOUNTANT", "cardo", 0.12),
    ("WELLIES ROYALE", "chorus", 0.0),
    ("BREAKBEAT BROGUE", "archivo", 0.02),
    ("PEAT MOSS PARIS", "thin", 0.30),
]


def words2_atlas():
    cw, ch = 1024, 256
    A = Image.new("L", (cw * 2, ch * 8), 0)
    for i, (txt, font, tr) in enumerate(WORDS2):
        im = tracked_text(int(cw * 0.90 * SS), int(ch * 0.62 * SS), txt, F[font], tracking=tr)
        im = im.resize((int(cw * 0.90), int(ch * 0.62)), Image.LANCZOS)
        cell = Image.new("L", (cw, ch), 0)
        cell.paste(im, (int(cw * 0.05), int(ch * 0.19)))
        A.paste(cell, ((i % 2) * cw, (i // 2) * ch))
    return A


def main():
    beasts = rgb_atlas([raven, hare, stag, salmon, swan, toadstool, sheep, owl])
    rural = rgb_atlas([van, tractor, silage_bag, wellies, fascinator, race_hat, flute, gel_jar])
    words = words2_atlas()
    out = {"bc_beasts": beasts, "bc_rural": rural, "bc_words2": words}
    flipdir = os.path.join(OUT, "..", "textures_flipped")
    os.makedirs(flipdir, exist_ok=True)
    for name, im in out.items():
        im.save(os.path.join(OUT, name + ".png"), optimize=True)
        im.transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(flipdir, name + ".png"), optimize=True)
    print("ok")


if __name__ == "__main__":
    main()
