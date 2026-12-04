"""The curves of stage 3 as one chart -> sheets/curves.png (numbers only: no picture of any set is drawn).

    run.sh chart.py [instrument]      default "D17 fitted"

Left: the 24 real regions beside the fovea and their own hand layouts with lines removed and added. Middle: regions
of the networks. Right: geometry only (code/merged.py): how much of a layout or of a network is left as lines of
their own once lines closer than 30 um have become one.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as K  # noqa: E402
from analyse import beside, rows_of  # noqa: E402

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE = ("#84b9f3", "#519ced", "#257de0", "#1757ac", "#0e3d7e")  # ordinal ramp, validated (dataviz validate_palette.js --ordinal)
ORANGE = ("#f09a6c", "#e8691f", "#bd4d15", "#8c370d", "#5c2306")  # ordinal ramp, validated the same way
LAYOUTS = (("less25", "25 % of the lines removed"), ("base", "hand layout as drawn"), ("add25", "25 % more line"), ("add50", "50 % more line"), ("add100", "100 % more line"))
NETWORKS = (("thin20", "superficial bed thinned to 20"), ("thin25", "thinned to 25"), ("thin30", "thinned to 30"), ("no_nfl", "as built, without the nerve-fibre bed"), ("as_is", "as built"))


def style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, loc="left", fontsize=11, color=INK, pad=10)
    ax.set_xlabel(xlabel, color=INK2, fontsize=9.5)
    ax.set_ylabel(ylabel, color=INK2, fontsize=9.5)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9, length=0)


def main() -> None:
    inst = sys.argv[1] if len(sys.argv) > 1 else "D17 fitted"
    reg = rows_of(K.OUT / "regions.jsonl")
    net = rows_of(K.OUT / "networks.jsonl")
    keys = beside(reg)
    cuts = np.array(K.CUTS)

    def curve(rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
        m = np.array([[r[k] for k in K.KEYS] for r in rows], dtype=float)
        return m.mean(axis=0), m.std(axis=0, ddof=1) / np.sqrt(len(m))

    real_rows = [r for r in reg if r["role"] == "real" and r["key"] in keys]
    real, real_se = curve(real_rows)
    fig, axes = plt.subplots(1, 3, figsize=(17.5, 5.6), dpi=150, gridspec_kw={"width_ratios": [1, 1, 0.9]})
    fig.patch.set_facecolor("#ffffff")

    # left: layouts
    ax = axes[0]
    style(ax, f"Real regions and their own hand layouts through the instrument\n(24 regions beside the fovea; instrument: {inst})", "cut c (share of the picture's white W)", "centre line at least c W bright (mm/mm2)")
    for (case, name), colour in zip(LAYOUTS, BLUE):
        sel = [r for r in reg if r["role"] == "render" and r["kind"] == "hand_w" and r["case"] == case and r["instrument"] == inst and r["floor"] == "export" and r["rep"] == 0 and r["key"] in keys]
        if not sel:
            continue
        y, _ = curve(sel)
        held = float(np.mean([r["line_mm"] for r in sel]))
        ax.plot(cuts, y, color=colour, linewidth=2, label=f"{name}: {held:.0f} mm/mm2 in the layout")
    ax.fill_between(cuts, real - 2 * real_se, real + 2 * real_se, color=INK, alpha=0.13, linewidth=0)
    ax.plot(cuts, real, color=INK, linewidth=2.6, label="real pictures (band: 2 standard errors)")
    ax.annotate("real pictures", xy=(cuts[7], real[7]), xytext=(cuts[7] + 0.03, real[7] + 7.0), color=INK, fontsize=9.5, arrowprops={"arrowstyle": "-", "color": AXIS, "linewidth": 0.8})
    ax.legend(frameon=False, fontsize=8.6, labelcolor=INK2, loc="lower left")

    # middle: networks
    ax = axes[1]
    style(ax, "Regions of the networks through the same instrument\n(round 3, eyes 6001 to 6004, four regions each, 0.5 to 1.4 mm from the fovea)", "cut c (share of the picture's white W)", "centre line at least c W bright (mm/mm2)")
    shown = []
    for variant, name in NETWORKS:
        sel = [r for r in net if r["variant"] == variant and r["instrument"] == inst]
        if sel:
            shown.append((float(np.mean([r["held"]["all"] for r in sel])), name, curve(sel)[0]))
    for (held, name, y), colour in zip(sorted(shown, key=lambda item: item[0]), ORANGE):
        ax.plot(cuts, y, color=colour, linewidth=2, label=f"{name}: {held:.0f} mm/mm2 in the slab")
    ax.fill_between(cuts, real - 2 * real_se, real + 2 * real_se, color=INK, alpha=0.13, linewidth=0)
    ax.plot(cuts, real, color=INK, linewidth=2.6, label="real pictures (band: 2 standard errors)")
    ax.annotate("real pictures", xy=(cuts[7], real[7]), xytext=(cuts[7] + 0.03, real[7] + 7.0), color=INK, fontsize=9.5, arrowprops={"arrowstyle": "-", "color": AXIS, "linewidth": 0.8})
    ax.legend(frameon=False, fontsize=8.6, labelcolor=INK2, loc="lower left")
    low = min(ax.get_ylim()[0], axes[0].get_ylim()[0])
    high = max(ax.get_ylim()[1], axes[0].get_ylim()[1])
    for a in axes[:2]:
        a.set_ylim(0, high)
        a.set_xlim(0.19, 0.71)

    # right: what can be drawn apart
    ax = axes[2]
    style(ax, "What a picture of 10 um pixels can show as lines of their own\n(geometry only: lines closer than 30 um become one)", "line in the layout or in the slab of the network (mm/mm2, projected)", "the same after merging at 30 um (mm/mm2)")
    merged = json.loads((K.OUT / "merged.json").read_text())["summary"]
    lay = sorted([(v["true_mm_per_mm2"], v["merged_at_30_um"], k) for k, v in merged.items() if k.startswith("layout")])
    nets = sorted([(v["true_mm_per_mm2"], v["merged_at_30_um"], k) for k, v in merged.items() if k.startswith("network")])
    top = max(p[0] for p in lay + nets) + 3
    ax.plot([0, top], [0, top], color=AXIS, linewidth=1.0, linestyle=(0, (2, 2)))
    ax.annotate("nothing merges", xy=(top - 16, top - 16), xytext=(top - 30, top - 9), color=INK2, fontsize=9, arrowprops={"arrowstyle": "-", "color": AXIS, "linewidth": 0.8})
    ax.plot([p[0] for p in lay], [p[1] for p in lay], color=BLUE[2], linewidth=2, marker="o", markersize=8, markeredgecolor="#ffffff", markeredgewidth=1.5, label="hand layouts: 25 % removed, as drawn, +25, +50, +100 % at random")
    ax.plot([p[0] for p in nets], [p[1] for p in nets], color=ORANGE[1], linewidth=2, marker="s", markersize=8, markeredgecolor="#ffffff", markeredgewidth=1.5, label="networks: thinned to 10 and 20 without the nerve-fibre bed,\nthinned to 20, without the nerve-fibre bed, as built")
    hand = [p for p in lay if p[2].endswith(" base")][0]
    built = [p for p in nets if p[2].endswith(" as_is")][0]
    ax.annotate(f"hand tracings: {hand[0]:.1f}, of it {hand[1]:.1f}", xy=(hand[0], hand[1]), xytext=(hand[0] - 9, hand[1] + 9.5), color=INK, fontsize=9, arrowprops={"arrowstyle": "-", "color": AXIS, "linewidth": 0.8})
    ax.annotate(f"network as built: {built[0]:.1f}, of it {built[1]:.1f}", xy=(built[0], built[1]), xytext=(built[0] - 4, built[1] - 9), color=INK, fontsize=9, arrowprops={"arrowstyle": "-", "color": AXIS, "linewidth": 0.8})
    ax.set_xlim(0, top)
    ax.set_ylim(0, top)
    ax.legend(frameon=False, fontsize=8.6, labelcolor=INK2, loc="lower right")
    fig.tight_layout(w_pad=2.5)
    out = K.CONTENT / "sheets" / ("curves.png" if inst == "D17 fitted" else f"curves__{inst.replace(' ', '_')}.png")
    fig.savefig(out, facecolor="#ffffff")
    table = {"instrument": inst, "cuts": list(K.CUTS), "real_mean": real.tolist(), "real_se": real_se.tolist()}
    (K.OUT / "chart_numbers.json").write_text(json.dumps(table, indent=1) + "\n")
    print(out)


if __name__ == "__main__":
    main()
