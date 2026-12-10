"""Mixer SOURCES from Harry Clarke (1889-1931), the Irish stained-glass artist and illustrator (29 Nov 2026: Benji loves
the stained-glass saints, St Patrick and the like, and asked for Harry Clarke).

    clarkewin   Clarke windows: one of his panels big in the middle, backlit in a dark bay, two more at the sides. The
                kick flares the light white-hot through the middle of the glass, the snare lights a side panel, each
                capped hit punches the panel 8% bigger and throws shafts of its colours out over the stone; shafts of
                light sweep across the glass; while the tune runs another panel (or a close-up of one) dissolves in
                on the bars; on each drop the glass shatters, the bare light blazes in the empty bay, and the pieces
                come back together over a bar as the next window
    clarkefig   Clarke figures: a figure cut out of his book illustrations (Poe 1919-23, Andersen 1916), bigger than
                the screen is high, ink black and two jewel colours at full strength, swinging on every kick, a
                sunburst in its jewel behind it and one of his windows huge behind that (the snare lights it); another
                figure and jewel dissolve in on the bars, and on each drop the figure bursts into pieces and comes
                back as the next
    clarkepan   a whole Clarke window (the Sacred Heart chapel's three lights, or the Clontarf window): the camera
                drifts over it, and while the tune runs glides on the beat to other parts of it, closer and further;
                each kick throws white-hot sunlight through a new part of the glass; on each drop the camera pulls
                back, the whole window shatters across the screen and comes back together over a bar as the other
                window

10 Dec 2026, after the location test (Benji: "Harry Clark stuff is cool but I need it all to be more dynamic and
bombastic"; "Doesn't have to be bangface level, but we want a bit more action"): they were gentle by design (the light
breathing, a glint after the kick, a new window lighting piece by piece on the drop). The pieces of the new version are
in "clk_fx" below, shared by all three and by "saints" (originals.py): the capped hit eased (clk_hit), the drop's burst
(clk_burst, clk_shards), the steps on the beat clock (clk_steps) and the shafts of light (clk_rays).
They react with light, scale and eased motion. The same night Benji found the pack's tearing "a bit jarring on the eyes
after long periods", so there is no hard cut, flip or stutter in here: a change of picture is a dissolve of a sixth of
a second or a glide, and the one thing that breaks the picture up is the burst, once a drop, eased out and back.

THE FLASH RULE AND THE "FREE" SWITCH. THE FLASH RULE (mixer.py) lets only the capped channel (q9) and the drop change a
large area's brightness. For this round the rule was lifted: the round's coordinator relayed Benji's "Forget the safety
thing it's all good. Flash away" and "Remove the flash limit anywhere it exists" on 10 Dec (on another branch q9 itself
now fires on every kick), so here the kick (q1) and the snare (q19) flare the glass too. Everything that depends on
that goes through clk_kick() and clk_snare(), and FREE below turns both off: with FREE = False the flares, the punch
and the shafts answer to q9 and the drop alone, as the rule had it. Measured flashes a second are in the commit message.

The glass is Clarke's own: photographs of his windows (cropped, levelled, not cut into panes by us), so every lead line
is his. No mosaic or pane overlay (Benji had the "leaded" look removed): the only time the glass is in pieces is the
bar after a drop, while it is in the air. The pictures are public-domain or CC0
photographs and scans, listed in "ARTWORK SOURCES.txt"; photo_tools/clarke_sheet.swift crops them into the cells in
clarke_cells/ (the figures are cut out by couture_cut colour), and clarke_cells/make_sheets.py tiles them into one
sheet, textures/bc_clarke.png (2048 x 2048, colour), so each source costs one texture unit, as a front and as a back:
    top half      8 window panels of 512 px, 4 x 2 (0 St Patrick, 1 the Dingle saint, 2 St Brigid, 3 St Dymphna, 4-7
                  the Geneva Window: Brigid, the lovers, the knight, the sleepers)
    bottom left   2 whole windows of 512 x 1024, stretched (0 the Sacred Heart chapel's three lights, 1 the Clontarf
                  window); clk_window puts their shape back
    bottom right  4 cut-out figures of 512 px, 2 x 2 (Ligeia, the Tell-Tale Heart, a Poe plate, the Elf Hill dancers),
                  their colours lifted into 0.25..1 on black, so max(r, g, b) > 0.15 is the silhouette
No text: the crops leave out every inscription and caption in the glass and the plates.
THE PART CONTRACT at the top of mixer.py holds: each sets s from c, reads only the shared q-variables and the beat
clock, sits on near black. No loops, four to six texture reads (the noise among them): all three run as a BACK too.
"""
from mixer import _indent

