"""Mixer parts from space (3 Dec 2026, Benji: "I want another kind of space / star field, flying through space ... we
don't have cosmos represented"). Flying through real space photographs: no white dots on black anywhere, the frame full
of coloured gas and dust, the deep blue, teal and violet of the photographs where the black would be (the room at the
party is lit, and a black picture shows as nothing there).

  SOURCES
    hyperspace  a dense coloured star field rushing at you through the gas of Carina. The kick thrusts you forward a
                notch, the snare whips the near stars (real Webb and Hubble stars with their diffraction spikes) past
                you, the hats twinkle a scatter of stars, the camera banks with the bar. The drop is the jump to light
                speed: the stars stretch into streaks, the gas dims behind them, and you come out at a new place. A new
                place every phrase: Jupiter's curve, Neptune, Saturn edge-on, the Earth's limb at sunset, NGC 1300, the
                Sombrero galaxy, the Orion and Tarantula nebulae, each growing as you near it and sliding past
    nebula      flying through a nebula photograph cut into depths: the far glow (the photograph blurred), the gas, the
                dust (the pillars, the cliff, the mountain, the near clouds) and the near stars, parting as you fly in
                (parallax), panning up the pillars. The gas glows and the dust's rim lights on the kick, a shock ring
                runs out through the gas on the snare, the near stars twinkle on the hats, the camera banks with the
                bar. A new nebula every two phrases (the Pillars of Creation, the Cosmic Cliffs, Mystic Mountain, the
                Lagoon), and the drop punches you through the dust into the next one
  MOTIONS
    lightspeed  the picture breaks into star streaks rushing out from the middle, as at the jump to light speed: thin
                rays, faster the further out, their tails cooling to blue; the centre stays sharp. Speed follows the
                energy, the kick nudges it, each bar deals new rays, the middle drifts over the phrase, the drop is the
                jump (more rays, longer, capped; never towards white)

THE SHEETS (photographs from NASA, public domain; "ARTWORK SOURCES.txt"; cut by photo_tools/space_cut.swift, see
space_cells/make_sheet.py). One texture unit a source:
  textures/bc_spacehyp.png  2048 x 2048 (hyperspace): Jupiter and Neptune (1024 cells, the disc inscribed, A the disc),
      Saturn and the Earth's limb (1024 x 512, A the planet), the dark clouds of Carina (1024 x 512, the gas; its A holds
      the two star sprites, 512 each), NGC 1300, the Sombrero, Orion, the Tarantula (512 x 256, A their light)
  textures/bc_spaceneb.png  2048 x 2304 (nebula): the four nebulae (1024 cells: RGB the photograph, A the dust), their
      far glows (256 cells under them) and the two star sprites again (256, in R G B)

THE PART CONTRACT (mixer.py) holds, with the lit room's exception the brief asked for: the pictures sit on deep colour
(the photographs' own gas, and deep violet, teal and blue where they are black: saturated, so it reads in a lit room
for little brightness), not on black, and keep their whole-screen brightness steady (about 4-9% of white in linear light
on the rig, under the reaction layer's 12%; the photographs' highlights are eased off by brightness, keeping their
colour). The kick, snare and hats move small things (stars, a rim, a thin ring, a lurch); the bar and the phrase move
slowly; only the drop changes the whole picture, and that over two seconds (the jump's envelope rises from nothing over
the first half second, its streaks never brighter than the stars they come from, the gas dimming as they come). No
loops; at most four texture reads a pixel (five while a nebula hands over), so both run as a BACK too.
"""
from mixer import _indent

