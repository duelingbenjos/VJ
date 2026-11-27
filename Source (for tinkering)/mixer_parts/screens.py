"""Mixer parts from the pack's screen, LED and tape presets (27 Nov 2026): how the picture is shown (LOOKS), folded
or torn on the way to the screen (GEOMS, called folds in the app) and finished (POSTS). All of them run in the comp
shader, so every one works over every source and motion.

These keep THE PART CONTRACT at the top of mixer.py, and also:
  - at most one texture each (words5, words9, words10 or tvwords), and the noise_lq the pack's finish already uses
  - helpers start with scr_; locals keep their old prefix (x + two letters + _), no longer needed now that every part
    has its own block, but harmless. The drop window is mixer.py's mx_dropwin(4.0) (RW below), the kick lurch mx_kicks()
  - posts never need a fold: where a post goes with a fold (TV bezels with TV wall, CRT tube with CRT curve,
    FF bars with FF search) both work out the same geometry from the screen position (u0 for the TV wall, the scene's
    position before any fold), so each also works alone
  - no part is only a colour remap (palettes are their own slot): the looks bring structure, the posts overlays
  - text only from existing sheets: PLAY / REWIND (words5, as in 84 Rewind), REC (words9), FF (tvwords, as in 103
    Fast Forward) and LIVE FROM THE BROWN MOUNTAIN (words10, also an approved slogan)
  - flashes: nothing large follows q1, q19 or q21; kick swells on LED walls use the capped q9; drops change motion,
    not brightness (Closedown's switch-off is the one exception and is measured)
"""
from mixer import _u
from build_presets import atlas_fn

# ---------------------------------------------------------------- helpers
NEEDS = {
    # the text sheets, verbatim from the builders (atlas_fn is what H_W5, H_W9, H_W10 and H_TVW are made of)
    "words5": atlas_fn("words5", 2, 8),      # 13 PLAY 14 REWIND
    "words9": atlas_fn("words9", 2, 8),      # 12 REC
    "words10": atlas_fn("words10", 2, 8),    # 6 LIVE FROM THE BROWN MOUNTAIN
    "tvwords": atlas_fn("tvwords", 2, 8),    # 1 FF
    # hexagon grid: xy = position in the cell, zw = the cell's centre (17 Giants Causeway Soundsystem)
    "scr_hex": """float4 scr_hexc(float2 p)
{
    float2 r = float2(1.0, 1.7320508);
    float2 h = r * 0.5;
    float2 a = p - r * floor(p / r) - h;
    float2 b = (p - h) - r * floor((p - h) / r) - h;
    float2 gv = lerp(b, a, step(dot(a, a), dot(b, b)));
    return float4(gv.x, gv.y, p.x - gv.x, p.y - gv.y);
}
float scr_hexd(float2 q)
{
    q = abs(q);
    return max(dot(q, float2(0.5, 0.8660254)), q.x);
}
""",
    # seven-segment digits (p 0..1 across one digit, y down) and a running H:MM:SS clock (p.x 0..7)
    "scr_seg": """float scr_bit(float m, float k)
{
    return step(0.25, frac(floor(m / k + 0.001) * 0.5));
}
float scr_seg7(float2 p, float d)
{
    float m = 63.0;
    m = lerp(m, 6.0, step(0.5, d));
    m = lerp(m, 91.0, step(1.5, d));
    m = lerp(m, 79.0, step(2.5, d));
    m = lerp(m, 102.0, step(3.5, d));
    m = lerp(m, 109.0, step(4.5, d));
    m = lerp(m, 125.0, step(5.5, d));
    m = lerp(m, 7.0, step(6.5, d));
    m = lerp(m, 127.0, step(7.5, d));
    m = lerp(m, 111.0, step(8.5, d));
    float inx = step(0.22, p.x) * step(p.x, 0.78);
    float up = step(0.12, p.y) * step(p.y, 0.48);
    float dn = step(0.52, p.y) * step(p.y, 0.88);
    float vl = step(abs(p.x - 0.16), 0.09);
    float vr = step(abs(p.x - 0.84), 0.09);
    float s = step(abs(p.y - 0.07), 0.055) * inx * scr_bit(m, 1.0) + vr * up * scr_bit(m, 2.0) + vr * dn * scr_bit(m, 4.0);
    s += step(abs(p.y - 0.93), 0.055) * inx * scr_bit(m, 8.0) + vl * dn * scr_bit(m, 16.0) + vl * up * scr_bit(m, 32.0);
    s += step(abs(p.y - 0.50), 0.055) * inx * scr_bit(m, 64.0);
    return saturate(s);
}
float scr_clock(float2 p, float secs)
{
    float k = floor(p.x);
    float2 f = float2(p.x - k, p.y);
    float s = floor(max(secs, 0.0));
    float hh = floor(s / 3600.0);
    float mm = floor(s / 60.0) - 60.0 * hh;
    float ss = s - 60.0 * floor(s / 60.0);
    float d = hh - 10.0 * floor(hh / 10.0);
    d = lerp(d, floor(mm / 10.0), step(1.5, k));
    d = lerp(d, mm - 10.0 * floor(mm / 10.0), step(2.5, k));
    d = lerp(d, floor(ss / 10.0), step(4.5, k));
    d = lerp(d, ss - 10.0 * floor(ss / 10.0), step(5.5, k));
    float colon = step(abs(f.x - 0.5), 0.10) * (step(abs(p.y - 0.30), 0.07) + step(abs(p.y - 0.70), 0.07));
    float isc = step(abs(k - 1.0), 0.5) + step(abs(k - 4.0), 0.5);
    return lerp(scr_seg7(f, d), colon, isc) * step(0.0, p.x) * step(p.x, 7.0) * step(0.0, p.y) * step(p.y, 1.0);
}
""",
    # the tape deck's symbols (103 Fast Forward): 0 play, 1 fast forward, 4 rewind (p -0.5..0.5)
    "scr_osd": """float scr_tri(float2 p)
{
    return step(-0.5, p.x) * step(abs(p.y), 0.5 * (0.5 - p.x));
}
float scr_icon(float2 p, float kind)
{
    float play = scr_tri(p);
    float ff = max(scr_tri(p * float2(2.0, 1.0) + float2(0.5, 0.0)), scr_tri(p * float2(2.0, 1.0) - float2(0.5, 0.0)));
    float rew = max(scr_tri(p * float2(-2.0, 1.0) + float2(0.5, 0.0)), scr_tri(p * float2(-2.0, 1.0) - float2(0.5, 0.0)));
    return lerp(lerp(play, ff, step(0.5, kind)), rew, step(3.5, kind));
}
""",
    # 54 Errortext Wall's three arrangements of televisions, from a screen position: xy = place on that screen
    # (0..1), zw = which screen. Twelve small; one big and three small; two medium over four small. A new
    # arrangement on each drop and every sixteen flashes.
    "scr_wall": """float4 scr_wall(float2 w)
{
    float2 g = w * float2(4.0, 3.0);
    float lay = q24 + floor(q10 / 16.0);
    lay = lay - 3.0 * floor(lay / 3.0);
    float bigb = step(g.x, 3.0);
    float topd = step(g.y, 2.0);
    float2 id = lerp(lerp(floor(g), lerp(float2(3.0, floor(g.y)), float2(7.0, 7.0), bigb), step(0.5, lay)), lerp(float2(floor(g.x), 2.0), float2(floor(g.x / 2.0) + 9.0, 9.0), topd), step(1.5, lay));
    float2 p = lerp(lerp(frac(g), lerp(frac(g), g / 3.0, bigb), step(0.5, lay)), lerp(frac(g), float2(frac(g.x / 2.0), g.y / 2.0), topd), step(1.5, lay));
    p = (p - float2(0.5, 0.5)) * (1.12 - 0.03 * q1 * step(0.5, frac((id.x + id.y + q2) * 0.5))) + float2(0.5, 0.5);
    return float4(p.x, p.y, id.x, id.y);
}
""",
    # a CRT's bulge: where on the picture a screen position shows (80 Closedown, 119 Newsroom)
    "scr_barrel": """float2 scr_barrel(float2 w)
{
    float2 d = (w - float2(0.5, 0.5)) * aspect.xy;
    d = d * (1.0 + 0.55 * dot(d, d)) * 0.965;
    return d / aspect.xy + float2(0.5, 0.5);
}
float scr_screen(float2 b)
{
    float2 q = abs(b - float2(0.5, 0.5)) * aspect.xy - (float2(0.5, 0.5) * aspect.xy - float2(0.035, 0.035));
    return length(max(q, float2(0.0, 0.0))) + min(max(q.x, q.y), 0.0) - 0.035;
}
""",
}
NEED_DEPS = {}

