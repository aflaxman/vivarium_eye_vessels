"""Contact sheet: simulated eyes of several seeds above expert masks of real eyes.

One healthy retina looks much like another, so a realistic model must produce a usable
network on *every* seed. The sheet shows what several seeds look like next to real eyes,
in the same style::

    vnv_contact_sheet                                  # the default model
    vnv_contact_sheet MODEL_SPEC --seeds 11,202,909,4242 --frames 03_h,06_h,09_h,14_h

Every seed is grown to completion and drawn through the observation model
(:mod:`~vivarium_eye_vessels.vnv.observation`) in the frame of one real photograph:
placed, mirrored and cut to the field of view as that eye is, and drawn as its expert
labelled it. Below each simulated eye is the expert mask of that same photograph.
``contact_sheet.png`` shows the vessels in black, ``contact_sheet_av.png`` the same eyes
with arteries red and veins blue above the expert artery/vein labels, and
``contact_sheet.json`` records what was drawn. The coloured sheet shows what the model
grew: every vessel of a simulated eye has the colour of its true kind, and green is
only where an artery lies on a vein. In the expert labels below, green is what the
experts left unassigned; a simulated eye coloured that way, as the blind panel shows
it, is ``observation.label_display``. The pictures are laid into the sheets pixel for
pixel: at this scale the thinnest vessels are one pixel wide and would not survive
resampling. Without the HRF masks (not cached, no network) the sheets show the
simulated eyes alone.
"""

from __future__ import annotations

import json
import textwrap
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import click
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from vivarium_eye_vessels.retina import network
from vivarium_eye_vessels.vnv import observation, reference_data, simulation

DEFAULT_SEEDS = "11,202,909,4242"
DEFAULT_FRAMES = "03_h,06_h,09_h,14_h"

# Layout of a sheet, in pixels: the pictures are shown at the scale of the working image
SHEET_DPI = 100
MARGIN = 12
HEADING_HEIGHT = 56
TITLE_HEIGHT = 30
HEADING_FONT_SIZE = 15
TITLE_FONT_SIZE = 11


# ----------------------------------------------------------------------------
# sheets
# ----------------------------------------------------------------------------
def sheet_size(rows: int, columns: int) -> tuple[int, int]:
    """Width and height in pixels of a sheet of ``rows`` x ``columns`` pictures."""
    height, width = observation.WORKING_SHAPE
    return (
        columns * width + (columns + 1) * MARGIN,
        HEADING_HEIGHT + rows * (TITLE_HEIGHT + height) + MARGIN,
    )


def picture_corner(row: int, column: int) -> tuple[int, int]:
    """Left and top pixel of the picture in one cell of a sheet."""
    height, width = observation.WORKING_SHAPE
    return (
        MARGIN + column * (width + MARGIN),
        HEADING_HEIGHT + row * (TITLE_HEIGHT + height) + TITLE_HEIGHT,
    )


def write_sheet(
    path: str | Path, heading: str, rows: Sequence[Sequence[tuple[str, np.ndarray]]]
) -> None:
    """Write titled pictures as one image, row by row, without resampling them.

    Every row is a sequence of ``(title, picture)``; a picture is a uint8 image of the
    working shape, grey or RGB (see ``observation.to_display`` and ``av_display``).
    """
    columns = max(len(row) for row in rows)
    width, height = sheet_size(len(rows), columns)
    # half a pixel more, so that rounding cannot make the canvas a pixel smaller
    figure = plt.figure(
        figsize=((width + 0.5) / SHEET_DPI, (height + 0.5) / SHEET_DPI), dpi=SHEET_DPI
    )
    figure.patch.set_facecolor("white")
    letter_width = 0.55 * HEADING_FONT_SIZE * SHEET_DPI / 72  # pixels, on average
    figure.text(
        MARGIN / width,
        1.0 - 0.5 * HEADING_HEIGHT / height,
        textwrap.fill(heading, int((width - 2 * MARGIN) / letter_width)),
        fontsize=HEADING_FONT_SIZE,
        va="center",
        ha="left",
    )
    for r, row in enumerate(rows):
        for c, (title, picture) in enumerate(row):
            if picture.shape[:2] != observation.WORKING_SHAPE:
                raise ValueError(
                    f"A picture of a sheet is {observation.WORKING_SHAPE}, got {picture.shape}."
                )
            left, top = picture_corner(r, c)
            if picture.ndim == 2:
                picture = np.repeat(picture[:, :, None], 3, axis=2)
            figure.figimage(
                picture, xo=left, yo=height - top - picture.shape[0], origin="upper"
            )
            figure.text(
                left / width,
                1.0 - (top - 0.5 * TITLE_HEIGHT) / height,
                title,
                fontsize=TITLE_FONT_SIZE,
                va="center",
                ha="left",
            )
    figure.savefig(path, dpi=SHEET_DPI, facecolor="white")
    plt.close(figure)


