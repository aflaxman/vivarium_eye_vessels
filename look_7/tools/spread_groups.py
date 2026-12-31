"""spread_groups.py NAME=STATS.npz ... : by group of numbers (all_stats.py): how far the mean of a family lies from the saved scans (rms of z), how large its spread between pictures is against theirs (median ratio of the sd), and how close the nearest saved scan of a picture is against that of a saved scan (all in spreads of the saved ones, 12 axes of the group)."""
import sys; sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from layout_answer import groups_of
from texture import AGAIN
real = np.load("/dev/shm/d/fit/all_saved.npz", allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], real["names"]; fam = {}
for a in sys.argv[1:]:
    n, p = a.split("=", 1); s = np.load(p, allow_pickle=True); d = dict(zip(s["names"].tolist(), range(len(s["names"])))); fam[n] = s["v"][:, [d[k] for k in names]]
ok = np.isfinite(R).all(0) & (R.std(0, ddof=1) > 1e-9)
for v in fam.values(): ok &= np.isfinite(v).all(0)
mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); G = groups_of(names)
print(f"{'':14s}" + "".join(f"{n:>26s}" for n in fam) + "      (mean off / spread ratio / nearest saved)")
for g, k in {**G, "ALL": np.ones(len(names), bool)}.items():
    k = k & ok; Z = (R[:, k] - mu[k]) / sd[k]; U, S, V = np.linalg.svd(Z, full_matrices=False); ax = V[:12]; P = Z @ ax.T; near = lambda Q, own=False: np.median([np.sort(np.linalg.norm(P - q, axis=1))[1 if own else 0] for q in Q]); line = f"{g:14s}"
    for v in fam.values(): z = (v[:, k] - mu[k]) / sd[k]; line += f"{np.sqrt((z.mean(0) ** 2).mean()):8.2f} /{np.median(z.std(0, ddof=1)):6.2f} /{near(z @ ax.T):6.2f}  "
    print(line + f"  saved to saved {near(P, True):.2f}")
