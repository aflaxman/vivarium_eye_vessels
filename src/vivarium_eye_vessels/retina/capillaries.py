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
   course, and every node of it is displaced by the waviness of the tissue;
10. what still ends blind goes, and with it a strand of pieces of the bed of the nerve
    fibre layer alone that begins and ends at one node or is a ring without a
    junction; the pieces whose middle lies in field and margin are the network;
11. where it is asked for, the blood of the network is solved.

**Side trees.** With the parameter ``side_trees`` at 1 a field is built with the side
trees of its eye: the branches by which its drawn vessels go on down to capillaries
(:mod:`~vivarium_eye_vessels.retina.side_trees`). Its superficial, its intermediate and its
deep bed are then not grown but laid in lines (:mod:`~vivarium_eye_vessels.retina.lines`):
the superficial one between the side trees, fine vessels that run from the arteries to the
veins beside them, and the deep one about small trees that gather at the feet of the
collecting venules, the *crowns* (:mod:`~vivarium_eye_vessels.retina.crowns`). What is other
in such a field:

- *Step 1.* The drawn vessels are those of a rule of their own
  (``wiring.drawn_with_side_trees``): where one ends, a side tree goes on. They wind:
  a smooth map of the plane moves every node of them, so the drawn vessels of such a field do
  not lie on the segments of the node table.
  The column ``tree_node`` of its nodes names the row of the node table whose node stands
  there; where that is says the plan (``wiring.EyePlan.x``, ``y``), not the node table, and
  but for the corners of step 9. The layer model is one of its own as well: without layers
  that are given it has the parameters :data:`SIDE_TREE_LAYERS`, with which the numbers of the
  trees and of the lines were set (:func:`eye_layers`).
- *Between the steps 2 and 3.* The trees are grown once for the eye, on its drawn vessels
  over the whole fine mesh, when the first such field asks for them, and are kept with the
  plan of the eye, so that every field reads the same trees. The drawn vessels become
  thinner towards the ends from which trees go on, by what the forest says
  (``side_trees.Forest.thinned``). The nodes of the trees that lie in the box on which the
  beds are grown come into the graph with their pieces, as arterioles and venules of the
  superficial bed with the lumens that the forest gives them; near its port a tree comes
  down from the depth of the drawn vessel to the sheet of the bed. Vessels that arrive at
  the avascular zone end ``side_tree_ring_farther`` outside its declared outline and make a
  line about it, the *rim*, and that line stands in the place of the declared outline from
  here on: the bed ends there, and the terminal ring is laid on it. The length of the trees
  is taken off what the superficial bed is asked, which has no dip round the zone
  (``foveal_dip``).
- *Step 3.* The lines are laid on the drawn vessels, on the trees and on the terminal
  ring. Beside an artery a zone stays free of them as far as its lumen has it, whether it is
  drawn or of a side tree and however deep it lies (``fields.free_beside_an_artery``), and
  nothing of the bed stands on such an artery where that zone is wider than the strip in
  which a line is cut before a vessel. Of the places of the bed the ring alone is read. It
  has gaps, stretches of about 0.1 mm that have no capillary (the share
  ``side_tree_ring_broken``), but none where a vessel arrives at the zone; such a vessel is
  joined to the ring by a capillary. From the end of a branch a capillary goes on to a line
  or to a vessel of the other kind, where one lies near and ahead of it. An end of a line,
  and some nodes of lines that stand on vessels of one kind alone, leave the plane where the
  intermediate bed stands, as the tips of a grown bed do.
- *Step 4.* The two deeper beds have the places of a grown bed but for the collecting
  venules, and no place sends an arm. A place is a point on which a line stands that
  meets it; from one that no line meets a capillary goes on, from the arrival of a line
  ahead and from the hub, the draining place or the landing of a pathway to the nearest
  line. An end of a line in the open leaves the intermediate bed where the deep bed
  stands, and elsewhere rises to the nearest node of the beds above within
  ``rise_reach``, or ends blind; from inside a line none leaves that bed
  (``middle_line_dive_every``), whose net is one with that of the tissue beyond the box.
  The intermediate bed goes up and down in its thickness (``middle_level_um``), and its
  lines begin ``middle_edge_farther`` outside its inner edge. In the deep bed a
  collecting venule is its foot alone, beside the terminal of its pathway, and about
  every foot grows a crown. The crowns are venules of that bed, belong to the pathway of
  their foot and stand in the bed before its lines, which stand on them; the venule that
  goes up from the foot has ``crown_venule`` capillary lumens in the place of ``v3``,
  times ``pathway_lumen`` as every vessel of a pathway between the beds. The lines of the
  deep bed are ways on which it drains to these feet, each by a branch of a crown: they
  join each other as small streams do, and one begins where ``downhill_from_mm2`` of the
  bed have come together (:mod:`~vivarium_eye_vessels.retina.downhill`). A foot holds the
  lines about it, so that they point at it, over a length of its own (``downhill_hold_mm``),
  and beyond that they take the directions of a bed without ways, turned downhill
  (``downhill_free``). Where no crown
  lies within ``downhill_reach``, and with ``downhill_from_mm2`` 0 everywhere, they are the
  ridges of a noise, as the lines of the other beds are. They begin ``deep_edge_farther``
  outside the inner edge of the bed, ``deep_edge_wide`` farther beside the fovea than above
  and below it; no foot and no landing lies nearer to that edge than
  ``deep_points_from_edge_mm``, and no branch of a crown nearer than
  ``deep_crowns_from_edge_mm``. The ways are drawn out round the fovea, the more so the nearer
  to the edge (``downhill_around``, ``downhill_around_edge``), and at the edge a line begins
  only where more of the bed has come together than elsewhere (``downhill_from_edge``): so what
  runs along the avascular zone are a few long vessels. The lumen that a line
  or a crown gives a vessel of the deep bed is multiplied by four factors: that of the place
  (``deep_patch_sd``); that of the inner edge of the lines, by which the vessels nearest to
  it can be made wider (``deep_rim_wider``, 0 by default: a line itself is thinner there,
  ``deep_line_edge_lumen``); that of what drains through the vessel on the way
  to a foot, by which the vessels that gather there are a small tree
  (:mod:`~vivarium_eye_vessels.retina.drains`); and that of its way, along which it is wider
  and narrower (``deep_sway_sd``). The vessels of the intermediate bed have the last of
  them. A field grows the crowns of its built box for itself, and nothing
  of them is kept with the plan: a crown follows from the feet about its own, and the
  field is told those that lie outside its box. It grows the crowns about such feet as
  well, as far away as a line that it saves can take its direction from them; no line
  stands on these and they are no part of the field. Farther from the fovea than the
  rules of the foveal slope reach either bed ends where less than ``least_length`` is
  asked of it, and thins out with what is asked before that (``thins`` of
  ``lines.lay``). With ``deep_eyes_differ`` 1 the numbers of this bed are not the same for
  all eyes: each of the entries of ``bed_params.DEEP_OF_AN_EYE`` has one of its two values, by
  a hash of the eye, from the laying of the deep bed on.
- *Step 8.* A branch of a side tree that feeds nothing goes, and the lines of the superficial
  bed had kept their distance from it. The gap that it leaves is crossed by fine capillaries
  as soon as the dead branches have gone, by the rule by which the other gaps of that bed were
  crossed when it was laid (``lines.Gaps``).
- *Step 9.* Last, the vessels get *corners*: where a branch leaves a drawn vessel or a side
  tree, the vessel does not run straight on but bends away from the branch, as if the place
  were drawn a little to the side of the branch (``side_tree_pull_um``). Whatever lies within
  ``side_tree_pull_mm`` of the place moves with it, vessels of every bed and of either kind,
  by the less the farther off it lies, and no depth is another. That is a device of the
  drawing. It was chosen because the larger vessels of published pictures have such corners.
  That a junction is drawn towards its branch is also what the pull of the walls of three
  vessels on each other would do, but no such balance is solved here. The ends of the
  pathways, the feet of the venules and the crossings that the description lists are moved
  with the vessels; the plan of the eye, what the generator of the nerve fibre bed is given
  and the places at which the removal left something standing are those of before.
- *Step 10.* The label of the avascular zone is not the chain of the ring, which has gaps,
  but the innermost closed way of the vessels that stay.

Every later step is the step that it is without side trees. The end of a branch beyond the
last line that stands on it is a dead branch and goes in step 8, so a network does not hold
its trees whole; their lumens and the length that they take off the bed are those of the
whole trees. The length of the crowns is not taken off what the deep bed is asked. The
description of the network says under ``side_trees`` what became of the trees, of the lines of
the three beds and of the crowns. The switch is 0 by default, and with it at 0 a field is the
field that it was. Side trees are built with stems only (``stems`` 1).

A bed reads of the bed that was built before it where its own tips may leave their
plane, where the tips of the bed above arrived, and whether a vessel of a bed above is
near. A *node of a bed*, in every rule here, is a node on which a piece of the bed
stands and that is no place: no node of a drawn vessel, no node that was laid before
growth.

**Names.** Every vessel that is not drawn has a name in the tissue, an unsigned 64-bit
number: a piece of a bed, those of the crowns among them, that of its bed, a piece of the
nerve fibre bed that of its generator, a piece of a side tree that of the tree node at which
it ends, and a vessel between beds or a tie a hash of its role and of the 1 um cells of its
two ends.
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
  that pressure. In a field with side trees the places and the lumens are those with which
  the segments are drawn, and not those of the node table.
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
(:func:`check_field`); a field whose saved square comes so near the fovea that it holds
innermost vessels of a bed while its built box does not hold the fovea, which a halo that is
too small does; a plan of another eye, of another node table or made with other parameters,
and a layer model that is not the plan's; parameters that ``bed_params.parameters`` refuses, a
margin or a halo below 0 and a longest piece that is no length; and, where the flow is asked
for, a ``flow`` that is neither True nor False, a growth state without the tissue of an eye, a
kernel without a reach and a haematocrit that is no share of the blood. Of a field with side
trees also, each by the name of the parameter: every row of the node table drawn (``stems``
0), because the drawn vessels of such a field are kept segments and stems; drawn pieces of
more than 0.017 mm (``tree_piece``), because a side tree reads the walls of the drawn vessels
at their nodes; a halo below ``side_tree_farthest``, how far a side tree reaches from its port
in a straight line, so that no part of a tree whose foot lies outside the built box comes into
what is saved; a halo below three times ``crown_longest`` and ``crown_clear``, from as far
away as which a venule can say what crown stands at a place, below three times
``line_lumen_along`` or ``deep_line_lumen_along``, from as far along a line as which its lumen
follows, below three times ``side_tree_pull_mm`` and 0.067 mm, from as far as which a branch
can say where a vessel lies, below what drains through a vessel of the deep bed reads where
that widens it (``deep_drain_power``), or below what lies upstream of a line of that bed
(``downhill_from_mm2``); and a number of the drawn vessels, of the trees, of their corners, of
the lines of a bed, of their lumens, of the ways of the deep bed, of the crowns or of the
terminal ring with which nothing can be laid (``side_tree_*``, ``line_*``, ``middle_*``,
``deep_line_*``, ``deep_edge_*``, ``deep_rim_*``, ``deep_drain_*``, ``deep_sway_*``,
``downhill_*``, ``*_patch_*``, ``crown_*``). One thing is refused only where the field is
made, which :func:`check_field` cannot do: a plan that keeps the side trees of another fine
mesh than the growth state has. What a field refuses of its parameters alone,
:func:`check_parameters` refuses without an eye and without a field.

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
import itertools
import math
import operator
import re
from collections.abc import Callable, Sequence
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
    crowns,
    downhill,
    drains,
    fields,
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
from vivarium_eye_vessels.retina.layers import SIDE_TREE_LAYERS, Layers
from vivarium_eye_vessels.retina.nerve_fibre import NerveFibreBed, NerveFibreRequest
from vivarium_eye_vessels.retina.places import PathwayPlaces
from vivarium_eye_vessels.retina.tissue import Box
from vivarium_eye_vessels.retina.wiring import BEYOND_EVERY_ZONE, EyePlan, eye_layers

