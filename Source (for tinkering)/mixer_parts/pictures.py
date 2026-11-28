"""Mixer SOURCES taken from the pictures of the pack's best presets (27 Nov 2026, after the Denon test: "viciously cut
anything not working... take the winners and work on those with a closer eye"). Dark and distorted first: every
source sits on black or near-black, so the motions (trails, tunnel, melt) and the looks (LED wall, night vision)
have room to stack on it.

These keep THE PART CONTRACT at the top of mixer.py: source code runs in the warp shader and sets float3 s from c
(centred position, x -0.5..0.5 across, y down, about -0.28..0.28), reading only the shared q-variables. q13-q18,
q31 and q32 belong to the lab, so the presets' own per-frame counters are rebuilt here from shared ones, with
mixer.py's shared helpers:
    a kick-stepped count that eases instead of jumping:  mx_kicks() (q2 - q1), mx_snares() (q20 - q19)
    a clock that runs faster with the bass:              q4 (travel)
    seconds since the last capped flash / kick / snare:  mx_since_flash() / mx_since_kick() / mx_since_snare()
    the first few flashes after a drop:                  mx_dropwin(4.0)
mixer.py puts every source in its own { } block, so its local names cannot clash with the motion's.
Helper names added here start with pic_; builder helpers reused verbatim keep their own key (rural, trace2, ...).
The Errortext pages here do without the teletext FLASH blink (TTX2_BLINK, below).
"""
from build_presets import H_FASHION, H_KNOT
from build_presets2 import H_RURAL, H_PAINT
from build_presets6 import H_TRACE2
from build_presets3 import sdf_fn
from photo_beasts import beast_morph
from errortext_kit import H_T2
from mixer import _indent


