"""Mixer SOURCES for the deck of cards, the party's theme (30 Nov 2026 overnight: court cards "the weirder and older the
better", Find the Lady "this is cool, let's expand on that", pips counting the beat, and Big Two on a Ceefax page, the
card game they play at the Brown Mountain).

    bigtwo     P402 on Errortext: a game of Big Two played out one play a beat (bigtwo.py plays the games, with real
               rules; make_bigtwo.swift bakes them and the page into bc_bigtwo.png), then the result page with the
               house titles: PRESIDENT, SECRETARY, a dash, SCUM. A different game each time round.
    courts     court cards from two of the oldest decks there are (the Cloisters cards, Flanders about 1475-80, and Jean
               Dodal's stencilled tarot, Lyon about 1701) and a 19th-century double-headed set, as an exquisite corpse:
               head, body and legs from three different courts, one band spun on like a fruit machine reel each bar;
               paper dark, ink lines pale; double-headed on the drop
    lady       Find the Lady: three old-backed cards (five some rounds) shown, turned down and hustled about, faster
               through the phrase, under the hands from La Tour's Cheat; on the drop one is turned: the queen, or the
               cheat's ace of diamonds and then where she really was. Some rounds the lady is a hole in the card
               (with the back style "window" the back shows through her)
    pips       pips count the beat: a real 19th-century pip card, the ace on beat 1, the two on 2, the three, the four;
               a new suit dealt in on each bar, the bars before lying about dim on the felt
    cardbacks  a wall of Victorian card backs drifting by, one turning over to a court each bar, a wave of them on the drop
    housecards a house of cards built one card a bar, the lady on top at bar 16; it falls on the drop

THE PART CONTRACT at the top of mixer.py holds: each sets s from c, reads only the shared q-variables and the beat
clock, sits on black or near black; the kick, snare and hats move small things, only the capped flash and the drop
change a large area. Helper names start cr_.
"""
from mixer import _indent
from cards import H_CARDS