_UM = 1e-3  # mm in one um
# mm: how far from a vessel of the deep bed that lies, by what was measured near the fovea,
# which says how much of the bed drains through it. Where the deep beds of fourteen built fields
# were cut to smaller boxes, no vessel in 388 squares of 0.4 mm within 3 mm of the fovea had
# another factor with 1.5 mm of bed about them; farther out vessels in 4 of 517 had, by up to
# 4.6 %. No rule bounds it, and where feet are few it is farther (docs/model.md, 12.15)
_THE_DRAINAGE_READS = 1.5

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
# mm: an outline that comes nearer to the fovea than this is there at the fovea, and a place
# that lies as near has no angle about it.
_NO_RADIUS = 1e-9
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
# The side trees of a field (``side_trees`` 1). Neither a side tree stands within so many
# disc radii of the centre of the disc, nor a line of a bed or a crown within so many.
_TREES_FROM_THE_DISC = 1.05
_LINES_FROM_THE_DISC = 1.03
# mm: the radius of a point at which a vessel comes to a deeper bed, for the lines that stand
# on it, where it is neither an artery nor a vein to them.
_POINT_OF_A_BED = 0.004
# The directions of the lines of a bed are smoothed over a width (``line_smooth``): what lies
# farther from a line than so many of them has less than a billionth of a say in its
# direction.
_SMOOTHED_FROM = 6.5
# The noises of the beds in lines, by their numbers in a stream that holds others:
# in ``edge`` that of the inner edge of the lines of the deep bed, behind those of the two
# deeper beds that are grown; in ``patch`` those of the lumens of the deep, of the
# intermediate and of the superficial bed, behind those of the lengths that are asked of the
# three beds; in ``levels`` that of the depth of the intermediate bed.
_EDGE_OF_THE_DEEP_LINES = 2
_LUMENS_OF_THE_DEEP_LINES, _LUMENS_OF_THE_MIDDLE_LINES = 3, 4
_LUMENS_OF_THE_SUPERFICIAL_LINES = 5
_LEVELS_OF_THE_LINES = 0
# A branch draws the vessel that it leaves to its side (``side_tree_pull_um``): whole from the
# first of these shares of the lumen of that vessel on, and by the less from the second on,
# where the two are rather the arms of a fork. mm of lumen: a thinner piece is no branch and
# no vessel that one leaves; mm along a branch that give its direction; and mm a mm, by which
# the places near each other move at the most, one against the other.
_PULLS_WHOLE, _AN_ARM_FROM = 0.6, 0.9
_PULLS_FROM, _PULLS_ALONG, _MOST_PULL = 0.009, 0.05, 0.75
# mm: the farthest that a place can lie from a branch that moves it (``side_tree_pull_mm``).
_FARTHEST_PULLED = 0.5
# mm along a side tree from its port: over this much the depth of the port gives way to
# that of the superficial sheet, and the waviness of the tissue comes in.
_TREE_BLEND = 0.06
# The length of the side trees near the cells of the lattice is smoothed by so many
# passes of (1, 2, 1) / 4 along each axis before it is taken off what the superficial bed
# is asked: a width of three cells.
_TAKE_OFF_PASSES = 18
# mm: the longest piece of a drawn vessel with which a field is built with side trees. A
# side tree reads the walls of the drawn vessels at their nodes, so the drawn pieces have to
# be short.
_LONGEST_PIECE_UNDER_TREES = 0.017
# mm: a vessel that arrives at the avascular zone is joined to a node of the terminal ring
# within this, and is a node of its tree that lies within the second of its place.
_ARRIVAL_TO_THE_RING = 0.03
_SAME_PLACE = 1e-6
# The terminal ring of a field with side trees has gaps. mm: a stretch of it that is one or
# is none is about so long; a piece of the ring as near to a vessel that arrives as the
# second is in no gap. The number under which the stretches are drawn. And mm: the line on
# which the vessels that arrive end lies at most so far outside the declared outline.
_STRETCH_OF_THE_RING = 0.10
_NEAR_AN_ARRIVAL = 0.04
_DRAW_GAP = 9
_FARTHEST_OUTSIDE = 0.5
# and so many mm inside it begin those of the deep bed at the most.
_NEARER_THE_FOVEA = 0.1
# The greatest that a parameter of the deeper beds in lines may be: um by which the
# intermediate bed goes up and down, and the spread of the logarithm of a lumen.
_MOST_LEVEL_UM, _MOST_SPREAD = 50.0, 5.0
# The closed way about the zone that is its label is looked for as far as this outside the
# ring (mm), and a piece is cut at so many crossings with others at the most.
_BEYOND_THE_RING = 0.5
_CUTS_OF_A_PIECE = 8
# The roles of the pieces of an arterial and of a venous side tree and of a line, how a
# field takes the side trees of its box, and the name under which a plan keeps those of its
# eye.
_ARTERIOLE_OF_A_BED = interchange.ROLES.index("arteriole of a bed")
_VENULE_OF_A_BED = interchange.ROLES.index("venule of a bed")
_CAPILLARY_OF_A_BED = interchange.ROLES.index("capillary of a bed")
_TREES_OF_A_BOX = "by the node"
_KEPT_WITH_THE_PLAN = "the side trees of the eye"
# What the names of the parameters of a rule begin with. A number of the lines of a deeper bed
# is the parameter of the first of these names that there is.
_OF_THE_TREES, _OF_THE_CROWNS = ("side_tree_",), ("crown_",)
_OF_THE_DRAINAGE = ("deep_drain_",)
_OF_THE_WAYS = ("downhill_",)
_OF_THE_LINES = {
    _SUPERFICIAL: ("line_",),
    _INTERMEDIATE: ("middle_line_", "deep_line_", "line_"),
    _DEEP: ("deep_line_", "line_"),
}
# Under which key the description of a network has the counts of the lines of a bed.
_LINES_OF = {
    _SUPERFICIAL: "lines",
    _INTERMEDIATE: "lines_of_the_intermediate_bed",
    _DEEP: "lines_of_the_deep_bed",
}
# What a place at which blood leaves a bed is to the bed (``beds.Places.what``).
_DRAINS = 1

