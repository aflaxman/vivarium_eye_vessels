"""Side trees of drawn vessels: the branches by which arterioles and venules go on down to
capillaries.

One rule serves every size. A drawn vessel gives off branches at uneven distances on both
sides, a branch does the same and forks towards its end, and the end of a drawn vessel goes
on as a branch. A branch is a way of steps of one length. How long it is to be is planned
before it runs, by a number drawn from a power law, and the long ones run before the short
ones. It winds a little, in curves that are the wider the longer it is to be, turns away
from what is near and never turns far from the direction in which it began. It ends where it
is as long as planned, where the next step would come too near to another vessel, and where
no vessel may stand. The lumen of a tree follows from the length of tree beyond every place,
so it thins from fork to fork. No vessel becomes thinner towards its end in one step: the
end of a drawn vessel and the tree that goes on from it thin by so much a mm at the most,
and a forest says how wide the drawn vessels are for that (``Forest.thinned``).

The module knows nothing of the retina. It is given plain arrays (the drawn vessels in
straight pieces: the places of their nodes, the radius and the vessel type of every node,
the two nodes of every piece), the key of an eye, the capillary lumen, a function of places
that says where a tree may stand, a box that holds every such place, the numbers of the
rule (``Rule``) and, where the tissue has a centre without vessels, the outline of that
centre as a closed line. Of the package it imports ``tissue`` and ``doors`` alone.

    forest = grow(key, x, y, radius, vtype, a, b, allowed, box, lumen, rule, outline)
    kept = cut_by_node(forest, drawn_x, drawn_y, drawn_vtype, box)

A forest (``Forest``) is made once for an eye and is the same whatever is asked of it
afterwards: ``cut_by_node`` gives the tree nodes that lie in a box. It grows in this order:

1. *To the centre*, where an outline is given. A vessel that ends near the outline goes on
   to it, the nearest first, and the longest stretches of the outline to which nothing
   comes get a branch of a vessel near them. The line from arrival to arrival is the *rim*
   of the forest.
2. *Ends.* Every other end of a drawn vessel goes on as a branch; one within reach of the
   centre turns towards it.
3. *Filling.* Branches of a few classes of length, the longest class first, run into the
   widest free places, each turning from step to step towards the wider of its two sides. A
   share of them does not keep from the vessels of the other kind and may become longer than
   planned, so that it can come up to a wall of theirs.
4. *Covering.* A place that is still far from every vessel gets a branch of the nearest
   vessel of the kind that is the farther away.
5. *Branches of the power law.* The filling, the vessels on their way to the centre and the
   drawn vessels send branches, and a branch of the filling parts into two at its end. They
   run in classes of planned length, the longest first, and send branches of their own.

**Where a branch leaves.** Along a vessel a place is drawn for every branch. A branch at the
side of a drawn vessel, of the filling or of the power law, and one of the filling that leaves
another of the filling look about that place for a bend (``bend_within``): they leave where the
vessel turns most away from their side, so on the outer side of a bend. On a straight stretch
they leave at the place itself. Every other branch leaves its host at the place that was drawn.

**What stands already** is looked up in two rasters over the box. One has cells of 10 um and
holds how far the middle of each lies beyond the nearest wall of the drawn vessels, whose axes
are places 6 um apart or less; it is read linear between the middles. The nearest wall is not
that of the nearest axis: a wide vessel comes before a finer one that runs beside it. The other
has cells of 5 um and holds in each the tree node that was laid there last. So a distance that
a branch keeps is kept to the size of such a cell, and not to the last digit.

**No rule reads an order of rows.** The drawn nodes are put into the order of their places
before anything grows, branches stand in the order of their names, and of two that clash the
one of the smaller name goes on.

**The last digit.** The growth computes with sines, cosines, arc tangents, exponentials,
logarithms and powers. Their last digit can differ from one numerical library or processor
to another, and a branch whose heading differs in it can come to stand elsewhere and let
another one pass: a forest that is grown elsewhere can differ in whole branches. On one
machine with one set of libraries the same vessels give the same forest in every process.

Every random number is a hash of a name: of a vessel, of a branch, of a step of a branch.
Lengths are mm, a lumen is a diameter, headings are radians. A box is x0, x1, y0, y1.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, fields
from typing import Any

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import tissue
from vivarium_eye_vessels.retina.doors import Door, as_float

ARTERY, VEIN = 1, 2
Box = tuple[float, float, float, float]
Mask = Callable[[np.ndarray, np.ndarray], np.ndarray]

# One stream for every use: the places at which branches leave a drawn vessel, how a branch
# is planned and runs, the names of branches, the names of nodes.
STREAM_PORT = tissue.STREAMS["side_tree_port"]
STREAM_WAY = tissue.STREAMS["side_tree_way"]
STREAM_CHILD = tissue.STREAMS["side_tree_child"]
STREAM_NODE = tissue.STREAMS["side_tree_node"]
_NONE = -1
_FAR = 9.0  # mm: stands for a distance where nothing is near
_CELL = 0.005  # mm: a cell of the raster that holds the tree nodes
_COARSE = 0.010  # mm: a cell of the raster that holds distances
_ROOM = 1 << 18  # entries of an array of nodes or branches when growth begins
_ASKED_AT_ONCE = 1 << 20  # cells in which branches look for others at one time
_CELLS_AT_ONCE = 1 << 19  # cells about axes that are held against their walls at one time

# Numbers that stand in the rule itself: a change of one is a change of the rule.
# A class of planned lengths ends at this share of the longest of its lengths. A branch is
# planned no longer than ``of_host`` of what its host has left, which is not more: so none
# belongs to the class of its host, and none is planned when the last class has run.
_CLASS_RATIO = 0.70
# A vessel goes on in a child that is at least this share as wide.
_AS_WIDE = 0.55
# mm: the places on the axes of the drawn vessels lie no farther apart than this; the radius
# that the filling gives a tree; what a branch takes off its distance from another node.
_ALONG_VESSELS = 0.006
# mm beyond a wall as far as which the raster of the walls has the distance of the middle of
# a cell from the nearest wall; farther out it is right to the size of a cell.
_EXACT_WITHIN = 0.05
_RADIUS_OF_A_TREE = 0.005
_HALF_A_BRANCH = 0.004
# mm: a branch of a branch does not see what stands of its own kind this near to its
# beginning, and a branch at the side of a drawn vessel begins this far outside the wall.
_ABOUT_ITS_BEGINNING = 0.034
_OUTSIDE_THE_WALL = 0.001
# mm: a branch of the power law may come so much nearer to the outline than ``rim_keep``, and
# no place is covered that lies nearer to it than that and so much more.
_NEARER_TO_THE_OUTLINE = 0.03
_COVERS_FROM = 0.05
# mm along a branch from which it turns away from what is near, and how far it sees then.
_LEFT_ITS_VESSEL = 0.028
_SEES = 0.07
# Radians: where a branch may not step it tries these turns aside, one after the other, and
# a vessel on its way to the centre those of the second list. A branch that is held to a
# curve turns aside less: by at most so many times the bend that a step of it may have.
_ASIDE = (0.35, -0.35, 0.75, -0.75)
_ASIDE_TO_THE_CENTRE = (0.0, 0.3, -0.3, 0.6, -0.6, 0.95, -0.95)
_BENDS_ASIDE = 3.3
# Radians: stands for the bend of a step that is not held.
_ANY_BEND = 9.0
# A vessel on its way to the centre keeps to a curve of this share of ``curve_long``, until
# it is this near to the outline (mm).
_CURVE_TO_THE_CENTRE = 0.5
_FREE_TO_BEND = 0.05
# No branch of the filling leaves another at a step before this one.
_FIRST_STEP_WITH_A_PORT = 4
# A branch of the filling that may come up to a wall may become so many times as long as it
# was planned, and ends where its next step would lie nearer to the wall than this (mm).
_GOES_ON_BY = 1.6
_AT_THE_WALL = 0.010
# The two arms of a fork: the side of each, and the least and the greatest share of what the
# branch had left over which it is planned; and mm, the shortest that one is planned.
_ARMS = ((1, 0.80, 1.15), (-1, 0.45, 0.95))
_LEAST_ARM = 0.045
# A branch that looks for a bend asks so many places, evenly spread over ``bend_within`` to
# either side of its own. mm: the turn of a vessel at a place is that between the straight way
# to it from so far before it and the straight way on to so far beyond it. And radians: what a
# place loses by lying as far from that of the branch as it may, and by its share if it is
# nearer, so that a branch does not leave its place for next to no turn.
_PLACES_ASKED = 9
_A_BEND = 0.06
_OFF_ITS_PLACE = 0.03
# Two branches at the two sides of a drawn vessel face each other below this share of
# ``every`` along it.
_FACING = 0.22
# mm: the drawn vessels as far as this from the middle of the centre belong to it.
_ABOUT_THE_CENTRE = 2.0
_OUTLINE_STEP = 0.004  # mm between the points of the outline on its way round

# The draws of a branch, under its name and the stream of its way: its planned length, the
# angle at which it leaves, its winding (with the number of the step), where it forks, the
# length and the angle of an arm, the side of the stronger arm, whether the next branch of
# its host leaves on the other side, how far on, and whether a branch of the filling may
# come up to a wall.
_LENGTH, _LEAVES, _WINDS, _FORKS, _ARM_LENGTH, _ARM_ANGLE = 1, 2, 3, 4, 5, 6
_ARM_SIDE, _CHANGES_SIDE, _NEXT, _REACHES = 7, 8, 9, 31
# Under the key of the eye in the same stream: a place on the outline, and how taut the
# rim is between two arrivals.
_PLACE_ON_THE_RIM, _TAUT = 11, 21
# Under the name of a path in the stream of the ports: the way to the next branch of a side,
# and the share of it that the first has.
_GAP, _FIRST_GAP = 1, 2
# What names the paths of the filling apart from those of the power law; and what is added
# to the number of a class of the filling for the places of its ports and for the names of
# its branches, and to the number of a round of the covering for the names of its branches.
_OF_THE_FILLING = 31
_OF_A_CLASS_PLACE, _OF_A_CLASS, _OF_A_ROUND = 40, 60, 80
# What names a branch apart from the others of its host, or of its place: the draws of the
# first branch of a host, a branch of a branch, a vessel on its way to the centre, the end
# of a drawn vessel that goes on and an arm at the end of a branch of the filling.
_FIRST_CHILD, _CHILD, _ARRIVES, _GOES_ON, _PARTS = 9, 10, 12, 13, 14


# ----------------------------------------------------------------------------------
# the numbers of the rule
# ----------------------------------------------------------------------------------
@dataclass(frozen=True)
class Rule:
    """The numbers of the rule of the side trees, with their defaults.

    Lengths are mm and angles degrees; a lumen is given in capillary lumens where its line
    says so. ``even``, ``even_long``, ``generations`` and ``fill_rounds`` are whole
    numbers.

    A number with which no forest can be grown, or with which one would take memory or
    time without bound, is refused when the record is made, with a ``ValueError`` that
    names it and whatever kind of number it comes as: what is no finite number, a whole
    number beyond every 64-bit number among it; a length that is not above 0 where it has
    to be; a share outside 0 to 1 and an angle outside 0 to 180 degrees; two numbers that
    belong together and stand the wrong way round; a length of a branch, or of the stretch on
    which it looks for a bend, of more than 1,000 steps; a distance from branch to branch
    below a step; a curve of a longest branch that
    is tighter than a step or than that of a shortest one, and arms at the end of the
    filling that are planned shorter than a shortest branch, where the number is not the 0
    that switches the one or the other off; a clearance of more than 0.5 mm; more than
    1,000 passes of evening, 100 rounds of covering or 10 generations; a class of the
    filling that ends at more than 0.95 of its longest length; and a branch of a branch
    that is longer than 0.7 of what its host has left.
    """

    step: float = 0.008  # a step of a branch, which is the length of a tree piece
    # --- where branches leave
    every: float = 0.265  # along one side of a drawn vessel of 20 um, from branch to branch
    every_branch: float = 0.295  # the same along a branch, its two sides together
    uneven: float = 0.415  # spread of the logarithm of these two distances
    # --- how long they are planned
    shortest: float = 0.08  # the least planned length
    longest: float = 0.367  # and the greatest
    power: float = 1.46  # a length is planned the less often by this power of it
    per_lumen: float = 35.1  # the longest branch of a drawn vessel, in lumens of the vessel
    of_host: float = 0.597  # the longest of a branch, as a share of what that has left
    # --- how they run
    leave_long: float = 42.3  # the angle to its vessel at which a longest branch leaves
    leave_short: float = 59.3  # and at which a shortest does
    leave_sd: float = 9.0  # spread of that angle
    bend_within: float = 0.08  # how far from its place a branch looks for a bend; 0: not
    wind: float = 10.0  # spread of the bend that a step adds, of a shortest branch
    wind_long: float = 0.66  # share of that which a longest branch has
    wind_kept: float = 0.72  # share of the last bend that a step keeps
    back: float = 0.07  # share of the turn back to its first direction, in a step
    room: float = 0.0605  # radians by which a step turns from a near side to a free one
    turn_run: float = 50.0  # the farthest from the first direction, of an end that goes on
    turn: float = 50.0  # and of every other branch of the power law
    curve_long: float = 0.16  # radius of the tightest curve of a longest branch; 0: any
    curve_short: float = 0.05  # and of a shortest one
    even: int = 12  # passes that draw the nodes of a branch between their neighbours
    even_long: int = 24  # the same for the filling, for ends and on the way to the centre
    # --- how they fork
    fork_from: float = 0.12  # a branch that is planned at least so long forks
    fork_low: float = 0.45  # the least share of its planned length at which it does
    fork_high: float = 0.80  # and the greatest
    fork_deg_low: float = 24.0  # the least angle by which an arm turns off
    fork_deg_high: float = 46.7  # and the greatest
    generations: int = 4  # branches of this generation have none; the first leave vessels
    farthest: float = 1.4  # no node of a tree lies farther from the node that it leaves
    # --- the filling
    fill_long: float = 1.67  # the longest planned length of the filling; 0: no filling
    fill_short: float = 0.406  # and the shortest
    fill_ratio: float = 0.72  # from the longest length of a class to the shortest
    fill_apart: float = 0.235  # what a branch keeps from vessels, in planned lengths
    fill_same: float = 1.39  # so many times that from its kind, one over it from the other
    fill_every: float = 0.998  # from port to port on a side, in longest lengths of the class
    fill_least: float = 0.60  # one that stays below this share of its class goes again
    fill_per_lumen: float = 61.2  # the longest that a vessel sends, in lumens of the vessel
    fill_farthest: float = 0.21  # a place this far from every vessel is covered; 0: none
    fill_rounds: int = 6  # rounds of covering at the most
    fill_turn: float = 60.0  # the farthest from the first direction
    fill_leave: float = 72.5  # the angle to its vessel at which such a branch leaves
    fill_reach: float = 0.31  # share of them that may come up to a wall of the other kind
    fill_fan: float = 0.16  # the two arms into which one parts at its end; 0: it does not
    # --- what branches keep from others
    clear_short: float = 0.0195  # a shortest branch
    clear_long: float = 0.0506  # a longest one
    # --- the ends of drawn vessels
    run_low: float = 0.253  # an end of 20 um goes on over at least so much
    run_high: float = 0.497  # and at the most
    aim_from: float = 2.2  # one that lies nearer to the middle of the centre turns to it
    aim_deg: float = 0.0  # by so much at the most
    aim_low: float = 0.55  # and goes on over at least this share of the way there
    aim_high: float = 0.95  # and at the most
    aim_most: float = 1.2  # but no farther than this
    # --- lumens
    end_lumen: float = 1.08  # capillary lumens: a branch at its end, and the thinnest tree
    beyond: float = 0.0364  # length of tree beyond a piece from which its lumen grows
    law: float = 2.55  # the power of a lumen that goes as the tree beyond it
    widest: float = 5.54  # capillary lumens: the widest tree piece
    of_wall: float = 0.80  # a branch at the side of a drawn vessel, in lumens of the vessel
    ease: float = 0.42  # over which an end goes from the lumen of its vessel to the law
    thin: float = 0.0379  # lumen per length: no vessel thins faster to its end; 0: any may
    # --- the centre
    rim_ends: float = 0.488  # an end that lies nearer to the outline goes on to it
    rim_apart: float = 0.372  # but not to a place that is nearer to an arrival
    rim_gap: float = 0.782  # the longest stretch of the outline to which nothing comes
    rim_from_low: float = 0.10  # a branch to such a stretch comes from at least so far
    rim_from_high: float = 1.3  # and at the most
    rim_lumen: float = 1.17  # capillary lumens: the thinnest vessel where it arrives
    rim_lumen_out: float = 1.8  # capillary lumens: and rim_over before it
    rim_over: float = 0.35  # the length between the two
    rim_slope: float = 0.042  # lumen per length that a branch may be wider away from there
    rim_pull: float = 0.10  # share of the angle to its goal that a step takes back
    rim_turn: float = 65.0  # the farthest from the way to the goal
    rim_clear: float = 0.022  # what a vessel on its way there keeps from others
    rim_bare: float = 0.16  # no branch leaves nearer to the outline
    rim_keep: float = 0.10  # what every other branch keeps from the outline
    rim_aside: float = 0.60  # share of a stretch over which the goal of its branch is drawn
    rim_deepest: float = 0.045  # how far inside the outline the rim may lie
    rim_taut: float = 0.2  # share of the way from the outline to the chord of two arrivals
    rim_wavy: float = 0.003  # by which the rim strays

    def __post_init__(self) -> None:
        _check_rule(self)


_SHARES = (
    "of_host",
    "fill_reach",
    "wind_long",
    "wind_kept",
    "back",
    "fork_low",
    "fork_high",
    "fill_ratio",
    "fill_least",
    "aim_low",
    "aim_high",
    "of_wall",
    "rim_pull",
    "rim_aside",
    "rim_taut",
)
_DEGREES = (
    "leave_long",
    "leave_short",
    "leave_sd",
    "wind",
    "turn_run",
    "turn",
    "fork_deg_low",
    "fork_deg_high",
    "fill_turn",
    "fill_leave",
    "aim_deg",
    "rim_turn",
)
# What every number of the rule may be by itself.
_DOOR = Door(
    of="the side trees",
    whole={
        "even": (0, 1000),
        "even_long": (0, 1000),
        "generations": (0, 10),
        "fill_rounds": (0, 100),
    },
    above_0=(
        "step",
        "every",
        "every_branch",
        "shortest",
        "longest",
        "power",
        "per_lumen",
        "farthest",
        "fill_ratio",
        "fill_apart",
        "fill_same",
        "fill_every",
        "fill_per_lumen",
        "run_high",
        "end_lumen",
        "beyond",
        "law",
        "widest",
        "of_wall",
        "rim_lumen",
        "rim_lumen_out",
        "rim_over",
    ),
    within={
        **{name: (0.0, 1.0, "a share from 0 to 1") for name in _SHARES},
        **{name: (0.0, 180.0, "an angle from 0 to 180 degrees") for name in _DEGREES},
    },
)
# Two numbers of which the first is not above the second.
_ASCENDING = (
    ("fork_low", "fork_high"),
    ("fork_deg_low", "fork_deg_high"),
    ("run_low", "run_high"),
    ("aim_low", "aim_high"),
    ("end_lumen", "widest"),
    ("rim_from_low", "rim_from_high"),
)
# Lengths that a branch can run, and distances from branch to branch and to a bend.
_LENGTHS_OF_BRANCHES = (
    "bend_within",
    "longest",
    "fill_long",
    "fill_fan",
    "run_high",
    "aim_most",
    "rim_ends",
    "rim_from_high",
)
_MOST_STEPS = 1000  # steps of such a length
_MOST_CLEARANCE = 0.5  # mm
_MOST_RATIO = 0.95  # from one class of the filling to the next
_MOST_POWER = 10.0
_MOST_NODES = 1 << 22  # nodes of a forest, and branches that wait to run
_MOST_FINE_CELLS = 1 << 25  # cells of 5 um in the raster of a box
_MOST_OUTLINE_POINTS = 1 << 20  # points of an outline
_FARTHEST = 1e6  # mm from zero, the place of a drawn node and the sides of a box
_WIDEST_CAPILLARY = 1.0  # mm


def _check_rule(rule: Rule) -> None:
    """Refuse, by its name, a number with which no forest can be grown or with which one
    would take memory or time without bound."""
    _DOOR.check(rule)
    step = as_float(rule.step)
    if not as_float(rule.shortest) < as_float(rule.longest):
        raise _DOOR.refused(
            "longest", f"above 'shortest' ({rule.shortest!r}), mm", rule.longest
        )
    if rule.fill_long and not as_float(rule.fill_short) <= as_float(rule.fill_long):
        raise _DOOR.refused(
            "fill_long",
            f"0 or not below 'fill_short' ({rule.fill_short!r}), mm",
            rule.fill_long,
        )
    for low, high in _ASCENDING:
        if not as_float(getattr(rule, low)) <= as_float(getattr(rule, high)):
            raise _DOOR.refused(
                high, f"not below {low!r} ({getattr(rule, low)!r})", getattr(rule, high)
            )
    for name in _LENGTHS_OF_BRANCHES:
        if as_float(getattr(rule, name)) > _MOST_STEPS * step:
            raise _DOOR.refused(
                name,
                f"at most {_MOST_STEPS} steps of a branch ('step', {rule.step!r} mm)",
                getattr(rule, name),
            )
    for name, least in (
        ("curve_long", "step"),
        ("curve_long", "curve_short"),
        ("fill_fan", "shortest"),
    ):
        if 0.0 < as_float(getattr(rule, name)) < as_float(getattr(rule, least)):
            raise _DOOR.refused(
                name,
                f"0 or not below {least!r} ({getattr(rule, least)!r}), mm",
                getattr(rule, name),
            )
    for name in ("every", "every_branch"):
        if as_float(getattr(rule, name)) < step:
            raise _DOOR.refused(
                name,
                f"not below a step of a branch ('step', {rule.step!r} mm)",
                getattr(rule, name),
            )
    if rule.fill_long and as_float(rule.fill_every) * as_float(rule.fill_short) < step:
        raise _DOOR.refused(
            "fill_every",
            "a share of 'fill_short' that is not below a step of a branch ('step', "
            f"{rule.step!r} mm; 'fill_short', {rule.fill_short!r} mm)",
            rule.fill_every,
        )
    for name, most, what in (
        ("clear_short", _MOST_CLEARANCE, "mm"),
        ("clear_long", _MOST_CLEARANCE, "mm"),
        ("rim_clear", _MOST_CLEARANCE, "mm"),
        ("fill_ratio", _MOST_RATIO, "of the longest length of a class"),
        ("power", _MOST_POWER, "as a power"),
        ("of_host", _CLASS_RATIO, "of what the host has left"),
    ):
        if as_float(getattr(rule, name)) > most:
            raise _DOOR.refused(name, f"at most {most} {what}", getattr(rule, name))


@dataclass(frozen=True, eq=False)
class Forest:
    """The side trees of an eye, as arrays that are closed to writing.

    One entry per tree node, a parent before its children: ``x``, ``y`` (mm), ``parent``
    (a tree node, -1 for the first node of a tree), ``vtype`` (1 artery, 2 vein), ``name``
    (uint64), ``generation`` (of its branch: 0 for an end of a drawn vessel that goes on, 1
    for a branch that leaves a drawn vessel, for the filling and for a vessel on its way to
    the centre, and one more than its host for every other), ``tree`` (the number of its
    tree), ``along`` (mm, how far the node lies along its tree from the port: the pieces
    from the port to the node times the step), ``beyond`` (mm, how much tree lies beyond
    the piece that ends at the node, that piece with it: the nodes that hang on the node,
    the node with them, times the step), ``lumen`` (mm, a diameter, of the piece that ends
    at the node) and ``arriving`` (whether it belongs to a vessel on its way to the
    centre). A step is the length of a piece as it was laid; the nodes of a branch are
    drawn between their neighbours afterwards, so most pieces are a little shorter, and the
    first of a branch that hangs on a node which was drawn aside can be longer.

    One entry per tree: ``port_x``, ``port_y`` (the place of the drawn node that the tree
    leaves, its *port*, as the 64-bit numbers that were handed over: by them and the vessel
    type every box finds the node among its own drawn nodes), ``port_vtype``, ``port_tip``
    (whether the tree goes on from the end of a drawn vessel) and ``port_node`` (the number
    of that node in the arrays of the call that grew the forest; no name). Several trees
    can leave one node.

    One entry per drawn node, in the order of the arrays of the call: ``thinned`` (mm), the
    radius of the node when every drawn vessel is thinned towards its ends. At an end a
    vessel is as wide as what goes on from there, or as a branch at its end where nothing
    does, and from there up it is wider by no more than ``thin`` of the rule for every mm; at
    a fork the wider of the two ways counts. No radius is above the one that was handed over.
    A vessel is not thinned where it lies on the border of the box or outside it, since there
    it does not end, and none is where ``thin`` is 0. The trees are grown on the vessels as
    they were handed over: whoever draws both takes these radii for the drawn ones.

    ``rim`` is the line from arrival to arrival about the centre, the points (n, 2) of a
    closed polygon: the outline itself where fewer than three vessels arrive, None where no
    outline was given. ``tips`` (k, 3) are the arrivals: x, y and the vessel type.

    ``record`` holds plain counts of the growth.
    """

    x: np.ndarray
    y: np.ndarray
    parent: np.ndarray
    vtype: np.ndarray
    name: np.ndarray
    generation: np.ndarray
    tree: np.ndarray
    along: np.ndarray
    beyond: np.ndarray
    lumen: np.ndarray
    arriving: np.ndarray
    port_x: np.ndarray
    port_y: np.ndarray
    port_vtype: np.ndarray
    port_tip: np.ndarray
    port_node: np.ndarray
    rim: np.ndarray | None
    tips: np.ndarray
    thinned: np.ndarray
    record: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for entry in fields(self):
            held = getattr(self, entry.name)
            if isinstance(held, np.ndarray):
                held.setflags(write=False)


# ----------------------------------------------------------------------------------
# what is handed over, and what is refused
# ----------------------------------------------------------------------------------
def _checked_box(box: Box) -> Box:
    """A box as four 64-bit numbers, or an error that says what a box is: also for a
    side that is a whole number beyond every 64-bit number, which is no finite one."""
    refusal = (
        "'box' of the side trees is four finite numbers x0, x1, y0, y1 with x0 <= x1 "
        f"and y0 <= y1; got {box!r}."
    )
    try:
        x0, x1, y0, y1 = (float(v) for v in box)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(refusal) from None
    if any(isinstance(v, (str, bytes, bool, np.bool_)) for v in box) or not (
        np.isfinite([x0, x1, y0, y1]).all() and x0 <= x1 and y0 <= y1
    ):
        raise ValueError(refusal)
    return x0, x1, y0, y1


def _box_of_the_tissue(box: Box) -> Box:
    """A box in which trees grow: four numbers as ``_checked_box`` gives them, none
    farther from zero than the place of a drawn node may lie, and a box that is no larger
    than the rasters of the growth may be."""
    x0, x1, y0, y1 = _checked_box(box)
    if not (-_FARTHEST <= x0 and x1 <= _FARTHEST and -_FARTHEST <= y0 and y1 <= _FARTHEST):
        raise ValueError(
            f"'box' of the side trees lies within {_FARTHEST:g} mm of zero, as the places "
            f"of the drawn vessels do; got {box!r}."
        )
    cells = (math.ceil((x1 - x0) / _CELL) + 1) * (math.ceil((y1 - y0) / _CELL) + 1)
    if cells > _MOST_FINE_CELLS:
        raise ValueError(
            f"'box' of the side trees holds at most {_MOST_FINE_CELLS} cells of {_CELL} mm, "
            f"the raster on which tree nodes are looked up; got {box!r}, which holds "
            f"{cells}."
        )
    return x0, x1, y0, y1


def _checked_answer(answer: object, shape: tuple[int, ...]) -> np.ndarray:
    """What the mask answered for the places that it was asked, as truth values, or an
    error that names ``allowed``: one truth value for every place, as an array of
    booleans, or of 0 and 1, of the shape of the places."""
    refusal = (
        "'allowed' of the side trees answers with one truth value for every place that it "
        f"is asked, as an array of booleans, or of 0 and 1, of the shape {shape}; "
    )
    try:
        told = np.asarray(answer)
    except (TypeError, ValueError):
        told = np.asarray(None)
    if told.shape != shape or told.dtype.kind not in "biuf":
        raise ValueError(
            f"{refusal}got {type(answer).__name__}, as an array of the type {told.dtype} "
            f"and the shape {told.shape}."
        )
    if told.dtype.kind == "b":
        return told
    wrong = (told != 0) & (told != 1)
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(f"{refusal}place {row} got {told[row]!r}.")
    return told != 0


def _column(values: np.ndarray, entry: str, whole: bool) -> np.ndarray:
    """One array of numbers along one axis, or an error that names the entry."""
    column = np.asarray(values)
    kinds = "iu" if whole else "iuf"
    if column.ndim != 1 or column.dtype.kind not in kinds:
        raise ValueError(
            f"{entry!r} of the drawn vessels is one array of "
            f"{'whole numbers' if whole else 'numbers'} along one axis; got an array of the "
            f"type {column.dtype} and the shape {column.shape}."
        )
    return column.astype(np.int64 if whole else np.float64)


def _checked_vessels(
    x: np.ndarray,
    y: np.ndarray,
    radius: np.ndarray,
    vtype: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The drawn vessels as arrays of 64-bit numbers, or an error that names the entry
    and the first row that has it."""
    x, y = _column(x, "x", False), _column(y, "y", False)
    radius, vtype = _column(radius, "radius", False), _column(vtype, "vtype", True)
    a, b = _column(a, "a", True), _column(b, "b", True)
    n = len(x)
    for entry, column in (("y", y), ("radius", radius), ("vtype", vtype)):
        if len(column) != n:
            raise ValueError(
                f"'x' and {entry!r} of the drawn vessels have one entry per node; got "
                f"{n} and {len(column)}."
            )
    if len(a) != len(b):
        raise ValueError(
            "'a' and 'b' of the drawn vessels have one entry per piece; got "
            f"{len(a)} and {len(b)}."
        )
    for entry, column in (("x", x), ("y", y)):
        if not np.isfinite(column).all():
            row = int(np.flatnonzero(~np.isfinite(column))[0])
            raise ValueError(
                f"{entry!r} of the drawn vessels is a finite place; node {row} has "
                f"{column[row]!r}."
            )
        far = (column > _FARTHEST) | (column < -_FARTHEST)
        if far.any():
            row = int(np.flatnonzero(far)[0])
            raise ValueError(
                f"{entry!r} of the drawn vessels is a place within {_FARTHEST:g} mm of "
                f"zero; node {row} has {column[row]!r}."
            )
    wrong = ~(np.isfinite(radius) & (radius > 0))
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(
            f"'radius' of the drawn vessels is a finite number above 0; node {row} has "
            f"{radius[row]!r}."
        )
    wrong = (vtype != ARTERY) & (vtype != VEIN)
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(
            f"'vtype' of the drawn vessels is {ARTERY} (artery) or {VEIN} (vein); node "
            f"{row} has {int(vtype[row])}."
        )
    for entry, column in (("a", a), ("b", b)):
        wrong = (column < 0) | (column >= n)
        if wrong.any():
            row = int(np.flatnonzero(wrong)[0])
            raise ValueError(
                f"{entry!r} of the drawn vessels names a node, 0 to {n - 1}; piece {row} "
                f"names {int(column[row])}."
            )
    order = np.lexsort((vtype, y, x))
    same = (
        (x[order][1:] == x[order][:-1])
        & (y[order][1:] == y[order][:-1])
        & (vtype[order][1:] == vtype[order][:-1])
    )
    if same.any():
        at = int(np.flatnonzero(same)[0])
        first, second = sorted((int(order[at]), int(order[at + 1])))
        raise ValueError(
            "Two drawn nodes of one kind stand at one place, where a port is known by its "
            f"place and its kind: the nodes {first} and {second} of the type "
            f"{int(vtype[first])} at ({x[first]!r}, {y[first]!r})."
        )
    twice = np.bincount(a, minlength=n) > 1
    if twice.any():
        raise ValueError(
            "A node of a drawn vessel is the end away from the root ('a') of one piece at "
            f"the most; node {int(np.flatnonzero(twice)[0])} is that of several."
        )
    wrong = vtype[a] != vtype[b]
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(
            "The two nodes of a piece of a drawn vessel are of one type; piece "
            f"{row} joins the nodes {int(a[row])} and {int(b[row])} of the types "
            f"{int(vtype[a[row]])} and {int(vtype[b[row]])}."
        )
    root = np.arange(n)
    root[a] = b
    for _ in range(max(1, n.bit_length())):
        root = root[root]
    without = np.zeros(n, dtype=bool)
    without[a] = True
    if without[root].any():
        raise ValueError(
            "The pieces of the drawn vessels are trees: from every node the way from 'a' to "
            f"'b' comes to a root; that from node {int(np.flatnonzero(without[root])[0])} "
            "comes back to itself."
        )
    return x, y, radius, vtype, a, b


