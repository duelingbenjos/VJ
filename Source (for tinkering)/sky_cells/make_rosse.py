"""bc_skyrosse.png: the whirlpool source's sheet, 2048 x 2914, two cells of 2048 x 1457 over the same piece of sky.

    top     Hubble's M51 (File:Messier51 sRGB.jpg, NASA and ESA 2005, public domain), the 1920 px thumbnail
    bottom  Lord Rosse's drawing of April 1845 (File:Whirlpool by lord rosse.jpg, published c. 1850, PD-Art), moved onto
            the photograph: its nucleus onto M51's nucleus and its companion onto NGC 5195's (a similarity transform: the
            two pairs of points measured as centroids, below). R = the ink (1 - the paper's brightness, levelled), G = the
            ink blurred (the smudge the melt runs from), B = the paper's own mottling (0.5 = plain). The engraving's star
            numbers (small figures beside the field stars) are painted over with the paper round them; the stars stay.

Both cells cover photo pixels x -320..2000, y -150..1501 (of the 1920 x 1332 thumbnail): the drawing reaches further left
than the photograph, so the photograph is padded with its own sky. In the cell, M51's nucleus sits at NUC, NGC 5195's at
COMP (fractions of the cell; the shader rotates about NUC).
usage: python3 -I make_rosse.py <raw folder> <out.png>"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imgio

RAW, OUT = sys.argv[1], sys.argv[2]
CW, CH = 2048, 1457
X0, X1, Y0 = -320.0, 2000.0, -150.0
S = CW / (X1 - X0)                      # cell px per photo px
# centroids (imgio.centroid: brightness for the photo, darkness for the drawing)
PN, PC = (749.58, 648.00), (1606.08, 446.00)
DN, DC = (465.57, 303.99), (870.84, 244.28)
vp = (PC[0] - PN[0], PC[1] - PN[1]); vd = (DC[0] - DN[0], DC[1] - DN[1])
scale = math.hypot(*vp) / math.hypot(*vd)
rot = math.atan2(vp[1], vp[0]) - math.atan2(vd[1], vd[0])
print("drawing -> photo: scale %.4f, turn %.2f deg" % (scale, math.degrees(rot)))
cell = lambda p: ((p[0] - X0) * S, (p[1] - Y0) * S)
print("NUC (%.4f, %.4f)  COMP (%.4f, %.4f)" % (cell(PN)[0] / CW, cell(PN)[1] / CH, cell(PC)[0] / CW, cell(PC)[1] / CH))

ph, pw, phh = imgio.read(os.path.join(RAW, "hubble_m51.jpg"))
dr, dw, dh = imgio.read(os.path.join(RAW, "rosse_whirlpool.jpg"))

# ---- the drawing: paint out the star numbers (boxes in the 960 px thumbnail), with the mean of the ring round each box
PAINT = [(392, 51, 403, 62), (443, 51, 454, 62), (444, 153, 453, 165), (131, 292, 141, 304), (301, 294, 312, 309),
         (74, 338, 84, 352), (468, 308, 478, 320), (216, 410, 228, 425), (242, 454, 252, 469), (441, 421, 455, 433),
         (455, 590, 468, 606), (610, 507, 626, 521), (478, 648, 496, 662)]
for x0, y0, x1, y1 in PAINT:
    ring = []
    for y in range(y0 - 3, y1 + 3):
        for x in range(x0 - 3, x1 + 3):
            if (x < x0 or x >= x1 or y < y0 or y >= y1) and 0 <= x < dw and 0 <= y < dh:
                ring.append(imgio.lum(dr, (y * dw + x) * 3))
    ring.sort()
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = ring[(x * 7 + y * 13) % len(ring)]          # the ring's own grain, shuffled
            i = (y * dw + x) * 3
            dr[i] = dr[i + 1] = dr[i + 2] = int(v * 255)
# the scan's paper is not quite white: level it (paper at its 92nd percentile brightness -> ink 0)
lums = sorted(imgio.lum(dr, i) for i in range(0, len(dr), 3 * 37))
paper = lums[int(len(lums) * 0.92)]
print("paper level", paper)


def bil(buf, w, h, x, y, ch):
    if x < 0 or y < 0 or x > w - 1 or y > h - 1:
        return None
    x0, y0 = int(x), int(y)
    x1, y1 = min(x0 + 1, w - 1), min(y0 + 1, h - 1)
    fx, fy = x - x0, y - y0
    a = buf[(y0 * w + x0) * 3 + ch]; b = buf[(y0 * w + x1) * 3 + ch]
    c = buf[(y1 * w + x0) * 3 + ch]; d = buf[(y1 * w + x1) * 3 + ch]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


out = bytearray(CW * CH * 2 * 3)
cr, sr = math.cos(-rot), math.sin(-rot)
# the photo's sky round its edge (for the padding): the median of its border
border = sorted((ph[i], ph[i + 1], ph[i + 2]) for i in range(0, pw * 3, 3 * 7))
sky = border[len(border) // 2]
print("photo sky", sky)
ink = [0.0] * (CW * CH)
for y in range(CH):
    py = Y0 + y / S
    for x in range(CW):
        px = X0 + x / S
        o = (y * CW + x) * 3
        # photo
        if 0 <= px <= pw - 1 and 0 <= py <= phh - 1:
            e = min(px, pw - 1 - px, py, phh - 1 - py)
            t = min(1.0, e / 40.0)
            for ch in range(3):
                out[o + ch] = int(round(bil(ph, pw, phh, px, py, ch) * t + sky[ch] * (1 - t)))
        else:
            out[o:o + 3] = bytes(sky)
        # drawing: photo px -> drawing px
        dx, dy = (px - PN[0]) / scale, (py - PN[1]) / scale
        qx, qy = DN[0] + dx * cr - dy * sr, DN[1] + dx * sr + dy * cr
        v = bil(dr, dw, dh, qx, qy, 1)
        if v is not None:
            e = min(qx, dw - 1 - qx, qy, dh - 1 - qy)
            k = max(0.0, min(1.0, (paper - v / 255.0) / paper))
            k = k ** 0.85 * min(1.0, e / 12.0)
            ink[y * CW + x] = k
# blurred ink (a box blur three times, radius 9) for the melt
def blur(a, w, h, r):
    b = [0.0] * len(a)
    for y in range(h):
        row = a[y * w:(y + 1) * w]
        acc = sum(row[0:r]) ; n = r
        for x in range(w):
            if x + r < w:
                acc += row[x + r]; n += 1
            if x - r - 1 >= 0:
                acc -= row[x - r - 1]; n -= 1
            b[y * w + x] = acc / n
    c = [0.0] * len(a)
    for x in range(w):
        acc = 0.0; n = 0
        for y in range(min(r, h)):
            acc += b[y * w + x]; n += 1
        for y in range(h):
            if y + r < h:
                acc += b[(y + r) * w + x]; n += 1
            if y - r - 1 >= 0:
                acc -= b[(y - r - 1) * w + x]; n -= 1
            c[y * w + x] = acc / n
    return c
bl = ink
for _ in range(3):
    bl = blur(bl, CW, CH, 9)
# paper mottling: very low-frequency variation of the scan's own paper is too faint; use a gentle mottle from the blur
# of the ink's complement far from the drawing (kept simple: plain 0.5 plus a slow ripple of the blurred ink)
base = CW * CH * 3
for i in range(CW * CH):
    o = base + i * 3
    out[o] = int(round(min(1.0, ink[i]) * 255))
    out[o + 1] = int(round(min(1.0, bl[i] * 1.6) * 255))
    out[o + 2] = 128
imgio.write(OUT, out, CW, CH * 2)
print("wrote", OUT)
