"""Bog Couture: telly variants from the 26 Nov 2026 evening review (presets 103, 116-121). Benji: "Rewind is sick - do
more variants of that, unbelievable", "Weather chart is lit - more variants", "Breaking beat is cool, more variants",
"Hamilton's bridge is lit - expand that shit!" (59 itself got two more scenes, in build_presets6.py).

  103 Fast Forward      Rewind's tape, but the remote's in someone's hand: a nature programme (the puca's animals,
                        from photographs) in PLAY, FF, PAUSE and SLOW
  116 Pick a Card       Rewind's tape of the Saturday night magic show: the fan, the cascade, IS THIS YOUR CARD?,
                        the ribbon spread turning over; a drop rewinds the trick
  117 Weather Board     the forecast on the old magnetic board: symbols slapped on, the wind, the temperatures,
                        the town forecasts (towns of County Kilkenny)
  118 Jet Stream        the weather from above: the jet stream, down the eye of the storm, the lightning map,
                        and the barometer in the hall (a real one, from a photograph)
  119 Newsroom          the video wall, the markets (a live chart of the bass, mids and tops), the chrome sting,
                        and the animals interviewed down the line
  120 The Count         the count centre: the swingometer, the race to the quota (the approved slogans are the
                        candidates), the map in hexagons, the tally sheet; a drop elects one
  121 Flash of Genius   more Hamilton: the Hopf torus, the gimbal (that locks on the drop), quaternion slerp across
                        a grid of cubes, his portrait as a field of turning arrows

Same scene machinery as Vols. 7 and 8 (build_presets6.py). Run with part of a preset's name to build just that one;
BOG_OUT=<folder> builds somewhere else; BOG_MODE=k pins scene k.
Lettering: make_tvwords.swift draws bc_tvwords and bc_tvtowns. bc_tvbaro is the barometer, from a public-domain
photograph (ARTWORK SOURCES.txt)."""
import os
import build_presets6 as V7
from build_presets6 import *          # preset, MODEW, comp_k, C0, the H_ helpers and the atlases
from build_presets import H_SLOGAN_LIST as H_SLOGANS, COMP_POST   # Weather Board, Newsroom and The Count show their lists
from build_presets3 import sdf_fn
from build_presets7a import H_NUM, H_STR, H_EIRE
from tape_drop import H_TAPE, TAPE_UV, TAPE_POST, NIGHT_GRADE   # the shared drop (Rewind's tear) and the night grade

V7.PRESETS.clear()                    # this file builds only its own presets

H_TVW = atlas_fn("tvwords", 2, 8)     # 0 PAUSE 1 FF 2 SLOW 3 Wild Kilkenny 4 PICK A CARD 5 IS THIS YOUR CARD? 6 TOWN FORECASTS
#                                       7 JET STREAM 8 LIGHTNING 9 MARKETS 10 ELECTED 11 QUOTA 12 COUNT 13 in a flash of genius
#                                       14 THE COUNT 15 LIVE
H_TOWNS = atlas_fn("tvtowns", 2, 8)   # sixteen towns of County Kilkenny, and the Brown Mountain (12)
H_PUCA = atlas_fn("puca", 4, 2)       # the puca's forms, cut from photographs: 0 hare 1 stag 2 raven 3 swan 4 owl 5 ram 6 horse 7 goat
H_CARDS = sdf_fn("cards")             # 0-3 spade heart diamond club, 4 a blank card, 5-8 A K Q J


def slogan(text, fallback=0):
    """The cell of one approved slogan in bc_slogans, looked up in SLOGANS.txt when the preset is built."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "SLOGANS.txt")
    lines = [l.strip() for l in open(path, encoding="utf-8")]
    a = lines.index("== APPROVED SLOGANS ==")
    b = lines.index("== END ==", a)
    sl = [l.split("@")[0].strip() for l in lines[a + 1:b] if l and not l.startswith("#")]
    return "%d.0" % (sl.index(text) if text in sl else fallback)


# ---------------------------------------------------------------- shared bits
# After the Denon test (dark, distorted worked; clean and bright didn't): the roughed-up finish for the presets that
# had comp_k. The picture wobbles with the bass, the colour channels slip apart on the kick, the shared tape tear on
# the drop, tape noise on the snare, film grain, then the night grade (crushed blacks, brights pulled down).
WOBBLE = "    c += float2(sin(c.y * 31.0 + q11 * 7.0), cos(c.x * 23.0 - q11 * 5.0)) * (0.0015 + 0.008 * q1);\n"


def trails(keep="0.50 + 0.25 * q22", drift="float2(0.0015, -0.0010)"):
    """Feedback trails for a warp that draws its picture fresh each frame: what was there drifts a little and fades."""
    return """    float3 tprev = tex2D(sampler_main, uv + %s * (1.0 + 2.0 * q1)).xyz;
    ret = max(ret, tprev * (%s) - 0.01);
