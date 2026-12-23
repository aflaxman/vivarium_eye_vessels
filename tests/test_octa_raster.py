"""The raster of the OCTA instrument: lumen by depth cell, coverage, lines and strokes.

Three kinds of test. The rule of the occupancy is checked on vessels whose cover, cells
and looks can be worked out by hand: a level vessel and a sloped one under their axes,
two vessels that cross, a long straight vessel whose area is known. The function, which
works on all pieces of a size at once, is held against the same rule written out one
piece and one cell at a time (``occupancy_piece_by_piece``): on random pieces, on a
synthetic network of a capillary mesh and three wide vessels, and on a part of a network
with capillary beds where one is cached. The arrays have to be the same to the last
value. Lines and strokes are held against their rules written out point by point and
pixel by pixel, and pieces that are each drawn in a window of their own against the same
pieces drawn one by one.

Nothing is downloaded. The one test that reads a network from outside the package looks
for it in the cache directory and is skipped where it is absent.
"""

import ast
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy import ndimage

from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.vnv import reference_data

# Fine pixel (um) of the device presets: a quarter of the distance between A-scans.
FINE_UM = {
    name: 1000.0 * preset.field_mm / preset.a_scans / 4 for name, preset in PRESETS.items()
}
# A fine pixel for the vessels that are worked out by hand, um.
FINE = 2.5
DZ = raster.DZ_UM

