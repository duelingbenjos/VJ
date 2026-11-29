"""Draw the 'Bog Couture' texture set: all original artwork, white-on-black masks (tinted in shaders)."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# dev tree: ../pack; release zip: "../Bog Couture"
OUT = os.path.join(next((p for p in (os.path.join(_ROOT, "pack"), os.path.join(_ROOT, "Bog Couture")) if os.path.isdir(p)),
                        os.path.join(_ROOT, "pack")), "textures")
SS = 2  # supersampling
F = {
    "anton": "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",
    "archivo": "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf",
    "cardo": "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf",
    "cardo_i": "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Italic.ttf",
    "thin": "/usr/share/fonts/opentype/inter/Inter-Thin.otf",
    "black": "/usr/share/fonts/opentype/inter/Inter-Black.otf",
    "medium": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
    "bask": "/usr/share/fonts/truetype/baskerville/GFSBaskerville.otf",
    "chorus": "/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrechorus-mediumitalic.otf",
}


# ------------------------------------------------------------------ helpers

class Canvas:
    """Draw in normalised 0..1 coords (y down) on a supersampled L-mode canvas."""

    def __init__(self, size):
        self.size = size
        self.N = size * SS
        self.im = Image.new("L", (self.N, self.N), 0)
        self.d = ImageDraw.Draw(self.im)

    def P(self, pts):
        return [(x * self.N, y * self.N) for x, y in pts]

    def poly(self, pts, fill=255):
        self.d.polygon(self.P(pts), fill=fill)

    def line(self, pts, w, fill=255, caps=True):
        pp = self.P(pts)
        ww = max(1, int(w * self.N))
        self.d.line(pp, fill=fill, width=ww, joint="curve")
        if caps:
            r = ww / 2.0
            for (x, y) in (pp[0], pp[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def stroke(self, pts, w, fill=255):
        """Smooth thick curve: stamp discs along the resampled polyline."""
        pp = self.P(pts)
        r = w * self.N / 2.0
        step = max(1.0, r / 5.0)
        for (x0, y0), (x1, y1) in zip(pp[:-1], pp[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            for k in range(n + 1):
                x = x0 + (x1 - x0) * k / n
                y = y0 + (y1 - y0) * k / n
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def circle(self, c, r, fill=None, outline=None, w=0.0):
        x, y = c[0] * self.N, c[1] * self.N
        rr = r * self.N
        if fill is not None:
            self.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=fill)
        if outline is not None:
            self.d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=outline, width=max(1, int(w * self.N)))

    def ellipse(self, c, rx, ry, fill=255):
        x, y = c[0] * self.N, c[1] * self.N
        self.d.ellipse([x - rx * self.N, y - ry * self.N, x + rx * self.N, y + ry * self.N], fill=fill)

    def rect(self, x0, y0, x1, y1, fill=255, r=0.0):
        if r > 0:
            self.d.rounded_rectangle([x0 * self.N, y0 * self.N, x1 * self.N, y1 * self.N], radius=r * self.N, fill=fill)
        else:
            self.d.rectangle([x0 * self.N, y0 * self.N, x1 * self.N, y1 * self.N], fill=fill)

    def arr(self):
        return np.asarray(self.im, dtype=np.float32) / 255.0

    def set_arr(self, a):
        self.im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        self.d = ImageDraw.Draw(self.im)

    def final(self):
        return self.im.resize((self.size, self.size), Image.LANCZOS)


def catmull(pts, closed=True, n=14):
    out = []
    P = list(pts)
    L = len(P)
    rng = range(L) if closed else range(L - 1)
    for i in rng:
        p0 = P[(i - 1) % L] if closed or i > 0 else P[0]
        p1 = P[i]
        p2 = P[(i + 1) % L]
        p3 = P[(i + 2) % L] if closed or i + 2 < L else P[-1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(P[-1])
    return out


def taper(p0, p1, r0, r1, n=12):
    """Polygon hull of two circles (tapered capsule)."""
    (x0, y0), (x1, y1) = p0, p1
    a = math.atan2(y1 - y0, x1 - x0)
    pts = []
    for k in range(n + 1):
        t = a + math.pi / 2 + math.pi * k / n
        pts.append((x0 + r0 * math.cos(t), y0 + r0 * math.sin(t)))
    for k in range(n + 1):
        t = a - math.pi / 2 + math.pi * k / n
        pts.append((x1 + r1 * math.cos(t), y1 + r1 * math.sin(t)))
    return pts


def plait(N, d, wfrac=0.50, gap=0.17, groove=False, wobble=0.16):
    """Endless over/under Celtic interlace, tileable when N is a multiple of d."""
    y, x = np.mgrid[0:N, 0:N].astype(np.float64) + 0.5
    s2 = math.sqrt(2.0)
    a0, b0 = x + y, x - y
    # undulate each strand family along its own length (periodic -> still tiles)
    a = a0 + wobble * d * np.sin(np.pi * b0 / d)
    b = b0 + wobble * d * np.sin(np.pi * a0 / d)
    ka, kb = np.round(a / d), np.round(b / d)
    da, db = np.abs(a - ka * d) / s2, np.abs(b - kb * d) / s2
    half = d / (2 * s2)
    w, g = wfrac * half, gap * half
    topA = (np.mod(ka + kb, 2) == 0)
    dT = np.where(topA, da, db)
    dU = np.where(topA, db, da)

    def shade(dd):
        v = 1.0 - 0.35 * (dd / w) ** 2
        v = np.where(dd > w * 0.80, 0.55, v)  # darker rim = outlined ribbon
        if groove:
            v = np.where(dd < w * 0.13, v * 0.35, v)
        return v
    out = np.where(dT < w, shade(dT), np.where(dT < w + g, 0.0, np.where(dU < w, shade(dU), 0.0)))
    return out


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, name + ".png"), optimize=True)


# ------------------------------------------------------------------ Celtic / pagan icons

def icon_triskele(c):
    C0 = (0.5, 0.5)
    for k in range(3):
        th = math.radians(-90 + 120 * k)
        ck = (C0[0] + 0.19 * math.cos(th), C0[1] + 0.19 * math.sin(th))
        pts = []
        n = 220
        turns = 1.85
        for i in range(n + 1):
            s = i / n
            r = 0.19 * (1 - s) ** 1.05 + 0.012
            ph = th + math.pi + s * turns * 2 * math.pi
            pts.append((ck[0] + r * math.cos(ph), ck[1] + r * math.sin(ph)))
        c.stroke(pts, 0.052)
    c.circle(C0, 0.035, fill=255)
    c.circle(C0, 0.455, outline=255, w=0.022)


def icon_triquetra(c):
    C0 = (0.5, 0.53)
    R = 0.30
    L = R * math.sqrt(3)
    w = 0.034
    for k in range(3):
        th = math.radians(-90 + 120 * k)
        u = (math.cos(th), math.sin(th))
        nrm = (-u[1], u[0])
        tip0 = C0
        tip1 = (C0[0] + L * u[0] * 0.92, C0[1] + L * u[1] * 0.92)
        M = ((tip0[0] + tip1[0]) / 2, (tip0[1] + tip1[1]) / 2)
        half = math.dist(tip0, tip1) / 2
        rr = 0.62 * L * 0.92 / 1.0
        off = math.sqrt(max(rr * rr - half * half, 0))
        for sgn in (1, -1):
            cc = (M[0] + sgn * off * nrm[0], M[1] + sgn * off * nrm[1])
            a0 = math.atan2(tip0[1] - cc[1], tip0[0] - cc[0])
            a1 = math.atan2(tip1[1] - cc[1], tip1[0] - cc[0])
            # choose the arc on the far side from centre cc
            da = (a1 - a0) % (2 * math.pi)
            if da > math.pi:
                da -= 2 * math.pi
            pts = [(cc[0] + rr * math.cos(a0 + da * t / 60), cc[1] + rr * math.sin(a0 + da * t / 60)) for t in range(61)]
            c.stroke(pts, w)
    c.circle(C0, 0.205, outline=255, w=w * 0.8)


def icon_high_cross(c, plait_arr):
    m = Canvas(c.size)
    m.poly([(0.455, 0.06), (0.545, 0.06), (0.56, 0.12), (0.575, 0.86), (0.425, 0.86), (0.44, 0.12)])
    m.poly([(0.19, 0.285), (0.24, 0.30), (0.76, 0.30), (0.81, 0.285), (0.81, 0.415), (0.76, 0.40), (0.24, 0.40), (0.19, 0.415)])
    m.circle((0.5, 0.35), 0.20, fill=255)
    m.circle((0.5, 0.35), 0.155, fill=0)
    m.poly([(0.455, 0.06), (0.545, 0.06), (0.56, 0.12), (0.575, 0.86), (0.425, 0.86), (0.44, 0.12)])
    m.poly([(0.24, 0.30), (0.76, 0.30), (0.76, 0.40), (0.24, 0.40)])
    m.poly([(0.36, 0.95), (0.64, 0.95), (0.61, 0.85), (0.39, 0.85)])
    mask = m.arr()
    pa = plait_arr
    detail = 0.62 + 0.38 * pa
    a = mask * detail
    # central boss
    cc = Canvas(c.size)
    cc.circle((0.5, 0.35), 0.05, fill=255)
    boss = cc.arr()
    cc2 = Canvas(c.size)
    cc2.circle((0.5, 0.35), 0.062, fill=255)
    ring = cc2.arr() - boss
    a = np.where(ring > 0.5, 0.15, a)
    a = np.where(boss > 0.5, 1.0, a)
    c.set_arr(a)


def icon_flower_of_life(c):
    r = 0.12
    C0 = (0.5, 0.5)
    pts = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            x = (i + j / 2.0) * r
            y = j * math.sqrt(3) / 2 * r
            if math.hypot(x, y) <= 2 * r + 1e-6:
                pts.append((C0[0] + x, C0[1] + y))
    for p in pts:
        c.circle(p, r, outline=255, w=0.011)
    c.circle(C0, 3 * r, outline=255, w=0.016)
    c.circle(C0, 3 * r + 0.03, outline=255, w=0.008)


def icon_tree_of_life(c):
    lines = []

    def branch(x, y, ang, ln, wd, depth, sgn):
        if depth == 0:
            return
        x2 = x + ln * math.cos(ang)
        y2 = y + ln * math.sin(ang)
        lines.append(((x, y), (x2, y2), wd))
        spread = 0.50 + 0.08 * (depth % 2)
        branch(x2, y2, ang - spread, ln * 0.76, wd * 0.72, depth - 1, sgn)
        branch(x2, y2, ang + spread, ln * 0.76, wd * 0.72, depth - 1, sgn)
    base = (0.5, 0.6)
    lines.append(((0.5, 0.66), (0.5, 0.44), 0.06))
    branch(0.5, 0.44, -math.pi / 2 - 0.35, 0.11, 0.036, 7, 1)
    branch(0.5, 0.44, -math.pi / 2 + 0.35, 0.11, 0.036, 7, 1)
    branch(0.5, 0.66, math.pi / 2 - 0.45, 0.08, 0.03, 6, -1)
    branch(0.5, 0.66, math.pi / 2 + 0.45, 0.08, 0.03, 6, -1)
    for (p0, p1, wd) in lines:
        c.stroke([p0, p1], wd)
    a = c.arr()
    yy, xx = np.mgrid[0:c.N, 0:c.N] / c.N
    rr = np.hypot(xx - 0.5, yy - 0.53)
    a = np.where(rr < 0.40, a, 0.0)
    a = np.maximum(a, ((rr > 0.405) & (rr < 0.435)).astype(np.float32))
    c.set_arr(a)


def icon_brigid(c):
    lo, hi = 0.40, 0.60
    # arms: bundles of rushes with ties
    for o in ("r", "l", "u", "d"):
        if o in "rl":
            x0, x1 = (hi, 0.96) if o == "r" else (0.04, lo)
            c.rect(x0, lo + 0.01, x1, hi - 0.01, fill=235)
            for k in (1, 2, 3):
                yy = lo + 0.01 + (hi - lo - 0.02) * k / 4
                c.line([(x0, yy), (x1, yy)], 0.005, fill=110, caps=False)
            tx = x1 - 0.07 if o == "r" else x0 + 0.07
            c.rect(tx - 0.02, lo - 0.005, tx + 0.02, hi + 0.005, fill=255)
            c.line([(tx - 0.02, lo), (tx - 0.02, hi)], 0.005, fill=0, caps=False)
            c.line([(tx + 0.02, lo), (tx + 0.02, hi)], 0.005, fill=0, caps=False)
        else:
            y0, y1 = (0.04, lo) if o == "u" else (hi, 0.96)
            c.rect(lo + 0.01, y0, hi - 0.01, y1, fill=235)
            for k in (1, 2, 3):
                xx = lo + 0.01 + (hi - lo - 0.02) * k / 4
                c.line([(xx, y0), (xx, y1)], 0.005, fill=110, caps=False)
            ty = y0 + 0.07 if o == "u" else y1 - 0.07
            c.rect(lo - 0.005, ty - 0.02, hi + 0.005, ty + 0.02, fill=255)
            c.line([(lo, ty - 0.02), (hi, ty - 0.02)], 0.005, fill=0, caps=False)
            c.line([(lo, ty + 0.02), (hi, ty + 0.02)], 0.005, fill=0, caps=False)
    # woven centre: 2x2 blocks alternating strand direction
    m = (lo + hi) / 2
    blocks = [(lo, lo, m, m, "h"), (m, lo, hi, m, "v"), (lo, m, m, hi, "v"), (m, m, hi, hi, "h")]
    for (x0, y0, x1, y1, d) in blocks:
        c.rect(x0, y0, x1, y1, fill=0)
        c.rect(x0 + 0.006, y0 + 0.006, x1 - 0.006, y1 - 0.006, fill=245)
        for k in (1, 2):
            if d == "h":
                yy = y0 + (y1 - y0) * k / 3
                c.line([(x0 + 0.006, yy), (x1 - 0.006, yy)], 0.005, fill=110, caps=False)
            else:
                xx = x0 + (x1 - x0) * k / 3
                c.line([(xx, y0 + 0.006), (xx, y1 - 0.006)], 0.005, fill=110, caps=False)


def icon_medallion(c, N):
    pa = plait(N * SS, N * SS / 8.0)
    yy, xx = np.mgrid[0:N * SS, 0:N * SS] / (N * SS)
    rr = np.hypot(xx - 0.5, yy - 0.5)
    a = np.where(rr < 0.39, pa, 0.0)
    ring = ((rr > 0.405) & (rr < 0.45)).astype(np.float32) * (1.0 - 0.5 * ((rr - 0.4275) / 0.0225) ** 2)
    a = np.maximum(a, ring)
    c.set_arr(a)


def icon_stones(c):
    # ground
    c.poly([(0.0, 0.80), (0.2, 0.78), (0.5, 0.76), (0.8, 0.78), (1.0, 0.80), (1.0, 0.86), (0.0, 0.86)])
    stones = [
        [(0.06, 0.80), (0.07, 0.52), (0.10, 0.47), (0.14, 0.50), (0.15, 0.80)],
        [(0.19, 0.79), (0.20, 0.40), (0.24, 0.35), (0.28, 0.40), (0.29, 0.79)],
        [(0.71, 0.79), (0.72, 0.42), (0.765, 0.37), (0.80, 0.43), (0.81, 0.79)],
        [(0.86, 0.80), (0.87, 0.56), (0.90, 0.52), (0.93, 0.55), (0.94, 0.80)],
        # dolmen uprights
        [(0.38, 0.77), (0.385, 0.50), (0.43, 0.49), (0.44, 0.77)],
        [(0.56, 0.77), (0.565, 0.51), (0.61, 0.50), (0.62, 0.77)],
        # capstone
        [(0.33, 0.50), (0.40, 0.43), (0.60, 0.42), (0.69, 0.47), (0.66, 0.52), (0.36, 0.53)],
    ]
    for s in stones:
        c.poly(catmull(s, closed=True, n=6))
    # moon
    c.circle((0.82, 0.17), 0.07, fill=255)
    c.circle((0.85, 0.15), 0.065, fill=0)


# ------------------------------------------------------------------ fashion icons

def icon_stiletto(c):
    upper = [(0.17, 0.33), (0.14, 0.42), (0.155, 0.50), (0.25, 0.53), (0.40, 0.60), (0.55, 0.70), (0.68, 0.76),
             (0.86, 0.785), (0.94, 0.765), (0.955, 0.71), (0.87, 0.65), (0.71, 0.60), (0.585, 0.565), (0.45, 0.53),
             (0.30, 0.42), (0.20, 0.335)]
    c.poly(catmull(upper, closed=True, n=12))
    c.poly([(0.15, 0.47), (0.225, 0.505), (0.208, 0.86), (0.186, 0.86)])
    # inner lining
    inner = [(0.195, 0.355), (0.30, 0.44), (0.44, 0.525), (0.56, 0.565), (0.50, 0.57), (0.34, 0.50), (0.21, 0.42)]
    c.poly(catmull(inner, closed=True, n=10), fill=70)
    # sole line
    sole = [(0.25, 0.535), (0.40, 0.605), (0.55, 0.705), (0.68, 0.765), (0.86, 0.79)]
    c.line(catmull(sole, closed=False, n=10), 0.008, fill=120)


def icon_handbag(c):
    # handle
    a = Canvas(c.size)
    a.circle((0.5, 0.42), 0.20, fill=255)
    a.circle((0.5, 0.42), 0.165, fill=0)
    a.rect(0.0, 0.42, 1.0, 1.0, fill=0)
    c.set_arr(np.maximum(c.arr(), a.arr()))
    body = [(0.27, 0.40), (0.73, 0.40), (0.80, 0.55), (0.83, 0.84), (0.80, 0.88), (0.20, 0.88), (0.17, 0.84), (0.20, 0.55)]
    c.poly(catmull(body, closed=True, n=8), fill=255)
    flap = [(0.205, 0.53), (0.21, 0.56), (0.38, 0.64), (0.5, 0.66), (0.62, 0.64), (0.79, 0.56), (0.795, 0.53)]
    c.line(catmull(flap, closed=False, n=10)[10:-10], 0.009, fill=60)
    c.rect(0.46, 0.62, 0.54, 0.70, fill=60, r=0.01)
    c.rect(0.475, 0.635, 0.525, 0.685, fill=255, r=0.006)
    # stitching
    for i in range(14):
        x = 0.22 + i * 0.043
        c.line([(x, 0.845), (x + 0.02, 0.845)], 0.005, fill=110, caps=False)


def icon_car(c):
    body = [(0.05, 0.665), (0.05, 0.575), (0.12, 0.53), (0.22, 0.50), (0.35, 0.405), (0.47, 0.37), (0.56, 0.375),
            (0.66, 0.465), (0.80, 0.50), (0.92, 0.535), (0.965, 0.59), (0.955, 0.66)]
    c.poly(catmull(body, closed=True, n=10))
    win = [(0.355, 0.43), (0.465, 0.395), (0.55, 0.40), (0.625, 0.475), (0.37, 0.48)]
    c.poly(catmull(win, closed=True, n=6), fill=0)
    c.line([(0.49, 0.39), (0.495, 0.485)], 0.012, fill=255, caps=False)
    c.line(catmull([(0.12, 0.57), (0.40, 0.55), (0.70, 0.55), (0.93, 0.57)], closed=False, n=10), 0.006, fill=90)
    for wx in (0.24, 0.79):
        c.circle((wx, 0.665), 0.10, fill=0)
        c.circle((wx, 0.665), 0.078, fill=255)
        c.circle((wx, 0.665), 0.05, fill=40)
        for k in range(5):
            a = k * 2 * math.pi / 5
            c.line([(wx, 0.665), (wx + 0.045 * math.cos(a), 0.665 + 0.045 * math.sin(a))], 0.012, fill=230, caps=False)
        c.circle((wx, 0.665), 0.012, fill=255)
    c.ellipse((0.93, 0.565), 0.022, 0.01, fill=60)


def icon_model(c, mirror=False):
    def X(x):
        return 1.0 - x if mirror else x

    def pts(lst):
        return [(X(x), y) for x, y in lst]
    # hair + head
    c.ellipse((X(0.5), 0.105), 0.048, 0.055)
    c.poly(pts([(0.455, 0.10), (0.545, 0.10), (0.555, 0.185), (0.445, 0.185)]))
    c.rect(X(0.49) if not mirror else X(0.51), 0.15, X(0.51) if not mirror else X(0.49), 0.205)
    # dress
    dress = [(0.425, 0.205), (0.575, 0.205), (0.565, 0.27), (0.548, 0.36), (0.572, 0.45), (0.62, 0.60),
             (0.40, 0.59), (0.432, 0.45), (0.452, 0.36), (0.435, 0.27)]
    c.poly(catmull(pts(dress), closed=True, n=8))
    # waist belt
    c.line(pts([(0.452, 0.36), (0.548, 0.36)]), 0.009, fill=60, caps=False)
    # arms
    c.poly(taper((X(0.43), 0.215), (X(0.405), 0.36), 0.019, 0.014))
    c.poly(taper((X(0.405), 0.36), (X(0.42), 0.475), 0.014, 0.011))
    c.poly(taper((X(0.57), 0.215), (X(0.60), 0.345), 0.019, 0.014))
    c.poly(taper((X(0.60), 0.345), (X(0.64), 0.445), 0.014, 0.011))
    # tiny handbag
    c.poly(pts([(0.615, 0.455), (0.675, 0.455), (0.685, 0.51), (0.605, 0.51)]))
    c.circle((X(0.645), 0.455), 0.022, outline=255, w=0.006)
    # legs: front leg crossing to centre, back leg behind
    c.poly(taper((X(0.53), 0.585), (X(0.515), 0.75), 0.028, 0.017))
    c.poly(taper((X(0.515), 0.75), (X(0.505), 0.905), 0.017, 0.010))
    c.poly(taper((X(0.47), 0.585), (X(0.49), 0.74), 0.026, 0.016))
    c.poly(taper((X(0.49), 0.74), (X(0.52), 0.875), 0.016, 0.009))
    # heels
    c.poly(pts([(0.495, 0.90), (0.52, 0.90), (0.512, 0.955), (0.498, 0.955)]))
    c.poly(pts([(0.512, 0.87), (0.535, 0.875), (0.53, 0.925), (0.518, 0.925)]))


def icon_lipstick(c):
    c.rect(0.37, 0.56, 0.63, 0.93, fill=255, r=0.02)
    c.rect(0.37, 0.70, 0.63, 0.72, fill=90)
    c.rect(0.385, 0.50, 0.615, 0.56, fill=170)
    c.rect(0.405, 0.37, 0.595, 0.50, fill=230)
    c.poly(catmull([(0.415, 0.37), (0.415, 0.23), (0.47, 0.17), (0.585, 0.12), (0.585, 0.37)], closed=True, n=6), fill=255)
    c.line([(0.45, 0.33), (0.45, 0.22)], 0.01, fill=150)


def icon_perfume(c):
    c.rect(0.25, 0.40, 0.75, 0.90, fill=255, r=0.06)
    c.rect(0.30, 0.45, 0.70, 0.85, fill=200, r=0.04)
    c.rect(0.33, 0.58, 0.67, 0.72, fill=255, r=0.01)
    c.line([(0.28, 0.43), (0.33, 0.48)], 0.008, fill=90)
    c.line([(0.72, 0.43), (0.67, 0.48)], 0.008, fill=90)
    c.line([(0.28, 0.87), (0.33, 0.82)], 0.008, fill=90)
    c.line([(0.72, 0.87), (0.67, 0.82)], 0.008, fill=90)
    c.rect(0.44, 0.33, 0.56, 0.41, fill=200)
    c.poly([(0.38, 0.33), (0.40, 0.14), (0.60, 0.14), (0.62, 0.33)], fill=255)
    c.poly([(0.42, 0.30), (0.435, 0.17), (0.565, 0.17), (0.58, 0.30)], fill=180)
    f = ImageFont.truetype(F["cardo"], int(0.052 * c.N))
    txt = ""  # was EAU DE PEAT (cut in the 29 Nov on-screen text audit; the pack's bc_fashion cell is a photo now)
    tw = c.d.textlength(txt, font=f)
    c.d.text((0.5 * c.N - tw / 2, 0.615 * c.N), txt, font=f, fill=0)


def icon_sunglasses(c):
    lens = [(0.08, 0.40), (0.22, 0.38), (0.40, 0.42), (0.44, 0.50), (0.40, 0.62), (0.28, 0.66), (0.14, 0.62), (0.08, 0.52), (0.04, 0.36)]
    for mir in (False, True):
        P = [((1 - x) if mir else x, y) for x, y in lens]
        c.poly(catmull(P, closed=True, n=10), fill=255)
        Pin = [(0.5 + (x - 0.5) * 1.0, y) for x, y in P]
        cx = sum(p[0] for p in P) / len(P)
        cy = sum(p[1] for p in P) / len(P)
        inner = [(cx + (x - cx) * 0.82, cy + (y - cy) * 0.78) for x, y in P]
        c.poly(catmull(inner, closed=True, n=10), fill=110)
        hl = [(cx - 0.08, cy - 0.04), (cx - 0.03, cy - 0.065)]
        c.line(hl, 0.012, fill=230)
    c.line(catmull([(0.43, 0.46), (0.5, 0.43), (0.57, 0.46)], closed=False, n=8), 0.022)


# ------------------------------------------------------------------ assemble

def atlas(icons, cell=512, cols=4, rows=2, name="atlas"):
    A = Image.new("L", (cell * cols, cell * rows), 0)
    for i, fn in enumerate(icons):
        c = Canvas(cell)
        fn(c)
        im = c.final()
        # inset slightly to keep mip levels clean at cell borders
        A.paste(im, ((i % cols) * cell, (i // cols) * cell))
    return A


def tracked_text(draw_w, draw_h, text, font_path, tracking=0.0, fill=255):
    """Render text fitted into (draw_w x draw_h) with letter tracking; returns L image."""
    size = draw_h
    for _ in range(40):
        f = ImageFont.truetype(font_path, size)
        widths = [f.getlength(ch) for ch in text]
        total = sum(widths) + tracking * size * (len(text) - 1)
        bbox = f.getbbox(text)
        th = bbox[3] - bbox[1]
        if total <= draw_w and th <= draw_h:
            break
        size = int(size * 0.94)
    im = Image.new("L", (draw_w, draw_h), 0)
    d = ImageDraw.Draw(im)
    x = (draw_w - total) / 2
    y = (draw_h - th) / 2 - bbox[1]
    for ch, wd in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill)
        x += wd + tracking * size
    return im


# Cells 1-7, 11, 12 and 14 were reworded or cut in the on-screen text audit (29 Nov 2026). The pack's bc_words.png has
# them redrawn on the Mac by make_words.swift (its `patches`), in Mac fonts; "" leaves a cell black.
WORDS = [
    ("MAISON DU BOG", "cardo", 0.22),
    ("AUTUMN/WINTER", "thin", 0.35),
    ("MADE IN CALLAN", "anton", 0.06),
    ("", "archivo", 0.02),
    ("AUTUMN/WINTER COLLECTION", "cardo", 0.12),
    ("KILKENNY", "medium", 0.10),
    ("ALTERATIONS WHILE U WAIT", "anton", 0.08),
    ("", "chorus", 0.0),
    ("COLLECTION BRIGID", "cardo", 0.25),
    ("180 BPM IN HEELS", "archivo", 0.02),
    ("NEWGRANGE FASHION WEEK", "black", 0.04),
    ("NEW SEASON IN", "cardo_i", 0.02),
    ("", "cardo", 0.30),
    ("WINTER SOLSTICE SALE", "anton", 0.06),
    ("DRESS CODE: SMART", "thin", 0.18),
    ("AMEN BREAK & CO.", "cardo", 0.16),
]


def words_atlas():
    cw, ch = 1024, 256
    A = Image.new("L", (cw * 2, ch * 8), 0)
    for i, (txt, font, tr) in enumerate(WORDS):
        if not txt:
            continue
        im = tracked_text(int(cw * 0.90 * SS), int(ch * 0.62 * SS), txt, F[font], tracking=tr)
        im = im.resize((int(cw * 0.90), int(ch * 0.62)), Image.LANCZOS)
        cell = Image.new("L", (cw, ch), 0)
        cell.paste(im, (int(cw * 0.05), int(ch * 0.19)))
        A.paste(cell, ((i % 2) * cw, (i // 2) * ch))
    return A


def user_placeholders(knot, celtic, fashion):
    """Four 1024px 'bring your own image' slots, pre-filled with original designs (RGB)."""
    def cellof(atl, idx, cell=512):
        col, row = idx % 4, idx // 4
        return atl.crop((col * cell, row * cell, (col + 1) * cell, (row + 1) * cell)).resize((1024, 1024), Image.LANCZOS)

    def tint(im, rgb):
        a = np.asarray(im, dtype=np.float32)[:, :, None] / 255.0
        return Image.fromarray((a * np.array(rgb, dtype=np.float32)[None, None, :]).astype(np.uint8))
    outs = []
    # 1: medallion + wordmark
    base = tint(cellof(celtic, 6), (40, 150, 90))
    txt = tracked_text(900, 150, "MAISON DU BOG", F["cardo"], 0.2)
    plate = Image.new("L", (1024, 1024), 0)
    ImageDraw.Draw(plate).rectangle([40, 430, 984, 594], fill=255)
    b = Image.composite(Image.new("RGB", (1024, 1024), (0, 0, 0)), base, plate)
    t = tint(txt, (255, 230, 240))
    b.paste(t, (62, 437), txt)
    outs.append(b)
    # 2: pink stiletto in flower of life
    fol = tint(cellof(celtic, 3), (200, 170, 60))
    heel = tint(cellof(fashion, 0).resize((760, 760), Image.LANCZOS), (255, 80, 170))
    fol.paste(heel, (132, 132), cellof(fashion, 0).resize((760, 760), Image.LANCZOS))
    outs.append(fol)
    # 3: triskele, est. 3200 BC
    tri = tint(cellof(celtic, 0).resize((820, 820), Image.LANCZOS), (230, 200, 120))
    b = Image.new("RGB", (1024, 1024), (0, 0, 0))
    b.paste(tri, (102, 40), cellof(celtic, 0).resize((820, 820), Image.LANCZOS))
    t = tracked_text(800, 90, "EST. 3200 BC", F["cardo"], 0.3)
    b.paste(tint(t, (255, 255, 255)), (112, 890), t)
    outs.append(b)
    # 4: car + AUTUMN/WINTER (was HAUTE TURF; the pack's user4.png is now a photo, see ARTWORK SOURCES)
    car = cellof(fashion, 2)
    b = tint(car, (120, 255, 200))
    t = tracked_text(900, 120, "AUTUMN/WINTER", F["thin"], 0.35)
    b.paste(tint(t, (255, 255, 255)), (62, 140), t)
    outs.append(b)
    return outs


def main():
    os.makedirs(OUT, exist_ok=True)
    knot_hi = plait(1024 * SS, 1024 * SS / 8.0)
    knot = Image.fromarray((knot_hi * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
    save(knot, "bc_knot")
    plait_cell = plait(512 * SS, 512 * SS / 10.0, wfrac=0.6, groove=False)

    celtic = atlas([
        icon_triskele,
        icon_triquetra,
        lambda c: icon_high_cross(c, plait_cell),
        icon_flower_of_life,
        icon_tree_of_life,
        icon_brigid,
        lambda c: icon_medallion(c, 512),
        icon_stones,
    ])
    save(celtic, "bc_celtic")
    fashion = atlas([
        icon_stiletto,
        icon_handbag,
        icon_car,
        lambda c: icon_model(c, False),
        lambda c: icon_model(c, True),
        icon_lipstick,
        icon_perfume,
        icon_sunglasses,
    ])
    save(fashion, "bc_fashion")
    words = words_atlas()
    save(words, "bc_words")
    for i, im in enumerate(user_placeholders(knot, celtic, fashion), 1):
        save(im, "user%d" % i)
    # vertically flipped twin set (in case projectM shows images upside down)
    flipdir = os.path.join(OUT, "..", "textures_flipped")
    os.makedirs(flipdir, exist_ok=True)
    for fn in os.listdir(OUT):
        if fn.endswith(".png"):
            Image.open(os.path.join(OUT, fn)).transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(flipdir, fn), optimize=True)
    print("textures written to", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
