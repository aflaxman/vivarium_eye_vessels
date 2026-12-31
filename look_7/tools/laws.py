"""laws.py NAME=STATS.npz ... : relations that hold tightly in saved scans (two of the 901 numbers that go together, |r| > MINR) and that a version breaks: the mean distance of the version's pictures from the line of the saved scans, in spreads about that line. env MINR (.75), TOP (40)."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture import AGAIN
real = np.load("/dev/shm/d/fit/all_saved.npz", allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], [str(n) for n in real["names"]]
V = {a.split("=")[0]: np.load(a.split("=")[1], allow_pickle=True)["v"] for a in sys.argv[1:]}; minr, top = float(os.environ.get("MINR", 0.75)), int(os.environ.get("TOP", 40))
ok = np.isfinite(R).all(0) & (R.std(0, ddof=1) > 1e-9)
for v in V.values(): ok &= np.isfinite(v).all(0)
i = np.flatnonzero(ok); X = R[:, i]; mu, sd = X.mean(0), X.std(0, ddof=1); Z = (X - mu) / sd; C = Z.T @ Z / (len(Z) - 1); n = [names[k] for k in i]
res = np.sqrt(np.maximum(1 - C ** 2, 1e-6)); M = {k: (v[:, i] - mu) / sd for k, v in V.items()}
first = next(iter(M)); m = M[first].mean(0); D = (m[None, :] - C * m[:, None]) / res  # of j given i
D = np.where((np.abs(C) > minr) & ~np.eye(len(i), dtype=bool), D, 0.0); o = np.argsort(-np.abs(D).ravel()); seen = {}
print("law: B given A (r in saved scans); distance in spreads about the line; then the plain distances of A and B"); shown = 0
for k in o:
    a, b = divmod(int(k), len(i)); fam = lambda s: " ".join(s.split()[:4]); key = (fam(n[a]), fam(n[b]))
    if seen.get(key, 0) >= 1 or seen.get(n[b], 0) >= 2: continue
    seen[key] = seen.get(key, 0) + 1; seen[n[b]] = seen.get(n[b], 0) + 1; line = f"{n[b]}  |  {n[a]}  (r {C[a, b]:+.2f}): "
    for q, z in M.items(): w = z.mean(0); line += f" {q} {(w[b] - C[a, b] * w[a]) / res[a, b]:+.1f} [{w[a]:+.1f},{w[b]:+.1f}]"
    print(line); shown += 1
    if shown >= top: break
# how often is a law broken: share of pairs over 1, 2, 3
for q, z in M.items():
    w = z.mean(0); d = np.abs((w[None, :] - C * w[:, None]) / res)[(np.abs(C) > minr) & ~np.eye(len(i), dtype=bool)]; print(q, "pairs", d.size, "over 1:", round(float((d > 1).mean()), 3), "over 2:", round(float((d > 2).mean()), 3), "over 3:", round(float((d > 3).mean()), 4), "median", round(float(np.median(d)), 2))
