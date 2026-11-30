"""Mixer parts: the movement and feedback of the pack's best feedback presets, as MOTIONS (warp: what happens to the
last frame under the source) and, where a preset's character is really a fold of the finished picture, as GEOMS
(comp: where the look reads the buffer). 27 Nov 2026, after the Denon test ("take the winners and work on those").

These keep THE PART CONTRACT at the top of mixer.py: only the shared q-variables, no per-frame code, no textures.
Feedback never gains above 1: a motion either keeps max(source, faded last frame) or moves towards the source, so a
dark source stays dark; it fades with mixer.py's 8-bit-safe mx_to / mx_fade and reads the last frame with mx_prev
(black off the screen). The folds lurch on every kick with mx_kicks() (q2 - q1, the kick count eased). Each part sits
in its own block, so the locals' prefixes (mh_, lq_, ...) are no longer needed, only kept.
"""

MOTIONS = {
    # 35 Liquid Mosh, the datamosh scene: the screen in 16 x 9 blocks, each dragging its part of the last frame its
    # own way (new directions on every capped flash, faster when the tune is going); the picture only bleeds back in,
    # mostly where it is bright; on a capped flash about half the blocks snap back to the picture and a few swap
    # their colour channels; a snare refreshes a scatter of blocks.
    "mosh": dict(label="datamosh", about="the picture dragged about in blocks, re-cut on every flash, bleeding back in",
                 origin="35 Liquid Mosh", needs=["hash", "mx_to"], code="""    float2 mh_b = floor(uv * float2(16.0, 9.0));
    float2 mh_d = (float2(bc_hash(mh_b + float2(q10, 0.0)), bc_hash(mh_b + float2(q10, 7.0))) - float2(0.5, 0.5)) * (0.008 + 0.012 * q22);
    float3 mh_p = tex2D(sampler_main, uv - mh_d).xyz;
    float mh_k = 0.03 + 0.18 * dot(s, float3(0.3, 0.55, 0.15));
    mh_k = max(mh_k, step(0.55, bc_hash(mh_b + float2(q10, 5.0))) * step(0.5, q9) * 0.85);
    mh_k = max(mh_k, step(0.82, bc_hash(mh_b + float2(q20, 3.0))) * step(0.5, q19) * 0.7);
    col = mx_to(mh_p, s, mh_k);
    col = lerp(col, col.zxy, step(0.93, bc_hash(mh_b + float2(q10, 9.0))) * step(0.9, q9));
"""),
    # 35 Liquid Mosh, the first scene: the last frame swirling in a slow liquid (a curl flow, so nothing bunches up),
    # sinking a little, a few blocks smearing off on their own; the picture melts into it rather than sitting on top.
    # kick: the liquid jolts. energy: it flows faster.
    "liquid": dict(label="liquid", about="the picture melting into a swirling liquid, a few blocks smearing off",
                   origin="35 Liquid Mosh", needs=["hash", "mx_to"], code="""    float lq_t = q11 * 0.6;
    float lq_a = sin(c.x * 9.0 + lq_t);
    float lq_b = sin(c.y * 11.0 - lq_t * 0.8);
    float lq_e = cos(c.x * 17.0 - c.y * 13.0 + lq_t * 1.4);
    float2 lq_v = float2(11.0 * lq_a * cos(c.y * 11.0 - lq_t * 0.8) - 6.5 * lq_e, -9.0 * cos(c.x * 9.0 + lq_t) * lq_b - 8.5 * lq_e);
    lq_v *= 0.00022 * (0.6 + 0.6 * q22 + 2.0 * q1);
    float2 lq_bl = floor(uv * float2(12.0, 8.0));
    float lq_h = bc_hash(lq_bl + float2(floor(q11 * 3.0), 0.0));
    lq_v += (float2(bc_hash(lq_bl + float2(1.0, 0.0)), bc_hash(lq_bl + float2(0.0, 1.0))) - float2(0.5, 0.5)) * 0.010 * step(0.86, lq_h);
    float3 lq_p = tex2D(sampler_main, uv - (lq_v + float2(0.0, 0.0012)) / aspect.xy).xyz;
    col = mx_to(lq_p, s, 0.035 + 0.12 * dot(s, float3(0.3, 0.55, 0.15)));
"""),
    # 39 Slogan Meltdown: the picture printed crisp a third at a time, one band of the screen per capped flash, and
    # melting as liquid in between, so each band has melted for a different time; a drop reprints everything and
    # turns gravity over. kick: the liquid jolts. energy: it runs faster.
    "meltdown": dict(label="meltdown", about="printed crisp one band per flash, melting as liquid in between; gravity flips on a drop",
                     origin="39 Slogan Meltdown, 35 Liquid Mosh", needs=["mx_to"], code="""    float md_g = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float md_t = q11 * 0.9;
    float2 md_v = float2(sin(c.y * 21.0 + md_t) + 0.6 * sin(c.y * 47.0 - c.x * 9.0 - md_t * 1.3), 0.5 * cos(c.x * 19.0 - md_t) + 0.4 * cos(c.x * 41.0 + c.y * 15.0 + md_t * 0.7));
    md_v = md_v * (0.0012 + 0.0012 * q22 + 0.0035 * q1) + float2(0.0, (0.0016 + 0.0016 * q22) * md_g);
    float3 md_p = tex2D(sampler_main, uv - md_v / aspect.xy).xyz;
    float md_band = floor(uv.y * 3.0);
    float md_hit = step(abs(md_band - (q10 - 3.0 * floor(q10 / 3.0))), 0.5);
    col = mx_to(md_p, s, saturate(0.012 + md_hit * 0.9 * step(0.3, q9) + 0.92 * step(0.9, q23)));
"""),
    # 25 Y2K Industrial Meltdown: CRT burn-in. Only the bright parts of the picture leave trails, rushing outwards
    # (or, after every other drop, inwards), fading through phosphor green and cut off sharp when they get dim; the
    # trails roll a little on the scan lines with the hats. capped flash: they rush harder. The trails are no brighter
    # than 0.6 (cut off at a quarter, so they last as long as before): full-bright burn-in on dancefloor measured 3
    # flashes a second (29 Nov), as did ghosts and the uncapped pressure and chladni echoes.
    "phosphor": dict(label="phosphor burn-in", about="bright parts leave CRT burn-in trails fading through phosphor green",
                     origin="25 Y2K Industrial Meltdown", needs=["mx_prev"], code="""    float ph_d = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float2 ph_c = c * (1.0 - ph_d * (0.012 + 0.015 * q9));
    ph_c.x += 0.004 * q21 * sin(c.y * 160.0 + q11 * 13.0);
    float3 ph_p = mx_prev(ph_c);
    ph_p *= min(1.0, 0.60 / max(max(ph_p.x, ph_p.y), max(ph_p.z, 0.001))) * 0.925;
    ph_p *= smoothstep(0.18, 0.25, max(ph_p.x, max(ph_p.y, ph_p.z)));
    ph_p = lerp(ph_p, float3(0.25, 1.0, 0.45) * dot(ph_p, float3(0.40, 0.45, 0.15)) * 1.2, 0.25);
    col = max(s, ph_p);
"""),
    # 38 Hazard Halo: red and cyan ghost copies of the picture, thrown out to the sides by every snare (and a little
    # by every capped kick), stacking further out with each hit and fading; they drift on outwards between hits.
    # The ghosts are no brighter than 0.55, like the trails.
    "ghosts": dict(label="red-cyan ghosts", about="every snare throws red and cyan ghost copies out to the sides",
                   origin="38 Hazard Halo", needs=["mx_prev"], code="""    float gh_o = 0.0007 + 0.034 * step(0.9, q19) + 0.012 * step(0.97, q1);
    float3 gh_a = mx_prev(c + float2(gh_o, 0.0));
    float3 gh_b = mx_prev(c - float2(gh_o, 0.0));
    float3 gh_p = float3(gh_a.x, gh_b.y, gh_b.z);
    gh_p *= min(1.0, 0.55 / max(max(gh_p.x, gh_p.y), max(gh_p.z, 0.001)));
    col = max(s, gh_p * 0.92 - float3(0.004, 0.004, 0.004));
"""),
    # 02 Flower of Life Pressure / 74 Metatron Pressure: the echoes of the picture swell outwards and turn, and
    # pressure waves run out through them; a big wave leaves the middle on every capped flash. The echoes are no
    # brighter than 0.5 and the flash's wave is gentle (0.018): uncapped echoes swelling over the screen, and a wave
    # that threw them all outwards at once, measured 3-6 flashes a second under teletext (29 Nov).
    "pressure": dict(label="pressure", about="echoes swelling outwards and turning, pressure waves running out through them",
                     origin="02 Flower of Life Pressure, 74 Metatron Pressure", needs=["rot", "mx_prev", "mx_fade"], code="""    float pz_r = length(c);
    float pz_w = 0.010 * sin(pz_r * 40.0 - q11 * 6.0) + 0.018 * q9 * smoothstep(0.07, 0.0, abs(pz_r - (1.0 - q9) * 0.6));
    float2 pz_c = bc_rot(c * (0.958 - pz_w), 0.012 + 0.01 * sin(q11 * 0.3));
    float3 pz_p = mx_prev(pz_c);
    pz_p *= min(1.0, 0.50 / max(max(pz_p.x, pz_p.y), max(pz_p.z, 0.001)));
    col = max(s, mx_fade(pz_p, 0.86));
"""),
    # 05 Triskele Heel Vortex: a spiral staircase of copies. On every capped flash everything already on screen jumps
    # one step out and round and shifts colour; in between it holds still, slowly fading. A drop turns the stair.
    "staircase": dict(label="staircase", about="each flash throws the copies one step out and round: a spiral staircase",
                      origin="05 Triskele Heel Vortex", needs=["rot", "mx_prev", "mx_fade"], code="""    float sc_k = step(0.9, q9);
    float sc_d = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float2 sc_c = bc_rot(c, sc_d * (0.002 + 0.30 * sc_k)) * (0.999 - 0.20 * sc_k);
    float3 sc_p = mx_prev(sc_c);
    sc_p = lerp(sc_p, sc_p.yzx, 0.35 * sc_k);
    col = max(s, mx_fade(sc_p, lerp(0.982, 0.80, sc_k)));
"""),
    # 51 Bodhran Chladni: the picture shaken off like sand on a drum skin, settling into the drum's nodal lines;
    # every snare retunes the drum and the sand runs into the new figure. Sand lying on a nodal line lasts, sand off
    # the lines dies quickly, so the figure shows. capped flash: the skin thumps (the sand jumps and runs faster).
    # hats: the grains dance. The sand is no brighter than 0.55 and the thump follows the capped flash, not every
    # kick: before, it measured 3-5 flashes a second (29 Nov).
    "chladni": dict(label="Chladni sand", about="the picture shaken off like sand, settling into a drum skin's nodal lines",
                    origin="51 Bodhran Chladni", needs=["hash", "mx_prev", "mx_fade"], code="""    float ch_n = 1.0 + floor(bc_hash(float2(q20, 1.0)) * 4.99);
    float ch_m = ch_n + 1.0 + floor(bc_hash(float2(q20, 2.0)) * 3.99);
    float2 ch_x = c * 11.22;
    float2 ch_a = float2(cos(ch_n * ch_x.x), sin(ch_n * ch_x.x));
    float2 ch_b = float2(cos(ch_m * ch_x.y), sin(ch_m * ch_x.y));
    float2 ch_e = float2(cos(ch_m * ch_x.x), sin(ch_m * ch_x.x));
    float2 ch_g = float2(cos(ch_n * ch_x.y), sin(ch_n * ch_x.y));
    float ch_f = ch_a.x * ch_b.x - ch_e.x * ch_g.x;
    float2 ch_df = float2(-ch_n * ch_a.y * ch_b.x + ch_m * ch_e.y * ch_g.x, -ch_m * ch_a.x * ch_b.y + ch_n * ch_e.x * ch_g.y);
    float2 ch_v = ch_f * ch_df / (dot(ch_df, ch_df) + 1.0) * (0.018 + 0.012 * q9);
    float ch_j = 0.004 + 0.012 * q9 + 0.003 * q21;
    float2 ch_r = float2(bc_hash(c * 97.0 + float2(frac(q11 * 7.1) * 13.0, 0.0)), bc_hash(c * 89.0 + float2(0.0, frac(q11 * 5.3) * 11.0))) - float2(0.5, 0.5);
    float3 ch_p = mx_prev(c + ch_v + ch_r * ch_j);
    ch_p = lerp(ch_p, float3(1.0, 0.88, 0.66) * dot(ch_p, float3(0.3, 0.55, 0.15)), 0.03);
    ch_p *= min(1.0, 0.55 / max(max(ch_p.x, ch_p.y), max(ch_p.z, 0.001)));
    float ch_near = smoothstep(0.30, 0.04, abs(ch_f) / (length(ch_df) + 0.6));
    col = max(s, mx_fade(ch_p, lerp(0.88, 0.99, ch_near)));
"""),
    # 118 Jet Stream: a ribbon of wind racing across the screen, meandering; whatever it crosses is torn off sideways
    # in streaks and carried round (the stream wraps). A snare sends a kink along it, a kick makes it surge, every
    # other drop it blows the other way.
    "jetstream": dict(label="jet stream", about="a meandering ribbon of wind tearing the picture off sideways in streaks",
                      origin="118 Jet Stream", needs=["mx_fade"], code="""    float js_d = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float js_kx = (0.5 - q19) * js_d;
    float js_y = 0.07 * sin(c.x * 5.0 + q11 * 0.9) + 0.035 * sin(c.x * 11.0 - q11 * 1.4 + q24 * 2.0) + 0.06 * q19 * exp(-(c.x - js_kx) * (c.x - js_kx) * 30.0);
    float js_s = (c.y - js_y) / (0.085 * (1.0 + 0.3 * q1));
    float js_core = saturate(1.0 - js_s * js_s);
    float js_v = (0.0015 + 0.012 * js_core) * (0.7 + 0.5 * q22 + 1.5 * q1) * js_d;
    float3 js_p = tex2D(sampler_main, (c - float2(js_v, -0.002 * js_s * js_core)) / aspect.xy + float2(0.5, 0.5)).xyz;
    col = max(s, mx_fade(js_p, lerp(0.86, 0.975, js_core)));
"""),
    # 03 Fairy Fort Fractal: the last frame folded through the fractal's own map (fold, invert, shift), so the picture
    # comes back as chains of inverted, mirrored copies, each generation dimmer and a shade further round the colour
    # wheel; the fractal drifts slowly, a kick zooms it, a drop deals a new one.
    "fractal": dict(label="fairy fort fractal", about="the picture repeated into a drifting fractal of inverted, mirrored copies",
                    origin="03 Fairy Fort Fractal", needs=["rot", "mx_prev", "mx_fade"], code="""    float fr_m = 2.0 + 0.3 * sin(q11 * 0.07) - 0.10 * q1;
    float2 fr_z = abs(bc_rot(c, q11 * 0.03) * fr_m);
    float2 fr_p = float2(1.15 + 0.18 * sin(q11 * 0.11 + q24 * 1.7), 0.60 + 0.10 * cos(q11 * 0.09 + q24 * 2.3));
    float3 fr_q = mx_prev((fr_z / (dot(fr_z, fr_z) + 0.0004) - fr_p) / fr_m);
    col = max(s, mx_fade(lerp(fr_q, fr_q.yzx, 0.12), 0.90));
"""),
    # 47 Tractor Beam: a beam comes down from a point near the top; whatever it lights rises up it, shrinking and
    # turning, a slow procession of copies taken up into the saucer; outside the beam the trails die fast. The beam
    # darts somewhere new on every drop. kick: everything in it jolts upward. The copies turn the beam's colour as they
    # rise; the beam itself is only a faint floor under them (taken with max, so it cannot build up in the feedback).
    "beam": dict(label="tractor beam", about="copies of the picture rising up a beam, shrinking, taken up into the saucer",
                 origin="47 Tractor Beam", needs=["hash", "rot", "mx_prev", "mx_fade"], code="""    float bm_x = lerp(0.36 * (bc_hash(float2(q24, 3.7)) - 0.5), 0.36 * (bc_hash(float2(q24 - 1.0, 3.7)) - 0.5), q23 * q23);
    float2 bm_a = float2(bm_x + 0.02 * sin(q11 * 0.7), -0.30);
    float2 bm_p = c - bm_a;
    float bm_in = smoothstep(0.012, -0.012, abs(bm_p.x) - (0.03 + bm_p.y * 0.42)) * step(0.0, bm_p.y);
    float3 bm_q = mx_prev(bm_a + bc_rot(bm_p, 0.015 * sin(q11 * 0.9)) * (1.010 + 0.025 * q1));
    bm_q = lerp(bm_q, float3(0.55, 1.0, 0.9) * dot(bm_q, float3(0.3, 0.55, 0.15)), 0.04);
    col = max(s, lerp(mx_fade(mx_prev(c), 0.80), mx_fade(bm_q, 0.97), bm_in));
    col = max(col, float3(0.04, 0.09, 0.08) * bm_in);
"""),
    # 27 Everything Melts: the screen as six tiles, each melting its own way (its own direction, a wobble that swells
    # and settles), with dark seams between them; the melts are dealt again every eighth flash and on a drop.
    # kick: every tile lurches. energy: they run faster.
    "tilemelt": dict(label="six-tile melt", about="six tiles, each melting the picture its own way, dark seams between",
                     origin="27 Everything Melts", needs=["hash", "mx_to"], code="""    float2 tm_g = floor(uv * float2(3.0, 2.0));
    float tm_h = bc_hash(tm_g + float2(floor(q10 / 8.0) + q24 * 3.0, q12 * 7.0));
    float2 tm_v = float2(cos(tm_h * 6.2832), sin(tm_h * 6.2832)) * (0.0015 + 0.0015 * q22 + 0.006 * q1);
    tm_v += 0.003 * float2(sin(c.y * 31.0 + q11 * 2.0 + tm_h * 9.0), cos(c.x * 27.0 - q11 * 1.7 + tm_h * 5.0)) * (0.5 + 0.5 * sin(q11 * 1.4 + tm_h * 6.0));
    float2 tm_q = clamp(uv - tm_v / aspect.xy, (tm_g + float2(0.016, 0.026)) / float2(3.0, 2.0), (tm_g + float2(0.984, 0.974)) / float2(3.0, 2.0));
    col = mx_to(tex2D(sampler_main, tm_q).xyz, s, 0.04 + 0.12 * dot(s, float3(0.3, 0.55, 0.15)));
    float2 tm_f = abs(frac(uv * float2(3.0, 2.0)) - float2(0.5, 0.5));
    col *= smoothstep(0.0015, 0.004, min((0.5 - tm_f.x) * 0.3333, (0.5 - tm_f.y) * 0.28125));
"""),
}

