"""The drop kit (10 Dec 2026): parts that make the drop land. After the location test Benji asked for "more bombastic",
"a bit more action", brighter, and then "Flash away" (HITS AND LIGHT in mixer.py: no flash limit); then "the tearing is
getting a bit jarring on the eyes after long periods", and that the reactions should vary. Measured that night, the
drop was the weakest moment: the second after it was about 1.1 times as bright as the four seconds before, and the
picture did not change enough. These are treatments, not sources: each works on top of whatever is playing.

THE RULE OF THE KIT: a drop is an event. Every part here does nothing at all (and costs next to nothing) unless a drop
is live: the show is over two to three seconds after it and the picture is left alone until the next one. The first
version flared the whole screen white on the first kick of every bar and kept its laser fans up all the time; on a
long run that was the tiring part and it took a fifth of the colour out of the picture. So: no part reacts between
drops (the lab's own reaction layer does that), and what the kit adds is colour, not more white (the reaction layer
already burns the drop's highlights to white).

  POSTS (on the finished colour; they run in this order)
    dropbomb    "Drop bomb". The drop hits white for three frames, then the whole screen floods with colour: this drop's
                hot colour, or hot at the middle and its opposite at the edges, or sixteen wedges of the two in turn
                (a draw per drop, so drops differ). The flood burns off from the middle behind a shockwave ring in the
                two colours that races out to the corners in about 0.35 s, a tail of the hot colour behind it. Inside
                the ring the picture comes back white-hot, streaked outwards and split into colours (four reads of the
                picture, for the first 0.9 s only), with soft rays in the hot colour and a sunburst: 36 thin rays with
                round ends from a ring round the centre, the long ones in the cool colour and the short ones white-hot,
                held for a beat or two and drawn back in by 1.5 s. Two echo rings follow, and until about two seconds
                after the drop every kick sends another colour ring out. Nothing after 2.7 s.
    kickstrobe  "Kick strobe". For the first bar or so after a drop (1.2 to 1.6 s) every kick washes the whole
                picture in a colour for about a tenth of a second, the drop's two colours in turn (the picture still
                shows through, white-hot). Inside the tear window of the drop (mx_tear(): its first beat or so) some
                kicks, and some sixteenths, flip the picture to its negative in a pale tint (hard, a few frames: a dark
                picture becomes a field of colour with dark lines), each drawn with mx_tear_cut() so TEAR_AMOUNT sets
                their share. Nothing at any other time: no flares between drops.
    lasers      "Laser fans". Two laser heads, mirrored left and right, each throwing a fan of beams across the
                picture: white-hot cores in a glow of two colours in turn (the beam's own colour over the picture, so
                the picture keeps its colour around it), every other beam a stream of dashes. On the drop the heads
                jump to a new place (the bottom corners, the top corners or the footlights) with new colours, nine
                beams each, thick and white-hot, sweeping in time and opening on every kick; from two seconds after
                the drop the fans thin out to one beam and are gone by four. They also come up thin, a few beams, as
                a roll, a riser or the phrase's last bar builds (q25), so the drop has something to snap out of.
                Off otherwise.
    suitburst   "Suit burst". On the drop a deck's worth of suits (hearts, diamonds, spades, clubs: the party is a
                deck of cards) bursts out of the middle: 34 of them in three sizes, each flying its own way, growing as
                it comes, tumbling, pulsing on the kick, then hanging like confetti and falling away; gone by 3.2 s.
                Hearts and diamonds red with a white rim, spades and clubs near-black with a neon rim in the drop's
                colour, a few white-hot with an ink rim, so they show on anything. The red stays red: the reaction
                layer turns the hue of the finished picture (a step every bar and on every drop), so the red is put in
                turned back by as much (dk_turn, dk_ink). Only on a real drop (q30, the hits since it, tells one from
                the phrase accent).
  FOLD
    dropslam    "Drop slam". The drop rams the picture in (1.8 to 2.9 times, a new depth each drop) with a corkscrew
                twist of 50 to 80 degrees, one way or the other in turn; it unwinds past level and settles over about
                two beats, the zoom pulsing on the beat as it lets go, with a small sway; while the drop still rings
                every kick punches it in 9%. The ram is a hard punch on TEAR_AMOUNT of the drops (a draw per drop
                against mx_tear_amount(); the drop's first frame is inside the tear window) and eased in over four or
                five frames on the rest. After that all of it is eased: no slices, no per-frame jitter. Still
                otherwise. (Under the bomb's flood the ram itself is hidden; the twist shows through the ring as it
                opens.)

THE CLOCK. Everything times itself from q23, the drop envelope (1 on the drop, halving every 0.8 s), so "seconds since
the drop" is -1.154 ln q23 (dk_sd). The lab's phrase accent (bar 1 of a phrase lifts q23 to 0.45) reads as 0.92 s
after a drop, and the kit answers it as a smaller event: no flood, no first ring and no suits; the sunburst as it
draws back in, a colour wash on the accent's own kick, the kick rings, the fat lasers for a second or so, and of the
slam only a small eased push (5%). With no
tempo yet (bt_lock 0) the lasers sweep at 2.9 beats a second, the slam bounces at 174 BPM and the strobe has no
sixteenths.

AGAINST THE REACTION LAYER. The lab's reaction layer (mixer.LAB_REACT, after the posts) multiplies the finished colour
by its gain (the level, the kick and hit pops, the drop's 55% surge) and on the drop burns it x4 more, then turns what
is brighter than white to white. dk_gain() is that gain as far as the q-variables tell it (not the pump's few percent),
so a colour the kit means to show as a colour is put in at 0.9 / dk_gain() and comes out at about 0.9, whatever the
moment; white-hot things are put in at 1 or more and burn. Everything of the kit's that is a colour is laid over the
picture (a lerp), not added to it: added light only pushed the picture further into white. The layer also turns the
hue (mixer.LAB_BOIL's flavours and LAB_REACT's rha): dk_turn() is that turn, copied from stage 6's code, and dk_ink(h)
a colour that comes out as hue h. If mixer.py changes its hue turn and this is not updated the hearts drift off red;
nothing worse. In the pack's Mix presets the gain is smaller (HM_REACT), and the kit's colours would come out darker
there; it is made for the lab.

TEARS AND CUTS (mixer.py, stage 6: Benji, "the tearing is getting a bit jarring on the eyes after long periods",
"tears are cool for emphasis but not all the time"). Nothing here slices or shifts the picture sideways. The hard
things are all on the drop itself, inside the tear window: the bomb's hit and flood (a full-screen change of light),
the strobe's negative frames and the slam's punch, the last two through mx_tear_cut() / mx_tear_amount() so
TEAR_AMOUNT scales them as it does the cut folds. Everything else is light, colour and things that travel smoothly
(rings, rays, fans, suits). The laser heads have no place at the sides of the screen: beams lying level across the
picture read as tear lines.

THE SCREEN, NOT THE PICTURE. The bomb, the lasers and the suits are drawn from uv_orig, the screen as it is (in a comp
shader projectM gives it the same value as uv), not from uv: the finish (build_presets.handmade) swaps every uv in a
comp shader for its own moved copy (the lab's camera, the drop's lunge, the slices in the tear window). Drawn from uv,
the first take's ring and suits came out sliced (10 Dec). The picture under them is whatever the scene made of it; the
kit's own shapes stay whole.

OUR OWN DRAWING. No textures and no words: the suits are distance fields made here from circles and straight edges
(a heart is two circles and a wedge; a spade is that heart upside down on a flared foot; a club three circles on the
same foot; a diamond a rhombus with its sides drawn in), the rays are capsules, the beams and rings are maths.

COST. Nothing here adds a texture unit: the bomb reads the picture (sampler_main, which every lab preset already has)
four times for under a second after a drop and not at all otherwise; the suits are drawn six to a pixel (each layer
is cut into sectors, and a pixel only looks at its own sector's suit and the nearest neighbour's), a suit's shape only
worked out near it, and only for the three seconds they fly; each part sits in an `if` that is false unless a drop is
live. Timed on the BMAX before this version (Iris Xe, 1280x720, 10 Dec): the lasers about 0.4 ms a frame while they
show, the bomb 0.6-0.7 ms for the 1.5 s after a drop, the suits about 0.2 ms while they fly, the strobe and the slam
next to nothing. The weights below are for mixer_costs.py's table, set from here so that the table file is not edited
by two people at once (move them there when convenient).
"""

