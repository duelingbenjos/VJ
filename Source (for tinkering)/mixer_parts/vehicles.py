"""Mixer SOURCES: the vehicles of Benji's life in Co. Kilkenny (30 Nov 2026), each the exact model and era, cut from real
photographs, at night, alive on the beat (no sideways drive-bys: Benji cut the sideways animals).

    headlights  Headlights: a pair of lamps far off down a wet road at night, coming at you over four bars, the car
                behind them showing as it nears (the Civic, the FR-V, the Focus, the Transit and the coach in turn),
                its lamps streaking on the wet road, the centre line running past on the beat; then it is past
    carpark     Car park loop: a car going round and round a dark car park under two sodium lamps, once every eight
                bars, its front coming at you on the near side and its tail lamps going away on the far side, the
                indicator ticking on the beat on each turn; cars parked along the back; a new car on the drop
    civichop    Civic hop: the 2002 Civic 3-door, big, its nose kicked up on the kick, hopping on the snare, hazards
                ticking on the beat; it turns round every phrase (16 bars) and on the drop
    wipers      FR-V wipers: the 2008 FR-V head-on in the rain, its wipers sweeping on the beat (up on one beat, down on
                the next), rain falling through its headlamps, which flick up on the capped flash
    vandoors    Van doors: the 2016 Transit double-cab van from behind, hazards ticking on the beat; on the drop its back
                doors swing open on a warm light, which spills on the ground, and close again after about seven seconds
                (with the beat clock also on the first bars of every other phrase)
    bus4        The 4 returns: the Bus Eireann coach on the Expressway 4 (Waterford - Thomastown - Carlow - Dublin
                Airport, withdrawn on 24 May 2026) pulls in at the stop on the phrase: it comes in over the last four
                bars, stops on bar 1, its destination display alternating "BACK IN SERVICE" with where it is going
                ("BACK IN SERVICE" all through a drop), confetti for its first four bars back, and pulls out on bar 11
    forecourt   Forecourt: three cars parked under a sodium streetlight at night, drizzle in its light, one of them
                with its hazards ticking on the beat; the light breathes with the bass. Made for the BACK layer.

The pictures are real photographs (any licence: Benji lifted the CC0-only rule on 30 Nov for this small private show,
"it's fine to use any image you can find"), each listed with its source in "ARTWORK SOURCES.txt", cut out by the Mac's
subject lifting (photo_tools/couture_cut.swift colour), number plates painted out, the van's sign-writing and roof ladder
painted out and a second-row window added (it was a panel van; Benji's is a double cab-in-van), the coach's own
"Bus Eireann"/"Transport for Ireland" lettering painted out (its display is redrawn in the shader). vehicle_cells/ holds the
cells and make_sheet.sh, which says exactly what was done to each. They are tiled into one colour sheet,
textures/bc_vehicles.png (2048 x 1536, 4 x 3 cells of 512, colours lifted into 0.25..1 on black), so each source costs
one texture unit as a front and as a back:
    0 Civic front 3/4    1 Civic rear 3/4     2 FR-V front         3 FR-V rear
    4 Focus front 3/4    5 Focus rear 3/4     6 Transit front 3/4  7 Transit rear 3/4
    8 coach front 3/4    9 destination lines 0-2   10 destination lines 3-5   11 empty
The destination lines (white on black, 3 a cell): 0 "4 WATERFORD", 1 "4 DUBLIN AIRPORT", 2 "4 THOMASTOWN",
3 "BACK IN SERVICE", 4 "4 CARLOW", 5 "4 GOWRAN": real stops of the route, and the joke Benji asked for.
No number plates, no big logos (the makers' badges stay, as part of the shape), nothing political, no "bog".

THE PART CONTRACT at the top of mixer.py holds: each sets s from c and sits on near black (a night road or car park);
the kick, snare and hats move small things (a nose up, a hop, lamps, indicators, sparkle), the beat clock moves the
vehicles (with q11 standing in when the app has no tempo), only the capped flash and the drop light larger areas
(high beams, the van's open doors). Lamps pointing at the camera are kept small and dim enough for the flash rule.
No loops; at most five sheet reads (carpark): all seven run as a BACK too.
"""
from mixer import _indent

# the cells' lamps, in cell coordinates (0..1, y down): centre xy, radius zw. A = the nearer lamp, B = the far one.
# Front cells: headlamps; rear cells: tail lamps.
_LA = [(0.29, 0.535, 0.075, 0.028), (0.52, 0.50, 0.06, 0.05), (0.66, 0.585, 0.11, 0.045), (0.35, 0.49, 0.055, 0.085),
       (0.26, 0.495, 0.07, 0.02), (0.65, 0.445, 0.10, 0.028), (0.50, 0.51, 0.09, 0.04), (0.375, 0.55, 0.02, 0.085),
       (0.345, 0.635, 0.04, 0.022)]
_LB = [(0.065, 0.49, 0.025, 0.02), (0.952, 0.46, 0.014, 0.03), (0.09, 0.53, 0.03, 0.065), (0.94, 0.50, 0.02, 0.075),
       (0.035, 0.49, 0.015, 0.015), (0.955, 0.445, 0.02, 0.025), (0.06, 0.49, 0.02, 0.04), (0.025, 0.52, 0.01, 0.06),
       (0.085, 0.635, 0.025, 0.022)]
# the indicators: xy the near one, zw the far one
_IND = [(0.345, 0.61, 0.045, 0.55), (0.50, 0.47, 0.95, 0.44), (0.76, 0.56, 0.07, 0.47), (0.33, 0.43, 0.94, 0.44),
        (0.31, 0.48, 0.025, 0.485), (0.58, 0.44, 0.95, 0.44), (0.575, 0.50, 0.045, 0.47), (0.375, 0.50, 0.025, 0.48),
        (0.37, 0.62, 0.07, 0.62)]
