"""Vessels on a grid: how much of every pixel is lumen, in which depth cells, and where
the axes of the vessels run.

An instrument reads a retina A-scan by A-scan and, along each, cell by cell in depth.
Before a beam is laid over the vessels they are drawn on a grid that is finer than the
A-scans, once for each depth cell. This module does that drawing, and the drawing of the
lines and strokes that labels are made of. It knows nothing of a device: it is given
straight pieces of vessel in the pixels of a grid and returns arrays on that grid.

    cells = occupancy(start, end, depth_um, radius_um, shape, fine_um, k_top, n_cells)
    cells.cover[k]                       # share of each pixel over lumen in cell k, x 255
    by_kind = coverage(start, end, radius_um, shape, fine_um, group=kind - 1, groups=3)
    axes = lines(start, end, shape, rank=radius_um)          # the piece on each pixel
    diameter = values_of(axes, 2.0 * radius_um)              # um on the lines, 0 elsewhere

**Pieces and pixels.** A vessel is a chain of straight pieces, each with two ends and one
lumen radius. A place is (column, row) in pixels of the grid, as real numbers: pixel
(i, j), in row i and column j, covers the columns from j to j + 1 and the rows from i to
i + 1, and its centre is (j + 0.5, i + 0.5). A piece may lie partly or wholly off the
grid. ``start`` and ``end`` are arrays over the pieces with a column and a row each. The
arguments of a function are checked, and a ``ValueError`` names the one that cannot be
used: an array of another shape, a number that is not finite, a place beyond 10^9
pixels.

**Occupancy** (:func:`occupancy`). The depth is cut into cells of ``DZ_UM`` = 5 um: cell
k holds the depths from 5 k to 5 k + 5 um below the inner limiting membrane, and k may be
negative. For a piece of radius r pixels and a pixel centre q,

    t      place along the piece of the point nearest to q, from 0 at ``start`` to 1
    d      distance from q to that point, pixels
    cover  r - d + 0.5, not below 0 and not above the smaller of 1 and 2 r
    z      depth of the axis at t, um
    h      half height of the lumen under q: sqrt(r_um^2 - (d x pixel size)^2), um

The lumen is a tube round the axis with rounded ends. Its edge is a ramp one pixel wide,
which along a row or a column of the grid is exactly the share of each pixel that the
lumen covers; a lumen narrower than a pixel covers at most its own width. Under q the
lumen reaches from z - h to z + h and lies in the cells floor((z - h) / 5) to
floor((z + h) / 5). In each of them the pixel gets the cover, the cover times the flow
weight of the piece (``moving``), and the looks of the lumen in that cell. A look is one
independent reading of the signal of moving blood: under a pixel a lumen of height 2 h
has 1 + 2 h / 5 of them, shared out over its cells by the height of lumen in each,

    looks  height of lumen in the cell x (1 / 5 + 1 / (2 h)),    1 where h is 0

so that the looks of a lumen add up to the same number wherever it lies in the raster of
cells; a cell never has more than 2. That is the rule "plus_one". ``occupancy`` takes
another, "at_least_one", by which a lumen has one look for every 5 um of its height and
one at the least, the larger of 1 and 2 h / 5:

    looks  height of lumen in the cell x max(1 / 5, 1 / (2 h)),  1 where h is 0

and a cell never has more than 1. Cover and moving cover are the same under both rules.
All three are whole numbers in a byte: the cover and the moving cover times
``COVER_FULL`` = 255, the looks times ``LOOKS_ONE`` = 100. A piece whose radius is
``THINNEST_UM`` = 0.2 um or less is not drawn, and is counted. The
half height is that of a level tube: the slope of a piece moves its lumen in depth and
does not make it taller. A piece without length on the grid is a disc at the depth of
its start; any other piece is the same piece whichever end is called the start.

**Where pieces overlap** in a cell nothing adds: the larger value stands, in each array
by itself, so the order of the pieces does not matter. Two things follow that a reader
of the arrays should know. The outermost fringe of a ramp, where the cover rounds to 0,
still carries the look of its lumen: looks mean something only where there is cover. And
the looks of a vessel depend a little on how it is cut into pieces. The cover does not:
a vessel in pieces has the cover of the vessel in one piece. But near a joint a pixel
also lies under the rounded end of the next piece, a shorter chord of lumen about the
same depth, and a shorter chord has more looks in the cells it fills; the larger number
stands. In pieces of 10 to 12 um the looks under the axis of a capillary of 6.5 um add
up to 2.31 on average where one tube has 2.30, those of a vessel of 60 um to 13.6 where
one tube has 13, and a single cell near a joint can have up to 2.

**How exact the ramp is.** Summed over many whole columns of pixels, the cover of a long
straight vessel is its area. Along a row or a column of the grid that holds exactly, up
to the rounding to 255 levels (within 0.9 % from a radius of 0.2 pixels, 0.4 % from 0.5
pixels). At an angle to the grid it holds on average over the places that a vessel can
have within a pixel, within 1.2 % from 0.3 pixels on. A single vessel is off where it
meets every column at the same place within a pixel, most at 45 degrees: there by up to
13 % for a radius of 0.3 to 1 pixel, 5 % up to 2 pixels, 2.1 % up to 4 and 1.2 % up to
12. Below 0.3 pixels a single vessel at 45 degrees can be off by 30 % and the mean by
3 %. (Measured at radii from 0.2 to 12 pixels, at angles in steps of 5 degrees and at 16
places within a pixel.)

**Coverage** (:func:`coverage`) is the cover without depth: the largest cover of a pixel
over all cells, for all pieces or for each group of them (the pieces of one kind, of one
bed).

**Lines and strokes.** :func:`lines` marks the pixels that the axes of the pieces pass
through: for each piece the pixels that hold points of the straight line between its
ends, taken at equal steps of at most ``LINE_STEP_PX`` = a quarter pixel, both ends
included. Such a line is connected and in places two pixels thick; it is not thinned
here. (Whoever thins it has to mind its free ends: where a line runs along the diagonal
on which rows and columns grow together, the default method of scikit-image's
``skeletonize`` takes it away from a free end, and the method "lee" keeps it whole.)
:func:`strokes` marks the pixels whose centres lie within half a width of a piece, as a
pen of that width would. Both return, for every pixel, the number of the piece that has
it and -1 where there is none; where several pieces claim a pixel the one with the
largest ``rank`` has it, and among equals the one that stands first. :func:`values_of`
turns such a map into the values that the pieces carry. A picture whose parts show the
vessels at different places is drawn at one go with :class:`Windows`: every piece then
has a part of the grid of its own, in which alone it is drawn, and a place on the grid
from which its coordinates count.

Everything is computed for all pieces of a size at once, in batches of bounded memory,
and no result depends on how the pieces fall into batches. The arithmetic is additions,
multiplications, divisions and square roots of 64-bit numbers, each of which a processor
can round in one way only; no function of a numerical library is called whose last
digit differs between sets of instructions. Of the scientific libraries the module
imports numpy alone, and it draws with no graphics library.
"""

