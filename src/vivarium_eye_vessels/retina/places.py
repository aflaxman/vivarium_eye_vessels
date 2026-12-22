"""The places of a field: where the pathways of an eye meet its capillary beds.

A capillary bed is grown from nodes that stand before growth
(:mod:`~vivarium_eye_vessels.retina.beds`). The seeds are the bed's own. Everything else
that stands there is a place, and the places are made here, bed after bed, of the plan
of the eye (:mod:`~vivarium_eye_vessels.retina.wiring`), of the drawn vessels of the box
and of the fields of the box (:mod:`~vivarium_eye_vessels.retina.fields`):

    of_box = (plan, drawn, fields)
    places_1, pathways = superficial_places(*of_box, params)
    ...                                   # the superficial bed is grown from places_1
    places_2, pathways = intermediate_places(*of_box, bed_1.dives, pathways, params)
    ...                                   # the intermediate bed is grown from places_2
    places_3, pathways = deep_places(*of_box, bed_2.dives, pathways, params)

**The pathways of a field** are those of the plan whose terminal lies in the built box
and is a node of the drawn vessels of the box, in the order of the rows of their
terminals. One whose terminal lies within 1.02 disc radii of the centre of the disc is
on the nerve head and has the kind ``"S"`` in this field, whatever the plan drew. Every
function returns, beside the places of its bed, what each pathway has in the beds so
far (:class:`PathwayPlaces`), by the name of the pathway; the next function and
whoever lays the vessels between a terminal and its places read it.

**The superficial bed** meets the trees on their twigs: rows of the twig of a pathway
whose kind holds S, each with two tips; nodes of wider veins that take capillaries
directly; every node of a thin twig, and of a twig at the avascular zone; and the chain
of the terminal ring, which is laid on the declared outline of the zone, with the tips
that leave it. All of them are ports. In a field that is built with side trees, small
arterioles and venules that leave the drawn vessels (:class:`SideTrees`), the nodes of
those trees in the box are places as well: their leaves send the tips, and the rows of
the twigs send none. **The intermediate bed** has the ends of the tips
that left the superficial bed, a draining place beside the terminal of a venous
pathway and a hub beside that of an arterial one. **The deep bed** has the ends of the
tips that left the intermediate bed, the collecting venules, each a chain of draining
places from where the plan lets it begin to the foot of its ascent, and the places at
which an arterial pathway lands. A place of a pathway in a deeper bed sends arms: tips
whose first steps are a vessel of the pathway, an arteriole or a venule of the bed.

Two more rules of a field stand here, because they read the graph of the whole field
and nothing of a bed. :func:`dead_branches` says which vessels lie on no way from a
drawn artery to a drawn vein and go, by a rule with a bound. :func:`bare_terminal_ties`
ties a terminal at which nothing stands after that to the nearest node of a bed.

Every number that is drawn is a hash of the eye and of whole numbers that name
something in its tissue (:mod:`~vivarium_eye_vessels.retina.tissue`): the 1 um cell of
a place, the number of a node of the ring round the outline. No random generator is
made, and what is given is read and not changed, but for the fields of the box, which
:func:`deep_places` tells where the deep bed is drained. Lengths are mm, places are in
the frame of the growth engine, angles radians; a box is x0, x1, y0, y1. The roles and
the kinds of vessels are the numbers that the files of a network give them. What cannot
be used is refused with ``ValueError``, in a sentence.
"""

from __future__ import annotations

import dataclasses
import operator
from dataclasses import dataclass
from numbers import Integral, Real
from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    tissue,
    whatever_numpy_reports,
)
from vivarium_eye_vessels.retina.beds import Places, chains
from vivarium_eye_vessels.retina.fields import BedFields, Drawn, in_box
from vivarium_eye_vessels.retina.wiring import EyePlan

_UM = 1e-3  # mm in one um
# What a place is to its bed, the kind of a capillary and the roles of the vessels that
# are laid here, as the files of a network number them, and the labels of the beds.
_PASSING, _DRAINING, _FEEDING = 0, 1, 2
_CAPILLARY = 3
_ARTERIOLE_OF_A_BED, _VENULE_OF_A_BED = 2, 3
_ARTERIOLE_BETWEEN_BEDS, _VENULE_BETWEEN_BEDS = 4, 5
_COLLECTING_VENULE, _TERMINAL_RING = 6, 8
_SUPERFICIAL, _INTERMEDIATE, _DEEP, _BETWEEN_BEDS = 1, 2, 3, 4
_BEDS = (_SUPERFICIAL, _INTERMEDIATE, _DEEP)
# The letters of the kind of a pathway: the beds that it feeds or drains.
_S, _I, _D = "S", "I", "D"

# Numbers that stand in the rules themselves: a change of one is a change of the rule.
# Disc radii from the centre of the disc within which a pathway is on the nerve head.
_ON_THE_NERVE_HEAD = 1.02
# mm: the points of a pathway lie this far beside its terminal.
_BESIDE = 0.014
# The draws of the stream of the places, under the 1 um cell of a place: the side to
# which the first tip of a place on a twig leaves, and the angle of its tip k (20 + k);
# whether a node of a vein takes capillaries; the rank of a candidate for a landing;
# the direction of point s of a pathway (30 + s).
_SIDE_DRAW, _TIP_DRAW, _VEIN_DRAW, _LANDING_DRAW, _POINT_DRAW = 19, 20, 15, 8, 30
# The points of a pathway: where it drains the intermediate bed, the foot of its
# collecting venule, its hub.
_VENULE_POINT, _FOOT_POINT, _HUB_POINT = 1, 2, 6
# The numbers under which the arms of a place are drawn: of a venule and of a hub in
# the intermediate bed; at the beginning of a collecting venule, at a landing and at
# the foot of a collecting venule in the deep bed.
_VENULE_ARMS, _HUB_ARMS, _BEGIN_ARMS, _LANDING_ARMS, _FOOT_ARMS = 41, 42, 43, 44, 45
# Radians: arm k of n leaves 2 pi k / n from the first, and up to half of this to
# either side of that.
_ARM_SPREAD = 0.5
# Tips of a place on a twig: two of them, and the degrees between which each leaves the
# vessel, at a terminal (from straight on) and elsewhere (from the direction towards
# the root). Its free steps are those of the sleeve number and the margin, and two more.
_TIPS_ON_A_TWIG = 2
_AT_A_TERMINAL_DEG, _ELSEWHERE_DEG, _OVER_DEG = 25.0, 75.0, 30.0
_FREE_STEPS_MORE = 2
# Tips of a node of a side tree. A leaf sends two, one to either side of straight on,
# and a node that is no leaf can send one to a side, each between the degrees of a tip
# of a place on a twig and with so many free steps. The draws of the stream of these
# tips, under the name of the node: the angle of the tip of a leaf to the one side, or
# the side of a side tip (1); the angle of the tip of a leaf to the other side, or of a
# side tip (2); whether a node that is no leaf sends a side tip (3).
_FREE_STEPS_OF_A_TREE_TIP = 2
_ONE_SIDE_DRAW, _OTHER_SIDE_DRAW, _SPROUT_DRAW = 1, 2, 3
# mm: a vein takes capillaries directly where its lower wall lies less than this above
# the superficial sheet.
_IN_THE_SHEET = 0.005
# mm: the nodes of the terminal ring are places within the built box widened by this.
_RING_BEYOND_THE_BOX = 0.07
# The terminal ring has at least so many nodes; a tip that leaves it has one free step.
_FEWEST_RING_NODES = 24
_FREE_STEPS_OF_A_SPOKE = 1
# The draws of the stream of the ring, under the number of a node: whether a vessel
# leaves it there, the angle at which it does and the side to which it leans.
_SPOKE_DRAW, _SPOKE_LEAN_DRAW, _SPOKE_SIDE_DRAW = 1, 2, 3
# Where a deeper bed is: the intermediate bed where the square of its fall is above
# the first number and a place lies the second (mm) outside its inner edge; the deep
# bed with these margins (mm) for the beginning of a collecting venule, for its foot
# and for a landing.
_LEAST_FALL_SQUARED, _INTERMEDIATE_MARGIN = 0.04, 0.02
_BEGIN_MARGIN, _FOOT_MARGIN, _LANDING_MARGIN = 0.03, 0.0, 0.02
# A hub keeps away from a draining place of the intermediate bed that lies within so
# many times ``apart`` of its terminal: it lies ``apart`` less this share of their
# distance from the terminal.
_HUB_NEAR, _HUB_SHARE = 1.5, 0.5
# A collecting venule: one that is shorter than the first (mm) is one place; it bows
# sideways by up to the second, as a share of its length; the draw of that bow.
_NO_LENGTH, _BOW, _BOW_DRAW = 1e-6, 0.12, 4
# Landings: candidates at these distances (mm) from the hub, in so many directions;
# the rank of a candidate weighs this much (mm) beside its distance from the nearest
# draining place; one is taken farther than this (mm) from those taken before.
_LANDING_RINGS, _LANDING_DIRECTIONS = (0.06, 0.11), 8
_LANDING_RANK, _LANDINGS_APART = 0.02, 0.08
# mm: distances of a bare terminal from the nodes of a bed are compared rounded to so
# many decimals.
_TIE_DECIMALS = 9

_ARRIVAL_COLUMNS = ("x", "y", "hx", "hy")
_TERMINAL_COLUMNS = ("node", "x", "y", "vessel")
_BED_COLUMNS = ("node", "x", "y")
_TIE_COLUMNS = ("terminal", "node", "bed", "role", "radius", "a", "b")


@dataclass(frozen=True)
class PathwayPlaces:
    """What a pathway of a field has in the beds: -1 or () for what it has not, or has
    not yet.

    ``terminal``
        Its terminal: the row of the drawn table.
    ``vessel``
        1 for an arterial pathway, 2 for a venous one.
    ``kind``
        Its kind as the field has it, the letters of the beds that it feeds or drains:
        that of the plan; ``"S"`` on the nerve head; and for a venous pathway beyond
        the end of the intermediate bed the deep bed in the place of that bed.
    ``on_twig``
        The rows of the drawn table at which its twig meets the superficial bed, from
        the terminal upward: what the reach along the twig, the distance from places of
        the other kind and the density of the bed leave of the twig. Those of them that
        lie in no sleeve are places.
    ``venule``, ``hub``
        Among the places of the intermediate bed: where a venous pathway drains that
        bed, and the hub of an arterial pathway.
    ``begin``, ``foot``
        Among the places of the deep bed: the two ends of the collecting venule of a
        venous pathway, the same place for a venule of one place.
    ``landings``
        Among the places of the deep bed: where an arterial pathway lands.
    """

    terminal: int
    vessel: int
    kind: str
    on_twig: tuple[int, ...] = ()
    venule: int = -1
    hub: int = -1
    begin: int = -1
    foot: int = -1
    landings: tuple[int, ...] = ()


_TREE_ARRAYS = {
    "x": np.float64,
    "y": np.float64,
    "from_x": np.float64,
    "from_y": np.float64,
    "vessel": np.int64,
    "name": np.uint64,
    "node": np.int64,
    "leaf": np.bool_,
}


