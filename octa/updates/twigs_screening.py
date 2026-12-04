"""Chart of the thin-twigs screening (numbers from octa/twigs/log.md, entry 11:58)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
SOURCES = [
    "drawn vessel, lumen 20 µm and more",
    "drawn vessel, 15 to 20 µm",
    "twig under 15 µm",
    "capillary bed",
]
RULES = [
    "as specified",
    "taper the twigs under 15 µm",
    "wavier course and earlier dive,\nvessels under 20 µm",
    "taper, wavier course and earlier dive,\nvessels under 20 µm",
]
STAND_OUT = [(8.4, 3.6, 1.9, 1.8), (8.8, 4.1, 1.2, 2.2), (8.0, 3.5, 2.9, 2.2), (8.8, 1.8, 1.5, 2.2)]
SPOKES = [(3.5, 1.6, 1.1, 0.4), (3.6, 1.5, 0.8, 0.4), (3.2, 0.8, 1.0, 0.6), (3.5, 0.5, 0.6, 0.6)]
STAND_OUT_TOTAL = [15.6, 16.4, 16.6, 14.2]
SPOKES_TOTAL = [6.6, 6.2, 5.6, 5.2]
REAL = {"stand": 10.2, "spokes": 2.45}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5})
fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200, sharey=True)
fig.patch.set_facecolor("white")
panels = [
    (axes[0], STAND_OUT, STAND_OUT_TOTAL, REAL["stand"], "Vessels that stand out from the bed", 19.5),
    (axes[1], SPOKES, SPOKES_TOTAL, REAL["spokes"], "Straight vessels aimed at the fovea (spokes)", 8.2),
]
ypos = list(range(len(RULES), 0, -1))
for ax, rows, totals, real, title, xmax in panels:
    ax.set_facecolor("white")
    for y, row, total in zip(ypos, rows, totals):
        left = 0.0
        for value, color in zip(row, COLORS):
            ax.barh(y, value, left=left, height=0.52, color=color, edgecolor="white", linewidth=2)
            left += value
        ax.text(left + xmax * 0.012, y, f"{total:.1f}", va="center", ha="left", color=INK, fontsize=10.5)
    ax.barh(0, real, height=0.52, color="#9a9a9a", edgecolor="white", linewidth=2)
    ax.text(real + xmax * 0.012, 0, f"{real:g}", va="center", ha="left", color=INK, fontsize=10.5)
    ax.axvline(real, color=MUTED, linewidth=1, linestyle=(0, (3, 3)), zorder=0)
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, len(RULES) + 0.6)
    ax.set_title(title, loc="left", color=INK, fontsize=11.5, fontweight="bold", pad=8)
    ax.set_xlabel("per circle about the fovea (mean of circles of 0.6 to 1.2 mm)", color=MUTED)
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="x", colors=MUTED, length=0)
    ax.tick_params(axis="y", length=0)
axes[0].set_yticks(ypos + [0])
axes[0].set_yticklabels(RULES + ["real pictures (Topcon Triton)"], color=INK)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COLORS]
fig.legend(
    handles, SOURCES, loc="lower center", ncol=4, frameon=False, fontsize=10, labelcolor=INK,
    bbox_to_anchor=(0.5, 0.0), title="Where the counted vessel lies in the simulated network", title_fontsize=10,
)
fig.suptitle(
    "No rule for the thin twigs brings the picture to the real counts: vessels of 20 µm and more, which no rule touches, are over half",
    x=0.012, y=0.985, ha="left", color=INK, fontsize=12, fontweight="bold",
)
fig.text(
    0.012, 0.915,
    "Rendered superficial slabs of one capillary design (lobules), two eyes, Triton preset, 3 mm. Screening by one agent, not yet verified; "
    "differences under 1.5 are nothing.",
    ha="left", color=MUTED, fontsize=9.5,
)
fig.subplots_adjust(left=0.235, right=0.985, top=0.82, bottom=0.25, wspace=0.08)
fig.savefig(__file__.replace(".py", ".png"), facecolor="white")
