"""Chart: the bar on each real test (test parts): null set, earlier simulator, best filter, all real labels."""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

results = json.load(open(sys.argv[1]))
out = sys.argv[2]
BLUE, ORANGE, GREEN, AMBER, INK, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#f2a600", "#191919", "#666666", "#e7e7e7"
TESTS = [
    ("octa500_3m", "octa500", "OCTA-500 3 mm\nlarge vessels (Dice)"),
    ("rose1_svc", "main", "ROSE-1 superficial\nwide vessels and centre lines (Dice)"),
    ("giarratano", "main", "Giarratano\nevery visible vessel (Dice)"),
    ("rose1_dvc", "main", "ROSE-1 deep\ncentre lines round the zone (F1 within 3 px)"),
]
SERIES = [
    ("null", "trained on random curves (no anatomy)", GREEN, "v"),
    ("sim", "trained on the earlier simulator", ORANGE, "o"),
    ("filter", "best classical filter", AMBER, "s"),
    ("sup", "trained on all real labels", BLUE, "D"),
]


def primary(block, row):
    key = block["primary"]
    scores = row["scores"]
    for name in (key, key + "_3", "cl_f1_3"):
        if name in scores:
            return scores[name]["mean"]
    raise KeyError(key)


def pick(block):
    rows = block["rows"]
    values = {}
    for row in rows:
        method = row["method"].lower()
        if row["stage"] == "filter":
            values["filter"] = max(values.get("filter", 0.0), primary(block, row))
        elif row["stage"] == "supervised" and row.get("net") == "unet" and not row.get("extra"):
            values["sup"] = primary(block, row)
        elif row["stage"] == "simulated" and row.get("net") == "unet":
            if "null" in method:
                values["null"] = primary(block, row)
            elif "kreitner'" in method or "'kreitner" in method:
                values.setdefault("sim", primary(block, row))
    return values


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, ax = plt.subplots(figsize=(11.5, 5.4))
fig.subplots_adjust(left=0.30, right=0.97, top=0.68, bottom=0.155)
found = {}
for row, (name, group, label) in enumerate(TESTS):
    block = results[group][name]
    values = pick(block)
    found[name] = values
    y = len(TESTS) - 1 - row
    lo, hi = min(values.values()), max(values.values())
    ax.plot([lo, hi], [y, y], color=GRID, lw=3, zorder=1, solid_capstyle="round")
    order = sorted((values[key], key) for key, _, _, _ in SERIES if key in values)
    style = {key: (colour, marker) for key, _, colour, marker in SERIES}
    for i, (x, key) in enumerate(order):
        colour, marker = style[key]
        ax.scatter([x], [y], s=110, color=colour, marker=marker, edgecolors="white", linewidths=1.6, zorder=3)
        above = i % 2 == 0
        crowded_left = i >= 2 and x - order[i - 2][0] < 0.04
        crowded_right = i + 2 < len(order) and order[i + 2][0] - x < 0.04
        shift, align = 0.0, "center"
        if crowded_right and not crowded_left:
            shift, align = 0.004, "right"
        elif crowded_left and not crowded_right:
            shift, align = -0.004, "left"
        ax.text(x + shift, y + (0.27 if above else -0.27), f"{x:.2f}", color=INK, fontsize=9, ha=align,
                va="bottom" if above else "top")
ax.set_yticks(range(len(TESTS)))
ax.set_yticklabels([label for _, _, label in reversed(TESTS)], color=INK)
ax.set_xlim(0.0, 1.0)
ax.set_ylim(-0.7, len(TESTS) - 0.3)
ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
ax.tick_params(axis="both", length=0)
ax.tick_params(axis="x", labelcolor=MUTED)
ax.grid(axis="x", color=GRID, lw=1)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.set_xlabel("score on the real test images; only the blue points used real labels for training", color=MUTED, fontsize=9)
fig.text(0.03, 0.935, "What each real test can tell: only two of the four separate a simulator from random curves",
         fontsize=13.5, weight="bold", color=INK, ha="left")
fig.text(0.03, 0.868,
         "The same small network trained four ways and scored on real hand-labelled images. On the Giarratano regions a set of random curves with no anatomy\n"
         "does as well as the earlier simulator; on the deep slab nothing without labels works. A tuned classical filter beats both label-free networks everywhere.",
         fontsize=9.5, color=MUTED, ha="left", va="center", linespacing=1.4)
for i, (key, words, colour, marker) in enumerate(SERIES):
    x, yy = 0.03 + 0.33 * (i % 2), 0.785 - 0.045 * (i // 2)
    fig.lines.append(plt.Line2D([x + 0.006], [yy], marker=marker, ms=8, color=colour, mec="white", mew=1.4, transform=fig.transFigure))
    fig.text(x + 0.02, yy, words, color=INK, fontsize=9.5, ha="left", va="center")
fig.text(0.03, 0.03, "U-Net, 2,000 steps, one training per point. ROSE-1: Ma et al. 2021. OCTA-500 from a third-party copy (provisional). Earlier simulator: Kreitner et al. 2024.",
         fontsize=8.5, color=MUTED, ha="left")
fig.savefig(out, dpi=170, facecolor="white")
print(json.dumps(found))
