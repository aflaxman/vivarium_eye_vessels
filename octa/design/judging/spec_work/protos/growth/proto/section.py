"""A cross-section of a network: depth against position along a horizontal line, with the
layer boundaries of the eye and every vessel that the section cuts or runs in.

    python section.py PREFIX OUT.png [Y0 [X_FROM X_TO]]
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
from grow_eye import grown
from layers import Layers

COLOUR = {"art": "#c0392b", "ven": "#2c5aa0", ix.NFL_BED: "#c9a227", ix.SUPERFICIAL: "#2e9e4f", ix.INTERMEDIATE: "#8e44ad",
          ix.DEEP: "#e67e22", ix.CONNECTING: "#555555"}
BOUNDARY = (("nfl", "NFL / GCL"), ("gcl", "GCL / IPL"), ("ipl", "IPL / INL"), ("inl", "INL / OPL"), ("opl", "OPL / ONL"))


def draw(prefix: str, out: str, cache: str, y0: float = 0.0, x_range: tuple[float, float] | None = None, slab: float = 0.02) -> None:
    nodes, seg, meta = ix.load(prefix)
    state, _ = grown(meta["seed"], cache)
    lay = Layers(state["anat"], meta["seed"])
    (cx, _), side = meta["field"]["centre"], meta["field"]["side"]
    x_range = x_range or (cx - side / 2, cx + side / 2)
    x, y, d = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    near = (np.minimum(y[a], y[b]) < y0 + slab) & (np.maximum(y[a], y[b]) > y0 - slab)
    near &= (np.maximum(x[a], x[b]) > x_range[0]) & (np.minimum(x[a], x[b]) < x_range[1])
    s = seg[near]
    a, b = s["a"].to_numpy(), s["b"].to_numpy()
    xs = np.linspace(*x_range, 1201)
    bounds = lay.boundaries(xs, np.full_like(xs, y0))
    fig, axes = plt.subplots(2, 1, figsize=(15, 9.5), gridspec_kw=dict(height_ratios=[1.0, 1.5]))
    kind, bed, role, radius = s["kind"].to_numpy(), s["bed"].to_numpy(), s["role"].to_numpy(), s["radius"].to_numpy()

    def colour_of(i: int) -> str:
        if role[i] == 0 or role[i] in (1, 6, 8, 9, 10, 11):
            return COLOUR["art"] if kind[i] == ix.ARTERY else COLOUR["ven"]
        if role[i] == 7:
            return COLOUR[ix.CONNECTING]
        return COLOUR[int(bed[i])]

    colours = [colour_of(i) for i in range(len(s))]
    for ax, shape in zip(axes, (True, False)):
        rpe = bounds["rpe"] * 1000
        top = rpe if shape else np.zeros_like(rpe)  # height of the inner limiting membrane over the pigment epithelium
        sign = -1.0
        level = lambda depth_um, at_x: (np.interp(at_x, xs, rpe) - depth_um) if shape else depth_um
        ax.plot(xs, level(np.zeros_like(xs), xs), color="black", lw=1.6)
        # the names of the boundaries stand outside the frame, at the height each has at the right edge
        right = xs[-1]
        offset = 0.012 * (xs[-1] - xs[0])
        names = [("inner limiting membrane", level(0.0, right))]
        for name, label in BOUNDARY:
            ax.plot(xs, level(bounds[name] * 1000, xs), color="#888888", lw=0.9)
            names.append((label, level(bounds[name][-1] * 1000, right)))
        if shape:
            ax.plot(xs, np.zeros_like(xs), color="black", lw=1.6)
            names.append(("pigment epithelium", 0.0))
        # keep the names apart where two boundaries lie close together
        gap = (14.0 if shape else 10.0)
        names.sort(key=lambda item: item[1])
        placed = []
        for label, at in names:
            where = at if not placed else max(at, placed[-1][1] + gap)
            placed.append((label, where))
        for label, where in placed:
            ax.text(right + offset, where, label, fontsize=8.5, color="#333333", va="center", ha="left", clip_on=False)
        # a vessel that the section cuts is a disc of its lumen; one that runs in it is a line
        ma, mb = 0.5 * (x[a] + x[b]), 0.5 * (d[a] + d[b]) * 1000
        run = np.hypot(x[a] - x[b], (d[a] - d[b])) > 0.6 * np.hypot(np.hypot(x[a] - x[b], y[a] - y[b]), d[a] - d[b])
        lines = np.stack([np.column_stack([x[a], level(d[a] * 1000, x[a])]), np.column_stack([x[b], level(d[b] * 1000, x[b])])], axis=1)
        width_pts = 2000 * radius * (72 * 0.80 * (5.5 if not shape else 3.6) / (ax.get_ylim()[1] - ax.get_ylim()[0] or 1))
        span = (250.0 if not shape else 380.0)
        points_per_um = 72 * (5.3 if not shape else 3.3) / span
        ax.add_collection(LineCollection(lines[run], colors=[c for c, r in zip(colours, run) if r],
                                         linewidths=np.maximum(2000 * radius[run] * points_per_um, 0.6), capstyle="round", alpha=0.9))
        cut = ~run
        ax.scatter(ma[cut], level(mb[cut], ma[cut]), s=np.maximum((2000 * radius[cut] * points_per_um) ** 2, 2.0),
                   c=[c for c, r in zip(colours, cut) if r], linewidths=0, alpha=0.9, zorder=3)
        ax.set_xlim(*x_range)
        if shape:
            ax.set_ylim(-10, 370)
            ax.set_ylabel("height over the pigment epithelium, um")
            ax.set_title(f"Seed {meta['seed']}: section along y = {y0:g} mm, vessels within {1000 * slab:.0f} um of it. Above: the shape of the retina; below: depth under the inner limiting membrane", fontsize=11, loc="left")
        else:
            ax.set_ylim(250, -8)
            ax.set_ylabel("depth below the inner limiting membrane, um")
            ax.set_xlabel("mm from the fovea along the horizontal meridian (disc at positive x)")
    handles = [Line2D([], [], color=COLOUR["art"], lw=3, label="arteriole (tree, feeding and terminal arterioles)"),
               Line2D([], [], color=COLOUR["ven"], lw=3, label="venule (tree, collecting venules)"),
               Line2D([], [], color=COLOUR[ix.NFL_BED], lw=2, label="capillaries of the nerve fibre layer"),
               Line2D([], [], color=COLOUR[ix.SUPERFICIAL], lw=2, label="superficial bed"),
               Line2D([], [], color=COLOUR[ix.INTERMEDIATE], lw=2, label="intermediate bed"),
               Line2D([], [], color=COLOUR[ix.DEEP], lw=2, label="deep bed"),
               Line2D([], [], color=COLOUR[ix.CONNECTING], lw=2, label="capillary between beds")]
    axes[1].legend(handles=handles, loc="lower left", ncol=4, fontsize=9, frameon=True)
    fig.tight_layout(rect=(0, 0, 0.9, 1))
    fig.savefig(out, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    args = sys.argv[1:]
    y0 = float(args[2]) if len(args) > 2 else 0.0
    x_range = (float(args[3]), float(args[4])) if len(args) > 4 else None
    from pathlib import Path
    draw(args[0], args[1], str(Path(__file__).resolve().parent.parent / "cache"), y0, x_range)
