"""The rule of the truth in depth: pieces of vessel as tubes in space, laid on voxels.

Four kinds of test. Planted tubes whose voxels can be worked out by hand: a level tube,
one at 45 degrees, one along the beam, two that cross, a free end, a bend, a shoulder
where the radius changes. The function, which works on all pieces at once and draws the
rows in bands, held against the same rule asked point by point (``by_points``): is this
point within the radius of the piece? The question is asked every 0.01 um along every
sample line, an end is then narrowed by halving, and the chords are rounded, merged and
laid on the voxels one line at a time. The volume that the voxels hold against the
union of the tubes counted on lattice points, which knows no sample line. And the chords
of the module before their rounding against the closed form of a chord written out with
Python's own numbers, to the last bit. Beside them the drawing that gives the lumen
alone (``_lumen_alone``) is held to the lumen of the shares and to their count of the
pieces that no sample line meets, to the byte, with what each of the two drawings asks
for at one time, in bytes a voxel.

The plane of most tests has 8 x 8 A-scans of 10 um with 4 x 4 sample lines each: line n
of a side lies at 2.5 n + 1.25 um, and A-scan j holds the lines 4 j to 4 j + 3. A depth
cell is 5 um, which is 1,280 steps of 1/256 um, and a voxel has 20,480 units. Arrays
have the order (cell, row, column); a row holds one y and a column one x.

No scene, no file and no table is made here, and nothing is read from outside the
package.
"""

import ast
import hashlib
import inspect
import math
import re
import subprocess
import sys
from collections.abc import Iterator, Sequence
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from octa_helpers import traced_peak

from vivarium_eye_vessels.octa import tubes
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.retina import interchange

# The plane of the planted tubes, its depth cells and what a voxel of it holds.
PLANE = tubes.Plane(8, 8, 10.0, 4)
CELLS = 16
CELL_UM = 5.0
STEPS_PER_UM = 256
UNITS = 20480
# A plane on which a voxel has 8 x 8 sample lines: the pitch of ``plex_6mm``.
WIDE_PLANE = tubes.Plane(6, 6, 12.0, 8)
# How far apart the plain rule asks its question along a sample line, um.
ASKED_EVERY_UM = 0.01
# Lattice points of the union of tubes are this far apart, um.
LATTICE_UM = 0.5
# The volume of the voxels is that of the union of the tubes within this.
VOLUME_TOLERANCE = 0.01

# Tubes that are worked out by hand: (one end, other end, lumen radius), um. The level
# tube and the tube along the beam have their axes on a sample line, the sloped one
# descends 30 um over 30 um under a row of sample lines.
LEVEL = ((10.0, 31.25, 40.0), (70.0, 31.25, 40.0), 3.0)
SLOPE = ((20.0, 31.25, 20.0), (50.0, 31.25, 50.0), 4.0)
UPRIGHT = ((31.25, 31.25, 20.0), (31.25, 31.25, 60.0), 3.0)

# The SHA-256 of the arrays of three draws of the planted network (``planted_network``).
DIGESTS = {
    "cells of 5 um on 4 x 4 lines": (
        "fef96cb14f98ac2392099b66a6222cd08bb29022cf5bd4195a400caecaf93d8a"
    ),
    "the same through shifts": (
        "86c83d783e8d9e33fcad688569a56d2774798099a89505a609a1418c8101ab0a"
    ),
    "samples of 12.5 um on 8 x 8 lines": (
        "49283669d041f5ca3df72e643c7170146106b4af6db17af928da6ddea4f15e9e"
    ),
}


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ---------------------------------------------------------------------------------------
# Tubes, and the rule written out plainly
# ---------------------------------------------------------------------------------------


def planted(*pieces: Sequence[Any], first_row: int = 100) -> tubes.Tubes:
    """Tubes from (a, b, radius), (a, b, radius, kind) or (a, b, radius, kind, bed), with
    a and b as (x, y, depth) in um. A piece without a kind is a capillary of bed 1; the
    rows count from ``first_row``."""
    return tubes.Tubes(
        np.array([[piece[0], piece[1]] for piece in pieces], dtype=np.float64),
        np.array([piece[2] for piece in pieces], dtype=np.float64),
        np.array([piece[3] if len(piece) > 3 else 3 for piece in pieces], dtype=np.int64),
        np.array([piece[4] if len(piece) > 4 else 1 for piece in pieces], dtype=np.int64),
        first_row + np.arange(len(pieces), dtype=np.int64),
    )


def scattered(seed: int, count: int, side_um: float = 80.0) -> tubes.Tubes:
    """Tubes at random places in and about a plane of ``side_um``: radii of 1.5 to 9 um,
    lengths up to 45 um, every direction, every kind and bed."""
    rng = np.random.default_rng(seed)
    low, high = [-10.0, -10.0, 8.0], [side_um + 10.0, side_um + 10.0, 62.0]
    a = rng.uniform(low, high, size=(count, 3))
    b = a + rng.uniform(-1.0, 1.0, size=(count, 3)) * [26.0, 26.0, 12.0]
    return tubes.Tubes(
        np.stack([a, b], axis=1),
        rng.uniform(1.5, 9.0, size=count),
        rng.integers(1, 4, size=count),
        rng.integers(0, 5, size=count),
        rng.permutation(count) + 7,
    )


def drawn(
    pieces: tubes.Tubes,
    plane: tubes.Plane = PLANE,
    top_um: float = 0.0,
    step_um: float = CELL_UM,
    count: int = CELLS,
    **more: Any,
) -> dict[str, np.ndarray]:
    """The tubes on the plane of the tests and its sixteen cells of 5 um from the
    membrane, unless another plane or another depth grid is named."""
    return tubes.shares(pieces, plane, top_um, step_um, count, **more)


def standings(pieces: tubes.Tubes) -> dict[int, int]:
    """Who has a voxel: for the row of every piece a number that is larger for a larger
    radius and, among equal radii, for the smaller row."""
    order = sorted(
        range(len(pieces.row)), key=lambda n: (pieces.radius_um[n], -pieces.row[n])
    )
    return {int(pieces.row[n]): place for place, n in enumerate(order)}


