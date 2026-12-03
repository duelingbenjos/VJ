"""Regenerate the constellations data block (from stars_data.json and design.py) and put it into the parts file."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skymat, design
d = json.load(open(os.path.join(os.path.dirname(__file__), '../stars_data.json')))
M = skymat.matrix()
rad = skymat.apply(M, skymat.eqvec(217.1, 75.8))
f3 = lambda v: "(%.5f, %.5f, %.5f)" % tuple(v)
out = ["# the nine stations, made by the notes' make_stars.py from design.py (the sky of 24 Dec 2026, 00:00 GMT, at the venue;",
       "# vectors in the local frame: x east, y north, z up). Each: name, figure plane centre cf / right rf / up uf, half-extent E,",
       "# the camera's half-tan tanh, colour, stars (vector, colour from B-V, V magnitude, HR), lines (HR pairs, in drawing order)",
       "_SKY_URSIDS = %s   # the Ursid radiant (RA 14h 28m, Dec +75.8): the shower peaks about 22 Dec" % f3(rad),
       "_SKY_ST = ["]
for s in d:
    st, ln = design.lines_of(s["name"])
    out.append("    dict(name=%r, cf=%s, rf=%s, uf=%s, E=%.4f, tanh=%.4f, colour=%s," % (s["name"], f3(s["cf"]), f3(s["rf"]), f3(s["uf"]), s["E"], s["tanh"], "(%.2f, %.2f, %.2f)" % tuple(s["colour"])))
    out.append("         stars={%s}," % ", ".join("%d: (%s, %s, %.2f)" % (x["hr"], f3(x["v"]), "(%.2f, %.2f, %.2f)" % tuple(x["rgb"]), x["mag"]) for x in s["stars"]))
    out.append("         lines=%s)," % repr(ln))
out.append("]")
blk = "\n".join(out) + "\n"
p = sys.argv[1]
t = open(p).read()
i0 = t.index("# the nine stations, made by"); i1 = t.index("\ndef _f3(v):")
t = t[:i0] + blk + "\n" + t[i1:]
open(p, 'w').write(t)
print("block replaced:", len(d), "stations")
