"""The dataset of simulated eyes: how a field is drawn, what a dataset holds and what the
command refuses.

How a field is drawn is checked on hand-made vessels in fields of a few pixels, where
every pixel can be said beforehand, and on random vessels against the rule of the masks
applied to one pixel after the other. What a dataset holds is read back from the files
of small datasets of coarse eyes, which the module writes once: every summary is
computed again from the files, and the images are compared with the rule applied to the
graph that lies beside them. Nothing here needs an eye of the default resolution.
"""

import json
import math
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd
import pytest
from click.testing import CliRunner
from PIL import Image
from scipy import ndimage

from vivarium_eye_vessels.retina import ARTERY, VEIN, dataset, network, plexus

# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
assert set(COARSE_PLEXUS) <= set(plexus.PARAMS), "the engine no longer has these parameters"
SEEDS = [3, 4]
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
        return sorted(
            path.relative_to(self.path).as_posix()
            for path in self.path.rglob("*")
            if path.is_file()
        )

    def graph(self, eye_id: str) -> pd.DataFrame:
        """The node table of an eye at its full precision."""
        return network.load_network(self.path / eye_id / "native" / "vessel_network.parquet")


def write(path: Path, *arguments: Any, **options: Any) -> Written:
    return Written(path, **dataset.write_dataset(path, *arguments, **options))


@pytest.fixture(scope="module")
def written(tmp_path_factory: pytest.TempPathFactory) -> Written:
    """Two coarse eyes in all four fields, with the pictures."""
    return write(tmp_path_factory.mktemp("dataset") / "eyes", SEEDS, params=COARSE_PLEXUS)


SOME_FIELDS = dict(seeds="7", fields="disc_4p5x4p5mm, macula_6x6mm", params=COARSE_PLEXUS)


@pytest.fixture(scope="module")
def some_fields(tmp_path_factory: pytest.TempPathFactory) -> Written:
    """One coarse eye in two of the fields."""
    return write(tmp_path_factory.mktemp("some_fields") / "eyes", **SOME_FIELDS)


def geometry_of(window: pd.Series) -> Tuple[Tuple[float, float], float, int]:
    return (
        (window["centre_x_mm"], window["centre_y_mm"]),
        window["side_mm"],
        int(window["pixels"]),
    )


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
    # the tables that were returned are the tables that were written
    for name, table in (("eyes.csv", written.eyes), ("windows.csv", written.windows)):
        pd.testing.assert_frame_equal(pd.read_csv(written.path / name), table)
    assert written.eyes["eye_id"].tolist() == [f"eye_{seed}" for seed in SEEDS]
    assert written.eyes["seed"].tolist() == SEEDS
    assert written.windows["eye_id"].tolist() == [
        f"eye_{seed}" for seed in SEEDS for _ in range(4)
    ]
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
        assert described["seed"] == seed and described["development_complete"] is True
        assert described["plexus_parameters"]["h"] == COARSE_PLEXUS["h"]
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
    dataset.check_dictionary(some_fields.path, awaited=["README.md"])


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


def test_the_masks_of_a_field_agree_with_each_other(written: Written) -> None:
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


def test_the_images_of_a_dataset_are_the_rule_applied_to_its_graph(written: Written) -> None:
    """Every node of the graph lies in a centreline pixel of its own type, and in
    blocks of pixels of every field the images are what the rule gives for the
    segments of the graph: where the vessels are densest, where an artery and a vein
    share pixels, and at a corner of the field."""
    block = 20
    for eye_id in written.eyes["eye_id"]:
        nodes = written.graph(eye_id)
        segments = network.segments(nodes)
        on_a_vessel = (nodes["parent"] >= 0) | nodes.index.isin(nodes["parent"])
        for _, window in written.windows[written.windows["eye_id"] == eye_id].iterrows():
            centre, side_mm, pixels = geometry_of(window)
            images = {
                name: written.image(eye_id, window["window"], name)
                for name in (
                    "artery_vein_labels.png",
                    "centrelines.png",
                    "diameter_tenth_um.png",
                )
            }
            labels, lines, diameter = images.values()
            size = side_mm / pixels
            column = np.floor((nodes["x"] - (centre[0] - side_mm / 2)) / size).astype(int)
            row = np.floor(((centre[1] + side_mm / 2) - nodes["y"]) / size).astype(int)
            inside = (
                on_a_vessel & (row >= 0) & (row < pixels) & (column >= 0) & (column < pixels)
            )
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


