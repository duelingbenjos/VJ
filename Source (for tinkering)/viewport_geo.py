"""The geometry sheet of the Mixer source "viewport" (mixer_parts/viewport.py): textures/bc_vpgeo.png, 256 x 32, RGBA,
read point by point (sampler_pc_bc_vpgeo: no filtering, no mipmaps). Writes it when run:

    python3 viewport_geo.py            (into ../Bog Couture/textures/bc_vpgeo.png)
    python3 viewport_geo.py <out.png>

Why a sheet: the shapes were formulas at first, one block of code each, and the shader took 10-20 s to compile on the
Mac (the driver copies a loop's body for every branch that does not change inside it). Now every shape made of edges or
rings is a row of numbers here, and the shader has one loop for edges and one for rings, whatever the shape.

ROW k = the kind (viewport.py's vp_shape): 0 tetrahedron, 1 stella octangula, 2 cube, 3 octahedron, 4 icosahedron,
5 small stellated dodecahedron, 6 dodecahedron, 7 great stellated dodecahedron, 8 tesseract, 9 16-cell, 10 24-cell,
11 Hopf tori, 12 geodesic shell, 13 cuboctahedron, 14 icosidodecahedron, 15 trefoil knot, 16 (2,5) torus knot,
17 impossible tribar, 18 impossible four-bar, 19 Menger sponge, 20 Sierpinski tetrahedron (these four are faces, drawn
in code: no row data), 21 cubic lattice, 22 Kepler's nested solids (Mysterium Cosmographicum), and three light ones for
the formations: 23 a coarser trefoil, 24 one Hopf torus, 25 the 5-cell (the 4D simplex).
In a row: edge e at texels 2e, 2e + 1; then ring r at texels 2 ne + 3r .. + 2; texel 254 the flags; texel 255 the counts.
  an edge, 3D shape: (A.xyz, ink), (B.xyz, brightness)       an edge, 4D shape: (A.xyzw), (B.xyzw)
  a ring (a circle: centre C, axes U and V, radius their length): (C.xyz, ink), (U.xyz, brightness), (V.xyz, -)
  flags: (ink mode / 4, brightness, 4D, nearest-strand-only), counts: (ne / 255, nr / 255)
  ink mode 0: between the shape's two inks (ink 0..1); 1: by the 4D axis the edge runs along; 2: a hue (ink = hue)
Coordinates are stored as (v + 1.25) / 2.5 in a byte (every shape's radius is about 1, so about 1% of it a step); the
ink and brightness the same way. Edges and rings are sorted from the outside in (by their farthest point), so the shader
can stop at the first one that cannot reach the pixel.
"""
import itertools
import math
import os
import struct
import sys
import zlib

PHI = (1 + 5 ** 0.5) / 2
W, H = 256, 32
RANGE = 1.25


def add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def mul(v, k):
    return tuple(x * k for x in v)


def norm(v):
    return math.sqrt(sum(x * x for x in v))


E3 = [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]


def scale_edges(edges, s):
    return [(mul(a, s), mul(b, s), ink, br) for a, b, ink, br in edges]


def tetra(sign=1.0, ink=0.0):
    v = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    v = [mul(x, sign / 3 ** 0.5) for x in v]
    return [(v[i], v[j], ink, 1.0) for i, j in itertools.combinations(range(4), 2)]


def cube():
    out = []
    for g in range(3):
        P, Q, R = E3[g], E3[(g + 1) % 3], E3[(g + 2) % 3]
        for sq in (-1, 1):
            for sr in (-1, 1):
                a = add(mul(P, -1), mul(Q, sq), mul(R, sr))
                out.append((mul(a, 3 ** -0.5), mul(add(a, mul(P, 2)), 3 ** -0.5), g * 0.5, 1.0))
    return out


def octa():
    out = []
    for g in range(3):
        P, Q = E3[g], E3[(g + 1) % 3]
        for s0 in (-1, 1):
            for s1 in (-1, 1):
                out.append((mul(P, s0), mul(Q, s1), g * 0.5, 1.0))
    return out


def ico(ks):
    """icosahedron (ks 1) or small stellated dodecahedron (ks -1): the same twelve corners, joined the other way"""
    out = []
    for g in range(3):
        P, Q, R = E3[g], E3[(g + 1) % 3], E3[(g + 2) % 3]
        for s1, s2, t2 in itertools.product((-1, 1), repeat=3):
            out.append((add(mul(Q, s1), mul(R, s2 * PHI)), add(mul(R, ks * s2), mul(P, t2 * PHI)), g * 0.5, 1.0))
        for s in (-1, 1):
            e0, e1 = (mul(R, s * PHI), Q) if ks > 0 else (mul(Q, s), mul(R, PHI))
            out.append((add(e0, mul(e1, -1)), add(e0, e1), g * 0.5, 1.0))
    return scale_edges(out, 1 / math.sqrt(1 + PHI * PHI))


