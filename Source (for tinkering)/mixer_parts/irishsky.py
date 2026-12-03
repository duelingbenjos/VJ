"""Mixer SOURCES for the cosmos with an Irish angle (3 Dec 2026, Benji: "another kind of space / star field, flying
through space ... we don't have cosmos represented").

    whirlpool  Lord Rosse's drawing of the Whirlpool galaxy (M51), made in April 1845 with the Leviathan of Parsonstown,
               the six-foot telescope at Birr Castle, Co. Offaly: the first spiral anyone saw. The engraving's stipple on
               warm paper, the arms turning a notch each bar; on the drop the pencil melts into Hubble's photograph of
               the same galaxy (2005), and over the phrase the drawing comes back, the pencil running back along the arms
    orbit      Ireland from orbit at night, from NASA's Black Marble (VIIRS night lights): Earth's limb in deep blue, then
               a fall over the phrase to County Kilkenny, the town lights where they are (the names on the towns' own
               coordinates), landing on the Brown Mountain (Reevanagh, Coolcullen, north Kilkenny: 52.7275 N, 7.1228 W)
               on bar 1, where the venue's diamond of lights waits; LIVE FROM THE BROWN MOUNTAIN for a bar, then back up
    constellations  the real sky over the Brown Mountain at midnight going into 24 Dec 2026 (NASA's Deep Star Map turned
               to the venue's sky that night; the bright stars from the Yale Bright Star Catalogue, in their own colours),
               a camera touring nine figures, one a phrase: the Plough drawn as an old horse plough on its seven stars,
               and invented ones for the four suits (a club on Leo, a spade on Orion, a heart on Auriga, Pegasus's Great
               Square as the diamond), the owl (Castor and Pollux its eyes), the heel (Taurus, its tip on Aldebaran), the
               hurl (along Perseus) and the Queen (down Cassiopeia's W). The lines draw star to star on the kicks, the
               traced picture fades in over the phrase, and on the drop the whole figure flashes into view and flares

THE PART CONTRACT at the top of mixer.py holds, except one thing, on purpose: these sources do not sit on black. The
party room will not be dark (Benji, 3 Dec: dark palettes "will appear like nothing"), so they fill the frame with
midtones (warm paper, a deep blue night) while keeping the whole picture's mean brightness under about 8% of white in
linear light, so the reaction layer's capped pop (30%) stays under the flash threshold. The kick, snare and hats drive
small things (a glow at the core, a ring from a town, a pen point, a meteor, glints); the bar moves things a notch;
large changes are slow (the melt over a bar, the fall over a phrase, the glide between stations over a bar and a half).
Measured on the rig alone and under crt, hologram, teletext, causeway and trails: 0-1 flashes a second.

Images (public domain; listed in "ARTWORK SOURCES.txt"), one sheet a source (one texture unit, front or back):
textures/bc_skyrosse.png (File:Whirlpool by lord rosse.jpg and File:Messier51 sRGB.jpg, registered nucleus to nucleus);
textures/bc_skyorbit.png (NASA Black Marble 2016 through GIBS, two crops; the venue's diamond from bc_bmd.png; a strip of
NASA SVS's Deep Star Maps 2020); textures/bc_skystars.png (the Deep Star Map resampled to the venue's sky; nine figures'
line art, traced from a photographed plough (PD) and hurley (CC0) and the pack's own CC0/PD cut-outs: the Cloisters
queen, the barn owl's face, the stiletto, the 19th-century pips). The tracings' coordinates, the star fits and the sheet
scripts are with the 3 Dec notes (design.py, make_stars.py, make_orbit.py, make_rosse.py). Words on screen: only County
Kilkenny town names and the approved line LIVE FROM THE BROWN MOUNTAIN (orbit); the engraving's star numbers are painted
out; no constellation is named.
"""
from mixer import _indent

