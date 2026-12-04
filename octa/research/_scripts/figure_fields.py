"""Figures of point 1: a field of an eye with its arteries, veins and terminals, and
beside it the map of the distance to the nearest vessel.

Usage: figure_fields.py [SEED ...] (default 2001 2002); needs cache/maps_<seed>.npz and
cache/fields_<seed>.json from measure_fields.py. Writes
figures/code_field_seed<seed>_<3mm|6mm>.png
"""

from __future__ import annotations

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN

FIELDS = (("fovea_3mm", "3mm"), ("fovea_6mm", "6mm"))
CLIP_UM = 150.0
PANEL_IN = 7.2  # side of a panel in inches


def draw(seed: int, field_name: str, tag: str) -> None:
    state, nodes = c.load(seed)
    anat = state["anat"]
    a = c.node_arrays(nodes)
    with open(c.CACHE / f"fields_{seed}.json") as f:
        measured = json.load(f)["fields"][field_name]
    maps = np.load(c.CACHE / f"maps_{seed}.npz")
    distance = maps[f"{field_name}__any"]
    cx, cy, half = c.fields(anat)[field_name]
    extent = (cx - half, cx + half, cy - half, cy + half)
    points_per_mm = PANEL_IN * 72.0 / (2 * half)

    # layout in inches: margins, two square panels, the colour bar and its label
    left_in, gap_in, bar_gap_in, bar_in, bar_label_in = 0.75, 0.85, 0.22, 0.2, 0.95
    bottom_in, top_in = 1.05, 1.2
    width = left_in + 2 * PANEL_IN + gap_in + bar_gap_in + bar_in + bar_label_in
    height = bottom_in + PANEL_IN + top_in
    fig = plt.figure(figsize=(width, height), facecolor="white")
    panel_w, panel_h = PANEL_IN / width, PANEL_IN / height
    left = fig.add_axes([left_in / width, bottom_in / height, panel_w, panel_h])
    right_x = (left_in + PANEL_IN + gap_in) / width
    right = fig.add_axes([right_x, bottom_in / height, panel_w, panel_h])
    bar_axes = fig.add_axes(
        [right_x + panel_w + bar_gap_in / width, bottom_in / height, bar_in / width, panel_h]
    )

    # --- left: the vessels at their true widths, veins under arteries ---------------
    margin = 0.3
    seg = np.flatnonzero(a["parent"] >= 0)
    start, end = a["xy"][a["parent"][seg]], a["xy"][seg]
    near = (
        (np.maximum(start[:, 0], end[:, 0]) > extent[0] - margin)
        & (np.minimum(start[:, 0], end[:, 0]) < extent[1] + margin)
        & (np.maximum(start[:, 1], end[:, 1]) > extent[2] - margin)
        & (np.minimum(start[:, 1], end[:, 1]) < extent[3] + margin)
    )
    seg, start, end = seg[near], start[near], end[near]
    for vt, color, z in ((VEIN, c.VEIN_COLOR, 2), (ARTERY, c.ARTERY_COLOR, 3)):
        of = a["vtype"][seg] == vt
        widths = np.maximum(a["diameter_um"][seg][of] / 1000.0 * points_per_mm, 0.7)
        lines = LineCollection(
            np.stack([start[of], end[of]], axis=1), colors=color, linewidths=widths, zorder=z
        )
        lines.set_capstyle("round")
        left.add_collection(lines)
    inside = c.in_field(a["xy"], (cx, cy, half))
    size = 30 if half < 2 else 15
    for vt, color, marker in ((VEIN, c.VEIN_COLOR, "s"), (ARTERY, c.ARTERY_COLOR, "o")):
        chosen = inside & a["terminal"] & (a["vtype"] == vt)
        left.scatter(
            a["xy"][chosen, 0],
            a["xy"][chosen, 1],
            s=size,
            marker=marker,
            facecolor="white",
            edgecolor=color,
            linewidths=1.3,
            zorder=5,
        )
    theta = np.linspace(0, 2 * np.pi, 361)
    unit = np.column_stack([np.cos(theta), np.sin(theta)])
    faz = c.faz_radius_towards(unit, anat)[:, None] * unit
    for axes in (left, right):
        axes.plot(faz[:, 0], faz[:, 1], color=c.INK, linewidth=1.0, zorder=6)
        axes.plot([0], [0], marker="+", color=c.INK, markersize=8, zorder=6)
        axes.set_xlim(extent[0], extent[1])
        axes.set_ylim(extent[2], extent[3])
        axes.set_aspect("equal")
        axes.tick_params(colors=c.INK_2, labelsize=8.5, length=3)
        axes.set_xlabel("x, mm (nasal to the right)", color=c.INK_2, fontsize=9.5)
        for spine in axes.spines.values():
            spine.set_color(c.AXIS)
    left.set_ylabel("y, mm (superior up)", color=c.INK_2, fontsize=9.5)
    n_a, n_v = measured["terminals_artery"], measured["terminals_vein"]
    left.set_title(
        "Drawn vessels at their true calibers\n"
        f"{n_a} arterial and {n_v} venous terminals; "
        f"{measured['length_mm_per_mm2']['total']['all']:.1f} mm of vessel per mm$^2$ of field",
        loc="left", fontsize=10.5, color=c.INK, linespacing=1.35,
    )
    handles = [
        Line2D([], [], color=c.ARTERY_COLOR, linewidth=3, label="artery"),
        Line2D([], [], color=c.VEIN_COLOR, linewidth=3, label="vein"),
        Line2D([], [], marker="o", linestyle="", markerfacecolor="white", markeredgecolor=c.ARTERY_COLOR, markeredgewidth=1.3, markersize=6.5, label="arterial terminal"),
        Line2D([], [], marker="s", linestyle="", markerfacecolor="white", markeredgecolor=c.VEIN_COLOR, markeredgewidth=1.3, markersize=6.5, label="venous terminal"),
        Line2D([], [], color=c.INK, linewidth=1.0, label="planned avascular zone; + fovea"),
    ]
    fig.legend(
        handles=handles, loc="lower left", bbox_to_anchor=((left_in - 0.1) / width, 0.12 / height),
        ncol=5, frameon=False, fontsize=9.5, labelcolor=c.INK, handlelength=1.6, columnspacing=1.6,
    )

    # --- right: the distance to the nearest vessel ---------------------------------
    cmap = LinearSegmentedColormap.from_list("blue_ramp", ("#ffffff",) + c.SEQUENTIAL_BLUE)
    image = right.imshow(
        distance, extent=extent, origin="lower", cmap=cmap, vmin=0.0, vmax=CLIP_UM,
        interpolation="nearest", zorder=1,
    )
    tissue = measured["distance_um_tissue"]["any"]
    right.set_title(
        "Distance to the nearest vessel centreline, on a grid of 10 um\n"
        f"Outside the planned avascular zone: median {tissue['median']:.0f} um, 90 % of "
        f"the tissue within {tissue['p90']:.0f} um, 99 % within {tissue['p99']:.0f} um, "
        f"largest {tissue['max']:.0f} um",
        loc="left", fontsize=10.5, color=c.INK, linespacing=1.35,
    )
    bar = fig.colorbar(image, cax=bar_axes, extend="max")
    bar.set_label("distance to the nearest vessel, um", fontsize=9.5, color=c.INK_2)
    bar.ax.tick_params(colors=c.INK_2, labelsize=8.5)
    bar.outline.set_edgecolor(c.AXIS)
    fig.text(
        right_x, 0.3 / height,
        f"The colour scale ends at {CLIP_UM:.0f} um; in the avascular zone the distance "
        f"rises to {measured['distance_um_field']['any']['max']:.0f} um.",
        fontsize=9.5, color=c.INK_2,
    )
    fig.suptitle(
        f"Eye of seed {seed}, {c.FIELD_TITLES[field_name]}: what the package draws today "
        "and the gap a capillary bed has to fill",
        x=left_in / width, y=1 - 0.3 / height, ha="left", fontsize=13, color=c.INK,
    )
    out = c.FIGURES / f"code_field_seed{seed}_{tag}.png"
    fig.savefig(out, dpi=130, facecolor="white")
    plt.close(fig)
    print("wrote", out)


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or [2001, 2002]
    for seed in seeds:
        for field_name, tag in FIELDS:
            draw(seed, field_name, tag)


if __name__ == "__main__":
    main()