GEOMS = {
    # 36 Slogan Wormhole: the picture wrapped round a wormhole, a ring of five copies at every depth, rings flying out
    # at you and alternate rings turning against each other; the portal drifts. kick: the flight lurches on and the
    # rings click round. drop: the flight reverses.
    "wormhole": dict(label="wormhole", about="the picture lining a wormhole, rings flying at you, alternate rings counter-turning",
                     origin="36 Slogan Wormhole", needs=["mx_kicks"], code="""    float2 gw_c = (u - float2(0.5, 0.5)) * aspect.xy - float2(0.05 * sin(q11 * 0.37), 0.03 * cos(q11 * 0.29));
    float gw_r = max(length(gw_c), 0.008);
    float gw_d = lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float gw_z = -log(gw_r) * 2.2 + (q11 * 0.35 + mx_kicks() * 0.30) * gw_d;
    float gw_i = floor(gw_z);
    float gw_s = lerp(1.0, -1.0, step(0.5, frac(gw_i * 0.5)));
    float gw_t = atan2(gw_c.y, gw_c.x) * 0.7957747 + (q11 * 0.12 + mx_kicks() * 0.08) * gw_s + gw_i * 0.37;
    u = float2(0.5, 0.5) + (float2(frac(gw_t), frac(gw_z)) - float2(0.5, 0.5)) * float2(0.92, 0.66);
"""),
    # 71 Kells Wormhole (and 01 Knotwork Wormhole): flying down a tunnel whose walls are lined with the picture.
    # The far end writhes like a serpent and the tunnel changes shape every second flash (triangle, square,
    # pentagon, hexagon). kick: the flight lurches on and the tunnel twists round (01's spin). Two copies per wall and
    # small steps per kick: a 1/r tunnel magnifies its nearest section hugely, and a big lurch flipped that whole area
    # on every kick (2 flashes a second measured, 27 Nov). The far end fades to black (bright), where the walls had
    # shrunk to a fizz of aliased copies.
    "kells": dict(label="Kells tunnel", about="down a writhing tunnel lined with the picture, changing shape every second flash",
                  origin="71 Kells Wormhole, 01 Knotwork Wormhole", needs=["mx_kicks"], code="""    float2 gk_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float gk_r0 = length(gk_c) + 0.0001;
    float gk_z0 = min(0.15 / gk_r0, 4.0);
    gk_c -= float2(0.20 * sin(gk_z0 * 0.8 + q11 * 0.6), 0.12 * cos(gk_z0 * 0.6 - q11 * 0.5)) * (1.0 - saturate(gk_r0 * 2.5));
    float gk_a = atan2(gk_c.y, gk_c.x) + mx_kicks() * 0.13 + q11 * 0.05;
    float gk_n = 3.0 + floor(frac(floor(q10 * 0.5) * 0.25) * 4.0 + 0.5);
    float gk_sec = 6.2831853 / gk_n;
    float gk_f = gk_a / gk_sec - floor(gk_a / gk_sec);
    float gk_r = max(length(gk_c) * cos((gk_f - 0.5) * gk_sec) / cos(gk_sec * 0.5), 0.02);
    float gk_z = 0.15 / gk_r + q11 * 0.3 + mx_kicks() * 0.12;
    u = float2(frac(gk_f * 2.0), frac(gk_z * 2.6));
    bright *= smoothstep(0.025, 0.08, gk_r);
"""),
    # 71 Kells Wormhole, the third scene: two wormholes orbiting each other, both lined with the picture and turning
    # opposite ways, their walls meeting in a seam. kick: the flight lurches on and the orbit swings round.
    "twins": dict(label="twin wormholes", about="two wormholes lined with the picture, orbiting each other",
                  origin="71 Kells Wormhole", needs=["mx_kicks"], code="""    float2 gt_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float gt_o = q11 * 0.5 + mx_kicks() * 0.25;
    float2 gt_p = float2(0.16 * cos(gt_o), 0.07 * sin(gt_o));
    float gt_z1 = 0.11 / (length(gt_c - gt_p) + 0.0001);
    float gt_z2 = 0.11 / (length(gt_c + gt_p) + 0.0001);
    float gt_k = step(gt_z2, gt_z1);
    float2 gt_q = lerp(gt_c + gt_p, gt_c - gt_p, gt_k);
    float gt_z = min(max(gt_z1, gt_z2), 6.0) + q11 * 0.3 + mx_kicks() * 0.12;
    u = float2(frac(atan2(gt_q.y, gt_q.x) * 0.6366198 + q11 * 0.1 * lerp(-1.0, 1.0, gt_k)), frac(gt_z * 2.6));
"""),
    # 34 Turbine Mandala / 37 Turbine Beasts: the picture cut into rings like the turbine, alternate rings turning
    # opposite ways at their own speeds; every kick clicks them round like a combination lock; a drop reverses them.
    "turbine": dict(label="turbine rings", about="the picture cut into rings, alternate rings turning opposite ways, clicking on the kick",
                    origin="34 Turbine Mandala, 37 Turbine Beasts, 33 Slogan Towers", needs=["hash", "rot", "mx_kicks"], code="""    float2 gu_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float gu_i = floor(length(gu_c * float2(1.0, 1.25)) / 0.055);
    float gu_s = (0.4 + 0.6 * bc_hash(float2(gu_i, 5.1))) * lerp(1.0, -1.0, step(0.5, frac(gu_i * 0.5))) * lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    u = bc_rot(gu_c, gu_s * (q11 * 0.25 + mx_kicks() * 0.5236)) / aspect.xy + float2(0.5, 0.5);
"""),
    # 35 Liquid Mosh, the drip scene: folded four ways about a point that drifts, so the folds slide across the
    # picture; the kick shoves the fold point.
    "fourway": dict(label="four-way fold", about="folded four ways about a drifting point",
                    origin="35 Liquid Mosh", needs=[], code="""    float2 gf_o = float2(0.10 * sin(q11 * 0.23) + 0.02 * q1, 0.06 * cos(q11 * 0.31));
    float2 gf_c = (u - float2(0.5, 0.5)) * aspect.xy - gf_o;
    u = (abs(gf_c) + gf_o) / aspect.xy + float2(0.5, 0.5);
"""),
    # 74 Metatron Pressure, the lattice scene: pressure waves running out through the finished picture like sound
    # through a drum skin, and a big one on every capped flash.
    "shockwave": dict(label="shockwave", about="pressure waves rippling and twisting out through the picture, a big one on every flash",
                      origin="74 Metatron Pressure", needs=["rot"], code="""    float2 gs_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float gs_r = length(gs_c);
    float gs_w = sin(gs_r * 38.0 - q11 * 5.0) * 0.5 + sin(gs_r * 17.0 - q11 * 2.3) * 0.5;
    float gs_k = smoothstep(0.08, 0.0, abs(gs_r - (1.0 - q9) * 0.65)) * q9;
    float gs_a = 0.05 * (0.5 + 0.5 * q22) * gs_w;
    u = bc_rot(gs_c * (1.0 + 1.4 * gs_a - 0.28 * gs_k), gs_a) / aspect.xy + float2(0.5, 0.5);
"""),
    # 33 Slogan Towers, the combination lock: the picture wrapped round a huge drum turning in front of you, cut into
    # six rows that turn on their own, alternate rows opposite ways, and click round a notch on every kick; a drop
    # spins the drum the other way.
    "lock": dict(label="combination lock", about="the picture round a turning drum, its rows clicking round on every kick",
                 origin="33 Slogan Towers, 34 Turbine Mandala", needs=["hash", "mx_kicks"], code="""    float gn_i = floor(u.y * 6.0);
    float gn_a = asin(clamp((u.x - 0.5) * 1.96, -1.0, 1.0)) * 0.3183099;
    float gn_s = lerp(1.0, -1.0, step(0.5, frac(gn_i * 0.5))) * lerp(1.0, -1.0, step(0.5, frac(q24 * 0.5)));
    float gn_t = gn_a + gn_s * (q11 * 0.03 + mx_kicks() * 0.0833 * (0.5 + 0.5 * bc_hash(float2(gn_i, 2.3))));
    u = float2(frac(gn_t + 0.5), u.y);
"""),
}