try:
    import mixer_costs
    mixer_costs.COSTS["posts"].update(dropbomb=0.4, kickstrobe=0.1, lasers=0.4, suitburst=0.3)
    mixer_costs.COSTS["geoms"].update(dropslam=0.1)
except ImportError:
    pass

NEEDS = {
    # dk_sd(): seconds since the drop, from its envelope (about 10 with none in a long while)
    # dk_beats(): the beat count (the app's, or 2.9 a second with no tempo yet)
    # dk_gain(): what the lab's reaction layer will multiply the finished colour by (AGAINST THE REACTION LAYER, above)
    # dk_rnd(n, k): a draw 0..1 for count n (k: which draw)
    # dk_turn(): how far the reaction layer will turn the hue, in turns (mixer.LAB_BOIL's lab_il and LAB_REACT's rha,
    #            stage 6, line for line); dk_ink(h, v): a colour that comes out of the layer as hue h, brightness v
    "dk_clock": """float dk_sd()
{
    return -1.1542 * log(max(q23, 0.0001));
}
float dk_beats()
{
    return bt_lock > 0.0 ? bt_beats : q11 * 2.9;
}
float dk_gain()
{
    float b = q23 * q23;
    return (0.90 + 0.45 * q22) * (1.0 + (0.30 * q1 + 0.35 * q9) * q22 + 0.55 * q23) * (1.0 + 3.0 * b * b);
}
float dk_rnd(float n, float k)
{
    return frac(sin((n - 256.0 * floor(n / 256.0)) * 12.9898 + k * 78.233) * 43758.5453);
}
float dk_turn()
{
    float bars = floor(bt_bars + 0.5);
    float fn = floor(bars / 8.0);
    float fx = smoothstep(0.0, 2.0, (bars - 8.0 * fn) * 4.0 + bt_barpos);
    float fd = 1.0 + step(0.5, frac(q12 * 7.0));
    float f1 = fn * fd + floor(q12 * 2.999) + q24;
    f1 = f1 - 3.0 * floor((f1 + 0.5) / 3.0);
    float f0 = f1 + 3.0 - fd;
    f0 = f0 - 3.0 * floor((f0 + 0.5) / 3.0);
    float il = lerp(step(abs(f0 - 1.0), 0.5), step(abs(f1 - 1.0), 0.5), fx);
    float ht = 1.0 - abs(frac((bars - 1.0 + smoothstep(0.0, 1.0, bt_barpos)) * 0.0625) * 2.0 - 1.0);
    return (0.25 + 0.25 * il) * ht + 0.21 * (q24 - q23 * q23);
}
float3 dk_ink(float h, float v)
{
    float3 c = bc_hsv(h - dk_turn(), 1.0, 1.0);
    return c * (v * dot(bc_hsv(h, 1.0, 1.0), float3(0.30, 0.55, 0.15)) / (dot(c, float3(0.30, 0.55, 0.15)) * dk_gain()));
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
    # tt.x: how far the burst has got (seconds since the drop, eased), tt.y: the seconds, tt.z: how much shows;
    # red: the hearts' and diamonds' colour, neon: the rim of the spades and clubs.
    "dk_suits": """float dk_suit(float2 p, float id)
{
    float x = abs(p.x);
    float y = p.y;
    float ft = saturate((-0.42 - y) * 2.0);
    float stem = max(x - 0.07 - 0.33 * ft * ft, abs(y + 0.60) - 0.36);
    float d = (x / 0.68 + abs(y) / 0.95 - 1.0 + 0.55 * x * abs(y)) * 0.55;
    if (id < 0.5)
    {
        d = min(length(float2(x - 0.42, y - 0.35)) - 0.5, max(x * 0.7731 - (y + 0.95) * 0.6343, y - 0.12));
    }
    else if (id > 2.5)
    {
        d = min(min(length(float2(x, y - 0.40)) - 0.36, length(float2(x - 0.41, y + 0.13)) - 0.36), min(length(float2(x, y + 0.02)) - 0.26, stem));
    }
    else if (id > 1.5)
    {
        float xx = x / 0.82;
        float yy = (0.20 - y) / 0.82;
        d = min(0.82 * min(length(float2(xx - 0.42, yy - 0.35)) - 0.5, max(xx * 0.7731 - (yy + 0.95) * 0.6343, yy - 0.12)), stem);
    }
    return d;
}
float3 dk_card(float3 cl, float2 p, float j, float nsec, float lay, float3 tt, float3 red, float3 neon)
{
    float jw = j - nsec * floor(j / nsec);
    float h1 = dk_rnd(jw + lay * 37.0 + q24 * 11.0, 1.0 + lay);
    float h2 = frac(h1 * 7.31);
    float h3 = frac(h1 * 13.77);
    float h4 = frac(h1 * 29.3);
    float h5 = frac(h1 * 57.1);
    float av = (j + 0.5 + (h1 - 0.5) * 0.5) * 6.2832 / nsec;
    float ds = (0.40 + 1.00 * h2) * (0.80 + 0.20 * lay) * tt.x;
    float sz = min((0.027 + 0.027 * h3) * (1.30 - 0.30 * lay) * (1.0 + 1.4 * ds) * (1.0 + 0.22 * q1), ds * 3.0 / nsec);
    float2 pq = p - ds * float2(cos(av), sin(av));
    if (dot(pq, pq) < sz * sz * 1.7)
    {
        float2 q = bc_rot(pq, (h4 - 0.5) * (0.9 + 2.2 * tt.y)) / max(sz, 0.0001);
        float id = floor(h5 * 3.999);
        float d = dk_suit(float2(q.x, -q.y), id) * sz;
        float aa = 1.5 * texsize.z;
        float3 ink = lerp(float3(0.02, 0.02, 0.04), red, step(id, 1.5));
        float wf = step(0.85, h4);
        cl = lerp(cl, lerp(lerp(neon, float3(1.0, 1.0, 1.0), step(id, 1.5)), ink, wf), smoothstep(aa, -aa, d - 0.12 * sz) * tt.z);
        cl = lerp(cl, lerp(ink, float3(1.0, 1.0, 1.0), wf), smoothstep(aa, -aa, d) * tt.z);
    }
    return cl;
}
""",
}
NEED_DEPS = {"dk_clock": ["hsv"], "dk_suits": ["dk_clock", "rot"]}

# ---------------------------------------------------------------- the drop bomb
DROPBOMB = """    float sd = dk_sd();
    if (sd < 2.7)
    {
        float2 p = (uv_orig - float2(0.5, 0.5)) * aspect.xy;
        float r = length(p);
        float hu = frac(q24 * 0.381 + q12);
        float kv = 0.90 / dk_gain();
        float3 hot = bc_hsv(hu, 1.0, 1.0);
        float3 cool = bc_hsv(hu + 0.5, 1.0, 1.0);
        float3 wht = float3(1.0, 1.0, 1.0);
        float3 lw = float3(0.30, 0.55, 0.15);
        float R = 0.80 * (1.0 - exp(-sd * 4.0));
        float front = smoothstep(R - 0.015, R + 0.015, r);
        float hold = saturate(1.0 - sd / 0.6);
        float ra = atan2(p.y, p.x) + 0.25 * sd + hu * 6.2832;
        col = lerp(col, hot * kv, (1.0 - front) * 0.85 * exp(-(R - r) * 9.0) * hold);
        if (sd < 0.9)
        {
            float zs = 1.0 - sd / 0.9;
            float2 dc = u - float2(0.5, 0.5);
            float z1 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.04 * zs)).xyz, lw);
            float z2 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.08 * zs)).xyz, lw);
            float z3 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.12 * zs)).xyz, lw);
            float z4 = dot(tex2D(sampler_main, float2(0.5, 0.5) + dc * (1.0 - 0.16 * zs)).xyz, lw);
            col += float3(z1 + z2, z2 + z3, z3 + z4) * (0.40 * zs * (1.0 - front) * min(1.0, 3.0 * kv));
        }
        float ry = (0.5 + 0.5 * sin(ra * 9.0)) * (0.5 + 0.5 * sin(ra * 14.0 + 1.7)) + 0.7 * pow(0.5 + 0.5 * sin(ra * 5.0 - 0.9), 6.0);
        float rm = smoothstep(R + 0.02, R - 0.12, r) * exp(-r * 2.2);
        float kf = q1 * saturate(q23 * 3.0);
        col = lerp(col, lerp(hot, wht, 0.25) * (1.3 * kv), saturate(ry * ry * rm * (1.3 * exp(-sd * 2.6) + 0.5 * kf)));
        float sa = ra * 5.7296;
        float si = floor(sa) - 36.0 * floor(floor(sa) / 36.0);
        float gr = saturate(sd / 0.22);
        float sl = (0.08 + 0.15 * step(0.5, frac(si * 0.5)) + 0.13 * dk_rnd(si + q24 * 23.0, 7.0)) * gr * (2.0 - gr) * (1.0 - smoothstep(0.6, 1.5, sd)) * (1.0 + 0.30 * kf);
        float sw = 0.0035 + 0.014 * r;
        float sm = smoothstep(0.0015, -0.0015, length(float2(max(abs(r - 0.09 - 0.5 * sl) - 0.5 * sl, 0.0), abs(frac(sa) - 0.5) * 0.17453 * r)) - sw) * step(0.002, sl);
        col = lerp(col, lerp(wht * 1.3, cool * (1.2 * kv), step(0.5, frac(si * 0.5))), sm * smoothstep(R + 0.02, R - 0.04, r) * saturate(4.0 - sd * 2.6));
        float pat = floor(dk_rnd(q24 + floor(q12 * 53.0), 11.0) * 2.999);
        float fm = lerp(smoothstep(0.16, 0.48, r) * step(0.5, pat), step(0.5, frac(ra * 1.2732)), step(1.5, pat));
        float hit = saturate(1.0 - sd * 20.0);
        col = lerp(col, lerp(lerp(hot, cool, fm) * kv, wht, hit), front * saturate(hold * 2.0));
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
        col = lerp(col, cool * kv, e2 * e2 * rs);
        col = lerp(col, hot * kv, e3 * e3 * rs);
        float tk = mx_since_kick();
        float kr = saturate(1.0 - abs(r - 0.05 - 1.5 * tk) / (0.02 + 0.10 * tk));
        float ks = kr * kr * saturate(q23 * 6.0 - 1.0) * saturate(1.3 - tk * 2.6) * step(0.3, sd);
        col = lerp(col, lerp(cool, hot, step(0.5, frac(q2 * 0.5))) * kv, 0.8 * ks);
    }
