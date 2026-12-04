"""Check K5: are the pieces with the role of the ring (prototype role 4) in the delivered networks one closed chain,
and are they the laid chain of 3.2, step 4? Reads files only."""
import json
import sys

import numpy as np
import pandas as pd

net = sys.argv[1]
for eye in sys.argv[2:]:
    nodes = pd.read_parquet(f"{net}/eye{eye}_3mm_fovea_nodes.parquet")
    seg = pd.read_parquet(f"{net}/eye{eye}_3mm_fovea_segments.parquet")
    meta = json.load(open(f"{net}/eye{eye}_3mm_fovea.json"))
    ring = np.array(meta["avascular_zone_outline_mm"])
    chord = np.hypot(*(ring - np.roll(ring, 1, axis=0)).T).sum()
    n_ring = max(24, int(round(chord / 0.010)))
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    r4 = seg[seg["role"] == 4]
    a, b = r4["a"].to_numpy(), r4["b"].to_numpy()
    deg = np.bincount(np.r_[a, b], minlength=len(nodes))
    used = np.flatnonzero(deg)
    # the declared outline as a line, and how far outside it each node of a ring piece lies
    ang = np.arctan2(ring[:, 1], ring[:, 0])
    order = np.argsort(ang)
    line_a = np.r_[ang[order][-1] - 2 * np.pi, ang[order], ang[order][0] + 2 * np.pi]
    line_r = np.r_[np.hypot(*ring[order].T)[-1], np.hypot(*ring[order].T), np.hypot(*ring[order].T)[0]]
    out = np.hypot(x[used], y[used]) - np.interp(np.arctan2(y[used], x[used]), line_a, line_r)
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    print(f"eye {eye}: perimeter of the declared outline {chord:.4f} mm -> the chain has {n_ring} nodes and {n_ring} pieces; "
          f"pieces of role 4 in the file: {len(r4)}; their nodes: {len(used)}, with 1 / 2 / 3 such pieces: "
          f"{int((deg[used] == 1).sum())} / {int((deg[used] == 2).sum())} / {int((deg[used] >= 3).sum())}")
    print(f"   nodes of role-4 pieces lie {1e3 * out.min():.2f} to {1e3 * out.max():.2f} um outside the declared outline; "
          f"farther than 4 um outside: {int((out > 0.004).sum())}; role-4 pieces longer than 11 um: {int((length > 0.011).sum())}, "
          f"shorter than 9 um: {int((length < 0.009).sum())}; links (prototype's numbering of strands) among them: {r4['link'].nunique()}")
