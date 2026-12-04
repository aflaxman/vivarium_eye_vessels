"""Check C32: "No capillary of the bed crosses another in plan without a junction" (3.2, step 8; 3.1, step 9b: three passes,
pairs looked for among pieces whose middles are nearer than 0.02 mm). Count what is left in the finished graph of a field."""
import os
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import grow

grow.CACHE = Path(os.environ["REVIEW"]) / "work" / "cache"
import assemble as A
import beds as B

for seed in [int(s) for s in sys.argv[1:]]:
    out = A.make(seed, (0.0, 0.0), 3.0, 0.4)["out"]
    net = out["net"]
    L = net.links
    x, y = net.x, net.y
    x0, y0, x1, y1 = out["save_box"]
    for bed in (1, 2, 3):
        sel = np.flatnonzero((L["bed"] == bed) & (L["role"] != B.TREE))
        ea, eb = L["a"][sel], L["b"][sel]
        mx, my = 0.5 * (x[ea] + x[eb]), 0.5 * (y[ea] + y[eb])
        length = np.hypot(x[ea] - x[eb], y[ea] - y[eb])
        counts = {}
        for reach in (0.02, 0.05):
            pairs = cKDTree(np.column_stack([mx, my])).query_pairs(reach, output_type="ndarray")
            i, j = pairs[:, 0], pairs[:, 1]
            apart = (ea[i] != ea[j]) & (ea[i] != eb[j]) & (eb[i] != ea[j]) & (eb[i] != eb[j])
            i, j = i[apart], j[apart]
            x1_, y1_, x2_, y2_ = x[ea[i]], y[ea[i]], x[eb[i]], y[eb[i]]
            x3_, y3_, x4_, y4_ = x[ea[j]], y[ea[j]], x[eb[j]], y[eb[j]]
            den = (x2_ - x1_) * (y4_ - y3_) - (y2_ - y1_) * (x4_ - x3_)
            den = np.where(np.abs(den) < 1e-18, np.nan, den)
            u = ((x3_ - x1_) * (y4_ - y3_) - (y3_ - y1_) * (x4_ - x3_)) / den
            v = ((x3_ - x1_) * (y2_ - y1_) - (y3_ - y1_) * (x2_ - x1_)) / den
            hit = (u > 1e-9) & (u < 1 - 1e-9) & (v > 1e-9) & (v < 1 - 1e-9)
            cx, cy = x1_[hit] + u[hit] * (x2_[hit] - x1_[hit]), y1_[hit] + u[hit] * (y2_[hit] - y1_[hit])
            saved = (cx >= x0) & (cx <= x1) & (cy >= y0) & (cy <= y1)
            far = np.hypot(mx[i[hit]] - mx[j[hit]], my[i[hit]] - my[j[hit]])
            counts[reach] = (int(hit.sum()), int(saved.sum()), float(far.max()) if hit.any() else 0.0, float(np.maximum(length[i[hit]], length[j[hit]]).max()) if hit.any() else 0.0)
        print(f"eye {seed} bed {bed}: {len(sel)} vessels between two nodes in plan; pairs that cross without a node, middles within 0.02 mm: {counts[0.02][0]} ({counts[0.02][1]} in what is saved);"
              f" within 0.05 mm: {counts[0.05][0]} ({counts[0.05][1]} in what is saved), their middles up to {1e3 * counts[0.05][2]:.1f} um apart, the longer piece up to {1e3 * counts[0.05][3]:.1f} um")
