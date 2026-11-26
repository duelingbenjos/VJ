"""Bog Couture Vol. 4 'Neo-Rave Bog' (presets 28-35): original presets in the spirit of the
neo-rave footage: UV haze, woodcut faces, sunburst halos, officialdom parody posters, horror-pun
flyers, pixel-scatter type, HUD brackets, mirrored neon creatures, lasers, inflatable smileys."""
import math
from build_presets import H_ROT, H_HASH, H_HSV, H_CELTIC, H_FASHION, H_SLOGANS, COMP_POST, atlas_fn, write_preset
from build_presets2 import atlas3_fn, H_PAINT
from build_presets3 import sdf_fn, morph
from photo_beasts import H_BEAST, beast_morph

H_FACES = atlas_fn("faces_line", 2, 2)
H_RURAL = atlas3_fn("rural", 4, 2)
H_SEG = """float bc_seg(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    float h = saturate(dot(pa, ba) / dot(ba, ba));
    return length(pa - ba * h);
}
"""
UV_HAZE = """    float hz1 = tex2D(sampler_noise_hq, c * 0.6 + float2(q11 * 0.015, q11 * 0.01)).x;
    float3 col = lerp(float3(0.06, 0.04, 0.30), float3(0.22, 0.20, 0.75), hz1 * 0.7) * (0.55 + 0.45 * smoothstep(0.5, -0.3, c.y));
"""
CROWD = """    float ccw = 0.036;
    float cci = floor(c.x / ccw);
    float crowd = 0.0;
    float3 sticks = float3(0.0, 0.0, 0.0);
    float cfk = -1.0;
    for (int ck = 0; ck < 3; ck++)
    {
        float cid = cci + cfk;
        float hh = bc_hash(float2(cid, 3.1));
        float h2 = bc_hash(float2(cid, 8.7));
        float hx = (cid + 0.5 + (hh - 0.5) * 0.5) * ccw;
        float hy = 0.215 + 0.02 * hh - 0.012 * q1 * step(0.5, h2);
        float rr = 0.014 + 0.004 * hh;
        crowd = max(crowd, smoothstep(rr + 0.002, rr, length(c - float2(hx, hy))));
        crowd = max(crowd, smoothstep(0.002, 0.0, length((c - float2(hx, hy + 0.05)) / float2(1.0, 1.3)) - 0.032));
        float up = step(0.62, h2);
        float sway = 0.01 * sin(q11 * 3.0 + hh * 6.28);
        float2 hand = float2(hx + 0.028 + sway, hy - 0.05 - 0.01 * q1);
        float arm = smoothstep(0.007, 0.004, bc_seg(c, float2(hx + 0.016, hy + 0.03), hand)) * up;
        crowd = max(crowd, arm);
        float stick = smoothstep(0.006, 0.0, bc_seg(c, hand, hand + float2(0.01, -0.035))) * up * step(0.5, hh);
        sticks += lerp(float3(0.4, 1.0, 0.2), float3(1.0, 0.9, 0.1), h2) * stick;
        cfk += 1.0;
    }
    col = lerp(col, float3(0.015, 0.01, 0.04), crowd);
    col += sticks * 1.3;
"""


def laser_fan(ex, ey, base, spread, n, colour, gate, width="0.0022"):
    """Fan of n beams from emitter (ex,ey) upward, centred on angle `base` (radians from vertical)."""
    return f"""    {{
        float2 le = c - float2({ex}, {ey});
        float ld = length(le) + 0.001;
        float la = atan2(le.x, -le.y);
        float lsp = {spread} / {n}.0;
        float lk = (la - ({base})) / lsp;
        float lf = abs(frac(lk + 0.5) - 0.5) * lsp * ld;
        float lon = step(abs(la - ({base})), {spread} * 0.5) * step(le.y, 0.0);
        float beam = (smoothstep({width}, 0.0, lf) + 0.25 * smoothstep({width} * 6.0, 0.0, lf)) * lon * {gate};
        col += {colour} * beam * (0.6 + 0.6 * hz1) * smoothstep(0.9, 0.0, ld);
    }}
"""


