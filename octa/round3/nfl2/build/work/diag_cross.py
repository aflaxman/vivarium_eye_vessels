"""diag_cross.py PREFIX: pieces of the bed (label 0, not drawn) that cross en face with less than the two radii between the centres
in depth and share no node: what the two pieces are (a piece of a capillary runs along the fibre axis, a join does not)."""
import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

prefix = sys.argv[1]
nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
seg = pd.read_parquet(f"{prefix}_segments.parquet")
index = pd.Index(nodes.index)
k = np.flatnonzero((seg["bed"].to_numpy() == 0) & (seg["role"].to_numpy() != 0))
a, b = index.get_indexer(seg["a"].to_numpy()[k]), index.get_indexer(seg["b"].to_numpy()[k])
xyz = nodes[["x", "y", "depth"]].to_numpy(float)
pa, pb, r = xyz[a], xyz[b], seg["radius"].to_numpy(float)[k]
mid = 0.5 * (pa + pb)[:, :2]
pairs = cKDTree(mid).query_pairs(0.012, output_type="ndarray")
i, j = pairs[:, 0], pairs[:, 1]
share = (a[i] == a[j]) | (a[i] == b[j]) | (b[i] == a[j]) | (b[i] == b[j])
i, j = i[~share], j[~share]
d1, d2, w = pb[i, :2] - pa[i, :2], pb[j, :2] - pa[j, :2], pa[j, :2] - pa[i, :2]
den = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
ok = np.abs(den) > 1e-15
s = np.where(ok, (w[:, 0] * d2[:, 1] - w[:, 1] * d2[:, 0]) / np.where(ok, den, 1), -1)
t = np.where(ok, (w[:, 0] * d1[:, 1] - w[:, 1] * d1[:, 0]) / np.where(ok, den, 1), -1)
cross = ok & (s > 0) & (s < 1) & (t > 0) & (t < 1)
zi, zj = pa[i, 2] + s * (pb[i, 2] - pa[i, 2]), pa[j, 2] + t * (pb[j, 2] - pa[j, 2])
hit = cross & (np.abs(zi - zj) < r[i] + r[j])
ang = lambda d: np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 180  # noqa: E731
for u, v in zip(i[hit], j[hit]):
    print(f"  at ({mid[u, 0]:.4f}, {mid[u, 1]:.4f}): directions {ang(d1[i == u][:1])[0] if False else np.degrees(np.arctan2(*(pb[u, :2] - pa[u, :2])[::-1])) % 180:.0f} and {np.degrees(np.arctan2(*(pb[v, :2] - pa[v, :2])[::-1])) % 180:.0f} degrees, lengths {1e3 * np.hypot(*(pb[u, :2] - pa[u, :2])):.1f} and {1e3 * np.hypot(*(pb[v, :2] - pa[v, :2])):.1f} um")
print("crossings at one depth, bed with itself:", int(hit.sum()), "of", len(k), "pieces")