""" % (drift, keep)


def rough_comp(glow=0.3, vig=0.55, punch=0.04, grain=0.06):
    return H_TAPE + """shader_body
{
""" + TAPE_UV + """    float2 rwv = float2(sin(uv.y * 23.0 + q11 * 3.1), cos(uv.x * 17.0 - q11 * 2.3)) * (0.0015 + 0.006 * q1 + 0.004 * q22);
    float2 su = (tuv + rwv - float2(0.5, 0.5)) / (1.0 + %(p).3f * q1) + float2(0.5, 0.5);
    float3 col;
    col.x = tex2D(sampler_main, su + float2(0.002 + 0.007 * q1, 0.0)).x;
    col.y = tex2D(sampler_main, su).y;
    col.z = tex2D(sampler_main, su - float2(0.002 + 0.007 * q1, 0.0)).z;
    col += GetBlur2(su) * %(g).2f;
""" % {"p": punch, "g": glow} + TAPE_POST + """    float gn = bc_thash(floor(uv * float2(640.0, 360.0)) + float2(floor(q11 * 24.0) * 7.0, 0.0));
    col += (gn - 0.5) * %(gr).3f;
""" % {"gr": grain} + NIGHT_GRADE + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - %(v).2f * dot(c, c) * 2.0;
    ret = col;
}
""" % {"v": vig}


H_DIG = """float bc_dig(float2 gp, float d)
{
    return step(0.5, tex2D(sampler_pc_bc_ttx, float2(0.75 + (d + clamp(gp.x, 0.02, 0.98)) / 160.0, 0.33333 + clamp(gp.y, 0.02, 0.98) / 75.0)).x);
}
"""
# the tape deck's symbols: 0 play, 1 fast forward, 2 pause, 3 slow, 4 rewind (p -0.5..0.5)
H_OSD = """float bc_tri(float2 p)
{
    return step(-0.5, p.x) * step(abs(p.y), 0.5 * (0.5 - p.x));
}
float bc_osdicon(float2 p, float kind)
{
    float play = bc_tri(p);
    float ff = max(bc_tri(p * float2(2.0, 1.0) + float2(0.5, 0.0)), bc_tri(p * float2(2.0, 1.0) - float2(0.5, 0.0)));
    float rew = max(bc_tri(p * float2(-2.0, 1.0) + float2(0.5, 0.0)), bc_tri(p * float2(-2.0, 1.0) - float2(0.5, 0.0)));
    float pau = step(abs(abs(p.x) - 0.25), 0.12) * step(abs(p.y), 0.5);
    float slw = max(bc_tri(p * float2(1.4, 1.0) + float2(0.2, 0.0)), step(abs(p.x - 0.42), 0.08) * step(abs(p.y), 0.5));
    return lerp(lerp(lerp(lerp(play, ff, step(0.5, kind)), pau, step(1.5, kind)), slw, step(2.5, kind)), rew, step(3.5, kind));
}
"""
H_SEG = """float bc_seg(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    float h = saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001));
    return length(pa - ba * h);
}
"""
# County Kilkenny for Weather Board (26 Nov evening: "keep it geographically accurate"). textures/bc_tvkk.png is
# the county (red) and the rest of Ireland (green) from Natural Earth's admin-1 boundaries (public domain), cut by
# "photo tools/kk_map_fill.swift": 1024 px square, 0.80 degrees of latitude across, centred on 52.575 N 7.27 W, x
# scaled by cos(latitude). On screen the board is 0.80 units per degree, centred at (-0.20, 0). The towns sit at
# their real coordinates (Wikipedia); the Brown Mountain is the hill the Kilmogue portal tomb stands on.
H_KK = """sampler sampler_fc_bc_tvkk;
float2 bc_kk(float2 c)
{
    float2 t = (c - float2(-0.20, 0.0)) / 0.64 + float2(0.5, 0.5);
    float inb = step(0.0, t.x) * step(t.x, 1.0) * step(0.0, t.y) * step(t.y, 1.0);
    float fade = smoothstep(0.0, 0.16, min(min(t.x, 1.0 - t.x), min(t.y, 1.0 - t.y)));
    float2 m = tex2D(sampler_fc_bc_tvkk, t).xy;
    return float2(m.x, max(m.x, m.y * fade)) * inb;
}
"""
KK_LATC, KK_LONC, KK_S, KK_CX = 52.575, -7.27, 0.80, -0.20
# bc_tvtowns cell: (latitude, longitude)
KK_TOWNS = {0: (52.55, -7.3833), 1: (52.5264, -7.1372), 3: (52.806, -7.21), 4: (52.54, -6.955), 8: (52.7203, -7.5826),
            9: (52.2956, -7.2594), 11: (52.6506, -7.2514), 12: (52.405, -7.29)}
def kk_pos(cell):
    import math
    lat, lon = KK_TOWNS[cell]
    return (KK_CX + (lon - KK_LONC) * math.cos(math.radians(KK_LATC)) * KK_S, (KK_LATC - lat) * KK_S)
# the board's magnets in the order they go up, and which side of the magnet each label sits (checked for overlaps)
KK_BOARD = [(3, "b"), (8, "b"), (11, "r"), (0, "l"), (4, "a"), (1, "b"), (12, "r"), (9, "r")]


def kk_magnets():
    n = len(KK_BOARD)
    out = []
    for i, (cell, side) in enumerate(KK_BOARD):
        x, y = kk_pos(cell)
        dx, dy = {"b": (0.0, 0.048), "a": (0.0, -0.048), "r": (0.105, 0.0), "l": (-0.105, 0.0)}[side]
        out.append("""    {
        float ni = q2 - ((q2 - %(i)d.0) - %(n)d.0 * floor((q2 - %(i)d.0) / %(n)d.0));
        float ok = step(%(i)d.0, q2);
        float ty = lerp(floor(bc_hash(float2(ni, 3.7)) * 4.99), 0.0, heat);
        float fresh = step(q2 - 0.5, ni);
        float2 mpos = float2(%(x).4f, %(y).4f);
        float sc = 0.034 * (1.0 + 0.6 * fresh * q1);
        float4 sh = bc_wx((c - mpos - float2(0.005, 0.007) * (1.0 + 3.0 * fresh * q1)) / sc, ty, q11);
        s0 = lerp(s0, s0 * 0.55, sh.w * ok);
        float4 mg = bc_wx((c - mpos) / sc, ty, q11);
        s0 = lerp(s0, mg.xyz, mg.w * ok);
        float2 lq = (c - mpos - float2(%(dx).3f, %(dy).3f)) / float2(0.14, 0.034);
        s0 = lerp(s0, float3(0.01, 0.015, 0.03), step(abs(lq.x), 0.52) * step(abs(lq.y), 0.62) * ok * 0.85);
        s0 = lerp(s0, float3(0.85, 0.95, 1.0), bc_tvtowns(lq, %(cell)d.0) * ok);
    }
""" % {"i": i, "n": n, "x": x, "y": y, "dx": dx, "dy": dy, "cell": cell})
    return "".join(out)


def kk_temps():
    out = []
    for j, cell in enumerate([3, 8, 11, 1, 9, 4]):
        x, y = kk_pos(cell)
        out.append("""    {
        float2 tp = float2(%(x).4f, %(y).4f);
        float tt = 0.42 + 0.22 * sin(tp.x * 6.0 + q31 * 0.6) * cos(tp.y * 7.0 - q31 * 0.4) + 0.25 * (q22 - 0.5) - 0.45 * tp.y + 0.35 * heat;
        float4 tr = bc_temp((c - tp) / 0.032, clamp(floor(4.0 + tt * 22.0), 0.0, 99.0), lerp(float3(0.15, 0.30, 0.85), float3(0.92, 0.25, 0.10), saturate(tt * 1.6 - 0.3)));
        s2 = lerp(s2, tr.xyz, tr.w);
    }
""" % {"x": x, "y": y})
    return "".join(out)


# Ireland, from Errortext's weather map, sampled smoothly and softened, for maps that should not look like teletext
H_EIRS = """sampler sampler_fc_bc_ttx;
float bc_eir1(float2 p)
{
    float inb = step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0);
    float2 q = float2(clamp(p.x, 0.0, 1.0) * 0.35, (4.0 + clamp(p.y, 0.0, 1.0) * 17.0) / 25.0);
    return tex2D(sampler_fc_bc_ttx, float2((2.0 + q.x) * 0.25, q.y / 3.0)).y * inb;
}
float bc_eirs(float2 p)
{
    float2 o = float2(0.055, 0.032);
    float s = bc_eir1(p) * 2.0 + bc_eir1(p + float2(o.x, 0.0)) + bc_eir1(p - float2(o.x, 0.0)) + bc_eir1(p + float2(0.0, o.y)) + bc_eir1(p - float2(0.0, o.y));
    s += bc_eir1(p + o) + bc_eir1(p - o) + bc_eir1(p + float2(o.x, -o.y)) + bc_eir1(p + float2(-o.x, o.y));
    return smoothstep(0.38, 0.62, s / 10.0);
}
"""


def vhs_comp(transport, counter):
    """The worn-tape finish from 84 Rewind, as a comp shader: tracking bands on the snare, dropouts on the hats, the
    head-switching noise along the bottom, chroma smeared sideways, the on-screen display and the tape counter.
    transport: scenes 0-3 are PLAY, FF (search bars rolling down), PAUSE (the two fields jitter, a bar parked) and SLOW.
    For four flashes after a drop the tape rewinds: bars rolling up, the picture tearing, REWIND blinking."""
    mw = MODEW(4) if transport else "    float m0 = 1.0;\n    float m1 = 0.0;\n    float m2 = 0.0;\n    float m3 = 0.0;\n"
    kind = "q14" if transport else "0.0"
    return H_TAPE + H_W5 + H_TVW + H_HASH + H_TTXS + H_DIG + H_OSD + """shader_body
{
    float rw = step(q30, 3.5);
""" + TAPE_UV + mw + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float jud = (step(0.5, frac(q11 * 12.5)) - 0.5) * 0.005 * m2 * (1.0 - rw);
    float2 uu = (float2(uv.x, uv.y + jud) - float2(0.5, 0.5)) / (1.0 + 0.035 * q1) + float2(0.5, 0.5);
    float vline = floor(uu.y * 135.0);
    float bdn = smoothstep(0.055, 0.0, abs(frac(uu.y - q11 * 0.9) - 0.5)) + smoothstep(0.045, 0.0, abs(frac(uu.y - q11 * 0.9 + 0.43) - 0.5));
    float bup = smoothstep(0.05, 0.0, abs(frac(uu.y + q11 * 1.7) - 0.5)) + smoothstep(0.05, 0.0, abs(frac(uu.y + q11 * 1.7 + 0.33) - 0.5)) + smoothstep(0.04, 0.0, abs(frac(uu.y + q11 * 1.7 + 0.66) - 0.5));
    float bpk = smoothstep(0.03, 0.0, abs(uu.y - 0.72 - 0.004 * sin(q11 * 31.0)));
    float bar = saturate(bdn * m1 * (1.0 - rw) + bpk * m2 * (1.0 - rw) + bup * rw);
    float trk = step(0.86, bc_hash(float2(floor(uu.y * 16.0 + q11 * 2.0), q20))) * q19;
    float skew = (bc_hash(float2(vline, floor(q11 * 30.0))) - 0.5) * (0.06 * trk + 0.05 * bar) + 0.02 * rw * sin(uu.y * 9.0 + q11 * 40.0) + 0.010 * m1 * sin(uu.y * 3.0 + q11 * 5.0) + 0.003 * q1 * sin(uu.y * 40.0);
    float2 su = float2(uu.x + skew + tskew, frac(uu.y - tdr * frac(q11 * 1.7) * 0.5));
    float3 col;
    col.x = tex2D(sampler_main, su + float2(0.0045 + 0.006 * trk, 0.0)).x;
    col.y = tex2D(sampler_main, su).y;
    col.z = tex2D(sampler_main, su - float2(0.0025, 0.0)).z;
    float3 bl = (tex2D(sampler_main, su + float2(0.007, 0.0)).xyz + tex2D(sampler_main, su - float2(0.007, 0.0)).xyz) * 0.5;
    float ly = dot(col, float3(0.30, 0.55, 0.15));
    float lb = dot(bl, float3(0.30, 0.55, 0.15));
    col = col + (bl - float3(lb, lb, lb)) * 0.5 - (col - float3(ly, ly, ly)) * 0.5;
    col += GetBlur1(su) * 0.18;
    float nz = bc_hash(float2(floor(uu.x * 220.0), vline) + float2(floor(q11 * 60.0), 0.0));
    col = lerp(col * (1.0 - 0.35 * bar), float3(nz, nz, nz) * 0.85, saturate(bar * 0.85 + trk * 0.6) * step(0.42, nz));
    col = lerp(col, float3(1.0, 1.0, 1.0), step(0.993 - 0.012 * q21, bc_hash(float2(floor(uu.x * 30.0 + q11 * 9.0), vline))) * 0.6);
    col = lerp(col, float3(nz, nz, nz) * 0.8, step(0.958, uu.y) * step(0.35, nz));
""" + TAPE_POST + """    col += (bc_hash(floor(uv * float2(640.0, 360.0)) + float2(floor(q11 * 24.0) * 7.0, 0.0)) - 0.5) * 0.07;
""" + NIGHT_GRADE + """    col *= 1.0 - 0.9 * dot(c, c);
    float kind = lerp(""" + kind + """, 4.0, rw);
    float2 op = (c - float2(-0.345, -0.225)) / float2(0.20, 0.05);
    float word = lerp(lerp(lerp(lerp(bc_words5(op, 13.0), bc_tvwords(op, 1.0), step(0.5, kind)), bc_tvwords(op, 0.0), step(1.5, kind)), bc_tvwords(op, 2.0), step(2.5, kind)), bc_words5(op, 14.0), step(3.5, kind));
    float icon = bc_osdicon((c - float2(-0.432, -0.225)) / 0.024, kind);
    float blink = lerp(1.0, step(0.45, frac(q11 * 1.6)), step(0.5, kind) * step(kind, 1.5) + step(3.5, kind));
    float secs = floor(abs(""" + counter + """));
    float2 dq = float2((c.x - 0.30) / 0.026, (c.y + 0.245) / 0.040);
    float dk = floor(dq.x);
    float mins = floor(secs / 60.0);
    float dv = lerp(lerp(mins - 10.0 * floor(mins / 10.0), 10.0, step(0.5, dk)), lerp(floor((secs - 60.0 * mins) / 10.0), secs - 10.0 * floor(secs / 10.0), step(2.5, dk)), step(1.5, dk));
    float dg = bc_dig(float2(frac(dq.x), dq.y), dv) * step(0.0, dq.x) * step(dq.x, 4.0) * step(0.0, dq.y) * step(dq.y, 1.0);
    col = lerp(col, float3(1.0, 1.0, 1.0), saturate(saturate(word + icon) * blink + dg));
    ret = col;
}
"""


# ================================================================= 103 Fast Forward
# Rewind's worn tape again, but this time someone has the remote. On the tape: a nature programme, Wild Kilkenny,
# the puca's animals from photographs crossing a landscape that pans with the tape (so it never cuts). The scene is
# what the deck is doing: PLAY; FF, the programme flying past with search bars rolling down and the animals
# streaking; PAUSE, the picture held and juddering, one frame on per kick; SLOW, frames smeared into each other.
# kick: the picture punches in (and in PAUSE steps on a frame). snare: tracking bands. hats: dropouts.
# drop: REWIND, the programme running backwards and spiralling into itself until the fourth flash.
@preset("103 Fast Forward", nmodes=4, every=12, init=["ft=0; fsp=1;"],
        frame=["rwd=below(scount-sdrop,3.5); tsp=if(equal(q14,0),1,if(equal(q14,1),7,if(equal(q14,2),0,0.3))); tsp=if(rwd,-9,tsp);",
               "fsp=fsp+(tsp-fsp)*min(1,dt*5); ft=ft+fsp*(0.8+0.5*energy)*dt+equal(q14,2)*isbeat*0.45*(1-rwd); q31=ft;"])
def p103():
    warp = H_PUCA + H_TVW + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + WOBBLE + MODEW(4) + """    float rw = step(q30, 3.5);
    float ft = q31;
    float shot = floor(ft / 4.0);
    float sp = frac(ft / 4.0);
    float an = floor(bc_hash(float2(shot, floor(q12 * 50.0))) * 7.99);
    float fly = step(abs(an - 2.5), 0.9);
    float face = 1.0 - 2.0 * step(abs(an - 3.0), 0.5);
    float px = c.x + ft * 0.07;
    float tod = 0.5 + 0.5 * sin(ft * 0.04 + q12 * 6.0);
    float3 skyT = lerp(float3(0.005, 0.010, 0.035), float3(0.025, 0.008, 0.045), tod);
    float3 skyH = lerp(float3(0.08, 0.07, 0.16), float3(0.34, 0.10, 0.05), tod);
    float hz = 0.085 + 0.012 * sin(px * 3.0);
    float3 col = lerp(skyT, skyH, saturate((c.y + 0.28) / (hz + 0.30)));
    float2 sunp = float2(0.24 - 0.10 * tod, -0.12 + 0.14 * tod);
    col = lerp(col, float3(0.80, 0.84, 0.92) * (0.75 + 0.25 * tex2D(sampler_noise_hq, (c - sunp) * 6.0).x), smoothstep(0.040, 0.034, length(c - sunp)));
    col += float3(0.10, 0.11, 0.16) * smoothstep(0.16, 0.03, length(c - sunp));
    float cl = tex2D(sampler_noise_hq, float2(px * 0.30, c.y * 1.1 + 0.3)).x;
    col = lerp(col, lerp(float3(0.10, 0.10, 0.14), skyH, 0.4), smoothstep(0.55, 0.80, cl) * smoothstep(hz - 0.02, hz - 0.12, c.y) * 0.65);
    float rid = hz - 0.03 - 0.07 * tex2D(sampler_noise_hq, float2(px * 0.22, 0.37)).x;
    col = lerp(col, lerp(float3(0.015, 0.02, 0.03), skyH * 0.3, 0.35), step(rid, c.y));
    float gn = tex2D(sampler_noise_hq, float2(px * 2.2, c.y * 9.0)).x;
    float3 grass = lerp(float3(0.01, 0.025, 0.01), float3(0.06, 0.09, 0.04), gn) * (0.70 + 0.6 * saturate((c.y - hz) * 4.0));
    col = lerp(col, grass, step(hz, c.y));
    float sz = lerp(0.40, 0.30, fly) * (0.92 + 0.14 * sp + 0.16 * bc_hash(float2(shot, 2.0)));
    float bob = sin(ft * 12.0) * 0.008 * (1.0 - fly);
    float2 pos = float2((sp - 0.5) * 0.30 * face + (bc_hash(float2(shot, 4.0)) - 0.5) * 0.18, lerp(hz - sz * 0.38, -0.09 + 0.04 * sin(ft * 2.5), fly) + bob);
    float v = bc_puca((c - pos) / sz, an);
    float tone = saturate((v - 0.25) / 0.75);
    float dark = step(abs(an - 2.0), 0.5) + step(abs(an - 6.0), 0.5);
    float3 fur = lerp(lerp(float3(0.22, 0.14, 0.08), float3(1.0, 0.88, 0.70), tone), lerp(float3(0.04, 0.04, 0.07), float3(0.62, 0.66, 0.80), tone), dark);
    fur = lerp(fur, lerp(float3(0.40, 0.42, 0.46), float3(1.0, 1.0, 0.98), tone), step(abs(an - 3.0), 0.5));
    float lamp = 1.05 + 0.35 * smoothstep(0.30, 0.0, length(c - pos)) + 0.45 * q1;
    col = lerp(col, fur * float3(0.90, 0.95, 1.10) * lamp, step(0.12, v));
    col += float3(0.10, 0.14, 0.30) * smoothstep(0.13, 0.11, v) * step(0.11, v) * (1.0 + q1);
    float tt = step(frac(shot * 0.25), 0.1) * smoothstep(0.0, 0.08, sp) * smoothstep(0.55, 0.42, sp);
    col = lerp(col, float3(1.0, 0.97, 0.88), bc_tvwords((c - float2(-0.19, 0.185)) / float2(0.42, 0.105), 3.0) * tt);
    float3 prev = tex2D(sampler_main, uv).xyz;
    float3 trl = tex2D(sampler_main, uv - float2(0.012, 0.0)).xyz;
    float3 rprev = tex2D(sampler_main, bc_rot(c, 0.05) * 0.94 / aspect.xy + float2(0.5, 0.5)).xyz;
    col = col * (m0 + m2) + max(col, trl * 0.86) * m1 + lerp(col, prev, 0.72) * m3;
    col = lerp(col, max(col * 0.55, rprev * 0.96), rw * 0.8);
    ret = col;
}
"""
    return warp, vhs_comp(True, "q31")


# ---------------------------------------------------------------- playing cards (bc_sdf_cards)
# bc_card(p, rank, suit, flip, ink): p is card space, the card 1 tall and 0.714 wide, centred; rank 0 ace, 1-9 two to
# ten, 10 jack, 11 queen, 12 king; suit 0 spades 1 hearts 2 diamonds 3 clubs; flip turns it about its upright axis
# (face up while cos(flip) > 0); ink colours the back, Celtic interlace from bc_knot. Returns colour and coverage.
H_CARD = H_KNOT + H_CARDS + """float bc_cs(float2 p, float idx)
{
    return smoothstep(0.46, 0.54, bc_cards(p, idx));
}
float3 bc_cardface(float2 p, float rank, float suit)
{
    float red = step(0.5, suit) * step(suit, 2.5);
    float3 ink = lerp(float3(0.07, 0.07, 0.09), float3(0.82, 0.05, 0.10), red);
    float3 face = float3(0.97, 0.95, 0.90);
    float2 q = lerp(p, -p, step(0.0, p.x * 1.4 + p.y));
    float court = step(9.5, rank);
    float ace = step(rank, 0.5);
    float lc = lerp(lerp(8.0, 7.0, step(10.5, rank)), 6.0, step(11.5, rank));
    lc = lerp(lc, 5.0, ace);
    float2 ip = (q - float2(-0.262, -0.385)) / 0.13;
    float letter = bc_cs(ip, lc);
    float dig = bc_glyphs(ip / 1.15, rank + 1.0) * step(rank, 8.5);
    float ten = (bc_glyphs((ip - float2(-0.17, 0.0)) / float2(0.75, 1.15), 1.0) + bc_glyphs((ip - float2(0.17, 0.0)) / float2(0.75, 1.15), 0.0)) * step(8.5, rank) * (1.0 - court);
    float idx = max(lerp(dig + ten, letter, max(court, ace)), bc_cs((q - float2(-0.262, -0.255)) / 0.10, suit));
    float n = rank + 1.0;
    float ks = step(3.5, n) * 2.0 + step(5.5, n) + step(8.5, n);
    float kc = n - 2.0 * ks;
    float side = step(0.075, abs(p.x));
    float k = lerp(kc, ks, side);
    float pxx = lerp(p.x, abs(p.x) - 0.14, side);
    float y0 = lerp(lerp(0.0, -0.24, step(1.5, k)), -0.30, side);
    float stp = lerp(0.48, 0.60, side) / max(k - 1.0, 1.0);
    float j = clamp(floor((p.y - y0) / stp + 0.5), 0.0, max(k - 1.0, 0.0));
    float py = y0 + j * stp;
    float2 pp = float2(pxx, (p.y - py) * (1.0 - 2.0 * step(0.01, py)));
    float pip = bc_cs(pp / 0.14, suit) * step(0.5, k);
    float big = bc_cs(p / 0.52, suit);
    float2 fr = abs(p) - float2(0.235, 0.355);
    float inner = step(max(fr.x, fr.y), 0.0);
    float frm = step(abs(max(fr.x, fr.y)), 0.010);
    face = lerp(face, ink, pip * (1.0 - court) * (1.0 - ace));
    face = lerp(face, ink, big * ace);
    float3 cc = lerp(face, float3(1.0, 0.88, 0.55), inner);
    cc = lerp(cc, ink, max(frm, bc_cs(p / 0.50, lc)));
    face = lerp(face, cc, court);
    return lerp(face, ink, idx);
}
float3 bc_cardback(float2 p, float3 inkc)
{
    float kn = tex2D(sampler_fw_bc_knot, p * 1.3 + float2(0.37, 0.21)).x;
    float2 fr = abs(p) - float2(0.30, 0.44);
    float inner = step(max(fr.x, fr.y), 0.0);
    float3 col = lerp(float3(0.97, 0.95, 0.90), lerp(inkc * 0.30, inkc, kn), inner);
    return lerp(col, inkc, step(abs(max(fr.x, fr.y) + 0.018), 0.006));
}
float4 bc_card(float2 p, float rank, float suit, float flip, float3 inkc)
{
    float cf = cos(flip);
    float2 fp = float2(p.x / max(abs(cf), 0.02), p.y);
    float sd = bc_cards(fp * 0.8, 4.0);
    float m = smoothstep(0.46, 0.54, sd);
    float3 col = lerp(bc_cardback(fp, inkc), bc_cardface(fp, rank, suit), step(0.0, cf));
    col *= (0.55 + 0.45 * smoothstep(0.50, 0.60, sd)) * (0.70 + 0.30 * abs(cf));
    return float4(col, m);
}
"""


# ================================================================= 116 Pick a Card
# Taped off the telly again: the Saturday night magic show, under Rewind's worn tape. Modes: the fan, thirteen cards
# opening and closing, the chosen one rising out of it on the snare (PICK A CARD); the cascade, cards springing from
# one hand to the other in an arc, turning over as they fly; the reveal, one card the size of the screen turning
# over on each flash (IS THIS YOUR CARD?); and the ribbon spread, two rows across the baize turning face up in a
# wave and back again. kick: the fan breathes, the reveal card thumps. hats: sparkle. drop: the tape REWINDS,
# so the whole trick runs backwards (the cascade flies home), until the fourth flash.
@preset("116 Pick a Card", nmodes=4, every=12, init=["ct=0;"],
        frame=["rwd=below(scount-sdrop,3.5); ct=ct+(0.5+0.7*energy+1.5*flash)*dt*(1-2.5*rwd); q31=ct;"])
def p116():
    warp = H_GLYPH + H_CARD + H_TVW + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + WOBBLE + MODEW(4) + """    float dk = floor(q10 / 8.0) + floor(q12 * 40.0);
    float3 inkA = lerp(float3(0.75, 0.08, 0.12), float3(0.08, 0.14, 0.45), step(0.5, frac(dk * 0.5)));
    float fn = tex2D(sampler_noise_hq, c * 4.0).x;
    float3 felt = float3(0.01, 0.10, 0.05) * (0.80 + 0.35 * fn) * saturate(1.15 - 3.5 * dot(c, c)) + float3(0.05, 0.04, 0.015) * smoothstep(0.35, 0.0, length(c - float2(0.0, -0.05)));
    float3 gold = float3(1.0, 0.82, 0.35);
    float3 s0 = felt;
    float3 s1 = felt;
    float3 s2 = felt;
    float3 s3 = felt;
    // ---- 0: the fan
    if (m0 > 0.001)
    {
        float2 piv = float2(0.0, 0.34);
        float spread = 0.35 + 1.55 * (0.5 + 0.5 * sin(q31 * 0.5)) + 0.18 * q1;
        float da = spread / 12.0;
        float2 rp = c - piv;
        float ap = atan2(rp.x, -rp.y);
        float kf = floor((ap + 0.07 / max(length(rp), 0.15)) / da + 6.0) - 3.0;
        float ck = floor(q27 * 12.99);
        float4 fan = float4(0.0, 0.0, 0.0, 0.0);
        for (int i = 0; i < 5; i++)
        {
            float ok = step(-0.5, kf) * step(kf, 12.5);
            float th = (kf - 6.0) * da;
            float rise = 0.07 * q19 * step(abs(kf - ck), 0.5);
            float2 ctr = piv + float2(sin(th), -cos(th)) * (0.30 + rise);
            float2 d = c - ctr;
            float2 lp = float2(dot(d, float2(cos(th), sin(th))), dot(d, float2(-sin(th), cos(th)))) / 0.19;
            float4 cd = bc_card(lp, floor(bc_hash(float2(kf, dk)) * 12.99), floor(bc_hash(float2(kf + 3.0, dk)) * 3.99), 0.0, inkA);
            fan = lerp(fan, float4(cd.xyz, 1.0), cd.w * ok);
            kf += 1.0;
        }
        s0 = lerp(felt, fan.xyz, fan.w);
        s0 = lerp(s0, gold, bc_tvwords((c - float2(0.0, -0.165)) / float2(0.50, 0.125), 4.0));
    }
    // ---- 1: the cascade (the first two cards are the decks in each hand)
    if (m1 > 0.001)
    {
        float4 cas = float4(0.0, 0.0, 0.0, 0.0);
        float fi = 0.0;
        for (int i2 = 0; i2 < 16; i2++)
        {
            float stk = step(fi, 1.5);
            float tph = q31 * 0.42 + (fi - 2.0) / 14.0;
            float t = frac(tph);
            float2 ctr = lerp(float2(lerp(0.30, -0.30, t), 0.13 - (0.26 + 0.05 * q3) * sin(t * 3.1416)), float2(lerp(-0.33, 0.33, fi), 0.15), stk);
            float2 d = bc_rot(c - ctr, (t - 0.5) * 1.4 * (1.0 - stk));
            if (dot(d, d) < 0.0095)
            {
                float4 cd = bc_card(d / 0.15, floor(bc_hash(float2(fi, floor(tph))) * 12.99), floor(bc_hash(float2(fi + 9.0, floor(tph))) * 3.99), lerp(t * 9.4248, 3.1416, stk), inkA);
                cas = lerp(cas, float4(cd.xyz, 1.0), cd.w);
            }
            fi += 1.0;
        }
        s1 = lerp(felt, felt * 0.4, smoothstep(0.10, 0.0, abs(c.x) - 0.36) * smoothstep(0.03, 0.0, abs(c.y - 0.235)));
        s1 = lerp(s1, cas.xyz, cas.w);
    }
    // ---- 2: the reveal
    float fl = (q10 - q9) * 3.1416;
    if (m2 > 0.001)
    {
        float pick = floor(q10 * 0.5);
        float r2 = floor(bc_hash(float2(pick, dk + 5.0)) * 3.99);
        float rank2 = lerp(lerp(0.0, 12.0, step(0.5, r2)), lerp(11.0, 10.0, step(2.5, r2)), step(1.5, r2));
        float suit2 = floor(bc_hash(float2(pick, 8.0)) * 3.99);
        float2 rc = bc_rot(c - float2(0.0, -0.035), sin(q11 * 0.6) * 0.06) / (0.40 * (1.0 + 0.04 * q1));
        float4 bigc = bc_card(rc, rank2, suit2, fl, inkA);
        float ra = atan2(c.y + 0.035, c.x);
        s2 = felt + inkA * 0.30 * step(0.5, frac(ra * 2.546 + q11 * 0.08)) * smoothstep(0.55, 0.05, length(c));
        float2 sg = c * 9.0 + float2(0.0, q11 * 0.6);
        float2 sid = floor(sg);
        float sh = bc_hash(sid + float2(floor(q12 * 9.0), 0.0));
        float sut = bc_cs((frac(sg) - float2(0.5, 0.5)) / 0.55, floor(bc_hash(sid + float2(3.0, 1.0)) * 3.99)) * step(0.80, sh);
        s2 = lerp(s2, lerp(float3(0.95, 0.15, 0.20), float3(1.0, 0.95, 0.85), step(0.9, sh)) * (0.5 + 0.8 * q21), sut * 0.6);
        s2 = lerp(s2, bigc.xyz, bigc.w);
        s2 = lerp(s2, gold, bc_tvwords((c - float2(0.0, 0.225)) / float2(0.52, 0.13), 5.0) * smoothstep(0.2, 0.6, cos(fl)));
    }
    // ---- 3: the ribbon spread (two rows; the lower one turns the other way)
    if (m3 > 0.001)
    {
        float front = abs(frac(q31 * 0.07) * 2.0 - 1.0) * 32.0 - 3.0;
        float rowb = step(0.015, c.y);
        float fr2 = lerp(front, 29.0 - front, rowb);
        float ry = lerp(-0.10, 0.13, rowb);
        float4 rib = float4(0.0, 0.0, 0.0, 0.0);
        float ka = floor((c.x + 0.44 + 0.061) / 0.034) - 3.0;
        for (int i3 = 0; i3 < 4; i3++)
        {
            float oka = step(-0.5, ka) * step(ka, 25.5);
            float anga = clamp((fr2 - ka) * 0.55, 0.0, 3.1416);
            float4 ca = bc_card((c - float2(-0.44 + ka * 0.034, ry - 0.03 * sin(anga))) / 0.17, floor(bc_hash(float2(ka, dk + 1.0 + rowb * 2.0)) * 12.99), floor(bc_hash(float2(ka, dk + 2.0 + rowb * 2.0)) * 3.99), 3.1416 - anga, inkA);
            rib = lerp(rib, float4(ca.xyz, 1.0), ca.w * oka);
            ka += 1.0;
        }
        s3 = lerp(felt, rib.xyz, rib.w);
    }
    ret = (s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3) * (0.30 + 0.75 * smoothstep(0.62, 0.05, length(c - float2(0.0, -0.03))) + 0.15 * q1);
