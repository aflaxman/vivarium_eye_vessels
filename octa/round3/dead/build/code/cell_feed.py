"""Stage "dead", for the coordinator's note of 10:35, point 3: through which drawn vessel does the growth engine's OWN tree
feed and drain the tissue sites of a cell whose part of the superficial bed is dead? Read from the cached eye (state and
node table); nothing is built.

    python cell_feed.py OUT.json

For each of the nine cases (the box of its branch, section 2): the tissue sites in the box, their demand, and for the
arterial and the venous tree the drawn nodes at which the paths of these sites towards the root first meet a drawn
vessel (the node table): where, how wide the vessel is there, how far from the site along the tree and in a straight
line, and whether that node lies in the box.
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np

B = Path(__file__).resolve().parents[1]
CASES = [(6002, [1.0052, -1.1291, 1.5402, -0.8815]), (6003, [3.6441, -1.1138, 4.0741, -0.7611]), (6004, [-2.3585, -2.065, -1.8808, -1.8176]),
         (6005, [3.2388, 2.1242, 3.6706, 2.5705]), (6904, [3.1288, -0.9961, 3.5382, -0.6446]), (6906, [-1.2372, 1.5371, -0.9572, 2.1828]),
         (6911, [0.3439, -1.8976, 0.6296, -1.4021]), (6911, [0.2422, -2.4018, 0.6073, -1.8986]), (6912, [1.1247, 0.4755, 1.5792, 1.0255])]
out = []
for seed, (bx0, by0, bx1, by1) in CASES:
    state, table = pickle.load(open(B / "cache" / f"eye{seed}.pkl", "rb"))
    pts = np.asarray(state["pts"], float)
    weight = np.asarray(state["mesh"]["weight"], float)
    inside = np.flatnonzero((pts[:, 0] >= bx0) & (pts[:, 0] <= bx1) & (pts[:, 1] >= by0) & (pts[:, 1] <= by1))
    rec: dict = dict(eye=seed, box=[bx0, by0, bx1, by1], box_mm2=round((bx1 - bx0) * (by1 - by0), 4), sites_in_the_box=int(len(inside)),
                     demand_of_these_sites_mm2_of_tissue=round(float(weight[inside].sum()), 4), share_of_the_demand_of_the_eye=float(weight[inside].sum() / weight.sum()))
    import layers as L

    blood_ul_min = float(L.eye_traits(seed, state["anat"])["blood_flow_ul_min"])
    rec["blood_flow_of_the_eye_ul_min (the trait of the network)"] = round(blood_ul_min, 2)
    rec["demand_pl_s"] = round(1e6 * blood_ul_min / 60.0 * rec["share_of_the_demand_of_the_eye"], 1)
    sx, sy, sr, ss, st = (table[c].to_numpy() for c in ("x", "y", "radius", "site", "vtype"))
    for vt, name in ((1, "arterial"), (2, "venous")):
        tree = state["trees"][vt]
        par = np.asarray(tree.par if hasattr(tree, "par") else tree["par"])
        drawn = {}
        for row in np.flatnonzero((st == vt) & (ss >= 0)):
            drawn.setdefault(int(ss[row]), row)
        meets: dict[int, dict] = {}
        lost = 0
        for s in inside:
            at, steps, along = int(s), 0, 0.0
            while at >= 0 and at not in drawn and steps < 100000:
                nxt = int(par[at])
                if nxt < 0:
                    break
                along += float(np.hypot(*(pts[nxt] - pts[at])))
                at, steps = nxt, steps + 1
            if at not in drawn:
                lost += 1
                continue
            row = drawn[at]
            m = meets.setdefault(at, dict(x=round(float(pts[at, 0]), 3), y=round(float(pts[at, 1]), 3), lumen_um=round(2e3 * float(sr[row]), 1) if np.isfinite(sr[row]) else None,
                                         in_the_box=bool(bx0 <= pts[at, 0] <= bx1 and by0 <= pts[at, 1] <= by1), sites=0, demand=0.0, steps=[], along_mm=[], straight_mm=[]))
            m["sites"] += 1
            m["demand"] += float(weight[s])
            m["steps"].append(steps)
            m["along_mm"].append(along)
            m["straight_mm"].append(float(np.hypot(*(pts[at] - pts[s]))))
        rows = []
        for m in sorted(meets.values(), key=lambda m: -m["sites"]):
            rows.append(dict(x=m["x"], y=m["y"], lumen_um=m["lumen_um"], in_the_box=m["in_the_box"], sites=m["sites"], share_of_the_demand_of_the_box=round(m["demand"] / max(weight[inside].sum(), 1e-30), 3),
                             steps_below_vessel_level=[int(min(m["steps"])), int(max(m["steps"]))], along_the_tree_mm=[round(min(m["along_mm"]), 3), round(max(m["along_mm"]), 3)],
                             straight_mm=[round(min(m["straight_mm"]), 3), round(max(m["straight_mm"]), 3)]))
        rec[name] = dict(drawn_nodes_where_the_paths_of_the_sites_meet_a_drawn_vessel=rows, sites_that_meet_none=lost,
                         sites_that_are_themselves_drawn_nodes=int(sum(1 for s in inside if int(s) in drawn)))
    out.append(rec)
    print(seed, rec["box"], "sites", rec["sites_in_the_box"], "demand pL/s", rec["demand_pl_s"], "eye uL/min", rec["blood_flow_of_the_eye_ul_min (the trait of the network)"])
    for name in ("arterial", "venous"):
        for r in rec[name]["drawn_nodes_where_the_paths_of_the_sites_meet_a_drawn_vessel"]:
            print("   ", name, r)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