def dod(ks):
    """dodecahedron (ks 1) or great stellated dodecahedron (ks -1): the same twenty corners"""
    out = []
    for g in range(3):
        P, Q, R = E3[g], E3[(g + 1) % 3], E3[(g + 2) % 3]
        for sp, sq, sr in itertools.product((-1, 1), repeat=3):
            out.append((add(mul(P, sp), mul(Q, sq), mul(R, sr)), mul(add(mul(Q, sq / PHI), mul(R, sr * PHI)), ks), g * 0.5, 1.0))
        for s in (-1, 1):
            e0, e1 = (mul(R, s * PHI), mul(Q, 1 / PHI)) if ks > 0 else (mul(Q, s / PHI), mul(R, PHI))
            out.append((add(e0, mul(e1, -1)), add(e0, e1), g * 0.5, 1.0))
    return scale_edges(out, 3 ** -0.5)


def check(name, edges, n, length=None):
    assert len(edges) == n, (name, len(edges))
    if length:
        for a, b, _, _ in edges:
            assert abs(math.dist(a, b) - length) < 1e-6, (name, math.dist(a, b))


def tesseract4():
    out = []
    for ax in range(4):
        for s in itertools.product((-0.5, 0.5), repeat=3):
            a = [0.0] * 4
            o = [i for i in range(4) if i != ax]
            for i, v in zip(o, s):
                a[i] = v
            a[ax] = -0.5
            b = list(a)
            b[ax] = 0.5
            out.append((tuple(a), tuple(b)))
    return out


def cell16():
    out = []
    for i, j in itertools.combinations(range(4), 2):
        for si in (-1, 1):
            for sj in (-1, 1):
                a = [0.0] * 4
                b = [0.0] * 4
                a[i] = si
                b[j] = sj
                out.append((tuple(a), tuple(b)))
    return out


def cell24():
    out = tesseract4()
    for c in itertools.product((-0.5, 0.5), repeat=4):
        for k in range(4):
            b = [0.0] * 4
            b[k] = 1.0 if c[k] > 0 else -1.0
            out.append((c, tuple(b)))
    return out


def cell5():
    # the 4-simplex: five corners, every pair joined (ten edges), radius 1
    s5 = 5 ** -0.5
    v = [(1, 1, 1, -s5), (1, -1, -1, -s5), (-1, 1, -1, -s5), (-1, -1, 1, -s5), (0, 0, 0, 4 * s5)]
    v = [mul(x, 1 / norm(x)) for x in v]
    return [(v[i], v[j]) for i, j in itertools.combinations(range(5), 2)]


def cubocta():
    vs = set()
    for i, j in itertools.combinations(range(3), 2):
        for si in (-1, 1):
            for sj in (-1, 1):
                v = [0.0] * 3
                v[i] = si / 2 ** 0.5
                v[j] = sj / 2 ** 0.5
                vs.add(tuple(v))
    vs = sorted(vs)
    normals = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]
    out = []
    for a, b in itertools.combinations(vs, 2):
        if abs(math.dist(a, b) - 1.0) < 1e-6:
            m = add(a, b)
            k = [n for n in range(4) if abs(sum(x * y for x, y in zip(normals[n], a))) < 1e-6 and abs(sum(x * y for x, y in zip(normals[n], b))) < 1e-6][0]
            out.append((a, b, k / 3.0, 1.0))
    return out


def icosidodeca():
    vs = []
    for g in range(3):
        v = [0.0] * 3
        for s in (-1, 1):
            v = [0.0] * 3
            v[g] = s * PHI
            vs.append(tuple(v))
        for s1, s2, s3 in itertools.product((-1, 1), repeat=3):
            v = [0.0] * 3
            v[g] = s1 * 0.5
            v[(g + 1) % 3] = s2 * PHI * PHI / 2
            v[(g + 2) % 3] = s3 * PHI / 2
            vs.append(tuple(v))
    vs = [mul(v, 1 / PHI) for v in vs]
    normals = []
    for g in range(3):
        for s in (-1, 1):
            n = [0.0] * 3
            n[(g + 1) % 3] = s
            n[(g + 2) % 3] = PHI
            normals.append(tuple(n))
    out = []
    el = min(math.dist(a, b) for a, b in itertools.combinations(vs, 2))
    for a, b in itertools.combinations(vs, 2):
        if abs(math.dist(a, b) - el) < 1e-6:
            k = [n for n in range(6) if abs(sum(x * y for x, y in zip(normals[n], a))) < 1e-6 and abs(sum(x * y for x, y in zip(normals[n], b))) < 1e-6][0]
            out.append((a, b, k / 5.0, 1.0))
    return out