NEEDS = {
    # bc_bigtwo.png, point sampled (sampler_pc_): cr_t reads one texel as 0-255 values; the pages, labels, digits and
    # suits as make_bigtwo.swift lays them out; cr_st(i) is game i's start on the beat clock, in beats (i = 255: the loop)
    "cr_bigtwo": """sampler sampler_pc_bc_bigtwo;
float4 cr_t(float2 t)
{
    return floor(tex2D(sampler_pc_bc_bigtwo, (t + float2(0.5, 0.5)) / 512.0) * 255.0 + float4(0.5, 0.5, 0.5, 0.5));
}
float cr_st(float i)
{
    float4 t = cr_t(float2(i, 351.0));
    return (t.x + 256.0 * t.y) * 16.0;
}
float3 cr_page(float pg, float2 px)
{
    float inb = step(0.0, px.x) * step(px.x, 240.0) * step(0.0, px.y) * step(px.y, 250.0);
    float2 q = clamp(floor(px), float2(0.0, 0.0), float2(239.0, 249.0));
    return tex2D(sampler_pc_bc_bigtwo, (q + float2(pg * 256.0 + 0.5, 0.5)) / 512.0).xyz * inb;
}
float cr_lab(float i, float cc, float2 f)
{
    float r = floor(i / 5.0 + 0.001);
    float2 t = float2((i - r * 5.0) * 96.0 + cc * 6.0 + floor(clamp(f.x, 0.0, 0.99) * 6.0), 256.0 + r * 10.0 + floor(clamp(f.y, 0.0, 0.99) * 10.0));
    float inb = step(0.0, cc) * step(cc, 15.5) * step(0.0, f.y) * step(f.y, 1.0);
    return step(0.5, tex2D(sampler_pc_bc_bigtwo, (t + float2(0.5, 0.5)) / 512.0).x) * inb;
}
float cr_glyph(float x0, float2 f)
{
    float2 t = float2(x0 + floor(clamp(f.x, 0.0, 0.99) * 6.0), 340.0 + floor(clamp(f.y, 0.0, 0.99) * 10.0));
    return step(0.5, tex2D(sampler_pc_bc_bigtwo, (t + float2(0.5, 0.5)) / 512.0).x) * step(0.0, f.y) * step(f.y, 1.0);
}
float cr_num(float v, float cc, float c0, float c1, float z, float2 f)
{
    float e = max(c1 - cc, 0.0);
    float d = floor(max(v, 0.0) / pow(10.0, e) + 0.001);
    float show = step(c0 - 0.5, cc) * step(cc, c1 + 0.5) * max(z, max(step(0.5, d), step(e, 0.5)));
    return cr_glyph((d - 10.0 * floor(d / 10.0)) * 6.0, f) * show;
}
float2 cr_card(float cd, float cc, float2 f)
{
    float k = cd - 1.0;
    float rk = floor(k / 4.0 + 0.001);
    float su = k - rk * 4.0;
    float g = lerp(cr_lab(20.0 + rk, cc, f), cr_glyph(60.0 + su * 6.0, f), step(1.5, cc));
    return float2(g * step(0.5, cd) * step(-0.5, cc) * step(cc, 2.5), step(abs(su), 0.5) + step(abs(su - 2.0), 0.5));
}
float cr_cardat(float4 t1, float4 t2, float i)
{
    float v = lerp(t1.x, t1.y, step(0.5, i));
    v = lerp(v, t1.z, step(1.5, i));
    v = lerp(v, t2.x, step(2.5, i));
    return lerp(v, t2.y, step(3.5, i));
}
float cr_count(float4 s3, float seat)
{
    float a = lerp(floor(s3.x / 16.0), floor(s3.y / 16.0), step(1.5, seat));
    float b = lerp(s3.x - 16.0 * floor(s3.x / 16.0), s3.y - 16.0 * floor(s3.y / 16.0), step(1.5, seat));
    return lerp(a, b, step(0.5, frac(seat * 0.5)));
}
float cr_outat(float4 s3, float p)
{
    return floor(s3.z / pow(4.0, p + 1.0)) - 4.0 * floor(s3.z / pow(4.0, p + 2.0));
}
float cr_place(float4 s3, float seat)
{
    float n = s3.z - 4.0 * floor(s3.z / 4.0);
    float pl = 0.0;
    float fi = 0.0;
    for (int i = 0; i < 3; i++)
    {
        pl = lerp(pl, fi + 1.0, step(fi + 0.5, n) * step(abs(cr_outat(s3, fi) - seat), 0.5));
        fi += 1.0;
    }
    return pl;
}
float3 cr_hd(float3 o, float2 px, float pn)
{
    float inh = step(0.0, px.y) * step(px.y, 10.0);
    float cc = floor(px.x / 6.0);
    float2 f = float2(frac(px.x / 6.0), px.y / 10.0);
    float ts = 85620.0 + q11;
    float hh = floor(ts / 3600.0);
    float mm = floor(ts / 60.0);
    float ck = cr_num(hh - 24.0 * floor(hh / 24.0), cc, 32.0, 33.0, 1.0, f) + cr_num(mm - 60.0 * floor(mm / 60.0), cc, 35.0, 36.0, 1.0, f) + cr_num(floor(ts) - 60.0 * mm, cc, 38.0, 39.0, 1.0, f);
    return saturate(o + (float3(1.0, 1.0, 1.0) * cr_num(pn, cc, 1.0, 3.0, 1.0, f) + float3(1.0, 1.0, 0.0) * ck) * inh);
}
float3 cr_crt(float3 o, float2 px)
{
    o = lerp(o, float3(0.0, 0.0, 0.8), step(px.y, 10.0) * (1.0 - step(0.5, max(o.x, max(o.y, o.z)))) * q9 * 0.85);
    float2 e = abs(px / float2(240.0, 250.0) - float2(0.5, 0.5)) * 2.0;
    float inp = step(0.0, px.x) * step(px.x, 240.0) * step(0.0, px.y) * step(px.y, 250.0);
    return o * (0.80 + 0.20 * step(0.3, frac(px.y * 0.5))) * (1.0 - 0.25 * dot(e * e, e * e)) * inp;
}
float2 cr_scr(float2 c, float wide, float bulge)
{
    float2 p = c / float2(lerp(0.75, 0.97, wide), 0.54);
    p *= 1.0 + bulge * dot(p, p);
    return (p + float2(0.5, 0.5)) * float2(240.0, 250.0);
}
""",
    # P402 1/2: the table at step k of the game in row gy (see make_bigtwo.swift for what is where on the page)
    "cr_bigplay": """float3 cr_play(float2 px, float gy, float k, float num, float since)
{
    float row = floor(px.y / 10.0);
    float cc = floor(px.x / 6.0);
    float2 f = float2(frac(px.x / 6.0), frac(px.y / 10.0));
    float3 Y = float3(1.0, 1.0, 0.0);
    float3 W = float3(1.0, 1.0, 1.0);
    float3 C = float3(0.0, 1.0, 1.0);
    float3 o = cr_page(0.0, px);
    float4 s0 = cr_t(float2(k * 4.0, gy));
    float4 s2 = cr_t(float2(k * 4.0 + 2.0, gy));
    float4 s3 = cr_t(float2(k * 4.0 + 3.0, gy));
    float4 n0 = cr_t(float2(k * 4.0 + 4.0, gy));
    o += W * cr_num(num, cc, 36.0, 38.0, 1.0, f) * step(abs(row - 3.0), 0.5);
    if (row > 5.5 && row < 12.5 && frac(row * 0.5) < 0.25)
    {
        float seat = (row - 6.0) * 0.5;
        float n = cr_count(s3, seat);
        float placed = cr_place(s3, seat);
        float me = step(abs(s0.x - seat), 0.5);
        o = lerp(o, o * Y, me * step(cc, 6.5));
        o = lerp(o, float3(0.0, 0.0, 1.0), me * step(cc, 6.5) * step(0.5, 1.0 - o.x) * step(since, 0.25));
        float nx = step(abs(s2.z - seat), 0.5) * step(cc, 0.5) * step(abs(f.x - 0.5) * 2.0, 1.0 - abs(f.y - 0.5) * 2.0);
        o += Y * nx;
        float j = cc - 8.0;
        o += float3(0.0, 1.0, 0.0) * step(-0.5, j) * step(j, n - 0.5) * step(0.17, f.x) * step(f.x, 0.83) * step(0.1, f.y) * step(f.y, 0.9);
        o += W * cr_num(n, cc, 21.0, 22.0, 0.0, f) * (1.0 - step(0.5, placed)) * step(0.5, n);
        if (cc > 24.5)
        {
            float lk = -1.0;
            float stale = 0.0;
            float old = 0.0;
            float kj = k;
            for (int i = 0; i < 4; i++)
            {
                float4 t0 = cr_t(float2(max(kj, 0.0) * 4.0, gy));
                float hit = step(0.0, kj) * step(abs(t0.x - seat), 0.5) * step(lk, -0.5);
                lk = lerp(lk, kj, hit);
                old = lerp(old, stale, hit);
                stale = max(stale, step(0.5, frac(t0.z * 0.5)) * step(0.0, kj));
                kj -= 1.0;
            }
            float4 a0 = cr_t(float2(max(lk, 0.0) * 4.0, gy));
            float4 a1 = cr_t(float2(max(lk, 0.0) * 4.0 + 1.0, gy));
            float4 a2 = cr_t(float2(max(lk, 0.0) * 4.0 + 2.0, gy));
            float ci = floor((cc - 25.0) / 3.0);
            float2 cg = cr_card(cr_cardat(a1, a2, ci), cc - 25.0 - ci * 3.0, f);
            float3 la = lerp(W, float3(1.0, 0.0, 0.0), cg.y) * cg.x * step(0.5, a0.y);
            la += float3(1.0, 0.0, 1.0) * cr_lab(4.0, cc - 25.0, f) * step(a0.y, 0.5);
            la *= step(0.0, lk) * (1.0 - old) * (1.0 - step(0.5, placed));
            la += C * cr_lab(33.0 + placed, cc - 25.0, f) * step(0.5, placed);
            o += la;
        }
    }
    if (row > 13.5 && row < 16.5)
    {
        float tk = -1.0;
        float kj = k;
        for (int i = 0; i < 4; i++)
        {
            float4 t0 = cr_t(float2(max(kj, 0.0) * 4.0, gy));
            tk = lerp(tk, kj, step(0.0, kj) * step(0.5, t0.y) * step(tk, -0.5));
            kj -= 1.0;
        }
        float4 b0 = cr_t(float2(max(tk, 0.0) * 4.0, gy));
        float4 b1 = cr_t(float2(max(tk, 0.0) * 4.0 + 1.0, gy));
        float4 b2 = cr_t(float2(max(tk, 0.0) * 4.0 + 2.0, gy));
        float has = step(0.0, tk);
        o += Y * cr_lab(4.0 + b0.y, cc - 14.0, f) * step(abs(row - 14.0), 0.5) * has;
        o += W * cr_lab(b0.x, cc - 31.0, f) * step(abs(row - 14.0), 0.5) * has;
        float nc = step(0.5, b1.x) + step(0.5, b1.y) + step(0.5, b1.z) + step(0.5, b2.x) + step(0.5, b2.y);
        float x0 = 20.0 - 2.0 * nc;
        float ci = floor((cc - x0) / 4.0);
        float cj = cc - x0 - ci * 4.0;
        float2 f2 = float2(f.x, (px.y - 150.0) / 20.0);
        float cd = cr_cardat(b1, b2, ci) * step(0.0, ci) * step(ci, nc - 0.5);
        float box = step(0.5, cd) * step(cj, 2.5) * step(14.5, row) * has;
        float2 cg = cr_card(cd, cj, f2);
        o = lerp(o, lerp(W, lerp(float3(0.0, 0.0, 0.0), float3(1.0, 0.0, 0.0), cg.y), cg.x), box);
    }
    if (abs(row - 18.0) < 0.5)
    {
        float isout = step(0.5, frac(s0.z * 0.25));
        float clr = step(0.5, frac(n0.z * 0.5)) * (1.0 - step(0.5, frac(s0.z * 0.125)));
        float3 st = Y * cr_lab(s0.x, cc, f) * isout + Y * cr_lab(15.0, cc - 6.0, f) * isout;
        float3 sa = W * cr_lab(33.0, cc, f) + Y * cr_lab(s2.z, cc - 10.0, f) + W * cr_lab(14.0, cc - 16.0, f);
        float3 sb = Y * cr_lab(s2.z, cc, f) + W * cr_lab(38.0, cc - 6.0, f);
        o += lerp(lerp(sb, sa, clr), st, isout) * step(s2.z, 3.5);
    }
    if (abs(row - 20.0) < 0.5)
    {
        float nout = s3.z - 4.0 * floor(s3.z / 4.0);
        float p = floor((cc - 5.0) / 11.0);
        float pc = cc - 5.0 - p * 11.0;
        float ok = step(0.0, p) * step(p, nout - 0.5);
        o += (C * cr_lab(34.0 + p, pc, f) + W * cr_lab(cr_outat(s3, p), pc - 4.0, f)) * ok;
    }
    return o;
}
""",
    # P402 2/2: the result of the game in row gy, whose last step is k
    "cr_bigres": """float3 cr_result(float2 px, float gy, float k, float num)
{
    float row = floor(px.y / 10.0);
    float cc = floor(px.x / 6.0);
    float2 f = float2(frac(px.x / 6.0), frac(px.y / 10.0));
    float3 W = float3(1.0, 1.0, 1.0);
    float3 o = cr_page(1.0, px);
    float4 s3 = cr_t(float2(k * 4.0 + 3.0, gy));
    o += W * cr_num(num, cc, 36.0, 38.0, 1.0, f) * step(abs(row - 3.0), 0.5);
    float p = floor((row - 6.0) / 3.0);
    float pr = row - 6.0 - p * 3.0;
    if (p > -0.5 && p < 3.5 && pr < 1.5)
    {
        float2 f2 = float2(f.x, (px.y - (6.0 + p * 3.0) * 10.0) / 20.0);
        float o1 = cr_outat(s3, 0.0);
        float o2 = cr_outat(s3, 1.0);
        float o3 = cr_outat(s3, 2.0);
        float who = lerp(lerp(o1, o2, step(0.5, p)), lerp(o3, 6.0 - o1 - o2 - o3, step(2.5, p)), step(1.5, p));
        float3 pc = lerp(lerp(float3(1.0, 1.0, 0.0), float3(0.0, 1.0, 1.0), step(0.5, p)), lerp(W, float3(1.0, 0.0, 0.0), step(2.5, p)), step(1.5, p));
        o += W * cr_lab(34.0 + p, cc - 1.0, f2) + W * cr_lab(who, cc - 6.0, f2) + pc * cr_lab(16.0 + p, cc - 17.0, f2);
    }
    float last = 6.0 - cr_outat(s3, 0.0) - cr_outat(s3, 1.0) - cr_outat(s3, 2.0);
    o += W * cr_num(cr_count(s3, last), cc, 31.0, 32.0, 0.0, f) * step(abs(row - 19.0), 0.5);
    o += W * cr_num(k + 1.0, cc, 31.0, 33.0, 0.0, f) * step(abs(row - 20.0), 0.5);
    return o;
}
""",
}
NEED_DEPS = {"cr_bigplay": ["cr_bigtwo"], "cr_bigres": ["cr_bigtwo"]}