NEEDS = {
    # bc_spacehyp: spc_hcell(q, box) a cell (q 0..1 across it, box its corners in fractions of the sheet), 0 outside;
    # spc_gas(q) the Carina gas, mirrored at its edges so it tiles; spc_hstar(q, k) a star sprite (q -1..1 across it,
    # k 0 the Webb star, 1 the Hubble star), 0 outside (read only inside it, to spare the texture cache)
    "spc_hyp": """sampler sampler_fw_bc_spacehyp;
float4 spc_hcell(float2 q, float4 bx)
{
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.002), float2(0.998, 0.998));
    return tex2D(sampler_fw_bc_spacehyp, bx.xy + q * (bx.zw - bx.xy)) * inb;
}
float3 spc_gas(float2 q)
{
    float2 m = abs(frac(q * 0.5) * 2.0 - float2(1.0, 1.0));
    return tex2D(sampler_fw_bc_spacehyp, float2(0.0, 0.75) + clamp(m, float2(0.002, 0.004), float2(0.998, 0.996)) * float2(0.5, 0.25)).xyz;
}
float spc_hstar(float2 q, float k)
{
    float v = 0.0;
    if (max(abs(q.x), abs(q.y)) < 1.0) {
        v = tex2D(sampler_fw_bc_spacehyp, float2(0.25 * k, 0.75) + (q * 0.5 + float2(0.5, 0.5)) * float2(0.25, 0.25)).w;
    }
    return v;
}
""",
    # bc_spaceneb: spc_neb(k, q) nebula k's cell (RGB the photograph, A its dust), q 0..1 across the photograph, clamped
    # at the edge; spc_far(k, q) its far glow; spc_nstar(q, k) a star sprite as above
    "spc_neb": """sampler sampler_fw_bc_spaceneb;
float4 spc_neb(float k, float2 q)
{
    float2 o = float2(0.5 * (k - 2.0 * floor(k * 0.5)), 0.4444444 * floor(k * 0.5));
    return tex2D(sampler_fw_bc_spaceneb, o + clamp(q, float2(0.002, 0.002), float2(0.998, 0.998)) * float2(0.5, 0.4444444));
}
float3 spc_far(float k, float2 q)
{
    return tex2D(sampler_fw_bc_spaceneb, float2(0.125 * k, 0.8888889) + clamp(q, float2(0.01, 0.01), float2(0.99, 0.99)) * float2(0.125, 0.1111111)).xyz;
}
float spc_nstar(float2 q, float k)
{
    float v = 0.0;
    if (max(abs(q.x), abs(q.y)) < 1.0) {
        v = tex2D(sampler_fw_bc_spaceneb, float2(0.5 + 0.125 * k, 0.8888889) + (q * 0.5 + float2(0.5, 0.5)) * float2(0.125, 0.1111111)).x;
    }
    return v;
}
""",
    # the flight. spc_layer(an, lr, na, nl, tr, sd, st, ca, cb): one layer of stars coming at you, in polar cells about
    # the vanishing point (an 0..1 round it, lr the log of the distance from it): na cells round, nl cells an e-fold
    # out, each spoke of cells at its own phase and speed (so no rings), a star in about two cells of three at a random
    # place across its cell; tr how far you have come (in e-folds), st how far the stars stretch along the way they move
    # (streaks, held inside the cell), ca and cb the place's two star colours. The hats twinkle a new scatter each hat.
    "spc_fly": """float3 spc_layer(float an, float lr, float na, float nl, float tr, float sd, float st, float3 ca, float3 cb)
{
    float gx = an * na;
    float ix = floor(gx);
    float h1 = bc_hash(float2(ix, sd));
    float gy = (lr - tr * (0.75 + 0.5 * h1)) * nl + h1 * 19.0;
    float iy = floor(gy);
    float h2 = bc_hash(float2(ix + sd, iy));
    float h3 = frac(h2 * 13.73 + h1 * 7.31);
    float2 d = float2(frac(gx) - 0.5 - (h2 - 0.5) * 0.55, frac(gy) - 0.5);
    float sz = 0.055 + 0.075 * h3 * h3;
    float sy = min(sz * (1.0 + st), 0.21);
    float g = exp(-d.x * d.x / (sz * sz) - d.y * d.y / (sy * sy)) * sqrt(sz / sy);
    float3 tint = lerp(lerp(float3(1.0, 0.96, 0.90), ca, step(0.42, h3)), cb, step(0.78, h2));
    float tw = 1.0 + 0.9 * q21 * step(0.72, frac(h2 * 91.7 + q28 * 0.618));
    return tint * g * step(0.3, h2) * (0.40 + 0.60 * h3) * tw;
}
""",
    # the jump to light speed: 0 at the drop, rising over half a second to 1 (0.8 s after it), gone by about 4 s
    # (q23 halves every 0.8 s); spc_jumped() how far the jump has carried you, 0 at the drop to 1 when it is over
    "spc_jump": """float spc_jump()
{
    return 4.0 * q23 * (1.0 - q23);
}
float spc_jumped()
{
    return 1.0 - q23 * (2.0 - q23);
}
""",
}
NEED_DEPS = {"spc_fly": ["hash"]}

