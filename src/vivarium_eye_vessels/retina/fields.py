"""What the capillary beds read of an eye in one box.

A capillary bed is grown by rules that know nothing of the retina
(:mod:`~vivarium_eye_vessels.retina.beds`): what the tissue is like where a tip stands,
growth is told by functions of the place. This module makes those functions for one box
of one eye, of the plan of the eye (:mod:`~vivarium_eye_vessels.retina.wiring`) and of
its layer model (:mod:`~vivarium_eye_vessels.retina.layers`).

    vessels = drawn(plan, box, params)              # the drawn vessels of the box
    fields = BedFields(plan, vessels, box, params)  # what the three beds read
    fields.length(1, x, y)                          # mm per mm^2 asked of the superficial bed
    fields.barrier(2, x, y)                         # what the intermediate bed may not enter
    fields.axis(3, x, y)                            # the axis to which the deep bed leans

**The box** is the built box of a field, ``(x0, x1, y0, y1)`` in mm as
:mod:`~vivarium_eye_vessels.retina.tissue` has a box: the field with its margin and with
the tissue that is built beyond it and not saved. The beds are grown on the box widened
by 0.08 mm on every side, the padded box. The beds are numbered as in the files of a
network: 1 the superficial, 2 the intermediate and 3 the deep bed.

**The drawn vessels** (:func:`drawn`). The segments of the drawn table both of whose
rows lie within 0.25 mm of the box are cut into straight pieces of at most
``tree_piece``. Every node gets its depth: that of a vessel of its calibre
(``Layers.vessel_depth``), and deeper where it passes under a vessel of the other type.
Where an artery crosses a vein the plan says which of the two lies on top; about a
crossing with the vein on top the artery goes under, elsewhere a vein goes under an
artery. An artery keeps the superficial bed away by a sleeve of its radius and the
clearance of the eye; a vein has none, and neither has a thin twig.

**The rules of the fovea.** The avascular zone and the inner edges of the two deeper
beds are closed lines about the fovea, each read as the radius of its polygon in a
direction. The barrier of the zone, the edges of the deeper beds, the dip of the
superficial bed, the pulls along and round the edges and the end of a sleeve before the
zone read these lines, and all of them are neutral farther than 0.75 mm outside the
line. A box applies them when it comes nearer to the fovea than the widest of the three
lines and those 0.75 mm, in both coordinates (``BedFields.near_fovea``); a box that
does not is the same tissue, because none of them touches a place of it. Its padding
may be touched by the weak end of one of them: the pull of the deep bed round the fovea
ends 0.70 mm outside the edge of that bed, 0.05 mm short of the 0.75. In a field with
side trees the first of the three lines is the one that the vessels make which arrive
at the zone (``BedFields.set_rim``), and the superficial bed has no dip. There the lines of
the three beds are told the place where they begin in every box, near or far: they lean
round the fovea over a way that is longer than those 0.75 mm, and parameters say how far
outside the edge of its bed the lines of a deeper one begin, which can be more as well.

**The lattice.** The length that is asked of a bed and the axis of a bed are read on a
square lattice of ``axis_pitch`` at absolute coordinates: the value at a place is that
of the centre of the cell that holds it, so that a place reads the same number in every
box. The lattice covers the padded box and one cell beyond it on every side, and a
place farther out reads the nearest cell of its border.

Every number that varies from place to place is a noise of the tissue or a hash of
whole numbers that name something in it; no random generator is made, and the plan and
the layer model are read and not changed. Lengths and depths are mm, depths below the
inner limiting membrane; places are in the frame of the growth engine, the fovea at the
origin and the disc at positive x. A parameter whose name ends in ``_um`` is in um.
What cannot be used is refused with ``ValueError``, in a sentence.
"""

from __future__ import annotations

import math
import operator
from collections.abc import Callable
from dataclasses import dataclass
from numbers import Integral, Real
from typing import Any

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    tissue,
    whatever_numpy_reports,
)
from vivarium_eye_vessels.retina.bed_params import PARAMS, parameters
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.retina.tissue import Box
from vivarium_eye_vessels.retina.wiring import EyePlan

_UM = 1e-3  # mm in one um
_SUPERFICIAL, _INTERMEDIATE, _DEEP = 1, 2, 3
_BEDS = (_SUPERFICIAL, _INTERMEDIATE, _DEEP)
_DEEPER_BEDS = (_INTERMEDIATE, _DEEP)
_BED_NAMES = {_SUPERFICIAL: "superficial", _INTERMEDIATE: "intermediate", _DEEP: "deep"}

# Numbers that stand in the rules themselves: a change of one is a change of the rule.
# mm: the rows of the drawn table are taken this far beyond the box, and the beds are
# grown on the box widened by the second number.
_BEYOND_THE_BOX = 0.25
_PAD = 0.08
# mm: a rule of the fovea is neutral this far outside the line that it reads.
_NEUTRAL_BEYOND = 0.75
# mm between the points of the inner edges of the intermediate and of the deep bed. The
# spacing of the declared outline is the parameter ring_spacing.
_EDGE_SPACING = {_INTERMEDIATE: 0.040, _DEEP: 0.042}
# The name under which the layer model has where a deeper bed begins: the um by which the
# inner retina is thicker at its inner edge than at the edge of the avascular zone.
_BEGINS = {_INTERMEDIATE: "rise_icp", _DEEP: "rise_dcp"}
# Disc radii from the centre of the disc: no tip enters nearer than the first, and no
# place of a deeper bed lies nearer than the second.
_DISC_BARRED = 0.98
_DISC_WITHOUT_PLACES = 1.03
# Where an artery crosses a vein and the vein lies on top, the nodes within this (mm) and
# so many times both radii of the crossing point change roles: there the artery goes
# under.
_CROSSING_REACH = 0.020
_CROSSING_RADII = 1.5
# A node goes under each of this many nearest nodes of the other type within this
# distance (mm), as far as it lies beside or under them: the lowering fades over the third
# number (mm) of clear distance between the two walls. It is done so many times; the
# second time changes nothing, because no node that goes under is one that another goes
# under.
_LOWERED_UNDER = 3
_LOWERING_REACH = 0.3
_LOWERING_FADE = 0.03
_LOWERING_PASSES = 2
# mm: an artery whose lower wall lies within the first distance of the superficial sheet
# has its whole sleeve, and none where the sheet passes more than the second farther
# beneath.
_SHEET_NEAR = 0.03
_SHEET_FADE = 0.04
# mm: how far a place looks for the nearest node with a sleeve, and for the nearest drawn
# node under which the superficial sheet is lowered.
_SLEEVE_SEARCH = 0.2
_UNDER_SEARCH = 0.08
# Capillary lumens: the widest capillary, which has to pass under a drawn vessel.
_WIDEST_CAPILLARY = 1.5
# mm from a collecting venule: the swirl of the venule is whole from the first distance,
# and the pull to the venule from the second.
_SWIRL_WHOLE_FROM = 0.15
_PULL_WHOLE_FROM = 0.03
# The draws of the stream of the levels of the intermediate bed: of a strand, of a
# junction.
_STRAND_LEVEL, _JUNCTION_LEVEL = 21, 22
# The components of the stream of noise of each use.
_ONLY_COMPONENT = 0

_Line = tuple[np.ndarray, np.ndarray]
_Triple = tuple[np.ndarray, np.ndarray, np.ndarray]


def _smoothstep(t: np.ndarray | float) -> np.ndarray:
    """0 up to t = 0, 1 from t = 1, and 3 t^2 - 2 t^3 between."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _rotate(
    hx: np.ndarray, hy: np.ndarray, angle: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The vectors (hx, hy) turned by ``angle``, counter-clockwise."""
    cosine, sine = np.cos(angle), np.sin(angle)
    return hx * cosine - hy * sine, hx * sine + hy * cosine


def _checked_box(box: Box) -> Box:
    """The four numbers of a box, or an error that says what a box is."""
    try:
        numbers = all(isinstance(value, Real) for value in box)
        x0, x1, y0, y1 = (float(value) if numbers else math.nan for value in box)
    except (TypeError, ValueError):
        ordered = False
    else:
        ordered = all(map(math.isfinite, (x0, x1, y0, y1))) and x0 <= x1 and y0 <= y1
    if not ordered:
        raise ValueError(
            "A box is x0, x1, y0, y1 in mm: four finite numbers with x0 <= x1 and "
            f"y0 <= y1; got {box!r}."
        )
    return x0, x1, y0, y1


def padded(box: Box) -> Box:
    """The box on which the beds of a built box are grown: that box widened by 0.08 mm on
    every side."""
    x0, x1, y0, y1 = _checked_box(box)
    return x0 - _PAD, x1 + _PAD, y0 - _PAD, y1 + _PAD


def in_box(
    box: Box, x: np.ndarray | float, y: np.ndarray | float, pad: float = 0.0
) -> np.ndarray:
    """Whether places lie in a box that is widened by ``pad`` mm on every side, its
    border included (bool, one per place). A box is x0, x1, y0, y1."""
    x0, x1, y0, y1 = _checked_box(box)
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return (x >= x0 - pad) & (x <= x1 + pad) & (y >= y0 - pad) & (y <= y1 + pad)


def _in_force(params: dict[str, Any] | None) -> dict[str, Any]:
    """The parameters of the beds in force, or an error for those that the fields
    cannot read: a length that is not above 0 where something is divided by it, and a
    pair between whose two values something fades and that does not rise."""
    p = bed_params.parameters(params)
    lengths = ("tree_piece", "axis_pitch", "vessel_band", "ring_band", "sleeve_band")
    for name in (*lengths, "icp_level_run", "edge_band"):
        values = p[name] if isinstance(p[name], tuple) else (p[name],)
        if not all(value > 0.0 for value in values):
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a length above 0 mm, like "
                f"{bed_params.PARAMS[name]}; got {p[name]}."
            )
    for name in (
        "sleeve_kept_um",
        "sleeve_twig_um",
        "sleeve_from_ring",
        "under_reach_um",
        "axis_rim_from",
        "axis_rim",
        "axis_radial_reach",
        "axis_vortex_reach",
        "ring_warp_reach",
    ):
        if not p[name][0] < p[name][1]:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds takes two values of which the "
                f"second is the larger, like {bed_params.PARAMS[name]}; got {p[name]}."
            )
    if any(
        later <= sooner for sooner, later in zip(p["foveal_dip"][1:], p["foveal_dip"][2:])
    ):
        raise ValueError(
            "Parameter 'foveal_dip' of the capillary beds takes a share and three "
            "distances that rise: where the band begins, where it is deepest and where it "
            f"ends, like {bed_params.PARAMS['foveal_dip']}; got {p['foveal_dip']}."
        )
    return p


