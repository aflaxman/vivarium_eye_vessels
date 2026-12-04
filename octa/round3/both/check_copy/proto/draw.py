"""Two drawings of a network itself (not through an instrument): the wiring in a window of
1 x 1 mm, and a section through the fovea with the layer boundaries.

    python draw.py wiring NETWORK_PREFIX OUT.png [cx cy]
    python draw.py section NETWORK_PREFIX OUT.png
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
import layers as L

# colours checked with the palette validator of the charting guide (all pairs, light surface)
RED, BLUE = "#ec4647", "#257de0"
BED = {0: "#666666", 1: "#00b894", 2: "#f2a600", 3: "#7a3fa0", 4: "#191919"}
BED_NAME = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep"}
INK, SOFT = "#191919", "#666666"
DOWN, UP, BRIDGE, TREE = 6, 7, 8, 0


def _arrays(nodes, seg):
    x, y, z = (nodes[c].to_numpy() for c in ("x", "y", "depth"))
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    return x, y, z, a, b


def wiring(prefix: str, path: str, centre: tuple[float, float] = (-0.85, 0.55), side: float = 1.0) -> None:
    nodes, seg, meta = ix.load(prefix)
    x, y, z, a, b = _arrays(nodes, seg)
    kind, bed, role, radius = (seg[c].to_numpy() for c in ("kind", "bed", "role", "radius"))
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (np.abs(mx - centre[0]) < side / 2 + 0.03) & (np.abs(my - centre[1]) < side / 2 + 0.03)
    panel_in = 5.0
    fig, axes = plt.subplots(2, 2, figsize=(2 * panel_in + 1.2, 2 * panel_in + 1.5), dpi=150)
    per_mm = panel_in * 72.0 / side  # points per mm: vessels are drawn at their true lumen
    colour = np.where(kind == 1, RED, np.where(kind == 2, BLUE, "")).astype(object)
    for k, c in BED.items():
        colour[(kind == 3) & (bed == k)] = c
    node_bed = {}
    for k in (1, 2, 3):
        flag = np.zeros(len(x), bool)
        m = bed == k
        flag[a[m]] = True
        flag[b[m]] = True
        node_bed[k] = flag
    link = seg["link"].to_numpy()
    panels = [("all beds", None), ("superficial bed and the drawn vessels", 1), ("intermediate bed", 2), ("deep bed", 3)]
    for ax, (title, which) in zip(axes.ravel(), panels):
        if which is None:
            pick = inside
            order = np.argsort(np.where(kind == 3, -bed.astype(float), 5.0 + 1e3 * radius)[pick], kind="stable")  # deep first, wide vessels on top
        else:
            pick = inside & (bed == which)
            order = np.argsort(radius[pick], kind="stable")
        idx = np.flatnonzero(pick)[order]
        lines = np.stack([np.column_stack([x[a[idx]], y[a[idx]]]), np.column_stack([x[b[idx]], y[b[idx]]])], axis=1)
        widths = np.maximum(2.0 * radius[idx] * per_mm, 0.6)
        ax.add_collection(LineCollection(lines, colors=list(colour[idx]), linewidths=widths, capstyle="round"))
        # vessels that connect beds: one mark where each passes from one bed to the next
        con = inside & (bed == 4)
        if which is not None:
            con &= node_bed[which][a] | node_bed[which][b] | ((which == 1) & (role != BRIDGE) & (np.minimum(z[a], z[b]) < 0.07))
        for r_, marker, face, edge, size in ((DOWN, "o", "white", RED, 62), (UP, "s", "white", BLUE, 54), (BRIDGE, "D", INK, INK, 12)):
            m = con & (role == r_)
            if not m.any():
                continue
            first = np.unique(link[m], return_index=True)[1]
            rows = np.flatnonzero(m)[first]
            if which is not None:  # the end of the vessel that lies in this bed
                at_a = node_bed[which][a[rows]] if which != 1 else (z[a[rows]] <= z[b[rows]])
                ends = np.where(at_a, a[rows], b[rows])
                # the mark sits on the end of the whole vessel in this bed: search all its pieces
                px_, py_ = [], []
                for l_ in link[rows]:
                    pieces = np.flatnonzero(link == l_)
                    cand = np.r_[a[pieces], b[pieces]]
                    zz = z[cand]
                    j = cand[np.argmin(zz)] if which == 1 else cand[np.argmax(node_bed[which][cand] * 1.0 + 1e-3 * zz)]
                    px_.append(x[j])
                    py_.append(y[j])
                ax.scatter(px_, py_, s=size, marker=marker, facecolors=face, edgecolors=edge, linewidths=1.4, zorder=5)
            else:
                cxm = [np.mean(np.r_[x[a[link == l_]], x[b[link == l_]]]) for l_ in link[rows]]
                cym = [np.mean(np.r_[y[a[link == l_]], y[b[link == l_]]]) for l_ in link[rows]]
                ax.scatter(cxm, cym, s=size, marker=marker, facecolors=face, edgecolors=edge, linewidths=1.4, zorder=5)
        ax.set_xlim(centre[0] - side / 2, centre[0] + side / 2)
        ax.set_ylim(centre[1] - side / 2, centre[1] + side / 2)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=11, color=INK, loc="left")
        ax.tick_params(labelsize=8, colors=SOFT, length=2)
        for s in ax.spines.values():
            s.set_color("#cccccc")
        ax.set_xlabel("mm from the fovea (nasal positive)", fontsize=8, color=SOFT)
        ax.set_ylabel("mm (superior positive)", fontsize=8, color=SOFT)
        x0, y0 = centre[0] - side / 2 + 0.04, centre[1] - side / 2 + 0.04
        ax.plot([x0, x0 + 0.1], [y0, y0], color=INK, lw=2.5, solid_capstyle="butt", zorder=6)
        ax.text(x0 + 0.05, y0 + 0.015, "100 um", ha="center", va="bottom", fontsize=8, color=INK, zorder=6,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.8))
    handles = [
        Line2D([], [], color=RED, lw=3, label="arteriole (drawn artery, precapillary or descending arteriole)"),
        Line2D([], [], color=BLUE, lw=3, label="venule (drawn vein, postcapillary, collecting or ascending venule)"),
        Line2D([], [], color=BED[1], lw=2, label="capillary of the superficial bed"),
        Line2D([], [], color=BED[2], lw=2, label="capillary of the intermediate bed"),
        Line2D([], [], color=BED[3], lw=2, label="capillary of the deep bed"),
        Line2D([], [], color=BED[4], lw=2, label="capillary between two beds"),
        Line2D([], [], marker="o", color="none", markerfacecolor="white", markeredgecolor=RED, markeredgewidth=1.4, markersize=8, label="arteriole going down to the next bed"),
        Line2D([], [], marker="s", color="none", markerfacecolor="white", markeredgecolor=BLUE, markeredgewidth=1.4, markersize=7.5, label="venule coming up from a deeper bed"),
        Line2D([], [], marker="D", color="none", markerfacecolor=INK, markeredgecolor=INK, markersize=4, label="capillary passing between beds"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8.5, frameon=False, labelcolor=INK)
    fig.suptitle(f"The graph of seed {meta['seed']} in a window of {side:g} x {side:g} mm at ({centre[0]:g}, {centre[1]:g}) mm: vessels at their true lumen",
                 fontsize=12, color=INK, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    fig.savefig(path)
    plt.close(fig)


def section(prefix: str, path: str, half_slab: float = 0.03) -> None:
    """Depth against position along the horizontal line through the fovea: the layer
    boundaries of the eye and every vessel within ``half_slab`` mm of the line."""
    nodes, seg, meta = ix.load(prefix)
    x, y, z, a, b = _arrays(nodes, seg)
    kind, bed, role, radius = (seg[c].to_numpy() for c in ("kind", "bed", "role", "radius"))
    eye = meta["traits"]
    half = meta["field"]["side"] / 2
    mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
    fig, axes = plt.subplots(2, 1, figsize=(13, 9.2), dpi=150)
    for ax, (lo, hi) in zip(axes, ((-half, half), (-1.0, 1.0))):
        xs = np.linspace(lo, hi, 1201)
        lay = L.layers(xs, np.zeros_like(xs), eye)
        total = 1e3 * lay["z_rpe"]
        bounds = [np.zeros_like(xs)] + [1e3 * lay[k] for k in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe")]
        names = ("nerve fibre layer", "ganglion cell layer", "inner plexiform layer", "inner nuclear layer", "outer plexiform layer", "outer nuclear layer to Bruch's membrane")
        shades = ("#e9e9e9", "#f7f7f7", "#e9e9e9", "#f7f7f7", "#e9e9e9", "#fbfbfb")
        for top, bottom, shade in zip(bounds[:-1], bounds[1:], shades):
            ax.fill_between(xs, total - top, total - bottom, color=shade, linewidth=0)
        for bound in bounds:
            ax.plot(xs, total - bound, color="#9a9a9a", lw=0.7)
        # direct labels at the nasal edge, where the layers are thick
        at = int(0.93 * len(xs))
        for top, bottom, name in zip(bounds[:-1], bounds[1:], names):
            if (bottom[at] - top[at]) > 7:
                ax.text(xs[at], total[at] - 0.5 * (top[at] + bottom[at]), name, fontsize=7.5, color=SOFT, ha="center", va="center")
        pick = (np.abs(my) < half_slab) & (mx > lo) & (mx < hi)
        here = L.layers(mx[pick], my[pick], eye)
        height = 1e3 * (here["z_rpe"] - mz[pick])
        col = np.where(kind[pick] == 1, RED, np.where(kind[pick] == 2, BLUE, "")).astype(object)
        for k, c in BED.items():
            col[(kind[pick] == 3) & (bed[pick] == k)] = c
        d_um = 2e3 * radius[pick]
        size = np.clip((d_um / 6.5) ** 2 * (4.0 if hi - lo > 2.5 else 9.0), 2.0, 900.0)
        order = np.argsort(-size)
        ax.scatter(mx[pick][order], height[order], s=size[order], c=list(col[order]), linewidths=0.3, edgecolors="white", zorder=3)
        ax.set_xlim(lo, hi)
        ax.set_ylim(0, 1.06 * total.max())
        ax.set_xlabel("mm from the fovea along the horizontal meridian (temporal negative, towards the optic disc positive)", fontsize=9, color=SOFT)
        ax.set_ylabel("um above Bruch's membrane", fontsize=9, color=SOFT)
        ax.tick_params(labelsize=8, colors=SOFT, length=2)
        for s in ax.spines.values():
            s.set_color("#cccccc")
        ax.set_title(f"vessels within {1e3 * half_slab:.0f} um of the line, {'whole field' if hi - lo > 2.5 else 'the foveal pit'} (height drawn {'about 6' if hi - lo > 2.5 else 'about 2'} times enlarged)",
                     fontsize=10, color=INK, loc="left")
        ring = np.asarray(meta["avascular_zone_outline_mm"])
        on_line = ring[np.abs(ring[:, 1]) < 0.03]
        for q in on_line:
            ax.axvline(q[0], color=INK, lw=0.6, ls=(0, (3, 3)), zorder=1)
        if len(on_line):
            ax.text(float(on_line[:, 0].max()) + 0.01 * (hi - lo), 1.02 * total.max(), "edge of the avascular zone", fontsize=7.5, color=INK, va="center")
    handles = [Line2D([], [], marker="o", color="none", markerfacecolor=c, markeredgecolor="white", markersize=7, label=n) for c, n in
               ((RED, "arteriole"), (BLUE, "venule"), (BED[0], "capillary of the nerve fibre layer"), (BED[1], "capillary of the superficial bed"),
                (BED[2], "capillary of the intermediate bed"), (BED[3], "capillary of the deep bed"), (BED[4], "capillary between two beds"))]
    fig.legend(handles=handles, loc="lower center", ncol=7, fontsize=8.5, frameon=False, labelcolor=INK)
    fig.suptitle(f"Section through the fovea of seed {meta['seed']}: layer boundaries of the eye and its vessels (a dot is one piece of vessel; its size follows the lumen)",
                 fontsize=11.5, color=INK, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0.045, 1, 0.965))
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    what, prefix, out = sys.argv[1:4]
    if what == "wiring":
        centre = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (-0.85, 0.55)
        wiring(prefix, out, centre)
    else:
        section(prefix, out)