NEEDS = {
    # builder helpers, verbatim (same string under the same key is no clash)
    "rural": H_RURAL,          # bc_rural(p, k): the Vol. 2 rural paint-mask atlas (cell 2 = the silage bale handbag)
    "paint": H_PAINT,          # bc_paint(base, mask, cb, ca, cd): paints a mask's three channels
    "trace2": H_TRACE2,        # bc_trace2(p, k): CC0 cut-outs, 8 barn owl flying, 9 its face, 10 perched
    "fashion": H_FASHION,      # bc_fashion(p, k): Heel Storm's photo cut-outs (heel, bag, car, lipstick, perfume, shades)
    "knot": H_KNOT,            # sampler_fw_bc_knot: the knotwork tile
    # three turning angles, one per axis: each kick lurches one axis on (the axis of the kick's number mod 3), easing
    # in as the kick envelope falls; all three drift with the clock (59 Hamilton's Bridge accumulated these per frame)
    "pic_kaxes": """float3 pic_kaxes()
{
    float kk = q2 - 3.0 * floor(q2 / 3.0);
    float3 n = floor((float3(q2, q2, q2) + float3(3.0, 2.0, 1.0)) / 3.0);
    n -= q1 * float3(step(abs(kk), 0.5), step(abs(kk - 1.0), 0.5), step(abs(kk - 2.0), 0.5));
    return n * 0.9 + float3(0.31, 0.23, 0.17) * q11;
}
""",
    "pic_hamilton": """float pic_globe(float2 p, float rot, float lines, float3 ax)
{
    float d2 = dot(p, p);
    float zz = sqrt(max(1.0 - d2, 0.0));
    float3 n = float3(p.x, p.y, zz);
    n.xy = bc_rot(n.xy, ax.z + rot);
    n.yz = bc_rot(n.yz, ax.x + rot * 0.7);
    n.xz = bc_rot(n.xz, ax.y - rot * 0.4);
    float lat = abs(frac(asin(clamp(n.y, -1.0, 1.0)) * lines * 0.3183) - 0.5);
    float lon = abs(frac(atan2(n.z, n.x) * lines * 0.1591549) - 0.5);
    float grid = smoothstep(0.10, 0.02, min(lat, lon * sqrt(max(1.0 - n.y * n.y, 0.0)) * 2.0));
    return (grid * (0.45 + 0.55 * zz) + smoothstep(0.06, 0.0, abs(d2 - 0.96))) * step(d2, 1.0);
}
float4 pic_t4r(float4 v, float4 an)
{
    float2 xw = bc_rot(float2(v.x, v.w), an.x);
    v.x = xw.x;
    v.w = xw.y;
    float2 yw = bc_rot(float2(v.y, v.w), an.y);
    v.y = yw.x;
    v.w = yw.y;
    float2 zw = bc_rot(float2(v.z, v.w), an.z);
    v.z = zw.x;
    v.w = zw.y;
    float2 xz = bc_rot(float2(v.x, v.z), an.w);
    v.x = xz.x;
    v.z = xz.y;
    return v;
}
float2 pic_p4(float4 v)
{
    float3 p = v.xyz / (4.0 - v.w);
    return p.xy / (4.5 - p.z) * 6.0;
}
float2 pic_t4(float4 v, float4 an)
{
    return pic_p4(pic_t4r(v, an));
}
float pic_seg(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    float h = saturate(dot(pa, ba) / max(dot(ba, ba), 0.000001));
    return length(pa - ba * h);
}
""",
    # Owl Cam's thermal camera palette
    "pic_therm": """float3 pic_therm(float b)
{
    float3 o = lerp(float3(0.02, 0.0, 0.10), float3(0.45, 0.0, 0.55), saturate(b * 3.0));
    o = lerp(o, float3(1.0, 0.35, 0.05), saturate(b * 3.0 - 1.0));
    return lerp(o, float3(1.0, 0.95, 0.6), saturate(b * 3.0 - 2.0));
}
""",
    # Gabba: a row of four Celtic symbols (the mutations' stand-in for a slogan strip) and the machine parts
    "pic_gabba": """float pic_gsym(float2 p, float idx)
{
    float k = idx + floor(p.x * 4.0 + 0.5);
    k = k - 7.0 * floor(k / 7.0);
    float2 q = float2(frac(p.x * 4.0 + 0.5) - 0.5, p.y) * 1.15;
    return smoothstep(0.47, 0.53, bc_celtic(q, k)) * step(abs(p.x), 0.5) * step(abs(p.y), 0.5);
}
float pic_gear(float2 p, float gr, float teeth, float ga)
{
    float r = length(p);
    float a = atan2(p.y, p.x) + ga;
    float R = gr * (1.0 + 0.11 * smoothstep(-0.25, 0.25, cos(a * teeth)));
    return smoothstep(R + 0.002, R - 0.002, r) * smoothstep(gr * 0.16 - 0.002, gr * 0.16 + 0.002, r);
}
float4 pic_gearface(float2 p, float gr, float ga, float3 ink, float3 gY, float3 gK)
{
    float2 q = bc_rot(p, ga);
    float r = length(q);
    float an = atan2(q.y, q.x);
    float3 o = ink * (0.70 + 0.35 * smoothstep(gr, -gr, q.y));
    float hz = step(0.5, frac(an * 3.8197186));
    o = lerp(o, lerp(gK, gY, hz), step(gr * 0.74, r) * step(r, gr * 0.88));
    float spoke = step(abs(frac(an * 0.7957747) - 0.5), 0.17);
    float hole = (1.0 - spoke) * step(gr * 0.30, r) * step(r, gr * 0.66);
    float ln = smoothstep(0.005, 0.0, abs(r - gr * 0.74)) + smoothstep(0.005, 0.0, abs(r - gr * 0.88)) + smoothstep(0.005, 0.0, abs(r - gr * 0.30));
    o = lerp(o, gK, saturate(ln));
    return float4(o, 1.0 - hole);
}
float3 pic_r3(float3 v, float yaw, float pitch)
{
    float2 a = bc_rot(float2(v.x, v.z), yaw);
    v = float3(a.x, v.y, a.y);
    float2 b = bc_rot(float2(v.y, v.z), pitch);
    return float3(v.x, b.x, b.y);
}
float3 pic_cubecol(float3 p, float3 nrm, float b, float3 L, float idx, float3 gR, float3 gY, float3 gW, float3 gK, float tang)
{
    float3 an = abs(nrm);
    float2 fuv = (float2(p.z, p.y) * an.x + float2(p.x, p.z) * an.y + float2(p.x, p.y) * an.z) / b;
    float2 f = fuv * 0.5;
    float3 cx = lerp(gR * 0.75, gW * 0.9, smoothstep(0.47, 0.53, bc_celtic(bc_rot(f, tang) / 0.92, 0.0)));
    float3 cy = lerp(gK, gY * 0.8, step(0.5, frac((fuv.x + fuv.y) * 2.5 + q11 * 0.5)));
    float3 cz = lerp(gK, gY, pic_gsym(f / float2(0.94, 0.235), idx));
    float3 o = cx * an.x + cy * an.y + cz * an.z;
    float e = max(abs(fuv.x), abs(fuv.y));
    o = lerp(o, gK, smoothstep(0.90, 0.95, e));
    o += gW * smoothstep(0.95, 0.99, e) * q21 * 0.6;
    return o * (0.36 + 0.66 * saturate(dot(nrm, L)));
}
""",
    # the Causeway Puca print of a photographed animal: three inks by its own tones, a bright rim
    "pic_beast": """float3 pic_beast(float2 p, float k, float3 i1, float3 i2, float3 i3)
{
    float d = bc_bsdf(p, k);
    float t = saturate((max(bc_btone(p, k), 0.16) - 0.25) / 0.75);
    float3 o = lerp(lerp(i3 * 0.62, i1, step(0.26, t)), lerp(i2, float3(1.0, 1.0, 1.0), 0.40), step(0.58, t));
    o = lerp(o, lerp(i2, float3(1.0, 1.0, 1.0), 0.55), step(d, 0.60));
    return o * step(0.5, d);
}
""",
}
# bc_tx's teletext FLASH: every pixel at or below 0.9 brightness hidden on odd capped flashes. In Bog Couture.app the
# sheet is magnified with linear filtering, so that took the edges of all the text away every other flash (see
# mixer.py's TTX_BLINK), and the swing spread under the feedback motions; the mixer's pages do without it (the pack's
# Errortext presets keep it: they use errortext_kit.H_T2 itself)
TTX2_BLINK = "float fl = step(mx, 0.9) * step(0.5, frac(q10 * 0.5));"
assert H_T2.count(TTX2_BLINK) == 1
NEEDS.update({
    # the Errortext toolkit (errortext_kit.py, as build_presets9e.py uses it; bc_ttx2.png: the pages of the service,
    # 240 x 250 page pixels each) without the FLASH blink: bc_tx, bc_gl, bc_num, bc_hd, bc_tc, bc_bk, bc_bkc, bc_scr,
    # bc_lit (and its own bc_hash, merged with "hash")
    "ttx2": H_T2.replace(TTX2_BLINK, "float fl = 0.0;"),
    # a page of the service filling the screen: the glass (scan lines, dark edge; the header bar lights blue behind
    # its text for a moment on each capped flash, in place of the FLASH blink: 4% of the screen, so never a flash),
    # and subpages first..first+n-1 turning every `every` capped flashes, the new one painting in over the old from
    # the top, rows r0..r1 typing out at cps characters a second behind a blinking cursor. The time since the
    # subpage turned is estimated from the flashes since then (about 0.6 s apart while the tune runs) plus the time
    # since the last one.
    "pic_ttx": """float3 pic_crt(float3 o, float2 px)
{
    o = lerp(o, float3(0.0, 0.0, 0.8), step(px.y, 10.0) * (1.0 - bc_lit(o)) * q9 * 0.85);
    float2 e = abs(px / float2(240.0, 250.0) - float2(0.5, 0.5)) * 2.0;
    float inp = step(0.0, px.x) * step(px.x, 240.0) * step(0.0, px.y) * step(px.y, 250.0);
    return o * (0.80 + 0.20 * step(0.3, frac(px.y * 0.5))) * (1.0 - 0.25 * dot(e * e, e * e)) * inp;
}
float pic_sub(float first, float n, float every, float back)
{
    float sp = floor(q10 / every) - back;
    return first + sp - n * floor(sp / n);
}
float pic_age(float every)
{
    return (q10 - every * floor(q10 / every)) * 0.6 + mx_since_flash();
}
float3 pic_ttxpage(float2 px, float first, float n, float every, float r0, float r1, float cps)
{
    float age = pic_age(every);
    float row = floor(px.y / 10.0);
    float cl = floor(px.x / 6.0);
    float isnew = step(px.y, age * 500.0);
    float3 t = lerp(bc_tx(pic_sub(first, n, every, 1.0), px), bc_tx(pic_sub(first, n, every, 0.0), px), isnew);
    float k = (row - r0) * 40.0 + cl;
    float inr = step(r0 - 0.5, row) * step(row, r1 + 0.5) * isnew;
    float head = floor((age - 0.35) * cps);
    t *= 1.0 - inr * step(head, k);
    return max(t, float3(1.0, 1.0, 1.0) * inr * step(abs(k - head), 0.5) * step(head, (r1 - r0 + 1.0) * 40.0) * step(0.5, frac(q11 * 4.0)));
}
""",
    # P160's live weather (build_presets9e.py WEATHER): rain over the land crossing with the bass, spits on the hats,
    # lightning on the snare, the sun swelling on the kick; STATUS RED (the land red) on a drop
    "pic_weather": """float3 pic_rain(float2 bk, float3 t, float dropk)
{
    float land = step(0.5, t.y) * step(t.x, 0.5) * step(t.z, 0.5);
    float n = tex2D(sampler_noise_lq, bk * float2(0.011, 0.016) + float2(-q4 * 0.02, q11 * 0.002)).x;
    float rn = step(0.58 - 0.05 * q22, n);
    float sp = step(0.93 - 0.08 * q21, bc_hash(bk + float2(q28, 7.0))) * step(0.5, n);
    float3 o = lerp(t, float3(0.0, 1.0, 1.0), saturate(rn + sp) * land);
    return lerp(o, float3(1.0, 0.0, 0.0), land * dropk);
}
float pic_bolt(float2 bk, float x0, float y0, float y1)
{
    float x = x0 + floor(sin(bk.y * 1.3 + q20 * 2.1) * 1.6);
    return step(abs(bk.x - x), 0.5) * step(y0, bk.y) * step(bk.y, y1) * step(0.25, q19);
}
float3 pic_sun(float2 u, float r)
{
    float d = length(u);
    float a = atan2(u.y, u.x) * 0.1591549;
    float rays = step(r + 1.5, d) * step(d, r + 3.5 + 1.5 * q1) * step(0.5, frac(a * 8.0 + q4 * 0.05));
    return float3(1.0, 1.0, 0.0) * saturate(step(d, r + q1) + rays);
}
""",
    # Salmon of Knowledge's words (build_presets2.SALMON_WORDS): the slogan in two rings turning round the sun, raining
    # onto the water and leaping out of it; the kick-driven turn (q18 there) is the eased kick count here
    "pic_salmon": """float pic_salw(float2 c, float wl, float wA, float wB, float wC)
{
    float ink = 0.0;
    float2 d = c - float2(0.0, wl + 0.01);
    float r = length(d);
    float a = atan2(d.y, d.x);
    float kr = 0.4 * mx_kicks();
    float fi = 0.0;
    for (int i = 0; i < 2; i++)
    {
        float n = 5.0 + fi * 3.0;
        float seg = 6.28318 / n;
        float aa = a + q11 * (0.10 - 0.17 * fi) + kr * (0.12 - 0.20 * fi);
        float sid = floor(aa / seg);
        float a2 = aa - seg * (sid + 0.5);
        float2 k = float2(cos(a2), sin(a2)) * r;
        float R0 = 0.27 + 0.19 * fi;
        float wlen = 0.21 + 0.07 * fi;
        ink += bc_slogans(float2(k.y, R0 - k.x) / float2(wlen, wlen * 0.25), 0.0) * wA;
        fi += 1.0;
    }
    fi = 0.0;
    for (int j = 0; j < 2; j++)
    {
        float cw = 0.17 - 0.04 * fi;
        float gx = c.x / cw + 7.0 + fi * 0.5;
        float ci = floor(gx);
        float hs = bc_hash(float2(ci, 3.1 + fi * 5.0));
        float t = q11 * (0.16 + 0.12 * hs) + hs * 7.0;
        float yy = -0.32 + frac(t) * (wl + 0.33);
        ink += bc_slogans(float2((frac(gx) - 0.5) * cw, c.y - yy) / float2(cw * 0.88, cw * 0.22), 0.0) * wB * (0.75 + 0.25 * fi);
        fi += 1.0;
    }
    fi = 0.0;
    for (int m = 0; m < 3; m++)
    {
        float jt = q11 * 0.22 + fi * 0.37;
        float u = frac(jt);
        float ht = 0.20 + 0.035 * fi + 0.03 * q1;
        float2 pos = float2(-0.66 + 1.32 * u, wl + 0.02 - ht * sin(3.14159 * u));
        float szf = 0.30 + 0.05 * fi;
        ink += bc_slogans(bc_rot(c - pos, 0.9 * cos(3.14159 * u)) / float2(szf, szf * 0.25), 0.0) * wC;
        fi += 1.0;
    }
    return saturate(ink) * step(c.y, wl + 0.012);
}
""",
})
NEEDS.update({
    "cards": sdf_fn("cards"),          # bc_cards(p, k): the card pips and letters as distance fields (0-3 suits, 4 blank, 5-8 A K Q J)
    # 61 Knotwork Deck's playing card (bc_card there): a Celtic back (bone border, knotwork in one ink and gold, a spade
    # in the oval instead of the triskele, to keep to two textures) or a face (a big pip, the corner index)
    "pic_card": """float pic_rbox(float2 p, float2 b, float r)
{
    float2 d = abs(p) - b + float2(r, r);
    return length(max(d, float2(0.0, 0.0))) + min(max(d.x, d.y), 0.0) - r;
}
float4 pic_card(float2 qq, float face, float suit, float rank, float3 backA, float3 rainbow, float dropk)
{
    float3 bone = float3(0.52, 0.49, 0.41);
    float d = pic_rbox(qq, float2(0.5, 0.7), 0.09);
    float inside = smoothstep(0.015, -0.015, d);
    float kn = tex2D(sampler_fw_bc_knot, qq * 0.85 + float2(0.5, 0.5)).x;
    float strand = smoothstep(0.30, 0.70, kn);
    float3 gold = float3(1.0, 0.78, 0.30);
    float3 back = lerp(backA * 1.1, gold * (0.35 + 0.40 * kn), strand);
    back = lerp(bone, back, step(d, -0.075));
    back = lerp(back, backA * 0.5, smoothstep(0.012, 0.0, abs(d + 0.075)));
    float ell = step(length(qq / float2(0.25, 0.30)), 1.0);
    float sp = smoothstep(0.45, 0.55, bc_cards(qq / 0.42, 0.0));
    back = lerp(back, lerp(bone, backA * 0.8, sp), ell);
    float red = step(0.5, suit) * step(suit, 2.5);
    float3 ink = lerp(float3(0.06, 0.06, 0.09), float3(0.82, 0.06, 0.10), red);
    ink = lerp(ink, rainbow, dropk);
    float pip = smoothstep(0.45, 0.55, bc_cards(qq / 0.66, suit));
    float2 iq = -qq * sign(qq.y + 0.0001);
    float idx = smoothstep(0.45, 0.55, bc_cards((iq - float2(-0.34, -0.53)) / 0.21, 5.0 + rank));
    idx += smoothstep(0.45, 0.55, bc_cards((iq - float2(-0.34, -0.35)) / 0.14, suit));
    float3 ivory = float3(0.38, 0.36, 0.32);
    float3 fc = lerp(ivory, ink, saturate(pip + idx));
    fc = lerp(fc, ink * 0.6, smoothstep(0.010, 0.0, abs(d + 0.035)) * 0.6);
    float3 o = lerp(back, fc, face);
    o *= 1.0 - 0.6 * smoothstep(-0.03, 0.0, d);
    return float4(o, inside);
}
""",
})
NEED_DEPS = {"pic_card": ["knot", "cards"], "pic_hamilton": ["rot"], "pic_gabba": ["celtic", "rot"], "pic_beast": ["beast"],
             "pic_ttx": ["ttx2", "mx_since"], "pic_weather": ["hash"], "pic_salmon": ["slogans", "hash", "rot", "mx_kicks"]}

