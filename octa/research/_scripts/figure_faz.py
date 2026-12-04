"""Figure of point 3: the distance to the nearest vessel along eight rays from the fovea.

Needs cache/faz_profiles.npz and cache/faz_<seed>.json from measure_faz.py.
Writes figures/code_faz_radial_profiles.png
"""

from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN

# where each direction sits in a 3 x 3 grid that is laid out like the fundus
PLACE = {135: (0, 0), 90: (0, 1), 45: (0, 2), 180: (1, 0), 0: (1, 2), 225: (2, 0), 270: (2, 1), 315: (2, 2)}
NAMES = {
    0: "nasal (0 degrees)",
    45: "nasal-superior (45 degrees)",
    90: "superior (90 degrees)",
    135: "temporal-superior (135 degrees)",
    180: "temporal (180 degrees)",
    225: "temporal-inferior (225 degrees)",
    270: "inferior (270 degrees)",
    315: "nasal-inferior (315 degrees)",
}
# radius of a circle of 0.27 mm^2, the avascular zone of OCT angiography that
# docs/model.md, section 3, quotes (0.25 to 0.28 mm^2 in four series)
ANGIO_RADIUS = float(np.sqrt(0.27 / np.pi))
EXAMPLE = 2001


def main() -> None:
    data = np.load(c.CACHE / "faz_profiles.npz")
    radii = data["radii"]
    measured = {}
    for seed in c.SEEDS:
        with open(c.CACHE / f"faz_{seed}.json") as f:
            measured[seed] = json.load(f)

    fig, grid = plt.subplots(3, 3, figsize=(15.5, 13.2), facecolor="white")
    fig.subplots_adjust(left=0.055, right=0.985, top=0.895, bottom=0.085, wspace=0.2, hspace=0.3)
    for angle, (row, col) in PLACE.items():
        axes = grid[row, col]
        planned = [
            next(d for d in measured[seed]["directions"] if int(d["angle_deg"]) == angle)["planned_radius_mm"]
            for seed in c.SEEDS
        ]
        axes.axvspan(min(planned), max(planned), color="#efefef", zorder=0, linewidth=0)
        axes.axvline(ANGIO_RADIUS, color=c.INK_2, linewidth=0.9, zorder=1)
        for seed, radius in zip(c.SEEDS, planned):
            profile = data[f"{seed}_{angle}_any"]
            axes.plot(radii, profile, color=c.VEIN_COLOR, linewidth=1.3, alpha=0.85, zorder=3)
            axes.plot(
                [radius], [np.interp(radius, radii, profile)], marker="o", markersize=6.5,
                markerfacecolor=c.INK, markeredgecolor="white", markeredgewidth=1.3, zorder=4,
            )
        axes.set_xlim(0, 1.5)
        axes.set_ylim(0, 520)
        axes.set_title(NAMES[angle], loc="left", fontsize=11, color=c.INK)
        axes.grid(True, color=c.GRID, linewidth=0.8)
        axes.set_axisbelow(True)
        axes.tick_params(colors=c.INK_2, labelsize=8.5, length=3)
        for name, spine in axes.spines.items():
            spine.set_visible(name in ("left", "bottom"))
            spine.set_color(c.AXIS)
        if row == 2:
            axes.set_xlabel("distance from the fovea along the ray, mm", color=c.INK_2, fontsize=9.5)
        if col == 0:
            axes.set_ylabel("distance to the nearest vessel, um", color=c.INK_2, fontsize=9.5)

    # the centre: the fovea of one eye with its planned zone, its sites and its vessels
    axes = grid[1, 1]
    state, nodes = c.load(EXAMPLE)
    anat = state["anat"]
    a = c.node_arrays(nodes)
    view = 0.95
    seg = np.flatnonzero(a["parent"] >= 0)
    start, end = a["xy"][a["parent"][seg]], a["xy"][seg]
    near = (np.abs(end[:, 0]) < view + 0.2) & (np.abs(end[:, 1]) < view + 0.2)
    seg, start, end = seg[near], start[near], end[near]
    bbox = axes.get_position()
    points_per_mm = bbox.width * fig.get_figwidth() * 72.0 / (2 * view)
    for angle in PLACE:
        u = np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle))])
        axes.plot([0, 1.5 * u[0]], [0, 1.5 * u[1]], color="#d0d0d0", linewidth=0.8, zorder=1)
    for vt, color, z in ((VEIN, c.VEIN_COLOR, 3), (ARTERY, c.ARTERY_COLOR, 4)):
        of = a["vtype"][seg] == vt
        widths = np.maximum(a["diameter_um"][seg][of] / 1000.0 * points_per_mm, 0.7)
        lines = LineCollection(np.stack([start[of], end[of]], axis=1), colors=color, linewidths=widths, zorder=z)
        lines.set_capstyle("round")
        axes.add_collection(lines)
    pts = state["pts"]
    shown = (np.abs(pts[:, 0]) < view) & (np.abs(pts[:, 1]) < view)
    axes.scatter(pts[shown, 0], pts[shown, 1], s=7, color="#8a8a8a", linewidths=0, zorder=2)
    theta = np.linspace(0, 2 * np.pi, 361)
    unit = np.column_stack([np.cos(theta), np.sin(theta)])
    faz = c.faz_radius_towards(unit, anat)[:, None] * unit
    axes.plot(faz[:, 0], faz[:, 1], color=c.INK, linewidth=1.2, zorder=6)
    axes.plot(ANGIO_RADIUS * unit[:, 0], ANGIO_RADIUS * unit[:, 1], color=c.INK_2, linewidth=0.9, zorder=6)
    axes.plot([0], [0], marker="+", color=c.INK, markersize=8, zorder=7)
    axes.set_xlim(-view, view)
    axes.set_ylim(-view, view)
    axes.set_aspect("equal")
    axes.set_title(f"The fovea of seed {EXAMPLE}, mm", loc="left", fontsize=11, color=c.INK)
    axes.tick_params(colors=c.INK_2, labelsize=8.5, length=3)
    for spine in axes.spines.values():
        spine.set_color(c.AXIS)

    handles = [
        Line2D([], [], color=c.VEIN_COLOR, linewidth=1.3, label="one eye (six eyes, seeds 2001 to 2006)"),
        Line2D([], [], marker="o", linestyle="", markerfacecolor=c.INK, markeredgecolor="white", markersize=7, label="where the ray leaves the planned avascular zone of that eye"),
        Line2D([], [], color="#dcdcdc", linewidth=7, label="range of that radius over the six eyes"),
        Line2D([], [], color=c.INK_2, linewidth=0.9, label=f"{ANGIO_RADIUS:.2f} mm: radius of a circle of 0.27 mm$^2$, the avascular zone of OCT angiography (docs/model.md, section 3)"),
    ]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.05, 0.004), ncol=2, frameon=False, fontsize=9.5, labelcolor=c.INK, columnspacing=2.0)
    centre_handles = [
        Line2D([], [], color=c.ARTERY_COLOR, linewidth=2.5, label="artery"),
        Line2D([], [], color=c.VEIN_COLOR, linewidth=2.5, label="vein"),
        Line2D([], [], marker="o", linestyle="", color="#8a8a8a", markersize=3.5, label="tissue site"),
        Line2D([], [], color=c.INK, linewidth=1.2, label="planned zone"),
    ]
    grid[1, 1].legend(handles=centre_handles, loc="upper left", bbox_to_anchor=(0.0, -0.07), ncol=4, frameon=False, fontsize=8.5, labelcolor=c.INK, handlelength=1.3, columnspacing=1.0, borderaxespad=0)
    nearest = [measured[seed]["fovea_to_nearest_um"]["any"] for seed in c.SEEDS]
    fig.suptitle(
        "The planned avascular zone against where the drawn vessels end: distance to the nearest vessel centreline along eight rays from the fovea\n"
        f"At the fovea the nearest vessel of the six eyes is {min(nearest):.0f} to {max(nearest):.0f} um away. "
        "A profile that touched zero at its dot would have a vessel on the planned outline in that direction.",
        x=0.055, y=0.975, ha="left", fontsize=12, color=c.INK, linespacing=1.4,
    )
    out = c.FIGURES / "code_faz_radial_profiles.png"
    fig.savefig(out, dpi=130, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main()