def _checked_outline(outline: np.ndarray | None, box: Box) -> np.ndarray | None:
    """The outline of the centre as points (n, 2), None where none was given, or an error
    that names ``outline``: a closed polygon of three points or more inside the box, and no
    longer than that its points on the way round can be counted."""
    if outline is None:
        return None
    line = np.asarray(outline)
    if (
        line.ndim != 2
        or line.shape[1:] != (2,)
        or len(line) < 3
        or line.dtype.kind not in "iuf"
    ):
        raise ValueError(
            "'outline' of the side trees is a closed polygon, an array (n, 2) of the x and y "
            f"of three points or more; got an array of the type {line.dtype} and the shape "
            f"{line.shape}."
        )
    line = line.astype(np.float64)
    x0, x1, y0, y1 = box
    inside = (line[:, 0] >= x0) & (line[:, 0] <= x1) & (line[:, 1] >= y0) & (line[:, 1] <= y1)
    if not inside.all():
        row = int(np.flatnonzero(~inside)[0])
        raise ValueError(
            f"'outline' of the side trees lies in the box {box}; point {row} is "
            f"{tuple(line[row].tolist())!r}."
        )
    after = np.roll(line, -1, axis=0)
    around = float(np.hypot(line[:, 0] - after[:, 0], line[:, 1] - after[:, 1]).sum())
    if not _OUTLINE_STEP < around < _OUTLINE_STEP * _MOST_OUTLINE_POINTS:
        raise ValueError(
            "'outline' of the side trees is a closed line about a centre, longer than "
            f"{_OUTLINE_STEP} mm and shorter than {_OUTLINE_STEP * _MOST_OUTLINE_POINTS:g} "
            f"mm; this one has {around!r} mm."
        )
    return line


# ----------------------------------------------------------------------------------
# the drawn vessels, and what stands already
# ----------------------------------------------------------------------------------
def _wrapped(angle: np.ndarray) -> np.ndarray:
    """Angles as they are between -pi and pi."""
    return np.arctan2(np.sin(angle), np.cos(angle))