def _bed(bed: int, among: tuple[int, ...], what: str) -> int:
    """The number of a bed that has ``what``, or an error that says which beds do."""
    whole = isinstance(bed, Integral) and not isinstance(bed, (bool, np.bool_))
    if not whole or bed not in among:
        named = ", ".join(f"{number} ({_BED_NAMES[number]})" for number in among)
        raise ValueError(f"{what} is said of the beds {named}; got bed {bed!r}.")
    return operator.index(bed)


def _places(
    x: np.ndarray | float, y: np.ndarray | float
) -> tuple[np.ndarray, np.ndarray, tuple[int, ...]]:
    """The coordinates of places as two flat arrays, and the shape that they have
    together; or an error for a place without two finite coordinates."""
    x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError(
            "A place has an x and a y, finite numbers of mm; some of those given have not."
        )
    return x.ravel(), y.ravel(), x.shape


# ----------------------------------------------------------------------------------
# closed lines about the fovea
# ----------------------------------------------------------------------------------
def _as_line(polygon: np.ndarray) -> _Line:
    """A closed polygon about the fovea as a line: the directions of its points in
    their order, with the last before the first and the first after the last, and the
    radii of the points. The radius of the line in a direction is linear in the
    direction between two neighbouring points."""
    angle = np.arctan2(polygon[:, 1], polygon[:, 0])
    order = np.argsort(angle)
    turned, radius = angle[order], np.hypot(polygon[order, 0], polygon[order, 1])
    return (
        np.r_[turned[-1] - 2 * np.pi, turned, turned[0] + 2 * np.pi],
        np.r_[radius[-1], radius, radius[0]],
    )


def _radius(line: _Line, theta: np.ndarray) -> np.ndarray:
    """The radius of a line in the directions ``theta``, radians as atan2 gives them."""
    return np.interp(theta, line[0], line[1])