SOURCES = {}
MOTIONS = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= hyperspace
# The places (pk, a new one on bar 1 of every phrase, as the app's phrase counter puts it, and one more each drop,
# carried there by the jump): 0 Jupiter (Cassini) sliding past at the lower left, 1 NGC 1300, 2 the Orion Nebula,
# 3 Neptune (Voyager 2) at the upper right, 4 the Sombrero, 5 the Tarantula, 6 Saturn at equinox, edge-on below you,
# 7 the Earth's limb at sunset from the ISS. A place starts small by the vanishing point, grows as you near it (a
# planet slides out past a corner, a galaxy or nebula opens round you) and fades out into the next; the jump hides the
# change. (When the app moves bar 1 onto a drop the phrase counter jumps, and the place with it, on the drop itself.)
# The night side of a planet is deep blue, never black.
# The gas behind everything is the dark clouds of Carina, in two copies a zoom apart crossfading (an endless zoom),
# tinted towards the place's colours. Stars in four layers (dust, middle, near, and the snare's near stars, real
# sprites) at their own speeds, plus the light-speed streaks of the jump.
src("hyperspace", "Hyperspace", "a dense coloured star field rushing at you through gas; snare whips near stars past, the drop is the jump to light speed, a new planet or galaxy each phrase",
    "new (space): NASA photographs - the dark clouds of Carina, Jupiter, Neptune, Saturn, the Earth from the ISS, NGC 1300, the Sombrero, Orion, the Tarantula, Webb and Hubble stars",
    ["spc_hyp", "spc_fly", "spc_jump", "rot", "hash", "hsv", "mx_kicks"],
    """float bar = bt_barpos * 0.25;
float pt = floor((bt_beats - bt_phrasepos * 4.0) / 64.0 + 0.5) + bt_phrasepos * 0.0625 + floor(q12 * 8.0) + q24 - 1.0 + spc_jumped();
float pk = floor(pt);
float ph = pt - pk;
pk = pk - 8.0 * floor(pk / 8.0);
float jmp = spc_jump();
float trv = q4 * (0.45 + 0.35 * q22) + mx_kicks() * 0.10 + (q24 - 1.0 + spc_jumped()) * 3.0;
float snr = q20 - q19;
float2 vp = float2(0.07 * sin(q11 * 0.093 + q12 * 6.0), 0.04 * sin(q11 * 0.071 + q12 * 3.0));
float2 p = bc_rot(c - vp, 0.035 * sin(6.2832 * bar));
float r = length(p) + 0.0001;
float an = atan2(p.y, p.x) * 0.1591549 + 0.5;
float lr = log(r);
float3 ca = bc_hsv(frac(pk * 0.137 + 0.58), 0.62, 1.0);
float3 cb = bc_hsv(frac(pk * 0.137 + 0.08), 0.66, 1.0);
float gz = trv * 0.10;
float f1 = frac(gz);
float f2 = frac(gz + 0.5);
float2 gq = bc_rot(p, q11 * 0.008) * 1.5;
float3 g1 = spc_gas(gq * exp2(-f1) + float2(0.31, 0.22) + floor(gz) * float2(0.37, 0.53));
float3 g2 = spc_gas(gq * exp2(-f2) + float2(0.73, 0.41) + floor(gz + 0.5) * float2(0.37, 0.53));
float3 gas = lerp(g1, g2, abs(f1 * 2.0 - 1.0));
float gl = dot(gas, float3(0.30, 0.55, 0.15));
gas = lerp(gas, gl * lerp(ca, cb, smoothstep(0.25, 0.65, gl)) * 1.3, 0.55);
gas = max(float3(gl, gl, gl) + (gas - float3(gl, gl, gl)) * 1.7, float3(0.0, 0.0, 0.0)) * (0.45 + 1.1 * gl);
float3 deep = lerp(float3(0.10, 0.03, 0.22), float3(0.01, 0.11, 0.19), 0.5 + 0.5 * sin(pk * 2.3 + 1.0));
float3 o = deep + gas * (0.42 - 0.16 * jmp) * (0.9 + 0.1 * smoothstep(0.35, 0.0, r));
float vis = smoothstep(0.0, 0.10, ph) * (1.0 - smoothstep(0.86, 1.0, ph)) * (1.0 - jmp);
float cover = 0.0;
float3 plc = float3(0.0, 0.0, 0.0);
if (pk < 0.5 || abs(pk - 3.0) < 0.5) {
    float2 dr = pk < 0.5 ? float2(-0.80, 0.60) : float2(0.78, -0.62);
    float R = 0.03 * exp(ph * 3.3);
    float2 q = (c - vp - dr * R * 1.08) / R;
    float4 t = spc_hcell(q * 0.485 + float2(0.5, 0.5), pk < 0.5 ? float4(0.0, 0.0, 0.5, 0.5) : float4(0.5, 0.0, 1.0, 0.5));
    float tl = dot(t.xyz, float3(0.30, 0.55, 0.15));
    float3 night = lerp(float3(0.07, 0.06, 0.20), cb * 0.18, 0.4);
    plc = lerp(night, t.xyz * 0.78, smoothstep(0.03, 0.30, tl)) + ca * 0.30 * smoothstep(0.80, 1.0, length(q)) * t.w;
    cover = t.w;
}
if (abs(pk - 6.0) < 0.5) {
    float W = 0.12 * exp(ph * 2.4);
    float4 t = spc_hcell((c - vp - float2(0.04, 0.22) * W) / float2(W, W / 2.45) + float2(0.5, 0.5), float4(0.0, 0.5, 0.5, 0.75));
    plc = lerp(float3(0.08, 0.06, 0.16), t.xyz * 0.78, smoothstep(0.02, 0.25, dot(t.xyz, float3(0.30, 0.55, 0.15))));
    cover = t.w;
}
if (abs(pk - 7.0) < 0.5) {
    float W = 0.75 * exp(ph * 1.1);
    float4 t = spc_hcell((c - vp - float2(0.0, 0.10 - 0.06 * ph - 0.06 * W / 1.88)) / float2(W, W / 1.88) + float2(0.5, 0.5), float4(0.5, 0.5, 1.0, 0.75));
    o += t.xyz * (1.0 - t.w) * 0.6 * vis;
    plc = lerp(float3(0.05, 0.07, 0.20), t.xyz * 0.8, smoothstep(0.02, 0.25, dot(t.xyz, float3(0.30, 0.55, 0.15))));
    cover = t.w;
}
if (abs(pk - 1.0) < 0.5 || abs(pk - 2.0) < 0.5 || abs(pk - 4.0) < 0.5 || abs(pk - 5.0) < 0.5) {
    float W = 0.20 * exp(ph * 1.75);
    float4 bx = pk < 1.5 ? float4(0.5, 0.75, 0.75, 0.875) : (pk < 2.5 ? float4(0.5, 0.875, 0.75, 1.0) : (pk < 4.5 ? float4(0.75, 0.75, 1.0, 0.875) : float4(0.75, 0.875, 1.0, 1.0)));
    float ga = pk < 1.5 ? 1.83 : (pk < 2.5 ? 2.0 : (pk < 4.5 ? 2.62 : 1.65));
    float2 q = bc_rot(c - vp, 0.25 * sin(pk * 1.7) + q11 * 0.006) / float2(W, W / ga) + float2(0.5, 0.5);
    float4 t = spc_hcell(q, bx);
    o += t.xyz * t.w * 0.80 * vis;
}
float st = 1.2 * q1 + 14.0 * jmp;
float3 stars = spc_layer(an, lr, 230.0, 36.0, trv * 0.7, 1.0, st, ca, cb) * 0.40 * smoothstep(0.03, 0.10, r);
stars += spc_layer(an, lr, 120.0, 19.0, trv, 2.0, st, ca, cb) * 0.62 * smoothstep(0.02, 0.09, r);
stars += spc_layer(an, lr, 56.0, 9.0, trv * 1.35, 3.0, st, ca, cb) * (0.80 + 0.25 * q1) * smoothstep(0.02, 0.12, r);
float sx = an * 14.0;
float sh = bc_hash(float2(floor(sx), 5.5));
float sgy = (lr - trv * 1.6 - snr * 0.42) * 2.2 + sh * 7.0;
float sh2 = bc_hash(float2(floor(sx) + 3.0, floor(sgy)));
float2 sd = float2((frac(sx) - 0.5 - (sh2 - 0.5) * 0.15) * 0.449, (frac(sgy) - 0.5) * 0.576 / (1.0 + 0.7 * q19 + 0.7 * jmp));
float near = spc_hstar(sd / 0.21, step(0.5, frac(sh2 * 7.0))) * step(0.55, sh2) * smoothstep(0.05, 0.20, r);
stars += lerp(ca, float3(1.0, 1.0, 1.0), 0.35) * near * (0.70 + 0.20 * q19);
if (jmp > 0.004) {
    float sgx = an * 260.0;
    float sk = bc_hash(float2(floor(sgx), 9.0));
    float sgl = (lr - trv * (0.9 + 0.4 * sk)) * 1.3 + sk * 11.0;
    float2 sl = float2(frac(sgx) - 0.5 - (sk - 0.5) * 0.5, frac(sgl) - 0.5);
    float streak = exp(-sl.x * sl.x * 180.0 - sl.y * sl.y * 30.0) * step(0.45, frac(sk * 57.3 + floor(sgl) * 0.618)) * jmp * smoothstep(0.03, 0.15, r);
    stars += lerp(float3(0.75, 0.88, 1.0), ca, 0.3) * streak * 0.75;
}
o = lerp(o, plc, cover * vis);
float hl = dot(o, float3(0.30, 0.55, 0.15));
o *= min(1.0, (0.42 + max(hl - 0.42, 0.0) * 0.40) / max(hl, 0.001));
o += stars * (1.0 - 0.85 * cover * vis);
s = o;
""")

