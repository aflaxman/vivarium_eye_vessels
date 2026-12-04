"""The sheet of the straight-channel tests: python -I channel_sheet.py CHANNELS.json OUT.png"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import channels as ch
import instrument as oi

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, SOFT, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": SOFT, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlecolor": INK})


def style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, loc="left", pad=8)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def points(ax, x, y, colour, label, line=True, **kw):
    ax.plot(x, y, color=colour, linewidth=2 if line else 0, marker="o", markersize=7, markeredgecolor="white", markeredgewidth=1.5, label=label, **kw)


def main() -> None:
    data = json.loads(Path(sys.argv[1]).read_text())
    fig, axes = plt.subplots(2, 3, figsize=(16.5, 10.2))
    fig.suptitle("Straight channels of known lumen: the instrument against published measurements", x=0.012, ha="left", fontsize=14, fontweight="bold", color=INK)

    # (a) the picture
    preset = oi.PRESETS["angiovue_3mm"]
    lumens = data["mo_2016"]["angiovue_3mm"]["lumen_um"]
    nodes, segments, meta, offsets, t, normal = ch.channel_network(lumens, 260.0, 25.0, preset.field_mm)
    shot = oi.render(oi.Scene(nodes, segments, meta, preset), seed=1, strengths={"motion": 0.0}, slabs=("superficial",))
    ax = axes[0, 0]
    ax.imshow(shot.images["superficial"], cmap="gray", vmin=0, vmax=255, interpolation="nearest", extent=(-1.5, 1.5, -1.5, 1.5))
    ax.set_title("a  Rendered test field, AngioVue 3 mm preset, noise on", loc="left", pad=8)
    ax.set_xlabel("mm")
    ax.set_ylabel("mm")
    for offset, lumen in zip(offsets, lumens):
        x, y = offset * normal[0] + 1.18 * t[0], offset * normal[1] + 1.18 * t[1]
        ax.text(x, y, f"{lumen:g}", color="white", fontsize=8, ha="center", va="center", bbox=dict(facecolor="black", edgecolor="none", pad=1.2, alpha=0.75))
    ax.text(-1.44, -1.42, "lumen in um on each channel", color="white", fontsize=8, bbox=dict(facecolor="black", edgecolor="none", pad=1.5, alpha=0.75))

    # (b) cross-sections without noise
    ax = axes[0, 1]
    profiles = data["mo_2016"]["angiovue_3mm"]["clean_profiles_25deg_from_minus50um"]
    shown = ["5.0", "10.0", "20.0", "38.7"]
    shades = ["#9cc4f2", "#5b9fe8", "#257de0", "#0d4f9e"]
    x = np.arange(-50, 51)
    for key, shade in zip(shown, shades):
        y = np.array(profiles[key])
        ax.plot(x, y, color=shade, linewidth=2, label=f"lumen {float(key):g} um")
    style(ax, "b  Cross-sections without noise (AngioVue preset)", "distance from the centre line (um)", "signal (plateau of a wide vessel = 1)")
    ax.set_ylim(0, 1.15)
    ax.legend(frameon=False, loc="upper left", labelcolor=INK)

    # (c) widening
    ax = axes[0, 2]
    mo = data["mo_2016"]["angiovue_3mm"]
    ax.axhspan(5.7 - 3.2, 5.7 + 3.2, color=ORANGE, alpha=0.14, linewidth=0)
    ax.axhline(5.7, color=ORANGE, linewidth=2, label="Mo 2016: +5.7 um (SD 3.2), 3.6 to 38.7 um")
    points(ax, lumens, mo["widening_clean_um"], BLUE, "model, no noise (mean over 1.5 mm)")
    mean = [np.nan if v is None else v for v in mo["widening_segments_mean_um"]]
    sd = [0 if v is None else v for v in mo["widening_segments_sd_um"]]
    ax.errorbar(lumens, mean, yerr=sd, color=AQUA, linewidth=0, elinewidth=1.5, capsize=3, marker="s", markersize=7, markeredgecolor="white", markeredgewidth=1.5, label="model, pieces of 100 um with noise (mean, SD)")
    style(ax, "c  Width between steepest points minus lumen", "lumen (um)", "widening (um), AngioVue preset")
    ax.set_ylim(0, 16)
    ax.legend(frameon=False, loc="upper right", labelcolor=INK)

    # (d) plateau against channel width
    ax = axes[1, 0]
    su = data["su_2016_angiovue"]
    points(ax, su["width_um"], su["published_ratio_to_64"], ORANGE, "Su 2016, chip, steps of 11.5 um")
    points(ax, su["width_um"], su["chip"]["ratio_to_64"], BLUE, "model without the blur of the eye (a chip)")
    points(ax, su["width_um"], su["with_blur_of_the_eye"]["ratio_to_64"], AQUA, "model with the blur fitted to pictures of eyes")
    style(ax, "d  Brightness against channel width (AngioVue preset)", "channel width (um)", "mean above half maximum / that of 64 um")
    ax.set_ylim(0.3, 1.05)
    ax.legend(frameon=False, loc="lower right", labelcolor=INK)

    # (e) background against signal strength
    ax = axes[1, 1]
    bg = data["background_angiovue"]
    s = bg["gao_2016"]["S"]
    points(ax, s, np.array(bg["gao_2016"]["mean"]) / bg["gao_2016"]["plateau_su_2016"], ORANGE, "Gao 2016 (decorrelation / plateau 0.37 of Su 2016)")
    points(ax, s, [r["mean"] for r in bg["superficial"]], BLUE, "model, superficial slab (centre of the pit)")
    points(ax, s, [r["mean"] for r in bg["all"]], AQUA, "model, all beds (centre of the pit)")
    style(ax, "e  Background of an empty slab against signal strength", "signal strength index S of the scan", "mean (plateau of a wide vessel = 1)")
    ax.set_ylim(0, None)
    ax.legend(frameon=False, loc="upper left", labelcolor=INK)

    # (f) Yao: threshold widths
    ax = axes[1, 2]
    groups = ["channels\n10 um\n< 45 um", "channels\n10 um\n>= 45 um", "channels\n18 um\n< 45 um", "channels\n18 um\n>= 45 um", "stand-in eye\n10 um\n< 45 um"]
    published = [4.7, 4.6, 6.1, 2.7, 4.7]
    model = [data["yao_2021_plex_10um"]["below_45_um"], data["yao_2021_plex_10um"]["from_45_um"], data["yao_2021_plex_18um"]["below_45_um"], data["yao_2021_plex_18um"]["from_45_um"], data["yao_2021_plex_in_an_eye"]["below_45_um"]]
    position = np.arange(5)
    ax.bar(position - 0.17, published, width=0.3, color=ORANGE, label="Yao 2021 (PLEX Elite against adaptive optics)")
    ax.bar(position + 0.17, model, width=0.3, color=BLUE, label="model, PLEX preset")
    for p, v in zip(position - 0.17, published):
        ax.text(p, v + 0.15, f"{v:.1f}", ha="center", color=INK, fontsize=9)
    for p, v in zip(position + 0.17, model):
        ax.text(p, v + 0.15, f"{v:.1f}", ha="center", color=INK, fontsize=9)
    ax.set_xticks(position)
    ax.set_xticklabels(groups)
    style(ax, "f  Width after Otsu's threshold minus lumen", "test field; sampling; lumen", "widening (um), PLEX preset")
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, max(published + model) + 4.5)
    ax.legend(frameon=False, loc="upper right", labelcolor=INK)

    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fig.savefig(sys.argv[2], dpi=110, facecolor="white")
    print(sys.argv[2])


if __name__ == "__main__":
    main()
