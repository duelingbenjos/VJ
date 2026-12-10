"""Xmas: the chop (5 Dec 2026, for the jungle bootleg of "Last Christmas", about 160-170 BPM, breakbeats). Treatments,
not sources: they work on whatever source is playing.

  FOLD
    amenchop   the screen sliced into strips like a chopped amen break. Every snare and every kick (the break's hits)
               deals the strips out again in a new order, each strip slipped a little along its length; a hat (the
               ghost notes) swaps two neighbouring strips for the length of the hit. When the bass drops (the first
               eight capped flashes after a drop, about four seconds) it goes half-time: four wide strips instead of
               eight, dealt only on every other snare, each one sliding slowly along its length (the smear). In the
               last bar of every phrase (bar 16 on the app's beat clock) it plays the chop backwards: the strips in
               reverse order and mirrored, the arrangement stepping back one strip every eighth note and every
               sixteenth on the last beat (the reverse-chop stutter into bar 1). The strips run down the screen, or
               across it after every other drop. Thin dark seams between them, always there.
  LOOK
    twomoods   Last Christmas against this year. LAST CHRISTMAS: a dubbed VHS of a warm evening, soft, the colour
               bleeding right and the reds pushed, a ghost of the picture a little to the right (the dub), a soft warm
               glow, lifted brown blacks and cream whites, wobbling lines, grain, head-switching. THIS YEAR: cold and
               digital, the picture in hard 3-pixel blocks posterised to four steps of navy to teal, a faint cyan
               pixel grid, and its edges lit in cyan-white (the wireframe). It flips on every drop: the new mood tears
               in block by block and line by line over about 0.6 s, the torn blocks thrown sideways and some with
               their colour channels swapped. In bar 9 (mid-phrase) the other mood flickers back in a few bands, on
               beats 1 and 3 (the flashback). Before the first drop it is Last Christmas.
  PALETTES (rave-flyer neon, bright for a lit room)
    ravexmas   black, Christmas red, hot pink, acid green, gold, pale gold
    chromeice  blue-black, ice blue, cyan, pale ice, chrome white
    candycane  hard steps: red and white with mint
    These are the fork's first palettes allowed to lift brightness (lift=, mixer.py's 5 Dec xmas block in
    check_palette): each may make a brightness up to 0.25 of white brighter than it was, so dark parts of a picture
    come up as colour in a lit room. The darkest stop is still near black.

FLASH RULE. amenchop only moves whole strips round the screen: every column of the picture is on screen exactly once at
every moment (a strip's slip and slide wrap round inside it, a ghost swap is a swap, the reverse is a mirror), so the
whole screen's mean brightness never changes, however fast the strips are dealt. Only the half-time smear's narrower
picture (none: it keeps every column too) and the seams (constant) touch it. twomoods: both moods are matched to a
similar mean (lifted VHS blacks against a navy fill), the drop's tear-in is one way (each block switches once), the
flashback covers about a quarter of the screen for half a beat, and the look takes drm_calm() (dreamy.py) so the
reaction layer's capped pop lands at 8%.

No textures, no words.

THE TEAR WINDOW (10 Dec 2026, mixer.py SMOOTH ACTION): amenchop only chops inside the tear window (the drop's first
beat or so and the phrase's last bar, where it plays the chop backwards), and there only the deals mx_tear_cut() lets
through (mixer.TEAR_AMOUNT of them). The rest of the time the picture is whole, seams and all gone.
"""

