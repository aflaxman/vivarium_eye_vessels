"""Datasets of simulated eyes for testing image-analysis algorithms: graphs and masks.

For every seed one eye is grown, and what an algorithm for images of the retina can be
checked against is written to a directory: the vessel network as a graph with lumen
calibers and artery/vein labels, and masks drawn from that graph in square fields of
view. Nothing is labelled by hand, so every value is known exactly::

    vessel_dataset OUTPUT_DIRECTORY                        # seeds 2001 to 2012, four fields
    vessel_dataset OUTPUT_DIRECTORY --seeds 1-40,77 --fields macula_3x3mm --no-previews

or, from Python, ``write_dataset("eyes", "2001-2012")``. The module needs the growth
engine and no simulation framework.

**What is written** (format version 1)::

    README.md                what the dataset is, how it was made, what it is not
    DATA_DICTIONARY.md       every file and column; data_dictionary.csv holds the same
    eyes.csv                 one row per eye: landmarks, traits, size of the network
    windows.csv              one row per eye and field of view: geometry and summary
    windows.json             the definition of the fields
    overview.png             one field of every eye, in colour
    eye_<seed>/
        nodes.csv            the vessel graph, one row per node
        segments.csv         the same graph, one row per segment (parent to node)
        avascular_zone_outline.csv
        preview.png          the fields of the eye in colour
        masks/<field>/       eight images per field (``IMAGES``)
        native/              the node table and its description, as ``network`` writes them

``TABLES``, ``IMAGES`` and :func:`other_files` are the data dictionary, the one source of
``DATA_DICTIONARY.md`` and ``data_dictionary.csv``. :func:`check_dictionary` compares it
with the files of a dataset, and :func:`write_dataset` does not finish a dataset in
which a table has a column, or a directory a file, that the dictionary does not
describe, or the reverse. That holds for the files that it wrote: a file that something
else puts into the directory in the meantime is named in a note and stops nothing. Every
eye of a dataset is a finished eye; one whose development the step limit of the growth
engine ended is refused (:func:`unfinished`).

**How a field is drawn** (:func:`rasterise`). Row 0 of an image is the superior edge of
its field and column 0 the edge of smallest x (:func:`pixel_centres`). The lumen of a
segment is all that lies within its radius of the straight line between its two nodes.
A pixel is divided into 4 x 4 sub-pixels, and it is vessel when the centres of at least
half of them lie in a lumen, or when it is a pixel of a centreline. The centreline of a
segment is one pixel wide and consists of pixels that its axis passes through: the
pixels that hold its two nodes and, between them, the pixel in which it crosses the
middle of each column, or of each row if it runs more along y than along x. Arteries
and veins are drawn separately, so a pixel may be both. The diameter of a vessel pixel
is that of the widest lumen that holds one of its sub-pixel centres or whose centreline
passes through it. All of this is computed, not drawn with a graphics library, and a
vessel that leaves a field is cut at its edge. The images are computed from the node
table at full precision, in a field about its centre at full precision; the tables hold
rounded numbers (``TABLE_DECIMALS``, ``DIAMETER_DECIMALS``), ``windows.csv`` the centre
of a field among them.

The masks are the geometry of the network and nothing else: no image of a device is
simulated, and the network has one layer of arterioles and venules without capillaries.
The README of a dataset (:func:`readme_markdown`) says what the data are not, with the
numbers of its run.
"""

from __future__ import annotations

import contextlib
import json
import operator
import tempfile
import textwrap
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import click
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    VESSEL_TYPES,
    geometry,
    network,
    plexus,
)

FORMAT_VERSION = 1
# A pixel is divided into this many sub-pixels each way to find how much of it is lumen.
SUPERSAMPLE = 4
# Decimals of the numbers in the tables: 10 nm for a position or a length in mm, and a
# thousandth of a micrometre for a lumen diameter.
TABLE_DECIMALS = 5
DIAMETER_DECIMALS = 3
DEFAULT_SEEDS = "2001-2012"
# The directory of an eye is named eye_<seed>, and file systems hold names of 255
# characters.
MAX_SEED_DIGITS = 251
# More seeds than this are taken for a slip of the pen: an eye is megabytes of files.
MAX_EYES = 100_000
# Directions, a degree apart, in which the outline of the avascular zone is written, and
# the finer step in degrees with which its area is summed.
OUTLINE_DIRECTIONS = 360
AREA_STEP_DEGREES = 0.05

# Colours of the previews: arteries, veins, pixels that are both, and the outlines of
# the avascular zone and of disc and cup.
ARTERY_RGB, VEIN_RGB, BOTH_RGB = (214, 48, 49), (37, 99, 204), (110, 40, 130)
ZONE_RGB, DISC_RGB = (40, 150, 70), (120, 120, 120)
# Layout of the previews, in pixels: a picture of a field, the margin about it and the
# band of its title; the overview shows a smaller picture of at most so many eyes, so
# many to a row.
PREVIEW_PIXELS, PREVIEW_MARGIN, PREVIEW_TITLE = 600, 12, 24
OVERVIEW_PIXELS, OVERVIEW_EYES, OVERVIEW_COLUMNS = 560, 24, 4


class DatasetError(RuntimeError):
    """A dataset that is not what its documents say: its files and its data dictionary
    do not describe each other, or one of its eyes is not a finished eye."""


class UnusableDirectory(ValueError):
    """An output directory that cannot take a dataset: it holds something, it is a file,
    or it cannot be made or written to."""


@dataclass(frozen=True)
class Field:
    """A square field of view: its centre, the length of its side and the number of
    pixels per side of its images. The centre is a landmark of the eye, ``"fovea"`` or
    ``"disc"``, or a point (x, y) in mm."""

    centre: str | tuple[float, float]
    side_mm: float
    pixels: int

    @property
    def pixel_um(self) -> float:
        """Side of one pixel in micrometres."""
        return 1000.0 * self.side_mm / self.pixels

    def centre_in(self, anatomy: Mapping[str, Any]) -> tuple[float, float]:
        """The centre of the field (mm) in the eye of this anatomy."""
        place = anatomy[self.centre] if isinstance(self.centre, str) else self.centre
        return float(place[0]), float(place[1])


# The fields of format version 1, by the name of their directory under masks/.
FIELDS: dict[str, Field] = {
    "macula_3x3mm": Field("fovea", 3.0, 600),
    "macula_6x6mm": Field("fovea", 6.0, 600),
    "disc_4p5x4p5mm": Field("disc", 4.5, 600),
    "posterior_12x12mm": Field((2.4, 0.0), 12.0, 1200),
}


@dataclass(frozen=True)
class VesselImages:
    """The vessels of one type in one field: which pixels are vessel (``mask``), which
    of them are centreline (``centreline``), and for every vessel pixel the lumen
    diameter of the widest vessel that touches it in tenths of a micrometre
    (``tenth_um``, 0 on background)."""

    mask: np.ndarray
    centreline: np.ndarray
    tenth_um: np.ndarray


# ----------------------------------------------------------------------------
# what a dataset is made of
# ----------------------------------------------------------------------------
def seed_list(seeds: str | int | Sequence[int]) -> list[int]:
    """The seeds that ``seeds`` names, in its order.

    A text holds whole numbers from 0 up and ranges of them, separated by commas:
    ``"2001-2004,2010"`` is 2001, 2002, 2003, 2004 and 2010. A sequence holds the
    numbers themselves, and one number is one seed. An entry that is no such number, a
    range that runs backwards, a seed that is named twice and a list without a seed
    are refused with a message that names the entry.
    """
    if isinstance(seeds, str):
        numbers = _seeds_of_text(seeds)
    elif isinstance(seeds, Sequence) or isinstance(seeds, np.ndarray):
        numbers = [_whole_number(seed) for seed in seeds]
    else:
        numbers = [_whole_number(seeds)]
    if not numbers:
        raise ValueError(f"A dataset needs at least one seed, got {seeds!r}.")
    seen: set[int] = set()
    for number in numbers:
        if number in seen:
            raise ValueError(f"Seed {number} is named twice in {_shortened(seeds)}.")
        seen.add(number)
    return numbers


def _seeds_of_text(text: str) -> list[int]:
    numbers: list[int] = []
    for entry in text.split(","):
        entry = entry.strip()
        if not entry:
            continue
        ends = [end.strip() for end in entry.split("-")]
        written_in_digits = all(end.isascii() and end.isdigit() for end in ends)
        if len(ends) > 2 or not written_in_digits:
            raise ValueError(
                "A seed is a whole number from 0 up and a range of seeds is two of them "
                f"with a hyphen between, like 2001-2012; got {entry!r} in {text!r}."
            )
        if any(len(end) > MAX_SEED_DIGITS for end in ends):
            raise ValueError(_too_long(entry))
        first, last = int(ends[0]), int(ends[-1])
        if last < first:
            raise ValueError(
                f"A range of seeds runs from its smaller to its larger end, got {entry!r} "
                f"in {text!r}."
            )
        if len(numbers) + (last - first + 1) > MAX_EYES:
            raise ValueError(
                f"A dataset holds at most {MAX_EYES:,} eyes; {text!r} names more."
            )
        numbers.extend(range(first, last + 1))
    return numbers


def _whole_number(seed: Any) -> int:
    try:
        if isinstance(seed, (bool, np.bool_)):
            raise TypeError
        number = operator.index(seed)
    except TypeError:
        raise ValueError(f"A seed is a whole number from 0 up, got {seed!r}.") from None
    if number < 0:
        raise ValueError(f"A seed is a whole number from 0 up, got {seed!r}.")
    if number >= 10**MAX_SEED_DIGITS:
        raise ValueError(_too_long("a number given"))
    return number


def _too_long(entry: str) -> str:
    return (
        f"A seed has at most {MAX_SEED_DIGITS} digits, because the directory of an eye "
        f"is named by its seed; {_shortened(entry)} has more."
    )


def _shortened(value: Any) -> str:
    text = repr(value)
    return text if len(text) <= 80 else f"{text[:60]}... ({len(text)} characters)"