# the Causeway inks: cyan / pink / yellow, swapped round every fourth capped flash (the LED-wall presets swap them on
# every other one; with the animals this big that measured at the flash limit)
INKS = """float isw = step(0.5, frac(floor(q10 / 4.0) * 0.5));
float3 nA = lerp(float3(0.05, 0.90, 1.0), float3(1.0, 0.12, 0.62), isw);
float3 nB = lerp(float3(1.0, 0.12, 0.62), float3(1.0, 0.85, 0.10), isw);
float3 nC = lerp(float3(1.0, 0.85, 0.10), float3(0.35, 1.0, 0.40), isw);
"""
# Gabba's colours: blood red, hazard yellow, bone, black; red and yellow swap for the first four flashes after a drop
GINK = """float gdrp = mx_dropwin(4.0);
float3 gR = lerp(float3(0.82, 0.02, 0.03), float3(1.0, 0.82, 0.0), gdrp);
float3 gY = lerp(float3(1.0, 0.84, 0.0), float3(0.82, 0.02, 0.03), gdrp);
float3 gW = float3(1.0, 0.97, 0.92);
float3 gK = float3(0.02, 0.015, 0.015);
float gtang = 2.0943951 * mx_kicks();
"""

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= 13 Silage Bale Monogram
# The monogram canvas on the diagonal: bale handbags and triquetras alternating, the canvas sliding half a motif on
# every capped flash and breathing with the kicks, every other motif popping on the kick; the big bale bag swinging
# on its chain in the middle, black with gold chain and mint quilting. Colourway (brown/gold, black/pink,
# emerald/gold, purple/cyan) every sixteen flashes. The canvas is kept dark so the bags and the triquetras carry it.
src("silage", "Silage monogram", "bale handbags and triquetras on a dark monogram canvas, the big bag swinging in the middle",
    "13 Silage Bale Monogram", ["rural", "paint", "celtic", "rot", "hash", "mx_kicks"], """float scw = floor(q10 / 16.0) + floor(q12 * 4.0);
scw = scw - 4.0 * floor(scw / 4.0);
float sw1 = step(0.5, scw) * step(scw, 1.5);
float sw2 = step(1.5, scw) * step(scw, 2.5);
float sw3 = step(2.5, scw);
float3 scnv = (float3(0.30, 0.16, 0.07) * (1.0 - sw1 - sw2 - sw3) + float3(0.05, 0.03, 0.06) * sw1 + float3(0.02, 0.24, 0.15) * sw2 + float3(0.27, 0.05, 0.40) * sw3) * 0.32;
float3 sink = float3(0.95, 0.76, 0.36) * (1.0 - sw1 - sw3) + float3(1.0, 0.22, 0.62) * sw1 + float3(0.25, 0.95, 1.0) * sw3;
float2 sg = bc_rot(c, 0.7854) * (5.0 + 0.5 * sin(q11 * 0.4 + 0.3 * mx_kicks())) + float2((q10 - q9) * 0.5, q11 * 0.16);
float2 sid = floor(sg);
float2 slp = sg - sid - float2(0.5, 0.5);
float salt = frac((sid.x + sid.y) * 0.5);
float spop = 1.0 + 0.16 * q1 * step(0.5, frac(sid.x * 0.5 + floor(q2 * 0.5) * 0.5));
float2 ssp = bc_rot(slp, -0.7854) / (0.9 * spop);
float sedge = step(abs(slp.x), 0.48) * step(abs(slp.y), 0.48);
float sisb = step(salt, 0.25) * sedge;
float3 sbag = bc_rural(ssp, 2.0) * sisb;
float stri = smoothstep(0.47, 0.53, bc_celtic(ssp / 0.8, 1.0)) * (1.0 - sisb) * sedge;
float3 scol = bc_paint(scnv, sbag, lerp(scnv, sink, 0.15), sink * 0.55, sink * 0.42);
scol = lerp(scol, sink * 0.40, stri * 0.9);
float ssw = 0.22 * sin(q11 * 1.7) + 0.08 * q1;
float2 spv = float2(0.0, -0.175);
float2 shp = bc_rot(c - spv, ssw) + spv;
float ssz = 0.46 * (1.0 + 0.10 * q1);
float ssh = bc_rural((shp - float2(0.025, 0.025)) / ssz, 2.0).x;
scol *= 1.0 - 0.7 * ssh;
float3 shb = bc_rural(shp / ssz, 2.0);
scol = bc_paint(scol, shb, float3(0.03, 0.035, 0.035), float3(1.0, 0.84, 0.40), float3(0.30, 0.95, 0.62));
scol += float3(1.0, 0.95, 0.8) * step(0.993, bc_hash(floor(c * 60.0) + float2(floor(q11 * 12.0), q28))) * q21 * 0.8;
s = scol;
""")

# ================================================================= 59 Hamilton's Bridge
# The tesseract: a four-dimensional cube turned by two quaternions at once, its edges in the colours of i, j, k and
# the fourth axis. Each kick lurches it about one axis (the next in turn); a snare lights its edges and corners; a drop
# turns it inside out.
# 28 Nov: the turn is linear, so it is worked out once, on the four axes (it was 80 four-way turns a pixel, the slowest
# part in the Mixer); each corner is a sum of the turned axes and each edge adds twice one of them. Only the 32 real
# edges are drawn (from the corner whose bit is 0); the other 32 were always pushed out of reach and added nothing.
# Pixels outside the circle round the farthest corner (plus the glow, 0.07) skip the edges: nothing reaches them.
src("tesseract", "Tesseract", "a four-dimensional cube turning, edges in the colours of i, j and k, lurching on the kick",
    "59 Hamilton's Bridge", ["pic_kaxes", "pic_hamilton", "rot"], """float3 tax = pic_kaxes();
float4 tan4 = float4(tax.x * 0.55, tax.y * 0.45, tax.z * 0.50, q11 * 0.15 + q23 * 3.0);
float2 ttp = c / (0.30 * (1.0 + 0.06 * q1));
float3 ti3 = float3(0.15, 0.85, 1.0);
float3 tj3 = float3(1.0, 0.25, 0.70);
float3 tk3 = float3(1.0, 0.80, 0.20);
float3 tw3 = float3(0.55, 0.55, 0.75);
float3 tess = float3(0.0, 0.0, 0.0);
float4 tr0 = pic_t4r(float4(1.0, 0.0, 0.0, 0.0), tan4);
float4 tr1 = pic_t4r(float4(0.0, 1.0, 0.0, 0.0), tan4);
float4 tr2 = pic_t4r(float4(0.0, 0.0, 1.0, 0.0), tan4);
float4 tr3 = pic_t4r(float4(0.0, 0.0, 0.0, 1.0), tan4);
float trad = 0.0;
float tfr = 0.0;
for (int tri = 0; tri < 16; tri++)
{
    float4 trw = tr0 * (step(0.5, frac(tfr * 0.5)) * 2.0 - 1.0) + tr1 * (step(0.5, frac(floor(tfr * 0.5) * 0.5)) * 2.0 - 1.0);
    trw += tr2 * (step(0.5, frac(floor(tfr * 0.25) * 0.5)) * 2.0 - 1.0) + tr3 * (step(0.5, frac(floor(tfr * 0.125) * 0.5)) * 2.0 - 1.0);
    trad = max(trad, length(pic_p4(trw)));
    tfr += 1.0;
}
if (length(ttp) < trad + 0.08)
{
    float tfv = 0.0;
    for (int i = 0; i < 16; i++)
    {
        float b0 = step(0.5, frac(tfv * 0.5));
        float b1 = step(0.5, frac(floor(tfv * 0.5) * 0.5));
        float b2 = step(0.5, frac(floor(tfv * 0.25) * 0.5));
        float b3 = step(0.5, frac(floor(tfv * 0.125) * 0.5));
        float4 tw = tr0 * (b0 * 2.0 - 1.0) + tr1 * (b1 * 2.0 - 1.0) + tr2 * (b2 * 2.0 - 1.0) + tr3 * (b3 * 2.0 - 1.0);
        float2 tP = pic_p4(tw);
        if (b0 < 0.5)
        {
            float d0 = pic_seg(ttp, tP, pic_p4(tw + tr0 * 2.0));
            tess += ti3 * (smoothstep(0.014, 0.005, d0) + 0.18 * smoothstep(0.07, 0.0, d0));
        }
        if (b1 < 0.5)
        {
            float d1 = pic_seg(ttp, tP, pic_p4(tw + tr1 * 2.0));
            tess += tj3 * (smoothstep(0.014, 0.005, d1) + 0.18 * smoothstep(0.07, 0.0, d1));
        }
        if (b2 < 0.5)
        {
            float d2 = pic_seg(ttp, tP, pic_p4(tw + tr2 * 2.0));
            tess += tk3 * (smoothstep(0.014, 0.005, d2) + 0.18 * smoothstep(0.07, 0.0, d2));
        }
        if (b3 < 0.5)
        {
            float d3 = pic_seg(ttp, tP, pic_p4(tw + tr3 * 2.0));
            tess += tw3 * (smoothstep(0.014, 0.005, d3) + 0.18 * smoothstep(0.07, 0.0, d3));
        }
        tess += float3(1.0, 1.0, 1.0) * smoothstep(0.035, 0.012, length(ttp - tP)) * (0.4 + 0.8 * q19);
        tfv += 1.0;
    }
}
s = tess * (0.75 + 0.35 * q19);
""")

# The wire globes, four nested inside each other, each turning its own way; each kick swings them about the next axis
# in turn, a snare lights the lines, a drop bursts them outward and they re-form. Stars glint on the hats.
src("globes", "Quaternion globes", "four nested wire globes turning about a new axis on every kick, stars on the hats",
    "59 Hamilton's Bridge", ["pic_kaxes", "pic_hamilton", "rot", "hsv", "hash"], """float3 gax = pic_kaxes();
float ghb = frac(0.55 + q24 * 0.19);
float3 gneon = bc_hsv(ghb, 0.75, 0.9);
float3 gwarm = bc_hsv(ghb + 0.52, 0.7, 0.9);
float gsz = 1.0 + 0.6 * q23;
float3 gn = gneon * pic_globe(c / (0.265 * gsz), 0.0, 6.0, gax);
gn += gwarm * pic_globe(c / (0.19 * gsz), 1.3, 6.0, gax);
gn += bc_hsv(ghb + 0.3, 0.7, 0.9) * pic_globe(c / (0.125 * gsz), 2.6, 5.0, gax);
gn += float3(0.5, 0.5, 0.55) * pic_globe(c / (0.07 * gsz), 3.9, 4.0, gax);
s = gn * (0.66 + 0.16 * q19);
s += float3(0.8, 0.85, 1.0) * step(0.9985, bc_hash(floor(c * 240.0))) * (0.3 + 0.7 * q21);
""")