# ================================================================= nebula
# vt: where you are (a nebula every 128 beats, two phrases; one more each drop, the jump carrying you through), k the
# nebula, f how far through it. Each is the 16:9 window panning across the photograph (pan0 to pan1, up the pillars or
# the mountain), the gas zooming in slowly (zg), the dust in front faster (zd, from the photograph's own place at f 0,
# so it starts as the photograph and parts from it; it blows past you in the last seventh, and the next nebula takes
# over through it), the far glow barely moving behind (zf). Where the gas's dust was, the far glow shows. The photograph's
# black is lifted to the nebula's deep colour. Near stars (the sprites) come at you in polar cells.
src("nebula", "Nebula", "flying into a real nebula photograph cut into depths (glow, gas, dust, near stars); the gas glows on the kick, a shock ring on the snare, the drop punches through into the next",
    "new (space): NASA photographs - the Pillars of Creation (Hubble), the Cosmic Cliffs (Webb), Mystic Mountain (Hubble), the Lagoon Nebula (Hubble)",
    ["spc_neb", "spc_jump", "rot", "hash", "mx_kicks", "mx_since"],
    """float bar = bt_barpos * 0.25;
float vt = bt_beats / 128.0 + floor(q12 * 4.0) + q24 - 1.0 + spc_jumped();
float k = floor(vt);
float f = vt - k;
k = k - 4.0 * floor(k / 4.0);
float k2 = k + 1.0 - 4.0 * step(2.5, k);
float2 p = bc_rot(c, 0.022 * sin(6.2832 * bar));
float sr = length(p);
float sring = mx_since_snare() * 0.55;
p *= 1.0 - 0.035 * q19 * exp(-(sr - sring) * (sr - sring) * 900.0);
float A = k < 0.5 ? 1.042 : (k < 1.5 ? 1.727 : (k < 2.5 ? 1.0425 : 1.0));
float4 pp = k < 0.5 ? float4(0.50, 0.68, 0.48, 0.36) : (k < 1.5 ? float4(0.45, 0.50, 0.55, 0.50) : (k < 2.5 ? float4(0.44, 0.66, 0.58, 0.36) : float4(0.40, 0.56, 0.56, 0.40)));
float2 pan = lerp(pp.xy, pp.zw, smoothstep(0.0, 1.0, f));
float zg = 1.10 + 0.30 * f;
float zd = zg * (1.0 + 0.50 * f + 6.0 * pow(f, 10.0));
float zf = 1.0 + 0.12 * f;
float2 pa = p * float2(1.0, A);
float4 g = spc_neb(k, pan + pa / zg);
float3 fr = spc_far(k, pan + pa / zf);
float3 o = lerp(g.xyz, fr * 0.85, g.w);
float4 d = spc_neb(k, pan + pa / zd);
float dv = d.w * (1.0 - smoothstep(0.88, 0.995, f));
float3 rimc = k < 0.5 ? float3(1.0, 0.75, 0.45) : (k < 1.5 ? float3(1.0, 0.70, 0.40) : (k < 2.5 ? float3(0.95, 0.80, 0.50) : float3(1.0, 0.55, 0.40)));
o = lerp(o, d.xyz * 1.05 + rimc * (0.10 + 0.30 * q1) * smoothstep(0.15, 0.5, d.w) * smoothstep(0.95, 0.6, d.w), dv);
if (f > 0.86) {
    float A2 = k2 < 0.5 ? 1.042 : (k2 < 1.5 ? 1.727 : (k2 < 2.5 ? 1.0425 : 1.0));
    float2 pn = k2 < 0.5 ? float2(0.50, 0.68) : (k2 < 1.5 ? float2(0.45, 0.50) : (k2 < 2.5 ? float2(0.44, 0.66) : float2(0.40, 0.56)));
    float3 nx = spc_neb(k2, pn + p * float2(1.0, A2) / 1.10).xyz;
    o = lerp(o, nx, smoothstep(0.88, 1.0, f));
}
float ol = dot(o, float3(0.30, 0.55, 0.15));
o += o * (0.10 * q1) * smoothstep(0.30, 0.70, ol);
float3 deep = k < 0.5 ? float3(0.03, 0.09, 0.13) : (k < 1.5 ? float3(0.03, 0.05, 0.16) : (k < 2.5 ? float3(0.07, 0.04, 0.16) : float3(0.10, 0.04, 0.10)));
o *= 0.70 * min(1.0, (0.30 + max(ol * 0.70 - 0.30, 0.0) * 0.40) / max(ol * 0.70, 0.001));
o += deep * (1.0 - smoothstep(0.0, 0.30, ol));
o += float3(0.85, 0.90, 1.0) * q19 * 0.10 * exp(-(sr - sring) * (sr - sring) * 2500.0) * (1.0 - smoothstep(0.30, 0.55, sring));
float trv = q4 * 0.55 + mx_kicks() * 0.08 + (q24 - 1.0 + spc_jumped()) * 2.0;
float r = sr + 0.0001;
float an = atan2(p.y, p.x) * 0.1591549 + 0.5;
float sx = an * 22.0;
float sh = bc_hash(float2(floor(sx), 4.5));
float sgy = (log(r) - trv * (0.8 + 0.4 * sh)) * 3.4 + sh * 9.0;
float sh2 = bc_hash(float2(floor(sx) + 2.0, floor(sgy)));
float2 sd = float2((frac(sx) - 0.5 - (sh2 - 0.5) * 0.15) * 0.2856, (frac(sgy) - 0.5) * 0.342);
float tw = 0.65 + 0.35 * sin(q11 * (2.0 + 3.0 * sh2) + sh2 * 40.0) + 0.8 * q21 * step(0.6, frac(sh2 * 17.3 + q28 * 0.618));
float near = spc_nstar(sd / 0.15, step(0.5, frac(sh2 * 5.0))) * step(0.5, sh2) * smoothstep(0.06, 0.22, r) * tw;
o += lerp(rimc, float3(1.0, 1.0, 1.0), 0.5) * near * 0.65;
s = o;
""")

