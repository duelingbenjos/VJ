"""Mixer SOURCES for the card table (10 Dec 2026, after the location test: "everything feels too dark", "it should all
be more bombastic", "we want a bit more action", then "More cards things. Lofi is nice, fruit storm. Go the extra
mile."). Four pictures drawn in code: no textures, nothing copied (our own pips, courts, chips and fruit), so each
also runs as a BACK. Big flat saturated shapes on black, white-hot where they land.

    dealthand   "Dealt hand": five big cards thrown in from the dealer's point at the top, one landing on each beat
                (white-hot as it lands, a ring running out from it), in a fan, a row, a five-spot, a staircase or a
                wheel that goes round; the
                cards turn right over in a wave on the last beat of each bar (from the beat clock) and the hand rocks on
                the snare; the hand jumps card by card on the beats it is held,
                and after two bars it is swept off sideways and the next is dealt. Behind the hand a sunburst of
                sixteen thick gold spokes shoots out on every kick. Bar 1 of the phrase (which the app puts on each
                drop) is a royal flush dealt at double speed, bigger, with a shower of cards behind it.
    cascade     "Shuffle cascade": a stream of cards springing in an arc from one deck to the other, a card leaving on
                every sixteenth, each turning face up and coming at you over the top of the arc; the other way each
                bar; every four bars a new figure (one arc, a fountain from the middle, the arc again, a bridge into
                the middle). The decks shrink and grow as the cards cross. On the drop the stream is blown off the
                screen and a waterfall of tumbling cards fills it for about four seconds, then the stream flies back.
    chips       "Chip stacks": five towers of casino chips, each jumping to a new height on every beat (they stack
                and topple), stretched like a spring by the kick; three big chips bounce across in front, each landing
                on a beat and spinning; on the drop the towers go to full height and a jackpot shower of spinning
                chips falls for about four seconds (fullest and fastest in its first second).
    fruitstorm  "Fruit storm": cherries, lemons, orange and lime slices, watermelon, grapes and bananas blowing across
                in three depths, carried on with the beat and thrown forward by each kick; some of them swell, flash
                and throw a ring of juice on every kick, all of them spin on the snare; every other four bars a giant
                fruit turns in the middle, a new one each bar; on the drop a wave of huge fruit sweeps across.

THE FOUR-COLOUR DECK. Spades white, hearts red, diamonds cyan, clubs green. A card is a flat block of its suit's
colour with black pips (the back layer shows through them) and a white rim, in the tune and in a breakdown alike
("everything feels too dark"). In a build-up while the tune is down (q25 with low energy; a busy break leaves the cards full) it turns to a dark card with a neon rim and glowing
pips and the whole picture pulls back, so the drop comes up from small outlines to big full colour. Ace to ten are pips in rows
(the lower half upside down, as on a real card), dealt mostly as aces and low cards so the pips stay big. Jack, queen
and king are one bold silhouette each, double-headed: a robe with the suit cut out of the chest, a head with two eyes,
and a cap with a feather, a bun and a tiara, or a three-pointed crown. The backs are pink and white harlequin.

REACTIONS (10 Dec, Benji: "the tearing is getting a bit jarring on the eyes after long periods. We need other ways to
make the app react to the music"): nothing here tears, slices or cuts. Everything is light, scale, colour and eased
movement: a card landing, a flip, a tower growing, a chip bouncing, a fruit swelling.

THE CLOCK. dl_t() is the app's beat count (2.9 beats a second with no tempo yet), dl_pb() the beats into the phrase
(0..64), dl_phr() the phrase's number, dl_sd() the seconds since the drop. Everything keeps time with them, so the
pictures carry on through a breakdown at the tune's speed (a little smaller, never dark) and come back on the drop.

THE LEVEL. Each source hands on 56% of its colours while the tune runs (s = o * dl_lv()). The lab's reaction layer
(mixer.py LAB_REACT) multiplies the picture by 1.35 then and by up to 2.2 on a kick, the clean look's glow adds a
quarter, and what goes over white is burnt to white: at 56% the suits keep their colour between kicks and go
white-hot on them (at 70% and more the first takes on the rig were pale all the time: saturation 11-21 against 39 for
the baseline back). In a breakdown the lab multiplies by 0.95, so there the level rises to 80% and the picture stays
as bright.

THE DROP AND THE PHRASE. q23 is 1 as a drop lands and halves every 0.8 s; the app also sets it to 0.45 on bar 1 of
each phrase (the phrase accent, mixer.py TEMPO_FRAME), without counting a drop in q24. So:
    the blast   dl_bl(), 1 as a real drop lands and 0 from 0.9 s after it, and 0 all through a phrase accent. Only a
                real drop gets it: the picture punched a third bigger and easing back, the shower at its fullest and
                run on five beats in that time (dl_tw: a continuous clock, fast at first), the fruit thrown nine
                beats on, the hand's sunburst out to the corners. The lab whites the first quarter second out; after
                that the blast is in full colour.
    the shower  what follows a drop for about four seconds, and what a phrase accent starts on its own (it comes in
                on the phrase's first beat, with the lab's flash, at about half the blast's fullness, less in a
                breakdown): cards or chips falling behind, the cascade's stream thrown out and flying back, the wave
                of giant fruit.
Nothing that is already on the screen jumps when the accent sets q23: what moves things (the blast clock, the fruit's
throw, the stream's throw) is zero at 0.45 and grows from there.

THE PART CONTRACT at the top of mixer.py holds: each sets s from c on black. Helper names start dl_. Every pixel does
a fixed, small amount of work: the hand is five cards (each skipped outside its own circle), the cascade eight, the
towers are worked out for the pixel's own column only, and the showers, the waterfall and the fruit are one thing a
grid cell. Costs (mixer_costs weights) are set at the bottom of this file.
"""
from mixer import _indent

