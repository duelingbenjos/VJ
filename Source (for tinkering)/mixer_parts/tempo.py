# Parts that follow Bog Couture.app's beat clock (bt_*: THE BEAT CLOCK in mixer.py). 28 Nov 2026, with the app's tempo
# and phrase tracking. They only work in our app: elsewhere the bt_ names do not exist.
#
# Nothing here changes the brightness: a mirror flip moves the picture, it does not light it or magnify it, so the
# flash rule is untouched (the bar-1 accent that does flash goes through the capped channel, in LAB_FRAME).

GEOMS = {
    # The picture mirrored left-right on every other bar, and on every beat of the phrase's last bar (the fill), so bar 1
    # of every phrase lands the right way round. With no tempo yet it flips on every other hit instead.
    # 10 Dec 2026 (the tear window, mixer.py SMOOTH ACTION): the bar's flip is a turn now, not a cut: over the bar's
    # first 0.4 of a beat the picture squeezes through its middle column and opens out mirrored. The fill's beat flips
    # stay hard cuts, and only the beats mx_tear_cut() lets through (mixer.TEAR_AMOUNT of them) flip; with no tempo it
    # only flips inside the tear window (on a drop), the same share of the times.
    "barflip": dict(label="bar flip", about="mirrored on every other bar, or every other two bars with calm motion (mixer.MOTION_PUNCH under 0.5) (a quick turn through the middle, not a cut), hard flips on beats of the phrase's last bar (the fill); bar 1 the right way round",
                    origin="the app's beat clock", needs=["mx_tear", "mx_kick"],
                    code="""    float bf_k = step(0.5, mx_punch());
    float bf_bar = lerp(step(0.375, frac(bt_bars * 0.25)), step(0.25, frac(bt_bars * 0.5)), bf_k);
    float bf_pb = lerp(step(0.375, frac((bt_bars - 1.0) * 0.25)), 1.0 - bf_bar, bf_k);
    float bf_v = lerp(bf_pb, bf_bar, smoothstep(0.0, 0.4, bt_barpos));
    bf_v = lerp(bf_v, step(0.25, frac((bt_beat + 1.0) * 0.5)), step(15.5, bt_bar) * mx_tear_cut(floor(bt_beats)));
    float bf_nl = step(0.25, frac(floor(q10 * 0.5) * 0.5)) * mx_tear_cut(floor(q10 * 0.5) + 300.0);
    bf_v = lerp(bf_nl, bf_v, step(0.01, bt_lock));
    u.x = 0.5 + (u.x - 0.5) * (1.0 - 2.0 * bf_v);
"""),
}
