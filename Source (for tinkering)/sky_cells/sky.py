"""The sky over the Brown Mountain (Reevanagh, Coolcullen, north Kilkenny: 52.7275 N, 7.1228 W) at midnight GMT
going into 24 Dec 2026, from the Yale Bright Star Catalogue (BSC5, J2000, public domain), proper motion to 2026.98,
precessed to the date (IAU 1976 angles), Greenwich mean sidereal time (IAU 1982). Nutation and aberration (< 30") and
refraction are left out: they move nothing by more than a pixel at the sizes the stars are drawn."""
import math, os

LAT, LON = 52.7275, -7.1228
# 2026-12-24 00:00 UT (Ireland keeps GMT in winter)
JD = 2461398.5
BSC = os.environ.get("BSC5", os.path.join(os.path.dirname(__file__), "..", "dl", "bsc", "bsc5.dat"))


def jd_of(y, m, d, h=0.0):
    if m <= 2:
        y -= 1; m += 12
    a = y // 100; b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5 + h / 24.0


assert abs(jd_of(2026, 12, 24) - JD) < 1e-6, jd_of(2026, 12, 24)


def gmst_deg(jd):
    t = (jd - 2451545.0) / 36525.0
    g = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * t * t - t ** 3 / 38710000.0
    return g % 360.0


def precess(ra, dec, jd):
    """J2000 (deg) to mean equator and equinox of date (deg)."""
    t = (jd - 2451545.0) / 36525.0
    zeta = (2306.2181 * t + 0.30188 * t * t + 0.017998 * t ** 3) / 3600.0
    z = (2306.2181 * t + 1.09468 * t * t + 0.018203 * t ** 3) / 3600.0
    th = (2004.3109 * t - 0.42665 * t * t - 0.041833 * t ** 3) / 3600.0
    r, d = math.radians(ra), math.radians(dec)
    A = math.cos(d) * math.sin(r + math.radians(zeta))
    B = math.cos(math.radians(th)) * math.cos(d) * math.cos(r + math.radians(zeta)) - math.sin(math.radians(th)) * math.sin(d)
    C = math.sin(math.radians(th)) * math.cos(d) * math.cos(r + math.radians(zeta)) + math.cos(math.radians(th)) * math.sin(d)
    return (math.degrees(math.atan2(A, B)) + z) % 360.0, math.degrees(math.asin(max(-1.0, min(1.0, C))))


def altaz(ra, dec, jd=JD, lat=LAT, lon=LON):
    """Mean-of-date RA/Dec (deg) to (altitude, azimuth from north through east), deg."""
    lst = (gmst_deg(jd) + lon) % 360.0
    H = math.radians(lst - ra)
    d, p = math.radians(dec), math.radians(lat)
    alt = math.asin(math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(H))
    az = math.atan2(-math.cos(d) * math.sin(H), math.sin(d) * math.cos(p) - math.cos(d) * math.sin(p) * math.cos(H))
    return math.degrees(alt), math.degrees(az) % 360.0


def load(maxmag=6.5):
    out = []
    yrs = (JD - 2451545.0) / 365.25
    for line in open(BSC, errors="ignore"):
        if len(line) < 114 or not line[75:77].strip() or not line[102:107].strip():
            continue
        hr = int(line[0:4])
        name = line[4:14].strip()
        ra = (int(line[75:77]) + int(line[77:79]) / 60.0 + float(line[79:83]) / 3600.0) * 15.0
        dec = int(line[84:86]) + int(line[86:88]) / 60.0 + int(line[88:90]) / 3600.0
        if line[83] == "-":
            dec = -dec
        v = float(line[102:107])
        if v > maxmag:
            continue
        bv = float(line[109:114]) if line[109:114].strip() else 0.6
        pmra = float(line[148:154]) if line[148:154].strip() else 0.0
        pmde = float(line[154:160]) if line[154:160].strip() else 0.0
        ra2 = ra + pmra * yrs / 3600.0 / max(math.cos(math.radians(dec)), 1e-6)
        de2 = dec + pmde * yrs / 3600.0
        out.append(dict(hr=hr, name=name, ra2000=ra2, dec2000=de2, v=v, bv=bv))
    for s in out:
        s["ra"], s["dec"] = precess(s["ra2000"], s["dec2000"], JD)
        s["alt"], s["az"] = altaz(s["ra"], s["dec"])
    return out


def vec(alt, az):
    """Unit vector in the local frame: x east, y north, z up."""
    a, z = math.radians(alt), math.radians(az)
    return (math.cos(a) * math.sin(z), math.cos(a) * math.cos(z), math.sin(a))


def bv_rgb(bv):
    """A star's colour from its B-V index (Ballesteros' temperature, then a blackbody-ish ramp), gently saturated."""
    t = 4600.0 * (1.0 / (0.92 * bv + 1.7) + 1.0 / (0.92 * bv + 0.62))
    # Tanner Helland's blackbody approximation
    k = t / 100.0
    r = 255.0 if k <= 66 else 329.698727446 * ((k - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(k) - 161.1195681661 if k <= 66 else 288.1221695283 * ((k - 60) ** -0.0755148492)
    b = 255.0 if k >= 66 else (0.0 if k <= 19 else 138.5177312231 * math.log(k - 10) - 305.0447927307)
    c = [max(0.0, min(255.0, x)) / 255.0 for x in (r, g, b)]
    return c


if __name__ == "__main__":
    st = load(6.5)
    print(len(st), "stars to 6.5; LST", (gmst_deg(JD) + LON) % 360.0 / 15.0, "h")
    by = {s["hr"]: s for s in st}
    for hr, nm in [(4301, "Dubhe"), (4295, "Merak"), (4554, "Phecda"), (4660, "Megrez"), (4905, "Alioth"), (5054, "Mizar"),
                   (5191, "Alkaid"), (424, "Polaris"), (2061, "Betelgeuse"), (1713, "Rigel"), (2491, "Sirius"),
                   (1708, "Capella"), (1457, "Aldebaran"), (3982, "Regulus"), (2943, "Procyon"), (2990, "Pollux"),
                   (168, "Schedar"), (7001, "Vega"), (7924, "Deneb")]:
        s = by[hr]
        print("%-10s %-10s V %5.2f B-V %5.2f  RA %7.3f Dec %+7.3f  alt %5.1f az %5.1f" % (nm, s["name"], s["v"], s["bv"], s["ra"] / 15, s["dec"], s["alt"], s["az"]))
