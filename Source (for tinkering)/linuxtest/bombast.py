#!/usr/bin/env python3
"""How much a recording hits: the numbers for the 10 Dec "more action, brighter" round, measured the same way on the
current build, a new version and (for direction only: phone footage of a screen) the Bangface clips.

    bombast.py <video> [--drops 15,45,75,105] [--bpm 170] [--json out.json]
    bombast.py --compare before.json after.json        the change, and the round's targets, side by side

Per frame, from the video's own YUV (scaled to 320x180), on the 0-255 scale ffmpeg's signalstats uses:
    bright      mean luma (YAVG)                       sat        mean chroma distance from grey (SATAVG)
    top10       the 90th-percentile pixel's luma (YHIGH): how bright the brightest tenth of the picture is
    white       share of pixels at luma 200 or more: white-hot area
    contrast    95th minus 5th percentile pixel luma
    shape       height of the biggest bright shape (luma 160 or more, connected), as a share of the screen's height
    flash       mean relative luminance in linear light, % of white (for the flash count, as mactest/flashcount.py)
Then over the take:
    peak top10  mean top10 over the brightest quarter of frames (the beat frames, near enough)
    shape p90   the shape height most hits reach (90th percentile over frames)
    move        mean change between frames 2 apart, and one beat apart (as motion.py), gate-black frames skipped
    drop        for each drop time: the second after it against the 4 s before, for brightness and movement
    floor       the 10 s before each drop (the breakdown, near enough) against the 10 s after, for brightness
    flashes/s   the busiest second's opposing swings of 10% of white, halved (the pack's rule: 2 at most)
"""
import json, subprocess, sys
import numpy as np
from scipy import ndimage

W, H = 320, 180