"""

# ---------------------------------------------------------------- the kick strobe
KICKSTROBE = """    float live = smoothstep(0.24, 0.36, q23);
    if (live > 0.004)
    {
        float sd = dk_sd();
        float kv = 0.90 / dk_gain();
        float hu = q24 * 0.381 + q12;
        float sx = floor(bt_beats * 4.0);
        float g16 = step(0.4, bt_lock) * step(0.08, sd) * step(frac(bt_beats * 4.0), 0.5) * mx_tear_cut(sx + 512.0);
        float ng = step(0.5, live) * max(mx_tear_cut(q2) * step(0.5, q1), g16);
        float fl = live * smoothstep(0.25, 0.62, q1) * (1.0 - ng);
        col = lerp(col, bc_hsv(hu + 0.5 * step(0.5, frac(q2 * 0.5)), 1.0, 1.0) * kv, 0.78 * fl);
        float3 tint = bc_hsv(hu + 0.5 * step(0.5, frac((q2 + sx * g16) * 0.25)), 0.55, 1.0);
        col = lerp(col, saturate(float3(1.0, 1.0, 1.0) - col) * tint * (1.1 * kv), ng);
    }
"""

# ---------------------------------------------------------------- the laser fans
LASERS = """    float dw = smoothstep(0.02, 0.20, q23);
    float bu = smoothstep(0.50, 0.85, q25);
    float live = max(smoothstep(0.03, 0.16, q23), 0.75 * bu);
    if (live > 0.004)
    {
        float t = dk_beats();
        float bar = floor(t * 0.25);
        float cfg = floor(dk_rnd(q24, 3.0) * 2.999);
        float2 hd = float2(0.54 - 0.34 * step(1.5, cfg), 0.31 * (1.0 - 2.0 * step(abs(cfg - 1.0), 0.5)) + 0.02 * step(1.5, cfg));
        float ph = dk_rnd(q24, 5.0) * 6.2832;
        float sp = 0.7854 * (1.0 + dw);
        float2 tg = float2(0.30 * sin(t * sp + ph) + 0.05 * (q5 - 0.5) * q1, -0.03 * sign(hd.y) + 0.13 * sin(t * 0.5236 + ph * 0.7));
        float be = smoothstep(0.0, 0.25, frac(t * 0.25));
        float sym = 1.0 - 2.0 * lerp(step(0.6, dk_rnd(bar - 1.0, 1.0)), step(0.6, dk_rnd(bar, 1.0)), be);
        float wd = 0.45 + 1.1 * lerp(dk_rnd(bar - 1.0, 2.0), dk_rnd(bar, 2.0), be);
        float nb = floor(4.0 * max(0.6 * bu, dw) + 0.3);
        float da = 0.075 * max(wd, dw) * (1.0 + 1.3 * sqrt(max(q1, 0.0)) + 0.8 * dw) * (1.0 + 0.35 * sin(t * 1.5708));
        float w = 0.0024 * (1.0 + 1.4 * dw + 0.6 * q1);
        float lv = live * (0.75 + 0.5 * q1) * (1.0 + 0.5 * dw);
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
        float k1 = lerp(1.0 + 0.6 * q21, step(0.42, frac(r1 * 13.0 - t * 2.0)), f1.z);
        float k2 = lerp(1.0 + 0.6 * q21, step(0.42, frac(r2 * 13.0 - t * 2.0)), f2.z);
        float kv = 0.90 / dk_gain();
        float a1 = saturate((f1.y * (1.0 - 0.45 * f1.z) + f1.x * k1) * (0.62 + 0.38 * exp(-r1 * 1.6)) * lv);
        float a2 = saturate((f2.y * (1.0 - 0.45 * f2.z) + f2.x * k2) * (0.62 + 0.38 * exp(-r2 * 1.6)) * lv);
        col = lerp(col, lerp(ia, ib, f1.z) * kv * (1.0 + (1.0 + 0.8 * q1) * f1.x * k1), a1);
        col = lerp(col, lerp(ib, ia, f2.z) * kv * (1.0 + (1.0 + 0.8 * q1) * f2.x * k2), a2);
    }
