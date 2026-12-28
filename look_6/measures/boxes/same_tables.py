"""Are the node and segment tables of the two halos the same in every column (names of strands and
pathways among them), and the layer grids?"""
import pickle

import fields_of as f
from build_all import TWELVE

np = f.np
for seed, centre, side in TWELVE:
    nets = [pickle.load(open(f"{f.OUT}/{f.name_of(seed, centre, side, h)}.pkl", "rb"))["net"] for h in (1.5, 2.0)]
    told = []
    for k, tag in ((0, "nodes"), (1, "segments")):
        p, q = nets[0][k], nets[1][k]
        if len(p) != len(q):
            told.append(f"{tag}: {len(p)} and {len(q)} rows")
            continue
        other = {c: int((~((p[c].to_numpy() == q[c].to_numpy()) | (p[c].isna().to_numpy() & q[c].isna().to_numpy()))).sum()) for c in p.columns}
        told.append(f"{tag} " + (", ".join(f"{c} {n}" for c, n in other.items() if n) or "the same"))
    grid = all(np.array_equal(nets[0][3][k], nets[1][3][k], equal_nan=True) for k in nets[0][3])
    print(f.name_of(seed, centre, side, 0)[:-3], ";", "; ".join(told), "; grid", "the same" if grid else "other")
