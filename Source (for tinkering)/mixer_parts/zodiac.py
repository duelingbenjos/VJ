"""Mixer SOURCES from the zodiac (10 Dec 2026, Benji after the location test: "everything feels too dark", "it should
all be more bombastic", "a bit more action", "Flash away", then "Feel free to add zodiac themes sources. Lofi is
nice... Go hard."). The twelve signs as our own bold glyphs (arcs and lines, drawn here as distance fields: no sheet,
no text, nobody's artwork) and their constellations as join-the-dots star maps (approximate star places, by hand).

    zodiacwheel  "Zodiac wheel": a big wheel of the twelve glyphs in the four elements' colours, white rims and a ring
                 of bulbs, the sign at the top huge in the hub, a sunburst behind.
                 beat: the three signs of one element blaze together, white-hot, wedge and ray joined into one
                 shape from the hub to past the rim (fire, earth, air, water: a triangle that steps round the wheel
                 a beat at a time), the bulbs chase
                 kick: the wheel pumps, the hub glyph swells, the rays lengthen
                 bar: the wheel turns one sign (eased, with a little overshoot); the hub glyph melts into the new sign
                 phrase: for bars 9-16 the camera pushes in to the top of the wheel, the glyphs passing huge
                 breakdown: the wedges and rays fall to a third, the blaze to under half (so the drop has room)
                 drop: a full turn of the wheel spinning down onto a new sign, everything lit, three fat white
                 rings running out a fifth of a second apart; back in colour within half a second
    starsign     "Starsign flyer": one sign, huge, white-hot with a black keyline, on a rave-flyer sunburst in the
                 sign's two colours, with fat contour bands of the glyph's own shape streaming outwards.
                 beat: the bands step outwards one band a beat, the rays turn a notch
                 kick: the glyph pumps, the rays widen and brighten; hats: big four-point glints
                 bar: the glyph melts into the next sign (the distance fields are blended, never cut) and the colours
                 change with it (the element's pair)
                 drop: the glyph lunges at you, the rays go white-hot and wide, four bands burst out at once and a
                 white shock band of the glyph's own outline runs out through them
    joinstars    "Join the stars": a sign's constellation as a join-the-dots in fat white-hot lines and star discs
                 (keylined in black so they read on anything) over the sign's glyph in its colour, on a sky of
                 contour lines of the glyph's own shape in the sign's two colours. The figure is the brightest thing
                 in the picture: the glyph and the sky are held under it (as first made they outshone it and the
                 constellation was lost).
                 beat: the next star ignites with a flare and a shock ring that sweeps the screen, the line runs on
                 to the one after, the contour lines step outwards half a line (so each beat's sky is the last
                 one's negative) and the whole sky rocks and breathes a step
                 kick: the lit stars, lines and contours swell; hats: the small stars twinkle
                 every four bars: the figure is complete by the third bar: the glyph behind blazes; then the sky
                 turns to the next sign (a smooth pan, the old figure sliding out)
                 drop: the sky whips three signs along (each passing complete and lit) and lands on a new one
    signtunnel   "Zodiac tunnel": flying down a tunnel tiled with the twelve signs (white glyphs on tiles in the
                 elements' colours, black grout), the tiles growing as they rush out at you, a white-hot light at
                 the far end in the colour of the bar's sign.
                 beat: a surge forward, and a ring of light runs out of the far end past the rim (the tiles it
                 passes blaze in their own colour at full strength, their glyphs dark, the grout between them closed
                 so the ring is one shape)
                 kick: the tunnel breathes in, the tiles brighten; bar: the tunnel turns a sign
                 phrase: for bars 9-16 the tunnel's end drifts round the screen
                 breakdown: the tiles fall to a third, the glyphs to 60%, the ring to half
                 drop: a rush six rings deep (eased, no jump), every tile white-hot, settling over a second

THE CLOCK. All four run on the app's beat clock (bt_*), so they keep moving through a breakdown (the app counts on)
and change on the bar and the phrase; with no tempo yet they run on the plain clock at 174 bpm. Nothing tears or cuts:
every change is a turn, a pan, a melt or a swell (Benji, 10 Dec: the tearing "is getting a bit jarring on the eyes
after long periods").

THE COLOURS. The signs go round the elements in their real order (fire, earth, air, water), so sign k's pair is
k mod 4: fire red-orange and yellow, earth lime and gold, air cyan and magenta, water violet and turquoise. Bright,
saturated, white-hot where it counts; the gaps between rays, bands and segments are left black for the back layer.

THE DROP. Every source keeps its own burst short (dr is over in a second and a half; lu, the lunge, halves every
0.43 s) and scales its ordinary light with the energy (en), so a breakdown is plainly dimmer and the drop has room to
lift: the finish after these already burns white on the drop, and a source that stays white for two seconds more only
hides its own picture (the wheel's ring and rays did).

THE PART CONTRACT (mixer.py): s from c, no sheets, no loops; one glyph a pixel (two while a glyph melts), so all four
run as a BACK too. joinstars picks one sign's places, then per pixel goes through that sign's own stars only (seven
to eleven: one distance and two mins each, behind an if on the sign's count) and the lines the pen has reached, and
only inside the figure's box; the flare, spikes and rings are drawn once, for the newest star.

The glyphs and the star maps are data (GLYPHS, STARS below); the HLSL is made from them, and linuxtest has nothing to
draw them with: see _preview() at the bottom (python3 mixer_parts/zodiac.py out.png draws both as this file has them).
"""
import math

try:
    from mixer import _indent
except ImportError:                      # run by hand for the preview
    def _indent(code, n=4):
        pad = " " * n
        return "".join(pad + l + "\n" if l.strip() else "\n" for l in code.rstrip("\n").split("\n"))