NEEDS.update({
    # the real decks (cards.py): bc_card(p, idx), the mid-1800s English courts, aces, Joker and back; bc_cardd its outline
    "cr_deck": H_CARDS,
    # bc_courts.png (photo_tools/cardroom_cut.swift; 4 x 2 cells of 512 x 1024): 0 King of Nooses, 1 Queen of Nooses,
    # 2 Knave of Tethers, 3 Knave of Horns (the Cloisters cards, oval, black round them), 4 Roy de Coupes, 5 Reine
    # d'Espees, 6 Valet de Coupes, 7 Roy de Bastons (Jean Dodal, the captions cut off). cr_court(p, k): p in card
    # heights, centred (the card is cr_courtw(k) wide), black outside
    "cr_courts": """sampler sampler_fw_bc_courts;
float cr_courtw(float k)
{
    return lerp(0.514, 0.577, step(3.5, k));
}
float3 cr_court(float2 p, float k)
{
    float w = cr_courtw(k);
    float2 q = float2(p.x / w, p.y) + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.003, 0.002), float2(0.997, 0.998));
    float row = floor(k / 4.0 + 0.001);
    return tex2D(sampler_fw_bc_courts, float2((k - row * 4.0 + q.x) * 0.25, (row + q.y) * 0.5)).xyz * inb;
}
""",
    # bc_cardroom.png (2048 x 2048): pip cards 0-15 (hearts, diamonds, clubs, spades; ace, 2, 3, 4 of each) in cells of
    # 256 x 384 from the top; the hands lifted from La Tour's Cheat (0 the cheat's hand with the ace of diamonds, 1 the
    # young man's hands holding his cards) at 512 x 512 from y 768; four double-headed hearts courts (0 jack, 1 knight,
    # 2 queen, 3 king) at 256 x 512 from x 1024, y 768; sixteen Victorian card backs at 256 x 384 from y 1280.
    # Each takes p in its own height, centred; the card is cr_*w wide
    "cr_room": """sampler sampler_fw_bc_cardroom;
float3 cr_cell(float2 p, float w, float2 xy, float2 wh)
{
    float2 q = float2(p.x / w, p.y) + float2(0.5, 0.5);
    float inb = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    q = clamp(q, float2(0.004, 0.003), float2(0.996, 0.997));
    return tex2D(sampler_fw_bc_cardroom, (xy + q * wh) / 2048.0).xyz * inb;
}
float3 cr_pip(float2 p, float k)
{
    float row = floor(k / 8.0 + 0.001);
    return cr_cell(p, 0.50, float2((k - row * 8.0) * 256.0, row * 384.0), float2(256.0, 384.0));
}
float3 cr_back(float2 p, float k)
{
    float row = floor(k / 8.0 + 0.001);
    return cr_cell(p, 0.69, float2((k - row * 8.0) * 256.0, 1280.0 + row * 384.0), float2(256.0, 384.0));
}
float3 cr_hand(float2 p, float k)
{
    return cr_cell(p, lerp(1.15, 0.94, k), float2(k * 512.0, 768.0), float2(512.0, 512.0));
}
float3 cr_dh(float2 p, float k)
{
    return cr_cell(p, 0.54, float2(1024.0 + k * 256.0, 768.0), float2(256.0, 512.0));
}
""",
    # the cards under a low light: the paper taken down to `paper`, colours deepened, and (inv) the dark ink lines
    # turned pale, so the old woodcut lines draw in bone on the dark
    "cr_dark": """float3 cr_dark(float3 t, float3 paper, float inv)
{
    float mx = max(t.x, max(t.y, t.z));
    float mn = min(t.x, min(t.y, t.z));
    float sat = (mx - mn) / max(mx, 0.001);
    float l = dot(t, float3(0.3, 0.55, 0.15));
    float wp = smoothstep(0.52, 0.76, l) * (1.0 - smoothstep(0.14, 0.32, sat));
    float wl = smoothstep(0.34, 0.12, l) * (1.0 - smoothstep(0.30, 0.55, sat)) * step(0.02, mx);
    float3 o = lerp(t * t * 0.95, paper, wp);
    return lerp(o, float3(0.80, 0.74, 0.62) * (0.55 + 0.45 * smoothstep(0.12, 0.0, l)), wl * inv);
}
float cr_rbox(float2 p, float2 b, float r)
{
    float2 d = abs(p) - b + float2(r, r);
    return length(max(d, float2(0.0, 0.0))) + min(max(d.x, d.y), 0.0) - r;
}
float cr_barn()
{
    return floor((bt_beats - bt_barpos) * 0.25 + 0.5);
}
""",
})
NEED_DEPS.update({"cr_deck": [], "cr_dark": []})