GEOMS = {
    "amenchop": dict(label="amen chop", about="strips re-dealt on the snares and kicks like a chopped amen, on the drop's first beat (half-time smear) and in the phrase's last bar (reversed stutter); whole between them",
                     origin="new (xmas, jungle)", needs=["hash", "mx_tear"], code="""    float ac_lk = step(0.01, bt_lock);
    float ac_fill = ac_lk * step(15.5, bt_bar);
    float ac_half = step(q30, 7.5) * (1.0 - ac_fill);
    float ac_hz = step(0.5, frac(q24 * 0.5));
    float ac_n = lerp(8.0, 4.0, ac_half);
    float2 ac_s = lerp(uv, uv.yx, ac_hz);
    float ac_x = ac_s.x * ac_n;
    float ac_i = min(floor(ac_x), ac_n - 1.0);
    float ac_f = ac_x - ac_i;
    float ac_gp = floor(bc_hash(float2(q28, 4.1 + q12)) * (ac_n - 1.0) * 0.999);
    float ac_gh = step(0.35, q21) * (1.0 - ac_fill);
    float ac_si = ac_i + ac_gh * (step(abs(ac_i - ac_gp), 0.5) - step(abs(ac_i - ac_gp - 1.0), 0.5));
    float ac_d = lerp(q20 + q2, floor(q20 * 0.5) + 500.0, ac_half);
    float ac_a = 1.0 + 2.0 * floor(bc_hash(float2(ac_d, 1.3 + q12)) * ac_n * 0.5 * 0.999);
    float ac_b = 1.0 + floor(bc_hash(float2(ac_d, 2.7 + q12)) * (ac_n - 1.0) * 0.999);
    float ac_k = lerp(floor(bt_barpos * 2.0), floor(bt_barpos * 4.0) - 6.0, step(3.0, bt_barpos));
    float ac_j = lerp(ac_a * ac_si + ac_b, ac_n - 1.0 - ac_i - ac_k, ac_fill);
    ac_j = ac_j - ac_n * floor(ac_j / ac_n);
    float ac_ff = lerp(ac_f, 1.0 - ac_f, ac_fill);
    float ac_h = bc_hash(float2(ac_si + 3.0, ac_d));
    float ac_dy = (ac_h - 0.5) * 0.30 * step(0.45, bc_hash(float2(ac_si, ac_d + 9.0))) * (1.0 - ac_fill);
    ac_dy += ac_half * q11 * 0.06 * lerp(-1.0, 1.0, step(0.5, ac_h));
    float2 ac_du = float2((ac_j + ac_ff) / ac_n - ac_s.x, ac_dy);
    float ac_on = mx_tear_cut(lerp(ac_d, ac_k + 900.0, ac_fill));
    u = frac(u + lerp(ac_du, ac_du.yx, ac_hz) * ac_on);
    bright *= lerp(1.0, lerp(0.70, 1.0, smoothstep(0.0, 0.0025 * ac_n, min(ac_f, 1.0 - ac_f))), ac_on);
"""),
}

