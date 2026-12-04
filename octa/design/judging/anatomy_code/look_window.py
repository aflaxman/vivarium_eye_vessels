"""A picture of one window of the three designs side by side (vector drawing of the graph, not
an instrument): drawn arteries red, drawn veins blue, the chosen beds black, lumens to scale.
look_window.py NETWORK CX CY SIDE BEDS OUT   (BEDS e.g. 01 or 3)"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

import netlib as nl

name, cx, cy, side, beds, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), [int(c) for c in sys.argv[5]], sys.argv[6]
fig, axes = plt.subplots(1, 3, figsize=(21, 7.4), dpi=110)
for ax, design in zip(axes, ("mesh", "units", "growth")):
    net = nl.load(design, name)
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = (np.abs(mx - cx) < side / 2 + 0.05) & (np.abs(my - cy) < side / 2 + 0.05)
    points_per_mm = 7.0 * 72 / side
    for mask, colour, z in (
        (near & ~net.tree & np.isin(net.bed, beds) & (net.kind == 3), "black", 1),
        (near & ~net.tree & np.isin(net.bed, beds) & (net.kind == 1), "darkorange", 2),
        (near & ~net.tree & np.isin(net.bed, beds) & (net.kind == 2), "deepskyblue", 2),
        (near & ~net.tree & (net.bed == 4), "limegreen", 3),
        (near & net.tree & (net.kind == 1), "red", 4),
        (near & net.tree & (net.kind == 2), "blue", 4),
    ):
        idx = np.flatnonzero(mask)
        lines = np.stack([np.column_stack([net.x[net.a[idx]], net.y[net.a[idx]]]), np.column_stack([net.x[net.b[idx]], net.y[net.b[idx]]])], axis=1)
        ax.add_collection(LineCollection(lines, colors=colour, linewidths=np.maximum(2 * net.radius[idx] * points_per_mm, 0.4), zorder=z, capstyle="round"))
    ax.set_xlim(cx - side / 2, cx + side / 2)
    ax.set_ylim(cy - side / 2, cy + side / 2)
    ax.set_aspect("equal")
    ax.set_title(f"{design}: {name}, beds {beds}; drawn artery red, vein blue; not drawn: capillary black, artery orange, vein light blue, bed 4 green", fontsize=7)
fig.tight_layout()
fig.savefig(out)
print(out)