SOURCES = {}


def src(key, label, about, origin, needs, code):
    SOURCES[key] = dict(label=label, about=about, origin=origin, needs=needs, code=_indent(code))


# ================================================================= bigtwo
# One step of the game a beat (the beat clock; the kicks without it). The games are laid end to end in a loop, each
# taking its plays plus at least 24 beats of the result page, rounded up to 4 bars; where this visit comes in is set by
# its seed, so every visit is a different game. The seat that just played lights yellow (its name blue for a moment),
# the one to play next has the marker.
src("bigtwo", "Big Two", "P402: a game of Big Two played out one play a beat, then the result: PRESIDENT, SECRETARY, a dash, SCUM",
    "new: bigtwo.py plays the games (real rules), make_bigtwo.swift draws the page",
    ["cr_bigtwo", "cr_bigplay", "cr_bigres", "mx_beat", "mx_since"], """float2 bpx = cr_scr(c, 0.8, 0.04);
float btot = cr_st(255.0);
float bb = floor(mx_beat()) + floor(q12 * 9973.0);
bb = bb - btot * floor(bb / btot);
float blo = 0.0;
float bhi = 160.0;
for (int i = 0; i < 8; i++)
{
    float bmid = floor((blo + bhi) * 0.5);
    float bok = step(cr_st(bmid), bb);
    blo = lerp(blo, bmid, bok);
    bhi = lerp(bmid, bhi, bok);
}
float bgy = 352.0 + blo;
float4 bhd = cr_t(float2(508.0, bgy));
float bk = bb - cr_st(blo);
float bsince = bt_lock > 0.0 ? frac(bt_beats) * 60.0 / max(bt_bpm, 60.0) : mx_since_kick();
float3 bo = float3(0.0, 0.0, 0.0);
if (bk < bhd.x)
{
    bo = cr_play(bpx, bgy, bk, bhd.y, bsince);
}
else
{
    bo = cr_result(bpx, bgy, bhd.x - 1.0, bhd.y);
}
s = cr_crt(cr_hd(bo, bpx, 402.0), bpx) * 0.9;
""")