# ---- 'amp' layer: echo tunnel trails, beat camera punch, phrase-switched mirror/kaleidoscope ----
# Every ~8 s, on a (rate-capped) beat, a new 'phrase' starts: the echo tunnel flips between flying
# outward and sinking inward, the spin may reverse, and the comp shader switches symmetry mode.
# modes: 0 normal, 1 left/right mirror, 2 four-way mirror, 3 six-fold rotating kaleidoscope
def amp_frame(a):
    kn = len(a["modes"])
    init = ["phr=0; lastph=time; kmode=0; edir=if(above(rand(2),0),1,-1); sdir=if(above(rand(2),0),1,-1);"]
    fr = ["newph=above(time-lastph,8)*isstrobe; lastph=if(newph,time,lastph); phr=phr+newph;"]
    if kn > 1:
        fr.append("kmode=if(newph,kmode+1+rand(%d),kmode); kmode=kmode-%d*floor(kmode/%d);" % (kn - 1, kn, kn))
    fr.append("edir=if(newph,-edir,edir); sdir=if(newph*above(rand(10),3),-sdir,sdir);")
    fr.append("q13=pow(1-edir*(%.4f+0.025*flash),60/max(fps,10));" % a.get("zoom", 0.012))
    fr.append("q14=sdir*(%.4f+0.004*min(sbass,2.5))*60/max(fps,10);" % a.get("spin", 0.004))
    fr.append("q15=kmode; q16=pow(%.3f,60/max(fps,10));" % a.get("decay", 0.88))
    return init, fr


def amp_warp(warp, a):
    if not a.get("echo", True):
        return warp
    hue = a.get("hue", 0.0)
    code = """    float2 ecc = (uv - float2(0.5, 0.5)) * aspect.xy;
    float ecs = sin(q14);
    float ecn = cos(q14);
    ecc = float2(ecc.x * ecn - ecc.y * ecs, ecc.x * ecs + ecc.y * ecn) * q13;
    float2 euv = ecc / aspect.xy + float2(0.5, 0.5);
    float3 echo = tex2D(sampler_main, euv).xyz * q16 * step(abs(euv.x - 0.5), 0.5) * step(abs(euv.y - 0.5), 0.5);
"""
    if hue:
        # mixing with a channel rotation turns the hue but shrinks chroma; scale chroma back up
        comp = 1.0 / math.sqrt(1.0 - 3.0 * hue + 3.0 * hue * hue)
        code += "    echo = lerp(echo, echo.yzx, %.3f);\n" % hue
        code += "    float egr = (echo.x + echo.y + echo.z) * 0.3333;\n"
        code += "    echo = saturate(float3(egr, egr, egr) + (echo - float3(egr, egr, egr)) * %.3f);\n" % comp
    code += "    col = max(col, echo);\n"
    k = warp.rindex("    ret = col;")
    return warp[:k] + code + warp[k:]


def amp_comp(comp, a):
    modes = a["modes"]
    kmv = "%.1f" % modes[0]
    for i, m in enumerate(modes[1:], 1):
        kmv = "lerp(%s, %.1f, step(%.1f, q15))" % (kmv, m, i - 0.5)
    code = """    float2 kq = (uv - float2(0.5, 0.5)) * aspect.xy;
    kq = kq / (1.0 + %.3f * q1);
""" % a.get("punch", 0.05)
    if len(modes) > 1:
        code += """    float kmv = %s;
    float km1 = step(0.5, kmv) * step(kmv, 1.5);
    float km2 = step(1.5, kmv) * step(kmv, 2.5);
    float km3 = step(2.5, kmv);
    kq.x = lerp(kq.x, abs(kq.x), km1 + km2);
    kq.y = lerp(kq.y, abs(kq.y), km2);
    float kr = length(kq);
    float ka = atan2(kq.y, kq.x);
    float kf = ka - 1.0471976 * floor(ka / 1.0471976);
    kf = abs(kf - 0.5235988) + q4 * 0.15;
    kq = lerp(kq, float2(cos(kf), sin(kf)) * kr, km3);
""" % kmv
    code += "    uv = kq / aspect.xy + float2(0.5, 0.5);\n"
    i = comp.index("{", comp.index("shader_body")) + 1
    return comp[:i] + "\n" + code + comp[i:].lstrip("\n")


