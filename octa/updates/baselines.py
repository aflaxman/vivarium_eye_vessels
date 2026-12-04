"""Baselines of the evaluation harness so far: Dice on real labels, by test set and method."""
import sys

import matplotlib.pyplot as plt
import numpy as np

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
sets = ["Edinburgh regions\n(every visible vessel)", "OCTA-500, 3 mm\n(large vessels)", "ROSE-1 superficial\n(vessels + capillary lines)", "ROSE-1 deep\n(capillary lines)"]
methods = [
    ("Adaptive threshold", "#257de0", [0.840, 0.800, 0.703, 0.146]),
    ("Vesselness filter", "#f47230", [0.868, 0.794, 0.723, 0.133]),
    ("Network trained on an earlier simulator's images only", "#00b894", [0.846, 0.785, 0.671, 0.121]),
    ("Network trained on the real labels", "#f2a600", [0.899, 0.906, 0.778, 0.501]),
]
figure, axis = plt.subplots(figsize=(11.2, 5.9), dpi=150)
figure.patch.set_facecolor("white")
width, gap = 0.19, 0.012
x = np.arange(len(sets))
for index, (name, colour, values) in enumerate(methods):
    offset = (index - 1.5) * (width + gap)
    bars = axis.bar(x + offset, values, width, color=colour, label=name, zorder=3)
    for bar, value in zip(bars, values):
        axis.text(bar.get_x() + bar.get_width() / 2, value + 0.012, f"{value:.2f}", ha="center", va="bottom", fontsize=8.6, color=INK)
axis.set_xticks(x)
axis.set_xticklabels(sets, fontsize=10, color=INK)
axis.set_ylim(0, 1.0)
axis.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
axis.set_ylabel("Dice against expert labels (1 = identical)", color=MUTED, fontsize=10)
axis.grid(axis="y", color=GRID, linewidth=1)
axis.set_axisbelow(True)
axis.tick_params(axis="y", colors=MUTED, length=0, labelsize=9.5)
axis.tick_params(axis="x", length=0, pad=8)
for side in ("top", "right", "left"):
    axis.spines[side].set_visible(False)
axis.spines["bottom"].set_color("#c8c8c8")
axis.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False, fontsize=9.6, labelcolor=INK, handlelength=1.2, columnspacing=2.0)
figure.suptitle("The bar a simulator has to clear; on the deep slab nothing without real labels comes close", x=0.062, ha="left", fontsize=13.5, color=INK, fontweight="bold")
figure.text(0.062, 0.895, "First runs of the evaluation harness on four real test sets; one network size, one training run each, not yet independently checked.", fontsize=9.6, color=MUTED)
figure.tight_layout(rect=(0.03, 0.02, 1, 0.88))
figure.savefig(sys.argv[1], facecolor="white")