# ================================================================= the glyphs
# Each in a box -1..1 (x right, y down), strokes only. A glyph is a fold and a list of strokes:
#   ("seg", ax, ay, bx, by)            a line
#   ("arc", cx, cy, r, a0, a1)         an arc from angle a0 to a1 (degrees, a0 < a1; 0 right, 90 down, 270 up)
#   ("ring", cx, cy, r)                a circle
#   ("rep", x0, pitch, n, stroke)      the stroke n times, pitch apart, the first with its origin at x0
#   ("zig", amp, period, halfwidth)    a zigzag along x
# fold: "" none, "x" mirrored left to right, "xy" and top to bottom, "pt" turned half round (drawn twice), "diag"
# mirrored in the rising diagonal, "rows" two rows (y folded about +-0.37)
GLYPHS = [
    ("aries", "x", [("seg", 0.0, -0.35, 0.0, 0.9), ("arc", 0.42, -0.35, 0.42, 180, 400)]),
    ("taurus", "x", [("ring", 0.0, 0.34, 0.48), ("arc", 0.0, -0.80, 0.66, 12, 168)]),
    ("gemini", "xy", [("seg", 0.3, 0.0, 0.3, 0.7), ("arc", 0.0, 1.5, 0.85, 225, 315)]),
    ("cancer", "pt", [("ring", -0.5, -0.25, 0.25), ("arc", 0.0, 0.3, 0.94, 238, 334)]),
    ("leo", "", [("ring", -0.5, 0.25, 0.22), ("arc", 0.05, -0.2, 0.5, 180, 385), ("seg", -0.45, -0.2, -0.36, 0.08),
                 ("seg", 0.503, 0.011, 0.38, 0.55), ("arc", 0.62, 0.55, 0.24, 0, 180)]),
    ("virgo", "", [("rep", -0.7, 0.4, 3, ("seg", 0.0, -0.45, 0.0, 0.55)), ("rep", -0.5, 0.4, 3, ("arc", 0.0, -0.45, 0.2, 180, 360)),
                   ("seg", -0.7, -0.45, -0.7, -0.68), ("seg", 0.5, -0.45, 0.5, -0.25), ("arc", 0.42, 0.12, 0.38, -78, 115),
                   ("seg", 0.259, 0.464, -0.12, 0.9)]),
    ("libra", "x", [("seg", 0.0, 0.6, 0.8, 0.6), ("seg", 0.334, 0.2, 0.8, 0.2), ("arc", 0.0, -0.1, 0.45, 138, 402)]),
    ("scorpio", "", [("rep", -0.75, 0.4, 3, ("seg", 0.0, -0.45, 0.0, 0.5)), ("rep", -0.55, 0.4, 2, ("arc", 0.0, -0.45, 0.2, 180, 360)),
                     ("seg", -0.75, -0.45, -0.75, -0.68), ("arc", 0.3, 0.5, 0.25, 20, 180), ("seg", 0.535, 0.585, 0.9, 0.15),
                     ("seg", 0.9, 0.15, 0.6, 0.15), ("seg", 0.9, 0.15, 0.9, 0.45)]),
    ("sagittarius", "diag", [("seg", -0.75, 0.75, 0.75, -0.75), ("seg", 0.75, -0.75, 0.15, -0.75), ("seg", -0.25, 0.25, -0.6, -0.1)]),
    ("capricorn", "", [("seg", -0.8, -0.6, -0.45, 0.5), ("seg", -0.45, 0.5, -0.1, -0.4), ("arc", 0.15, -0.4, 0.25, 180, 360),
                       ("seg", 0.4, -0.4, 0.4, 0.3), ("ring", 0.55, 0.5, 0.25), ("seg", 0.33, 0.62, 0.08, 0.9)]),
    ("aquarius", "rows", [("zig", 0.15, 0.5333, 0.8)]),
    ("pisces", "x", [("arc", 1.25, 0.0, 0.8, 125, 235), ("seg", 0.0, 0.0, 0.45, 0.0)]),
]


def _f(v):
    s = "%.4f" % v
    s = s.rstrip("0")
    return s + "0" if s.endswith(".") else s


def _v2(x, y):
    return "float2(%s, %s)" % (_f(x), _f(y))


def _stroke_hlsl(st, q):
    """HLSL for the distance from q to one stroke."""
    kind = st[0]
    if kind == "seg":
        return "zd_seg(%s, %s, %s)" % (q, _v2(st[1], st[2]), _v2(st[3], st[4]))
    if kind == "ring":
        return "abs(length(%s - %s) - %s)" % (q, _v2(st[1], st[2]), _f(st[3]))
    if kind == "arc":
        am = math.radians((st[4] + st[5]) / 2.0)
        ha = math.radians((st[5] - st[4]) / 2.0)
        return "zd_arc(%s, %s, %s, %s, %s)" % (q, _v2(st[1], st[2]), _f(st[3]), _v2(math.cos(am), math.sin(am)),
                                             _v2(math.cos(ha), math.sin(ha)))
    if kind == "zig":
        amp, per, hw = st[1], st[2], st[3]
        cf = 1.0 / math.sqrt(1.0 + (4.0 * amp / per) ** 2)
        return ("length(float2(max(abs(%s.x) - %s, 0.0), (%s.y - %s * (4.0 * abs(frac(%s.x / %s) - 0.5) - 1.0)) * %s))"
                % (q, _f(hw), q, _f(amp), q, _f(per), _f(cf)))
    raise ValueError(kind)


def _glyph_hlsl():
    out = ["float zd_glyph(float2 p, float k)", "{", "    float d = 9.0;", "    float2 q = p;", "    float2 qr = p;"]
    for i, (name, fold, strokes) in enumerate(GLYPHS):
        out.append("    if (abs(k - %d.0) < 0.5)" % i)
        out.append("    {")
        passes = ["p", "-p"] if fold == "pt" else [dict(x="float2(abs(p.x), p.y)", xy="abs(p)", rows="float2(p.x, abs(p.y) - 0.37)",
                                                        diag="(p.x + p.y > 0.0 ? float2(-p.y, -p.x) : p)").get(fold, "p")]
        for ps in passes:
            out.append("        q = %s;" % ps)
            for st in strokes:
                if st[0] == "rep":
                    x0, pitch, n, inner = st[1], st[2], st[3], st[4]
                    out.append("        qr = float2(q.x - %s - %s * clamp(floor((q.x - %s) / %s + 0.5), 0.0, %d.0), q.y);"
                               % (_f(x0), _f(pitch), _f(x0), _f(pitch), n - 1))
                    out.append("        d = min(d, %s);" % _stroke_hlsl(inner, "qr"))
                else:
                    out.append("        d = min(d, %s);" % _stroke_hlsl(st, "q"))
        out.append("    }")
    out += ["    return d;", "}"]
    return "\n".join(out) + "\n"


