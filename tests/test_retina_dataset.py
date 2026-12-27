"""The dataset of simulated eyes: how a field is drawn, what a dataset holds and what the
command refuses.

How a field is drawn is checked on hand-made vessels in fields of a few pixels, where
every pixel can be said beforehand, and on random vessels against the rule of the masks
applied to one pixel after the other. What a dataset holds is read back from the files
of small datasets of coarse eyes, which the module writes once: every summary is
computed again from the files, and the images are compared with the rule applied to the
graph that lies beside them. The texts that a recipient computes with are used as they
are written: the formulas and the lines of code of the README are run, and the codes,
units and divisors of the data dictionary are read from its sentences and held against
the data. What the writing of a dataset does with its eyes, whatever they are, is
checked with eyes made by hand in place of grown ones. Nothing here needs an eye of the
default resolution.
"""

import errno
import json
import math
import os
import re
import runpy
import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd
import pytest
from click.testing import CliRunner
from PIL import Image
from scipy import ndimage
from skimage.morphology import thin

from vivarium_eye_vessels.retina import ARTERY, VEIN, dataset, geometry, network, plexus

REPOSITORY = Path(__file__).resolve().parent.parent
# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
assert set(COARSE_PLEXUS) <= set(plexus.PARAMS), "the engine no longer has these parameters"
# not in ascending order: a dataset holds its eyes in the order in which they were asked for
SEEDS = [4, 3]
# The rule of the masks, as the tests state it: sub-pixels a side, and the share of
# them whose centre has to lie in a lumen.
SUB = 4
HALF = 0.5
BOTH = ARTERY + VEIN
# A field of 8 x 8 pixels of 1 mm about the fovea: pixel (row, column) reaches from
# x = column - 4 to column - 3 and from y = 4 - row down to 3 - row.
SMALL = ((0.0, 0.0), 8.0, 8)


# ----------------------------------------------------------------------------
# vessels made by hand, and the rule applied to one pixel after the other
# ----------------------------------------------------------------------------
def vessel(
    points: Sequence[Tuple[float, float]], diameter_um: float, vessel_type: int = ARTERY
) -> pd.DataFrame:
    """The segments of an unbranched vessel through ``points`` (mm)."""
    points = np.asarray(points, dtype=float)
    start, end = points[:-1], points[1:]
    return pd.DataFrame(
        {
            "x0": start[:, 0],
            "y0": start[:, 1],
            "x1": end[:, 0],
            "y1": end[:, 1],
            "length": np.hypot(*(end - start).T),
            "radius": diameter_um / 2000.0,
            "vtype": vessel_type,
        }
    )


def together(*vessels: pd.DataFrame) -> pd.DataFrame:
    return pd.concat(vessels, ignore_index=True)


def picture(*rows: str) -> np.ndarray:
    """A mask written out: '#' is a pixel that is set."""
    return np.array([[cell == "#" for cell in row] for row in rows])


def distances(points: np.ndarray, start: np.ndarray, end: np.ndarray) -> np.ndarray:
    """Distance (mm) of every point (m, 2) from every straight line between ``start``
    (n, 2) and ``end`` (n, 2): shape (m, n)."""
    along = end - start
    length = np.hypot(along[:, 0], along[:, 1])
    unit = along / np.where(length > 0, length, 1.0)[:, None]
    offset = points[:, None, :] - start[None, :, :]
    position = np.clip((offset * unit[None]).sum(axis=2), 0.0, length[None, :])
    nearest = start[None] + position[..., None] * unit[None]
    return np.hypot(
        points[:, None, 0] - nearest[..., 0], points[:, None, 1] - nearest[..., 1]
    )


def axis_pixels(
    start: Sequence[float],
    end: Sequence[float],
    left: float,
    top: float,
    size: float,
    pixels: int,
) -> Set[Tuple[int, int]]:
    """The centreline pixels (row, column) of one segment, by their definition: the
    pixels that hold its ends, and the pixel in which it crosses the middle of every
    column, or of every row if it runs more along the rows."""
    c0, r0 = (start[0] - left) / size, (top - start[1]) / size
    c1, r1 = (end[0] - left) / size, (top - end[1]) / size
    cells = {(math.floor(r0), math.floor(c0)), (math.floor(r1), math.floor(c1))}
    if abs(c1 - c0) >= abs(r1 - r0):
        for column in range(pixels):
            if c0 != c1 and min(c0, c1) <= column + 0.5 <= max(c0, c1):
                share = (column + 0.5 - c0) / (c1 - c0)
                cells.add((math.floor(r0 + share * (r1 - r0)), column))
    else:
        for row in range(pixels):
            if min(r0, r1) <= row + 0.5 <= max(r0, r1):
                share = (row + 0.5 - r0) / (r1 - r0)
                cells.add((row, math.floor(c0 + share * (c1 - c0))))
    return {
        (row, column) for row, column in cells if 0 <= row < pixels and 0 <= column < pixels
    }


