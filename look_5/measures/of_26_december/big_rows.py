"""big_rows.py: the rows of big_len.py picture by picture, for the ranges: python big_rows.py NAME=FOLDER ..."""
import sys, glob
A = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from big_len import row, H, get, PAIRS
print("published", list(PAIRS))
S = {"published": np.array([row(get(v[0])) for v in PAIRS.values()])}
for a in A:
    n, d = a.split("=", 1); S[n] = np.array([row(get(f)) for f in sorted(glob.glob(d + "/pk_*.png")) if "export" not in f and "_deep" not in f])
for i, h in enumerate(H):
    print(h.ljust(28), " | ".join(f"{n}: {v[:, i].min():.3f} to {v[:, i].max():.3f} (mean {v[:, i].mean():.3f}, n {len(v)})" for n, v in S.items()))