""" + trails("0.45 + 0.30 * q22", "float2(0.0, 0.0016)") + """}
"""
    return warp, vhs_comp(False, "q31 * 3.0")


# ---------------------------------------------------------------- the weather presenter's symbols
# bc_wx(p, type, t): 0 sun, 1 cloud, 2 rain, 3 thunder, 4 sun behind a cloud; p about -1..1. Returns colour and coverage.
H_WX = """float4 bc_wx(float2 p, float ty, float t)
{
    float shw = step(abs(ty - 4.0), 0.5);
    float2 sp = (p - float2(0.35, -0.38) * shw) / (1.0 - 0.40 * shw);
    float sr = length(sp);
    float sa = atan2(sp.y, sp.x);
    float sun = max(step(sr, 0.50), step(0.60, sr) * step(sr, 0.98) * step(abs(frac(sa * 1.2732 + t * 0.15) - 0.5), 0.30 * (0.98 - sr) / 0.38 + 0.02));
    float2 cp = p - float2(0.0, 0.08);
    float cloud = max(max(step(length(cp - float2(-0.36, 0.04)), 0.33), step(length(cp - float2(0.06, -0.16)), 0.43)), max(step(length(cp - float2(0.44, 0.06)), 0.30), step(abs(cp.x), 0.62) * step(abs(cp.y - 0.17), 0.19)));
    float2 rq = float2(p.x * 3.5 + p.y * 0.9, p.y * 3.0 - t * 4.0);
    float drops = step(abs(frac(rq.x) - 0.5), 0.13) * step(frac(rq.y), 0.55) * step(0.48, p.y) * step(p.y, 1.0) * step(abs(p.x), 0.55);
    float bolt = step(abs(p.x - 0.04 - 0.30 * (abs(frac(p.y * 1.6 + 0.2) - 0.5) * 2.0 - 0.5)), 0.10) * step(0.42, p.y) * step(p.y, 1.05);
    float isSun = step(ty, 0.5);
    float isCl = 1.0 - isSun;
    float rainy = step(abs(ty - 2.0), 0.5);
    float thun = step(abs(ty - 3.0), 0.5);
    float sunv = sun * max(isSun, shw);
    float3 col = lerp(float3(1.0, 0.55, 0.05), float3(1.0, 0.86, 0.12), step(sr, 0.46));
    float al = sunv;
    float3 cc = lerp(float3(0.98, 0.98, 1.0), float3(0.70, 0.73, 0.80), saturate(cp.y * 2.5 + 0.3));
    cc = lerp(cc, cc * 0.50, thun);
    col = lerp(col, cc, cloud * isCl);
    al = max(al, cloud * isCl);
    float dr = drops * rainy * (1.0 - cloud);
    col = lerp(col, float3(0.20, 0.55, 1.0), dr);
    al = max(al, dr);
    col = lerp(col, float3(1.0, 0.90, 0.15), bolt * thun);
    al = max(al, bolt * thun);
    return float4(col, al);
}
float4 bc_temp(float2 p, float v, float3 c0)
{
    float r = length(p);
    float d = smoothstep(1.0, 0.94, r);
    float3 col = lerp(c0, c0 * 1.25 + float3(0.1, 0.1, 0.0), saturate(-p.y));
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_num(float2(p.x / 0.594 + 1.0, p.y / 0.9), v, 2.0));
    col = lerp(col, float3(1.0, 1.0, 1.0), smoothstep(0.86, 0.90, r));
    return float4(col, d);
}
"""


# ================================================================= 117 Weather Board
# The forecast the way it used to be done: a board with the county on it and magnetic symbols slapped on by hand.
# Modes: the board, County Kilkenny (its real outline, the neighbouring counties pale round it), a new symbol slapped
# on with each kick at eight towns, each where it really is and labelled; the big one for the day on the right with
# FIERCE MILD; the wind, arrows streaming round a low
# (I'M SURE THE WIND HAD CUT THE BOLLOCKS OFF YOU); the temperatures, a warm-and-cold map that breathes with the
# music; and the town forecasts, eight towns a page, one line updating with each kick, RAIN WITH A CHANCE OF TEA.
# kick: the latest magnet thumps on; snare: gusts; hats: the rain glints. drop: a heatwave. Every symbol is
# a sun and the board goes warm until the fourth flash.
@preset("117 Weather Board", nmodes=4, every=12, init=["wb=0;"], frame=["wb=wb+(0.12+0.2*energy+0.4*flash)*dt; q31=wb;"])
def p117():
    warp = H_EIRS + H_KK + H_TOWNS + H_SLOGANS + H_GLYPH + H_NUM + H_WX + H_TVW + H_HASH + H_HSV + """shader_body
{
""" + C0 + WOBBLE + MODEW(4) + """    float heat = step(q30, 3.5);
    float2 mp = (c - float2(-0.36, -0.265)) / float2(0.36, 0.53);
    float2 kk = bc_kk(c);
    float2 kkS = bc_kk(c - float2(0.010, 0.007));
    float3 s0 = float3(0.0, 0.0, 0.0);
    float3 s1 = s0;
    float3 s2 = s0;
    float3 s3 = s0;
    // ---- 0: the magnetic board, County Kilkenny
    if (m0 > 0.001)
    {
    float3 board = float3(0.020, 0.035, 0.07) * (0.80 + 0.40 * tex2D(sampler_noise_hq, c * 2.0).x);
    board += float3(0.02, 0.07, 0.10) * step(0.97, max(frac(c.x * 10.0), frac(c.y * 10.0)));
    s0 = lerp(board, float3(0.07, 0.09, 0.11), kk.y);
    s0 = lerp(s0, s0 * 0.40, kkS.x * (1.0 - kk.x));
    s0 = lerp(s0, float3(0.08, 0.30, 0.10) * (0.85 + 0.30 * tex2D(sampler_noise_hq, c * 3.0).x) * (1.0 + 0.5 * q1), kk.x);
    s0 += float3(0.20, 0.85, 0.30) * smoothstep(0.30, 0.0, abs(kk.x - 0.5) - 0.2) * step(0.05, kk.x) * step(kk.x, 0.95) * (0.6 + 0.6 * q19);
""" + kk_magnets() + """    float tyn = lerp(floor(bc_hash(float2(q2, 3.7)) * 4.99), 0.0, heat);
    float4 bigm = bc_wx((c - float2(0.25, -0.10)) / (0.085 * (1.0 + 0.10 * q1)), tyn, q11);
    s0 = lerp(s0, bigm.xyz, bigm.w);
    float4 bt = bc_temp((c - float2(0.25, 0.07)) / 0.058, 9.0 + floor(q22 * 6.0) + 8.0 * heat, float3(0.92, 0.25, 0.10));
    s0 = lerp(s0, bt.xyz, bt.w);
    s0 = lerp(s0, float3(1.0, 0.82, 0.30), bc_slogans((c - float2(0.25, 0.20)) / float2(0.40, 0.10), """ + slogan("FIERCE MILD") + """));
    }
    // ---- 1: the wind
    if (m1 > 0.001)
    {
    float land = bc_eirs(mp);
    float storm = heat;
    s1 = lerp(float3(0.04, 0.08, 0.17), float3(0.09, 0.22, 0.13), land);
    float2 L = float2(-0.20 + 0.12 * sin(q31 * 0.35), -0.03 + 0.08 * cos(q31 * 0.27));
    float2 gp = c * 10.0;
    float2 gid = floor(gp);
    float2 gf = frac(gp) - float2(0.5, 0.5);
    float2 cc = (gid + float2(0.5, 0.5)) / 10.0;
    float2 dl = cc - L;
    float2 vel = float2(dl.y, -dl.x) * (0.085 / (dot(dl, dl) + 0.02)) + float2(0.22, 0.03) - dl * 0.6;
    float spd = length(vel) * (1.0 + 0.6 * storm);
    float2 dir = vel / max(length(vel), 0.0001);
    float2 lp = float2(dot(gf, dir), dot(gf, float2(-dir.y, dir.x)));
    float len = clamp(0.08 + spd * 0.65, 0.15, 0.42) * (1.0 + 0.30 * q19);
    float shaft = step(abs(lp.y), 0.05) * step(-len, lp.x) * step(lp.x, len - 0.14);
    float head = step(abs(lp.y), (len - lp.x) * 0.85) * step(len - 0.22, lp.x) * step(lp.x, len);
    float pulse = 0.5 + 0.5 * sin(dot(cc, dir) * 22.0 - q11 * (4.0 + 8.0 * spd));
    float3 wc = lerp(lerp(float3(0.25, 0.95, 0.45), float3(1.0, 0.90, 0.15), saturate(spd * 3.5 - 1.0)), float3(1.0, 0.25, 0.15), saturate(spd * 3.5 - 2.0));
    s1 = lerp(s1, wc * (0.55 + 0.6 * pulse) * (1.0 + 0.5 * q19), max(shaft, head));
    float4 w1 = bc_temp((c - float2(0.33, -0.17)) / 0.045, 30.0 + floor(q3 * 20.0) + 40.0 * storm, float3(0.10, 0.25, 0.70));
    s1 = lerp(s1, w1.xyz, w1.w);
    float4 w2 = bc_temp((c - float2(-0.06, 0.06)) / 0.045, 45.0 + floor(q3 * 25.0) + 40.0 * storm, float3(0.10, 0.25, 0.70));
    s1 = lerp(s1, w2.xyz, w2.w);
    s1 = lerp(s1, s1 * 0.25, step(0.165, c.y));
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), bc_slogans((c - float2(0.0, 0.223)) / float2(0.80, 0.115), """ + slogan("I'M SURE THE WIND HAD CUT THE BOLLOCKS OFF YOU") + """));
    }
    // ---- 2: the temperatures
    if (m2 > 0.001)
    {
    float tv = 0.42 + 0.22 * sin(c.x * 6.0 + q31 * 0.6) * cos(c.y * 7.0 - q31 * 0.4) + 0.25 * (q22 - 0.5) + 0.10 * q1 - 0.45 * c.y + 0.35 * heat;
    float3 tc = 0.8 * lerp(float3(0.15, 0.35, 0.95), float3(0.20, 0.85, 0.85), saturate(tv * 3.0));
    tc = lerp(tc, float3(0.35, 0.90, 0.30), saturate(tv * 3.0 - 1.0));
    tc = lerp(tc, float3(1.00, 0.85, 0.15), saturate(tv * 3.0 - 1.6));
    tc = lerp(tc, float3(1.00, 0.30, 0.10), saturate(tv * 3.0 - 2.3));
    float iso = smoothstep(0.08, 0.03, abs(frac(tv * 10.0 + 0.5) - 0.5));
    s2 = lerp(float3(0.02, 0.03, 0.07), tc * 0.18, kk.y);
    s2 = lerp(s2, s2 * 0.55, kkS.x * (1.0 - kk.x));
    s2 = lerp(s2, tc * (0.55 - 0.25 * iso), kk.x);
""" + kk_temps() + """    float4 bs = bc_wx((c - float2(0.25, -0.06)) / 0.09, lerp(4.0, 0.0, heat), q11);
    s2 = lerp(s2, bs.xyz, bs.w);
    s2 = lerp(s2, float3(1.0, 0.95, 0.85), bc_slogans((c - float2(0.25, 0.12)) / float2(0.42, 0.105), """ + slogan("FIERCE MILD") + """));
    }
    // ---- 3: the town forecasts
    if (m3 > 0.001)
    {
    s3 = lerp(float3(0.04, 0.10, 0.30), float3(0.02, 0.05, 0.16), saturate(c.y * 2.0 + 0.5));
    float hdr = step(c.y, -0.195);
    s3 = lerp(s3, float3(0.10, 0.32, 0.75), hdr);
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), bc_tvwords((c - float2(0.0, -0.238)) / float2(0.44, 0.11), 6.0));
    float colsel = step(0.0, c.x);
    float rr = floor((c.y + 0.185) / 0.085);
    float inr = step(-0.5, rr) * step(rr, 3.5);
    float rowY = -0.1425 + rr * 0.085;
    float colX = lerp(-0.485, 0.015, colsel);
    float slot = colsel * 4.0 + rr;
    float page = floor(q10 / 16.0);
    float town = slot + 8.0 * page;
    town = town - 16.0 * floor(town / 16.0);
    float upd = step(abs((q2 - 8.0 * floor(q2 / 8.0)) - slot), 0.5);
    float tyt = lerp(floor(bc_hash(float2(town, floor((q2 + 8.0 - slot) / 8.0))) * 4.99), 0.0, heat);
    float sq = max(abs(1.0 - 2.0 * q1 * upd), 0.06);
    float3 rowc = lerp(float3(0.06, 0.16, 0.42), float3(0.08, 0.20, 0.50), step(0.5, frac(rr * 0.5)));
    s3 = lerp(s3, rowc, inr * step(abs(c.x - colX - 0.235), 0.232) * step(abs(c.y - rowY), 0.038));
    s3 = lerp(s3, float3(1.0, 1.0, 1.0), bc_tvtowns((c - float2(colX + 0.125, rowY)) / float2(0.22, 0.055), town) * inr);
    float4 ic = bc_wx(float2(c.x - colX - 0.31, (c.y - rowY) / sq) / 0.030, tyt, q11);
    s3 = lerp(s3, ic.xyz, ic.w * inr);
    float tq = 8.0 + floor(bc_hash(float2(town, 9.0 + floor(q10 / 8.0))) * 7.0) + 8.0 * heat;
    float4 tr3 = bc_temp((c - float2(colX + 0.405, rowY)) / 0.027, tq, float3(0.92, 0.25, 0.10));
    s3 = lerp(s3, tr3.xyz, tr3.w * inr);
    float wsel = step(0.5, frac(q10 / 24.0));
    float2 wbp = (c - float2(0.0, 0.232)) / float2(0.80, 0.10);
    s3 = lerp(s3, float3(1.0, 0.90, 0.40), lerp(bc_slogans(wbp, """ + slogan("RAIN WITH A CHANCE OF TEA") + """), bc_slogans(wbp, """ + slogan("TEA WITH A CHANCE OF RAIN") + """), wsel));
    }
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    col = lerp(col, col * float3(1.15, 0.92, 0.70) + float3(0.06, 0.02, 0.0), heat * 0.6);
    ret = col;
