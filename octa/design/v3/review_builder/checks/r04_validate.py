"""Does interchange.validate of the base accept what the prototype writes?

1. The delivered files as they are.
2. The delivered network turned into the tables of format version 1 by a converter that holds no rule of the
   pattern: roles by the table of section 1.3 of version 3 (the base's constants are replaced IN THIS PROCESS only;
   nothing of the worktree is written), tree_node and tree_segment found again from the cached node table,
   `link` as `strand`, `unit` as `pathway`, nodes and segments in the order of the format.
"""
import json
import pickle
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import interchange as ix

OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
seed = int(sys.argv[1])
name = sys.argv[2] if len(sys.argv) > 2 else "3mm_fovea"
prefix = f"{OCTA}/round3/combined/networks/eye{seed}_{name}"
nodes = pd.read_parquet(prefix + "_nodes.parquet")
seg = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))

print("== 1. the delivered files as they are")
try:
    ix.load(prefix)
    print("   load: accepted")
except Exception as error:  # noqa: BLE001
    print("   load:", type(error).__name__, str(error)[:300])
try:
    ix.validate(nodes, seg, meta)
    print("   validate: accepted")
except Exception as error:  # noqa: BLE001
    print("   validate:", type(error).__name__, str(error)[:300])

print("== 2. converted, with the roles of section 1.3")
A, V, C = 1, 2, 3
TABLE = (
    ("drawn vessel", (A, V), (1,)), ("drawn vessel of a twig", (A, V), (1,)), ("arteriole of a bed", (A,), (0, 1, 2, 3)),
    ("venule of a bed", (V,), (0, 1, 2, 3)), ("arteriole between beds", (A,), (4,)), ("venule between beds", (V,), (4,)),
    ("collecting venule of the deep bed", (V,), (3,)), ("capillary of a bed", (C,), (1, 2, 3)), ("terminal ring", (C,), (1,)),
    ("innermost capillary of a deeper bed", (C,), (2, 3)), ("radial capillary of the nerve fibre layer", (C,), (0,)),
    ("capillary between beds", (C,), (4,)),
)
ix.ROLES = tuple(row[0] for row in TABLE)
ix.ROLE_KINDS = tuple(row[1] for row in TABLE)
ix.ROLE_BEDS = tuple(row[2] for row in TABLE)
ix.PATHWAY_ROLES = (1, 2, 3, 4, 5, 6)
ix.RING_ROLE = 8
MAP = np.array([0, 2, 3, 7, 8, 6, 4, 5, 11, 10, 9])

with open(f"{OCTA}/round3/combined/cache/eye{seed}.pkl", "rb") as handle:
    state, table = pickle.load(handle)
tx, ty = table["x"].to_numpy(), table["y"].to_numpy()
parent = table["parent"].to_numpy().astype(np.int64)
tradius, tvtype = table["radius"].to_numpy(), table["vtype"].to_numpy()
n_rows = len(table)
children = np.bincount(parent[parent >= 0], minlength=n_rows)
# twigs as the code has them (the terminal and, upward, every parent that has one child and is no root)
twig_of = np.full(n_rows, -1, np.int64)
topmost = np.zeros(n_rows, bool)
for t in np.flatnonzero((children == 0) & (parent >= 0)):
    node = t
    twig_of[t] = t
    while parent[node] >= 0 and children[parent[node]] == 1 and parent[parent[node]] >= 0:
        node = parent[node]
        twig_of[node] = t
    topmost[node] = True

