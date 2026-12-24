"""One field of one eye: its vessels in three dimensions, capillary beds and all.

The node table of an eye holds its arterioles and venules in the plane. A *network* is
what one square field of that eye holds in depth: the drawn vessels, each at its depth,
and between them the four capillary beds, of the nerve fibre layer, superficial,
intermediate and deep, with the vessels that tie the beds to each other and to the trees.

    state = plexus.run(seed)
    table = network.vessel_network(state, seed)
    nodes, segments, meta, layer_grid = capillaries.network(state, table, (0.0, 0.0), 3.0)
    interchange.save("networks/eye_fovea", nodes, segments, meta, layer_grid)

The four results are the four files of the exchange format
(:mod:`~vivarium_eye_vessels.retina.interchange`): the nodes, the straight pieces between
them, the description and the surfaces of the layers on a grid.

**The order of a field.** A field is built on its square, a margin that is saved with
it and a halo beyond the margin that is built and not saved (``margin`` and ``halo`` of
the parameters), so that what is saved does not depend on where the field ends: the same
place of an eye holds the same vessels in every field that holds it. In this order:

1. the plan of the eye (:mod:`~vivarium_eye_vessels.retina.wiring`), if none is given;
2. the drawn vessels of the box in pieces, with their depth, their crossings and their
   sleeves, and what the beds read of the eye in the box
   (:mod:`~vivarium_eye_vessels.retina.fields`);
3. the superficial bed: the places at which it meets the trees and the chain of the
   terminal ring (:mod:`~vivarium_eye_vessels.retina.places`), then its growth
   (:mod:`~vivarium_eye_vessels.retina.beds`);
4. the intermediate bed, whose places are also the ends of the tips that left the
   superficial bed, and the capillaries where a tip changed beds; then the deep bed
   likewise;
5. the vessels between a terminal and its places in the beds, and capillaries between
   the beds at nodes that a hash of the tissue chooses;
6. the bed of the nerve fibre layer, by the generator that is given
   (:mod:`~vivarium_eye_vessels.retina.nerve_fibre`);
7. of two vessels between the same two nodes the one made first stays, and a vessel
   from a node to itself goes;
8. what lies on no way from a drawn artery to a drawn vein goes, if its dead branch is
   small; then a terminal at which nothing is left is tied to the nearest bed;
9. every vessel that is not drawn is cut into pieces of at most ``piece`` along its
   course, and every node is displaced by the waviness of the tissue;
10. what still ends blind goes, and with it a strand of pieces of the bed of the nerve
    fibre layer alone that begins and ends at one node or is a ring without a
    junction; the pieces whose middle lies in field and margin are the network;
11. where it is asked for, the blood of the network is solved.

**Side trees.** With the parameter ``side_trees`` at 1 a field is built with the side
trees of its eye: small arterioles and venules that leave the drawn vessels
(:mod:`~vivarium_eye_vessels.retina.side_trees`). They are grown once for the eye, on
its drawn vessels over the whole fine mesh, when the first such field asks for them,
and are kept with the plan of the eye, so that every field reads the same trees. Between
the steps 2 and 3 the nodes of the trees that lie in the box on which the beds are
grown come into the graph with their pieces, as arterioles and venules of the
superficial bed with the lumens that the forest gives them; near its port a tree comes
down from the depth of the drawn vessel to the sheet of the bed. The length of the
trees is taken off what the superficial bed is asked, the nodes of the trees are places
of that bed, the tips of the bed leave the leaves of the trees and no longer the twigs
of the drawn vessels, and the capillaries are grown between the trees with rules of a
tip of their own, the parameters whose names begin with ``net_``. Every later step is
the step that it is without side trees, and the description of the network says under
``side_trees`` what became of the trees. The switch is 0 by default, and with it at 0 a
field is the field that it was. The numbers of the side trees and of the net between
them are start values that were chosen by eye on one field of one eye and fitted to
nothing. Side trees are built with stems only (``stems`` 1).

A bed reads of the bed that was built before it where its own tips may leave their
plane, where the tips of the bed above arrived, and whether a vessel of a bed above is
near. A *node of a bed*, in every rule here, is a node on which a piece of the bed
stands and that is no place: no node of a drawn vessel, no node that was laid before
growth.

**Names.** Every vessel that is not drawn has a name in the tissue, an unsigned 64-bit
number: a piece of a grown bed that of its bed, a piece of the nerve fibre bed that of
its generator, a piece of a side tree that of the tree node at which it ends, and a
vessel between beds or a tie a hash of its role and of the 1 um cells of its two ends.
The ``strand`` of a piece is the least name on its vessel between two junctions of the
finished network, shifted right by one bit; the ``pathway`` of a piece is the name of
the pathway that it was made for, and a piece of a side tree has none.

**Blood.** Without ``flow=True`` the columns ``flow``, ``speed`` and ``pressure`` of a
network are NaN. With it they are solved, when the network stands, and no vessel, lumen
or label follows from them. The law is Poiseuille's in every piece, with the viscosity
of blood in a living vessel (:mod:`~vivarium_eye_vessels.retina.hemo`) and the
haematocrits of the parameter ``haematocrit``, one for the vessels of the node table
and one for every other vessel.

- *The trees.* A kept segment carries the flow of its row of the node table, scaled so
  that the arterial roots of the eye carry its blood flow (the trait ``blood_flow`` of
  the layer model). The pressure of the arterial tree falls from ``artery_pressure`` at
  its root, and that of the venous tree rises from ``vein_pressure`` at its root, row
  by row by flow over conductance, with the length of a segment in the plane; along a
  segment it goes by the share of the length. The nodes of the kept segments have
  that pressure.
- *The beds.* Every piece that is no kept segment, the stems among them, is solved
  with the others. A node of a kept segment on which such a piece stands is a *root*:
  venous if it is a node of a kept vein, arterial if it is a node of a kept artery
  and of no kept vein. A venous root holds the pressure of its tree. An arterial root
  is given the blood that the tissue nearest to it asks for: the demands of the
  tissue sites of the eye, spread with a kernel of the reach ``demand_kernel`` and
  scaled as the flows of the trees are, summed over the cells of a grid of 20 um over
  what is saved that lie nearer to this root than to any other arterial root. A vessel
  that leaves what is saved ends there, and a part that reaches no venous root is not
  solved.

The flow that this gives is conserved at every node and it is uneven. No rule of the
beds was made for an even flow, an inflow is given at every arterial root whatever
its vessels can carry, and the pressure that the solve then needs at a root can lie far
above that of its tree: the description of the network lists both for every root
(``flow``). Near the border of what is saved a flow depends on where the field was
cut; flows are to be read in the field proper.

**What is refused**, with ``ValueError``: a field of an eye that is not finished, whose
development is not complete or was ended by the step limit of the growth engine
(:func:`unfinished`); a field that does not lie on the finely meshed part of the retina
(:func:`check_field`); a field whose saved square comes so near the
fovea that it holds innermost vessels of a bed while its built box does not hold the
fovea, which a halo that is too small does; a plan of another eye, of another node
table or made with other parameters, and a layer model that is not the plan's;
parameters that ``bed_params.parameters`` refuses, a margin or a halo below 0 and a
longest piece that is no length; and, where the flow is asked for, a ``flow`` that is
neither True nor False, a growth state without the tissue of an eye, a kernel without
a reach and a haematocrit that is no share of the blood. Of a field with side trees
also: every row of the node table drawn (``stems`` 0), because such a field can hold
vessels on no way from a drawn artery to a drawn vein, which stands until a rule keeps
capillaries from joining two vessels of one kind; drawn pieces of more than 0.017 mm
(``tree_piece``), because a side tree reads the walls of the drawn vessels at their
nodes; a parameter of the side trees with which no forest can be grown, or with which
the share of the tree nodes that send a tip from their side is no finite number
(``side_tree_sprout_every``); and, where the field is built and the forest of its eye
is there, a halo that is smaller than the longest side tree of the eye along its
course, so that no part of a tree whose foot lies outside the built box reaches what
is saved, and a plan that keeps the side trees of another fine mesh than the growth
state has, neither of which :func:`check_field` can refuse. What a field refuses of its
parameters alone, :func:`check_parameters` refuses without an eye and without a field.

Nothing here makes a random generator or advances one: every choice is a hash of whole
numbers that name something in the tissue. The growth state and the node table are
read and not changed. Lengths are mm, depths are below the inner limiting membrane of
the layer model, and places are in the frame of the growth engine: the fovea at the
origin, the disc at positive x, +y superior. A box is that of
:mod:`~vivarium_eye_vessels.retina.tissue`: x0, x1, y0, y1.
"""

from __future__ import annotations

import dataclasses
import functools
import math
import operator
from collections.abc import Callable
from dataclasses import dataclass, field
from numbers import Integral, Real
from typing import Any, TypeVar

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    beds,
    fields,
    fine_trees,
    hemo,
    interchange,
    lines,
    nerve_fibre,
    places,
    plexus,
    side_trees,
    tissue,
    whatever_numpy_reports,
    wiring,
)
from vivarium_eye_vessels.retina.bed_params import PARAMS, parameters
from vivarium_eye_vessels.retina.fields import BedFields, Drawn
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.retina.nerve_fibre import NerveFibreBed, NerveFibreRequest
from vivarium_eye_vessels.retina.places import PathwayPlaces
from vivarium_eye_vessels.retina.tissue import Box
from vivarium_eye_vessels.retina.wiring import EyePlan

_UM = 1e-3  # mm in one um

# The beds by their labels in the files of a network, and the roles that a field gives.
_NERVE_FIBRE, _SUPERFICIAL, _INTERMEDIATE, _DEEP = interchange.BEDS
_BETWEEN_BEDS = interchange.CONNECTING
_GROWN_BEDS = (_SUPERFICIAL, _INTERMEDIATE, _DEEP)
_BED_NAMES = {_SUPERFICIAL: "superficial", _INTERMEDIATE: "intermediate", _DEEP: "deep"}
_CAPILLARY = interchange.CAPILLARY
_KEPT = interchange.ROLES.index("kept segment of the node table")
_STEM = interchange.ROLES.index("stem")
_ARTERIOLE_BETWEEN_BEDS = interchange.ROLES.index("arteriole between beds")
_VENULE_BETWEEN_BEDS = interchange.ROLES.index("venule between beds")
_RADIAL_CAPILLARY = interchange.ROLES.index("radial capillary of the nerve fibre layer")
_CAPILLARY_BETWEEN_BEDS = interchange.ROLES.index("capillary between beds")
# The name under which the layer model has the length of a bed where it is whole.
_PLATEAU = {_SUPERFICIAL: "length_svp", _INTERMEDIATE: "length_icp", _DEEP: "length_dcp"}

# Numbers that stand in the rules themselves: a change of one is a change of the rule.
# The draws of the lumen of a capillary between beds, under the 1 um cell of its place:
# where a tip arrived from the bed above, where a tip joined the bed above, at a hashed
# node of the intermediate and of the deep bed, at an inlet of the deep bed.
_DRAW_ARRIVAL, _DRAW_RISE = 11, 12
_DRAW_BRIDGE = {_INTERMEDIATE: 11, _DEEP: 13}
_DRAW_INLET, _DRAW_INLET_LUMEN = 15, 16
# mm in the plane: a capillary between beds at a hashed node comes from a node of the
# bed above that is this near, and an inlet of the deep bed from one that is this near.
_BRIDGE_REACH = 0.045
_INLET_REACH = 0.06
# The end of a tip that joined the bed above is tied to a node within rise_reach times
# this: the node that growth saw there, whatever a last digit of the distance does.
_RISE_SLACK = 1.0001
# The share of the waviness of the tissue that a node of the nerve fibre bed takes.
_NERVE_FIBRE_WARP = 0.35
# A course: the bow of a vessel between beds as a share of its length, and of the swing
# of every vessel the least number of its turns, what a draw adds to them, and the
# least of its size, to which a draw is added.
_BOW = 0.16
_TURNS, _MORE_TURNS = 0.7, 0.8
_LEAST_SWING = 0.5
# Places are rounded to this many units per mm, 1 nm, where a network is cut and put in
# order.
_NM = interchange.NM_PER_MM
# Directions in which the inner edges of the beds are read for the widest of them.
_EDGE_DIRECTIONS = 7200
# The chain of the terminal ring has at least this many nodes.
_FEWEST_RING_NODES = 24
# The solve of the blood. The demand of the tissue is handed to the arterial roots on a
# grid of cells of this side (mm); a segment of a tree counts as at least so long, and a
# piece of the solve as at least so long (mm).
_DEMAND_CELL = 0.02
_SHORTEST_OF_A_TREE = 1e-5
_SHORTEST_OF_THE_SOLVE = 1e-6
# A segment of a tree whose length squared (mm^2) is below this has no shares of its
# length: a node on it has the pressure at its upper end.
_NO_LENGTH = 1e-18
# A node carries blood when the flows of its pieces add up to more than this (mm^3/s),
# and a venous root gives blood when it gives more than this share of the most that any
# venous root takes or gives.
_CARRIES_BLOOD = 1e-12
_GIVES_BLOOD = 1e-9
# The blood flow of an eye is a trait in uL, which are mm^3, per minute.
_SECONDS_PER_MINUTE = 60.0
# What the description of a network says of a flow that was solved, and of one that was
# not.
_FLOW_NOTE = (
    "Poiseuille's law in every piece, with the in vivo viscosity of Pries and Secomb. "
    "A kept segment carries the flow of its row of the node table, scaled to the blood "
    "flow of the eye, and its nodes the pressure of their tree, which goes from the "
    "pressure at the root by flow over conductance. The pieces that are no kept "
    "segments are solved together: a node of a kept vein on which such a piece stands "
    "holds the pressure of its tree, and a node of a kept artery is given the demand of "
    "the tissue that lies nearer to it than to any other such node (roots: "
    "inflow_mm3_s). A vessel that leaves what is saved ends there, so a flow near the "
    "border depends on the cut and flows are to be read in the field proper. The flow "
    "is conserved and uneven: no rule of the beds was made for an even flow, and the "
    "pressure that the given inflow needs at an arterial root (roots: solved_mmhg) can "
    "lie far above that of its tree (tree_mmhg). speed is the mean over the lumen; red "
    "cells run in a column inside a layer without cells, at abs(flow) / (pi (radius - "
    "cell_free_layer_um / 1000)^2) with the radius in mm."
)
_NO_FLOW_NOTE = "The flow of this network was not solved: flow, speed and pressure are NaN."
# The side trees of a field (``side_trees`` 1). mm: a side tree, and a point of tissue
# that asks for one, keeps this far outside the declared outline of the avascular zone;
# and neither stands within so many disc radii of the centre of the disc.
_TREES_FROM_THE_ZONE = 0.012
_TREES_FROM_THE_DISC = 1.05
# mm along a side tree from its port: over this much the depth of the port gives way to
# that of the superficial sheet, and the waviness of the tissue comes in.
_TREE_BLEND = 0.06
# The length of the side trees near the cells of the lattice is smoothed by so many
# passes of (1, 2, 1) / 4 along each axis before it is taken off what the superficial bed
# is asked: a width of three cells.
_TAKE_OFF_PASSES = 18
# mm: the longest piece of a drawn vessel with which a field is built with side trees. A
# side tree keeps its distances from the walls of the drawn vessels at their nodes, so
# the drawn pieces have to be short.
_LONGEST_PIECE_UNDER_TREES = 0.017
# The roles of the pieces of an arterial and of a venous side tree, how a field takes the
# side trees of its box, and the name under which a plan keeps those of its eye.
_ARTERIOLE_OF_A_BED = interchange.ROLES.index("arteriole of a bed")
_VENULE_OF_A_BED = interchange.ROLES.index("venule of a bed")
_TREES_OF_A_BOX = "by the node"
_KEPT_WITH_THE_PLAN = "the side trees of the eye"
_FINE_KEPT_WITH_THE_PLAN = "the fine trees of the eye"
# A capillary of a bed, and the ring of the avascular zone.
_CAPILLARY_OF_A_BED = interchange.ROLES.index("capillary of a bed")
# mm: a vessel that arrives at the avascular zone is joined to the ring within this.
_TIP_TO_THE_RING = 0.03
# disc radii: no line of the superficial bed lies nearer to the centre of the disc.
_LINES_FROM_THE_DISC = 1.03
# The rules of a tip that the superficial bed between side trees has under names of its
# own: each ``net_`` value stands in the place of the first entry of the rule.
_RULES_OF_THE_NET = (
    "drive",
    "response",
    "seed_c",
    "seed_dev_deg",
    "third",
    "far",
    "far_even",
    "branch_mean",
    "align",
    "wobble_deg",
    "wobble_steps",
)

_Made = TypeVar("_Made")
# The four parts of a network: nodes, segments, description and layer grid.
_Network = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]


#############
# The graph #
#############


