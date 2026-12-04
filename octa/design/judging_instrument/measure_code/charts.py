"""Charts of the main findings (static PNG, matplotlib). No picture of any eye is shown here.

    python -I charts.py [quantiles] [lumen] [series] [flow]

Colours: thin-volume prototype blue, export prototype orange (the first two slots of a validated
categorical palette; checked with the palette validator for colour-vision deficiency), real
pictures as a grey band (quartiles) with a dark line (median). Every panel has a legend and the
values are in work/tables/*.json and work/bench_*.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work"
SHEETS = HERE.parent / "sheets"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, BAND = "#191919", "#666666", "#e6e6e6", "#d9d9d9"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK2, "axes.edgecolor": GRID, "axes.linewidth": 1.0,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 1.0, "grid.linestyle": "-",
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 160,
})  # fmt: skip


def series(ax, x, y, colour, label, style="-", marker="o"):
    ax.plot(x, y, style, color=colour, linewidth=2.0, marker=marker, markersize=6.5, markeredgecolor="white", markeredgewidth=1.6, label=label, solid_capstyle="round", solid_joinstyle="round")


def band(ax, x0, x1, lo, mid, hi, label):
    ax.fill_between([x0, x1], [lo, lo], [hi, hi], color=BAND, linewidth=0, label=label)
    ax.plot([x0, x1], [mid, mid], color=INK, linewidth=1.2)


def quantiles() -> None:
    tables = json.loads((WORK / "tables" / "main.json").read_text())
    devices = [d for d in ("angiovue_3mm", "triton_3mm", "plex_3mm", "angiovue_6mm_hd", "triton_6mm", "plex_6mm") if d in tables and "superficial" in tables[d]["slabs"]]
    keys = ["grey_p05_rel", "grey_p25_rel", "grey_p50_rel", "grey_p75_rel", "grey_p95_rel"]
    names = ["5th", "25th", "median", "75th", "95th"]
    fig, axes = plt.subplots(2, 3, figsize=(11.0, 6.4), sharey=True)
    for ax, device in zip(axes.ravel(), devices):
        rows = {r["key"]: r for r in tables[device]["slabs"]["superficial"]["rows"]}
        x = np.arange(len(keys))
        real = [rows[k]["real"] for k in keys]
        ax.fill_between(x, [r["q25"] for r in real], [r["q75"] for r in real], color=BAND, linewidth=0, label="real pictures: quartiles")
        ax.plot(x, [r["median"] for r in real], color=INK, linewidth=1.2, label="real pictures: median")
        series(ax, x, [rows[k]["physics"]["designs"] for k in keys], BLUE, "thin-volume prototype")
        series(ax, x, [rows[k]["export"]["designs"] for k in keys], ORANGE, "export prototype", marker="s")
        ax.set_xticks(x, names)
        ax.set_title(tables[device]["name"].split(" (")[0], loc="left", fontsize=9.5, color=INK)
        ax.set_ylim(0, 1.05)
    for ax in axes.ravel()[len(devices) :]:
        ax.set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("grey level / plateau of wide vessels")
    fig.supxlabel("percentile of the grey levels of a picture", fontsize=9, color=INK2)
    axes[0, 0].legend(loc="upper left", fontsize=8)
    fig.suptitle("Grey levels of the superficial slab: real exports and both prototypes on the three capillary designs (nominal acquisition)", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(SHEETS / "chart_grey_levels_superficial.png")
    plt.close(fig)


def lumen() -> None:
    bench = {p: json.loads((WORK / f"bench_{p}.json").read_text()) for p in ("physics", "export") if (WORK / f"bench_{p}.json").exists()}
    tables = json.loads((WORK / "tables" / "main.json").read_text())
    presets = ["angiovue_3mm", "triton_3mm", "plex_3mm"]
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 4.6), sharey=True)
    for ax, preset in zip(axes, presets):
        real = {r["key"]: r for r in tables[preset]["slabs"]["superficial"]["rows"]}["ridge_brightness_rel"]["real"]
        band(ax, 4, 30, real["q25"], real["median"], real["q75"], "real capillary ridges of the superficial slab: quartiles and median")
        for proto, colour, marker in (("physics", BLUE, "o"), ("export", ORANGE, "s")):
            if proto not in bench or "lumen" not in bench[proto]:
                continue
            data = bench[proto]["lumen"]
            x = data["lumens_um"]
            beds = data[preset]
            first = True
            for bed, style in (("superficial bed, 62 um", "-"), ("intermediate bed, 115 um", "--"), ("deep bed, 157 um", ":")):
                if bed not in beds:
                    continue
                name = ("thin-volume" if proto == "physics" else "export") + " prototype" + ("" if proto == "export" else ", " + bed.split(",")[0])
                series(ax, x, beds[bed]["picture_ridge_reading_over_plateau"], colour, name, style=style, marker=marker if first else None)
                first = False
        ax.axvspan(5.0, 6.0, color="#f2f2f2", linewidth=0, zorder=0)
        ax.set_xscale("log")
        ax.set_xticks([4, 5, 6, 8, 10, 15, 20, 30], ["4", "5", "6", "8", "10", "15", "20", "30"])
        ax.set_xlim(3.8, 31)
        ax.set_ylim(0, 1.05)
        ax.set_title(preset, loc="left", fontsize=9.5, color=INK)
    axes[0].set_ylabel("ridge reading of a lone vessel / plateau")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", ncol=3, fontsize=8, bbox_to_anchor=(0.005, 0.93), handlelength=3.6)
    fig.supxlabel("lumen of a straight vessel (um); shaded: 5 to 6 um. In a rendered eye a ridge reads about 0.1 V above a lone vessel of its lumen", fontsize=9, color=INK2)
    fig.suptitle("Brightness of a lone straight vessel against its lumen (noise-free phantoms, exported picture)", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.82))
    fig.savefig(SHEETS / "chart_brightness_against_lumen.png")
    plt.close(fig)


def lumen_series() -> None:
    data = json.loads((WORK / "tables" / "darkness.json").read_text())["angiovue_3mm"]["superficial"]
    fig, axes = plt.subplots(3, 3, figsize=(11.0, 8.8), sharex=True, sharey="row")
    rows = [("ridge_brightness_rel", "capillary ridges / V"), ("grey_p50_rel", "median grey / V"), ("density", "vessel density (fixed rule)")]
    x = [5, 6, 7, 8]
    for col, design in enumerate(("mesh", "units", "growth")):
        for row, (key, label) in enumerate(rows):
            ax = axes[row, col]
            real = data["real"][key]
            band(ax, 4.7, 8.45, real["q25"], real["median"], real["q75"], "real pictures (ROSE-1): quartiles and median")
            for name, prefix, colour, marker, hollow, text in (
                (f"physics/{design}", "sat+", BLUE, "o", False, "thin volume, no speeds (every lumen saturated)"),
                (f"physics/{design}", "", BLUE, "o", True, "thin volume, speeds of the network"),
                (f"export/{design}", "", ORANGE, "s", False, "export (does not read speeds)"),
            ):
                table = data["rendered"].get(name, {})
                y = np.array([table.get(f"{prefix}d{d}", {}).get(key, np.nan) for d in x], dtype=float)
                face = "white" if hollow else colour
                edge = colour if hollow else "white"
                ax.plot(x, y, linestyle="none" if hollow else "-", color=colour, linewidth=2.0, marker=marker, markersize=7, markerfacecolor=face, markeredgecolor=edge, markeredgewidth=1.8, label=text, solid_capstyle="round")
                asis = table.get("sat" if prefix else "asis", {}).get(key)
                if asis is not None and np.isfinite(asis):
                    ax.plot([8.33], [asis], marker=">", color=colour, markersize=8, markerfacecolor=face, markeredgecolor=edge if hollow else "white", markeredgewidth=1.6, linestyle="none", clip_on=False)
            if row == 0:
                ax.set_title(f"network of design '{design}'", loc="left", fontsize=9.5, color=INK)
            if col == 0:
                ax.set_ylabel(label)
            ax.set_xlim(4.7, 8.45)
            ax.set_xticks(x)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", ncol=2, fontsize=8, bbox_to_anchor=(0.005, 0.965), handlelength=3.6)
    fig.supxlabel("every capillary this wide (um); triangles at the right edge: lumens as built (6.5, 6.1, 6.8 um)", fontsize=9, color=INK2)
    fig.suptitle("AngioVue 3 mm superficial: what the capillary lumen does in each prototype, against real pictures", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.01, 1, 0.91))
    fig.savefig(SHEETS / "chart_lumen_series.png")
    plt.close(fig)


def flow() -> None:
    bench = {p: json.loads((WORK / f"bench_{p}.json").read_text()) for p in ("physics", "export") if (WORK / f"bench_{p}.json").exists()}
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 4.3), sharey=True)
    for ax, preset in zip(axes, ("angiovue_3mm", "triton_3mm", "plex_3mm")):
        for proto, colour, marker in (("physics", BLUE, "o"), ("export", ORANGE, "s")):
            if proto not in bench or "flow" not in bench[proto]:
                continue
            f = bench[proto]["flow"]
            speeds = f["speeds_mm_s"][1:]
            x = [max(s, 0.004) for s in speeds]
            for label, style in (("nominal", "-"),) + ((("with its alternative flow response switched on (alpha0 2 per ms at 1.3 mm/s)", "--"),) if proto == "export" else ()):
                if label not in f:
                    continue
                y = f[label][f"{preset}_lumen_6um"]["brightness_relative_to_no_speed"][1:]
                name = ("thin-volume" if proto == "physics" else "export") + (", nominal" if label == "nominal" else ", flow response switched on")
                series(ax, x, y, colour, name, style=style, marker=marker)
        ax.set_xscale("log")
        ax.set_xticks([0.004, 0.01, 0.03, 0.1, 0.3, 1, 3], ["0", "0.01", "0.03", "0.1", "0.3", "1", "3"])
        ax.set_title(preset, loc="left", fontsize=9.5, color=INK)
        ax.axvspan(0.31, 3.48, color="#f2f2f2", linewidth=0, zorder=0)
        ax.set_xlabel("speed of the blood (mm/s); shaded: measured in human capillaries")
        ax.set_ylim(-0.03, 1.08)
    axes[0].set_ylabel("brightness / brightness without a speed")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", ncol=3, fontsize=8, bbox_to_anchor=(0.005, 0.93), handlelength=3.6)
    fig.suptitle("Flow response: a capillary of 6 um at several speeds (noise-free phantom)", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.savefig(SHEETS / "chart_flow_response.png")
    plt.close(fig)


if __name__ == "__main__":
    SHEETS.mkdir(parents=True, exist_ok=True)
    todo = sys.argv[1:] or ["quantiles", "lumen", "series", "flow"]
    for name in todo:
        {"quantiles": quantiles, "lumen": lumen, "series": lumen_series, "flow": flow}[name]()
        print("chart", name, "written")