NEEDS = {
    # the whirlpool sheet (2048 x 2914): two cells of 2048 x 1457 over the same sky, the photograph on top, the drawing
    # below (R the ink, G the ink blurred). q in fractions of a cell; M51's nucleus at (0.4610, 0.4835), NGC 5195's at
    # (0.8302, 0.3611); the cell is 1.4056 times as wide as it is tall
    "skr_sheet": """sampler sampler_fc_bc_skyrosse;
float3 skr_photo(float2 q)
{
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.001, 0.001), float2(0.999, 0.999));
    return lerp(float3(0.055, 0.078, 0.078), tex2D(sampler_fc_bc_skyrosse, float2(q.x, q.y * 0.5)).xyz, inb);
}
float2 skr_ink(float2 q)
{
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.001, 0.001), float2(0.999, 0.999));
    return tex2D(sampler_fc_bc_skyrosse, float2(q.x, 0.5 + q.y * 0.5)).xy * inb;
}
""",
    # the orbit sheet (2048 x 2048; see make_orbit.py in the 3 Dec notes): A, the top half, Black Marble 52 W..44 E, 74 N..26 N;
    # B, the bottom-left quarter, Ireland 11 W..5 W, 55.5 N..51.2 N at 500 m; C, the bottom-right quarter: the venue's
    # diamond (0.5..0.75, 0.5..0.75), eight town names (strips 0.75..1 across, 64 px a strip from y 1024 px), the line
    # LIVE FROM THE BROWN MOUNTAIN (1024 x 128 from y 1536 px) and the Cygnus star strip (1024 x 384 from y 1664 px).
    # sko_earth(lat, lon, fine): the night Earth there (B where it covers, by fine; A elsewhere; dark sea outside A)
    "sko_sheet": """sampler sampler_fc_bc_skyorbit;
float3 sko_tex(float2 t)
{
    return tex2D(sampler_fc_bc_skyorbit, t).xyz;
}
float3 sko_fine(float2 ub)
{
    return sko_tex(float2(clamp(ub.x, 0.001, 0.999) * 0.5, 0.5 + clamp(ub.y, 0.001, 0.999) * 0.5));
}
float3 sko_earth(float la, float lo, float fine, float soft)
{
    float2 ua = float2((lo + 52.0) / 96.0, (74.0 - la) / 96.0);
    float ina = step(0.0, ua.x) * step(ua.x, 1.0) * step(0.0, ua.y) * step(ua.y, 0.5);
    float3 e = lerp(float3(0.01, 0.01, 0.03), sko_tex(clamp(ua, float2(0.0005, 0.0005), float2(0.9995, 0.4995))), ina);
    float2 ub = float2((lo + 11.0) / 6.0, (55.5 - la) / 4.3);
    float inb = smoothstep(0.0, 0.02, min(min(ub.x, 1.0 - ub.x), min(ub.y, 1.0 - ub.y)));
    float2 o1 = float2(0.00060, 0.00035) * soft;
    float2 o2 = float2(-0.00035, 0.00060) * soft;
    float3 eb = (sko_fine(ub + o1) + sko_fine(ub - o1) + sko_fine(ub + o2) + sko_fine(ub - o2)) * 0.25;
    return lerp(e, eb, inb * fine);
}
""",
    # the constellations sheet (3072 x 4096): the sky disc on top (stereographic from the zenith, x east, y north, out to
    # altitude 3 deg: r = tan(43.5 deg) = 0.94896 at the edge), three figure cells of 1024 below, three figures to a cell,
    # one a channel. sks_seg(d, a, b, t): (angular distance from d to the arc a -> a + t (b - a), distance to its moving end)
    "sks_sheet": """sampler sampler_fc_bc_skystars;
float3 sks_sky(float3 d)
{
    float2 st = d.xy / ((1.0 + max(d.z, -0.6)) * 0.94896);
    float2 t = clamp(float2(0.5 + 0.5 * st.x, 0.5 - 0.5 * st.y), float2(0.0003, 0.0003), float2(0.9997, 0.9997));
    return tex2D(sampler_fc_bc_skystars, float2(t.x, t.y * 0.75)).xyz * (1.0 - smoothstep(0.985, 1.0, length(st)));
}
float sks_cell(float3 d, float3 cf, float3 rf, float3 uf, float e, float cell, float chan)
{
    float z = max(dot(d, cf), 0.05);
    float2 p = float2(dot(d, rf), dot(d, uf)) / (z * e);
    float inb = step(abs(p.x), 1.0) * step(abs(p.y), 1.0) * step(0.3, dot(d, cf));
    float2 t = clamp(float2(0.5 + 0.5 * p.x, 0.5 - 0.5 * p.y), float2(0.002, 0.002), float2(0.998, 0.998));
    float3 v = tex2D(sampler_fc_bc_skystars, float2((cell + t.x) / 3.0, 0.75 + t.y * 0.25)).xyz;
    return dot(v, float3(1.0 - step(0.5, chan), step(0.5, chan) * (1.0 - step(1.5, chan)), step(1.5, chan))) * inb;
}
float2 sks_seg(float3 d, float3 a, float3 b, float t)
{
    float3 m = normalize(lerp(a, b, max(t, 0.02)));
    float3 x = cross(a, b);
    float xl = length(x);
    float3 n = x / max(xl, 0.000001);
    float h = abs(dot(d, n));
    float along = step(0.0, dot(cross(a, d), n)) * step(0.0, dot(cross(d, m), n)) * step(0.000001, xl);
    float e = min(length(d - a), length(d - m));
    return float2(lerp(e, h, along) + (1.0 - step(0.001, t)) * 10.0, length(d - m));
}
""",
}
NEED_DEPS = {}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= whirlpool
# The picture: the cell 1.06 screen widths across (breathing 6% over the phrase), M51's nucleus a little left of the
# middle. It turns about the nucleus a 32nd of a turn on each bar (eased over the bar's first fifth; the kick count with
# no tempo). The drawing: the ink as graphite on warm paper, boiling slightly at 8 frames a second like a hand-drawn
# film, the paper mottled and darker at the edges. The photograph: Hubble's colours, its black sky lifted to deep blue.
# The drop (the app's bar 1, which it puts on each drop it hears; bars since then = bt_bars): the drawing melts into
# the photograph over the first bar, from the nucleus outwards along the arms, the paper sagging and dripping at the
# front; the photograph holds to bar 5; then the pencil comes back over bars 5-15, from the outside in. With no tempo the
# drop's own envelope times it. The kick: a warm glow at the core. The snare: NGC 5195, the companion, flares blue-white.
# The hats: glints in the arms (a few cells of a fine grid, more with the tops up).
src("whirlpool", "Rosse's Whirlpool", "Lord Rosse's 1845 drawing of the Whirlpool galaxy on warm paper, arms turning a notch a bar, melting into Hubble's photograph on the drop",
    "new (cosmos): Lord Rosse's drawing (Birr Castle, 1845) and Hubble's M51 (2005)",
    ["skr_sheet", "rot", "hash"],
    """float nb = bt_lock > 0.0 ? bt_beats * 0.25 : (q2 - q1) * 0.25;
float turn = -(floor(nb) + smoothstep(0.0, 0.2, frac(nb))) * 0.19635;
float dsec = q24 > 0.5 ? 1.154 * -log(max(q23, exp(-69.0))) : 99.0;
float dbar = bt_lock > 0.0 ? bt_bars + bt_barpos * 0.25 : dsec * 0.725;
float melt = smoothstep(0.0, 1.0, dbar) * (1.0 - smoothstep(5.0, 15.0, dbar));
float zoom = 1.06 + 0.06 * sin(bt_phrasepos * 0.3927 + q12 * 6.0);
float2 cn = float2(-0.05, 0.01);
float2 p = bc_rot(c - cn, turn) / zoom;
float rr = length(p);
float th = atan2(p.y, p.x);
float arm = 0.5 + 0.5 * sin(2.0 * th + 7.0 * log(rr + 0.02));
float nz = tex2D(sampler_noise_lq, p * 2.3 + float2(0.37, 0.11)).x;
float front = rr * (0.80 + 0.35 * arm) + 0.10 * nz;
float w = 1.0 - smoothstep(melt * 0.95 - 0.08, melt * 0.95, front);
float drip = w * (1.0 - w) * 4.0 * step(0.02, melt) * step(melt, 0.98);
float2 q = float2(0.4610, 0.4835) + float2(p.x, p.y * 1.4056);
float2 jit = (float2(bc_hash(float2(floor(q11 * 8.0), 1.3)), bc_hash(float2(floor(q11 * 8.0), 7.1))) - float2(0.5, 0.5)) * 0.0012;
float2 qd = q + jit + float2(0.0, -0.035 * drip * (0.6 + 0.8 * tex2D(sampler_noise_lq, float2(p.x * 9.0, 0.3)).x));
float2 ink = skr_ink(qd);
float2 uvp = c / aspect.xy;
float mot = tex2D(sampler_noise_lq, uvp * 0.9 + float2(0.21, 0.63)).x * 0.6 + tex2D(sampler_noise_lq, uvp * 3.1 + float2(0.5, 0.2)).y * 0.4;
float vig = 1.0 - 0.45 * smoothstep(0.30, 0.75, length(c * float2(1.0, 1.5)));
float3 paper = float3(0.42, 0.33, 0.225) * (0.86 + 0.20 * mot) * vig;
float3 graphite = float3(0.10, 0.085, 0.08);
float3 drawn = lerp(paper, graphite, saturate((ink.x - 0.12) * 1.25 + ink.y * 0.06));
drawn = lerp(drawn, drawn * float3(0.80, 0.70, 0.62), drip);
float3 ph = skr_photo(q + float2(0.0, -0.02 * drip));
float pl = dot(ph, float3(0.30, 0.55, 0.15));
float3 photo = ph * 0.82 + float3(0.035, 0.045, 0.22) * (1.0 - saturate(pl * 2.0)) * (0.75 + 0.25 * vig);
float3 o = lerp(drawn, photo, w);
float2 pc = (c - cn) / zoom;
o += float3(1.0, 0.78, 0.50) * (0.10 + 0.30 * q1) * exp(-dot(pc, pc) / 0.0018) * (0.5 + 0.5 * w);
float2 cc = cn + bc_rot(float2(0.3692, -0.0870) * zoom, -turn);
float2 dc = c - cc;
o += float3(0.70, 0.82, 1.0) * (0.06 + 0.40 * q19) * exp(-dot(dc, dc) / 0.0010);
float2 gq = floor(q * float2(150.0, 107.0));
float gl = step(0.985 - 0.012 * q29, bc_hash(gq + float2(q28 * 0.37, 0.0))) * q21 * saturate(ink.y * 2.0 + w * pl * 3.0);
float2 gf = frac(q * float2(150.0, 107.0)) - float2(0.5, 0.5);
o += lerp(float3(1.0, 0.85, 0.55), float3(0.85, 0.92, 1.0), w) * gl * 0.55 * smoothstep(0.30, 0.0, length(gf));
s = o;
""")