# The quaternion Julia set, a slice through it drifting in four dimensions so its shape keeps melting; the kicks
# push the constant round (the same three turning angles as the globes), a snare runs a bright band through the bands.
src("julia", "Quaternion Julia", "a quaternion Julia set melting as its slice drifts through four dimensions",
    "59 Hamilton's Bridge", ["pic_kaxes", "rot", "hsv"], """float3 jax = pic_kaxes();
float jhb = frac(0.55 + q24 * 0.19);
float2 jc = bc_rot(c, q11 * 0.05) * 3.2;
float4 jz = float4(jc.x, jc.y, 0.22 * sin(q11 * 0.11), 0.16 * cos(q11 * 0.07));
float4 jq = float4(-0.74 + 0.07 * sin(jax.x * 0.4), 0.13 + 0.07 * cos(jax.y * 0.5), 0.10 * sin(jax.z * 0.6), 0.05 * q3);
float jit = 0.0;
float jesc = 0.0;
float jtrap = 9.0;
for (int j = 0; j < 40; j++)
{
    float3 jv = jz.yzw;
    jz = float4(jz.x * jz.x - dot(jv, jv), 2.0 * jz.x * jv) + jq;
    jesc = max(jesc, step(4.0, dot(jz, jz)));
    jit += 1.0 - jesc;
    jtrap = lerp(min(jtrap, dot(jz.xy, jz.xy)), jtrap, jesc);
    jz = lerp(jz, float4(2.0, 0.0, 0.0, 0.0), jesc);
}
float jt = jit / 40.0;
float3 jul = bc_hsv(jt * 2.2 + jhb + q11 * 0.03, 0.85, pow(jt, 0.6)) * jesc * (0.8 + 0.6 * q19 * smoothstep(0.1, 0.0, abs(frac(jt * 6.0 - q11 * 0.5) - 0.5)));
jul += bc_hsv(jhb + 0.5 + sqrt(jtrap) * 1.2 - q11 * 0.04, 0.8, 0.05 + 0.35 * smoothstep(0.6, 0.0, sqrt(jtrap))) * (1.0 - jesc);
s = jul * 0.8;
""")

# ================================================================= 90 Owl Cam
# The barn owls as dark shapes with glinting eyes: the face close up, the head snapping to a new tilt on every kick and
# coming right up to the lens on a drop; every eighth snare, the perched owl instead, bobbing. The photograph's tones
# are printed dim and cold, a rim of light catches one edge, and the darkest parts (the eyes) glint amber, brighter
# on the hats.
src("owls", "Owl eyes", "a barn owl close up in the dark, a rim of light, its eyes glinting; the head snaps round on the kick",
    "90 Owl Cam", ["trace2", "rot", "mx_kicks"], """float omd = floor(q20 / 8.0) + floor(q12 * 2.0);
omd = omd - 2.0 * floor(omd / 2.0);
float2 opf = bc_rot(c - float2(0.0, 0.02), 0.30 * sin(mx_kicks() * 1.5708)) / (0.62 * (1.0 + 0.35 * q23));
float2 opp = (c - float2(0.03 * sin(q11 * 1.1), -0.02 + 0.012 * q1)) / 0.52;
float2 op = lerp(opf, opp, omd);
float oid = 9.0 + omd;
float ov = bc_trace2(op, oid);
float oin = step(0.12, ov);
float ot = saturate((ov - 0.25) / 0.75);
float orim = oin * (1.0 - step(0.12, bc_trace2(op + float2(0.016, 0.012), oid)));
float oeye = oin * smoothstep(0.10, 0.0, ot) * step(0.2, ov) * smoothstep(0.17, 0.09, length(op - lerp(float2(0.235, -0.18), float2(0.04, -0.28), omd)));
float ofd = lerp(smoothstep(0.32, 0.10, op.y), 1.0, omd);
s = float3(0.30, 0.40, 0.55) * ot * ot * 0.55 * oin * ofd;
s += float3(0.55, 0.70, 1.0) * orim * 0.7 * ofd;
s += float3(1.0, 0.70, 0.22) * oeye * (0.75 + 0.45 * q21);
""")

# Three barn owls crossing in flight on the thermal camera, near and far, wings beating; they speed up with the bass.
src("owlflight", "Owls in thermal", "three barn owls flying across on the thermal camera, near and far",
    "90 Owl Cam", ["trace2", "pic_therm"], """float fb = 0.005 + 0.025 * saturate(0.5 - c.y * 2.0);
float ffi = 0.0;
for (int j = 0; j < 3; j++)
{
    float fpr = q11 * (0.09 + 0.04 * ffi) + q4 * 0.04 + ffi * 0.37;
    float2 fq = (c - float2(frac(fpr) * 1.7 - 0.85, -0.13 + 0.10 * ffi + 0.03 * sin(q11 * 1.3 + ffi * 2.0))) / (0.20 + 0.13 * ffi);
    fq.y /= 1.0 + 0.22 * sin(q11 * 9.0 + ffi * 1.9);
    float fv = bc_trace2(fq, 8.0);
    float fo = step(0.12, fv) * (0.22 + 0.78 * saturate((fv - 0.25) / 0.75)) * (0.75 + 0.25 * ffi);
    fb = lerp(fb, fo, step(0.01, fo));
    ffi += 1.0;
}
s = pic_therm(fb) * 0.85;
""")

# ================================================================= 20 Gabba Gaeilge and its mutations
# The classic: the giant triskele stomping round a third of a turn on every kick, flaring yellow on the snare, on dark
# red rings, between bands of hazard tape. Red and yellow swap for four flashes after a drop.
src("gabba", "Gabba triskele", "the giant triskele stomping a third of a turn on every kick, between bands of hazard tape",
    "20 Gabba Gaeilge", ["celtic", "rot", "hash", "mx_kicks", "mx_dropwin"], GINK + """float gr = length(c);
float2 gc2 = c + float2(bc_hash(float2(q11, 1.0)) - 0.5, bc_hash(float2(q11, 2.0)) - 0.5) * q1 * 0.010;
float3 gs = lerp(float3(0.05, 0.0, 0.0), gR * 0.26, step(0.5, frac(gr * 9.0 - q11 * 1.5)));
float gtri = smoothstep(0.47, 0.53, bc_celtic(bc_rot(gc2, gtang) / (0.60 + 0.05 * q3), 0.0));
gs = lerp(gs, lerp(gR, gY, 0.15 * q19), gtri);
gs = lerp(gs, lerp(gK, gY * 0.55, step(0.5, frac((gc2.x + gc2.y) * 7.0 + q11 * 1.5 * sign(gc2.y)))), step(0.205, abs(gc2.y)));
s = gs;
""")

# 122 Gabba Engine, the gears: three meshing, hazard-striped, the big one turning a tooth on every kick round a
# triskele hub, the small ones driven backwards; sparks on the snare, the hub flaring on the hats.
src("gears", "Gabba gears", "three hazard-striped gears turning a tooth per kick round a triskele hub, sparks on the snare",
    "122 Gabba Engine", ["pic_gabba", "hash", "mx_kicks", "mx_dropwin"], GINK + """float gang = 0.3926991 * mx_kicks() + 0.15 * q19;
float3 gs = lerp(gK, gR * 0.20, smoothstep(0.45, 0.0, length(c)));
gs += gY * step(0.996, bc_hash(floor(c * 160.0) + float2(q20, 0.0))) * q19;
float gsm = -gang * 1.6 + 0.3141593;
float2 gpl = c - float2(-0.305, 0.06);
float2 gpr = c - float2(0.305, 0.06);
float4 gfL = pic_gearface(gpl, 0.115, gsm, gR * 0.85, gY, gK);
float4 gfR = pic_gearface(gpr, 0.115, gsm, gR * 0.85, gY, gK);
float4 gfC = pic_gearface(c, 0.185, gang, lerp(gY, gW, 0.30) * 0.58, gR, gK);
gs = lerp(gs, gfL.xyz, pic_gear(gpl, 0.115, 10.0, gsm) * gfL.w);
gs = lerp(gs, gfR.xyz, pic_gear(gpr, 0.115, 10.0, gsm) * gfR.w);
gs = lerp(gs, gfC.xyz, pic_gear(c, 0.185, 16.0, gang) * gfC.w);
gs = lerp(gs, lerp(gR, gW, 0.3 * q21), smoothstep(0.47, 0.53, bc_celtic(bc_rot(c, gang) / (0.13 + 0.015 * q1), 0.0)));
gs = lerp(gs, lerp(gK, gY * 0.5, step(0.5, frac((c.x + c.y) * 7.0 + q11))), step(0.235, abs(c.y)));
s = gs;
""")

# 122 Gabba Engine, the pistons: eight in a row, each slamming to its own part of the music (kick, bass, mids, snare,
# highs, hats, tops, the drop), the anvil under each glowing when it is hit.
src("pistons", "Gabba pistons", "eight chrome pistons, each slamming to its own band: kick, bass, mids, snare, highs, hats, tops, drop",
    "122 Gabba Engine", ["mx_kicks", "mx_dropwin"], GINK + """float ppx = (c.x + 0.5) * 8.0;
float ppc = floor(ppx);
float ppf = frac(ppx) - 0.5;
float plv = q1;
plv = lerp(plv, saturate((q3 - 0.7) * 1.5), step(0.5, ppc));
plv = lerp(plv, saturate((q26 - 0.7) * 1.5), step(1.5, ppc));
plv = lerp(plv, q19, step(2.5, ppc));
plv = lerp(plv, saturate((q6 - 0.7) * 1.5), step(3.5, ppc));
plv = lerp(plv, q21, step(4.5, ppc));
plv = lerp(plv, saturate((q29 - 0.7) * 1.5), step(5.5, ppc));
plv = lerp(plv, saturate(q23 + 0.5 * q9), step(6.5, ppc));
plv = saturate(plv);
float phd = -0.06 + 0.22 * plv;
float3 ps = lerp(float3(0.04, 0.04, 0.05), float3(0.08, 0.075, 0.08), step(0.5, frac(c.x * 8.0 + 0.5))) + gR * 0.16 * smoothstep(-0.05, 0.28, c.y);
float3 pch = lerp(float3(0.18, 0.19, 0.22), float3(0.66, 0.66, 0.70), pow(saturate(1.0 - abs(ppf + 0.12) * 2.2), 2.0));
float phs = step(abs(ppf), 0.36) * step(-0.20, c.y) * step(c.y, -0.11);
ps = lerp(ps, lerp(pch * 0.55, lerp(gK, gY * 0.8, step(0.5, frac((c.x + c.y) * 14.0))), step(-0.135, c.y)), phs);
ps = lerp(ps, pch, step(abs(ppf), 0.13) * step(-0.11, c.y) * step(c.y, phd - 0.05));
float phh = step(abs(ppf), 0.42) * step(phd - 0.05, c.y) * step(c.y, phd);
ps = lerp(ps, lerp(pch * (0.85 + 0.3 * plv), lerp(gK, gY * 0.8, step(0.5, frac((c.x + c.y) * 16.0))), step(phd - 0.014, c.y)), phh);
float pan = step(abs(ppf), 0.46) * step(0.17, c.y) * step(c.y, 0.215);
float phit = smoothstep(0.75, 1.0, plv);
ps = lerp(ps, lerp(float3(0.14, 0.14, 0.16), lerp(gR, gW, phit * 0.4) * (0.45 + 0.45 * phit), saturate(phit + 0.1)), pan);
ps += lerp(gY, gW, 0.5) * phit * smoothstep(0.03, 0.0, abs(c.y - 0.17)) * step(abs(ppf), 0.46) * 0.35;
ps = lerp(ps, lerp(gK, gY * 0.5, step(0.5, frac((c.x + c.y) * 7.0 + q11))), step(0.215, c.y));
float pbm = step(c.y, -0.20);
ps = lerp(ps, float3(0.14, 0.14, 0.16) + gW * 0.5 * step(length(frac(float2(c.x * 21.0, (c.y + 0.24) * 21.0)) - float2(0.5, 0.5)), 0.12) * (0.3 + 0.7 * q21), pbm);
s = ps;
""")

