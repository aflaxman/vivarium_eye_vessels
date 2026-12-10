"""Vessels as tubes in space: how much of every voxel is lumen, and of which piece.

A network gives every piece of vessel two nodes, each with a place and a depth, and one
lumen radius. In space such a piece is every point that lies within its radius of the
straight line between its two nodes: a cylinder with a ball of the same radius at either
end. The lumen of a network is the union of its pieces, every place counted once. So a
bend has no gap and no double count, a free end is round, where the radius changes the
wider piece reaches into the thinner one with a rounded shoulder, and no piece is cut at
the border of a field. This module draws that union into voxels by one rule and holds
nothing else: it knows no scene, no file and no table. It is given the pieces as arrays
in um and returns arrays of whole numbers.

    plane = Plane(rows, columns, pitch_um, lines_per_a_scan(pitch_um))
    made = shares(tubes, plane, top_um=-20.0, step_um=5.0, count=64)
    made["lumen"][k, i, j]             # units of lumen in the voxel, of 20,480
    made["piece"][k, i, j]             # row of the widest piece with lumen there
    made["centreline"][k, i, j]        # row of the widest piece whose axis passes

**Places.** A plane has ``rows`` x ``columns`` A-scans, ``pitch_um`` apart. A place is
(x, y, depth) in um: x along the columns from the edge of column 0, y along the rows
from the edge of row 0, depth downward from the inner limiting membrane. A-scan (i, j)
holds the places with y from ``pitch_um`` i up to, not including, ``pitch_um`` (i + 1),
and x alike. A piece may lie partly or wholly beside the plane, above it or below.

**Sample lines.** An A-scan is cut into ``lines`` x ``lines`` equal squares, and through
the centre of each runs a sample line along the beam: line n of a side lies at
(n + 0.5) ``pitch_um`` / ``lines``. :func:`lines_per_a_scan` gives the number for a
pitch: the smallest multiple of 4 for which the lines are at most 2.5 um apart, 4 up to
a pitch of 10 um and 8 up to 20 um. A wider pitch is refused.

**The chord of a piece on a line** is the stretch of depth in which the line lies
inside the piece, a closed form. With the line at (qx, qy), the piece from A to B and
its radius r,

    dx = Bx - Ax (dy, dz alike)       L = sqrt((dx dx + dy dy) + dz dz)
    ux = dx / L (uy, uz alike)        f = ux ux + uy uy          rr = r r
    wx = qx - Ax, wy = qy - Ay        ww = wx wx + wy wy

    ball at A      s = rr - ww; if s >= 0, from Az - sqrt(s) to Az + sqrt(s)
    ball at B      alike, with the line seen from B
    cylinder       if f > 1e-12 and L > 0: c = wx ux + wy uy and
                   D = f rr - (f ww - c c); if D >= 0, from Az + (c uz - sqrt(D)) / f
                   to Az + (c uz + sqrt(D)) / f, cut at the two end planes
                   Az + (0 - c) / uz and Az + (L - c) / uz where |uz| > 1e-12, and kept
                   only for 0 <= c <= L where it is not

The chord reaches from the least top to the greatest bottom of the parts that exist,
and exists if its bottom lies below its top. A piece with f <= 1e-12 runs along the
beam: its chord is the span of its two balls. A piece without length is a ball. A piece
with a radius of 0 has no lumen.

**Whole units.** Both ends of a chord are rounded to whole steps of depth, a half
upward: a step is 1/256 um with 4 lines and 1/64 um with 8. A chord that has no length
after that is none; such a chord is shorter than one step. On every line the chords of
all pieces are merged where they overlap or touch. The ``lumen`` of a voxel is the
number of steps of merged chord inside its depths, summed over its lines. A depth cell
of 5 um so has 20,480 units with either number of lines (16 lines of 1,280 steps, or 64
of 320), and ``lumen`` / 20480 is the share of the voxel that is lumen: exact along the
beam to one step, sampled across. Everything after the rounding is a whole number, so
no sum, no largest value and no bitwise "or" depends on the order of the pieces or on
how the rows are drawn in bands. A lumen that passes between the sample lines of a
voxel is not in ``lumen``: with lines 2.5 um apart that can be a lumen thinner than
3.5 um that runs along the beam, or thinner than 2.5 um that is level. A tube along
the beam is counted by whole lines (:func:`lines_inside`).

**Who has a voxel.** ``piece`` names the widest piece that has a chord of at least one
step inside the voxel on one of its lines, and among pieces of one radius the one with
the smallest row. ``kinds`` and ``beds`` have a bit for every kind (1 artery, 2 vein,
4 capillary) and every bed (1 << bed) with such a chord. This follows the lines and not
the box: a piece whose lumen reaches a voxel between its lines is not named there, and
where ``lumen`` is 0 no piece is named.

**The centre line** is found without sample lines. ``centreline`` names the widest
piece whose axis, the straight line between its two nodes, passes through the voxel;
a voxel is a half-open box, which has its top and its faces towards row 0 and column
0. The places at which an axis crosses the faces of the fine pixels (a quarter of an
A-scan a side) and of the depth cells are computed as quotients and put in order, and
the fine pixel and cell that hold the middle of each stretch between two of them are
marked. A piece without length marks the voxel of its node. Where an axis passes
through an edge of a voxel, or within a last digit of one, a voxel that it only
touches may be marked and one that it passes for less than a last digit of its length
may not be. A centre line is marked whether or not a sample line meets the lumen, and
so is that of a piece with a radius of 0, which has no lumen and is a piece all the
same. ``pieces_without_a_line`` counts the pieces whose axis passes over an A-scan of
the plane and whose lumen no sample line meets. A sample line runs through every
depth, so the count does not look at the depth cells: a piece above or below them is
counted if no line meets it there. A piece with a radius of 0 is counted wherever its
axis passes over an A-scan.

**A displaced scan.** With ``shifts``, the shift (sx, sy) of every A-scan in whole fine
pixels, an A-scan reads the sample lines and the fine pixels that lie sx fine pixels
towards greater x and sy towards smaller y of its own: the voxels are then what one
volume of a scan that moved read. Shifts of 0 are no shifts.

**What is no number.** Text is no number, also where it spells one: a pitch, a diameter,
a top or a depth step that is given as text is refused by its name, and so are ends or
radii that hold text, truth values or objects, each of which a conversion would take as
numbers. A truth value is no pitch and no whole number either.

**The arithmetic.** Up to the rounding the module adds, subtracts, multiplies, divides
and takes square roots of 64-bit numbers, one operation at a time and in the order
written above, and compares; a square is a product, and no floating-point numbers are
summed over an axis. A processor can round each of these in one way only, so the same
pieces are meant to give the same arrays wherever they are drawn; a digest that the
tests store holds that on every machine that runs them. The module imports numpy alone.
"""