"""

# ---------------------------------------------------------------- the suit burst
SUITBURST = """    float sd = dk_sd();
    if (sd < 3.2 && q30 < 4.0 + 9.0 * sd)
    {
        float2 p = (uv_orig - float2(0.5, 0.5)) * aspect.xy;
        p.y -= 0.05 * sd * sd;
        float3 tt = float3((1.0 - exp(-sd * 2.8)) / 2.8 + 0.02 * sd, sd, smoothstep(0.03, 0.10, sd) * saturate((3.2 - sd) / 0.9));
        float3 red = dk_ink(0.975, 1.0);
        float3 neon = bc_hsv(q24 * 0.381 + q12 + 0.5, 1.0, 1.0) * (1.1 / dk_gain());
        float2 pc = bc_rot(p, -0.10 * sd);
        float f = atan2(pc.y, pc.x) / 0.44880;
        col = dk_card(col, pc, floor(f), 14.0, 2.0, tt, red, neon);
        col = dk_card(col, pc, floor(f) + step(0.5, frac(f)) * 2.0 - 1.0, 14.0, 2.0, tt, red, neon);
        pc = bc_rot(p, 0.07 * sd + 0.3);
        f = atan2(pc.y, pc.x) / 0.57120;
        col = dk_card(col, pc, floor(f), 11.0, 1.0, tt, red, neon);
        col = dk_card(col, pc, floor(f) + step(0.5, frac(f)) * 2.0 - 1.0, 11.0, 1.0, tt, red, neon);
        pc = bc_rot(p, -0.05 * sd + 0.7);
        f = atan2(pc.y, pc.x) / 0.69813;
        col = dk_card(col, pc, floor(f), 9.0, 0.0, tt, red, neon);
        col = dk_card(col, pc, floor(f) + step(0.5, frac(f)) * 2.0 - 1.0, 9.0, 0.0, tt, red, neon);
    }
