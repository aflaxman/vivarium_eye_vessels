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
    crossings_without_a_junction(net)            # lumens that run through each other
    capillary_flow(net)["beds"]                  # speed and its unevenness, bed by bed

These are diagnostics, each with its definition. There is no sum of them and none is to
be made: a model that is tuned to a score has been fitted to it.

**Words.** A *piece* is a row of the segment table. A *drawn vessel* is a piece that a
network draws of the node table: of a *kept segment* (role 0) or of a *stem* (role 1), an
artery or a vein by its ``kind``. Every other piece was *made* for the beds. A
*capillary* is a piece of the roles 7 to 11, whatever its lumen, and a *vessel of a bed*
a piece with that ``bed`` label, so the arterioles and venules that run inside a bed
count with it. A *vessel between junctions* is all the pieces of one ``strand``. The
*field* is the square of ``meta["field"]`` without its margin; what a function counts, it
counts in the field unless it says otherwise, because a node in the margin may have lost
a piece to the cut.

**What a network holds.** A network ends where its field and its margin end, and a
measurement is of a place: a window, a ring or a circle about the fovea, a band about
the avascular zone, the fovea itself. A place that the network does not hold is refused
with ``ValueError``, by the name of the place and of the field: no vessel there is not
a bed of length 0. A length is taken where the network holds every vessel, in field and
margin; nodes are counted in the field. Where one entry of a larger answer is of such a
place and the rest is not, that entry is NaN. A bed label that the format does not
have, a choice of pieces that is not one truth value for each piece, and what is no
:class:`Network` (a table, say) are refused as well. A box is that of
:mod:`~vivarium_eye_vessels.retina.tissue`, x0, x1, y0, y1 in mm: what a network holds
(``Network.held``) is given so and asked so (``Network.holds``).

**Lengths.** A length per area is the projected length of the centrelines inside a
region over the area of the region. It is taken exactly: every piece is cut into parts
of at most 2 um, and a part counts where its middle lies. Loops and the avascular zone
are found on a picture of the projected centrelines (pixels of 0.5 and of 1 um), on
which a line is drawn wide enough to close.

**Two readings.** The roles say what a vessel was made as. A reader who does not know
them takes a network by lumens and labels: a *capillary by lumen* is a vessel that is
not drawn and thinner than 10 um, whatever its role; a *vessel between junctions* is a
chain of pieces between two nodes at which three or more pieces meet or a drawn vessel
stands, found on the graph and not read from ``strand``; a *collecting venule of the deep
bed* is a vein between beds of 10 um or more that stands on a node of the deep bed. The
two readings differ where an arteriole or a venule of a bed is thinner than 10 um, or a
capillary wider. A measurement says which one it takes; those that anatomy was measured
with on networks of several makers read by lumen.

**Labels.** A drawn vessel is *labelled*, an arteriole or a venule to whoever labels the
large vessels of an image, when its lumen is 15 um or more in an eye of average caliber
(:func:`labelled`).

**Flow.** A flow is positive from ``a`` to ``b``. The speed of a piece is the mean over
its lumen; red cells run in a column inside a layer without cells, faster by the square
of radius over radius less that layer. Where blood is followed through the network (which
bed it came through, what share of it passed a vessel of some kind), it is mixed at every
node in proportion to the flows that arrive. The trees of a solve are the kept segments,
which carry the flow and the pressure of their tree; the beds are solved with the stems,
and a *root* is a node of a kept segment on which a piece stands that is no kept
segment. What is asked of the trees against the beds (the balance of a node, the blood
that the veins are delivered, the pressures at the roots, the roots that give blood) is
asked so: a stem is drawn, and it is no tree.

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
    bed_params,
    interchange,
    whatever_numpy_reports,
)
from vivarium_eye_vessels.retina.tissue import Box

# The roles of the exchange format by what this module asks of them. The capillaries are
# the roles from the first capillary role on.
KEPT, STEM = interchange.TREE_ROLES
ARTERIOLE = interchange.ROLES.index("arteriole of a bed")
ARTERIOLE_BETWEEN_BEDS = interchange.ROLES.index("arteriole between beds")
VENULE_BETWEEN_BEDS = interchange.ROLES.index("venule between beds")
COLLECTING_VENULE = interchange.ROLES.index("collecting venule of the deep bed")
FIRST_CAPILLARY_ROLE = interchange.ROLES.index("capillary of a bed")
RING = interchange.RING_ROLE
# The arterioles: those of a bed and those between beds.
ARTERIOLES = (ARTERIOLE, ARTERIOLE_BETWEEN_BEDS)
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
# um: a vessel that is not drawn is a capillary by its lumen when it is thinner than this,
# and a vein between beds a collecting venule when it is not
_CAPILLARY_UNDER_UM = 10.0
# mm: a node that lies no farther than this from the edge of what a network holds may
# have lost a piece to the edge: the end of a vessel there is no blind end, and a
# vessel that reaches it may go on beyond the edge
_CUT = 0.025
# mm: feet of collecting venules, or draining places, nearer to one another are one
_ONE_PLACE = 0.040
# mm: how far beyond a window the picture reaches on which whole loops are found
_BEYOND = 0.2
# mm: pieces are cut this short where pairs that cross are looked for
_CROSSING_PART = 0.012
# mm and degrees: the direction of a branch is taken this far along it, and two branches
# of a junction run straight on when their directions differ by this much or more
_BRANCH_REACH = 0.015
_STRAIGHT_ON = 150.0
# um: the lumen from which a drawn vessel is labelled, and the one from which a segment
# of the node table is kept far from the fovea, both in an eye of average caliber
_LABEL_UM = float(bed_params.PARAMS["label_um"])
_KEEP_UM = float(bed_params.PARAMS["keep_um"][1])

_Arguments = ParamSpec("_Arguments")
_Result = TypeVar("_Result")


def _box(box: Box) -> Box:
    """The four numbers of a box, or an error that says what a box is."""
    try:
        x0, x1, y0, y1 = (float(value) for value in box)
        ordered = bool(np.isfinite([x0, x1, y0, y1]).all() and x0 <= x1 and y0 <= y1)
    except (TypeError, ValueError):
        ordered = False
    if not ordered:
        raise ValueError(
            "A box is x0, x1, y0, y1 in mm: four finite numbers with x0 <= x1 and "
            f"y0 <= y1; got {box!r}."
        )
    return x0, x1, y0, y1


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
        """The pieces that are drawn of the node table: kept segments and stems."""
        return self.role <= STEM

    @property
    def kept(self) -> np.ndarray:
        """The pieces of the kept segments of the node table."""
        return self.role == KEPT

    @property
    def made(self) -> np.ndarray:
        """The pieces that are not drawn of the node table."""
        return self.role > STEM

    @property
    def capillary(self) -> np.ndarray:
        """The pieces with the role of a capillary, whatever their lumen."""
        return self.role >= FIRST_CAPILLARY_ROLE

    @property
    def capillary_by_lumen(self) -> np.ndarray:
        """The pieces that are not drawn and have a lumen under 10 um, whatever their
        role: the capillaries of a reader who does not know the roles."""
        return self.made & (self.diameter_um < _CAPILLARY_UNDER_UM)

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

    def held(self, with_margin: bool = True) -> Box:
        """The square that the network holds as a box, x0, x1, y0, y1 (mm): its field
        with its margin, where it has every piece, or the field alone, where it has
        every node with all its pieces."""
        half = self.side / 2 + (self.margin if with_margin else 0.0)
        cx, cy = self.centre
        return cx - half, cx + half, cy - half, cy + half

    def holds(self, box: Box, with_margin: bool = True) -> bool:
        """Whether a box x0, x1, y0, y1 lies in what the network holds, to the
        nanometre. What is no box is refused with ``ValueError``: four numbers that
        were meant as x0, y0, x1, y1 are another box in this order, or none."""
        low_x, high_x, low_y, high_y = _box(box)
        x0, x1, y0, y1 = self.held(with_margin)
        return bool(
            low_x >= x0 - _NM
            and high_x <= x1 + _NM
            and low_y >= y0 - _NM
            and high_y <= y1 + _NM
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


def _require_held(net: Network, box: Box, place: str, with_margin: bool) -> None:
    """Raise ``ValueError`` unless a box x0, x1, y0, y1 lies in what the network holds:
    its field with its margin for a length, the field alone for a count of nodes."""
    if _measured(net).holds(box, with_margin):
        return
    x0, x1, y0, y1 = net.held(with_margin)
    cx, cy = net.centre
    margin = f" with its margin of {net.margin:g} mm" if with_margin else ""
    raise ValueError(
        f"The {place} does not lie in what the network holds: its field of {net.side:g} "
        f"mm at ({cx:g}, {cy:g}){margin}, x from {x0:g} to {x1:g} and y from {y0:g} to "
        f"{y1:g} mm. No vessel is measured where a network has none to show."
    )


def _window(centre: tuple[float, float], side: float) -> Box:
    """A square window as a box: x0, x1, y0, y1."""
    half = side / 2
    return centre[0] - half, centre[0] + half, centre[1] - half, centre[1] + half


def _require_window(net: Network, centre: tuple[float, float], side: float) -> None:
    """Refuse a square window that does not lie in field and margin."""
    place = f"window of {side:g} mm at ({centre[0]:g}, {centre[1]:g})"
    _require_held(net, _window(centre, side), place, with_margin=True)


def _require_circle(net: Network, radius: float, place: str, with_margin: bool) -> None:
    """Refuse a circle about the fovea that does not lie in what the network holds."""
    _require_held(net, (-radius, radius, -radius, radius), place, with_margin)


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
    box: Box,
    pixel: float,
) -> np.ndarray:
    """A picture of straight pieces: true where the centre of a pixel lies within
    ``half_width`` of a piece. ``box`` is x0, x1, y0, y1; pixel (row j, column i) has
    its centre at (x0 + (i + 0.5) pixel, y0 + (j + 0.5) pixel)."""
    x0, x1, y0, y1 = box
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
    box: Box,
    pixel: float,
    lumens: bool = False,
) -> np.ndarray:
    """The chosen pieces on the pixel grid of a box, x0, x1, y0, y1: their centrelines,
    or their lumens (never narrower than a centreline)."""
    index = np.flatnonzero(pieces)
    xa, ya = net.x[net.a[index]], net.y[net.a[index]]
    xb, yb = net.x[net.b[index]], net.y[net.b[index]]
    line = np.full(len(index), _LINE * pixel)
    half_width = np.maximum(net.radius[index], line) if lumens else line
    x0, x1, y0, y1 = box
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
# the graph, as a reader finds it who does not know the roles
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class _Incidence:
    """For every node the pieces that end at it, with the node at the other end of
    each: those of node k are ``piece[first[k] : first[k + 1]]``, first the pieces whose
    ``a`` the node is and then those whose ``b`` it is."""

    piece: np.ndarray
    other: np.ndarray
    first: np.ndarray

    def pieces(self, node: int) -> np.ndarray:
        """The pieces that end at a node."""
        return self.piece[self.first[node] : self.first[node + 1]]

    def others(self, node: int) -> np.ndarray:
        """The nodes at the other ends of those pieces, in their order."""
        return self.other[self.first[node] : self.first[node + 1]]


def _incidence(net: Network) -> _Incidence:
    """Which pieces end at which node, for all pieces of a network."""
    ends = np.concatenate([net.a, net.b])
    order = np.argsort(ends, kind="stable")
    count = np.bincount(ends, minlength=net.node_count)
    return _Incidence(
        piece=np.concatenate([np.arange(net.piece_count)] * 2)[order],
        other=np.concatenate([net.b, net.a])[order],
        first=np.concatenate([[0], np.cumsum(count)]),
    )


@dataclass(frozen=True)
class _Strands:
    """The vessels between junctions that chosen pieces form, found on the graph.

    Two chosen pieces are one vessel where they meet at a node at which nothing else
    ends. A vessel therefore ends at a node on which a piece stands that was not
    chosen, at a node with three pieces or more, and where it stops: at a blind end or
    at the edge of what the network holds. It also ends at every node that it is told
    to end at. ``of_piece`` gives every piece of the network
    its vessel (-1 for a piece that was not chosen). The other arrays have one entry per
    vessel: its two ends (``end_a``, ``end_b``: nodes; -1 for an end that it does not
    have, as a closed ring has none), whether both ends are junctions (``whole``: nodes
    with three pieces or more, or with a piece that was not chosen) and whether they
    are one node (``loop``), its length in space, its lumen (um, the mean over that
    length), the bed label of most of its length and the place of the middle of its
    length. ``stops`` says of every node whether a vessel ends there, and ``junction``
    whether it is a junction.
    """

    of_piece: np.ndarray
    end_a: np.ndarray
    end_b: np.ndarray
    whole: np.ndarray
    loop: np.ndarray
    length: np.ndarray
    lumen_um: np.ndarray
    bed: np.ndarray
    x: np.ndarray
    y: np.ndarray
    stops: np.ndarray
    junction: np.ndarray