NFIG = 4

# False: the kick and the snare no longer flare the glass (clk_kick and clk_snare give 0), so only the capped hit and
# the drop change a large area, as THE FLASH RULE in mixer.py has it. True: this round's rule (see above).
FREE = True

NEEDS = {
    # clk_pane(p, k): window panel k (0-7), p centred (-0.5..0.5 is the panel, y down), black outside;
    # clk_window(p, k): whole window k (0-1), p in window heights, centred; clk_fig(p, k): cut-out figure k (0-3)
    "clk_sheet": """sampler sampler_fw_bc_clarke;
float3 clk_pane(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.003), float2(0.997, 0.997));
    float row = floor(k / 4.0 + 0.001);
    float col = k - row * 4.0;
    return tex2D(sampler_fw_bc_clarke, float2((col + q.x) * 0.25, (row + q.y) * 0.25)).xyz * inb;
}
float clk_aspect(float k)
{
    return lerp(0.614, 0.526, k);
}
float3 clk_window(float2 p, float k)
{
    float2 q = float2(p.x / clk_aspect(k), p.y) + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.002, 0.002), float2(0.998, 0.998));
    return tex2D(sampler_fw_bc_clarke, float2((k + q.x) * 0.25, 0.5 + q.y * 0.5)).xyz * inb;
}
float3 clk_fig(float2 p, float k)
{
    float2 q = p + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(k / 2.0 + 0.001);
    float col = k - row * 2.0;
    return tex2D(sampler_fw_bc_clarke, float2((2.0 + col + q.x) * 0.25, (2.0 + row + q.y) * 0.25)).xyz * inb;
}
""",
    # the steady light through the glass: the bass breathes it slowly; old glass is never quite even, so a slow grain
    # moves over it. (The hits are the sources' own: clk_fx.)
    "clk_light": """float clk_light(float2 p)
{
    float g = tex2D(sampler_noise_lq, p * 1.7 + float2(q11 * 0.011, q11 * 0.007)).x;
    return (0.80 + 0.10 * clamp(q3 - 1.0, -0.6, 1.0)) * (0.90 + 0.16 * g);
}
""",
    # What makes them hit (10 Dec), shared by the three sources here and by "saints":
    #   clk_hit()      the capped hit, eased: 1 on the flash, a third left after 0.15 s (q9 itself is gone in 0.1 s,
    #                  too short for a punch to read)
    #   clk_kick(), clk_snare()   the kick and snare envelopes as light (0 with FREE off: see the top of the file)
    #   clk_dropbars() bars since the last drop (q23 halves every 0.8 s; a bar is 240 / bt_bpm s); 9 before the first
    #                  drop and once twelve capped hits have gone by, so the lab's bar-1 accent (q23 to 0.45 with no
    #                  new drop) is not taken for one
    #   clk_burst()    the drop's burst: x = how far the pieces are out (0 whole, 1 furthest: out over the first third
    #                  of the bar, eased, and back by its end), y = 0 while the old picture flies out, 1 once the new
    #                  one comes back
    #   clk_steps(a, b) the step the picture is on, for changes on the beat clock: x = its number (a hash seed; x - 1
    #                  is the step before), y = how far the steps are in charge (1 while the tune runs: energy up and a
    #                  kick in the last second or so; easing to 0 in a breakdown and for the bar of a burst, where the
    #                  source shows its home picture), z = seconds since this step began, w = a step's length in
    #                  seconds. a steps a beat (0.25: one a bar), b for the sixteen capped hits after a drop. With no
    #                  tempo yet the kicks are the beats. A source eases from the last step's picture to this one's
    #                  over z (a dissolve, a glide): 10 Dec, Benji: "the tearing is getting a bit jarring on the eyes
    #                  after long periods", so nothing here hard-cuts, flips or stutters; the first version did
    #                  (cuts, mirror images, flurries of sixteenths) and was taken out.
    #   clk_rays(p, t) shafts of light fanning from the point p is measured from, turning with t: 0..1
    #   clk_shards(p, e, n)   the picture broken into 2 n x n triangles, each flown out from the middle by e (0: whole)
    #                  and tumbling: xy = where on the picture this pixel reads, z = 1 on a piece and 0 between them,
    #                  w = 1 as a piece turns face on (a glint). Every pixel looks only at the piece whose place it is
    #                  in, so no loop: one hash pair, two turns.
    #   clk_jewel(k)   sapphire, ruby, emerald, amethyst, gold (k mod 5)
    "clk_fx": """float clk_hit()
{
    return exp(-mx_since_flash() * 7.0);
}
float clk_kick()
{
    return %(kick)s;
}
float clk_snare()
{
    return %(snare)s;
}
float clk_dropbars()
{
    return lerp(9.0, -log(max(q23, 0.000001)) * 1.1542 / clamp(240.0 / max(bt_bpm, 60.0), 1.0, 2.4), step(q30, 12.5));
}
float2 clk_burst()
{
    float t = clk_dropbars();
    float o = saturate(t / 0.3);
    float b = saturate((t - 0.3) / 0.7);
    float e = (1.0 - (1.0 - o) * (1.0 - o) * (1.0 - o)) * (1.0 - b * b * (3.0 - 2.0 * b));
    return float2(e, step(0.3, t));
}
float4 clk_steps(float slow, float fast)
{
    float w = smoothstep(0.40, 0.70, q22) * (1.0 - smoothstep(1.2, 1.9, mx_since_kick())) * smoothstep(1.0, 1.25, clk_dropbars());
    float sr = lerp(slow, fast, step(q30, 15.5));
    float len = 60.0 / max(bt_bpm, 60.0) / sr;
    float bp = bt_beats * sr;
    float kp = q2 * sr + 0.001;
    float n = bt_lock > 0.0 ? floor(bp) : floor(kp);
    float t = bt_lock > 0.0 ? frac(bp) * len : lerp(9.0, mx_since_kick(), step(frac(kp), sr * 0.5));
    n = n - 1024.0 * floor(n / 1024.0);
    return float4(n, w, t, len);
}
float clk_rays(float2 p, float t)
{
    float a = atan2(p.x, p.y);
    float r1 = 0.5 + 0.5 * sin(a * 9.0 + t);
    float r2 = 0.5 + 0.5 * sin(a * 23.0 - t * 1.6 + 2.0);
    return r1 * r1 * r1 * (0.55 + 0.45 * r2);
}
float4 clk_shards(float2 p, float e, float n)
{
    float2 pr = bc_rot(p, 0.42);
    float2 g = pr / (1.0 + e) * n;
    float2 id = floor(g);
    float2 f = g - id - float2(0.5, 0.5);
    float dd = step(0.5, bc_hash(id + float2(11.3, 4.1))) * 2.0 - 1.0;
    float tri = step(0.0, f.x * dd + f.y) * 2.0 - 1.0;
    float2 h = float2(bc_hash(id * 2.0 + float2(tri, 3.1)), bc_hash(id * 2.0 + float2(7.7, tri)));
    float2 cc = (id + float2(0.5, 0.5) + float2(dd, 1.0) * tri / 6.0) / n;
    float2 pc = cc * (1.0 + e) + (h - float2(0.5, 0.5)) * e * 0.6 / n;
    float2 l = bc_rot(pr - pc, (h.x - 0.5) * 7.0 * e);
    float tum = cos(h.y * 6.2832 + e * (4.0 + 9.0 * h.x));
    float air = saturate(e * 4.0);
    l.x = l.x / lerp(1.0, max(abs(tum), 0.12), air);
    float2 f0 = (cc + l) * n - id - float2(0.5, 0.5);
    float on = step(max(abs(f0.x), abs(f0.y)), 0.5) * step(0.0, (f0.x * dd + f0.y) * tri);
    return float4(bc_rot(cc + l, -0.42), on, pow(abs(tum), 14.0) * air);
}
float3 clk_jewel(float k)
{
    float j = k - 5.0 * floor(k / 5.0);
    float3 w = float3(0.20, 0.35, 1.0);
    w = lerp(w, float3(1.0, 0.12, 0.22), step(0.5, j));
    w = lerp(w, float3(0.10, 0.85, 0.45), step(1.5, j));
    w = lerp(w, float3(0.70, 0.25, 1.0), step(2.5, j));
    w = lerp(w, float3(1.0, 0.72, 0.20), step(3.5, j));
    return w;
}
""" % dict(kick="q1" if FREE else "0.0", snare="q19" if FREE else "0.0"),
}
NEED_DEPS = {"clk_fx": ["mx_since", "hash", "rot"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= clarkewin
# One panel big in the middle (0.52 high, 8% bigger on each capped hit), two more at the sides behind dark stone
# mullions.
#   the light    shafts of light fan down across the glass and sweep with the bass travel (a lurch on each capped
#                hit); the sun stands behind one part of the glass and drifts
#   the kick     flares that part white-hot: the glass's own colours driven up until the light pieces burn out to
#                white, the leads hazing over at the very middle; a glint still runs across after it
#   the snare    lights the side panels, left and right in turn
#   capped hit   the punch, a lift over the whole panel, and twelve hard-edged shafts of the glass's own colours thrown
#                out over the stone (the colour at each angle is read from the glass on the way out)
#   the steps    while the tune runs (clk_steps: one a bar, two a bar after a drop) two steps in three dissolve to
#                another panel, nearly half of those to a close-up of it; the new picture arrives 8% big and settles,
#                with a swell of light. In a breakdown the visit's own panel stays.
#   the drop     the glass shatters and flies out over the whole screen, the bare light blazes in the empty bay, and
#                the pieces come back together by the end of the bar as the next window
# The hats spark on the brightest pieces. Dark panels (St Brigid, St Dymphna, the Geneva Brigid) are lifted so a step
# to one does not sag.
src("clarkewin", "Clarke windows", "a Harry Clarke window panel blazing in a dark bay: white-hot on the kick, a new panel dissolving in on the bars, shattering on the drop",
    "new (Harry Clarke): photographs of his windows (St Patrick, St Brigid, St Dymphna, Dingle, the Geneva Window)",
    ["clk_sheet", "clk_light", "clk_fx", "hash", "mx_since"],
    """float hit = clk_hit();
float kk = clk_kick();
float2 bu = clk_burst();
float4 st = clk_steps(0.25, 0.5);
float h0 = bc_hash(float2(st.x, 1.3 + q12));
float h1 = bc_hash(float2(st.x, 5.9 + q12));
float h2 = bc_hash(float2(st.x, 9.1 + q12));
float g0 = bc_hash(float2(st.x - 1.0, 1.3 + q12));
float g1 = bc_hash(float2(st.x - 1.0, 5.9 + q12));
float g2 = bc_hash(float2(st.x - 1.0, 9.1 + q12));
float live = step(0.999, st.y);
float sm = smoothstep(0.0, 0.16, st.z);
float mx2 = lerp(st.y, sm, live);
float kb = floor(q12 * 8.0) + 3.0 * (q24 - 1.0 + bu.y);
float ka = kb + live * step(0.35, g0) * floor(1.0 + g1 * 6.999);
ka = ka - 8.0 * floor(ka / 8.0);
float kn = kb + step(0.35, h0) * floor(1.0 + h1 * 6.999);
kn = kn - 8.0 * floor(kn / 8.0);
float za = 1.0 + 0.9 * live * step(0.35, g0) * step(0.55, g2);
float zn = 1.0 + 0.9 * step(0.35, h0) * step(0.55, h2);
float2 oa = (float2(g1, frac(g0 * 7.3)) - float2(0.5, 0.5)) * 0.46 * step(1.5, za);
float2 ob = (float2(h1, frac(h0 * 7.3)) - float2(0.5, 0.5)) * 0.46 * step(1.5, zn);
float wsz = 0.52 * (1.0 + 0.08 * hit + 0.02 * q1);
float2 wp = c / wsz;
float4 sh = clk_shards(wp, bu.x * 1.1, 6.0);
float won = sh.z * step(max(abs(sh.x), abs(sh.y)), 0.5);
float3 wpa = clk_pane(sh.xy / za + oa, ka) * (1.0 + 0.35 * step(abs(ka - 2.0), 0.5) + 0.12 * step(2.5, ka) * step(ka, 4.5));
float3 wpn = clk_pane(sh.xy / (zn * (1.08 - 0.08 * sm)) + ob, kn) * (1.0 + 0.35 * step(abs(kn - 2.0), 0.5) + 0.12 * step(2.5, kn) * step(kn, 4.5));
float3 wa = lerp(wpa, wpn, mx2) * won;
float wl0 = dot(wa, float3(0.3, 0.55, 0.15));
float3 wg = max(lerp(float3(wl0, wl0, wl0), wa, 1.35), float3(0.0, 0.0, 0.0));
float2 lp = float2(0.20 * sin(q4 * 0.31), 0.16 * sin(q4 * 0.23 + 1.0) - 0.08);
float hc = exp(-dot(wp - lp, wp - lp) * 4.5);
float ray = clk_rays(wp - float2(lp.x * 2.0, -0.9), q4 * 2.5 + 1.2 * (q10 - hit));
float wl = clk_light(c) * (0.85 + 0.55 * ray);
float fla = kk * (0.30 + 1.10 * hc) + 0.40 * hit + 0.80 * q23 + 0.30 * (1.0 - sm) * live;
float wsk = mx_since_kick();
float wgl = smoothstep(0.035, 0.0, abs(wp.x + wp.y * 0.45 - (wsk * 2.4 - 0.7))) * step(wsk, 0.6) * 0.35;
float wsp = q21 * step(0.82, wl0) * step(0.85, bc_hash(floor(wp * 60.0) + float2(q28, 3.0))) * 0.4;
float3 wcol = wg * (wl + fla + wgl + wsp + 1.5 * sh.w);
wcol += float3(1.0, 0.95, 0.86) * fla * (wl0 * wl0 * (0.5 + 0.9 * hc) + 0.22 * hc * hc * hc) * won;
float2 ed = abs(wp) - float2(0.5, 0.5);
float edm = max(ed.x, ed.y);
float wout = length(max(ed, float2(0.0, 0.0)));
float3 ec = clk_pane(wp / max(max(abs(wp.x), abs(wp.y)), 0.01) * 0.40, kb - 8.0 * floor(kb / 8.0));
float bang = max(kk, hit);
float sbm = step(0.5, frac(atan2(wp.y, wp.x) * 1.9099 + q4 * 0.02 + 0.08 * (q10 - hit)));
float slen = 0.04 + 0.42 * bang + 0.50 * q23;
float3 o = float3(0.018, 0.016, 0.024) * (0.8 + 0.4 * tex2D(sampler_noise_lq, c * 3.0).x);
o += ec * (0.16 * wl * exp(-wout * 14.0) + sbm * smoothstep(slen, slen * 0.5, wout) * (0.20 + 1.0 * bang + 0.8 * q23));
float wside = sign(c.x + 0.0001);
float2 sp = (c - float2(wside * 0.555, 0.0)) / 0.489;
float sk = floor(q12 * 8.0) + 3.0 * q24 + 1.5 + 0.5 * wside;
sk = sk - 8.0 * floor(sk / 8.0);
float slit = step(0.0, wside * (frac(q20 * 0.5) * 4.0 - 1.0));
float3 sg = clk_pane(sp, sk) * (0.34 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0) + 0.9 * clk_snare() * slit + 0.25 * hit);
o = max(o, sg * step(abs(c.x), 0.60));
float hr = dot(wp, wp);
float3 hole = (float3(1.0, 0.95, 0.85) * 1.4 * exp(-hr * 18.0) + float3(1.0, 0.62, 0.22) * (0.30 + 0.45 * sbm) * exp(-hr * 2.5)) * (0.12 + 1.5 * q23);
o = lerp(o, hole, step(edm, 0.0));
s = lerp(o, wcol, won);
""")

# ================================================================= clarkefig
# A cut-out figure from his illustrations, 0.66 high (the screen is 0.56: the top of its head and its feet are off
# the edge), 8% bigger on each capped hit. His black ink stays black; his tones go through two jewels at full
# strength (the deep one in the shadows, the visit's own in the lights, white at the very top) with his own colours,
# pushed, through them. Every kick sets it swinging about its feet, left and right in turn: it starts from where it
# stands, leans out about ten degrees in a tenth of a second and swings back past upright, dying away (a struck
# pendulum: no jump). Behind it a sunburst of fourteen hard-edged bars in the jewel, which the kick and the capped hit
# throw out; behind that one of the window panels, twice the screen's height and drifting, which the snare lights.
# While the tune runs another figure and jewel dissolve in on the bars (clk_steps: two steps in three; twice a bar
# after a drop). On each drop the figure bursts into pieces and comes back together over the bar as the next one. The
# hats spark on its brightest colours. (Until 10 Dec: a new figure every eight snares, lighting up brightest first.)
src("clarkefig", "Clarke figures", "a figure cut from Harry Clarke's illustrations, bigger than the screen, in jewel colours, swinging on the kick over a sunburst and a window",
    "new (Harry Clarke): his illustrations for Poe (1923) and Andersen (1916)",
    ["clk_sheet", "clk_fx", "hash", "rot", "mx_since"],
    """float hit = clk_hit();
float kk = clk_kick();
float2 bu = clk_burst();
float4 st = clk_steps(0.25, 0.5);
float h0 = bc_hash(float2(st.x, 2.3 + q12));
float h1 = bc_hash(float2(st.x, 6.9 + q12));
float g0 = bc_hash(float2(st.x - 1.0, 2.3 + q12));
float g1 = bc_hash(float2(st.x - 1.0, 6.9 + q12));
float live = step(0.999, st.y);
float sm = smoothstep(0.0, 0.16, st.z);
float mx2 = lerp(st.y, sm, live);
float fb0 = floor(q12 * %(n)d.0) + q24 - 1.0 + bu.y;
float fka = fb0 + live * step(0.3, g0) * floor(1.0 + g1 * 2.999);
fka = fka - %(n)d.0 * floor(fka / %(n)d.0);
float fkn = fb0 + step(0.3, h0) * floor(1.0 + h1 * 2.999);
fkn = fkn - %(n)d.0 * floor(fkn / %(n)d.0);
float fja = floor(q12 * 5.0) + q24 + live * step(0.3, g0) * floor(1.0 + frac(g0 * 5.7) * 3.999);
float fjn = floor(q12 * 5.0) + q24 + step(0.3, h0) * floor(1.0 + frac(h0 * 5.7) * 3.999);
float3 jew = lerp(clk_jewel(fja), clk_jewel(fjn), mx2);
float3 jdeep = lerp(clk_jewel(fja + 2.0), clk_jewel(fjn + 2.0), mx2);
float tk = mx_since_kick();
float sw = (frac(q2 * 0.5) * 4.0 - 1.0) * exp(-tk * 5.0) * sin(tk * 13.0);
float fsz = 0.66 * (1.0 + 0.08 * hit + 0.03 * q1);
float2 fc0 = c - float2(0.10 * sw + 0.012 * sin(q11 * 0.23), 0.006 * sin(q11 * 0.31));
float2 fp = (bc_rot(fc0 - float2(0.0, 0.30), 0.30 * sw) + float2(0.0, 0.30)) / fsz;
float4 sh = clk_shards(fp, bu.x * 1.4, 7.0);
float3 fv = lerp(clk_fig(sh.xy, fka), clk_fig(sh.xy, fkn), mx2) * sh.z;
float fin = smoothstep(0.10, 0.20, max(fv.x, max(fv.y, fv.z)));
float3 ft = saturate((fv - float3(0.25, 0.25, 0.25)) / 0.75);
float fl0 = dot(ft, float3(0.3, 0.55, 0.15));
float3 fown = saturate(lerp(float3(fl0, fl0, fl0), ft, 2.4));
float3 fjm = lerp(jdeep * 0.55, jew, smoothstep(0.25, 0.62, fl0)) * (0.35 + 1.1 * fl0);
fjm = lerp(fjm, float3(1.0, 0.97, 0.90), smoothstep(0.80, 0.98, fl0) * 0.8);
float3 fcol = lerp(fown, fjm, 0.72) * smoothstep(0.05, 0.25, fl0);
fcol *= 1.0 + 0.5 * kk + 0.4 * hit + 0.5 * q23 + 1.5 * sh.w + 0.3 * (1.0 - sm) * live;
fcol += float3(1.0, 0.96, 0.90) * fl0 * fl0 * (0.8 * hit + 0.5 * kk);
fcol += jew * step(0.80, fl0) * q21 * step(0.8, bc_hash(floor(fp * 70.0) + float2(q28, 7.0))) * 0.5;
float fsd = smoothstep(0.10, 0.20, dot(clk_fig(fp * 0.985 - float2(0.022, 0.016), lerp(fka, fkn, step(0.5, mx2))), float3(0.34, 0.33, 0.33))) * abs(2.0 * mx2 - 1.0) * step(bu.x, 0.002);
float bk = floor(q12 * 8.0) + 5.0 * q24 + 2.0;
bk = bk - 8.0 * floor(bk / 8.0);
float2 fbp = (c - float2(0.05 * sin(q11 * 0.05), 0.04 * cos(q11 * 0.04))) / (1.1 * (1.0 + 0.05 * hit));
float3 fbk = clk_pane(fbp, bk) * (0.26 + 0.03 * clamp(q3 - 1.0, -0.6, 1.0) + 0.45 * clk_snare() + 0.25 * q23);
fbk *= 1.0 - 0.75 * fsd;
float fbar = step(0.5, frac(atan2(c.y, c.x) * 2.2282 + q4 * 0.06 + 0.25 * (q10 - hit)));
float flen = 0.16 + 0.30 * kk + 0.25 * hit + 0.30 * q23;
fbk += jew * fbar * smoothstep(flen, flen * 0.55, length(c)) * (0.10 + 0.75 * max(kk, hit) + 0.5 * q23);
fbk += jew * (0.10 + 0.5 * hit + 0.3 * kk) * exp(-dot(c, c) * 7.0);
fbk += float3(0.010, 0.008, 0.016);
s = lerp(fbk, fcol, fin);
""" % {"n": NFIG})

# ================================================================= clarkepan
# A whole window. In a breakdown the camera drifts up and down it and across it, close (the window two and two thirds
# of a screen high), with shafts of light sweeping across the glass. While the tune runs it moves on the beat clock
# (clk_steps: every second beat, every beat after a drop): two steps in three it glides to another part of the window,
# closer or further off, easing in and out over half the step and resting for the other half. The camera keeps to the
# lights: the top third of both windows is dark tracery. Each kick throws white-hot sunlight through a new part of the
# picture (a third of the screen across; q5 picks the place), each capped hit punches 8% closer and lifts all of the
# glass. On each drop the camera pulls back fast (a tenth of a bar, eased), so the whole window stands in the middle of
# the screen, and the window shatters: the pieces fly out across the screen, a gold sunburst with a white-hot middle
# blazes in the shape of the window's own openings, shafts of the glass's colours fan out over the dark on either
# side, and by the end of the bar the pieces have come back together as the other window; then the camera pushes back
# in over a third of a bar. The hats spark on the brightest pieces. (Until 10 Dec the capped flash was kept out of this
# one and its brightest glass held down, to stay inside the flash rule: see the top of the file.)
src("clarkepan", "Clarke window pan", "a whole Harry Clarke window: the camera gliding about it on the beat, sunlight flaring through it on the kick, the window shattering on the drop",
    "new (Harry Clarke): photographs of the Sacred Heart chapel window and the Clontarf window",
    ["clk_sheet", "clk_light", "clk_fx", "hash"],
    """float hit = clk_hit();
float kk = clk_kick();
float2 bu = clk_burst();
float4 st = clk_steps(0.5, 1.0);
float h0 = bc_hash(float2(st.x, 4.3 + q12));
float h1 = bc_hash(float2(st.x, 8.9 + q12));
float h2 = bc_hash(float2(st.x, 12.1 + q12));
float g0 = bc_hash(float2(st.x - 1.0, 4.3 + q12));
float g1 = bc_hash(float2(st.x - 1.0, 8.9 + q12));
float g2 = bc_hash(float2(st.x - 1.0, 12.1 + q12));
float db = clk_dropbars();
float wide = smoothstep(0.0, 0.10, db) * (1.0 - smoothstep(0.9, 1.3, db));
float gm = smoothstep(0.0, 0.5 * st.w, st.z);
float pk = floor(q12 * 2.0) + q24 - 1.0 + bu.y;
pk = pk - 2.0 * floor(pk / 2.0);
float2 pd = float2(sin(q4 * 0.12 + q12 * 6.0), sin(q4 * 0.18 + q12 * 9.0));
float2 ja = lerp(pd, float2(g1, frac(g0 * 7.3)) * 2.0 - float2(1.0, 1.0), step(0.35, g0));
float2 jn = lerp(pd, float2(h1, frac(h0 * 7.3)) * 2.0 - float2(1.0, 1.0), step(0.35, h0));
float2 pj = lerp(pd, lerp(ja, jn, gm), st.y);
float za = lerp(1.5, lerp(1.0, 2.3, step(0.5, g2)), step(0.35, g0));
float zn = lerp(1.5, lerp(1.0, 2.3, step(0.5, h2)), step(0.35, h0));
float pz = lerp(1.5, lerp(za, zn, gm), st.y);
float ph = lerp(pz, 0.60, wide) * (1.0 + 0.08 * hit + 0.03 * clamp(q3 - 1.0, -0.6, 1.0));
float pw = clk_aspect(pk) * ph;
float2 pc = float2(max(pw - 0.92, 0.0) * 0.5 * pj.x, max(ph - 0.50, 0.0) * 0.5 * (0.375 + 0.625 * pj.y)) * (1.0 - wide);
float2 pp = (c + pc) / ph;
float4 sh = clk_shards(pp, bu.x * 1.2, 9.0);
float won = sh.z * step(abs(sh.y), 0.5) * step(abs(sh.x), 0.5 * clk_aspect(pk));
float3 pa = clk_window(sh.xy, pk) * (1.25 - 0.25 * pk) * won;
float pl0 = dot(pa, float3(0.3, 0.55, 0.15));
float3 pg = max(lerp(float3(pl0, pl0, pl0), pa, 1.35), float3(0.0, 0.0, 0.0)) / (1.0 + 0.25 * pl0);
float2 sun = float2((frac(q5 * 7.31) - 0.5) * 0.7, (frac(q5 * 3.17) - 0.5) * 0.36);
float hc = exp(-dot(c - sun, c - sun) * 9.0);
float ray = clk_rays(c - float2(0.3 * sin(q4 * 0.2), -0.75), q4 * 2.5 + 1.2 * (q10 - hit));
float pl = clk_light(pp) * (0.85 + 0.55 * ray);
float fla = kk * (0.25 + 1.20 * hc) + 0.40 * hit + 0.70 * q23;
float psp = q21 * step(0.82, pl0) * step(0.85, bc_hash(floor(pp * 160.0) + float2(q28, 5.0))) * 0.4;
float3 pcol = pg * (pl + fla + psp + 1.5 * sh.w);
pcol += float3(1.0, 0.95, 0.86) * fla * (pl0 * pl0 * (0.4 + 0.9 * hc) + 0.20 * hc * hc * hc) * won;
float pm = dot(clk_window(pp, pk), float3(0.34, 0.33, 0.33));
float sbm = step(0.5, frac(atan2(pp.y, pp.x) * 1.9099 + q4 * 0.02 + 0.08 * (q10 - hit)));
float hr = dot(pp, pp);
float3 hole = (float3(1.0, 0.95, 0.85) * 1.4 * exp(-hr * 9.0) + float3(1.0, 0.62, 0.22) * (0.40 + 0.45 * sbm) * exp(-hr * 2.0)) * smoothstep(0.04, 0.16, pm) * (0.10 + 1.5 * q23);
float pex = max(max(abs(pp.x) / (0.5 * clk_aspect(pk)), abs(pp.y) * 2.0), 0.01);
float3 ec = clk_window(pp / pex * 0.80, pk);
float3 o = float3(0.012, 0.010, 0.018) + (ec + float3(0.05, 0.06, 0.12)) * sbm * (0.10 + 0.9 * max(kk, hit) + 0.9 * q23) * smoothstep(1.6, 0.3, length(pp)) * step(1.0, pex);
s = lerp(o + hole, pcol, won);
""")
