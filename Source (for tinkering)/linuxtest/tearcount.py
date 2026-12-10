#!/usr/bin/env python3
"""How much a recording tears and cuts, and when (10 Dec 2026, stage 6 "smooth action": Benji, "the tearing is getting a
bit jarring on the eyes after long periods ... tears are cool for emphasis but not all the time").

    tearcount.py <video> [--log record.log --app app.log] [--drops 15,45,75,105] [--json out.json] [--dump N dir]

Per frame, from the video's own luma:
    tear lines  a hard line across the picture with the two sides slid against each other: a row boundary (the picture
                at 320 x 720) where the mean difference between the two rows stands far above the rows around it
                (4 times their median and 3 grey levels) and is as big as the picture's own change 2.5% of the width
                along the row (so it is displaced picture, not a soft gradient). The same sideways, for upright lines
                (the picture at 1280 x 180). Row boundaries that are lines in more than 60% of the frames are the
                picture's own structure (a letterbox, a board's edge) and are left out.
    hard cuts   a frame that has little to do with the one before (correlation under 0.55 of the frames around it and
                a mean change of 6 grey levels): a new framing, not a flash (a flash keeps the picture's structure).
Then over the take: frames with a tear line a minute (lying, upright, either), hard cuts a minute, and each of them
split by the tear window where the window is known (the JSON also lists the times of the ones outside it):
    --log, --app   the take's record.sh output (its "take starts at unix" line) and the app's log (the rig's
                   run/app.log): the window is 0.7 s from each drop the presets heard ("drop N at ... (unix ...)")
                   and the bar before each "phrase starts (bar 1)" that the count ran up to (not one put there by a
                   drop that moved the count).
    --drops        without the logs: 0.7 s from each of these times only.
--dump N dir writes the N frames with the most tear lines as PNGs (to see what it counts).
"""
import json, re, subprocess, sys
import numpy as np