# ----------------------------------------------------------------------------
# simulated eyes beside real ones
# ----------------------------------------------------------------------------
def area_density(vessels: np.ndarray, fov: np.ndarray) -> float:
    """Share of the field of view that is vessel."""
    return float((vessels & fov).sum() / max(int(fov.sum()), 1))


def artery_share(artery: np.ndarray, vein: np.ndarray) -> float:
    """Share of the artery pixels among the pixels of both trees."""
    total = int(artery.sum()) + int(vein.sum())
    return float(artery.sum() / total) if total else float("nan")


def simulated_eye(
    spec_path: str | Path, seed: int, frame: str, field: str = observation.DEFAULT_FIELD
) -> dict:
    """Grow one eye to completion and draw it in the frame of a real photograph.

    The seed of the eye also seeds the labeller. Returns what the sheets and their
    record need: ``seed``, ``frame``, the size of the network, the share of the field
    that is vessel and, under ``images``, the working images ``all``, ``artery``,
    ``vein`` (each tree by the true kind of its vessels) and ``fov``.
    """
    nodes = simulation.grow_eye(spec_path, seed)
    images = observation.render(nodes, frame=frame, seed=seed, field=field, labels=False)
    size = network.summary(nodes)
    return {
        "seed": int(seed),
        "frame": frame,
        "labeller_seed": int(seed),
        "disc_on_right": bool(observation.frame_info(frame)["disc_on_right"]),
        "vessel_nodes": size["nodes"],
        "vessel_length_mm": size["length_mm"],
        "area_density": area_density(images["all"], images["fov"]),
        "artery_area_share": artery_share(images["artery"], images["vein"]),
        "images": images,
    }


def _real_images(
    frames: Sequence[str], load: Callable[[str], Any], described: str
) -> dict[str, Any]:
    """What ``load`` gives for every frame, or nothing when the data cannot be had."""
    try:
        return {frame: load(frame) for frame in dict.fromkeys(frames)}
    except reference_data.ReferenceDataUnavailable as error:
        click.echo(f"The sheet is drawn without the {described}: {error}")
        return {}