_Made = TypeVar("_Made")
_Rule = TypeVar("_Rule")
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
    """One of the three beds that are grown, or laid in lines, as it stands in the graph of
    its field: the places that it was given, the bed as it was handed on, and the number in
    the graph of each of its nodes and of each of its places (-1 for a place to which no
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
    the tissue and the corners of vessels at their branches: the points (the nodes of the
    graph under their numbers, then the points between two nodes), the pieces between them,
    the vessel of each piece, and how far (mm) the corners moved a point at the most."""

    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    a: np.ndarray
    b: np.ndarray
    vessel: np.ndarray
    cornered: float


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
    once and closed to writing: the forest; for every node the place of the other end of
    the piece that ends there, which is the node before it or, for the first node of a
    tree, its port, and whether the node is the end of a branch, a node on which no other
    of the forest hangs; for every tree the row of the drawn table on whose segment its port
    lies (``port_segment``); the drawn nodes that are thinner than their vessels are drawn,
    because these end in side trees (``thinner``: x, y, vessel type and radius, one row
    each); and the half axes of the fine mesh on which the forest was grown."""

    forest: side_trees.Forest
    from_x: np.ndarray
    from_y: np.ndarray
    ends: np.ndarray
    port_segment: np.ndarray
    thinner: np.ndarray
    fine_axes: tuple[float, float]


@dataclass
class _SideTreesOfTheBox:
    """The side trees of an eye in the built box of a field, as they stand in its
    graph. For every tree node that the box keeps, in the order of the forest: its node of
    the graph; the node of the graph at the other end of its piece, -1 for a node whose
    piece the box does not have, which begins a part of a tree without its foot; its place
    and that of the other end of its piece in the forest (mm); whether it is the end of a
    branch, in the whole forest; the kind of its tree and the lumen of its piece (mm, a
    diameter). With them the counts for the description of the network, to which the later
    steps add theirs."""

    node: np.ndarray
    upper: np.ndarray
    x: np.ndarray
    y: np.ndarray
    from_x: np.ndarray
    from_y: np.ndarray
    ends: np.ndarray
    vessel: np.ndarray
    lumen: np.ndarray
    record: dict[str, Any]
    # the counts of the lines of the three beds and of the crowns, by the keys under which
    # the description of the network has them
    of_beds: dict[str, dict[str, Any]] = field(default_factory=dict)
    # what the rule of the gaps reads of the superficial bed, until the gaps that the removal
    # opens are crossed; None where that rule crosses no gap
    gaps: lines.Gaps | None = None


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
    # the parameters that were given, and those of the deep bed that are the eye's own
    given: dict[str, Any] = field(default_factory=dict)
    own: dict[str, Any] = field(default_factory=dict)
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
    # where branches leave vessels, and how far each draws its vessel to its side; made with
    # the courses, and without a row where none does
    feet: np.ndarray | None = None
    courses: _Courses | None = None
    # which point of the courses every node of the network is
    points: np.ndarray | None = None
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


def _of_parameters(
    rule: Callable[..., _Rule],
    prefixes: tuple[str, ...],
    p: dict[str, Any],
    check: Callable[[_Rule], None] | None = None,
) -> _Rule:
    """The numbers of a rule that knows no parameters, a record whose every field is the
    parameter of its name behind the first of the ``prefixes`` with which there is one. A
    number that the rule refuses, or a further ``check`` of the record, is refused by the name
    of its parameter, in the words of the rule."""
    of = {
        entry.name: next(first + entry.name for first in prefixes if first + entry.name in p)
        for entry in dataclasses.fields(rule)
    }
    try:
        made = rule(**{name: p[named] for name, named in of.items()})
        if check is not None:
            check(made)
        return made
    except ValueError as refusal:
        named = re.sub(
            r"'(\w+)'", lambda found: f"'{of.get(found[1], found[1])}'", str(refusal)
        )
        raise ValueError(named.replace("Number", "Parameter", 1)) from None


def _tree_rule(p: dict[str, Any]) -> side_trees.Rule:
    """The rule of the side trees with the numbers of the parameters."""
    return _of_parameters(side_trees.Rule, _OF_THE_TREES, p)


def _line_rule(p: dict[str, Any], bed: int = _SUPERFICIAL) -> lines.Rule:
    """The rule of the lines of a bed with the numbers of the parameters. A number of the
    superficial bed is the parameter of its name behind ``line_``. One of the deep bed is that
    behind ``deep_line_``, and where there is none of that name the one of the superficial
    bed; one of the intermediate bed that behind ``middle_line_``, and else the one of the
    deep bed."""
    return _of_parameters(lines.Rule, _OF_THE_LINES[bed], p)


def _crown_rule(p: dict[str, Any]) -> crowns.Rule:
    """The rule of the crowns of the deep bed with the numbers of the parameters."""
    return _of_parameters(crowns.Rule, _OF_THE_CROWNS, p)


def _drainage_rule(p: dict[str, Any]) -> drains.Rule:
    """The rule of the drainage of the deep bed with the numbers of the parameters."""
    return _of_parameters(drains.Rule, _OF_THE_DRAINAGE, p)


def _way_rule(p: dict[str, Any]) -> downhill.Rule:
    """The rule of the ways of the deep bed with the numbers of the parameters, on the lattice
    of the lines of that bed."""
    side = _line_rule(p, _DEEP).cell
    return _of_parameters(downhill.Rule, _OF_THE_WAYS, p, lambda rule: rule.check_cells(side))


def _reach_of_the_corners(p: dict[str, Any]) -> float:
    """How far (mm) from a place a piece of a branch can lie from which it follows how far the
    corners of vessels move that place: a foot moves what lies within ``side_tree_pull_mm`` of
    it, by what the feet within twice that of it add up to, and looks along its branch."""
    piece = max(_LONGEST_PIECE_UNDER_TREES, p["side_tree_step"])
    return 3.0 * p["side_tree_pull_mm"] + _PULLS_ALONG + piece


def _reach_of_the_crowns(rule: crowns.Rule) -> float:
    """How far (mm) from a place a venous terminal can lie from which it follows what of a
    crown stands there: a crown reaches ``longest`` from its foot and follows from the feet
    within twice that and ``clear`` of it, and a foot lies beside its terminal."""
    return 3.0 * rule.longest + rule.clear + places.BESIDE


def _numbers_of_the_beds_in_lines(p: dict[str, Any]) -> None:
    """Refuse, by its name, a number of the three beds in lines and of the vessels between
    them that belongs to no rule and with which nothing can be laid."""

    def two_lengths(name: str) -> tuple[str, bool, str]:
        """Two wavelengths are above 0 mm, the shorter first."""
        shorter, longer = p[name]
        holds = 0.0 < shorter <= longer
        return name, holds, "two wavelengths above 0 mm, the shorter first"

    farthest, most = _FARTHEST_OUTSIDE, _MOST_SPREAD
    pulled = p["side_tree_pull_mm"]
    for name, holds, what in (
        ("side_tree_waviness", 0.0 <= p["side_tree_waviness"] <= 1.0, "a share from 0 to 1"),
        (
            "side_tree_pull_mm",
            0.0 < pulled <= _FARTHEST_PULLED,
            f"a distance above 0 and of at most {_FARTHEST_PULLED} mm",
        ),
        (
            "side_tree_pull_um",
            0.0 <= _UM * p["side_tree_pull_um"] <= _MOST_PULL * pulled,
            f"a distance from 0 um to {_MOST_PULL} of 'side_tree_pull_mm' ({pulled} mm), so "
            "that what one branch does moves no place past another",
        ),
        ("side_tree_ring_lumen", p["side_tree_ring_lumen"] > 0.0, "a number above 0"),
        (
            "side_tree_ring_farther",
            0.0 <= p["side_tree_ring_farther"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        (
            "side_tree_ring_broken",
            0.0 <= p["side_tree_ring_broken"] <= 1.0,
            "a share from 0 to 1",
        ),
        (
            "middle_level_um",
            0.0 <= p["middle_level_um"] <= _MOST_LEVEL_UM,
            f"a depth from 0 to {_MOST_LEVEL_UM:g} um",
        ),
        two_lengths("middle_level_lengths"),
        (
            "superficial_patch_sd",
            0.0 <= p["superficial_patch_sd"] <= most,
            f"a spread from 0 to {most:g}",
        ),
        two_lengths("superficial_patch_lengths"),
        (
            "middle_patch_sd",
            0.0 <= p["middle_patch_sd"] <= most,
            f"a spread from 0 to {most:g}",
        ),
        two_lengths("middle_patch_lengths"),
        (
            "middle_patch_lumens",
            0.0 < p["middle_patch_lumens"][0] <= 1.0 <= p["middle_patch_lumens"][1] < np.inf,
            "a number above 0 and of at most 1, and one from 1 up",
        ),
        (
            "middle_edge_farther",
            0.0 <= p["middle_edge_farther"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        (
            "deep_edge_farther",
            -_NEARER_THE_FOVEA <= p["deep_edge_farther"] <= farthest,
            f"a distance from -{_NEARER_THE_FOVEA} to {farthest} mm",
        ),
        (
            "deep_edge_wide",
            0.0 <= p["deep_edge_wide"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        (
            "deep_edge_rough",
            0.0 <= p["deep_edge_rough"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        two_lengths("deep_edge_lengths"),
        (
            "deep_points_from_edge_mm",
            0.0 <= p["deep_points_from_edge_mm"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        (
            "deep_crowns_from_edge_mm",
            0.0 <= p["deep_crowns_from_edge_mm"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        (
            "deep_patch_sd",
            0.0 <= p["deep_patch_sd"] <= most,
            f"a spread from 0 to {most:g}",
        ),
        two_lengths("deep_patch_lengths"),
        (
            "deep_rim_wider",
            0.0 <= p["deep_rim_wider"] <= most,
            f"a number from 0 to {most:g}",
        ),
        ("deep_rim_wider_mm", p["deep_rim_wider_mm"] > 0.0, "a distance above 0 mm"),
        (
            "deep_sway_sd",
            0.0 <= p["deep_sway_sd"] <= most,
            f"a spread from 0 to {most:g}",
        ),
        two_lengths("deep_sway_lengths"),
        (
            "deep_held_um",
            0.0 < p["deep_held_um"][0] <= p["deep_held_um"][1] < np.inf,
            "two lumens above 0 um, the second no less than the first",
        ),
        ("crown_venule", p["crown_venule"] > 0.0, "a number above 0"),
        ("pathway_lumen", p["pathway_lumen"] > 0.0, "a number above 0"),
    ):
        if not holds:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is {what}, like {PARAMS[name]}; "
                f"got {p[name]}."
            )


def _with_side_trees(p: dict[str, Any]) -> dict[str, Any]:
    """The parameters of a field with side trees, or an error that names the one with which
    such a field is none: every row of the node table drawn (``stems`` 0) and a number of the
    drawn vessels with which their rule says nothing, drawn pieces of more than 0.017 mm
    (``tree_piece``), a halo below ``side_tree_farthest`` or below what a crown of the deep
    bed (:func:`_reach_of_the_crowns`), a corner of a vessel (:func:`_reach_of_the_corners`),
    the lumen of a line, what drains through a vessel of the deep bed
    (``_THE_DRAINAGE_READS``) or a line of that bed (``downhill.Rule.upstream``, without the
    0.24 mm over which its noise is filtered and without what the directions of its lines
    read, ``deep_line_sight`` and their smoothing) reads, and a number of the trees, of their
    corners, of the lines of a bed, of the ways of the deep bed, of the crowns or of the
    terminal ring with which nothing can be laid."""
    wiring.side_tree_numbers(p)
    if not p["tree_piece"] <= _LONGEST_PIECE_UNDER_TREES:
        raise ValueError(
            "Parameter 'tree_piece' of the capillary beds is at most "
            f"{_LONGEST_PIECE_UNDER_TREES} mm where a field is built with side trees "
            f"('side_trees' 1), like {PARAMS['tree_piece']}; got {p['tree_piece']}. A "
            "side tree reads the walls of the drawn vessels at their nodes, so the drawn "
            "vessels have to come in short pieces."
        )
    farthest = _tree_rule(p).farthest
    along = max(_line_rule(p, bed).shared_within for bed in _GROWN_BEDS)
    of_crowns = _reach_of_the_crowns(_crown_rule(p))
    ways = _way_rule(p)
    of_ways = ways.upstream(_line_rule(p, _DEEP).cell) if ways.from_mm2 > 0.0 else 0.0
    _drainage_rule(p)
    _numbers_of_the_beds_in_lines(p)
    if p["halo"] < farthest:
        raise ValueError(
            f"Parameter 'halo' of the capillary beds is {p['halo']} mm, and a side tree "
            f"reaches up to {farthest} mm from its port in a straight line "
            "('side_tree_farthest'): a field with side trees is built with a halo of at "
            "least that, so that no part of a tree whose foot lies outside the built box "
            "comes into what is saved."
        )
    if p["halo"] < along:
        raise ValueError(
            f"Parameter 'halo' of the capillary beds is {p['halo']} mm, and the lumen of a "
            f"line follows from what stands up to {along:.4g} mm from it along the line "
            "(three times 'line_lumen_along' or 'deep_line_lumen_along'): a field with side "
            "trees is built with a halo of at least that."
        )
    of_corners = _reach_of_the_corners(p)
    if p["halo"] < of_corners:
        raise ValueError(
            f"Parameter 'halo' of the capillary beds is {p['halo']} mm, and where the "
            f"branches draw a vessel follows from the branches up to {of_corners:.4g} mm "
            f"from it (three times 'side_tree_pull_mm', {p['side_tree_pull_mm']} mm, and the "
            "beginning of a branch): a field with side trees is built with a halo of at "
            "least that, so that the corners of the vessels in what is saved are those of "
            "the eye."
        )
    if p["deep_drain_power"] > 0.0 and p["halo"] < _THE_DRAINAGE_READS:
        raise ValueError(
            f"Parameter 'halo' of the capillary beds is {p['halo']} mm, and how wide a vessel "
            "of the deep bed is follows from what of the bed drains through it "
            f"('deep_drain_power' {p['deep_drain_power']}), up to {_THE_DRAINAGE_READS} mm "
            "from it: a field with side trees is built with a halo of at least that, so that "
            "the lumens in what is saved are those of the eye."
        )
    if p["halo"] < of_ways:
        raise ValueError(
            f"Parameter 'halo' of the capillary beds is {p['halo']} mm, and whether a line of "
            f"the deep bed runs at a place follows from the ways up to {of_ways:.4g} mm from "
            f"it ('downhill_from_mm2', {p['downhill_from_mm2']} mm^2, at the inner edge "
            f"'downhill_from_edge' times as much, {p['downhill_from_edge']}): a field with side "
            "trees is built with a halo of at least that, so that the lines in what is saved "
            "are those of the eye."
        )
    if p["halo"] < of_crowns:
        raise ValueError(
            f"Parameter 'halo' of the capillary beds is {p['halo']} mm, and the crowns of the "
            f"deep bed at a place follow from the venules up to {of_crowns:.4g} mm from it "
            f"(three times 'crown_longest', {p['crown_longest']} mm, and 'crown_clear', "
            f"{p['crown_clear']} mm): a field with side trees is built with a halo of at least "
            "that, so that the crowns in what is saved are those of the eye."
        )
    if p["deep_eyes_differ"]:
        # how far a rule reads follows from the numbers of one entry, but for the ways, which
        # read by two: with every choice of these two, and with either value of all others, a
        # field has to be one, and so it is for every eye
        of_two = [
            "downhill_from_mm2" in entry or "downhill_shortest_mm" in entry
            for entry in bed_params.DEEP_OF_AN_EYE
        ]
        for others, *chosen in itertools.product((False, True), repeat=1 + sum(of_two)):
            of_the_two = iter(chosen)
            second = [next(of_the_two) if one else others for one in of_two]
            _with_side_trees(_deep_numbers(p, second))
    return p


def _deep_numbers(p: dict[str, Any], second: Sequence[bool]) -> dict[str, Any]:
    """The parameters of the deep bed of one eye (``bed_params.of_the_deep_bed``), which are its
    own and are drawn no second time."""
    return {**bed_params.of_the_deep_bed(p, second), "deep_eyes_differ": 0}


def _in_force(params: dict[str, Any] | None) -> dict[str, Any]:
    """The parameters of the beds in force, or an error for those with which a field
    is none: a margin or a halo below 0, a longest piece that is no length, and of a field
    with side trees what :func:`_with_side_trees` refuses."""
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
    return _with_side_trees(p) if p["side_trees"] else p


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
    (``stems`` 0), drawn pieces of more than 0.017 mm (``tree_piece``), a halo below
    ``side_tree_farthest``, below three times ``crown_longest`` and ``crown_clear`` or below
    what a corner of a vessel, the lumen of a line, what drains through a vessel of the deep
    bed or a line of that bed reads, and a number of the drawn vessels, of the trees, of their
    corners, of the lines of a bed, of their lumens, of the ways of the deep bed, of the crowns
    or of the terminal ring with which nothing can be laid (``side_tree_*``, ``line_*``,
    ``middle_*``, ``deep_line_*``, ``deep_edge_*``, ``deep_rim_*``, ``deep_drain_*``,
    ``deep_sway_*``, ``downhill_*``, ``*_patch_*``, ``crown_*``).

    What only a build finds is not known here, because it takes the eye or the field
    to find it: a field that does not lie on the fine mesh of its eye, which
    :func:`check_field` asks of a growth state; a halo that is too small for a field
    beside the fovea; a plan that keeps the side
    trees of another fine mesh; a box too large for the cells of the lines (``line_cell``)
    or for the side trees; and a wrong value of a rule of a tip, which the growth of a bed
    refuses under the name of the rule; a field with side trees grows no tip, and of these
    numbers it reads ``least_length``, ``step`` and ``ring_depth`` alone. Nor is what the
    plan of an eye and the fields of a box refuse of the parameters that they read, as a
    longest piece of a stem that is no length (``stem_piece``): that is refused where the
    plan or the fields are made. Of a field with side trees the numbers of the stems are
    asked here as well. Numbers with which a bed in lines has no line are not refused, but
    for a ``downhill_from_mm2`` that fewer than eight cells of its lattice drain: such
    a field has the vessels that stand without them and, unless every line is left out or no
    gap is to be crossed, fine capillaries from one of these to another.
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
    the node table drawn among them (``side_trees`` 1 with ``stems`` 0) and a halo that
    is smaller than a side tree reaches (``side_tree_farthest``) or than what a crown, a
    corner of a vessel, the lumen of a line, the way of a line of the deep bed or what drains
    through a vessel of it reads;
    :func:`check_parameters` refuses the same where there is no eye yet. What a field
    with side trees refuses only where it is built is not asked here: a plan that keeps the
    side trees of another fine mesh.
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
            layers = eye_layers(state, None, in_force)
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
        given=in_force,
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
    role of its row of the drawn table, and takes nothing of the waviness. With side trees
    the segments on which the trees of the box stand are among them, however far away the
    ends of these lie (:func:`_segments_under_the_trees`)."""
    plan = _made(build.plan)
    under = _segments_under_the_trees(build) if build.params["side_trees"] else None
    build.drawn = drawn = fields.drawn(plan, build.box, build.params, under)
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
    fine mesh (``side_trees.grow``).

    The drawn vessels are those of the box about the fine mesh, in the pieces of
    ``fields.drawn``. A tree node may stand on the fine mesh less ``fine_inset``, outside the
    declared outline of the avascular zone and farther than 1.05 disc radii from the centre
    of the disc. The line on which the vessels that arrive end lies
    ``side_tree_ring_farther`` outside that outline, on the lines from the fovea.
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
        """Where a tree node may stand."""
        ex, ey = x / (axis_x - inset), y / (axis_y - inset)
        fine = ex * ex + ey * ey <= 1.0
        near = np.hypot(x, y) < BEYOND_EVERY_ZONE
        if near.any():
            fine[near] &= of_eye.outside(_SUPERFICIAL, x[near], y[near]) >= 0.0
        dx, dy = x - disc_x, y - disc_y
        return fine & (dx * dx + dy * dy > from_disc * from_disc)

    ends_on, farther = of_eye.outline, p["side_tree_ring_farther"]
    if farther > 0.0:
        radius = np.maximum(np.hypot(*ends_on.T), _NO_RADIUS)
        ends_on = ends_on * (1.0 + farther / radius)[:, None]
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
        build.lumen,
        _tree_rule(p),
        outline=ends_on,
    )
    has_parent, above = forest.parent >= 0, np.maximum(forest.parent, 0)
    from_x = np.where(has_parent, forest.x[above], forest.port_x[forest.tree])
    from_y = np.where(has_parent, forest.y[above], forest.port_y[forest.tree])
    ends = np.bincount(forest.parent[has_parent], minlength=len(forest.x)) == 0
    # a node lies on the segment of the piece that ends there from the side of the root, and a
    # root on that of one that begins there
    segment = np.full(len(drawn.x), -1, dtype=np.int64)
    segment[drawn.b] = drawn.segment
    segment[drawn.a] = drawn.segment
    port_segment = segment[forest.port_node]
    of_drawn = np.column_stack([drawn.x, drawn.y, drawn.vtype, forest.thinned])
    thinner = of_drawn[forest.thinned < drawn.radius]
    for held in (from_x, from_y, ends, port_segment, thinner):
        held.setflags(write=False)
    return _SideTreesOfTheEye(
        forest, from_x, from_y, ends, port_segment, thinner, (axis_x, axis_y)
    )