# ================================================================= courts
# The court big in the middle as an exquisite corpse: its top, middle and bottom thirds each from one of twelve courts
# (eight from bc_courts, the four double-headed hearts courts), each third at its own card's width. Every bar one third
# is spun on to a new court like a fruit machine reel, the three in turn, so every three bars it is somebody else. The
# paper is taken down to near black and the ink lines turned pale; the colours stay the colours the stencils left. Two
# more courts stand dim at the sides, turning slowly so their old backs come round. Kick: the card breathes. Snare: one
# third slips sideways for a moment. Hats: glints in the gold. Drop: for four flashes it is double-headed (the top half
# turned round into the bottom, as the 19th-century cards did and these never were).
src("courts", "Court cards", "a court card cut from three old courts at once, one third spun on like a reel each bar; double-headed on the drop",
    "new: the Cloisters cards (Flanders, about 1475-80), Jean Dodal's tarot (Lyon, about 1701), a 19th-century double-headed set",
    ["cr_courts", "cr_room", "cr_dark", "hash", "mx_dropwin"], """float cbn = cr_barn() + floor(q12 * 60.0);
float cH = 0.52 * (1.0 + 0.012 * q1);
float2 cp = c / cH;
float cdh = mx_dropwin(4.0) * step(0.5, q24);
cp = lerp(cp, cp * (1.0 - 2.0 * step(0.0, cp.y)), cdh);
float cj = clamp(floor((cp.y + 0.5) * 3.0), 0.0, 2.0);
float cturn = floor((cbn + 2.0 - cj) / 3.0);
float ck = floor(bc_hash(float2(cturn * 1.7 + cj * 5.3, 2.9)) * 11.999);
float cmod = cbn + 2.0 - cj - 3.0 * floor((cbn + 2.0 - cj) / 3.0 + 0.001);
float cspin = step(cmod, 0.5) * (1.0 - smoothstep(0.0, 0.9, bt_barpos));
float cyo = cspin * cspin * 2.3;
float cy = cp.y - cyo;
float cyw = (cj - 1.0) / 3.0 + (frac((cy + 0.5) * 3.0) - 0.5) / 3.0;
float cm = floor((cy + 0.5) * 3.0);
float ckk = lerp(floor(bc_hash(float2(cm + cturn, 7.7)) * 11.999), ck, step(abs(cm - cj), 0.5));
float cslip = step(abs(cj - floor(q27 * 2.999)), 0.5) * q19 * 0.05;
float2 cq = float2(cp.x - cslip, cyw);
float3 ct = ckk < 7.5 ? cr_court(cq, ckk) : cr_dh(cq, ckk - 8.0);
ct *= 1.0 - 0.55 * cspin;
float cw = ckk < 7.5 ? cr_courtw(ckk) : 0.54;
float cin = step(abs(cq.x), cw * 0.5) * step(abs(cp.y), 0.5);
float3 co = cr_dark(ct, float3(0.035, 0.025, 0.02), 0.85) * cin;
co += float3(0.12, 0.10, 0.07) * smoothstep(0.004, 0.0, abs(cp.y - (cj - 1.0) / 3.0 + 0.1667)) * step(0.5, cj) * cin;
float cgl = step(0.75, dot(ct, float3(0.5, 0.45, -0.2))) * step(0.9, bc_hash(floor(cq * 90.0) + float2(q28, 1.0))) * q21;
co += float3(1.0, 0.85, 0.5) * cgl * 0.5 * cin;
float cside = sign(c.x + 0.0001);
float csa = cos(q11 * 0.21 + cside * 1.3);
float2 csp = (c - float2(cside * 0.36, 0.03)) / 0.34;
csp.x /= max(abs(csa), 0.05);
float csk = floor(bc_hash(float2(floor(cbn / 4.0) + cside * 3.0, 4.4)) * 7.999);
float3 cst = csa > 0.0 ? cr_court(csp, csk) : cr_back(csp, floor(q12 * 15.99));
float3 cso = cr_dark(cst, float3(0.02, 0.015, 0.012), 0.6) * 0.30 * step(0.06, abs(csa));
float3 cfl = float3(0.012, 0.008, 0.012) * (1.0 - 1.2 * dot(c, c));
s = max(cfl, max(co, cso * (1.0 - step(0.01, cin))));
""")

# ================================================================= lady
# Find the Lady, on a round of one phrase (bar 2 of one phrase to bar 2 of the next, so the turn lands on bar 1, which
# the app puts on each drop). Bar 2: the cards are shown face up, the queen among them, and turned down. Bars 3-14: the
# hustle, thirty swaps, slow at first and faster through the phrase, one card lifted over the other, the dealer's hands
# following. Bars 15-16: still. Bar 1: the punter's card is turned: the queen, or (more often) not, and the cheat's hand
# slides in with his ace; then her card is turned too. One round in four has five cards; one in four the lady is a hole
# in the card, a rim of light round black, so the back style "window" shows the back through her.
src("lady", "Find the Lady", "three old cards hustled faster through the phrase under La Tour's hands; the queen turned on the drop, or the cheat's ace",
    "new: the mid-1800s English deck (bc_cards), Victorian card backs, the hands from Georges de La Tour's The Cheat with the Ace of Diamonds",
    ["cr_deck", "cr_room", "cr_dark", "hash", "rot"], """float lq = bt_phrasepos - 1.0;
lq = lq - 16.0 * floor(lq / 16.0);
float lstart = floor((bt_beats - lq * 4.0) * 0.25 + 0.5);
float lsd = bc_hash(float2(lstart, 3.7 + q12 * 11.0));
float ln = lerp(3.0, 5.0, step(0.75, lsd));
float lsp = lerp(0.235, 0.165, step(3.5, ln));
float lH = lerp(0.21, 0.165, step(3.5, ln));
float lL = floor(bc_hash(float2(lstart, 9.1)) * ln);
float lwin = step(0.75, bc_hash(float2(lstart, 1.3)));
float lbk = floor(bc_hash(float2(floor(q12 * 50.0), 2.0)) * 10.99);
float lt = (lq - 1.0) * 4.0;
float la = -1.0;
float lb2 = -1.0;
float le = 0.0;
float fj = 0.0;
for (int j = 0; j < 30; j++)
{
    float t0 = 48.0 * pow(fj / 30.0, 0.7);
    float t1 = 48.0 * pow((fj + 1.0) / 30.0, 0.7);
    float dur = max((t1 - t0) * 0.8, 0.35);
    float sa = floor(bc_hash(float2(lstart * 1.3 + fj, 5.5)) * ln);
    float sb = sa + 1.0 + floor(bc_hash(float2(fj, lstart + 2.2)) * (ln - 1.0));
    sb = sb - ln * floor(sb / ln);
    float done = step(t0 + dur, lt);
    float now = step(t0, lt) * (1.0 - done);
    lL += done * (step(abs(lL - sa), 0.5) * (sb - sa) + step(abs(lL - sb), 0.5) * (sa - sb));
    la = lerp(la, sa, now);
    lb2 = lerp(lb2, sb, now);
    le = lerp(le, saturate((lt - t0) / dur), now);
    fj += 1.0;
}
float lpick = lerp(floor(bc_hash(float2(lstart, 6.6)) * ln), lL, step(0.6, bc_hash(float2(lstart, 8.8))));
float lright = step(abs(lpick - lL), 0.5);
float lshow = smoothstep(0.0, 0.12, lq) * (1.0 - smoothstep(0.72, 0.9, lq));
float lrev = smoothstep(15.0, 15.15, lq);
float ltrue = smoothstep(15.45, 15.6, lq) * (1.0 - lright);
float lee = smoothstep(0.0, 1.0, le);
float3 lo = float3(0.010, 0.035, 0.020) * (0.6 + 0.8 * smoothstep(0.55, 0.0, length(c - float2(0.0, 0.02))));
lo += float3(0.02, 0.03, 0.02) * tex2D(sampler_noise_lq, c * 3.0).x * 0.5;
float lfk = 0.0;
for (int k = 0; k < 5; k++)
{
    float2 lpos = float2((lfk - (ln - 1.0) * 0.5) * lsp, 0.03);
    float isA = step(abs(lfk - la), 0.5);
    float isB = step(abs(lfk - lb2), 0.5);
    float xa = (la - (ln - 1.0) * 0.5) * lsp;
    float xb = (lb2 - (ln - 1.0) * 0.5) * lsp;
    lpos = lerp(lpos, float2(lerp(xa, xb, lee), 0.03 - 0.10 * sin(3.14159 * lee)), isA);
    lpos = lerp(lpos, float2(lerp(xb, xa, lee), 0.03 + 0.04 * sin(3.14159 * lee)), isB);
    float lady = step(abs(lfk - lL), 0.5);
    float up = max(lshow, max(lrev * step(abs(lfk - lpick), 0.5), ltrue * lady));
    float fl = cos(3.14159 * up);
    float2 lp = bc_rot(c - lpos, 0.04 * sin(lfk * 2.1 + lq * 0.7) * (1.0 - lshow)) / (lH * (1.0 + 0.10 * (isA + isB) * sin(3.14159 * lee)));
    lp.x /= max(abs(fl), 0.04);
    float cov = smoothstep(0.012, -0.012, bc_cardd(lp)) * step(lfk, ln - 0.5) * step(0.04, abs(fl));
    float lfc = lerp(lerp(0.0, 11.0, step(0.5, frac(lfk * 0.5))), 2.0, step(1.5, abs(lfk - lL)));
    float3 face = bc_card(lp, lerp(lfc, 5.0, lady)).xyz;
    face = cr_dark(face, float3(0.30, 0.27, 0.22), 0.0) * 0.85;
    float hole = lady * lwin;
    face = lerp(face, float3(0.0, 0.0, 0.0), hole * step(bc_cardd(lp), -0.035));
    face += float3(1.0, 0.85, 0.55) * hole * smoothstep(0.02, 0.0, abs(bc_cardd(lp) + 0.03)) * 0.7;
    float3 bk = cr_dark(cr_back(lp * float2(0.714 / 0.69, 1.0) * 0.98, lbk), float3(0.10, 0.08, 0.07), 0.3) * 0.6;
    float3 card = lerp(bk, face, step(0.0, -fl));
    card *= 1.0 - 0.45 * smoothstep(-0.03, 0.0, bc_cardd(lp));
    float2 lsh = (c - lpos - float2(0.012, 0.018)) / lH;
    lo *= 1.0 - 0.6 * smoothstep(0.03, -0.03, bc_cardd(lsh)) * step(lfk, ln - 0.5);
    lo = lerp(lo, card, cov);
    lfk += 1.0;
}
float lmid = (lerp(la, lb2, 0.5) - (ln - 1.0) * 0.5) * lsp;
float lact = step(0.0, lt) * step(lt, 48.0);
float2 lhp = float2(lerp(0.0, lmid, lact) + 0.02 * sin(q11 * 1.3), 0.25 - 0.03 * lact * sin(3.14159 * lee));
float3 lh = cr_hand((c - lhp) / 0.30, 1.0);
lo = lerp(lo, cr_dark(lh, float3(0.0, 0.0, 0.0), 0.0) * 0.55, step(0.15, max(lh.x, max(lh.y, lh.z))));
float lch = smoothstep(15.0, 15.3, lq) * (1.0 - lright) * (1.0 - smoothstep(15.8, 16.0, lq));
float2 lcp = float2(lerp(0.75, (lpick - (ln - 1.0) * 0.5) * lsp + 0.09, lch), -0.09);
float3 lcc = cr_hand((c - lcp) / 0.26, 0.0);
lo = lerp(lo, lcc * 0.62, step(0.15, max(lcc.x, max(lcc.y, lcc.z))) * step(0.01, lch));
s = lo;
""")

