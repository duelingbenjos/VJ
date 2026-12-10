"""The drop kit (10 Dec 2026): parts that make the drop and the big hits land. After the location test Benji asked for
"more bombastic", "a bit more action", brighter, and then "Flash away" (HITS AND LIGHT in mixer.py: no flash limit).
Measured that night, the drop was the weakest moment: the second after it was about 1.1 times as bright as the four
seconds before, and the picture did not change enough. These are treatments, not sources: each works on top of
whatever is playing, and each does nothing (and costs next to nothing) when its moment is not there.

  POSTS (on the finished colour; they run in this order)
    dropbomb    "Drop bomb". The drop whites the screen out, then the white burns off from the middle behind a
                shockwave ring in two colours that races out to the corners in about 0.4 s. Outside the ring the white
                cools to this drop's hot colour; behind it the picture comes back lit up, and a white-hot sunburst of
                twenty thick spokes, long and short, shoots out of the middle, holds for a beat or two (longer on each
                kick) and draws back in by 1.5 s, with soft rays and the picture's own light streaked outwards and
                split into colours (four reads of the picture, for the first 0.9 s only). Two softer rings follow, and
                for the next couple of seconds every kick sends another pressure ring out. A new pair of colours each
                drop (q24). The colours are set against the lab's reaction layer (mixer.LAB_REACT multiplies the
                finished colour by up to 2.5 on the drop and burns what is over white to white), so they are held
                under it (kv) and still show as colours.
    kickstrobe  "Kick strobe". At the peak the kick strobes the whole screen: on one kick the picture flares to
                white-hot (3 times as bright, easing off), on the next it flips to its negative in a pale tint of the
                drop's colours (hard, four frames), so a dark picture becomes a field of colour with dark lines. The
                peak is the two bars after a drop, the last bar of the phrase (the bar before builds up to it), and a
                snare roll or riser (q25), where the snares flare as well. Just after the drop the negative stutters
                in sixteenths for two beats. Away from the peak, with the tune running, only the first kick of each
                bar flares, at half strength. Nothing in a breakdown. The picture is always still there: no blank
                white frames.
    lasers      "Laser fans". Two laser heads, one each side of the screen, each throwing a fan of beams across the
                picture: white-hot cores, glowing in two colours in turn, every other beam a stream of dashes. The fans
                sweep in time with the tune, open on every kick, go from one beam (a breakdown) to nine through the
                phrase, and each bar ease to a new width and from mirrored to crossing. On the drop the heads jump to a new place (the bottom corners, the top corners, the sides, the
                footlights) with new colours, all nine beams on, thick and white-hot.
    suitburst   "Suit burst". On the drop a deck's worth of suits (hearts, diamonds, spades, clubs: the party is a
                deck of cards) bursts out of the middle: 34 of them in three sizes, each flying its own way, growing as
                it comes, tumbling, pulsing on the kick, then hanging like confetti and falling away over about four
                seconds. Red or near-black with a white-hot rim, or white-hot with an ink rim, so they show on anything.
                Only on a real drop (q30, the hits since it, tells one from the phrase accent).
  FOLD
    dropslam    "Drop slam". The drop rams the picture in (up to 2.5 times) and it bounces back out and in again on
                the beat, rocking and swaying, for about a bar; while the drop still rings every kick punches it in 9%.
                All of it eased: no cuts, no slices, no per-frame jitter. Still otherwise.

THE CLOCK. Everything times itself from q23, the drop envelope (1 on the drop, halving every 0.8 s), so "seconds since
the drop" is -1.154 ln q23 (dk_sd). The lab's phrase accent (bar 1 of a phrase lifts q23 to 0.45) reads as 0.92 s
after a drop: no white-out, no first ring and no sunburst, but the kick rings, the strobe's peak and the fat lasers
come back for it; the suits and the slam keep to real drops. With no tempo yet (bt_lock 0) the strobe counts kicks instead
of bars, the lasers sweep at 2.9 beats a second and the slam bounces at 174 BPM.

NO TEARING (Benji, 10 Dec, 01:02: "the tearing is getting a bit jarring on the eyes after long periods. We need other
ways to make the app react to the music"). Nothing here cuts, slices or shifts the picture sideways. The kit reacts
with light (the white-out, the strobe, the beams), scale (the slam, the suits growing), colour and things that travel
smoothly (rings, fans, suits). The one hard-edged thing is the strobe, which is light, not movement, and it keeps to
the peak.

THE SCREEN, NOT THE PICTURE. The bomb, the lasers and the suits are drawn from uv_orig, the screen as it is (in a comp
shader projectM gives it the same value as uv), not from uv: the finish (build_presets.handmade) swaps every uv in a
comp shader for its own wobbled copy, which the lab's reaction layer also cuts into sideways slices on the snare and
lunges on the drop. Drawn from uv, the first take's ring and suits came out sliced (10 Dec). The picture under them is
whatever the scene made of it; the kit's own shapes stay whole.

OUR OWN DRAWING. No textures and no words: the suits are distance fields made here from circles and straight edges
(a heart is two circles and a wedge; a spade is that heart upside down on a flared foot; a club three circles on the
same foot; a diamond a rhombus with its sides drawn in), the beams and rings are maths.

COST. Nothing here adds a texture unit: the bomb reads the picture (sampler_main, which every lab preset already has)
four times for under a second after a drop and not at all otherwise; the suits are drawn six to a pixel (each layer
is cut into sectors, and a pixel only looks at its own sector's suit and the nearest neighbour's) and only for the four
seconds they fly. The weights below are for mixer_costs.py's table, set from here so that the table file is not
edited by two people at once (move them there when convenient): held to the code, not yet timed with perf.sh.
"""

