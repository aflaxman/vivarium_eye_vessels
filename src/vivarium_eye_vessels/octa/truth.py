"""The truth in depth of a scene: what the network has in every voxel of a field.

A picture of the instrument is an en face projection, and its labels are maps. The
truth in depth is a volume: for every A-scan of a field and every 5 um of depth how
much of that voxel is lumen, and of which vessel. It is drawn from the tables of a
network as tubes in space, by the one rule of :mod:`~vivarium_eye_vessels.octa.tubes`,
and from nothing else: of a preset it takes the field and the number of A-scans.

    arrays = volume(nodes, segments, meta, layer_grid, centre_mm, field_mm, a_scans)
    check(arrays, segments)
    arrays["lumen"][k, i, j] / UNITS            # the share of the voxel that is lumen
    arrays["piece"][k, i, j]                    # row of the widest piece with lumen in it
    numbers = measures(nodes, segments, meta, layer_grid, arrays, centre_mm, field_mm)
    through = through_each_other(nodes, segments, meta, centre_mm, field_mm)
    rows = crossings(nodes, segments, meta, arrays)
    written = flipped(arrays)                   # as an eye is written as a left eye
    digest(written)

**The grid.** A volume has the axes (depth, row, column). Across it has the A-scans of
the field at rest: ``a_scans`` rows and as many columns, row 0 at the superior edge and
column 0 at the smallest x, so that voxel (k, i, j) lies under pixel (i, j) of a
picture that has one pixel an A-scan and did not move. Along depth it has cells of
5 um below the inner limiting membrane of the layer model, the zero of the column
``depth`` of a network: cell c holds the depths from 5 c to 5 c + 5 um, and index k of
an array is cell ``first_cell`` + k. A volume begins at cell ``FIRST_CELL`` = -4 and
has ``CELLS`` = 64 cells, to 300 um; where a lumen of a piece that can reach the field
lies above or below, it grows by blocks of ``BLOCK_CELLS`` = 16 cells until it holds
every lumen, and more than ``MOST_CELLS`` = 128 cells are refused
(:func:`depth_axis`). A voxel is a half-open box: it has its top, its superior face
and its face of smaller x. ``origin_mm`` is the place of the centre of voxel (0, 0, 0)
(its depth, its y and its x, mm in the frame of the node table) and ``step_mm`` what
one step along each axis adds, so that

    depth_mm, y_mm, x_mm = origin_mm + (k, i, j) * step_mm
    (k, i, j) = floor(((depth_mm, y_mm, x_mm) - origin_mm) / step_mm + 0.5)

also for the arrays of an eye that is written as a left eye (:func:`flipped`), whose
step along x is negative. The two lines compute in mm: for a place on a face between
two voxels, or within a last digit of one, they may give either.

**The arrays** (:func:`volume`; ``VOLUMES`` has the type, the axes, the unit or the
codes and the definition of each). ``lumen`` is the lumen of the voxel in whole units,
``UNITS`` = 20,480 to a voxel: the steps of its sample lines along the beam that lie
inside the lumen of any piece, each place counted once. ``piece`` is the row of the
widest piece with lumen in the voxel, and ``kind``, ``bed`` and ``calibre_um`` are
those of that piece; ``kinds`` and ``beds`` name every kind and bed with lumen there.
``centreline`` is the row of the widest piece whose axis passes through the voxel, and
``vessel`` the hard label: 1 where a voxel is at least half lumen or on a centre line.
``layer`` says between which of the eleven surfaces of the layer file the centre of
the voxel lies. :func:`check` holds that the arrays are of one mind.

**What is beside the truth, and is not truth.** The instrument draws every piece as a
level tube with the radius that its preset draws; its depth cells are another raster
than the true tubes. :func:`cells` gives what those cells hold over the field, on the
depth axis of the truth, with the cells of every slab, and :func:`against_cells`
counts where the two rasters part. :func:`shown` says for one scan where an A-scan
could have shown flow: where it read a signal above 0 in a depth cell before any
noise and saw looks there, in a volume that left some of the flow, which a blink does
not and a reflectance a decade below the median scan does not. Both are the
instrument's: they follow the beam, the inset, the looks and the slabs of a preset,
and a scan. :func:`displaced` counts the A-scans of a scan that read another place,
and :func:`shown_beyond` the voxels in which a scan could have shown flow in depth
cells of the instrument that the axis of the truth does not hold.

**A scan that moved.** The truth of a scene is that of the field at rest, and of no
scan. An A-scan that was displaced read the eye beside its own place: with the shift
(sx, sy) that ``shift_px`` holds for it, sx fine columns to the right of it and sy fine
rows above it, four of them to an A-scan. Under a preset with a drift of the eye nearly
every A-scan of nearly every scan did. What the picture of such a scan shows is the truth
that :func:`volume` draws with the shifts of the scan; in the truth at rest the vessel of
a pixel lies in the voxels of the place that its A-scan read.

**A left eye.** :func:`volume` gives arrays in the frame of the eye and takes the
shifts of a scan in that frame. A data set writes the volumes of an eye that is
written as a left eye turned along their columns, as its pictures are
(:func:`flipped`), and with them the shifts of a scan, whose x then has the other
sign. Whoever draws the truth of a scan that moved from the ``shift_px`` of such a
file turns the arrays of the file back first, with :func:`flipped`: given as the file
has them, the shifts draw another truth, and nothing refuses them.

**The crossings** (:func:`crossings`). The description of a network lists the places
where a drawn artery crosses a drawn vein in the plane, each with the order that the eye
planned. The order in the volume is measured: for every listed place in the field, the
pair of a drawn artery piece and a drawn vein piece whose axes cross in the plane
nearest the place, within ``CROSSING_REACH_UM`` = 2 um, gives the depth of each axis at
the crossing point, and the shallower one is on top; where the two axes have one depth
neither is, and the row of a scene counts such a crossing apart. The A-scan of a place
is the one whose half-open box holds it in the frame of the eye, counted from the other
side for the arrays of a left eye.

**The numbers of a scene** (:func:`measures`): counts of voxels and sums of units from
the arrays, and the lumen and the length of every kind and every bed drawn by itself.
"The wider has it" gives a voxel to one piece, so a sum of ``lumen`` over the voxels
of a bed is not the volume of that bed; the volume of a bed is the bed drawn alone.
One table is of the voxels as the wider has them and needs no drawing: the voxels with
lumen in every layer, of the drawn arteries and veins and of the vessels of every bed
that are not drawn (``voxels_drawn_and_beds_by_layer``). It says where a network has
lumen in a layer in which that vessel does not belong.

**Vessels through each other** (:func:`through_each_other`). A network of an eye can
have vessels whose lumens lie through each other; the truth shows them as they are, and
in a drawing two such lumens are one lumen, as at a junction. Two counts tell them on
the graph of the network, without a volume, by the rules with which the capillary beds
are measured: the pairs of pieces without a node in common whose axes cross in the plane
over the field with their lumens through each other at that point, whatever their kinds;
and the length of the vessels that are not drawn that lies inside the lumen of a drawn
artery or vein, asked in parts of ``INSIDE_PART_UM`` = 2 um, without the first stretch
of a vessel that leaves a drawn one (``FIRST_STRETCH_RADII`` = 1.2 radii of the drawn
vessel and ``FIRST_STRETCH_UM`` = 5 um along the vessels that are not drawn). Neither
counts two vessels that run inside each other without their axes crossing where neither
is drawn.

**What is refused.** ``ValueError`` names it: tables without a column that is read, a
description without its field, a layer file without one of the eleven surfaces, shifts
of another shape than the A-scans, a field at the edge of its network, a depth axis of
more than ``MOST_CELLS`` cells, and what
:func:`~vivarium_eye_vessels.octa.tubes.check_tubes` refuses, which has no depth axis
either. :func:`measures` refuses arrays that are not on the grid of the centre and the
field that it is given, and :func:`crossings` a listed place that is no finite number.
:func:`through_each_other` refuses a field at the edge of its network as a volume does,
tables without the role of a piece, and pieces about a field that it would have to ask
in more than 20 million parts or pairs of parts.
The three functions that take the arrays of a volume file from whoever read one,
:func:`measures`, :func:`crossings` and :func:`flipped`, refuse what is no such set of
arrays, by the name of the first array: what is no mapping, a missing array, an array of
another type or of other axes than ``VOLUMES`` gives it, a ``shift_px`` of another shape
than the A-scans of ``shown``. Text is no number, nor a truth value: a centre or a side
of a field that is given as text is refused, and so is a column of places or of radii
that holds text. A network holds the pieces whose middle lies in its field and margin,
so a piece just outside can reach in by half its length and its radius, and the tables
do not have it: the field of a truth has to lie inside field and margin with the widest
lumen radius and half the longest piece of the tables to spare on every side.
:func:`cells`, :func:`against_cells`, :func:`shown` and :func:`shown_beyond` refuse the
scene of a network of before the exchange format.

Lengths are um unless a name ends in ``_mm``; places are mm in the frame of the growth
engine. The module loads no Vivarium and no growth engine.
"""

from __future__ import annotations

import hashlib
import math
from collections.abc import Iterator, Mapping
from typing import Any

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

from vivarium_eye_vessels.octa import acquire, compose, raster, tubes
from vivarium_eye_vessels.octa.acquire import Shot
from vivarium_eye_vessels.octa.scene import FINE_PER_A_SCAN, Scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid
from vivarium_eye_vessels.retina import ARTERY, VEIN, interchange

# The depth axis of a volume: its first cell and the number of its cells, the cells by
# which it grows where a lumen needs it, and the most that it may have.
FIRST_CELL = -4
CELLS = 64
BLOCK_CELLS = 16
MOST_CELLS = 128
# Units of lumen to a voxel: 16 sample lines of 1,280 steps, or 64 lines of 320.
UNITS = 20480
# How far from a listed crossing the axes of its two pieces may cross, um.
CROSSING_REACH_UM = 2.0
# An end of a piece is part of it: the point at which two axes cross may lie this share
# of a piece beyond its end, which is what the rounding of a quotient can make of a
# point on a node. And two pairs of pieces whose crossing points lie this near to each
# other in their distance from a listed place, um, are at one distance from it.
_AT_AN_END = 1e-9
_ONE_DISTANCE_UM = 1e-6
# How near the lumen of a kind or of a bed in its voxels is to the volume of the union
# of its tubes, as a share: the bound that the tests hold.
VOLUME_TOLERANCE = 0.01
# The lumen for which a README says how many sample lines a tube along the beam can
# have inside it, um: about that of a capillary.
THIN_LUMEN_UM = 6.0

# Whether a vessel that is not drawn lies inside the lumen of a drawn one is asked in
# parts of its axis of at most this length in the plane, um. And the first stretch of a
# vessel that leaves a drawn one, which begins on its axis and is no fault: so many radii
# of the drawn vessel and so many um along the vessels that are not drawn.
INSIDE_PART_UM = 2.0
FIRST_STRETCH_RADII = 1.2
FIRST_STRETCH_UM = 5.0

_UM_PER_MM = 1000.0
# The two rules by which vessels that lie through each other are counted on the graph of
# a network (``through_each_other``) compute in mm. Two axes are asked whether they cross
# in parts of at most the first length in the plane, and a piece that is shorter in the
# plane than the second crosses nothing.
_CROSSING_PART_MM = 0.012
_LEAST_IN_THE_PLANE_MM = 1e-7
_PART_MM = INSIDE_PART_UM / _UM_PER_MM
_FIRST_STRETCH_MM = FIRST_STRETCH_UM / _UM_PER_MM
# The lumens at which the drawn vessels are sorted into classes, um: a part of an axis
# is held against the nearest part of a drawn vessel of each class.
_HOST_LUMENS_UM = (15.0, 25.0, 40.0, 70.0, 120.0)
# How far the way along the vessels that are not drawn is followed from a drawn vessel,
# mm; and no vessel between two nodes is taken to have no length: so many mm are added
# to each.
_FOLLOWED_MM = 0.5
_NO_VESSEL_OF_NO_LENGTH_MM = 1e-9
# What the two rules look at at the most: the parts of 2 um of all pieces about a
# field, which is 40 m of vessel, and the pairs of parts of 12 um that lie near enough
# to cross. A field of 6 mm of an eye has less than a tenth of either. And how many
# parts, or pairs, are looked at at a time.
_MOST_PARTS = 20_000_000
_MOST_PAIRS = 20_000_000
_AT_A_TIME = 1_000_000
# The largest shift of an A-scan that a file of a scan holds, fine pixels.
_MOST_SHIFT_PX = 127
# A plane of one A-scan: the door of the tubes asks for one, and the pieces of a
# network are held to it also where no A-scan is asked for.
_ONE_A_SCAN = tubes.Plane(1, 1, 10.0, 4)
_KIND_NAMES = interchange.KIND_NAMES
_BEDS = (*interchange.BEDS, interchange.CONNECTING)
_NODE_COLUMNS = ("x", "y", "depth")
_SEGMENT_COLUMNS = ("a", "b", "radius", "kind", "bed")
# The surfaces of a layer file from the inside, by the names under which the
# instrument reads them: a voxel is in layer n when n of them lie at or above its centre.
_SURFACES = (
    "ILM",
    "NFL_GCL",
    "GCL_IPL",
    "IPL_INL",
    "INL_OPL",
    "OPL_ONL",
    "HFL_ONL",
    "ELM",
    "EZ",
    "RPE",
    "BM",
)
_LAYERS = (
    (0, "above z_ilm"),
    (1, "z_ilm to z_nfl_gcl: the nerve fibre layer"),
    (2, "to z_gcl_ipl: the ganglion cell layer"),
    (3, "to z_ipl_inl: the inner plexiform layer"),
    (4, "to z_inl_opl: the inner nuclear layer"),
    (5, "to z_opl_onl: the outer plexiform layer"),
    (6, "to z_hfl_onl"),
    (7, "to z_elm"),
    (8, "to z_ez"),
    (9, "to z_rpe"),
    (10, "to z_bm"),
    (11, "below z_bm"),
)
_KIND_CODES = tuple((kind, name) for kind, name in _KIND_NAMES.items())
_BED_CODES = (
    (0, "nerve fibre layer"),
    (1, "superficial"),
    (2, "intermediate"),
    (3, "deep"),
    (4, "between beds"),
)
_AS_PIECE = "as `piece`"
_WIDEST = "the larger lumen radius; among equals the earlier row"
_VOLUME_AXES = ("depth", "row", "column")
_VOLUME_SHAPE = ("cells", "a_scans", "a_scans")