def _strands(
    net: Network, pieces: np.ndarray, ending_at: np.ndarray | None = None
) -> _Strands:
    """The vessels between junctions of the chosen pieces, in the order of their first
    pieces. ``ending_at`` says of every node whether a vessel ends there whatever
    stands on it: no junction, but an end."""
    index = np.flatnonzero(pieces)
    degree = _measured(net).degree()
    held = net.touched(~pieces)
    stops = held | (degree != 2)
    if ending_at is not None:
        stops = stops | ending_at
    ends = np.concatenate([net.a[index], net.b[index]])
    which = np.concatenate([np.arange(len(index))] * 2)
    # a node at which a vessel runs on has two chosen pieces: they stand side by side
    # once the ends are put in the order of their nodes
    through = ~stops[ends]
    in_pairs = which[through][np.argsort(ends[through], kind="stable")]
    joined = sparse.coo_matrix(
        (np.ones(len(in_pairs) // 2, np.int8), (in_pairs[0::2], in_pairs[1::2])),
        shape=(len(index), len(index)),
    )
    count, strand = csgraph.connected_components(joined, directed=False)
    # the ends of a vessel: the first two of the nodes at which its pieces stop
    owner, node = np.concatenate([strand, strand])[~through], ends[~through]
    by_strand = np.argsort(owner, kind="stable")
    owner, node = owner[by_strand], node[by_strand]
    position = np.arange(len(owner))
    begins = np.ones(len(owner), dtype=bool)
    begins[1:] = owner[1:] != owner[:-1]
    rank = position - np.maximum.accumulate(np.where(begins, position, 0))
    end = np.full((count, 2), -1)
    end[owner[rank < 2], rank[rank < 2]] = node[rank < 2]
    junction = held | (degree >= 3)
    at_junctions = (end >= 0) & junction[np.maximum(end, 0)]
    whole = at_junctions.all(axis=1)

    in_space = net.length_in_space[index]
    weight = np.maximum(in_space, 1e-9)
    total = np.bincount(strand, weights=weight, minlength=count)
    length = np.bincount(strand, weights=in_space, minlength=count)
    by_label = np.zeros((count, len(BED_NAMES)))
    np.add.at(by_label, (strand, net.bed[index]), weight)

    def mean(values: np.ndarray, over: np.ndarray, sums: np.ndarray) -> np.ndarray:
        """The mean of a value of the pieces of each vessel, by a weight."""
        return np.bincount(strand, weights=over * values, minlength=count) / sums

    of_piece = np.full(net.piece_count, -1)
    of_piece[index] = strand
    return _Strands(
        of_piece=of_piece,
        end_a=end[:, 0],
        end_b=end[:, 1],
        whole=whole,
        loop=whole & (end[:, 0] == end[:, 1]),
        length=length,
        lumen_um=mean(net.diameter_um[index], in_space, np.maximum(length, 1e-12)),
        bed=by_label.argmax(axis=1),
        x=mean(net.middle[index, 0], weight, total),
        y=mean(net.middle[index, 1], weight, total),
        stops=stops,
        junction=junction,
    )


def _branch_direction(
    net: Network,
    at: _Incidence,
    stops: np.ndarray,
    node: int,
    piece: int,
    other: int,
    reach: float,
) -> tuple[float, float]:
    """The direction on the projection in which a branch leaves a node: from the node to
    the point of the branch that lies ``reach`` mm along it, or to the end of the branch
    where that is nearer. ``piece`` is the first piece of the branch and ``other`` its
    far end. A branch that leaves straight down has no direction, (0, 0)."""
    x0, y0 = net.x[node], net.y[node]
    walked = float(np.hypot(net.x[other] - x0, net.y[other] - y0))
    here, via = other, piece
    while walked < reach and not stops[here]:
        pieces, others = at.pieces(here), at.others(here)
        k = 0 if pieces[0] != via else 1
        onward = int(others[k])
        walked += float(np.hypot(net.x[onward] - net.x[here], net.y[onward] - net.y[here]))
        here, via = onward, int(pieces[k])
    dx, dy = float(net.x[here] - x0), float(net.y[here] - y0)
    norm = float(np.hypot(dx, dy))
    if norm < 1e-9:
        return 0.0, 0.0
    return dx / norm, dy / norm


def _straight_on(
    net: Network,
    at: _Incidence,
    stops: np.ndarray,
    nodes: np.ndarray,
    reach: float,
    straight: float,
) -> dict[tuple[int, int], int]:
    """At each of the given junctions, the branches that run straight on into one
    another: two branches whose directions differ by ``straight`` degrees or more, the
    pairs taken from the widest angle down and no branch twice. Given as (node, piece)
    with the piece that it runs on into, both ways."""
    partner: dict[tuple[int, int], int] = {}
    for node in nodes.tolist():
        pieces, others = at.pieces(node), at.others(node)
        direction = np.array(
            [
                _branch_direction(net, at, stops, node, int(piece), int(other), reach)
                for piece, other in zip(pieces, others)
            ]
        )
        known = np.hypot(direction[:, 0], direction[:, 1]) > 0.5
        if known.sum() < 2:
            continue
        angle = np.degrees(np.arccos(np.clip(direction @ direction.T, -1.0, 1.0)))
        first, second = np.triu_indices(len(pieces), 1)
        both = known[first] & known[second]
        first, second = first[both], second[both]
        between = angle[first, second]
        taken: set[int] = set()
        for k in np.argsort(-between, kind="stable"):
            if between[k] < straight:
                break
            p, q = int(first[k]), int(second[k])
            if p in taken or q in taken:
                continue
            taken.update((p, q))
            partner[(node, int(pieces[p]))] = int(pieces[q])
            partner[(node, int(pieces[q]))] = int(pieces[p])
    return partner


@dataclass(frozen=True)
class _Through:
    """Vessels between junctions joined into one where they run straight on through a
    junction, one entry each: the length in space, the number of vessels between
    junctions that it is made of, whether it closes on itself, whether each of its
    vessels has a junction at both ends, the bed label of most of its length, its
    lumen (um) and the place of the middle of its length."""

    length: np.ndarray
    strands: np.ndarray
    closed: np.ndarray
    whole: np.ndarray
    bed: np.ndarray
    lumen_um: np.ndarray
    x: np.ndarray
    y: np.ndarray


def _through(
    net: Network, strands: _Strands, partner: dict[tuple[int, int], int], at: _Incidence
) -> _Through:
    """The vessels that run straight on, from the vessels between junctions and the
    pairs of branches that run on into one another at their junctions."""
    count = len(strands.length)
    # the piece of each vessel at each of its two ends; a vessel that begins and ends
    # at one node has both of them there
    end_piece = np.full((count, 2), -1)
    for column, end in enumerate((strands.end_a, strands.end_b)):
        for row in np.flatnonzero(end >= 0).tolist():
            mine = [
                int(piece)
                for piece in at.pieces(int(end[row]))
                if strands.of_piece[piece] == row
            ]
            if mine:
                end_piece[row, column] = mine[0] if column == 0 or len(mine) == 1 else mine[1]
    where = {
        (int(end[row]), int(end_piece[row, column])): (row, column)
        for column, end in enumerate((strands.end_a, strands.end_b))
        for row in np.flatnonzero((end >= 0) & (end_piece[:, column] >= 0)).tolist()
    }
    onward: dict[tuple[int, int], tuple[int, int]] = {}
    for (node, piece), other_piece in partner.items():
        here, there = where.get((node, piece)), where.get((node, other_piece))
        if here is not None and there is not None:
            onward[here] = there
    of_strand = np.full(count, -1)
    rows: list[tuple[float, int, bool, bool, int, float, float, float]] = []
    for start in range(count):
        if of_strand[start] >= 0:
            continue
        # back from its first end until the vessel ends, then forward to gather it
        row, column = start, 0
        seen = {start}
        closed = False
        while (row, column) in onward:
            next_row, next_column = onward[(row, column)]
            if next_row in seen:
                closed = True
                break
            seen.add(next_row)
            row, column = next_row, 1 - next_column
        members = [row]
        column = 1 - column
        while (row, column) in onward and not closed:
            next_row, next_column = onward[(row, column)]
            if next_row in members:
                break
            members.append(next_row)
            row, column = next_row, 1 - next_column
        if closed:
            members = sorted(seen)
        of = np.array(members)
        of_strand[of] = len(rows)
        weight = np.maximum(strands.length[of], 1e-9)
        rows.append(
            (
                float(strands.length[of].sum()),
                len(of),
                closed,
                bool(strands.whole[of].all()),
                int(np.bincount(strands.bed[of], weights=weight, minlength=5).argmax()),
                float(np.average(strands.lumen_um[of], weights=weight)),
                float(np.average(strands.x[of], weights=weight)),
                float(np.average(strands.y[of], weights=weight)),
            )
        )
    columns = list(zip(*rows)) if rows else [()] * 8
    return _Through(
        length=np.array(columns[0], dtype=float),
        strands=np.array(columns[1], dtype=int),
        closed=np.array(columns[2], dtype=bool),
        whole=np.array(columns[3], dtype=bool),
        bed=np.array(columns[4], dtype=int),
        lumen_um=np.array(columns[5], dtype=float),
        x=np.array(columns[6], dtype=float),
        y=np.array(columns[7], dtype=float),
    )


def _in_one_block(count: int, tails: np.ndarray, heads: np.ndarray, edge: int) -> np.ndarray:
    """Of the edges of a graph, those that lie with a given edge on a closed way which
    passes no node twice: the edges of its two-connected part, the given edge among
    them. The graph has ``count`` nodes and no edge twice."""
    ends = np.concatenate([tails, heads])
    order = np.argsort(ends, kind="stable")
    neighbour = np.concatenate([heads, tails])[order].tolist()
    by = np.concatenate([np.arange(len(tails))] * 2)[order].tolist()
    first = np.concatenate([[0], np.cumsum(np.bincount(ends, minlength=count))]).tolist()
    # a search in depth from one end of the edge that begins along the edge: when it
    # comes back, the edges that it still holds are the part of the edge
    found = [-1] * count
    low = [0] * count
    root, child = int(tails[edge]), int(heads[edge])
    found[root], found[child], low[child] = 0, 1, 1
    counted = 2
    holding = [edge]
    way = [[child, edge, first[child]]]
    while way:
        node, via, k = way[-1]
        if k < first[node + 1]:
            way[-1][2] = k + 1
            other, over = neighbour[k], by[k]
            if over == via:
                continue
            if found[other] < 0:
                holding.append(over)
                found[other] = low[other] = counted
                counted += 1
                way.append([other, over, first[other]])
            elif found[other] < found[node]:
                holding.append(over)
                low[node] = min(low[node], found[other])
            continue
        way.pop()
        if way:
            parent = way[-1][0]
            low[parent] = min(low[parent], low[node])
            if low[node] >= found[parent]:
                while holding.pop() != via:
                    pass
    together = np.zeros(len(tails), dtype=bool)
    together[holding] = True
    return together


@dataclass(frozen=True)
class _Crossings:
    """The pairs of pieces without a node in common whose centrelines cross on the
    projection: the two pieces, the place, and the distance between the two walls along
    depth there (mm; negative where one lumen runs through the other)."""

    first: np.ndarray
    second: np.ndarray
    x: np.ndarray
    y: np.ndarray
    gap: np.ndarray


def _crossings(net: Network, with_margin: bool = False) -> _Crossings:
    """Every pair of pieces without a node in common that cross on the projection in
    the field, or in field and margin."""
    cx, cy = _measured(net).centre
    half = net.side / 2 + (net.margin if with_margin else 0.0)
    reach = half + (0.0 if with_margin else 0.05)
    near = (np.abs(net.middle[:, 0] - cx) <= reach) & (np.abs(net.middle[:, 1] - cy) <= reach)
    index = np.flatnonzero(near & (net.length > 1e-7))
    # parts of at most 12 um, so that two parts which cross have their middles within
    # that distance of one another
    count = np.maximum(1, np.ceil(net.length[index] / _CROSSING_PART).astype(int))
    owner = np.repeat(index, count)
    number = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
    begins, ends = number / np.repeat(count, count), (number + 1) / np.repeat(count, count)
    start = np.column_stack(
        [net.x[net.a[owner]], net.y[net.a[owner]], net.depth[net.a[owner]]]
    )
    step = (
        np.column_stack([net.x[net.b[owner]], net.y[net.b[owner]], net.depth[net.b[owner]]])
        - start
    )
    p0, p1 = start + begins[:, None] * step, start + ends[:, None] * step
    nothing = np.zeros(0)
    none = _Crossings(nothing.astype(int), nothing.astype(int), nothing, nothing, nothing)
    if len(owner) < 2:
        return none
    middle = (p0[:, :2] + p1[:, :2]) / 2
    pairs = cKDTree(middle).query_pairs(_CROSSING_PART * 1.0001, output_type="ndarray")
    i, j = pairs[:, 0], pairs[:, 1]
    one, other = owner[i], owner[j]
    apart = (
        (net.a[one] != net.a[other])
        & (net.a[one] != net.b[other])
        & (net.b[one] != net.a[other])
        & (net.b[one] != net.b[other])
        & (one != other)
    )
    i, j, one, other = i[apart], j[apart], one[apart], other[apart]
    rx, ry = p1[i, 0] - p0[i, 0], p1[i, 1] - p0[i, 1]
    sx, sy = p1[j, 0] - p0[j, 0], p1[j, 1] - p0[j, 1]
    across = rx * sy - ry * sx
    qx, qy = p0[j, 0] - p0[i, 0], p0[j, 1] - p0[i, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (qx * sy - qy * sx) / across
        u = (qx * ry - qy * rx) / across
        hit = (across != 0) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)
    i, j, one, other, t, u = i[hit], j[hit], one[hit], other[hit], t[hit], u[hit]
    x, y = p0[i, 0] + t * rx[hit], p0[i, 1] + t * ry[hit]
    depth_one = p0[i, 2] + t * (p1[i, 2] - p0[i, 2])
    depth_other = p0[j, 2] + u * (p1[j, 2] - p0[j, 2])
    inside = (np.abs(x - cx) <= half) & (np.abs(y - cy) <= half)
    gap = np.abs(depth_one - depth_other) - net.radius[one] - net.radius[other]
    return _Crossings(one[inside], other[inside], x[inside], y[inside], gap[inside])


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
    of them with the roles of capillaries; ``stems`` and ``kept_segments`` are the
    drawn pieces of the two roles, which carry the label of the superficial bed;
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
            "vessels": length[here & (role > STEM)].sum() / area,
            "capillaries": length[here & (role >= FIRST_CAPILLARY_ROLE)].sum() / area,
            "stems": length[here & (role == STEM)].sum() / area,
            "kept_segments": length[here & (role == KEPT)].sum() / area,
            "in_space": parts.length_in_space[inside][here & (role > STEM)].sum() / area,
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
            "vessels": length[here & (role > STEM)].sum() / area,
            "capillaries": length[here & (role >= FIRST_CAPILLARY_ROLE)].sum() / area,
            "drawn_vessels": length[here & (role <= STEM)].sum() / area,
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
    in_the_window = _with_a_part_in(net, pieces, centre, side)
    picture = _picture(
        net, in_the_window, _window(centre, side), _LOOP_PIXEL, lumens=wall_to_wall
    )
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
def whole_loops(
    net: Network,
    pieces: np.ndarray,
    centre: tuple[float, float] = (2.0, 0.0),
    side: float = 1.0,
    wall_to_wall: bool = False,
    beyond: float = _BEYOND,
) -> dict[str, float]:
    """The loops of a square window, each whole: those that the chosen pieces enclose
    on a picture which reaches ``beyond`` mm past the window on every side, so that no
    loop of the window is cut by its border.

    A loop is a region that the pieces enclose and that does not touch the border of
    the picture. It is a loop of the window when its centre, the mean place of its
    pixels, lies in the window. Areas are taken between the centrelines or,
    ``wall_to_wall``, as what the lumens leave free. ``loops`` are those of 100 um^2
    and more, with ``mean_um2`` and ``median_um2``. ``slivers`` are the smaller ones,
    which a mesh of capillaries does not have: two vessels in one place, or a vessel
    that passes over another and closes a gap with it on the projection;
    ``slivers_per_mm2`` is their number per area of the window. ``share_enclosed`` is
    the share of the window that lies in enclosed regions of any size.

    :func:`loops` draws the window alone and loses the loops at its border, which its
    closedness makes up for; here nothing is made up for. All chosen pieces are drawn
    that reach the picture. The window with ``beyond`` about it has to lie in field
    and margin, and the choice has to be one truth value for every piece.
    """
    pieces = _chosen(net, pieces)
    x0, x1, y0, y1 = _window(centre, side)
    box = (x0 - beyond, x1 + beyond, y0 - beyond, y1 + beyond)
    place = (
        f"window of {side:g} mm at ({centre[0]:g}, {centre[1]:g}) with {beyond:g} mm about it"
    )
    _require_held(net, box, place, with_margin=True)
    picture = _picture(net, pieces, box, _LOOP_PIXEL, lumens=wall_to_wall)
    labels, count = ndimage.label(~picture)
    measured = {
        "loops": 0.0,
        "slivers": 0.0,
        "slivers_per_mm2": 0.0,
        "mean_um2": float("nan"),
        "median_um2": float("nan"),
        "share_enclosed": 0.0,
    }
    if count == 0:
        return measured
    at_the_border = np.unique(
        np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])
    )
    closed = np.ones(count + 1, dtype=bool)
    closed[at_the_border] = False
    closed[0] = False
    if not wall_to_wall:
        _, nearest = ndimage.distance_transform_edt(picture, return_indices=True)
        labels = labels[nearest[0], nearest[1]]
    rows, columns = labels.shape
    of_pixel = labels.ravel()
    pixels = np.bincount(of_pixel, minlength=count + 1).astype(float)
    row = np.bincount(
        of_pixel, weights=np.repeat(np.arange(rows), columns), minlength=count + 1
    )
    column = np.bincount(
        of_pixel, weights=np.tile(np.arange(columns), rows), minlength=count + 1
    )
    known = np.maximum(pixels, 1.0)
    at_x = box[0] + (column / known + 0.5) * _LOOP_PIXEL
    at_y = box[2] + (row / known + 0.5) * _LOOP_PIXEL
    of_the_window = closed & (at_x >= x0) & (at_x < x1) & (at_y >= y0) & (at_y < y1)
    um2 = pixels * (1000.0 * _LOOP_PIXEL) ** 2
    counted = um2[of_the_window & (um2 >= _LEAST_LOOP)]
    slivers = int((of_the_window & (um2 < _LEAST_LOOP)).sum())
    first_column, last_column = (
        int(round((edge - box[0]) / _LOOP_PIXEL)) for edge in (x0, x1)
    )
    first_row, last_row = (int(round((edge - box[2]) / _LOOP_PIXEL)) for edge in (y0, y1))
    in_the_window = labels[first_row:last_row, first_column:last_column]
    measured["loops"] = float(len(counted))
    measured["slivers"] = float(slivers)
    measured["slivers_per_mm2"] = slivers / (side * side)
    if len(counted):
        measured["mean_um2"] = float(counted.mean())
        measured["median_um2"] = float(np.median(counted))
    measured["share_enclosed"] = float(closed[in_the_window].mean())
    return measured


@_of_a_network
def bed_whole_loops(
    net: Network,
    bed: int,
    centre: tuple[float, float] = (2.0, 0.0),
    side: float = 1.0,
    beyond: float = _BEYOND,
) -> dict[str, dict[str, float]]:
    """The whole loops of the vessels of one bed label in a square window
    (:func:`whole_loops`): ``wall_to_wall`` and ``between_centrelines``. The vessels
    are all the pieces with the label, so the drawn vessels close loops of the
    superficial bed, and slivers with the capillaries that pass under them."""
    of_the_bed = net.bed == _bed_label(bed)
    return {
        "wall_to_wall": whole_loops(net, of_the_bed, centre, side, True, beyond),
        "between_centrelines": whole_loops(net, of_the_bed, centre, side, False, beyond),
    }