def distance(points: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Distance from every point to the straight piece from a to b: the plain rule that
    the closed forms of the module are held against."""
    along = b - a
    squared = float(along @ along)
    if squared == 0.0:
        t = np.zeros(points.shape[:-1])
    else:
        t = np.clip((points - a) @ along / squared, 0.0, 1.0)
    return np.sqrt((((points - a) - t[..., None] * along) ** 2).sum(axis=-1))


def chords_by_points(
    a: np.ndarray, b: np.ndarray, radius: float, qx: np.ndarray, qy: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Top and bottom, um, of the lumen of one piece on the sample lines at (qx, qy), by
    the question "is this point within the radius?": asked every 0.01 um, and then
    between the last point outside and the first inside by halving. NaN on a line that
    has no point inside."""
    low, high = min(a[2], b[2]) - radius, max(a[2], b[2]) + radius
    ladder = np.arange(low - 2 * ASKED_EVERY_UM, high + 2 * ASKED_EVERY_UM, ASKED_EVERY_UM)
    points = np.stack(np.broadcast_arrays(qx[:, None], qy[:, None], ladder[None, :]), axis=-1)
    within = distance(points, a, b) <= radius
    some = within.any(axis=1)
    first = within.argmax(axis=1)
    last = within.shape[1] - 1 - within[:, ::-1].argmax(axis=1)

    def narrowed(outside: np.ndarray, inside: np.ndarray) -> np.ndarray:
        for _ in range(48):
            middle = 0.5 * (outside + inside)
            is_in = distance(np.stack([qx, qy, middle], axis=-1), a, b) <= radius
            inside, outside = np.where(is_in, middle, inside), np.where(
                is_in, outside, middle
            )
        return inside

    top = narrowed(ladder[first] - ASKED_EVERY_UM, ladder[first])
    bottom = narrowed(ladder[last] + ASKED_EVERY_UM, ladder[last])
    return np.where(some, top, np.nan), np.where(some, bottom, np.nan)


def lines_read(
    plane: tubes.Plane, shifts: np.ndarray | None
) -> Iterator[tuple[int, int, int, int]]:
    """Every sample line that an A-scan reads: the row and the column of the A-scan, and
    the row and the column of the line. An A-scan with the shift (sx, sy) reads the
    lines sx fine pixels towards greater x and sy towards smaller y of its own."""
    per_fine = plane.lines // 4
    for i in range(plane.rows):
        for j in range(plane.columns):
            sx, sy = (0, 0) if shifts is None else (int(s) for s in shifts[i, j])
            first_row = i * plane.lines - sy * per_fine
            first_column = j * plane.lines + sx * per_fine
            for m in range(plane.lines):
                for n in range(plane.lines):
                    yield i, j, first_row + m, first_column + n


def by_points(
    pieces: tubes.Tubes,
    plane: tubes.Plane = PLANE,
    top_um: float = 0.0,
    step_um: float = CELL_UM,
    count: int = CELLS,
    shifts: np.ndarray | None = None,
) -> dict[str, Any]:
    """The rule, one sample line at a time, from chords that are found point by point.

    ``lumen`` are the units of every voxel and ``ends`` how many ends of chords lie in or
    at it: an end that is found by halving may round to the step beside that of the
    closed form, so the units of a voxel are known within one an end. ``exact`` is the
    standing of the piece that has the voxel (-1 for none), ``sure`` and ``possible``
    what it is at the least and at the most when every chord is a step shorter or
    longer at either end; ``kinds`` and ``beds`` alike. ``on_lines`` are the steps of
    merged chord on all lines that are read, inside the depths of the grid, and
    ``met`` the rows of the pieces with a chord on a line that is read.
    """
    scale = plane.steps_per_um
    top, step = round(top_um * scale), round(step_um * scale)
    standing = standings(pieces)
    read = list(lines_read(plane, shifts))
    line_rows = sorted({line[2] for line in read})
    line_columns = sorted({line[3] for line in read})
    qy, qx = np.meshgrid(
        (np.array(line_rows) + 0.5) * plane.line_um,
        (np.array(line_columns) + 0.5) * plane.line_um,
        indexing="ij",
    )
    chords: dict[tuple[int, int], list[tuple[int, int, int]]] = {}
    for n in range(len(pieces.radius_um)):
        a, b = pieces.ends_um[n]
        radius = float(pieces.radius_um[n])
        if radius <= 0.0:
            continue
        near = (
            (qx >= min(a[0], b[0]) - radius - 0.1)
            & (qx <= max(a[0], b[0]) + radius + 0.1)
            & (qy >= min(a[1], b[1]) - radius - 0.1)
            & (qy <= max(a[1], b[1]) + radius + 0.1)
        )
        tops, bottoms = chords_by_points(a, b, radius, qx[near], qy[near])
        for (r, c), lo, hi in zip(np.argwhere(near), tops, bottoms):
            if not np.isnan(lo):
                ends = math.floor(lo * scale + 0.5), math.floor(hi * scale + 0.5)
                if ends[1] > ends[0]:
                    chords.setdefault((line_rows[r], line_columns[c]), []).append((*ends, n))

    shape = (count, plane.rows, plane.columns)
    found: dict[str, Any] = {
        name: np.zeros(shape, dtype=np.int64) for name in ("lumen", "ends")
    }
    for margin in ("", "_sure", "_possible"):
        found["kinds" + margin] = np.zeros(shape, dtype=np.int64)
        found["beds" + margin] = np.zeros(shape, dtype=np.int64)
        found[margin.lstrip("_") or "exact"] = np.full(shape, -1, dtype=np.int64)
    found["on_lines"], met = 0, set()

    def cells(lo: int, hi: int) -> Iterator[tuple[int, int]]:
        """The cells of the grid in which the steps from lo to hi lie, each with the
        number of those steps."""
        for cell in range(
            max((lo - top) // step, 0), min((hi - 1 - top) // step, count - 1) + 1
        ):
            inside = min(hi, top + (cell + 1) * step) - max(lo, top + cell * step)
            if inside > 0:
                yield cell, inside

    for i, j, line_row, line_column in read:
        on_line = sorted(chords.get((line_row, line_column), []))
        merged: list[list[int]] = []
        for lo, hi, n in on_line:
            met.add(int(pieces.row[n]))
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
            kind, bed = 1 << (int(pieces.kind[n]) - 1), 1 << int(pieces.bed[n])
            place = standing[int(pieces.row[n])]
            for margin, longer in (("", 0), ("_sure", -1), ("_possible", 1)):
                holder = found[margin.lstrip("_") or "exact"]
                for cell, _ in cells(lo - longer, hi + longer):
                    holder[cell, i, j] = max(holder[cell, i, j], place)
                    found["kinds" + margin][cell, i, j] |= kind
                    found["beds" + margin][cell, i, j] |= bed
            for end in (lo, hi):
                for cell, _ in cells(end - 1, end + 1):
                    found["ends"][cell, i, j] += 1
        for lo, hi in merged:
            for cell, inside in cells(lo, hi):
                found["lumen"][cell, i, j] += inside
                found["on_lines"] += inside
    found["met"] = met
    return found


def agree_with_points(
    made: dict[str, np.ndarray], plain: dict[str, Any], pieces: tubes.Tubes
) -> None:
    """Hold arrays of the module against the rule asked point by point: the units of
    every voxel within one an end, and who has it and which kinds and beds are in it
    exactly wherever a step more or less at an end of a chord cannot change that."""
    off = np.abs(made["lumen"].astype(np.int64) - plain["lumen"])
    assert (off <= plain["ends"]).all(), int((off - plain["ends"]).max())
    place = standings(pieces)
    held = np.vectorize(lambda row: place.get(int(row), -1))(made["piece"])
    assert (held >= plain["sure"]).all() and (held <= plain["possible"]).all()
    settled = plain["sure"] == plain["possible"]
    assert (held[settled] == plain["exact"][settled]).all()
    assert settled[plain["lumen"] > 0].mean() > 0.9
    for name in ("kinds", "beds"):
        named = made[name].astype(np.int64)
        assert not (named & ~plain[name + "_possible"]).any(), name
        assert not (plain[name + "_sure"] & ~named).any(), name
    assert (made["piece"] >= 0).tolist() == (made["lumen"] > 0).tolist()
    assert ((made["kinds"] > 0) == (made["lumen"] > 0)).all()
    assert ((made["beds"] > 0) == (made["lumen"] > 0)).all()


def union_by_lattice(
    pieces: tubes.Tubes,
    low: Sequence[float],
    high: Sequence[float],
    apart: float = LATTICE_UM,
) -> float:
    """The volume, um^3, of the union of the tubes inside the box from ``low`` to
    ``high``: the lattice points ``apart`` um apart that lie within the radius of a
    piece, each counted once, times the volume that a point stands for."""
    axes = [np.arange(low[k] + apart / 2.0, high[k], apart) for k in range(3)]
    inside = np.zeros([len(axis) for axis in axes], dtype=bool)
    for (a, b), radius in zip(pieces.ends_um, pieces.radius_um):
        block = []
        for k in range(3):
            first = np.searchsorted(axes[k], min(a[k], b[k]) - radius)
            last = np.searchsorted(axes[k], max(a[k], b[k]) + radius, side="right")
            block.append(slice(int(first), int(last)))
        points = np.stack(
            np.meshgrid(*(axis[part] for axis, part in zip(axes, block)), indexing="ij"),
            axis=-1,
        )
        inside[tuple(block)] |= distance(points, a, b) <= radius
    return float(inside.sum()) * apart**3


def volume_um3(made: dict[str, np.ndarray], plane: tubes.Plane, step_um: float) -> float:
    """The lumen that the voxels hold, um^3."""
    units = plane.lines * plane.lines * step_um * plane.steps_per_um
    return int(made["lumen"].sum(dtype=np.int64)) / units * plane.pitch_um**2 * step_um


def passed(
    a: Sequence[float],
    b: Sequence[float],
    plane: tubes.Plane = PLANE,
    top_um: float = 0.0,
    step_um: float = CELL_UM,
    count: int = CELLS,
) -> tuple[dict[tuple[int, int, int], float], set[tuple[int, int, int]]]:
    """The voxels that the straight line from a to b passes, each with the length of the
    line inside its half-open box, um, and the voxels whose closed box the line meets
    at all: by exact fractions of the numbers as they are stored."""
    start = [Fraction(float(value)) for value in a]
    along = [Fraction(float(end)) - begin for begin, end in zip(start, b)]
    length = math.sqrt(sum(float(part) ** 2 for part in along))
    pitch, step, top = Fraction(plane.pitch_um), Fraction(step_um), Fraction(top_um)
    sizes, origins = (pitch, pitch, step), (Fraction(0), Fraction(0), top)
    inside: dict[tuple[int, int, int], float] = {}
    touched: set[tuple[int, int, int]] = set()
    for cell in range(count):
        for row in range(plane.rows):
            for column in range(plane.columns):
                enter, leave, open_enter, meets = Fraction(0), Fraction(1), True, True
                for axis, number in enumerate((column, row, cell)):
                    low = origins[axis] + number * sizes[axis]
                    high = low + sizes[axis]
                    if along[axis] == 0:
                        meets &= low <= start[axis] <= high
                        open_enter &= low <= start[axis] < high
                        continue
                    first, second = sorted(
                        (
                            (low - start[axis]) / along[axis],
                            (high - start[axis]) / along[axis],
                        )
                    )
                    enter, leave = max(enter, first), min(leave, second)
                if meets and leave >= enter:
                    touched.add((cell, row, column))
                if open_enter and leave > enter:
                    inside[(cell, row, column)] = float(leave - enter) * length
                elif open_enter and meets and length == 0.0:
                    inside[(cell, row, column)] = 0.0
    return inside, touched


def marked(made: dict[str, np.ndarray]) -> set[tuple[int, int, int]]:
    """The voxels on a centre line."""
    return {tuple(int(n) for n in voxel) for voxel in np.argwhere(made["centreline"] >= 0)}


def steps(depth_um: float) -> int:
    """A depth as whole steps of 1/256 um, a half upward: the rounding of a chord end."""
    return math.floor(depth_um * STEPS_PER_UM + 0.5)


def chord_as_written(
    a: Sequence[float], b: Sequence[float], r: float, qx: float, qy: float
) -> tuple[float, float] | None:
    """Top and bottom, um, of the lumen of the piece from a to b with the radius r on the
    sample line at (qx, qy), or None where the line misses it: the closed form of a
    chord with Python's own 64-bit numbers, one piece and one line at a time, every
    operation in the order and with the brackets in which the rule is written."""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    long = math.sqrt((dx * dx + dy * dy) + dz * dz)
    ux, uy, uz = (dx / long, dy / long, dz / long) if long > 0.0 else (0.0, 0.0, 0.0)
    f = ux * ux + uy * uy
    rr = r * r
    wx, wy = qx - a[0], qy - a[1]
    ww = wx * wx + wy * wy
    parts = []
    s = rr - ww
    if s >= 0.0:
        parts.append((a[2] - math.sqrt(s), a[2] + math.sqrt(s)))
    vx, vy = qx - b[0], qy - b[1]
    s = rr - (vx * vx + vy * vy)
    if s >= 0.0:
        parts.append((b[2] - math.sqrt(s), b[2] + math.sqrt(s)))
    if f > 1e-12 and long > 0.0:
        c = wx * ux + wy * uy
        d = f * rr - (f * ww - c * c)
        if d >= 0.0:
            enter, leave = (c * uz - math.sqrt(d)) / f, (c * uz + math.sqrt(d)) / f
            if abs(uz) > 1e-12:
                p, q = (0.0 - c) / uz, (long - c) / uz
                enter, leave = max(enter, min(p, q)), min(leave, max(p, q))
                kept = True
            else:
                kept = 0.0 <= c <= long
            if kept and leave > enter:
                parts.append((a[2] + enter, a[2] + leave))
    if not parts:
        return None
    top, bottom = min(part[0] for part in parts), max(part[1] for part in parts)
    return (top, bottom) if bottom > top else None


def the_chords_differ_from_the_form_as_written() -> int:
    """How many chords of the module, before their rounding, are not those of
    ``chord_as_written`` to the last bit, or are in one of the two alone: of 60 pieces
    at random on each of four planes, two of them with a distance of the sample lines
    that is no binary fraction, so that the order of the operations shows. Of every
    eight pieces one is a ball, one runs along the beam, one is level, one is nearly
    along the beam and one nearly level, on both sides of the two limits of the rule."""
    differ = compared = 0
    for pitch, rows in ((9.3, 8), (13.7, 6), (10.0, 8), (20.0, 4)):
        plane = tubes.Plane(rows, rows, pitch, tubes.lines_per_a_scan(pitch))
        rng = np.random.default_rng(int(pitch * 10))
        count, side = 60, rows * pitch
        a = rng.uniform([-8.0, -8.0, 5.0], [side + 8.0, side + 8.0, 70.0], size=(count, 3))
        along = rng.uniform(-1.0, 1.0, size=(count, 3)) * [30.0, 30.0, 14.0]
        sort = np.arange(count) % 8
        along[sort == 0] = 0.0
        along[sort == 1, :2] = 0.0
        along[sort == 2, 2] = 0.0
        along[sort == 3, :2] *= 1e-6
        along[sort == 4, 2] *= 3e-12
        pieces = tubes.Tubes(
            np.stack([a, a + along], axis=1),
            rng.uniform(0.3, 9.0, size=count),
            np.full(count, 3),
            np.full(count, 1),
            np.arange(count),
        )
        ends, radius, _, _, _ = tubes._checked(pieces, plane)
        lumens = tubes._lumens(ends, radius, np.ones(count, dtype=np.bool_), plane.line_um)
        on_a_side = plane.lines * rows
        batches = tubes._chords(lumens, plane.line_um, (0, on_a_side), (0, on_a_side))
        of_the_module = {
            (int(piece), int(row), int(column)): (float(top), float(bottom))
            for batch in batches
            for piece, row, column, top, bottom in zip(*batch)
        }
        as_written = {}
        for piece in range(count):
            first, second, r = ends[piece, 0].tolist(), ends[piece, 1].tolist(), radius[piece]
            for row in range(on_a_side):
                for column in range(on_a_side):
                    qx, qy = (column + 0.5) * plane.line_um, (row + 0.5) * plane.line_um
                    chord = chord_as_written(first, second, float(r), qx, qy)
                    if chord is not None:
                        as_written[(piece, row, column)] = chord
        compared += len(of_the_module)
        differ += len(set(of_the_module) ^ set(as_written))
        differ += sum(
            of_the_module[line] != as_written[line]
            for line in set(of_the_module) & set(as_written)
        )
    assert compared > 5000
    return differ


def planted_network() -> tubes.Tubes:
    """Tubes whose numbers are the same on every machine: the three that are worked out
    by hand, a piece without length, a hair between the sample lines, two of one
    radius that cross, and forty whose ends, radii, kinds and beds follow from the
    whole numbers of a fixed recurrence, as sixteenths of a um."""
    state = 20261205

    def draw(below: int) -> int:
        nonlocal state
        state = state * 48271 % 2147483647
        return state % below

    pieces: list[tuple[Any, ...]] = [
        (*LEVEL, 1, 1),
        (*SLOPE, 2, 1),
        (*UPRIGHT, 3, 4),
        ((52.0, 47.5, 33.0), (52.0, 47.5, 33.0), 5.5, 3, 2),
        ((10.0, 60.0, 41.0), (70.0, 60.0, 41.0), 1.0, 3, 0),
        ((12.0, 71.0, 22.5), (68.0, 71.0, 22.5), 3.0, 1, 1),
        ((44.0, 52.0, 24.0), (44.0, 78.0, 24.0), 3.0, 2, 1),
    ]
    for _ in range(40):
        a = (draw(1920) / 16.0 - 20.0, draw(1920) / 16.0 - 20.0, draw(1440) / 16.0 - 15.0)
        b = tuple(value + draw(800) / 16.0 - 25.0 for value in a)
        pieces.append((a, b, (draw(160) + 24) / 16.0, draw(3) + 1, draw(5)))
    return planted(*pieces, first_row=0)


def digest(arrays: dict[str, np.ndarray]) -> str:
    """The SHA-256 of arrays: of each, in the order of the names, its name, its type,
    its shape and its values as little-endian bytes."""
    sha = hashlib.sha256()
    for name in sorted(arrays):
        array = np.ascontiguousarray(arrays[name])
        array = array.astype(array.dtype.newbyteorder("<"))
        sha.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
        sha.update(array.tobytes())
    return sha.hexdigest()


# ---------------------------------------------------------------------------------------
# Planted tubes
# ---------------------------------------------------------------------------------------


def test_a_level_tube_has_the_units_of_the_plain_rule() -> None:
    """A level tube of 6 um whose axis lies on a row of sample lines, 40 um deep. Under
    the axis the lumen reaches from 37 to 43 um and on the lines 2.5 um beside it from
    40 - h to 40 + h, h = sqrt(9 - 6.25): in the two cells that meet at 40 um an A-scan
    of the axis row has four lines of each, the row above four of the second kind."""
    pieces = planted(LEVEL)

    made = drawn(pieces)

    on_axis = 40 * STEPS_PER_UM - steps(37.0)
    beside = 40 * STEPS_PER_UM - steps(40.0 - math.sqrt(9.0 - 2.5**2))
    lumen = made["lumen"]
    assert (on_axis, beside) == (768, 425)
    for cell in (7, 8):
        assert (lumen[cell, 3, 1:7] == 4 * (on_axis + beside)).all()
        assert (lumen[cell, 2, 1:7] == 4 * beside).all()
    assert not lumen[:7].any() and not lumen[9:].any()
    assert not lumen[:, :2].any() and not lumen[:, 4:].any()
    assert (made["piece"][lumen > 0] == 100).all() and (made["piece"][lumen == 0] == -1).all()
    assert (made["kinds"][lumen > 0] == 4).all() and (made["beds"][lumen > 0] == 2).all()
    # the axis lies at 40 um, the top of cell 8, and from x = 10 to x = 70 um
    assert marked(made) == {(8, 3, column) for column in range(1, 7)}
    assert made["pieces_without_a_line"].tolist() == [0]
    # and every sample line against the question asked point by point, for this tube
    # and for one that lies askew in its plane
    agree_with_points(made, by_points(pieces), pieces)
    askew = planted(((8.3, 17.9, 33.4), (71.6, 58.2, 33.4), 3.7, 1, 1))
    agree_with_points(drawn(askew), by_points(askew), askew)
    # every radius above 0 is drawn: the same tube with a lumen of 0.3 um, which the
    # raster of the instrument would leave out, lies on the 24 lines under its axis
    # from 39.85 to 40.15 um
    thin = drawn(planted((*LEVEL[:2], 0.15)))
    above, below = 40 * STEPS_PER_UM - steps(39.85), steps(40.15) - 40 * STEPS_PER_UM
    assert (above, below) == (38, 38)
    assert (thin["lumen"][7, 3, 1:7] == 4 * above).all()
    assert (thin["lumen"][8, 3, 1:7] == 4 * below).all()
    assert thin["lumen"].sum() == 24 * (above + below)
    assert (thin["piece"][7:9, 3, 1:7] == 100).all()
    assert thin["pieces_without_a_line"].tolist() == [0]


def test_a_tube_at_45_degrees_has_its_true_height() -> None:
    """A tube that descends 30 um over 30 um. Along the beam its lumen is the diameter
    over the cosine of the slope, 8 sqrt(2) um under the axis, where a level tube of
    the same piece has 8 um: it fills more depth cells under an A-scan."""
    pieces = planted(SLOPE)

    made = drawn(pieces)

    agree_with_points(made, by_points(pieces), pieces)
    # an A-scan in the middle of the tube: four lines under the axis and four 2.5 um
    # beside it in the axis row, each chord within a step of its length
    under = 8.0 * math.sqrt(2.0)
    beside = 2.0 * math.sqrt(16.0 - 2.5**2) * math.sqrt(2.0)
    in_a_scan = made["lumen"][:, 3, 3].sum()
    assert abs(in_a_scan - 4 * (under + beside) * STEPS_PER_UM) <= 8
    assert abs(made["lumen"][:, 2, 3].sum() - 4 * beside * STEPS_PER_UM) <= 4
    level = planted(((20.0, 31.25, 35.0), (50.0, 31.25, 35.0), 4.0))
    cells_sloped = np.flatnonzero(made["lumen"][:, 3, 3])
    cells_level = np.flatnonzero(drawn(level)["lumen"][:, 3, 3])
    assert cells_level.tolist() == [6, 7]
    assert len(cells_sloped) > len(cells_level) and len(cells_sloped) == 4
    # all of it: the cells from the top of the upper ball to the bottom of the lower
    assert np.flatnonzero(made["lumen"].any(axis=(1, 2))).tolist() == list(range(3, 11))
    assert marked(made) == set(passed(*SLOPE[:2])[0])


def test_a_tube_along_the_beam_fills_every_cell_between_its_ends() -> None:
    """A tube along the beam from 20 to 60 um with a radius of 3 um, its axis on a sample
    line: lumen from 17 to 63 um, in the cells 3 to 12 and in no other, from ball to
    ball without an empty cell."""
    pieces = planted(UPRIGHT)

    made = drawn(pieces)

    lumen = made["lumen"]
    assert np.flatnonzero(lumen.any(axis=(1, 2))).tolist() == list(range(3, 13))
    # the A-scan of the axis has the line of the axis and two of the four lines 2.5 um
    # from it; the two others lie in the A-scans beside it
    assert (lumen[4:12, 3, 3] == 3 * 1280).all()
    assert (lumen[4:12, 2, 3] == 1280).all() and (lumen[4:12, 3, 2] == 1280).all()
    half = math.sqrt(9.0 - 2.5**2)
    assert lumen[3, 3, 3] == (20 * STEPS_PER_UM - steps(17.0)) + 2 * (
        20 * STEPS_PER_UM - steps(20.0 - half)
    )
    assert lumen[12, 3, 3] == lumen[3, 3, 3]
    assert lumen.sum() == lumen[:, 2:4, 2:4].sum() and not lumen[:, 2, 2].any()
    assert marked(made) == {(cell, 3, 3) for cell in range(4, 12)}
    agree_with_points(made, by_points(pieces), pieces)


def test_a_tube_nearly_along_the_beam_is_the_tube_along_it() -> None:
    """A piece whose axis is nearer to the beam than a millionth of a radian is drawn as
    the span of its two balls, any other as a cylinder between two end planes. Across
    that limit nothing jumps: turned from the beam by a little less and by a little
    more, a tube of 8 um has the shares of the tube along the beam. Where the limit
    lies shows on a tube that is long enough: a squared sine of 1e-12."""
    top, length, radius = np.array([33.1, 36.7, 20.3]), 40.4, 4.0

    def turned(angle: float, towards: float) -> dict[str, np.ndarray]:
        way = np.array(
            [
                math.sin(angle) * math.cos(towards),
                math.sin(angle) * math.sin(towards),
                math.cos(angle),
            ]
        )
        return drawn(planted((top, top + length * way, radius)))

    along = turned(0.0, 0.0)
    assert along["lumen"].sum() > 4 * UNITS
    for angle in (1e-9, 9.9e-7, 1.01e-6, 3e-6):
        for towards in (0.0, 2.2, 4.1):
            made = turned(angle, towards)
            share = np.abs(made["lumen"].astype(float) - along["lumen"]) / UNITS
            assert share.max() < 1e-5, (angle, towards)
            assert np.array_equal(made["piece"], along["piece"])
    # and further from the beam it turns as a tube turns: a hundred-thousandth of a
    # radian moves an end of a chord by less than a step
    made = turned(1e-5, 2.2)
    assert np.abs(made["lumen"].astype(float) - along["lumen"]).max() <= 16 * 2
    assert (
        abs(int(made["lumen"].sum()) - int(along["lumen"].sum()))
        < 1e-5 * along["lumen"].sum()
    )

    def on_the_line(angle: float, beside: float) -> int:
        """The units in the cell from 50 to 55 um of the one sample line that lies
        ``beside`` um from the first node of a tube of 6 um and 4 mm, which begins
        10 um deep and is turned from the beam, away from the line, by ``angle``."""
        a = np.array([31.25 - beside, 31.25, 10.0])
        b = a + 4000.0 * np.array([-math.sin(angle), 0.0, math.cos(angle)])
        return int(drawn(planted((a, b, 3.0)))["lumen"][10, 3, 3])

    # turned by 2e-6 rad, a squared sine of 4e-12, the tube is a cylinder: its axis
    # leaves the line by 2 nm a mm, so a line 2.995 um beside it is inside for 2.5 mm
    assert on_the_line(2e-6, 2.995) == 5 * STEPS_PER_UM
    # turned by 0.5e-6 rad, 2.5e-13, it is the span of its two balls: a line 2.999 um
    # beside the first node is in that ball, 10 um deep, and 3.001 um from the second,
    # where a cylinder would hold it for 2 mm
    assert on_the_line(0.5e-6, 2.999) == 0


def test_two_tubes_that_cross_are_counted_once_and_the_wider_has_the_voxel() -> None:
    """An artery of 12 um and a capillary of 6 um whose lumens pass through each other.
    A place inside both is lumen once; a voxel with lumen of both is the artery's, and
    says in ``kinds`` and ``beds`` that both are there."""
    wide = ((10.0, 41.3, 30.0), (70.0, 41.3, 30.0), 6.0, interchange.ARTERY, 1)
    thin = ((38.7, 10.0, 34.0), (38.7, 70.0, 34.0), 3.0, interchange.CAPILLARY, 3)
    both, one, other = planted(wide, thin), planted(wide), planted(thin, first_row=101)

    made, alone, apart = drawn(both), drawn(one), drawn(other)

    # the steps that lie in both, sample line by sample line, by the plain rule
    in_both = (
        by_points(one)["on_lines"]
        + by_points(other)["on_lines"]
        - by_points(both)["on_lines"]
    )
    units = [int(found["lumen"].sum()) for found in (made, alone, apart)]
    assert in_both > 5000 and units[0] == units[1] + units[2] - in_both
    shared = (alone["lumen"] > 0) & (apart["lumen"] > 0)
    assert shared.sum() >= 8
    assert (made["piece"][shared] == 100).all()
    assert (made["kinds"][shared] == 1 | 4).all() and (made["beds"][shared] == 2 | 8).all()
    only_thin = (apart["lumen"] > 0) & ~shared
    assert (made["piece"][only_thin] == 101).all() and (made["kinds"][only_thin] == 4).all()
    assert (made["lumen"] <= UNITS).all()
    assert (made["lumen"] >= np.maximum(alone["lumen"], apart["lumen"])).all()
    assert (made["lumen"].astype(int) <= alone["lumen"].astype(int) + apart["lumen"]).all()
    # ``use`` draws one of them by itself
    assert all(
        np.array_equal(drawn(both, use=np.array([False, True]))[name], apart[name])
        for name in apart
    )
    # two that pass each other without meeting add up
    below = planted(wide, ((38.7, 10.0, 45.0), (38.7, 70.0, 45.0), *thin[2:]))
    assert drawn(below)["lumen"].sum() == units[1] + units[2]
    agree_with_points(made, by_points(both), both)


def test_among_equal_radii_the_earlier_row_has_the_voxel() -> None:
    """An artery and a vein of one radius whose axes cross in one A-scan, 1 um apart in
    depth. The voxels that hold both, and the voxel on both centre lines, go to the
    piece with the smaller row, wherever it stands in the arrays."""
    artery = ((10.0, 36.25, 40.5), (70.0, 36.25, 40.5), 3.0, interchange.ARTERY, 1)
    vein = ((36.25, 10.0, 41.5), (36.25, 70.0, 41.5), 3.0, interchange.VEIN, 2)

    def of_both(pieces: tubes.Tubes) -> tuple[set[int], int]:
        """The rows that have a voxel with lumen of both, and the row that has the
        voxel in which the two axes cross."""
        made = drawn(pieces)
        both = made["kinds"] == 1 | 2
        assert both.sum() == 2 and (made["beds"][both] == 2 | 4).all()
        return set(made["piece"][both].tolist()), int(made["centreline"][8, 3, 3])

    in_order = planted(artery, vein)
    assert of_both(in_order) == ({100}, 100)
    # the same two pieces the other way round in the arrays: the row decides, not the
    # place, and no value changes
    turned = tubes.Tubes(*(array[::-1] for array in in_order))
    assert turned.row.tolist() == [101, 100] and of_both(turned) == ({100}, 100)
    assert digest(drawn(turned)) == digest(drawn(in_order))
    # the order of the rows turned round: the vein is now the earlier row and has them
    renumbered = in_order._replace(row=np.array([101, 100]))
    assert of_both(renumbered) == ({100}, 100)
    made = drawn(renumbered)
    assert (made["piece"][made["kinds"] == 2] == 100).all()
    assert (made["piece"][made["kinds"] == 1] == 101).all()
    # a wider piece has the voxel whatever its row
    wider = in_order._replace(radius_um=np.array([3.0, 3.01]))
    assert of_both(wider) == ({101}, 101)


def test_a_tube_that_ends_in_the_field_is_round_at_its_end() -> None:
    """A free end is a ball: the lumen reaches one radius beyond the node and no further.
    The tube ends at x = 45 um, so the first sample line of the next A-scan lies 6.25 um
    beyond its node. With a radius of 6.3 um that line is inside by a hair, under the
    axis alone; with 6.2 um it is not."""
    node = (45.0, 31.25, 32.5)

    def ending(radius: float) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
        """The tube that ends at the node, and the ball of its node by itself."""
        pieces = planted(((5.0, 31.25, 32.5), node, radius))
        made = drawn(pieces)
        agree_with_points(made, by_points(pieces), pieces)
        return made, drawn(planted((node, node, radius)))

    reaching, ball = ending(6.3)
    half = math.sqrt(6.3**2 - 6.25**2)
    beyond = np.argwhere(reaching["lumen"][:, :, 5:])
    assert beyond.tolist() == [[6, 3, 0]]
    assert reaching["lumen"][6, 3, 5] == steps(32.5 + half) - steps(32.5 - half) == 406
    # beyond the node the tube is the ball of its node, line for line
    assert np.array_equal(reaching["lumen"][:, :, 5:], ball["lumen"][:, :, 5:])
    assert reaching["lumen"][:, :, 4].sum() > ball["lumen"][:, :, 4].sum() > 0
    # in depth the ball reaches 6.3 um above and below the node: 26.2 to 38.8 um
    assert np.flatnonzero(ball["lumen"].any(axis=(1, 2))).tolist() == [5, 6, 7]
    short, _ = ending(6.2)
    assert not short["lumen"][:, :, 5:].any() and short["lumen"][:, :, 4].any()


def test_a_tube_that_leaves_the_field_gives_what_lies_over_the_field() -> None:
    """No piece is cut at the border of a plane and none ends there: a tube that runs out
    of the plane has, over the plane, the voxels that it has on a plane that holds all
    of it, and nothing comes back in at the other side."""
    leaving = ((-37.5, 23.75, 30.0), (52.5, 23.75, 30.0), 4.0)
    out_at_the_top = ((61.0, -28.0, 22.0), (64.0, 26.0, 45.0), 3.2)
    pieces = planted(leaving, out_at_the_top)
    moved = pieces.ends_um + [40.0, 40.0, 0.0]
    wide = tubes.Plane(16, 16, 10.0, 4)

    made = drawn(pieces)
    whole = drawn(pieces._replace(ends_um=moved), wide)

    for name in ("lumen", "piece", "centreline", "kinds", "beds"):
        assert np.array_equal(made[name], whole[name][:, 4:12, 4:12]), name
    # the first tube has no end at the border: its first columns are those further in
    assert np.array_equal(made["lumen"][:, :4, 0], made["lumen"][:, :4, 2])
    assert made["lumen"][:, :4, 0].any() and (made["centreline"][6, 2, :5] == 100).all()
    # nothing wraps round: no lumen in the last rows, none of the first tube at the right
    assert not made["lumen"][:, 5:].any() and not made["lumen"][:, 2, 7].any()
    assert whole["lumen"][:, :4].any() and whole["lumen"][:, :, :4].any()
    agree_with_points(made, by_points(pieces), pieces)
    # a piece that lies beside the plane altogether is nowhere, and is not missed
    beside = planted(((-60.0, 20.0, 30.0), (-30.0, 20.0, 30.0), 4.0))
    nothing = drawn(beside)
    assert not nothing["lumen"].any() and (nothing["centreline"] == -1).all()
    assert nothing["pieces_without_a_line"].tolist() == [0]


def test_a_vessel_in_four_pieces_is_the_vessel_in_one() -> None:
    """A node between two pieces of one radius changes nothing: both bring a ball to it.
    At a sharp bend the ball closes what two cylinders would leave open."""
    a, b = np.array(SLOPE[0]), np.array(SLOPE[1])
    cuts = [a + t * (b - a) for t in (0.0, 0.31, 0.5, 0.86, 1.0)]
    in_one = drawn(planted(SLOPE))

    in_four = drawn(planted(*[(p, q, SLOPE[2]) for p, q in zip(cuts[:-1], cuts[1:])]))

    assert np.array_equal(in_four["lumen"], in_one["lumen"])
    assert (in_four["centreline"] >= 0).tolist() == (in_one["centreline"] >= 0).tolist()
    assert set(in_four["piece"][in_four["lumen"] > 0].tolist()) == {100, 101, 102, 103}
    # a bend back on itself by 150 degrees, the node in the middle of an A-scan and of a
    # cell: every sample line of that A-scan passes the node within the radius of 6 um,
    # so the voxel of the node is all lumen; two cylinders alone would leave the outer
    # side of the bend open
    node = (35.0, 35.0, 32.5)
    arms = [
        (node[0] - 28.0 * math.cos(turn), node[1] - 28.0 * math.sin(turn), 32.5)
        for turn in (0.0, math.radians(30.0))
    ]
    bend = planted((arms[0], node, 6.0), (node, arms[1], 6.0))
    made = drawn(bend)
    assert made["lumen"][6, 3, 3] == UNITS
    agree_with_points(made, by_points(bend), bend)
    assert volume_um3(made, PLANE, CELL_UM) < sum(
        volume_um3(drawn(bend, use=np.arange(2) == n), PLANE, CELL_UM) for n in range(2)
    )


def test_two_radii_meet_in_a_rounded_shoulder() -> None:
    """Where the radius changes the ball of the wider piece reaches into the thinner one.
    Beyond the node it adds (2 pi / 3) (R^2 - r^2)^1.5 to the thinner tube: the part of
    a half ball of radius R that lies outside a tube of radius r about its axis."""
    wide_um, thin_um = 16.0, 8.0
    form = 2.0 * math.pi / 3.0 * (wide_um**2 - thin_um**2) ** 1.5
    plane = tubes.Plane(8, 12, 10.0, 4)
    beyond = []
    for across in (39.3, 40.0, 40.9, 41.25):
        node = (40.0, across, 41.7)
        wide = ((8.0, across, 41.7), node, wide_um)
        thin = (node, (112.0, across, 41.7), thin_um)
        both = drawn(planted(wide, thin), plane, count=14)["lumen"][:, :, 4:].sum(
            dtype=np.int64
        )
        alone = drawn(planted(thin), plane, count=14)["lumen"][:, :, 4:].sum(dtype=np.int64)
        beyond.append(int(both - alone) / UNITS * 10.0 * 10.0 * CELL_UM)
        # nothing of the wider ball further than its radius beyond the node
        assert not drawn(planted(wide), plane, count=14)["lumen"][:, :, 6:].any()

    assert 5500.0 < form < 5600.0
    assert all(abs(volume / form - 1.0) < 0.04 for volume in beyond), beyond
    assert abs(sum(beyond) / len(beyond) / form - 1.0) < 0.02


def test_a_piece_of_no_length_is_a_ball_and_two_nodes_5_nm_apart_change_nothing() -> None:
    node = (36.3, 33.9, 30.4)
    ball = planted((node, node, 6.0))

    made = drawn(ball)

    agree_with_points(made, by_points(ball), ball)
    # a ball of 12 um on lines 2.5 um apart: counted within a tenth of its volume
    volume = 4.0 / 3.0 * math.pi * 6.0**3
    assert abs(volume_um3(made, PLANE, CELL_UM) / volume - 1.0) < 0.1
    assert marked(made) == {(6, 3, 3)} and made["centreline"][6, 3, 3] == 100
    # a vessel with a piece of 5 nm in it is the vessel without
    a, c = (12.0, 28.4, 21.0), (66.0, 47.1, 48.6)
    middle = tuple(0.5 * (p + q) for p, q in zip(a, c))
    way = np.array(c) - np.array(a)
    next_to = tuple(np.array(middle) + 0.005 * way / math.sqrt(float(way @ way)))
    without = drawn(planted((a, middle, 3.3), (middle, c, 3.3)))
    with_it = drawn(planted((a, middle, 3.3), (next_to, c, 3.3), (middle, next_to, 3.3)))
    for name in ("lumen", "piece", "kinds", "beds", "centreline"):
        assert np.array_equal(with_it[name], without[name]), name
    # a piece with a radius of 0 is a piece all the same: it has no lumen and is named
    # in no voxel, its axis is marked, and it is counted as a piece that no sample line
    # meets, also where it runs along the beam on a line that passes through its nodes
    for ends in ((a, c), UPRIGHT[:2]):
        bare = drawn(planted((*ends, 0.0)))
        assert not bare["lumen"].any() and (bare["piece"] == -1).all()
        assert marked(bare) == set(passed(*ends)[0]) and len(marked(bare)) >= 8
        assert bare["pieces_without_a_line"].tolist() == [1]


def test_a_tube_above_the_membrane_lies_in_cells_below_0() -> None:
    """Depth 0 is the inner limiting membrane and a cell may lie above it: on a grid that
    begins 20 um above, a tube at -7 um lies in the cells -3 to 0, which are the first
    planes of the arrays, and it is the tube 20 um deeper on a grid from 0."""
    above = ((12.0, 33.0, -7.25), (64.0, 41.0, -6.5), 5.0)
    below = tuple((x, y, depth + 20.0) for x, y, depth in above[:2])
    pieces = planted(above)

    made = drawn(pieces, top_um=-20.0, count=8)

    lower = drawn(planted((*below, 5.0)), top_um=0.0, count=8)
    for name in ("lumen", "piece", "centreline", "kinds", "beds"):
        assert np.array_equal(made[name], lower[name]), name
    planes = np.flatnonzero(made["lumen"].any(axis=(1, 2)))
    assert (planes - 4).tolist() == [-3, -2, -1], "cells of 5 um, counted from the membrane"
    plain = by_points(pieces, top_um=-20.0, count=8)
    agree_with_points(made, plain, pieces)
    assert made["lumen"].sum() == plain["on_lines"]
    # a grid that begins at the membrane holds what lies below it and nothing else
    cut = drawn(pieces, top_um=0.0, count=4)
    assert not cut["lumen"].any() and made["lumen"][4:].sum() == 0
    half = drawn(pieces, top_um=-10.0, count=6)
    assert np.array_equal(half["lumen"], made["lumen"][2:])


# ---------------------------------------------------------------------------------------
# The rule point by point, and the volume
# ---------------------------------------------------------------------------------------


def test_the_shares_are_those_of_points_asked_one_by_one() -> None:
    """Tubes at random: every radius from 1.5 to 9 um, every direction, lumens through
    each other, pieces that leave the plane. Each voxel has the units of the rule asked
    point by point, the piece, the kinds and the beds; on 4 x 4 lines and on 8 x 8."""
    for plane, seed, side in ((PLANE, 5, 80.0), (WIDE_PLANE, 6, 72.0)):
        pieces = scattered(seed, 30, side)

        made = drawn(pieces, plane, top_um=-5.0, count=17)

        plain = by_points(pieces, plane, top_um=-5.0, count=17)
        agree_with_points(made, plain, pieces)
        assert (made["lumen"] > 0).sum() > 100
        kinds = set(np.unique(made["kinds"]).tolist())
        assert kinds >= {0, 1, 2, 4} and len(kinds & {3, 5, 6, 7}) >= 2
        without = sum(1 for row in pieces.row if int(row) not in plain["met"])
        assert made["pieces_without_a_line"][0] <= without


def test_the_volume_of_random_tubes_is_that_of_their_union() -> None:
    """Units times the volume of a voxel over the units of a voxel is the volume of the
    union of the tubes: within 1 % for tubes at random, the union counted on lattice
    points 0.5 um apart, each point once however many tubes hold it."""
    plane = tubes.Plane(20, 20, 10.0, 4)
    pieces = scattered(11, 90, 200.0)

    made = drawn(pieces, plane, top_um=-20.0, count=22)

    union = union_by_lattice(pieces, (0.0, 0.0, -20.0), (200.0, 200.0, 90.0))
    assert made["lumen"][[0, -1]].sum() == 0, "the grid holds every lumen"
    in_voxels = volume_um3(made, plane, CELL_UM)
    assert abs(in_voxels / union - 1.0) < VOLUME_TOLERANCE, in_voxels / union
    # and the same tubes on 8 x 8 lines of a wider pitch, 1.5625 um apart
    wide = tubes.Plane(16, 16, 12.5, 8)
    in_wide = volume_um3(drawn(pieces, wide, top_um=-20.0, count=22), wide, CELL_UM)
    assert abs(in_wide / union - 1.0) < VOLUME_TOLERANCE, in_wide / union


def test_pi_r2_length_is_not_the_reference() -> None:
    """The volume of a network is not the sum of pi r^2 length over its pieces. A branch
    starts on the axis of its parent, inside the parent's lumen, and is counted once
    there; a free end is round. The voxels hold the union; pi r^2 length is off by more
    than the tolerance of the volume, to either side."""
    plane = tubes.Plane(16, 16, 10.0, 4)
    box = ((0.0, 0.0, 0.0), (160.0, 160.0, 85.0))

    def all_three(pieces: tubes.Tubes) -> tuple[float, float, float]:
        """The volume in the voxels, of the union on lattice points, and of pi r^2 times
        the length of every axis over the plane."""
        made = drawn(pieces, plane, count=17)
        assert made["lumen"][[0, -1]].sum() == 0
        cylinders = 0.0
        for (a, b), radius in zip(pieces.ends_um, pieces.radius_um):
            over_the_plane = sum(passed(a, b, plane, count=17)[0].values())
            cylinders += math.pi * float(radius) ** 2 * over_the_plane
        return volume_um3(made, plane, CELL_UM), union_by_lattice(pieces, *box), cylinders

    # a vessel that crosses the plane, and two branches that leave it: no end over it
    parent = ((-40.0, 20.0, 38.0), (200.0, 130.0, 44.0), 11.0)
    starts = [tuple(p + t * (q - p) for p, q in zip(*parent[:2])) for t in (0.4, 0.7)]
    branches = [
        (starts[0], (starts[0][0] - 30.0, starts[0][1] + 150.0, 30.0), 8.0),
        (starts[1], (starts[1][0] + 40.0, starts[1][1] - 140.0, 52.0), 8.0),
    ]
    in_voxels, union, cylinders = all_three(planted(parent, *branches))
    assert abs(in_voxels / union - 1.0) < VOLUME_TOLERANCE, in_voxels / union
    assert cylinders / union - 1.0 > 2 * VOLUME_TOLERANCE, "a branch begins inside its parent"
    # four short vessels that end over the plane: each has a half ball at either end
    stubs = [
        (
            (30.0 + 31.0 * n, 31.3 + 28.1 * n, 20.0 + 7.0 * n),
            (48.0 + 31.0 * n, 44.0 + 28.1 * n, 26.0 + 7.0 * n),
            6.5,
        )
        for n in range(4)
    ]
    in_voxels, union, cylinders = all_three(planted(*stubs))
    assert abs(in_voxels / union - 1.0) < 2 * VOLUME_TOLERANCE, in_voxels / union
    assert cylinders / union - 1.0 < -10 * VOLUME_TOLERANCE, "a free end is round"


def test_a_tube_along_the_beam_is_counted_by_whole_sample_lines() -> None:
    """The known limit of the rule, held: a tube along the beam has in every cell the
    number of sample lines inside its lumen times the steps of the cell, whatever its
    area is. A lumen of 6 um on lines 2.5 um apart has 5 lines when its axis stands on
    a line, 6 between two lines and 4 between four: 1.11, 1.33 and 0.88 of its area."""
    for place, lines in (((31.25, 31.25), 5), ((30.0, 31.25), 6), ((30.0, 30.0), 4)):
        made = drawn(planted(((*place, 20.0), (*place, 60.0), 3.0)))
        for cell in range(4, 12):
            assert made["lumen"][cell].sum() == lines * 1280, (place, cell)
        assert (
            abs(lines * 2.5**2 / (math.pi * 9.0) - {5: 1.105, 6: 1.326, 4: 0.884}[lines])
            < 1e-3
        )

    assert tubes.lines_inside(6.0, 10.0) == (4, 6)
    assert tubes.PLACES == 256
    # the pitches of the presets that carry no notice, lumens of 4 to 40 um
    by_pitch = {
        1000.0 * PRESETS[name].field_mm / PRESETS[name].a_scans: counts
        for name, counts in (
            ("plex_3mm", [(1, 4), (4, 6), (7, 12), (16, 21), (195, 208)]),
            ("plex_6mm", [(4, 7), (10, 14), (20, 24), (47, 52), (551, 565)]),
            ("angiovue_6mm_hd", [(2, 5), (7, 12), (13, 16), (30, 37), (353, 363)]),
        )
    }
    assert sorted(by_pitch) == [10.0, 12.0, 15.0]
    for pitch, counts in by_pitch.items():
        found = [
            tubes.lines_inside(diameter, pitch) for diameter in (4.0, 6.0, 8.0, 12.0, 40.0)
        ]
        assert found == counts, pitch
    # a count is one of whole lines at every place: a tube of each count on 8 x 8 lines
    least, most = tubes.lines_inside(6.0, 12.0)
    counted = set()
    for n in range(12):
        place = (30.0 + 0.13 * n, 30.0 + 0.07 * n)
        made = drawn(planted(((*place, 20.0), (*place, 60.0), 3.0)), WIDE_PLANE)
        assert made["lumen"][6].sum() % 320 == 0
        counted.add(int(made["lumen"][6].sum()) // 320)
    assert counted <= set(range(least, most + 1)) and len(counted) > 2
    for wrong in (0.0, -6.0, math.inf, "wide"):
        with pytest.raises(ValueError, match="diameter_um"):
            tubes.lines_inside(wrong, 10.0)
    with pytest.raises(ValueError, match="pitch"):
        tubes.lines_inside(6.0, 20.5)


def test_the_count_of_the_lines_inside_a_lumen_has_a_bound(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The count takes memory and time with the square of the sample lines across a
    lumen: a lumen of 100 mm on lines 2.5 um apart would ask for terabytes. What has no
    bound is refused by name before an array is made: a diameter above 400 um, the
    widest lumen that the instrument reads; a pitch whose lines are no distance above 0
    apart; and a lumen that is more than 320 of its lines wide, which a small pitch
    makes of any lumen. What lies at the bounds is taken."""

    class ArrayMade(Exception):
        pass

    def no_array(*asked: object, **named: object) -> None:
        raise ArrayMade

    refused = (
        (400.0001, 10.0, "diameter_um must be at most 400 um, the widest lumen"),
        (1e5, 10.0, "diameter_um must be at most 400 um, the widest lumen"),
        (6.0, 5e-324, "pitch_um must leave the sample lines a distance above 0 apart"),
        (6.0, 1e-9, "pitch_um of 1e-09 leaves the sample lines 2.5e-10 um apart, and a"),
        (6.0, 0.07, "a diameter_um of 6.0 is more than 320 of them wide"),
        (400.0, 4.9, "a diameter_um of 400.0 is more than 320 of them wide"),
    )
    taken = ((400.0, 10.0), (400.0, 10.000001), (400.0, 5.0), (6.0, 0.076), (6.0, 10.0))
    with monkeypatch.context() as patch:
        patch.setattr(np, "arange", no_array)
        for diameter, pitch, said in refused:
            with pytest.raises(ValueError, match=re.escape(said)):
                tubes.lines_inside(diameter, pitch)
        # at the bounds the count begins: it makes its first array
        for diameter, pitch in taken:
            with pytest.raises(ArrayMade):
                tubes.lines_inside(diameter, pitch)
    # a lumen of 8 um on lines 0.125 um apart is 64 lines wide, and is counted: by so
    # many lines its area is met within a hundredth, wherever it stands
    least, most = tubes.lines_inside(8.0, 0.5)
    area = math.pi * 16.0
    assert 0.99 < least * 0.125**2 / area < 1.0 < most * 0.125**2 / area < 1.01


def test_a_tube_between_the_sample_lines_is_counted_and_its_centre_line_is_marked() -> None:
    """A lumen of 2 um that runs level between two rows of sample lines, 1.25 um from
    each, meets no line: it has no lumen in any voxel. It is counted, and its centre
    line says that a vessel is there."""
    hair = ((10.0, 30.0, 41.0), (70.0, 30.0, 41.0), 1.0)

    made = drawn(planted(hair))

    assert not made["lumen"].any() and (made["piece"] == -1).all()
    assert made["pieces_without_a_line"].tolist() == [1]
    # y = 30 um is the face between two rows and belongs to the second
    assert marked(made) == {(8, 3, column) for column in range(1, 7)}
    assert (made["centreline"][8, 3, 1:7] == 100).all()
    # a hair's breadth wider it meets both rows of lines, and is no longer counted
    met = drawn(planted((*hair[:2], 1.3)))
    assert (
        met["lumen"][8, 2:4, 3].tolist() == [met["lumen"][8, 2, 3]] * 2 and met["lumen"].any()
    )
    assert met["pieces_without_a_line"].tolist() == [0]
    # a lumen that reaches the two rows of lines by a thousandth of a um has a chord of
    # a quarter of a step on them, which is none: no line meets it
    grazing = drawn(planted((*hair[:2], 1.2500001)))
    assert not grazing["lumen"].any() and (grazing["piece"] == -1).all()
    assert grazing["pieces_without_a_line"].tolist() == [1]
    # lines run through every depth: the hair above the depth cells is counted, with
    # no voxel on its centre line, and the wider one, which the lines meet there, is not
    high = tuple((x, y, -31.0) for x, y, _ in hair[:2])
    above = drawn(planted((*high, 1.0)))
    assert above["pieces_without_a_line"].tolist() == [1] and not marked(above)
    assert drawn(planted((*high, 1.3)))["pieces_without_a_line"].tolist() == [0]
    # with a wider vessel beside it, the count is of the hair alone; a piece that is
    # not drawn is not counted
    pair = planted(hair, LEVEL)
    assert drawn(pair)["pieces_without_a_line"].tolist() == [1]
    assert drawn(pair, use=np.array([False, True]))["pieces_without_a_line"].tolist() == [0]
    # along the beam between four lines, 1.77 um from each
    upright = drawn(planted(((30.0, 30.0, 20.0), (30.0, 30.0, 60.0), 1.7)))
    assert not upright["lumen"].any() and upright["pieces_without_a_line"].tolist() == [1]
    assert marked(upright) == {(cell, 3, 3) for cell in range(4, 12)}


def test_sample_lines_are_at_most_2_5_um_apart() -> None:
    """The lines of a preset: the smallest multiple of 4 that leaves them at most 2.5 um
    apart, 4 on the patterns of 3 mm and 8 on those of 6 mm. With either a voxel of
    5 um has 20,480 units."""
    assert len(PRESETS) == 6
    for name, device in PRESETS.items():
        pitch = 1000.0 * device.field_mm / device.a_scans
        lines = tubes.lines_per_a_scan(pitch)
        assert lines == {3.0: 4, 6.0: 8}[float(device.field_mm)], name
        assert pitch / lines <= 2.5 and (lines == 4 or pitch / (lines - 4) > 2.5), name
        plane = tubes.Plane(2, 2, pitch, lines)
        assert plane.line_um == pitch / lines
        assert lines * lines * CELL_UM * plane.steps_per_um == UNITS, name
        tubes.check_tubes(planted(LEVEL), plane)
    assert [tubes.lines_per_a_scan(pitch) for pitch in (2.0, 10.0, 10.000001, 20.0)] == [
        4,
        4,
        8,
        8,
    ]
    assert (
        tubes.Plane(1, 1, 10.0, 4).steps_per_um,
        tubes.Plane(1, 1, 12.0, 8).steps_per_um,
    ) == (256, 64)
    # a voxel that is all lumen has all its units, on either number of lines
    for plane in (PLANE, WIDE_PLANE):
        middle = plane.pitch_um * 2.5
        full = drawn(planted(((middle, middle, 5.0), (middle, middle, 75.0), 12.0)), plane)
        assert full["lumen"].max() == UNITS and (full["lumen"][2:14, 2, 2] == UNITS).all()
    # 6 mm on 256 A-scans, 23.4 um, has no number of lines
    for pitch in (20.000001, 6000.0 / 256, 40.0):
        with pytest.raises(ValueError, match="above 20 um"):
            tubes.lines_per_a_scan(pitch)
        with pytest.raises(ValueError, match="above 20 um"):
            tubes.check_tubes(planted(LEVEL), tubes.Plane(8, 8, pitch, 8))
    # a pitch is said in the digits that tell it from the bound: a last digit above 20
    # um is not "20 um is above 20 um"
    a_hair_above = math.nextafter(20.0, 21.0)
    for pitch, said in (
        (a_hair_above, "A pitch of 20.000000000000004 um is above 20 um"),
        (6000.0 / 256, "A pitch of 23.4375 um is above 20 um"),
        (25.0, "A pitch of 25 um is above 20 um"),
    ):
        with pytest.raises(ValueError, match=re.escape(said)):
            tubes.lines_per_a_scan(pitch)
    for pitch in (0.0, -10.0, math.nan, math.inf, "wide", None, True):
        with pytest.raises(ValueError, match="pitch_um"):
            tubes.lines_per_a_scan(pitch)


def test_units_are_conserved() -> None:
    """The sum of ``lumen`` over a grid that holds every lumen is the number of steps of
    merged chord on the sample lines of the plane, as whole numbers: on cells of 5 um
    and on samples of 12.5 um, and as few units are in a grid as it holds of them."""
    pieces = scattered(3, 16)
    plain = by_points(pieces, top_um=-20.0, count=24)

    in_cells = drawn(pieces, top_um=-20.0, count=24)
    in_samples = drawn(pieces, top_um=-25.0, step_um=12.5, count=10)

    on_lines = int(in_cells["lumen"].sum(dtype=np.int64))
    assert on_lines == plain["on_lines"] and on_lines > 20 * UNITS
    assert int(in_samples["lumen"].sum(dtype=np.int64)) == on_lines
    assert in_cells["lumen"][[0, -1]].sum() == 0 and in_samples["lumen"][[0, -1]].sum() == 0
    # a grid that ends in the lumens holds the steps of its own depths
    upper = drawn(pieces, top_um=-20.0, count=11)
    assert np.array_equal(upper["lumen"], in_cells["lumen"][:11])
    assert (
        int(upper["lumen"].sum(dtype=np.int64))
        == by_points(pieces, top_um=-20.0, count=11)["on_lines"]
    )
    # a sample of 12.5 um is two and a half cells: the samples from 0 hold the cells in
    # pairs of five layers of 2.5 um
    layers = drawn(pieces, top_um=-25.0, step_um=2.5, count=50)["lumen"].astype(np.int64)
    assert np.array_equal(layers.reshape(10, 5, 8, 8).sum(axis=1), in_samples["lumen"])
    assert np.array_equal(layers[2:].reshape(24, 2, 8, 8).sum(axis=1), in_cells["lumen"])
    # a chord end at exactly half a step is rounded upward, at the top as at the bottom.
    # A ball of 2.5 um + 1/512 um on a sample line, 10 um deep, reaches from 1919.5 to
    # 3200.5 steps under its centre: the steps 1920 to 3201, of which 2560 is the face
    # between two cells. The two lines of its A-scan 2.5 um beside the centre have 25
    # steps in either cell.
    ball = ((31.25, 31.25, 10.0), (31.25, 31.25, 10.0), 2.5 + 1.0 / 512.0)
    halves = drawn(planted(ball))["lumen"]
    assert halves[1, 3, 3] == (2560 - 1920) + 2 * 25
    assert halves[2, 3, 3] == (3201 - 2560) + 2 * 25


# ---------------------------------------------------------------------------------------
# The centre line
# ---------------------------------------------------------------------------------------


def test_all_axis_length_lies_in_marked_voxels() -> None:
    """Axes at random, off the edges and corners of the voxels: a voxel is marked exactly
    when the axis has length in its half-open box, and with several pieces the widest
    whose axis passes has it."""
    pieces = scattered(21, 30)
    place = standings(pieces)
    best: dict[tuple[int, int, int], int] = {}
    for n in range(len(pieces.row)):
        alone = tubes.Tubes(*(array[n : n + 1] for array in pieces))
        inside, _ = passed(*pieces.ends_um[n], top_um=-5.0, count=17)
        assert marked(drawn(alone, top_um=-5.0, count=17)) == set(inside)
        in_the_grid = sum(inside.values())
        along = pieces.ends_um[n, 1] - pieces.ends_um[n, 0]
        assert in_the_grid <= math.sqrt(float(along @ along)) + 1e-9
        for voxel in inside:
            best[voxel] = max(best.get(voxel, -1), place[int(pieces.row[n])])

    made = drawn(pieces, top_um=-5.0, count=17)

    assert marked(made) == set(best) and len(best) > 50
    for voxel, standing in best.items():
        assert place[int(made["centreline"][voxel])] == standing
    # a node on a face belongs to the voxel that has that face: its top, its face
    # towards row 0 and its face towards column 0. Planted in whole steps and whole
    # fine pixels, so that the quotients are whole numbers.
    on_faces = drawn(planted(((30.0, 40.0, 10.0), (30.0, 40.0, 10.0), 2.0)))
    assert marked(on_faces) == {(2, 4, 3)}
    along_a_face = drawn(planted(((12.5, 30.0, 10.0), (47.5, 30.0, 10.0), 2.0)))
    assert marked(along_a_face) == {(2, 3, column) for column in range(1, 5)}
    # an axis that ends on a face has no length beyond it
    to_a_face = drawn(planted(((35.0, 35.0, 7.0), (35.0, 35.0, 10.0), 2.0)))
    assert marked(to_a_face) == {(1, 3, 3)}
    # an axis that enters the depth cells through their top and leaves through their
    # bottom is marked from the first cell to the last: along the beam, and sloped
    upright = ((36.0, 37.0, -12.0), (36.0, 37.0, 93.0))
    assert marked(drawn(planted((*upright, 2.0)))) == {(cell, 3, 3) for cell in range(16)}
    sloped = ((11.3, 9.1, -17.0), (60.9, 51.7, 96.0))
    through = marked(drawn(planted((*sloped, 2.0))))
    assert through == set(passed(*sloped)[0])
    assert {cell for cell, _, _ in through} == set(range(16))
    # and the lumen follows the same faces: a chord from 5 to 10 um is in cell 1 alone
    flat = drawn(planted(((31.25, 31.25, 7.5), (31.25, 31.25, 7.5), 2.5)))
    assert np.flatnonzero(flat["lumen"][:, 3, 3]).tolist() == [1]
    assert flat["lumen"][1, 3, 3] == 5 * STEPS_PER_UM


def test_an_axis_through_edges_marks_what_it_passes_and_may_mark_what_it_touches() -> None:
    """Where an axis passes through an edge or a corner of a voxel, two crossings that are
    one place can come out a last digit apart. What holds there: every voxel in which
    the axis has more than 1e-9 um is marked, and every marked voxel is one whose
    closed box the axis meets."""
    through_edges = [
        ((5.0, 5.0, 12.5), (65.0, 65.0, 12.5)),
        ((-2.0, -6.0, 31.0), (26.0, 78.0, 31.0)),
        ((5.0, 35.0, 2.5), (65.0, 35.0, 32.5)),
        ((5.0, 30.0, 2.5), (65.0, 30.0, 32.5)),
        ((-1.0, -3.0, 20.0), (15.0, 45.0, 20.0)),
        ((-1.0, -7.0, 22.5), (11.0, 77.0, 27.5)),
        ((0.3, 0.9, 1.5), (70.3, 70.9, 71.5)),
        ((7.0, 77.0, 3.5), (77.0, 7.0, 73.5)),
        ((1.3, 3.1, 0.7), (16.2, 44.9, 39.7)),
    ]
    only_touched = 0
    for a, b in through_edges:
        inside, touched = passed(a, b)

        found = marked(drawn(planted((a, b, 2.0))))

        assert {voxel for voxel, length in inside.items() if length > 1e-9} <= found, (a, b)
        assert found <= touched, (a, b)
        only_touched += len(found - set(inside))
    # the first axis runs through the corners of eight A-scans: the voxels on its way
    # are marked, whatever becomes of those that it touches
    assert {(2, n, n) for n in range(1, 6)} <= marked(
        drawn(planted((*through_edges[0], 2.0)))
    )
    assert only_touched < 20


# ---------------------------------------------------------------------------------------
# Bands, order, shifts and depth grids
# ---------------------------------------------------------------------------------------


def test_bands_and_the_order_of_the_pieces_do_not_change_a_byte() -> None:
    """After the rounding of a chord everything is a whole number, so the rows of A-scans
    may be drawn one, seven or all at a time and the pieces may stand in any order."""
    pieces = scattered(8, 40)
    pieces = pieces._replace(radius_um=np.round(pieces.radius_um * 2.0) / 2.0)
    assert len(np.unique(pieces.radius_um)) < 20, "pieces of one radius meet"

    made = drawn(pieces, top_um=-10.0, count=18)

    assert (made["lumen"] > 0).sum() > 200
    for band in (1, 7, 8, 500):
        banded = drawn(pieces, top_um=-10.0, count=18, band=band)
        assert digest(banded) == digest(made), band
    rng = np.random.default_rng(1)
    for _ in range(3):
        order = rng.permutation(len(pieces.row))
        shuffled = tubes.Tubes(*(array[order] for array in pieces))
        again = drawn(shuffled, top_um=-10.0, count=18, band=5)
        assert digest(again) == digest(made)
    # with the rows numbered anew in the shuffled order, ``piece`` and ``centreline``
    # name the same pieces by their new rows, where no two of one radius are in a voxel:
    # tubes of forty different radii
    apart = pieces._replace(radius_um=pieces.radius_um + np.arange(40) / 128.0)
    made = drawn(apart, top_um=-10.0, count=18)
    order = rng.permutation(40)
    renumbered = tubes.Tubes(*(array[order] for array in apart))._replace(row=np.arange(40))
    again = drawn(renumbered, top_um=-10.0, count=18, band=3)
    back = np.append(apart.row[order], -1)
    for name in ("piece", "centreline"):
        assert np.array_equal(back[again[name]], made[name]), name
    for name in ("lumen", "kinds", "beds", "pieces_without_a_line"):
        assert np.array_equal(again[name], made[name]), name
    # 8 x 8 lines
    wide = scattered(9, 20, 72.0)
    assert digest(drawn(wide, WIDE_PLANE, band=1)) == digest(drawn(wide, WIDE_PLANE, band=4))


def test_a_displaced_a_scan_reads_through_its_shift() -> None:
    """With the shift (sx, sy) an A-scan reads the sample lines sx fine pixels towards
    greater x and sy towards smaller y of its own: the voxels are those of the plain
    rule on the lines that were read."""
    pieces = scattered(13, 14)
    still = drawn(pieces)
    nowhere = drawn(pieces, shifts=np.zeros((8, 8, 2), dtype=np.int8))
    assert digest(nowhere) == digest(still)

    # every A-scan one A-scan to the right: the picture shows the eye one column further
    # left, and its last column what lies beside the plane
    wider = tubes.Plane(8, 9, 10.0, 4)
    right = np.zeros((8, 8, 2), dtype=np.int16)
    right[..., 0] = 4
    moved = drawn(pieces, shifts=right)
    for name in ("lumen", "piece", "centreline", "kinds", "beds"):
        assert np.array_equal(moved[name], drawn(pieces, wider)[name][:, :, 1:]), name
    # every A-scan one A-scan up: the eye one row further down
    up = np.zeros((8, 8, 2), dtype=np.int16)
    up[..., 1] = 4
    moved = drawn(pieces, shifts=up)
    assert np.array_equal(moved["lumen"][:, 1:], still["lumen"][:, :-1])
    assert np.array_equal(moved["centreline"][:, 1:], still["centreline"][:, :-1])
    # one B-scan displaced by half an A-scan and a few A-scans each by itself, bands of
    # three rows: against the plain reading of the lines
    some = np.zeros((8, 8, 2), dtype=np.int64)
    some[3, :, 0] = 2
    some[5, 2] = (-7, 3)
    some[6, 6] = (9, -11)
    some[0, 0] = (-24, 24)
    moved = drawn(pieces, shifts=some, band=3)
    agree_with_points(moved, by_points(pieces, shifts=some), pieces)
    unmoved = (some == 0).all(axis=2)
    assert np.array_equal(moved["lumen"][:, unmoved], still["lumen"][:, unmoved])
    assert not np.array_equal(moved["lumen"][:, 3], still["lumen"][:, 3])
    assert digest(moved) == digest(drawn(pieces, shifts=some, band=8))
    # a shift is the tubes moved the other way: on 8 x 8 lines, where a fine pixel of
    # 3 um is two lines
    wide = scattered(14, 12, 72.0)
    by_shift = np.zeros((6, 6, 2), dtype=np.int8)
    by_shift[...] = (3, -2)
    moved = drawn(wide, WIDE_PLANE, shifts=by_shift)
    there = drawn(wide._replace(ends_um=wide.ends_um - [9.0, 6.0, 0.0]), WIDE_PLANE)
    for name in ("lumen", "piece", "centreline", "kinds", "beds"):
        assert np.array_equal(moved[name], there[name]), name
    agree_with_points(moved, by_points(wide, WIDE_PLANE, shifts=by_shift), wide)


def test_a_depth_step_of_12_5_um_is_3200_steps() -> None:
    """The grid of a later volume is served by the same function: samples of 12.5 um are
    3,200 steps of 1/256 um on 4 x 4 lines and 800 of 1/64 um on 8 x 8, and a voxel of
    either has 51,200 units."""
    for plane, per_line in ((PLANE, 3200), (WIDE_PLANE, 800)):
        middle = plane.pitch_um * 2.5
        pieces = planted(
            ((middle, middle, 4.0), (middle, middle, 96.0), 13.0),
            ((7.3, 9.1, 22.0), (44.0, 51.0, 71.0), 4.4),
        )

        made = drawn(pieces, plane, step_um=12.5, count=8)

        assert plane.lines**2 * per_line == 51200
        assert made["lumen"].dtype == np.uint16 and made["lumen"].max() == 51200
        assert (made["lumen"][1:7, 2, 2] == 51200).all()
        # a sample is its five layers of 2.5 um, which is two and a half cells of 5 um
        layers = drawn(pieces, plane, step_um=2.5, count=40)["lumen"].astype(np.int64)
        cells = drawn(pieces, plane, step_um=5.0, count=20)["lumen"].astype(np.int64)
        rows, columns = plane.rows, plane.columns
        assert np.array_equal(layers.reshape(8, 5, rows, columns).sum(axis=1), made["lumen"])
        assert np.array_equal(layers.reshape(20, 2, rows, columns).sum(axis=1), cells)
        assert np.array_equal(cells[0::5] + cells[1::5] + layers[4::10], made["lumen"][0::2])
        agree_with_points(made, by_points(pieces, plane, step_um=12.5, count=8), pieces)
        # the centre line is found on the grid that is asked for: the voxels that the
        # second axis passes by exact fractions, in samples of 12.5 um and in cells of
        # 5 um from another top
        a, b = pieces.ends_um[1]
        alone = planted((a, b, 4.4))
        in_samples = marked(drawn(alone, plane, step_um=12.5, count=8))
        assert in_samples == set(passed(a, b, plane, step_um=12.5, count=8)[0])
        in_cells = marked(drawn(alone, plane, top_um=-5.0, count=20))
        assert in_cells == set(passed(a, b, plane, top_um=-5.0, count=20)[0])
        assert len(in_cells) > len(in_samples) > 4
        assert marked(made) == in_samples | {(sample, 2, 2) for sample in range(8)}
    # a top or a step that is no whole number of steps is refused, and so is a voxel of
    # more units than 16 bits hold
    pieces = planted(LEVEL)
    for name, top_um, step_um in (
        ("step_um", 0.0, 12.5 + 1.0 / 512.0),
        ("step_um", 0.0, 0.001),
        ("step_um", 0.0, 0.0),
        ("step_um", 0.0, -5.0),
        ("step_um", 0.0, 16.0),
        ("step_um", 0.0, math.nan),
        ("top_um", 0.001, 5.0),
        ("top_um", math.inf, 5.0),
        ("top_um", "high", 5.0),
    ):
        with pytest.raises(ValueError, match=name):
            tubes.shares(pieces, PLANE, top_um, step_um, 4)
    assert (
        drawn(pieces, step_um=1.0 / 256.0, top_um=40.0, count=3)["lumen"][:, 3, 3].tolist()
        == [8] * 3
    )
    assert drawn(pieces, step_um=15.0, count=5)["lumen"].max() < 61440


def test_the_lumen_drawn_alone_is_the_lumen_of_the_shares() -> None:
    """Whoever draws pieces to count their lumen asks the rule for the lumen alone
    (``_lumen_alone``). It gives the array ``lumen`` of the shares and their count of
    the pieces that no sample line meets, for the same arguments and to the byte: on
    both numbers of sample lines, on two depth grids, through shifts, in bands, for a
    choice of pieces and for none. What the shares refuse is refused. And the arrays
    that name a piece, a centre line, the kinds and the beds in every voxel are not
    made: such a drawing asks for the 2 bytes a voxel of its lumen and for what a band
    of rows takes while it is drawn, where the shares return 12 bytes a voxel."""
    pieces = planted_network()
    shifts = np.zeros((8, 8, 2), dtype=np.int8)
    shifts[2, :, 0], shifts[:, 5, 1], shifts[6, 1] = 3, -9, (24, -24)
    wide = pieces._replace(ends_um=pieces.ends_um * [0.9, 0.9, 1.0])
    some = np.arange(len(pieces.row)) % 3 > 0
    hairs = planted(
        ((10.0, 30.0, 41.0), (70.0, 30.0, 41.0), 1.0),
        ((10.0, 50.0, 41.0), (70.0, 50.0, 41.0), 0.0),
        ((30.0, 30.0, 20.0), (30.0, 30.0, 60.0), 1.7, 1),
        LEVEL,
    )
    whole_numbers = np.zeros(0, dtype=np.int64)
    none = tubes.Tubes(np.zeros((0, 2, 3)), np.zeros(0), *[whole_numbers] * 3)
    asked: list[tuple[tubes.Tubes, tubes.Plane, float, float, int, dict[str, Any]]] = [
        (pieces, PLANE, -20.0, CELL_UM, 24, {}),
        (pieces, PLANE, -20.0, CELL_UM, 24, {"shifts": shifts}),
        (pieces, PLANE, -20.0, CELL_UM, 24, {"shifts": shifts, "band": 3, "use": some}),
        (wide, WIDE_PLANE, 0.0, 12.5, 7, {}),
        (wide, WIDE_PLANE, 15.0, CELL_UM, 9, {"band": 1, "use": ~some}),
        (pieces, PLANE, 0.0, CELL_UM, CELLS, {"use": np.zeros(len(pieces.row), dtype=bool)}),
        (hairs, PLANE, 0.0, CELL_UM, CELLS, {}),
        (hairs, PLANE, 0.0, CELL_UM, CELLS, {"use": np.array([True, False, True, True])}),
        (none, PLANE, 0.0, CELL_UM, CELLS, {}),
    ]
    with_lumen, counted = 0, []

    for of_pieces, plane, top_um, step_um, count, more in asked:
        whole = tubes.shares(of_pieces, plane, top_um, step_um, count, **more)
        made = tubes._lumen_alone(of_pieces, plane, top_um, step_um, count, **more)

        lumen, without_a_line = made
        assert len(made) == 2 and type(without_a_line) is int
        assert lumen.dtype == np.uint16 and lumen.shape == whole["lumen"].shape
        assert lumen.tobytes() == whole["lumen"].tobytes()
        assert [without_a_line] == whole["pieces_without_a_line"].tolist()
        with_lumen += bool(lumen.any())
        counted.append(without_a_line)
    # the hair of the planted network on lines 2.5 um apart, which lines 1.5 um apart
    # meet; and three of the four planted last: a hair, a piece without a lumen and a
    # thin one along the beam between four lines
    assert (with_lumen, counted) == (7, [1, 1, 1, 0, 0, 0, 3, 2, 0])
    # it has the arguments of the shares, and their door
    assert inspect.signature(tubes._lumen_alone).parameters.keys() == (
        inspect.signature(tubes.shares).parameters.keys()
    )
    for wrong, named in (
        ({"top_um": 0.001}, "top_um"),
        ({"step_um": 16.0}, "step_um"),
        ({"count": 0}, "count"),
        ({"use": np.ones(3, dtype=bool)}, "use must hold a truth value"),
        ({"shifts": np.zeros((8, 8), dtype=np.int8)}, "shifts must hold"),
        ({"plane": tubes.Plane(8, 8, 10.0, 8)}, "lines of plane"),
        ({"tubes": pieces._replace(radius_um=-pieces.radius_um)}, "radius_um of row 0"),
    ):
        given: dict[str, Any] = {
            "tubes": pieces,
            "plane": PLANE,
            "top_um": 0.0,
            "step_um": CELL_UM,
            "count": 4,
            **wrong,
        }
        for door in (tubes.shares, tubes._lumen_alone):
            with pytest.raises(ValueError, match=named):
                door(**given)

    # what a drawing asks for, on a plane with many voxels to a piece: the lumen alone
    # is 2 bytes a voxel and stays below 4 with what a band takes, the shares return
    # five arrays of 12 bytes a voxel together
    large, cells = tubes.Plane(128, 128, 10.0, 4), 128
    voxels = cells * large.rows * large.columns
    kept: dict[str, Any] = {}

    def draw(name: str) -> None:
        kept[name] = getattr(tubes, name)(pieces, large, -20.0, CELL_UM, cells)

    alone = traced_peak(lambda: draw("_lumen_alone"))
    shared = traced_peak(lambda: draw("shares"))
    assert sum(array.nbytes for array in kept["shares"].values()) == 12 * voxels + 8
    assert kept["_lumen_alone"][0].nbytes == 2 * voxels
    assert 2 * voxels <= alone < 4 * voxels and 12 * voxels <= shared < 15 * voxels
    assert np.array_equal(kept["_lumen_alone"][0], kept["shares"]["lumen"])


# ---------------------------------------------------------------------------------------
# What the module stands on
# ---------------------------------------------------------------------------------------


def test_the_arrays_of_the_planted_network_have_this_digest() -> None:
    """The same tubes give the same arrays wherever they are drawn: three draws of one
    planted set, on both numbers of lines, on two depth grids and through shifts, held
    by their SHA-256. A change that is not meant to change the rule leaves them."""
    pieces = planted_network()
    assert len(pieces.row) == 47
    in_sixteenths = pieces.ends_um[3:] * 16.0
    assert np.array_equal(in_sixteenths, np.floor(in_sixteenths))
    shifts = np.zeros((8, 8, 2), dtype=np.int8)
    for n in range(8):
        shifts[n, :, 0] = (0, 3, -5, 0, 24, 1, 0, -24)[n]
        shifts[:, n, 1] += (0, 0, 2, -9, 0, 0, 24, 0)[n]
    wide = pieces._replace(ends_um=pieces.ends_um * [0.9, 0.9, 1.0])

    found = {
        "cells of 5 um on 4 x 4 lines": drawn(pieces, top_um=-20.0, count=24),
        "the same through shifts": drawn(pieces, top_um=-20.0, count=24, shifts=shifts),
        "samples of 12.5 um on 8 x 8 lines": drawn(wide, WIDE_PLANE, step_um=12.5, count=7),
    }

    for name, made in found.items():
        assert (made["lumen"] > 0).sum() > 150 and (made["centreline"] >= 0).sum() > 50, name
    assert found["cells of 5 um on 4 x 4 lines"]["pieces_without_a_line"].tolist() == [1]
    assert {name: digest(made) for name, made in found.items()} == DIGESTS


def test_the_module_computes_with_five_operations() -> None:
    """Sums, differences, products, quotients and square roots of 64-bit numbers have one
    correctly rounded result; a power, a hypotenuse, a mean or a product of matrices of
    a numerical library need not have. The module uses exactly these names of numpy,
    no power operator and no matrix product; it reaches numpy as ``np`` alone, imports
    nothing else that computes and calls no builtin that does. The names say what the
    operations are called, not in which order they stand: the chords of the module
    before their rounding are those of the closed form written out with Python's own
    numbers (``chord_as_written``), to the last bit."""
    source = Path(tubes.__file__)
    tree = ast.parse(source.read_text(encoding="utf-8"))
    of_numpy = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "np"
    }
    arithmetic = {"abs", "ceil", "floor", "maximum", "minimum", "sqrt"}
    whole_numbers = {"add", "bitwise_or"}
    order_and_choice = {
        "argsort",
        "argwhere",
        "flatnonzero",
        "lexsort",
        "nonzero",
        "searchsorted",
        "sort",
        "where",
    }
    making = {"arange", "array", "asarray", "broadcast_to", "empty", "full", "ones", "zeros"}
    making |= {"concatenate", "cumsum", "r_", "repeat", "errstate", "inf"}
    types = {"bool_", "float64", "int32", "int64", "ndarray", "uint16", "uint8"}
    assert of_numpy == arithmetic | whole_numbers | order_and_choice | making | types
    operators = {
        type(node.op)
        for node in ast.walk(tree)
        if isinstance(node, (ast.BinOp, ast.AugAssign))
    }
    assert ast.Pow not in operators and ast.MatMult not in operators
    methods = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert not methods & {
        "dot",
        "vdot",
        "inner",
        "tensordot",
        "matmul",
        "einsum",
        "mean",
        "std",
        "prod",
        "hypot",
        "power",
        "exp",
        "log",
        "sin",
        "cos",
        "interp",
        "linalg",
    }
    # the sums of the module: of truth values, of whole numbers along the three axes of
    # a crossing, and the whole steps that are added to a voxel
    sums = [
        ast.unparse(node.func.value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "sum"
    ]
    assert sorted(sums) == ["inside", "over & ~met", "pairs"]

    # numpy comes in as ``np`` and by no name of its own, and beside it stand five
    # modules of the standard library, none of which computes with a number
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {(alias.name, alias.asname) for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import"
            imported.add((node.module, None))
    assert imported == {
        ("__future__", None),
        ("operator", None),
        ("collections.abc", None),
        ("dataclasses", None),
        ("typing", None),
        ("numpy", "np"),
    }
    assert {name.split(".")[0] for name, _ in imported} - set(sys.stdlib_module_names) == {
        "numpy"
    }
    called = {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    assert not called & {"pow", "sum", "divmod", "round", "complex"}
    assert the_chords_differ_from_the_form_as_written() == 0
    script = (
        "import importlib.util, sys;"
        f"spec = importlib.util.spec_from_file_location('tubes_alone', {str(source)!r});"
        "module = importlib.util.module_from_spec(spec);"
        "sys.modules['tubes_alone'] = module;"
        "spec.loader.exec_module(module);"
        "import numpy as np;"
        "ends = np.array([[[10.0, 31.25, 40.0], [70.0, 31.25, 40.0]]]);"
        "one = np.array([1]);"
        "pieces = module.Tubes(ends, np.array([3.0]), one, one, one);"
        "made = module.shares(pieces, module.Plane(8, 8, 10.0, 4), 0.0, 5.0, 16);"
        "assert made['lumen'].any() and module.lines_inside(6.0, 10.0) == (4, 6);"
        "others = ('scipy', 'pandas', 'PIL', 'skimage', 'matplotlib', 'vivarium');"
        "others += ('vivarium_eye_vessels',);"
        "loaded = [name for name in others if name in sys.modules];"
        "assert not loaded, loaded"
    )
    subprocess.run([sys.executable, "-c", script], check=True)


def test_what_tubes_cannot_be_is_refused_by_name() -> None:
    """The door names the entry and the first row that has it, before anything is
    drawn: the row of the segment table, which is the smallest row among the pieces
    with such an entry wherever they stand in the arrays, and the place of its piece.
    ``shares`` goes through the same door and has one for each of its own
    arguments."""
    pieces = planted(LEVEL, SLOPE, UPRIGHT)
    tubes.check_tubes(pieces, PLANE)
    assert tubes.check_tubes(pieces, WIDE_PLANE) is None

    def refused(wrong: Any, plane: Any, saying: str) -> None:
        with pytest.raises(ValueError, match=saying):
            tubes.check_tubes(wrong, plane)
        with pytest.raises(ValueError, match=saying):
            tubes.shares(wrong, plane, 0.0, CELL_UM, 4)

    def with_entry(name: str, piece: int, value: Any) -> tubes.Tubes:
        array = np.array(getattr(pieces, name), copy=True)
        array[piece] = value
        return pieces._replace(**{name: array})

    for value in (math.nan, math.inf, -math.inf, 2e9):
        refused(
            with_entry("ends_um", 1, [[1.0, 2.0, 3.0], [4.0, value, 6.0]]),
            PLANE,
            r"ends_um of row 101 is \[\[1.0, 2.0, 3.0\], \[4.0, .*\(entry 1 of the arrays\)",
        )
        refused(with_entry("radius_um", 2, value), PLANE, "radius_um of row 102 is ")
    refused(
        with_entry("radius_um", 1, -0.5),
        PLANE,
        r"radius_um of row 101 is -0.5: .* not below 0 \(entry 1 of the arrays\)",
    )
    tubes.check_tubes(with_entry("radius_um", 1, 0.0), PLANE)
    kinds, beds = sorted(interchange.KIND_NAMES), sorted(
        (*interchange.BEDS, interchange.CONNECTING)
    )
    assert (kinds, beds) == ([1, 2, 3], [0, 1, 2, 3, 4])
    for kind in kinds:
        tubes.check_tubes(with_entry("kind", 0, kind), PLANE)
    for bed in beds:
        tubes.check_tubes(with_entry("bed", 0, bed), PLANE)
    for kind in (0, 4, -1):
        refused(
            with_entry("kind", 2, kind),
            PLANE,
            rf"kind of row 102 is {kind}: a kind is one of \[1, 2, 3\]",
        )
    for bed in (-1, 5):
        refused(
            with_entry("bed", 0, bed), PLANE, rf"bed of row 100 is {bed}: a bed is one of"
        )
    # a row that cannot be is named by its place in the arrays, the first such place
    refused(with_entry("row", 1, -1), PLANE, "row of entry 1 of the arrays is -1")
    refused(with_entry("row", 1, 2**31), PLANE, "row of entry 1 of the arrays is 2147483648")
    refused(with_entry("row", 2, 100), PLANE, "row 100 stands for more than one piece")
    refused(pieces._replace(row=np.array([5, -3, -1])), PLANE, "row of entry 1 of the arrays")
    # of several pieces with an entry that cannot be, the first row is named
    four = planted(SLOPE, SLOPE, SLOPE, SLOPE)
    below_0 = four._replace(radius_um=np.array([4.0, -1.0, 4.0, -2.0]))
    no_kind = four._replace(kind=np.array([3, 3, 9, 7]))
    no_bed = four._replace(bed=np.array([1, 8, 1, -2]))
    ends = np.array(four.ends_um)
    ends[1, 1, 2], ends[3, 0, 0] = math.nan, math.inf
    refused(below_0, PLANE, r"radius_um of row 101 is -1.0: .*\(entry 1 of the arrays\)")
    refused(no_kind, PLANE, r"kind of row 102 is 9: .*\(entry 2 of the arrays\)")
    refused(no_bed, PLANE, r"bed of row 101 is 8: .*\(entry 1 of the arrays\)")
    refused(four._replace(ends_um=ends), PLANE, "ends_um of row 101 is ")
    # which is the smallest row, wherever its piece stands: the rows turned round
    turned = np.array([103, 102, 101, 100])
    refused(
        below_0._replace(row=turned),
        PLANE,
        r"radius_um of row 100 is -2.0: .*\(entry 3 of the arrays\)",
    )
    refused(no_kind._replace(row=turned), PLANE, "kind of row 100 is 7")
    refused(no_bed._replace(row=turned), PLANE, "bed of row 100 is -2")
    refused(four._replace(ends_um=ends, row=turned), PLANE, r"ends_um of row 100 is \[\[inf")
    # whole numbers of any whole type are taken, and one that is too large for 64 bits
    # with a sign is named as it is
    small = pieces._replace(
        kind=pieces.kind.astype(np.int8),
        bed=pieces.bed.astype(np.uint8),
        row=pieces.row.astype(np.uint16),
    )
    tubes.check_tubes(small, PLANE)
    assert digest(drawn(small)) == digest(drawn(pieces))
    huge = np.array([1, 2**63 + 5, 2], dtype=np.uint64)
    refused(pieces._replace(row=huge), PLANE, f"row of entry 1 of the arrays is {2**63 + 5}:")
    refused(pieces._replace(kind=huge), PLANE, f"kind of row 101 is {2**63 + 5}:")
    refused(pieces._replace(bed=huge), PLANE, f"bed of row 101 is {2**63 + 5}:")
    # arrays of another shape or kind
    refused(
        pieces._replace(ends_um=pieces.ends_um[:, :, :2]),
        PLANE,
        r"ends_um must have the shape \(3, 2, 3\)",
    )
    refused(pieces._replace(ends_um=pieces.ends_um[:2]), PLANE, "ends_um must have the shape")
    refused(pieces._replace(radius_um=["a", "b", "c"]), PLANE, "radius_um must hold numbers")
    refused(
        pieces._replace(kind=pieces.kind.astype(float)),
        PLANE,
        "kind must hold a whole number",
    )
    refused(
        pieces._replace(bed=pieces.bed[:2]),
        PLANE,
        "bed must hold a whole number for each of the 3",
    )
    refused(
        pieces._replace(row=np.array([True, False, True])),
        PLANE,
        "row must hold a whole number",
    )
    refused((pieces.ends_um, pieces.radius_um), PLANE, "tubes must be a Tubes")
    refused(None, PLANE, "tubes must be a Tubes")
    # the plane
    refused(pieces, tubes.Plane(8, 8, 20.5, 8), "pitch of 20.5 um is above 20 um")
    refused(pieces, tubes.Plane(8, 8, 0.0, 4), "pitch_um must be above 0")
    refused(
        pieces,
        tubes.Plane(8, 8, 10.0, 8),
        "lines of plane must be 4 for a pitch of 10 um, not 8",
    )
    refused(
        pieces,
        tubes.Plane(8, 8, 12.0, 4),
        "lines of plane must be 8 for a pitch of 12 um, not 4",
    )
    refused(pieces, tubes.Plane(0, 8, 10.0, 4), "rows of plane must be at least 1")
    refused(pieces, tubes.Plane(8, 2.5, 10.0, 4), "columns of plane must be a whole number")
    for lines in (4.0, "4", True, None):
        refused(
            pieces,
            tubes.Plane(8, 8, 10.0, lines),
            f"lines of plane must be a whole number, not {lines!r}",
        )
    refused(pieces, (8, 8, 10.0, 4), "plane must be a Plane")
    # a plane that passes the door is drawn, whatever kind of number its numbers are:
    # they are taken as three whole numbers and a 64-bit pitch
    as_given = digest(drawn(pieces))
    for plane in (
        tubes.Plane(np.int64(8), np.int32(8), np.float64(10.0), np.int16(4)),
        tubes.Plane(8, 8, 10, 4),
        tubes.Plane(8, 8, Fraction(10), 4),
    ):
        tubes.check_tubes(pieces, plane)
        assert digest(drawn(pieces, plane)) == as_given
    in_32_bits = tubes.Plane(8, 8, np.float32(9.3), 4)
    assert digest(drawn(pieces, in_32_bits)) == digest(
        drawn(pieces, tubes.Plane(8, 8, float(np.float32(9.3)), 4))
    )
    with pytest.raises(ValueError, match="lines of plane must be one of"):
        tubes.Plane(8, 8, 10.0, 6).steps_per_um
    # what ``shares`` is asked for
    for name, more in (
        ("count", {"count": 0}),
        ("count", {"count": 2.5}),
        ("band", {"band": 0}),
        ("band", {"band": True}),
        ("use", {"use": np.array([True, False])}),
        ("use", {"use": np.array([1, 0, 1])}),
        ("shifts", {"shifts": np.zeros((8, 8), dtype=np.int8)}),
        ("shifts", {"shifts": np.zeros((8, 8, 2))}),
        ("shifts", {"shifts": np.full((8, 8, 2), 128, dtype=np.int16)}),
    ):
        with pytest.raises(ValueError, match=name):
            drawn(pieces, **more)
    far = np.zeros((8, 8, 2), dtype=np.int16)
    far[4, 6] = (0, -200)
    with pytest.raises(ValueError, match=r"row 4 and column 6 are \[0, -200\]"):
        drawn(pieces, shifts=far)
    # the rows that are drawn at a time unless a number is given, which bound the memory
    assert inspect.signature(tubes.shares).parameters["band"].default == 16
    # tubes without a piece are drawn, as nothing
    none = tubes.Tubes(np.zeros((0, 2, 3)), np.zeros(0), *(np.zeros(0, dtype=np.int64),) * 3)
    made = drawn(none)
    assert not made["lumen"].any() and (made["piece"] == -1).all()
    assert [made[name].dtype.name for name in made] == [
        "uint16",
        "int32",
        "int32",
        "uint8",
        "uint8",
        "int64",
    ]
    assert list(made) == [
        "lumen",
        "piece",
        "centreline",
        "kinds",
        "beds",
        "pieces_without_a_line",
    ]
    assert made["lumen"].shape == (CELLS, 8, 8) and made["pieces_without_a_line"].shape == (
        1,
    )


def test_text_is_no_number_also_where_it_spells_one() -> None:
    """Text is no number for the rule, also where it spells one: a pitch, a diameter,
    a top and a depth step that are given as text or as bytes are refused by their
    names, and so are ends and radii that hold text, each of which a conversion would
    take as the number that it spells. Truth values and objects are no numbers of an
    array either. What is given as numbers of any kind is drawn as before."""
    pieces = planted(LEVEL, SLOPE, UPRIGHT)
    as_given = digest(drawn(pieces))
    spelt = ("10", "10.0", " 10 ", "1e1", b"10", bytearray(b"10"))
    spelt += (np.str_("10"), np.bytes_(b"10"), np.array("10"), np.array(b"10"))
    for text in spelt:
        # each of them spells ten, which is a pitch
        assert float(text) == 10.0
        for refused in (
            lambda: tubes.lines_per_a_scan(text),
            lambda: tubes.lines_inside(6.0, text),
            lambda: tubes.check_tubes(pieces, tubes.Plane(8, 8, text, 4)),
            lambda: drawn(pieces, tubes.Plane(8, 8, text, 4)),
        ):
            with pytest.raises(ValueError, match="pitch_um must be a number, not "):
                refused()
        with pytest.raises(ValueError, match="diameter_um must be a number, not "):
            tubes.lines_inside(text, 10.0)
        with pytest.raises(ValueError, match="top_um must be a number, not "):
            drawn(pieces, top_um=text)
        with pytest.raises(ValueError, match="step_um must be a number, not "):
            drawn(pieces, step_um=text)
    # the numbers that they spell are taken, of whatever kind of number they are
    assert tubes.lines_per_a_scan(10) == tubes.lines_per_a_scan(np.float32(10.0)) == 4
    assert tubes.lines_inside(6, np.int64(10)) == tubes.lines_inside(6.0, 10.0) == (4, 6)
    assert digest(drawn(pieces, top_um=0, step_um=np.float64(5.0))) == as_given

    def refused_of(name: str, wrong: Any) -> None:
        saying = f"{name} must hold numbers: text, also text that spells numbers"
        for asked in (
            lambda: tubes.check_tubes(pieces._replace(**{name: wrong}), PLANE),
            lambda: drawn(pieces._replace(**{name: wrong})),
        ):
            with pytest.raises(ValueError, match=saying):
                asked()

    # ends and radii that hold text: as an array of text or of bytes, as a list, and
    # as objects among which one is text
    radius, ends = pieces.radius_um, pieces.ends_um
    assert np.array_equal(np.asarray(radius.astype(str), dtype=np.float64), radius)
    refused_of("radius_um", radius.astype(str))
    refused_of("radius_um", radius.astype(bytes))
    refused_of("radius_um", [str(value) for value in radius.tolist()])
    refused_of("radius_um", np.array([3.0, "4.0", 3.0], dtype=object))
    refused_of("ends_um", ends.astype(str))
    refused_of(
        "ends_um", [[[str(value) for value in end] for end in piece] for piece in ends]
    )
    # truth values and objects are no numbers of an array either
    refused_of("radius_um", np.array([True, True, True]))
    refused_of("radius_um", radius.astype(object))
    refused_of("ends_um", ends.astype(object))
    refused_of("ends_um", ends > 30.0)
    # numbers of any kind are, as a list as well: they are drawn as 64-bit numbers
    assert digest(drawn(pieces._replace(radius_um=radius.tolist()))) == as_given
    assert digest(drawn(pieces._replace(radius_um=radius.astype(np.int64)))) == as_given
    assert digest(drawn(pieces._replace(ends_um=ends.tolist()))) == as_given
    in_32_bits = pieces._replace(ends_um=ends.astype(np.float32))
    assert digest(drawn(in_32_bits)) == as_given