def _entry(
    dtype: str,
    axes: tuple[str, ...],
    shape: tuple[str | int, ...],
    unit: str,
    definition: str,
    none: int | None = None,
    several: str = "",
    codes: tuple[tuple[int, str], ...] = (),
) -> dict[str, Any]:
    """One entry of ``VOLUMES``."""
    return {
        "dtype": dtype,
        "axes": axes,
        "shape": shape,
        "unit": unit,
        "codes": codes,
        "none": none,
        "several": several,
        "definition": definition,
    }


def _of_voxels(
    dtype: str,
    unit: str,
    definition: str,
    none: int | None,
    several: str,
    codes: tuple[tuple[int, str], ...] = (),
) -> dict[str, Any]:
    """The entry of an array of a truth file that has a value for every voxel."""
    return _entry(dtype, _VOLUME_AXES, _VOLUME_SHAPE, unit, definition, none, several, codes)


_FIRST_CELL_ENTRY = _entry(
    "int64",
    (),
    (1,),
    "",
    "The instrument's number of the first depth cell of the file: index k along depth "
    f"is the cell first_cell + k, which holds the depths from {raster.DZ_UM:g} "
    "(first_cell + k) um below the inner limiting membrane.",
)

# For every array of a volume file, by the folder of the file and the name of the
# array: its type, its axes and its shape (in the numbers of the row of its scene),
# its unit, its codes, the value without a vessel (None where every voxel has one, or
# where the array has no voxels), what stands in a voxel that several pieces claim, and
# its definition. In a name ``<slab>`` stands for the name of a slab of the preset.
VOLUMES: dict[str, dict[str, dict[str, Any]]] = {
    "truth": {
        "lumen": _of_voxels(
            "uint16",
            f"units; the share is `lumen / {UNITS}`",
            "The part of the voxel that lies inside the lumen of any piece: the steps "
            "of its sample lines that do, each place counted once. A lumen of less "
            "than one step on every line can be 0.",
            0,
            "the union: counted once",
        ),
        "vessel": _of_voxels(
            "uint8",
            "0, 1",
            f"The hard label of the data set: 1 where `lumen >= {UNITS // 2}` (half of "
            f"the {UNITS:,} units of a voxel) or a centre line passes (`centreline >= "
            "0`).",
            0,
            "either makes it 1",
        ),
        "piece": _of_voxels(
            "int32",
            "row of `networks/<prefix>_segments.parquet`",
            "The widest piece with lumen in the voxel. It follows the sample lines, not "
            "the box: a piece whose lumen reaches the voxel between its lines is not "
            "named.",
            -1,
            _WIDEST,
        ),
        "kind": _of_voxels(
            "uint8", "code", "The kind of `piece`.", 0, _AS_PIECE, _KIND_CODES
        ),
        "bed": _of_voxels(
            "int8",
            "code",
            "The bed of `piece`. Every drawn artery and vein has bed 1, wherever it "
            "lies: the role table of the exchange format says so. Bed 1 is therefore "
            'not "the superficial capillaries".',
            -1,
            _AS_PIECE,
            _BED_CODES,
        ),
        "calibre_um": _of_voxels(
            "float32",
            "um",
            "The lumen diameter of `piece`: `float32(2.0 * (radius * 1000.0))` of its "
            "row.",
            0,
            _AS_PIECE,
        ),
        "centreline": _of_voxels(
            "int32",
            "row of the segment table",
            "The widest piece whose axis passes through the voxel. A voxel that an "
            "axis only touches at an edge may be marked.",
            -1,
            _WIDEST,
        ),
        "kinds": _of_voxels(
            "uint8",
            "bits",
            "Every kind that has lumen in the voxel.",
            0,
            "all are named",
            ((1, "artery"), (2, "vein"), (4, "capillary")),
        ),
        "beds": _of_voxels(
            "uint8",
            "bit `1 << bed`",
            "Every bed that has lumen in the voxel; the bit of bed 1 also for every "
            "drawn artery and vein.",
            0,
            "all are named",
        ),
        "layer": _of_voxels(
            "uint8",
            "code",
            "How many of the eleven surfaces of the layer file lie at or above the "
            "centre of the voxel, at the centre of its A-scan.",
            None,
            "does not depend on pieces",
            _LAYERS,
        ),
        "origin_mm": _entry(
            "float64",
            (),
            (3,),
            "mm",
            "The place of the centre of voxel (0, 0, 0): its depth, its y and its x, in "
            "the frame of the node table of the network.",
        ),
        "step_mm": _entry(
            "float64",
            (),
            (3,),
            "mm",
            "What one step along each axis adds to the depth, to y (negative: rows run "
            "from superior down) and to x (negative in an eye that is written as a "
            "left eye). The centre of voxel (k, i, j) lies at `origin_mm + (k, i, j) * "
            "step_mm`, and a place lies in the voxel `floor((place - origin_mm) / "
            "step_mm + 0.5)`. The two lines compute in mm: for a place on a face "
            "between two voxels, or within a last digit of one, they may give either "
            "neighbour.",
        ),
        "first_cell": _FIRST_CELL_ENTRY,
        "lines": _entry(
            "int64",
            (),
            (1,),
            "",
            "The sample lines along one side of an A-scan.",
        ),
    },
    "cells": {
        "cover": _entry(
            "uint8",
            ("depth", "fine row", "fine column"),
            ("cells", f"{FINE_PER_A_SCAN} a_scans", f"{FINE_PER_A_SCAN} a_scans"),
            f"share x {raster.COVER_FULL}",
            "The share of the fine pixel that lies over lumen in the depth cell, as "
            "the instrument draws it: level tubes, the radius that the preset draws. "
            "Where pieces overlap the larger value stands.",
            0,
        ),
        "slab_first_<slab>": _entry(
            "int16",
            ("row", "column"),
            ("a_scans", "a_scans"),
            "index along depth",
            "The first depth cell of the slab at the A-scan: index n belongs when "
            "first <= n < end; cut to the cells of the file.",
        ),
        "slab_end_<slab>": _entry(
            "int16",
            ("row", "column"),
            ("a_scans", "a_scans"),
            "index along depth",
            "The first depth cell below the slab at the A-scan: index n belongs when "
            "first <= n < end; cut to the cells of the file.",
        ),
        "first_cell": _FIRST_CELL_ENTRY,
    },
    "shown": {
        "shown": _entry(
            "uint8",
            _VOLUME_AXES,
            _VOLUME_SHAPE,
            "0, 1",
            "1 where, in at least one volume of the scan, the A-scan read a signal "
            "above 0 without noise in the depth cell, saw looks above 0 there, and the "
            "volume left some of its flow: no blink took its B-scan and the "
            "reflectance did not take the flow to nothing. 0 in a cell that the scene "
            "does not hold. A depth cell of the instrument outside the cells of the "
            "file is not in it: where a scan read flow there, the row of the scan "
            "counts the voxels (`voxels_shown_outside_axis`).",
            0,
        ),
        "shift_px": _entry(
            "int8",
            ("volume", "row", "column", "x and y"),
            ("volumes", "a_scans", "a_scans", 2),
            "whole fine pixels",
            "Where each A-scan read: at the fine columns C + x and the fine rows R - y "
            "of its own fine pixels (R, C), in the frame of the picture as written. "
            f"Where C + x or R - y lies outside 0 to {FINE_PER_A_SCAN} `a_scans` - 1, "
            "it read beside the field, which no file holds. For an eye that is written "
            "as it is, that is the frame of the eye, in which the network lies: x "
            "towards greater x and y towards superior. For an eye that is written as a "
            "left eye (`mirrored`) the columns are turned round and the x of every "
            "shift has the other sign than in the eye: `truth.flipped` of the arrays "
            "of the file gives the shifts in the frame of the eye, which is the frame "
            "in which `truth.volume` takes shifts.",
        ),
        "first_cell": _FIRST_CELL_ENTRY,
    },
}


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
def _columns(table: Any, name: str, columns: tuple[str, ...]) -> None:
    """Refuse what is no table, and a table without one of the columns that are read."""
    if not isinstance(table, pd.DataFrame):
        raise ValueError(
            f"The {name} of a network are a pandas DataFrame; got a value of the type "
            f"{type(table).__name__}."
        )
    missing = [column for column in columns if column not in table.columns]
    if missing:
        raise ValueError(
            f"The {name} of the network lack the column {missing[0]!r}: the truth in "
            f"depth reads {list(columns)} of them."
        )


def _number(value: Any) -> float:
    """A number as a 64-bit number; text, bytes and a truth value are none, and are NaN."""
    if isinstance(value, (str, bytes, bool, np.bool_)):
        return math.nan
    try:
        return float(value)
    except (TypeError, ValueError):
        return math.nan


def _pattern(centre_mm: Any, field_mm: Any, a_scans: Any) -> tuple[float, float, float, int]:
    """The centre of a field, its side and its A-scans as numbers, or a ``ValueError``
    that names what is none. Text is no number, also where it spells one."""
    try:
        centre_x, centre_y = (_number(value) for value in centre_mm)
    except (TypeError, ValueError):
        raise ValueError(
            f"centre_mm is the centre of a field, x and y in mm; got {centre_mm!r}."
        ) from None
    side = _number(field_mm)
    if not (math.isfinite(centre_x) and math.isfinite(centre_y)):
        raise ValueError(
            f"centre_mm is the centre of a field, x and y in mm; got {centre_mm!r}."
        )
    if not 0.0 < side < math.inf:
        raise ValueError(f"field_mm is the side of a field, above 0 mm; got {field_mm!r}.")
    whole = isinstance(a_scans, (int, np.integer)) and not isinstance(a_scans, bool)
    if not whole or a_scans < 1:
        raise ValueError(
            f"a_scans is the number of A-scans along a side of the field, 1 or more; "
            f"got {a_scans!r}."
        )
    return centre_x, centre_y, side, int(a_scans)


def _hold_numbers(table: pd.DataFrame, name: str, columns: tuple[str, ...]) -> None:
    """Refuse a table in which one of these columns holds no numbers, by its name."""
    for column in columns:
        kind = getattr(table[column].dtype, "kind", "O")
        if kind not in "fiu":
            raise ValueError(
                f"The column {column!r} of the {name} of the network holds numbers; it "
                f"is of the type {table[column].dtype}."
            )


def _joined(
    nodes: pd.DataFrame, segments: pd.DataFrame, columns: tuple[str, ...]
) -> np.ndarray:
    """The rows of the two nodes of every piece, (pieces, 2), of tables that have the
    columns that are read, with numbers where places and radii are read."""
    _columns(nodes, "nodes", _NODE_COLUMNS)
    _columns(segments, "segments", columns)
    _hold_numbers(nodes, "nodes", _NODE_COLUMNS)
    _hold_numbers(segments, "segments", ("radius",))
    joined = segments[["a", "b"]].to_numpy()
    if joined.dtype.kind not in "iu":
        raise ValueError(
            "The columns 'a' and 'b' of the segments hold the rows of the two nodes of "
            f"a piece, whole numbers; they are of the type {joined.dtype}."
        )
    astray = np.flatnonzero(((joined < 0) | (joined >= len(nodes))).any(axis=1))
    if len(astray):
        row = int(astray[0])
        raise ValueError(
            f"Row {row} of the segments joins the nodes {joined[row].tolist()}; the node "
            f"table has the rows 0 to {len(nodes) - 1}."
        )
    return joined


def _ends_um(
    nodes: pd.DataFrame, segments: pd.DataFrame, centre_x: float, centre_y: float, side: float
) -> tuple[np.ndarray, np.ndarray]:
    """The two ends of every piece of the tables in the places of a plane over the field
    (x from its edge of smallest x, y from its superior edge, depth, um), of the shape
    (pieces, 2, 3), and the lumen radius of every piece, um."""
    joined = _joined(nodes, segments, _SEGMENT_COLUMNS)
    left = centre_x - side / 2.0
    top = centre_y + side / 2.0
    with np.errstate(under="ignore"):
        x = (nodes["x"].to_numpy(dtype=np.float64) - left) * _UM_PER_MM
        y = (top - nodes["y"].to_numpy(dtype=np.float64)) * _UM_PER_MM
        z = nodes["depth"].to_numpy(dtype=np.float64) * _UM_PER_MM
        radius = segments["radius"].to_numpy(dtype=np.float64) * _UM_PER_MM
    place = np.column_stack([x, y, z])
    return place[joined], radius


def _tubes(
    nodes: pd.DataFrame, segments: pd.DataFrame, centre_x: float, centre_y: float, side: float
) -> tubes.Tubes:
    """Every piece of the segment table as a tube over a field, under its row."""
    ends, radius = _ends_um(nodes, segments, centre_x, centre_y, side)
    return tubes.Tubes(
        ends_um=ends,
        radius_um=radius,
        kind=segments["kind"].to_numpy(),
        bed=segments["bed"].to_numpy(),
        row=np.arange(len(segments), dtype=np.int64),
    )