@_of_a_network
def loops_by_level(
    net: Network,
    bed: int = interchange.INTERMEDIATE,
    centre: tuple[float, float] = (2.0, 0.0),
    side: float = 1.0,
    beyond: float = _BEYOND,
) -> dict[str, float]:
    """How closed a bed is level by level, in a square window.

    A bed whose vessels lie on two levels closes loops on the projection with vessels
    that pass over each other without joining. The made vessels with the label of the
    bed are therefore split by depth: a piece lies above or below the middle of the
    bed at its place, the mean depth by length of the pieces of the bed within 150 um
    of it, and a piece steeper than 30 degrees, which joins the levels, belongs to
    neither. Given is the share of the window inside enclosed regions
    (:func:`whole_loops`, between centrelines) for all pieces of the bed together
    (``together``), for those above the middle alone (``upper``) and for those below
    alone (``lower``); and the share of the length of the bed in the window that lies
    within 3 um of the middle (``near_the_middle``): where that is large the bed is
    one sheet, and the split cuts it in two at random. The window with ``beyond`` mm
    about it has to lie in field and margin.
    """
    of_the_bed = net.made & (net.bed == _bed_label(bed))
    of_the_bed &= _near(net, centre, side + 2.0 * (beyond + 0.2))
    index = np.flatnonzero(of_the_bed)
    depth = (net.depth[net.a[index]] + net.depth[net.b[index]]) / 2
    weight = net.length_in_space[index]
    place = net.middle[index]
    total, summed = weight.copy(), weight * depth
    if len(index) > 1:
        pairs = cKDTree(place).query_pairs(0.15, output_type="ndarray")
        for one, other in ((pairs[:, 0], pairs[:, 1]), (pairs[:, 1], pairs[:, 0])):
            total += np.bincount(one, weights=weight[other], minlength=len(index))
            summed += np.bincount(one, weights=(weight * depth)[other], minlength=len(index))
    from_the_middle = 1000.0 * (depth - summed / np.maximum(total, 1e-300))
    step = np.abs(net.depth[net.a[index]] - net.depth[net.b[index]])
    steep = np.degrees(np.arctan2(step, np.maximum(net.length[index], 1e-9))) > 30.0
    levels = {}
    for name, members in (
        ("together", index),
        ("upper", index[(from_the_middle < 0) & ~steep]),
        ("lower", index[(from_the_middle >= 0) & ~steep]),
    ):
        chosen = np.zeros(net.piece_count, dtype=bool)
        chosen[members] = True
        levels[name] = whole_loops(net, chosen, centre, side, beyond=beyond)["share_enclosed"]
    inside = _in_square(place[:, 0], place[:, 1], centre, side)
    near = inside & (np.abs(from_the_middle) < 3.0)
    levels["near_the_middle"] = (
        float(weight[near].sum() / weight[inside].sum()) if inside.any() else float("nan")
    )
    return levels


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
    or more pieces meet. In a capillary bed three vessels meet at a junction; a
    fourth is found where a pathway meets its bed."""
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


@_of_a_network
def through_vessels(
    net: Network, ring: tuple[float, float] = (0.5, 1.4), straight: float = _STRAIGHT_ON
) -> pd.DataFrame:
    """The vessels that the eye follows as one capillary: vessels between junctions
    joined where they run straight on through a junction.

    The made vessels are read as a graph. At a junction off the drawn vessels, a node
    of the field at which three pieces or more meet, two branches run straight on into
    one another when their directions on the projection differ by ``straight`` degrees
    or more; the direction of a branch is taken from the junction to the point 15 um
    along it, and where a junction has several such pairs they are taken from the
    widest angle down, no branch twice. A side branch that meets a vessel so does not
    end it.

    One row per bed label 0 to 3 for the through vessels that are capillaries by
    lumen (their mean lumen is under 10 um), whose parts all have a junction at both
    ends, that do not close on themselves and whose middle lies in a ring about the
    fovea, the parafovea by default: their number (``vessels``), their length in space
    (``length_um``, the mean), the length of the vessel on which a random place of the
    bed lies (``length_um_by_length``, the mean by length) and the mean number of
    vessels between junctions in one (``parts``). A through vessel has the bed label of
    most of its length. A ring that does not lie in the field is refused.
    """
    place = f"ring from {ring[0]:g} to {ring[1]:g} mm about the fovea"
    _require_circle(net, ring[1], place, with_margin=False)
    strands = _strands(net, net.made)
    at = _incidence(net)
    off_drawn = (net.degree() >= 3) & ~net.touched(net.drawn)
    here = np.flatnonzero(off_drawn & net.in_field(net.x, net.y))
    partner = _straight_on(net, at, strands.stops, here, _BRANCH_REACH, straight)
    through = _through(net, strands, partner, at)
    from_centre = np.hypot(through.x, through.y)
    counted = through.whole & ~through.closed & (through.lumen_um < _CAPILLARY_UNDER_UM)
    counted &= (from_centre >= ring[0]) & (from_centre < ring[1])
    rows = {}
    for label in interchange.BEDS:
        of_bed = counted & (through.bed == label)
        length = 1000.0 * through.length[of_bed]
        some = bool(of_bed.any())
        rows[label] = {
            "vessels": float(of_bed.sum()),
            "length_um": float(length.mean()) if some else float("nan"),
            "length_um_by_length": (
                float(np.average(length, weights=length)) if some else float("nan")
            ),
            "parts": float(through.strands[of_bed].mean()) if some else float("nan"),
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")


# ----------------------------------------------------------------------------
# the avascular zone and the beds about it
# ----------------------------------------------------------------------------
def _holds_the_fovea(net: Network) -> bool:
    """Whether the field of a network holds the foveal centre with the 0.1 mm about it
    in which the centre of a zone is looked for."""
    return _measured(net).holds((-0.1, 0.1, -0.1, 0.1), with_margin=False)


def _zone_region(
    net: Network, pieces: np.ndarray, gap: float = 0.0
) -> tuple[np.ndarray | None, str]:
    """The region free of the chosen pieces that holds the foveal centre, on a picture
    of 2 mm with pixels of 1 um about the fovea, or None with the reason: the centre is
    covered, or the region runs out of the picture because the vessels round it leave
    an opening. With ``gap`` openings narrower than that many mm are closed first. A
    network whose field does not hold the fovea is refused."""
    _require_held(net, (-0.1, 0.1, -0.1, 0.1), "fovea, with 0.1 mm about it,", False)
    box = (-_ZONE_HALF, _ZONE_HALF, -_ZONE_HALF, _ZONE_HALF)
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
        x0, x1, y0, y1 = net.held()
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
    _require_held(net, (x0, x1, y0, y1), place, with_margin=True)


def _bed_weights(net: Network, parts: _Parts) -> dict[str, np.ndarray]:
    """The length of each part as capillary of each bed label and as drawn vessel."""
    role, bed = net.role[parts.piece], net.bed[parts.piece]
    capillary = role >= FIRST_CAPILLARY_ROLE
    weights = {
        f"bed_{label}": np.where(capillary & (bed == label), parts.length, 0.0)
        for label in interchange.BEDS
    }
    weights["drawn_vessels"] = np.where(role <= STEM, parts.length, 0.0)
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
    drawn = net.role[parts.piece] <= STEM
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


def _way_about_the_fovea(net: Network, pieces: np.ndarray) -> np.ndarray:
    """Of the chosen pieces, those on a closed way that winds once about the foveal
    centre: the innermost such way, found by walking along the pieces that border the
    region about the centre. All False where the pieces hold no such way."""
    on_the_way = np.zeros(net.piece_count, dtype=bool)
    index = np.flatnonzero(pieces)
    if len(index) == 0:
        return on_the_way
    xa, ya, xb, yb = (
        net.x[net.a[index]],
        net.y[net.a[index]],
        net.x[net.b[index]],
        net.y[net.b[index]],
    )
    # the pieces that cross the half line from the centre towards +x, the nearest first
    crosses = (ya <= 0) != (yb <= 0)
    at = xa - ya * (xb - xa) / np.where(crosses, yb - ya, 1.0)
    first = np.flatnonzero(crosses & (at > 0))
    first = first[np.argsort(at[first], kind="stable")]
    around: dict[int, list[tuple[float, int, int]]] = {}
    for piece, a, b in zip(index.tolist(), net.a[index].tolist(), net.b[index].tolist()):
        for node, other in ((a, b), (b, a)):
            towards = float(
                np.arctan2(net.y[other] - net.y[node], net.x[other] - net.x[node])
            )
            around.setdefault(node, []).append((towards, other, piece))
    for branches in around.values():
        branches.sort()
    tried: set[int] = set()
    for k in first.tolist():
        piece = int(index[k])
        if piece in tried:
            continue
        # upward across the half line, the centre on the left; at every node the way
        # goes on along the next piece clockwise, so that it keeps to one region
        node, onward = (
            (int(net.a[piece]), int(net.b[piece]))
            if yb[k] > ya[k]
            else (int(net.b[piece]), int(net.a[piece]))
        )
        begun = (node, onward, piece)
        walked: list[int] = []
        turned = 0.0
        here = begun
        for _ in range(2 * len(index) + 2):
            node, onward, piece = here
            walked.append(piece)
            turned += float(
                np.arctan2(
                    net.x[node] * net.y[onward] - net.y[node] * net.x[onward],
                    net.x[node] * net.x[onward] + net.y[node] * net.y[onward],
                )
            )
            branches = around[onward]
            came = next(n for n, branch in enumerate(branches) if branch[2] == piece)
            _, further, along = branches[came - 1]
            here = (onward, further, along)
            if here == begun:
                break
        tried.update(walked)
        if round(turned / (2.0 * np.pi)) == 1:
            times = np.bincount(walked, minlength=net.piece_count)
            on_the_way[times == 1] = True
            break
    return on_the_way


@_of_a_network
def terminal_ring(net: Network) -> dict[str, Any]:
    """The terminal ring of capillaries about the fovea: the pieces of that role.

    ``closed`` says whether they are one closed chain and nothing else: every node of
    the ring has two of its pieces, and the ring is in one part. ``parts`` is the
    number of connected parts, ``open_ends`` the number of nodes with one piece of the
    ring and ``branches`` that of nodes with three or more. ``length_mm`` is its
    length and ``inner_retina_um`` the thickness of the inner retina where it lies,
    the mean along it, by the layer file (NaN without one).

    The role of the ring is also carried by capillaries that are no part of the chain
    which was laid about the zone. ``chain_closed`` therefore says whether the pieces
    of the role hold a closed way of such pieces that winds once about the foveal
    centre, the innermost one if they hold several, and ``off_chain`` is the number of
    pieces of the role that are not on it: a ring that is not ``closed`` because
    such capillaries hang on it or lie beside it still has a closed chain.
    """
    ring = net.role == RING
    index = np.flatnonzero(ring)
    if len(index) == 0:
        return {
            "pieces": 0,
            "closed": False,
            "parts": 0,
            "open_ends": 0,
            "branches": 0,
            "chain_closed": False,
            "off_chain": 0,
        }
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
    chain = _way_about_the_fovea(net, ring)
    return {
        "pieces": len(index),
        "closed": parts == 1 and open_ends == 0 and branches == 0,
        "parts": parts,
        "open_ends": open_ends,
        "branches": branches,
        "chain_closed": bool(chain.any()),
        "off_chain": int((ring & ~chain).sum()),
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
    box = (min(0.0, far_x), max(0.0, far_x), min(0.0, far_y), max(0.0, far_y))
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


# The thickness of the retina in which the capillaries of each bed belong, by the
# surfaces of the layer file: the surface from which the limit is counted, the two
# surfaces whose distance it is counted in, and the share of that distance.
_BED_THICKNESS: dict[int, tuple[tuple[str, str, str, float], tuple[str, str, str, float]]] = {
    interchange.SUPERFICIAL: (
        ("z_nfl_gcl", "z_nfl_gcl", "z_gcl_ipl", 0.0),
        ("z_gcl_ipl", "z_nfl_gcl", "z_gcl_ipl", 0.0),
    ),
    interchange.INTERMEDIATE: (
        ("z_gcl_ipl", "z_gcl_ipl", "z_ipl_inl", 0.6),
        ("z_ipl_inl", "z_ipl_inl", "z_inl_opl", 0.45),
    ),
    interchange.DEEP: (
        ("z_ipl_inl", "z_ipl_inl", "z_inl_opl", 0.45),
        ("z_opl_onl", "z_ipl_inl", "z_inl_opl", 0.0),
    ),
}


@_of_a_network
def within_its_thickness(
    net: Network, bed: int = interchange.INTERMEDIATE, beyond: float = 1.5
) -> dict[str, float]:
    """Whether the capillaries of a bed keep to the thickness of the retina in which
    the bed belongs, by the layer file, ``beyond`` mm and more from the foveal centre,
    where the foveal slope no longer acts.

    The intermediate bed belongs between six tenths of the way down the inner
    plexiform layer and 45 hundredths of the way down the inner nuclear layer; the
    deep bed from there to the border of the outer plexiform and the outer nuclear
    layer; the superficial bed in the ganglion cell layer. Given, over the capillaries
    by lumen with the label of the bed, by default the intermediate one, in the field:
    their length in space there (``length_mm``), the mean thickness that they are
    allowed (``thickness_um``), the share of the length whose centre lies outside it
    (``centre_outside``) and the share whose lumen, the centre with the radius to
    either side, reaches outside (``lumen_outside``), and how far the lumen that
    reaches farthest does, above and below (``farthest_above_um``,
    ``farthest_below_um``). The shares are NaN where the field holds nothing of the bed
    so far out. Capillaries are cut into parts of 4 um.
    """
    bed = _bed_label(bed)
    if bed not in _BED_THICKNESS:
        raise ValueError(
            "A thickness is given for the superficial (1), the intermediate (2) and the "
            f"deep bed (3); got {bed!r}."
        )
    parts = _parts(net, net.capillary_by_lumen & (net.bed == bed), step=0.004)
    there = net.in_field(parts.x, parts.y) & (np.hypot(parts.x, parts.y) >= beyond)
    x, y, depth = parts.x[there], parts.y[there], parts.depth[there]
    radius, weight = net.radius[parts.piece[there]], parts.length_in_space[there]
    names = {name for limit in _BED_THICKNESS[bed] for name in limit[:3]}
    surface = {name: _surface(net, name)(x, y) for name in sorted(names)}
    upper, lower = (
        surface[start] + share * (surface[bottom] - surface[top])
        for start, top, bottom, share in _BED_THICKNESS[bed]
    )
    total = float(weight.sum())
    measured = {"length_mm": total}
    names_of = ("thickness_um", "centre_outside", "lumen_outside")
    if total <= 0:
        return measured | dict.fromkeys(
            (*names_of, "farthest_above_um", "farthest_below_um"), float("nan")
        )
    centre_out = (depth < upper) | (depth > lower)
    lumen_out = (depth - radius < upper) | (depth + radius > lower)
    above = np.maximum(upper - (depth - radius), 0.0)
    below = np.maximum((depth + radius) - lower, 0.0)
    return measured | {
        "thickness_um": float(1000.0 * np.average(lower - upper, weights=weight)),
        "centre_outside": float(weight[centre_out].sum() / total),
        "lumen_outside": float(weight[lumen_out].sum() / total),
        "farthest_above_um": float(1000.0 * above.max()),
        "farthest_below_um": float(1000.0 * below.max()),
    }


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
    """The pieces that end at a node of a vessel on which they hang, one entry per
    such end: the piece, the node, the kinds of vessel at the node (1 artery, 2 vein,
    3 both) and the flow that leaves that vessel through the piece (mm^3/s; negative
    where blood enters the vessel, NaN where it is not solved)."""

    piece: np.ndarray
    node: np.ndarray
    kind: np.ndarray
    leaving: np.ndarray


def _kinds_at(net: Network, vessels: np.ndarray) -> np.ndarray:
    """Per node: 0 where none of the chosen vessels ends, 1 on an artery among them,
    2 on a vein, 3 on both."""
    kinds = np.zeros(net.node_count, dtype=int)
    for kind, bit in ((ARTERY, 1), (VEIN, 2)):
        kinds[net.touched(vessels & (net.kind == kind))] |= bit
    return kinds


def _drawn_kinds(net: Network) -> np.ndarray:
    """Per node: 0 off the drawn vessels, 1 on an artery, 2 on a vein, 3 on both."""
    return _kinds_at(net, net.drawn)


def _hanging_on(net: Network, hanging: np.ndarray, vessels: np.ndarray) -> _Connections:
    """Every end of a piece of ``hanging`` on a node of one of ``vessels``."""
    kinds = _kinds_at(net, vessels)
    index = np.flatnonzero(hanging)
    at_a, at_b = kinds[net.a[index]] > 0, kinds[net.b[index]] > 0
    piece = np.concatenate([index[at_a], index[at_b]])
    node = np.concatenate([net.a[index[at_a]], net.b[index[at_b]]])
    leaving = np.concatenate([net.flow[index[at_a]], -net.flow[index[at_b]]])
    return _Connections(piece=piece, node=node, kind=kinds[node], leaving=leaving)


def _connections(net: Network) -> _Connections:
    """Every end of a made piece on a node of a drawn vessel."""
    return _hanging_on(net, net.made, net.drawn)


def _at_the_roots(net: Network) -> _Connections:
    """Every end of a piece of the solve of the beds, a piece of a stem or a made
    piece, on a node of a kept segment: where the beds take blood from a tree or give
    it back."""
    return _hanging_on(net, ~net.kept, net.kept)


# ----------------------------------------------------------------------------
# how the beds hang on the drawn vessels
# ----------------------------------------------------------------------------
@_of_a_network
def bare_tips(net: Network, reach: float = 0.0) -> dict[str, float]:
    """The terminals of the drawn vessels in the field and those of them that are bare.

    A terminal is a node at which one drawn piece arrives and none goes on: the end of
    a kept segment or the tip of a stem, which may lie inside a segment of the node
    table. It is bare when no piece that is not drawn stands on its node: nothing
    takes its blood, or brings it any. With a ``reach`` above 0 a terminal is bare only
    when no node of a drawn vessel on which a made vessel stands lies within that many
    mm of it on the projection. Counted for arteries and veins: ``tips``, ``bare`` and
    ``share_bare`` of each, under ``arterial`` and ``venous``, and of both together.

    A drawn piece runs from the side of its parent, so it arrives at its second node;
    that is a rule of the format, which this function does not check.
    """
    drawn = net.drawn
    tree_degree = net.degree(drawn)
    arriving = np.bincount(net.b[drawn], minlength=net.node_count)
    tip = (tree_degree == 1) & (arriving == 1) & net.in_field(net.x, net.y)
    root = (tree_degree > 0) & net.touched(net.made)
    if reach > 0:
        places = np.column_stack([net.x, net.y])
        if root.any():
            nearest, _ = cKDTree(places[root]).query(places[tip])
        else:
            nearest = np.full(int(tip.sum()), np.inf)
        bare = nearest > reach
    else:
        bare = ~root[tip]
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


def _twigs(net: Network, kind: int) -> tuple[np.ndarray, np.ndarray]:
    """The terminals of the drawn vessels of one kind in the field, and for every node
    the terminal on whose twig it lies (-1 for a node on none). A twig is the terminal
    and, upward from it, every node of the drawn vessel at which one piece arrives and
    one goes on, as far as the network holds them: the last stretch of a tree that
    does not fork."""
    drawn = net.drawn & (net.kind == kind)
    index = np.flatnonzero(drawn)
    arriving = np.bincount(net.b[index], minlength=net.node_count)
    leaving = np.bincount(net.a[index], minlength=net.node_count)
    upward = np.full(net.node_count, -1)
    upward[net.b[index]] = net.a[index]
    terminals = np.flatnonzero((arriving == 1) & (leaving == 0) & net.in_field(net.x, net.y))
    twig = np.full(net.node_count, -1)
    twig[terminals] = terminals
    here, of = terminals, terminals
    while len(here):
        above = upward[here]
        goes_on = (above >= 0) & (arriving[np.maximum(above, 0)] == 1)
        goes_on &= leaving[np.maximum(above, 0)] == 1
        here, of = above[goes_on], of[goes_on]
        twig[here] = of
    return terminals, twig


@_of_a_network
def first_beds(net: Network) -> dict[str, Any]:
    """The first bed that the blood of each arterial pathway meets.

    A pathway is a terminal of a drawn artery in the field with its twig: the node at
    which one drawn arterial piece arrives and none goes on, and upward from it every
    node of the artery at which one piece arrives and one goes on, as far as the
    network holds them. It counts as ``superficial`` when a made piece with the label
    of the superficial bed stands on its terminal or on a node of its twig; else as
    ``intermediate`` when the arterioles between beds that leave its terminal,
    followed through arterioles between beds, end on a node of the intermediate bed, a
    node on which a made piece with that label stands; else as ``deep`` when they end
    on a node of the deep bed; else its blood reaches a bed ``nowhere`` in the network.

    Given: ``pathways`` (how many), the number of each class under ``counts``, and the
    shares of the three classes among the pathways that reach a bed. No network has
    been measured with this definition before.
    """
    terminals, twig = _twigs(net, ARTERY)
    made = net.made

    def stands(bed: int) -> np.ndarray:
        """Whether a made piece with a bed label stands on each node."""
        return net.touched(made & (net.bed == bed))

    on_twig = np.flatnonzero((twig >= 0) & stands(interchange.SUPERFICIAL))
    superficial = np.zeros(net.node_count, dtype=bool)
    superficial[twig[on_twig]] = True
    # the arterioles between beds that hang together, and the beds on whose nodes each
    # such part stands
    between = np.flatnonzero(net.role == ARTERIOLE_BETWEEN_BEDS)
    joined = sparse.coo_matrix(
        (np.ones(len(between), np.int8), (net.a[between], net.b[between])),
        shape=(net.node_count, net.node_count),
    )
    part = csgraph.connected_components(joined, directed=False)[1]
    reached = net.touched(net.role == ARTERIOLE_BETWEEN_BEDS)
    ends_on = {}
    for bed in (interchange.INTERMEDIATE, interchange.DEEP):
        parts = np.zeros(net.node_count, dtype=bool)
        parts[part[reached & stands(bed)]] = True
        ends_on[bed] = reached[terminals] & parts[part[terminals]]
    first = np.where(
        superficial[terminals],
        interchange.SUPERFICIAL,
        np.where(
            ends_on[interchange.INTERMEDIATE],
            interchange.INTERMEDIATE,
            np.where(ends_on[interchange.DEEP], interchange.DEEP, -1),
        ),
    )
    counts = {
        "superficial": int((first == interchange.SUPERFICIAL).sum()),
        "intermediate": int((first == interchange.INTERMEDIATE).sum()),
        "deep": int((first == interchange.DEEP).sum()),
        "nowhere": int((first < 0).sum()),
    }
    reaching = len(terminals) - counts["nowhere"]
    return {
        "pathways": len(terminals),
        "counts": counts,
        **{
            name: counts[name] / reaching if reaching else float("nan")
            for name in ("superficial", "intermediate", "deep")
        },
    }


@dataclass(frozen=True)
class _CollectingVenules:
    """The collecting venules of the deep bed as lumens and labels show them, one entry
    each: the place of its foot and its lumen (um). ``feet`` are the nodes at which a
    vein between beds stands on the deep bed and ``of_foot`` the venule of each: feet
    that lie near one another are one venule, at their mean place."""

    x: np.ndarray
    y: np.ndarray
    lumen_um: np.ndarray
    feet: np.ndarray
    of_foot: np.ndarray


def _lumen_from(
    net: Network, at: _Incidence, allowed: np.ndarray, node: int, piece: int, reach: float
) -> float:
    """The lumen (um) of a vessel as it leaves a node, the mean by length in space over
    its pieces until they add up to ``reach`` mm: from the node along a piece and on
    through the allowed pieces, as long as the vessel does not fork among them."""
    length, weighted = 0.0, 0.0
    here, via = node, piece
    for _ in range(200):
        here = int(net.b[via] if net.a[via] == here else net.a[via])
        length += float(net.length_in_space[via])
        weighted += float(net.length_in_space[via] * net.diameter_um[via])
        if length >= reach:
            break
        onward = [int(p) for p in at.pieces(here) if p != via and allowed[p]]
        if len(onward) != 1:
            break
        via = onward[0]
    return weighted / length if length > 0 else float("nan")


def _collecting_venules(
    net: Network, at: _Incidence, least_lumen_um: float
) -> _CollectingVenules:
    """The collecting venules of the deep bed by lumen and label: the made veins
    between beds of ``least_lumen_um`` or more that stand on a node of the deep bed."""
    between = net.made & (net.bed == interchange.CONNECTING)
    rising = between & (net.kind == VEIN) & (net.diameter_um >= least_lumen_um)
    on_deep = net.touched(net.made & (net.bed == interchange.DEEP))
    feet, lumens = [], []
    for end in (net.a, net.b):
        for piece in np.flatnonzero(rising & on_deep[end]).tolist():
            feet.append(int(end[piece]))
            lumens.append(_lumen_from(net, at, between, feet[-1], piece, 0.030))
    foot, lumen = np.array(feet, dtype=int), np.array(lumens, dtype=float)
    group = _clusters(net.x[foot], net.y[foot], _ONE_PLACE)
    count = int(group.max()) + 1 if len(group) else 0
    members = np.maximum(np.bincount(group, minlength=count), 1)
    widest = np.zeros(count)
    np.maximum.at(widest, group, lumen)
    return _CollectingVenules(
        x=np.bincount(group, weights=net.x[foot], minlength=count) / members,
        y=np.bincount(group, weights=net.y[foot], minlength=count) / members,
        lumen_um=widest,
        feet=foot,
        of_foot=group,
    )


@_of_a_network
def collecting_venules(
    net: Network,
    ring: tuple[float, float] = (0.5, 1.4),
    least_lumen_um: float = _CAPILLARY_UNDER_UM,
) -> dict[str, float]:
    """The collecting venules of the deep bed, read by lumen and label.

    A collecting venule is a made vein with the label of a vessel between beds and a
    lumen of ``least_lumen_um`` or more that stands on a node of the deep bed, a node
    on which a made piece with the label of that bed stands: whatever role it was
    given. That node is its foot, and feet nearer to one another than 40 um on the
    projection are one venule, at their mean place, as are feet that a chain of such
    feet joins. Its lumen is that of the vessel between beds as it leaves the foot:
    the mean by length over the pieces of its first 30 um, as far as it does not
    fork; the largest of them where it has several feet.

    ``feet`` is the number of venules in the field and ``per_mm2`` their number per
    area of a ring about the fovea (by default 0.5 to 1.4 mm, the parafovea; NaN where
    the field does not hold the ring); ``lumen_um`` and ``lumen_sd_um`` are the mean
    and the standard deviation of the lumen over the venules of the field.
    ``by_role`` is the other reading: the number of nodes of the field at which a
    vessel with the role of a collecting venule of the deep bed meets a venule between
    beds, the foot of its ascent.
    """
    venules = _collecting_venules(net, _incidence(net), least_lumen_um)
    in_field = net.in_field(venules.x, venules.y)
    from_centre = np.hypot(venules.x, venules.y)
    in_ring = in_field & (from_centre >= ring[0]) & (from_centre < ring[1])
    lumen = venules.lumen_um[in_field]
    of_the_role = net.touched(net.role == COLLECTING_VENULE)
    of_the_role &= net.touched(net.role == VENULE_BETWEEN_BEDS)
    holds_the_ring = net.holds((-ring[1], ring[1], -ring[1], ring[1]), with_margin=False)
    return {
        "feet": float(in_field.sum()),
        "per_mm2": (
            float(in_ring.sum() / (np.pi * (ring[1] ** 2 - ring[0] ** 2)))
            if holds_the_ring
            else float("nan")
        ),
        "lumen_um": float(lumen.mean()) if len(lumen) else float("nan"),
        "lumen_sd_um": float(lumen.std()) if len(lumen) else float("nan"),
        "by_role": float((of_the_role & net.in_field(net.x, net.y)).sum()),
    }


@_of_a_network
def draining_places(
    net: Network, ring: tuple[float, float] = (0.5, 1.4), within: float = 0.06
) -> dict[str, float]:
    """Whether the venules that drain the deep bed drain the intermediate bed too, read
    by lumen and label.

    A draining place of the intermediate bed is a node of that bed, one on which a
    made piece with its label stands, on which a made vein between beds or a drawn
    vein stands as well; such nodes nearer to one another than 40 um on the projection
    are one place, at their mean place. Given for a ring about the fovea, the
    parafovea by default: the number of draining places in it (``places``), their
    number per area (``per_mm2``) and per collecting venule of the deep bed in the
    ring (``per_collecting_venule``; :func:`collecting_venules`), and the share of
    those collecting venules that have a draining place of the intermediate bed,
    anywhere in the network, within ``within`` mm of their foot on the projection
    (``venules_with_one``). A ring that does not lie in the field is refused.
    """
    place = f"ring from {ring[0]:g} to {ring[1]:g} mm about the fovea"
    _require_circle(net, ring[1], place, with_margin=False)
    venules = _collecting_venules(net, _incidence(net), _CAPILLARY_UNDER_UM)
    on_bed = net.touched(net.made & (net.bed == interchange.INTERMEDIATE))
    vein_between = net.made & (net.bed == interchange.CONNECTING) & (net.kind == VEIN)
    draining = on_bed & (
        net.touched(vein_between) | net.touched(net.drawn & (net.kind == VEIN))
    )
    nodes = np.flatnonzero(draining)
    group = _clusters(net.x[nodes], net.y[nodes], _ONE_PLACE)
    count = int(group.max()) + 1 if len(group) else 0
    members = np.maximum(np.bincount(group, minlength=count), 1)
    x = np.bincount(group, weights=net.x[nodes], minlength=count) / members
    y = np.bincount(group, weights=net.y[nodes], minlength=count) / members

    def in_the_ring(at_x: np.ndarray, at_y: np.ndarray) -> np.ndarray:
        """Whether places lie in the ring."""
        from_centre = np.hypot(at_x, at_y)
        return (from_centre >= ring[0]) & (from_centre < ring[1])

    places = int(in_the_ring(x, y).sum())
    of_ring = in_the_ring(venules.x, venules.y) & net.in_field(venules.x, venules.y)
    with_one = float("nan")
    if of_ring.any() and count:
        nearest, _ = cKDTree(np.column_stack([x, y])).query(
            np.column_stack([venules.x[of_ring], venules.y[of_ring]])
        )
        with_one = float((nearest < within).mean())
    elif of_ring.any():
        with_one = 0.0
    return {
        "places": float(places),
        "per_mm2": places / (np.pi * (ring[1] ** 2 - ring[0] ** 2)),
        "per_collecting_venule": (
            float(places / of_ring.sum()) if of_ring.any() else float("nan")
        ),
        "venules_with_one": with_one,
    }


# What can stand at the far end of a vessel between beds that brings blood to the deep
# bed, in the order in which it is asked for.
_INLET_ENDS = (
    "the deep bed",
    "a drawn artery",
    "a drawn vein",
    "the intermediate bed",
    "the superficial bed",
    "an arteriole between beds",
    "a venule between beds",
    "a capillary between beds",
    "nowhere",
)


@_of_a_network
def deep_bed_inflow(net: Network, ring: tuple[float, float] = (0.5, 1.4)) -> dict[str, Any]:
    """What feeds the deep bed, read by lumen and label.

    An inlet of the deep bed is a made piece with the label of a vessel between beds
    that stands on a node of the deep bed and is no collecting venule: no vein of 10
    um or more. It is followed from that node through the vessels between beds for as
    long as nothing else stands on its way, and sorted by what stands at its other
    end: the deep bed again, a drawn artery, a drawn vein, the intermediate bed, the
    superficial bed (a node on which a made piece with that label stands), or a
    further vessel between beds that is an arteriole, a venule or a capillary by its
    kind; an inlet that ends at none of these, because the edge of the network cut it
    or it ends blind, comes from nowhere.

    ``inlets`` has one row for each of these with the number of inlets whose node of
    the deep bed lies in a ring about the fovea, the parafovea by default
    (``inlets``), and that number per area of the ring (``per_mm2``); ``per_mm2`` is
    that of all of them, and ``not_from_the_intermediate_bed`` the share of the inlets
    of the ring that do not come from the intermediate bed. A ring that does not lie
    in the field is refused.

    Where the network is solved, the blood is followed as well, in the field:
    ``inflow`` is what the solved vessels between beds bring to the deep bed (mm^3/s),
    through each piece whose middle lies in the field and of which one end stands on
    the deep bed, and ``through`` the shares of it that vessels of the kinds artery,
    capillary and vein bring (``arterioles``, ``capillaries``, ``venules``). Both are
    NaN for a network without a solved vessel between beds on the deep bed. Blood that
    a drawn artery gives the deep bed at a node of its own is not counted.
    """
    place = f"ring from {ring[0]:g} to {ring[1]:g} mm about the fovea"
    _require_circle(net, ring[1], place, with_margin=False)
    at = _incidence(net)
    made = net.made
    between = made & (net.bed == interchange.CONNECTING)
    rising = between & (net.kind == VEIN) & (net.diameter_um >= _CAPILLARY_UNDER_UM)
    on = {bed: net.touched(made & (net.bed == bed)) for bed in interchange.BEDS}
    on_deep = on[interchange.DEEP]
    drawn_kinds = _drawn_kinds(net)
    from_centre = np.hypot(net.x, net.y)
    in_ring = (from_centre >= ring[0]) & (from_centre < ring[1])
    counted = dict.fromkeys(_INLET_ENDS, 0)
    for end in (net.a, net.b):
        for piece in np.flatnonzero(between & on_deep[end] & ~rising).tolist():
            node = int(end[piece])
            if not in_ring[node]:
                continue
            here, via = node, piece
            onward: list[int] = []
            for _ in range(400):
                here = int(net.b[via] if net.a[via] == here else net.a[via])
                onward = [int(p) for p in at.pieces(here) if p != via]
                if len(onward) != 1 or not between[onward[0]]:
                    break
                via = onward[0]
            kinds = {int(net.kind[p]) for p in onward if between[p]}
            if on_deep[here] and here != node:
                found = "the deep bed"
            elif drawn_kinds[here] & 1:
                found = "a drawn artery"
            elif drawn_kinds[here] & 2:
                found = "a drawn vein"
            elif on[interchange.INTERMEDIATE][here]:
                found = "the intermediate bed"
            elif on[interchange.SUPERFICIAL][here]:
                found = "the superficial bed"
            elif ARTERY in kinds:
                found = "an arteriole between beds"
            elif VEIN in kinds:
                found = "a venule between beds"
            elif kinds:
                found = "a capillary between beds"
            else:
                found = "nowhere"
            counted[found] += 1
    area = np.pi * (ring[1] ** 2 - ring[0] ** 2)
    inlets = pd.DataFrame(
        {
            "inlets": [float(counted[name]) for name in _INLET_ENDS],
            "per_mm2": [counted[name] / area for name in _INLET_ENDS],
        },
        index=pd.Index(_INLET_ENDS, name="from"),
    )
    total = sum(counted.values())
    elsewhere = total - counted["the intermediate bed"]
    # the blood: into the deep bed through every solved vessel between beds of the field
    # with one end on it
    solved = between & np.isfinite(net.flow) & net.pieces_in_field
    into = np.where(
        solved & on_deep[net.b] & ~on_deep[net.a],
        net.flow,
        np.where(solved & on_deep[net.a] & ~on_deep[net.b], -net.flow, 0.0),
    )
    brought = np.maximum(into, 0.0)
    inflow = float(brought.sum())
    by_kind = {"arterioles": ARTERY, "capillaries": interchange.CAPILLARY, "venules": VEIN}
    return {
        "inlets": inlets,
        "per_mm2": total / area,
        "not_from_the_intermediate_bed": elsewhere / total if total else float("nan"),
        "inflow": inflow if inflow > 0 else float("nan"),
        "through": {
            name: (
                float(brought[net.kind == kind].sum() / inflow)
                if inflow > 0
                else float("nan")
            )
            for name, kind in by_kind.items()
        },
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
# which way the capillaries run
# ----------------------------------------------------------------------------
def _mean_cos2(cos2: np.ndarray, length: np.ndarray, chosen: np.ndarray) -> dict[str, float]:
    """The length of the chosen pieces (mm) and the mean by length of their cos^2."""
    total = float(length[chosen].sum())
    if total <= 0:
        return {"length_mm": 0.0, "cos2": float("nan")}
    return {
        "length_mm": total,
        "cos2": float(np.average(cos2[chosen], weights=length[chosen])),
    }


def _cos2_to(
    index: np.ndarray, net: Network, to_x: np.ndarray, to_y: np.ndarray
) -> np.ndarray:
    """cos^2 of the angle on the projection between pieces and a direction given for
    each: 1 along it, 0 across it. NaN for a piece or a direction without length."""
    dx = net.x[net.b[index]] - net.x[net.a[index]]
    dy = net.y[net.b[index]] - net.y[net.a[index]]
    squared = (dx * dx + dy * dy) * (to_x * to_x + to_y * to_y)
    return np.where(
        squared > 0, (dx * to_x + dy * to_y) ** 2 / np.maximum(squared, 1e-300), np.nan
    )


def _capillaries_by_lumen(net: Network, bed: int | None = None) -> np.ndarray:
    """The capillaries by lumen that have a direction on the projection and their
    middle in the field, of one bed label or of all: their rows in the segment table."""
    chosen = net.capillary_by_lumen & net.pieces_in_field & (net.length > 1e-7)
    if bed is not None:
        chosen &= net.bed == bed
    return np.flatnonzero(chosen)


@_of_a_network
def direction_to_the_radius(
    net: Network,
    bands_um: Sequence[tuple[float, float]] = ((30.0, 300.0),),
    bed: int = interchange.SUPERFICIAL,
    from_the_zone: bool = False,
) -> pd.DataFrame:
    """Whether the capillaries of a bed run towards the fovea or round it, in bands of
    distance from the outline of the avascular zone.

    The measure is cos^2 of the angle on the projection between a capillary piece and
    the radius through its middle, the mean by length: 1 where capillaries run along
    the radius, as spokes, 0 where they run round the fovea, as a second ring, and 0.5
    without order. The capillaries are those by lumen with the label of the bed and
    their middle in the field. The radius is that from the foveal centre or, with
    ``from_the_zone``, that from the middle of the avascular zone, the mean place of
    its picture. One row per band, named like ``30-300``, with the length of the
    capillaries in it (``length_mm``) and ``cos2`` (NaN where there are none): a piece
    lies in the band when its middle lies more than the first number and at most the
    second, in um, outside the zone of all vessels. A band of which a part lies
    outside field and margin is refused, as one of :func:`lengths_about_the_zone` is.
    """
    index = _capillaries_by_lumen(net, _bed_label(bed))
    region = _zone_of_all_vessels(net)
    outside = ndimage.distance_transform_edt(~region) * _ZONE_PIXEL * 1000.0
    x, y = net.middle[index, 0], net.middle[index, 1]
    size = region.shape[0]
    column = np.floor((x + _ZONE_HALF) / _ZONE_PIXEL).astype(int)
    row = np.floor((y + _ZONE_HALF) / _ZONE_PIXEL).astype(int)
    on_picture = (column >= 0) & (column < size) & (row >= 0) & (row < size)
    from_outline = np.full(len(index), np.inf)
    from_outline[on_picture] = outside[row[on_picture], column[on_picture]]
    about = (0.0, 0.0)
    if from_the_zone:
        rows_of_zone, columns_of_zone = np.nonzero(region)
        about = (
            float(-_ZONE_HALF + (columns_of_zone.mean() + 0.5) * _ZONE_PIXEL),
            float(-_ZONE_HALF + (rows_of_zone.mean() + 0.5) * _ZONE_PIXEL),
        )
    cos2 = _cos2_to(index, net, x - about[0], y - about[1])
    known = np.isfinite(cos2)
    rows = {}
    for lo, hi in bands_um:
        _require_band(net, (outside > lo) & (outside <= hi), lo, hi)
        chosen = known & (from_outline > lo) & (from_outline <= hi)
        rows[f"{lo:g}-{hi:g}"] = _mean_cos2(cos2, net.length[index], chosen)
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("band_um")


@_of_a_network
def direction_to_the_way(
    net: Network, within: float = 0.3, least_lumen_um: float = 0.0
) -> pd.DataFrame:
    """Whether the capillaries run from the arteries to the veins.

    For a capillary piece the way is the straight line from the point of a drawn
    artery that lies nearest to its middle to the nearest point of a drawn vein, both
    on the projection. A piece lies between such a pair when both points are nearer
    than ``within`` mm and its middle, set on that line, falls between them. Given for
    each of the beds 1 to 3: the length of the capillaries that lie between such a
    pair (``length_mm``), their share of the capillaries of the bed
    (``share_between``), and the mean by length of cos^2 of the angle between the piece
    and the way (``cos2``): 1 where capillaries run straight from artery to vein, 0.5
    without order.

    The capillaries are those by lumen with their middle in the field; the drawn
    vessels are those with a lumen of ``least_lumen_um`` or more, each cut into parts
    of 4 um. A drawn vessel beyond the margin is not seen, so with a margin narrower
    than ``within`` the pairs near the edge of the field are not all found.
    """
    index = _capillaries_by_lumen(net)
    x, y = net.middle[index, 0], net.middle[index, 1]
    weight, bed = net.length[index], net.bed[index]
    parts = _parts(net, net.drawn & (net.diameter_um >= least_lumen_um), step=0.004)
    kind = net.kind[parts.piece]
    nearest: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    for of_kind in (ARTERY, VEIN):
        chosen = np.flatnonzero(kind == of_kind)
        if len(chosen) == 0 or len(index) == 0:
            continue
        distance, found = cKDTree(np.column_stack([parts.x[chosen], parts.y[chosen]])).query(
            np.column_stack([x, y]), distance_upper_bound=0.5
        )
        found = chosen[np.minimum(found, len(chosen) - 1)]
        nearest[of_kind] = (distance, parts.x[found], parts.y[found])
    between = np.zeros(len(index), dtype=bool)
    cos2 = np.full(len(index), np.nan)
    if len(nearest) == 2:
        (to_artery, artery_x, artery_y), (to_vein, vein_x, vein_y) = (
            nearest[ARTERY],
            nearest[VEIN],
        )
        way_x, way_y = vein_x - artery_x, vein_y - artery_y
        apart = np.hypot(way_x, way_y)
        along = ((x - artery_x) * way_x + (y - artery_y) * way_y) / np.maximum(apart, 1e-12)
        cos2 = _cos2_to(index, net, way_x, way_y)
        between = (to_artery <= within) & (to_vein <= within) & (apart > 1e-7)
        between &= (along > 0) & (along < apart) & np.isfinite(cos2)
    rows = {}
    for label in (interchange.SUPERFICIAL, interchange.INTERMEDIATE, interchange.DEEP):
        of_bed = bed == label
        row = _mean_cos2(cos2, weight, between & of_bed)
        total = float(weight[of_bed].sum())
        row["share_between"] = row["length_mm"] / total if total > 0 else float("nan")
        rows[label] = row
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")


@_of_a_network
def rows_of_capillaries(
    net: Network, beyond: float = 0.5, from_both: bool = False
) -> pd.DataFrame:
    """Whether the capillaries of a bed run in rows, side by side.

    Looked at are the pairs of capillary pieces with one bed label that belong to two
    different vessels between junctions and lie side by side: their middles are 20 to
    60 um apart on the projection, and the line between them stands within 45 degrees
    of the normal of the first of the two, the one that comes first in the segment
    table. For each of the beds 0 to 3: the number of such ``pairs`` and
    ``side_by_side``, the mean of cos 2 (the difference of the directions of the two
    pieces), each pair weighed by the product of the two lengths: 1 for parallel rows,
    0 without order, and below 0 where neighbours stand across one another. NaN for a
    bed without such a pair.

    Which piece of a pair is the first decides whether the pair counts, so the number
    hangs on the order of the segment table: the same vessels written in another
    order give another one, by a hundredth or so in a bed of real size. With
    ``from_both`` every pair is asked from either piece and counts once for each
    piece that has the other beside it, which no order changes.

    The capillaries are those by lumen with their middle in the field and farther than
    ``beyond`` mm from the foveal centre, and a vessel between junctions is found on
    the graph.
    """
    index = _capillaries_by_lumen(net)
    x, y = net.middle[index, 0], net.middle[index, 1]
    index = index[np.hypot(x, y) >= beyond]
    place = net.middle[index]
    angle = np.arctan2(
        net.y[net.b[index]] - net.y[net.a[index]], net.x[net.b[index]] - net.x[net.a[index]]
    )
    weight, bed = net.length[index], net.bed[index]
    strand = _strands(net, net.made).of_piece[index]
    rows = {}
    for label in interchange.BEDS:
        of_bed = np.flatnonzero(bed == label)
        row = {"pairs": 0.0, "side_by_side": float("nan")}
        if len(of_bed) > 1:
            pairs = cKDTree(place[of_bed]).query_pairs(0.06, output_type="ndarray")
            first, second = of_bed[pairs[:, 0]], of_bed[pairs[:, 1]]
            if from_both:
                first, second = np.append(first, second), np.append(second, first)
            dx, dy = place[second, 0] - place[first, 0], place[second, 1] - place[first, 1]
            apart = np.hypot(dx, dy)
            across = np.abs(-np.sin(angle[first]) * dx + np.cos(angle[first]) * dy)
            beside = (strand[first] != strand[second]) & (apart >= 0.02)
            beside &= across >= np.cos(np.pi / 4) * apart
            if beside.any():
                together = (weight[first] * weight[second])[beside]
                difference = (angle[first] - angle[second])[beside]
                row = {
                    "pairs": float(beside.sum()),
                    "side_by_side": float(
                        np.average(np.cos(2 * difference), weights=together)
                    ),
                }
        rows[label] = row
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")


@_of_a_network
def direction_to_the_venules(
    net: Network,
    bed: int = interchange.DEEP,
    bands_um: Sequence[tuple[float, float]] = (
        (15.0, 50.0),
        (50.0, 100.0),
        (100.0, 150.0),
        (150.0, 250.0),
    ),
    not_within: float = 0.45,
) -> pd.DataFrame:
    """Whether the capillaries of a bed run to the collecting venules of the deep bed.

    For a capillary piece the direction is that from its middle to the nearest foot of
    a collecting venule of the deep bed on the projection (:func:`collecting_venules`,
    by lumen; any foot that the network holds). One row per band of that distance,
    named like ``15-50`` (more than the first number and at most the second, in um),
    with the length of the capillaries in it (``length_mm``) and the mean by length of
    cos^2 of the angle between piece and direction (``cos2``): 1 where capillaries run
    into the venule like the spokes of a wheel, 0.5 without order. NaN for a band
    without capillaries, and everywhere in a network without a collecting venule.

    The capillaries are those by lumen with the label of the bed, by default the deep
    bed, with their middle in the field and not within ``not_within`` mm of the foveal
    centre, where the beds end.
    """
    index = _capillaries_by_lumen(net, _bed_label(bed))
    x, y = net.middle[index, 0], net.middle[index, 1]
    venules = _collecting_venules(net, _incidence(net), _CAPILLARY_UNDER_UM)
    away = np.full(len(index), np.inf)
    cos2 = np.full(len(index), np.nan)
    if len(venules.x) and len(index):
        feet = np.column_stack([venules.x, venules.y])
        away, nearest = cKDTree(feet).query(np.column_stack([x, y]))
        cos2 = _cos2_to(index, net, feet[nearest, 0] - x, feet[nearest, 1] - y)
    looked_at = (np.hypot(x, y) >= not_within) & np.isfinite(cos2)
    rows = {}
    for lo, hi in bands_um:
        chosen = looked_at & (1000.0 * away > lo) & (1000.0 * away <= hi)
        rows[f"{lo:g}-{hi:g}"] = _mean_cos2(cos2, net.length[index], chosen)
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("band_um")


@_of_a_network
def inclination(net: Network, ring: tuple[float, float] = (0.5, 1.4)) -> pd.DataFrame:
    """How steeply the capillaries of each bed run through the retina, in a ring about
    the fovea, the parafovea by default.

    The inclination of a piece is the angle between it and the plane of the
    projection, 0 for a piece that keeps its depth and 90 degrees for one that runs
    straight down. For each of the beds 0 to 3, over the capillaries by lumen with the
    label whose middle lies in the ring and in the field: their length in space
    (``length_mm``), the mean by that length of their inclination
    (``inclination_deg``) and the share of the length that is steeper than 20 degrees
    (``steeper_than_20deg``). A bed whose capillaries lie in one sheet has a few
    degrees; one whose capillaries join two levels has more. A ring that does not lie
    in field and margin is refused.
    """
    place = f"ring from {ring[0]:g} to {ring[1]:g} mm about the fovea"
    _require_circle(net, ring[1], place, with_margin=True)
    from_centre = np.hypot(net.middle[:, 0], net.middle[:, 1])
    in_ring = net.pieces_in_field & (from_centre >= ring[0]) & (from_centre < ring[1])
    index = np.flatnonzero(net.capillary_by_lumen & in_ring)
    step = np.abs(net.depth[net.a[index]] - net.depth[net.b[index]])
    steepness = np.degrees(np.arctan2(step, np.maximum(net.length[index], 1e-9)))
    weight, bed = net.length_in_space[index], net.bed[index]
    rows = {}
    for label in interchange.BEDS:
        of_bed = bed == label
        total = float(weight[of_bed].sum())
        rows[label] = {
            "length_mm": total,
            "inclination_deg": (
                float(np.average(steepness[of_bed], weights=weight[of_bed]))
                if total > 0
                else float("nan")
            ),
            "steeper_than_20deg": (
                float(weight[of_bed & (steepness > 20.0)].sum() / total)
                if total > 0
                else float("nan")
            ),
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")


# ----------------------------------------------------------------------------
# flow
# ----------------------------------------------------------------------------
@_of_a_network
def flow_balance(
    net: Network, tolerance: float = 1e-9, least_throughput: float = 4e-9
) -> dict[str, float]:
    """Whether blood is kept at the nodes at which a solve of the beds has to keep it.

    The beds are solved with the stems: every piece that is no kept segment. A node
    of a kept segment on which such a piece stands is a root of that solve, where
    blood enters it or leaves it, and the kept segments carry the flow of their tree,
    which a solve of the beds does not balance. Looked at are therefore the nodes of
    the field on which a made piece or a piece of a stem stands and no kept segment,
    and whose pieces are all solved. Such a node is out of balance when what arrives
    and what leaves differ by more than ``tolerance`` of its throughput, the sum of
    the sizes of the flows of its pieces. A node at which one piece ends is looked at
    as any other: blood that runs into a blind end, or out of the tip of a stem on
    which nothing hangs, is lost there. Left out is a node whose flows add up to no
    more than ``least_throughput`` (mm^3/s; 0.004 pL/s), where a difference is the last
    digit of a solver, and which a tip without flow is. Given: ``nodes`` looked at,
    ``out_of_balance`` among them, and the ``largest`` difference over throughput.
    """
    solved = np.isfinite(net.flow)
    surplus = np.zeros(net.node_count)
    through = np.zeros(net.node_count)
    np.add.at(surplus, net.b[solved], net.flow[solved])
    np.add.at(surplus, net.a[solved], -net.flow[solved])
    np.add.at(through, net.b[solved], np.abs(net.flow[solved]))
    np.add.at(through, net.a[solved], np.abs(net.flow[solved]))
    of_the_solve = net.touched(~net.kept) & ~net.touched(net.kept)
    looked_at = net.in_field(net.x, net.y) & of_the_solve & ~net.touched(~solved)
    looked_at &= through > least_throughput
    relative = np.abs(surplus[looked_at]) / through[looked_at]
    return {
        "nodes": float(looked_at.sum()),
        "out_of_balance": float((relative > tolerance).sum()),
        "largest": float(relative.max(initial=0.0)),
    }


@_of_a_network
def delivered_over_nominal(net: Network, tile: float = 1.0) -> pd.DataFrame:
    """The blood that the beds deliver to the kept veins over the blood that these
    veins are labelled with, per square tile of the field.

    A kept segment is labelled with the flow of its tree, and the beds are solved
    with the stems. At a node of a kept vein the vessels of that solve, a stem or a
    made vessel, deliver what flows through them into the node; the vein is labelled
    with what it carries away beyond what it carries in. Counted are the nodes of
    kept veins on which a vessel of the solve stands. One row per tile of ``tile`` mm
    (counted from the corner of the field with the least x and y; a last row or column
    may be narrower) with its centre ``x``, ``y``, ``nominal`` and ``delivered``
    (mm^3/s) and ``ratio``, which is 1 where the beds deliver what the veins are
    labelled with.
    """
    solved = np.isfinite(net.flow)

    def brought(pieces: np.ndarray) -> np.ndarray:
        """What pieces carry into every node beyond what they carry out of it."""
        into = np.zeros(net.node_count)
        np.add.at(into, net.b[pieces], net.flow[pieces])
        np.add.at(into, net.a[pieces], -net.flow[pieces])
        return into

    by_the_beds, by_the_veins = brought(~net.kept & solved), brought(net.kept & solved)
    on_vein = (_kinds_at(net, net.kept) == 2) & net.touched(~net.kept)
    on_vein &= net.in_field(net.x, net.y)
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


def _flow_by_lumen(net: Network, layer: float) -> pd.DataFrame:
    """Flow and speed in the capillaries by lumen, one row per vessel between junctions.

    The vessels are found on the graph of the pieces that a solve of the beds holds,
    the made pieces and those of the stems, and a vessel ends at a node with three
    pieces or more or with a kept segment. Counted are those with a junction at both
    ends and a mean lumen under 10 um that are solved over their whole length. Each
    has its ``bed`` (the label of most of its length), its ``length`` in space (mm),
    the place of its middle (``x``, ``y``) and, as means over its length, its ``flow``
    (mm^3/s, the size of it), its ``speed`` over the lumen and the speed of its
    ``red_cells`` (mm/s): piece by piece the flow over the column that the layer
    without cells leaves, which is never taken narrower than a quarter of the radius.
    """
    of_the_solve = ~net.kept
    strands = _strands(net, of_the_solve)
    index = np.flatnonzero(of_the_solve)
    row, count = strands.of_piece[index], len(strands.length)
    known = np.isfinite(net.flow[index])
    flow = np.where(known, np.abs(net.flow[index]), 0.0)
    radius = net.radius[index]
    weight = np.where(known, net.length_in_space[index], 0.0)
    solved = np.bincount(row, weights=weight, minlength=count)

    def mean(values: np.ndarray) -> np.ndarray:
        """The mean of a value of the pieces over the solved length of each vessel."""
        return np.bincount(row, weights=weight * values, minlength=count) / np.maximum(
            solved, 1e-12
        )

    column = np.pi * np.maximum(radius - layer, 0.25 * radius) ** 2
    vessels = pd.DataFrame(
        {
            "bed": strands.bed,
            "length": strands.length,
            "flow": mean(flow),
            "speed": mean(flow / (np.pi * radius**2)),
            "red_cells": mean(flow / column),
            "x": strands.x,
            "y": strands.y,
        }
    )
    counted = strands.whole & (strands.lumen_um < _CAPILLARY_UNDER_UM)
    counted &= (solved >= 0.999 * strands.length) & (strands.length > 0)
    return vessels[counted]


def _flow_of_red_cells(vessels: pd.DataFrame) -> dict[str, float]:
    """Flow and speed of a group of capillaries by lumen: as :func:`_flow_of` gives
    them, but the unevenness and the slow share are those of the speed of the red
    cells, and a vessel is slow below a tenth of the mean of that speed by length."""
    if len(vessels) == 0:
        return {"vessels": 0.0}
    red_cells, length = vessels["red_cells"].to_numpy(), vessels["length"].to_numpy()
    by_length = float(np.average(red_cells, weights=length))
    return {
        "vessels": float(len(vessels)),
        "flow_pl_s": float(vessels["flow"].mean() / _PL_S),
        "speed_mm_s": float(vessels["speed"].mean()),
        "red_cell_speed_mm_s": float(red_cells.mean()),
        "sd_over_mean": float(red_cells.std() / red_cells.mean()),
        "slow_share": float(length[red_cells < 0.1 * by_length].sum() / length.sum()),
    }


@_of_a_network
def capillary_flow(
    net: Network, about_the_fovea: float = 0.75, ring: tuple[float, float] | None = None
) -> dict[str, Any]:
    """Flow and speed in the capillaries, per vessel between junctions, by both
    readings of a network: the capillaries by role, and under ``by_lumen`` those by
    lumen.

    By role a vessel is the solved capillary pieces of one strand whose middle lies in
    the field; its flow and its speed are means over its length. ``beds`` has one row
    per bed label 0 to 3 with the number of ``vessels``, their mean flow
    (``flow_pl_s``) and speed (``speed_mm_s``, the mean over the lumen), the mean speed
    of the red cells (``red_cell_speed_mm_s``: the flow over the column that the layer
    without cells leaves, which is that of ``meta["flow"]["cell_free_layer_um"]`` or
    0.9 um), the unevenness of the speed (``sd_over_mean``, over vessels) and the share
    of the length of the bed that runs slower than a tenth of its mean speed
    (``slow_share``). ``near_the_fovea`` gives the same for the vessels of all beds
    with a piece nearer to the fovea than ``about_the_fovea`` mm, where flow was
    measured in living eyes, and ``deep_over_upper`` the mean speed in the deep bed
    over that in the beds above it together, the labels 0 to 2: the mean over the
    vessels of the three labels, not the mean of their three means.

    By lumen a capillary is a vessel between two junctions, found on the graph of the
    made vessels and the stems, whose mean lumen is under 10 um and which is solved
    over its whole length: an arteriole or a venule of a bed that is so thin counts,
    and so does the thin end of a stem, and a capillary that was widened beyond 10 um
    does not. ``by_lumen`` holds ``beds``, ``near_the_fovea`` and ``deep_over_upper``
    for them, with three differences that are those of the reading with which flow
    was measured on networks of several makers: the unevenness and the slow share are
    those of the speed of the red cells, a vessel being slow below a tenth of the mean
    of that speed by length; a vessel lies where the middle of its length lies, also
    near the fovea, where the beds 1 to 3 are taken; and ``deep_over_upper`` is the
    mean by length of the speed of the red cells in the deep bed over that in the beds
    1 and 2.

    With ``ring`` both readings give ``beds`` and ``deep_over_upper`` for the vessels
    whose middle lies in that ring about the fovea, which has to lie in the field,
    and not for all of the field.
    """
    if ring is not None:
        place = f"ring from {ring[0]:g} to {ring[1]:g} mm about the fovea"
        _require_circle(net, ring[1], place, with_margin=False)

    def chosen(vessels: pd.DataFrame) -> pd.DataFrame:
        """The vessels of the place for which the beds are given."""
        from_centre = np.hypot(vessels["x"].to_numpy(), vessels["y"].to_numpy())
        if ring is None:
            return vessels
        return vessels[(from_centre >= ring[0]) & (from_centre < ring[1])]

    def of_the_beds(
        vessels: pd.DataFrame, measure: Callable[[pd.DataFrame], dict[str, float]]
    ) -> pd.DataFrame:
        """One row of measures for each of the beds 0 to 3."""
        rows = {
            label: measure(vessels[vessels["bed"] == label]) for label in interchange.BEDS
        }
        return pd.DataFrame.from_dict(rows, orient="index").rename_axis("bed")

    solved = net.capillary & net.pieces_in_field & np.isfinite(net.flow)
    solved &= net.bed <= interchange.DEEP
    vessels = vessels_between_junctions(net, solved)
    layer = _cell_free_layer(net)
    near = np.unique(net.strand[solved & (np.hypot(*net.middle.T) < about_the_fovea)])
    there = chosen(vessels)
    upper = there[there["bed"] < interchange.DEEP]
    deep = there[there["bed"] == interchange.DEEP]
    ratio = float("nan")
    if len(upper) and len(deep):
        ratio = float(deep["speed"].mean() / upper["speed"].mean())

    thin = _flow_by_lumen(net, layer)
    thin = thin[net.in_field(thin["x"].to_numpy(), thin["y"].to_numpy())]
    of_three = thin[thin["bed"].isin((1, 2, 3))]
    close = np.hypot(of_three["x"].to_numpy(), of_three["y"].to_numpy()) < about_the_fovea
    thin_there = chosen(thin)
    thin_upper = thin_there[thin_there["bed"].isin((1, 2))]
    thin_deep = thin_there[thin_there["bed"] == interchange.DEEP]
    thin_ratio = float("nan")
    if len(thin_upper) and len(thin_deep):
        thin_ratio = float(
            np.average(thin_deep["red_cells"], weights=thin_deep["length"])
            / np.average(thin_upper["red_cells"], weights=thin_upper["length"])
        )
    return {
        "beds": of_the_beds(there, lambda group: _flow_of(group, layer)),
        "near_the_fovea": _flow_of(vessels.loc[vessels.index.isin(near)], layer),
        "deep_over_upper": ratio,
        "by_lumen": {
            "beds": of_the_beds(thin_there, _flow_of_red_cells),
            "near_the_fovea": _flow_of_red_cells(of_three[close]),
            "deep_over_upper": thin_ratio,
        },
    }


@_of_a_network
def pressures(net: Network) -> dict[str, float | None]:
    """The pressures of the trees where the beds of the field hang on them, mmHg: at
    the roots where blood leaves the kept arteries (``arterial``) and where it enters
    the kept veins (``venous``), each the mean by flow; their difference (``drop``);
    the ``highest`` pressure of any node; and, where the network reports it, the share
    of arterial roots whose pressure in the tree lies below the one that the beds need
    (``roots_below``).

    The trees are the kept segments, and the beds are solved with the stems: a root
    is a node of a kept segment on which a piece stands that is no kept segment, a
    stem or a made vessel, and its flow is what runs through such pieces there. By
    the format a node of a kept segment carries the pressure of its tree, and at an
    arterial root the beds are given a flow, not a pressure. ``arterial`` and ``drop``
    are therefore what the trees leave between their roots, not what the solve of the
    beds found: the pressure that the beds need at each arterial root is in the report
    of the maker of the network, ``meta["flow"]["roots"]``, beside that of the tree. A
    node of a stem has the pressure of the solve, which ``highest`` is taken over as
    well.
    """
    joined = _at_the_roots(net)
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
def ties_against_the_flow(net: Network, with_margin: bool = False) -> dict[str, float]:
    """Where blood runs the wrong way between the drawn vessels and the beds: out of
    a vein into the beds, or out of the beds into an artery. Counted in two ways, in
    the field or, ``with_margin``, in all that the network holds.

    By tie, the end of a made vessel on a drawn vessel: ``on_veins`` and
    ``on_arteries`` count the solved ties, ``veins_giving`` and ``arteries_taking``
    those that run the wrong way, and ``veins_giving_share`` and
    ``arteries_taking_share`` their shares.

    By root. The beds are solved with the stems, and a root of that solve is a node of
    a kept segment on which a piece stands that is no kept segment: there the solve
    takes blood from a tree or gives it back. ``artery_roots`` are the roots on kept
    arteries alone and ``vein_roots`` those on kept veins, each with a solved piece of
    the solve on it. A venous root gives blood when more leaves it through those pieces
    than arrives, by more than 1e-9 of the largest such sum of a venous root of the
    network, and an arterial root takes blood likewise: ``vein_roots_giving``,
    ``artery_roots_taking`` and their shares. A root at which one tie runs the wrong
    way and the others bring more is no root that gives.
    """
    here = np.ones(net.node_count, dtype=bool) if with_margin else net.in_field(net.x, net.y)
    joined = _connections(net)
    solved = np.isfinite(joined.leaving) & here[joined.node]
    on_veins, on_arteries = solved & (joined.kind == 2), solved & (joined.kind == 1)
    giving, taking = on_veins & (joined.leaving > 0), on_arteries & (joined.leaving < 0)
    counted = {
        "on_veins": float(on_veins.sum()),
        "veins_giving": float(giving.sum()),
        "veins_giving_share": float(giving.sum() / max(on_veins.sum(), 1)),
        "on_arteries": float(on_arteries.sum()),
        "arteries_taking": float(taking.sum()),
        "arteries_taking_share": float(taking.sum() / max(on_arteries.sum(), 1)),
    }
    of_the_solve = ~net.kept & np.isfinite(net.flow)
    leaving = np.bincount(
        net.a[of_the_solve], net.flow[of_the_solve], net.node_count
    ) - np.bincount(net.b[of_the_solve], net.flow[of_the_solve], net.node_count)
    on_artery = net.touched(net.kept & (net.kind == ARTERY))
    on_vein = net.touched(net.kept & (net.kind == VEIN))
    root = net.touched(of_the_solve)
    for name, wrong, roots, sign in (
        ("vein_roots", "giving", root & on_vein, 1.0),
        ("artery_roots", "taking", root & on_artery & ~on_vein, -1.0),
    ):
        largest = float(np.abs(leaving[roots]).max(initial=0.0))
        against = roots & here & (sign * leaving > 1e-9 * largest)
        count = int((roots & here).sum())
        counted[name] = float(count)
        counted[f"{name}_{wrong}"] = float(against.sum())
        counted[f"{name}_{wrong}_share"] = float(against.sum() / max(count, 1))
    return counted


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
def _caliber_traits(description: Any, of: str) -> tuple[float, float]:
    """The two caliber traits of an eye, the factor on every lumen and the further
    factor on those of the veins, from the landmarks that a network or a node table
    carries; an error that names them where they are not there."""
    traits = description.get("eye") if isinstance(description, dict) else None
    try:
        return float(traits["caliber"]), float(traits["vein_to_artery"])
    except (KeyError, TypeError, ValueError):
        raise ValueError(
            "The lumen of a drawn vessel in an eye of average caliber is its lumen over "
            f"the caliber traits of the eye, and {of} does not give them: its landmarks "
            'have no ["eye"]["caliber"] and ["eye"]["vein_to_artery"].'
        ) from None


def _average_lumen_um(net: Network) -> np.ndarray:
    """The lumen (um) that every piece would have in an eye of average caliber: 2000
    times its radius over the caliber trait of the eye, a vein's also over the trait
    of veins against arteries. It means something for the drawn pieces."""
    caliber, vein_to_artery = _caliber_traits(
        _measured(net).meta.get("anat"), 'the description of the network, meta["anat"],'
    )
    factor = np.where(net.kind == VEIN, caliber * vein_to_artery, caliber)
    return net.diameter_um / factor


@_of_a_network
def labelled(net: Network, label_um: float = _LABEL_UM) -> np.ndarray:
    """The drawn pieces that are labelled, as one truth value for every piece.

    A drawn vessel, a kept segment or a stem, is an arteriole or a venule to whoever
    labels the large vessels of an image, their crossings and their forks, when its
    lumen is ``label_um`` or more in an eye of average caliber: when 2000 times its
    radius, over the caliber trait of the eye and for a vein also over its trait of
    veins against arteries, is 15 or more. A thinner drawn vessel is not labelled, and
    nothing that was made is. The traits are ``caliber`` and ``vein_to_artery`` of
    ``meta["anat"]["eye"]``; a network whose description lacks them is refused.
    """
    return net.drawn & (_average_lumen_um(net) >= label_um)


@_of_a_network
def labelled_length(net: Network, label_um: float = _LABEL_UM) -> float:
    """The length of the labelled vessels (:func:`labelled`) in the field per area of
    the field, mm per mm^2: what the labels of the large vessels of an image hold."""
    parts = _parts(net, labelled(net, label_um) & _reaching(net, net.centre, net.side))
    return float(parts.length[net.in_field(parts.x, parts.y)].sum() / net.side**2)


@_of_a_network
def segments_kept(
    net: Network, nodes: pd.DataFrame, keep_um: float = _KEEP_UM
) -> dict[str, float]:
    """Whether a network holds whole what it has to keep of the node table of its eye.

    Whatever a network draws of the node table, it keeps the segments that a fundus
    photograph shows: those whose lumen is ``keep_um`` or more in an eye of average
    caliber, 23.5 um. ``segments`` is the number of rows of the node table with a
    parent and such a lumen whose segment, from the parent to the row, lies in field
    and margin. ``not_whole`` is the number of them that the network does not hold
    over their whole length: the pieces whose ``tree_segment`` is the row lie on the
    segment and add up to its length, both to 1e-9 mm, and have its radius and its
    type exactly. ``wide_stem_pieces`` is the number of pieces of stems with such a
    lumen, which a network that keeps those segments does not have.

    This is a question to a network without side trees. One that is built with them draws
    its vessels with lumens of their own and beside the segments of the node table, so
    nearly every segment counts as not whole there, and stems can be as wide as that. Held
    against the rows as the plan of the eye has them (``wiring.EyePlan.x``, ``y`` and
    ``radius``) its places can be asked; its lumens cannot, which change along a segment.

    ``nodes`` is the node table of the eye, with its rows numbered from 0 and its
    landmarks in ``attrs["anat"]``, whose caliber traits are read; a table that is
    not so is refused.
    """
    columns = ("x", "y", "parent", "radius", "vtype")
    lacking = [name for name in columns if name not in getattr(nodes, "columns", ())]
    if lacking or not np.array_equal(np.asarray(nodes.index), np.arange(len(nodes))):
        raise ValueError(
            f"The node table of an eye has the columns {list(columns)} and its rows "
            f"numbered from 0; this one lacks {lacking} or is numbered otherwise."
        )
    caliber, vein_to_artery = _caliber_traits(
        nodes.attrs.get("anat"), 'the node table, attrs["anat"],'
    )
    x, y = nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float)
    parent = nodes["parent"].to_numpy(np.int64)
    radius, vtype = nodes["radius"].to_numpy(dtype=float), nodes["vtype"].to_numpy()
    factor = np.where(vtype == VEIN, caliber * vein_to_artery, caliber)
    above = np.maximum(parent, 0)
    x0, x1, y0, y1 = net.held()
    inside = np.ones(len(nodes), dtype=bool)
    for at_x, at_y in ((x, y), (x[above], y[above])):
        inside &= (at_x >= x0 - _NM) & (at_x <= x1 + _NM)
        inside &= (at_y >= y0 - _NM) & (at_y <= y1 + _NM)
    asked = (parent >= 0) & inside & (2000.0 * radius / factor >= keep_um)
    step_x, step_y = x - x[above], y - y[above]
    span = np.hypot(step_x, step_y)

    of_row = np.flatnonzero(net.drawn & (net.tree_segment >= 0))
    of_row = of_row[net.tree_segment[of_row] < len(nodes)]
    row = net.tree_segment[of_row]
    on_it = (net.radius[of_row] == radius[row]) & (net.kind[of_row] == vtype[row])
    long = np.maximum(span[row], 1e-300)
    for end in (net.a[of_row], net.b[of_row]):
        from_x, from_y = net.x[end] - x[above[row]], net.y[end] - y[above[row]]
        along = (from_x * step_x[row] + from_y * step_y[row]) / long
        beside = np.abs(from_y * step_x[row] - from_x * step_y[row]) / long
        on_it &= (beside <= 1e-9) & (along >= -1e-9) & (along <= span[row] + 1e-9)
    held = np.bincount(row, weights=net.length[of_row], minlength=len(nodes))
    off = np.bincount(row[~on_it], minlength=len(nodes)) > 0
    whole = ~off & (np.abs(held - span) <= 1e-9)
    of_kind = np.where(net.kind == VEIN, caliber * vein_to_artery, caliber)
    wide = (net.role == STEM) & (net.diameter_um / of_kind >= keep_um)
    return {
        "segments": float(asked.sum()),
        "not_whole": float((asked & ~whole).sum()),
        "wide_stem_pieces": float(wide.sum()),
    }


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

    Looked at are the chosen pieces of the kinds artery and vein, by default the
    labelled vessels (:func:`labelled`). Two pieces cross where their centrelines
    intersect; intersections nearer to one another than ``together`` mm are one
    crossing, and it is described by the pair of pieces whose thinner vessel is the
    widest. One row per crossing, in the order of x and y: its place (``x``, ``y``),
    the lumens (``artery_um``, ``vein_um`` and the ``thinner_um`` of the two), whether
    the artery lies nearer to the inner surface there (``artery_on_top``), the
    distance between the two walls along depth (``gap_um``; negative where one lumen
    runs through the other) and the number of pairs of pieces that the crossing stands
    for (``pairs``).

    The crossings that a grader marks on an image are those of vessels that the image
    shows: of the labelled vessels, or of all arteries and veins (``np.isin(net.kind,
    (1, 2))``) with a ``thinner_um`` of 15 or more.
    """
    pair = _crossing_pairs(net, labelled(net) if pieces is None else _chosen(net, pieces))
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
    """Drawn arteries and drawn veins whose lumens run through each other.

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
    under_lumen_um: float = np.inf,
) -> dict[str, float]:
    """The arteries and the veins that cross a circle about the fovea.

    Counted are the chosen pieces, by default the labelled vessels (:func:`labelled`),
    with a lumen of ``least_lumen_um`` or more and under ``under_lumen_um`` that have
    one end inside ``radius`` mm and the other on the circle or outside it, by their
    kind: ``arteries`` and ``veins``. A vessel that winds across the circle is counted
    every time it crosses. The drawn vessels that stand out on an image of the
    superficial slab are ``net.drawn`` from 20 um on; the thinner ones are counted
    with ``under_lumen_um``. A circle that does not lie in the field is refused.
    """
    _require_circle(net, radius, f"circle of {radius:g} mm about the fovea", False)
    chosen = labelled(net) if pieces is None else _chosen(net, pieces)
    from_a, from_b = np.hypot(net.x[net.a], net.y[net.a]), np.hypot(
        net.x[net.b], net.y[net.b]
    )
    crossing = chosen & (np.minimum(from_a, from_b) < radius)
    crossing &= (np.maximum(from_a, from_b) >= radius) & (net.diameter_um >= least_lumen_um)
    crossing &= net.diameter_um < under_lumen_um
    return {
        "arteries": float((crossing & (net.kind == ARTERY)).sum()),
        "veins": float((crossing & (net.kind == VEIN)).sum()),
    }


# ----------------------------------------------------------------------------
# what cannot be
# ----------------------------------------------------------------------------
# The vessels of a network in classes, for what crosses what: the made vessels with each
# bed label, 0 to 3 and 4 for those between beds, and the drawn arteries and veins.
CROSSING_CLASSES = (
    *BED_NAMES.values(),
    "drawn artery",
    "drawn vein",
)


@_of_a_network
def crossings_without_a_junction(net: Network, with_margin: bool = False) -> pd.DataFrame:
    """The places at which two vessels cross on the projection without a node in common,
    and those of them at which the two lumens run through each other.

    Two pieces without a common node cross where their centrelines intersect on the
    projection. They cross at one depth when the centres of the two lumens lie nearer
    to one another in depth, at that place, than the sum of the two radii: then one
    lumen runs through the other. The vessels are sorted into the classes of
    ``CROSSING_CLASSES``: the made vessels with the label of the bed of the nerve fibre
    layer, of the superficial, the intermediate and the deep bed, the made vessels
    between beds, the drawn arteries and the drawn veins. One row for every pair of
    classes, the first being the one that stands first in that list, with the number
    of ``crossings`` on the projection and the number ``at_one_depth``.

    Two vessels of one bed that cross at one depth lack a junction; a capillary that
    crosses a drawn vessel at one depth runs through its lumen. Counted are the
    crossings in the field, or with ``with_margin`` those in field and margin, where
    a crossing is found only as far as the network holds both pieces.

    A crossing is counted once for every pair of pieces that cross. Where it lies at
    the very end of a piece, it is counted with the piece that begins there and not
    with the one that ends there, so that a vessel of several pieces is crossed once;
    which end of a made piece is its beginning follows from the numbers of its nodes.
    """
    found = _crossings(net, with_margin)
    of_piece = net.bed.astype(int)
    of_piece[net.drawn & (net.kind == ARTERY)] = CROSSING_CLASSES.index("drawn artery")
    of_piece[net.drawn & (net.kind == VEIN)] = CROSSING_CLASSES.index("drawn vein")
    one, other = of_piece[found.first], of_piece[found.second]
    lower, upper = np.minimum(one, other), np.maximum(one, other)
    classes = len(CROSSING_CLASSES)
    pair = lower * classes + upper
    crossings = np.bincount(pair, minlength=classes * classes)
    at_one_depth = np.bincount(pair[found.gap < 0], minlength=classes * classes)
    rows = [(p, q) for p in range(classes) for q in range(p, classes)]
    return pd.DataFrame(
        {
            "crossings": [float(crossings[p * classes + q]) for p, q in rows],
            "at_one_depth": [float(at_one_depth[p * classes + q]) for p, q in rows],
        },
        index=pd.MultiIndex.from_tuples(
            [(CROSSING_CLASSES[p], CROSSING_CLASSES[q]) for p, q in rows],
            names=["vessels", "against"],
        ),
    )


@_of_a_network
def without_a_way(net: Network) -> dict[str, float]:
    """What a network holds that blood cannot run through, whatever the pressures:
    blind ends, parts that hang on no drawn vessel, and vessels on no way from a
    drawn artery to a drawn vein. Nothing here reads a flow.

    **The edge.** A network holds the pieces whose middle lies in its field and
    margin, so a node within 25 um of the edge of what it holds may have lost a piece
    to the edge, however many it still has: where the cut falls on a junction, the
    node keeps two pieces and looks like any node of a vessel. Every such node is
    therefore a *cut node*: what lies beyond it may be an artery or a vein. What is
    counted here is what blood cannot run through whatever lies beyond the edge, which
    is certain; a dead branch that reaches a cut node is not found. In the field the
    counts are those of the eye as long as the margin is wider than 25 um.

    ``blind_ends`` are the nodes of the field, off the drawn vessels, at which one
    piece ends and that are no cut nodes.

    ``islands`` are the connected parts of the whole graph that hold no drawn vessel
    and no cut node.

    A vessel between junctions of the made vessels, found on the graph, ends at a cut
    node as well. It lies on a way when a way leads through it from a node of a drawn
    artery to a node of a drawn vein, or to a cut node on either side, that passes no
    node twice. A dead branch does not, nor a loop that hangs on one node, nor a
    vessel that can only be reached and left through one node. ``vessels`` is the
    number of vessels between junctions whose middle lies in the field, ``on_no_way``
    the number of them on no such way and ``on_no_way_mm`` their length in space. A
    closed ring of vessels without a junction has no ends, and is counted with the
    islands and not here.

    ``arteries_only``, ``veins_only`` and ``neither`` count the connected parts of
    the made vessels that touch drawn arteries and no drawn vein, drawn veins and no
    drawn artery, or no drawn vessel, and hold no cut node.
    """
    count = net.node_count
    degree = net.degree()
    cx, cy = net.centre
    half = net.side / 2 + net.margin
    to_the_edge = np.minimum(half - np.abs(net.x - cx), half - np.abs(net.y - cy))
    cut = (degree >= 1) & (to_the_edge <= _CUT)
    on_drawn = net.touched(net.drawn)
    in_field = net.in_field(net.x, net.y)
    blind = (degree == 1) & ~cut & ~on_drawn & in_field

    def parts_of(pieces: np.ndarray) -> np.ndarray:
        """The connected part of every node, by the chosen pieces."""
        joined = sparse.coo_matrix(
            (np.ones(int(pieces.sum()), np.int8), (net.a[pieces], net.b[pieces])),
            shape=(count, count),
        )
        return csgraph.connected_components(joined, directed=False)[1]

    def holding(part: np.ndarray, nodes: np.ndarray) -> np.ndarray:
        """Whether each part holds one of the given nodes."""
        holds = np.zeros(count, dtype=bool)
        holds[part[nodes]] = True
        return holds

    everything = np.ones(net.piece_count, dtype=bool)
    part = parts_of(everything)
    island = holding(part, net.touched(everything)) & ~holding(part, on_drawn)
    island &= ~holding(part, cut)

    strands = _strands(net, net.made, ending_at=cut)
    both = (strands.end_a >= 0) & (strands.end_b >= 0)
    plain = np.flatnonzero(both & (strands.end_a != strands.end_b))
    dead = both & (strands.end_a == strands.end_b)
    if len(plain):
        ends = np.sort(np.column_stack([strands.end_a[plain], strands.end_b[plain]]), axis=1)
        pairs, of_pair = np.unique(ends, axis=0, return_inverse=True)
        nodes = np.unique(np.concatenate([strands.end_a[both], strands.end_b[both]]))
        kinds = _drawn_kinds(net)
        arterial = nodes[((kinds[nodes] & 1) > 0) | cut[nodes]]
        venous = nodes[((kinds[nodes] & 2) > 0) | cut[nodes]]
        # one node more for all arteries and one for all veins, tied to one another: a
        # vessel lies on a way from the one to the other when it lies with that tie on a
        # closed way that passes no node twice
        source, sink = count, count + 1
        tails = np.concatenate(
            [
                pairs[:, 0],
                np.full(len(arterial), source),
                np.full(len(venous), sink),
                [source],
            ]
        )
        heads = np.concatenate([pairs[:, 1], arterial, venous, [sink]])
        on_a_way = _in_one_block(count + 2, tails, heads, len(tails) - 1)
        dead[plain] = ~on_a_way[np.ravel(of_pair)]
    of_field = net.in_field(strands.x, strands.y)

    made = net.made
    part = parts_of(made)
    touched = net.touched(made)
    kinds = _drawn_kinds(net)
    at_arteries = holding(part, touched & ((kinds & 1) > 0))
    at_veins = holding(part, touched & ((kinds & 2) > 0))
    certain = holding(part, touched) & ~holding(part, touched & cut)
    return {
        "blind_ends": float(blind.sum()),
        "islands": float(island.sum()),
        "vessels": float(of_field.sum()),
        "on_no_way": float((dead & of_field).sum()),
        "on_no_way_mm": float(strands.length[dead & of_field].sum()),
        "arteries_only": float((certain & at_arteries & ~at_veins).sum()),
        "veins_only": float((certain & at_veins & ~at_arteries).sum()),
        "neither": float((certain & ~at_arteries & ~at_veins).sum()),
    }


@_of_a_network
def inside_drawn_lumens(net: Network) -> dict[str, float]:
    """Made vessels that run through the lumen of a drawn vessel, in the field.

    ``crossings`` is the number of places at which a made piece and a drawn piece
    without a node in common cross on the projection at one depth, so that one lumen
    runs through the other (:func:`crossings_without_a_junction`), and
    ``crossings_per_mm2`` that number per area of the field.

    A part of a made vessel is inside where its centreline is nearer in space to the
    axis of a drawn vessel than the radius of that vessel. A vessel that leaves a drawn
    vessel begins on its axis, so its first stretch is not counted: as far along the
    made vessels from the place where it leaves as 1.2 radii and 5 um. ``made_mm`` is
    the length in space that is inside and ``made_mm_per_mm2`` that length per area of
    the field, ``capillaries_mm`` the length of capillaries inside,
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
    crossing = _crossings(net)
    through = (crossing.gap < 0) & (net.drawn[crossing.first] != net.drawn[crossing.second])
    return {
        "crossings": float(through.sum()),
        "crossings_per_mm2": float(through.sum() / net.side**2),
        "made_mm": float(length[inside].sum()),
        "made_mm_per_mm2": float(length[inside].sum() / net.side**2),
        "capillaries_mm": float(length[inside & net.capillary[piece]].sum()),
        "more_than_3um_inside_mm": float(length[deepest > 0.003].sum()),
        "deepest_um": float(1000.0 * deepest.max(initial=0.0)),
    }


