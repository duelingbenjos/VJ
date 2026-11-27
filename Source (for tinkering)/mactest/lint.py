"""Lint every .milk in a folder with render.py's rules: the mistakes projectM breaks on without saying so (a #define'd
name used as a variable, a texture name it strips, a shader-only function in per-frame code, ...).
usage: lint.py <folder>      prints each problem, then "lint problems: <n>"; exit 1 if there are any."""
import re, glob, os, sys
sys.dont_write_bytecode = True
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "render.py")).read(); ns = {'re': re}
exec(src[src.index('BANNED = ['):src.index('class GLW')], ns)      # the lint rules live in render.py
n = 0
for f in sorted(glob.glob(sys.argv[1] + "/*.milk")):
    L = open(f, newline='').read().split('\r\n')
    for w in ('warp', 'comp'):
        code = "\n".join(l.split('=`', 1)[1] for l in L if l.startswith(w + '_'))
        for p in set(ns['lint_hlsl'](os.path.basename(f), code)): n += 1; print("LINT", p)
    for l in L:      # projectM's per-frame language has none of these; a preset using one does not load at all
        if l.startswith("per_frame") and re.search(r"\b(frac|step|lerp|saturate|clamp|fmod)\(", l): n += 1; print("LINT per-frame shader-only function:", l[:70])
print("lint problems:", n)
sys.exit(1 if n else 0)
