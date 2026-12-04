import sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import same_place as sp
small, ms = sp.pieces(sys.argv[1]); large, ml = sp.pieces(sys.argv[2])
(cx, cy), side = ms["field"]["centre"], ms["field"]["side"]
def lost(a, b):
    inside = (a[["xa", "xb"]].min(axis=1) >= cx - side/2) & (a[["xa", "xb"]].max(axis=1) <= cx + side/2) & (a[["ya", "yb"]].min(axis=1) >= cy - side/2) & (a[["ya", "yb"]].max(axis=1) <= cy + side/2)
    s = a[inside.to_numpy()].reset_index(drop=True)
    d, _ = cKDTree(sp.keys(b)).query(sp.keys(s), distance_upper_bound=1e-3)
    return s[~(d <= sp.TOLERANCE)]
for name, (a, b) in (("only in small", (small, large)), ("only in large", (large, small))):
    l = lost(a, b)
    l = l.assign(mx=(0.5 * (l.xa + l.xb)).round(2), my=(0.5 * (l.ya + l.yb)).round(2))
    g = l.groupby(["mx", "my", "bed", "role", "kind"]).agg(n=("radius", "size"), lumen=("radius", lambda r: round(2e3 * r.mean(), 2))).reset_index()
    print(name, len(l)); print(g.to_string(index=False))