def _side_trees_of_the_eye(build: _Build) -> _SideTreesOfTheEye:
    """The side trees of the eye of a build: those that its plan keeps, grown when the
    first field with side trees asks for them. A plan that keeps the side trees of
    another fine mesh than the growth state of the field has is refused."""
    kept = _made(build.plan).kept(
        _KEPT_WITH_THE_PLAN, functools.partial(_grown_side_trees, build)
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


def _needs_its_port(first: np.ndarray, along: np.ndarray) -> np.ndarray:
    """Which nodes of side trees read the drawn node that their tree leaves: the first of a
    tree, and those that lie nearer to it along the tree than 0.06 mm."""
    return first | (along < _TREE_BLEND)


def _segments_under_the_trees(build: _Build) -> np.ndarray:
    """The rows of the drawn table on whose segments the ports lie that tree nodes of the
    built box read. A drawn vessel is straight from row to row, and where the map of the plane
    and the ironing move two rows apart the vessels of a box, which are taken by their rows,
    could lack the segment between them."""
    of_eye = _side_trees_of_the_eye(build)
    forest = of_eye.forest
    inside = fields.in_box(fields.padded(build.box), forest.x, forest.y)
    reads = inside & _needs_its_port(forest.parent < 0, forest.along)
    return np.unique(of_eye.port_segment[forest.tree[reads]])


def _no_wider(
    x: np.ndarray,
    y: np.ndarray,
    vtype: np.ndarray,
    radius: np.ndarray,
    thinner: np.ndarray,
) -> np.ndarray:
    """The radii (mm) of nodes of drawn vessels, none wider than ``thinner`` has it for a
    node of its vessel type at its place: x, y, vessel type and radius, one row a node. A
    place is found by the 64-bit numbers of its coordinates, which every box of an eye gives
    a drawn node alike."""
    held = radius.copy()
    for vessel in (ARTERY, VEIN):
        mine = np.flatnonzero(vtype == vessel)
        those = thinner[thinner[:, 2] == vessel]
        if len(mine) and len(those):
            off, found = cKDTree(those[:, :2]).query(np.column_stack([x[mine], y[mine]]))
            same = off == 0.0
            held[mine[same]] = np.minimum(held[mine[same]], those[found[same], 3])
    return held


def _with_thin_ends(build: _Build) -> Drawn:
    """The drawn vessels of the box, thinner towards the ends from which side trees go on
    (``side_trees.Forest.thinned``): each node with the radius that it has in the eye, and in
    the graph no drawn piece wider than the node at its end away from the root. The sleeves
    of the vessels and what else the fields of the box read of them are those of the vessels
    before."""
    drawn, graph = _made(build.drawn), build.graph
    thinner = _side_trees_of_the_eye(build).thinner
    radius = _no_wider(drawn.x, drawn.y, drawn.vtype, drawn.radius, thinner)
    pieces = len(drawn.a)
    graph.radius[:pieces] = np.minimum(graph.radius[:pieces], radius[drawn.a])
    return dataclasses.replace(drawn, radius=radius)


def _side_trees_of_the_box(build: _Build) -> _Build:
    """The side trees of the eye in the built box, for a field that is built with them
    (``side_trees`` 1); a field without them is returned as it was given.

    The trees are those of the eye (:func:`_side_trees_of_the_eye`), and the fields of the
    box are told the rim that their arrivals make about the avascular zone, before anything
    of the superficial bed is read (``BedFields.set_rim``). The drawn vessels of the box get
    the radii that they have where side trees go on from their ends
    (:func:`_with_thin_ends`). Kept is every tree node in the box on which the beds are
    grown (``side_trees.cut_by_node`` on the padded box), in the order of the forest: the
    nodes come into the graph after the drawn ones and before anything of a bed, and so do
    the pieces. A piece runs from the node before, or from the drawn node of the port for
    the first node of a tree, to the node; it has half the lumen of the forest for its
    radius, the kind of its tree, the label of the superficial bed, the role of an arteriole
    or of a venule of a bed, the name of its node and no pathway. A kept node whose parent
    is not kept begins a part of a tree without its foot and has no piece.

    A node nearer to its port along the tree than 0.06 mm lies between the depth of
    its port and that of the superficial sheet by its share of that length; a node at
    or beyond it has the depth of the sheet as the fields give it. Its share of the
    waviness of the tissue is ``side_tree_waviness`` times that share, 1 at the most, times
    the share that a node of the superficial bed takes at its place.

    Then the fields are told the pieces of all the side trees of the eye, whose length
    near a cell is taken off what the superficial bed is asked there
    (``BedFields.set_side_trees``).
    """
    if not build.params["side_trees"]:
        return build
    of_box, graph = _made(build.fields), build.graph
    of_eye = _side_trees_of_the_eye(build)
    forest = of_eye.forest
    of_box.set_rim(_made(forest.rim))
    build.drawn = drawn = _with_thin_ends(build)
    found = side_trees.cut_by_node(forest, drawn.x, drawn.y, drawn.vtype, of_box.padded_box)
    of_forest, parent, first = found["of_forest"], found["parent"], found["first"]
    x, y, along = found["x"], found["y"], found["along"]
    kind, port = found["vtype"], found["port"]
    blended = along < _TREE_BLEND
    without_port = _needs_its_port(first, along) & (port < 0)
    if without_port.any():
        raise RuntimeError(
            f"{int(without_port.sum())} nodes of side trees that are the first of their tree "
            f"or lie nearer to its port than {_TREE_BLEND} mm along the tree lie in the box "
            "on which the beds are grown, and their ports are no drawn nodes of the box: the "
            "drawn vessels of a box were to hold the port of every such node."
        )
    share = np.minimum(along / _TREE_BLEND, 1.0)
    sheet = of_box.depth(_SUPERFICIAL, x, y)
    at_port = drawn.depth[np.maximum(port, 0)]
    depth = np.where(blended, at_port + share * (sheet - at_port), sheet)
    warp = build.params["side_tree_waviness"] * share * of_box.warp_share(x, y)
    node = graph.add_nodes(x, y, depth, warp)
    has_piece = (parent >= 0) | first
    upper = np.where(parent >= 0, node[np.maximum(parent, 0)], np.where(first, port, -1))
    role = np.where(kind == ARTERY, _ARTERIOLE_OF_A_BED, _VENULE_OF_A_BED)
    graph.add_vessels(
        upper[has_piece],
        node[has_piece],
        0.5 * found["lumen"][has_piece],
        kind[has_piece],
        _SUPERFICIAL,
        role[has_piece],
        name=found["name"][has_piece],
    )
    of_box.set_side_trees(forest.x, forest.y, of_eye.from_x, of_eye.from_y, _TAKE_OFF_PASSES)

    without_foot = (parent < 0) & ~first
    top = np.where(parent >= 0, parent, np.arange(len(x)))
    while not np.array_equal(top, top[top]):
        top = top[top]
    build.side_trees = _SideTreesOfTheBox(
        node=node,
        upper=upper,
        x=x,
        y=y,
        from_x=of_eye.from_x[of_forest],
        from_y=of_eye.from_y[of_forest],
        ends=of_eye.ends[of_forest],
        vessel=kind,
        lumen=found["lumen"],
        record={
            "tree_nodes_kept": int(len(x)),
            "trees_with_a_node_kept": int(len(np.unique(found["tree"]))),
            "parts_without_their_foot": int(without_foot.sum()),
            "nodes_in_parts_without_their_foot": int(without_foot[top].sum()),
            "pieces": int(has_piece.sum()),
        },
    )
    return build


################################
# The three beds that are grown #
################################


def _stands(build: _Build, bed: int) -> beds.Mask:
    """Where a bed stands, as the bed above it asks: outside the margin of what the
    bed may not enter, and where at least ``least_length`` is asked of it; and in a field with
    side trees outside the inner edge of its lines (:func:`_outside_the_edge`), which begin
    farther out than the bed."""
    of_box, least = _made(build.fields), build.params["least_length"]
    edge = None if build.side_trees is None else _outside_the_edge(build, bed)

    def there(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        stands = (of_box.barrier(bed, x, y)[0] <= 0.0) & (of_box.length(bed, x, y) >= least)
        return stands if edge is None else stands & (edge(x, y) > 0.0)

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


def _nearest(tree: cKDTree, at: np.ndarray, reach: float) -> np.ndarray:
    """The number of the nearest node of a ``tree`` to each of the places ``at``, (n, 2), and
    -1 where none lies within ``reach`` (mm).

    Of nodes at one distance, to 1e-9 mm, it is the one of the smaller x, then of the smaller
    y, then the first. The nodes of lines lie on a lattice, so that two are at one distance now
    and then, and which of them a tree gives follows from all that it holds."""
    away, nearest = tree.query(at, distance_upper_bound=reach)
    found = np.flatnonzero(np.isfinite(away))
    alike = tree.query_ball_point(at[found], away[found] + 1e-9, return_length=True) > 1
    for place in found[alike].tolist():
        nodes = np.array(sorted(tree.query_ball_point(at[place], away[place] + 1e-9)))
        x, y = tree.data[nodes].T
        nearest[place] = nodes[np.lexsort((y, x))[0]]
    return np.where(np.isfinite(away), nearest, -1)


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
    as the bed hands them on. A bed without a node has nothing to write."""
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
    place_node = np.full(len(bed.place_node), -1, dtype=np.int64)
    place_node[reached] = node[bed.place_node[reached]]
    build.beds[label] = _GrownBed(standing, bed, node, place_node, vessels)


def _grow(
    build: _Build,
    label: int,
    standing: beds.Places,
    **given: Any,
) -> None:
    """Grow one bed from the fields of the box and its places, and write it into the
    graph. In a box that holds the fovea and applies its rules the innermost vessels of
    the bed are marked, about the fovea and at the inner edge of the bed."""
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
        build.params,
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
    nearest = _nearest(tree, np.column_stack([x, y]), reach)
    found = nearest >= 0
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


def _in_a_gap(build: _Build, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Which pieces of the terminal ring of a field with side trees are left out, by their
    middles ``x``, ``y`` (mm; bool, one per piece).

    The ring is cut into stretches of equal angle about the fovea, about 0.1 mm long on the
    rim, and of these the share ``side_tree_ring_broken`` has no capillary: a hash of the
    number of a stretch says which. A piece within 0.04 mm of a vessel that arrives at the
    rim stays. Rim, stretches and arrivals are those of the eye, so every field leaves out
    the same pieces."""
    forest = _side_trees_of_the_eye(build).forest
    broken, rim = build.params["side_tree_ring_broken"], _made(forest.rim)
    if not (broken > 0.0 and len(x)):
        return np.zeros(len(x), dtype=bool)
    around = float(np.hypot(*(np.roll(rim, -1, axis=0) - rim).T).sum())
    count = max(int(round(around / _STRETCH_OF_THE_RING)), 1)
    share = (np.arctan2(y, x) + np.pi) / (2 * np.pi)
    stretch = np.floor(share * count).astype(np.int64)
    gap = (
        tissue.hash01(build.key, tissue.STREAMS["ring"], stretch, np.int64(_DRAW_GAP))
        < broken
    )
    if len(forest.tips):
        away, _ = cKDTree(forest.tips[:, :2]).query(np.column_stack([x, y]))
        gap &= away > _NEAR_AN_ARRIVAL
    return gap


def _banks_of_the_lines(
    build: _Build, standing: beds.Places
) -> tuple[lines.Banks, beds.Places]:
    """The vessels on which the lines of the superficial bed stand, and the same nodes as
    the places of that bed: the drawn vessels of the box, its side trees and the chain of
    the terminal ring, which are the links of the places ``standing`` of a grown bed.

    An artery feeds the bed, a vein drains it, and the ring, which says nothing of the
    direction of a line, is passing. The end of every branch of a side tree is a tip, from
    which a capillary goes on (``lines.Banks.tip``). The ring has gaps (:func:`_in_a_gap`):
    a piece there is no capillary, and its nodes stay banks, on which a line can stand. A
    vessel that arrives at the avascular zone ends on the rim, and the ring lies a little
    outside it: a capillary joins the two, to the nearest node of the ring within 0.03 mm.
    The depth of the ring is that of the bed. An artery keeps the bed free of lines beside it
    as far as its lumen has it (``fields.BedFields.free_beside_an_artery``), a drawn one as one
    of a side tree.
    """
    drawn, graph, trees = _made(build.drawn), build.graph, _made(build.side_trees)
    links = standing.links
    ring = np.unique(links[["a", "b"]].to_numpy()).astype(np.int64)
    solid = len(drawn.x) + len(trees.x)
    x = np.concatenate([drawn.x, trees.x, standing.xy[ring, 0]])
    y = np.concatenate([drawn.y, trees.y, standing.xy[ring, 1]])
    kind = np.concatenate([drawn.vtype, trees.vessel, np.zeros(len(ring), np.int64)])
    # towards the tip of a vessel: of a drawn node by the piece that ends there from the side
    # of the root, and at a root by one that begins there
    towards = np.zeros((len(x), 2))
    piece = np.column_stack(
        [drawn.x[drawn.a] - drawn.x[drawn.b], drawn.y[drawn.a] - drawn.y[drawn.b]]
    )
    towards[drawn.b] = piece
    towards[drawn.a] = piece
    towards[len(drawn.x) : solid] = np.column_stack(
        [trees.x - trees.from_x, trees.y - trees.from_y]
    )
    size = np.maximum(np.hypot(towards[:, 0], towards[:, 1]), 1e-9)
    of_the_ring = np.full(len(ring), 0.5 * build.lumen)
    radius = np.concatenate([drawn.radius, 0.5 * trees.lumen, of_the_ring])
    # the piece that ends at a node, from the side of the root: the drawn nodes are the first
    # of the graph
    bank_of_node = np.arange(len(graph.x))
    bank_of_node[trees.node] = len(drawn.x) + np.arange(len(trees.x))
    parent = np.full(len(x), -1, dtype=np.int64)
    parent[drawn.a] = drawn.b
    parent[len(drawn.x) : solid] = np.where(
        trees.upper >= 0, bank_of_node[np.maximum(trees.upper, 0)], -1
    )
    free, arteries = np.zeros(len(x)), np.flatnonzero(kind == ARTERY)
    free[arteries] = _made(build.fields).free_beside_an_artery(
        x[arteries], y[arteries], radius[arteries]
    )
    banks = lines.Banks(
        x=x,
        y=y,
        radius=radius,
        depth=np.concatenate(
            [drawn.depth, graph.depth[trees.node], np.full(len(ring), np.nan)]
        ),
        vtype=kind,
        along_x=towards[:, 0] / size,
        along_y=towards[:, 1] / size,
        tip=np.concatenate(
            [np.zeros(len(drawn.x), bool), trees.ends, np.zeros(len(ring), bool)]
        ),
        parent=parent,
        free=free,
    )
    number = np.full(len(standing.xy), -1, dtype=np.int64)
    number[ring] = solid + np.arange(len(ring))
    a, b = number[links["a"].to_numpy()], number[links["b"].to_numpy()]
    gap = _in_a_gap(build, 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]))
    links = links.assign(a=a, b=b)[~gap].reset_index(drop=True)
    trees.record["ring_pieces_left_out"] = int(gap.sum())
    tips, joined = _side_trees_of_the_eye(build).forest.tips, 0
    if len(ring) and len(tips):
        off, tip = cKDTree(np.column_stack([x[:solid], y[:solid]])).query(tips[:, :2])
        here = off < _SAME_PLACE
        gap, nearest = cKDTree(standing.xy[ring]).query(tips[here, :2])
        near = gap < _ARRIVAL_TO_THE_RING
        joined = int(near.sum())
        arrivals = {
            "a": tip[here][near],
            "b": solid + nearest[near],
            "radius": np.full(joined, 0.5 * build.lumen),
            "kind": np.full(joined, _CAPILLARY),
            "role": np.full(joined, _CAPILLARY_OF_A_BED),
            "pathway": np.full(joined, -1),
        }
        if joined:
            links = pd.concat([links, pd.DataFrame(arrivals)], ignore_index=True)
    trees.record["arrivals_joined_to_the_ring"] = joined
    return banks, beds.Places(
        xy=np.column_stack([x, y]),
        what=np.where(kind == ARTERY, 2, np.where(kind == VEIN, 1, 0)).astype(np.int8),
        port=np.ones(len(x), dtype=bool),
        node=np.concatenate(
            [np.arange(len(drawn.x)), trees.node, np.full(len(ring), -1, np.int64)]
        ),
        links=links,
    )


