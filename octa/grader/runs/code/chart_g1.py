"""out/chart.png: every training of stage 2 beside its bar, from out/results.json. Numbers only: no picture of any set.

    /opt/vev/bin/python -I chart_g1.py        (the harness's environment has no matplotlib)

One row of panels per real test; left the whole development part, right the validation part alone. A row of a panel
is a simulated set; a mark is ONE training (one seed): a blue disc at the network's own threshold, an orange diamond
at the one threshold at which it marks what the graders mark. The grey vertical line is the best classical filter
(left: on the whole development part, where its parameters were searched on training pictures; right: on the
validation part). The means over the seeds stand as figures at the right of each panel (own / graders' fraction),
so that no value has to be read off a colour alone.

Colours: the first two slots of the validated default palette of the chart guide (blue #257de0, orange #f47230;
checked with its validate_palette.js: colour-blind separation 26.6, normal-vision 35.2; orange is under 3:1 against
white, hence the second shape and the figures). Light surface; grid and axes recessive; text in text inks.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "out"
BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID, AXIS, SURFACE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
BAR = {"nullcurves": "NULL SET (random curves, no anatomy)", "kreitner": "earlier simulator (Kreitner 2024)", "kreitnerstroke": "earlier simulator, stroke labels"}
TITLE = {"giarratano": "Giarratano · every visible vessel · Dice", "rose1_svc": "ROSE-1 superficial · thick or thin · Dice",
         "rose1_dvc": "ROSE-1 deep · centre lines · cl-F1 at 3 px", "octa500_3m": "OCTA-500 3 mm · large vessels · Dice"}


def rows_of(t: dict) -> list[tuple[str, dict | None, bool]]:
    rows = [(BAR[b], t["bar"][b], False) for b in BAR if t["bar"].get(b)]
    rows.append(("", None, False))  # a gap between the bar and the sets
    for tag in t["order"]:
        words = t["words_of_set"][tag]
        if "sprouts" in words and not any("sprouts" in r[0] for r in rows):
            rows.append(("", None, False))  # a gap between the two patterns
        rows.append((f"{tag}  ·  {words}", t["sets"].get(tag), words.startswith("NEW")))
    return rows


def mean(v) -> float | None:
    v = [x for x in (v or []) if x is not None]
    return float(np.mean(v)) if v else None


def main() -> None:
    doc = json.loads((OUT / "results.json").read_text())
    tests = list(doc["tests"])
    all_rows = {test: rows_of(doc["tests"][test]) for test in tests}
    heights = [len(all_rows[test]) + 2.2 for test in tests]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "text.color": INK, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK, "axes.linewidth": 0.8, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE})
    fig = plt.figure(figsize=(17.5, 0.265 * sum(heights) + 2.0), dpi=130)
    gs = fig.add_gridspec(len(tests), 2, height_ratios=heights, left=0.325, right=0.925, top=1.0 - 1.45 / fig.get_figheight(), bottom=0.6 / fig.get_figheight(),
                          hspace=0.42, wspace=0.34)
    for i, test in enumerate(tests):
        t = doc["tests"][test]
        rows = all_rows[test]
        vals = []
        for _, r, _ in rows:
            if r:
                for key in ("own", "graders", "own_validation_part", "graders_validation_part"):
                    vals += [x for x in (r.get(key) or []) if x is not None]
        flt = t["filter"]
        if flt:
            vals += [flt["whole"], flt["validation_part"]]
        lo, hi = min(vals), max(vals)
        pad = 0.06 * (hi - lo)
        for j, (own_key, gr_key, part) in enumerate((("own", "graders", "whole development part"), ("own_validation_part", "graders_validation_part", "validation part alone"))):
            ax = fig.add_subplot(gs[i, j])
            ax.set_xlim(lo - pad, hi + pad)
            ax.set_ylim(len(rows) - 0.4, -0.9)
            ax.grid(axis="x", color=GRID, linewidth=0.8)
            ax.set_axisbelow(True)
            for side in ("top", "right", "left"):
                ax.spines[side].set_visible(False)
            ax.tick_params(axis="y", length=0)
            ax.tick_params(axis="x", length=3, color=AXIS)
            if flt:
                x = flt["whole"] if j == 0 else flt["validation_part"]
                ax.axvline(x, color=INK2, linewidth=1.1, zorder=1)
                ax.text(x - 0.012 * (hi - lo + 2 * pad), -0.62, f"best filter {x:.3f}" + (" (optimistic)" if j == 0 else ""), ha="right", va="center", fontsize=7.5, color=INK2)
            for y, (label, r, new) in enumerate(rows):
                if not label:
                    continue
                ax.axhline(y, color=GRID, linewidth=0.6, zorder=0)
                if r is None:
                    continue
                # the two readings sit a little above and below the row's line, so that neither hides the other where they agree
                for key, colour, marker, size, dy in ((own_key, BLUE, "o", 7.2, -0.17), (gr_key, ORANGE, "D", 6.2, 0.17)):
                    v = [x for x in (r.get(key) or []) if x is not None]
                    ax.plot(v, [y + dy] * len(v), linestyle="none", marker=marker, markersize=size, markerfacecolor=colour, markeredgecolor=SURFACE, markeredgewidth=1.4, zorder=3)
                a, b = mean(r.get(own_key)), mean(r.get(gr_key))
                ax.text(1.012, y, ("-" if a is None else f"{a:.3f}") + "  /  " + ("-" if b is None else f"{b:.3f}"), transform=ax.get_yaxis_transform(), ha="left", va="center",
                        fontsize=7.5, color=INK2)
            ax.set_yticks(range(len(rows)))
            if j == 0:
                labels = []
                for label, r, new in rows:
                    labels.append(label + ("   (not run)" if label and r is None else ""))
                ax.set_yticklabels(labels, fontsize=8.2)
                for tick, (label, r, new) in zip(ax.get_yticklabels(), rows):
                    tick.set_fontweight("bold" if new else "normal")
                    tick.set_color(INK if r is not None else INK2)
            else:
                ax.set_yticklabels([""] * len(rows))
            ax.set_title(f"{TITLE[test]} · {part}", loc="left", fontsize=9.5, fontweight="bold", color=INK, pad=6)
            ax.text(1.012, -0.62, "mean: own / graders'", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=7.0, color=INK2)
    q = doc["queue"]
    fig.text(0.012, 1.0 - 0.38 / fig.get_figheight(), "Networks trained on simulated pictures alone, scored on real, hand-labelled pictures (development parts)", fontsize=13,
             fontweight="bold", color=INK, va="center")
    fig.text(0.012, 1.0 - 0.72 / fig.get_figheight(),
             f"Each mark is one training (U-Net, 2,000 steps). {q['with_a_record']} of {q['planned']} planned trainings of this stage are in; rows marked (not run) have none yet. "
             f"Written {doc['written']}.", fontsize=9, color=INK2, va="center")
    handles = [Line2D([], [], linestyle="none", marker="o", markersize=7.2, markerfacecolor=BLUE, markeredgecolor=SURFACE, label="at the network's own threshold (the harness's row)"),
               Line2D([], [], linestyle="none", marker="D", markersize=6.2, markerfacecolor=ORANGE, markeredgecolor=SURFACE, label="at the one threshold where it marks what the graders mark"),
               Line2D([], [], color=INK2, linewidth=1.1, label="best classical filter")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.008, 1.0 - 0.86 / fig.get_figheight()), ncol=3, frameon=False, fontsize=9, handletextpad=0.5, columnspacing=2.0)
    fig.savefig(OUT / "chart.png", facecolor=SURFACE)
    print(f"chart written: {OUT / 'chart.png'}")


if __name__ == "__main__":
    main()