from __future__ import annotations

import operator
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any, NamedTuple

import numpy as np

# Places of the axis of a lumen along each side of the square between sample lines, at
# which :func:`lines_inside` counts.
PLACES = 256
# How many sample lines a lumen may be wide for :func:`lines_inside` to count the lines
# inside it: as many as the widest lumen that the instrument reads is on lines 1.25 um
# apart, below which eight lines to an A-scan do not go. The count takes memory and time
# with the square of that number. Whoever is to count the lines of a lumen on a pitch
# asks this number first whether the count can be made.
MOST_LINES_ACROSS = 320
# The widest lumen of which :func:`lines_inside` counts the lines, um, which is the
# widest that the instrument reads.
_WIDEST_LUMEN_UM = 400.0

# Sample lines are at most this far apart, um; their number along a side of an A-scan
# is one of these, and each has its whole steps of depth to a um.
_LINES_APART_UM = 2.5
_STEPS_PER_UM = {4: 256, 8: 64}
# Fine pixels to an A-scan in each axis: the unit of a shift and of the centre line.
_FINE_PER_A_SCAN = 4
# The kinds and the beds of the exchange format.
_KINDS = (1, 2, 3)
_BEDS = (0, 1, 2, 3, 4)
# A piece whose axis is nearer to the beam than this (the squared sine of the angle), or
# nearer to the plane (the cosine), is taken to be along it.
_ALONG = 1e-12
# No place and no radius may be further than this from zero, um.
_FARTHEST_UM = 1e9
# The largest row of a segment table and the largest shift of an A-scan, fine pixels.
_MOST_ROW = (1 << 31) - 1
_MOST_SHIFT = 127
# The most units that a voxel may have, and the most steps of a depth axis.
_MOST_UNITS = (1 << 16) - 1
_MOST_STEPS = 1 << 31
# Pairs of a piece and a sample line, and places of crossings, worked on at a time.
_PAIRS = 1 << 18
_CROSSINGS = 1 << 19


class Tubes(NamedTuple):
    """The pieces of a network as tubes, an entry of every array for each piece.

    ``ends_um`` holds the two ends of the axis, of the shape (pieces, 2, 3): for each end
    x, y and depth, um, in the places of a :class:`Plane`. ``radius_um`` is the lumen
    radius, ``kind`` 1 for an artery, 2 for a vein and 3 for a capillary, ``bed`` 0 to 3
    or 4 for a vessel between beds, and ``row`` the row of the piece in its segment
    table: a whole number from 0 that no two pieces share.
    """

    ends_um: np.ndarray
    radius_um: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    row: np.ndarray


@dataclass(frozen=True)
class Plane:
    """The A-scans that tubes are drawn on: ``rows`` x ``columns`` of them, ``pitch_um``
    apart, each with ``lines`` x ``lines`` sample lines (:func:`lines_per_a_scan`)."""

    rows: int
    columns: int
    pitch_um: float
    lines: int

    @property
    def line_um(self) -> float:
        """Distance between two sample lines, um."""
        return self.pitch_um / self.lines

    @property
    def steps_per_um(self) -> int:
        """Whole steps of depth to a um: the unit in which a chord is counted."""
        if isinstance(self.lines, bool) or self.lines not in _STEPS_PER_UM:
            raise ValueError(
                f"lines of plane must be one of {list(_STEPS_PER_UM)}, not {self.lines!r}"
            )
        return _STEPS_PER_UM[self.lines]


class _Lumens(NamedTuple):
    """What the chords of the pieces with a lumen are computed of, an entry for each.

    ``piece`` is the number of the piece in the tubes. ``flat`` and ``slope`` hold 1
    where a piece is not ``tilted`` or not ``steep``, so that nothing is divided by 0.
    The four last arrays are the first and the last sample line, along x and along y,
    that can lie inside the lumen, as 64-bit numbers before they are cut to a plane.
    """

    piece: np.ndarray
    ax: np.ndarray
    ay: np.ndarray
    az: np.ndarray
    bx: np.ndarray
    by: np.ndarray
    bz: np.ndarray
    rr: np.ndarray
    long: np.ndarray
    ux: np.ndarray
    uy: np.ndarray
    uz: np.ndarray
    flat: np.ndarray
    tilted: np.ndarray
    slope: np.ndarray
    steep: np.ndarray
    first_column: np.ndarray
    last_column: np.ndarray
    first_row: np.ndarray
    last_row: np.ndarray


class _Axes(NamedTuple):
    """The axes of the pieces that are drawn, an entry for each.

    ``a`` and ``b`` are the two ends, (pieces, 3), in fine pixels along x and along y
    and in depth cells from the top of the grid. ``first`` and ``faces`` say, for each
    of the three axes, the first face that the axis crosses and how many it crosses
    among those that can matter; ``low`` and ``high`` the first and the last fine pixel
    along x and along y that it can pass.
    """

    piece: np.ndarray
    a: np.ndarray
    b: np.ndarray
    first: np.ndarray
    faces: np.ndarray
    low: np.ndarray
    high: np.ndarray


class _Reading(NamedTuple):
    """Which A-scans of some rows read which fine pixels.

    The fine pixels are those of a window: ``rows`` x ``columns`` of them from the fine
    row ``row_low`` and the fine column ``col_low``. Fine pixel n of the window, counted
    along its rows, is read by the A-scans ``a_scan[offsets[n] : offsets[n + 1]]``,
    each given as its number in the plane counted along the rows.
    """

    row_low: int
    col_low: int
    rows: int
    columns: int
    offsets: np.ndarray
    a_scan: np.ndarray


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
def _whole(value: Any, name: str, least: int | None = None) -> int:
    """``value`` as an int, if it is a whole number and not below ``least``."""
    try:
        if isinstance(value, (bool, np.bool_)):
            raise TypeError
        number = operator.index(value)
    except TypeError:
        raise ValueError(f"{name} must be a whole number, not {value!r}") from None
    if least is not None and number < least:
        raise ValueError(f"{name} must be at least {least}, not {number}")
    return number