# 123 Gabba Cubes: one big cube tumbling over a field of dark red rays, its faces Gabba's panels (the triskele on
# red, hazard tape, a row of Celtic symbols on black); a snare snaps it round an eighth of a turn.
src("gabbacube", "Gabba cube", "a big cube tumbling, faces of triskele, hazard tape and Celtic symbols; the snare snaps it round",
    "123 Gabba Cubes", ["pic_gabba", "hash", "mx_kicks", "mx_dropwin"], GINK + """float gr = length(c);
float3 gLw = normalize(float3(-0.5, -0.7, -0.6));
float gyaw = q11 * 0.35 + 0.7853982 * mx_snares();
float gpit = 0.50 + 0.25 * sin(q11 * 0.4);
float gb = 0.60 * (1.0 + 0.05 * q1);
float3 grd = pic_r3(normalize(float3(c.x * 1.2, c.y * 1.2, 1.0)) + float3(0.00001, 0.00001, 0.00001), gyaw, gpit);
float3 gro = pic_r3(float3(0.0, 0.0, -3.0), gyaw, gpit);
float3 gL = pic_r3(gLw, gyaw, gpit);
float3 gmr = 1.0 / grd;
float3 gnn = gmr * gro;
float3 gkk = abs(gmr) * gb;
float3 gt1 = -gnn - gkk;
float3 gt2 = -gnn + gkk;
float gtn = max(max(gt1.x, gt1.y), gt1.z);
float gtf = min(min(gt2.x, gt2.y), gt2.z);
float ghit = step(gtn, gtf) * step(0.0, gtn);
float3 gnr = -sign(grd) * step(gt1.yzx, gt1.xyz) * step(gt1.zxy, gt1.xyz);
float grv = atan2(c.y, c.x) * 1.9098593 + q11 * 0.3;
float3 gs = lerp(gK, gR * 0.30, step(0.5, frac(grv)) * smoothstep(0.0, 0.3, gr));
gs = lerp(gs, lerp(gK, gY * 0.5, step(0.5, frac((c.x + c.y) * 7.0 + q11))), step(0.235, abs(c.y)));
gs = lerp(gs, pic_cubecol(gro + grd * gtn, gnr, gb, gL, floor(q10 / 4.0) + floor(q12 * 7.0), gR, gY, gW, gK, gtang), ghit);
s = gs;
""")

# ================================================================= 45 Ogham Matrix
# Digital rain in ogham: a stem down every column with one to five strokes to the right, the left, across, or as
# notches; the slogan of the visit, three screens wide, drifts through it in the glyphs that are held lit. The rain
# runs faster with the bass and lurches on the kick; a snare lights a row; hats sparkle the stream heads; a
# drop brings new ink.
src("ogham", "Ogham rain", "digital rain in ogham script, the slogan of the visit drifting through it in held glyphs",
    "45 Ogham Matrix", ["slogans", "hash", "hsv", "mx_kicks", "mx_dropwin"], """float ofl = q11 * 0.5 + q4 * 0.6 + 0.25 * mx_kicks();
float2 og = float2((c.x + 0.5) * 44.0, (c.y + 0.28125) * 25.9);
float2 oid = floor(og);
float2 of = frac(og);
float ohc = bc_hash(float2(oid.x, 7.7));
float otr = frac(ofl * (0.35 + 0.9 * ohc) + ohc * 9.0 - oid.y * 0.045);
float ogh = bc_hash(oid + float2(floor(ofl * 1.5 + bc_hash(oid) * 8.0), 3.0));
float ogr = floor(ogh * 3.99);
float ocn = 1.0 + floor(frac(ogh * 7.13) * 4.99);
float ofx = of.x - 0.5;
float ofy = frac(of.y * 5.0) - 0.5;
float obar = step(0.0, ofx) * step(ofx, 0.38) * step(abs(ofy), 0.22) * step(ogr, 0.5);
obar += step(ofx, 0.0) * step(-0.38, ofx) * step(abs(ofy), 0.22) * step(0.5, ogr) * step(ogr, 1.5);
obar += step(abs(ofx), 0.38) * step(abs(ofy - ofx * 0.7), 0.22) * step(1.5, ogr) * step(ogr, 2.5);
obar += step(abs(ofx), 0.14) * step(abs(ofy), 0.20) * step(2.5, ogr);
float ogl = saturate(obar * step(floor(of.y * 5.0), ocn - 0.5) + step(abs(ofx), 0.08));
float2 occ = (oid + float2(0.5, 0.5)) / float2(44.0, 25.9) - float2(0.5, 0.28125);
float ou = (occ.x + q11 * 0.07) / 3.0;
float oheld = step(0.5, bc_slogans(float2(frac(ou) - 0.5, occ.y / 0.75), 0.0));
float ohb = frac(0.38 + q24 * 0.29);
float3 oink = bc_hsv(ohb, 0.85, 1.0);
float3 os = oink * ogl * (0.08 + 0.85 * otr * otr) * (1.0 + 0.2 * q9) * (1.0 - oheld) + oink * 0.015;
os += float3(1.0, 1.0, 1.0) * ogl * step(0.955, otr) * (0.5 + 0.6 * q21);
os += bc_hsv(ohb + 0.45, 0.7, 1.0) * ogl * oheld * 0.85;
os = lerp(os, lerp(oink, float3(1.0, 1.0, 1.0), 0.35) * ogl * 0.8, mx_dropwin(2.0) * step(0.5, q24));
os = lerp(os, float3(0.9, 0.9, 0.9) * ogl, step(abs(oid.y - floor(q27 * 14.0)), 0.5) * q19 * 0.6);
s = os;
""")

# ================================================================= 12 Causeway Stampede / 14 Causeway Chase
# The herd galloping in three lanes, far ones small and dim, two animals to a lane, bounding, each new animal a new
# photograph, under a band of chevrons racing the way they run. Printed in the Causeway inks (cyan, pink, yellow,
# swapping on every other flash); the "hexled" look puts them back on the LED wall.
src("herd", "Herd gallop", "the photographed animals galloping in three lanes under racing chevrons, in the Causeway inks",
    "12 Causeway Stampede", ["pic_beast", "hash", "mx_kicks"], INKS + """float hcw = q11 * 0.55 + q4 * 0.6 + 0.4 * mx_kicks();
float3 hs = float3(0.0, 0.0, 0.0);
float hu = (c.x - hcw * 0.11) / 0.76;
float hsl = step(0.5, frac((c.x + abs(c.y + 0.21) * 0.8) * 9.0 - hcw * 0.9)) * step(abs(c.y + 0.21), 0.035);
hs = lerp(hs, lerp(nC, float3(1.0, 1.0, 1.0), 0.3) * (0.16 + 0.10 * step(0.5, frac(hu * 2.0 - q11 * 0.5))), hsl);
float hln = 2.0;
for (int j = 0; j < 3; j++)
{
    float hsz = 0.36 - 0.08 * hln;
    float hgy = 0.215 - 0.055 * hln;
    hs = lerp(hs, nB * 0.22, smoothstep(0.003, 0.0, abs(c.y - hgy)) * (1.0 - 0.3 * hln));
    float htt = 0.0;
    for (int k = 0; k < 3; k++)
    {
        float hrun = hcw * (0.075 - 0.012 * hln) + hln * 0.29 + htt * 0.3333;
        float hx = -0.80 + frac(hrun) * 1.60;
        float hak = floor(bc_hash(float2(floor(hrun), hln * 3.0 + htt + floor(q12 * 7.0))) * 15.99);
        float hbd = abs(sin(hcw * (2.4 + hln) + htt * 1.7)) * 0.02 + q1 * 0.012;
        float2 hbp = (c - float2(hx, hgy - hsz * 0.46 - hbd)) / hsz;
        float3 hb = pic_beast(hbp, hak, lerp(nA, nC, step(0.5, hln) * step(hln, 1.5)), nC, nB) * (1.0 - 0.25 * hln);
        float hbl = step(0.02, max(hb.x, max(hb.y, hb.z)));
        hs = lerp(hs * (1.0 - 0.9 * smoothstep(0.24, 0.40, bc_bsdf(hbp, hak))), hb, hbl);
        htt += 1.0;
    }
    hln -= 1.0;
}
s = hs * 0.85;
""")

# The herd pouring out of the dark at you: rings of five animals, each ring growing as it comes, fading in from the
# middle; dim rings rush outward behind them.
src("herdtunnel", "Herd at you", "rings of five photographed animals pouring out of the middle at you",
    "12 Causeway Stampede", ["pic_beast", "hash", "mx_kicks"], INKS + """float tcw = q11 * 0.5 + q4 * 0.5 + 0.2 * mx_kicks();
float tkr = length(c) + 0.0001;
float tka = atan2(c.y, c.x) * 0.1591549 + 0.5;
float3 ts = nA * 0.10 * smoothstep(0.35, 0.0, abs(frac(-log(tkr) * 2.2 + tcw * 0.9) - 0.5) - 0.1) * smoothstep(0.02, 0.2, tkr);
float tfi = 0.0;
for (int i = 0; i < 3; i++)
{
    float tpr = tcw * 0.30 + tfi * 0.3333;
    float tph = frac(tpr);
    float tsc = 0.06 + tph * tph * 0.46;
    float tseg = (frac((tka + tfi * 0.37 + tcw * 0.02 * (tfi - 1.0)) * 5.0) - 0.5) * 1.2566;
    float2 tlp = float2(tkr * sin(tseg), 0.03 + tph * tph * 0.40 - tkr * cos(tseg)) / tsc;
    float tak = floor(bc_hash(float2(floor(tpr), tfi + floor(q12 * 5.0))) * 15.99);
    float tfade = smoothstep(0.0, 0.25, tph) * smoothstep(1.0, 0.55, tph);
    float3 tb = pic_beast(tlp, tak, lerp(nA, nC, step(0.5, tfi) * step(tfi, 1.5)), nC, nB) * tfade;
    float tbl = step(0.02, max(tb.x, max(tb.y, tb.z)));
    ts = lerp(ts * (1.0 - 0.9 * smoothstep(0.24, 0.40, bc_bsdf(tlp, tak)) * tfade), tb, tbl);
    tfi += 1.0;
}
s = ts * 0.68;
""")

