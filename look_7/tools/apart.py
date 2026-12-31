"""apart.py REAL.npz NAME=FILE.npz ... : which single numbers of all_stats.py part a version from the saved scans best. For every number the area under the curve (1 or 0: every picture of mine beyond every saved one; .5: alike), the
mean difference in spreads of the saved scans, and how much narrower mine are. env ONLY: names that begin with one of these (comma), TOP: how many."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture import AGAIN
real = np.load(sys.argv[1], allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], [str(n) for n in real["names"]]; only = tuple(os.environ.get("ONLY", "shape,stars,even,sharp").split(",")); top = int(os.environ.get("TOP", 40))
V = {a.partition("=")[0]: np.load(a.partition("=")[2], allow_pickle=True)["v"] for a in sys.argv[2:]}; use = [i for i, n in enumerate(names) if n.startswith(only) and R[:, i].std() > 1e-9]
auc = lambda a, b: ((a[:, None] > b[None]).mean() + 0.5 * (a[:, None] == b[None]).mean()); first = next(iter(V)); A = {v: np.array([auc(x[:, i], R[:, i]) for i in use]) for v, x in V.items()}; order = np.argsort(-np.abs(A[first] - .5))[:top]
print(f"{'':34s}{'saved mean (sd)':>20s}" + "".join(f"{v:>26s}" for v in V)); 
for o in order: i = use[o]; print(f"{names[i]:34s}{R[:, i].mean():12.3f} ({R[:, i].std(ddof=1):.3f})" + "".join(f"{x[:, i].mean():12.3f} ({x[:, i].std(ddof=1):.3f}) {A[v][o]:.2f}" for v, x in V.items()))
print("share of these numbers with area beyond .9 or below .1: " + "  ".join(f"{v} {(np.abs(a - .5) > .4).mean():.2f}" for v, a in A.items()))