@dataclass(frozen=True, eq=False)
class SideTrees:
    """The side trees of an eye in one box, as the places of the superficial bed read
    them: one entry per tree node that the box keeps, in the order of the forest of the
    eye. Whoever builds a field writes these nodes into its graph and tells
    :func:`superficial_places` of them; the arrays are not to be written.

    ``x``, ``y``
        The place of the node, mm.
    ``from_x``, ``from_y``
        The other end of the piece that ends at the node: the node before it on its
        tree, and for the first node of a tree the port, as the forest of the eye has
        them, whether or not the box keeps that end.
    ``vessel``
        1 for a node of an arterial tree, 2 for a node of a venous one.
    ``name``
        The name of the node in the tissue (uint64): the key of the draws of its tips.
    ``node``
        The node of the graph of the field that the tree node is.
    ``leaf``
        Whether the node has no child in the forest of the eye. A node whose children
        lie outside the box is no leaf.
    ``sprout_share``
        The share of the nodes that are no leaves which send a tip from their side:
        the step of a tree over the mm of tree to one such tip, and 0 for none.

    Refused with ``ValueError``: arrays that are not flat and of one length, a vessel
    type that is neither 1 nor 2, and a share that is no finite number of 0 or more.
    """

    x: np.ndarray
    y: np.ndarray
    from_x: np.ndarray
    from_y: np.ndarray
    vessel: np.ndarray
    name: np.ndarray
    node: np.ndarray
    leaf: np.ndarray
    sprout_share: float = 0.0

    def __post_init__(self) -> None:
        shapes = {name: np.shape(getattr(self, name)) for name in _TREE_ARRAYS}
        if any(len(shape) != 1 for shape in shapes.values()) or len(set(shapes.values())) > 1:
            raise ValueError(
                "The side trees of a box have one entry per tree node in each of "
                f"{list(_TREE_ARRAYS)}, flat arrays of one length; got the shapes {shapes}."
            )
        for name, dtype in _TREE_ARRAYS.items():
            held = np.array(getattr(self, name), dtype=dtype)
            held.setflags(write=False)
            object.__setattr__(self, name, held)
        if not np.isin(self.vessel, (ARTERY, VEIN)).all():
            raise ValueError(
                f"A side tree is arterial ({ARTERY}) or venous ({VEIN}); got the types "
                f"{np.unique(self.vessel).tolist()}."
            )
        share = self.sprout_share
        a_number = isinstance(share, Real) and not isinstance(share, (bool, np.bool_))
        if not a_number or not 0.0 <= share < np.inf:
            raise ValueError(
                "The share of the nodes of a side tree that send a tip from their side "
                f"is a finite number of 0 or more; got {share!r}."
            )
        object.__setattr__(self, "sprout_share", float(share))


# ----------------------------------------------------------------------------------
# what the three functions read of what they are given
# ----------------------------------------------------------------------------------
@dataclass(frozen=True)
class _Eye:
    """What the places of a field read of an eye and of the parameters: the parameters
    in force, the key of the eye, its capillary lumen (mm), the centre of its disc and
    the radius of the disc (mm), and for every row of the drawn table the node of the
    drawn vessels of the box that it is, -1 for a row that is none."""

    p: dict[str, Any]
    key: np.uint64
    lumen: float
    disc: tuple[float, float]
    disc_radius: float
    node_of_row: np.ndarray


@dataclass
class _Pathways:
    """Pathways of a field as columns: the name of each, the row of its terminal, its
    vessel type, its kind as the field has it, the place of its terminal, whether it
    is on the nerve head, its flow (mm^3 per second) and where the plan lets its
    collecting venule begin."""

    name: list[int]
    terminal: np.ndarray
    vessel: np.ndarray
    kind: list[str]
    x: np.ndarray
    y: np.ndarray
    on_disc: np.ndarray
    flow: np.ndarray
    begin: np.ndarray

    def of_type(self, vessel: int) -> list[int]:
        """The numbers of the pathways of a vessel type, in their order."""
        return np.flatnonzero(self.vessel == vessel).tolist()


def _in_force(params: dict[str, Any] | None) -> dict[str, Any]:
    """The parameters of the beds in force, or an error for those with which the
    rules of the places say nothing: a length by which something is divided, a lumen
    or a count that is none."""
    p = bed_params.parameters(params)
    above_0 = ("step", "ring_band", "ring_spoke_every", "flow_per_landing")
    lumens = ("lumen_base", "a1", "v1", "v3", "collecting_begins")
    for name in (*above_0, *lumens):
        if not p[name] > 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a number above 0, like "
                f"{bed_params.PARAMS[name]}; got {p[name]}."
            )
    for name in ("twig_reach", "apart", "tip_tie_reach"):
        if p[name] < 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a distance from 0 mm up, "
                f"like {bed_params.PARAMS[name]}; got {p[name]}."
            )
    for name in (
        "arms_icp_feed",
        "arms_icp_drain",
        "arms_dcp_feed",
        "arms_dcp_drain",
        "arms_dcp_foot",
    ):
        count, length = p[name]
        if count < 0 or not length > 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds takes a number of arms from 0 "
                f"up and their length above 0 mm, like {bed_params.PARAMS[name]}; got "
                f"{p[name]}."
            )
    least, most = p["landings"]
    if not 0 <= least <= most:
        raise ValueError(
            "Parameter 'landings' of the capillary beds takes the least and the greatest "
            f"number of landings of a pathway, like {bed_params.PARAMS['landings']}; got "
            f"{p['landings']}."
        )
    narrowest, widest = p["lumen_clip"]
    if not 0.0 < narrowest <= widest:
        raise ValueError(
            "Parameter 'lumen_clip' of the capillary beds takes two factors above 0 of "
            f"which the second is not the smaller, like {bed_params.PARAMS['lumen_clip']}; "
            f"got {p['lumen_clip']}."
        )
    if p["ring_arc_nodes"] < 1:
        raise ValueError(
            "Parameter 'ring_arc_nodes' of the capillary beds is a number of nodes from 1 "
            f"up, like {bed_params.PARAMS['ring_arc_nodes']}; got {p['ring_arc_nodes']}."
        )
    return p


def _eye(
    plan: EyePlan, drawn: Drawn, fields: BedFields, params: dict[str, Any] | None
) -> _Eye:
    """What the places of a field read of what they are given, or an error for what is
    no plan, no drawn vessels and no fields, or not those of one box of one eye."""
    if not isinstance(plan, EyePlan):
        raise ValueError(
            "The places of a field are made of the plan of an eye, a wiring.EyePlan; "
            f"got {type(plan).__name__}."
        )
    if not isinstance(drawn, Drawn):
        raise ValueError(
            "The places of a field are made of the drawn vessels of its box, as "
            f"fields.drawn gives them; got {type(drawn).__name__}."
        )
    if not isinstance(fields, BedFields):
        raise ValueError(
            "The places of a field are made of the fields of its box, a fields.BedFields; "
            f"got {type(fields).__name__}."
        )
    if fields.box != drawn.box:
        raise ValueError(
            f"These drawn vessels were made for the box {drawn.box} and these fields for "
            f"the box {fields.box}: the places of a field are made of those of one box."
        )
    p = _in_force(params)
    rows = len(plan.table)
    at_rows = np.flatnonzero(drawn.row >= 0)
    if len(at_rows) and drawn.row[at_rows].max() >= rows:
        raise ValueError(
            f"These drawn vessels name the row {int(drawn.row.max())} of a drawn table, "
            f"and the drawn table of this plan has {rows} rows: the places of a field are "
            "made of the drawn vessels of the eye of the plan."
        )
    node_of_row = np.full(rows, -1, dtype=np.int64)
    node_of_row[drawn.row[at_rows]] = at_rows
    return _Eye(
        p=p,
        key=tissue.seed_key(plan.seed),
        lumen=_UM * plan.layers.traits["lumen"],
        disc=(float(plan.anat["disc"][0]), float(plan.anat["disc"][1])),
        disc_radius=float(plan.anat["disc_radius"]),
        node_of_row=node_of_row,
    )


def _pathways(plan: EyePlan, eye: _Eye, which: np.ndarray, kinds: list[str]) -> _Pathways:
    """The pathways of the rows ``which`` of the pathways of a plan, as columns, with
    the kinds that a field has given them."""
    table = plan.pathways
    x = table["x"].to_numpy(dtype=float)[which]
    y = table["y"].to_numpy(dtype=float)[which]
    from_disc = np.hypot(x - eye.disc[0], y - eye.disc[1])
    return _Pathways(
        name=table["name"].to_numpy(dtype=np.int64)[which].tolist(),
        terminal=table["terminal"].to_numpy(dtype=np.int64)[which],
        vessel=table["vessel"].to_numpy(dtype=np.int64)[which],
        kind=list(kinds),
        x=x,
        y=y,
        on_disc=from_disc < _ON_THE_NERVE_HEAD * eye.disc_radius,
        flow=table["flow"].to_numpy(dtype=float)[which],
        begin=table[["begin_x", "begin_y"]].to_numpy(dtype=float)[which],
    )


def _pathways_of_the_box(
    plan: EyePlan, fields: BedFields, eye: _Eye
) -> tuple[_Pathways, list[list[int]], list[np.ndarray]]:
    """The pathways of a field: those of the plan whose terminal lies in the built box
    and is a node of its drawn vessels, in the order of the rows of their terminals;
    one on the nerve head has the kind of the superficial bed alone.

    With them, for each, the rows of its twig that are nodes of the box, from the
    terminal upward, and the distance of each along the twig from the terminal: the
    sum of the straight distances from row to row among those rows.
    """
    table = plan.pathways
    terminal = table["terminal"].to_numpy(dtype=np.int64)
    inside = in_box(fields.box, table["x"].to_numpy(dtype=float), table["y"].to_numpy(float))
    here = np.flatnonzero(inside & (eye.node_of_row[terminal] >= 0))
    of_box = _pathways(plan, eye, here, table["kind"].to_numpy()[here].tolist())
    of_box.kind = [_S if on else kind for kind, on in zip(of_box.kind, of_box.on_disc)]

    drawn_table = plan.table
    parent = drawn_table["parent"].to_numpy(dtype=np.int64).tolist()
    on_twig_of = drawn_table["twig"].to_numpy(dtype=np.int64).tolist()
    x = drawn_table["x"].to_numpy(dtype=float)
    y = drawn_table["y"].to_numpy(dtype=float)
    in_the_box = (eye.node_of_row >= 0).tolist()
    twigs, along = [], []
    for end in of_box.terminal.tolist():
        rows = [end]
        while on_twig_of[parent[rows[-1]]] == end:
            rows.append(parent[rows[-1]])
        rows = [row for row in rows if in_the_box[row]]
        twigs.append(rows)
        if len(rows) > 1:
            steps = np.hypot(np.diff(x[rows]), np.diff(y[rows]))
            along.append(np.r_[0.0, np.cumsum(steps)])
        else:
            along.append(np.zeros(1))
    return of_box, twigs, along


