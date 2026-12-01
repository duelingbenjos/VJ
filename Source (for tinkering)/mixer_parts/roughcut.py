"""Rough cuts (1 Dec 2026): the clean traced sources taped, and the dreamy side on a sun-faded home video. After the
Denon night the dark, distorted, taped pictures won and the clean, bright, illustrated ones fell flat; the best drop was
Errortext with the camera and the tape (84 Rewind's taped-over page and its REWIND tear). Last night's new sources
(Thomastown, the card room, the cars, the home place, the critters, the invaders, the dreamy five) are drawn clean.
These are OPTIONS: nothing here changes a source or an existing look, they only add ways of showing them.

  LOOKS
    offair     taped off the telly: the picture recorded off the air onto a tape that's been round the house. Lines
               wobbling, a ghost of the picture a little to the right (the aerial's echo), the colour smeared to the right
               and softer than the picture, edges ringing, snow, scanlines, a tracking band drifting slowly down with the
               picture torn and darker inside it, dropouts sparking on the hats, head-switching at the bottom, blacks crushed
    homevideo  sun-faded home video (the dreamy side, but not clean): a camcorder tape of a summer evening played years
               later. Soft, the colour bleeding to the right (red furthest), a little warble and bob, the dark parts lifted
               the way a camcorder's auto-gain lifts them (a dark dreamy picture comes up to a dreamy level instead of 2-8%),
               the cyan faded out of the colours, milky blacks and cream whites, two light leaks drifting at the edges
               (orange low left, rose high right), grain, a faint tracking line, head-switching at the bottom. The kick's
               pop is calmed to 8% and the drop is a swell (dreamy.py's THE LIGHT)
  POSTS
    tapedover  taped over the teletext: the tape had an Errortext page on it before, and it shows through where the new
               recording is dark, in a band rolling slowly down, in bands on the snare, and torn through in strips for four
               flashes after a drop (with the tape fold's tear, that is 84 Rewind's drop over any source)
    datestamp  the camcorder's date in the corner in orange seven-segment digits, a summer's day in the 90s (a new one each
               visit) and the evening's time running under it; goes with homevideo, or with the camcorder post

FLASH RULE. offair and tapedover change no large area with the kick, snare or hats (the tracking band moves slowly, the
snare's bands are a few lines, the dropouts are specks); the drop tears strips, as the tape fold does. homevideo lifts
the picture, so it takes drm_calm() and drm_swell() from dreamy.py: the capped pop lands at 8%, the drop swells over a
second. No sheets of their own: tapedover reads the Errortext pages (bc_ttx, the "ttx" helper), datestamp the
seven-segment digits (screens.py's scr_seg). No words.
"""

