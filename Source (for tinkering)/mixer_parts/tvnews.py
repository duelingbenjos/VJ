"""The six o'clock news, 1990s style (30 Nov 2026, Benji: the teletext's deadpan Kilkenny news as a period TV news
graphic). No broadcaster's logo, name or idents: the channel is the pack's own KILKENNY ONE.

    tvnews (POST)   the news graphics over whatever source is playing, which stays visible round them

1 Dec 2026, Benji: "the news needs to be an overlay". It is a post only now. The source (a dark blue studio with Ireland
in the box over the shoulder, and so also a BACK) is gone: under the graphics it only hid the picture, and its one idea,
the box over the newsreader's shoulder, is in the overlay now, showing a picture of the story instead of the map.

The graphics: a bevelled headline strap across the lower third with a red NEWS block, the location caption above it,
the channel, date and a running clock (it is always a few minutes after six) in a box top right, a ticker along the
bottom, and top left the box with the story's picture (bc_tvnews.png's bottom strip: 96 x 72 stills cut from
photographs, tvnews_cells/; the Inistioge bridge, Castlecomer strung with lights, the GO board, the Carnegie library,
the coach, the teams marching, the dug-up roundabout, the castle off the Parade). All of it is drawn on a 480-wide grid of square pixels with scanlines, and the lettering is bc_tvnews.png
(make_tvnews.swift: Helvetica Bold, no antialiasing, set at the size it is shown), so it looks like the character
generators of the time. The stories are the teletext's: every headline is a real one from County Kilkenny (TELETEXT
NEWS SOURCES.txt) except BUS ROUTE 4 REINSTATED, the one invented item, at Benji's request.

A new story every ten seconds and on each drop; its strap wipes in from the left over half a second and the caption
follows. THE FLASH RULE: the strap, ticker and boxes are dark navy, grey and red over about 15% of the screen, the
lettering small; nothing follows the kick, snare or hats, and the wipe is a slide, not a cut. The picture box is
about 7% of the screen, its stills dimmed to 80%, and it wipes open with the strap.
"""
from mixer import _indent

TICKER_PX = 2860        # make_tvnews.swift prints it: the ticker's length in pixels
NSTORY = 8