# 14 Causeway Chase: the hunter after the hunted across the screen (the wolfhound after the hare, the fox after the
# cockerel, the eagle after the salmon, the cat after the raven; a new pair every fourth snare), the hunted one
# jinking up on each snare.
src("chase", "The chase", "hunters after the hunted across the screen, two pairs near and far, new pairs every fourth snare, the hunted jinking on the snare",
    "14 Causeway Chase", ["pic_beast", "mx_since", "mx_kicks"], INKS + """float cpr = floor(q20 / 4.0) + floor(q12 * 4.0);
cpr = cpr - 4.0 * floor(cpr / 4.0);
float cjk = saturate(1.0 - 2.2 * mx_since_snare());
float cjump = sin(3.14159 * cjk) * 0.07;
float ccw = q11 * 0.55 + q4 * 0.6 + 0.4 * mx_kicks();
float3 cs = float3(0.0, 0.0, 0.0);
float cfi = 1.0;
for (int i = 0; i < 2; i++)
{
    float csc = 1.0 - 0.38 * cfi;
    float cgy = 0.17 - 0.07 * cfi;
    float chx = (-0.95 + frac(ccw * 0.085 * csc + cfi * 0.5) * 2.10) * lerp(1.0, 0.8, cfi);
    float cp = cpr + cfi * 2.0;
    cp = cp - 4.0 * floor(cp / 4.0);
    float chr = lerp(lerp(12.0, 8.0, step(0.5, cp)), lerp(9.0, 10.0, step(2.5, cp)), step(1.5, cp));
    float chd = lerp(lerp(0.0, 15.0, step(0.5, cp)), lerp(11.0, 2.0, step(2.5, cp)), step(1.5, cp));
    float2 cpa = (c - float2(chx, cgy - 0.40 * csc * 0.46 - abs(sin(ccw * 2.3)) * 0.02 * csc)) / (0.40 * csc);
    float2 cpb = (c - float2(chx + 0.50 * csc, cgy - 0.30 * csc * 0.46 - (abs(sin(ccw * 3.1)) * 0.03 + cjump) * csc)) / (0.30 * csc);
    float3 cla = pic_beast(cpa, chr, nA, nC, nB) * (1.0 - 0.35 * cfi);
    float3 clb = pic_beast(cpb, chd, nC, nA, nB) * (1.0 - 0.35 * cfi);
    float clal = step(0.02, max(cla.x, max(cla.y, cla.z)));
    float clbl = step(0.02, max(clb.x, max(clb.y, clb.z)));
    cs = lerp(cs * (1.0 - 0.9 * smoothstep(0.24, 0.40, bc_bsdf(cpa, chr))), cla, clal);
    cs = lerp(cs * (1.0 - 0.9 * smoothstep(0.24, 0.40, bc_bsdf(cpb, chd))), clb, clbl);
    cs = lerp(cs, nB * 0.20 * (1.0 - 0.4 * cfi), smoothstep(0.003, 0.0, abs(c.y - cgy + 0.004)) * step(max(cs.x, max(cs.y, cs.z)), 0.01));
    cfi -= 1.0;
}
s = cs * 0.85;
""")


# ================================================================= 87, 95-99 Errortext, a page per source
# Each fills the screen on the glass, the header's page number and clock live, the subpages turning over on the
# capped flashes and typing in behind a cursor. bc_scr(c, 0.8, ...) keeps the 4:3 page a little stretched, as the
# telly did on a wide set.
def ttx(key, label, about, origin, needs, code):
    src(key, label, about, origin, ["pic_ttx"] + needs, "float2 epx = bc_scr(c, 0.8, 0.04);\nfloat erow = floor(epx.y / 10.0);\n" + code)


# P101 News: the four stories, a subpage every six flashes; a drop boxes NEWSFLASH: SCENES AT THE BROWN MOUNTAIN
# across the page for four flashes.
ttx("ttxnews", "Errortext news", "P101: four stories typing in a subpage at a time; NEWSFLASH on a drop", "87 Errortext P101 News", ["mx_dropwin"],
    """float3 et = pic_ttxpage(epx, 1.0, 4.0, 6.0, 5.0, 21.0, 170.0);
et = lerp(et, bc_tx(22.0, float2(epx.x, epx.y - 90.0)), mx_dropwin(4.0) * step(0.5, q24) * step(8.5, erow) * step(erow, 12.5));
s = pic_crt(bc_hd(et, epx, 101.0, 3.0, 0.0), epx) * 0.9;
""")

# P160 Weather: the map with the weather on it live (rain band, spits, lightning, the sun over Kilkenny), the towns'
# BPM figures changing every third flash; STATUS RED on a drop.
ttx("ttxweather", "Errortext weather", "P160: the map with rain crossing on the bass, lightning on the snare, sun on the kick",
    "95 Errortext P160 Weather", ["pic_weather", "mx_dropwin"], """float edk = mx_dropwin(2.0) * step(0.5, q24);
float2 eb = bc_bk(epx);
float3 et = bc_tx(5.0, epx);
float eon = step(epx.x, 88.0) * step(36.0, epx.y) * step(epx.y, 210.0);
float3 ew = pic_rain(eb, bc_tx(5.0, bc_bkc(eb)), edk);
ew = lerp(ew, float3(1.0, 1.0, 0.0), pic_bolt(eb, 4.0 + floor(q27 * 18.0), 16.0, 44.0) * step(0.5, ew.y));
float3 esn = pic_sun((eb - float2(18.5, 46.5)) * float2(1.3, 1.0), 2.2);
ew = lerp(ew, esn, bc_lit(esn));
ew = lerp(ew, float3(1.0, 0.0, 1.0), step(length(eb - float2(18.5, 46.5)), 0.8) * (0.4 + 0.6 * q9));
et = lerp(et, ew, eon);
float ek = floor(epx.x / 6.0);
float2 ef = float2(frac(epx.x / 6.0), frac(epx.y / 10.0));
float ebpm = 150.0 + floor(bc_hash(float2(erow, floor(q10 / 3.0))) * 55.0) + floor(q22 * 15.0);
et += float3(1.0, 1.0, 0.0) * bc_num(ebpm, ek, 31.0, 33.0, 0.0, ef) * step(8.5, erow) * step(erow, 13.5);
s = pic_crt(bc_hd(et, epx, 160.0, 3.0, 0.0), epx) * 0.9;
""")

# P200 Sport: the latest scores, the league table and the racing, typing in like the vidiprinter.
ttx("ttxsport", "Errortext sport", "P200: scores, the league table and the racing typing in like the vidiprinter",
    "96 Errortext P200 Sport", [], """float3 et = pic_ttxpage(epx, 8.0, 3.0, 6.0, 3.0, 21.0, 200.0);
s = pic_crt(bc_hd(et, epx, 200.0 + pic_sub(0.0, 3.0, 6.0, 0.0), 3.0, 0.0), epx) * 0.9;
""")

# P300 TV: KILKENNY ONE, KILKENNY TWO and TOP OF THE POTS, the NOW bar working down the listings every fourth kick.
ttx("ttxtv", "Errortext TV", "P300: the listings with the NOW bar working down them on the kicks", "97 Errortext P300 TV", [],
    """float3 et = pic_ttxpage(epx, 11.0, 3.0, 8.0, 3.0, 20.0, 220.0);
float enow = 3.0 + floor(q2 / 4.0) - 13.0 * floor(floor(q2 / 4.0) / 13.0);
float ebar = step(abs(erow - enow), 0.5) * step(6.0, epx.x) * step(epx.x, 234.0);
et = lerp(et, lerp(float3(0.0, 0.0, 0.85), float3(1.0, 1.0, 0.0), bc_lit(et)), ebar);
s = pic_crt(bc_hd(et, epx, 300.0 + pic_sub(0.0, 3.0, 8.0, 0.0), 3.0, 0.0), epx) * 0.9;
""")

# P180 Travel: ROADWATCH, DEPARTURES and LOST PROPERTY; on the departures and buses the statuses flick over on the
# snare (a row at a time goes to its negative).
ttx("ttxtravel", "Errortext travel", "P180: Roadwatch, departures, lost property; rows of statuses flick to a new colour on the snare",
    "98 Errortext P180 Travel", [], """float3 et = pic_ttxpage(epx, 14.0, 3.0, 6.0, 3.0, 21.0, 200.0);
float eflk = step(0.72, bc_hash(float2(erow, floor(q20)))) * step(0.3, q19) * step(2.5, erow) * step(erow, 21.5) * step(150.0, epx.x);
et = lerp(et, bc_tc(floor(q20) + erow) * bc_lit(et), eflk);
s = pic_crt(bc_hd(et, epx, 180.0 + pic_sub(0.0, 3.0, 6.0, 0.0), 3.0, 0.0), epx) * 0.9;
""")

# P190 Horoscopes: twelve signs over three pages, the sign in focus lit and the others dimmed, a new one every
# second kick.
ttx("ttxstars", "Errortext horoscopes", "P190: twelve signs over three pages, the sign in focus lit, moving on every second kick",
    "99 Errortext P190 Horoscopes", [], """float3 et = pic_ttxpage(epx, 17.0, 3.0, 8.0, 3.0, 22.0, 240.0);
float efoc = floor(q2 / 2.0) - 4.0 * floor(q2 / 8.0);
float esg = floor((erow - 3.0) / 5.0);
float ein = step(2.5, erow) * step(erow, 22.5);
et *= lerp(1.0, lerp(0.30, 1.0, step(abs(esg - efoc), 0.5)), ein);
et = lerp(et, float3(1.0, 1.0, 1.0), step(abs(esg - efoc), 0.5) * ein * step(abs(erow - 3.0 - 5.0 * efoc), 0.5) * bc_lit(et) * 0.3 * q1);
s = pic_crt(bc_hd(et, epx, 190.0 + pic_sub(0.0, 3.0, 8.0, 0.0), 3.0, 0.0), epx) * 0.9;
""")