def by_the_rule(
    segments: pd.DataFrame,
    centre: Tuple[float, float],
    side_mm: float,
    pixels: int,
    rows: Optional[Iterable[int]] = None,
    columns: Optional[Iterable[int]] = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Labels, centrelines and lumen diameters (tenths of a micrometre) of the pixels
    ``rows`` x ``columns`` of a field, by the rule of the masks applied to one pixel
    after the other: slow, and written from the rule alone."""
    rows = list(range(pixels) if rows is None else rows)
    columns = list(range(pixels) if columns is None else columns)
    size = side_mm / pixels
    left, top = centre[0] - side_mm / 2, centre[1] + side_mm / 2
    # the segments that can reach these pixels
    radius = segments["radius"].to_numpy()
    x, y = segments[["x0", "x1"]].to_numpy(), segments[["y0", "y1"]].to_numpy()
    near = (
        (x.max(axis=1) + radius >= left + min(columns) * size)
        & (x.min(axis=1) - radius <= left + (max(columns) + 1) * size)
        & (y.min(axis=1) - radius <= top - min(rows) * size)
        & (y.max(axis=1) + radius >= top - (max(rows) + 1) * size)
    )
    reaching = segments[near]
    start = reaching[["x0", "y0"]].to_numpy()
    end = reaching[["x1", "y1"]].to_numpy()
    radius, kind = reaching["radius"].to_numpy(), reaching["vtype"].to_numpy()
    tenth_um = np.round(20000.0 * radius).astype(int)
    through = [axis_pixels(a, b, left, top, size, pixels) for a, b in zip(start, end)]

    shape = (len(rows), len(columns))
    labels, lines, diameter = (np.zeros(shape, dtype=int) for _ in range(3))
    offsets = (np.arange(SUB) + 0.5) / SUB
    for i, row in enumerate(rows):
        for j, column in enumerate(columns):
            centres = np.array(
                [
                    (left + (column + u) * size, top - (row + v) * size)
                    for v in offsets
                    for u in offsets
                ]
            )
            in_lumen = distances(centres, start, end) <= radius[None, :]
            on_axis = np.array([(row, column) in cells for cells in through], dtype=bool)
            for vessel_type in (ARTERY, VEIN):
                of_type = kind == vessel_type
                covered = in_lumen[:, of_type].any(axis=1).mean()
                on_centreline = bool(on_axis[of_type].any())
                if on_centreline:
                    lines[i, j] |= vessel_type
                if covered >= HALF or on_centreline:
                    labels[i, j] |= vessel_type
                    touching = of_type & (in_lumen.any(axis=0) | on_axis)
                    diameter[i, j] = max(diameter[i, j], tenth_um[touching].max())
    return labels, lines, diameter


def drawn(
    segments: pd.DataFrame, centre: Tuple[float, float], side_mm: float, pixels: int
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """What the module draws, in the form of :func:`by_the_rule`."""
    images = dataset.rasterise(segments, centre, side_mm, pixels)
    artery, vein = images[ARTERY], images[VEIN]
    labels = ARTERY * artery.mask.astype(int) + VEIN * vein.mask.astype(int)
    lines = ARTERY * artery.centreline.astype(int) + VEIN * vein.centreline.astype(int)
    return labels, lines, np.maximum(artery.tenth_um, vein.tenth_um).astype(int)


def passes_through(start: np.ndarray, end: np.ndarray, row: int, column: int) -> bool:
    """Whether the straight line from ``start`` to ``end`` (column, row, in pixels)
    meets the pixel (row, column), its edges included."""
    low, high = np.minimum(start, end), np.maximum(start, end)
    if high[0] < column or low[0] > column + 1 or high[1] < row or low[1] > row + 1:
        return False
    corners = np.array(
        [(column + dc, row + dr) for dc in (0, 1) for dr in (0, 1)], dtype=float
    )
    along = end - start
    side = along[0] * (corners[:, 1] - start[1]) - along[1] * (corners[:, 0] - start[0])
    return bool(side.min() <= 1e-12 and side.max() >= -1e-12)


def test_the_checks_notice_what_they_look_for() -> None:
    assert dataset.SUPERSAMPLE == SUB
    # a lumen of 1 mm about y = 0.2 holds three of the four sub-rows of row 3, one of row 4
    wide = vessel([(-10.0, 0.2), (10.0, 0.2)], 1000.0)
    labels, lines, diameter = by_the_rule(wide, *SMALL)
    assert np.array_equal(labels[:, 0], [0, 0, 0, ARTERY, 0, 0, 0, 0])
    assert np.array_equal(lines, labels) and set(np.unique(diameter)) == {0, 10000}
    start, end = np.array([0.5, 0.5]), np.array([2.5, 1.5])
    assert passes_through(start, end, 0, 0) and passes_through(start, end, 1, 2)
    assert passes_through(start, end, 0, 1) and passes_through(start, end, 1, 1)
    assert not passes_through(start, end, 1, 0) and not passes_through(start, end, 0, 2)
    assert not passes_through(start, end, 1, 3)
    far = distances(
        np.array([[0.0, 3.0], [5.0, 0.0]]), np.array([[0.0, 0.0]]), np.array([[1.0, 0.0]])
    )
    assert far[:, 0].tolist() == [3.0, 4.0]
    # in a square of 2 mm: a segment inside, one that the edge cuts once and one that it
    # cuts twice, one outside, one beside the square and a point
    ends = pd.DataFrame(
        {
            "x0": [0.0, 0.5, -3.0, 2.0, 1.5, 0.2],
            "y0": [0.0, 0.0, 0.5, 2.0, -3.0, 0.2],
            "x1": [0.5, 2.5, 3.0, 3.0, 1.5, 0.2],
            "y1": [0.5, 0.0, 0.5, 3.0, 3.0, 0.2],
        }
    )
    inside, cut_by_the_edge = clipped_length(ends, (0.0, 0.0), 2.0)
    assert inside == pytest.approx(math.hypot(0.5, 0.5) + 0.5 + 2.0)
    assert cut_by_the_edge == pytest.approx(2.0 + 6.0)
    assert nearest(np.array([3.0, 1.0, 2.0]), np.array([1.4, 2.9, 0.0]))[0].tolist() == [
        1,
        0,
        1,
    ]


# ----------------------------------------------------------------------------
# seeds and fields
# ----------------------------------------------------------------------------
def test_seeds_are_numbers_and_ranges_of_numbers() -> None:
    assert dataset.seed_list("2001-2004,2010") == [2001, 2002, 2003, 2004, 2010]
    assert dataset.seed_list(" 9 , 3-5,, 0") == [9, 3, 4, 5, 0]
    assert dataset.seed_list("7-7") == [7]
    assert dataset.seed_list([5, np.int64(2)]) == [5, 2]
    assert dataset.seed_list(11) == [11]
    assert dataset.seed_list(dataset.DEFAULT_SEEDS) == list(range(2001, 2013))
    assert dataset.seed_list(str(10**250)) == [10**250]  # the engine takes any whole number
    for seeds in ([3, 4, 5, 9], [9, 3, 4, 2, 1], [7], list(range(2001, 2013))):
        assert dataset.seed_list(dataset.seed_text(seeds)) == seeds
    assert dataset.seed_text([3, 4, 5, 9]) == "3-5,9"
    assert dataset.seed_text(range(2001, 2013)) == "2001-2012"


@pytest.mark.parametrize(
    "seeds, named",
    [
        ("2001,abc", "'abc'"),
        ("5-3", "'5-3'"),
        ("-1", "'-1'"),
        ("1.5", "'1.5'"),
        ("1-2-3", "'1-2-3'"),
        ("4-", "'4-'"),
        ("1e3", "'1e3'"),
        ("\N{SUPERSCRIPT TWO}", "'\N{SUPERSCRIPT TWO}'"),
        ("7,3,7", "Seed 7 is named twice"),
        ("1-3,2", "Seed 2 is named twice"),
        ("", "at least one seed"),
        (" , ", "at least one seed"),
        ([], "at least one seed"),
        ([1.5], "1.5"),
        ([True], "True"),
        ([-3], "-3"),
        (["8"], "'8'"),
        ("0-100000", "at most 100,000 eyes"),
        ("9" * 252, "at most 251 digits"),
        ([10**251], "at most 251 digits"),
    ],
)
def test_what_is_no_seed_is_refused_by_name(seeds: Any, named: str) -> None:
    with pytest.raises(ValueError) as refusal:
        dataset.seed_list(seeds)
    assert named in str(refusal.value)


def test_fields_are_chosen_by_name_and_keep_their_order() -> None:
    assert list(dataset.FIELDS) == [
        "macula_3x3mm",
        "macula_6x6mm",
        "disc_4p5x4p5mm",
        "posterior_12x12mm",
    ]
    assert dataset.field_list() == list(dataset.FIELDS)
    assert dataset.field_list("posterior_12x12mm, macula_3x3mm") == [
        "macula_3x3mm",
        "posterior_12x12mm",
    ]
    assert dataset.field_list(["disc_4p5x4p5mm"]) == ["disc_4p5x4p5mm"]
    with pytest.raises(ValueError, match="Unknown field 'fovea'.*macula_3x3mm"):
        dataset.field_list("macula_3x3mm,fovea")
    with pytest.raises(ValueError, match="'macula_6x6mm' is named twice"):
        dataset.field_list(["macula_6x6mm", "macula_6x6mm"])
    for nothing in ("", " , ", []):
        with pytest.raises(ValueError, match="at least one field"):
            dataset.field_list(nothing)
    # the definitions of format version 1
    sizes = {name: (field.side_mm, field.pixels) for name, field in dataset.FIELDS.items()}
    assert sizes == {
        "macula_3x3mm": (3.0, 600),
        "macula_6x6mm": (6.0, 600),
        "disc_4p5x4p5mm": (4.5, 600),
        "posterior_12x12mm": (12.0, 1200),
    }
    assert [field.pixel_um for field in dataset.FIELDS.values()] == [5.0, 10.0, 7.5, 10.0]
    landmarks = {"fovea": np.zeros(2), "disc": np.array([4.6, 0.4])}
    centres = [field.centre_in(landmarks) for field in dataset.FIELDS.values()]
    assert centres == [(0.0, 0.0), (0.0, 0.0), (4.6, 0.4), (2.4, 0.0)]


# ----------------------------------------------------------------------------
# pixels and millimetres
# ----------------------------------------------------------------------------
def test_row_0_is_superior_and_column_0_has_the_smallest_x() -> None:
    x, y = dataset.pixel_centres((2.4, -1.0), 12.0, 6)
    assert x.shape == y.shape == (6, 6)
    for row in range(6):
        for column in range(6):
            assert x[row, column] == pytest.approx(-3.6 + (column + 0.5) * 2.0)
            assert y[row, column] == pytest.approx(5.0 - (row + 0.5) * 2.0)
    assert x[0, 0] < x[0, 5] and y[0, 0] > y[5, 0]


def test_a_vessel_is_drawn_in_the_pixels_it_runs_through() -> None:
    """Both axes, and to the pixel: the ends lie a quarter of a pixel from an edge, so
    that a shift by half a pixel either way puts one of them into another pixel."""
    along_x = vessel([(-3.75, 3.25), (-0.25, 3.25)], 50.0, ARTERY)
    along_y = vessel([(2.25, -0.75), (2.25, -3.25)], 50.0, VEIN)
    images = dataset.rasterise(together(along_x, along_y), *SMALL)
    assert np.array_equal(
        images[ARTERY].mask,
        picture(
            "####....",
            "........",
            "........",
            "........",
            "........",
            "........",
            "........",
            "........",
        ),
    )
    assert np.array_equal(
        images[VEIN].mask,
        picture(
            "........",
            "........",
            "........",
            "........",
            "......#.",
            "......#.",
            "......#.",
            "......#.",
        ),
    )
    # a lumen wider than a pixel lies where its vessel does: 2 mm about x = 1 and about
    # y = -2, which are columns 4 and 5 (the artery) and rows 5 and 6 (the vein), each
    # with a round end that fills more than half of the pixels beyond its last node
    wide = together(
        vessel([(1.0, 9.0), (1.0, -1.0)], 2000.0, ARTERY),
        vessel([(-9.0, -2.0), (-2.0, -2.0)], 2000.0, VEIN),
    )
    images = dataset.rasterise(wide, *SMALL)
    assert np.array_equal(
        images[ARTERY].mask,
        picture(
            "....##..",
            "....##..",
            "....##..",
            "....##..",
            "....##..",
            "....##..",
            "........",
            "........",
        ),
    )
    assert np.array_equal(
        images[VEIN].mask,
        picture(
            "........",
            "........",
            "........",
            "........",
            "........",
            "###.....",
            "###.....",
            "........",
        ),
    )


def test_a_pixel_is_vessel_when_half_of_it_is_lumen() -> None:
    def rows_of(y: float, diameter_um: float) -> List[int]:
        """The rows that a vessel along y, right across the field, makes vessel."""
        mask = dataset.rasterise(vessel([(-10.0, y), (10.0, y)], diameter_um), *SMALL)[
            ARTERY
        ].mask
        assert (mask == mask[:, :1]).all()
        return np.flatnonzero(mask[:, 0]).tolist()

    # the axis on the edge between rows 3 and 4: a lumen of 1 mm holds two of the four
    # sub-rows of either, which is half; the centreline is in row 4 alone
    assert rows_of(0.0, 1000.0) == [3, 4]
    on_edge = dataset.rasterise(vessel([(-10.0, 0.0), (10.0, 0.0)], 1000.0), *SMALL)[ARTERY]
    assert np.flatnonzero(on_edge.centreline[:, 0]).tolist() == [4]
    # 0.6 mm holds one sub-row of either: no pixel is half lumen, the centreline stays
    assert rows_of(0.0, 600.0) == [4]
    # 1.4 mm holds three sub-rows of either, 2.4 mm all four and one of the next rows,
    # 3 mm two of the next rows, which is half of them
    assert rows_of(0.0, 1400.0) == [3, 4]
    assert rows_of(0.0, 2400.0) == [3, 4]
    assert rows_of(0.0, 3000.0) == [2, 3, 4, 5]
    # the axis in row 3: 1 mm about y = 0.2 holds three sub-rows of row 3 and one of row 4
    assert rows_of(0.2, 1000.0) == [3]
    assert rows_of(0.2, 1200.0) == [3, 4]  # 0.2 - 0.6 = -0.4 holds two sub-rows of row 4

    # and across: about x = 0, the edge between columns 3 and 4
    upright = dataset.rasterise(vessel([(0.0, 10.0), (0.0, -10.0)], 1000.0), *SMALL)[ARTERY]
    assert np.flatnonzero(upright.mask[0]).tolist() == [3, 4]
    assert np.flatnonzero(upright.centreline[0]).tolist() == [4]
    narrow = dataset.rasterise(vessel([(0.0, 10.0), (0.0, -10.0)], 600.0), *SMALL)[ARTERY]
    assert np.flatnonzero(narrow.mask[0]).tolist() == [4]


def test_a_thin_vessel_is_one_pixel_wide() -> None:
    """A lumen of a tenth of a pixel covers half of no pixel: the vessel is its
    centreline, one pixel in every column that it crosses."""
    thin = vessel([(-3.75, 3.25), (2.75, 1.25)], 100.0, VEIN)
    vein = dataset.rasterise(thin, *SMALL)[VEIN]
    expected = picture(
        "#.......",
        ".###....",
        "....###.",
        "........",
        "........",
        "........",
        "........",
        "........",
    )
    assert np.array_equal(vein.mask, expected)
    assert np.array_equal(vein.centreline, expected)
    assert np.array_equal(vein.tenth_um, 1000 * expected)
    assert not dataset.rasterise(thin, *SMALL)[ARTERY].mask.any()
    # steeper than 45 degrees it is one pixel in every row
    steep = vessel([(-1.75, 3.75), (0.75, -3.25)], 100.0)
    mask = dataset.rasterise(steep, *SMALL)[ARTERY].mask
    assert (mask.sum(axis=1) == 1).all()
    assert np.flatnonzero(mask[0]).tolist() == [2] and np.flatnonzero(mask[7]).tolist() == [4]
    # a vessel of no length is the pixel of its place
    point = dataset.rasterise(vessel([(1.5, 2.5), (1.5, 2.5)], 100.0), *SMALL)[ARTERY]
    assert np.argwhere(point.mask).tolist() == [[1, 5]]


def test_a_pixel_holds_the_diameter_of_the_widest_lumen_that_touches_it() -> None:
    thin = vessel([(-3.5, 2.5), (3.5, 2.5)], 100.0, VEIN)  # along row 1
    full = vessel([(-9.0, -2.5), (9.0, -2.5)], 1000.0, VEIN)  # 1 mm: all of row 6
    wide = vessel([(0.5, 10.0), (0.5, -10.0)], 1500.0, VEIN)  # 1.5 mm about x = 0.5
    vein = dataset.rasterise(together(thin, full, wide), *SMALL)[VEIN]
    # the wide lumen reaches from x = -0.25 to 1.25: all of column 4 and a quarter of
    # columns 3 and 5, which are vessel only where another vessel makes them so
    assert np.array_equal(vein.mask[0], picture("....#...")[0])
    assert vein.mask[1].all() and vein.mask[6].all()
    assert vein.tenth_um[0].tolist() == [0, 0, 0, 0, 15000, 0, 0, 0]
    # there the wide lumen touches the pixel of a centreline, and a pixel that a
    # narrower lumen fills: both hold the wide diameter
    assert vein.tenth_um[1].tolist() == [1000, 1000, 1000, 15000, 15000, 15000, 1000, 1000]
    assert vein.tenth_um[6].tolist() == [10000] * 3 + [15000] * 3 + [10000] * 2
    # in whatever order the vessels come
    again = dataset.rasterise(together(wide, full, thin), *SMALL)[VEIN]
    assert np.array_equal(again.tenth_um, vein.tenth_um)
    # each type has its own diameters; the image of a field holds the wider of the two
    artery = vessel([(-3.5, -1.5), (3.5, -1.5)], 300.0, ARTERY)  # along row 5
    both = dataset.rasterise(together(thin, wide, artery), *SMALL)
    assert both[ARTERY].tenth_um[5].tolist() == [3000] * 8
    assert both[VEIN].tenth_um[5].tolist() == [0, 0, 0, 0, 15000, 0, 0, 0]
    # two vessels of one type that are too thin to hold a sub-pixel centre: one along
    # row 1, between the centres, and a thinner one that begins on it and runs down
    # column 4. The pixel of both centrelines has the diameter of the wider one.
    wider = vessel([(-3.5, 2.25), (3.5, 2.25)], 200.0, VEIN)
    thinner = vessel([(0.25, 2.4), (0.25, -3.5)], 100.0, VEIN)
    for pair in ((wider, thinner), (thinner, wider)):
        shared = dataset.rasterise(together(*pair), *SMALL)[VEIN]
        assert shared.tenth_um[1].tolist() == [2000] * 8
        assert shared.tenth_um[:, 4].tolist() == [0, 2000] + [1000] * 6
        assert np.array_equal(shared.centreline, shared.mask)


def test_lumen_diameters_are_written_in_tenths_of_a_micrometre() -> None:
    radius_mm = np.array([0.004, 0.01, 0.1195, 0.004024, 0.004026])
    assert dataset.lumen_tenth_um(radius_mm).tolist() == [80, 200, 2390, 80, 81]
    assert dataset.lumen_tenth_um(radius_mm).dtype == np.uint16
    # what the image cannot hold is refused: a lumen that would read as background ...
    for radius in (0.0, 2e-6, -0.01, float("nan")):
        with pytest.raises(ValueError, match="between 0.05 um and 6.5 mm"):
            dataset.lumen_tenth_um(np.array([0.01, radius]))
    # ... and one beyond 16 bits
    with pytest.raises(ValueError, match="between 0.05 um and 6.5 mm"):
        dataset.rasterise(vessel([(0.0, 0.0), (1.0, 0.0)], 7000.0), *SMALL)
    with pytest.raises(ValueError, match="whole number of pixels"):
        dataset.rasterise(vessel([(0.0, 0.0), (1.0, 0.0)], 100.0), (0.0, 0.0), 8.0, 0)


def test_a_vessel_that_leaves_the_field_is_cut_at_its_edge() -> None:
    leaving = vessel([(-1.5, 0.5), (20.5, 0.5)], 100.0)  # out through the right edge
    passing = vessel([(-20.0, -2.5), (20.0, -2.5)], 100.0)  # both ends outside
    corner = vessel([(0.5, 0.5), (6.5, 6.5)], 100.0, VEIN)  # out through the top right
    images = dataset.rasterise(together(leaving, passing, corner), *SMALL)
    assert np.array_equal(
        images[ARTERY].mask,
        picture(
            "........",
            "........",
            "........",
            "..######",
            "........",
            "........",
            "########",
            "........",
        ),
    )
    assert np.array_equal(
        images[VEIN].mask,
        picture(
            ".......#",
            "......#.",
            ".....#..",
            "....#...",
            "........",
            "........",
            "........",
            "........",
        ),
    )
    # a lumen whose axis runs outside the field is drawn as far as it reaches in: 1.5 mm
    # about x = 4.25 holds the two outer sub-columns of column 7
    beside = dataset.rasterise(vessel([(4.25, 9.0), (4.25, -9.0)], 1500.0), *SMALL)[ARTERY]
    assert np.array_equal(beside.mask, np.tile(picture(".......#"), (8, 1)))
    assert not beside.centreline.any() and beside.tenth_um[:, 7].tolist() == [15000] * 8
    # and about y = 4.25, above the field, those of row 0
    above = dataset.rasterise(vessel([(-9.0, 4.25), (9.0, 4.25)], 1500.0), *SMALL)[ARTERY]
    assert above.mask[0].all() and not above.mask[1:].any()
    # what does not reach the field leaves it empty, however long it is
    outside = together(
        vessel([(-30.0, 5.0), (30.0, 5.0)], 100.0),
        vessel([(5.5, -1e6), (5.5, 1e6)], 2000.0, VEIN),
    )
    images = dataset.rasterise(outside, *SMALL)
    assert not images[ARTERY].mask.any() and not images[VEIN].mask.any()
    # a vessel across a field of many pixels is drawn in all of them
    long = dataset.rasterise(vessel([(-1e5, 0.3), (1e5, 0.3)], 100.0), (0.0, 0.0), 8.0, 64)
    assert long[ARTERY].mask.sum() == 64 and long[ARTERY].mask[29].all()


@pytest.mark.parametrize(
    "centre, side_mm, pixels, seed",
    [((0.3, -0.2), 3.0, 20, 1), ((4.7, 0.5), 1.7, 13, 2), ((-2.0, 6.0), 0.9, 16, 3)],
)
def test_drawing_follows_the_rule_on_random_vessels(
    centre: Tuple[float, float], side_mm: float, pixels: int, seed: int
) -> None:
    """Vessels from an eighth of a pixel to four pixels wide, in every direction,
    inside the field, across its edges and outside it."""
    rng = np.random.default_rng(seed)
    size = side_mm / pixels
    widths = (0.15, 0.4, 0.8, 1.3, 2.2, 3.5)  # pixels
    vessels = []
    for number in range(15):
        middle = np.array(centre) + rng.uniform(-0.6, 0.6, 2) * side_mm
        heading = rng.uniform(0, 2 * np.pi)
        reach = 0.5 * rng.uniform(0.05, 1.2) * side_mm
        half = reach * np.array([np.cos(heading), np.sin(heading)])
        diameter_um = 1000.0 * size * widths[number % len(widths)] * rng.uniform(0.8, 1.25)
        vessel_type = (ARTERY, VEIN)[number % 2]
        vessels.append(vessel([middle - half, middle + half], diameter_um, vessel_type))
    vessels.append(vessel([centre, centre], 1500.0 * size))  # no length: a disc of lumen
    upright = [(centre[0], centre[1] - side_mm), (centre[0], centre[1] + side_mm)]
    vessels.append(vessel(upright, 300.0 * size, VEIN))
    segments = together(*vessels)

    labels, lines, diameter = drawn(segments, centre, side_mm, pixels)
    expected = by_the_rule(segments, centre, side_mm, pixels)
    assert np.array_equal(labels, expected[0])
    assert np.array_equal(lines, expected[1])
    assert np.array_equal(diameter, expected[2])
    # the field is not trivial: background, both types, pixels of both, covered pixels
    # that no centreline runs through and centreline pixels that are not half lumen
    assert {0, ARTERY, VEIN, BOTH} <= set(np.unique(labels))
    assert ((labels > 0) & (lines == 0)).sum() > 10 and (lines > 0).sum() > 10
    assert (labels == 0).sum() > 10 and len(np.unique(diameter)) > 6


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_where_thin_vessels_of_one_type_share_a_pixel_it_has_the_wider_diameter(
    seed: int,
) -> None:
    """Stems a few hundredths of a pixel wide and thinner twigs that begin on them, as
    branches do. Hardly a lumen holds a sub-pixel centre, so the centrelines alone say
    the diameter of a pixel, and where a twig leaves its stem it is that of the stem."""
    rng = np.random.default_rng(seed)
    centre, side_mm, pixels = (0.3, -0.2), 3.0, 20
    size = side_mm / pixels
    stem_um, vessels, origins = 40.0 * size, [], []
    for _ in range(5):
        stem = np.array(centre) + rng.uniform(-0.4, 0.4, (2, 2)) * side_mm
        vessels.append(vessel(stem, stem_um, VEIN))
        for share in (0.2, 0.5, 0.8):
            origins.append(stem[0] + share * (stem[1] - stem[0]))
            tip = origins[-1] + rng.uniform(-0.25, 0.25, 2) * side_mm
            twig_um = rng.uniform(10.0, 30.0) * size
            vessels.append(vessel([origins[-1], tip], twig_um, VEIN))
    segments = together(*vessels)

    labels, lines, diameter = drawn(segments, centre, side_mm, pixels)
    expected = by_the_rule(segments, centre, side_mm, pixels)
    assert np.array_equal(labels, expected[0])
    assert np.array_equal(lines, expected[1])
    assert np.array_equal(diameter, expected[2])
    assert np.array_equal(labels, lines), "these vessels are their centrelines"
    at_origin = [
        diameter[
            math.floor(((centre[1] + side_mm / 2) - y) / size),
            math.floor((x - (centre[0] - side_mm / 2)) / size),
        ]
        for x, y in origins
    ]
    assert at_origin == [round(10 * stem_um)] * len(origins)
    assert len(np.unique(diameter)) > 10


def test_every_centreline_pixel_is_one_that_its_vessel_passes_through() -> None:
    """A crooked vessel of many short segments: its centreline is a chain of pixels in
    one piece, each of which the vessel passes through, with the pixel of every node
    among them, and it lies on the vessel without a lean to any side."""
    rng = np.random.default_rng(5)
    pixels, side_mm = 60, 6.0
    size = side_mm / pixels
    offsets = []
    for start in ((-2.6, -2.2), (2.5, -2.4), (-2.4, 2.6)):
        heading = rng.uniform(0, 2 * np.pi)
        points = [np.array(start)]
        while len(points) < 60:
            heading += rng.normal(0, 0.5)
            step = rng.uniform(0.3, 2.5) * size * np.array([np.cos(heading), np.sin(heading)])
            if np.abs(points[-1] + step).max() > 2.9:
                heading += np.pi / 2
                continue
            points.append(points[-1] + step)
        thin = vessel(points, 20.0)
        centreline = dataset.rasterise(thin, (0.0, 0.0), side_mm, pixels)[ARTERY].centreline
        assert ndimage.label(centreline, structure=np.ones((3, 3)))[1] == 1

        in_pixels = np.column_stack(
            [(np.array(points)[:, 0] + 3.0) / size, (3.0 - np.array(points)[:, 1]) / size]
        )
        node_pixels = np.floor(in_pixels).astype(int)
        assert centreline[node_pixels[:, 1], node_pixels[:, 0]].all()
        marked = np.argwhere(centreline)
        for row, column in marked:
            assert any(
                passes_through(a, b, row, column)
                for a, b in zip(in_pixels[:-1], in_pixels[1:])
            ), (row, column)
        # one pixel wide: about as many pixels as the vessel is long along the axes
        steps = np.abs(np.diff(in_pixels, axis=0)).max(axis=1).sum()
        assert 0.8 * steps <= len(marked) <= 1.25 * steps + 1
        middles = np.column_stack([marked[:, 1] + 0.5, marked[:, 0] + 0.5]) * size
        middles = np.column_stack([middles[:, 0] - 3.0, 3.0 - middles[:, 1]])
        nearest = distances(middles, np.array(points[:-1]), np.array(points[1:])).argmin(
            axis=1
        )
        a, b = np.array(points[:-1])[nearest], np.array(points[1:])[nearest]
        along = b - a
        share = np.clip(((middles - a) * along).sum(axis=1) / (along**2).sum(axis=1), 0, 1)
        offsets.append((middles - (a + share[:, None] * along)) / size)
    offsets = np.vstack(offsets)
    assert np.hypot(*offsets.T).max() <= 0.5 * np.sqrt(2) + 1e-9
    assert np.abs(offsets.mean(axis=0)).max() < 0.06, "the centrelines lean to one side"


# ----------------------------------------------------------------------------
# the landmarks of an eye
# ----------------------------------------------------------------------------
@pytest.fixture(scope="module")
def anatomy() -> Dict[str, Any]:
    """The anatomy of an eye, which is there before the eye is grown."""
    return plexus.init_state(SEEDS[0], COARSE_PLEXUS)["anat"]


NO_VESSELS = vessel([(0.0, 0.0)], 10.0)


def test_a_crossing_carries_both_labels(anatomy: Dict[str, Any]) -> None:
    artery = vessel([(-3.5, 1.5), (3.5, 1.5)], 100.0, ARTERY)  # along row 2
    vein = vessel([(-1.5, 3.5), (-1.5, -3.5)], 1000.0, VEIN)  # 1 mm about column 2
    images = dataset.field_images(together(artery, vein), anatomy, *SMALL)
    assert set(images) == set(dataset.IMAGES)
    labels = images["artery_vein_labels.png"]
    expected = np.zeros((8, 8), dtype=int)
    expected[2, :] = ARTERY
    expected[:, 2] = VEIN
    expected[2, 2] = BOTH
    assert np.array_equal(labels, expected) and labels.dtype == np.uint8
    assert np.array_equal(images["centrelines.png"], expected)
    assert np.array_equal(images["arteries.png"], 255 * (expected & ARTERY > 0))
    assert np.array_equal(images["veins.png"], 255 * (expected & VEIN > 0))
    assert np.array_equal(images["vessels.png"], 255 * (expected > 0))
    # the crossing has the diameter of the wider of the two
    diameter = images["diameter_tenth_um.png"]
    assert diameter.dtype == np.uint16
    assert diameter[2].tolist() == [1000, 1000, 10000, 1000, 1000, 1000, 1000, 1000]
    assert diameter[:, 2].tolist() == [10000] * 8
    # an artery and a vein side by side within a pixel make it both, crossing or not
    beside = together(
        vessel([(-3.5, 1.7), (3.5, 1.7)], 100.0, ARTERY),
        vessel([(-3.5, 1.3), (3.5, 1.3)], 100.0, VEIN),
    )
    labels = dataset.field_images(beside, anatomy, *SMALL)["artery_vein_labels.png"]
    assert (labels[2] == BOTH).all() and (np.delete(labels, 2, axis=0) == 0).all()


def test_disc_and_cup_are_drawn_where_they_lie(anatomy: Dict[str, Any]) -> None:
    """A disc of 1.5 mm about (1, 0.5) and a cup of 1 mm about (-0.2, 0.5), which
    reaches 0.7 mm beyond the rim of the disc on its temporal side."""
    eye = dict(
        anatomy,
        disc=np.array([1.0, 0.5]),
        disc_radius=1.5,
        cup_center=np.array([-0.2, 0.5]),
        cup_radius=1.0,
    )
    centre, side_mm, pixels = (0.0, 0.0), 8.0, 32
    image = dataset.field_images(NO_VESSELS, eye, centre, side_mm, pixels)["disc_and_cup.png"]
    assert image.dtype == np.uint8 and set(np.unique(image)) == {0, 1, 2}

    def at(x: float, y: float) -> int:
        return int(image[math.floor((4.0 - y) / 0.25), math.floor((x + 4.0) / 0.25)])

    assert at(1.0, 0.5) == 1  # the centre of the disc, nasal of the cup
    assert at(0.3, 0.5) == 2  # on the disc and in the cup
    assert at(2.3, 0.5) == 1 and at(2.7, 0.5) == 0  # the nasal rim
    assert at(1.0, 1.8) == 1 and at(1.0, 2.2) == 0  # the superior rim
    assert at(1.0, -0.8) == 1 and at(1.0, -1.2) == 0  # the inferior rim
    assert at(-0.3, 0.5) == 2 and at(-0.7, 0.5) == 0  # the temporal rim: cup, then nothing
    # the cup is drawn where it lies on the disc and nowhere else
    for row in range(pixels):
        for column in range(pixels):
            x, y = -4.0 + (column + 0.5) * 0.25, 4.0 - (row + 0.5) * 0.25
            on_disc = math.hypot(x - 1.0, y - 0.5) <= 1.5
            in_cup = math.hypot(x + 0.2, y - 0.5) <= 1.0
            assert image[row, column] == on_disc + (on_disc and in_cup), (row, column)
    assert (image == 2).sum() < math.pi / 0.25**2 * 0.9  # less than the circle of the cup


def test_the_avascular_zone_is_the_one_that_the_engine_planned() -> None:
    state = plexus.init_state(SEEDS[1], COARSE_PLEXUS)
    eye = state["anat"]
    # no tissue site of the eye lies inside the outline, and some lie just outside it
    sites = state["pts"]
    from_fovea = np.hypot(sites[:, 0], sites[:, 1])
    outline_there = plexus.avascular_zone_radius(eye, np.arctan2(sites[:, 1], sites[:, 0]))
    assert (from_fovea >= outline_there).all()
    assert (from_fovea < 1.5 * outline_there).sum() > 5
    # the outline is not a circle, and its mean radius is the size trait of the eye
    outline = dataset.zone_outline(eye)
    assert outline["angle_deg"].tolist() == list(range(360))
    assert outline["radius_mm"].max() > 1.03 * outline["radius_mm"].min()
    assert outline["radius_mm"].mean() == pytest.approx(eye["eye"]["faz_radius"], abs=1e-5)
    theta = np.deg2rad(outline["angle_deg"])
    assert np.allclose(outline["x_mm"], outline["radius_mm"] * np.cos(theta), atol=2e-5)
    assert np.allclose(outline["y_mm"], outline["radius_mm"] * np.sin(theta), atol=2e-5)
    assert plexus.avascular_zone_radius(eye, 0.0) == pytest.approx(
        outline["radius_mm"][0], abs=1e-5
    )
    assert plexus.avascular_zone_radius(eye, np.pi / 2) == pytest.approx(
        outline["radius_mm"][90], abs=1e-5
    )

    # its area: the polygon of the outline, and the pixels of the mask
    x, y = outline["x_mm"].to_numpy(), outline["y_mm"].to_numpy()
    polygon = 0.5 * abs(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    assert dataset.zone_area(eye) == pytest.approx(polygon, rel=2e-4)
    centre, side_mm, pixels = (0.1, -0.05), 2.0, 100
    mask = dataset.field_images(NO_VESSELS, eye, centre, side_mm, pixels)[
        "avascular_zone.png"
    ]
    assert set(np.unique(mask)) == {0, 255}
    assert (mask > 0).sum() * (side_mm / pixels) ** 2 == pytest.approx(polygon, rel=0.02)
    # the mask is the outline: a pixel is inside when its centre is, in every direction
    px, py = dataset.pixel_centres(centre, side_mm, pixels)
    direction = np.degrees(np.arctan2(py, px)) % 360
    radius = np.interp(
        direction, np.arange(361), np.r_[outline["radius_mm"], outline["radius_mm"][0]]
    )
    margin = np.hypot(px, py) - radius
    assert (mask[margin < -0.001] == 255).all() and (mask[margin > 0.001] == 0).all()
    assert (np.abs(margin) < 0.001).sum() < 0.1 * (mask > 0).sum()


# ----------------------------------------------------------------------------
# datasets of coarse eyes
# ----------------------------------------------------------------------------
@dataclass
class Written:
    """A dataset on disk and the two tables that writing it returned."""

    path: Path
    eyes: pd.DataFrame
    windows: pd.DataFrame

    def image(self, eye_id: str, field: str, name: str) -> np.ndarray:
        with Image.open(self.path / eye_id / "masks" / field / name) as image:
            return np.array(image)

    def files(self) -> List[str]:
        return files_under(self.path)

    def text(self, name: str) -> str:
        return (self.path / name).read_text(encoding="utf-8")

    def graph(self, eye_id: str) -> pd.DataFrame:
        """The node table of an eye at its full precision."""
        return network.load_network(self.path / eye_id / "native" / "vessel_network.parquet")

    def described(self, eye_id: str) -> Dict[str, Any]:
        """The description file of an eye."""
        return json.loads(self.text(f"{eye_id}/native/vessel_network.json"))

    def drawn_about(self, window: pd.Series) -> Tuple[Tuple[float, float], float, int]:
        """The field of a row of ``windows.csv`` as it was drawn: its side, its pixels
        and its centre at full precision, which is a landmark in the description of the
        eye or the point of ``windows.json``. ``windows.csv`` has the centre rounded."""
        where, side_mm, pixels = json.loads(self.text("windows.json"))[window["window"]]
        if isinstance(where, str):
            where = self.described(window["eye_id"])["anatomy"][where]
        return (float(where[0]), float(where[1])), side_mm, pixels


def files_under(directory: Path) -> List[str]:
    return sorted(
        path.relative_to(directory).as_posix()
        for path in directory.rglob("*")
        if path.is_file()
    )


def write(path: Path, *arguments: Any, **options: Any) -> Written:
    return Written(path, **dataset.write_dataset(path, *arguments, **options))


@pytest.fixture(scope="module")
def written(tmp_path_factory: pytest.TempPathFactory) -> Written:
    """Two coarse eyes in all four fields, with the pictures."""
    return write(tmp_path_factory.mktemp("dataset") / "eyes", SEEDS, params=COARSE_PLEXUS)


# every lumen a quarter wider than the model has it
WIDER = {"eye_caliber": 1.25}
SOME_FIELDS = dict(
    seeds="7",
    fields="disc_4p5x4p5mm, macula_6x6mm",
    params=COARSE_PLEXUS,
    geometry_params=WIDER,
)


@pytest.fixture(scope="module")
def some_fields(tmp_path_factory: pytest.TempPathFactory) -> Written:
    """One coarse eye in two of the fields, with a parameter of the vessel geometry."""
    return write(tmp_path_factory.mktemp("some_fields") / "eyes", **SOME_FIELDS)


def geometry_of(window: pd.Series) -> Tuple[Tuple[float, float], float, int]:
    """The field of a row of ``windows.csv`` as the table says it: the centre is
    rounded, so a pixel is found from it to a few nanometres only."""
    return (
        (window["centre_x_mm"], window["centre_y_mm"]),
        window["side_mm"],
        int(window["pixels"]),
    )


def pixel_of(
    x: np.ndarray, y: np.ndarray, centre: Tuple[float, float], side_mm: float, pixels: int
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Row and column of the pixel that holds each point (mm) in a field, and whether
    the point lies in the field."""
    size = side_mm / pixels
    column = np.floor((np.asarray(x) - (centre[0] - side_mm / 2)) / size).astype(int)
    row = np.floor(((centre[1] + side_mm / 2) - np.asarray(y)) / size).astype(int)
    inside = (row >= 0) & (row < pixels) & (column >= 0) & (column < pixels)
    return row, column, inside


# ----------------------------------------------------------------------------
# eyes made by hand, in place of grown ones
# ----------------------------------------------------------------------------
# The centre of the disc of an eye made by hand lies this far (mm) beside a place of
# five decimals, and one of its nodes this far on the other side of a pixel edge: with
# the centre as a table rounds it, the node would be drawn in the pixel next to its own.
OFF_THE_GRID = 4e-6
BESIDE_AN_EDGE = 2e-6


def tiny_eye(
    anatomy: Dict[str, Any],
    seed: int,
    geometry_params: Optional[Dict[str, Any]] = None,
    shared_edges_left: int = 0,
    step: int = 200,
    done: bool = True,
) -> Tuple[Dict[str, Any], pd.DataFrame]:
    """A growth state and a node table as the engine gives them, of an eye with ten
    vessel segments at known places: an arterial tree above the fovea and a venous one
    below it, each from a root on the disc, and a venous branch that crosses the
    artery. The landmarks are those of ``anatomy`` with the disc moved by a little
    that depends on the seed."""
    disc = np.array(
        [
            round(float(anatomy["disc"][0]), 5) + 0.01 * (seed % 10) + OFF_THE_GRID,
            round(float(anatomy["disc"][1]), 5),
        ]
    )
    cup = disc + (np.asarray(anatomy["cup_center"]) - np.asarray(anatomy["disc"]))
    eye = dict(anatomy, disc=disc, cup_center=cup)
    state = {
        "anat": eye,
        "params": plexus.parameters(),
        "step": step,
        "time_days": float(step),
        "done": done,
        "shared_edges_left": shared_edges_left,
    }
    # (x, y, parent, lumen radius, flow): arteries first, a root each. Node 1 lies in the
    # disc field 220 pixels of 7.5 um from its left edge, less BESIDE_AN_EDGE.
    arteries = [
        (disc[0] + 0.06, disc[1] + 0.03, -1, 0.050, 60.0),
        (disc[0] - 0.6 - BESIDE_AN_EDGE, disc[1] + 0.7, 0, 0.045, 50.0),
        (2.6, 1.6, 1, 0.035, 30.0),
        (1.2, 1.1, 2, 0.020, 8.0),
        (0.6, 0.75, 3, 0.008, 1.0),
        (2.9, 2.8, 2, 0.012, 3.0),
    ]
    veins = [
        (disc[0] - 0.06, disc[1] - 0.03, -1, 0.065, 60.0),
        (disc[0] - 0.6, disc[1] - 0.7, 6, 0.060, 50.0),
        (2.6, -1.5, 7, 0.045, 30.0),
        (1.2, -1.2, 8, 0.025, 8.0),
        (0.5, -0.7, 9, 0.009, 1.0),
        (2.0, 2.2, 8, 0.015, 3.0),
    ]
    rows = arteries + veins
    nodes = pd.DataFrame(
        {
            "x": [row[0] for row in rows],
            "y": [row[1] for row in rows],
            "z": 0.0,
            "parent": [row[2] for row in rows],
            "radius": [row[3] for row in rows],
            "vtype": [ARTERY] * len(arteries) + [VEIN] * len(veins),
            "layer": 0,
            "link": -1,
            "flow": [row[4] for row in rows],
            "site": -1,
        }
    ).astype(network.NODE_DTYPES)
    nodes.attrs["anat"] = geometry.landmarks(eye)
    nodes.attrs["stats"] = {"shared_edges_left": shared_edges_left}
    nodes.attrs["metadata"] = network.provenance(state, seed, geometry_params)
    return state, nodes


class HandmadeEyes:
    """Eyes made by hand where the writing of a dataset asks the engine for grown
    ones. What was asked is kept; ``options`` are those of :func:`tiny_eye` by seed,
    and ``meanwhile`` is called with the seed while an eye is "grown"."""

    def __init__(self, anatomy: Dict[str, Any]) -> None:
        self.anatomy = anatomy
        self.options: Dict[int, Dict[str, Any]] = {}
        self.grown: List[Tuple[int, Dict[str, Any]]] = []
        self.drawn: List[Tuple[int, Dict[str, Any]]] = []
        self.meanwhile: Callable[[int], Any] = lambda seed: None

    def run(self, seed: int, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self.grown.append((seed, dict(params or {})))
        self.meanwhile(seed)
        return tiny_eye(self.anatomy, seed, **self.options.get(seed, {}))[0]

    def vessel_network(
        self,
        state: Dict[str, Any],
        seed: Optional[int] = None,
        geometry_params: Optional[Dict[str, Any]] = None,
    ) -> pd.DataFrame:
        self.drawn.append((seed, dict(geometry_params or {})))
        options = dict(self.options.get(seed, {}), geometry_params=geometry_params)
        return tiny_eye(self.anatomy, seed, **options)[1]


@pytest.fixture
def handmade(monkeypatch: pytest.MonkeyPatch, anatomy: Dict[str, Any]) -> HandmadeEyes:
    eyes = HandmadeEyes(anatomy)
    monkeypatch.setattr(plexus, "run", eyes.run)
    monkeypatch.setattr(network, "vessel_network", eyes.vessel_network)
    return eyes


def test_an_eye_made_by_hand_is_an_eye_for_the_writing(anatomy: Dict[str, Any]) -> None:
    """What the tests below rely on: two trees, a crossing, a root each on the disc,
    and a state that the module takes for finished."""
    state, nodes = tiny_eye(anatomy, 5, shared_edges_left=2)
    assert dataset.unfinished(state) == ""
    size = network.summary(nodes)
    assert (size["nodes"], size["segments"], size["roots"]) == (12, 10, 2)
    assert (size["branch_points"], size["terminals"]) == (2, 4)
    disc, marks = state["anat"]["disc"], nodes.attrs["anat"]
    assert marks["disc"] == [disc[0], disc[1]] and round(disc[0], 5) != disc[0]
    roots = nodes[nodes["parent"] < 0]
    assert roots["vtype"].tolist() == [ARTERY, VEIN]
    assert (np.hypot(roots["x"] - disc[0], roots["y"] - disc[1]) < marks["disc_radius"]).all()
    labels = dataset.field_images(
        network.segments(nodes), state["anat"], (2.4, 0.0), 12.0, 240
    )["artery_vein_labels.png"]
    assert {ARTERY, VEIN, BOTH} <= set(np.unique(labels))
    assert nodes.attrs["metadata"]["seed"] == 5 and nodes.attrs["stats"] == {
        "shared_edges_left": 2
    }
    assert tiny_eye(anatomy, 6)[0]["anat"]["disc"][0] != disc[0]


def test_a_dataset_holds_its_tables_its_images_and_their_description(
    written: Written,
) -> None:
    of_eye = ["avascular_zone_outline.csv", "nodes.csv", "preview.png", "segments.csv"]
    of_eye += [f"masks/{field}/{name}" for field in dataset.FIELDS for name in dataset.IMAGES]
    of_eye += ["native/vessel_network.json", "native/vessel_network.parquet"]
    expected = [
        "DATA_DICTIONARY.md",
        "README.md",
        "data_dictionary.csv",
        "eyes.csv",
        "overview.png",
        "windows.csv",
        "windows.json",
    ]
    expected += [f"eye_{seed}/{name}" for seed in SEEDS for name in of_eye]
    assert written.files() == sorted(expected)
    assert list(dataset.IMAGES) == [
        "vessels.png",
        "arteries.png",
        "veins.png",
        "artery_vein_labels.png",
        "centrelines.png",
        "diameter_tenth_um.png",
        "avascular_zone.png",
        "disc_and_cup.png",
    ]
    # the tables that were returned are the tables that were written, and their numbers
    # have the decimals that the documents of a dataset state
    assert (dataset.TABLE_DECIMALS, dataset.DIAMETER_DECIMALS) == (5, 3)
    for name, table in (("eyes.csv", written.eyes), ("windows.csv", written.windows)):
        pd.testing.assert_frame_equal(pd.read_csv(written.path / name), table)
        pd.testing.assert_frame_equal(table, table.round(dataset.TABLE_DECIMALS))
    # the eyes come in the order in which their seeds were given, which is not ascending
    assert SEEDS != sorted(SEEDS)
    assert written.eyes["eye_id"].tolist() == [f"eye_{seed}" for seed in SEEDS]
    assert written.eyes["seed"].tolist() == SEEDS
    assert written.windows["eye_id"].tolist() == [
        f"eye_{seed}" for seed in SEEDS for _ in range(4)
    ]
    assert written.windows["seed"].tolist() == [seed for seed in SEEDS for _ in range(4)]
    assert written.windows["window"].tolist() == 2 * list(dataset.FIELDS)
    assert json.loads((written.path / "windows.json").read_text()) == {
        "macula_3x3mm": ["fovea", 3.0, 600],
        "macula_6x6mm": ["fovea", 6.0, 600],
        "disc_4p5x4p5mm": ["disc", 4.5, 600],
        "posterior_12x12mm": [[2.4, 0.0], 12.0, 1200],
    }
    # the native files are the ones that the package writes for the eye
    for seed, eye_id in zip(SEEDS, written.eyes["eye_id"]):
        nodes = written.graph(eye_id)
        described = nodes.attrs["metadata"]
        assert described == written.described(eye_id)
        assert described["seed"] == seed and described["development_complete"] is True
        assert described["plexus_parameters"]["h"] == COARSE_PLEXUS["h"]
        assert described["geometry_parameters"]["eye_caliber"] == 1.0
        assert described["package_version"] == network.package_version()


def test_the_dictionary_describes_every_column_and_every_file(written: Written) -> None:
    """A table with a column, or a directory with a file, that the dictionary does not
    have fails here, and so does the reverse."""
    dataset.check_dictionary(written.path)
    eye_id = written.eyes["eye_id"][0]
    for place, (_, columns) in dataset.TABLES.items():
        table = pd.read_csv(written.path / place.replace("eye_<seed>", eye_id))
        assert list(table.columns) == [column.name for column in columns], place
        assert all(column.kind and column.meaning for column in columns)
    for field in dataset.FIELDS:
        directory = written.path / eye_id / "masks" / field
        assert sorted(path.name for path in directory.iterdir()) == sorted(dataset.IMAGES)
    # both forms of the dictionary hold all of it
    described = pd.read_csv(written.path / "data_dictionary.csv", keep_default_na=False)
    assert list(described.columns) == ["file", "field", "type", "unit", "meaning"]
    pd.testing.assert_frame_equal(described, dataset.dictionary_rows())
    text = (written.path / "DATA_DICTIONARY.md").read_text()
    assert text == dataset.dictionary_markdown()
    columns = sum(len(columns) for _, columns in dataset.TABLES.values())
    others = dataset.other_files()
    assert len(described) == columns + len(dataset.IMAGES) + len(others) == 82
    for place, (_, table_columns) in dataset.TABLES.items():
        assert f"## `{place}`" in text
        for column in table_columns:
            row = f"| `{column.name}` | {column.kind} | {column.unit} | {column.meaning} |"
            assert row in text
            assert (
                (described["file"] == place) & (described["field"] == column.name)
            ).sum() == 1
    for name, (depth, values) in dataset.IMAGES.items():
        assert f"| `{name}` | {depth} | {values} |" in text
        assert (described["file"] == f"eye_<seed>/masks/<field>/{name}").sum() == 1
    for place, holds in others.items():
        assert f"| `{place}` | {holds} |" in text and (described["file"] == place).sum() == 1
    # every file of the dataset has its line
    places = set(described["file"])
    for name in written.files():
        _, _, in_eye = name.partition("/") if name.startswith("eye_") else ("", "", "")
        place = f"eye_<seed>/{in_eye}" if in_eye else name
        for field in dataset.FIELDS:
            place = place.replace(f"masks/{field}/", "masks/<field>/")
        assert place in places, name


def spoilt(some_fields: Written, tmp_path: Path) -> Path:
    copy = tmp_path / "copy"
    shutil.copytree(some_fields.path, copy)
    dataset.check_dictionary(copy)
    return copy


def test_a_dataset_that_its_dictionary_does_not_describe_is_refused(
    some_fields: Written, tmp_path: Path
) -> None:
    copy = spoilt(some_fields, tmp_path)
    masks = copy / "eye_7" / "masks" / "macula_6x6mm"

    def refused() -> str:
        with pytest.raises(dataset.DatasetError) as refusal:
            dataset.check_dictionary(copy)
        return str(refusal.value)

    # a column more, and a column less
    nodes = pd.read_csv(copy / "eye_7" / "nodes.csv")
    nodes.assign(depth_um=0.0).to_csv(copy / "eye_7" / "nodes.csv", index=False)
    assert "eye_7/nodes.csv has the columns" in refused() and "'depth_um'" in refused()
    nodes.drop(columns="site").to_csv(copy / "eye_7" / "nodes.csv", index=False)
    assert "eye_7/nodes.csv has the columns" in refused()
    nodes[list(nodes.columns[::-1])].to_csv(copy / "eye_7" / "nodes.csv", index=False)
    assert "eye_7/nodes.csv has the columns" in refused()  # the order is described too
    nodes.to_csv(copy / "eye_7" / "nodes.csv", index=False)
    dataset.check_dictionary(copy)
    # an image more, an image less, and an image of another depth
    shutil.copy(masks / "veins.png", masks / "capillaries.png")
    assert (
        "does not describe the files ['eye_7/masks/macula_6x6mm/capillaries.png']"
        in refused()
    )
    (masks / "capillaries.png").unlink()
    veins = (masks / "veins.png").read_bytes()
    (masks / "veins.png").unlink()
    assert (
        "describes the files ['eye_7/masks/macula_6x6mm/veins.png'], which are not there"
        in refused()
    )
    shutil.copy(masks / "diameter_tenth_um.png", masks / "veins.png")
    assert (
        "eye_7/masks/macula_6x6mm/veins.png is 16 bit and the data dictionary has 8 bit"
        in refused()
    )
    (masks / "veins.png").write_bytes(veins)
    dataset.check_dictionary(copy)
    # a file that belongs to nothing, a picture without the others, a missing table
    (copy / "notes.txt").write_text("to do")
    assert "does not describe the files ['notes.txt']" in refused()
    (copy / "notes.txt").unlink()
    (copy / "eye_7" / "preview.png").unlink()
    assert "['eye_7/preview.png'], which are not there" in refused()
    (copy / "overview.png").unlink()
    dataset.check_dictionary(copy)  # a dataset without pictures is a dataset
    (copy / "windows.csv").unlink()
    assert "has no windows.csv" in refused()
    # the files that are still to be written are awaited
    (copy / "README.md").unlink()
    with pytest.raises(dataset.DatasetError):
        dataset.check_dictionary(some_fields.path, awaited=["CHANGES.md"])
    assert dataset.check_dictionary(some_fields.path, awaited=["README.md"]) == []


def test_a_file_that_the_writer_did_not_write_is_not_held_against_its_dataset(
    some_fields: Written, tmp_path: Path
) -> None:
    """With the files that its writer wrote, the check is of those: what else lies in
    the directory is returned and not refused, and what the writer wrote has to be
    described and to be there all the same."""
    copy = spoilt(some_fields, tmp_path)
    ours = files_under(copy)
    assert dataset.check_dictionary(copy, written=ours) == []
    masks = copy / "eye_7" / "masks" / "macula_6x6mm"
    (copy / ".DS_Store").write_bytes(b"\0")
    (copy / "eye_7" / "notes.txt").write_text("to do")
    shutil.copy(masks / "veins.png", masks / "capillaries.png")
    others = [".DS_Store", "eye_7/masks/macula_6x6mm/capillaries.png", "eye_7/notes.txt"]
    assert dataset.check_dictionary(copy, written=ours) == others
    with pytest.raises(dataset.DatasetError, match="does not describe the files") as refusal:
        dataset.check_dictionary(copy)
    assert all(repr(name) in str(refusal.value) for name in others)

    def refused(written: List[str]) -> str:
        with pytest.raises(dataset.DatasetError) as refusal:
            dataset.check_dictionary(copy, written=written)
        return str(refusal.value)

    # a file of the writer that the dictionary does not describe, whoever else is there
    message = refused(ours + ["eye_7/notes.txt"])
    assert "does not describe the files ['eye_7/notes.txt']" in message
    assert ".DS_Store" not in message and "capillaries" not in message
    # a file that the writer wrote and that is gone, and one with other columns
    (masks / "veins.png").unlink()
    assert "['eye_7/masks/macula_6x6mm/veins.png'], which are not there" in refused(ours)
    shutil.copy(masks / "arteries.png", masks / "veins.png")
    windows = pd.read_csv(copy / "windows.csv")
    windows.assign(depth_um=0.0).to_csv(copy / "windows.csv", index=False)
    assert "windows.csv has the columns" in refused(ours)


def coarse_eyes(monkeypatch: pytest.MonkeyPatch) -> None:
    """The command grows its eyes on the coarse plexus."""
    write_dataset = dataset.write_dataset

    def coarse(*arguments: Any, **options: Any) -> Dict[str, pd.DataFrame]:
        return write_dataset(*arguments, **options, params=COARSE_PLEXUS)

    monkeypatch.setattr(dataset, "write_dataset", coarse)


def test_a_dataset_that_does_not_fit_its_dictionary_is_not_finished(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The dictionary is the one source: with an image and a column that it does not
    describe, the command ends with an error and the dataset has no README."""
    images = {name: holds for name, holds in dataset.IMAGES.items() if name != "veins.png"}
    row, columns = dataset.TABLES["windows.csv"]
    tables = {**dataset.TABLES, "windows.csv": (row, columns[:-1])}
    monkeypatch.setattr(dataset, "IMAGES", images)
    monkeypatch.setattr(dataset, "TABLES", tables)
    coarse_eyes(monkeypatch)
    output = tmp_path / "eyes"
    arguments = [str(output), "--seeds", "5", "--fields", "macula_3x3mm", "--no-previews"]
    result = CliRunner().invoke(dataset.main, arguments)
    assert result.exit_code == 1 and isinstance(result.exception, SystemExit), result.output
    assert (
        f"Error: The dataset in {output} and its data dictionary do not fit" in result.output
    )
    assert (
        "does not describe the files ['eye_5/masks/macula_3x3mm/veins.png']" in result.output
    )
    assert "windows.csv has the columns" in result.output
    assert "'avascular_zone_pixels_with_vessel'] and the data dictionary" in result.output
    assert "Wrote" not in result.output and "Usage:" not in result.output
    assert not (output / "README.md").exists() and (output / "eyes.csv").exists()
    with pytest.raises(dataset.DatasetError, match="veins.png"):
        dataset.check_dictionary(output, awaited=["README.md"])
    # and nothing more is written into what is there
    result = CliRunner().invoke(dataset.main, [str(output)])
    assert result.exit_code == 2 and "eyes is not empty" in result.output


# ----------------------------------------------------------------------------
# the files of a dataset, held against each other and against the data dictionary
# ----------------------------------------------------------------------------
def meaning_of(place: str, name: str) -> str:
    """What the data dictionary says of the column ``name`` of the table at ``place``
    (as in ``TABLES``)."""
    (meaning,) = [
        column.meaning for column in dataset.TABLES[place][1] if column.name == name
    ]
    return meaning


def codes(sentence: str) -> Dict[str, int]:
    """The codes that a sentence of the data dictionary gives, by what they stand for:
    "0 background, 1 artery, 2 vein, 3 both (a crossing ...)" is background 0, artery 1,
    vein 2 and both 3."""
    return {
        name: int(number)
        for number, name in re.findall(r"(\d+) ([a-z]+(?: [a-z]+)*)", sentence)
    }


def test_the_codes_of_the_dictionary_are_read_from_its_sentences() -> None:
    assert codes("0 background, 1 artery, 2 vein, 3 both (a crossing, or side by side).") == {
        "background": 0,
        "artery": 1,
        "vein": 2,
        "both": 3,
    }
    assert codes("0 outside, 255 inside the zone: the pixels in it. All 0 elsewhere.") == {
        "outside": 0,
        "inside the zone": 255,
        "elsewhere": 0,
    }
    assert codes("In tenths of a micrometre (divide by 10); 0 on background.") == {
        "on background": 0
    }
    assert set(codes(meaning_of("eye_<seed>/nodes.csv", "vessel_type"))) == {"artery", "vein"}
    with pytest.raises(ValueError):
        meaning_of("eye_<seed>/nodes.csv", "depth_um")


def test_the_units_of_the_dictionary_are_those_of_the_names_and_of_the_numbers(
    written: Written,
) -> None:
    """A column says its unit in its name, and the dictionary says the same; the lumen
    diameters, which are the numbers in micrometres, are a thousand times the lumen in
    the millimetres of the node table."""
    physical = {"mm": "mm", "um": "um", "mm2": "mm^2", "deg": "degrees", "days": "days"}
    other = {"fraction": "fraction", "factor": "factor"}
    named = 0
    for place, (_, columns) in dataset.TABLES.items():
        for column in columns:
            ending = column.name.rsplit("_", 1)[-1]
            said = {**physical, **other}.get(ending, column.unit)
            assert column.unit == said, (place, column.name)
            # and a physical unit is the unit of no column that does not name it
            assert (column.unit in physical.values()) == (ending in physical), column.name
            assert column.unit in {*physical.values(), *other, "", "count", "code"}
            named += ending in physical
    assert named > 35
    header = dataset.dictionary_markdown().split("## ")[0]
    assert "Lengths are in millimetres on a flat retina and diameters in micrometres" in (
        " ".join(header.split())
    )
    for eye_id in written.eyes["eye_id"]:
        graph = written.graph(eye_id)
        nodes = pd.read_csv(written.path / eye_id / "nodes.csv")
        assert np.allclose(nodes["diameter_um"], 2 * 1000 * graph["radius"], atol=5.1e-4)
        assert np.allclose(nodes["x_mm"], graph["x"], atol=5.1e-6)
        assert 5 < nodes["diameter_um"].min() < 20 and 80 < nodes["diameter_um"].max() < 300


def clipped_length(
    segments: pd.DataFrame, centre: Tuple[float, float], side_mm: float
) -> Tuple[float, float]:
    """The length (mm) of the segments inside a square field, each cut at its edge,
    and the whole length of the segments that the edge cuts."""
    start = segments[["x0", "y0"]].to_numpy() - centre
    along = segments[["x1", "y1"]].to_numpy() - centre - start
    enter, leave = np.zeros(len(segments)), np.ones(len(segments))
    with np.errstate(divide="ignore", invalid="ignore"):
        for axis in (0, 1):
            to_low = (-side_mm / 2 - start[:, axis]) / along[:, axis]
            to_high = (side_mm / 2 - start[:, axis]) / along[:, axis]
            moving = along[:, axis] != 0
            beside = ~moving & (np.abs(start[:, axis]) > side_mm / 2)
            enter = np.where(moving, np.maximum(enter, np.minimum(to_low, to_high)), enter)
            leave = np.where(moving, np.minimum(leave, np.maximum(to_low, to_high)), leave)
            leave = np.where(beside, enter - 1, leave)
    share = np.clip(leave - enter, 0.0, None)
    length = np.hypot(along[:, 0], along[:, 1])
    cut = (share > 0) & (share < 1)
    return float((share * length).sum()), float(length[cut].sum())


def test_the_masks_of_a_field_agree_with_each_other(written: Written) -> None:
    said = {name: codes(values) for name, (_, values) in dataset.IMAGES.items()}
    label = said["artery_vein_labels.png"]
    for _, window in written.windows.iterrows():
        images = {
            name: written.image(window["eye_id"], window["window"], name)
            for name in dataset.IMAGES
        }
        pixels = int(window["pixels"])
        for name, (depth, _) in dataset.IMAGES.items():
            assert images[name].shape == (pixels, pixels), name
            assert images[name].dtype == {"8 bit": np.uint8, "16 bit": np.uint16}[depth], name
        vessels, arteries, veins = (
            images[f"{name}.png"] for name in ("vessels", "arteries", "veins")
        )
        labels, lines = images["artery_vein_labels.png"], images["centrelines.png"]
        for mask in (vessels, arteries, veins, images["avascular_zone.png"]):
            assert set(np.unique(mask)) <= {0, 255}
        assert set(np.unique(labels)) == {0, ARTERY, VEIN, BOTH}
        assert set(np.unique(lines)) <= {0, ARTERY, VEIN, BOTH}
        assert set(np.unique(images["disc_and_cup.png"])) <= {0, 1, 2}
        assert np.array_equal(vessels > 0, (arteries > 0) | (veins > 0))
        assert np.array_equal(labels, ARTERY * (arteries > 0) + VEIN * (veins > 0))
        assert not (lines & ~labels).any(), "a centreline outside the mask of its type"
        diameter = images["diameter_tenth_um.png"]
        assert np.array_equal(diameter > 0, vessels > 0)
        # vessels of a retina: both types, more mask than centreline, plausible calibers
        for vessel_type in (ARTERY, VEIN):
            mask, line = (labels & vessel_type) > 0, (lines & vessel_type) > 0
            assert 100 < line.sum() < mask.sum()
        assert 60 <= diameter[diameter > 0].min() and diameter.max() <= 3000
        # where an artery and a vein share a pixel it is in the masks of both
        assert ((arteries > 0) & (veins > 0)).sum() == (labels == BOTH).sum() > 0

        # the values are the ones that the data dictionary gives, in its words
        only_artery, only_vein = (arteries > 0) & (veins == 0), (veins > 0) & (arteries == 0)
        assert only_artery.any() and (labels[only_artery] == label["artery"]).all()
        assert only_vein.any() and (labels[only_vein] == label["vein"]).all()
        assert (labels[(arteries > 0) & (veins > 0)] == label["both"]).all()
        assert (labels[vessels == 0] == label["background"]).all()
        assert set(np.unique(lines[only_artery])) <= {0, label["artery"]}
        assert set(np.unique(lines[only_vein])) <= {0, label["vein"]}
        for name, mask, what in (
            ("vessels.png", vessels, "vessel"),
            ("arteries.png", arteries, "artery"),
            ("veins.png", veins, "vein"),
        ):
            marked = (labels & {"vessel": BOTH, "artery": ARTERY, "vein": VEIN}[what]) > 0
            assert (mask[marked] == said[name][what]).all(), name
            assert (mask[~marked] == said[name]["background"]).all(), name
        assert (
            diameter[vessels == 0] == said["diameter_tenth_um.png"]["on background"]
        ).all()
        # a centreline keeps every pixel of its rule: thinning it takes some away, at
        # the corners, and not many
        if window["window"] == "macula_3x3mm":
            for vessel_type in (ARTERY, VEIN):
                line = (lines & vessel_type) > 0
                assert 0 < line.sum() - thin(line).sum() < 0.1 * line.sum()


def test_the_images_of_a_dataset_are_the_rule_applied_to_its_graph(written: Written) -> None:
    """Every node of the graph lies in a centreline pixel of its own type, and in
    blocks of pixels of every field the images are what the rule gives for the
    segments of the graph: where the vessels are densest, where an artery and a vein
    share pixels, and at a corner of the field. The field is the one that was drawn,
    about its centre at full precision: with the centre as ``windows.csv`` rounds it, a
    node within nanometres of the edge of a pixel is looked for in the wrong one."""
    block = 20
    for eye_id in written.eyes["eye_id"]:
        nodes = written.graph(eye_id)
        segments = network.segments(nodes)
        on_a_vessel = (nodes["parent"] >= 0) | nodes.index.isin(nodes["parent"])
        for _, window in written.windows[written.windows["eye_id"] == eye_id].iterrows():
            centre, side_mm, pixels = written.drawn_about(window)
            assert centre == pytest.approx(geometry_of(window)[0], abs=5.1e-6)
            images = {
                name: written.image(eye_id, window["window"], name)
                for name in (
                    "artery_vein_labels.png",
                    "centrelines.png",
                    "diameter_tenth_um.png",
                )
            }
            labels, lines, diameter = images.values()
            row, column, in_field = pixel_of(nodes["x"], nodes["y"], centre, side_mm, pixels)
            inside = on_a_vessel & in_field
            assert inside.sum() > 500
            at_node = lines[row[inside], column[inside]]
            assert ((at_node & nodes["vtype"][inside]) > 0).all()

            blocks = (labels > 0).reshape(pixels // block, block, pixels // block, block)
            densest = np.unravel_index(blocks.sum(axis=(1, 3)).argmax(), blocks.shape[::2])
            both = (labels == BOTH).reshape(blocks.shape).sum(axis=(1, 3))
            shared = np.unravel_index(both.argmax(), both.shape)
            assert blocks[densest[0], :, densest[1], :].sum() > block and both.max() > 0
            for at_row, at_column in (densest, shared, (0, 0)):
                rows = range(at_row * block, (at_row + 1) * block)
                columns = range(at_column * block, (at_column + 1) * block)
                expected = by_the_rule(segments, centre, side_mm, pixels, rows, columns)
                here = np.ix_(rows, columns)
                assert np.array_equal(labels[here], expected[0])
                assert np.array_equal(lines[here], expected[1])
                assert np.array_equal(diameter[here], expected[2])


def test_the_tables_of_an_eye_are_its_graph(written: Written) -> None:
    said_of_parent = meaning_of("eye_<seed>/nodes.csv", "parent")
    no_parent = int(re.search(r"(-?\d+) for the root of a tree", said_of_parent).group(1))
    kind = codes(meaning_of("eye_<seed>/nodes.csv", "vessel_type"))
    assert kind == codes(meaning_of("eye_<seed>/segments.csv", "vessel_type"))
    assert set(kind) == {"artery", "vein"}
    for eye_id in written.eyes["eye_id"]:
        graph = written.graph(eye_id)
        nodes = pd.read_csv(written.path / eye_id / "nodes.csv")
        assert nodes["node"].tolist() == graph.index.tolist()
        for column, source in (
            ("parent", "parent"),
            ("vessel_type", "vtype"),
            ("site", "site"),
        ):
            assert nodes[column].tolist() == graph[source].tolist()
        assert np.allclose(nodes["x_mm"], graph["x"], atol=5.1e-6)
        assert np.allclose(nodes["y_mm"], graph["y"], atol=5.1e-6)
        assert np.allclose(nodes["diameter_um"], 2000.0 * graph["radius"], atol=5.1e-4)
        assert np.allclose(nodes["flow_mm2"], graph["flow"], atol=5.1e-6)
        # the numbers are rounded, and to the decimals that the README states
        for column, decimals in (
            ("x_mm", 5),
            ("y_mm", 5),
            ("flow_mm2", 5),
            ("diameter_um", 3),
        ):
            assert nodes[column].tolist() == nodes[column].round(decimals).tolist()
            assert nodes[column].tolist() != nodes[column].round(decimals - 2).tolist()
        # two trees: arteries first, one root each, and no vessel wider than its parent
        assert nodes["vessel_type"].is_monotonic_increasing
        assert sorted(nodes.loc[nodes["parent"] < 0, "vessel_type"]) == [ARTERY, VEIN]
        with_parent = nodes[nodes["parent"] >= 0]
        upstream = nodes.set_index("node").loc[with_parent["parent"]]
        assert (
            upstream["vessel_type"].to_numpy() == with_parent["vessel_type"].to_numpy()
        ).all()
        assert (
            with_parent["diameter_um"].to_numpy() <= upstream["diameter_um"].to_numpy()
        ).all()
        # a root has the parent that the dictionary gives it, and nothing else has
        without = nodes[~nodes["parent"].isin(nodes["node"])]
        assert without["parent"].tolist() == [no_parent, no_parent]
        # the two types have the codes of the dictionary: a node of the code of the
        # arteries lies on a pixel of arteries.png, one of the veins on veins.png
        whole = written.windows[
            (written.windows["eye_id"] == eye_id)
            & (written.windows["window"] == "posterior_12x12mm")
        ].iloc[0]
        row, column, inside = pixel_of(graph["x"], graph["y"], *written.drawn_about(whole))
        inside &= (graph["parent"].to_numpy() >= 0) | graph.index.isin(graph["parent"])
        image_of = {"artery": "arteries.png", "vein": "veins.png"}
        for name, other in (("artery", "vein"), ("vein", "artery")):
            mask = written.image(eye_id, whole["window"], image_of[name])
            of_kind = inside & (nodes["vessel_type"].to_numpy() == kind[name])
            of_other = inside & (nodes["vessel_type"].to_numpy() == kind[other])
            assert of_kind.sum() > 1000 and (mask[row[of_kind], column[of_kind]] > 0).all()
            assert (mask[row[of_other], column[of_other]] > 0).mean() < 0.2
        # a diameter is a function of flow and type alone: exactly so in the node table
        # of the package, and as far as their rounding allows in the table of the dataset
        exact = graph.groupby(["vtype", "flow"])["radius"].agg(["min", "max"])
        assert len(exact) > 1000 and (exact["min"] == exact["max"]).all()
        rounded = nodes.groupby(["vessel_type", "flow_mm2"])["diameter_um"].agg(
            ["min", "max"]
        )
        assert (rounded["max"] - rounded["min"]).max() < 0.0021

        # a segment is a node with its parent
        segments = pd.read_csv(written.path / eye_id / "segments.csv")
        assert segments["node"].tolist() == with_parent["node"].tolist()
        assert segments["parent"].tolist() == with_parent["parent"].tolist()
        for column in ("diameter_um", "vessel_type", "flow_mm2"):
            assert segments[column].tolist() == with_parent[column].tolist()
        assert segments["x1_mm"].tolist() == with_parent["x_mm"].tolist()
        assert segments["y1_mm"].tolist() == with_parent["y_mm"].tolist()
        assert segments["x0_mm"].tolist() == upstream["x_mm"].tolist()
        assert segments["y0_mm"].tolist() == upstream["y_mm"].tolist()
        length = np.hypot(
            segments["x1_mm"] - segments["x0_mm"], segments["y1_mm"] - segments["y0_mm"]
        )
        assert np.allclose(segments["length_mm"], length, atol=2.5e-5)
        # each end is at the node that the dictionary says: "x of the parent end"
        places = nodes.set_index("node")
        for column in ("x0_mm", "y0_mm", "x1_mm", "y1_mm"):
            end = re.fullmatch(
                r"[xy] of the (parent|node) end\.",
                meaning_of("eye_<seed>/segments.csv", column),
            ).group(1)
            at_end = places.loc[segments[end], f"{column[0]}_mm"]
            assert segments[column].tolist() == at_end.tolist(), column
        assert segments["x0_mm"].tolist() != segments["x1_mm"].tolist()


def test_eyes_csv_is_what_the_files_of_each_eye_hold(written: Written) -> None:
    assert len(written.eyes) == len(SEEDS)
    for _, eye in written.eyes.iterrows():
        directory = written.path / eye["eye_id"]
        nodes = pd.read_csv(directory / "nodes.csv")
        segments = pd.read_csv(directory / "segments.csv")
        described = written.described(eye["eye_id"])
        assert eye["eye_id"] == f"eye_{eye['seed']}" and described["seed"] == eye["seed"]
        assert bool(eye["development_complete"]) is described["development_complete"] is True
        assert eye["developmental_time_days"] == described["developmental_time_days"] > 100
        assert described["step"] < described["plexus_parameters"]["max_steps"]

        children = nodes["parent"][nodes["parent"] >= 0].value_counts()
        childless = ~nodes["node"].isin(children.index)
        assert (
            eye["nodes"] == len(nodes) and eye["segments"] == len(segments) == len(nodes) - 2
        )
        assert eye["branch_points"] == (children >= 2).sum() > 100
        assert eye["terminals"] == (childless & (nodes["parent"] >= 0)).sum() > 100
        of_artery = segments["vessel_type"] == ARTERY
        graph = written.graph(eye["eye_id"])
        exact = network.segments(graph)
        for name, chosen in (("artery", ARTERY), ("vein", VEIN)):
            length = exact.loc[exact["vtype"] == chosen, "length"].sum()
            assert eye[f"{name}_length_mm"] == pytest.approx(length, abs=6e-6)
            in_table = segments.loc[segments["vessel_type"] == chosen, "length_mm"].sum()
            assert eye[f"{name}_length_mm"] == pytest.approx(in_table, abs=0.05)
        assert eye["artery_length_mm"] != eye["vein_length_mm"]
        assert eye["min_diameter_um"] == pytest.approx(
            segments["diameter_um"].min(), abs=6e-4
        )
        assert eye["max_artery_diameter_um"] == pytest.approx(
            segments.loc[of_artery, "diameter_um"].max(), abs=6e-4
        )
        assert eye["max_vein_diameter_um"] == pytest.approx(
            segments.loc[~of_artery, "diameter_um"].max(), abs=6e-4
        )
        assert eye["max_vein_diameter_um"] != eye["max_artery_diameter_um"]

        # landmarks and traits: those of the engine for this seed
        anatomy = plexus.init_state(int(eye["seed"]), COARSE_PLEXUS)["anat"]
        assert (eye["fovea_x_mm"], eye["fovea_y_mm"]) == (0.0, 0.0)
        for name, value in (
            ("disc_x_mm", anatomy["disc"][0]),
            ("disc_y_mm", anatomy["disc"][1]),
            ("disc_radius_mm", anatomy["disc_radius"]),
            ("cup_radius_mm", anatomy["cup_radius"]),
            ("cup_x_mm", anatomy["cup_center"][0]),
            ("cup_y_mm", anatomy["cup_center"][1]),
            ("avascular_zone_mean_radius_mm", anatomy["eye"]["faz_radius"]),
            ("avascular_zone_oval", anatomy["eye"]["faz_oval"]),
            ("caliber_factor", anatomy["eye"]["caliber"]),
            ("vein_to_artery_factor", anatomy["eye"]["vein_to_artery"]),
            ("macula_site_spacing_mm", anatomy["eye"]["h_macula"]),
        ):
            assert eye[name] == pytest.approx(value, abs=5.1e-6), name
        assert eye["cup_x_mm"] < eye["disc_x_mm"]  # the cup lies temporal of the disc centre
        assert described["anatomy"]["disc"] == pytest.approx(
            [eye["disc_x_mm"], eye["disc_y_mm"]], abs=5.1e-6
        )
        assert described["anatomy"]["disc"] == [anatomy["disc"][0], anatomy["disc"][1]]
        assert eye["shared_edges_left"] == described["geometry_stats"]["shared_edges_left"]
        # the two caliber traits are what the dictionary calls them: factors on the
        # lumen diameter that the flow of a vessel gives, the second on veins alone
        of_eye = {
            "eye_caliber": eye["caliber_factor"],
            "eye_vein_to_artery": eye["vein_to_artery_factor"],
        }
        for vessel_type in (ARTERY, VEIN):
            of_type = graph[graph["vtype"] == vessel_type]
            by_flow = geometry.diameter_um(
                of_type["flow"].to_numpy(), vessel_type, geometry.parameters(of_eye)
            )
            assert np.allclose(2000.0 * of_type["radius"], by_flow, rtol=2e-5, atol=0)

        # the avascular zone: the outline, its mean radius and the area inside it
        outline = pd.read_csv(directory / "avascular_zone_outline.csv")
        x, y = outline["x_mm"].to_numpy(), outline["y_mm"].to_numpy()
        polygon = 0.5 * abs(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
        assert eye["avascular_zone_area_mm2"] == pytest.approx(polygon, rel=3e-4)
        assert eye["avascular_zone_mean_radius_mm"] == pytest.approx(
            outline["radius_mm"].mean(), abs=1e-5
        )
        # its elongation is the second harmonic of the outline, as the dictionary has
        # it, and the outline is more than that: it has a third and a fourth harmonic
        assert "amplitude of the second harmonic" in meaning_of(
            "eyes.csv", "avascular_zone_oval"
        )
        angle, radius = np.deg2rad(outline["angle_deg"]), outline["radius_mm"]
        harmonic = {
            order: 2 * abs((radius * np.exp(1j * order * angle)).mean()) / radius.mean()
            for order in (2, 3, 4)
        }
        assert harmonic[2] == pytest.approx(eye["avascular_zone_oval"], abs=1e-4)
        assert harmonic[3] > 0.01 and harmonic[4] > 0.01
        # the angle runs the way the dictionary says, and x and y are the point there
        said_of_angle = meaning_of("eye_<seed>/avascular_zone_outline.csv", "angle_deg")
        way = re.search(
            r"from (positive|negative) x \(towards the disc\) through (positive|negative) y "
            r"\((superior|inferior)\)",
            said_of_angle,
        ).groups()
        sign = {"positive": 1, "negative": -1}
        assert np.sign(outline["x_mm"][0]) == sign[way[0]] == np.sign(eye["disc_x_mm"])
        assert np.sign(outline["y_mm"][90]) == sign[way[1]]
        assert way[2] == {"positive": "superior", "negative": "inferior"}[way[1]]
        assert outline["y_mm"][0] == 0.0 and abs(outline["x_mm"][90]) < 1e-5
    assert (
        written.eyes["disc_x_mm"].nunique() == written.eyes["nodes"].nunique() == len(SEEDS)
    )


def test_windows_csv_is_what_the_images_and_the_graph_hold(written: Written) -> None:
    eyes = written.eyes.set_index("eye_id")
    for _, window in written.windows.iterrows():
        eye, field = eyes.loc[window["eye_id"]], dataset.FIELDS[window["window"]]
        assert window["seed"] == eye["seed"]
        centre = {
            "macula_3x3mm": (0.0, 0.0),
            "macula_6x6mm": (0.0, 0.0),
            "disc_4p5x4p5mm": (eye["disc_x_mm"], eye["disc_y_mm"]),
            "posterior_12x12mm": (2.4, 0.0),
        }[window["window"]]
        assert geometry_of(window) == (centre, field.side_mm, field.pixels)
        assert window["pixel_um"] == 1000.0 * field.side_mm / field.pixels
        # the centre is rounded, as the dictionary says, and the field was drawn about
        # the one that is not
        drawn_about = written.drawn_about(window)
        assert drawn_about[0] == pytest.approx(centre, abs=5.1e-6)
        assert drawn_about[1:] == (field.side_mm, field.pixels)

        vessels, arteries, veins, zone = (
            written.image(window["eye_id"], window["window"], f"{name}.png") > 0
            for name in ("vessels", "arteries", "veins", "avascular_zone")
        )
        assert vessels.shape == (field.pixels, field.pixels)
        assert window["vessel_area_fraction"] == pytest.approx(vessels.mean(), abs=5.1e-6)
        assert window["artery_area_fraction"] == pytest.approx(arteries.mean(), abs=5.1e-6)
        assert window["vein_area_fraction"] == pytest.approx(veins.mean(), abs=5.1e-6)
        assert window["artery_area_fraction"] != window["vein_area_fraction"]
        assert window["avascular_zone_pixels"] == zone.sum()
        assert window["avascular_zone_pixels_with_vessel"] == (zone & vessels).sum()

        # the vessels whose middle lies in the field, from the graph
        segments = network.segments(written.graph(window["eye_id"]))
        middle_x = (segments["x0"] + segments["x1"]) / 2
        middle_y = (segments["y0"] + segments["y1"]) / 2
        within = (abs(middle_x - drawn_about[0][0]) <= field.side_mm / 2) & (
            abs(middle_y - drawn_about[0][1]) <= field.side_mm / 2
        )
        assert 0.02 < within.mean() < 0.9
        for name, chosen in (
            ("vessel", within),
            ("artery", within & (segments["vtype"] == ARTERY)),
            ("vein", within & (segments["vtype"] == VEIN)),
        ):
            length = segments.loc[chosen, "length"].sum()
            assert window[f"{name}_length_mm"] == pytest.approx(length, abs=6e-6), name
        # which is what the dictionary says, and not the length cut at the edge
        assert "segments whose midpoint lies in the field" in meaning_of(
            "windows.csv", "vessel_length_mm"
        )
        # the two differ by no more than the segments that the edge cuts are long
        inside, cut_by_the_edge = clipped_length(segments, drawn_about[0], field.side_mm)
        assert abs(inside - window["vessel_length_mm"]) <= cut_by_the_edge + 1e-5
        if window["window"] == "macula_3x3mm":
            assert 0 < cut_by_the_edge < 0.1 * inside
    # the zone lies in the fields about the fovea and not in the field about the disc
    zone_pixels = written.windows.groupby("window")["avascular_zone_pixels"]
    assert (
        zone_pixels.min()[["macula_3x3mm", "macula_6x6mm", "posterior_12x12mm"]] > 0
    ).all()
    assert zone_pixels.max()["disc_4p5x4p5mm"] == 0


def test_the_zone_and_the_disc_are_drawn_at_the_landmarks_of_the_eye(
    written: Written,
) -> None:
    eyes = written.eyes.set_index("eye_id")
    part = codes(dataset.IMAGES["disc_and_cup.png"][1])
    in_zone = codes(dataset.IMAGES["avascular_zone.png"][1])
    assert len(set(part.values())) == 3 and len(set(in_zone.values())) == 2
    for _, window in written.windows.iterrows():
        eye = eyes.loc[window["eye_id"]]
        (centre_x, centre_y), side_mm, pixels = geometry_of(window)
        size = side_mm / pixels
        x = centre_x - side_mm / 2 + (np.arange(pixels) + 0.5) * size
        y = centre_y + side_mm / 2 - (np.arange(pixels) + 0.5) * size
        x, y = np.meshgrid(x, y)

        # the avascular zone: the pixels whose centre lies inside the outline
        mask = written.image(window["eye_id"], window["window"], "avascular_zone.png")
        zone = mask == in_zone["inside the planned foveal avascular zone"]
        assert (mask[~zone] == in_zone["outside"]).all()
        outline = pd.read_csv(written.path / window["eye_id"] / "avascular_zone_outline.csv")
        around = np.r_[outline["radius_mm"], outline["radius_mm"][0]]
        radius = np.interp(np.degrees(np.arctan2(y, x)) % 360, np.arange(361), around)
        margin = np.hypot(x, y) - radius
        assert zone[margin < -0.001].all() and not zone[margin > 0.001].any()
        if window["window"] != "disc_4p5x4p5mm":
            area = zone.sum() * size**2
            assert area == pytest.approx(eye["avascular_zone_area_mm2"], rel=0.03)
            assert x[zone].mean() == pytest.approx(0.0, abs=0.03)
            assert y[zone].mean() == pytest.approx(0.0, abs=0.03)
        else:
            assert (mask == in_zone["in a field that does not hold it"]).all()

        # disc and cup: circles about their centres, the cup where it lies on the disc,
        # with the values that the data dictionary gives them
        image = written.image(window["eye_id"], window["window"], "disc_and_cup.png")
        from_disc = np.hypot(x - eye["disc_x_mm"], y - eye["disc_y_mm"])
        from_cup = np.hypot(x - eye["cup_x_mm"], y - eye["cup_y_mm"])
        on_disc, in_cup = from_disc <= eye["disc_radius_mm"], from_cup <= eye["cup_radius_mm"]
        sure = (np.abs(from_disc - eye["disc_radius_mm"]) > 1e-4) & (
            np.abs(from_cup - eye["cup_radius_mm"]) > 1e-4
        )
        expected = np.where(
            on_disc & in_cup,
            part["in the cup"],
            np.where(
                on_disc, part["on the disc outside the cup"], part["outside the optic disc"]
            ),
        )
        assert np.array_equal(image[sure], expected[sure])
        if window["window"] == "disc_4p5x4p5mm":
            assert (image > 0).sum() * size**2 == pytest.approx(
                math.pi * eye["disc_radius_mm"] ** 2, rel=0.01
            )
            assert x[image > 0].mean() == pytest.approx(eye["disc_x_mm"], abs=0.01)
            assert y[image > 0].mean() == pytest.approx(eye["disc_y_mm"], abs=0.01)
            assert x[image == 2].mean() < x[image > 0].mean()  # the cup is temporal
            assert (image == part["in the cup"]).sum() > 1000
        if window["window"].startswith("macula_3x3"):
            assert (image == part["in a field that does not hold the disc"]).all()


# ----------------------------------------------------------------------------
# the README of a dataset, with its formulas and its lines of code run as written
# ----------------------------------------------------------------------------
def span(values: pd.Series, digits: int = 0) -> str:
    """A range as a README prints it: one number where both of its ends print alike."""
    low, high = f"{values.min():,.{digits}f}", f"{values.max():,.{digits}f}"
    return low if low == high else f"{low} to {high}"


def call_of(
    readme: str, monkeypatch: pytest.MonkeyPatch
) -> Tuple[Tuple[Any, ...], Dict[str, Any]]:
    """The arguments of the call that a README gives for making its dataset again: its
    lines are run as they are written, where nothing but Python is at hand, with
    ``write_dataset`` replaced by a function that keeps what it is given."""
    lines = readme.splitlines()
    first = lines.index("    from vivarium_eye_vessels.retina import dataset")
    last = lines.index("    )", first)
    kept: List[Tuple[Tuple[Any, ...], Dict[str, Any]]] = []
    with monkeypatch.context() as patched:
        patched.setattr(
            dataset, "write_dataset", lambda *given, **named: kept.append((given, named))
        )
        exec(textwrap.dedent("\n".join(lines[first : last + 1])), {})
    (call,) = kept
    return call


def test_the_readme_is_computed_from_the_run(
    written: Written, some_fields: Written, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = written.text("README.md")
    flowing = " ".join(text.split())
    assert text.startswith("# Simulated retinal vessels: 2 eyes\n")
    assert "2 simulated healthy eyes, in format version 1 of the dataset" in flowing
    assert "in 4 fields of view" in flowing and "Seeds: 4,3." in flowing
    # the parameters are not the defaults, and the README says which: its call, run as
    # it is written, is the call that made the dataset
    assert "not all are its defaults" in flowing
    assert "params={'h': 0.4, 'h_macula': 0.3, 'h_coarse': 1.0}," in text
    assert '"OUTPUT_DIRECTORY", "4,3",' in text and "vessel_dataset OUTPUT" not in text
    assert call_of(text, monkeypatch) == (
        ("OUTPUT_DIRECTORY", "4,3"),
        dict(fields=list(dataset.FIELDS), previews=True, params=COARSE_PLEXUS),
    )
    for row in (
        "| `macula_3x3mm` | fovea | 3 mm | 600 x 600 | 5 um |",
        "| `macula_6x6mm` | fovea | 6 mm | 600 x 600 | 10 um |",
        "| `disc_4p5x4p5mm` | optic disc | 4.5 mm | 600 x 600 | 7.5 um |",
        "| `posterior_12x12mm` | (2.4, 0) mm | 12 mm | 1200 x 1200 | 10 um |",
    ):
        assert row in text

    # numbers of this run: the place of the disc, the thinnest vessels, the zone
    eyes, windows = written.eyes, written.windows
    assert f"(its centre at {span(eyes['disc_x_mm'], 2)} mm in these eyes)" in flowing
    assert f"lumen diameter of {span(eyes['min_diameter_um'], 1)} um in these eyes" in flowing
    macula = windows[windows["window"] == "macula_3x3mm"]
    zone, entered = (
        macula["avascular_zone_pixels"],
        macula["avascular_zone_pixels_with_vessel"],
    )
    assert (
        f"in the field `macula_3x3mm`, where the zone of an eye has {span(zone)} pixels, "
        f"{entered.mean():.1f} of them are also vessel in the mean of the eyes and "
        f"{entered.max():,} at most"
    ) in flowing
    assert 'pd.read_csv("eye_4/nodes.csv")' in text and '"eye_4/masks/macula_3x3mm/"' in text
    assert (
        "The tables hold rounded numbers: 5 decimals, and 3 for the lumen diameters"
        in flowing
    )

    # what the data are not: the six limits, and what each of them says
    for limit in (
        "1. **These are not OCTA images.** The masks are geometry: clean, binary, without "
        "noise, blur, motion artefacts or projection artefacts. No image of a device is "
        "simulated.",
        "2. **One layer, no capillary mesh.** All vessels lie in one plane.",
        "but not the dense capillary plexuses (superficial, intermediate, deep) that fill an "
        "OCTA image. Vessel density here is therefore far below the perfusion density of a "
        "real OCTA slab.",
        "3. **Healthy eyes only.** No dropout, microaneurysms, neovascularisation or any "
        "other lesion.",
        "4. **The avascular zone is the planned one.** `avascular_zone.png` is the zone that "
        "the model keeps free while the vessels grow.",
        "Without capillaries, the area free of vessels in a mask is much larger than this "
        "zone, and is not an avascular zone in the OCTA sense.",
        "5. **Realism was judged on fundus photographs, and the eyes can be told from "
        "real ones.**",
        "Blind panels rated drawings of an earlier state of the model below the labels of real "
        "eyes and took nearly all of them for simulated, and no panel has judged the eyes as "
        "they are now",
        "the judges were AI vision models, not ophthalmologists",
        "`docs/validation.md` has the evidence and `docs/model.md`, section 10, lists",
        "6. **The number of eyes is a choice.** This dataset holds 2 eyes. Any number can "
        "be made: one seed is one eye, and the command takes any seeds.",
    ):
        assert limit in flowing, limit
    assert "training set" not in flowing and "an example**" not in flowing
    # what it is good for is no more than the limits leave: there is no image to
    # segment, and the planned zone is given, not to be found
    good_for = flowing.split("## What it is good for")[1].split("## What it is not")[0]
    assert "the dataset holds no image to segment" in good_for
    assert "it cannot be recovered from the masks" in good_for
    assert "shape of the avascular zone" not in good_for
    # which is drawn from which, and how it differs from the example before the command
    assert (
        "The images are computed from the node table at its full precision "
        "(`native/vessel_network.parquet`), in a field about its centre at full precision."
    ) in flowing
    assert (
        "ten times a diameter of the tables can differ from the diameter image by one"
        in flowing
    )
    assert "a directory `code/` with the script that made it" in flowing
    assert "is also format version 1, but its images of the vessels are not these" in flowing
    assert "more pixels than a thinned skeleton" in flowing
    # no line of prose runs off the page
    prose = [line for line in text.splitlines() if not line.startswith(("    ", "|", "`viv"))]
    assert max(len(line) for line in prose) <= 88

    # another run, other numbers; one eye, two fields, the zone in the 6 mm field alone
    other = some_fields.text("README.md")
    flowing = " ".join(other.split())
    assert other.startswith("# Simulated retinal vessels: 1 eye\n")
    assert "1 simulated healthy eye, in format version 1" in flowing
    assert "in 2 fields of view" in flowing and "Seeds: 7." in flowing
    assert "fields=['macula_6x6mm', 'disc_4p5x4p5mm'], previews=True," in other
    assert "geometry_params={'eye_caliber': 1.25}," in other
    assert call_of(other, monkeypatch) == (
        ("OUTPUT_DIRECTORY", "7"),
        dict(
            fields=["macula_6x6mm", "disc_4p5x4p5mm"],
            previews=True,
            params=COARSE_PLEXUS,
            geometry_params=WIDER,
        ),
    )
    assert "macula_3x3mm" not in other and "posterior_12x12mm" not in other
    eye, of_macula = some_fields.eyes.iloc[0], some_fields.windows.iloc[0]
    assert f"(its centre at {eye['disc_x_mm']:.2f} mm in this eye)" in flowing
    assert f"lumen diameter of {eye['min_diameter_um']:.1f} um in this eye" in flowing
    assert (
        f"in the field `macula_6x6mm`, {of_macula['avascular_zone_pixels_with_vessel']:,} of "
        f"the {of_macula['avascular_zone_pixels']:,} pixels of the zone are also vessel"
    ) in flowing
    assert "This dataset holds 1 eye. Any number can be made" in flowing


def test_the_numbers_of_the_readme_follow_the_tables(
    written: Written, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the defaults of the model the README names the command, and every number
    that the tables hold moves with them."""
    eyes, windows = written.eyes.copy(), written.windows.copy()
    text = dataset.readme_markdown(eyes, windows)
    assert "    vessel_dataset OUTPUT_DIRECTORY --seeds 4,3\n" in text
    assert "Parameters of the model: its defaults." in " ".join(text.split())
    assert "write_dataset" not in text and "overview.png" in text and "preview.png" in text

    eyes["seed"], eyes["eye_id"] = [2001, 2010], ["eye_2001", "eye_2010"]
    eyes["disc_x_mm"], eyes["min_diameter_um"] = [9.111, 9.444], [1.23, 4.56]
    of_macula = windows["window"] == "macula_3x3mm"
    windows.loc[of_macula, "avascular_zone_pixels"] = [11111, 22222]
    windows.loc[of_macula, "avascular_zone_pixels_with_vessel"] = [10, 333]
    text = dataset.readme_markdown(eyes, windows, previews=False)
    flowing = " ".join(text.split())
    assert "    vessel_dataset OUTPUT_DIRECTORY --seeds 2001,2010 --no-previews\n" in text
    assert "its centre at 9.11 to 9.44 mm" in flowing
    assert "lumen diameter of 1.2 to 4.6 um" in flowing
    assert (
        "has 11,111 to 22,222 pixels, 171.5 of them" in flowing and "333 at most" in flowing
    )
    assert 'pd.read_csv("eye_2001/nodes.csv")' in text
    assert "overview.png" not in text and "preview.png" not in text
    # eyes that print alike are one number and not a range from it to itself
    eyes["disc_x_mm"], eyes["min_diameter_um"] = [4.711, 4.714], [8.66, 8.74]
    windows.loc[of_macula, "avascular_zone_pixels"] = [20000, 20000]
    flowing = " ".join(dataset.readme_markdown(eyes, windows).split())
    assert "its centre at 4.71 mm in these eyes" in flowing
    assert "lumen diameter of 8.7 um in these eyes" in flowing
    assert "has 20,000 pixels, 171.5 of them" in flowing
    assert (
        span(pd.Series([8.66, 8.74]), 1) == "8.7"
        and span(pd.Series([3, 12000])) == "3 to 12,000"
    )

    # fields that are not all of them are named, and so is the lack of the zone
    of_disc = windows[windows["window"] == "disc_4p5x4p5mm"]
    text = dataset.readme_markdown(eyes, of_disc)
    assert "--seeds 2001,2010 --fields disc_4p5x4p5mm\n" in text
    assert "No field of this dataset holds the zone." in " ".join(text.split())
    assert "in 1 field of view" in " ".join(text.split()) and "The field:" in text
    text = dataset.readme_markdown(
        eyes, windows, geometry_params={"twig": np.array([0.5, 24.0])}
    )
    assert "geometry_params={'twig': [0.5, 24.0]}," in text and " params=" not in text
    # numbers of NumPy among the parameters are written as numbers: the call runs
    # where there is no NumPy, and gives the values back
    given = {"h": np.float64(0.4), "disc": (np.float64(4.7), 0.2), "max_steps": np.int64(300)}
    text = dataset.readme_markdown(
        eyes, windows, params=given, geometry_params={"twig": np.array([0.5, 24.0])}
    )
    call = text.split("dataset.write_dataset(")[1].split("\n    )\n")[0]
    assert "params={'h': 0.4, 'disc': (4.7, 0.2), 'max_steps': 300}," in call
    assert "np." not in call and "array" not in call
    (_, seeds), named = call_of(text, monkeypatch)
    assert seeds == "2001,2010"
    assert named["params"] == {"h": 0.4, "disc": (4.7, 0.2), "max_steps": 300}
    assert [type(value) for value in named["params"].values()] == [float, tuple, int]
    assert type(named["params"]["disc"][0]) is float
    assert named["geometry_params"] == {"twig": [0.5, 24.0]}
    # as many eyes as one likes, in the words of the last limit
    many = pd.concat([eyes] * 2500, ignore_index=True)
    many["seed"] = range(1, 5001)
    flowing = " ".join(dataset.readme_markdown(many, windows).split())
    assert "# Simulated retinal vessels: 5,000 eyes" in flowing
    assert "This dataset holds 5,000 eyes. Any number can be made" in flowing


def test_the_command_that_a_readme_gives_is_the_command_of_the_package(
    written: Written, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The line of a README with default parameters is run as it is written, and its
    first word is a console script that the package installs."""
    text = dataset.readme_markdown(written.eyes, written.windows, previews=False)
    (line,) = [line for line in text.splitlines() if line.startswith("    vessel_dataset ")]
    name, directory, *options = line.split()
    assert directory == "OUTPUT_DIRECTORY"
    scripts = runpy.run_path(str(REPOSITORY / "setup.py"), run_name="setup_constants")[
        "CONSOLE_SCRIPTS"
    ]
    assert scripts[name] == "vivarium_eye_vessels.retina.dataset:main"
    assert scripts["vessel_dataset"] == f"{dataset.__name__}:{dataset.main.callback.__name__}"
    assert "vessel_dataset " in (REPOSITORY / "README.rst").read_text(encoding="utf-8")

    calls: List[Tuple[Any, ...]] = []

    def kept(directory: Path, seeds: Any, fields: Any, previews: bool) -> Dict[str, Any]:
        calls.append((directory, seeds, fields, previews))
        return {"eyes": pd.DataFrame({"seed": seeds})}

    monkeypatch.setattr(dataset, "write_dataset", kept)
    result = CliRunner().invoke(dataset.main, [str(tmp_path / "again"), *options])
    assert result.exit_code == 0, result.output
    assert calls == [(tmp_path / "again", SEEDS, list(dataset.FIELDS), False)]


def nearest(centres: np.ndarray, values: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """For every value the index of the centre that is nearest to it, and how far it
    is from that centre."""
    order = np.argsort(centres)
    ordered = centres[order]
    index = np.searchsorted((ordered[:-1] + ordered[1:]) / 2, values)
    return order[index], np.abs(values - ordered[index])


def test_the_formulas_of_the_readme_give_the_pixel_of_a_node(written: Written) -> None:
    """The two lines of the README that give the centre of a pixel in millimetres are
    run as they are written, with the columns of ``windows.csv``: every node of
    ``nodes.csv`` then lies in the pixel that they give, a centreline pixel of its
    type, and row 0 and column 0 are the edges that the README says."""
    text = written.text("README.md")
    flowing = " ".join(text.split())
    formulas = dict(
        line.strip().split(" = ", 1)
        for line in text.splitlines()
        if re.match(r"    [xy]_mm = ", line)
    )
    assert sorted(formulas) == ["x_mm", "y_mm"]
    assert "`centre_x_mm`, `centre_y_mm`, `side_mm` and `pixel_um` of the field in" in flowing
    top, left = re.search(
        r"row 0 is the (superior|inferior) edge and column 0 the edge of (smallest|largest) x",
        flowing,
    ).groups()
    up = re.search(r"positive y is (superior|inferior)", flowing).group(1)
    for _, window in written.windows.iterrows():
        of_field = {
            name: window[name]
            for name in ("centre_x_mm", "centre_y_mm", "side_mm", "pixel_um")
        }
        pixels, size = int(window["pixels"]), window["side_mm"] / window["pixels"]
        x = eval(formulas["x_mm"], {}, dict(of_field, column=np.arange(pixels)))
        y = eval(formulas["y_mm"], {}, dict(of_field, row=np.arange(pixels)))
        assert x.shape == y.shape == (pixels,)
        assert (y[0] > y[-1]) == (top == up) and (x[0] < x[-1]) == (left == "smallest")
        # the field is the square of windows.csv
        assert x.min() == pytest.approx(
            window["centre_x_mm"] - window["side_mm"] / 2 + size / 2
        )
        assert y.max() == pytest.approx(
            window["centre_y_mm"] + window["side_mm"] / 2 - size / 2
        )

        nodes = pd.read_csv(written.path / window["eye_id"] / "nodes.csv")
        on_a_vessel = (nodes["parent"] >= 0) | nodes["node"].isin(nodes["parent"])
        column, beside_x = nearest(x, nodes["x_mm"].to_numpy())
        row, beside_y = nearest(y, nodes["y_mm"].to_numpy())
        # in the field, and not within a tenth of a micrometre of the edge of a pixel,
        # where the rounding of the tables decides
        clear = on_a_vessel & (np.maximum(beside_x, beside_y) < size / 2 - 1e-4)
        assert clear.sum() > 500
        lines = written.image(window["eye_id"], window["window"], "centrelines.png")
        at_node = lines[row[clear], column[clear]]
        assert ((at_node & nodes["vessel_type"][clear]) > 0).all()


def diameters_at_nodes(
    written: Written, window: pd.Series, diameter_um: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """For the nodes of an eye that lie in a field: the lumen diameter (um) that
    ``nodes.csv`` gives each of them, and the value of ``diameter_um``, an image of the
    field, at its pixel."""
    graph = written.graph(window["eye_id"])
    nodes = pd.read_csv(written.path / window["eye_id"] / "nodes.csv")
    row, column, inside = pixel_of(graph["x"], graph["y"], *written.drawn_about(window))
    inside &= graph["parent"].to_numpy() >= 0
    assert inside.sum() > 500
    return nodes["diameter_um"].to_numpy()[inside], diameter_um[row[inside], column[inside]]


def test_the_lines_of_code_in_the_readme_read_the_files(
    written: Written, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The example of the README is run as it is written, in the directory of the
    dataset: its arteries are the arteries, its veins the veins, and its diameters are
    micrometres."""
    code = written.text("README.md").split("```python\n")[1].split("```")[0]
    eye_id, window = written.eyes["eye_id"][0], written.windows.iloc[0]
    assert f'"{eye_id}/nodes.csv"' in code and f'"{eye_id}/masks/{window["window"]}/"' in code
    monkeypatch.chdir(written.path)
    read: Dict[str, Any] = {}
    exec(code, read)
    pd.testing.assert_frame_equal(
        read["nodes"], pd.read_csv(written.path / eye_id / "nodes.csv")
    )
    arteries = written.image(eye_id, window["window"], "arteries.png") > 0
    veins = written.image(eye_id, window["window"], "veins.png") > 0
    assert np.array_equal(read["artery"], arteries) and np.array_equal(read["vein"], veins)
    assert not np.array_equal(arteries, veins)
    # at the pixel of a node the image has the widest lumen there: the node's own
    # vessel or, at times, a wider one beside it
    own, at_node = diameters_at_nodes(written, window, read["diameter_um"])
    assert (at_node >= own - 0.051).all()
    assert np.isclose(at_node, own, atol=0.051).mean() > 0.5
    assert read["diameter_um"].max() <= read["nodes"]["diameter_um"].max() + 0.051


def test_the_diameter_image_is_in_the_unit_that_the_dictionary_gives(
    written: Written,
) -> None:
    depth, said = dataset.IMAGES["diameter_tenth_um.png"]
    part, divisor = re.search(
        r"in (tenths|hundredths) of a micrometre \(divide by (\d+)\)", said
    ).groups()
    assert {"tenths": 10, "hundredths": 100}[part] == int(divisor) and depth == "16 bit"
    for _, window in written.windows.iterrows():
        image = written.image(window["eye_id"], window["window"], "diameter_tenth_um.png")
        own, at_node = diameters_at_nodes(written, window, image / int(divisor))
        # at the pixel of a node: the widest lumen there, which is the node's own
        # vessel or, at times, a wider one beside it
        assert (at_node >= own - 0.051).all()
        assert np.isclose(at_node, own, atol=0.051).mean() > 0.5
    # a lumen of 8 um
    assert dataset.lumen_tenth_um(np.array([0.004])).tolist() == [8 * int(divisor)]


def test_what_the_readme_says_of_the_rule_and_of_the_eye_is_so(written: Written) -> None:
    flowing = " ".join(written.text("README.md").split())
    # the rule of the masks: half of the sub-pixels of a pixel
    sub, sub_again = re.search(r"divided into (\d+) x (\d+) sub-pixels", flowing).groups()
    least, of = re.search(r"at least (\d+) of the (\d+) lie in a lumen", flowing).groups()
    assert int(sub) == int(sub_again) == SUB
    assert int(of) == SUB**2 and int(least) == HALF * SUB**2
    # which eye it is: in a photograph of a right eye the disc is right of the fovea
    eye_shown = re.search(r"a (right|left) eye as a fundus photograph shows it", flowing)
    disc_side = re.search(r"so the disc is on the (right|left)", flowing).group(1)
    mirrored = re.search(r"Mirror x for a (right|left) eye", flowing).group(1)
    assert {eye_shown.group(1), mirrored} == {"right", "left"}
    assert disc_side == eye_shown.group(1)
    assert "the optic disc lies at positive x" in flowing
    assert (written.eyes["disc_x_mm"] > 0).all()
    for _, window in written.windows[
        written.windows["window"] == "posterior_12x12mm"
    ].iterrows():
        on_disc = written.image(window["eye_id"], window["window"], "disc_and_cup.png") > 0
        fovea = pixel_of(np.array([0.0]), np.array([0.0]), *written.drawn_about(window))
        assert fovea[2].all() and on_disc.any()
        right_of_the_fovea = np.nonzero(on_disc)[1].mean() > fovea[1][0]
        assert right_of_the_fovea == (disc_side == "right")


@pytest.mark.parametrize(
    "recorded, as_installed",
    [
        ("1.4.0", True),
        ("0.1.dev26+g76810c3c6", True),
        ("0.1.dev26+g76810c3c6", False),
        (network.NO_VERSION, False),
    ],
)
def test_the_readme_names_the_version_as_far_as_it_is_known(
    recorded: str, as_installed: bool, written: Written, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A version is the version of the code that wrote the dataset only where the
    package runs as it was installed, and it is named without the part that holds a
    commit in a build between two releases."""
    monkeypatch.setattr(network, "package_version", lambda: recorded)
    monkeypatch.setattr(network, "runs_as_installed", lambda: as_installed)
    text = dataset.readme_markdown(written.eyes, written.windows)
    flowing = " ".join(text.split())
    public = recorded.split("+")[0]
    same_versions = "With the same versions of the package and of the libraries it uses, this"
    same_code = (
        "With the same code of the package and the same versions of the libraries it uses, "
        "this"
    )
    if recorded == network.NO_VERSION:
        assert (
            "Made with the Python package `vivarium_eye_vessels`, which was run from its "
            "source without an installation and so names no version. `DATA_DICTIONARY.md`"
        ) in flowing
        assert "version `" not in flowing and network.NO_VERSION not in flowing
    elif as_installed:
        assert (
            f"Made with the Python package `vivarium_eye_vessels`, version `{public}`."
        ) in flowing
        assert "may be newer" not in flowing
    else:
        assert (
            f"Its installation records version `{public}`, but the package was installed in "
            "place or run from another copy of its source, so the code that wrote this "
            "dataset may be newer than that version."
        ) in flowing
    assert (same_versions in flowing) == as_installed
    assert (same_code in flowing) == (not as_installed)
    assert "makes the same files again on a processor of the same kind." in flowing
    assert (
        "the numbers under `native/` then differ in their last digits, the path of a "
        "vessel may be given a node more or less"
    ) in flowing
    # the part of a version that holds a commit is not in the README, which says
    # where the whole version is
    in_full = "`native/vessel_network.json` of every eye has the version in full."
    assert (in_full in flowing) == ("+" in recorded)
    for document in (text, dataset.dictionary_markdown()):
        assert "g76810c3c6" not in document and "+g" not in document
        assert re.search(r"\+g?[0-9a-f]{7,}", document) is None


def test_the_documents_of_a_dataset_name_no_repository_and_no_commit(
    written: Written, some_fields: Written
) -> None:
    for dataset_written in (written, some_fields):
        for name in ("README.md", "DATA_DICTIONARY.md", "data_dictionary.csv"):
            document = dataset_written.text(name)
            for unwanted in ("http", "github", "gitlab", "commit", "www.", ".git"):
                assert unwanted not in document.lower(), (name, unwanted)
            # no owner before the name of the package, as an address of a repository has
            assert re.search(r"[\w.-]+/vivarium_eye_vessels", document) is None, name
            # nor the part of the version of this package that holds a commit, if it has one
            local = network.package_version().partition("+")[2]
            assert not local or local not in document, name


# ----------------------------------------------------------------------------
# pictures, a second run, a choice of fields and of parameters
# ----------------------------------------------------------------------------
def test_the_pictures_show_the_masks_in_colour(written: Written) -> None:
    with Image.open(written.path / "eye_3" / "preview.png") as image:
        sheet = np.array(image)
    side, margin, title = 600, 12, 24
    assert sheet.shape == (side + title + 2 * margin, 4 * (side + margin) + margin, 3)
    assert (sheet[:margin] == 255).all() and (sheet[:, :margin] == 255).all()
    assert (sheet[margin : margin + title] < 128).any(), "the titles"
    for number, field in enumerate(dataset.FIELDS):
        left = margin + number * (side + margin)
        shown = sheet[margin + title : margin + title + side, left : left + side].astype(int)
        labels = written.image("eye_3", field, "artery_vein_labels.png")
        factor = labels.shape[0] // side
        labels = labels[::factor, ::factor] if factor > 1 else labels
        red, green, blue = shown[..., 0], shown[..., 1], shown[..., 2]
        # an artery is red and a vein is blue, where the picture was not resampled much
        reddish, bluish = (red > 150) & (blue < 120), (blue > 150) & (red < 120)
        only_artery = ndimage.binary_erosion(labels == ARTERY)
        only_vein = ndimage.binary_erosion(labels == VEIN)
        assert only_artery.sum() > 50 and reddish[only_artery].mean() > 0.9
        assert only_vein.sum() > 50 and bluish[only_vein].mean() > 0.9
        # and the background is white, but for the outlines of zone, disc and cup
        background = ndimage.binary_erosion(labels == 0, iterations=4)
        assert (shown[background].min(axis=1) > 200).mean() > 0.97
    # the outline of the avascular zone is green, round the fovea of the first field
    centre = sheet[margin + title : margin + title + side, margin : margin + side].astype(int)
    greenish = (centre[..., 1] > 120) & (centre[..., 0] < 100) & (centre[..., 2] < 120)
    zone = written.image("eye_3", "macula_3x3mm", "avascular_zone.png") > 0
    rim = zone & ~ndimage.binary_erosion(zone, iterations=2)
    assert greenish.sum() > 200 and (greenish & rim).sum() > 0.8 * greenish.sum()

    with Image.open(written.path / "overview.png") as image:
        overview = np.array(image)
    tile = dataset.OVERVIEW_PIXELS
    assert overview.shape == (tile + title + 2 * margin, 2 * (tile + margin) + margin, 3)
    first = overview[margin + title :, margin : margin + tile].astype(int)
    second = overview[margin + title :, 2 * margin + tile : 2 * (margin + tile)].astype(int)
    assert ((first[..., 0] > 150) & (first[..., 2] < 120)).sum() > 1000
    assert not np.array_equal(first, second)
    # more eyes than fit in a row go on in the next one
    sheet = dataset.overview(written.path, ["eye_3", "eye_4"] * 3, "macula_6x6mm")
    several = np.array(sheet)
    row_height = tile + title + margin
    assert several.shape[:2] == (2 * row_height + margin, 4 * (tile + margin) + margin)
    second_row = several[margin + row_height + title :]
    assert (second_row[:tile, margin : margin + tile] < 200).any(), "the fifth eye"
    assert (second_row[:, 2 * (tile + margin) :] == 255).all(), "there is no seventh"


def test_two_runs_give_identical_files(some_fields: Written, tmp_path: Path) -> None:
    again = write(tmp_path / "again", **SOME_FIELDS)
    assert again.files() == some_fields.files() and len(again.files()) == 29
    for name in again.files():
        same = (again.path / name).read_bytes() == (some_fields.path / name).read_bytes()
        assert same, name
    pd.testing.assert_frame_equal(again.eyes, some_fields.eyes)
    pd.testing.assert_frame_equal(again.windows, some_fields.windows)


def test_a_dataset_of_some_of_the_fields(some_fields: Written) -> None:
    """The fields that were chosen, in the order of the format, and nothing of the
    others: in the directories, in the tables and in the definitions."""
    chosen = ["macula_6x6mm", "disc_4p5x4p5mm"]
    masks = some_fields.path / "eye_7" / "masks"
    assert sorted(path.name for path in masks.iterdir()) == sorted(chosen)
    for field in chosen:
        assert sorted(path.name for path in (masks / field).iterdir()) == sorted(
            dataset.IMAGES
        )
    assert some_fields.windows["window"].tolist() == chosen
    assert some_fields.eyes["seed"].tolist() == [7]
    assert list(json.loads((some_fields.path / "windows.json").read_text())) == chosen
    dataset.check_dictionary(some_fields.path)
    # the picture of the eye shows its two fields, the overview the wider of them
    with Image.open(some_fields.path / "eye_7" / "preview.png") as image:
        assert image.size == (2 * 612 + 12, 648)
    with Image.open(some_fields.path / "overview.png") as image:
        assert image.size == (dataset.OVERVIEW_PIXELS + 24, dataset.OVERVIEW_PIXELS + 48)
        shown = np.array(image)[36:-12, 12:-12].astype(int)
    labels = some_fields.image("eye_7", "macula_6x6mm", "artery_vein_labels.png")
    reddish = (shown[..., 0] > 150) & (shown[..., 2] < 120)
    arteries = np.array(
        Image.fromarray(((labels == ARTERY) * 255).astype(np.uint8)).resize(shown.shape[:2])
    )
    assert (reddish & (arteries > 128)).sum() > 0.6 * reddish.sum() > 1000
    # an eye in two fields is the same eye: its tables do not depend on the fields
    assert some_fields.eyes["nodes"][0] == len(
        pd.read_csv(some_fields.path / "eye_7" / "nodes.csv")
    )


def test_the_vessels_of_a_dataset_are_those_of_its_parameters(some_fields: Written) -> None:
    """A parameter of the vessel geometry that the dataset was given is the one that
    its eyes were drawn with: its description files say so, and every lumen is as wide
    as the parameter and the traits of ``eyes.csv`` make it."""
    eye = some_fields.eyes.iloc[0]
    described = some_fields.described("eye_7")
    assert described["geometry_parameters"]["eye_caliber"] == WIDER["eye_caliber"] == 1.25
    assert described["plexus_parameters"]["h_macula"] == COARSE_PLEXUS["h_macula"]
    graph = some_fields.graph("eye_7")
    of_eye = {
        "eye_caliber": WIDER["eye_caliber"] * eye["caliber_factor"],
        "eye_vein_to_artery": eye["vein_to_artery_factor"],
    }
    without = dict(of_eye, eye_caliber=eye["caliber_factor"])
    for vessel_type in (ARTERY, VEIN):
        of_type = graph[graph["vtype"] == vessel_type]
        flow, lumen_um = of_type["flow"].to_numpy(), 2000.0 * of_type["radius"].to_numpy()
        by_flow = geometry.diameter_um(flow, vessel_type, geometry.parameters(of_eye))
        assert len(of_type) > 1000
        assert np.allclose(lumen_um, by_flow, rtol=2e-5, atol=0)
        # a quarter wider than the model has them
        plain = geometry.diameter_um(flow, vessel_type, geometry.parameters(without))
        assert np.allclose(lumen_um / plain, WIDER["eye_caliber"], rtol=2e-5, atol=0)
    assert eye["min_diameter_um"] == pytest.approx(2000.0 * graph["radius"].min(), abs=6e-6)


# ----------------------------------------------------------------------------
# what the writing does with its eyes, whatever they are
# ----------------------------------------------------------------------------
def test_the_writing_asks_the_engine_with_its_parameters_and_keeps_its_order(
    handmade: HandmadeEyes, tmp_path: Path
) -> None:
    handmade.options[2] = {"shared_edges_left": 2}
    made = write(
        tmp_path / "eyes",
        [5, 2, 9],
        fields="macula_6x6mm",
        previews=False,
        params={"h": 0.5},
        geometry_params={"eye_caliber": 1.25},
    )
    # every eye was grown and drawn once, in the order of the seeds, with the parameters
    assert handmade.grown == [(seed, {"h": 0.5}) for seed in (5, 2, 9)]
    assert handmade.drawn == [(seed, {"eye_caliber": 1.25}) for seed in (5, 2, 9)]
    assert made.eyes["seed"].tolist() == made.windows["seed"].tolist() == [5, 2, 9]
    assert made.eyes["eye_id"].tolist() == ["eye_5", "eye_2", "eye_9"]
    assert pd.read_csv(made.path / "eyes.csv")["seed"].tolist() == [5, 2, 9]
    assert "Seeds: 5,2,9." in " ".join(made.text("README.md").split())
    assert "params={'h': 0.5}," in made.text("README.md")
    assert "geometry_params={'eye_caliber': 1.25}," in made.text("README.md")
    for eye_id in made.eyes["eye_id"]:
        assert made.described(eye_id)["geometry_parameters"]["eye_caliber"] == 1.25
    # what the geometry counted of an eye is in eyes.csv, where it is not 0 either
    assert made.eyes["shared_edges_left"].tolist() == [0, 2, 0]
    assert pd.read_csv(made.path / "eyes.csv")["shared_edges_left"].tolist() == [0, 2, 0]
    left = [
        made.described(eye_id)["geometry_stats"]["shared_edges_left"]
        for eye_id in made.eyes["eye_id"]
    ]
    assert left == [0, 2, 0]
    assert (
        made.eyes["nodes"].tolist() == [12] * 3 and made.eyes["segments"].tolist() == [10] * 3
    )
    assert made.eyes["disc_x_mm"].nunique() == 3
    dataset.check_dictionary(made.path)
    # an eye whose node table lacks the count is not taken for an eye without such edges
    state, nodes = tiny_eye(handmade.anatomy, 5)
    del nodes.attrs["stats"]["shared_edges_left"]
    with pytest.raises(KeyError, match="shared_edges_left"):
        dataset.eye_summary(state, nodes)


def test_a_field_is_drawn_about_its_centre_at_full_precision(
    handmade: HandmadeEyes, tmp_path: Path
) -> None:
    """The tables hold rounded numbers, the centre of a field among them, and the
    images are drawn from the numbers as they are: a node that the centre of
    ``windows.csv`` would put into the next pixel is drawn in its own."""
    made = write(tmp_path / "eyes", [5], fields="disc_4p5x4p5mm", previews=False)
    window, eye = made.windows.iloc[0], made.eyes.iloc[0]
    graph = made.graph("eye_5")
    disc = tiny_eye(handmade.anatomy, 5)[0]["anat"]["disc"]
    assert made.described("eye_5")["anatomy"]["disc"] == [disc[0], disc[1]]
    # eyes.csv and windows.csv have the centre of the disc at five decimals
    assert window["centre_x_mm"] == eye["disc_x_mm"] == round(disc[0], 5) != disc[0]
    assert disc[0] - window["centre_x_mm"] == pytest.approx(OFF_THE_GRID, rel=1e-3)
    assert window["centre_y_mm"] == eye["disc_y_mm"] == disc[1]
    centre, side_mm, pixels = made.drawn_about(window)
    assert centre == (disc[0], disc[1]) and (side_mm, pixels) == (4.5, 600)

    lines = made.image("eye_5", "disc_4p5x4p5mm", "centrelines.png")
    node = graph.loc[[1]]
    row, column, _ = pixel_of(node["x"], node["y"], centre, side_mm, pixels)
    by_the_table = pixel_of(node["x"], node["y"], *geometry_of(window))
    assert (row[0], column[0]) == (206, 219)
    assert (by_the_table[0][0], by_the_table[1][0]) == (206, 220)
    assert lines[206, 219] == ARTERY and lines[206, 220] == 0
    # every node lies in a centreline pixel of its type, and the image is the rule
    # applied to the graph about that centre
    rows, columns, inside = pixel_of(graph["x"], graph["y"], centre, side_mm, pixels)
    assert inside.sum() >= 4
    assert ((lines[rows[inside], columns[inside]] & graph["vtype"][inside]) > 0).all()
    segments = network.segments(graph)
    block = range(196, 216), range(210, 230)
    expected = by_the_rule(segments, centre, side_mm, pixels, *block)
    assert np.array_equal(lines[np.ix_(*block)], expected[1]) and expected[1].any()
    about_the_table = by_the_rule(segments, geometry_of(window)[0], side_mm, pixels, *block)
    assert not np.array_equal(about_the_table[1], expected[1])

    # the numbers of the tables are rounded, and the description file has them whole
    for table in (made.eyes, made.windows):
        pd.testing.assert_frame_equal(table, table.round(dataset.TABLE_DECIMALS))
    nodes = pd.read_csv(made.path / "eye_5" / "nodes.csv")
    assert nodes["x_mm"][1] == round(graph["x"][1], 5) != graph["x"][1]
    assert nodes["x_mm"].tolist() == graph["x"].round(5).tolist()
    assert nodes["diameter_um"].tolist() == (2000.0 * graph["radius"]).round(3).tolist()


def test_a_file_that_something_else_put_there_does_not_stop_the_dataset(
    handmade: HandmadeEyes, tmp_path: Path
) -> None:
    """A file manager that shows the directory leaves a file in it, and somebody saves
    a note: the dataset is finished all the same, with its README, and says which files
    are not its own."""
    output = tmp_path / "watched"
    field = output / "eye_5" / "masks" / "macula_3x3mm"

    def somebody_else(seed: int) -> None:
        if seed == 2:  # the second eye: the first is written
            (output / ".DS_Store").write_bytes(b"\0")
            (output / "eye_5" / "notes.txt").write_text("to do")
            (field / "Thumbs.db").write_bytes(b"\0")
            shutil.copy(field / "veins.png", field / "capillaries.png")

    handmade.meanwhile = somebody_else
    arguments = [str(output), "--seeds", "5,2", "--fields", "macula_3x3mm", "--no-previews"]
    result = CliRunner().invoke(dataset.main, arguments)
    assert result.exit_code == 0, result.output
    assert result.output.rstrip().endswith(f"Wrote 2 eyes in 1 field to {output}")
    others = [
        ".DS_Store",
        "eye_5/masks/macula_3x3mm/Thumbs.db",
        "eye_5/masks/macula_3x3mm/capillaries.png",
        "eye_5/notes.txt",
    ]
    assert (
        f"Note: {output} also holds '.DS_Store', 'eye_5/masks/macula_3x3mm/Thumbs.db', "
        "'eye_5/masks/macula_3x3mm/capillaries.png' and 1 more, which the dataset did not "
        "write and its data dictionary does not describe."
    ) in result.output
    # the dataset is whole: the files of both eyes, the tables and the README
    ours = [name for name in files_under(output) if name not in others]
    assert len(ours) == 6 + 2 * (5 + len(dataset.IMAGES)) and "README.md" in ours
    assert dataset.check_dictionary(output, written=ours) == others
    assert pd.read_csv(output / "eyes.csv")["seed"].tolist() == [5, 2]
    assert (output / "eye_5" / "notes.txt").read_text() == "to do"
    # taken by itself, the directory holds files that the dictionary does not describe
    with pytest.raises(
        dataset.DatasetError, match=r"does not describe the files \['.DS_Store'"
    ):
        dataset.check_dictionary(output)
    for name in others:
        (output / name).unlink()
    assert dataset.check_dictionary(output) == []

    # nor does such a file hide what does not fit: an image of its own that the
    # dictionary does not describe still leaves the dataset without its README
    images = {name: holds for name, holds in dataset.IMAGES.items() if name != "veins.png"}
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(dataset, "IMAGES", images)
        again = tmp_path / "again"
        field = again / "eye_5" / "masks" / "macula_3x3mm"
        handmade.meanwhile = lambda seed: seed == 2 and (again / ".DS_Store").write_bytes(b"")
        result = CliRunner().invoke(dataset.main, [str(again), *arguments[1:]])
    assert result.exit_code == 1 and "Error: The dataset in" in result.output
    assert (
        "does not describe the files ['eye_2/masks/macula_3x3mm/veins.png'," in result.output
    )
    assert ".DS_Store" not in result.output and "Note:" not in result.output
    assert not (again / "README.md").exists() and (again / ".DS_Store").exists()


def test_an_eye_that_is_not_finished_is_no_eye_of_a_dataset(
    handmade: HandmadeEyes, tmp_path: Path
) -> None:
    """The engine ends development at its step limit whatever the state of the eye,
    and calls that complete. A dataset says that its eyes are finished, so it refuses
    such an eye before anything of it is written."""
    limit = plexus.PARAMS["max_steps"]
    state, nodes = tiny_eye(handmade.anatomy, 5)
    assert dataset.unfinished(state) == "" and state["step"] < limit
    # a finished eye is written: its row, a row for its field, and its files
    of_eye, of_fields = dataset.write_eye(
        tmp_path / "one" / "eye_5", state, nodes, "macula_6x6mm", previews=False
    )
    assert of_eye["nodes"] == 12 and of_eye["development_complete"] is True
    assert [of_field["window"] for of_field in of_fields] == ["macula_6x6mm"]
    written = files_under(tmp_path / "one")
    assert len(written) == 5 + len(dataset.IMAGES)
    assert all(name.startswith("eye_5/") for name in written)
    cut_short = tiny_eye(handmade.anatomy, 5, step=limit)[0]
    assert (
        f"ended by the step limit of the growth engine (max_steps = {limit}) on day {limit}"
        in (dataset.unfinished(cut_short))
    )
    growing = tiny_eye(handmade.anatomy, 5, step=30, done=False)[0]
    assert dataset.unfinished(growing) == "its development is not complete at step 30"
    for refused in (cut_short, growing):
        with pytest.raises(dataset.DatasetError, match="eye_5 is not a finished eye"):
            dataset.write_eye(tmp_path / "alone" / "eye_5", refused, nodes)
    assert not (tmp_path / "alone").exists()

    # the second of three eyes: the first is there, nothing of the second, and the
    # dataset has neither its tables nor its README
    handmade.options[2] = {"step": limit}
    arguments = ["--seeds", "5,2,9", "--fields", "macula_6x6mm", "--no-previews"]
    with pytest.raises(dataset.DatasetError) as refusal:
        dataset.write_dataset(tmp_path / "eyes", [5, 2, 9], "macula_6x6mm", previews=False)
    assert "eye_2 is not a finished eye: its development was ended by the step limit" in str(
        refusal.value
    )
    assert "max_steps" in str(refusal.value) and "leave the seed out" in str(refusal.value)
    assert [seed for seed, _ in handmade.grown] == [5, 2]
    left = files_under(tmp_path / "eyes")
    assert len(left) == 5 + len(dataset.IMAGES) and all(
        name.startswith("eye_5/") for name in left
    )
    # the command says so and ends with an error
    result = CliRunner().invoke(dataset.main, [str(tmp_path / "command"), *arguments])
    assert result.exit_code == 1 and isinstance(result.exception, SystemExit), result.output
    assert "Error: eye_2 is not a finished eye" in result.output
    assert "Wrote" not in result.output and "Usage:" not in result.output
    assert not (tmp_path / "command" / "README.md").exists()


def test_an_eye_that_the_step_limit_of_the_engine_cut_short_is_refused(
    tmp_path: Path,
) -> None:
    """The engine itself: with a few steps the plexus has hardly left the disc, the
    state says done, and the description of the network would say complete."""
    few = dict(COARSE_PLEXUS, max_steps=6)
    state = plexus.run(3, few)
    assert state["done"] and state["step"] == 6
    assert state["trees"][ARTERY].attached.mean() < 0.5, "most of the retina has no vessel"
    assert network.provenance(state, 3)["development_complete"] is True
    assert "max_steps = 6" in dataset.unfinished(state)
    with pytest.raises(
        dataset.DatasetError, match=r"eye_3 is not a finished eye.*max_steps = 6"
    ):
        dataset.write_dataset(tmp_path / "eyes", [3], "macula_6x6mm", False, few)
    assert files_under(tmp_path / "eyes") == []


# ----------------------------------------------------------------------------
# what is refused, and the command
# ----------------------------------------------------------------------------
def everything_under(directory: Path) -> List[str]:
    """Every file, directory and link under a directory, a link that leads nowhere
    among them."""
    found = []
    for folder, directories, files in os.walk(directory):
        found += [Path(folder, name) for name in directories + files]
    return sorted(path.relative_to(directory).as_posix() for path in found)


def no_eye_is_grown(monkeypatch: pytest.MonkeyPatch) -> None:
    def grow(*arguments: Any, **options: Any) -> None:
        raise AssertionError("an eye was grown")

    monkeypatch.setattr(plexus, "run", grow)


def test_nothing_is_grown_or_written_for_arguments_that_are_wrong(
    some_fields: Written, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    no_eye_is_grown(monkeypatch)
    before = some_fields.files()
    with pytest.raises(ValueError, match="eyes is not empty") as refusal:
        dataset.write_dataset(some_fields.path, [1])
    # the refusal names what is there: three of its eight entries, and how many more
    assert (
        "is not empty: it holds 'DATA_DICTIONARY.md', 'README.md', 'data_dictionary.csv' "
        "and 5 more. A dataset is written to a directory that does not exist yet"
    ) in str(refusal.value)
    assert some_fields.files() == before
    (tmp_path / "a_file").write_text("")
    with pytest.raises(ValueError, match="a_file is a file"):
        dataset.write_dataset(tmp_path / "a_file", [1])
    # a file that a file manager left is a file, and the refusal says which it is
    (tmp_path / "shown").mkdir()
    (tmp_path / "shown" / ".DS_Store").write_bytes(b"\0")
    with pytest.raises(ValueError, match=r"shown is not empty: it holds '.DS_Store'\. A"):
        dataset.write_dataset(tmp_path / "shown", [1])
    assert files_under(tmp_path / "shown") == [".DS_Store"]
    new = tmp_path / "new"
    for arguments, named in (
        (dict(seeds="1,one"), "'one'"),
        (dict(seeds=[1], fields="macula"), "Unknown field 'macula'"),
        (dict(seeds=[1], params={"h_macular": 0.3}), r"growth engine.*\['h_macular'\]"),
        (dict(seeds=[1], geometry_params={"twigs": 1.0}), r"vessel geometry.*\['twigs'\]"),
        (dict(seeds=[1], params={"disc": (4.7,)}), "'disc' of the growth engine takes 2"),
    ):
        with pytest.raises(ValueError, match=named):
            dataset.write_dataset(new, **arguments)
    assert not new.exists()
    # an empty directory is as good as none
    new.mkdir()
    assert dataset.unused_directory(new) == new == dataset.unused_directory(str(new))
    # and a directory that is prepared for a dataset is there, with all above it, empty
    deep = tmp_path / "not" / "yet" / "there"
    assert dataset.unused_directory(deep) == deep and not deep.parent.exists()
    assert dataset.prepared_directory(deep) == deep == dataset.prepared_directory(str(deep))
    assert (
        deep.is_dir() and files_under(tmp_path / "not") == [] and list(deep.iterdir()) == []
    )


def test_a_directory_that_takes_no_file_is_refused_before_an_eye_is_grown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A directory may be there, and empty, and not to be written to. That is known
    when a file is put into it, which is done before the first eye and not after it."""
    no_eye_is_grown(monkeypatch)
    closed = tmp_path / "closed"
    closed.mkdir()
    closed.chmod(0o555)
    denied = os.strerror(errno.EACCES)
    if os.access(closed, os.W_OK):
        # an administrator writes where the mode forbids it: the refusal is played

        def refuse(*arguments: Any, **options: Any) -> None:
            raise PermissionError(errno.EACCES, denied, str(options["dir"] / "tmp1234"))

        monkeypatch.setattr(dataset.tempfile, "TemporaryFile", refuse)
    try:
        for place in (closed, closed / "eyes"):
            with pytest.raises(ValueError) as refusal:
                dataset.write_dataset(place, [1])
            assert str(refusal.value) == (
                f"The output directory {place} cannot be made or written to: {denied}."
            )
            result = CliRunner().invoke(dataset.main, [str(place), "--seeds", "1"])
            assert result.exit_code == 2 and "Usage:" in result.output, result.output
            assert f"{place} cannot be made or written to: {denied}." in result.output
        # nothing is left of the directory that could not be used
        assert list(closed.iterdir()) == []
    finally:
        closed.chmod(0o755)


def test_a_file_that_lands_in_the_directory_after_the_command_looked_is_named_as_before(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The command looks at the directory before anything else, and the dataset looks
    again before the first eye. A file that something else puts there between the two
    is refused by name, as it is at the first look, and not with an error of Python."""
    no_eye_is_grown(monkeypatch)
    place = tmp_path / "eyes"
    prepare = dataset.prepared_directory
    looked: list[Path] = []

    def prepared_and_then_used(output_directory: str | Path) -> Path:
        directory = prepare(output_directory)
        looked.append(directory)
        if len(looked) == 1:
            (directory / ".DS_Store").write_bytes(b"\0")
        return directory

    monkeypatch.setattr(dataset, "prepared_directory", prepared_and_then_used)
    result = CliRunner().invoke(dataset.main, [str(place), "--seeds", "1"])
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit), result.output
    assert "Usage:" in result.output and "is not empty: it holds '.DS_Store'" in result.output
    assert [path.name for path in place.iterdir()] == [".DS_Store"]
    with pytest.raises(dataset.UnusableDirectory, match="is not empty"):
        dataset.write_dataset(place, [1])


def test_the_command_writes_a_dataset(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One eye in one field, without pictures."""
    coarse_eyes(monkeypatch)
    output = tmp_path / "shared" / "eyes"
    arguments = [str(output), "--seeds", "8", "--fields", "macula_3x3mm", "--no-previews"]
    result = CliRunner().invoke(dataset.main, arguments)
    assert result.exit_code == 0, result.output
    assert "eye_8:" in result.output and "mm of vessels" in result.output
    assert result.output.rstrip().endswith(f"Wrote 1 eye in 1 field to {output}")
    files = Written(output, pd.DataFrame(), pd.DataFrame()).files()
    assert files == sorted(
        ["DATA_DICTIONARY.md", "README.md", "data_dictionary.csv", "eyes.csv", "windows.csv"]
        + ["windows.json", "eye_8/nodes.csv", "eye_8/segments.csv"]
        + ["eye_8/avascular_zone_outline.csv"]
        + ["eye_8/native/vessel_network.json", "eye_8/native/vessel_network.parquet"]
        + [f"eye_8/masks/macula_3x3mm/{name}" for name in dataset.IMAGES]
    )
    dataset.check_dictionary(output)
    # without pictures neither document speaks of them
    for document in ("README.md", "DATA_DICTIONARY.md", "data_dictionary.csv"):
        text = (output / document).read_text()
        assert "preview.png" not in text and "overview.png" not in text, document
    assert pd.read_csv(output / "eyes.csv")["seed"].tolist() == [8]
    assert pd.read_csv(output / "windows.csv")["window"].tolist() == ["macula_3x3mm"]


def test_the_command_takes_the_seeds_2001_to_2012_and_all_fields_unless_told_otherwise(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: List[Tuple[Any, ...]] = []

    def written(directory: Path, seeds: Any, fields: Any, previews: bool) -> Dict[str, Any]:
        calls.append((directory, seeds, fields, previews))
        return {"eyes": pd.DataFrame({"seed": seeds})}

    monkeypatch.setattr(dataset, "write_dataset", written)
    runner = CliRunner()
    result = runner.invoke(dataset.main, [str(tmp_path / "a")])
    assert result.exit_code == 0, result.output
    assert f"Wrote 12 eyes in 4 fields to {tmp_path / 'a'}" in result.output
    options = [
        "--seeds",
        "5-6, 9",
        "--fields",
        "posterior_12x12mm,macula_3x3mm",
        "--no-previews",
    ]
    result = runner.invoke(dataset.main, [*options, str(tmp_path / "b")])
    assert result.exit_code == 0, result.output
    assert f"Wrote 3 eyes in 2 fields to {tmp_path / 'b'}" in result.output
    assert calls == [
        (tmp_path / "a", list(range(2001, 2013)), list(dataset.FIELDS), True),
        (tmp_path / "b", [5, 6, 9], ["macula_3x3mm", "posterior_12x12mm"], False),
    ]
    help_text = runner.invoke(dataset.main, ["--help"]).output
    for word in ("OUTPUT_DIRECTORY", "--seeds", "2001-2012", "--fields", "--no-previews"):
        assert word in help_text
    assert ",".join(dataset.FIELDS) in "".join(help_text.split())


@pytest.mark.parametrize(
    "arguments, named",
    [
        (["eyes", "--seeds", "2001,abc"], "'abc'"),
        (["eyes", "--seeds", "5-3"], "'5-3'"),
        (["eyes", "--seeds", "-1"], "'-1'"),
        (["eyes", "--seeds", "1.5"], "'1.5'"),
        (["eyes", "--seeds", "7,7"], "Seed 7 is named twice"),
        (["eyes", "--seeds", ""], "at least one seed"),
        (["eyes", "--fields", "macula_3x3mm,fovea"], "Unknown field 'fovea'"),
        (["eyes", "--fields", ","], "at least one field"),
        (["eyes", "--pixels", "100"], "--pixels"),
        (["eyes", "--no-preview"], "--no-preview"),
        (["eyes", "more"], "more"),
        ([], "OUTPUT_DIRECTORY"),
        (["used"], "used is not empty: it holds 'table.csv'."),
        (["used/table.csv"], "table.csv"),
        (["shown"], "shown is not empty: it holds '.DS_Store'."),
        # a directory that cannot be made: below a file, behind a link that leads
        # nowhere, and with a name that no file system takes
        (
            ["used/table.csv/eyes"],
            f"used/table.csv/eyes cannot be made or written to: {os.strerror(errno.ENOTDIR)}",
        ),
        (["dangling"], "dangling is a link to a place that does not exist"),
        (["dangling/eyes"], "dangling/eyes cannot be made or written to"),
        (
            ["e" * 300],
            f"cannot be made or written to: {os.strerror(errno.ENAMETOOLONG)}",
        ),
    ],
)
def test_the_command_refuses_what_it_cannot_do_before_an_eye_is_grown(
    arguments: List[str], named: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    no_eye_is_grown(monkeypatch)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "used").mkdir()
    (tmp_path / "used" / "table.csv").write_text("a,b\n")
    (tmp_path / "shown").mkdir()
    (tmp_path / "shown" / ".DS_Store").write_bytes(b"\0")
    (tmp_path / "dangling").symlink_to("nowhere")
    there = ["dangling", "shown", "shown/.DS_Store", "used", "used/table.csv"]
    assert everything_under(tmp_path) == there
    result = CliRunner().invoke(dataset.main, arguments)
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit), result.output
    assert "Usage:" in result.output and named in result.output
    assert "Traceback" not in result.output
    assert everything_under(tmp_path) == there
    assert (tmp_path / "used" / "table.csv").read_text() == "a,b\n"


def test_the_module_needs_no_simulation_framework() -> None:
    script = (
        "import sys;"
        "from vivarium_eye_vessels.retina import dataset;"
        "assert 'vivarium' not in sys.modules, 'the dataset module imported vivarium';"
        "assert 'pygame' not in sys.modules and 'matplotlib' not in sys.modules"
    )
    subprocess.run([sys.executable, "-c", script], check=True)
