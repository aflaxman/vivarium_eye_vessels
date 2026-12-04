import sys
import numpy as np, pandas as pd
A, B = sys.argv[1], sys.argv[2]
pts = [tuple(float(v) for v in s.split(",")) for s in sys.argv[3:]]
na, nb = pd.read_parquet(A + "_nodes.parquet"), pd.read_parquet(B + "_nodes.parquet")
sa, sb = pd.read_parquet(A + "_segments.parquet"), pd.read_parquet(B + "_segments.parquet")
print(list(na.columns), list(sa.columns))
from scipy.spatial import cKDTree
for (px, py) in pts:
    for name, n, s in (("A", na, sa), ("B", nb, sb)):
        d = np.hypot(n["x"] - px, n["y"] - py)
        near = n[d < 0.012]
        ids = set(near.index)
        deg = pd.concat([s["a"], s["b"]]).value_counts()
        print(name, (px, py))
        for i, r in near.iterrows():
            segs = s[(s["a"] == i) | (s["b"] == i)]
            print(f"    node {i} x {r['x']:.6f} y {r['y']:.6f} z {1e3 * r['depth']:.3f} um deg {int(deg.get(i, 0))} beds {sorted(set(segs['bed']))} roles {sorted(set(segs['role']))} links {sorted(set(segs['link']))[:4]}")