@dataclass
class _Graph:
    """The nodes and the vessels of a field while it is built. A node is never taken
    out, so its number stays; a vessel is a straight line between two nodes."""

    # per node: place and depth (mm) and its share of the waviness of the tissue
    x: np.ndarray = field(default_factory=lambda: np.zeros(0))
    y: np.ndarray = field(default_factory=lambda: np.zeros(0))
    depth: np.ndarray = field(default_factory=lambda: np.zeros(0))
    warp: np.ndarray = field(default_factory=lambda: np.zeros(0))
    # per vessel: its first and its second node, the radius of its lumen (mm), kind,
    # bed, role and pathway as the files of a network have them, the nodes that a
    # smooth course runs through before the first and after the second (-1: none), its
    # name in the tissue (0 for a drawn piece) and, for a drawn piece, the row of the
    # drawn table on whose segment it lies (-1 otherwise)
    a: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    b: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    radius: np.ndarray = field(default_factory=lambda: np.zeros(0))
    kind: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    bed: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    role: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    pathway: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    before: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    after: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    name: np.ndarray = field(default_factory=lambda: np.zeros(0, np.uint64))
    segment: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))

    _OF_NODES = ("x", "y", "depth", "warp")
    _OF_VESSELS = (
        "a",
        "b",
        "radius",
        "kind",
        "bed",
        "role",
        "pathway",
        "before",
        "after",
        "name",
        "segment",
    )

    def add_nodes(
        self,
        x: np.ndarray,
        y: np.ndarray,
        depth: np.ndarray | float,
        warp: np.ndarray | float,
    ) -> np.ndarray:
        """Add nodes; their numbers."""
        x = np.atleast_1d(np.asarray(x, dtype=float))
        added = dict(x=x, y=y, depth=depth, warp=warp)
        first = len(self.x)
        for name in self._OF_NODES:
            new = np.broadcast_to(np.asarray(added[name], dtype=float), x.shape)
            setattr(self, name, np.concatenate([getattr(self, name), new]))
        return np.arange(first, first + len(x), dtype=np.int64)

    def add_vessels(
        self,
        a: np.ndarray,
        b: np.ndarray,
        radius: np.ndarray | float,
        kind: np.ndarray | int,
        bed: np.ndarray | int,
        role: np.ndarray | int,
        pathway: np.ndarray | int = -1,
        before: np.ndarray | int = -1,
        after: np.ndarray | int = -1,
        name: np.ndarray | int = 0,
        segment: np.ndarray | int = -1,
    ) -> np.ndarray:
        """Add vessels, each from its node ``a`` to its node ``b``; their numbers in
        the list of the vessels as it stands."""
        a = np.atleast_1d(np.asarray(a, dtype=np.int64))
        added = dict(
            a=a,
            b=b,
            radius=radius,
            kind=kind,
            bed=bed,
            role=role,
            pathway=pathway,
            before=before,
            after=after,
            name=name,
            segment=segment,
        )
        first = len(self.a)
        for column in self._OF_VESSELS:
            held = getattr(self, column)
            new = np.broadcast_to(np.asarray(added[column], dtype=held.dtype), a.shape)
            setattr(self, column, np.concatenate([held, new]))
        return np.arange(first, first + len(a), dtype=np.int64)

    def keep(self, staying: np.ndarray) -> None:
        """Take out the vessels that do not stay; the others keep their order."""
        for column in self._OF_VESSELS:
            setattr(self, column, getattr(self, column)[staying])

    def vessels(self, which: np.ndarray) -> pd.DataFrame:
        """Vessels of the graph as a table: their two nodes and what they are."""
        columns = ("a", "b", "radius", "kind", "bed", "role", "pathway", "name")
        return pd.DataFrame({column: getattr(self, column)[which] for column in columns})


########################
# The build of a field #
########################


@dataclass(frozen=True)
class _GrownBed:
    """One of the three beds that are grown, as it stands in the graph of its field:
    the places that it was given, the bed as growth handed it on, and the number in the
    graph of each of its nodes and of each of its places (-1 for a place to which no
    piece came)."""

    places: beds.Places
    bed: beds.Bed
    node: np.ndarray
    place_node: np.ndarray
    # the vessels of the graph that are its pieces, in their order, as they were
    # numbered when the bed was written
    vessels: np.ndarray

    @property
    def of_bed(self) -> np.ndarray:
        """Which of its nodes are nodes of the bed: no places."""
        return ~self.bed.of_place

    @property
    def xy(self) -> np.ndarray:
        """The nodes of the bed in the plane, (n, 2)."""
        return np.column_stack([self.bed.x[self.of_bed], self.bed.y[self.of_bed]])

    @property
    def nodes(self) -> np.ndarray:
        """The numbers in the graph of the nodes of the bed."""
        return self.node[self.of_bed]


@dataclass(frozen=True)
class _LaidBed:
    """The bed of the nerve fibre layer as it stands in the graph of its field: what
    its generator was given, what it returned, the numbers in the graph of its nodes
    and the vessels of the graph that are its pieces and its joins."""

    request: NerveFibreRequest
    bed: NerveFibreBed
    node: np.ndarray
    vessels: pd.DataFrame


@dataclass(frozen=True)
class _Removed:
    """What the removal of dead branches took out of a graph: the vessels, and the
    record for the description of the network."""

    vessels: pd.DataFrame
    record: dict[str, Any]


@dataclass(frozen=True)
class _Ties:
    """The ties of bare terminals: the vessels that were added, and the record for the
    description of the network."""

    vessels: pd.DataFrame
    record: dict[str, Any]


@dataclass(frozen=True)
class _Courses:
    """Every vessel of the built box in pieces along its course, with the waviness of
    the tissue: the points (the nodes of the graph under their numbers, then the points
    between two nodes), the pieces between them, and the vessel of each piece."""

    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    a: np.ndarray
    b: np.ndarray
    vessel: np.ndarray


@dataclass(frozen=True)
class _Flow:
    """The blood of a network as its solve gives it: the flow of every piece (mm^3 per
    second, positive from its node a to its node b), the pressure of every node (mmHg),
    each NaN where it is not solved, and the record for the description of the
    network."""

    flow: np.ndarray
    pressure: np.ndarray
    record: dict[str, Any]


@dataclass(frozen=True)
class _SideTreesOfTheEye:
    """The side trees of an eye as a field keeps them with the plan of the eye, made
    once and closed to writing: the forest; the lumen of the piece that ends at every
    node (mm, a diameter); for every node the place of the other end of that piece,
    which is the node before it or, for the first node of a tree, its port, and the
    number of its children in the forest; the numbers of the rule; the half axes of the
    fine mesh on which the forest was grown; and how far the longest tree reaches along
    its course from its port, mm."""

    forest: side_trees.Forest
    lumen: np.ndarray
    from_x: np.ndarray
    from_y: np.ndarray
    children: np.ndarray
    rule: side_trees.Rule
    fine_axes: tuple[float, float]
    longest: float
    # of fine trees: the line about the fovea that their tips make, a closed polygon (mm),
    # and the places and kinds of those tips
    rim: np.ndarray | None = None
    tips: np.ndarray | None = None
    # x, y, type and radius of the drawn nodes that are thinner because their vessel ends
    thinner: np.ndarray | None = None


@dataclass
class _SideTreesOfTheBox:
    """The side trees of an eye in the built box of a field, as they stand in its
    graph. For every tree node that the box keeps, in the order of the forest: its
    number in the forest, its node of the graph, and the node of the graph at the other
    end of its piece, -1 for a node whose piece the box does not have, which begins a
    part of a tree without its foot. With them what the places of the superficial bed
    read of the trees, and the counts for the description of the network, to which the
    later steps add theirs."""

    of_forest: np.ndarray
    node: np.ndarray
    upper: np.ndarray
    as_places: places.SideTrees
    record: dict[str, Any]


@dataclass
class _Build:
    """One field while it is built. The steps of a build take it and return it, each
    with what it made under the name of its stage, which is None until then."""

    state: dict[str, Any]
    table: pd.DataFrame
    centre: tuple[float, float]
    side: float
    params: dict[str, Any]
    layers: Layers
    given_plan: EyePlan | None
    generator: Callable[[NerveFibreRequest], NerveFibreBed]
    to_fine_edge: float
    # the built box, and the square of field and margin that is saved
    box: Box
    saved: Box
    key: np.uint64
    lumen: float
    # whether the blood of the network is solved when the network stands
    with_flow: bool = False
    graph: _Graph = field(default_factory=_Graph)
    plan: EyePlan | None = None
    drawn: Drawn | None = None
    fields: BedFields | None = None
    pathways: dict[int, PathwayPlaces] | None = None
    beds: dict[int, _GrownBed | None] = field(
        default_factory=lambda: {bed: None for bed in _GROWN_BEDS}
    )
    between: pd.DataFrame | None = None
    nerve_fibre: _LaidBed | None = None
    doubles: pd.DataFrame | None = None
    removed: _Removed | None = None
    ties: _Ties | None = None
    courses: _Courses | None = None
    result: _Network | None = None
    # what the solve of the blood gave; None also for a field of which none is asked
    flow: _Flow | None = None
    # the side trees of the eye in the built box; None for a field without side trees
    side_trees: _SideTreesOfTheBox | None = None


def _made(stage: _Made | None) -> _Made:
    """What an earlier step of a build made, or an error if that step has not run."""
    if stage is None:
        raise RuntimeError(
            "A step of the build of a field was run before the step whose work it reads."
        )
    return stage


def eye_layers(state: dict[str, Any], layer_params: dict[str, Any] | None = None) -> Layers:
    """The layer model of the eye of a growth state: ``Layers.of_state(state,
    layer_params)``, with ``layer_params`` in place of the defaults of the layer model.
    It is the model that :func:`network` makes where it is given none."""
    return Layers.of_state(state, layer_params)


def _side_tree_rule(p: dict[str, Any]) -> side_trees.Rule:
    """The numbers of the rule of the side trees as the parameters of the beds give
    them, the others as the generator has them: one tree to ``side_tree_port_every`` mm
    of drawn vessel; ``side_tree_apart`` between the two kinds, for a grown node and
    for a forced one; a point served within ``side_tree_served``; the thinnest piece of
    an arterial and of a venous tree ``a1`` and ``v1`` capillary lumens and the widest
    those of ``side_tree_widest``; and the lumen growing from ``side_tree_lumen_length``
    of tree beyond a piece. With the defaults it is ``side_trees.Rule()``. A parameter
    with which no forest can be grown is refused by its name."""
    for name in ("side_tree_port_every", "side_tree_lumen_length"):
        if not p[name] > 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a length above 0 mm, like "
                f"{PARAMS[name]}; got {p[name]}."
            )
    for name in ("side_tree_apart", "side_tree_served"):
        if not p[name] >= 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a distance from 0 mm up, "
                f"like {PARAMS[name]}; got {p[name]}."
            )
    thinnest, widest = (p["a1"], p["v1"]), p["side_tree_widest"]
    if not all(0.0 < thin <= wide for thin, wide in zip(thinnest, widest)):
        raise ValueError(
            "Parameter 'side_tree_widest' of the capillary beds takes the widest piece "
            "of an arterial and of a venous side tree in capillary lumens, like "
            f"{PARAMS['side_tree_widest']}, each not below the thinnest piece of its "
            f"kind, which is 'a1' and 'v1' ({p['a1']} and {p['v1']}, numbers above 0); "
            f"got {widest}."
        )
    return side_trees.Rule(
        port_every=p["side_tree_port_every"],
        apart=p["side_tree_apart"],
        forced_other=p["side_tree_apart"],
        served=p["side_tree_served"],
        lumen_lo_artery=p["a1"],
        lumen_hi_artery=widest[0],
        lumen_lo_vein=p["v1"],
        lumen_hi_vein=widest[1],
        lumen_unit=p["side_tree_lumen_length"],
    )


def _share_of_the_sides(step: float, sprout_every: float) -> float:
    """The share of the nodes of a side tree that are no leaves and send a tip from
    their side: the step of a tree over ``side_tree_sprout_every``, the mm of tree to
    one such tip, and 0 where that parameter is 0."""
    return step / sprout_every if sprout_every > 0.0 else 0.0


def _numbers_of(p: dict[str, Any], prefix: str) -> dict[str, Any]:
    """The parameters whose names begin with ``prefix``, under what follows it."""
    return {name[len(prefix) :]: p[name] for name in p if name.startswith(prefix)}


def _fine_tree_rule(p: dict[str, Any]) -> fine_trees.Rule:
    """The rule of the fine trees with the numbers ``fine_tree_*`` of the parameters."""
    return fine_trees.Rule(**_numbers_of(p, "fine_tree_"))


def _line_rule(p: dict[str, Any]) -> lines.Rule:
    """The rule of the lines of the superficial bed with the numbers ``line_*``."""
    return lines.Rule(**_numbers_of(p, "line_"))


def _with_fine_trees(p: dict[str, Any]) -> dict[str, Any]:
    """The parameters of a field with fine trees, or an error for those with which such a
    field is none: with side trees as well, with every row of the node table drawn, or
    with drawn pieces of more than 0.017 mm."""
    if p["side_trees"]:
        raise ValueError(
            "Parameters 'side_trees' and 'fine_trees' of the capillary beds are both 1: a "
            "field is built with the one or with the other."
        )
    if not p["stems"]:
        raise ValueError(
            "Parameter 'fine_trees' of the capillary beds is 1 and parameter 'stems' is "
            "0: fine trees are built with stems only."
        )
    if not p["tree_piece"] <= _LONGEST_PIECE_UNDER_TREES:
        raise ValueError(
            "Parameter 'tree_piece' of the capillary beds is at most "
            f"{_LONGEST_PIECE_UNDER_TREES} mm where a field is built with fine trees "
            f"('fine_trees' 1), like {PARAMS['tree_piece']}; got {p['tree_piece']}."
        )
    return p


def _in_force(params: dict[str, Any] | None) -> dict[str, Any]:
    """The parameters of the beds in force, or an error for those with which a field
    is none: a margin or a halo below 0, and a longest piece that is no length. A field
    with side trees (``side_trees`` 1) is none with every row of the node table drawn
    (``stems`` 0), with drawn pieces of more than 0.017 mm (``tree_piece``), with a
    parameter of the side trees with which no forest can be grown, and with a
    ``side_tree_sprout_every`` so small that the share of the tree nodes which send a
    tip from their side is no finite number."""
    p = bed_params.parameters(params)
    for name in ("margin", "halo"):
        if not p[name] >= 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a distance from 0 mm up, "
                f"like {PARAMS[name]}; got {p[name]}."
            )
    if not p["piece"] > 0.0:
        raise ValueError(
            "Parameter 'piece' of the capillary beds is a length above 0 mm, like "
            f"{PARAMS['piece']}; got {p['piece']}."
        )
    if p["fine_trees"]:
        return _with_fine_trees(p)
    if not p["side_trees"]:
        return p
    if not p["stems"]:
        raise ValueError(
            "Parameter 'side_trees' of the capillary beds is 1 and parameter 'stems' is "
            "0: side trees are built with stems only. With every row of the node table "
            "drawn, a field with side trees can hold vessels on no way from a drawn "
            "artery to a drawn vein."
        )
    if not p["tree_piece"] <= _LONGEST_PIECE_UNDER_TREES:
        raise ValueError(
            "Parameter 'tree_piece' of the capillary beds is at most "
            f"{_LONGEST_PIECE_UNDER_TREES} mm where a field is built with side trees "
            f"('side_trees' 1), like {PARAMS['tree_piece']}; got {p['tree_piece']}. A "
            "side tree keeps its distances from the walls of the drawn vessels at their "
            "nodes, so the drawn vessels have to come in short pieces."
        )
    if not p["side_tree_sprout_every"] >= 0.0:
        raise ValueError(
            "Parameter 'side_tree_sprout_every' of the capillary beds is a length from "
            "0 mm up, 0 for no tip from the side of a tree, like "
            f"{PARAMS['side_tree_sprout_every']}; got {p['side_tree_sprout_every']}."
        )
    step = _side_tree_rule(p).step
    if not math.isfinite(_share_of_the_sides(step, p["side_tree_sprout_every"])):
        raise ValueError(
            "Parameter 'side_tree_sprout_every' of the capillary beds is the mm of side "
            "tree to one tip from its side, 0 for no such tip, like "
            f"{PARAMS['side_tree_sprout_every']}; got {p['side_tree_sprout_every']}, "
            "with which the share of the tree nodes that send such a tip, the step of a "
            f"tree ({step} mm) over it, is no finite number."
        )
    return p


def check_parameters(params: dict[str, Any] | None) -> None:
    """Whether a field can be built with parameters of the beds, as far as that is known
    without an eye. Nothing is built, no eye is read and nothing is returned: what is
    refused is refused with ``ValueError``, by the name of the parameter and in the
    words in which :func:`check_field` and :func:`network` refuse it.

    ``params`` are overrides of ``PARAMS`` or the parameters of the beds in force;
    None stands for the defaults. Refused: what ``bed_params.parameters`` refuses (what
    is no dictionary, a name that the beds do not have, a value of another kind than
    its default, a list of another length, a switch that is neither 0 nor 1); a margin
    or a halo below 0; a longest piece (``piece``) that is no length above 0; and of a
    field with side trees (``side_trees`` 1) every row of the node table drawn
    (``stems`` 0), drawn pieces of more than 0.017 mm (``tree_piece``), a parameter of
    the side trees with which no forest can be grown, and a ``side_tree_sprout_every``
    with which the share of the tree nodes that send a tip from their side is no
    finite number.

    What only a build finds is not known here, because it takes the eye or the field
    to find it: a field that does not lie on the fine mesh of its eye, which
    :func:`check_field` asks of a growth state; a halo that is too small for a field
    beside the fovea; a halo below the longest side tree of the eye and a plan that
    keeps the side trees of another fine mesh, both of which need the forest of the
    eye; and a wrong value of a rule of a tip, one of the net between side trees among
    them, which the growth of a bed refuses under the name of the rule. Nor is what the
    plan of an eye and the fields of a box refuse of the parameters that they read, as
    a longest piece of a stem that is no length (``stem_piece``): that is refused where
    the plan or the fields are made.
    """
    _in_force(params)


def _centre_and_side(centre: tuple[float, float], side: float) -> tuple[float, float, float]:
    """The centre and the side of a field as three numbers, or an error."""
    try:
        numbers = all(isinstance(value, Real) for value in centre)
        cx, cy = (float(value) if numbers else math.nan for value in centre)
    except (TypeError, ValueError):
        cx = cy = math.nan
    if not (math.isfinite(cx) and math.isfinite(cy)):
        raise ValueError(
            f"The centre of a field is x and y in mm, two finite numbers; got {centre!r}."
        )
    a_number = isinstance(side, Real) and not isinstance(side, (bool, np.bool_))
    if not (a_number and 0.0 < side < math.inf):
        raise ValueError(f"The side of a field is a length above 0 mm; got {side!r}.")
    return cx, cy, float(side)