from __future__ import annotations

import operator
from collections.abc import Iterator
from typing import Any, NamedTuple

import numpy as np

# Height of a depth cell, um. A constant of the instrument model, not a setting: the
# speckle of an acquisition is calibrated for cells of this height.
DZ_UM = 5.0
# The value of a pixel that lies wholly over lumen, and of one look.
COVER_FULL = 255
LOOKS_ONE = 100
# A piece with a radius of this or less, um, is not drawn.
THINNEST_UM = 0.2
# The largest step between two points of a line, pixels.
LINE_STEP_PX = 0.25

# The rules by which a lumen is given its looks.
_LOOKS_RULES = ("plus_one", "at_least_one")
# A piece whose squared length, pixels^2, is this or less is drawn as a point.
_NO_LENGTH = 1e-9
# A lumen whose half height under a pixel, um, is this or less has one look there.
_NO_HEIGHT_UM = 1e-6
# No place, depth or radius may be further than this from zero (a table in another unit).
_FARTHEST = 1e9
# Pixels of bounding boxes, and points of lines, that are worked on at a time.
_BOX_BUDGET = 1 << 18
_POINT_BUDGET = 1 << 20


class Occupancy(NamedTuple):
    """The cells of a grid as :func:`occupancy` fills them.

    ``cover``, ``moving`` and ``looks`` are arrays of bytes with the shape (cells, rows,
    columns) that cannot be written to. Where no piece has a flow weight below 1,
    ``moving`` is ``cover``: the same array, not a copy. ``counts`` says what became of
    the pieces: ``pieces`` (all that were given), ``drawn`` (those that cover part of a
    pixel of the grid), ``too_thin`` (not drawn because of their radius), ``off_grid``
    (wide enough, but nowhere on the grid) and ``beyond_depth_axis`` (drawn pieces whose
    lumen, somewhere on the grid, reaches above the first cell or below the last).
    """

    cover: np.ndarray
    moving: np.ndarray
    looks: np.ndarray
    counts: dict[str, int]