def _pathways_given(
    plan: EyePlan, fields: BedFields, eye: _Eye, pathways: dict[int, PathwayPlaces]
) -> tuple[_Pathways, list[PathwayPlaces]]:
    """The pathways that a dictionary of a field names, in the order of the rows of
    their terminals whatever the order of the dictionary: as columns with the kinds
    that the dictionary gives them, and as its entries. Or an error for a dictionary
    that is not of the pathways of this plan in this box."""
    if not isinstance(pathways, dict) or not all(
        isinstance(entry, PathwayPlaces) for entry in pathways.values()
    ):
        raise ValueError(
            "The pathways of a field are given as the dictionary that the places of the "
            "bed above returned: a PathwayPlaces for every pathway, by its name."
        )
    table = plan.pathways
    names = table["name"].to_numpy(dtype=np.int64).tolist()
    vessels = table["vessel"].to_numpy(dtype=np.int64).tolist()
    of_terminal = {
        row: number for number, row in enumerate(table["terminal"].to_numpy().tolist())
    }
    found = []
    for name, entry in pathways.items():
        number = of_terminal.get(entry.terminal, -1)
        if number < 0 or names[number] != name or vessels[number] != entry.vessel:
            raise ValueError(
                f"The pathway {name!r} with its terminal at the row {entry.terminal!r} of "
                "the drawn table is no pathway of this plan: the pathways of a field are "
                "those that the places of its superficial bed returned for the same plan."
            )
        if not isinstance(entry.kind, str) or not set(entry.kind) <= {_S, _I, _D}:
            raise ValueError(
                f"The kind of the pathway {name!r} is {entry.kind!r}: a kind holds the "
                f"letters of the beds that the pathway feeds or drains, of {_S + _I + _D}."
            )
        found.append((number, entry))
    found.sort(key=lambda numbered: numbered[0])
    which = np.array([number for number, _ in found], dtype=np.int64)
    entries = [entry for _, entry in found]
    of_field = _pathways(plan, eye, which, [entry.kind for entry in entries])
    in_the_box = in_box(fields.box, of_field.x, of_field.y)
    in_the_box &= eye.node_of_row[of_field.terminal] >= 0
    if not in_the_box.all():
        stray = int(np.flatnonzero(~in_the_box)[0])
        raise ValueError(
            f"The pathway {of_field.name[stray]!r} has its terminal at "
            f"({of_field.x[stray]:.4f}, {of_field.y[stray]:.4f}) mm, which is no node of "
            f"the drawn vessels in the box {fields.box}: the pathways of a field are "
            "those that the places of its superficial bed returned for the same box."
        )
    return of_field, entries


def _arrivals(arrivals: pd.DataFrame) -> dict[str, np.ndarray]:
    """The ends of the tips that left the bed above, as columns: where each arrives
    and the heading that its tip had; or an error that says what arrivals are."""
    listed = isinstance(arrivals, pd.DataFrame) and all(
        name in arrivals.columns for name in _ARRIVAL_COLUMNS
    )
    columns = {}
    if listed:
        try:
            columns = {
                name: arrivals[name].to_numpy(dtype=float) for name in _ARRIVAL_COLUMNS
            }
        except (TypeError, ValueError):
            listed = False
    if not listed or not all(np.isfinite(column).all() for column in columns.values()):
        raise ValueError(
            "The arrivals of a bed are the ends of the tips that left the bed above, as "
            f"that bed hands them on (Bed.dives): a table with the columns "
            f"{list(_ARRIVAL_COLUMNS)}, finite numbers."
        )
    return columns


# ----------------------------------------------------------------------------------
# the places of a bed while they are made
# ----------------------------------------------------------------------------------
class _PlaceList:
    """The places of one bed while they are made: places, the vessels that are laid
    between them, the tips that leave them and what the first steps of an arm are,
    each in the order in which it is added. :meth:`places` gives them as the growth of
    a bed takes them."""

    def __init__(self, key: np.uint64, step: float) -> None:
        self._key = key
        self._step = step
        self.x: list[float] = []
        self.y: list[float] = []
        self.what: list[int] = []
        self.port: list[bool] = []
        self.node: list[int] = []
        self._links: list[tuple[int, int, float, int, int, int]] = []
        self._tips: list[tuple[int, float, int, int, int]] = []
        self._arms: list[tuple[float, int, int, int]] = []

    def add(self, x: float, y: float, what: int, node: int = -1, port: bool = False) -> int:
        """Add one place and return its number. ``node`` is the node of the drawn
        vessels that the place is, -1 for a place that is none."""
        self.x.append(float(x))
        self.y.append(float(y))
        self.what.append(int(what))
        self.port.append(bool(port))
        self.node.append(int(node))
        return len(self.x) - 1

    def add_all(
        self,
        x: np.ndarray,
        y: np.ndarray,
        what: int | np.ndarray,
        node: np.ndarray | None = None,
        port: bool = False,
    ) -> list[int]:
        """Add places in their order and return their numbers. ``what`` is what all of
        them are to their bed, or one entry for each; ``node`` gives for each the node
        that it is already, of the drawn vessels or of a side tree, and without it they
        are none."""
        first = len(self.x)
        count = len(x)
        self.x += np.asarray(x, dtype=float).tolist()
        self.y += np.asarray(y, dtype=float).tolist()
        self.what += np.broadcast_to(np.asarray(what, dtype=np.int64), (count,)).tolist()
        self.port += [bool(port)] * count
        self.node += [-1] * count if node is None else np.asarray(node).tolist()
        return list(range(first, first + count))

    def link(self, a: int, b: int, radius: float, kind: int, role: int, pathway: int) -> None:
        """Lay a vessel from the place ``a`` to the place ``b``."""
        self._links.append(
            (int(a), int(b), float(radius), int(kind), int(role), int(pathway))
        )

    def tip(
        self, place: int, angle: float, free: int = 0, arm: int = 0, attribute: int = -1
    ) -> None:
        """Let a tip leave a place at an angle: with so many free steps, and with so
        many first steps that are the vessel of the row ``attribute`` of the arms."""
        self._tips.append((int(place), float(angle), int(free), int(arm), int(attribute)))

    def arms(
        self,
        place: int,
        count_and_length: tuple[int, float],
        radius: float,
        kind: int,
        role: int,
        pathway: int,
        number: int,
        away_from: np.ndarray | None = None,
    ) -> None:
        """Let the arms of a pathway leave a place: so many tips of that length whose
        first steps are a vessel of the pathway, with a radius, a kind and a role.

        The first has the direction that the hash of the cell of the place and of
        ``number`` gives, or the direction from ``away_from`` to the place; arm k of n
        has that direction turned by 2 pi k / n and by up to a quarter of a radian to
        either side, and so many arm steps as its length holds steps of growth, one at
        least.
        """
        count, length = count_and_length
        x, y = self.x[place], self.y[place]
        cell_i, cell_j = tissue.cell_names(x, y)
        stream = tissue.STREAMS["place"]
        first = 2 * np.pi * float(tissue.hash01(self._key, stream, cell_i, cell_j, number))
        if away_from is not None:
            first = float(np.arctan2(y - away_from[1], x - away_from[0]))
        self._arms.append((float(radius), int(kind), int(role), int(pathway)))
        attribute = len(self._arms) - 1
        steps = max(1, int(round(length / self._step)))
        for k in range(count):
            turn = float(tissue.hash01(self._key, stream, cell_i, cell_j, number, k + 1))
            angle = first + 2 * np.pi * k / count + _ARM_SPREAD * (turn - 0.5)
            self.tip(place, angle, 0, steps, attribute)

    def places(self) -> Places:
        """The places as the growth of a bed takes them."""
        links = list(zip(*self._links)) or [[]] * 6
        tips = list(zip(*self._tips)) or [[]] * 5
        arms = list(zip(*self._arms)) or [[]] * 4
        whole, real = np.int64, np.float64
        return Places(
            xy=np.column_stack(
                [np.array(self.x, dtype=float), np.array(self.y, dtype=float)]
            ).reshape(-1, 2),
            what=np.array(self.what, dtype=np.int8),
            port=np.array(self.port, dtype=bool),
            node=np.array(self.node, dtype=np.int64),
            links=pd.DataFrame(
                {
                    "a": np.array(links[0], dtype=whole),
                    "b": np.array(links[1], dtype=whole),
                    "radius": np.array(links[2], dtype=real),
                    "kind": np.array(links[3], dtype=whole),
                    "role": np.array(links[4], dtype=whole),
                    "pathway": np.array(links[5], dtype=whole),
                }
            ),
            tips=pd.DataFrame(
                {
                    "place": np.array(tips[0], dtype=whole),
                    "angle": np.array(tips[1], dtype=real),
                    "free": np.array(tips[2], dtype=whole),
                    "arm": np.array(tips[3], dtype=whole),
                    "attribute": np.array(tips[4], dtype=whole),
                }
            ),
            arms=pd.DataFrame(
                {
                    "radius": np.array(arms[0], dtype=real),
                    "kind": np.array(arms[1], dtype=whole),
                    "role": np.array(arms[2], dtype=whole),
                    "pathway": np.array(arms[3], dtype=whole),
                }
            ),
        )


def _beside(
    key: np.uint64, x: np.ndarray, y: np.ndarray, point: int
) -> tuple[np.ndarray, np.ndarray]:
    """Point ``point`` of pathways with their terminals at ``x``, ``y``: 14 um from the
    terminal, in the direction that a hash of the 1 um cell of the terminal and of the
    number of the point gives."""
    cell_i, cell_j = tissue.cell_names(x, y)
    draw = tissue.hash01(key, tissue.STREAMS["place"], cell_i, cell_j, _POINT_DRAW + point)
    angle = 2 * np.pi * draw
    return x + _BESIDE * np.cos(angle), y + _BESIDE * np.sin(angle)


# ----------------------------------------------------------------------------------
# the superficial bed
# ----------------------------------------------------------------------------------
def _twig_rows(rows: list[int], along: np.ndarray, reach: float) -> list[int]:
    """The rows of a twig within ``reach`` mm along it from its terminal."""
    return [row for row, far in zip(rows, along) if far <= reach]


def _kept_apart(
    kept: list[list[int]],
    givers: list[int],
    takers: list[int],
    x: np.ndarray,
    y: np.ndarray,
    apart: float,
) -> None:
    """Take out of the rows of the pathways ``givers`` those that lie within ``apart``
    of a row of the pathways ``takers``; a pathway that would lose all its rows keeps
    the one farthest from its terminal. ``kept`` holds the rows of every pathway, and
    ``x`` and ``y`` the place of every row of the drawn table."""
    others = np.array([row for taker in takers for row in kept[taker]], dtype=np.int64)
    if len(others) == 0:
        return
    tree = cKDTree(np.column_stack([x[others], y[others]]))
    for giver in givers:
        rows = kept[giver]
        if not rows:
            continue
        distance, _ = tree.query(np.column_stack([x[rows], y[rows]]))
        stay = [row for row, far in zip(rows, distance) if far > apart]
        kept[giver] = stay if stay else rows[-1:]


def _towards_the_root(drawn: Drawn) -> tuple[np.ndarray, np.ndarray]:
    """The direction of the drawn vessel at every node, towards its root: the unit
    vector of the sum of the unit vectors of all pieces that end at the node, each
    from the side of its row to the side of the parent."""
    along_x, along_y = np.zeros(len(drawn.x)), np.zeros(len(drawn.x))
    if len(drawn.a):
        to_x = drawn.x[drawn.b] - drawn.x[drawn.a]
        to_y = drawn.y[drawn.b] - drawn.y[drawn.a]
        long = np.maximum(np.hypot(to_x, to_y), 1e-12)
        for ends in (drawn.a, drawn.b):
            np.add.at(along_x, ends, to_x / long)
            np.add.at(along_y, ends, to_y / long)
        size = np.maximum(np.hypot(along_x, along_y), 1e-12)
        along_x, along_y = along_x / size, along_y / size
    return along_x, along_y


