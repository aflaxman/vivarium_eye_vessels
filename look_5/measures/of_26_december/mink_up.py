"""mink.py for the UPPER pictures: python mink_up.py NAME=FOLDER ...   (only the rows that lie 2 spreads and more from the published mean in one of the versions)"""
import sys, glob; A = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from mink import *
P = np.array([row(get(a)) for a, b in PAIRS.values()]); V = {}
for a in A: n, d = a.split("=", 1); V[n] = np.array([row(get(f)) for f in sorted(glob.glob(d + "/pk_*.png")) if "export" not in f and "_deep" not in f])
sd = np.maximum(P.std(0, ddof=1), .04 * np.abs(P.mean(0)) + 1e-6); Z = {n: (v.mean(0) - P.mean(0)) / sd for n, v in V.items()}
use = [i for i, h in enumerate(H) if "holes" not in h or " p50" in h or " p60" in h]
for z in ZONES: print(z, {n: round(float(np.sqrt(np.mean(np.clip([q[i] for i in use if H[i].startswith(z)], -5, 5) ** 2))), 2) for n, q in Z.items()})
for i in use:
    if max(abs(q[i]) for q in Z.values()) >= 2: print(H[i].ljust(48), f"{P[:, i].min():8.2f} to {P[:, i].max():8.2f}", " ".join(f"{n} {v[:, i].mean():8.2f} ({Z[n][i]:5.1f})" for n, v in V.items()))