def _field_of_network(meta: Any) -> tuple[float, float, float]:
    """The centre of field and margin of a network and half their side, mm, from its
    description."""
    field = meta.get("field") if isinstance(meta, Mapping) else None
    try:
        centre_x, centre_y = (float(value) for value in field["centre"])
        held = float(field["side"]) / 2.0 + float(field["margin"])
    except (KeyError, TypeError, ValueError):
        raise ValueError(
            "The description of the network lacks its 'field' with 'centre' (x and y), "
            "'side' and 'margin' in mm: without it nothing says whether the tables hold "
            "every piece that can reach the field of the truth."
        ) from None
    if not all(math.isfinite(value) for value in (centre_x, centre_y, held)):
        raise ValueError(
            "The 'field' of the description of the network is not finite: 'centre', "
            f"'side' and 'margin' are {field['centre']!r}, {field['side']!r} and "
            f"{field['margin']!r}."
        )
    return centre_x, centre_y, held


def _check_edge(
    meta: Any,
    pattern: tuple[float, float, float, int],
    ends: np.ndarray,
    radius: np.ndarray,
    beside_um: float,
) -> None:
    """Refuse a field at the edge of its network: one that does not lie inside field
    and margin with the widest lumen radius and half the longest piece of the tables
    to spare on every side, and with ``beside_um`` more, as far as a displaced A-scan
    reads beside the field."""
    centre_x, centre_y, side, _ = pattern
    of_x, of_y, held = _field_of_network(meta)
    widest = longest = 0.0
    if len(radius):
        with np.errstate(under="ignore"):
            along = ends[:, 1, :] - ends[:, 0, :]
            length = np.sqrt(
                (along[:, 0] * along[:, 0] + along[:, 1] * along[:, 1])
                + along[:, 2] * along[:, 2]
            )
        widest, longest = float(radius.max()), float(length.max())
    spare_um = widest + longest / 2.0 + beside_um
    sides = (
        ("smaller x", (centre_x - side / 2.0) - (of_x - held)),
        ("greater x", (of_x + held) - (centre_x + side / 2.0)),
        ("smaller y (inferior)", (centre_y - side / 2.0) - (of_y - held)),
        ("greater y (superior)", (of_y + held) - (centre_y + side / 2.0)),
    )
    for name, room_mm in sides:
        if not room_mm * _UM_PER_MM >= spare_um:
            more = f" and {beside_um:g} um for the shifts" if beside_um else ""
            raise ValueError(
                f"The field of {side:g} mm about ({centre_x:g}, {centre_y:g}) lies at "
                f"the edge of its network on the side of {name}: field and margin of "
                f"the network end {room_mm * _UM_PER_MM:.1f} um beyond it, and the "
                f"truth needs {spare_um:.1f} um to spare: the widest lumen radius of "
                f"the tables ({widest:.1f} um) and half of their longest piece of "
                f"{longest:.1f} um{more}. A piece whose middle lies outside field "
                "and margin is not in the tables and could reach into the field."
            )


def _surfaces_of(layer_grid: Any) -> Any:
    """The eleven surfaces of a layer file as the instrument reads them."""
    if not isinstance(layer_grid, Mapping):
        raise ValueError(
            "A layer grid is a dict of arrays; this one is of the type "
            f"{type(layer_grid).__name__}."
        )
    missing = [array for array in interchange.SURFACES if array not in layer_grid]
    if missing:
        raise ValueError(
            f"The layer grid lacks {missing}: the layer of a voxel is counted among the "
            f"eleven surfaces of the exchange format, {list(interchange.SURFACES)}. A "
            "network of before the format has fewer and gets no truth in depth."
        )
    return from_layer_grid(layer_grid)


def _largest_shift(shifts: Any, a_scans: int) -> int:
    """The largest shift of an A-scan along an axis, fine pixels: 0 without shifts."""
    if shifts is None:
        return 0
    given = np.asarray(shifts)
    shape = (a_scans, a_scans, 2)
    if given.shape != shape or given.dtype.kind not in "iu":
        raise ValueError(
            "shifts are those of one volume of a scan: whole fine pixels along x and "
            f"along y for every A-scan, of the shape {shape}; got an array of the type "
            f"{given.dtype} and the shape {given.shape}."
        )
    return int(np.abs(given.astype(np.int64)).max()) if given.size else 0


def _refuse_legacy(scene: Any, what: str) -> None:
    """Refuse what is no scene, and the scene of a network of before the exchange
    format, before an array is made."""
    if not isinstance(scene, Scene):
        raise ValueError(
            f"{what} are those of a Scene (scene.build_scene); got a value of the type "
            f"{type(scene).__name__}."
        )
    if scene.legacy:
        raise ValueError(
            f"{what} are not made for the scene of a network of before the exchange "
            "format (its description says 'legacy'): such a network has no layer file "
            "of eleven surfaces and gets no truth in depth, so there is no depth axis "
            "to lay them on."
        )


_FILES = {"truth": "a truth file", "cells": "a cells file", "shown": "a file of a scan"}


def _not_of_a_file(folder: str, name: str, what: str) -> ValueError:
    """What is said of arrays that are not those of a volume file, by the first array
    that is not."""
    return ValueError(f"The arrays are not those of {_FILES[folder]}: {name!r} {what}.")


def _held(arrays: Any, folder: str, read: tuple[str, ...] = ()) -> dict[str, dict[str, Any]]:
    """Refuse what is no set of arrays of a volume file of one of the folders of
    ``VOLUMES``, by the name of the first array that is not: what is no mapping, a
    missing array, an array of another type than its entry gives, an array of other
    axes, and volume arrays of two shapes. With ``read``, only the arrays of those
    names are held; without, every array of the file has to be there, and no other.
    Returned is the entry of ``VOLUMES`` for every array that was held, by its name."""
    if not isinstance(arrays, Mapping):
        raise ValueError(
            f"The arrays of {_FILES[folder]} are a mapping from their names to the "
            f"arrays, as numpy.load reads the file; got a value of the type "
            f"{type(arrays).__name__}."
        )
    entries = VOLUMES[folder]
    asked = read or tuple(name for name in entries if "<slab>" not in name)
    for name in asked:
        if name not in arrays:
            raise _not_of_a_file(folder, name, "is missing")
    shared: dict[tuple[str, ...], tuple[int, ...]] = {}
    held = {}
    for name in asked if read else arrays:
        entry = _entry_of(folder, name)
        if entry is None:
            raise ValueError(
                f"VOLUMES[{folder!r}] describes no array {name!r}: its arrays are "
                f"{list(entries)}."
            )
        held[name] = entry
        array = arrays[name]
        if not isinstance(array, np.ndarray) or array.dtype != np.dtype(entry["dtype"]):
            raise _not_of_a_file(
                folder, name, f"is not an array of the type {entry['dtype']}"
            )
        axes = entry["axes"]
        if not axes and array.shape != tuple(entry["shape"]):
            raise _not_of_a_file(
                folder, name, f"has the shape {array.shape}, not {tuple(entry['shape'])}"
            )
        if axes and array.ndim != len(axes):
            raise _not_of_a_file(
                folder,
                name,
                f"has {array.ndim} axes (the shape {array.shape}), not the "
                f"{len(axes)} of {', '.join(axes)}",
            )
        if axes and shared.setdefault(axes, array.shape) != array.shape:
            raise _not_of_a_file(
                folder,
                name,
                f"has the shape {array.shape}, and the arrays over ({', '.join(axes)}) "
                f"before it the shape {shared[axes]}",
            )
    if folder == "truth" and "lumen" in asked:
        _, rows, columns = arrays["lumen"].shape
        if rows != columns:
            raise _not_of_a_file(
                folder,
                "lumen",
                f"has {rows} rows and {columns} columns, and a field has as many A-scans "
                "along either side",
            )
    if folder == "shown" and {"shown", "shift_px"} <= set(asked):
        of_shifts = (*arrays["shown"].shape[1:], 2)
        if arrays["shift_px"].shape[1:] != of_shifts or not len(arrays["shift_px"]):
            raise _not_of_a_file(
                folder,
                "shift_px",
                f"has the shape {arrays['shift_px'].shape}, not (volumes, "
                f"{', '.join(str(side) for side in of_shifts)}): x and y for every A-scan "
                "of `shown` in every volume",
            )
    return held


def _axis_numbers(first_cell: Any, cells: Any) -> tuple[int, int]:
    """The first cell and the number of cells of a depth axis as whole numbers."""
    for name, value in (("first_cell", first_cell), ("cells", cells)):
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)):
            raise ValueError(f"{name} of a depth axis is a whole number; got {value!r}.")
    if not 1 <= cells <= MOST_CELLS:
        raise ValueError(
            f"A depth axis has 1 to MOST_CELLS = {MOST_CELLS} cells; got {cells!r}."
        )
    return int(first_cell), int(cells)


# ----------------------------------------------------------------------------
# the grid
# ----------------------------------------------------------------------------
def _reach_of_axis(
    ends: np.ndarray, radius: np.ndarray, field_um: float, beside_um: float
) -> tuple[int, int]:
    """The first cell and the number of cells of the depth axis that holds the lumen
    of every piece that can reach a field, or a place ``beside_um`` beside it."""
    first, last = FIRST_CELL, FIRST_CELL + CELLS
    drawn = radius > 0.0
    for axis in (0, 1):
        low = np.minimum(ends[:, 0, axis], ends[:, 1, axis]) - radius
        high = np.maximum(ends[:, 0, axis], ends[:, 1, axis]) + radius
        drawn &= (high >= 0.0 - beside_um) & (low <= field_um + beside_um)
    if not drawn.any():
        return first, last - first
    top = float((np.minimum(ends[drawn, 0, 2], ends[drawn, 1, 2]) - radius[drawn]).min())
    bottom = float((np.maximum(ends[drawn, 0, 2], ends[drawn, 1, 2]) + radius[drawn]).max())
    step = raster.DZ_UM
    above = max(0, math.ceil((step * first - top) / (step * BLOCK_CELLS)))
    below = max(0, math.ceil((bottom - step * last) / (step * BLOCK_CELLS)))
    first, last = first - BLOCK_CELLS * above, last + BLOCK_CELLS * below
    if last - first > MOST_CELLS:
        raise ValueError(
            f"The depth axis of the truth would need {last - first} cells of {step:g} um "
            f"for lumens that reach from {top:.1f} to {bottom:.1f} um below the inner "
            f"limiting membrane; a volume has MOST_CELLS = {MOST_CELLS} at most. Depths "
            "or radii of the network that are not in mm?"
        )
    return first, last - first


def depth_axis(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    centre_mm: tuple[float, float],
    field_mm: float,
) -> tuple[int, int]:
    """The depth axis of the truth of a field: its first cell and the number of its
    cells.

    The standard axis begins at cell ``FIRST_CELL`` = -4, 20 um above the inner limiting
    membrane, and has ``CELLS`` = 64 cells, to 300 um. Where the lumen of a piece that
    can reach the field (its box, grown by its lumen radius, meets the field) lies
    above or below, by the depths of its two nodes less or plus its radius, the axis
    grows by blocks of ``BLOCK_CELLS`` = 16 cells, upward or downward, until it holds
    every such lumen. ``ValueError`` is raised for more than ``MOST_CELLS`` = 128
    cells, with the depth that asks for them, for tables without a column that is
    read, and for pieces that cannot be drawn as tubes, by the row of the first (a
    place or a radius that is not finite, a radius below 0, a kind or a bed that the
    format does not have): what :func:`volume` refuses of the tables has no axis.
    """
    centre_x, centre_y, side, _ = _pattern(centre_mm, field_mm, 1)
    pieces = _tubes(nodes, segments, centre_x, centre_y, side)
    tubes.check_tubes(pieces, _ONE_A_SCAN)
    return _reach_of_axis(pieces.ends_um, pieces.radius_um, side * _UM_PER_MM, 0.0)


def tubes_of(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    centre_mm: tuple[float, float],
    field_mm: float,
    a_scans: int,
) -> tuple[tubes.Tubes, tubes.Plane]:
    """The pieces of a network as the tubes of a field, and the plane of its A-scans.

    This is the one place where the numbers of the tables become those of the rule,
    in 64-bit numbers and by these operations: with ``left = centre_x - field_mm /
    2.0``, ``top = centre_y + field_mm / 2.0`` and ``pitch_um = field_mm * 1000.0 /
    a_scans``, an end of a piece is ``((x - left) * 1000.0, (top - y) * 1000.0, depth
    * 1000.0)`` and its radius ``radius * 1000.0``, from the columns of the two
    tables. Every piece of the segment table is a tube, under its row; the plane has
    the sample lines of :func:`~vivarium_eye_vessels.octa.tubes.lines_per_a_scan` for
    its pitch, and a pitch above 20 um is refused there.
    """
    centre_x, centre_y, side, scans = _pattern(centre_mm, field_mm, a_scans)
    pieces = _tubes(nodes, segments, centre_x, centre_y, side)
    pitch_um = side * _UM_PER_MM / scans
    plane = tubes.Plane(scans, scans, pitch_um, tubes.lines_per_a_scan(pitch_um))
    return pieces, plane