""" + trails() + """}
"""
    return warp, rough_comp(0.3, 0.5, 0.03)


# ================================================================= 118 Jet Stream
# The weather from above. Modes: the jet stream, a ribbon of wind across the Atlantic in the forecasters' colours
# for speed, its streaks racing; down the eye of the storm, a tunnel of cloud in the enhanced-infrared colours of
# a satellite picture, lightning in the walls; the lightning map, a strike for every snare, coloured by age, with
# the count; and the barometer in the hall (a real one, from a photograph) on the wallpaper, its needle swinging
# to RAIN and STORMY with the bass, the brass hand following slowly.
# kick: the stream surges, the tunnel lurches on, the glass glints. snare: a kink runs along the stream, lightning.
# drop: STATUS RED. Warning colours, the stream doubles its speed and the needle spins round.
@preset("118 Jet Stream", nmodes=4, every=12, init=["js=0; bpr=0.5; bsh=0.5;"],
        frame=["js=js+(0.2+0.35*energy+0.9*flash+1.5*drop)*dt; bpr=bpr+(min(sbass,2.5)*0.45-bpr)*min(1,dt*3); bsh=bsh+(bpr-bsh)*min(1,dt*0.25);",
               "q31=js; q32=bpr; q13=bsh;"])
def p118():
    warp = H_EIRS + H_EIRE + H_GLYPH + H_NUM + H_TVW + H_HASH + H_HSV + H_ROT + """sampler sampler_fc_bc_tvbaro;