NEEDS = {
    # dl_rbox: a rounded box's distance. dl_h(n, k): a draw 0..1 for count n (k: which draw). The clocks (above).
    # dl_en(): 0 in a breakdown, 1 while the tune runs. dl_ink(su): the suit's colour.
    "dl_base": """float dl_rbox(float2 p, float2 b, float r)
{
    float2 d = abs(p) - b + float2(r, r);
    return length(max(d, float2(0.0, 0.0))) + min(max(d.x, d.y), 0.0) - r;
}
float dl_h(float n, float k)
{
    return frac(sin((n - 512.0 * floor(n / 512.0)) * 12.9898 + k * 78.233) * 43758.5453);
}
float dl_t()
{
    return bt_lock > 0.0 ? bt_beats : q11 * 2.9;
}
float dl_pb()
{
    float k = q11 * 2.9;
    return bt_lock > 0.0 ? bt_phrasepos * 4.0 : k - 64.0 * floor(k / 64.0);
}
float dl_phr()
{
    return bt_lock > 0.0 ? floor((bt_beats - bt_phrasepos * 4.0) / 64.0 + 0.5) : floor(q11 * 2.9 / 64.0);
}
float dl_en()
{
    return smoothstep(0.35, 0.85, q22);
}
float dl_rz()
{
    return q25 * (1.0 - smoothstep(0.35, 0.85, q22)) * (1.0 - smoothstep(0.03, 0.25, q23));
}
float dl_bk(float t)
{
    float b = (t + 1.0) * 0.5;
    return floor(b) + smoothstep(0.0, 0.2, frac(b));
}
float dl_bl()
{
    return saturate((q23 - 0.45) / 0.55);
}
float dl_tw(float t, float k)
{
    float b = dl_bl();
    return t + k * (q24 - b * b);
}
float dl_lv()
{
    return (0.80 - 0.24 * smoothstep(0.2, 0.9, q22)) * (1.0 + 0.15 * smoothstep(0.35, 0.8, dl_bl()));
}
float dl_sh(float td, float t1, float t2)
{
    return max(smoothstep(0.0, 0.35, dl_bl()), (0.22 + 0.26 * dl_en()) * smoothstep(0.0, 0.15, td) * (1.0 - smoothstep(t1, t2, td)));
}
float dl_sd()
{
    return -1.154 * log(max(q23, 0.0001)) * step(0.5, q24) + 99.0 * step(q24, 0.5);
}
float3 dl_ink(float su)
{
    float3 k = float3(1.0, 1.0, 1.0);
    k = lerp(k, float3(1.0, 0.10, 0.20), step(0.5, su));
    k = lerp(k, float3(0.0, 0.85, 1.0), step(1.5, su));
    k = lerp(k, float3(0.22, 1.0, 0.18), step(2.5, su));
    return k;
}
""",
    # dl_suit(p, su): the distance to a pip about one unit high, centred (0 spade, 1 heart, 2 diamond, 3 club).
    # dl_face: a card's face at p (the card is 0.7 x 1), rank 1-13. dl_card: a whole card of height h at p (already
    # turned), fl its turn (1 face up, -1 back up; it thins as it turns, about the upright axis or, ax 1, the level
    # one), id (rank, suit), solid 0 neon / 1 flat colour, hot 0..1 white-hot: colour and cover.
    # dl_pick: a rank and suit by lot. dl_rain: a wall of tumbling cards falling, one a cell.
    "dl_cards": """float dl_heart(float2 p)
{
    float2 q = float2(abs(p.x), 0.5 - p.y) * 1.08;
    float a = length(q - float2(0.25, 0.75)) - 0.35355;
    float2 e = q - float2(0.0, 1.0);
    float m = 0.5 * max(q.x + q.y, 0.0);
    float2 f = q - float2(m, m);
    float b = sqrt(min(dot(e, e), dot(f, f))) * sign(q.x - q.y);
    return lerp(b, a, step(1.0, q.x + q.y)) / 1.08;
}
float dl_suit(float2 p, float su)
{
    float d = 0.0;
    float st = max(abs(p.x) - 0.045 - 0.5 * max(p.y - 0.2, 0.0), abs(p.y - 0.3) - 0.2);
    if (su < 0.5)
    {
        d = min(dl_heart(float2(p.x, -p.y - 0.12) / 0.78) * 0.78, st);
    }
    else if (su < 1.5)
    {
        d = dl_heart(p);
    }
    else if (su < 2.5)
    {
        d = (abs(p.x) * 2.5 + abs(p.y) * 1.92 - 1.0) * 0.317;
    }
    else
    {
        d = min(min(length(p - float2(0.0, -0.26)), length(float2(abs(p.x) - 0.235, p.y - 0.07))) - 0.215, min(length(p) - 0.13, st));
    }
    return d;
}
float3 dl_face(float2 p, float rk, float su, float3 ink, float solid, float aa)
{
    float d = 9.0;
    if (rk < 10.5)
    {
        float cols = 1.0 + step(3.5, rk) + step(8.5, rk) * step(rk, 9.5);
        float ctr = step(abs(rk - 5.0), 0.5) + step(abs(rk - 7.0), 0.5);
        float rows = floor((rk - ctr) / cols + 0.5);
        float2 cell = float2(0.54 / cols, 0.84 / rows);
        float sz = min(min(cell.x, cell.y) * (0.94 - 0.10 * step(1.5, rows)), 0.50) * (1.0 - 0.12 * ctr);
        float2 g = (p / float2(0.54, 0.84) + float2(0.5, 0.5)) * float2(cols, rows);
        float2 id = clamp(floor(g), float2(0.0, 0.0), float2(cols - 1.0, rows - 1.0));
        float2 l = (g - id - float2(0.5, 0.5)) * cell;
        l = lerp(l, -l, step(0.51, (id.y + 0.5) / rows));
        d = dl_suit(l / sz, su) * sz;
        if (ctr > 0.5)
        {
            d = min(d, dl_suit((p + float2(0.0, 0.14 * step(6.5, rk))) / sz, su) * sz);
        }
    }
    else
    {
        float2 q = lerp(p, -p, step(0.0, p.y));
        float robe = max(abs(q.x) - 0.31 - q.y * 1.05, -q.y - 0.20) * 0.7;
        float head = length(q - float2(0.0, -0.262)) - 0.095;
        float hat = 9.0;
        if (rk > 12.5)
        {
            float tri = abs(frac(q.x / 0.085) - 0.5) * 2.0;
            hat = max(max(abs(q.x) - 0.128, q.y + 0.335), (-0.375 - 0.085 * tri - q.y) * 0.6);
        }
        else if (rk > 11.5)
        {
            hat = min(length(q - float2(0.0, -0.25)) - 0.14, (abs(q.x) / 0.05 + abs(q.y + 0.425) / 0.055 - 1.0) * 0.035);
        }
        else
        {
            hat = min((length((q - float2(0.015, -0.35)) / float2(0.145, 0.052)) - 1.0) * 0.052, (length(float2(q.x - 0.10 + (q.y + 0.42) * 0.7, q.y + 0.42) / float2(0.03, 0.065)) - 1.0) * 0.03);
        }
        d = min(min(robe, head), hat);
        d = max(d, -dl_suit((q - float2(0.0, -0.085)) / 0.15, su) * 0.15);
        d = max(d, 0.016 - length(float2(abs(q.x) - 0.034, q.y + 0.268)));
    }
    if (rk < 3.5 || rk > 10.5)
    {
        d = min(d, dl_suit((lerp(p, -p, step(0.0, p.y)) + float2(0.258, 0.412)) / 0.085, su) * 0.085);
    }
    float m = smoothstep(aa, -aa, d);
    float3 pc = lerp(lerp(ink, float3(1.0, 1.0, 1.0), smoothstep(-0.008, -0.05, d)), float3(0.0, 0.0, 0.0), solid);
    return lerp(lerp(ink * 0.08, ink, solid), pc, m);
}
float4 dl_card(float2 p, float h, float fl, float ax, float2 id, float solid, float hot)
{
    float sq = max(abs(fl), 0.06);
    float2 q = p / h / lerp(float2(sq, 1.0), float2(1.0, sq), ax);
    float db = dl_rbox(q, float2(0.35, 0.5), 0.06);
    float aa = 0.0018 / h;
    float cov = smoothstep(aa, -aa, db);
    float3 o = float3(0.0, 0.0, 0.0);
    if (cov > 0.0)
    {
        float3 ink = lerp(dl_ink(id.y), float3(1.0, 1.0, 1.0), hot);
        if (fl > 0.0)
        {
            o = dl_face(q, id.x, id.y, ink, solid, aa);
        }
        else
        {
            float2 r = float2(q.x + q.y * 0.7, q.x - q.y * 0.7) * 5.0;
            float hq = abs(step(0.5, frac(r.x)) - step(0.5, frac(r.y)));
            ink = lerp(float3(1.0, 0.16, 0.62), float3(1.0, 1.0, 1.0), hot);
            o = lerp(ink, float3(1.0, 1.0, 1.0), hq) * lerp(0.45, 1.0, solid);
        }
        o = lerp(o, lerp(ink, float3(1.0, 1.0, 1.0), solid), smoothstep(-0.05, -0.035, db));
        o *= 0.5 + 0.5 * abs(fl);
    }
    return float4(o, cov);
}
float2 dl_pick(float n, float k)
{
    float r = floor(dl_h(n, k) * 8.999);
    return float2(lerp(r + 1.0, lerp(r + 6.0, 1.0, step(7.5, r)), step(4.5, r)), floor(dl_h(n, k + 3.3) * 3.999));
}
float4 dl_rain(float2 p, float sz, float t, float seed, float dens)
{
    float2 g = p / float2(sz * 0.8, sz);
    float cx = floor(g.x);
    float hc = dl_h(cx, seed);
    g.y -= t * (0.55 + 0.6 * hc) + hc * 9.0;
    float cy = floor(g.y);
    float2 f = float2(frac(g.x) - 0.5, frac(g.y) - 0.5) * float2(0.8, 1.0);
    float h1 = dl_h(cx * 3.0 + cy * 17.0, seed + 1.0);
    float h2 = frac(h1 * 37.7);
    float fl = clamp(cos(t * (1.2 + 1.5 * h2) + h1 * 6.283) * 1.6 + 0.6, -1.0, 1.0);
    float2 q = bc_rot(f, (h1 - 0.5) * 0.5 + 0.2 * sin(t * 0.8 + h2 * 6.0));
    float4 cd = float4(0.0, 0.0, 0.0, 0.0);
    if (h2 > dens && dot(q, q) < 0.20)
    {
        cd = dl_card(q, 0.70, fl, 1.0, dl_pick(cx * 5.0 + cy, seed), 1.0, 0.0);
    }
    return cd;
}
""",
    # dl_slot(i, lay, t): where card i of five lies in layout lay (0 fan, 1 row, 2 five-spot, 3 staircase, 4 a wheel
    # going round with the beat count t): x, y, its tilt, its size
    "dl_hand": """float4 dl_slot(float fi, float lay, float t)
{
    float a = (fi - 2.0) * 0.30;
    float4 sl = float4(0.56 * sin(a), 0.60 - 0.56 * cos(a), a, 1.0);
    if (lay > 3.5)
    {
        a = fi * 1.2566 + t * 0.3927;
        sl = float4(0.31 * cos(a), 0.115 * sin(a), 0.35 * cos(a), 0.80 + 0.14 * sin(a));
    }
    else if (lay > 2.5)
    {
        sl = float4((fi - 2.0) * 0.165, (2.0 - fi) * 0.05, -0.20 + fi * 0.04, 1.0);
    }
    else if (lay > 1.5)
    {
        float m = step(0.5, fi);
        float sx = step(2.5, fi) * 2.0 - 1.0;
        float sy = step(0.25, frac(fi * 0.5)) * 2.0 - 1.0;
        sl = float4(0.31 * sx * m, 0.125 * sy * m, 0.25 * sx * sy * m, 1.22 - 0.50 * m);
    }
    else if (lay > 0.5)
    {
        sl = float4((fi - 2.0) * 0.19, 0.02 * sin(fi * 2.4), 0.10 * sin(fi * 1.7 + 1.0), 0.92);
    }
    return sl;
}
""",
    # dl_chipink(k): a chip's colour. dl_chipface: a chip's face at q (radius 1), turned by spin: eight white inserts
    # in the rim, a white ring, a white pip. dl_stack: a tower of n chips (n may be part of a chip) seen from a little
    # above, p from the middle of its base, R its radius, th a chip's thickness. dl_chiprain: chips falling, spinning,
    # one a cell.
    "dl_chips": """float3 dl_chipink(float k)
{
    k = k - 5.0 * floor(k / 5.0);
    float3 o = float3(1.0, 0.10, 0.22);
    o = lerp(o, float3(0.0, 0.85, 1.0), step(0.5, k));
    o = lerp(o, float3(1.0, 0.86, 0.05), step(1.5, k));
    o = lerp(o, float3(0.22, 1.0, 0.18), step(2.5, k));
    o = lerp(o, float3(1.0, 0.16, 0.62), step(3.5, k));
    return o;
}
float3 dl_chipface(float2 q, float ci, float spin)
{
    float r = length(q);
    float a = atan2(q.y, q.x) + spin;
    float3 o = lerp(dl_chipink(ci), float3(1.0, 1.0, 1.0), step(0.5, frac(a * 1.2732)) * step(0.76, r));
    o = lerp(o, float3(1.0, 1.0, 1.0), step(abs(r - 0.70), 0.045));
    float pip = dl_suit(bc_rot(q, -spin) / 0.74, ci - 4.0 * floor(ci / 4.0)) * 0.74;
    o = lerp(o, float3(1.0, 1.0, 1.0), smoothstep(0.03, -0.03, pip) * step(r, 0.62));
    return o * (1.0 - 0.45 * smoothstep(0.92, 1.0, r));
}
float4 dl_stack(float2 p, float R, float n, float th, float seed, float spin)
{
    float dx = p.x / R;
    float4 o = float4(0.0, 0.0, 0.0, 0.0);
    if (abs(dx) < 1.0)
    {
        float cw = sqrt(1.0 - dx * dx);
        float ey = 0.36 * R * cw;
        float top = -n * th;
        float ys = p.y - ey;
        if (p.y > top - ey && ys < 0.0)
        {
            if (ys > top)
            {
                float kb = floor(-ys / th);
                float fr = frac(-ys / th);
                float ins = step(0.5, frac(asin(dx) * 1.2732 + dl_h(kb, seed + 2.0))) * step(abs(fr - 0.5), 0.28);
                float3 k = lerp(dl_chipink(floor(dl_h(kb, seed) * 4.999)), float3(1.0, 1.0, 1.0), ins);
                o = float4(k * (0.50 + 0.50 * cw) * smoothstep(0.0, 0.14, fr) * smoothstep(1.0, 0.86, fr), 1.0);
            }
            else
            {
                o = float4(dl_chipface(float2(dx, (p.y - top) / (0.36 * R)), floor(dl_h(floor(n - 0.001), seed) * 4.999), spin), 1.0);
            }
        }
    }
    return o;
}
float4 dl_chiprain(float2 p, float sz, float t, float seed, float dens)
{
    float2 g = p / sz;
    float cx = floor(g.x);
    float hc = dl_h(cx, seed);
    g.y -= t * (0.7 + 0.7 * hc) + hc * 9.0;
    float cy = floor(g.y);
    float2 f = float2(frac(g.x) - 0.5, frac(g.y) - 0.5);
    float h1 = dl_h(cx * 3.0 + cy * 17.0, seed + 1.0);
    float h2 = frac(h1 * 37.7);
    float sq = max(abs(cos(t * (1.5 + 2.0 * h2) + h1 * 6.283)), 0.14);
    float2 q = float2(f.x, f.y / sq) / (0.32 + 0.12 * h2);
    float4 o = float4(0.0, 0.0, 0.0, 0.0);
    if (h2 > dens && dot(q, q) < 1.0)
    {
        o = float4(dl_chipface(q, floor(h1 * 19.99), t * 0.7 + h1 * 6.0), smoothstep(1.0, 0.94, length(q)));
    }
    return o;
}
""",
    # dl_fruit(q, ty, aa): a fruit about one unit across at q: colour and cover. 0 cherries, 1 lemon, 2 orange slice,
    # 3 lime slice, 4 watermelon, 5 grapes, 6 banana. dl_orchard: fruit on a staggered grid, one a cell, each its own
    # kind, size, place and turn; kn the kick's number (which of them swell on this kick), kp the kick, grow their
    # size, band how many columns either side of the middle are there (the drop's wave is a strip).
    "dl_fruit": """float dl_seg(float2 p, float2 a, float2 b)
{
    float2 pa = p - a;
    float2 ba = b - a;
    return length(pa - ba * saturate(dot(pa, ba) / dot(ba, ba)));
}
float4 dl_fruit(float2 q, float ty, float aa)
{
    float d = 9.0;
    float3 o = float3(0.0, 0.0, 0.0);
    float3 W = float3(1.0, 1.0, 1.0);
    if (ty < 0.5)
    {
        float2 a = q - float2(-0.20, 0.20);
        float2 b = q - float2(0.21, 0.26);
        float d1 = min(length(a), length(b)) - 0.20;
        float ds = min(dl_seg(q, float2(-0.18, 0.02), float2(0.08, -0.42)), dl_seg(q, float2(0.20, 0.08), float2(0.08, -0.42))) - 0.022;
        d = min(d1, ds);
        o = lerp(float3(0.30, 1.0, 0.22), float3(1.0, 0.05, 0.16), step(d1, ds));
        o = lerp(o, W, smoothstep(0.065, 0.04, min(length(a + float2(0.07, 0.08)), length(b + float2(0.07, 0.08)))));
    }
    else if (ty < 1.5)
    {
        d = max(length(q - float2(0.0, 0.24)), length(q + float2(0.0, 0.24))) - 0.50;
        o = lerp(float3(1.0, 0.92, 0.08), W, smoothstep(0.035, 0.015, abs(length(q - float2(0.0, 0.30)) - 0.46)) * step(abs(q.x), 0.24) * step(q.y, 0.0));
    }
    else if (ty < 3.5)
    {
        float r = length(q);
        d = r - 0.44;
        float lime = step(2.5, ty);
        float mem = (0.5 - abs(frac(atan2(q.y, q.x) * 1.5915) - 0.5)) * r * 0.628;
        o = lerp(W, lerp(float3(1.0, 0.72, 0.10), float3(0.72, 1.0, 0.30), lime), smoothstep(0.010, 0.028, mem) * step(r, 0.35) * step(0.05, r));
        o = lerp(o, lerp(float3(1.0, 0.48, 0.0), float3(0.30, 1.0, 0.12), lime), step(0.385, r));
    }
    else if (ty < 4.5)
    {
        float2 w = q - float2(0.0, -0.17);
        float r = length(w);
        d = max(r - 0.50, -w.y);
        o = lerp(float3(1.0, 0.12, 0.30), W, step(0.385, r));
        o = lerp(o, float3(0.20, 0.95, 0.22), step(0.425, r));
        float sd = length(float2((frac(atan2(w.y, w.x) * 2.228) - 0.5) * 0.449 * r, (r - 0.25) * 0.55));
        o = lerp(o, float3(0.03, 0.0, 0.03), smoothstep(0.034, 0.022, sd));
    }
    else if (ty < 5.5)
    {
        float2 a = float2(abs(q.x), q.y);
        float d1 = min(min(length(a - float2(0.22, -0.14)), length(a - float2(0.0, -0.14))), min(length(a - float2(0.11, 0.05)), length(a - float2(0.0, 0.24)))) - 0.125;
        float ds = dl_rbox(q - float2(0.03, -0.36), float2(0.022, 0.09), 0.01);
        d = min(d1, ds);
        o = lerp(float3(0.30, 1.0, 0.22), float3(0.74, 0.28, 1.0), step(d1, ds));
        float hl = min(min(length(a - float2(0.19, -0.18)), length(a - float2(0.0, -0.19))), min(length(a - float2(0.08, 0.01)), length(a - float2(0.0, 0.19))));
        o = lerp(o, W, smoothstep(0.04, 0.022, hl) * step(d1, ds));
    }
    else
    {
        float ro = length(q - float2(0.0, -0.31));
        d = max(max(ro - 0.56, 0.50 - length(q - float2(0.0, -0.52))), abs(q.x) - 0.44);
        o = lerp(float3(1.0, 0.88, 0.08), float3(0.50, 0.28, 0.05), step(0.39, abs(q.x)));
        o = lerp(o, W, smoothstep(0.022, 0.010, abs(ro - 0.505)) * step(abs(q.x), 0.27));
    }
    o *= 0.50 + 0.50 * smoothstep(0.0, -0.03, d);
    return float4(o, smoothstep(aa, -aa, d));
}
float4 dl_orchard(float2 p, float sz, float seed, float spin, float kn, float kp, float grow, float band)
{
    float2 g = p / sz;
    float row = floor(g.y);
    g.x += 0.5 * step(0.25, frac(row * 0.5));
    float2 id = float2(floor(g.x), row);
    float2 f = float2(frac(g.x) - 0.5, frac(g.y) - 0.5);
    float h1 = bc_hash(id + float2(seed * 7.3, seed * 1.7));
    float h2 = frac(h1 * 41.3);
    float h3 = frac(h1 * 97.7);
    float pop = step(0.66, frac(h3 + kn * 0.618)) * kp;
    float sc = (0.56 + 0.14 * h3) * grow * (1.0 + 0.24 * pop);
    float2 q = bc_rot(f - (float2(h2, h3) - float2(0.5, 0.5)) * 0.18, (h2 - 0.5) * spin + h1 * 6.283) / max(sc, 0.001);
    float4 fr = float4(0.0, 0.0, 0.0, 0.0);
    float on = step(0.14, h1) * step(abs(id.x + 0.5), band);
    if (on > 0.5 && dot(q, q) < 0.60)
    {
        fr = dl_fruit(q, floor(h2 * 6.999), 0.0035 / (sz * max(sc, 0.05)));
        fr.xyz = lerp(fr.xyz, float3(1.0, 1.0, 1.0), pop * pop * 0.45);
        float ring = pop * smoothstep(0.06, 0.0, abs(length(q) - 0.36 - 0.36 * (1.0 - kp))) * (1.0 - fr.w);
        fr = max(fr, float4(ring, ring * 0.9, ring * 0.5, ring));
    }
    return fr;
}
""",
}
NEED_DEPS = {"dl_cards": ["dl_base", "rot"], "dl_hand": ["dl_base"], "dl_chips": ["dl_base", "dl_cards", "rot"],
             "dl_fruit": ["dl_base", "rot", "hash"]}