def _worth_leaving_at(
    before: np.ndarray, at: np.ndarray, beyond: np.ndarray, side: int, off: float
) -> np.ndarray:
    """What places (n, 2) are worth to branches of a side (1 left, -1 right) that look for a
    bend to leave from, radians: by how much the vessel turns away from the side at each,
    between the way to it from the place ``before`` and the way on to the one ``beyond``, less
    what it loses by lying ``off`` from the place of the branch, a share of the farthest that
    it may. Where one of the two ways has no length, as at the end of a vessel, it does not
    turn."""
    came, goes = at - before, beyond - at
    across = came[:, 0] * goes[:, 1] - came[:, 1] * goes[:, 0]
    turn = np.arctan2(across, (came * goes).sum(axis=1))
    return -side * turn - _OFF_ITS_PLACE * abs(off)


def _signed(size: float, least: float, most: float) -> float:
    """An angle with its sign, held between two sizes given in degrees; one of 0 counts as
    turned to the left."""
    held = min(max(abs(size), math.radians(least)), math.radians(most))
    return math.copysign(held, size if size else 1.0)


def _round(line: np.ndarray) -> tuple[np.ndarray, float]:
    """A closed polygon as points on its way round, in equal steps of at most
    ``_OUTLINE_STEP``, from its first point on; and how long that way is."""
    closed = np.vstack([line, line[:1]])
    way = np.append(0.0, np.cumsum(np.hypot(*np.diff(closed, axis=0).T)))
    around = float(way[-1])
    count = max(1, math.ceil(around / _OUTLINE_STEP))
    at = around * np.arange(count) / count
    return np.column_stack([np.interp(at, way, closed[:, k]) for k in (0, 1)]), around


