"""axes_left.py NAME=PATTERN ... : the first family's principal axes (statistics of texture.py), how far the pictures of the other families spread along each, where their mean lies, and what the axis is made of (share of its square by group; the statistics with the largest weights)."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from texture import family
from texture_table import GROUPS
fam = {}
for a in sys.argv[1:]:
    n, _, p = a.partition("="); names, v, f = family(p, int(os.environ.get("JOBS", 1))); fam[n] = v.mean(1)
names = np.array(names); first = next(iter(fam)); R = fam[first]; use = R.std(0, ddof=1) > 1e-9; mu, sd = R[:, use].mean(0), R[:, use].std(0, ddof=1)
Z = {n: (v[:, use] - mu) / sd for n, v in fam.items()}; U, S, Vt = np.linalg.svd(Z[first], full_matrices=False); scale = S / np.sqrt(len(R) - 1); nm = names[use]
g = {k: np.array([f(n) for n in nm]) for k, f in GROUPS.items()}
print("axis  share  " + "  ".join(f"{n + ' sd':>10s} {'mean':>6s}" for n in fam if n != first) + "   made of")
for i in range(16):
    r = "  ".join(f"{(z @ Vt[i]).std(ddof=1) / scale[i]:10.2f} {(z @ Vt[i]).mean() / scale[i]:+6.2f}" for n, z in Z.items() if n != first); w = Vt[i] ** 2; top = np.argsort(-abs(Vt[i]))[:3]
    print(f"{i + 1:3d}   {S[i] ** 2 / (S ** 2).sum():.3f}  {r}   " + ", ".join(f"{k} {w[m].sum():.2f}" for k, m in sorted(g.items(), key=lambda q: -w[q[1]].sum())[:3]) + "  | " + "; ".join(f"{nm[t]} {Vt[i][t]:+.2f}" for t in top))