def test_eyes_csv_is_what_the_files_of_each_eye_hold(written: Written) -> None:
    assert len(written.eyes) == len(SEEDS)
    for _, eye in written.eyes.iterrows():
        directory = written.path / eye["eye_id"]
        nodes = pd.read_csv(directory / "nodes.csv")
        segments = pd.read_csv(directory / "segments.csv")
        described = json.loads((directory / "native" / "vessel_network.json").read_text())
        assert eye["eye_id"] == f"eye_{eye['seed']}" and described["seed"] == eye["seed"]
        assert bool(eye["development_complete"]) is described["development_complete"] is True
        assert eye["developmental_time_days"] == described["developmental_time_days"] > 100

        children = nodes["parent"][nodes["parent"] >= 0].value_counts()
        childless = ~nodes["node"].isin(children.index)
        assert (
            eye["nodes"] == len(nodes) and eye["segments"] == len(segments) == len(nodes) - 2
        )
        assert eye["branch_points"] == (children >= 2).sum() > 100
        assert eye["terminals"] == (childless & (nodes["parent"] >= 0)).sum() > 100
        of_artery = segments["vessel_type"] == ARTERY
        exact = network.segments(written.graph(eye["eye_id"]))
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
        assert eye["shared_edges_left"] == described["geometry_stats"]["shared_edges_left"]

        # the avascular zone: the outline, its mean radius and the area inside it
        outline = pd.read_csv(directory / "avascular_zone_outline.csv")
        x, y = outline["x_mm"].to_numpy(), outline["y_mm"].to_numpy()
        polygon = 0.5 * abs(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
        assert eye["avascular_zone_area_mm2"] == pytest.approx(polygon, rel=3e-4)
        assert eye["avascular_zone_mean_radius_mm"] == pytest.approx(
            outline["radius_mm"].mean(), abs=1e-5
        )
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
        within = (abs(middle_x - centre[0]) <= field.side_mm / 2) & (
            abs(middle_y - centre[1]) <= field.side_mm / 2
        )
        assert 0.02 < within.mean() < 0.9
        for name, chosen in (
            ("vessel", within),
            ("artery", within & (segments["vtype"] == ARTERY)),
            ("vein", within & (segments["vtype"] == VEIN)),
        ):
            length = segments.loc[chosen, "length"].sum()
            assert window[f"{name}_length_mm"] == pytest.approx(length, abs=6e-6), name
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
    for _, window in written.windows.iterrows():
        eye = eyes.loc[window["eye_id"]]
        (centre_x, centre_y), side_mm, pixels = geometry_of(window)
        size = side_mm / pixels
        x = centre_x - side_mm / 2 + (np.arange(pixels) + 0.5) * size
        y = centre_y + side_mm / 2 - (np.arange(pixels) + 0.5) * size
        x, y = np.meshgrid(x, y)

        # the avascular zone: the pixels whose centre lies inside the outline
        zone = written.image(window["eye_id"], window["window"], "avascular_zone.png") > 0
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

        # disc and cup: circles about their centres, the cup where it lies on the disc
        image = written.image(window["eye_id"], window["window"], "disc_and_cup.png")
        from_disc = np.hypot(x - eye["disc_x_mm"], y - eye["disc_y_mm"])
        from_cup = np.hypot(x - eye["cup_x_mm"], y - eye["cup_y_mm"])
        on_disc, in_cup = from_disc <= eye["disc_radius_mm"], from_cup <= eye["cup_radius_mm"]
        sure = (np.abs(from_disc - eye["disc_radius_mm"]) > 1e-4) & (
            np.abs(from_cup - eye["cup_radius_mm"]) > 1e-4
        )
        assert np.array_equal(image[sure], (on_disc.astype(int) + (on_disc & in_cup))[sure])
        if window["window"] == "disc_4p5x4p5mm":
            assert (image > 0).sum() * size**2 == pytest.approx(
                math.pi * eye["disc_radius_mm"] ** 2, rel=0.01
            )
            assert x[image > 0].mean() == pytest.approx(eye["disc_x_mm"], abs=0.01)
            assert y[image > 0].mean() == pytest.approx(eye["disc_y_mm"], abs=0.01)
            assert x[image == 2].mean() < x[image > 0].mean()  # the cup is temporal
        if window["window"].startswith("macula_3x3"):
            assert not image.any()


def test_the_readme_is_computed_from_the_run(written: Written, some_fields: Written) -> None:
    text = (written.path / "README.md").read_text()
    flowing = " ".join(text.split())
    assert text.startswith("# Simulated retinal vessels: 2 eyes\n")
    assert "2 simulated healthy eyes, in format version 1 of the dataset" in flowing
    assert f"version `{network.package_version()}`" in flowing
    assert "in 4 fields of view" in flowing and "Seeds: 3-4." in flowing
    # the parameters are not the defaults, and the README says which
    assert "not all are its defaults" in flowing
    assert "params={'h': 0.4, 'h_macula': 0.3, 'h_coarse': 1.0}," in text
    assert '"OUTPUT_DIRECTORY", "3-4",' in text and "vessel_dataset OUTPUT" not in text
    for row in (
        "| `macula_3x3mm` | fovea | 3 mm | 600 x 600 | 5 um |",
        "| `macula_6x6mm` | fovea | 6 mm | 600 x 600 | 10 um |",
        "| `disc_4p5x4p5mm` | optic disc | 4.5 mm | 600 x 600 | 7.5 um |",
        "| `posterior_12x12mm` | (2.4, 0) mm | 12 mm | 1200 x 1200 | 10 um |",
    ):
        assert row in text

    # numbers of this run: the place of the disc, the thinnest vessels, the zone
    eyes, windows = written.eyes, written.windows
    disc = f"{eyes['disc_x_mm'].min():.2f} to {eyes['disc_x_mm'].max():.2f} mm in these eyes"
    assert f"(its centre at {disc})" in flowing
    thinnest = eyes["min_diameter_um"]
    assert f"lumen diameter of {thinnest.min():.1f} to {thinnest.max():.1f} um" in flowing
    macula = windows[windows["window"] == "macula_3x3mm"]
    zone, entered = (
        macula["avascular_zone_pixels"],
        macula["avascular_zone_pixels_with_vessel"],
    )
    assert (
        f"in the field `macula_3x3mm`, where the zone of an eye has {zone.min():,} to "
        f"{zone.max():,} pixels, {entered.mean():.1f} of them are also vessel in the mean of "
        f"the eyes and {entered.max():,} at most"
    ) in flowing
    assert 'pd.read_csv("eye_3/nodes.csv")' in text and '"eye_3/masks/macula_3x3mm/"' in text

    # what the data are not: the six limits
    for limit in (
        "1. **These are not OCTA images.**",
        "2. **One layer, no capillary mesh.**",
        "3. **Healthy eyes only.**",
        "4. **The avascular zone is the planned one.**",
        "5. **Realism was judged on fundus photographs, and the eyes can be told from "
        "real ones.**",
        "6. **2 eyes are an example**, not a training set. Any number can be made",
        "the judges were AI vision models, not ophthalmologists",
        "`docs/validation.md` has the evidence and `docs/model.md`, section 10, lists",
    ):
        assert limit in flowing, limit
    # no address of a repository and no commit; no line of prose runs off the page
    for document in ("README.md", "DATA_DICTIONARY.md"):
        for unwanted in ("http", "github", "commit", "www."):
            assert unwanted not in (written.path / document).read_text().lower()
    prose = [line for line in text.splitlines() if not line.startswith(("    ", "|", "`viv"))]
    assert max(len(line) for line in prose) <= 88

    # another run, other numbers; one eye, two fields, the zone in the 6 mm field alone
    other = (some_fields.path / "README.md").read_text()
    flowing = " ".join(other.split())
    assert other.startswith("# Simulated retinal vessels: 1 eye\n")
    assert "1 simulated healthy eye, in format version 1" in flowing
    assert "in 2 fields of view" in flowing and "Seeds: 7." in flowing
    assert "fields=['macula_6x6mm', 'disc_4p5x4p5mm'], previews=True," in other
    assert "macula_3x3mm" not in other and "posterior_12x12mm" not in other
    eye, of_macula = some_fields.eyes.iloc[0], some_fields.windows.iloc[0]
    assert f"(its centre at {eye['disc_x_mm']:.2f} mm in this eye)" in flowing
    assert f"lumen diameter of {eye['min_diameter_um']:.1f} um in this eye" in flowing
    assert (
        f"in the field `macula_6x6mm`, {of_macula['avascular_zone_pixels_with_vessel']:,} of "
        f"the {of_macula['avascular_zone_pixels']:,} pixels of the zone are also vessel"
    ) in flowing
    assert "6. **1 eye is an example**" in flowing


def test_the_numbers_of_the_readme_follow_the_tables(written: Written) -> None:
    """With the defaults of the model the README names the command, and every number
    that the tables hold moves with them."""
    eyes, windows = written.eyes.copy(), written.windows.copy()
    text = dataset.readme_markdown(eyes, windows)
    assert "    vessel_dataset OUTPUT_DIRECTORY --seeds 3-4\n" in text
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


# ----------------------------------------------------------------------------
# what is refused, and the command
# ----------------------------------------------------------------------------
def no_eye_is_grown(monkeypatch: pytest.MonkeyPatch) -> None:
    def grow(*arguments: Any, **options: Any) -> None:
        raise AssertionError("an eye was grown")

    monkeypatch.setattr(plexus, "run", grow)


def test_nothing_is_grown_or_written_for_arguments_that_are_wrong(
    some_fields: Written, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    no_eye_is_grown(monkeypatch)
    before = some_fields.files()
    with pytest.raises(ValueError, match="eyes is not empty"):
        dataset.write_dataset(some_fields.path, [1])
    assert some_fields.files() == before
    (tmp_path / "a_file").write_text("")
    with pytest.raises(ValueError, match="a_file is a file"):
        dataset.write_dataset(tmp_path / "a_file", [1])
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
        (["used"], "used is not empty"),
        (["used/table.csv"], "table.csv"),
    ],
)
def test_the_command_refuses_what_it_cannot_do_before_an_eye_is_grown(
    arguments: List[str], named: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    no_eye_is_grown(monkeypatch)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "used").mkdir()
    (tmp_path / "used" / "table.csv").write_text("a,b\n")
    result = CliRunner().invoke(dataset.main, arguments)
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit), result.output
    assert "Usage:" in result.output and named in result.output
    left = sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*"))
    assert left == ["used", "used/table.csv"]
    assert (tmp_path / "used" / "table.csv").read_text() == "a,b\n"


def test_the_module_needs_no_simulation_framework() -> None:
    script = (
        "import sys;"
        "from vivarium_eye_vessels.retina import dataset;"
        "assert 'vivarium' not in sys.modules, 'the dataset module imported vivarium';"
        "assert 'pygame' not in sys.modules and 'matplotlib' not in sys.modules"
    )
    subprocess.run([sys.executable, "-c", script], check=True)
