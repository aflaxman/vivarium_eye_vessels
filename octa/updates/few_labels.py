"""Chart: what pre-training on the earlier simulator adds when few real labels exist."""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

results = json.load(open(sys.argv[1]))
out = sys.argv[2]
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
PANELS = [
    ("giarratano", "main", "Giarratano: every visible vessel", "Dice", "below"),
    ("octa500_3m", "octa500", "OCTA-500 3 mm: large vessels", "Dice", "right"),
    ("rose1_svc", "main", "ROSE-1 superficial: wide vessels and centre lines", "Dice", "right"),
    ("rose1_dvc", "main", "ROSE-1 deep: centre lines round the avascular zone", "centre lines found within 3 px (F1)", "above"),
]
KS = [1, 2, 5, 10, 20]
POSITION = {0: 0, 1: 1, 2: 2, 5: 3, 10: 4, 20: 5}


def primary(block, scores):
    key = block["primary"]
    for name in (key, key + "_3", "cl_f1_3", "clf1_3"):
        if name in scores:
            return scores[name]
    raise KeyError((key, list(scores)))


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), sharey=True)
fig.subplots_adjust(left=0.07, right=0.975, top=0.80, bottom=0.115, hspace=0.42, wspace=0.07)
for ax, (name, group, title, score_name, where) in zip(axes.ravel(), PANELS):
    block = results[group][name]
    series = {"scratch": {}, "kreitner": {}}
    for row in block["few_labels"]:
        value = primary(block, row["scores"])
        series[row["init"]][row["k"]] = (value["mean"], value["sd"])
    rows = {row["method"]: row for row in block["rows"]}
    label_free = [row for row in block["rows"] if row["stage"] == "simulated" and row["net"] == "unet"][0]
    supervised = [row for row in block["rows"] if row["stage"] == "supervised" and row["net"] == "unet"][0]
    zero = primary(block, label_free["scores"])["mean"]
    full = primary(block, supervised["scores"])["mean"]
    ax.axhline(full, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(5.42, full + 0.008, "all real labels", color=MUTED, fontsize=8.5, ha="right", va="bottom")
    for init, colour in (("scratch", BLUE), ("kreitner", ORANGE)):
        ks = [0] + KS if init == "kreitner" else KS
        means = [zero if k == 0 else series[init][k][0] for k in ks]
        sds = [0.0 if k == 0 else series[init][k][1] for k in ks]
        xs = [POSITION[k] for k in ks]
        ax.errorbar(xs, means, yerr=sds, color=colour, lw=2, marker="o", ms=6.5, mfc=colour, mec="white", mew=1.4,
                    elinewidth=1, capsize=2.5, zorder=3)
    gain = series["kreitner"][1][0] - series["scratch"][1][0]
    top = max(series[i][1][0] + series[i][1][1] for i in series)
    bottom = min(series[i][1][0] - series[i][1][1] for i in series)
    words = f"{gain:+.2f} with 1 label" if abs(gain) >= 0.005 else "no gain with 1 label"
    if where == "above":
        ax.text(1, top + 0.035, words, color=INK, fontsize=9, ha="center", va="bottom")
    elif where == "right":
        ax.text(2.5, bottom - 0.05, words, color=INK, fontsize=9, ha="center", va="top")
    else:
        ax.text(1, bottom - 0.035, words, color=INK, fontsize=9, ha="center", va="top")
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, pad=6)
    ax.text(0.0, 1.0, "", transform=ax.transAxes)
    ax.set_xticks(range(6))
    ax.set_xticklabels(["0", "1", "2", "5", "10", "20"], color=MUTED)
    ax.set_xlim(-0.35, 5.45)
    ax.set_ylim(0.1, 1.0)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.tick_params(axis="both", length=0, labelcolor=MUTED)
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_xlabel("real labelled images used for training", color=MUTED, fontsize=9)
    ax.text(-0.33, 0.985, "score: " + score_name, color=MUTED, fontsize=8.5, ha="left", va="top")
deep = axes[1, 1]
deep.text(4.5, 0.745, "pre-trained", color=INK, fontsize=9, ha="center", va="bottom")
deep.text(4.47, 0.31, "from scratch", color=INK, fontsize=9, ha="center", va="top")
fig.lines.append(plt.Line2D([0.074], [0.853], marker="o", ms=6.5, color=BLUE, mec="white", mew=1.4, transform=fig.transFigure))
fig.text(0.086, 0.853, "from scratch", color=INK, fontsize=9.5, ha="left", va="center")
fig.lines.append(plt.Line2D([0.194], [0.853], marker="o", ms=6.5, color=ORANGE, mec="white", mew=1.4, transform=fig.transFigure))
fig.text(0.206, 0.853, "after pre-training on the earlier simulator", color=INK, fontsize=9.5, ha="left", va="center")
fig.text(0.07, 0.962, "One labelled image leaves little for pre-training to add, except on the deep slab",
         fontsize=14.5, color=INK, weight="bold", ha="left")
fig.text(0.07, 0.912,
         "A small U-Net scored on real test labels after training on a few real labelled images, from scratch (blue) or after\n"
         "pre-training on the 500 images of the earlier public simulator (orange; 0 = no real label). Mean of 3 draws; whiskers: spread between draws.",
         fontsize=9.5, color=MUTED, ha="left", va="center", linespacing=1.4)
fig.text(0.07, 0.025,
         "Giarratano counts regions of 91 x 91 px (ten are about one image). OCTA-500 from a third-party copy (provisional). ROSE-1: Ma et al. 2021;\n"
         "its deep label marks only the capillaries that border the avascular zone, so that panel is a weak test. Before the independent check of the harness.",
         fontsize=8.5, color=MUTED, ha="left", va="center", linespacing=1.4)
fig.savefig(out, dpi=170, facecolor="white")
print("saved", out)
