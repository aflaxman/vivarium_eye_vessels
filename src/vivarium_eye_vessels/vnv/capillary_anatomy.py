"""Measurements on a three-dimensional network: the anatomy of the capillary beds.

A network of the exchange format
(:mod:`~vivarium_eye_vessels.retina.interchange`) is a graph of straight pieces with a
lumen, a depth, a role and, where it was solved, a flow. This module measures on that
graph what anatomy and physiology have measured in the human retina: how much capillary
a bed has and how large its loops are, how the beds thin out towards the fovea and where
they lie in depth, how they hang on the arterioles and venules, how fast the blood runs
in them, and whether anything in the network is impossible, a capillary inside the lumen
of a vessel or a junction that loses blood. ``TARGETS`` lists the quantities, each with
the value that it has in real eyes or that any network must have, its source where it
names one, and the function that measures it.

    net = load("out/eye2001_fovea3mm")           # or network(nodes, segments, meta, grid)
    bed_lengths(net)                             # mm of vessel per mm^2, by bed
    bed_loops(net, bed=3)["wall_to_wall"]        # the loops of the deep bed
    avascular_zone(net)["area_mm2"]
    capillary_flow(net)["beds"]                  # speed and its unevenness, bed by bed

These are diagnostics, each with its definition. There is no sum of them and none is to
be made: a model that is tuned to a score has been fitted to it.

**Words.** A *piece* is a row of the segment table. A *drawn vessel* is a piece of the
node table: a *kept vessel* (role 0) or a *pathway vessel* (role 1), an artery or a vein
by its ``kind``. Every other piece was *made* for the beds. A *capillary* is a piece of
the roles 9 to 12, whatever its lumen, and a *vessel of a bed* a piece with that ``bed``
label, so the arterioles and venules that run inside the deep bed count with it. A
*vessel between junctions* is all the pieces of one ``strand``. The *field* is the square
of ``meta["field"]`` without its margin; what a function counts, it counts in the field
unless it says otherwise, because a node in the margin may have lost a piece to the cut.

**What a network holds.** A network ends where its field and its margin end, and a
measurement is of a place: a window, a ring or a circle about the fovea, a band about
the avascular zone, the fovea itself. A place that the network does not hold is refused
with ``ValueError``, by the name of the place and of the field: no vessel there is not
a bed of length 0. A length is taken where the network holds every vessel, in field and
margin; nodes are counted in the field. Where one entry of a larger answer is of such a
place and the rest is not, that entry is NaN. A bed label that the format does not
have, a choice of pieces that is not one truth value for each piece, and what is no
:class:`Network` (a table, say) are refused as well.

**Lengths.** A length per area is the projected length of the centrelines inside a
region over the area of the region. It is taken exactly: every piece is cut into parts
of at most 2 um, and a part counts where its middle lies. Loops and the avascular zone
are found on a picture of the projected centrelines (pixels of 0.5 and of 1 um), on
which a line is drawn wide enough to close.

**Flow.** A flow is positive from ``a`` to ``b``. The speed of a piece is the mean over
its lumen; red cells run in a column inside a layer without cells, faster by the square
of radius over radius less that layer. Where blood is followed through the network (which
bed it came through, what share of it passed a vessel of some kind), it is mixed at every
node in proportion to the flows that arrive.

The functions take a :class:`Network` and never change it. They do not validate it: a
network that breaks a rule of the format can be measured too, and some of what is
measured here is whether it does.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import cached_property
from numbers import Integral
from pathlib import Path
from typing import Any, Concatenate, ParamSpec, TypeVar

import numpy as np
import pandas as pd
from scipy import ndimage, sparse
from scipy.interpolate import RegularGridInterpolator
from scipy.sparse import csgraph
from scipy.spatial import cKDTree
from skimage import measure as contours

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    interchange,
    whatever_numpy_reports,
)

# The roles of the exchange format by what this module asks of them.
KEPT, PATHWAY_VESSEL = interchange.TREE_ROLES
FEEDING_ARTERIOLE = interchange.ROLES.index("feeding arteriole")
DIVING_ARTERIOLE = interchange.ROLES.index("diving arteriole")
COLLECTING_VENULE = interchange.ROLES.index("collecting venule of the deep bed")
FIRST_CAPILLARY_ROLE = interchange.ROLES.index("capillary of a bed")
RING = interchange.RING_ROLE
# The ties on arteries, in the order in which their blood reaches the beds.
ARTERIAL_TIES = (FEEDING_ARTERIOLE, DIVING_ARTERIOLE)
BED_NAMES = {
    interchange.NFL_BED: "nerve fibre layer",
    interchange.SUPERFICIAL: "superficial",
    interchange.INTERMEDIATE: "intermediate",
    interchange.DEEP: "deep",
    interchange.CONNECTING: "between beds",
}
# Layers in depth as the networks of histology are cut (Chan 2012): the nerve fibre
# layer; the ganglion cell layer with the inner half of the inner plexiform layer; its
# outer half with the inner half of the inner nuclear layer; the outer half of the inner
# nuclear layer with the outer plexiform layer; and whatever lies deeper.
DEPTH_LAYERS = (
    "nerve fibre layer",
    "ganglion cell and inner half of the inner plexiform layer",
    "outer half of the inner plexiform and inner half of the inner nuclear layer",
    "outer half of the inner nuclear and outer plexiform layer",
    "deeper",
)
# The rule by which each of three devices cuts its superficial and its deep slab: the
# surface of the layer file at which the superficial slab begins, the one at which it
# ends and the deep slab begins, and the one at which the deep slab ends, each with an
# offset downward in mm. For the third device the two lower surfaces are counted from
# 110 um above the surface that it fits to the pigment epithelium, the cut between the
# slabs at seven tenths of the way down to there.
SLAB_RULES: dict[str, dict[str, Any]] = {
    "Optovue": {
        "top": ("z_ilm", 0.0),
        "cut": ("z_ipl_inl", -0.009),
        "bottom": ("z_opl_onl", 0.009),
    },
    "Topcon": {
        "top": ("z_ilm", 0.0026),
        "cut": ("z_ipl_inl", 0.0156),
        "bottom": ("z_ipl_inl", 0.0702),
    },
    "Zeiss": {
        "top": ("z_ilm", 0.0),
        "cut": ("z_rpe", -0.110),
        "bottom": ("z_rpe", -0.110),
        "cut_share": 0.7,
    },
}

# mm: a piece is measured in parts no longer than this
_PART = 0.002
# mm: pixel of the picture on which loops are found, and of the one about the fovea
_LOOP_PIXEL = 0.0005
_ZONE_PIXEL = 0.001
# mm: half the side of the picture about the fovea
_ZONE_HALF = 1.0
# pixels: half the width of a centreline on a picture; a line of this width closes
_LINE = 0.75
# um^2: a region enclosed by fewer pixels than this is no loop but a gap between two
# lines that touch
_LEAST_LOOP = 100.0
# mm^3/s in one pL/s
_PL_S = 1e-6
# um: the layer without red cells at the wall of a capillary, where a network does not
# say another
_CELL_FREE_LAYER = 0.9
# um: classes of lumen of the drawn vessels beside which the capillary-free zone is
# measured, and the rings of distance from their wall
_FREE_ZONE_CLASSES = ((0, 12), (12, 15), (15, 20), (20, 30), (30, 45), (45, 70), (70, 400))
_FREE_ZONE_RINGS = np.arange(-10.0, 150.01, 5.0)
_FREE_ZONE_GRID = 0.004
# um: classes of lumen of the drawn vessels in whose lumens made vessels are looked for
_HOST_CLASSES = ((0, 15), (15, 25), (25, 40), (40, 70), (70, 120), (120, 400))

# mm: a place lies in what a network holds when it does to the nanometre
_NM = 1e-6

_Arguments = ParamSpec("_Arguments")
_Result = TypeVar("_Result")


@dataclass(frozen=True)
class Network:
    """A network of the exchange format as arrays: the columns of its two tables, its
    description and its layer grid, with what every measurement asks of them.

    ``a`` and ``b`` are positions in the node arrays. :func:`network` makes one from
    the tables and :func:`load` from the files.
    """

    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    pressure: np.ndarray
    tree_node: np.ndarray
    a: np.ndarray
    b: np.ndarray
    radius: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    role: np.ndarray
    flow: np.ndarray
    speed: np.ndarray
    strand: np.ndarray
    pathway: np.ndarray
    tree_segment: np.ndarray
    meta: dict[str, Any]
    grid: dict[str, np.ndarray] | None = None

    @property
    def node_count(self) -> int:
        """The number of nodes."""
        return len(self.x)

    @property
    def piece_count(self) -> int:
        """The number of pieces, the rows of the segment table."""
        return len(self.a)

    @cached_property
    def length(self) -> np.ndarray:
        """Projected length of every piece, mm."""
        return np.hypot(self.x[self.a] - self.x[self.b], self.y[self.a] - self.y[self.b])

    @cached_property
    def length_in_space(self) -> np.ndarray:
        """Length of every piece in space, mm."""
        step = self.depth[self.a] - self.depth[self.b]
        return np.sqrt(self.length**2 + step**2)

    @cached_property
    def middle(self) -> np.ndarray:
        """The middle of every piece in the plane, (pieces, 2), mm."""
        return np.column_stack(
            [(self.x[self.a] + self.x[self.b]) / 2, (self.y[self.a] + self.y[self.b]) / 2]
        )

    @property
    def diameter_um(self) -> np.ndarray:
        """The lumen of every piece, um."""
        return 2000.0 * self.radius

    @property
    def drawn(self) -> np.ndarray:
        """The pieces of the node table: kept and pathway vessels."""
        return self.role <= PATHWAY_VESSEL

    @property
    def kept(self) -> np.ndarray:
        """The pieces of the kept vessels of the node table."""
        return self.role == KEPT

    @property
    def made(self) -> np.ndarray:
        """The pieces that are not of the node table."""
        return self.role > PATHWAY_VESSEL

    @property
    def capillary(self) -> np.ndarray:
        """The pieces with the role of a capillary, whatever their lumen."""
        return self.role >= FIRST_CAPILLARY_ROLE

    @property
    def centre(self) -> tuple[float, float]:
        """The centre of the field, mm."""
        centre = self.meta["field"]["centre"]
        return float(centre[0]), float(centre[1])

    @property
    def side(self) -> float:
        """The side of the field, mm."""
        return float(self.meta["field"]["side"])

    @property
    def margin(self) -> float:
        """The margin about the field that the network holds as well, mm."""
        return float(self.meta["field"].get("margin", 0.0))

    def held(self, with_margin: bool = True) -> tuple[float, float, float, float]:
        """The square that the network holds as x0, y0, x1, y1 (mm): its field with its
        margin, where it has every piece, or the field alone, where it has every node
        with all its pieces."""
        half = self.side / 2 + (self.margin if with_margin else 0.0)
        cx, cy = self.centre
        return cx - half, cy - half, cx + half, cy + half

    def holds(self, box: tuple[float, float, float, float], with_margin: bool = True) -> bool:
        """Whether a box x0, y0, x1, y1 lies in what the network holds, to the
        nanometre."""
        x0, y0, x1, y1 = self.held(with_margin)
        return bool(
            box[0] >= x0 - _NM
            and box[1] >= y0 - _NM
            and box[2] <= x1 + _NM
            and box[3] <= y1 + _NM
        )

    def in_field(self, x: np.ndarray, y: np.ndarray, inset: float = 0.0) -> np.ndarray:
        """Whether places lie in the field, or ``inset`` mm inside its edge."""
        return _in_square(x, y, self.centre, self.side - 2.0 * inset)

    @cached_property
    def pieces_in_field(self) -> np.ndarray:
        """The pieces whose middle lies in the field."""
        return self.in_field(self.middle[:, 0], self.middle[:, 1])

    def degree(self, pieces: np.ndarray | None = None) -> np.ndarray:
        """The number of pieces, or of the chosen pieces, that end at every node."""
        a, b = (self.a, self.b) if pieces is None else (self.a[pieces], self.b[pieces])
        return np.bincount(np.concatenate([a, b]), minlength=self.node_count)

    def touched(self, pieces: np.ndarray) -> np.ndarray:
        """Whether one of the chosen pieces ends at each node."""
        return self.degree(pieces) > 0


def network(
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    meta: dict[str, Any],
    layer_grid: dict[str, np.ndarray] | None = None,
) -> Network:
    """The network of two tables, a description and, for the measurements that read
    the layers, a layer grid: the four parts of the exchange format.

    The tables have the columns of the format and may have others; nothing else of the
    format is asked of them here. A table that lacks a column, and pieces that end at
    nodes which the network does not have, raise ``ValueError``.
    """
    for table, columns, name in (
        (nodes, interchange.NODE_COLUMNS, "nodes"),
        (segments, interchange.SEGMENT_COLUMNS, "segments"),
    ):
        lacking = [
            column for column in columns if column not in getattr(table, "columns", ())
        ]
        if lacking:
            raise ValueError(
                f"The {name} of a network have the columns {list(columns)}; these lack "
                f"{lacking}. A network is made of its nodes, its segments, its "
                "description and its layer grid, in this order."
            )
    ids = pd.Index(nodes.index)
    known = ids.is_unique
    if known:
        a = ids.get_indexer(segments["a"].to_numpy())
        b = ids.get_indexer(segments["b"].to_numpy())
        known = bool((a >= 0).all() and (b >= 0).all())
    if not known:
        raise ValueError(
            "The pieces of a network end at the nodes of the network, each of which "
            "has an id of its own."
        )
    node = {
        name: nodes[name].to_numpy(kind) for name, kind in interchange.NODE_COLUMNS.items()
    }
    piece = {
        name: segments[name].to_numpy(kind)
        for name, kind in interchange.SEGMENT_COLUMNS.items()
        if name not in ("a", "b")
    }
    return Network(a=a, b=b, meta=meta, grid=layer_grid, **node, **piece)


def load(prefix: str | Path) -> Network:
    """The network of the four files whose names begin with ``prefix``."""
    return network(*interchange.load(prefix))


# ----------------------------------------------------------------------------
# what the measurements share
# ----------------------------------------------------------------------------
def _in_square(
    x: np.ndarray, y: np.ndarray, centre: tuple[float, float], side: float
) -> np.ndarray:
    """Whether places lie in a square with its border."""
    return (np.abs(x - centre[0]) <= side / 2) & (np.abs(y - centre[1]) <= side / 2)


def _measured(net: Any) -> Network:
    """The network that a measurement was given, or an error for what is none."""
    if not isinstance(net, Network):
        raise ValueError(
            "A measurement is taken on a Network, as network(nodes, segments, meta, "
            f"layer_grid) and load(prefix) make it; got {type(net).__name__}."
        )
    return net


def _of_a_network(
    function: Callable[Concatenate[Network, _Arguments], _Result],
) -> Callable[Concatenate[Network, _Arguments], _Result]:
    """A measurement of a network: it refuses in words what is no Network, and computes
    the same however numpy has been told to report."""

    @functools.wraps(function)
    def measured(
        net: Network, *args: _Arguments.args, **kwargs: _Arguments.kwargs
    ) -> _Result:
        """What the function measures on a Network; anything else is refused."""
        return function(_measured(net), *args, **kwargs)

    return whatever_numpy_reports(measured)


def _require_held(
    net: Network, box: tuple[float, float, float, float], place: str, with_margin: bool
) -> None:
    """Raise ``ValueError`` unless a box x0, y0, x1, y1 lies in what the network holds:
    its field with its margin for a length, the field alone for a count of nodes."""
    if _measured(net).holds(box, with_margin):
        return
    x0, y0, x1, y1 = net.held(with_margin)
    cx, cy = net.centre
    margin = f" with its margin of {net.margin:g} mm" if with_margin else ""
    raise ValueError(
        f"The {place} does not lie in what the network holds: its field of {net.side:g} "
        f"mm at ({cx:g}, {cy:g}){margin}, x from {x0:g} to {x1:g} and y from {y0:g} to "
        f"{y1:g} mm. No vessel is measured where a network has none to show."
    )


def _require_window(net: Network, centre: tuple[float, float], side: float) -> None:
    """Refuse a square window that does not lie in field and margin."""
    half = side / 2
    box = (centre[0] - half, centre[1] - half, centre[0] + half, centre[1] + half)
    place = f"window of {side:g} mm at ({centre[0]:g}, {centre[1]:g})"
    _require_held(net, box, place, with_margin=True)


def _require_circle(net: Network, radius: float, place: str, with_margin: bool) -> None:
    """Refuse a circle about the fovea that does not lie in what the network holds."""
    _require_held(net, (-radius, -radius, radius, radius), place, with_margin)


def _bed_label(bed: int) -> int:
    """A bed label of the format, or an error that says which there are."""
    whole = isinstance(bed, Integral) and not isinstance(bed, (bool, np.bool_))
    if not whole or bed not in BED_NAMES:
        raise ValueError(
            "The bed labels of a network are 0 (nerve fibre layer), 1 (superficial), 2 "
            f"(intermediate), 3 (deep) and 4 (between beds); got {bed!r}."
        )
    return int(bed)


def _chosen(net: Network, pieces: np.ndarray) -> np.ndarray:
    """A choice of pieces as one truth value for every piece, or an error."""
    chosen = np.asarray(pieces)
    if chosen.dtype != bool or chosen.shape != (_measured(net).piece_count,):
        raise ValueError(
            "Pieces are chosen with one truth value for each of the "
            f"{net.piece_count} pieces of the network; got an array of the type "
            f"{chosen.dtype} and the shape {chosen.shape}."
        )
    return chosen


@dataclass(frozen=True)
class _Parts:
    """Pieces cut into parts of at most ``_PART``: each part is the place of its middle
    with the lengths that it stands for, and knows its piece."""

    piece: np.ndarray
    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    length: np.ndarray
    length_in_space: np.ndarray


def _parts(net: Network, pieces: np.ndarray | None = None, step: float = _PART) -> _Parts:
    """The chosen pieces (all, by default) cut into parts of at most ``step`` mm."""
    index = (
        np.arange(_measured(net).piece_count) if pieces is None else np.flatnonzero(pieces)
    )
    xa, ya, za = net.x[net.a[index]], net.y[net.a[index]], net.depth[net.a[index]]
    xb, yb, zb = net.x[net.b[index]], net.y[net.b[index]], net.depth[net.b[index]]
    length, in_space = net.length[index], net.length_in_space[index]
    count = np.maximum(1, np.ceil(length / step).astype(int))
    first = np.cumsum(count) - count
    number = np.arange(count.sum()) - np.repeat(first, count)
    of = np.repeat(count, count)
    share = (number + 0.5) / of

    def along(start: np.ndarray, end: np.ndarray) -> np.ndarray:
        """A coordinate of the middle of every part, between the two ends of its piece."""
        return np.repeat(start, count) + share * np.repeat(end - start, count)

    return _Parts(
        piece=np.repeat(index, count),
        x=along(xa, xb),
        y=along(ya, yb),
        depth=along(za, zb),
        length=np.repeat(length, count) / of,
        length_in_space=np.repeat(in_space, count) / of,
    )


def _near(net: Network, centre: tuple[float, float], side: float) -> np.ndarray:
    """The pieces whose middle lies in a square: the choice before pieces are cut."""
    return _in_square(net.middle[:, 0], net.middle[:, 1], centre, side)


def _reaching(net: Network, centre: tuple[float, float], side: float) -> np.ndarray:
    """The pieces that can have a part in a square: those whose two ends span it in x
    and in y, however long the piece is."""
    half = side / 2
    xa, xb = net.x[net.a], net.x[net.b]
    ya, yb = net.y[net.a], net.y[net.b]
    return (
        (np.minimum(xa, xb) <= centre[0] + half)
        & (np.maximum(xa, xb) >= centre[0] - half)
        & (np.minimum(ya, yb) <= centre[1] + half)
        & (np.maximum(ya, yb) >= centre[1] - half)
    )


def _with_a_part_in(
    net: Network, pieces: np.ndarray, centre: tuple[float, float], side: float
) -> np.ndarray:
    """Of the chosen pieces, those of which a part lies in a square: a piece is cut
    into parts as for a length, and a part lies where its middle does."""
    parts = _parts(net, pieces & _reaching(net, centre, side))
    inside = _in_square(parts.x, parts.y, centre, side)
    found = np.zeros(net.piece_count, dtype=bool)
    found[parts.piece[inside]] = True
    return found


def _weighted(values: np.ndarray, weights: np.ndarray) -> dict[str, float]:
    """Mean and standard deviation of values that count by their weights."""
    if len(values) == 0 or weights.sum() <= 0:
        return {"mean": float("nan"), "sd": float("nan")}
    mean = float(np.average(values, weights=weights))
    spread = float(np.sqrt(np.average((values - mean) ** 2, weights=weights)))
    return {"mean": mean, "sd": spread}


def _surface(net: Network, name: str) -> Callable[[np.ndarray, np.ndarray], np.ndarray]:
    """The depth of a surface of the layer file at any place of its grid, mm. A place
    outside the grid has no depth: asked for one, the function raises ``ValueError``."""
    if _measured(net).grid is None:
        raise ValueError(
            f"This measurement reads the surface {name} of the layer grid, and the "
            "network was given without one."
        )
    if name not in net.grid or name in ("x", "y"):
        raise ValueError(
            f"The layer grid of the network has no surface {name!r}; it has "
            f"{[array for array in net.grid if array not in ('x', 'y')]}."
        )
    grid_x, grid_y = (np.asarray(net.grid[axis], dtype=float) for axis in "xy")
    table = RegularGridInterpolator(
        (grid_y, grid_x),
        np.asarray(net.grid[name], dtype=float),
        bounds_error=False,
        fill_value=np.nan,
    )

    def at(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The depth of the surface at places of the grid, mm."""
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        outside = (
            (x < grid_x[0] - _NM)
            | (x > grid_x[-1] + _NM)
            | (y < grid_y[0] - _NM)
            | (y > grid_y[-1] + _NM)
        )
        if outside.any():
            raise ValueError(
                f"The surface {name} is asked for at {int(outside.sum())} places outside "
                f"the layer grid of the network, which reaches from x = {grid_x[0]:g} to "
                f"{grid_x[-1]:g} and from y = {grid_y[0]:g} to {grid_y[-1]:g} mm."
            )
        places = np.column_stack(
            [
                np.clip(np.ravel(y), grid_y[0], grid_y[-1]),
                np.clip(np.ravel(x), grid_x[0], grid_x[-1]),
            ]
        )
        return table(places).reshape(np.shape(x))

    return at


