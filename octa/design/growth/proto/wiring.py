"""A drawing of the graph itself in a small window: arterioles red, venules blue,
capillaries by bed, the vessels that connect beds marked.

    python wiring.py PREFIX OUT.png [CX CY SIDE]
"""

from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

import interchange as ix

BED_COLOUR = {ix.NFL_BED: "#c9a227", ix.SUPERFICIAL: "#2e9e4f", ix.INTERMEDIATE: "#8e44ad", ix.DEEP: "#e67e22"}
BED_NAME = {ix.NFL_BED: "capillaries of the nerve fibre layer", ix.SUPERFICIAL: "superficial bed",
            ix.INTERMEDIATE: "intermediate bed", ix.DEEP: "deep bed"}
MARK = {
    6: ("v", "#c0392b", "arteriole diving straight to the intermediate bed"),
    7: (".", "#555555", "capillary link between beds"),
    8: ("^", "#c0392b", "terminal arteriole into the deep bed"),
    9: ("s", "#2c5aa0", "venule of the intermediate bed"),
    10: ("o", "#2c5aa0", "collecting venule of the deep bed"),
}
ROLE_BEDS = {6: (ix.SUPERFICIAL, ix.INTERMEDIATE), 7: (ix.NFL_BED, ix.SUPERFICIAL, ix.INTERMEDIATE), 8: (ix.INTERMEDIATE, ix.DEEP),
             9: (ix.SUPERFICIAL, ix.INTERMEDIATE), 10: (ix.SUPERFICIAL, ix.INTERMEDIATE, ix.DEEP)}


def draw(prefix: str, out: str, centre: tuple[float, float] | None = None, side: float = 1.0, panels: bool = True) -> None:
    nodes, seg, meta = ix.load(prefix)
    if centre is None:
        c = meta["field"]["centre"]
        centre = (c[0] + 0.75, c[1] + 0.35)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    half = side / 2
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (np.abs(mx - centre[0]) < half + 0.05) & (np.abs(my - centre[1]) < half + 0.05)
    seg = seg[inside]
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    lines = np.stack([np.column_stack([x[a], y[a]]), np.column_stack([x[b], y[b]])], axis=1)
    width = 2000.0 * seg["radius"].to_numpy()  # um
    kind, bed, role = seg["kind"].to_numpy(), seg["bed"].to_numpy(), seg["role"].to_numpy()
    scale = 72.0 * 7.0 / (side * 1000.0)  # points per um in a 7 inch panel
    titles = ["all vessels", "superficial bed and nerve fibre layer", "intermediate bed", "deep bed"] if panels else ["all vessels"]
    fig, axes = plt.subplots(1, len(titles), figsize=(7.4 * len(titles), 8.0))
    axes = np.atleast_1d(axes)
    for ax, title in zip(axes, titles):
        ax.set_facecolor("white")
        show_beds = {
            "all vessels": (ix.NFL_BED, ix.SUPERFICIAL, ix.INTERMEDIATE, ix.DEEP),
            "superficial bed and nerve fibre layer": (ix.NFL_BED, ix.SUPERFICIAL),
            "intermediate bed": (ix.INTERMEDIATE,),
            "deep bed": (ix.DEEP,),
        }[title]
        for code in show_beds:
            m = (bed == code) & (kind == ix.CAPILLARY)
            ax.add_collection(LineCollection(lines[m], colors=BED_COLOUR[code], linewidths=np.maximum(width[m] * scale, 0.5), capstyle="round", zorder=2 + code))
        for code in show_beds:
            for vessel, colour in ((ix.VEIN, "#7fa3d9"), (ix.ARTERY, "#e08a80")):
                m = (bed == code) & (kind == vessel) & (role != 0)
                ax.add_collection(LineCollection(lines[m], colors=colour, linewidths=np.maximum(width[m] * scale, 0.6), capstyle="round", zorder=7))
        tree = role == 0
        ghost = title != "all vessels" and title != "superficial bed and nerve fibre layer"
        for vessel, colour in ((ix.VEIN, "#2c5aa0"), (ix.ARTERY, "#c0392b")):
            m = tree & (kind == vessel)
            ax.add_collection(LineCollection(lines[m], colors=colour, linewidths=np.maximum(width[m] * scale, 0.6), capstyle="round", zorder=8, alpha=0.18 if ghost else 1.0))
        for code, (marker, colour, _) in MARK.items():
            m = role == code
            if not m.any():
                continue
            if not set(ROLE_BEDS[code]) & set(show_beds):
                continue
            ax.add_collection(LineCollection(lines[m], colors=colour, linewidths=np.maximum(width[m] * scale, 0.8), capstyle="round", zorder=9, alpha=0.9))
            # one mark per vessel: at the node in its middle, or at the middle of a vessel of one piece
            ends, counts = np.unique(np.r_[a[m], b[m]], return_counts=True)
            middle = ends[counts >= 2]
            px, py = x[middle], y[middle]
            single = ~np.isin(a[m], middle) & ~np.isin(b[m], middle)
            px = np.r_[px, 0.5 * (lines[m][single, 0, 0] + lines[m][single, 1, 0])]
            py = np.r_[py, 0.5 * (lines[m][single, 0, 1] + lines[m][single, 1, 1])]
            ax.scatter(px, py, marker=marker, s=46 if code != 7 else 26, color=colour, edgecolors="white", linewidths=0.6, zorder=10)
        ax.set_xlim(centre[0] - half, centre[0] + half)
        ax.set_ylim(centre[1] - half, centre[1] + half)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=13, loc="left")
        ax.set_xlabel("mm", fontsize=9)
        ax.tick_params(labelsize=9)
    handles = [Line2D([], [], color="#c0392b", lw=3, label="arteriole of the node table"), Line2D([], [], color="#2c5aa0", lw=3, label="venule of the node table")]
    handles += [Line2D([], [], color="#e08a80", lw=2.5, label="precapillary arteriole of a bed (widened by its flow), feeding sprout"),
                Line2D([], [], color="#7fa3d9", lw=2.5, label="postcapillary venule of a bed, venules converging in the deep bed")]
    handles += [Line2D([], [], color=BED_COLOUR[c], lw=2, label=BED_NAME[c]) for c in BED_COLOUR]
    handles += [Line2D([], [], color=colour, marker=marker, lw=0, markersize=8, label=label) for marker, colour, label in MARK.values()]
    fig.legend(handles=handles, loc="lower center", ncol=4 if panels else 2, fontsize=10.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle(f"Wiring of seed {meta['seed']}: {side:g} x {side:g} mm at ({centre[0]:.2f}, {centre[1]:.2f}) mm (fovea at the origin, disc at positive x); "
                 "line widths are the lumens; the vessels of the node table are faint where a panel shows a bed below them", fontsize=13, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.20 if panels else 0.30, 1, 0.95))
    fig.savefig(out, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    args = sys.argv[1:]
    centre = (float(args[2]), float(args[3])) if len(args) > 3 else None
    side = float(args[4]) if len(args) > 4 else 1.0
    draw(args[0], args[1], centre, side)
