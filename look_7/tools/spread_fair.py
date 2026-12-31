"""spread_fair.py NAME=PATTERN ... : spread.py's last line made fair: the principal axes are those of 50 saved scans, and the spread along them is read on scans that did not shape them: twelve of the other saved ones, or mine. 100 draws; median and 5 % to 95 %."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture import family
fam = {}
for a in sys.argv[1:]:
    n, _, p = a.partition("="); names, v, f = family(p, int(os.environ.get("JOBS", 1))); fam[n] = v.mean(1)
first = next(iter(fam)); R = fam[first]; rng = np.random.default_rng(1); out = {n: [] for n in fam}
def near(p): d = np.sqrt(((p[:, None] - p[None]) ** 2).sum(-1)); return d[np.triu_indices(len(p), 1)].mean()
for k in (4, 12, 30):
    out = {n: [] for n in fam}
    for _ in range(100):
        i = rng.permutation(len(R)); T, H = R[i[:50]], R[i[50:62]]; use = T.std(0, ddof=1) > 1e-9; mu, sd = T[:, use].mean(0), T[:, use].std(0, ddof=1); U, S, Vt = np.linalg.svd((T[:, use] - mu) / sd, full_matrices=False); A = Vt[:k].T / (S[:k] / np.sqrt(49))
        out[first].append(near(((H[:, use] - mu) / sd) @ A))
        for n, v in fam.items():
            if n != first: out[n].append(near(((v[:, use] - mu) / sd) @ A))
    print(f"{k:2d} axes: " + "   ".join(f"{n} {np.median(o):.2f} ({np.percentile(o, 5):.2f}-{np.percentile(o, 95):.2f})" for n, o in out.items()))