LOOKS = {
    "twomoods": dict(label="two Christmases", about="last Christmas as a warm dubbed VHS against this year in cold cyan wireframe; flips on every drop with a glitch, flickers back mid-phrase",
                     origin="new (xmas)", needs=["hash", "drm_light"], code="""    float tw_new = step(0.5, frac(q24 * 0.5));
    float tw_p = saturate((1.0 - q23) * 2.5);
    float tw_gw = 4.0 * tw_p * (1.0 - tw_p);
    float2 tw_bk = floor(uv * float2(20.0, 12.0));
    float tw_bh = bc_hash(tw_bk + float2(q24 * 3.1, 0.7));
    float tw_lh = bc_hash(float2(floor(uv.y * 90.0), q24 + 5.0));
    float tw_sw = step(lerp(tw_bh, tw_lh, 0.35) * 0.98 + 0.01, tw_p);
    float tw_fb = step(0.01, bt_lock) * step(abs(bt_bar - 9.0), 0.5) * (step(bt_barpos, 0.5) + step(2.0, bt_barpos) * step(bt_barpos, 2.5));
    float tw_fbb = tw_fb * step(0.74, bc_hash(float2(floor(uv.y * 18.0), floor(bt_barpos) + q24 * 7.0)));
    float tw_m = abs(lerp(1.0 - tw_new, tw_new, tw_sw) - tw_fbb);
    float tw_fr = floor(q11 * 25.0);
    float tw_gx = (bc_hash(tw_bk + float2(floor(q11 * 30.0), 2.0)) - 0.5) * 0.06 * tw_gw * step(0.55, tw_bh);
    float2 tw_u = u + float2(tw_gx + 0.012 * tw_fbb, 0.0);
    float3 tw_w = float3(0.30, 0.59, 0.11);
    float tw_ln = floor(uv.y * 240.0);
    float2 la_u = tw_u + float2(0.0018 * sin(uv.y * 9.0 + q11 * 2.1) + (bc_hash(float2(tw_ln, tw_fr)) - 0.5) * 0.0016, 0.0);
    float3 la_a = lerp(tex2D(sampler_main, la_u).xyz, GetBlur1(la_u), 0.5);
    float3 la_c = (tex2D(sampler_main, la_u - float2(0.006, 0.0)).xyz + tex2D(sampler_main, la_u - float2(0.013, 0.0)).xyz + GetBlur1(la_u - float2(0.010, 0.0)) * 2.0) * 0.25;
    float la_y = dot(la_a, tw_w) + 0.18 * dot(tex2D(sampler_main, la_u - float2(0.022, 0.0)).xyz, tw_w);
    float la_cy = dot(la_c, tw_w);
    float3 la = float3(la_y, la_y, la_y) + (la_c - float3(la_cy, la_cy, la_cy)) * 1.2;
    la.x += max(la_c.x - la_cy, 0.0) * 0.3;
    la += max(GetBlur2(la_u) - float3(0.03, 0.03, 0.03), float3(0.0, 0.0, 0.0)) * float3(1.0, 0.62, 0.35) * 0.9;
    la = float3(1.0, 1.0, 1.0) - exp(-max(la, float3(0.0, 0.0, 0.0)) * 2.6);
    la *= float3(1.12, 0.94, 0.74);
    la = lerp(float3(0.13, 0.06, 0.05), float3(1.0, 0.90, 0.74), saturate(la));
    float la_gr = bc_hash(floor(uv * texsize.xy * 0.5) + float2(tw_fr, 13.0)) - 0.5;
    la += float3(la_gr, la_gr, la_gr) * 0.05;
    la *= 0.88 + 0.12 * sin(frac(uv.y * 240.0) * 3.1415927);
    la = lerp(la, la * 0.6 + float3(0.12, 0.10, 0.09) * bc_hash(float2(floor(uv.x * 200.0), tw_ln + tw_fr)), smoothstep(0.965, 0.99, uv.y));
    float2 ty_q = (floor(tw_u * texsize.xy / 3.0) + float2(0.5, 0.5)) * 3.0 * texsize.zw;
    float ty_l = dot(tex2D(sampler_main, ty_q).xyz, tw_w);
    float2 ty_d = texsize.zw * 1.5;
    float ty_ex = dot(tex2D(sampler_main, tw_u + float2(ty_d.x, 0.0)).xyz - tex2D(sampler_main, tw_u - float2(ty_d.x, 0.0)).xyz, tw_w);
    float ty_ey = dot(tex2D(sampler_main, tw_u + float2(0.0, ty_d.y)).xyz - tex2D(sampler_main, tw_u - float2(0.0, ty_d.y)).xyz, tw_w);
    float ty_e = saturate(sqrt(ty_ex * ty_ex + ty_ey * ty_ey) * 5.0 - 0.12);
    float ty_l4 = floor(saturate(ty_l * 1.6) * 4.0 + 0.5) / 4.0;
    float3 ty = lerp(float3(0.04, 0.12, 0.24), float3(0.20, 0.62, 0.82), ty_l4);
    float2 ty_g = frac(uv * texsize.xy / 16.0);
    ty += float3(0.0, 0.10, 0.14) * step(min(ty_g.x, ty_g.y), 1.0 / 16.0);
    ty += float3(0.0, 0.12, 0.16) * smoothstep(0.012, 0.0, abs(uv.y - frac(bt_barpos * 0.25 + q12)));
    ty = lerp(ty, float3(0.72, 1.0, 1.0), ty_e * 0.9);
    float3 tw_c = lerp(la, ty, tw_m);
    tw_c = lerp(tw_c, tw_c.zxy, step(0.82, tw_bh) * step(0.15, tw_gw));
    col = tw_c * drm_calm();
"""),
}

# 5 Dec, xmas: lift= lets a palette brighten by up to that much (mixer.py check_palette, the 5 Dec xmas block)
PALETTES = {
    "ravexmas": dict(label="rave xmas", about="rave-flyer neon: Christmas red, hot pink, acid green and gold", origin="new (xmas)",
                     lift=0.25, stops=[(0.02, 0.0, 0.03), (0.90, 0.02, 0.10), (1.0, 0.10, 0.62), (0.35, 0.85, 0.05),
                                       (1.0, 0.80, 0.12), (1.0, 0.96, 0.70)]),
    "chromeice": dict(label="chrome ice", about="ice blue to chrome white with cyan", origin="new (xmas)",
                      lift=0.25, stops=[(0.0, 0.01, 0.04), (0.06, 0.22, 0.62), (0.15, 0.55, 1.0), (0.30, 0.85, 1.0),
                                        (0.92, 0.97, 1.0)]),
    "candycane": dict(label="candy cane", about="hard steps: red and white with mint", origin="new (xmas)", steps=True, keep=0.0,
                      lift=0.25, stops=[(0.05, 0.0, 0.01), (0.55, 0.0, 0.05), (0.92, 0.04, 0.10), (0.20, 0.78, 0.55),
                                        (0.95, 0.10, 0.14), (1.0, 0.80, 0.82), (0.62, 1.0, 0.82), (1.0, 1.0, 1.0)]),
}
