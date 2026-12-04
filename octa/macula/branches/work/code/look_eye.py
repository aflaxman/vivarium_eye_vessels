"""Where the kept vessels of an eye lie at a cut and how far the tissue is from them."""
import os, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import grow
grow.CACHE = Path(os.environ["BRANCHES_EYES"])
from plan import eye_plan

seed = int(sys.argv[1])
plan = eye_plan(seed)
tr = plan["traits"]
x, y, par, rad, vt, flow = plan["x"], plan["y"], plan["parent"], plan["radius"], plan["vtype"], plan["engine_flow"]
print({k: (round(float(v), 4) if np.isscalar(v) else v) for k, v in tr.items() if k in ("caliber", "vein_to_artery", "lumen_um", "disc", "disc_radius", "free_zone_um", "blood_flow_ul_min")})
e_ = plan["state"]["anat"]["eye"]; print(e_); cal = np.where(vt == 2, e_["caliber"] * e_["vein_to_artery"], e_["caliber"])
avg = 2000 * rad / cal
state = plan["state"]
pts = state["pts"]
print("sites", len(pts), "rows", len(x), "terminals", len(plan["terminals"]))
r = np.hypot(x, y)
inf = (np.abs(x) < 1.5) & (np.abs(y) < 1.5)
ring = (r > 0.5) & (r < 1.4)
# site spacing in the field
ps = pts[(np.abs(pts[:, 0]) < 1.5) & (np.abs(pts[:, 1]) < 1.5)]
d, _ = cKDTree(ps).query(ps, k=2)
print("sites in 3 mm field", len(ps), "per mm2", len(ps) / 9.0, "nearest-neighbour", np.median(d[:, 1]))
term = plan["terminals"]
for t, name in ((1, "art"), (2, "ven")):
    k = term[(vt[term] == t)]
    k = k[inf[k]]
    print(name, "terminals per mm2 in field", len(k) / 9.0, "avg lumen at tips: median", np.median(avg[k]), "min", avg[k].min(), "max", avg[k].max())
# relation flow / avg lumen
for q in (0.1, 0.205, 0.3, 0.485, 0.8, 1.5):
    k = np.flatnonzero((np.abs(flow - q) < 0.03 * q) & (par >= 0))
    if len(k):
        print("flow", q, "avg lumen art", np.median(avg[k][vt[k] == 1]) if (vt[k] == 1).any() else None, "ven", np.median(avg[k][vt[k] == 2]) if (vt[k] == 2).any() else None)
has = par >= 0
seglen = np.zeros(len(x)); seglen[has] = np.hypot(x[has] - x[par[has]], y[has] - y[par[has]])
grid = np.stack(np.meshgrid(np.linspace(-1.5, 1.5, 121), np.linspace(-1.5, 1.5, 121)), -1).reshape(-1, 2)
gr = np.hypot(grid[:, 0], grid[:, 1])
for cut in (15.0, 18.0, 20.0, 23.5):
    kept = (avg >= cut) | ~has
    # kept must be closed upward
    bad = has & kept & ~kept[np.maximum(par, 0)]
    print(f"\ncut {cut}: kept rows {kept.sum()} (in field {int((kept & inf).sum())}), rows kept whose parent is not: {int(bad.sum())}")
    for t, name in ((1, "art"), (2, "ven")):
        k = np.flatnonzero(kept & (vt == t) & has)
        klen_ring = seglen[k][ring[k]].sum() / (np.pi * (1.4**2 - 0.5**2))
        mids = np.column_stack([x[k], y[k]])
        dd, _ = cKDTree(mids).query(grid)
        # kept tips: kept nodes without kept children
        nk = np.zeros(len(x), int); np.add.at(nk, par[has & kept], 1)
        tips = np.flatnonzero(kept & (vt == t) & (nk == 0) & has)
        tips_f = tips[inf[tips]]
        # removed subtrees hanging on kept nodes
        top = np.flatnonzero(has & ~kept & kept[np.maximum(par, 0)] & (vt == t))
        top_f = top[inf[par[top]]]
        sel = lambda lo, hi: (gr >= lo) & (gr < hi)
        print(f"  {name}: kept length in ring {klen_ring:.2f} mm/mm2; kept tips in field {len(tips_f)}; removed subtrees hanging in field {len(top_f)}, their flow median {np.median(flow[top_f]):.3f} max {flow[top_f].max():.3f} sum {flow[top_f].sum():.2f} mm2;"
              f" distance grid->kept: r<0.5 med {np.median(dd[sel(0,0.5)]):.2f} | 0.5-1.0 med {np.median(dd[sel(0.5,1.0)]):.2f} p95 {np.percentile(dd[sel(0.5,1.0)],95):.2f} | 1.0-1.5 med {np.median(dd[sel(1.0,1.5)]):.2f} p95 {np.percentile(dd[sel(1.0,1.5)],95):.2f} | field max {dd.max():.2f}")
        # crossing counts on circles
        for rc in (0.6, 0.8, 1.0, 1.2, 1.5):
            c = np.sum((r[k] - rc) * (r[par[k]] - rc) < 0)
            print(f"     across {rc} mm: {c}", end="")
        print()