# ================================================================= orbit
# The camera always looks at the venue (the frame: the Earth's centre at the origin, x east, y north, z up at the venue,
# so the venue is (0, 0, 6371 km)), from D km away at el degrees above its horizon, heading hd east of north. Over the
# phrase (Bog Couture.app's beat clock; 22 s a cycle with no tempo), g runs 1 -> 0 -> 1: landed for bars 1-1.5, back up
# to orbit over bars 1.5-4, then the fall over bars 4-16 (a lurch on each bar: 55% of it moves in the bar's first
# half), landing on bar 1 of the next phrase, where the app puts each drop. D goes 3500 km -> 45 km (log), el 24 -> 90
# (straight down from about 120 km), hd 38 -> 0 (north up by the county view). Each pixel's ray meets the sphere (or
# not: then space, the Cygnus Milky Way on deep indigo, and the atmosphere as a deep blue glow round the limb with the
# airglow's thin green line); the hit point's latitude and longitude read the Black Marble (Ireland's own crop below
# 2500 km, softened over four taps close in), its night lifted to deep blue, haze towards the limb. The kick: a ring
# runs out from one of eight County Kilkenny towns, the next town on the next kick (seen below 250 km). The snare: the
# venue's diamond flares and rings. The hats: the city lights twinkle. The drop: the diamond swells and a ring of light
# runs out across the county. Town names (on the towns' own coordinates, which the Black Marble's lights match to
# within 0.6 km; Ballyragget's lit creamery sits 1.6 km off its town) come in from 110 km down and clear away on the
# landing, where the approved line LIVE FROM THE BROWN MOUNTAIN shows on a dark strap under the diamond for a bar.
_ORB_TOWNS = [(-8.749, -8.398), (-5.929, 8.510), (-14.122, 6.803), (3.901, -11.029), (6.647, -5.122), (-18.550, 0.503),
              (-0.974, -22.361), (-18.109, -20.304)]   # KILKENNY CASTLECOMER BALLYRAGGET GOWRAN PAULSTOWN FRESHFORD THOMASTOWN CALLAN (km east, north of the venue on the sphere)
_orb_rings = "".join("float2 tw%(i)d = float2(%(x).3f, %(y).3f);\nfloat td%(i)d = length(hp.xy - tw%(i)d);\npings += (1.0 - step(0.5, abs(kt - %(i)d.0))) * exp(-(td%(i)d - rr) * (td%(i)d - rr) / (rw * rw));\n"
                     % dict(i=i, x=x, y=y) for i, (x, y) in enumerate(_ORB_TOWNS))