PRESETS = []


def preset(name, finish="full", amp=None):
    def deco(fn):
        PRESETS.append((name, fn, finish, amp))
        return fn
    return deco


# ================================================================= 28 Saint of the Bog
@preset("28 Saint of the Bog", finish="light", amp=dict(modes=(0, 3, 2), decay=0.84, zoom=0.012, spin=0.005, hue=0.10, punch=0.035))
def p28():
    # 26 Nov evening review ("same thing [traced images]. Can we get more pixels in."): inside the hexagon the drawn
    # Celtic symbols are replaced by saints in real stained glass (Patrick, Brigid, Brigid again, Columba; public-domain
    # and CC0 photographs, places.py), in full colour at 1024 px a saint, four times the detail the symbols had. Every
    # five seconds the window breaks down into big glass pixels, leaded like a mosaic, and builds back up as the next
    # saint; a snare knocks it briefly into pixels.
    from places import H_SAINT_RGB
    warp = H_HASH + H_HSV + H_SAINT_RGB + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + UV_HAZE + """    float r = length(c);
    float a = atan2(c.y, c.x);
    float rot = q4 * 0.25 + q10 * 0.07;
    float rk = a * 3.8197 + rot;
    float ri = floor(rk);
    float ray = step(0.50, frac(rk));
    float rlen = 0.40 + 0.04 * q1 + 0.04 * bc_hash(float2(ri, 1.0));
    float rays = ray * smoothstep(0.16, 0.19, r) * smoothstep(rlen, rlen - 0.02, r);
    float rh = frac(ri * 0.25 + q11 * 0.05 + q10 * 0.125);
    float3 rc = lerp(bc_hsv(rh, 0.9, 1.0), float3(1.0, 1.0, 1.0), step(0.75, frac(ri * 0.25)));
    col = lerp(col, rc * (0.80 + 0.2 * q9), rays);
    float2 hq = abs(c);
    float hd = max(hq.x * 0.8660254 + hq.y * 0.5, hq.y);
    col = lerp(col, float3(0.02, 0.0, 0.06), step(hd, 0.17));
    col += float3(0.2, 0.9, 1.0) * smoothstep(0.006, 0.0, abs(hd - 0.172)) * 1.3;
    col += float3(1.0, 0.2, 0.8) * smoothstep(0.005, 0.0, abs(hd - 0.185 - 0.01 * q1)) * 1.1;
    float dots = smoothstep(0.006, 0.0, abs(r - 0.45)) * step(0.7, frac(a * 9.549 - q11 * 0.6));
    col += bc_hsv(frac(a * 0.159 + q11 * 0.1), 0.8, 1.0) * dots;
    float fi = 0.0;
    for (int k = 0; k < 4; k++)
    {
        float da = fi * 1.5708 + q11 * 0.8;
        float2 dp = c - float2(cos(da), sin(da)) * 0.36;
        col = lerp(col, bc_hsv(frac(fi * 0.25 + q11 * 0.1), 0.6, 1.0), step(abs(dp.x) + abs(dp.y), 0.016 + 0.008 * q1));
        fi += 1.0;
    }
    float sP = 5.0;
    float sn = floor(q11 / sP + q12 * 7.0);
    float tr = smoothstep(0.62, 1.0, frac(q11 / sP));
    float blk = sin(3.14159 * tr);
    float pix = max(lerp(1.0 / 1024.0, 1.0 / 11.0, blk * blk), q19 * q19 / 36.0);
    float2 sp = c / (0.40 * (1.0 + 0.04 * q1));
    float2 pg = (sp + float2(0.5, 0.5)) / pix;
    float2 pq = (floor(pg) + float2(0.5, 0.5)) * pix - float2(0.5, 0.5);
    float si = sn - 4.0 * floor(sn / 4.0);
    float sj = si + 1.0 - 4.0 * step(2.5, si);
    float3 glass = lerp(bc_saint(pq, si), bc_saint(pq, sj), step(0.5, tr));
    float2 pf = abs(frac(pg) - float2(0.5, 0.5));
    float lead = smoothstep(0.40, 0.47, max(pf.x, pf.y)) * smoothstep(1.0 / 300.0, 1.0 / 60.0, pix);
    glass *= (0.80 + 0.35 * q1) * (1.0 - 0.75 * lead);
    float inhex = step(hd, 0.165);
    col = lerp(col, glass, inhex);
    ret = col;
}
"""
    comp = """shader_body
{
""" + COMP_POST.replace("GLOW", "0.7") + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.5 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# 29 Pixel Riot moved to build_presets9c.py (26 Nov evening review: new transitions, scenes)