# ================================================================= the star maps
# One pen path a sign through its stars, in the same box (-1..1, y down), at most 11 stops (10 lines); a stop may be a
# star already visited. jumps: the lines the pen does not draw (it lifts and starts again at the next stop).
STARS = [
    ("aries", [(-0.85, -0.2), (0.15, 0.0), (0.6, 0.22), (0.72, 0.45)], []),
    ("taurus", [(0.95, 0.75), (0.6, 0.5), (0.25, 0.28), (0.08, -0.08), (-0.8, -0.75), (0.25, 0.28), (-0.05, 0.22), (-0.9, -0.15)], [4]),
    ("gemini", [(0.3, 0.8), (0.22, 0.3), (0.12, -0.15), (0.05, -0.8), (-0.45, -0.75), (-0.42, -0.1), (-0.5, 0.55), (-0.7, 0.75)], []),
    ("cancer", [(0.1, -0.9), (0.05, -0.3), (0.0, 0.0), (-0.6, 0.65), (0.0, 0.0), (0.6, 0.7)], [3]),
    ("leo", [(0.6, -0.75), (0.3, -0.5), (0.22, -0.12), (0.45, 0.12), (0.5, 0.5), (-0.5, 0.38), (-0.92, 0.42), (-0.5, -0.05), (0.22, -0.12)], []),
    ("virgo", [(0.85, -0.35), (0.45, -0.2), (0.1, -0.1), (0.0, 0.6), (0.1, -0.1), (-0.35, -0.3), (-0.4, -0.85), (-0.35, -0.3), (-0.5, 0.15), (-0.9, 0.45)], [3, 6]),
    ("libra", [(0.4, 0.85), (0.42, 0.1), (0.0, -0.75), (-0.5, -0.05), (-0.6, 0.75), (0.42, 0.1), (-0.5, -0.05)], [4]),
    ("scorpio", [(0.72, -0.88), (0.85, -0.58), (0.92, -0.28), (0.85, -0.58), (0.4, -0.3), (0.0, 0.3), (-0.1, 0.8), (-0.62, 0.88), (-0.78, 0.35)], [2]),
    ("sagittarius", [(0.38, 0.6), (0.7, 0.12), (0.32, -0.02), (0.38, 0.6), (-0.32, 0.45), (-0.7, 0.2), (-0.55, -0.28), (-0.22, -0.2), (0.15, -0.52), (0.32, -0.02), (-0.22, -0.2)], []),
    ("capricorn", [(0.82, -0.72), (0.75, -0.45), (0.3, 0.45), (0.2, 0.72), (-0.35, 0.42), (-0.92, -0.12), (-0.7, -0.12), (0.0, -0.22), (0.75, -0.45)], []),
    ("aquarius", [(0.95, -0.05), (0.55, -0.3), (0.05, -0.55), (-0.25, -0.5), (-0.42, -0.62), (-0.62, -0.5), (0.05, -0.55), (0.0, -0.1), (-0.3, 0.15), (-0.55, 0.6)], [5]),
    ("pisces", [(-0.6, -0.88), (-0.4, -0.6), (-0.5, -0.15), (-0.65, 0.6), (-0.1, 0.45), (0.45, 0.3), (0.6, 0.12), (0.92, 0.25), (0.72, 0.45), (0.45, 0.3)], []),
]
NSTOP = 11
assert all(len(pts) <= NSTOP and len(j) <= 2 for _, pts, j in STARS) and [g[0] for g in GLYPHS] == [s[0] for s in STARS]


