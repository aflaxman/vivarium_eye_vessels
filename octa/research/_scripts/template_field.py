"""Point 4: the template of directions of the growth engine.

plexus._direction_field(a, b, length, anat, p) returns, for plexus edges from a to b, the
factor on their hydraulic resistance. The logarithm of that factor is a second harmonic
of the direction of the edge: log f = -A cos(2 (phi - phi*)), with the preferred axis
phi* (along which a channel conducts best) and the strength A at every place. This
script reads A and phi* off the engine's own function with two probe edges per place,
checks the reading against edges in other directions, and draws the field.

Usage: template_field.py [SEED]; writes figures/code_template_quiver.png and
cache/template_<seed>.json
"""

from __future__ import annotations

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN, plexus

PROBE = 1e-4  # mm: length of a probe edge


def template(points: np.ndarray, anat: dict, p: dict) -> tuple[np.ndarray, np.ndarray]:
    """Strength A (logarithm of resistance) and preferred axis phi* (radians, modulo pi)
    of the template at ``points``, read off plexus._direction_field."""

    def log_factor(angle: float) -> np.ndarray:
        step = 0.5 * PROBE * np.array([np.cos(angle), np.sin(angle)])
        return np.log(
            plexus._direction_field(
                points - step, points + step, np.full(len(points), PROBE), anat, p
            )
        )

    l0, l45 = log_factor(0.0), log_factor(np.pi / 4)
    strength = np.hypot(l0, l45)
    axis = 0.5 * np.arctan2(-l45, -l0)
    return strength, axis


