"""spread.py NAME=PATTERN ... : do my pictures differ among themselves as much as saved scans do? For the statistics of texture.py (in the groups of texture_table.py) and of evenness.py: the spread between the pictures of a family over
that of the first family (median over the statistics of a group), and the mean distance of a picture from the others of its family over that in the first family (principal axes of the first family). One scan of an eye each."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture import family
from texture_table import GROUPS
import evenness, glob
from multiprocessing import Pool
fam, ev = {}, {}
for a in sys.argv[1:]:
    n, _, p = a.partition("="); names, v, f = family(p, int(os.environ.get("JOBS", 1))); fam[n] = v.mean(1)
    with Pool(int(os.environ.get("JOBS", 1))) as pool: o = pool.map(evenness.one, sorted(glob.glob(p)))
    ev[n] = np.array([list(q.values()) for q in o]); en = list(o[0])
first = next(iter(fam)); R = fam[first]; use = R.std(0, ddof=1) > 1e-9; names = np.array(names)
print(f"{'':12s}" + "".join(f"{n:>10s}" for n in fam) + "    (saved: twelve of them at random, 5 % to 95 % of 200 draws)")
rng = np.random.default_rng(0); draws = [rng.permutation(len(R))[:12] for _ in range(200)]
def row(label, X, k):
    s0 = X[first][:, k].std(0, ddof=1); r = {n: np.median(x[:, k].std(0, ddof=1) / s0) for n, x in X.items()}; d = [np.median(X[first][i][:, k].std(0, ddof=1) / s0) for i in draws]; print(f"{label:12s}" + "".join(f"{v:10.2f}" for v in r.values()) + f"    {np.percentile(d, 5):.2f} to {np.percentile(d, 95):.2f}")
for g, f in GROUPS.items(): row(g, fam, np.array([f(n) for n in names]) & use)
row("evenness", ev, np.isfinite(ev[first]).all(0))
mu, sd = R[:, use].mean(0), R[:, use].std(0, ddof=1); Z = {n: (v[:, use] - mu) / sd for n, v in fam.items()}; U, S, Vt = np.linalg.svd(Z[first] - Z[first].mean(0), full_matrices=False); k = 12
P = {n: z @ Vt[:k].T / (S[:k] / np.sqrt(len(R) - 1)) for n, z in Z.items()}
def near(p): d = np.sqrt(((p[:, None] - p[None]) ** 2).sum(-1)); return d[np.triu_indices(len(p), 1)].mean()
print(f"mean distance between two pictures, {k} axes: " + "  ".join(f"{n} {near(p):.2f}" for n, p in P.items()) + f"   twelve saved ones {np.percentile([near(P[first][i]) for i in draws], 5):.2f} to {np.percentile([near(P[first][i]) for i in draws], 95):.2f}")
