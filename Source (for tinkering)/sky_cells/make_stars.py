"""bc_skystars.png (3072 x 4096), the constellations source's sheet, and the shader's data (stars_data.json):
    sky    top 3072 x 3072: the sky over the Brown Mountain at midnight GMT going into 24 Dec 2026, stereographic from the
           zenith (x east, y north up, out to altitude 3 deg at the edge: r = tan(43.5 deg)), resampled from NASA SVS's
           Deep Star Maps 2020 (8k, RA/Dec J2000) through skymat.matrix(), levelled
    cells  bottom, three cells of 1024 x 1024; each holds three figures' line art, one a channel (R, G, B): figure i is
           cell i // 3, channel i % 3, drawn on the tangent plane at its own centre (cf, rf, uf), half-extent E
usage: make_stars.py <sky|cells|both>"""
import json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sky, skymat, design, imgio
from region import basis, project
W = os.path.join(HERE, "..")
N = 3072
RMAX = math.tan(math.radians(43.5))


def norm(v):
    n = math.sqrt(sum(x * x for x in v)); return tuple(x / n for x in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def build_sky(out):
    M = skymat.matrix()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-apply_trc", "iec61966_2_1", "-i", os.path.join(W, "dl/svs/starmap_2020_8k.exr"),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    SW, SH = 8192, 4096
    assert len(raw) == SW * SH * 3
    buf = bytearray(N * N * 3)
    # levels: the map is dark (linear light through sRGB); lift its Milky Way, let bright stars clip
    lut = bytes(min(255, int(max(0.0, (v / 255.0) * 1.9 - 0.01) ** 0.95 * 255 + 0.5)) for v in range(256))
    Mt = [[M[j][i] for j in range(3)] for i in range(3)]
    for j in range(N):
        Y = (1.0 - (j + 0.5) / N * 2.0) * RMAX
        for i in range(N):
            X = ((i + 0.5) / N * 2.0 - 1.0) * RMAX
            r2 = X * X + Y * Y
            if r2 > RMAX * RMAX * 1.002:
                continue
            k = 1.0 / (1.0 + r2)
            dx, dy, dz = 2.0 * X * k, 2.0 * Y * k, (1.0 - r2) * k
            ex = Mt[0][0] * dx + Mt[0][1] * dy + Mt[0][2] * dz
            ey = Mt[1][0] * dx + Mt[1][1] * dy + Mt[1][2] * dz
            ez = Mt[2][0] * dx + Mt[2][1] * dy + Mt[2][2] * dz
            ra = math.atan2(ey, ex); de = math.asin(max(-1.0, min(1.0, ez)))
            sx = ((0.5 - ra / (2 * math.pi)) % 1.0) * SW - 0.5
            sy = (0.5 - de / math.pi) * SH - 0.5
            x0 = int(math.floor(sx)); y0 = int(math.floor(sy)); fx = sx - x0; fy = sy - y0
            x0 %= SW; x1 = (x0 + 1) % SW; y0 = max(0, min(SH - 1, y0)); y1 = min(SH - 1, y0 + 1)
            o = (j * N + i) * 3
            a, b, c, d = (y0 * SW + x0) * 3, (y0 * SW + x1) * 3, (y1 * SW + x0) * 3, (y1 * SW + x1) * 3
            for ch in range(3):
                v = (raw[a + ch] * (1 - fx) + raw[b + ch] * fx) * (1 - fy) + (raw[c + ch] * (1 - fx) + raw[d + ch] * fx) * fy
                buf[o + ch] = lut[int(v + 0.5)]
    imgio.write(out, buf, N, N)


def station(name):
    """The figure as 3D directions, the camera framing it (centre, up, half-tan of the horizontal field), the figure
    cell's plane (centre, right, up, half-extent)."""
    d = design.C[name]
    f, B, sc = design.fit(name)
    F0, R0, U0 = B
    polys = []
    for poly in design.figure(d["fig"]):
        polys.append([norm(tuple(F0[i] + u * R0[i] + v * U0[i] for i in range(3))) for u, v in (f(x, y) for x, y in poly)])
    st, ln = design.lines_of(name)
    allv = [p for poly in polys for p in poly] + [design.svec(s) for s in st]
    cf = norm(tuple(sum(p[i] for p in allv) for i in range(3)))
    # the roll of the design view: the plane's up is the design up, made perpendicular to cf
    uf = norm(tuple(U0[i] - dot(U0, cf) * cf[i] for i in range(3)))
    rf = cross(cf, uf)
    rf = norm(tuple(-x for x in rf)) if dot(rf, R0) < 0 else norm(rf)
    uv = [(dot(p, rf) / dot(p, cf), dot(p, uf) / dot(p, cf)) for p in allv]
    us = [a for a, b in uv]; vs = [b for a, b in uv]
    cu, cv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    cf = norm(tuple(cf[i] + cu * rf[i] + cv * uf[i] for i in range(3)))
    uf = norm(tuple(uf[i] - dot(uf, cf) * cf[i] for i in range(3)))
    rf = norm(cross(uf, cf)) if dot(cross(uf, cf), R0) > 0 else norm(cross(cf, uf))
    uv = [(dot(p, rf) / dot(p, cf), dot(p, uf) / dot(p, cf)) for p in allv]
    hw = max(abs(a) for a, b in uv); hh = max(abs(b) for a, b in uv)
    E = max(hw, hh) * 1.06
    tanh = max(hw / 0.80, hh / 0.80 * 16.0 / 9.0) / 1.0        # half-tan of the horizontal field: the figure in 80%
    S = design.stars()
    stars = []
    for hr in st:
        s = S[hr]
        stars.append(dict(hr=hr, v=design.svec(hr), mag=s["v"], rgb=sky.bv_rgb(s["bv"])))
    return dict(name=name, polys=polys, cf=cf, rf=rf, uf=uf, E=E, tanh=tanh, stars=stars,
                lines=[(design.svec(a), design.svec(b)) for a, b in ln], colour=d["colour"])


def build_cells(out_png, out_json):
    S = [station(n) for n in design.ORDER]
    chans = []
    for s in S:
        ops = []
        for poly in s["polys"]:
            pts = []
            for p in poly:
                u = dot(p, s["rf"]) / dot(p, s["cf"]); v = dot(p, s["uf"]) / dot(p, s["cf"])
                pts += [(u / s["E"] * 0.5 + 0.5) * 1024, (0.5 - v / s["E"] * 0.5) * 1024]
            ops.append({"op": "line", "p": pts, "w": 14, "c": [0.45, 0.45, 0.45]})
            ops.append({"op": "line", "p": pts, "w": 6, "c": [1, 1, 1]})
        jp = os.path.join(W, "cell_ops.json"); tp = os.path.join(W, "cell_tmp.png")
        json.dump({"w": 1024, "h": 1024, "bg": [0, 0, 0], "ops": ops}, open(jp, "w"))
        subprocess.run([os.path.join(HERE, "draw"), jp, tp], check=True, capture_output=True)
        b, w, h = imgio.read(tp)
        chans.append(bytes(b[0::3]))
    buf = bytearray(3072 * 1024 * 3)
    for i, ch in enumerate(chans):
        cell, c = i // 3, i % 3
        for y in range(1024):
            row = ch[y * 1024:(y + 1) * 1024]
            o = (y * 3072 + cell * 1024) * 3 + c
            buf[o:o + 3072:3] = row
    imgio.write(out_png, buf, 3072, 1024)
    json.dump([{k: v for k, v in s.items() if k != "polys"} for s in S], open(out_json, "w"), indent=1)


if __name__ == "__main__":
    what = sys.argv[1]
    if what in ("sky", "both"):
        build_sky(os.path.join(W, "sheets", "stars_sky.png"))
    if what in ("cells", "both"):
        build_cells(os.path.join(W, "sheets", "stars_cells.png"), os.path.join(W, "stars_data.json"))
    if os.path.exists(os.path.join(W, "sheets", "stars_sky.png")) and os.path.exists(os.path.join(W, "sheets", "stars_cells.png")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(W, "sheets", "stars_sky.png"), "-i", os.path.join(W, "sheets", "stars_cells.png"),
                        "-filter_complex", "vstack", "-pix_fmt", "rgb24", os.path.join(W, "sheets", "bc_skystars.png")], check=True)
        print("wrote bc_skystars.png")
