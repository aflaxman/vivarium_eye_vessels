"""Are two saved networks the same, column by column? jb_same.py PREFIX_A PREFIX_B  (columns that only one has are named, not compared)."""
import hashlib, sys
import numpy as np
import pandas as pd

pa, pb = sys.argv[1], sys.argv[2]
out = []
same_all = True
for tail in ("_nodes.parquet", "_segments.parquet"):
    A, B = pd.read_parquet(pa + tail), pd.read_parquet(pb + tail)
    both = [c for c in A.columns if c in B.columns]
    only = sorted(set(A.columns) ^ set(B.columns))
    if len(A) != len(B):
        out.append(f"{tail}: {len(A)} rows against {len(B)}")
        same_all = False
        continue
    bad = []
    for c in both:
        u, v = A[c].to_numpy(), B[c].to_numpy()
        eq = (u == v) | ((u != u) & (v != v)) if u.dtype.kind == "f" else (u == v)
        if not eq.all():
            bad.append(f"{c}: {int((~eq).sum())} rows differ")
    out.append(f"{tail}: {len(A)} rows, {len(both)} columns in both: " + ("EQUAL" if not bad else "; ".join(bad)) + (f"; only in one: {only}" if only else ""))
    same_all &= not bad
    with open(pa + tail, "rb") as f, open(pb + tail, "rb") as g:
        out.append("   bytes " + ("equal" if hashlib.md5(f.read()).hexdigest() == hashlib.md5(g.read()).hexdigest() else "differ"))
la, lb = np.load(pa + "_layers.npz"), np.load(pb + "_layers.npz")
lay = all(np.array_equal(la[k], lb[k], equal_nan=True) for k in la.files) and sorted(la.files) == sorted(lb.files)
out.append("_layers.npz: " + ("EQUAL" if lay else "DIFFER"))
print(("SAME  " if same_all and lay else "NOT THE SAME  ") + pa.split("/")[-1] + " | " + pb.split("/")[-1])
print("\n".join("   " + o for o in out))