# ----------------------------------------------------------------------------
# the truth of a scene
# ----------------------------------------------------------------------------
def _grid_numbers(
    pattern: tuple[float, float, float, int], first_cell: int
) -> tuple[np.ndarray, np.ndarray]:
    """``origin_mm`` and ``step_mm`` of the arrays of a field in the frame of the eye:
    the place of the centre of voxel (0, 0, 0) and what one step along each axis adds."""
    centre_x, centre_y, side, scans = pattern
    pitch_mm = side / scans
    step_mm = np.array([raster.DZ_UM / _UM_PER_MM, 0.0 - pitch_mm, pitch_mm])
    origin_mm = np.array(
        [
            (raster.DZ_UM * first_cell + raster.DZ_UM / 2.0) / _UM_PER_MM,
            (centre_y + side / 2.0) - pitch_mm / 2.0,
            (centre_x - side / 2.0) + pitch_mm / 2.0,
        ]
    )
    return origin_mm, step_mm


def _as_left_eye(
    origin_mm: np.ndarray, step_mm: np.ndarray, columns: int
) -> tuple[np.ndarray, np.ndarray]:
    """``origin_mm`` and ``step_mm`` of arrays whose columns are turned round: the
    centre of the last column, and a step along x of the other sign."""
    origin, step = np.array(origin_mm), np.array(step_mm)
    origin[2] = origin[2] + (columns - 1) * step[2]
    step[2] = 0.0 - step[2]
    return origin, step


def _layer(
    layer_grid: Mapping[str, np.ndarray],
    origin_mm: np.ndarray,
    step_mm: np.ndarray,
    shape: tuple[int, int, int],
    first_cell: int,
) -> np.ndarray:
    """For every voxel how many of the eleven surfaces lie at or above its centre, at
    the centre of its A-scan."""
    surfaces = _surfaces_of(layer_grid)
    cells, rows, columns = shape
    y = origin_mm[1] + np.arange(rows) * step_mm[1]
    x = origin_mm[2] + np.arange(columns) * step_mm[2]
    centre_um = raster.DZ_UM * (first_cell + np.arange(cells)) + raster.DZ_UM / 2.0
    layer = np.zeros(shape, dtype=np.uint8)
    for name in _SURFACES:
        try:
            surface_um = surfaces.boundary(name, x[None, :], y[:, None])
        except ValueError as error:
            raise ValueError(
                f"The layer of a voxel cannot be read from the layer grid. {error}"
            ) from error
        layer += surface_um[None, :, :] <= centre_um[:, None, None]
    return layer


def _of_piece(piece: np.ndarray, values: np.ndarray, none: Any) -> np.ndarray:
    """A value of the piece that has each voxel, and ``none`` where no piece has it."""
    made = np.full(piece.shape, none, dtype=values.dtype)
    if not len(values):
        return made
    for plane, holder in zip(made, piece):
        plane[...] = np.where(holder >= 0, values[np.maximum(holder, 0)], none)
    return made