def _beyond(line: _Line, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How far places lie outside a line, mm; negative inside it."""
    return np.hypot(x, y) - _radius(line, np.arctan2(y, x))


@dataclass(frozen=True)
class _Edges:
    """The three closed lines about the fovea that the beds of an eye read: by the
    number of a bed, the polygon of its inner edge and that polygon as a line; and the
    distance from the fovea beyond which no rule that reads them acts."""

    polygons: dict[int, np.ndarray]
    lines: dict[int, _Line]
    reach: float


def _edges(layers: Layers, params: dict[str, Any]) -> _Edges:
    """The declared outline of the avascular zone and the inner edges of the
    intermediate and of the deep bed of an eye."""
    polygons = {_SUPERFICIAL: layers.inner_edge(0.0, params["ring_spacing"])}
    for bed in _DEEPER_BEDS:
        polygons[bed] = layers.inner_edge(layers.params[_BEGINS[bed]][2], _EDGE_SPACING[bed])
    widest = max(float(np.hypot(*polygon.T).max()) for polygon in polygons.values())
    lines = {bed: _as_line(polygon) for bed, polygon in polygons.items()}
    return _Edges(polygons, lines, widest + _NEUTRAL_BEYOND)


def _comes_near(box: Box, reach: float) -> bool:
    """Whether a box comes nearer to the fovea than ``reach`` in both coordinates."""
    x0, x1, y0, y1 = box
    return bool(max(x0, -x1) < reach and max(y0, -y1) < reach)


# ----------------------------------------------------------------------------------
# the drawn vessels of a box
# ----------------------------------------------------------------------------------
_NODE_ARRAYS = {
    "x": np.float64,
    "y": np.float64,
    "depth": np.float64,
    "radius": np.float64,
    "vtype": np.int64,
    "row": np.int64,
    "sleeve": np.float64,
    "has_sleeve": np.bool_,
    "on_twig": np.bool_,
}
_PIECE_ARRAYS = {"a": np.int64, "b": np.int64, "segment": np.int64}
_CROSSING_COLUMNS = ("x", "y", "artery_on_top", "artery", "vein")


@dataclass(frozen=True, eq=False)
class Drawn:
    """The drawn vessels of one box: the arterioles and venules of the drawn table,
    cut into short straight pieces, with their depth, their sleeves and their
    crossings. :func:`drawn` makes it; its arrays are not to be written, and two of
    them are equal when they are the same object.

    One entry per node:

    ``x``, ``y``, ``depth``
        Its place, mm, and the depth of the centre of its lumen below the inner
        limiting membrane, after the vessels that cross were taken apart.
    ``radius``, ``vtype``
        The radius of the lumen, mm, and the type (1 artery, 2 vein) of the segment
        on which the node lies; a row has those of its own segment.
    ``row``
        The row of the drawn table that the node is, -1 for a point between two rows.
    ``sleeve``
        The sleeve number of the node, mm: how far from its axis an artery keeps the
        superficial bed. It is given also where it is too narrow to count as a sleeve,
        and is 0 on a vein.
    ``has_sleeve``
        Whether the node has a sleeve: its sleeve number reaches more than
        ``sleeve_least_um`` beyond its wall.
    ``on_twig``
        Whether the node lies on a twig below its topmost row: the rows of a twig but
        the topmost, and the points between on their segments. A row whose own
        segment is none of the box, its parent lying beyond what the box holds, is
        not counted.

    One entry per piece:

    ``a``, ``b``
        Its two nodes: a piece runs from ``a``, its end on the side of its row, to
        ``b``, its end on the side of the parent of that row, towards the root.
    ``segment``
        The row of the drawn table of whose segment the piece is a part.

    The nodes stand in an order of the eye: the rows that are an end of a segment of
    the box, in the order of their numbers; then the points between, segment after
    segment in the order of the rows, and on a segment from its row towards the
    parent. The pieces stand segment after segment in the same order.

    ``crossings`` has one row for every place at which a segment of an artery crosses
    a segment of a vein: ``x``, ``y`` (mm, as computed on the arterial segment),
    ``artery_on_top`` (whether the artery lies above the vein there) and ``artery``
    and ``vein`` (the rows of the drawn table whose segments cross). ``box`` is the box
    for which all this was made.
    """

    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    radius: np.ndarray
    vtype: np.ndarray
    row: np.ndarray
    sleeve: np.ndarray
    has_sleeve: np.ndarray
    on_twig: np.ndarray
    a: np.ndarray
    b: np.ndarray
    segment: np.ndarray
    crossings: pd.DataFrame
    box: Box

    def __post_init__(self) -> None:
        """Hold the arrays to what they are: one entry per node or per piece, of
        their types, and closed to writing."""
        object.__setattr__(self, "box", _checked_box(self.box))
        for kind, arrays in (("node", _NODE_ARRAYS), ("piece", _PIECE_ARRAYS)):
            shapes = {name: np.shape(getattr(self, name)) for name in arrays}
            if (
                any(len(shape) != 1 for shape in shapes.values())
                or len(set(shapes.values())) > 1
            ):
                raise ValueError(
                    f"The drawn vessels of a box have one entry per {kind} in each of "
                    f"{list(arrays)}, flat arrays of one length; got the shapes {shapes}."
                )
            for name, dtype in arrays.items():
                held = np.array(getattr(self, name), dtype=dtype)
                held.setflags(write=False)
                object.__setattr__(self, name, held)
        ends = np.r_[self.a, self.b]
        outside = (ends < 0) | (ends >= len(self.x))
        if outside.any():
            raise ValueError(
                "A piece of a drawn vessel runs between two of the nodes; "
                f"{int(outside.sum())} ends of pieces are none of the {len(self.x)}."
            )
        if not np.isin(self.vtype, (ARTERY, VEIN)).all():
            raise ValueError(
                f"A drawn vessel is an artery ({ARTERY}) or a vein ({VEIN}); got the "
                f"types {np.unique(self.vtype).tolist()}."
            )
        table = self.crossings
        if not isinstance(table, pd.DataFrame) or list(table.columns) != list(
            _CROSSING_COLUMNS
        ):
            raise ValueError(
                "The crossings of the drawn vessels are a table with the columns "
                f"{list(_CROSSING_COLUMNS)}; got {getattr(table, 'columns', table)!r}."
            )


def _crossings(
    x: np.ndarray, y: np.ndarray, parent: np.ndarray, vtype: np.ndarray, segments: np.ndarray
) -> dict[str, np.ndarray]:
    """Where a segment of an artery crosses a segment of a vein, among the segments
    of the rows ``segments`` of a drawn table: the place as it is computed on the
    arterial segment, and the rows of the two segments. They stand in the order of the
    arterial rows and, for one of them, of the venous rows."""
    arterial = segments[vtype[segments] == ARTERY]
    venous = segments[vtype[segments] == VEIN]
    if len(arterial) == 0 or len(venous) == 0:
        none, no_row = np.zeros(0), np.zeros(0, np.int64)
        return {"x": none, "y": none.copy(), "artery": no_row, "vein": no_row.copy()}
    ax0, ay0, ax1, ay1 = x[arterial], y[arterial], x[parent[arterial]], y[parent[arterial]]
    vx0, vy0, vx1, vy1 = x[venous], y[venous], x[parent[venous]], y[parent[venous]]
    middles = cKDTree(np.column_stack([0.5 * (vx0 + vx1), 0.5 * (vy0 + vy1)]))
    # two segments that cross have their middles no farther apart than half the sum of
    # their lengths
    reach = (
        0.5 * (np.hypot(ax1 - ax0, ay1 - ay0).max() + np.hypot(vx1 - vx0, vy1 - vy0).max())
        + 1e-6
    )
    near = middles.query_ball_point(
        np.column_stack([0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)]), reach
    )
    ia = np.repeat(np.arange(len(arterial)), [len(found) for found in near])
    iv = (
        np.concatenate([np.asarray(found, np.int64) for found in near])
        if len(ia)
        else np.zeros(0, np.int64)
    )
    dx1, dy1 = ax1[ia] - ax0[ia], ay1[ia] - ay0[ia]
    dx2, dy2 = vx1[iv] - vx0[iv], vy1[iv] - vy0[iv]
    cross = dx1 * dy2 - dy1 * dx2
    cross = np.where(np.abs(cross) < 1e-15, np.nan, cross)
    s = ((vx0[iv] - ax0[ia]) * dy2 - (vy0[iv] - ay0[ia]) * dx2) / cross
    t = ((vx0[iv] - ax0[ia]) * dy1 - (vy0[iv] - ay0[ia]) * dx1) / cross
    hit = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
    return {
        "x": ax0[ia][hit] + s[hit] * dx1[hit],
        "y": ay0[ia][hit] + s[hit] * dy1[hit],
        "artery": arterial[ia[hit]],
        "vein": venous[iv[hit]],
    }


def _lower(
    depth: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    radius: np.ndarray,
    lower: np.ndarray,
    upper: np.ndarray,
    upper_tree: cKDTree,
    allowed: np.ndarray,
    gap: float,
) -> None:
    """Lower the nodes ``lower`` under those of ``upper`` that lie over or closely
    beside them, in ``depth``: under each of the nearest nodes of ``upper``, by both
    radii and the gap where the lumens would touch, less with the clear distance
    between the walls. Only nodes that are both ``allowed`` are taken."""
    distance, nearest = upper_tree.query(
        np.column_stack([x[lower], y[lower]]),
        k=_LOWERED_UNDER,
        distance_upper_bound=_LOWERING_REACH,
    )
    for column in range(_LOWERED_UNDER):
        ok = np.isfinite(distance[:, column]) & allowed[lower]
        above = upper[np.minimum(nearest[:, column], len(upper) - 1)]
        ok &= allowed[above]
        need = radius[above] + radius[lower] + gap
        clear = distance[:, column] - (radius[above] + radius[lower])
        amount = _smoothstep(1.0 - clear / _LOWERING_FADE) * ok
        depth[lower] = np.maximum(
            depth[lower], np.where(amount > 0, depth[above] + need * amount, 0.0)
        )


def _taken_apart(
    depth: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    radius: np.ndarray,
    vtype: np.ndarray,
    crossings: dict[str, np.ndarray],
    radius_of_row: np.ndarray,
    gap: float,
) -> np.ndarray:
    """The depth of the nodes of the drawn vessels after arteries and veins were
    taken apart where they cross or run beside each other.

    About a crossing in which the vein lies on top, as far as the two vessels are
    wide, the vein keeps its depth and the artery goes under it; everywhere else a
    vein goes under the artery that lies over it or closer beside it than their
    walls allow. ``radius_of_row`` is the radius of every row of the drawn table.
    """
    depth = depth.copy()
    arteries, veins = np.flatnonzero(vtype == ARTERY), np.flatnonzero(vtype == VEIN)
    if len(arteries) == 0 or len(veins) == 0:
        return depth
    artery_tree = cKDTree(np.column_stack([x[arteries], y[arteries]]))
    vein_tree = cKDTree(np.column_stack([x[veins], y[veins]]))
    vein_first = np.zeros(len(x), bool)
    under = np.flatnonzero(~crossings["artery_on_top"])
    if len(under):
        spots = np.column_stack([crossings["x"][under], crossings["y"][under]])
        reach = _CROSSING_REACH + _CROSSING_RADII * (
            radius_of_row[crossings["artery"][under]]
            + radius_of_row[crossings["vein"][under]]
        )
        for members, tree in ((veins, vein_tree), (arteries, artery_tree)):
            for found in tree.query_ball_point(spots, reach):
                vein_first[members[found]] = True
    for _ in range(_LOWERING_PASSES):
        _lower(depth, x, y, radius, veins, arteries, artery_tree, ~vein_first, gap)
        _lower(depth, x, y, radius, arteries, veins, vein_tree, vein_first, gap)
    return depth


def _clearance(
    key: np.uint64, layers: Layers, params: dict[str, Any], x: np.ndarray, y: np.ndarray
) -> np.ndarray:
    """The clearance beside an artery at places, mm: the trait ``free_zone`` of the eye times
    ``sleeve_scale``, wider and narrower from place to place by ``sleeve_ragged``."""
    ragged, *wavelengths = params["sleeve_ragged"]
    waves = tissue.waves(
        key, tissue.STREAMS["sleeve"], tuple(wavelengths), component=_ONLY_COMPONENT
    )
    wider = np.clip(tissue.noise(np.column_stack([x, y]), waves), -2.0, 2.0)
    return _UM * params["sleeve_scale"] * layers.traits["free_zone"] * (1.0 + ragged * wider)


def _share_of_a_sleeve(lumen_um: np.ndarray, between: tuple[float, float]) -> np.ndarray:
    """The share of its sleeve that an artery has by its lumen: 0 up to the first of two
    lumens and 1 from the second on."""
    none, whole = between
    return np.clip((lumen_um - none) / (whole - none), 0.0, 1.0)


def _share_from_a_line(
    line: _Line, between: tuple[float, float], x: np.ndarray, y: np.ndarray
) -> np.ndarray:
    """The share of its sleeve that an artery has at places by how far these lie outside a
    line about the fovea: 0 up to the first of two distances and 1 from the second on."""
    nearest, whole = between
    return _smoothstep((_beyond(line, x, y) - nearest) / (whole - nearest))


@whatever_numpy_reports
def drawn(
    plan: EyePlan, box: Box, params: dict[str, Any], also: np.ndarray | None = None
) -> Drawn:
    """The drawn vessels of a box: the pieces of the drawn table of an eye there, with
    their depth, their crossings and their sleeves.

    ``plan`` is the plan of the eye, ``box`` the built box of a field (x0, x1, y0, y1
    in mm) and ``params`` the parameters of the beds in force, or overrides of
    ``PARAMS``, refused as ``parameters`` refuses them. Taken are the segments of the
    drawn table both of whose rows lie in the box widened by 0.25 mm; :class:`Drawn`
    says what is returned and in which order. A segment that passes the border of the
    box with a row beyond that quarter mm is not taken, so the vessels of the box
    itself are complete while no segment of the table is longer than 0.25 mm. ``also``
    names rows of the drawn table whose segments are taken as well, wherever their ends
    lie: those of which whoever asks knows that something in the box stands on them.

    The depth of a node is ``Layers.vessel_depth`` of its place, its radius and its
    type, and more where the node passes under a vessel of the other type. Which
    vessel lies on top where an artery crosses a vein is the plan's
    (``EyePlan.artery_on_top``, asked with the crossing point as it is computed).
    Within 0.02 mm and one and a half times both radii of a crossing with the vein on
    top, every artery goes under every vein; everywhere else a vein goes under an
    artery. A node goes under each of the three nearest nodes of the other kind
    within 0.3 mm: by both radii and ``crossing_gap_um`` where their walls would
    touch, and by less over the next 0.03 mm of clear distance.

    The sleeve number of a node of an artery is (radius + clearance) x a x b x f. The
    clearance is the trait ``free_zone`` of the eye times ``sleeve_scale``, wider and
    narrower along the vessel by a noise of the tissue (``sleeve_ragged``); a rises
    from 0 to 1 between the two lumens of ``sleeve_kept_um``, and on a twig between
    those of ``sleeve_twig_um``; b is 1 where the lower wall of the vessel lies within
    30 um of the superficial sheet and 0 where the sheet passes 70 um or more beneath;
    f rises from 0 to 1 between the two distances of ``sleeve_from_ring`` outside the
    declared outline of the avascular zone, where the box applies the rules of the
    fovea, and is 1 elsewhere.
    """
    if not isinstance(plan, EyePlan):
        raise ValueError(
            "The drawn vessels of a box are made of the plan of an eye, a "
            f"wiring.EyePlan; got {type(plan).__name__}."
        )
    p = _in_force(params)
    box = _checked_box(box)
    layers, table = plan.layers, plan.table
    x, y = table["x"].to_numpy(dtype=float), table["y"].to_numpy(dtype=float)
    parent = table["parent"].to_numpy(dtype=np.int64)
    radius_of_row = table["radius"].to_numpy(dtype=float)
    type_of_row = table["vtype"].to_numpy(dtype=np.int64)
    twig = table["twig"].to_numpy(dtype=np.int64)

    # the segments of the box, by the rows at their lower ends, and its nodes
    near = in_box(box, x, y, _BEYOND_THE_BOX)
    taken = near & (parent >= 0) & near[np.maximum(parent, 0)]
    if also is not None and len(also):
        if np.min(also) < 0 or np.max(also) >= len(x) or (parent[also] < 0).any():
            raise ValueError(
                "The segments that the drawn vessels of a box have besides are named by rows "
                f"of the drawn table that have a parent, of {len(x)} rows; some of those given "
                "are none."
            )
        taken[also] = True
    segments = np.flatnonzero(taken)
    above = parent[segments]
    rows = np.unique(np.r_[segments, above])
    node_of_row = np.full(len(x), -1, np.int64)
    node_of_row[rows] = np.arange(len(rows))
    length = np.hypot(x[segments] - x[above], y[segments] - y[above])
    pieces = np.maximum(1, np.ceil(length / p["tree_piece"]).astype(int))
    between = np.repeat(np.arange(len(segments)), pieces - 1)
    first = np.cumsum(pieces - 1) - (pieces - 1)
    share = (np.arange(len(between)) - first[between] + 1) / pieces[between]
    node_x = np.r_[x[rows], x[segments][between] * (1 - share) + x[above][between] * share]
    node_y = np.r_[y[rows], y[segments][between] * (1 - share) + y[above][between] * share]
    node_radius = np.r_[radius_of_row[rows], radius_of_row[segments][between]]
    node_type = np.r_[type_of_row[rows], type_of_row[segments][between]]
    node_row = np.r_[rows, np.full(len(between), -1, np.int64)]

    of_segment = np.repeat(np.arange(len(segments)), pieces)
    number = np.arange(len(of_segment)) - (np.cumsum(pieces) - pieces)[of_segment]
    point = len(rows) + np.arange(len(between))
    point = point if len(point) else np.zeros(1, np.int64)
    last = max(len(between) - 1, 0)
    a = np.where(
        number == 0,
        node_of_row[segments][of_segment],
        point[np.clip(first[of_segment] + number - 1, 0, last)],
    )
    b = np.where(
        number == pieces[of_segment] - 1,
        node_of_row[above][of_segment],
        point[np.clip(first[of_segment] + number, 0, last)],
    )
    segment = segments[of_segment]

    # depth, and the vessels that cross taken apart
    crossings = _crossings(x, y, parent, type_of_row, segments)
    crossings["artery_on_top"] = np.asarray(
        plan.artery_on_top(crossings["x"], crossings["y"]), dtype=bool
    )
    depth = _taken_apart(
        layers.vessel_depth(node_x, node_y, node_radius, node_type),
        node_x,
        node_y,
        node_radius,
        node_type,
        crossings,
        radius_of_row,
        _UM * p["crossing_gap_um"],
    )

    # the sleeves of the arteries
    edges = _edges(layers, p)
    below_the_topmost = (twig >= 0) & (twig[np.maximum(parent, 0)] == twig)
    on_twig = np.zeros(len(node_x), bool)
    on_twig[a[below_the_topmost[segment]]] = True
    lumen_um = 2e3 * node_radius
    by_lumen = np.where(
        on_twig,
        _share_of_a_sleeve(lumen_um, p["sleeve_twig_um"]),
        _share_of_a_sleeve(lumen_um, p["sleeve_kept_um"]),
    )
    from_ring = np.ones(len(node_x))
    if _comes_near(box, edges.reach):
        from_ring = _share_from_a_line(
            edges.lines[_SUPERFICIAL], p["sleeve_from_ring"], node_x, node_y
        )
    clearance = _clearance(tissue.seed_key(plan.seed), layers, p, node_x, node_y)
    below = layers.bed_depth(_SUPERFICIAL, node_x, node_y) - (depth + node_radius)
    by_sheet = np.clip(1.0 - (below - _SHEET_NEAR) / _SHEET_FADE, 0.0, 1.0)
    sleeve = np.zeros(len(node_x))
    arteries = node_type == ARTERY
    sleeve[arteries] = ((node_radius + clearance) * by_lumen * by_sheet * from_ring)[arteries]
    has_sleeve = sleeve > node_radius + _UM * p["sleeve_least_um"]

    return Drawn(
        x=node_x,
        y=node_y,
        depth=depth,
        radius=node_radius,
        vtype=node_type,
        row=node_row,
        sleeve=sleeve,
        has_sleeve=has_sleeve,
        on_twig=on_twig,
        a=a,
        b=b,
        segment=segment,
        crossings=pd.DataFrame({name: crossings[name] for name in _CROSSING_COLUMNS}),
        box=box,
    )


# ----------------------------------------------------------------------------------
# the lattice on which a bed reads its length and its axis
# ----------------------------------------------------------------------------------
class _Lattice:
    """The values of a function of the place on a square lattice at absolute
    coordinates, read at the cell of a place: the same number for a place in every box
    that holds it.

    The lattice has the cells of ``pitch`` mm that the box touches and one cell more
    on every side, and holds what ``function(x, y)`` returns at their centres: a tuple
    of arrays, one value per place each. A place beyond the lattice reads the nearest
    cell of its border.
    """

    def __init__(
        self,
        box: Box,
        pitch: float,
        function: Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, ...]],
    ) -> None:
        x0, x1, y0, y1 = box
        self._pitch = pitch
        self._i0 = int(np.floor(x0 / pitch)) - 1
        self._j0 = int(np.floor(y0 / pitch)) - 1
        self._columns = int(np.floor(x1 / pitch)) + 2 - self._i0
        self._rows = int(np.floor(y1 / pitch)) + 2 - self._j0
        centre_x, centre_y = np.meshgrid(
            (self._i0 + np.arange(self._columns) + 0.5) * pitch,
            (self._j0 + np.arange(self._rows) + 0.5) * pitch,
        )
        self._values = tuple(
            np.asarray(values).reshape(self._rows, self._columns)
            for values in function(centre_x.ravel(), centre_y.ravel())
        )

    def __call__(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, ...]:
        """What the cells of the places ``x``, ``y`` hold, one array per value."""
        column = np.floor(np.asarray(x) / self._pitch).astype(np.int64) - self._i0
        row = np.floor(np.asarray(y) / self._pitch).astype(np.int64) - self._j0
        column = np.clip(column, 0, self._columns - 1)
        row = np.clip(row, 0, self._rows - 1)
        return tuple(values[row, column] for values in self._values)

    def holds(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Which of the places ``x``, ``y`` lie in a cell of the lattice."""
        column = np.floor(np.asarray(x) / self._pitch) - self._i0
        row = np.floor(np.asarray(y) / self._pitch) - self._j0
        inside = (column >= 0) & (column < self._columns)
        return inside & (row >= 0) & (row < self._rows)

    def take_off(
        self,
        x: np.ndarray,
        y: np.ndarray,
        from_x: np.ndarray,
        from_y: np.ndarray,
        passes: int,
    ) -> None:
        """Take the length of straight pieces near every cell off the first value of
        the cell, not below 0. A piece runs from (``from_x``, ``from_y``) to (``x``,
        ``y``).

        Every piece is counted in the cell of its middle with its length in the plane,
        on an array that reaches ``passes`` cells beyond the lattice on every side; a
        piece whose middle lies beyond that is left out. The sums, over the area of a
        cell, are smoothed by ``passes`` passes of (1, 2, 1) / 4 along x and then as
        many along y, with 0 beyond the array. A pass reaches one cell, so a cell of
        the lattice is given what all the pieces give it, whatever lattice holds it:
        the same bits in every box, given the same pieces in the same order. The
        arithmetic is sums, differences, products, quotients and one square root a
        piece.
        """
        pitch = self._pitch
        i0, j0 = self._i0 - passes, self._j0 - passes
        columns, rows = self._columns + 2 * passes, self._rows + 2 * passes
        dx, dy = x - from_x, y - from_y
        long = np.sqrt(dx * dx + dy * dy)
        column = np.floor(0.5 * (x + from_x) / pitch).astype(np.int64) - i0
        row = np.floor(0.5 * (y + from_y) / pitch).astype(np.int64) - j0
        on = (column >= 0) & (column < columns) & (row >= 0) & (row < rows)
        per_cell = np.bincount(
            row[on] * columns + column[on], weights=long[on], minlength=rows * columns
        )
        near = per_cell.reshape(rows, columns) / (pitch * pitch)
        for axis in (1, 0):
            for _ in range(passes):
                near = _one_pass(near, axis)
        near = near[passes : passes + self._rows, passes : passes + self._columns]
        self._values = (np.maximum(self._values[0] - near, 0.0), *self._values[1:])


def _one_pass(values: np.ndarray, axis: int) -> np.ndarray:
    """One pass of (1, 2, 1) / 4 along an axis of a table; beyond the table stands 0."""
    padded = np.zeros([n + (2 if k == axis else 0) for k, n in enumerate(values.shape)])
    middle = [slice(None), slice(None)]
    middle[axis] = slice(1, -1)
    padded[tuple(middle)] = values
    before, after = [slice(None), slice(None)], [slice(None), slice(None)]
    before[axis], after[axis] = slice(0, -2), slice(2, None)
    return 0.25 * (padded[tuple(before)] + padded[tuple(after)]) + 0.5 * values


def _mean_axis(parts: list[_Triple]) -> _Triple:
    """The weighted mean of directions whose sign does not matter, as vectors of the
    doubled angle: the unit vector of the mean axis and its coherence, 0 where the
    directions cancel or have no weight and 1 where all agree with a weight of 1 or
    more. A part is (ux, uy, weight)."""
    cosine: np.ndarray | float = 0.0
    sine: np.ndarray | float = 0.0
    total: np.ndarray | float = 0.0
    for ux, uy, weight in parts:
        cosine = cosine + weight * (ux * ux - uy * uy)
        sine = sine + weight * (2 * ux * uy)
        total = total + weight
    angle = 0.5 * np.arctan2(sine, cosine)
    coherence = np.hypot(cosine, sine) / np.maximum(total, 1e-9) * np.minimum(total, 1.0)
    return np.cos(angle), np.sin(angle), np.clip(coherence, 0.0, 1.0)


def _deepest(*parts: _Triple) -> _Triple:
    """Of several barriers the one in whose margin a place lies deepest, and of equal
    ones the first: its depth, not below 0, and its direction out."""
    depth, out_x, out_y = parts[0]
    for deeper, to_x, to_y in parts[1:]:
        use = deeper > depth
        depth = np.where(use, deeper, depth)
        out_x, out_y = np.where(use, to_x, out_x), np.where(use, to_y, out_y)
    return np.maximum(depth, 0.0), out_x, out_y


def _before_an_edge(
    x: np.ndarray, y: np.ndarray, line: _Line, band: float, shift: float
) -> _Triple:
    """The margin before a closed line about the fovea: how deep places lie in it,
    and the direction away from the fovea. The depth is 1 on the line moved outward
    by ``shift`` - 1 bands and falls by one per ``band`` mm outward."""
    r = np.hypot(x, y)
    limit = _radius(line, np.arctan2(y, x))
    safe = np.maximum(r, 1e-9)
    return (limit + shift * band - r) / band, x / safe, y / safe


class BedFields:
    """What the three capillary beds read of an eye in one box.

    ``plan`` is the plan of the eye, ``drawn`` its drawn vessels in the box
    (:func:`drawn`, made for the same box), ``box`` the built box of the field (x0,
    x1, y0, y1 in mm) and ``params`` the parameters of the beds in force, or overrides
    of ``PARAMS``. The beds are numbered 1 (superficial), 2 (intermediate) and 3
    (deep); a method that has nothing to say of a bed refuses it. Places ``x`` and
    ``y`` are numbers or arrays that broadcast together, in mm, and every answer has
    their shape.

    ``box``, ``padded_box``
        The built box, and the box on which the beds are grown: the built box widened
        by 0.08 mm on every side.
    ``near_fovea``
        Whether the box applies the rules of the fovea: it comes nearer to the fovea,
        in both coordinates, than the widest of the three lines about it and 0.75 mm.
    ``outline``
        The declared outline of the avascular zone, on which the terminal ring is
        laid: the points (n, 2) of a closed polygon, mm. Another line where the fields
        were told one (:meth:`set_rim`).

    **A barrier** is given as three arrays: how deep a place lies in the margin
    before what may not be entered (0 outside the margin, 1 and more inside what is
    barred), and the unit vector that points out of it. **An axis** is given as the
    unit vector of a direction whose sign does not matter, and its coherence from 0
    (none) to 1.

    The axis of the deep bed leans to its collecting venules, which are laid when the
    two beds above stand: it can be read once :meth:`set_collecting` has said where
    they are. A field that is built with side trees tells the fields two things before
    its superficial bed is laid: the line about the fovea at which that bed ends
    (:meth:`set_rim`), and the side trees (:meth:`set_side_trees`), after which the bed
    is asked the length that the trees leave for its capillaries. The fields read no
    parameter for it, and without these calls they are those of a field without side
    trees.
    """

    def __init__(self, plan: EyePlan, drawn: Drawn, box: Box, params: dict[str, Any]) -> None:
        if not isinstance(plan, EyePlan):
            raise ValueError(
                "The fields of a box are made of the plan of an eye, a wiring.EyePlan; "
                f"got {type(plan).__name__}."
            )
        if not isinstance(drawn, Drawn):
            raise ValueError(
                "The fields of a box are made of its drawn vessels, as fields.drawn "
                f"gives them; got {type(drawn).__name__}."
            )
        self._p = p = _in_force(params)
        self.box = _checked_box(box)
        if drawn.box != self.box:
            raise ValueError(
                f"These drawn vessels were made for the box {drawn.box} and the fields "
                f"are asked for the box {self.box}: both are made for one box."
            )
        self.padded_box: Box = padded(self.box)
        self._layers = plan.layers
        self._drawn = drawn
        self._key = key = tissue.seed_key(plan.seed)
        self._disc = (float(plan.anat["disc"][0]), float(plan.anat["disc"][1]))
        self._disc_radius = float(plan.anat["disc_radius"])
        self._lumen = _UM * self._layers.traits["lumen"]

        edges = _edges(self._layers, p)
        self._lines, self._reach = edges.lines, edges.reach
        self.near_fovea = _comes_near(self.box, edges.reach)
        self.outline = edges.polygons[_SUPERFICIAL].copy()
        self.outline.setflags(write=False)

        def noise(stream: str, lengths: str, component: int) -> _Line:
            """The waves of one noise of the tissue of the eye."""
            return tissue.waves(key, tissue.STREAMS[stream], p[lengths], component=component)

        self._own_axis = [noise("axis", "axis_lengths", number) for number in range(6)]
        self._patch = {bed: noise("patch", "density_lengths", bed - 1) for bed in _BEDS}
        self._along_the_zone = noise("rim", "axis_rim_lengths", _ONLY_COMPONENT)
        self._ragged = {
            bed: noise("edge", "edge_rough_lengths", bed - 2) for bed in _DEEPER_BEDS
        }

        # the drawn vessels as the places that look for the nearest of them
        nodes = np.column_stack([drawn.x, drawn.y])
        self._nodes = cKDTree(nodes) if len(nodes) else None
        self._under = (
            drawn.depth
            + drawn.radius
            + 0.5 * self._lumen * _WIDEST_CAPILLARY
            + _UM * p["under_gap_um"]
        )
        self._of_type = {}
        for vtype in (ARTERY, VEIN):
            places = nodes[drawn.vtype == vtype]
            self._of_type[vtype] = (places, cKDTree(places) if len(places) else None)
        self._sleeved = np.flatnonzero(drawn.has_sleeve)
        self._sleeved_at = nodes[self._sleeved]
        self._sleeves = cKDTree(self._sleeved_at) if len(self._sleeved) else None

        self._lattices: dict[tuple[str, int], _Lattice] = {}
        self._collecting: tuple[np.ndarray, np.ndarray, np.ndarray, cKDTree | None] | None
        self._collecting = None
        self._side_trees: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int] | None
        self._side_trees = None

    # ------------------------------------------------------------------ the lines
    @whatever_numpy_reports
    def edge_radius(self, bed: int, theta: np.ndarray | float) -> np.ndarray:
        """The radius (mm) of the inner edge of a bed in the directions ``theta``,
        radians about the fovea from +x towards +y, from -pi to pi as atan2 gives
        them: of the declared outline of the avascular zone for the superficial bed,
        of the line at which the bed begins for the two deeper ones. The edge is a
        polygon, and its radius in a direction is linear in the direction between the
        radii of the two neighbouring points. It is given in every box."""
        bed = _bed(bed, _BEDS, "An inner edge")
        theta = np.asarray(theta, dtype=float)
        if not (np.abs(theta) <= np.pi).all():
            raise ValueError(
                "A direction about the fovea is an angle from -pi to pi, as atan2 "
                "gives it; got one outside, or none."
            )
        return _radius(self._lines[bed], theta)

    @whatever_numpy_reports
    def outside(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """How far places lie outside the inner edge of a bed, mm: their distance from
        the fovea less the radius of the edge in their direction (:meth:`edge_radius`);
        negative inside the edge. For the superficial bed the edge is the declared
        outline of the avascular zone. It is given in every box."""
        bed = _bed(bed, _BEDS, "An inner edge")
        x, y, shape = _places(x, y)
        return _beyond(self._lines[bed], x, y).reshape(shape)

    @whatever_numpy_reports
    def exists(
        self, bed: int, x: np.ndarray | float, y: np.ndarray | float, extra: float = 0.0
    ) -> np.ndarray:
        """Whether a deeper bed can have a place of a pathway at places (bool): not
        within 1.03 disc radii of the centre of the disc, and not inside the inner edge
        of the bed moved outward by ``extra`` mm. The edge is asked in every box, so the
        answer is that of the eye also for a place outside the box. Said of the
        intermediate (2) and of the deep bed (3)."""
        bed = _bed(bed, _DEEPER_BEDS, "Where a bed can have the place of a pathway")
        x, y, shape = _places(x, y)
        from_disc = np.hypot(x - self._disc[0], y - self._disc[1])
        there = ~(from_disc < _DISC_WITHOUT_PLACES * self._disc_radius)
        limit = _radius(self._lines[bed], np.arctan2(y, x))
        there &= ~(np.hypot(x, y) < limit + extra)
        return there.reshape(shape)

    @whatever_numpy_reports
    def ended(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """Whether a deeper bed has ended at places towards the periphery (bool): whether
        less than ``least_length`` is asked of it there, farther from the fovea than the
        rules of the foveal slope reach (the second number of ``foveal_reach`` of the layer
        model). Nearer to the fovea a bed ends at its inner edge and nowhere else, however
        little is asked of it where it begins. The length is that of :meth:`length`, read at
        the centre of the cell of a place, but beyond the lattice of the box as well, so the
        answer is that of the eye also for a place outside the box. Said of the intermediate
        (2) and of the deep bed (3)."""
        bed = _bed(bed, _DEEPER_BEDS, "Where a bed has ended")
        x, y, shape = _places(x, y)
        far = np.flatnonzero(np.hypot(x, y) > self._layers.params["foveal_reach"][1])
        lattice, pitch = self._lattice("length", bed), self._p["axis_pitch"]
        asked = lattice(x[far], y[far])[0]
        beyond = np.flatnonzero(~lattice.holds(x[far], y[far]))
        if len(beyond):
            centre = (pitch * (np.floor(v[far][beyond] / pitch) + 0.5) for v in (x, y))
            asked[beyond] = self._asked(bed, *centre)
        there = np.zeros(len(x), dtype=bool)
        there[far] = asked < self._p["least_length"]
        return there.reshape(shape)

    # ------------------------------------------------------------------ how much
    def _lattice(self, what: str, bed: int) -> _Lattice:
        """The lattice on which the length or the axis of a bed is read, made when it
        is first asked for."""

        def read(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, ...]:
            """What the lattice holds of the centres of its cells."""
            if what == "length":
                return (self._asked(bed, x, y),)
            return self._axis(bed, x, y)

        if (what, bed) not in self._lattices:
            lattice = _Lattice(self.padded_box, self._p["axis_pitch"], read)
            if what == "length" and bed == _SUPERFICIAL and self._side_trees is not None:
                lattice.take_off(*self._side_trees)
            self._lattices[what, bed] = lattice
        return self._lattices[what, bed]

    def _asked(self, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The length asked of a bed at places, mm per mm^2: what the layer model asks
        for, times the patchiness of the bed, times the dip of the superficial bed
        round the avascular zone, which that bed does not have between side trees."""
        p = self._p
        wave = np.clip(tissue.noise(np.column_stack([x, y]), self._patch[bed]), -2.0, 2.0)
        asked = self._layers.bed_length(bed, x, y) * np.exp(p["density_noise"] * wave)
        deepest, begins, most, ends = p["foveal_dip"]
        if bed != _SUPERFICIAL or not self.near_fovea or deepest <= 0.0:
            return asked
        if self._side_trees is not None:
            return asked
        outside = _beyond(self._lines[_SUPERFICIAL], x, y)
        return asked * (
            1.0
            - deepest
            * _smoothstep((outside - begins) / (most - begins))
            * (1.0 - _smoothstep((outside - most) / (ends - most)))
        )

    @whatever_numpy_reports
    def length(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """The length of vessel per area that is asked of a bed at places, mm per
        mm^2, read on the lattice: ``Layers.bed_length`` at the centre of the cell of
        a place, times the patchiness of the bed there (the exponential of
        ``density_noise`` times a noise of the tissue held within two standard
        deviations), and for the superficial bed, where the box applies the rules of
        the fovea, less in a band outside the declared outline (``foveal_dip``). Where
        the fields were told the side trees of the eye (:meth:`set_side_trees`), the
        superficial bed has no such band, whatever ``foveal_dip`` says, and is asked the
        length without it less the length of side tree near the cell, and not less than
        0: what is left for its capillaries."""
        bed = _bed(bed, _BEDS, "A length that is asked for")
        x, y, shape = _places(x, y)
        return self._lattice("length", bed)(x, y)[0].reshape(shape)

    # ------------------------------------------------------------------ how deep
    @whatever_numpy_reports
    def depth(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """The depth of a node of the superficial (1) or of the deep bed (3) at places,
        mm below the inner limiting membrane.

        The deep bed lies where the layer model has it (``Layers.bed_depth``). So does
        the superficial sheet, but it is lowered under a drawn vessel: with the
        nearest node of a drawn piece within 0.08 mm, the sheet lies at least below
        the lower wall of that vessel, the widest capillary and ``under_gap_um``,
        wholly so within the first distance of ``under_reach_um`` beside the wall and
        not at all from the second. The depth of the intermediate bed follows from
        the graph of the bed where it is grown (:meth:`intermediate_depth`), and from what
        its lines are told where it is laid in lines (:meth:`intermediate_depth_in_lines`).
        """
        bed = _bed(bed, (_SUPERFICIAL, _DEEP), "A depth that follows from the place alone")
        x, y, shape = _places(x, y)
        sheet = self._layers.bed_depth(bed, x, y)
        if bed == _DEEP or self._nodes is None:
            return sheet.reshape(shape)
        drawn, p = self._drawn, self._p
        distance, nearest = self._nodes.query(
            np.column_stack([x, y]), distance_upper_bound=_UNDER_SEARCH
        )
        ok = np.isfinite(distance)
        node = np.minimum(nearest, len(drawn.x) - 1)
        whole, none = p["under_reach_um"]
        beside = np.where(ok, distance, 1.0) - drawn.radius[node] - _UM * whole
        weight = np.where(ok, 1.0 - _smoothstep(beside / (_UM * (none - whole))), 0.0)
        return np.maximum(sheet, sheet + (self._under[node] - sheet) * weight).reshape(shape)

    @whatever_numpy_reports
    def intermediate_depth(
        self,
        x: np.ndarray,
        y: np.ndarray,
        a: np.ndarray,
        b: np.ndarray,
        strand: np.ndarray,
        strand_name: np.ndarray,
        end_a: np.ndarray,
        end_b: np.ndarray,
        held: np.ndarray,
    ) -> np.ndarray:
        """The depth of every node of the grown intermediate bed, mm below the inner
        limiting membrane: one net on two levels of the thickness of the bed.

        ``x`` and ``y`` are the nodes of the bed, ``a`` and ``b`` its pieces,
        ``strand`` the strand of every piece, ``strand_name`` the name of every
        strand (unsigned 64-bit), ``end_a`` and ``end_b`` the nodes at the two ends
        of every strand (-1 for a ring without a junction) and ``held`` the nodes
        that count as junctions whatever stands at them.

        A junction (a node at which other than two pieces stand, or one that is held)
        has the level -1 or +1 by a hash of its 1 um cell, a strand by a hash of its
        name. A node inside a strand has the level of its strand, drawn towards that
        of either junction of the strand by what it lacks of ``icp_level_run`` mm
        along the strand from that junction, and held within -1 and 1. The bed has
        the thickness that the layer model gives it less ``icp_keep_um`` at either
        limit; a node lies at its middle plus half of it times the first share of
        ``icp_levels`` times the level and the second times the noise of the depth
        of the bed, held within -1 and 1. Towards the avascular zone that depth gives
        way to the single sheet of the foveal slope, as ``Layers.blend`` says, less
        ``one_offset``.
        """
        p, layers = self._p, self._layers
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        a, b, strand = (np.asarray(values, dtype=np.int64) for values in (a, b, strand))
        end_a, end_b = np.asarray(end_a, dtype=np.int64), np.asarray(end_b, dtype=np.int64)
        held = np.asarray(held, dtype=bool)
        strand_name = np.asarray(strand_name)
        nodes, strands = len(x), len(strand_name)
        fits = (
            x.ndim == 1
            and x.shape == y.shape == held.shape
            and a.ndim == 1
            and a.shape == b.shape == strand.shape
            and strand_name.shape == end_a.shape == end_b.shape == (strands,)
            and strand_name.dtype == np.uint64
        )
        if fits and len(a):
            ends = np.r_[a, b]
            fits = bool(ends.min() >= 0 and ends.max() < nodes)
            fits = fits and bool(strand.min() >= 0 and strand.max() < strands)
        if fits and strands:
            fits = bool(min(end_a.min(), end_b.min()) >= -1)
            fits = fits and bool(max(end_a.max(), end_b.max()) < nodes)
        if not fits:
            raise ValueError(
                "The depth of the intermediate bed is asked for a graph: x, y and held "
                "with one entry per node; a, b and strand with one per piece, the first "
                "two nodes and the third a strand; strand_name (of the type uint64), "
                "end_a and end_b with one per strand, the last two nodes or -1."
            )
        degree = np.bincount(np.r_[a, b], minlength=nodes)
        junction = (degree != 2) | held
        length = np.hypot(x[a] - x[b], y[a] - y[b])
        levels = tissue.STREAMS["levels"]
        cell_i, cell_j = tissue.cell_names(x, y)
        of_junction = np.where(
            tissue.hash01(self._key, levels, cell_i, cell_j, _JUNCTION_LEVEL) < 0.5, -1.0, 1.0
        )
        level = of_junction.copy()
        inside = np.flatnonzero(~junction)
        if len(inside) and junction.any():
            of_strand = np.where(
                tissue.hash01(self._key, levels, strand_name, _STRAND_LEVEL) < 0.5, -1.0, 1.0
            )
            strand_of = np.zeros(nodes, np.int64)
            strand_of[a] = strand
            strand_of[b] = strand
            own = of_strand[strand_of]
            whole = np.bincount(strand, length, minlength=strands)[strand_of]
            graph = coo_matrix(
                (np.r_[length, length], (np.r_[a, b], np.r_[b, a])), shape=(nodes, nodes)
            ).tocsr()
            near, _, source = dijkstra(
                graph,
                directed=True,
                indices=np.flatnonzero(junction),
                min_only=True,
                return_predecessors=True,
            )
            ok = np.isfinite(near) & ~junction
            source = np.where(ok, source, 0)
            first, second = end_a[strand_of], end_b[strand_of]
            other = np.where(source == first, second, first)
            far = np.maximum(whole - near, 0.0)
            run = p["icp_level_run"]
            # the same number whichever of two ends at one distance is called the near one
            pull = (of_junction[source] - own) * (
                1.0 - _smoothstep(np.where(ok, near, 1.0) / run)
            ) + (of_junction[np.maximum(other, 0)] - own) * (
                1.0 - _smoothstep(np.where(ok, far, 1.0) / run)
            ) * (
                other >= 0
            )
            level = np.where(ok, np.clip(own + pull, -1.0, 1.0), own)
            level = np.where(junction, of_junction, level)
        elif len(inside):
            # a bed without a junction: rings alone, each on the level of its strand
            of_strand = np.where(
                tissue.hash01(self._key, levels, strand_name, _STRAND_LEVEL) < 0.5, -1.0, 1.0
            )
            strand_of = np.zeros(nodes, np.int64)
            strand_of[a] = strand
            strand_of[b] = strand
            level = of_strand[strand_of]

        middle, half = self._room_of_the_intermediate_bed(x, y)
        by_level, by_place = p["icp_levels"]
        wave = layers.depth_noise(_INTERMEDIATE, x, y)
        own_depth = middle + half * np.clip(by_level * level + by_place * wave, -1.0, 1.0)
        return self._towards_the_zone(x, y, own_depth)

    def _room_of_the_intermediate_bed(
        self, x: np.ndarray, y: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        """The middle of the thickness that the layer model gives the intermediate bed at
        places, less ``icp_keep_um`` at either limit, and half of it, mm."""
        layers = self._layers
        surfaces, thickness = layers.boundaries(x, y), layers.thickness(x, y)
        of_ipl, of_inl = layers.params["icp_limits"]
        keep = _UM * self._p["icp_keep_um"]
        top = surfaces["z_gcl_ipl"] + of_ipl * thickness["ipl"] + keep
        bottom = surfaces["z_ipl_inl"] + of_inl * thickness["inl"] - keep
        return 0.5 * (top + bottom), np.maximum(0.5 * (bottom - top), 0.0)

    def _towards_the_zone(
        self, x: np.ndarray, y: np.ndarray, own_depth: np.ndarray
    ) -> np.ndarray:
        """The depth of the intermediate bed at places where it has a depth of its own, which
        gives way to the single sheet of the foveal slope (``Layers.blend``)."""
        layers = self._layers
        apart = layers.blend(_INTERMEDIATE, x, y)
        on_the_sheet = layers.single_sheet(x, y) - _UM * layers.params["one_offset"]
        return (1 - apart) * on_the_sheet + apart * own_depth

    @whatever_numpy_reports
    def intermediate_depth_in_lines(
        self, x: np.ndarray | float, y: np.ndarray | float, off: np.ndarray | float
    ) -> np.ndarray:
        """The depth of the intermediate bed at places where it is laid in lines, mm below the
        inner limiting membrane: that of the layer model (``Layers.bed_depth``), and deeper
        by ``off`` mm at each place, or less deep where that is below 0.

        The bed keeps to the thickness that the layer model gives it, less ``icp_keep_um`` at
        either limit, whatever ``off`` says. Towards the avascular zone both the thickness and
        ``off`` give way to the single sheet of the foveal slope, as ``Layers.blend`` says:
        there the bed goes neither up nor down.
        """
        x, y, shape = _places(x, y)
        off = np.broadcast_to(np.asarray(off, dtype=float), shape).ravel()
        middle, half = self._room_of_the_intermediate_bed(x, y)
        highest, lowest = (
            self._towards_the_zone(x, y, middle + side * half) for side in (-1.0, 1.0)
        )
        apart = self._layers.blend(_INTERMEDIATE, x, y)
        depth = self._layers.bed_depth(_INTERMEDIATE, x, y) + apart * off
        return np.clip(depth, highest, lowest).reshape(shape)

    # ------------------------------------------------------------------ what is barred
    def _before_the_disc(self, x: np.ndarray, y: np.ndarray) -> _Triple:
        """The margin before the nerve head, and the direction away from its centre."""
        band = self._p["vessel_band"]
        to_x, to_y = x - self._disc[0], y - self._disc[1]
        distance = np.hypot(to_x, to_y)
        safe = np.maximum(distance, 1e-9)
        depth = (_DISC_BARRED * self._disc_radius + band - distance) / band
        return depth, to_x / safe, to_y / safe

    def _before_a_sleeve(self, x: np.ndarray, y: np.ndarray) -> _Triple:
        """The margin before the sleeve of the nearest node that has one, and the
        direction away from that node; nothing where none is within reach."""
        if self._sleeves is None:
            return np.zeros(len(x)), np.zeros(len(x)), np.zeros(len(x))
        band = self._p["sleeve_band"]
        distance, nearest = self._sleeves.query(
            np.column_stack([x, y]), distance_upper_bound=_SLEEVE_SEARCH
        )
        ok = np.isfinite(distance)
        nearest = np.minimum(nearest, len(self._sleeved) - 1)
        sleeve = self._drawn.sleeve[self._sleeved[nearest]]
        safe = np.maximum(np.where(ok, distance, 1.0), 1e-9)
        return (
            np.where(ok, (sleeve + band - safe) / band, 0.0),
            np.where(ok, (x - self._sleeved_at[nearest, 0]) / safe, 0.0),
            np.where(ok, (y - self._sleeved_at[nearest, 1]) / safe, 0.0),
        )

    def _before_the_inner_edge(self, bed: int, x: np.ndarray, y: np.ndarray) -> _Triple:
        """The ragged margin before the inner edge of a deeper bed."""
        p = self._p
        band, rough = p["edge_band"][bed - 2], p["edge_rough"][bed - 2]
        depth, out_x, out_y = _before_an_edge(x, y, self._lines[bed], band, p["edge_shift"])
        wave = np.clip(tissue.noise(np.column_stack([x, y]), self._ragged[bed]), -2.0, 2.0)
        return depth + rough / band * wave, out_x, out_y

    @whatever_numpy_reports
    def barrier(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> _Triple:
        """What a bed may not enter at places: how deep each lies in the margin
        before it, and the unit vector out of it. Of several barriers the deepest
        counts, and of two equally deep ones the first named.

        All beds: the nerve head, from 0.98 disc radii inward, with a margin of
        ``vessel_band``. The superficial bed: the sleeves of the arteries (a place is
        barred when it is nearer to the nearest node with a sleeve than the sleeve of
        that node reaches, margin ``sleeve_band``), and, where the box applies the
        rules of the fovea, the avascular zone from the declared outline inward
        (margin ``ring_band``, of which the share ``ring_shift`` lies outside the
        outline). A deeper bed, where the box applies the rules of the fovea: its
        ragged inner edge (:meth:`rim`), and the zone with ``zone_keep_deep`` about
        it, whatever its own edge does (margin ``vessel_band``).
        """
        bed = _bed(bed, _BEDS, "What may not be entered")
        p = self._p
        x, y, shape = _places(x, y)
        parts = [self._before_the_disc(x, y)]
        if bed == _SUPERFICIAL:
            parts.append(self._before_a_sleeve(x, y))
            if self.near_fovea:
                zone = self._lines[_SUPERFICIAL]
                parts.append(_before_an_edge(x, y, zone, p["ring_band"], p["ring_shift"]))
        elif self.near_fovea:
            parts.append(self._before_the_inner_edge(bed, x, y))
            band = p["vessel_band"]
            r = np.hypot(x, y)
            safe = np.maximum(r, 1e-9)
            limit = _radius(self._lines[_SUPERFICIAL], np.arctan2(y, x))
            kept = (limit + p["zone_keep_deep"] + band - r) / band
            parts.append((kept, x / safe, y / safe))
        depth, out_x, out_y = _deepest(*parts)
        return depth.reshape(shape), out_x.reshape(shape), out_y.reshape(shape)

    @whatever_numpy_reports
    def rim(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> _Triple:
        """The margin before the inner edge of a deeper bed alone, as a barrier: how
        deep places lie in it, and the direction away from the fovea.

        The depth is 1 where a place lies ``edge_band`` less its share ``edge_shift``
        inside the edge and falls by one per ``edge_band`` outward; it is not held at
        0, so that it says how far outside the margin a place lies. The edge is
        ragged: the depth is more or less by ``edge_rough`` over ``edge_band`` times
        a noise of the tissue that is held within two standard deviations. A box that
        does not apply the rules of the fovea has no such margin: the depth is 0
        there. Said of the intermediate (2) and of the deep bed (3).
        """
        bed = _bed(bed, _DEEPER_BEDS, "A ragged inner edge")
        x, y, shape = _places(x, y)
        if self.near_fovea:
            depth, out_x, out_y = self._before_the_inner_edge(bed, x, y)
        else:
            safe = np.maximum(np.hypot(x, y), 1e-9)
            depth, out_x, out_y = np.zeros(len(x)), x / safe, y / safe
        return depth.reshape(shape), out_x.reshape(shape), out_y.reshape(shape)

    @whatever_numpy_reports
    def in_sleeve(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """Whether places lie in the sleeve of an artery (bool): nearer to the
        nearest node that has a sleeve, looked for within 0.2 mm, than the sleeve of
        that node reaches. A node that has a sleeve lies in its own. Here a tip of
        the superficial bed ends, and no place of a pathway stands."""
        x, y, shape = _places(x, y)
        return (self._before_a_sleeve(x, y)[0] >= 1.0).reshape(shape)

    # ------------------------------------------------------------------ the axis
    @whatever_numpy_reports
    def free_beside_an_artery(
        self, x: np.ndarray | float, y: np.ndarray | float, radius: np.ndarray | float
    ) -> np.ndarray:
        """How far beyond its wall an artery keeps the lines of the superficial bed of a
        field with side trees away, mm: at places of its axis, where its lumen has the given
        ``radius`` (mm). The lines are asked nothing of a vein.

        It is the sleeve by which an artery keeps a grown superficial bed away (:func:`drawn`),
        less the radius: (radius + clearance) x a x f - radius, with the clearance of the
        place, the share a that the lumen has by ``sleeve_kept_um`` and the share f by
        ``sleeve_from_ring`` outside the line about the fovea at which the superficial bed
        ends; and 0 where that is not more than ``sleeve_least_um``. A drawn artery and an
        artery of a side tree have it alike, by their lumen: neither how deep the vessel lies
        nor whether it is a twig says anything here, as they do of the sleeve of a drawn
        artery (``Drawn.sleeve``).
        """
        x, y, shape = _places(x, y)
        radius = np.broadcast_to(np.asarray(radius, dtype=float), shape).ravel()
        reach = radius + _clearance(self._key, self._layers, self._p, x, y)
        reach = reach * _share_of_a_sleeve(2e3 * radius, self._p["sleeve_kept_um"])
        if self.near_fovea:
            reach = reach * _share_from_a_line(
                self._lines[_SUPERFICIAL], self._p["sleeve_from_ring"], x, y
            )
        beyond = reach - radius
        least = _UM * self._p["sleeve_least_um"]
        return np.where(beyond > least, beyond, 0.0).reshape(shape)

    def _own_orientation(self, bed: int, x: np.ndarray, y: np.ndarray) -> _Triple:
        """The orientation that is the tissue's own: two noises are the two parts of
        its doubled angle, and it weighs the more the larger they are."""
        places = np.column_stack([x, y])
        first = tissue.noise(places, self._own_axis[2 * (bed - 1)])
        second = tissue.noise(places, self._own_axis[2 * (bed - 1) + 1])
        angle = 0.5 * np.arctan2(second, first)
        weight = self._p["axis_noise"][bed - 1] * np.clip(np.hypot(first, second), 0.0, 1.0)
        return np.cos(angle), np.sin(angle), weight

    def _from_artery_to_vein(self, bed: int, x: np.ndarray, y: np.ndarray) -> list[_Triple]:
        """The direction from the nearest drawn artery to the nearest drawn vein,
        across the gap that the capillaries bridge; no part where the box has no
        artery or no vein."""
        p = self._p
        weight = p["axis_av"][bed - 1]
        (arteries, artery_tree), (veins, vein_tree) = (
            self._of_type[ARTERY],
            self._of_type[VEIN],
        )
        if artery_tree is None or vein_tree is None or weight <= 0:
            return []
        places = np.column_stack([x, y])
        to_artery, artery = artery_tree.query(places, distance_upper_bound=p["axis_av_reach"])
        to_vein, vein = vein_tree.query(places, distance_upper_bound=p["axis_av_reach"])
        ok = np.isfinite(to_artery) & np.isfinite(to_vein)
        artery, vein = np.minimum(artery, len(arteries) - 1), np.minimum(vein, len(veins) - 1)
        to_artery = np.maximum(np.where(ok, to_artery, 1.0), 1e-9)
        to_vein = np.maximum(np.where(ok, to_vein, 1.0), 1e-9)
        gx = (x - arteries[artery, 0]) / to_artery - (x - veins[vein, 0]) / to_vein
        gy = (y - arteries[artery, 1]) / to_artery - (y - veins[vein, 1]) / to_vein
        size = np.maximum(np.hypot(gx, gy), 1e-9)
        return [(gx / size, gy / size, np.where(ok, 0.5 * size, 0.0) * weight)]

    def _about_the_fovea(self, bed: int, x: np.ndarray, y: np.ndarray) -> _Triple:
        """The direction round the fovea, with the weight that it has in a bed: in the
        superficial bed in a band outside the declared outline, in places and not all
        round; in a deeper bed from its inner edge outward."""
        p = self._p
        r = np.maximum(np.hypot(x, y), 1e-9)
        outside = r - _radius(self._lines[bed], np.arctan2(y, x))
        if bed != _SUPERFICIAL:
            whole, gone = p["axis_radial_reach"]
            weight = p["axis_around"][bed - 2] * (
                1.0 - _smoothstep((outside - whole) / (gone - whole))
            )
            return -y / r, x / r, weight
        begins, full = p["axis_rim_from"]
        whole, gone = p["axis_rim"]
        least, more = p["axis_rim_share"]
        wave = tissue.noise(np.column_stack([x, y]), self._along_the_zone)
        beyond = _smoothstep((outside - whole) / (gone - whole))
        near = _smoothstep((outside - begins) / (full - begins))
        here = np.clip(least + more * wave, 0.0, 1.0)
        return -y / r, x / r, p["axis_radial"] * near * (1.0 - beyond) * here

    def _to_the_venule(self, x: np.ndarray, y: np.ndarray) -> list[_Triple]:
        """The direction in which the deep bed converges on its collecting venules:
        to the nearest point of a venule and to the foot of that venule, turned by
        the swirl of the venule; no part in a box without one."""
        p = self._p
        if self._collecting is None:
            raise RuntimeError(
                "The axis of the deep bed leans to its collecting venules: say where "
                "they are with set_collecting before it is read, with empty arrays "
                "for a box that has none."
            )
        points, feet, swirl, tree = self._collecting
        if tree is None:
            return []
        whole, gone = p["axis_vortex_reach"]
        distance, nearest = tree.query(np.column_stack([x, y]), distance_upper_bound=gone)
        ok = np.isfinite(distance)
        nearest = np.minimum(nearest, len(points) - 1)
        safe = np.maximum(np.where(ok, distance, 1.0), 1e-9)
        near_x, near_y = (points[nearest, 0] - x) / safe, (points[nearest, 1] - y) / safe
        foot_x, foot_y = feet[nearest, 0] - x, feet[nearest, 1] - y
        to_foot = np.maximum(np.hypot(foot_x, foot_y), 1e-9)
        lean = p["axis_foot_lean"]
        gx = (1.0 - lean) * near_x + lean * foot_x / to_foot
        gy = (1.0 - lean) * near_y + lean * foot_y / to_foot
        size = np.maximum(np.hypot(gx, gy), 1e-9)
        turned = swirl[nearest] * np.clip(safe / _SWIRL_WHOLE_FROM, 0.0, 1.0)
        ux, uy = _rotate(gx / size, gy / size, turned)
        weight = (
            p["axis_vortex"]
            * (1.0 - _smoothstep((safe - whole) / (gone - whole)))
            * np.clip(safe / _PULL_WHOLE_FROM, 0.0, 1.0)
        )
        return [(ux, uy, np.where(ok, weight, 0.0))]

    def _axis(self, bed: int, x: np.ndarray, y: np.ndarray) -> _Triple:
        """The axis of a bed at places, as its rule gives it."""
        parts = [self._own_orientation(bed, x, y)]
        if bed == _DEEP:
            parts += self._to_the_venule(x, y)
        else:
            parts += self._from_artery_to_vein(bed, x, y)
        if self.near_fovea:
            parts.append(self._about_the_fovea(bed, x, y))
        return _mean_axis(parts)

    @whatever_numpy_reports
    def axis(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> _Triple:
        """The axis to which the tips of a bed lean at places, read on the lattice:
        the unit vector of a direction whose sign does not matter, and its coherence
        from 0 to 1. It is the weighted mean, as vectors of the doubled angle, of:

        - the orientation that is the tissue's own (all beds; ``axis_noise``);
        - the direction from the nearest node of a drawn artery to that of a drawn
          vein, both within ``axis_av_reach`` (beds 1 and 2; ``axis_av``);
        - the direction round the fovea: for bed 1 in a band outside the declared
          outline, in places (``axis_radial``, ``axis_rim_from``, ``axis_rim``,
          ``axis_rim_share``); for beds 2 and 3 from their inner edge outward
          (``axis_around``, ``axis_radial_reach``); only where the box applies the
          rules of the fovea;
        - for bed 3 the direction to its collecting venule: half to the nearest point
          of a venule, half to the foot of that venule (``axis_foot_lean``), turned
          by the swirl of the venule (``axis_vortex``, ``axis_vortex_reach``).

        The axis of the deep bed is read when :meth:`set_collecting` has given the
        collecting venules of the box; before, it raises ``RuntimeError``.
        """
        bed = _bed(bed, _BEDS, "An axis")
        x, y, shape = _places(x, y)
        ux, uy, coherence = self._lattice("axis", bed)(x, y)
        return ux.reshape(shape), uy.reshape(shape), coherence.reshape(shape)

    def set_collecting(self, points: np.ndarray, feet: np.ndarray, swirl: np.ndarray) -> None:
        """Say where the deep bed is drained: ``points`` (k, 2) are its draining
        places, the nodes of its collecting venules, ``feet`` (k, 2) for each the foot
        of the ascent of its venule, and ``swirl`` (k,) the swirl of that venule in
        radians. A box without a collecting venule gives empty arrays. The axis of the
        deep bed is read from what was given last."""
        points, feet = (np.array(values, dtype=float) for values in (points, feet))
        swirl = np.array(swirl, dtype=float)
        if points.size == 0 and feet.size == 0:
            points, feet = np.zeros((0, 2)), np.zeros((0, 2))
        shaped = (
            points.ndim == 2
            and points.shape[1] == 2
            and feet.shape == points.shape
            and swirl.shape == (len(points),)
        )
        finite = all(np.isfinite(values).all() for values in (points, feet, swirl))
        if not (shaped and finite):
            raise ValueError(
                "The collecting venules of a box are given as the draining places of "
                "the deep bed (k, 2), for each the foot of its venule (k, 2) and the "
                "swirl of that venule in radians (k,), all finite; got the shapes "
                f"{points.shape}, {feet.shape} and {swirl.shape}."
            )
        tree = cKDTree(points) if len(points) else None
        self._collecting = (points, feet, swirl, tree)
        self._lattices.pop(("axis", _DEEP), None)

    def set_rim(self, polygon: np.ndarray) -> None:
        """Say where the superficial bed ends about the fovea, for a field whose vessels
        make that line themselves: the points (n, 2) of a closed polygon about the
        fovea, mm, in the place of the declared outline of the avascular zone.

        Every answer that was read from the outline is read from this line afterwards:
        ``outline``, the inner edge of the superficial bed (:meth:`edge_radius`,
        :meth:`outside`), what it may not enter (:meth:`barrier`), its axis and the
        waviness (:meth:`warp_share`), and the distance ``zone_keep_deep`` that the two
        deeper beds keep from the zone. Their own inner edges stay. The line is given
        before anything of the superficial bed is read."""
        polygon = np.array(polygon, dtype=float)
        shaped = polygon.ndim == 2 and polygon.shape[1:] == (2,) and len(polygon) >= 3
        if not shaped or not np.isfinite(polygon).all():
            raise ValueError(
                "The rim of the avascular zone is a closed polygon about the fovea, an "
                "array of three points or more with a finite x and y each; got an array of "
                f"the shape {polygon.shape}."
            )
        polygon.setflags(write=False)
        self.outline = polygon
        self._lines = {**self._lines, _SUPERFICIAL: _as_line(polygon)}
        widest = float(np.hypot(*polygon.T).max())
        self.near_fovea = _comes_near(self.box, max(self._reach, widest + _NEUTRAL_BEYOND))
        for what in ("length", "axis"):
            self._lattices.pop((what, _SUPERFICIAL), None)

    def set_side_trees(
        self,
        x: np.ndarray,
        y: np.ndarray,
        from_x: np.ndarray,
        from_y: np.ndarray,
        passes: int,
    ) -> None:
        """Say which side trees the eye has, for a field that is built with them: the
        straight pieces of the side trees of the whole eye, each from (``from_x``,
        ``from_y``) to (``x``, ``y``), mm, in the order of the forest of the eye. The
        length of these pieces near every cell of the lattice is then taken off what
        the superficial bed is asked there, not below 0, and the bed has no dip round
        the avascular zone any more (:meth:`length`): a piece
        counts in the cell of its middle with its length in the plane, and the sums,
        mm per mm^2 by cell, are smoothed by ``passes`` passes of (1, 2, 1) / 4 along
        x and then along y, over the pieces as far as ``passes`` cells beyond the
        lattice. Given the pieces of the whole eye, a cell is so asked the same in
        every box that holds it, to the last bit. The length of the superficial bed is
        read from what was given last."""
        ends = [np.asarray(values, dtype=float) for values in (x, y, from_x, from_y)]
        flat = all(values.ndim == 1 and values.shape == ends[0].shape for values in ends)
        if not flat or not all(np.isfinite(values).all() for values in ends):
            raise ValueError(
                "The pieces of the side trees of an eye are given by their two ends, x, y, "
                "from_x and from_y: four flat arrays of one length, all finite; got the "
                f"shapes {[values.shape for values in ends]}."
            )
        whole = isinstance(passes, Integral) and not isinstance(passes, (bool, np.bool_))
        if not whole or passes < 0:
            raise ValueError(
                "The length of the side trees near a cell is smoothed by a whole number "
                f"of passes, 0 or more; got {passes!r}."
            )
        self._side_trees = (*ends, operator.index(passes))
        self._lattices.pop(("length", _SUPERFICIAL), None)

    # ------------------------------------------------------------------ the waviness
    @whatever_numpy_reports
    def warp_share(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """The share of the waviness of the tissue that a node of the superficial bed
        takes at places: ``ring_warp`` at the terminal ring and 1 from the second
        distance of ``ring_warp_reach`` outside the declared outline, so that the
        waviness carries nothing into the avascular zone; 1 everywhere in a box that
        does not apply the rules of the fovea."""
        p = self._p
        x, y, shape = _places(x, y)
        if not self.near_fovea:
            return np.ones(shape)
        nearest, whole = p["ring_warp_reach"]
        outside = _beyond(self._lines[_SUPERFICIAL], x, y)
        share = p["ring_warp"] + (1.0 - p["ring_warp"]) * _smoothstep(
            (outside - nearest) / (whole - nearest)
        )
        return share.reshape(shape)
