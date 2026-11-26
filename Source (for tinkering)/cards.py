"""Bog Couture: the deck of cards (the party's theme, 26 Nov 2026). Shared HLSL for the presets that deal cards.

bc_cards.png (4 x 4 cells of 512 px, RGBA, made by make_cards.swift from public-domain scans, see ARTWORK
SOURCES.txt) holds real playing cards, each 357 x 500 px centred in its cell:
     0 K spades    1 K hearts    2 K diamonds    3 K clubs
     4 Q spades    5 Q hearts    6 Q diamonds    7 Q clubs
     8 J spades    9 J hearts   10 J diamonds   11 J clubs
    12 A spades   13 A hearts   14 Joker        15 the back (bc_card prints it red, with a bone pattern and border)
The courts and the A of hearts are one hand-coloured English-pattern deck (British Museum 1868,0711.475-526, four scans
of sheets, one per suit); the A of spades is De La Rue's "Duty One Shilling" (BM 1896,0501.972); the Joker a dancing
jester from a Russian Atlas deck of about 1920. How it was made (scans fetched with photo_tools/get.py):
    make_cards cut <sheet> <card.png> x0 y0 x1 y1     for each card (rough box in the scan, pixels)
    CARD_MONO=1 CARD_LEVELS="80 215" make_cards cut ...   for the faded A of spades
    make_cards atlas bc_cards.png <16 cards in the order above, the back as "back.png#mirror">
bc_sdf_cards.png (make_sdf.swift cards) holds the suits as distance fields: 0 spade, 1 heart, 2 diamond, 3 club,
4 a blank card, 5-8 the letters A K Q J.

In card-local coordinates the card is 1.0 tall and 0.714 wide, centred on 0, y down like the screen."""

CARD_W = 0.714

H_CARDS = """sampler sampler_fw_bc_cards;
float4 bc_card(float2 p, float idx)
{
    float2 q = p * 0.9766 + float2(0.5, 0.5);
    float inb = step(abs(p.x), 0.357) * step(abs(p.y), 0.5);
    q = clamp(q, float2(0.004, 0.004), float2(0.996, 0.996));
    float row = floor(idx / 4.0 + 0.001);
    float col = idx - row * 4.0;
    float4 t = tex2D(sampler_fw_bc_cards, float2((col + q.x) * 0.25, (row + q.y) * 0.25));
    float rim = max(step(0.305, abs(p.x)), step(0.452, abs(p.y)));
    float3 bk = lerp(float3(0.93, 0.88, 0.78), float3(0.62, 0.05, 0.09), smoothstep(0.76, 0.90, t.y / max(t.x, 0.01)) * (1.0 - rim));
    t.xyz = lerp(t.xyz, bk, step(14.5, idx));
    return t * inb;
}
float bc_cardd(float2 p)
{
    float2 d = abs(p) - float2(0.307, 0.45);
    return length(max(d, float2(0.0, 0.0))) + min(max(d.x, d.y), 0.0) - 0.05;
}
"""

# A card's own colours mapped onto a preset's inks, like a screenprint: the red ink, the blue, the yellow, the
# black line and the paper each go to an ink of the preset's choosing. rgb is the card's colour from bc_card.
H_CARDINK = """float3 bc_cardink(float3 t, float3 inkR, float3 inkB, float3 inkY, float3 line, float3 paper)
{
    float mx = max(t.x, max(t.y, t.z));
    float mn = min(t.x, min(t.y, t.z));
    float sat = (mx - mn) / max(mx, 0.001);
    float red = saturate((t.x - max(t.y, t.z)) * 4.0 - 0.3) * step(t.z, t.x);
    float blu = saturate((t.z - t.x) * 5.0 - 0.2);
    float yel = saturate((min(t.x, t.y) - t.z) * 4.0 - 0.6) * step(0.35, t.y);
    float3 col = lerp(line, paper, smoothstep(0.30, 0.62, mx * (1.0 - 0.6 * sat)));
    col = lerp(col, inkR, red);
    col = lerp(col, inkB, blu);
    col = lerp(col, inkY, yel);
    return col;
}
"""

# 52 pickup, for the drop. td = seconds since the drop, worked out from q23 (the drop envelope halves every 0.8 s):
# td = -1.1542 * log(q23). For td < 3.3 the slogans are gone and 24 cards are flying: they start where the words
# were (a 6 x 4 grid over the box ctr +- ext), burst out tumbling under gravity, then from 1.45 s are dealt back
# one by one, face up, onto the grid; from 2.7 s they dissolve back into the words. swirl > 0 bends the flight
# through the noise field (the murmuration). Returns the card colour and coverage; bc_pickvis(td) is how much of
# the words to hide.
H_PICKUP = """float bc_pickvis(float td)
{
    return step(td, 3.3) * smoothstep(3.25, 2.70, td);
}
float4 bc_pickup(float2 c, float td, float seed, float2 ctr, float2 ext, float H, float swirl)
{
    float4 acc = float4(0.0, 0.0, 0.0, 0.0);
    float vis = bc_pickvis(td);
    float grow = lerp(0.55, 1.0, smoothstep(0.0, 0.22, td));
    float fi = 0.0;
    for (int i = 0; i < 24; i++)
    {
        float gx = fi - 6.0 * floor(fi / 6.0);
        float gy = floor(fi / 6.0);
        float2 home = ctr + (float2((gx + 0.5) / 6.0, (gy + 0.5) / 4.0) - float2(0.5, 0.5)) * ext * 2.0;
        float h1 = bc_hash(float2(fi, seed));
        float h2 = bc_hash(float2(seed + 3.1, fi + 7.0));
        float h3 = bc_hash(float2(fi * 1.7 + 3.0, seed * 1.3 + 0.5));
        float2 dir = home - ctr + (float2(h1, h2) - float2(0.5, 0.5)) * 0.25;
        dir = dir / max(length(dir), 0.001);
        float tb = min(td, 1.8);
        float2 pb = home + (dir * (0.30 + 0.50 * h3) + float2(0.0, -0.30)) * tb + float2(0.0, 0.42) * tb * tb;
        pb += (tex2D(sampler_noise_lq, float2(h1, h2) + tb * 0.08).xy - float2(0.5, 0.5)) * swirl * tb;
        float tland = 1.45 + fi * 0.045;
        float e = smoothstep(tland - 0.38, tland, td);
        float2 pos = lerp(pb, home, e);
        float rang = (h1 - 0.5) * 10.0 * tb * (1.0 - e);
        float flip = cos((1.0 + 2.0 * h2) * 6.2832 * tb * (1.0 - e));
        float2 q = bc_rot(c - pos, -rang) / (H * grow);
        q.x = q.x / max(abs(flip), 0.08);
        float4 t = bc_card(q, lerp(floor(h3 * 13.99), 15.0, step(flip, 0.0)));
        float cov = smoothstep(0.012, -0.012, bc_cardd(q));
        acc = lerp(acc, float4(t.xyz, 1.0), cov);
        fi += 1.0;
    }
    return acc * vis;
}
"""