LOOKS = {
    "offair": dict(label="taped off the telly", about="recorded off the air onto a worn tape: wobbling lines, a ghost, colour smeared right, snow, a tracking band, dropouts, crushed blacks",
                   origin="new (rough cuts), after 84 Rewind and 103 Fast Forward", needs=["hash"], code="""    float oa_ln = floor(uv.y * 240.0);
    float oa_fr = floor(q11 * 25.0);
    float oa_by = frac(q11 * 0.035 + q12);
    float oa_bd = smoothstep(0.045, 0.0, abs(uv.y - oa_by));
    float oa_hs = smoothstep(0.955, 0.985, uv.y);
    float oa_lh = bc_hash(float2(oa_ln, oa_fr));
    float2 oa_u = u + float2((oa_lh - 0.5) * 0.0024 + 0.0014 * sin(uv.y * 17.0 + q11 * 2.3) + (oa_lh - 0.3) * 0.05 * oa_bd + oa_hs * (0.02 + 0.03 * oa_lh), 0.004 * q1 * step(0.5, frac(q2 * 0.5)));
    float3 oa_a = tex2D(sampler_main, oa_u).xyz;
    float3 oa_sh = oa_a + (oa_a - GetBlur1(oa_u)) * 0.7;
    float3 oa_ch = float3(0.0, 0.0, 0.0);
    for (int oa_i = 0; oa_i < 5; oa_i++)
    {
        oa_ch += tex2D(sampler_main, oa_u - float2(0.003 + 0.0035 * float(oa_i), 0.0)).xyz * 0.2;
    }
    float3 oa_w = float3(0.30, 0.59, 0.11);
    float oa_cy = dot(oa_ch, oa_w);
    float oa_y = dot(oa_sh, oa_w) + 0.13 * dot(tex2D(sampler_main, oa_u - float2(0.026, 0.0)).xyz, oa_w);
    float3 oa_v = float3(oa_y, oa_y, oa_y) + (oa_ch - float3(oa_cy, oa_cy, oa_cy)) * 0.8;
    float oa_sn = bc_hash(floor(uv * texsize.xy * 0.5) + float2(oa_fr, 7.0));
    oa_v += (float3(oa_sn, oa_sn, oa_sn) - float3(0.5, 0.5, 0.5)) * 0.07;
    oa_v *= 0.84 + 0.16 * sin(frac(uv.y * 240.0) * 3.1415927);
    oa_v = lerp(oa_v, float3(oa_sn, oa_sn, oa_sn) * 0.7, saturate(oa_bd * 1.4) * step(0.55, oa_sn) * 0.8);
    oa_v *= 1.0 - 0.25 * oa_bd;
    float oa_do = step(0.997 - 0.006 * q21, bc_hash(float2(oa_ln, floor(q11 * 12.0)))) * step(abs(frac(uv.x * 1.7 + bc_hash(float2(oa_ln, 3.0))) - 0.5), 0.07);
    oa_v = lerp(oa_v, float3(0.9, 0.9, 0.9), oa_do * 0.75);
    oa_v = lerp(oa_v, float3(oa_sn, oa_sn, oa_sn) * 0.65, oa_hs * step(0.4, oa_sn));
    oa_v = max(oa_v - float3(0.015, 0.015, 0.015), float3(0.0, 0.0, 0.0)) * float3(1.12, 1.16, 1.05) + float3(0.008, 0.010, 0.016);
    float2 oa_vg = (uv - float2(0.5, 0.5)) * float2(1.0, 1.2);
    col = oa_v * (1.0 - 0.35 * dot(oa_vg, oa_vg));
"""),
    "homevideo": dict(label="home video", about="a sun-faded home video: soft, colour bleeding, a little warble, lifted to a summer evening's light, faded colours, light leaks, grain",
                      origin="new (rough cuts, the dreamy side)", needs=["hash", "drm_light"], code="""    float hv_fr = floor(q11 * 25.0);
    float2 hv_u = u + float2(0.0020 * sin(uv.y * 6.0 + q11 * 1.7) + 0.0011 * sin(q11 * 0.83 + 1.0), 0.0013 * sin(q11 * 0.57));
    float3 hv_w = float3(0.30, 0.59, 0.11);
    float3 hv_a = lerp(tex2D(sampler_main, hv_u).xyz, GetBlur1(hv_u), 0.40);
    float3 hv_cb = (tex2D(sampler_main, hv_u - float2(0.005, 0.0)).xyz + tex2D(sampler_main, hv_u - float2(0.011, 0.0)).xyz + GetBlur1(hv_u - float2(0.008, 0.0)) * 2.0) * 0.25;
    float hv_y = dot(hv_a, hv_w);
    float hv_cy = dot(hv_cb, hv_w);
    float3 hv_v = float3(hv_y, hv_y, hv_y) + (hv_cb - float3(hv_cy, hv_cy, hv_cy)) * 0.75;
    hv_v.x = lerp(hv_v.x, hv_v.x + (tex2D(sampler_main, hv_u - float2(0.016, 0.0)).x - hv_a.x) * 0.5, 0.5);
    hv_v += max(GetBlur2(hv_u) - float3(0.04, 0.04, 0.04), float3(0.0, 0.0, 0.0)) * float3(0.9, 0.7, 0.5) * 0.8;
    hv_v = float3(1.0, 1.0, 1.0) - exp(-max(hv_v, float3(0.0, 0.0, 0.0)) * 3.4);
    hv_v *= float3(1.06, 0.98, 0.84);
    hv_v = lerp(float3(0.10, 0.075, 0.095), float3(0.97, 0.91, 0.80), saturate(hv_v));
    float hv_sw = drm_swell();
    float2 hv_l1 = (uv - float2(-0.05 + 0.10 * sin(q11 * 0.071 + q12 * 6.0), 0.75 + 0.20 * sin(q11 * 0.053))) * float2(1.6, 1.0);
    float2 hv_l2 = (uv - float2(1.04, 0.15 + 0.25 * sin(q11 * 0.047 + 2.0))) * float2(1.8, 1.0);
    hv_v += float3(1.0, 0.45, 0.18) * exp(-dot(hv_l1, hv_l1) * 9.0) * (0.16 + 0.06 * sin(q11 * 0.31) + 0.18 * hv_sw);
    hv_v += float3(0.95, 0.30, 0.45) * exp(-dot(hv_l2, hv_l2) * 12.0) * (0.10 + 0.05 * sin(q11 * 0.23 + 1.0) + 0.12 * hv_sw);
    hv_v += float3(1.0, 0.85, 0.65) * hv_sw * 0.05;
    float hv_gr = bc_hash(floor(uv * texsize.xy * 0.5) + float2(hv_fr, 11.0)) - 0.5;
    hv_v += float3(hv_gr, hv_gr, hv_gr) * 0.05;
    float hv_ln = floor(uv.y * 240.0);
    float hv_tb = smoothstep(0.02, 0.0, abs(uv.y - frac(q11 * 0.021 + q12 * 3.0))) * step(0.6, bc_hash(float2(floor(uv.x * 160.0), hv_ln + hv_fr)));
    hv_v = lerp(hv_v, float3(0.85, 0.82, 0.78), hv_tb * 0.25);
    hv_v = lerp(hv_v, hv_v * 0.6 + float3(0.1, 0.1, 0.1) * bc_hash(float2(floor(uv.x * 200.0), hv_ln + hv_fr)), smoothstep(0.965, 0.99, uv.y));
    float2 hv_vg = (uv - float2(0.5, 0.5)) * float2(1.0, 1.25);
    col = hv_v * (1.0 - 0.35 * dot(hv_vg, hv_vg)) * drm_calm();
"""),
}

