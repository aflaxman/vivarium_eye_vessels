"""What a delivered network of the prototype holds, beside what the text of version 3 says of it."""
import json
import sys

import numpy as np
import pandas as pd

NET = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks"
seed = sys.argv[1]
prefix = f"{NET}/eye{seed}_3mm_fovea"
nodes = pd.read_parquet(prefix + "_nodes.parquet")
seg = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
grid = np.load(prefix + "_layers.npz")
print("nodes", nodes.shape, list(nodes.columns), nodes.index.name, {c: str(nodes[c].dtype) for c in nodes.columns})
print("segments", seg.shape, {c: str(seg[c].dtype) for c in seg.columns})
print("meta keys", list(meta.keys()))
print("field", meta["field"], "built", meta["built"])
print("layers", {k: (grid[k].shape, str(grid[k].dtype)) for k in grid.files})
print("grid x from", grid["x"][0], "to", grid["x"][-1], "step", np.diff(grid["x"]).min(), np.diff(grid["x"]).max())
k = grid["x"] / 0.02
print("grid x as multiples of 0.02: largest distance from a whole number", np.abs(k - np.rint(k)).max())
role = seg["role"].to_numpy()
print("pieces by role", dict(zip(*np.unique(role, return_counts=True))))
print("pieces by (role, bed)", {(int(r), int(b)): int(c) for (r, b), c in seg.groupby(["role", "bed"]).size().items()})
print("pieces by (role, kind)", {(int(r), int(b)): int(c) for (r, b), c in seg.groupby(["role", "kind"]).size().items()})
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
# the outline of the description against the chain of the ring
outline = np.array(meta["avascular_zone_outline_mm"])
print("avascular_zone_outline_mm: points", len(outline), "mean radius", np.hypot(*outline.T).mean())
ring = role == 4
ring_nodes = np.unique(np.r_[a[ring], b[ring]])
deg = np.bincount(np.r_[a[ring], b[ring]], minlength=len(nodes))
print("pieces of the role of the ring", int(ring.sum()), "their nodes", len(ring_nodes),
      "nodes with 1 / 2 / 3+ ring pieces", int((deg == 1).sum()), int((deg == 2).sum()), int((deg >= 3).sum()))
# connected parts of the ring pieces
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
m = coo_matrix((np.ones(ring.sum()), (a[ring], b[ring])), shape=(len(nodes), len(nodes)))
count, label = connected_components(m, directed=False)
parts = np.unique(label[ring_nodes])
sizes = sorted((int((label[ring_nodes] == p).sum()) for p in parts), reverse=True)
print("connected parts of the ring pieces", len(parts), "nodes in each (largest first)", sizes[:10])
rr = np.hypot(nodes["x"].to_numpy()[ring_nodes], nodes["y"].to_numpy()[ring_nodes])
ang = np.arctan2(outline[:, 1], outline[:, 0]); order = np.argsort(ang)
line = np.interp(np.arctan2(nodes["y"].to_numpy()[ring_nodes], nodes["x"].to_numpy()[ring_nodes]), ang[order], np.hypot(*outline.T)[order], period=2 * np.pi)
out_um = 1e3 * (rr - line)
print("ring nodes: mm outside the declared outline (um): min %.2f median %.2f max %.2f; farther than 4 um: %d" % (out_um.min(), np.median(out_um), out_um.max(), int((np.abs(out_um) > 4).sum())))
# the order of nodes and of segments
xyz = np.rint(1e6 * nodes[["x", "y", "depth"]].to_numpy())
order_ok = np.all(np.lexsort((xyz[:, 2], xyz[:, 1], xyz[:, 0])) == np.arange(len(nodes)))
print("nodes in the order of (x, y, depth) rounded to 1 nm:", bool(order_ok))
print("segments with a < b:", float((a < b).mean()), "sorted by (a, b):", bool(np.all(np.lexsort((b, a)) == np.arange(len(a)))))
mx, my = 0.5 * (nodes["x"].to_numpy()[a] + nodes["x"].to_numpy()[b]), 0.5 * (nodes["y"].to_numpy()[a] + nodes["y"].to_numpy()[b])
print("middles of pieces: x from %.6f to %.6f, y from %.6f to %.6f" % (mx.min(), mx.max(), my.min(), my.max()))
print("unit: -1 for", int((seg["unit"] < 0).sum()), "pieces; by role with a unit", dict(zip(*np.unique(role[seg["unit"].to_numpy() >= 0], return_counts=True))))
print("growth keys", list(meta["growth"].keys()))
print("wiring", json.dumps(meta["growth"]["wiring"])[:1500])
print("units: first", meta["units"][0], "count", len(meta["units"]))
print("crossings", len(meta["crossings"]), meta["crossings"][:1])
print("traits keys", list(meta["traits"].keys()))
print("anat keys", list(meta["anat"].keys()))