# The drop window shared by the tape parts: the first four capped flashes after a drop (84 Rewind's REWIND), from
# mixer.py's shared mx_dropwin
RW = "mx_dropwin(4.0)"

# ---------------------------------------------------------------- GEOMS (folds): change u
GEOMS = {
    # 84 Rewind / 103 Fast Forward: REWIND, heavier than the tape fold. For four flashes after a drop the picture
    # spirals back into itself, rolls up the screen in jumps, and tears sideways in bands, worst in three bars
    # rolling up; on every sixteenth snare a short scratch back.
    "rewind": dict(label="REWIND tear", about="the drop rewinds the tape: the picture spirals back, rolls up and tears in bands (scratch on every 16th snare)",
                   origin="84 Rewind, 103 Fast Forward", needs=["hash", "rot", "mx_dropwin"], code="""    float xrw_d = """ + RW + """;
    float xrw_k = max(xrw_d, 0.6 * step(frac(q20 / 16.0 + 0.001), 0.04) * step(0.05, q19));
    float xrw_up = smoothstep(0.05, 0.0, abs(frac(uv.y + q11 * 1.7) - 0.5)) + smoothstep(0.05, 0.0, abs(frac(uv.y + q11 * 1.7 + 0.33) - 0.5)) + smoothstep(0.04, 0.0, abs(frac(uv.y + q11 * 1.7 + 0.66) - 0.5));
    float xrw_bd = floor(uv.y * 6.0 + frac(q11 * 0.7) * 6.0);
    float xrw_sk = (bc_hash(float2(floor(uv.y * 135.0), floor(q11 * 30.0))) - 0.5) * (0.02 + 0.12 * xrw_up) + 0.03 * sin(uv.y * 9.0 + q11 * 40.0) + 0.05 * xrw_up * sin(q11 * 23.0);
    float2 xrw_c = (u - float2(0.5, 0.5)) * aspect.xy;
    xrw_c = bc_rot(xrw_c, xrw_k * (0.22 * sin(q11 * 1.9) + 0.9 * length(xrw_c) * sin(q11 * 0.8))) * (1.0 - 0.07 * xrw_k);
    u = xrw_c / aspect.xy + float2(0.5, 0.5);
    u.x += (xrw_sk + (bc_hash(float2(xrw_bd, floor(q11 * 8.0))) - 0.5) * 0.08) * xrw_k;
    u.y = frac(u.y + xrw_k * (frac(q11 * 1.3) * 0.5 + 0.12 * bc_hash(float2(xrw_bd, 5.0))));
"""),
    # 103 Fast Forward, FF: two search bars rolling down the screen, the picture torn sideways and slipped a field
    # inside them, and the whole picture weaving.
    "ffwd": dict(label="FF search", about="fast forward: two search bars roll down, the picture slips and tears inside them and weaves (FF bars post draws the noise)",
                 origin="103 Fast Forward", needs=["hash"], code="""    float xff_b = smoothstep(0.06, 0.0, abs(frac(uv.y - q11 * 0.9) - 0.5)) + smoothstep(0.05, 0.0, abs(frac(uv.y - q11 * 0.9 + 0.43) - 0.5));
    float xff_h = bc_hash(float2(floor(uv.y * 135.0), floor(q11 * 30.0)));
    u.x += (xff_h - 0.5) * 0.08 * xff_b + 0.010 * sin(uv.y * 3.0 + q11 * 5.0) + 0.003 * sin(uv.y * 41.0 + q11 * 13.0);
    u.y += 0.045 * step(0.4, xff_b) + 0.004 * sin(q11 * 17.0);
"""),
    # 103 Fast Forward, PAUSE: the two fields of the held frame jittering against each other, the frame juddering
    # at 12.5 Hz and hopping on the kick, a torn bar parked low on the screen.
    "pause": dict(label="pause", about="a paused tape: the frame judders, the two fields jitter, a torn bar parked low, a hop on each kick",
                  origin="103 Fast Forward", needs=["hash"], code="""    float xpa_f = step(0.5, frac(floor(uv.y * 270.0) * 0.5)) - 0.5;
    float xpa_y = uv.y - 0.72 - 0.004 * sin(q11 * 31.0);
    float xpa_bar = smoothstep(0.055, 0.0, abs(xpa_y));
    u.y += (step(0.5, frac(q11 * 12.5)) - 0.5) * 0.006 + xpa_f * 0.003 * (1.0 + 2.0 * step(0.5, frac(q11 * 6.25))) - 0.012 * q1 - xpa_y * 0.7 * step(0.5, xpa_bar);
    u.x += xpa_f * 0.002 + (bc_hash(float2(floor(uv.y * 135.0), floor(q11 * 25.0))) - 0.5) * 0.16 * xpa_bar + 0.05 * xpa_bar;
"""),
    # 42 Hex Marquee: whatever is showing scrolls across the screen like the slogan on the LED wall, jolting on
    # the kick. Best under the hex marquee look.
    "marquee": dict(label="marquee", about="the picture scrolling sideways round and round like a marquee, jolting on the kick",
                    origin="42 Hex Marquee, 23 Flip-Dot Marquee", needs=[], code="""    u.x = frac(u.x + q11 * 0.09 + 0.015 * q1);
"""),
    # 58 Ribbon Marquee: three ribbon boards, top to bottom, each showing the middle of the picture and scrolling
    # its own way at its own speed.
    "ribbons": dict(label="ribbons", about="three ribbon boards, each scrolling the middle of the picture its own way at its own speed",
                    origin="58 Ribbon Marquee", needs=[], code="""    float2 xrb_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float xrb_k = clamp(floor((xrb_c.y + 0.28125) / 0.1875), 0.0, 2.0);
    float xrb_dir = 1.0 - 2.0 * step(0.5, frac(xrb_k * 0.5));
    float2 xrb_p = float2(xrb_c.x / 0.556 + xrb_dir * q11 * (0.11 + 0.04 * xrb_k) + xrb_k * 0.31, (xrb_c.y + 0.1875 - xrb_k * 0.1875) / 0.556);
    u = float2(frac(xrb_p.x + 0.5), xrb_p.y / aspect.y + 0.5);
"""),
    # 44 N17 Night Drive: the night road. Below the horizon the picture is laid out as the road, rushing at you,
    # mirrored out across the verges, swinging left and right, surging on with every kick; above it the picture
    # stands on the horizon like the sunset.
    "road": dict(label="N17 road", about="the night drive: the picture laid out as the road rushing at you, surging on each kick, standing on the horizon like the sun",
                 origin="44 N17 Night Drive", needs=["mx_kicks"], code="""    float2 xrd_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float xrd_bd = 0.10 * sin(q11 * 0.21) + 0.05 * sin(q11 * 0.53);
    float xrd_gy = max(xrd_c.y + 0.03, 0.006);
    float xrd_t = (xrd_c.x + xrd_bd * 0.6 * (1.0 - saturate(xrd_gy * 5.0))) / xrd_gy * 0.5 + 0.5;
    float2 xrd_r = float2(1.0 - abs(frac(xrd_t * 0.5) * 2.0 - 1.0), frac((0.09 / xrd_gy + q11 * 0.5 + mx_kicks() * 0.15) * 0.35));
    float2 xrd_s = float2(0.5 + (xrd_c.x + xrd_bd * 0.6) / 0.52, 0.85 * (xrd_c.y + 0.28) / 0.25);
    u = lerp(float2(frac(xrd_s.x), xrd_s.y), xrd_r, step(-0.03, xrd_c.y));
"""),
    # 54 Errortext Wall: the picture on a wall of televisions, rearranged on a drop and every sixteen flashes; each
    # screen on its own version (straight, a close-up somewhere, sliding sideways, or the vertical hold slipping), all the
    # same for four flashes after a drop. Alternate screens bump on the kick. Worked out from u, so a fold before it
    # (the tape's tear, say) tears the whole wall.
    "tvwall": dict(label="TV wall", about="the picture on a wall of TVs (12, 1+3 or 2+4), each its own close-up, slide or rolling hold; pair with TV bezels",
                   origin="54 Errortext Wall, 119 Newsroom", needs=["scr_wall", "hash", "mx_dropwin"], code="""    float4 xtw_w = scr_wall(u);
    float2 xtw_id = xtw_w.zw;
    float xtw_v = floor(bc_hash(xtw_id + float2(floor(q10 / 8.0), 3.0)) * 3.99) * (1.0 - """ + RW + """);
    float2 xtw_q = float2(0.5 + (xtw_w.x - 0.5) * 0.75, xtw_w.y);
    float2 xtw_z = float2(0.5, 0.5) + (xtw_q - float2(0.5, 0.5)) * 0.5 + (float2(bc_hash(xtw_id + float2(1.0, 7.0)), bc_hash(xtw_id + float2(2.0, 9.0))) - float2(0.5, 0.5)) * 0.4;
    float2 xtw_r = float2(xtw_q.x, frac(xtw_q.y + q11 * 0.15 + bc_hash(xtw_id)));
    u = lerp(lerp(xtw_q, xtw_z, step(0.5, xtw_v)), lerp(float2(frac(xtw_q.x + 0.5 + q11 * 0.04), xtw_q.y), xtw_r, step(2.5, xtw_v)), step(1.5, xtw_v));
"""),
    # 80 Closedown / 119 Newsroom: the glass of an old set bulging, the picture bowed out to its rounded corners.
    "crtcurve": dict(label="CRT curve", about="the picture bowed out on the curved glass of an old telly; pair with the CRT tube post for the edge",
                     origin="80 Closedown, 119 Newsroom", needs=["scr_barrel"], code="""    float2 xcv_w = scr_barrel(u);
    u = lerp(xcv_w, float2(0.002, 0.002), 1.0 - step(abs(xcv_w.x - 0.5), 0.5) * step(abs(xcv_w.y - 0.5), 0.5));
"""),
    # 93 Wake.exe / 92 Bogamp: a broken video file. On a drop, half the picture's blocks are dragged off along their
    # own motion, smearing, and whole rows of blocks slip; a few blocks on every snare.
    "blockshift": dict(label="block shift", about="datamosh: blocks of the picture dragged and smeared along their own motion, half of them on a drop, a few per snare",
                       origin="93 Wake.exe, 92 Bogamp", needs=["hash", "mx_dropwin"], code="""    float xbs_d = """ + RW + """;
    float2 xbs_g = uv * float2(24.0, 14.0);
    float2 xbs_b = floor(xbs_g);
    float xbs_e = floor(q11 * 6.0);
    float xbs_on = step(1.0 - (0.55 * xbs_d + 0.12 * step(0.3, q19) * (1.0 - xbs_d)), bc_hash(xbs_b + float2(xbs_e, 17.0)));
    float2 xbs_mv = (float2(bc_hash(xbs_b + float2(3.0, xbs_e)), bc_hash(xbs_b + float2(xbs_e, 5.0))) - float2(0.5, 0.5)) * float2(0.16, 0.10);
    u += xbs_mv * xbs_on * (0.4 + 0.6 * frac(xbs_g.y)) * (0.6 + 0.4 * xbs_d);
    u.x += (bc_hash(float2(xbs_b.y, xbs_e)) - 0.5) * 0.2 * step(0.8, bc_hash(float2(xbs_b.y, xbs_e + 40.0))) * xbs_d;
"""),
    # 124 Gabba Kaleidoscope: folded six ways, the whole pattern stomping round on every kick (a half segment, so
    # the mirrors and the middles swap places), the slice of the picture it folds wandering slowly. It reads the
    # picture at its own size, off the middle, and never jumps to a new slice: magnified, a bright middle filled the
    # screen, and a stepped re-deal on the eighth flash added a 30-45% swing (2 flashes/s on the puca, measured).
    "stompkal": dict(label="Gabba stomp", about="six-way kaleidoscope stomping round half a segment on every kick, the folded slice wandering slowly",
                     origin="124 Gabba Kaleidoscope, 20 Gabba Gaeilge", needs=["mx_kicks"], code="""    float2 xsk_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float xsk_r = length(xsk_c);
    float xsk_a = atan2(xsk_c.y, xsk_c.x) + mx_kicks() * 0.5235988;
    xsk_a = abs(xsk_a - 1.0471976 * floor(xsk_a / 1.0471976) - 0.5235988) + q11 * 0.05 + q12 * 7.0;
    u = (float2(cos(xsk_a), sin(xsk_a)) * xsk_r + float2(0.10 * sin(q11 * 0.23), 0.06 * cos(q11 * 0.19))) / aspect.xy + float2(0.5, 0.5);
"""),
    # 124 Gabba Kaleidoscope, the second scene: three ways, twisted into a spiral and pouring outward.
    "spiralkal": dict(label="Gabba spiral", about="three-way kaleidoscope twisted into a spiral, pouring outward, kicked round",
                      origin="124 Gabba Kaleidoscope", needs=["mx_kicks"], code="""    float2 xsl_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float xsl_lr = log(length(xsl_c) + 0.0001);
    float xsl_a = atan2(xsl_c.y, xsl_c.x) + xsl_lr * 1.6 + q11 * 0.25 + mx_kicks() * 0.35;
    xsl_a = abs(xsl_a - 2.0943951 * floor(xsl_a / 2.0943951) - 1.0471976);
    float xsl_rr = abs(frac(xsl_lr * 0.55 - q11 * 0.22) * 2.0 - 1.0);
    u = (float2(cos(xsl_a), sin(xsl_a)) * (0.03 + 0.30 * xsl_rr)) / aspect.xy + float2(0.5, 0.5);
"""),
    # 124 Gabba Kaleidoscope, the third scene: mirrored into a wallpaper, eight ways in every square, drifting.
    "wallpaper": dict(label="wallpaper", about="mirrored into a drifting wallpaper of squares, eight ways in each",
                      origin="124 Gabba Kaleidoscope", needs=[], code="""    float2 xwp_q = ((u - float2(0.5, 0.5)) * aspect.xy + float2(q11 * 0.013, q11 * 0.007)) * 3.4;
    float2 xwp_m = abs(frac(xwp_q * 0.5) * 2.0 - float2(1.0, 1.0));
    xwp_m = lerp(xwp_m, xwp_m.yx, step(xwp_m.x, xwp_m.y));
    u = float2(0.5, 0.5) + (xwp_m - float2(0.5, 0.5)) * float2(0.5625, 1.0) * 0.9;
"""),
    # 09 Handbag Kaleidoscope: two rings, the inner disc folded six ways and the outer ring twelve, turning
    # opposite ways; every eighth flash both deal a new slice of the picture.
    "tworing": dict(label="two rings", about="two-ring kaleidoscope: a six-way disc inside a twelve-way ring, turning opposite ways, re-dealt every eighth flash",
                    origin="09 Handbag Kaleidoscope", needs=[], code="""    float2 xtr_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float xtr_r = length(xtr_c);
    float xtr_in = step(xtr_r, 0.16 + 0.01 * q1);
    float xtr_sg = lerp(0.5235988, 1.0471976, xtr_in);
    float xtr_a = atan2(xtr_c.y, xtr_c.x) + lerp(-q11 * 0.12, q11 * 0.2, xtr_in);
    xtr_a = abs(xtr_a - xtr_sg * floor(xtr_a / xtr_sg) - xtr_sg * 0.5) + floor(q10 / 8.0 + q12 * 8.0) * 0.9 + xtr_in * 1.7;
    u = (float2(cos(xtr_a), sin(xtr_a)) * lerp(0.10 + (xtr_r - 0.16) * 1.1, xtr_r * 1.6, xtr_in)) / aspect.xy + float2(0.5, 0.5);
"""),
}