def _wider_from_place_to_place(bed: beds.Bed, wider: beds.Field) -> beds.Bed:
    """A bed in lines with the lumen of every piece multiplied by the number that ``wider``
    gives its middle."""
    middle = (0.5 * (of[bed.a] + of[bed.b]) for of in (bed.x, bed.y))
    return dataclasses.replace(bed, radius=bed.radius * wider(*middle))


def _once_between_two(bed: beds.Bed) -> tuple[np.ndarray, np.ndarray]:
    """The pieces of a bed that stay where two run between the same two nodes, the first of
    each (:func:`_first_of_two`), and for every piece the place of the one among them that
    stands for it. A line and what goes on from the end of a branch can be two such pieces."""
    low, high = np.minimum(bed.a, bed.b), np.maximum(bed.a, bed.b)
    _, first, stands_for = np.unique(
        low * np.int64(len(bed.x) + 1) + high, return_index=True, return_inverse=True
    )
    return first, stands_for


def _wider_towards_the_feet(build: _Build, bed: beds.Bed, drains_at: np.ndarray) -> beds.Bed:
    """A bed in lines with the lumen of every piece multiplied by what follows from the length
    of the bed that drains through it (:mod:`~vivarium_eye_vessels.retina.drains`), on the way
    to those of its places that are in ``drains_at``. Of two pieces between the same two nodes
    the one that stays is reckoned, and the other has its factor."""
    feet = bed.place_node[drains_at]
    first, stands_for = _once_between_two(bed)
    a, b = bed.a[first], bed.b[first]
    factor = drains.wider(
        a,
        b,
        np.hypot(bed.x[a] - bed.x[b], bed.y[a] - bed.y[b]),
        2.0 * bed.radius[first] / build.lumen,
        feet[feet >= 0],
        _drainage_rule(build.params),
    )
    return dataclasses.replace(bed, radius=bed.radius * factor[stands_for])


def _wider_along_the_way(build: _Build, label: int, bed: beds.Bed) -> beds.Bed:
    """A deeper bed in lines whose vessels are wider and narrower along their way: the lumen of
    every piece is multiplied by a factor whose logarithm is a smooth noise of
    ``deep_sway_sd``.

    Every strand, the pieces between two junctions of the bed, has a stretch of the noise of
    its own: it reads the noise at its places moved by up to 0.1 m either way, by two numbers
    that follow from its name, the least of the names of its pieces. So two vessels side by
    side have nothing in common, and one vessel goes on as it was over a part of the
    ``deep_sway_lengths``. Two pieces between the same two nodes are one for the strands, and
    make no junction."""
    p = build.params
    if p["deep_sway_sd"] == 0.0 or not len(bed.a):
        return bed
    first, stands_for = _once_between_two(bed)
    a, b = bed.a[first], bed.b[first]
    x, y = (0.5 * (of[a] + of[b]) for of in (bed.x, bed.y))
    names = tissue.hash_u64(
        build.key, tissue.STREAMS["strand_name"], label, *tissue.cell_names(x, y)
    )
    strand, strands = beds.chains(len(bed.x), a, b)[:2]
    name = np.full(strands, np.iinfo(np.uint64).max, dtype=np.uint64)
    np.minimum.at(name, strand, names)
    stream = tissue.STREAMS["strand_sway"]
    moved = [100.0 * tissue.hash01(name, stream, draw)[strand] for draw in (1, 2)]
    sway = _wave(build, "strand_sway", p["deep_sway_lengths"], label)
    factor = np.exp(p["deep_sway_sd"] * sway(x + moved[0], y + moved[1]))
    return dataclasses.replace(bed, radius=bed.radius * factor[stands_for])


def _patches_of_the_superficial_bed(build: _Build) -> beds.Field:
    """By what the lumens of the superficial bed in lines are multiplied at a place: a factor
    whose logarithm is a noise of the tissue of ``superficial_patch_sd``."""
    p = build.params
    lengths = p["superficial_patch_lengths"]
    patch = _wave(build, "patch", lengths, _LUMENS_OF_THE_SUPERFICIAL_LINES)
    return lambda x, y: np.exp(p["superficial_patch_sd"] * patch(x, y))


def _bed_in_lines(build: _Build, standing: beds.Places) -> _Build:
    """The superficial bed laid in lines between the side trees of the eye
    (:mod:`~vivarium_eye_vessels.retina.lines`). ``standing`` are the places of a grown
    superficial bed, of which the terminal ring is read.

    The bed is asked its length as the fields give it and has the depth of the layer model:
    it is not lowered under the drawn vessels, whose walls its lines meet. No line stands
    within 1.03 disc radii of the centre of the disc. Its vessels are wider and narrower from
    place to place (:func:`_patches_of_the_superficial_bed`). What the rule of its gaps reads is
    kept for those that open later (:func:`_gaps_that_opened`)."""
    of_box, trees = _made(build.fields), _made(build.side_trees)
    banks, at = _banks_of_the_lines(build, standing)

    def keeps(gaps: lines.Gaps) -> None:
        trees.gaps = gaps

    bed = lines.lay(
        build.key,
        _SUPERFICIAL,
        of_box.padded_box,
        functools.partial(of_box.length, _SUPERFICIAL),
        functools.partial(build.layers.bed_depth, _SUPERFICIAL),
        _off_the_disc(build),
        banks,
        at,
        build.lumen,
        _line_rule(build.params),
        outside=_outside_the_edge(build, _SUPERFICIAL),
        can_dive=_stands(build, _INTERMEDIATE),
        warp=of_box.warp_share,
        whole=functools.partial(build.layers.bed_length, _SUPERFICIAL),
        keeps=keeps,
    )
    bed = _wider_from_place_to_place(bed, _patches_of_the_superficial_bed(build))
    _write_bed(build, _SUPERFICIAL, at, bed)
    trees.of_beds[_LINES_OF[_SUPERFICIAL]] = dict(bed.counts)
    return build