_orb_labels = "".join("""float3 lv%(i)d = float3(%(x).3f, %(y).3f, 6370.98) - cam;
float2 ls%(i)d = float2(dot(lv%(i)d, rt), -dot(lv%(i)d, up)) / (dot(lv%(i)d, fw) * 1.15);
float2 lq%(i)d = (c - ls%(i)d - float2(0.008, -0.009)) / float2(0.136, 0.017);
float lb%(i)d = step(0.0, lq%(i)d.x) * step(lq%(i)d.x, 1.0) * step(0.0, lq%(i)d.y) * step(lq%(i)d.y, 1.0);
luv = lerp(luv, float2(0.75 + lq%(i)d.x * 0.25, (1024.0 + (%(i)d.0 + lq%(i)d.y) * 64.0) / 2048.0), lb%(i)d);
lin = max(lin, lb%(i)d);
tdot = max(tdot, smoothstep(0.0050, 0.0028, length(c - ls%(i)d)));
""" % dict(i=i, x=x, y=y) for i, (x, y) in enumerate(_ORB_TOWNS))
src("orbit", "Orbit to the Brown Mountain", "Ireland from orbit at night (NASA's Black Marble): Earth's limb, a fall over the phrase to County Kilkenny's town lights, landing on the Brown Mountain on bar 1",
    "new (cosmos): NASA Black Marble 2016 night lights; the venue's own diamond",
    ["sko_sheet", "hash"],
    """float pp = bt_lock > 0.0 ? bt_phrasepos : frac(q11 / 22.0 + q12) * 16.0;
float fstep = (floor(pp) - 4.0 + smoothstep(0.0, 0.5, frac(pp))) / 12.0;
float g = pp < 1.5 ? 1.0 : (pp < 4.0 ? 1.0 - smoothstep(1.5, 4.0, pp) : saturate(0.45 * (pp - 4.0) / 12.0 + 0.55 * fstep));
float dist = 3500.0 * pow(0.012857, g);
float el = (24.0 + 66.0 * smoothstep(0.05, 0.85, g)) * 0.0174533;
float hd = 0.6632 * (1.0 - smoothstep(0.2, 0.9, g));
float3 hz = float3(sin(hd), cos(hd), 0.0);
float3 cam = float3(0.0, 0.0, 6371.0) + dist * (float3(0.0, 0.0, sin(el)) - cos(el) * hz);
float3 fw = cos(el) * hz - float3(0.0, 0.0, sin(el));
float3 rt = float3(cos(hd), -sin(hd), 0.0);
float3 up = cross(rt, fw);
float3 dir = normalize(fw + (rt * c.x - up * c.y) * 1.15);
float bq = dot(cam, dir);
float disc = bq * bq - (dot(cam, cam) - 40589641.0);
float th = -bq - sqrt(max(disc, 0.0));
float3 hp = cam + dir * th;
float hmin = (bq < 0.0 ? length(cam - dir * bq) : length(cam)) - 6371.0;
float hit = saturate(-hmin / (length(cam) * 0.0010) + 0.5) * step(0.0, -bq);
float3 pe = (hp.x * float3(0.123996, 0.992283, 0.0) + hp.y * float3(-0.789623, 0.098672, 0.605607) + hp.z * float3(0.600933, -0.075093, 0.795764)) / 6371.0;
float la = asin(clamp(pe.z, -1.0, 1.0)) * 57.29578;
float lo = atan2(pe.y, pe.x) * 57.29578;
float land = smoothstep(0.80, 1.0, g);
float3 bm = sko_earth(la, lo, smoothstep(2500.0, 1200.0, dist), smoothstep(200.0, 60.0, dist));
float lights = saturate(dot(bm, float3(0.4, 0.4, 0.2)) * 3.0 - 0.40);
float twk = bc_hash(floor(c * 95.0) + float2(q28 * 0.71, 3.0));
float3 earth = bm * (1.25 - 0.45 * land * lights + 0.9 * lights * q21 * step(0.55, twk)) + float3(0.026, 0.050, 0.205);
float cosi = saturate(-dot(dir, hp / 6371.0));
earth = lerp(earth, float3(0.10, 0.20, 0.52), 0.85 * pow(1.0 - cosi, 5.0));
float rr = 0.5 + 3.5 * (1.0 - q1);
float rw = max(0.18, dist * 0.0025);
float kt = q2 - 8.0 * floor(q2 / 8.0);
float pings = 0.0;
""" + _orb_rings + """earth += float3(1.0, 0.80, 0.45) * pings * q1 * 0.5 * smoothstep(250.0, 120.0, dist);
float sr = 1.0 + 30.0 * (1.0 - q23);
earth += float3(0.55, 0.75, 1.0) * exp(-(length(hp.xy) - sr) * (length(hp.xy) - sr) / (rw * rw * 2.0)) * q23 * 0.35 * smoothstep(400.0, 150.0, dist);
float az = atan2(dir.x, dir.y);
float2 su = float2(abs(frac(az * 0.30 + 0.25) * 2.0 - 1.0), clamp(0.55 - asin(clamp(dir.z, -1.0, 1.0)) * 1.1, 0.01, 0.99));
float3 st = sko_tex(float2(0.5 + su.x * 0.5, 0.8125 + su.y * 0.1875));
float hpos = max(hmin, 0.0);
float3 space = float3(0.030, 0.036, 0.150) + st * 0.65 + float3(0.10, 0.22, 0.60) * exp(-hpos / 90.0) * 0.9 + float3(0.25, 0.55, 0.20) * exp(-(hpos - 95.0) * (hpos - 95.0) / 60.0) * 0.35;
float3 o = lerp(space, earth, hit);
float2 luv = float2(0.75, 0.5);
float lin = 0.0;
float tdot = 0.0;
""" + _orb_labels + """float lmask = sko_tex(luv).x * lin;
float lsh = sko_tex(luv + float2(-0.0012, -0.0012)).x * lin;
float lvis = smoothstep(110.0, 75.0, dist) * smoothstep(0.0, 0.06, g) * (pp < 1.5 ? 1.0 - smoothstep(0.05, 0.3, pp) : 1.0);
o = lerp(o, o * 0.35, lsh * lvis * 0.8);
o = lerp(o, float3(0.98, 0.92, 0.80), lmask * lvis * 0.9);
o += float3(1.0, 0.85, 0.55) * tdot * lvis * 0.5;
float sz = (0.045 + 0.23 * land) * (1.0 + 0.25 * q23);
float2 dq = c / sz + float2(0.5, 0.5);
float din = step(0.0, dq.x) * step(dq.x, 1.0) * step(0.0, dq.y) * step(dq.y, 1.0);
float3 led = sko_tex(float2(0.5, 0.5) + clamp(dq, float2(0.002, 0.002), float2(0.998, 0.998)) * 0.25) * din;
float da = atan2(dq.y - 0.47, dq.x - 0.5) / 6.28318 + 0.5;
float beat4 = bt_lock > 0.0 ? bt_barpos * 0.25 : frac((q2 - q1) * 0.25);
float chase = 0.45 + 0.55 * exp(-frac(da - beat4) * 6.0);
o = max(o, led * 2.0 * chase * (0.85 + 0.6 * q19 + 0.4 * q23));
float sring = length(c) - sz * (0.75 + 2.5 * (1.0 - q19));
o += float3(0.85, 0.90, 1.0) * exp(-sring * sring / 0.000025) * q19 * 0.45;
float2 sl = (c - float2(-0.25, 0.150)) / float2(0.50, 0.0625);
float slb = step(0.0, sl.x) * step(sl.x, 1.0) * step(0.0, sl.y) * step(sl.y, 1.0);
float slm = sko_tex(float2(0.5 + clamp(sl.x, 0.0, 1.0) * 0.5, (1536.0 + clamp(sl.y, 0.0, 1.0) * 128.0) / 2048.0)).x * slb;
float slv = pp < 1.6 ? smoothstep(0.25, 0.5, pp) * (1.0 - smoothstep(1.2, 1.6, pp)) : 0.0;
float strap = smoothstep(0.05, 0.0, abs(c.y - 0.181) - 0.034) * smoothstep(0.05, 0.0, abs(c.x) - 0.27);
o = lerp(o, o * 0.30 + float3(0.01, 0.015, 0.04), strap * slv * 0.85);
o = lerp(o, float3(1.0, 0.94, 0.84), slm * slv * 0.92);
s = o;
""")


