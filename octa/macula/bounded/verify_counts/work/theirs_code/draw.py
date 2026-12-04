"""Sheets of node tables: one eye, a row of panels, one panel per variant.

    py.sh code/draw.py SEED [SEED ...] [--variants U,S,Bm,B0] [--pole] [--pole-only] [--looking]

Per eye in sheets/: eyeSEED_within_1p5mm.png (3 x 3 mm about the fovea) and eyeSEED_within_3mm.png (6 x 6 mm);
with --pole eyeSEED_posterior_pole.png (12 x 12 mm, fovea and nerve head; with --pole-only that sheet alone). Lumens are drawn to scale (in the
12 mm sheet no thinner than 0.7 px); arteries red, veins blue; the black outline is the planned avascular
zone of the eye (the engine's own outline); rows of 40 um and more lie on a yellow band; the cross is the
fovea; the dashed circle in the 6 mm sheet is the reach of the stage (2.4 mm). With --looking every sheet
is also written in two files (sheets/looking/: the first two variants, the others), which a viewer shows at full size.
No real picture is in any sheet: everything drawn is a node table of the model.
"""
from __future__ import annotations

import gzip
import pickle
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection

from common import HERE, LABEL, WORK

ARTERY = (200 / 255, 30 / 255, 30 / 255)
VEIN = (40 / 255, 70 / 255, 200 / 255)
MARK = (1.0, 0.82, 0.0)


def table(seed: int, name: str) -> pd.DataFrame:
    with gzip.open(WORK / "nodes" / f"{seed}__{name}.pkl.gz", "rb") as handle:
        return pickle.load(handle)


def segments(nodes: pd.DataFrame, center: tuple[float, float], half: float):
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(int)
    lumen = 2.0 * nodes["radius"].to_numpy(float)  # mm
    vtype = nodes["vtype"].to_numpy().astype(int)
    rows = np.flatnonzero(parent >= 0)
    mx, my = 0.5 * (x[rows] + x[parent[rows]]), 0.5 * (y[rows] + y[parent[rows]])
    rows = rows[(np.abs(mx - center[0]) < half + 0.3) & (np.abs(my - center[1]) < half + 0.3)]
    lines = np.stack([np.c_[x[parent[rows]], y[parent[rows]]], np.c_[x[rows], y[rows]]], axis=1)
    return lines, lumen[rows], vtype[rows]


def panel(ax, nodes, zone, center, half, title, px, min_px=0.0, reach=False) -> None:  # noqa: ANN001
    ax.set_xlim(center[0] - half, center[0] + half)
    ax.set_ylim(center[1] - half, center[1] + half)
    ax.set_aspect("equal")
    ax.axis("off")
    per_mm = px / (2 * half)
    to_points = 72.0 / 100.0
    lines, lumen, vtype = segments(nodes, center, half)
    wide = lumen >= 0.040
    ax.add_collection(
        LineCollection(lines[wide], linewidths=(lumen[wide] * per_mm + max(6.0, 0.05 * per_mm)) * to_points, colors=[MARK], capstyle="round", zorder=1)
    )
    width = np.maximum(lumen * per_mm, min_px) * to_points
    for kind, colour in ((2, VEIN), (1, ARTERY)):
        sel = vtype == kind
        ax.add_collection(LineCollection(lines[sel], linewidths=width[sel], colors=[colour], capstyle="round", zorder=2))
    theta, radius = zone
    ax.plot(radius * np.cos(theta), radius * np.sin(theta), color="k", lw=0.9, zorder=3)
    ax.plot([0], [0], marker="+", color="k", markersize=7, markeredgewidth=0.7, zorder=3)
    if reach:
        t = np.linspace(0, 2 * np.pi, 361)
        ax.plot(2.4 * np.cos(t), 2.4 * np.sin(t), color="0.35", lw=0.6, ls=(0, (4, 4)), zorder=3)
    bar = 0.5 if half < 2 else (1.0 if half < 4 else 2.0)
    x0, y0 = center[0] + half - bar - 0.04 * 2 * half, center[1] - half + 0.035 * 2 * half
    ax.plot([x0, x0 + bar], [y0, y0], color="k", lw=1.6, zorder=4)
    ax.text(x0 + bar / 2, y0 + 0.012 * 2 * half, f"{bar:g} mm", ha="center", va="bottom", fontsize=9, zorder=4)
    ax.text(center[0] - half + 0.02 * 2 * half, center[1] + half - 0.02 * 2 * half, title, ha="left", va="top", fontsize=9.5, zorder=4,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1.5))  # fmt: skip


def sheet(path, panels, px) -> None:  # noqa: ANN001
    fig = plt.figure(figsize=(len(panels) * px / 100, px / 100), dpi=100)
    for k, args in enumerate(panels):
        ax = fig.add_axes([k / len(panels), 0, 1 / len(panels), 1])
        panel(ax, px=px, **args)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(path, flush=True)


def main(seeds: list[int], names: list[str], pole: bool, looking: bool, pole_only: bool = False) -> None:
    out = HERE / "sheets"
    (out / "looking").mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        static = np.load(WORK / "eyes" / f"{seed}__static.npz")
        zone = (static["zone_theta"], static["zone_radius"])
        tables = {name: table(seed, name) for name in names}
        faz = float(np.mean(static["zone_radius"]))
        note = "lumens to scale; arteries red, veins blue; outline: planned avascular zone; yellow: rows of 40 um and more"
        for half, tag, size in () if pole_only else ((1.5, "within_1p5mm", "3 x 3 mm"), (3.0, "within_3mm", "6 x 6 mm")):
            panels = [
                dict(nodes=tables[name], zone=zone, center=(0, 0), half=half, reach=half > 2.4,
                     title=f"eye {seed} (zone {faz:.2f} mm), {LABEL.get(name, name)}\\nnode table, {size} at the fovea\\n{note if k == 0 else ''}".replace("\\n", "\n").rstrip())
                for k, name in enumerate(names)
            ]  # fmt: skip
            sheet(out / f"eye{seed}_{tag}.png", panels, 760)
            if looking:
                # the same panels in two files that a viewer shows at full size: the first two variants, the others
                sheet(out / "looking" / f"eye{seed}_{tag}_a.png", panels[:2], 780)
                if len(panels) > 2:
                    sheet(out / "looking" / f"eye{seed}_{tag}_b.png", panels[2:], 780 if len(panels) <= 4 else 620)
        if pole:
            panels = [
                dict(nodes=tables[name], zone=zone, center=(2.2, 0), half=6.0, min_px=0.7, reach=True,
                     title=f"eye {seed}, {LABEL.get(name, name)}\nnode table, 12 x 12 mm, fovea (cross) and nerve head\n{note if k == 0 else ''}".rstrip())
                for k, name in enumerate(names)
            ]  # fmt: skip
            sheet(out / f"eye{seed}_posterior_pole.png", panels, 900)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = ["U", "S", "Bm", "B0"]
    if "--variants" in sys.argv:
        names = sys.argv[sys.argv.index("--variants") + 1].split(",")
        args = [a for a in args if a != ",".join(names)]
    main([int(a) for a in args], names, "--pole" in sys.argv or "--pole-only" in sys.argv, "--looking" in sys.argv, "--pole-only" in sys.argv)
