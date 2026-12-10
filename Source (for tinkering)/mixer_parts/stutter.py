"""Stutter cut (9 Dec 2026): a stutter-cut camera, for the hard-cut energy of the Bangface weekender's screens (the
owner's phone clips: about 4.5 hard cuts a second in the drops, a third of them held for one frame at 30 fps, the
picture jumping between framings: close, rotated, mirrored, offset). A treatment, not a source.

  FOLD
    stutter    While the tune runs the whole picture hard-cuts to a new framing on a grid of the beat clock: on the beat
               as the energy (q22) comes up through 0.5, on the eighths from 0.7, on the sixteenths from 0.9 and for the
               first sixteen capped flashes after a drop (about 8 s), where about a third of the beats go double time
               (32nds). A hash of the step's number picks the framing: the plain frame ("home": 62% of the steps at
               moderate energy, 48% at full, 28% in the drop), or one of: flipped left-right, upside down, turned 180,
               2 x 2 mirrored tiles (a 4-way mirror), 3 x 3 mirrored tiles, a 2-way mirror (two squeezed copies side
               by side), turned 15-90 degrees and pulled back 2-2.6x, turned 90 and tiled, or offset (wrapped round).
               No easing: the framing is a step function of the clock. It runs only while the tune does: energy at
               0.5 or more and a kick in the last 1.6 s, or a drop still ringing (q23, about 4 s). Otherwise it does
               nothing at all, so the drop lands. The drop's window (the 8 s) only counts while the tune runs: counted
               in capped flashes alone it never ended in a breakdown, where there are none (first take, 9 Dec). With
               no tempo yet the steps are the kicks and snares (and the hats in the drop).

FLASH RULE: why there is no close-up. Nothing here touches the brightness (bright is left alone) and nothing is added to
the feedback (a fold only moves where the look reads). What can change the whole screen's mean is the framing itself,
so every framing shows all of the picture, each part of it as often as any other: a flip or a 180 turn is the same
picture; the mirrored tiles show all of it four or nine times; the 2-way mirror shows all of it twice (squeezed, not
one half twice); the offset wraps round (a seam, but every column once); the quarter turn is tiled about three times;
only the other turns are approximate (pulled back 2x and more and mirror-wrapped, so each part shows four to six
times, give or take one). A close-up cannot do that: it magnifies one part of the picture over the whole screen, and
with it the small things the kick, snare and hats are allowed to drive. Measured 9 Dec on errortext (mean 5% of white,
most of it in one graphic) with flashcount.py's rule: a 2-4x close-up, even stepping on the capped channel only, with
a half-picture mirror and a mirror-wrapped offset on the sixteenths: 4 flashes a second, swings up to 61% of white;
the same with a 1.25-1.6x punch-in: 3 a second, swings up to 20%; without the fold: none. So no close-up, and no
"stutterx" (4-8x close-ups): they cannot be had inside the rule.
Everything wraps, by mirroring or round, so no border ever shows.

No textures, no words, no exports.

THE TEAR WINDOW (10 Dec 2026, mixer.py SMOOTH ACTION). Benji: "the tearing is getting a bit jarring on the eyes after
long periods", "tears are cool for emphasis but not all the time". The cuts above now happen only inside the tear
window (the drop's first beat or so and the phrase's last bar), and of the steps that would cut there only the share
mx_tear_cut() lets through (mixer.TEAR_AMOUNT). The rest of the time the fold holds one framing and moves it smoothly:
every two bars it eases (over two beats) to a new pull-back (none half the time, else 1.4x, or 2x: the 2 x 2 mirrored
tiles) and a new lean (up to 20 degrees either way), mirrored at the edges as the cut framings are. Still in a
breakdown, as before.
"""