# ================================================================= pips
# A real pip card, big, its count the beat: the ace on beat 1, the two, the three, the four (the four cards of one suit
# from one 19th-century deck), each beat turning it over to the next in a flick; a new suit is dealt in from the side
# on each bar, and the bars before lie about dim on the felt, a few at a time. Kick: the card thumps. Hats: a glint.
src("pips", "Pips count the beat", "a real pip card counting the bar, one pip a beat, a new suit dealt in each bar onto a dim pile",
    "new: a 19th-century pip deck (British Museum 1896,0501.806)",
    ["cr_room", "cr_dark", "hash", "rot"], """float pbn = cr_barn() + floor(q12 * 40.0);
float pbt = clamp(floor(bt_barpos), 0.0, 3.0);
float psu = floor(bc_hash(float2(pbn, 4.1)) * 3.999);
float pdeal = smoothstep(0.0, 0.3, bt_barpos);
float pfl = frac(bt_barpos);
float psq = lerp(1.0, smoothstep(0.0, 0.10, pfl), step(0.5, pbt));
float3 po = float3(0.012, 0.022, 0.016) * (0.7 + 0.6 * smoothstep(0.6, 0.0, length(c)));
float pfm = 1.0;
for (int i = 0; i < 6; i++)
{
    float pb = pbn - pfm;
    float2 pc = float2(bc_hash(float2(pb, 1.1)) - 0.5, bc_hash(float2(pb, 2.2)) - 0.5) * float2(0.70, 0.36);
    float2 pq = bc_rot(c - pc, (bc_hash(float2(pb, 3.3)) - 0.5) * 2.2) / 0.30;
    float pin = step(cr_rbox(pq, float2(0.25, 0.5), 0.04), 0.0);
    float3 pt = cr_dark(cr_pip(pq, floor(bc_hash(float2(pb, 4.1)) * 3.999) * 4.0 + 3.0), float3(0.09, 0.075, 0.06), 1.0);
    po = lerp(po, pt * (0.30 - 0.04 * pfm), pin);
    pfm += 1.0;
}
float2 pctr = lerp(float2(0.62, -0.06), float2(0.0, 0.0), pdeal);
float2 pq0 = bc_rot(c - pctr, lerp(0.9, 0.04 * sin(pbn * 1.7), pdeal)) / (0.50 * (1.0 + 0.02 * q1));
pq0.x /= max(psq, 0.05);
float pin0 = step(cr_rbox(pq0, float2(0.25, 0.5), 0.035), 0.0);
float3 pt0 = cr_dark(cr_pip(pq0, psu * 4.0 + pbt), float3(0.13, 0.11, 0.085), 1.0);
pt0 *= 1.0 - 0.5 * smoothstep(-0.02, 0.0, cr_rbox(pq0, float2(0.25, 0.5), 0.035));
float2 psh = (c - pctr - float2(0.015, 0.02)) / 0.50;
po *= 1.0 - 0.7 * step(cr_rbox(psh, float2(0.25, 0.5), 0.04), 0.0);
po = lerp(po, pt0, pin0);
po += float3(1.0, 0.9, 0.7) * pin0 * step(0.985, bc_hash(floor(pq0 * 70.0) + float2(q28, 0.0))) * q21 * 0.5;
s = po;
""")