try:
    import mixer_costs
    mixer_costs.COSTS["posts"].update(dropbomb=0.4, kickstrobe=0.1, lasers=0.5, suitburst=0.5)
    mixer_costs.COSTS["geoms"].update(dropslam=0.2)
except ImportError:
    pass

NEEDS = {
    # dk_sd(): seconds since the drop, from its envelope (about 10 with none in a long while)
    # dk_beats(): the beat count (the app's, or 2.9 a second with no tempo yet)
    # dk_rnd(n, k): a draw 0..1 for count n (k: which draw)
    "dk_clock": """float dk_sd()
{
    return -1.1542 * log(max(q23, 0.0001));
}
float dk_beats()
{
    return bt_lock > 0.0 ? bt_beats : q11 * 2.9;
}
float dk_rnd(float n, float k)
{
    return frac(sin((n - 256.0 * floor(n / 256.0)) * 12.9898 + k * 78.233) * 43758.5453);
}
""",
    # dk_fan: a fan of laser beams from a head at the origin, aimed at angle aim, da apart, nb beams either side of
    # the middle one, w wide. x: the white core, y: the glow, z: 0 or 1 for every other beam.
    "dk_fan": """float3 dk_fan(float2 q, float aim, float da, float nb, float w)
{
    float r = length(q);
    float a = atan2(q.y, q.x) - aim;
    a = a - 6.2832 * floor(a / 6.2832 + 0.5);
    float k = clamp(floor(a / da + 0.5), -nb, nb);
    float e = a - k * da;
    float d = lerp(r, abs(sin(e)) * r, step(abs(e), 1.5708));
    float g = saturate(1.0 - d / (w * 9.0));
    return float3(smoothstep(w, w * 0.35, d), g * g * g, frac(abs(k) * 0.5) * 2.0);
}
""",
    # dk_suit(p, id): a card suit about 1.9 high, the middle at 0, y up; under 0 inside, in the suit's own units.
    # 0 heart, 1 diamond, 2 spade, 3 club.
    # dk_card: one flying suit laid over cl. j: its sector of nsec round the middle; lay: its layer (0 the biggest);
    # tt.x: how far the burst has got (seconds since the drop, eased), tt.y: the seconds, tt.z: how much shows.
    "dk_suits": """float dk_suit(float2 p, float id)
{
    float x = abs(p.x);
    float y = p.y;
    float ft = saturate((-0.42 - y) * 2.0);
    float stem = max(x - 0.07 - 0.33 * ft * ft, abs(y + 0.60) - 0.36);
    float d = (x / 0.68 + abs(y) / 0.95 - 1.0 + 0.55 * x * abs(y)) * 0.55;
    if (id < 0.5)
    {
        d = min(length(float2(x - 0.42, y - 0.35)) - 0.5, max(x * 0.7731 - (y + 0.95) * 0.6343, y - 0.08));
    }
    else if (id > 2.5)
    {
        d = min(min(length(float2(x, y - 0.40)) - 0.36, length(float2(x - 0.41, y + 0.13)) - 0.36), min(length(float2(x, y + 0.02)) - 0.26, stem));
    }
    else if (id > 1.5)
    {
        float xx = x / 0.82;
        float yy = (0.20 - y) / 0.82;
        d = min(0.82 * min(length(float2(xx - 0.42, yy - 0.35)) - 0.5, max(xx * 0.7731 - (yy + 0.95) * 0.6343, yy - 0.08)), stem);
    }
    return d;
}
float3 dk_card(float3 cl, float2 p, float j, float nsec, float lay, float3 tt)
{
    float jw = j - nsec * floor(j / nsec);
    float h1 = dk_rnd(jw + lay * 37.0 + q24 * 11.0, 1.0 + lay);
    float h2 = frac(h1 * 7.31);
    float h3 = frac(h1 * 13.77);
    float h4 = frac(h1 * 29.3);
    float h5 = frac(h1 * 57.1);
    float av = (j + 0.5 + (h1 - 0.5) * 0.5) * 6.2832 / nsec;
    float ds = (0.40 + 1.00 * h2) * (0.80 + 0.20 * lay) * tt.x;
    float sz = min((0.027 + 0.027 * h3) * (1.30 - 0.30 * lay) * (1.0 + 1.4 * ds) * (1.0 + 0.22 * q1), ds * 3.8 / nsec);
    float2 q = bc_rot(p - ds * float2(cos(av), sin(av)), (h4 - 0.5) * (0.9 + 2.2 * tt.y)) / max(sz, 0.0001);
    float id = floor(h5 * 3.999);
    float d = dk_suit(float2(q.x, -q.y), id) * sz;
    float aa = 1.5 * texsize.z;
    float kv = 0.66 / (1.0 + 0.30 * q1 * q22 + 0.35 * q9 * q22 + 0.25 * q23);
    float3 ink = lerp(float3(0.02, 0.02, 0.04), float3(1.0, 0.06, 0.20) * kv, step(id, 1.5));
    float wf = step(0.65, h4);
    cl = lerp(cl, lerp(float3(1.0, 1.0, 1.0), ink, wf), smoothstep(aa, -aa, d - 0.12 * sz) * tt.z);
    cl = lerp(cl, lerp(ink, float3(1.0, 1.0, 1.0), wf), smoothstep(aa, -aa, d) * tt.z);
    return cl;
}
""",
}
NEED_DEPS = {"dk_suits": ["dk_clock", "rot"]}

