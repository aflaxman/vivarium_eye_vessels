"""compare_stats.py NAME=STATS.npz ... : versions of my deep pictures (all_stats.py) against the 68 saved scans: distance of the mean by group of numbers (spreads of saved scans, as layout_answer2.py), the noise that the number of pictures gives taken off; the spread of the pictures of a version over that of saved scans (median over the numbers of a group);
and the numbers in which a version is farthest. env TOP."""
import os, sys
import numpy as np
sys.path[:0] = ["SCRATCH/tools_real"]
from layout_answer import groups_of
from texture import AGAIN
real = np.load("/dev/shm/d/fit/all_saved.npz", allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], real["names"]; V = {a.split("=")[0]: np.load(a.split("=")[1], allow_pickle=True)["v"] for a in sys.argv[1:]}
ok = np.isfinite(R).all(0) & (R.std(0, ddof=1) > 1e-9)
for v in V.values(): ok &= np.isfinite(v).all(0)
G = {g: k & ok for g, k in groups_of(names).items()}; mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); print(f"{'distance':14s}" + "".join(f"{g[:7]:>8s}" for g in G) + "     all")
for n, v in V.items():
    z = (v - mu) / sd; m = z.mean(0); e = z.var(0, ddof=1) / len(z); d = {g: (m[k] ** 2 - e[k]).mean() for g, k in G.items()}; print(f"{n:14s}" + "".join(f"{np.sqrt(max(x, 0)):8.2f}" for x in d.values()) + f"{np.sqrt(max(sum(d.values()), 0)):8.2f}")
print(f"{'spread':14s}" + "".join(f"{g[:7]:>8s}" for g in G))
for n, v in V.items(): z = (v - mu) / sd; print(f"{n:14s}" + "".join(f"{np.median(z[:, k].std(0, ddof=1)):8.2f}" for k in G.values()))
top = int(os.environ.get("TOP", 22))
for n, v in V.items():
    m = ((v - mu) / sd).mean(0) * ok; o = np.argsort(-np.abs(m)); shown, line = [], []
    for i in o:
        s = str(names[i]); fam = " ".join(s.split()[:5]) if s.startswith("tex band") else s.rstrip("0123456789.")
        if shown.count(fam) >= 2: continue
        shown.append(fam); line.append(f"{s} {mu[i]:.3g} : {v.mean(0)[i]:.3g} ({m[i]:+.1f})")
        if len(line) >= top: break
    print(f"\n{n}, farthest (saved : mine): " + "; ".join(line))