# The long straight vessel of the ramp test lies on a grid of this side and is summed
# over these columns (or rows), which it crosses whole at every angle up to 45 degrees.
RAMP_SIDE = 400
RAMP_SPAN = slice(100, 300)
RAMP_PLACES = np.linspace(0.0, 1.0, 16, endpoint=False)
RAMP_RADII = (0.2, 0.3, 0.45, 0.5, 0.6, 0.7, 0.8, 1.0, 1.5, 2.0, 2.6, 4.0, 8.0, 12.0)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway, because the
    tests of the simulation are collected with these; this file run alone is no other."""
    with np.errstate(all="raise"):
        yield


# ---------------------------------------------------------------------------------------
# The rules, written out plainly
# ---------------------------------------------------------------------------------------


def occupancy_piece_by_piece(
    start: np.ndarray,
    end: np.ndarray,
    depth_um: np.ndarray,
    radius_um: np.ndarray,
    shape: tuple[int, int],
    fine_um: float,
    k_top: int,
    cells: int,
    weight: np.ndarray | None = None,
    looks_rule: str = "plus_one",
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """The rule of the occupancy, one piece and one cell at a time: cover, moving cover
    and looks of the cells, and the number of pieces that were drawn. By the rule
    "plus_one" a lumen has one look and one more for every 5 um of its height, by the
    rule "at_least_one" one for every 5 um of its height and one at the least."""
    rows, cols = shape
    cover = np.zeros((cells, rows, cols), dtype=np.uint8)
    moving = np.zeros((cells, rows, cols), dtype=np.uint8)
    looks = np.zeros((cells, rows, cols), dtype=np.uint8)
    if weight is None:
        weight = np.ones(len(radius_um))
    drawn = 0
    for i in range(len(radius_um)):
        r_um = float(radius_um[i])
        if r_um <= 0.2:
            continue
        r = r_um / fine_um
        (ax, ay), (bx, by) = start[i], end[i]
        x0, x1 = int(np.floor(min(ax, bx) - r - 1)), int(np.ceil(max(ax, bx) + r + 1))
        y0, y1 = int(np.floor(min(ay, by) - r - 1)), int(np.ceil(max(ay, by) + r + 1))
        x0, x1, y0, y1 = max(x0, 0), min(x1, cols), max(y0, 0), min(y1, rows)
        if x1 <= x0 or y1 <= y0:
            continue
        px = np.arange(x0, x1) + 0.5 - ax
        py = (np.arange(y0, y1) + 0.5 - ay)[:, None]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        if l2 > 1e-9:
            t = np.clip((px * dx + py * dy) / l2, 0.0, 1.0)
        else:
            t = np.zeros((y1 - y0, x1 - x0))
        dist = np.hypot(px - t * dx, py - t * dy)
        cov = np.clip(r - dist + 0.5, 0.0, min(1.0, 2.0 * r))
        mask = cov > 0
        if not mask.any():
            continue
        drawn += 1
        zc = depth_um[i, 0] + t * (depth_um[i, 1] - depth_um[i, 0])
        h = np.sqrt(np.maximum(r_um * r_um - (dist * fine_um) ** 2, 0.0))
        klo = np.floor((zc - h) / DZ).astype(int)
        khi = np.floor((zc + h) / DZ).astype(int)
        value = np.round(cov * 255.0).astype(np.uint8)
        moved = np.round(cov * weight[i] * 255.0).astype(np.uint8)
        if looks_rule == "plus_one":
            per_um = 1.0 / DZ + 1.0 / np.maximum(2.0 * h, 1e-9)
        else:
            per_um = np.maximum(1.0 / DZ, 1.0 / np.maximum(2.0 * h, 1e-9))
        first = max(int(klo[mask].min()), k_top)
        last = min(int(khi[mask].max()), k_top + cells - 1)
        for k in range(first, last + 1):
            m = mask & (klo <= k) & (khi >= k)
            if not m.any():
                continue
            window = (k - k_top, slice(y0, y1), slice(x0, x1))
            np.maximum(cover[window], value * m, out=cover[window])
            np.maximum(moving[window], moved * m, out=moving[window])
            top = DZ * k
            hk = np.clip(np.minimum(zc + h, top + DZ) - np.maximum(zc - h, top), 0.0, DZ)
            phi = np.where(h > 1e-6, hk * per_um, 1.0)
            seen = np.clip(np.round(100.0 * phi), 0, 255).astype(np.uint8)
            np.maximum(looks[window], seen * m, out=looks[window])
    return cover, moving, looks, drawn


def lines_point_by_point(
    start: np.ndarray, end: np.ndarray, shape: tuple[int, int], rank: np.ndarray | None = None
) -> np.ndarray:
    """The rule of the lines, one point at a time: the piece on every pixel, -1 for none."""
    rows, cols = shape
    holder = np.full(shape, -1)
    for i in range(len(start)):
        (ax, ay), (bx, by) = start[i], end[i]
        steps = int(np.ceil(np.sqrt((bx - ax) ** 2 + (by - ay) ** 2) / 0.25))
        for step in range(steps + 1):
            share = step / max(steps, 1)
            x, y = (
                (bx, by)
                if step == steps
                else (ax + share * (bx - ax), ay + share * (by - ay))
            )
            col, row = int(np.floor(x)), int(np.floor(y))
            if 0 <= row < rows and 0 <= col < cols:
                holder[row, col] = better(holder[row, col], i, rank)
    return holder


def strokes_pixel_by_pixel(
    start: np.ndarray,
    end: np.ndarray,
    width: np.ndarray,
    shape: tuple[int, int],
    rank: np.ndarray | None = None,
) -> np.ndarray:
    """The rule of the strokes: for every pixel the piece within half a width of whose
    straight line its centre lies, -1 for none."""
    rows, cols = shape
    y, x = np.indices(shape) + 0.5
    holder = np.full(shape, -1)
    for i in range(len(start)):
        (ax, ay), (bx, by) = start[i], end[i]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / l2, 0.0, 1.0) if l2 > 1e-9 else 0.0
        near = np.sqrt((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2) <= width[i] / 2.0
        for row, col in zip(*np.nonzero(near)):
            holder[row, col] = better(holder[row, col], i, rank)
    return holder


def better(holder: int, piece: int, rank: np.ndarray | None) -> int:
    """Which of two pieces has a pixel: the one of larger rank, the earlier among equals."""
    if holder < 0:
        return piece
    if rank is None or rank[piece] == rank[holder]:
        return min(holder, piece)
    return piece if rank[piece] > rank[holder] else holder


# ---------------------------------------------------------------------------------------
# Vessels to draw
# ---------------------------------------------------------------------------------------


def random_pieces(seed: int, fine_um: float, shape: tuple[int, int]) -> dict[str, Any]:
    """Pieces of every sort on and about a grid: lumens from a tenth of a pixel to many
    pixels, level and sloped, some without length, some off the grid, some beyond the
    cells that are asked for, with flow weights from 0 to 1."""
    rng = np.random.default_rng(seed)
    rows, cols = shape
    pieces = 160
    start = np.column_stack(
        [rng.uniform(-25.0, cols + 25.0, pieces), rng.uniform(-25.0, rows + 25.0, pieces)]
    )
    length = rng.choice([0.0, 0.8, 4.0, 6.0, 20.0], pieces, p=[0.05, 0.1, 0.5, 0.3, 0.05])
    angle = rng.uniform(0.0, 2.0 * np.pi, pieces)
    end = start + length[:, None] * np.column_stack([np.cos(angle), np.sin(angle)])
    radius_um = rng.choice([0.1, 0.25, 0.6, 1.0, 2.5, 3.25, 6.0, 15.0, 30.0, 50.0], pieces)
    radius_um = radius_um * rng.uniform(0.8, 1.25, pieces)
    k_top, cells = int(rng.integers(-6, 3)), int(rng.integers(20, 50))
    top_um, bottom_um = DZ * k_top, DZ * (k_top + cells)
    depth = rng.uniform(top_um - 20.0, bottom_um + 20.0, pieces)
    depth_um = np.column_stack(
        [depth, depth + rng.choice([0.0, 0.0, 3.0, -4.0, 20.0], pieces)]
    )
    if seed % 3 == 0:
        # lumens that end on the border of two cells
        depth_um, radius_um = np.round(depth_um * 4) / 4, np.round(radius_um * 4) / 4
    return {
        "start": start,
        "end": end,
        "depth_um": depth_um,
        "radius_um": radius_um,
        "shape": shape,
        "fine_um": fine_um,
        "k_top": k_top,
        "cells": cells,
        "weight": rng.choice([0.0, 0.3, 0.77, 1.0], pieces) if seed % 2 else None,
    }


def synthetic_network() -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """A synthetic network: a mesh of capillaries with a hole in the middle, and three
    wide vessels (lengths in mm, angles from +x towards +y).

    Capillaries of radius 0.00325 at a depth of 0.030: two families of parallel straight
    lines at 20 and 110 degrees, 0.120 apart, the lines of a family at the distances
    (m + 0.5) x 0.120 from the origin, m = -24 ... 23; a piece whose middle lies within
    0.30 of the origin is left out. Wide vessels of radius 0.030 at a depth of 0.040, an
    artery, a vein and an artery: through (0, 0.95) at 8 degrees, through (0, -0.85) at
    -6 degrees and through (-1.0, 0) at 96 degrees. Nodes every 0.010 from -2.8 to +2.8
    along each line; a piece is kept when both its nodes lie in the square of half side
    1.9. Returns the nodes (x, y, depth) and the 24,722 pieces (a, b, radius, kind,
    bed).
    """
    along = np.arange(-2.8, 2.8 + 1e-9, 0.010)
    xs, ys, depths = [], [], []
    a, b, radius, kind, bed = [], [], [], [], []
    nodes = 0

    def line(
        point: tuple[float, float], degrees: float, lumen: float, depth: float, what: int
    ) -> None:
        nonlocal nodes
        angle = np.deg2rad(degrees)
        x, y = point[0] + along * np.cos(angle), point[1] + along * np.sin(angle)
        inside = (np.abs(x) <= 1.9) & (np.abs(y) <= 1.9)
        keep = inside[:-1] & inside[1:]
        if what == 3:
            keep &= np.hypot(0.5 * (x[:-1] + x[1:]), 0.5 * (y[:-1] + y[1:])) >= 0.30
        first = nodes + np.flatnonzero(keep)
        xs.append(x), ys.append(y), depths.append(np.full(len(along), depth))
        a.append(first), b.append(first + 1)
        radius.append(np.full(len(first), lumen)), kind.append(np.full(len(first), what))
        bed.append(np.full(len(first), 0 if what == 3 else 1))
        nodes += len(along)

    for degrees in (20.0, 110.0):
        angle = np.deg2rad(degrees)
        normal = np.array([-np.sin(angle), np.cos(angle)])
        for m in range(-24, 24):
            foot = (m + 0.5) * 0.120 * normal
            line((foot[0], foot[1]), degrees, 0.00325, 0.030, 3)
    line((0.0, 0.95), 8.0, 0.030, 0.040, 1)
    line((0.0, -0.85), -6.0, 0.030, 0.040, 2)
    line((-1.0, 0.0), 96.0, 0.030, 0.040, 1)
    node_table = {
        "x": np.concatenate(xs),
        "y": np.concatenate(ys),
        "depth": np.concatenate(depths),
    }
    pieces = {
        "a": np.concatenate(a),
        "b": np.concatenate(b),
        "radius": np.concatenate(radius),
        "kind": np.concatenate(kind),
        "bed": np.concatenate(bed),
    }
    return node_table, pieces


def on_fine_grid(
    nodes: dict[str, np.ndarray],
    pieces: dict[str, np.ndarray],
    field_mm: float,
    a_scans: int,
    centre: tuple[float, float] = (0.0, 0.0),
) -> dict[str, Any]:
    """The pieces of a network on the fine grid of a square field: four fine pixels to an
    A-scan and a margin of eight A-scans on every side."""
    fine_um = 1000.0 * field_mm / a_scans / 4
    side = 4 * (a_scans + 16)
    col = (nodes["x"] - centre[0] + field_mm / 2) * 1000.0 / fine_um + 32
    row = (field_mm / 2 - (nodes["y"] - centre[1])) * 1000.0 / fine_um + 32
    a, b = pieces["a"], pieces["b"]
    return {
        "start": np.column_stack([col[a], row[a]]),
        "end": np.column_stack([col[b], row[b]]),
        "depth_um": 1000.0 * np.column_stack([nodes["depth"][a], nodes["depth"][b]]),
        "radius_um": 1000.0 * pieces["radius"],
        "shape": (side, side),
        "fine_um": fine_um,
    }


@pytest.fixture(scope="module")
def synthetic() -> dict[str, Any]:
    """The synthetic network on the fine grid of the 3 mm AngioVue preset, with its
    kinds and beds."""
    nodes, pieces = synthetic_network()
    angiovue = PRESETS["angiovue_3mm"]
    drawn = on_fine_grid(nodes, pieces, angiovue.field_mm, angiovue.a_scans)
    return {**drawn, "kind": pieces["kind"], "bed": pieces["bed"]}


def level_vessel(
    radius_um: float,
    depth_um: float,
    row: float = 20.5,
    columns: tuple[float, float] = (5.0, 45.0),
) -> dict[str, Any]:
    """One straight piece along a row of the grid, at one depth."""
    return {
        "start": np.array([[columns[0], row]]),
        "end": np.array([[columns[1], row]]),
        "depth_um": np.array([[depth_um, depth_um]]),
        "radius_um": np.array([radius_um]),
        "shape": (41, 50),
        "fine_um": FINE,
    }


def cells_about(depth_um: float, radius_um: float, spare: int = 2) -> dict[str, int]:
    """Depth cells that hold a lumen at a depth, with cells to spare above and below."""
    k_top = int(np.floor((depth_um - radius_um) / DZ)) - spare
    k_last = int(np.floor((depth_um + radius_um) / DZ)) + spare
    return {"k_top": k_top, "cells": k_last - k_top + 1}


def straight_vessel(
    radius_px: float, degrees: float, place: float, upright: bool
) -> dict[str, Any]:
    """A straight vessel across the whole grid of the ramp test, moved across itself by
    ``place`` pixels; upright, the same vessel with columns and rows exchanged."""
    angle = np.radians(degrees)
    middle = np.array([200.0 + place * np.sin(angle), 200.0 - place * np.cos(angle)])
    reach = 320.0 * np.array([np.cos(angle), np.sin(angle)])
    start, end = (middle - reach)[None, :], (middle + reach)[None, :]
    if upright:
        start, end = start[:, ::-1], end[:, ::-1]
    radius_um = radius_px * FINE
    return {
        "start": start,
        "end": end,
        "depth_um": np.full((1, 2), 100.0),
        "radius_um": np.array([radius_um]),
        "shape": (RAMP_SIDE, RAMP_SIDE),
        "fine_um": FINE,
        **cells_about(100.0, radius_um, spare=0),
    }


def area_over_true(
    radius_px: float, degrees: float, place: float, upright: bool = False
) -> float:
    """The cover of a straight vessel, summed over 200 whole columns of pixels (rows, if
    it is upright), over the area that the vessel has there."""
    vessel = straight_vessel(radius_px, degrees, place, upright)
    flat = raster.occupancy(**vessel).cover.max(axis=0)
    strip = flat[RAMP_SPAN, :] if upright else flat[:, RAMP_SPAN]
    true = 200.0 * 2.0 * radius_px / np.cos(np.radians(degrees))
    return float(strip.sum()) / raster.COVER_FULL / true


# ---------------------------------------------------------------------------------------
# The rule of the occupancy
# ---------------------------------------------------------------------------------------


def test_a_pixel_has_the_cover_the_cells_and_the_looks_of_the_rule() -> None:
    """A level vessel of 3.4 pixels (8.5 um) along the centres of a row, its axis 61.75
    um deep, worked out by hand for the pixels 0, 1 and 2 rows from the axis."""
    vessel = level_vessel(radius_um=4.25, depth_um=61.75)
    cells = raster.occupancy(**vessel, k_top=10, cells=6)
    column = 25

    def of(array: np.ndarray, rows_off: int) -> list[int]:
        return array[:, 20 + rows_off, column].tolist()

    # on the axis: the lumen reaches from 57.5 to 66 um, the cells 11, 12 and 13, with
    # 2.5, 5 and 1 um of it; a look for every (1 / 5 + 1 / 8.5) um
    assert of(cells.cover, 0) == [0, 255, 255, 255, 0, 0]
    assert of(cells.looks, 0) == [0, 79, 159, 32, 0, 0]
    # one pixel (2.5 um) off: half height sqrt(4.25^2 - 2.5^2) = 3.437 um, from 58.31 to
    # 65.19 um: 1.687, 5 and 0.187 um in the same cells
    assert of(cells.cover, 1) == of(cells.cover, -1) == [0, 255, 255, 255, 0, 0]
    assert of(cells.looks, 1) == of(cells.looks, -1) == [0, 58, 173, 6, 0, 0]
    # two pixels off, outside the lumen but on its ramp: 1.7 - 2 + 0.5 = 0.2 of the
    # pixel, in the cell of the axis, with one look
    assert of(cells.cover, 2) == of(cells.cover, -2) == [0, 0, 51, 0, 0, 0]
    assert of(cells.looks, 2) == of(cells.looks, -2) == [0, 0, 100, 0, 0, 0]
    assert not cells.cover[:, 23:, :].any() and not cells.cover[:, :18, :].any()
    assert cells.moving is cells.cover
    assert cells.counts == {
        "pieces": 1,
        "drawn": 1,
        "too_thin": 0,
        "off_grid": 0,
        "beyond_depth_axis": 0,
    }


@pytest.mark.parametrize("radius_um", [2.5, 3.25, 4.0, 10.0, 30.0])
def test_under_its_axis_a_level_vessel_fills_its_cells_and_has_its_looks(
    radius_um: float,
) -> None:
    """A vessel in one piece, at twenty depths, 60 um and up to 4.75 um more: the cells
    are those from floor((z - r) / 5) to floor((z + r) / 5), and the looks in them add
    up to 1 + 2 r / 5 within a hundredth of a look for each cell."""
    for step in range(20):
        depth_um = 60.0 + 0.25 * step
        window = cells_about(depth_um, radius_um)
        cells = raster.occupancy(**level_vessel(radius_um, depth_um), **window)
        cover, looks = cells.cover[:, 20, 25], cells.looks[:, 20, 25]

        first = int(np.floor((depth_um - radius_um) / DZ)) - window["k_top"]
        last = int(np.floor((depth_um + radius_um) / DZ)) - window["k_top"]
        filled = np.flatnonzero(cover)
        assert filled.tolist() == list(range(first, last + 1)), (radius_um, depth_um)
        assert (cover[filled] == 255).all()
        assert not looks[cover == 0].any()
        total = looks.sum() / raster.LOOKS_ONE
        assert abs(total - (1.0 + 2.0 * radius_um / DZ)) <= 0.01 * len(filled)
        assert looks.max() <= 2 * raster.LOOKS_ONE


def test_under_its_axis_a_sloped_vessel_follows_its_axis() -> None:
    """One piece that sinks from 40 to 90 um over a hundred pixels: under every pixel of
    its axis the lumen lies about the depth that the axis has there."""
    radius_um = 3.25
    vessel = {
        "start": np.array([[10.5, 20.5]]),
        "end": np.array([[110.5, 20.5]]),
        "depth_um": np.array([[40.0, 90.0]]),
        "radius_um": np.array([radius_um]),
        "shape": (41, 121),
        "fine_um": FINE,
    }
    cells = raster.occupancy(**vessel, k_top=5, cells=16)
    seen_cells = set()
    for column in range(11, 110):
        depth_um = 40.0 + 0.5 * (column - 10)
        first = int(np.floor((depth_um - radius_um) / DZ)) - 5
        last = int(np.floor((depth_um + radius_um) / DZ)) - 5
        filled = np.flatnonzero(cells.cover[:, 20, column])
        assert filled.tolist() == list(range(first, last + 1)), column
        total = cells.looks[:, 20, column].sum() / raster.LOOKS_ONE
        assert abs(total - (1.0 + 2.0 * radius_um / DZ)) <= 0.01 * len(filled), column
        seen_cells.update(filled.tolist())
    assert seen_cells == set(range(2, 14))


@pytest.mark.parametrize("radius_um", [1.0, 2.5, 3.25, 4.0, 10.0, 30.0])
def test_by_the_other_rule_a_lumen_has_a_look_for_every_cell_of_its_height_and_one_at_least(
    radius_um: float,
) -> None:
    """The rule "at_least_one", on a vessel in one piece at twenty depths: under its axis
    the looks of its cells add up to the larger of 1 and 2 r / 5, within a hundredth of
    a look for each cell, and no cell has more than one. The lumen lies in the same
    cells with the same cover as by the rule "plus_one"."""
    for step in range(20):
        depth_um = 60.0 + 0.25 * step
        window = cells_about(depth_um, radius_um)
        vessel = level_vessel(radius_um, depth_um)
        weight = np.array([0.4])
        cells = raster.occupancy(**vessel, **window, weight=weight, looks_rule="at_least_one")
        as_built = raster.occupancy(**vessel, **window, weight=weight)
        cover, looks = cells.cover[:, 20, 25], cells.looks[:, 20, 25]

        first = int(np.floor((depth_um - radius_um) / DZ)) - window["k_top"]
        last = int(np.floor((depth_um + radius_um) / DZ)) - window["k_top"]
        filled = np.flatnonzero(cover)
        assert filled.tolist() == list(range(first, last + 1)), (radius_um, depth_um)
        assert not looks[cover == 0].any()
        total = looks.sum() / raster.LOOKS_ONE
        assert abs(total - max(1.0, 2.0 * radius_um / DZ)) <= 0.01 * len(filled)
        assert looks.max() <= raster.LOOKS_ONE
        # cover and moving cover do not depend on the rule; the looks do
        np.testing.assert_array_equal(cells.cover, as_built.cover)
        np.testing.assert_array_equal(cells.moving, as_built.moving)
        assert cells.moving is not cells.cover and cells.counts == as_built.counts
        built = as_built.looks[:, 20, 25].sum() / raster.LOOKS_ONE
        assert abs(built - (1.0 + 2.0 * radius_um / DZ)) <= 0.01 * len(filled)
        assert (cells.looks <= as_built.looks).all() and (cells.looks < as_built.looks).any()


def test_the_rule_of_the_looks_is_one_of_two_and_the_first_unless_another_is_named() -> None:
    """With the rule "plus_one" every array is the array of the call that names no
    rule, to the last value; a word that is no rule is refused."""
    for seed in (0, 1, 2, 3):
        pieces = random_pieces(seed, FINE, (90, 120))
        unnamed = raster.occupancy(**pieces)
        named = raster.occupancy(**pieces, looks_rule="plus_one")
        for array in ("cover", "moving", "looks"):
            np.testing.assert_array_equal(getattr(named, array), getattr(unnamed, array))
        assert named.counts == unnamed.counts
        # and by either rule the cells are those of the rule piece by piece
        other = raster.occupancy(**pieces, looks_rule="at_least_one")
        np.testing.assert_array_equal(other.cover, unnamed.cover)
        np.testing.assert_array_equal(other.moving, unnamed.moving)
        assert not np.array_equal(other.looks, unnamed.looks)
        assert_same_cells(other, {**pieces, "looks_rule": "at_least_one"})
    vessel = {**level_vessel(3.25, 62.5), "k_top": 10, "cells": 5}
    for no_rule in ("at_least_two", "plus one", "PLUS_ONE", "", None, 1, True):
        with pytest.raises(
            ValueError, match=r"looks_rule must be one of \['plus_one', 'at_least_one'\]"
        ) as refusal:
            raster.occupancy(**vessel, looks_rule=no_rule)  # type: ignore[arg-type]
        assert repr(no_rule) in str(refusal.value)


def test_where_two_vessels_cross_in_a_cell_the_larger_value_stands() -> None:
    """Two thin vessels cross in one cell: the pixel on both axes has the larger cover,
    the larger moving cover and the larger looks, none of them the sum."""
    crossing = {
        "start": np.array([[5.0, 20.5], [25.5, 5.0]]),
        "end": np.array([[45.0, 20.5], [25.5, 36.0]]),
        "depth_um": np.array([[62.5, 62.5], [62.0, 62.0]]),
        "radius_um": np.array([0.75, 0.5]),
        "shape": (41, 50),
        "fine_um": FINE,
        "k_top": 11,
        "cells": 3,
        "weight": np.array([0.5, 1.0]),
    }
    cells = raster.occupancy(**crossing)

    # the level one: 0.3 pixels, so 0.6 of a pixel, 1.5 um high: 1.3 looks; half its
    # blood moves. The upright one: 0.2 pixels, 0.4 of a pixel, 1 um high: 1.2 looks
    alone_level = (cells.cover[1, 20, 10], cells.moving[1, 20, 10], cells.looks[1, 20, 10])
    alone_upright = (cells.cover[1, 10, 25], cells.moving[1, 10, 25], cells.looks[1, 10, 25])
    both = (cells.cover[1, 20, 25], cells.moving[1, 20, 25], cells.looks[1, 20, 25])
    assert alone_level == (153, 76, 130)
    assert alone_upright == (102, 102, 120)
    assert both == (153, 102, 130)
    assert not cells.cover[0].any() and not cells.cover[2].any()

    each = [
        raster.occupancy(
            **{**crossing, "radius_um": np.where(np.arange(2) == one, radius, 0.0)}
        )
        for one, radius in enumerate(crossing["radius_um"])
    ]
    for name in ("cover", "moving", "looks"):
        larger = np.maximum(getattr(each[0], name), getattr(each[1], name))
        np.testing.assert_array_equal(getattr(cells, name), larger)


def test_a_lumen_narrower_than_a_pixel_covers_at_most_its_width() -> None:
    """On the centres of a row a vessel of 0.4 pixels is 0.4 of each pixel, where a ramp
    without the cap would give 0.7; half a pixel off, it is shared by two rows."""
    thin = level_vessel(radius_um=0.2 * FINE, depth_um=62.5)
    centred = raster.coverage(
        thin["start"], thin["end"], thin["radius_um"], thin["shape"], FINE
    )
    assert centred[0, :, 25].tolist() == [0] * 20 + [102] + [0] * 20

    between = level_vessel(radius_um=0.2 * FINE, depth_um=62.5, row=21.0)
    shared = raster.coverage(
        between["start"], between["end"], between["radius_um"], between["shape"], FINE
    )
    assert shared[0, :, 25].tolist() == [0] * 20 + [51, 51] + [0] * 19


@pytest.mark.parametrize("upright", [False, True])
def test_along_the_grid_the_cover_of_a_vessel_is_its_area(upright: bool) -> None:
    """A long straight vessel along a row, and along a column, at each of 16 places
    within a pixel: the cover summed over 200 whole columns (rows) is the area within
    1.5 % for every radius from 0.2 pixels and within 0.5 % from 0.6 pixels. The rule is
    exact there; what is left is the rounding to 255 levels."""
    for radius in RAMP_RADII:
        ratios = [area_over_true(radius, 0.0, place, upright) for place in RAMP_PLACES]
        allowed = 0.005 if radius >= 0.6 else 0.015
        assert max(abs(ratio - 1.0) for ratio in ratios) <= allowed, (radius, ratios)


@pytest.mark.parametrize("degrees", [15.0, 30.0, 45.0])
def test_across_the_grid_the_cover_of_a_vessel_is_near_its_area(degrees: float) -> None:
    """At an angle to the grid the mean over the 16 places is within 1.5 % from 0.3
    pixels on, and a single place within 13 % up to 1 pixel, 5 % up to 2, 2.5 % up to 4
    and 1.5 % above. A radius on the edge of two bands is held to the wider one: at
    exactly 2 pixels and 45 degrees the rule is a little more than 2.5 % off at one
    place. The sum is over whole columns, not over a square, whose corners would cut a
    slanted vessel."""
    worst = {}
    for radius in RAMP_RADII:
        ratios = np.array([area_over_true(radius, degrees, place) for place in RAMP_PLACES])
        off = float(np.abs(ratios - 1.0).max())
        worst[radius] = off
        if radius < 0.3:
            # no target below 0.3 pixels; what the rule does there is held as it is
            assert off <= 0.30 and abs(ratios.mean() - 1.0) <= 0.035, (radius, ratios)
            continue
        assert abs(ratios.mean() - 1.0) <= 0.015, (radius, ratios.mean())
        allowed = 0.13 if radius <= 1.0 else 0.05 if radius <= 2.0 else 0.025
        allowed = allowed if radius <= 4.0 else 0.015
        assert off <= allowed, (radius, ratios)
    if degrees == 45.0:
        # every column sees the vessel at the same place: here a single place is off
        assert worst[0.5] > 0.08 and worst[2.0] > 0.02
    else:
        assert max(worst.values()) <= 0.002


@pytest.mark.parametrize(
    "radius_px, piece_px, least, most", [(1.3, 4.0, 1.0, 1.02), (12.0, 4.8, 1.03, 1.055)]
)
def test_a_vessel_in_pieces_has_the_cover_of_one_piece_and_no_fewer_looks(
    radius_px: float, piece_px: float, least: float, most: float
) -> None:
    """Pieces meet in rounded ends, and where they overlap the larger value stands. The
    cover of a vessel is therefore the same however it is cut. Its looks are not: near a
    joint a pixel also lies under the rounded end of the next piece, which is a shorter
    chord of lumen about the same depth, and a shorter chord has more looks in the cells
    it fills. Here the axis lies on the border of two cells, where a capillary gains
    most: one of 6.5 um in pieces of 10 um has under 2 % more cover times looks than in
    one piece, a vessel of 60 um in pieces of 12 um about 4 %, most of it in the cells
    about its axis."""
    whole = straight_vessel(radius_px, 30.0, 0.3, upright=False)
    count = round(640.0 / piece_px)
    stops = np.linspace(0.0, 1.0, count + 1)[:, None]
    points = whole["start"] * (1.0 - stops) + whole["end"] * stops
    in_pieces = {
        **whole,
        "start": points[:-1],
        "end": points[1:],
        "depth_um": np.full((count, 2), 100.0),
        "radius_um": np.full(count, whole["radius_um"][0]),
    }
    one, many = raster.occupancy(**whole), raster.occupancy(**in_pieces)

    np.testing.assert_array_equal(many.cover, one.cover)
    assert (many.looks >= one.looks).all() and (many.looks > one.looks).any()
    weighted = [
        (cells.cover[:, :, RAMP_SPAN].astype(float) * cells.looks[:, :, RAMP_SPAN]).sum()
        for cells in (one, many)
    ]
    assert least < weighted[1] / weighted[0] < most
    assert many.looks.max() <= 2 * raster.LOOKS_ONE


def test_a_piece_without_length_is_a_disc_at_the_depth_of_its_start() -> None:
    """A piece whose ends lie at one place of the grid and at two depths is drawn where
    it starts; the vessel that goes on from its end is drawn at the depth of that end."""
    upright = {
        "start": np.array([[20.5, 20.5]]),
        "end": np.array([[20.5, 20.5]]),
        "depth_um": np.array([[32.5, 62.5]]),
        "radius_um": np.array([5.0]),
        "shape": (41, 41),
        "fine_um": FINE,
        "k_top": 0,
        "cells": 16,
    }
    cells = raster.occupancy(**upright)
    assert np.flatnonzero(cells.cover.any(axis=(1, 2))).tolist() == [5, 6, 7]
    # a lumen of 4 pixels: whole pixels to one pixel from the point, half of the next
    assert cells.cover[6, 20, 20:24].tolist() == [255, 255, 128, 0]
    assert cells.cover[6, 18, 22] == 0
    np.testing.assert_array_equal(cells.cover[6], cells.cover[6].T)

    turned = raster.occupancy(**{**upright, "depth_um": upright["depth_um"][:, ::-1]})
    assert np.flatnonzero(turned.cover.any(axis=(1, 2))).tolist() == [11, 12, 13]
    np.testing.assert_array_equal(turned.cover[12], cells.cover[6])


def test_a_lumen_with_a_radius_of_a_fifth_of_a_micrometre_or_less_is_not_drawn() -> None:
    vessel = level_vessel(radius_um=3.0, depth_um=62.5)
    radii = np.array([0.2, 0.2 + 1e-9, 0.0, -1.0])
    four = {
        **vessel,
        "start": np.repeat(vessel["start"], 4, axis=0)
        + np.array([[0.0, -15.0 + 9.0 * i] for i in range(4)]),
        "end": np.repeat(vessel["end"], 4, axis=0)
        + np.array([[0.0, -15.0 + 9.0 * i] for i in range(4)]),
        "depth_um": np.repeat(vessel["depth_um"], 4, axis=0),
        "radius_um": radii,
    }
    cells = raster.occupancy(**four, k_top=10, cells=5)
    rows_with_lumen = np.flatnonzero(cells.cover.any(axis=(0, 2)))
    assert rows_with_lumen.tolist() == [14]
    assert cells.counts == {
        "pieces": 4,
        "drawn": 1,
        "too_thin": 3,
        "off_grid": 0,
        "beyond_depth_axis": 0,
    }
    flat = raster.coverage(four["start"], four["end"], radii, four["shape"], FINE)
    np.testing.assert_array_equal(flat[0], cells.cover.max(axis=0))


# ---------------------------------------------------------------------------------------
# The function against the rule piece by piece
# ---------------------------------------------------------------------------------------


def assert_same_cells(cells: raster.Occupancy, pieces: dict[str, Any]) -> None:
    """The cells are those that the rule gives piece by piece, to the last value."""
    cover, moving, looks, drawn = occupancy_piece_by_piece(**pieces)
    np.testing.assert_array_equal(cells.cover, cover)
    np.testing.assert_array_equal(cells.moving, moving)
    np.testing.assert_array_equal(cells.looks, looks)
    assert cells.counts["drawn"] == drawn


@pytest.mark.parametrize("preset", sorted(FINE_UM))
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_random_pieces_give_the_cells_of_the_rule(preset: str, seed: int) -> None:
    pieces = random_pieces(
        100 * seed + sorted(FINE_UM).index(preset), FINE_UM[preset], (90, 120)
    )
    cells = raster.occupancy(**pieces)

    assert_same_cells(cells, pieces)
    counts = cells.counts
    assert counts["pieces"] == 160
    assert counts["too_thin"] == int((pieces["radius_um"] <= 0.2).sum()) > 0
    assert counts["drawn"] + counts["too_thin"] + counts["off_grid"] == 160
    assert counts["off_grid"] > 0 and counts["beyond_depth_axis"] > 0
    assert cells.cover.any() and cells.looks.any()


def test_the_synthetic_network_gives_the_cells_of_the_rule_in_less_time(
    synthetic: dict[str, Any],
) -> None:
    """The synthetic network on the grid of the 3 mm AngioVue preset, 42 cells from 10 um
    above the inner limiting membrane: the same arrays as piece by piece, and sooner."""
    pieces = {key: synthetic[key] for key in ("start", "end", "depth_um", "radius_um")}
    pieces |= {
        "shape": synthetic["shape"],
        "fine_um": synthetic["fine_um"],
        "k_top": -2,
        "cells": 42,
    }
    assert len(pieces["radius_um"]) == 24722
    assert pieces["shape"] == (1280, 1280)

    began = time.perf_counter()
    cells = raster.occupancy(**pieces)
    at_once = time.perf_counter() - began
    began = time.perf_counter()
    assert_same_cells(cells, pieces)
    one_by_one = time.perf_counter() - began

    assert cells.counts == {
        "pieces": 24722,
        "drawn": 17310,
        "too_thin": 0,
        "off_grid": 7412,
        "beyond_depth_axis": 0,
    }
    # capillaries of 6.5 um at 30 um lie in the cells 5 and 6, wide vessels of 60 um at
    # 40 um in the cells 2 to 13; the first cell held is cell -2
    filled = np.flatnonzero(cells.cover.any(axis=(1, 2))) - 2
    assert filled.tolist() == list(range(2, 14))
    print(
        f"\noccupancy of 24,722 pieces: {at_once:.2f} s at once, {one_by_one:.2f} s one by one"
    )
    assert at_once < one_by_one


def cached_network(name: str) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """A network with capillary beds from the cache directory, or a skipped test."""
    directory = reference_data.get_cache_dir() / "octa_gate"
    files = [directory / f"{name}_{table}.parquet" for table in ("nodes", "segments")]
    if not all(path.is_file() for path in files):
        pytest.skip(f"not cached: the network {name} in {directory}")
    nodes, segments = (pd.read_parquet(path).reset_index(drop=True) for path in files)
    return (
        {column: nodes[column].to_numpy(float) for column in ("x", "y", "depth")},
        {
            "a": segments["a"].to_numpy(),
            "b": segments["b"].to_numpy(),
            "radius": segments["radius"].to_numpy(float),
        },
    )


def test_a_piece_of_a_cached_network_gives_the_cells_of_the_rule() -> None:
    """A window of 1.2 mm of a 6 mm network with its own depths, about its widest
    vessel, on the grid of the 6 mm AngioVue preset."""
    nodes, pieces = cached_network("2001_fovea6mm")
    angiovue = PRESETS["angiovue_6mm_hd"]
    drawn = on_fine_grid(nodes, pieces, angiovue.field_mm, angiovue.a_scans)
    side = drawn["shape"][0]
    middle = 0.5 * (drawn["start"] + drawn["end"])
    in_field = ((middle > 232.0) & (middle < side - 232.0)).all(axis=1)
    widest = int(np.argmax(np.where(in_field, drawn["radius_um"], 0.0)))
    corner = np.floor(middle[widest]) - 160.0
    near = (np.abs(middle - middle[widest]) < 200.0).all(axis=1)
    window = {
        "start": drawn["start"][near] - corner,
        "end": drawn["end"][near] - corner,
        "depth_um": drawn["depth_um"][near],
        "radius_um": drawn["radius_um"][near],
        "shape": (320, 320),
        "fine_um": drawn["fine_um"],
        "k_top": -2,
        "cells": 55,
        "weight": (np.arange(int(near.sum())) * 37 % 11) / 10.0,
    }
    assert window["radius_um"].max() > 20.0 and len(window["radius_um"]) > 1000

    cells = raster.occupancy(**window)

    assert_same_cells(cells, window)
    assert cells.counts["beyond_depth_axis"] == 0
    assert cells.moving is not cells.cover


def test_the_cells_do_not_depend_on_the_order_or_the_batches_of_the_pieces(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pieces = random_pieces(7, FINE_UM["angiovue_3mm"], (90, 120))
    # a piece without length is drawn at the depth of its start: here it has one depth
    no_length = (pieces["start"] == pieces["end"]).all(axis=1)
    pieces["depth_um"][no_length, 1] = pieces["depth_um"][no_length, 0]
    assert no_length.any()
    cells = raster.occupancy(**pieces)

    per_piece = ("start", "end", "depth_um", "radius_um", "weight")
    shuffled = np.random.default_rng(1).permutation(160)
    reordered = {**pieces, **{name: pieces[name][shuffled] for name in per_piece}}
    end_for_end = {
        **pieces,
        "start": pieces["end"],
        "end": pieces["start"],
        "depth_um": pieces["depth_um"][:, ::-1],
    }
    others = [raster.occupancy(**reordered), raster.occupancy(**end_for_end)]
    monkeypatch.setattr(raster, "_BOX_BUDGET", 50)
    others.append(raster.occupancy(**pieces))

    for other in others:
        for name in ("cover", "moving", "looks"):
            np.testing.assert_array_equal(getattr(other, name), getattr(cells, name))
        assert other.counts == cells.counts


def test_a_lumen_is_in_the_same_cells_whichever_cells_are_asked_for() -> None:
    """Cell k holds the depths from 5 k to 5 k + 5 um whatever the first cell is, so a
    taller stack of cells holds a shorter one unchanged."""
    pieces = random_pieces(5, FINE_UM["plex_3mm"], (90, 120))
    k_top, cells = pieces["k_top"], pieces["cells"]
    short = raster.occupancy(**pieces)
    tall = raster.occupancy(**{**pieces, "k_top": k_top - 9, "cells": cells + 20})
    part = raster.occupancy(**{**pieces, "k_top": k_top + 4, "cells": 3})

    assert short.counts["beyond_depth_axis"] > tall.counts["beyond_depth_axis"]
    assert part.counts["beyond_depth_axis"] > short.counts["beyond_depth_axis"]
    assert part.counts["drawn"] == short.counts["drawn"] == tall.counts["drawn"]
    for name in ("cover", "moving", "looks"):
        np.testing.assert_array_equal(
            getattr(tall, name)[9 : 9 + cells], getattr(short, name)
        )
        np.testing.assert_array_equal(getattr(part, name), getattr(short, name)[4:7])


def test_blood_at_rest_covers_and_does_not_move() -> None:
    vessel = level_vessel(radius_um=4.0, depth_um=62.5)
    window = {"k_top": 10, "cells": 5}

    def moving_under_the_axis(weight: Any) -> tuple[int, bool]:
        cells = raster.occupancy(**vessel, **window, weight=weight)
        assert cells.cover[2, 20, 25] == 255
        return int(cells.moving[2, 20, 25]), cells.moving is cells.cover

    assert moving_under_the_axis(None) == (255, True)
    assert moving_under_the_axis([1.0]) == (255, True)
    assert moving_under_the_axis([0.0]) == (0, False)
    assert moving_under_the_axis([0.54]) == (138, False)
    resting = raster.occupancy(**vessel, **window, weight=[0.0])
    assert not resting.moving.any()
    assert resting.cover.any() and resting.looks.any()


def test_the_cells_are_bytes_that_cannot_be_written_to() -> None:
    pieces = random_pieces(3, FINE_UM["triton_6mm"], (60, 70))
    cells = raster.occupancy(**pieces)
    for array in (cells.cover, cells.moving, cells.looks):
        assert array.dtype == np.uint8
        assert array.shape == (pieces["cells"], 60, 70)
        assert not array.flags.writeable
        with pytest.raises(ValueError):
            array[0, 0, 0] = 1
    assert cells.looks.max() <= 2 * raster.LOOKS_ONE
    assert (cells.moving <= cells.cover).all()


def test_no_piece_gives_empty_cells() -> None:
    nothing = np.zeros((0, 2))
    cells = raster.occupancy(nothing, nothing, nothing, np.zeros(0), (8, 9), FINE, -2, 4)
    assert cells.cover.shape == cells.looks.shape == (4, 8, 9)
    assert not cells.cover.any() and not cells.looks.any()
    assert cells.counts == {
        "pieces": 0,
        "drawn": 0,
        "too_thin": 0,
        "off_grid": 0,
        "beyond_depth_axis": 0,
    }
    assert raster.coverage(nothing, nothing, np.zeros(0), (8, 9), FINE).shape == (1, 8, 9)
    assert (raster.lines(nothing, nothing, (8, 9)) == -1).all()
    assert (raster.strokes(nothing, nothing, 2.0, (8, 9)) == -1).all()


def test_a_lumen_wider_than_the_grid_fills_every_cell_that_is_asked_for() -> None:
    """A table in another unit would give such a lumen: it is drawn without a word, and
    the count of pieces beyond the cells says that something is wrong."""
    huge = level_vessel(radius_um=2.0e5, depth_um=62.5)
    cells = raster.occupancy(**huge, k_top=-3, cells=7)
    assert (cells.cover == 255).all()
    # a chord of 400 mm has 5 um in every cell, and a look for each of them
    assert (cells.looks == 100).all()
    assert cells.counts["drawn"] == cells.counts["beyond_depth_axis"] == 1


def test_the_pieces_are_left_as_they_were() -> None:
    pieces = random_pieces(9, FINE_UM["plex_6mm"], (60, 70))
    rank, width = pieces["radius_um"] * 2.0, pieces["radius_um"] / 2.0
    before = {name: np.copy(value) for name, value in pieces.items() if name != "shape"}
    before |= {"rank": rank.copy(), "width": width.copy()}

    raster.occupancy(**pieces)
    flat = (pieces["start"], pieces["end"])
    raster.coverage(*flat, pieces["radius_um"], (60, 70), pieces["fine_um"])
    holder = raster.lines(*flat, (60, 70), rank=rank)
    raster.strokes(*flat, width, (60, 70), rank=rank)
    raster.values_of(holder, rank)

    after = {**pieces, "rank": rank, "width": width}
    for name, value in before.items():
        np.testing.assert_array_equal(after[name], value, err_msg=name)


def test_the_raster_does_not_depend_on_how_numpy_reports_errors() -> None:
    """Inside a simulation numpy is set to raise where it would warn; where nothing has
    set it, it warns of a division by zero, of an overflow and of an invalid number."""
    pieces = random_pieces(4, FINE_UM["angiovue_6mm_hd"], (90, 120))
    flat = {name: pieces[name] for name in ("start", "end", "shape")}
    with np.errstate(divide="warn", over="warn", under="ignore", invalid="warn"):
        ordinary = raster.occupancy(**pieces)
        ordinary_lines = raster.lines(**flat, rank=pieces["radius_um"])
        ordinary_strokes = raster.strokes(**flat, width_px=3.0)
    with np.errstate(all="raise"):
        strict = raster.occupancy(**pieces)
        strict_lines = raster.lines(**flat, rank=pieces["radius_um"])
        strict_strokes = raster.strokes(**flat, width_px=3.0)
    for name in ("cover", "moving", "looks"):
        np.testing.assert_array_equal(getattr(strict, name), getattr(ordinary, name))
    np.testing.assert_array_equal(strict_lines, ordinary_lines)
    np.testing.assert_array_equal(strict_strokes, ordinary_strokes)


# ---------------------------------------------------------------------------------------
# What the functions refuse
# ---------------------------------------------------------------------------------------


def with_one_changed(name: str, value: Any) -> dict[str, Any]:
    """Pieces that can be drawn, but for one argument: ``value``, or what ``value``
    makes of the argument."""
    pieces = random_pieces(1, FINE, (30, 40))
    pieces[name] = value(pieces[name]) if callable(value) else value
    return pieces


def spoiled(row: int, value: float) -> Any:
    """A function that puts ``value`` into the entry of one piece of an array."""

    def spoil(array: np.ndarray) -> np.ndarray:
        array = np.array(array, dtype=float)
        array[row] = value
        return array

    return spoil


@pytest.mark.parametrize(
    "name, value, message",
    [
        ("start", spoiled(3, np.nan), "start of piece 3"),
        ("end", spoiled(5, np.inf), "end of piece 5"),
        ("end", spoiled(5, 1e12), "end of piece 5"),
        ("start", lambda start: start[:, :1], "start must have the shape (160, 2)"),
        ("start", 3.0, "start must have a column and a row"),
        ("end", lambda end: end[:-1], "end must have the shape (160, 2)"),
        ("depth_um", spoiled(7, np.nan), "depth_um of piece 7"),
        ("depth_um", lambda depth: depth[:, 0], "depth_um must have the shape (160, 2)"),
        ("radius_um", spoiled(2, np.nan), "radius_um of piece 2"),
        ("radius_um", lambda radius: radius[:10], "radius_um must have the shape (160,)"),
        ("radius_um", "wide", "radius_um must hold numbers"),
        ("weight", spoiled(4, 1.5), "weight of piece 4 is 1.5"),
        ("weight", spoiled(4, -0.1), "weight of piece 4 is -0.1"),
        ("weight", spoiled(9, np.nan), "weight of piece 9"),
        ("weight", lambda weight: weight[:3], "weight must have the shape (160,)"),
        ("shape", (30,), "shape must be (rows, columns)"),
        ("shape", (30, 0), "the columns of shape must be at least 1"),
        ("shape", (2.5, 40), "the rows of shape must be a whole number"),
        ("shape", (True, 40), "the rows of shape must be a whole number"),
        ("fine_um", 0.0, "fine_um must be above 0"),
        ("fine_um", np.nan, "fine_um must be above 0"),
        ("fine_um", "fine", "fine_um must be a number"),
        ("k_top", 1.5, "k_top must be a whole number"),
        ("cells", 0, "cells must be at least 1"),
        ("cells", 12.0, "cells must be a whole number"),
    ],
)
def test_what_cannot_be_drawn_is_refused_by_name(name: str, value: Any, message: str) -> None:
    with pytest.raises(ValueError, match=message.replace("(", r"\(").replace(")", r"\)")):
        raster.occupancy(**with_one_changed(name, value))


def test_the_other_functions_refuse_what_they_cannot_use() -> None:
    pieces = random_pieces(1, FINE, (30, 40))
    start, end, radius_um = pieces["start"], pieces["end"], pieces["radius_um"]
    with pytest.raises(ValueError, match="group must hold a whole number for every piece"):
        raster.coverage(start, end, radius_um, (30, 40), FINE, group=np.zeros(160))
    with pytest.raises(ValueError, match="group must hold a whole number for every piece"):
        raster.coverage(start, end, radius_um, (30, 40), FINE, group=np.zeros(3, dtype=int))
    with pytest.raises(ValueError, match="group of piece 7 is 3: not in 0 to 2"):
        group = np.zeros(160, dtype=int)
        group[7] = 3
        raster.coverage(start, end, radius_um, (30, 40), FINE, group=group, groups=3)
    with pytest.raises(ValueError, match="groups must be at least 1"):
        raster.coverage(start, end, radius_um, (30, 40), FINE, groups=0)
    with pytest.raises(ValueError, match="start of piece 0"):
        raster.lines(spoiled(0, np.nan)(start), end, (30, 40))
    with pytest.raises(ValueError, match="rank must have the shape"):
        raster.lines(start, end, (30, 40), rank=radius_um[:5])
    with pytest.raises(ValueError, match="rank of piece 1"):
        raster.strokes(start, end, 2.0, (30, 40), rank=spoiled(1, np.nan)(radius_um))
    with pytest.raises(
        ValueError, match="width_px must be one number, or one for every piece"
    ):
        raster.strokes(start, end, np.ones(7), (30, 40))
    for width in (-1.0, np.nan, np.inf):
        with pytest.raises(ValueError, match="width_px must be finite and not below 0"):
            raster.strokes(start, end, width, (30, 40))
    with pytest.raises(ValueError, match="shape must be"):
        raster.strokes(start, end, 2.0, 30)
    holder = raster.lines(start, end, (30, 40))
    with pytest.raises(ValueError, match="value has 3 entries"):
        raster.values_of(holder, np.ones(3))
    with pytest.raises(ValueError, match="holder must hold piece numbers"):
        raster.values_of(holder.astype(float), radius_um)


# ---------------------------------------------------------------------------------------
# Coverage
# ---------------------------------------------------------------------------------------


def test_the_coverage_is_the_largest_cover_of_a_pixel_over_all_cells() -> None:
    pieces = random_pieces(2, FINE_UM["triton_3mm"], (90, 120))
    every_cell = {**pieces, "k_top": -40, "cells": 120}
    cells = raster.occupancy(**every_cell)
    assert cells.counts["beyond_depth_axis"] == 0

    flat = raster.coverage(
        pieces["start"],
        pieces["end"],
        pieces["radius_um"],
        pieces["shape"],
        pieces["fine_um"],
    )

    assert flat.dtype == np.uint8 and flat.shape == (1, 90, 120)
    np.testing.assert_array_equal(flat[0], cells.cover.max(axis=0))


def test_the_coverage_of_a_group_is_that_of_its_pieces_alone(
    synthetic: dict[str, Any],
) -> None:
    """By kind and by bed, on the synthetic network: arteries, veins and capillaries;
    the capillaries are bed 0 and the wide vessels bed 1."""
    arguments = [
        synthetic[name] for name in ("start", "end", "radius_um", "shape", "fine_um")
    ]
    start, end, radius_um, shape, fine_um = arguments
    kind, bed = synthetic["kind"], synthetic["bed"]

    by_kind = raster.coverage(*arguments, group=kind - 1, groups=3)
    by_bed = raster.coverage(*arguments, group=bed, groups=5)
    of_all = raster.coverage(*arguments)

    assert by_kind.shape == (3, 1280, 1280) and by_bed.shape == (5, 1280, 1280)
    for group in range(3):
        own = kind == group + 1
        alone = raster.coverage(start[own], end[own], radius_um[own], shape, fine_um)
        np.testing.assert_array_equal(by_kind[group], alone[0])
        assert alone.any()
    np.testing.assert_array_equal(by_kind.max(axis=0), of_all[0])
    np.testing.assert_array_equal(by_bed[0], by_kind[2])
    np.testing.assert_array_equal(by_bed[1], np.maximum(by_kind[0], by_kind[1]))
    assert not by_bed[2:].any()

    def share_of_the_field(cover: np.ndarray) -> float:
        return float(cover[32:-32, 32:-32].mean()) / raster.COVER_FULL

    # The field of 3 mm by 3 mm. Three vessels of 60 um cross it whole, at 8, 6 and 6
    # degrees to its sides, and the third crosses the other two at 88 and 102 degrees.
    crossed = 3.0 * (1.0 / np.cos(np.radians(8.0)) + 2.0 / np.cos(np.radians(6.0)))
    twice = 0.060**2 * (1.0 / np.sin(np.radians(88.0)) + 1.0 / np.sin(np.radians(102.0)))
    wide = (0.060 * crossed - twice) / 9.0
    assert share_of_the_field(by_kind[:2].max(axis=0)) == pytest.approx(wide, rel=0.003)
    # Two families of capillaries of 6.5 um, 120 um apart, at right angles; the hole
    # about the origin has a ragged edge, pieces of 10 um being left out whole.
    one_family = 0.0065 / 0.120
    mesh = (2.0 * one_family - one_family**2) * (1.0 - np.pi * 0.30**2 / 9.0)
    assert share_of_the_field(by_kind[2]) == pytest.approx(mesh, rel=0.01)


# ---------------------------------------------------------------------------------------
# Lines and strokes
# ---------------------------------------------------------------------------------------


def flat_pieces(seed: int, pieces: int = 60) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pieces on and about a grid of 40 rows and 50 columns, with ranks that repeat."""
    rng = np.random.default_rng(seed)
    start = np.column_stack(
        [rng.uniform(-8.0, 58.0, pieces), rng.uniform(-8.0, 48.0, pieces)]
    )
    length = rng.choice([0.0, 0.1, 1.5, 4.0, 30.0], pieces, p=[0.05, 0.1, 0.4, 0.35, 0.1])
    angle = rng.uniform(0.0, 2.0 * np.pi, pieces)
    end = start + length[:, None] * np.column_stack([np.cos(angle), np.sin(angle)])
    return start, end, rng.choice([3.0, 6.5, 6.5, 20.0], pieces)


