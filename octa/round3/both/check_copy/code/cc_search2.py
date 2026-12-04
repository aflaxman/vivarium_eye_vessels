"""check_copy, rule A1, the search again, finer and cheaper: as cc_search.py, but the graph is cut to a STRIP of 2.2 mm behind the line (what
the removal can take because of the line lies within 1.0 mm of it; what it takes because of the far side of the strip lies within 1.0 mm of that
side: the two do not meet). Only 'taken by the cut' is counted here (pieces that stand in the large field and would go in a field whose built
box ends at the line), with the place of the deepest piece of the superficial bed.

    cc_search2.py PREFIX [STEP] [SPAN]"""
import json, sys, time
import numpy as np

import wire  # the probe's (my copy): the rule itself, used to search

prefix = sys.argv[1]
step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1
span = float(sys.argv[3]) if len(sys.argv) > 3 else 2.4
d = np.load(prefix + ".int.npz")
a, b, role, bed, dead_big, x, y = d["rec_a"], d["rec_b"], d["rec_role"], d["rec_bed"], d["rec_dead"], d["rec_x"], d["rec_y"]
n = int(d["rec_n"]); tn = int(d["rec_tree_nodes"]); tt = d["rec_t_type"]; art, vein, tree_role = int(d["rec_artery"]), int(d["rec_vein"]), int(d["rec_tree_role"])
sb = d["save_box"]
other = role != tree_role
seg = np.hypot(x[a] - x[b], y[a] - y[b])
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
t0 = time.time()
full = wire.tree_of_blocks(n, a, b, other, tn, tt, art, vein, x, y)
alive_big = np.zeros(len(a), bool); alive_big[full["idx"]] = full["alive"][full["chain"]]
sup = bed == 1
for axis, sign in (("x", +1), ("x", -1), ("y", +1), ("y", -1)):
    coord = x if axis == "x" else y
    mid = mx if axis == "x" else my
    lo_edge, hi_edge = (sb[0], sb[2]) if axis == "x" else (sb[1], sb[3])
    cuts = np.arange(hi_edge - span, hi_edge + 1e-9, step) if sign > 0 else np.arange(lo_edge, lo_edge + span + 1e-9, step)
    for c in cuts:
        if sign > 0:
            inside = (coord[a] <= c) & (coord[b] <= c) & (coord[a] >= c - 2.2) & (coord[b] >= c - 2.2)
        else:
            inside = (coord[a] >= c) & (coord[b] >= c) & (coord[a] <= c + 2.2) & (coord[b] <= c + 2.2)
        use = other & inside
        t = wire.tree_of_blocks(n, a, b, use, tn, tt, art, vein, x, y)
        alive = np.zeros(len(a), bool); alive[t["idx"]] = t["alive"][t["chain"]]
        across = np.zeros(len(a)); across[t["idx"]] = t["across"][t["chain"]]
        depth = np.abs(c - mid)
        taken = use & ~alive & alive_big & (across <= 1.0) & (depth <= 1.05)
        ts = taken & sup
        row = dict(axis=axis, side="upper" if sign > 0 else "lower", line=round(float(c), 3), taken_mm=round(float(seg[taken].sum()), 2),
                   deepest_mm=round(float(depth[taken].max()), 3) if taken.any() else 0.0, superficial_deepest_mm=round(float(depth[ts].max()), 3) if ts.any() else 0.0,
                   superficial_mm_deeper_than=[round(float(seg[ts & (depth >= v)].sum()), 3) for v in (0.3, 0.5, 0.7, 0.9)])
        if ts.any():
            i = np.flatnonzero(ts)
            k = i[np.argmax(depth[i])]
            row["deepest_superficial_at"] = [round(float(mx[k]), 3), round(float(my[k]), 3)]
            row["width_of_its_branch_mm"] = round(float(across[k]), 3)
        print(json.dumps(row), flush=True)
print(json.dumps(dict(done=True, seconds=round(time.time() - t0, 1))))
