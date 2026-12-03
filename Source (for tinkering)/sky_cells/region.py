"""Regional chart of the party-night sky (gnomonic, zenith up): python3 region.py <name> <az> <alt> <fov deg> [roll deg]"""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky
def basis(az, alt, roll=0.0):
    f = sky.vec(alt, az)
    z = (0.0, 0.0, 1.0)
    r = (f[1] * z[2] - f[2] * z[1], f[2] * z[0] - f[0] * z[2], f[0] * z[1] - f[1] * z[0])
    n = math.sqrt(sum(x * x for x in r)); r = tuple(x / n for x in r)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    if roll:
        a = math.radians(roll); ca, sa = math.cos(a), math.sin(a)
        r, u = tuple(ca * x + sa * y for x, y in zip(r, u)), tuple(-sa * x + ca * y for x, y in zip(r, u))
    return f, r, u
def project(v, f, r, u):
    d = sum(a * b for a, b in zip(v, f))
    if d <= 0.05: return None
    return (sum(a * b for a, b in zip(v, r)) / d, sum(a * b for a, b in zip(v, u)) / d)
if __name__ == "__main__":
    name, az, alt, fov = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    roll = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    f, r, u = basis(az, alt, roll)
    W, H = 1600, 1000; k = W / (2 * math.tan(math.radians(fov / 2)))
    ops = []
    for s in sky.load(5.2):
        p = project(sky.vec(s["alt"], s["az"]), f, r, u)
        if not p: continue
        x, y = W / 2 + p[0] * k, H / 2 - p[1] * k
        if not (-20 < x < W + 20 and -20 < y < H + 20): continue
        rad = max(1.5, 9 - 1.7 * s["v"])
        ops.append({"op": "dot", "x": x, "y": y, "r": rad, "c": sky.bv_rgb(s["bv"])})
        if s["v"] < 4.6:
            ops.append({"op": "text", "t": "%d %s %.1f" % (s["hr"], s["name"][-7:].strip(), s["v"]), "x": x + rad + 2, "y": y + 4, "s": 13, "c": [0.6, 0.75, 1.0]})
    for a2 in range(0, 90, 10):     # altitude lines
        pts = []
        for z2 in range(0, 361, 2):
            p = project(sky.vec(a2, z2), f, r, u)
            if p and abs(p[0]) < 3 and abs(p[1]) < 3: pts += [W / 2 + p[0] * k, H / 2 - p[1] * k]
            elif len(pts) > 2: ops.append({"op": "line", "p": pts, "w": 0.7, "c": [0.25, 0.25, 0.4]}); pts = []
        if len(pts) > 2: ops.append({"op": "line", "p": pts, "w": 0.7, "c": [0.25, 0.25, 0.4]})
    ops.append({"op": "text", "t": "%s  az %.0f alt %.0f fov %.0f roll %.0f" % (name, az, alt, fov, roll), "x": 10, "y": 24, "s": 18, "c": [1, 1, 0.5]})
    json.dump({"w": W, "h": H, "bg": [0.03, 0.04, 0.1], "ops": ops}, open("/tmp/x" if False else "reg_ops.json", "w"))
    subprocess.run(["./draw", "reg_ops.json", "../charts/%s.png" % name], check=True)
