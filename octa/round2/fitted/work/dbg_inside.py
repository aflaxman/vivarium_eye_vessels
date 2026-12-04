import sys
import numpy as np
import interchange as ix
sys.path.insert(0, "../proto")
from write_measured import radius_at
for seed in (6001,):
    nodes, seg, meta = ix.load("n6001_3")
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    planned = np.array(meta["avascular_zone_planned_mm"]); ring = np.array(meta["avascular_zone_outline_mm"])
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    out = np.hypot(mx, my) - radius_at(planned, np.arctan2(my, mx))
    print(seed, "ring radius: planned", np.hypot(*planned.T).mean().round(3), "written", np.hypot(*ring.T).mean().round(3), "ring pieces", len(ring))
    for lim in (-0.003, -0.02, -0.05):
        sel = out < lim
        print("  pieces more than", -1e3 * lim, "um inside the planned outline, by (bed, role):", seg[sel].groupby(["bed", "role"]).size().to_dict())
    rr = np.hypot(*ring.T) - radius_at(planned, np.arctan2(ring[:, 1], ring[:, 0]))
    print("  ring pieces relative to the planned outline (um): min %.1f median %.1f p90 %.1f max %.1f" % tuple(1e3 * np.percentile(rr, [0, 50, 90, 100])))