# where the near wheels touch the ground (cell y)
_GROUND = [0.72, 0.79, 0.90, 0.88, 0.73, 0.74, 0.84, 0.84, 0.77]


def _table(name, rows):
    """A function of the cell k returning float4 rows[k] (a chain of steps, no branches)."""
    f = lambda v: "float4(%s)" % ", ".join("%.3f" % x for x in v)
    lines = ["float4 %s(float k)" % name, "{", "    float4 r = %s;" % f(rows[0])]
    for i, v in enumerate(rows[1:], 1):
        lines.append("    r = lerp(r, %s, step(%.1f, k));" % (f(v), i - 0.5))
    return "\n".join(lines + ["    return r;", "}", ""])


def _ground():
    lines = ["float veh_ground(float k)", "{", "    float r = %.3f;" % _GROUND[0]]
    for i, v in enumerate(_GROUND[1:], 1):
        lines.append("    r = lerp(r, %.3f, step(%.1f, k));" % (v, i - 0.5))
    return "\n".join(lines + ["    return r;", "}", ""])


NEEDS = {
    # veh_cell(q, k): sheet cell k at q (0..1 in the cell, y down), black outside. veh_q(c, pos, size, m, k): where the
    # screen point c falls in cell k for a vehicle whose near wheels stand at pos, size screens wide, mirrored when
    # m = -1. veh_body(q, k): the photograph's colour (0..1) and its silhouette in w.
    "veh_sheet": """sampler sampler_fw_bc_vehicles;
float3 veh_cell(float2 q, float k)
{
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(k / 4.0 + 0.001);
    float col = k - row * 4.0;
    return tex2D(sampler_fw_bc_vehicles, float2((col + q.x) * 0.25, (row + q.y) / 3.0)).xyz * inb;
}
""" + _ground() + """float2 veh_q(float2 p, float2 pos, float size, float m, float k)
{
    return float2(0.5 + m * (p.x - pos.x) / size, veh_ground(k) + (p.y - pos.y) / size);
}
float4 veh_body(float2 q, float k)
{
    float3 t = veh_cell(q, k);
    float a = smoothstep(0.12, 0.22, max(t.x, max(t.y, t.z)));
    return float4(saturate((t - float3(0.25, 0.25, 0.25)) / 0.75), a);
}
""" + _table("veh_la", _LA) + _table("veh_lb", _LB) + _table("veh_ind", _IND) + """float veh_glow(float2 q, float4 l, float mr)
{
    float2 d = (q - l.xy) / max(l.zw, float2(mr, mr));
    float e = dot(d, d);
    return exp(-e * 1.4) + 0.10 * exp(-e * 0.08);
}
float veh_lamps(float2 q, float k, float mr)
{
    return veh_glow(q, veh_la(k), mr) + veh_glow(q, veh_lb(k), mr);
}
float veh_inds(float2 q, float k, float mr)
{
    float4 i = veh_ind(k);
    return veh_glow(q, float4(i.xy, 0.018, 0.018), mr) + veh_glow(q, float4(i.zw, 0.012, 0.018), mr);
}
""",
    # the beat clock, with the clock standing in when the app has no tempo (120 a minute)
    "veh_clock": """float veh_beats()
{
    return bt_lock > 0.0 ? bt_beats : q11 * 2.0;
}
float veh_bars()
{
    return bt_lock > 0.0 ? bt_bars : q11 * 0.5;
}
float veh_phrase()
{
    return bt_lock > 0.0 ? bt_phrasepos : frac(q11 / 32.0 + q12) * 16.0;
}
float veh_tick()
{
    return step(frac(veh_beats()), 0.45);
}
float veh_since_drop()
{
    return -0.8 * log2(max(q23, 0.0001));
}
""",
    # a wet road at night seen from the driver's seat: the horizon at hor, the centre line's dashes running past with
    # trav, the left edge line; a little light low in the sky
    "veh_road": """float3 veh_road(float2 p, float hor, float trav)
{
    float dy = p.y - hor;
    float z = 0.05 / max(dy, 0.002);
    float wx = p.x * z / 0.2;
    float gr = tex2D(sampler_noise_lq, float2(wx * 0.6, z * 0.3)).x;
    float near = saturate(dy * 14.0) / (1.0 + z * 0.12);
    float dash = smoothstep(0.06, 0.0, abs(wx - 0.30)) * step(frac(z * 0.35 + trav), 0.45);
    float edge = smoothstep(0.05, 0.0, abs(wx + 0.80));
    float3 sky = float3(0.005, 0.007, 0.013) + float3(0.012, 0.009, 0.006) * exp(-abs(dy) * 28.0);
    float3 rd = float3(0.009, 0.009, 0.010) * (0.7 + 0.6 * gr) + float3(0.055, 0.052, 0.045) * (dash + edge) * near;
    return lerp(sky, rd, step(0.0, dy));
}
""",
    # sodium light: a pool on the ground round (x, y) and its glow
    "veh_pool": """float veh_pool(float2 p, float2 at, float w)
{
    float2 d = (p - at) / float2(w, w * 0.22);
    return exp(-dot(d, d));
}
""",
}
NEED_DEPS = {}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


_ORIGIN = "new (Kilkenny vehicles): photographs of a %s"

