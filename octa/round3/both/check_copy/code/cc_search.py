"""check_copy, rule A1, THE CASE NOBODY CONSTRUCTED: search for a part that is dead only because a built box ends.

From the dump of a LARGE field under order A (the pieces before the removal, with the removal's decision there), the removal's own rule
(wire.tree_of_blocks of the probe: the rule itself, used here to SEARCH, not to measure) is run on the graph cut along a straight line, as the
edge of the built box of a smaller field would cut it: every piece with a node beyond the line is gone. For every line:
 - 'taken by the cut': pieces that stand in the large field and, in the cut graph, lie on no way on a branch at most 1.0 mm across (they would go);
 - 'left by the cut': pieces that stand in the large field and, in the cut graph, lie on no way on a wider branch (they would be left standing and
   flagged, and the bed, with revive off, would not land on them);
each with how far from the line they reach (a smaller field saves what lies more than its halo, 1.0 mm, from the line).

    cc_search.py PREFIX [STEP]     prints one JSON row per line, sorted by what would matter most"""
import json, sys, time
import numpy as np

import wire  # the probe's (my copy)

prefix = sys.argv[1]
step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
span = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
d = np.load(prefix + ".int.npz")
a, b, role, bed, dead_big, x, y = d["rec_a"], d["rec_b"], d["rec_role"], d["rec_bed"], d["rec_dead"], d["rec_x"], d["rec_y"]
n = int(d["rec_n"]); tn = int(d["rec_tree_nodes"]); tt = d["rec_t_type"]; art, vein, tree_role = int(d["rec_artery"]), int(d["rec_vein"]), int(d["rec_tree_role"])
sb = d["save_box"]; bb = d["box"]
other = role != tree_role
seg = np.hypot(x[a] - x[b], y[a] - y[b])
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
# the large field's own graph once: what is alive there
t0 = time.time()
full = wire.tree_of_blocks(n, a, b, other, tn, tt, art, vein, x, y)
alive_big = np.zeros(len(a), bool); alive_big[full["idx"]] = full["alive"][full["chain"]]
rows = []
for axis, sign in (("x", +1), ("x", -1), ("y", +1), ("y", -1)):
    coord = x if axis == "x" else y
    mid = mx if axis == "x" else my
    lo_edge, hi_edge = (sb[0], sb[2]) if axis == "x" else (sb[1], sb[3])
    # lines inside what the large field saves, up to 2 mm inside its save box
    cuts = np.arange(hi_edge - span, hi_edge + 1e-9, step) if sign > 0 else np.arange(lo_edge, lo_edge + span + 1e-9, step)
    for c in cuts:
        inside = (coord[a] <= c) & (coord[b] <= c) if sign > 0 else (coord[a] >= c) & (coord[b] >= c)
        use = other & inside
        t = wire.tree_of_blocks(n, a, b, use, tn, tt, art, vein, x, y)
        alive = np.zeros(len(a), bool); alive[t["idx"]] = t["alive"][t["chain"]]
        across = np.zeros(len(a)); across[t["idx"]] = t["across"][t["chain"]]
        by_cut = use & ~alive & alive_big
        depth = np.abs(c - mid)
        taken = by_cut & (across <= 1.0)
        left = by_cut & (across > 1.0)
        sup = bed == 1
        row = dict(axis=axis, side="upper" if sign > 0 else "lower", line=round(float(c), 3),
                   taken=dict(pieces=int(taken.sum()), mm=round(float(seg[taken].sum()), 3), deepest_mm=round(float(depth[taken].max()), 3) if taken.any() else 0.0,
                              superficial_deeper_than_0p7_mm=round(float(seg[taken & sup & (depth >= 0.7)].sum()), 3),
                              superficial_deepest_mm=round(float(depth[taken & sup].max()), 3) if (taken & sup).any() else 0.0,
                              deeper_than_0p9_pieces=int((taken & (depth >= 0.9)).sum())),
                   left=dict(pieces=int(left.sum()), mm=round(float(seg[left].sum()), 3), deepest_mm=round(float(depth[left].max()), 3) if left.any() else 0.0,
                             deeper_than_1p0=dict(pieces=int((left & (depth > 1.0)).sum()), mm=round(float(seg[left & (depth > 1.0)].sum()), 3),
                                                  superficial_mm=round(float(seg[left & sup & (depth > 1.0)].sum()), 3))))
        for name, mask in (("taken", taken & sup & (depth >= 0.7)), ("left", left & (depth > 1.0))):
            if mask.any():
                i = np.flatnonzero(mask)
                k = i[np.argmax(depth[i])]
                row[name]["deepest_at"] = [round(float(mx[k]), 3), round(float(my[k]), 3), int(bed[k])]
                row[name]["span_along_the_line"] = [round(float((my if axis == "x" else mx)[i].min()), 3), round(float((my if axis == "x" else mx)[i].max()), 3)]
        rows.append(row)
        print(json.dumps(row), flush=True)
print(json.dumps(dict(done=True, seconds=round(time.time() - t0, 1), lines=len(rows))))