# ================================================================= 30 HUD Ceili
@preset("30 HUD Ceili", finish="light", amp=dict(modes=(0, 3, 2), decay=0.90, zoom=0.012, spin=0.005, hue=0.10))
def p30():
    warp = H_HASH + H_HSV + H_ROT + """float bc_box(float2 p, float s, float w)
{
    float d = max(abs(p.x), abs(p.y)) - s;
    return smoothstep(w, 0.0, abs(d));
}
shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float base = q11 * 0.08 + q10 * 0.25;
    float3 col = lerp(bc_hsv(base + 0.75, 0.9, 0.10), bc_hsv(base + 0.55, 0.9, 0.22), smoothstep(0.45, 0.0, length(c)));
    float2 gq = frac((c + float2(0.0, q11 * 0.05)) * 18.0);
    col += bc_hsv(base + 0.6, 0.8, 0.10) * (step(gq.x, 0.05) + step(gq.y, 0.05));
    float2 m = float2(abs(c.x), abs(c.y));
    float b0 = q2 - 2.0 * floor(q2 / 2.0);
    float b1 = floor(q2 / 2.0) - 2.0 * floor(q2 / 4.0);
    float fi = 0.0;
    for (int k = 0; k < 5; k++)
    {
        float s = frac(q11 * 0.45 + fi * 0.2) * 0.42;
        float tun = bc_box(bc_rot(c, s * 2.0 * lerp(1.0, -1.0, b1)), s, 0.0035) * (1.0 - s / 0.42);
        col += bc_hsv(base + fi * 0.2, 0.9, 1.0) * tun * (0.6 + 0.8 * q1);
        fi += 1.0;
    }
    col += bc_hsv(base, 0.9, 1.0) * bc_box(bc_rot(c, q11 * 1.5), 0.03 + 0.015 * q1, 0.003);
    col += float3(1.0, 1.0, 1.0) * step(max(abs(c.x), abs(c.y)), 0.010 + 0.006 * q1);
    float2 bq = m - float2(0.13 + 0.04 * q1, 0.09 + 0.03 * q1);
    float brk = step(abs(bq.y), 0.0028) * step(-0.04, bq.x) * step(bq.x, 0.0) + step(abs(bq.x), 0.0028) * step(-0.04, bq.y) * step(bq.y, 0.0);
    col += bc_hsv(base + 0.33, 0.95, 1.0) * brk * 1.3;
    float2 sq = bc_rot(m - float2(0.30, 0.0), q11 * 2.0 + q2 * 0.785);
    col += bc_hsv(base + 0.5, 0.95, 1.0) * (bc_box(sq, 0.024 + 0.008 * q1, 0.003) + step(max(abs(sq.x), abs(sq.y)), 0.009) * b0) * 1.2;
    float2 kp = m - float2(0.22, 0.15);
    float key = bc_box(kp, 0.035, 0.0025) + bc_box(kp + float2(0.006, 0.006), 0.022, 0.0025) + bc_box(kp + float2(-0.004, 0.004), 0.009, 0.0025);
    col += bc_hsv(base + 0.16, 0.9, 1.0) * key;
    float a = atan2(c.y, c.x);
    float ring1 = smoothstep(0.003, 0.0, abs(length(c) - 0.20)) * step(0.6, frac(a * 3.0 + q11 * 1.2));
    float ring2 = smoothstep(0.003, 0.0, abs(length(c) - 0.235)) * step(0.5, frac(a * 6.0 - q11 * 0.9));
    col += bc_hsv(base + 0.8, 0.9, 1.0) * ring1 + bc_hsv(base + 0.1, 0.9, 1.0) * ring2;
    float lrow = step(abs(m.y - 0.245), 0.006) * step(0.3, frac(c.x * 40.0)) * step(frac(c.x * 40.0), 0.7);
    float lon = step(0.5, frac(floor(c.x * 40.0) * 0.137 + q11 * 3.0));
    col += bc_hsv(frac(c.x * 0.8 + q11 * 0.3), 0.9, 1.0) * lrow * lon;
    float sweep = smoothstep(0.012, 0.0, abs(c.x - (-0.5 + frac(q11 * 0.35) * 1.0))) * 0.3;
    col += bc_hsv(base + 0.4, 0.6, 1.0) * sweep;
    ret = col;
}
"""
    comp = """shader_body
{
""" + COMP_POST.replace("GLOW", "0.9") + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.4 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 31 Mirror Beasts
@preset("31 Mirror Beasts", finish="light", amp=dict(modes=(0, 2, 3), decay=0.90, zoom=0.012, spin=0.004, hue=0.08))
def p32():
    # 26 Nov evening review: "need original images". The two beasts are the sixteen animals cut out of photographs
    # (photo_beasts.py), facing each other like a heraldic pair, printed in three neon inks by their own tones.
    # snare: the inks swap; hats: the highlights sparkle.
    warp = H_HASH + H_BEAST + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