# ================================================================= headlights
# Every four bars a vehicle comes at you down a wet road, its lamps first (dots at the horizon, a minimum glow size so
# they read far off), the body showing as it nears in its own lamps' spill; it grows as 1/distance (t^3) and is past
# in the last eighth (faded out over about a second: the one big change, and slow). The next one starts as dots.
# The lamps lift a little on the kick and more on the capped flash (high beams: a small area). Their reflections
# streak on the wet road below them. The centre line's dashes run past on the beat.
src("headlights", "Headlights", "headlights coming at you out of the dark down a wet road, the car behind them showing as it nears, a new one every four bars",
    _ORIGIN % "2002 Civic, a 2008 FR-V, a 2017 Focus estate, a 2015 Transit and a VDL Futura coach",
    ["veh_sheet", "veh_clock", "veh_road"],
    """float hb = veh_bars();
float hn = floor(hb / 4.0) + floor(q12 * 5.0) + q24;
float hk = 2.0 * (hn - 5.0 * floor(hn / 5.0));
float ht = frac(hb / 4.0);
float hz = ht * ht;
float hsz = 0.03 + 0.78 * hz;
float2 hpos = float2(lerp(0.03, -0.14, hz), -0.035 + 0.30 * hsz);
float hfade = 1.0 - smoothstep(0.87, 1.0, ht);
float2 hq = veh_q(c, hpos, hsz, 1.0, hk);
float4 hbod = veh_body(hq, hk);
float hlit = (0.05 + 0.38 * smoothstep(0.15, 0.9, ht)) * hfade;
float3 hcar = lerp(float3(1.0, 1.0, 1.0) * dot(hbod.xyz, float3(0.3, 0.55, 0.15)), hbod.xyz, 0.6) * hlit;
float hmr = 0.011 / hsz;
float hg = veh_ground(hk);
float hj = tex2D(sampler_noise_lq, float2(c.x * 2.0, c.y * 30.0 + q11 * 0.3)).x - 0.5;
float2 hrq = float2(hq.x + 0.02 * hj, hg - (hq.y - hg) * 0.16);
float hrf = veh_lamps(hrq, hk, hmr) * step(hg, hq.y) * 0.28;
float hl = (veh_lamps(hq, hk, hmr) + hrf) * (0.55 + 0.10 * q1 + 0.30 * q9) * hfade * (0.6 + 0.4 * smoothstep(0.0, 0.3, ht));
float3 hbg = veh_road(c, -0.035, veh_beats() * 0.25);
s = lerp(hbg, hcar, hbod.w * hfade) + float3(1.0, 0.92, 0.78) * hl * 1.1;
""")

# ================================================================= carpark
# A dark car park under two sodium lamps, cars parked nose-out along the back. One car drives round a loop, once every
# eight bars: on the near side it comes towards you (its front, mirrored, headlamps on), on the far side it goes away
# (its tail, tail lamps on). It is squeezed through each end of the loop, like a car turning. Its indicator ticks on the
# beat through the turns. The kick lifts its lamps a little, the hats make the sodium buzz. A new car on the drop.
src("carpark", "Car park loop", "a car going round a dark car park under sodium lamps, front coming at you, tail lamps going away, indicating on the beat at each turn",
    _ORIGIN % "2002 Civic, a 2008 FR-V, a 2017 Focus estate and a 2015 Transit, front and back",
    ["veh_sheet", "veh_clock", "veh_pool"],
    """float cth = 6.2832 * (veh_bars() / 8.0 + q12);
float cn = floor(q12 * 4.0) + q24;
float ck = 2.0 * (cn - 4.0 * floor(cn / 4.0));
float ccs = cos(cth);
float csn = sin(cth);
float cfr = step(0.0, ccs);
float cvk = ck + 1.0 - cfr;
float2 cpos = float2(0.27 * csn, 0.13 + 0.08 * ccs);
float csz = 0.30 + 0.08 * ccs;
float cwf = 0.35 + 0.65 * smoothstep(0.0, 0.45, abs(ccs));
float2 cq = veh_q(c, cpos, csz, lerp(1.0, -1.0, cfr), cvk);
cq.x = 0.5 + (cq.x - 0.5) / cwf;
float4 cb = veh_body(cq, cvk);
float cbz = 1.0 + 0.04 * q21;
float cpl = veh_pool(c, float2(-0.20, 0.07), 0.30) + veh_pool(c, float2(0.24, 0.07), 0.30);
float3 sod = float3(1.0, 0.58, 0.22);
float3 o = float3(0.006, 0.006, 0.008) + float3(0.010, 0.009, 0.009) * tex2D(sampler_noise_lq, c * float2(5.0, 18.0)).x * step(-0.04, c.y);
o += sod * 0.11 * cpl * cbz * step(-0.04, c.y);
float bay = smoothstep(0.004, 0.0, abs(frac(c.x * 6.0 + 0.5) - 0.5) / 6.0) * step(-0.045, c.y) * step(c.y, -0.005);
o += float3(0.05, 0.045, 0.04) * bay * (0.3 + cpl);
float2 lh1 = (c - float2(-0.20, -0.20)) / float2(0.012, 0.008);
float2 lh2 = (c - float2(0.24, -0.20)) / float2(0.012, 0.008);
o += sod * (exp(-dot(lh1, lh1)) + exp(-dot(lh2, lh2))) * 0.8 * cbz;
o += sod * 0.03 * (exp(-dot(lh1, lh1) * 0.004) + exp(-dot(lh2, lh2) * 0.004));
float pk = floor(c.x * 4.0 + 2.0);
float pkk = 2.0 * (pk - 4.0 * floor(pk / 4.0)) + 2.0 * floor(q12 * 2.0);
pkk = pkk - 8.0 * floor(pkk / 8.0);
float2 pq = veh_q(c, float2((pk - 1.5) * 0.25, -0.02), 0.17, 1.0, pkk);
float4 pb = veh_body(pq, pkk) * step(abs(c.x), 0.48);
float3 plit = lerp(float3(1.0, 1.0, 1.0) * dot(pb.xyz, float3(0.3, 0.55, 0.15)), pb.xyz, 0.3) * sod * (0.06 + 0.35 * cpl);
o = lerp(o, plit, pb.w);
float3 clit = lerp(float3(1.0, 1.0, 1.0) * dot(cb.xyz, float3(0.3, 0.55, 0.15)), cb.xyz, 0.45) * lerp(float3(0.6, 0.65, 0.8), sod, 0.6) * (0.10 + 0.45 * cpl);
float2 csh = (c - cpos - float2(0.0, 0.004)) / float2(csz * 0.45, csz * 0.05);
o *= 1.0 - 0.6 * exp(-dot(csh, csh));
o = lerp(o, clit, cb.w);
float cmr = 0.010 / csz;
float3 lampc = lerp(float3(1.0, 0.08, 0.04), float3(1.0, 0.93, 0.80), cfr);
o += lampc * veh_lamps(cq, cvk, cmr) * (0.45 + 0.12 * q1) * lerp(0.8, 1.0, cfr);
float cturn = smoothstep(0.6, 0.9, abs(csn));
o += float3(1.0, 0.55, 0.05) * veh_inds(cq, cvk, cmr) * cturn * veh_tick() * 0.8;
s = o;
""")

