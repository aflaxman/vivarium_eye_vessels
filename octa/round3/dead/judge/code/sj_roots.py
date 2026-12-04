"""Why does a vessel on a way by the graph carry nothing in the second judge's solve? For every arterial root of a
network (a node of a drawn artery, and of no drawn vein, at which a vessel that is not drawn hangs: flow_solve.py):
how many points of the solve's grid of 20 um over what is saved are nearer to it than to any other arterial root (a
root with none receives no inflow), and how far the nearest other root is.

    python sj_roots.py PREFIX OUT.json [X,Y ...]     (places to report by themselves)
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

prefix, out = sys.argv[1], sys.argv[2]
places = [tuple(float(v) for v in p.split(",")) for p in sys.argv[3:]]
nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); seg = pd.read_parquet(f"{prefix}_segments.parquet"); meta = json.loads(Path(f"{prefix}.json").read_text())
idx = pd.Index(nodes.index); a = idx.get_indexer(seg["a"].to_numpy()); b = idx.get_indexer(seg["b"].to_numpy())
x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
role, kind = seg["role"].to_numpy(), seg["kind"].to_numpy()
n = len(nodes)
def mark(sel):
    m = np.zeros(n, bool); m[a[sel]] = True; m[b[sel]] = True; return m
on_art, on_vein, touched = mark((role == 0) & (kind == 1)), mark((role == 0) & (kind == 2)), mark(role != 0)
root = np.flatnonzero(touched & on_art & ~on_vein)
(cx, cy), side, margin = meta["field"]["centre"], meta["field"]["side"], meta["field"]["margin"]
s = side / 2 + margin
g = np.arange(-s + 0.01, s, 0.02)
gx, gy = np.meshgrid(cx + g, cy + g)
grid = np.column_stack([gx.ravel(), gy.ravel()])
rxy = np.column_stack([x[root], y[root]])
_, nearest = cKDTree(rxy).query(grid)
cells = np.bincount(nearest, minlength=len(root))
dd, _ = cKDTree(rxy).query(rxy, k=2)
inside = (np.abs(rxy[:, 0] - cx) <= side / 2) & (np.abs(rxy[:, 1] - cy) <= side / 2)
res = {"prefix": prefix, "arterial_roots": int(len(root)), "roots_in_the_field_proper": int(inside.sum()),
       "roots_without_a_grid_point (no inflow in the solve)": int((cells == 0).sum()), "of_these_in_the_field_proper": int(((cells == 0) & inside).sum()),
       "their_distance_to_the_nearest_other_root_um (median, largest)": [round(1000 * float(np.median(dd[cells == 0, 1])), 1), round(1000 * float(dd[cells == 0, 1].max()), 1)] if (cells == 0).any() else None,
       "all_roots_distance_to_the_nearest_other_root_um (median)": round(1000 * float(np.median(dd[:, 1])), 1), "places": []}
for px, py in places:
    k = int(np.argmin(np.hypot(rxy[:, 0] - px, rxy[:, 1] - py)))
    res["places"].append({"asked": [px, py], "root_xy": [round(float(rxy[k, 0]), 4), round(float(rxy[k, 1]), 4)], "off_um": round(1000 * float(np.hypot(rxy[k, 0] - px, rxy[k, 1] - py)), 1),
                          "grid_points_nearest_to_it": int(cells[k]), "nearest_other_root_um": round(1000 * float(dd[k, 1]), 1)})
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res))
