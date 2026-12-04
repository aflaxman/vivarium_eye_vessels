"""The second judge's own hand-made graph for two statements about the removal as it is coded (the copy's
wire._decide with "remove" and the bound 1.0 mm, and the prototype's wire._no_blood with reach 1.0):
(1) a strand with a free end is an edge of the graph and widens the branch it hangs on (the amended sentence says it
    is "a branch by itself");
(2) the result of the rule is not a fixed point: applied a second time to what it left, it takes more.

    python sj_fixed_point.py PROTO_DIR OUT.json

The graph (mm): a drawn artery node A (0, 0) and a drawn vein node V (0.3, 0); a way A - n1 (0.1, 0) - n2 (0.2, 0) - V;
on n1 a long thin loop up to j (0.1, 0.9), its two sides bowed to x = 0.05 and x = 0.15 (its box 0.1 by 0.9 mm, across
0.906 mm: under the bound); on j a strand with a free end straight up to (0.1, 1.2) in three pieces (0.3 mm).
"""
import json, sys
from pathlib import Path
import numpy as np

proto, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, proto)
import wire  # noqa: E402

xs, ys, a, b, name = [0.0, 0.3], [0.0, 0.0], [], [], []
def node(x, y):
    xs.append(x); ys.append(y); return len(xs) - 1
def chain(nodes, label):
    for u, v in zip(nodes[:-1], nodes[1:]):
        a.append(u); b.append(v); name.append(label)
A, V = 0, 1
n1, n2 = node(0.1, 0.0), node(0.2, 0.0)
chain([A, n1, n2, V], "way")
j = node(0.1, 0.9)
left = [n1] + [node(0.05, y) for y in (0.15, 0.3, 0.45, 0.6, 0.75)] + [j]
right = [n1] + [node(0.15, y) for y in (0.15, 0.3, 0.45, 0.6, 0.75)] + [j]
chain(left, "loop"); chain(right, "loop")
free = [j] + [node(0.1, y) for y in (1.0, 1.1, 1.2)]
chain(free, "strand with a free end")
x, y, a, b, name = np.array(xs), np.array(ys), np.array(a), np.array(b), np.array(name)
n, tree_nodes = len(x), 2
t_type = np.array([1, 2]); t_radius = np.array([0.01, 0.01])
bed = np.ones(len(a), np.int64)

def copy_rule(keep):
    if not hasattr(wire, "_decide"):
        return None
    may_go = keep.copy(); stays = np.zeros(len(a), bool)
    idx = np.flatnonzero(keep)
    f = wire._decide(n, a[idx], b[idx], bed[idx], may_go[idx], stays[idx], tree_nodes, t_type, t_radius, 1, 2, x, y, 0.5, "remove", 1.0, 0.045, 0.08, "lack", None, None, None, 0.0)
    goes = np.zeros(len(a), bool); goes[idx] = f["goes"]
    left_ = np.zeros(len(a), bool); left_[idx] = f["left"]
    return goes, left_

def proto_rule(keep):
    idx = np.flatnonzero(keep)
    drawn = np.arange(n) < tree_nodes
    dead, stats = wire._no_blood(n, a[idx], b[idx], np.ones(len(idx), bool), np.zeros(len(idx), bool), drawn, tree_nodes, t_type, 1, 2, x, y, 1.0)
    goes = np.zeros(len(a), bool); goes[idx] = dead
    left_ = np.zeros(len(a), bool); left_[idx] = stats["left"]
    return goes, left_

def say(goes, left_, keep):
    return {lab: ("goes" if goes[name == lab].all() else "left standing" if left_[name == lab].all() else "stays on a way" if (keep[name == lab].all() and not goes[name == lab].any() and not left_[name == lab].any()) else "gone before" if not keep[name == lab].any() else "mixed") for lab in ("way", "loop", "strand with a free end")}

res = {"graph": {"loop_box_mm": [0.1, 0.9], "loop_across_mm": round(float(np.hypot(0.1, 0.9)), 4), "loop_with_the_strand_across_mm": round(float(np.hypot(0.1, 1.2)), 4), "bound_mm": 1.0}}
for label, rule in (("the copy: wire._decide, remove, 1.0", copy_rule), ("the prototype's function: wire._no_blood, reach 1.0", proto_rule)):
    keep = np.ones(len(a), bool)
    first = rule(keep)
    if first is None:
        continue
    r = {"first application": say(*first, keep)}
    keep2 = keep & ~first[0]
    second = rule(keep2)
    r["second application, on what the first left"] = say(*second, keep2)
    r["pieces taken by the second application"] = int(second[0].sum())
    res[label] = r
Path(out).write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res, indent=1))