def _capsules(
    xa: np.ndarray,
    ya: np.ndarray,
    xb: np.ndarray,
    yb: np.ndarray,
    half_width: np.ndarray,
    box: tuple[float, float, float, float],
    pixel: float,
) -> np.ndarray:
    """A picture of straight pieces: true where the centre of a pixel lies within
    ``half_width`` of a piece. ``box`` is x0, y0, x1, y1; pixel (row j, column i) has
    its centre at (x0 + (i + 0.5) pixel, y0 + (j + 0.5) pixel)."""
    x0, y0, x1, y1 = box
    columns, rows = int(round((x1 - x0) / pixel)), int(round((y1 - y0) / pixel))
    picture = np.zeros((rows, columns), dtype=bool)
    ua, va = (xa - x0) / pixel - 0.5, (ya - y0) / pixel - 0.5
    ub, vb = (xb - x0) / pixel - 0.5, (yb - y0) / pixel - 0.5
    reach = half_width / pixel
    first_u = np.floor(np.minimum(ua, ub) - reach).astype(int)
    last_u = np.ceil(np.maximum(ua, ub) + reach).astype(int)
    first_v = np.floor(np.minimum(va, vb) - reach).astype(int)
    last_v = np.ceil(np.maximum(va, vb) + reach).astype(int)
    seen = (last_u >= 0) & (first_u < columns) & (last_v >= 0) & (first_v < rows)
    for k in np.flatnonzero(seen):
        u0, u1 = max(first_u[k], 0), min(last_u[k], columns - 1)
        v0, v1 = max(first_v[k], 0), min(last_v[k], rows - 1)
        if u1 < u0 or v1 < v0:
            continue
        u = np.arange(u0, u1 + 1)[None, :]
        v = np.arange(v0, v1 + 1)[:, None]
        du, dv = ub[k] - ua[k], vb[k] - va[k]
        squared = du * du + dv * dv
        if squared > 0:
            t = np.clip(((u - ua[k]) * du + (v - va[k]) * dv) / squared, 0.0, 1.0)
        else:
            t = np.zeros((1, 1))
        distance = (u - ua[k] - t * du) ** 2 + (v - va[k] - t * dv) ** 2
        picture[v0 : v1 + 1, u0 : u1 + 1] |= distance <= reach[k] ** 2
    return picture


def _picture(
    net: Network,
    pieces: np.ndarray,
    box: tuple[float, float, float, float],
    pixel: float,
    lumens: bool = False,
) -> np.ndarray:
    """The chosen pieces on a pixel grid: their centrelines, or their lumens (never
    narrower than a centreline)."""
    index = np.flatnonzero(pieces)
    xa, ya = net.x[net.a[index]], net.y[net.a[index]]
    xb, yb = net.x[net.b[index]], net.y[net.b[index]]
    line = np.full(len(index), _LINE * pixel)
    half_width = np.maximum(net.radius[index], line) if lumens else line
    x0, y0, x1, y1 = box
    reach = float(half_width.max(initial=0.0))
    seen = (
        (np.maximum(xa, xb) > x0 - reach)
        & (np.minimum(xa, xb) < x1 + reach)
        & (np.maximum(ya, yb) > y0 - reach)
        & (np.minimum(ya, yb) < y1 + reach)
    )
    return _capsules(xa[seen], ya[seen], xb[seen], yb[seen], half_width[seen], box, pixel)


def _enclosed(lines: np.ndarray, pixel: float, to_the_lines: bool) -> np.ndarray:
    """Areas (mm^2) of the regions of a picture that its lines enclose. A region that
    touches the border of the picture is not enclosed. With ``to_the_lines`` the pixels
    of the lines are given to the nearest region, so that an area is that between
    centrelines; without, an area is what the lines leave free."""
    labels, count = ndimage.label(~lines)
    if count == 0:
        return np.zeros(0)
    at_the_border = np.unique(
        np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])
    )
    if to_the_lines:
        _, nearest = ndimage.distance_transform_edt(lines, return_indices=True)
        labels = labels[nearest[0], nearest[1]]
    area = np.bincount(labels.ravel(), minlength=count + 1).astype(float) * pixel * pixel
    closed = np.ones(count + 1, dtype=bool)
    closed[at_the_border] = False
    closed[0] = False
    return area[closed]