def check_field(
    state: dict[str, Any], centre: tuple[float, float], side: float, params: dict[str, Any]
) -> float:
    """Whether a field can be built on the eye of a growth state, and how much room it
    has: the room, in mm, between the saved square and the edge of the finely meshed
    part of the retina.

    The capillary beds are grown on the fine mesh of tissue sites, which the engine
    lays within an ellipse about the fovea (its parameter ``fine_axes``). A field with
    its margin has to lie in that ellipse less ``fine_inset`` on either axis: with (a,
    b) the two half axes, every corner (x, y) of the saved square has hypot(x / (a -
    fine_inset), y / (b - fine_inset)) <= 1, or the field is refused with
    ``ValueError``. The room is (1 - the largest hypot(x / a, y / b) of the four
    corners) times the smaller half axis: a measure of how far the square lies inside
    the ellipse, not a distance. The halo that is built beyond the margin is not held
    to the ellipse.

    ``centre`` is (x, y) in mm and ``side`` the side of the field in mm; ``params``
    are the parameters of the beds in force or overrides of ``PARAMS``, of which
    ``margin`` and ``fine_inset`` are read. Parameters with which a field is none are
    refused as a field refuses them where it is begun, side trees with every row of
    the node table drawn among them (``side_trees`` 1 with ``stems`` 0);
    :func:`check_parameters` refuses the same where there is no eye yet. What a field
    with side trees refuses only where it is built, when the forest of its eye is
    there, is not asked here: a halo below the longest side tree of the eye, and a
    plan that keeps the side trees of another fine mesh.
    """
    cx, cy, side = _centre_and_side(centre, side)
    p = _in_force(params)
    try:
        axis_x, axis_y = (float(value) for value in state["params"]["fine_axes"])
    except (KeyError, IndexError, TypeError, ValueError):
        raise ValueError(
            "A field is checked against the eye of a growth state, as plexus.init_state "
            "and plexus.run give it; this one does not say where the fine mesh of its "
            "tissue ends (state['params']['fine_axes'])."
        ) from None
    half, inset = side / 2 + p["margin"], p["fine_inset"]
    corners = [(cx + sx * half, cy + sy * half) for sx in (-1, 1) for sy in (-1, 1)]
    if not (axis_x > inset and axis_y > inset):
        raise ValueError(
            f"The fine mesh of this eye has the half axes {axis_x} and {axis_y} mm, which "
            f"leave nothing inside an inset of {inset} mm (fine_inset)."
        )
    outside = max(math.hypot(x / (axis_x - inset), y / (axis_y - inset)) for x, y in corners)
    if outside > 1.0:
        raise ValueError(
            f"A field of {side} mm at ({cx}, {cy}) with its margin of {p['margin']} mm "
            f"does not lie on the finely meshed part of the retina, an ellipse about the "
            f"fovea with the half axes {axis_x} and {axis_y} mm, less {inset} mm: a "
            "corner of it lies outside. The capillary beds are grown on the fine mesh "
            "alone."
        )
    reach = max(math.hypot(x / axis_x, y / axis_y) for x, y in corners)
    return float((1.0 - reach) * min(axis_x, axis_y))


def unfinished(state: dict[str, Any]) -> str:
    """Why the eye of a growth state is no finished eye; nothing if it is one.

    An eye is finished when its development is complete and was not ended by the step
    limit of the growth engine (``max_steps``), which stops development whatever its
    state: the engine calls that complete as well, but the retina may then not be
    vascularised. The capillary beds are those of a finished eye, so a field of any
    other is refused (:func:`network`). The words are those in which a dataset and a
    simulation say the same of an eye (``dataset.unfinished``), and a test holds the
    two together. A state that does not say whether its eye is finished is refused
    with ``ValueError``.
    """
    try:
        done, step, day = bool(state["done"]), int(state["step"]), state["time_days"]
        limit = int(state["params"]["max_steps"])
    except (KeyError, IndexError, TypeError, ValueError):
        raise ValueError(
            "A field is built on the eye of a growth state, as plexus.init_state and "
            "plexus.run give it; this one does not say whether the development of its "
            "eye is complete (state['done'], state['step'], state['time_days'] and "
            "state['params']['max_steps'])."
        ) from None
    if not done:
        return f"its development is not complete at step {step}"
    if step >= limit:
        return (
            f"its development was ended by the step limit of the growth engine (max_steps "
            f"= {limit}) on day {day:g}, which may be before its retina was vascularised"
        )
    return ""


def _begin(
    state: dict[str, Any],
    nodes: pd.DataFrame,
    centre: tuple[float, float],
    side: float,
    params: dict[str, Any] | None,
    layers: Layers | None,
    plan: EyePlan | None,
    flow: bool,
    nerve_fibre_bed: Callable[[NerveFibreRequest], NerveFibreBed] | None,
) -> _Build:
    """A field before its first step: what it is built of, held to what a field can
    be built of."""
    if not isinstance(flow, (bool, np.bool_)):
        raise ValueError(
            "Whether the flow of a network is solved is said with True or False "
            f"(flow); got {flow!r}."
        )
    try:
        seed = operator.index(state["seed"])
    except (KeyError, IndexError, TypeError):
        raise ValueError(
            "A field is built on the eye of a growth state, as plexus.init_state and "
            f"plexus.run give it; got {type(state).__name__} without the seed of an eye."
        ) from None
    if plan is not None:
        if not isinstance(plan, EyePlan):
            raise ValueError(
                "The plan of a field is the plan of its eye, a wiring.EyePlan as "
                f"wiring.eye_plan gives it; got {type(plan).__name__}."
            )
        in_force = _in_force(plan.params if params is None else params)
        if in_force != plan.params:
            other = sorted(name for name in in_force if in_force[name] != plan.params[name])
            raise ValueError(
                f"This plan was made with other parameters than the field is: {other} "
                "differ. A plan is made with the parameters of the fields that read it; "
                "without parameters a field takes those of its plan."
            )
        if layers is not None and (
            not isinstance(layers, Layers) or layers.describe() != plan.layers.describe()
        ):
            raise ValueError(
                "These layers are not the layer model of the plan: a field is built on "
                "the layers that its plan was made with (plan.layers), and the two "
                "describe themselves otherwise (Layers.describe)."
            )
        layers = plan.layers
    else:
        in_force = _in_force(params)
        if layers is None:
            layers = eye_layers(state)
        elif not isinstance(layers, Layers):
            raise ValueError(
                "The layers of a field are the layer model of its eye, a layers.Layers; "
                f"got {type(layers).__name__}."
            )
    if layers.seed != seed or (plan is not None and plan.seed != seed):
        of_the_plan = plan is not None and plan.seed != seed
        whose = "The plan of this field is that" if of_the_plan else "The layers are those"
        raise ValueError(
            f"{whose} of another eye than the growth state, which is the eye of seed "
            f"{seed}."
        )
    not_finished = unfinished(state)
    if not_finished:
        raise ValueError(
            f"A field is built on a finished eye, and the eye of seed {seed} is none: "
            f"{not_finished}. The capillary beds are grown between the arterioles and "
            "venules of an eye whose development is complete: grow the eye to its end "
            "(plexus.run), or give the growth engine more steps."
        )
    if not isinstance(nodes, pd.DataFrame):
        raise ValueError(
            "A field is built of the node table of its eye, a DataFrame as "
            f"network.vessel_network gives it; got {type(nodes).__name__}."
        )
    if plan is not None and (
        plan.drawn_record["rows_of_the_node_table"] != len(nodes)
        or _plain(nodes.attrs.get("anat")) != _plain(plan.anat)
    ):
        raise ValueError(
            "This plan was not made of this node table: the two differ in the number of "
            "their rows or in the landmarks of the eye that the table carries. A field "
            "is built of the node table that its plan was made of."
        )
    generator = nerve_fibre.radial_capillaries if nerve_fibre_bed is None else nerve_fibre_bed
    if not callable(generator):
        raise ValueError(
            "The bed of the nerve fibre layer is made by a function that is given a "
            f"NerveFibreRequest and returns a NerveFibreBed; got {generator!r}."
        )
    if flow:
        _blood(in_force)
        _tissue(state)
    cx, cy, side = _centre_and_side(centre, side)
    to_fine_edge = check_field(state, (cx, cy), side, in_force)
    saved_half = side / 2 + in_force["margin"]
    half = side / 2 + in_force["margin"] + in_force["halo"]
    return _Build(
        state=state,
        table=nodes,
        centre=(cx, cy),
        side=side,
        params=in_force,
        layers=layers,
        given_plan=plan,
        generator=generator,
        to_fine_edge=to_fine_edge,
        box=(cx - half, cx + half, cy - half, cy + half),
        saved=(cx - saved_half, cx + saved_half, cy - saved_half, cy + saved_half),
        key=tissue.seed_key(seed),
        lumen=_UM * layers.traits["lumen"],
        with_flow=bool(flow),
    )


##################################
# The eye in the box of a field  #
##################################


def _plan_of_the_eye(build: _Build) -> _Build:
    """The plan of the eye: the one that was given, or the one of the growth state and
    its node table with the parameters and the layers of the field."""
    build.plan = build.given_plan
    if build.plan is None:
        build.plan = wiring.eye_plan(build.state, build.table, build.params, build.layers)
    return build


def _drawn_vessels(build: _Build) -> _Build:
    """The drawn vessels of the built box in pieces, each node at its depth: the first
    nodes and the first vessels of the graph. A drawn piece runs from the side of its
    row to the side of the parent, has the lumen and the type of its segment and the
    role of its row of the drawn table, and takes nothing of the waviness."""
    plan = _made(build.plan)
    build.drawn = drawn = fields.drawn(plan, build.box, build.params)
    table = plan.table
    of_segment = {
        name: table[name].to_numpy()[drawn.segment] for name in ("radius", "vtype", "role")
    }
    # a stem belongs to the pathway on whose twig it lies
    name_of = np.full(len(table), -1, dtype=np.int64)
    name_of[plan.pathways["terminal"].to_numpy()] = plan.pathways["name"].to_numpy()
    twig = table["twig"].to_numpy()[drawn.segment]
    on_a_twig = (of_segment["role"] == _STEM) & (twig >= 0)
    pathway = np.where(on_a_twig, name_of[np.maximum(twig, 0)], -1)
    build.graph.add_nodes(drawn.x, drawn.y, drawn.depth, 0.0)
    build.graph.add_vessels(
        drawn.a,
        drawn.b,
        of_segment["radius"],
        of_segment["vtype"],
        _SUPERFICIAL,
        of_segment["role"],
        pathway,
        segment=drawn.segment,
    )
    return build


def _widest_edge(of_box: BedFields) -> float:
    """The largest radius (mm), in any direction, of the inner edges of the three
    beds as the box reads them."""
    theta = np.linspace(-np.pi, np.pi, _EDGE_DIRECTIONS, endpoint=False)
    return max(float(of_box.edge_radius(bed, theta).max()) for bed in _GROWN_BEDS)


def _holds_the_fovea(build: _Build) -> bool:
    """Whether the fovea lies inside the built box."""
    (cx, cy), (x0, x1, _, _) = build.centre, build.box
    half = 0.5 * (x1 - x0)
    return abs(cx) < half and abs(cy) < half


def _fields_of_the_box(build: _Build) -> _Build:
    """What the beds read of the eye in the built box. A field that the halo cannot
    hold is refused here: the innermost vessels of a bed are marked only in a box that
    holds the fovea, so a field that can save such a vessel has to be built on one."""
    build.fields = of_box = BedFields(
        _made(build.plan), _made(build.drawn), build.box, build.params
    )
    x0, x1, y0, y1 = build.saved
    from_fovea = math.hypot(max(x0, -x1, 0.0), max(y0, -y1, 0.0))
    innermost = _widest_edge(of_box) + build.params["ring_depth"]
    if from_fovea < innermost and not _holds_the_fovea(build):
        raise ValueError(
            f"A field of {build.side} mm at {build.centre} saves tissue {from_fovea:.3f} "
            f"mm from the fovea, where the innermost vessels of a bed can lie (within "
            f"{innermost:.3f} mm of it in this eye), and its built box does not hold the "
            f"fovea, about which these vessels are found: the halo of "
            f"{build.params['halo']} mm is too small for this field."
        )
    return build


#############################
# The side trees of the eye #
#############################


def _fine_axes(state: dict[str, Any]) -> tuple[float, float]:
    """The two half axes (mm) of the fine mesh of the eye of a growth state."""
    axis_x, axis_y = (float(value) for value in state["params"]["fine_axes"])
    return axis_x, axis_y