SOURCES = {}


def src(key, label, about, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin="new (10 Dec: the card table)", needs=needs, code=_indent(code))


# ================================================================= dealthand
# A hand is two bars. hu runs -0.5 .. 7.5 beats through it (the half beat before the hand's first beat is its first card
# in the air): card i flies for the half beat before beat i and lands on it, white-hot, a ring running out; the full
# hand is held from beat 4, one card jumping on each beat; from 6.85 it is swept off, the left cards first. Hand 0 of
# a phrase (the app puts bar 1 on each drop) is the royal flush, a card every half beat, with the cards raining behind
# while the drop rings (q23). On the last beat of each bar every landed card turns right over, a wave from the left
# (off the beat clock: on every snare it left the hand showing its backs most of the time); the snare rocks the hand.
src("dealthand", "Dealt hand", "five big cards dealt in on the beat, white-hot as they land, turned over on the snare, swept off every two bars; a royal flush and a shower of cards on the drop",
    ["dl_base", "dl_cards", "dl_hand", "rot"], """float t = dl_t();
float pb = dl_pb() + 0.5;
float hn = floor(pb / 8.0);
float hu = pb - hn * 8.0 - 0.5;
float hid = dl_phr() * 8.0 + hn + floor(q12 * 64.0) + q24 * 5.0;
float first = step(hn - 8.0 * floor(hn / 8.0), 0.5);
float gap = lerp(1.0, 0.5, first);
float lay = floor(dl_h(hid, 1.0) * 4.999) * (1.0 - first);
float flush = max(first, step(0.65, dl_h(hid, 2.0)));
float fsu = lerp(floor(dl_h(hid, 3.0) * 3.999), 1.0 + floor(dl_h(hid, 3.0) * 2.999), first);
float dirn = 1.0 - 2.0 * step(0.5, frac(hid * 0.5));
float dw = smoothstep(0.03, 0.25, q23);
float solid = 1.0 - smoothstep(0.25, 0.70, dl_rz());
float ss = frac((t + 1.0) * 0.25) * 240.0 / max(bt_bpm, 60.0);
float wob = 0.10 * q19 * (1.0 - 2.0 * step(0.25, frac(q20 * 0.5)));
float bl = dl_bl();
float2 p = bc_rot(c, 0.035 * sin(t * 0.39) + wob) * (1.0 + 0.35 * dl_rz()) / (1.0 + 0.06 * q1 * solid + 0.20 * q23 + 0.30 * bl);
float3 o = float3(0.0, 0.0, 0.0);
float rd = max(smoothstep(0.0, 0.35, bl), dw * (0.22 + 0.26 * dl_en()));
if (rd > 0.0)
{
    float4 rn = dl_rain(p, 0.21, dl_tw(t, 5.0) * 1.3, 3.0, 1.0 - 0.9 * rd);
    o = rn.xyz * rn.w * 0.85;
}
float li = clamp(floor(hu / gap), 0.0, 4.0);
float rs = max(hu - li * gap, 0.0);
float4 rsl = dl_slot(li, lay, t);
float ring = smoothstep(0.012, 0.0, abs(length(p - rsl.xy) - 0.15 - rs * 0.42)) * exp(-rs * 2.5) * step(0.0, hu) * step(hu, 6.85);
float2 sp = p - float2(0.0, 0.02);
float sr = length(sp);
float si = atan2(sp.y, sp.x) * 2.5465 + t * 0.125;
float sl2 = 0.30 + 0.14 * step(0.25, frac(floor(si) * 0.5)) + 0.16 * q1 + 0.9 * bl;
float sun = smoothstep(0.27, 0.20, abs(frac(si) - 0.5)) * smoothstep(0.12, 0.16, sr) * (smoothstep(sl2, sl2 - 0.02, sr) * (0.60 * q1 * solid + 0.45 * dw + 0.5 * bl) + 0.32 * q21 * solid * smoothstep(0.25, 0.23, sr));
o = max(o, float3(ring + sun, ring + sun * 0.80, ring + sun * 0.08));
float jb = floor(hu) - 5.0 * floor(floor(hu) / 5.0);
float fi = 0.0;
for (int i = 0; i < 5; i++)
{
    float land = fi * gap;
    float fly = saturate((hu - land + 0.5) / 0.5);
    if (fly > 0.0)
    {
        float e = 1.0 - (1.0 - fly) * (1.0 - fly) * (1.0 - fly);
        float hot = step(land, hu) * exp(-max(hu - land, 0.0) * 7.0);
        float jmp = step(abs(fi - jb), 0.5) * step(4.0 * gap + 0.5, hu) * exp(-frac(hu) * 4.0);
        float sw = saturate((hu - 6.85 - 0.06 * fi) / 0.4);
        float4 sl = dl_slot(fi, lay, t);
        float2 pos = lerp(float2(0.0, -0.46), sl.xy, e) + float2(dirn * 1.3 * sw * sw, -0.08 * sw - 0.04 * jmp);
        float tilt = sl.z + (1.0 - e) * 4.0 * dirn + dirn * 2.2 * sw;
        float hh = 0.36 * sl.w * (0.35 + 0.65 * e) * (1.0 + 0.16 * hot + 0.20 * jmp);
        float2 d = p - pos;
        if (dot(d, d) < hh * hh * 0.42)
        {
            float fph = saturate((ss - 0.03 * fi) / 0.28);
            float fl = lerp(-cos(3.1416 * e), cos(6.2832 * fph), step(1.0, fly));
            float2 id = dl_pick(hid, fi + 10.0);
            id = float2(lerp(id.x, lerp(10.0 + fi, 1.0, step(3.5, fi)), first), lerp(id.y, fsu, flush));
            float4 cd = dl_card(bc_rot(d, -tilt), hh, fl, 0.0, id, solid, saturate(hot + 0.5 * jmp));
            o = lerp(o, cd.xyz, cd.w);
        }
    }
    fi += 1.0;
}
s = o * dl_lv();
""")

