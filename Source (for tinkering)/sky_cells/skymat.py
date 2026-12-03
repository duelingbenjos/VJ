"""One rotation from J2000 equatorial unit vectors to the venue's local frame (x east, y north, z up) at midnight GMT
going into 24 Dec 2026: precession (IAU 1976) then the local sidereal time and latitude. Checked against sky.altaz."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, -s], [0, 1, 0], [s, 0, c]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def matrix(jd=sky.JD, lat=sky.LAT, lon=sky.LON):
    t = (jd - 2451545.0) / 36525.0
    zeta = math.radians((2306.2181 * t + 0.30188 * t * t + 0.017998 * t ** 3) / 3600.0)
    z = math.radians((2306.2181 * t + 1.09468 * t * t + 0.018203 * t ** 3) / 3600.0)
    th = math.radians((2004.3109 * t - 0.42665 * t * t - 0.041833 * t ** 3) / 3600.0)
    P = mul(rz(z), mul(ry(th), rz(zeta)))       # J2000 -> mean of date
    lst = math.radians((sky.gmst_deg(jd) + lon) % 360.0)
    p = math.radians(lat)
    L = [[-math.sin(lst), math.cos(lst), 0.0],
         [-math.sin(p) * math.cos(lst), -math.sin(p) * math.sin(lst), math.cos(p)],
         [math.cos(p) * math.cos(lst), math.cos(p) * math.sin(lst), math.sin(p)]]
    return mul(L, P)


def eqvec(ra, dec):
    a, d = math.radians(ra), math.radians(dec)
    return (math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d))


def apply(M, v):
    return tuple(sum(M[i][k] * v[k] for k in range(3)) for i in range(3))


if __name__ == "__main__":
    M = matrix()
    worst = 0.0
    for s in sky.load(3.0):
        loc = apply(M, eqvec(s["ra2000"], s["dec2000"]))
        ref = sky.vec(s["alt"], s["az"])
        err = math.degrees(math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(loc, ref))))))
        worst = max(worst, err)
    print("matrix vs sky.altaz, stars to mag 3: worst %.5f deg" % worst)
    print(M)