# ================================================================= constellations
# the nine stations, made by the notes' make_stars.py from design.py (the sky of 24 Dec 2026, 00:00 GMT, at the venue;
# vectors in the local frame: x east, y north, z up). Each: name, figure plane centre cf / right rf / up uf, half-extent E,
# the camera's half-tan tanh, colour, stars (vector, colour from B-V, V magnitude, HR), lines (HR pairs, in drawing order)
_SKY_URSIDS = (0.18474, 0.71766, 0.67145)   # the Ursid radiant (RA 14h 28m, Dec +75.8): the shower peaks about 22 Dec
_SKY_ST = [
    dict(name='plough', cf=(0.53545, 0.56915, 0.62399), rf=(-0.40769, -0.47287, 0.78115), uf=(-0.73965, 0.67266, 0.02116), E=0.3001, tanh=0.3539, colour=(1.00, 0.78, 0.30),
         stars={4301: ((0.46961, 0.47308, 0.74543), (1.00, 0.86, 0.75), 1.79), 4295: ((0.54805, 0.43009, 0.71740), (0.78, 0.85, 1.00), 2.37), 4554: ((0.59315, 0.51510, 0.61874), (0.79, 0.85, 1.00), 2.44), 4660: ((0.53996, 0.57354, 0.61603), (0.81, 0.87, 1.00), 3.31), 4905: ((0.53320, 0.64201, 0.55093), (0.78, 0.85, 1.00), 1.77), 5054: ((0.51900, 0.69476, 0.49794), (0.79, 0.86, 1.00), 2.27), 5191: ((0.55595, 0.73192, 0.39397), (0.73, 0.82, 1.00), 1.86)},
         lines=[(5191, 5054), (5054, 4905), (4905, 4660), (4660, 4554), (4554, 4295), (4295, 4301), (4301, 4660)]),
    dict(name='club', cf=(0.89521, -0.00323, 0.44563), rf=(0.26668, -0.79729, -0.54149), uf=(-0.35705, -0.60358, 0.71288), E=0.2680, tanh=0.4377, colour=(0.35, 1.00, 0.55),
         stars={3873: ((0.80448, -0.10567, 0.58450), (1.00, 0.92, 0.84), 2.98), 4057: ((0.88439, -0.05266, 0.46378), (1.00, 0.85, 0.72), 2.61), 3982: ((0.90119, -0.17966, 0.39444), (0.75, 0.83, 1.00), 1.35), 3980: ((0.90635, -0.20360, 0.37023), (1.00, 0.79, 0.63), 4.37), 4359: ((0.95844, 0.07271, 0.27588), (0.78, 0.85, 1.00), 3.34), 4247: ((0.81112, 0.20546, 0.54760), (1.00, 0.87, 0.76), 3.83), 4031: ((0.85832, -0.02101, 0.51269), (0.91, 0.93, 1.00), 3.44), 3905: ((0.80279, -0.05894, 0.59335), (1.00, 0.83, 0.70), 3.88)},
         lines=[(3873, 4057), (4057, 3982), (3982, 3980), (3980, 4359), (4359, 4247), (4247, 4031), (4031, 3905), (3905, 3873)]),
    dict(name='owl', cf=(0.43968, -0.28182, 0.85280), rf=(0.73775, -0.42822, -0.52188), uf=(-0.51226, -0.85861, -0.01963), E=0.1004, tanh=0.1919, colour=(1.00, 0.62, 0.20),
         stars={2930: ((0.40967, -0.22567, 0.88388), (0.97, 0.96, 1.00), 4.90), 3149: ((0.51882, -0.28913, 0.80450), (1.00, 0.85, 0.73), 4.94), 3067: ((0.49144, -0.32168, 0.80932), (0.82, 0.87, 1.00), 4.97), 2985: ((0.47071, -0.37133, 0.80034), (1.00, 0.89, 0.80), 3.57), 2821: ((0.39402, -0.34874, 0.85037), (1.00, 0.87, 0.76), 3.79), 2891: ((0.40757, -0.27388, 0.87114), (0.80, 0.86, 1.00), 1.98), 2990: ((0.45923, -0.31649, 0.83002), (1.00, 0.87, 0.77), 1.14)},
         lines=[(2930, 3149), (3149, 3067), (3067, 2985), (2985, 2821), (2821, 2930), (2821, 2891), (2821, 2990)]),
    dict(name='spade', cf=(-0.02910, -0.79013, 0.61225), rf=(-0.99958, 0.02382, -0.01677), uf=(0.00133, 0.61248, 0.79049), E=0.2264, tanh=0.3758, colour=(0.55, 0.80, 1.00),
         stars={1879: ((-0.02162, -0.67897, 0.73385), (0.73, 0.82, 1.00), 3.54), 1790: ((-0.06533, -0.72193, 0.68888), (0.72, 0.81, 1.00), 1.64), 1567: ((-0.19917, -0.75283, 0.62736), (0.73, 0.82, 1.00), 3.72), 1520: ((-0.23648, -0.80579, 0.54293), (0.74, 0.82, 1.00), 4.02), 1560: ((-0.20458, -0.83241, 0.51502), (0.88, 0.91, 1.00), 4.39), 1666: ((-0.14069, -0.83807, 0.52711), (0.83, 0.88, 1.00), 2.79), 1735: ((-0.09835, -0.85814, 0.50391), (0.75, 0.83, 1.00), 3.60), 1784: ((-0.07088, -0.86845, 0.49069), (1.00, 0.88, 0.79), 4.14), 1899: ((-0.02128, -0.85357, 0.52055), (0.71, 0.81, 1.00), 2.77), 1931: ((-0.00678, -0.82227, 0.56906), (0.71, 0.81, 1.00), 3.81), 2227: ((0.14913, -0.84833, 0.50804), (1.00, 0.82, 0.67), 3.98), 2061: ((0.06476, -0.70933, 0.70189), (1.00, 0.74, 0.51), 0.50)},
         lines=[(1879, 1790), (1790, 1567), (1567, 1520), (1520, 1560), (1560, 1666), (1666, 1735), (1735, 1784), (1784, 1899), (1899, 1931), (1931, 2227), (2227, 2061), (2061, 1879)]),
    dict(name='heel', cf=(-0.12687, -0.53991, 0.83211), rf=(0.71732, 0.52946, 0.45290), uf=(0.68510, -0.65435, -0.32011), E=0.1745, tanh=0.2058, colour=(1.00, 0.30, 0.75),
         stars={1638: ((-0.14890, -0.59662, 0.78859), (0.77, 0.84, 1.00), 4.68), 1791: ((-0.05227, -0.40709, 0.91189), (0.75, 0.83, 1.00), 1.65), 1457: ((-0.26495, -0.56041, 0.78469), (1.00, 0.78, 0.60), 0.85), 1444: ((-0.27557, -0.58137, 0.76555), (0.88, 0.91, 1.00), 4.65), 1570: ((-0.19316, -0.66082, 0.72526), (0.82, 0.87, 1.00), 4.65)},
         lines=[(1638, 1791), (1791, 1457), (1457, 1444), (1444, 1570), (1570, 1638)]),
    dict(name='heart', cf=(-0.02788, -0.26607, 0.96355), rf=(-0.98554, 0.16849, 0.01801), uf=(0.16714, 0.94911, 0.26693), E=0.1644, tanh=0.3446, colour=(1.00, 0.22, 0.35),
         stars={2088: ((0.06123, -0.13326, 0.98919), (0.80, 0.86, 1.00), 1.90), 1708: ((-0.06947, -0.11399, 0.99105), (1.00, 0.92, 0.84), 0.08), 1605: ((-0.11822, -0.14638, 0.98214), (1.00, 0.98, 0.95), 2.99), 1612: ((-0.12204, -0.19342, 0.97350), (1.00, 0.83, 0.70), 3.75), 1551: ((-0.16390, -0.26185, 0.95109), (1.00, 0.80, 0.64), 4.78), 1726: ((-0.07895, -0.32804, 0.94136), (1.00, 0.82, 0.68), 4.54), 1791: ((-0.05227, -0.40709, 0.91189), (0.75, 0.83, 1.00), 1.65), 1843: ((-0.02647, -0.35018, 0.93631), (0.93, 0.94, 1.00), 4.76), 2095: ((0.06909, -0.26512, 0.96174), (0.76, 0.84, 1.00), 2.62)},
         lines=[(2088, 1708), (1708, 1605), (1605, 1612), (1612, 1551), (1551, 1726), (1726, 1791), (1791, 1843), (1843, 2095), (2095, 2088)]),
    dict(name='hurl', cf=(-0.41113, -0.05405, 0.90997), rf=(-0.13600, 0.99071, -0.00259), uf=(0.90137, 0.12482, 0.41466), E=0.2530, tanh=0.2984, colour=(0.95, 0.90, 0.55),
         stars={937: ((-0.39503, 0.05462, 0.91704), (1.00, 0.97, 0.93), 4.05), 915: ((-0.37112, 0.11917, 0.92091), (1.00, 0.94, 0.88), 2.93), 834: ((-0.37588, 0.17272, 0.91043), (1.00, 0.76, 0.56), 3.76), 854: ((-0.39891, 0.12235, 0.90879), (1.00, 0.93, 0.87), 3.95), 941: ((-0.43158, -0.01834, 0.90189), (1.00, 0.88, 0.78), 3.80), 1131: ((-0.40830, -0.26410, 0.87381), (0.80, 0.86, 1.00), 3.83), 1203: ((-0.37797, -0.28385, 0.88123), (0.83, 0.88, 1.00), 2.85)},
         lines=[(937, 915), (915, 834), (834, 854), (854, 941), (941, 1131), (1131, 1203), (1203, 937)]),
    dict(name='diamond', cf=(-0.92351, 0.25127, 0.28981), rf=(0.26067, 0.96541, -0.00638), uf=(0.28139, -0.06966, 0.95706), E=0.2194, tanh=0.3965, colour=(1.00, 0.45, 0.25),
         stars={15: ((-0.86602, 0.21079, 0.45340), (0.75, 0.83, 1.00), 2.06), 8775: ((-0.86987, 0.39786, 0.29162), (1.00, 0.76, 0.56), 2.42), 8781: ((-0.95275, 0.27887, 0.12044), (0.78, 0.85, 1.00), 2.49), 39: ((-0.95444, 0.05011, 0.29417), (0.72, 0.81, 1.00), 2.83)},
         lines=[(15, 8775), (8775, 8781), (8781, 39), (39, 15)]),
    dict(name='queen', cf=(-0.44971, 0.40114, 0.79802), rf=(0.66794, 0.74421, 0.00231), uf=(0.59297, -0.53407, 0.60262), E=0.1234, tanh=0.2587, colour=(1.00, 0.85, 0.35),
         stars={21: ((-0.50649, 0.46949, 0.72322), (0.93, 0.94, 1.00), 2.27), 168: ((-0.53028, 0.39222, 0.75164), (1.00, 0.84, 0.71), 2.23), 264: ((-0.45990, 0.40170, 0.79192), (0.74, 0.82, 1.00), 2.47), 403: ((-0.44244, 0.35099, 0.82526), (0.83, 0.88, 1.00), 2.68), 542: ((-0.36739, 0.34858, 0.86227), (0.74, 0.82, 1.00), 3.38)},
         lines=[(21, 168), (168, 264), (264, 403), (403, 542)]),
]