# ================================================================= cascade
# Eight cards are in the air at once, a new one every sixteenth (each takes two beats to cross). The stream's cards
# are drawn from the ends inwards, so the ones at the top of the arc, nearest and biggest, lie over the rest. Each
# leaves back up and has turned face up a third of the way over. The kick lifts the arc and lights the card at the
# top. On the drop the waterfall falls behind the stream at once (two depths of tumbling cards, dl_sh: full through
# the blast, about half after, thinning out after three seconds); 0.9 s on the stream is thrown outwards off the
# screen, and it flies back in as the waterfall thins. A phrase accent does the same without the blast.
src("cascade", "Shuffle cascade", "a stream of cards springing in an arc between two decks, one on every sixteenth, the other way each bar; on the drop a waterfall of tumbling cards fills the screen",
    ["dl_base", "dl_cards", "rot"], """float t = dl_t();
float pb = dl_pb();
float td = dl_sd();
float solid = 1.0 - smoothstep(0.25, 0.70, dl_rz());
float bar = floor(pb / 4.0);
float mode = floor(bar / 4.0) + q24;
mode = mode - 4.0 * floor(mode / 4.0);
float mir = step(0.25, frac(mode * 0.5));
float rev = mir * step(2.5, mode);
float dirn = 1.0 - 2.0 * step(0.25, frac(bar * 0.5));
float2 p = c * (1.0 + 0.35 * dl_rz()) / (1.0 + 0.05 * q1 * solid + 0.12 * q23 + 0.35 * dl_bl());
float2 pm = float2(lerp(p.x * dirn, abs(p.x), mir), p.y);
float xa = lerp(-0.36, 0.0, mir);
float xb = lerp(0.36, 0.40, mir);
float hgt = 0.30 + 0.05 * q1 * solid + 0.03 * sin(t * 0.7854);
float ex = 1.0 + 5.0 * smoothstep(0.45, 0.33, q23) * (1.0 - smoothstep(2.5, 3.3, td));
float3 o = float3(0.0, 0.0, 0.0);
float wf = 1.0 - 0.93 * dl_sh(td, 2.6, 3.8);
if (wf < 1.0)
{
    float4 w2 = dl_rain(p + float2(0.07, 0.0), 0.25, dl_tw(t, 5.0) * 0.8, 2.0, wf);
    o = w2.xyz * w2.w * 0.8;
    float4 w1 = dl_rain(p, 0.43, dl_tw(t, 5.0), 1.0, wf);
    o = lerp(o, w1.xyz, w1.w);
}
float prog = frac(pb / 4.0);
float isb = step((xa + xb) * 0.5, pm.x);
float2 dq = pm - float2(lerp(xa, xb, isb), 0.27);
float dh = 0.025 + 0.11 * lerp(1.0 - prog, prog, abs(isb - rev));
float deck = step(abs(dq.x + 0.012 * (dl_h(floor(dq.y * 150.0), 4.0) - 0.5)), 0.075) * step(-dh, dq.y) * step(dq.y, 0.004) * (2.0 - ex);
o = lerp(o, float3(1.0, 1.0, 1.0) * (0.45 + 0.55 * step(0.4, frac(dq.y * 150.0))), saturate(deck));
o = lerp(o, float3(1.0, 0.16, 0.62), saturate(deck) * step(dq.y, -dh + 0.012));
float bt8 = t * 4.0;
float kk = 0.0;
for (int i = 0; i < 8; i++)
{
    float j = lerp(kk * 0.5, 7.0 - (kk - 1.0) * 0.5, step(0.25, frac(kk * 0.5)));
    float sj = (frac(bt8) + j) / 8.0;
    float cid = floor(bt8) - j;
    float sr = lerp(sj, 1.0 - sj, rev);
    float arc = 4.0 * sj * (1.0 - sj);
    float2 pos = float2(lerp(xa, xb, sr), 0.13 - hgt * arc) * ex + float2(0.0, 0.10 * (1.0 - ex));
    float hh = 0.13 * (1.0 + 1.25 * arc);
    float2 d = pm - pos;
    if (dot(d, d) < hh * hh * 0.42)
    {
        float fl = -cos(3.1416 * saturate(sj * 3.0));
        float tilt = (sr - 0.5) * 2.2 + 0.4 * sin(cid * 2.4 + t * 0.5) + 1.5708 * dl_bk(t) + 0.25 * q19;
        float hot = max(q1 * solid * smoothstep(0.22, 0.0, abs(sj - 0.5)) * 0.85, 0.6 * q21 * solid * smoothstep(0.22, 0.0, sj));
        float4 cd = dl_card(bc_rot(d, -tilt), hh, fl, 0.0, dl_pick(cid, 7.0 + floor(q12 * 20.0)), solid, hot);
        o = lerp(o, cd.xyz, cd.w);
    }
    kk += 1.0;
}
s = o * dl_lv();
""")

