import json, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
base = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
prefixes = {"lobules": base + "/round2/lobules/networks/6001_fovea3mm", "sprouts": base + "/round2/sprouts/networks/eye6001_3mm_fovea", "fitted": base + "/round2/fitted/networks/6001_fovea3mm"}
win = (-1.0, -0.4, 0.2, 0.8)  # x0, x1, y0, y1
fig, axes = plt.subplots(1, 3, figsize=(27, 9.5))
for ax, (name, p) in zip(axes, prefixes.items()):
    n = pd.read_parquet(p + "_nodes.parquet"); s = pd.read_parquet(p + "_segments.parquet"); m = json.load(open(p + ".json"))
    cal = m["anat"]["eye"]["caliber"]; v2a = m["anat"]["eye"]["vein_to_artery"]
    x, y, z = n.x.to_numpy(), n.y.to_numpy(), n.depth.to_numpy()
    mx, my = 0.5 * (x[s.a] + x[s.b]), 0.5 * (y[s.a] + y[s.b])
    inw = (mx > win[0]) & (mx < win[1]) & (my > win[2]) & (my < win[3])
    s = s[inw]
    segs = np.stack([np.c_[x[s.a], y[s.a]], np.c_[x[s.b], y[s.b]]], axis=1)
    role, kind, bed = s.role.to_numpy(), s.kind.to_numpy(), s.bed.to_numpy()
    davg = 2000 * s.radius.to_numpy() / np.where(kind == 2, cal * v2a, cal)
    def add(mask, colour, lw, zorder=1):
        ax.add_collection(LineCollection(segs[mask], colors=colour, linewidths=lw, zorder=zorder))
    add((role != 0) & (bed == 1) & (kind == 3), "0.55", 0.8)
    add((role != 0) & (bed == 1) & (kind != 3), "green", 1.6, 2)
    add((role != 0) & (bed == 4), "purple", 1.2, 2)
    add((role != 0) & (bed == 0), "0.85", 0.5, 0)
    add((role == 0) & (kind == 1) & (davg >= 15), "red", 3.0, 3)
    add((role == 0) & (kind == 2) & (davg >= 15), "blue", 3.0, 3)
    add((role == 0) & (kind == 1) & (davg < 15), "orange", 2.0, 4)
    add((role == 0) & (kind == 2) & (davg < 15), "deepskyblue", 2.0, 4)
    ax.set_xlim(win[0], win[1]); ax.set_ylim(win[2], win[3]); ax.set_aspect("equal")
    ax.set_title(f"{name} 6001: bed 1 grey, its wide pieces green, between beds purple, nerve fibre bed light; kept A red / V blue; twigs below 15 um orange / light blue", fontsize=8)
fig.tight_layout(); fig.savefig("work/look/twigs_three_designs.png", dpi=80)
