"""auc.py REAL.json[,..] FAMILY [N] : for every measure of shape.py how well it alone tells the pictures of FAMILY from the real ones: the share of pairs (one of each) in which the drawn one is the higher (0.5: not at all; near 0 or 1: nearly always), with the two medians, the strongest first."""
import json, sys
import numpy as np
D = {}
for f in sys.argv[1].split(","):
    for k, v in json.load(open(f)).items(): D.setdefault(k, {}).update(v)
real, sim = D["real"], D[sys.argv[2]]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 40; out = []
for m in next(iter(real.values())):
    r = np.array([v[m] for v in real.values()]); s = np.array([v[m] for v in sim.values()]); r, s = r[np.isfinite(r)], s[np.isfinite(s)]
    if len(r) and len(s): a = np.mean([(x > r).mean() + 0.5 * (x == r).mean() for x in s]); out.append((abs(a - 0.5), m, a, np.median(r), np.median(s)))
for d, m, a, r, s in sorted(out, reverse=True)[:n]: print(f"{m:26s} {a:5.2f}   real {r:9.3f}   drawn {s:9.3f}")