# ================================================================= civichop
# The Civic, big, on a wet street under a sodium lamp. The kick throws its near end up (a hop of 0.3 s, pivoting on the
# far wheels), the snare bounces the whole car; it lands with a little squash. Its shadow under it shrinks as it lifts.
# Hazards tick on the beat. Every phrase (16 bars) and on each drop it shows the other end (front / back).
src("civichop", "Civic hop", "the 2002 Civic 3-door bouncing on the kick, nose up, hopping on the snare, hazards ticking on the beat",
    _ORIGIN % "2002 Honda Civic 3-door (7th generation, EP), front and back",
    ["veh_sheet", "veh_clock", "veh_pool", "mx_since"],
    """float vn = floor(veh_bars() / 16.0) + q24 + floor(q12 * 2.0);
float vr = vn - 2.0 * floor(vn / 2.0);
float vk = vr;
float vsz = 0.60;
float2 vpos = float2(0.0, 0.215);
float vsk = mx_since_kick();
float vhop = sin(saturate(vsk / 0.30) * 3.1416) * step(vsk, 0.30);
float vss = mx_since_snare();
float vbmp = sin(saturate(vss / 0.24) * 3.1416) * step(vss, 0.24);
float vland = exp(-abs(vsk - 0.30) * 20.0) * step(vsk, 0.6);
float2 vfar = lerp(float2(0.925, 0.60), float2(0.07, 0.52), vr);
float2 vpiv = vpos + (vfar - float2(0.5, veh_ground(vk))) * vsz;
float vph = 0.075 * vhop * lerp(1.0, -1.0, vr);
float2 vd = c - vpiv;
float vca = cos(vph);
float vsa = sin(vph);
float2 vc = vpiv + float2(vd.x * vca + vd.y * vsa, -vd.x * vsa + vd.y * vca);
vc.y += 0.030 * vbmp;
vc.y = vpos.y + (vc.y - vpos.y) / (1.0 - 0.035 * vland);
float2 vq = veh_q(vc, vpos, vsz, 1.0, vk);
float4 vb = veh_body(vq, vk);
float vpl = veh_pool(c, float2(-0.05, 0.20), 0.55);
float3 sod = float3(1.0, 0.62, 0.28);
float3 o = float3(0.006, 0.006, 0.009) + sod * 0.010 * exp(-abs(c.y + 0.27) * 9.0);
o += (float3(0.010, 0.009, 0.009) * tex2D(sampler_noise_lq, c * float2(4.0, 22.0)).x + sod * 0.06 * vpl) * step(0.05, c.y);
float2 vsh = (c - vpos) / float2(vsz * 0.42 * (1.0 - 0.15 * vhop), vsz * 0.035);
o *= 1.0 - 0.75 * exp(-dot(vsh, vsh)) * (1.0 - 0.4 * max(vhop, vbmp));
float3 vlit = lerp(float3(1.0, 1.0, 1.0) * dot(vb.xyz, float3(0.3, 0.55, 0.15)), vb.xyz, 0.5) * lerp(float3(0.55, 0.62, 0.8), sod, 0.55) * 0.36;
o = lerp(o, vlit, vb.w);
float vmr = 0.007 / vsz;
o += lerp(float3(1.0, 0.92, 0.78), float3(1.0, 0.07, 0.03), vr) * veh_lamps(vq, vk, vmr) * (0.40 + 0.10 * q1 + 0.15 * q9);
o += float3(1.0, 0.55, 0.05) * veh_inds(vq, vk, vmr) * veh_tick() * 0.9;
s = o;
""")

