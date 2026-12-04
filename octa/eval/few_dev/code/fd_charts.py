"""One chart per test of the few-label test in its development form: sheets/fewdev_<test>.png. No PyTorch.

    /opt/vev/bin/python -I -B fd_charts.py          (matplotlib is in that environment, not in the harness's)

Added by the stage that ran the queue; it reads results.json (the table maker's numbers) and nothing else: no
picture, no label, no record. A chart of numbers only, so nothing of ROSE is shown.

First panel: the saved network of every start before any real label (one number each, at its own threshold; a scale
of its own, because these lie far from the others on two tests). Second panel: the score of every start after k real
labels: a small dot per draw, a line through the means of the three draws.
Right panel: what the addendum reads: the PAIRED difference pre-trained minus from scratch on the same draw; a dot
per draw, a line through the means; the mean marker is FILLED where the cell reads up or down by the rule of the
addendum and HOLLOW where it reads nothing; the grey band is the floor of the test.

Colours (dataviz method; validated with scripts/validate_palette.js --pairs all --mode light: all checks pass, worst
pair CVD dE 10.2, normal-vision dE 21.8; yellow and aqua are under 3:1 on white, so every series also has a marker
shape of its own and the legend names it). From scratch is the reference and is drawn in neutral grey.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ROOT / "sheets"
TITLES = {
    "giarratano": "Giarratano: every visible vessel",
    "octa500_3m": "OCTA-500 3 mm: large vessels",
    "rose1_svc": "ROSE-1 superficial: thick vessels as pixels, thin ones as lines",
    "rose1_dvc": "ROSE-1 deep: centre lines around the avascular zone",
}
SCORE = {"dice": "Dice", "cl_f1": "cl-F1 within 3 px"}
INK, INK2, GRID, AXIS, SURFACE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
# role -> (colour, marker); the two sets of the project take the roles "set A" and "set B" in the order of the plan
ROLE_STYLE = {
    "scratch": ("#666666", "o"),
    "nullcurves": ("#f2a600", "D"),
    "kreitner": ("#00b894", "^"),
    "A": ("#257de0", "o"),
    "B": ("#ec4647", "s"),
}
ROLE_WORDS = {"scratch": "from scratch", "nullcurves": "null set (random curves)", "kreitner": "earlier simulator (Kreitner et al. 2024)"}


def style_of(init: str, inits: list[str]) -> tuple[str, str]:
    if init in ROLE_STYLE:
        return ROLE_STYLE[init]
    own = [i for i in inits if i not in ROLE_STYLE]
    return ROLE_STYLE["A" if own.index(init) == 0 else "B"]


def label_of(init: str) -> str:
    return ROLE_WORDS.get(init, f"project set {init}")


def clean(ax) -> None:  # noqa: ANN001
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(1.0)
    ax.tick_params(colors=INK2, labelsize=9, length=3, color=AXIS)
    ax.grid(axis="y", color=GRID, linewidth=1.0)
    ax.set_axisbelow(True)


def chart(test: str, block: dict, doc: dict) -> Path | None:
    ks = sorted(block["ks"])
    inits = block["inits"]
    scores = {(r["init"], r["k"]): r for r in block["scores"]}
    if not scores:
        return None
    diffs = {(r["a"], r["k"]): r for r in block["to_scratch"]}
    floor = None
    for r in block["to_scratch"]:
        if r["a"] in ("nullcurves", "kreitner") and r["floor"] is not None:
            floor = r["floor"]
    score = SCORE[block["primary"]]
    floor_words = ""
    fig, (before, left, right) = plt.subplots(1, 3, figsize=(13.5, 5.6), dpi=150, gridspec_kw={"width_ratios": [0.36, 1.0, 1.0]})
    fig.patch.set_facecolor(SURFACE)
    n = len(inits)
    offsets = {init: (i - (n - 1) / 2.0) * 0.07 for i, init in enumerate(inits)}
    xpos = {k: i + 1 for i, k in enumerate(ks)}

    clean(left)
    for init in inits:
        colour, marker = style_of(init, inits)
        xs, means = [], []
        for k in ks:
            r = scores.get((init, k))
            if r is None:
                continue
            x = xpos[k] + offsets[init]
            left.scatter([x] * len(r["per_draw"]), r["per_draw"], s=22, color=colour, marker=marker, edgecolors=SURFACE, linewidths=0.6, zorder=3, alpha=0.9)
            if r["complete"]:
                xs.append(x)
                means.append(r["mean"])
        if xs:
            left.plot(xs, means, color=colour, linewidth=2.0, solid_capstyle="round", solid_joinstyle="round", zorder=4)
            left.scatter(xs, means, s=64, color=colour, marker=marker, edgecolors=SURFACE, linewidths=2.0, zorder=5)
    left.set_xticks([xpos[k] for k in ks])
    left.set_xticklabels([f"k = {k}" for k in ks])
    left.set_xlim(0.5, len(ks) + 0.5)
    left.set_ylabel(f"{score} on the validation part ({block['n_scored']} images)", color=INK2, fontsize=9.5)
    left.set_title("With k real labels: dots = the three draws, line = their mean", loc="left", fontsize=10.5, color=INK, pad=8)

    clean(before)
    pre0 = [i for i in inits if i in block["zero_shot"]]
    for j, init in enumerate(pre0):
        colour, marker = style_of(init, inits)
        z = block["zero_shot"][init]
        before.scatter([j], [z["score"]], s=72, color=colour, marker=marker, edgecolors=SURFACE, linewidths=2.0, zorder=5)
        before.annotate(f"{z['score']:.3f}", (j, z["score"]), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8.5, color=INK)
    before.set_xticks([])
    before.set_xlim(-0.7, max(len(pre0) - 0.3, 0.7))
    before.margins(y=0.18)
    before.set_xlabel("saved networks,\nnot trained further", color=INK2, fontsize=9)
    before.set_ylabel(f"{score} on the validation part (its own scale)", color=INK2, fontsize=9.5)
    before.set_title("No real label", loc="left", fontsize=10.5, color=INK, pad=8)

    clean(right)
    if floor is not None:
        right.axhspan(-floor, floor, color="#666666", alpha=0.10, linewidth=0, zorder=1)
        other = sorted({(r["a"], r["floor"]) for r in block["to_scratch"] if r["floor"] is not None and r["floor"] != floor})
        floor_words = f"\nGrey band in the right panel: the floor of the test, ±{floor:.3f}" + "".join(f" (±{f:.3f} for every difference of {a})" for a, f in other) + ": a mean difference under it is read as nothing."
    right.axhline(0.0, color=AXIS, linewidth=1.0, zorder=2)
    pre = [i for i in inits if i != "scratch"]
    offs = {init: (i - (len(pre) - 1) / 2.0) * 0.08 for i, init in enumerate(pre)}
    for init in pre:
        colour, marker = style_of(init, inits)
        xs, means, filled = [], [], []
        for k in ks:
            r = diffs.get((init, k))
            if r is None:
                continue
            x = xpos[k] + offs[init]
            right.scatter([x] * len(r["per_draw"]), r["per_draw"], s=22, color=colour, marker=marker, edgecolors=SURFACE, linewidths=0.6, zorder=3, alpha=0.9)
            if len(r["per_draw"]) == 3:
                xs.append(x)
                means.append(r["mean"])
                filled.append(r["reading"] in ("up", "down"))
        if xs:
            right.plot(xs, means, color=colour, linewidth=2.0, solid_capstyle="round", solid_joinstyle="round", zorder=4)
            for x, m, f in zip(xs, means, filled):
                right.scatter([x], [m], s=72, facecolors=colour if f else SURFACE, edgecolors=colour, marker=marker, linewidths=2.0, zorder=5)
    right.set_xticks([xpos[k] for k in ks])
    right.set_xticklabels([f"k = {k}" for k in ks])
    right.set_xlim(0.5, len(ks) + 0.5)
    right.set_ylabel(f"pre-trained minus from scratch, same draw ({score})", color=INK2, fontsize=9.5)
    right.set_title("The number that is read: the paired difference to scratch", loc="left", fontsize=10.5, color=INK, pad=8)


    handles = []
    for init in inits:
        colour, marker = style_of(init, inits)
        handles.append(Line2D([0], [0], color=colour, marker=marker, markersize=8, markeredgecolor=SURFACE, markeredgewidth=1.5, linewidth=2.0, label=label_of(init)))
    legend = fig.legend(handles=handles, loc="lower center", ncol=len(handles), frameon=False, fontsize=9.5, handlelength=2.6, columnspacing=1.8, bbox_to_anchor=(0.5, 0.012))
    for text in legend.get_texts():
        text.set_color(INK)
    done = f"{doc['jobs_with_a_record']} of {doc['jobs_planned']} jobs"
    fig.suptitle(f"{TITLES.get(test, test)}  ·  few real labels after pre-training, development form (validation part)", x=0.012, y=0.985, ha="left", fontsize=12.5, color=INK, fontweight="bold")
    fig.text(0.012, 0.945, f"k real labelled training images, 3 draws, U-Net; scored on the validation part alone; no test image. {done} had a record when this was drawn "
             f"({doc['written_utc']} UTC). Numbers: results.json.\nRight panel: a filled mean marker = the cell reads up or down by the rule of the addendum "
             "(one sign in the three draws, mean above their spread and not under the floor, on both threshold grids); hollow = it reads nothing." + floor_words, fontsize=8.5, color=INK2, ha="left", va="top")
    fig.subplots_adjust(left=0.06, right=0.985, top=0.795, bottom=0.17, wspace=0.27)
    SHEETS.mkdir(parents=True, exist_ok=True)
    out = SHEETS / f"fewdev_{test}.png"
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)
    return out


def main() -> int:
    doc = json.loads((ROOT / "results.json").read_text())
    written = []
    for test, block in doc["tests"].items():
        out = chart(test, block, doc)
        if out is not None:
            written.append(str(out))
    print("\n".join(written) if written else "no test has a training record yet: no chart")
    return 0


if __name__ == "__main__":
    sys.exit(main())
