#!/bin/bash
# usage: perf.sh <list file> [out.tsv]
# GPU/frame cost of mixer combinations (or preset files), measured in one launch of the rig's app, uncapped
# (--fps=0 --vsync=0; ftlog.dylib waits for the GPU at each frame, so every frame time is that frame's whole cost) at a fixed render size (BOG_RENDER_WIDTH, default 1400, in a 1400x875 window = 1400x875).
# The list has one test a line:  <label> <TAB> <combo as for mixer.py --emit>   or   <label> <TAB> @<file.milk>
# The first line is the reference (a cheap combination). It is played between every PERF_EVERY (2) tests, and each
# test is compared with the reference interpolated over the two either side of it, so the Mac throttling half way
# through (CPU_Speed_Limit falling to 20) moves both alike. PERF_PASSES (2) passes, the second in reverse order.
# Each preset plays PERF_SECS (4) s; the first PERF_SKIP (1.6) s (the 1 s transition and the compile) are not counted.
# Each play is summed up by its 25th percentile frame time (PERF_PCT=0.25): with the Mac throttled and a browser on the
# GPU, the slow frames are mostly other people's, and the median wandered by 2-3 ms between passes; the fastest tenth
# was steadier in one run and meaningless in another (the frames split into two bands); the quarter mark held in both.
# PERF_W / PERF_H: another window size (with BOG_RENDER_WIDTH=$PERF_W, more pixels: the GPU's share of each frame
# grows over the CPU's, which on a throttled Mac is most of the noise).
# Prints a table: label, frame ms, p95 ms, reference ms, extra ms (frame - reference), ratio; one line per test,
# the passes combined (mean extra, worst p95). The raw frame log is $T/perf/ft.log, the switch times $T/perf/sw.log.
source "$(dirname "$0")/common.sh"
LIST="$1"; OUT="${2:-$T/perf/result.tsv}"
[ -f "$LIST" ] || { sed -n '2,12p' "$0"; exit 1; }
SECS="${PERF_SECS:-4}"; SKIP="${PERF_SKIP:-1.6}"; EVERY="${PERF_EVERY:-2}"; PASSES="${PERF_PASSES:-2}"
SRC="$HERE/.."; W="$T/perf"; rm -rf "$W/p"; mkdir -p "$W/p"
export BOG_RENDER_WIDTH="${BOG_RENDER_WIDTH:-1400}"
[ -f "$T/ftlog.dylib" ] || clang -O2 -Wno-deprecated-declarations -dynamiclib -o "$T/ftlog.dylib" "$HERE/ftlog.c" \
  "$T/projectM.app/Contents/PlugIns/libSDL2-2.0.0.dylib" -framework OpenGL
# the presets, one file per test (made once), then the play order as numbered copies
python3 - "$LIST" "$W" "$SRC" "$EVERY" "$PASSES" <<'PY' || exit 1
import sys, os, subprocess, shutil
lst, W, SRC, every, passes = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
tests = []
for line in open(lst):
    line = line.rstrip("\n")
    if not line.strip() or line.startswith("#"): continue
    label, what = line.split("\t", 1)
    tests.append((label.strip(), what.strip()))
os.makedirs(W + "/m", exist_ok=True)
files = {}
for i, (label, what) in enumerate(tests):
    f = "%s/m/%03d.milk" % (W, i)
    if what.startswith("@"):
        shutil.copy(what[1:], f)
    else:
        r = subprocess.run(["python3", "-B", "mixer.py", "--emit"] + what.split(), cwd=SRC, capture_output=True, text=True)
        if r.returncode:
            sys.exit("emit failed for %s: %s" % (label, r.stderr[-400:]))
        open(f, "w").write(r.stdout)
    files[label] = f
ref, rest = tests[0][0], [t[0] for t in tests[1:]]
order = []
for p in range(passes):
    seq = rest if p % 2 == 0 else rest[::-1]
    for k, lab in enumerate(seq):
        if k % every == 0: order.append(ref)
        order.append(lab)
order.append(ref)
with open(W + "/order.txt", "w") as o:
    for n, lab in enumerate(order):
        shutil.copy(files[lab], "%s/p/Bog Couture - %04d.milk" % (W, n))
        o.write(lab + "\n")
