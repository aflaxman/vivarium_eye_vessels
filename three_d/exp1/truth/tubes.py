"""The truth in depth of a network: every piece of vessel as a true tube in space.

A network gives every piece of vessel two nodes (x, y and depth below the inner limiting
membrane, ILM), a lumen radius, a kind and a bed. Here each piece is a cylinder about the
straight line between its nodes with a ball of the same radius at either end. A vessel in
pieces then has no gap at a joint, and where two pieces overlap the lumen is counted once:
what is kept is the union of the tubes.

    tubes, plane = of_scene(scene)               # plain arrays from a scene of the instrument
    truth = draw(tubes, plane)                   # the tubes on fine columns, kept sparse
    made = model_grid(truth, scene)              # A-scans x A-scans x depth cells of 5 um
    made = experiment_grid(truth, scene)         # 304 x 304 A-scans x 16 samples of 12.5 um
    made = model_grid(truth, scene, shifts)      # as one volume of a displaced scan read it
    shifts_of(shot)                              # the shifts of every volume of a shot
    made["lumen"][k, i, j]                       # share of the voxel's volume that is lumen

**How a tube is drawn.** The plane is cut into fine columns, ``Plane.fine`` to an A-scan
in each axis (4, the fine grid of the instrument, which also reaches 8 A-scans beyond the
field on every side). Under the centre of a fine column the lumen of one piece is one
stretch of depth, from ``lo`` to ``hi``: the chord of the tube along the beam, computed in
closed form for the cylinder and the two balls. The chords of all pieces under one column
are merged where they overlap. The depth is cut into layers of ``LAYER_UM`` = 2.5 um,
layer h from 2.5 h to 2.5 h + 2.5 um below the ILM, and a fine voxel (one fine column in
one layer) holds the height of lumen in it, um. So the truth is exact along depth and
sampled at the centres of the fine columns in the plane. A voxel of a grid is a block of
fine voxels, and its share of volume is the sum of their heights over the height of the
block: a share of volume stays a share of volume on every grid whose depth step is a
whole number of layers (5 um is two, 12.5 um is five).

**Which piece has a voxel.** The widest piece with lumen in it; among equals the one that
stands first in the table. ``classes`` says which kinds and beds have lumen in the voxel
(bit ``(kind - 1) * 5 + bed``), ``several`` whether more than one piece has.

**Centre lines.** A voxel holds a piece of a centre line when the straight line between
the two nodes of a piece passes through it (found exactly, by the places where the line
crosses the faces of the fine voxels); the widest such piece is named.

**Displaced scans.** An A-scan with the shift (sx, sy), in whole fine pixels as the
record of a shot gives them (``shot.record["volumes"][v]["shift_px"]``), reads the fine
columns sx to the right of its own and sy above. Every function that makes a grid takes
the shifts of one volume and reads the fine voxels there.

Arrays on a grid have the order (depth, row, column): depth from the top down, row 0 the
superior edge, column 0 the smallest x, as the pictures of the instrument. Lengths are um.
The module imports numpy alone; ``of_scene``, ``en_face``, ``slab_cover``,
``a_scan_share`` and the two grid functions read a scene of
``vivarium_eye_vessels.octa`` that is handed to them.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, NamedTuple, Sequence

import numpy as np

LAYER_UM = 2.5
CELL_UM = 5.0
FINE_PER_A_SCAN = 4
A_SCANS_BEYOND = 8
EXPERIMENT_A_SCANS = 304
EXPERIMENT_SAMPLES = 16
EXPERIMENT_STEP_UM = 12.5
# The surfaces by which a voxel is given its layer, from the top down, and the layers:
# layer n lies below n of the surfaces.
SURFACE_ORDER = ("ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "RPE", "BM")
LAYER_NAMES = (
    "above the ILM",
    "NFL",
    "GCL",
    "IPL",
    "INL",
    "OPL",
    "OPL_ONL to RPE",
    "RPE to BM",
    "below BM",
)
KINDS = 3
BEDS = 5

# Layers are counted from this many above the ILM inside a key, so that no key is negative.
_BASE = 4096
# Pairs of a piece and a fine column that are worked on at a time.
_BUDGET = 1 << 21
# A piece whose axis is nearer to the beam's direction, or to the plane, than this is
# taken to be along it (the squared sine, and the cosine, of the angle).
_ALONG = 1e-12


@dataclass(frozen=True)
class Plane:
    """The fine columns of a field: ``a_scans`` A-scans a side, ``pitch_um`` apart,
    ``fine`` fine columns to an A-scan in each axis, and ``beyond`` A-scans of fine
    columns beside the field on every side."""

    a_scans: int
    pitch_um: float
    beyond: int = A_SCANS_BEYOND
    fine: int = FINE_PER_A_SCAN

    @property
    def fine_um(self) -> float:
        """Side of a fine column, um."""
        return self.pitch_um / self.fine

    @property
    def margin(self) -> int:
        """Fine columns beside the field on each side."""
        return self.fine * self.beyond

    @property
    def side(self) -> int:
        """Fine columns along one side of the fine grid."""
        return self.fine * (self.a_scans + 2 * self.beyond)


class Tubes(NamedTuple):
    """The pieces of a network as tubes. ``a_um`` and ``b_um`` are the two ends of every
    piece, (pieces, 3): x along the columns from the left edge of the fine grid, y along
    the rows from its top edge, and depth below the ILM. ``radius_um`` is the lumen
    radius, ``kind`` 1 artery, 2 vein, 3 capillary, ``bed`` 0 to 3 or 4 for a vessel
    between beds, ``row`` the row of the piece in the segment table and ``nodes`` the
    numbers of its two nodes (None where they are not known)."""

    a_um: np.ndarray
    b_um: np.ndarray
    radius_um: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    row: np.ndarray
    nodes: np.ndarray | None = None


@dataclass(frozen=True, eq=False)
class Truth:
    """Tubes drawn on the fine columns of a plane, kept as the fine voxels that hold
    something, in the order of (layer, fine column).

    Layer ``first_layer`` + n has the lumen voxels ``offsets[n]`` to ``offsets[n + 1]``:
    ``pixel`` (row x side + column of the fine column), ``height_um`` (lumen in the fine
    voxel, above 0 and at most ``LAYER_UM``), ``rank`` (of the widest tube with lumen
    there; ``by_rank[rank]`` is its number in ``tubes``), ``classes`` (bits of the kinds
    and beds with lumen there) and ``several`` (more than one tube). The centre lines
    have ``line_offsets``, ``line_pixel`` and ``line_rank`` in the same way. ``counts``
    says what was drawn.
    """

    plane: Plane
    tubes: Tubes
    by_rank: np.ndarray
    first_layer: int
    offsets: np.ndarray
    pixel: np.ndarray
    height_um: np.ndarray
    rank: np.ndarray
    classes: np.ndarray
    several: np.ndarray
    line_offsets: np.ndarray
    line_pixel: np.ndarray
    line_rank: np.ndarray
    counts: dict[str, int]

    @property
    def layers(self) -> int:
        """Number of depth layers that the store spans."""
        return len(self.offsets) - 1

    @property
    def nbytes(self) -> int:
        """Bytes of the arrays of the store."""
        arrays = (self.offsets, self.pixel, self.height_um, self.rank, self.classes)
        more = (
            self.several,
            self.line_offsets,
            self.line_pixel,
            self.line_rank,
            self.by_rank,
        )
        return int(sum(array.nbytes for array in arrays + more))


# ----------------------------------------------------------------------------
# the pieces
# ----------------------------------------------------------------------------
def of_scene(scene: Any, fine: int = FINE_PER_A_SCAN) -> tuple[Tubes, Plane]:
    """The pieces of a scene of the instrument as tubes, and the plane of its field with
    ``fine`` fine columns to an A-scan (4 is the fine grid of the instrument; 8 or 16
    sample the plane more finely and cost 4 or 16 times as much).

    The radius is the lumen radius of the network (``pieces.radius_um``), also where a
    preset draws a narrower lumen."""
    grid, pieces = scene.grid, scene.pieces
    if fine % FINE_PER_A_SCAN:
        raise ValueError(f"fine is a multiple of {FINE_PER_A_SCAN}, not {fine!r}.")
    plane = Plane(int(grid.a_scans), float(grid.pitch_um), A_SCANS_BEYOND, int(fine))
    if plane.side * FINE_PER_A_SCAN != grid.side_px * fine:
        raise ValueError("The fine grid of the scene is not the one this module assumes.")
    of_scene_um = float(grid.fine_um)
    a_um = np.column_stack([pieces.start * of_scene_um, pieces.depth_um[:, 0]])
    b_um = np.column_stack([pieces.end * of_scene_um, pieces.depth_um[:, 1]])
    return (
        Tubes(
            a_um,
            b_um,
            np.asarray(pieces.radius_um, dtype=np.float64),
            np.asarray(pieces.kind, dtype=np.int8),
            np.asarray(pieces.bed, dtype=np.int8),
            np.asarray(pieces.row, dtype=np.int64),
            None if pieces.nodes is None else np.asarray(pieces.nodes, dtype=np.int64),
        ),
        plane,
    )


def ranks(tubes: Tubes) -> np.ndarray:
    """The rank of every tube: the wider the higher, and among equals the one that
    stands first the higher. ``by_rank = np.argsort(ranks)``."""
    count = len(tubes.radius_um)
    order = np.lexsort((-np.arange(count), tubes.radius_um))
    rank = np.empty(count, dtype=np.int64)
    rank[order] = np.arange(count)
    return rank


def class_bits(kind: np.ndarray, bed: np.ndarray) -> np.ndarray:
    """The bit of the kind and bed of every piece: 1 << ((kind - 1) * 5 + bed)."""
    code = (kind.astype(np.int64) - 1) * BEDS + bed.astype(np.int64)
    if len(code) and (code.min() < 0 or code.max() >= KINDS * BEDS):
        raise ValueError("A kind is 1 to 3 and a bed 0 to 4.")
    return (np.int64(1) << code).astype(np.uint16)


def length_um(tubes: Tubes) -> np.ndarray:
    """Length of every piece in space, um."""
    return np.sqrt(((tubes.b_um - tubes.a_um) ** 2).sum(axis=1))


def length_in_field_um(tubes: Tubes, plane: Plane) -> np.ndarray:
    """Length of the axis of every piece that lies over the field (not its margin), um."""
    low = plane.margin * plane.fine_um
    high = low + plane.a_scans * plane.pitch_um
    start, along = tubes.a_um[:, :2], (tubes.b_um - tubes.a_um)[:, :2]
    enter, leave = np.zeros(len(start)), np.ones(len(start))
    with np.errstate(all="ignore"):
        for axis in (0, 1):
            moving = along[:, axis] != 0
            first = np.where(moving, (low - start[:, axis]) / along[:, axis], -np.inf)
            second = np.where(moving, (high - start[:, axis]) / along[:, axis], np.inf)
            inside = (start[:, axis] >= low) & (start[:, axis] < high)
            # a piece without extent along this axis is over the field all along or not
            # at all
            still_in = np.where(inside, -np.inf, np.inf)
            still_out = np.where(inside, np.inf, -np.inf)
            enter = np.maximum(enter, np.where(moving, np.minimum(first, second), still_in))
            leave = np.minimum(leave, np.where(moving, np.maximum(first, second), still_out))
    return length_um(tubes) * np.clip(leave - enter, 0.0, 1.0)


def tube_volume_um3(tubes: Tubes, plane: Plane | None = None) -> np.ndarray:
    """pi r^2 times length for every piece: the volume of its cylinder, um^3, without
    the balls at its ends. With a plane, of the length that lies over the field."""
    long = length_um(tubes) if plane is None else length_in_field_um(tubes, plane)
    return np.pi * tubes.radius_um**2 * long


# ----------------------------------------------------------------------------
# chords: the lumen of one piece under the centre of one fine column
# ----------------------------------------------------------------------------
def chords(
    tubes: Tubes, use: np.ndarray, plane: Plane, rows: tuple[int, int] | None = None
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """For the tubes ``use`` and every fine column (of the fine rows ``rows``, by default
    all) whose centre lies under the lumen of one: the tube, the fine column and the
    depths at which the beam enters and leaves the lumen, ``lo`` < ``hi``, um."""
    fine, side = plane.fine_um, plane.side
    row_lo, row_hi = (0, side) if rows is None else rows
    a, b = tubes.a_um[use], tubes.b_um[use]
    radius = tubes.radius_um[use].astype(np.float64)
    along = b - a
    long = np.sqrt((along**2).sum(axis=1))
    with np.errstate(all="ignore"):
        unit = np.where(long[:, None] > 0, along / long[:, None], 0.0)
    flat = unit[:, 0] ** 2 + unit[:, 1] ** 2

    def first_centre(low: np.ndarray) -> np.ndarray:
        return np.ceil(low / fine - 0.5)

    def last_centre(high: np.ndarray) -> np.ndarray:
        return np.floor(high / fine - 0.5)

    col0 = np.maximum(first_centre(np.minimum(a[:, 0], b[:, 0]) - radius), 0)
    col1 = np.minimum(last_centre(np.maximum(a[:, 0], b[:, 0]) + radius), side - 1)
    row0 = np.maximum(first_centre(np.minimum(a[:, 1], b[:, 1]) - radius), row_lo)
    row1 = np.minimum(last_centre(np.maximum(a[:, 1], b[:, 1]) + radius), row_hi - 1)
    wide = (col1 - col0 + 1).astype(np.int64)
    high = (row1 - row0 + 1).astype(np.int64)
    some = np.flatnonzero((wide > 0) & (high > 0) & (radius > 0))
    found: list[tuple[np.ndarray, ...]] = []
    if not len(some):
        nothing = np.zeros(0)
        return np.zeros(0, np.int64), np.zeros(0, np.int64), nothing, nothing
    boxes = wide[some] * high[some]
    ends = np.cumsum(boxes)
    begin = 0
    while begin < len(some):
        done = int(ends[begin - 1]) if begin else 0
        stop = max(begin + 1, int(np.searchsorted(ends, done + _BUDGET, side="right")))
        p = some[begin:stop]
        count = boxes[begin:stop]
        g = np.repeat(np.arange(len(p)), count)
        local = np.arange(int(count.sum())) - np.repeat(np.cumsum(count) - count, count)
        of = p[g]
        column = col0[of].astype(np.int64) + local % wide[of]
        row = row0[of].astype(np.int64) + local // wide[of]
        qx, qy = (column + 0.5) * fine, (row + 0.5) * fine
        squared = radius[of] ** 2
        az, bz = a[of, 2], b[of, 2]
        lo = np.full(len(of), np.inf)
        hi = np.full(len(of), -np.inf)
        with np.errstate(all="ignore"):
            wx, wy = qx - a[of, 0], qy - a[of, 1]
            from_a = wx * wx + wy * wy
            for centre, beside in ((az, squared - from_a), (bz, None)):
                if beside is None:
                    vx, vy = qx - b[of, 0], qy - b[of, 1]
                    beside = squared - (vx * vx + vy * vy)
                inside = beside >= 0
                half = np.sqrt(np.where(inside, beside, 0.0))
                lo = np.where(inside, np.minimum(lo, centre - half), lo)
                hi = np.where(inside, np.maximum(hi, centre + half), hi)
            # the cylinder between the two end planes
            ux, uy, uz = unit[of, 0], unit[of, 1], unit[of, 2]
            a2 = flat[of]
            tilted = (a2 > _ALONG) & (long[of] > 0)
            safe = np.where(tilted, a2, 1.0)
            c = wx * ux + wy * uy
            beside = safe * squared - (safe * from_a - c * c)
            inside = tilted & (beside >= 0)
            root = np.sqrt(np.where(inside, beside, 0.0))
            enter, leave = (c * uz - root) / safe, (c * uz + root) / safe
            steep = np.abs(uz) > _ALONG
            slope = np.where(steep, uz, 1.0)
            first, second = (0.0 - c) / slope, (long[of] - c) / slope
            between = (c >= 0) & (c <= long[of])
            top = np.where(
                steep, np.minimum(first, second), np.where(between, -np.inf, np.inf)
            )
            bottom = np.where(
                steep, np.maximum(first, second), np.where(between, np.inf, -np.inf)
            )
            enter, leave = np.maximum(enter, top), np.minimum(leave, bottom)
            inside &= leave > enter
            lo = np.where(inside, np.minimum(lo, az + enter), lo)
            hi = np.where(inside, np.maximum(hi, az + leave), hi)
        keep = hi > lo
        found.append((use[of[keep]], row[keep] * side + column[keep], lo[keep], hi[keep]))
        begin = stop
    piece, pixel, lo, hi = (np.concatenate(parts) for parts in zip(*found))
    return piece.astype(np.int64), pixel.astype(np.int64), lo, hi


def _spread(lo: np.ndarray, hi: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The layers that every stretch of depth from ``lo`` to ``hi`` has a part in: the
    number of the stretch, the layer and the height of the part, um (above 0)."""
    first = np.floor(lo / LAYER_UM).astype(np.int64)
    last = np.ceil(hi / LAYER_UM).astype(np.int64) - 1
    count = np.maximum(last - first + 1, 0)
    which = np.repeat(np.arange(len(lo)), count)
    layer = first[which] + (
        np.arange(len(which)) - np.repeat(np.cumsum(count) - count, count)
    )
    height = np.minimum(hi[which], (layer + 1) * LAYER_UM) - np.maximum(
        lo[which], layer * LAYER_UM
    )
    keep = height > 0
    return which[keep], layer[keep], height[keep]


