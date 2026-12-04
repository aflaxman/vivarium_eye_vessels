"""Flow-pixel share of each capillary slab against distance from the fovea (Lavia et al. 2020,
Table 1, ten healthy eyes, one swept-source instrument)."""
import sys

import matplotlib.pyplot as plt

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
x = [1, 2, 4, 8, 10]
series = [
    ("Superficial plexus", "#257de0", [33.0, 32.7, 25.5, 15.9, 11.7]),
    ("Intermediate plexus", "#f47230", [17.2, 19.0, 12.0, 1.9, 0.4]),
    ("Deep plexus", "#00b894", [18.7, 18.4, 17.7, 15.2, 11.8]),
]
figure, axis = plt.subplots(figsize=(9.6, 5.6), dpi=150)
figure.patch.set_facecolor("white")
for name, colour, y in series:
    axis.plot(x, y, color=colour, linewidth=2, marker="o", markersize=8, markeredgecolor="white",
              markeredgewidth=2, label=name, zorder=3)
offsets = {"Superficial plexus": 1.6, "Intermediate plexus": 0.0, "Deep plexus": -1.6}
for name, colour, y in series:
    axis.text(10.3, y[-1] + offsets[name], name, color=INK, fontsize=10.5, va="center")
axis.set_xlim(0.4, 13.2)
axis.set_ylim(0, 36)
axis.set_xticks(x)
axis.set_yticks([0, 10, 20, 30])
axis.set_xlabel("Distance from the fovea toward the temple (mm)", color=MUTED, fontsize=10.5)
axis.set_ylabel("Pixels with flow in the slab (%)", color=MUTED, fontsize=10.5)
axis.grid(axis="y", color=GRID, linewidth=1)
axis.set_axisbelow(True)
axis.tick_params(colors=MUTED, length=0, labelsize=10)
for side in ("top", "right", "left"):
    axis.spines[side].set_visible(False)
axis.spines["bottom"].set_color("#c8c8c8")
axis.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, frameon=False, fontsize=10,
            labelcolor=INK, handlelength=1.6, columnspacing=1.6)
figure.suptitle("The intermediate capillary bed fades out by about 8 mm from the fovea;"
                " the other two go on", x=0.065, ha="left", fontsize=13.5, color=INK, fontweight="bold")
figure.text(0.065, 0.865, "Ten healthy eyes on one swept-source instrument (Lavia et al. 2020, Table 1).\n"
            "The shape repeats in a second sample of ten eyes; the levels there are 5 to 12 points higher.",
            fontsize=9.8, color=MUTED, linespacing=1.5)
figure.tight_layout(rect=(0.03, 0.02, 1, 0.86))
figure.savefig(sys.argv[1], facecolor="white")