"""

# ---------------------------------------------------------------- the drop slam
DROPSLAM = """    float sd = dk_sd();
    float bps = bt_bpm / 60.0;
    float hd = step(dk_rnd(q24 + floor(q12 * 97.0), 9.0), mx_tear_amount());
    float at = lerp(1.0 - exp(-sd * 25.0), 1.0, hd);
    float bnc = exp(-sd * 2.6) * (0.72 + 0.28 * cos(6.2832 * sd * bps)) * at;
    float z = 1.0 - (0.45 + 0.20 * dk_rnd(q24, 4.0)) * bnc - 0.09 * q1 * smoothstep(0.02, 0.15, q23);
    float tw = (0.9 + 0.5 * dk_rnd(q24, 6.0)) * (step(0.5, frac(q24 * 0.5)) * 2.0 - 1.0) * exp(-sd * 3.2) * cos(1.5708 * sd * bps) * at;
    float2 sh = float2(sin(sd * bps * 12.566 + q24 * 2.4), sin(sd * bps * 9.425 + q24 * 4.1)) * 0.022 * exp(-sd * 2.4);
    float2 d = bc_rot((u - float2(0.5, 0.5)) * aspect.xy, tw) * z;
    d *= 1.0 + 2.0 * bnc * dot(d, d);
    float2 v = d / aspect.xy + float2(0.5, 0.5) + sh;
    u = float2(1.0, 1.0) - abs(frac(v * 0.5) * 2.0 - float2(1.0, 1.0));