GEOMS = {
    # the whole picture hard-cut between framings on the beat clock's sixteenths; nothing in a breakdown
    "stutter": dict(label="stutter cut", about="hard cuts between framings (flipped, turned, mirrored, tiled, offset) on the drop's first beat and in the phrase's last bar; between them one framing that eases to a new pull-back and lean every two bars; still in a breakdown",
                    origin="new (the Bangface weekender's screens)", needs=["hash", "rot", "mx_since", "mx_tear"],
                    code="""    float st_e = q22;
    float st_run = step(0.5, st_e) * step(mx_since_kick(), 1.6);
    float st_dw = max(step(q30, 15.5) * st_run, step(0.03, q23));
    float st_act = max(st_run, st_dw);
    float st_sr = max(1.0 + step(0.7, st_e) + 2.0 * step(0.9, st_e), 4.0 * st_dw);
    float st_bb = floor(bt_beats);
    st_bb = st_bb - 256.0 * floor(st_bb / 256.0);
    st_sr = st_sr * (1.0 + st_dw * step(bc_hash(float2(st_bb, 3.7 + q12)), 0.35));
    float st_n = bt_lock > 0.0 ? floor(bt_beats * st_sr) : q2 + q20 + st_dw * q28;
    st_n = st_n - 1024.0 * floor(st_n / 1024.0);
    float st_h0 = bc_hash(float2(st_n, 1.3 + q12));
    float st_h1 = bc_hash(float2(st_n, 5.9 + q12));
    float st_h2 = bc_hash(float2(st_n, 9.1 + q12));
    float st_h3 = bc_hash(float2(st_n, 13.7 + q12));
    float st_on = st_act * step(0.62 - 0.14 * step(0.9, st_e) - 0.20 * st_dw, st_h0) * mx_tear_cut(st_n);
    float st_k = floor(st_h1 * 9.999);
    float st_fx = step(abs(st_k - 0.0), 0.5) + step(abs(st_k - 2.0), 0.5);
    float st_fy = step(abs(st_k - 1.0), 0.5) + step(abs(st_k - 2.0), 0.5);
    float st_t2 = step(abs(st_k - 3.0), 0.5);
    float st_t3 = step(abs(st_k - 4.0), 0.5);
    float st_k2 = step(abs(st_k - 5.0), 0.5);
    float st_rt = step(5.5, st_k) * step(st_k, 7.5);
    float st_of = step(abs(st_k - 8.0), 0.5);
    float st_r9 = step(8.5, st_k);
    float st_sg = step(0.5, st_h3) * 2.0 - 1.0;
    float st_ang = st_rt * 0.2618 * (1.0 + floor(st_h2 * 5.999)) * st_sg + st_r9 * 1.5708 * st_sg;
    float st_sc = 1.0 + st_t2 + 2.0 * st_t3 + st_rt * (1.0 + 0.6 * st_h3) + st_r9 * 0.7778;
    float2 st_off = st_of * float2((0.2 + 0.3 * st_h2) * st_sg, (st_h3 - 0.5) * 0.6);
    float2 st_p = u - float2(0.5, 0.5);
    st_p.x = st_p.x * (1.0 - 2.0 * st_fx);
    st_p.y = st_p.y * (1.0 - 2.0 * st_fy);
    st_p = bc_rot(st_p * aspect.xy, st_ang) / aspect.xy * st_sc + st_off;
    st_p.x = st_p.x * (1.0 + st_k2);
    float2 st_m = float2(1.0, 1.0) - abs(frac((st_p + float2(0.5, 0.5)) * 0.5) * 2.0 - float2(1.0, 1.0));
    st_m = lerp(st_m, frac(st_p + float2(0.5, 0.5)), st_of);
    float st_b2 = floor(bt_bars * 0.5 + 0.25);
    float st_e2 = smoothstep(0.0, 2.0, (bt_bars - 2.0 * st_b2) * 4.0 + bt_barpos);
    float st_g0 = bc_hash(float2(st_b2 - 1.0, 17.3 + q12));
    float st_g1 = bc_hash(float2(st_b2, 17.3 + q12));
    float st_sm = saturate((st_e - 0.45) * 5.0);
    float st_zs = lerp(step(0.5, st_g0) * (0.4 + 0.6 * step(0.8, st_g0)), step(0.5, st_g1) * (0.4 + 0.6 * step(0.8, st_g1)), st_e2) * st_sm;
    float st_as = lerp(step(0.35, frac(st_g0 * 5.3)) * (frac(st_g0 * 9.7) - 0.5), step(0.35, frac(st_g1 * 5.3)) * (frac(st_g1 * 9.7) - 0.5), st_e2) * 0.7 * st_sm;
    float2 st_q = bc_rot((u - float2(0.5, 0.5)) * aspect.xy, st_as) / aspect.xy * (1.0 + st_zs);
    float2 st_hd = float2(1.0, 1.0) - abs(frac((st_q + float2(0.5, 0.5)) * 0.5) * 2.0 - float2(1.0, 1.0));
    u = lerp(st_hd, st_m, st_on);
"""),
}