# ================================================================= 18 Murmuration Wordmarks
# After dark: the flock in pale specks against a night sky, a low striped red sun on the horizon, the Kilmogue portal
# tomb and Brownshill dolmen (photographs) in silhouette. Every seven seconds the swarm pulls into the slogan of the
# visit and lets it go again; the kick startles it outward.
src("murmur", "Murmuration", "a flock of pale specks swarming into the slogan at night, dolmens on the horizon against a low red sun",
    "18 Murmuration Wordmarks", ["slogans", "hash", "bthing"], """float mhz = 0.17;
float3 ms = lerp(float3(0.11, 0.025, 0.09), float3(0.01, 0.005, 0.03), saturate((mhz - c.y) * 3.0));
float2 msv = c - float2(-0.20, mhz - 0.03);
float msd = length(msv);
float msun = smoothstep(0.125, 0.120, msd) * step(0.35, frac(msv.y * 22.0 - q11 * 0.25) + smoothstep(-0.02, -0.11, msv.y));
ms += float3(0.45, 0.08, 0.06) * smoothstep(0.32, 0.0, msd) * 0.25;
ms = lerp(ms, float3(0.80, 0.20, 0.08), msun * 0.8);
float mph = frac(q11 / 7.0);
float mform = smoothstep(0.12, 0.40, mph) * smoothstep(0.98, 0.74, mph);
float2 mn1 = float2(sin(c.y * 3.1 + q11 * 0.37) + sin(c.x * 2.3 - q11 * 0.29), cos(c.x * 2.7 - q11 * 0.31) + cos(c.y * 4.3 + q11 * 0.23)) * 0.16;
float2 mn2 = float2(sin(c.y * 7.3 - q11 * 0.6 + c.x * 2.0), cos(c.x * 6.1 + q11 * 0.5 - c.y * 3.0)) * 0.05;
float2 msp = c + (mn1 + mn2) * (1.0 - mform) + c * q1 * 0.10 * (1.0 - 0.6 * mform);
float2 mdg = msp / 0.0105;
float2 mdc = floor(mdg);
float2 mdj = frac(mdg) - float2(0.5, 0.5) - (float2(bc_hash(mdc), bc_hash(mdc + float2(7.0, 3.0))) - float2(0.5, 0.5)) * 0.35;
float mdt = smoothstep(0.40, 0.24, length(mdj * float2(0.85, 1.5)));
float mw = bc_slogans((msp - float2(0.0, -0.07)) / float2(0.97, 0.245), 0.0);
float mcl = smoothstep(0.15, 0.55, sin(msp.x * 4.0 + q11 * 0.2) * sin(msp.y * 6.0 - q11 * 0.15) + 0.3 * sin(msp.x * 9.0 - msp.y * 5.0 + q11 * 0.4)) * (1.0 - mform);
float mbird = saturate(mdt * mcl + mw * (0.55 + 0.45 * mdt) * smoothstep(0.0, 0.6, mform)) * step(c.y, mhz);
ms = lerp(ms, float3(0.80, 0.76, 1.0) * (0.55 + 0.35 * mdt), mbird * 0.9);
float2 msb = c - float2(0.0, mhz);
float mst = step(0.15, bc_bthing((msb - float2(-0.11, -0.072)) / 0.17, 1.0));
mst = max(mst, step(0.15, bc_bthing((msb - float2(0.33, -0.058)) / 0.13, 2.0)));
ms = lerp(ms, float3(0.0, 0.0, 0.0), max(mst, step(mhz, c.y)));
ms += float3(0.45, 0.10, 0.08) * smoothstep(0.003, 0.0, abs(c.y - mhz)) * 0.5;
s = ms;
""")

# ================================================================= 19 Salmon of Knowledge
# The striped sun setting into dark water, the slogan of the visit in three moves taking turns every ten seconds:
# two rings turning round the sun (lurching on the kick), raining down onto the water, leaping out of it in arcs.
# The water reflects it all.
src("salmon", "Salmon sunset", "the striped sun setting into dark water, the slogan in rings round it, raining, leaping",
    "19 Salmon of Knowledge", ["pic_salmon"], """float wl = 0.10;
float wph = q11 / 10.0;
float wmk = floor(wph);
float wfr = smoothstep(0.0, 0.10, frac(wph));
float wmn = wmk - 3.0 * floor(wmk / 3.0);
float wmo = wmn - 1.0 + 3.0 * step(wmn, 0.5);
float wA = step(wmn, 0.5) * wfr + step(wmo, 0.5) * (1.0 - wfr);
float wB = step(abs(wmn - 1.0), 0.5) * wfr + step(abs(wmo - 1.0), 0.5) * (1.0 - wfr);
float wC = step(1.5, wmn) * wfr + step(1.5, wmo) * (1.0 - wfr);
float3 ws = lerp(float3(0.28, 0.08, 0.05), float3(0.05, 0.01, 0.09), saturate((wl - c.y) * 3.2));
float3 wink = lerp(float3(1.0, 0.92, 0.75), float3(1.0, 0.78, 0.90), step(0.5, frac(q10 * 0.25))) * 0.8;
ws = lerp(ws, wink, pic_salw(c, wl, wA, wB, wC) * 0.9);
float2 wsv = c - float2(0.0, wl + 0.01);
float wsd = length(wsv);
float wsun = smoothstep(0.165, 0.160, wsd) * step(0.30, frac(wsv.y * 20.0 - q11 * 0.3) + smoothstep(-0.03, -0.14, wsv.y));
ws = lerp(ws, float3(1.0, 0.62, 0.25) * 0.85, wsun * (0.85 + 0.15 * q9));
ws += float3(1.0, 0.45, 0.25) * smoothstep(0.012, 0.0, abs(wsd - 0.18 - 0.30 * (1.0 - q9))) * q9 * 0.5;
float wwv = c.y - wl - 0.012 * sin(c.x * 18.0 + q11 * 3.0);
float wk = 0.5 + 0.5 * sin(c.x * 26.0 - q11 * 1.4 + 2.0 * sin(c.y * 70.0 + q11 * 0.9)) * sin(c.y * 110.0 - q11 * 2.0);
float3 wwat = lerp(float3(0.01, 0.02, 0.07), float3(0.03, 0.26, 0.30), wk * 0.8) * (0.75 + 0.15 * q3);
float2 wrc = float2(c.x + 0.010 * sin(c.y * 70.0 + q11 * 4.0) + 0.006 * (wk - 0.5), 2.0 * wl - c.y);
wwat = lerp(wwat, wink * 0.7, pic_salw(wrc, wl, wA, wB, wC) * smoothstep(0.20, 0.0, c.y - wl) * 0.55);
wwat += float3(1.0, 0.6, 0.3) * smoothstep(0.17, 0.0, abs(c.x)) * step(0.5, frac((c.y - wl) * 40.0 + q11 * 0.8 + 0.3 * sin(c.x * 30.0))) * smoothstep(0.18, 0.0, c.y - wl) * 0.3;
s = lerp(ws, wwat, step(0.0, wwv));
""")

# ================================================================= 07 Heel Storm
# Three layers of falling fashion (the heel, the bag, the car, the lipstick, the perfume, the sunglasses, cut out of
# photographs), small and dim far off, big and shadowed up close, falling faster with the bass; the near ones swell on
# the kick, a scatter of them flips to a hot negative on the snare, glints on the hats; a drop twists the storm into a
# vortex that unwinds over six flashes. On near-black.
src("heels", "Heel storm", "three layers of falling heels, bags, cars, lipsticks, perfume and shades; a vortex on the drop",
    "07 Heel Storm", ["fashion", "rot", "hash", "hsv", "mx_kicks"], """float2 hc = bc_rot(c, 0.22 * sin(q11 * 0.25 + 0.2 * mx_kicks()));
float hvt = saturate(1.0 - q30 / 6.0) * step(0.5, q24);
hc = bc_rot(hc, hvt * 0.55 * sin(q11 * 0.9) / (length(hc) + 0.18));
float hph = floor(q10 / 16.0) - 3.0 * floor(q10 / 48.0);
float3 hs = bc_hsv(0.36 + 0.21 * hph + 0.03 * sin(q11 * 0.2), 0.85, 0.10) * (0.6 + 0.4 * smoothstep(0.6, 0.0, length(c)));
float hfl = 0.0;
for (int L = 0; L < 3; L++)
{
    float hnr = hfl * 0.5;
    float hcs = 0.095 + 0.205 * hnr * hnr;
    float2 hpc = hc + float2(q11 * (0.02 + 0.03 * hnr) + hfl * 0.37, -q4 * lerp(0.08, 0.26, hnr) + hfl * 0.61);
    float2 hid = floor(hpc / hcs);
    float2 hlp = (hpc / hcs) - hid - float2(0.5, 0.5);
    float hh = bc_hash(hid + float2(hfl * 13.0, 0.0));
    float hh2 = bc_hash(hid + float2(19.1, 7.3 + hfl * 5.0));
    float hpk = floor(hh * 6.0);
    float hidx = hpk + step(2.5, hpk) * 2.0;
    float hsz = 0.70 + 0.10 * hh2 + 0.22 * q1 * hnr;
    float hspin = (hh - 0.5) * 6.0 + q11 * (hh2 - 0.5) * (2.0 + 2.0 * hnr);
    float2 hsp = bc_rot(hlp, hspin) / hsz;
    float hkeep = step(lerp(0.55, 0.30, hnr), hh2) * step(abs(hlp.x), 0.48) * step(abs(hlp.y), 0.48);
    float hshd = smoothstep(0.40, 0.56, bc_fashion(bc_rot(hlp - float2(0.05, 0.07), hspin) / hsz, hidx)) * hkeep * hnr;
    hs *= 1.0 - 0.7 * hshd;
    float hm = bc_fashion(hsp, hidx) * hkeep;
    float hcov = smoothstep(0.40, 0.56, hm);
    float hshade = lerp(0.25, 1.15, saturate((hm - 0.55) / 0.45));
    float3 htint = lerp(float3(1.0, 0.25, 0.68), float3(1.0, 0.84, 0.30), step(0.62, hh));
    htint = lerp(htint, float3(0.97, 0.95, 0.90), step(hh, 0.16));
    htint = lerp(htint * float3(0.35, 0.45, 0.65), htint, 0.30 + 0.70 * hnr) * (0.45 + 0.45 * hnr);
    float hneg = step(0.75, bc_hash(hid + float2(q20, 3.0))) * q19 * step(1.5, hfl);
    float3 hink = lerp(htint * hshade, float3(1.0, 0.95, 0.30) - htint * hshade * 0.8, hneg);
    hs = lerp(hs, hink, hcov);
    float2 hgp = hlp - float2(0.12, -0.10) * hsz;
    float hstar = saturate(1.0 - abs(hgp.x) * 60.0) * saturate(1.0 - abs(hgp.y) * 9.0) + saturate(1.0 - abs(hgp.y) * 60.0) * saturate(1.0 - abs(hgp.x) * 9.0);
    hs += float3(1.0, 1.0, 1.0) * hstar * q21 * hcov * step(0.5, bc_hash(hid + float2(q28, 1.0))) * hnr;
    hfl += 1.0;
}
s = hs;
""")