# ---------------------------------------------------------------- the drop bomb
DROPBOMB = """    float sd = dk_sd();
    if (sd < 5.0)
    {
        float2 p = (uv_orig - float2(0.5, 0.5)) * aspect.xy;
        float r = length(p);
        float hu = frac(q24 * 0.381 + q12);
        float kv = 0.66 / (1.0 + 0.30 * q1 * q22 + 0.35 * q9 * q22 + 0.25 * q23);
        float3 hot = bc_hsv(hu, 1.0, 1.0);
        float3 cool = bc_hsv(hu + 0.5, 1.0, 1.0);
        float3 wht = float3(1.0, 1.0, 1.0);
        float R = 0.80 * (1.0 - exp(-sd * 4.0));
        float front = smoothstep(R - 0.015, R + 0.015, r);
        float hold = saturate(1.0 - sd / 0.6);
        col *= 1.0 + (1.0 - front) * (0.35 * exp(-sd * 1.6) + 0.9 * exp(-(R - r) * 7.0) * hold);
        if (sd < 0.9)
        {
            float zs = 1.0 - sd / 0.9;
            float2 dc = u - float2(0.5, 0.5);
            float3 lw = float3(0.30, 0.55, 0.15);
            float z1 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.04 * zs)).xyz, lw);
            float z2 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.08 * zs)).xyz, lw);
            float z3 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.12 * zs)).xyz, lw);
            float z4 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.16 * zs)).xyz, lw);
            col += float3(z1 + z2, z2 + z3, z3 + z4) * 0.40 * zs * (1.0 - front);
        }
        float ra = atan2(p.y, p.x) + 0.25 * sd + hu * 6.2832;
        float ry = (0.5 + 0.5 * sin(ra * 9.0)) * (0.5 + 0.5 * sin(ra * 14.0 + 1.7)) + 0.7 * pow(0.5 + 0.5 * sin(ra * 5.0 - 0.9), 6.0);
        float rm = smoothstep(R + 0.02, R - 0.12, r) * exp(-r * 2.2);
        float kf = q1 * saturate(q23 * 3.0);
        col += lerp(hot, wht, 0.5) * ry * ry * rm * (0.6 * exp(-sd * 2.6) + 0.25 * kf);
        float sa = ra * 3.1831;
        float si = floor(sa) - 20.0 * floor(floor(sa) / 20.0);
        float gr = saturate(sd / 0.22);
        float sl = (0.13 + 0.15 * step(0.5, frac(si * 0.5)) + 0.10 * dk_rnd(si + q24 * 23.0, 7.0)) * gr * (2.0 - gr) * (1.0 - smoothstep(0.6, 1.5, sd)) * (1.0 + 0.30 * kf);
        float sm = smoothstep(0.012 + 0.03 * r, 0.008 + 0.03 * r, abs(frac(sa) - 0.5) * 0.31416 * r) * step(0.055, r) * smoothstep(0.055 + sl, 0.045 + sl, r);
        col += wht * sm * smoothstep(R + 0.02, R - 0.04, r) * 1.3 * saturate(4.0 - sd * 2.6);
        col = lerp(col, lerp(hot * kv, wht, saturate(hold * hold * 1.5)), front * saturate(hold * 2.0));
        float w = 0.022 + 0.07 * sd;
        float rs = saturate(1.9 - sd * 2.6);
        float bi = saturate(1.0 - abs(r - R + w * 0.9) / w);
        float bo = saturate(1.0 - abs(r - R - w * 0.5) / w);
        col = lerp(col, hot * kv, bi * (2.0 - bi) * rs);
        col = lerp(col, cool * kv, bo * (2.0 - bo) * rs);
        float R2 = 0.80 * (1.0 - exp(-max(sd - 0.14, 0.0) * 4.0));
        float R3 = 0.80 * (1.0 - exp(-max(sd - 0.28, 0.0) * 4.0));
        float e2 = saturate(1.0 - abs(r - R2) / (w * 0.6)) * step(0.14, sd);
        float e3 = saturate(1.0 - abs(r - R3) / (w * 0.5)) * step(0.28, sd);
        col = col * (1.0 + 1.5 * (e2 + e3) * rs) + (cool * e2 * e2 + hot * e3 * e3) * 0.5 * saturate(2.0 - sd * 2.2);
        float tk = mx_since_kick();
        float kr = saturate(1.0 - abs(r - 0.05 - 1.5 * tk) / (0.02 + 0.10 * tk));
        float ks = kr * kr * saturate(q23 * 2.5) * saturate(1.3 - tk * 2.6) * step(0.3, sd);
        col = col * (1.0 + 1.4 * ks) + lerp(cool, wht, 0.3) * ks * 0.30;
    }
"""

