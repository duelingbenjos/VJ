"""The constellations source's design: nine figures on the real sky over the Brown Mountain at midnight going into
24 Dec 2026 (sky.py). Each: its stars (BSC5 HR numbers), the lines in the order they draw, the view the camera holds
(centre az/alt, roll, horizontal field), the figure (a traced real image) and how it is laid on the sky (two anchor pairs:
a point of the figure -> a star or the midpoint of two stars; mirror flips the figure first), its colour.
python3 design.py [name ...]   writes ../charts/fit_<name>.png: the view, the stars, the lines and the figure on them."""
import json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sky, figtrace
from region import basis, project

SRCD = os.path.abspath(os.path.join(HERE, ".."))                       # "Source (for tinkering)" of this pack
TEX = os.path.join(os.path.dirname(SRCD), "Bog Couture", "textures")
RAW = os.path.join(HERE, "..", "raw")
FIG = os.path.join(HERE, "..", "fig")

# ---- the plough, traced by hand on the 100 px grid over File:Moldboard Plow Used on Farm Near the Meramec River.jpg (1920 x 1280)
def _circle(cx, cy, r, n=28):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
PLOUGH = [
    [(38, 362), (95, 320), (160, 306), (220, 322), (290, 372), (370, 430), (450, 492), (530, 556), (610, 622), (680, 690), (730, 742)],
    [(225, 472), (258, 448), (300, 428), (332, 428)],
    [(640, 612), (760, 592), (900, 578), (1010, 572), (1100, 582), (1200, 605), (1300, 640), (1400, 680), (1500, 716), (1600, 740), (1700, 752), (1790, 748)],
    [(650, 662), (800, 640), (950, 625), (1080, 630), (1200, 660), (1300, 700), (1420, 745), (1550, 778), (1700, 782), (1790, 780)],
    [(655, 790), (700, 762), (770, 745), (850, 742), (930, 756), (990, 795), (1040, 855), (1100, 925), (1170, 978), (1260, 1012),
     (1340, 1026), (1390, 1030), (1320, 1042), (1180, 1052), (1040, 1057), (930, 1047), (840, 1010), (760, 950), (700, 880), (668, 830), (655, 790)],
    [(930, 680), (930, 758)], [(968, 680), (968, 758)],
    _circle(1335, 880, 105),
    [(1335, 880), (1390, 855), (1445, 820), (1470, 790), (1462, 750), (1445, 715)],
    [(400, 488), (600, 523), (832, 556)],
    [(1790, 735), (1850, 745), (1895, 775), (1872, 802), (1840, 790)],
]

# ---- the queen of the Cloisters cards (bc_courts.jpg, the Metropolitan Museum's 15th-century cards, CC0), traced by hand
# on a 20 px grid over her card (crop x 560, y 20 of the sheet): the outline, then the crown, face, necklace, belt, the
# girdle chain and the ermine border
QUEEN = [
    [(165, 88), (150, 100), (137, 135), (128, 185), (135, 215), (130, 245), (112, 270), (95, 305), (72, 328), (62, 360), (78, 392),
     (108, 402), (122, 395), (118, 450), (104, 540), (96, 640), (92, 740), (86, 840), (80, 905), (140, 922), (205, 935), (265, 930),
     (330, 915), (398, 900), (372, 820), (345, 755), (328, 660), (310, 560), (292, 480), (300, 455), (330, 456), (355, 442), (342, 402),
     (310, 340), (296, 290), (308, 250), (302, 190), (286, 130), (266, 92), (165, 88)],
    [(165, 88), (176, 22), (205, 48), (234, 4), (256, 46), (293, 38), (262, 92)],
    [(178, 112), (160, 125), (152, 150), (155, 175), (168, 192), (186, 190)],
    [(170, 215), (205, 236), (240, 215)],
    [(120, 450), (175, 462), (230, 465), (282, 458)],
    [(180, 462), (178, 560), (176, 680), (178, 770)],
    [(98, 745), (180, 752), (260, 746), (333, 735)],
]


