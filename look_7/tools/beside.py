"""beside.py NUMBERS.json[,MORE.json] [all] : every measure of shape.py: the real scans (lowest tenth, middle, highest tenth), and of every other family its median and its distance from the real median in robust standard deviations of the real scans; ordered as shape.py gives them, "all" shows also what lies within 1.0 in every family."""
import json, sys
import numpy as np
D = {}
for f in sys.argv[1].split(","):
    for k, v in json.load(open(f)).items(): D.setdefault(k, {}).update(v)
real = D.pop("real"); names = list(next(iter(real.values()))); every = "all" in sys.argv[2:]
fam = [k for k in D if not [a for a in sys.argv[2:] if a != "all"] or k in sys.argv[2:]]
print(f"{'':26s}{'real':>27s}   " + "".join(f"{k + ' ' + str(len(D[k])):>17s}" for k in fam)); tot = {k: [] for k in fam}
for n in names:
    r = np.array([v[n] for v in real.values()]); r = r[np.isfinite(r)]; m = np.median(r); s = (np.percentile(r, 75) - np.percentile(r, 25)) / 1.349; s = max(s, 1e-9); row = []; worst = 0
    for k in fam:
        v = np.array([q[n] for q in D[k].values()]); v = v[np.isfinite(v)]; z = (np.median(v) - m) / s if len(v) else np.nan; tot[k].append(z); worst = max(worst, abs(z)) if np.isfinite(z) else worst; row.append(f"{np.median(v):10.3f}{z:+6.1f}{'*' if abs(z) > 2 else ' '}")
    if every or worst >= 1.0: print(f"{n:26s}{np.percentile(r, 10):9.3f}{m:9.3f}{np.percentile(r, 90):9.3f}   " + "".join(row))
print("rows beyond 2:", {k: int(np.sum(np.abs(v) > 2)) for k, v in tot.items()}, "of", len(names))