def knot(p, q, n):
    def pt(t):
        th = 2 * math.pi * t
        r = 0.62 + 0.34 * math.cos(q * th)
        return (r * math.cos(p * th), r * math.sin(p * th), 0.34 * math.sin(q * th))
    return [(pt(i / n), pt((i + 1) / n), (i + 0.5) / n, 1.0) for i in range(n)]


def lattice():
    out = []
    for g in range(3):
        P, Q, R = E3[g], E3[(g + 1) % 3], E3[(g + 2) % 3]
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                a = add(mul(P, -1), mul(Q, i), mul(R, j))
                out.append((mul(a, 3 ** -0.5), mul(add(a, mul(P, 2)), 3 ** -0.5), g * 0.5, 0.8 if i == 0 or j == 0 else 1.0))
    return out


# Kepler's nested solids: cube, tetrahedron, dodecahedron, icosahedron, octahedron, each inside the sphere inside the
# last (his radii shrink fast: 1, 0.577, 0.192, 0.153, 0.122; the inner three are drawn larger, 0.42, 0.33, 0.25,
# and dimmer, so they read at a party instead of running together). Inks are hues: Saturn gold, Jupiter orange, Mars red, Earth blue, Venus violet; the inner ones dimmer.
MYST = [(cube(), 1.0), (tetra(), 0.577), (dod(1), 0.42), (ico(1), 0.33), (octa(), 0.25)]
MYST_HUE = [0.12, 0.06, 0.99, 0.58, 0.80]


def mysterium():
    out = []
    for li, (edges, r) in enumerate(MYST):
        for a, b, _, _ in edges:
            out.append((mul(a, r), mul(b, r), MYST_HUE[li], 0.15 + 0.85 * r * r * r))
    return out


def mysterium_rings():
    # each sphere (the planets' between the solids, and Mercury's inside the octahedron) as two great circles
    out = []
    radii = [1.0, 0.577, 0.42, 0.33, 0.25, 0.25 * 0.577]
    for i, r in enumerate(radii):
        h = MYST_HUE[min(i, 4)]
        out.append(((0, 0, 0), (r, 0, 0), (0, 0, r), h, 0.15 + 0.45 * r * r))
        out.append(((0, 0, 0), (0, r, 0), (0, 0, r), h, 0.10 + 0.25 * r * r))
    return out


def hopf_rings(tori=(0.20, 0.42)):
    # nested tori of six linked circles each (Villarceau circles: radius R, centred r off the axis, tilted by asin(r/R))
    out = []
    for tor, rr in enumerate(tori):
        RR = 1.0 - rr
        sa = rr / RR
        ca = math.sqrt(1 - sa * sa)
        for i in range(6):
            ph = i * math.pi / 3 + tor * math.pi / 6
            cp, sp = math.cos(ph), math.sin(ph)
            vo = (-sp, cp, 0.0)
            out.append((mul(vo, rr), (RR * ca * cp, RR * ca * sp, RR * sa), mul(vo, RR), (tor * 6 + i) / (6.0 * len(tori)), 1.0))
    return out


def geodesic_rings():
    # ten great circles: the six square to the icosahedron's five-fold axes and four to its cube diagonals
    ns = []
    for g in range(3):
        for s in (-1, 1):
            n = [0.0] * 3
            n[(g + 1) % 3] = s
            n[(g + 2) % 3] = PHI
            ns.append((tuple(n), 0.0))
    for s1, s2 in itertools.product((-1, 1), repeat=2):
        ns.append(((s1, s2, 1), 1.0))
    out = []
    for n, ink in ns:
        n = mul(n, 1 / norm(n))
        u = (-n[1], n[0], 0.0) if abs(n[2]) < 0.99 else (1.0, 0.0, 0.0)
        u = mul(u, 1 / norm(u))
        v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
        out.append(((0, 0, 0), u, v, ink, 1.0))
    return out