def test_a_line_marks_the_pixels_that_hold_its_points() -> None:
    start = np.array([[2.5, 3.5], [10.2, 1.9], [20.0, 6.0], [30.0, 2.0]])
    end = np.array([[7.5, 3.5], [10.2, 1.9], [23.0, 9.0], [30.0, 6.999]])
    holder = raster.lines(start, end, (12, 40))

    marked = {
        (int(row), int(col)): int(holder[row, col]) for row, col in np.argwhere(holder >= 0)
    }
    level = {(3, col): 0 for col in range(2, 8)}
    point = {(1, 10): 1}
    # on the diagonal through the corners of the pixels a point belongs to the pixel
    # whose upper left corner it is; the last point is the end itself
    diagonal = {(6, 20): 2, (7, 21): 2, (8, 22): 2, (9, 23): 2}
    # along the edge of two columns the points belong to the right one
    upright = {(row, 30): 3 for row in range(2, 7)}
    assert marked == level | point | diagonal | upright
    assert holder.dtype.kind == "i" and holder.shape == (12, 40)


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_random_lines_are_those_of_the_rule(
    seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    start, end, rank = flat_pieces(seed)
    plain = raster.lines(start, end, (40, 50))
    ranked = raster.lines(start, end, (40, 50), rank=rank)

    np.testing.assert_array_equal(plain, lines_point_by_point(start, end, (40, 50)))
    np.testing.assert_array_equal(ranked, lines_point_by_point(start, end, (40, 50), rank))
    np.testing.assert_array_equal(plain >= 0, ranked >= 0)
    monkeypatch.setattr(raster, "_POINT_BUDGET", 7)
    np.testing.assert_array_equal(raster.lines(start, end, (40, 50), rank=rank), ranked)


def test_a_line_is_connected_and_holds_both_its_ends() -> None:
    """Steps of a quarter pixel leave no gap: from one pixel of a line the next lies
    beside it or corner to corner, whatever the slope."""
    rng = np.random.default_rng(5)
    for _ in range(40):
        start = rng.uniform(2.0, 38.0, (1, 2))
        end = rng.uniform(2.0, 38.0, (1, 2))
        marked = raster.lines(start, end, (40, 40)) >= 0
        assert (
            marked[int(start[0, 1]), int(start[0, 0])]
            and marked[int(end[0, 1]), int(end[0, 0])]
        )
        across = abs(int(end[0, 0]) - int(start[0, 0]))
        down = abs(int(end[0, 1]) - int(start[0, 1]))
        assert max(across, down) + 1 <= marked.sum() <= across + down + 1
        assert ndimage.label(marked, structure=np.ones((3, 3)))[1] == 1


def test_a_piece_from_far_away_is_drawn_where_it_crosses_the_grid() -> None:
    """Of a piece only the part on the grid is worked on: three pieces that are hundreds
    of millions of pixels long cross a small grid, a fourth passes beside it."""
    start = np.array([[-3.0e8, 10.5], [20.5, -2.0e8], [-5.0e7, -5.0e7 + 4.0], [300.0, 5.0]])
    end = np.array([[4.0e8, 10.5], [20.5, 1.0e8], [6.0e7, 6.0e7 + 4.0], [9.0e8, 5.0]])
    began = time.perf_counter()
    holder = raster.lines(start, end, (30, 40))
    assert time.perf_counter() - began < 5.0

    expected = np.full((30, 40), -1)
    expected[np.arange(4, 30), np.arange(26)] = 2
    expected[:, 20] = 1
    expected[10, :] = 0
    np.testing.assert_array_equal(holder, expected)

    covered = raster.strokes(start, end, 3.0, (30, 40))
    assert (covered[9:12, :] >= 0).all() and (covered[:, 19:22] >= 0).all()
    assert not (covered == 3).any()


def test_where_lines_meet_the_piece_of_the_largest_rank_has_the_pixel() -> None:
    start = np.array([[2.5, 5.5], [10.5, 1.5], [2.5, 5.5]])
    end = np.array([[18.5, 5.5], [10.5, 9.5], [18.5, 5.5]])
    diameter = np.array([6.5, 60.0, 6.5])
    kind = np.array([3, 1, 3], dtype=np.uint8)

    plain = raster.lines(start, end, (11, 21))
    ranked = raster.lines(start, end, (11, 21), rank=diameter)

    assert plain[5, 10] == 0 and ranked[5, 10] == 1
    assert set(np.unique(plain).tolist()) == set(np.unique(ranked).tolist()) == {-1, 0, 1}
    on_lines = raster.values_of(ranked, diameter)
    assert on_lines[5, 10] == 60.0 and on_lines[5, 4] == 6.5 and on_lines[0, 0] == 0.0
    kinds = raster.values_of(ranked, kind)
    assert (
        kinds.dtype == np.uint8
        and kinds[5, 10] == 1
        and kinds[5, 4] == 3
        and kinds[0, 0] == 0
    )
    assert raster.values_of(ranked, diameter, elsewhere=-1.0)[0, 0] == -1.0
    assert raster.values_of(np.full((2, 3), -1), np.zeros(0)).tolist() == [[0.0] * 3] * 2


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_random_strokes_are_those_of_the_rule(
    seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    start, end, rank = flat_pieces(seed, pieces=30)
    width = np.random.default_rng(seed).choice([0.0, 1.0, 2.3, 7.0], 30)

    one_width = raster.strokes(start, end, 2.3, (40, 50))
    own_widths = raster.strokes(start, end, width, (40, 50), rank=rank)

    np.testing.assert_array_equal(
        one_width, strokes_pixel_by_pixel(start, end, np.full(30, 2.3), (40, 50))
    )
    np.testing.assert_array_equal(
        own_widths, strokes_pixel_by_pixel(start, end, width, (40, 50), rank)
    )
    monkeypatch.setattr(raster, "_BOX_BUDGET", 30)
    np.testing.assert_array_equal(
        raster.strokes(start, end, width, (40, 50), rank=rank), own_widths
    )


def test_a_stroke_is_as_wide_as_it_is_asked_for() -> None:
    """Area over length, the width that a label is measured by: over the places a line
    can have within a pixel a stroke of 2.3 pixels is 2.3 pixels wide."""
    for degrees in (0.0, 30.0, 45.0):
        angle = np.radians(degrees)
        widths = []
        for place in RAMP_PLACES:
            middle = np.array([200.0 + place * np.sin(angle), 200.0 - place * np.cos(angle)])
            reach = 320.0 * np.array([np.cos(angle), np.sin(angle)])
            covered = raster.strokes(
                (middle - reach)[None], (middle + reach)[None], 2.3, (400, 400)
            )
            widths.append((covered[:, RAMP_SPAN] >= 0).sum() / (200.0 / np.cos(angle)))
        assert abs(np.mean(widths) - 2.3) <= 0.06, (degrees, widths)
        assert 2.0 <= min(widths) and max(widths) <= 3.0


def test_the_widest_lumen_over_a_pixel_centre_is_a_stroke_of_its_own_width() -> None:
    """With the diameter as width and as rank a pixel gets the widest vessel whose lumen
    holds its centre: the map that the calibre label is read from."""
    start = np.array([[2.0, 10.5], [20.5, 2.0]])
    end = np.array([[38.0, 10.5], [20.5, 19.0]])
    diameter_px = np.array([2.0, 7.0])

    holder = raster.strokes(start, end, diameter_px, (21, 40), rank=diameter_px)
    calibre = raster.values_of(holder, diameter_px * FINE)

    assert calibre[10, 5] == 5.0 and calibre[9, 5] == 5.0 and calibre[8, 5] == 0.0
    assert calibre[10, 20] == 17.5 and calibre[10, 17] == 17.5 and calibre[10, 16] == 5.0
    assert calibre[3, 23] == 17.5 and calibre[3, 24] == 0.0
    thin_first = raster.strokes(start, end, diameter_px, (21, 40))
    assert thin_first[10, 20] == 0 and (thin_first >= 0).sum() == (holder >= 0).sum()


# ---------------------------------------------------------------------------------------
# Pieces that are each drawn in a window of their own
# ---------------------------------------------------------------------------------------


def test_a_piece_in_a_window_has_the_pixels_that_it_has_without_one() -> None:
    """With windows every piece is drawn in a part of the grid of its own and nowhere else,
    and its coordinates count from a pixel of its own. Held against the pieces drawn one by
    one, each on a grid as large as its window: a grid is cut into nine rectangles at
    random, some of them empty, and random pieces, long and short, on and off the grid and
    with ends on whole pixels, are laid each in one of them. The lines and the strokes have
    the same pixels, and of several pieces in one window a pixel has the one with the
    largest rank and among equals the first."""
    numbers = np.random.default_rng(3)
    marked = 0
    for trial in range(120):
        rows, columns, pieces = numbers.integers((5, 5, 1), (40, 40, 60)).tolist()
        long = (0.0, 0.5, 5.0, 40.0)[trial % 4]
        start = numbers.uniform(-10.0, 50.0, (pieces, 2))
        end = start + long * numbers.standard_normal((pieces, 2))
        if trial % 3 == 0:
            start, end = np.round(start), np.round(end)
        rank = numbers.integers(0, 4, pieces).astype(float)
        width = numbers.uniform(0.0, 6.0, pieces)
        of_rows = [0, *sorted(numbers.integers(0, rows + 1, 2).tolist()), rows]
        of_columns = [0, *sorted(numbers.integers(0, columns + 1, 2).tolist()), columns]
        in_row, in_column = numbers.integers(0, 3, (2, pieces))
        low = np.column_stack([np.take(of_columns, in_column), np.take(of_rows, in_row)])
        high = np.column_stack(
            [np.take(of_columns, in_column + 1), np.take(of_rows, in_row + 1)]
        )
        origin = numbers.integers(-3, 8, (pieces, 2))
        windows = raster.Windows(origin, low - origin, high - origin)

        found = (
            raster.lines(start, end, (rows, columns), rank, windows),
            raster.strokes(start, end, width, (rows, columns), rank, windows),
        )

        expected = tuple(np.full((rows, columns), -1) for _ in range(2))
        for piece in sorted(range(pieces), key=lambda one: (rank[one], -one)):
            (left, top), (right, bottom) = low[piece], high[piece]
            if left == right or top == bottom:
                continue
            ends = [one[piece] + origin[piece] - low[piece] for one in (start, end)]
            size = (int(bottom - top), int(right - left))
            line = raster.lines(*([one] for one in ends), size)
            stroke = raster.strokes(*([one] for one in ends), width[piece], size)
            for held, drawn in zip(expected, (line, stroke)):
                held[top:bottom, left:right][drawn >= 0] = piece
        for made, by_hand in zip(found, expected):
            assert np.array_equal(made, by_hand), trial
            marked += int((made >= 0).sum())
    assert marked > 1500
    # a window of all the grid, from its first pixel, is no window
    whole = raster.Windows(
        np.zeros((pieces, 2), int),
        np.zeros((pieces, 2), int),
        np.tile([columns, rows], (pieces, 1)),
    )
    assert np.array_equal(
        raster.lines(start, end, (rows, columns), rank, whole),
        raster.lines(start, end, (rows, columns), rank),
    )


def test_a_window_that_is_none_is_refused() -> None:
    """A window has a column and a row for every piece in each of its three arrays, whole
    numbers, and lies on the grid: another one would mark pixels of another row without a
    word."""
    start, end = np.array([[1.0, 1.0], [2.0, 2.0]]), np.array([[4.0, 1.0], [2.0, 6.0]])
    nothing, whole = np.zeros((2, 2), dtype=int), np.array([[9, 7], [9, 7]])
    fits = raster.Windows(nothing, nothing, whole)
    draws = (
        lambda windows: raster.lines(start, end, (7, 9), windows=windows),
        lambda windows: raster.strokes(start, end, 1.0, (7, 9), windows=windows),
    )
    for draw in draws:
        assert (draw(fits) >= 0).any()
        for name in raster.Windows._fields:
            for wrong in (np.zeros((2, 2)), np.zeros((1, 2), dtype=int), 3):
                with pytest.raises(ValueError, match=f"{name} of the windows must hold"):
                    draw(fits._replace(**{name: wrong}))
        for off_the_grid in (
            {"last": np.array([[9, 7], [10, 7]])},
            {"last": np.array([[9, 7], [9, 8]])},
            {"first": np.array([[0, 0], [-1, 0]])},
            {"origin": np.array([[0, 0], [0, 1]])},
            {"first": np.array([[0, 0], [5, 0]]), "last": np.array([[9, 7], [4, 7]])},
        ):
            with pytest.raises(
                ValueError, match="window of piece 1 does not lie on the grid"
            ):
                draw(fits._replace(**off_the_grid))


# ---------------------------------------------------------------------------------------
# What the module stands on
# ---------------------------------------------------------------------------------------


def test_the_raster_imports_numpy_alone() -> None:
    """Of what is not part of Python the module imports numpy and nothing else: no
    drawing library, no image library, nothing else of this package. Loaded by itself
    and used, it has brought in none of them."""
    source = Path(raster.__file__)
    imported = set()
    for node in ast.walk(ast.parse(source.read_text())):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import"
            imported.add((node.module or "").split(".")[0])
    assert imported - set(sys.stdlib_module_names) == {"numpy"}

    script = (
        "import importlib.util, sys;"
        f"spec = importlib.util.spec_from_file_location('raster_alone', {str(source)!r});"
        "module = importlib.util.module_from_spec(spec);"
        "sys.modules['raster_alone'] = module;"
        "spec.loader.exec_module(module);"
        "import numpy as np;"
        "cells = module.occupancy([[1.0, 2.5]], [[9.0, 2.5]], [[12.0, 12.0]], [3.0], (5, 10), 2.5, 0, 6);"
        "assert cells.cover.any();"
        "module.lines([[1.0, 2.5]], [[9.0, 2.5]], (5, 10));"
        "module.strokes([[1.0, 2.5]], [[9.0, 2.5]], 2.0, (5, 10));"
        "others = ('scipy', 'pandas', 'PIL', 'skimage', 'matplotlib', 'vivarium', 'vivarium_eye_vessels');"
        "loaded = [name for name in others if name in sys.modules];"
        "assert not loaded, loaded"
    )
    subprocess.run([sys.executable, "-c", script], check=True)


def test_the_raster_computes_with_what_every_processor_rounds_alike() -> None:
    """Sums, differences, products, quotients and square roots have one correctly
    rounded result; a hypotenuse, a power or an exponential of a numerical library need
    not have. The module uses these functions of numpy and no other, and no power."""
    tree = ast.parse(Path(raster.__file__).read_text())
    of_numpy = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "np"
    }
    arithmetic = {"abs", "ceil", "clip", "floor", "maximum", "minimum", "round", "sqrt"}
    order_and_choice = {
        "argsort",
        "argwhere",
        "flatnonzero",
        "lexsort",
        "searchsorted",
        "where",
    }
    making = {"arange", "asarray", "broadcast_to", "empty", "full", "ones", "r_", "zeros"}
    making |= {"cumsum", "repeat"}
    types = {"bool_", "float64", "int16", "intp", "ndarray", "uint8"}
    assert of_numpy == arithmetic | order_and_choice | making | types
    operators = {
        type(node.op)
        for node in ast.walk(tree)
        if isinstance(node, (ast.BinOp, ast.AugAssign))
    }
    assert ast.Pow not in operators and ast.MatMult not in operators
    methods = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert not methods & {
        "dot",
        "mean",
        "std",
        "prod",
        "hypot",
        "power",
        "exp",
        "log",
        "einsum",
    }


def test_the_cells_of_the_model_are_five_micrometres_high() -> None:
    assert raster.DZ_UM == 5.0
    assert (raster.COVER_FULL, raster.LOOKS_ONE) == (255, 100)
    assert raster.THINNEST_UM == 0.2 and raster.LINE_STEP_PX == 0.25
