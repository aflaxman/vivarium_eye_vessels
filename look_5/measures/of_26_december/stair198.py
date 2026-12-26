"""stair198.py: the drawn vessels of eye 198 near its stair: the node table as the map moves it, after the ironing, and as the net has them"""
import sys, pickle; sys.argv = ["x"]; sys.path[:0] = ["/dev/shm/look2"]
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
nd, sg, me, gr = pickle.load(open("/dev/shm/look2/vv/K2/K2_198.pkl", "rb"))
role = sg["role"].to_numpy(); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); xy = nd[["x", "y"]].to_numpy(float); r = sg["radius"].to_numpy(float) * 2e3; m = np.isin(role, (0, 1)) & (r > 24)
print(sorted(set(role.tolist())), me.get("field", me.get("box", ""))if isinstance(me, dict) else "")
cx, cy = xy[:, 0].min() + (xy[:, 0].max() - xy[:, 0].min()) / 2, xy[:, 1].min() + (xy[:, 1].max() - xy[:, 1].min()) / 2; print("centre", cx, cy, "extent", xy.min(0), xy.max(0))
fig, ax = plt.subplots(1, 2, figsize=(15, 7.5))
for A, (x0, x1, y0, y1) in zip(ax, ((cx + .7, cx + 1.55, cy - .1, cy + .75), (cx + .3, cx + 1.55, cy - 1.55, cy - .3))):
    for i in np.flatnonzero(m): A.plot(xy[[a[i], b[i]], 0], xy[[a[i], b[i]], 1], "-", lw=max(r[i] / 14, .8), color="tab:red" if sg["kind"].to_numpy()[i] == 1 else "tab:blue")
    k = np.unique(np.r_[a[m], b[m]]); A.plot(xy[k, 0], xy[k, 1], "k.", ms=3); A.set_xlim(x0, x1); A.set_ylim(y0, y1); A.set_aspect("equal")
plt.tight_layout(); plt.savefig("/dev/shm/look2/stair198.png", dpi=70)