float3 bc_jet(float s)
{
    float3 col = lerp(float3(0.08, 0.18, 0.60), float3(0.10, 0.75, 0.95), saturate(s * 3.0));
    col = lerp(col, float3(0.25, 0.95, 0.35), saturate(s * 3.0 - 0.9));
    col = lerp(col, float3(1.00, 0.90, 0.15), saturate(s * 3.0 - 1.6));
    col = lerp(col, float3(1.00, 0.25, 0.10), saturate(s * 3.0 - 2.2));
    return lerp(col, float3(1.0, 0.95, 0.95), saturate(s * 4.0 - 3.6));
}
float3 bc_ir(float s)
{
    float3 col = lerp(float3(0.05, 0.07, 0.14), float3(0.62, 0.62, 0.66), saturate(s * 2.2));
    col = lerp(col, float3(0.15, 0.35, 0.95), saturate(s * 5.0 - 2.4));
    col = lerp(col, float3(0.20, 0.90, 0.35), saturate(s * 5.0 - 3.0));
    col = lerp(col, float3(1.00, 0.90, 0.15), saturate(s * 5.0 - 3.6));
    col = lerp(col, float3(1.00, 0.20, 0.10), saturate(s * 5.0 - 4.1));
    return lerp(col, float3(1.0, 1.0, 1.0), saturate(s * 6.0 - 5.5));
}
shader_body
{
""" + C0 + MODEW(4) + """    float storm = step(q30, 3.5);
    // ---- 0: the jet stream
    float xp = 0.6 * frac(q11 * 0.21) - 0.3 + 0.6 * q27;
    float y0 = 0.07 * sin(c.x * 5.0 + q31 * 0.9) + 0.035 * sin(c.x * 11.0 - q31 * 1.4 + q24 * 2.0) - 0.02 + 0.05 * q19 * exp(-(c.x - xp) * (c.x - xp) * 30.0);
    float w = (0.125 + 0.035 * sin(c.x * 3.0 - q31 * 0.5)) * (1.0 + 0.25 * q1);
    float s = (c.y - y0) / w;
    float core = saturate(1.0 - s * s);
    float run = q11 * (1.0 + storm);
    float n1 = tex2D(sampler_noise_hq, float2(c.x * 1.2 - run * (0.15 + 0.6 * core), s * 0.9 + 0.5)).x;
    float n2 = tex2D(sampler_noise_hq, float2(c.x * 2.5 - run * (0.25 + 1.0 * core), s * 1.7 + 0.1)).y;
    float streak = smoothstep(0.48, 0.85, n1 * 0.6 + n2 * 0.5);
    float3 s0 = float3(0.01, 0.02, 0.06) + float3(0.04, 0.06, 0.12) * step(0.985, max(frac(c.x * 12.0), frac(c.y * 12.0)));
    float eir = bc_eire((c - float2(0.10, -0.12)) / float2(0.25, 0.37));
    s0 = lerp(s0, float3(0.05, 0.16, 0.08), eir);
    float fl0 = smoothstep(0.75, 0.0, abs(frac(s * 0.35 + 0.5) - 0.5) * 2.0 - 0.6) * (1.0 - core);
    s0 += float3(0.08, 0.14, 0.35) * fl0 * tex2D(sampler_noise_hq, float2(c.x * 1.0 - run * 0.05, s * 0.3)).x * 0.7;
    float3 jc = lerp(bc_jet(core * 0.95 + 0.05 * q3), lerp(float3(0.9, 0.10, 0.05), float3(1.0, 0.85, 0.75), core), storm);
    s0 += jc * (streak * (0.35 + 1.1 * core) + 0.18 * core) * (1.0 + 0.45 * q1) * step(abs(s), 1.05);
    s0 += float3(1.0, 1.0, 1.0) * step(0.985, bc_hash(floor(float2(c.x * 160.0 - run * 30.0 * core, s * 12.0)))) * core * q21;
    // ---- 1: down the eye of the storm
    float r = length(c) + 0.0001;
    float a = atan2(c.y, c.x);
    float z = 0.12 / r;
    float u = a * 0.4774648 + z * 0.35 + q31 * 0.15;
    float vv = z + q31 * 1.2;
    float cl = tex2D(sampler_noise_hq, float2(u, vv * 0.25)).x * 0.6 + tex2D(sampler_noise_hq, float2(u * 2.0, vv * 0.5) + float2(0.3, 0.3)).y * 0.4;
    float bands = 0.5 + 0.5 * sin(u * 12.566 + vv * 0.8);
    float dens = saturate(cl * 1.25 + bands * 0.35 - 0.38) * smoothstep(0.03, 0.10, r);
    float3 s1 = bc_ir(dens * (0.85 + 0.25 * q1));
    float3 sea = float3(0.02, 0.05, 0.12) + float3(0.6, 0.7, 0.8) * step(0.97, tex2D(sampler_noise_hq, c * 8.0 + float2(q11 * 0.05, 0.0)).x);
    s1 = lerp(sea, s1, smoothstep(0.035, 0.06, r));
    s1 += float3(1.0, 1.0, 1.0) * smoothstep(0.012, 0.0, abs(r - 0.06 - 0.01 * q1)) * 0.6;
    float la = q27 * 6.2832;
    float lad = abs(frac((a - la) * 0.1591549 + 0.5) - 0.5) * 6.2832;
    s1 += float3(0.85, 0.85, 1.0) * exp(-lad * lad * 10.0 - (r - 0.22) * (r - 0.22) * 90.0) * q19 * 1.4;
    s1 = lerp(s1, lerp(s1, float3(1.0, 0.15, 0.05) * dens, 0.6), storm);
    // ---- 2: the lightning map
    float2 mp = (c - float2(-0.19, -0.265)) / float2(0.36, 0.53);
    float land = bc_eirs(mp);
    float coast = land * (1.0 - bc_eirs(mp + float2(0.015, 0.0)) * bc_eirs(mp - float2(0.015, 0.0)) * bc_eirs(mp + float2(0.0, 0.010)) * bc_eirs(mp - float2(0.0, 0.010)));
    float3 s2 = lerp(float3(0.01, 0.02, 0.05), float3(0.05, 0.10, 0.08), land);
    s2 = lerp(s2, float3(0.25, 0.55, 0.45), coast);
    s2 += float3(0.03, 0.05, 0.10) * step(0.99, max(frac(c.x * 16.0), frac(c.y * 16.0)));
    float fj = 0.0;
    for (int i = 0; i < 14; i++)
    {
        float id = q20 - fj;
        float okj = step(0.0, id);
        float2 sp = float2(-0.19 + 0.36 * bc_hash(float2(id, 1.7)), -0.25 + 0.50 * bc_hash(float2(id, 2.9)));
        float2 dd = abs(c - sp);
        float mk = step(min(dd.x, dd.y), 0.0022) * step(max(dd.x, dd.y), 0.011 - 0.003 * step(4.5, fj));
        float3 ac = lerp(lerp(float3(1.0, 1.0, 0.85), float3(1.0, 0.65, 0.10), saturate(fj / 4.0)), float3(0.75, 0.10, 0.08), saturate(fj / 9.0 - 0.4));
        s2 = lerp(s2, ac * (1.0 - fj * 0.045), mk * okj);
        s2 += float3(0.8, 0.85, 1.0) * smoothstep(0.004, 0.0, abs(length(c - sp) - (1.0 - q19) * 0.10)) * q19 * step(fj, 0.5) * okj;
        fj += 1.0;
    }
    float2 kp = float2(-0.19 + 0.36 * bc_hash(float2(q2, 4.1)), -0.25 + 0.50 * bc_hash(float2(q2, 6.3)));
    s2 += float3(0.2, 0.5, 1.0) * smoothstep(0.003, 0.0, abs(length(c - kp) - (1.0 - q1) * 0.06)) * q1;
    s2 = lerp(s2, float3(1.0, 1.0, 1.0), bc_tvwords((c - float2(0.30, -0.22)) / float2(0.32, 0.08), 8.0));
    float cnt = q20 - 10000.0 * floor(q20 / 10000.0);
    s2 = lerp(s2, float3(1.0, 0.85, 0.20), bc_num(float2((c.x - 0.17) / (0.66 * 0.07), (c.y + 0.10) / 0.07), cnt, 4.0));
    // ---- 3: the barometer in the hall
    float2 wq = c * 6.0;
    float2 wf = frac(float2(wq.x + 0.5 * step(0.5, frac(floor(wq.y) * 0.5)), wq.y)) - float2(0.5, 0.5);
    float wr = length(wf);
    float3 wall = lerp(lerp(float3(0.45, 0.22, 0.07), float3(0.80, 0.50, 0.16), step(0.5, frac(wr * 7.0))), float3(0.86, 0.76, 0.55), step(0.43, wr)) * 0.62;
    float2 bp = (c - float2(0.0, -0.005)) / 0.50;
    float br = length(bp);
    wall *= 1.0 - 0.55 * smoothstep(0.56, 0.50, length(bp - float2(0.03, 0.04)));
    float3 dial = tex2D(sampler_fc_bc_tvbaro, bp + float2(0.5, 0.5)).xyz * 0.62;
    float th = clamp(1.05 - q32 * 1.5, -1.9, 1.9) + 0.04 * sin(q11 * 37.0) * q21 + q23 * 9.0 * storm;
    float th2 = clamp(1.05 - q13 * 1.5, -1.9, 1.9);
    float2 nd = float2(sin(th), -cos(th));
    float al = dot(bp, nd);
    float ac2 = dot(bp, float2(cos(th), sin(th)));
    float ndl = step(-0.11, al) * step(al, 0.33) * step(abs(ac2), lerp(0.009, 0.0025, saturate((al + 0.11) / 0.44)));
    ndl = max(ndl, step(0.28, al) * step(al, 0.345) * step(abs(ac2), (0.345 - al) * 0.30));
    ndl = max(ndl, smoothstep(0.006, 0.002, abs(length(bp + nd * 0.085) - 0.024)));
    float2 nd2 = float2(sin(th2), -cos(th2));
    float al2 = dot(bp, nd2);
    float ac3 = dot(bp, float2(cos(th2), sin(th2)));
    float set2 = step(0.0, al2) * step(al2, 0.30) * step(abs(ac3), 0.0035);
    float3 dcol = lerp(dial, float3(0.80, 0.62, 0.25), set2);
    dcol = lerp(dcol, float3(0.06, 0.10, 0.32), ndl);
    dcol = lerp(dcol, float3(0.75, 0.60, 0.30) * (0.7 + 0.5 * smoothstep(0.03, 0.0, length(bp + float2(0.006, 0.008)))), step(br, 0.028));
    float glare = smoothstep(0.10, 0.0, abs(dot(bp, float2(0.7071, -0.7071)) - (0.35 - 0.7 * frac(q11 * 0.12))));
    dcol += float3(1.0, 0.97, 0.9) * glare * (0.06 + 0.12 * q1) * step(br, 0.45);
    float3 s3 = lerp(wall, dcol, step(br, 0.497));
    s3 = lerp(s3, lerp(s3, float3(1.0, 0.25, 0.1) * dot(s3, float3(0.4, 0.4, 0.2)) * 1.4, 0.5), storm);
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.45, 0.35, 0.03)


# ---------------------------------------------------------------- stories for the newsroom's monitors
# bc_story(p, s): 0-7 the puca's animals, 8-12 the teapots, puffin, mirror ball and harpist (bc_trace 2-6),
# 13-20 sheep, lighthouse, donkey, ice-cream, gull, jellyfish, caravan and barn owl (bc_trace2). All from photographs.
H_STORY = H_PUCA + H_TRACE + H_TRACE2 + """float bc_story(float2 p, float s)
{
    float a = bc_puca(p, s) * step(s, 7.5);
    float b = bc_trace(p, s - 6.0) * step(7.5, s) * step(s, 12.5);
    float t2 = s - 13.0;
    float d = bc_trace2(p, t2 + step(0.5, t2)) * step(12.5, s);
    return a + b + d;
}
"""


