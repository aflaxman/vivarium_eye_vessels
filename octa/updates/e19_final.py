"""The pre-training test (experiment E19): every training, read from the stage's results file.

One dot per training (seed). Networks were trained on simulated pictures alone and scored on real,
hand-labelled pictures of the development parts. The score is read when the network marks as much as
the graders. Usage: e19_final.py RESULTS_JSON OUT_PNG
"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, GREEN, GREY = "#257de0", "#f47230", "#00b894", "#8a8a8a"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"

results = json.load(open(sys.argv[1]))
tests = results["tests"]
done = results["progress"]["all"]["done"]
planned = results["progress"]["all"]["planned"]


def at_graders(test: str, tags: list[str]) -> list[float]:
    values: list[float] = []
    for tag in tags:
        entry = tests[test]["sets"].get(tag)
        if entry is None:
            continue
        score = entry["graders"]
        if isinstance(score, dict):
            values.append(score["cl_f1"])
        elif isinstance(score, list):
            values.extend(score)
        else:
            values.append(score)
    return values


PATTERNS = ("units", "lobules", "sprouts", "fitted")
panels = [
    ("OCTA-500, large vessels (Dice)", "octa500_3m", (0.59, 0.90), [
        ("Label follows the picture, slab of both (2 patterns)", ["r2_units_loss_inner_large2", "r2_sprouts_loss_inner_large2"], GREEN),
        ("Every capillary drawn, slab of both (2 patterns)", ["r2_units_all_inner", "r2_sprouts_all_inner"], ORANGE),
        ("Slab of both complexes (4 patterns)", [f"r2_{p}_loss_inner" for p in PATTERNS], ORANGE),
        ("Every capillary drawn, superficial slab (1 pattern)", ["r2_units_all_svc"], BLUE),
        ("Superficial slab alone (4 patterns)", [f"r2_{p}_loss_svc" for p in PATTERNS], BLUE),
        ("Pilot (superficial slab, two instruments)", ["pilot_units_export_svc", "pilot_units_physics_svc"], BLUE),
        ("Another group's simulator (two label rules)", ["kreitner", "kreitnerstroke"], GREY),
        ("Random curves (null set)", ["nullcurves"], GREY),
    ], []),
    ("ROSE-1 superficial, thick and thin vessels (Dice)", "rose1_svc", (0.57, 0.76), [
        ("Every capillary drawn (2 patterns)", ["r2_units_all_svc", "r2_sprouts_all_svc"], ORANGE),
        ("Four patterns, superficial slab", [f"r2_{p}_loss_svc" for p in PATTERNS], BLUE),
        ("Pilot (two instruments)", ["pilot_units_export_svc", "pilot_units_physics_svc"], BLUE),
        ("Another group's simulator", ["kreitner"], GREY),
        ("Random curves (null set)", ["nullcurves"], GREY),
    ], []),
    ("Giarratano regions, every visible vessel (Dice)", "giarratano", (0.82, 0.885), [
        ("Every capillary drawn (2 patterns)", ["r2_units_all_svc", "r2_sprouts_all_svc"], ORANGE),
        ("Lobules pattern", ["r2_lobules_loss_svc"], BLUE),
        ("Round 1 pattern", ["r2_units_loss_svc"], BLUE),
        ("Sprouts pattern", ["r2_sprouts_loss_svc"], BLUE),
        ("Fitted pattern", ["r2_fitted_loss_svc"], BLUE),
        ("Pilot", ["pilot_units_export_svc"], BLUE),
        ("Another group's simulator", ["kreitner"], GREY),
        ("Random curves (null set)", ["nullcurves"], GREY),
    ], [(0.875, "grey cut 0.875")]),
    ("ROSE-1 deep, centre lines (cl-F1 within 3 px): the networks find the graders' ring", "rose1_dvc", (0.10, 0.78), [
        ("Four patterns, deep slab, ring label", [f"r2_{p}_loss_dvc" for p in PATTERNS], BLUE),
        ("Pilot (two instruments)", ["pilot_units_export_dvc", "pilot_units_physics_dvc"], BLUE),
        ("Another group's simulator", ["kreitner"], GREY),
        ("Random curves (null set)", ["nullcurves"], GREY),
    ], []),
]

heights = [len(p[3]) + 0.8 for p in panels]
fig, axes = plt.subplots(len(panels), 1, figsize=(10.2, 12.2), dpi=200, gridspec_kw={"height_ratios": heights})
fig.patch.set_facecolor("white")
for ax, (title, test, xlim, rows, extra_lines) in zip(axes, panels):
    filt = tests[test]["filter"]["whole"]
    shown = [(name, at_graders(test, tags), colour) for name, tags, colour in rows]
    shown = [row for row in shown if row[1]]
    n = len(shown)
    span = xlim[1] - xlim[0]
    for i, (name, values, colour) in enumerate(shown):
        y = n - 1 - i
        lo, hi = min(values), max(values)
        ax.plot([lo, hi], [y, y], color=colour, lw=2, solid_capstyle="round", zorder=2)
        ax.scatter(values, [y] * len(values), s=50, color=colour, edgecolor="white", linewidth=1.4, zorder=3)
        text = f"{lo:.3f}" if hi - lo < 5e-4 else f"{lo:.3f} to {hi:.3f}"
        ax.annotate(text, xy=(1, y), xycoords=("axes fraction", "data"), xytext=(10, 0), textcoords="offset points",
                    va="center", ha="left", fontsize=8.5, color=INK, annotation_clip=False)
        ax.annotate(f"{len(values)}", xy=(1, y), xycoords=("axes fraction", "data"), xytext=(98, 0), textcoords="offset points",
                    va="center", ha="right", fontsize=8.5, color=MUTED, annotation_clip=False)
    ax.annotate("trainings", xy=(1, n - 0.38), xycoords=("axes fraction", "data"), xytext=(98, 0), textcoords="offset points",
                va="center", ha="right", fontsize=7.8, color=MUTED, annotation_clip=False)
    ax.axvline(filt, color=INK, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(filt, n - 0.38, f"best filter {filt:.3f} ", ha="right", va="center", fontsize=8.3, color=INK)
    for value, label in extra_lines:
        ax.axvline(value, color=MUTED, lw=1, ls=(0, (1, 2)), zorder=1)
        ax.text(value, -0.42, f"{label} ", ha="right", va="center", fontsize=8.3, color=MUTED)
    ax.set_yticks(range(n))
    ax.set_yticklabels([row[0] for row in shown][::-1], fontsize=8.8, color=INK)
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.6, n - 0.05)
    ax.set_title(title, loc="left", fontsize=10.3, color=INK, fontweight="bold", pad=6)
    ax.tick_params(axis="x", colors=MUTED, labelsize=8.3, length=0)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
axes[-1].set_xlabel("score with the network marking as much as the graders (each panel has its own scale)",
                    fontsize=8.8, color=MUTED)

handles = [
    plt.Line2D([], [], marker="o", ls="", color=GREEN, markeredgecolor="white", markersize=8, label="label rule changed"),
    plt.Line2D([], [], marker="o", ls="", color=ORANGE, markeredgecolor="white", markersize=8, label="slab or capillaries changed"),
    plt.Line2D([], [], marker="o", ls="", color=BLUE, markeredgecolor="white", markersize=8, label="one slab, first label rule"),
    plt.Line2D([], [], marker="o", ls="", color=GREY, markeredgecolor="white", markersize=8, label="references"),
]
fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.004, 0.966), ncol=4, frameon=False, fontsize=8.5,
           labelcolor=INK, handletextpad=0.2, columnspacing=1.2)
fig.suptitle("Pre-training test: networks trained on simulated pictures alone, scored on real labels",
             x=0.012, y=0.992, ha="left", fontsize=11.5, color=INK, fontweight="bold")
fig.text(0.012, 0.006,
         f"One dot per training. {done} of {planned} trainings of experiment E19 plus the references; development parts (no test image); "
         "the stage's own numbers, independent check pending.",
         fontsize=7.4, color=MUTED, ha="left")
fig.subplots_adjust(left=0.305, right=0.835, top=0.905, bottom=0.052, hspace=0.36)
fig.savefig(sys.argv[2])