"""

POSTS = {
    "dropbomb": dict(label="Drop bomb",
                     about="the drop hits white, floods the screen with colour, then burns off behind a two-colour shockwave ring with a sunburst; a colour ring on each kick for two seconds after",
                     origin="new (the drop kit)", needs=["dk_clock", "hsv", "mx_since"], code=DROPBOMB),
    "kickstrobe": dict(label="Kick strobe",
                       about="for the first bar after a drop every kick washes the screen in a colour; a few negative frames right on the drop; nothing between drops",
                       origin="new (the drop kit)", needs=["dk_clock", "hsv", "mx_tear"], code=KICKSTROBE),
    "lasers": dict(label="Laser fans",
                   about="fans of laser beams from both sides on the drop: thick, white-hot, opening on the kick, thinning out over four seconds; a few thin beams as a roll or the fill builds",
                   origin="new (the drop kit)", needs=["dk_clock", "dk_fan", "hsv"], code=LASERS),
    "suitburst": dict(label="Suit burst",
                      about="hearts, diamonds, spades and clubs burst out of the middle on the drop, growing, tumbling, then falling away like confetti; gone in three seconds",
                      origin="new (the drop kit)", needs=["dk_clock", "dk_suits", "rot", "hsv"], code=SUITBURST),
}

GEOMS = {
    "dropslam": dict(label="Drop slam",
                     about="the drop rams the picture in with a corkscrew twist that unwinds over two beats; every kick punches in while the drop rings",
                     origin="new (the drop kit)", needs=["dk_clock", "rot", "mx_tear"], code=DROPSLAM),
}