def _is_text(value: Any) -> bool:
    """Whether a value is text or bytes, as Python has them or as one value of numpy.
    Text is no number, also where it spells one: a conversion would take it as one."""
    if isinstance(value, np.ndarray):
        return value.dtype.kind in "SU"
    return isinstance(value, (str, bytes, bytearray))


def _positive(value: Any, name: str) -> float:
    """``value`` as a float, if it is a finite number above 0. Text is none, also
    where it spells one, and neither is a truth value."""
    try:
        if _is_text(value):
            raise TypeError
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number, not {value!r}") from None
    if isinstance(value, (bool, np.bool_)) or not 0.0 < number <= _FARTHEST_UM:
        raise ValueError(f"{name} must be above 0 and finite, not {value!r}")
    return number


def _numbers(values: Any, name: str, shape: tuple[int, ...]) -> np.ndarray:
    """``values`` as 64-bit numbers of the given shape, if they are numbers: whole
    numbers or numbers with a fraction. Text is none, also where it spells numbers, and
    neither are truth values or objects, which a conversion would take as numbers."""
    try:
        given = np.asarray(values)
        if given.dtype.kind not in "fiu":
            raise TypeError
        array = np.asarray(given, dtype=np.float64)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must hold numbers: text, also text that spells numbers, truth "
            "values and objects are none"
        ) from None
    if array.shape != shape:
        raise ValueError(f"{name} must have the shape {shape}, not {array.shape}")
    return array


def _whole_numbers(values: Any, name: str, pieces: int) -> np.ndarray:
    """``values`` as an array of whole numbers of the kind that was given, one for
    every piece."""
    array = np.asarray(values)
    if array.shape != (pieces,) or array.dtype.kind not in "iu":
        raise ValueError(f"{name} must hold a whole number for each of the {pieces} pieces")
    return array


def _refuse_first(
    wrong: np.ndarray, row: np.ndarray, name: str, values: np.ndarray, why: str
) -> None:
    """Raise for the first of the pieces that are ``wrong``, if there is one: the piece
    with the smallest row among them, wherever it stands in the arrays. The message has
    the entry, the row, the value, why it cannot be and the place in the arrays."""
    places = np.flatnonzero(wrong)
    if len(places):
        piece = int(places[np.argsort(row[places])[0]])
        raise ValueError(
            f"{name} of row {int(row[piece])} is {values[piece].tolist()}: {why} "
            f"(entry {piece} of the arrays)"
        )


def _check_plane(plane: Any) -> Plane:
    """The plane with its numbers as Python's own, three whole numbers and a 64-bit
    pitch, if tubes can be drawn on it."""
    if not isinstance(plane, Plane):
        raise ValueError(f"plane must be a Plane, not {type(plane).__name__}")
    rows = _whole(plane.rows, "rows of plane", 1)
    columns = _whole(plane.columns, "columns of plane", 1)
    pitch = _positive(plane.pitch_um, "pitch_um")
    lines = lines_per_a_scan(pitch)
    if _whole(plane.lines, "lines of plane") != lines:
        raise ValueError(
            f"lines of plane must be {lines} for a pitch of {pitch:g} um, "
            f"not {plane.lines!r}: the smallest multiple of 4 that leaves the sample "
            f"lines at most {_LINES_APART_UM:g} um apart"
        )
    return Plane(rows, columns, pitch, lines)


