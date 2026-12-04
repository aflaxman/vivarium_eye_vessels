"""The pieces with the role of the ring in every delivered network: are they one closed chain (test 44, target D6)?
And how far its nodes lie from the declared outline (test 44 asks: within 4 um)."""
import glob
import json

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

NET = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks"
for path in sorted(glob.glob(NET + "/eye*_nodes.parquet")):
    prefix = path[: -len("_nodes.parquet")]
    nodes = pd.read_parquet(path)
    seg = pd.read_parquet(prefix + "_segments.parquet", columns=["a", "b", "role", "bed"])
    meta = json.load(open(prefix + ".json"))
    a, b, role = seg["a"].to_numpy(), seg["b"].to_numpy(), seg["role"].to_numpy()
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    outline = np.array(meta["avascular_zone_outline_mm"])
    ang = np.arctan2(outline[:, 1], outline[:, 0]); order = np.argsort(ang); rad = np.hypot(*outline.T)[order]
    ring = role == 4
    rn = np.unique(np.r_[a[ring], b[ring]])
    deg = np.bincount(np.r_[a[ring], b[ring]], minlength=len(nodes))
    count, label = connected_components(coo_matrix((np.ones(ring.sum()), (a[ring], b[ring])), shape=(len(nodes), len(nodes))), directed=False)
    parts = [int((label[rn] == p).sum()) for p in np.unique(label[rn])]
    out_um = 1e3 * (np.hypot(x[rn], y[rn]) - np.interp(np.arctan2(y[rn], x[rn]), ang[order], rad, period=2 * np.pi))
    perimeter = np.hypot(*(outline - np.roll(outline, 1, axis=0)).T).sum()
    n_ring = max(24, int(round(perimeter / 0.010)))
    wiring = meta["growth"]["wiring"]
    print(f"{prefix.split('/')[-1]}: outline points {len(outline)}, mean radius {rad.mean():.3f} mm (least {rad.min():.3f}), chain nodes by rule {n_ring}; "
          f"ring pieces {int(ring.sum())}, nodes {len(rn)}, parts {sorted(parts, reverse=True)[:6]}, nodes with 1/2/3+ ring pieces "
          f"{int((deg == 1).sum())}/{int((deg == 2).sum())}/{int((deg >= 3).sum())}; from the outline um min {out_um.min():.2f} max {out_um.max():.2f}; "
          f"ring pieces taken out {wiring['ring_pieces_taken_out']}; bare tips left {wiring['tips_left_bare']}")
