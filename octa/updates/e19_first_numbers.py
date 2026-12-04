"""First numbers of the pre-training test on OCTA-500 (large vessels), 3 December, 18:43 UTC.

One dot per training (seed). Dice when the network marks as much as the graders.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#8a8a8a"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
FILTER = 0.812

rows = [
    ("Slab of both complexes, round 1 pattern", [0.828, 0.831], ORANGE),
    ("Slab of both, sprouts pattern", [0.828], ORANGE),
    ("Slab of both, lobules pattern", [0.825], ORANGE),
    ("Superficial slab, sprouts pattern", [0.798], BLUE),
    ("Superficial slab, round 1 pattern", [0.791, 0.797], BLUE),
    ("Pilot, superficial slab (two instruments)", [0.802, 0.805, 0.814], BLUE),
    ("Another group's simulator, stroke labels", [0.834], GREY),
    ("Another group's simulator, its own labels", [0.802, 0.804, 0.807], GREY),
    ("Random curves (null set)", [0.622, 0.608, 0.625], GREY),
]

fig, ax = plt.subplots(figsize=(9.6, 5.2), dpi=200)
fig.patch.set_facecolor("white")
n = len(rows)
for i, (name, values, colour) in enumerate(rows):
    y = n - 1 - i
    ax.plot([min(values), max(values)], [y, y], color=colour, lw=2, solid_capstyle="round", zorder=2)
    ax.scatter(values, [y] * len(values), s=64, color=colour, edgecolor="white", linewidth=1.5, zorder=3)
    text = " / ".join(f"{v:.3f}" for v in sorted(values))
    if 0.7 < min(values) and max(values) < FILTER + 0.01:
        ax.text(min(values) - 0.006, y, text, va="center", ha="right", fontsize=9, color=INK)
    else:
        ax.text(max(values) + 0.006, y, text, va="center", ha="left", fontsize=9, color=INK)

ax.axvline(FILTER, color=INK, lw=1, ls=(0, (4, 3)), zorder=1)
ax.text(FILTER - 0.004, n - 0.42, "best classical filter 0.812", ha="right", va="center", fontsize=9, color=INK)

ax.set_yticks(range(n))
ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=9.5, color=INK)
ax.set_xlim(0.59, 0.875)
ax.set_ylim(-0.6, n - 0.15)
ax.set_xlabel("Dice on OCTA-500 large vessels, network marking as much as the graders", fontsize=9.5, color=MUTED)
ax.tick_params(axis="x", colors=MUTED, labelsize=9, length=0)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color=GRID, lw=1)
ax.set_axisbelow(True)
for side in ("top", "right", "left", "bottom"):
    ax.spines[side].set_visible(False)

handles = [
    plt.Line2D([], [], marker="o", ls="", color=ORANGE, markeredgecolor="white", markersize=8, label="our pictures, slab of both complexes"),
    plt.Line2D([], [], marker="o", ls="", color=BLUE, markeredgecolor="white", markersize=8, label="our pictures, superficial slab"),
    plt.Line2D([], [], marker="o", ls="", color=GREY, markeredgecolor="white", markersize=8, label="references"),
]
fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.004, 0.935), ncol=3, frameon=False, fontsize=9,
           labelcolor=INK, handletextpad=0.3, columnspacing=1.6)
fig.suptitle("Trained on simulated pictures alone: the slab of both complexes passes the filter",
             x=0.012, y=0.985, ha="left", fontsize=12, color=INK, fontweight="bold")
fig.text(0.012, 0.012, "One dot per training. First 8 of 54 trainings of experiment E19 plus the pilot's; the stage's own numbers, not yet verified.",
         fontsize=8, color=MUTED, ha="left")
fig.tight_layout(rect=(0, 0.035, 1, 0.885))
fig.savefig("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/updates/e19_first_numbers.png")