# ---------------------------------------------------------------- the kick strobe
KICKSTROBE = """    float sd = dk_sd();
    float run = smoothstep(0.5, 0.8, q22);
    float lk = step(0.4, bt_lock);
    float dw = smoothstep(0.06, 0.10, q23);
    float pe = lk * smoothstep(14.0, 15.2, bt_phrasepos);
    float ru = smoothstep(0.4, 0.8, q25);
    float b1 = 0.5 * lerp(step(frac(q2 * 0.25), 0.2), step(bt_barpos, 0.8), lk);
    float st = run * max(max(dw, pe), max(ru, b1));
    float pk = step(0.9, st);
    float kn = step(0.5, frac(q2 * 0.5));
    float sx = floor(bt_beats * 4.0);
    float g16 = lk * run * step(0.35, sd) * step(sd, 1.15) * step(frac(bt_beats * 4.0), 0.5);
    float ng = max(pk * kn * step(0.5, q1) * step(0.35, sd), g16);
    float fl = saturate(max(st * smoothstep(0.25, 0.62, q1) * (1.0 - kn * pk), 0.7 * ru * smoothstep(0.30, 0.62, q19)));
    float kv = 0.80 / (1.0 + 0.30 * q1 * q22 + 0.35 * q9 * q22 + 0.25 * q23);
    float3 tint = bc_hsv(q24 * 0.381 + q12 + 0.5 * step(0.5, frac((q2 + sx * g16) * 0.25)), 0.55, 1.0);
    col = col * (1.0 + 2.2 * fl) + float3(0.10, 0.10, 0.10) * fl;
    col = lerp(col, saturate(float3(1.0, 1.0, 1.0) - col) * tint * kv, ng);
"""