def rows():
    """{kind: (edges, rings, flags)}: edges [(a, b, ink, brightness)] (4D: [(a4, b4)]), rings [(c, u, v, ink, brightness)],
    flags (ink mode, brightness, 4D, nearest strand only)"""
    R = {}
    t = tetra()
    check("tetra", t, 6, 2 * (2 / 3) ** 0.5)
    R[0] = (t, [], (0, 1.0, 0, 0))
    R[1] = (tetra(1, 0.0) + tetra(-1, 1.0), [], (0, 1.0, 0, 0))
    R[2] = (cube(), [], (0, 1.0, 0, 0))
    R[3] = (octa(), [], (0, 1.0, 0, 0))
    for k, e, n in ((4, ico(1), 30), (5, ico(-1), 30), (6, dod(1), 30), (7, dod(-1), 30)):
        check("k%d" % k, e, n)
    R[4] = (ico(1), [], (0, 0.78, 0, 0))
    R[5] = (ico(-1), [], (0, 0.50, 0, 0))
    R[6] = (dod(1), [], (0, 0.78, 0, 0))
    R[7] = (dod(-1), [], (0, 0.50, 0, 0))
    R[8] = (tesseract4(), [], (1, 0.80, 1, 0))
    R[9] = (cell16(), [], (1, 0.85, 1, 0))
    R[10] = (cell24(), [], (1, 0.50, 1, 0))
    check("tess", R[8][0], 32)
    check("16", R[9][0], 24)
    check("24", R[10][0], 96)
    R[11] = ([], hopf_rings(), (2, 0.80, 0, 0))
    R[12] = ([], geodesic_rings(), (0, 0.36, 0, 0))
    R[13] = (cubocta(), [], (0, 0.90, 0, 0))
    R[14] = (icosidodeca(), [], (0, 0.75, 0, 0))
    check("cubocta", R[13][0], 24)
    check("icosidodeca", R[14][0], 60)
    R[15] = (knot(2, 3, 36), [], (2, 0.90, 0, 1))
    R[16] = (knot(2, 5, 48), [], (2, 0.90, 0, 1))
    # the impossible objects (a tribar and a four-bar, closing only when seen along (1, 1, 1)) are faces, drawn in code
    R[17] = ([], [], (0, 1.0, 0, 0))
    R[18] = ([], [], (0, 1.0, 0, 0))
    R[19] = ([], [], (0, 1.0, 0, 0))
    R[20] = ([], [], (0, 1.0, 0, 0))
    R[21] = (lattice(), [], (0, 0.60, 0, 0))
    R[22] = (mysterium(), mysterium_rings(), (2, 1.0, 0, 0))
    # the light ones, for the formations (eight at a time) and the far drifters: a coarser trefoil, one Hopf torus, the 5-cell
    R[23] = (knot(2, 3, 24), [], (2, 0.90, 0, 1))
    R[24] = ([], hopf_rings((0.30,)), (2, 0.85, 0, 0))
    R[25] = (cell5(), [], (1, 0.90, 1, 0))
    check("5-cell", R[25][0], 10)
    return R


def enc(v):
    b = int(round((v + RANGE) / (2 * RANGE) * 255))
    assert 0 <= b <= 255, v
    return b


def sheet():
    px = [[(0, 0, 0, 255)] * W for _ in range(H)]
    for k, (edges, rings, flags) in rows().items():
        f4 = flags[2]
        if f4:
            edges = sorted(edges, key=lambda e: -max(norm(e[0]), norm(e[1])))
            cells = []
            for a, b in edges:
                cells += [tuple(enc(x) for x in a), tuple(enc(x) for x in b)]
        else:
            edges = sorted(edges, key=lambda e: -max(norm(e[0]), norm(e[1])))
            cells = []
            for a, b, ink, br in edges:
                cells += [tuple(enc(x) for x in a) + (enc(ink),), tuple(enc(x) for x in b) + (enc(br),)]
        rings = sorted(rings, key=lambda r: -(norm(r[0]) + max(norm(r[1]), norm(r[2]))))
        for c, u, v, ink, br in rings:
            cells += [tuple(enc(x) for x in c) + (enc(ink),), tuple(enc(x) for x in u) + (enc(br),),
                      tuple(enc(x) for x in v) + (enc(0.0),)]
        assert len(cells) <= 254, (k, len(cells))
        for i, cl in enumerate(cells):
            px[k][i] = cl
        px[k][254] = (flags[0] * 64, enc(flags[1]), 255 * flags[2], 255 * flags[3])
        px[k][255] = (len(edges), len(rings), 0, 255)
    return px


def write_png(path, px):
    raw = b"".join(b"\x00" + b"".join(struct.pack("4B", *p) for p in row) for row in px)
    def chunk(t, d):
        c = t + d
        return struct.pack(">I", len(d)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(png)
    os.replace(tmp, path)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "Bog Couture", "textures", "bc_vpgeo.png")
    write_png(out, sheet())
    print("wrote", out)