# ================================================================= wipers
# The FR-V head-on, big, in the rain at night. Its two wipers sweep up on one beat and back down on the next (a full
# sweep every two beats, as on a wet night on the motorway). Rain falls in streaks, lit where it crosses the
# headlamps' glow; the hats make it glint. The headlamps flick up on the capped flash (a small area).
src("wipers", "FR-V wipers", "the 2008 FR-V head-on in the rain at night, its wipers sweeping on the beat, rain falling through its headlamps",
    _ORIGIN % "2008 Honda FR-V (facelift)",
    ["veh_sheet", "veh_clock", "veh_pool"],
    """float wsz = 0.56;
float2 wpos = float2(0.0, 0.27);
float2 wq = veh_q(c, wpos, wsz, 1.0, 2.0);
float4 wb = veh_body(wq, 2.0);
float wph = frac(veh_beats() * 0.5);
float wa = 1.45 * (0.5 - 0.5 * cos(6.2832 * wph));
float2 wdir = float2(-cos(wa), -sin(wa));
float2 wd1 = wq - float2(0.47, 0.37);
float2 wd2 = wq - float2(0.80, 0.362);
float wal1 = dot(wd1, wdir);
float wal2 = dot(wd2, wdir);
float wpp1 = abs(wd1.x * wdir.y - wd1.y * wdir.x);
float wpp2 = abs(wd2.x * wdir.y - wd2.y * wdir.x);
float warm1 = step(0.0, wal1) * step(wal1, 0.26) * smoothstep(0.007, 0.004, wpp1 - 0.003 * step(0.08, wal1));
float warm2 = step(0.0, wal2) * step(wal2, 0.26) * smoothstep(0.007, 0.004, wpp2 - 0.003 * step(0.08, wal2));
float warm = max(warm1, warm2) * wb.w;
float3 o = float3(0.004, 0.005, 0.009) + float3(0.008, 0.008, 0.010) * tex2D(sampler_noise_lq, c * float2(4.0, 20.0)).x * step(0.10, c.y);
float3 wlit = lerp(float3(1.0, 1.0, 1.0) * dot(wb.xyz, float3(0.3, 0.55, 0.15)), wb.xyz, 0.4) * float3(0.55, 0.62, 0.85) * 0.40;
o = lerp(o, wlit, wb.w);
o = lerp(o, float3(0.012, 0.012, 0.014), warm);
o += float3(0.40, 0.40, 0.45) * max(smoothstep(0.004, 0.0, abs(wpp1 - 0.008)) * step(0.0, wal1) * step(wal1, 0.26), smoothstep(0.004, 0.0, abs(wpp2 - 0.008)) * step(0.0, wal2) * step(wal2, 0.26)) * wb.w * 0.5;
float wmr = 0.008 / wsz;
float whl = veh_lamps(wq, 2.0, wmr);
float wwide = veh_glow(wq, veh_la(2.0), 0.25) + veh_glow(wq, veh_lb(2.0), 0.25);
float wr = tex2D(sampler_noise_lq, float2(c.x * 23.0 + c.y * 2.5, c.y * 1.6 - q11 * 1.7)).x;
float wr2 = tex2D(sampler_noise_lq, float2(c.x * 37.0 - c.y * 3.0, c.y * 2.1 - q11 * 2.3 + 0.37)).x;
float wrain = smoothstep(0.80, 0.93, wr) + 0.7 * smoothstep(0.83, 0.95, wr2);
o += float3(0.75, 0.80, 0.90) * wrain * (0.025 + 0.35 * wwide + 0.04 * q21);
o += float3(1.0, 0.93, 0.80) * whl * (0.45 + 0.10 * q1 + 0.30 * q9);
s = o;
""")

