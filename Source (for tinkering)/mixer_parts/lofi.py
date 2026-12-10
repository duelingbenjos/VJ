"""Mixer LOOK and POSTS: lofi (10 Dec 2026, Benji: "Lofi is nice"). Warm, grainy and chill, for breakdowns and long
runs, but never dark and never still: after the location test "everything feels too dark", so each of these gives light
rather than takes it (measured against the same combination without it: see the 10 Dec notes), and each moves with the
music by smooth light, never by a cut or a tear ("the tearing is getting a bit jarring on the eyes after long periods").

  LOOK
    lofi      "lofi tape": the picture off a warm, worn cassette. A gentle tape wow (the frame swaying a few pixels,
              slowly), soft focus, red and blue bleeding a little apart, a warm halation round everything bright, the
              colours pushed warm, the blacks lifted a touch to a worn brown, a soft shoulder on the whites, grain that lies along
              the tape. The darks stay dark, so a back layer still
              shows through.
              kick: the frame breathes in (1.6%) and the halation swells
              breakdown: the halation falls to about half (so the drop has somewhere to go)
              drop: the halation floods warm and settles over two seconds
  POSTS
    sunfade   "sun-faded": a print left in a sunny window, over the whole finished picture (front, back and palette):
              warm, the blacks lifted to a soft brown, the whites to cream, colour a little faded, two light leaks
              drifting up and down the edges (orange from the left, pink from the right), grain, a soft vignette.
              bar: the leaks flare by turns, one each bar, and fall away over it
              kick: a warm breath over everything (4%)
              drop: the whole picture warms and the leaks open wide, then settle
    riso      "riso print": the picture printed in two fluorescent inks on coloured stock, a halftone screen each at
              its own angle: the first ink where the picture is warm or white-hot, the second where it is cool; where
              both print they mix, as inks do. What is black in the picture is left as paper: a strong colour at
              about 70% (where both inks print, never darker than half the paper: no mud), so the page is bright but the kick and the drop still have somewhere to go.
              beat: the screens turn a notch, the register slips the other way, the paper changes stock (yolk,
              pink, mint, sky) and a soft wash of the first ink marches a quarter of the way across the page
              kick: the dots swell, the register opens (smoothly, a few pixels) and closes, the page lights up
              drop: a new pair of inks (three pairs), the register thrown wide, the page burnt white and back

THE PART CONTRACT (mixer.py): the look reads u and sets col; the posts change col. No sheets, no loops. The look reads
the picture four times and each blur once; the posts read nothing but the pixel they are given.
"""

NEEDS = {
    # lf_swell(): the drop's swell (0 at the drop, 1 about 0.4 s after, gone by about 3 s); lf_bp() beats into the bar
    # and lf_barn() the bar's number (the app's clock; the plain clock at 174 bpm with no tempo yet);
    # lf_grain(uv): film grain, -0.5..0.5, a new field 24 times a second, two pixels to a grain
    "lf_light": """float lf_swell()
{
    return saturate((1.0 - q23) * 2.2) * saturate(q23 * 2.5);
}
float lf_bp()
{
    return bt_lock > 0.0 ? bt_barpos : frac(q11 * 0.725) * 4.0;
}
float lf_barn()
{
    return floor(((bt_lock > 0.0 ? bt_beats : q11 * 2.9) - lf_bp()) * 0.25 + 0.5);
}
float lf_grain(float2 p)
{
    return bc_hash(floor(p * texsize.xy * 0.5) + float2(floor(q11 * 24.0), 3.0)) - 0.5;
}
""",
}
NEED_DEPS = {"lf_light": ["hash"]}

LOOKS = {
    "lofi": dict(label="lofi tape", about="a warm, worn cassette: gentle tape wow, soft focus, colours bleeding apart, warm halation round the brights that breathes on the kick and floods on the drop, a warm grade, grain; the darks stay dark",
                 origin="new (lofi)", needs=["lf_light"], code="""    float2 lf_u = u + float2(0.0030 * sin(uv.y * 2.6 + q11 * 0.9) + 0.0016 * sin(q11 * 2.1 + 1.0), 0.0016 * sin(q11 * 0.63));
    lf_u = (lf_u - float2(0.5, 0.5)) * (1.0 - 0.016 * q1 * q22 - 0.006 * sin(q11 * 0.41)) + float2(0.5, 0.5);
    float lf_sw = lf_swell();
    float3 lf_b1 = GetBlur1(lf_u);
    float3 lf_b2 = GetBlur2(lf_u);
    float3 lf_v = lerp(tex2D(sampler_main, lf_u).xyz, lf_b1, 0.14);
    lf_v.x = lerp(lf_v.x, tex2D(sampler_main, lf_u - float2(0.0030, 0.0)).x, 0.5);
    lf_v.z = lerp(lf_v.z, tex2D(sampler_main, lf_u + float2(0.0025, 0.0008)).z, 0.4);
    lf_v += max(lf_b2 - float3(0.25, 0.25, 0.25), float3(0.0, 0.0, 0.0)) * float3(1.0, 0.70, 0.45) * (0.30 + 0.30 * q22 + 0.55 * q1 + 1.2 * lf_sw);
    lf_v += max(lf_b1 - float3(0.50, 0.50, 0.50), float3(0.0, 0.0, 0.0)) * float3(1.0, 0.85, 0.65) * 0.35;
    lf_v = max(lf_v, float3(0.0, 0.0, 0.0));
    lf_v = lf_v * 1.2 / (float3(1.0, 1.0, 1.0) + 0.2 * lf_v) * float3(1.08, 1.0, 0.84) + float3(0.030, 0.018, 0.008);
    float lf_l = dot(lf_v, float3(0.30, 0.59, 0.11));
    lf_v = lerp(float3(lf_l, lf_l, lf_l), lf_v, 1.12);
    lf_v += (lf_grain(uv) * 0.035 + lf_grain(float2(uv.x * 0.16, uv.y) + float2(0.31, 0.57)) * 0.050) * smoothstep(0.0, 0.12, lf_l);
    col = max(lf_v, float3(0.0, 0.0, 0.0));
"""),
}

