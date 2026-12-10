"""Mixer SOURCES from Harry Clarke (1889-1931), the Irish stained-glass artist and illustrator (29 Nov 2026: Benji loves
the stained-glass saints, St Patrick and the like, and asked for Harry Clarke).

    clarkewin   Clarke windows: one of his panels big in the middle, backlit in a dark bay, two more at the sides. The
                kick flares the light white-hot through the middle of the glass, the snare lights a side panel, each hit
                punches the panel bigger and throws shafts of its colours out over the stone; shafts of light sweep
                across the glass; the camera moves over the bay on the beat (a new framing every bar, a push or a close
                look at part of the glass, and a small push and lean on every beat); in the phrase's last bar it may cut
                on a beat to a close-up of another panel, and the phrase ends with the glass
                blooming in its own light as the camera pushes in, the next panel coming on the downbeat; on each drop the glass shatters, the bare light blazes in the empty bay, and the
                pieces come back together as the next window
    clarkefig   Clarke figures: a figure cut out of his book illustrations (Poe 1919-23, Andersen 1916), bigger than the
                screen is high, ink black and two jewel colours at full strength, swinging on every kick, a sunburst in
                its jewel behind it and one of his windows huge behind that (the snare lights it); the camera pushes in
                and leans on the beat; in the phrase's last bar it may cut on a beat to another figure, and the next
                comes out of white on the downbeat; on each drop the figure bursts into pieces and comes back as the
                next
    clarkepan   a whole Clarke window (the Sacred Heart chapel's three lights, or the Clontarf window): the camera
                glides over it on the beat (to another part of it every bar, closer or further, with a push and lean on
                every beat); each kick throws white-hot sunlight through a new part of the glass; in the phrase's last
                bar it may cut on a beat to another part, and the other window comes out of white on the downbeat; on
                each drop the camera pulls back, the whole window shatters across the screen and comes back together as
                the other window

10 Dec 2026, after the location test (Benji: "Harry Clark stuff is cool but I need it all to be more dynamic and
bombastic"; "Doesn't have to be bangface level, but we want a bit more action"): they were gentle by design (the light
breathing, a glint after the kick, a new window lighting piece by piece on the drop). Now the kick and the snare flare
the glass white-hot and the hits punch it (there is no flash limit any more: HITS AND LIGHT in mixer.py). The pieces
of the new version are in "clk_fx" below, shared by all three and by "saints" (originals.py): the hit eased
(clk_hit), the drop's burst (clk_burst, clk_shards), the camera on the beat clock (clk_cam), the picture's number
(clk_pic), the bloom the phrase turns over in (clk_veil, clk_veilw, clk_bloom) and the shafts of light (clk_rays).

CUTS AND TEARS. The same night Benji found the tearing "a bit jarring on the eyes after long periods ... tears are cool
for emphasis but not all the time", and asked for the reactions to vary. So a hard change of picture or framing is an
accent here, and only inside mixer.py's tear window (TEARS AND CUTS there): the phrase's last bar (bar 16, the fill) and
the drop. In the fill each of the first three beats may cut to a picture and framing of its own, held until the next
cut: mx_tear_cut(n) draws each one against TEAR_AMOUNT (0.35 now, so about one cut a fill; 0 = none, 1 = all three). The
next phrase's picture is not a bare cut: over the last half beat of the fill the glass blooms in its own light (its
colours pushed up and a jewel glow over them, clk_bloom) while the camera pushes in 45%, and the change of picture and
framing happens at the height of it, on the downbeat. (A full white frame every phrase was tried first: harsh, and on a
drop it stacked on stage 6's surge into a white-out, so the bloom stays out of the drop, where the burst's pieces carry
the change.) Every colour goes through clk_bloom's soft shoulder above 0.82, so the hits and the drop keep their hue
under the surge instead of burning the panel white. The rest of the time the picture holds and moves smoothly: the camera eases to a
new framing every bar and gives a small push and lean on every beat (clk_cam: every value a continuous function of the
beat clock, each bar's framing drawn at random, so no two bars move alike), and the kick, the snare and the hits answer
with light, scale and colour. (The first version of this round cut the panels on the beat clock all the time; the second
dissolved to a new one every bar. Both were taken out.)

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
    #   clk_pic()      the picture's number, for the sources that hold one picture a phrase (CUTS AND TEARS at the
    #                  top of the file): x = the phrase's picture (one more each phrase, counted from where the beat
    #                  clock puts bar 1), y = which of the fill's cuts holds now (1, 2 or 3: the beat it came on; 0
    #                  before the first and outside the fill), z = 1 through a beat that cut, else 0. Each of the fill's
    #                  first three beats cuts if mx_tear_cut(4 x + beat) says so. x moves on at the downbeat, inside
    #                  the height of clk_veil's bloom (and where the beat clock moves bar 1, which it does on a drop it hears).
    #   clk_veil()     the phrase's turn: up from nothing half a beat before the downbeat to 1 a tenth of a beat
    #                  before it, and down again over the same. clk_veilw() is the same but 0 through a drop's burst.
    #   clk_bloom(s, v, k)  the glass's own light at the turn (v = clk_veilw(): colours up 160% and jewel k glowing over
    #                  them) and, always, a soft shoulder above 0.82 per channel, so bright glass keeps its hue. Every
    #                  source here ends with it, and pushes its camera in by 45% of v.
    #   clk_cam(k, st) the camera, on the beat clock: xy = where it looks (-1..1 each), z = how far it has pushed in
    #                  (0..1), w = its lean (-1..1). A new framing every bar, drawn at random (k: a seed per source;
    #                  pushed in on one bar, pulled back on the next, so every bar moves), eased in and out over the
    #                  bar's first beat and a half; on every beat a small push and lean on top, reached in the first
    #                  40% of the beat; while one of the fill's cuts holds (st = clk_pic().y, 1..3) a framing of its
    #                  own. With no tempo yet the kicks are the beats. Continuous everywhere but at those cuts and at
    #                  the downbeat, which clk_veil hides.
    #   clk_camb(k, st, bw)  the same with the beat's push and lean scaled by bw; below 1 it is eased over the whole
    #                  beat (smoothstep) instead of the first 40%, so the framing glides (clarkepan: 0.3)
    #   clk_camw()     how much the camera moves: 1 while the tune runs, 0.2 in a breakdown, 0 during the drop's burst
    #                  (it eases back in over the quarter bar after the pieces are home)
    #   clk_hit()      the hit (q9), eased: 1 on the hit, a third left after 0.15 s (q9 itself is gone in 0.1 s, too
    #                  short for a punch to read)
    #   clk_punch()    the hit as a push: up to 1 about 55 ms after it (eased in over three frames, so the kick
    #                  pushes the glass rather than jolting it) and out over a quarter second
    #   clk_dropbars() bars since the last drop (q23 halves every 0.8 s; a bar is 240 / bt_bpm s); 9 before the first
    #                  drop and once twelve hits have gone by, so the lab's bar-1 accent (q23 to 0.45 with no new drop)
    #                  is not taken for one
    #   clk_burst()    the drop's burst: x = how far the pieces are out (0 whole, 1 furthest: out over the first third
    #                  of the bar, eased, and back by its end), y = 0 while the old picture flies out, 1 once the new
    #                  one comes back
    #   clk_rays(p, t) shafts of light fanning from the point p is measured from, turning with t: 0..1
    #   clk_shards(p, e, n)   the picture broken into 2 n x n triangles, each flown out from the middle by e (0: whole)
    #                  and tumbling: xy = where on the picture this pixel reads, z = 1 on a piece and 0 between them,
    #                  w = 1 as a piece turns face on (a glint). Every pixel looks only at the piece whose place it is
    #                  in, so no loop: one hash pair, two turns.
    #   clk_jewel(k)   sapphire, ruby, emerald, amethyst, gold (k mod 5)
    "clk_fx": """float3 clk_pic()
{
    float ps = floor(bt_beats + 0.001) - 4.0 * (bt_bar - 1.0) - (bt_beat - 1.0);
    float ph = floor((ps + 0.5) / 64.0);
    ph = ph - 256.0 * floor(ph / 256.0);
    float f = step(15.5, bt_bar) * bt_beat;
    float a1 = mx_tear_cut(ph * 4.0 + 1.0) * step(0.5, f);
    float a2 = mx_tear_cut(ph * 4.0 + 2.0) * step(1.5, f);
    float a3 = mx_tear_cut(ph * 4.0 + 3.0) * step(2.5, f);
    float st = lerp(lerp(a1, 2.0, a2), 3.0, a3);
    float cn = a1 * step(f, 1.5) + a2 * step(f, 2.5) + a3 * step(f, 3.5);
    return float3(ph, st, cn) * step(0.01, bt_lock);
}
float clk_veil()
{
    float q = (bt_bar - 1.0) * 4.0 + bt_barpos;
    return smoothstep(0.6, 0.1, min(q, 64.0 - q)) * step(0.01, bt_lock);
}
float4 clk_pose(float n, float k)
{
    float m = n - 512.0 * floor(n / 512.0);
    return float4(bc_hash(float2(m, k)) * 2.0 - 1.0, bc_hash(float2(m, k + 3.1)) * 2.0 - 1.0, 0.5 * bc_hash(float2(m, k + 5.7)) + 0.5 * (m - 2.0 * floor(m * 0.5)), bc_hash(float2(m, k + 8.3)) * 2.0 - 1.0);
}
float4 clk_camb(float k, float st, float bw)
{
    float lk = step(0.01, bt_lock);
    float kb = mx_kicks() * 0.25;
    float bp = lerp(frac(kb) * 4.0, bt_barpos, lk);
    float bn = lerp(floor(kb), floor((bt_beats - bt_barpos) * 0.25 + 0.01), lk);
    float be = min(floor(bp), 3.0);
    float t = saturate((bp - be) / 0.4);
    t = lerp(smoothstep(0.0, 1.0, bp - be), 1.0 - (1.0 - t) * (1.0 - t) * (1.0 - t), step(0.99, bw));
    float4 g = lerp(clk_pose(bn * 4.0 + be - 1.0, k + 20.0), clk_pose(bn * 4.0 + be, k + 20.0), t);
    float4 run = lerp(clk_pose(bn - 1.0, k), clk_pose(bn, k), smoothstep(0.0, 1.5, bp)) + 0.3 * bw * (g - float4(0.0, 0.0, 0.5, 0.0));
    return lerp(run, clk_pose(bn * 4.0 + st, k + 40.0), step(0.5, st));
}
float4 clk_cam(float k, float st)
{
    return clk_camb(k, st, 1.0);
}
float clk_hit()
{
    return exp(-mx_since_flash() * 7.0);
}
float clk_punch()
{
    float t = mx_since_flash();
    return 1.8 * (1.0 - exp(-t * 30.0)) * exp(-t * 7.0);
}
float clk_dropbars()
{
    return lerp(9.0, -log(max(q23, 0.000001)) * 1.1542 / clamp(240.0 / max(bt_bpm, 60.0), 1.0, 2.4), step(q30, 12.5));
}
float clk_camw()
{
    return lerp(0.2, 1.0, smoothstep(0.40, 0.70, q22)) * smoothstep(1.0, 1.25, clk_dropbars());
}
float2 clk_burst()
{
    float t = clk_dropbars();
    float o = saturate(t / 0.3);
    float b = saturate((t - 0.3) / 0.7);
    float e = (1.0 - (1.0 - o) * (1.0 - o) * (1.0 - o)) * (1.0 - b * b * (3.0 - 2.0 * b));
    return float2(e, step(0.3, t));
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
float clk_veilw()
{
    return clk_veil() * smoothstep(0.9, 1.1, clk_dropbars());
}
float3 clk_bloom(float3 s, float v, float k)
{
    float l = dot(s, float3(0.3, 0.55, 0.15));
    float3 b = s * (1.0 + 1.6 * v) + clk_jewel(k) * v * (0.22 + 0.9 * l) + float3(0.08, 0.07, 0.06) * v * v;
    float3 hi = float3(0.82, 0.82, 0.82) + 0.18 * (float3(1.0, 1.0, 1.0) - exp((float3(0.82, 0.82, 0.82) - max(b, float3(0.82, 0.82, 0.82))) * 5.5));
    return lerp(b, hi, step(float3(0.82, 0.82, 0.82), b));
}
""",
}
NEED_DEPS = {"clk_fx": ["mx_since", "mx_kicks", "mx_tear", "hash", "rot"]}

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= clarkewin
# One panel big in the middle (0.52 high, pushed 9% bigger on each hit), two more at the sides behind dark stone
# mullions.
#   the camera   moves over the whole bay on the beat (clk_cam): every bar it eases to a new framing, from a little
#                wider than the bay to a push of half again on part of the panel, leaning up to 3.5 degrees (pushed in
#                on one bar, pulled back on the next); on every beat a small push and lean on top. A fifth of that
#                in a breakdown; still for the bar of a burst.
#   the light    shafts of light fan down across the glass and sweep with the bass travel (a lurch on each hit); the
#                sun stands behind one part of the glass and drifts
#   the kick     flares that part white-hot: the glass's own colours driven up until the light pieces burn out to
#                white, the leads hazing over at the very middle; a glint still runs across after it
#   the snare    lights the side panels, left and right in turn
#   the hit      the punch, a lift over the whole panel, and twelve hard-edged shafts of the glass's own colours thrown
#                out over the stone (the colour at each angle is read from the glass on the way out)
#   the fill     (the phrase's last bar) on each of its first three beats perhaps a cut (clk_pic) to a close-up of
#                another panel, with a flash of light; then the glass blooms in its own light, the camera pushes in and the next
#                phrase's panel comes on the downbeat
#   the drop     the glass shatters and flies out over the whole screen, the bare light blazes in the empty bay, and
#                the pieces come back together by the end of the bar as the next window, white-hot at first and
#                clear within a second (the drop's light goes with q23 squared)
# The hats spark on the brightest pieces. Dark panels (St Brigid, St Dymphna, the Geneva Brigid) are lifted so they do
# not sag.
src("clarkewin", "Clarke windows", "a Harry Clarke window panel blazing in a dark bay: white-hot on the kick, the camera moving over it on the beat, shattering on the drop",
    "new (Harry Clarke): photographs of his windows (St Patrick, St Brigid, St Dymphna, Dingle, the Geneva Window)",
    ["clk_sheet", "clk_light", "clk_fx", "hash", "rot", "mx_since"],
    """float hit = clk_hit();
float2 bu = clk_burst();
float3 pic = clk_pic();
float fz = step(0.5, pic.y);
float4 cam = clk_cam(1.3 + q12, pic.y);
float cw = clk_camw();
float vw = clk_veilw();
float cz = (1.0 + cw * (0.62 * cam.z * cam.z - 0.10)) * (1.0 + 0.45 * vw);
float2 cc = bc_rot(c, cw * 0.06 * cam.w) / cz + cw * cam.xy * float2(0.05, 0.035) * (0.4 + 1.6 * cam.z);
float kb = floor(q12 * 8.0) + 3.0 * (q24 - 1.0 + bu.y) + 5.0 * pic.x;
float kn = kb + 2.0 * pic.y + step(2.5, pic.y);
kn = kn - 8.0 * floor(kn / 8.0);
float2 of = (float2(bc_hash(float2(pic.x + pic.y * 0.37, 5.9 + q12)), bc_hash(float2(pic.x + pic.y * 0.37, 9.1 + q12))) - float2(0.5, 0.5)) * 0.42 * fz;
float wsz = 0.52 * (1.0 + 0.09 * clk_punch());
float2 wp = cc / wsz;
float4 sh = clk_shards(wp, bu.x * 1.1, 6.0);
float won = sh.z * step(max(abs(sh.x), abs(sh.y)), 0.5);
float3 wa = clk_pane(sh.xy / (1.0 + 0.9 * fz) + of, kn) * (1.0 + 0.35 * step(abs(kn - 2.0), 0.5) + 0.12 * step(2.5, kn) * step(kn, 4.5)) * won;
float wl0 = dot(wa, float3(0.3, 0.55, 0.15));
float3 wg = max(lerp(float3(wl0, wl0, wl0), wa, 1.7), float3(0.0, 0.0, 0.0));
float2 lp = float2(0.20 * sin(q4 * 0.31), 0.16 * sin(q4 * 0.23 + 1.0) - 0.08);
float hc = exp(-dot(wp - lp, wp - lp) * 14.0);
float ray = clk_rays(wp - float2(lp.x * 2.0, -0.9), q4 * 2.5 + 1.2 * (q10 - hit));
float wl = clk_light(cc) * (0.53 + 0.36 * ray);
float fla = q1 * (0.10 + 1.00 * hc) + 0.15 * hit + 0.40 * q23 * q23 + 0.35 * pic.z * (1.0 - bt_phase);
float wsk = mx_since_kick();
float wgl = smoothstep(0.035, 0.0, abs(wp.x + wp.y * 0.45 - (wsk * 2.4 - 0.7))) * step(wsk, 0.6) * 0.35;
float wsp = q21 * step(0.82, wl0) * step(0.85, bc_hash(floor(wp * 60.0) + float2(q28, 3.0))) * 0.4;
float3 wcol = wg * (wl + fla + wgl + wsp + 1.5 * sh.w);
wcol += float3(1.0, 0.95, 0.86) * fla * (wl0 * wl0 * (0.5 + 0.9 * hc) + 0.22 * hc * hc * hc) * won;
float2 ed = abs(wp) - float2(0.5, 0.5);
float edm = max(ed.x, ed.y);
float wout = length(max(ed, float2(0.0, 0.0)));
float3 ec = clk_pane(wp / max(max(abs(wp.x), abs(wp.y)), 0.01) * 0.40, kn);
float bang = max(q1, hit);
float sbm = step(0.5, frac(atan2(wp.y, wp.x) * 1.9099 + q4 * 0.02 + 0.08 * (q10 - hit)));
float slen = 0.04 + 0.42 * bang + 0.50 * q23;
float3 o = float3(0.018, 0.016, 0.024) * (0.8 + 0.4 * tex2D(sampler_noise_lq, cc * 3.0).x);
o += ec * (0.16 * wl * exp(-wout * 14.0) + sbm * smoothstep(slen, slen * 0.5, wout) * (0.15 + 0.65 * bang + 0.5 * q23));
float wside = sign(cc.x + 0.0001);
float2 sp = (cc - float2(wside * 0.555, 0.0)) / 0.489;
float sk = floor(q12 * 8.0) + 3.0 * q24 + 5.0 * pic.x + 1.5 + 0.5 * wside;
sk = sk - 8.0 * floor(sk / 8.0);
float slit = step(0.0, wside * (frac(q20 * 0.5) * 4.0 - 1.0));
float3 sg = clk_pane(sp, sk) * (0.42 + 0.05 * clamp(q3 - 1.0, -0.6, 1.0) + 0.9 * q19 * slit + 0.25 * hit);
o = max(o, sg * step(abs(cc.x), 0.80));
float hr = dot(wp, wp);
float3 hole = (float3(1.0, 0.95, 0.85) * 1.4 * exp(-hr * 18.0) + float3(1.0, 0.62, 0.22) * (0.30 + 0.45 * sbm) * exp(-hr * 2.5)) * (0.12 + 0.8 * q23);
o = lerp(o, hole, step(edm, 0.0));
s = clk_bloom(lerp(o, wcol, won), vw, pic.x + kn);
""")

# ================================================================= clarkefig
# A cut-out figure from his illustrations, 0.66 high (the screen is 0.56: the top of its head and its feet are off the
# edge), pushed 10% bigger on each hit. His black ink stays black; his tones go through two jewels at full strength (the
# deep one in the shadows, the phrase's own in the lights, white at the very top) with his own colours, pushed, through
# them. Every kick sets it swinging about its feet, left and right in turn: it starts from where it stands, leans out
# about ten degrees in a tenth of a second and swings back past upright, dying away (a struck pendulum: no jump). The
# camera pushes in on the beat (clk_cam: every bar a new framing, up to 35% in on the figure's head or its hem, leaning
# a little; on every beat a small push), and the window behind moves with it at half the distance, so the figure stands
# out from it. Behind the figure a sunburst of fourteen hard-edged bars in the jewel, which the kick and the hit throw
# out; behind that one of the window panels, twice the screen's height and drifting, which the snare lights. In the
# phrase's last bar it may cut on a beat to another of the figures, each in a jewel of its own, and the next phrase's
# figure comes out of white on the downbeat. On each drop the figure bursts into pieces and comes back together over the
# bar as the next one. The hats spark on its brightest colours. (Until 10 Dec: a new figure every eight snares, lighting
# up brightest first.)
src("clarkefig", "Clarke figures", "a figure cut from Harry Clarke's illustrations, bigger than the screen, in jewel colours, swinging on the kick over a sunburst and a window",
    "new (Harry Clarke): his illustrations for Poe (1923) and Andersen (1916)",
    ["clk_sheet", "clk_fx", "hash", "rot", "mx_since"],
    """float hit = clk_hit();
float2 bu = clk_burst();
float3 pic = clk_pic();
float4 cam = clk_cam(2.3 + q12, pic.y);
float cw = clk_camw();
float vw = clk_veilw();
float cz = (1.0 + cw * 0.35 * cam.z) * (1.0 + 0.45 * vw);
float2 cv = cw * float2(0.04 * cam.x, 0.11 * cam.y * cam.z);
float2 cc = bc_rot(c, cw * 0.05 * cam.w) / cz + cv;
float fkn = floor(q12 * %(n)d.0) + q24 - 1.0 + bu.y + pic.x + pic.y;
fkn = fkn - %(n)d.0 * floor(fkn / %(n)d.0);
float fjn = floor(q12 * 5.0) + q24 + 2.0 * pic.x + pic.y;
float3 jew = clk_jewel(fjn);
float3 jdeep = clk_jewel(fjn + 2.0);
float fdb = clk_dropbars();
float fdk = lerp(1.0, 0.4 * (1.0 - 0.7 * (1.0 - smoothstep(0.9, 1.5, fdb))), smoothstep(0.05, 0.2, fdb));
float fq1 = q1 * fdk;
float fht = hit * fdk;
float tk = mx_since_kick();
float sw = (frac(q2 * 0.5) * 4.0 - 1.0) * exp(-tk * 5.0) * sin(tk * 13.0);
float fsz = 0.66 * (1.0 + 0.10 * clk_punch());
float2 fc0 = cc - float2(0.10 * sw + 0.012 * sin(q11 * 0.23), 0.006 * sin(q11 * 0.31));
float2 fp = (bc_rot(fc0 - float2(0.0, 0.30), 0.30 * sw) + float2(0.0, 0.30)) / fsz;
float4 sh = clk_shards(fp, bu.x * 1.4, 7.0);
float3 fv = clk_fig(sh.xy, fkn) * sh.z;
float fin = smoothstep(0.10, 0.20, max(fv.x, max(fv.y, fv.z)));
float3 ft = saturate((fv - float3(0.25, 0.25, 0.25)) / 0.75);
float fl0 = dot(ft, float3(0.3, 0.55, 0.15));
float3 fown = saturate(lerp(float3(fl0, fl0, fl0), ft, 2.4));
float3 fjm = lerp(jdeep * 0.55, jew, smoothstep(0.25, 0.62, fl0)) * (0.28 + 0.55 * fl0);
fjm = lerp(fjm, float3(1.0, 0.97, 0.90), smoothstep(0.90, 1.0, fl0) * 0.4);
float3 fcol = lerp(fown * 0.85, fjm, 0.75) * smoothstep(0.05, 0.25, fl0);
fcol *= 1.0 + 0.12 * fq1 + 0.12 * fht + 0.25 * q23 * q23 + 1.5 * sh.w + 0.35 * pic.z * (1.0 - bt_phase);
fcol += float3(1.0, 0.96, 0.90) * fl0 * fl0 * fl0 * (0.5 * fht + 0.4 * fq1);
fcol += jew * step(0.80, fl0) * q21 * step(0.8, bc_hash(floor(fp * 70.0) + float2(q28, 7.0))) * 0.5;
float fsd = smoothstep(0.10, 0.20, dot(clk_fig(fp * 0.985 - float2(0.022, 0.016), fkn), float3(0.34, 0.33, 0.33))) * step(bu.x, 0.002);
float bk = floor(q12 * 8.0) + 5.0 * q24 + 3.0 * pic.x + 2.0;
bk = bk - 8.0 * floor(bk / 8.0);
float2 cb = bc_rot(c, cw * 0.025 * cam.w) / (1.0 + 0.5 * (cz - 1.0)) + 0.5 * cv;
float2 fbp = (cb - float2(0.05 * sin(q11 * 0.05), 0.04 * cos(q11 * 0.04))) / (1.1 * (1.0 + 0.05 * clk_punch()));
float3 fbk = clk_pane(fbp, bk) * (0.26 + 0.03 * clamp(q3 - 1.0, -0.6, 1.0) + 0.45 * q19 + 0.25 * q23);
fbk *= 1.0 - 0.75 * fsd;
float fbar = step(0.5, frac(atan2(cb.y, cb.x) * 2.2282 + q4 * 0.06 + 0.25 * (q10 - hit)));
float flen = 0.16 + 0.20 * fq1 + 0.10 * fht + 0.30 * q23;
fbk += jew * fbar * smoothstep(flen, flen * 0.55, length(cb)) * (0.08 + 0.40 * max(fq1, fht) + 0.5 * q23 * fdk);
fbk += jew * (0.10 + 0.25 * fht + 0.2 * fq1) * exp(-dot(cb, cb) * 7.0);
fbk += float3(0.010, 0.008, 0.016);
s = clk_bloom(lerp(fbk, fcol, fin), vw, pic.x + bk);
float fce = lerp(0.72, 1.0, smoothstep(0.5, 0.9, q23));
float fmx = max(max(s.x, s.y), max(s.z, 0.001));
s *= min(1.0, (fce * 0.8 + fce * 0.2 * (1.0 - exp((fce * 0.8 - max(fmx, fce * 0.8)) / (fce * 0.2)))) / fmx);
""" % {"n": NFIG})

# ================================================================= clarkepan
# A whole window, close (the window two and two thirds of a screen high at rest), with shafts of light sweeping across
# the glass. The camera keeps to the lights: the top third of both windows is dark tracery. In a breakdown it drifts up
# and down the window and across it. While the tune runs it moves on the beat clock (clk_cam): every bar it glides to
# another part of the window, closer (up to two and a half screens high) or further (a whole screen), easing in and out
# over the bar's first beat and a half, with a small push and lean on every beat. Each kick throws white-hot sunlight
# through a new part of the picture (a third of the screen across; q5 picks the place), each hit pushes 9% closer and
# lifts all of the glass. In the phrase's last bar it may cut on a beat to another part of the window, and the other
# window comes out of white on the downbeat. On each drop the camera pulls back fast (a tenth of a bar, eased), so the
# whole window stands in the middle of the screen, and the window shatters: the pieces fly out across the screen, a gold
# sunburst with a white-hot middle blazes in the shape of the window's own openings, shafts of the glass's colours fan
# out over the dark on either side, and by the end of the bar the pieces have come back together as the other window;
# then the camera pushes back in over a third of a bar. The hats spark on the brightest pieces.
src("clarkepan", "Clarke window pan", "a whole Harry Clarke window: the camera gliding about it on the beat, sunlight flaring through it on the kick, the window shattering on the drop",
    "new (Harry Clarke): photographs of the Sacred Heart chapel window and the Clontarf window",
    ["clk_sheet", "clk_light", "clk_fx", "hash", "rot"],
    """float hit = clk_hit();
float2 bu = clk_burst();
float3 pic = clk_pic();
float4 cam = clk_camb(4.3 + q12, pic.y, 0.3);
float cw = clk_camw();
float db = clk_dropbars();
float wide = smoothstep(0.0, 0.10, db) * (1.0 - smoothstep(0.9, 1.3, db));
float pk = floor(q12 * 2.0) + q24 - 1.0 + bu.y + pic.x;
pk = pk - 2.0 * floor(pk / 2.0);
float2 pd = float2(sin(q4 * 0.12 + q12 * 6.0), sin(q4 * 0.18 + q12 * 9.0));
float2 pj = lerp(pd, clamp(0.35 * pd + cam.xy, float2(-1.0, -1.0), float2(1.0, 1.0)), cw);
float pz = lerp(1.5, 1.0 + 1.5 * cam.z, cw);
float vw = clk_veilw();
float ph = lerp(pz, 0.60, wide) * (1.0 + 0.45 * vw) * (1.0 + 0.09 * clk_punch() + 0.03 * clamp(q3 - 1.0, -0.6, 1.0));
float pw = clk_aspect(pk) * ph;
float2 pc = float2(max(pw - 0.92, 0.0) * 0.5 * pj.x, max(ph - 0.50, 0.0) * 0.5 * (0.375 + 0.625 * pj.y)) * (1.0 - wide);
float2 pp = (bc_rot(c, cw * 0.06 * cam.w * (1.0 - wide)) + pc) / ph;
float4 sh = clk_shards(pp, bu.x * 1.2, 9.0);
float won = sh.z * step(abs(sh.y), 0.5) * step(abs(sh.x), 0.5 * clk_aspect(pk));
float3 pa = clk_window(sh.xy, pk) * (1.10 - 0.20 * pk) * won;
float pl0 = dot(pa, float3(0.3, 0.55, 0.15));
float3 pg = max(lerp(float3(pl0, pl0, pl0), pa, 1.55), float3(0.0, 0.0, 0.0)) / (1.0 + 0.45 * pl0);
float2 sun = float2((frac(q5 * 7.31) - 0.5) * 0.7, (frac(q5 * 3.17) - 0.5) * 0.36);
float hc = exp(-dot(c - sun, c - sun) * 16.0);
float ray = clk_rays(c - float2(0.3 * sin(q4 * 0.2), -0.75), q4 * 2.5 + 1.2 * (q10 - hit));
float pl = clk_light(pp) * (0.48 + 0.34 * ray);
float fla = q1 * (0.08 + 1.00 * hc) + 0.15 * hit + 0.40 * q23 * q23 + 0.35 * pic.z * (1.0 - bt_phase);
float psp = q21 * step(0.82, pl0) * step(0.85, bc_hash(floor(pp * 160.0) + float2(q28, 5.0))) * 0.4;
float3 pcol = pg * (pl + fla + psp + 1.5 * sh.w);
pcol += float3(1.0, 0.95, 0.86) * fla * (pl0 * pl0 * (0.4 + 0.9 * hc) + 0.20 * hc * hc * hc) * won;
float pm = dot(clk_window(pp, pk), float3(0.34, 0.33, 0.33));
float sbm = step(0.5, frac(atan2(pp.y, pp.x) * 1.9099 + q4 * 0.02 + 0.08 * (q10 - hit)));
float hr = dot(pp, pp);
float3 hole = (float3(1.0, 0.95, 0.85) * 1.4 * exp(-hr * 9.0) + float3(1.0, 0.62, 0.22) * (0.40 + 0.45 * sbm) * exp(-hr * 2.0)) * smoothstep(0.04, 0.16, pm) * (0.10 + 0.8 * q23);
float pex = max(max(abs(pp.x) / (0.5 * clk_aspect(pk)), abs(pp.y) * 2.0), 0.01);
float3 ec = clk_window(pp / pex * 0.80, pk);
float3 o = float3(0.012, 0.010, 0.018) + (ec + float3(0.05, 0.06, 0.12)) * sbm * (0.10 + 0.6 * max(q1, hit) + 0.5 * q23) * smoothstep(1.6, 0.3, length(pp)) * step(1.0, pex);
s = clk_bloom(lerp(o + hole, pcol, won), vw, pic.x + pk);
""")