x, y, depth = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b = seg["a"].to_numpy().copy(), seg["b"].to_numpy().copy()
role_p = seg["role"].to_numpy()
drawn = role_p == 0
# the row on whose segment every drawn piece lies: by its middle, its radius and its type
rows = np.flatnonzero(parent >= 0)
sx0, sy0, sx1, sy1 = tx[parent[rows]], ty[parent[rows]], tx[rows], ty[rows]
length = np.hypot(sx1 - sx0, sy1 - sy0)
tree = cKDTree(np.column_stack([0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1)]))
d_idx = np.flatnonzero(drawn)
mx, my = 0.5 * (x[a[d_idx]] + x[b[d_idx]]), 0.5 * (y[a[d_idx]] + y[b[d_idx]])
tree_segment = np.full(len(seg), -1, np.int64)
unfound = 0
radius_p, kind_p = seg["radius"].to_numpy(), seg["kind"].to_numpy()
near = tree.query_ball_point(np.column_stack([mx, my]), 0.5 * length.max() + 1e-6)
for k, found in zip(d_idx, near):
    found = np.asarray(found, np.int64)
    px, py = 0.5 * (x[a[k]] + x[b[k]]), 0.5 * (y[a[k]] + y[b[k]])
    ux, uy = (sx1[found] - sx0[found]) / np.maximum(length[found], 1e-12), (sy1[found] - sy0[found]) / np.maximum(length[found], 1e-12)
    along = (px - sx0[found]) * ux + (py - sy0[found]) * uy
    off = np.abs(-(px - sx0[found]) * uy + (py - sy0[found]) * ux)
    ok = (off < 1e-9) & (along > -1e-9) & (along < length[found] + 1e-9) & (tradius[rows[found]] == radius_p[k]) & (tvtype[rows[found]] == kind_p[k])
    if ok.sum() != 1:
        unfound += 1
        continue
    r = rows[found[ok][0]]
    tree_segment[k] = r
    # from the side of the parent (a) to the side of the row (b)
    ta = (x[a[k]] - tx[parent[r]]) * (tx[r] - tx[parent[r]]) + (y[a[k]] - ty[parent[r]]) * (ty[r] - ty[parent[r]])
    tb = (x[b[k]] - tx[parent[r]]) * (tx[r] - tx[parent[r]]) + (y[b[k]] - ty[parent[r]]) * (ty[r] - ty[parent[r]])
    if ta > tb:
        a[k], b[k] = b[k], a[k]
print(f"   drawn pieces {len(d_idx)}; without exactly one segment of the node table under them: {unfound}")
# the row of the node table that a node is: the far end of a piece that ends where its row is
tree_node = np.full(len(nodes), -1, np.int64)
ends_row = d_idx[(x[b[d_idx]] == tx[np.maximum(tree_segment[d_idx], 0)]) & (y[b[d_idx]] == ty[np.maximum(tree_segment[d_idx], 0)]) & (tree_segment[d_idx] >= 0)]
tree_node[b[ends_row]] = tree_segment[ends_row]
starts = d_idx[(tree_segment[d_idx] >= 0)]
at_parent = starts[(x[a[starts]] == tx[parent[tree_segment[starts]]]) & (y[a[starts]] == ty[parent[tree_segment[starts]]])]
tree_node[a[at_parent]] = parent[tree_segment[at_parent]]

role = MAP[role_p]
on_twig = drawn & (tree_segment >= 0)
on_twig[on_twig] = (twig_of[tree_segment[on_twig]] >= 0) & ~topmost[tree_segment[on_twig]]
role[on_twig] = 1
unit = seg["unit"].to_numpy().astype(np.int64)
pathway = np.where(np.isin(role, (2, 3, 4, 5, 6)), unit, -1)
pathway[on_twig] = twig_of[tree_segment[on_twig]]
print("   pieces of the roles 2 to 6 without a pathway (allowed by 1.3):", {int(r): int(((role == r) & (pathway < 0)).sum()) for r in (2, 3, 4, 5, 6)})
print("   pieces of the roles 7 to 11 with a unit in the prototype's file:", int((np.isin(role, (7, 8, 9, 10, 11)) & (unit >= 0)).sum()))
# so that the built check of today (a pathway of every piece of the roles 1 to 6) is passed and the other rules are reached
pathway_today = np.where(np.isin(role, (1, 2, 3, 4, 5, 6)) & (pathway < 0), 0, pathway)
strand = np.where(drawn, -1, seg["link"].to_numpy().astype(np.int64))
print("   pieces that are not drawn with a negative `link`:", int(((~drawn) & (strand < 0)).sum()))
tree_segment[~drawn] = -1

