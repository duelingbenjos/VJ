"""Mixer SOURCES and a PALETTE after the Bangface weekender's main-stage screens (9 Dec 2026, from phone
footage): thin glowing line art on pure black in three inks only, white, cyan (#00D8FF) and hot pink (#FF2FA0), no
fills, most of the screen black. Our own drawing throughout: no texture, no text.

    reticle     a targeting reticle: a broken cyan ring and crosshair, a white-hot beam across the screen through the
                centre, a dotted outer ring, tick marks, thin pink arcs; every piece turning
    orbrow      "Orb swarm" (the key is kept from the first version, a flat row of orbs: "the horizontal circles look
                lame"): ten LED orbs, pink and cyan in turn, mirrored left to right, in a formation that re-forms
                every two beats, in a tunnel of neon hexagons that spin, orbit and fly at the camera
  PALETTE
    bangface    black, cyan, hot pink, white: the darks stay black

THE PROGRESSIONS (neither source loops one motif; both read the app's phrase clock, the energy and the drop):
    reticle     bare ring and crosshair in a breakdown (q22 low). With the tune running the phrase builds it: the pink
                side arcs close in over bar 1 (the lock), the dotted ring fills round from the top over bars 3-8, twelve
                tick marks from bar 5, thirty-six from bar 7, an outer ring from bar 9 as the beam splits in two, pink
                arcs top and bottom from bar 11, an inner ring and the third beam from bar 13 (or at once in a snare
                roll, q25). The beam is a stub in a breakdown, 60% of the width at bar 1 and the full width by bar 7. On
                each phrase the crosshair turns a step of 45 degrees (+ to x) with its arms thrown long, then pulls in.
                On the drop (q23) everything is on with the beam at full width and three beams, two thin rings run
                out from the middle, and over about four seconds it settles back to bar 1 of the new phrase.
    orbrow      the orbs that stay lit grow from one pair to all five through the phrase and start again at bar 1; a chase
                runs through them, one orb a beat (two in a snare roll). In a breakdown only the chase is left (the
                rest are outlines) with one faint hexagon and a thin tunnel. The middle hexagon shows on each snare and
                holds from bar 5; a second one (pink, turning the other way) from bar 9 or in a snare roll; hexagons in
                orbit from bar 7 (one to three pairs, a new count each bar); the tunnel at full strength from bar 3. On the drop every orb and every hexagon is lit, the orbiting ones move outwards,
                and two hexagons run out from the middle; then it settles back.

THE MOTION (9 Dec, after "those sources aren't very dynamic and feel quite dead. the hexagons do not move"). Nothing
stands still: every angle and place is a function of bf_t(), the beat count (tempo-locked: bt_beats, or 2.9 beats a
second with no tempo yet), so it all runs at the tune's speed, plus q4 (the clock that runs with the bass) on the dots.
    camera      both pictures drift and tilt slowly, are shoved sideways on the snare (left and right in turn, easing
                back), twist a little on it, and shake a few pixels on each hat (a new direction each hat)
    kick        a scale punch that falls away over about a beat (the square root of q1: half the rate of q1 itself);
                the reticle's ring and ticks turn a step on each kick (q2 - q1, eased), the outer ring on each snare
    reticle     the three rings are broken (3, 4 and 2 gaps) and turn against each other at different speeds; the dots
                run round and swell in a wave that travels round the ring; the ticks turn (12 one way, 36 the other);
                the pink arcs orbit, swinging to a new place over the first beat of each bar; the beam tilts (a slow
                sweep and a new tilt each bar), drifts up and down, and its two splits fan out and back once a bar by
                an angle picked for that bar
    orbrow      five orbs and their mirror images stand in one of four formations (a tilted ring, a spiral, a wing, a
                figure of eight), each moving along its own path with depth (nearer orbs bigger); every two beats they
                draw in to the middle and come out as a new formation, over half a beat (never the same one twice
                running). On each kick the swarm bursts outwards (each orb its own way, a new way each kick) and draws
                back in. The middle hexagons spin (opposite ways, a step of 30 degrees on each snare) and circle the
                centre; six more go round the centre in a ring, spinning (two, four or six of them, a new count each
                bar, swinging to a new place over the bar's first beat); and a tunnel of hexagons flies at the camera,
                a new one from the middle each beat, each 1.7 times the size of the one behind it, each turning its
                own way, most with orbs riding on their corners. Which of them fly is drawn by lot, so no two bars
                are alike.
    mass        (after his own clips of the screens: thick bright slabs, fat glowing orbs, dotted rays, a tunnel.) With
                the tune running the reticle grows a sunburst of eighteen thick white spokes, mirrored left to right,
                long and short in turn, a wave running through their lengths and all of them longer on the kick (from
                bar 5), and dotted rays in an X through the centre with the dots streaming outwards and growing, warp
                speed (cyan from bar 3, a steeper pink pair from bar 9). The orbs swell to more than twice the size
                from bar 7 so that neighbours bloom into one fat tube, and the tunnel of nested hexagons, cyan and pink
                in turn, fills in and thickens (thin and sparse in a breakdown). All of it at once on the drop;
                none of the reticle's in a breakdown.
    seeds       bf_rnd(n, k) is a hash of a count (the bar, the launch, the kick); bf_sv(k) eases from
                last bar's draw to this bar's over the bar's first beat.

With no tempo yet (bt_lock 0) the kick count stands in for the beat clock in the progressions: 64 kicks a phrase.

THE PART CONTRACT at the top of mixer.py: s from c, on black. A line is 0.0022 of the width at half brightness (a
little over 4 px of a 1080p picture, 0.004 of its height) and gone at 0.0032, with a glow out to 0.013 either side.
The thick parts are sustained, not flashed: the kick, snare and hats move small things only (the spokes' lengths on
the kick are 2% of the screen) and the drop's lot comes in on the drop itself. Measured 9 Dec on the Linux rig (1280 x
720, clean look, the test track through a breakdown and a drop): the whole screen's mean brightness in linear light
peaked at 10% of white with the reticle (its biggest change inside half a second 9%, at the drop) and 9% with the orb
swarm (6%); no half second held a swing of 10%. NOT YET MEASURED: the frame rate on a GPU (the rig lost its GPU to
software rendering that afternoon), and neither source under the bright looks. No loops and no texture reads, so both run as a BACK too.
"""
from mixer import _indent