def _f3(v):
    return "float3(%.5f, %.5f, %.5f)" % tuple(v)


def _chain(fn, kind, vals):
    """A function of the station k (0..8): its value for each, by steps (no branches)."""
    z = "float3(0.0, 0.0, 0.0)" if kind == "float3" else "0.0"
    body = "".join("    o = lerp(o, %s, step(%d.5, k));\n" % (v, i - 1) for i, v in enumerate(vals) if i > 0)
    return "%s %s(float k)\n{\n    %s o = %s;\n%s    return o;\n}\n" % (kind, fn, kind, vals[0], body)


_NSLOT = 12
for _s in _SKY_ST:
    assert len(_s["lines"]) <= _NSLOT and len(_s["stars"]) <= _NSLOT, _s["name"]


def _sks_assign():
    """One if-block a station, each only setting the station's data (so a GPU that flattens the branches pays for
    assignments, not for nine figures' geometry): its lines (end points), its stars (place, colour, 1/size^2) and the
    plane its traced picture is drawn on."""
    out = []
    for i, s in enumerate(_SKY_ST):
        b = []
        for j in range(_NSLOT):
            if j < len(s["lines"]):
                a_, b_ = s["lines"][j]
                b.append("        sa%d = %s;\n        sb%d = %s;\n" % (j, _f3(s["stars"][a_][0]), j, _f3(s["stars"][b_][0])))
        for j, (hr, (v, rgb, mag)) in enumerate(s["stars"].items()):
            f = (1.0 + max(0.0, 4.6 - mag) * 0.55) ** 2
            b.append("        sp%d = %s;\n        sq%d = %s;\n        sf%d = %.4f;\n" % (j, _f3(v), j, _f3(rgb), j, 1.0 / f))
        b.append("        nseg = %d.0;\n        nst = %d.0;\n        pcf = %s;\n        prf = %s;\n        puf = %s;\n        pe = %.4f;\n        pcell = %d.0;\n        pch = %d.0;\n"
                 % (len(s["lines"]), len(s["stars"]), _f3(s["cf"]), _f3(s["rf"]), _f3(s["uf"]), s["E"], i // 3, i % 3))
        out.append("if (abs(k - %d.0) < 0.5)\n{\n%s}\n" % (i, "".join(b).replace("        ", "    ")))
    return "".join(out)


_SKS_DECL = "".join("float3 sa%d = float3(0.0, 0.0, 1.0);\nfloat3 sb%d = float3(0.0, 0.0, 1.0);\n" % (j, j) for j in range(_NSLOT)) + \
    "".join("float3 sp%d = float3(0.0, 0.0, -1.0);\nfloat3 sq%d = float3(0.0, 0.0, 0.0);\nfloat sf%d = 0.0;\n" % (j, j, j) for j in range(_NSLOT)) + \
    "float nseg = 0.0;\nfloat nst = 0.0;\nfloat3 pcf = float3(0.0, 0.0, 1.0);\nfloat3 prf = float3(1.0, 0.0, 0.0);\nfloat3 puf = float3(0.0, 1.0, 0.0);\nfloat pe = 1.0;\nfloat pcell = 0.0;\nfloat pch = 0.0;\n"
# each line slot: its plane's normal and the tangents at its ends from three dot products; s = how far along it the
# pixel's foot is (da / (da + db), exact enough for arcs of a few tens of degrees); the slot shows up to s <= prog - j
_SKS_LINES = "".join("""ln3 = sks_line(d, sa%(j)d, sb%(j)d, saturate(prog - %(j)d.0) * step(%(j)d.5, nseg), w);
ln = max(ln, ln3.x);
lnall = max(lnall, ln3.y * step(%(j)d.5, nseg));
hd = max(hd, ln3.z);
""" % dict(j=j) for j in range(_NSLOT))
_SKS_STARS = "".join("""e = d - sp%(j)d;
g = dot(e, e) * rv * sf%(j)d;
sc += sq%(j)d * (exp(-g) + 0.8 * exp(-g * 12.5));
""" % dict(j=j) for j in range(_NSLOT))
NEEDS["sks_tour"] = (_chain("sks_cf", "float3", [_f3(s["cf"]) for s in _SKY_ST]) + _chain("sks_cu", "float3", [_f3(s["uf"]) for s in _SKY_ST])
                     + _chain("sks_ct", "float", ["%.4f" % s["tanh"] for s in _SKY_ST]) + _chain("sks_col", "float3", [_f3(s["colour"]) for s in _SKY_ST])
                     + """float3 sks_line(float3 d, float3 a, float3 b, float t, float w)
{
    float3 n = cross(a, b);
    n = n / max(length(n), 0.000001);
    float da = dot(d, cross(n, a));
    float db = dot(d, cross(b, n));
    float sa = da / max(da + db, 0.000001);
    float h = abs(dot(d, n));
    float on = step(0.0, da) * step(0.0, db);
    float vis = on * step(sa, t) * step(0.001, t);
    float body = max(smoothstep(w, w * 0.35, h), 0.30 * smoothstep(w * 4.0, w, h));
    return float3(body * vis, body * on, vis * smoothstep(w * 3.0, 0.0, h) * smoothstep(0.06, 0.0, t - sa) * step(t, 0.999));
}
""")
NEED_DEPS["sks_tour"] = ["sks_sheet"]

# The tour: the station k = the phrase count (Bog Couture.app's: beats at the phrase's start / 64; 22 s a phrase with no
# tempo) plus this visit's seed, round the nine in the order above (round the sky: north-east, east, south, overhead,
# west, north-west). From bar 2 the lines draw one every two beats (on the kicks: each grows over the first part of its
# half bar, a bright pen point at its tip, brighter with the kick), the traced picture fades in over bars 4-13, and the
# camera closes in slowly, nudging in on each bar; over the last 1.6 bars it glides to the next station (widening a
# little in the middle of the move), arriving on bar 1. The glide sits at the end of the phrase so that the app putting
# bar 1 on a drop (it re-anchors the phrase) can never throw the camera back: a drop near bar 1 leaves it where it is.
# The drop: the whole figure flashes into view (the lines still to come shown with the drop's envelope), the picture
# and the stars flare; then the drawing goes on where the beat clock has it.
# The sky: the real night, deep blue to violet, lighter towards the horizon and warmer in the south-west (Kilkenny's
# towns), the Milky Way lifted; dark ground below the horizon. The hats twinkle the stars; the snare sends an Ursid
# meteor across, out of the shower's radiant; the kick pulses the figure's stars.
src("constellations", "Constellations over the Brown Mountain", "the real sky over the venue on the party night: stars join on the kicks into the Plough as an old plough and invented ones for the suits, the owl, the heel, the hurl and the Queen",
    "new (cosmos): NASA Deep Star Maps 2020 turned to the venue's sky on 24 Dec 2026; the Yale Bright Star Catalogue; traced pictures",
    ["sks_tour", "hash"],
    """float kidx = bt_lock > 0.0 ? floor((bt_beats - 4.0 * bt_phrasepos) / 64.0 + 0.5) : floor(q11 / 22.0);
float pp = bt_lock > 0.0 ? bt_phrasepos : frac(q11 / 22.0) * 16.0;
float kk = kidx + floor(q12 * 9.0);
float k = kk - 9.0 * floor(kk / 9.0);
float kn = (kk + 1.0) - 9.0 * floor((kk + 1.0) / 9.0);
float gl = smoothstep(14.4, 16.0, pp);
float3 cf = normalize(lerp(sks_cf(k), sks_cf(kn), gl));
float3 cu = normalize(lerp(sks_cu(k), sks_cu(kn), gl));
float bpos = bt_lock > 0.0 ? bt_barpos : 4.0 * frac((q2 - q1) * 0.25);
float tn = lerp(sks_ct(k), sks_ct(kn), gl) * (1.0 + 0.40 * sin(3.14159 * gl)) * (1.06 - 0.07 * smoothstep(0.0, 14.4, pp)) * (1.0 - 0.012 * exp(-bpos * 3.0));
float3 rt = normalize(cross(cf, cu));
float3 up = cross(rt, cf);
float3 d = normalize(cf + (rt * c.x - up * c.y) * 2.0 * tn);
float3 bg = sks_sky(d);
float bl = dot(bg, float3(0.3, 0.5, 0.2));
float tw = bc_hash(floor(c * 130.0) + float2(q28 * 0.37, 1.0));
bg *= 1.0 + q21 * 1.1 * (tw - 0.45) * smoothstep(0.25, 0.5, bl);
float hz = saturate(d.z * 2.2);
float3 o = lerp(float3(0.13, 0.10, 0.33), float3(0.06, 0.05, 0.245), hz);
float sw = saturate(dot(normalize(float3(d.x, d.y, 0.0) + float3(0.0001, 0.0, 0.0)), float3(-0.7071, -0.7071, 0.0)));
o += float3(0.11, 0.06, 0.025) * sw * sw * sw * exp(-max(d.z, 0.0) * 7.0);
o += bg * float3(0.90, 0.88, 1.05);
float gnd = smoothstep(0.003, -0.006, d.z);
o = lerp(o, float3(0.022, 0.024, 0.040) + float3(0.05, 0.035, 0.03) * exp(d.z * 25.0), gnd);
float w = 0.0050 * 2.0 * tn;
float pb = (pp - 1.0) * 2.0;
float prog = pb < 0.0 ? 0.0 : floor(pb) + smoothstep(0.0, 0.55, frac(pb));
float leave = 1.0 - gl;
""" + _SKS_DECL + _sks_assign() + """float ln = 0.0;
float lnall = 0.0;
float hd = 0.0;
float3 ln3 = float3(0.0, 0.0, 0.0);
""" + _SKS_LINES + """ln *= leave;
hd *= leave;
lnall *= smoothstep(0.05, 0.5, q23) * leave;
float pic = sks_cell(d, pcf, prf, puf, pe, pcell, pch) * saturate(smoothstep(3.0, 12.0, pp) + 0.6 * q23) * leave;
float3 kc = sks_col(k);
float rs = 0.0035 * 2.0 * tn * (1.0 + 0.35 * q1 + 0.4 * q23);
float rv = 1.0 / (rs * rs);
float3 sc = float3(0.0, 0.0, 0.0);
float3 e = float3(0.0, 0.0, 0.0);
float g = 0.0;
""" + _SKS_STARS + """sc *= 0.35 + 0.65 * leave;
float flare = 1.0 + 0.6 * q23;
o = lerp(o, lerp(kc, float3(1.0, 1.0, 1.0), 0.30) * 0.95 * flare, saturate(pic * 0.82));
o = max(o, kc * max(ln, lnall) * 0.92 * flare);
o += float3(1.0, 0.97, 0.90) * hd * (0.55 + 0.45 * q1);
float scl = dot(sc, float3(0.33, 0.33, 0.34));
o += lerp(float3(scl, scl, scl), sc, 1.8) * 0.9;
float3 urs = """ + _f3(_SKY_URSIDS) + """;
if (q19 > 0.04)
{
    float3 mp = normalize(cf + rt * (bc_hash(float2(q20, 1.7)) - 0.5) * 1.3 * tn + up * (bc_hash(float2(q20, 3.1)) - 0.5) * 0.7 * tn);
    float3 mv = mp * dot(mp, urs) - urs;
    float3 md = mv / max(length(mv), 0.0001);
    float mh = 0.06 + 0.94 * (1.0 - q19);
    float3 ma = normalize(mp + md * tn * 0.9 * max(mh - 0.35, 0.0));
    float3 mb = normalize(mp + md * tn * 0.9 * mh);
    float2 mg = sks_seg(d, ma, mb, 1.0);
    o += float3(0.80, 1.0, 0.85) * smoothstep(w * 0.8, 0.0, mg.x) * smoothstep(w * 40.0, 0.0, mg.y) * step(0.04, q19) * 0.9;
}
s = o;
""")
