"""Numbers of the pre-training test at 19:44 UTC, 3 December: three tests, by what the training set changed.

One dot per training (seed). Dice when the network marks as much as the graders.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, GREEN, GREY = "#257de0", "#f47230", "#00b894", "#8a8a8a"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"

panels = [
    ("OCTA-500, large vessels", 0.812, (0.59, 0.895), [
        ("Label follows the picture, slab of both", [0.868, 0.867], GREEN),
        ("Every capillary drawn, slab of both", [0.836, 0.837], ORANGE),
        ("Slab of both complexes (4 patterns)", [0.828, 0.831, 0.825, 0.828, 0.828], ORANGE),
        ("Superficial slab alone", [0.791, 0.797, 0.798], BLUE),
        ("Pilot (superficial slab)", [0.802, 0.805, 0.814], BLUE),
        ("Another group's simulator", [0.802, 0.804, 0.807, 0.834], GREY),
        ("Random curves (null set)", [0.622, 0.608, 0.625], GREY),
    ]),
    ("ROSE-1 superficial, all vessels", 0.740, (0.57, 0.76), [
        ("Every capillary drawn (2 patterns)", [0.699, 0.704], ORANGE),
        ("Four patterns, superficial slab", [0.691, 0.693, 0.692, 0.692], BLUE),
        ("Pilot (two instruments)", [0.696, 0.696, 0.669], BLUE),
        ("Another group's simulator", [0.690, 0.692], GREY),
        ("Random curves (null set)", [0.603, 0.588], GREY),
    ]),
    ("Giarratano regions, all vessels", 0.861, (0.82, 0.875), [
        ("Lobules pattern", [0.856], BLUE),
        ("Round 1 pattern", [0.852], BLUE),
        ("Sprouts pattern", [0.844], BLUE),
        ("Fitted pattern", [0.838], BLUE),
        ("Pilot", [0.864], BLUE),
        ("Another group's simulator", [0.839, 0.841, 0.842], GREY),
        ("Random curves (null set)", [0.839, 0.832, 0.834], GREY),
    ]),
]

fig, axes = plt.subplots(3, 1, figsize=(9.6, 9.4), dpi=200, gridspec_kw={"height_ratios": [7, 5, 7]})
fig.patch.set_facecolor("white")
for ax, (title, filt, xlim, rows) in zip(axes, panels):
    n = len(rows)
    for i, (name, values, colour) in enumerate(rows):
        y = n - 1 - i
        ax.plot([min(values), max(values)], [y, y], color=colour, lw=2, solid_capstyle="round", zorder=2)
        ax.scatter(values, [y] * len(values), s=56, color=colour, edgecolor="white", linewidth=1.5, zorder=3)
        lo, hi = min(values), max(values)
        text = f"{lo:.3f}" if len(values) == 1 else f"{lo:.3f} to {hi:.3f}"
        span = xlim[1] - xlim[0]
        if hi < filt + 0.03 * span and lo > xlim[0] + 0.3 * span:
            ax.text(lo - 0.02 * span, y, text, va="center", ha="right", fontsize=8.5, color=INK)
        else:
            ax.text(hi + 0.02 * span, y, text, va="center", ha="left", fontsize=8.5, color=INK)
    ax.axvline(filt, color=INK, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(filt, n - 0.42, f"best filter {filt:.3f} ", ha="right", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=9, color=INK)
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.6, n - 0.1)
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, fontweight="bold", pad=6)
    ax.tick_params(axis="x", colors=MUTED, labelsize=8.5, length=0)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
axes[-1].set_xlabel("Dice, network marking as much as the graders (each panel has its own scale)", fontsize=9, color=MUTED)

handles = [
    plt.Line2D([], [], marker="o", ls="", color=GREEN, markeredgecolor="white", markersize=8, label="label rule changed"),
    plt.Line2D([], [], marker="o", ls="", color=ORANGE, markeredgecolor="white", markersize=8, label="slab or capillaries changed"),
    plt.Line2D([], [], marker="o", ls="", color=BLUE, markeredgecolor="white", markersize=8, label="superficial slab, pilot's label rule"),
    plt.Line2D([], [], marker="o", ls="", color=GREY, markeredgecolor="white", markersize=8, label="references"),
]
fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.004, 0.957), ncol=4, frameon=False, fontsize=8.5,
           labelcolor=INK, handletextpad=0.2, columnspacing=1.2)
fig.suptitle("What moves the pre-training score most so far: the label rule and the slab",
             x=0.012, y=0.988, ha="left", fontsize=11.5, color=INK, fontweight="bold")
fig.text(0.012, 0.008, "One dot per training on simulated pictures alone. 22 of 54 trainings of experiment E19 plus the pilot's; the stage's own numbers, not yet verified.",
         fontsize=7.5, color=MUTED, ha="left")
fig.tight_layout(rect=(0, 0.022, 1, 0.925), h_pad=1.6)
fig.savefig("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/updates/e19_numbers_1946.png")