# ================================================================= cardbacks
# A wall of Victorian card backs (sixteen designs, 1860s-1890s), dim, in a half-drop like a wallpaper, drifting slowly
# with the bass; each bar one card turns over to show a double-headed court and back again, and on the drop a wave of
# them turns from the middle out. Made for the back layer; it works in front too.
src("cardbacks", "Card backs", "a wall of Victorian card backs drifting by, one turning over to a court each bar, a wave on the drop",
    "new: Victorian card backs (British Museum 1896,0501.985) and Jean Dodal's tarot back",
    ["cr_room", "cr_dark", "hash", "mx_since"], """float bbn = cr_barn();
float2 bg = (c + float2(q4 * 0.02, q11 * 0.006)) / float2(0.135, 0.19);
float bcol = floor(bg.x);
bg.y += frac(bcol * 0.5);
float2 bid = floor(bg);
float2 bf = frac(bg) - float2(0.5, 0.5);
float bh = bc_hash(bid + float2(floor(q12 * 30.0), 0.7));
float bpick = step(abs(bc_hash(bid + float2(bbn, 3.0)) - 0.5), 0.03);
float bturn = bpick * sin(3.14159 * saturate(bt_barpos * 0.5));
float btd = -1.1542 * log(max(q23, 0.000001));
float bwave = step(0.5, q24) * saturate(1.0 - abs(btd * 0.9 - length(bid * float2(0.135, 0.19)) * 4.0) * 1.5);
float bup = max(bturn, bwave);
float bfl = cos(3.14159 * bup);
float2 bq = float2(bf.x * 0.135 / 0.19 / max(abs(bfl), 0.04), bf.y) * 1.08;
float bin = step(cr_rbox(bq, float2(0.345, 0.5), 0.03), 0.0) * step(0.04, abs(bfl));
float3 bt = bfl > 0.0 ? cr_back(bq, floor(bh * 15.99)) : cr_dh(bq * float2(0.54 / 0.69, 1.0), floor(bh * 3.99));
float3 bo = cr_dark(bt, float3(0.06, 0.05, 0.04), 0.3) * (0.42 + 0.12 * bpick);
bo *= 1.0 - 0.5 * smoothstep(-0.03, 0.0, cr_rbox(bq, float2(0.345, 0.5), 0.03));
s = lerp(float3(0.01, 0.008, 0.01), bo, bin);
""")

# ================================================================= housecards
# A house of cards built one card a bar since the last bar 1 (the app puts bar 1 on each drop): three tents and two
# cards across them, two tents and one across, one tent, then on bar 16 the queen stands on top. The newest card slides
# into place over its first beat. On the drop the house falls: every card tumbles to the felt and lies there while the
# next one starts. Kick: the house trembles a little. Snare: the top card rocks. Lamp light from above.
NEEDS["cr_house"] = """float4 cr_hcard(float i)
{
    float lv = step(5.5, i) + step(7.5, i) + step(11.5, i) + step(12.5, i) + step(14.5, i);
    float x = 0.0;
    float y = 0.0;
    float a = 0.0;
    float flt = 0.0;
    float t0 = step(i, 5.5);
    float ti = floor(i * 0.5);
    float sd = (frac(i * 0.5) * 2.0) * 2.0 - 1.0;
    x = lerp(x, (ti - 1.0) * 0.10 + sd * 0.019, t0);
    y = lerp(y, 0.13, t0);
    a = lerp(a, -sd * 0.36, t0);
    float f0 = step(5.5, i) * step(i, 7.5);
    x = lerp(x, (i - 6.5) * 0.10, f0);
    y = lerp(y, 0.081, f0);
    a = lerp(a, 1.5708, f0);
    flt = max(flt, f0);
    float t1 = step(7.5, i) * step(i, 11.5);
    float ti1 = floor((i - 8.0) * 0.5);
    float sd1 = frac((i - 8.0) * 0.5) * 4.0 - 1.0;
    x = lerp(x, (ti1 - 0.5) * 0.10 + sd1 * 0.019, t1);
    y = lerp(y, 0.032, t1);
    a = lerp(a, -sd1 * 0.36, t1);
    float f1 = step(11.5, i) * step(i, 12.5);
    y = lerp(y, -0.017, f1);
    a = lerp(a, 1.5708, f1);
    flt = max(flt, f1);
    float t2 = step(12.5, i) * step(i, 14.5);
    float sd2 = frac((i - 13.0) * 0.5) * 4.0 - 1.0;
    x = lerp(x, sd2 * 0.019, t2);
    y = lerp(y, -0.066, t2);
    a = lerp(a, -sd2 * 0.36, t2);
    float tq = step(14.5, i);
    y = lerp(y, -0.163, tq);
    return float4(x, y, a, flt + 2.0 * tq);
}
"""
src("housecards", "House of cards", "a house of cards built one card a bar, the queen on top at bar 16; it falls on the drop",
    "new: Victorian card backs and a double-headed queen (bc_cardroom)",
    ["cr_house", "cr_room", "cr_dark", "hash", "rot"], """float hn = clamp(floor(bt_bars) + 1.0, 1.0, 16.0);
float hnew = lerp(1.0, smoothstep(0.0, 0.8, bt_barpos), step(bt_bars, 15.99));
float htd = -1.1542 * log(max(q23, 0.000001));
float hfall = step(0.5, q24) * step(htd, 3.0);
float hbk = floor(bc_hash(float2(floor(q12 * 40.0), 5.0)) * 10.99);
float2 hc0 = (c - float2(0.0, 0.183)) / 1.35 + float2(0.0, 0.183);
float3 ho = float3(0.03, 0.022, 0.016) * smoothstep(0.55, 0.0, length(c - float2(0.0, -0.05)));
ho = lerp(ho, float3(0.03, 0.05, 0.035) * (1.0 - 1.5 * abs(c.x)), step(0.183, c.y));
float hf = 0.0;
for (int i = 0; i < 16; i++)
{
    float4 hc = cr_hcard(hf);
    float shown = max(step(hf, hn - 1.5), step(abs(hf - (hn - 1.0)), 0.5) * step(0.02, hnew));
    shown = lerp(shown, 1.0, hfall);
    float2 hp = hc.xy;
    float ha = hc.z;
    float isnew = step(abs(hf - (hn - 1.0)), 0.5) * (1.0 - hfall);
    hp.y -= (1.0 - hnew) * 0.12 * isnew;
    ha += 0.004 * q1 * sin(hf * 3.1 + q11 * 40.0) + step(14.5, hf) * 0.05 * q19;
    float hr1 = bc_hash(float2(hf, 1.7));
    float hr2 = bc_hash(float2(hf, 2.9));
    float ht = clamp(htd, 0.0, 1.2) * hfall;
    hp += float2((hr1 - 0.5) * 0.5 * ht, 0.9 * ht * ht + 0.05 * ht);
    hp.y = min(hp.y, 0.20 + hr2 * 0.04);
    ha += (hr2 - 0.5) * 9.0 * ht;
    float2 hq = bc_rot(hc0 - hp, -ha) / 0.10;
    hq.x /= lerp(lerp(0.30, 1.0, step(1.5, hc.w)), 0.09, step(abs(hc.w - 1.0), 0.5));
    float hin = step(cr_rbox(hq, float2(0.345, 0.5), 0.04), 0.0) * step(0.5, shown);
    float3 ht3 = hc.w > 1.5 ? cr_dh(hq * float2(0.54 / 0.69, 1.0), 2.0) : cr_back(hq, lerp(hbk, frac(hbk * 0.37 + 0.5) * 10.99, step(5.5, hf) * step(hf, 7.5)));
    float hl = 1.1 + 0.6 * smoothstep(0.2, -0.2, hp.y);
    float3 hcol = cr_dark(ht3, float3(0.07, 0.06, 0.05), 0.4) * hl;
    hcol *= 1.0 - 0.5 * smoothstep(-0.03, 0.0, cr_rbox(hq, float2(0.345, 0.5), 0.04));
    ho = lerp(ho, hcol, hin);
    hf += 1.0;
}
s = ho;
""")