# ================================================================= vandoors
# The Transit from behind, big, parked at night under a lamp. Its hazards tick on the beat. On the drop its two back
# doors swing open (0.9 s, out past square to about 100 degrees, each door growing a little as its free edge comes
# towards you), showing a warm light inside, spilling on the ground behind and hazy round the doorway; they close
# again about seven seconds after the drop. With the beat clock they also open over the first four bars of every
# other phrase. The kick taps the brake lights (small).
src("vandoors", "Van doors", "the 2016 Transit double-cab van from behind, hazards ticking on the beat, its back doors swinging open on the drop onto a warm light",
    _ORIGIN % "2015 Ford Transit (Mk8, as Benji's 2016 double cab-in-van), front and back",
    ["veh_sheet", "veh_clock", "veh_pool"],
    """float dsz = 0.64;
float2 dpos = float2(0.03, 0.245);
float2 dq = veh_q(c, dpos, dsz, 1.0, 7.0);
float4 db = veh_body(dq, 7.0);
float dts = veh_since_drop();
float dop = step(0.5, q24) * smoothstep(0.0, 0.9, dts) * (1.0 - smoothstep(7.0, 8.2, dts));
float dph = floor(veh_bars() / 16.0);
float dpp = veh_phrase();
float dop2 = step(0.0, bt_lock - 0.4) * step(0.5, frac(dph * 0.5)) * smoothstep(0.0, 0.6, dpp) * (1.0 - smoothstep(3.4, 4.0, dpp));
float dopn = max(dop, dop2);
float dth = dopn * 1.75;
float dcs = cos(dth);
float dsn = sin(dth);
float dx0 = 0.035;
float dx1 = 0.355;
float dw = 0.16;
float dface = step(dx0, dq.x) * step(dq.x, dx1) * step(0.19, dq.y) * step(dq.y, 0.73);
float dlx = (dq.x - dx0) / (dcs + 0.0001 * step(abs(dcs), 0.0001));
float drx = (dx1 - dq.x) / (dcs + 0.0001 * step(abs(dcs), 0.0001));
float dlin = step(0.0, dlx) * step(dlx, dw);
float drin = step(0.0, drx) * step(drx, dw);
float dly = 0.46 + (dq.y - 0.46) / (1.0 + 0.30 * dsn * dlx / dw);
float dry = 0.46 + (dq.y - 0.46) / (1.0 + 0.30 * dsn * drx / dw);
float dlv = dlin * step(0.19, dly) * step(dly, 0.73);
float drv = drin * step(0.19, dry) * step(dry, 0.73);
float3 dlt = veh_body(float2(dx0 + dlx, dly), 7.0).xyz;
float3 drt = veh_body(float2(dx1 - drx, dry), 7.0).xyz;
float dback = step(dcs, 0.0);
float dpl = veh_pool(c, float2(0.05, 0.22), 0.6);
float3 sod = float3(1.0, 0.62, 0.28);
float3 warmc = float3(1.0, 0.68, 0.32);
float3 o = float3(0.005, 0.005, 0.008) + (float3(0.009, 0.009, 0.009) * tex2D(sampler_noise_lq, c * float2(4.0, 22.0)).x + sod * 0.05 * dpl) * step(0.06, c.y);
float2 dsp = (dq - float2(0.20, 0.80)) / float2(0.30, 0.10);
o += warmc * 0.10 * dopn * exp(-dot(dsp, dsp)) * step(0.73, dq.y);
float3 dgrade = lerp(float3(1.0, 1.0, 1.0) * dot(db.xyz, float3(0.3, 0.55, 0.15)), db.xyz, 0.25) * lerp(float3(0.55, 0.62, 0.8), sod, 0.5) * 0.34;
float2 dic = (dq - float2(0.195, 0.40)) / float2(0.20, 0.30);
float2 dfl = (dq - float2(0.195, 0.66)) / float2(0.13, 0.05);
float2 dbl = (dq - float2(0.195, 0.235)) / float2(0.012, 0.010);
float dedge = smoothstep(0.0, 0.05, min(min(dq.x - dx0, dx1 - dq.x), min(dq.y - 0.19, 0.73 - dq.y)));
float3 dint = warmc * (0.03 + 0.10 * exp(-dot(dic, dic)) + 0.22 * exp(-dot(dfl, dfl)) + 0.8 * exp(-dot(dbl, dbl))) * (0.35 + 0.65 * dedge) * (0.85 + 0.15 * tex2D(sampler_noise_lq, dq * 3.0 + float2(q11 * 0.05, 0.0)).x);
dint += float3(1.0, 0.85, 0.6) * 0.25 * step(0.85, frac(dq.x * 38.0)) * step(abs(dq.y - 0.215), 0.006) * (0.6 + 0.4 * q1);
float3 dbody = lerp(dgrade, dint, dface * step(0.02, dopn));
o = lerp(o, dbody, db.w);
float3 dlcol = lerp(lerp(float3(1.0, 1.0, 1.0) * dot(dlt, float3(0.3, 0.55, 0.15)), dlt, 0.25) * lerp(float3(0.55, 0.62, 0.8), sod, 0.5) * 0.32, dlt * float3(0.10, 0.09, 0.08), dback);
float3 drcol = lerp(lerp(float3(1.0, 1.0, 1.0) * dot(drt, float3(0.3, 0.55, 0.15)), drt, 0.25) * lerp(float3(0.55, 0.62, 0.8), sod, 0.5) * 0.32, drt * float3(0.10, 0.09, 0.08), dback);
o = lerp(o, dlcol, dlv * step(0.02, dopn));
o = lerp(o, drcol, drv * step(0.02, dopn));
float2 dhz = (dq - float2(0.195, 0.45)) / float2(0.32, 0.42);
o += warmc * 0.06 * dopn * exp(-dot(dhz, dhz));
float dmr = 0.007 / dsz;
o += float3(1.0, 0.06, 0.03) * veh_lamps(dq, 7.0, dmr) * (0.30 + 0.25 * q1);
o += float3(1.0, 0.55, 0.05) * veh_inds(dq, 7.0, dmr) * veh_tick() * 0.9;
s = o;
""")

