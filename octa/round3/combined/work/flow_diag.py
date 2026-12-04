"""flow_diag.py : where the pressure goes that the judge's flow solve needs at the arterial roots (coordinator's note of 16:39: diagnose, do not tune).

The solve is the judge's (octa/round3/judging/anatomy_a/code/flow_solve.py, case A, run here once more per eye with --save-flow; read only):
every arterial root (a node at which a vessel that is not drawn hangs on a drawn artery) receives the demand of the tissue nearest to it, the
venous roots stand at the pressure of the venous tree, the drawn vessels are not part of the solve. Two things are split here.

1. What the solve spends between an arterial root and the veins. Flow x pressure drop summed over the pieces of a group, over the whole
   inflow, is the pressure spent in that group, weighted by flow: in the vessels between beds (bed 4: the arterioles that go down, the
   venules that come up, the capillaries between beds), in the three beds, in the bed of the nerve fibre layer. They add up to the needed
   pressure at the arterial roots less the pressure at which the blood reaches the veins (both weighted by flow).
2. What the tree spends before the root: the pressure of the arterial tree (the judge's Poiseuille along the node table from 62 mmHg at the
   disc) falls along the drawn way to each root; the fall is split into drawn vessels under 15 um, of 15 to 20 um and of 20 um and more,
   weighted by the inflow of the roots.

And for the arterial roots that need more than 100 mmHg: how many they are, what share of the inflow they carry, the lumen of the drawn vessel
they sit on, the length of drawn way under 15 um that leads to them, how many vessels leave the root, how many roots share their thin
arterial part (the judge's thin_subtrees, under 20 um), their inflow beside that of all roots, and where their pressure is spent (the first
100 um of way from the root).

    flow_diag.py [SEED ...]     -> measured/flow_diagnosis.json, short text
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

W = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
R = W + "octa/round3/combined/"
JA = W + "octa/round3/judging/anatomy_a/code"
sys.path[:0] = [W + "wt/engine_pin/src", W + "octa/design/kit", JA]
import flow_solve as FS  # noqa: E402
import netlib as nl  # noqa: E402
import wiring as wr  # noqa: E402
from pathlib import Path  # noqa: E402

seeds = [int(s) for s in sys.argv[1:]] or list(range(6001, 6009))
os.makedirs(R + "work/flowdiag", exist_ok=True)
hemo = FS.load_hemo()
out = {"what": __doc__, "eyes": {}}
rows = []
for seed in seeds:
    prefix = R + f"networks/eye{seed}_3mm_fovea"
    npz = R + f"work/flowdiag/{seed}.npz"
    if not os.path.exists(npz):
        env = dict(os.environ, PYTHONPATH=":".join(sys.path[:3]))
        subprocess.run(["nice", "-n", "15", sys.executable, JA + "/flow_solve.py", "combined", f"{seed}_fovea3", prefix, R + f"work/flowdiag/{seed}.json", "--eye-cache", R + "cache", "--save-flow", npz], env=env, check=True, capture_output=True)
    d = np.load(npz)
    seg, q, p = d["segment"], d["flow"], d["pressure"]
    net = nl.load("combined", f"{seed}_fovea3", prefix)
    w = wr.read(net)
    a, b = net.a[seg], net.b[seg]
    ok = np.isfinite(q)
    n = net.n_nodes
    touched = np.zeros(n, bool)
    touched[a] = True
    touched[b] = True
    on_art, on_vein = (w.node_tree_kind & 1) > 0, (w.node_tree_kind & 2) > 0
    a_nodes = np.flatnonzero(touched & on_art & ~on_vein)
    v_nodes = np.flatnonzero(touched & on_vein)
    net_out = np.bincount(a[ok], q[ok], n) - np.bincount(b[ok], q[ok], n)  # what leaves a node into the vessels that are not drawn
    inflow = np.maximum(net_out[a_nodes], 0.0)
    solved = np.isfinite(p[a_nodes]) & (inflow > 0)
    total = inflow[solved].sum()
    need = float((p[a_nodes][solved] * inflow[solved]).sum() / total)
    taken = -net_out[v_nodes]
    okv = np.isfinite(p[v_nodes])
    reach_veins = float((p[v_nodes][okv] * taken[okv]).sum() / max(taken[okv].sum(), 1e-30))
    power = np.where(ok, q * (p[a] - p[b]), 0.0)  # mm^3/s x mmHg, never negative
    bed, role = net.bed[seg], net.role[seg]
    spent = {"vessels between beds (bed 4)": float(power[bed == 4].sum() / total), "the three beds (1 to 3)": float(power[np.isin(bed, (1, 2, 3))].sum() / total),
             "the bed of the nerve fibre layer (0)": float(power[bed == 0].sum() / total)}
    by_role = {str(k): round(float(power[role == k].sum() / total), 2) for k in np.unique(role)}
    # the tree before the roots
    state, table = FS.grown_eye(seed, Path(R + "cache"))
    traits = net.meta.get("traits") or {}
    blood_flow = float(traits["blood_flow_ul_min"]) / 60.0 if "blood_flow_ul_min" in traits else 44.0 / 60.0 * float(state["anat"]["eye"]["caliber"]) ** 3
    tree_p, per_demand = FS.tree_pressures(hemo, table, blood_flow)
    parent = table["parent"].to_numpy().astype(np.int64)
    txy = table[["x", "y"]].to_numpy(float)
    tr = table["radius"].to_numpy(float)
    tv = table["vtype"].to_numpy()
    tflow = table["flow"].to_numpy(float)
    length = np.where(parent >= 0, np.hypot(*(txy - txy[np.maximum(parent, 0)]).T), 0.0)
    conduct = hemo.conductance(tr, np.maximum(length, 1e-5), FS.H_TREE)
    drop = np.where(parent >= 0, tflow * per_demand / conduct, 0.0) / hemo.MMHG
    lum = 2000.0 * tr
    classes = {"under 15 um": lum < 15.0, "15 to 20 um": (lum >= 15.0) & (lum < 20.0), "20 um and more": lum >= 20.0}
    fall = {k: hemo.path_sum(parent, np.where(m, drop, 0.0)) for k, m in classes.items()}
    way_thin = hemo.path_sum(parent, np.where(classes["under 15 um"], length, 0.0))
    # the node of the table at the far end of the segment a root sits on
    art_child = np.flatnonzero((parent >= 0) & (tv == 1))
    mid = 0.5 * (txy[art_child] + txy[parent[art_child]])
    _, k = cKDTree(mid).query(np.column_stack([net.x[a_nodes], net.y[a_nodes]]))
    child = art_child[k]
    tree_at_root, _ = FS.pressure_at(np.column_stack([net.x[a_nodes], net.y[a_nodes]]), table, tree_p, 1)
    tree_fall = {name: float((f[child][solved] * inflow[solved]).sum() / total) for name, f in fall.items()}
    # the roots that need more than 100 mmHg
    high = solved & (p[a_nodes] > 100.0)
    degree_out = np.bincount(np.r_[a, b], minlength=n)[a_nodes]
    part, _ = wr.thin_subtrees(net, w, 1, 20.0)
    labels = part[a_nodes]
    size = np.bincount(labels[labels >= 0], minlength=max(int(labels.max()) + 1, 1)) if (labels >= 0).any() else np.zeros(1, int)
    shares = np.where(labels >= 0, size[np.maximum(labels, 0)], 1)
    # where a high root spends its pressure: the drop over the first 100 um of way from the root
    g = coo_matrix((np.r_[net.length3[seg], net.length3[seg]], (np.r_[a, b], np.r_[b, a])), shape=(n, n)).tocsr()
    first = []
    for node in a_nodes[high][:60]:
        dist = dijkstra(g, indices=int(node), limit=0.1)
        near = np.isfinite(dist) & np.isfinite(p)
        first.append(float(p[node] - p[near].min()) / max(float(p[node] - reach_veins), 1e-9))
    med = lambda v: None if len(v) == 0 else round(float(np.median(v)), 2)
    row = {
        "needed_at_the_arterial_roots_mmhg (weighted by inflow)": round(need, 1), "pressure_at_which_the_blood_reaches_the_veins_mmhg": round(reach_veins, 1),
        "spent_between_root_and_veins_mmhg": {k: round(v, 1) for k, v in spent.items()}, "the same by role of the piece (1 a1, 2 v1, 3 capillary, 4 ring, 5 collecting venule, 6 arteriole down, 7 venule up, 8 between beds, 9 nerve fibre)": by_role,
        "tree_pressure_at_the_roots_mmhg (weighted by inflow)": round(float((tree_at_root[solved] * inflow[solved]).sum() / total), 1),
        "fall_of_the_arterial_tree_before_the_roots_mmhg (from 62 at the disc; weighted by inflow)": {k: round(v, 1) for k, v in tree_fall.items()},
        "arterial_roots": int(solved.sum()),
        "roots_that_need_more_than_100_mmhg": {
            "count": int(high.sum()), "share_of_roots": round(float(high.sum() / max(solved.sum(), 1)), 3), "share_of_inflow": round(float(inflow[high].sum() / total), 3),
            "lumen_of_the_drawn_vessel_um: median (all roots)": [med(lum[child][high]), med(lum[child][solved])],
            "length_of_drawn_way_under_15um_to_the_root_mm: median (all roots)": [med(way_thin[child][high]), med(way_thin[child][solved])],
            "inflow_pl_s: median (all roots)": [med(1e6 * inflow[high]), med(1e6 * inflow[solved])],
            "vessels_that_leave_the_root: median (all roots)": [med(degree_out[high]), med(degree_out[solved])],
            "roots_on_the_same_thin_arterial_part: median (all roots)": [med(shares[high]), med(shares[solved])],
            "tree_pressure_there_mmhg: median (all roots)": [med(tree_at_root[high]), med(tree_at_root[solved])],
            "share_of_their_pressure_above_the_veins_that_is_spent_in_the_first_100um_of_way: median": med(np.array(first)),
            "bed_of_the_vessels_that_leave_them (pieces at the root by bed)": {str(k): int(v) for k, v in zip(*np.unique(np.r_[bed[np.isin(a, a_nodes[high])], bed[np.isin(b, a_nodes[high])]], return_counts=True))},
        },
    }
    out["eyes"][str(seed)] = row
    rows.append(row)
    print(seed, json.dumps(row)[:900], flush=True)


def mean_of(get):
    v = [get(r) for r in rows]
    v = [x for x in v if x is not None]
    return None if not v else [round(float(np.mean(v)), 2), round(float(np.std(v)), 2)]


H = "roots_that_need_more_than_100_mmhg"
out["means_of_the_eyes (mean, SD)"] = {
    "needed at the arterial roots, mmHg": mean_of(lambda r: r["needed_at_the_arterial_roots_mmhg (weighted by inflow)"]),
    "at which the blood reaches the veins, mmHg": mean_of(lambda r: r["pressure_at_which_the_blood_reaches_the_veins_mmhg"]),
    "spent in the vessels between beds, mmHg": mean_of(lambda r: r["spent_between_root_and_veins_mmhg"]["vessels between beds (bed 4)"]),
    "spent in the three beds, mmHg": mean_of(lambda r: r["spent_between_root_and_veins_mmhg"]["the three beds (1 to 3)"]),
    "spent in the bed of the nerve fibre layer, mmHg": mean_of(lambda r: r["spent_between_root_and_veins_mmhg"]["the bed of the nerve fibre layer (0)"]),
    "tree pressure at the roots, mmHg": mean_of(lambda r: r["tree_pressure_at_the_roots_mmhg (weighted by inflow)"]),
    "fall of the arterial tree before the roots in drawn vessels under 15 um, mmHg": mean_of(lambda r: r["fall_of_the_arterial_tree_before_the_roots_mmhg (from 62 at the disc; weighted by inflow)"]["under 15 um"]),
    "the same in drawn vessels of 15 to 20 um": mean_of(lambda r: r["fall_of_the_arterial_tree_before_the_roots_mmhg (from 62 at the disc; weighted by inflow)"]["15 to 20 um"]),
    "the same in drawn vessels of 20 um and more": mean_of(lambda r: r["fall_of_the_arterial_tree_before_the_roots_mmhg (from 62 at the disc; weighted by inflow)"]["20 um and more"]),
    "roots that need more than 100 mmHg: share of roots": mean_of(lambda r: r[H]["share_of_roots"]), "their share of the inflow": mean_of(lambda r: r[H]["share_of_inflow"]),
    "their inflow, pL/s (median of an eye)": mean_of(lambda r: r[H]["inflow_pl_s: median (all roots)"][0]), "inflow of all roots, pL/s": mean_of(lambda r: r[H]["inflow_pl_s: median (all roots)"][1]),
    "vessels that leave such a root": mean_of(lambda r: r[H]["vessels_that_leave_the_root: median (all roots)"][0]), "vessels that leave a root": mean_of(lambda r: r[H]["vessels_that_leave_the_root: median (all roots)"][1]),
    "lumen of the drawn vessel at such a root, um": mean_of(lambda r: r[H]["lumen_of_the_drawn_vessel_um: median (all roots)"][0]), "at any root": mean_of(lambda r: r[H]["lumen_of_the_drawn_vessel_um: median (all roots)"][1]),
    "drawn way under 15 um to such a root, mm": mean_of(lambda r: r[H]["length_of_drawn_way_under_15um_to_the_root_mm: median (all roots)"][0]), "to any root": mean_of(lambda r: r[H]["length_of_drawn_way_under_15um_to_the_root_mm: median (all roots)"][1]),
    "roots on the same thin arterial part, such a root": mean_of(lambda r: r[H]["roots_on_the_same_thin_arterial_part: median (all roots)"][0]), "any root": mean_of(lambda r: r[H]["roots_on_the_same_thin_arterial_part: median (all roots)"][1]),
    "share of their pressure above the veins spent in the first 100 um of way": mean_of(lambda r: r[H]["share_of_their_pressure_above_the_veins_that_is_spent_in_the_first_100um_of_way: median"]),
}
os.makedirs(R + "measured", exist_ok=True)
json.dump(out, open(R + "measured/flow_diagnosis.json", "w"), indent=1)
print(json.dumps(out["means_of_the_eyes (mean, SD)"], indent=1))