# ================================================================= the hit variants (1 Dec, mixer_hits.py)
# The card room on the drums, the calm ones left as they were. The camera takes the hits (pushed in on the kick, shoved
# on the snare, a lurch on the drop) and:
#   bigtwo_hit      a play slapped down on every kick (not every beat), and on the drop the game is over: the result
#                   page (PRESIDENT, SECRETARY, a dash, SCUM) lands for six seconds
#   courts_hit      the court slapped at you on the kick, a third knocked sideways on the snare, all three reels spun on
#                   the drop
#   pips_hit        the pip card slapped down on every kick (lifted, its shadow thrown, then flat), and on the drop the
#                   pile goes up in the air, 52 pickup, drifting back over four seconds
#   cardbacks_hit   a wave of cards turning over from somewhere new on every snare as well as on the drop
#   housecards_hit  the house shaking on the kick, every card rocking on the snare; it falls on the drop
import mixer_hits
NEEDS.update(mixer_hits.NEEDS)
NEED_DEPS.update(mixer_hits.NEED_DEPS)
_D = "-1.154 * log(max(q23, 0.0001))"

mixer_hits.hit(SOURCES, "bigtwo", "Big Two on the drums: a play slapped down on every kick, and the result page landing on the drop",
               needs=["mx_kicks"], swaps=[
                   ("float bb = floor(mx_beat()) + floor(q12 * 9973.0);", "float bb = q2 + floor(q12 * 9973.0);"),
                   ("float bsince = bt_lock > 0.0 ? frac(bt_beats) * 60.0 / max(bt_bpm, 60.0) : mx_since_kick();",
                    "float bsince = mx_since_kick();\nfloat bdw = step(0.5, q24) * step(%s, 6.0);" % _D),
                   ("if (bk < bhd.x)", "if (bk < bhd.x && bdw < 0.5)"),
               ])

mixer_hits.hit(SOURCES, "courts", "the court cards on the drums: slapped at you on the kick, a third knocked sideways on the snare, every reel spun on the drop",
               swaps=[
                   ("float cH = 0.52 * (1.0 + 0.012 * q1);", "float cH = 0.52 * (1.0 + 0.09 * q1);"),
                   ("* q19 * 0.05;", "* q19 * 0.20;"),
                   ("float cspin = step(cmod, 0.5) * (1.0 - smoothstep(0.0, 0.9, bt_barpos));",
                    "float cspin = max(step(cmod, 0.5) * (1.0 - smoothstep(0.0, 0.9, bt_barpos)), step(0.5, q24) * (1.0 - smoothstep(0.0, 1.2, %s)));" % _D),
               ])

mixer_hits.hit(SOURCES, "pips", "the pips on the drums: the card slapped down on every kick, the pile thrown in the air on the drop",
               swaps=[
                   ("/ (0.50 * (1.0 + 0.02 * q1));", "/ (0.50 * (1.0 + 0.22 * q1));"),
                   ("float2 psh = (c - pctr - float2(0.015, 0.02)) / 0.50;",
                    "float2 psh = (c - pctr - float2(0.015, 0.02) * (1.0 + 4.0 * q1)) / (0.50 * (1.0 + 0.22 * q1));"),
                   ("float pfm = 1.0;",
                    "float pfm = 1.0;\nfloat pdt = %s;\nfloat pfly = step(0.5, q24) * smoothstep(0.0, 0.7, pdt) * (1.0 - smoothstep(2.5, 4.0, pdt));" % _D),
                   ("* float2(0.70, 0.36);", "* float2(0.70, 0.36) * (1.0 + 2.4 * pfly);"),
                   ("(bc_hash(float2(pb, 3.3)) - 0.5) * 2.2)", "(bc_hash(float2(pb, 3.3)) - 0.5) * (2.2 + 9.0 * pfly))"),
               ])

mixer_hits.hit(SOURCES, "cardbacks", "the card backs on the drums: a wave turning over from somewhere new on every snare, and the big one on the drop",
               swaps=[
                   ("float bup = max(bturn, bwave);",
                    "float bss = mx_since_snare();\nfloat2 bso = float2(q27 - 0.5, bc_hash(float2(q27, 1.7)) - 0.5) * float2(0.8, 0.5);\n"
                    "float bsw = step(0.5, q20) * step(bss, 0.9) * saturate(1.0 - abs(bss * 1.6 - length(bid * float2(0.135, 0.19) - bso) * 4.0) * 1.5);\n"
                    "float bup = max(max(bturn, bwave), bsw);"),
               ])

mixer_hits.hit(SOURCES, "housecards", "the house of cards on the drums: shaking on the kick, every card rocking on the snare, falling on the drop",
               swaps=[
                   ("ha += 0.004 * q1 * sin(hf * 3.1 + q11 * 40.0) + step(14.5, hf) * 0.05 * q19;",
                    "ha += 0.022 * q1 * sin(hf * 3.1 + q11 * 40.0) + step(14.5, hf) * 0.22 * q19 + 0.06 * q19 * sin(hf * 2.3 + q27 * 6.0);"),
               ])