# ---------------------------------------------------------------- the laser fans
LASERS = """    float en = smoothstep(0.35, 0.85, q22);
    float dw = smoothstep(0.02, 0.20, q23);
    float t = dk_beats();
    float bar = floor(t * 0.25);
    float pp = bt_lock > 0.0 ? bt_phrasepos : 8.0;
    float cfg = floor(dk_rnd(q24, 3.0) * 3.999);
    float2 hd = float2(0.54 - 0.34 * step(2.5, cfg), 0.31 * (1.0 - 2.0 * step(abs(cfg - 1.0), 0.5)) * (1.0 - step(abs(cfg - 2.0), 0.5)) + 0.02 * step(2.5, cfg));
    float ph = dk_rnd(q24, 5.0) * 6.2832;
    float sp = 0.7854 * (1.0 + dw);
    float2 tg = float2(0.30 * sin(t * sp + ph) + 0.05 * (q5 - 0.5) * q1, -0.03 * sign(hd.y) + 0.13 * sin(t * 0.5236 + ph * 0.7));
    float be = smoothstep(0.0, 0.25, frac(t * 0.25));
    float sym = 1.0 - 2.0 * lerp(step(0.6, dk_rnd(bar - 1.0, 1.0)), step(0.6, dk_rnd(bar, 1.0)), be);
    float wd = 0.45 + 1.1 * lerp(dk_rnd(bar - 1.0, 2.0), dk_rnd(bar, 2.0), be);
    float nb = floor(4.0 * max(en * (0.35 + 0.65 * saturate(pp / 8.0)), dw) + 0.3);
    float da = 0.075 * max(wd, dw) * (1.0 + 1.3 * sqrt(max(q1, 0.0)) * en + 0.8 * dw) * (1.0 + 0.35 * sin(t * 1.5708));
    float w = 0.0022 * (1.0 + 1.0 * dw + 0.6 * q1);
    float lv = (0.22 + 0.78 * max(en, dw)) * (0.75 + 0.5 * q1) * (1.0 + 0.5 * dw);
    float2 p = (uv_orig - float2(0.5, 0.5)) * aspect.xy;
    float2 p1 = p - hd;
    float2 p2 = float2(-p.x, p.y) - hd;
    float3 f1 = dk_fan(p1, atan2(tg.y - hd.y, tg.x - hd.x), da, nb, w);
    float3 f2 = dk_fan(p2, atan2(tg.y - hd.y, sym * tg.x - hd.x), da, nb, w);
    float r1 = length(p1);
    float r2 = length(p2);
    float hu = frac(q24 * 0.293 + q12 + 0.5);
    float3 ia = bc_hsv(hu, 1.0, 1.0);
    float3 ib = bc_hsv(hu + 0.42, 1.0, 1.0);
    float3 wht = float3(1.0, 1.0, 1.0);
    float k1 = lerp(1.0 + 0.6 * q21, step(0.42, frac(r1 * 13.0 - t * 2.0)), f1.z);
    float k2 = lerp(1.0 + 0.6 * q21, step(0.42, frac(r2 * 13.0 - t * 2.0)), f2.z);
    float3 l1 = (lerp(ia, ib, f1.z) * f1.y * (0.75 - 0.45 * f1.z) + wht * f1.x * k1) * (0.62 + 0.38 * exp(-r1 * 1.6));
    float3 l2 = (lerp(ib, ia, f2.z) * f2.y * (0.75 - 0.45 * f2.z) + wht * f2.x * k2) * (0.62 + 0.38 * exp(-r2 * 1.6));
    col += (l1 + l2) * lv;
"""

