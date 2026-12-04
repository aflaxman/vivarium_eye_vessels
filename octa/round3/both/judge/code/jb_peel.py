"""What the last peel of assemble.tables takes (pieces that hang on one node that is not of a drawn vessel, again and again), by
bed and role, in the built box and in what is saved: the build is run to the tables' input and the peel is done here as the
tables do it.   jb_peel.py SEED CX CY SIDE PARAMS_JSON"""
import json, sys
import numpy as np
import assemble as A
from beds import TREE

seed, cx, cy, side = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
params = json.loads(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] else None
out = A.build(seed, (cx, cy), side, 0.4, params, None, None)
geometry = A.courses(out)
net = out["net"]
links = net.links
link = geometry["link"]
a, b = geometry["a"], geometry["b"]
role, bed = links["role"][link], links["bed"][link]
n = len(geometry["x"])
stay = np.ones(len(a), bool)
tree = role == TREE
of_tree = np.zeros(n, bool)
of_tree[a[tree]] = True
of_tree[b[tree]] = True
rounds = 0
while True:
    degree = np.bincount(np.r_[a[stay], b[stay]], minlength=n)
    loose = (degree == 1) & ~of_tree
    gone = stay & ~tree & (loose[a] | loose[b])
    if not gone.any():
        break
    stay &= ~gone
    rounds += 1
x, y, z = geometry["x"], geometry["y"], geometry["z"]
length = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
x0, y0, x1, y1 = out["save_box"]
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
saved = (mx >= x0) & (mx <= x1) & (my >= y0) & (my <= y1)
peeled = ~stay
print(json.dumps(dict(seed=seed, side=side, params=params, rounds=rounds, peeled_pieces=int(peeled.sum()), peeled_mm=round(float(length[peeled].sum()), 3),
                      in_what_is_saved=dict(pieces=int((peeled & saved).sum()), mm=round(float(length[peeled & saved].sum()), 3),
                                            by_bed_and_role={f"bed{int(k)}_role{int(r)}": [int((peeled & saved & (bed == k) & (role == r)).sum()), round(float(length[peeled & saved & (bed == k) & (role == r)].sum()), 3)]
                                                             for k in np.unique(bed[peeled & saved]) for r in np.unique(role[peeled & saved & (bed == k)])}))))
