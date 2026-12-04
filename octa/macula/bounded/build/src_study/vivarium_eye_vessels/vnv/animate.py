"""Render an animated GIF of the vessel formation process.

Usage::

    vnv_growth_gif                         # the default model
    vnv_growth_gif MODEL_SPEC -o growth.gif --seed 11 --steps-per-frame 2

Runs the model specification headless and draws one frame every few time steps. By
default the GIF overwrites ``docs/vnv/growth.gif`` in place, so committing it makes the
before/after of a model change visible as an image diff in the pull request.

A frame shows the vessel nodes as they are at that day of development: arteries red and
veins blue at their true calibers, the tissue that the plexus front has not reached yet
as grey dots, the rim of the optic disc, a cross on the fovea and, for orientation, the
field of view of a fundus photograph. The run ends when development is complete.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import click
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from PIL import Image

from vivarium_eye_vessels.retina import ARTERY, network
from vivarium_eye_vessels.vnv import observation, simulation

ARTERY_COLOR = "#e34948"
VEIN_COLOR = "#2a78d6"
INK = "#333333"
MUTED = "#767676"
TISSUE_COLOR = "#d9d9d9"  # tissue that the plexus has not reached yet
LANDMARK_COLOR = "#8c8c8c"

FRAME_DPI = 100
DEFAULT_VIEW_MM = 10.0  # half the side of the view: the camera's field with a margin
MIN_LINE_WIDTH = 0.3  # points: the thinnest vessels stay visible at any magnification
# The default model develops in about 230 steps of one day: a frame every 4 days, some
# 60 in all. The vessel geometry is computed for every frame.
STEPS_PER_FRAME = 4


# ----------------------------------------------------------------------------
# frames
# ----------------------------------------------------------------------------
@lru_cache(maxsize=1)
def camera_field() -> tuple[float, float, float]:
    """Centre (x, y) and radius of the field of view of a fundus photograph, in mm in the
    coordinates of the eye (fovea at the origin): the mean over the HRF frames."""
    centres, radii = [], []
    for frame in observation.frames():
        info = observation.frame_info(frame)
        x, y = observation.from_native(info["fov_cx"], info["fov_cy"], frame)
        centres.append((float(x), float(y)))
        radii.append(0.5 * info["fov_diameter"] * observation.MM_PER_NATIVE_PX)
    center_x, center_y = np.mean(centres, axis=0)
    return float(center_x), float(center_y), float(np.mean(radii))


def render_vessel_frame(
    nodes: pd.DataFrame,
    day: float,
    size: int = 640,
    view_mm: float = DEFAULT_VIEW_MM,
    unreached: np.ndarray | None = None,
) -> Image.Image:
    """Draw a node table (mm) as one animation frame of ``size`` x ``size`` pixels.

    The view is a square of ``2 * view_mm`` centred on the field of view of a fundus
    photograph. ``unreached`` are the positions (n, 2) of tissue that no vessel system
    perfuses yet; they are drawn as grey dots.
    """
    center_x, center_y, field_radius = camera_field()
    # half a pixel more, so that rounding cannot make the canvas a pixel smaller
    side = (size + 0.5) / FRAME_DPI
    fig, ax = plt.subplots(figsize=(side, side), dpi=FRAME_DPI)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    points_per_mm = size / (2.0 * view_mm) * 72.0 / FRAME_DPI

    if unreached is not None and len(unreached):
        ax.scatter(
            unreached[:, 0],
            unreached[:, 1],
            s=(0.1 * points_per_mm) ** 2,
            color=TISSUE_COLOR,
            linewidths=0,
            zorder=1,
        )
    ax.add_patch(
        matplotlib.patches.Circle(
            (center_x, center_y),
            field_radius,
            fill=False,
            color=LANDMARK_COLOR,
            linewidth=0.8,
            linestyle=(0, (4, 4)),
            zorder=2,
        )
    )
    anatomy = nodes.attrs.get("anat")
    if anatomy:
        ax.add_patch(
            matplotlib.patches.Circle(
                tuple(anatomy["disc"]),
                anatomy["disc_radius"],
                fill=False,
                color=LANDMARK_COLOR,
                linewidth=0.8,
                zorder=2,
            )
        )
        ax.plot(*anatomy["fovea"], marker="+", color=LANDMARK_COLOR, markersize=7, zorder=2)

    table = network.segments(nodes)
    if len(table):
        table = table.sort_values("radius", kind="stable")  # the trunks on top
        ends = table[["x0", "y0", "x1", "y1"]].to_numpy().reshape(-1, 2, 2)
        colors = np.where(table["vtype"].to_numpy() == ARTERY, ARTERY_COLOR, VEIN_COLOR)
        widths = np.maximum(2.0 * table["radius"].to_numpy() * points_per_mm, MIN_LINE_WIDTH)
        ax.add_collection(
            LineCollection(ends, colors=colors, linewidths=widths, capstyle="round", zorder=3)
        )

    ax.set_xlim(center_x - view_mm, center_x + view_mm)
    ax.set_ylim(center_y - view_mm, center_y + view_mm)
    ax.set_aspect("equal")
    ax.axis("off")
    size_of_network = (
        f"{len(table)} vessel segments · {table['length'].sum():.0f} mm of vessels"
    )
    captions = (
        (0.02, 0.98, f"day {day:.0f}", INK, 11),
        (0.98, 0.98, "arteries", ARTERY_COLOR, 9),
        (0.98, 0.945, "veins", VEIN_COLOR, 9),
        (0.02, 0.02, size_of_network, MUTED, 9),
        (0.98, 0.02, "dashed: the field of a fundus photograph", MUTED, 9),
    )
    for x, y, caption, color, font_size in captions:
        ax.text(
            x,
            y,
            caption,
            transform=ax.transAxes,
            va="top" if y > 0.5 else "bottom",
            ha="left" if x < 0.5 else "right",
            color=color,
            fontsize=font_size,
            zorder=4,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 1.5},
        )
    fig.canvas.draw()
    frame = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    plt.close(fig)
    return frame


def growth_frames(
    spec_path: str | Path,
    seed: int | None = None,
    steps_per_frame: int = STEPS_PER_FRAME,
    max_steps: int | None = None,
    size: int = 640,
    view_mm: float = DEFAULT_VIEW_MM,
) -> list[Image.Image]:
    """Frames of a model specification: the eye before the first step, then every
    ``steps_per_frame`` steps and when development is complete (or ``max_steps`` are
    taken)."""
    # the vessels of a frame are computed when the frame asks for them, and at no other step
    sim = simulation.build_vasculature_simulation(
        spec_path, seed=seed, overrides=simulation.FINISHED_EYE_ONLY
    )
    vasculature = simulation.get_vasculature(sim)

    def frame() -> Image.Image:
        # the elements are the arterial channels of all tissue sites, then the venous ones
        elements = vasculature.elements()
        sites = vasculature.n_sites
        perfused = elements["perfused"].to_numpy()
        reached = perfused[:sites] | perfused[sites:]
        position = elements[["x", "y"]].to_numpy()[:sites]
        return render_vessel_frame(
            vasculature.vessel_nodes(),
            vasculature.developmental_day,
            size,
            view_mm,
            position[~reached],
        )

    frames = [frame()]
    steps = 0
    while not vasculature.development_complete and (max_steps is None or steps < max_steps):
        sim.step()
        steps += 1
        finished = vasculature.development_complete or steps == max_steps
        if steps % steps_per_frame == 0 or finished:
            frames.append(frame())
    return frames


# ----------------------------------------------------------------------------
# the file and the command line
# ----------------------------------------------------------------------------
def write_gif(frames: list[Image.Image], path: str | Path, fps: int = 12) -> None:
    """Write frames as a looping GIF that holds its last frame for two seconds."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Quantize for a small file; hold the final frame for a beat
    quantized = [f.quantize(colors=64, dither=Image.Dither.NONE) for f in frames]
    durations = [1000 // fps] * len(quantized)
    durations[-1] = 2000
    quantized[0].save(
        path,
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


@click.command()
@click.argument("model_spec", required=False, type=click.Path(exists=True))
@click.option(
    "-o", "--output", default="docs/vnv/growth.gif", show_default=True, type=click.Path()
)
@click.option(
    "--steps",
    default=None,
    type=click.IntRange(min=0),
    help="Simulation steps.  [default: until development is complete]",
)
@click.option(
    "--steps-per-frame",
    default=STEPS_PER_FRAME,
    show_default=True,
    type=click.IntRange(min=1),
    help="Time steps per GIF frame.",
)
@click.option(
    "--fps",
    default=12,
    show_default=True,
    type=click.IntRange(min=1, max=100),
    help="GIF frames per second.",
)
@click.option(
    "--size",
    default=640,
    show_default=True,
    type=click.IntRange(min=64),
    help="Frame size in pixels.",
)
@click.option(
    "--seed",
    default=None,
    type=click.IntRange(min=0),
    help="Random seed of the eye.  [default: that of MODEL_SPEC]",
)
@click.option(
    "--view-mm",
    default=DEFAULT_VIEW_MM,
    show_default=True,
    type=click.FloatRange(min=0.0, min_open=True),
    help="Half the side of the view in mm.",
)
def main(
    model_spec: str | None,
    output: str,
    steps: int | None,
    steps_per_frame: int,
    fps: int,
    size: int,
    seed: int | None,
    view_mm: float,
) -> None:
    """Animate vessel formation for MODEL_SPEC (the default model if left out) as a GIF."""
    if Path(output).suffix.lower() != ".gif":
        raise click.UsageError(
            f"The animation is a GIF: give a name that ends in .gif, not {output}."
        )
    spec_path = Path(model_spec) if model_spec else simulation.DEFAULT_SPEC
    frames = growth_frames(spec_path, seed, steps_per_frame, steps, size, view_mm)
    write_gif(frames, output, fps)
    click.echo(f"Wrote {len(frames)} frames to {output}")


if __name__ == "__main__":
    main()