def _tips_of_a_place(
    listed: _PlaceList,
    places: list[int],
    nodes: np.ndarray,
    count: int,
    drawn: Drawn,
    eye: _Eye,
    towards_the_root: tuple[np.ndarray, np.ndarray],
    at_a_terminal: np.ndarray,
) -> None:
    """Let ``count`` tips leave each of the ``places`` on the drawn ``nodes``: to the
    two sides of the vessel, and forward at a terminal.

    With beta the direction of the vessel at the node towards its root, tip k leaves
    at beta + 180 + s (25 + 30 u) degrees at a terminal and at beta + s (75 + 30 u)
    degrees elsewhere, u and the side s by hashes of the 1 um cell of the node. Its
    free steps are those of the sleeve number of the node and of the margin before a
    drawn vessel, and two more.
    """
    p, stream = eye.p, tissue.STREAMS["place"]
    beta = np.arctan2(towards_the_root[1][nodes], towards_the_root[0][nodes])
    cell_i, cell_j = tissue.cell_names(drawn.x[nodes], drawn.y[nodes])
    free = np.ceil((drawn.sleeve[nodes] + p["vessel_band"]) / p["step"]).astype(np.int64)
    free = free + _FREE_STEPS_MORE
    first_side = tissue.hash01(eye.key, stream, cell_i, cell_j, _SIDE_DRAW) < 0.5
    forward = at_a_terminal[nodes]
    angles = []
    for k in range(count):
        share = tissue.hash01(eye.key, stream, cell_i, cell_j, _TIP_DRAW + k)
        side = np.where((k % 2 == 0) == first_side, 1.0, -1.0)
        angles.append(
            np.where(
                forward,
                beta + np.pi + side * np.deg2rad(_AT_A_TERMINAL_DEG + _OVER_DEG * share),
                beta + side * np.deg2rad(_ELSEWHERE_DEG + _OVER_DEG * share),
            )
        )
    for number, place in enumerate(places):
        for k in range(count):
            listed.tip(place, angles[k][number], free[number])