def _grown_side_trees(build: _Build) -> _SideTreesOfTheEye:
    """The side trees of the eye of a build, grown on its drawn vessels over the whole
    fine mesh (``side_trees.grow``), with their lumens.

    The drawn vessels are those of the box about the fine mesh, in the pieces of
    ``fields.drawn``. A tree node and a point of tissue that asks for a tree may stand
    on the fine mesh less ``fine_inset``, 0.012 mm and more outside the declared
    outline of the avascular zone and farther than 1.05 disc radii from the centre of
    the disc. Every drawn node may send a tree but those on the twig of a terminal
    whose pathway has no part in the superficial bed
    (``places.superficial_pathways``): a node belongs to the segment of the piece
    whose end away from the root it is. The lumens are those of the capillary lumen of
    the eye and of the radius of the drawn vessel at every port.
    """
    plan, p = _made(build.plan), build.params
    axis_x, axis_y = _fine_axes(build.state)
    box = (-axis_x, axis_x, -axis_y, axis_y)
    drawn = fields.drawn(plan, box, p)
    of_eye = BedFields(plan, drawn, box, p)
    inset = p["fine_inset"]
    disc_x, disc_y = float(plan.anat["disc"][0]), float(plan.anat["disc"][1])
    from_disc = _TREES_FROM_THE_DISC * float(plan.anat["disc_radius"])

    def allowed(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Where a tree node and an asking point may stand."""
        ex, ey = x / (axis_x - inset), y / (axis_y - inset)
        fine = ex * ex + ey * ey <= 1.0
        fine &= of_eye.outside(_SUPERFICIAL, x, y) >= _TREES_FROM_THE_ZONE
        dx, dy = x - disc_x, y - disc_y
        fine &= dx * dx + dy * dy > from_disc * from_disc
        return fine

    twig = plan.table["twig"].to_numpy()
    of_terminal = np.ones(len(twig), dtype=bool)
    of_terminal[plan.pathways["terminal"].to_numpy()] = places.superficial_pathways(plan)
    piece_of = np.full(len(drawn.x), -1, dtype=np.int64)
    piece_of[drawn.a] = np.arange(len(drawn.a))
    segment = np.where(piece_of >= 0, drawn.segment[np.maximum(piece_of, 0)], -1)
    on_twig_of = np.where(segment >= 0, twig[np.maximum(segment, 0)], -1)
    sends = np.ones(len(drawn.x), dtype=bool)
    sends[on_twig_of >= 0] = of_terminal[on_twig_of[on_twig_of >= 0]]

    rule = _side_tree_rule(p)
    forest = side_trees.grow(
        build.key,
        drawn.x,
        drawn.y,
        drawn.radius,
        drawn.vtype,
        drawn.a,
        drawn.b,
        allowed,
        box,
        rule,
        sends=sends,
    )
    lumen = side_trees.lumens(forest, build.lumen, drawn.radius[forest.port_node], rule)
    has_parent, above = forest.parent >= 0, np.maximum(forest.parent, 0)
    from_x = np.where(has_parent, forest.x[above], forest.port_x[forest.tree])
    from_y = np.where(has_parent, forest.y[above], forest.port_y[forest.tree])
    children = np.bincount(forest.parent[has_parent], minlength=len(forest.parent))
    for entry in dataclasses.fields(forest):
        held = getattr(forest, entry.name)
        if isinstance(held, np.ndarray):
            held.setflags(write=False)
    for held in (lumen, from_x, from_y, children):
        held.setflags(write=False)
    return _SideTreesOfTheEye(
        forest=forest,
        lumen=lumen,
        from_x=from_x,
        from_y=from_y,
        children=children,
        rule=rule,
        fine_axes=(axis_x, axis_y),
        longest=float(forest.along.max()) if len(forest.along) else 0.0,
    )


def _box_of_the_trees(build: _Build) -> Box:
    """The box in which the fine trees of an eye are grown: the one about its fine mesh."""
    axis_x, axis_y = _fine_axes(build.state)
    return (-axis_x, axis_x, -axis_y, axis_y)


def _grown_fine_trees(build: _Build) -> _SideTreesOfTheEye:
    """The fine trees of the eye of a build, grown on its drawn vessels over the whole
    fine mesh (``fine_trees.grow``), with their lumens and with the rim of the avascular
    zone that their tips make.

    The drawn vessels are those of the box about the fine mesh, in the pieces of
    ``fields.drawn``. A fine vessel may stand on the fine mesh less ``fine_inset``, outside
    the declared outline of the avascular zone and farther than 1.05 disc radii from the
    centre of the disc; what arrives at the zone ends on that outline.
    """
    plan, p = _made(build.plan), build.params
    axis_x, axis_y = _fine_axes(build.state)
    box = _box_of_the_trees(build)
    drawn = fields.drawn(plan, box, p)
    of_eye = BedFields(plan, drawn, box, p)
    inset = p["fine_inset"]
    disc_x, disc_y = float(plan.anat["disc"][0]), float(plan.anat["disc"][1])
    from_disc = _TREES_FROM_THE_DISC * float(plan.anat["disc_radius"])

    def allowed(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Where a fine vessel may stand."""
        ex, ey = x / (axis_x - inset), y / (axis_y - inset)
        fine = ex * ex + ey * ey <= 1.0
        near = np.hypot(x, y) < 2.0
        if near.any():
            fine[near] &= of_eye.outside(_SUPERFICIAL, x[near], y[near]) >= 0.0
        dx, dy = x - disc_x, y - disc_y
        return fine & (dx * dx + dy * dy > from_disc * from_disc)

    rule = _fine_tree_rule(p)
    grown = fine_trees.grow(
        build.key,
        drawn.x,
        drawn.y,
        drawn.radius,
        drawn.vtype,
        drawn.a,
        drawn.b,
        allowed,
        box,
        build.lumen,
        rule,
        outline=of_eye.outline,
    )
    forest = side_trees.Forest(
        **{
            entry.name: getattr(grown, entry.name)
            for entry in dataclasses.fields(side_trees.Forest)
        }
    )
    has_parent, above = forest.parent >= 0, np.maximum(forest.parent, 0)
    from_x = np.where(has_parent, forest.x[above], forest.port_x[forest.tree])
    from_y = np.where(has_parent, forest.y[above], forest.port_y[forest.tree])
    children = np.bincount(forest.parent[has_parent], minlength=len(forest.parent))
    for entry in dataclasses.fields(forest):
        held = getattr(forest, entry.name)
        if isinstance(held, np.ndarray):
            held.setflags(write=False)
    for held in (grown.lumen, from_x, from_y, children, grown.rim, grown.tips):
        held.setflags(write=False)
    return _SideTreesOfTheEye(
        forest=forest,
        lumen=grown.lumen,
        from_x=from_x,
        from_y=from_y,
        children=children,
        rule=rule,
        fine_axes=(axis_x, axis_y),
        longest=float(rule.farthest),
        rim=grown.rim,
        tips=grown.tips,
        thinner=np.column_stack([drawn.x, drawn.y, drawn.vtype, grown.thinned])[
            grown.thinned < drawn.radius
        ],
    )


def _side_trees_of_the_eye(build: _Build) -> _SideTreesOfTheEye:
    """The side trees of the eye of a build, or its fine trees: those that its plan keeps,
    grown when the first field that is built with them asks for them. A plan that keeps
    the trees of another fine mesh than the growth state of the field has is refused."""
    fine = bool(build.params["fine_trees"])
    kept = _made(build.plan).kept(
        _FINE_KEPT_WITH_THE_PLAN if fine else _KEPT_WITH_THE_PLAN,
        functools.partial(_grown_fine_trees if fine else _grown_side_trees, build),
    )
    axes = _fine_axes(build.state)
    if axes != kept.fine_axes:
        raise ValueError(
            "The side trees that this plan keeps were grown on a fine mesh with the half "
            f"axes {kept.fine_axes} mm, and the growth state of this field has "
            f"{axes} mm (state['params']['fine_axes']): a plan and the side trees that "
            "it keeps serve the fields of one growth state."
        )
    return kept


def _ports_of_the_box(forest: side_trees.Forest, drawn: Drawn) -> np.ndarray:
    """For every tree of a forest the node of the drawn vessels of a box that is its
    port, -1 for a tree whose port is none of them: found by the place of the port as
    64-bit numbers and its vessel type (``side_trees.cut``, asked over all that the
    drawn nodes span)."""
    here = np.full(len(forest.port_x), -1, dtype=np.int64)
    if len(drawn.x):
        span = (drawn.x.min(), drawn.x.max(), drawn.y.min(), drawn.y.max())
        found = side_trees.cut(forest, drawn.x, drawn.y, drawn.vtype, span)
        first = found["parent"] < 0
        here[found["tree"][first]] = found["port"][first]
    return here


def _with_thin_ends(build: _Build, drawn: fields.Drawn, thinner: np.ndarray) -> fields.Drawn:
    """The drawn vessels of the box with the radii that the ends of vessels have in the eye."""
    radius = drawn.radius.copy()
    for kind in (ARTERY, VEIN):
        mine, held = np.flatnonzero(drawn.vtype == kind), thinner[thinner[:, 2] == kind]
        if len(mine) and len(held):
            off, near = cKDTree(held[:, :2]).query(np.column_stack([drawn.x, drawn.y])[mine])
            same = off == 0.0
            radius[mine[same]] = np.minimum(radius[mine[same]], held[near[same], 3])
    of_piece = slice(0, len(drawn.a))
    build.graph.radius[of_piece] = np.minimum(build.graph.radius[of_piece], radius[drawn.a])
    return dataclasses.replace(drawn, radius=radius)


def _side_trees_of_the_box(build: _Build) -> _Build:
    """The side trees of the eye in the built box, for a field that is built with them
    (``side_trees`` 1); a field without them is returned as it was given.

    The trees are those of the eye (:func:`_side_trees_of_the_eye`), and a field is
    refused whose halo is smaller than the longest of them along its course. Kept is
    every tree node in the box on which the beds are grown (``side_trees.cut_by_node``
    on the padded box), in the order of the forest: the nodes come into the graph
    after the drawn ones and before anything of a bed, and so do the pieces. A piece
    runs from the node before, or from the drawn node of the port for the first node
    of a tree, to the node; it has half the lumen of the forest for its radius, the
    kind of its tree, the label of the superficial bed, the role of an arteriole or of
    a venule of a bed, the name of its node and no pathway. A kept node whose parent
    is not kept begins a part of a tree without its foot and has no piece.

    A node nearer to its port along the tree than 0.06 mm lies between the depth of
    its port and that of the superficial sheet by its share of that length; a node at
    or beyond it has the depth of the sheet as the fields give it. Its share of the
    waviness of the tissue is that share, 1 at the most, times the share that a node
    of the superficial bed takes at its place.

    Then the fields are told the pieces of all the side trees of the eye, whose length
    near a cell is taken off what the superficial bed is asked there
    (``BedFields.set_side_trees``).
    """
    if not (build.params["side_trees"] or build.params["fine_trees"]):
        return build
    drawn, of_box, graph = _made(build.drawn), _made(build.fields), build.graph
    of_eye = _side_trees_of_the_eye(build)
    if of_eye.rim is not None:
        of_box.set_rim(of_eye.rim)
    if of_eye.thinner is not None and len(of_eye.thinner):
        drawn = build.drawn = _with_thin_ends(build, drawn, of_eye.thinner)
    forest, halo = of_eye.forest, build.params["halo"]
    if halo < of_eye.longest:
        raise ValueError(
            f"Parameter 'halo' of the capillary beds is {halo} mm, and the longest side "
            f"tree of this eye reaches {of_eye.longest:.3f} mm along its course: a field "
            "with side trees is built with a halo of at least that, so that no part of a "
            "tree whose foot lies outside the built box reaches what is saved."
        )
    found = side_trees.cut_by_node(forest, drawn.x, drawn.y, drawn.vtype, of_box.padded_box)
    of_forest, parent, first = found["of_forest"], found["parent"], found["first"]
    x, y, along = found["x"], found["y"], found["along"]
    kind = found["vtype"]
    port = _ports_of_the_box(forest, drawn)[forest.tree[of_forest]]
    without_port = first & (port < 0)
    if without_port.any():
        raise RuntimeError(
            f"{int(without_port.sum())} first nodes of side trees lie in the box on which "
            "the beds are grown and their ports are no drawn nodes of the box: the drawn "
            "vessels of a box were to hold the port of every such node."
        )
    blended = along < _TREE_BLEND
    if (blended & (port < 0)).any():
        raise RuntimeError(
            f"{int((blended & (port < 0)).sum())} nodes of side trees lie nearer to their "
            f"port along the tree than {_TREE_BLEND} mm and their ports are no drawn nodes "
            "of the box: the depth of such a node is read from its port."
        )
    share = np.minimum(along / _TREE_BLEND, 1.0)
    sheet = of_box.depth(_SUPERFICIAL, x, y)
    at_port = drawn.depth[np.maximum(port, 0)]
    depth = np.where(blended, at_port + share * (sheet - at_port), sheet)
    wavy = build.params["fine_tree_waviness"] if build.params["fine_trees"] else 1.0
    node = graph.add_nodes(x, y, depth, wavy * share * of_box.warp_share(x, y))
    has_piece = (parent >= 0) | first
    upper = np.where(parent >= 0, node[np.maximum(parent, 0)], np.where(first, port, -1))
    lumen = of_eye.lumen[of_forest]
    role = np.where(kind == ARTERY, _ARTERIOLE_OF_A_BED, _VENULE_OF_A_BED)
    graph.add_vessels(
        upper[has_piece],
        node[has_piece],
        0.5 * lumen[has_piece],
        kind[has_piece],
        _SUPERFICIAL,
        role[has_piece],
        name=found["name"][has_piece],
    )
    of_box.set_side_trees(forest.x, forest.y, of_eye.from_x, of_eye.from_y, _TAKE_OFF_PASSES)

    step = of_eye.rule.step
    sprout_every = build.params["side_tree_sprout_every"] if build.params["side_trees"] else 0.0
    without_foot = (parent < 0) & ~first
    in_such_a_part = np.zeros(len(x), dtype=bool)
    for number, above in enumerate(parent.tolist()):
        # a parent stands before its children
        in_such_a_part[number] = without_foot[number] if above < 0 else in_such_a_part[above]
    build.side_trees = _SideTreesOfTheBox(
        of_forest=of_forest,
        node=node,
        upper=upper,
        as_places=places.SideTrees(
            x=x,
            y=y,
            from_x=of_eye.from_x[of_forest],
            from_y=of_eye.from_y[of_forest],
            vessel=kind,
            name=found["name"],
            node=node,
            leaf=of_eye.children[of_forest] == 0,
            sprout_share=_share_of_the_sides(step, sprout_every),
        ),
        record={
            "tree_nodes_kept": int(len(x)),
            "trees_with_a_node_kept": int(found["trees_with_a_node_kept"]),
            "parts_without_their_foot": int(without_foot.sum()),
            "nodes_in_parts_without_their_foot": int(in_such_a_part.sum()),
            "pieces": int(has_piece.sum()),
        },
    )
    return build


################################
# The three beds that are grown #
################################


def _stands(build: _Build, bed: int) -> beds.Mask:
    """Where a bed stands, as the bed above it asks: outside the margin of what the
    bed may not enter, and where at least ``least_length`` is asked of it."""
    of_box, least = _made(build.fields), build.params["least_length"]

    def there(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return (of_box.barrier(bed, x, y)[0] <= 0.0) & (of_box.length(bed, x, y) >= least)

    return there


def _nodes_above(build: _Build, above: tuple[int, ...]) -> tuple[cKDTree | None, np.ndarray]:
    """The nodes of the beds ``above`` (no places) as a tree to search in the plane,
    with their numbers in the graph; no tree where these beds have no node."""
    grown = [_made(build.beds[bed]) for bed in above]
    grown = [bed for bed in grown if bed.of_bed.any()]
    if not grown:
        return None, np.zeros(0, dtype=np.int64)
    return (
        cKDTree(np.vstack([bed.xy for bed in grown])),
        np.concatenate([bed.nodes for bed in grown]),
    )


def _in_reach_of(build: _Build, tree: cKDTree | None) -> beds.Mask | None:
    """Whether a node of a bed above lies within ``rise_reach`` of places, as the
    growth of a deeper bed asks it; None where the box does not apply the rules of the
    fovea or no bed above has a node."""
    reach = build.params["rise_reach"]
    if tree is None or not _made(build.fields).near_fovea:
        return None

    def near(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        distance, _ = tree.query(np.column_stack([x, y]), distance_upper_bound=reach)
        return np.isfinite(distance)

    return near


def _lumen_at(build: _Build, x: np.ndarray, y: np.ndarray, draw: int) -> np.ndarray:
    """The radius (mm) of a capillary that is named by the 1 um cell of a place and
    the number of a draw: half the capillary lumen of the eye, times a factor of its
    own that is held within ``lumen_clip``."""
    p = build.params
    own = tissue.hash_normal(
        build.key, tissue.STREAMS["lumen"], *tissue.cell_names(x, y), draw
    )
    return 0.5 * build.lumen * np.clip(np.exp(p["vessel_lumen_sd"] * own), *p["lumen_clip"])


def _named_by_its_ends(
    build: _Build, a: np.ndarray, b: np.ndarray, role: np.ndarray | int
) -> np.ndarray:
    """The names in the tissue of vessels between beds and of ties: a hash of the role
    and of the 1 um cells of the two ends as they stand in the graph, the end first
    whose (x, y, depth) is the smaller."""
    graph = build.graph
    a, b = np.asarray(a, dtype=np.int64), np.asarray(b, dtype=np.int64)
    place = [graph.x, graph.y, graph.depth]
    later = np.zeros(len(a), dtype=bool)
    decided = np.zeros(len(a), dtype=bool)
    for of in place:
        later |= ~decided & (of[b] < of[a])
        decided |= of[b] != of[a]
    first, second = np.where(later, b, a), np.where(later, a, b)
    return tissue.hash_u64(
        build.key,
        tissue.STREAMS["strand"],
        np.broadcast_to(np.asarray(role, dtype=np.int64), a.shape),
        *tissue.cell_names(graph.x[first], graph.y[first]),
        *tissue.cell_names(graph.x[second], graph.y[second]),
    )


def _add_between(
    build: _Build,
    a: np.ndarray,
    b: np.ndarray,
    radius: np.ndarray | float,
    role: int,
    pathway: np.ndarray | int = -1,
    bed: int = _BETWEEN_BEDS,
) -> np.ndarray:
    """Add vessels that no bed made, each from its node ``a`` to its node ``b``: they
    have the kind of their role and are named by their ends."""
    a, b = np.atleast_1d(np.asarray(a, np.int64)), np.atleast_1d(np.asarray(b, np.int64))
    (kind,) = interchange.ROLE_KINDS[role]
    name = _named_by_its_ends(build, a, b, role)
    return build.graph.add_vessels(a, b, radius, kind, bed, role, pathway, name=name)


def _write_bed(build: _Build, label: int, standing: beds.Places, bed: beds.Bed) -> None:
    """Write a grown bed into the graph of the field. A place that is a node of the
    graph already keeps its number, every other node of the bed is new; the pieces run
    as the bed hands them on."""
    graph = build.graph
    node = np.full(len(bed.x), -1, dtype=np.int64)
    reached = np.flatnonzero(bed.place_node >= 0)
    node[bed.place_node[reached]] = np.asarray(standing.node, dtype=np.int64)[reached]
    new = node < 0
    node[new] = graph.add_nodes(bed.x[new], bed.y[new], bed.depth[new], bed.warp[new])
    vessels = graph.add_vessels(
        node[bed.a],
        node[bed.b],
        bed.radius,
        bed.kind,
        label,
        bed.role,
        bed.pathway,
        name=bed.name,
    )
    place_node = np.where(bed.place_node >= 0, node[np.maximum(bed.place_node, 0)], -1)
    build.beds[label] = _GrownBed(standing, bed, node, place_node, vessels)


def _rules_between_side_trees(p: dict[str, Any]) -> dict[str, Any]:
    """The parameters with which the superficial bed is grown between side trees, a
    dictionary of their own: the first entry of eleven rules of a tip, that of the
    superficial bed, is the value of the parameter whose name is ``net_`` and the name
    of the rule; the life of a tip is ``net_life``; and no piece becomes wider by what
    it gathers (``widest_venous`` and ``widest_arterial`` read as 1), so that the
    arterioles and venules of that bed are its side trees. The entries of the two
    deeper beds and every other parameter are those given, and ``p`` is left as it
    is."""
    between = dict(p)
    for name in _RULES_OF_THE_NET:
        between[name] = (p[f"net_{name}"], *p[name][1:])
    between["life"] = p["net_life"]
    between["widest_venous"] = between["widest_arterial"] = 1.0
    return between


def _grow(
    build: _Build,
    label: int,
    standing: beds.Places,
    rules: dict[str, Any] | None = None,
    **given: Any,
) -> None:
    """Grow one bed from the fields of the box and its places, and write it into the
    graph. In a box that holds the fovea and applies its rules the innermost vessels of
    the bed are marked, about the fovea and at the inner edge of the bed. The bed is
    grown with the parameters of the build, or with those of ``rules`` in their
    place."""
    of_box, layers = _made(build.fields), build.layers
    if of_box.near_fovea:
        given["inner_limit"] = functools.partial(of_box.edge_radius, label)
        if _holds_the_fovea(build):
            given["centre"] = (0.0, 0.0)
    if label == _INTERMEDIATE:
        # the depth of this bed follows from its graph: that of a place is not read
        depth = functools.partial(layers.bed_depth, label)
    else:
        depth = functools.partial(of_box.depth, label)
    bed = beds.grow_bed(
        build.key,
        label,
        of_box.padded_box,
        functools.partial(of_box.length, label),
        depth,
        functools.partial(of_box.barrier, label),
        functools.partial(of_box.axis, label),
        standing,
        build.params if rules is None else rules,
        build.lumen,
        layers.params[_PLATEAU[label]],
        **given,
    )
    _write_bed(build, label, standing, bed)


def _capillaries_of_tips(
    build: _Build, label: int, tree: cKDTree | None, above: np.ndarray
) -> None:
    """The capillaries where a tip changed beds. From the end of every tip that left
    the bed above, to the node that its arrival became in this bed, if a piece came to
    it; and to the end of every tip of this bed that joined a bed above, from the
    nearest node of the beds above (``tree``, with the numbers ``above``)."""
    grown, upper = _made(build.beds[label]), _made(build.beds[label - 1])
    reach = build.params["rise_reach"] * _RISE_SLACK
    dives = upper.bed.dives
    # the arrivals are the first places of a bed, in the order of the ends above
    arrival = grown.place_node[: len(dives)]
    reached = arrival >= 0
    x, y = dives["x"].to_numpy()[reached], dives["y"].to_numpy()[reached]
    _add_between(
        build,
        upper.node[dives["node"].to_numpy()][reached],
        arrival[reached],
        _lumen_at(build, x, y, _DRAW_ARRIVAL),
        _CAPILLARY_BETWEEN_BEDS,
    )
    rises = grown.bed.rises
    if tree is None or len(rises) == 0:
        return
    x, y = rises["x"].to_numpy(), rises["y"].to_numpy()
    distance, nearest = tree.query(np.column_stack([x, y]), distance_upper_bound=reach)
    found = np.isfinite(distance)
    _add_between(
        build,
        above[nearest[found]],
        grown.node[rises["node"].to_numpy()][found],
        _lumen_at(build, x[found], y[found], _DRAW_RISE),
        _CAPILLARY_BETWEEN_BEDS,
    )


def _arrivals_first(standing: beds.Places, dives: pd.DataFrame, label: int) -> None:
    """Refuse places of a bed whose first are not the arrivals from the bed above, in
    the order of the ends of the tips that left it."""
    count = len(dives)
    xy = np.asarray(standing.xy, dtype=float).reshape(-1, 2)
    ends = dives[["x", "y"]].to_numpy(dtype=float)
    if len(xy) < count or not np.array_equal(xy[:count], ends):
        raise ValueError(
            f"The places of the {_BED_NAMES[label]} bed do not begin with the {count} "
            "ends of the tips that left the bed above, in their order: the capillaries "
            "between the two beds are made by that order."
        )


def _banks_of_the_lines(build: _Build, standing: beds.Places) -> tuple[lines.Banks, beds.Places]:
    """The vessels on which the lines of the superficial bed stand, and the places of that
    bed in the same order: the drawn vessels of the box, its fine trees and the chain of
    the ring about the avascular zone (the links of ``standing``), to whose nearest node
    every vessel that arrives at the zone is joined by a capillary."""
    drawn, graph, trees = _made(build.drawn), build.graph, _made(build.side_trees)
    of_eye = _side_trees_of_the_eye(build)
    way = np.zeros((len(drawn.x), 2))
    step = np.column_stack(
        [drawn.x[drawn.a] - drawn.x[drawn.b], drawn.y[drawn.a] - drawn.y[drawn.b]]
    )
    way[drawn.b] = step
    way[drawn.a] = step
    of = trees.as_places
    links = standing.links
    ring = np.unique(links[["a", "b"]].to_numpy()).astype(np.int64)
    before = len(drawn.x) + len(of.x)
    x = np.concatenate([drawn.x, of.x, standing.xy[ring, 0]])
    y = np.concatenate([drawn.y, of.y, standing.xy[ring, 1]])
    kind = np.concatenate(
        [
            np.asarray(drawn.vtype, np.int64),
            np.asarray(of.vessel, np.int64),
            np.zeros(len(ring), np.int64),
        ]
    )
    along = np.concatenate(
        [way, np.column_stack([of.x - of.from_x, of.y - of.from_y]), np.zeros((len(ring), 2))]
    )
    size = np.maximum(np.hypot(along[:, 0], along[:, 1]), 1e-9)
    banks = lines.Banks(
        x=x,
        y=y,
        radius=np.concatenate(
            [
                drawn.radius,
                0.5 * of_eye.lumen[trees.of_forest],
                np.full(len(ring), 0.5 * build.lumen),
            ]
        ),
        depth=np.concatenate(
            [drawn.depth, graph.depth[of.node], np.full(len(ring), np.nan)]
        ),
        vtype=kind,
        along_x=along[:, 0] / size,
        along_y=along[:, 1] / size,
    )
    of_ring = np.full(len(standing.xy), -1, np.int64)
    of_ring[ring] = before + np.arange(len(ring))
    links = links.assign(a=of_ring[links["a"].to_numpy()], b=of_ring[links["b"].to_numpy()])
    tips = _made(of_eye.tips)
    if len(ring) and len(tips):
        # an arriving vessel ends on the rim, and the ring lies a little outside it
        solid = cKDTree(np.column_stack([x[:before], y[:before]]))
        off, tip = solid.query(tips[:, :2])
        there = off < 1e-6
        gap, nearest = cKDTree(standing.xy[ring]).query(tips[there, :2])
        near = gap < _TIP_TO_THE_RING
        at, to = tip[there][near], before + nearest[near]
        more = pd.DataFrame(
            dict(
                a=at,
                b=to,
                radius=0.5 * build.lumen,
                kind=_CAPILLARY,
                role=_CAPILLARY_OF_A_BED,
                pathway=-1,
            )
        )
        links = pd.concat([links, more[list(links.columns)]], ignore_index=True)
    return banks, beds.Places(
        xy=np.column_stack([x, y]),
        what=np.where(kind == ARTERY, 2, np.where(kind == VEIN, 1, 0)).astype(np.int8),
        port=np.ones(len(x), bool),
        node=np.concatenate(
            [np.arange(len(drawn.x)), of.node, np.full(len(ring), -1, np.int64)]
        ),
        links=links,
    )


def _bed_in_lines(build: _Build, standing: beds.Places) -> _Build:
    """The superficial bed laid in lines (:mod:`~vivarium_eye_vessels.retina.lines`) between
    the fine trees of the eye."""
    plan, of_box, p = _made(build.plan), _made(build.fields), build.params
    banks, at = _banks_of_the_lines(build, standing)
    disc_x, disc_y = float(plan.anat["disc"][0]), float(plan.anat["disc"][1])
    from_disc = _LINES_FROM_THE_DISC * float(plan.anat["disc_radius"])

    def stands(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Where a line may stand."""
        return np.hypot(x - disc_x, y - disc_y) > from_disc

    bed = lines.lay(
        build.key,
        _SUPERFICIAL,
        of_box.padded_box,
        functools.partial(of_box.length, _SUPERFICIAL),
        functools.partial(build.layers.bed_depth, _SUPERFICIAL),
        stands,
        banks,
        at,
        build.lumen,
        _line_rule(p),
        outside=(
            functools.partial(of_box.outside, _SUPERFICIAL) if of_box.near_fovea else None
        ),
        can_dive=_stands(build, _INTERMEDIATE),
        warp=of_box.warp_share,
    )
    _write_bed(build, _SUPERFICIAL, at, bed)
    _made(build.side_trees).record["lines"] = dict(bed.counts)
    return build


def _superficial_bed(build: _Build) -> _Build:
    """The superficial bed: its places on the twigs of the pathways of the box, on
    veins and on the chain of the terminal ring; then its growth. A tip ends at the
    sleeve of an artery and may leave the plane where the intermediate bed stands.

    In a field with side trees the nodes of the trees of the box are places as well,
    the tips leave the leaves of the trees and not the rows of the twigs, and the bed
    is grown between the trees with rules of a tip of its own
    (:func:`_rules_between_side_trees`)."""
    plan, drawn, of_box = _made(build.plan), _made(build.drawn), _made(build.fields)
    trees = build.side_trees
    fine = bool(build.params["fine_trees"])
    standing, build.pathways = places.superficial_places(
        plan, drawn, of_box, build.params, None if trees is None or fine else trees.as_places
    )
    if fine:
        return _bed_in_lines(build, standing)
    _grow(
        build,
        _SUPERFICIAL,
        standing,
        None if trees is None else _rules_between_side_trees(build.params),
        can_dive=_stands(build, _INTERMEDIATE),
        stop=of_box.in_sleeve,
        warp=of_box.warp_share,
    )
    if trees is not None:
        of_tree = np.zeros(len(build.graph.x), dtype=bool)
        of_tree[trees.node] = True
        at = np.asarray(standing.node, dtype=np.int64)
        tree_place = (at >= 0) & of_tree[np.maximum(at, 0)]
        leaf = np.zeros(len(build.graph.x), dtype=bool)
        leaf[trees.node] = trees.as_places.leaf
        tips_at = at[standing.tips["place"].to_numpy()]
        tips_of_trees = tree_place[standing.tips["place"].to_numpy()]
        of_leaves = tips_of_trees & leaf[np.maximum(tips_at, 0)]
        reached = _made(build.beds[_SUPERFICIAL]).place_node >= 0
        trees.record.update(
            tree_nodes_that_are_places=int(tree_place.sum()),
            tree_places_to_which_a_piece_of_the_bed_came=int((tree_place & reached).sum()),
            tips_of_leaves=int(of_leaves.sum()),
            tips_of_sides=int((tips_of_trees & ~of_leaves).sum()),
        )
    return build


def _deeper_bed(build: _Build, label: int, standing: beds.Places, **given: Any) -> None:
    """Grow the intermediate or the deep bed and tie it to the beds above where a tip
    changed beds. A tip that arrives at the ragged inner edge of the bed joins a node
    of a bed above that is near, in a box that applies the rules of the fovea."""
    of_box = _made(build.fields)
    dives = _made(build.beds[label - 1]).bed.dives
    _arrivals_first(standing, dives, label)
    tree, above = _nodes_above(build, tuple(range(label - 1, 0, -1)))
    if of_box.near_fovea:
        given["rim"] = functools.partial(of_box.rim, label)
    rise = _in_reach_of(build, tree)
    if rise is not None:
        given["rise"] = rise
    _grow(build, label, standing, **given)
    _capillaries_of_tips(build, label, tree, above)


def _intermediate_bed(build: _Build) -> _Build:
    """The intermediate bed: its places are the ends of the tips that left the
    superficial bed, the venules and the hubs of the pathways. It is one net on two
    levels, and its tips may leave the plane where the deep bed stands."""
    plan, drawn, of_box = _made(build.plan), _made(build.drawn), _made(build.fields)
    dives = _made(build.beds[_SUPERFICIAL]).bed.dives
    standing, build.pathways = places.intermediate_places(
        plan, drawn, of_box, dives, _made(build.pathways), build.params
    )
    _deeper_bed(
        build,
        _INTERMEDIATE,
        standing,
        can_dive=_stands(build, _DEEP),
        node_depth=of_box.intermediate_depth,
    )
    return build


def _deep_bed(build: _Build) -> _Build:
    """The deep bed: its places are the ends of the tips that left the intermediate
    bed, the collecting venules and the landings of the arterial pathways."""
    plan, drawn, of_box = _made(build.plan), _made(build.drawn), _made(build.fields)
    dives = _made(build.beds[_INTERMEDIATE]).bed.dives
    standing, build.pathways = places.deep_places(
        plan, drawn, of_box, dives, _made(build.pathways), build.params
    )
    _deeper_bed(build, _DEEP, standing)
    return build


#######################
# Between the beds    #
#######################


def _node_of_row(build: _Build) -> np.ndarray:
    """The node of the graph that every row of the drawn table is, -1 for a row that
    is none of the box."""
    drawn = _made(build.drawn)
    of_row = np.full(len(_made(build.plan).table), -1, dtype=np.int64)
    rows = np.flatnonzero(drawn.row >= 0)
    of_row[drawn.row[rows]] = rows
    return of_row


def _pathways_in_order(build: _Build) -> list[tuple[int, PathwayPlaces]]:
    """The pathways of the field with their names, in the order of their terminals."""
    return sorted(_made(build.pathways).items(), key=lambda named: named[1].terminal)


def _vessels_of_pathways(build: _Build) -> None:
    """The vessels between a terminal and its places in the beds, of the venous
    pathways and then of the arterial ones, each in the order of the terminals.

    Venous: a venule from the place in the intermediate bed to the terminal, and one
    from the foot of the collecting venule to that place, or to the terminal where
    there is none. Arterial: an arteriole from the terminal to the hub, and one from
    the hub, or from the terminal where there is none, to every landing. A vessel is
    made only to a place to which a piece came in growth; each has the pathway of its
    terminal and runs as its blood does.
    """
    p, half = build.params, 0.5 * build.lumen
    of_row = _node_of_row(build)
    in_bed = {label: _made(build.beds[label]).place_node for label in (_INTERMEDIATE, _DEEP)}

    def node(label: int, place: int) -> int:
        """The node of a place of a bed, -1 for no place or one without a piece."""
        return int(in_bed[label][place]) if place >= 0 else -1

    ends: dict[int, list[tuple[int, int, float, int]]] = {ARTERY: [], VEIN: []}
    for name, pathway in _pathways_in_order(build):
        terminal = upper = int(of_row[pathway.terminal])
        if terminal < 0:
            continue
        if pathway.vessel == VEIN:
            venule, foot = node(_INTERMEDIATE, pathway.venule), node(_DEEP, pathway.foot)
            if venule >= 0:
                ends[VEIN].append((venule, terminal, half * p["v2"], name))
                upper = venule
            if foot >= 0:
                ends[VEIN].append((foot, upper, half * p["v3"], name))
        else:
            hub = node(_INTERMEDIATE, pathway.hub)
            if hub >= 0:
                ends[ARTERY].append((terminal, hub, half * p["a3"], name))
                upper = hub
            for landing in pathway.landings:
                if node(_DEEP, landing) >= 0:
                    ends[ARTERY].append((upper, node(_DEEP, landing), half * p["a2"], name))
    for vessel, role in ((VEIN, _VENULE_BETWEEN_BEDS), (ARTERY, _ARTERIOLE_BETWEEN_BEDS)):
        if ends[vessel]:
            a, b, radius, name = (np.array(column) for column in zip(*ends[vessel]))
            _add_between(build, a, b, radius.astype(float), role, name)


def _chosen(build: _Build, label: int, per_area: np.ndarray | float, draw: int) -> np.ndarray:
    """Which nodes of a bed a hash of their 1 um cells chooses, so many per mm^2: a
    node is chosen with the share of ``per_area`` that one step of a tip has of the
    length asked of the bed at the node."""
    grown = _made(build.beds[label])
    x, y = grown.xy[:, 0], grown.xy[:, 1]
    asked = _made(build.fields).length(label, x, y)
    share = per_area * build.params["step"] / np.maximum(asked, 1.0)
    drawn = tissue.hash01(build.key, tissue.STREAMS["bridge"], *tissue.cell_names(x, y), draw)
    return drawn < share


def _capillaries_at_nodes(build: _Build) -> None:
    """The capillaries between beds at nodes that a hash chooses, each from a node of
    the upper bed to a node of the lower.

    A node of the intermediate bed, and one of the deep bed, is chosen so many per mm^2
    (``bridges``), and on the inner edge of its bed so many per mm of edge
    (``bridges_edge``); a chosen node gets a capillary from the nearest node of the bed
    above within 0.045 mm in the plane. An inlet of the deep bed: a node of that bed
    whose way to a draining place is longer than the second number of ``deep_inlets``,
    or that has none, is chosen so many per mm^2 (its first number) and gets a
    capillary from the node of the intermediate bed within 0.06 mm that has the
    largest lean, of equal ones the first made.
    """
    p, of_box = build.params, _made(build.fields)
    grown = {label: _made(build.beds[label]) for label in _GROWN_BEDS}
    trees = {
        label: cKDTree(bed.xy) if bed.of_bed.any() else None for label, bed in grown.items()
    }
    for lower, per_area in zip((_INTERMEDIATE, _DEEP), p["bridges"]):
        low, top = grown[lower], grown[lower - 1]
        if trees[lower] is None or trees[lower - 1] is None:
            continue
        draw = _DRAW_BRIDGE[lower]
        asked = of_box.length(lower, low.xy[:, 0], low.xy[:, 1])
        on_edge = low.bed.on_edge[low.of_bed]
        pick = np.flatnonzero(
            _chosen(build, lower, per_area, draw)
            | (on_edge & _chosen(build, lower, p["bridges_edge"] * asked, draw + 1))
        )
        distance, nearest = trees[lower - 1].query(
            low.xy[pick], distance_upper_bound=_BRIDGE_REACH
        )
        found = np.isfinite(distance)
        at = low.xy[pick[found]]
        _add_between(
            build,
            top.nodes[nearest[found]],
            low.nodes[pick[found]],
            _lumen_at(build, at[:, 0], at[:, 1], draw),
            _CAPILLARY_BETWEEN_BEDS,
        )
    low, top = grown[_DEEP], grown[_INTERMEDIATE]
    if trees[_DEEP] is None or trees[_INTERMEDIATE] is None:
        return
    per_area, far = p["deep_inlets"]
    way_out = low.bed.way_out[low.of_bed]
    lean = top.bed.lean[top.of_bed]
    pick = np.flatnonzero((way_out > far) & _chosen(build, _DEEP, per_area, _DRAW_INLET))
    near = trees[_INTERMEDIATE].query_ball_point(low.xy[pick], _INLET_REACH)
    inlets = []
    for node, found in zip(pick, near):
        if found:
            found = sorted(found)
            inlets.append((found[int(np.argmax(lean[found]))], node))
    if inlets:
        upper, lower_node = (np.array(column, dtype=np.int64) for column in zip(*inlets))
        at = low.xy[lower_node]
        _add_between(
            build,
            top.nodes[upper],
            low.nodes[lower_node],
            _lumen_at(build, at[:, 0], at[:, 1], _DRAW_INLET_LUMEN),
            _CAPILLARY_BETWEEN_BEDS,
        )


def _between_the_beds(build: _Build) -> _Build:
    """The vessels of the pathways between their terminals and their places, and the
    capillaries between beds at hashed nodes. With them every vessel between two beds
    stands, those of the tips that changed beds among them."""
    _vessels_of_pathways(build)
    _capillaries_at_nodes(build)
    graph = build.graph
    build.between = graph.vessels(np.flatnonzero(graph.bed == _BETWEEN_BEDS))
    return build


#####################################
# The bed of the nerve fibre layer  #
#####################################


def _request(build: _Build) -> NerveFibreRequest:
    """What stands in the field when the bed of the nerve fibre layer is laid, as the
    request that its generator is given."""
    plan, drawn = _made(build.plan), _made(build.drawn)
    superficial = _made(build.beds[_SUPERFICIAL])
    bed, of_bed, of_row = superficial.bed, superficial.of_bed, _node_of_row(build)
    feeding: list[tuple[int, int]] = []
    draining: list[np.ndarray] = [np.zeros(0, dtype=np.int64)]
    for name, pathway in _pathways_in_order(build):
        if pathway.vessel == ARTERY:
            rows = [row for row in plan.twig(pathway.terminal) if of_row[row] >= 0][:6]
            feeding += [(of_row[row], name) for row in rows]
        else:
            draining.append(np.asarray(pathway.on_twig, dtype=np.int64))
    fed = np.array([node for node, _ in feeding], dtype=np.int64)
    drained = of_row[np.unique(np.concatenate(draining))]
    drained = drained[drained >= 0]
    return NerveFibreRequest(
        key=build.key,
        layers=build.layers,
        plan=plan,
        box=_made(build.fields).padded_box,
        drawn=drawn,
        nodes=pd.DataFrame(
            {
                "node": superficial.nodes,
                "x": bed.x[of_bed],
                "y": bed.y[of_bed],
                "depth": bed.depth[of_bed],
                "lean": bed.lean[of_bed],
            }
        ),
        pieces=pd.DataFrame(
            {"a": superficial.node[bed.a], "b": superficial.node[bed.b], "name": bed.name}
        ),
        feeding=pd.DataFrame(
            {
                "node": fed,
                "x": drawn.x[fed],
                "y": drawn.y[fed],
                "pathway": np.array([name for _, name in feeding], dtype=np.int64),
            }
        ),
        draining=pd.DataFrame(
            {"node": drained, "x": drawn.x[drained], "y": drawn.y[drained]}
        ),
        lumen=build.lumen,
        params=build.params,
    )


def _cut(build: _Build, vessel: np.ndarray, share: np.ndarray) -> np.ndarray:
    """Cut vessels of the graph at shares of their length and make a node at every
    cut; the nodes, one for each cut that is asked for. The parts of a vessel keep its
    lumen, what it is and its name, and stand in its direction: the first in its place
    in the list, the others after the last vessel. Two cuts of one vessel at one share
    are one node."""
    graph = build.graph
    order = np.lexsort((share, vessel))
    of_vessel, at = vessel[order], share[order]
    fresh = np.r_[True, (of_vessel[1:] != of_vessel[:-1]) | (at[1:] != at[:-1])]
    cut_vessel, cut_at = of_vessel[fresh], at[fresh]
    a, b = graph.a[cut_vessel], graph.b[cut_vessel]
    between = {
        name: getattr(graph, name)[a] * (1.0 - cut_at) + getattr(graph, name)[b] * cut_at
        for name in ("x", "y", "depth", "warp")
    }
    made = graph.add_nodes(between["x"], between["y"], between["depth"], between["warp"])
    first_of_vessel = np.r_[True, cut_vessel[1:] != cut_vessel[:-1]]
    last_of_vessel = np.r_[cut_vessel[1:] != cut_vessel[:-1], True]
    far_end = np.where(last_of_vessel, b, np.r_[made[1:], -1])
    graph.add_vessels(
        made,
        far_end,
        graph.radius[cut_vessel],
        graph.kind[cut_vessel],
        graph.bed[cut_vessel],
        graph.role[cut_vessel],
        graph.pathway[cut_vessel],
        name=graph.name[cut_vessel],
    )
    graph.b[cut_vessel[first_of_vessel]] = made[first_of_vessel]
    node = np.empty(len(order), dtype=np.int64)
    node[order] = made[np.cumsum(fresh) - 1]
    return node


def _lay(build: _Build, request: NerveFibreRequest, bed: NerveFibreBed) -> _LaidBed:
    """Lay a bed of the nerve fibre layer into the graph: its nodes, its pieces, each
    with the nodes that its course runs through, and its joins. A join to a point of a
    piece of the superficial bed cuts that piece there."""
    graph, superficial = build.graph, _made(build.beds[_SUPERFICIAL])
    standing = len(graph.x)
    node = graph.add_nodes(bed.x, bed.y, bed.depth, _NERVE_FIBRE_WARP)
    course = [
        np.where(end >= 0, node[np.maximum(end, 0)], -1) for end in (bed.before, bed.after)
    ]
    pieces = graph.add_vessels(
        node[bed.a],
        node[bed.b],
        bed.radius,
        _CAPILLARY,
        _NERVE_FIBRE,
        _RADIAL_CAPILLARY,
        before=course[0],
        after=course[1],
        name=bed.name,
    )
    joins = bed.joins
    own = node[joins["own"].to_numpy()]
    other = joins["node"].to_numpy().copy()
    to_piece = joins["piece"].to_numpy() >= 0
    if (other[~to_piece] >= standing).any() or (
        joins["piece"].to_numpy()[to_piece] >= len(superficial.vessels)
    ).any():
        raise ValueError(
            "The bed of the nerve fibre layer has a join to what does not stand in the "
            "field: a join names a node that the request lists, or a piece of the "
            "superficial bed by its row in the pieces of the request."
        )
    if to_piece.any():
        cut = superficial.vessels[joins["piece"].to_numpy()[to_piece]]
        other[to_piece] = _cut(build, cut, joins["share"].to_numpy()[to_piece])
    from_own = (joins["first"] == "own").to_numpy()
    role = joins["role"].to_numpy()
    kind = np.array([interchange.ROLE_KINDS[of][0] for of in role], dtype=np.int64)
    label = np.where(role == _CAPILLARY_BETWEEN_BEDS, _BETWEEN_BEDS, _NERVE_FIBRE)
    ties = graph.add_vessels(
        np.where(from_own, own, other),
        np.where(from_own, other, own),
        joins["radius"].to_numpy(),
        kind,
        label,
        role,
        joins["pathway"].to_numpy(),
        name=joins["name"].to_numpy(),
    )
    return _LaidBed(request, bed, node, graph.vessels(np.r_[pieces, ties]))


def _nerve_fibre_bed(build: _Build) -> _Build:
    """The bed of the nerve fibre layer: the generator of the field is given what
    stands in it, and its bed is laid into the graph."""
    request = _request(build)
    bed = build.generator(request)
    if not isinstance(bed, NerveFibreBed):
        raise ValueError(
            "The generator of the bed of the nerve fibre layer returns a "
            f"nerve_fibre.NerveFibreBed; this one returned {type(bed).__name__}."
        )
    build.nerve_fibre = _lay(build, request, bed)
    return build


###################################
# What a finished graph loses     #
###################################


def _of_side_trees(build: _Build) -> np.ndarray:
    """Which vessels of the graph are pieces of side trees (bool, one per vessel), once
    of two vessels between the same two nodes the first alone stands: a vessel that
    runs to a tree node from the node at the other end of its piece. None is one in a
    field without side trees."""
    graph, trees = build.graph, build.side_trees
    if trees is None:
        return np.zeros(len(graph.a), dtype=bool)
    upper = np.full(len(graph.x), -2, dtype=np.int64)
    has_piece = trees.upper >= 0
    upper[trees.node[has_piece]] = trees.upper[has_piece]
    return upper[graph.b] == graph.a


def _first_of_two(build: _Build) -> _Build:
    """Two nodes are joined by one vessel: of two vessels between the same two nodes
    the one made first stays, and a vessel from a node to itself goes."""
    graph = build.graph
    low, high = np.minimum(graph.a, graph.b), np.maximum(graph.a, graph.b)
    _, first = np.unique(low * np.int64(len(graph.x) + 1) + high, return_index=True)
    staying = np.zeros(len(graph.a), dtype=bool)
    staying[first] = True
    staying &= graph.a != graph.b
    build.doubles = graph.vessels(np.flatnonzero(~staying))
    graph.keep(staying)
    return build


def _in_plane(graph: _Graph) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Of every vessel of a graph its length in the plane and its middle, as grown."""
    xa, ya, xb, yb = graph.x[graph.a], graph.y[graph.a], graph.x[graph.b], graph.y[graph.b]
    return np.hypot(xa - xb, ya - yb), 0.5 * (xa + xb), 0.5 * (ya + yb)


def _left_standing(
    graph: _Graph, found: dict[str, Any], in_saved: np.ndarray
) -> list[list[float]]:
    """Of the vessels that the removal left standing on no way, for every strand with
    a vessel in what is saved: [x, y, mm], the middle of its vessels there and how far
    across its dead branch is, which is more than the reach of the removal."""
    left = np.asarray(found["left"], dtype=bool) & in_saved
    strand, across = np.asarray(found["strand"]), np.asarray(found["branch_mm"])
    _, middle_x, middle_y = _in_plane(graph)
    listed = []
    for one in np.unique(strand[left]):
        own = left & (strand == one)
        listed.append(
            [float(middle_x[own].mean()), float(middle_y[own].mean()), float(across[own][0])]
        )
    return listed


def _removal(build: _Build) -> _Build:
    """What lies on no way from a drawn artery to a drawn vein goes, where its dead
    branch is at most ``prune_reach`` across (``places.dead_branches``). The graph is
    every vessel that is not drawn, as grown; the bed of the nerve fibre layer is part
    of it, and this step takes no piece of that bed and lists none as left. The record
    says what went and what was left, and what the same rule decides otherwise, in
    what is saved, on a box that is ``prune_check_shrink`` smaller on every side."""
    graph, drawn, p = build.graph, _made(build.drawn), build.params
    count = len(graph.x)
    not_drawn = ~np.isin(graph.role, interchange.TREE_ROLES)
    stays = not_drawn & (graph.bed == _NERVE_FIBRE)
    may_go = not_drawn & ~stays
    drawn_node = np.arange(count) < len(drawn.x)
    vtype = np.zeros(count, dtype=np.int64)
    vtype[: len(drawn.x)] = drawn.vtype
    reach = p["prune_reach"]

    def dead(part: np.ndarray) -> tuple[np.ndarray, dict[str, Any]]:
        return places.dead_branches(
            count,
            graph.a,
            graph.b,
            may_go & part,
            stays & part,
            drawn_node,
            vtype,
            graph.x,
            graph.y,
            reach,
        )

    goes, found = dead(np.ones(len(graph.a), dtype=bool))
    goes = np.asarray(goes, dtype=bool)
    left = np.asarray(found["left"], dtype=bool)
    long, middle_x, middle_y = _in_plane(graph)
    sx0, sx1, sy0, sy1 = build.saved
    in_saved = (middle_x >= sx0) & (middle_x <= sx1) & (middle_y >= sy0) & (middle_y <= sy1)

    shrink = p["prune_check_shrink"]
    x0, x1, y0, y1 = build.box
    xa, ya, xb, yb = graph.x[graph.a], graph.y[graph.a], graph.x[graph.b], graph.y[graph.b]
    inside = (
        (np.minimum(xa, xb) >= x0 + shrink)
        & (np.maximum(xa, xb) <= x1 - shrink)
        & (np.minimum(ya, yb) >= y0 + shrink)
        & (np.maximum(ya, yb) <= y1 - shrink)
    )
    goes_in_less, _ = dead(inside)
    otherwise = may_go & inside & in_saved & (np.asarray(goes_in_less, dtype=bool) != goes)

    labels = range(_BETWEEN_BEDS + 1)
    record = {
        "reach_mm": float(reach),
        "strands": int(found["strands"]),
        "widest_branch_mm": float(found["widest_branch_mm"]),
        "length_mm": float(long[goes].sum()),
        "length_by_bed_mm": [float(long[goes & (graph.bed == bed)].sum()) for bed in labels],
        "ring_pieces": int((goes & (graph.role == interchange.RING_ROLE)).sum()),
        "left_built": {
            "strands": int(found["left_strands"]),
            "length_mm": float(found["left_length_mm"]),
        },
        "saved_length_mm": float(long[goes & in_saved].sum()),
        "saved_share": float(
            long[goes & in_saved].sum() / max(long[may_go & in_saved].sum(), 1e-12)
        ),
        "left_saved": {
            "pieces": int((left & in_saved).sum()),
            "length_mm": float(long[left & in_saved].sum()),
            "by_bed_mm": [
                float(long[left & in_saved & (graph.bed == bed)].sum()) for bed in labels
            ],
            "places": _left_standing(graph, found, in_saved),
        },
        "smaller_box": {
            "shrink_mm": float(shrink),
            "pieces": int(otherwise.sum()),
            "length_mm": float(long[otherwise].sum()),
        },
    }
    build.removed = _Removed(graph.vessels(np.flatnonzero(goes)), record)
    if build.side_trees is not None:
        of_trees = _of_side_trees(build)
        build.side_trees.record.update(
            pieces_the_removal_took=int((goes & of_trees).sum()),
            pieces_the_removal_left_standing=int((left & of_trees).sum()),
        )
    graph.keep(~goes)
    return build


def _ties_of_bare_terminals(build: _Build) -> _Build:
    """A terminal of the box at whose node no vessel that is not drawn stands after
    the removal is tied to the nearest node of a bed on which one stands
    (``places.bare_terminal_ties``). Which terminals are bare and which nodes can be
    tied to is read once, before the first tie is made. To the superficial bed a tie
    is an arteriole or a venule of that bed, to a deeper bed one between beds."""
    graph, plan, drawn = build.graph, _made(build.plan), _made(build.drawn)
    twig = plan.table["twig"].to_numpy()
    rows = drawn.row[drawn.row >= 0]
    terminals = np.unique(_node_of_row(build)[rows[twig[rows] == rows]])
    not_drawn = ~np.isin(graph.role, interchange.TREE_ROLES)
    touched = np.zeros(len(graph.x), dtype=bool)
    touched[graph.a[not_drawn]] = True
    touched[graph.b[not_drawn]] = True
    bare = terminals[~touched[terminals]]
    of_beds = {}
    for label in _GROWN_BEDS:
        nodes = _made(build.beds[label]).nodes
        nodes = nodes[touched[nodes]]
        of_beds[label] = pd.DataFrame(
            {"node": nodes, "x": graph.x[nodes], "y": graph.y[nodes]}
        )
    asked = pd.DataFrame(
        {"node": bare, "x": graph.x[bare], "y": graph.y[bare], "vessel": drawn.vtype[bare]}
    )
    found = places.bare_terminal_ties(asked, of_beds, build.lumen, build.params)
    tied = found[found["node"].to_numpy() >= 0]
    a, b = tied["a"].to_numpy(dtype=np.int64), tied["b"].to_numpy(dtype=np.int64)
    role = tied["role"].to_numpy(dtype=np.int64)
    vessels = graph.add_vessels(
        a,
        b,
        tied["radius"].to_numpy(dtype=float),
        np.array([interchange.ROLE_KINDS[of][0] for of in role], dtype=np.int64),
        tied["bed"].to_numpy(dtype=np.int64),
        role,
        name=_named_by_its_ends(build, a, b, role),
    )
    still = bare[~np.isin(bare, np.r_[a, b])]
    record = {
        "terminals": int(len(bare)),
        "tied": int(len(tied)),
        "left": [
            [float(graph.x[node]), float(graph.y[node]), int(drawn.vtype[node])]
            for node in still
        ],
    }
    build.ties = _Ties(graph.vessels(vessels), record)
    return build


#####################################
# Courses, and the network itself   #
#####################################


def _courses(build: _Build) -> _Build:
    """Cut every vessel of the built box into pieces along its course, and displace
    every point by the waviness of the tissue.

    A drawn piece is written as it is. Every other vessel is cut into as many pieces
    as its length in space, between its two nodes as grown, holds ``piece``. The points
    between its nodes lie on a smooth curve through the nodes that the vessel names
    before and after it, which is its straight line where it names none; they are moved
    sideways, to the left of the vessel seen from its first node, by the bow of a
    vessel between beds or of a join and by the swing of every vessel, each a share of
    its length in the plane; and their depth lies on the straight line. Then every
    point is displaced by the two noises of the plan times ``warp_um`` and its share
    of the waviness, which between two nodes lies between theirs.
    """
    graph, plan, p = build.graph, _made(build.plan), build.params
    a, b, share = graph.a, graph.b, graph.warp
    amplitude = _UM * p["warp_um"]

    def displaced(
        x: np.ndarray, y: np.ndarray, share: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        wave_x, wave_y = plan.warp(x, y)
        return x + amplitude * share * wave_x, y + amplitude * share * wave_y

    node_x, node_y = displaced(graph.x, graph.y, share)
    xa, ya, xb, yb = graph.x[a], graph.y[a], graph.x[b], graph.y[b]
    flat = np.hypot(xb - xa, yb - ya)
    span = np.hypot(flat, np.abs(graph.depth[b] - graph.depth[a]))
    drawn = np.isin(graph.role, interchange.TREE_ROLES)
    pieces = np.where(drawn, 1, np.maximum(1, np.ceil(span / p["piece"]).astype(int)))

    # the points between the two nodes of a vessel, at the shares t of its length
    of = np.repeat(np.arange(len(a)), pieces - 1)
    first = np.cumsum(pieces - 1) - (pieces - 1)
    t = (np.arange(len(of)) - first[of] + 1) / pieces[of]
    before, after = graph.before[of], graph.after[of]
    p1x, p1y, p2x, p2y = xa[of], ya[of], xb[of], yb[of]
    p0x = np.where(before >= 0, graph.x[np.maximum(before, 0)], 2 * p1x - p2x)
    p0y = np.where(before >= 0, graph.y[np.maximum(before, 0)], 2 * p1y - p2y)
    p3x = np.where(after >= 0, graph.x[np.maximum(after, 0)], 2 * p2x - p1x)
    p3y = np.where(after >= 0, graph.y[np.maximum(after, 0)], 2 * p2y - p1y)
    t2, t3 = t * t, t * t * t
    at_x = 0.5 * (
        2 * p1x
        + (-p0x + p2x) * t
        + (2 * p0x - 5 * p1x + 4 * p2x - p3x) * t2
        + (-p0x + 3 * p1x - 3 * p2x + p3x) * t3
    )
    at_y = 0.5 * (
        2 * p1y
        + (-p0y + p2y) * t
        + (2 * p0y - 5 * p1y + 4 * p2y - p3y) * t2
        + (-p0y + 3 * p1y - 3 * p2y + p3y) * t3
    )

    # the bow of a vessel that names no node before or after it, in the bed of the
    # nerve fibre layer and between beds; it fades towards the declared outline of the
    # avascular zone, so that no vessel that joins the ring bows into the zone
    middle_x, middle_y = 0.5 * (p1x + p2x), 0.5 * (p1y + p2y)
    draws = plan.course_draws(middle_x, middle_y)
    free = (before < 0) & (after < 0)
    bows = np.isin(graph.bed[of], (_NERVE_FIBRE, _BETWEEN_BEDS))
    bow = _BOW * (2.0 * draws[:, 0] - 1.0) * np.sin(np.pi * t) * free * bows
    outline = _made(build.fields).outline
    direction = np.arctan2(outline[:, 1], outline[:, 0])
    about = np.argsort(direction)
    outside = np.hypot(middle_x, middle_y) - np.interp(
        np.arctan2(middle_y, middle_x),
        direction[about],
        np.hypot(outline[about, 0], outline[about, 1]),
        period=2 * np.pi,
    )
    none, whole = p["ring_warp_reach"]
    bow = bow * np.clip((outside - none) / (whole - none), 0.0, 1.0)
    turns = _TURNS + _MORE_TURNS * draws[:, 1]
    swing = (
        p["sinuous"]
        * (_LEAST_SWING + draws[:, 2])
        * np.sin(np.pi * t)
        * np.sin(2 * np.pi * (turns * t + draws[:, 3]))
    )
    swing = swing * ~drawn[of] * np.minimum(share[a][of] + share[b][of], 1.0)
    length = np.maximum(flat[of], 1e-9)
    at_x = at_x - (bow + swing) * flat[of] * (p2y - p1y) / length
    at_y = at_y + (bow + swing) * flat[of] * (p2x - p1x) / length
    at_x, at_y = displaced(at_x, at_y, share[a][of] * (1 - t) + share[b][of] * t)
    at_depth = graph.depth[a][of] * (1 - t) + graph.depth[b][of] * t

    # the pieces: from the first node of a vessel through its points to its second
    between = len(graph.x) + np.arange(len(of))
    vessel = np.repeat(np.arange(len(a)), pieces)
    number = np.arange(len(vessel)) - (np.cumsum(pieces) - pieces)[vessel]
    point = between if len(between) else np.zeros(1, dtype=np.int64)
    last = max(len(between) - 1, 0)
    build.courses = _Courses(
        x=np.r_[node_x, at_x],
        y=np.r_[node_y, at_y],
        depth=np.r_[graph.depth, at_depth],
        a=np.where(
            number == 0, a[vessel], point[np.clip(first[vessel] + number - 1, 0, last)]
        ),
        b=np.where(
            number == pieces[vessel] - 1,
            b[vessel],
            point[np.clip(first[vessel] + number, 0, last)],
        ),
        vessel=vessel,
    )
    return build


def _plain(value: Any) -> Any:
    """A value as a JSON file gives it back: dicts with text for keys, lists, text,
    whole numbers, finite numbers, true, false and None. A tuple or an array becomes a
    list, a number of numpy a number, a number that is not finite None, and anything
    else its text."""
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, Real):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, dict):
        return {str(key): _plain(entry) for key, entry in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_plain(entry) for entry in value]
    if isinstance(value, np.ndarray):
        return _plain(value.tolist())
    return str(value)


def _chain_of_the_ring(build: _Build) -> np.ndarray:
    """The nodes of the chain of the terminal ring, (n, 2), each where the waviness of
    the tissue puts it: the label of the avascular zone. The chain is laid by a rule of
    the eye, one node about every ``step`` of the declared outline and ``ring_offset``
    outside it, so every field can write all of it."""
    of_box, plan, p = _made(build.fields), _made(build.plan), build.params
    outline = of_box.outline
    around = np.hypot(*(outline - np.roll(outline, 1, axis=0)).T).sum()
    count = max(_FEWEST_RING_NODES, int(round(around / p["step"])))
    theta = -np.pi + 2 * np.pi * (np.arange(count) + 0.5) / count
    radius = of_box.edge_radius(_SUPERFICIAL, theta) + p["ring_offset"]
    x, y = radius * np.cos(theta), radius * np.sin(theta)
    share = of_box.warp_share(x, y)
    wave_x, wave_y = plan.warp(x, y)
    amplitude = _UM * p["warp_um"]
    return np.column_stack([x + amplitude * share * wave_x, y + amplitude * share * wave_y])


def _layer_grid(build: _Build) -> dict[str, np.ndarray]:
    """The surfaces of the layers of the eye over field and margin: a grid at whole
    multiples of its step, so that two fields share their points, with the boundaries
    of the layer model and the inner surface at 0."""
    step = interchange.GRID_STEP
    x0, x1, y0, y1 = build.saved
    x = step * np.arange(math.floor(x0 / step), math.ceil(x1 / step) + 1, dtype=float)
    y = step * np.arange(math.floor(y0 / step), math.ceil(y1 / step) + 1, dtype=float)
    grid_x, grid_y = np.meshgrid(x, y)
    boundaries = build.layers.boundaries(grid_x, grid_y)
    grid = {"x": x, "y": y, interchange.SURFACES[0]: np.zeros(grid_x.shape, np.float32)}
    for name in interchange.SURFACES[1:]:
        grid[name] = boundaries[name].astype(np.float32)
    return grid


def _description(build: _Build, saves_the_ring: bool) -> dict[str, Any]:
    """The description of the network of a field: the keys of the format, and under
    ``drawn`` the rule by which its drawn vessels were taken from the node table."""
    plan, drawn, of_box = _made(build.plan), _made(build.drawn), _made(build.fields)
    layers, p = build.layers, build.params
    degrees = np.arange(0, 360, interchange.OUTLINE_STEP_DEGREES)
    theta = np.deg2rad(degrees)
    declared = of_box.edge_radius(
        _SUPERFICIAL, np.where(theta > np.pi, theta - 2 * np.pi, theta)
    )
    smooth = np.nan_to_num(layers.zone_radius(theta, 0.0), nan=0.0)

    of_plan = plan.pathways
    named = _pathways_in_order(build)
    at = np.searchsorted(
        of_plan["terminal"].to_numpy(), [pathway.terminal for _, pathway in named]
    )
    widened, flow = of_plan["widened"].to_numpy()[at], of_plan["flow"].to_numpy()[at]
    ends = of_plan[["x", "y"]].to_numpy()[at]
    feet = _made(build.beds[_DEEP]).places.xy
    crossings = drawn.crossings
    described = {
        "format_version": interchange.FORMAT_VERSION,
        "seed": int(layers.seed),
        "field": {
            "centre": [float(build.centre[0]), float(build.centre[1])],
            "side": float(build.side),
            "margin": float(p["margin"]),
            "built_beyond": float(p["halo"]),
            "to_fine_edge": float(build.to_fine_edge),
        },
        "anat": _plain(plan.anat),
        "traits": _plain(dict(layers.traits)),
        "roles": list(interchange.ROLES),
        "avascular_zone": {
            "outline_mm": _chain_of_the_ring(build).tolist() if saves_the_ring else None,
            "ring_outline_deg_mm": [[int(d), float(r)] for d, r in zip(degrees, declared)],
            "smooth_outline_deg_mm": [[int(d), float(r)] for d, r in zip(degrees, smooth)],
            "moved_by_vessels": None,
        },
        "pathways": [
            {
                "key": int(name),
                "vessel": int(pathway.vessel),
                "kind": str(pathway.kind),
                "widened": bool(widened[number]),
                "x": float(ends[number, 0]),
                "y": float(ends[number, 1]),
                "flow_mm3_s": float(flow[number]),
            }
            for number, (name, pathway) in enumerate(named)
        ],
        "collecting_venules": [
            {
                "x": float(feet[pathway.foot][0]),
                "y": float(feet[pathway.foot][1]),
                "pathway": int(name),
            }
            for name, pathway in named
            if pathway.foot >= 0
        ],
        "crossings": [
            {"x": float(x), "y": float(y), "artery_on_top": bool(on_top)}
            for x, y, on_top in zip(
                crossings["x"], crossings["y"], crossings["artery_on_top"]
            )
        ],
        "removed": {
            **_made(build.removed).record,
            "bare_terminals": _made(build.ties).record,
        },
        "flow": {"solved": False, "note": _NO_FLOW_NOTE},
        "parameters": {
            "layers": _plain(layers.describe()),
            "fields": _plain(p),
        },
        "provenance": _plain(dict(build.table.attrs.get("metadata") or {})),
        "drawn": _plain(plan.drawn_record),
    }
    if build.side_trees is not None:
        described["fine_trees" if p["fine_trees"] else "side_trees"] = _side_trees_described(
            build
        )
    return described


def _side_trees_described(build: _Build) -> dict[str, Any]:
    """What the description of a network says of its side trees: the numbers of their
    rule that are no parameters of the beds, how a field takes the trees of its box,
    the record of the forest of the eye with its longest tree, and the counts of the
    field, which say what became of the trees: how many of their nodes the box keeps,
    how many parts stand without their foot, how many nodes are places, the tips of
    leaves and of sides, and the pieces that the removal took, that it left standing,
    that the last step of the field took and that are saved."""
    of_eye, trees = _side_trees_of_the_eye(build), _made(build.side_trees)
    if build.params["fine_trees"]:
        return _plain(
            {
                "from_the_disc_radii": _TREES_FROM_THE_DISC,
                "blend_mm": _TREE_BLEND,
                "take_off_passes": _TAKE_OFF_PASSES,
                "trees_of_the_box": _TREES_OF_A_BOX,
                "forest": {
                    **of_eye.forest.record,
                    "longest_tree_mm": of_eye.longest,
                    "fine_axes_mm": list(of_eye.fine_axes),
                },
                "field": dict(trees.record),
            }
        )
    rule = dataclasses.asdict(of_eye.rule)
    from_parameters = {
        "port_every",
        "apart",
        "forced_other",
        "served",
        "lumen_lo_artery",
        "lumen_hi_artery",
        "lumen_lo_vein",
        "lumen_hi_vein",
        "lumen_unit",
    }
    forest = of_eye.forest
    return _plain(
        {
            "rule": {name: rule[name] for name in rule if name not in from_parameters},
            "from_the_zone_mm": _TREES_FROM_THE_ZONE,
            "from_the_disc_radii": _TREES_FROM_THE_DISC,
            "blend_mm": _TREE_BLEND,
            "take_off_passes": _TAKE_OFF_PASSES,
            "trees_of_the_box": _TREES_OF_A_BOX,
            "forest": {
                **forest.record,
                "longest_tree_mm": of_eye.longest,
                "fine_axes_mm": list(of_eye.fine_axes),
            },
            "field": dict(trees.record),
        }
    )


def _strands_that_stay(
    points: int,
    a: np.ndarray,
    b: np.ndarray,
    of_tree: np.ndarray,
    of_nerve_fibre: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, int]:
    """What is left of a built box when its network is made, in strands. The box has
    ``points`` points and the pieces from ``a`` to ``b``; ``of_tree`` says of every
    piece whether it is drawn, and ``of_nerve_fibre`` whether it carries the label of
    the bed of the nerve fibre layer.

    What ends blind goes: a piece that is not drawn and ends at a point with no other
    piece, where that point is no node of a drawn vessel, again and again. A strand is
    the chain of pieces that are not drawn between two junctions of what is left, a
    junction being a node of a drawn vessel or a point at which other than two such
    pieces meet. Then a closed strand of pieces of the bed of the nerve fibre layer
    alone goes, one whose two ends are one junction or which is a ring without a
    junction, and blind ends are looked for again, until nothing goes. No blood runs
    through such a strand, whatever stands about it; the removal of dead branches
    takes no piece of that bed, and such a strand has no blind end.

    Returns the pieces that are not drawn and stay, by their numbers, the strand of
    each of them and the number of strands.
    """
    on_tree = np.zeros(points, dtype=bool)
    on_tree[a[of_tree]] = True
    on_tree[b[of_tree]] = True
    stay = np.ones(len(a), dtype=bool)
    while True:
        while True:
            ends = np.bincount(np.r_[a[stay], b[stay]], minlength=points)
            loose = (ends == 1) & ~on_tree
            blind = stay & ~of_tree & (loose[a] | loose[b])
            if not blind.any():
                break
            stay &= ~blind
        free = np.flatnonzero(stay & ~of_tree)
        of_strand, strands, _, end_a, end_b = beds.chains(points, a[free], b[free], on_tree)
        alone = np.ones(strands, dtype=bool)
        alone[of_strand[~of_nerve_fibre[free]]] = False
        closed = alone & (end_a == end_b)
        if not closed.any():
            return free, of_strand, strands
        stay[free[closed[of_strand]]] = False


def _network(build: _Build) -> _Build:
    """The network of the field, as the four parts of the exchange format.

    What still ends blind goes, and with it a closed strand of pieces of the bed of
    the nerve fibre layer alone (:func:`_strands_that_stay`). The number of a strand
    of what is left in the built box is the least name of its pieces, shifted right by
    one bit. Then the pieces whose middle, rounded to 1 nm, lies in the closed square
    of field and margin are saved, with the points that they use, in the order of the
    format.
    """
    course, graph = _made(build.courses), build.graph
    plan, drawn = _made(build.plan), _made(build.drawn)
    a, b, vessel = course.a, course.b, course.vessel
    points = len(course.x)
    role = graph.role[vessel]
    of_tree = np.isin(role, interchange.TREE_ROLES)

    free, of_strand, strands = _strands_that_stay(
        points, a, b, of_tree, graph.bed[vessel] == _NERVE_FIBRE
    )
    stay = of_tree.copy()
    stay[free] = True
    least = np.full(strands, np.iinfo(np.uint64).max, dtype=np.uint64)
    np.minimum.at(least, of_strand, graph.name[vessel[free]])
    strand = np.full(len(a), -1, dtype=np.int64)
    strand[free] = (least[of_strand] >> np.uint64(1)).astype(np.int64)

    x0, x1, y0, y1 = (np.rint(_NM * edge) for edge in build.saved)
    middle_x = np.rint(_NM * ((course.x[a] + course.x[b]) / 2))
    middle_y = np.rint(_NM * ((course.y[a] + course.y[b]) / 2))
    saved = np.flatnonzero(
        stay & (middle_x >= x0) & (middle_x <= x1) & (middle_y >= y0) & (middle_y <= y1)
    )
    if build.side_trees is not None:
        of_trees = _of_side_trees(build)
        left, written = (np.zeros(len(graph.a), dtype=bool) for _ in range(2))
        left[vessel[stay]] = True
        written[vessel[saved]] = True
        build.side_trees.record.update(
            pieces_the_last_step_took=int((of_trees & ~left).sum()),
            pieces_saved=int((of_trees & written).sum()),
        )

    # the points that the saved pieces use, in the order of their places rounded to
    # 1 nm, then of their places as they are, then of their making
    used = np.zeros(points, dtype=bool)
    used[a[saved]] = True
    used[b[saved]] = True
    made = np.flatnonzero(used)
    place = np.column_stack([course.x[made], course.y[made], course.depth[made]])
    rounded = np.rint(_NM * place)
    order = np.lexsort(
        (
            made,
            place[:, 2],
            place[:, 1],
            place[:, 0],
            rounded[:, 2],
            rounded[:, 1],
            rounded[:, 0],
        )
    )
    number = np.full(points, -1, dtype=np.int64)
    number[made[order]] = np.arange(len(made))
    row = np.flatnonzero(drawn.row >= 0)
    tree_node = np.full(points, -1, dtype=np.int64)
    tree_node[row] = plan.table["node"].to_numpy()[drawn.row[row]]
    nodes = pd.DataFrame(
        {
            "x": place[order, 0],
            "y": place[order, 1],
            "depth": place[order, 2],
            "pressure": np.full(len(made), np.nan),
            "tree_node": tree_node[made[order]],
        }
    ).astype(interchange.NODE_COLUMNS)
    nodes.index = pd.RangeIndex(len(nodes), name=interchange.NODE_INDEX)

    # a drawn piece runs from the side of the parent to the side of its row, every
    # other piece from its lower number to its higher
    one, other = number[a[saved]], number[b[saved]]
    of_saved = vessel[saved]
    kept = of_tree[saved]
    first = np.where(kept, other, np.minimum(one, other))
    second = np.where(kept, one, np.maximum(one, other))
    on_segment = plan.table["segment"].to_numpy()[np.maximum(graph.segment[of_saved], 0)]
    in_order = np.lexsort((second, first))
    segments = pd.DataFrame(
        {
            "a": first,
            "b": second,
            "radius": graph.radius[of_saved],
            "kind": graph.kind[of_saved],
            "bed": graph.bed[of_saved],
            "role": graph.role[of_saved],
            "flow": np.full(len(saved), np.nan),
            "speed": np.full(len(saved), np.nan),
            "strand": strand[saved],
            "pathway": graph.pathway[of_saved],
            "tree_segment": np.where(kept, on_segment, -1),
        }
    )
    segments = segments.iloc[in_order].reset_index(drop=True)
    segments = segments.astype(interchange.SEGMENT_COLUMNS)

    saves_the_ring = bool((segments["role"].to_numpy() == interchange.RING_ROLE).any())
    build.result = (
        nodes,
        segments,
        _description(build, saves_the_ring),
        _layer_grid(build),
    )
    return build


#############
# The blood #
#############


def _blood(p: dict[str, Any]) -> None:
    """Refuse parameters with which the blood of a network cannot be solved: a kernel
    of the demand without a reach, and a haematocrit that is no share of the blood."""
    if not p["demand_kernel"] > 0.0:
        raise ValueError(
            "Parameter 'demand_kernel' of the capillary beds is a length above 0 mm, "
            f"like {PARAMS['demand_kernel']}; got {p['demand_kernel']}."
        )
    if not all(0.0 <= share < 1.0 for share in p["haematocrit"]):
        raise ValueError(
            "Parameter 'haematocrit' of the capillary beds holds the share of red cells "
            "in the blood of the vessels of the node table and of every other vessel, "
            f"each from 0 to below 1, like {PARAMS['haematocrit']}; got {p['haematocrit']}."
        )


def _tissue(state: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """The tissue sites of the eye of a growth state, (n, 2) in mm, and what each asks
    of its vessels, in mm^2 of tissue supplied; or an error for a state without them."""
    try:
        sites = np.asarray(state["pts"], dtype=float)
        demand = np.asarray(plexus.site_demand(state), dtype=float)
        fit = demand.ndim == 1 and sites.shape == (len(demand), 2)
    except (KeyError, IndexError, TypeError, ValueError):
        fit = False
    if not fit:
        raise ValueError(
            "The flow of a network is solved with what the tissue of its eye asks for: "
            "the tissue sites of the growth state (state['pts']) and the demand of each "
            "(plexus.site_demand). This state does not hold them."
        )
    return sites, demand


def _tree_pressures(
    table: pd.DataFrame, blood_flow: float, p: dict[str, Any]
) -> tuple[np.ndarray, float]:
    """The pressure (mmHg) of the two trees of an eye at every row of its node table,
    and the blood (mm^3 per second) that one unit of the flow of that table is.

    The flows of the node table are scaled so that its arterial roots together carry
    ``blood_flow`` (mm^3 per second). The pressure of an arterial tree falls from
    ``artery_pressure`` at its root, and that of a venous tree rises from
    ``vein_pressure`` at its root, by the flow of every row over the conductance of
    its segment: Poiseuille's law with the radius of the row, the length of the
    segment in the plane and the haematocrit of the vessels of the node table.
    """
    parent = table["parent"].to_numpy(dtype=np.int64)
    x, y = table["x"].to_numpy(dtype=float), table["y"].to_numpy(dtype=float)
    radius = table["radius"].to_numpy(dtype=float)
    flow = table["flow"].to_numpy(dtype=float)
    artery = table["vtype"].to_numpy() == ARTERY
    hangs = parent >= 0
    entering = float(flow[~hangs & artery].sum())
    if not entering > 0.0:
        raise ValueError(
            "The node table has no arterial root that carries blood: the flows of the "
            "trees are scaled so that the arterial roots carry the blood flow of the eye."
        )
    per_unit = blood_flow / entering
    above = parent[hangs]
    length = np.hypot(x[hangs] - x[above], y[hangs] - y[above])
    conductance = hemo.conductance(
        radius[hangs], np.maximum(length, _SHORTEST_OF_A_TREE), p["haematocrit"][0]
    )
    over_segment = np.zeros(len(parent))
    over_segment[hangs] = flow[hangs] * per_unit / conductance / hemo.MMHG
    from_root = hemo.path_sum(parent, over_segment)
    pressure = np.where(
        artery, p["artery_pressure"] - from_root, p["vein_pressure"] + from_root
    )
    return pressure, per_unit


def _on_the_trees(
    table: pd.DataFrame,
    tree_pressure: np.ndarray,
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
) -> dict[int, np.ndarray]:
    """For each vessel type the pressure (mmHg) of its tree at the nodes of a network:
    one number per node, NaN where no kept segment of that type ends at the node.

    ``tree_pressure`` is the pressure at every row of the node table. A node that
    stands at a row of that type has the pressure of the row. Any other lies inside
    the segment of the row that its kept pieces name (``tree_segment``), and the
    pressure goes from the parent of that row to the row by the share of the length
    of the segment at which the node lies.
    """
    x, y = nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float)
    at_row = nodes["tree_node"].to_numpy(dtype=np.int64)
    a, b = segments["a"].to_numpy(dtype=np.int64), segments["b"].to_numpy(dtype=np.int64)
    kept = segments["role"].to_numpy() == _KEPT
    kind = segments["kind"].to_numpy()
    on_row = segments["tree_segment"].to_numpy(dtype=np.int64)
    parent = table["parent"].to_numpy(dtype=np.int64)
    row_x, row_y = table["x"].to_numpy(dtype=float), table["y"].to_numpy(dtype=float)
    vtype = table["vtype"].to_numpy()
    named, standing = on_row[kept], at_row[np.r_[a[kept], b[kept]]]
    known = bool(len(named) == 0 or (named.min() >= 0 and named.max() < len(parent)))
    if not (known and (parent[named] >= 0).all() and (standing < len(parent)).all()):
        raise ValueError(
            "A kept segment of the network lies on no segment of this node table, or a "
            "node of it stands at no row of the table: a network is solved with the "
            "node table of its eye."
        )
    of_tree: dict[int, np.ndarray] = {}
    for vessel in (ARTERY, VEIN):
        pieces = np.flatnonzero(kept & (kind == vessel))
        segment = np.full(len(x), -1, dtype=np.int64)
        segment[a[pieces]] = on_row[pieces]
        segment[b[pieces]] = on_row[pieces]
        there = np.flatnonzero(segment >= 0)
        low = segment[there]
        up = parent[low]
        along_x, along_y = row_x[low] - row_x[up], row_y[low] - row_y[up]
        share = np.clip(
            ((x[there] - row_x[up]) * along_x + (y[there] - row_y[up]) * along_y)
            / np.maximum(along_x * along_x + along_y * along_y, _NO_LENGTH),
            0.0,
            1.0,
        )
        pressure = np.full(len(x), np.nan)
        pressure[there] = tree_pressure[up] + share * (tree_pressure[low] - tree_pressure[up])
        at = at_row[there]
        is_row = (at >= 0) & (vtype[np.maximum(at, 0)] == vessel)
        pressure[there[is_row]] = tree_pressure[at[is_row]]
        of_tree[vessel] = pressure
    return of_tree


def _demand(
    sites: np.ndarray, asked: np.ndarray, saved: Box, reach: float
) -> tuple[np.ndarray, np.ndarray]:
    """What the tissue of a square asks for per area, on a grid over the square: the
    places of the grid, (n, 2) in mm, and at each the demand in the unit of ``asked``
    per mm^2.

    ``sites`` are the tissue sites of the eye, (n, 2), and ``asked`` what each asks
    for. The demand of a site is spread about it with a quartic kernel of the reach
    ``reach``, the weight (1 - (d / reach)^2)^2 at the distance d, normalised so that
    its sum over the plane is the demand of the site. The grid is the centres of
    cells of 20 um, counted from the corner of the square with the least x and y.
    """
    x0, x1, y0, y1 = saved
    of_x = np.arange(x0 + _DEMAND_CELL / 2, x1, _DEMAND_CELL)
    of_y = np.arange(y0 + _DEMAND_CELL / 2, y1, _DEMAND_CELL)
    grid_x, grid_y = np.meshgrid(of_x, of_y)
    grid = np.column_stack([grid_x.ravel(), grid_y.ravel()])
    near = (
        (sites[:, 0] > x0 - reach)
        & (sites[:, 0] < x1 + reach)
        & (sites[:, 1] > y0 - reach)
        & (sites[:, 1] < y1 + reach)
    )
    if len(grid) == 0 or not near.any():
        return grid, np.zeros(len(grid))
    pairs = cKDTree(grid).sparse_distance_matrix(
        cKDTree(sites[near]), reach, output_type="coo_matrix"
    )
    weight = 3.0 / (np.pi * reach**2) * (1.0 - (pairs.data / reach) ** 2) ** 2
    return grid, np.bincount(pairs.row, weight * asked[near][pairs.col], len(grid))


def _parts(first: np.ndarray, second: np.ndarray) -> int:
    """Into how many parts the pieces between the nodes ``first`` and ``second`` fall,
    a part being pieces that hang together."""
    if len(first) == 0:
        return 0
    ends, number = np.unique(np.r_[first, second], return_inverse=True)
    joined = coo_matrix(
        (np.ones(len(first)), (number[: len(first)], number[len(first) :])),
        shape=(len(ends), len(ends)),
    )
    return int(connected_components(joined, directed=False)[0])


@whatever_numpy_reports
def _solved(
    sites: np.ndarray,
    asked: np.ndarray,
    table: pd.DataFrame,
    blood_flow: float,
    params: dict[str, Any],
    nodes: pd.DataFrame,
    segments: pd.DataFrame,
    saved: Box,
) -> _Flow:
    """The blood of a network: the flow of every piece of its segments and the
    pressure of every one of its nodes, with the record for its description.

    ``nodes`` and ``segments`` are the two tables of the network and ``saved`` the
    square that they hold, field and margin, as x0, x1, y0, y1. ``sites`` are the
    tissue sites of the eye, (n, 2) in mm, and ``asked`` what each asks of its vessels
    in mm^2 of tissue supplied; ``table`` is the node table of the eye, ``blood_flow``
    its blood flow in mm^3 per second and ``params`` the parameters of the beds in
    force.

    A kept segment has the flow of its row of the node table, positive on an artery,
    whose blood runs from the side of the parent, and negative on a vein; its nodes
    have the pressure of their tree. The pieces that are no kept segments are solved
    together, by one solve of a network in which an inflow is given at the arterial
    roots and a pressure at the venous ones (the module says what these are). The
    conductance of a piece is Poiseuille's, with its length in space and the
    haematocrit of the beds. A part that reaches no venous root has no flow and no
    pressure: NaN.
    """
    p = params
    x, y = nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float)
    depth = nodes["depth"].to_numpy(dtype=float)
    a, b = segments["a"].to_numpy(dtype=np.int64), segments["b"].to_numpy(dtype=np.int64)
    radius = segments["radius"].to_numpy(dtype=float)
    kind = segments["kind"].to_numpy()
    kept = segments["role"].to_numpy() == _KEPT
    count = len(x)

    def ends_of(pieces: np.ndarray) -> np.ndarray:
        """Which nodes are an end of one of the pieces."""
        at = np.zeros(count, dtype=bool)
        at[a[pieces]] = True
        at[b[pieces]] = True
        return at

    # the trees: the pressure at every row, and at the nodes of the kept segments
    tree_pressure, per_unit = _tree_pressures(table, blood_flow, p)
    of_tree = _on_the_trees(table, tree_pressure, nodes, segments)
    on_artery, on_vein = (ends_of(kept & (kind == vessel)) for vessel in (ARTERY, VEIN))

    # the roots: where a piece that is no kept segment stands on a kept one
    of_solve = np.flatnonzero(~kept)
    first, second = a[of_solve], b[of_solve]
    touched = ends_of(of_solve)
    arterial = np.flatnonzero(touched & on_artery & ~on_vein)
    venous = np.flatnonzero(touched & on_vein)

    # every arterial root is given what the tissue nearest to it asks for
    grid, per_area = _demand(sites, asked * per_unit, saved, p["demand_kernel"])
    inflow = np.zeros(len(arterial))
    if len(arterial) and len(grid):
        _, nearest = cKDTree(np.column_stack([x[arterial], y[arterial]])).query(grid)
        inflow = np.bincount(nearest, per_area * _DEMAND_CELL * _DEMAND_CELL, len(arterial))
    source = np.zeros(count)
    source[arterial] = inflow
    fixed = np.zeros(count, dtype=bool)
    fixed[venous] = True
    fixed_value = np.zeros(count)
    fixed_value[venous] = of_tree[VEIN][venous]

    # the solve
    flat = np.hypot(x[first] - x[second], y[first] - y[second])
    long = np.sqrt(flat**2 + (depth[first] - depth[second]) ** 2)
    in_pascal = hemo.conductance(
        radius[of_solve], np.maximum(long, _SHORTEST_OF_THE_SOLVE), p["haematocrit"][1]
    )
    conductance = in_pascal * hemo.MMHG
    pressure, solved = hemo.solve(
        count, first, second, conductance, source, fixed, fixed_value
    )
    through = conductance * (pressure[first] - pressure[second])

    # what the solve gave: the balance of its nodes, and its roots
    known = np.isfinite(through)
    leaving = np.bincount(first[known], through[known], count) - np.bincount(
        second[known], through[known], count
    )
    passing = np.bincount(first[known], np.abs(through[known]), count) + np.bincount(
        second[known], np.abs(through[known]), count
    )
    busy = solved & ~fixed & (passing > _CARRIES_BLOOD)
    imbalance = 0.0
    if busy.any():
        imbalance = float((np.abs(leaving[busy] - source[busy]) / passing[busy]).max())
    taken = -leaving[venous]
    giving = None
    if len(venous):
        giving = float((taken < -_GIVES_BLOOD * np.abs(taken).max()).mean())
    of_roots = of_tree[ARTERY][arterial]
    needed = pressure[arterial]
    found = np.isfinite(needed)
    below = float((of_roots[found] < needed[found]).mean()) if found.any() else None

    flow = np.full(len(a), np.nan)
    flow[of_solve] = through
    carried = table["flow"].to_numpy(dtype=float) * per_unit
    on_row = segments["tree_segment"].to_numpy(dtype=np.int64)
    flow[kept] = np.where(kind[kept] == ARTERY, 1.0, -1.0) * carried[on_row[kept]]
    out = pressure.copy()
    out[on_artery] = of_tree[ARTERY][on_artery]
    out[on_vein] = of_tree[VEIN][on_vein]

    root = np.r_[arterial, venous]
    in_order = np.argsort(root, kind="stable")
    of_root = {
        "node": root,
        "vessel": np.r_[np.full(len(arterial), ARTERY), np.full(len(venous), VEIN)],
        "x": x[root],
        "y": y[root],
        "inflow_mm3_s": np.r_[inflow, np.full(len(venous), np.nan)],
        "tree_mmhg": np.r_[of_roots, of_tree[VEIN][venous]],
        "solved_mmhg": pressure[root],
    }
    lost = ~known
    record = {
        "solved": True,
        "note": _FLOW_NOTE,
        "blood_flow_mm3_s": blood_flow,
        "haematocrit": list(p["haematocrit"]),
        "artery_pressure_mmhg": p["artery_pressure"],
        "vein_pressure_mmhg": p["vein_pressure"],
        "cell_free_layer_um": p["cell_free_layer"],
        "roots": [{name: values[k] for name, values in of_root.items()} for k in in_order],
        "roots_below": below,
        "veins_giving": giving,
        "largest_imbalance": imbalance,
        "unsolved": {
            "parts": _parts(first[lost], second[lost]),
            "pieces": int(lost.sum()),
            "length_mm": float(long[lost].sum()),
        },
    }
    return _Flow(flow=flow, pressure=out, record=_plain(record))


def _flow(build: _Build) -> _Build:
    """The blood of the network, where the field asks for it: the flow and the speed
    of every piece, the pressure of every node, and under ``flow`` of the description
    how they were solved and what the solve gave. The network is otherwise the one
    that stood: no vessel, no lumen and no label follows from its blood."""
    if not build.with_flow:
        return build
    nodes, segments, meta, layer_grid = _made(build.result)
    sites, asked = _tissue(build.state)
    blood_flow = build.layers.traits["blood_flow"] / _SECONDS_PER_MINUTE
    build.flow = blood = _solved(
        sites, asked, build.table, blood_flow, build.params, nodes, segments, build.saved
    )
    speed = np.abs(blood.flow) / (np.pi * segments["radius"].to_numpy() ** 2)
    build.result = (
        nodes.assign(pressure=blood.pressure),
        segments.assign(flow=blood.flow, speed=speed),
        {**meta, "flow": blood.record},
        layer_grid,
    )
    return build


# The steps of a build in their order: each takes the build and returns it with its
# stage made.
_STEPS: tuple[Callable[[_Build], _Build], ...] = (
    _plan_of_the_eye,
    _drawn_vessels,
    _fields_of_the_box,
    _side_trees_of_the_box,
    _superficial_bed,
    _intermediate_bed,
    _deep_bed,
    _between_the_beds,
    _nerve_fibre_bed,
    _first_of_two,
    _removal,
    _ties_of_bare_terminals,
    _courses,
    _network,
    _flow,
)


@whatever_numpy_reports
def _built(
    state: dict[str, Any],
    nodes: pd.DataFrame,
    centre: tuple[float, float],
    side: float,
    params: dict[str, Any] | None = None,
    layers: Layers | None = None,
    plan: EyePlan | None = None,
    flow: bool = False,
    nerve_fibre_bed: Callable[[NerveFibreRequest], NerveFibreBed] | None = None,
) -> _Build:
    """The build of a field with every stage made, of what :func:`network` is given:
    its ``result`` is what that function returns."""
    build = _begin(state, nodes, centre, side, params, layers, plan, flow, nerve_fibre_bed)
    for step in _STEPS:
        build = step(build)
    return build


def network(
    state: dict[str, Any],
    nodes: pd.DataFrame,
    centre: tuple[float, float],
    side: float,
    params: dict[str, Any] | None = None,
    layers: Layers | None = None,
    plan: EyePlan | None = None,
    flow: bool = False,
    nerve_fibre_bed: Callable[[NerveFibreRequest], NerveFibreBed] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]:
    """The network of one square field of an eye: its drawn vessels in depth and its
    four capillary beds, as nodes, segments, description and layer grid of the exchange
    format (:mod:`~vivarium_eye_vessels.retina.interchange`), which
    ``interchange.save`` writes as four files.

    ``state`` is the growth state of a finished eye and ``nodes`` its node table; both
    are read and not changed. ``centre`` is the centre of the field, (x, y) in mm, and
    ``side`` its side in mm. What is saved is the field and a margin about it
    (``margin`` of the parameters); it is built with a halo beyond the margin
    (``halo``), so that the same place holds the same vessels in every field of the
    eye that saves it.

    ``params`` are overrides of ``PARAMS``, refused as ``parameters`` refuses them.
    ``layers`` is the layer model of the eye (:func:`eye_layers` without one) and
    ``plan`` its plan (``wiring.eye_plan`` of state, node table, parameters and layers
    without one). A plan that is made once serves every field of its eye; a field
    that is given one is built on the layers of that plan and, without parameters of
    its own, with the parameters of that plan. ``nerve_fibre_bed`` is the generator
    of the bed of the nerve fibre layer, ``nerve_fibre.radial_capillaries`` without
    one.

    ``flow`` asks for the blood of the network to be solved when it stands. Without
    it ``flow``, ``speed`` and ``pressure`` are NaN. With it every piece has its flow
    (mm^3 per second, positive from its node a to its node b) and its speed, and
    every node its pressure (mmHg); a part of the beds that reaches no vein in what
    is saved stays NaN, and the description says under ``flow`` how the blood was
    solved, what every root was given and what the solve needed there. The network
    is the same with and without: no vessel, lumen or label follows from a flow. The
    flow is conserved and uneven, and near the border of what is saved it depends on
    where the field was cut (the module says more).

    Raises ``ValueError`` for a field that cannot be built: one of an eye that is not
    finished, whose development is not complete or was ended by the step limit of the
    growth engine (:func:`unfinished`); one that does not lie on
    the fine mesh of the eye (:func:`check_field`); one that saves tissue so near the
    fovea that it can hold the innermost vessels of a bed while its built box does not
    hold the fovea, for which the halo is too small; a plan or layers of another eye,
    layers that are not those of the plan, a plan that was made with other parameters
    or of another node table; a margin or a halo below 0 mm; a ``flow`` that is
    neither True nor False and, where the flow is asked for, a growth state without
    the tissue of an eye, a ``demand_kernel`` that is no length and a ``haematocrit``
    that is no share; and whatever the parameters, the plan, the fields, the places
    and the beds refuse of what they are given.

    With ``side_trees`` 1 among the parameters the field is built with the side trees
    of its eye (the module says how). They are grown when the first such field asks
    for them, which takes a quarter of a minute for an eye, and are kept with the plan:
    a plan that is given serves every such field of its eye with one forest, and a
    field without a plan grows the trees for itself. Such a field is refused with
    ``stems`` 0, with a ``tree_piece`` above 0.017 mm, with a parameter of the side
    trees with which no forest can be grown or with which the share of the tree nodes
    that send a tip from their side is no finite number (``side_tree_sprout_every``),
    and with a halo below the length of the longest side tree of the eye.
    """
    build = _built(state, nodes, centre, side, params, layers, plan, flow, nerve_fibre_bed)
    return _made(build.result)