class _Vessels:
    """The drawn vessels as the growth reads them, one entry per node: its place, the
    radius and the type of its vessel, the node before it towards the root and the length
    of the piece between the two.

    A *path* is a vessel that is followed from fork to fork: from a root, or from the first
    node of a side branch, always on to the widest child, of equally wide ones to that in
    the smaller cell of 1 um. ``top`` is the first node of the path of a node and ``far``
    how far along the path the node lies from there. ``tangent`` is the unit vector along
    the vessel towards its tip, in the mean of the piece before the node and the piece on
    which the vessel goes on. ``ends`` are the nodes at which a drawn vessel ends: nothing
    hangs there, or nothing nearly as wide."""

    def __init__(
        self,
        x: np.ndarray,
        y: np.ndarray,
        radius: np.ndarray,
        vtype: np.ndarray,
        a: np.ndarray,
        b: np.ndarray,
    ) -> None:
        count = len(x)
        self.xy = np.column_stack([x, y])
        self.radius, self.vtype = radius, vtype
        self.parent = np.full(count, _NONE, dtype=np.int64)
        self.parent[a] = b
        self.has_piece = self.parent >= 0
        way = self.xy - self.xy[np.where(self.has_piece, self.parent, np.arange(count))]
        self.long = np.hypot(way[:, 0], way[:, 1])

        # the child on which a path goes on: the first in the order of the lumens
        kids = np.flatnonzero(self.has_piece)
        above = self.parent[kids]
        place = np.empty(count, dtype=np.int64)
        place[np.lexsort((*tissue.cell_names(x, y), -radius))] = np.arange(count)
        first = np.full(count, count, dtype=np.int64)
        np.minimum.at(first, above, place[kids])
        goes_on = np.zeros(count, dtype=bool)
        goes_on[kids] = place[kids] == first[above]
        # the top of every path and the way from it, by doubling
        top = np.where(goes_on, self.parent, np.arange(count))
        far = np.where(goes_on, self.long, 0.0)
        while True:
            onward = top[top]
            if (onward == top).all():
                break
            far = far + far[top]
            top = onward
        self.top, self.far = top, far

        unit = way / np.maximum(self.long, 1e-9)[:, None]
        after = np.zeros((count, 2))
        on = kids[goes_on[kids] & (radius[kids] >= _AS_WIDE * radius[above])]
        np.add.at(after, self.parent[on], unit[on])
        tangent = np.where(self.has_piece[:, None], unit, 0.0) + after
        size = np.hypot(tangent[:, 0], tangent[:, 1])
        self.tangent = tangent / np.maximum(size, 1e-9)[:, None]
        widest = np.zeros(count)
        np.maximum.at(widest, above, radius[kids])
        self.ends = np.flatnonzero((widest < _AS_WIDE * radius) & self.has_piece)

    def along(self, spacing: float) -> tuple[np.ndarray, np.ndarray]:
        """Places on the axes of all pieces: the middles of equal parts of every piece,
        none longer than ``spacing``; and for each the node at which its piece ends."""
        kids = np.flatnonzero(self.has_piece)
        parts = np.maximum(1, np.ceil(self.long[kids] / spacing)).astype(int)
        node = np.repeat(kids, parts)
        first = np.repeat(np.cumsum(parts) - parts, parts)
        share = (np.arange(len(node)) - first + 0.5) / np.repeat(parts, parts)
        towards_the_root = self.xy[self.parent[node]] - self.xy[node]
        return self.xy[node] + share[:, None] * towards_the_root, node

    def paths(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """The nodes path by path, on every path from its top onward; the top of every
        path, and where its nodes begin and end in that order."""
        by = np.lexsort((self.far, self.top))
        tops, begin = np.unique(self.top[by], return_index=True)
        return by, tops, begin, np.append(begin, len(by))[1:]


class _Paths:
    """The paths of the drawn vessels, for whoever goes along them: ``name`` of every path,
    a hash of the 1 um cell of its top, of its type and of ``more``, its ``length`` (mm) and
    the node that stands at a way along it."""

    def __init__(self, vessels: _Vessels, key: np.uint64, *more: int) -> None:
        self._by, tops, self._begin, self._end = vessels.paths()
        self._xy = vessels.xy
        self._far = vessels.far[self._by]
        self.length = self._far[self._end - 1]
        cells = tissue.cell_names(vessels.xy[tops, 0], vessels.xy[tops, 1])
        self.name = tissue.hash_u64(key, STREAM_PORT, *cells, vessels.vtype[tops], *more)

    def node_at(self, path: np.ndarray, way: np.ndarray) -> np.ndarray:
        """The first node of a path that lies at least so far (mm) from its top; its last
        node where none does."""
        low, high = self._begin[path], self._end[path] - 1
        while (low < high).any():
            middle = (low + high) // 2
            before = self._far[middle] < way
            low, high = np.where(before, np.minimum(middle + 1, high), low), np.where(
                before, high, middle
            )
        return self._by[low]

    def at_a_bend(
        self, path: np.ndarray, way: np.ndarray, side: int, within: float
    ) -> np.ndarray:
        """The node of a path at which a branch of a side (1 left, -1 right) leaves whose
        place lies ``way`` mm from the top: of the places asked within ``within`` mm of that
        the one that is worth most (:func:`_worth_leaving_at`). With 0 it is that place."""
        if not within or not len(path):
            return self.node_at(path, way)

        def place(to: np.ndarray) -> np.ndarray:
            """The nodes of the paths so far from their tops, or at their ends."""
            return self._xy[self.node_at(path, np.clip(to, 0.0, self.length[path]))]

        best, most = way, np.full(len(way), -np.inf)
        for off in np.linspace(-1.0, 1.0, _PLACES_ASKED):
            to = np.clip(way + off * within, 0.0, self.length[path])
            worth = _worth_leaving_at(
                place(to - _A_BEND), place(to), place(to + _A_BEND), side, off
            )
            best, most = np.where(worth > most, to, best), np.maximum(worth, most)
        return self.node_at(path, best)


class _Raster:
    """What stands already, on two rasters over a box: by cells of 10 um how far the middle
    of each lies beyond the nearest wall of the drawn vessels of a kind (``of_kind``) and of
    either (``wall``), below 0 in a lumen, and what a branch turns away from (``near``: that
    distance, the one to the nearest tree node of the classes before and the one to the
    outline, whichever is the least), and by cells of 5 um the tree node that was laid last
    (``last``, -1 for none)."""

    def __init__(self, vessels: _Vessels, box: Box) -> None:
        x0, x1, y0, y1 = box
        self._corner = (x0, y0)
        self.fine_shape = (
            int(math.ceil((x1 - x0) / _CELL)) + 1,
            int(math.ceil((y1 - y0) / _CELL)) + 1,
        )
        self.shape = (
            int(math.ceil((x1 - x0) / _COARSE)) + 1,
            int(math.ceil((y1 - y0) / _COARSE)) + 1,
        )
        self.last = np.full(self.fine_shape, _NONE, dtype=np.int32)
        at, node = vessels.along(_ALONG_VESSELS)
        self.of_kind = {
            kind: self._beyond_the_walls(at[of], vessels.radius[node[of]])
            for kind in (ARTERY, VEIN)
            for of in [vessels.vtype[node] == kind]
        }
        self.wall = np.minimum(self.of_kind[ARTERY], self.of_kind[VEIN])
        self._outline = np.full(self.shape, _FAR, dtype=np.float32)
        self.near = self.wall.copy()

    def _cells(
        self, at: np.ndarray, side: float, shape: tuple[int, int]
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The two indices of the cells that hold places, for those that lie in a raster,
        and which those are."""
        i, j = self.cells_of(at, side)
        inside = np.flatnonzero((i >= 0) & (i < shape[0]) & (j >= 0) & (j < shape[1]))
        return i[inside], j[inside], inside

    def cells_of(self, at: np.ndarray, side: float) -> tuple[np.ndarray, np.ndarray]:
        """The two indices of the cells of a side that hold places, in the raster or not."""
        x0, y0 = self._corner
        return (
            np.floor((at[:, 0] - x0) / side).astype(np.int64),
            np.floor((at[:, 1] - y0) / side).astype(np.int64),
        )

    def middles(self) -> tuple[np.ndarray, np.ndarray]:
        """x of the middles of the columns and y of those of the rows of the 10 um cells."""
        x0, y0 = self._corner
        return (
            x0 + (np.arange(self.shape[0]) + 0.5) * _COARSE,
            y0 + (np.arange(self.shape[1]) + 0.5) * _COARSE,
        )

    def _beyond_the_walls(self, at: np.ndarray, radius: np.ndarray) -> np.ndarray:
        """By cell how far its middle lies beyond the nearest wall of vessels that are given
        by places on their axes and the radius at each, below 0 in a lumen; 9 where there is
        no vessel.

        Every place writes the distance less its radius into the cells about it, as far as
        ``_EXACT_WITHIN`` beyond its wall, and the least that is written counts. A cell
        farther out has what the nearest one of those has and the way to that."""
        columns, rows = self.shape
        beyond = np.full(columns * rows, np.inf)
        x, y = self.middles()
        i, j = self.cells_of(at, _COARSE)
        span = np.ceil((radius + _EXACT_WITHIN) / _COARSE).astype(np.int64) + 1
        for reach in np.unique(span).tolist():
            about = np.arange(-reach, reach + 1)
            di, dj = (v.ravel() for v in np.meshgrid(about, about, indexing="ij"))
            wide = np.flatnonzero(span == reach)
            for some in np.array_split(wide, len(wide) * len(di) // _CELLS_AT_ONCE + 1):
                to_i, to_j = i[some, None] + di, j[some, None] + dj
                place, cell = np.nonzero(
                    (to_i >= 0) & (to_i < columns) & (to_j >= 0) & (to_j < rows)
                )
                to_i, to_j, one = to_i[place, cell], to_j[place, cell], some[place]
                away = np.hypot(x[to_i] - at[one, 0], y[to_j] - at[one, 1])
                np.minimum.at(beyond, to_i * rows + to_j, away - radius[one])
        beyond = beyond.reshape(self.shape)
        outside = beyond > _EXACT_WITHIN
        if outside.all():
            return np.full(self.shape, _FAR, dtype=np.float32)
        away, (near_i, near_j) = ndimage.distance_transform_edt(outside, return_indices=True)
        return (away * _COARSE + beyond[near_i, near_j]).astype(np.float32)

    def keep_from(self, rim: "_Rim", less: float) -> None:
        """Let branches turn away from the outline of the centre as from a wall that lies
        ``less`` mm outside it."""
        reach = less + 0.3
        low = self.cells_of(
            np.array([rim.points.min(axis=0) - reach, rim.points.max(axis=0) + reach]),
            _COARSE,
        )
        i = np.arange(max(int(low[0][0]), 0), min(int(low[0][1]) + 1, self.shape[0]))
        j = np.arange(max(int(low[1][0]), 0), min(int(low[1][1]) + 1, self.shape[1]))
        if not len(i) or not len(j):
            return
        x, y = self.middles()
        u, v = np.meshgrid(x[i], y[j], indexing="ij")
        away = rim.tree.query(np.column_stack([u.ravel(), v.ravel()]))[0].reshape(u.shape)
        about = (slice(i[0], i[-1] + 1), slice(j[0], j[-1] + 1))
        self._outline[about] = np.maximum(away - less, 0.0)
        self.near = np.minimum(self.wall, self._outline)

    def read(self, values: np.ndarray, at: np.ndarray) -> np.ndarray:
        """Values of the 10 um cells at places, linear between the middles of the cells."""
        x0, y0 = self._corner
        u, v = (at[:, 0] - x0) / _COARSE - 0.5, (at[:, 1] - y0) / _COARSE - 0.5
        i = np.clip(np.floor(u).astype(np.int64), 0, self.shape[0] - 2)
        j = np.clip(np.floor(v).astype(np.int64), 0, self.shape[1] - 2)
        s, t = np.clip(u - i, 0.0, 1.0), np.clip(v - j, 0.0, 1.0)
        return (
            (1 - s) * (1 - t) * values[i, j]
            + s * (1 - t) * values[i + 1, j]
            + (1 - s) * t * values[i, j + 1]
            + s * t * values[i + 1, j + 1]
        )

    def lay(self, nodes: np.ndarray, at: np.ndarray) -> None:
        """Write tree nodes into their cells; a node has a higher number than every node
        before it."""
        i, j, inside = self._cells(at, _CELL, self.fine_shape)
        np.maximum.at(self.last, (i, j), nodes[inside].astype(np.int32))

    def take(self, nodes: np.ndarray, at: np.ndarray) -> None:
        """Take nodes out of their cells again, where no later one stands there."""
        i, j, inside = self._cells(at, _CELL, self.fine_shape)
        own = self.last[i, j] == nodes[inside]
        self.last[i[own], j[own]] = _NONE

    def distance_from(self, at: np.ndarray) -> np.ndarray:
        """By cell the distance to the nearest of places, from cell to cell; 9 where there is
        no place."""
        i, j, inside = self._cells(at, _COARSE, self.shape)
        if len(inside) == 0:
            return np.full(self.shape, _FAR, dtype=np.float32)
        free = np.ones(self.shape, dtype=bool)
        free[i, j] = False
        return ndimage.distance_transform_edt(free).astype(np.float32) * _COARSE

    def renew(self, at: np.ndarray) -> None:
        """Let branches turn away from the tree nodes at the places ``at`` as well."""
        self.near = np.minimum(np.minimum(self.wall, self.distance_from(at)), self._outline)


class _Rim:
    """The outline of the centre as points in equal steps on its way round, with their
    nearest-neighbour tree, their middle and their number, and how long the way round is.
    ``reach`` is the greatest distance from it that anything asks for (mm)."""

    def __init__(self, outline: np.ndarray, reach: float) -> None:
        self.outline = outline
        self.points, self.around = _round(outline)
        self.tree = cKDTree(self.points)
        self.middle = self.points.mean(axis=0)
        self.count = len(self.points)
        self._reach = reach

    def distance(self, at: np.ndarray) -> np.ndarray:
        """The distance of places from the outline (mm); 9 for one that lies farther than
        ``reach`` outside the box about it."""
        away = np.full(len(at), _FAR)
        x0, y0 = self.points.min(axis=0) - self._reach
        x1, y1 = self.points.max(axis=0) + self._reach
        near = (at[:, 0] >= x0) & (at[:, 0] <= x1) & (at[:, 1] >= y0) & (at[:, 1] <= y1)
        if near.any():
            away[near] = self.tree.query(at[near])[0]
        return away


# ----------------------------------------------------------------------------------
# the branches while they grow
# ----------------------------------------------------------------------------------
class _Columns:
    """Arrays of one length that grow together, an entry in each for every thing that is
    added."""

    def __init__(self, **kinds: tuple[Any, tuple[int, ...]]) -> None:
        self.count = 0
        self._held = {
            name: np.zeros((_ROOM, *shape), dtype=kind)
            for name, (kind, shape) in kinds.items()
        }

    def __getitem__(self, name: str) -> np.ndarray:
        """A column as far as it is filled; what is written to it stays written."""
        return self._held[name][: self.count]

    def add(self, **values: Any) -> np.ndarray:
        """Add things, one entry for each in every column; their numbers."""
        added = len(values[next(iter(self._held))])
        begin, end = self.count, self.count + added
        if end > _MOST_NODES:
            raise ValueError(
                "The numbers of the rule of the side trees lay more than "
                f"{_MOST_NODES} tree nodes in this box: branches leave too often ('every', "
                "'every_branch', 'fill_every') or keep too little from each other "
                "('clear_short', 'clear_long', 'fill_apart')."
            )
        for name, held in self._held.items():
            while end > len(held):
                held = np.concatenate([held, np.zeros_like(held)])
            held[begin:end] = values[name]
            self._held[name] = held
        self.count = end
        return np.arange(begin, end)


class _Rows:
    """Arrays of one length, one entry per branch, that are taken from and joined."""

    def taken(self, which: np.ndarray) -> Any:
        """The branches that are marked, or named by their places, in their order."""
        return type(self)(**{e.name: getattr(self, e.name)[which] for e in fields(self)})

    @classmethod
    def joined(cls, parts: list[Any]) -> Any:
        """The branches of several records one after the other."""
        return cls(
            **{
                e.name: np.concatenate([getattr(p, e.name) for p in parts])
                for e in fields(cls)
            }
        )


@dataclass
class _Waiting(_Rows):
    """Branches of the power law that are planned and wait to run: their names, the drawn
    node that their tree leaves, their generation and their planned length, whether they go
    on from the end of a drawn vessel, where they begin, the direction in which they leave
    and the one from which they never turn far, and the tree node on which they hang (-1 for
    one that leaves a drawn vessel)."""

    name: np.ndarray
    foot: np.ndarray
    generation: np.ndarray
    long: np.ndarray
    goes_on: np.ndarray
    at: np.ndarray
    heading: np.ndarray
    first: np.ndarray
    hangs_on: np.ndarray


@dataclass
class _Running(_Rows):
    """Branches of the power law while they run: what they were when they waited, with
    their number, where they began, where they are, their last node (or the one on which
    they hang), the bend of their last step, their steps so far and the way along them after
    which they fork."""

    name: np.ndarray
    foot: np.ndarray
    generation: np.ndarray
    long: np.ndarray
    goes_on: np.ndarray
    branch: np.ndarray
    began: np.ndarray
    hangs: np.ndarray
    at: np.ndarray
    heading: np.ndarray
    first: np.ndarray
    last: np.ndarray
    bend: np.ndarray
    steps: np.ndarray
    forks_after: np.ndarray


@dataclass
class _Filling(_Rows):
    """Branches of the filling, or of the covering, before they run: their names, the drawn
    node that their tree leaves, the tree node on which they hang (-1 for none), their
    planned length, where they begin, the direction in which they leave and the one from
    which they never turn far."""

    name: np.ndarray
    foot: np.ndarray
    hangs_on: np.ndarray
    long: np.ndarray
    at: np.ndarray
    heading: np.ndarray
    first: np.ndarray


@dataclass
class _Ended(_Rows):
    """Branches of a class that have run: their number, their steps, their planned length
    and whether they ended in a fork."""

    branch: np.ndarray
    steps: np.ndarray
    long: np.ndarray
    forked: np.ndarray


def _planned(rule: Rule, longest: np.ndarray, u: np.ndarray) -> np.ndarray:
    """Planned lengths (mm) of the power law, by numbers ``u`` in [0, 1): between the
    shortest length of the rule and the longest that a host allows, which is held between
    a little more than the shortest and the longest of the rule."""
    top = np.maximum(np.minimum(longest, rule.longest), 1.05 * rule.shortest)
    a = rule.power - 1.0
    if abs(a) < 1e-6:
        return rule.shortest * (top / rule.shortest) ** u
    return rule.shortest * (1.0 - u * (1.0 - (rule.shortest / top) ** a)) ** (-1.0 / a)


def _between(rule: Rule, long: np.ndarray) -> np.ndarray:
    """Where planned lengths lie between the shortest (0) and the longest (1) of the rule,
    on a scale of their logarithms."""
    share = np.log(long / rule.shortest) / math.log(rule.longest / rule.shortest)
    return np.clip(share, 0.0, 1.0)


def _most_bend(rule: Rule, long: np.ndarray) -> np.ndarray:
    """How far branches of planned lengths turn in one step at the most (radians): as far
    as on a curve of the radius that the rule gives to their length, and 1 at the most; 9
    where it holds them to no curve."""
    if rule.curve_long <= 0.0:
        return np.full(np.shape(long), _ANY_BEND)
    wider = rule.curve_long - rule.curve_short
    radius = rule.curve_short + wider * _between(rule, long)
    return rule.step / np.maximum(radius, rule.step)


def _leaving(rule: Rule, long: np.ndarray, z: np.ndarray) -> np.ndarray:
    """The angles (radians) at which branches of planned lengths leave their vessels, by
    normal numbers ``z``: from 18 to 90 degrees, the longer branches at the smaller."""
    wide = rule.leave_short - rule.leave_long
    degrees = rule.leave_short - wide * _between(rule, long) + rule.leave_sd * z
    return np.radians(np.clip(degrees, 18.0, 90.0))


def _pairs_within(
    at: np.ndarray, which: np.ndarray, name: np.ndarray, within: float
) -> tuple[np.ndarray, np.ndarray]:
    """The pairs of the branches ``which`` whose places lie within ``within`` mm of each
    other: of every pair the one of the smaller name and the one of the greater, of two of
    one name first the one that stands later."""
    none = np.zeros(0, dtype=np.int64)
    if len(which) < 2:
        return none, none
    pairs = cKDTree(at[which]).query_pairs(within, output_type="ndarray")
    one, two = which[pairs[:, 0]], which[pairs[:, 1]]
    in_order = name[one] < name[two]
    return np.where(in_order, one, two), np.where(in_order, two, one)


class _Mates:
    """The places of the branches that run at the same time, in a tree of nearest
    neighbours that is made anew after every fourth step: what was laid in the last steps
    is not in it."""

    def __init__(self) -> None:
        self._at: list[np.ndarray] = []
        self._of: list[np.ndarray] = []
        self._tree: cKDTree | None = None
        self._whose = np.zeros(0, dtype=np.int64)

    def add(self, at: np.ndarray, of: np.ndarray) -> None:
        """Add the places of a step and the branch of each."""
        self._at.append(at)
        self._of.append(of)
        if len(self._at) % 4 == 0:
            self._whose = np.concatenate(self._of)
            self._tree = cKDTree(np.concatenate(self._at))

    def nearest(
        self, at: np.ndarray, own: np.ndarray, within: float, step: float
    ) -> np.ndarray:
        """The distance of the places of branches from the nearest place of another one,
        9 where there is none within ``within`` mm.

        About a place lie the places of its own branch, a ``step`` apart: so many are asked
        that those within ``within`` are not all of them, and where all that are found are
        its own, four times as many."""
        away = np.full(len(at), _FAR)
        if self._tree is None or len(self._whose) == 0:
            return away
        asks, many = np.arange(len(at)), int(min(within / step, len(self._whose))) + 8
        while len(asks):
            far, found = self._tree.query(at[asks], k=many, distance_upper_bound=within)
            there = np.isfinite(far)
            whose = self._whose[np.minimum(found, len(self._whose) - 1)]
            other = there & (whose != own[asks, None])
            away[asks] = np.where(other, far, _FAR).min(axis=1)
            asks = asks[there.all(axis=1) & ~other.any(axis=1)]
            many *= 4
        return away


def _measured(
    parent: np.ndarray, step: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Of trees whose parents stand before their children the first node of every tree, and
    for every node the number of its tree, how far along the tree it lies from the port and
    how much tree lies beyond the piece that ends at it, that piece with it: a step a
    piece."""
    above = parent.tolist()
    beyond = [step] * len(above)
    for node in range(len(above) - 1, -1, -1):
        if above[node] >= 0:
            beyond[above[node]] += beyond[node]
    along, tree, first = [step] * len(above), [0] * len(above), []
    for node, before in enumerate(above):
        if before >= 0:
            along[node], tree[node] = along[before] + step, tree[before]
        else:
            tree[node] = len(first)
            first.append(node)
    return (
        np.array(first, dtype=np.int64),
        np.array(tree, dtype=np.int64),
        np.array(along, dtype=float),
        np.array(beyond, dtype=float),
    )


def _longest_way(parent: np.ndarray, step: float) -> np.ndarray:
    """The longest way (mm) from every node of trees on to an end of its tree, with the
    piece that ends at the node, a step a piece; a parent stands before its children."""
    above = parent.tolist()
    way = [step] * len(above)
    for node in range(len(above) - 1, -1, -1):
        before = above[node]
        if before >= 0:
            way[before] = max(way[before], way[node] + step)
    return np.array(way, dtype=float)


def _pieces_before(parent: np.ndarray) -> np.ndarray:
    """How many pieces lie between every node of trees and the first node of its tree, in
    whatever order the nodes stand."""
    number, above = np.zeros(len(parent), dtype=np.int64), parent.copy()
    while (above >= 0).any():
        on = above >= 0
        number[on] += 1
        above[on] = parent[above[on]]
    return number


def _number_on_its_branch(branch: np.ndarray) -> np.ndarray:
    """The number of every node among those of its branch, in their order."""
    by = np.argsort(branch, kind="stable")
    of = branch[by]
    begins = np.flatnonzero(np.append(True, of[1:] != of[:-1])) if len(of) else by
    long = np.diff(np.append(begins, len(of)))
    number = np.empty(len(of), dtype=np.int64)
    number[by] = np.arange(len(of)) - np.repeat(begins, long)
    return number


@dataclass
class _Hosts(_Rows):
    """Branches that send others: their names, the drawn node that their tree leaves, their
    generation, their planned length, whether they ended in a fork, where their nodes begin
    among those that are handed over with them, and their steps."""

    name: np.ndarray
    foot: np.ndarray
    generation: np.ndarray
    long: np.ndarray
    forked: np.ndarray
    begin: np.ndarray
    steps: np.ndarray


class _Growth:
    """The side trees while they grow: the drawn vessels, the numbers of the rule, what
    stands already, the tree nodes and the branches that were laid, the branches that wait
    to run and the arrivals at the centre. Its methods are the steps of :func:`grow`."""

    def __init__(
        self,
        key: np.uint64,
        vessels: _Vessels,
        allowed: Mask,
        box: Box,
        capillary: float,
        rule: Rule,
        outline: np.ndarray | None,
    ) -> None:
        self.key, self.vessels, self.rule, self.capillary = key, vessels, rule, capillary
        self._allowed, self._box = allowed, box
        self.raster = _Raster(vessels, box)
        # a branch of the power law may come nearer to the outline than the others
        self._from_outline = max(rule.rim_keep - _NEARER_TO_THE_OUTLINE, 0.0)
        self.rim = None
        if outline is not None:
            asked = (
                rule.rim_bare,
                rule.rim_keep + _COVERS_FROM,
                self._from_outline + max(rule.clear_short, rule.clear_long),
            )
            self.rim = _Rim(outline, max(asked))
            self.raster.keep_from(self.rim, self._from_outline)
        self._drawn_nodes = cKDTree(vessels.xy)
        self.nodes = _Columns(
            xy=(float, (2,)),
            before=(np.int64, ()),
            branch=(np.int64, ()),
            heading=(float, ()),
        )
        self.branches = _Columns(
            name=(np.uint64, ()),
            foot=(np.int64, ()),
            generation=(np.int64, ()),
            goes_on=(bool, ()),
            arriving=(bool, ()),
            # mm, the length of a branch of the filling and the covering; 0 for every other
            filling=(float, ()),
        )
        self._waiting: list[_Waiting] = []
        self.arrivals: list[tuple[float, float, int]] = []
        self.record: dict[str, int] = {}
        # the cells about a place in which a branch looks for others
        reach = max(rule.clear_long, rule.clear_short, rule.rim_clear)
        span = int(math.ceil((reach + 0.006) / _CELL))
        i, j = np.meshgrid(
            np.arange(-span, span + 1), np.arange(-span, span + 1), indexing="ij"
        )
        near = np.hypot(i, j) <= span + 0.5
        self._cells_about = np.column_stack([i[near], j[near]])

    # ------------------------------------------------------------------ what is near
    def may(self, at: np.ndarray) -> np.ndarray:
        """Whether a tree node may stand at places ((n, 2); bool)."""
        if len(at) == 0:
            return np.zeros(0, dtype=bool)
        x0, x1, y0, y1 = self._box
        x, y = at[:, 0], at[:, 1]
        inside = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        return inside & _checked_answer(self._allowed(x, y), (len(at),))

    def _within_reach(self, at: np.ndarray, foot: np.ndarray) -> np.ndarray:
        """Whether places lie no farther than ``farthest`` from drawn nodes."""
        return np.hypot(*(at - self.vessels.xy[foot]).T) <= self.rule.farthest

    def _from_the_outline(self, at: np.ndarray) -> np.ndarray:
        """The distance of places from the outline of the centre, 9 without a centre."""
        return np.full(len(at), _FAR) if self.rim is None else self.rim.distance(at)

    def _from_others(
        self,
        at: np.ndarray,
        own: np.ndarray,
        kind: np.ndarray,
        began: np.ndarray,
        hangs: np.ndarray,
    ) -> np.ndarray:
        """The distance of the places of branches from the nearest tree node of another
        branch, less 4 um, 9 where none is within the cells that are asked. For a branch
        that hangs on another one what stands of its own ``kind`` within 34 um of its
        beginning does not count, as its host and the others that leave it there; a vessel of
        the other kind counts from the beginning on."""
        i, j = self.raster.cells_of(at, _CELL)
        columns, rows = self.raster.fine_shape
        xy, branch = self.nodes["xy"], self.nodes["branch"]
        kind_of = self.vessels.vtype[self.branches["foot"]]
        away = np.full(len(at), _FAR)
        batch = max(1, _ASKED_AT_ONCE // len(self._cells_about))
        for begin in range(0, len(at), batch):
            some = slice(begin, begin + batch)
            ii = np.clip(i[some, None] + self._cells_about[None, :, 0], 0, columns - 1)
            jj = np.clip(j[some, None] + self._cells_about[None, :, 1], 0, rows - 1)
            held = self.raster.last[ii, jj]
            row, col = np.nonzero(held >= 0)
            node, row = held[row, col], row + begin
            of_its_beginning = hangs[row] & (kind_of[branch[node]] == kind[row])
            of_its_beginning &= np.hypot(*(xy[node] - began[row]).T) < _ABOUT_ITS_BEGINNING
            counts = (branch[node] != own[row]) & ~of_its_beginning
            node, row = node[counts], row[counts]
            np.minimum.at(away, row, np.hypot(*(xy[node] - at[row]).T) - _HALF_A_BRANCH)
        return away

    # ------------------------------------------------------------------ laying and waiting
    def _lay(
        self, at: np.ndarray, before: np.ndarray, branch: np.ndarray, heading: np.ndarray
    ) -> np.ndarray:
        """Lay tree nodes; their numbers."""
        nodes = self.nodes.add(xy=at, before=before, branch=branch, heading=heading)
        self.raster.lay(nodes, at)
        return nodes

    def _begin(self, name: np.ndarray, foot: np.ndarray, **other: Any) -> np.ndarray:
        """Begin branches: their numbers. What is not said of them they are not."""
        none = np.zeros(len(name))
        of = {"generation": none, "goes_on": none, "arriving": none, "filling": none, **other}
        return self.branches.add(name=name, foot=foot, **of)

    def _take_away(self, branch: np.ndarray) -> None:
        """Take the nodes of branches away again, on which none hangs."""
        nodes = np.flatnonzero(np.isin(self.nodes["branch"], branch))
        if len(nodes):
            self.raster.take(nodes, self.nodes["xy"][nodes])
            self.nodes["branch"][nodes] = _NONE

    def _nodes_of(self, branch: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The nodes of branches, branch by branch in ascending order and on each from its
        beginning, and where those of every one of ``branch`` begin."""
        of = self.nodes["branch"]
        nodes = np.flatnonzero(np.isin(of, branch))
        nodes = nodes[np.argsort(of[nodes], kind="stable")]
        return nodes, np.searchsorted(of[nodes], branch)

    def _wait(self, waiting: _Waiting) -> None:
        """Let branches wait until the class of their planned length runs."""
        if len(waiting.name):
            self._waiting.append(waiting)
            if sum(len(one.name) for one in self._waiting) > _MOST_NODES:
                raise ValueError(
                    "The numbers of the rule of the side trees plan more than "
                    f"{_MOST_NODES} branches in this box: branches leave too often "
                    "('every', 'every_branch') for the length of their hosts."
                )

    def _those_longer_than(self, low: float) -> _Waiting | None:
        """The branches that wait and are planned longer than ``low`` mm, which wait no
        more; None for none."""
        if not self._waiting:
            return None
        every = _Waiting.joined(self._waiting)
        now = every.long > low
        self._waiting = [every.taken(~now)] if (~now).any() else []
        return every.taken(now) if now.any() else None

    # ------------------------------------------------------------------ the power law
    def branches_of_the_vessels(self) -> None:
        """Let the drawn vessels send branches, from the top of every path onward and on
        its two sides by themselves.

        From one branch of a side to the next lie ``every`` mm times the root of the lumen
        over 20 um (held between 14 and 34 um), times a factor of its own (``uneven``, held
        between 0.25 and 3), the first a share of that from the top. About each of these
        places a branch looks for a bend to leave from (``bend_within``). Of two branches of
        the two sides that leave nearer than 0.22 of ``every`` along the path the later goes. A
        branch begins 1 um outside the wall of its vessel and is planned up to
        ``per_lumen`` lumens long."""
        d, r = self.vessels, self.rule
        paths = _Paths(d, self.key)
        found: list[np.ndarray] = []
        for side in (1, -1):
            way = np.zeros(len(paths.name))
            live, number = np.arange(len(way)), 0
            while len(live):
                lumen = 2000.0 * d.radius[paths.node_at(live, way[live])]
                draw = (STREAM_PORT, side + 2, number)
                own = np.exp(r.uneven * tissue.hash_normal(paths.name[live], *draw, _GAP))
                gap = r.every * np.sqrt(np.clip(lumen / 20.0, 0.7, 1.7))
                gap = gap * np.clip(own, 0.25, 3.0)
                if number == 0:
                    gap = gap * tissue.hash01(paths.name[live], *draw, _FIRST_GAP)
                way[live] += gap
                live = live[way[live] < paths.length[live]]
                if len(live):
                    node = paths.at_a_bend(live, way[live], side, r.bend_within)
                    same = np.ones(len(live), dtype=np.int64)
                    found.append(np.column_stack([live, node, side * same, number * same]))
                number += 1
        if not found:
            self.record["branches_of_drawn_vessels"] = 0
            return
        path, node, side, number = np.concatenate(found).T
        order = np.lexsort((d.far[node], path))
        path, node, side, number = path[order], node[order], side[order], number[order]
        faces_one = (np.diff(path) == 0) & (np.diff(side) != 0)
        faces_one &= np.diff(d.far[node]) < _FACING * r.every
        stays = np.append(True, ~faces_one)
        path, node, side, number = path[stays], node[stays], side[stays], number[stays]

        name = tissue.hash_u64(paths.name[path], STREAM_CHILD, side + 2, number)
        long = _planned(
            r, r.per_lumen * (2.0 * d.radius[node]), tissue.hash01(name, STREAM_WAY, _LENGTH)
        )
        turn = side * _leaving(r, long, tissue.hash_normal(name, STREAM_WAY, _LEAVES))
        tangent = d.tangent[node]
        heading = np.arctan2(tangent[:, 1], tangent[:, 0]) + turn
        out = d.radius[node] + _OUTSIDE_THE_WALL
        at = d.xy[node] + out[:, None] * np.column_stack([np.cos(heading), np.sin(heading)])
        there = self._has_direction(node) & self._holds(d.xy[node]) & self.may(at)
        count = int(there.sum())
        self.record["branches_of_drawn_vessels"] = count
        self._wait(
            _Waiting(
                name=name[there],
                foot=node[there],
                generation=np.ones(count, dtype=np.int64),
                long=long[there],
                goes_on=np.zeros(count, dtype=bool),
                at=at[there],
                heading=heading[there],
                first=heading[there],
                hangs_on=np.full(count, _NONE),
            )
        )

    def _has_direction(self, node: np.ndarray) -> np.ndarray:
        """Whether the vessel has a direction at drawn nodes: not where it turns back."""
        tangent = self.vessels.tangent[node]
        return np.hypot(tangent[:, 0], tangent[:, 1]) > 0.5

    def _holds(self, at: np.ndarray) -> np.ndarray:
        """Whether places lie inside the box."""
        x0, x1, y0, y1 = self._box
        return (at[:, 0] > x0) & (at[:, 0] < x1) & (at[:, 1] > y0) & (at[:, 1] < y1)

    # ------------------------------------------------------------------ the filling
    def fill(self) -> None:
        """Lay branches into the widest free places, class of length after class of length
        from ``fill_long`` down to ``fill_short``, all of one class at the same time."""
        r = self.rule
        self.record["branches_of_the_filling"] = 0
        high, number = r.fill_long, 0
        while high > 1.001 * r.fill_short:
            low = max(high * r.fill_ratio, r.fill_short)
            begun = self._ports_of_the_filling(low, high, number)
            if len(begun.name):
                least = np.full(len(begun.name), low)
                self.record["branches_of_the_filling"] += self._run_filling(
                    begun, self._from_the_kinds(), least, r.fill_apart * begun.long
                )
            high, number = low, number + 1

    def _from_the_kinds(self) -> dict[int, np.ndarray]:
        """By cell of the coarse raster the distance to the nearest wall of each kind, of a
        drawn vessel or of a tree, whose nodes have one radius here."""
        stands = self.nodes["branch"] >= 0
        xy, branch = self.nodes["xy"][stands], self.nodes["branch"][stands]
        kind = self.vessels.vtype[self.branches["foot"][branch]]
        return {
            one: np.minimum(
                self.raster.of_kind[one],
                self.raster.distance_from(xy[kind == one]) - _RADIUS_OF_A_TREE,
            )
            for one in (ARTERY, VEIN)
        }

    @staticmethod
    def _one_in_every(
        name: np.ndarray, length: np.ndarray, every: float, side: int, number: int
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Places along ways of the filling: one in every stretch of ``every`` mm, anywhere
        in it by a hash of the name of the way. The way of each, the number of its stretch
        and how far along it lies."""
        many = np.maximum(np.floor(length / every).astype(int) + 1, 1)
        of = np.repeat(np.arange(len(name)), many)
        stretch = np.arange(len(of)) - np.repeat(np.cumsum(many) - many, many)
        u = tissue.hash01(
            name[of], STREAM_PORT, side + 2, stretch, _OF_A_CLASS_PLACE + number
        )
        return of, stretch, (stretch + u) * every

    def _ports_of_the_filling(self, low: float, high: float, number: int) -> _Filling:
        """Where branches of the class of lengths from ``low`` to ``high`` mm begin: along
        both sides of the drawn vessels and of the branches of the filling that stand,
        one in every ``fill_every`` x ``high`` of a side, each at a bend near its place if
        there is one (``bend_within``). A vessel sends no branch longer
        than ``fill_per_lumen`` of its lumens, and a branch none longer than ``of_host`` of
        what it has left there, or of 0.6 of its own length where that is more."""
        r, d = self.rule, self.vessels
        every = r.fill_every * high
        # of every port: its host's place, direction and side, the node on which it hangs
        # and its drawn node, the longest branch that it may send, its name, how far from
        # the axis it lies and whether it stands
        found: list[tuple[np.ndarray, ...]] = []
        paths = _Paths(d, self.key, _OF_THE_FILLING)
        for side in (1, -1):
            path, stretch, way = self._one_in_every(
                paths.name, paths.length, every, side, number
            )
            on = way < paths.length[path]
            path, stretch, way = path[on], stretch[on], way[on]
            node = paths.at_a_bend(path, way, side, r.bend_within)
            tangent = d.tangent[node]
            found.append(
                (
                    d.xy[node],
                    np.arctan2(tangent[:, 1], tangent[:, 0]),
                    np.full(len(node), side),
                    np.full(len(node), _NONE),
                    node,
                    r.fill_per_lumen * 2.0 * d.radius[node],
                    tissue.hash_u64(
                        paths.name[path],
                        STREAM_CHILD,
                        side + 2,
                        stretch,
                        _OF_A_CLASS + number,
                    ),
                    d.radius[node] + _OUTSIDE_THE_WALL,
                    self._has_direction(node),
                )
            )
        host = np.zeros(0, dtype=np.int64)
        if r.of_host > 0.0:
            host = np.flatnonzero(self.branches["filling"] > 1.15 * low / r.of_host)
        nodes, begin = self._nodes_of(host)
        steps = np.diff(np.append(begin, len(nodes)))
        name, foot = self.branches["name"][host], self.branches["foot"][host]
        whole = self.branches["filling"][host]
        for side in (1, -1):
            of, stretch, way = self._one_in_every(name, steps * r.step, every, side, number)
            step = (way / r.step).astype(np.int64)
            on = (step >= _FIRST_STEP_WITH_A_PORT) & (step < steps[of])
            of, stretch, step = of[on], stretch[on], step[on]
            step = self._at_a_bend(nodes, begin[of], steps[of], step, side)
            node = nodes[begin[of] + step]
            left = np.maximum(whole[of] - step * r.step, 0.6 * whole[of])
            found.append(
                (
                    self.nodes["xy"][node],
                    self.nodes["heading"][node],
                    np.full(len(node), side),
                    node,
                    foot[of],
                    r.of_host * left,
                    tissue.hash_u64(
                        name[of], STREAM_CHILD, side + 2, stretch, _OF_A_CLASS + number
                    ),
                    np.zeros(len(node)),
                    np.ones(len(node), dtype=bool),
                )
            )
        xy, along, side, hangs_on, foot, most, name, out, stands = (
            np.concatenate(column) for column in zip(*found)
        )
        long = low * (high / low) ** tissue.hash01(name, STREAM_WAY, _LENGTH)
        long = np.minimum(long, np.maximum(most, low))
        degrees = r.fill_leave + r.leave_sd * tissue.hash_normal(name, STREAM_WAY, _LEAVES)
        heading = along + side * np.radians(np.clip(degrees, 24.0, 90.0))
        at = xy + out[:, None] * np.column_stack([np.cos(heading), np.sin(heading)])
        stands &= (most >= low) & self.may(at) & (self._from_the_outline(at) > r.rim_bare)
        order = np.flatnonzero(stands)
        order = order[np.argsort(name[order], kind="stable")]
        return _Filling(
            name=name[order],
            foot=foot[order],
            hangs_on=hangs_on[order],
            long=long[order],
            at=at[order],
            heading=heading[order],
            first=heading[order],
        )

    def _at_a_bend(
        self,
        nodes: np.ndarray,
        begin: np.ndarray,
        steps: np.ndarray,
        step: np.ndarray,
        side: int,
    ) -> np.ndarray:
        """The steps at which branches of a side leave branches of the filling whose places are
        at a ``step`` of these, as :meth:`_Paths.at_a_bend` has it for a drawn vessel: of the
        steps asked within ``bend_within`` of it, but for the first four of a host, the one
        that is worth most. ``nodes`` are the nodes of the hosts one after the other, and a
        host has ``steps`` of them from ``begin`` on."""
        r = self.rule
        farthest = int(round(r.bend_within / r.step))
        if not farthest or not len(step):
            return step
        over, xy = max(1, int(round(_A_BEND / r.step))), self.nodes["xy"]

        def place(to: np.ndarray) -> np.ndarray:
            """The nodes of the hosts at steps, or at their ends."""
            return xy[nodes[begin + np.clip(to, 0, steps - 1)]]

        best, most = step, np.full(len(step), -np.inf)
        for off in np.unique(np.rint(np.linspace(-farthest, farthest, _PLACES_ASKED))):
            to = np.clip(step + int(off), _FIRST_STEP_WITH_A_PORT, steps - 1)
            worth = _worth_leaving_at(
                place(to - over), place(to), place(to + over), side, off / farthest
            )
            best, most = np.where(worth > most, to, best), np.maximum(worth, most)
        return best

    def _run_filling(
        self,
        begun: _Filling,
        away: dict[int, np.ndarray],
        least: np.ndarray,
        clear: np.ndarray,
        goal: np.ndarray | None = None,
    ) -> int:
        """Let branches of the filling, or with a ``goal`` each of the covering, run at the
        same time and step by step; how many stay.

        In a step a branch bends a little more or less than before, turns towards the
        wider of the two sides before it, and back a little towards its first direction,
        or to its goal until it has come within 0.1 mm of it; all together by no more than
        the curve of its length allows. ``away`` are the distances from the vessels of
        each kind that stand. A branch keeps ``clear`` mm from them, so many times more
        from its own kind and so many less from the other (``fill_same``), and ``clear``
        from the branches that run with it, in both cases less near its own beginning. It
        ends where it cannot; of two that come too near to each other in one step the one
        of the greater name does. The share ``fill_reach`` of the branches of the filling,
        by a hash of the name, keeps nothing from the vessels of the other kind but 10 um
        from their walls, before which it ends. It turns away from them only where a place
        at which it looks to its sides lies that near to a wall, and may become 1.6 times
        as long as planned; a few of these come to a wall. A branch that stays shorter than
        ``fill_least`` of ``least`` goes again."""
        r, d = self.rule, self.vessels
        count = len(begun.name)
        branch = self._begin(
            begun.name, begun.foot, generation=np.ones(count, dtype=np.int64)
        )
        arterial = d.vtype[begun.foot] == ARTERY
        at, heading, last = begun.at.copy(), begun.heading.copy(), begun.hangs_on.copy()
        first, bend = begun.first.copy(), np.zeros(count)
        steps, live = np.zeros(count, dtype=np.int64), np.arange(count)
        arrived = np.zeros(count, dtype=bool)
        most = np.radians(r.fill_turn)
        winds = np.radians(r.wind) * r.wind_long
        bends = _most_bend(r, begun.long)
        reaches = np.zeros(count, dtype=bool)
        if r.fill_reach > 0.0 and goal is None:
            reaches = tissue.hash01(begun.name, STREAM_WAY, _REACHES) < r.fill_reach
        farthest = begun.long * np.where(reaches, _GOES_ON_BY, 1.0)
        others = _Mates()

        def room(places: np.ndarray, which: np.ndarray) -> np.ndarray:
            """The room at places for the branches ``which``, in what each keeps."""
            artery = self.raster.read(away[ARTERY], places)
            vein = self.raster.read(away[VEIN], places)
            same = np.where(arterial[which], artery, vein)
            other = np.where(arterial[which], vein, artery)
            to_the_wall = np.where(other >= _AT_THE_WALL, _FAR, -_FAR)
            from_other = np.where(reaches[which], to_the_wall, other * r.fill_same)
            return np.minimum(same / r.fill_same, from_other)

        while len(live):
            gone = steps[live] * r.step
            keeps = clear[live]
            draw = tissue.hash_normal(begun.name[live], STREAM_WAY, steps[live], _WINDS)
            bend[live] = r.wind_kept * bend[live] + winds * draw
            turned = heading[live] + bend[live]
            # into the open: what lies to the two sides ahead
            look = np.clip(0.55 * keeps, 0.03, 0.12)
            left, right = (
                np.minimum(
                    room(
                        at[live]
                        + look[:, None]
                        * np.column_stack(
                            [np.cos(turned + sign * 0.8), np.sin(turned + sign * 0.8)]
                        ),
                        live,
                    ),
                    1.4 * keeps,
                )
                for sign in (1, -1)
            )
            turned = turned + np.clip(0.30 * (left - right) / keeps, -0.16, 0.16)
            if goal is not None:
                way = goal[live] - at[live]
                arrived[live] |= np.hypot(way[:, 0], way[:, 1]) < 0.10
                on = ~arrived[live]
                aim = np.arctan2(way[:, 1], way[:, 0])
                turned = turned + np.where(
                    on,
                    0.12 * _wrapped(aim - turned),
                    0.5 * r.back * _wrapped(first[live] - turned),
                )
                first[live] = np.where(on, aim, first[live])
            else:
                turned = turned + 0.5 * r.back * _wrapped(first[live] - turned)
            if r.curve_long > 0.0:
                bent = np.clip(turned - heading[live], -bends[live], bends[live])
                turned = heading[live] + bent
            off = _wrapped(turned - first[live])
            turned = np.where(np.abs(off) > most, first[live] + np.sign(off) * most, turned)
            to = at[live] + r.step * np.column_stack([np.cos(turned), np.sin(turned)])
            # near its beginning a branch lies within what it keeps from its own vessel
            free = room(to, live) >= np.minimum(keeps, 0.38 * gone) - 0.003
            free &= self._from_the_outline(to) > r.rim_keep
            free |= gone == 0.0
            free &= self.may(to) & self._within_reach(to, begun.foot[live])
            apart = np.minimum(keeps, 0.5 * gone)
            widest = float(keeps.max())
            free &= (others.nearest(to, live, widest, r.step) >= apart) | (gone < 0.03)
            goes_on, ends = _pairs_within(to, np.flatnonzero(free), begun.name[live], widest)
            too_near = np.hypot(*(to[goes_on] - to[ends]).T) < apart[ends]
            free[ends[too_near]] = False
            go = live[free]
            last[go] = self._lay(to[free], last[go], branch[go], turned[free])
            at[go], heading[go] = to[free], turned[free]
            steps[go] += 1
            others.add(to[free], go)
            live = go[steps[go] * r.step < farthest[go]]
        short = (steps == 0) | (steps * r.step < r.fill_least * least)
        self._take_away(branch[short])
        # what is left is as long as it grew
        self.branches["filling"][branch] = np.where(short, 0.0, steps * r.step)
        return int((~short).sum())

    def cover(self) -> None:
        """Send a branch to every place that lies farther than ``fill_farthest`` from every
        vessel, in rounds, until there is none or the rounds are over.

        The place farthest from every vessel is taken first, then the farthest that lies
        more than 2.2 x ``fill_farthest`` from those taken. The branch comes from the
        nearest vessel of the kind that is the farther away, but from the other kind where
        the farther one is more than 1.2 mm away, and, in every second round, where a place
        was tried before. Where there is no drawn vessel no branch can come from one."""
        r = self.rule
        self.record["branches_of_the_covering"] = 0
        if not self.vessels.has_piece.any():
            return
        tried = np.zeros((0, 2))
        for number in range(r.fill_rounds if r.fill_farthest > 0.0 else 0):
            away = self._from_the_kinds()
            goal, i, j = self._far_places(np.minimum(away[ARTERY], away[VEIN]))
            if not len(goal):
                break
            again = np.zeros(len(goal), dtype=bool)
            if len(tried):
                again = cKDTree(tried).query(goal)[0] < 0.06
            tried = np.concatenate([tried, goal])
            artery, vein = away[ARTERY][i, j], away[VEIN][i, j]
            kind = np.where(artery >= vein, ARTERY, VEIN)
            kind = np.where(np.maximum(artery, vein) > 1.2, 3 - kind, kind)
            kind = np.where(again & (number % 2 == 1), 3 - kind, kind)
            begun, goal = self._towards(goal, kind, number)
            if len(begun.name):
                clear = np.full(len(begun.name), 0.35 * r.fill_farthest)
                self.record["branches_of_the_covering"] += self._run_filling(
                    begun, away, begun.long, clear, goal
                )

    def _far_places(self, away: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The places to be covered, the farthest first, with the two indices of the cell
        of each, by the distance of every cell from its nearest vessel. Every third cell
        of a row and of a column is asked."""
        r = self.rule
        i, j = np.nonzero(away[::3, ::3] > r.fill_farthest)
        i, j = 3 * i, 3 * j
        x, y = self.raster.middles()
        at = np.column_stack([x[i], y[j]])
        there = self.may(at) & (self._from_the_outline(at) > r.rim_keep + _COVERS_FROM)
        at, i, j = at[there], i[there], j[there]
        if not len(at):
            return at, i, j
        near = cKDTree(at)
        free = np.ones(len(at), dtype=bool)
        taken = []
        for number in np.lexsort((at[:, 1], at[:, 0], -np.round(away[i, j], 4))).tolist():
            if free[number]:
                taken.append(number)
                free[near.query_ball_point(at[number], 2.2 * r.fill_farthest)] = False
        return at[taken], i[taken], j[taken]

    def _towards(
        self, goal: np.ndarray, kind: np.ndarray, number: int
    ) -> tuple[_Filling, np.ndarray]:
        """Branches towards places, each from the nearest vessel of a kind, drawn or a
        tree, or of the other kind where this one has no vessel; and their goals in the
        order of the branches. A branch leaves its vessel at 28 to 80 degrees on the side of
        its goal."""
        r, d = self.rule, self.vessels
        laid = np.flatnonzero(self.nodes["branch"] >= 0)
        foot_of = self.branches["foot"]
        kind_of = d.vtype[foot_of[self.nodes["branch"][laid]]]
        begun: dict[str, list[Any]] = {e.name: [] for e in fields(_Filling)}
        standing = {}
        for vtype in (ARTERY, VEIN):
            drawn = np.flatnonzero((d.vtype == vtype) & d.has_piece)
            tree = laid[kind_of == vtype]
            xy = np.concatenate([d.xy[drawn], self.nodes["xy"][tree]])
            standing[vtype] = (cKDTree(xy), xy, np.concatenate([drawn, tree]), len(drawn))
        for to, vtype in zip(goal, kind.tolist()):
            vtype = vtype if len(standing[vtype][1]) else 3 - vtype
            nearest, xy, node_of, count_drawn = standing[vtype]
            far, place = nearest.query(to)
            node = int(node_of[place])
            if place < count_drawn:
                foot, hangs_on, out = node, _NONE, d.radius[node] + _OUTSIDE_THE_WALL
                along = math.atan2(d.tangent[node, 1], d.tangent[node, 0])
            else:
                foot, hangs_on, out = int(foot_of[self.nodes["branch"][node]]), node, 0.0
                along = float(self.nodes["heading"][node])
            way = math.atan2(to[1] - xy[place, 1], to[0] - xy[place, 0])
            off = _signed(float(_wrapped(np.array(way - along))), 28.0, 80.0)
            heading = along + off
            cell = tissue.cell_names(to[0:1], to[1:2], 0.01)
            name = tissue.hash_u64(self.key, STREAM_CHILD, *cell, vtype, _OF_A_ROUND + number)
            begun["name"].append(name[0])
            begun["foot"].append(foot)
            begun["hangs_on"].append(hangs_on)
            begun["long"].append(1.15 * far + 0.9 * r.fill_farthest)
            begun["at"].append(
                xy[place] + out * np.array([math.cos(heading), math.sin(heading)])
            )
            begun["heading"].append(heading)
            begun["first"].append(way)
        every = _Filling(**{name: np.array(values) for name, values in begun.items()})
        order = np.argsort(every.name, kind="stable")
        order = order[self.may(every.at[order])]
        return every.taken(order), goal[order]

    def branches_of_the_filling(self) -> None:
        """Let the branches of the filling and of the covering send branches of the power
        law, as if each were planned 0.12 mm longer than it grew."""
        self.record["arms_of_the_filling"] = 0
        host = np.flatnonzero(self.branches["filling"] > 0.0)
        if not len(host):
            return
        nodes, begin = self._nodes_of(host)
        hosts = _Hosts(
            name=self.branches["name"][host],
            foot=self.branches["foot"][host],
            generation=np.ones(len(host), dtype=np.int64),
            long=self.branches["filling"][host] + 0.12,
            forked=np.zeros(len(host), dtype=bool),
            begin=begin,
            steps=np.diff(np.append(begin, len(nodes))),
        )
        self._send(hosts, nodes, self.rule.every_branch, 0.0)
        self._part_at_their_ends(hosts, nodes)

    def _part_at_their_ends(self, hosts: _Hosts, nodes: np.ndarray) -> None:
        """Let branches of the filling part into two at their ends: two branches of the
        power law that leave the last node of each to either side, at the angles of the arms
        of a fork, and are planned 0.6 to 1.4 of ``fill_fan`` long. They wait as the others
        do. With ``fill_fan`` 0 none parts, and a branch of the last generation does not."""
        hosts = hosts.taken(hosts.generation < self.rule.generations)
        r, count = self.rule, len(hosts.name)
        if r.fill_fan <= 0.0 or not count:
            return
        last = nodes[hosts.begin + hosts.steps - 1]
        for sign in (1, -1):
            name = tissue.hash_u64(hosts.name, STREAM_CHILD, _PARTS, sign + 2)
            degrees = r.fork_deg_low + (r.fork_deg_high - r.fork_deg_low) * tissue.hash01(
                name, STREAM_WAY, _ARM_ANGLE
            )
            heading = self.nodes["heading"][last] + sign * np.radians(degrees)
            draw = tissue.hash01(name, STREAM_WAY, _ARM_LENGTH)
            self._wait(
                _Waiting(
                    name=name,
                    foot=hosts.foot,
                    generation=hosts.generation + 1,
                    long=r.fill_fan * (0.6 + 0.8 * draw),
                    goes_on=np.zeros(count, dtype=bool),
                    at=self.nodes["xy"][last],
                    heading=heading,
                    first=heading,
                    hangs_on=last,
                )
            )
        self.record["arms_of_the_filling"] = 2 * count

    # ------------------------------------------------------------------ a class of branches
    def grow(self, waiting: _Waiting) -> None:
        """Let branches of the power law run, all of one class at the same time and step
        by step, and let those that stay send branches, which wait.

        In a step a branch bends a little more or less than before, turns away from the
        nearer side and back a little towards its first direction, from which it never
        turns far; all together by no more than the curve of its length allows
        (``curve_long``, ``curve_short``). Where it may not step it tries 20 and 43
        degrees to either side, or as much less as the curve asks for; where it may not
        step there either it ends. Of two that come too near to each other in one step the
        one of the greater name ends. A branch that is long enough forks once on its way,
        and its two arms run on in the same class."""
        r = self.rule
        # no result hangs on the order in which the branches came to wait
        waiting = waiting.taken(np.argsort(waiting.name, kind="stable"))
        count = len(waiting.name)
        running = _Running(
            name=waiting.name,
            foot=waiting.foot,
            generation=waiting.generation,
            long=waiting.long,
            goes_on=waiting.goes_on,
            branch=self._begin(
                waiting.name,
                waiting.foot,
                generation=waiting.generation,
                goes_on=waiting.goes_on,
            ),
            began=waiting.at,
            hangs=waiting.hangs_on >= 0,
            at=waiting.at.copy(),
            heading=waiting.heading,
            first=waiting.first,
            last=waiting.hangs_on,
            bend=np.zeros(count),
            steps=np.zeros(count, dtype=np.int64),
            forks_after=self._forks_after(waiting.name, waiting.long, waiting.generation),
        )
        ended: list[_Ended] = []
        while len(running.name):
            gone = running.steps * r.step
            heading = self._heading(running, gone)
            to, heading, free, need = self._step(running, heading, gone)
            free &= self._within_reach(to, running.foot)
            some = np.flatnonzero(free)
            if len(some) > 1:
                goes_on, ends = _pairs_within(to, some, running.name, float(need[some].max()))
                too_near = np.hypot(*(to[goes_on] - to[ends]).T) - _HALF_A_BRANCH < need[ends]
                # the two arms of a fork, and two that begin at one place, may part
                apart = np.hypot(*(running.began[goes_on] - running.began[ends]).T) > 1e-9
                free[ends[too_near & apart & (running.steps[ends] > 0)]] = False
            running.last[free] = self._lay(
                to[free], running.last[free], running.branch[free], heading[free]
            )
            running.at[free], running.heading[free] = to[free], heading[free]
            running.steps[free] += 1
            gone = running.steps * r.step
            forked = free & (gone >= running.forks_after)
            over = ~free | forked | (gone >= running.long)
            if over.any():
                ended.append(
                    _Ended(
                        branch=running.branch[over],
                        steps=running.steps[over],
                        long=running.long[over],
                        forked=forked[over],
                    )
                )
                parts = [running.taken(~over)]
                if forked.any():
                    parts += self._arms(running.taken(forked))
                running = _Running.joined(parts)
        self._end(_Ended.joined(ended))

    def _heading(self, running: _Running, gone: np.ndarray) -> np.ndarray:
        """The headings of the next step of branches, before they step aside; the bend of
        each is kept with it. A branch turns by no more than the curve of its length allows,
        but for the turn back to the farthest from its first direction that it may have."""
        r = self.rule
        share = 1.0 - (1.0 - r.wind_long) * _between(r, running.long)
        winds = np.radians(r.wind) * share
        draw = tissue.hash_normal(running.name, STREAM_WAY, running.steps, _WINDS)
        running.bend = r.wind_kept * running.bend + winds * draw
        heading = running.heading + running.bend
        # a branch that has left its own vessel turns away from the nearer side
        off = gone > _LEFT_ITS_VESSEL
        if off.any():
            h, at = running.heading[off], running.at[off]
            left, right = (
                np.clip(
                    self.raster.read(
                        self.raster.near,
                        at
                        + 0.026
                        * np.column_stack([np.cos(h + sign * 0.75), np.sin(h + sign * 0.75)]),
                    ),
                    0.0,
                    _SEES,
                )
                for sign in (1, -1)
            )
            heading[off] += r.room * (left - right) / _SEES
        heading += r.back * _wrapped(running.first - running.heading)
        if r.curve_long > 0.0:
            bends = _most_bend(r, running.long)
            heading = running.heading + np.clip(heading - running.heading, -bends, bends)
        off = _wrapped(heading - running.first)
        most = self._most_turn(running)
        over = np.abs(off) > most
        running.bend = np.where(over, 0.0, running.bend)
        return np.where(over, running.first + np.sign(off) * most, heading)

    def _most_turn(self, running: _Running) -> np.ndarray:
        """The farthest that branches turn from their first directions, radians."""
        r = self.rule
        return np.radians(np.where(running.goes_on, r.turn_run, r.turn))

    def _step(
        self, running: _Running, heading: np.ndarray, gone: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Where branches step to with their headings, or a little aside where they may
        not: the places, the headings, whether each may step at all, and what each keeps
        from others there. The turns aside are 20 and 43 degrees where no curve holds a
        branch, and with a curve the same turns times 3.3 times the bend of its step, in
        radians, where that is below 1."""
        r = self.rule
        clear = r.clear_short + (r.clear_long - r.clear_short) * _between(r, running.long)
        # near its beginning a branch lies within what it keeps from its own vessel
        own = np.where(
            running.goes_on, 0.8 * gone - self.vessels.radius[running.foot], 0.35 * gone
        )
        need = np.minimum(clear, own - 0.003)

        def free(at: np.ndarray, which: np.ndarray) -> np.ndarray:
            """Whether branches may step to places; a first step is held to where a tree
            may stand alone."""
            room = np.minimum(
                self.raster.read(self.raster.wall, at),
                self._from_others(
                    at,
                    running.branch[which],
                    self.vessels.vtype[running.foot[which]],
                    running.began[which],
                    running.hangs[which],
                ),
            )
            room = np.minimum(room, self._from_the_outline(at) - self._from_outline)
            return ((room >= need[which]) | (gone[which] == 0.0)) & self.may(at)

        to = running.at + r.step * np.column_stack([np.cos(heading), np.sin(heading)])
        may = free(to, np.arange(len(to)))
        most = self._most_turn(running)
        bends = _most_bend(r, running.long)
        for turn in _ASIDE:
            aside = turn * np.minimum(1.0, _BENDS_ASIDE * bends)
            off = np.abs(_wrapped(heading + aside - running.first))
            shut = np.flatnonzero(~may & (off <= most + 0.35))
            if not len(shut):
                continue
            way = heading[shut] + aside[shut]
            at = running.at[shut] + r.step * np.column_stack([np.cos(way), np.sin(way)])
            fits = free(at, shut)
            found = shut[fits]
            to[found], heading[found], may[found] = at[fits], way[fits], True
            running.bend[found] = 0.0
        return to, heading, may, need

    def _forks_after(
        self, name: np.ndarray, long: np.ndarray, generation: np.ndarray
    ) -> np.ndarray:
        """The way (mm) after which branches fork, 9 for those that do not."""
        r = self.rule
        forks = (long >= r.fork_from) & (generation < r.generations)
        share = r.fork_low + (r.fork_high - r.fork_low) * tissue.hash01(
            name, STREAM_WAY, _FORKS
        )
        return np.where(forks, long * share, _FAR)

    def _arms(self, forked: _Running) -> list[_Running]:
        """The two arms of branches that fork, which run on from their ends: a stronger one
        and a weaker one, that turn off to either side."""
        r = self.rule
        count = len(forked.name)
        left = np.maximum(forked.long - forked.steps * r.step, 0.0)
        draw = tissue.hash01(forked.name, STREAM_WAY, _ARM_SIDE)
        side = np.where(draw < 0.5, 1.0, -1.0)
        arms = []
        for sign, low, high in _ARMS:
            name = tissue.hash_u64(forked.name, STREAM_CHILD, sign + 2, 0)
            share = low + (high - low) * tissue.hash01(name, STREAM_WAY, _ARM_LENGTH)
            degrees = r.fork_deg_low + (r.fork_deg_high - r.fork_deg_low) * tissue.hash01(
                name, STREAM_WAY, _ARM_ANGLE
            )
            heading = forked.heading + side * sign * np.radians(degrees)
            long = np.maximum(share * np.maximum(left, 0.35 * forked.long), _LEAST_ARM)
            generation = forked.generation + 1
            arms.append(
                _Running(
                    name=name,
                    foot=forked.foot,
                    generation=generation,
                    long=long,
                    goes_on=np.zeros(count, dtype=bool),
                    branch=self._begin(name, forked.foot, generation=generation),
                    began=forked.at,
                    hangs=np.ones(count, dtype=bool),
                    at=forked.at,
                    heading=heading,
                    first=heading,
                    last=forked.last,
                    bend=np.zeros(count),
                    steps=np.zeros(count, dtype=np.int64),
                    forks_after=self._forks_after(name, long, generation),
                )
            )
        return arms

    def _end(self, ended: _Ended) -> None:
        """What becomes of the branches of a class that have run: one that stayed too short
        and carries no fork goes again, 16 um for the end of a drawn vessel and 40 um or 0.22
        of its planned length for every other; those that stay send branches."""
        r, of = self.rule, self.branches
        least = np.where(
            of["goes_on"][ended.branch], 0.016, np.maximum(0.040, 0.22 * ended.long)
        )
        short = (ended.steps * r.step < least) & ~ended.forked
        self._take_away(ended.branch[short])
        ended = ended.taken(~short)
        if not len(ended.branch):
            return
        nodes, begin = self._nodes_of(ended.branch)
        self._send(
            _Hosts(
                name=of["name"][ended.branch],
                foot=of["foot"][ended.branch],
                generation=of["generation"][ended.branch],
                long=ended.long,
                forked=ended.forked,
                begin=begin,
                steps=ended.steps,
            ),
            nodes,
            r.every_branch,
            0.012,
        )

    def _send(self, hosts: _Hosts, nodes: np.ndarray, every: float, bare: float) -> None:
        """Let branches that stand send branches of the power law, which wait.

        The first leaves 0.5 to 1.6 x ``every`` mm from the beginning of its host and each
        other ``every`` times a factor of its own (``uneven``, held between 0.3 and 3.5) from
        the one before, none in the last ``bare`` mm. The next branch leaves on the other
        side in 72 of 100 cases. The longest that a branch may be planned is ``of_host`` of
        what its host has left, of a host that forked with half of what it left to its arms,
        or of 0.4 of the planned length of the host where that is more; one that could be no
        longer than ``shortest`` does not leave. A host of the last generation sends none."""
        hosts = hosts.taken(hosts.generation < self.rule.generations)
        r, name = self.rule, hosts.name
        total = hosts.steps * r.step
        left = np.maximum(hosts.long - total, 0.0)
        way = every * (0.5 + 1.1 * tissue.hash01(name, STREAM_CHILD, _FIRST_CHILD, 0))
        draw = tissue.hash01(name, STREAM_CHILD, _FIRST_CHILD, 1)
        side = np.where(draw < 0.5, 1.0, -1.0)
        live, number = np.arange(len(name)), 0
        while True:
            live = live[way[live] < total[live] - bare]
            if not len(live):
                return
            step = np.minimum((way[live] / r.step).astype(np.int64), hosts.steps[live] - 1)
            node = nodes[hosts.begin[live] + step]
            ends = np.where(
                hosts.forked[live], total[live] + 0.5 * left[live], hosts.long[live]
            )
            most = r.of_host * np.maximum(ends - way[live], 0.4 * hosts.long[live])
            own = tissue.hash_u64(name[live], STREAM_CHILD, _CHILD, number)
            long = _planned(r, most, tissue.hash01(own, STREAM_WAY, _LENGTH))
            turn = side[live] * _leaving(
                r, long, tissue.hash_normal(own, STREAM_WAY, _LEAVES)
            )
            leaves = most > r.shortest
            heading = self.nodes["heading"][node[leaves]] + turn[leaves]
            self._wait(
                _Waiting(
                    name=own[leaves],
                    foot=hosts.foot[live][leaves],
                    generation=hosts.generation[live][leaves] + 1,
                    long=long[leaves],
                    goes_on=np.zeros(len(heading), dtype=bool),
                    at=self.nodes["xy"][node[leaves]],
                    heading=heading,
                    first=heading,
                    hangs_on=node[leaves],
                )
            )
            changes = tissue.hash01(own, STREAM_WAY, _CHANGES_SIDE) < 0.72
            side[live] = np.where(changes, -side[live], side[live])
            gap = np.exp(r.uneven * tissue.hash_normal(own, STREAM_WAY, _NEXT))
            way[live] += every * np.clip(gap, 0.3, 3.5)
            number += 1

    # ------------------------------------------------------------------ the centre
    def to_the_centre(self) -> np.ndarray:
        """Let vessels go on to the outline of the centre: the ends of drawn vessels that
        lie near it, and then, up to 18 times, a branch to the longest stretch of the
        outline to which nothing comes. The ends that went on."""
        if self.rim is None:
            return np.zeros(0, dtype=np.int64)
        went = self._ends_to_the_outline()
        self._branches_to_bare_stretches()
        return went

    def _ends_to_the_outline(self) -> np.ndarray:
        """Let the ends of drawn vessels that lie nearer to the outline than ``rim_ends`` go
        on to it, the nearest first: each to the place that lies before it, or to one a
        little to either side, where no arrival is nearer than ``rim_apart``."""
        d, r, rim = self.vessels, self.rule, self.rim
        went: list[int] = []
        far = rim.tree.query(d.xy[d.ends])[0]
        for place in np.argsort(far, kind="stable").tolist():
            end, away = int(d.ends[place]), far[place]
            if away >= r.rim_ends:
                break
            tangent = d.tangent[end]
            before = int(rim.tree.query(d.xy[end] + 0.6 * away * tangent)[1])
            heading = math.atan2(tangent[1], tangent[0])
            for aside in (0.0, 1.15, -1.15):
                points = int(round(aside * r.rim_apart / rim.around * rim.count))
                goal = rim.points[(before + points) % rim.count]
                taken = any(
                    math.hypot(x - goal[0], y - goal[1]) < r.rim_apart
                    for x, y, _ in self.arrivals
                )
                if not taken and self._arrives(d.xy[end], heading, goal, end, True):
                    went.append(end)
                    break
        return np.array(went, dtype=np.int64)

    def _branches_to_bare_stretches(self) -> None:
        """Send branches to the stretches of the outline to which nothing comes, the longest
        first, until none is longer than ``rim_gap``.

        What comes to the outline are the arrivals and the drawn vessels that touch it. A
        branch aims at a place about the middle of its stretch. It leaves a drawn vessel or a
        vessel on its way to the centre that lies outside of that place and 0.1 to 1.3 mm
        from it (``rim_from_low``, ``rim_from_high``), the nearest one, where a vessel of the
        kind that comes to either side of the stretch counts as farther away and so does one
        whose way there is a sharp turn. Where the branch does not come through, another
        vessel is tried, four in all."""
        d, r, rim = self.vessels, self.rule, self.rim
        near = np.flatnonzero(np.hypot(*(d.xy - rim.middle).T) < _ABOUT_THE_CENTRE)
        away, point = rim.tree.query(d.xy[near])
        touches = away - d.radius[near] < 0.022
        places = [int(rim.tree.query((x, y))[1]) for x, y, _ in self.arrivals]
        places += point[touches].tolist()
        kinds = [kind for _, _, kind in self.arrivals] + d.vtype[near[touches]].tolist()
        along = np.arctan2(d.tangent[near, 1], d.tangent[near, 0])
        for number in range(18):
            if not places:
                return
            order = np.argsort(places, kind="stable")
            here = np.array(places)[order]
            gap = np.diff(np.append(here, here[0] + rim.count))
            longest = int(np.argmax(gap))
            if gap[longest] * rim.around / rim.count < r.rim_gap:
                return
            u = float(tissue.hash01(self.key, STREAM_WAY, number, 0, _PLACE_ON_THE_RIM))
            middle = here[longest] + gap[longest] * (0.5 + r.rim_aside * (u - 0.5))
            place = int(middle) % rim.count
            goal = rim.points[place]
            beside = [kinds[order[longest]], kinds[order[(longest + 1) % len(order)]]]
            out = (goal - rim.middle) / np.hypot(*(goal - rim.middle))

            tree = np.flatnonzero(self.branches["arriving"][self.nodes["branch"]])
            tree = tree[rim.tree.query(self.nodes["xy"][tree])[0] > r.rim_bare]
            xy = np.concatenate([d.xy[near], self.nodes["xy"][tree]])
            foot = np.concatenate([near, self.branches["foot"][self.nodes["branch"][tree]]])
            heading = np.concatenate([along, self.nodes["heading"][tree]])
            way = goal - xy
            long = np.hypot(way[:, 0], way[:, 1])
            off = _wrapped(np.arctan2(way[:, 1], way[:, 0]) - heading)
            can = (long >= r.rim_from_low) & (long <= r.rim_from_high)
            can &= (-(way @ out) >= 0.35 * long) & (np.abs(off) < np.radians(100.0))
            of_a_kind = sum((d.vtype[foot] == kind).astype(np.int64) for kind in beside)
            cost = long + 0.16 * of_a_kind + 0.10 * np.maximum(np.abs(off) - 0.6, 0.0)
            arrived, kind = False, 0
            for _ in range(4):
                if not can.any():
                    break
                best = int(np.argmin(np.where(can, cost, 99.0)))
                leaves, kind = int(foot[best]), int(d.vtype[foot[best]])
                hangs_on = _NONE if best < len(near) else int(tree[best - len(near)])
                turned = float(heading[best]) + _signed(float(off[best]), 24.0, 80.0)
                begin = 0.0 if hangs_on >= 0 else d.radius[leaves] + _OUTSIDE_THE_WALL
                at = xy[best] + begin * np.array([math.cos(turned), math.sin(turned)])
                arrived = self._arrives(at, turned, goal, leaves, False, hangs_on)
                if arrived:
                    break
                # elsewhere then
                can &= np.hypot(*(xy - xy[best]).T) > 0.08
            if arrived:
                place = int(rim.tree.query(self.arrivals[-1][:2])[1])
            places.append(place)
            kinds.append(kind)

    def _arrives(
        self,
        at: np.ndarray,
        heading: float,
        goal: np.ndarray,
        foot: int,
        goes_on: bool,
        hangs_on: int = _NONE,
    ) -> bool:
        """Let one vessel run from a place to a goal on the outline, step by step, and lay it
        if it arrives: comes nearer to the outline than 7.5 um. Whether it does.

        In a step it bends a little, takes back a share of the angle to its goal
        (``rim_pull``, more the nearer the goal is), and never points farther beside it
        than ``rim_turn``, or than it did when it began. Farther than 0.05 mm from the
        outline it turns in no tighter a curve than one of half ``curve_long``. Where it
        would come nearer to another vessel than ``rim_clear`` it turns aside, by up to 54
        degrees or as much less as the curve asks for; where that does not help it does
        not arrive. It is named by the 1 um cell of its beginning, so two that leave one
        node for two goals have one name and wind alike."""
        d, r, rim = self.vessels, self.rule, self.rim
        cell = tissue.cell_names(at[0:1], at[1:2])
        name = tissue.hash_u64(self.key, STREAM_CHILD, *cell, d.vtype[foot], _ARRIVES)
        number = np.array([self.branches.count])
        began, far = at.copy(), float(np.hypot(*(goal - at)))
        most_steps = int((1.7 * far + 0.06) / r.step)
        winds = tissue.hash_normal(
            np.repeat(name, most_steps + 1), STREAM_WAY, np.arange(most_steps + 1), _WINDS
        )
        first_off = math.atan2(goal[1] - at[1], goal[0] - at[0]) - heading
        first_off = abs(float(_wrapped(np.array(first_off))))
        about_the_foot = 0.03 + d.radius[foot] + 0.02
        widest = float(d.radius.max())

        def room(place: np.ndarray) -> float:
            """How far a place lies from others, as far as ``rim_clear``: from the walls of
            the drawn vessels at their nodes, those about the foot left out, and from tree
            nodes."""
            near = np.array(self._drawn_nodes.query_ball_point(place, r.rim_clear + widest))
            near = near.astype(np.int64)
            near = near[np.hypot(*(d.xy[near] - d.xy[foot]).T) >= about_the_foot]
            walls = np.hypot(*(d.xy[near] - place).T) - d.radius[near]
            others = self._from_others(
                place[None], number, d.vtype[[foot]], began[None], np.array([hangs_on >= 0])
            )
            return float(min(walls.min(initial=_FAR), others[0]))

        laid: list[np.ndarray] = []
        headings: list[float] = []
        bend, gone, arrived = 0.0, 0.0, False
        for step in range(most_steps):
            to_the_rim, point = rim.tree.query(at)
            if to_the_rim < 0.0075:
                arrived = True
                break
            to_the_goal = float(np.hypot(*(goal - at)))
            aim = goal if to_the_goal > 0.05 else rim.points[point]
            to_it = math.atan2(aim[1] - at[1], aim[0] - at[0])
            off = float(_wrapped(np.array(to_it - heading)))
            bend = r.wind_kept * bend + math.radians(0.45 * r.wind) * float(winds[step])
            pull = r.rim_pull * min(1.0, 0.30 / max(to_the_goal, 0.05))
            bends = _ANY_BEND
            if r.curve_long > 0.0 and to_the_rim > _FREE_TO_BEND:
                bends = r.step / (_CURVE_TO_THE_CENTRE * r.curve_long)
            heading += min(max(bend + min(max(pull * off, -0.3), 0.3), -bends), bends)
            # how far it may point beside its goal: as far as it began, less from step to step
            most = max(math.radians(r.rim_turn), first_off - 2.0 * gone)
            keeps = min(r.rim_clear, 0.35 * gone + 0.004)
            turned = None
            for turn in _ASIDE_TO_THE_CENTRE:
                way = heading + turn * min(1.0, _BENDS_ASIDE * bends)
                if abs(float(_wrapped(np.array(way - to_it)))) > most:
                    continue
                to = at + r.step * np.array([math.cos(way), math.sin(way)])
                if room(to) >= keeps and self.may(to[None])[0]:
                    turned = way
                    break
            if turned is None or float(np.hypot(*(at - d.xy[foot]))) > r.farthest - r.step:
                break
            at, heading = to, turned
            gone += r.step
            laid.append(at)
            headings.append(heading)
        if not arrived:
            return False
        self.arrivals.append((float(at[0]), float(at[1]), int(d.vtype[foot])))
        if laid:
            one = np.array([1])
            branch = self._begin(
                name, np.array([foot]), generation=one, goes_on=goes_on, arriving=True
            )
            count, first = len(laid), self.nodes.count
            before = np.concatenate([[hangs_on], np.arange(first, first + count - 1)])
            xy = np.array(laid)
            nodes = self._lay(xy, before, np.repeat(branch, count), np.array(headings))
            # it sends branches as far as it lies outside the bare strip before the outline
            outside = rim.tree.query(xy)[0] > r.rim_bare
            sends = int(np.argmin(np.append(outside, False)))
            if sends > 3:
                self._send(
                    _Hosts(
                        name=name,
                        foot=np.array([foot]),
                        generation=one,
                        long=np.array([sends * r.step]),
                        forked=np.array([False]),
                        begin=np.array([0]),
                        steps=np.array([sends]),
                    ),
                    nodes,
                    1.25 * r.every_branch,
                    0.03,
                )
        return True

    def ends_go_on(self, went: np.ndarray) -> None:
        """Let the ends of drawn vessels go on, but for those that went to the centre.

        An end of 20 um goes on over ``run_low`` to ``run_high`` mm, a wider one farther and a
        thinner one less far (by the lumen over 20 um, held between 0.7 and 1.4). One within
        ``aim_from`` of the middle of the centre whose way there is no turn of more than 100
        degrees turns towards it by up to ``aim_deg`` and goes on over ``aim_low`` to
        ``aim_high`` of its way to 0.1 mm before the outline, where that is farther."""
        d, r = self.vessels, self.rule
        ends = np.setdiff1d(d.ends, went)
        ends = ends[self._has_direction(ends) & self.may(d.xy[ends])]
        count = len(ends)
        self.record["ends_that_go_on"] = count
        if not count:
            return
        cells = tissue.cell_names(d.xy[ends, 0], d.xy[ends, 1])
        name = tissue.hash_u64(self.key, STREAM_CHILD, *cells, d.vtype[ends], _GOES_ON)
        u = tissue.hash01(name, STREAM_WAY, _LENGTH)
        wide = 2000.0 * d.radius[ends] / 20.0
        long = (r.run_low + (r.run_high - r.run_low) * u) * np.clip(wide, 0.7, 1.4)
        tangent = d.tangent[ends]
        heading = np.arctan2(tangent[:, 1], tangent[:, 0])
        first = heading.copy()
        if self.rim is not None:
            to = self.rim.middle - d.xy[ends]
            off = _wrapped(np.arctan2(to[:, 1], to[:, 0]) - heading)
            aims = np.hypot(to[:, 0], to[:, 1]) < r.aim_from
            aims &= np.abs(off) < np.radians(100.0)
            turn = np.sign(off) * np.minimum(np.abs(off), np.radians(r.aim_deg))
            first = np.where(aims, heading + turn, first)
            way = np.maximum(self.rim.tree.query(d.xy[ends])[0] - 0.10, 0.0)
            share = r.aim_low + (r.aim_high - r.aim_low) * u
            there = share * way * np.minimum(np.clip(wide, 0.5, 1.4), 1.0)
            there = np.minimum(there, r.aim_most)
            long = np.where(aims, np.maximum(long, there), long)
        self.grow(
            _Waiting(
                name=name,
                foot=ends,
                generation=np.zeros(count, dtype=np.int64),
                long=long,
                goes_on=np.ones(count, dtype=bool),
                at=d.xy[ends],
                heading=heading,
                first=first,
                hangs_on=np.full(count, _NONE),
            )
        )

    # ------------------------------------------------------------------ the classes
    def branches_of_the_power_law(self) -> None:
        """Let the branches that wait run, class after class of planned length, the longest
        first; the last class takes all that still wait. A branch turns away from those of
        the classes before its own."""
        r = self.rule
        low = r.longest
        while low > 0.999 * r.shortest:
            low = low * _CLASS_RATIO
            waiting = self._those_longer_than(low if low >= r.shortest else 0.0)
            if waiting is not None:
                self.raster.renew(self.nodes["xy"][self.nodes["branch"] >= 0])
                self.grow(waiting)

    # ------------------------------------------------------------------ the forest
    def forest(self, node_of_the_call: np.ndarray) -> Forest:
        """The forest as it stands: the nodes that were not taken away again, drawn
        between their neighbours, with the lumen of every piece and the rim.
        ``node_of_the_call`` gives for every drawn node its number in the arrays that were
        handed over."""
        d, r = self.vessels, self.rule
        kept = np.flatnonzero(self.nodes["branch"] >= 0)
        number = np.full(self.nodes.count, _NONE, dtype=np.int64)
        number[kept] = np.arange(len(kept))
        before = self.nodes["before"][kept]
        parent = np.where(before >= 0, number[np.maximum(before, 0)], _NONE)
        if (parent[before >= 0] < 0).any():
            raise RuntimeError(
                "A branch of the side trees hangs on one that was taken away again."
            )
        branch = self.nodes["branch"][kept]
        foot, goes_on, arriving = (
            self.branches[name][branch] for name in ("foot", "goes_on", "arriving")
        )
        xy = self._evened(self.nodes["xy"][kept], parent, branch)
        first, tree, along, beyond = _measured(parent, r.step)
        lumen, radius = self._lumens(
            xy, parent, first, foot, goes_on, arriving, along, beyond
        )
        thinned = np.empty(len(radius))
        thinned[node_of_the_call] = radius
        port = foot[first]
        self.record.update(
            arrivals=len(self.arrivals),
            branches=int(len(np.unique(branch))),
            trees=len(first),
            tree_nodes=len(kept),
            drawn_nodes_thinner=int((radius < d.radius).sum()),
        )
        return Forest(
            x=xy[:, 0].copy(),
            y=xy[:, 1].copy(),
            parent=parent,
            vtype=d.vtype[foot],
            name=tissue.hash_u64(
                self.branches["name"][branch], STREAM_NODE, _number_on_its_branch(branch)
            ),
            generation=self.branches["generation"][branch],
            tree=tree,
            along=along,
            beyond=beyond,
            lumen=lumen,
            arriving=arriving,
            port_x=d.xy[port, 0],
            port_y=d.xy[port, 1],
            port_vtype=d.vtype[port],
            port_tip=goes_on[first],
            port_node=node_of_the_call[port],
            rim=self._rim_of_the_forest(),
            tips=np.array(self.arrivals, dtype=float).reshape(-1, 3),
            thinned=thinned,
            record=dict(self.record),
        )

    def _evened(self, xy: np.ndarray, parent: np.ndarray, branch: np.ndarray) -> np.ndarray:
        """The nodes drawn towards the middle of the two beside them on their branch, half
        of the way in every pass, all at the same time: ``even_long`` passes for the filling,
        for the ends that go on and for the vessels on their way to the centre, ``even`` for
        every other branch. The first node of a tree and the last node of a branch, where
        another one can hang on it, stay, and so does a node whose new place is none where a
        tree may stand."""
        r = self.rule
        after = np.full(len(xy), _NONE, dtype=np.int64)
        kids = np.flatnonzero(parent >= 0)
        same = kids[branch[parent[kids]] == branch[kids]]
        after[parent[same]] = same
        inner = np.flatnonzero((parent >= 0) & (after >= 0))
        of = branch[inner]
        long = (self.branches["filling"][of] > 0.0) | self.branches["goes_on"][of]
        long |= self.branches["arriving"][of]
        drawn = xy.copy()
        for number in range(max(r.even, r.even_long)):
            some = inner[(long & (number < r.even_long)) | (~long & (number < r.even))]
            middle = 0.5 * (drawn[parent[some]] + drawn[after[some]])
            drawn[some] = 0.5 * (drawn[some] + middle)
        back = ~self.may(drawn)
        drawn[back] = xy[back]
        return drawn

    def _lumens(
        self,
        xy: np.ndarray,
        parent: np.ndarray,
        first: np.ndarray,
        foot: np.ndarray,
        goes_on: np.ndarray,
        arriving: np.ndarray,
        along: np.ndarray,
        beyond: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        """The lumen (mm, a diameter) of the piece that ends at every tree node, and the
        radius of every drawn node with the ends of the drawn vessels thinned
        (:meth:`_thinned`). ``first`` are the first nodes of the trees.

        By the law a lumen is ``end_lumen`` capillary lumens up to ``beyond`` mm of tree
        beyond the piece, rises from there with that length to the power 1 / ``law`` and is
        no wider than ``widest`` capillary lumens, nor wider than ``rim_lumen`` capillary
        lumens and ``rim_slope`` more for every mm from the outline. A vessel on its way to
        the centre is at least as wide as ``rim_lumen`` where it arrives, as
        ``rim_lumen_out`` from ``rim_over`` mm before that, and linear between. The end of a
        drawn vessel that goes on has the lumen of that vessel where it begins, if that is
        the wider, and goes over to the law over ``ease`` mm; but it is held by the outline
        as every other, and is no wider than ``end_lumen`` and ``thin`` more for every mm of
        the longest way from the piece to an end of its tree. Every other branch has at most
        ``of_wall`` of the lumen of the drawn vessel that its tree leaves, as that is
        thinned. No piece is wider than the one before it, the first none wider than the
        vessel at the port; and none is thinner than ``end_lumen``, also where that vessel
        is."""
        r, capillary = self.rule, self.capillary
        thinnest = capillary * r.end_lumen
        more = np.maximum(beyond / r.beyond, 1.0)
        lumen = thinnest * more ** (1.0 / r.law)
        lumen = np.minimum(lumen, capillary * r.widest)
        most = np.full(len(lumen), np.inf)
        if self.rim is not None and r.rim_slope > 0.0:
            most = capillary * r.rim_lumen + r.rim_slope * self.rim.tree.query(xy)[0]
        lumen = np.minimum(lumen, most)
        radius = self.vessels.radius
        wall = 2.0 * radius[foot]
        if self.rim is not None and arriving.any():
            away = self.rim.tree.query(xy[arriving])[0]
            least = np.interp(away, (0.0, r.rim_over), (r.rim_lumen, r.rim_lumen_out))
            lumen[arriving] = np.maximum(lumen[arriving], capillary * least)
        share = np.clip(1.0 - along / r.ease, 0.0, 1.0)
        of_an_end = np.minimum(lumen + share * np.maximum(wall - lumen, 0.0), most)
        if r.thin > 0.0:
            way = _longest_way(parent, r.step)
            of_an_end = np.minimum(of_an_end, thinnest + r.thin * way)
            begins = np.where(goes_on | arriving, np.minimum(of_an_end, wall), 0.0)
            radius = self._thinned(foot[first], begins[first])
            wall = 2.0 * radius[foot]
        lumen = np.where(goes_on, of_an_end, np.minimum(lumen, r.of_wall * wall))
        held, at_the_port = lumen.tolist(), wall.tolist()
        for node, before in enumerate(parent.tolist()):
            # a parent stands before its children
            widest = held[before] if before >= 0 else at_the_port[node]
            if held[node] > widest:
                held[node] = widest
        return np.maximum(np.array(held), thinnest), radius

    def _thinned(self, foot: np.ndarray, lumen: np.ndarray) -> np.ndarray:
        """The radii of the drawn nodes with every vessel thinned towards its ends: at an
        end it has the lumen of what goes on from there, or ``end_lumen`` capillary lumens
        where nothing does, and from there up no more than ``thin`` wider for every mm; at a
        fork the wider way counts, and nowhere is it wider than it was handed over.

        ``foot`` are the ports of the trees and ``lumen`` the lumens (mm) with which those
        begin that go on from an end of a drawn vessel or to the centre, 0 for every other. A
        vessel is as wide as it was where it lies on the border of the box or outside it:
        there it was cut off and does not end."""
        d, r = self.vessels, self.rule
        most = np.full(len(d.xy), self.capillary * r.end_lumen)
        np.maximum.at(most, foot, lumen)
        most[~self._holds(d.xy)] = np.inf
        held, above, wider = most.tolist(), d.parent.tolist(), (r.thin * d.long).tolist()
        for node in np.argsort(-_pieces_before(d.parent), kind="stable").tolist():
            before = above[node]
            if before >= 0 and held[node] + wider[node] > held[before]:
                held[before] = held[node] + wider[node]
        return np.minimum(d.radius, 0.5 * np.array(held))

    def _rim_of_the_forest(self) -> np.ndarray | None:
        """The line from arrival to arrival about the centre, 240 points of a closed polygon
        in equal steps of direction about the middle of the outline; the outline itself
        where fewer than three vessels arrive, None without one.

        The drawn vessels that touch the outline count as arrivals. Between two of them that
        lie less than 171 degrees apart the line runs between the outline, moved so that it
        goes through the two, and their chord, at a share of the way that is drawn for every
        stretch about ``rim_taut``. The chord counts as no farther inside the outline than
        ``rim_deepest``. The line strays by a noise of ``rim_wavy`` mm that vanishes at the
        arrivals. Between two that lie farther apart it is the outline."""
        if self.rim is None:
            return None
        d, r, outline = self.vessels, self.rule, self.rim.outline
        near = np.flatnonzero(np.hypot(*(d.xy - self.rim.middle).T) < _ABOUT_THE_CENTRE)
        away, point = self.rim.tree.query(d.xy[near])
        ends, last = [np.array(one[:2]) for one in self.arrivals], -math.inf
        for place in np.sort(point[away - d.radius[near] < 0.012]).tolist():
            if place - last > 40:
                ends.append(self.rim.points[place])
                last = place
        if len(ends) < 3:
            return outline.copy()
        middle = self.rim.middle
        turn = np.arange(0.0, 2 * math.pi, math.pi / 120)

        def radius_of(line: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            """The directions of points about the middle, ascending from 0 to 2 pi, and the
            points in that order."""
            to = line - middle
            way = np.arctan2(to[:, 1], to[:, 0]) % (2 * math.pi)
            return way[np.argsort(way)], to[np.argsort(way)]

        way, to = radius_of(outline)
        whole = np.interp(turn, way, np.hypot(to[:, 0], to[:, 1]), period=2 * math.pi)
        where, at = radius_of(np.array(ends))

        def outline_at(direction: float) -> float:
            """The radius of the outline in a direction, of its 240 points."""
            return float(
                np.interp(direction % (2 * math.pi), turn, whole, period=2 * math.pi)
            )

        waves = tissue.waves(self.key, STREAM_WAY, (0.09, 0.24), component=1)
        rim = whole.copy()
        for number in range(len(at)):
            following = (number + 1) % len(at)
            one, two = at[number], at[following]
            wide = (where[following] - where[number]) % (2 * math.pi)
            if not 0.0 < wide < 0.95 * math.pi:
                continue
            on = (turn - where[number]) % (2 * math.pi) < wide
            u = np.column_stack([np.cos(turn[on]), np.sin(turn[on])])
            way = two - one
            chord = (one[0] * way[1] - one[1] * way[0]) / (
                u[:, 0] * way[1] - u[:, 1] * way[0]
            )
            draw = float(tissue.hash01(self.key, STREAM_WAY, number, _TAUT))
            taut = np.clip(r.rim_taut + 0.9 * (draw - 0.5), 0.0, 1.0)
            share = (turn[on] - where[number]) % (2 * math.pi) / wide
            loose = (
                whole[on]
                + (1.0 - share) * (np.hypot(*one) - outline_at(where[number]))
                + share * (np.hypot(*two) - outline_at(where[following]))
            )
            line = np.maximum(chord, whole[on] - r.rim_deepest)
            stray = tissue.noise(middle + loose[:, None] * u, waves)
            fades = np.minimum(1.0, 4.0 * np.minimum(share, 1.0 - share))
            rim[on] = loose + taut * (line - loose) + r.rim_wavy * stray * fades
        return middle + rim[:, None] * np.column_stack([np.cos(turn), np.sin(turn)])


def grow(
    key: np.uint64,
    x: np.ndarray,
    y: np.ndarray,
    radius: np.ndarray,
    vtype: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    allowed: Mask,
    box: Box,
    capillary_lumen: float,
    rule: Rule | None = None,
    outline: np.ndarray | None = None,
) -> Forest:
    """The side trees of drawn vessels.

    ``key`` is the key of the eye (one ``np.uint64``, ``tissue.seed_key(seed)``). ``x``,
    ``y``, ``radius`` and ``vtype`` have one entry per node of the drawn vessels (mm; 1
    artery, 2 vein); ``a`` and ``b`` are the two nodes of every piece, ``a`` the end away
    from the root and ``b`` the end towards it. ``allowed(x, y)`` says of places whether a
    tree node may stand there, with one truth value for every place, and ``box`` (x0, x1,
    y0, y1) holds every such place: no tree leaves it. ``capillary_lumen`` is the lumen of a
    capillary of the eye (mm, a diameter) and ``rule`` the numbers of the rule (``Rule()``
    without it). ``outline`` is the closed line about a centre without vessels, the points
    (n, 2) of a polygon in the box; without it there is no centre. A centre is looked at
    within 2 mm of its middle.

    The same vessels that are handed over in another order give the same forest.

    What holds of a forest: every tree node lies in the box where ``allowed`` says that it
    may stand, no farther than ``farthest`` of the rule from the drawn node that its tree
    leaves; a parent stands before its children; no piece is wider than the one before it;
    and no tree begins wider than its port is with the radii of ``Forest.thinned``, but for
    one whose port is thinner than a branch at its end.
    What a branch keeps from walls and from other branches is read off two rasters
    and is kept to the size of their cells, 10 and 5 um; near its own beginning it keeps
    less, and its first step is held to nothing but to where a tree may stand.

    The box is a part of what is asked. Its rasters begin at its corner, and a drawn vessel
    outside it is not on them. The same tissue gives the same forest, but for last digits, in
    a box that reaches farther on every side by whole multiples of 30 um (of the cells of 10
    um the covering asks every third), where no tree comes within a tenth of a millimetre of
    the border of the smaller one. In another box whole branches can differ.

    The drawn vessels have to be whole wherever a tree may stand: a vessel that is cut off
    there reads as the end of a vessel. And they have to come in short pieces, as those of
    an eye do (at most 12 um): a branch leaves a vessel at one of its nodes, and a vessel
    on its way to the centre reads the walls at the nodes. No piece is refused for its
    length; whoever calls holds it.

    Refused with a ``ValueError`` that names the entry and, for an array, the first row
    that has it: a key that is no ``np.uint64``; a mask that is no function, and one that
    does not answer with one truth value for every place that it is asked (an array of
    booleans, or of 0 and 1, of the shape of the places), at every asking; arrays of the
    drawn vessels that are no numbers along one axis or of other lengths than they must
    have, a place that is not finite or lies farther than 1e6 mm from zero, a radius that
    is not finite or not above 0, a vessel type that is neither 1 nor 2, a piece that names
    a node which is not there or joins two nodes of two types, two drawn nodes of one kind
    at one place, a node that is the ``a`` of two pieces, pieces that run in a ring; a box
    that is not four finite numbers with x0 <= x1 and y0 <= y1, that lies farther than 1e6
    mm from zero or that is larger than the rasters may be (2^25 cells of 5 um); a
    capillary lumen that is no finite number above 0 or above 1 mm; numbers of the rule
    that are no ``Rule`` (a ``Rule`` refuses by itself, when it is made, a number with which
    no forest can be grown); and an outline that is no polygon in the box. While the trees
    grow, numbers of the rule are refused that lay more than 2^22 tree nodes in the box.
    """
    r = _DOOR.taken(rule, Rule)
    if not isinstance(key, np.uint64):
        raise ValueError(
            "'key' of the side trees is the key of an eye, one numpy.uint64 as "
            f"tissue.seed_key gives it; got {type(key).__name__}."
        )
    if not callable(allowed):
        raise ValueError(
            "'allowed' of the side trees is a function of places x and y that says where "
            f"a tree may stand; got {type(allowed).__name__}."
        )
    x, y, radius, vtype, a, b = _checked_vessels(x, y, radius, vtype, a, b)
    box = _box_of_the_tissue(box)
    capillary = as_float(capillary_lumen)
    if not 0.0 < capillary <= _WIDEST_CAPILLARY:
        raise ValueError(
            "'capillary_lumen' of the side trees is one finite number above 0 and at most "
            f"{_WIDEST_CAPILLARY:g}, mm; got {capillary_lumen!r}."
        )
    line = _checked_outline(outline, box)
    # the nodes in the order of their places, so that no rule can read the order of rows
    order = np.lexsort((vtype, y, x))
    place = np.empty(len(order), dtype=np.int64)
    place[order] = np.arange(len(order))
    with np.errstate(all="ignore"):
        vessels = _Vessels(
            x[order], y[order], radius[order], vtype[order], place[a], place[b]
        )
        growth = _Growth(key, vessels, allowed, box, capillary, r, line)
        went = growth.to_the_centre()
        growth.ends_go_on(went)
        growth.fill()
        growth.cover()
        growth.branches_of_the_filling()
        growth.branches_of_the_vessels()
        growth.branches_of_the_power_law()
        return growth.forest(order)


# ----------------------------------------------------------------------------------
# what is asked of a forest
# ----------------------------------------------------------------------------------
def _bits(values: np.ndarray) -> np.ndarray:
    """64-bit numbers as the whole numbers of their bits."""
    return np.ascontiguousarray(values, dtype=np.float64).view(np.uint64)


def _getter(
    forest: Forest | Mapping[str, np.ndarray], read: tuple[str, ...]
) -> Callable[[str], np.ndarray]:
    """How the arrays of a forest are read: of the record, or of a mapping of arrays as a
    saved forest is. What is neither is refused by name, and so is a mapping that lacks
    one of the entries that are read."""

    def of_record(entry: str) -> np.ndarray:
        return getattr(forest, entry)

    def of_mapping(entry: str) -> np.ndarray:
        return np.asarray(forest[entry])

    if isinstance(forest, Forest):
        return of_record
    if not isinstance(forest, Mapping):
        raise ValueError(
            "'forest' of the side trees is a side_trees.Forest or a mapping of its arrays, "
            f"as a saved forest is; got {type(forest).__name__}."
        )
    for entry in read:
        if entry not in forest:
            raise ValueError(
                f"'forest' of the side trees has an entry {entry!r}, which is read here; "
                "the mapping that was given lacks it."
            )
    return of_mapping


def _ports_among(
    get: Callable[[str], np.ndarray],
    drawn_x: np.ndarray,
    drawn_y: np.ndarray,
    drawn_vtype: np.ndarray,
) -> np.ndarray:
    """For every tree the number of its port among the drawn nodes that are given, found
    by its place as 64-bit numbers and its vessel type; -1 where it is not among them.
    Drawn arrays that are not of one length along one axis are refused by name."""
    shapes = [np.asarray(column).shape for column in (drawn_x, drawn_y, drawn_vtype)]
    if len(shapes[0]) != 1 or shapes[1] != shapes[0] or shapes[2] != shapes[0]:
        raise ValueError(
            "'drawn_x', 'drawn_y' and 'drawn_vtype' of the side trees have one entry per "
            f"drawn node along one axis; got the shapes {shapes[0]}, {shapes[1]} and "
            f"{shapes[2]}."
        )
    place: dict[tuple[int, int, int], int] = {}
    given = zip(
        _bits(drawn_x).tolist(), _bits(drawn_y).tolist(), np.asarray(drawn_vtype).tolist()
    )
    for number, entry in enumerate(given):
        # of several nodes at one place the first
        place.setdefault(entry, number)
    ports = zip(
        _bits(get("port_x")).tolist(),
        _bits(get("port_y")).tolist(),
        get("port_vtype").tolist(),
    )
    return np.array([place.get(entry, -1) for entry in ports], dtype=np.int64)


_PER_NODE = ("x", "y", "vtype", "name", "generation", "tree", "along", "beyond", "lumen")
_OF_A_CUT = _PER_NODE + ("parent", "port_x", "port_y", "port_vtype")


def cut_by_node(
    forest: Forest | Mapping[str, np.ndarray],
    drawn_x: np.ndarray,
    drawn_y: np.ndarray,
    drawn_vtype: np.ndarray,
    box: Box,
) -> dict[str, np.ndarray]:
    """Of a forest, every tree node that lies in a box (its border included), whatever
    box its port lies in: the trees of a box as the drawn vessels of a box are the drawn
    vessels of the eye in it.

    Returns the tree nodes that are kept, in the order of the forest, with what the forest
    has of each (``x``, ``y``, ``vtype``, ``name``, ``generation``, ``tree``, ``along``,
    ``beyond``, ``lumen``), ``parent`` numbered among them (-1 for the first node of a tree
    and where the parent is not kept), ``first`` (whether the node is the first node of its
    tree), ``port`` (the number of the drawn node that its tree leaves among the
    drawn nodes given, found by its place as 64-bit numbers and its vessel type; -1 where
    it is not among them) and ``of_forest`` (the number of the node in the forest). A
    node whose parent is not kept and that is no first node begins a part of a tree that
    stands without its foot.

    Refused with a ``ValueError`` that names the entry: what is neither a ``Forest`` nor
    a mapping of its arrays, a mapping that lacks an entry that is read here, a box that
    is not four finite numbers with x0 <= x1 and y0 <= y1, and drawn arrays that are not
    of one length along one axis. Taken as given: that the arrays are those of one
    forest, and that the drawn arrays hold places and vessel types."""
    get = _getter(forest, _OF_A_CUT)
    x0, x1, y0, y1 = _checked_box(box)
    ports = _ports_among(get, drawn_x, drawn_y, drawn_vtype)
    x, y, parent = get("x"), get("y"), get("parent")
    keep = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    renumbered = np.cumsum(keep) - 1
    above = np.maximum(parent, 0)
    parent_kept = (parent >= 0) & keep[above]
    found = {entry: get(entry)[keep] for entry in _PER_NODE}
    found["parent"] = np.where(parent_kept, renumbered[above], -1)[keep]
    found["first"] = (parent < 0)[keep]
    found["port"] = ports[found["tree"]]
    found["of_forest"] = np.flatnonzero(keep)
    return found