# ================================================================= 119 Newsroom
# Breaking Beat's newsroom, the bits the viewers don't usually see. Modes: the video wall, twelve monitors each on
# its own story (the animals and everything else cut from photographs), one going to static on the snare, a LIVE
# tally lit on each kick, and every so often the whole wall showing one picture; the markets, a live chart of the
# night's bass, mids and tops crawling across with the slogans ticking along underneath; the sting, BREAKING BEAT
# in chrome slamming in on each flash over the rays, a glint sweeping it, a lens flare on the kick; and down the
# line, four of the animals interviewed live from four towns, the one talking picked by the snare.
# drop: the red BREAKING BEAT band across the middle and every screen on the same story, until the third flash.
@preset("119 Newsroom", nmodes=4, every=12, init=["mka=1; mkb=1; mkc=1;"],
        frame=["mka=mka+(min(sbass,2.5)-mka)*min(1,dt*5); mkb=mkb+(mid_att-mkb)*min(1,dt*5); mkc=mkc+(treb_att-mkc)*min(1,dt*5); q31=mka; q32=mkb; q13=mkc;"])
def p119():
    warp = H_STORY + H_TOWNS + H_TVW + H_W10 + H_HASH + H_HSV + H_ROT + """shader_body
{
""" + C0 + MODEW(4) + """    float hb = frac(0.60 + q24 * 0.13);
    float3 navy = bc_hsv(hb, 0.85, 0.22);
    float3 redc = bc_hsv(hb + 0.40, 0.90, 0.85);
    float3 goldc = float3(1.0, 0.82, 0.30);
    float brk = step(q30, 2.5);
    float big = floor(bc_hash(float2(q24, floor(q10 / 16.0))) * 7.99);
    // ---- 0: the video wall
    float uni = max(step(0.5, frac(q10 / 16.0)), brk);
    float2 wg = float2((c.x + 0.5) * 4.0, (c.y + 0.28125) / 0.1875);
    float2 wid = floor(wg);
    float2 wf = frac(wg) - float2(0.5, 0.5);
    float2 sp = wf * float2(0.25, 0.1875);
    float mi = wid.x + wid.y * 4.0;
    float scr = step(abs(wf.x), 0.46) * step(abs(wf.y), 0.43);
    float st = floor(bc_hash(float2(mi, floor(q20 / 12.0 + bc_hash(float2(mi, 2.0))))) * 20.99);
    float vs = lerp(bc_story(sp / 0.17, st), bc_puca(c / 0.56, big), uni);
    float tone = saturate((vs - 0.25) / 0.75);
    float3 tint = lerp(navy * 1.5, lerp(goldc, float3(1.0, 1.0, 1.0), 0.4), tone);
    float3 bgm = lerp(lerp(navy * 2.2, redc * 0.7, step(0.5, frac(mi * 0.37 + 0.2))), navy * 2.0, uni);
    float3 mon = lerp(bgm * (0.82 + 0.18 * sin(c.y * 1100.0)), tint, step(0.12, vs));
    float stat = step(0.3, q19) * step(abs(mi - floor(q27 * 11.99)), 0.5) * (1.0 - uni);
    float nz = bc_hash(floor(c * 300.0) + float2(floor(q11 * 30.0), 0.0));
    mon = lerp(mon, float3(nz, nz, nz), stat);
    float live = step(abs(mi - (q2 - 12.0 * floor(q2 / 12.0))), 0.5) * (1.0 - uni);
    mon = lerp(mon, redc * 1.3, step(length(sp - float2(0.097, -0.068)), 0.008) * live);
    float3 s0 = lerp(float3(0.03, 0.03, 0.05), mon, scr);
    // ---- 1: the markets (the chart is drawn by the pen on the right and scrolls left, frame by frame)
    float inch = step(abs(c.x + 0.02), 0.385) * step(abs(c.y - 0.01), 0.19);
    float3 s1 = tex2D(sampler_main, uv + float2(0.0022, 0.0)).xyz * 0.998 * inch;
    float pen = step(0.355, c.x) * step(c.x, 0.365);
    float yk = 0.17 - saturate(q31 * 0.40) * 0.33;
    float ys = 0.17 - saturate(q32 * 0.33) * 0.33;
    float yh = 0.17 - saturate(q13 * 0.33) * 0.33;
    s1 = max(s1, float3(0.2, 0.9, 1.0) * smoothstep(0.009, 0.004, abs(c.y - yk)) * pen);
    s1 = max(s1, float3(1.0, 0.3, 0.8) * smoothstep(0.009, 0.004, abs(c.y - ys)) * pen);
    s1 = max(s1, float3(1.0, 0.85, 0.2) * smoothstep(0.009, 0.004, abs(c.y - yh)) * pen);
    // ---- 2: the sting
    float ra = atan2(c.y, c.x);
    float3 s2 = lerp(redc * 0.45, redc * 0.80, step(0.5, frac(ra * 2.5465 + q11 * 0.06))) * saturate(1.2 - 1.6 * length(c));
    float2 lp = c * (1.0 + 1.6 * q9 * q9);
    float2 vp = float2(0.0, 0.20);
    float ext = 0.0;
    float fk = 1.0;
    for (int i = 0; i < 10; i++)
    {
        float2 ep = lp + (lp - vp) * fk * 0.012;
        ext = max(ext, bc_words10(ep / float2(0.90, 0.225), 5.0) * (1.0 - fk * 0.05));
        fk += 1.0;
    }
    float front = bc_words10(lp / float2(0.90, 0.225), 5.0);
    float ty2 = lp.y / 0.09;
    float3 chr = lerp(lerp(float3(0.70, 0.82, 1.0), float3(1.0, 1.0, 1.0), saturate(-ty2 - 0.2)), lerp(float3(0.22, 0.16, 0.10), float3(1.0, 0.85, 0.45), saturate(ty2)), step(-0.05, ty2));
    chr += float3(1.0, 1.0, 1.0) * smoothstep(0.05, 0.0, abs(lp.x + lp.y * 0.6 - (frac(q11 * 0.35) * 2.6 - 1.3))) * 0.8;
    s2 = lerp(s2, lerp(redc * 0.35, float3(0.04, 0.02, 0.03), 0.5) * (0.6 + 0.4 * ext), step(0.05, ext));
    s2 = lerp(s2, chr, front);
    float2 fp = c - float2(0.28, -0.04);
    s2 += float3(1.0, 0.9, 0.7) * (exp(-abs(fp.y) * 220.0) * exp(-abs(fp.x) * 7.0) * 0.8 + smoothstep(0.03, 0.0, length(fp))) * q1;
    float strap = step(0.150, c.y) * step(c.y, 0.205) * step(c.x, -0.45 + 1.6 * saturate(1.0 - q9 * 2.0));
    s2 = lerp(s2, float3(1.0, 1.0, 1.0), strap);
    s2 = lerp(s2, navy, bc_words10((c - float2(-0.12, 0.1775)) / float2(0.60, 0.15), 6.0) * strap);
    // ---- 3: down the line
    float2 bq = float2(step(0.0, c.x), step(0.0, c.y));
    float bi = bq.x + bq.y * 2.0;
    float2 lp3 = c - float2(lerp(-0.245, 0.245, bq.x), lerp(-0.138, 0.138, bq.y));
    float inb = step(abs(lp3.x), 0.235) * step(abs(lp3.y), 0.128);
    float isSp = step(abs(bi - floor(q27 * 3.99)), 0.5);
    float an0 = floor(bc_hash(float2(floor(q10 / 12.0), floor(q12 * 10.0))) * 7.99) + bi * 2.0 + step(1.5, bi);
    float an3 = lerp(an0 - 8.0 * floor(an0 / 8.0), big, brk);
    float3 studio = bc_hsv(hb + bi * 0.21, 0.55, 0.45) * (1.0 - 1.5 * abs(lp3.x));
    float va = bc_puca((lp3 - float2(0.0, 0.012)) / (0.25 * (1.0 + 0.05 * q1 * isSp)), an3);
    float ta = saturate((va - 0.25) / 0.75);
    float3 box = lerp(studio, lerp(float3(0.15, 0.10, 0.07), float3(1.0, 0.92, 0.80), ta), step(0.12, va));
    float cap = step(0.065, lp3.y) * step(lp3.y, 0.115) * step(-0.225, lp3.x) * step(lp3.x, 0.05);
    box = lerp(box, redc, cap);
    box = lerp(box, float3(1.0, 1.0, 1.0), bc_tvtowns((lp3 - float2(-0.0875, 0.09)) / float2(0.26, 0.055), floor(frac((floor(q12 * 16.0) + bi * 5.0 + floor(q10 / 12.0) * 3.0) / 16.0) * 16.0 + 0.5)) * cap);
    float lvb = step(abs(lp3.x + 0.19), 0.035) * step(abs(lp3.y + 0.10), 0.016);
    box = lerp(box, redc, lvb);
    box = lerp(box, float3(1.0, 1.0, 1.0), bc_tvwords((lp3 - float2(-0.19, -0.10)) / float2(0.10, 0.025), 15.0));
    box *= lerp(0.55, 1.0, isSp);
    float edge = inb * (1.0 - step(abs(lp3.x), 0.229) * step(abs(lp3.y), 0.122));
    float3 s3 = lerp(navy * 0.6, box, inb);
    s3 = lerp(s3, goldc, edge * isSp);
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    float band = brk * step(abs(c.y), 0.115);
    col = lerp(col, redc, band);
    col = lerp(col, float3(1.0, 1.0, 1.0), bc_words10(c / float2(0.90, 0.225), 5.0) * band);
    ret = col;
}
"""
    comp = H_SLOGANS + H_TVW + H_GLYPH + H_NUM + H_STR + H_HASH + H_HSV + """shader_body
{
""" + MODEW(4) + """    uv = (uv - float2(0.5, 0.5)) / (1.0 + 0.03 * q1) + float2(0.5, 0.5);
""" + COMP_POST.replace("GLOW", "0.40") + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float hb = frac(0.60 + q24 * 0.13);
    float3 navy = bc_hsv(hb, 0.85, 0.22);
    float3 goldc = float3(1.0, 0.82, 0.30);
    float inch = step(abs(c.x + 0.02), 0.385) * step(abs(c.y - 0.01), 0.19);
    float3 mk = navy * 0.9 * inch + col;
    float grid = step(0.993, frac((c.y + 0.5) * 20.0)) + step(0.996, frac((c.x + 0.5) * 12.5));
    mk += float3(0.15, 0.18, 0.30) * grid * inch;
    mk = lerp(mk, navy * 0.5, step(c.y, -0.19));
    mk = lerp(mk, goldc, bc_tvwords((c - float2(-0.30, -0.235)) / float2(0.32, 0.08), 9.0));
    float3 lc0 = float3(0.2, 0.9, 1.0);
    float3 lc1 = float3(1.0, 0.3, 0.8);
    float3 lc2 = float3(1.0, 0.85, 0.2);
    float2 tq = float2((c.x - 0.38) / (0.66 * 0.026), 0.0);
    float l0 = bc_str4(float2(tq.x, (c.y + 0.12) / 0.026), 11.0, 10.0, 28.0, 28.0, 4.0) + bc_num(float2(tq.x, (c.y + 0.09) / 0.026), 100.0 + floor(q31 * 60.0), 3.0);
    float l1 = bc_str4(float2(tq.x, (c.y + 0.03) / 0.026), 22.0, 18.0, 13.0, 28.0, 4.0) + bc_num(float2(tq.x, (c.y - 0.00) / 0.026), 100.0 + floor(q32 * 50.0), 3.0);
    float l2 = bc_str4(float2(tq.x, (c.y - 0.06) / 0.026), 29.0, 24.0, 25.0, 28.0, 4.0) + bc_num(float2(tq.x, (c.y - 0.09) / 0.026), 100.0 + floor(q13 * 50.0), 3.0);
    mk = lerp(mk, lc0, l0);
    mk = lerp(mk, lc1, l1);
    mk = lerp(mk, lc2, l2);
    float2 ap = float2(c.x - 0.465, 0.0);
    float tri0 = step(abs(ap.x), (c.y + 0.09 + 0.010) * 0.7) * step(abs(c.y + 0.09), 0.010);
    float tri0d = step(abs(ap.x), (0.010 - (c.y + 0.09)) * 0.7) * step(abs(c.y + 0.09), 0.010);
    mk = lerp(mk, lerp(float3(1.0, 0.25, 0.2), float3(0.3, 1.0, 0.4), step(0.3, q1)), lerp(tri0d, tri0, step(0.3, q1)));
    float tri1 = step(abs(ap.x), (c.y + 0.010) * 0.7) * step(abs(c.y), 0.010);
    float tri1d = step(abs(ap.x), (0.010 - c.y) * 0.7) * step(abs(c.y), 0.010);
    mk = lerp(mk, lerp(float3(1.0, 0.25, 0.2), float3(0.3, 1.0, 0.4), step(0.3, q19)), lerp(tri1d, tri1, step(0.3, q19)));
    float tri2 = step(abs(ap.x), (c.y - 0.09 + 0.010) * 0.7) * step(abs(c.y - 0.09), 0.010);
    float tri2d = step(abs(ap.x), (0.010 - (c.y - 0.09)) * 0.7) * step(abs(c.y - 0.09), 0.010);
    mk = lerp(mk, lerp(float3(1.0, 0.25, 0.2), float3(0.3, 1.0, 0.4), step(0.3, q21)), lerp(tri2d, tri2, step(0.3, q21)));
    float tk = step(0.212, c.y);
    mk = lerp(mk, navy * 0.6, tk);
    float xx = c.x + q11 * 0.10;
    float slot = floor(xx / 0.32);
    float si = slot - NSLOG * floor(slot / NSLOG);
    mk = lerp(mk, goldc, bc_slogans(float2((frac(xx / 0.32) - 0.5) * 0.32 / 0.30, (c.y - 0.2465) / 0.075), si) * tk);
    col = lerp(col, mk, m1);
    col *= 1.0 - 0.35 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ---------------------------------------------------------------- hexagons, as in the Causeway presets