# ---------------------------------------------------------------- LOOKS: set col from the buffer at u
LOOKS = {
    # 17 Giants Causeway Soundsystem and its crosses (11, 15, 109): big basalt columns, each a panel of small LED
    # hexagons showing the picture at their centres. Where the picture is dark the column tops are black basalt
    # with rings of neon running out, and a third of them are speakers whose cones pump on the kick; a white ring
    # runs out on every kick; the two inks swap on the capped flash.
    "causeway": dict(label="Causeway", about="the Giant's Causeway wall: basalt columns of small LED hexes, neon rings and pumping speaker cones where it's dark",
                     origin="17 Giants Causeway Soundsystem, 11/15/109 Causeway", needs=["scr_hex", "hash"], code="""    float2 xcw_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float4 xcw_f = scr_hexc(xcw_c * 84.0);
    float3 xcw_led = tex2D(sampler_main, xcw_f.zw / 84.0 / aspect.xy + float2(0.5, 0.5)).xyz;
    float4 xcw_b = scr_hexc(xcw_c * 8.0);
    float xcw_db = scr_hexd(xcw_b.xy);
    float xcw_face = smoothstep(0.485, 0.455, xcw_db);
    float xcw_rim = smoothstep(0.36, 0.45, xcw_db) * xcw_face;
    float xcw_hg = bc_hash(xcw_b.zw);
    float xcw_rid = length(xcw_b.zw / 8.0);
    float xcw_sw = step(0.5, frac(q10 * 0.5));
    float3 xcw_na = lerp(float3(0.05, 0.90, 1.0), float3(1.0, 0.12, 0.62), xcw_sw);
    float3 xcw_nb = lerp(float3(1.0, 0.12, 0.62), float3(1.0, 0.85, 0.10), xcw_sw);
    float xcw_on = smoothstep(0.05, 0.12, max(xcw_led.x, max(xcw_led.y, xcw_led.z)));
    float xcw_dot = smoothstep(0.47, 0.36, scr_hexd(xcw_f.xy));
    float xcw_wv = sin(xcw_rid * 22.0 - q11 * 2.6) * 0.5 + 0.5;
    float3 xcw_bas = lerp(float3(0.035, 0.04, 0.07), xcw_na, xcw_wv * xcw_wv * 0.42) * (0.75 + 0.40 * xcw_hg);
    col = lerp(xcw_bas, xcw_led * 1.35, xcw_on) * (0.25 + 0.75 * xcw_dot);
    float xcw_pump = 0.15 * q22 + 0.6 * q1;
    float xcw_cr = length(xcw_b.xy);
    float xcw_cone = saturate(smoothstep(0.035, 0.0, abs(xcw_cr - (0.15 + 0.10 * xcw_pump))) + smoothstep(0.03, 0.0, abs(xcw_cr - 0.31)) * 0.6 + smoothstep(0.08, 0.0, xcw_cr));
    col = lerp(col, xcw_nb * (0.45 + 0.55 * xcw_pump), xcw_cone * step(0.70, xcw_hg) * (1.0 - xcw_on) * xcw_face);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(xcw_rid - (1.0 - q1) * 0.55)) * q1 * 0.30 * xcw_face;
    col *= lerp(xcw_face * (1.0 - 0.50 * xcw_rim), 0.80 + 0.20 * xcw_face, xcw_on);
"""),
    # 23 Flip-Dot Marquee: the bus's flip-dot sign. Round discs painted on one side, flipped to show the picture
    # (one disc per cell, read at its centre). A wave of discs turns right over every six seconds and on the drop;
    # a snare turns a row over; hats glint. A new paint on each drop.
    "flipdot": dict(label="flip-dot", about="the flip-dot bus sign: painted discs flipped by the picture, a wave turning over every 6 s and on the drop, a row on the snare",
                    origin="23 Flip-Dot Marquee", needs=["hash"], code="""    float2 xfd_c = (u - float2(0.5, 0.5)) * aspect.xy * 72.0;
    float2 xfd_i = floor(xfd_c);
    float2 xfd_f = xfd_c - xfd_i - float2(0.5, 0.5);
    float2 xfd_k = (xfd_i + float2(0.5, 0.5)) / 72.0;
    float xfd_on = step(0.26, dot(tex2D(sampler_main, xfd_k / aspect.xy + float2(0.5, 0.5)).xyz, float3(0.30, 0.55, 0.15)));
    float xfd_pt = q24 + floor(q12 * 6.0);
    xfd_pt = xfd_pt - 6.0 * floor(xfd_pt / 6.0);
    float3 xfd_pc = lerp(float3(1.0, 0.82, 0.08), float3(0.10, 0.95, 1.0), step(0.5, xfd_pt));
    xfd_pc = lerp(xfd_pc, float3(1.0, 0.25, 0.70), step(1.5, xfd_pt));
    xfd_pc = lerp(xfd_pc, float3(0.55, 1.0, 0.15), step(2.5, xfd_pt));
    xfd_pc = lerp(xfd_pc, float3(1.0, 0.50, 0.08), step(3.5, xfd_pt));
    xfd_pc = lerp(xfd_pc, float3(0.95, 0.95, 0.90), step(4.5, xfd_pt));
    float xfd_bx = xfd_k.x + xfd_k.y * 0.4;
    float xfd_p = saturate(0.5 - 0.5 * (xfd_bx - (frac(q11 / 6.0) * 4.8 - 0.75)) / 0.10);
    xfd_p += saturate(0.5 - 0.5 * (xfd_bx - ((1.0 - q23) * 1.6 - 0.8)) / 0.10) * step(0.02, q23);
    xfd_p += (1.0 - q19) * step(0.86, bc_hash(float2(xfd_i.y, q20))) * step(0.02, q19);
    float xfd_fx = abs(cos(6.2831853 * xfd_p));
    float xfd_o = lerp(xfd_on, 1.0 - xfd_on, step(0.25, frac(xfd_p)) * step(frac(xfd_p), 0.75));
    float2 xfd_d = float2(xfd_f.x / max(xfd_fx, 0.03), xfd_f.y);
    float xfd_r = length(xfd_d);
    float xfd_m = smoothstep(0.43, 0.39, xfd_r) * step(0.03, xfd_fx);
    col = float3(0.012, 0.010, 0.022) + lerp(float3(0.045, 0.045, 0.05), xfd_pc * (0.78 + 0.22 * (1.0 - xfd_r * xfd_r * 4.0)), xfd_o) * xfd_m;
    col += xfd_pc * xfd_o * (1.0 - xfd_fx) * smoothstep(0.08, 0.0, abs(xfd_f.x)) * step(abs(xfd_f.y), 0.40) * 0.7;
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.16, 0.0, length(xfd_d - float2(-0.14, -0.14))) * xfd_m * (step(0.95, bc_hash(xfd_i + float2(floor(q11 * 8.0), 1.0))) * q21 + 0.25 * q1 * xfd_o);
"""),
    # 42 Hex Marquee: an LED wall of hexagon pixels in two inks. Where the picture is bright the pixel lights in
    # the first ink; elsewhere rings of the second ink roll outward. Lit pixels swell on the capped flash, a scatter
    # flashes white on the snare, rims glint on the hats, a ring runs out on the drop; new inks on each drop.
    "hexmarquee": dict(label="hex marquee", about="Hex Marquee's two-ink LED wall: bright parts lit in one ink, rings of the other rolling out behind",
                       origin="42 Hex Marquee, 58 Ribbon Marquee", needs=["scr_hex", "hash", "hsv"], code="""    float2 xhm_c = (u - float2(0.5, 0.5)) * aspect.xy;
    float4 xhm_h = scr_hexc(xhm_c * 64.0);
    float xhm_lt = step(0.30, dot(tex2D(sampler_main, xhm_h.zw / 64.0 / aspect.xy + float2(0.5, 0.5)).xyz, float3(0.30, 0.55, 0.15)));
    float xhm_hb = frac(q12 + q24 * 0.37);
    float xhm_rid = length(xhm_h.zw / 64.0);
    float xhm_wv = sin(xhm_rid * 26.0 - q11 * 2.5) * 0.5 + 0.5;
    float xhm_d = scr_hexd(xhm_h.xy);
    float xhm_sz = 0.36 + 0.06 * q9 * xhm_lt;
    float xhm_fc = smoothstep(xhm_sz + 0.02, xhm_sz - 0.02, xhm_d);
    col = lerp(bc_hsv(xhm_hb + 0.45, 0.9, 1.0) * xhm_wv * xhm_wv * (0.18 + 0.30 * q22), bc_hsv(xhm_hb, 0.85, 1.0) * (1.25 - xhm_d * 1.2), xhm_lt);
    col = lerp(col, float3(1.0, 1.0, 1.0), step(0.95, bc_hash(xhm_h.zw + float2(q20, 1.0))) * q19);
    col += float3(1.0, 1.0, 1.0) * smoothstep(0.06, 0.0, abs(xhm_d - xhm_sz + 0.04)) * step(0.9, bc_hash(xhm_h.zw + float2(3.0, floor(q11 * 8.0)))) * q21;
    col = (col + float3(1.0, 1.0, 1.0) * smoothstep(0.03, 0.0, abs(xhm_rid - (1.0 - q23) * 0.7)) * q23) * xhm_fc;
"""),
    # 80 Closedown / 119 Newsroom: the picture on an old colour telly up close, the red, green and blue phosphor
    # stripes and the scanlines showing, blooming where it's bright.
    "crt": dict(label="CRT phosphor", about="an old telly up close: red, green and blue phosphor stripes, scanlines, bloom",
                origin="80 Closedown, 119 Newsroom, 89 Breaking Beat", needs=[], code="""    float3 xct_s = tex2D(sampler_main, u).xyz * 0.5 + (tex2D(sampler_main, u + float2(0.0015, 0.0)).xyz + tex2D(sampler_main, u - float2(0.0015, 0.0)).xyz) * 0.25;
    float2 xct_px = uv * texsize.xy / 3.0;
    float xct_k = floor(xct_px.x) - 3.0 * floor(floor(xct_px.x) / 3.0);
    float3 xct_m = lerp(lerp(float3(1.0, 0.22, 0.22), float3(0.22, 1.0, 0.22), step(0.5, xct_k)), float3(0.22, 0.22, 1.0), step(1.5, xct_k));
    col = xct_s * xct_m * (0.55 + 0.45 * sin(frac(xct_px.y) * 3.1415927)) * 2.1 + GetBlur1(u) * 0.25 + GetBlur2(u) * 0.12;
"""),
    # 82 Celtic Hologram: the picture as a hologram, six copies in rainbow layers that spread on the kick, its edges
    # glowing cyan, scanlines running up through it, a brighter band drifting, a slice slipping on the snare.
    "hologram": dict(label="hologram", about="a hologram: six rainbow layers spreading on the kick, cyan edges, scanlines rising, a slice slipping on the snare",
                     origin="82 Celtic Hologram", needs=["hash", "hsv"], code="""    float2 xho_u = u + float2(0.02 * q19 * step(0.85, bc_hash(float2(floor(uv.y * 20.0), q20))), 0.0);
    float2 xho_dir = (xho_u - float2(0.5, 0.5)) * (0.004 + 0.016 * q1) * 3.0;
    float3 xho_acc = float3(0.0, 0.0, 0.0);
    float xho_k = 0.0;
    for (int xho_i = 0; xho_i < 6; xho_i++)
    {
        float xho_l = dot(tex2D(sampler_main, xho_u + xho_dir * (xho_k - 2.5) / 6.0).xyz, float3(0.30, 0.55, 0.15));
        xho_acc += bc_hsv(xho_k / 6.0 + q11 * 0.05, 0.7, 1.0) * xho_l;
        xho_k += 1.0;
    }
    float xho_e = abs(dot(tex2D(sampler_main, xho_u).xyz - GetBlur1(xho_u), float3(0.30, 0.55, 0.15)));
    col = xho_acc * 0.24 * float3(0.6, 0.95, 1.1) + float3(0.3, 0.9, 1.0) * xho_e * 1.4;
    col *= (0.72 + 0.28 * sin(uv.y * 520.0 - q11 * 9.0)) * (1.0 + 0.35 * smoothstep(0.08, 0.0, abs(frac(uv.y * 0.7 - q11 * 0.21) - 0.5)));
    col *= 0.94 + 0.06 * bc_hash(float2(floor(q11 * 20.0), 3.0));
    col += float3(0.05, 0.18, 0.25) * GetBlur2(xho_u) * 0.6;
"""),
    # 50 Stained Glass Ceili, made dark: the picture as leaded glass. Irregular panes in black leading, each pane the
    # colour of the picture at its middle made jewel-bright, deep ruby, sapphire, emerald or amber where it's dark,
    # mottled like old glass. A new window on each drop.
    "leaded": dict(label="leaded glass", about="the picture as dark stained glass: irregular jewel panes in black leading, mottled, a new window each drop",
                   origin="50 Stained Glass Ceili, 28 Saint of the Bog", needs=["hash"], code="""    float2 xlg_c = (u - float2(0.5, 0.5)) * aspect.xy * 18.0;
    float2 xlg_g = floor(xlg_c);
    float xlg_d1 = 9.0;
    float xlg_d2 = 9.0;
    float2 xlg_pt = float2(0.0, 0.0);
    float xlg_fi = 0.0;
    for (int xlg_i = 0; xlg_i < 9; xlg_i++)
    {
        float2 xlg_o = xlg_g + float2(xlg_fi - 3.0 * floor(xlg_fi / 3.0) - 1.0, floor(xlg_fi / 3.0) - 1.0);
        float2 xlg_p = xlg_o + float2(0.15, 0.15) + float2(bc_hash(xlg_o + float2(q24 * 3.1, 0.0)), bc_hash(xlg_o + float2(5.0, q24 * 1.7))) * 0.7;
        float xlg_d = length(xlg_c - xlg_p);
        float xlg_n = step(xlg_d, xlg_d1);
        xlg_d2 = lerp(min(xlg_d2, xlg_d), xlg_d1, xlg_n);
        xlg_pt = lerp(xlg_pt, xlg_p, xlg_n);
        xlg_d1 = min(xlg_d1, xlg_d);
        xlg_fi += 1.0;
    }
    float3 xlg_s = tex2D(sampler_main, xlg_pt / 18.0 / aspect.xy + float2(0.5, 0.5)).xyz;
    float xlg_l = dot(xlg_s, float3(0.30, 0.55, 0.15));
    float3 xlg_j = saturate(float3(xlg_l, xlg_l, xlg_l) + (xlg_s - float3(xlg_l, xlg_l, xlg_l)) * 1.7);
    float xlg_h = floor(bc_hash(xlg_pt * 1.3) * 3.99);
    float3 xlg_t = lerp(lerp(float3(0.55, 0.03, 0.08), float3(0.05, 0.12, 0.55), step(0.5, xlg_h)), lerp(float3(0.03, 0.40, 0.15), float3(0.65, 0.35, 0.03), step(2.5, xlg_h)), step(1.5, xlg_h));
    float xlg_e = xlg_d2 - xlg_d1;
    col = (xlg_t * 0.14 + xlg_j * xlg_j * 1.25) * (0.80 + 0.35 * tex2D(sampler_noise_lq, xlg_c * 0.37).x) * (1.0 - 0.22 * xlg_d1) * smoothstep(0.05, 0.11, xlg_e);
    col += float3(0.05, 0.05, 0.055) * smoothstep(0.025, 0.0, abs(xlg_e - 0.03));
"""),
    # 115 Hypercolour Sleeve / 102 Aran Hypercolour: the knitting machine's Fair Isle panel. The picture knitted:
    # rows of V stitches, each stitch one colour of yarn (the picture at its middle, flattened a little), the two
    # legs of every V shaded round like yarn with a fibre texture, dark between them. A few lurex stitches glint on
    # the hats. Colour it with a palette (hypercolour heat) for the jumper itself.
    "knit": dict(label="knitted", about="the picture knitted into a Fair Isle panel: rows of V stitches, one yarn colour each, shaded and fuzzy",
                 origin="115 Hypercolour Sleeve, 102 Aran Hypercolour", needs=["hash"], code="""    float2 xkn_g = (u - float2(0.5, 0.5)) * aspect.xy * float2(90.0, 110.0);
    float2 xkn_i = floor(xkn_g);
    float2 xkn_f = xkn_g - xkn_i;
    float3 xkn_s = tex2D(sampler_main, (xkn_i + float2(0.5, 0.5)) / float2(90.0, 110.0) / aspect.xy + float2(0.5, 0.5)).xyz;
    xkn_s = floor(xkn_s * 5.0 + float3(0.5, 0.5, 0.5)) / 5.0;
    float xkn_x = abs(xkn_f.x - 0.5) - 0.25;
    float xkn_ac = xkn_x * 0.928 + (xkn_f.y - 0.5) * 0.371;
    float xkn_al = xkn_x * 0.371 - (xkn_f.y - 0.5) * 0.928;
    float xkn_e = (xkn_ac / 0.21) * (xkn_ac / 0.21) + (xkn_al / 0.60) * (xkn_al / 0.60);
    float xkn_sh = sqrt(saturate(1.0 - xkn_e));
    float xkn_fb = tex2D(sampler_noise_lq, float2(xkn_al * 3.0 + xkn_i.x * 0.37, xkn_ac * 9.0 + xkn_i.y * 0.61)).x;
    col = xkn_s * 1.15 * (0.30 + 0.85 * xkn_sh) * (0.85 + 0.30 * xkn_fb) * smoothstep(1.0, 0.85, xkn_e);
    col += float3(0.02, 0.018, 0.016) + xkn_s * 0.10 * (1.0 - smoothstep(1.0, 0.85, xkn_e));
    col += float3(1.0, 0.92, 0.70) * xkn_sh * step(0.985, bc_hash(xkn_i + float2(floor(q11 * 6.0), 2.0))) * q21 * 0.8;
"""),
}