# ================================================================= lightspeed (motion)
# The last frame read from nearer the middle (so everything on it moves out), faster the further out (perspective),
# along 420 thin rays round the middle: on the rays that are lit the trails hold (0.95 a frame), between them they die
# fast (0.70), so the trail of anything bright is a bundle of thin radial streaks, not a smear: stars stretching at the
# jump. The streaks are no brighter than 0.30 (the tunnel's and trails' caps are 0.5 and 0.55; at the jump more of the
# screen is streaked, so they are held lower as it comes: 0.30 down to 0.24). kells, the brightest source, measured 2
# flashes a second under streaks capped at 0.45 and at 0.38 (its mean went over the reaction layer's threshold), 1 at
# 0.30 (3 Dec) and their tails cool to blue each frame.
# Speed follows the energy (q22), the kick nudges it, the jump (the drop's envelope) lights more rays and speeds them
# up, capped at 0.065 of the distance a frame. Each bar lights a new set of rays (the streaks re-deal on the one), and
# the middle they rush from drifts a little round the screen over the phrase. No rotation, no copies coming back in:
# the middle stays sharp.
MOTIONS["lightspeed"] = dict(
    label="lightspeed", about="the picture breaks into star streaks rushing out from the middle; the drop is the jump to light speed",
    origin="new (space)", needs=["mx_prev", "mx_fade", "spc_jump", "hash"], code="""    float lj = spc_jump();
    float2 lo = float2(0.045 * sin(bt_phrasepos * 0.3927), 0.025 * sin(bt_phrasepos * 0.7854 + 1.0));
    float2 lc = c - lo;
    float lr = length(lc);
    float la = atan2(lc.y, lc.x) * 0.1591549 + 0.5;
    float ray = bc_hash(float2(floor(la * 420.0), 3.7 + floor(bt_beats * 0.25)));
    float lit = step(0.64 - 0.30 * lj, ray);
    float lv = min(0.008 + 0.010 * q22 + 0.012 * q1 + 0.045 * lj, 0.065) * (0.55 + 0.9 * ray);
    float3 prev = mx_prev(lo + lc * (1.0 - lv * (0.20 + 2.4 * lr)));
    prev *= min(1.0, (0.30 - 0.06 * lj) / max(max(prev.x, prev.y), max(prev.z, 0.001)));
    prev *= float3(0.965, 0.985, 1.0);
    col = max(s, mx_fade(prev, lerp(0.70, 0.95, lit)));
""")
