"""Mixer SOURCES from Thomastown, Co. Kilkenny (30 Nov 2026): the town's two castles, its bridge over the Nore and the
train that stops there.

    grennan    Grennan Castle: the ruined tower house in the fields by the Nore below the town, big, its stone in cold
               moonlight under a moving night sky, a fire in its doorways and windows that breathes with the kick, the
               snare flaring one window after another; the river at its foot doubles it, rippling out on each kick
    keep       The Keep: Sweetman's (Mullins') Castle, the tower house that held the west end of the bridge, seen from
               the bridge as in the photograph, its two broken horns against the night, sodium light from the town on
               its foot and moonlight on its top, a watch beam turning slowly from its horn, the Nore under it holding
               its reflection; on the drop floodlights in the visit's colour run down the stone
    townbridge Thomastown bridge: the stone bridge across the screen, its arches and their reflections making rings in
               the black water, a car's lights crossing over it on each bar (white one way, red the other), the arch
               eyes lighting one by one on the snare, mist on the river, a slow pan along it with the bass
    bmdiamond  The Brown Mountain Diamond (the venue, not in Thomastown; it shares the sheet's helpers): its farmhouse,
               wall and lane at night under its own stars, the diamond of lights by the gate chasing round each bar
    railcar    The Waterford train: a 22000 Class InterCity Railcar, the class that serves Thomastown on the Dublin -
               Waterford line, in its current livery (silver, green, yellow front), at night: its lights far off at the
               end of the line, then it comes at you, faster and faster, and rushes past on bar 1 of every fourth bar
               (in Bog Couture.app's beat clock; every nine seconds with no tempo), lamps flaring on the kick, sparks
               under it on the hats

The four Thomastown ones are cut from real photographs (CC0 and public domain, listed in "ARTWORK SOURCES.txt"), traced
by hand and cut by photo_tools/town_cut.swift into one sheet, textures/bc_town.png (thomastown_cells/make_sheet.py says
how), so each costs one texture unit as a front and as a back; bmdiamond uses its own sheet, textures/bc_bmd.png, cut
the same way from the venue's own photographs (no people in any of them). The sheet keeps the photographs' own colours lifted into
0.29..1 on black: max(r, g, b) > 0.15 is the silhouette and 0.25 grey exactly is an opening (a window or doorway seen
through: lit from inside here). No text anywhere: the railcar's number plate is painted out and its destination
display is blank in the photograph.
THE PART CONTRACT at the top of mixer.py holds: each sets s from c and sits on near black (night skies of 1-6%); the kick,
snare and hats drive small things (windows, lamps, a car's lights, ripples, sparks), the bass breathes slowly; only the
capped flash (q9) and the drop (q23) light a large area. The train's pass is the one big move, and it is slow (a bar
of growth, faded out as it goes by) and dim (night). No loops, at most eight texture reads: all four run as a BACK too.
"""
from mixer import _indent