def volume(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: Mapping[str, Any],
    layer_grid: Mapping[str, np.ndarray],
    centre_mm: tuple[float, float],
    field_mm: float,
    a_scans: int,
    shifts: np.ndarray | None = None,
) -> dict[str, np.ndarray]:
    """The truth in depth of a field: the arrays of a truth file, in the frame of the
    eye.

    ``nodes``, ``segments``, ``meta`` and ``layer_grid`` are the tables, the
    description and the layer grid of a network of the exchange format, as
    ``retina.interchange.load`` returns them. ``centre_mm`` is the centre of the field
    (x, y), ``field_mm`` its side and ``a_scans`` the number of A-scans along it:
    nothing else of a preset is read. The arrays are those of ``VOLUMES["truth"]``:
    ``lumen``, ``vessel``, ``piece``, ``kind``, ``bed``, ``calibre_um``,
    ``centreline``, ``kinds``, ``beds`` and ``layer`` over (depth, row, column), on the
    depth axis of :func:`depth_axis`, and ``origin_mm``, ``step_mm``, ``first_cell``
    and ``lines``. The same arguments give the same arrays.

    With ``shifts``, the shift of every A-scan in one volume of a scan that moved
    (whole fine pixels along x and along y, of the shape (rows, columns, 2), as the
    record of a shot has it), the voxels of an A-scan hold what lies where the A-scan
    read: the truth as that volume read it. ``layer`` and the grid numbers stay those
    of the A-scan's own place, and the depth axis holds the lumens of every place that
    a displaced A-scan can read. The shifts stand in the frame of the eye, as the
    arrays that are returned do. ``shift_px`` of the file of a scan stands in the frame
    of the picture as written: for an eye that is written as it is, that is the frame
    of the eye, and one volume of it is taken as it is; for an eye that is written as
    a left eye, :func:`flipped` of the arrays of the file gives the shifts of the eye
    (its columns turned back, the x of a shift with its sign back), and
    :func:`flipped` of what is drawn lies under ``shown`` of the file. Given as such a
    file has them, the shifts of a left eye draw another truth than the scan read, and
    nothing here can tell: the two are shifts of one shape.

    ``ValueError`` names what is refused: tables without a column that is read, a
    description without its ``field``, a layer grid without one of the eleven
    surfaces, shifts of another shape than the A-scans, a pitch above 20 um and what
    else cannot be drawn as tubes (a place that is not finite, a radius below 0), a depth
    axis of more than ``MOST_CELLS`` cells, and a field at the edge of its network:
    one that does not lie inside field and margin of the network with the widest lumen
    radius and half the longest piece of the tables to spare on every side (and the
    largest shift more), because a piece whose middle lies just outside is not in the
    tables and could reach in.
    """
    pattern = _pattern(centre_mm, field_mm, a_scans)
    _, _, side, scans = pattern
    pieces, plane = tubes_of(nodes, segments, centre_mm, field_mm, a_scans)
    tubes.check_tubes(pieces, plane)
    _surfaces_of(layer_grid)
    beside_um = _largest_shift(shifts, scans) * plane.pitch_um / FINE_PER_A_SCAN
    _check_edge(meta, pattern, pieces.ends_um, pieces.radius_um, beside_um)
    first_cell, cells = _reach_of_axis(
        pieces.ends_um, pieces.radius_um, side * _UM_PER_MM, beside_um
    )
    made = tubes.shares(
        pieces, plane, raster.DZ_UM * first_cell, raster.DZ_UM, cells, shifts=shifts
    )
    lumen, piece, centreline = made["lumen"], made["piece"], made["centreline"]
    origin_mm, step_mm = _grid_numbers(pattern, first_cell)
    with np.errstate(under="ignore"):
        calibre_um = (2.0 * pieces.radius_um).astype(np.float32)
    return {
        "lumen": lumen,
        "vessel": ((lumen >= UNITS // 2) | (centreline >= 0)).astype(np.uint8),
        "piece": piece,
        "kind": _of_piece(piece, pieces.kind.astype(np.uint8), 0),
        "bed": _of_piece(piece, pieces.bed.astype(np.int8), -1),
        "calibre_um": _of_piece(piece, calibre_um, 0.0),
        "centreline": centreline,
        "kinds": made["kinds"],
        "beds": made["beds"],
        "layer": _layer(layer_grid, origin_mm, step_mm, lumen.shape, first_cell),
        "origin_mm": origin_mm,
        "step_mm": step_mm,
        "first_cell": np.array([first_cell], dtype=np.int64),
        "lines": np.array([plane.lines], dtype=np.int64),
    }


def _refuse(name: str, what: str) -> None:
    raise ValueError(f"The arrays are not those of a truth file: {name!r} {what}.")


def check(arrays: Mapping[str, np.ndarray], segments: pd.DataFrame) -> None:
    """Raise ``ValueError`` unless the arrays of a truth file are of one mind, with
    the name of the first array that is not.

    Held are: the names, the types and the shapes of ``VOLUMES["truth"]``; that
    ``lumen > 0``, ``piece >= 0``, ``kind > 0``, ``bed >= 0``, ``calibre_um > 0``,
    ``kinds > 0`` and ``beds > 0`` hold in the same voxels; that ``kind``, ``bed`` and
    ``calibre_um`` of a voxel are those of row ``piece`` of the segment table, and
    ``centreline`` is a row of it; that ``kinds`` has the bit of ``kind`` and ``beds``
    the bit of ``bed``; that no voxel has more than ``UNITS`` units; that ``vessel`` is
    ``(lumen >= 10240) | (centreline >= 0)``; and that ``layer`` is one of 0 to 11.
    The arrays of an eye that is written as a left eye pass as those of the eye do.
    """
    described = VOLUMES["truth"]
    names = sorted(arrays) if isinstance(arrays, Mapping) else []
    if names != sorted(described):
        more = sorted(set(names) - set(described))
        fewer = sorted(set(described) - set(names))
        raise ValueError(
            f"The arrays are not those of a truth file: {more} more and {fewer} fewer "
            "than VOLUMES['truth'] describes."
        )
    _columns(segments, "segments", ("radius", "kind", "bed"))
    _hold_numbers(segments, "segments", ("radius",))
    shape = np.shape(arrays["lumen"])
    for name, entry in described.items():
        array = arrays[name]
        if not isinstance(array, np.ndarray) or array.dtype != np.dtype(entry["dtype"]):
            _refuse(name, f"is not an array of the type {entry['dtype']}")
        expected = shape if entry["axes"] else entry["shape"]
        if len(shape) != 3 or array.shape != tuple(expected):
            _refuse(name, f"has the shape {array.shape}, not {tuple(expected)}")
    lumen, piece, kind, bed = (arrays[name] for name in ("lumen", "piece", "kind", "bed"))
    has = lumen > 0
    for name, there in (
        ("piece", piece >= 0),
        ("kind", kind > 0),
        ("bed", bed >= 0),
        ("calibre_um", arrays["calibre_um"] > 0),
        ("kinds", arrays["kinds"] > 0),
        ("beds", arrays["beds"] > 0),
    ):
        if not np.array_equal(there, has):
            voxel = tuple(int(n) for n in np.argwhere(there != has)[0])
            _refuse(
                name,
                f"names a vessel in other voxels than those with lumen > 0, first at "
                f"{voxel}",
            )
    if int(lumen.max(initial=0)) > UNITS:
        _refuse("lumen", f"has more than {UNITS} units in a voxel")
    pieces = len(segments)
    for name in ("piece", "centreline"):
        if (
            int(arrays[name].max(initial=-1)) >= pieces
            or int(arrays[name].min(initial=-1)) < -1
        ):
            _refuse(name, f"names a row that the segment table of {pieces} rows lacks")
    with np.errstate(under="ignore"):
        radius = segments["radius"].to_numpy(dtype=np.float64) * _UM_PER_MM
        calibre_um = (2.0 * radius).astype(np.float32)
    of_table = (
        ("kind", segments["kind"].to_numpy().astype(np.uint8), 0),
        ("bed", segments["bed"].to_numpy().astype(np.int8), -1),
        ("calibre_um", calibre_um, 0.0),
    )
    for name, values, none in of_table:
        if not np.array_equal(arrays[name], _of_piece(piece, values, none)):
            _refuse(name, "is not that of row `piece` of the segment table")
    if not (((arrays["kinds"] >> np.maximum(kind, 1) - 1) & 1).astype(bool) == has).all():
        _refuse("kinds", "lacks the bit of `kind` in a voxel")
    if not (((arrays["beds"] >> np.maximum(bed, 0)) & 1).astype(bool) == has).all():
        _refuse("beds", "lacks the bit of `bed` in a voxel")
    hard = (lumen >= UNITS // 2) | (arrays["centreline"] >= 0)
    if not np.array_equal(arrays["vessel"], hard.astype(np.uint8)):
        _refuse("vessel", f"is not (lumen >= {UNITS // 2}) | (centreline >= 0)")
    if int(arrays["layer"].max(initial=0)) > len(_SURFACES):
        _refuse("layer", f"is above {len(_SURFACES)} in a voxel")
    if int(arrays["lines"][0]) not in (4, 8):
        _refuse("lines", "is neither 4 nor 8")


# ----------------------------------------------------------------------------
# the numbers of a scene
# ----------------------------------------------------------------------------
def _length_over_field(ends: np.ndarray, field_um: float) -> np.ndarray:
    """The length of the axis of every piece that lies over a field, in space, um: of
    the part whose x and y lie in the closed square of the field."""
    with np.errstate(under="ignore"):
        along = ends[:, 1, :] - ends[:, 0, :]
        length = np.sqrt(
            (along[:, 0] * along[:, 0] + along[:, 1] * along[:, 1])
            + along[:, 2] * along[:, 2]
        )
        enter, leave = np.zeros(len(ends)), np.ones(len(ends))
        for axis in (0, 1):
            start, step = ends[:, 0, axis], along[:, axis]
            moves = step != 0.0
            divisor = np.where(moves, step, 1.0)
            first, second = (0.0 - start) / divisor, (field_um - start) / divisor
            inside = (start >= 0.0) & (start <= field_um)
            low = np.where(moves, np.minimum(first, second), np.where(inside, 0.0, 2.0))
            high = np.where(moves, np.maximum(first, second), np.where(inside, 1.0, -1.0))
            enter, leave = np.maximum(enter, low), np.minimum(leave, high)
        return length * np.maximum(leave - enter, 0.0)


def _counts_of_crossings(rows: list[dict[str, Any]]) -> dict[str, int]:
    """The counts of the row of a scene for its crossings."""
    found = [row for row in rows if row["artery_piece"] >= 0]
    measured = [row for row in found if row["artery_above"] >= 0]
    return {
        "crossings": len(rows),
        "crossings_artery_above": sum(row["artery_above"] == 1 for row in rows),
        "crossings_order_not_as_planned": sum(
            (row["artery_above"] == 1) != row["artery_on_top"] for row in measured
        ),
        "crossings_lumens_overlap": sum(row["gap_um"] < 0.0 for row in found),
        "crossings_without_pieces": len(rows) - len(found),
        "crossings_at_one_depth": len(found) - len(measured),
    }


def _by_drawn_and_beds(
    arrays: Mapping[str, np.ndarray], segments: pd.DataFrame
) -> list[list[int]]:
    """The voxels with lumen in every layer, by the vessel that has the voxel: six lists
    of twelve whole numbers. The first is of the voxels whose ``piece`` is a piece of a
    drawn artery or vein, the five others of those whose piece is not drawn, by its bed.
    Every voxel with lumen is in one list. Arrays in which ``piece`` names no row of the
    segment table in a voxel with lumen, or ``layer`` none of the twelve, are refused:
    they would be counted without a word."""
    drawn = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    group = np.where(drawn, 0, 1 + segments["bed"].to_numpy().astype(np.int64))
    layers = len(_SURFACES) + 1
    counted = np.zeros((1 + len(_BEDS)) * layers, dtype=np.int64)
    for lumen, piece, layer in zip(arrays["lumen"], arrays["piece"], arrays["layer"]):
        has = lumen > 0
        if not has.any():
            continue
        rows = piece[has]
        if int(rows.min()) < 0 or int(rows.max()) >= len(group):
            _refuse(
                "piece",
                f"names no row of the segment table of {len(group)} rows in a voxel with "
                "lumen",
            )
        in_layer = layer[has]
        if int(in_layer.max()) >= layers:
            _refuse("layer", f"is above {len(_SURFACES)} in a voxel with lumen")
        counted += np.bincount(group[rows] * layers + in_layer, minlength=len(counted))
    return [[int(voxels) for voxels in of_group] for of_group in counted.reshape(-1, layers)]


def measures(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: Mapping[str, Any],
    layer_grid: Mapping[str, np.ndarray],
    arrays: Mapping[str, np.ndarray],
    centre_mm: tuple[float, float],
    field_mm: float,
) -> dict[str, Any]:
    """The numbers of the row of a scene that follow from its network and its truth.

    ``arrays`` are those of :func:`volume` for the same tables, description, layer
    grid, centre and field, as they are or as an eye is written as a left eye. From
    the arrays alone: ``network_nodes`` and ``network_segments`` (rows of the two
    tables); ``first_cell``, ``cells`` and ``lines``; ``voxels_lumen``,
    ``voxels_vessel`` and ``voxels_centreline``; ``first_lumen_cell`` and
    ``last_lumen_cell`` (the first and the last plane with lumen, -1 without);
    ``voxels_two_kinds``, ``voxels_two_beds`` and ``voxels_artery_and_vein``;
    ``centreline_voxels_below_half`` and ``centreline_voxels_without_lumen``;
    ``lumen_units``, ``lumen_units_in_vessel`` and ``lumen_mm3`` (units times the
    volume of a voxel over ``UNITS``).

    From the arrays and the roles of the segment table, without a drawing:
    ``voxels_drawn_and_beds_by_layer`` (six lists of twelve whole numbers: the voxels
    with lumen in each ``layer``, by the vessel that has the voxel, which is its
    ``piece``: first those of the drawn arteries and veins, the pieces of the roles
    ``interchange.TREE_ROLES``, then those of the pieces that are not drawn, by their
    bed 0 to 4). Every voxel with lumen is in one list, so the six add up to
    ``voxels_lumen``: it is where the labels of the volume lie among the layers, and a
    thin vessel does not have the voxels that it shares with a wider one.

    From the pieces drawn again, each kind and each bed by itself, on the grid of the
    truth: ``lumen_mm3_artery``, ``lumen_mm3_vein``, ``lumen_mm3_capillary`` and
    ``lumen_mm3_bed0`` to ``lumen_mm3_bed4``; ``lumen_units_artery_and_vein`` (the
    units that the arteries drawn alone and the veins drawn alone both hold: those of
    each less those of both together); ``lumen_units_by_bed_and_layer`` (five lists of
    twelve whole numbers: the lumen of each bed drawn alone in each ``layer``); and
    ``pieces_without_a_line`` (the pieces whose axis passes over an A-scan and whose
    lumen no sample line meets). That is nine drawings beside the truth's own, each of
    the pieces of one group over the whole depth axis, one after the other: a drawing
    makes the lumen of its group and no other array over the voxels, 2 bytes a voxel,
    and is let go before the next. And without a drawing ``length_mm_artery`` to
    ``length_mm_bed4``: the length of the axes over the field, in space.

    From :func:`crossings`: ``crossings``, ``crossings_artery_above``,
    ``crossings_order_not_as_planned`` (the measured order is not the planned one),
    ``crossings_lumens_overlap``, ``crossings_without_pieces`` and
    ``crossings_at_one_depth`` (two pieces whose axes have one depth where they cross,
    so that neither is on top): a listed crossing has the artery above, the vein
    above, no two pieces, or two at one depth.

    ``ValueError`` names what is no set of arrays of a truth file: what is no mapping,
    a missing array, an array of another type or of other axes than
    ``VOLUMES["truth"]`` gives it. The description and the layer grid are held to the
    doors of :func:`volume`, and the arrays to their grid: ``ValueError`` is raised
    unless their ``origin_mm`` and ``step_mm`` are, to the last bit, those that
    :func:`volume` gives for ``centre_mm``, ``field_mm`` and the A-scans and the first
    cell of the arrays, as they are or as :func:`flipped` turns them. Every kind and
    bed is so drawn on the grid of the arrays that are counted, and on no other.
    """
    _held(arrays, "truth")
    centre_x, centre_y, side, _ = _pattern(centre_mm, field_mm, 1)
    lumen = arrays["lumen"]
    cells, scans, _ = lumen.shape
    first_cell = int(arrays["first_cell"][0])
    pattern = (centre_x, centre_y, side, scans)
    as_left_eye = float(arrays["step_mm"][2]) < 0.0
    of_field = _grid_numbers(pattern, first_cell)
    if as_left_eye:
        of_field = _as_left_eye(*of_field, scans)
    of_arrays = (np.asarray(arrays["origin_mm"]), np.asarray(arrays["step_mm"]))
    if not all(np.array_equal(given, own) for given, own in zip(of_arrays, of_field)):
        raise ValueError(
            f"The arrays are not those of the truth of a field of {side:g} mm about "
            f"({centre_x:g}, {centre_y:g}): their origin_mm and step_mm are "
            f"{of_arrays[0].tolist()} and {of_arrays[1].tolist()}, and those of that "
            f"field on their {scans} A-scans from cell {first_cell} are "
            f"{of_field[0].tolist()} and {of_field[1].tolist()}"
            f"{' as a left eye is written' if as_left_eye else ''}. The numbers of a row "
            "are those of one grid: centre_mm and field_mm are the two with which the "
            "arrays were drawn."
        )
    pieces, plane = tubes_of(nodes, segments, centre_mm, field_mm, scans)
    tubes.check_tubes(pieces, plane)
    _surfaces_of(layer_grid)
    _check_edge(meta, pattern, pieces.ends_um, pieces.radius_um, 0.0)
    of_crossings = _counts_of_crossings(crossings(nodes, segments, meta, arrays))
    layer = arrays["layer"][:, :, ::-1] if as_left_eye else arrays["layer"]

    has = lumen > 0
    on_line = arrays["centreline"] >= 0
    kinds, beds = arrays["kinds"], arrays["beds"]
    planes = np.flatnonzero(has.any(axis=(1, 2)))
    units = int(lumen.sum(dtype=np.int64))
    voxel_mm3 = abs(float(np.prod(arrays["step_mm"])))
    made: dict[str, Any] = {
        "network_nodes": len(nodes),
        "network_segments": len(segments),
        "first_cell": first_cell,
        "cells": int(cells),
        "lines": int(arrays["lines"][0]),
        "voxels_lumen": int(has.sum()),
        "voxels_vessel": int((arrays["vessel"] > 0).sum()),
        "voxels_centreline": int(on_line.sum()),
        "first_lumen_cell": int(planes[0]) if len(planes) else -1,
        "last_lumen_cell": int(planes[-1]) if len(planes) else -1,
        "voxels_two_kinds": int(((kinds & (kinds - np.uint8(1))) > 0).sum()),
        "voxels_two_beds": int(((beds & (beds - np.uint8(1))) > 0).sum()),
        "voxels_artery_and_vein": int(((kinds & 3) == 3).sum()),
        "centreline_voxels_below_half": int((on_line & (lumen < UNITS // 2)).sum()),
        "centreline_voxels_without_lumen": int((on_line & ~has).sum()),
        "lumen_units": units,
        "lumen_units_in_vessel": int(lumen[arrays["vessel"] > 0].sum(dtype=np.int64)),
        "lumen_mm3": units / float(UNITS) * voxel_mm3,
    }
    # the two maps of truth values are let go before the tubes are drawn again: every
    # drawing lays the lumen of its pieces on the voxels
    del has, on_line
    made["voxels_drawn_and_beds_by_layer"] = _by_drawn_and_beds(arrays, segments)

    top_um = raster.DZ_UM * first_cell

    def alone(use: np.ndarray, by_layer: bool = False) -> tuple[int, int, list[int]]:
        """The pieces ``use`` drawn by themselves, over the whole depth axis: their
        units, those of them that no sample line meets, and with ``by_layer`` their
        units in every layer (0 in every layer without). A drawing makes the lumen and
        no other array over the voxels, and the lumen is let go when this returns: no
        drawing stands in memory beside the next."""
        in_layers = np.zeros(len(_SURFACES) + 1)
        if not use.any():
            return 0, 0, [int(value) for value in in_layers]
        drawn, unmet = tubes._lumen_alone(pieces, plane, top_um, raster.DZ_UM, cells, use)
        if by_layer:
            # whole numbers far below 2^53: their sums as 64-bit numbers are exact
            for of_cell, layers in zip(drawn, layer):
                in_layers += np.bincount(
                    layers.reshape(-1), weights=of_cell.reshape(-1), minlength=len(in_layers)
                )
        units_alone = int(drawn.sum(dtype=np.int64))
        return units_alone, unmet, [int(value) for value in in_layers]

    over_field_um = _length_over_field(pieces.ends_um, side * _UM_PER_MM)
    of_kind, without_a_line = {}, 0
    for kind, name in _KIND_NAMES.items():
        use = pieces.kind == kind
        of_kind[kind], unmet, _ = alone(use)
        without_a_line += unmet
        made[f"lumen_mm3_{name}"] = of_kind[kind] / float(UNITS) * voxel_mm3
        made[f"length_mm_{name}"] = float(over_field_um[use].sum()) / _UM_PER_MM
    made["pieces_without_a_line"] = without_a_line
    both, _, _ = alone((pieces.kind == ARTERY) | (pieces.kind == VEIN))
    made["lumen_units_artery_and_vein"] = of_kind[ARTERY] + of_kind[VEIN] - both
    by_layer = []
    for bed in _BEDS:
        use = pieces.bed == bed
        of_bed, _, in_layers = alone(use, by_layer=True)
        made[f"lumen_mm3_bed{bed}"] = of_bed / float(UNITS) * voxel_mm3
        made[f"length_mm_bed{bed}"] = float(over_field_um[use].sum()) / _UM_PER_MM
        by_layer.append(in_layers)
    made["lumen_units_by_bed_and_layer"] = by_layer
    made.update(of_crossings)
    return made


# ----------------------------------------------------------------------------
# the instrument's cells, and what a scan could show
# ----------------------------------------------------------------------------
def _cover_of_cells(scene: Scene, first_cell: int, index: int) -> np.ndarray | None:
    """The cover of the depth cell at an index of a depth axis on the fine pixels of
    the field, or None where the scene holds no cover in that cell."""
    grid = scene.grid
    number = first_cell + index - grid.k_top
    if not 0 <= number < grid.cells or not scene.occupied[number]:
        return None
    margin, side = grid.margin_px, FINE_PER_A_SCAN * grid.a_scans
    return scene.cell(first_cell + index).cover[
        margin : margin + side, margin : margin + side
    ]


def against_cells(scene: Scene, lumen: np.ndarray, first_cell: int) -> tuple[int, int]:
    """Where the truth and the instrument's cells part, as two counts of voxels: those
    with ``lumen`` above 0 and no cover in the sixteen fine pixels of the depth cell at
    the A-scan, and those with cover and no lumen.

    ``lumen`` is that of :func:`volume` for the field of the scene, in the frame of
    the eye, and ``first_cell`` the first cell of its depth axis. The cover is read
    cell by cell, so that the cover of all cells never stands beside the truth. The
    scene of a network of before the exchange format is refused.
    """
    _refuse_legacy(scene, "The counts of where truth and cells part")
    f, scans = FINE_PER_A_SCAN, scene.grid.a_scans
    if np.ndim(lumen) != 3 or np.shape(lumen)[1:] != (scans, scans):
        raise ValueError(
            f"lumen is that of the truth of the scene, of the shape (cells, {scans}, "
            f"{scans}); got the shape {np.shape(lumen)}."
        )
    first_cell, _ = _axis_numbers(first_cell, len(lumen))
    truth_only = cells_only = 0
    for index, of_cell in enumerate(lumen):
        has = of_cell > 0
        cover = _cover_of_cells(scene, first_cell, index)
        if cover is None:
            truth_only += int(has.sum())
            continue
        covered = cover.reshape(scans, f, scans, f).any(axis=(1, 3))
        truth_only += int((has & ~covered).sum())
        cells_only += int((covered & ~has).sum())
    return truth_only, cells_only


def cells(scene: Scene, first_cell: int, cells: int) -> dict[str, np.ndarray]:
    """What the instrument's depth cells hold over the field of a scene, on a depth
    axis of ``cells`` cells from ``first_cell``: the arrays of a cells file, in the
    frame of the eye.

    ``cover`` is, for every depth cell of the axis and every fine pixel of the field,
    the share of the pixel that lies over lumen in the cell, times 255, as the
    instrument draws it: ``Scene.cell(c).cover`` over the field for every cell that the
    scene holds and 0 for the others. Fine pixel (R, C) belongs to A-scan (R // 4,
    C // 4). For every slab of the scene ``slab_first_<slab>`` and ``slab_end_<slab>``
    give its cells at each A-scan as indices of the axis (index n belongs when first
    <= n < end), cut to the cells of the axis; the largest ``cover`` over them is
    ``Scene.slabs[slab].lumen``. This is the instrument's drawing and not the truth:
    level tubes, the radius that the preset draws. The scene of a network of before
    the exchange format is refused.
    """
    _refuse_legacy(scene, "The cells of the instrument on the depth axis of a truth")
    first_cell, cells = _axis_numbers(first_cell, cells)
    side = FINE_PER_A_SCAN * scene.grid.a_scans
    cover = np.zeros((cells, side, side), dtype=np.uint8)
    for index in range(cells):
        of_cell = _cover_of_cells(scene, first_cell, index)
        if of_cell is not None:
            cover[index] = of_cell
    made = {"cover": cover}
    for name, slab in scene.slabs.items():
        for end, numbers in (("first", slab.first), ("end", slab.end)):
            index = np.clip(numbers.astype(np.int64) - first_cell, 0, cells)
            made[f"slab_{end}_{name}"] = index.astype(np.int16)
    made["first_cell"] = np.array([first_cell], dtype=np.int64)
    return made


def _not_said(what: str) -> str:
    """What is said of a record that does not say how its scan read."""
    return (
        "The record of the shot does not say how its scan read, as an acquisition "
        f"writes it: {what}. What a scan could show is read from 'beam_um', from "
        "'shift_px', 'events' and 'blinks' of every volume, from 'reflectance_log10' "
        "and from the 'signal' of its 'acquisition'."
    )


def _left_of_volumes(
    scene: Scene, record: Mapping[str, Any]
) -> list[tuple[np.ndarray, np.ndarray]]:
    """For every volume of a shot, from its record: the shift of each of its A-scans,
    and whether the volume left some of the flow of each A-scan: the gain of the dark
    line of its B-scan, which is 0 where a blink took it, times what the reflectance of
    the scan makes of the flow there, is above 0."""
    grid, preset = scene.grid, scene.preset
    shape = (grid.a_scans, grid.a_scans)
    of_volumes = record.get("volumes")
    if not isinstance(of_volumes, (list, tuple)) or len(of_volumes) != preset.volumes:
        raise ValueError(
            _not_said(
                f"its 'volumes' are not the {preset.volumes} of the preset {preset.name!r}"
            )
        )
    try:
        log_reflectance = np.asarray(record["reflectance_log10"])
        level = float(np.float32(record["acquisition"]["signal"]))
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(
            _not_said(f"it lacks its reflectance or the signal of its scan ({error!r})")
        ) from error
    if log_reflectance.shape != shape or log_reflectance.dtype.kind not in "fiu":
        raise ValueError(
            _not_said(
                f"its 'reflectance_log10' is no map of the A-scans, of the shape {shape}"
            )
        )
    of_reflectance = compose.flow_factor(log_reflectance, level, preset.flow_coupling)
    made = []
    for number, of_volume in enumerate(of_volumes):
        try:
            shift = np.asarray(of_volume["shift_px"])
            gain, blink = np.ones(shape[0]), np.zeros(shape[0], dtype=bool)
            for event in of_volume["events"]:
                first = int(event["line"])
                gain[first : first + int(event["width"])] *= float(event["gain"])
            for band in of_volume["blinks"]:
                first = int(band["line"])
                blink[first : first + int(band["lines"])] = True
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(
                _not_said(
                    f"volume {number} lacks its shifts, its events or its blinks ({error!r})"
                )
            ) from error
        if shift.shape != (*shape, 2) or shift.dtype.kind not in "iu":
            raise ValueError(
                _not_said(
                    f"'shift_px' of volume {number} is not whole fine pixels along x and "
                    f"along y for every A-scan, of the shape {(*shape, 2)}"
                )
            )
        if shift.size and int(np.abs(shift.astype(np.int64)).max()) > _MOST_SHIFT_PX:
            raise ValueError(
                _not_said(
                    f"'shift_px' of volume {number} has a shift of more than "
                    f"{_MOST_SHIFT_PX} fine pixels, which a file does not hold"
                )
            )
        of_b_scans = np.where(blink, 0.0, gain)
        left = of_b_scans[:, None] if number == 0 else of_b_scans[None, :]
        made.append((shift, of_reflectance * left > 0.0))
    return made


def _record_of(scene: Scene, shot: Shot) -> Mapping[str, Any]:
    """The record of a shot of a scene; ``ValueError`` for what has none and for a shot
    that is no scan of the scene (``acquire.check_shot``)."""
    record = getattr(shot, "record", None)
    if not isinstance(record, Mapping):
        raise ValueError(_not_said(f"what is given for it is a {type(record).__name__}"))
    acquire.check_shot(scene, shot)
    return record


def _beam_of(record: Mapping[str, Any]) -> float:
    """The width of the beam of a scan, from the record of its shot."""
    try:
        return float(record["beam_um"])
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(_not_said(f"it lacks the width of its beam ({error!r})")) from error


def _flow_by_cell(
    scene: Scene,
    beam_um: float,
    of_volumes: list[tuple[np.ndarray, np.ndarray]],
    first_cell: int,
    cells: int,
    on_the_axis: bool,
) -> Iterator[tuple[int, np.ndarray]]:
    """For every volume of a scan and every depth cell that it read, where its A-scans
    read flow in the cell that the volume left: the index of the cell along a depth
    axis of ``cells`` cells from ``first_cell``, and a map of truth values over the
    A-scans. Given are the cells on that axis, or with ``on_the_axis`` False those
    that the scene holds beyond it, above and below."""
    grid, looks_max = scene.grid, scene.preset.looks_max
    for number, (shift, left) in enumerate(of_volumes):
        read = acquire.cells_at_a_scans(scene, beam_um, number, shift)
        blood_above = np.zeros((grid.a_scans, grid.a_scans))
        for nth, k in enumerate(read.cells):
            under_beam = read.lumen[nth].astype(np.float64)
            of_lumen = read.looks[nth]
            seen = acquire.looks_seen(under_beam, of_lumen, blood_above, looks_max)
            with np.errstate(under="ignore"):
                blood_above += under_beam * of_lumen
            index = int(k) - first_cell
            if (0 <= index < cells) == on_the_axis:
                yield index, (read.signal[nth] > 0) & (seen > 0) & left
        # with displaced A-scans the cells of a volume are a copy of what the scene
        # keeps, which does not stand beside that of the next volume
        del read


def shown(scene: Scene, shot: Shot, first_cell: int, cells: int) -> dict[str, np.ndarray]:
    """What one scan of a scene could show, on a depth axis of ``cells`` cells from
    ``first_cell``: the arrays of a file of a scan, in the frame of the eye.

    ``shown`` is 1 where, in at least one volume of the scan, both of these hold for the
    A-scan at (row, column). It read flow in that depth cell: the signal of the cell without
    noise is above 0 and the looks that the A-scan sees there are above 0
    (``acquire.cells_at_a_scans`` with the beam and the shifts of the scan,
    ``acquire.looks_seen`` from the top cell down). And the volume left some of it: the factor
    by which the acquisition multiplies the flow of that A-scan in that volume is above 0,
    which it is not where a blink took the B-scan and not where the reflectance of the scan
    lies a decade or more below the median scan (``compose.flow_factor``, on the reflectance
    of the record). It is 0 in a cell that the scene does not hold; a cell that the scene
    holds and the axis does not is not in the array, and :func:`shown_beyond` counts what the
    scan showed there. A dark line and a shadow that only dim a vessel change nothing, and
    neither do the noise, the speckle, the tails, the removal, what a slab loses to it and the
    grey that it leaves there, the display or the slabs. Nor do the gaps of a preset that has
    them: they are what the looks of one scan found, as the speckle is, and a scan with
    another seed has them elsewhere. Nor does its ``sharpness``, which spreads the flow of a
    slab over the places beside it and shows no other cell. ``shift_px`` holds the shift of
    every A-scan in every volume, whole fine pixels along x and along y, as the record of the
    shot has it: of its events, its strips, its seams and the drift of the eye together.

    It is the instrument's and follows a preset: computed from the cells of the scene
    (level tubes), not from the true tubes, and 1 beside a vessel as far as the beam
    reaches. The scene of a network of before the exchange format is refused, and so is
    a shot of another scene, by what it differs in, and a record that does not say how
    its scan read.
    """
    _refuse_legacy(scene, "The cells that a scan could show")
    first_cell, cells = _axis_numbers(first_cell, cells)
    record = _record_of(scene, shot)
    of_volumes = _left_of_volumes(scene, record)
    beam_um = _beam_of(record)
    could = np.zeros((cells, scene.grid.a_scans, scene.grid.a_scans), dtype=bool)
    for index, flow in _flow_by_cell(scene, beam_um, of_volumes, first_cell, cells, True):
        could[index] |= flow
    return {
        "shown": could.astype(np.uint8),
        "shift_px": np.stack([shift for shift, _ in of_volumes]).astype(np.int8),
        "first_cell": np.array([first_cell], dtype=np.int64),
    }


def shown_beyond(scene: Scene, shot: Shot, first_cell: int, cells: int) -> int:
    """The voxels in which a scan could have shown flow in depth cells that a depth
    axis of ``cells`` cells from ``first_cell`` does not hold: what :func:`shown`
    leaves out of its array for that axis.

    The depth axis of a truth holds the lumen of every piece that can reach the field
    (:func:`depth_axis`). The scene of the instrument reaches eight A-scans further on
    every side, and the beam of an A-scan at the border reads beside the field, as a
    displaced A-scan does: a lumen that lies there above or below the axis is in a
    depth cell of the scene that the axis does not have, and a scan can show flow in
    it. Counted are the voxels, a depth cell at an A-scan, for which that holds in at
    least one volume of the scan, by the rule of :func:`shown`. It is 0 for a scene
    whose cells with lumen all lie on the axis, as nearly every scene has them, and
    then no cell is read. Refused is what :func:`shown` refuses.
    """
    _refuse_legacy(scene, "The cells that a scan could show")
    first_cell, cells = _axis_numbers(first_cell, cells)
    record = _record_of(scene, shot)
    of_volumes = _left_of_volumes(scene, record)
    beam_um = _beam_of(record)
    of_scene = scene.grid.k_top + np.flatnonzero(scene.occupied)
    if not ((of_scene < first_cell) | (of_scene >= first_cell + cells)).any():
        return 0
    beyond: dict[int, np.ndarray] = {}
    for index, flow in _flow_by_cell(scene, beam_um, of_volumes, first_cell, cells, False):
        beyond[index] = beyond[index] | flow if index in beyond else flow
    return sum(int(flow.sum()) for flow in beyond.values())


def displaced(shift_px: np.ndarray) -> tuple[int, int]:
    """Two counts of the A-scans of a scan, from the shifts of its volumes: those with
    a shift other than 0 in a volume, and those of which a fine pixel was read beside
    the field in a volume.

    ``shift_px`` is that of a file of a scan, of the shape (volumes, rows, columns, 2),
    as it is or as an eye is written as a left eye: both give the same counts. The
    A-scan at (i, j) read the fine columns 4 j + x to 4 j + 3 + x and the fine rows
    4 i - y to 4 i + 3 - y; it read beside the field where one of them lies outside 0
    to 4 ``a_scans`` - 1, which no file holds. An A-scan is counted once, in however
    many volumes it moved.
    """
    shift = np.asarray(shift_px)
    if shift.ndim != 4 or shift.shape[1] != shift.shape[2] or shift.shape[3] != 2:
        raise ValueError(
            "shift_px holds the shift of every A-scan in every volume, of the shape "
            f"(volumes, a_scans, a_scans, 2); got the shape {shift.shape}."
        )
    if shift.dtype.kind not in "iu":
        raise ValueError(f"shift_px holds whole fine pixels; got the type {shift.dtype}.")
    shift = shift.astype(np.int64)
    f, scans = FINE_PER_A_SCAN, shift.shape[1]
    first = f * np.arange(scans, dtype=np.int64)
    column = first[None, None, :] + shift[..., 0]
    row = first[None, :, None] - shift[..., 1]
    last = f * scans - 1
    beside = (column < 0) | (column + f - 1 > last) | (row < 0) | (row + f - 1 > last)
    moved = (shift != 0).any(axis=3)
    return int(moved.any(axis=0).sum()), int(beside.any(axis=0).sum())


# ----------------------------------------------------------------------------
# the crossings of an artery and a vein
# ----------------------------------------------------------------------------
def _listed(meta: Any) -> list[tuple[float, float, bool]]:
    """The crossings that a description lists: x, y (mm) and the planned order."""
    listed = meta.get("crossings") if isinstance(meta, Mapping) else None
    if not isinstance(listed, (list, tuple)):
        raise ValueError(
            "The description of the network lacks its list 'crossings', the places "
            "where a drawn artery crosses a drawn vein: each with 'x', 'y' (mm) and "
            "'artery_on_top'."
        )
    made = []
    for number, entry in enumerate(listed):
        try:
            x, y, planned = float(entry["x"]), float(entry["y"]), entry["artery_on_top"]
        except (KeyError, TypeError, ValueError):
            raise ValueError(
                f"Entry {number} of 'crossings' of the description is not 'x', 'y' (mm) "
                f"and 'artery_on_top': {entry!r}."
            ) from None
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError(
                f"Entry {number} of 'crossings' of the description has a place that is "
                f"no finite number: its 'x' and 'y' (mm) are {entry['x']!r} and "
                f"{entry['y']!r}."
            )
        if not isinstance(planned, (bool, np.bool_)):
            raise ValueError(
                f"'artery_on_top' of entry {number} of 'crossings' is True or False; "
                f"got {planned!r}."
            )
        made.append((x, y, bool(planned)))
    return made


def _crossing_pair(
    place: tuple[float, float],
    drawn: dict[int, np.ndarray],
    ends_mm: np.ndarray,
) -> tuple[float, int, int, float, float] | None:
    """The drawn artery piece and the drawn vein piece whose axes cross in the plane
    nearest a place, within the reach: the distance of the crossing point (um), the
    two rows, and how far along each axis the point lies, from 0 at its first node to
    1 at its second. Among the pairs whose points lie as near as the nearest, within
    ``_ONE_DISTANCE_UM``, it is the one with the smaller artery row, then the smaller
    vein row. None where no two cross within the reach."""
    near = {}
    for kind, rows in drawn.items():
        relative = (ends_mm[rows, :, :2] - np.array(place)) * _UM_PER_MM
        within = np.ones(len(rows), dtype=bool)
        for axis in (0, 1):
            within &= relative[:, :, axis].min(axis=1) <= CROSSING_REACH_UM
            within &= relative[:, :, axis].max(axis=1) >= 0.0 - CROSSING_REACH_UM
        near[kind] = (rows[within], relative[within])
    (artery, of_artery), (vein, of_vein) = near[ARTERY], near[VEIN]
    if not len(artery) or not len(vein):
        return None
    with np.errstate(under="ignore"):
        p0, d1 = (
            of_artery[:, None, 0, :],
            (of_artery[:, 1, :] - of_artery[:, 0, :])[:, None, :],
        )
        q0, d2 = of_vein[None, :, 0, :], (of_vein[:, 1, :] - of_vein[:, 0, :])[None, :, :]
        w = q0 - p0
        turn = d1[..., 0] * d2[..., 1] - d1[..., 1] * d2[..., 0]
        crosses = turn != 0.0
        divisor = np.where(crosses, turn, 1.0)
        t = (w[..., 0] * d2[..., 1] - w[..., 1] * d2[..., 0]) / divisor
        s = (w[..., 0] * d1[..., 1] - w[..., 1] * d1[..., 0]) / divisor
        # a point on a node lies at 0 or at 1 of a piece, and its quotient may round to
        # either side of that: it is part of both pieces that end there
        for along in (t, s):
            crosses &= (along >= 0.0 - _AT_AN_END) & (along <= 1.0 + _AT_AN_END)
        t, s = np.clip(t, 0.0, 1.0), np.clip(s, 0.0, 1.0)
        x, y = p0[..., 0] + t * d1[..., 0], p0[..., 1] + t * d1[..., 1]
        distance = np.sqrt(x * x + y * y)
    crosses &= distance <= CROSSING_REACH_UM
    pairs = np.argwhere(crosses)
    if not len(pairs):
        return None
    found = [
        (float(distance[i, j]), int(artery[i]), int(vein[j]), float(t[i, j]), float(s[i, j]))
        for i, j in pairs.tolist()
    ]
    nearest = min(pair[0] for pair in found)
    as_near = [pair for pair in found if pair[0] - nearest <= _ONE_DISTANCE_UM]
    return min(as_near, key=lambda pair: pair[1:3])


def crossings(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: Mapping[str, Any],
    arrays: Mapping[str, np.ndarray],
) -> list[dict[str, Any]]:
    """The crossings of a drawn artery and a drawn vein in the field of a truth, each
    with which of the two is on top in the volume: one dict for every crossing that
    the description of the network lists and whose place lies in the field, in the
    order of the description.

    ``arrays`` are those of a truth file, as they are or as an eye is written as a
    left eye; only their grid numbers are read (``origin_mm``, ``step_mm`` and the
    shape of ``lumen``), and ``ValueError`` names what is no mapping and which of the
    three is missing, of another type or of other axes. A crossing has ``crossing`` (its
    number in the field), ``x_mm`` and ``y_mm`` (the place as the description lists
    it), ``row`` and ``column`` (the A-scan of the arrays that holds the place) and
    ``artery_on_top`` (the order that the eye planned: the entry of the description).
    Which A-scan holds a place is decided in the frame of the eye, as the tubes are
    drawn: an A-scan has its superior edge and its edge of smaller x, so a place on
    the superior border of the field or on its border of smaller x lies in the field,
    and one on either of the two other borders does not. For arrays that are written
    as a left eye the column is that A-scan counted from the other side, so that a
    left eye has the crossings of the eye. The two edges of the field are computed in
    mm from ``origin_mm`` and ``step_mm``, for a left eye from those numbers turned
    back, which gives them to a last digit: for a place within a last digit of an
    edge of an A-scan either neighbour may be given, and the two forms of the arrays
    may then part. A place that is no finite number is refused by its entry.

    The rest is measured. Of the pairs of a drawn artery piece and a drawn vein piece
    (pieces of the roles ``interchange.TREE_ROLES``) whose axes cross in the plane, an
    end of a piece counting as part of it, the pair is taken whose crossing point lies
    nearest the listed place, within ``CROSSING_REACH_UM`` = 2 um; among pairs at one
    distance, as on a node that two pieces of a vessel share, the one with the smaller
    artery row, then the smaller vein row. A crossing point on a node is computed for
    each of the pieces that end there, and the results differ in their last digits: an
    end counts as part of its piece to a billionth of the length of the piece, whichever
    way a quotient rounds, and pairs whose points lie as near to the listed place as the
    nearest, within a millionth of a um, are at one distance. ``artery_piece`` and
    ``vein_piece`` are their rows, ``artery_depth_um`` and ``vein_depth_um`` the depth
    of each axis at the crossing point, ``artery_calibre_um`` and ``vein_calibre_um``
    the two lumen diameters, and ``gap_um`` the distance of the two axes along depth
    at that point less both radii: below 0 the two lumens lie through each other there,
    and lumens that lie through each other beside the crossing point are not told by
    it. ``artery_above`` is 1 where the axis of the artery is the shallower and 0 where
    that of the vein is. It is -1 where the two axes have one depth, and where no two
    pieces cross within the reach: then the rows are -1 and the measured numbers NaN.
    """
    _held(arrays, "truth", ("lumen", "origin_mm", "step_mm"))
    joined = _joined(nodes, segments, (*_SEGMENT_COLUMNS, "role"))
    listed = _listed(meta)
    origin, step = np.asarray(arrays["origin_mm"]), np.asarray(arrays["step_mm"])
    rows, columns = np.shape(arrays["lumen"])[1:]
    as_left_eye = float(step[2]) < 0.0
    if as_left_eye:
        origin, step = _as_left_eye(origin, step, columns)
    pitch_y, pitch_x = 0.0 - float(step[1]), float(step[2])
    top = float(origin[1]) + pitch_y / 2.0
    left = float(origin[2]) - pitch_x / 2.0
    of_tree = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    kind = segments["kind"].to_numpy()
    drawn = {each: np.flatnonzero(of_tree & (kind == each)) for each in (ARTERY, VEIN)}
    ends_mm = nodes[list(_NODE_COLUMNS)].to_numpy(dtype=np.float64)[joined]
    radius_um = segments["radius"].to_numpy(dtype=np.float64) * _UM_PER_MM
    made: list[dict[str, Any]] = []
    for x, y, planned in listed:
        down, along = (top - y) / pitch_y, (x - left) / pitch_x
        if not (0.0 <= down < rows and 0.0 <= along < columns):
            continue
        column = math.floor(along)
        crossing: dict[str, Any] = {
            "crossing": len(made),
            "x_mm": x,
            "y_mm": y,
            "row": math.floor(down),
            "column": columns - 1 - column if as_left_eye else column,
            "artery_on_top": planned,
            "artery_piece": -1,
            "vein_piece": -1,
            "artery_depth_um": math.nan,
            "vein_depth_um": math.nan,
            "artery_calibre_um": math.nan,
            "vein_calibre_um": math.nan,
            "gap_um": math.nan,
            "artery_above": -1,
        }
        pair = _crossing_pair((x, y), drawn, ends_mm)
        if pair is not None:
            _, artery, vein, along_artery, along_vein = pair
            depth = []
            for piece, along in ((artery, along_artery), (vein, along_vein)):
                first, second = (float(ends_mm[piece, end, 2]) * _UM_PER_MM for end in (0, 1))
                depth.append(first + along * (second - first))
            of_artery, of_vein = float(radius_um[artery]), float(radius_um[vein])
            crossing.update(
                artery_piece=artery,
                vein_piece=vein,
                artery_depth_um=depth[0],
                vein_depth_um=depth[1],
                artery_calibre_um=2.0 * of_artery,
                vein_calibre_um=2.0 * of_vein,
                gap_um=abs(depth[0] - depth[1]) - (of_artery + of_vein),
                artery_above=-1 if depth[0] == depth[1] else int(depth[0] < depth[1]),
            )
        made.append(crossing)
    return made


# ----------------------------------------------------------------------------
# vessels through each other, on the graph of a network
# ----------------------------------------------------------------------------
def _cut(length_mm: np.ndarray, step_mm: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pieces of these lengths in the plane, cut into parts of at most ``step_mm``: for
    every part the place of its piece among the lengths, its number among the parts of
    its piece, and the number of those parts."""
    count = np.maximum(1, np.ceil(length_mm / step_mm).astype(np.int64))
    owner = np.repeat(np.arange(len(count)), count)
    number = np.arange(int(count.sum())) - np.repeat(np.cumsum(count) - count, count)
    return owner, number, np.repeat(count, count)


def _pairs_through(
    ends_mm: np.ndarray,
    radius_mm: np.ndarray,
    joined: np.ndarray,
    rows: np.ndarray,
    field: tuple[float, float, float],
) -> int:
    """The pairs of the pieces ``rows`` without a node in common whose axes cross in the
    plane over a field, its border included, with the two axes nearer to each other
    along depth at that point than the two radii together. ``field`` is the centre of
    the field and half its side, mm. More than ``_MOST_PAIRS`` pairs of parts near
    enough to cross are refused before they are listed."""
    if len(rows) < 2:
        return 0
    centre_x, centre_y, half = field
    start = ends_mm[rows, 0, :]
    along = ends_mm[rows, 1, :] - start
    with np.errstate(under="ignore"):
        owner, number, of = _cut(np.hypot(along[:, 0], along[:, 1]), _CROSSING_PART_MM)
        first = start[owner] + (number / of)[:, None] * along[owner]
        second = start[owner] + ((number + 1) / of)[:, None] * along[owner]
        tree = cKDTree((first[:, :2] + second[:, :2]) / 2.0)
    # two parts of at most that length which cross have their middles this near
    reach = _CROSSING_PART_MM * 1.0001
    near = (int(tree.count_neighbors(tree, reach)) - len(owner)) // 2
    if near > _MOST_PAIRS:
        raise ValueError(
            f"Over the field of {2.0 * half:g} mm about ({centre_x:g}, {centre_y:g}), "
            f"{near:,} pairs of parts of pieces lie within "
            f"{_UM_PER_MM * _CROSSING_PART_MM:g} um of each other in the plane; vessels "
            f"through each other are looked for among {_MOST_PAIRS:,} such pairs at the "
            "most. Pieces of the network that lie on each other?"
        )
    pairs = tree.query_pairs(reach, output_type="ndarray")
    piece = rows[owner]
    found = 0
    for begin in range(0, len(pairs), _AT_A_TIME):
        i, j = pairs[begin : begin + _AT_A_TIME].T
        one, other = piece[i], piece[j]
        apart = one != other
        for end in (0, 1):
            apart &= (joined[one, end] != joined[other, 0]) & (
                joined[one, end] != joined[other, 1]
            )
        i, j, one, other = i[apart], j[apart], one[apart], other[apart]
        with np.errstate(divide="ignore", invalid="ignore", under="ignore"):
            rx, ry = second[i, 0] - first[i, 0], second[i, 1] - first[i, 1]
            sx, sy = second[j, 0] - first[j, 0], second[j, 1] - first[j, 1]
            across = rx * sy - ry * sx
            qx, qy = first[j, 0] - first[i, 0], first[j, 1] - first[i, 1]
            t = (qx * sy - qy * sx) / across
            u = (qx * ry - qy * rx) / across
            # a crossing at the very end of a part is that of the part that begins there
            hit = (across != 0.0) & (t >= 0.0) & (t < 1.0) & (u >= 0.0) & (u < 1.0)
            i, j, one, other, t, u = i[hit], j[hit], one[hit], other[hit], t[hit], u[hit]
            x, y = first[i, 0] + t * rx[hit], first[i, 1] + t * ry[hit]
            depth_one = first[i, 2] + t * (second[i, 2] - first[i, 2])
            depth_other = first[j, 2] + u * (second[j, 2] - first[j, 2])
            gap = np.abs(depth_one - depth_other) - radius_mm[one] - radius_mm[other]
        over_field = (np.abs(x - centre_x) <= half) & (np.abs(y - centre_y) <= half)
        found += int((over_field & (gap < 0.0)).sum())
    return found


def _length_in_drawn_lumen(
    ends_mm: np.ndarray,
    radius_mm: np.ndarray,
    joined: np.ndarray,
    nodes: int,
    drawn: np.ndarray,
    of_field: np.ndarray,
    hosts: list[tuple[np.ndarray, float]],
    field: tuple[float, float, float],
) -> float:
    """The length of axis in space, mm, of the pieces that are not drawn that lies over
    a field, its border included, and inside the lumen of a drawn piece, without the
    first stretch of a vessel that leaves a drawn one. ``of_field`` are the rows of the
    pieces that are not drawn and reach the field, ``hosts`` for every class of lumen
    the rows of its drawn pieces that can be the nearest to a place of the field within
    the widest radius of the class, with that radius, and ``field`` the centre of the
    field and half its side, mm."""
    if not len(of_field) or not hosts:
        return 0.0
    centre_x, centre_y, half = field
    along = ends_mm[:, 1, :] - ends_mm[:, 0, :]
    with np.errstate(under="ignore"):
        plane = np.hypot(along[:, 0], along[:, 1])
        in_space = np.sqrt(plane * plane + along[:, 2] * along[:, 2])
    # how far every node lies, along the vessels that are not drawn, from the nearest
    # node at which one of them meets a drawn piece
    made = ~drawn
    ways = sparse.coo_matrix(
        (in_space[made] + _NO_VESSEL_OF_NO_LENGTH_MM, (joined[made, 0], joined[made, 1])),
        shape=(nodes, nodes),
    ).tocsr()
    at_drawn = np.bincount(joined[drawn].reshape(-1), minlength=nodes) > 0
    at_made = np.bincount(joined[made].reshape(-1), minlength=nodes) > 0
    leaves = np.flatnonzero(at_drawn & at_made)
    from_drawn = np.full(nodes, np.inf)
    if len(leaves):
        from_drawn = csgraph.dijkstra(
            ways, directed=False, indices=leaves, min_only=True, limit=_FOLLOWED_MM
        )
    # the drawn pieces of every class in parts: the middles of the parts as a tree, with
    # the radius of each part and the widest of the class
    classes = []
    for of_class, widest in hosts:
        owner, number, of = _cut(plane[of_class], _PART_MM)
        piece = of_class[owner]
        with np.errstate(under="ignore"):
            middle = ends_mm[piece, 0, :] + ((number + 0.5) / of)[:, None] * along[piece]
        classes.append((cKDTree(middle), radius_mm[piece], widest))
    # the pieces that are not drawn, so many parts at a time: how many parts of each
    # lie over the field and inside a drawn lumen
    parts = np.maximum(1, np.ceil(plane[of_field] / _PART_MM).astype(np.int64))
    inside = np.zeros(len(radius_mm), dtype=np.int64)
    ends_at = np.cumsum(parts)
    begin = 0
    while begin < len(of_field):
        budget = (int(ends_at[begin - 1]) if begin else 0) + _AT_A_TIME
        end = max(begin + 1, int(np.searchsorted(ends_at, budget, side="right")))
        some = of_field[begin:end]
        begin = end
        owner, number, of = _cut(plane[some], _PART_MM)
        piece = some[owner]
        with np.errstate(under="ignore"):
            point = ends_mm[piece, 0, :] + ((number + 0.5) / of)[:, None] * along[piece]
        over = np.abs(point[:, 0] - centre_x) <= half
        over &= np.abs(point[:, 1] - centre_y) <= half
        piece, point = piece[over], point[over]
        from_a_drawn = np.minimum(from_drawn[joined[piece, 0]], from_drawn[joined[piece, 1]])
        within = np.zeros(len(piece), dtype=bool)
        for tree, of_part, widest in classes:
            distance, nearest = tree.query(point, distance_upper_bound=widest)
            there = np.flatnonzero(np.isfinite(distance))
            host = of_part[nearest[there]]
            beyond = from_a_drawn[there] > FIRST_STRETCH_RADII * host + _FIRST_STRETCH_MM
            within[there[(distance[there] < host) & beyond]] = True
        inside += np.bincount(piece[within], minlength=len(inside))
    counted = np.flatnonzero(inside)
    of_each = in_space[counted] / np.maximum(1, np.ceil(plane[counted] / _PART_MM))
    return float((of_each * inside[counted]).sum())


def through_each_other(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: Mapping[str, Any],
    centre_mm: tuple[float, float],
    field_mm: float,
) -> dict[str, Any]:
    """Vessels of a network that lie through each other over a field, by two rules on
    its graph: two numbers of the row of a scene that no drawing gives, because in a
    drawing two lumens through each other are one lumen, as at a junction.

    ``pairs_through_each_other`` is the number of pairs of pieces without a node in
    common whose axes cross in the plane over the field, its border included, and whose
    lumens lie through each other there: at the point where the axes cross, the two axes
    are nearer to each other along depth than the two lumen radii together. Every two
    pieces are such a pair, whatever their kinds. A crossing at the very end of a piece
    is counted with the piece that begins there, so that a vessel of several pieces is
    crossed once, and a piece that runs along the beam, shorter in the plane than a
    tenth of a nanometre, crosses nothing.

    ``length_mm_in_drawn_lumen`` is the length of axis, in space and in mm, of the
    pieces that are not drawn that lies over the field and inside the lumen of a drawn
    artery or vein, which is a piece of the roles ``interchange.TREE_ROLES``. Both are
    asked in parts of at most 2 um of their length in the plane. A part of a piece
    that is not drawn is inside where its middle lies nearer in space to the middle of
    a part of a drawn piece than the lumen radius of that piece: of the nearest such
    part among the drawn pieces of a like lumen (under 15 um, and from 15, 25, 40, 70
    and 120 um). A vessel that leaves a drawn vessel begins on its axis, which is no
    fault: a part counts only where it lies further along the vessels that are not
    drawn, from the nearest node at which one of them meets a drawn piece, than 1.2
    radii of the drawn piece and 5 um.

    These are the rules by which the measures of the capillary beds count lumens that
    run through lumens (``crossings_without_a_junction`` and ``inside_drawn_lumens``
    of ``vnv.capillary_anatomy``), on the field of a truth and with every piece of the
    tables that can reach it; tests hold the two against each other. Neither counts two
    vessels that run inside each other without their axes crossing in the plane where
    neither is drawn. The lumen that an artery and a vein both hold is a number of
    :func:`measures`, which draws them.

    ``ValueError`` names what is refused: tables without a column that is read, pieces
    that cannot be drawn as tubes, a description without its field and a field at the
    edge of its network, as :func:`volume` refuses them, because a piece that the tables
    lack could cross one that they have; and pieces that would have to be asked in more
    than 20 million parts of 2 um, which is 40 m of vessel about a field, or in more
    than 20 million pairs of parts near enough to cross.
    """
    centre_x, centre_y, side, _ = _pattern(centre_mm, field_mm, 1)
    joined = _joined(nodes, segments, (*_SEGMENT_COLUMNS, "role"))
    pieces = _tubes(nodes, segments, centre_x, centre_y, side)
    tubes.check_tubes(pieces, _ONE_A_SCAN)
    _check_edge(meta, (centre_x, centre_y, side, 1), pieces.ends_um, pieces.radius_um, 0.0)
    ends_mm = nodes[list(_NODE_COLUMNS)].to_numpy(dtype=np.float64)[joined]
    radius_mm = segments["radius"].to_numpy(dtype=np.float64)
    drawn = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    half = side / 2.0
    low, high = ends_mm[:, :, :2].min(axis=1), ends_mm[:, :, :2].max(axis=1)
    middle = np.array([centre_x, centre_y])

    def reaching(beyond: np.ndarray | float) -> np.ndarray:
        """Whether the axis of every piece can come within so many mm of the field."""
        grown = np.asarray(beyond, dtype=np.float64).reshape(-1, 1)
        met: np.ndarray = (high + grown >= middle - half) & (low - grown <= middle + half)
        return met.all(axis=1)

    reaches = reaching(0.0)
    # the drawn pieces by the classes of their lumen: of each class those whose own
    # lumen reaches the field say how wide the class is there, and every piece of the
    # class within that distance of the field can be the nearest to a place of it
    lumen_um = 2.0 * _UM_PER_MM * radius_mm
    with_lumen = drawn & reaching(radius_mm)
    edges = (0.0, *_HOST_LUMENS_UM, math.inf)
    hosts = []
    for least, under in zip(edges, edges[1:]):
        of_class = drawn & (lumen_um >= least) & (lumen_um < under)
        if (of_class & with_lumen).any():
            widest = float(radius_mm[of_class & with_lumen].max())
            hosts.append((np.flatnonzero(of_class & reaching(widest)), widest))
    looked_at = reaches.copy()
    for of_class, _ in hosts:
        looked_at[of_class] = True
    with np.errstate(under="ignore"):
        along = ends_mm[:, 1, :2] - ends_mm[:, 0, :2]
        plane = np.hypot(along[:, 0], along[:, 1])
    parts = float(np.maximum(1.0, np.ceil(plane[looked_at] / _PART_MM)).sum())
    if parts > _MOST_PARTS:
        raise ValueError(
            f"The pieces of the network about the field of {side:g} mm at ({centre_x:g}, "
            f"{centre_y:g}) are {float(plane[looked_at].sum()):,.0f} mm long in the "
            f"plane; vessels through each other are looked for in parts of "
            f"{_UM_PER_MM * _PART_MM:g} um, {_MOST_PARTS:,} at the most. Places of the "
            "network that are not in mm?"
        )
    field = (centre_x, centre_y, half)
    crossing = np.flatnonzero(reaches & (plane > _LEAST_IN_THE_PLANE_MM))
    return {
        "pairs_through_each_other": _pairs_through(
            ends_mm, radius_mm, joined, crossing, field
        ),
        "length_mm_in_drawn_lumen": _length_in_drawn_lumen(
            ends_mm,
            radius_mm,
            joined,
            len(nodes),
            drawn,
            np.flatnonzero(reaches & ~drawn),
            hosts,
            field,
        ),
    }


# ----------------------------------------------------------------------------
# a left eye, and the digest of a file
# ----------------------------------------------------------------------------
def _entry_of(folder: str, name: str) -> dict[str, Any] | None:
    """The entry of ``VOLUMES`` for an array of a file, by its name: its own, or that
    of the arrays of every slab."""
    entries = VOLUMES[folder]
    if name in entries:
        return entries[name]
    for pattern, entry in entries.items():
        if "<slab>" in pattern and name.startswith(pattern.split("<slab>")[0]):
            return entry
    return None


def flipped(arrays: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
    """The arrays of a volume file as an eye is written as a left eye: every array
    that has a column axis turned round along it, as the pictures of such an eye are.

    The arrays are those of a truth file, of a cells file or of a file of a scan
    (:func:`volume`, :func:`cells`, :func:`shown`); which axis of an array runs along
    the columns is read from ``VOLUMES``. Of a truth file ``origin_mm[2]`` and
    ``step_mm[2]`` are turned with it, so that the two lines at the head of the module
    hold as they are; of a file of a scan the x of every shift changes its sign, so
    that an A-scan read ``cover`` at the fine columns C + x of the file as written. The
    volume arrays come back as views, and nothing of them is copied; what is given is
    not changed. Turning twice gives the arrays that were given, but for a last digit
    of ``origin_mm[2]``: so the arrays of the file of an eye that is written as a left
    eye come back as those of the eye, the shifts of a scan among them.

    ``ValueError`` names what is no set of arrays of one of the three files: what is
    no mapping, arrays of no file or of two, an array that ``VOLUMES`` does not
    describe for the file, a missing array, an array of another type or of other axes
    than its entry gives, and a ``shift_px`` of another shape than the A-scans of
    ``shown`` in every volume.
    """
    if not isinstance(arrays, Mapping):
        raise ValueError(
            "The arrays of a volume file are a mapping from their names to the arrays, "
            f"as numpy.load reads the file; got a value of the type {type(arrays).__name__}."
        )
    folders = [
        folder
        for folder, key in (("truth", "lumen"), ("cells", "cover"), ("shown", "shown"))
        if key in arrays
    ]
    if len(folders) != 1:
        raise ValueError(
            "The arrays are those of no volume file: a truth file has 'lumen', a cells "
            f"file 'cover' and a file of a scan 'shown'; got {sorted(arrays)}."
        )
    entries = _held(arrays, folders[0])
    made = {}
    for name, array in arrays.items():
        axes = entries[name]["axes"]
        along = [axis for axis, of in enumerate(axes) if of.endswith("column")]
        made[name] = np.flip(array, axis=along[0]) if along else array
    if "shift_px" in made:
        made["shift_px"] = made["shift_px"] * np.array([-1, 1], dtype=made["shift_px"].dtype)
    if folders[0] == "truth":
        made["origin_mm"], made["step_mm"] = _as_left_eye(
            arrays["origin_mm"], arrays["step_mm"], np.shape(arrays["lumen"])[2]
        )
    return made


def digest(arrays: Mapping[str, np.ndarray]) -> str:
    """The SHA-256 of the arrays of a volume file as they are written: of the name,
    the type, the shape and the bytes of each, in the order of their names.

    It is of the arrays and not of a packed file, so whoever reads a file gets it on
    any machine, whatever library packed the file:

        digest = hashlib.sha256()
        for name in sorted(arrays):
            array = np.ascontiguousarray(arrays[name])
            digest.update(f"{name} {array.dtype.str} {array.shape}\\n".encode())
            digest.update(array.tobytes())
    """
    sha = hashlib.sha256()
    for name in sorted(arrays):
        array = np.ascontiguousarray(arrays[name])
        sha.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
        sha.update(array.tobytes())
    return sha.hexdigest()