print("%d tests, %d plays" % (len(tests), len(order)), file=sys.stderr)
PY
n=$(wc -l < "$W/order.txt" | tr -d ' ')
export BOG_CONTROL="$W/ctl"; : > "$BOG_CONTROL"; : > "$W/sw.log"
export BOG_FTLOG="$W/ft.log"; rm -f "$BOG_FTLOG"
lim() { pmset -g therm | awk '/CPU_Speed_Limit/{print $3}'; }
for i in $(seq 1 ${PERF_COOL_WAIT:-40}); do [ "$(lim)" = 100 ] && break; sleep 3; done   # PERF_COOL_WAIT: 3 s steps to wait for an unthrottled CPU
echo "cpu limit at start: $(lim); $n plays of $SECS s (about $((n * SECS / 60)) min)" >&2
start "glcheck ftlog fastlocale" "$W/p" "${PERF_W:-1400}" "${PERF_H:-875}" 56 --fps=0 --vsync=0
[ $? -ne 1 ] || { stop; echo "NO FRAME"; exit 1; }
for ((j = 1; j <= n; j++)); do
  echo "$(python3 -c 'import time; print("%.4f" % time.time())') $(lim)" >> "$W/sw.log"
  if [ -n "${PERF_SHOTS:-}" ] && [ $j -le $((n / PASSES + 1)) ]; then      # PERF_SHOTS=<dir>: a picture of each, first pass
    mkdir -p "$PERF_SHOTS"; sleep "$(echo "$SECS - 0.6" | bc)"; shot "$PERF_SHOTS/$(printf %04d $((j - 1)))_$(sed -n "${j}p" "$W/order.txt" | tr ' /' '_-').png"; sleep 0.6
  else sleep "$SECS"; fi
  [ $j -lt $n ] && echo "action next_preset" >> "$BOG_CONTROL"
done
echo "$(python3 -c 'import time; print("%.4f" % time.time())') $(lim)" >> "$W/sw.log"
stop
grep "^COMPILEFAIL" "$T/run.log" | cut -c1-300 | sort | uniq -c | head
python3 - "$W" "$SKIP" "$OUT" "${PERF_PCT:-0.25}" <<'PY'
import sys, statistics as st
W, skip, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
PCT = float(sys.argv[4])
order = [l.rstrip("\n") for l in open(W + "/order.txt")]
sw = [tuple(map(float, l.split())) for l in open(W + "/sw.log")]
ft = [tuple(map(float, l.split())) for l in open(W + "/ft.log") if len(l.split()) == 2]
segs = []
k = 0
for i, lab in enumerate(order):
    t0, t1 = sw[i][0] + skip, sw[i + 1][0] - 0.15
    v = [d for t, d in ft if t0 <= t < t1]
    if len(v) < 5:
        segs.append((lab, None, None, sw[i][1], 0)); continue
    v.sort()
    segs.append((lab, v[int(PCT * (len(v) - 1))], v[int(0.95 * (len(v) - 1))], sw[i][1], 1000.0 * len(v) / sum(v)))
ref = order[0]
refs = [(i, s[1]) for i, s in enumerate(segs) if s[0] == ref and s[1]]
res = {}
for i, (lab, med, p95, lim, fps) in enumerate(segs):
    if lab == ref or med is None: continue
    a = max((r for r in refs if r[0] < i), default=None)
    b = min((r for r in refs if r[0] > i), default=None)
    if a and b:
        rm = a[1] + (b[1] - a[1]) * (i - a[0]) / (b[0] - a[0])
    else:
        rm = (a or b)[1]
    res.setdefault(lab, []).append((med, p95, rm, lim, fps))
labels = [l for l in dict.fromkeys(order) if l in res]
rows = []
for lab in labels:
    r = res[lab]
    med = st.mean(x[0] for x in r); p95 = max(x[1] for x in r); rm = st.mean(x[2] for x in r)
    extra = [x[0] - x[2] for x in r]
    rows.append((lab, med, p95, rm, st.mean(extra), med / rm, max(extra) - min(extra), min(x[3] for x in r), st.mean(x[4] for x in r)))
refm = [s[1] for s in segs if s[0] == ref and s[1]]
with open(out, "w") as o:
    o.write("label\tpct_ms\tp95_ms\tref_ms\textra_ms\tratio\tspread_ms\tcpulim\tfps\n")
    for r in rows:
        o.write("%s\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%d\t%.1f\n" % r)
print("reference %s: %.2f ms (the PERF_PCT frame time) median of its plays (%.2f - %.2f)" % (ref, st.median(refm), min(refm), max(refm)))
for r in sorted(rows, key=lambda r: -r[4]):
    print("%-34s %7.2f ms  p95 %7.2f  ref %6.2f  extra %+7.2f  x%4.2f  spread %5.2f  lim %3d  fps %6.1f" % r)
print("table:", out)
PY