def _superficial_bed(build: _Build) -> _Build:
    """The superficial bed: its places on the twigs of the pathways of the box, on
    veins and on the chain of the terminal ring; then its growth. A tip ends at the
    sleeve of an artery and may leave the plane where the intermediate bed stands.

    In a field with side trees the bed is laid in lines (:func:`_bed_in_lines`), and the
    terminal ring has the lumen ``side_tree_ring_lumen`` in the place of ``ring_lumen``."""
    plan, drawn, of_box, p = (
        _made(build.plan),
        _made(build.drawn),
        _made(build.fields),
        build.params,
    )
    if build.side_trees is not None:
        p = {**p, "ring_lumen": p["side_tree_ring_lumen"]}
    standing, build.pathways = places.superficial_places(plan, drawn, of_box, p)
    if build.side_trees is not None:
        return _bed_in_lines(build, standing)
    _grow(
        build,
        _SUPERFICIAL,
        standing,
        can_dive=_stands(build, _INTERMEDIATE),
        stop=of_box.in_sleeve,
        warp=of_box.warp_share,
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


def _wave(
    build: _Build, stream: str, lengths: tuple[float, float], component: int
) -> beds.Field:
    """A smooth noise of the tissue of unit variance as a function of places, held within two
    standard deviations."""
    waves = tissue.waves(build.key, tissue.STREAMS[stream], lengths, component=component)

    def held(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.clip(tissue.noise(np.stack([x, y], axis=-1), waves), -2.0, 2.0)

    return held


def _off_the_disc(build: _Build) -> beds.Mask:
    """Where a line of a bed, or a branch of a crown, may stand as far as the nerve head
    has it: farther than 1.03 disc radii from the centre of the disc."""
    anat = _made(build.plan).anat
    disc_x, disc_y = float(anat["disc"][0]), float(anat["disc"][1])
    nearest = _LINES_FROM_THE_DISC * float(anat["disc_radius"])

    def stands(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x - disc_x, y - disc_y) > nearest

    return stands


def _where_lines_stand(build: _Build, label: int) -> beds.Mask:
    """Where a line of a deeper bed may stand but for the inner edge of the bed: off the nerve
    head, and not where the bed has ended towards the periphery, because less than
    ``least_length`` is asked of it (``fields.BedFields.ended``)."""
    off_the_disc, ended = _off_the_disc(build), _made(build.fields).ended

    def stands(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return off_the_disc(x, y) & ~ended(label, x, y)

    return stands


def _outside_the_edge(build: _Build, label: int) -> beds.Field:
    """How far places lie outside the inner edge of the lines of a bed, mm, below 0 inside
    it, whatever the box. The lines of every bed are told it in every box: they lean round
    the fovea far outside the edge (``line_around_mm``, and ``deep_line_around_mm`` of the
    intermediate bed, and of the deep one where no foot holds its lines), and those of a deeper
    bed can begin farther outside the edge of their bed than the rules of the fovea reach
    (``fields``).

    Of the superficial bed it is the inner edge of the bed as the fields have it. The lines of
    the intermediate bed begin ``middle_edge_farther`` outside the edge of theirs. Those of the
    deep bed begin ``deep_edge_farther`` outside its edge, by ``deep_edge_wide`` times the
    square of the cosine of the angle from the horizontal through the fovea farther, more or
    less from place to place by a noise of the tissue of ``deep_edge_rough``."""
    of_box, p = _made(build.fields), build.params
    outside = functools.partial(of_box.outside, label)
    if label == _SUPERFICIAL:
        return outside
    if label == _INTERMEDIATE:
        return lambda x, y: outside(x, y) - p["middle_edge_farther"]
    ragged = _wave(build, "edge", p["deep_edge_lengths"], _EDGE_OF_THE_DEEP_LINES)

    def beyond(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        # 0 at the fovea itself, which has no angle
        beside = x * x / np.maximum(x * x + y * y, _NO_RADIUS**2)
        begins = p["deep_edge_farther"] + p["deep_edge_wide"] * beside
        return outside(x, y) - (begins + p["deep_edge_rough"] * ragged(x, y))

    return beyond


def _beyond_the_slope(build: _Build) -> beds.Mask:
    """Where a deeper bed can thin out towards the periphery: farther from the fovea than the
    rules of the foveal slope reach (the second number of ``foveal_reach`` of the layer model).
    Nearer to it the inner edge of the bed says how far apart its lines lie."""
    reach = build.layers.params["foveal_reach"][1]

    def thins(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x, y) > reach

    return thins


def _points_of_a_bed(
    build: _Build, label: int, standing: beds.Places, vtype: np.ndarray
) -> lines.Banks:
    """The places of a deeper bed as banks of its lines: points at which a vessel comes to the
    plane of the bed. ``vtype`` is the kind of each, 0 for one that says nothing of the
    direction of a line.

    From every point a capillary goes on, unless a line meets it there: from an arrival, one
    of the first places, ahead in the direction in which its line left the bed above; from a
    place of a pathway, which has no direction in the plane, to the nearest line. So no
    pathway comes to the bed in vain where a line is near."""
    dives = _made(build.beds[label - 1]).bed.dives
    count = len(standing.xy)
    along = np.zeros((count, 2))
    along[: len(dives)] = dives[["hx", "hy"]].to_numpy(dtype=float)
    return lines.Banks(
        x=standing.xy[:, 0],
        y=standing.xy[:, 1],
        radius=np.where(vtype > 0, 0.5 * build.lumen, _POINT_OF_A_BED),
        depth=np.full(count, np.nan),
        vtype=vtype,
        along_x=along[:, 0],
        along_y=along[:, 1],
        tip=np.ones(count, dtype=bool),
    )


def _deeper_bed_in_lines(
    build: _Build,
    label: int,
    banks: lines.Banks,
    standing: beds.Places,
    depth: beds.Field,
    below: beds.Mask,
    wider: beds.Field | None = None,
    beyond: lines.Banks | None = None,
    drains_at: np.ndarray | None = None,
) -> None:
    """Lay the intermediate or the deep bed of a field with side trees in lines, and tie it to
    the beds above.

    The lines stand on the ``banks``, which are the places ``standing`` in their order. The bed
    is asked its length as the fields give it and has the ``depth`` of its place. No line stands
    where the bed has ended (:func:`_where_lines_stand`), and where the bed thins out beyond the
    foveal slope lines are left out (:func:`_beyond_the_slope`). An end of a line in the open
    leaves the plane where a bed lies ``below``; where none does it rises, to the nearest node
    of the beds above within ``rise_reach``. The lumen of every piece is multiplied by the
    number that ``wider`` gives its middle. ``beyond`` are vessels of the bed outside the box
    that say something of the direction of its lines. Where the bed drains at some of the
    places, ``drains_at``, its lines are ways that lead to the veins among the banks
    (``lines.lay``), and a piece is wider the more of the bed drains through it. Every vessel
    is wider and narrower along its way (:func:`_wider_along_the_way`). And whatever these
    factors come to, no lumen lies outside ``deep_held_um``."""
    of_box = _made(build.fields)
    dives = _made(build.beds[label - 1]).bed.dives
    _arrivals_first(standing, dives, label)
    tree, above = _nodes_above(build, tuple(range(label - 1, 0, -1)))
    bed = lines.lay(
        build.key,
        label,
        of_box.padded_box,
        functools.partial(of_box.length, label),
        depth,
        _where_lines_stand(build, label),
        banks,
        standing,
        build.lumen,
        _line_rule(build.params, label),
        outside=_outside_the_edge(build, label),
        can_dive=below,
        warp=of_box.warp_share,
        rise=True,
        thins=_beyond_the_slope(build),
        beyond=beyond,
        ways=None if drains_at is None else _way_rule(build.params),
    )
    if wider is not None:
        bed = _wider_from_place_to_place(bed, wider)
    if drains_at is not None:
        bed = _wider_towards_the_feet(build, bed, drains_at)
    bed = _wider_along_the_way(build, label, bed)
    least, most = (0.5 * _UM * um for um in build.params["deep_held_um"])
    bed = dataclasses.replace(bed, radius=np.clip(bed.radius, least, most))
    _write_bed(build, label, standing, bed)
    _capillaries_of_tips(build, label, tree, above)
    _made(build.side_trees).of_beds[_LINES_OF[label]] = dict(bed.counts)


def _intermediate_bed_in_lines(build: _Build, standing: beds.Places) -> None:
    """The intermediate bed of a field with side trees. Its lines run between the points at
    which it is fed, the hubs of the arterial pathways, and those at which it is drained; its
    arrivals say nothing of their direction. The bed goes up and down in its thickness by a
    noise of the tissue of ``middle_level_um``, and its vessels are wider and narrower from
    place to place by a factor whose logarithm is one of ``middle_patch_sd``, held between the
    two ``middle_patch_lumens``."""
    p, kind_of = build.params, np.array([0, VEIN, ARTERY])
    level = _wave(build, "levels", p["middle_level_lengths"], _LEVELS_OF_THE_LINES)
    patch = _wave(build, "patch", p["middle_patch_lengths"], _LUMENS_OF_THE_MIDDLE_LINES)

    def depth(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The depth of the bed at places, with its ups and downs."""
        off = _UM * p["middle_level_um"] * level(x, y)
        return _made(build.fields).intermediate_depth_in_lines(x, y, off)

    def wider(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """How many times as wide the vessels at places are."""
        factor = np.exp(p["middle_patch_sd"] * patch(x, y))
        return np.clip(factor, *p["middle_patch_lumens"])

    banks = _points_of_a_bed(build, _INTERMEDIATE, standing, kind_of[standing.what])
    _deeper_bed_in_lines(
        build,
        _INTERMEDIATE,
        banks,
        standing,
        depth,
        _stands(build, _DEEP),
        wider,
    )


def _intermediate_bed(build: _Build) -> _Build:
    """The intermediate bed: its places are the ends of the tips, or of the lines, that
    left the superficial bed, the venules and the hubs of the pathways. It is one net on
    two levels, and its tips may leave the plane where the deep bed stands. In a field with
    side trees it is laid in lines (:func:`_intermediate_bed_in_lines`)."""
    plan, drawn, of_box = _made(build.plan), _made(build.drawn), _made(build.fields)
    dives = _made(build.beds[_SUPERFICIAL]).bed.dives
    standing, build.pathways = places.intermediate_places(
        plan, drawn, of_box, dives, _made(build.pathways), build.params
    )
    if build.side_trees is not None:
        _intermediate_bed_in_lines(build, standing)
        return build
    _deeper_bed(
        build,
        _INTERMEDIATE,
        standing,
        can_dive=_stands(build, _DEEP),
        node_depth=of_box.intermediate_depth,
    )
    return build


def _where_lines_of_the_deep_bed_stand(build: _Build, beyond: float = 0.0) -> beds.Mask:
    """Where a line of the deep bed of a field with side trees may stand, or what keeps
    ``beyond`` mm from its inner edge: off the nerve head, not where the bed has ended, and
    outside that edge. The answer is that of the eye, also for a place outside the box."""
    may, edge = _where_lines_stand(build, _DEEP), _outside_the_edge(build, _DEEP)

    def there(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return may(x, y) & (edge(x, y) > beyond)

    return there


def _where_vessels_come_to_the_deep_bed(build: _Build) -> beds.Mask:
    """Where the foot of a collecting venule and the landing of an arteriole may lie in the deep
    bed of a field with side trees: where its lines stand, ``deep_points_from_edge_mm`` and
    more outside their inner edge."""
    return _where_lines_of_the_deep_bed_stand(build, build.params["deep_points_from_edge_mm"])


def _branches_read_from(rule: lines.Rule, ways: downhill.Rule) -> float:
    """How far (mm) from a place of the deep bed the branch of a crown can lie at the most that
    says something of a line there. A line that is no way takes its direction from the nearest
    branch within ``sight``, smoothed with the directions about it. Whether a way is a line
    follows from the branches to which the bed drains upstream of it, and where no foot holds it
    from the directions that lines without ways have there."""
    of_directions = rule.sight + _SMOOTHED_FROM * rule.smooth
    if ways.from_mm2 == 0.0:
        return of_directions
    upstream = ways.upstream(rule.cell) if ways.free > 0.0 else 0.0
    return max(of_directions + upstream, ways.reads(rule.cell))


def _with_crowns(
    build: _Build, points: lines.Banks, standing: beds.Places
) -> tuple[lines.Banks, beds.Places, lines.Banks]:
    """The banks of the deep bed and the same nodes as its places: the ``points`` at which a
    vessel comes to it, which are the places ``standing``, and behind them the nodes of the
    crowns that grow about the feet of the collecting venules
    (:mod:`~vivarium_eye_vessels.retina.crowns`). And the crowns about feet outside the box
    that say something of the direction of a line that is saved, on which none stands.

    A crown is named by its pathway, and its branches keep ``deep_crowns_from_edge_mm`` from the
    inner edge of the lines. Its pieces are venules of the bed and belong to that pathway. They
    drain the bed, and the end of every branch is a tip, from which a capillary goes on. The
    crowns are told the feet of the eye that lie outside the box as well
    (``places.feet_of_others``), as far away as one can say what stands about a foot: so each is
    the crown that the eye has there.

    A crown of which a line says something (:func:`_branches_read_from`) can reach
    ``crown_longest`` from its foot, and where no other is near the foot can lie outside the
    box, however wide the halo. So the crowns of all feet that lie so near to what is saved are
    grown."""
    of_foot = sorted(
        (pathway.foot, name)
        for name, pathway in _made(build.pathways).items()
        if pathway.foot >= 0
    )
    feet, pathway_of = np.array(of_foot, dtype=np.int64).reshape(-1, 2).T
    rule, of_lines = _crown_rule(build.params), _line_rule(build.params, _DEEP)
    reads = _branches_read_from(of_lines, _way_rule(build.params)) + rule.longest
    names, others = places.feet_of_others(
        _made(build.plan),
        _made(build.drawn),
        _made(build.fields),
        _made(build.pathways),
        build.params,
        _where_vessels_come_to_the_deep_bed(build),
        max(reads - build.params["halo"], 0.0) + rule.apart + 2.0 * places.BESIDE,
    )
    may_stand = _where_lines_of_the_deep_bed_stand(
        build, build.params["deep_crowns_from_edge_mm"]
    )

    def about(names: np.ndarray, at: np.ndarray, others: np.ndarray) -> crowns.Crowns:
        """The crowns of the pathways ``names`` about their feet ``at``."""
        of_crowns = tissue.hash_u64(build.key, tissue.STREAMS["crown"], names)
        return crowns.grow(of_crowns, *at.T, may_stand, build.lumen, rule, others)

    of_box = np.column_stack([points.x[feet], points.y[feet]])
    grown = about(pathway_of, of_box, others)
    read = fields.in_box(build.saved, *others.T, reads)
    beyond = about(names[read], others[read], np.vstack([of_box, others[~read]]))
    more = len(grown.x) - len(feet)
    # the bank of every node of the crowns: a foot is one of the points already
    bank = np.r_[feet, len(points.x) + np.arange(more)]

    def with_them(of_points: np.ndarray, of_crowns: np.ndarray | float) -> np.ndarray:
        """A column of the points, with what the nodes of the crowns have in it."""
        column = np.r_[of_points, np.zeros(more, dtype=of_points.dtype)]
        column[bank] = of_crowns
        return column

    hangs = np.flatnonzero(grown.parent >= 0)
    parent = np.full(len(grown.x), -1, dtype=np.int64)
    parent[hangs] = bank[grown.parent[hangs]]
    ends = np.ones(len(grown.x), dtype=bool)
    ends[grown.parent[hangs]] = False
    banks = lines.Banks(
        x=with_them(points.x, grown.x),
        y=with_them(points.y, grown.y),
        radius=with_them(points.radius, 0.5 * grown.lumen),
        depth=with_them(points.depth, np.nan),
        vtype=with_them(points.vtype, VEIN),
        along_x=with_them(points.along_x, grown.along_x),
        along_y=with_them(points.along_y, grown.along_y),
        tip=with_them(points.tip, ends),
        parent=with_them(points.parent, parent),
    )
    links = pd.DataFrame(
        {
            "a": bank[hangs],
            "b": parent[hangs],
            "radius": 0.5 * grown.lumen[hangs],
            "kind": np.full(len(hangs), VEIN),
            "role": np.full(len(hangs), _VENULE_OF_A_BED),
            "pathway": pathway_of[grown.foot[hangs]],
        }
    )
    at_a_foot = np.zeros(len(feet), dtype=bool)
    at_a_foot[grown.foot[hangs]] = True
    _made(build.side_trees).of_beds["crowns"] = {
        "feet": len(feet),
        "feet_without_a_branch": int((~at_a_foot).sum()),
        "nodes": more,
        "ends_of_branches": int(ends[len(feet) :].sum()),
        "length_mm": float(more * crowns.STEP),
    }
    at = beds.Places(
        xy=np.column_stack([banks.x, banks.y]),
        what=with_them(standing.what, _DRAINS),
        port=np.ones(len(banks.x), dtype=bool),
        node=with_them(standing.node, -1),
        links=links,
    )
    count = len(beyond.x)
    of_others = lines.Banks(
        x=beyond.x,
        y=beyond.y,
        radius=0.5 * beyond.lumen,
        depth=np.full(count, np.nan),
        vtype=np.full(count, VEIN),
        along_x=beyond.along_x,
        along_y=beyond.along_y,
        parent=beyond.parent,
    )
    return banks, at, of_others


def _deep_bed_in_lines(build: _Build, standing: beds.Places) -> None:
    """The deep bed of a field with side trees: lines about the crowns of the collecting
    venules, from the points at which the bed is fed, which say nothing of their direction. No
    bed lies below. Its vessels, those of the crowns among them, are wider and narrower from
    place to place, by a factor whose logarithm is a noise of the tissue of ``deep_patch_sd``;
    wider by ``deep_rim_wider`` at the inner edge of the lines, the less the farther outside it,
    as a bell of ``deep_rim_wider_mm``; and the wider the more of the bed drains through them
    on the way to a foot (:func:`_wider_towards_the_feet`)."""
    p = build.params
    neither = np.zeros(len(standing.xy), dtype=np.int64)
    banks, at, beyond = _with_crowns(
        build, _points_of_a_bed(build, _DEEP, standing, neither), standing
    )
    patch = _wave(build, "patch", p["deep_patch_lengths"], _LUMENS_OF_THE_DEEP_LINES)
    feet = [pathway.foot for pathway in _made(build.pathways).values() if pathway.foot >= 0]
    outside = _outside_the_edge(build, _DEEP)

    def wider(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """How many times as wide the vessels at places are."""
        # beyond so many widths of the bell nothing is left of it
        off = np.clip(outside(x, y) / p["deep_rim_wider_mm"], 0.0, 8.0)
        of_the_rim = 1.0 + p["deep_rim_wider"] * np.exp(-(off**2))
        return of_the_rim * np.exp(p["deep_patch_sd"] * patch(x, y))

    _deeper_bed_in_lines(
        build,
        _DEEP,
        banks,
        at,
        functools.partial(_made(build.fields).depth, _DEEP),
        lambda x, y: np.zeros(np.shape(x), dtype=bool),
        wider,
        beyond,
        np.array(feet, dtype=np.int64),
    )


def _numbers_of_the_deep_bed(build: _Build) -> _Build:
    """Give an eye the numbers that are its own (``deep_eyes_differ``): of every entry of
    ``bed_params.DEEP_OF_AN_EYE`` it has the first value or the second, by a hash of the eye and
    of the place of the entry, so that every field of an eye has the same. From here on they stand
    among the parameters of the build, and ``build.own`` holds them. A field without side trees,
    and one whose eyes do not differ, is returned as it was given."""
    p = build.params
    if build.side_trees is None or not p["deep_eyes_differ"]:
        return build
    entries = np.arange(len(bed_params.DEEP_OF_AN_EYE))
    drawn = tissue.hash01(build.key, tissue.STREAMS["deep_of_the_eye"], entries)
    build.params = _with_side_trees(_deep_numbers(p, list(drawn >= 0.5)))
    build.own = {
        name: build.params[name] for entry in bed_params.DEEP_OF_AN_EYE for name in entry
    }
    return build


def _deep_bed(build: _Build) -> _Build:
    """The deep bed: its places are the ends of the tips, or of the lines, that left the
    intermediate bed, the collecting venules and the landings of the arterial pathways. In a
    field with side trees it is laid in lines about the crowns of the collecting venules
    (:func:`_deep_bed_in_lines`)."""
    plan, drawn, of_box = _made(build.plan), _made(build.drawn), _made(build.fields)
    dives = _made(build.beds[_INTERMEDIATE]).bed.dives
    with_side_trees = build.side_trees is not None
    standing, build.pathways = places.deep_places(
        plan,
        drawn,
        of_box,
        dives,
        _made(build.pathways),
        build.params,
        _where_vessels_come_to_the_deep_bed(build) if with_side_trees else None,
    )
    if with_side_trees:
        _deep_bed_in_lines(build, standing)
    else:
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
    there is none, of ``v3`` capillary lumens, or of ``crown_venule`` in a field with side
    trees. Arterial: an arteriole from the terminal to the hub, and one from the hub, or from
    the terminal where there is none, to every landing. In a field with side trees every one
    of them has the share ``pathway_lumen`` of its lumen. A vessel is made only to a place to
    which a piece of its bed came; each has the pathway of its terminal and runs as its blood
    does.
    """
    p, half = build.params, 0.5 * build.lumen
    up_from_the_foot = p["v3"]
    if build.side_trees is not None:
        half, up_from_the_foot = half * p["pathway_lumen"], p["crown_venule"]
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
                ends[VEIN].append((foot, upper, half * up_from_the_foot, name))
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
    (``bridges_edge``; a bed in lines has no node that is one of its edge); a chosen node
    gets a capillary from the nearest node of the bed above within 0.045 mm in the plane.
    An inlet of the deep bed: a node of that bed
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
        nearest = _nearest(trees[lower - 1], low.xy[pick], _BRIDGE_REACH)
        found = nearest >= 0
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


def _gaps_that_opened(build: _Build) -> _Build:
    """In a field with side trees the gaps that the removal opened in the superficial bed are
    crossed by fine capillaries, as the others of the bed were when it was laid
    (``lines.Gaps.crossed``).

    What goes with the removal there is for the most part the branches of side trees that feed
    nothing, and the lines had kept their distance from them. Every fine capillary begins and
    ends at a node at which a line or the terminal ring ends that stands, which can be the place
    at which a line stands on a vessel. It lies at the depth of the bed, to which it comes from
    that of a vessel that is left as a line does, and has the factor of its place on its lumen,
    as those have that were laid with the bed."""
    trees = build.side_trees
    if trees is None:
        return build
    trees.record["gaps_crossed_after_the_removal"] = 0
    if trees.gaps is None:
        # no gap of the bed is crossed at all
        return build
    graph, gaps, trees.gaps = build.graph, trees.gaps, None
    of_bed = graph.bed == _SUPERFICIAL
    branch = of_bed & np.isin(graph.role, (_ARTERIOLE_OF_A_BED, _VENULE_OF_A_BED))
    vessel = np.isin(graph.role, interchange.TREE_ROLES) | branch
    own, at = of_bed & ~vessel, np.column_stack([graph.x, graph.y])
    begin, end = at[graph.a[vessel]], at[graph.b[vessel]]
    # the banks of the bed are the drawn nodes, those of the side trees and the ring
    left = np.zeros(len(graph.x), dtype=bool)
    left[graph.a[vessel]] = left[graph.b[vessel]] = True
    of_vessels = np.r_[np.arange(len(_made(build.drawn).x)), trees.node]
    stands = np.ones(len(gaps.banks.x), dtype=bool)
    stands[: len(of_vessels)] = left[of_vessels]
    fine = gaps.crossed(at, graph.a[own], graph.b[own], begin, end, stands)
    graph.add_nodes(fine.x, fine.y, fine.depth, fine.warp)
    middle = (0.5 * (of[fine.a] + of[fine.b]) for of in (graph.x, graph.y))
    lumen = build.lumen * fine.lumens * _patches_of_the_superficial_bed(build)(*middle)
    graph.add_vessels(
        fine.a,
        fine.b,
        0.5 * lumen,
        _CAPILLARY,
        _SUPERFICIAL,
        _CAPILLARY_OF_A_BED,
        name=fine.name,
    )
    trees.record["gaps_crossed_after_the_removal"] = fine.count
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


def _feet_of_branches(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    lumen: np.ndarray,
    pull: float,
    reach: float,
) -> np.ndarray:
    """Where branches leave vessels, and how far each draws its vessel to its side: one row
    for every *foot*, (k, 4), in the order of their places: x and y of the node and the two
    parts of its displacement, all mm. The pieces of the vessels run from ``a`` to ``b``
    between nodes at ``x`` and ``y`` (mm) and have a ``lumen`` (mm, a diameter); one of less
    than 9 um does not count.

    A foot is a node at which three pieces or more meet. The two widest are the vessel that
    goes on, and each of the others begins a branch. So a node at which one vessel goes on
    from the end of another is none, and neither is the place at which two vessels cross,
    which have no node in common.

    A branch draws its foot by ``pull`` (mm) in the direction of the straight way over its
    first 0.05 mm, or as far as it runs without a branch. By less, in proportion, where it has
    less than 0.6 of the lumen of its vessel, the thinner of the two pieces; and by less from
    0.9 of that on, down to nothing where it is as wide: two such are the arms of a fork, and
    a last digit would say to which of them the vessel is drawn. What several branches of one
    foot do is added, but comes to no more than the most that one of them does by itself.

    A foot moves what lies within ``reach`` of it (:func:`_drawn_to_branches`), so two feet
    act on one place only where they lie within twice that of each other. Where the pulls of
    all that lie so near to a foot, its own among them, add up to more than 0.75 of ``reach``,
    it pulls by so much less. So no place is moved against another by more than 0.75 of their
    distance."""
    wide = np.flatnonzero(lumen >= _PULLS_FROM)
    ends = np.r_[a[wide], b[wide]]
    order = np.argsort(ends, kind="stable")
    standing = np.r_[wide, wide][order]
    begin = np.searchsorted(ends[order], np.arange(len(x) + 1))

    def meeting(node: int) -> np.ndarray:
        """The pieces that stand on a node."""
        return standing[begin[node] : begin[node + 1]]

    def leaves(node: int, piece: int) -> np.ndarray:
        """The unit vector in which the branch leaves that begins at a node with a piece."""
        here, long = node, 0.0
        while True:
            beyond = int(a[piece] + b[piece]) - here
            long += math.hypot(x[beyond] - x[here], y[beyond] - y[here])
            here, on = beyond, meeting(beyond)
            if long >= _PULLS_ALONG or len(on) != 2:
                break
            piece = int(on.sum()) - piece
        way = np.array([x[here] - x[node], y[here] - y[node]])
        return way / max(math.hypot(*way), _NO_RADIUS)

    found = []
    for node in np.flatnonzero(np.diff(begin) > 2).tolist():
        pieces = meeting(node)
        *branches, vessel, _ = pieces[np.argsort(lumen[pieces], kind="stable")].tolist()
        share = lumen[branches] / lumen[vessel]
        whole = np.minimum(share / _PULLS_WHOLE, (1.0 - share) / (1.0 - _AN_ARM_FROM))
        strength = pull * np.minimum(whole, 1.0)
        by = strength @ np.array([leaves(node, piece) for piece in branches])
        most, size = float(strength.max()), math.hypot(*by)
        if size > most:
            by = by * (most / size)
        if size > 0.0:
            found.append((x[node], y[node], *by))
    feet = np.array(found, dtype=float).reshape(-1, 4)
    feet = feet[np.lexsort(feet.T[::-1])]
    if len(feet):
        strength = np.hypot(feet[:, 2], feet[:, 3])
        near = cKDTree(feet[:, :2]).query_ball_point(
            feet[:, :2], 2.0 * reach, return_sorted=True
        )
        change = np.array([strength[those].sum() for those in near]) / reach
        feet[:, 2:] *= np.minimum(1.0, _MOST_PULL / np.maximum(change, _MOST_PULL))[:, None]
    return feet


def _drawn_to_branches(
    x: np.ndarray, y: np.ndarray, feet: np.ndarray, reach: float
) -> tuple[np.ndarray, np.ndarray]:
    """Where places (mm) come to lie by the pull of the branches: a vessel does not run
    straight on where a branch leaves it, but makes a small corner there, whose tip is on the
    side of the branch.

    The plane moves with every one of the ``feet`` (:func:`_feet_of_branches`): a place that
    lies where the foot does as far as the foot itself, another by the less the farther it
    lies from it in a straight line, in proportion, and one ``reach`` (mm) away or farther not
    at all. What several feet do is added, one after the other in their order. No two places
    come to lie at one: any two keep a quarter of their distance at the least."""
    if not (len(feet) and len(x)):
        return x, y
    moved_x, moved_y = x.copy(), y.copy()
    places = cKDTree(np.column_stack([x, y]))
    for foot_x, foot_y, by_x, by_y in feet.tolist():
        near = np.array(places.query_ball_point((foot_x, foot_y), reach), dtype=np.int64)
        off = np.hypot(x[near] - foot_x, y[near] - foot_y)
        share = np.maximum(1.0 - off / reach, 0.0)
        moved_x[near] += share * by_x
        moved_y[near] += share * by_y
    return moved_x, moved_y


def _feet_of_the_box(build: _Build, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The feet of the branches of the drawn vessels and of the side trees in the graph of a
    build (:func:`_feet_of_branches`), whose nodes lie at ``x`` and ``y``. A crown has none,
    whose branches are of the deep bed; nor has a field without side trees one, or a field
    with ``side_tree_pull_um`` 0."""
    graph, p = build.graph, build.params
    pull = _UM * p["side_tree_pull_um"]
    if build.side_trees is None or pull == 0.0:
        return np.zeros((0, 4))
    of_vessels = np.isin(graph.role, interchange.TREE_ROLES) | _of_side_trees(build)
    a, b, radius = (of[of_vessels] for of in (graph.a, graph.b, graph.radius))
    return _feet_of_branches(x, y, a, b, 2.0 * radius, pull, p["side_tree_pull_mm"])


def _with_corners(
    build: _Build, x: np.ndarray, y: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Where places of a build come to lie when its branches draw their vessels to their sides
    (:func:`_drawn_to_branches`): the places as they are where nothing does."""
    return _drawn_to_branches(x, y, _made(build.feet), build.params["side_tree_pull_mm"])


def _courses(build: _Build) -> _Build:
    """Cut every vessel of the built box into pieces along its course, and displace
    every point by the waviness of the tissue.

    A drawn piece is written as it is. Every other vessel is cut into as many pieces as its
    length in space, between its two nodes as grown, holds ``piece``. The points between its
    nodes lie on a smooth curve through the nodes that the vessel names before and after it,
    which is its straight line where it names none; they are moved sideways, to the left of
    the vessel seen from its first node, by the bow of a vessel between beds or of a join and
    by the swing of every vessel, each a share of its length in the plane; and their depth
    lies on the straight line. Then every point is displaced by the two noises of the plan
    times ``warp_um`` and its share of the waviness, which between two nodes lies between
    theirs. Last, in a field with side trees, the vessels get their corners: all points about
    the place at which a branch leaves a drawn vessel or a side tree move to the side of that
    branch (:func:`_drawn_to_branches`), whatever they are points of. No depth is another by
    that.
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
    wavy_x, wavy_y = np.r_[node_x, at_x], np.r_[node_y, at_y]
    build.feet = _feet_of_the_box(build, node_x, node_y)
    x, y = _with_corners(build, wavy_x, wavy_y)
    build.courses = _Courses(
        x=x,
        y=y,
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
        cornered=float(np.hypot(x - wavy_x, y - wavy_y).max(initial=0.0)),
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
    """The nodes of the chain of the terminal ring, (n, 2), each where the waviness of the
    tissue puts it. The chain is laid by a rule of the eye, one node about every ``step`` of
    the declared outline and ``ring_offset`` outside it, so every field can write all of it.
    In a field with side trees the nodes of the ring are nodes of the bed in lines and take
    ``line_waviness`` of the share of the waviness that a node of a grown bed takes, and the
    chain has all of them, also where the ring has a gap; by the corners of vessels
    (:func:`_with_corners`) it is not moved, because a field does not hold the branches about
    all of it."""
    of_box, plan, p = _made(build.fields), _made(build.plan), build.params
    outline = of_box.outline
    around = np.hypot(*(outline - np.roll(outline, 1, axis=0)).T).sum()
    count = max(_FEWEST_RING_NODES, int(round(around / p["step"])))
    theta = -np.pi + 2 * np.pi * (np.arange(count) + 0.5) / count
    radius = of_box.edge_radius(_SUPERFICIAL, theta) + p["ring_offset"]
    x, y = radius * np.cos(theta), radius * np.sin(theta)
    share = of_box.warp_share(x, y)
    if build.side_trees is not None:
        share = p["line_waviness"] * share
    wave_x, wave_y = plan.warp(x, y)
    amplitude = _UM * p["warp_um"]
    return np.column_stack([x + amplitude * share * wave_x, y + amplitude * share * wave_y])


def _outline_of_the_zone(build: _Build, stay: np.ndarray) -> np.ndarray:
    """The label of the avascular zone, the points (n, 2) of a closed polygon.

    Without side trees it is the chain of the terminal ring. In a field with side trees the
    ring has gaps, through which the zone goes on as far as the lines behind them. There
    the label is the innermost closed way about the fovea of all vessels that ``stay`` in
    the built box, drawn or not and of whatever bed, as they lie in the plane: where two of
    them cross, the way turns from the one to the other, and a capillary that runs straight
    down is one place, at which the vessels of its two ends meet. Inside it lies only what
    hangs into the zone from one place of that way, as the end of a vessel that arrives, which
    passes the ring, and the capillary that ties it back to the ring: some micrometres of
    vessel. Where the built box holds no closed way it is the chain as well."""
    chain = _chain_of_the_ring(build)
    if build.side_trees is None:
        return chain
    course, pieces = _made(build.courses), np.flatnonzero(stay)
    a, b = course.a[pieces], course.b[pieces]
    # a closed way is the innermost whatever lies farther out than it
    reach = float(np.hypot(*chain.T).max()) + _BEYOND_THE_RING
    near = np.hypot(course.x, course.y) < reach
    a, b = a[near[a] & near[b]], b[near[a] & near[b]]
    long = np.hypot(course.x[a] - course.x[b], course.y[a] - course.y[b])
    # a piece without a length in the plane has no direction there: its ends are one node
    points, upright = len(course.x), long < 1.0 / _NM
    joined = coo_matrix((np.ones(upright.sum()), (a[upright], b[upright])), (points, points))
    _, place = connected_components(joined, directed=False)
    first = np.unique(place, return_index=True)[1][place]
    a, b, longest = first[a[~upright]], first[b[~upright]], long.max(initial=0.0)
    x, y, a, b, _, _ = beds.resolve_crossings(
        course.x, course.y, a, b, float(longest), _CUTS_OF_A_PIECE
    )
    way, _ = beds.way_about_the_origin(x, y, a, b)
    return np.column_stack([x[way], y[way]]) if len(way) else chain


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


def _description(build: _Build, outline: np.ndarray | None) -> dict[str, Any]:
    """The description of the network of a field: the keys of the format, and under
    ``drawn`` the rule by which its drawn vessels were taken from the node table.
    ``outline`` is the label of the avascular zone, None for a network without one.

    The ends of the pathways, the feet of the collecting venules and the crossings lie where
    the corners of the vessels bring them (:func:`_with_corners`). What the removal left
    standing and the terminals that stayed bare have the places at which they were found,
    before the courses.
    """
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
    # the places of a description are those at which the vessels of the network lie
    ends = np.column_stack(_with_corners(build, *of_plan[["x", "y"]].to_numpy()[at].T))
    feet = np.column_stack(_with_corners(build, *_made(build.beds[_DEEP]).places.xy.T))
    crossings = drawn.crossings
    crossings_x, crossings_y = _with_corners(
        build, *(crossings[name].to_numpy(dtype=float) for name in ("x", "y"))
    )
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
            "outline_mm": None if outline is None else outline.tolist(),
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
            for x, y, on_top in zip(crossings_x, crossings_y, crossings["artery_on_top"])
        ],
        "removed": {
            **_made(build.removed).record,
            "bare_terminals": _made(build.ties).record,
        },
        "flow": {"solved": False, "note": _NO_FLOW_NOTE},
        "parameters": {
            "layers": _plain(layers.describe()),
            "fields": _plain(build.given),
        },
        "provenance": _plain(dict(build.table.attrs.get("metadata") or {})),
        "drawn": _plain(plan.drawn_record),
    }
    if build.side_trees is not None:
        described["side_trees"] = _side_trees_described(build)
    return described


def _side_trees_described(build: _Build) -> dict[str, Any]:
    """What the description of a network says of its side trees and of its beds in lines: the
    numbers of a field with side trees that are no parameters, how a field takes the trees of
    its box, the record of the forest of the eye with the fine mesh on which it stands, the
    counts of the lines of each of the three beds (``lines.lay``), those of the crowns of the
    deep bed in the built box, at how many places its vessels have a corner and how far these
    move a point at the most, and the counts of the field, which say what became of the trees:
    how many of their nodes the box keeps, how many parts stand without their foot, how many
    arrivals are joined to the terminal ring, and the pieces that the removal took, that it
    left standing, that the last step of the field took and that are saved. With
    ``deep_eyes_differ`` 1 it says the parameters of the deep bed that are the eye's own."""
    of_eye, trees = _side_trees_of_the_eye(build), _made(build.side_trees)
    return _plain(
        {
            "from_the_disc_radii": _TREES_FROM_THE_DISC,
            "lines_from_the_disc_radii": _LINES_FROM_THE_DISC,
            "blend_mm": _TREE_BLEND,
            "take_off_passes": _TAKE_OFF_PASSES,
            "trees_of_the_box": _TREES_OF_A_BOX,
            "forest": {**of_eye.forest.record, "fine_axes_mm": list(of_eye.fine_axes)},
            **{name: trees.of_beds[name] for name in (*_LINES_OF.values(), "crowns")},
            "corners": {
                "feet": len(_made(build.feet)),
                "farthest_mm": _made(build.courses).cornered,
            },
            "field": trees.record,
            **({"deep_of_the_eye": build.own} if build.own else {}),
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
    build.points = made[order]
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
    outline = _outline_of_the_zone(build, stay) if saves_the_ring else None
    build.result = (nodes, segments, _description(build, outline), _layer_grid(build))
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

    ``table`` is the node table as the trees of the network have it (:func:`_as_drawn`)
    and ``tree_pressure`` the pressure at every row of it. A node that stands at a row of
    that type has the pressure of the row. Any other lies inside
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
    on_the_table: pd.DataFrame | None = None,
) -> _Flow:
    """The blood of a network: the flow of every piece of its segments and the
    pressure of every one of its nodes, with the record for its description.

    ``nodes`` and ``segments`` are the two tables of the network and ``saved`` the
    square that they hold, field and margin, as x0, x1, y0, y1. ``sites`` are the
    tissue sites of the eye, (n, 2) in mm, and ``asked`` what each asks of its vessels
    in mm^2 of tissue supplied; ``table`` is the node table of the eye as the trees of the
    network have it, ``blood_flow`` its blood flow in mm^3 per second and ``params`` the
    parameters of the beds in force. ``on_the_table`` are the nodes with the places that they
    have on the segments of that table, where those of the network are others.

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
    straight = nodes if on_the_table is None else on_the_table
    of_tree = _on_the_trees(table, tree_pressure, straight, segments)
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


def _as_drawn(build: _Build) -> pd.DataFrame:
    """The node table of the eye of a build as the trees of its network have it. In a field
    with side trees the rows have the places and the radii of the plan, and those of the drawn
    vessels that end in side trees the radii that they have there; without side trees the
    table is the one that was given. The corners that the vessels make where branches leave
    them are not in it (:func:`_on_the_segments`)."""
    if build.side_trees is None:
        return build.table
    plan = _made(build.plan)
    vtype = build.table["vtype"].to_numpy()
    thinner = _side_trees_of_the_eye(build).thinner
    radius = _no_wider(plan.x, plan.y, vtype, plan.radius, thinner)
    return build.table.assign(x=plan.x, y=plan.y, radius=radius)


def _on_the_segments(build: _Build) -> pd.DataFrame:
    """The nodes of the network of a build, those of its drawn vessels with the places that
    they have on the straight segments of the drawn table, before the corners of the vessels
    moved them (:func:`_with_corners`): by these the pressure along a segment goes."""
    nodes, points, drawn = _made(build.result)[0], _made(build.points), _made(build.drawn)
    at = np.flatnonzero(points < len(drawn.x))
    places = {name: nodes[name].to_numpy().copy() for name in ("x", "y")}
    for name, held in places.items():
        held[at] = getattr(drawn, name)[points[at]]
    return nodes.assign(**places)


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
        sites,
        asked,
        _as_drawn(build),
        blood_flow,
        build.params,
        nodes,
        segments,
        build.saved,
        _on_the_segments(build),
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
    _numbers_of_the_deep_bed,
    _deep_bed,
    _between_the_beds,
    _nerve_fibre_bed,
    _first_of_two,
    _removal,
    _gaps_that_opened,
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
    ``layers`` is the layer model of the eye (without one that of :func:`eye_layers` for
    these parameters) and ``plan`` its plan (``wiring.eye_plan`` of state, node table,
    parameters and layers without one). A plan that is made once serves every field of
    its eye; a field that is given one is built on the layers of that plan and, without
    parameters of its own, with the parameters of that plan. ``nerve_fibre_bed`` is the
    generator of the bed of the nerve fibre layer, ``nerve_fibre.radial_capillaries``
    without one.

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

    With ``side_trees`` 1 among the parameters the field is built with the side trees of its
    eye and with its superficial, its intermediate and its deep bed in lines (the module says
    how). Where neither ``layers`` nor a plan is given it has the layer model that belongs to
    them, which is that of ``eye_layers(state, SIDE_TREE_LAYERS)``; a layer model that is
    given, or that of a plan that is given, is taken as it is. The trees are grown when the
    first such field asks for them, which takes half a minute to more than a minute for an eye,
    by how busy the machine is, and are kept
    with the plan: a plan that is given serves every such field of its eye with one forest,
    and a field without a plan grows the trees for itself. Its drawn vessels wind beside the
    segments of the node table on which those of any other field lie, and ``tree_node`` names
    the row whose node stands at a place, not a node of the table at that place. Such a field
    is refused with ``stems`` 0, with a ``tree_piece`` above 0.017 mm, with a halo below
    ``side_tree_farthest``, below three times ``crown_longest`` and ``crown_clear`` or below
    what a corner of a vessel, the lumen of a line, what drains through a vessel of the deep
    bed or a line of that bed reads, with a number of the drawn vessels, of the trees, of
    their corners, of the lines, of the ways of the deep bed, of the crowns or of the terminal
    ring with which nothing can be laid.
    """
    build = _built(state, nodes, centre, side, params, layers, plan, flow, nerve_fibre_bed)
    return _made(build.result)
