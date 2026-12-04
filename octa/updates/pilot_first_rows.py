"""First rows of the pilot: networks trained on prototype pictures alone, scored on the real
development parts, beside the bar (tuned filter, earlier public simulator, random curves).
Numbers are read from the harness's development records; no picture of any data set is shown."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

N = Path(sys.argv[1])
RUNS = N / "octa/eval/runs_dev"
BLUE, ORANGE, GREEN = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"


def dice(pattern: str) -> tuple[float, int]:
    values = [json.loads(p.read_text())["summary"]["dice"]["mean"] for p in sorted(RUNS.glob(pattern))]
    return float(np.mean(values)), len(values)


TESTS = [
    ("octa500_3m", "OCTA-500, 3 mm: large vessels", "adaptive_threshold"),
    ("rose1_svc", "ROSE-1 superficial: thick and thin vessels", "vesselness"),
]
ROWS = [
    ("Tuned filter, no learning", "filter", GREEN),
    ("Earlier public simulator", "dev__sim__kreitner__{t}__unet__s*.json", GREEN),
    ("Random curves, no anatomy", "dev__sim__nullcurves__{t}__unet__s*.json", GREEN),
    ("Design 'units', picture-plane instrument", "dev__sim__pilot_units_export_svc__{t}__unet__s*.json", BLUE),
    ("Design 'units', thin-volume instrument", "dev__sim__pilot_units_physics_svc__{t}__unet__s*.json", BLUE),
    ("Design 'mesh', thin-volume instrument", "dev__sim__pilot_mesh_physics_svc__{t}__unet__s*.json", BLUE),
    ("Design 'mesh' without thin twigs", "dev__sim__pilot_meshnotwigs_physics_svc__{t}__unet__s*.json", BLUE),
    ("Trees only, picture-plane instrument", "dev__sim__pilot_trees_export_svc__{t}__unet__s*.json", ORANGE),
    ("Trees only, thin-volume instrument", "dev__sim__pilot_trees_physics_svc__{t}__unet__s*.json", ORANGE),
]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.6), sharey=True)
fig.subplots_adjust(left=0.265, right=0.975, top=0.76, bottom=0.17, wspace=0.16)
y = np.arange(len(ROWS))[::-1]
table = {}
for ax, (test, title, best_filter) in zip(axes, TESTS):
    for (name, pattern, colour), yy in zip(ROWS, y):
        if pattern == "filter":
            value, seeds = dice(f"dev__filter__{test}__{best_filter}.json")
        else:
            value, seeds = dice(pattern.format(t=test))
        table.setdefault(name, {})[test] = (round(value, 3), seeds)
        ax.hlines(yy, 0.45, value, color=colour, linewidth=2, alpha=0.35, zorder=2)
        ax.scatter([value], [yy], s=95, color=colour, edgecolor="white", linewidth=2, zorder=3)
        ax.text(0.895, yy, f"{value:.3f}", va="center", ha="right", color=INK, fontsize=11)
    ax.axhspan(y[2] - 0.5, y[0] + 0.5, color="#f6f6f6", zorder=0)
    ax.set_xlim(0.45, 0.90)
    ax.set_ylim(-0.6, len(ROWS) - 0.4)
    ax.set_xticks([0.5, 0.6, 0.7, 0.8])
    ax.tick_params(axis="x", colors=MUTED, length=0)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_title(title, loc="left", color=INK, fontsize=12.5, pad=10)
    ax.set_xlabel("Dice on the real development part", color=MUTED)
axes[0].set_yticks(y)
axes[0].set_yticklabels([name for name, _, _ in ROWS], color=INK)
fig.text(0.02, 0.945, "Trained on simulated pictures alone, scored on real labels: the prototypes as a 'before' measurement", color=INK, fontsize=14.5, weight="bold")
fig.text(0.02, 0.895, "One training per prototype set (the three reference rows: two or three); a difference under a point is nothing. Both instruments of these sets are superseded.", color=MUTED, fontsize=10.5)
handles = [plt.Line2D([], [], marker="o", linestyle="", markersize=9, color=c, markeredgecolor="white") for c in (GREEN, BLUE, ORANGE)]
fig.legend(handles, ["The bar: what a simulator has to beat", "Prototype sets with capillaries", "Prototype sets, trees only"], loc="lower left", bbox_to_anchor=(0.26, 0.005), ncol=3, frameon=False, labelcolor=INK, fontsize=10.5, handletextpad=0.3, columnspacing=1.8)
fig.savefig(N / "octa/updates/pilot_first_rows.png", dpi=170, facecolor="white")
(N / "octa/updates/pilot_first_rows.json").write_text(json.dumps(table, indent=1))
print(json.dumps(table, indent=1))