def _lay_the_ring(listed: _PlaceList, fields: BedFields, eye: _Eye) -> None:
    """Lay the chain of the terminal ring on the declared outline of the avascular
    zone, and let the tips leave it that a hash of its nodes names.

    Node k of n stands in the direction -pi + 2 pi (k + 0.5) / n, ``ring_offset``
    outside the outline, n being the perimeter of the polygon of the outline over the
    step of growth, 24 at least. The nodes in the built box widened by 0.07 mm are
    places; between two neighbours that both stand runs a capillary of the ring, from
    node k to node k + 1, and every ``ring_arc_nodes`` nodes share one lumen.
    """
    p, key, stream = eye.p, eye.key, tissue.STREAMS["ring"]
    outline = fields.outline
    around = np.hypot(*(outline - np.roll(outline, 1, axis=0)).T).sum()
    count = max(_FEWEST_RING_NODES, int(round(float(around / p["step"]))))
    number = np.arange(count)
    theta = -np.pi + 2 * np.pi * (number + 0.5) / count
    radius = fields.edge_radius(_SUPERFICIAL, theta) + p["ring_offset"]
    x, y = radius * np.cos(theta), radius * np.sin(theta)
    there = in_box(fields.box, x, y, _RING_BEYOND_THE_BOX)
    place = np.full(count, -1, dtype=np.int64)
    place[there] = listed.add_all(x[there], y[there], _PASSING, port=True)
    own = np.exp(
        p["vessel_lumen_sd"] * tissue.hash_normal(key, stream, number // p["ring_arc_nodes"])
    )
    lumen = 0.5 * eye.lumen * p["lumen_base"] * np.clip(own, *p["lumen_clip"])
    for k in np.flatnonzero(there & np.roll(there, -1)).tolist():
        after = (k + 1) % count
        listed.link(place[k], place[after], lumen[k], _CAPILLARY, _TERMINAL_RING, -1)
    leaves = (
        tissue.hash01(key, stream, number, _SPOKE_DRAW) < p["step"] / p["ring_spoke_every"]
    )
    least, most = p["ring_spoke_lean_deg"]
    for k in np.flatnonzero(there & leaves).tolist():
        side = 1.0 if float(tissue.hash01(key, stream, k, _SPOKE_SIDE_DRAW)) < 0.5 else -1.0
        share = float(tissue.hash01(key, stream, k, _SPOKE_LEAN_DRAW))
        lean = side * np.deg2rad(least + (most - least) * share)
        listed.tip(place[k], float(theta[k] + lean), _FREE_STEPS_OF_A_SPOKE)


def _side_tree_places(listed: _PlaceList, trees: SideTrees, fields: BedFields) -> None:
    """Add the nodes of the side trees of a box as places, and let their tips leave.

    A tree node that lies strictly inside the box on which the beds are grown and in no
    sleeve is a place, feeding on an arterial tree and draining on a venous one, a port
    and the node of the graph that the tree node is; in the order of the nodes. With
    the heading of the piece that ends at a node, a leaf sends two tips, at the heading
    plus 25 + 30 u1 degrees and at the heading less 25 + 30 u2 degrees, in that order;
    and with the share ``sprout_share`` a node that is no leaf sends one, at 75 + 30 u2
    degrees to the side that u1 names, after the tips of all leaves. u1, u2 and the
    chance of a side tip are hashes of the name of the node. Every such tip has two
    free steps.
    """
    x, y = trees.x, trees.y
    if len(x) == 0:
        return
    x0, x1, y0, y1 = fields.padded_box
    there = (x > x0) & (x < x1) & (y > y0) & (y < y1)
    there &= ~fields.in_sleeve(x, y)
    mine = np.flatnonzero(there)
    place = np.full(len(x), -1, dtype=np.int64)
    what = np.where(trees.vessel[mine] == ARTERY, _FEEDING, _DRAINING)
    place[mine] = listed.add_all(x[mine], y[mine], what, trees.node[mine], port=True)
    heading = np.arctan2(y - trees.from_y, x - trees.from_x)
    stream = tissue.STREAMS["side_tree_tip"]
    one = tissue.hash01(trees.name, stream, _ONE_SIDE_DRAW)
    other = tissue.hash01(trees.name, stream, _OTHER_SIDE_DRAW)
    chance = tissue.hash01(trees.name, stream, _SPROUT_DRAW)
    for t in np.flatnonzero(there & trees.leaf).tolist():
        for side, share in ((1.0, one[t]), (-1.0, other[t])):
            angle = heading[t] + side * np.deg2rad(_AT_A_TERMINAL_DEG + _OVER_DEG * share)
            listed.tip(place[t], angle, _FREE_STEPS_OF_A_TREE_TIP)
    for t in np.flatnonzero(there & ~trees.leaf & (chance < trees.sprout_share)).tolist():
        side = 1.0 if one[t] < 0.5 else -1.0
        angle = heading[t] + side * np.deg2rad(_ELSEWHERE_DEG + _OVER_DEG * other[t])
        listed.tip(place[t], angle, _FREE_STEPS_OF_A_TREE_TIP)


@whatever_numpy_reports
def superficial_pathways(plan: EyePlan) -> np.ndarray:
    """Which pathways of a plan have a part in the superficial bed of a field that holds
    their terminal (bool, one per row of ``plan.pathways``, in their order): those whose
    kind holds S, and those whose terminal lies on the nerve head, within 1.02 disc
    radii of the centre of the disc, where a field gives every pathway the kind of the
    superficial bed alone."""
    if not isinstance(plan, EyePlan):
        raise ValueError(
            "The pathways of an eye are those of its plan, a wiring.EyePlan; got "
            f"{type(plan).__name__}."
        )
    table = plan.pathways
    disc_x, disc_y = float(plan.anat["disc"][0]), float(plan.anat["disc"][1])
    from_disc = np.hypot(
        table["x"].to_numpy(dtype=float) - disc_x, table["y"].to_numpy(dtype=float) - disc_y
    )
    on_disc = from_disc < _ON_THE_NERVE_HEAD * float(plan.anat["disc_radius"])
    by_kind = np.array([_S in str(kind) for kind in table["kind"].to_numpy()], dtype=bool)
    return by_kind | on_disc


@whatever_numpy_reports
def superficial_places(
    plan: EyePlan,
    drawn: Drawn,
    fields: BedFields,
    params: dict[str, Any],
    trees: SideTrees | None = None,
) -> tuple[Places, dict[int, PathwayPlaces]]:
    """The places of the superficial bed of a field, and the pathways of the field.

    ``plan`` is the plan of the eye, ``drawn`` the drawn vessels of the built box and
    ``fields`` the fields of that box; ``params`` are the parameters of the beds in
    force, or overrides of ``bed_params.PARAMS``. ``trees`` are the side trees of the
    eye in the box, for a field that is built with them (:class:`SideTrees`); without
    them the places are those of a field without side trees. The second result has, by
    the name of the pathway and in the order of the rows of the terminals, every
    pathway of the field with the rows at which its twig meets the bed
    (:class:`PathwayPlaces`); it is the same with and without side trees.

    The places, in this order; every one is a port, and a place on a drawn vessel is
    the node of ``drawn`` that ``Places.node`` names:

    1. *On twigs.* Of a pathway whose kind holds S: the rows of its twig within
       ``twig_reach`` along the twig from the terminal. A feeding row within ``apart``
       of a draining row goes, but a pathway keeps its row farthest from the terminal;
       then the same for the draining rows against the feeding rows that are left.
       Then, from the terminal upward, a row stays when it lies at least 0.8 over the
       root of the points of the bed per mm^2 at the terminal (``points`` x density x
       fall^2 x fill-in, 1 at least) from the last row that stayed. The rows that are
       left and lie in no sleeve are places, the draining ones in the order of the
       rows and then the feeding ones, each with two tips to the two sides of the
       twig, forward at a terminal.
    2. *Veins that take capillaries directly.* A node of a drawn vein of
       ``vein_strip_from_um`` and more whose lower wall lies less than 5 um above the
       sheet and that lies in no sleeve is a draining place with one tip, with the
       share ``spare_drains`` times the root of fall^2 x fill-in; in the order of the
       nodes.
    3. *Thin twigs.* Of a pathway whose kind holds S and whose twig has two rows or
       more in the box: every node on the twig below its topmost row there, within
       ``twig_reach`` of the terminal in a straight line, thinner than
       ``twig_ports_under_um``, in no sleeve and not yet a place, is a place without a
       tip, feeding on an arterial twig and draining on a venous one.
    4. *Twigs at the avascular zone* (where the box applies the rules of the fovea):
       every such node of the twig of any pathway that lies less than
       ``ring_twig_reach`` outside the margin of the zone, likewise.
    5. *The terminal ring* (there too): the nodes of its chain in the box widened by
       0.07 mm, passing places that no drawn node is, with the capillaries of the
       ring between neighbours and the tips that leave the ring outward: one per
       ``ring_spoke_every`` of ring, ``ring_spoke_lean_deg`` off the direction from
       the fovea to either side, with one free step.
    6. *Side trees* (where ``trees`` are given): every tree node that lies strictly
       inside the box on which the beds are grown and in no sleeve, in the order of
       the nodes, feeding on an arterial tree and draining on a venous one; it is the
       node of the graph that ``trees.node`` names. A leaf of the eye, a node without
       a child in the forest, sends two tips, 25 to 55 degrees to either side of the
       heading of its piece; with the share ``trees.sprout_share`` a node that is no
       leaf sends one, 75 to 105 degrees to one side; each has two free steps. With
       side trees the places of 1 send no tip: the trees leave the twigs in their
       place. The places of 1 to 5 are those of a field without side trees, in their
       order, and so are their other tips; the tips of the leaves stand after them,
       and then those of the sides.

    Two limits are those of the generator with which the pattern was built and
    measured, and are kept. Places can stand at one point: a node of a venous twig of
    ``vein_strip_from_um`` and more can be listed by 1, with two tips, and again by 2,
    with one; and where an artery and a vein of the drawn table cross, a node of each
    can be a place, which happens with every row drawn. A capillary that comes to such
    a point joins the place that is listed first. And the distance along a twig is
    summed from row to row over the rows that are nodes of the box, so a twig that
    leaves the box and comes back is measured straight across what lies outside.
    """
    eye = _eye(plan, drawn, fields, params)
    if trees is not None and not isinstance(trees, SideTrees):
        raise ValueError(
            "The side trees of a field are given to the places of its superficial bed as "
            f"a places.SideTrees, or not at all; got {type(trees).__name__}."
        )
    p, key, layers = eye.p, eye.key, plan.layers
    row_x = plan.table["x"].to_numpy(dtype=float)
    row_y = plan.table["y"].to_numpy(dtype=float)
    of_box, twigs, along = _pathways_of_the_box(plan, fields, eye)
    count = len(of_box.name)
    feeding, draining = of_box.of_type(ARTERY), of_box.of_type(VEIN)
    # with side trees the rows of the twigs are places and send no tip
    tips_on_a_twig = _TIPS_ON_A_TWIG if trees is None else 0

    # the rows at which the twigs meet the bed
    kept = [
        _twig_rows(twigs[k], along[k], p["twig_reach"]) if _S in of_box.kind[k] else []
        for k in range(count)
    ]
    _kept_apart(kept, feeding, draining, row_x, row_y, p["apart"])
    _kept_apart(kept, draining, feeding, row_x, row_y, p["apart"])
    per_area = p["points"] * layers.traits["density"] * layers.traits["density_bed_1"]
    whole = np.zeros(0)
    if count:
        whole = layers.fall(_SUPERFICIAL, of_box.x, of_box.y) ** 2 * layers.filled(
            _SUPERFICIAL, of_box.x, of_box.y
        )
    for k in range(count):
        rows = kept[k]
        if len(rows) > 1:
            gap = 0.8 / np.sqrt(max(per_area * float(whole[k]), 1.0))
            stay = [rows[0]]
            for row in rows[1:]:
                last = stay[-1]
                if np.hypot(row_x[row] - row_x[last], row_y[row] - row_y[last]) >= gap:
                    stay.append(row)
            kept[k] = stay

    nodes = len(drawn.x)
    in_sleeve = fields.in_sleeve(drawn.x, drawn.y) if nodes else np.zeros(0, dtype=bool)
    towards_the_root = _towards_the_root(drawn)
    children = plan.table["children"].to_numpy(dtype=np.int64)
    at_a_terminal = (drawn.row >= 0) & (children[np.maximum(drawn.row, 0)] == 0)
    listed = _PlaceList(key, p["step"])

    def with_tips(at: np.ndarray, what: int, tips: int) -> None:
        """Make places with tips of the drawn nodes ``at``."""
        places = listed.add_all(drawn.x[at], drawn.y[at], what, at, port=True)
        _tips_of_a_place(
            listed, places, at, tips, drawn, eye, towards_the_root, at_a_terminal
        )

    for what, members in ((_DRAINING, draining), (_FEEDING, feeding)):
        rows = np.unique(np.array([row for k in members for row in kept[k]], dtype=np.int64))
        at = eye.node_of_row[rows]
        with_tips(at[~in_sleeve[at]], what, tips_on_a_twig)

    # veins that take capillaries directly
    wide = np.flatnonzero(drawn.vtype == VEIN)
    wide = wide[2e3 * drawn.radius[wide] >= p["vein_strip_from_um"]]
    if len(wide):
        sheet = layers.bed_depth(_SUPERFICIAL, drawn.x[wide], drawn.y[wide])
        wide = wide[sheet - (drawn.depth[wide] + drawn.radius[wide]) < _IN_THE_SHEET]
    if len(wide):
        at_x, at_y = drawn.x[wide], drawn.y[wide]
        cell_i, cell_j = tissue.cell_names(at_x, at_y)
        share = p["spare_drains"] * np.sqrt(
            layers.fall(_SUPERFICIAL, at_x, at_y) ** 2
            * layers.filled(_SUPERFICIAL, at_x, at_y)
        )
        draw = tissue.hash01(key, tissue.STREAMS["place"], cell_i, cell_j, _VEIN_DRAW)
        wide = wide[draw < share]
        with_tips(wide[~in_sleeve[wide]], _DRAINING, 1)

    # thin twigs, and twigs at the avascular zone: places without a tip
    taken = set(listed.node)
    by_segment = np.argsort(drawn.segment, kind="stable")
    segments = drawn.segment[by_segment]

    def on_the_segments(rows: list[int]) -> np.ndarray:
        """The nodes at the lower ends of the pieces on the segments of rows."""
        first = np.searchsorted(segments, rows, side="left")
        last = np.searchsorted(segments, rows, side="right")
        pieces = [by_segment[lower:upper] for lower, upper in zip(first, last)]
        return np.unique(drawn.a[np.concatenate(pieces)]) if pieces else np.zeros(0, np.int64)

    def without_tips(at: np.ndarray, vessel: np.ndarray) -> None:
        """Make places of the drawn nodes ``at`` that are none yet."""
        for node, vtype in zip(at.tolist(), vessel.tolist()):
            if node not in taken:
                taken.add(node)
                what = _DRAINING if vtype == VEIN else _FEEDING
                listed.add(drawn.x[node], drawn.y[node], what, node, port=True)

    for k in range(count):
        if _S not in of_box.kind[k] or len(twigs[k]) < 2:
            continue
        on = on_the_segments(twigs[k][:-1])
        near = (
            np.hypot(drawn.x[on] - of_box.x[k], drawn.y[on] - of_box.y[k]) <= p["twig_reach"]
        )
        thin = 2e3 * drawn.radius[on] < p["twig_ports_under_um"]
        on = on[near & thin & ~in_sleeve[on]]
        without_tips(on, np.full(len(on), of_box.vessel[k]))
    if fields.near_fovea:
        below_the_topmost = sorted({row for rows in twigs for row in rows[:-1]})
        on = on_the_segments(below_the_topmost)
        band = p["ring_band"]
        limit = fields.edge_radius(_SUPERFICIAL, np.arctan2(drawn.y[on], drawn.x[on]))
        in_margin = (
            limit + p["ring_shift"] * band - np.hypot(drawn.x[on], drawn.y[on])
        ) / band
        on = on[(in_margin > -p["ring_twig_reach"] / band) & ~in_sleeve[on]]
        without_tips(on, drawn.vtype[on])
        _lay_the_ring(listed, fields, eye)
    if trees is not None:
        _side_tree_places(listed, trees, fields)

    found = {
        name: PathwayPlaces(
            terminal=int(of_box.terminal[k]),
            vessel=int(of_box.vessel[k]),
            kind=of_box.kind[k],
            on_twig=tuple(int(row) for row in kept[k]),
        )
        for k, name in enumerate(of_box.name)
    }
    return listed.places(), found


# ----------------------------------------------------------------------------------
# the intermediate and the deep bed
# ----------------------------------------------------------------------------------
def _take_arrivals(listed: _PlaceList, arrivals: dict[str, np.ndarray], what: int) -> None:
    """Make a place of every end of a tip that left the bed above, each with one tip
    along the heading that the tip had."""
    places = listed.add_all(arrivals["x"], arrivals["y"], what)
    heading = np.arctan2(arrivals["hy"], arrivals["hx"])
    for place, angle in zip(places, heading.tolist()):
        listed.tip(place, angle)


def _intermediate_bed_is_at(
    plan: EyePlan, fields: BedFields, x: np.ndarray, y: np.ndarray
) -> np.ndarray:
    """Whether the intermediate bed is at places (bool): off the nerve head, not
    inside its inner edge and 0.02 mm, and where the square of its fall is above
    0.04."""
    if len(x) == 0:
        return np.zeros(0, dtype=bool)
    falls = plan.layers.fall(_INTERMEDIATE, x, y) ** 2 > _LEAST_FALL_SQUARED
    return fields.exists(_INTERMEDIATE, x, y, _INTERMEDIATE_MARGIN) & falls


def _hubs(
    of_field: _Pathways, arterial: list[int], drains: np.ndarray, key: np.uint64, apart: float
) -> tuple[np.ndarray, list[np.ndarray | None]]:
    """Where the hub of every pathway lies ((n, 2), mm), and for each of the pathways
    ``arterial`` the draining place of the intermediate bed that its hub keeps away
    from, None for none.

    The hub lies at point 6 of the pathway. But where one of the draining places
    ``drains`` lies within one and a half times ``apart`` of the terminal of an
    arterial pathway, at the distance d, the hub lies ``apart`` - d / 2 from the
    terminal on the side away from that place.
    """
    at_x, at_y = _beside(key, of_field.x, of_field.y, _HUB_POINT)
    hubs = np.column_stack([at_x, at_y])
    nearest: list[np.ndarray | None] = [None] * len(hubs)
    if len(drains) == 0:
        return hubs, nearest
    tree = cKDTree(drains)
    for k in arterial:
        terminal = np.array([of_field.x[k], of_field.y[k]])
        distance, which = tree.query(terminal)
        if distance < _HUB_NEAR * apart:
            nearest[k] = drains[which]
            away = terminal - drains[which]
            if distance > _NO_LENGTH:
                away = away / max(np.hypot(*away), _NO_LENGTH)
            else:
                away = np.array([1.0, 0.0])
            hubs[k] = terminal + (apart - _HUB_SHARE * distance) * away
    return hubs, nearest


@whatever_numpy_reports
def intermediate_places(
    plan: EyePlan,
    drawn: Drawn,
    fields: BedFields,
    arrivals: pd.DataFrame,
    pathways: dict[int, PathwayPlaces],
    params: dict[str, Any],
) -> tuple[Places, dict[int, PathwayPlaces]]:
    """The places of the intermediate bed of a field, and the pathways of the field
    with what each has in that bed.

    ``plan``, ``drawn``, ``fields`` and ``params`` are those that the places of the
    superficial bed were made of, and ``pathways`` what that call returned.
    ``arrivals`` are the ends of the tips that left the superficial bed, as that bed
    hands them on (``Bed.dives``: x, y and the heading hx, hy). The second result is
    ``pathways`` with the kind that this bed gives a pathway and with ``venule`` and
    ``hub`` filled in. The pathways are gone through, and returned, in the order of
    the rows of their terminals, whatever the order of the dictionary.

    The places, in this order; none is a port:

    1. *Arrivals.* Every end of a tip that left the superficial bed is a passing
       place with one tip along the heading that the tip had: place k is arrival k.
    2. *Venules.* The bed is at a place that lies farther than 1.03 disc radii from
       the centre of the disc, not inside the inner edge of the bed and 0.02 mm, and
       where the square of the fall of the bed is above 0.04. A venous pathway whose
       kind holds I, off the nerve head and farther than ``foveal_reach`` (its second
       number, of the layer model) from the fovea, at whose point 1 the bed is not,
       drains the deep bed instead: its kind becomes ``"D"``, or ``"SD"`` if it held
       S. A venous pathway whose kind holds I then and at whose point 1 the bed is
       has a draining place there, with the arms ``arms_icp_drain``: venules of the
       bed of ``v1`` capillary lumens.
    3. *Hubs.* An arterial pathway has its hub at its point 6; but where a draining
       place of item 2 lies within one and a half times ``apart`` of its terminal, at
       the distance d, the hub lies ``apart`` - d / 2 from the terminal on the side
       away from that place. Off the nerve head and where the bed is at the hub, the
       hub is a feeding place with the arms ``arms_icp_feed``, the first away from
       that draining place: arterioles of the bed of ``a1`` capillary lumens.
    """
    eye = _eye(plan, drawn, fields, params)
    p, key = eye.p, eye.key
    of_field, entries = _pathways_given(plan, fields, eye, pathways)
    reaching = _arrivals(arrivals)
    count = len(of_field.name)
    venous, arterial = of_field.of_type(VEIN), of_field.of_type(ARTERY)
    listed = _PlaceList(key, p["step"])
    _take_arrivals(listed, reaching, _PASSING)

    at_x, at_y = _beside(key, of_field.x, of_field.y, _VENULE_POINT)
    bed_is_there = _intermediate_bed_is_at(plan, fields, at_x, at_y)
    foveal_reach = plan.layers.params["foveal_reach"][1]
    far = np.hypot(of_field.x, of_field.y) > foveal_reach
    kinds = of_field.kind
    for k in venous:
        beyond_the_bed = not of_field.on_disc[k] and not bed_is_there[k] and far[k]
        if _I in kinds[k] and beyond_the_bed:
            kinds[k] = (_S if _S in kinds[k] else "") + _D
    venule = [-1] * count
    draining = [k for k in venous if _I in kinds[k] and bed_is_there[k]]
    drains = np.column_stack([at_x[draining], at_y[draining]])
    for k in draining:
        venule[k] = listed.add(at_x[k], at_y[k], _DRAINING)
        listed.arms(
            venule[k],
            p["arms_icp_drain"],
            0.5 * eye.lumen * p["v1"],
            VEIN,
            _VENULE_OF_A_BED,
            of_field.name[k],
            _VENULE_ARMS,
        )

    hubs, nearest = _hubs(of_field, arterial, drains, key, p["apart"])
    bed_is_there = _intermediate_bed_is_at(plan, fields, hubs[:, 0], hubs[:, 1])
    hub = [-1] * count
    for k in arterial:
        if of_field.on_disc[k] or not bed_is_there[k]:
            continue
        hub[k] = listed.add(hubs[k, 0], hubs[k, 1], _FEEDING)
        listed.arms(
            hub[k],
            p["arms_icp_feed"],
            0.5 * eye.lumen * p["a1"],
            ARTERY,
            _ARTERIOLE_OF_A_BED,
            of_field.name[k],
            _HUB_ARMS,
            nearest[k],
        )

    found = {
        name: dataclasses.replace(entry, kind=kinds[k], venule=venule[k], hub=hub[k])
        for k, (name, entry) in enumerate(zip(of_field.name, entries))
    }
    return listed.places(), found


def _lay_a_collecting_venule(
    listed: _PlaceList,
    eye: _Eye,
    begin: np.ndarray,
    foot: np.ndarray,
    pathway: int,
) -> tuple[list[int], float]:
    """Lay the collecting venule of a pathway from where it begins to the foot of its
    ascent, with the arms at its two ends, and return its places and its swirl
    (radians).

    The venule is a chain of draining places, one per step of growth of its length
    and one more, on a line that bows sideways by up to 0.12 of its length; a venule
    without a length is one place. Between neighbours runs a collecting venule towards
    the foot, whose radius rises in equal steps from ``collecting_begins`` times that
    at the foot. Arms leave the beginning away from the foot, and the foot away from
    the beginning.
    """
    p, key, step = eye.p, eye.key, eye.p["step"]
    span = np.hypot(*(foot - begin))
    has_length = span > _NO_LENGTH
    count = max(1, int(np.ceil(span / step))) if has_length else 0
    cell_i, cell_j = tissue.cell_names(begin[0], begin[1])
    share = np.linspace(0.0, 1.0, count + 1)[:, None]
    draw = float(tissue.hash01(key, tissue.STREAMS["collecting"], cell_i, cell_j, _BOW_DRAW))
    bow = _BOW * span * (2 * draw - 1.0)
    sideways = np.array([-(foot - begin)[1], (foot - begin)[0]]) / max(span, 1e-9)
    course = begin + share * (foot - begin) + bow * np.sin(np.pi * share) * sideways
    places = [listed.add(at[0], at[1], _DRAINING) for at in course]
    at_the_foot = 0.5 * eye.lumen * p["v3"]
    radius = np.linspace(p["collecting_begins"] * at_the_foot, at_the_foot, max(count, 1))
    for k in range(count):
        listed.link(places[k], places[k + 1], radius[k], VEIN, _COLLECTING_VENULE, pathway)
    venule = (0.5 * eye.lumen * p["v1"], VEIN, _VENULE_OF_A_BED, pathway)
    listed.arms(
        places[0], p["arms_dcp_drain"], *venule, _BEGIN_ARMS, foot if has_length else None
    )
    if has_length and p["arms_dcp_foot"][0] > 0:
        listed.arms(places[-1], p["arms_dcp_foot"], *venule, _FOOT_ARMS, begin)
    turn = float(tissue.hash01(key, tissue.STREAMS["swirl"], cell_i, cell_j))
    return places, float(np.deg2rad(p["swirl_deg"]) * (2 * turn - 1.0))


def _landings(
    fields: BedFields,
    eye: _Eye,
    origin: np.ndarray,
    flow: float,
    drains: np.ndarray,
    tree: cKDTree,
) -> list[np.ndarray]:
    """Where an arterial pathway lands in the deep bed, in the order in which the
    places are taken.

    Candidates are the points 0.06 and 0.11 mm from ``origin`` in eight directions at
    which the deep bed is, with a margin of 0.02 mm. They are gone through in the
    order of falling distance from the nearest of the draining places ``drains`` plus
    0.02 times a hash of the cell of the candidate, of equal ones the first; one is
    taken when it lies farther than ``apart`` from every draining place and farther
    than 0.08 mm from those taken, until the pathway has as many as its flow asks.
    """
    p = eye.p
    turns = np.linspace(0, 2 * np.pi, _LANDING_DIRECTIONS + 1)[:-1]
    about = np.array(
        [[far * np.cos(turn), far * np.sin(turn)] for far in _LANDING_RINGS for turn in turns]
    )
    candidates = origin + about
    bed_is_there = fields.exists(_DEEP, candidates[:, 0], candidates[:, 1], _LANDING_MARGIN)
    candidates = candidates[bed_is_there]
    if len(candidates) == 0:
        return []
    distance, _ = tree.query(candidates)
    least, most = p["landings"]
    wanted = int(np.clip(1 + flow // p["flow_per_landing"], least, most))
    if wanted < 1:
        return []
    cell_i, cell_j = tissue.cell_names(candidates[:, 0], candidates[:, 1])
    rank = tissue.hash01(eye.key, tissue.STREAMS["place"], cell_i, cell_j, _LANDING_DRAW)
    taken: list[np.ndarray] = []
    for k in np.argsort(-distance - _LANDING_RANK * rank, kind="stable"):
        clear = all(np.hypot(*(candidates[k] - other)) > _LANDINGS_APART for other in taken)
        if distance[k] > p["apart"] and clear:
            taken.append(candidates[k])
        if len(taken) == wanted:
            break
    return taken


@whatever_numpy_reports
def deep_places(
    plan: EyePlan,
    drawn: Drawn,
    fields: BedFields,
    arrivals: pd.DataFrame,
    pathways: dict[int, PathwayPlaces],
    params: dict[str, Any],
) -> tuple[Places, dict[int, PathwayPlaces]]:
    """The places of the deep bed of a field, and the pathways of the field with what
    each has in that bed. It also tells the fields of the box where the deep bed is
    drained (``fields.set_collecting``), so that the axis of that bed can be read.

    ``plan``, ``drawn``, ``fields`` and ``params`` are those that the places of the
    beds above were made of, and ``pathways`` what the places of the intermediate bed
    returned. ``arrivals`` are the ends of the tips that left the intermediate bed
    (``Bed.dives``). The second result is ``pathways`` with ``begin``, ``foot`` and
    ``landings`` filled in, in the order of the rows of the terminals.

    The deep bed is at a place, with a margin, where the place lies farther than 1.03
    disc radii from the centre of the disc and not inside the inner edge of the bed
    and the margin. The places, in this order; none is a port:

    1. *Arrivals.* Every end of a tip that left the intermediate bed is a feeding
       place with one tip along the heading that the tip had: place k is arrival k.
    2. *Collecting venules.* A venous pathway whose kind holds D, and at whose
       beginning of the plan the bed is with the margin 0.03 mm, has a collecting
       venule in the plane of the bed, from that beginning to its foot: its point 2
       where the bed is, and else the beginning itself. The venule is a chain of
       draining places with collecting venules of ``v3`` capillary lumens at the
       foot between them, and with the arms ``arms_dcp_drain`` at its beginning and
       ``arms_dcp_foot`` at its foot: venules of the bed of ``v1`` lumens.
    3. *Landings.* An arterial pathway off the nerve head, in a box that holds a
       draining place of the bed, lands at the least number of ``landings`` and at
       one place more for every ``flow_per_landing`` of its flow, up to the greatest:
       at points about its hub, or about its point 6 where the hub is no place, far
       from the draining places. Each is a feeding place with the arms
       ``arms_dcp_feed``, the first away from the nearest draining place: arterioles
       of the bed of ``a1`` lumens.
    """
    eye = _eye(plan, drawn, fields, params)
    p, key = eye.p, eye.key
    of_field, entries = _pathways_given(plan, fields, eye, pathways)
    reaching = _arrivals(arrivals)
    count = len(of_field.name)
    venous, arterial = of_field.of_type(VEIN), of_field.of_type(ARTERY)
    listed = _PlaceList(key, p["step"])
    _take_arrivals(listed, reaching, _FEEDING)

    # the collecting venules
    begins = of_field.begin
    at_x, at_y = _beside(key, of_field.x, of_field.y, _FOOT_POINT)
    begins_in_the_bed = fields.exists(_DEEP, begins[:, 0], begins[:, 1], _BEGIN_MARGIN)
    foot_in_the_bed = fields.exists(_DEEP, at_x, at_y, _FOOT_MARGIN)
    begin, foot = [-1] * count, [-1] * count
    drains: list[int] = []
    feet: list[np.ndarray] = []
    swirls: list[float] = []
    for k in venous:
        if _D not in of_field.kind[k] or not begins_in_the_bed[k]:
            continue
        at_the_foot = np.array([at_x[k], at_y[k]]) if foot_in_the_bed[k] else begins[k]
        places, swirl = _lay_a_collecting_venule(
            listed, eye, begins[k], at_the_foot, of_field.name[k]
        )
        begin[k], foot[k] = places[0], places[-1]
        drains += places
        feet += [at_the_foot] * len(places)
        swirls += [swirl] * len(places)
    drained_at = np.column_stack(
        [np.array(listed.x, dtype=float)[drains], np.array(listed.y, dtype=float)[drains]]
    ).reshape(-1, 2)
    fields.set_collecting(
        drained_at, np.array(feet, dtype=float).reshape(-1, 2), np.array(swirls, dtype=float)
    )

    # the landings of the arterial pathways
    landings: list[tuple[int, ...]] = [()] * count
    if len(drained_at):
        of_venules = [k for k in venous if entries[k].venule >= 0]
        venule_x, venule_y = _beside(key, of_field.x, of_field.y, _VENULE_POINT)
        venules = np.column_stack([venule_x[of_venules], venule_y[of_venules]])
        hubs, _ = _hubs(of_field, arterial, venules, key, p["apart"])
        point_x, point_y = _beside(key, of_field.x, of_field.y, _HUB_POINT)
        tree = cKDTree(drained_at)
        for k in arterial:
            if of_field.on_disc[k]:
                continue
            origin = hubs[k] if entries[k].hub >= 0 else np.array([point_x[k], point_y[k]])
            taken = []
            for at in _landings(fields, eye, origin, of_field.flow[k], drained_at, tree):
                place = listed.add(at[0], at[1], _FEEDING)
                listed.arms(
                    place,
                    p["arms_dcp_feed"],
                    0.5 * eye.lumen * p["a1"],
                    ARTERY,
                    _ARTERIOLE_OF_A_BED,
                    of_field.name[k],
                    _LANDING_ARMS,
                    drained_at[tree.query(at)[1]],
                )
                taken.append(place)
            landings[k] = tuple(taken)

    found = {
        name: dataclasses.replace(entry, begin=begin[k], foot=foot[k], landings=landings[k])
        for k, (name, entry) in enumerate(zip(of_field.name, entries))
    }
    return listed.places(), found


# ----------------------------------------------------------------------------------
# what lies on no way
# ----------------------------------------------------------------------------------
def _blocks(
    nodes: int, first: np.ndarray, second: np.ndarray, start: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The blocks of a graph: its parts in which any two edges lie on a way round
    without a repeated node (the biconnected parts), a bridge being a block by itself.

    The graph has ``nodes`` nodes and the edges from ``first`` to ``second``, none
    from a node to itself and no two between the same two nodes. Returns the block of
    every edge; for every block the block on which it hangs, seen from the node
    ``start``, -1 for a block that holds ``start`` and for one that no way joins to
    it; and for every block the connected part of the graph that holds it, 0 for the
    part of ``start``. A block has a larger number than every block that hangs on it.

    The blocks are found by one search in depth from ``start`` and then from every
    node that was not reached: a node closes a block of the edges that were found
    since it was left for a neighbour from which no edge leads back above it.
    """
    edges = len(first)
    ends = np.r_[first, second]
    by_node = np.argsort(ends, kind="stable")
    begins = np.searchsorted(ends[by_node], np.arange(nodes + 1)).tolist()
    other = np.r_[second, first][by_node].tolist()
    edge_at = np.r_[np.arange(edges), np.arange(edges)][by_node].tolist()

    found = [0] * nodes  # the time at which a node was found, from 1
    low = [0] * nodes  # the earliest node that its part of the search leads back to
    into = [-1] * nodes  # the edge by which a node was found
    block = [-1] * edges
    closed_at: list[int] = []
    part_of: list[int] = []
    waiting: list[int] = []
    time, part = 0, -1
    for root in [start, *range(nodes)]:
        if found[root]:
            continue
        part += 1
        time += 1
        found[root] = low[root] = time
        path, position = [root], [begins[root]]
        while path:
            node, at = path[-1], position[-1]
            if at < begins[node + 1]:
                position[-1] = at + 1
                edge = edge_at[at]
                if edge == into[node]:
                    continue
                neighbour = other[at]
                if not found[neighbour]:
                    waiting.append(edge)
                    time += 1
                    found[neighbour] = low[neighbour] = time
                    into[neighbour] = edge
                    path.append(neighbour)
                    position.append(begins[neighbour])
                elif found[neighbour] < found[node]:
                    waiting.append(edge)
                    if found[neighbour] < low[node]:
                        low[node] = found[neighbour]
                continue
            path.pop()
            position.pop()
            if not path:
                continue
            above = path[-1]
            if low[node] < low[above]:
                low[above] = low[node]
            if low[node] >= found[above]:
                number = len(closed_at)
                while True:
                    edge = waiting.pop()
                    block[edge] = number
                    if edge == into[node]:
                        break
                closed_at.append(above)
                part_of.append(part)
    hangs_on = [block[into[node]] if into[node] >= 0 else -1 for node in closed_at]
    return (
        np.array(block, dtype=np.int64),
        np.array(hangs_on, dtype=np.int64),
        np.array(part_of, dtype=np.int64),
    )


def _graph_of_a_field(
    n: int,
    a: np.ndarray,
    b: np.ndarray,
    may_go: np.ndarray,
    stays: np.ndarray,
    drawn_node: np.ndarray,
    vtype: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    reach: float,
) -> tuple[Any, ...]:
    """The graph of a field as arrays of their kinds, or an error that says what the
    removal of dead branches is given."""
    whole = isinstance(n, Integral) and not isinstance(n, (bool, np.bool_))
    if not whole or n < 0:
        raise ValueError(
            f"The number of nodes of a graph is a whole number from 0 up; got {n!r}."
        )
    n = operator.index(n)
    a, b = np.asarray(a), np.asarray(b)
    numbered = a.dtype.kind in "iu" and b.dtype.kind in "iu"
    if not numbered or a.ndim != 1 or a.shape != b.shape:
        raise ValueError(
            "The pieces of a graph are given by the numbers of their two nodes, a and b, "
            f"one of each for every piece; got the shapes {a.shape} and {b.shape}."
        )
    a, b = a.astype(np.int64), b.astype(np.int64)
    if len(a) and not (0 <= min(a.min(), b.min()) and max(a.max(), b.max()) < n):
        raise ValueError(
            f"A piece joins two of the {n} nodes of its graph, numbered from 0; got "
            f"numbers from {min(a.min(), b.min())} to {max(a.max(), b.max())}."
        )
    may_go, stays, drawn_node = (np.asarray(mask) for mask in (may_go, stays, drawn_node))
    masks = all(mask.dtype == bool and mask.ndim == 1 for mask in (may_go, stays, drawn_node))
    if not masks or may_go.shape != a.shape or stays.shape != a.shape:
        raise ValueError(
            "may_go and stays say of every piece whether it may go and whether it is "
            "part of the graph that never goes: truth values, one per piece; and "
            "drawn_node says of every node whether it is a node of a drawn vessel."
        )
    if (may_go & stays).any():
        raise ValueError(
            f"{int((may_go & stays).sum())} pieces are marked both as pieces that may go "
            "and as pieces that stay: a piece is one or the other, or no part of the graph."
        )
    vtype = np.asarray(vtype)
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    per_node = (drawn_node.shape, vtype.shape, x.shape, y.shape)
    if any(shape != (n,) for shape in per_node) or vtype.dtype.kind not in "iu":
        raise ValueError(
            f"A graph of {n} nodes has one entry per node in drawn_node, vtype (whole "
            f"numbers), x and y; got the shapes {per_node}."
        )
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("A node of a graph has a place: x and y are finite numbers of mm.")
    if not np.isin(vtype[drawn_node], (ARTERY, VEIN)).all():
        raise ValueError(
            f"A node of a drawn vessel is of an artery ({ARTERY}) or of a vein ({VEIN}); "
            f"got the types {np.unique(vtype[drawn_node]).tolist()}."
        )
    a_number = isinstance(reach, Real) and not isinstance(reach, (bool, np.bool_))
    if not a_number or not reach >= 0.0:
        raise ValueError(
            "The reach of the removal is a distance from 0 mm up, or infinite for a "
            f"removal without a bound; got {reach!r}."
        )
    return n, a, b, may_go, stays, drawn_node, vtype.astype(np.int64), x, y, float(reach)


@whatever_numpy_reports
def dead_branches(
    n: int,
    a: np.ndarray,
    b: np.ndarray,
    may_go: np.ndarray,
    stays: np.ndarray,
    drawn_node: np.ndarray,
    vtype: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    reach: float,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Which pieces of a field go because they lie on no way from a drawn artery to a
    drawn vein (bool per piece), and a record of what was found.

    The field has ``n`` nodes at the places ``x``, ``y`` (mm) and the pieces from
    ``a`` to ``b``. ``drawn_node`` says of every node whether it is a node of a drawn
    vessel, and ``vtype`` is the type of that vessel there (1 artery, 2 vein; it is
    read at those nodes alone). The graph of the rule is the pieces that ``may_go``,
    which are not drawn and not of the bed of the nerve fibre layer, and the pieces
    that ``stays`` marks, those of that bed, which are part of the graph and never go.
    A piece that neither marks, a drawn one, is no part of it.

    A strand is the chain of pieces between two junctions, a junction being a node
    with other than two pieces of the graph or a node of a drawn vessel. Every strand
    with two different junctions is an edge between them; one more node is joined to
    every junction on a drawn artery, another to every junction on a drawn vein, and
    an edge joins those two. A strand lies on a way without a repeated node from a
    drawn artery to a drawn vein exactly when it is in the block of that graph that
    holds this last edge, the live block. Everything else hangs on the live block like
    the branches of a tree: a branch is a block with every block that hangs on it; the
    blocks that no way joins to the live block are one branch for each connected part;
    a strand that is a loop on one node, or a ring without a junction, is a branch by
    itself. A strand that is not in the live block goes when the box along the axes
    that holds the nodes of its branch is at most ``reach`` mm across its diagonal; a
    wider branch is left standing. Of a strand that goes, the pieces that may go do.

    The decision on a strand is a function of the tissue within ``reach`` of it, and
    it depends on no order: blocks are a property of the graph.

    The record: ``strands``, the number of strands of which a piece goes, and
    ``widest_branch_mm``, the widest branch among them (0 without one); ``left``,
    which pieces that may go are left standing on no way because their branch is wider
    than the reach (bool per piece), ``left_length_mm``, their length in the plane,
    and ``left_strands``, the number of their strands; and per piece ``strand``, the
    number of its strand, -1 for a piece that is no part of the graph, and
    ``branch_mm``, how far across the branch of its strand is, NaN for a piece on a
    way and for one that is no part of the graph.
    """
    n, a, b, may_go, stays, drawn_node, vtype, x, y, reach = _graph_of_a_field(
        n, a, b, may_go, stays, drawn_node, vtype, x, y, reach
    )
    of_graph = np.flatnonzero(may_go | stays)
    first, second = a[of_graph], b[of_graph]
    strand, strands, _, end_a, end_b = chains(n, first, second, drawn_node)

    # the box of every strand
    least_x, most_x = np.full(strands, np.inf), np.full(strands, -np.inf)
    least_y, most_y = np.full(strands, np.inf), np.full(strands, -np.inf)
    for ends in (first, second):
        np.minimum.at(least_x, strand, x[ends])
        np.maximum.at(most_x, strand, x[ends])
        np.minimum.at(least_y, strand, y[ends])
        np.maximum.at(most_y, strand, y[ends])

    # the graph of the junctions: the strands with two different junctions, and the
    # two nodes that stand for all drawn arteries and for all drawn veins
    plain = np.flatnonzero((end_a >= 0) & (end_b >= 0) & (end_a != end_b))
    lower = np.minimum(end_a[plain], end_b[plain])
    upper = np.maximum(end_a[plain], end_b[plain])
    junctions = np.unique(np.r_[lower, upper])
    on_a_vessel = junctions[drawn_node[junctions]]
    arterial = on_a_vessel[vtype[on_a_vessel] == ARTERY]
    venous = on_a_vessel[vtype[on_a_vessel] == VEIN]
    source, sink = n, n + 1
    pairs, edge_of_strand = np.unique(lower * (n + 2) + upper, return_inverse=True)
    from_node = np.r_[
        pairs // (n + 2), np.full(len(arterial), source), np.full(len(venous), sink), source
    ]
    to_node = np.r_[pairs % (n + 2), arterial, venous, sink]
    named = np.unique(np.r_[from_node, to_node])
    block, hangs_on, part = _blocks(
        len(named),
        np.searchsorted(named, from_node),
        np.searchsorted(named, to_node),
        int(np.searchsorted(named, source)),
    )
    live = block[-1]
    of_strand = block[np.ravel(edge_of_strand)]

    # the box of every block, and of every block with all that hangs on it
    blocks = len(hangs_on)
    box = np.column_stack(
        [
            np.full(blocks, np.inf),
            np.full(blocks, -np.inf),
            np.full(blocks, np.inf),
            np.full(blocks, -np.inf),
        ]
    )
    np.minimum.at(box[:, 0], of_strand, least_x[plain])
    np.maximum.at(box[:, 1], of_strand, most_x[plain])
    np.minimum.at(box[:, 2], of_strand, least_y[plain])
    np.maximum.at(box[:, 3], of_strand, most_y[plain])
    branch = box.copy()
    for number in np.flatnonzero(hangs_on >= 0).tolist():
        on = hangs_on[number]
        if on != live:
            branch[on, 0::2] = np.minimum(branch[on, 0::2], branch[number, 0::2])
            branch[on, 1::2] = np.maximum(branch[on, 1::2], branch[number, 1::2])
    islands = np.flatnonzero(part > 0)
    if len(islands):
        whole = np.column_stack(
            [
                np.full(part.max() + 1, np.inf),
                np.full(part.max() + 1, -np.inf),
                np.full(part.max() + 1, np.inf),
                np.full(part.max() + 1, -np.inf),
            ]
        )
        for column in (0, 2):
            np.minimum.at(whole[:, column], part[islands], box[islands, column])
            np.maximum.at(whole[:, column + 1], part[islands], box[islands, column + 1])
        branch[islands] = whole[part[islands]]
    across_block = np.hypot(branch[:, 1] - branch[:, 0], branch[:, 3] - branch[:, 2])
    across_block = np.where(np.isfinite(across_block), across_block, 0.0)

    # every strand: on a way, or on a branch so wide
    across = np.hypot(most_x - least_x, most_y - least_y)
    across[plain] = across_block[of_strand]
    on_a_way = np.zeros(strands, dtype=bool)
    on_a_way[plain] = of_strand == live
    goes = ~on_a_way & (across <= reach)
    dead = np.zeros(len(a), dtype=bool)
    dead[of_graph] = goes[strand]
    dead &= may_go
    left = np.zeros(len(a), dtype=bool)
    left[of_graph] = (~on_a_way & ~goes)[strand]
    left &= may_go
    long = np.hypot(x[a] - x[b], y[a] - y[b])
    taken = np.unique(strand[dead[of_graph]])
    number_of_strand = np.full(len(a), -1, dtype=np.int64)
    number_of_strand[of_graph] = strand
    branch_mm = np.full(len(a), np.nan)
    branch_mm[of_graph] = np.where(on_a_way, np.nan, across)[strand]
    record = {
        "strands": int(len(taken)),
        "widest_branch_mm": float(across[taken].max()) if len(taken) else 0.0,
        "left": left,
        "left_length_mm": float(long[left].sum()),
        "left_strands": int(len(np.unique(strand[left[of_graph]]))),
        "strand": number_of_strand,
        "branch_mm": branch_mm,
    }
    return dead, record


# ----------------------------------------------------------------------------------
# bare terminals
# ----------------------------------------------------------------------------------
def _columns(table: pd.DataFrame, names: tuple[str, ...], what: str) -> dict[str, np.ndarray]:
    """The named columns of a table as arrays, places as numbers and everything else
    as whole numbers; or an error that says ``what`` the table is."""
    held = isinstance(table, pd.DataFrame) and all(name in table.columns for name in names)
    columns: dict[str, np.ndarray] = {}
    if held:
        for name in names:
            values = table[name].to_numpy()
            if name in ("x", "y"):
                held = held and values.dtype.kind in "iuf"
                held = held and bool(np.isfinite(values.astype(float)).all())
                columns[name] = values.astype(float) if held else values
            else:
                held = held and values.dtype.kind in "iu"
                columns[name] = values.astype(np.int64) if held else values
    if not held:
        raise ValueError(
            f"{what} are a table (a DataFrame) with the columns {list(names)}: x and y "
            "finite numbers of mm, every other a whole number."
        )
    return columns


@whatever_numpy_reports
def bare_terminal_ties(
    terminals: pd.DataFrame,
    beds: dict[int, pd.DataFrame],
    lumen: float,
    params: dict[str, Any],
) -> pd.DataFrame:
    """The ties of the bare terminals of a field: for each the vessel that ties it to
    the nearest node of a bed, in the order of the terminals.

    ``terminals`` has the bare terminals of the box, those at whose node no piece that
    is not drawn stands after the removal of dead branches: ``node`` (the node of the
    field that the terminal is), ``x``, ``y`` (mm) and ``vessel`` (1 artery, 2 vein).
    ``beds`` has, under the labels 1 (superficial), 2 (intermediate) and 3 (deep) of
    the beds that the field has, the nodes of each bed, no places, on which a piece
    that is not drawn stands after the removal: ``node``, ``x``, ``y``. ``lumen`` is
    the capillary lumen of the eye in mm, and ``params`` the parameters of the beds
    in force, or overrides of ``bed_params.PARAMS``.

    A terminal is tied to the nearest node of the superficial bed within
    ``tip_tie_reach`` in the plane; where there is none, to the nearest of the
    intermediate bed within the same reach; then of the deep bed. Of nodes at one
    distance, rounded to 1e-9 mm, it is the one of the smaller x, then of the smaller
    y, then the first of the table. What is bare and where a piece stands is what is
    given: a tie makes no node eligible for the next.

    The result has one row per terminal: ``terminal`` (its node), ``node`` (the node
    to which it is tied, -1 for a terminal without a node in reach, which stays
    bare), ``bed`` (the label of the tie in the files of a network: 1 for a tie to the
    superficial bed, 4 for one to a deeper bed, between beds), ``role`` (to the
    superficial bed an arteriole, 2, or a venule, 3, of the bed; to a deeper bed an
    arteriole, 4, or a venule, 5, between beds), ``radius`` (mm: half of ``a1`` or
    ``v1`` capillary lumens) and ``a`` and ``b``, the two nodes as the tie runs: from
    the terminal on an artery and to it on a vein. A terminal that stays bare has -1
    for bed, role, a and b, and NaN for the radius. A tie belongs to no pathway.
    """
    p = _in_force(params)
    a_number = isinstance(lumen, Real) and not isinstance(lumen, (bool, np.bool_))
    if not (a_number and 0.0 < lumen < 0.1):
        raise ValueError(
            "The capillary lumen of the eye (lumen) is a length in mm, above 0 and "
            f"below 0.1; got {lumen!r}."
        )
    ends = _columns(terminals, _TERMINAL_COLUMNS, "The bare terminals of a field")
    if not np.isin(ends["vessel"], (ARTERY, VEIN)).all():
        raise ValueError(
            f"A terminal is of an artery ({ARTERY}) or of a vein ({VEIN}); got the "
            f"types {np.unique(ends['vessel']).tolist()}."
        )
    labelled = isinstance(beds, dict) and all(
        isinstance(label, Integral) and not isinstance(label, bool) and label in _BEDS
        for label in beds
    )
    if not labelled:
        given = list(beds) if isinstance(beds, dict) else beds
        raise ValueError(
            "The nodes of the beds are given as a dictionary of tables under the labels "
            f"of the beds, of {_BEDS}; got {given!r}."
        )
    standing = {}
    for label in _BEDS:
        if label in beds:
            nodes = _columns(beds[label], _BED_COLUMNS, f"The nodes of bed {label}")
            at = np.column_stack([nodes["x"], nodes["y"]])
            standing[label] = (nodes["node"], at, cKDTree(at) if len(at) else None)

    count = len(ends["node"])
    tied_to = np.full(count, -1, dtype=np.int64)
    bed = np.full(count, -1, dtype=np.int64)
    for k in range(count):
        place = np.array([ends["x"][k], ends["y"][k]])
        for label, (node, at, tree) in standing.items():
            if tree is None:
                continue
            near = sorted(tree.query_ball_point(place, p["tip_tie_reach"]))
            if not near:
                continue
            nearest = min(
                near,
                key=lambda i: (
                    round(float(np.hypot(*(at[i] - place))), _TIE_DECIMALS),
                    float(at[i, 0]),
                    float(at[i, 1]),
                ),
            )
            tied_to[k], bed[k] = node[nearest], label
            break
    tied = tied_to >= 0
    arterial = ends["vessel"] == ARTERY
    to_the_surface = bed == _SUPERFICIAL
    role = np.where(
        arterial,
        np.where(to_the_surface, _ARTERIOLE_OF_A_BED, _ARTERIOLE_BETWEEN_BEDS),
        np.where(to_the_surface, _VENULE_OF_A_BED, _VENULE_BETWEEN_BEDS),
    )
    radius = np.where(arterial, 0.5 * lumen * p["a1"], 0.5 * lumen * p["v1"])
    return pd.DataFrame(
        {
            "terminal": ends["node"],
            "node": tied_to,
            "bed": np.where(tied, np.where(to_the_surface, _SUPERFICIAL, _BETWEEN_BEDS), -1),
            "role": np.where(tied, role, -1),
            "radius": np.where(tied, radius, np.nan),
            "a": np.where(tied, np.where(arterial, ends["node"], tied_to), -1),
            "b": np.where(tied, np.where(arterial, tied_to, ends["node"]), -1),
        },
        columns=list(_TIE_COLUMNS),
    )