# ================================================================= bus4
# The Expressway 4, back. It rides the phrase (bars into the phrase P, 0..16): it comes in from far off over bars
# 13-16, slowing, and stops at the stop on bar 1 (its nearside indicator ticking on the beat as it pulls in); it stands
# there, lit inside, its display alternating "BACK IN SERVICE" with where it is going every two bars (all "BACK IN
# SERVICE" through a drop), confetti falling for its first four bars back (twinkling on the hats); on bar 11 it pulls out
# (the other indicator), past you and gone, and the next 4 is already coming. The display is drawn as amber LED dots
# from the sheet's destination lines. Which way it is going (Waterford or Dublin Airport) is new each visit and drop.
src("bus4", "The 4 returns", "the Bus Eireann coach on the Expressway 4 pulling in at the stop on the phrase, BACK IN SERVICE on its display, confetti",
    "new (Kilkenny vehicles): a photograph of a Bus Eireann VDL Futura FHD2 coach; the route 4 (Waterford - Thomastown - Dublin Airport, withdrawn May 2026)",
    ["veh_sheet", "veh_clock", "veh_pool", "hash", "hsv"],
    """float bp = veh_phrase();
float barr = saturate((bp - 12.0) / 4.0);
float bdep = saturate((bp - 10.0) / 2.0) * step(bp, 12.0);
float be = lerp(1.0 + 0.7 * bdep * bdep, 1.0 - pow(1.0 - barr, 2.2), step(12.0, bp));
float bsz = 0.09 * pow(7.0, be);
float2 bpos = float2(lerp(0.30, 0.04, be), -0.035 + 0.34 * bsz);
float bfade = 1.0 - smoothstep(1.15, 1.6, be);
float2 bq = veh_q(c, bpos, bsz, 1.0, 8.0);
float4 bb = veh_body(bq, 8.0);
float bstop = step(bp, 10.0);
float3 sod = float3(1.0, 0.62, 0.28);
float bpl = veh_pool(c, float2(-0.30, 0.24), 0.50);
float3 o = float3(0.005, 0.006, 0.010) + float3(0.012, 0.009, 0.006) * exp(-abs(c.y + 0.035) * 25.0);
o += (float3(0.010, 0.010, 0.011) * tex2D(sampler_noise_lq, c * float2(4.0, 22.0)).x + sod * 0.07 * bpl) * step(-0.035, c.y);
o += float3(0.05, 0.048, 0.045) * smoothstep(0.003, 0.0, abs(c.y - 0.255 - 0.06 * c.x)) * (0.3 + bpl);
float blum = dot(bb.xyz, float3(0.3, 0.55, 0.15));
float3 blit = lerp(float3(1.0, 1.0, 1.0) * blum, bb.xyz, 0.7) * lerp(float3(0.6, 0.66, 0.85), sod, 0.25) * (0.26 + 0.35 * bpl + 0.12 * bstop);
float bwin = step(0.36, bq.x) * step(bq.x, 0.98) * step(0.27, bq.y) * step(bq.y, 0.46) * smoothstep(0.30, 0.12, blum);
blit = lerp(blit, float3(0.020, 0.022, 0.030) + float3(1.0, 0.80, 0.50) * 0.05 * bstop * (0.7 + 0.3 * tex2D(sampler_noise_lq, bq * float2(9.0, 2.0)).x), bwin);
float2 bdq = (bq - float2(0.11, 0.322)) / float2(0.215, 0.062);
float bdisp = step(0.0, bdq.x) * step(bdq.x, 1.0) * step(0.0, bdq.y) * step(bdq.y, 1.0);
float bdir = floor(q12 * 2.0) + q24;
bdir = bdir - 2.0 * floor(bdir / 2.0);
float bline = lerp(bdir, 3.0, step(0.5, frac(floor(bp / 2.0) * 0.5)) * bstop);
bline = lerp(bline, 3.0, step(0.15, q23));
bline = lerp(bline, 2.0, step(12.0, bp) * step(0.5, frac(floor(bp) * 0.5)));
float2 bn = float2(60.0, 15.0);
float2 bdc = (floor(bdq * bn) + 0.5) / bn;
float bcell = 9.0 + step(2.5, bline);
float bband = bline - 3.0 * step(2.5, bline);
float btx = veh_cell(float2(bdc.x, (bband + bdc.y) / 3.0), bcell).x;
float bdot = smoothstep(0.48, 0.30, length(frac(bdq * bn) - 0.5));
float3 bled = float3(1.0, 0.60, 0.10) * step(0.45, btx) * bdot * 0.85 + float3(0.03, 0.02, 0.01) * bdot;
blit = lerp(blit, bled, bdisp);
o = lerp(o, blit, bb.w * bfade);
float bmr = 0.007 / bsz;
o += float3(1.0, 0.93, 0.80) * veh_lamps(bq, 8.0, bmr) * (0.40 + 0.10 * q1 + 0.20 * q9) * bfade;
float4 bi = veh_ind(8.0);
float bil = veh_glow(bq, float4(bi.zw, 0.018, 0.018), bmr) * step(12.0, bp);
float bir = veh_glow(bq, float4(bi.xy, 0.018, 0.018), bmr) * step(10.0, bp) * step(bp, 12.0);
o += float3(1.0, 0.55, 0.05) * (bil + bir) * veh_tick() * bfade;
float bcf = bstop * (1.0 - smoothstep(3.0, 4.0, bp));
float2 bcp = c * float2(1.0, 1.0) + float2(0.02 * sin(q11 * 0.7 + c.y * 9.0), -q11 * 0.06);
float2 bcc = floor(bcp * 70.0);
float bch = bc_hash(bcc + float2(13.0, floor(q12 * 50.0)));
float2 bcl = frac(bcp * 70.0) - 0.5;
float bcon = step(0.965, bch) * step(max(abs(bcl.x), abs(bcl.y)), 0.22 + 0.1 * sin(q11 * 3.0 + bch * 40.0));
o += bc_hsv(frac(bch * 17.0), 0.75, 1.0) * bcon * bcf * (0.30 + 0.25 * q21);
s = o;
""")

