# Parts that follow Bog Couture.app's beat clock (bt_*: THE BEAT CLOCK in mixer.py). 28 Nov 2026, with the app's tempo
# and phrase tracking. They only work in our app: elsewhere the bt_ names do not exist.
#
# Nothing here changes the brightness: a mirror flip moves the picture, it does not light it or magnify it, so the
# flash rule is untouched (the bar-1 accent that does flash goes through the capped channel, in LAB_FRAME).

GEOMS = {
    # The picture mirrored left-right on every other bar, and on every beat of the phrase's last bar (the fill), so bar 1
    # of every phrase lands the right way round. With no tempo yet it flips on every other capped flash instead.
    "barflip": dict(label="bar flip", about="mirrored on every other bar, on every beat of the phrase's last bar (the fill); bar 1 the right way round",
                    origin="the app's beat clock", needs=[],
                    code="""    float bfn = bt_bar > 15.5 ? bt_beat + 1.0 : bt_bars;
    float bff = bt_lock > 0.0 ? frac(bfn * 0.5) : frac(floor(q10 * 0.5) * 0.5);
    u.x = lerp(u.x, 1.0 - u.x, step(0.25, bff));
"""),
}