NEEDS = {
    "tvn": """sampler sampler_pc_bc_tvnews;
float tvn_tx(float2 t)
{
    float inb = step(0.0, t.x) * step(t.x, 1023.0) * step(0.0, t.y) * step(t.y, 383.0);
    return step(0.5, tex2D(sampler_pc_bc_tvnews, (floor(t) + float2(0.5, 0.5)) / float2(1024.0, 512.0)).x) * inb;
}
float2 tvn_box(float2 g, float4 r)
{
    float inb = step(r.x, g.x) * step(g.x, r.z) * step(r.y, g.y) * step(g.y, r.w);
    float hi = saturate(step(g.y, r.y + 1.0) + step(g.x, r.x + 1.0));
    float lo = saturate(step(r.w - 1.0, g.y) + step(r.z - 1.0, g.x));
    return float2(inb, hi - lo);
}
float tvn_digit(float2 g, float x0, float ch, float y0)
{
    float dx = g.x - x0;
    return tvn_tx(float2(ch * 8.0 + dx, 256.0 + g.y - y0)) * step(0.0, dx) * step(dx, 7.0);
}
float4 tvn_gfx(float2 p, float story, float age, float tick, float ts)
{
    float2 g = floor((p + float2(0.5, 0.28125)) * 480.0);
    float3 o = float3(0.0, 0.0, 0.0);
    float m = 0.0;
    float2 tb = tvn_box(g, float4(-1.0, 251.0, 481.0, 266.0));
    o = lerp(o, float3(0.03, 0.04, 0.10) + float3(0.08, 0.08, 0.12) * tb.y, tb.x);
    m = max(m, tb.x * 0.9);
    float tk = g.x + floor(tick);
    tk = tk - 2860.0 * floor(tk / 2860.0);
    float trow = floor(tk / 1024.0);
    float tt = tvn_tx(float2(tk - trow * 1024.0, (20.0 + trow) * 16.0 + g.y - 251.0)) * tb.x;
    o = lerp(o, float3(0.92, 0.78, 0.22), tt);
    float reach = 24.0 + 432.0 * saturate(age / 0.5);
    float2 sb = tvn_box(g, float4(24.0, 214.0, 456.0, 237.0));
    float sinn = sb.x * step(g.x, reach);
    float3 sc = lerp(float3(0.05, 0.12, 0.42), float3(0.01, 0.04, 0.20), (g.y - 214.0) / 23.0) + float3(0.22, 0.22, 0.26) * sb.y;
    o = lerp(o, sc, sinn);
    m = max(m, sinn * 0.92);
    float2 nb = tvn_box(g, float4(24.0, 214.0, 78.0, 237.0));
    o = lerp(o, float3(0.62, 0.04, 0.05) + float3(0.25, 0.12, 0.12) * nb.y, nb.x * sinn);
    float nt = tvn_tx(float2(g.x - 35.0, 272.0 + g.y - 218.0)) * step(35.0, g.x) * step(g.x, 75.0);
    float ht = tvn_tx(float2(g.x - 86.0, story * 16.0 + g.y - 218.0)) * step(86.0, g.x) * step(g.x, 452.0);
    o = lerp(o, float3(0.93, 0.93, 0.90), saturate(nt + ht) * sinn * step(218.0, g.y) * step(g.y, 233.0));
    float cap = step(0.7, age) * step(g.x, 24.0 + 190.0 * saturate((age - 0.7) / 0.3));
    float2 lb = tvn_box(g, float4(24.0, 196.0, 214.0, 211.0));
    o = lerp(o, float3(0.10, 0.10, 0.12) + float3(0.12, 0.12, 0.12) * lb.y, lb.x * cap);
    m = max(m, lb.x * cap * 0.88);
    float lt = tvn_tx(float2(g.x - 30.0, (8.0 + story) * 16.0 + g.y - 196.0)) * step(30.0, g.x) * step(g.x, 210.0);
    o = lerp(o, float3(0.95, 0.82, 0.22), lt * lb.x * cap);
    float2 cb = tvn_box(g, float4(362.0, 14.0, 466.0, 61.0));
    o = lerp(o, float3(0.03, 0.08, 0.30) + float3(0.18, 0.18, 0.22) * cb.y, cb.x);
    m = max(m, cb.x * 0.9);
    float ct = tvn_tx(float2(g.x - 369.0, 304.0 + g.y - 15.0)) * step(15.0, g.y) * step(g.y, 30.0);
    ct += tvn_tx(float2(g.x - 369.0, 288.0 + g.y - 29.0)) * step(31.0, g.y) * step(g.y, 44.0);
    float hh = floor(ts / 3600.0);
    float mm = floor(ts / 60.0) - 60.0 * hh;
    float ss = floor(ts) - 60.0 * floor(ts / 60.0);
    hh = hh - 24.0 * floor(hh / 24.0);
    float dg = tvn_digit(g, 369.0, floor(hh / 10.0), 44.0) + tvn_digit(g, 377.0, hh - 10.0 * floor(hh / 10.0), 44.0) + tvn_digit(g, 384.0, 10.0, 44.0);
    dg += tvn_digit(g, 389.0, floor(mm / 10.0), 44.0) + tvn_digit(g, 397.0, mm - 10.0 * floor(mm / 10.0), 44.0) + tvn_digit(g, 404.0, 10.0, 44.0);
    dg += tvn_digit(g, 409.0, floor(ss / 10.0), 44.0) + tvn_digit(g, 417.0, ss - 10.0 * floor(ss / 10.0), 44.0);
    ct += dg * step(45.0, g.y) * step(g.y, 59.0);
    o = lerp(o, float3(0.92, 0.92, 0.92), saturate(ct) * cb.x * step(g.x, 463.0));
    float pon = step(0.25, age) * step(g.x, 22.0 + 100.0 * saturate((age - 0.25) / 0.35));
    float2 pb = tvn_box(g, float4(22.0, 14.0, 121.0, 89.0));
    float2 pp = g - float2(24.0, 16.0);
    float pin = step(0.0, pp.x) * step(pp.x, 95.0) * step(0.0, pp.y) * step(pp.y, 71.0);
    float3 pic = tex2D(sampler_pc_bc_tvnews, (float2(story * 96.0 + pp.x, 384.0 + pp.y) + float2(0.5, 0.5)) / float2(1024.0, 512.0)).xyz;
    o = lerp(o, lerp(float3(0.10, 0.16, 0.36) + float3(0.20, 0.20, 0.24) * pb.y, pic * 0.8, pin), pb.x * pon);
    m = max(m, pb.x * pon * 0.95);
    float scan = 0.84 + 0.16 * step(0.5, g.y - 2.0 * floor(g.y / 2.0));
    return float4(o * scan, m);
}
""",
}

_STORY = """float tvn_k = q11 / 10.0 + q12 * 8.0;
float tvn_st = floor(tvn_k) + q24;
tvn_st = tvn_st - 8.0 * floor(tvn_st / 8.0);
float tvn_age = (tvn_k - floor(tvn_k)) * 10.0;
"""

POSTS = {
    "tvnews": dict(label="six o'clock news", about="1990s TV news over the picture: headline strap, location caption, the story's picture top left, the clock top right, a ticker; a new Kilkenny story every ten seconds and on each drop",
                   origin="the Errortext news, as television", needs=["tvn"], code=_indent(_STORY + """float4 tvn_o = tvn_gfx((uv - float2(0.5, 0.5)) * aspect.xy, tvn_st, tvn_age, q11 * 40.0, 64800.0 + q11);
col = lerp(col, tvn_o.xyz, tvn_o.w);
""")),
}