H_HEX = """float4 bc_hexc(float2 p)
{
    float2 r = float2(1.0, 1.7320508);
    float2 h = r * 0.5;
    float2 a = p - r * floor(p / r) - h;
    float2 b = (p - h) - r * floor((p - h) / r) - h;
    float2 gv = lerp(b, a, step(dot(a, a), dot(b, b)));
    return float4(gv.x, gv.y, p.x - gv.x, p.y - gv.y);
}
float bc_hexd(float2 q)
{
    q = abs(q);
    return max(dot(q, float2(0.5, 0.8660254)), q.x);
}
"""


# ================================================================= 120 The Count
# The count centre, with the approved slogans standing as the candidates. Modes: the swingometer, its needle
# swinging with the bass; the race to the quota, six slogans' bars growing count by count, the first over the
# line ELECTED; the map in hexagons (the Causeway's), a wave of declarations sweeping it on the kicks; and the
# tally sheet, a stroke on it for every kick, the fifth across the four. kick: the needle jumps, votes come in.
# snare: the rim flashes. drop: one slogan ELECTED in the middle of the screen, confetti, until the fourth flash.
@preset("120 The Count", nmodes=4, every=12, init=["ctm=0; lmd=0;"],
        frame=["ctm=if(above(abs(q14-lmd),0.5)+isdrop,0,ctm+dt); ctm=if(above(ctm,16),0,ctm); lmd=q14; q32=ctm;",
               "cw=cw+(0.3+0.5*energy+1.2*flash)*dt; q31=cw;"])
def p120():
    warp = H_EIRS + H_HEX + H_SLOGANS + H_TVW + H_GLYPH + H_NUM + H_HASH + H_HSV + H_ROT + """float3 bc_party(float k)
{
    float3 col = lerp(float3(1.0, 0.20, 0.55), float3(0.15, 0.85, 1.0), step(0.5, k));
    col = lerp(col, float3(1.0, 0.80, 0.15), step(1.5, k));
    col = lerp(col, float3(0.55, 1.0, 0.30), step(2.5, k));
    col = lerp(col, float3(0.70, 0.40, 1.0), step(3.5, k));
    return lerp(col, float3(1.0, 0.50, 0.20), step(4.5, k));
}
shader_body
{
""" + C0 + WOBBLE + MODEW(4) + """    float el = step(q30, 3.5);
    float seed = floor(q24 * 3.0 + q12 * 30.0);
    float3 studio = lerp(float3(0.03, 0.03, 0.10), float3(0.10, 0.06, 0.22), saturate(0.5 - c.y * 1.5));
    float3 title = float3(1.0, 1.0, 1.0) * bc_tvwords((c - float2(0.0, -0.235)) / float2(0.40, 0.10), 14.0);
    float3 s0 = float3(0.0, 0.0, 0.0);
    float3 s1 = s0;
    float3 s2 = s0;
    float3 s3 = s0;
    // ---- 0: the swingometer
    if (m0 > 0.001)
    {
    float2 g = c - float2(0.0, 0.17);
    float gr = length(g);
    float ga = atan2(g.x, -g.y);
    float th = clamp(0.9 * sin(q31 * 0.7) + (q3 - 1.0) * 0.45 + 0.20 * q1 * sin(q2 * 2.1), -1.45, 1.45);
    s0 = studio + float3(0.25, 0.20, 0.45) * smoothstep(0.40, 0.0, abs(c.x)) * smoothstep(0.0, 0.25, c.y) * 0.3;
    float face = step(gr, 0.34) * step(g.y, 0.0);
    float3 halfc = lerp(float3(1.0, 0.20, 0.55), float3(0.15, 0.85, 1.0), step(0.0, ga));
    s0 = lerp(s0, halfc * (0.35 + 0.25 * step(0.5, frac(gr * 18.0))) * (1.0 + 0.6 * smoothstep(0.08, 0.0, abs(ga - th))), face);
    float tick = step(abs(frac(ga * 5.7296 + 0.5) - 0.5), 0.06) * step(0.31, gr) * step(gr, 0.34) * step(g.y, 0.0);
    s0 = lerp(s0, float3(1.0, 1.0, 1.0) * (0.7 + 0.8 * q19), tick);
    float2 nd = float2(sin(th), -cos(th));
    float al = dot(g, nd);
    float ac = abs(dot(g, float2(cos(th), sin(th))));
    float ndl = step(0.0, al) * step(al, 0.31) * step(ac, 0.006 * (1.0 - al / 0.40)) + step(0.25, al) * step(al, 0.33) * step(ac, (0.33 - al) * 0.35);
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), ndl);
    s0 = lerp(s0, float3(0.9, 0.9, 1.0), step(gr, 0.022));
    s0 = lerp(s0, float3(1.0, 1.0, 1.0), bc_num(float2((c.x + 0.04) / (0.66 * 0.07), (c.y - 0.235) / 0.07), floor(abs(th) * 6.8), 2.0) + bc_glyphs((c - float2(0.085, 0.235)) / 0.07, 42.0));
    s0 += title;
    }
    // ---- 1: the race to the quota
    if (m1 > 0.001)
    {
    s1 = studio;
    float rr = floor((c.y + 0.205) / 0.07);
    float inr = step(-0.5, rr) * step(rr, 5.5);
    float ry = -0.17 + rr * 0.07;
    float hr = bc_hash(float2(rr, seed));
    float cand = floor(bc_hash(float2(rr + 11.0, seed)) * NSLOG);
    float votes = (0.45 + 0.75 * hr) * (1.0 - exp(-q32 * (0.10 + 0.14 * hr))) + 0.012 * q1 * step(abs(rr - (q2 - 6.0 * floor(q2 / 6.0))), 0.5);
    float quota = 0.72;
    float won = step(quota, votes);
    float bx = c.x + 0.10;
    float bar = step(0.0, bx) * step(bx, votes * 0.52) * step(abs(c.y - ry), 0.024) * inr;
    s1 = lerp(s1, lerp(bc_party(rr) * 0.85, float3(1.0, 0.82, 0.25), won) * (0.75 + 0.25 * step(0.5, frac(bx * 60.0 - q11 * 2.0))), bar);
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), bc_slogans((c - float2(-0.30, ry)) / float2(0.36, 0.075), cand) * inr);
    s1 = lerp(s1, float3(1.0, 0.95, 0.5), step(abs(c.x + 0.10 - quota * 0.52), 0.0018) * step(abs(c.y + 0.0), 0.22));
    s1 = lerp(s1, float3(1.0, 0.95, 0.5), bc_tvwords((c - float2(-0.10 + quota * 0.52, -0.235)) / float2(0.16, 0.04), 11.0));
    float2 sq = bc_rot(c - float2(-0.10 + votes * 0.52 - 0.06, ry), 0.18);
    s1 = lerp(s1, float3(0.95, 0.10, 0.15), bc_tvwords(sq / float2(0.20, 0.05), 10.0) * won * inr);
    s1 = lerp(s1, float3(1.0, 1.0, 1.0), bc_tvwords((c - float2(-0.40, -0.235)) / float2(0.14, 0.035), 12.0) + bc_num(float2((c.x + 0.32) / (0.66 * 0.035), (c.y + 0.235) / 0.035), 1.0 + floor(q32 / 2.5), 1.0));
    }
    // ---- 2: the map in hexagons
    if (m2 > 0.001)
    {
    float2 mp = (c - float2(-0.19, -0.265)) / float2(0.36, 0.53);
    float4 hx = bc_hexc(c * 30.0);
    float2 hc = hx.zw / 30.0;
    float inl = bc_eirs((hc - float2(-0.19, -0.265)) / float2(0.36, 0.53));
    float hd = bc_hexd(hx.xy);
    float hface = smoothstep(0.47, 0.42, hd);
    float wave = floor(q2 * 0.5 - length(hc - float2(-0.05, 0.0)) * 9.0);
    float pk = floor(bc_hash(hx.zw + float2(wave, seed)) * 5.99);
    float3 hcol = bc_party(pk) * (0.55 + 0.35 * hface);
    s2 = studio + float3(0.05, 0.06, 0.12) * smoothstep(0.47, 0.42, hd);
    s2 = lerp(s2, hcol * (1.0 + 0.6 * q1 * smoothstep(0.06, 0.0, abs(frac(q2 * 0.5 - length(hc - float2(-0.05, 0.0)) * 9.0) - 0.05))), hface * step(0.5, inl));
    s2 = lerp(s2, float3(1.0, 1.0, 1.0), smoothstep(0.03, 0.0, abs(hd - 0.47)) * step(0.5, inl) * 0.25);
    s2 += float3(1.0, 1.0, 1.0) * bc_tvwords((c - float2(0.30, -0.215)) / float2(0.32, 0.08), 14.0);
    float lg = 0.0;
    for (int i = 0; i < 6; i++)
    {
        float fi = lg;
        float2 lq = c - float2(0.30, -0.12 + fi * 0.06);
        s2 = lerp(s2, bc_party(fi), step(length(lq + float2(0.12, 0.0)), 0.014));
        s2 = lerp(s2, float3(1.0, 1.0, 1.0), bc_slogans((lq - float2(0.03, 0.0)) / float2(0.22, 0.055), floor(bc_hash(float2(fi + 11.0, seed)) * NSLOG)));
        lg += 1.0;
    }
    }
    // ---- 3: the tally sheet
    if (m3 > 0.001)
    {
    s3 = float3(0.035, 0.035, 0.05) * (0.80 + 0.40 * tex2D(sampler_noise_hq, c * 3.0).x);
    s3 = lerp(s3, float3(0.10, 0.18, 0.40), step(abs(frac((c.y + 0.5) / 0.07) - 0.5), 0.02) * 0.7);
    s3 = lerp(s3, float3(0.70, 0.12, 0.18), step(abs(c.x + 0.215), 0.0015));
    float tr = floor((c.y + 0.205) / 0.07);
    float tin = step(-0.5, tr) * step(tr, 5.5);
    float ty = -0.17 + tr * 0.07;
    float tc = floor(bc_hash(float2(tr + 11.0, seed)) * NSLOG);
    s3 = lerp(s3, float3(0.85, 0.85, 0.95), bc_slogans((c - float2(-0.355, ty)) / float2(0.27, 0.0675), tc) * tin);
    float nmk = floor(q2 * (0.35 + 0.30 * bc_hash(float2(tr, seed + 3.0))) + tr * 2.0);
    nmk = nmk - 40.0 * floor(nmk / 40.0);
    float xx = c.x + 0.19;
    float grp = floor(xx / 0.075);
    float gx = frac(xx / 0.075) * 0.075;
    float wob = 0.002 * sin(c.y * 300.0 + grp * 7.0);
    float mkk = floor((gx - 0.008) / 0.012);
    float vert = step(abs(gx - 0.014 - mkk * 0.012 + wob), 0.0018) * step(0.0, mkk) * step(mkk, 3.5) * step(grp * 5.0 + mkk + 0.5, nmk);
    float2 dg = float2(gx - 0.032, c.y - ty);
    float diag = step(abs(dg.y + dg.x * 0.55), 0.0022) * step(abs(dg.x), 0.030) * step(grp * 5.0 + 4.5, nmk);
    float mrk = saturate(vert + diag) * step(abs(c.y - ty), 0.024) * tin * step(0.0, xx) * step(grp, 7.5);
    s3 = lerp(s3, float3(0.80, 0.88, 1.0), mrk);
    float fresh = step(abs(grp * 5.0 + mkk + 1.0 - nmk), 0.5) * q1;
    s3 = lerp(s3, float3(0.9, 0.1, 0.2), mrk * fresh);
    }
    float3 col = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
    // ---- the drop: elected
    if (el > 0.5)
    {
    float2 cf = c * float2(16.0, 16.0) + float2(0.0, q11 * 3.0);
    float2 cid = floor(cf);
    float ch = bc_hash(cid + float2(floor(q24), 3.0));
    float2 cfr = bc_rot(frac(cf) - float2(0.5, 0.5), q11 * 3.0 * (ch - 0.5));
    float conf = step(abs(cfr.x), 0.16) * step(abs(cfr.y), 0.08) * step(0.55, ch);
    float3 ecol = lerp(col * 0.35, bc_party(floor(ch * 5.99)), conf);
    float win = floor(bc_hash(float2(q24, 7.0)) * NSLOG);
    float wbx = step(abs(c.x), 0.47) * step(abs(c.y + 0.03), 0.12);
    ecol = lerp(ecol, float3(0.05, 0.05, 0.12), wbx * 0.85);
    ecol = lerp(ecol, float3(1.0, 1.0, 1.0), bc_slogans((c - float2(0.0, -0.03)) / float2(0.90, 0.225), win));
    ecol = lerp(ecol, float3(0.95, 0.10, 0.15), bc_tvwords(bc_rot(c - float2(0.15, 0.14), -0.18) / float2(0.40, 0.10), 10.0));
    col = ecol;
    }
    ret = col;
""" + trails() + """}
"""
    return warp, rough_comp(0.35, 0.5, 0.03)