# ================================================================= forecourt
# Three cars parked under a sodium streetlight at night (picked by the visit, moved on by the drop), the lamp's cone
# breathing a little with the bass, drizzle falling through it (glinting on the hats), and one of the cars with its
# hazards ticking on the beat. Quiet and dark: made to sit behind a front as a BACK.
src("forecourt", "Forecourt", "cars parked under a sodium streetlight at night, drizzle in the light, one with its hazards ticking on the beat",
    _ORIGIN % "2002 Civic, a 2008 FR-V, a 2017 Focus estate and a 2015 Transit",
    ["veh_sheet", "veh_clock", "veh_pool"],
    """float fn = floor(q12 * 4.0) + q24;
float fa = fn - 4.0 * floor(fn / 4.0);
float fk1 = 2.0 * fa;
float fk2 = 2.0 * (fa + 1.0 - 4.0 * floor((fa + 1.0) / 4.0)) + 1.0;
float fk3 = 2.0 * (fa + 2.0 - 4.0 * floor((fa + 2.0) / 4.0));
float3 sod = float3(1.0, 0.60, 0.25);
float fbr = 0.92 + 0.08 * clamp(q3 - 1.0, -1.0, 1.0) + 0.05 * q9;
float fpl = veh_pool(c, float2(0.04, 0.17), 0.45) * fbr;
float3 o = float3(0.004, 0.004, 0.007);
o += (float3(0.008, 0.008, 0.009) * tex2D(sampler_noise_lq, c * float2(4.0, 22.0)).x + sod * 0.12 * fpl) * step(0.02, c.y);
float fcone = smoothstep(0.0, 0.03, 0.03 + (c.y + 0.235) * 0.55 - abs(c.x - 0.04)) * step(-0.235, c.y) * exp(-(c.y + 0.235) * 3.0);
o += sod * 0.035 * fcone * fbr;
float2 flh = (c - float2(0.04, -0.235)) / float2(0.016, 0.006);
o += sod * exp(-dot(flh, flh)) * 0.9 * fbr;
o += float3(0.025, 0.022, 0.02) * smoothstep(0.0025, 0.0, abs(c.x - 0.075)) * step(-0.24, c.y) * step(c.y, 0.06);
float2 fq1 = veh_q(c, float2(-0.29, 0.17), 0.30, -1.0, fk1);
float2 fq2 = veh_q(c, float2(0.02, 0.18), 0.29, 1.0, fk2);
float2 fq3 = veh_q(c, float2(0.31, 0.17), 0.30, 1.0, fk3);
float4 fb1 = veh_body(fq1, fk1);
float4 fb2 = veh_body(fq2, fk2);
float4 fb3 = veh_body(fq3, fk3);
float fl1 = 0.10 + 0.60 * veh_pool(float2(-0.29, 0.17), float2(0.04, 0.17), 0.45) * fbr;
float fl2 = 0.10 + 0.60 * fbr;
float fl3 = 0.10 + 0.60 * veh_pool(float2(0.31, 0.17), float2(0.04, 0.17), 0.45) * fbr;
o = lerp(o, lerp(float3(1.0, 1.0, 1.0) * dot(fb1.xyz, float3(0.3, 0.55, 0.15)), fb1.xyz, 0.35) * sod * fl1, fb1.w);
o = lerp(o, lerp(float3(1.0, 1.0, 1.0) * dot(fb3.xyz, float3(0.3, 0.55, 0.15)), fb3.xyz, 0.35) * sod * fl3, fb3.w);
o = lerp(o, lerp(float3(1.0, 1.0, 1.0) * dot(fb2.xyz, float3(0.3, 0.55, 0.15)), fb2.xyz, 0.35) * sod * fl2, fb2.w);
float fhz = step(0.5, frac(floor(veh_bars() / 16.0 + q12 * 2.0) * 0.5));
o += float3(1.0, 0.55, 0.05) * veh_inds(fq2, fk2, 0.03) * veh_tick() * 0.8 * fhz;
o += float3(1.0, 0.06, 0.03) * veh_lamps(fq2, fk2, 0.03) * 0.12;
float fr = tex2D(sampler_noise_lq, float2(c.x * 29.0 + c.y * 2.0, c.y * 1.4 - q11 * 1.2)).x;
o += float3(0.9, 0.75, 0.55) * smoothstep(0.86, 0.96, fr) * fcone * (0.5 + 0.4 * q21);
s = o;
""")


# ================================================================= the hit variants (1 Dec, mixer_hits.py)
# The vehicles on the drums, the calm ones left as they were. The camera takes the hits harder than the animals (pushed in
# on the kick, shoved on the snare, and on the drop a lurch and a jolt in, like a coach braking), and:
#   headlights_hit  a car every two bars instead of four, its lamps flaring on every kick
#   wipers_hit      a full sweep of the wipers on every kick, the headlamps flicking on the kick, the rain glinting on
#                   the hats
#   bus4_hit        the coach bobbing on its springs on the kick, lurching forward on the drop, and confetti on every
#                   drop as well as when it pulls in
import mixer_hits
NEEDS.update(mixer_hits.NEEDS)
NEED_DEPS.update(mixer_hits.NEED_DEPS)
_D = "-1.154 * log(max(q23, 0.0001))"

mixer_hits.hit(SOURCES, "headlights", "headlights on the drums: a car every two bars, its lamps flaring on every kick, the camera lurching on the drop",
               cam=(0.035, 0.012, 0.05, 0.12), swaps=[
                   ("float hn = floor(hb / 4.0) + floor(q12 * 5.0) + q24;", "float hn = floor(hb / 2.0) + floor(q12 * 5.0) + q24;"),
                   ("float ht = frac(hb / 4.0);", "float ht = frac(hb / 2.0);"),
                   ("(0.55 + 0.10 * q1 + 0.30 * q9)", "(0.55 + 0.45 * q1 + 0.30 * q9)"),
               ])

mixer_hits.hit(SOURCES, "wipers", "the FR-V on the drums: a sweep of the wipers on every kick, the headlamps flicking, the rain glinting on the hats",
               needs=["mx_since"], cam=(0.03, 0.012, 0.05, 0.10), swaps=[
                   ("float wph = frac(veh_beats() * 0.5);", "float wph = saturate(mx_since_kick() / 0.42);"),
                   ("(0.025 + 0.35 * wwide + 0.04 * q21)", "(0.025 + 0.35 * wwide + 0.18 * q21)"),
                   ("(0.45 + 0.10 * q1 + 0.30 * q9)", "(0.45 + 0.35 * q1 + 0.30 * q9)"),
               ])

mixer_hits.hit(SOURCES, "bus4", "the 4 on the drums: bobbing on its springs on the kick, lurching on the drop, confetti on every drop",
               cam=(0.03, 0.010, 0.07, 0.22), swaps=[
                   ("float2 bpos = float2(lerp(0.30, 0.04, be), -0.035 + 0.34 * bsz);",
                    "float bjt = %s;\nfloat2 bpos = float2(lerp(0.30, 0.04, be) + 0.05 * step(0.5, q24) * exp(-bjt * 3.0) * sin(bjt * 14.0), -0.035 + 0.34 * bsz - 0.006 * q1 * bsz);" % _D),
                   ("float bcf = bstop * (1.0 - smoothstep(3.0, 4.0, bp));",
                    "float bcf = max(bstop * (1.0 - smoothstep(3.0, 4.0, bp)), step(0.5, q24) * (1.0 - smoothstep(4.0, 6.0, bjt)));"),
               ])