CYAN = "float3(0.0, 0.847, 1.0)"
PINK = "float3(1.0, 0.184, 0.627)"
WHITE = "float3(1.0, 1.0, 1.0)"

NEEDS = {
    # bf_ln(d, w): a glowing line, d from its middle: full inside 0.4 w, gone at w, a glow out to 8 w
    # bf_bm: the same for the beam, with a wider, brighter glow; bf_hex: a hexagon's size at p (upright sides)
    "bf_ink": """float bf_ln(float d, float w)
{
    float g = saturate(1.0 - d / (w * 8.0));
    return max(smoothstep(w, w * 0.4, d), 0.42 * g * g);
}
float bf_bm(float d, float w)
{
    float g = saturate(1.0 - d / (w * 8.0));
    return max(smoothstep(w, w * 0.4, d), 0.50 * g * g);
}
float bf_hex(float2 p)
{
    p = abs(p);
    return max(dot(p, float2(0.5, 0.8660254)), p.x);
}
""",
    # the clocks: bf_pp() bars into the phrase (0..16), bf_beats() the beat count, bf_phr() the phrase count; bf_en()
    # 0 in a breakdown, 1 while the tune runs; bf_dr() 1 for two seconds from a drop, gone after four and a half;
    # bf_on(b) how far a thing that comes in at b bars into the phrase is on (all of them on the drop, none in a
    # breakdown); bf_sd() seconds since the drop (99 before the first)
    "bf_clock": """float bf_pp()
{
    float k = q2 - q1;
    return bt_lock > 0.0 ? bt_phrasepos : (k - 64.0 * floor(k / 64.0)) * 0.25;
}
float bf_beats()
{
    return bt_lock > 0.0 ? bt_beats : q2 - q1;
}
float bf_phr()
{
    return bt_lock > 0.0 ? floor((bt_beats - bt_phrasepos * 4.0) / 64.0 + 0.5) : floor((q2 - q1) / 64.0);
}
float bf_en()
{
    return smoothstep(0.35, 0.85, q22);
}
float bf_dr()
{
    return smoothstep(0.02, 0.18, q23);
}
float bf_on(float b)
{
    return max(saturate((bf_pp() - b) * 2.0) * bf_en(), bf_dr());
}
float bf_sd()
{
    return -1.154 * log(max(q23, 0.0001)) * step(0.5, q24) + 99.0 * step(q24, 0.5);
}
""",
    # the motion clocks: bf_t() beats, never still; bf_bp() beats into the bar; bf_bar() the bar's number;
    # bf_rnd(n, k) a draw 0..1 for count n (k: which draw); bf_sv(k) this bar's draw, eased in from last bar's
    "bf_time": """float bf_t()
{
    return bt_lock > 0.0 ? bt_beats : q11 * 2.9;
}
float bf_bp()
{
    return bt_lock > 0.0 ? bt_barpos : frac(q11 * 0.725) * 4.0;
}
float bf_bar()
{
    return floor((bf_t() - bf_bp()) * 0.25 + 0.5);
}
float bf_rnd(float n, float k)
{
    float m = frac((n - 256.0 * floor(n / 256.0) + k * 57.0) * 0.1031);
    m *= m + 33.33;
    return frac((m + m) * m);
}
float bf_sv(float k)
{
    float b = bf_bar();
    return lerp(bf_rnd(b - 1.0, k), bf_rnd(b, k), smoothstep(0.0, 1.0, bf_bp()));
}
""",
    # Kept light (9 Dec: the first swarm, ten orbs each worked out in two formations and eight flying hexagons, ran
    # at a third of the reticle's speed on the Iris Xe rig): five orbs, mirrored left to right by the caller (p.x is
    # abs), one formation at a time, and the hexagons flying at the camera are one tunnel worked out once.
    # bf_form: where orb i of five stands in formation f (ring, spiral, wing, figure of eight) at beat t; z its depth.
    # bf_orb: orb i of the swarm at p. fm: the formation, its size (it draws in to the middle and out again as it
    # re-forms), the beat; kk: the kick's burst, the kick count (the lot for which way it is thrown), how many are
    # lit, the chase's beat; big: 0..1, how swollen. x: disc and glow, y: the white-hot middle.
    "bf_fly": """float3 bf_form(float f, float i, float t)
{
    float a = i * 1.2566 + t * 0.39;
    float3 o = float3(0.215 * cos(a), 0.16 * sin(a), sin(a));
    if (f > 2.5)
    {
        o = float3(0.31 * sin(a), 0.125 * sin(2.0 * a), cos(a));
    }
    else if (f > 1.5)
    {
        o = float3((i + 0.5) * 0.085, 0.24 * ((i + 0.5) * (i + 0.5) * 0.0494 - 0.45) * (0.72 + 0.28 * cos(t * 0.7854)) + 0.03 * sin(t * 1.5708 - i * 0.9), sin(t * 0.7854 - i * 0.9));
    }
    else if (f > 0.5)
    {
        o = float3((0.05 + 0.04 * i) * cos(a * 1.5), (0.05 + 0.04 * i) * sin(a * 1.5), i * 0.5 - 1.0);
    }
    return o;
}
float2 bf_orb(float2 p, float i, float3 fm, float4 kk, float big)
{
    float3 o = bf_form(fm.x, i, fm.z);
    float h = bf_rnd(kk.y, i + 20.0);
    float2 at = float2(o.x, o.y) * fm.y * (1.0 + 0.15 * big) * (1.0 + 0.55 * kk.x) + float2(h - 0.3, frac(h * 7.31) - 0.5) * 0.16 * kk.x;
    float hd = floor(kk.w) - 5.0 * floor(floor(kk.w) / 5.0);
    float hv = step(abs(i - hd), 0.5) * (1.0 - 0.5 * frac(kk.w));
    float tl = step(abs(i - hd + 1.0 - 5.0 * step(hd, 0.5)), 0.5) * 0.5 * (1.0 - frac(kk.w));
    float ob = max(max(step(i + 0.5, kk.z) * 0.68, hv), tl);
    float orad = 0.024 * (1.0 + 0.30 * o.z) * (1.0 + 0.12 * kk.x) * (1.0 + 1.2 * big);
    float od = length(p - float2(abs(at.x), at.y));
    float og = saturate(1.0 - od / (orad * 1.7));
    float oi = max(ob * max(smoothstep(orad, orad * 0.45, od), 0.40 * og * og), 0.30 * bf_ln(abs(od - orad), 0.0013));
    return float2(oi, ob * smoothstep(orad * 0.55, orad * 0.15, od));
}
""",
}
NEED_DEPS = {"bf_fly": ["bf_ink", "rot", "bf_time"]}