# ================================================================= 121 Flash of Genius
# More of Hamilton (59 Hamilton's Bridge). "Here as he walked by on the 16th of October 1843 Sir William Rowan
# Hamilton in a flash of genius discovered the fundamental formula for quaternion multiplication", says the plaque.
# Modes: the Hopf torus, the circles that quaternions wind round a doughnut, rainbow fibres flowing; the gimbal,
# three rings turning inside each other (the problem quaternions solve: on the drop two rings line up and lock);
# slerp, a grid of cubes turning smoothly from one orientation to the next on each flash in a wave; and his
# portrait as a field of little arrows, each turning by its own amount.
# kick: the torus swells, the arrows snap outward. snare: the fibres flash. hats: stars.
@preset("121 Flash of Genius", nmodes=4, every=12, init=["fa=0; fb=0; fg=0; sl=1;"],
        frame=["sp=(0.25+0.6*energy+1.6*flash)*dt; fa=fa+sp; fb=fb+sp*0.73; fg=fg+sp*1.31; sl=if(isstrobe,0,min(1,sl+dt*1.4));",
               "q31=fa; q32=fb; q18=fg; q13=sl;"])
def p121():
    warp = H_HEADS + H_W8 + H_TVW + H_SEG + H_HASH + H_HSV + H_ROT + """float bc_tor(float3 p, float R, float r)
{
    return length(float2(length(p.xz) - R, p.y)) - r;
}
float3 bc_qrot(float4 q, float3 v)
{
    float3 t = 2.0 * cross(q.xyz, v);
    return v + q.w * t + cross(q.xyz, t);
}
float4 bc_qrand(float k)
{
    float3 ax = normalize(float3(bc_hash(float2(k, 1.0)), bc_hash(float2(k, 2.0)), bc_hash(float2(k, 3.0))) - float3(0.5, 0.5, 0.5) + float3(0.001, 0.0, 0.0));
    float an = 1.2 + 2.0 * bc_hash(float2(k, 4.0));
    return float4(ax * sin(an * 0.5), cos(an * 0.5));
}
float4 bc_slerp(float4 a, float4 b, float t)
{
    float d = dot(a, b);
    b = lerp(b, -b, step(d, 0.0));
    d = abs(d);
    float th = acos(clamp(d, -1.0, 1.0));
    float s = sin(th);
    float4 r = lerp(lerp(a, b, t), (a * sin((1.0 - t) * th) + b * sin(t * th)) / max(s, 0.0001), step(0.001, s));
    return normalize(r);
}
float2 bc_gim(float3 p, float3 an)
{
    float3 q = p;
    q.xz = bc_rot(q.xz, an.x);
    float d0 = bc_tor(float3(q.x, q.z, q.y), 1.25, 0.055);
    q.yz = bc_rot(q.yz, an.y);
    float d1 = bc_tor(float3(q.x, q.z, q.y), 1.0, 0.055);
    q.xz = bc_rot(q.xz, an.z);
    float d2 = bc_tor(float3(q.x, q.z, q.y), 0.75, 0.055);
    float d = min(d0, min(d1, d2));
    return float2(d, lerp(lerp(2.0, 1.0, step(d1, d2)), 0.0, step(d0, min(d1, d2))));
}
shader_body
{
""" + C0 + MODEW(4) + """    float drp = step(q30, 3.5);
    float3 i3 = float3(0.15, 0.85, 1.0);
    float3 j3 = float3(1.0, 0.25, 0.70);
    float3 k3 = float3(1.0, 0.80, 0.20);
    float3 bg = lerp(float3(0.01, 0.01, 0.04), float3(0.05, 0.03, 0.12), saturate(0.4 - c.y * 1.5));
    bg += float3(1.0, 1.0, 1.0) * step(0.998, bc_hash(floor(c * 260.0))) * (0.35 + 0.9 * q21);
    float3 s0 = bg;
    float3 s1 = bg;
    // ---- 0: the Hopf torus
    if (m0 > 0.001)
    {
        float3 ro = float3(0.0, 0.0, -3.4);
        float3 rd = normalize(float3(c.x * 1.6, c.y * 1.6, 1.0));
        ro.yz = bc_rot(ro.yz, 0.7 + q31 * 0.35);
        rd.yz = bc_rot(rd.yz, 0.7 + q31 * 0.35);
        ro.xz = bc_rot(ro.xz, q32 * 0.4);
        rd.xz = bc_rot(rd.xz, q32 * 0.4);
        float tr = 0.42 * (1.0 + 0.10 * q1) + 0.30 * q23;
        float tt = 0.0;
        for (int i = 0; i < 48; i++)
        {
            tt += bc_tor(ro + rd * tt, 1.0, tr);
        }
        float3 p = ro + rd * tt;
        float got = step(bc_tor(p, 1.0, tr), 0.01) * step(tt, 9.0);
        float u = atan2(p.z, p.x);
        float vv = atan2(p.y, length(p.xz) - 1.0);
        float f1 = (u + vv) * 0.1591549 * 9.0 + q11 * 0.18;
        float f2 = (u - vv) * 0.1591549 * 9.0 - q11 * 0.10;
        float l1 = smoothstep(0.16, 0.06, abs(frac(f1) - 0.5));
        float l2 = smoothstep(0.08, 0.02, abs(frac(f2) - 0.5));
        float e = 0.003;
        float3 n = normalize(float3(bc_tor(p + float3(e, 0.0, 0.0), 1.0, tr) - bc_tor(p - float3(e, 0.0, 0.0), 1.0, tr), bc_tor(p + float3(0.0, e, 0.0), 1.0, tr) - bc_tor(p - float3(0.0, e, 0.0), 1.0, tr), bc_tor(p + float3(0.0, 0.0, e), 1.0, tr) - bc_tor(p - float3(0.0, 0.0, e), 1.0, tr)));
        float lam = saturate(dot(n, -normalize(float3(-0.5, -0.7, -0.6))) * 0.5 + 0.5);
        float3 tc = float3(0.12, 0.07, 0.22) * (0.35 + lam) + bc_hsv(floor(f1) / 9.0 + q11 * 0.02, 0.85, 1.0) * l1 * (0.65 + 0.8 * lam) * (1.0 + 0.8 * q19) + float3(0.6, 0.7, 1.0) * l2 * 0.45 * lam;
        s0 = lerp(bg + float3(0.20, 0.08, 0.35) * smoothstep(0.45, 0.0, length(c)) * 0.35, tc, got);
    }
    // ---- 1: the gimbal
    if (m1 > 0.001)
    {
        float3 an = float3(q31 * 0.8, lerp(q32 * 0.9, 1.5708, drp * smoothstep(0.0, 1.0, 1.0 - q23 * 0.5)), q18 * 1.1);
        float3 ro = float3(0.0, 0.0, -3.3);
        float3 rd = normalize(float3(c.x * 1.6, c.y * 1.6, 1.0));
        ro.yz = bc_rot(ro.yz, 0.35);
        rd.yz = bc_rot(rd.yz, 0.35);
        float tt = 0.0;
        for (int i2 = 0; i2 < 72; i2++)
        {
            tt += bc_gim(ro + rd * tt, an).x * 0.9;
        }
        float3 p = ro + rd * tt;
        float2 gd = bc_gim(p, an);
        float dd = gd.x;
        float wh = gd.y;
        float got = step(dd, 0.02) * step(tt, 9.0);
        float e = 0.003;
        float3 n = normalize(float3(bc_gim(p + float3(e, 0.0, 0.0), an).x - bc_gim(p - float3(e, 0.0, 0.0), an).x, bc_gim(p + float3(0.0, e, 0.0), an).x - bc_gim(p - float3(0.0, e, 0.0), an).x, bc_gim(p + float3(0.0, 0.0, e), an).x - bc_gim(p - float3(0.0, 0.0, e), an).x));
        float lam = saturate(dot(n, normalize(float3(0.5, -0.7, -0.5))));
        float spec = pow(saturate(dot(reflect(rd, n), normalize(float3(0.5, -0.7, -0.5)))), 24.0);
        float3 rc = lerp(lerp(k3, j3, step(0.5, wh)), i3, step(1.5, wh));
        float3 gc = rc * (0.18 + 0.85 * lam) + float3(1.0, 1.0, 1.0) * spec * (0.8 + 0.6 * q19);
        s1 = lerp(bg, gc, got);
        s1 += rc * 0.12 * smoothstep(0.3, 0.0, dd) * (1.0 - got);
        s1 = lerp(s1, float3(1.0, 0.95, 0.8), bc_words8((c - float2(0.0, 0.235)) / float2(0.40, 0.10), 9.0));
    }
    // ---- 2: slerp
    float2 gq = (c + float2(0.5, 0.25)) / 0.125;
    float2 gid = floor(gq);
    float2 gl = (frac(gq) - float2(0.5, 0.5)) * 0.125;
    float tw = smoothstep(0.0, 1.0, saturate(q13 * 1.8 - (gid.x + gid.y) * 0.07));
    float4 qa = bc_qrand(q10 - 1.0 + floor(q12 * 70.0));
    float4 qb = bc_qrand(q10 + floor(q12 * 70.0));
    float4 qq = bc_slerp(qa, qb, tw);
    float3 s2 = bg;
    float fa = 0.0;
    for (int i3 = 0; i3 < 3; i3++)
    {
        float fj = 0.0;
        for (int j3 = 0; j3 < 4; j3++)
        {
            float s1v = step(0.5, frac(fj * 0.5)) * 2.0 - 1.0;
            float s2v = step(1.5, fj) * 2.0 - 1.0;
            float3 A = lerp(lerp(float3(-1.0, s1v, s2v), float3(s1v, -1.0, s2v), step(0.5, fa)), float3(s1v, s2v, -1.0), step(1.5, fa));
            float3 B = lerp(lerp(float3(1.0, s1v, s2v), float3(s1v, 1.0, s2v), step(0.5, fa)), float3(s1v, s2v, 1.0), step(1.5, fa));
            float3 ra3 = bc_qrot(qq, A) * 0.034;
            float3 rb3 = bc_qrot(qq, B) * 0.034;
            float dseg = bc_seg(gl, ra3.xy / (1.0 + ra3.z * 3.0), rb3.xy / (1.0 + rb3.z * 3.0));
            float3 ec = lerp(lerp(i3, j3, step(0.5, fa)), k3, step(1.5, fa)) * 0.5 + bc_hsv((gid.x + gid.y) * 0.07 + q11 * 0.05 + fa * 0.12, 0.8, 0.7);
            s2 += ec * (smoothstep(0.0022, 0.0008, dseg) * (1.0 + 0.8 * q19) + smoothstep(0.010, 0.0, dseg) * 0.12);
            fj += 1.0;
        }
        fa += 1.0;
    }
    // ---- 3: the portrait in arrows
    float2 vg = c * 56.0;
    float2 vid = floor(vg);
    float2 vf = frac(vg) - float2(0.5, 0.5);
    float2 vc = (vid + float2(0.5, 0.5)) / 56.0;
    float hv = bc_heads((vc - float2(0.0, 0.02)) / 0.62, 7.0);
    float tone = saturate((hv - 0.25) / 0.75) * step(0.12, hv);
    float aw = q31 * 0.8 + tone * 6.2832 + lerp(0.0, atan2(vc.y, vc.x) - q31 * 0.8 - tone * 6.2832, q1 * 0.85);
    float2 dir = float2(cos(aw), sin(aw));
    float al = dot(vf, dir);
    float ac = dot(vf, float2(-dir.y, dir.x));
    float ln = 0.12 + 0.26 * tone;
    float arw = step(abs(ac), 0.08) * step(abs(al), ln) + step(abs(ac), (ln + 0.14 - al) * 0.75) * step(ln - 0.02, al) * step(al, ln + 0.14);
    float3 s3 = bg * 0.6 + lerp(bc_hsv(aw * 0.1591549, 0.75, 1.0), float3(1.0, 0.97, 0.9), tone * tone) * saturate(arw) * (0.10 + 1.7 * tone);
    s3 = lerp(s3, float3(1.0, 0.95, 0.85), bc_tvwords((c - float2(0.0, 0.235)) / float2(0.44, 0.11), 13.0));
    ret = s0 * m0 + s1 * m1 + s2 * m2 + s3 * m3;
}
"""
    return warp, comp_k(0.55, 0.40, 0.04)


if __name__ == "__main__":
    import sys
    for p in V7.main(sys.argv[1:] or None):
        print(p)
