"""Draw the vessels of one bed about a place, nodes marked: python look_place.py DESIGN PREFIX X Y BED HALF_UM OUT.png"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import netlib as nl

design, prefix, x0, y0, bed, half, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]) / 1000, sys.argv[7]
net = nl.load(design, "x", prefix)
mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
near = (np.abs(mx - x0) < half * 1.2) & (np.abs(my - y0) < half * 1.2)
deg = net.degree()
fig, ax = plt.subplots(figsize=(7, 7), dpi=110)
colours = {0: "#999999", 1: "#c0392b", 2: "#2471a3", 3: "#1e8449", 4: "#8e44ad"}
for s in np.flatnonzero(near):
    if bed >= 0 and net.bed[s] != bed and not net.tree[s]:
        continue
    c = "k" if net.tree[s] else colours[int(net.bed[s])]
    ax.plot([1000 * (net.x[net.a[s]] - x0), 1000 * (net.x[net.b[s]] - x0)], [1000 * (net.y[net.a[s]] - y0), 1000 * (net.y[net.b[s]] - y0)], "-", color=c, lw=3 if net.tree[s] else 1.6, alpha=0.8)
    for n in (net.a[s], net.b[s]):
        ax.plot(1000 * (net.x[n] - x0), 1000 * (net.y[n] - y0), "o", color="orange" if deg[n] >= 3 else c, ms=6 if deg[n] >= 3 else 2.2)
ax.set_xlim(-1000 * half, 1000 * half); ax.set_ylim(-1000 * half, 1000 * half); ax.set_aspect("equal")
ax.set_title(f"{design}: bed {bed} about ({x0:.3f}, {y0:.3f}) mm; um; orange: nodes with three or more segments", fontsize=9)
ax.grid(alpha=0.3)
fig.savefig(out, bbox_inches="tight")