RETICLE = """float pp = bf_pp();
float en = bf_en();
float dr = bf_dr();
float t = bf_t();
float bp = bf_bp();
float mv = max(en, dr);
float kp = sqrt(max(q1, 0.0));
float sp = sqrt(max(q19, 0.0));
float sdir = 1.0 - 2.0 * step(0.5, frac(q20 * 0.5));
float kl = q2 - q1;
float sl = q20 - q19;
float w = 0.0016;
float2 jit = (float2(bf_rnd(q28, 1.0), bf_rnd(q28, 2.0)) - float2(0.5, 0.5)) * 0.010 * q21;
float2 p = c + float2(0.014 * sin(t * 0.196) + 0.022 * sdir * q19, 0.009 * sin(t * 0.131 + 1.0)) + jit;
p = bc_rot(p, 0.05 * sin(t * 0.0982) + 0.07 * sdir * sp) / (1.0 + 0.09 * kp + 0.03 * sin(t * 0.3927));
float R0 = 0.118;
float R = R0 * (1.0 + 0.06 * q1);
float r = length(p);
float a = atan2(p.y, p.x);
float am = atan2(abs(p.x), -p.y);
float g1 = smoothstep(0.10, 0.16, abs(frac((a + 0.20 * t + 0.35 * kl) * 0.47746) - 0.5) * 2.0);
float icy = g1 * bf_ln(abs(r - R), w * (1.0 + 0.5 * q1));
float2 xp = bc_rot(p, 0.7854 * (bf_phr() + smoothstep(0.0, 0.5, pp)) + 0.30 * sdir * sp + 0.12 * sin(t * 0.7854));
float xo = R * (1.19 + 0.9 * (1.0 - smoothstep(0.0, 1.0, pp)) * mv + 0.25 * kp);
icy = max(icy, bf_ln(min(abs(xp.x), abs(xp.y)), w) * smoothstep(R * 0.16, R * 0.24, r) * smoothstep(xo, xo - 0.012, r));
icy = max(icy, bf_ln(r, w * 1.4));
float g5 = bf_on(8.0);
float g7 = max(bf_on(12.0), q25 * en);
float t12 = abs(frac((a - 0.0982 * t - 0.2618 * kl) * 1.9099) - 0.5) * 0.5236 * r;
float t36 = abs(frac((a + 0.0654 * t + 0.0873 * sl) * 5.7296) - 0.5) * 0.17453 * r;
icy = max(icy, bf_on(4.0) * bf_ln(t12, w) * step(R * 1.07, r) * step(r, R * (1.21 + 0.07 * q21)));
icy = max(icy, 0.8 * bf_on(6.0) * bf_ln(t36, w * 0.8) * step(R * 1.07, r) * step(r, R * 1.13));
float g2 = smoothstep(0.16, 0.22, abs(frac((a - 0.13 * t - 0.26 * sl) * 0.63662) - 0.5) * 2.0);
float g3 = smoothstep(0.22, 0.28, abs(frac((a + 0.42 * t) * 0.31831) - 0.5) * 2.0);
icy = max(icy, 0.85 * g5 * g2 * bf_ln(abs(r - R0 * 1.66), w));
icy = max(icy, 0.85 * g7 * g3 * bf_ln(abs(r - R * 0.5), w));
float ra = R0 * (1.36 + 1.3 * (1.0 - smoothstep(0.0, 1.0, pp)));
float sa = 0.42 + 0.30 * q19;
float d1 = abs(frac((a + 0.06 * t + 2.2 * (bf_sv(1.0) - 0.5) * mv) * 0.31831 + 0.5) - 0.5) * 3.1416;
float ipk = bf_on(0.0) * bf_ln(abs(r - ra), w) * smoothstep(sa, sa - 0.04, d1);
float sb = 0.40 + 0.16 * sin(3.1416 * pp);
float d2 = abs(frac((a - 0.085 * t - 2.2 * (bf_sv(2.0) - 0.5) * mv) * 0.31831) - 0.5) * 3.1416;
ipk = max(ipk, bf_on(10.0) * bf_ln(abs(r - R0 * (1.85 + 0.07 * sin(t * 0.7854))), w) * smoothstep(sb, sb - 0.04, d2));
float fill = max(saturate((pp - 2.0) / 6.0) * en, dr);
float dx = (a + 0.0491 * t + 0.25 * q4) * 6.3662;
float wv = 0.5 + 0.5 * sin(floor(dx) * 0.94248 - t * 3.1416);
float da = (frac(dx) - 0.5) * 0.15708 * r;
float iwh = bf_on(2.0) * (0.55 + 0.45 * wv) * (0.75 + 0.25 * q21) * bf_ln(length(float2(da, r - R0 * (2.05 + 0.10 * wv))), 0.0022 + 0.0024 * wv) * step(am, 3.1416 * fill + 0.001);
float bl = max(en * (0.40 + 0.60 * saturate(pp / 6.0)), dr);
float hl = lerp(0.07, 0.64, bl);
float2 pb = bc_rot(p, (0.10 * sin(t * 0.3927) + 0.5 * (bf_sv(3.0) - 0.5)) * mv + 0.03 * sin(t * 0.19));
float by = pb.y - 0.03 * sin(t * 0.7854) * mv;
float off = g5 * (0.048 + 0.014 * sin(6.2832 * pp));
float fa = g5 * (0.04 + 0.30 * bf_rnd(bf_bar(), 4.0)) * (0.5 - 0.5 * cos(1.5708 * bp));
float wb = 0.0022 * (1.0 + 0.35 * dr);
float bm = max(bf_bm(abs(abs(by) - off - abs(pb.x) * tan(fa)) * cos(fa), wb), g7 * bf_bm(abs(by), wb));
iwh = max(iwh, (0.30 + 0.70 * bl) * bm * smoothstep(hl, hl * 0.80, abs(pb.x)));
float td = bf_sd();
iwh = max(iwh, saturate(1.0 - td / 0.9) * bf_ln(min(abs(r - R0 - td * 0.55), abs(r - R0 - td * 0.30)), w * 1.4));
float sj = floor(am * 2.8648);
float sd = abs(frac(am * 2.8648) - 0.5) * 0.34907 * r;
float sln = R0 * 1.32 + (0.05 + 0.10 * frac(sj * 0.5) + 0.025 * sin(sj * 1.9 - t * 1.5708)) * (0.55 + 0.75 * kp) * max(0.5 + 0.5 * saturate(pp / 8.0), 1.2 * dr);
iwh = max(iwh, 0.92 * max(bf_on(4.0), dr) * smoothstep(0.0075, 0.0050, sd) * step(R0 * 1.32, r) * smoothstep(sln, sln - 0.008, r));
float2 ap = abs(p);
float al = ap.x * 0.9287 + ap.y * 0.3709;
float rd = 0.003 + 0.030 * al;
float dd = length(float2(ap.y * 0.9287 - ap.x * 0.3709, al * (frac(log(max(al, 0.001)) * 4.0 - t * 1.5) - 0.5) * 0.25));
float gl = saturate(1.0 - dd / (rd * 2.5));
icy = max(icy, max(bf_on(2.0), dr) * smoothstep(0.05, 0.12, al) * max(smoothstep(rd, rd * 0.5, dd), 0.35 * gl * gl));
al = ap.x * 0.5403 + ap.y * 0.8415;
rd = 0.003 + 0.030 * al;
dd = length(float2(ap.y * 0.5403 - ap.x * 0.8415, al * (frac(log(max(al, 0.001)) * 4.0 - t * 1.5 + 0.5) - 0.5) * 0.25));
gl = saturate(1.0 - dd / (rd * 2.5));
ipk = max(ipk, g5 * smoothstep(0.05, 0.12, al) * max(smoothstep(rd, rd * 0.5, dd), 0.35 * gl * gl));
s = CYAN * icy;
s = max(s, PINK * ipk);
s = max(s, WHITE * iwh);
"""

