"""Second judge of the mended bed: the GRAPH of a patch drawn as it stands in the tables (no renderer, no device, no real scan):
every piece at the width of its lumen; the bed of the nerve fibre layer, its links and its ties each in one colour, drawn
vessels dark, the other beds light. One panel per network, the same window in each.
    python jp_graph.py OUT.png "TITLE" X0 Y0 SIDE_MM "LABEL=PREFIX" ["LABEL=PREFIX" ...]"""
import sys
import textwrap
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
import interchange as ix

INK, INK2, SURFACE = "#191919", "#666666", "#ffffff"
BED, LINK, TIE = "#257de0", "#f47230", "#00b894"     # validated: dataviz validate_palette.js, light surface; labels in the legend
DRAWN_A, DRAWN_V, OTHER = "#4a4a4a", "#8a8a8a", "#d2d2d2"


def panel(ax, prefix: str, x0: float, y0: float, side: float, points_per_mm: float) -> dict:
    nodes, seg, _meta = ix.load(prefix)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    pad = 0.03
    inside = (mx > x0 - pad) & (mx < x0 + side + pad) & (my > y0 - pad) & (my < y0 + side + pad)
    role, bed, kind, radius = (seg[c].to_numpy() for c in ("role", "bed", "kind", "radius"))
    groups = [
        ("other beds", inside & (role != 0) & (bed != 0) & ~((bed == 4) & np.isin(role, (1, 2, 11))), OTHER, 1),
        ("drawn vein", inside & (role == 0) & (kind == 2), DRAWN_V, 2),
        ("drawn artery", inside & (role == 0) & (kind == 1), DRAWN_A, 3),
        ("tie", inside & (bed == 4) & np.isin(role, (1, 2)), TIE, 4),
        ("link", inside & (role == 11), LINK, 5),
        ("bed", inside & (bed == 0), BED, 6),
    ]
    count = {}
    for name, pick, colour, z in groups:
        i = np.flatnonzero(pick)
        count[name] = int(len(i))
        if not len(i):
            continue
        lines = np.stack([np.column_stack([x[a[i]], y[a[i]]]), np.column_stack([x[b[i]], y[b[i]]])], axis=1)
        ax.add_collection(LineCollection(lines, colors=colour, linewidths=np.maximum(2.0 * radius[i] * points_per_mm, 0.35), capstyle="round", zorder=z))
    ax.set_xlim(x0, x0 + side); ax.set_ylim(y0, y0 + side); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(INK2); s.set_linewidth(0.6)
    bar = 0.1
    ax.plot([x0 + 0.03 * side, x0 + 0.03 * side + bar], [y0 + 0.035 * side] * 2, color=INK, linewidth=2.0, solid_capstyle="butt", zorder=9)
    ax.text(x0 + 0.03 * side + bar / 2, y0 + 0.05 * side, "100 um", ha="center", va="bottom", fontsize=8, color=INK, zorder=9,
            bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.0, alpha=0.85))
    return count


def main() -> None:
    out, title, x0, y0, side = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    items = [s.split("=", 1) for s in sys.argv[6:]]
    width = 5.2
    n = len(items)
    title = textwrap.fill(title, width=62 * n)
    title_lines, legend_rows = title.count("\n") + 1, {1: 3, 2: 2}.get(n, 1)
    top_in, bottom_in = 0.62 + 0.2 * title_lines, 0.22 + 0.24 * legend_rows
    height = width + top_in + bottom_in
    fig, axes = plt.subplots(1, n, figsize=(width * n + 0.3, height), facecolor=SURFACE)
    axes = np.atleast_1d(axes)
    fig.subplots_adjust(left=0.01, right=0.99, top=1 - top_in / height, bottom=bottom_in / height, wspace=0.03)
    box = axes[0].get_position()
    points_per_mm = box.width * fig.get_figwidth() * 72.0 / side
    for ax, (label, prefix) in zip(axes, items):
        count = panel(ax, prefix, x0, y0, side, points_per_mm)
        ax.set_title(f"{label}\n{count['bed']} pieces of the bed, {count['link']} of links, {count['tie']} of ties in the window", fontsize=9.5, color=INK)
    fig.suptitle(title, fontsize=10.5, color=INK, y=1 - 0.08 / height, va="top")
    handles = [Line2D([0], [0], color=BED, lw=3, label="bed of the nerve fibre layer (capillaries and joins)"),
               Line2D([0], [0], color=LINK, lw=3, label="its links to the superficial bed"),
               Line2D([0], [0], color=TIE, lw=3, label="its ties to drawn vessels"),
               Line2D([0], [0], color=DRAWN_A, lw=4, label="drawn artery"), Line2D([0], [0], color=DRAWN_V, lw=4, label="drawn vein"),
               Line2D([0], [0], color=OTHER, lw=3, label="the other beds and the vessels between them")]
    fig.legend(handles=handles, loc="lower center", ncol={1: 2, 2: 3}.get(n, 6), frameon=False, fontsize=8.5, labelcolor=INK, handlelength=1.6, columnspacing=1.4)
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    print("wrote", out)


if __name__ == "__main__":
    main()
