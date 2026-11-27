"""Count full-screen flashes from a 'LUMA <t> <mean relative luminance, % of white>' log (see luma.c).
WCAG's general-flash definition, applied to the whole-screen mean: a flash is a pair of opposing changes in
relative luminance of at least 10% of full white, where the darker state is below 80%. Here a swing is a rise
or fall of at least TH (default 10) between successive turning points, and flashes per second is the number of
swings in the busiest one-second window, halved and rounded down. The pack's own limit is 2 a second (the
usual broadcast ceiling is 3). The count starts [skip] seconds (default 2.5) after the preset's first frame (the FRAME1
line luma.dylib writes; without one, after the app started), past the load and the first transition.
usage: flashcount.py log [TH] [skip seconds] [anything = list every swing]"""
import sys
TH = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
SKIP = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
pts = []; frame1 = 0.0
for line in open(sys.argv[1], errors="ignore"):
    if line.startswith("LUMA "):
        _, t, v = line.split()
        pts.append((float(t), float(v)))
    elif line.startswith("FRAME1 ") and not frame1:
        frame1 = float(line.split()[1])
pts = [p for p in pts if p[0] >= frame1 + SKIP]
if len(pts) < 30:
    print("no data"); sys.exit(1)
swings = []                      # (time, signed size)
ext_t, ext_v = pts[0]; direction = 0
for t, v in pts[1:]:
    if direction >= 0 and v > ext_v or direction <= 0 and v < ext_v:
        if direction == 0 and abs(v - ext_v) >= TH:
            direction = 1 if v > ext_v else -1
            swings.append((t, v - ext_v))
        if direction != 0:
            ext_t, ext_v = t, v
        continue
    if direction != 0 and abs(v - ext_v) >= TH:   # reversed by at least TH: a new swing
        direction = -direction
        swings.append((t, v - ext_v)); ext_t, ext_v = t, v
worst = 0
times = [t for t, _ in swings]
j = 0
for i in range(len(times)):
    while times[i] - times[j] >= 1.0:
        j += 1
    worst = max(worst, i - j + 1)
dur = pts[-1][0] - pts[0][0]
mean = sum(v for _, v in pts) / len(pts)
big = max((abs(s) for _, s in swings), default=0.0)
# a flash is a complete rise-and-fall pair, so five swings in a second is still two flashes
print("flashes/s worst %d  swings %d in %.0fs  biggest swing %.0f%%  mean luminance %.0f%%  frames %d  first frame at %.1fs"
      % (worst // 2, len(swings), dur, big, mean, len(pts), frame1))
if len(sys.argv) > 4:          # any 4th argument: list every swing as time:size
    print(" ".join("%.2f:%+.0f" % (t, sz) for t, sz in swings))
sys.exit(0 if worst // 2 <= 2 else 2)