ORBROW = """float pp = bf_pp();
float en = bf_en();
float dr = bf_dr();
float t = bf_t();
float br = bf_bar();
float bp = bf_bp();
float hbr = br * 2.0 + step(2.0, bp);
float big = max(bf_on(6.0), dr);
float mv = max(en, dr);
float kp = sqrt(max(q1, 0.0));
float sp = sqrt(max(q19, 0.0));
float sdir = 1.0 - 2.0 * step(0.5, frac(q20 * 0.5));
float kl = q2 - q1;
float sl = q20 - q19;
float w = 0.0016;
float2 jit = (float2(bf_rnd(q28, 1.0), bf_rnd(q28, 2.0)) - float2(0.5, 0.5)) * 0.010 * q21;
float2 p = c + float2(0.012 * sin(t * 0.196) + 0.024 * sdir * q19, 0.008 * sin(t * 0.131 + 1.0)) + jit;
p = bc_rot(p, 0.06 * sin(t * 0.0982) + 0.06 * sdir * sp);
float r = length(p);
float hb = bf_beats() * (1.0 + step(0.5, q25));
float nl = max((1.0 + floor(pp * 0.3)) * en, 5.0 * dr);
float f1 = hbr + 2.0 * step(0.5, bf_rnd(hbr, 9.0));
float f0 = hbr - 1.0 + 2.0 * step(0.5, bf_rnd(hbr - 1.0, 9.0));
float e = bp - 2.0 * step(2.0, bp);
float fs = lerp(f0, f1, step(0.25, e));
float3 fm = float3(fs - 4.0 * floor(fs / 4.0), 0.15 + 0.85 * smoothstep(0.0, 1.0, abs(min(e, 0.5) - 0.25) * 4.0), t);
float4 kk = float4(kp, q2, nl, hb);
float2 pm = float2(abs(p.x), p.y);
float2 o1 = bf_orb(pm, 0.0, fm, kk, big);
o1 = max(o1, bf_orb(pm, 2.0, fm, kk, big));
o1 = max(o1, bf_orb(pm, 4.0, fm, kk, big));
float2 o2 = bf_orb(pm, 1.0, fm, kk, big);
o2 = max(o2, bf_orb(pm, 3.0, fm, kk, big));
float pk = 1.0 + 0.10 * kp;
float2 oc = (0.03 + 0.03 * mv) * float2(cos(t * 0.7854), sin(t * 0.7854));
float h1 = saturate(max(max(q19 * 1.1, max(0.22, 0.5 * bf_on(4.0))), dr));
float h2 = max(bf_on(8.0) * (0.45 + 0.55 * q19), max(q25 * en, dr));
float h3 = max(bf_on(6.0) * (0.45 + 0.55 * q19), dr);
float hx = bf_hex(bc_rot(p - oc, 0.26 * t + 0.5236 * sl));
float icy = h1 * bf_ln(abs(hx - 0.135 * pk), w);
float ipk = h2 * bf_ln(abs(bf_hex(bc_rot(p + oc, -0.17 * t - 0.2618 * kl)) - 0.185 * pk), w);
float ns = max(1.0 + floor(2.99 * bf_rnd(br, 6.0)), 3.0 * dr);
float sa = atan2(p.y, p.x) - 0.196 * t - 3.0 * (bf_sv(5.0) - 0.5);
float sk = floor(sa * 0.95493 + 0.5);
float2 sq = r * float2(cos(sa - sk * 1.0472), sin(sa - sk * 1.0472)) - float2(0.20 * (1.0 + 0.06 * kp + 0.5 * dr), 0.0);
icy = max(icy, h3 * step(sk - 3.0 * floor(sk / 3.0) + 0.5, ns) * bf_ln(abs(bf_hex(bc_rot(sq, -0.39 * t)) - 0.055 * pk), w));
float dens = max(lerp(0.45, 0.88, en), dr);
float tg = max(0.25 + 0.65 * bf_on(2.0), dr);
float tn = floor(log(max(r, 0.0005) * 0.93) * 1.8846 - t + 0.5);
float tsz = exp((tn + t) * 0.5306);
float2 tq = abs(bc_rot(p, bf_rnd(tn, 4.0) * 1.0472 + (step(0.5, bf_rnd(tn, 3.0)) * 2.0 - 1.0) * 0.5 * (tn + t)));
float tlit = tg * step(bf_rnd(tn, 5.0), dens) * smoothstep(0.03, 0.09, tsz);
float tun = tlit * bf_ln(abs(bf_hex(tq) - tsz), w * (1.0 + 0.6 * big));
float trd = 0.10 * tsz;
float tod = min(length(tq - tsz * float2(1.0, 0.57735)), length(tq - tsz * float2(0.0, 1.1547)));
float tog = saturate(1.0 - tod / (trd * 1.7));
float tri = tlit * step(bf_rnd(tn, 6.0), 0.25 + 0.75 * dens) * max(smoothstep(trd, trd * 0.45, tod), 0.40 * tog * tog);
float tpar = step(0.25, frac(tn * 0.5));
icy = max(icy, max(tun * (1.0 - tpar), tri * tpar));
ipk = max(ipk, max(tun * tpar, tri * (1.0 - tpar)));
float td = bf_sd();
float iwh = saturate(1.0 - td / 0.9) * bf_ln(min(abs(hx - 0.135 - td * 0.55), abs(hx - 0.135 - td * 0.30)), w * 1.4);
s = PINK * max(o1.x, ipk);
s = max(s, CYAN * max(o2.x, icy));
s = max(s, WHITE * max(iwh, 0.85 * max(o1.x * o1.y, o2.x * o2.y)));
"""