class Windows(NamedTuple):
    """For pieces that are each drawn in a part of a grid and nowhere else, that part:
    three arrays of whole numbers with a column and a row for every piece.

    The coordinates of a piece count from a pixel of the grid of its own, ``origin``:
    pixel (row, column) of the piece is pixel (row + ``origin`` row, column + ``origin``
    column) of the grid. It is drawn from the pixel ``first`` on up to, not including,
    the column and the row of ``last``, both counted as its coordinates are. A window
    lies on the grid; one that ends where it begins holds nothing.
    """

    origin: np.ndarray
    first: np.ndarray
    last: np.ndarray


class _Edges(NamedTuple):
    """The windows of some pieces along the columns (``across``) and along the rows
    (``down``) of a grid: for either axis the origin, the first pixel and the one after
    the last, each an array over the pieces, or one number for all of them."""

    across: tuple[np.ndarray | int, np.ndarray | int, np.ndarray | int]
    down: tuple[np.ndarray | int, np.ndarray | int, np.ndarray | int]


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


def _grid(shape: Any) -> tuple[int, int]:
    """The rows and the columns of a grid."""
    try:
        rows, cols = shape
    except (TypeError, ValueError):
        raise ValueError(f"shape must be (rows, columns), not {shape!r}") from None
    return _whole(rows, "the rows of shape", 1), _whole(cols, "the columns of shape", 1)


def _numbers(values: Any, name: str, shape: tuple[int, ...]) -> np.ndarray:
    """``values`` as an array of 64-bit numbers of the given shape, all finite and none
    beyond ``_FARTHEST``."""
    try:
        array = np.asarray(values, dtype=np.float64)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must hold numbers") from None
    if array.shape != shape:
        raise ValueError(f"{name} must have the shape {shape}, not {array.shape}")
    unusable = ~(np.abs(array) <= _FARTHEST)
    if unusable.any():
        piece = int(np.argwhere(unusable)[0][0])
        raise ValueError(
            f"{name} of piece {piece} is {array[piece].tolist()}: it must be finite and "
            f"within {_FARTHEST:g} of zero"
        )
    return array


def _ends(start: Any, end: Any) -> tuple[np.ndarray, np.ndarray]:
    """The two ends of the pieces as arrays of the shape (pieces, 2)."""
    try:
        pieces = len(start)
    except TypeError:
        raise ValueError("start must have a column and a row for every piece") from None
    return _numbers(start, "start", (pieces, 2)), _numbers(end, "end", (pieces, 2))


def _edges(windows: Windows | None, pieces: int, shape: tuple[int, int]) -> _Edges:
    """The windows of the pieces by the axes of a grid. Without windows the coordinates
    of every piece are those of the grid, and all of the grid is its window."""
    rows, cols = shape
    if windows is None:
        return _Edges((0, 0, cols), (0, 0, rows))
    held = []
    for name, value in zip(Windows._fields, windows):
        array = np.asarray(value)
        if array.shape != (pieces, 2) or array.dtype.kind not in "iu":
            raise ValueError(
                f"{name} of the windows must hold a column and a row for every piece, whole "
                f"numbers of the shape {(pieces, 2)}, not {array.shape} of {array.dtype}"
            )
        held.append(array.astype(np.intp))
    origin, first, last = held
    outside = (
        (first + origin < 0) | (last + origin > np.asarray([cols, rows])) | (last < first)
    )
    if outside.any():
        piece = int(np.argwhere(outside)[0][0])
        raise ValueError(f"the window of piece {piece} does not lie on the grid")
    across, down = ((origin[:, at], first[:, at], last[:, at]) for at in (0, 1))
    return _Edges(across, down)


