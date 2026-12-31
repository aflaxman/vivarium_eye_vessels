"""moved.py REAL.json A.json:NAME B.json:NAME [LEAST]: the rows that differ between two sets of drawn eyes, eye by eye: the mean difference in robust standard deviations of the real scans, and over its standard error; and the place of both beside the real median."""
import json, sys
import numpy as np
real = json.load(open(sys.argv[1]))["real"]; least = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
def part(a): f, n = a.rsplit(":", 1); return json.load(open(f))[n]
A, B = part(sys.argv[2]), part(sys.argv[3])
key = lambda k: "".join(c for c in k.split("/")[-1] if c.isdigit())
a, b = {key(k): v for k, v in A.items()}, {key(k): v for k, v in B.items()}; eyes = sorted(set(a) & set(b)); print(len(eyes), "eyes")
for n in next(iter(real.values())):
    r = np.array([v[n] for v in real.values()]); r = r[np.isfinite(r)]; m = np.median(r); s = max((np.percentile(r, 75) - np.percentile(r, 25)) / 1.349, 1e-9)
    d = np.array([b[e][n] - a[e][n] for e in eyes]) / s; d = d[np.isfinite(d)]
    if len(d) < 3: continue
    t = d.mean() / max(d.std(ddof=1) / np.sqrt(len(d)), 1e-9); za, zb = [(np.nanmedian([q[e][n] for e in eyes]) - m) / s for q in (a, b)]
    if abs(d.mean()) > least and abs(t) > 2.5: print(f"{n:26s} moved {d.mean():+5.1f} (t {t:+5.1f})   from {za:+5.1f} to {zb:+5.1f}   real {m:.3f}")