# ----------------------------------------------------------------------------
# how much of each bed, and how it is meshed
# ----------------------------------------------------------------------------
@_of_a_network
def bed_lengths(
    net: Network, centre: tuple[float, float] = (2.0, 0.0), side: float = 1.0
) -> pd.DataFrame:
    """Length of vessel per area (mm per mm^2) by bed label, in a square window.

    One row per bed label, 0 to 3 and 4 for the vessels between beds. ``vessels`` are
    the pieces with the label that are not of the node table, which is what the
    capillary length of a bed in histology is compared with; ``capillaries`` are those
    of them with the roles of capillaries; ``pathway_vessels`` and ``kept_vessels`` are
    the pieces of the node table, which carry the label of the superficial bed;
    ``in_space`` is the length of ``vessels`` with their steps in depth. The default
    window is 1 mm at 2 mm nasal of the fovea, where the beds were counted (Chan 2012).
    A window that does not lie in field and margin is refused.
    """
    _require_window(net, centre, side)
    parts = _parts(net, _reaching(net, centre, side))
    inside = _in_square(parts.x, parts.y, centre, side)
    piece, length = parts.piece[inside], parts.length[inside]
    bed, role = net.bed[piece], net.role[piece]
    area = side * side
    rows = {}
    for label in BED_NAMES:
        here = bed == label
        rows[label] = {
            "vessels": length[here & (role > PATHWAY_VESSEL)].sum() / area,
            "capillaries": length[here & (role >= FIRST_CAPILLARY_ROLE)].sum() / area,
            "pathway_vessels": length[here & (role == PATHWAY_VESSEL)].sum() / area,
            "kept_vessels": length[here & (role == KEPT)].sum() / area,
            "in_space": parts.length_in_space[inside][here & (role > PATHWAY_VESSEL)].sum()
            / area,
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")


@_of_a_network
def depth_layer(net: Network, x: np.ndarray, y: np.ndarray, depth: np.ndarray) -> np.ndarray:
    """The layer in depth (its number in ``DEPTH_LAYERS``) in which points lie, by the
    surfaces of the layer file of the network. A point outside the layer grid lies in
    no layer and is refused."""
    borders = {name: _surface(net, name)(x, y) for name in interchange.SURFACES[1:6]}
    layer = np.full(np.shape(depth), 4)
    layer[depth <= borders["z_opl_onl"]] = 3
    layer[depth < (borders["z_ipl_inl"] + borders["z_inl_opl"]) / 2] = 2
    layer[depth < (borders["z_gcl_ipl"] + borders["z_ipl_inl"]) / 2] = 1
    layer[depth < borders["z_nfl_gcl"]] = 0
    return layer


@_of_a_network
def depth_layer_lengths(
    net: Network, centre: tuple[float, float] = (2.0, 0.0), side: float = 1.0
) -> pd.DataFrame:
    """Length of vessel per area (mm per mm^2) by depth instead of by label, in a
    square window: one row per layer of ``DEPTH_LAYERS``, which are the slabs in which
    histology counted the beds. A part of a piece counts in the layer in which its
    middle lies by the layer file. ``vessels`` are the pieces that are not of the node
    table, ``capillaries`` those with the roles of capillaries and ``drawn_vessels``
    the pieces of the node table. A window that does not lie in field and margin is
    refused."""
    _require_window(net, centre, side)
    parts = _parts(net, _reaching(net, centre, side))
    inside = _in_square(parts.x, parts.y, centre, side)
    piece, length = parts.piece[inside], parts.length[inside]
    layer = depth_layer(net, parts.x[inside], parts.y[inside], parts.depth[inside])
    role = net.role[piece]
    area = side * side
    rows = {}
    for number, name in enumerate(DEPTH_LAYERS):
        here = layer == number
        rows[number] = {
            "layer": name,
            "vessels": length[here & (role > PATHWAY_VESSEL)].sum() / area,
            "capillaries": length[here & (role >= FIRST_CAPILLARY_ROLE)].sum() / area,
            "drawn_vessels": length[here & (role <= PATHWAY_VESSEL)].sum() / area,
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("depth_layer")


@_of_a_network
def loops(
    net: Network,
    pieces: np.ndarray,
    centre: tuple[float, float] = (2.0, 0.0),
    side: float = 1.0,
    wall_to_wall: bool = False,
) -> dict[str, float]:
    """The loops that the chosen pieces enclose on their projection, in a square window.

    A loop is a region that the pieces enclose and that does not touch the border of
    the window. Its area is taken between the centrelines or, ``wall_to_wall``, as what
    the lumens leave free inside it, which is what was traced in histology. ``loops``
    are counted from 100 um^2; ``mean_um2`` and ``median_um2`` are their areas;
    ``share_enclosed`` is the share of the window that lies in enclosed regions, and
    ``closedness`` that share over what a mesh without an open loop gives in this
    window, which loses half a loop along every side: 1 - 2 w / side, w being the
    diameter of a circle of the mean loop area. A mesh that is closed has a closedness
    near 1, a mesh of blind ends one near 0.

    Of the chosen pieces those are drawn of which a part lies in the window. A vessel
    whose axis runs outside the window closes no loop at its border, however far its
    lumen reaches in: a loop is enclosed by vessels of the window. A window that does
    not lie in field and margin is refused, and so is a choice that is not one truth
    value for every piece.
    """
    pieces = _chosen(net, pieces)
    _require_window(net, centre, side)
    half = side / 2
    box = (centre[0] - half, centre[1] - half, centre[0] + half, centre[1] + half)
    in_the_window = _with_a_part_in(net, pieces, centre, side)
    picture = _picture(net, in_the_window, box, _LOOP_PIXEL, lumens=wall_to_wall)
    areas = _enclosed(picture, _LOOP_PIXEL, to_the_lines=not wall_to_wall)
    um2 = areas * 1e6
    counted = um2[um2 >= _LEAST_LOOP]
    measured = {
        "loops": float(len(counted)),
        "mean_um2": float(counted.mean()) if len(counted) else float("nan"),
        "median_um2": float(np.median(counted)) if len(counted) else float("nan"),
        "share_enclosed": float(areas.sum() / (picture.size * _LOOP_PIXEL**2)),
    }
    across = 2e-3 * np.sqrt(measured["mean_um2"] / np.pi) if len(counted) else 0.0
    measured["closedness"] = measured["share_enclosed"] / max(1.0 - 2.0 * across / side, 1e-6)
    return measured


@_of_a_network
def bed_loops(
    net: Network, bed: int, centre: tuple[float, float] = (2.0, 0.0), side: float = 1.0
) -> dict[str, dict[str, float]]:
    """The loops of the vessels of one bed label in a square window: ``wall_to_wall``,
    whose mean area is what histology gives for a bed (Chan 2012), and
    ``between_centrelines``, whose closedness says how closed the mesh is
    (:func:`loops`). The vessels are all the pieces with the label, so the drawn
    vessels close loops of the superficial bed."""
    of_the_bed = net.bed == _bed_label(bed)
    return {
        "wall_to_wall": loops(net, of_the_bed, centre, side, wall_to_wall=True),
        "between_centrelines": loops(net, of_the_bed, centre, side),
    }


@_of_a_network
def capillary_lumen(
    net: Network, centre: tuple[float, float] = (2.0, 0.0), side: float = 1.0
) -> pd.DataFrame:
    """Lumen of the capillaries in a square window, um: the mean and the standard
    deviation over their length in space, for each bed label and, in the row -1, for
    all of them together. A window that does not lie in field and margin is refused."""
    _require_window(net, centre, side)
    parts = _parts(net, _reaching(net, centre, side) & net.capillary)
    inside = _in_square(parts.x, parts.y, centre, side)
    piece, length = parts.piece[inside], parts.length_in_space[inside]
    lumen, bed = net.diameter_um[piece], net.bed[piece]
    rows = {-1: _weighted(lumen, length)}
    for label in BED_NAMES:
        rows[label] = _weighted(lumen[bed == label], length[bed == label])
    table = pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")
    return table.rename(columns={"mean": "mean_um", "sd": "sd_um"})


@_of_a_network
def junctions(net: Network) -> dict[str, float]:
    """The junctions of the made vessels in the field: nodes off the drawn vessels at
    which three or more pieces meet. ``junctions`` is their number, ``per_mm2`` their
    number per area of the field and ``four_or_more`` the share of them at which four
    or more pieces meet. In a capillary bed three vessels meet at a junction; where a
    bed is fed or drained there is a fourth."""
    on_drawn = net.touched(net.drawn)
    degree = net.degree(net.made)
    here = net.in_field(net.x, net.y) & ~on_drawn & (degree >= 3)
    count = int(here.sum())
    return {
        "junctions": float(count),
        "per_mm2": count / net.side**2,
        "four_or_more": float((degree[here] >= 4).mean()) if count else float("nan"),
    }


@_of_a_network
def vessels_between_junctions(net: Network, pieces: np.ndarray | None = None) -> pd.DataFrame:
    """One row per vessel between two junctions, of the chosen pieces (by default all
    that have a ``strand``): the pieces of one strand taken together.

    ``bed`` and ``role`` are those of its last piece; ``length`` is its length in
    space and ``chord`` the distance in space between its two ends (mm; NaN for a
    vessel that is a closed loop or was given in parts that do not join);
    ``lumen_um``, ``flow`` (mm^3/s, the size of it) and ``speed`` (mm/s) are means over
    its length; ``x`` and ``y`` are where the middle of its length lies; ``in_field``
    is the share of its length whose pieces have their middle in the field.
    """
    chosen = net.strand >= 0
    if pieces is not None:
        chosen = chosen & _chosen(net, pieces)
    index = np.flatnonzero(chosen)
    strands, vessel = np.unique(net.strand[index], return_inverse=True)
    count = len(strands)
    weight = net.length_in_space[index]
    length = np.bincount(vessel, weights=weight, minlength=count)

    def mean(values: np.ndarray) -> np.ndarray:
        """The mean of a value of the pieces over the length of each vessel."""
        return np.bincount(vessel, weights=weight * values, minlength=count) / length

    last = np.zeros(count, dtype=int)
    np.maximum.at(last, vessel, np.arange(len(index)))
    # the ends of a vessel are the nodes at which one of its pieces ends alone
    ends = np.concatenate([net.a[index], net.b[index]])
    owner = np.concatenate([vessel, vessel])
    pair, times = np.unique(np.column_stack([owner, ends]), axis=0, return_counts=True)
    single = pair[times == 1]
    ends_of = np.bincount(single[:, 0], minlength=count)
    chord = np.full(count, np.nan)
    two = np.flatnonzero(ends_of == 2)
    order = np.argsort(single[:, 0], kind="stable")
    start = np.searchsorted(single[order, 0], two)
    one, other = single[order][start, 1], single[order][start + 1, 1]
    chord[two] = np.sqrt(
        (net.x[one] - net.x[other]) ** 2
        + (net.y[one] - net.y[other]) ** 2
        + (net.depth[one] - net.depth[other]) ** 2
    )
    return pd.DataFrame(
        {
            "bed": net.bed[index][last],
            "role": net.role[index][last],
            "length": length,
            "chord": chord,
            "lumen_um": mean(net.diameter_um[index]),
            "flow": mean(np.abs(net.flow[index])),
            "speed": mean(net.speed[index]),
            "x": mean(net.middle[index, 0]),
            "y": mean(net.middle[index, 1]),
            "in_field": mean(net.pieces_in_field[index].astype(float)),
        },
        index=pd.Index(strands, name="strand"),
    )


@_of_a_network
def capillary_shapes(net: Network) -> dict[str, float]:
    """The shape of the capillaries of the beds, each a vessel between two junctions.

    Counted are the vessels of which a capillary piece with the label of a bed has its
    middle in the field, each whole, with whatever of it lies outside the field, if
    both its ends are in the network: how many (``vessels``), how long (``length_um``,
    the mean, and ``length_um_median``), and their length over the chord between their
    two ends, the mean over the vessels with a chord of more than 5 um
    (``length_over_chord``). A straight capillary has 1; those chosen for tracking in
    living eyes had 1.31.
    """
    of_a_bed = net.capillary & (net.bed <= interchange.DEEP) & (net.strand >= 0)
    seen = np.unique(net.strand[of_a_bed & net.pieces_in_field])
    vessels = vessels_between_junctions(net, net.made)
    whole = vessels[vessels.index.isin(seen) & vessels["chord"].notna()]
    long_enough = whole[whole["chord"] > 0.005]
    if len(whole) == 0:
        return {"vessels": 0.0} | dict.fromkeys(
            ("length_um", "length_um_median", "length_over_chord"), float("nan")
        )
    return {
        "vessels": float(len(whole)),
        "length_um": float(1000 * whole["length"].mean()),
        "length_um_median": float(1000 * whole["length"].median()),
        "length_over_chord": (
            float((long_enough["length"] / long_enough["chord"]).mean())
            if len(long_enough)
            else float("nan")
        ),
    }


# ----------------------------------------------------------------------------
# the avascular zone and the beds about it
# ----------------------------------------------------------------------------
def _holds_the_fovea(net: Network) -> bool:
    """Whether the field of a network holds the foveal centre with the 0.1 mm about it
    in which the centre of a zone is looked for."""
    return _measured(net).holds((-0.1, -0.1, 0.1, 0.1), with_margin=False)


def _zone_region(
    net: Network, pieces: np.ndarray, gap: float = 0.0
) -> tuple[np.ndarray | None, str]:
    """The region free of the chosen pieces that holds the foveal centre, on a picture
    of 2 mm with pixels of 1 um about the fovea, or None with the reason: the centre is
    covered, or the region runs out of the picture because the vessels round it leave
    an opening. With ``gap`` openings narrower than that many mm are closed first. A
    network whose field does not hold the fovea is refused."""
    _require_held(net, (-0.1, -0.1, 0.1, 0.1), "fovea, with 0.1 mm about it,", False)
    box = (-_ZONE_HALF, -_ZONE_HALF, _ZONE_HALF, _ZONE_HALF)
    lines = _picture(net, pieces, box, _ZONE_PIXEL)
    free = ~lines
    from_the_lines = ndimage.distance_transform_edt(free) * _ZONE_PIXEL
    if gap > 0:
        free = from_the_lines > gap / 2
    labels, _ = ndimage.label(free)
    # the centre of the zone is the place of the central 0.2 mm that lies farthest from
    # every vessel
    middle, reach = lines.shape[0] // 2, int(0.1 / _ZONE_PIXEL)
    window = from_the_lines[
        middle - reach : middle + reach + 1, middle - reach : middle + reach + 1
    ]
    row, column = np.unravel_index(np.argmax(window), window.shape)
    label = labels[middle - reach + row, middle - reach + column]
    if label == 0:
        return None, "no place within 0.1 mm of the foveal centre is free of vessels"
    region = labels == label
    open_ = region[0].any() or region[-1].any() or region[:, 0].any() or region[:, -1].any()
    if open_ and net.holds(box):
        return None, "the vessels about the fovea leave an opening"
    if open_:
        x0, y0, x1, y1 = net.held()
        return None, (
            "the vessels about the fovea leave an opening in what the network holds, x "
            f"from {x0:g} to {x1:g} and y from {y0:g} to {y1:g} mm, which is less than "
            f"the {2 * _ZONE_HALF:g} mm about the fovea in which a zone is looked for"
        )
    if gap > 0:
        region = ndimage.distance_transform_edt(~region) * _ZONE_PIXEL <= gap / 2
        region &= ~lines
    return region, ""


def _about_the_fovea(net: Network) -> np.ndarray:
    """The pieces that can show on the picture about the fovea."""
    return _near(net, (0.0, 0.0), 2.0 * _ZONE_HALF + 0.9)


def _outline_of(region: np.ndarray, followed_um: float) -> dict[str, float]:
    """Area, perimeter and acircularity of the outline of a region, followed at a
    scale: the region is blurred by that many um before its outline is traced."""
    smooth = ndimage.gaussian_filter(region.astype(float), followed_um / 1000 / _ZONE_PIXEL)
    found = contours.find_contours(smooth, 0.5)
    if not found:
        return {
            "area_mm2": float("nan"),
            "perimeter_mm": float("nan"),
            "acircularity": float("nan"),
        }
    outline = max(found, key=len)
    step = np.diff(np.vstack([outline, outline[:1]]), axis=0)
    perimeter = float(np.hypot(step[:, 0], step[:, 1]).sum() * _ZONE_PIXEL)
    x, y = outline[:, 1], outline[:, 0]
    area = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) * _ZONE_PIXEL**2
    return {
        "area_mm2": float(area),
        "perimeter_mm": perimeter,
        "acircularity": float(perimeter / (2.0 * np.sqrt(np.pi * area))),
    }


def _zone_measures(region: np.ndarray) -> dict[str, float]:
    """Size, place and shape of a zone on the picture about the fovea."""
    rows, columns = np.nonzero(region)
    x = -_ZONE_HALF + (columns + 0.5) * _ZONE_PIXEL
    y = -_ZONE_HALF + (rows + 0.5) * _ZONE_PIXEL
    area = float(len(rows) * _ZONE_PIXEL**2)
    moments, axes = np.linalg.eigh(np.cov(np.vstack([x, y])))
    long_axis = np.degrees(np.arctan2(axes[1, 1], axes[0, 1]))
    inside = ndimage.distance_transform_edt(region) * _ZONE_PIXEL
    return {
        "area_mm2": area,
        "effective_diameter_um": float(2000.0 * np.sqrt(area / np.pi)),
        "centroid_x": float(x.mean()),
        "centroid_y": float(y.mean()),
        "axis_ratio": float(np.sqrt(moments[1] / moments[0])),
        "long_axis_deg": float((long_axis + 90.0) % 180.0 - 90.0),
        "largest_circle_um": float(2000.0 * inside.max()),
        "acircularity_2um": _outline_of(region, 2.0)["acircularity"],
        "acircularity_10um": _outline_of(region, 10.0)["acircularity"],
    }


@_of_a_network
def avascular_zone(
    net: Network, pieces: np.ndarray | None = None, gap: float = 0.0
) -> dict[str, Any]:
    """The avascular zone of the network: the region that holds the foveal centre and
    is free of vessels when the centrelines of the chosen pieces (all, by default) are
    projected.

    ``closed`` says whether there is such a region; if the vessels round the fovea
    leave an opening wider than ``gap`` mm there is none, and ``why`` says so. A
    network whose field does not hold the fovea has no zone to look for and is refused.
    Of a
    closed zone: ``area_mm2``; ``effective_diameter_um``, that of the circle of the
    same area; ``axis_ratio`` and ``long_axis_deg`` (from the horizontal, -90 to 90) of
    the ellipse with the same second moments; ``largest_circle_um``, the diameter of
    the largest circle that fits; and the acircularity, perimeter over that of the
    circle of the same area, of its outline followed at 2 um and at 10 um, the second
    being what an outline on an image with pixels of that size can follow.
    """
    about = _about_the_fovea(net)
    chosen = about if pieces is None else about & _chosen(net, pieces)
    region, why = _zone_region(net, chosen, gap)
    if region is None:
        return {"closed": False, "why": why}
    return {"closed": True, **_zone_measures(region)}


@_of_a_network
def bed_zones(net: Network) -> pd.DataFrame:
    """The zone of each bed label taken alone: one row for the superficial bed (the
    labels 0 and 1, with the drawn vessels), the intermediate and the deep bed, with
    ``largest_circle_um``, ``area_mm2`` and ``effective_diameter_um``, and ``gap_um``:
    0, or 20 where the vessels of the label leave openings that had to be closed to
    find a zone. NaN where there is none even then."""
    choices = {
        interchange.SUPERFICIAL: net.bed <= interchange.SUPERFICIAL,
        interchange.INTERMEDIATE: net.bed == interchange.INTERMEDIATE,
        interchange.DEEP: net.bed == interchange.DEEP,
    }
    rows = {}
    for label, chosen in choices.items():
        row = {"gap_um": 0.0}
        zone = avascular_zone(net, chosen)
        if not zone["closed"]:
            zone, row["gap_um"] = avascular_zone(net, chosen, gap=0.02), 20.0
        for name in ("largest_circle_um", "area_mm2", "effective_diameter_um"):
            row[name] = zone.get(name, float("nan"))
        rows[label] = row
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")


def _zone_of_all_vessels(net: Network) -> np.ndarray:
    """The zone of all vessels as a picture; openings under 20 um are closed if the
    zone is open without that. An error where the network has no zone."""
    about = _about_the_fovea(net)
    region, why = _zone_region(net, about)
    if region is None:
        region, why = _zone_region(net, about, gap=0.02)
    if region is None:
        raise ValueError(f"The network has no avascular zone to measure from: {why}.")
    return region


def _require_band(net: Network, band: np.ndarray, lo: float, hi: float) -> None:
    """Refuse a band about the avascular zone, given as its pixels on the picture about
    the fovea, unless the centre of every pixel of it lies in field and margin."""
    rows, columns = np.flatnonzero(band.any(axis=1)), np.flatnonzero(band.any(axis=0))
    if len(rows) == 0:
        return
    x0, x1 = (-_ZONE_HALF + (columns[[0, -1]] + 0.5) * _ZONE_PIXEL).tolist()
    y0, y1 = (-_ZONE_HALF + (rows[[0, -1]] + 0.5) * _ZONE_PIXEL).tolist()
    place = f"band from {lo:g} to {hi:g} um outside the outline of the avascular zone"
    _require_held(net, (x0, y0, x1, y1), place, with_margin=True)


def _bed_weights(net: Network, parts: _Parts) -> dict[str, np.ndarray]:
    """The length of each part as capillary of each bed label and as drawn vessel."""
    role, bed = net.role[parts.piece], net.bed[parts.piece]
    capillary = role >= FIRST_CAPILLARY_ROLE
    weights = {
        f"bed_{label}": np.where(capillary & (bed == label), parts.length, 0.0)
        for label in interchange.BEDS
    }
    weights["drawn_vessels"] = np.where(role <= PATHWAY_VESSEL, parts.length, 0.0)
    return weights


@_of_a_network
def lengths_about_the_zone(
    net: Network,
    bands_um: Sequence[tuple[float, float]] = ((0.0, 45.0), (0.0, 200.0), (400.0, 1000.0)),
) -> pd.DataFrame:
    """Capillary length per area (mm per mm^2) in bands of distance from the outline of
    the avascular zone, outside it.

    One row per band, named like ``0-45``, with the area of the band (``area_mm2``),
    the capillaries of each bed label (``bed_0`` to ``bed_3``) and the drawn vessels.
    A band that begins at 0 holds the capillaries of the outline itself, the terminal
    ring. The zone is that of all vessels, and a band reaches as far as the picture of
    2 mm about the fovea. Its area is that of all of it on the picture, so the network
    has to hold all of that: a band of which a part lies outside field and margin is
    refused, as a ring of :func:`lengths_about_the_fovea` is, and not measured as far
    as the network goes. A network that holds the picture holds every band.
    """
    region = _zone_of_all_vessels(net)
    parts = _parts(net, _about_the_fovea(net))
    weights = _bed_weights(net, parts)
    outside = ndimage.distance_transform_edt(~region) * _ZONE_PIXEL * 1000.0
    size = region.shape[0]
    column = np.floor((parts.x + _ZONE_HALF) / _ZONE_PIXEL).astype(int)
    row = np.floor((parts.y + _ZONE_HALF) / _ZONE_PIXEL).astype(int)
    on_picture = (column >= 0) & (column < size) & (row >= 0) & (row < size)
    of_part = np.full(len(parts.x), np.inf)
    of_part[on_picture] = outside[row[on_picture], column[on_picture]]
    in_zone = np.zeros(len(parts.x), dtype=bool)
    in_zone[on_picture] = region[row[on_picture], column[on_picture]]
    rows = {}
    for lo, hi in bands_um:
        if lo > 0:
            band, chosen = (outside > lo) & (outside <= hi), (of_part > lo) & (of_part <= hi)
        else:
            band, chosen = ~region & (outside <= hi), on_picture & (of_part <= hi) & ~in_zone
        _require_band(net, band, lo, hi)
        area = band.sum() * _ZONE_PIXEL**2
        rows[f"{lo:g}-{hi:g}"] = {"area_mm2": area} | {
            name: weight[chosen].sum() / area for name, weight in weights.items()
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("band_um")


@_of_a_network
def lengths_about_the_fovea(
    net: Network, rings_um: Sequence[tuple[float, float]] = ((300.0, 400.0), (400.0, 800.0))
) -> pd.DataFrame:
    """Capillary length per area (mm per mm^2) in rings about the foveal centre: one
    row per ring, named like ``300-400``, with the capillaries of each bed label
    (``bed_0`` to ``bed_3``) and the drawn vessels. Rings that do not lie in field and
    margin are refused."""
    reach = max(hi for _, hi in rings_um) / 1000.0
    _require_circle(net, reach, f"ring of up to {1000 * reach:g} um about the fovea", True)
    parts = _parts(net, _reaching(net, (0.0, 0.0), 2.0 * reach))
    weights = _bed_weights(net, parts)
    from_centre = np.hypot(parts.x, parts.y) * 1000.0
    rows = {}
    for lo, hi in rings_um:
        area = np.pi * (hi * hi - lo * lo) * 1e-6
        chosen = (from_centre >= lo) & (from_centre < hi)
        rows[f"{lo:g}-{hi:g}"] = {"area_mm2": area} | {
            name: weight[chosen].sum() / area for name, weight in weights.items()
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("ring_um")


def _inside_polygon(x: np.ndarray, y: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    """Whether points lie inside a closed polygon ((n, 2); its last point is joined to
    its first)."""
    inside = np.zeros(len(x), dtype=bool)
    px, py = polygon[:, 0], polygon[:, 1]
    qx, qy = np.roll(px, -1), np.roll(py, -1)
    for k in range(len(px)):
        if py[k] == qy[k]:
            continue
        crossed = (py[k] > y) != (qy[k] > y)
        at = (qx[k] - px[k]) * (y - py[k]) / (qy[k] - py[k]) + px[k]
        inside ^= crossed & (x < at)
    return inside


def _to_polygon(x: np.ndarray, y: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    """Distance of points to the nearest side of a closed polygon, mm."""
    nearest = np.full(len(x), np.inf)
    px, py = polygon[:, 0], polygon[:, 1]
    qx, qy = np.roll(px, -1), np.roll(py, -1)
    for k in range(len(px)):
        dx, dy = qx[k] - px[k], qy[k] - py[k]
        squared = max(dx * dx + dy * dy, 1e-300)
        t = np.clip(((x - px[k]) * dx + (y - py[k]) * dy) / squared, 0.0, 1.0)
        nearest = np.minimum(nearest, np.hypot(x - px[k] - t * dx, y - py[k] - t * dy))
    return nearest


@_of_a_network
def declared_zone(net: Network) -> dict[str, Any]:
    """The zone that the network declares, ``meta["avascular_zone"]["outline_mm"]``,
    against its vessels.

    ``declared`` is False for a network without an outline. Otherwise: ``area_mm2`` of
    the polygon; ``measured_over_declared``, the area of the zone measured on the
    graph over it (None where none is measured: the vessels leave an opening, or the
    field does not hold the fovea); ``deepest_inside_um``, how far the vessel that
    reaches farthest into the polygon reaches, the centreline of a made vessel and the
    wall of a drawn one (0 if none does); and the same for the two apart
    (``made_inside_um``, ``drawn_wall_inside_um``), with the length of made vessel that
    lies more than 3 um inside (``made_length_inside_mm``).
    """
    outline = net.meta.get("avascular_zone", {}).get("outline_mm")
    if outline is None:
        return {"declared": False}
    polygon = np.asarray(outline, dtype=float)
    x, y = polygon[:, 0], polygon[:, 1]
    area = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    reach = 2.0 * float(np.abs(polygon).max()) + 0.5
    parts = _parts(net, _near(net, (0.0, 0.0), reach))
    # how far inside the polygon each part lies: negative outside it
    inward = _to_polygon(parts.x, parts.y, polygon)
    inward = np.where(_inside_polygon(parts.x, parts.y, polygon), inward, -inward)
    drawn = net.role[parts.piece] <= PATHWAY_VESSEL
    made_inside = np.max(inward[~drawn], initial=0.0)
    wall_inside = np.max((inward + net.radius[parts.piece])[drawn], initial=0.0)
    measured = avascular_zone(net) if _holds_the_fovea(net) else {"closed": False}
    return {
        "declared": True,
        "area_mm2": float(area),
        "measured_over_declared": (
            float(measured["area_mm2"] / area) if measured["closed"] else None
        ),
        "deepest_inside_um": float(1000.0 * max(made_inside, wall_inside)),
        "made_inside_um": float(1000.0 * made_inside),
        "drawn_wall_inside_um": float(1000.0 * wall_inside),
        "made_length_inside_mm": float(parts.length[~drawn & (inward > 0.003)].sum()),
    }


@_of_a_network
def terminal_ring(net: Network) -> dict[str, Any]:
    """The terminal ring of capillaries about the fovea: the pieces of that role.

    ``closed`` says whether they are one closed chain: every node of the ring has two
    of its pieces, and the ring is in one part. ``parts`` is the number of connected
    parts, ``open_ends`` the number of nodes with one piece of the ring and
    ``branches`` that of nodes with three or more. ``length_mm`` is its length and
    ``inner_retina_um`` the thickness of the inner retina where it lies, the mean
    along it, by the layer file (NaN without one).
    """
    ring = net.role == RING
    index = np.flatnonzero(ring)
    if len(index) == 0:
        return {"pieces": 0, "closed": False, "parts": 0, "open_ends": 0, "branches": 0}
    degree = net.degree(ring)
    on_ring = np.flatnonzero(degree > 0)
    graph = sparse.coo_matrix(
        (np.ones(len(index), np.int8), (net.a[index], net.b[index])),
        shape=(net.node_count, net.node_count),
    )
    part = csgraph.connected_components(graph, directed=False)[1]
    parts = len(np.unique(part[on_ring]))
    open_ends, branches = int((degree == 1).sum()), int((degree >= 3).sum())
    inner = float("nan")
    if net.grid is not None:
        x, y = net.middle[index, 0], net.middle[index, 1]
        thickness = _surface(net, "z_opl_onl")(x, y) - _surface(net, "z_ilm")(x, y)
        inner = float(1000.0 * np.average(thickness, weights=net.length[index]))
    return {
        "pieces": len(index),
        "closed": parts == 1 and open_ends == 0 and branches == 0,
        "parts": parts,
        "open_ends": open_ends,
        "branches": branches,
        "length_mm": float(net.length[index].sum()),
        "inner_retina_um": inner,
    }


@whatever_numpy_reports
def outline_measures(polygon: np.ndarray) -> dict[str, float]:
    """Area, perimeter and shape of a closed polygon ((n, 2), mm), such as the outline
    that a layer model gives the avascular zone of an eye that is not grown:
    ``area_mm2``, ``perimeter_mm``, ``acircularity`` (perimeter over that of the circle
    of the same area), ``axis_ratio`` and ``long_axis_deg`` (from the horizontal, -90
    to 90) of the ellipse with the same second moments, and ``effective_diameter_um``,
    the diameter of the circle of the same area."""
    x, y = np.asarray(polygon, dtype=float).T
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    signed = 0.5 * cross.sum()
    area = abs(signed)
    perimeter = float(np.hypot(x1 - x, y1 - y).sum())
    centre_x = ((x + x1) * cross).sum() / (6.0 * signed)
    centre_y = ((y + y1) * cross).sum() / (6.0 * signed)
    u, v, u1, v1 = x - centre_x, y - centre_y, x1 - centre_x, y1 - centre_y
    weight = (u * v1 - u1 * v) * np.sign(signed)
    second = np.array(
        [
            [(weight * (u * u + u * u1 + u1 * u1)).sum() / 12.0, 0.0],
            [0.0, (weight * (v * v + v * v1 + v1 * v1)).sum() / 12.0],
        ]
    )
    second[0, 1] = second[1, 0] = (
        weight * (u * v1 + 2.0 * u * v + 2.0 * u1 * v1 + u1 * v)
    ).sum() / 24.0
    moments, axes = np.linalg.eigh(second)
    long_axis = np.degrees(np.arctan2(axes[1, 1], axes[0, 1]))
    return {
        "area_mm2": float(area),
        "perimeter_mm": perimeter,
        "acircularity": float(perimeter / (2.0 * np.sqrt(np.pi * area))),
        "axis_ratio": float(np.sqrt(moments[1] / moments[0])),
        "long_axis_deg": float((long_axis + 90.0) % 180.0 - 90.0),
        "effective_diameter_um": float(2000.0 * np.sqrt(area / np.pi)),
    }


# ----------------------------------------------------------------------------
# depth
# ----------------------------------------------------------------------------
@_of_a_network
def depth_profile_peaks(
    net: Network,
    centre: tuple[float, float] = (-1.0, 0.0),
    side: float = 0.3,
    blur_um: float = 6.3,
    apart_um: float = 9.0,
) -> list[dict[str, float]]:
    """The maxima of the profile along depth of the vessels that are not drawn, in a
    square patch: the beds as an instrument finds them, without their labels.

    The profile is length times lumen in bins of 1 um of depth, from the surface to
    350 um, blurred to the axial resolution of an instrument (``blur_um``, full width
    at half maximum). Of two maxima nearer than ``apart_um`` the lower is dropped, and
    so is one below a twentieth of the highest. Each maximum is given with its
    ``depth_um`` and its ``height`` over that of the highest, in the order of depth.
    The default patch is 0.3 mm at 1 mm temporal of the fovea (Lavia 2020). A patch
    that does not lie in field and margin is refused.
    """
    _require_window(net, centre, side)
    parts = _parts(net, _reaching(net, centre, side) & net.made)
    inside = _in_square(parts.x, parts.y, centre, side)
    weight = parts.length_in_space[inside] * net.diameter_um[parts.piece[inside]]
    if not inside.any() or weight.sum() <= 0:
        return []
    profile, _ = np.histogram(
        1000.0 * parts.depth[inside], bins=np.arange(0.0, 351.0, 1.0), weights=weight
    )
    smooth = ndimage.gaussian_filter1d(profile, blur_um / 2.355, mode="constant")
    maxima = np.flatnonzero((smooth[1:-1] > smooth[:-2]) & (smooth[1:-1] >= smooth[2:])) + 1
    maxima = maxima[smooth[maxima] > 0.05 * smooth.max()]
    kept: list[int] = []
    for bin_ in maxima[np.argsort(-smooth[maxima])]:
        if all(abs(int(bin_) - other) >= apart_um for other in kept):
            kept.append(int(bin_))
    return [
        {"depth_um": bin_ + 0.5, "height": float(smooth[bin_] / smooth.max())}
        for bin_ in sorted(kept)
    ]


@whatever_numpy_reports
def highest_peaks(peaks: list[dict[str, float]], count: int = 3) -> list[float] | None:
    """The depths (um) of the ``count`` highest of the maxima that
    :func:`depth_profile_peaks` found, in the order of depth; None if it found fewer."""
    if len(peaks) < count:
        return None
    highest = sorted(peaks, key=lambda peak: -peak["height"])[:count]
    return sorted(peak["depth_um"] for peak in highest)


@_of_a_network
def bed_depths(
    net: Network, centre: tuple[float, float] = (-1.0, 0.0), side: float = 0.3
) -> pd.DataFrame:
    """Depth of the capillaries of each bed label in a square patch: one row per bed 0
    to 3 with their length per area (``capillaries``, mm per mm^2), their mean depth
    below the inner limiting membrane (``depth_um``) and its standard deviation
    (``sd_um``), both over their length in space. The depth of a bed with less than
    0.5 mm per mm^2 in the patch is NaN. The separation of two beds is the difference
    of their depths. A patch that does not lie in field and margin is refused."""
    _require_window(net, centre, side)
    parts = _parts(net, _reaching(net, centre, side) & net.capillary)
    inside = _in_square(parts.x, parts.y, centre, side)
    bed = net.bed[parts.piece[inside]]
    depth, length = 1000.0 * parts.depth[inside], parts.length_in_space[inside]
    rows = {}
    for label in interchange.BEDS:
        here = bed == label
        per_area = parts.length[inside][here].sum() / side**2
        enough = here.sum() > 20 and per_area > 0.5
        measured = (
            _weighted(depth[here], length[here])
            if enough
            else _weighted(depth[:0], length[:0])
        )
        rows[label] = {
            "capillaries": per_area,
            "depth_um": measured["mean"],
            "sd_um": measured["sd"],
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")


@_of_a_network
def lengths_by_eccentricity(net: Network, edges: Sequence[float]) -> pd.DataFrame:
    """Capillary length per area (mm per mm^2) of each bed label in rings of distance
    from the fovea, as far as the rings lie in the field: one row per ring with
    ``from_mm``, ``to_mm``, the area of the field in it (``area_mm2``) and ``bed_0`` to
    ``bed_3``. A ring with less than 0.2 mm^2 in the field is left out."""
    cx, cy = net.centre
    half = net.side / 2
    step = 0.005
    grid_x, grid_y = np.meshgrid(
        np.arange(cx - half + step / 2, cx + half, step),
        np.arange(cy - half + step / 2, cy + half, step),
    )
    of_grid = np.hypot(grid_x, grid_y).ravel()
    parts = _parts(net, _reaching(net, net.centre, net.side))
    weights = _bed_weights(net, parts)
    in_field = net.in_field(parts.x, parts.y)
    of_part = np.hypot(parts.x, parts.y)
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        area = ((of_grid >= lo) & (of_grid < hi)).sum() * step**2
        if area < 0.2:
            continue
        chosen = in_field & (of_part >= lo) & (of_part < hi)
        row = {"from_mm": float(lo), "to_mm": float(hi), "area_mm2": float(area)}
        for label in interchange.BEDS:
            row[f"bed_{label}"] = float(weights[f"bed_{label}"][chosen].sum() / area)
        rows.append(row)
    return pd.DataFrame(rows)


@_of_a_network
def plateau_lengths(
    net: Network,
    ring: tuple[float, float] = (1.0, 2.5),
    quadrant: tuple[int, int] = (-1, 1),
) -> dict[int, float]:
    """Capillary length per area (mm per mm^2) of each bed label in a quarter of a
    ring about the fovea, by default 1 to 2.5 mm temporal and superior: the plateau
    with which a bed farther out on that diagonal is compared. ``quadrant`` gives the
    signs of x and y. A quarter that does not lie in field and margin is refused."""
    far_x, far_y = quadrant[0] * ring[1], quadrant[1] * ring[1]
    box = (min(0.0, far_x), min(0.0, far_y), max(0.0, far_x), max(0.0, far_y))
    place = (
        f"quarter of the ring from {ring[0]:g} to {ring[1]:g} mm about the fovea towards "
        f"({quadrant[0]:+d}, {quadrant[1]:+d})"
    )
    _require_held(net, box, place, with_margin=True)
    parts = _parts(net, _reaching(net, (0.0, 0.0), 2.0 * ring[1]))
    weights = _bed_weights(net, parts)
    from_centre = np.hypot(parts.x, parts.y)
    chosen = (from_centre >= ring[0]) & (from_centre < ring[1])
    chosen &= (np.sign(parts.x) == quadrant[0]) & (np.sign(parts.y) == quadrant[1])
    area = np.pi * (ring[1] ** 2 - ring[0] ** 2) / 4.0
    return {
        label: float(weights[f"bed_{label}"][chosen].sum() / area)
        for label in interchange.BEDS
    }


@whatever_numpy_reports
def falls_below(
    eccentricity: Sequence[float], share: Sequence[float], level: float
) -> float | None:
    """The eccentricity at which a profile first falls below a level: between the
    first ring below it and the ring before, in proportion; the first eccentricity if
    the profile begins below, and None if it never falls below."""
    eccentricity, share = np.asarray(eccentricity, float), np.asarray(share, float)
    below = np.flatnonzero(share < level)
    if len(below) == 0:
        return None
    first = below[0]
    if first == 0:
        return float(eccentricity[0])
    return float(
        np.interp(
            level,
            [share[first], share[first - 1]],
            [eccentricity[first], eccentricity[first - 1]],
        )
    )


@_of_a_network
def nerve_fibre_bed(
    net: Network, beyond: Sequence[float] = (0.25, 0.5, 0.75, 1.0)
) -> dict[str, Any]:
    """The bed of the nerve fibre layer about the nerve head.

    ``spacing_um`` gives, for circles about the centre of the disc that lie ``beyond``
    its edge by so many mm, the spacing of the capillaries of the bed across the
    fibres: the length of the circle in the field over the number of its capillaries
    that cross it there (None where none does). ``below_the_layer`` is the share of the
    length of the bed that lies below the border of the nerve fibre and the ganglion
    cell layer of the layer file (NaN without one). ``on_the_head`` is the length of
    capillaries of any bed on the nerve head per area of the disc in the field (mm per
    mm^2), and ``length_mm`` the length of the bed in the field.
    """
    disc = np.asarray(net.meta["anat"]["disc"], dtype=float)
    disc_radius = float(net.meta["anat"]["disc_radius"])
    of_bed = net.capillary & (net.bed == interchange.NFL_BED)
    index = np.flatnonzero(of_bed)
    from_a = np.hypot(net.x[net.a[index]] - disc[0], net.y[net.a[index]] - disc[1])
    from_b = np.hypot(net.x[net.b[index]] - disc[0], net.y[net.b[index]] - disc[1])
    in_field = net.pieces_in_field[index]
    around = np.deg2rad(np.arange(0.0, 360.0, 0.1))
    spacing: dict[str, float | None] = {}
    for extra in beyond:
        radius = disc_radius + extra
        on_circle = net.in_field(
            disc[0] + radius * np.cos(around), disc[1] + radius * np.sin(around)
        )
        arc = radius * np.deg2rad(0.1) * on_circle.sum()
        crossing = (
            in_field
            & (np.minimum(from_a, from_b) < radius)
            & (np.maximum(from_a, from_b) >= radius)
        )
        spacing[f"{extra:g}"] = (
            float(1000.0 * arc / crossing.sum()) if crossing.any() else None
        )
    parts = _parts(net, net.capillary & net.pieces_in_field)
    of_bed_part = net.bed[parts.piece] == interchange.NFL_BED
    below = float("nan")
    if net.grid is not None and of_bed_part.any():
        border = _surface(net, "z_nfl_gcl")(parts.x[of_bed_part], parts.y[of_bed_part])
        length = parts.length[of_bed_part]
        below = float(length[parts.depth[of_bed_part] > border].sum() / length.sum())
    # the area of the disc that lies in the field, on a grid of 2 um
    step = 0.002
    span = np.arange(-disc_radius + step / 2, disc_radius, step)
    grid_x, grid_y = np.meshgrid(disc[0] + span, disc[1] + span)
    on_disc = np.hypot(grid_x - disc[0], grid_y - disc[1]) < disc_radius
    disc_area = (on_disc & net.in_field(grid_x, grid_y)).sum() * step**2
    on_head = np.hypot(parts.x - disc[0], parts.y - disc[1]) < disc_radius
    return {
        "spacing_um": spacing,
        "below_the_layer": below,
        "on_the_head": (
            float(parts.length[on_head].sum() / disc_area) if disc_area > 0 else None
        ),
        "length_mm": float(parts.length[of_bed_part].sum()),
    }


@_of_a_network
def bed_cover(net: Network, bed: int, within: float = 0.05, cell: float = 0.01) -> float:
    """The share of the field on which a bed is built: of the places of a grid of
    ``cell`` mm over the field, the share with a vessel of that bed label (not of the
    node table) nearer than ``within`` mm in the plane."""
    bed = _bed_label(bed)
    cx, cy = net.centre
    half = net.side / 2
    grid_x, grid_y = np.meshgrid(
        np.arange(cx - half + cell / 2, cx + half, cell),
        np.arange(cy - half + cell / 2, cy + half, cell),
    )
    parts = _parts(net, net.made & (net.bed == bed), step=cell / 2)
    if len(parts.x) == 0:
        return 0.0
    nearest, _ = cKDTree(np.column_stack([parts.x, parts.y])).query(
        np.column_stack([grid_x.ravel(), grid_y.ravel()]), distance_upper_bound=within
    )
    return float(np.isfinite(nearest).mean())


@_of_a_network
def slab_shares(
    net: Network, bed: int = interchange.DEEP, ring: tuple[float, float] = (1.0, 3.0)
) -> pd.DataFrame:
    """Where the vessels of one bed label lie by the rules with which devices cut their
    slabs (``SLAB_RULES``), in a ring about the fovea: one row per device with the
    shares of their length ``above`` its superficial slab, in the ``superficial`` and
    in the ``deep`` slab, and ``below`` the deep slab. The surfaces are those of the
    layer file. A deep bed belongs in the deep slab of every device. The shares are
    NaN where the field holds nothing of the bed in the ring."""
    bed = _bed_label(bed)
    parts = _parts(net, net.made & (net.bed == bed) & net.pieces_in_field)
    from_centre = np.hypot(parts.x, parts.y)
    chosen = (from_centre >= ring[0]) & (from_centre < ring[1])
    x, y, depth, length = (
        parts.x[chosen],
        parts.y[chosen],
        parts.depth[chosen],
        parts.length[chosen],
    )
    total = length.sum()
    read = {rule[key][0] for rule in SLAB_RULES.values() for key in ("top", "cut", "bottom")}
    surfaces = {name: _surface(net, name)(x, y) for name in sorted(read)}
    rows = {}
    for device, rule in SLAB_RULES.items():
        top, cut, bottom = (
            surfaces[rule[key][0]] + rule[key][1] for key in ("top", "cut", "bottom")
        )
        if "cut_share" in rule:
            cut = surfaces["z_ilm"] + rule["cut_share"] * (cut - surfaces["z_ilm"])
        shares = {
            "above": depth < top,
            "superficial": (depth >= top) & (depth < cut),
            "deep": (depth >= cut) & (depth < bottom),
            "below": depth >= bottom,
        }
        rows[device] = {
            name: float(length[where].sum() / total) if total > 0 else float("nan")
            for name, where in shares.items()
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("device")


# ----------------------------------------------------------------------------
# blood as a directed graph
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class _Directed:
    """The pieces with a solved flow that is not zero, each from its upstream to its
    downstream node: ``piece`` (the row of each edge), ``tail``, ``head``, ``q`` (mm^3/s,
    positive), the nodes in an order along the flow, level by level, the nodes that no
    such order reaches because they lie on or behind a closed circuit of flow, and for
    every node the edges that arrive at it (``arriving`` from ``first`` on, ``count`` of
    them)."""

    piece: np.ndarray
    tail: np.ndarray
    head: np.ndarray
    q: np.ndarray
    levels: list[np.ndarray]
    in_circuit: np.ndarray
    first: np.ndarray
    count: np.ndarray
    arriving: np.ndarray


def _direct(net: Network, pieces: np.ndarray | None = None) -> _Directed:
    """The solved pieces that carry blood, of the chosen ones or of all, as a graph
    along the flow."""
    use = np.isfinite(_measured(net).flow) & (net.flow != 0)
    if pieces is not None:
        use &= pieces
    piece = np.flatnonzero(use)
    forward = net.flow[piece] > 0
    tail = np.where(forward, net.a[piece], net.b[piece])
    head = np.where(forward, net.b[piece], net.a[piece])
    count = np.bincount(head, minlength=net.node_count)
    leaving = np.bincount(tail, minlength=net.node_count)
    by_tail = np.argsort(tail, kind="stable")
    first_leaving = np.concatenate([[0], np.cumsum(leaving)])[:-1]
    waiting = count.copy()
    touched = (count + leaving) > 0
    front = np.flatnonzero(touched & (waiting == 0))
    done = np.zeros(net.node_count, dtype=bool)
    levels = []
    while len(front):
        levels.append(front)
        done[front] = True
        out = leaving[front]
        if out.sum() == 0:
            break
        start = np.repeat(first_leaving[front], out)
        offset = np.arange(out.sum()) - np.repeat(np.cumsum(out) - out, out)
        heads = head[by_tail[start + offset]]
        np.subtract.at(waiting, heads, 1)
        reached = np.unique(heads)
        front = reached[(waiting[reached] == 0) & ~done[reached]]
    return _Directed(
        piece=piece,
        tail=tail,
        head=head,
        q=np.abs(net.flow[piece]),
        levels=levels,
        in_circuit=np.flatnonzero(touched & ~done),
        first=np.concatenate([[0], np.cumsum(count)])[:-1],
        count=count,
        arriving=np.argsort(head, kind="stable"),
    )


def _propagate(
    net: Network,
    d: _Directed,
    add: np.ndarray,
    keep: np.ndarray,
    entering: np.ndarray | None = None,
    carried_in: np.ndarray | float = 0.0,
) -> np.ndarray:
    """A value at every node by mixing along the flow. Blood that arrives through an
    edge carries ``add`` of the edge plus ``keep`` of the edge times the value at its
    tail; blood that enters the graph at a node from outside (``entering`` per node,
    mm^3/s) carries ``carried_in``. The value of a node is the mean of these by flow,
    and 0 where nothing arrives and nothing enters."""
    value = np.zeros(net.node_count)
    entering = np.zeros(net.node_count) if entering is None else entering
    carried_in = np.broadcast_to(np.asarray(carried_in, dtype=float), (net.node_count,))
    for nodes in d.levels:
        count = d.count[nodes]
        alone = nodes[(count == 0) & (entering[nodes] > 0)]
        value[alone] = carried_in[alone]
        fed = count > 0
        if not fed.any():
            continue
        nodes, count = nodes[fed], count[fed]
        start = np.repeat(d.first[nodes], count)
        offset = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
        edges = d.arriving[start + offset]
        carried = add[edges] + keep[edges] * value[d.tail[edges]]
        owner = np.repeat(np.arange(len(nodes)), count)
        total = np.bincount(owner, weights=d.q[edges], minlength=len(nodes)) + entering[nodes]
        brought = np.bincount(owner, weights=d.q[edges] * carried, minlength=len(nodes))
        value[nodes] = (brought + entering[nodes] * carried_in[nodes]) / total
    return value


def _passed(
    net: Network,
    d: _Directed,
    through: np.ndarray,
    since: np.ndarray | None,
    entering: np.ndarray | None,
) -> np.ndarray:
    """Per node: the share of its blood that has run through a piece of the class
    ``through`` since it last ran through one of the class ``since`` (ever, if None).
    Blood that enters the graph from outside has run through nothing."""
    add = through[d.piece].astype(float)
    keep = 1.0 - add
    if since is not None:
        keep = np.where(since[d.piece], 0.0, keep)
    return _propagate(net, d, add, keep, entering)


def _entering(net: Network, d: _Directed) -> np.ndarray:
    """Per node: the blood that enters the graph there from outside, mm^3/s: what
    leaves the node along its edges beyond what arrives; 0 where more arrives."""
    leaving = np.bincount(d.tail, weights=d.q, minlength=net.node_count)
    arriving = np.bincount(d.head, weights=d.q, minlength=net.node_count)
    return np.maximum(leaving - arriving, 0.0)


@dataclass(frozen=True)
class _Connections:
    """The made pieces that end at a node of a drawn vessel, one entry per such end:
    the piece, the node, the kinds of drawn vessel at the node (1 artery, 2 vein, 3
    both) and the flow that leaves the drawn vessel through the piece (mm^3/s; negative
    where blood enters the drawn vessel, NaN where it is not solved)."""

    piece: np.ndarray
    node: np.ndarray
    kind: np.ndarray
    leaving: np.ndarray


def _drawn_kinds(net: Network) -> np.ndarray:
    """Per node: 0 off the drawn vessels, 1 on an artery, 2 on a vein, 3 on both."""
    kinds = np.zeros(net.node_count, dtype=int)
    for kind, bit in ((ARTERY, 1), (VEIN, 2)):
        kinds[net.touched(net.drawn & (net.kind == kind))] |= bit
    return kinds


def _connections(net: Network) -> _Connections:
    """Every end of a made piece on a node of a drawn vessel."""
    kinds = _drawn_kinds(net)
    made = np.flatnonzero(net.made)
    at_a, at_b = kinds[net.a[made]] > 0, kinds[net.b[made]] > 0
    piece = np.concatenate([made[at_a], made[at_b]])
    node = np.concatenate([net.a[made[at_a]], net.b[made[at_b]]])
    leaving = np.concatenate([net.flow[made[at_a]], -net.flow[made[at_b]]])
    return _Connections(piece=piece, node=node, kind=kinds[node], leaving=leaving)


# ----------------------------------------------------------------------------
# how the beds hang on the drawn vessels
# ----------------------------------------------------------------------------
@_of_a_network
def bare_tips(net: Network, reach: float = 0.030) -> dict[str, float]:
    """The tips of the drawn vessels in the field and those of them that are bare.

    A tip is a node of the node table at which one drawn piece ends and none goes on.
    A root is a node of a drawn vessel at which a made vessel hangs. A tip is bare when
    no root lies within ``reach`` mm of it in the plane: nothing takes its blood, or
    brings it any. Counted for arteries and veins: ``tips``, ``bare`` and
    ``share_bare`` of each, under ``arterial`` and ``venous``, and of both together.
    """
    drawn = net.drawn
    tree_degree = net.degree(drawn)
    arriving = np.bincount(net.b[drawn], minlength=net.node_count)
    tip = (net.tree_node >= 0) & (tree_degree == 1) & (arriving == 1)
    tip &= net.in_field(net.x, net.y)
    root = (tree_degree > 0) & net.touched(net.made)
    places = np.column_stack([net.x, net.y])
    if root.any():
        nearest, _ = cKDTree(places[root]).query(places[tip])
    else:
        nearest = np.full(int(tip.sum()), np.inf)
    bare = nearest > reach
    kinds = _drawn_kinds(net)[tip]
    counted: dict[str, float] = {}
    for name, chosen in (
        ("", np.ones(len(bare), dtype=bool)),
        ("arterial_", kinds == 1),
        ("venous_", kinds == 2),
    ):
        tips = int(chosen.sum())
        counted[f"{name}tips"] = float(tips)
        counted[f"{name}bare"] = float(bare[chosen].sum())
        counted[f"{name}share_bare"] = float(bare[chosen].mean()) if tips else float("nan")
    return counted


@_of_a_network
def first_beds(net: Network) -> dict[str, Any]:
    """The first bed that the blood of each arterial pathway meets.

    Every feeding or diving arteriole that leaves a drawn artery in the field is
    followed along the arterioles to the nearest junction of a bed, by the length of
    the way; a pathway is all the arterioles with one ``pathway`` number. A pathway
    counts as ``superficial`` when one of its arterioles meets the superficial bed or
    the bed of the nerve fibre layer first, else as ``intermediate`` when one meets
    the intermediate bed first, else as ``deep``; ``nowhere`` are those whose
    arterioles reach no bed in the network. Given: ``pathways`` and ``connections``
    (how many of each), the number of pathways of each class under ``counts``, and the
    shares of the three classes among the pathways that reach a bed.
    """
    index = np.flatnonzero(np.isin(net.role, ARTERIAL_TIES))
    on_drawn = net.touched(net.drawn)
    count = len(index)
    # an end on a drawn vessel is a node of its own, so that no way leads through a root
    a = np.where(on_drawn[net.a[index]], net.node_count + np.arange(count), net.a[index])
    b = np.where(
        on_drawn[net.b[index]], net.node_count + count + np.arange(count), net.b[index]
    )
    size = net.node_count + 2 * count
    ways = sparse.coo_matrix((net.length_in_space[index], (a, b)), shape=(size, size)).tocsr()
    of_a_bed = net.made & (net.bed <= interchange.DEEP) & ~np.isin(net.role, ARTERIAL_TIES)
    bed_at = np.full(net.node_count, 9)
    for end in (net.a, net.b):
        np.minimum.at(bed_at, end[of_a_bed], net.bed[of_a_bed])
    reached = np.zeros(size, dtype=bool)
    reached[np.concatenate([a, b])] = True
    junction = np.flatnonzero((bed_at <= interchange.DEEP) & reached[: net.node_count])
    first = np.full(size, -1)
    if len(junction) and count:
        distance, _, nearest = csgraph.dijkstra(
            ways, directed=False, indices=junction, min_only=True, return_predecessors=True
        )
        found = np.isfinite(distance)
        first[found] = bed_at[nearest[found]]
    rows = []
    for end, node in ((net.a, a), (net.b, b)):
        leaves = on_drawn[end[index]] & net.in_field(net.x[end[index]], net.y[end[index]])
        rows.append(np.column_stack([net.pathway[index][leaves], first[node[leaves]]]))
    met = np.vstack(rows)
    counts = {"superficial": 0, "intermediate": 0, "deep": 0, "nowhere": 0}
    for pathway in np.unique(met[:, 0]):
        beds = met[met[:, 0] == pathway, 1]
        if (beds >= 0).any() and (beds[beds >= 0] <= interchange.SUPERFICIAL).any():
            counts["superficial"] += 1
        elif (beds == interchange.INTERMEDIATE).any():
            counts["intermediate"] += 1
        elif (beds == interchange.DEEP).any():
            counts["deep"] += 1
        else:
            counts["nowhere"] += 1
    reaching = counts["superficial"] + counts["intermediate"] + counts["deep"]
    return {
        "pathways": sum(counts.values()),
        "connections": len(met),
        "counts": counts,
        **{
            name: counts[name] / reaching if reaching else float("nan")
            for name in ("superficial", "intermediate", "deep")
        },
    }


@_of_a_network
def deep_bed_inflow(net: Network) -> dict[str, float]:
    """Where the blood of the deep bed comes from, at the nodes of the field.

    Blood enters the deep bed where a made piece with another label brings it to a
    node from which pieces of the deep bed carry it on; what arrives at a node is
    mixed. ``entering`` is that flow (mm^3/s) and ``through_diving_arterioles`` the
    share of it that the diving arterioles bring. ``appearing`` is blood that enters
    the deep bed at a node off the drawn vessels to which no piece brings it, which a
    balanced network does not have. ``not_through_diving_arterioles`` is the share of
    all of it, entering and appearing, that diving arterioles do not bring.
    """
    d = _direct(net, net.made)
    deep = (net.bed == interchange.DEEP)[d.piece]
    in_field = net.in_field(net.x, net.y)
    arriving = np.bincount(d.head, weights=d.q, minlength=net.node_count)
    leaving = np.bincount(d.tail, weights=d.q, minlength=net.node_count)
    into_deep = np.bincount(d.tail[deep], weights=d.q[deep], minlength=net.node_count)
    # of what an edge brings to a node, the share that goes on into the deep bed
    share = np.where(arriving > 0, into_deep / np.maximum(arriving, 1e-300), 0.0)
    brought = np.where(~deep & in_field[d.head], d.q * share[d.head], 0.0)
    entering = float(brought.sum())
    diving = float(brought[net.role[d.piece] == DIVING_ARTERIOLE].sum())
    off_drawn = ~net.touched(net.drawn)
    from_nowhere = _entering(net, d) * np.where(
        leaving > 0, into_deep / np.maximum(leaving, 1e-300), 0.0
    )
    appearing = float(from_nowhere[off_drawn & in_field].sum())
    total = entering + appearing
    return {
        "entering": entering,
        "appearing": appearing,
        "through_diving_arterioles": diving / entering if entering > 0 else float("nan"),
        "not_through_diving_arterioles": 1.0 - diving / total if total > 0 else float("nan"),
    }


@_of_a_network
def collecting_venules(
    net: Network, ring: tuple[float, float] = (0.5, 1.4), least_lumen_um: float = 10.0
) -> dict[str, float]:
    """The collecting venules of the deep bed, counted at their feet.

    A foot is a node at which blood that arrives through vessels of the deep bed leaves
    through a made vein of ``least_lumen_um`` or more that does not have the label of
    the deep bed: what the blood does, whatever role the vessel was given. ``feet`` is
    their number in the field and ``per_mm2`` their number per area of a ring about the
    fovea (by default 0.5 to 1.4 mm, the parafovea, which the network has to hold);
    ``lumen_um`` and ``lumen_sd_um`` are the lumen of the widest such vein of a foot,
    over the feet of the field. ``labelled`` is the number of nodes of the field at
    which a vessel with the role of a collecting venule meets a vessel of the deep bed:
    the same number in a network whose roles say what the blood does. Where the field
    does not hold the ring, ``per_mm2`` is NaN.
    """
    d = _direct(net, net.made)
    deep = (net.bed == interchange.DEEP)[d.piece]
    from_deep = np.bincount(d.head[deep], weights=d.q[deep], minlength=net.node_count)
    to_others = np.bincount(d.tail[~deep], weights=d.q[~deep], minlength=net.node_count)
    vein = ~deep & (net.kind[d.piece] == VEIN)
    widest = np.zeros(net.node_count)
    np.maximum.at(widest, d.tail[vein], net.diameter_um[d.piece[vein]])
    foot = (from_deep > 0) & (to_others > 0) & (widest >= least_lumen_um)
    in_field = net.in_field(net.x, net.y)
    from_centre = np.hypot(net.x, net.y)
    in_ring = foot & (from_centre >= ring[0]) & (from_centre < ring[1])
    lumen = widest[foot & in_field]
    of_the_role = net.touched(net.role == COLLECTING_VENULE)
    of_the_role &= net.touched(net.made & (net.bed == interchange.DEEP))
    in_the_field = net.holds((-ring[1], -ring[1], ring[1], ring[1]), with_margin=False)
    return {
        "feet": float(len(lumen)),
        "per_mm2": (
            float(in_ring.sum() / (np.pi * (ring[1] ** 2 - ring[0] ** 2)))
            if in_the_field
            else float("nan")
        ),
        "lumen_um": float(lumen.mean()) if len(lumen) else float("nan"),
        "lumen_sd_um": float(lumen.std()) if len(lumen) else float("nan"),
        "labelled": float((of_the_role & in_field).sum()),
    }


@_of_a_network
def pathways(
    net: Network, threshold_um: float = 20.0, ring: tuple[float, float] = (0.5, 1.4)
) -> dict[str, dict[str, float]]:
    """The pathways of the drawn trees as histology counts them: the parts of a tree
    thinner than ``threshold_um`` that leave a vessel of that lumen or more, each
    counted where it leaves, in a ring about the fovea (the parafovea by default).

    Under ``feeding`` (arteries) and ``draining`` (veins): ``pathways`` and
    ``per_mm2``, all such parts; ``attached`` and ``attached_per_mm2``, those with at
    least one made vessel on one of their nodes beyond the one at which they leave.
    For the draining ones also ``with_blood_of_the_deep_bed``: of those at which blood
    arrives, the share in which a twentieth or more of it last ran through the deep
    bed. Which bed blood last ran through follows from the flows by mixing at every
    node. A ring that does not lie in the field is refused.
    """
    place = f"ring from {ring[0]:g} to {ring[1]:g} mm about the fovea"
    _require_circle(net, ring[1], place, with_margin=False)
    area = np.pi * (ring[1] ** 2 - ring[0] ** 2)
    from_centre = np.hypot(net.x, net.y)
    in_ring = (from_centre >= ring[0]) & (from_centre < ring[1])
    made = net.made
    d = _direct(net, made)
    entering = _entering(net, d)
    edge_of = np.full(net.piece_count, -1)
    edge_of[d.piece] = np.arange(len(d.piece))
    upper = made & (net.bed <= interchange.SUPERFICIAL)
    middle = made & (net.bed == interchange.INTERMEDIATE)
    deep = made & (net.bed == interchange.DEEP)
    last_deep = _passed(net, d, deep, upper | middle, entering)
    joined = _connections(net)
    measured = {}
    for kind, name in ((ARTERY, "feeding"), (VEIN, "draining")):
        of_kind = net.drawn & (net.kind == kind)
        thin = of_kind & (net.diameter_um < threshold_um)
        on_thick = net.touched(of_kind & ~thin)
        index = np.flatnonzero(thin)
        # a thin part is cut from the thick vessel that it leaves: each thin piece at a
        # thick node gets a node of its own there, which is the root of its part
        at_a, at_b = on_thick[net.a[index]], on_thick[net.b[index]]
        own = net.node_count + np.arange(len(index))
        a, b = np.where(at_a, own, net.a[index]), np.where(at_b, own, net.b[index])
        size = net.node_count + len(index)
        graph = sparse.coo_matrix((np.ones(len(index), np.int8), (a, b)), shape=(size, size))
        part = csgraph.connected_components(graph, directed=False)[1]
        root = np.where(at_a, net.a[index], np.where(at_b, net.b[index], -1))
        rooted = (root >= 0) & in_ring[np.maximum(root, 0)]
        parts = part[a][rooted]
        part_of_node = np.full(net.node_count, -1)
        part_of_node[net.a[index][~at_a]] = part[a][~at_a]
        part_of_node[net.b[index][~at_b]] = part[b][~at_b]
        mine = (joined.kind == (1 if kind == ARTERY else 2)) & ~on_thick[joined.node]
        joined_part = np.where(mine, part_of_node[joined.node], -1)
        attached, with_blood, with_deep = 0, 0, 0
        for number in parts:
            ends = np.flatnonzero(joined_part == number)
            attached += len(ends) > 0
            if kind == ARTERY:
                continue
            arriving, of_deep = 0.0, 0.0
            for end in ends:
                flow = -joined.leaving[end]
                if not np.isfinite(flow) or flow <= 0:
                    continue
                piece = joined.piece[end]
                edge = edge_of[piece]
                if deep[piece]:
                    share = 1.0
                elif upper[piece] or middle[piece] or edge < 0:
                    share = 0.0
                else:
                    share = float(last_deep[d.tail[edge]])
                arriving += flow
                of_deep += flow * share
            with_blood += arriving > 0
            with_deep += arriving > 0 and of_deep >= 0.05 * arriving
        measured[name] = {
            "pathways": float(len(parts)),
            "per_mm2": len(parts) / area,
            "attached": float(attached),
            "attached_per_mm2": attached / area,
        }
        if kind == VEIN:
            measured[name]["with_blood_of_the_deep_bed"] = (
                with_deep / with_blood if with_blood else float("nan")
            )
    return measured


# ----------------------------------------------------------------------------
# flow
# ----------------------------------------------------------------------------
@_of_a_network
def flow_balance(
    net: Network, tolerance: float = 1e-9, least_throughput: float = 4e-9
) -> dict[str, float]:
    """Whether blood is kept at the nodes of the field.

    Looked at are the nodes of the field whose pieces are all solved and which are not
    on a venous vessel of the node table, whose flows are nominal. Such a node is out
    of balance when what arrives and what leaves differ by more than ``tolerance`` of
    its throughput, half the sum of the sizes of its flows. A node at which one piece
    ends is looked at as any other: blood that runs into a blind end, or out of the tip
    of an artery on which nothing hangs, is lost there. Two kinds of node are left out:
    a node of the node table without a parent, the root of a tree, where blood enters
    the network; and a node whose flows add up to no more than ``least_throughput``
    (mm^3/s; 0.004 pL/s), where a difference is the last digit of a solver, and which
    a tip without flow is. Given: ``nodes`` looked at, ``out_of_balance`` among them,
    and the ``largest`` difference over throughput.

    A root is found as a node of the node table at which no drawn piece arrives,
    however many leave it. That relies on a rule of the format, that a drawn piece runs
    from the side of its parent, which
    :func:`~vivarium_eye_vessels.retina.interchange.validate` enforces and this
    function does not check.
    """
    solved = np.isfinite(net.flow)
    surplus = np.zeros(net.node_count)
    through = np.zeros(net.node_count)
    np.add.at(surplus, net.b[solved], net.flow[solved])
    np.add.at(surplus, net.a[solved], -net.flow[solved])
    np.add.at(through, net.b[solved], np.abs(net.flow[solved]))
    np.add.at(through, net.a[solved], np.abs(net.flow[solved]))
    on_vein = net.touched(net.drawn & (net.kind == VEIN))
    arriving = np.bincount(net.b[net.drawn], minlength=net.node_count)
    root = (net.tree_node >= 0) & (arriving == 0)
    looked_at = net.in_field(net.x, net.y) & ~net.touched(~solved) & ~root
    looked_at &= ~on_vein & (through > least_throughput)
    relative = np.abs(surplus[looked_at]) / (through[looked_at] / 2.0)
    return {
        "nodes": float(looked_at.sum()),
        "out_of_balance": float((relative > tolerance).sum()),
        "largest": float(relative.max(initial=0.0)),
    }


@_of_a_network
def delivered_over_nominal(net: Network, tile: float = 1.0) -> pd.DataFrame:
    """The blood that the beds deliver to the drawn veins over the blood that the
    veins are labelled with, per square tile of the field.

    At a node of a drawn vein the made vessels deliver what flows through them into
    the node; the vein is labelled with what it carries away beyond what it carries
    in. One row per tile of ``tile`` mm (counted from the corner of the field with the
    least x and y; a last row or column may be narrower) with its centre ``x``, ``y``,
    ``nominal`` and ``delivered`` (mm^3/s) and ``ratio``, which is 1 where the beds
    deliver what the veins are labelled with.
    """
    solved = np.isfinite(net.flow)

    def brought(pieces: np.ndarray) -> np.ndarray:
        """What pieces carry into every node beyond what they carry out of it."""
        into = np.zeros(net.node_count)
        np.add.at(into, net.b[pieces], net.flow[pieces])
        np.add.at(into, net.a[pieces], -net.flow[pieces])
        return into

    by_the_beds, by_the_veins = brought(net.made & solved), brought(net.drawn & solved)
    on_vein = (_drawn_kinds(net) == 2) & net.touched(net.made) & net.in_field(net.x, net.y)
    cx, cy = net.centre
    column = np.floor((net.x - (cx - net.side / 2)) / tile).astype(int)
    row = np.floor((net.y - (cy - net.side / 2)) / tile).astype(int)
    rows = []
    for j in np.unique(row[on_vein]):
        for i in np.unique(column[on_vein]):
            here = on_vein & (row == j) & (column == i)
            if not here.any():
                continue
            delivered = float(by_the_beds[here].sum())
            nominal = -float(by_the_veins[here].sum())
            rows.append(
                {
                    "x": cx - net.side / 2 + (i + 0.5) * tile,
                    "y": cy - net.side / 2 + (j + 0.5) * tile,
                    "nominal": nominal,
                    "delivered": delivered,
                    "ratio": delivered / nominal if nominal != 0 else float("nan"),
                }
            )
    return pd.DataFrame(rows, columns=["x", "y", "nominal", "delivered", "ratio"])


def _cell_free_layer(net: Network) -> float:
    """The layer without red cells at the wall of a capillary, mm."""
    said = net.meta.get("flow", {}).get("cell_free_layer_um", _CELL_FREE_LAYER)
    return float(said) / 1000.0


def _flow_of(vessels: pd.DataFrame, layer: float) -> dict[str, float]:
    """Flow and speed of a group of vessels between junctions."""
    if len(vessels) == 0:
        return {"vessels": 0.0}
    speed, length = vessels["speed"].to_numpy(), vessels["length"].to_numpy()
    column = np.pi * np.maximum(vessels["lumen_um"].to_numpy() / 2000.0 - layer, 0.0005) ** 2
    return {
        "vessels": float(len(vessels)),
        "flow_pl_s": float(vessels["flow"].mean() / _PL_S),
        "speed_mm_s": float(speed.mean()),
        "red_cell_speed_mm_s": float((vessels["flow"].to_numpy() / column).mean()),
        "sd_over_mean": float(speed.std() / speed.mean()),
        "slow_share": float(length[speed < 0.1 * speed.mean()].sum() / length.sum()),
    }


@_of_a_network
def capillary_flow(net: Network, about_the_fovea: float = 0.75) -> dict[str, Any]:
    """Flow and speed in the capillaries of the field, per vessel between junctions.

    A vessel is the solved capillary pieces of one strand whose middle lies in the
    field; its flow and its speed are means over its length. ``beds`` has one row per
    bed label 0 to 3 with the number of ``vessels``, their mean flow (``flow_pl_s``)
    and speed (``speed_mm_s``, the mean over the lumen), the mean speed of the red
    cells (``red_cell_speed_mm_s``: the flow over the column that the layer without
    cells leaves, which is that of ``meta["flow"]["cell_free_layer_um"]`` or 0.9 um),
    the unevenness of the speed (``sd_over_mean``, over vessels) and the share of the
    length of the bed that runs slower than a tenth of its mean speed
    (``slow_share``). ``near_the_fovea`` gives the same for the vessels of all beds
    with a piece nearer to the fovea than ``about_the_fovea`` mm, where flow was
    measured in living eyes, and ``deep_over_upper`` the mean speed in the deep bed
    over that in the beds above it together, the labels 0 to 2: the mean over the
    vessels of the three labels, not the mean of their three means.
    """
    solved = net.capillary & net.pieces_in_field & np.isfinite(net.flow)
    solved &= net.bed <= interchange.DEEP
    vessels = vessels_between_junctions(net, solved)
    layer = _cell_free_layer(net)
    beds = pd.DataFrame.from_dict(
        {
            label: _flow_of(vessels[vessels["bed"] == label], layer)
            for label in interchange.BEDS
        },
        orient="index",
    ).rename_axis("bed")
    near = np.unique(net.strand[solved & (np.hypot(*net.middle.T) < about_the_fovea)])
    upper = vessels[vessels["bed"] < interchange.DEEP]
    deep = vessels[vessels["bed"] == interchange.DEEP]
    ratio = float("nan")
    if len(upper) and len(deep):
        ratio = float(deep["speed"].mean() / upper["speed"].mean())
    return {
        "beds": beds,
        "near_the_fovea": _flow_of(vessels.loc[vessels.index.isin(near)], layer),
        "deep_over_upper": ratio,
    }


@_of_a_network
def pressures(net: Network) -> dict[str, float | None]:
    """The pressures of the drawn trees where the beds of the field hang on them,
    mmHg: at the nodes where blood leaves the drawn arteries into made vessels
    (``arterial``) and where it enters the drawn veins from them (``venous``), each the
    mean by flow; their difference (``drop``); the ``highest`` pressure of any node;
    and, where the network reports it, the share of arterial roots whose pressure in
    the tree lies below the one that the beds need (``roots_below``).

    By the format a node of a drawn vessel carries the pressure of its tree, and at an
    arterial root the beds are given a flow, not a pressure. ``arterial`` and ``drop``
    are therefore what the trees leave between their roots, not what the solve of the
    beds found: the pressure that the beds need at each arterial root is in the report
    of the maker of the network, ``meta["flow"]["roots"]``, beside that of the tree.
    """
    joined = _connections(net)
    known = np.isfinite(net.pressure[joined.node]) & np.isfinite(joined.leaving)
    known &= net.in_field(net.x[joined.node], net.y[joined.node])
    feeding = known & (joined.kind == 1) & (joined.leaving > 0)
    draining = known & (joined.kind == 2) & (joined.leaving < 0)

    def mean(chosen: np.ndarray) -> float | None:
        """The pressure at the chosen connections, the mean by their flow."""
        if not chosen.any():
            return None
        weights = np.abs(joined.leaving[chosen])
        return float(np.average(net.pressure[joined.node[chosen]], weights=weights))

    arterial, venous = mean(feeding), mean(draining)
    return {
        "arterial": arterial,
        "venous": venous,
        "drop": None if arterial is None or venous is None else arterial - venous,
        "highest": (
            float(np.nanmax(net.pressure)) if np.isfinite(net.pressure).any() else None
        ),
        "roots_below": net.meta.get("flow", {}).get("roots_below"),
    }


@_of_a_network
def ties_against_the_flow(net: Network) -> dict[str, float]:
    """The made vessels on drawn vessels of the field through which blood runs the
    wrong way: out of a vein into the beds, or out of the beds into an artery.

    ``on_veins`` and ``on_arteries`` count the solved connections, ``veins_giving``
    and ``arteries_taking`` those that run the wrong way, and ``veins_giving_share``
    and ``arteries_taking_share`` their shares.
    """
    joined = _connections(net)
    solved = np.isfinite(joined.leaving) & net.in_field(
        net.x[joined.node], net.y[joined.node]
    )
    on_veins, on_arteries = solved & (joined.kind == 2), solved & (joined.kind == 1)
    giving, taking = on_veins & (joined.leaving > 0), on_arteries & (joined.leaving < 0)
    return {
        "on_veins": float(on_veins.sum()),
        "veins_giving": float(giving.sum()),
        "veins_giving_share": float(giving.sum() / max(on_veins.sum(), 1)),
        "on_arteries": float(on_arteries.sum()),
        "arteries_taking": float(taking.sum()),
        "arteries_taking_share": float(taking.sum() / max(on_arteries.sum(), 1)),
    }


@_of_a_network
def ring_speed(
    net: Network, plateau_um: tuple[float, float] = (400.0, 1000.0)
) -> dict[str, float]:
    """The speed of the blood in the terminal ring against that in the superficial bed
    farther out: the mean speed over the length of the solved pieces of the ring
    (``ring_mm_s``), the same for the capillaries of the superficial bed at
    ``plateau_um`` outside the outline of the avascular zone (``plateau_mm_s``), and
    the first over the second (``ratio``). A plateau of which a part lies outside field
    and margin is refused, as a band of :func:`lengths_about_the_zone` is."""
    region = _zone_of_all_vessels(net)
    outside = ndimage.distance_transform_edt(~region) * _ZONE_PIXEL * 1000.0
    _require_band(net, (outside > plateau_um[0]) & (outside <= plateau_um[1]), *plateau_um)
    solved = np.isfinite(net.speed) & _about_the_fovea(net)
    ring = solved & (net.role == RING)
    bed = solved & (net.role == FIRST_CAPILLARY_ROLE) & (net.bed == interchange.SUPERFICIAL)
    size = region.shape[0]
    column = np.floor((net.middle[:, 0] + _ZONE_HALF) / _ZONE_PIXEL).astype(int)
    row = np.floor((net.middle[:, 1] + _ZONE_HALF) / _ZONE_PIXEL).astype(int)
    on_picture = (column >= 0) & (column < size) & (row >= 0) & (row < size)
    from_outline = np.full(net.piece_count, np.inf)
    from_outline[on_picture] = outside[row[on_picture], column[on_picture]]
    plateau = bed & (from_outline > plateau_um[0]) & (from_outline <= plateau_um[1])
    in_ring = _weighted(net.speed[ring], net.length_in_space[ring])["mean"]
    beyond = _weighted(net.speed[plateau], net.length_in_space[plateau])["mean"]
    ratio = in_ring / beyond if beyond > 0 else float("nan")
    return {"ring_mm_s": in_ring, "plateau_mm_s": beyond, "ratio": ratio}


# ----------------------------------------------------------------------------
# the trees: where arteries and veins cross
# ----------------------------------------------------------------------------
def _cross_points(
    ax0: np.ndarray,
    ay0: np.ndarray,
    ax1: np.ndarray,
    ay1: np.ndarray,
    bx0: np.ndarray,
    by0: np.ndarray,
    bx1: np.ndarray,
    by1: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Where straight pieces A and straight pieces B properly intersect on the plane:
    the number of the piece of A and of the piece of B, how far along each the place
    lies (0 to 1), and the place. Pairs are looked for through a grid whose cells are
    longer than every piece."""
    nothing = np.zeros(0)
    none = (nothing.astype(int), nothing.astype(int), nothing, nothing, nothing, nothing)
    if len(ax0) == 0 or len(bx0) == 0:
        return none
    longest = max(
        np.hypot(ax1 - ax0, ay1 - ay0).max(initial=0.0),
        np.hypot(bx1 - bx0, by1 - by0).max(initial=0.0),
    )
    cell = max(0.06, 1.05 * float(longest))
    a_x, a_y = (ax0 + ax1) / 2, (ay0 + ay1) / 2
    b_x, b_y = (bx0 + bx1) / 2, (by0 + by1) / 2
    x_min, y_min = min(a_x.min(), b_x.min()) - cell, min(a_y.min(), b_y.min()) - cell
    a_column = np.floor((a_x - x_min) / cell).astype(np.int64)
    a_row = np.floor((a_y - y_min) / cell).astype(np.int64)
    b_column = np.floor((b_x - x_min) / cell).astype(np.int64)
    b_row = np.floor((b_y - y_min) / cell).astype(np.int64)
    width = int(max(a_column.max(), b_column.max())) + 3
    b_key = b_row * width + b_column
    order = np.argsort(b_key, kind="stable")
    b_sorted = b_key[order]
    found = []
    for row_step in (-1, 0, 1):
        for column_step in (-1, 0, 1):
            key = (a_row + row_step) * width + (a_column + column_step)
            first = np.searchsorted(b_sorted, key, side="left")
            count = np.searchsorted(b_sorted, key, side="right") - first
            if count.sum() == 0:
                continue
            i = np.repeat(np.arange(len(key)), count)
            offset = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
            j = order[np.repeat(first, count) + offset]
            rx, ry = ax1[i] - ax0[i], ay1[i] - ay0[i]
            sx, sy = bx1[j] - bx0[j], by1[j] - by0[j]
            across = rx * sy - ry * sx
            qx, qy = bx0[j] - ax0[i], by0[j] - ay0[i]
            with np.errstate(divide="ignore", invalid="ignore"):
                t = (qx * sy - qy * sx) / across
                u = (qx * ry - qy * rx) / across
                hit = (across != 0) & (t > 0) & (t < 1) & (u > 0) & (u < 1)
            if hit.any():
                i, j, t, u = i[hit], j[hit], t[hit], u[hit]
                found.append((i, j, t, u, ax0[i] + t * rx[hit], ay0[i] + t * ry[hit]))
    if not found:
        return none
    joined = tuple(np.concatenate([each[k] for each in found]) for k in range(6))
    return joined[0], joined[1], joined[2], joined[3], joined[4], joined[5]


def _clusters(x: np.ndarray, y: np.ndarray, within: float) -> np.ndarray:
    """The group of each point: points nearer to each other than ``within`` are one
    group, and so are the points that a chain of such points joins."""
    if len(x) == 0:
        return np.zeros(0, dtype=int)
    pairs = cKDTree(np.column_stack([x, y])).query_pairs(within, output_type="ndarray")
    graph = sparse.coo_matrix(
        (np.ones(len(pairs), np.int8), (pairs[:, 0], pairs[:, 1])), shape=(len(x), len(x))
    )
    return csgraph.connected_components(graph, directed=False)[1]


@dataclass(frozen=True)
class _CrossingPairs:
    """The pairs of an arterial and a venous piece that cross on the projection in the
    field: the two pieces, how far along each the crossing lies, and its place."""

    artery: np.ndarray
    vein: np.ndarray
    along_artery: np.ndarray
    along_vein: np.ndarray
    x: np.ndarray
    y: np.ndarray

    def depth_of(self, net: Network, piece: np.ndarray, along: np.ndarray) -> np.ndarray:
        """The depth of pieces at a share of the way along them, mm."""
        return net.depth[net.a[piece]] + along * (
            net.depth[net.b[piece]] - net.depth[net.a[piece]]
        )


def _crossing_pairs(net: Network, pieces: np.ndarray) -> _CrossingPairs:
    """The pairs of an arterial and a venous piece among the chosen pieces that cross
    in the field."""
    longest = float(net.length[pieces].max(initial=0.0))
    near = pieces & _near(net, net.centre, net.side + longest + 1e-9)
    arteries = np.flatnonzero(near & (net.kind == ARTERY))
    veins = np.flatnonzero(near & (net.kind == VEIN))
    i, j, t, u, x, y = _cross_points(
        net.x[net.a[arteries]],
        net.y[net.a[arteries]],
        net.x[net.b[arteries]],
        net.y[net.b[arteries]],
        net.x[net.a[veins]],
        net.y[net.a[veins]],
        net.x[net.b[veins]],
        net.y[net.b[veins]],
    )
    inside = net.in_field(x, y)
    return _CrossingPairs(
        artery=arteries[i[inside]],
        vein=veins[j[inside]],
        along_artery=t[inside],
        along_vein=u[inside],
        x=x[inside],
        y=y[inside],
    )


@_of_a_network
def artery_vein_crossings(
    net: Network, pieces: np.ndarray | None = None, together: float = 0.015
) -> pd.DataFrame:
    """The places in the field at which an artery and a vein cross on the projection.

    Looked at are the chosen pieces (by default the kept vessels) of the kinds artery
    and vein. Two pieces cross where their centrelines intersect; intersections nearer
    to one another than ``together`` mm are one crossing, and it is described by the
    pair of pieces whose thinner vessel is the widest. One row per crossing, in the
    order of x and y: its place (``x``, ``y``), the lumens (``artery_um``, ``vein_um``
    and the ``thinner_um`` of the two), whether the artery lies nearer to the inner
    surface there (``artery_on_top``), the distance between the two walls along depth
    (``gap_um``; negative where one lumen runs through the other) and the number of
    pairs of pieces that the crossing stands for (``pairs``).

    The crossings that a grader marks on an image are those of vessels that the image
    shows: of the kept vessels, or of all arteries and veins (``np.isin(net.kind, (1,
    2))``) with a ``thinner_um`` of 15 or more.
    """
    pair = _crossing_pairs(net, net.kept if pieces is None else _chosen(net, pieces))
    artery_um, vein_um = net.diameter_um[pair.artery], net.diameter_um[pair.vein]
    thinner = np.minimum(artery_um, vein_um)
    group = _clusters(pair.x, pair.y, together)
    order = np.lexsort((-thinner, group))
    begins = np.ones(len(order), dtype=bool)
    begins[1:] = group[order][1:] != group[order][:-1]
    first = order[begins]
    above = pair.depth_of(net, pair.artery, pair.along_artery)
    below = pair.depth_of(net, pair.vein, pair.along_vein)
    gap = np.abs(above - below) - (net.radius[pair.artery] + net.radius[pair.vein])
    table = pd.DataFrame(
        {
            "x": pair.x[first],
            "y": pair.y[first],
            "artery_um": artery_um[first],
            "vein_um": vein_um[first],
            "thinner_um": thinner[first],
            "artery_on_top": (above < below)[first],
            "gap_um": 1000.0 * gap[first],
            "pairs": np.bincount(group, minlength=len(first))[group[first]],
        }
    )
    return table.sort_values(["x", "y"], kind="stable").reset_index(drop=True)


def _axis_distance(
    p1: np.ndarray, p2: np.ndarray, q1: np.ndarray, q2: np.ndarray
) -> np.ndarray:
    """The least distance in space between the straight pieces p1-p2 and q1-q2, row by
    row."""
    d1, d2, r = p2 - p1, q2 - q1, p1 - q1
    a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
    b, c = (d1 * d2).sum(1), (d1 * r).sum(1)
    den = a * e - b * b
    s = np.clip(np.where(den > 1e-18, (b * f - c * e) / np.maximum(den, 1e-18), 0.0), 0, 1)
    t = np.clip((b * s + f) / np.maximum(e, 1e-18), 0, 1)
    s = np.clip((b * t - c) / np.maximum(a, 1e-18), 0, 1)
    return np.linalg.norm((p1 + d1 * s[:, None]) - (q1 + d2 * t[:, None]), axis=1)


@_of_a_network
def overlapping_lumens(net: Network) -> dict[str, float]:
    """Arteries and veins of the node table whose lumens run through each other.

    Looked at is every pair of a drawn arterial and a drawn venous piece that cross on
    the projection in the field (``pairs``). ``overlapping`` is the number of them
    whose axes come nearer to each other in space than the sum of their radii, and
    ``deepest_um`` how far the two lumens of the worst pair reach into each other (0
    where none does).
    """
    pair = _crossing_pairs(net, net.drawn)

    def ends(piece: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The two ends of pieces in space."""
        first, second = net.a[piece], net.b[piece]
        return (
            np.column_stack([net.x[first], net.y[first], net.depth[first]]),
            np.column_stack([net.x[second], net.y[second], net.depth[second]]),
        )

    gap = _axis_distance(*ends(pair.artery), *ends(pair.vein))
    gap = gap - net.radius[pair.artery] - net.radius[pair.vein]
    return {
        "pairs": float(len(gap)),
        "overlapping": float((gap < 0).sum()),
        "deepest_um": float(1000.0 * max(0.0, -gap.min(initial=0.0))),
    }


@_of_a_network
def circle_crossings(
    net: Network,
    radius: float = 1.2,
    pieces: np.ndarray | None = None,
    least_lumen_um: float = 0.0,
) -> dict[str, float]:
    """The arteries and the veins that cross a circle about the fovea.

    Counted are the chosen pieces (by default the kept vessels) with a lumen of
    ``least_lumen_um`` or more that have one end inside ``radius`` mm and the other on
    the circle or outside it, by their kind: ``arteries`` and ``veins``. A vessel that
    winds across the circle is counted every time it crosses. A circle that does not
    lie in the field is refused.
    """
    _require_circle(net, radius, f"circle of {radius:g} mm about the fovea", False)
    chosen = net.kept if pieces is None else _chosen(net, pieces)
    from_a, from_b = np.hypot(net.x[net.a], net.y[net.a]), np.hypot(
        net.x[net.b], net.y[net.b]
    )
    crossing = chosen & (np.minimum(from_a, from_b) < radius)
    crossing &= (np.maximum(from_a, from_b) >= radius) & (net.diameter_um >= least_lumen_um)
    return {
        "arteries": float((crossing & (net.kind == ARTERY)).sum()),
        "veins": float((crossing & (net.kind == VEIN)).sum()),
    }


# ----------------------------------------------------------------------------
# what cannot be
# ----------------------------------------------------------------------------
@_of_a_network
def inside_drawn_lumens(net: Network) -> dict[str, float]:
    """Made vessels that run inside the lumen of a drawn vessel, in the field.

    A part of a made vessel is inside where its centreline is nearer in space to the
    axis of a drawn vessel than the radius of that vessel. A vessel that leaves a drawn
    vessel begins on its axis, so its first stretch is not counted: as far along the
    made vessels from the place where it leaves as 1.2 radii and 5 um. ``made_mm`` is
    the length in space that is inside, ``capillaries_mm`` that of capillaries,
    ``more_than_3um_inside_mm`` the length that lies deeper inside than 3 um and
    ``deepest_um`` how far inside the worst part lies.
    """
    made = np.flatnonzero(net.made)
    ways = sparse.coo_matrix(
        (net.length_in_space[made] + 1e-9, (net.a[made], net.b[made])),
        shape=(net.node_count, net.node_count),
    ).tocsr()
    leaves = np.flatnonzero(net.touched(net.drawn) & net.touched(net.made))
    from_drawn = np.full(net.node_count, np.inf)
    if len(leaves):
        from_drawn = csgraph.dijkstra(
            ways, directed=False, indices=leaves, min_only=True, limit=0.5
        )
    parts = _parts(net, _near(net, net.centre, net.side + 0.5))
    host = net.drawn[parts.piece]
    looked_at = ~host & net.in_field(parts.x, parts.y)
    points = np.column_stack([parts.x[looked_at], parts.y[looked_at], parts.depth[looked_at]])
    piece = parts.piece[looked_at]
    along = np.minimum(from_drawn[net.a[piece]], from_drawn[net.b[piece]])
    lumen = net.diameter_um[parts.piece]
    deepest = np.zeros(len(points))
    for lo, hi in _HOST_CLASSES:
        of_class = np.flatnonzero(host & (lumen >= lo) & (lumen < hi))
        if len(of_class) == 0 or len(points) == 0:
            continue
        axis = np.column_stack([parts.x[of_class], parts.y[of_class], parts.depth[of_class]])
        distance, nearest = cKDTree(axis).query(points, distance_upper_bound=0.21)
        found = np.isfinite(distance)
        radius = np.zeros(len(points))
        radius[found] = net.radius[parts.piece[of_class[nearest[found]]]]
        hit = found & (distance < radius) & (along > 1.2 * radius + 0.005)
        deepest = np.where(hit, np.maximum(deepest, radius - distance), deepest)
    inside = deepest > 0
    length = parts.length_in_space[looked_at]
    return {
        "made_mm": float(length[inside].sum()),
        "capillaries_mm": float(length[inside & net.capillary[piece]].sum()),
        "more_than_3um_inside_mm": float(length[deepest > 0.003].sum()),
        "deepest_um": float(1000.0 * deepest.max(initial=0.0)),
    }


@_of_a_network
def beyond_the_inner_retina(net: Network, surface: str = "z_inl_opl") -> dict[str, float]:
    """Vessels of the field that reach out of the inner retina, by the layer file.

    ``wall_below_mm`` is the length in space of the kept and pathway vessels whose
    lower wall, their depth and their radius, lies below ``surface`` (by default the
    border of the inner nuclear and the outer plexiform layer); ``share_below`` is that
    length over the drawn length of the field, and ``deepest_um`` how far below the
    worst wall lies (0 where none does). ``lumen_above_mm`` is the length of vessels of
    any kind whose upper wall lies above the inner surface of the retina.
    """
    parts = _parts(net, _reaching(net, net.centre, net.side))
    here = net.in_field(parts.x, parts.y)
    x, y, piece = parts.x[here], parts.y[here], parts.piece[here]
    depth, radius, length = parts.depth[here], net.radius[piece], parts.length_in_space[here]
    drawn = net.drawn[piece]
    below = depth + radius - _surface(net, surface)(x, y)
    above = _surface(net, "z_ilm")(x, y) - (depth - radius)
    drawn_length = length[drawn].sum()
    return {
        "wall_below_mm": float(length[drawn & (below > 0)].sum()),
        "share_below": (
            float(length[drawn & (below > 0)].sum() / drawn_length)
            if drawn_length > 0
            else float("nan")
        ),
        "deepest_um": float(1000.0 * max(np.max(below[drawn], initial=0.0), 0.0)),
        "lumen_above_mm": float(length[above > 0].sum()),
    }


def _numbers(listed: Any) -> list[float]:
    """Every number that a part of a description holds, however it is nested."""
    if isinstance(listed, dict):
        return [number for value in listed.values() for number in _numbers(value)]
    if isinstance(listed, (list, tuple)):
        return [number for value in listed for number in _numbers(value)]
    if isinstance(listed, (int, float)) and not isinstance(listed, bool):
        return [float(listed)]
    return []


@_of_a_network
def removed_share(net: Network) -> float | None:
    """What the maker of the network took out of its beds, over what the field has.

    ``meta["removed"]`` lists the lengths of what was taken out as small parts and as
    parts without a way to an artery (mm; every number in it counts, however it is
    arranged). Their sum is given over the projected length of the capillaries in the
    field. None for a network that does not say what was removed.
    """
    removed = net.meta.get("removed")
    if not removed:
        return None
    parts = _parts(net, net.capillary & _reaching(net, net.centre, net.side))
    in_field = parts.length[net.in_field(parts.x, parts.y)].sum()
    return float(sum(_numbers(removed)) / in_field) if in_field > 0 else float("nan")


@_of_a_network
def places_far(net: Network) -> int | None:
    """The number of places of the plan that found no junction of their bed within
    their reach, as the maker of the network lists them under
    ``meta["flow"]["places_far"]``; None for a network that does not say."""
    listed = net.meta.get("flow", {}).get("places_far")
    if listed is not None and not isinstance(listed, (list, tuple)):
        raise ValueError(
            "'places_far' of the flow of a description is the list of the places that "
            f"found no junction, one entry for each; got {listed!r}."
        )
    return None if listed is None else len(listed)


@_of_a_network
def largest_part(net: Network, bed: int = interchange.SUPERFICIAL) -> dict[str, float]:
    """How much of a bed hangs together.

    The capillaries with one bed label fall into parts, each connected through
    capillaries of that label anywhere in the network. ``parts`` is the number of
    parts with length in the field and ``largest`` the share of the projected length of
    the bed in the field that belongs to the largest of them. A bed that an artery
    crosses from edge to edge of the field is in two parts there.
    """
    index = np.flatnonzero(net.capillary & (net.bed == _bed_label(bed)))
    if len(index) == 0:
        return {"parts": 0.0, "largest": float("nan")}
    joined = sparse.coo_matrix(
        (np.ones(len(index), np.int8), (net.a[index], net.b[index])),
        shape=(net.node_count, net.node_count),
    )
    part = csgraph.connected_components(joined, directed=False)[1][net.a[index]]
    in_field = np.where(net.pieces_in_field[index], net.length[index], 0.0)
    of_part = np.bincount(part, weights=in_field)
    total = of_part.sum()
    return {
        "parts": float((of_part > 0).sum()),
        "largest": float(of_part.max() / total) if total > 0 else float("nan"),
    }


# ----------------------------------------------------------------------------
# the capillary-free zone beside the drawn vessels
# ----------------------------------------------------------------------------
def _nearest_wall(
    net: Network, parts: _Parts, host: np.ndarray, points: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """For points of the plane: the distance to the nearest wall of a drawn vessel
    (mm; negative under a lumen, infinite where no drawn vessel is nearer than 0.5 mm)
    and the piece whose wall it is (-1 where there is none). ``host`` says which parts
    are of drawn vessels. The wall is looked for among the vessels of one kind and one
    class of lumen at a time, so that a wide vessel is found behind a thin one."""
    best = np.full(len(points), np.inf)
    piece = np.full(len(points), -1)
    if len(points) == 0:
        return best, piece
    lumen, kind = net.diameter_um[parts.piece], net.kind[parts.piece]
    rows = np.arange(len(points))
    for of_kind in (ARTERY, VEIN):
        for lo, hi in _FREE_ZONE_CLASSES:
            chosen = np.flatnonzero(host & (kind == of_kind) & (lumen >= lo) & (lumen < hi))
            if len(chosen) == 0:
                continue
            axis = cKDTree(np.column_stack([parts.x[chosen], parts.y[chosen]]))
            distance, index = axis.query(
                points, k=min(4, len(chosen)), distance_upper_bound=0.5
            )
            if distance.ndim == 1:
                distance, index = distance[:, None], index[:, None]
            neighbour = parts.piece[chosen[np.minimum(index, len(chosen) - 1)]]
            wall = np.where(np.isfinite(distance), distance - net.radius[neighbour], np.inf)
            nearest = np.argmin(wall, axis=1)
            better = wall[rows, nearest] < best
            best[better] = wall[rows, nearest][better]
            piece[better] = neighbour[rows, nearest][better]
    return best, piece


def _free_zone_classes(net: Network) -> dict[str, np.ndarray]:
    """The classes of drawn vessels beside which the capillary-free zone is measured
    when none are given, each by its name."""
    lumen = net.diameter_um
    artery, vein = net.kept & (net.kind == ARTERY), net.kept & (net.kind == VEIN)
    classes = {
        f"kept arteries of {lo} to {hi} um": artery & (lumen >= lo) & (lumen < hi)
        for lo, hi in ((20, 30), (30, 45), (45, 70), (20, 70))
    }
    classes["pathway vessels"] = net.role == PATHWAY_VESSEL
    classes["kept veins under 45 um"] = vein & (lumen < 45)
    return classes


@_of_a_network
def free_zone(
    net: Network,
    vessels: dict[str, np.ndarray] | None = None,
    leave_out: Sequence[tuple[tuple[float, float], float]] | None = None,
) -> pd.DataFrame:
    """The capillary-free zone beside the drawn vessels, class by class.

    Every place of the field (a grid of 4 um) and every part of a superficial capillary
    belongs to the drawn vessel whose wall is nearest to it on the projection; its
    distance from that wall is negative under the lumen. For the vessels of a class the
    profile is the length of superficial capillary per area of tissue in rings of 5 um
    of that distance, and the plateau is the profile from 90 to 150 um.

    One row per class of ``vessels``, a name with the drawn pieces that belong to it;
    by default the kept arteries of 20 to 30, of 30 to 45, of 45 to 70 and of 20 to 70
    um, the pathway vessels, and the kept veins under 45 um. Its columns: the length of
    the vessels of the class that is looked at (``vessel_mm``), the tissue nearest to
    them (``tissue_mm2``), the ``plateau`` (mm per mm^2), the density within 20 um of
    the wall over the plateau (``within_20um``), the distance from the wall at which
    the profile first reaches half of the plateau (``half_plateau_um``; 0 where the bed
    comes up to the wall) and the width of the zone on one side by the length that is
    missing below the plateau out to 90 um (``missing_um``; NaN for less than 0.3 mm of
    vessel). A class with less than 0.02 mm^2 of tissue beyond 90 um has no plateau and
    NaN in what follows from it.

    ``leave_out`` are circles, each a centre and a radius, that are not looked at; by
    default 0.7 mm about the fovea, where the beds thin out, and the nerve head with
    0.15 mm about it.
    """
    classes = _free_zone_classes(net) if vessels is None else vessels
    if leave_out is None:
        anat = net.meta["anat"]
        head = (float(anat["disc"][0]), float(anat["disc"][1]))
        leave_out = (((0.0, 0.0), 0.7), (head, float(anat["disc_radius"]) + 0.15))

    def looked_at(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Whether places lie in the field and outside the circles that are left out."""
        chosen = net.in_field(x, y)
        for (centre_x, centre_y), radius in leave_out:
            chosen &= np.hypot(x - centre_x, y - centre_y) > radius
        return chosen

    cx, cy = net.centre
    half = net.side / 2
    grid_x, grid_y = np.meshgrid(
        np.arange(cx - half + _FREE_ZONE_GRID / 2, cx + half, _FREE_ZONE_GRID),
        np.arange(cy - half + _FREE_ZONE_GRID / 2, cy + half, _FREE_ZONE_GRID),
    )
    places = np.column_stack([grid_x.ravel(), grid_y.ravel()])
    places = places[looked_at(places[:, 0], places[:, 1])]
    parts = _parts(net, _near(net, net.centre, net.side + 1.1))
    host = net.drawn[parts.piece]
    seen = looked_at(parts.x, parts.y)
    capillary = seen & net.capillary[parts.piece]
    capillary &= net.bed[parts.piece] == interchange.SUPERFICIAL
    place_wall, place_piece = _nearest_wall(net, parts, host, places)
    capillary_wall, capillary_piece = _nearest_wall(
        net, parts, host, np.column_stack([parts.x[capillary], parts.y[capillary]])
    )
    capillary_length = parts.length[capillary]
    middle = (_FREE_ZONE_RINGS[:-1] + _FREE_ZONE_RINGS[1:]) / 2
    far, near = middle > 90, (middle > 0) & (middle < 20)
    inner = (middle > 0) & (middle < 90)
    rows = {}
    for name, members in classes.items():
        # a place or a part without a drawn vessel in reach has the piece -1
        of_class = np.append(members & net.drawn, False)
        vessel_mm = float(parts.length[host & seen & of_class[parts.piece]].sum())
        mine = of_class[place_piece]
        area = np.histogram(1000.0 * place_wall[mine], bins=_FREE_ZONE_RINGS)[0]
        area = area * _FREE_ZONE_GRID**2
        mine = of_class[capillary_piece]
        length = np.histogram(
            1000.0 * capillary_wall[mine],
            bins=_FREE_ZONE_RINGS,
            weights=capillary_length[mine],
        )[0]
        row = {
            "vessel_mm": vessel_mm,
            "tissue_mm2": float(area.sum()),
            "plateau": float("nan"),
            "within_20um": float("nan"),
            "half_plateau_um": float("nan"),
            "missing_um": float("nan"),
        }
        plateau = length[far].sum() / area[far].sum() if area[far].sum() >= 0.02 else 0.0
        if plateau > 0:
            density = np.where(area > 0.002, length / np.maximum(area, 1e-12), np.nan)
            reached = np.flatnonzero((middle > 0) & (density >= 0.5 * plateau))
            row["plateau"] = float(plateau)
            row["within_20um"] = float(
                length[near].sum() / max(area[near].sum(), 1e-12) / plateau
            )
            if len(reached):
                row["half_plateau_um"] = float(middle[reached[0]] - 2.5)
            if vessel_mm > 0.3:
                missing = (plateau * area[inner] - length[inner]).sum()
                row["missing_um"] = float(1000.0 * missing / (2.0 * plateau * vessel_mm))
        elif area[far].sum() >= 0.02:
            row["plateau"] = 0.0
        rows[name] = row
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("vessels")


# ----------------------------------------------------------------------------
# two fields of one eye
# ----------------------------------------------------------------------------
@_of_a_network
def compare_fields(
    small: Network, large: Network, flow_tolerance: float = 0.02
) -> dict[str, float]:
    """Two networks of one eye where they overlap: whether the smaller is a part of
    the larger.

    A piece of the smaller has a counterpart when a piece of the larger has both ends
    within 1 nm of its ends, in either order. Looked at are the pieces of the smaller
    whose two ends lie in the square that the larger holds, its field with its margin
    (``pieces``). ``without`` is the number of them that have no counterpart,
    ``another_lumen`` the number with a counterpart whose radius differs by more than
    1e-9 of it, and ``another_label`` the number with one of another kind, bed or role.

    The flows are compared on the made pieces with their middle in the field of the
    smaller that are solved in both (``flows``): ``flow_off`` is the number whose flows
    differ by more than ``flow_tolerance`` of the larger of the two, a flow the other
    way round being another flow, and ``flow_off_share`` their share.
    """

    def ends(net: Network, index: np.ndarray) -> np.ndarray:
        """The two ends of pieces in space, six numbers each."""
        first, second = net.a[index], net.b[index]
        return np.column_stack(
            [
                net.x[first],
                net.y[first],
                net.depth[first],
                net.x[second],
                net.y[second],
                net.depth[second],
            ]
        )

    held = _measured(large).side + 2.0 * float(large.meta["field"]["margin"])
    inside = _in_square(small.x, small.y, large.centre, held)
    mine = np.flatnonzero(inside[small.a] & inside[small.b])
    reach = small.side + 2.0 * float(small.meta["field"]["margin"]) + 0.1
    theirs = np.flatnonzero(_near(large, small.centre, reach))
    counterpart = np.full(len(mine), -1)
    same_way = np.ones(len(mine), dtype=bool)
    if len(mine) and len(theirs):
        there = ends(large, theirs)
        both_ways = np.vstack([there, there[:, [3, 4, 5, 0, 1, 2]]])
        distance, found = cKDTree(both_ways).query(
            ends(small, mine), distance_upper_bound=1.5e-6
        )
        has = np.isfinite(distance)
        counterpart[has] = theirs[found[has] % len(theirs)]
        same_way[has] = found[has] < len(theirs)
    has = counterpart >= 0
    here, there_piece = mine[has], counterpart[has]
    lumen_off = (
        np.abs(small.radius[here] - large.radius[there_piece]) > 1e-9 * small.radius[here]
    )
    label_off = (
        (small.kind[here] != large.kind[there_piece])
        | (small.bed[here] != large.bed[there_piece])
        | (small.role[here] != large.role[there_piece])
    )
    flow_here = small.flow[here]
    flow_there = np.where(same_way[has], 1.0, -1.0) * large.flow[there_piece]
    compared = np.isfinite(flow_here) & np.isfinite(flow_there)
    compared &= small.made[here] & small.pieces_in_field[here]
    size = np.maximum(np.abs(flow_here[compared]), np.abs(flow_there[compared]))
    difference = np.abs(flow_here[compared] - flow_there[compared])
    off = difference > flow_tolerance * size
    return {
        "pieces": float(len(mine)),
        "without": float((~has).sum()),
        "another_lumen": float(lumen_off.sum()),
        "another_label": float(label_off.sum()),
        "flows": float(compared.sum()),
        "flow_off": float(off.sum()),
        "flow_off_share": float(off.mean()) if len(off) else float("nan"),
    }


# ----------------------------------------------------------------------------
# what is aimed at
# ----------------------------------------------------------------------------
# What the value of a target is: measured in real eyes, in the source that the target
# names; a measured or an estimated value of real eyes whose source the target does not
# name; or what any network must or should have, which is no measurement of an eye.
MEASURED, UNSOURCED, REQUIRED = "measured", "unsourced", "required"
TARGET_KINDS = (MEASURED, UNSOURCED, REQUIRED)


@dataclass(frozen=True)
class Target:
    """One quantity with the value that is aimed at: how it is measured on a network,
    the value, the tolerance for the mean of eight eyes, the source of the value, and
    the functions of this module that measure it.

    ``kind`` says what the value is. ``MEASURED``: measured in real eyes, in the
    ``source`` that the target names. ``UNSOURCED``: a measured or an estimated value
    of real eyes whose source the target does not name. ``REQUIRED``: what any network
    must or should have, such as a count of 0, a share of 1 or a ring that is closed;
    it is a condition on a network and no measurement of an eye, and a report must not
    print it as one.

    ``first_design`` marks a target that is a condition of one design of the capillary
    beds: of the mesh that its generator makes, or of what its maker reports about its
    own work. Such a target stands only until a generator of beds is in the package.
    """

    quantity: str
    value: str
    tolerance: str
    source: str
    measured_by: tuple[str, ...]
    kind: str
    first_design: bool = False


_CHAN_WINDOW = "in a window of 1 mm at 2 mm nasal of the fovea"
_ROSE_O = "ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880"
_CROSSINGS_MARKED = "17.2 with a standard deviation of 8.4, marked on 39 images"

# Eight eyes are eight grown eyes of average caliber in a field of 4 mm at (0.5, 0),
# unless a quantity names its field; 3 mm at the fovea is the field of 3 mm at (0, 0) and
# the temporal field that of 3 mm at (-4.24, 4.24). Beds are named by their labels: 0 the
# bed of the nerve fibre layer, 1 the superficial, 2 the intermediate and 3 the deep bed.
# Eighteen targets are measured in the source that they name, fourteen give a value of
# real eyes without naming where it was measured, and twenty-one state what a network
# must or should have. Five are conditions of one design of the beds (A4, A6, D6, H3 and
# H4): a mesh of closed loops and of three-way junctions, a ring that is one chain of its
# role, and two reports of its maker.
TARGETS: dict[str, Target] = {
    "A1": Target(
        f"length of the vessels of each bed label per area {_CHAN_WINDOW}: projected "
        "length of the centrelines over the area, beds 0 to 3",
        "21.0, 26.9, 23.6 and 21.7 mm per mm^2",
        "within 12 % each",
        "Chan 2012",
        ("bed_lengths",),
        MEASURED,
    ),
    "A2": Target(
        "the same by depth instead of by label, in the layers of the layer file",
        "21.0, 26.9, 23.6 and 21.7 mm per mm^2",
        "within 12 % each",
        "Chan 2012",
        ("depth_layer_lengths",),
        MEASURED,
    ),
    "A3": Target(
        "mean area of the loops that the vessels of a bed label enclose, from wall to "
        "wall, in the same window, beds 0 to 3",
        "4,940, 3,954, 5,424 and 6,867 um^2",
        "within 25 % each",
        "Chan 2012",
        ("bed_loops",),
        MEASURED,
    ),
    "A4": Target(
        "how closed the mesh of a bed is: the share of the window inside enclosed loops "
        "over what a closed mesh of that loop size gives",
        "1",
        "at least 0.85 for beds 1 to 3 and at least 0.60 for bed 0",
        "",
        ("bed_loops",),
        REQUIRED,
        first_design=True,
    ),
    "A5": Target(
        "lumen of the capillaries in the same window: mean and standard deviation over "
        "their length",
        "6.5 and 0.9 um",
        "within 0.4 and within 0.3 um",
        "",
        ("capillary_lumen",),
        UNSOURCED,
    ),
    "A6": Target(
        "share of the junctions at which four or more vessels meet; length of a "
        "capillary between two junctions",
        "three vessels meet at a junction; between 40 um (every projected loop closed) "
        "and 230 um (vessels chosen for tracking)",
        "at most 0.10; the length is reported",
        "",
        ("junctions", "capillary_shapes"),
        UNSOURCED,
        first_design=True,
    ),
    "A7": Target(
        "length of a capillary between two junctions over the chord between its ends, "
        "mean over vessels",
        "1.31 with a standard deviation of 0.40, on vessels chosen for tracking",
        "at least 1.10",
        "",
        ("capillary_shapes",),
        UNSOURCED,
    ),
    "B1": Target(
        "superficial capillary length per area in a band of 45 um outside the outline "
        "of the avascular zone",
        "30.3 to 34.0 mm per mm^2",
        "28 to 37 mm per mm^2",
        "Tam 2010",
        ("lengths_about_the_zone",),
        MEASURED,
    ),
    "B2": Target(
        "capillaries of beds 1 and 2 together: the first 200 um outside the outline of "
        "the zone over the plateau at 400 to 1000 um",
        "0.78",
        "within 0.08",
        "Rosen 2019",
        ("lengths_about_the_zone",),
        MEASURED,
    ),
    "B3": Target(
        "capillaries of beds 1 and 2 together in the rings 300 to 400 um and 400 to 800 "
        "um from the foveal centre",
        "35 and 46 mm per mm^2, in one focal plane",
        "within 20 %",
        "Pinhas 2014",
        ("lengths_about_the_fovea",),
        MEASURED,
    ),
    "C1": Target(
        "depths of the three highest maxima of the depth profile of the made vessels at "
        "1 mm temporal of the fovea, blurred to 6.3 um",
        "67, 115 and 157 um",
        "within 12 um",
        "Lavia 2020",
        ("depth_profile_peaks", "highest_peaks"),
        MEASURED,
    ),
    "C2": Target(
        "separations of the beds 1, 2 and 3 there, by their labels",
        "48 and 42 um",
        "within 8 um",
        "",
        ("bed_depths",),
        UNSOURCED,
    ),
    "C3": Target(
        "eccentricity on the temporal-superior diagonal at which the intermediate bed "
        "falls below 26 % and below 10 % of its plateau",
        "about 6.0 and 8.2 mm",
        "within 0.8 mm",
        "",
        ("lengths_by_eccentricity", "plateau_lengths", "falls_below"),
        UNSOURCED,
    ),
    "C4": Target(
        "bed 0: spacing of its capillaries across the fibres on circles 0.25 to 1.0 mm "
        "beyond the edge of the disc",
        "30 to 42 um",
        "inside that range",
        "Yu 2015",
        ("nerve_fibre_bed",),
        MEASURED,
    ),
    "C5": Target(
        "bed 0: share of its length below the border of the nerve fibre and the "
        "ganglion cell layer",
        "0",
        "at most 1 %",
        "",
        ("nerve_fibre_bed",),
        REQUIRED,
    ),
    "C6": Target(
        "capillaries on the nerve head",
        "present",
        "more than 5 mm per mm^2",
        "",
        ("nerve_fibre_bed",),
        REQUIRED,
    ),
    "C7": Target(
        "share of the temporal field on which the deep bed is built, and the "
        "intermediate bed at 6 mm temporal, in the eyes with the largest critical "
        "thickness of the eight and in one made with it two standard deviations above "
        "the mean",
        "1; present (the deep bed has 0.83 of its plateau at 8 mm)",
        "at least 0.99; present",
        "Lavia 2020",
        ("bed_cover", "bed_lengths"),
        MEASURED,
    ),
    "D1": Target(
        "area of the avascular zone over at least 200 eyes that are not grown: the "
        "outline that the layer model lays the terminal ring on",
        "0.278 mm^2 with a standard deviation of 0.101",
        "mean within 0.025 mm^2; standard deviation 0.08 to 0.12",
        "Linderman 2018",
        ("outline_measures",),
        MEASURED,
    ),
    "D2": Target(
        "acircularity of the zone followed at 10 um; its axis ratio; interquartile "
        "range of the direction of its long axis over eyes",
        "1.13 to 1.19; 1.19 with a standard deviation of 0.12; 47.6 degrees",
        "1.10 to 1.22; 1.12 to 1.24; 40 to 56 degrees",
        "",
        ("avascular_zone",),
        UNSOURCED,
    ),
    "D3": Target(
        "deepest point of any vessel, drawn or made, inside the outline that the "
        "network declares for its zone",
        "0",
        "at most 3 um",
        "",
        ("declared_zone",),
        REQUIRED,
    ),
    "D4": Target(
        "thickness of the inner retina at the innermost capillaries, over eyes",
        "68 and 66 um, with a standard deviation of 9",
        "mean 62 to 72 um",
        "Chui 2014",
        ("terminal_ring",),
        MEASURED,
    ),
    "D5": Target(
        "largest circle that fits the zone of each bed label: superficial, "
        "intermediate, deep",
        "515, 522 and 740 um, in 10 eyes",
        "within 120 um; weighs lightly",
        "Bonnin 2024",
        ("bed_zones",),
        MEASURED,
    ),
    "D6": Target(
        "the terminal ring is one closed chain of capillaries",
        "yes",
        "every eye",
        "",
        ("terminal_ring",),
        REQUIRED,
        first_design=True,
    ),
    "E1": Target(
        "tips of kept and pathway vessels in the field with no root within 30 um",
        "0",
        "0",
        "",
        ("bare_tips",),
        REQUIRED,
    ),
    "E2": Target(
        "arterial pathways with a tie, by the first bed that their blood meets: "
        "superficial, intermediate, deep",
        "79 : 21 : 0",
        "within 7 points",
        "An 2020",
        ("first_beds",),
        MEASURED,
    ),
    "E3": Target(
        "share of the inflow of the deep bed that does not come through a diving "
        "arteriole",
        "0 where there is an intermediate bed",
        "at most 1 %",
        "",
        ("deep_bed_inflow",),
        REQUIRED,
    ),
    "E4": Target(
        "collecting venules of the deep bed per mm^2 of the ring 0.5 to 1.4 mm about "
        "the fovea; their lumen",
        "3.5 to 4.3 per mm^2; 18.8 um with a standard deviation of 4.0",
        "3 to 5 per mm^2; 15 to 21 um",
        "",
        ("collecting_venules",),
        UNSOURCED,
    ),
    "E5": Target(
        "share of the venous pathways that carry blood of the deep bed",
        "35 to 39 %",
        "28 to 46 %",
        "",
        ("pathways",),
        UNSOURCED,
    ),
    "E6": Target(
        "pathways per mm^2: parts of a tree thinner than 20 um that leave a vessel of "
        "20 um or more and have something attached; feeding, draining",
        "9 to 11.6; 10 to 11",
        "7 to 13",
        "",
        ("pathways",),
        UNSOURCED,
    ),
    "F1": Target(
        "nodes that are not on a venous vessel of the node table and are out of "
        "balance by more than 1e-9 of their throughput",
        "0",
        "0",
        "",
        ("flow_balance",),
        REQUIRED,
    ),
    "F2": Target(
        "blood delivered to the veins over the blood that they are labelled with, per "
        "tile of 1 mm^2",
        "1",
        "0.9 to 1.1",
        "",
        ("delivered_over_nominal",),
        REQUIRED,
    ),
    "F3": Target(
        "flow of a capillary within 0.75 mm of the fovea, mean over vessels between "
        "junctions; speed of the red cells there",
        "19.9 pL/s; 1.18 to 1.49 mm/s",
        "within 25 %; 1.0 to 1.6 mm/s",
        "",
        ("capillary_flow",),
        UNSOURCED,
    ),
    "F4": Target(
        "standard deviation over mean of the speed in the capillaries of a bed, per "
        "vessel between junctions",
        "0.50 with a standard deviation of 0.056",
        "at most 0.90 for beds 1 and 2 and at most 0.95 for bed 3",
        "Bedggood and Metha 2012",
        ("capillary_flow",),
        MEASURED,
    ),
    "F5": Target(
        "share of the capillary length of a bed that runs slower than a tenth of its "
        "mean speed",
        "about 2 % of capillaries are without red cells",
        "at most 6 %",
        "",
        ("capillary_flow",),
        UNSOURCED,
    ),
    "F6": Target(
        "mean speed in the capillaries of bed 3 over that in the capillaries of the beds "
        "above it taken together, the labels 0 to 2",
        "0.7",
        "within 0.15",
        "Hwang 2023",
        ("capillary_flow",),
        MEASURED,
    ),
    "F7": Target(
        "pressure of the drawn trees at the arterial roots of the beds less that at "
        "their venous roots, each a mean by flow; share of arterial roots whose "
        "pressure in the tree lies below the one that the beds were solved with",
        "of the order of 5 to 15 mmHg; not measured in man",
        "reported, with the highest pressure of a node",
        "",
        ("pressures",),
        UNSOURCED,
    ),
    "F8": Target(
        "ties on veins that give blood to the beds",
        "0",
        "at most 1 %",
        "",
        ("ties_against_the_flow",),
        REQUIRED,
    ),
    "F9": Target(
        "mean speed in the terminal ring over that of bed 1 at 400 to 1000 um outside it",
        "about 1; not measured, but the ring is no dimmer than the bed in images",
        "at least 0.6",
        "",
        ("ring_speed",),
        UNSOURCED,
    ),
    "G1": Target(
        "3 mm at the fovea: crossings of an artery and a vein among the kept vessels",
        _CROSSINGS_MARKED,
        "10 to 28",
        _ROSE_O,
        ("artery_vein_crossings",),
        MEASURED,
    ),
    "G2": Target(
        "the same field: crossings of any two vessels of the kinds artery and vein "
        "with lumens of 15 um or more",
        _CROSSINGS_MARKED,
        "10 to 28",
        _ROSE_O,
        ("artery_vein_crossings",),
        MEASURED,
    ),
    "G3": Target(
        "kept arterioles and venules across the circle of 1.2 mm about the fovea",
        "9 pairs; 7 on angiograms",
        "reported",
        "",
        ("circle_crossings",),
        UNSOURCED,
    ),
    "G4": Target(
        "pairs of an artery and a vein of the node table whose lumens overlap in space",
        "0",
        "0",
        "",
        ("overlapping_lumens",),
        REQUIRED,
    ),
    "H1": Target(
        "capillary length inside the lumen of a kept or pathway vessel",
        "0",
        "0",
        "",
        ("inside_drawn_lumens",),
        REQUIRED,
    ),
    "H2": Target(
        "length of kept and pathway vessels whose wall lies below the border of the "
        "inner nuclear and the outer plexiform layer",
        "0",
        "0",
        "",
        ("beyond_the_inner_retina",),
        REQUIRED,
    ),
    "H3": Target(
        "length taken out as small parts and as parts without a way, over the "
        "capillary length of the field",
        "0",
        "at most 0.5 %",
        "",
        ("removed_share",),
        REQUIRED,
        first_design=True,
    ),
    "H4": Target(
        "places of the plan in field and margin that found no junction within their reach",
        "0",
        "0",
        "",
        ("places_far",),
        REQUIRED,
        first_design=True,
    ),
    "H5": Target(
        "3 mm at the fovea: share of the length of bed 1 in its largest connected part",
        "near 1",
        "at least 0.95",
        "",
        ("largest_part",),
        REQUIRED,
    ),
    "I1": Target(
        "beside kept arteries of 20 to 70 um: superficial capillary length within 20 um "
        "of the wall over the plateau",
        "near 0",
        "at most 0.10",
        "",
        ("free_zone",),
        REQUIRED,
    ),
    "I2": Target(
        "the same arteries: width of the zone by the length that is missing; spread of "
        "it between the classes 20 to 30, 30 to 45 and 45 to 70 um",
        "36 to 39 um a side; none",
        "25 to 45 um; at most 8 um",
        "Tang 2021",
        ("free_zone",),
        MEASURED,
    ),
    "I3": Target(
        "beside pathway vessels: distance from the wall at which the density reaches "
        "half of its plateau",
        "0",
        "at most 5 um",
        "",
        ("free_zone",),
        REQUIRED,
    ),
    "I4": Target(
        "beside kept veins under 45 um: the same distance",
        "0",
        "at most 5 um",
        "",
        ("free_zone",),
        REQUIRED,
    ),
    "J1": Target(
        "two fields of one eye: pieces of the smaller without the same piece in the "
        "larger; with another lumen; pieces of the smaller field proper with a flow "
        "more than 2 % off",
        "0; 0; 0",
        "0; 0; at most 0.1 %",
        "",
        ("compare_fields",),
        REQUIRED,
    ),
    "K1": Target(
        "between 1 and 3 mm from the fovea: share of the deep bed that lies in the "
        "slab that a device calls deep, by the rule of each of three devices and the "
        "layer file",
        "1",
        "at least 0.95 for each rule",
        "",
        ("slab_shares",),
        REQUIRED,
    ),
}
