"""Trace a cut-out's silhouette into vector outlines: marching squares on a mask, joined into polylines, simplified
(Douglas-Peucker). Pure Python (pixels through imgio/ffmpeg)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imgio


def mask_of(buf, w, h, fn):
    return [[1 if fn(buf[(y * w + x) * 3], buf[(y * w + x) * 3 + 1], buf[(y * w + x) * 3 + 2]) else 0 for x in range(w)] for y in range(h)]


def clean(m, n=1):
    """Open then close (3x3), n times: drop specks and fill pinholes. Rows as int bitmasks (fast)."""
    h, w = len(m), len(m[0])
    full = (1 << w) - 1
    rows = [int("".join("1" if v else "0" for v in reversed(r)), 2) for r in m]
    def er(rs):
        out = []
        for y in range(h):
            v = rs[y] & rs[max(0, y - 1)] & rs[min(h - 1, y + 1)]
            out.append(v & (v << 1 | 1) & (v >> 1 | (1 << (w - 1))) & full)
        return out
    def di(rs):
        out = []
        for y in range(h):
            v = rs[y] | rs[max(0, y - 1)] | rs[min(h - 1, y + 1)]
            out.append((v | v << 1 | v >> 1) & full)
        return out
    for _ in range(n):
        rows = di(er(rows))
    for _ in range(n):
        rows = er(di(rows))
    return [[(r >> x) & 1 for x in range(w)] for r in rows]


def contours(m):
    """Closed polylines (lists of (x, y) in pixel units) along the 0.5 level of a 0/1 mask (padded with 0)."""
    h, w = len(m), len(m[0])
    g = lambda x, y: m[y][x] if 0 <= x < w and 0 <= y < h else 0
    segs = {}
    # edge midpoints keyed by (x2, y2) doubled coords
    for y in range(-1, h):
        for x in range(-1, w):
            a, b, c, d = g(x, y), g(x + 1, y), g(x + 1, y + 1), g(x, y + 1)   # tl tr br bl
            k = a * 8 + b * 4 + c * 2 + d
            if k in (0, 15):
                continue
            T, R, B, L = (2 * x + 1, 2 * y), (2 * x + 2, 2 * y + 1), (2 * x + 1, 2 * y + 2), (2 * x, 2 * y + 1)
            table = {1: [(L, B)], 2: [(B, R)], 3: [(L, R)], 4: [(R, T)], 5: [(L, T), (R, B)], 6: [(B, T)], 7: [(L, T)],
                     8: [(T, L)], 9: [(T, B)], 10: [(T, R), (B, L)], 11: [(T, R)], 12: [(R, L)], 13: [(R, B)], 14: [(B, L)]}
            for p, q in table[k]:
                segs.setdefault(p, []).append(q)
    out = []
    while segs:
        p0 = next(iter(segs))
        line = [p0]
        p = p0
        while p in segs:
            q = segs[p].pop()
            if not segs[p]:
                del segs[p]
            line.append(q)
            p = q
            if p == p0:
                break
        out.append([(px / 2.0, py / 2.0) for px, py in line])
    return out


def simplify(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1e-9
    dmax, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        d = abs((pts[i][0] - a[0]) * dy - (pts[i][1] - a[1]) * dx) / L
        if d > dmax:
            dmax, idx = d, i
    if dmax > eps:
        return simplify(pts[:idx + 1], eps)[:-1] + simplify(pts[idx:], eps)
    return [a, b]


def smooth(pts, n=2):
    """Chaikin corner cutting, n rounds (closed polyline)."""
    for _ in range(n):
        q = []
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            q += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        q.append(q[0])
        pts = q
    return pts


def trace(path, fn, crop=None, scale=1.0, minlen=40, eps=1.2, opens=1):
    """Outlines of the pixels fn(r, g, b) says are the subject, in the source image's pixels (crop = x, y, w, h)."""
    if crop:
        import subprocess, tempfile
        tmp = tempfile.mktemp(suffix=".png")
        x, y, w, h = crop
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos"
                        % (w, h, x, y, int(w * scale), int(h * scale)), tmp], check=True)
        buf, W, H = imgio.read(tmp)
        os.remove(tmp)
    else:
        buf, W, H = imgio.read(path)
        x = y = 0
    m = clean(mask_of(buf, W, H, fn), opens)
    out = []
    for c in contours(m):
        if len(c) < minlen:
            continue
        # a closed loop: split at the point farthest from its start, simplify the two halves
        far = max(range(len(c)), key=lambda i: (c[i][0] - c[0][0]) ** 2 + (c[i][1] - c[0][1]) ** 2)
        s = simplify(c[:far + 1], eps)[:-1] + simplify(c[far:], eps)
        if len(s) < 4:
            continue
        s = smooth(s, 2)
        out.append([(x + px / scale, y + py / scale) for px, py in s])
    return out
