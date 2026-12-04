"""A drawing of the graph itself: arterioles red, venules blue, capillaries by bed, connecting vessels marked."""
from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

import interchange as ix

BED_COLOUR = {0: "#b8860b", 1: "#2e8b57", 2: "#8a2be2", 3: "#ff8c00"}
BED_NAME = {0: "nerve fibre layer bed", 1: "superficial bed", 2: "intermediate bed", 3: "deep bed"}


def wiring(prefix: str, out: str, window: tuple[float, float, float, float], title: str = "") -> None:
    nodes, segs, meta = ix.load(prefix)
    xy = nodes[["x", "y"]].to_numpy()
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    mid = 0.5 * (xy[a] + xy[b])
    pad = 0.05
    show = (mid[:, 0] > window[0] - pad) & (mid[:, 0] < window[2] + pad) & (mid[:, 1] > window[1] - pad) & (mid[:, 1] < window[3] + pad)
    segs = segs[show]
    a, b = a[show], b[show]
    lines = np.stack([xy[a], xy[b]], axis=1)
    span = window[2] - window[0]
    fig, ax = plt.subplots(figsize=(13, 13))
    points_per_mm = 13 * 72 * 0.86 / span
    kind, bed, role, radius = segs["kind"].to_numpy(), segs["bed"].to_numpy(), segs["role"].to_numpy(), segs["radius"].to_numpy()
    width = np.maximum(2 * radius * points_per_mm, 0.6)
    capillary = kind == ix.CAPILLARY
    for code in (3, 2, 1, 0):
        pick = capillary & (bed == code)
        ax.add_collection(LineCollection(lines[pick], colors=BED_COLOUR[code], linewidths=width[pick], alpha=0.85, capstyle="round"))
    link = capillary & (bed == ix.CONNECTING)
    ax.add_collection(LineCollection(lines[link], colors="k", linewidths=1.2, capstyle="round"))
    spoke = (kind == ix.VEIN) & (bed == ix.DEEP)
    ax.add_collection(LineCollection(lines[spoke], colors="#1e90ff", linewidths=width[spoke], alpha=0.9, capstyle="round"))
    for k, colour in ((ix.VEIN, "#1f3fbf"), (ix.ARTERY, "#d62728")):
        pick = (kind == k) & (bed != ix.CONNECTING) & ~spoke
        ax.add_collection(LineCollection(lines[pick], colors=colour, linewidths=width[pick], capstyle="round"))
    # connecting vessels: a marker at the deeper end
    depth = nodes["depth"].to_numpy()
    conn = (bed == ix.CONNECTING) & ~capillary
    deeper = np.where(depth[a] > depth[b], a, b)
    for k, colour, marker in ((ix.ARTERY, "#d62728", "v"), (ix.VEIN, "#1f3fbf", "^")):
        pick = conn & (kind == k)
        ax.add_collection(LineCollection(lines[pick], colors=colour, linewidths=1.0, linestyles=":"))
        ax.scatter(xy[deeper[pick], 0], xy[deeper[pick], 1], s=46, marker=marker, facecolor="white", edgecolor=colour, linewidths=1.6, zorder=5)
    ax.scatter(xy[deeper[link], 0], xy[deeper[link], 1], s=22, marker="o", facecolor="white", edgecolor="k", linewidths=1.2, zorder=5)
    ax.set_xlim(window[0], window[2])
    ax.set_ylim(window[1], window[3])
    ax.set_aspect("equal")
    ax.set_xlabel("mm (nasal to the right)")
    ax.set_ylabel("mm (superior up)")
    handles = [Line2D([], [], color="#d62728", lw=3, label="arterioles (tree and channels)"), Line2D([], [], color="#1f3fbf", lw=3, label="venules (tree and channels)"),
               Line2D([], [], color="#1e90ff", lw=3, label="collecting venules of the deep bed (in its plane)")]
    handles += [Line2D([], [], color=BED_COLOUR[c], lw=2, label=BED_NAME[c]) for c in (0, 1, 2, 3)]
    handles += [Line2D([], [], color="#d62728", marker="v", mfc="white", ls=":", label="arteriole going down (dive, terminal arteriole)"),
                Line2D([], [], color="#1f3fbf", marker="^", mfc="white", ls=":", label="venule coming up"),
                Line2D([], [], color="k", marker="o", mfc="white", lw=1.2, label="capillary link between beds")]
    ax.legend(handles=handles, loc="upper left", fontsize=8, framealpha=0.92)
    ax.set_title(title or f"seed {meta['seed']}: the graph in a window of {span:g} mm")
    fig.tight_layout()
    fig.savefig(out, dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    x0, y0, size = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    wiring(sys.argv[1], sys.argv[2], (x0, y0, x0 + size, y0 + size))