def contact_sheet(
    spec_path: str | Path,
    seeds: Sequence[int],
    frames: Sequence[str],
    output_directory: str | Path,
    field: str = observation.DEFAULT_FIELD,
) -> dict:
    """Write the two contact sheets of a model specification and their record.

    Seed number k is drawn in frame number k of ``frames`` (which are taken in turn when
    there are more seeds). Returns the record that goes to ``contact_sheet.json``.
    """
    for frame in frames:
        observation.frame_info(frame)  # an unknown frame is refused before anything is grown
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    field = observation.field_source(field)
    eyes = []
    for k, seed in enumerate(seeds):
        start = time.time()
        eye = simulated_eye(spec_path, seed, frames[k % len(frames)], field)
        eyes.append(eye)
        click.echo(
            f"seed {seed} in the frame of {eye['frame']}: {eye['vessel_nodes']} vessel "
            f"nodes, {eye['vessel_length_mm']:.0f} mm of vessels, "
            f"{eye['area_density']:.1%} of the field is vessel "
            f"({time.time() - start:.0f} s)"
        )
    shown = [eye["frame"] for eye in eyes]
    masks = _real_images(shown, observation.real_mask, "expert masks")
    labels = _real_images(shown, observation.real_artery_vein, "expert artery/vein labels")

    black, colour = [[], []], [[], []]
    for eye in eyes:
        images, frame = eye["images"], eye["frame"]
        fov = images["fov"]
        title = f"simulated, seed {eye['seed']}, in the frame of {frame}"
        density = f"vessels {eye['area_density']:.1%} of the field"
        black[0].append((f"{title}: {density}", observation.to_display(images["all"], fov)))
        colour[0].append(
            (
                f"{title}: arteries {eye['artery_area_share']:.0%} of the vessel area",
                observation.av_display(images["artery"], images["vein"], fov),
            )
        )
        if frame in masks:
            mask = masks[frame] & fov
            eye["real_area_density"] = area_density(mask, fov)
            title = f"HRF {frame}, expert mask: vessels {eye['real_area_density']:.1%} of the field"
            black[1].append((title, observation.to_display(mask, fov)))
        if frame in labels:
            artery, vein = (tree & fov for tree in labels[frame])
            eye["real_artery_area_share"] = artery_share(artery, vein)
            title = (
                f"HRF {frame}, expert label: arteries "
                f"{eye['real_artery_area_share']:.0%} of the vessel area"
            )
            colour[1].append((title, observation.av_display(artery, vein, fov)))

    above = "Simulated eyes, drawn as an expert labels a fundus photograph"
    below = " (top), and the expert {} of the same photographs (bottom)"
    # green does not mean the same in a simulated eye and in an expert label
    both = ": arteries red, veins blue, both green"
    both_or_unassigned = ": arteries red, veins blue; green: both (top), unassigned (bottom)"
    sheets = {
        "contact_sheet.png": (black, "masks", "", ""),
        "contact_sheet_av.png": (colour, "labels", both, both_or_unassigned),
    }
    for name, (rows, real, legend, legend_beside_labels) in sheets.items():
        rows = [row for row in rows if row]
        heading = above + legend
        if len(rows) > 1:
            heading = above + below.format(real) + legend_beside_labels
        write_sheet(output / name, heading, rows)

    record = {
        "model": "retinal vasculature",
        "model_spec": Path(spec_path).name,
        "field_of_view": field,
        "um_per_working_px": observation.UM_PER_WORKING_PX,
        "observation_parameters": observation.resolve_params(),
        "eyes": [
            {key: value for key, value in eye.items() if key != "images"} for eye in eyes
        ],
        "sheets": list(sheets),
    }
    with open(output / "contact_sheet.json", "w") as f:
        json.dump(record, f, indent=2)
    return record


# ----------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------
@click.command()
@click.argument("model_spec", required=False, type=click.Path(exists=True))
@click.option(
    "--seeds", default=DEFAULT_SEEDS, show_default=True, help="Random seeds of the eyes."
)
@click.option(
    "--frames",
    default=DEFAULT_FRAMES,
    show_default=True,
    help="HRF photographs: the frames the simulated eyes are drawn in, and the real "
    "eyes shown.",
)
@click.option(
    "--output-dir",
    default="docs/vnv",
    show_default=True,
    type=click.Path(),
)
def main(model_spec: str | None, seeds: str, frames: str, output_dir: str) -> None:
    """Draw several seeds of MODEL_SPEC (the default model if left out) beside HRF masks."""
    spec_path = Path(model_spec) if model_spec else simulation.DEFAULT_SPEC
    frame_list = [frame.strip() for frame in frames.split(",") if frame.strip()]
    output = Path(output_dir)
    try:
        seed_list = simulation.seed_list(seeds)
        if not seed_list or not frame_list:
            raise ValueError("A sheet needs at least one seed and one frame.")
        record = contact_sheet(spec_path, seed_list, frame_list, output)
    except ValueError as error:
        raise click.UsageError(str(error)) from None
    written = ", ".join(str(output / name) for name in record["sheets"])
    click.echo(f"Wrote {written} and {output / 'contact_sheet.json'}")


if __name__ == "__main__":
    main()
