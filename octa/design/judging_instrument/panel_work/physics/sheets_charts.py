"""Charts of the bench tests and of the matched measurements.

    python sheets_charts.py BUILD_DIR REAL_MEASURES.json SHEET_DIR

Colours: blue = rendered / model, orange = real / published, aqua = a third series (validated
with the palette checker of the charting guide: all checks pass on a white surface; the
contrast warning is met with direct labels).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, SECOND, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
DEVICE = {"angiovue_3mm": "AngioVue 3 mm", "angiovue_6mm_hd": "AngioVue HD 6 mm", "triton_3mm": "Triton 3 mm", "triton_6mm": "Triton 6 mm", "plex_3mm": "PLEX Elite 3 mm", "plex_6mm": "PLEX Elite 6 mm"}
REAL_SET = {"angiovue_3mm": "angiovue_3mm_superficial_rose", "angiovue_6mm_hd": "angiovue_6mm_superficial_edmond", "triton_3mm": "triton_3mm_superficial_octagon",
            "triton_6mm": "triton_6mm_superficial_octagon", "plex_3mm": "plex_3mm_superficial_aroma", "plex_6mm": "plex_6mm_superficial_aroma"}


def style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, pad=8)
    ax.set_xlabel(xlabel, fontsize=9, color=SECOND)
    ax.set_ylabel(ylabel, fontsize=9, color=SECOND)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=SECOND, labelsize=8.5, length=3, color=AXIS)


def line(ax, x, y, colour, label, marker="o", only_markers=False):
    ax.plot(x, y, color=colour, linewidth=0 if only_markers else 1.8, marker=marker, markersize=7, markeredgecolor="white", markeredgewidth=1.4, label=label, solid_capstyle="round", solid_joinstyle="round")


def legend(ax, **kwargs) -> None:
    box = ax.legend(frameon=False, fontsize=8.5, labelcolor=SECOND, handlelength=1.6, **kwargs)
    return box


def bench(tests: dict, peaks: dict, sim: dict, real: dict, path: Path) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(15.5, 9.2), dpi=120)
    fig.patch.set_facecolor("white")

    ax = axes[0, 0]
    su = tests["su_phantom"]
    widths = [8, 12, 24, 32, 64]
    line(ax, widths, [su["published"][str(w)] for w in widths], ORANGE, "published (Su 2016, Table 1)", only_markers=True)
    line(ax, widths, [su["as the device (mean of the two)"][str(w)] for w in widths], BLUE, "model: beam 8.6 um, gate 18 um, B 0.26")
    ax.set_xscale("log")
    ax.set_xticks(widths, [str(w) for w in widths])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_ylim(0.6, 1.05)
    ax.annotate(f"{su['as the device (mean of the two)']['8']:.2f} against {su['published']['8']:.2f}", (8, su["as the device (mean of the two)"]["8"]), textcoords="offset points", xytext=(8, -14), fontsize=8.5, color=INK)
    style(ax, "Blood phantom of Su 2016: signal of a channel against its width", "channel width (um)", "value relative to the 64 um channel")
    legend(ax, loc="lower right")

    ax = axes[0, 1]
    w = tests["widening"]
    lumens = [r["lumen_um"] for r in w["with noise"]["rows"]]
    ax.axhspan(5.7 - 3.2, 5.7 + 3.2, color=ORANGE, alpha=0.10, linewidth=0)
    ax.plot([3.6, 38.7], [5.7, 5.7], color=ORANGE, linewidth=1.8, label="published: +5.7 um, SD 3.2 (Mo 2016)")
    line(ax, lumens, [r["picture_derivative_um"] - r["lumen_um"] for r in w["with noise"]["rows"]], BLUE, f"model with noise: mean +{w['with noise']['derivative_rule_mean']:.1f} um")
    line(ax, lumens, [r["picture_derivative_um"] - r["lumen_um"] for r in w["without noise"]["rows"]], AQUA, f"model without noise: mean +{w['without noise']['derivative_rule_mean']:.1f} um", marker="s")
    ax.set_ylim(0, 14)
    style(ax, "Apparent width minus lumen (rule of Mo 2016), AngioVue 3 mm", "lumen (um)", "apparent width minus lumen (um)")
    legend(ax, loc="upper right")

    ax = axes[0, 2]
    for name, colour, marker in (("angiovue_3mm", BLUE, "o"), ("triton_3mm", ORANGE, "s"), ("plex_3mm", AQUA, "^")):
        table = tests["plateau"][name]
        line(ax, table["lumen_um"], table["peak"], colour, DEVICE[name], marker=marker)
    ax.set_xscale("log")
    ax.set_xticks([3, 5, 8, 15, 30, 60, 90], ["3", "5", "8", "15", "30", "60", "90"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_ylim(0, 1.08)
    angio = tests["plateau"]["angiovue_3mm"]
    ax.annotate(f"5 um: {np.interp(5, angio['lumen_um'], angio['peak']):.2f}\n8 um: {np.interp(8, angio['lumen_um'], angio['peak']):.2f}", (8, np.interp(8, angio["lumen_um"], angio["peak"])), textcoords="offset points", xytext=(14, -26), fontsize=8.5, color=INK)
    style(ax, "Peak of a round vessel against its lumen (plateau = 1)", "lumen (um)", "peak signal, no noise")
    legend(ax, loc="lower right")

    ax = axes[1, 0]
    rows = tests["background_law"]["rows"]
    line(ax, [r["S"] for r in rows], [r["gao_mean_rel"] for r in rows], ORANGE, "published law (Gao 2016, Eq. 1)", only_markers=False)
    line(ax, [r["S"] for r in rows], [r["mean_rel"] for r in rows], BLUE, "model: no vessels, ILM to IS/OS, in the pit")
    style(ax, "Background of the avascular zone against signal strength", "signal strength S of Gao 2016 (800 per decade of reflectance)", "mean background relative to S = 1067")
    legend(ax, loc="upper left")

    ax = axes[1, 1]
    classes = list(peaks["angiovue_3mm"]["real"])
    x = np.arange(len(classes))
    line(ax, x, [peaks["angiovue_3mm"]["real"][c]["median"] for c in classes], ORANGE, "real: 39 ROSE-1 pictures (superficial)", only_markers=False)
    line(ax, x, [np.nan if peaks["angiovue_3mm"]["rendered"][c]["median"] is None else peaks["angiovue_3mm"]["rendered"][c]["median"] for c in classes], BLUE, "rendered: stand-in eyes, preset angiovue_3mm")
    ax.set_xticks(x, [c.replace("-", " to ") for c in classes])
    ax.set_ylim(0, 1.25)
    style(ax, "Brightness of vessels against apparent width, AngioVue 3 mm", "width at half height in the picture (um)", "peak grey relative to the plateau of wide vessels")
    legend(ax, loc="lower right")

    ax = axes[1, 2]
    offsets = np.arange(-60, 61)
    real_profile = real["sets"][REAL_SET["angiovue_3mm"]].get("thin_profile_median")
    sim_profile = sim["angiovue_3mm"]["sets"]["superficial"].get("thin_profile_median")
    ax.plot(offsets, real_profile, color=ORANGE, linewidth=1.8, label="real: ROSE-1")
    ax.plot(offsets, sim_profile, color=BLUE, linewidth=1.8, label="rendered")
    ax.set_xlim(-45, 45)
    style(ax, "Mean cross-section of thin vessels, AngioVue 3 mm", "distance across the vessel (um)", "grey between its own floor (0) and peak (1)")
    legend(ax, loc="upper right")

    fig.suptitle("Bench tests of the instrument model against published numbers and against real pictures", x=0.01, ha="left", fontsize=13, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    print(path)


def matched(peaks: dict, sim: dict, real: dict, path: Path) -> None:
    names = list(DEVICE)
    fig, axes = plt.subplots(2, 6, figsize=(21, 7.4), dpi=110)
    fig.patch.set_facecolor("white")
    offsets = np.arange(-60, 61)
    for column, name in enumerate(names):
        ax = axes[0, column]
        classes = list(peaks[name]["real"])
        x = np.arange(len(classes))
        line(ax, x, [np.nan if peaks[name]["real"][c]["median"] is None else peaks[name]["real"][c]["median"] for c in classes], ORANGE, "real")
        line(ax, x, [np.nan if peaks[name]["rendered"][c]["median"] is None else peaks[name]["rendered"][c]["median"] for c in classes], BLUE, "rendered")
        ax.set_xticks(x, [c.split("-")[0] + "+" for c in classes])
        ax.set_ylim(0, 1.3)
        style(ax, DEVICE[name], "apparent width class, from (um)", "peak relative to plateau" if column == 0 else "")
        if column == 0:
            legend(ax, loc="lower right")
        ax = axes[1, column]
        real_profile = real["sets"][REAL_SET[name]].get("thin_profile_median")
        sim_profile = sim[name]["sets"]["superficial"].get("thin_profile_median")
        if real_profile is not None:
            ax.plot(offsets, real_profile, color=ORANGE, linewidth=1.8, label="real")
        if sim_profile is not None:
            ax.plot(offsets, sim_profile, color=BLUE, linewidth=1.8, label="rendered")
        ax.set_xlim(-45, 45)
        style(ax, "", "distance across a thin vessel (um)", "grey, floor 0 to peak 1" if column == 0 else "")
        if column == 0:
            legend(ax, loc="upper right")
    fig.suptitle("Matched measurements on superficial slabs, real exports against renderings of the preset: brightness against width (top), cross-section of thin vessels (bottom)", x=0.01, ha="left", fontsize=12.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    print(path)


def main() -> None:
    build, out = Path(sys.argv[1]), Path(sys.argv[3])
    tests = json.loads((build / "tests.json").read_text())
    peaks = json.loads((build / "peak_by_width.json").read_text())
    sim = json.loads((build / "sim_measures.json").read_text())
    real = json.loads(Path(sys.argv[2]).read_text())
    out.mkdir(parents=True, exist_ok=True)
    bench(tests, peaks, sim, real, out / "bench_tests.png")
    matched(peaks, sim, real, out / "matched_width_and_brightness.png")


if __name__ == "__main__":
    main()