# ---- the barn owl's face (bc_trace2.png's face cell, from File:Barn owl 2550068.jpg, CC0), traced by hand on a 20 px grid
# (coordinates in the cell at twice its size; the sheet is cell / 2 + (512, 1024)): the heart-shaped facial disc, the eyes,
# the ridge down the middle and the beak
def _ring(cx, cy, r, n=14):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
OWL = [
    [(575, 215), (540, 260), (528, 330), (535, 420), (548, 490), (580, 550), (630, 590), (700, 610), (760, 625), (830, 620), (900, 590),
     (945, 530), (968, 450), (972, 360), (960, 290), (935, 245), (890, 225), (840, 232), (795, 245), (765, 238), (720, 215), (660, 205), (575, 215)],
    _ring(660, 365, 30), _ring(850, 380, 28),
    [(765, 248), (764, 330), (763, 440)],
    [(742, 470), (762, 560), (786, 470)],
]


# ---- a hurley on the grass in File:Junior Hurling Sevens Squad 2014.jpg (CC0), traced by hand on a 20 px grid over its
# bottom-left corner at twice size (crop y 1059; the sheet is view / 2 + (0, 1059)): the bas and the start of the shaft as
# they lie; the shaft runs on under a player's arm and is drawn on along its own line to a hurley's length (the bas about a
# quarter of it), with the grip's tape at its end
HURL = [
    [(196, 402), (198, 378), (215, 352), (245, 330), (285, 314), (330, 304), (380, 300), (395, 290), (412, 262), (432, 232), (830, -392),
     (856, -384), (458, 240), (452, 262), (440, 290), (428, 320), (420, 350), (410, 380), (390, 400), (350, 415), (300, 423), (245, 425),
     (210, 418), (196, 402)],
    [(790, -330), (818, -322)],
    [(345, 303), (352, 412)],
]


def lum(r, g, b):
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

def figure(name):
    """The figure's outlines in its source image's pixels (cached in ../fig/<name>.json)."""
    cache = os.path.join(FIG, name + ".json")
    if os.path.exists(cache):
        return json.load(open(cache))
    if name == "plough":
        out = PLOUGH
    elif name in ("heart", "diamond", "club", "spade"):
        crop = {"heart": (0, 40, 260, 260), "diamond": (1020, 60, 260, 260), "club": (0, 450, 260, 260), "spade": (1010, 450, 260, 260)}[name]
        red = lambda r, g, b: r > g + 70 and r > 120
        dark = lambda r, g, b: lum(r, g, b) < 0.40
        out = figtrace.trace(TEX + "/bc_cardroom.jpg", red if name in ("heart", "diamond") else dark, crop=crop, scale=4.0, minlen=80, eps=1.5)
    elif name == "heel":
        out = figtrace.trace(TEX + "/bc_fashion.png", lambda r, g, b: max(r, g, b) > 40, crop=(0, 0, 512, 512), scale=1.0, minlen=60)
    elif name == "owl":
        out = [[(x / 2.0 + 512, y / 2.0 + 1024) for x, y in poly] for poly in OWL]
    elif name == "hurl":
        out = [[(x / 2.0, y / 2.0 + 1059) for x, y in poly] for poly in HURL]
    elif name == "queen":
        out = [[(x + 560, y + 20) for x, y in poly] for poly in QUEEN]
    else:
        raise SystemExit("no figure " + name)
    json.dump(out, open(cache, "w"))
    return out

