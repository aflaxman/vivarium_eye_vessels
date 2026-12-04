"""The widest row within 0.8 mm of the fovea under a variant, and the same site's row in the unchanged table.
vwidest.py SEED VARIANT"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import vmeasure as m  # noqa: E402

seed, variant = int(sys.argv[1]), sys.argv[2]
u, x = m.Eye(seed, "U"), m.Eye(seed, variant)
for e, name in ((u, "U"), (x, variant)):
    d = m.nearest_point_distance(e.P, e.Q)
    near = np.flatnonzero(d <= 0.8)
    i = near[np.argmax(e.lumen[near])]
    row = e.rows[i]
    site, kind = int(e.site[row]), int(e.vtype[row])
    print(f"{name}: widest row within 0.8 mm: lumen {e.lumen[i]:.2f} um, {'artery' if kind == 1 else 'vein'}, site {site}, nearest point {d[i]:.3f} mm, flow in the table {e.nflow[row]:.4f}"
          + (f", flow of the site in the state {e.trees[kind]['flow'][site]:.4f}, parent in the state {e.trees[kind]['par'][site]}" if site >= 0 else " (a node the geometry inserted)"))
    if name != "U" and site >= 0:
        ru = np.flatnonzero((u.site == site) & (u.vtype == kind) & (u.parent >= 0))
        for r in ru:
            print(f"   the same site in U: lumen {2000 * u.radius[r]:.2f} um, flow in the table {u.nflow[r]:.4f}, flow in the state {u.trees[kind]['flow'][site]:.4f}, parent in the state {u.trees[kind]['par'][site]}; row moved {1000 * np.hypot(*(u.xy[r] - x.xy[row])):.1f} um")
        # the thin children of this site in the two states
        for e2, n2 in ((u, "U"), (x, variant)):
            t = e2.trees[kind]
            kids = np.flatnonzero(t["par"] == site)
            print(f"   children of the site in the state of {n2}: " + ", ".join(f"{k} ({t['flow'][k]:.3f})" for k in kids))