POSTS = {
    "tapedover": dict(label="taped over the teletext", about="an Errortext page from the tape's last recording showing through the dark, a rolling band and the snare; torn through in strips on the drop",
                      origin="new (rough cuts), after 84 Rewind's taped-over page", needs=["ttx", "hash", "mx_dropwin"], code="""    float2 xto_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float xto_dr = mx_dropwin(4.0);
    float xto_ln = floor(uv.y * 135.0);
    float xto_fr = floor(q11 * 30.0);
    float xto_pg = floor(q24 + q12 * 6.0 + 2.0);
    xto_pg = xto_pg - 6.0 * floor(xto_pg / 6.0);
    float xto_sk = (bc_hash(float2(xto_ln, xto_fr)) - 0.5) * 0.012 + 0.008 * sin(uv.y * 23.0 + q11 * 1.9);
    float3 xto_pc = bc_page(float2((xto_c.x + xto_sk) * 0.94 + 0.5, xto_c.y / 0.5625 * 0.94 + 0.5), xto_pg, xto_pg, 99.0);
    float xto_roll = smoothstep(0.07, 0.0, abs(frac(uv.y - q11 * 0.05 + q12) - 0.5));
    float xto_sn = step(0.86, bc_hash(float2(floor(uv.y * 14.0 + q11 * 1.5), q20))) * saturate(q19 * 1.3);
    float xto_tear = step(0.40, bc_hash(float2(floor(uv.y * 9.0 + frac(q11 * 1.7) * 9.0), floor(q11 * 12.0)))) * xto_dr;
    float xto_nz = bc_hash(float2(floor(uv.x * 200.0), xto_ln) + float2(floor(q11 * 60.0), 0.0));
    float xto_dk = 1.0 - saturate(dot(col, float3(0.30, 0.59, 0.11)) * 3.0);
    float xto_th = saturate((0.14 + 0.06 * sin(q11 * 0.37)) * xto_dk + 0.65 * xto_roll + 0.7 * xto_sn + 0.85 * xto_tear);
    float3 xto_old = xto_pc * (0.50 + 0.30 * xto_nz) * float3(0.80, 0.92, 1.05);
    col = lerp(col, max(col * 0.55, xto_old), xto_th);
    col = lerp(col, float3(xto_nz, xto_nz, xto_nz) * 0.75, saturate(xto_roll * 1.5 - 0.6) * step(0.5, xto_nz));
"""),
    "datestamp": dict(label="date stamp", about="the camcorder's date in orange digits in the corner, a summer's day in the 90s, the evening's time running under it",
                      origin="new (rough cuts, the dreamy side)", needs=["scr_seg"], code="""    float2 xds_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float xds_dd = 1.0 + floor(frac(q12 * 7.31) * 28.0);
    float xds_mm = 5.0 + floor(frac(q12 * 3.17) * 5.0);
    float xds_yy = 89.0 + floor(frac(q12 * 5.71) * 9.0);
    float2 xds_p = (xds_c - float2(0.255, 0.150)) / float2(0.019, 0.032);
    float xds_k = floor(xds_p.x);
    float2 xds_f = float2(xds_p.x - xds_k, xds_p.y);
    float xds_d = floor(xds_dd / 10.0);
    xds_d = lerp(xds_d, xds_dd - 10.0 * floor(xds_dd / 10.0), step(0.5, xds_k));
    xds_d = lerp(xds_d, xds_mm, step(2.5, xds_k));
    xds_d = lerp(xds_d, floor(xds_yy / 10.0), step(4.5, xds_k));
    xds_d = lerp(xds_d, xds_yy - 10.0 * floor(xds_yy / 10.0), step(5.5, xds_k));
    float xds_dot = step(abs(xds_k - 2.0), 0.5) + step(abs(xds_k - 4.0), 0.5);
    float xds_g = lerp(scr_seg7(xds_f, xds_d), step(abs(xds_f.x - 0.5), 0.12) * step(abs(xds_f.y - 0.88), 0.07), xds_dot) * step(0.0, xds_p.x) * step(xds_p.x, 7.0) * step(0.0, xds_p.y) * step(xds_p.y, 1.0);
    float xds_t = scr_clock(float2((xds_c.x - 0.255) / 0.019, (xds_c.y - 0.195) / 0.032), q11 + 68400.0 + floor(q12 * 3000.0));
    float xds_m = saturate(xds_g + xds_t);
    col = lerp(col, col * 0.5, saturate(xds_m * 2.0) * 0.3);
    col = lerp(col, float3(1.0, 0.70, 0.22), xds_m * 0.9);
"""),
}