def main() -> None:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2001
    state, nodes = c.load(seed)
    anat, p = state["anat"], state["params"]
    disc, disc_radius = np.asarray(anat["disc"]), float(anat["disc_radius"])

    # --- check: the two-probe reading predicts the factor of edges in any direction ----
    rng = np.random.default_rng(0)
    pts = np.column_stack([rng.uniform(-9, 12, 4000), rng.uniform(-8, 8, 4000)])
    strength, axis = template(pts, anat, p)
    worst = 0.0
    for angle in np.radians([20.0, 77.0, 133.0, 171.0]):
        step = 0.5 * PROBE * np.array([np.cos(angle), np.sin(angle)])
        actual = np.log(
            plexus._direction_field(pts - step, pts + step, np.full(len(pts), PROBE), anat, p)
        )
        predicted = -strength * np.cos(2 * (angle - axis))
        worst = max(worst, float(np.abs(actual - predicted).max()))
    print(f"largest error of the second-harmonic reading: {worst:.2e}")

    # --- where the template holds, per field ---------------------------------------------
    record: dict = {"seed": seed, "second_harmonic_max_error": worst, "fields": {}}
    record["gains"] = {k: p[k] for k in ("fibre_gain", "collar_gain", "foveal_gain")}
    record["reach"] = {
        "fibre_sector_deg": list(p["fibre_sector"]),
        "fibre_onset_mm": plexus.FIBRE_ONSET,
        "collar_reach_mm": list(p["collar_reach"]),
        "foveal_reach_mm": list(p["foveal_reach"]),
    }
    for name, field in c.fields(anat).items():
        grid, _ = c.grid(field, 0.05)
        s, ax = template(grid, anat, p)
        # angle between the preferred axis and the radius from the disc / from the fovea
        to_disc = np.arctan2(grid[:, 1] - disc[1], grid[:, 0] - disc[0])
        to_fovea = np.arctan2(grid[:, 1], grid[:, 0])
        off_disc = np.degrees(np.abs((ax - to_disc + np.pi / 2) % np.pi - np.pi / 2))
        off_fovea = np.degrees(np.abs((ax - to_fovea + np.pi / 2) % np.pi - np.pi / 2))
        on = s > 0.02
        record["fields"][name] = {
            "share_with_template": float(on.mean()),
            "share_strength_above_0p1": float((s > 0.1).mean()),
            "mean_strength": float(s.mean()),
            "max_strength": float(s.max()),
            "share_radial_from_disc_within_10deg": float((on & (off_disc < 10)).mean()),
            "share_radial_from_fovea_within_10deg": float((on & (off_fovea < 10)).mean()),
        }
        print(name, record["fields"][name])
    with open(c.CACHE / f"template_{seed}.json", "w") as f:
        json.dump(record, f, indent=1)

    # --- figure ---------------------------------------------------------------------------
    cmap = LinearSegmentedColormap.from_list("blue_ramp", c.SEQUENTIAL_BLUE[2:])
    a = c.node_arrays(nodes)
    seg = np.flatnonzero((a["parent"] >= 0) & (a["diameter_um"] >= 30.0))
    vessel_lines = np.stack([a["xy"][a["parent"][seg]], a["xy"][seg]], axis=1)
    theta = np.linspace(0, 2 * np.pi, 361)
    unit = np.column_stack([np.cos(theta), np.sin(theta)])
    faz = c.faz_radius_towards(unit, anat)[:, None] * unit

    fig, axes = plt.subplots(1, 2, figsize=(16.5, 6.6), gridspec_kw={"width_ratios": [1.0, 1.0]})
    views = (
        ("Whole imaged region", (-11.5, 12.5), (-9.0, 9.0), 0.5, 0.40),
        ("Disc and fovea", (-3.2, 8.2), (-4.3, 4.3), 0.25, 0.21),
    )
    vmax = 0.5
    for axis_, (title, xlim, ylim, spacing, dash) in zip(axes, views):
        gx, gy = np.meshgrid(
            np.arange(xlim[0] + spacing / 2, xlim[1], spacing),
            np.arange(ylim[0] + spacing / 2, ylim[1], spacing),
        )
        grid = np.column_stack([gx.ravel(), gy.ravel()])
        inside = (grid[:, 0] / p["fine_axes"][0]) ** 2 + (grid[:, 1] / p["fine_axes"][1]) ** 2 <= 1
        grid = grid[inside]
        s, ax_angle = template(grid, anat, p)
        axis_.add_collection(
            LineCollection(vessel_lines, colors="#d6d6d6", linewidths=0.7, zorder=1)
        )
        none = s <= 0.02
        axis_.scatter(
            grid[none, 0], grid[none, 1], s=2.2, color="#b9b9b9", linewidths=0, zorder=2
        )
        d = 0.5 * dash * np.column_stack([np.cos(ax_angle), np.sin(ax_angle)])
        # the length of a dash grows a little with the strength, so weak places recede
        scale = (0.55 + 0.45 * np.clip(s / vmax, 0, 1))[:, None]
        lines = np.stack([grid - d * scale, grid + d * scale], axis=1)[~none]
        collection = LineCollection(
            lines, array=s[~none], cmap=cmap, clim=(0, vmax), linewidths=1.6, zorder=3
        )
        collection.set_capstyle("round")
        axis_.add_collection(collection)
        axis_.add_patch(
            plt.Circle(disc, disc_radius, fill=False, color=c.INK, linewidth=1.1, zorder=4)
        )
        axis_.plot(faz[:, 0], faz[:, 1], color=c.INK, linewidth=1.0, zorder=4)
        axis_.plot([0], [0], marker="+", color=c.INK, markersize=7, zorder=5)
        ellipse_t = np.linspace(0, 2 * np.pi, 400)
        axis_.plot(
            p["fine_axes"][0] * np.cos(ellipse_t),
            p["fine_axes"][1] * np.sin(ellipse_t),
            color=c.AXIS,
            linewidth=0.8,
            zorder=1,
        )
        axis_.set_xlim(*xlim)
        axis_.set_ylim(*ylim)
        axis_.set_aspect("equal")
        axis_.set_title(title, loc="left", fontsize=11, color=c.INK)
        axis_.set_xlabel("x, mm (nasal to the right)", color=c.INK_2, fontsize=9)
        axis_.set_ylabel("y, mm (superior up)", color=c.INK_2, fontsize=9)
        axis_.tick_params(colors=c.INK_2, labelsize=8, length=3)
        for spine in axis_.spines.values():
            spine.set_color(c.AXIS)
    axes[0].annotate(
        "nasal sector: radial from the disc\n(fibre_gain 0.22, no outer limit)",
        xy=(9.3, 0.3), xytext=(6.3, -7.6), fontsize=8.5, color=c.INK,
        arrowprops=dict(arrowstyle="-", color=c.INK_2, linewidth=0.7),
    )
    axes[0].annotate(
        "no template (dots)", xy=(-6.25, 4.25), xytext=(-11.2, 7.9), fontsize=8.5, color=c.INK,
        arrowprops=dict(arrowstyle="-", color=c.INK_2, linewidth=0.7),
    )
    axes[1].annotate(
        "collar: radial from the disc,\nto 1.4 mm outside the rim\n(collar_gain 0.35)",
        xy=(disc[0] - 1.25, disc[1] + 1.25), xytext=(0.9, 3.15), fontsize=8.5, color=c.INK,
        arrowprops=dict(arrowstyle="-", color=c.INK_2, linewidth=0.7),
    )
    axes[1].annotate(
        "round the fovea: radial from it,\nfull to 1.5 mm, gone at 2.4 mm\n(foveal_gain 0.45)",
        xy=(-1.1, -1.1), xytext=(-3.0, -4.1), fontsize=8.5, color=c.INK,
        arrowprops=dict(arrowstyle="-", color=c.INK_2, linewidth=0.7),
    )
    bar = fig.colorbar(collection, ax=axes, fraction=0.025, pad=0.015)
    bar.set_label(
        "strength A: an edge along the dash conducts exp(A) better,\nan edge across it exp(A) worse than an edge at 45 degrees",
        fontsize=8.5, color=c.INK_2,
    )
    bar.ax.tick_params(colors=c.INK_2, labelsize=8)
    bar.outline.set_edgecolor(c.AXIS)
    fig.suptitle(
        f"The template of directions of the growth engine (plexus._direction_field), eye of seed {seed}: "
        "preferred axis of a plexus channel\n"
        "Dashes: axis and strength. Grey lines: drawn vessels of 30 um and more. "
        "Black: rim of the disc, planned avascular zone, fovea (+). Grey ellipse: finely meshed region.",
        x=0.01, ha="left", fontsize=10.5, color=c.INK,
    )
    out = c.FIGURES / "code_template_quiver.png"
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main()
