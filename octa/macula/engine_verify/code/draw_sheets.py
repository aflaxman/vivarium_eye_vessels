"""Drawings of node tables, the unchanged eye beside the eye of the best variant. My own code.

    pyv.sh code/draw_sheets.py EYE [EYE ...]

Per eye, in sheets/: macula_EYE.png (3.2 mm about the fovea), mid_EYE.png (6.4 mm), pole_EYE.png (12 mm,
fovea and disc), wide_EYE.png (3.2 mm, only rows of 20 um and more) and over_EYE.png (3.2 mm: the unchanged
eye in grey under the eye of the variant in colour). Lumens are drawn to scale (in the 12 mm sheet no
thinner than 0.7 px). Arteries red, veins blue. Ticks at the border mark 1.5 and 2.4 mm from the fovea, the
two distances of the stage's reach; the cross is the fovea.
"""
from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection

from common import HERE, WORK

ARTERY = (200 / 255, 30 / 255, 30 / 255)
VEIN = (40 / 255, 70 / 255, 200 / 255)
PX = 780


def segments(nodes: pd.DataFrame, center: tuple[float, float], half: float, least_um: float = 0.0):
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(int)
    lumen = 2.0 * nodes["radius"].to_numpy(float)  # mm
    vtype = nodes["vtype"].to_numpy().astype(int)
    rows = np.flatnonzero(parent >= 0)
    mx, my = 0.5 * (x[rows] + x[parent[rows]]), 0.5 * (y[rows] + y[parent[rows]])
    keep = (np.abs(mx - center[0]) < half + 0.3) & (np.abs(my - center[1]) < half + 0.3)
    keep &= lumen[rows] * 1000.0 >= least_um
    rows = rows[keep]
    lines = np.stack([np.c_[x[parent[rows]], y[parent[rows]]], np.c_[x[rows], y[rows]]], axis=1)
    return lines, lumen[rows], vtype[rows]


def panel(ax, nodes, center, half, title, least_um=0.0, min_px=0.0, grey=None, ticks=True):
    ax.set_xlim(center[0] - half, center[0] + half)
    ax.set_ylim(center[1] - half, center[1] + half)
    ax.set_aspect("equal")
    ax.axis("off")
    per_mm = PX / (2 * half)  # pixels per mm
    to_points = 72.0 / 100.0  # dpi 100

    def add(table, colours, zorder):
        lines, lumen, vtype = segments(table, center, half, least_um)
        width = np.maximum(lumen * per_mm, min_px) * to_points
        for kind in (2, 1):
            sel = vtype == kind
            ax.add_collection(
                LineCollection(lines[sel], linewidths=width[sel], colors=[colours[kind]], capstyle="round", zorder=zorder)
            )

    if grey is not None:
        add(grey, {1: (0.62, 0.62, 0.62), 2: (0.62, 0.62, 0.62)}, 1)
    add(nodes, {1: ARTERY, 2: VEIN}, 2)
    ax.plot([0], [0], marker="+", color="k", markersize=6, markeredgewidth=0.6, zorder=3)
    if ticks:
        for reach in (1.5, 2.4):
            for sign in (-1, 1):
                if abs(sign * reach - center[0]) < half:
                    ax.plot([sign * reach] * 2, [center[1] - half, center[1] - half + 0.02 * 2 * half], color="k", lw=0.8, zorder=4)
                if abs(sign * reach - center[1]) < half:
                    ax.plot([center[0] - half, center[0] - half + 0.02 * 2 * half], [sign * reach] * 2, color="k", lw=0.8, zorder=4)
    bar = 0.5 if half < 2 else (1.0 if half < 4 else 2.0)
    x0, y0 = center[0] + half - bar - 0.04 * 2 * half, center[1] - half + 0.035 * 2 * half
    ax.plot([x0, x0 + bar], [y0, y0], color="k", lw=1.5, zorder=4)
    ax.text(x0 + bar / 2, y0 + 0.012 * 2 * half, f"{bar:g} mm", ha="center", va="bottom", fontsize=8, zorder=4)
    ax.text(center[0] - half + 0.02 * 2 * half, center[1] + half - 0.02 * 2 * half, title, ha="left", va="top", fontsize=9, zorder=4)


def sheet(path, panels):
    fig = plt.figure(figsize=(len(panels) * PX / 100, PX / 100), dpi=100)
    for k, args in enumerate(panels):
        ax = fig.add_axes([k / len(panels), 0, 1 / len(panels), 1])
        panel(ax, **args)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(path, flush=True)


def main(eyes: list[str]) -> None:
    out = HERE / "sheets"
    out.mkdir(exist_ok=True)
    for eye in eyes:
        base = pd.read_pickle(WORK / "nodes" / f"{eye}__base.pkl")
        best = pd.read_pickle(WORK / "nodes" / f"{eye}__best.pkl")
        faz = base.attrs["anat"]["eye"]["faz_radius"]
        tag = f"eye {eye} (zone {faz:.2f} mm)"
        sheet(out / f"macula_{eye}.png", [
            dict(nodes=base, center=(0, 0), half=1.6, title=f"{tag}: unchanged"),
            dict(nodes=best, center=(0, 0), half=1.6, title=f"{tag}: closing stage"),
        ])
        sheet(out / f"mid_{eye}.png", [
            dict(nodes=base, center=(0, 0), half=3.2, title=f"{tag}: unchanged"),
            dict(nodes=best, center=(0, 0), half=3.2, title=f"{tag}: closing stage"),
        ])
        sheet(out / f"pole_{eye}.png", [
            dict(nodes=base, center=(2.2, 0), half=6.0, title=f"{tag}: unchanged", min_px=0.7),
            dict(nodes=best, center=(2.2, 0), half=6.0, title=f"{tag}: closing stage", min_px=0.7),
        ])
        sheet(out / f"wide_{eye}.png", [
            dict(nodes=base, center=(0, 0), half=1.6, title=f"{tag}: unchanged, 20 um and more", least_um=20.0),
            dict(nodes=best, center=(0, 0), half=1.6, title=f"{tag}: closing stage, 20 um and more", least_um=20.0),
        ])
        sheet(out / f"over_{eye}.png", [
            dict(nodes=best, center=(0, 0), half=1.6, title=f"{tag}: closing stage over the unchanged eye (grey)", grey=base),
            dict(nodes=base, center=(0, 0), half=1.6, title=f"{tag}: unchanged over the closing stage (grey)", grey=best),
        ])


if __name__ == "__main__":
    main(sys.argv[1:])