def _checked(
    tubes: Any, plane: Any
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The arrays of tubes that can be drawn on the plane: ends and radius as 64-bit
    numbers, kind, bed and row as 64-bit whole numbers. The rows are held first,
    because every other entry that cannot be is named by its row."""
    _check_plane(plane)
    try:
        ends_um, radius_um, kind, bed, row = tubes
        pieces = len(radius_um)
    except (TypeError, ValueError):
        raise ValueError(
            "tubes must be a Tubes: ends_um, radius_um, kind, bed and row, each with an "
            "entry for every piece"
        ) from None
    row = _whole_numbers(row, "row", pieces)
    outside = np.flatnonzero((row < 0) | (row > _MOST_ROW))
    if len(outside):
        piece = int(outside[0])
        raise ValueError(
            f"row of entry {piece} of the arrays is {int(row[piece])}: a row lies in 0 "
            f"to {_MOST_ROW}"
        )
    row = row.astype(np.int64)
    in_order = np.sort(row)
    twice = np.flatnonzero(in_order[1:] == in_order[:-1])
    if len(twice):
        raise ValueError(f"row {int(in_order[twice[0]])} stands for more than one piece")
    ends = _numbers(ends_um, "ends_um", (pieces, 2, 3))
    radius = _numbers(radius_um, "radius_um", (pieces,))
    kind = _whole_numbers(kind, "kind", pieces)
    bed = _whole_numbers(bed, "bed", pieces)
    finite = f"it must be finite and within {_FARTHEST_UM:g} um of zero"
    far = ~(np.abs(ends) <= _FARTHEST_UM)
    _refuse_first(far.any(axis=(1, 2)), row, "ends_um", ends, finite)
    _refuse_first(~(np.abs(radius) <= _FARTHEST_UM), row, "radius_um", radius, finite)
    _refuse_first(radius < 0.0, row, "radius_um", radius, "a lumen radius is not below 0")
    no_kind = (kind < _KINDS[0]) | (kind > _KINDS[-1])
    _refuse_first(no_kind, row, "kind", kind, f"a kind is one of {list(_KINDS)}")
    no_bed = (bed < _BEDS[0]) | (bed > _BEDS[-1])
    _refuse_first(no_bed, row, "bed", bed, f"a bed is one of {list(_BEDS)}")
    return ends, radius, kind.astype(np.int64), bed.astype(np.int64), row


def _steps(value: Any, name: str, steps_per_um: int) -> int:
    """A depth in um as whole steps, if it is a whole number of them. Text is no
    number, also where it spells one."""
    try:
        if _is_text(value):
            raise TypeError
        steps = float(value) * steps_per_um
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number, not {value!r}") from None
    unusable = isinstance(value, (bool, np.bool_)) or not abs(steps) <= _MOST_STEPS
    if unusable or steps != np.floor(steps):
        raise ValueError(
            f"{name} must be a whole number of steps of 1/{steps_per_um} um, not {value!r}"
        )
    return int(steps)


def _chosen(use: Any, pieces: int) -> np.ndarray:
    """Which pieces are drawn: all, or those of ``use``."""
    if use is None:
        return np.ones(pieces, dtype=np.bool_)
    chosen = np.asarray(use)
    if chosen.shape != (pieces,) or chosen.dtype != np.bool_:
        raise ValueError(f"use must hold a truth value for each of the {pieces} pieces")
    return chosen


def _moved(shifts: Any, plane: Plane) -> np.ndarray | None:
    """The shifts of the A-scans as 64-bit whole numbers, or None without shifts."""
    if shifts is None:
        return None
    given = np.asarray(shifts)
    shape = (plane.rows, plane.columns, 2)
    if given.shape != shape or given.dtype.kind not in "iu":
        raise ValueError(
            "shifts must hold whole fine pixels along x and along y for every A-scan, "
            f"with the shape {shape}; got {given.dtype} with the shape {given.shape}"
        )
    far = (given < -_MOST_SHIFT) | (given > _MOST_SHIFT)
    if far.any():
        row, column, axis = (int(n) for n in np.argwhere(far)[0])
        raise ValueError(
            f"shifts of the A-scan in row {row} and column {column} are "
            f"{given[row, column].tolist()}: a shift is at most {_MOST_SHIFT} fine pixels"
        )
    return given.astype(np.int64)


# ----------------------------------------------------------------------------
# sample lines
# ----------------------------------------------------------------------------
def lines_per_a_scan(pitch_um: float) -> int:
    """The sample lines along one side of an A-scan for A-scans ``pitch_um`` apart: the
    smallest multiple of 4 for which the lines are at most 2.5 um apart, 4 up to a
    pitch of 10 um and 8 up to 20 um. ``ValueError`` for a wider pitch, and for what
    is no number above 0: text is none, also where it spells one."""
    pitch = _positive(pitch_um, "pitch_um")
    for lines in _STEPS_PER_UM:
        if pitch / lines <= _LINES_APART_UM:
            return lines
    widest = max(_STEPS_PER_UM) * _LINES_APART_UM
    # in six digits where they say the pitch, and in all its digits where they do not
    said = f"{pitch:g}"
    if float(said) != pitch:
        said = repr(pitch)
    raise ValueError(
        f"A pitch of {said} um is above {widest:g} um: with {max(_STEPS_PER_UM)} sample "
        f"lines along a side of an A-scan the lines are more than {_LINES_APART_UM:g} um "
        "apart"
    )


def lines_inside(diameter_um: float, pitch_um: float) -> tuple[int, int]:
    """The least and the greatest number of sample lines inside a lumen of
    ``diameter_um`` that runs along the beam, on A-scans ``pitch_um`` apart.

    A tube along the beam is counted by whole sample lines: its lumen in the voxels is
    the number of lines inside it times the square of their distance, whatever its
    area is. How many lines are inside depends on where its axis stands between them.
    The count is taken at ``PLACES`` x ``PLACES`` places of the axis, the centres of
    that many equal squares of the square that the lines about one line leave to it,
    with the lines of :func:`lines_per_a_scan`; a line at exactly the radius is inside.
    The two numbers are the least and the greatest of those places, and no bounds: a
    place between them can have a line fewer or a line more.

    The count takes memory and time with the square of the lines across the lumen, so
    ``ValueError`` names, before an array is made, a diameter above 400 um, the widest
    lumen that the instrument reads, a pitch whose sample lines are no distance above
    0 apart, and a lumen that is more than ``MOST_LINES_ACROSS`` = 320 of its sample
    lines wide (``diameter_um`` over the distance of the lines is above that number):
    as many as a lumen of 400 um is on lines 1.25 um apart, below which eight lines to
    an A-scan do not go. A diameter or a pitch that is given as text is refused by its
    name, also where the text spells a number.
    """
    pitch = _positive(pitch_um, "pitch_um")
    apart = pitch / lines_per_a_scan(pitch)
    diameter = _positive(diameter_um, "diameter_um")
    if diameter > _WIDEST_LUMEN_UM:
        raise ValueError(
            f"diameter_um must be at most {_WIDEST_LUMEN_UM:g} um, the widest lumen that "
            f"the instrument reads, not {diameter_um!r}: the count of the sample lines "
            "inside a lumen takes memory and time with the square of its diameter"
        )
    if not apart > 0.0:
        raise ValueError(
            f"pitch_um must leave the sample lines a distance above 0 apart, not {pitch_um!r}"
        )
    if diameter / apart > MOST_LINES_ACROSS:
        raise ValueError(
            f"pitch_um of {pitch_um!r} leaves the sample lines {apart!r} um apart, and a "
            f"diameter_um of {diameter_um!r} is more than {MOST_LINES_ACROSS} of them wide: "
            "the count of the sample lines inside a lumen takes memory and time with the "
            "square of that number"
        )
    radius = diameter / 2.0
    rr = radius * radius
    reach = int(np.ceil(radius / apart)) + 1
    line = (np.arange(-reach, reach + 1) + 0.5) * apart
    place = (np.arange(PLACES) + 0.5) * (apart / PLACES)
    wx = line[None, :] - place[:, None]
    least, most = len(line) * len(line), 0
    with np.errstate(under="ignore"):
        across = wx * wx
        for y in place.tolist():
            wy = line - y
            inside = rr - (across[:, :, None] + (wy * wy)[None, None, :]) >= 0.0
            counts = inside.sum(axis=(1, 2))
            least, most = min(least, int(counts.min())), max(most, int(counts.max()))
    return least, most


# ----------------------------------------------------------------------------
# chords: the lumen of one piece on one sample line
# ----------------------------------------------------------------------------
def _lumens(
    ends: np.ndarray, radius: np.ndarray, drawn: np.ndarray, line_um: float
) -> _Lumens:
    """The pieces that are drawn and have a lumen, as the chords are computed of them."""
    piece = np.flatnonzero(drawn & (radius > 0.0))
    ax, ay, az = (ends[piece, 0, axis] for axis in range(3))
    bx, by, bz = (ends[piece, 1, axis] for axis in range(3))
    r = radius[piece]
    with np.errstate(under="ignore"):
        dx, dy, dz = bx - ax, by - ay, bz - az
        long = np.sqrt((dx * dx + dy * dy) + dz * dz)
        has_length = long > 0.0
        divisor = np.where(has_length, long, 1.0)
        ux, uy, uz = (np.where(has_length, d / divisor, 0.0) for d in (dx, dy, dz))
        flat = ux * ux + uy * uy
        rr = r * r
    tilted = has_length & (flat > _ALONG)
    steep = np.abs(uz) > _ALONG
    return _Lumens(
        piece=piece,
        ax=ax,
        ay=ay,
        az=az,
        bx=bx,
        by=by,
        bz=bz,
        rr=rr,
        long=long,
        ux=ux,
        uy=uy,
        uz=uz,
        flat=np.where(tilted, flat, 1.0),
        tilted=tilted,
        slope=np.where(steep, uz, 1.0),
        steep=steep,
        first_column=np.ceil((np.minimum(ax, bx) - r) / line_um - 0.5),
        last_column=np.floor((np.maximum(ax, bx) + r) / line_um - 0.5),
        first_row=np.ceil((np.minimum(ay, by) - r) / line_um - 0.5),
        last_row=np.floor((np.maximum(ay, by) + r) / line_um - 0.5),
    )


def _chord(
    lumens: _Lumens, of: np.ndarray, qx: np.ndarray, qy: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Top and bottom, um, of the lumen of the pieces ``of`` on the sample lines at
    (``qx``, ``qy``), one line for each: the closed form at the head of the module,
    operation by operation. A line that misses its piece has a top that does not lie
    above its bottom."""
    az, bz, rr = lumens.az[of], lumens.bz[of], lumens.rr[of]
    with np.errstate(under="ignore"):
        wx, wy = qx - lumens.ax[of], qy - lumens.ay[of]
        ww = wx * wx + wy * wy
        s = rr - ww
        inside = s >= 0.0
        half = np.sqrt(np.where(inside, s, 0.0))
        lo = np.where(inside, az - half, np.inf)
        hi = np.where(inside, az + half, -np.inf)

        vx, vy = qx - lumens.bx[of], qy - lumens.by[of]
        s = rr - (vx * vx + vy * vy)
        inside = s >= 0.0
        half = np.sqrt(np.where(inside, s, 0.0))
        lo = np.where(inside, np.minimum(lo, bz - half), lo)
        hi = np.where(inside, np.maximum(hi, bz + half), hi)

        f, uz, long = lumens.flat[of], lumens.uz[of], lumens.long[of]
        c = wx * lumens.ux[of] + wy * lumens.uy[of]
        d = f * rr - (f * ww - c * c)
        inside = lumens.tilted[of] & (d >= 0.0)
        root = np.sqrt(np.where(inside, d, 0.0))
        enter, leave = (c * uz - root) / f, (c * uz + root) / f
        steep, slope = lumens.steep[of], lumens.slope[of]
        p, q = (0.0 - c) / slope, (long - c) / slope
        between = (c >= 0.0) & (c <= long)
        top = np.where(steep, np.minimum(p, q), np.where(between, -np.inf, np.inf))
        bottom = np.where(steep, np.maximum(p, q), np.where(between, np.inf, -np.inf))
        enter, leave = np.maximum(enter, top), np.minimum(leave, bottom)
        inside &= leave > enter
        lo = np.where(inside, np.minimum(lo, az + enter), lo)
        hi = np.where(inside, np.maximum(hi, az + leave), hi)
    return lo, hi


def _chords(
    lumens: _Lumens, line_um: float, rows: tuple[int, int], columns: tuple[int, int]
) -> Iterator[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """Every chord of the pieces on the sample lines of the rows ``rows`` and the
    columns ``columns`` (first, and first beyond the last), a batch at a time: the
    number of the piece in the tubes, the row and the column of the line, and top and
    bottom of the chord, um. The lines that are asked of a piece are those of the box
    round its lumen."""
    col0 = np.maximum(lumens.first_column, columns[0])
    col1 = np.minimum(lumens.last_column, columns[1] - 1)
    row0 = np.maximum(lumens.first_row, rows[0])
    row1 = np.minimum(lumens.last_row, rows[1] - 1)
    some = np.flatnonzero((col1 >= col0) & (row1 >= row0))
    wide = (col1[some] - col0[some]).astype(np.int64) + 1
    high = (row1[some] - row0[some]).astype(np.int64) + 1
    col0, row0 = col0[some].astype(np.int64), row0[some].astype(np.int64)
    boxes = wide * high
    ends = np.cumsum(boxes)
    begin = 0
    while begin < len(some):
        done = int(ends[begin - 1]) if begin else 0
        stop = max(begin + 1, int(np.searchsorted(ends, done + _PAIRS, side="right")))
        pairs = boxes[begin:stop]
        box = begin + np.repeat(np.arange(stop - begin), pairs)
        within = np.arange(int(pairs.sum())) - np.repeat(np.cumsum(pairs) - pairs, pairs)
        column = col0[box] + within % wide[box]
        row = row0[box] + within // wide[box]
        of = some[box]
        lo, hi = _chord(lumens, of, (column + 0.5) * line_um, (row + 0.5) * line_um)
        keep = hi > lo
        yield lumens.piece[of[keep]], row[keep], column[keep], lo[keep], hi[keep]
        begin = stop


# ----------------------------------------------------------------------------
# which A-scan reads what
# ----------------------------------------------------------------------------
def _fine_pixels(
    plane: Plane, moved: np.ndarray | None, first: int, stop: int
) -> tuple[np.ndarray, np.ndarray]:
    """The first fine row and the first fine column that every A-scan of the rows
    ``first`` up to ``stop`` reads, (rows, columns) each: its own, or with the shift
    (sx, sy) of an A-scan those sx towards greater x and sy towards smaller y."""
    f = _FINE_PER_A_SCAN
    shape = (stop - first, plane.columns)
    fine_row = np.broadcast_to(f * np.arange(first, stop, dtype=np.int64)[:, None], shape)
    fine_column = np.broadcast_to(f * np.arange(plane.columns, dtype=np.int64), shape)
    if moved is None:
        return fine_row, fine_column
    return fine_row - moved[first:stop, :, 1], fine_column + moved[first:stop, :, 0]


def _reading(plane: Plane, moved: np.ndarray | None, first: int, stop: int) -> _Reading:
    """Which fine pixels the A-scans of the rows ``first`` up to ``stop`` read."""
    f = _FINE_PER_A_SCAN
    fine_row, fine_column = _fine_pixels(plane, moved, first, stop)
    row_low, col_low = int(fine_row.min()), int(fine_column.min())
    rows = int(fine_row.max()) + f - row_low
    columns = int(fine_column.max()) + f - col_low
    within = np.arange(f, dtype=np.int64)
    key = ((fine_row - row_low)[:, :, None, None] + within[:, None]) * columns + (
        (fine_column - col_low)[:, :, None, None] + within
    )
    a_scan = np.arange(first * plane.columns, stop * plane.columns, dtype=np.int64)
    key, a_scan = key.reshape(-1), np.repeat(a_scan, f * f)
    order = np.argsort(key, kind="stable")
    offsets = np.searchsorted(key[order], np.arange(rows * columns + 1))
    return _Reading(row_low, col_low, rows, columns, offsets, a_scan[order])


def _read(reading: _Reading, fine: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For things on the fine pixels ``fine`` of a window, each A-scan that reads one:
    the number of the thing, and the A-scan."""
    first = reading.offsets[fine]
    readers = reading.offsets[fine + 1] - first
    of = np.repeat(np.arange(len(fine)), readers)
    nth = np.arange(len(of)) - np.repeat(np.cumsum(readers) - readers, readers)
    return of, reading.a_scan[first[of] + nth]


def _cells(lo: np.ndarray, hi: np.ndarray, step: int) -> tuple[np.ndarray, np.ndarray]:
    """The depth cells in which every stretch from ``lo`` to ``hi`` has a step (whole
    steps from the top of the grid, ``hi`` above ``lo``): the number of the stretch,
    and the cell."""
    first = lo // step
    cells = (hi - 1) // step - first + 1
    of = np.repeat(np.arange(len(lo)), cells)
    nth = np.arange(len(of)) - np.repeat(np.cumsum(cells) - cells, cells)
    return of, first[of] + nth


# ----------------------------------------------------------------------------
# laying a band of rows on the voxels
# ----------------------------------------------------------------------------
def _lay_lumens(
    lumens: _Lumens,
    plane: Plane,
    reading: _Reading,
    depths: tuple[int, int, int],
    standing: np.ndarray,
    bits: np.ndarray,
    met: np.ndarray,
    made: tuple[np.ndarray, np.ndarray | None, np.ndarray | None],
) -> None:
    """Draw the chords on the sample lines of a window and lay them on the voxels of the
    A-scans that read them: the units of their union into ``lumen``, the best standing
    of a piece with a step in a voxel into ``best`` and the bits of all such pieces
    into ``named`` (the three arrays of ``made``; the two last are None where the lumen
    alone is drawn, and then no piece is laid on a voxel). ``depths`` are the top of
    the grid, the height of a cell and the number of cells, in whole steps; ``met`` is
    set for every piece with a chord on a line that is read."""
    top, step, count = depths
    lumen = made[0].reshape(-1)
    best, named = (None if array is None else array.reshape(-1) for array in made[1:])
    area = plane.rows * plane.columns
    per_fine = plane.lines // _FINE_PER_A_SCAN
    rows = (reading.row_low * per_fine, (reading.row_low + reading.rows) * per_fine)
    columns = (reading.col_low * per_fine, (reading.col_low + reading.columns) * per_fine)
    across = reading.columns * per_fine
    span = count * step + 1
    if reading.rows * per_fine * across * span >= 1 << 62:
        raise ValueError(
            "band holds more sample lines than can be drawn at a time on a depth axis "
            f"of {count * step} steps: draw fewer rows at a time"
        )
    scale, bottom = float(plane.steps_per_um), top + count * step
    keys, bottoms = [], []
    for piece, row, column, lo_um, hi_um in _chords(lumens, plane.line_um, rows, columns):
        lo, hi = np.floor(lo_um * scale + 0.5), np.floor(hi_um * scale + 0.5)
        row, column = row - rows[0], column - columns[0]
        fine = (row // per_fine) * reading.columns + column // per_fine
        read = (hi > lo) & (reading.offsets[fine + 1] > reading.offsets[fine])
        met[piece[read]] = True
        lo, hi = np.maximum(lo, top), np.minimum(hi, bottom)
        held = np.flatnonzero(read & (hi > lo))
        lo, hi = lo[held].astype(np.int64) - top, hi[held].astype(np.int64) - top
        if best is not None and named is not None:
            reader, a_scan = _read(reading, fine[held])
            of, cell = _cells(lo[reader], hi[reader], step)
            voxel = cell * area + a_scan[of]
            holder = piece[held][reader][of]
            np.maximum.at(best, voxel, standing[holder])
            np.bitwise_or.at(named, voxel, bits[holder])
        keys.append((row[held] * across + column[held]) * span + lo)
        bottoms.append(hi)
    if not keys:
        return
    key, hi = np.concatenate(keys), np.concatenate(bottoms)
    if not len(key):
        return
    order = np.argsort(key)
    key, hi = key[order], hi[order]
    line = key // span
    lo = key - line * span
    reach = np.maximum.accumulate(line * span + hi) - line * span
    begins = np.r_[True, (line[1:] != line[:-1]) | (lo[1:] > reach[:-1])]
    start = np.flatnonzero(begins)
    line, lo, hi = line[start], lo[start], reach[np.r_[start[1:], len(key)] - 1]
    fine = (line // across // per_fine) * reading.columns + (line % across) // per_fine
    reader, a_scan = _read(reading, fine)
    of, cell = _cells(lo[reader], hi[reader], step)
    lo, hi = lo[reader][of], hi[reader][of]
    steps = np.minimum(hi, (cell + 1) * step) - np.maximum(lo, cell * step)
    np.add.at(lumen, cell * area + a_scan[of], steps.astype(np.uint16))


def _axes(
    ends: np.ndarray,
    drawn: np.ndarray,
    plane: Plane,
    top_um: float,
    step_um: float,
    least: np.ndarray,
    most: np.ndarray,
) -> _Axes:
    """The axes of the pieces that are drawn, in fine pixels and depth cells. Of the
    faces that an axis crosses only those from ``least`` to ``most`` are kept, for x,
    y and depth: one beyond every fine pixel that an A-scan reads and every cell of
    the grid, so that what is marked there does not depend on what is left out."""
    piece = np.flatnonzero(drawn)
    fine_um = plane.pitch_um / _FINE_PER_A_SCAN
    a = np.empty((len(piece), 3))
    b = np.empty((len(piece), 3))
    for axis, (origin, size) in enumerate(
        ((0.0, fine_um), (0.0, fine_um), (top_um, step_um))
    ):
        a[:, axis] = (ends[piece, 0, axis] - origin) / size
        b[:, axis] = (ends[piece, 1, axis] - origin) / size
    low, high = np.minimum(a, b), np.maximum(a, b)
    first = np.maximum(np.floor(low) + 1.0, least)
    beyond = np.minimum(np.ceil(high), most + 1.0)
    return _Axes(
        piece=piece,
        a=a,
        b=b,
        first=first.astype(np.int64),
        faces=np.maximum(beyond - first, 0.0).astype(np.int64),
        low=np.floor(low[:, :2]),
        high=np.floor(high[:, :2]),
    )


def _lay_axes(
    axes: _Axes,
    plane: Plane,
    reading: _Reading,
    count: int,
    standing: np.ndarray,
    over: np.ndarray,
    on_axis: np.ndarray | None,
) -> None:
    """Mark the voxels that the axes pass, for the A-scans that read the fine pixels of
    a window: the best standing of a piece whose axis passes a voxel into ``on_axis``
    (None where the lumen alone is drawn, and then no voxel is marked). ``over`` is set
    for every piece whose axis passes a fine pixel that is read."""
    marked = None if on_axis is None else on_axis.reshape(-1)
    area = plane.rows * plane.columns
    row_high, col_high = reading.row_low + reading.rows, reading.col_low + reading.columns
    near = np.flatnonzero(
        (axes.high[:, 1] + 1.0 >= reading.row_low)
        & (axes.low[:, 1] - 1.0 < row_high)
        & (axes.high[:, 0] + 1.0 >= reading.col_low)
        & (axes.low[:, 0] - 1.0 < col_high)
    )
    crossings = axes.faces[near, 0] + axes.faces[near, 1] + axes.faces[near, 2]
    fewest_first = np.argsort(crossings, kind="stable")
    near, crossings = near[fewest_first], crossings[fewest_first]
    begin = 0
    while begin < len(near):
        # as many pieces as, each with a place for every crossing of the last, fit
        places = np.arange(1, len(near) - begin + 1) * (crossings[begin:] + 2)
        stop = begin + max(1, int(np.searchsorted(places, _CROSSINGS, side="right")))
        p = near[begin:stop]
        along = np.ones((len(p), int(crossings[stop - 1]) + 2))
        along[:, 0] = 0.0
        filled = np.ones(len(p), dtype=np.int64)
        for axis in range(3):
            faces = axes.faces[p, axis]
            of = np.repeat(np.arange(len(p)), faces)
            nth = np.arange(len(of)) - np.repeat(np.cumsum(faces) - faces, faces)
            start, end = axes.a[p[of], axis], axes.b[p[of], axis]
            along[of, filled[of] + nth] = (axes.first[p[of], axis] + nth - start) / (
                end - start
            )
            filled += faces
        along.sort(axis=1)
        of, nth = np.nonzero(along[:, 1:] > along[:, :-1])
        middle = 0.5 * (along[of, nth] + along[of, nth + 1])
        of = p[of]
        at = np.floor(axes.a[of] + middle[:, None] * (axes.b[of] - axes.a[of]))
        row, column = at[:, 1] - reading.row_low, at[:, 0] - reading.col_low
        inside = np.flatnonzero(
            (row >= 0.0) & (row < reading.rows) & (column >= 0.0) & (column < reading.columns)
        )
        fine = row[inside].astype(np.int64) * reading.columns + column[inside].astype(
            np.int64
        )
        reader, a_scan = _read(reading, fine)
        mark = inside[reader]
        piece = axes.piece[of[mark]]
        over[piece] = True
        if marked is not None:
            cell = at[mark, 2]
            held = np.flatnonzero((cell >= 0.0) & (cell < count))
            voxel = cell[held].astype(np.int64) * area + a_scan[held]
            np.maximum.at(marked, voxel, standing[piece[held]])
        begin = stop


def _standing(radius: np.ndarray, row: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Who has a voxel that several pieces claim: the standing of every piece, a number
    from 0 that is larger for a larger radius and, among equal radii, for the smaller
    row; and the pieces in the order of their standing."""
    by_standing = np.lexsort((-row, radius))
    standing = np.empty(len(radius), dtype=np.int32)
    standing[by_standing] = np.arange(len(radius), dtype=np.int32)
    return standing, by_standing


# ----------------------------------------------------------------------------
# the door
# ----------------------------------------------------------------------------
def check_tubes(tubes: Tubes, plane: Plane) -> None:
    """Refuse tubes that cannot be drawn on a plane, with a ``ValueError`` that names
    the entry and the first row that has it: of the pieces with such an entry the one
    with the smallest row, and where it stands in the arrays. Refused are an array of
    another shape, a row below 0, above 2^31 - 1 or of two pieces (a row that cannot
    be is named by its place in the arrays), an end or a radius that is not finite or
    lies beyond 10^9 um, a radius below 0, a kind or a bed that the exchange format
    does not have; and of the plane a pitch above 20 um, rows, columns or a pitch that
    are not above 0, rows, columns or lines that are no whole numbers, and lines that
    are not those of :func:`lines_per_a_scan` for its pitch. Text is no number, also
    where it spells one: ends or radii that hold text, truth values or objects are
    refused by name, and so is a pitch that is given as text."""
    _checked(tubes, plane)


def shares(
    tubes: Tubes,
    plane: Plane,
    top_um: float,
    step_um: float,
    count: int,
    use: np.ndarray | None = None,
    shifts: np.ndarray | None = None,
    band: int = 16,
) -> dict[str, np.ndarray]:
    """The tubes on the voxels of a plane and of ``count`` depth cells of ``step_um``,
    the first of which begins ``top_um`` below the inner limiting membrane.

    Top and step are whole numbers of steps (5 um is 1,280 steps of 1/256 um with 4
    lines and 320 of 1/64 um with 8; 12.5 um is 3,200 and 800), and a voxel may have at
    most 65,535 units. ``use`` holds a truth value for every piece and says which are
    drawn (none given: all). ``shifts`` holds, for every A-scan, the shift along x and
    along y in whole fine pixels with which one volume of a scan read it, with the
    shape (rows, columns, 2). ``band`` is the number of rows of A-scans that are drawn
    at a time: it bounds the memory and changes no value.

    Returns arrays of the shape (count, rows, columns) but for the last:

    ``lumen`` (uint16)
        whole units of lumen in the voxel, of ``lines`` x ``lines`` x the steps of a
        cell.
    ``piece`` (int32)
        the row of the widest piece with a chord of at least one step in the voxel,
        among equal radii the smallest row; -1 for none.
    ``centreline`` (int32)
        the row of the widest piece whose axis passes through the voxel, among equal
        radii the smallest row; -1 for none. A piece with a radius of 0 has an axis.
    ``kinds`` (uint8)
        a bit for every kind with a chord of at least one step in the voxel: 1 artery,
        2 vein, 4 capillary.
    ``beds`` (uint8)
        a bit for every bed with such a chord: 1 << bed.
    ``pieces_without_a_line`` (int64, one number)
        the pieces that are drawn whose axis passes over an A-scan of the plane, as
        the A-scans read, and whose lumen no sample line meets: at any depth, also
        above and below the cells, and a piece with a radius of 0 among them.

    What cannot be drawn is refused with a ``ValueError`` that names it
    (:func:`check_tubes`), before anything is drawn; a top or a depth step that is
    given as text is among it, also where the text spells a number.
    """
    return _drawing(tubes, plane, top_um, step_um, count, use, shifts, band, False)


def _lumen_alone(
    tubes: Tubes,
    plane: Plane,
    top_um: float,
    step_um: float,
    count: int,
    use: np.ndarray | None = None,
    shifts: np.ndarray | None = None,
    band: int = 16,
) -> tuple[np.ndarray, int]:
    """``lumen`` and ``pieces_without_a_line`` of :func:`shares` for the same arguments,
    and nothing else: the array, and the count as a whole number.

    Both are computed as :func:`shares` computes them, on the same grid and by the same
    operations in the same order. Not made are the arrays that say which piece has a
    voxel, which axis passes through it and which kinds and beds have lumen in it, and
    no chord is laid on the voxels for them: a drawing then lays 2 bytes on a voxel
    where :func:`shares` lays 13. It is for whoever draws pieces to count their lumen,
    as the numbers of a scene do for every kind and every bed. What :func:`shares`
    refuses is refused.
    """
    made = _drawing(tubes, plane, top_um, step_um, count, use, shifts, band, True)
    return made["lumen"], int(made["pieces_without_a_line"][0])


def _drawing(
    tubes: Tubes,
    plane: Plane,
    top_um: float,
    step_um: float,
    count: int,
    use: np.ndarray | None,
    shifts: np.ndarray | None,
    band: int,
    lumen_alone: bool,
) -> dict[str, np.ndarray]:
    """What :func:`shares` returns for these arguments, or with ``lumen_alone`` its
    ``lumen`` and its ``pieces_without_a_line`` and no other array over the voxels."""
    plane = _check_plane(plane)
    ends, radius, kind, bed, row = _checked(tubes, plane)
    pieces = len(radius)
    top = _steps(top_um, "top_um", plane.steps_per_um)
    step = _steps(step_um, "step_um", plane.steps_per_um)
    count, band = _whole(count, "count", 1), _whole(band, "band", 1)
    units = plane.lines * plane.lines * step
    if step < 1 or units > _MOST_UNITS or count * step > _MOST_STEPS:
        raise ValueError(
            f"step_um is {step_um!r} for {count} cells: a cell must have at least one "
            f"step of 1/{plane.steps_per_um} um and at most {_MOST_UNITS} units "
            f"({plane.lines} x {plane.lines} lines of its steps), and the cells together "
            f"at most {_MOST_STEPS} steps"
        )
    drawn = _chosen(use, pieces)
    moved = _moved(shifts, plane)

    standing, by_standing = _standing(radius, row)
    bits = ((1 << (kind - 1)) | (1 << (bed + len(_KINDS)))).astype(np.uint8)
    lumens = _lumens(ends, radius, drawn, plane.line_um)
    fine_row, fine_column = _fine_pixels(plane, moved, 0, plane.rows)
    f = _FINE_PER_A_SCAN
    least = np.array([float(fine_column.min()) - 1.0, float(fine_row.min()) - 1.0, -1.0])
    most = np.array(
        [float(fine_column.max()) + f + 1.0, float(fine_row.max()) + f + 1.0, count + 1.0]
    )
    axes = _axes(ends, drawn, plane, float(top_um), float(step_um), least, most)

    shape = (count, plane.rows, plane.columns)
    lumen = np.zeros(shape, dtype=np.uint16)
    best = on_axis = named = None
    if not lumen_alone:
        best = np.full(shape, -1, dtype=np.int32)
        on_axis = np.full(shape, -1, dtype=np.int32)
        named = np.zeros(shape, dtype=np.uint8)
    met = np.zeros(pieces, dtype=np.bool_)
    over = np.zeros(pieces, dtype=np.bool_)
    for first in range(0, plane.rows, band):
        reading = _reading(plane, moved, first, min(first + band, plane.rows))
        _lay_lumens(
            lumens,
            plane,
            reading,
            (top, step, count),
            standing,
            bits,
            met,
            (lumen, best, named),
        )
        _lay_axes(axes, plane, reading, count, standing, over, on_axis)

    without_a_line = np.array([int((over & ~met).sum())], dtype=np.int64)
    if best is None or on_axis is None or named is None:
        return {"lumen": lumen, "pieces_without_a_line": without_a_line}
    # from the standing of the piece that has a voxel to its row, a cell at a time
    row_by_standing = row[by_standing].astype(np.int32)
    for holders in (best, on_axis) if pieces else ():
        for cell in holders:
            cell[...] = np.where(cell >= 0, row_by_standing[np.maximum(cell, 0)], -1)
    return {
        "lumen": lumen,
        "piece": best,
        "centreline": on_axis,
        "kinds": named & np.uint8((1 << len(_KINDS)) - 1),
        "beds": named >> np.uint8(len(_KINDS)),
        "pieces_without_a_line": without_a_line,
    }