POSTS = {
    "sunfade": dict(label="sun-faded", about="a print left in a sunny window: warm, lifted blacks, cream whites, grain, a soft vignette, and two light leaks that flare by turns on the bar and open wide on the drop",
                    origin="new (lofi)", needs=["lf_light"], code="""    float sf_bp = lf_bp();
    float sf_odd = step(0.5, frac(lf_barn() * 0.5));
    float sf_fl = smoothstep(0.0, 0.18, sf_bp) * exp(-sf_bp * 0.85) * (0.45 + 0.55 * q22);
    float sf_sw = lf_swell();
    float sf_l = dot(col, float3(0.30, 0.59, 0.11));
    float3 sf_v = lerp(float3(sf_l, sf_l, sf_l), col, 0.90 + 0.25 * q23) * float3(1.07, 1.0, 0.88);
    sf_v = sf_v * 1.25 / (float3(1.0, 1.0, 1.0) + 0.25 * sf_v);
    sf_v = lerp(float3(0.084, 0.060, 0.064), float3(1.0, 0.965, 0.87), saturate(sf_v));
    float2 sf_d1 = (uv - float2(-0.04 + 0.10 * sin(q11 * 0.071 + q12 * 6.0), 0.5 + 0.36 * sin(q11 * 0.113 + 1.0))) * float2(1.5, 1.0);
    float2 sf_d2 = (uv - float2(1.04 - 0.10 * sin(q11 * 0.059 + 2.0), 0.5 + 0.36 * sin(q11 * 0.087 + 3.0))) * float2(1.6, 1.0);
    float3 sf_lk = float3(1.0, 0.46, 0.14) * exp(-dot(sf_d1, sf_d1) * 6.5) * (0.20 + 0.42 * sf_fl * (1.0 - sf_odd) + 0.35 * sf_sw);
    sf_lk += float3(1.0, 0.24, 0.46) * exp(-dot(sf_d2, sf_d2) * 7.5) * (0.16 + 0.42 * sf_fl * sf_odd + 0.30 * sf_sw);
    sf_lk += float3(1.0, 0.80, 0.50) * (0.10 * sf_sw + 0.04 * q1 * q22);
    sf_v = float3(1.0, 1.0, 1.0) - (float3(1.0, 1.0, 1.0) - sf_v) * (float3(1.0, 1.0, 1.0) - saturate(sf_lk));
    sf_v += lf_grain(uv) * 0.06 * (1.0 - 0.5 * sf_l);
    float2 sf_vg = (uv - float2(0.5, 0.5)) * float2(1.0, 1.15);
    col = sf_v * (1.0 - 0.18 * dot(sf_vg, sf_vg));
"""),
    # rs_a, rs_b: how much of each ink the pixel asks for: the first ink follows the reds and takes everything bright
    # (rs_hi), the second the blues and greens and is knocked out of the highlights, so white prints in the first ink
    # alone, pure colours mostly in one, and only the in-betweens in both; each is printed through its own dot screen
    # (rs_n dots across the width, the cool one turned 60 degrees from the warm one and slipped by rs_m), a dot's
    # radius as the square root of the ink, so the cover is the ink.
    # Inks multiply the paper, as ink does. pk: the pair of inks (a new pair each drop).
    # What moves, all of it on rs_bt, the beat in the bar eased so it lurches on each beat (riso alone measured 15.8
    # for movement a beat on the rig, half of what the sources give, because a print stands still): the screens turn
    # a notch (rs_an), the register slips the other way (rs_dir), the paper is a new stock (yolk, pink, mint, sky:
    # rs_pa), and a soft diagonal wash of the first ink marches a quarter of the way across the page (rs_w). The inks
    # also take more of the picture's glows (half way to the square root), so more of its own movement prints.
    # The stock is a strong colour at about 0.72, not near-white cream: the finish after this (the lab's reaction
    # layer, mixer.py LAB_REACT) lifts everything by up to 1.35 at full energy, pops on every hit and burns white on
    # the drop, and a page that starts at white has nowhere to go (as cream it gave no lift on the drop at all and
    # had its own copy of that layer's sums divided out here, which went stale when the layer changed).
    "riso": dict(label="riso print", about="printed in two fluorescent inks on coloured stock, a halftone screen each; black is left as paper, so it is bright; each beat the screens turn, the register slips the other way, the paper changes stock and a wash of ink marches a quarter of the way across; a new pair of inks on the drop",
                 origin="new (lofi)", needs=["lf_light", "rot"], code="""    float2 rs_p = (uv - float2(0.5, 0.5)) * aspect.xy;
    float rs_bp = lf_bp();
    float rs_bt = floor(rs_bp) + smoothstep(0.0, 0.45, frac(rs_bp));
    float rs_sw = lf_swell();
    float rs_pk = floor(q24 + q12 * 3.0);
    rs_pk = rs_pk - 3.0 * floor(rs_pk / 3.0);
    float3 rs_ia = rs_pk < 0.5 ? float3(1.0, 0.20, 0.50) : (rs_pk < 1.5 ? float3(1.0, 0.82, 0.05) : float3(1.0, 0.35, 0.10));
    float3 rs_ib = rs_pk < 0.5 ? float3(0.05, 0.42, 0.90) : (rs_pk < 1.5 ? float3(1.0, 0.15, 0.55) : float3(0.0, 0.70, 0.65));
    float rs_l = dot(col, float3(0.30, 0.59, 0.11));
    float rs_hi = smoothstep(0.45, 0.90, rs_l);
    float rs_a = saturate((saturate(1.25 * (col.x - 0.5 * col.z) + rs_hi) - 0.05) * 1.06);
    float rs_b = saturate((saturate(1.25 * (max(col.z, 0.8 * col.y) - 0.6 * col.x)) * (1.0 - 0.85 * rs_hi) - 0.06) * 1.07);
    rs_a = lerp(rs_a, sqrt(rs_a), 0.5);
    rs_b = lerp(rs_b, sqrt(rs_b), 0.5);
    float rs_wt = rs_p.x * 0.94 + rs_p.y * 0.34 + 0.85 - 0.425 * rs_bt;
    float rs_w = 1.0 - smoothstep(0.0, 0.30, abs(rs_wt));
    rs_a = saturate(rs_a + rs_w * rs_w * (0.34 + 0.22 * q22 + 0.15 * q1));
    float rs_n = 64.0;
    float rs_an = 0.26 + 0.05 * (lf_barn() * 4.0 + rs_bt);
    float rs_dir = cos(3.1415927 * rs_bt);
    float2 rs_m = float2(0.0036, 0.0022) * rs_dir * (1.0 + 1.3 * q1) + float2(0.012, -0.008) * rs_sw;
    float2 rs_ga = frac(bc_rot(rs_p, rs_an) * rs_n) - float2(0.5, 0.5);
    float2 rs_gb = frac(bc_rot(rs_p + rs_m, rs_an + 1.0472) * rs_n) - float2(0.5, 0.5);
    float rs_k = 0.76 * (1.0 + 0.18 * q1);
    float rs_da = smoothstep(0.06, -0.06, length(rs_ga) - rs_k * sqrt(rs_a)) * step(0.02, rs_a);
    float rs_db = smoothstep(0.06, -0.06, length(rs_gb) - rs_k * sqrt(rs_b)) * step(0.02, rs_b);
    float3 rs_pa = float3(1.0, 0.90, 0.42) * (saturate(1.0 - abs(rs_bt)) + saturate(1.0 - abs(rs_bt - 4.0)));
    rs_pa += float3(1.0, 0.60, 0.74) * saturate(1.0 - abs(rs_bt - 1.0)) + float3(0.50, 0.96, 0.74) * saturate(1.0 - abs(rs_bt - 2.0)) + float3(0.52, 0.80, 1.0) * saturate(1.0 - abs(rs_bt - 3.0));
    rs_pa *= (0.72 + 0.05 * q1) * (0.975 + 0.05 * lf_grain(uv));
    float3 rs_o = rs_pa * lerp(float3(1.0, 1.0, 1.0), rs_ia, rs_da * (0.90 + 0.10 * lf_grain(uv + float2(0.37, 0.11)))) * lerp(float3(1.0, 1.0, 1.0), rs_ib, rs_db * 0.92);
    rs_o = max(rs_o, rs_pa * lerp(rs_ia, rs_ib, 0.5) * 0.55);
    float2 rs_vg = (uv - float2(0.5, 0.5)) * float2(1.0, 1.15);
    col = rs_o * (1.0 - 0.14 * dot(rs_vg, rs_vg));
"""),
}

# ---- what they cost (mixer_costs.py's scale; estimates held to the code until the Mac measures them: the look reads
# the picture four times and each blur once, about bloom and haze; the posts are a few lines of maths on one pixel,
# sunfade two exps and a hash, riso two dot screens). Set here so mixer_costs.py, which others are editing, is not
# touched; move them there when they are measured.
try:
    import mixer_costs as _mc
    _mc.COSTS["looks"].setdefault("lofi", 0.6)
    _mc.COSTS["posts"].setdefault("sunfade", 0.3)
    _mc.COSTS["posts"].setdefault("riso", 0.4)
except ImportError:
    pass