def merged(
    pixel: np.ndarray, lo: np.ndarray, hi: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The chords of every fine column merged where they overlap or touch. Returns the
    order that sorts the chords by (column, lo), the number of the run that each chord
    in that order belongs to, and of every run the column, the top and the bottom."""
    order = np.lexsort((lo, pixel))
    p, low, high = pixel[order], lo[order], hi[order]
    count = len(p)
    if not count:
        nothing = np.zeros(0)
        return order, np.zeros(0, np.int64), np.zeros(0, np.int64), nothing, nothing
    first = np.r_[True, p[1:] != p[:-1]]
    starts = np.flatnonzero(first)
    place = np.arange(count) - np.repeat(starts, np.diff(np.r_[starts, count]))
    reach = high.copy()
    by_place = np.argsort(place, kind="stable")
    bounds = np.searchsorted(place[by_place], np.arange(int(place.max()) + 2))
    for number in range(1, len(bounds) - 1):
        at = by_place[bounds[number] : bounds[number + 1]]
        reach[at] = np.maximum(high[at], reach[at - 1])
    new = first.copy()
    new[1:] |= low[1:] > reach[:-1]
    run_start = np.flatnonzero(new)
    run = np.cumsum(new) - 1
    return order, run, p[run_start], low[run_start], np.maximum.reduceat(high, run_start)


def _lumen_voxels(
    piece: np.ndarray,
    pixel: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    rank_of: np.ndarray,
    bit_by_rank: np.ndarray,
    columns: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]:
    """The fine voxels that the chords fill: key (layer and column), height of the
    union of the chords, rank of the widest piece, classes and whether several pieces
    have lumen there; and the number of runs."""
    _, _, run_pixel, run_lo, run_hi = merged(pixel, lo, hi)
    which, layer, height = _spread(run_lo, run_hi)
    key = (layer + _BASE) * columns + run_pixel[which]
    order = np.argsort(key, kind="stable")
    key, height = key[order], height[order]
    starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
    union_key, union_height = key[starts], np.add.reduceat(height, starts)

    ranks_in_all = len(rank_of)
    which, layer, _ = _spread(lo, hi)
    full = ((layer + _BASE) * columns + pixel[which]) * ranks_in_all + rank_of[piece[which]]
    full.sort()
    key, rank = full // ranks_in_all, full % ranks_in_all
    starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
    lasts = np.r_[starts[1:], len(key)] - 1
    if not np.array_equal(key[starts], union_key):
        raise AssertionError("The voxels of the chords and of their union differ.")
    classes = np.bitwise_or.reduceat(bit_by_rank[rank], starts)
    return union_key, union_height, rank[lasts], classes, lasts > starts, len(run_pixel)


def _line_voxels(
    tubes: Tubes, use: np.ndarray, plane: Plane, rank_of: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The fine voxels that the axes of the tubes pass through, by their keys, with the
    rank of the widest tube whose axis passes."""
    side, columns = plane.side, plane.side * plane.side
    scale = np.array([plane.fine_um, plane.fine_um, LAYER_UM])
    a, b = tubes.a_um[use] / scale, tubes.b_um[use] / scale
    count = len(use)
    crossing, of_piece = [np.zeros(count), np.ones(count)], [np.arange(count)] * 2
    with np.errstate(all="ignore"):
        for axis in range(3):
            low, high = np.minimum(a[:, axis], b[:, axis]), np.maximum(a[:, axis], b[:, axis])
            first = np.floor(low).astype(np.int64) + 1
            faces = np.maximum(np.ceil(high).astype(np.int64) - first, 0)
            which = np.repeat(np.arange(count), faces)
            face = first[which] + (
                np.arange(len(which)) - np.repeat(np.cumsum(faces) - faces, faces)
            )
            crossing.append((face - a[which, axis]) / (b[which, axis] - a[which, axis]))
            of_piece.append(which)
    t, p = np.concatenate(crossing), np.concatenate(of_piece)
    order = np.lexsort((t, p))
    t, p = t[order], p[order]
    same = (p[1:] == p[:-1]) & (t[1:] > t[:-1])
    middle = 0.5 * (t[:-1][same] + t[1:][same])
    p = p[:-1][same]
    at = np.floor(a[p] + middle[:, None] * (b[p] - a[p])).astype(np.int64)
    on_grid = (at[:, 0] >= 0) & (at[:, 0] < side) & (at[:, 1] >= 0) & (at[:, 1] < side)
    at, p = at[on_grid], p[on_grid]
    ranks_in_all = len(rank_of)
    full = ((at[:, 2] + _BASE) * columns + at[:, 1] * side + at[:, 0]) * ranks_in_all
    full += rank_of[use[p]]
    full.sort()
    key, rank = full // ranks_in_all, full % ranks_in_all
    lasts = np.flatnonzero(np.r_[key[1:] != key[:-1], True]) if len(key) else np.zeros(0, int)
    return key[lasts], rank[lasts]


def draw(
    tubes: Tubes,
    plane: Plane,
    chosen: np.ndarray | None = None,
    band_rows: int = 256,
    lines: bool = True,
) -> Truth:
    """Draw the tubes (those of ``chosen``, a truth value for every tube, or all) on
    the fine columns of the plane. The fine rows are worked on ``band_rows`` at a time;
    the result does not depend on that number."""
    count = len(tubes.radius_um)
    use = np.arange(count) if chosen is None else np.flatnonzero(chosen)
    rank_of = ranks(tubes)
    by_rank = np.argsort(rank_of)
    bit_by_rank = class_bits(tubes.kind, tubes.bed)[by_rank]
    columns = plane.side * plane.side
    parts: list[tuple[np.ndarray, ...]] = []
    n_chords = n_runs = 0
    drawn = np.zeros(count, dtype=bool)
    for row in range(0, plane.side, band_rows):
        piece, pixel, lo, hi = chords(
            tubes, use, plane, (row, min(row + band_rows, plane.side))
        )
        if not len(piece):
            continue
        drawn[piece] = True
        *made, runs = _lumen_voxels(piece, pixel, lo, hi, rank_of, bit_by_rank, columns)
        parts.append(tuple(made))
        n_chords += len(piece)
        n_runs += runs
    if parts:
        key, height, rank, classes, several = (np.concatenate(p) for p in zip(*parts))
        order = np.argsort(key, kind="stable")
        key, height, rank = key[order], height[order], rank[order]
        classes, several = classes[order], several[order]
    else:
        key, height, rank = np.zeros(0, np.int64), np.zeros(0), np.zeros(0, np.int64)
        classes, several = np.zeros(0, np.uint16), np.zeros(0, bool)
    if lines and len(use):
        line_key, line_rank = _line_voxels(tubes, use, plane, rank_of)
    else:
        line_key, line_rank = np.zeros(0, np.int64), np.zeros(0, np.int64)

    layer, line_layer = key // columns - _BASE, line_key // columns - _BASE
    both = np.concatenate([layer[[0, -1]] if len(layer) else layer, line_layer])
    first_layer = int(both.min()) if len(both) else 0
    layers = int(both.max()) - first_layer + 1 if len(both) else 0
    edges = first_layer + np.arange(layers + 1)
    return Truth(
        plane=plane,
        tubes=tubes,
        by_rank=by_rank.astype(np.int32),
        first_layer=first_layer,
        offsets=np.searchsorted(layer, edges).astype(np.int64),
        pixel=(key % columns).astype(np.int32),
        height_um=height.astype(np.float64),
        rank=rank.astype(np.int32),
        classes=classes.astype(np.uint16),
        several=several.astype(bool),
        line_offsets=np.searchsorted(line_layer, edges).astype(np.int64),
        line_pixel=(line_key % columns).astype(np.int32),
        line_rank=line_rank.astype(np.int32),
        counts={
            "tubes": int(len(use)),
            "tubes_with_a_chord": int(drawn.sum()),
            "chords": int(n_chords),
            "runs": int(n_runs),
            "fine_voxels_with_lumen": int(len(key)),
            "fine_voxels_with_several_tubes": int(several.sum()),
            "fine_voxels_on_a_centre_line": int(len(line_key)),
        },
    )


def in_field(truth: Truth) -> np.ndarray:
    """Whether each lumen voxel of the store lies over the field, not its margin."""
    plane = truth.plane
    row, column = np.divmod(truth.pixel.astype(np.int64), plane.side)
    low, high = plane.margin, plane.margin + plane.fine * plane.a_scans
    return (row >= low) & (row < high) & (column >= low) & (column < high)


def volume_um3(truth: Truth, field_only: bool = True) -> float:
    """The volume of the union of the tubes, um^3: over the field, or over field and
    margin."""
    height = truth.height_um[in_field(truth)] if field_only else truth.height_um
    return float(height.sum(dtype=np.float64)) * truth.plane.fine_um**2


# ----------------------------------------------------------------------------
# grids
# ----------------------------------------------------------------------------
def places_read(plane: Plane, shifts: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    """The first fine row and the first fine column that every A-scan reads, (rows,
    columns) each: its own without ``shifts``; with the shift (sx, sy) of an A-scan, in
    quarters of an A-scan as the instrument writes them (its fine pixels), sx to the
    right and sy above. ``ValueError`` for
    shifts of another shape or kind, and for one that reads beyond the fine grid."""
    scans, f = plane.a_scans, plane.fine
    own = plane.margin + f * np.arange(scans, dtype=np.int64)
    if shifts is None:
        return np.repeat(own[:, None], scans, axis=1), np.repeat(own[None, :], scans, axis=0)
    given = np.asarray(shifts)
    if given.shape != (scans, scans, 2) or given.dtype.kind not in "iu":
        raise ValueError(
            f"Shifts are whole fine pixels along x and y for every A-scan, of the shape "
            f"{(scans, scans, 2)}; got {given.dtype} of the shape {given.shape}."
        )
    if f % FINE_PER_A_SCAN:
        raise ValueError("Shifts are in quarters of an A-scan; the plane cannot take them.")
    moved = given.astype(np.int64) * (f // FINE_PER_A_SCAN)
    rows, columns = own[:, None] - moved[..., 1], own[None, :] + moved[..., 0]
    if min(int(rows.min()), int(columns.min())) < 0 or (
        max(int(rows.max()), int(columns.max())) + f > plane.side
    ):
        raise ValueError("A shift reads beyond the fine grid.")
    return rows, columns


def shifts_of(shot: Any) -> list[np.ndarray]:
    """The shifts of every volume of a shot of the instrument, as its record gives them:
    for each volume one array (rows, columns, 2) of whole fine pixels along x and y."""
    return [np.asarray(volume["shift_px"]) for volume in shot.record["volumes"]]


def _readers(
    plane: Plane, shifts: np.ndarray | None
) -> list[Callable[[np.ndarray], np.ndarray]]:
    """One reader for each fine column of an A-scan, in a fixed order: it takes a map
    of the fine grid and returns its values at that fine column of every A-scan."""
    f, low = plane.fine, plane.margin
    high = low + f * plane.a_scans
    if shifts is None or not np.asarray(shifts).any():
        places_read(plane, shifts)
        return [
            (lambda fine_map, i=i, j=j: fine_map[low + i : high : f, low + j : high : f])
            for i in range(f)
            for j in range(f)
        ]
    rows, columns = places_read(plane, shifts)
    return [
        (lambda fine_map, i=i, j=j: fine_map[rows + i, columns + j])
        for i in range(f)
        for j in range(f)
    ]


def voxels(
    truth: Truth,
    first_um: float,
    step_um: float,
    count: int,
    shifts: np.ndarray | None = None,
) -> dict[str, np.ndarray]:
    """The truth on a grid of A-scans x A-scans x ``count`` depth samples of ``step_um``,
    the first of which begins ``first_um`` below the ILM; both are whole numbers of
    layers of 2.5 um. With ``shifts`` every A-scan reads where one volume of a displaced
    scan read. Arrays of the shape (count, rows, columns):

    ``lumen`` (float32) the share of the voxel's volume that is lumen; ``piece`` (int32)
    the row in the segment table of the widest piece with lumen in the voxel, -1 for
    none; ``kind`` (uint8; 0 none), ``bed`` (int8; -1 none) and ``calibre_um`` (float32,
    the lumen diameter; 0 none) of that piece; ``line`` (int32) the row of the widest
    piece whose centre line passes through the voxel, -1 for none; ``classes`` (uint16)
    the kinds and beds with lumen in the voxel; ``several`` whether more than one piece
    has lumen in it. ``outside_um3`` is the lumen over the A-scans that lies above or
    below the grid.
    """
    per, start = step_um / LAYER_UM, first_um / LAYER_UM
    if per != round(per) or per < 1 or start != round(start):
        raise ValueError(f"A depth grid is cut at whole layers of {LAYER_UM} um.")
    per, start = int(round(per)), int(round(start))
    plane, tubes = truth.plane, truth.tubes
    scans, side = plane.a_scans, plane.side
    readers = _readers(plane, shifts)
    shape = (count, scans, scans)
    none = np.iinfo(np.int32).max
    total = np.zeros(shape)
    top = np.full(shape, -1, dtype=np.int32)
    least = np.full(shape, none, dtype=np.int32)
    line = np.full(shape, -1, dtype=np.int32)
    classes = np.zeros(shape, dtype=np.uint16)
    several = np.zeros(shape, dtype=bool)
    heights = np.zeros((side, side))
    rank = np.full((side, side), -1, dtype=np.int32)
    bits = np.zeros((side, side), dtype=np.uint16)
    many = np.zeros((side, side), dtype=bool)
    on_line = np.full((side, side), -1, dtype=np.int32)
    outside = 0.0
    for number in range(truth.layers):
        sample = (truth.first_layer + number - start) // per
        some = slice(int(truth.offsets[number]), int(truth.offsets[number + 1]))
        lines = slice(int(truth.line_offsets[number]), int(truth.line_offsets[number + 1]))
        at, line_at = truth.pixel[some], truth.line_pixel[lines]
        if len(at):
            heights.reshape(-1)[at] = truth.height_um[some]
            if 0 <= sample < count:
                rank.reshape(-1)[at] = truth.rank[some]
                bits.reshape(-1)[at] = truth.classes[some]
                many.reshape(-1)[at] = truth.several[some]
                for read in readers:
                    total[sample] += read(heights)
                    found = read(rank)
                    np.maximum(top[sample], found, out=top[sample])
                    seen = np.where(found >= 0, found, none)
                    np.minimum(least[sample], seen, out=least[sample])
                    classes[sample] |= read(bits)
                    several[sample] |= read(many)
                rank.reshape(-1)[at] = -1
                bits.reshape(-1)[at] = 0
                many.reshape(-1)[at] = False
            else:
                outside += float(sum(float(read(heights).sum()) for read in readers))
            heights.reshape(-1)[at] = 0.0
        if len(line_at) and 0 <= sample < count:
            on_line.reshape(-1)[line_at] = truth.line_rank[lines]
            for read in readers:
                np.maximum(line[sample], read(on_line), out=line[sample])
            on_line.reshape(-1)[line_at] = -1
    has, has_line = top >= 0, line >= 0
    several |= has & (top != least)
    tube = truth.by_rank[np.where(has, top, 0)]
    of_line = truth.by_rank[np.where(has_line, line, 0)]
    return {
        "lumen": (total / (plane.fine**2 * step_um)).astype(np.float32),
        "piece": np.where(has, tubes.row[tube], -1).astype(np.int32),
        "kind": np.where(has, tubes.kind[tube], 0).astype(np.uint8),
        "bed": np.where(has, tubes.bed[tube], -1).astype(np.int8),
        "calibre_um": np.where(has, 2.0 * tubes.radius_um[tube], 0.0).astype(np.float32),
        "line": np.where(has_line, tubes.row[of_line], -1).astype(np.int32),
        "classes": classes,
        "several": several,
        "outside_um3": np.float64(outside * plane.fine_um**2),
    }


def layer_of(
    boundary: Callable[[str, np.ndarray, np.ndarray], np.ndarray],
    x_mm: np.ndarray,
    y_mm: np.ndarray,
    centres_um: np.ndarray,
    names: Sequence[str] = SURFACE_ORDER,
    shifts: np.ndarray | None = None,
    fine_um: float = 0.0,
) -> np.ndarray:
    """The layer of every voxel, (depths, rows, columns) as uint8: the number of the
    surfaces ``names`` that lie at or above the centre of the voxel, at the place of its
    A-scan (``x_mm`` of the columns, ``y_mm`` of the rows) or, with ``shifts``, at the
    place that the A-scan read. ``boundary(name, x, y)`` gives the depth of a surface,
    um below the ILM (``Surfaces.boundary`` of the instrument)."""
    x, y = np.meshgrid(np.asarray(x_mm, dtype=np.float64), np.asarray(y_mm, dtype=np.float64))
    if shifts is not None:
        moved = np.asarray(shifts).astype(np.float64) * (fine_um / 1000.0)
        x, y = x + moved[..., 0], y + moved[..., 1]
    centres = np.asarray(centres_um, dtype=np.float64)[:, None, None]
    layer = np.zeros((len(centres), *x.shape), dtype=np.uint8)
    for name in names:
        layer += centres >= np.asarray(boundary(name, x, y), dtype=np.float64)[None]
    return layer


def _on_grid(
    truth: Truth,
    scene: Any,
    first_um: float,
    step_um: float,
    count: int,
    shifts: np.ndarray | None,
) -> dict[str, np.ndarray]:
    grid = scene.grid
    if grid.a_scans != truth.plane.a_scans or grid.pitch_um != truth.plane.pitch_um:
        raise ValueError("The truth was not drawn on the A-scans of this scene.")
    made = voxels(truth, first_um, step_um, count, shifts)
    centres = first_um + step_um * (np.arange(count) + 0.5)
    names = [name for name in SURFACE_ORDER if _has(scene.surfaces, name)]
    made["layer"] = layer_of(
        scene.surfaces.boundary,
        grid.x_mm(),
        grid.y_mm(),
        centres,
        names,
        shifts,
        float(grid.fine_um),
    )
    made["surfaces"] = np.array(names)
    made["top_um"] = np.float64(first_um)
    made["step_um"] = np.float64(step_um)
    return made


def _has(surfaces: Any, name: str) -> bool:
    try:
        surfaces.boundary(name, np.zeros(1), np.zeros(1))
    except (ValueError, KeyError):
        return False
    return True


def model_grid(
    truth: Truth, scene: Any, shifts: np.ndarray | None = None
) -> dict[str, np.ndarray]:
    """The truth on the model's own grid: the A-scans of the scene x its depth cells of
    5 um, cell k from 5 k to 5 k + 5 um below the ILM, the first ``scene.grid.k_top``.
    The arrays of :func:`voxels`, and ``layer``."""
    grid = scene.grid
    return _on_grid(truth, scene, CELL_UM * grid.k_top, CELL_UM, int(grid.cells), shifts)


def experiment_grid(
    truth: Truth, scene: Any, shifts: np.ndarray | None = None
) -> dict[str, np.ndarray]:
    """The truth on the grid of experiment 3D-1: 304 x 304 A-scans x 16 depth samples
    of 12.5 um, sample n from 12.5 n to 12.5 n + 12.5 um below the ILM. A sample is five
    layers of 2.5 um, which is two and a half depth cells of the model: its share of
    volume is the lumen in its five layers over its height, not a mean of cells."""
    if scene.grid.a_scans != EXPERIMENT_A_SCANS:
        raise ValueError(f"The grid of the experiment has {EXPERIMENT_A_SCANS} A-scans.")
    return _on_grid(truth, scene, 0.0, EXPERIMENT_STEP_UM, EXPERIMENT_SAMPLES, shifts)


# ----------------------------------------------------------------------------
# what the instrument's own cells hold
# ----------------------------------------------------------------------------
def en_face(scene: Any) -> np.ndarray:
    """The en face share that the depth cells of the instrument hold, not drawn again:
    for every cell of the scene and every fine pixel of its fine grid (margin included)
    the share of the pixel that lies over lumen in the cell, times 255, as uint8 of the
    shape (cells, side, side). It is ``scene.cell(k).cover``."""
    grid = scene.grid
    cover = np.zeros((grid.cells, grid.side_px, grid.side_px), dtype=np.uint8)
    for number in np.flatnonzero(scene.occupied):
        cover[number] = scene.cell(int(grid.k_top + number)).cover
    return cover


def slab_cover(
    cover: np.ndarray, scene: Any, slab: str, shifts: np.ndarray | None = None
) -> np.ndarray:
    """The largest en face share over the cells of a slab on the fine pixels of the
    field, times 255 (uint8): at each fine pixel the largest cover over the cells that
    belong to the slab at its A-scan. With ``shifts`` every A-scan reads its fine
    pixels where one volume of a displaced scan read them; the cells of the slab stay
    those of the A-scan's own place, as in the instrument."""
    grid, of_slab = scene.grid, scene.slabs[slab]
    plane = Plane(int(grid.a_scans), float(grid.pitch_um))
    f, scans = plane.fine, plane.a_scans
    readers = _readers(plane, shifts)
    fine_map = np.zeros((f * scans, f * scans), dtype=np.uint8)
    for number in np.flatnonzero(scene.occupied):
        inside = of_slab.holds(int(grid.k_top + number))
        if not inside.any():
            continue
        for n, read in enumerate(readers):
            part = fine_map[n // f :: f, n % f :: f]
            np.maximum(part, np.where(inside, read(cover[number]), np.uint8(0)), out=part)
    return fine_map


def slab_label(of_volumes: Sequence[np.ndarray]) -> np.ndarray:
    """The 2D lumen label of a slab from its cover as each volume of a scan read it
    (:func:`slab_cover`): the mean over the volumes of the share of every fine pixel,
    then the mean of the sixteen fine pixels of each A-scan, in 32-bit numbers and in
    the order in which the label maker of the instrument computes them."""
    full = np.float32(255)
    if all(acquired is of_volumes[0] for acquired in of_volumes):
        share = of_volumes[0].astype(np.float32) / full
    else:
        share = np.zeros(of_volumes[0].shape, dtype=np.float32)
        for acquired in of_volumes:
            share += acquired
        share = share / (full * np.float32(len(of_volumes)))
    f = FINE_PER_A_SCAN
    scans = share.shape[0] // f
    return np.asarray(share.reshape(scans, f, scans, f).mean(axis=(-3, -1)))


def a_scan_share(cover: np.ndarray, scene: Any) -> np.ndarray:
    """The en face share of every depth cell as a share of the A-scan's pixel
    (float32, (cells, rows, columns)): the mean of its sixteen fine pixels over 255.
    Its largest value over a slab is at most the 2D label, not the label: the label
    takes the largest value on the fine pixels first."""
    grid = scene.grid
    f, scans, low = FINE_PER_A_SCAN, int(grid.a_scans), int(grid.margin_px)
    of_field = cover[:, low : low + f * scans, low : low + f * scans]
    blocks = of_field.reshape(len(cover), scans, f, scans, f).mean(axis=(2, 4))
    return (blocks / 255.0).astype(np.float32)


def classes_of(code: int) -> list[tuple[int, int]]:
    """The (kind, bed) pairs of the bits of a ``classes`` value."""
    return [(n // BEDS + 1, n % BEDS) for n in range(KINDS * BEDS) if code >> n & 1]
