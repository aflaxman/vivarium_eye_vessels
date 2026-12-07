"""The one figure of the report of stage S of experiment 3D-1: the guard 'trained out'.

For every arm the ratio that the guard reads (the loss of the twin with 2 n steps over the loss of
seed 0 with n steps, on the arm's 64 fixed training windows) beside the line 0.95.  Every number is
read from report/tables/numbers.json (entries 'trained: ...', which name harness/runs/trained_out.json
and the key).  Losses of the training side only: no score of a threshold field or of a test eye, and
no picture of a volume.  The arms stand in the order in which trained_out.json names them.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
NUMBERS = REPORT / "tables" / "numbers.json"
OUT = REPORT / "figures" / "guard_trained_out.png"

SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e6e6e6"
SERIES_1 = "#257de0"  # 2,000 to 4,000 steps
SERIES_2 = "#f47230"  # 4,000 to 8,000 steps
ARMS = ["R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P"]


def entries() -> dict:
    with open(NUMBERS) as handle:
        book = json.load(handle)
    return {entry["id"]: entry for entry in book["entries"]}


def main() -> None:
    book = entries()
    line = book["trained: line"]["value"]
    assert book["trained: line"]["file"] == "harness/runs/trained_out.json"
    first, second = {}, {}
    for arm in ARMS:
        first[arm] = book[f"trained: at_2000 -> {arm} -> ratio"]["value"]
        key = f"trained: at_4000 -> {arm} -> ratio"
        if key in book:
            second[arm] = book[key]["value"]

    plt.rcParams["font.family"] = "DejaVu Sans"
    figure, axes = plt.subplots(figsize=(8.4, 5.0), dpi=200)
    figure.patch.set_facecolor(SURFACE)
    axes.set_facecolor(SURFACE)
    rows = {arm: len(ARMS) - 1 - place for place, arm in enumerate(ARMS)}

    low, high = 0.935, 0.985
    axes.axvspan(low, line, color="#f5f5f5", zorder=0, linewidth=0)
    axes.axvline(line, color=TEXT, linewidth=1.2, zorder=2)
    # The two ratios of an arm stand a little apart in height, so that two that are nearly
    # equal (arm R: 0.947398 and 0.947412) are both seen.
    up, down = 0.2, -0.2
    for arm in ARMS:
        axes.axhline(rows[arm], color=GRID, linewidth=1.0, zorder=1)
    axes.scatter(
        [first[arm] for arm in ARMS],
        [rows[arm] + up for arm in ARMS],
        s=80,
        marker="o",
        color=SERIES_1,
        edgecolor=SURFACE,
        linewidth=1.6,
        zorder=5,
        label="twin of 4,000 steps over seed 0 of 2,000 steps",
    )
    axes.scatter(
        [second[arm] for arm in ARMS if arm in second],
        [rows[arm] + down for arm in ARMS if arm in second],
        s=70,
        marker="s",
        color=SERIES_2,
        edgecolor=SURFACE,
        linewidth=1.6,
        zorder=6,
        label="twin of 8,000 steps over the run of 4,000 steps",
    )

    axes.set_xlim(low, high)
    axes.set_ylim(-0.75, len(ARMS) + 0.05)
    axes.set_yticks([rows[arm] for arm in ARMS])
    axes.set_yticklabels(ARMS, color=TEXT, fontsize=10)
    ticks = [0.94, 0.95, 0.96, 0.97, 0.98]
    axes.set_xticks(ticks)
    axes.set_xticklabels([f"{tick:.2f}" for tick in ticks], color=TEXT_SECONDARY, fontsize=9)
    axes.tick_params(axis="both", length=0)
    for side in ("top", "right", "left", "bottom"):
        axes.spines[side].set_visible(False)
    axes.set_xlabel(
        "ratio: loss after 2 n steps over loss after n steps, on the arm's 64 fixed training windows",
        color=TEXT_SECONDARY,
        fontsize=9,
        labelpad=8,
    )
    top = len(ARMS) - 0.3
    axes.text(line - 0.0006, top, "below the line: not trained out", ha="right", va="center",
              color=TEXT_SECONDARY, fontsize=8.5)
    axes.text(line + 0.0006, top, "the line 0.95; at or above it: trained out", ha="left",
              va="center", color=TEXT_SECONDARY, fontsize=8.5)
    legend = axes.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=2,
        frameon=False,
        fontsize=9,
        handletextpad=0.4,
        columnspacing=2.0,
    )
    for text in legend.get_texts():
        text.set_color(TEXT)
    figure.suptitle(
        "The guard 'trained out': the ratio of every arm beside the line",
        x=0.012,
        y=0.988,
        ha="left",
        color=TEXT,
        fontsize=11.5,
        fontweight="bold",
    )
    figure.text(
        0.012,
        0.93,
        "Losses of the training side only (harness/runs/trained_out.json). The arms stand in the "
        "order of that file, which is no order by a score.",
        ha="left",
        va="center",
        color=TEXT_SECONDARY,
        fontsize=8.5,
    )
    figure.text(
        0.012,
        0.022,
        "R0 and 2D-P were trained out at 2,000 steps and were not trained again: they have no "
        "second ratio.",
        ha="left",
        va="center",
        color=TEXT_SECONDARY,
        fontsize=8.5,
    )
    figure.subplots_adjust(left=0.075, right=0.985, top=0.875, bottom=0.235)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUT, facecolor=SURFACE)
    print("written", OUT, OUT.stat().st_size, "bytes")
    print("first", first)
    print("second", second)


if __name__ == "__main__":
    main()