# ================================================================= 79 Book of Kells Rave (the page at night)
# The carpet page turned to night: dark vellum, a knotwork border in glowing red, lapis and verdigris, gold rules,
# a Celtic symbol in the middle built up in rings of colour and slowly becoming the next, spiral roundels in the
# corners. kick: the gold flares a little. hats: the gold leaf glitters. snare: the rings step.
src("kells", "Kells page", "the Book of Kells carpet page at night: glowing knotwork border, a symbol in rings of colour",
    "79 Book of Kells Rave", ["knot", "celtic", "rot", "hash", "mx_kicks"], """float kq = q11 * 0.12 + q4 * 0.10 + 0.05 * mx_kicks();
float3 kvel = float3(0.07, 0.05, 0.10) * (0.85 + 0.25 * bc_hash(floor(c * 180.0)));
float3 kink = float3(0.85, 0.80, 0.65);
float3 kgold = float3(1.0, 0.78, 0.18) * (0.8 + 0.15 * q1 + 0.6 * q21 * step(0.85, bc_hash(floor(c * 70.0) + float2(q28, 0.0))));
float3 kred = float3(0.85, 0.16, 0.08) * 1.5;
float3 klap = float3(0.12, 0.25, 0.70) * 1.5;
float3 kver = float3(0.10, 0.55, 0.38) * 1.5;
float3 ks = kvel;
float2 ke = abs(c) - float2(0.44, 0.235);
float kbd = max(ke.x, ke.y);
float kinb = step(abs(kbd + 0.022), 0.022);
float kal = lerp(c.x, c.y, step(ke.y, ke.x));
float kkn = tex2D(sampler_fw_bc_knot, float2(kal * 5.0 + kq * 0.2, (kbd + 0.044) * 11.0)).x;
float3 kbc = lerp(lerp(kred, klap, step(0.5, frac(kal * 2.5))), kver, step(0.5, frac(kal * 1.25 + 0.3)));
ks = lerp(ks, lerp(kvel, kbc * 0.8, smoothstep(0.35, 0.6, kkn)), kinb);
ks = lerp(ks, kgold, step(abs(kbd + 0.046), 0.0025) + step(abs(kbd), 0.0025));
float ksz = 0.36;
float kpk = floor(kq * 0.25);
float kd0 = bc_celtic(c / ksz, kpk - 7.0 * floor(kpk / 7.0));
float kd1 = bc_celtic(c / ksz, kpk + 1.0 - 7.0 * floor((kpk + 1.0) / 7.0));
float kmd = lerp(kd0, kd1, smoothstep(0.7, 1.0, frac(kq * 0.25)));
float3 kmed = lerp(lerp(klap, kver, step(0.5, frac(kmd * 9.0 - kq * 0.5 - 0.25 * mx_snares()))), kred, step(0.5, frac(kmd * 4.5 + 0.25)));
ks = lerp(ks, kmed * 0.75, smoothstep(0.16, 0.20, kmd) * step(length(c), 0.21));
ks = lerp(ks, kgold, smoothstep(0.47, 0.53, kmd));
ks = lerp(ks, kink * 0.5, smoothstep(0.02, 0.0, abs(kmd - 0.50)) + smoothstep(0.006, 0.002, abs(length(c) - 0.212)));
float2 krc = float2(abs(c.x) - 0.33, abs(c.y) - 0.16);
float krr = length(krc);
float kspi = step(0.5, frac(atan2(krc.y, krc.x) * 0.4775 + log(krr + 0.003) * 1.2 - kq * 0.6 * sign(c.x * c.y)));
ks = lerp(ks, lerp(kgold * 0.8, kred, kspi), step(krr, 0.055));
ks = lerp(ks, kink * 0.5, smoothstep(0.005, 0.002, abs(krr - 0.055)));
s = ks;
""")

# Deep inside the interlace: the knotwork ribbons in the book's inks (red, lapis, gold, verdigris) on dark vellum,
# drifting and swirling.
src("interlace", "Kells interlace", "deep in the knotwork: ribbons in red, lapis, gold and verdigris on dark vellum, swirling",
    "79 Book of Kells Rave", ["knot", "rot", "mx_kicks"], """float kq = q11 * 0.12 + q4 * 0.10 + 0.05 * mx_kicks();
float kr = length(c);
float2 kzp = bc_rot(c, 0.4 + (0.8 + 0.15 * q1) * smoothstep(0.55, 0.0, kr) * sin(q11 * 0.13)) * 2.2 + float2(kq * 0.5, kq * 0.3);
float kzk = tex2D(sampler_fw_bc_knot, kzp).x;
float3 kred = float3(0.85, 0.16, 0.08);
float3 klap = float3(0.12, 0.25, 0.70);
float3 kver = float3(0.10, 0.55, 0.38);
float3 kgold = float3(1.0, 0.78, 0.18) * 0.85;
float3 kc = lerp(lerp(kred, klap, step(0.5, frac(kzp.x * 0.9))), lerp(kgold, kver, step(0.5, frac(kzp.y * 0.9))), step(0.5, frac((kzp.x + kzp.y) * 0.45)));
float3 ks = lerp(float3(0.03, 0.02, 0.045), kc * (0.45 + 0.25 * kzk), smoothstep(0.35, 0.6, kzk));
ks = lerp(ks, float3(0.01, 0.01, 0.02), smoothstep(0.08, 0.0, abs(kzk - 0.35)));
s = ks * (1.0 - 0.5 * smoothstep(0.25, 0.6, kr));
""")

# ================================================================= 16 Puca Morph
# The puca shapeshifting: Puca Morph's eight animals (hare, stag, raven, swan, owl, ram, black horse, wild goat), cut
# out of photographs, melting one into the next every three seconds, each form printed in its own ink by its own
# tones, its outline glowing, two rings of its shape running round it. What the "puca" source lacks: the morph.
src("morph", "Puca morph", "the puca shapeshifting: one photographed animal melting into the next, each in its own ink",
    "16 Puca Morph", ["beast", "hash", "hsv"], """float2 sp = c / (0.52 * (1.0 + 0.04 * q1));
float sz = 0.52;
""" + "\n".join(l[4:] for l in beast_morph("3.0", salt="23.0", pool=8).split("\n")
                if "sampler_noise_lq" not in l) + """
float3 mink = bc_hsv(mn * 0.19 + 0.88 + q24 * 0.21, 0.80, 1.0);
float3 mnx = bc_hsv(mn * 0.19 + 1.07 + q24 * 0.21, 0.80, 1.0);
float3 mi = lerp(mink, mnx, mt);
float3 ms = lerp(mi * 0.22, lerp(mi, float3(1.0, 1.0, 1.0), 0.35), mpr.y) * mfill;
ms = lerp(ms, mi * 0.08, mpr.z);
ms += mi * (mline * 0.9 + (mring2 + mring3 * 0.6) * 0.45) * (1.0 - mfill);
s = ms;
""")


# ================================================================= 61 Knotwork Deck
# The party's deck of cards lining a wormhole: Celtic card backs and faces in a chequer (so the screen keeps the
# same brightness as they turn), racing towards you faster with the bass and lurching on the kick; on every capped
# flash a wave of cards turns over, running away down the tunnel; a sheen across one ring of cards on the snare,
# corner glints on the hats; an Ace spins at the far end. A drop deals a new colour of backs and rainbow pips for
# four flashes.
src("deck", "Card tunnel", "a wormhole lined with Celtic-backed playing cards turning over in a wave on every flash, an Ace at the end",
    "61 Knotwork Deck", ["pic_card", "mx_since", "hash", "hsv", "rot", "mx_kicks", "mx_dropwin"], """float dkq = q11 * 0.4 + q4 * 0.35 + 0.3 * mx_kicks();
float dls = mx_since_flash();
float ddk = floor(q24 + 0.5);
float ddi = ddk - 4.0 * floor(ddk / 4.0);
float3 dbA = lerp(lerp(float3(0.55, 0.03, 0.06), float3(0.05, 0.12, 0.50), step(0.5, ddi)), lerp(float3(0.02, 0.32, 0.14), float3(0.30, 0.04, 0.42), step(2.5, ddi)), step(1.5, ddi));
float ddrop = mx_dropwin(4.0) * step(0.5, q24);
float dr = length(c) + 0.0001;
float da = atan2(c.y, c.x);
float dzz = (0.16 / dr + dkq) * 2.4;
float2 dcell = float2(da * 2.2281692 + q11 * 0.06 + floor(dzz) * 0.5, dzz);
float2 did = floor(dcell);
did.x = did.x - 14.0 * floor(did.x / 14.0);
float2 dfr = frac(dcell) - float2(0.5, 0.5);
float2 dqq = float2(dfr.x / 0.84, dfr.y / 0.90 * 1.4) * (1.0 + 0.035 * q1);
float dnear = (0.32 + dkq) * 2.4;
float dph = saturate((dls * 16.0 - (dzz - dnear)) / 1.4);
float dns = step(0.5, frac((did.x + did.y + q10) * 0.5));
float dface = lerp(1.0 - dns, dns, step(0.5, dph));
float dsq = abs(cos(3.14159 * dph));
dqq.x = dqq.x / max(dsq, 0.02);
float dsu = floor(bc_hash(did + float2(3.0, ddk)) * 3.999);
float drk = floor(bc_hash(did + float2(9.0, ddk)) * 3.999);
float3 drb = bc_hsv(frac(did.x * 0.13 + did.y * 0.07 + q11 * 0.4), 0.9, 0.9);
float4 dcd = pic_card(dqq, dface, dsu, drk, dbA, drb, ddrop);
dcd.w *= step(0.02, dsq);
float dring = floor(dzz) - floor(dnear) - 1.0;
float dshs = floor(bc_hash(float2(q20, 5.0)) * 5.0);
float dshn = smoothstep(0.10, 0.0, abs(dqq.x * 0.8 + dqq.y * 0.5 - (1.6 - 3.2 * q19))) * step(abs(dring - dshs), 0.5) * q19;
float dgl = step(0.92, bc_hash(did + float2(q28, 1.0))) * q21 * smoothstep(0.10, 0.0, length(abs(dqq) - float2(0.42, 0.62)));
float3 ds = lerp(float3(0.02, 0.015, 0.035), dcd.xyz + float3(1.0, 0.97, 0.9) * (dshn * 0.5 + dgl), dcd.w);
ds *= saturate(dr * 3.4) * (0.55 + 0.45 * saturate(dr * 2.2));
float dsa = cos(q11 * 0.9 + 0.4 * mx_kicks());
float2 dap = bc_rot(c, 0.25 * sin(q11 * 0.37)) / (0.10 * (1.0 + 0.20 * q1));
float4 dace = pic_card(float2(dap.x / (0.22 + 0.78 * abs(dsa)), dap.y), step(0.0, dsa), 0.0, 0.0, dbA, drb, 0.0);
s = lerp(ds, dace.xyz, dace.w);
""")