def seed_text(seeds: Sequence[int]) -> str:
    """Seeds as :func:`seed_list` reads them, runs of consecutive seeds as ranges:
    ``[3, 4, 5, 9]`` is ``"3-5,9"``."""
    runs: list[list[int]] = []
    for seed in seeds:
        if runs and seed == runs[-1][1] + 1:
            runs[-1][1] = seed
        else:
            runs.append([seed, seed])
    return ",".join(
        str(first) if first == last else f"{first}-{last}" for first, last in runs
    )


def field_list(fields: str | Sequence[str] | None = None) -> list[str]:
    """The names of the chosen fields, in the order of ``FIELDS``.

    ``fields`` is a text of names separated by commas, a sequence of names, or None
    for all of them. A name that ``FIELDS`` does not have, a name given twice and a
    choice of no field are refused with a message that names the entry.
    """
    if fields is None:
        return list(FIELDS)
    names = fields.split(",") if isinstance(fields, str) else list(fields)
    names = [str(name).strip() for name in names if str(name).strip()]
    for name in names:
        if name not in FIELDS:
            raise ValueError(f"Unknown field {name!r}. The fields are: {', '.join(FIELDS)}.")
        if names.count(name) > 1:
            raise ValueError(f"Field {name!r} is named twice in {fields!r}.")
    if not names:
        raise ValueError(
            f"A dataset needs at least one field, got {fields!r}. "
            f"The fields are: {', '.join(FIELDS)}."
        )
    return [name for name in FIELDS if name in names]


def unused_directory(output_directory: str | Path) -> Path:
    """``output_directory`` as a path, if a dataset can be written there: it does not
    exist yet or it is an empty directory. Anything else is refused with a message that
    names what is there, so that a dataset never holds files of another. A file whose
    name begins with a dot, which a file manager may have left, is a file."""
    directory = Path(output_directory)
    try:
        if directory.is_symlink() and not directory.exists():
            raise UnusableDirectory(
                f"The output directory {directory} is a link to a place that does not "
                "exist."
            )
        if directory.exists() and not directory.is_dir():
            raise UnusableDirectory(f"The output directory {directory} is a file.")
        held = sorted(path.name for path in directory.iterdir()) if directory.is_dir() else []
    except OSError as error:
        raise UnusableDirectory(_cannot_be_used(directory, error)) from None
    if held:
        raise UnusableDirectory(
            f"The output directory {directory} is not empty: it holds {_listed(held)}. A "
            "dataset is written to a directory that does not exist yet or holds nothing."
        )
    return directory


def prepared_directory(output_directory: str | Path) -> Path:
    """The directory of a new dataset, made and ready to be written to.

    ``output_directory`` has to be unused (:func:`unused_directory`). A directory that
    cannot be made, or that takes no file, is refused with the reason that the
    operating system gives: so it is known before an eye is grown and not after.
    """
    directory = unused_directory(output_directory)
    new = not directory.exists()
    try:
        directory.mkdir(parents=True, exist_ok=True)
        # a file without a name, which is gone when it is closed
        with tempfile.TemporaryFile(dir=directory):
            pass
    except OSError as error:
        if new:
            with contextlib.suppress(OSError):
                directory.rmdir()
        raise UnusableDirectory(_cannot_be_used(directory, error)) from None
    return directory


def _cannot_be_used(directory: Path, error: OSError) -> str:
    """What to say of an output directory that the operating system refuses: its
    reason and, where it names one, the parent at which it stopped."""
    reason = error.strerror or str(error)
    stopped_at = error.filename if isinstance(error.filename, str) else ""
    above = f" ({stopped_at})" if stopped_at and Path(stopped_at) in directory.parents else ""
    return f"The output directory {directory} cannot be made or written to: {reason}{above}."


# ----------------------------------------------------------------------------
# drawing a field
# ----------------------------------------------------------------------------
def pixel_centres(
    centre: tuple[float, float], side_mm: float, pixels: int
) -> tuple[np.ndarray, np.ndarray]:
    """x and y (mm) of the centre of every pixel of a field, each of shape (pixels,
    pixels): row 0 is the superior edge, column 0 the edge of smallest x."""
    size = side_mm / pixels
    x = centre[0] - side_mm / 2 + (np.arange(pixels) + 0.5) * size
    y = centre[1] + side_mm / 2 - (np.arange(pixels) + 0.5) * size
    return np.meshgrid(x, y)


def lumen_tenth_um(radius_mm: np.ndarray) -> np.ndarray:
    """Lumen diameters in tenths of a micrometre, as the diameter image holds them, of
    lumen radii in mm. A diameter that would be written as 0, which is background, or
    that 16 bits do not hold is refused."""
    tenth_um = np.round(20000.0 * np.asarray(radius_mm, dtype=float))
    if not ((tenth_um >= 1) & (tenth_um <= np.iinfo(np.uint16).max)).all():
        raise ValueError(
            "A vessel that is drawn has a lumen diameter between 0.05 um and 6.5 mm; got "
            f"lumen radii from {np.min(radius_mm)} to {np.max(radius_mm)} mm."
        )
    return tenth_um.astype(np.uint16)


def rasterise(
    segments: pd.DataFrame, centre: tuple[float, float], side_mm: float, pixels: int
) -> dict[int, VesselImages]:
    """Draw the vessels of a square field: for each vessel type its mask, its
    centrelines and the lumen diameter at every vessel pixel.

    ``segments`` has one row per vessel segment with the columns ``x0``, ``y0``,
    ``x1``, ``y1`` and ``radius`` (mm) and ``vtype``, as :func:`network.segments` gives
    them. The field is centred on ``centre`` (mm), ``side_mm`` wide and ``pixels``
    pixels a side. The module docstring states the rule; in short, a pixel is vessel
    when at least half of its sub-pixel centres lie in a lumen or when a centreline is
    drawn through it, and it carries the diameter of the widest lumen that touches it.
    """
    if not (side_mm > 0 and pixels >= 1 and pixels == int(pixels)):
        raise ValueError(
            f"A field has a side in mm and a whole number of pixels, got {side_mm} mm "
            f"and {pixels} pixels."
        )
    pixels = int(pixels)
    fine = pixels * SUPERSAMPLE
    # in sub-pixels from the corner of smallest x and largest y: sub-pixel (row i,
    # column j) has its centre at (j + 0.5, i + 0.5)
    per_mm = fine / side_mm
    left, top = centre[0] - side_mm / 2, centre[1] + side_mm / 2
    u0 = (segments["x0"].to_numpy(dtype=float) - left) * per_mm
    v0 = (top - segments["y0"].to_numpy(dtype=float)) * per_mm
    u1 = (segments["x1"].to_numpy(dtype=float) - left) * per_mm
    v1 = (top - segments["y1"].to_numpy(dtype=float)) * per_mm
    reach = segments["radius"].to_numpy(dtype=float) * per_mm
    tenth_um = lumen_tenth_um(segments["radius"].to_numpy(dtype=float))
    vessel_type = segments["vtype"].to_numpy()
    in_reach = (
        (np.maximum(u0, u1) + reach >= 0)
        & (np.minimum(u0, u1) - reach <= fine)
        & (np.maximum(v0, v1) + reach >= 0)
        & (np.minimum(v0, v1) - reach <= fine)
    )
    drawn = {}
    for kind in VESSEL_TYPES:
        chosen = np.flatnonzero(in_reach & (vessel_type == kind))
        # in the order of their diameters: the widest lumen is written last and stays
        chosen = chosen[np.argsort(tenth_um[chosen], kind="stable")]
        ends = u0[chosen], v0[chosen], u1[chosen], v1[chosen]
        widest = _widest_lumen(*ends, reach[chosen], tenth_um[chosen], fine)
        blocks = widest.reshape(pixels, SUPERSAMPLE, pixels, SUPERSAMPLE)
        covered = 2 * np.count_nonzero(blocks, axis=(1, 3)) >= SUPERSAMPLE**2
        rows, columns, segment = _axis_pixels(*(end / SUPERSAMPLE for end in ends), pixels)
        on_axis = np.zeros((pixels, pixels), dtype=np.uint16)
        np.maximum.at(on_axis, (rows, columns), tenth_um[chosen][segment])
        centreline = on_axis > 0
        mask = covered | centreline
        touching = np.maximum(blocks.max(axis=(1, 3)), on_axis)
        drawn[kind] = VesselImages(
            mask, centreline, np.where(mask, touching, 0).astype(np.uint16)
        )
    return drawn


def _widest_lumen(
    u0: np.ndarray,
    v0: np.ndarray,
    u1: np.ndarray,
    v1: np.ndarray,
    reach: np.ndarray,
    tenth_um: np.ndarray,
    fine: int,
) -> np.ndarray:
    """For every sub-pixel of a (fine, fine) grid the diameter of the widest lumen that
    holds its centre, 0 where none does.

    A lumen is all that lies within ``reach`` of the straight line from (u0, v0) to
    (u1, v1), in sub-pixels from the corner of the grid. The segments come in the order
    of their diameters ``tenth_um``.
    """
    widest = np.zeros((fine, fine), dtype=np.uint16)
    centre = np.arange(fine) + 0.5

    def within(low: np.ndarray, high: np.ndarray) -> tuple[list[int], list[int]]:
        """First and one past the last sub-pixel whose centre lies from low to high."""
        first = np.clip(np.ceil(low - 0.5), 0, fine).astype(np.int64)
        stop = np.clip(np.floor(high - 0.5) + 1, 0, fine).astype(np.int64)
        return first.tolist(), stop.tolist()

    columns = zip(*within(np.minimum(u0, u1) - reach, np.maximum(u0, u1) + reach))
    rows = zip(*within(np.minimum(v0, v1) - reach, np.maximum(v0, v1) + reach))
    along_u, along_v = u1 - u0, v1 - v0
    length_squared = along_u**2 + along_v**2
    for k, ((first_row, stop_row), (first_column, stop_column)) in enumerate(
        zip(rows, columns)
    ):
        # from the start of the axis to the centres of the sub-pixels about the lumen,
        # and from there to the nearest point of the axis
        du = centre[first_column:stop_column] - u0[k]
        dv = (centre[first_row:stop_row] - v0[k])[:, None]
        if length_squared[k] > 0:
            share = (du * along_u[k] + dv * along_v[k]) / length_squared[k]
            share = np.clip(share, 0.0, 1.0)
            du, dv = du - share * along_u[k], dv - share * along_v[k]
        inside = du * du + dv * dv <= reach[k] ** 2
        widest[first_row:stop_row, first_column:stop_column][inside] = tenth_um[k]
    return widest