""" + UV_HAZE + """    col *= 0.5;
    float2 mc = float2(abs(c.x), c.y);
    float sz = 0.37 * (1.0 + 0.06 * q1);
    float2 sp = (mc - float2(0.205, 0.0)) / sz * float2(-1.0, 1.0);
""" + beast_morph("2.6", salt="53.0") + """    float swp = step(0.5, frac(q20 * 0.5));
    float3 inkA = lerp(float3(1.0, 0.2, 0.75), float3(0.15, 0.9, 1.0), swp);
    float3 inkB = lerp(float3(0.15, 0.9, 1.0), float3(1.0, 0.2, 0.75), swp);
    float spk = q21 * step(0.82, bc_hash(floor(sp * 60.0) + float2(q28, 0.0)));
    float3 body = lerp(inkA * 0.62, float3(0.08, 0.02, 0.16), mpr.z);
    body = lerp(body, lerp(inkB * 0.80, float3(1.0, 1.0, 1.0), 0.8 * spk), mpr.y);
    col = lerp(col, float3(0.03, 0.01, 0.08), mfill);
    col = lerp(col, body, mpr.x);
    col += inkA * mring2 + inkB * mring3;
    col = lerp(col, float3(1.0, 1.0, 1.0), mline * 0.85);
    float r = length(c);
    float a = atan2(c.y, c.x);
    float dring = smoothstep(0.004, 0.0, abs(r - 0.22)) * step(0.55, frac(a * 15.9155));
    float cross1 = smoothstep(0.0025, 0.0, abs(c.y)) * step(0.5, frac(c.x * 50.0)) * step(0.05, abs(c.x)) * step(abs(c.x), 0.40);
    float cross2 = smoothstep(0.0025, 0.0, abs(c.x)) * step(0.5, frac(c.y * 50.0)) * step(0.05, abs(c.y));
    float arcs = smoothstep(0.003, 0.0, abs(r - 0.30)) * step(abs(sin(a * 2.0 + q11 * 0.4)), 0.5);
    col += float3(0.2, 0.95, 1.0) * (dring + cross1 + cross2) * 0.8 + float3(1.0, 0.3, 0.8) * arcs;
    float flare = exp(-abs(c.y) * 90.0) * exp(-abs(c.x) * 2.5) * q9;
    col += float3(1.0, 1.0, 1.0) * flare * 1.4 + float3(1.0, 0.2, 0.8) * exp(-abs(c.y) * 25.0) * exp(-abs(c.x) * 1.5) * q9 * 0.5;
    ret = col;
}
"""
    comp = """shader_body
{
""" + COMP_POST.replace("GLOW", "0.7") + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.5 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# ================================================================= 32 Slogan Stack
@preset("32 Slogan Stack", amp=dict(modes=(0,), decay=0.78, zoom=0.010, spin=0.002, hue=0.0))
def p33():
    # 26 Nov evening (the party's theme is a deck of cards): 52 pickup on the drop. The stacks burst into a deck of
    # real cards (bc_cards) that tumble out and are dealt back face up, one by one, then turn back into the slogans.
    from cards import H_CARDS, H_PICKUP
    warp = H_SLOGANS + H_HASH + H_HSV + H_ROT + H_CARDS + H_PICKUP + """shader_body
{
    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float3 col = lerp(float3(0.02, 0.02, 0.12), float3(0.06, 0.08, 0.40), smoothstep(0.35, -0.2, length(c)));
    float ptd = -1.1542 * log(max(q23, 0.0001));
    float pvis = bc_pickvis(ptd);
    float sgn = lerp(1.0, -1.0, step(0.5, frac(q10 * 0.5)));
    float tilt = 0.9 * sgn;
    float2 p = float2(c.x + c.y * 0.35 * sgn, c.y / (1.0 + c.x * tilt));
    float rh = 0.055;
    float ri = floor(p.y / rh);
    float rf = frac(p.y / rh) - 0.5;
    float dirn = lerp(1.0, -1.0, step(0.5, frac(ri * 0.5)));
    float off = q11 * 0.06 * dirn + ri * 0.13;
    float u = frac((p.x + off) / 0.25) - 0.5;
    float widx = ri + floor(q11 / 6.0);
    widx = widx - NSLOG * floor(widx / NSLOG);
    float wm = bc_slogans(float2(u, rf * 1.05), widx);
    float region = step(abs(p.x), 0.46) * step(abs(p.y), 0.24);
    float dim = 0.55 + 0.45 * step(0.5, frac((ri + floor(q2)) * 0.5));
    float3 rowc = bc_hsv(frac(ri * 0.17 + q11 * 0.05 + q10 * 0.125), 0.8, 1.0);
    col = lerp(col, lerp(rowc, float3(1.0, 1.0, 1.0), step(0.99, dim)), wm * region * (0.45 + 0.55 * dim) * (1.0 - pvis));
    float4 pk = bc_pickup(c, ptd, q24 * 1.37 + q12, float2(0.0, 0.0), float2(0.40, 0.20), 0.095, 0.0);
    col = lerp(col, pk.xyz, pk.w);
    ret = col;
}
"""
    comp = """shader_body
{
""" + COMP_POST.replace("GLOW", "0.6") + """    float2 c = (uv - float2(0.5, 0.5)) * aspect.xy;
    col *= 1.0 - 0.6 * dot(c, c);
    ret = col;
}
"""
    return warp, comp


# 33 Slogan Towers, 34 Turbine Mandala and 35 Liquid Mosh moved to build_presets9c.py (26 Nov evening review:
# more scenes, colours and transitions, on the Vol. 7 scene machinery)


def main(only=None):
    paths = []
    for name, fn, finish, amp in PRESETS:
        if only and not any(o in name for o in only):
            continue
        warp, comp = fn()
        fi, fr = [], []
        if amp:
            warp, comp = amp_warp(warp, amp), amp_comp(comp, amp)
            fi, fr = amp_frame(amp)
        paths.append(write_preset(name, warp, comp, frame_extra=fr, init_extra=fi, finish=finish))
    return paths


if __name__ == "__main__":
    import sys
    for p in main(sys.argv[1:] or None):
        print(p)
