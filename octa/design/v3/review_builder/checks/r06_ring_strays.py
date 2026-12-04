"""How many pieces with the role of the ring are no pieces of the laid chain (eyes with a small zone), and what
growth reports of fusions (pieces of up to 24 um, which the courses cut in two)."""
import json

import numpy as np
import pandas as pd

NET = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks"
for seed in range(6001, 6009):
    prefix = f"{NET}/eye{seed}_3mm_fovea"
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    seg = pd.read_parquet(prefix + "_segments.parquet", columns=["a", "b", "role", "bed", "radius"])
    meta = json.load(open(prefix + ".json"))
    a, b, role = seg["a"].to_numpy(), seg["b"].to_numpy(), seg["role"].to_numpy()
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    outline = np.array(meta["avascular_zone_outline_mm"])
    ang = np.arctan2(outline[:, 1], outline[:, 0]); order = np.argsort(ang); rad = np.hypot(*outline.T)[order]
    out = lambda i: 1e3 * (np.hypot(x[i], y[i]) - np.interp(np.arctan2(y[i], x[i]), ang[order], rad, period=2 * np.pi))
    ring = np.flatnonzero(role == 4)
    far = (np.abs(out(a[ring])) > 6.0) | (np.abs(out(b[ring])) > 6.0)
    g = meta["growth"]
    fused = {k: g[k]["fused"] for k in ("svp", "icp", "dcp")}
    kept = {k: g[k]["pieces_kept"] for k in ("svp", "icp", "dcp")}
    four = {k: g[k]["junctions_four_or_more"] for k in ("svp", "icp", "dcp")}
    print(f"eye {seed}: mean radius of the outline {rad.mean():.3f} mm; pieces of the role of the ring {len(ring)}, "
          f"of them with an end farther than 6 um from the declared outline {int(far.sum())}; tips fused {fused}; pieces kept {kept}; junctions of four or more left {four}")