def _axis_pixels(
    c0: np.ndarray, r0: np.ndarray, c1: np.ndarray, r1: np.ndarray, pixels: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The pixels of the centrelines of segments in a field of ``pixels`` pixels a
    side: rows, columns and, for each, the index of its segment.

    A segment runs from (c0, r0) to (c1, r1), in pixels from the corner of the field
    (column, row; pixel (i, j) reaches from j to j + 1 and from i to i + 1, its smaller
    edges included). Its pixels are the two that hold its ends and, where it runs more
    along the columns than along the rows, the one in which it crosses the middle of
    each column between them, else the one in which it crosses the middle of each row.
    What lies outside the field is left out.
    """
    along_columns = np.abs(c1 - c0) >= np.abs(r1 - r0)
    start, stop = np.where(along_columns, c0, r0), np.where(along_columns, c1, r1)
    across_start = np.where(along_columns, r0, c0)
    across_stop = np.where(along_columns, r1, c1)
    # the middles of the columns (or rows) of the field that the segment crosses
    first = np.clip(np.ceil(np.minimum(start, stop) - 0.5), 0, pixels).astype(np.int64)
    last = np.clip(np.floor(np.maximum(start, stop) - 0.5), -1, pixels - 1).astype(np.int64)
    crossings = np.maximum(last - first + 1, 0)
    segment = np.repeat(np.arange(len(c0)), crossings)
    step = np.arange(len(segment)) - np.repeat(np.cumsum(crossings) - crossings, crossings)
    major = first[segment] + step
    run = (stop - start)[segment]
    share = np.divide(
        major + 0.5 - start[segment], run, out=np.zeros(len(segment)), where=run != 0
    )
    across = across_start[segment] + share * (across_stop - across_start)[segment]
    minor = np.clip(np.floor(across), -1, pixels).astype(np.int64)
    by_columns = along_columns[segment]

    def holding(position: np.ndarray) -> np.ndarray:
        return np.clip(np.floor(position), -1, pixels).astype(np.int64)

    ends = np.arange(len(c0))
    rows = np.concatenate([np.where(by_columns, minor, major), holding(r0), holding(r1)])
    columns = np.concatenate([np.where(by_columns, major, minor), holding(c0), holding(c1)])
    segment = np.concatenate([segment, ends, ends])
    in_field = (rows >= 0) & (rows < pixels) & (columns >= 0) & (columns < pixels)
    return rows[in_field], columns[in_field], segment[in_field]


def field_images(
    segments: pd.DataFrame,
    anatomy: Mapping[str, Any],
    centre: tuple[float, float],
    side_mm: float,
    pixels: int,
) -> dict[str, np.ndarray]:
    """The images of one field of one eye, by the names of their files (``IMAGES``).

    ``segments`` is the table of :func:`network.segments` and ``anatomy`` the anatomy
    of the eye (``state["anat"]``). The avascular zone is the planned one
    (:func:`plexus.avascular_zone_radius`): the pixels whose centre lies inside its
    outline. Disc and cup are circles; the cup is drawn where it lies on the disc.
    """
    drawn = rasterise(segments, centre, side_mm, pixels)
    artery, vein = drawn[ARTERY], drawn[VEIN]
    x, y = pixel_centres(centre, side_mm, pixels)
    fovea, disc_centre, cup_centre = (
        np.asarray(anatomy[name], dtype=float) for name in ("fovea", "disc", "cup_center")
    )
    from_fovea = np.hypot(x - fovea[0], y - fovea[1])
    direction = np.arctan2(y - fovea[1], x - fovea[0])
    zone = from_fovea <= plexus.avascular_zone_radius(anatomy, direction)
    disc = np.hypot(x - disc_centre[0], y - disc_centre[1]) <= anatomy["disc_radius"]
    cup = disc & (np.hypot(x - cup_centre[0], y - cup_centre[1]) <= anatomy["cup_radius"])

    def binary(mask: np.ndarray) -> np.ndarray:
        return mask.astype(np.uint8) * 255

    def labels(artery_mask: np.ndarray, vein_mask: np.ndarray) -> np.ndarray:
        return (ARTERY * artery_mask + VEIN * vein_mask).astype(np.uint8)

    return {
        "vessels.png": binary(artery.mask | vein.mask),
        "arteries.png": binary(artery.mask),
        "veins.png": binary(vein.mask),
        "artery_vein_labels.png": labels(artery.mask, vein.mask),
        "centrelines.png": labels(artery.centreline, vein.centreline),
        "diameter_tenth_um.png": np.maximum(artery.tenth_um, vein.tenth_um),
        "avascular_zone.png": binary(zone),
        "disc_and_cup.png": disc.astype(np.uint8) + cup.astype(np.uint8),
    }


def field_summary(
    images: Mapping[str, np.ndarray],
    segments: pd.DataFrame,
    centre: tuple[float, float],
    side_mm: float,
) -> dict[str, Any]:
    """What ``windows.csv`` says of one field of one eye: its geometry, the share of
    its pixels that are vessel, the length of the vessels whose middle lies in it and
    how far vessels enter the planned avascular zone."""
    labels = images["artery_vein_labels.png"]
    artery, vein = (labels & ARTERY) > 0, (labels & VEIN) > 0
    zone = images["avascular_zone.png"] > 0
    middle_x = (segments["x0"] + segments["x1"]).to_numpy() / 2
    middle_y = (segments["y0"] + segments["y1"]).to_numpy() / 2
    within = (np.abs(middle_x - centre[0]) <= side_mm / 2) & (
        np.abs(middle_y - centre[1]) <= side_mm / 2
    )
    length = segments["length"].to_numpy()
    of_artery = segments["vtype"].to_numpy() == ARTERY
    pixels = labels.shape[0]
    return {
        "centre_x_mm": centre[0],
        "centre_y_mm": centre[1],
        "side_mm": side_mm,
        "pixels": pixels,
        "pixel_um": 1000.0 * side_mm / pixels,
        "vessel_area_fraction": float((artery | vein).mean()),
        "artery_area_fraction": float(artery.mean()),
        "vein_area_fraction": float(vein.mean()),
        "vessel_length_mm": float(length[within].sum()),
        "artery_length_mm": float(length[within & of_artery].sum()),
        "vein_length_mm": float(length[within & ~of_artery].sum()),
        "avascular_zone_pixels": int(zone.sum()),
        "avascular_zone_pixels_with_vessel": int((zone & (artery | vein)).sum()),
    }


# ----------------------------------------------------------------------------
# the tables of an eye
# ----------------------------------------------------------------------------
def node_table(nodes: pd.DataFrame) -> pd.DataFrame:
    """``nodes.csv``: the node table of an eye in mm and micrometres."""
    return pd.DataFrame(
        {
            "node": nodes.index.to_numpy(),
            "parent": nodes["parent"].to_numpy(),
            "x_mm": nodes["x"].round(TABLE_DECIMALS).to_numpy(),
            "y_mm": nodes["y"].round(TABLE_DECIMALS).to_numpy(),
            "diameter_um": (2000.0 * nodes["radius"]).round(DIAMETER_DECIMALS).to_numpy(),
            "vessel_type": nodes["vtype"].to_numpy(),
            "flow_mm2": nodes["flow"].round(TABLE_DECIMALS).to_numpy(),
            "site": nodes["site"].to_numpy(),
        }
    )


def segment_table(segments: pd.DataFrame) -> pd.DataFrame:
    """``segments.csv``: the table of :func:`network.segments` in mm and micrometres."""
    return pd.DataFrame(
        {
            "node": segments["node"],
            "parent": segments["parent"],
            "x0_mm": segments["x0"].round(TABLE_DECIMALS),
            "y0_mm": segments["y0"].round(TABLE_DECIMALS),
            "x1_mm": segments["x1"].round(TABLE_DECIMALS),
            "y1_mm": segments["y1"].round(TABLE_DECIMALS),
            "length_mm": segments["length"].round(TABLE_DECIMALS),
            "diameter_um": (2000.0 * segments["radius"]).round(DIAMETER_DECIMALS),
            "vessel_type": segments["vtype"],
            "flow_mm2": segments["flow"].round(TABLE_DECIMALS),
        }
    )


def zone_outline(anatomy: Mapping[str, Any]) -> pd.DataFrame:
    """``avascular_zone_outline.csv``: the outline of the planned foveal avascular zone
    of an eye, a point per degree about the fovea."""
    fovea = np.asarray(anatomy["fovea"], dtype=float)
    theta = np.deg2rad(np.arange(float(OUTLINE_DIRECTIONS)))
    radius = plexus.avascular_zone_radius(anatomy, theta)
    return pd.DataFrame(
        {
            "angle_deg": np.arange(OUTLINE_DIRECTIONS),
            "radius_mm": radius.round(TABLE_DECIMALS),
            "x_mm": (fovea[0] + radius * np.cos(theta)).round(TABLE_DECIMALS),
            "y_mm": (fovea[1] + radius * np.sin(theta)).round(TABLE_DECIMALS),
        }
    )


def zone_area(anatomy: Mapping[str, Any]) -> float:
    """Area (mm^2) inside the outline of the planned foveal avascular zone."""
    theta = np.deg2rad(np.arange(0, 360, AREA_STEP_DEGREES))
    radius = plexus.avascular_zone_radius(anatomy, theta)
    return float(0.5 * (radius**2).sum() * np.deg2rad(AREA_STEP_DEGREES))


def eye_summary(state: Mapping[str, Any], nodes: pd.DataFrame) -> dict[str, Any]:
    """What ``eyes.csv`` says of one eye: when its development ended, its landmarks,
    its traits and the size of its network. ``state`` is its growth state and ``nodes``
    its node table with the provenance of :func:`network.vessel_network`."""
    anatomy, marks, grown = state["anat"], nodes.attrs["anat"], nodes.attrs["metadata"]
    traits = marks["eye"]
    cup_centre = np.asarray(anatomy["cup_center"], dtype=float)
    segments = network.segments(nodes)
    size = network.summary(nodes)
    diameter = 2000.0 * segments["radius"].to_numpy()
    of_artery = segments["vtype"].to_numpy() == ARTERY
    return {
        "development_complete": grown["development_complete"],
        "developmental_time_days": grown["developmental_time_days"],
        "fovea_x_mm": marks["fovea"][0],
        "fovea_y_mm": marks["fovea"][1],
        "disc_x_mm": marks["disc"][0],
        "disc_y_mm": marks["disc"][1],
        "disc_radius_mm": marks["disc_radius"],
        "cup_radius_mm": marks["cup_radius"],
        "cup_x_mm": float(cup_centre[0]),
        "cup_y_mm": float(cup_centre[1]),
        "avascular_zone_area_mm2": zone_area(anatomy),
        "avascular_zone_mean_radius_mm": traits["faz_radius"],
        "avascular_zone_oval": traits["faz_oval"],
        "caliber_factor": traits["caliber"],
        "vein_to_artery_factor": traits["vein_to_artery"],
        "macula_site_spacing_mm": traits["h_macula"],
        "nodes": size["nodes"],
        "segments": size["segments"],
        "branch_points": size["branch_points"],
        "terminals": size["terminals"],
        "artery_length_mm": size["artery_length_mm"],
        "vein_length_mm": size["vein_length_mm"],
        "min_diameter_um": float(diameter.min()),
        "max_artery_diameter_um": float(diameter[of_artery].max()),
        "max_vein_diameter_um": float(diameter[~of_artery].max()),
        "shared_edges_left": int(nodes.attrs["stats"]["shared_edges_left"]),
    }


# ----------------------------------------------------------------------------
# previews
# ----------------------------------------------------------------------------
def field_preview(
    images: Mapping[str, np.ndarray], side: int = PREVIEW_PIXELS
) -> Image.Image:
    """One field in colour, ``side`` pixels a side: arteries red, veins blue, pixels
    that are both purple, the outline of the avascular zone green and the outlines of
    disc and cup grey. For looking at: the picture is resampled."""

    def outline(mask: np.ndarray) -> np.ndarray:
        return mask & ~ndimage.binary_erosion(mask, iterations=2)

    labels = images["artery_vein_labels.png"]
    picture = np.full(labels.shape + (3,), 255, dtype=np.uint8)
    for code, colour in ((ARTERY, ARTERY_RGB), (VEIN, VEIN_RGB), (ARTERY + VEIN, BOTH_RGB)):
        picture[labels == code] = colour
    picture[outline(images["avascular_zone.png"] > 0)] = ZONE_RGB
    picture[outline(images["disc_and_cup.png"] >= 1)] = DISC_RGB
    picture[outline(images["disc_and_cup.png"] >= 2)] = DISC_RGB
    return Image.fromarray(picture).resize((side, side), Image.Resampling.LANCZOS)


def preview_sheet(pictures: Sequence[tuple[str, Image.Image]], columns: int) -> Image.Image:
    """Titled square pictures of one size side by side, ``columns`` to a row."""
    side = pictures[0][1].width
    columns = min(columns, len(pictures))
    rows = -(-len(pictures) // columns)
    sheet = Image.new(
        "RGB",
        (
            columns * (side + PREVIEW_MARGIN) + PREVIEW_MARGIN,
            rows * (side + PREVIEW_TITLE + PREVIEW_MARGIN) + PREVIEW_MARGIN,
        ),
        "white",
    )
    draw = ImageDraw.Draw(sheet)
    for number, (title, picture) in enumerate(pictures):
        left = PREVIEW_MARGIN + (number % columns) * (side + PREVIEW_MARGIN)
        top = PREVIEW_MARGIN + (number // columns) * (side + PREVIEW_TITLE + PREVIEW_MARGIN)
        draw.text((left, top), title, fill=(25, 25, 25))
        sheet.paste(picture, (left, top + PREVIEW_TITLE))
    return sheet


# ----------------------------------------------------------------------------
# the data dictionary
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Column:
    """A column of a table: its name, the kind of its values, their unit and what
    they mean."""

    name: str
    kind: str
    unit: str
    meaning: str


EYE = "eye_<seed>"
FIELD_DIRECTORY = f"{EYE}/masks/<field>"

# Every table by the place of its file, with what a row of it is and its columns in
# their order.
TABLES: dict[str, tuple[str, tuple[Column, ...]]] = {
    "eyes.csv": (
        "One row per eye.",
        (
            Column(
                "eye_id",
                "text",
                "",
                "Name of the eye and of its directory: eye_ and its seed, as in eye_2001.",
            ),
            Column(
                "seed",
                "integer",
                "",
                "Seed of the eye. One seed is one eye: the same seed, package and "
                "parameters give the same eye.",
            ),
            Column(
                "development_complete",
                "boolean",
                "",
                "True in every row: the network is that of the finished eye. An eye whose "
                "development the step limit of the growth engine ended is not written to "
                "a dataset.",
            ),
            Column(
                "developmental_time_days",
                "number",
                "days",
                "Model days from the first vessels at the disc to the end of development. "
                "The clock of the model is nominal.",
            ),
            Column(
                "fovea_x_mm",
                "number",
                "mm",
                "x of the centre of the fovea. Always 0: the fovea is the origin.",
            ),
            Column("fovea_y_mm", "number", "mm", "y of the centre of the fovea. Always 0."),
            Column("disc_x_mm", "number", "mm", "x of the centre of the optic disc."),
            Column("disc_y_mm", "number", "mm", "y of the centre of the optic disc."),
            Column(
                "disc_radius_mm",
                "number",
                "mm",
                "Radius of the optic disc, which is a circle.",
            ),
            Column(
                "cup_radius_mm",
                "number",
                "mm",
                "Radius of the cup of the disc, which is a circle. In a few eyes of a "
                "hundred it reaches a little beyond the rim of the disc.",
            ),
            Column("cup_x_mm", "number", "mm", "x of the centre of the cup."),
            Column("cup_y_mm", "number", "mm", "y of the centre of the cup."),
            Column(
                "avascular_zone_area_mm2",
                "number",
                "mm^2",
                "Area inside the outline of the planned foveal avascular zone.",
            ),
            Column(
                "avascular_zone_mean_radius_mm",
                "number",
                "mm",
                "Radius of that outline averaged over all directions: the size trait of "
                "the eye.",
            ),
            Column(
                "avascular_zone_oval",
                "number",
                "fraction",
                "Elongation of the zone: the amplitude of the second harmonic of its "
                "outline, as a fraction of the mean radius. The outline also has a third "
                "and a fourth harmonic, so its radius along the long axis is not larger "
                "by exactly this fraction; avascular_zone_outline.csv has the radius in "
                "every direction.",
            ),
            Column(
                "caliber_factor",
                "number",
                "factor",
                "Trait of the eye: factor on every lumen diameter (1 is the average eye).",
            ),
            Column(
                "vein_to_artery_factor",
                "number",
                "factor",
                "Trait of the eye: a further factor on the lumen diameter of its veins.",
            ),
            Column(
                "macula_site_spacing_mm",
                "number",
                "mm",
                "Trait of the eye: spacing of the tissue sites at the centre of the "
                "macula. Smaller means more demand and more small vessels there.",
            ),
            Column("nodes", "integer", "count", "Rows of nodes.csv."),
            Column(
                "segments",
                "integer",
                "count",
                "Rows of segments.csv: the nodes less the two roots.",
            ),
            Column("branch_points", "integer", "count", "Nodes with two or more children."),
            Column(
                "terminals",
                "integer",
                "count",
                "Nodes without children that are not roots: the ends of the smallest "
                "vessels.",
            ),
            Column(
                "artery_length_mm",
                "number",
                "mm",
                "Summed length of all arterial segments of the eye.",
            ),
            Column(
                "vein_length_mm",
                "number",
                "mm",
                "Summed length of all venous segments of the eye.",
            ),
            Column(
                "min_diameter_um", "number", "um", "Smallest lumen diameter of a segment."
            ),
            Column(
                "max_artery_diameter_um",
                "number",
                "um",
                "Largest lumen diameter of an arterial segment (on the optic disc).",
            ),
            Column(
                "max_vein_diameter_um",
                "number",
                "um",
                "Largest lumen diameter of a venous segment (on the optic disc).",
            ),
            Column(
                "shared_edges_left",
                "integer",
                "count",
                "Channels of the growth model that hold an artery and a vein, both wide "
                "enough for a fundus photograph to show, at the end of development: 0 in "
                "nearly every eye, 1 or 2 in about one eye of a hundred.",
            ),
        ),
    ),
    "windows.csv": (
        "One row per eye and field of view. The summaries are computed from the graph "
        "and from the masks.",
        (
            Column("eye_id", "text", "", "Name of the eye."),
            Column("seed", "integer", "", "Seed of the eye."),
            Column(
                "window",
                "text",
                "",
                "Name of the field of view and of its directory under masks/.",
            ),
            Column(
                "centre_x_mm",
                "number",
                "mm",
                "x of the centre of the field, rounded as every number of this table is. "
                "A field about the optic disc is drawn about the centre of the disc at "
                "full precision, which native/vessel_network.json holds (anatomy, disc).",
            ),
            Column("centre_y_mm", "number", "mm", "y of the centre of the field, likewise."),
            Column("side_mm", "number", "mm", "Side of the square field."),
            Column("pixels", "integer", "count", "Pixels per side of its images."),
            Column("pixel_um", "number", "um", "Side of one pixel."),
            Column(
                "vessel_area_fraction",
                "number",
                "fraction",
                "Fraction of the pixels of vessels.png that are vessel. Not a perfusion "
                "density: there is no capillary mesh.",
            ),
            Column(
                "artery_area_fraction",
                "number",
                "fraction",
                "Fraction of pixels that are artery.",
            ),
            Column(
                "vein_area_fraction",
                "number",
                "fraction",
                "Fraction of pixels that are vein. A pixel that is both counts in both.",
            ),
            Column(
                "vessel_length_mm",
                "number",
                "mm",
                "Summed length of the segments whose midpoint lies in the field, from "
                "the graph.",
            ),
            Column("artery_length_mm", "number", "mm", "The same for arteries."),
            Column("vein_length_mm", "number", "mm", "The same for veins."),
            Column(
                "avascular_zone_pixels",
                "integer",
                "count",
                "Pixels of avascular_zone.png that are inside the zone.",
            ),
            Column(
                "avascular_zone_pixels_with_vessel",
                "integer",
                "count",
                "Of those, pixels that are also vessel: how far vessels enter the "
                "planned zone.",
            ),
        ),
    ),
    f"{EYE}/nodes.csv": (
        "The vessel graph: one row per node. Two trees, one arterial and one venous, "
        "each with one root on the optic disc.",
        (
            Column(
                "node",
                "integer",
                "",
                "Id of the node, unique within the eye. Arterial nodes come first.",
            ),
            Column(
                "parent",
                "integer",
                "",
                "Id of the node towards the disc; -1 for the root of a tree. Arterial "
                "blood runs from parent to node, venous blood from node to parent.",
            ),
            Column(
                "x_mm",
                "number",
                "mm",
                "Position: the fovea is the origin, the disc at positive x.",
            ),
            Column("y_mm", "number", "mm", "Position: positive is superior."),
            Column(
                "diameter_um",
                "number",
                "um",
                "Lumen diameter of the segment from the parent to this node; for a root, "
                "the diameter that its flow gives. Within an eye it is a function of "
                "flow and vessel type alone: exactly so in the node table under native/, "
                "and here as far as the rounding of the two columns allows.",
            ),
            Column("vessel_type", "integer", "code", "1 artery, 2 vein."),
            Column(
                "flow_mm2",
                "number",
                "mm^2",
                "Flow through the segment, as the area of tissue that the vessel "
                "supplies (artery) or drains (vein). A relative measure, not a volume "
                "per time.",
            ),
            Column(
                "site",
                "integer",
                "",
                "Index of the tissue site of the growth model at this node; -1 for a "
                "node that was added to give the vessel its course. Of no use outside "
                "the package.",
            ),
        ),
    ),
    f"{EYE}/segments.csv": (
        "The same graph, one row per segment. A segment is a straight piece from a "
        "parent to a node; a vessel between two branch points is a chain of them.",
        (
            Column("node", "integer", "", "Id of the end away from the disc."),
            Column("parent", "integer", "", "Id of the end towards the disc."),
            Column("x0_mm", "number", "mm", "x of the parent end."),
            Column("y0_mm", "number", "mm", "y of the parent end."),
            Column("x1_mm", "number", "mm", "x of the node end."),
            Column("y1_mm", "number", "mm", "y of the node end."),
            Column("length_mm", "number", "mm", "Length of the segment."),
            Column("diameter_um", "number", "um", "Lumen diameter of the segment."),
            Column("vessel_type", "integer", "code", "1 artery, 2 vein."),
            Column(
                "flow_mm2", "number", "mm^2", "Flow through the segment, as in nodes.csv."
            ),
        ),
    ),
    f"{EYE}/avascular_zone_outline.csv": (
        "Outline of the planned foveal avascular zone, one point per degree.",
        (
            Column(
                "angle_deg",
                "integer",
                "degrees",
                "Direction from the fovea, from positive x (towards the disc) through "
                "positive y (superior).",
            ),
            Column(
                "radius_mm",
                "number",
                "mm",
                "Distance of the outline from the fovea in that direction.",
            ),
            Column("x_mm", "number", "mm", "x of the point of the outline."),
            Column("y_mm", "number", "mm", "y of the point of the outline."),
        ),
    ),
}

# The images of a field directory by their file names, with the depth of a pixel and
# the meaning of its values.
IMAGES: dict[str, tuple[str, str]] = {
    "vessels.png": ("8 bit", "0 background, 255 vessel (artery or vein)."),
    "arteries.png": ("8 bit", "0 background, 255 artery."),
    "veins.png": ("8 bit", "0 background, 255 vein."),
    "artery_vein_labels.png": (
        "8 bit",
        "0 background, 1 artery, 2 vein, 3 both (a crossing, or an artery and a vein "
        "side by side within a pixel).",
    ),
    "centrelines.png": (
        "8 bit",
        "Centrelines one pixel wide, with the codes of artery_vein_labels.png: the "
        "pixels that hold the nodes of the graph and, between two nodes, the pixel in "
        "which the segment crosses the middle of each column (of each row, if it runs "
        "more along y). A subset of the vessel pixels. Every pixel of this rule is kept, "
        "so the line has a corner pixel at some nodes and more pixels than a thinned "
        "skeleton.",
    ),
    "diameter_tenth_um.png": (
        "16 bit",
        "Lumen diameter of the widest vessel that touches the pixel, in tenths of a "
        "micrometre (divide by 10); 0 on background. Non-zero exactly where vessels.png "
        "is vessel. Computed from the lumen radius at full precision, so that it can "
        "differ by one unit from ten times a rounded diameter_um of the tables.",
    ),
    "avascular_zone.png": (
        "8 bit",
        "0 outside, 255 inside the planned foveal avascular zone: the pixels whose "
        "centre lies inside its outline. All 0 in a field that does not hold it.",
    ),
    "disc_and_cup.png": (
        "8 bit",
        "0 outside the optic disc, 1 on the disc outside the cup, 2 in the cup, where "
        "it lies on the disc. All 0 in a field that does not hold the disc.",
    ),
}


def other_files(previews: bool = True) -> dict[str, str]:
    """The files of a dataset that are neither tables nor images of a field, by their
    places, with what they hold. The pictures are among them if ``previews`` says so."""
    files = {
        "README.md": "What the dataset is, how it was made and what it does not represent.",
        "DATA_DICTIONARY.md": "This description of every file and column.",
        "data_dictionary.csv": "The same description as a table: file, field, type, "
        "unit, meaning.",
        "windows.json": "The definition of the fields: for each its centre (a landmark "
        "of the eye or a point in mm), its side in mm and its pixels per side.",
        f"{EYE}/native/vessel_network.parquet": "The node table as the package writes "
        "it: columns node, x, y, z (mm; z is 0), parent, radius (mm), vtype, layer (0), "
        "link (-1), flow, site.",
        f"{EYE}/native/vessel_network.json": "Its description: the seed, every "
        "parameter of the model, the landmarks and traits of the eye at full "
        "precision, what the geometry step did, and the version of the package that its "
        f"installation records ({network.NO_VERSION} where it was run without one; where "
        "it was installed in place, the code may be newer than that version).",
    }
    if previews:
        files["overview.png"] = (
            f"The widest field of every eye, of the first {OVERVIEW_EYES} eyes of a "
            "larger dataset, in the colours of the previews."
        )
        files[f"{EYE}/preview.png"] = (
            "The fields of the eye in colour: arteries red, veins blue, both purple, "
            "outline of the avascular zone green, outlines of disc and cup grey. For "
            "looking at, not for measuring."
        )
    return files


def dictionary_rows(previews: bool = True) -> pd.DataFrame:
    """The data dictionary as a table: a row for every column of every table, for
    every image of a field and for every other file."""
    rows = []
    for place, (_, columns) in TABLES.items():
        rows += [
            {
                "file": place,
                "field": column.name,
                "type": column.kind,
                "unit": column.unit,
                "meaning": column.meaning,
            }
            for column in columns
        ]
    for name, (depth, values) in IMAGES.items():
        rows.append(
            {
                "file": f"{FIELD_DIRECTORY}/{name}",
                "field": "pixel value",
                "type": depth,
                "unit": "",
                "meaning": values,
            }
        )
    for place, holds in other_files(previews).items():
        rows.append({"file": place, "field": "", "type": "", "unit": "", "meaning": holds})
    return pd.DataFrame(rows)


def dictionary_markdown(previews: bool = True) -> str:
    """The data dictionary as the text of ``DATA_DICTIONARY.md``."""
    lines = [
        "# Data dictionary",
        "",
        *_wrapped(
            f"Simulated retinal vessels, format version {FORMAT_VERSION} of the dataset. "
            "Lengths are in millimetres on a flat retina and diameters in micrometres; "
            "the fovea is the origin, the optic disc lies at positive x and positive y "
            f"is superior. The numbers of the tables are rounded to {TABLE_DECIMALS} "
            "decimals, the lumen diameters of `nodes.csv` and `segments.csv` to "
            f"{DIAMETER_DECIMALS}; the images are computed from the node table at full "
            "precision (`native/`). `README.md` says how the data were made and what "
            "they do not represent."
        ),
        "",
    ]
    for place, (row, columns) in TABLES.items():
        lines += [f"## `{place}`", "", row, ""]
        lines += ["| Column | Type | Unit | Meaning |", "|---|---|---|---|"]
        lines += [
            f"| `{column.name}` | {column.kind} | {column.unit} | {column.meaning} |"
            for column in columns
        ]
        lines.append("")
    lines += [
        f"## Images in `{FIELD_DIRECTORY}/`",
        "",
        *_wrapped(
            "Single-channel PNG. Row 0 is the superior edge, column 0 the edge of "
            "smallest x. The fields and their pixel sizes are in `windows.csv`. A pixel "
            "is vessel when at least half of it is covered by lumen or it is a pixel of "
            "a centreline; `README.md` has the rule in full."
        ),
        "",
        "| File | Depth | Values |",
        "|---|---|---|",
    ]
    lines += [
        f"| `{name}` | {depth} | {values} |" for name, (depth, values) in IMAGES.items()
    ]
    lines += ["", "## Other files", "", "| File | Content |", "|---|---|"]
    lines += [f"| `{place}` | {holds} |" for place, holds in other_files(previews).items()]
    return "\n".join(lines) + "\n"


def check_dictionary(
    directory: str | Path, awaited: Sequence[str] = (), written: Sequence[str] | None = None
) -> list[str]:
    """Refuse a dataset whose files and data dictionary do not describe each other.

    The eyes and the fields are those of ``eyes.csv`` and ``windows.csv``. Every table
    has to have the columns of ``TABLES`` in their order, every field directory the
    images of ``IMAGES`` at the depths given there, and the dataset the files of
    :func:`other_files`, with its pictures or without, and no file besides. Files that
    are ``awaited`` are still to be written. A :class:`DatasetError` names what does
    not fit.

    ``written`` are the files that the caller wrote, by their places under the
    directory, if it knows them. Then it is these that have to be described. A file
    that something else put into the directory in the meantime (a file manager that
    showed it, say) is not the caller's: it is not held against the dataset, and the
    places of such files are returned, in order. Without ``written`` every file under
    the directory is taken for one of the dataset, and nothing is returned.
    """
    root = Path(directory)
    there = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
    found = (there if written is None else there & set(written)) | set(awaited)
    eyes = _named_in(root, "eyes.csv", "eye_id")
    fields = _named_in(root, "windows.csv", "window")

    def of_every_eye(place: str) -> list[str]:
        return [place.replace(EYE, eye) for eye in eyes] if EYE in place else [place]

    problems, described = [], set()
    for place, (_, columns) in TABLES.items():
        expected = [column.name for column in columns]
        for path in of_every_eye(place):
            described.add(path)
            if path in found:
                has = list(pd.read_csv(root / path, nrows=0).columns)
                if has != expected:
                    problems.append(
                        f"{path} has the columns {has} and the data dictionary {expected}"
                    )
    for name, (depth, _) in IMAGES.items():
        for field in fields:
            place = f"{FIELD_DIRECTORY}/{name}".replace("<field>", field)
            for path in of_every_eye(place):
                described.add(path)
                if path in found and _depth(root / path) != depth:
                    problems.append(
                        f"{path} is {_depth(root / path)} and the data dictionary has "
                        f"{depth}"
                    )
    for place in other_files(previews="overview.png" in found):
        described.update(of_every_eye(place))
    if found - described:
        problems.append(
            f"the data dictionary does not describe the files {sorted(found - described)}"
        )
    if described - found:
        problems.append(
            f"the data dictionary describes the files {sorted(described - found)}, which "
            "are not there"
        )
    if problems:
        raise DatasetError(
            f"The dataset in {root} and its data dictionary do not fit: "
            + "; ".join(problems)
            + "."
        )
    return sorted(there - found)


def _named_in(root: Path, table: str, column: str) -> list[str]:
    """The different entries of one column of a table of a dataset, in their order."""
    if not (root / table).is_file():
        raise DatasetError(f"{root} holds no dataset: it has no {table}.")
    entries = pd.read_csv(root / table, dtype=str)
    if column not in entries:
        raise DatasetError(f"{table} of the dataset in {root} has no column {column!r}.")
    return list(dict.fromkeys(entries[column]))


def _depth(image_path: Path) -> str:
    """The depth of the pixels of an image file, as ``IMAGES`` words it."""
    with Image.open(image_path) as image:
        return {"L": "8 bit", "I;16": "16 bit"}.get(image.mode, f"of mode {image.mode}")


# ----------------------------------------------------------------------------
# the README of a dataset
# ----------------------------------------------------------------------------
def _wrapped(text: str, first: str = "", rest: str = "") -> list[str]:
    return textwrap.wrap(
        text,
        width=88,
        initial_indent=first,
        subsequent_indent=rest,
        break_long_words=False,
        break_on_hyphens=False,
    )


def _counted(number: int, thing: str) -> str:
    return f"{number:,} {thing}" if number == 1 else f"{number:,} {thing}s"


def _span(values: pd.Series, digits: int) -> str:
    low, high = f"{values.min():.{digits}f}", f"{values.max():.{digits}f}"
    return low if low == high else f"{low} to {high}"


def _listed(names: Sequence[str], limit: int = 3) -> str:
    """The first names of a list, in quotes, and how many more there are."""
    shown = ", ".join(repr(name) for name in names[:limit])
    return shown + (f" and {len(names) - limit} more" if len(names) > limit else "")


def _plain(value: Any) -> Any:
    """A parameter value in plain numbers, lists and tuples, so that what ``repr``
    writes of it can be run where there is no NumPy."""
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, (list, tuple)):
        return type(value)(_plain(item) for item in value)
    if isinstance(value, Mapping):
        return {key: _plain(item) for key, item in value.items()}
    return value


def _made_with() -> tuple[str, str]:
    """Two statements of a README: which package wrote the dataset, and what writes
    the same files again.

    The version is named as far as it is known to be that of the code that ran
    (:func:`network.runs_as_installed`), and without its local part, which holds a
    commit in a build between two releases.
    """
    recorded = network.package_version()
    public = recorded.split("+")[0]
    package = "the Python package `vivarium_eye_vessels`"
    in_full = (
        ""
        if public == recorded
        else " `native/vessel_network.json` of every eye has the version in full."
    )
    same_code = (
        "With the same code of the package and the same versions of the libraries it uses"
    )
    if recorded == network.NO_VERSION:
        made = (
            f"Made with {package}, which was run from its source without an "
            "installation and so names no version."
        )
        again = same_code
    elif network.runs_as_installed():
        made = f"Made with {package}, version `{public}`.{in_full}"
        again = "With the same versions of the package and of the libraries it uses"
    else:
        made = (
            f"Made with {package}. Its installation records version `{public}`, but "
            "the package was installed in place or run from another copy of its source, "
            f"so the code that wrote this dataset may be newer than that version.{in_full}"
        )
        again = same_code
    again += (
        ", this makes the same files again on a processor of the same kind. On a "
        "processor with other instructions the numerical library computes some functions "
        "differently in their last digit: the numbers under `native/` then differ in "
        "their last digits, the path of a vessel may be given a node more or less, and a "
        "number of a table or a pixel of an image may differ where it follows from that."
    )
    return made, again


def _how_it_was_made(
    seeds: Sequence[int],
    fields: Sequence[str],
    previews: bool,
    params: Mapping[str, Any] | None,
    geometry_params: Mapping[str, Any] | None,
) -> list[str]:
    """The command, or the call, that makes the dataset again."""
    if not params and not geometry_params:
        command = f"vessel_dataset OUTPUT_DIRECTORY --seeds {seed_text(seeds)}"
        if list(fields) != list(FIELDS):
            command += f" --fields {','.join(fields)}"
        if not previews:
            command += " --no-previews"
        return [
            *_wrapped(
                f"Seeds: {seed_text(seeds)}. Parameters of the model: its defaults. The "
                "command that made the dataset:"
            ),
            "",
            f"    {command}",
        ]
    call = [f'    "OUTPUT_DIRECTORY", "{seed_text(seeds)}",']
    call.append(f"    fields={list(fields)!r}, previews={previews!r},")
    for name, given in (("params", params), ("geometry_params", geometry_params)):
        if given:
            call.append(f"    {name}={_plain(given)!r},")
    return [
        *_wrapped(
            f"Seeds: {seed_text(seeds)}. Parameters of the model: not all are its "
            "defaults. The call that made the dataset:"
        ),
        "",
        "    from vivarium_eye_vessels.retina import dataset",
        "    dataset.write_dataset(",
        *(f"    {line}" for line in call),
        "    )",
    ]


def _zone_entered(windows: pd.DataFrame) -> str:
    """How far vessels enter the planned avascular zone, from ``windows``: in the field
    with the smallest pixels of those that hold the zone in every eye."""
    holding = [
        (float(rows["pixel_um"].iloc[0]), name)
        for name, rows in windows.groupby("window", sort=False)
        if (rows["avascular_zone_pixels"] > 0).all()
    ]
    if not holding:
        return "No field of this dataset holds the zone."
    name = min(holding)[1]
    rows = windows[windows["window"] == name]
    zone, entered = rows["avascular_zone_pixels"], rows["avascular_zone_pixels_with_vessel"]
    start = f"The finished vessels may enter its edge by a little: in the field `{name}`"
    if len(rows) == 1:
        return (
            f"{start}, {int(entered.iloc[0]):,} of the {int(zone.iloc[0]):,} pixels of the "
            "zone are also vessel (`windows.csv` has the counts for every field)."
        )
    smallest, largest = f"{int(zone.min()):,}", f"{int(zone.max()):,}"
    size = smallest if smallest == largest else f"{smallest} to {largest}"
    return (
        f"{start}, where the zone of an eye has {size} pixels, {entered.mean():.1f} of "
        f"them are also vessel in the mean of the eyes and {int(entered.max()):,} at most "
        "(`windows.csv` has the counts for every eye and field)."
    )


def readme_markdown(
    eyes: pd.DataFrame,
    windows: pd.DataFrame,
    previews: bool = True,
    params: Mapping[str, Any] | None = None,
    geometry_params: Mapping[str, Any] | None = None,
) -> str:
    """The text of ``README.md`` for the dataset of the tables ``eyes`` and
    ``windows`` as they are written. Every number in it is computed from them, from
    the definition of the fields or from the constants of this module."""
    seeds = [int(seed) for seed in eyes["seed"]]
    fields = list(dict.fromkeys(windows["window"]))
    count = len(eyes)
    made_with, same_again = _made_with()
    first_eye, first_field = eyes["eye_id"].iloc[0], fields[0]
    half = -(-(SUPERSAMPLE**2) // 2)
    these = "this eye" if count == 1 else "these eyes"

    lines = [f"# Simulated retinal vessels: {_counted(count, 'eye')}", ""]
    lines += _wrapped(
        f"{_counted(count, 'simulated healthy eye')}, in format version {FORMAT_VERSION} "
        "of the dataset. For each eye: the vessel network as a graph with exact calibers "
        "and artery/vein labels, and ground-truth masks computed from that graph in "
        f"{_counted(len(fields), 'field')} of view. Everything is exact by construction: "
        "no human labelled anything."
    )
    lines.append("")
    lines += _wrapped(
        f"{made_with} `DATA_DICTIONARY.md` describes every file and column; "
        "`data_dictionary.csv` holds the same in a table."
    )
    lines.append("")
    lines += _how_it_was_made(seeds, fields, previews, params, geometry_params)
    lines.append("")
    lines += _wrapped(same_again)

    lines += ["", "## What is in it", ""]
    tree = [
        ("eyes.csv", "one row per eye: landmarks, traits, size of the network"),
        ("windows.csv", "one row per eye and field of view: geometry and summary"),
        ("windows.json", "the definition of the fields"),
    ]
    if previews:
        tree.append(("overview.png", "the eyes at a glance"))
    tree.append((f"{EYE}/", ""))
    of_eye = [
        ("nodes.csv", "the vessel graph, one row per node"),
        ("segments.csv", "the same graph, one row per segment (parent to node)"),
        ("avascular_zone_outline.csv", "outline of the planned foveal avascular zone"),
    ]
    if previews:
        of_eye.append(("preview.png", "its fields in colour (arteries red, veins blue)"))
    of_eye += [
        ("masks/<field>/", f"{_counted(len(IMAGES), 'PNG image')} per field, see below"),
        ("native/", "the network as the package itself writes it"),
    ]
    lines += [f"    {name:<30}{holds}".rstrip() for name, holds in tree]
    lines += [f"        {name:<28}{holds}".rstrip() for name, holds in of_eye]

    lines += ["", "The fields:" if len(fields) > 1 else "The field:", ""]
    lines += ["| Field | Centre | Side | Pixels | Pixel size |", "|---|---|---|---|---|"]
    for name in fields:
        field = FIELDS[name]
        centre = (
            {"fovea": "fovea", "disc": "optic disc"}[field.centre]
            if isinstance(field.centre, str)
            else f"({field.centre[0]:g}, {field.centre[1]:g}) mm"
        )
        lines.append(
            f"| `{name}` | {centre} | {field.side_mm:g} mm | {field.pixels} x "
            f"{field.pixels} | {field.pixel_um:g} um |"
        )
    lines.append("")
    lines += _wrapped(
        "The images of a field: " + ", ".join(f"`{name}`" for name in IMAGES) + "."
    )

    lines += ["", "## Coordinates", ""]
    lines += _wrapped(
        "Millimetres on a flat retina. The fovea is the origin, the optic disc lies at "
        f"positive x (its centre at {_span(eyes['disc_x_mm'], 2)} mm in {these}) and "
        "positive y is superior: a right eye as a fundus photograph shows it. In an "
        "image, row 0 is the superior edge and column 0 the edge of smallest x, so the "
        "disc is on the right. Mirror x for a left eye. The centre of the pixel in a "
        "row and a column of an image lies at"
    )
    lines += [
        "",
        "    x_mm = centre_x_mm - side_mm / 2 + (column + 0.5) * pixel_um / 1000",
        "    y_mm = centre_y_mm + side_mm / 2 - (row + 0.5) * pixel_um / 1000",
        "",
    ]
    lines += _wrapped(
        "with `centre_x_mm`, `centre_y_mm`, `side_mm` and `pixel_um` of the field in "
        "`windows.csv`."
    )

    lines += ["", "## What it is good for", ""]
    lines += _wrapped(
        "Testing algorithms whose answer can be checked against the graph: artery/vein "
        "classification, centreline extraction, caliber measurement, tortuosity, "
        "branching and fractal measures, vessel density in a field, location of fovea "
        "and disc. For vessel segmentation the masks are the truth of an image that the "
        "user of the data has to make from them: the dataset holds no image to segment. "
        "The planned avascular zone is a reference region (mask, outline and area) and "
        "not an answer to be found: it cannot be recovered from the masks, whose "
        "vessel-free region about the fovea is much larger (limit 4 below)."
    )

    lines += ["", "## What it is not", "", "Read this before using it for training.", ""]
    limits = [
        "**These are not OCTA images.** The masks are geometry: clean, binary, without "
        "noise, blur, motion artefacts or projection artefacts. No image of a device is "
        "simulated.",
        "**One layer, no capillary mesh.** All vessels lie in one plane. The network "
        "holds arterioles and venules down to a lumen diameter of "
        f"{_span(eyes['min_diameter_um'], 1)} um in {these}, but not the dense capillary "
        "plexuses (superficial, intermediate, deep) that fill an OCTA image. Vessel "
        "density here is therefore far below the perfusion density of a real OCTA slab.",
        "**Healthy eyes only.** No dropout, microaneurysms, neovascularisation or any "
        "other lesion.",
        "**The avascular zone is the planned one.** `avascular_zone.png` is the zone "
        "that the model keeps free while the vessels grow. "
        f"{_zone_entered(windows)} Without capillaries, the area free of vessels in a "
        "mask is much larger than this zone, and is not an avascular zone in the OCTA "
        "sense.",
        "**Realism was judged on fundus photographs, and the eyes can be told from real "
        "ones.** The model was compared with the expert labels of the healthy eyes of "
        "the HRF fundus dataset, as drawings of the vessels that a photograph shows. "
        "Blind panels rated drawings of an earlier state of the model below the labels of "
        "real eyes and took nearly all of them for simulated, and no panel has judged the "
        "eyes as they are now; the judges were AI vision models, not ophthalmologists or "
        "trained graders. In the repository of the package, "
        "`docs/validation.md` has the evidence and `docs/model.md`, section 10, lists "
        "the known differences from real eyes.",
        "**The number of eyes is a choice.** This dataset holds "
        f"{_counted(count, 'eye')}. Any number can be made: one seed is one eye, and the "
        "command takes any seeds.",
    ]
    for number, limit in enumerate(limits, start=1):
        lines += _wrapped(limit, f"{number}. ", "   ")

    lines += ["", "## How the masks were drawn", ""]
    lines += _wrapped(
        "The lumen of a segment is all that lies within its radius of the straight line "
        f"between its two nodes. A pixel is divided into {SUPERSAMPLE} x {SUPERSAMPLE} "
        f"sub-pixels. It is vessel when the centres of at least {half} of the "
        f"{SUPERSAMPLE**2} lie in a lumen, or when it is a pixel of a centreline. The "
        "centreline of a segment is one pixel wide and consists of pixels that its axis "
        "passes through: the pixels that hold its two nodes and, between them, the "
        "pixel in which it crosses the middle of each column, or of each row if it runs "
        "more along y than along x. A vessel thinner than a pixel is therefore drawn "
        "about one pixel wide, and its area in the mask is larger than its true area; "
        "`diameter_tenth_um.png` and the graph give the true diameter. Every pixel of "
        "the rule is kept, so a centreline has a corner pixel at some nodes and more "
        "pixels than a thinned skeleton. Arteries and veins are drawn separately: where "
        "they cross, or lie side by side within a pixel, the pixel carries both labels. "
        "`diameter_tenth_um.png` holds, for every vessel pixel, the diameter of the "
        "widest lumen that holds one of its sub-pixel centres or whose centreline passes "
        "through it. A vessel that leaves a field is cut at its edge."
    )
    lines.append("")
    lines += _wrapped(
        "The images are computed from the node table at its full precision "
        "(`native/vessel_network.parquet`), in a field about its centre at full "
        f"precision. The tables hold rounded numbers: {TABLE_DECIMALS} decimals, and "
        f"{DIAMETER_DECIMALS} for the lumen diameters of `nodes.csv` and `segments.csv`. "
        "The rule applied to the tables therefore gives the images but for a few pixels "
        "at the edges of vessels, and ten times a diameter of the tables can differ "
        "from the diameter image by one unit. `native/vessel_network.json` has the "
        "landmarks of the eye at full precision."
    )
    lines.append("")
    lines += _wrapped(
        "An example dataset that was passed on before the command `vessel_dataset` "
        "existed, which holds a directory `code/` with the script that made it, has the "
        f"same layout and is also format version {FORMAT_VERSION}, but its images of the "
        "vessels are not these: they were drawn with the line routines of an image "
        "library, which put the centrelines towards row 0 and column 0 of where the "
        "vessels run and made the width of a lumen depend on its direction."
    )

    lines += [
        "",
        "## Reading the files",
        "",
        "```python",
        "import numpy as np, pandas as pd",
        "from PIL import Image",
        "",
        f'nodes = pd.read_csv("{first_eye}/nodes.csv")',
        f'field = "{first_eye}/masks/{first_field}/"',
        'labels = np.asarray(Image.open(field + "artery_vein_labels.png"))',
        f"artery, vein = (labels & {ARTERY}) > 0, (labels & {VEIN}) > 0",
        'diameter_um = np.asarray(Image.open(field + "diameter_tenth_um.png")) / 10',
        "```",
        "",
    ]
    lines += _wrapped(
        "With the package installed, `vivarium_eye_vessels.retina.network.load_network("
        f'"{first_eye}/native/vessel_network.parquet")` gives the node table with its '
        "metadata."
    )
    return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------
# writing
# ----------------------------------------------------------------------------
def _write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def _write_table(table: pd.DataFrame, path: Path) -> None:
    table.to_csv(path, index=False, lineterminator="\n")


def _write_image(image: np.ndarray | Image.Image, path: Path) -> None:
    picture = image if isinstance(image, Image.Image) else Image.fromarray(image)
    picture.save(path)


def read_image(path: str | Path) -> np.ndarray:
    """The pixels of an image of a dataset: 8 or 16 bit, as its file holds them."""
    with Image.open(path) as image:
        return np.array(image)


class _Files:
    """The files that a run writes under the directory of a dataset. Every path is asked
    for here, so that the run knows afterwards which of the files there are its own."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.written: list[str] = []

    def path(self, *parts: str) -> Path:
        """Where a file is about to be written; the directory for it is made."""
        path = self.root.joinpath(*parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.written.append(path.relative_to(self.root).as_posix())
        return path


def unfinished(state: Mapping[str, Any]) -> str:
    """Why the eye of a growth state is no finished eye; nothing if it is one.

    An eye is finished when its development is complete and was not ended by the step
    limit of the growth engine (``max_steps``), which stops development whatever its
    state. The engine calls that complete as well, but the retina may then not be
    vascularised.
    """
    if not state["done"]:
        return f"its development is not complete at step {state['step']}"
    limit = state["params"]["max_steps"]
    if state["step"] >= limit:
        return (
            f"its development was ended by the step limit of the growth engine (max_steps "
            f"= {limit}) on day {state['time_days']:g}, which may be before its retina was "
            "vascularised"
        )
    return ""


def _require_finished(eye_id: str, state: Mapping[str, Any]) -> None:
    reason = unfinished(state)
    if reason:
        raise DatasetError(
            f"{eye_id} is not a finished eye: {reason}. A dataset holds finished eyes: "
            "leave the seed out, or give the growth engine more steps."
        )


def write_eye(
    eye_directory: str | Path,
    state: Mapping[str, Any],
    nodes: pd.DataFrame,
    fields: str | Sequence[str] | None = None,
    previews: bool = True,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Write the files of one finished eye to its directory.

    ``state`` is the growth state of the eye and ``nodes`` its node table with the
    provenance of :func:`network.vessel_network`. Returned are the row of the eye for
    ``eyes.csv`` and its rows for ``windows.csv``, one per field, all of them without
    the name and the seed of the eye. An eye that is not finished (:func:`unfinished`)
    is refused with a :class:`DatasetError` before anything is written.
    """
    directory = Path(eye_directory)
    files = _Files(directory.parent)
    return _write_eye(files, directory.name, state, nodes, field_list(fields), previews)


def _write_eye(
    files: _Files,
    eye_id: str,
    state: Mapping[str, Any],
    nodes: pd.DataFrame,
    names: Sequence[str],
    previews: bool,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """:func:`write_eye` for the eye ``eye_id`` of the dataset of ``files``, in the
    fields ``names``."""
    _require_finished(eye_id, state)
    anatomy = state["anat"]
    native = files.path(eye_id, "native", "vessel_network.parquet")
    _, description = network.save_network(nodes, native)
    files.path(eye_id, "native", description.name)
    segments = network.segments(nodes)
    _write_table(node_table(nodes), files.path(eye_id, "nodes.csv"))
    _write_table(segment_table(segments), files.path(eye_id, "segments.csv"))
    _write_table(zone_outline(anatomy), files.path(eye_id, "avascular_zone_outline.csv"))

    summaries, pictures = [], []
    for name in names:
        field = FIELDS[name]
        # about the centre at full precision; windows.csv has it rounded
        centre = field.centre_in(anatomy)
        images = field_images(segments, anatomy, centre, field.side_mm, field.pixels)
        for file_name, image in images.items():
            _write_image(image, files.path(eye_id, "masks", name, file_name))
        summaries.append(
            {"window": name, **field_summary(images, segments, centre, field.side_mm)}
        )
        if previews:
            pictures.append((f"{eye_id}  {name}", field_preview(images)))
    if previews:
        sheet = preview_sheet(pictures, len(pictures))
        _write_image(sheet, files.path(eye_id, "preview.png"))
    return eye_summary(state, nodes), summaries


def overview(directory: str | Path, eye_ids: Sequence[str], field: str) -> Image.Image:
    """One field of several eyes of a dataset side by side, from the images of its
    masks, in the colours of the previews."""
    pictures = []
    for eye_id in eye_ids:
        masks = Path(directory) / eye_id / "masks" / field
        images = {
            name: read_image(masks / name)
            for name in ("artery_vein_labels.png", "avascular_zone.png", "disc_and_cup.png")
        }
        pictures.append((eye_id.replace("_", " "), field_preview(images, OVERVIEW_PIXELS)))
    return preview_sheet(pictures, OVERVIEW_COLUMNS)


def write_dataset(
    output_directory: str | Path,
    seeds: str | int | Sequence[int] = DEFAULT_SEEDS,
    fields: str | Sequence[str] | None = None,
    previews: bool = True,
    params: Mapping[str, Any] | None = None,
    geometry_params: Mapping[str, Any] | None = None,
) -> dict[str, pd.DataFrame]:
    """Grow the eyes of ``seeds`` and write them to ``output_directory`` as a dataset.

    ``seeds`` and ``fields`` are read by :func:`seed_list` and :func:`field_list`:
    ``"2001-2004,2010"`` or a sequence of whole numbers, and names of ``FIELDS`` (all
    of them if None). The eyes are written in the order of ``seeds``. The directory
    must not exist yet or be empty. ``previews`` adds the colour pictures,
    ``preview.png`` of every eye and ``overview.png``. ``params`` and
    ``geometry_params`` override parameters of the growth engine and of the vessel
    geometry, as in :func:`network.generate`; the README of the dataset then says so.

    What is wrong with the arguments is a ``ValueError``, raised before anything is
    grown or written; a directory that cannot be made or written to is among it
    (:func:`prepared_directory`). A dataset that would not be what its documents say
    is a :class:`DatasetError`, and its README is not written: an eye whose
    development the step limit of the growth engine ended (:func:`unfinished`), which
    is refused when it has been grown and before anything of it is written, and files
    that do not fit the data dictionary (:func:`check_dictionary`). A file that
    something else puts into the directory in the meantime does not stop the dataset;
    it is named in a note on the error stream when the dataset is finished.

    Returned are the tables ``eyes`` and ``windows`` as they were written. The same
    arguments give the same files.
    """
    numbers, names = seed_list(seeds), field_list(fields)
    params, geometry_params = dict(params or {}), dict(geometry_params or {})
    plexus.parameters(params)
    geometry.parameters(geometry_params)
    directory = prepared_directory(output_directory)
    files = _Files(directory)

    eye_rows, window_rows = [], []
    for seed in numbers:
        start = time.time()
        named = {"eye_id": f"eye_{seed}", "seed": seed}
        state = plexus.run(seed, params)
        _require_finished(named["eye_id"], state)
        nodes = network.vessel_network(state, seed, geometry_params)
        of_eye, of_fields = _write_eye(files, named["eye_id"], state, nodes, names, previews)
        eye_rows.append({**named, **of_eye})
        window_rows += [{**named, **of_field} for of_field in of_fields]
        click.echo(
            f"{named['eye_id']}: {of_eye['nodes']:,} nodes, "
            f"{of_eye['artery_length_mm'] + of_eye['vein_length_mm']:,.0f} mm of vessels "
            f"({time.time() - start:.0f} s)"
        )

    eyes = pd.DataFrame(eye_rows).round(TABLE_DECIMALS)
    windows = pd.DataFrame(window_rows).round(TABLE_DECIMALS)
    _write_table(eyes, files.path("eyes.csv"))
    _write_table(windows, files.path("windows.csv"))
    definitions = {
        name: [FIELDS[name].centre, FIELDS[name].side_mm, FIELDS[name].pixels]
        for name in names
    }
    _write_text(files.path("windows.json"), json.dumps(definitions, indent=2) + "\n")
    if previews:
        widest = max(names, key=lambda name: FIELDS[name].side_mm)
        shown = list(eyes["eye_id"])[:OVERVIEW_EYES]
        _write_image(overview(directory, shown, widest), files.path("overview.png"))
    _write_text(files.path("DATA_DICTIONARY.md"), dictionary_markdown(previews))
    _write_table(dictionary_rows(previews), files.path("data_dictionary.csv"))
    # the README is written last: a dataset that does not fit its dictionary has none
    not_ours = check_dictionary(directory, awaited=["README.md"], written=files.written)
    readme = readme_markdown(eyes, windows, previews, params, geometry_params)
    _write_text(files.path("README.md"), readme)
    if not_ours:
        click.echo(
            f"Note: {directory} also holds {_listed(not_ours)}, which the dataset did not "
            "write and its data dictionary does not describe.",
            err=True,
        )
    return {"eyes": eyes, "windows": windows}


# ----------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------
@click.command()
@click.argument("output_directory", type=click.Path(file_okay=False, path_type=Path))
@click.option(
    "--seeds",
    default=DEFAULT_SEEDS,
    show_default=True,
    help="Seeds of the eyes: whole numbers from 0 up and ranges of them, separated by "
    "commas, such as 2001-2004,2010.",
)
@click.option(
    "--fields",
    default=",".join(FIELDS),
    show_default=True,
    help="Fields of view to draw, separated by commas.",
)
@click.option(
    "--no-previews",
    is_flag=True,
    help="Leave out the colour pictures: preview.png of every eye and overview.png.",
)
def main(output_directory: Path, seeds: str, fields: str, no_previews: bool) -> None:
    """Grow one eye per seed and write them to OUTPUT_DIRECTORY as a dataset for testing
    image-analysis algorithms: the vessel graph of every eye as tables, and exact masks
    of its vessels in square fields of view. OUTPUT_DIRECTORY must not exist yet or be
    empty."""
    try:
        numbers, names = seed_list(seeds), field_list(fields)
        prepared_directory(output_directory)
    except ValueError as error:
        raise click.UsageError(str(error)) from None
    try:
        written = write_dataset(output_directory, numbers, names, previews=not no_previews)
    except UnusableDirectory as error:
        # something put a file there after the check above and before the eyes
        raise click.UsageError(str(error)) from None
    except DatasetError as error:
        raise click.ClickException(str(error)) from None
    click.echo(
        f"Wrote {_counted(len(written['eyes']), 'eye')} in "
        f"{_counted(len(names), 'field')} to {output_directory}"
    )


if __name__ == "__main__":
    main()