# ---------------------------------------------------------------- POSTS: work on col after the look
POSTS = {
    # 84 Rewind's on-screen display: PLAY and its arrow in the corner, the tape counter running, the head-switching
    # noise along the bottom. For four flashes after a drop: REWIND blinking, the counter running back, noise bars
    # rolling up the picture.
    "osd": dict(label="tape OSD", about="the VCR display: PLAY and the counter, noise along the bottom; on the drop REWIND blinks, the counter runs back, bars roll up",
                origin="84 Rewind, 103 Fast Forward", needs=["words5", "scr_seg", "scr_osd", "hash", "mx_dropwin"], code="""    float xos_rw = """ + RW + """;
    float2 xos_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float xos_vl = floor(uv.y * 135.0);
    float xos_nz = bc_hash(float2(floor(uv.x * 220.0), xos_vl) + float2(floor(q11 * 60.0), 0.0));
    float xos_bar = saturate(smoothstep(0.05, 0.0, abs(frac(uv.y + q11 * 1.7) - 0.5)) + smoothstep(0.05, 0.0, abs(frac(uv.y + q11 * 1.7 + 0.33) - 0.5)) + smoothstep(0.04, 0.0, abs(frac(uv.y + q11 * 1.7 + 0.66) - 0.5))) * xos_rw;
    col = lerp(col * (1.0 - 0.3 * xos_bar), float3(xos_nz, xos_nz, xos_nz) * 0.85, saturate(xos_bar * 0.85) * step(0.42, xos_nz));
    col = lerp(col, float3(xos_nz, xos_nz, xos_nz) * 0.8, step(0.958, uv.y) * step(0.35, xos_nz));
    float2 xos_op = (xos_c - float2(-0.345, -0.225)) / float2(0.20, 0.05);
    float xos_w = lerp(bc_words5(xos_op, 13.0), bc_words5(xos_op, 14.0), xos_rw) + scr_icon((xos_c - float2(-0.432, -0.225)) / 0.024, 4.0 * xos_rw);
    xos_w = saturate(xos_w) * lerp(1.0, step(0.45, frac(q11 * 1.6)), xos_rw);
    float xos_dg = scr_clock(float2((xos_c.x - 0.255) / 0.022, (xos_c.y + 0.245) / 0.036), q11 - 30.0 * xos_rw * (1.0 - q23));
    col = lerp(col, col * 0.35, saturate(lerp(bc_words5(xos_op - float2(0.012, 0.08), 13.0), bc_words5(xos_op - float2(0.012, 0.08), 14.0), xos_rw)) * 0.6);
    col = lerp(col, float3(1.0, 1.0, 1.0), saturate(xos_w + xos_dg));
"""),
    # 103 Fast Forward, FF: the two search bars as noise rolling down (they line up with the FF search fold), speed
    # lines racing across, and FF blinking in the corner.
    "ffbars": dict(label="FF bars", about="fast forward's noise: two search bars rolling down, speed lines racing across, FF blinking; goes with FF search (instead of tape OSD)",
                   origin="103 Fast Forward", needs=["tvwords", "scr_osd", "hash"], code="""    float2 xfb_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float xfb_b = saturate(smoothstep(0.06, 0.0, abs(frac(uv.y - q11 * 0.9) - 0.5)) + smoothstep(0.05, 0.0, abs(frac(uv.y - q11 * 0.9 + 0.43) - 0.5)));
    float xfb_ln = floor(uv.y * 135.0);
    float xfb_nz = bc_hash(float2(floor(uv.x * 220.0), xfb_ln) + float2(floor(q11 * 60.0), 0.0));
    col = lerp(col * (1.0 - 0.35 * xfb_b), float3(xfb_nz, xfb_nz, xfb_nz) * 0.85, saturate(xfb_b * 0.85) * step(0.42, xfb_nz));
    float xfb_sh = bc_hash(float2(xfb_ln, floor(q11 * 4.0)));
    float xfb_x = frac(uv.x * 0.7 - q11 * 2.2 - xfb_sh * 5.0);
    col += float3(0.85, 0.85, 0.95) * step(0.965, xfb_sh) * step(xfb_x, 0.3) * xfb_x * xfb_x * 11.0;
    col = lerp(col, float3(xfb_nz, xfb_nz, xfb_nz) * 0.8, step(0.958, uv.y) * step(0.35, xfb_nz));
    float xfb_w = saturate(bc_tvwords((xfb_c - float2(-0.345, -0.225)) / float2(0.20, 0.05), 1.0) + scr_icon((xfb_c - float2(-0.432, -0.225)) / 0.024, 1.0));
    col = lerp(col, float3(1.0, 1.0, 1.0), xfb_w * step(0.45, frac(q11 * 1.6)));
"""),
    # The camcorder's viewfinder (the camera half of Errortext + tape, the best drop of the Denon night): REC and
    # its red dot blinking, corner brackets, a centre cross, the battery, the running timecode.
    "camcorder": dict(label="camcorder", about="a camcorder viewfinder: REC with the red dot blinking, corner brackets, centre cross, battery and timecode",
                      origin="84 Rewind, 103 Fast Forward", needs=["words9", "scr_seg"], code="""    float2 xcc_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 xcc_a = abs(xcc_c) - float2(0.43, 0.225);
    float xcc_tx = texsize.z * 2.2;
    float xcc_l = step(abs(xcc_a.x), xcc_tx) * step(-0.05, xcc_a.y) * step(xcc_a.y, xcc_tx) + step(abs(xcc_a.y), xcc_tx) * step(-0.05, xcc_a.x) * step(xcc_a.x, xcc_tx);
    xcc_l += (step(abs(xcc_c.y), xcc_tx * 0.5) * step(abs(xcc_c.x), 0.018) + step(abs(xcc_c.x), xcc_tx * 0.5) * step(abs(xcc_c.y), 0.018)) * step(0.004, length(xcc_c));
    xcc_l += bc_words9((xcc_c - float2(-0.315, -0.19)) / float2(0.17, 0.0425), 12.0);
    float2 xcc_bt = xcc_c - float2(0.355, -0.19);
    float xcc_bo = step(max(abs(xcc_bt.x) - 0.030, abs(xcc_bt.y) - 0.012), 0.0) * (1.0 - step(max(abs(xcc_bt.x) - 0.030 + xcc_tx, abs(xcc_bt.y) - 0.012 + xcc_tx), 0.0));
    xcc_bo += step(abs(xcc_bt.x - 0.034), 0.004) * step(abs(xcc_bt.y), 0.005);
    float xcc_bi = floor((xcc_bt.x + 0.026) / 0.0175);
    xcc_bo += step(abs(frac((xcc_bt.x + 0.026) / 0.0175) - 0.5), 0.32) * step(abs(xcc_bt.y), 0.007) * step(0.0, xcc_bi) * step(xcc_bi, 2.0 - step(0.5, frac(q11 * 0.5)));
    xcc_l += xcc_bo + scr_clock(float2((xcc_c.x - 0.235) / 0.021, (xcc_c.y - 0.175) / 0.034), q11 + 3600.0);
    col = lerp(col * 0.85, float3(0.95, 0.95, 0.95), saturate(xcc_l));
    col = lerp(col, float3(0.95, 0.08, 0.06), step(length(xcc_c - float2(-0.395, -0.19)), 0.011) * step(0.5, frac(q11)));
"""),
    # 80 Closedown / 119 Newsroom: the tube itself. The curved glass's rounded edge (it lines up with the CRT curve
    # fold), dark inside the rim, scanlines, a hum bar rolling slowly, the glass catching the room's light.
    "tube": dict(label="CRT tube", about="the old telly's tube: rounded curved edge, dark rim, scanlines, a slow hum bar, light on the glass (goes with CRT curve)",
                 origin="80 Closedown, 119 Newsroom", needs=["scr_barrel"], code="""    float2 xtu_b = scr_barrel(uv);
    float xtu_sd = scr_screen(xtu_b);
    float2 xtu_d = (xtu_b - float2(0.5, 0.5)) * aspect.xy;
    col *= (0.84 + 0.16 * sin(frac(xtu_b.y * 270.0) * 3.1415927)) * 1.1 * (0.96 + 0.06 * smoothstep(0.12, 0.0, abs(frac(xtu_b.y - q11 * 0.07) - 0.5)));
    col *= 0.55 + 0.45 * smoothstep(0.0, -0.05, xtu_sd);
    col += float3(0.035, 0.04, 0.045) * smoothstep(0.30, 0.0, length(xtu_d - float2(-0.22, -0.15)));
    col = lerp(float3(0.012, 0.012, 0.014), col, smoothstep(0.002, -0.002, xtu_sd));
"""),
    # 80 Closedown: on a drop the set is switched off and on again: the picture collapses to a bright line, then to
    # a dot that fades, then opens out again from the middle, all in under a second.
    "closedown": dict(label="closedown", about="the drop switches the telly off and on: the picture collapses to a line, a fading dot, then opens out again",
                      origin="80 Closedown", needs=[], code="""    float xcd_t = -0.8 * log2(max(q23, 0.001));
    float xcd_o = 1.0 - saturate(xcd_t / 0.22) + saturate((xcd_t - 0.62) / 0.30);
    float2 xcd_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float xcd_bd = step(abs(xcd_c.y), 0.003 + 0.30 * xcd_o * xcd_o) * step(abs(xcd_c.x), 0.004 + 0.5 * saturate(xcd_o * 3.0));
    float3 xcd_v = col * xcd_bd + float3(0.9, 0.9, 0.95) * xcd_bd * saturate(1.0 - xcd_o * 4.0);
    xcd_v += float3(0.9, 0.9, 0.95) * smoothstep(0.012, 0.004, length(xcd_c)) * (1.0 - saturate((xcd_t - 0.22) / 0.40)) * step(0.22, xcd_t);
    col = lerp(col, xcd_v, step(0.02, q23) * step(xcd_t, 0.92));
"""),
    # 89 Breaking Beat / 119 Newsroom: the news strap. A navy band across the lower third, LIVE FROM THE BROWN
    # MOUNTAIN in gold, a red tab with the tally lit on the kick, the time; the same line ticking along the bottom.
    # For four flashes after a drop the band goes red.
    "newsstrap": dict(label="news strap", about="the news strap: LIVE FROM THE BROWN MOUNTAIN in gold on navy, a tally on the kick, the time, a ticker; red after a drop",
                      origin="89 Breaking Beat, 119 Newsroom", needs=["words10", "scr_seg", "mx_dropwin"], code="""    float2 xns_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float xns_br = """ + RW + """;
    float3 xns_gd = float3(1.0, 0.82, 0.30);
    float xns_in = step(abs(xns_c.x), 0.44) * step(abs(xns_c.y - 0.175), 0.028);
    float xns_tab = step(abs(xns_c.x + 0.395), 0.045) * step(abs(xns_c.y - 0.175), 0.028);
    col = lerp(col, lerp(float3(0.02, 0.05, 0.24), float3(0.55, 0.03, 0.05), xns_br) * (0.75 + 0.5 * (xns_c.y - 0.147) / 0.056), xns_in);
    col = lerp(col, lerp(float3(0.75, 0.04, 0.06), float3(0.03, 0.06, 0.28), xns_br), xns_tab);
    col = lerp(col, xns_gd, step(abs(xns_c.y - 0.1445), 0.0025) * step(abs(xns_c.x), 0.44));
    col = lerp(col, float3(1.0, 1.0, 1.0), step(length(xns_c - float2(-0.395, 0.175)), 0.011) * (0.35 + 0.65 * q1));
    col = lerp(col, xns_gd, bc_words10((xns_c - float2(-0.065, 0.175)) / float2(0.58, 0.145), 6.0) * xns_in);
    col = lerp(col, float3(1.0, 1.0, 1.0), scr_clock(float2((xns_c.x - 0.272) / 0.020, (xns_c.y - 0.162) / 0.026), q11 + 79200.0) * xns_in);
    float xns_tk = step(abs(xns_c.y - 0.233), 0.016) * step(abs(xns_c.x), 0.44);
    float xns_tu = frac((xns_c.x + q11 * 0.07) / 0.50);
    col = lerp(col, float3(0.01, 0.02, 0.10), xns_tk * 0.85);
    col = lerp(col, float3(0.9, 0.9, 0.9), bc_words10(float2((xns_tu - 0.5) * 0.50 / 0.46, (xns_c.y - 0.233) / 0.115), 6.0) * xns_tk);
"""),
    # 54 Errortext Wall: the bezels of the wall of televisions (they line up with the TV wall fold), each screen
    # darker at its corners, one or two losing the signal to static on the snare. On its own: one picture across the
    # whole wall, as in 119 Newsroom. The wall is worked out where the fold sees it: u0, the screen with the kick
    # punch, before any fold (the TV wall fold works from the same u0 when it is the first fold), so bezels and screens
    # stay together.
    "tvbezels": dict(label="TV bezels", about="the bezels of a wall of TVs, each screen dark at its corners, static on a snare; goes with TV wall, or alone: one picture across the wall",
                     origin="54 Errortext Wall, 119 Newsroom", needs=["scr_wall", "hash", "mx_dropwin"], code="""    float4 xtb_w = scr_wall(u0);
    float2 xtb_e = abs(xtb_w.xy - float2(0.5, 0.5)) * 2.0;
    float xtb_in = step(length(max(xtb_e - float2(0.88, 0.86), float2(0.0, 0.0))) / 0.13, 1.0) * step(xtb_e.x, 1.0) * step(xtb_e.y, 1.0);
    float xtb_sn = bc_hash(floor(xtb_w.xy * float2(120.0, 90.0)) + float2(floor(q11 * 60.0), xtb_w.z * 3.0 + xtb_w.w));
    col = lerp(col, float3(xtb_sn, xtb_sn, xtb_sn) * 0.45, step(0.90, bc_hash(xtb_w.zw + float2(q20, 11.0))) * step(0.4, q19) * (1.0 - """ + RW + """));
    col *= 1.0 - 0.30 * dot(xtb_e * xtb_e, xtb_e * xtb_e);
    col = lerp(float3(0.022, 0.022, 0.026) + float3(0.03, 0.03, 0.034) * smoothstep(1.25, 1.0, max(xtb_e.x, xtb_e.y)), col, xtb_in);
"""),
    # 93 Wake.exe / 92 Bogamp: the picture on a struggling computer. Crushed to a few colours with a dither, and
    # blocks going wrong: low-bitrate squares, red and blue swapped, crushed further, or a copy of the block above.
    # A few at a time, more on the snare, a third of them for four flashes after a drop.
    "glitch": dict(label="glitch", about="a struggling computer: dithered to a few colours, blocks going wrong (low-res, swapped, repeated), a third of them after a drop",
                   origin="93 Wake.exe, 92 Bogamp", needs=["hash", "mx_dropwin"], code="""    float2 xgl_g = uv * float2(32.0, 18.0);
    float2 xgl_b = floor(xgl_g);
    float xgl_e = floor(q11 * 8.0);
    float xgl_on = step(1.0 - (0.03 + 0.30 * """ + RW + """ + 0.08 * step(0.3, q19)), bc_hash(xgl_b + float2(xgl_e, 3.0)));
    float xgl_k = floor(bc_hash(xgl_b + float2(9.0, xgl_e)) * 3.99);
    float2 xgl_cu = u - (frac(xgl_g) - float2(0.5, 0.5)) / float2(32.0, 18.0);
    float3 xgl_v = lerp(lerp(tex2D(sampler_main, xgl_cu).xyz, col.zyx, step(0.5, xgl_k)), lerp(floor(col * 2.0 + float3(0.5, 0.5, 0.5)) / 2.0, tex2D(sampler_main, u - float2(0.0, 1.0 / 18.0)).xyz, step(2.5, xgl_k)), step(1.5, xgl_k));
    col = lerp(col, xgl_v, xgl_on);
    float2 xgl_px = floor(uv * texsize.xy * 0.5);
    float xgl_dt = frac(xgl_px.x * 0.5 + xgl_px.y * 0.75) - 0.375;
    col = lerp(col, floor(col * 4.0 + float3(xgl_dt, xgl_dt, xgl_dt) + float3(0.5, 0.5, 0.5)) / 4.0, 0.55);
"""),
    # 30 HUD Ceili / 81 HUD Kells: the head-up display in one neon ink (a new ink every four beats): the gunsight's
    # dashed rings turning opposite ways, a cross, lock-on brackets jumping to a new target on each flash, scrolling
    # ladders either side, a heading tape, a radar sweeping in the corner, an LED chase stepping on the beat.
    "hud": dict(label="HUD", about="a head-up display: gunsight rings, lock-on brackets jumping each flash, ladders, heading tape, radar, LED chase",
                origin="30 HUD Ceili, 81 HUD Kells", needs=["hash", "hsv"], code="""    float2 xhu_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float3 xhu_ink = bc_hsv(0.45 + floor(q2 / 4.0) * 0.17 + q24 * 0.3, 0.7, 1.0);
    float xhu_r = length(xhu_c);
    float xhu_a = atan2(xhu_c.y, xhu_c.x);
    float xhu_w = texsize.z * 2.5;
    float xhu_l = smoothstep(xhu_w, 0.0, abs(xhu_r - 0.115)) * step(0.5, frac(xhu_a * 3.8197186 + q11 * 0.3));
    xhu_l += smoothstep(xhu_w, 0.0, abs(xhu_r - 0.165)) * step(0.35, frac(xhu_a * 1.9098593 - q11 * 0.2));
    xhu_l += step(abs(frac(xhu_a * 5.7295780) - 0.5), 0.06) * step(abs(xhu_r - 0.18), 0.008);
    xhu_l += (step(abs(xhu_c.y), xhu_w * 0.5) * step(abs(abs(xhu_c.x) - 0.055), 0.025) + step(abs(xhu_c.x), xhu_w * 0.5) * step(abs(abs(xhu_c.y) - 0.055), 0.025));
    float2 xhu_t = (float2(bc_hash(float2(q10, 1.0)), bc_hash(float2(q10, 2.0))) - float2(0.5, 0.5)) * float2(0.6, 0.32);
    float xhu_s = 0.045 + 0.06 * q9;
    float2 xhu_d = abs(xhu_c - xhu_t);
    xhu_l += step(abs(max(xhu_d.x, xhu_d.y) - xhu_s), xhu_w * 0.7) * step(xhu_s * 0.55, min(xhu_d.x, xhu_d.y));
    xhu_l += step(abs(abs(xhu_c.x) - 0.40), 0.012) * step(abs(frac(xhu_c.y * 25.0 + q11 * 0.8 * sign(xhu_c.x)) - 0.5), 0.07) * step(abs(xhu_c.y), 0.18);
    xhu_l += step(abs(xhu_c.x) - 0.388, xhu_w * 0.5) * step(-xhu_w * 0.5, abs(xhu_c.x) - 0.388) * step(abs(xhu_c.y), 0.18);
    xhu_l += step(abs(xhu_c.y + 0.235), 0.009) * step(abs(frac(xhu_c.x * 30.0 + q11 * 0.5) - 0.5), 0.06) * step(abs(xhu_c.x), 0.22);
    float2 xhu_rc = xhu_c - float2(0.40, 0.195);
    float xhu_rr = length(xhu_rc) / 0.06;
    float xhu_ra = frac(atan2(xhu_rc.y, xhu_rc.x) * 0.1591549 - q11 * 0.5);
    xhu_l += (smoothstep(0.05, 0.0, abs(xhu_rr - 1.0)) + smoothstep(0.05, 0.0, abs(xhu_rr - 0.5)) * 0.6 + pow(xhu_ra, 8.0) * 0.55) * step(xhu_rr, 1.02);
    float xhu_ci = floor((xhu_c.x + 0.24) / 0.03);
    float xhu_ch = step(abs(xhu_ci - (q2 - 16.0 * floor(q2 / 16.0))), 0.5) * step(0.0, xhu_ci) * step(xhu_ci, 15.0);
    xhu_l += step(length(float2(frac((xhu_c.x + 0.24) / 0.03) - 0.5, (xhu_c.y - 0.245) / 0.03)), 0.28) * step(abs(xhu_c.x), 0.24) * (0.3 + 0.7 * xhu_ch);
    col = col * 0.92 + xhu_ink * saturate(xhu_l) * 0.85;
"""),
    # 72 Rain on the Window: looking through a wet window. The glass misted over, drops on it each holding a tiny
    # upside-down picture, and drops running down wiping clear trails through the mist.
    "rain": dict(label="rain on glass", about="through a wet window: misted glass, drops each holding a tiny upside-down picture, runners wiping clear trails",
                 origin="72 Rain on the Window", needs=["hash"], code="""    float2 xra_c = (uv - float2(0.5, 0.5)) * aspect.xy;
    float2 xra_g = xra_c * float2(30.0, 30.0);
    float2 xra_id = floor(xra_g);
    float2 xra_p = float2(0.25, 0.25) + float2(bc_hash(xra_id), bc_hash(xra_id + float2(7.0, 3.0))) * 0.5;
    float xra_sz = 0.12 + 0.22 * bc_hash(xra_id + float2(1.0, 9.0));
    float2 xra_dv = xra_g - xra_id - xra_p;
    float xra_dr = smoothstep(xra_sz, xra_sz * 0.8, length(xra_dv)) * step(0.45, bc_hash(xra_id + float2(4.0, 4.0)));
    float xra_cx = floor(xra_c.x * 14.0);
    float xra_sp = 0.18 + 0.25 * bc_hash(float2(xra_cx, 2.0));
    float xra_hy = frac(bc_hash(float2(xra_cx, 5.0)) + q11 * xra_sp * 0.4) * 0.80 - 0.40;
    float xra_lx = (frac(xra_c.x * 14.0) - 0.5 - 0.12 * sin(xra_c.y * 30.0 + xra_cx)) / 14.0;
    float xra_run = smoothstep(0.016, 0.010, length(float2(xra_lx, (xra_c.y - xra_hy) * 0.7))) * step(0.5, bc_hash(float2(xra_cx, 8.0)));
    float xra_tr = smoothstep(0.009, 0.004, abs(xra_lx)) * step(xra_c.y, xra_hy) * step(xra_hy - 0.30, xra_c.y) * step(0.5, bc_hash(float2(xra_cx, 8.0)));
    float xra_clr = saturate(xra_dr + xra_run + xra_tr * 0.85);
    float3 xra_mist = GetBlur2(u) * 0.75 + float3(0.035, 0.04, 0.05);
    float3 xra_in = tex2D(sampler_main, u - xra_dv / float2(30.0, 30.0) / aspect.xy * 2.5 - float2(0.0, 0.02)).xyz;
    col = lerp(lerp(col, xra_mist, 0.65), col, xra_tr * 0.85);
    col = lerp(col, xra_in * 1.1, saturate(xra_dr + xra_run));
    col += float3(0.25, 0.27, 0.30) * smoothstep(0.06, 0.0, length(xra_dv + float2(0.05, 0.06))) * xra_dr;
"""),
}