def _of(edge: np.ndarray | int, piece: np.ndarray) -> np.ndarray | int:
    """The edge of the window of every one of some pieces: one number for all of them
    where they have one window."""
    return edge if isinstance(edge, int) else edge[piece]


def _positive(value: Any, name: str) -> float:
    """``value`` as a float, if it is a finite number above 0."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number, not {value!r}") from None
    if isinstance(value, (bool, np.bool_)) or not 0.0 < number <= _FARTHEST:
        raise ValueError(f"{name} must be above 0 and finite, not {value!r}")
    return number


def _boxes(
    start: np.ndarray,
    end: np.ndarray,
    reach: np.ndarray,
    shape: tuple[int, int],
    windows: Windows | None = None,
) -> Iterator[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """For every piece, the pixels whose centres can lie within ``reach`` of it.

    The pixels of a piece are those of the box round it, grown by its reach and cut to
    its window. Pieces with boxes of one size are worked on together, a batch at a time.
    Yields, for each batch, the numbers of its pieces and three arrays with a row for
    each piece and a column for each pixel of its box: the place of the pixel in the
    flattened grid, the place t along the piece of the point nearest to the centre of
    the pixel, and the distance from the centre to that point in pixels.
    """
    cols = shape[1]
    (right, left, beyond), (down_by, top, below) = _edges(windows, len(start), shape)
    ax, ay, bx, by = start[:, 0], start[:, 1], end[:, 0], end[:, 1]
    col0 = np.clip(np.floor(np.minimum(ax, bx) - reach), left, beyond).astype(np.intp)
    col1 = np.clip(np.ceil(np.maximum(ax, bx) + reach), left, beyond).astype(np.intp)
    row0 = np.clip(np.floor(np.minimum(ay, by) - reach), top, below).astype(np.intp)
    row1 = np.clip(np.ceil(np.maximum(ay, by) + reach), top, below).astype(np.intp)
    width, height = col1 - col0, row1 - row0
    on_grid = np.flatnonzero((width > 0) & (height > 0))
    if not len(on_grid):
        return
    size = height[on_grid] * (cols + 1) + width[on_grid]
    by_size = np.argsort(size, kind="stable")
    on_grid, size = on_grid[by_size], size[by_size]
    firsts = np.flatnonzero(np.r_[True, size[1:] != size[:-1]])
    lasts = np.r_[firsts[1:], len(size)]

    dx, dy = bx - ax, by - ay
    squared = dx * dx + dy * dy
    point = squared <= _NO_LENGTH
    dx, dy = np.where(point, 0.0, dx), np.where(point, 0.0, dy)
    squared = np.where(point, 1.0, squared)
    corner = (row0 + down_by) * cols + (col0 + right)
    for first, last in zip(firsts, lasts):
        box_rows, box_cols = int(height[on_grid[first]]), int(width[on_grid[first]])
        batch = max(1, _BOX_BUDGET // (box_rows * box_cols))
        across, down = np.arange(box_cols), np.arange(box_rows)
        in_box = (down[:, None] * cols + across).ravel()
        for begin in range(first, last, batch):
            p = on_grid[begin : min(begin + batch, last)]
            px = (col0[p, None] + across + 0.5) - ax[p, None]
            py = (row0[p, None] + down + 0.5) - ay[p, None]
            t = (px * dx[p, None])[:, None, :] + (py * dy[p, None])[:, :, None]
            t /= squared[p, None, None]
            np.clip(t, 0.0, 1.0, out=t)
            u = px[:, None, :] - t * dx[p, None, None]
            v = py[:, :, None] - t * dy[p, None, None]
            u *= u
            v *= v
            u += v
            np.sqrt(u, out=u)
            yield p, corner[p, None] + in_box, t.reshape(len(p), -1), u.reshape(len(p), -1)


def _covered(
    start: np.ndarray, end: np.ndarray, radius: np.ndarray, shape: tuple[int, int]
) -> Iterator[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """Every pair of a piece and a pixel that the lumen of the piece covers in part.

    ``radius`` is in pixels. Yields, batch by batch, five arrays over the pairs: the
    number of the piece, the place of the pixel in the flattened grid, the cover (above
    0, at most 1), the place t along the piece and the distance from its axis in pixels.
    """
    full = np.minimum(1.0, 2.0 * radius)
    for p, pixel, t, distance in _boxes(start, end, radius + 0.5, shape):
        cover = np.clip(radius[p, None] - distance + 0.5, 0.0, full[p, None])
        pairs = np.flatnonzero(cover > 0)
        if len(pairs):
            yield (
                p[pairs // cover.shape[1]],
                pixel.ravel()[pairs],
                cover.ravel()[pairs],
                t.ravel()[pairs],
                distance.ravel()[pairs],
            )


def _bytes_of(cover: np.ndarray) -> np.ndarray:
    """A cover between 0 and 1 as a byte."""
    return np.round(cover * 255.0).astype(np.uint8)


def _looks(height: np.ndarray | float, per_um: np.ndarray, tall: np.ndarray) -> np.ndarray:
    """The looks, as bytes, of lumens that have ``height`` um in a cell."""
    looks = np.where(tall, height * per_um, 1.0)
    return np.clip(np.round(100.0 * looks), 0, 255).astype(np.uint8)


def _height_in(cell: np.ndarray, low: np.ndarray, high: np.ndarray) -> np.ndarray:
    """How much of the depths from ``low`` to ``high`` lies in each ``cell``, um."""
    top = DZ_UM * cell
    return np.clip(np.minimum(high, top + DZ_UM) - np.maximum(low, top), 0.0, DZ_UM)


def occupancy(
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
) -> Occupancy:
    """How much of every pixel lies over lumen in every depth cell, how much of that is
    moving blood, and the looks that the lumen has there.

    ``start`` and ``end`` hold the two ends of every piece as (column, row) in pixels of
    the grid, ``depth_um`` the depth of its axis at the two ends in um below the inner
    limiting membrane, ``radius_um`` the radius that is drawn, in um, and ``weight`` the
    flow weight of the piece between 0 (blood at rest) and 1 (none given: 1 everywhere).
    The grid has ``shape`` (rows, columns) and pixels of ``fine_um`` um. The arrays that
    are returned hold the cells ``k_top`` to ``k_top`` + ``cells`` - 1; what a lumen has
    in other cells is left out and the piece is counted. The cell that a lumen falls in
    does not depend on which cells are asked for. ``looks_rule`` is the rule by which a
    lumen is given its looks: "plus_one", one look and one more for every 5 um of its
    height, or "at_least_one", one for every 5 um of its height and one at the least;
    cover and moving cover are the same under both. See :class:`Occupancy` for what is
    returned and the head of the module for the rule.
    """
    if not isinstance(looks_rule, str) or looks_rule not in _LOOKS_RULES:
        raise ValueError(
            f"looks_rule must be one of {list(_LOOKS_RULES)}, not {looks_rule!r}"
        )
    rows, cols = _grid(shape)
    start, end = _ends(start, end)
    pieces = len(start)
    depth = _numbers(depth_um, "depth_um", (pieces, 2))
    radius_um = _numbers(radius_um, "radius_um", (pieces,))
    fine_um = _positive(fine_um, "fine_um")
    k_top = _whole(k_top, "k_top")
    cells = _whole(cells, "cells", 1)
    weighted = False
    if weight is not None:
        weight = _numbers(weight, "weight", (pieces,))
        outside = (weight < 0.0) | (weight > 1.0)
        if outside.any():
            piece = int(np.flatnonzero(outside)[0])
            raise ValueError(f"weight of piece {piece} is {weight[piece]}: not in 0 to 1")
        weighted = bool((weight != 1.0).any())

    plane = rows * cols
    cover = np.zeros((cells, rows, cols), dtype=np.uint8)
    looks = np.zeros((cells, rows, cols), dtype=np.uint8)
    moving = np.zeros((cells, rows, cols), dtype=np.uint8) if weighted else cover
    cover_flat, moving_flat, looks_flat = (a.reshape(-1) for a in (cover, moving, looks))

    wide = np.flatnonzero(radius_um > THINNEST_UM)
    start, end, depth, lumen_um = start[wide], end[wide], depth[wide], radius_um[wide]
    drawn = np.zeros(len(wide), dtype=bool)
    beyond = np.zeros(len(wide), dtype=bool)
    k_bottom = k_top + cells - 1
    sortable = np.int16 if cells < 1 << 15 else np.intp
    for piece, pixel, share, t, distance in _covered(start, end, lumen_um / fine_um, shape):
        drawn[piece] = True
        axis = depth[piece, 0] + t * (depth[piece, 1] - depth[piece, 0])
        off_um = distance * fine_um
        half = np.sqrt(np.maximum(lumen_um[piece] * lumen_um[piece] - off_um * off_um, 0.0))
        low, high = axis - half, axis + half
        cell_low = np.floor(low / DZ_UM).astype(np.intp)
        cell_high = np.floor(high / DZ_UM).astype(np.intp)
        cut_off = (cell_low < k_top) | (cell_high > k_bottom)
        if cut_off.any():
            beyond[piece[cut_off]] = True
        first = np.maximum(cell_low, k_top)
        held = np.maximum(np.minimum(cell_high, k_bottom) - first + 1, 0)
        fewest_first = np.argsort(held.astype(sortable), kind="stable")
        held = held[fewest_first]
        if held[-1] == 0:
            continue

        # A lumen fills every cell between its first and its last, and has in each of
        # those two what the rule gives; a lumen in one cell is in its first.
        if looks_rule == "plus_one":
            per_um = 1.0 / DZ_UM + 1.0 / np.maximum(2.0 * half, 1e-9)
        else:
            per_um = np.maximum(1.0 / DZ_UM, 1.0 / np.maximum(2.0 * half, 1e-9))
        tall = half > _NO_HEIGHT_UM
        in_first = _looks(_height_in(cell_low, low, high), per_um, tall)[fewest_first]
        in_last = _looks(_height_in(cell_high, low, high), per_um, tall)[fewest_first]
        between = _looks(DZ_UM, per_um, tall)[fewest_first]
        value = _bytes_of(share)[fewest_first]
        if weighted:
            moved = np.round(share * weight[wide[piece]] * 255.0).astype(np.uint8)
            moved = moved[fewest_first]
        cell_low, cell_high = cell_low[fewest_first], cell_high[fewest_first]
        first = first[fewest_first]
        where = (first - k_top) * plane + pixel[fewest_first]
        # Cell by cell down the lumens: the pairs that hold more than `deeper` cells.
        for deeper in range(int(held[-1])):
            some = slice(int(np.searchsorted(held, deeper, side="right")), None)
            index = where[some] + deeper * plane
            cell = first[some] + deeper
            seen = np.where(
                cell == cell_low[some],
                in_first[some],
                np.where(cell == cell_high[some], in_last[some], between[some]),
            )
            np.maximum.at(cover_flat, index, value[some])
            if weighted:
                np.maximum.at(moving_flat, index, moved[some])
            np.maximum.at(looks_flat, index, seen)

    for array in (cover, moving, looks):
        array.flags.writeable = False
    counts = {
        "pieces": pieces,
        "drawn": int(drawn.sum()),
        "too_thin": pieces - len(wide),
        "off_grid": len(wide) - int(drawn.sum()),
        "beyond_depth_axis": int(beyond.sum()),
    }
    return Occupancy(cover, moving, looks, counts)


def coverage(
    start: np.ndarray,
    end: np.ndarray,
    radius_um: np.ndarray,
    shape: tuple[int, int],
    fine_um: float,
    group: np.ndarray | None = None,
    groups: int = 1,
) -> np.ndarray:
    """How much of every pixel lies over lumen at any depth, for each group of pieces.

    The arguments are those of :func:`occupancy`, without depths. ``group`` gives every
    piece a whole number from 0 to ``groups`` - 1 (none given: all pieces are group 0).
    Returns bytes of the shape (groups, rows, columns): for each group the largest
    cover, times ``COVER_FULL``, that a piece of the group has on the pixel. For the
    same pieces that is the largest value of ``occupancy(...).cover`` over the cells,
    when those cells hold every lumen.
    """
    rows, cols = _grid(shape)
    start, end = _ends(start, end)
    pieces = len(start)
    radius_um = _numbers(radius_um, "radius_um", (pieces,))
    fine_um = _positive(fine_um, "fine_um")
    groups = _whole(groups, "groups", 1)
    if group is None:
        of_group = np.zeros(pieces, dtype=np.intp)
    else:
        of_group = np.asarray(group)
        if of_group.shape != (pieces,) or of_group.dtype.kind not in "iu":
            raise ValueError("group must hold a whole number for every piece")
        of_group = of_group.astype(np.intp)
        outside = (of_group < 0) | (of_group >= groups)
        if outside.any():
            piece = int(np.flatnonzero(outside)[0])
            raise ValueError(
                f"group of piece {piece} is {of_group[piece]}: not in 0 to {groups - 1}"
            )

    plane = rows * cols
    cover = np.zeros((groups, rows, cols), dtype=np.uint8)
    cover_flat = cover.reshape(-1)
    wide = np.flatnonzero(radius_um > THINNEST_UM)
    start, end, of_group = start[wide], end[wide], of_group[wide]
    for piece, pixel, share, _, _ in _covered(start, end, radius_um[wide] / fine_um, shape):
        np.maximum.at(cover_flat, of_group[piece] * plane + pixel, _bytes_of(share))
    return cover


def _standing(pieces: int, rank: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    """Who has a pixel that several pieces claim.

    Returns the standing of every piece, a number from 0 that is larger for a larger
    rank and, among equal ranks, for the piece that stands earlier; and the pieces in
    the order of their standing.
    """
    if rank is None:
        by_standing = np.arange(pieces - 1, -1, -1)
    else:
        rank = _numbers(rank, "rank", (pieces,))
        by_standing = np.lexsort((-np.arange(pieces), rank))
    standing = np.empty(pieces, dtype=np.intp)
    standing[by_standing] = np.arange(pieces)
    return standing, by_standing


def _holders(best: np.ndarray, by_standing: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    """The number of the piece on every pixel, from the best standing found there."""
    holder = np.full(best.shape, -1, dtype=np.intp)
    taken = best >= 0
    holder[taken] = by_standing[best[taken]]
    return holder.reshape(shape)


def lines(
    start: np.ndarray,
    end: np.ndarray,
    shape: tuple[int, int],
    rank: np.ndarray | None = None,
    windows: Windows | None = None,
) -> np.ndarray:
    """The pixels that the axes of the pieces pass through, each with its piece.

    For every piece the pixels are those that hold the points of the straight line from
    ``start`` to ``end`` at equal steps of at most ``LINE_STEP_PX`` pixels, both ends
    included; a pixel holds the points from its upper left corner up to, not including,
    its lower and its right edge. Returns whole numbers of the shape (rows, columns):
    the number of the piece whose line holds the pixel, and -1 where no line passes. A
    pixel on the lines of several pieces goes to the one with the largest ``rank`` (a
    number for every piece), and among equals, or without ranks, to the one that stands
    first. The lines are not thinned: where an axis cuts the corner of a pixel, that
    pixel is marked as well as its neighbours. With ``windows`` every piece is drawn in
    its own part of the grid alone, from a place of its own (:class:`Windows`): the
    pixels that it has there are those that it has without a window.
    """
    rows, cols = _grid(shape)
    start, end = _ends(start, end)
    pieces = len(start)
    standing, by_standing = _standing(pieces, rank)
    best = np.full(rows * cols, -1, dtype=np.intp)
    across, down = _edges(windows, pieces, (rows, cols))

    ax, ay, bx, by = start[:, 0], start[:, 1], end[:, 0], end[:, 1]
    dx, dy = bx - ax, by - ay
    steps = np.ceil(np.sqrt(dx * dx + dy * dy) / LINE_STEP_PX).astype(np.intp)
    # Of a piece only the steps that can fall in its window are taken, with one to spare
    # at either side; which of them do fall in it is decided point by point below.
    enter, leave = np.zeros(pieces), np.ones(pieces)
    for at_start, change, (_, first, last) in ((ax, dx, across), (ay, dy, down)):
        still = (change == 0.0) | (steps == 0)
        slope = np.where(still, 1.0, change)
        at_first, at_last = (first - at_start) / slope, (last - at_start) / slope
        off = still & ((at_start < first) | (at_start >= last))
        entered = np.where(still, np.where(off, 2.0, 0.0), np.minimum(at_first, at_last))
        enter = np.maximum(enter, entered)
        leave = np.minimum(leave, np.where(still, 1.0, np.maximum(at_first, at_last)))
    from_step = np.clip(np.floor(enter * steps) - 1, 0, steps).astype(np.intp)
    to_step = np.clip(np.ceil(leave * steps) + 1, 0, steps).astype(np.intp)
    points = np.where(enter <= leave, to_step - from_step + 1, 0)

    total = np.cumsum(points)
    begin = 0
    while begin < pieces:
        before = int(total[begin - 1]) if begin else 0
        stop = int(np.searchsorted(total, before + _POINT_BUDGET, side="right"))
        stop = max(stop, begin + 1)
        piece = np.repeat(np.arange(begin, stop), points[begin:stop])
        step = np.arange(len(piece)) - (total[piece] - points[piece] - before)
        step += from_step[piece]
        share = step / np.maximum(steps[piece], 1)
        last = step == steps[piece]
        x = np.where(last, bx[piece], ax[piece] + share * dx[piece])
        y = np.where(last, by[piece], ay[piece] + share * dy[piece])
        col, row = np.floor(x).astype(np.intp), np.floor(y).astype(np.intp)
        held = np.ones(len(piece), dtype=bool)
        for place, (_, first, last) in ((col, across), (row, down)):
            held &= (place >= _of(first, piece)) & (place < _of(last, piece))
        piece = piece[held]
        col, row = col[held] + _of(across[0], piece), row[held] + _of(down[0], piece)
        np.maximum.at(best, row * cols + col, standing[piece])
        begin = stop
    return _holders(best, by_standing, (rows, cols))


def strokes(
    start: np.ndarray,
    end: np.ndarray,
    width_px: np.ndarray | float,
    shape: tuple[int, int],
    rank: np.ndarray | None = None,
    windows: Windows | None = None,
) -> np.ndarray:
    """The pixels that a pen of a given width covers when it follows the pieces, each
    with its piece.

    A pixel is covered by a piece when its centre lies within half of ``width_px`` of
    the straight line between the ends of the piece; the width is in pixels of the grid,
    one number or one for every piece. Returns whole numbers of the shape (rows,
    columns): the number of the piece that covers the pixel, and -1 where none does.
    Where several do, the one with the largest ``rank`` has the pixel, and among equals,
    or without ranks, the one that stands first. With the lumen diameter in pixels as
    the width and as the rank, a pixel gets the widest piece whose lumen holds its
    centre. With ``windows`` every piece is drawn in its own part of the grid alone, as
    :func:`lines` draws it.
    """
    rows, cols = _grid(shape)
    start, end = _ends(start, end)
    pieces = len(start)
    try:
        half = np.broadcast_to(np.asarray(width_px, dtype=np.float64), (pieces,)) / 2.0
    except (TypeError, ValueError):
        raise ValueError("width_px must be one number, or one for every piece") from None
    if not ((half >= 0.0) & (half <= _FARTHEST)).all():
        raise ValueError("width_px must be finite and not below 0")
    standing, by_standing = _standing(pieces, rank)
    best = np.full(rows * cols, -1, dtype=np.intp)
    for p, pixel, _, distance in _boxes(start, end, half, (rows, cols), windows):
        pairs = np.flatnonzero(distance <= half[p, None])
        np.maximum.at(best, pixel.ravel()[pairs], standing[p[pairs // distance.shape[1]]])
    return _holders(best, by_standing, (rows, cols))


def values_of(holder: np.ndarray, value: np.ndarray, elsewhere: float = 0) -> np.ndarray:
    """What the pixels of a map of :func:`lines` or :func:`strokes` carry: for every
    pixel the ``value`` of the piece that has it, and ``elsewhere`` where no piece is.

    ``value`` holds one number for every piece; the result has its type.
    """
    holder = np.asarray(holder)
    value = np.asarray(value)
    if holder.dtype.kind not in "iu" or value.ndim != 1:
        raise ValueError("holder must hold piece numbers and value one number per piece")
    taken = holder >= 0
    if taken.any() and int(holder.max()) >= len(value):
        raise ValueError(
            f"value has {len(value)} entries and the map names piece {int(holder.max())}"
        )
    carried = np.full(holder.shape, elsewhere, dtype=value.dtype)
    carried[taken] = value[holder[taken]]
    return carried