# ---- the nine. view: (az, alt, roll, horizontal field deg). anchors: [(figure point, star or (star, star)), x2]
C = {
    "plough": dict(stars=[4301, 4295, 4554, 4660, 4905, 5054, 5191],
                   lines=[(5191, 5054), (5054, 4905), (4905, 4660), (4660, 4554), (4554, 4295), (4295, 4301), (4301, 4660)],
                   view=(44.0, 36.0, 88.0, 46.0), fig="plough", anchors=[((38, 362), 5191), ((1390, 1030), 4295)], mirror=False,
                   colour=(1.0, 0.78, 0.30)),
    "club": dict(stars=[3982, 3975, 4057, 4031, 3905, 3873, 4357, 4359, 4534],
                 lines=[(3982, 3975), (3975, 4057), (4057, 4031), (4031, 3905), (3905, 3873), (4057, 4357), (4357, 4534), (4534, 4359), (4359, 3982)],
                 view=(92.0, 25.0, -38.0, 46.0), fig="club", anchors=[((119, 552), 3873), ((119, 611), 4359)], mirror=False, auto=dict(tol=0.07, maxmag=4.4),
                 colour=(0.35, 1.0, 0.55)),
    "owl": dict(stars=[2891, 2990, 2905, 2821, 2697, 2852, 2985, 2777, 2473, 2286],
                lines=[(2891, 2990), (2990, 2985), (2985, 2777), (2777, 2473), (2473, 2286), (2891, 2697), (2697, 2473), (2990, 2905), (2905, 2821), (2821, 2891)],
                view=(126.0, 60.0, -95.0, 30.0), fig="owl", anchors=[((842, 1207), 2891), ((937, 1214), 2990)], mirror=False, auto=dict(tol=0.10, maxmag=5.0, mind=1.2), extra=[(2821, 2891), (2821, 2990)],
                colour=(1.0, 0.62, 0.20)),
    "spade": dict(stars=[1879, 2061, 1790, 1903, 1852, 1948, 1899, 2004, 1713],
                  lines=[(1879, 2061), (2061, 1948), (1948, 1903), (1903, 1852), (1852, 1790), (1790, 1879), (1903, 1899), (1899, 2004), (1899, 1713)],
                  view=(180.0, 35.0, 0.0, 44.0), fig="spade", anchors=[((1140, 546), 1879), ((1137, 604), (2004, 1713))], mirror=False, auto=dict(tol=0.07, maxmag=4.6, mind=1.5), extra=[(2227, 2061), (2061, 1879)], drop=[(2227, 1879)],
                  colour=(0.55, 0.80, 1.0)),
    "heel": dict(stars=[1457, 1346, 1373, 1409, 1412, 1791, 1910],
                 lines=[(1910, 1457), (1457, 1412), (1412, 1346), (1346, 1373), (1373, 1409), (1409, 1791)],
                 view=(202.0, 59.0, 118.0, 44.0), fig="heel", anchors=[((65, 351), 1457), ((490, 353), 1791)], mirror=False, auto=dict(tol=0.07, maxmag=4.8, mind=1.5),
                 colour=(1.0, 0.30, 0.75)),
    "heart": dict(stars=[1708, 2088, 2095, 1791, 1577, 1605, 1641, 1612],
                  lines=[(1791, 2095), (2095, 2088), (2088, 1708), (1708, 1605), (1605, 1577), (1577, 1791)],
                  view=(190.0, 74.0, 0.0, 40.0), fig="heart", anchors=[((112, 203), 1791), ((92, 156), 2088), ((133, 156), 1708)], mirror=False, auto=dict(tol=0.10),
                  colour=(1.0, 0.22, 0.35)),
    "hurl": dict(stars=[834, 915, 1017, 1122, 1220, 1228, 1203, 1131],
                 lines=[(834, 915), (915, 1017), (1017, 1122), (1122, 1220), (1220, 1228), (1228, 1203), (1203, 1131)],
                 view=(262.0, 66.0, 0.0, 44.0), fig="hurl", anchors=[((421.5, 865.0), 834), ((98.0, 1260.0), 1203)], mirror=False, auto=dict(tol=0.06, maxmag=4.8, mind=1.5),
                 colour=(0.95, 0.90, 0.55)),
    "diamond": dict(stars=[15, 8775, 8781, 39],
                    lines=[(15, 8775), (8775, 8781), (8781, 39), (39, 15)],
                    view=(284.0, 19.0, 0.0, 40.0), fig="diamond", anchors=[((1134, 166), 15), ((1134, 228), 8781), ((1090, 197), 39)], mirror=False,
                    colour=(1.0, 0.45, 0.25)),
    "queen": dict(stars=[21, 168, 264, 403, 542],
                  lines=[(21, 168), (168, 264), (264, 403), (403, 542)],
                  view=(312.0, 53.0, 0.0, 38.0), fig="queen", anchors=[((794, 24), 542), ((765, 955), 21)], mirror=False,
                  colour=(1.0, 0.85, 0.35)),
}
ORDER = ["plough", "club", "owl", "spade", "heel", "heart", "hurl", "diamond", "queen"]