def probe_fps(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                        "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    a, b = r.split("/") if "/" in r else (r, "1")
    return float(a) / float(b)


def flashes(t, v, th=10.0, skip=2.5):
    """mactest/flashcount.py's count: swings of at least th between turning points, busiest second, halved."""
    pts = [(a, b) for a, b in zip(t, v) if a >= t[0] + skip]
    if len(pts) < 30:
        return 0, 0, []
    swings = []
    ext_v = pts[0][1]; d = 0
    for tt, vv in pts[1:]:
        if d >= 0 and vv > ext_v or d <= 0 and vv < ext_v:
            if d == 0 and abs(vv - ext_v) >= th:
                d = 1 if vv > ext_v else -1
                swings.append(tt)
            if d != 0:
                ext_v = vv
            continue
        if d != 0 and abs(vv - ext_v) >= th:
            d = -d; swings.append(tt); ext_v = vv
    worst = j = 0
    for i in range(len(swings)):
        while swings[i] - swings[j] >= 1.0:
            j += 1
        worst = max(worst, i - j + 1)
    return worst // 2, len(swings), swings


def measure(path, drops, bpm):
    fps = probe_fps(path)
    p = subprocess.Popen(["nice", "-n", "19", "ffmpeg", "-v", "error", "-threads", "2", "-i", path,
                          "-vf", f"scale={W}:{H},format=yuv444p", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    n = W * H
    beat = max(1, int(round(fps * 60.0 / bpm)))
    ring = []                                   # the last `beat`+1 small grey frames, for the movement
    rows = []                                   # per frame: bright, top10, white, contrast, shape, sat, flash, m2, mb, lit
    while True:
        buf = p.stdout.read(3 * n)
        if len(buf) < 3 * n:
            break
        f = np.frombuffer(buf, np.uint8).reshape(3, H, W).astype(np.float32)
        y, u, v = f[0], f[1] - 128.0, f[2] - 128.0
        q5, q90, q95 = np.percentile(y, (5, 90, 95))
        lab, k = ndimage.label(y >= 160)
        shape = 0.0
        if k:
            sl = ndimage.find_objects(lab)
            sizes = ndimage.sum_labels(np.ones_like(y), lab, index=np.arange(1, k + 1))
            big = sl[int(np.argmax(sizes))]
            shape = (big[0].stop - big[0].start) / H
        # BT.601 limited range back to RGB, then linear light, for the flash count
        yy = (y - 16.0) * (255.0 / 219.0)
        r = np.clip(yy + 1.596 * v * (255.0 / 224.0), 0, 255) / 255.0
        g = np.clip(yy - 0.392 * u * (255.0 / 224.0) - 0.813 * v * (255.0 / 224.0), 0, 255) / 255.0
        b = np.clip(yy + 2.017 * u * (255.0 / 224.0), 0, 255) / 255.0
        lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        flash = float((0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)).mean() * 100.0)
        small = y[::2, ::2]
        lit = float(np.percentile(small, 99)) > 22.0          # not a gate-black frame (video black is 16)
        ring.append((small, lit))
        if len(ring) > beat + 1:
            ring.pop(0)
        m2 = mb = float("nan")
        if len(ring) >= 3 and lit and ring[-3][1]:
            m2 = float(np.abs(small - ring[-3][0]).mean())
        if len(ring) == beat + 1 and lit and ring[0][1]:
            mb = float(np.abs(small - ring[0][0]).mean())
        rows.append((float(y.mean()), float(q90), float((y >= 200).mean() * 100.0), float(q95 - q5), shape,
                     float(np.sqrt(u * u + v * v).mean()), flash, m2, mb, 1.0 if lit else 0.0))
    p.wait()
    a = np.array(rows)
    t = np.arange(len(a)) / fps
    bright, top10, white, contrast, shape, sat, flash, m2, mb, lit = a.T
    top_q = top10 >= np.percentile(top10, 75)
    out = dict(file=path.split("/")[-1], fps=round(fps, 2), seconds=round(len(a) / fps, 1),
               bright=float(bright.mean()), bright_p90=float(np.percentile(bright, 90)),
               top10=float(top10.mean()), peak_top10=float(top10[top_q].mean()),
               white=float(white.mean()), contrast=float(contrast.mean()), shape_p90=float(np.percentile(shape, 90)),
               sat=float(sat.mean()), move2=float(np.nanmean(m2)), movebeat=float(np.nanmean(mb)),
               lit=float(lit.mean() * 100.0))
    fl, sw, st = flashes(list(t), list(flash))
    busy = [round(x, 2) for x in st]
    out.update(flashes_per_s=fl, swings=sw, swing_times=busy)
    drop_b, drop_m, floor = [], [], []
    for d in drops:
        bef, aft = (t >= d - 4) & (t < d), (t >= d) & (t < d + 1)
        brk, dr = (t >= d - 10) & (t < d), (t >= d) & (t < d + 10)
        if bef.any() and aft.any():
            drop_b.append(bright[aft].mean() / max(bright[bef].mean(), 1e-3))
            mm_b, mm_a = np.nanmean(m2[bef]), np.nanmean(m2[aft])
            if np.isfinite(mm_b) and np.isfinite(mm_a):
                drop_m.append(mm_a / max(mm_b, 1e-3))
        if brk.any() and dr.any():
            floor.append(bright[brk].mean() / max(bright[dr].mean(), 1e-3))
    out.update(drop_bright=float(np.mean(drop_b)) if drop_b else None,
               drop_move=float(np.mean(drop_m)) if drop_m else None,
               floor=float(np.mean(floor)) if floor else None)
    return out


# the round's targets, as (metric, kind, value): "x" = at least that many times the current build, "min" = at least
TARGETS = [("bright", "x", 1.40), ("peak_top10", "min", 150.0), ("contrast", "x", 1.30), ("shape_p90", "min", 0.33),
           ("drop_bright", "min", 1.5), ("drop_move", "min", 1.5), ("floor", "min", 0.80), ("sat", "x", 1.25),
           ("movebeat", "x", 1.30), ("flashes_per_s", "max", 2)]


def compare(fa, fb):
    a, b = json.load(open(fa)), json.load(open(fb))
    print(f"{'':16} {a['file'][:22]:>22} {b['file'][:22]:>22}  change   target")
    for k in ["bright", "bright_p90", "top10", "peak_top10", "white", "contrast", "shape_p90", "sat", "move2",
              "movebeat", "drop_bright", "drop_move", "floor", "lit", "flashes_per_s"]:
        x, y = a.get(k), b.get(k)
        ch = f"{(y / x - 1) * 100:+5.0f}%" if isinstance(x, (int, float)) and isinstance(y, (int, float)) and x else "    -"
        tg = ""
        for m, kind, val in TARGETS:
            if m == k and isinstance(y, (int, float)):
                ok = (y >= x * val) if kind == "x" and x else (y >= val) if kind == "min" else (y <= val)
                tg = f"{'x' if kind == 'x' else '>=' if kind == 'min' else '<='}{val:g} {'PASS' if ok else 'no'}"
        fmt = lambda z: f"{z:22.2f}" if isinstance(z, (int, float)) else f"{'-':>22}"
        print(f"{k:16} {fmt(x)} {fmt(y)}  {ch}   {tg}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--compare":
        compare(args[1], args[2]); sys.exit(0)
    drops, bpm, js = [15.0, 45.0, 75.0, 105.0], 170.0, None
    vid = None
    i = 0
    while i < len(args):
        if args[i] == "--drops":
            drops = [float(x) for x in args[i + 1].split(",") if x]; i += 2
        elif args[i] == "--bpm":
            bpm = float(args[i + 1]); i += 2
        elif args[i] == "--json":
            js = args[i + 1]; i += 2
        else:
            vid = args[i]; i += 1
    if not vid:
        print(__doc__); sys.exit(1)
    r = measure(vid, drops, bpm)
    if js:
        json.dump(r, open(js, "w"), indent=1)
    print(" ".join(f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in r.items() if k != "swing_times"))