# ================================================================= chips
# Five towers, each 0.2 of the width (a pixel only works out the tower of its own column). A tower's height is drawn by
# lot each beat and eased over the beat's first quarter (mx_beat), so on every beat some shoot up and some topple; the
# kick stretches every chip apart like a spring, and a breakdown keeps them low. Three big chips bounce across in
# front, landing on alternate beats (a flash as each lands), turning edge-on and round as they spin.
src("chips", "Chip stacks", "five towers of casino chips jumping to new heights on every beat and sprung by the kick, big chips bouncing across in front; a jackpot shower of chips on the drop",
    ["dl_base", "dl_cards", "dl_chips", "rot", "mx_beat"], """float t = dl_t();
float td = dl_sd();
float dw = smoothstep(0.03, 0.25, q23);
float en = max(dl_en(), dw);
float bt = mx_beat();
float bn = floor(bt);
float2 p = c * (1.0 + 0.35 * dl_rz()) / (1.0 + 0.04 * q1 * en + 0.12 * q23 + 0.30 * dl_bl());
float blk = dl_pb() / 16.0;
float bk = floor(blk) + q24;
bk = bk - 4.0 * floor(bk / 4.0);
float N = 5.0 - 2.0 * step(0.5, bk) + 4.0 * step(1.5, bk) - 3.0 * step(2.5, bk);
float W = 1.0 / N;
float sx = clamp(floor(p.x / W + N * 0.5), 0.0, N - 1.0);
float R = 0.44 * W;
float th = 0.37 * R;
float nmax = 0.33 / th;
float sd = sx * 3.1 + bk * 11.0 + floor(q12 * 30.0);
float n = lerp(1.0 + floor(dl_h(bn - 1.0, sd) * nmax), 1.0 + floor(dl_h(bn, sd) * nmax), bt - bn);
n = lerp(n * (0.70 + 0.30 * en), nmax + 1.0, dw * 0.8) * smoothstep(0.0, 0.05, frac(blk)) * (1.0 - smoothstep(0.95, 1.0, frac(blk)));
float4 st = dl_stack(p - float2((sx + 0.5 - N * 0.5) * W, 0.25), R, n, th * (1.0 + 0.45 * q1 * en), sd, sd + 0.3927 * (q28 - q21));
st *= step(0.05, n);
float3 o = st.xyz * st.w;
float fi = 0.0;
for (int i = 0; i < 3; i++)
{
    float ph = t * 0.5 + fi * 0.5;
    float R = 0.095 + 0.035 * fi;
    float dirn = 1.0 - 2.0 * step(0.25, frac(fi * 0.5));
    float2 pos = float2(dirn * (frac(t * (0.040 + 0.016 * fi) + fi * 0.37 + q12) * 1.6 - 0.8), 0.19 - 0.3 * R - abs(sin(3.1416 * ph)) * (0.26 + 0.05 * fi) * (0.7 + 0.3 * en));
    float sq = max(abs(cos(t * (0.8 + 0.25 * fi) + fi * 2.0 + 3.1416 * (q20 - q19))), 0.12);
    float2 q = (p - pos) / R / float2(sq, 1.0);
    float r = length(q);
    if (r < 1.0)
    {
        float3 cf = dl_chipface(q, fi * 2.0 + floor(ph), t * 0.5);
        cf = lerp(cf, float3(1.0, 1.0, 1.0), exp(-frac(ph) * 9.0) * 0.45);
        o = lerp(o, cf, smoothstep(1.0, 0.96, r));
    }
    fi += 1.0;
}
float wf = 1.0 - 0.9 * dl_sh(td, 2.8, 4.2);
if (wf < 1.0)
{
    float4 r2 = dl_chiprain(p + float2(0.05, 0.0), 0.13, dl_tw(t, 5.0), 2.0, wf);
    o = lerp(o, r2.xyz * 0.85, r2.w);
    float4 r1 = dl_chiprain(p, 0.21, dl_tw(t, 5.0) * 1.25, 1.0, wf);
    o = lerp(o, r1.xyz, r1.w);
}
s = o * dl_lv();
""")