_ST = None
def stars():
    global _ST
    if _ST is None:
        _ST = {s["hr"]: s for s in sky.load(6.0)}
    return _ST

def svec(ref):
    S = stars()
    if isinstance(ref, (tuple, list)):
        a, b = sky.vec(S[ref[0]]["alt"], S[ref[0]]["az"]), sky.vec(S[ref[1]]["alt"], S[ref[1]]["az"])
        m = [x + y for x, y in zip(a, b)]; n = math.sqrt(sum(x * x for x in m))
        return tuple(x / n for x in m)
    return sky.vec(S[ref]["alt"], S[ref]["az"])

def fit(name):
    """From the figure's pixels to the station's tangent plane: a similarity (maybe mirrored) from two anchors, or an
    affine map from three. Returns f(x, y) -> (u, v), the basis, the scale."""
    d = C[name]
    az, alt, roll, fov = d["view"]
    B = basis(az, alt, roll)
    an = d["anchors"]
    m = -1.0 if d.get("mirror") else 1.0
    T = [project(svec(s), *B) for _, s in an]
    P = [(m * p[0], -p[1]) for p, _ in an]
    if len(an) == 2:
        z1, z2 = complex(*P[0]), complex(*P[1])
        w1, w2 = complex(*T[0]), complex(*T[1])
        a = (w2 - w1) / (z2 - z1); b = w1 - a * z1
        def f(x, y):
            w = a * complex(m * x, -y) + b
            return (w.real, w.imag)
        return f, B, abs(a)
    # affine through three points: solve [x y 1] * M = [u v]
    (x1, y1), (x2, y2), (x3, y3) = P
    det = x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2)
    def solve(r1, r2, r3):
        a = (r1 * (y2 - y3) + r2 * (y3 - y1) + r3 * (y1 - y2)) / det
        b = (x1 * (r2 - r3) + x2 * (r3 - r1) + x3 * (r1 - r2)) / det
        c = (x1 * (y2 * r3 - y3 * r2) + x2 * (y3 * r1 - y1 * r3) + x3 * (y1 * r2 - y2 * r1)) / det
        return a, b, c
    au, bu, cu = solve(T[0][0], T[1][0], T[2][0])
    av, bv, cv = solve(T[0][1], T[1][1], T[2][1])
    def f(x, y):
        X, Y = m * x, -y
        return (au * X + bu * Y + cu, av * X + bv * Y + cv)
    return f, B, math.sqrt(abs(au * bv - bu * av))


def auto_lines(name, tol=0.075, maxmag=4.8, mind=1.2):
    """Stars lying along the figure's longest outline (within tol of the figure's size), in order along it, joined
    into a closed loop; stars closer than mind degrees to the last one kept are skipped."""
    d = C[name]
    f, B, sc = fit(name)
    polys = figure(d["fig"])
    main = max(polys, key=len)
    pts = [f(x, y) for x, y in main]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    size = max(max(xs) - min(xs), max(ys) - min(ys))
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    found = []
    for s in sky.load(maxmag):
        p = project(sky.vec(s["alt"], s["az"]), *B)
        if not p:
            continue
        best = (1e9, 0.0)
        for i in range(len(pts) - 1):
            ax, ay = pts[i]; bx, by = pts[i + 1]
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy or 1e-12
            tt = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
            dd = math.hypot(p[0] - ax - tt * dx, p[1] - ay - tt * dy)
            if dd < best[0]:
                best = (dd, cum[i] + tt * math.sqrt(L2))
        if best[0] < tol * size:
            found.append((best[1], s["hr"], s["v"]))
    found.sort()
    keep = []
    for arc, hr, v in found:
        if keep and math.degrees(math.acos(min(1.0, sum(a * b for a, b in zip(svec(hr), svec(keep[-1])))))) < mind:
            if v < stars()[keep[-1]]["v"]:
                keep[-1] = hr
            continue
        keep.append(hr)
    if len(keep) > 2 and math.degrees(math.acos(min(1.0, sum(a * b for a, b in zip(svec(keep[0]), svec(keep[-1])))))) < mind:
        keep.pop()
    return keep, [(keep[i], keep[(i + 1) % len(keep)]) for i in range(len(keep))]


