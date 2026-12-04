"""Charts of the measured curves (out/summary.json, made by tables.py). No picture of any set is drawn here.

    python charts.py        -> sheets/chart_closed_share.png, chart_closed_share_closing.png,
                               chart_line.png, chart_equal_length.png

One colour per kind of picture in every chart: real blue, chain on lobules orange, chain on sprouts
aqua (validated with the palette checker of the chart guide: all checks pass, the contrast warning is
met by the legend, the labels at the lines and the tables of the report). A second real set of the
same device is the same blue with square markers and a label of its own. Bands: the quartiles of the
real eyes.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent.parent
OUT, SHEETS = HERE / "out", HERE / "sheets"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
CUTS = [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7]
DEVICES = (("triton_3mm", "Topcon Triton"), ("plex_3mm", "Zeiss PLEX Elite"), ("angiovue_3mm", "Optovue AngioVue"))
REAL = {"triton_3mm": "real: OCTAGON", "plex_3mm": "real: AROMA, Good", "angiovue_3mm": "real: ROSE-1, training folders"}
REAL_SHORT = {"triton_3mm": "OCTAGON", "plex_3mm": "AROMA", "angiovue_3mm": "ROSE-1"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": GRID,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "grid.linestyle": "-",
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 11, "axes.titleweight": "regular", "figure.facecolor": "white", "axes.facecolor": "white",
    "legend.frameon": False,
})  # fmt: skip


def series(ax, x, y, colour: str, label: str, marker: str = "o", band=None) -> None:
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if band is not None:
        ax.fill_between(x, band[0], band[1], color=colour, alpha=0.10, linewidth=0)
    ax.plot(x, y, color=colour, linewidth=2, marker=marker, markersize=7, markeredgecolor="white", markeredgewidth=1.5, label=label, solid_capstyle="round", solid_joinstyle="round", clip_on=False, zorder=3)


def title_of(device: str, slab: str) -> str:
    return f"{device}, {slab} slab, ring of 0.5 to 1.4 mm"


def panel_columns(summary: dict, device: str, slab: str) -> list[tuple[str, str, str, str]]:
    """(column of the summary, colour, marker, label) for one panel."""
    out = [(REAL[device], BLUE, "o", f"real ({REAL_SHORT[device]})")]
    if device == "triton_3mm" and slab == "superficial":
        out.append(("real: Cardiff", BLUE, "s", "real (Cardiff)"))
    out += [("rendered: lobules", ORANGE, "o", "chain, lobules"), ("rendered: sprouts", AQUA, "o", "chain, sprouts")]
    return [c for c in out if c[0] in summary.get(title_of(device, slab), {}).get("_curves", {})]


def legend(fig, handles_from) -> None:
    handles, labels = handles_from.get_legend_handles_labels()
    seen, keep = set(), []
    for h, l in zip(handles, labels):
        key = l.split(" (")[0] if l.startswith("real") and "Cardiff" not in l else l
        if key not in seen:
            seen.add(key)
            keep.append((h, "real (set named in each panel)" if key == "real" else l))
    fig.legend([h for h, _ in keep], [l for _, l in keep], loc="upper left", ncol=len(keep), bbox_to_anchor=(0.004, LEGEND_Y[fig.get_figheight() > 9]), handlelength=2.2, columnspacing=1.6, fontsize=10)


LEGEND_Y = {False: 0.905, True: 0.93}  # by the height of the figure (two or three rows of panels)


def header(fig, heading: str, sub: str) -> None:
    tall = fig.get_figheight() > 9
    fig.suptitle(heading, x=0.012, y=0.99 if tall else 0.985, ha="left", fontsize=14)
    fig.text(0.012, 0.962 if tall else 0.945, sub, ha="left", va="top", fontsize=10, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 0.9 if tall else 0.865))


def chart_closed(summary: dict, name: str, curve: str, heading: str, sub: str) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.6), sharex=True, sharey=True)
    for i, slab in enumerate(("superficial", "deep")):
        for j, (device, device_name) in enumerate(DEVICES):
            ax = axes[i, j]
            t = title_of(device, slab)
            ax.axvline(0.4, color=MUTED, linewidth=0.8, zorder=1)
            for column, colour, marker, label in panel_columns(summary, device, slab):
                y = summary[t]["_curves"][column][curve]
                band = summary[t]["_curve_quartiles"][column][curve] if column.startswith("real") and marker == "o" else None
                series(ax, CUTS, y, colour, label, marker, band)
            ax.set_title(f"{device_name}, {slab} (real: {REAL_SHORT[device]})", loc="left")
            ax.set_ylim(0, 1)
            ax.set_xlim(0.18, 0.72)
            ax.set_xticks([0.2, 0.3, 0.4, 0.5, 0.6, 0.7])
            if i == 1:
                ax.set_xlabel("cut, as a share of the white level W (99th percentile)")
            if j == 0:
                ax.set_ylabel("share of the dark ground in closed cells")
            if i == 0 and j == 0:
                ax.annotate("the rater's cut", xy=(0.4, 0.97), xytext=(0.415, 0.97), color=MUTED, fontsize=9, va="top")
            if device == "triton_3mm" and slab == "superficial":
                y = summary[t]["_curves"]["real: Cardiff"][curve]
                ax.annotate("real, Cardiff", xy=(CUTS[5], y[5]), xytext=(CUTS[5] + 0.035, y[5] + 0.10), color=INK, fontsize=9, arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.8})
                y = summary[t]["_curves"][REAL[device]][curve]
                ax.annotate("real, OCTAGON", xy=(CUTS[2], y[2]), xytext=(CUTS[2] - 0.115, y[2] - 0.2), color=INK, fontsize=9, arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.8})
    legend(fig, axes[0, 0])
    header(fig, heading, sub)
    SHEETS.mkdir(exist_ok=True)
    fig.savefig(SHEETS / name, dpi=150)
    plt.close(fig)
    print(SHEETS / name)


def chart_line(summary: dict) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.6), sharex=True, sharey="row")
    rows = (("by_cut_length_mm_per_mm2", "length of line (mm per mm2)", (0, 28)), ("by_cut_ends_per_mm", "free ends per mm of line", (0, 80)))
    for i, (curve, ylabel, ylim) in enumerate(rows):
        for j, (device, device_name) in enumerate(DEVICES):
            ax = axes[i, j]
            t = title_of(device, "superficial")
            ax.axvline(0.4, color=MUTED, linewidth=0.8, zorder=1)
            for column, colour, marker, label in panel_columns(summary, device, "superficial"):
                y = summary[t]["_curves"][column][curve]
                band = summary[t]["_curve_quartiles"][column][curve] if column.startswith("real") and marker == "o" else None
                series(ax, CUTS, y, colour, label, marker, band)
            ax.set_title(f"{device_name}, superficial (real: {REAL_SHORT[device]})", loc="left")
            ax.set_ylim(*ylim)
            ax.set_xlim(0.18, 0.72)
            ax.set_xticks([0.2, 0.3, 0.4, 0.5, 0.6, 0.7])
            if i == 1:
                ax.set_xlabel("cut, as a share of the white level W (99th percentile)")
            if j == 0:
                ax.set_ylabel(ylabel)
            if device == "triton_3mm":
                y = summary[t]["_curves"]["real: Cardiff"][curve]
                ax.annotate("real, Cardiff", xy=(CUTS[6], y[6]), xytext=(CUTS[6] + 0.04, y[6] + (6 if i == 0 else -14)), color=INK, fontsize=9, arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.8})
                y = summary[t]["_curves"][REAL[device]][curve]
                ax.annotate("real, OCTAGON", xy=(CUTS[3], y[3]), xytext=(CUTS[3] - 0.13, y[3] + (-9 if i == 0 else 22)), color=INK, fontsize=9, arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.8})
    legend(fig, axes[0, 0])
    header(fig, "The lines of real pictures are dimmer against the white level than the chain's, and break up at lower cuts", "Centre lines (crests) at or above the cut, superficial slab, ring of 0.5 to 1.4 mm about the fovea, wide vessels left out. Medians; band: quartiles of the real eyes.")
    fig.savefig(SHEETS / "chart_line.png", dpi=150)
    plt.close(fig)
    print(SHEETS / "chart_line.png")


def chart_equal_length(summary: dict) -> None:
    """The cut taken out: each quantity against the length of line that is seen at the cut."""
    fig, axes = plt.subplots(3, 3, figsize=(13.2, 10.6), sharex=True, sharey="row")
    rows = (("by_cut_ends_per_mm", "free ends per mm of line", (0, 80)), ("cc_closed", "share of the dark ground in closed cells", (0, 1)), ("cc_closed_close1", "the same after a 3 x 3 closing", (0, 1)))
    for i, (curve, ylabel, ylim) in enumerate(rows):
        for j, (device, device_name) in enumerate(DEVICES):
            ax = axes[i, j]
            t = title_of(device, "superficial")
            for column, colour, marker, label in panel_columns(summary, device, "superficial"):
                x = summary[t]["_curves"][column]["by_cut_length_mm_per_mm2"]
                y = summary[t]["_curves"][column][curve]
                series(ax, x, y, colour, label, marker)
            ax.set_title(f"{device_name}, superficial (real: {REAL_SHORT[device]})", loc="left")
            ax.set_ylim(*ylim)
            ax.set_xlim(0, 27)
            if i == 2:
                ax.set_xlabel("length of line seen at the cut (mm per mm2)")
            if j == 0:
                ax.set_ylabel(ylabel)
            if device == "triton_3mm" and i == 1:
                x = summary[t]["_curves"]["real: Cardiff"]["by_cut_length_mm_per_mm2"]
                y = summary[t]["_curves"]["real: Cardiff"][curve]
                ax.annotate("real, Cardiff", xy=(x[2], y[2]), xytext=(x[2] - 13.5, y[2] + 0.12), color=INK, fontsize=9, arrowprops={"arrowstyle": "-", "color": MUTED, "linewidth": 0.8})
    legend(fig, axes[0, 0])
    header(fig, "At equal length of line the real lines are as broken as the chain's, and the real ground is less closed", "Each point is one cut (0.2 to 0.7 W, from right to left); the cut itself is taken out by plotting against the length of line it leaves. Medians, superficial slab, ring.")
    fig.savefig(SHEETS / "chart_equal_length.png", dpi=150)
    plt.close(fig)
    print(SHEETS / "chart_equal_length.png")


GREY = "#8a8a8a"


def chart_pairs() -> None:
    """Two acquisitions of the same tissue: what one shows and the other does not (superficial slab)."""
    path = OUT / "pairs_summary.json"
    if not path.exists():
        return
    ps = json.loads(path.read_text())

    def stat(key: str, column: str):
        found = ps.get(key, {}).get(column)
        return found if found and found.get("n") else None

    # (label, key of the summary, column, colour)
    sup = "superficial"
    left = [
        ("real, Triton: 3 mm and 6 mm scan of one eye (OCTAGON)", "pair/a_not_in_b@0.4_in_0.25", f"OCTAGON, Triton 3 and 6 mm, {sup}", BLUE),
        ("real, Triton: two sessions weeks apart (Cardiff)", "pair/a_not_in_b@0.4_in_0.25", f"Cardiff, Triton 3 mm, sessions weeks apart, {sup}", BLUE),
        ("real, PLEX Elite: 3 mm and 6 mm scan a minute apart (AROMA)", "pair/a_not_in_b@0.4_in_0.25", f"AROMA, PLEX Elite 3 and 6 mm, {sup}", BLUE),
        ("chain, Triton: two acquisitions of one tissue", "pair/a_not_in_b@0.4_in_0.25", f"chain, Triton, two seeds, {sup}", ORANGE),
        ("chain, PLEX Elite: two acquisitions", "pair/a_not_in_b@0.4_in_0.25", f"chain, PLEX Elite, two seeds, {sup}", ORANGE),
        ("chain, AngioVue: two acquisitions", "pair/a_not_in_b@0.4_in_0.25", f"chain, AngioVue, two seeds, {sup}", ORANGE),
        ("one real Triton scan against itself at the 6 mm pitch", "twin_point/a_not_in_b@0.4_in_0.25", f"OCTAGON, Triton 3 and 6 mm, {sup}", GREY),
        ("one real PLEX Elite scan against itself at the 6 mm pitch", "twin_point/a_not_in_b@0.4_in_0.25", f"AROMA, PLEX Elite 3 and 6 mm, {sup}", GREY),
        ("one chain Triton picture against itself at the 6 mm pitch", "twin_point/a_not_in_b@0.4_in_0.25", f"chain, Triton, two seeds, {sup}", GREY),
    ]
    right = [
        ("real, Triton: 3 mm and 6 mm scan (OCTAGON)", "local/local/absent", f"OCTAGON, Triton 3 and 6 mm, {sup}", BLUE),
        ("real, Triton: two sessions (Cardiff)", "local/local/absent", f"Cardiff, Triton, weeks apart, {sup}", BLUE),
        ("real, PLEX Elite: 3 mm and 6 mm scan (AROMA)", "local/local/absent", f"AROMA, PLEX Elite 3 and 6 mm, {sup}", BLUE),
        ("chain, Triton: two acquisitions", "local/local/absent", f"chain, Triton, two seeds, {sup}", ORANGE),
        ("chain, PLEX Elite: two acquisitions", "local/local/absent", f"chain, PLEX Elite, two seeds, {sup}", ORANGE),
        ("one real Triton scan against itself at the 6 mm pitch", "local/local_twin/absent", f"OCTAGON, Triton 3 and 6 mm, {sup}", GREY),
    ]
    panels = [(left, "Length of line seen at 0.4 W in one acquisition that the other does not show at 0.25 W", (0, 0.9)), (right, "Stretches of 60 um and more absent from the other acquisition, registration taken out", (0, 0.3))]
    panels = [(rows, title, lim) for rows, title, lim in panels if any(stat(k, c) for _, k, c, _ in rows)]
    fig, axes = plt.subplots(len(panels), 1, figsize=(11.5, 2.2 + 2.6 * len(panels) + (1.2 if len(panels) > 1 else 0)), squeeze=False, gridspec_kw={"height_ratios": [len([1 for _, k, c, _ in rows if stat(k, c)]) + 1 for rows, _, _ in panels]})
    for ax, (rows, title, lim) in zip(axes[:, 0], panels):
        rows = [(label, stat(k, c), colour) for label, k, c, colour in rows if stat(k, c)]
        ys = np.arange(len(rows))[::-1]
        for y, (label, st, colour) in zip(ys, rows):
            ax.barh(y, st["median"], height=0.4, color=colour, zorder=3)
            ax.plot([st["q25"], st["q75"]], [y, y], color=INK, linewidth=1.2, zorder=4, solid_capstyle="butt")
            ax.text(max(st["median"], st["q75"]) + 0.012 * lim[1] / 0.9, y, f"{st['median']:.2f}", va="center", ha="left", fontsize=10, color=INK)
        ax.set_yticks(ys)
        ax.set_yticklabels([r[0] for r in rows], color=INK)
        ax.set_xlim(*lim)
        ax.set_ylim(-0.7, len(rows) - 0.3)
        ax.grid(axis="y", visible=False)
        ax.set_title(title, loc="left")
        ax.tick_params(axis="y", length=0)
        if lim[1] > 0.5:
            other = stat("pair/a_not_in_b_chance@0.4_in_0.25", f"OCTAGON, Triton 3 and 6 mm, {sup}")
            if other:
                ax.axvline(other["median"], color=MUTED, linewidth=0.8, zorder=1)
                ax.text(other["median"] - 0.008, len(rows) - 0.55, "another piece of tissue", ha="right", va="center", fontsize=9, color=MUTED)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, ORANGE, GREY)]
    fig.legend(handles, ["real: two acquisitions of one eye", "chain: two acquisitions of one simulated tissue", "one acquisition against itself sampled coarser"], loc="upper left", bbox_to_anchor=(0.004, 1 - 0.62 / fig.get_figheight()), ncol=3, fontsize=10, handlelength=1.2, columnspacing=1.6)
    fig.suptitle("What one acquisition shows and another of the same tissue does not", x=0.012, y=1 - 0.12 / fig.get_figheight(), ha="left", fontsize=14)
    fig.text(0.012, 1 - 0.42 / fig.get_figheight(), "Superficial slab, ring of 0.5 to 1.4 mm. Bars: median over eyes; black line: quartiles. A line is matched within 15 um across, 0.75 px along and 30 degrees.", ha="left", va="top", fontsize=10, color=MUTED)
    fig.tight_layout(rect=(0, 0, 1, 1 - 1.0 / fig.get_figheight()))
    fig.savefig(SHEETS / "chart_pairs.png", dpi=150)
    plt.close(fig)
    print(SHEETS / "chart_pairs.png")


def main() -> None:
    summary = json.loads((OUT / "summary.json").read_text())
    sub = "Dark ground = pixels below the cut; closed = in 4-connected dark cells of 265 to 66,000 um2 that do not touch the frame. Native grid, whole picture. Medians; band: quartiles of the real eyes."
    chart_closed(summary, "chart_closed_share.png", "cc_closed", "Whether the ground is closed depends on the cut: real pictures close near 0.25 W, the chain's near 0.4 W", sub)
    chart_closed(summary, "chart_closed_share_closing.png", "cc_closed_close1", "A 3 x 3 closing of the bright phase moves every curve to higher cuts; the difference at the rater's cut stays", sub)
    chart_line(summary)
    chart_equal_length(summary)
    chart_pairs()


if __name__ == "__main__":
    main()