# the order of the format
key = np.rint(1e6 * np.column_stack([x, y, depth]))
order = np.lexsort((key[:, 2], key[:, 1], key[:, 0]))
new = np.empty(len(order), np.int64)
new[order] = np.arange(len(order))
same = (np.diff(key[order], axis=0) == 0).all(axis=1)
print("   pairs of neighbouring nodes that agree in (x, y, depth) to 1 nm:", int(same.sum()))
out_nodes = pd.DataFrame({"x": x[order], "y": y[order], "depth": depth[order], "pressure": nodes["pressure"].to_numpy()[order], "tree_node": tree_node[order]})
out_nodes.index = pd.RangeIndex(len(out_nodes), name="node")
a2, b2 = new[a], new[b]
swap = ~drawn & (a2 > b2)
a2[swap], b2[swap] = b2[swap].copy(), a2[swap].copy()
flow = seg["flow"].to_numpy().copy()
flow[swap] = -flow[swap]
s_order = np.lexsort((b2, a2))
out_seg = pd.DataFrame({
    "a": a2, "b": b2, "radius": radius_p, "kind": kind_p.astype(np.int8), "bed": seg["bed"].to_numpy().astype(np.int8), "role": role.astype(np.int8),
    "flow": flow, "speed": seg["speed"].to_numpy(), "strand": strand, "pathway": pathway_today, "tree_segment": tree_segment,
}).iloc[s_order].reset_index(drop=True)
field = dict(meta["field"], built_beyond=meta["built"]["halo"], to_fine_edge=0.0)
ring_xy = np.array(meta["avascular_zone_outline_mm"])
two = [[int(d), 0.3] for d in range(0, 360, 2)]
traits = {k: (v if not isinstance(v, (list, tuple)) else list(v)) for k, v in meta["traits"].items()}
description = dict(
    format_version=1, seed=int(meta["seed"]), field=field, anat=meta["anat"], traits=traits, roles=list(ix.ROLES),
    avascular_zone=dict(outline_mm=[[float(u), float(v)] for u, v in ring_xy], ring_outline_deg_mm=two, smooth_outline_deg_mm=two, moved_by_vessels=None),
    pathways=[], collecting_venules=[], crossings=meta["crossings"], removed=meta["growth"]["wiring"], flow={}, parameters={}, provenance={},
)
try:
    ix.validate(out_nodes, out_seg, description)
    print("   validate (tables and description, no layer grid): ACCEPTED,", len(out_nodes), "nodes,", len(out_seg), "pieces")
except Exception as error:  # noqa: BLE001
    print("   validate:", type(error).__name__, str(error)[:600])
# single rules, each on its own, so that one refusal does not hide the next
for label, check in (("pieces", lambda: ix._check_pieces(out_nodes, out_seg)), ("order", lambda: ix._check_order(out_nodes, out_seg)),
                     ("square", lambda: ix._check_square(out_nodes, out_seg, field)), ("rows of the node table", lambda: ix._check_rows_of_node_table(out_seg)),
                     ("nodes", lambda: ix._check_nodes(out_nodes)), ("segments", lambda: ix._check_segments(out_seg, len(out_nodes)))):
    try:
        check()
        print(f"   rule group '{label}': kept")
    except Exception as error:  # noqa: BLE001
        print(f"   rule group '{label}':", str(error)[:400])
pa, pb = out_seg["a"].to_numpy(), out_seg["b"].to_numpy()
place = out_nodes[["x", "y", "depth"]].to_numpy()
print("   pieces whose two ends lie at one place:", int((place[pa] == place[pb]).all(axis=1).sum()),
      "; shortest piece (mm):", float(np.sqrt(((place[pa] - place[pb]) ** 2).sum(axis=1)).min()))
print("   depth from", float(depth.min()), "to", float(depth.max()), "; widest radius", float(radius_p.max()))