# ================================================================= fruitstorm
# Three depths of fruit, far to near, each on its own staggered grid sliding across (adv: on with the beat, a lurch
# with every kick, a long one on the drop), the whole storm tilting slowly. Each kick about a third of the fruit swell
# and flash white and throw a ring of juice (a different third each kick); the snare gives every fruit a turn. In a
# breakdown the near fruit are gone and the rest are small. Blocks 2 and 4 of the phrase's four (bars 5-8, 13-16)
# have a giant fruit in the middle, a new kind each bar, springing in. On the drop the whole storm is thrown nine
# beats on in under a second (the blast), then a strip of huge fruit, two columns wide, crosses the screen in about
# two seconds (the strip alone on a phrase accent).
src("fruitstorm", "Fruit storm", "bright fruit blowing across in three depths, thrown forward and bursting on the kick, spun by the snare, a giant fruit in the middle some bars; a wave of huge fruit on the drop",
    ["dl_base", "dl_fruit", "rot", "hash"], """float t = dl_t();
float pb = dl_pb();
float td = dl_sd();
float dw = smoothstep(0.03, 0.25, q23);
float en = max(dl_en(), dw);
float kp = q1 * en;
float bl = dl_bl();
float spin = 0.5 * (q20 - q19) + 0.25 * t;
float2 p = bc_rot(c, 0.20 * sin(t * 0.098) + 0.05 * sin(t * 0.39)) * (1.0 + 0.35 * dl_rz()) / (1.0 + 0.07 * kp + 0.12 * q23 + 0.45 * bl);
p.x *= 1.0 - 2.0 * step(0.25, frac(q24 * 0.5));
float adv = t + 0.7 * (q2 - q1) + 9.0 * (q24 - bl * bl);
float sdx = floor(q12 * 40.0) + q24;
float4 f1 = dl_orchard(p + float2(-adv * 0.030, adv * 0.007), 0.105, 1.0 + sdx, spin, q2, kp, 0.8 + 0.2 * en, 999.0);
float3 o = f1.xyz * f1.w * (0.70 + 0.28 * q21);
float4 f2 = dl_orchard(p + float2(-adv * 0.055, -adv * 0.011), 0.17, 2.0 + sdx, -spin, q2 + 3.0, kp, 0.8 + 0.2 * en, 999.0);
o = lerp(o, f2.xyz, f2.w);
float blk = pb / 16.0;
float hin = step(0.25, frac(floor(blk) * 0.5)) * smoothstep(0.0, 0.05, frac(blk)) * (1.0 - smoothstep(0.95, 1.0, frac(blk))) * en;
if (hin > 0.01)
{
    float hb = floor(pb / 4.0);
    float hs = 0.44 * hin * (1.0 + 0.13 * kp) * (1.0 - 0.6 * exp(-frac(pb / 4.0) * 20.0));
    float2 hq = bc_rot(p - float2(0.06 * sin(t * 0.39), 0.03 * sin(t * 0.52)), 0.35 * sin(t * 0.196) + 0.5 * (q20 - q19)) / hs;
    if (dot(hq, hq) < 0.36)
    {
        float4 fh = dl_fruit(hq, hb + sdx - 7.0 * floor((hb + sdx) / 7.0), 0.004 / hs);
        o = lerp(o, lerp(fh.xyz, float3(1.0, 1.0, 1.0), 0.25 * q1 * q1), fh.w);
    }
}
float4 f3 = dl_orchard(p + float2(-adv * 0.10, adv * 0.018), 0.27, 3.0 + sdx, spin, q2 + 6.0, kp, 0.7 + 0.3 * en, 999.0);
o = lerp(o, f3.xyz, f3.w);
if (td > 0.9 && td < 3.3)
{
    float4 f4 = dl_orchard(p - float2(-1.5 + (td - 0.92) * 1.3, 0.03), 0.47, 4.0 + q24, spin, q2, kp, 1.25, 1.2);
    o = lerp(o, f4.xyz, f4.w);
}
s = o * dl_lv();
""")

# ================================================================= costs (mixer_costs.py weights)
# Set here, not in mixer_costs.py, so this file is the whole addition. Measured 10 Dec on the bmax's Iris Xe: each
# source's shader drawn uncapped at 1280 x 720 beside sources already in the table (see the notes at the end).
import mixer_costs
mixer_costs.COSTS["sources"].update(dealthand=1.4, cascade=1.2, chips=0.7, fruitstorm=1.2)
