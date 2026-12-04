"""Chart: how the blind raters scored real tiles, the three capillary designs and the control."""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

scores = json.load(open(sys.argv[1]))
out = sys.argv[2]
BLUE, ORANGE, GREEN, INK, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e7e7e7"
GROUPS = [
    ("real Topcon", "real: Topcon", BLUE),
    ("real Zeiss", "real: Zeiss", BLUE),
    ("mesh", "design 'mesh'", ORANGE),
    ("units", "design 'units'", ORANGE),
    ("growth", "design 'growth'", ORANGE),
    ("standin", "crude stand-in (control)", GREEN),
]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2), sharey=True)
fig.subplots_adjust(left=0.185, right=0.975, top=0.74, bottom=0.14, wspace=0.08)
rng = np.random.default_rng(3)
for ax, slab in zip(axes, ("superficial", "deep")):
    for row, (key, name, colour) in enumerate(GROUPS):
        values = np.array([v[1] for v in scores[f"{key}|{slab}"]], dtype=float)
        y = len(GROUPS) - 1 - row
        ax.scatter(values, y + rng.uniform(-0.2, 0.2, len(values)), s=16, color=colour, alpha=0.35, linewidths=0, zorder=2)
        mean = values.mean()
        ax.scatter([mean], [y], s=95, color=colour, edgecolors="white", linewidths=1.6, zorder=3)
        side = "left" if mean < 50 else "right"
        ax.text(mean + (4.5 if mean < 50 else -4.5), y + 0.3, f"{mean:.0f}", color=INK, fontsize=9.5, ha=side, va="center")
    ax.axvline(50, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.set_xlim(-3, 103)
    ax.set_ylim(-0.6, len(GROUPS) - 0.4)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks(range(len(GROUPS)))
    ax.set_yticklabels([name for _, name, _ in reversed(GROUPS)], color=INK)
    ax.tick_params(axis="both", length=0, labelcolor=MUTED)
    ax.tick_params(axis="y", labelcolor=INK)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_title(slab + " slab", loc="left", fontsize=10.5, color=INK, pad=6)
    ax.set_xlabel("scored chance of being a real export (0 to 100)", color=MUTED, fontsize=9)
fig.text(0.03, 0.935, "Blind raters told every simulated tile from the real ones", fontsize=14.5, weight="bold", color=INK, ha="left")
fig.text(0.03, 0.868,
         "64 shuffled, unlabelled tiles of the central 3 x 3 mm (32 real, 32 simulated through the thin-volume instrument prototype), each scored by\n"
         "three raters that are AI vision models. Small dots: single scores. Large dots and numbers: means. No simulated tile was scored above 50.",
         fontsize=9.5, color=MUTED, ha="left", va="center", linespacing=1.4)
x = 0.03
for colour, words in ((BLUE, "real export"), (ORANGE, "simulated: capillary design"), (GREEN, "simulated: control")):
    fig.lines.append(plt.Line2D([x + 0.005], [0.798], marker="o", ms=7, color=colour, mec="white", mew=1.4, transform=fig.transFigure))
    fig.text(x + 0.018, 0.798, words, color=INK, fontsize=9.5, ha="left", va="center")
    x += 0.035 + 0.0092 * len(words)
fig.text(0.03, 0.03, "Real tiles: OCTAGON (Topcon, healthy eyes) and AROMA (Zeiss, good quality). Simulated eyes: seeds 2001 and 57.", fontsize=8.5, color=MUTED, ha="left")
fig.savefig(out, dpi=170, facecolor="white")
print("saved", out)
