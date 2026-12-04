import pickle, sys, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
seed = int(sys.argv[1]); cx, cy, half = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
m = pickle.load(open(f"b1_{seed}.pkl", "rb"))
v, e = m["vertex"], m["edges"]
seg = np.stack([v[e[:, 0]], v[e[:, 1]]], axis=1)
fig, axes = plt.subplots(1, 2, figsize=(20, 10), dpi=100)
for ax, mode in zip(axes, ("border", "parts")):
    if mode == "border":
        ax.add_collection(LineCollection(seg[~m["border"]], colors="0.25", linewidths=0.8))
        ax.add_collection(LineCollection(seg[m["border"] & ~m["ring"]], colors="tab:green", linewidths=1.5))
        ax.add_collection(LineCollection(seg[m["ring"]], colors="k", linewidths=1.5))
        ax.set_title(f"Eye {seed}, bed 1 by 3.2 steps 1 to 5: border capillaries of the sleeves in green\n(kept arteries red, kept veins blue, at their lumen; pathway vessels thin)", fontsize=11)
    else:
        lab = m["label"]; rng = np.random.default_rng(3); colours = rng.random((lab.max() + 1, 3)) * 0.8
        bad = ~m["comp_ok"][lab]
        ax.add_collection(LineCollection(seg[~bad], colors=colours[lab[~bad]], linewidths=0.9))
        ax.add_collection(LineCollection(seg[bad], colors="magenta", linewidths=1.8))
        ax.scatter(*m["places"][m["feeding"]].T, s=40, c="red", marker="^", zorder=5); ax.scatter(*m["places"][m["draining"]].T, s=40, c="blue", marker="v", zorder=5)
        ax.set_title("The same bed, one colour per connected part; magenta: parts with no feeding or no draining place\n(triangles: places of bed 1 that exist by 5.1; red feeding, blue draining)", fontsize=11)
    ves = m["ves"]; pts = ves["xy"]; near = (np.abs(pts[:, 0] - cx) < half + 0.1) & (np.abs(pts[:, 1] - cy) < half + 0.1)
    scale = 72.0 * 10 / (2 * half)       # points per mm on a 10 inch axis
    for t, col in ((1, "red"), (2, "royalblue")):
        k = near & (ves["vtype"] == t) & ves["kept"]
        ax.scatter(pts[k, 0], pts[k, 1], s=(2 * ves["radius"][k] * scale) ** 2, c=col, marker="o", linewidths=0, alpha=0.9 if mode == "border" else 0.35)
        k = near & (ves["vtype"] == t) & ~ves["kept"]
        ax.scatter(pts[k, 0], pts[k, 1], s=(2 * ves["radius"][k] * scale) ** 2, c=col, marker="o", linewidths=0, alpha=0.45 if mode == "border" else 0.25)
    ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half); ax.set_aspect("equal")
fig.tight_layout(); fig.savefig(f"b1_{seed}_sleeves.png")
