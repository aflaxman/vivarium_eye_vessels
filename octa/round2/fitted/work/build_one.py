"""Build one field and print what was made. Usage: build_one.py SEED SIDE [PREFIX]"""
import json, resource, sys, time
import numpy as np
import assemble as A
from plan import eye_plan

seed, side = int(sys.argv[1]), float(sys.argv[2])
prefix = sys.argv[3] if len(sys.argv) > 3 else None
t0 = time.time()
plan = eye_plan(seed)
t1 = time.time()
res = A.make(seed, (0.0, 0.0), side, 0.6, prefix=prefix)
t2 = time.time()
seg, nodes = res["segments"], res["nodes"]
xa, ya = nodes["x"].to_numpy()[seg["a"]], nodes["y"].to_numpy()[seg["a"]]
xb, yb = nodes["x"].to_numpy()[seg["b"]], nodes["y"].to_numpy()[seg["b"]]
length = np.hypot(xa - xb, ya - yb)
mx, my = 0.5 * (xa + xb), 0.5 * (ya + yb)
inside = (np.abs(mx) < side / 2) & (np.abs(my) < side / 2)
print(f"plan {t1 - t0:.1f} s, network {t2 - t1:.1f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MB, segments {len(seg)}, nodes {len(nodes)}")
print("report", json.dumps(res["meta"]["report"]))
for bed in range(5):
    for role in sorted(seg["role"][seg["bed"] == bed].unique()):
        sel = inside & (seg["bed"] == bed).to_numpy() & (seg["role"] == role).to_numpy()
        print(f"  bed {bed} role {role} ({res['meta']['roles'][role]}): {length[sel].sum() / side**2:.2f} mm/mm2")
deg = np.bincount(np.r_[seg["a"], seg["b"]], minlength=len(nodes))
print("nodes of degree 1:", int((deg == 1).sum()), "degree 0:", int((deg == 0).sum()))