def _inks(code):
    return _indent(code.replace("CYAN", CYAN).replace("PINK", PINK).replace("WHITE", WHITE))


SOURCES = {
    "reticle": dict(label="Reticle",
                    about="a cyan targeting ring and crosshair, a white beam that tilts and fans, a sunburst of thick spokes and dotted rays at warp speed, all turning; it builds through the phrase",
                    origin="new (Bangface main-stage screens)", needs=["bf_ink", "bf_clock", "bf_time", "rot"], code=_inks(RETICLE)),
    "orbrow": dict(label="Orb swarm",
                   about="fat pink and cyan LED orbs in formations that keep re-forming and burst on the kick, in a tunnel of neon hexagons flying at the camera",
                   origin="new (Bangface main-stage screens)", needs=["bf_ink", "bf_clock", "bf_time", "bf_fly", "rot"], code=_inks(ORBROW)),
}

# ================================================================= PALETTE
# A gradient map goes by brightness, and a stop may be no brighter than its place on the scale (check_palette). Six
# stops, a fifth apart: the first two are black, so anything under a fifth of white stays black; then dim cyan, cyan
# (its own brightness is 0.61, so 0.6 is the lowest place it fits), hot pink and white. Cyan lines stay cyan all the way
# down their glow, and anything white-hot gets a pink and then a cyan fringe. A pink line (brightness 0.48) lands in
# the cyan part: under this palette the two sources above show cyan and white with pink only round the hot parts
# ("original" shows them in their own three inks).
PALETTES = {
    "bangface": dict(label="Bangface", about="black, cyan, hot pink and white: neon inks, the darks left black",
                     origin="new (Bangface main-stage screens)",
                     stops=[(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.55, 0.65), (0.0, 0.83, 0.98), (1.0, 0.184, 0.627),
                            (1.0, 1.0, 1.0)]),
}