# ---------------------------------------------------------------- the suit burst
SUITBURST = """    float sd = dk_sd();
    if (sd < 4.2 && q30 < 30.5)
    {
        float2 p = (uv_orig - float2(0.5, 0.5)) * aspect.xy;
        p.y -= 0.035 * sd * sd;
        float3 tt = float3((1.0 - exp(-sd * 2.4)) / 2.4 + 0.02 * sd, sd, smoothstep(0.03, 0.10, sd) * saturate((4.2 - sd) / 1.2));
        float2 pc = bc_rot(p, -0.10 * sd);
        float f = atan2(pc.y, pc.x) / 0.44880;
        col = dk_card(col, pc, floor(f), 14.0, 2.0, tt);
        col = dk_card(col, pc, floor(f) + step(0.5, frac(f)) * 2.0 - 1.0, 14.0, 2.0, tt);
        pc = bc_rot(p, 0.07 * sd + 0.3);
        f = atan2(pc.y, pc.x) / 0.57120;
        col = dk_card(col, pc, floor(f), 11.0, 1.0, tt);
        col = dk_card(col, pc, floor(f) + step(0.5, frac(f)) * 2.0 - 1.0, 11.0, 1.0, tt);
        pc = bc_rot(p, -0.05 * sd + 0.7);
        f = atan2(pc.y, pc.x) / 0.69813;
        col = dk_card(col, pc, floor(f), 9.0, 0.0, tt);
        col = dk_card(col, pc, floor(f) + step(0.5, frac(f)) * 2.0 - 1.0, 9.0, 0.0, tt);
    }
"""

# ---------------------------------------------------------------- the drop slam
DROPSLAM = """    float sd = dk_sd();
    float bps = bt_bpm / 60.0;
    float bnc = exp(-sd * 3.0) * abs(cos(3.1416 * sd * bps));
    float z = 1.0 - 0.60 * bnc - 0.09 * q1 * smoothstep(0.02, 0.15, q23);
    float tw = 0.30 * (step(0.5, frac(q24 * 0.5)) * 2.0 - 1.0) * exp(-sd * 3.5) * cos(3.1416 * sd * bps);
    float2 sh = float2(sin(sd * bps * 12.566 + q24 * 2.4), sin(sd * bps * 9.425 + q24 * 4.1)) * 0.022 * exp(-sd * 2.4);
    float2 d = bc_rot((u - float2(0.5, 0.5)) * aspect.xy, tw) * z;
    d *= 1.0 + 2.0 * bnc * dot(d, d);
    float2 v = d / aspect.xy + float2(0.5, 0.5) + sh;
    u = float2(1.0, 1.0) - abs(frac(v * 0.5) * 2.0 - float2(1.0, 1.0));
"""

POSTS = {
    "dropbomb": dict(label="Drop bomb",
                     about="the drop whites out, then burns off behind a shockwave ring racing out, with rays, colour-split streaks and a ring on every kick after",
                     origin="new (the drop kit)", needs=["dk_clock", "hsv", "mx_since"], code=DROPBOMB),
    "kickstrobe": dict(label="Kick strobe",
                       about="at the peak (after a drop, the phrase's last bar, a roll) every kick strobes the screen white or negative; a sixteenth stutter after the drop",
                       origin="new (the drop kit)", needs=["dk_clock", "hsv"], code=KICKSTROBE),
    "lasers": dict(label="Laser fans",
                   about="fans of laser beams from both sides, sweeping in time and opening on the kick; a new place, new colours and all beams white-hot on the drop",
                   origin="new (the drop kit)", needs=["dk_clock", "dk_fan", "hsv"], code=LASERS),
    "suitburst": dict(label="Suit burst",
                      about="hearts, diamonds, spades and clubs burst out of the middle on the drop, growing, tumbling, then falling away like confetti",
                      origin="new (the drop kit)", needs=["dk_clock", "dk_suits", "rot"], code=SUITBURST),
}

GEOMS = {
    "dropslam": dict(label="Drop slam",
                     about="the drop rams the picture in and it bounces on the beat, rocking and swaying for a bar; every kick punches in while the drop rings",
                     origin="new (the drop kit)", needs=["dk_clock", "rot"], code=DROPSLAM),
}