@_of_a_network
def beyond_the_inner_retina(net: Network, surface: str = "z_inl_opl") -> dict[str, float]:
    """Vessels of the field that reach out of the inner retina, by the layer file.

    ``wall_below_mm`` is the length in space of the drawn vessels whose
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


@_of_a_network
def removed_share(net: Network) -> float | None:
    """What the removal of dead branches took out of what the network holds, as its
    maker reports it: the length taken out of field and margin over the length that
    is not drawn there, ``meta["removed"]["saved_share"]``. None for a network whose
    description does not say."""
    removed = net.meta.get("removed")
    said = removed.get("saved_share") if isinstance(removed, dict) else None
    return None if said is None else float(said)


@_of_a_network
def left_standing(net: Network) -> int | None:
    """The pieces that the removal of dead branches left standing on no way from a
    drawn artery to a drawn vein in what the network holds, as its maker reports them:
    ``meta["removed"]["left_saved"]["pieces"]``. A dead branch stays where it is too
    wide to be taken out by a rule of bounded reach. None for a network whose
    description does not say. :func:`without_a_way` looks for such vessels on the
    graph."""
    removed = net.meta.get("removed")
    left = removed.get("left_saved") if isinstance(removed, dict) else None
    said = left.get("pieces") if isinstance(left, dict) else None
    return None if said is None else int(said)


@_of_a_network
def largest_part(
    net: Network, bed: int = interchange.SUPERFICIAL, in_the_field_alone: bool = False
) -> dict[str, float]:
    """How much of a bed hangs together.

    The capillaries with one bed label fall into parts, each connected through
    capillaries of that label anywhere in the network. ``parts`` is the number of
    parts with length in the field and ``largest`` the share of the projected length of
    the bed in the field that belongs to the largest of them. A bed that an artery
    crosses from edge to edge of the field is in two parts there.

    With ``in_the_field_alone`` the bed is every made vessel with the label, whatever
    its role, joined through the pieces of the field alone, and the share is of the
    length in space. Two parts that join in the margin are then two parts, so the
    share says less of the bed than of where the field was cut.
    """
    if in_the_field_alone:
        chosen = net.made & (net.bed == _bed_label(bed)) & net.pieces_in_field
        length = net.length_in_space
    else:
        chosen = net.capillary & (net.bed == _bed_label(bed))
        length = net.length
    index = np.flatnonzero(chosen)
    if len(index) == 0:
        return {"parts": 0.0, "largest": float("nan")}
    joined = sparse.coo_matrix(
        (np.ones(len(index), np.int8), (net.a[index], net.b[index])),
        shape=(net.node_count, net.node_count),
    )
    part = csgraph.connected_components(joined, directed=False)[1][net.a[index]]
    in_field = np.where(net.pieces_in_field[index], length[index], 0.0)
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
    classes["arterial twigs under 15 um"] = net.drawn & (net.kind == ARTERY) & (lumen < 15)
    classes["stems"] = net.role == STEM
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
    um, the arterial twigs under 15 um, which are the drawn arteries with such a lumen,
    kept or of a stem, the stems, and the kept veins under 45 um. Its columns: the
    length of the vessels of the class that is looked at (``vessel_mm``), the tissue
    nearest to them (``tissue_mm2``), the ``plateau`` (mm per mm^2), the density within
    20 um of the wall over the plateau (``within_20um``), the distance from the wall at
    which the profile first reaches half of the plateau (``half_plateau_um``; 0 where
    the bed comes up to the wall) and the width of the zone on one side by the length
    that is missing below the plateau out to 90 um (``missing_um``; NaN for less than
    0.3 mm of vessel). A class with less than 0.02 mm^2 of tissue beyond 90 um has no
    plateau and NaN in what follows from it.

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
# names; a value of real eyes, measured or estimated, whose source the target does not
# name, or a direction that is described of real eyes without a number; or what any
# network must or should have, which is no measurement of an eye.
MEASURED, UNSOURCED, REQUIRED = "measured", "unsourced", "required"
TARGET_KINDS = (MEASURED, UNSOURCED, REQUIRED)


@dataclass(frozen=True)
class Target:
    """One quantity with the value that is aimed at: how it is measured on a network,
    the value, the tolerance for the mean of eight eyes, the source of the value, and
    the functions of this module that measure it.

    ``kind`` says what the value is. ``MEASURED``: measured in real eyes, in the
    ``source`` that the target names. ``UNSOURCED``: a measured or an estimated value
    of real eyes whose source the target does not name, or a direction that real eyes
    are described to have and that nobody gives as a number; where the value names
    who describes it, that is no source of a number. ``REQUIRED``: what any network
    must or should have, such as a count of 0, a share of 1 or a ring that is closed;
    it is a condition on a network and no measurement of an eye, and a report must not
    print it as one. A target without a tolerance says so; it is reported.
    """

    quantity: str
    value: str
    tolerance: str
    source: str
    measured_by: tuple[str, ...]
    kind: str


_CHAN_WINDOW = "in a window of 1 mm at 2 mm nasal of the fovea"
_ROSE_O = "ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880"
_TRACINGS = "Giarratano 2020, doi:10.1167/tvst.9.13.5"
_CROSSINGS_MARKED = "17.2 with a standard deviation of 8.4, marked on 39 images"
_RING = "the ring 0.5 to 1.4 mm about the fovea"
_NO_TOLERANCE = "none is given"

# Eight eyes are eight grown eyes of average caliber in a field of 4 mm at (0.5, 0),
# unless a quantity names its field; 3 mm at the fovea is the field of 3 mm at (0, 0) and
# the temporal field that of 3 mm at (-4.24, 4.24). Beds are named by their labels: 0 the
# bed of the nerve fibre layer, 1 the superficial, 2 the intermediate and 3 the deep bed.
# A drawn vessel is labelled when its lumen is 15 um or more in an eye of average
# caliber: when 2000 times its radius, over the caliber trait of the eye and for a vein
# also over the trait of veins against arteries, is 15 or more. A capillary is a piece
# with the role of one; where a quantity says "by lumen", it is a vessel that is not
# drawn and thinner than 10 um, and a collecting venule of the deep bed a vein between
# beds of 10 um or more that stands on a node of that bed. Twenty-four targets are
# measured in the source that they name, twenty-one give a value or a direction of real
# eyes without a source that gives the number, and twenty-seven state what a network
# must or should have.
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
        "wall, in the same window, beds 0 to 3: of the whole loops, on a picture that "
        "reaches beyond the window so that its border cuts none, and beside it of the "
        "loops of the window alone",
        "4,940, 3,954, 5,424 and 6,867 um^2",
        "within 25 % each",
        "Chan 2012",
        ("bed_whole_loops", "bed_loops"),
        MEASURED,
    ),
    "A4": Target(
        "how closed the mesh of a bed is: the share of the window inside enclosed loops "
        "over what a closed mesh of that loop size gives; beside it the share itself, "
        "with the loops at the border of the window whole",
        "1",
        "at least 0.85 for beds 1 to 3 and at least 0.60 for bed 0",
        "",
        ("bed_loops", "bed_whole_loops"),
        REQUIRED,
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
    "A8": Target(
        f"spread between eight eyes of the capillary length per area of a bed in {_RING}, "
        "standard deviation over mean: beds 1 to 3; the three together",
        "0.10 in living eyes, 16 of them",
        _NO_TOLERANCE,
        "Pinhas 2014",
        ("lengths_by_eccentricity",),
        MEASURED,
    ),
    "A9": Target(
        "capillary length per area of the intermediate bed over that of the superficial "
        f"bed, in {_RING}",
        "0.88, at 2 mm from the fovea",
        "reported",
        "Chan 2012",
        ("lengths_by_eccentricity",),
        MEASURED,
    ),
    "A10": Target(
        f"enclosed loops under 100 um^2 between centrelines per mm^2, {_CHAN_WINDOW}, "
        "with the loops at its border whole: of the vessels with the label of bed 1, the "
        "drawn ones among them, of bed 2 and of bed 3",
        "0",
        _NO_TOLERANCE,
        "",
        ("bed_whole_loops",),
        REQUIRED,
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
    "B4": Target(
        "direction of the superficial capillaries by lumen to the radius, the mean by "
        "length of cos^2 of the angle between them (0.5 without order): at 30 to 300 um "
        "outside the outline of the avascular zone, to the radius from the foveal centre; "
        "in the bands 10 to 30, 30 to 60, 60 to 100 and 100 to 150 um outside it, to the "
        "radius from the middle of the zone",
        "below 0.5 (0.30, and 0.39 to 0.46); about 0.4 in the bands (0.40 and 0.41 within "
        "60 um of the border)",
        _NO_TOLERANCE,
        f"hand tracings of capillaries, regions 1 to 30 of {_TRACINGS}: measured "
        "twice, each time with another code, and not verified since",
        ("direction_to_the_radius",),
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
        "the laid chain of the terminal ring is one closed chain about the fovea: the "
        "pieces of the role of the ring hold a closed way of such pieces that winds once "
        "about the foveal centre; beside it, the pieces of that role that are not on it",
        "yes",
        "every eye; the pieces off the chain are reported",
        "",
        ("terminal_ring",),
        REQUIRED,
    ),
    "D7": Target(
        "area of the avascular zone measured on the graph over that of the outline that "
        "the network declares for it",
        "1: the declared outline is the label of the zone",
        "reported",
        "",
        ("declared_zone",),
        REQUIRED,
    ),
    "E1": Target(
        "terminals of drawn vessels in the field with no vessel at them: a terminal is "
        "bare when no piece that is not drawn stands on its node",
        "0",
        "0",
        "",
        ("bare_tips",),
        REQUIRED,
    ),
    "E2": Target(
        "arterial pathways, each a terminal of a drawn artery in the field with its "
        "twig, by the first bed that their blood meets, among those that meet one: "
        "superficial, where a vessel of bed 1 that is not drawn stands on the twig; else "
        "intermediate or deep, where the arterioles between beds of the terminal end",
        "79 : 21 : 0",
        "within 7 points",
        "An 2020",
        ("first_beds",),
        MEASURED,
    ),
    "E3": Target(
        f"inlets of the deep bed in {_RING} that do not come from the intermediate bed, "
        "as a share of its inlets there; an inlet is a vessel between beds on a node of "
        "the deep bed that is no collecting venule by lumen, sorted by what stands at "
        "its other end",
        "0 where there is an intermediate bed",
        "at most 1 %",
        "An 2020, Cabral 2022, Bonnin 2024",
        ("deep_bed_inflow",),
        MEASURED,
    ),
    "E4": Target(
        f"collecting venules of the deep bed, by lumen, per mm^2 of {_RING}, feet "
        "nearer than 40 um being one; their lumen",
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
    "E7": Target(
        f"draining places of the intermediate bed in {_RING}, nodes of that bed on which "
        "a vein between beds or a drawn vein stands, per collecting venule of the deep bed "
        "there, by lumen; share of those collecting venules with such a place within 60 um",
        "1.53; 0.85 to 0.97",
        _NO_TOLERANCE,
        "An 2020, Cabral 2022",
        ("draining_places",),
        MEASURED,
    ),
    "E8": Target(
        "order of the deep bed: direction of its capillaries by lumen to the nearest foot "
        "of a collecting venule, the mean by length of cos^2 of the angle, at 15 to 50, 50 "
        "to 100, 100 to 150 and 150 to 250 um from it",
        "above 0.5: the bed is described as vortices about its venules (Xu 2019), "
        "without a number",
        _NO_TOLERANCE,
        "",
        ("direction_to_the_venules",),
        UNSOURCED,
    ),
    "F1": Target(
        "nodes of the solve, those of the vessels that are not drawn and of the stems, "
        "other than its roots, that are out of balance by more than 1e-9 of their "
        "throughput",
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
        "venous roots that give blood to the beds, as a share of the venous roots: a root "
        "is a node of a kept vein on which a vessel stands that is no kept segment, and it "
        "gives blood when more leaves it through such vessels than arrives; beside it the "
        "share of the ties on veins through which blood runs into the beds",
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
        "3 mm at the fovea: crossings of an artery and a vein among the labelled vessels",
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
        "labelled arterioles and venules across the circle of 1.2 mm about the fovea",
        "9 pairs; 7 on angiograms; neither is a count on a circle",
        "reported",
        "",
        ("circle_crossings",),
        UNSOURCED,
    ),
    "G4": Target(
        "pairs of a drawn artery and a drawn vein whose lumens overlap in space",
        "0",
        "0",
        "",
        ("overlapping_lumens",),
        REQUIRED,
    ),
    "G5": Target(
        "segments of the node table with a lumen of 23.5 um or more in an eye of average "
        "caliber (0.485 mm^2 of tissue by their flow) inside field and margin that are not "
        "in the network over their whole length with place, lumen and type; pieces of "
        "stems of that lumen or more",
        "0; 0",
        "0; 0",
        "",
        ("segments_kept",),
        REQUIRED,
    ),
    "G6": Target(
        "pairs of drawn pieces of one kind that cross on the projection without a node in "
        "common, arteries among themselves and veins among themselves, in field and margin",
        "0",
        "0",
        "",
        ("crossings_without_a_junction",),
        REQUIRED,
    ),
    "G7": Target(
        "length of the labelled vessels in the field per area",
        "4.4 mm per mm^2, for vessels drawn 3 pixels wide or wider",
        "reported",
        _ROSE_O,
        ("labelled_length",),
        MEASURED,
    ),
    "G8": Target(
        "drawn pieces across the circle of 1.2 mm about the fovea: with a lumen of 20 um "
        "or more; under 20 um",
        "13.7 to 15.5 vessels stand out in all on pictures of the superficial slab of two "
        "devices, 9.6 of them 26 um wide or wider: a count on pictures, not on a graph",
        "reported",
        "",
        ("circle_crossings",),
        UNSOURCED,
    ),
    "H1": Target(
        "vessels that are not drawn through the lumen of a drawn vessel: crossings at "
        "one depth per mm^2; length inside such a lumen",
        "0; 0",
        "0; 0",
        "",
        ("inside_drawn_lumens",),
        REQUIRED,
    ),
    "H2": Target(
        "length of drawn vessels whose wall lies below the border of the inner nuclear "
        "and the outer plexiform layer",
        "0",
        "0",
        "",
        ("beyond_the_inner_retina",),
        REQUIRED,
    ),
    "H3": Target(
        "length taken out of what is saved by the removal of dead branches, over the "
        "length not drawn there; pieces left standing on no way in what is saved",
        "0; 0",
        "at most 0.5 %; 0",
        "",
        ("removed_share", "left_standing"),
        REQUIRED,
    ),
    "H5": Target(
        "3 mm at the fovea: share of the length of bed 1 in its largest connected part",
        "near 1",
        "at least 0.95",
        "",
        ("largest_part",),
        REQUIRED,
    ),
    "H6": Target(
        "3 mm at the fovea: places at which two vessels with the label of one bed cross at "
        "one depth without a node in common, the lumen of one through that of the other; "
        "the beds 1 to 3 together",
        "0",
        "at most 10",
        "",
        ("crossings_without_a_junction",),
        REQUIRED,
    ),
    "H7": Target(
        "the same field: vessels with the labels of two different beds whose lumens run "
        "through each other where they cross: superficial with intermediate, intermediate "
        "with deep, superficial with deep",
        "0",
        _NO_TOLERANCE,
        "",
        ("crossings_without_a_junction",),
        REQUIRED,
    ),
    "H8": Target(
        "the same field: a vessel with the label of a bed and a vessel between beds whose "
        "lumens run through each other where they cross, for each of the beds 1 to 3",
        "0",
        _NO_TOLERANCE,
        "",
        ("crossings_without_a_junction",),
        REQUIRED,
    ),
    "H9": Target(
        "in the field: blind ends of vessels that are not drawn; parts of the network "
        "without a drawn vessel; vessels between junctions on no way from a drawn artery "
        "to a drawn vein; parts of the made vessels that are joined to arteries only, or "
        "to veins only",
        "0 each",
        _NO_TOLERANCE,
        "",
        ("without_a_way",),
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
        "beside arterial twigs under 15 um: distance from the wall at which the density "
        "reaches half of its plateau",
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
    "L1": Target(
        "direction of the capillaries by lumen to the way from the nearest drawn artery to "
        "the nearest drawn vein, the mean by length of cos^2 of the angle, over the pieces "
        "that lie between such a pair with both within 0.3 mm: beds 1 to 3",
        "above 0.5 in the superficial bed: capillaries are described to run from "
        "arteriole to venule (Balaratnasingam 2018, An 2020), without a number",
        _NO_TOLERANCE,
        "",
        ("direction_to_the_way",),
        UNSOURCED,
    ),
    "L2": Target(
        "rows: over the pairs of capillary pieces by lumen of one bed that lie side by "
        "side, 20 to 60 um apart, the mean of cos 2 (the difference of their directions): "
        "beds 1 to 3",
        "above 0 in the superficial bed; no number",
        _NO_TOLERANCE,
        "",
        ("rows_of_capillaries",),
        UNSOURCED,
    ),
    "L3": Target(
        "length of the vessel that runs straight on through junctions, by 150 degrees or "
        f"more, on which a random place of a bed lies, in {_RING}: beds 1 to 3",
        "no number",
        "reported",
        "",
        ("through_vessels",),
        UNSOURCED,
    ),
    "M1": Target(
        "the capillaries by lumen of the intermediate bed 1.5 mm and more from the fovea "
        "inside the thickness of the retina in which the bed belongs, by the layer file: "
        "share of their length whose centre lies outside it; whose lumen reaches outside",
        "0; 0",
        "0; 0",
        "",
        ("within_its_thickness",),
        REQUIRED,
    ),
    "M2": Target(
        "inclination of the capillaries by lumen to the plane of the projection, the mean "
        f"by length, in {_RING}: beds 1 to 3",
        "the intermediate bed is described as the most three-dimensional of the three "
        "(Chan 2012, An 2020), without a number",
        _NO_TOLERANCE,
        "",
        ("inclination",),
        UNSOURCED,
    ),
    "M3": Target(
        f"loops of the intermediate bed, {_CHAN_WINDOW}: share of the window inside "
        "enclosed loops for all its vessels on the projection; for those above the middle "
        "of the bed alone, and for those below",
        "the bed is described to have few closed loops within the plane (Chan 2012, An "
        "2020), without a number",
        "reported",
        "",
        ("loops_by_level",),
        UNSOURCED,
    ),
}