def _stars_hlsl():
    """The places of sign k's stops (p0..p10; only its own are set, and nothing reads past them), how many it has
    (np), how many beats apart they ignite (st: the figure is whole by the eleventh beat) and its two jumps (j1, j2;
    -9 for none)."""
    out = []
    for i in range(NSTOP):
        out.append("float2 p%d = float2(0.0, 0.0);" % i)
    out += ["float np = 1.0;", "float st = 1.0;", "float j1 = -9.0;", "float j2 = -9.0;"]
    for k, (name, pts, jumps) in enumerate(STARS):
        out.append("if (abs(k - %d.0) < 0.5)" % k)
        out.append("{")
        for i, (x, y) in enumerate(pts):
            out.append("    p%d = %s;" % (i, _v2(x, y)))
        out.append("    np = %d.0;" % len(pts))
        out.append("    st = %d.0;" % max(1, 10 // (len(pts) - 1)))
        for n, j in enumerate(jumps):
            out.append("    j%d = %d.0;" % (n + 1, j))
        out.append("}")
    return "\n".join(out) + "\n"


NEEDS = {
    # zd_seg: the distance to a line; zd_arc: to an arc round ce of radius r, n the unit vector to its middle,
    # sc the cosine and sine of half its sweep
    "zd_prim": """float zd_seg(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    return length(pa - ba * saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001)));
}
float zd_arc(float2 p, float2 ce, float r, float2 n, float2 sc)
{
    float2 q = p - ce;
    float2 w = float2(dot(q, n), abs(q.x * n.y - q.y * n.x));
    return sc.y * w.x > sc.x * w.y ? abs(length(q) - r) : length(w - sc * r);
}
""",
    # zd_glyph(p, k): the distance from p to sign k's strokes (0 Aries .. 11 Pisces), in the glyph's own box (-1..1)
    "zd_glyph": _glyph_hlsl(),
    # the clocks: zd_beats() the beat count (never still: 174 bpm with no tempo yet), zd_bp() beats into the bar,
    # zd_bar() the bar's number, zd_pp() bars into the phrase (0..16), zd_phr() the phrase's number, zd_sd() seconds
    # since the drop (99 before the first), zd_step(x) a count eased so it lurches on each whole number
    "zd_clock": """float zd_beats()
{
    return bt_lock > 0.0 ? bt_beats : q11 * 2.9;
}
float zd_bp()
{
    return bt_lock > 0.0 ? bt_barpos : frac(q11 * 0.725) * 4.0;
}
float zd_bar()
{
    return floor((zd_beats() - zd_bp()) * 0.25 + 0.5);
}
float zd_pp()
{
    return bt_lock > 0.0 ? bt_phrasepos : frac(q11 * 0.0453125) * 16.0;
}
float zd_phr()
{
    return bt_lock > 0.0 ? floor((bt_beats - bt_phrasepos * 4.0) / 64.0 + 0.5) : floor(q11 * 0.0453125);
}
float zd_sd()
{
    return -1.154 * log(max(q23, 0.0001)) * step(0.5, q24) + 99.0 * step(q24, 0.5);
}
float zd_step(float x)
{
    return floor(x) + smoothstep(0.0, 0.35, frac(x));
}
""",
    # the elements' colours: zd_ca(k) sign k's own colour, zd_cb(k) its second (k may be any whole number)
    "zd_ink": """float3 zd_ca(float k)
{
    float e = k - 4.0 * floor(k / 4.0);
    return e < 0.5 ? float3(1.0, 0.22, 0.04) : (e < 1.5 ? float3(0.42, 1.0, 0.08) : (e < 2.5 ? float3(0.0, 0.85, 1.0) : float3(0.72, 0.20, 1.0)));
}
float3 zd_cb(float k)
{
    float e = k - 4.0 * floor(k / 4.0);
    return e < 0.5 ? float3(1.0, 0.86, 0.0) : (e < 1.5 ? float3(1.0, 0.80, 0.10) : (e < 2.5 ? float3(1.0, 0.10, 0.80) : float3(0.0, 1.0, 0.78)));
}
""",
    # joinstars: zd_orb(d, r) a star's disc and glow (x) and white-hot middle (y) at distance d, r its size
    "zd_stars": """float2 zd_orb(float d, float r)
{
    float g = saturate(1.0 - d / (r * 3.2));
    return float2(max(smoothstep(r, r * 0.55, d), 0.55 * g * g), smoothstep(r * 0.62, r * 0.25, d));
}
""",
}
NEED_DEPS = {"zd_glyph": ["zd_prim"], "zd_stars": ["zd_prim"]}

SOURCES = {}


def src(key, label, about, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin="new (zodiac)", needs=needs, code=_indent(code))


# ================================================================= starsign
# k1 this bar's sign, k0 the one before; e how far the melt from one to the other has come (the first 0.6 of a beat).
# g the glyph's own coordinates, d the distance to its strokes. Inside w (the stroke's half width) white-hot, then a
# black keyline, and from there the contour bands: frac of the distance, stepping outwards a band a beat, their
# colours by turns, as far out as reach (two or three bands; all the way on the drop); the rays take over from there
# and show faintly in the bands too, so the whole picture turns with them. lu the drop's lunge; wv the drop's shock:
# a white band of the glyph's outline that runs out through the bands (from the first drop on, not at the start).
src("starsign", "Starsign flyer", "one star sign, huge and white-hot, on a two-colour rave-flyer sunburst with bands of its own shape streaming out; it melts into the next sign each bar and lunges at you on the drop",
    ["zd_glyph", "zd_clock", "zd_ink", "rot", "hash"],
    """float bt = zd_beats();
float bp = zd_bp();
float sd = zd_sd();
float en = smoothstep(0.35, 0.85, q22);
float dr = smoothstep(0.25, 0.55, q23);
float kp = sqrt(max(q1, 0.0));
float lu = exp(-sd * 1.6);
float k1 = zd_bar() + floor(q12 * 12.0) + q24 * 5.0;
float k0 = k1 - 1.0;
k1 = k1 - 12.0 * floor(k1 / 12.0);
k0 = k0 - 12.0 * floor(k0 / 12.0);
float e = smoothstep(0.0, 0.6, bp);
float3 ca = lerp(zd_ca(k0), zd_ca(k1), e);
float3 cb = lerp(zd_cb(k0), zd_cb(k1), e);
float2 p = c - float2(0.016 * sin(bt * 0.196), 0.010 * sin(bt * 0.131 + 1.0));
p = bc_rot(p, 0.06 * sin(bt * 0.3927) + 0.05 * q19 * (1.0 - 2.0 * step(0.5, frac(q20 * 0.5))));
float sc = 0.225 * (1.0 + 0.14 * kp + 0.04 * sin(bt * 0.7854) + 0.55 * lu);
float2 g = p / sc;
float d = zd_glyph(g, k1);
if (e < 0.999)
{
    d = lerp(zd_glyph(g, k0), d, e);
}
float w = 0.115 + 0.02 * kp;
float core = smoothstep(w, w - 0.04, d);
float o = max(d - w - 0.10, 0.0);
float bx = o * 2.6 - zd_step(bt) - 4.0 * (1.0 - lu);
float bn = floor(bx);
float bf = frac(bx);
float reach = 0.85 + 0.25 * en + 1.8 * dr;
float band = smoothstep(0.0, 0.10, bf) * smoothstep(0.64 + 0.14 * kp, 0.54 + 0.14 * kp, bf) * step(0.001, o) * smoothstep(reach + 0.25, reach - 0.15, o);
float3 bc = lerp(ca, cb, step(0.5, frac(bn * 0.5)));
float a = atan2(p.y, p.x) * 2.2281692 + zd_step(bt * 0.5) * 0.5 + 0.15 * sin(bt * 0.19635);
float rx = abs(frac(a) - 0.5) * 2.0;
float duty = 0.30 + 0.22 * en + 0.16 * kp + 0.25 * dr;
float rsh = smoothstep(duty + 0.05, duty - 0.05, rx);
float ray = rsh * smoothstep(reach - 0.35, reach + 0.15, o) * (0.36 + 0.26 * en + 0.30 * kp + 0.5 * dr);
float3 rc = lerp(lerp(cb, ca, step(0.5, frac(floor(a) * 0.5))), float3(1.0, 1.0, 1.0), 0.75 * lu);
float2 gc = floor(c * float2(5.0, 5.0) + float2(0.5, 0.5));
float gh = bc_hash(gc + float2(q28 * 0.37, 3.0));
float2 gd = c * 5.0 - gc - (float2(gh, frac(gh * 7.31)) - float2(0.5, 0.5)) * 0.6;
float glint = step(0.62, frac(gh * 13.7)) * q21 * saturate(1.0 - (abs(gd.x) * abs(gd.y) * 260.0 + dot(gd, gd) * 9.0));
float3 o3 = rc * ray;
o3 = lerp(o3, bc * (0.46 + 0.30 * rsh) * (0.66 + 0.24 * en + 0.30 * kp + 0.5 * lu), band);
o3 = max(o3, lerp(cb, ca, rsh) * (0.62 * lu + 0.20 * dr));
float wv = smoothstep(0.50, 0.20, abs(o - 0.20 - sd * 2.6)) * saturate(1.5 - sd * 0.9) * step(0.5, q24) * step(0.001, o);
o3 = lerp(o3, float3(1.0, 1.0, 1.0), wv);
o3 *= smoothstep(w + 0.02, w + 0.09, d);
o3 = lerp(o3, float3(1.0, 1.0, 1.0), core);
s = o3 + float3(1.0, 0.97, 0.90) * glint * (1.0 - core);
""")

# ================================================================= zodiacwheel
# The wheel's own coordinates are p (the camera: a drift, the kick's pump, the push-in over bars 9-16 of the phrase).
# T is how far the wheel has turned, in signs: the bar's number, eased over the bar's first beat with a little
# overshoot, less what the drop's spin still has to run (twelve signs, falling away). sa the angle from the top in
# signs, i the segment there, la how far across it (-0.5..0.5); g the segment's own glyph coordinates (up is outwards).
# lit: the segments whose element's turn it is this beat (every fourth one, stepping round a beat at a time); hot is
# their blaze (white, falling away over the beat, less in a breakdown): where it is on, the wedge's black edges and
# the gap between rim and ray close, so wedge and ray are one white shape. The drop: three rings (rph counts fifths of
# a second since the drop less the way out from the rim; rgk the nearest of the three), gone in a second and a half.
# The hub glyph's keyline is a bright colour hugging the white: it goes dark for the drop's burst and dims on the
# kick, or the finish's white-out takes it for more glyph and the sign in the hub swells into a blob.
src("zodiacwheel", "Zodiac wheel", "a big wheel of the twelve signs in the elements' colours; three signs blaze each beat, it turns a sign a bar, the sign at the top huge in the hub; it pushes in for the second half of the phrase and spins on the drop",
    ["zd_glyph", "zd_clock", "zd_ink", "rot"],
    """float bt = zd_beats();
float bp = zd_bp();
float pp = zd_pp();
float sd = zd_sd();
float en = smoothstep(0.35, 0.85, q22);
float dr = smoothstep(0.25, 0.55, q23);
float kp = sqrt(max(q1, 0.0));
float lu = exp(-sd * 1.6);
float n1 = zd_bar() + floor(q12 * 12.0) + q24 * 5.0;
float eb = min(bp, 1.0);
float T = n1 - 1.0 + smoothstep(0.0, 1.0, eb) + 0.10 * sin(3.1416 * eb) * (1.0 - eb) - 12.0 * exp(-sd * 2.0);
float zs = smoothstep(8.0, 9.0, pp) * (1.0 - smoothstep(15.2, 16.0, pp)) * (1.0 - lu);
float zm = (1.0 + 1.7 * zs) * (1.0 + 0.07 * kp + 0.30 * lu);
float2 p = c - float2(0.012 * sin(bt * 0.196), zs * (0.195 * zm - 0.02) + 0.008 * sin(bt * 0.131 + 1.0));
p = bc_rot(p / zm, 0.035 * sin(bt * 0.3927) * (1.0 - zs));
float r = length(p);
float sa = atan2(p.x, -p.y) * 1.9098593 + T;
float i = floor(sa + 0.5);
float la = sa - i;
float ki = i - 12.0 * floor(i / 12.0);
float kt = n1 - 12.0 * floor(n1 / 12.0);
float bph = frac(bt);
float pulse = exp(-bph * 2.6);
float turn = i - n1 - floor(bt);
float lit = step(abs(turn - 4.0 * floor(turn / 4.0 + 0.5)), 0.5);
float top = step(abs(i - n1), 0.5);
float hot = lit * pulse * (0.40 + 0.60 * en);
float glow = max(max(lit * (0.30 + 0.70 * pulse), top), dr);
float3 ca = zd_ca(ki);
float3 o = float3(0.0, 0.0, 0.0);
float R1 = 0.135;
float R2 = 0.255;
if (r > R1 && r < R2)
{
    float2 g = float2(r * sin(la * 0.5236), 0.195 - r * cos(la * 0.5236)) / (0.047 * (1.0 + 0.16 * glow * kp));
    float d = zd_glyph(g, ki);
    float ink = smoothstep(0.17, 0.11, d);
    float edge = lerp(smoothstep(0.012, 0.022, min(r - R1, R2 - r)), 1.0, hot) * smoothstep(0.5, 0.455, abs(la));
    float3 fill = lerp(ca * (0.20 + 0.16 * en), lerp(ca * (0.70 + 0.30 * lu), float3(1.0, 1.0, 1.0), max(max(top * (0.45 + 0.40 * kp), 0.9 * hot), 0.7 * lu)), glow) * edge;
    float3 gcol = lerp(float3(1.0, 1.0, 1.0), float3(0.0, 0.0, 0.0), smoothstep(0.30, 0.55, glow));
    o = lerp(fill, gcol, ink * edge);
    o = max(o, float3(1.0, 1.0, 1.0) * smoothstep(0.009, 0.005, min(r - R1, R2 - r)));
}
if (r <= R1)
{
    float e = smoothstep(0.0, 0.6, bp);
    float2 gh = p / (0.092 * (1.0 + 0.10 * kp));
    float dh = zd_glyph(gh, kt);
    if (e < 0.999)
    {
        float k0 = kt - 1.0 + 12.0 * step(kt, 0.5);
        dh = lerp(zd_glyph(gh, k0), dh, e);
    }
    float3 ch = zd_ca(kt);
    float3 ch2 = zd_cb(kt);
    float hw = 0.108 + 0.020 * kp;
    float hcore = smoothstep(hw, hw - 0.04, dh);
    float hkey = smoothstep(hw + 0.10, hw + 0.075, dh) * (1.0 - hcore);
    float ho = max(dh - hw - 0.15, 0.0);
    float hb = frac(ho * 2.4 - zd_step(bt));
    float hband = smoothstep(0.0, 0.12, hb) * smoothstep(0.62, 0.50, hb) * step(0.001, ho) * smoothstep(R1 - 0.004, R1 - 0.016, r);
    o = lerp(ch, ch2, step(0.5, frac(floor(ho * 2.4 - zd_step(bt)) * 0.5))) * hband * (0.45 + 0.25 * en + 0.30 * kp);
    o = max(o, ch2 * hkey * (1.0 - 0.90 * dr) * (1.0 - 0.45 * min(kp, 1.0)));
    o = max(o, float3(1.0, 1.0, 1.0) * hcore * (0.80 + 0.20 * en + 0.5 * kp));
}
if (r >= R2)
{
    float bs = atan2(p.x, -p.y) * 3.8197186 + T * 2.0;
    float2 bd = float2((frac(bs) - 0.5) * 0.2618 * r, r - 0.268);
    float bon = step(0.5, frac((floor(bs) + floor(bt * 2.0)) * 0.5));
    float bulb = smoothstep(0.0085, 0.0055, length(bd)) * (0.30 + 0.70 * max(bon, dr));
    float rx = abs(la) * 2.0;
    float len = 0.36 + 0.14 * frac(i * 0.5) * 2.0 + 0.10 * kp + 0.14 * glow * pulse + 0.30 * dr + 0.30 * hot + 0.05 * sin(i * 1.9 - bt * 1.5708);
    float duty = 0.28 + 0.22 * en + 0.14 * glow + 0.20 * dr;
    float ray = smoothstep(duty + 0.04, duty - 0.04, rx) * max(smoothstep(0.283, 0.292, r), hot) * smoothstep(len + 0.02, len - 0.02, r * (1.0 - 0.5 * zs));
    o = lerp(zd_cb(ki), float3(1.0, 1.0, 1.0), max(0.25 * glow * pulse * kp, 0.9 * hot)) * ray * (0.30 + 0.26 * en + 0.22 * glow + 0.12 * kp + 0.30 * lu);
    o = max(o, lerp(zd_ca(ki), float3(1.0, 1.0, 1.0), 0.5 * lu) * (0.95 * lu + 0.18 * dr) * smoothstep(0.283, 0.30, r));
    o = max(o, float3(1.0, 0.95, 0.80) * bulb);
    float rph = (sd - (r - R2 - 0.03) / 0.42) * 5.0;
    float rgk = clamp(floor(rph + 0.5), 0.0, 2.0);
    o = max(o, float3(1.0, 1.0, 1.0) * smoothstep(0.034, 0.016, abs(rph - rgk) * 0.084) * saturate(1.6 - sd));
}
s = o;
""")


# ================================================================= joinstars
# The sky is a row of cells, a sign in each, CW wide; cam is where the camera stands in cells: on S (this four bars'
# sign) but for the pan in over the first beat and the drop's whip (three cells, easing out). cell is the pixel's cell,
# k its sign, q the place in the sign's own box. n counts the beats into the four bars for the cell in front (the stops
# ignite st beats apart) and is past the end for every other cell, so a passing figure is whole.
# What is drawn, back to front: a soft two-colour glow (neb), the glyph's contour lines (gband; they move half a line
# a beat, so each beat's picture is the last one's negative) and the glyph itself in its colour (gcore: lit while the
# figure is drawn, blazing when it is whole), all of it held under full brightness so the figure on top stays the
# brightest thing; then the figure: fat white-hot lines and star discs, each inside a black keyline. sf fades a cell
# out towards its edges, so no seam crosses the screen in a pan.
_JOIN_HEAD = """float bt = zd_beats();
float pp = zd_pp();
float sd = zd_sd();
float en = smoothstep(0.35, 0.85, q22);
float dr = smoothstep(0.25, 0.55, q23);
float kp = sqrt(max(q1, 0.0));
float lu = exp(-sd * 1.6);
float cyc = floor(pp * 0.25);
float cbt = (pp - cyc * 4.0) * 4.0;
float S = zd_phr() * 4.0 + cyc + floor(q12 * 12.0) + q24 * 5.0;
float cam = S - (1.0 - smoothstep(0.0, 1.0, cbt)) - 3.0 * (1.0 - smoothstep(0.0, 1.5, sd));
float zm = 1.0 + 0.06 * kp + 0.08 * cos(1.5708 * zd_step(bt)) + 0.25 * lu;
float2 w = bc_rot(c - float2(0.0, 0.006 * sin(bt * 0.131 + 1.0)), 0.04 * sin(bt * 0.19635) + 0.075 * sin(1.5708 * zd_step(bt))) / zm;
float wx = w.x / 1.25 + cam;
float cell = floor(wx + 0.5);
float k = cell - 12.0 * floor(cell / 12.0);
float2 q = float2((wx - cell) * 1.25, w.y) / 0.235;
float front = step(abs(cell - S), 0.5);
float n = lerp(99.0, cbt, front);
"""
_JOIN_TAIL = """float done = saturate((n - (np - 1.0) * st) * 2.0);
float prog = saturate(n / ((np - 1.0) * st));
float pls = exp(-frac(n / st) * st * 2.2) * (1.0 - done);
float la = n - L * st;
float fl = exp(-la * 1.6);
float2 ef = q - pl;
float lr = length(ef);
float dd = sqrt(bd);
float r0 = 0.135 + 0.035 * kp + 0.08 * lu;
float2 orb = max(zd_orb(dd, r0), zd_orb(lr, r0 + 0.15 * fl) * saturate(fl * 8.0));
float spike = saturate(1.0 - (abs(ef.x) * abs(ef.y) * 500.0 + lr * (2.2 - 1.3 * fl))) * fl;
float sr = 0.07 + 2.6 * (1.0 - (1.0 - saturate(la)) * (1.0 - saturate(la)));
float sfade = saturate(1.0 - la) * step(la, 1.0) * (1.0 - done);
float ring = smoothstep(0.070, 0.020, abs(lr - sr)) * sfade;
float shock = exp(-abs(lr - sr) * 5.0) * smoothstep(sr + 0.05, sr - 0.6, lr) * sfade;
float dots = smoothstep(0.020, 0.008, abs(sqrt(dn) - 0.065)) * step(dn, 90.0) * (0.60 + 0.30 * kp);
float3 ca = zd_ca(k);
float3 cb = zd_cb(k);
float dg = zd_glyph(q / 1.12, k);
float gw = 0.10 + 0.03 * kp;
float gcore = smoothstep(gw, gw - 0.05, dg);
float go = max(dg - gw - 0.10, 0.0);
float gx = go * 2.2 - 0.5 * zd_step(bt) - 3.0 * lu;
float gb = frac(gx);
float gband = smoothstep(0.0, 0.10, gb) * smoothstep(0.56 + 0.08 * kp, 0.46 + 0.08 * kp, gb) * step(0.001, go) * exp(-go * 0.26);
float sf = smoothstep(2.66, 2.05, abs(q.x));
float tw = bc_hash(floor(w * 46.0 + float2(cam * 9.0, 0.0)));
float2 tf = frac(w * 46.0 + float2(cam * 9.0, 0.0)) - float2(0.5, 0.5);
float tiny = step(0.90, tw) * smoothstep(0.30, 0.05, length(tf)) * (0.35 + 0.65 * step(0.5, frac(tw * 37.0 + q28 * 0.618)) * q21 + 0.3 * kp);
float neb = exp(-dot(q, q) * 0.30);
float3 o = lerp(ca, cb, 0.5 + 0.5 * sin(q.x * 1.7 + q.y * 2.3 + bt * 0.3927)) * neb * (0.16 + 0.08 * prog + 0.05 * en + 0.08 * kp + 0.10 * pls + 0.16 * done * (0.4 + 0.6 * kp));
o = max(o, lerp(ca, cb, 0.5) * (0.55 * lu + 0.16 * dr));
o = max(o, lerp(cb, ca, step(0.5, frac(floor(gx) * 0.5))) * gband * (0.26 + 0.14 * prog + 0.12 * en + 0.26 * done + 0.22 * kp + 0.6 * dr));
o = max(o, ca * gcore * (0.42 + 0.16 * prog + 0.10 * kp + 0.24 * pls + done * (0.30 + 0.40 * kp)));
o *= sf;
o += float3(0.85, 0.90, 1.0) * tiny;
o += lerp(cb, float3(1.0, 1.0, 1.0), 0.3) * shock * 0.60;
float lcore = smoothstep(0.078 + 0.020 * kp, 0.048, dl);
float lglow = saturate(1.0 - dl / 0.24);
o *= 1.0 - 0.85 * max(smoothstep(0.20, 0.12, dl) * (1.0 - lcore), smoothstep(r0 * 1.75, r0 * 1.25, dd));
o = max(o, lerp(cb, float3(1.0, 1.0, 1.0), lcore * 0.9) * max(lcore, 0.40 * lglow * lglow) * (0.85 + 0.30 * kp));
o = max(o, lerp(ca, float3(1.0, 1.0, 1.0), 0.55) * orb.x * (0.9 + 0.3 * kp));
o = max(o, float3(0.80, 0.86, 1.0) * dots);
o = max(o, lerp(cb, float3(1.0, 1.0, 1.0), 0.35) * ring);
o = lerp(o, float3(1.0, 1.0, 1.0), saturate(orb.y + spike));
s = o;
"""


def _join_code():
    """The star loop, as light as it goes: a sign's stops are only its own (a guard on np, the same for every pixel of
    a cell), each one distance and two mins (bd the nearest lit star, dn the nearest still to come); a line is only
    worked out once the pen has reached it; the flare, the spikes and the rings are drawn once, for the newest star
    (pl, la)."""
    out = [_JOIN_HEAD, _stars_hlsl(), "float dl = 9.0;", "float bd = 99.0;", "float dn = 99.0;", "float2 pl = p0;",
           "float lit = 0.0;", "float d2 = 0.0;", "float2 e2 = float2(0.0, 0.0);", "float L = min(floor(n / st), np - 1.0);",
           "if (abs(q.x) < 1.6)", "{"]
    for i in range(NSTOP):
        out.append("    if (np > %d.5)" % i)
        out.append("    {")
        out.append("        lit = step(%d.0 * st, n);" % i)
        out.append("        e2 = q - p%d;" % i)
        out.append("        d2 = dot(e2, e2);")
        out.append("        bd = min(bd, d2 + 99.0 * (1.0 - lit));")
        out.append("        dn = min(dn, d2 + 99.0 * lit);")
        out.append("        pl = lerp(pl, p%d, step(abs(L - %d.0), 0.5));" % (i, i))
        out.append("    }")
    for i in range(NSTOP - 1):
        out.append("    if (n > %d.0 * st + 0.001 && np > %d.5)" % (i, i + 1))
        out.append("    {")
        out.append("        dl = min(dl, zd_seg(q, p%d, lerp(p%d, p%d, saturate((n - %d.0 * st) / st))) + 9.0 * (step(abs(j1 - %d.0), 0.5) + step(abs(j2 - %d.0), 0.5)));"
                   % (i, i, i + 1, i, i, i))
        out.append("    }")
    out.append("}")
    out.append(_JOIN_TAIL)
    return "".join(x if x.endswith("\n") else x + "\n" for x in out)


src("joinstars", "Join the stars", "a star sign's constellation as a join-the-dots in fat white-hot lines over the sign's glowing glyph: a star ignites with a flare and a shock ring on the beat and the line runs on; when the figure is whole the glyph blazes, then the sky turns to the next sign; the drop whips three signs along",
    ["zd_glyph", "zd_stars", "zd_clock", "zd_ink", "rot", "hash"], _join_code())

# ================================================================= signtunnel
# A tunnel tiled with the signs, in log-polar coordinates (lr = -log(r) in twelfths of a turn), so every tile is
# square at every depth and the tiles grow as they fly out at you. tr is how far we have flown, in rings: a steady
# drift and a surge on each beat (zd_step), and the drop's rush, six rings that ease in (6 q24 less what is still to
# come, so nothing jumps). ri the ring, fz how far through it (0 at its outer edge), sa the angle in twelfths with
# the rings laid like bricks and the tunnel turning a sign each bar; g the tile's own glyph coordinates (up is out).
# wv: a band of light that runs from the far end out past the rim on every beat; the tiles it passes blaze in their
# own colour at full strength (white-hot only on the drop: lu, dr), their glyphs turn dark (so they still read) and
# the grout between them closes (tl), so the lit ring is one shape. aa: a pixel in glyph units (the tiles get small
# far in), and the far end fades into a glow in the colour of this bar's sign, white-hot at its heart.
src("signtunnel", "Zodiac tunnel", "flying down a tunnel tiled with the twelve signs: the tiles rush out at you with a surge on every beat, a ring of light runs out of the far end each beat with the tiles it passes blazing, the tunnel turns a sign each bar and drifts for the second half of the phrase; the drop is a rush six rings deep with every tile white-hot",
    ["zd_glyph", "zd_clock", "zd_ink"],
    """float bt = zd_beats();
float pp = zd_pp();
float sd = zd_sd();
float en = smoothstep(0.35, 0.85, q22);
float kp = sqrt(max(q1, 0.0));
float lu = exp(-sd * 1.6);
float dr = smoothstep(0.25, 0.55, q23);
float ph = smoothstep(8.0, 9.0, pp) * (1.0 - smoothstep(15.0, 16.0, pp));
float2 p = c - float2(0.05 * sin(bt * 0.19635), 0.03 * sin(bt * 0.1309 + 1.0)) * (0.35 + 0.65 * ph);
p = p * (1.0 + 0.07 * kp + 0.25 * lu);
float r = max(length(p), 0.0004);
float lr = -log(r) * 1.9098593;
float tr = bt * 0.15 + zd_step(bt) * 0.40 + 6.0 * q24 - 6.0 * exp(-sd * 1.6) * step(0.5, q24);
float zt = lr + tr;
float ri = floor(zt);
float fz = frac(zt);
float sa = atan2(p.x, -p.y) * 1.9098593 + ri * 0.5 + zd_step(bt * 0.25);
float fa = frac(sa);
float k = floor(sa) + ri * 5.0;
k = k - 12.0 * floor(k / 12.0);
float2 g = float2(fa - 0.5, fz - 0.5) * 2.7;
float d = zd_glyph(g, k);
float aa = max(0.025, 0.006 / r);
float ink = smoothstep(0.13 + aa, 0.13 - aa, d);
float key = smoothstep(0.25 + aa, 0.25 - aa, d);
float ed = min(min(fa, 1.0 - fa), min(fz, 1.0 - fz)) * 2.7;
float tile = smoothstep(0.15, 0.15 + aa, ed);
float bph = frac(bt);
float wv = 8.5 - 9.8 * sqrt(bph);
float wave = exp(-abs(lr - wv) * 1.8) * (0.50 + 0.50 * en);
float lit = saturate(wave + 0.20 * kp * exp(-lr * 0.5) + 0.80 * lu + 0.20 * dr);
float tl = max(tile, smoothstep(0.50, 0.85, lit));
float3 ca = zd_ca(k);
float3 tc = lerp(ca, zd_cb(k), 0.2 + 0.2 * sin(bt * 0.3927 + ri * 1.3));
float3 o = lerp(lerp(tc * (0.30 + 0.22 * en + 0.18 * kp), lerp(tc, float3(1.0, 1.0, 1.0), saturate(0.90 * lu + 0.25 * dr)), lit), float3(0.0, 0.0, 0.0), key);
o = lerp(o, lerp(float3(1.0, 1.0, 1.0) * (0.60 + 0.40 * en), ca * 0.18, smoothstep(0.4, 0.8, lit)), ink) * tl;
float kc = zd_bar() + floor(q12 * 12.0) + q24 * 5.0;
kc = kc - 12.0 * floor(kc / 12.0);
float3 core = lerp(zd_cb(kc) * (0.75 + 0.25 * kp), float3(1.0, 1.0, 1.0), saturate(exp(-r * 32.0) * (1.2 + 0.6 * kp) + lu));
s = lerp(core, o, smoothstep(0.02, 0.07, r));
""")


# ---- what they cost (mixer_costs.py's scale; estimates held to the code until the Mac measures them with perf.sh:
# starsign and zodiacwheel one glyph a pixel (about five strokes) and some polar maths, like reticle; joinstars up to
# eleven stars, the lines drawn so far and a glyph, a little under the constellations source). Set here, not in
# mixer_costs.py, so this file can be merged without touching a table others are editing; move them there when they
# are measured.
try:
    import mixer_costs as _mc
    for _k, _v in (("starsign", 0.8), ("zodiacwheel", 0.8), ("joinstars", 1.8), ("signtunnel", 0.8)):
        _mc.COSTS["sources"].setdefault(_k, _v)
except ImportError:
    pass


# ================================================================= the preview (python3 mixer_parts/zodiac.py out.png)
def _preview(path):
    """The twelve glyphs (top two rows) and star maps (bottom two) as this file has them, drawn with numpy."""
    import numpy as np
    from PIL import Image
    N = 180
    ys, xs = np.mgrid[0:N, 0:N]
    X = (xs + 0.5) / N * 2.4 - 1.2
    Y = (ys + 0.5) / N * 2.4 - 1.2

    def seg(px, py, ax, ay, bx, by):
        pax, pay, bax, bay = px - ax, py - ay, bx - ax, by - ay
        h = np.clip((pax * bax + pay * bay) / max(bax * bax + bay * bay, 1e-6), 0, 1)
        return np.hypot(pax - bax * h, pay - bay * h)

    def stroke(st, px, py):
        if st[0] == "seg":
            return seg(px, py, *st[1:])
        if st[0] == "ring":
            return np.abs(np.hypot(px - st[1], py - st[2]) - st[3])
        if st[0] == "arc":
            am, ha = math.radians((st[4] + st[5]) / 2.0), math.radians((st[5] - st[4]) / 2.0)
            qx, qy = px - st[1], py - st[2]
            wx, wy = qx * math.cos(am) + qy * math.sin(am), np.abs(qx * math.sin(am) - qy * math.cos(am))
            return np.where(math.sin(ha) * wx > math.cos(ha) * wy, np.abs(np.hypot(qx, qy) - st[3]),
                            np.hypot(wx - math.cos(ha) * st[3], wy - math.sin(ha) * st[3]))
        if st[0] == "zig":
            amp, per, hw = st[1:]
            cf = 1.0 / math.sqrt(1.0 + (4.0 * amp / per) ** 2)
            return np.hypot(np.maximum(np.abs(px) - hw, 0), (py - amp * (4 * np.abs(np.mod(px / per, 1.0) - 0.5) - 1)) * cf)
        if st[0] == "rep":
            x0, pitch, n, inner = st[1:]
            return stroke(inner, px - x0 - pitch * np.clip(np.floor((px - x0) / pitch + 0.5), 0, n - 1), py)

    sheet = np.zeros((4 * N, 6 * N), np.float32)
    for k, (name, fold, strokes) in enumerate(GLYPHS):
        d = np.full((N, N), 9.0)
        for sx, sy in ([(1, 1), (-1, -1)] if fold == "pt" else [(1, 1)]):
            px, py = X * sx, Y * sy
            if fold in ("x", "xy"):
                px = np.abs(px)
            if fold == "xy":
                py = np.abs(py)
            if fold == "rows":
                py = np.abs(py) - 0.37
            if fold == "diag":
                px, py = np.where(X + Y > 0, -Y, X), np.where(X + Y > 0, -X, Y)
            for st in strokes:
                d = np.minimum(d, stroke(st, px, py))
        sheet[(k // 6) * N:(k // 6 + 1) * N, (k % 6) * N:(k % 6 + 1) * N] = np.clip((0.115 - d) / 0.02, 0, 1)
    for k, (name, pts, jumps) in enumerate(STARS):
        d = np.full((N, N), 9.0)
        for i in range(len(pts) - 1):
            if i not in jumps:
                d = np.minimum(d, seg(X, Y, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))
        v = np.clip((0.02 - d) / 0.02, 0, 1) * 0.6
        for x, y in pts:
            v = np.maximum(v, np.clip((0.07 - np.hypot(X - x, Y - y)) / 0.02, 0, 1))
        sheet[(2 + k // 6) * N:(3 + k // 6) * N, (k % 6) * N:(k % 6 + 1) * N] = v
    Image.fromarray((sheet * 255).astype(np.uint8)).save(path)


if __name__ == "__main__":
    import sys
    _preview(sys.argv[1] if len(sys.argv) > 1 else "zodiac_preview.png")