def lines_of(name):
    d = C[name]
    if d.get("auto"):
        st, ln = auto_lines(name, **d["auto"])
        ln = [l for l in ln if l not in d.get("drop", []) and (l[1], l[0]) not in d.get("drop", [])]
        for a, b in d.get("extra", []):
            ln.append((a, b))
            st += [x for x in (a, b) if x not in st]
        return st, ln
    return d["stars"], d["lines"]


def render(name, size=(1600, 1000)):
    d = C[name]
    az, alt, roll, fov = d["view"]
    f, B, sc = fit(name)
    W, H = size; k = W / (2 * math.tan(math.radians(fov / 2)))
    P = lambda u, v: (W / 2 + u * k, H / 2 - v * k)
    ops = []
    for s in sky.load(5.5):
        p = project(sky.vec(s["alt"], s["az"]), *B)
        if not p: continue
        x, y = P(*p)
        if not (-10 < x < W + 10 and -10 < y < H + 10): continue
        rad = max(1.2, 8 - 1.6 * s["v"])
        ops.append({"op": "dot", "x": x, "y": y, "r": rad, "c": sky.bv_rgb(s["bv"])})
        if s["v"] < 4.3:
            ops.append({"op": "text", "t": "%d" % s["hr"], "x": x + rad + 2, "y": y + 4, "s": 12, "c": [0.5, 0.6, 0.9]})
    for poly in figure(d["fig"]):
        pts = []
        for x, y in poly:
            pts += list(P(*f(x, y)))
        ops.append({"op": "line", "p": pts, "w": 2.5, "c": [0.9, 0.9, 0.9], "a": 0.7})
    st, ln = lines_of(name)
    for a, b in ln:
        pa, pb = project(svec(a), *B), project(svec(b), *B)
        ops.append({"op": "line", "p": list(P(*pa)) + list(P(*pb)), "w": 4, "c": list(d["colour"]), "a": 0.85})
    # the horizon
    pts = []
    for z2 in range(0, 361, 1):
        p = project(sky.vec(0.0, z2), *B)
        if p and abs(p[0]) < 4 and abs(p[1]) < 4: pts += list(P(*p))
    if len(pts) > 3: ops.append({"op": "line", "p": pts, "w": 2, "c": [0.2, 0.8, 0.3]})
    for hr in st:
        p = project(svec(hr), *B); x, y = P(*p)
        ops.append({"op": "dot", "x": x, "y": y, "r": 7, "c": list(d["colour"]), "a": 0.5})
    ops.append({"op": "text", "t": "%s  view %s  scale %.5f  %d stars %d lines" % (name, d["view"], sc, len(st), len(ln)), "x": 10, "y": 24, "s": 18, "c": [1, 1, 0.5]})
    jp = os.path.join(HERE, "fit_ops.json")
    json.dump({"w": W, "h": H, "bg": [0.04, 0.04, 0.12], "ops": ops}, open(jp, "w"))
    subprocess.run([os.path.join(HERE, "draw"), jp, os.path.join(HERE, "..", "charts", "fit_%s.png" % name)], check=True, capture_output=True)

if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    for n in (sys.argv[1:] or ORDER):
        render(n)
        print("fit", n)