NEEDS = {
    # twn_cell(p, k, box, aspect): cell k (0 grennan, 1 keep, 2 bridge, 3 train) of the sheet, p in the subject's
    # heights, its origin at the middle of the subject's foot, y down (the subject is -1 < p.y < 0), black outside.
    # box = where the subject sits in its cell (fractions, top-left origin); the bridge is stretched to the whole cell
    "twn_sheet": """sampler sampler_fw_bc_town;
float3 twn_cell(float2 p, float k, float4 bx, float asp)
{
    float2 q = float2(p.x / asp + 0.5, 1.0 + p.y);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.002), float2(0.998, 0.998));
    float2 t = bx.xy + q * (bx.zw - bx.xy);
    float row = floor(k / 2.0 + 0.001);
    float col = k - row * 2.0;
    return tex2D(sampler_fw_bc_town, (float2(col, row) + t) * 0.5).xyz * inb;
}
float3 twn_grennan(float2 p)
{
    return twn_cell(p, 0.0, float4(0.0293, 0.2891, 0.9688, 0.9980), 1.3246);
}
float3 twn_keep(float2 p)
{
    return twn_cell(p, 1.0, float4(0.0293, 0.0830, 0.9688, 0.9980), 1.0263);
}
float3 twn_bridge(float2 p)
{
    return twn_cell(p, 2.0, float4(0.0, 0.0, 1.0, 1.0), 9.942);
}
float3 twn_train(float2 p)
{
    return twn_cell(p, 3.0, float4(0.1426, 0.0586, 0.8555, 0.9980), 0.7591);
}
""",
    # reading a cut-out: twn_in the silhouette (0..1), twn_tone the photograph's own colour, twn_open an opening
    "twn_matte": """float twn_in(float3 v)
{
    return smoothstep(0.10, 0.20, max(v.x, max(v.y, v.z)));
}
float3 twn_tone(float3 v)
{
    return saturate((v - float3(0.29, 0.29, 0.29)) / 0.71);
}
float twn_open(float3 v)
{
    float3 d = abs(v - float3(0.251, 0.251, 0.251));
    return twn_in(v) * (1.0 - smoothstep(0.008, 0.024, max(d.x, max(d.y, d.z))));
}
""",
    # the night over the town: near black, a little lighter low down, slow cloud drifting across (never above 6%),
    # stars that glint on the hats
    "twn_night": """float3 twn_night(float2 p)
{
    float3 o = float3(0.008, 0.010, 0.024) + float3(0.014, 0.016, 0.030) * saturate(p.y * 2.5 + 0.7);
    float cl = tex2D(sampler_noise_lq, p * float2(0.9, 2.2) + float2(q11 * 0.010, q11 * 0.002)).x;
    o += float3(0.022, 0.026, 0.040) * smoothstep(0.50, 0.90, cl);
    o += float3(0.7, 0.75, 0.9) * step(0.9975, bc_hash(floor(p * 230.0))) * (0.20 + 0.55 * q21) * (1.0 - smoothstep(0.55, 0.8, cl));
    return o;
}
""",
    # the Nore: where a picture stands on the water at height wy, the point to read its reflection from, rippling
    # (slow ripples, and a ring running out from (rx, wy) on each kick)
    "twn_water": """float2 twn_mirror(float2 p, float wy, float rx)
{
    float dy = p.y - wy;
    float rr = length(float2(p.x - rx, dy * 5.0));
    float rk = q1 * sin(rr * 70.0 - mx_since_kick() * 18.0) * exp(-rr * 4.0);
    float wob = 0.005 * sin(dy * 160.0 + q11 * 2.1) + 0.003 * sin(p.x * 45.0 - q11 * 1.3) + 0.010 * rk;
    return float2(p.x + wob, wy - dy * 1.15 + 0.4 * wob);
}
""",
    # the Brown Mountain Diamond's sheet (thomastown_cells/make_sheet.py): twn_lane(q) the farmhouse, wall and lane with
    # the wooden diamond on its post, q in fractions of the photograph (stretched to its cell), black where the sky was;
    # twn_dia(q) the diamond of lights at night, q in fractions of its crop; twn_stars(q) the star photograph, mirrored
    # at its edges so it tiles
    "twn_bmd": """sampler sampler_fw_bc_bmd;
float3 twn_lane(float2 q)
{
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    return tex2D(sampler_fw_bc_bmd, clamp(q, float2(0.002, 0.002), float2(0.998, 0.998)) * 0.5).xyz * inb;
}
float3 twn_dia(float2 q)
{
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    return tex2D(sampler_fw_bc_bmd, float2(0.5, 0.0) + clamp(q, float2(0.002, 0.002), float2(0.998, 0.998)) * 0.5).xyz * inb;
}
float3 twn_stars(float2 q)
{
    float2 m = abs(frac(q * 0.5) * 2.0 - float2(1.0, 1.0));
    return tex2D(sampler_fw_bc_bmd, float2(0.0, 0.5) + clamp(m, float2(0.002, 0.002), float2(0.998, 0.998)) * 0.5).xyz;
}
""",
}
NEED_DEPS = {"twn_night": ["hash"], "twn_water": ["mx_since"], "twn_sheet": ["twn_matte"], "twn_bmd": ["twn_matte"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= grennan
# The east face, 0.40 high, standing on the river at y 0.17 and drifting a little. Stone in cold moonlight (its own
# colour kept a quarter), a rim of warmer light on the capped flash; the doorways and windows (the openings the trace
# kept) burn in the visit's colour, flickering, breathing with the kick; each snare flares one third of the castle's
# openings, the next third on the next. The drop floods the stone with the fire's colour for a moment. The Nore below
# reflects it all darker, rippling, a ring running out under it on each kick.
src("grennan", "Grennan Castle", "the ruined tower house by the Nore at night, a fire in its windows breathing with the kick, doubled in the river",
    "new (Thomastown): a CC0 photograph of Grennan Castle's east face",
    ["twn_sheet", "twn_night", "twn_water", "hsv"],
    """float zm = 0.40 * (1.0 + 0.03 * sin(q4 * 0.05)) * (1.0 + 0.008 * q1);
float wy = 0.17;
float2 dc = float2(0.025 * sin(q11 * 0.043 + q12 * 6.0), 0.0);
float below = step(wy, c.y);
float2 rp = lerp(c, twn_mirror(c, wy, dc.x), below);
float2 cp = (rp - float2(dc.x, wy)) / zm;
float3 v = twn_grennan(cp);
float fin = twn_in(v);
float op = twn_open(v);
float3 t = twn_tone(v);
float lm = dot(t, float3(0.3, 0.55, 0.15));
float3 stone = lerp(float3(0.50, 0.58, 0.80) * lm, t, 0.25) * (0.42 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0) + 0.10 * q9);
float3 fire = bc_hsv(frac(q12 + q24 * 0.17), 0.80, 1.0);
stone = lerp(stone, fire * (0.3 + 0.7 * lm), 0.45 * q23);
float third = floor(saturate(cp.x / 1.3246 + 0.5) * 2.999);
float pick = floor(q20 + q12 * 3.0);
pick = pick - 3.0 * floor(pick / 3.0);
fire = lerp(float3(1.0, 0.45, 0.12), fire, 0.45);
float flick = 0.80 + 0.20 * tex2D(sampler_noise_lq, float2(q11 * 0.9, third * 0.37 + 0.1)).x;
float flame = tex2D(sampler_noise_lq, cp * float2(5.0, 2.5) + float2(0.0, q11 * 0.35)).x;
float halo = twn_open(twn_grennan(cp + float2(0.035, 0.03))) + twn_open(twn_grennan(cp - float2(0.035, 0.03)));
float deep = 0.25 + 0.375 * halo;
float3 glow = fire * ((0.50 + 0.30 * q1) * flick + 0.45 * q19 * (1.0 - step(0.5, abs(third - pick)))) * (0.15 + 1.5 * flame * flame) * deep;
stone += fire * halo * 0.14 * (0.6 + 0.4 * q1);
float3 o = twn_night(c);
o = lerp(o, lerp(stone, glow, op), fin);
o *= 1.0 - 0.55 * below;
o += float3(0.010, 0.014, 0.022) * below * (0.6 + 0.4 * sin(c.y * 260.0 + q11 * 1.7));
s = o;
""")

# ================================================================= keep
# Sweetman's Castle from the bridge, 0.34 high, a little left of the middle, standing on the river at y 0.14. The
# stone in moonlight at the top and the town's sodium light at the foot; its ivy keeps some of its green. The dark
# windows the trace kept glow faintly (brighter on the kick). A narrow watch beam from the top of the right-hand horn
# turns slowly across the sky with the bass travel, brighter on the snare (a narrow beam: a small area). On the drop
# floodlights in the visit's colour light the tower from the top down and fade. Below, the Nore holds it, rippling.
src("keep", "The Keep", "Sweetman's Castle, the keep at the Thomastown bridge, at night over the Nore, a watch beam turning from its horn",
    "new (Thomastown): a public-domain photograph of the tower from the bridge",
    ["twn_sheet", "twn_night", "twn_water", "hsv"],
    """float zm = 0.34 * (1.0 + 0.03 * sin(q4 * 0.04 + 1.0)) * (1.0 + 0.008 * q1);
float wy = 0.14;
float2 dc = float2(-0.07 + 0.02 * sin(q11 * 0.037 + q12 * 5.0), 0.0);
float below = step(wy, c.y);
float2 rp = lerp(c, twn_mirror(c, wy, dc.x), below);
float2 cp = (rp - float2(dc.x, wy)) / zm;
float3 v = twn_keep(cp);
float fin = twn_in(v);
float3 t = twn_tone(v);
float lm = dot(t, float3(0.3, 0.55, 0.15));
float h = saturate(-cp.y);
float3 lightc = lerp(float3(0.85, 0.58, 0.32), float3(0.48, 0.56, 0.82), smoothstep(0.0, 0.85, h));
float ivy = saturate((t.y - max(t.x, t.z)) * 6.0);
float3 stone = lightc * lm * (0.62 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0) + 0.10 * q9);
stone = lerp(stone, t * float3(0.25, 0.42, 0.22), ivy * 0.6);
stone += float3(1.0, 0.70, 0.30) * smoothstep(0.10, 0.0, lm) * (0.10 + 0.25 * q1) * fin;
float3 hue = bc_hsv(frac(q12 * 0.7 + q24 * 0.23), 0.75, 1.0);
stone += hue * lm * 0.55 * q23 * smoothstep(0.85 - 1.2 * (1.0 - q23), 1.15 - 1.2 * (1.0 - q23), h);
float2 apex = float2(dc.x + 0.44 * zm, wy - 0.98 * zm);
float2 bd = c - apex;
float ba = 1.35 * sin(q4 * 0.06 + q12 * 7.0) - 1.5708;
float bdot = dot(normalize(bd + float2(0.0, 0.0001)), float2(cos(ba), sin(ba)));
float beam = smoothstep(0.9965, 0.9995, bdot) * exp(-length(bd) * 1.2) * smoothstep(0.0, 0.03, length(bd)) * (0.12 + 0.08 * q19) * (1.0 - below);
float3 o = twn_night(c) + float3(0.85, 0.85, 0.70) * beam;
o = lerp(o, stone, fin);
o *= 1.0 - 0.5 * below;
o += float3(0.030, 0.018, 0.006) * below * smoothstep(0.75, 1.0, sin(c.y * 300.0 + q11 * 1.9 + 3.0 * sin(c.x * 30.0)));
s = o;
""")

# ================================================================= townbridge
# The bridge, 1.8 wide (0.18 high), its deck at about y -0.07, standing on the river at y 0.11, panning slowly along
# its length with the bass travel. Moonlit stone warmed from below. Its arches and their reflections make dark rings
# in the water; each snare lights the next arch's eye (the arch and its reflection) faintly in the visit's colour. On
# each bar (each kick with no beat clock) a car's lights cross along the top of the parapet, white headlights one way,
# red tail lights back. Mist drifts on the water; the capped flash lifts the stone a little, the drop pours the visit's
# colour into all the arches at once.
src("townbridge", "Thomastown bridge", "the stone bridge over the Nore at night, arches ringed by their reflections, a car's lights crossing on each bar",
    "new (Thomastown): a CC0 photograph of the bridge from the river bank",
    ["twn_sheet", "twn_night", "twn_water", "hsv", "mx_kicks"],
    """float zm = 0.18 * (1.0 + 0.010 * q1);
float wy = 0.11;
float2 dc = float2(0.24 * sin(q4 * 0.030 + q12 * 6.0), 0.0);
float below = step(wy, c.y);
float2 rp = lerp(c, twn_mirror(c, wy, 0.0), below);
float2 cp = (rp - float2(dc.x, wy)) / zm;
float3 v = twn_bridge(cp);
float fin = twn_in(v);
float3 t = twn_tone(v);
float lm = dot(t, float3(0.3, 0.55, 0.15));
float3 stone = lerp(float3(0.50, 0.56, 0.78), float3(0.95, 0.66, 0.36), saturate(1.0 + cp.y * 1.4)) * lm * (0.62 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0) + 0.10 * q9);
float band = step(-0.97, cp.y) * step(cp.y, 0.0) * step(abs(cp.x), 4.97);
float arch = band * (1.0 - fin);
float ax = floor(cp.x / 1.85 + 0.5);
float pick = mx_snares() + floor(q12 * 5.0);
pick = pick - 5.0 * floor(pick / 5.0) - 2.0;
float3 hue = bc_hsv(frac(q12 + q24 * 0.19), 0.75, 1.0);
float ah = smoothstep(0.0, -0.7, cp.y);
float3 eye = hue * ah * (0.12 * q19 * (1.0 - step(0.5, abs(ax - pick))) + 0.22 * q23 + 0.05);
float lane = bt_lock > 0.0 ? bt_beats * 0.25 : mx_kicks();
float lt = frac(lane);
float way = step(0.5, frac(floor(lane) * 0.5));
float cx = lerp(-0.75, 0.75, lerp(lt, 1.0 - lt, way));
float2 cq = float2((c.x - cx) * 1.0, (c.y - (wy - 1.03 * zm + 0.004)) * 2.0);
float3 lamp = lerp(float3(1.0, 0.95, 0.80), float3(1.0, 0.10, 0.06), way);
float car = (exp(-dot(cq - float2(0.008, 0.0), cq - float2(0.008, 0.0)) * 40000.0) + exp(-dot(cq + float2(0.008, 0.0), cq + float2(0.008, 0.0)) * 40000.0));
float3 o = twn_night(c);
o = lerp(o, stone, fin) + eye * arch;
o += lamp * (car * 0.9 + exp(-length(cq) * 30.0) * 0.10) * (1.0 - below);
o *= 1.0 - 0.5 * below;
float mist = tex2D(sampler_noise_lq, float2(c.x * 1.5 + q11 * 0.015, c.y * 6.0)).x;
o += float3(0.020, 0.022, 0.030) * smoothstep(0.5, 0.9, mist) * exp(-abs(c.y - wy) * 18.0);
s = o;
""")

# ================================================================= railcar
# The railcar at night, seen as it comes along the platform: the photograph's far end held at a point on the horizon
# (0.30, -0.16) and the whole train scaled up about it, from 0.05 to 4 screen heights over four bars (exponentially,
# as a train comes at you), so the cab swings out towards the bottom left and the side runs past; it fades as it goes
# by and the next one is already a pair of lights at the end of the line. On bar 1 of every fourth bar it is past
# (Bog Couture.app's beat clock; with no tempo, every nine seconds). Its livery dimmed to night, its lamps lit (they
# flare on the kick, their glow kept small however close), sparks under it on the hats. Under the horizon the ground
# is dark, the two rails it runs on catching a little sodium light, the ballast streaming by as it comes.
src("railcar", "The Waterford train", "a 22000 Class InterCity railcar coming at you out of the night and rushing past every fourth bar",
    "new (Thomastown): a CC0 photograph of a 22000 Class railcar (July 2026), the class on the Dublin - Waterford line",
    ["twn_sheet", "twn_night", "hash"],
    """float tt = bt_lock > 0.0 ? frac(bt_phrasepos * 0.25) : frac(q11 / 9.0 + q12);
float sc = 0.05 * exp(tt * 4.4);
float2 vp = float2(0.30, -0.16);
float2 fend = float2(0.335, -0.99);
float2 cp = (c - vp) / sc + fend;
float3 v = twn_train(cp);
float fin = twn_in(v) * smoothstep(0.0, 0.06, tt) * (1.0 - smoothstep(0.86, 0.99, tt));
float3 t = twn_tone(v);
float3 body = t * t * (0.45 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0) + 0.08 * q9);
float2 la = vp + (float2(-0.349, -0.203) - fend) * sc;
float2 lb = vp + (float2(0.018, -0.212) - fend) * sc;
float lr = min(0.004 + 0.012 * sc, 0.03);
float lamps = exp(-dot(c - la, c - la) / (lr * lr)) + exp(-dot(c - lb, c - lb) / (lr * lr));
float fvis = smoothstep(0.0, 0.06, tt) * (1.0 - smoothstep(0.86, 0.99, tt));
float3 o = twn_night(c * 0.8) * 0.8 * smoothstep(0.02, -0.02, c.y - vp.y);
float2 rv = c - vp;
float rd = max(rv.y, 0.0);
float r1 = abs(rv.x + rv.y * 0.641) / (0.0015 + 0.012 * rd);
float r2 = abs(rv.x + rv.y * 0.298) / (0.0015 + 0.012 * rd);
float rail = (exp(-r1 * r1) + exp(-r2 * r2)) * step(0.0, rv.y) * (0.05 + 0.10 * smoothstep(0.0, 0.3, rd));
float grav = tex2D(sampler_noise_lq, float2(rv.x / (rd + 0.02), log(rd + 0.002) * 3.0 - tt * 4.4)).x;
o += float3(0.020, 0.018, 0.016) * grav * smoothstep(0.0, 0.25, rd) + float3(1.0, 0.70, 0.40) * rail;
o = lerp(o, body, fin);
o += float3(1.0, 0.95, 0.82) * lamps * (0.75 + 0.25 * q1) * fvis;
float2 sp = (c - vp) / sc + fend;
float spk = step(-0.03, sp.y) * step(sp.y, 0.02) * step(abs(sp.x + 0.05), 0.25) * step(0.93, bc_hash(floor(c * 160.0) + float2(q28, 1.0))) * q21 * fvis;
o += float3(1.0, 0.75, 0.35) * spk * 0.6;
s = o;
""")

# ================================================================= bmdiamond
# The Brown Mountain Diamond, the venue (photographs from its own site): the farmhouse, its whitewashed wall and the
# lane, with the wooden diamond on its post by the gate, at night under the place's own stars (the star photograph,
# drifting; the hats glint them). The diamond is lit: the photograph of it in its coloured lights, put on the wooden
# one, the lights chasing round it once a bar (Bog Couture.app's beat clock; the kick count with no tempo), all of them
# lifting a little on the kick and glowing up on the drop. The camera leans in on the diamond and back out slowly with
# the bass travel. The lane is moonlit and dark; the sky through the trees shows the stars too.
src("bmdiamond", "The Brown Mountain Diamond", "the farmhouse and lane at the Brown Mountain Diamond at night, the diamond of lights by the gate chasing round each bar",
    "new (the venue): photographs from thebrownmountain.com - the lane, the lit diamond, the stars over it",
    ["twn_bmd", "mx_beat"],
    """float zoom = 1.0 + 0.7 * (0.5 - 0.5 * cos(q4 * 0.025 + q12 * 6.0));
float2 dscr = float2(0.325 - 0.5, (0.455 - 0.5) * 0.75);
float2 pc = dscr + (c - dscr) / zoom;
float2 lq = float2(pc.x + 0.5, pc.y / 0.75 + 0.5);
float3 v = twn_lane(lq);
float fin = twn_in(v) * (1.0 - twn_open(v));
float3 t = twn_tone(v);
float lm = dot(t, float3(0.3, 0.55, 0.15));
float3 land = float3(0.32, 0.38, 0.58) * lm * lm * (0.42 + 0.04 * clamp(q3 - 1.0, -0.6, 1.0) + 0.08 * q9);
float3 st = twn_stars(c * 0.9 + float2(0.5 + q11 * 0.0015, 0.5));
float sl = max(st.x, max(st.y, st.z));
float3 sky = float3(0.008, 0.010, 0.026) + float3(0.016, 0.018, 0.032) * saturate(c.y * 3.0 + 0.6);
sky += float3(0.85, 0.88, 1.0) * smoothstep(0.55, 0.95, sl) * (0.40 + 0.45 * q21);
float3 o = lerp(sky, land, fin);
float dsz = 0.205 * zoom * (1.0 + 0.04 * q1 + 0.10 * q23);
float2 dq = (c - dscr) / dsz + float2(0.5, 0.485);
float3 led = twn_dia(dq) * 2.2;
float3 bloom = twn_dia(dq + float2(0.018, 0.0)) + twn_dia(dq - float2(0.018, 0.0)) + twn_dia(dq + float2(0.0, 0.018)) + twn_dia(dq - float2(0.0, 0.018));
led = max(led, bloom * 0.60);
float da = atan2(dq.y - 0.485, dq.x - 0.5) / 6.28318 + 0.5;
float head = frac(da - mx_beat() * 0.25);
float chase = 0.40 + 0.60 * exp(-head * 7.0);
o = max(o, led * (0.70 + 0.30 * q1) * chase * (1.0 + 0.5 * q23));
s = o;
""")


# ================================================================= the hit variants (1 Dec, mixer_hits.py)
#   railcar_hit  the train timed to rush past ON bar 1 of every fourth bar (the app puts bar 1 on each drop, so it is
#                going by as the drop lands), its lamps flaring on the kick, more sparks on the hats, and the camera
#                shaken by it (pushed in on the kick, a lurch and a jolt on the drop). The calm one is past by bar 1.
import mixer_hits
NEEDS.update(mixer_hits.NEEDS)
NEED_DEPS.update(mixer_hits.NEED_DEPS)

mixer_hits.hit(SOURCES, "railcar", "the Waterford train on the drums: rushing past on the drop, lamps flaring on the kick, sparks on the hats, the camera shaking",
               cam=(0.035, 0.012, 0.06, 0.15), swaps=[
                   ("frac(bt_phrasepos * 0.25)", "frac(bt_phrasepos * 0.25 + 0.70)"),
                   ("(0.75 + 0.25 * q1)", "(0.75 + 0.80 * q1)"),
                   ("step(0.93, bc_hash(floor(c * 160.0)", "step(0.86, bc_hash(floor(c * 160.0)"),
               ])
