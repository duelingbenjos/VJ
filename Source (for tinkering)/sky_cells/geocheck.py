"""Check a Black Marble crop's georeferencing: the brightness centroid of each city's lights against its coordinates."""
import sys, math
sys.path.insert(0, '.')
import imgio
def check(path, lat0, lat1, lon0, lon1, cities, win_km=6.0):
    b, w, h = imgio.read(path)
    out = []
    for name, (la, lo) in cities.items():
        if not (lat0 < la < lat1 and lon0 < lo < lon1):
            continue
        x = (lo - lon0) / (lon1 - lon0) * w; y = (lat1 - la) / (lat1 - lat0) * h
        dx = win_km / (111.32 * math.cos(math.radians(la))) / (lon1 - lon0) * w
        dy = win_km / 110.57 / (lat1 - lat0) * h
        box = (max(0, int(x - dx)), max(0, int(y - dy)), min(w, int(x + dx) + 1), min(h, int(y + dy) + 1))
        wt = lambda r, g, bb: max(0.0, (r + g + bb) / 765.0 - 0.25) ** 2
        try:
            cx, cy = imgio.centroid(b, w, h, box, wt)
        except ZeroDivisionError:
            out.append("%-12s no lights" % name); continue
        clo = lon0 + (cx + 0.5) / w * (lon1 - lon0); cla = lat1 - (cy + 0.5) / h * (lat1 - lat0)
        ekm = (clo - lo) * 111.32 * math.cos(math.radians(la)); nkm = (cla - la) * 110.57
        out.append("%-12s lights at %.4f N %.4f W   off by %+5.2f km E, %+5.2f km N" % (name, cla, -clo, ekm, nkm))
    return out
CITIES = {"Kilkenny": (52.6541, -7.2448), "Dublin": (53.3473, -6.2591), "Cork": (51.8985, -8.4756),
          "Waterford": (52.2593, -7.1101), "Limerick": (52.6638, -8.6267), "Galway": (53.2707, -9.0568),
          "Carlow": (52.8365, -6.9341), "Athlone": (53.4239, -7.9407), "Belfast": (54.5973, -5.9301),
          "Castlecomer": (52.806, -7.21), "Thomastown": (52.5264, -7.1372), "Callan": (52.5446, -7.3906),
          "London": (51.5074, -0.1278), "Paris": (48.8566, 2.3522), "Madrid": (40.4168, -3.7038), "Reykjavik": (64.1466, -21.9426),
          "Lisbon": (38.7223, -9.1393), "Glasgow": (55.8642, -4.2518)}
if __name__ == "__main__":
    print("region B (lon -11..-5, lat 51.2..55.5, 1024 x 1024):")
    print("\n".join(check("../dl/gibs/regB.png", 51.2, 55.5, -11.0, -5.0, CITIES)))
    print("region A (lon -52..44, lat 26..74, 2048 x 1024):")
    print("\n".join(check("../dl/gibs/regA.png", 26.0, 74.0, -52.0, 44.0, CITIES, 25.0)))