def probe_fps(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                        "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    a, b = r.split("/") if "/" in r else (r, "1")
    return float(a) / float(b)


def frames(path, w, h):
    p = subprocess.Popen(["nice", "-n", "19", "ffmpeg", "-v", "error", "-threads", "2", "-i", path,
                          "-vf", "scale=%d:%d:flags=area,format=gray" % (w, h), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    n = w * h
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
    p.wait()


def line_rows(img, lag):
    """Row boundaries of img that are tear lines: a bool per boundary (len H - 1)."""
    d = np.abs(img[1:] - img[:-1]).mean(axis=1)                      # the step across each row boundary
    hl = np.abs(img[:, lag:] - img[:, :-lag]).mean(axis=1)           # the picture's own change `lag` along each row
    hl = 0.5 * (hl[1:] + hl[:-1])
    n = len(d)
    pad = np.pad(d, 8, mode="edge")
    win = np.stack([pad[k:k + n] for k in list(range(0, 6)) + list(range(11, 17))])   # 3..8 rows away, both sides
    base = np.median(win, axis=0)
    return (d >= 3.0) & (d >= 4.0 * base + 1.0) & (d >= 0.5 * hl)


def measure(path, dump=0, dumpdir=None):
    fps = probe_fps(path)
    rows, cols, cut = [], [], []
    prev, corrs, diffs = None, [], []
    for f in frames(path, 320, 720):
        rows.append(line_rows(f, 8))
        s = f.reshape(90, 8, 320).mean(axis=1)[:, ::2]               # 160 x 90 for the cuts
        if prev is None:
            corrs.append(1.0); diffs.append(0.0)
        else:
            a, b = s - s.mean(), prev - prev.mean()
            den = float(np.sqrt((a * a).sum() * (b * b).sum()))
            corrs.append(float((a * b).sum() / den) if den > 1e-3 else 1.0)
            diffs.append(float(np.abs(s - prev).mean()))
        prev = s
    for f in frames(path, 1280, 180):
        cols.append(line_rows(f.T, 8))
    rows, cols = np.array(rows), np.array(cols)
    n = min(len(rows), len(cols))
    rows, cols = rows[:n], cols[:n]
    rows[:, rows.mean(axis=0) > 0.6] = False                         # the picture's own structure
    cols[:, cols.mean(axis=0) > 0.6] = False
    nr, nc = rows.sum(axis=1), cols.sum(axis=1)
    corrs, diffs = np.array(corrs[:n]), np.array(diffs[:n])
    pad = np.pad(corrs, 10, mode="edge")
    med = np.median(np.stack([pad[k:k + n] for k in range(21)]), axis=0)
    cuts = (corrs < 0.55 * med) & (diffs >= 6.0)
    if dump and dumpdir:
        import os
        os.makedirs(dumpdir, exist_ok=True)
        for i in np.argsort(-(nr + nc))[:dump]:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % (i / fps), "-i", path, "-frames:v", "1",
                            os.path.join(dumpdir, "tear_%07.3fs_%dlines.png" % (i / fps, nr[i] + nc[i]))])
    return fps, nr, nc, cuts


def windows(log, app, drops, secs):
    """[(start, end)] of the tear window in the video's time, and how they were found."""
    out = []
    if log and app:
        m = re.search(r"take starts at unix ([0-9.]+)", open(log).read())
        if not m:
            raise SystemExit("no 'take starts at unix' line in %s" % log)
        t0 = float(m.group(1))
        text = open(app, errors="replace").read()
        off = None                                                   # app seconds -> unix
        for m in re.finditer(r"drop \d+ at ([0-9.]+) s \(unix ([0-9.]+)\)", text):
            off = float(m.group(2)) - float(m.group(1))
            out.append((float(m.group(2)) - t0, float(m.group(2)) - t0 + 0.7))
        if off is None:
            return out, "no drops in the app's log"
        lines = text.split("\n")
        for i, l in enumerate(lines):
            m = re.search(r"phrase starts \(bar 1\) at ([0-9.]+) s, ([0-9.]+) BPM", l)
            if not m:
                continue
            near = " ".join(lines[max(0, i - 4):i + 5])
            moved = re.search(r"phrase: bar 1 on the (?:drop|music starting)[^\n]*the count was ([+-]?\d+) beats off", near)
            if moved and int(moved.group(1)) % 64 != 0:
                continue                                             # bar 1 was put here: the bar before was not bar 16
            t = float(m.group(1)) + off - t0
            out.append((t - 240.0 / float(m.group(2)), t))
        how = "the app's log"
    else:
        out = [(d, d + 0.7) for d in drops]
        how = "the drops only"
    return [(max(0.0, a), min(secs, b)) for a, b in out if b > 0 and a < secs], how


if __name__ == "__main__":
    args = sys.argv[1:]
    vid, log, app, js, drops, dump, dumpdir = None, None, None, None, [15.0, 45.0, 75.0, 105.0], 0, None
    i = 0
    while i < len(args):
        if args[i] == "--log":
            log = args[i + 1]; i += 2
        elif args[i] == "--app":
            app = args[i + 1]; i += 2
        elif args[i] == "--json":
            js = args[i + 1]; i += 2
        elif args[i] == "--drops":
            drops = [float(x) for x in args[i + 1].split(",") if x]; i += 2
        elif args[i] == "--dump":
            dump, dumpdir = int(args[i + 1]), args[i + 2]; i += 3
        else:
            vid = args[i]; i += 1
    if not vid:
        print(__doc__); sys.exit(1)
    fps, nr, nc, cuts = measure(vid, dump, dumpdir)
    n = len(nr)
    secs = n / fps
    t = np.arange(n) / fps
    win, how = windows(log, app, drops, secs)
    inside = np.zeros(n, bool)
    for a, b in win:
        inside |= (t >= a) & (t < b)
    mins = secs / 60.0
    lying, upright = nr >= 2, nc >= 2                                # a slice has two edges
    either = lying | upright
    r = dict(file=vid.split("/")[-1], seconds=round(secs, 1), window_from=how, window_share=float(inside.mean() * 100.0),
             windows=[[round(a, 2), round(b, 2)] for a, b in sorted(win)])
    for name, v in (("tear_lying", lying), ("tear_upright", upright), ("tear_any", either), ("cuts", cuts)):
        r[name + "_per_min"] = float(v.sum() / mins)
        r[name + "_inside"] = int((v & inside).sum())
        r[name + "_outside"] = int((v & ~inside).sum())
        r[name + "_outside_per_min"] = float((v & ~inside).sum() / max((~inside).sum() / fps / 60.0, 1e-6))
        r[name + "_times_outside"] = [round(float(x), 2) for x in t[v & ~inside]]    # to go and look at them
    if js:
        json.dump(r, open(js, "w"), indent=1)
    print("%s: %.0f s, the tear window is %.1f%% of it (%s)" % (r["file"], secs, r["window_share"], how))
    print("%-28s %10s %10s %10s %14s" % ("", "a minute", "inside", "outside", "outside/min"))
    for name, label in (("tear_lying", "frames with lying tear lines"), ("tear_upright", "frames with upright lines"),
                        ("tear_any", "frames with either"), ("cuts", "hard cuts")):
        print("%-28s %10.0f %10d %10d %14.1f" % (label, r[name + "_per_min"], r[name + "_inside"], r[name + "_outside"],
                                                 r[name + "_outside_per_min"]))
