"""Side trees of drawn vessels (``retina/side_trees.py``), on vessels that are drawn here.

The module is given drawn vessels as plain arrays, the key of an eye, a mask, a box, the
lumen of a capillary and, where the tissue has a centre without vessels, the outline of
that centre; it returns a forest. The tests hand it two kinds of tissue.

*Vessels that stand alone.* One or two straight vessels in a wide free place, or one in waves,
and numbers of the rule with which every tree is one branch, or one branch with its arms or
with its children. What such a branch does follows from hashes and from a few lines of arithmetic,
which stand here a second time (``way_in_the_open``, ``way_to_the_centre``): where it leaves
its vessel, how long it is planned, at which angle it leaves, how it winds, forks and is
evened, node by node.

*The made-up tissue* (``VESSELS``): a centre with seven vessels about it, a disc in which
nothing may stand, wide and thin ends near the centre and far from it. On its forest is
counted what holds of every forest: where nodes stand, the order of the rows, the lumens,
how near branches come to walls and to each other, how far any place is from a vessel, who
arrives at the centre and what the line between the arrivals is.

The numbers of the rule stand here a second time (``THE_NUMBERS_OF_THE_TESTS``) and are not
the defaults of the module: a few of them are others, so that every rule acts on tissue as
small as this one, and a branch looks for a bend to leave from only where a test asks for it
(``bend_within``). A default that is set anew therefore moves no test of this file.

The growth takes sines, exponentials, logarithms and powers, whose last digits differ
between numerical libraries. The forest of the made-up tissue is held by its digest where
they are computed as where the digest was taken (``how_numbers_are_computed_here``), and by
its counts within tolerances everywhere else.

The forests of this file are grown while numpy raises wherever it would warn, as it does in
a simulation and in a run of all tests.
"""

import ast
import dataclasses
import hashlib
import itertools
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Iterator

import numpy as np
import pytest
from scipy.spatial import cKDTree

import vivarium_eye_vessels
from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import side_trees, tissue
from vivarium_eye_vessels.retina.tissue import Box

ARTERY, VEIN = retina.ARTERY, retina.VEIN
Drawn = dict[str, np.ndarray]
Vessel = tuple[int, float, tuple[tuple[float, float], ...]]

# The eye of the tests and the lumen of its capillaries, mm.
KEY = tissue.seed_key(2026)
LUMEN = 0.0055
# The box of the made-up tissue (x0, x1, y0, y1 in mm), the middle of its centre and a disc
# in which no tree may stand: the x and the y of its middle and its radius.
BOX: Box = (-1.2, 1.8, -1.0, 1.3)
CENTRE = (0.35, 0.25)
BARRED = (0.95, -0.02, 0.11)
# The vessels of the made-up tissue: the vessel type, the radius of the lumen in mm and the
# corners of the course from the end of the vessel to its root, or to the corner of an
# earlier vessel of its type at which it joins that vessel. Three of them end near the
# centre. The arterial trunk ends where only a thin twig hangs on it. The long venous
# branch crosses the arterial trunk, and the roots lie beyond the box.
VESSELS: tuple[Vessel, ...] = (
    (ARTERY, 0.016, ((-0.45, 0.72), (0.35, 0.85), (1.2, 0.70), (2.1, 0.50))),
    (ARTERY, 0.005, ((-0.70, 0.45), (-0.45, 0.72))),
    (ARTERY, 0.007, ((0.28, 0.62), (0.35, 0.85))),
    (ARTERY, 0.006, ((0.95, 0.32), (1.2, 0.70))),
    (ARTERY, 0.008, ((1.35, 0.10), (2.1, 0.12))),
    (
        VEIN,
        0.020,
        ((-0.95, -0.55), (-0.50, -0.55), (0.45, -0.55), (1.25, -0.35), (2.1, -0.20)),
    ),
    (VEIN, 0.008, ((0.45, -0.15), (0.45, -0.55))),
    (VEIN, 0.009, ((-0.25, 1.05), (-0.42, 0.10), (-0.50, -0.55))),
)
# No drawn piece is longer, mm: the drawn vessels of a field come in such pieces.
PIECE = 0.012

# The numbers of the rule with which the forests of this file are grown, all of them: a
# number that is renamed, or goes, is one here as well. They lie near those of a field, but
# that a vessel goes on to the centre from less far (``rim_ends``) and turns towards it from
# less far (``aim_from``), that no tree reaches as far (``farthest``), that a wide tree is
# thinner (``widest``), also farther from the centre (``rim_slope``), and that the last
# generation is the second (``generations``): with the numbers of a field these six would not
# act, or hardly, on tissue of this size. And no branch looks for a bend (``bend_within`` 0): so
# the forest that is held here is, to the bit, the one that it was before one did.
THE_NUMBERS_OF_THE_TESTS: dict[str, int | float] = dict(
    step=0.008,
    every=0.189,
    every_branch=0.173,
    uneven=0.415,
    shortest=0.06,
    longest=0.213,
    power=2.19,
    per_lumen=35.1,
    of_host=0.624,
    leave_long=38.8,
    leave_short=67.1,
    leave_sd=9.0,
    bend_within=0.0,
    wind=10.0,
    wind_long=0.66,
    wind_kept=0.72,
    back=0.07,
    room=0.0605,
    turn_run=55.0,
    turn=75.0,
    curve_long=0.16,
    curve_short=0.05,
    even=12,
    even_long=24,
    fork_from=0.138,
    fork_low=0.45,
    fork_high=0.80,
    fork_deg_low=14.0,
    fork_deg_high=34.0,
    generations=2,
    farthest=0.8,
    fill_long=1.61,
    fill_short=0.366,
    fill_ratio=0.72,
    fill_apart=0.181,
    fill_same=1.39,
    fill_every=0.293,
    fill_least=0.60,
    fill_per_lumen=61.2,
    fill_farthest=0.195,
    fill_rounds=6,
    fill_turn=85.0,
    fill_leave=42.8,
    fill_reach=0.6,
    fill_fan=0.16,
    clear_short=0.0195,
    clear_long=0.0315,
    run_low=0.253,
    run_high=0.497,
    aim_from=1.3,
    aim_deg=40.0,
    aim_low=0.55,
    aim_high=0.95,
    aim_most=1.2,
    end_lumen=1.08,
    beyond=0.0366,
    law=2.8,
    widest=3.0,
    of_wall=0.80,
    ease=0.42,
    thin=0.0379,
    rim_ends=0.7,
    rim_apart=0.222,
    rim_gap=0.265,
    rim_from_low=0.10,
    rim_from_high=1.3,
    rim_lumen=1.17,
    rim_lumen_out=1.61,
    rim_over=0.35,
    rim_slope=0.02,
    rim_pull=0.10,
    rim_turn=65.0,
    rim_clear=0.022,
    rim_bare=0.16,
    rim_keep=0.10,
    rim_aside=0.60,
    rim_deepest=0.045,
    rim_taut=0.308,
    rim_wavy=0.00903,
)
WHOLE_NUMBERS = ("even", "even_long", "generations", "fill_rounds")
# Without the filling, the covering and branches of branches every tree is one branch.
ONE_BRANCH_A_TREE = dict(fill_long=0.0, fill_farthest=0.0, generations=0)
# And with a distance from branch to branch that no vessel is long enough for, no branch
# leaves the side of a vessel: its ends alone go on.
ENDS_ALONE = dict(ONE_BRANCH_A_TREE, every=1e6)

# The uses of the hashes, stated a second time: the streams, and under the name of a branch
# in the stream of its way the draws of its planned length, of the angle at which it leaves,
# of its winding, of its fork, of the length and the angle of an arm, of the side of the
# stronger arm, and of the side of the next branch of its host and the way to it; and whether
# a branch of the filling may come up to a wall.
THE_STREAMS_OF_THE_TREES = dict(
    side_tree_port=52050, side_tree_way=52051, side_tree_child=52052, side_tree_node=52053
)
PORT, WAY, CHILD, NODE = THE_STREAMS_OF_THE_TREES.values()
LENGTH, LEAVES, WINDS, FORKS, ARM_LENGTH, ARM_ANGLE, ARM_SIDE, SIDE, NEXT = range(1, 10)
REACHES = 31
# What names a branch apart from others of its host or of its place.
FIRST_CHILD, NEXT_CHILD, ARRIVES, GOES_ON, PARTS = 9, 10, 12, 13, 14

PER_NODE = (
    *("x", "y", "parent", "vtype", "name", "generation", "tree", "along", "beyond"),
    *("lumen", "arriving"),
)
PER_TREE = ("port_x", "port_y", "port_vtype", "port_tip")


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


##############################################
# Tissue made for the tests                  #
##############################################


def numbers(**changed: int | float) -> side_trees.Rule:
    """The numbers of the tests as a rule, with those of ``changed`` in their place."""
    return side_trees.Rule(**{**THE_NUMBERS_OF_THE_TESTS, **changed})


def drawn_by_hand(vessels: tuple[Vessel, ...] = VESSELS, piece: float = PIECE) -> Drawn:
    """Vessels as the module takes them, drawn by hand: every course is cut into straight
    pieces of at most ``piece`` mm, ``a`` is the end of a piece away from the root and
    ``b`` the end towards it. A vessel whose last corner is a corner of an earlier
    vessel of its type joins that vessel there. The place of a node is one quotient, one
    product and one sum of 64-bit numbers, so it is the same on every machine."""
    x: list[float] = []
    y: list[float] = []
    radius: list[float] = []
    vtype: list[int] = []
    a: list[int] = []
    b: list[int] = []
    corner: dict[tuple[int, float, float], int] = {}

    def node(kind: int, half: float, at: tuple[float, float]) -> int:
        x.append(at[0])
        y.append(at[1])
        radius.append(half)
        vtype.append(kind)
        return len(x) - 1

    for kind, half, corners in vessels:
        before = -1
        for first, second in zip(corners[:-1], corners[1:]):
            way = (second[0] - first[0], second[1] - first[1])
            count = int(math.ceil(math.sqrt(way[0] ** 2 + way[1] ** 2) / piece))
            for step in range(count):
                share = step / count
                here = node(
                    kind, half, (first[0] + way[0] * share, first[1] + way[1] * share)
                )
                if step == 0:
                    corner[kind, first[0], first[1]] = here
                if before >= 0:
                    a.append(before)
                    b.append(here)
                before = here
        # the last corner: the root of the vessel, or the node that it joins
        last = (kind, *corners[-1])
        if last not in corner:
            corner[last] = node(kind, half, corners[-1])
        a.append(before)
        b.append(corner[last])
    return {
        "x": np.array(x),
        "y": np.array(y),
        "radius": np.array(radius),
        "vtype": np.array(vtype, dtype=np.int64),
        "a": np.array(a, dtype=np.int64),
        "b": np.array(b, dtype=np.int64),
    }


def alone(radius: float, kind: int = ARTERY) -> Drawn:
    """One straight vessel of 4.9 mm that lies along no axis, in pieces of 10 um: node 0 is
    its end and the last node its root."""
    return drawn_by_hand(((kind, radius, ((0.1, 0.2), (4.9, 1.3))),), piece=0.01)


def in_waves(radius: float, kind: int = ARTERY) -> Drawn:
    """One vessel of the same way that swings to either side of it by 0.09 mm, a wave in every
    0.8 mm, so that it bends to the left and to the right in turn, in pieces of at most 10 um.
    Its corners are rounded, so that they are the same on every machine. Node 0 is its end and
    the last node its root."""
    share = np.arange(601) / 600.0
    swing = 0.09 * np.sin(2.0 * np.pi * share * math.hypot(4.8, 1.1) / 0.8)
    along, across = np.array([4.8, 1.1]), np.array([-1.1, 4.8]) / math.hypot(4.8, 1.1)
    course = np.array([0.1, 0.2]) + share[:, None] * along + swing[:, None] * across
    corners = tuple((x, y) for x, y in np.round(course, 5).tolist())
    return drawn_by_hand(((kind, radius, corners),), piece=0.01)


# A box in which the vessel that stands alone has a wide free place about it.
ABOUT_THE_ONE: Box = (-1.5, 5.5, -1.2, 2.8)


def radius_of_the_centre(turn: np.ndarray) -> np.ndarray:
    """How far the outline of the centre of the made-up tissue lies from its middle, mm."""
    return 0.26 + 0.02 * np.cos(3.0 * turn)


def the_outline() -> np.ndarray:
    """The outline of the centre of the made-up tissue: a closed polygon of 480 points, whose
    coordinates are rounded so that they are the same on every machine."""
    turn = np.arange(480) * (2 * math.pi / 480)
    radius = radius_of_the_centre(turn)
    return np.round(
        np.column_stack(
            [CENTRE[0] + radius * np.cos(turn), CENTRE[1] + radius * np.sin(turn)]
        ),
        6,
    )


def round_the_line(line: np.ndarray) -> np.ndarray:
    """The points of an outline from which the module measures: from its first point on its
    way round in equal steps, as few as lie no more than 4 um apart. How far a place lies
    from the outline is how far it lies from the nearest of these."""
    closed = np.vstack([line, line[:1]])
    way = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(closed, axis=0).T))])
    count = math.ceil(way[-1] / 0.004)
    at = way[-1] * np.arange(count) / count
    return np.column_stack([np.interp(at, way, closed[:, axis]) for axis in (0, 1)])


def outside_the_centre(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """Where a tree of the made-up tissue may stand: outside the outline of its centre and
    outside the disc in which nothing may stand."""
    dx, dy = px - CENTRE[0], py - CENTRE[1]
    outside = np.hypot(dx, dy) >= radius_of_the_centre(np.arctan2(dy, dx))
    return outside & (np.hypot(px - BARRED[0], py - BARRED[1]) > BARRED[2])


def everywhere(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.ones(len(px), dtype=bool)


def nowhere(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.zeros(len(px), dtype=bool)


def grown(drawn: Drawn, **given: Any) -> side_trees.Forest:
    """The forest of drawn vessels: under the key, the box, the lumen and the numbers of the
    tests unless others are given, anywhere in the box and without a centre."""
    asked = dict(key=KEY, allowed=everywhere, box=BOX, capillary_lumen=LUMEN, rule=numbers())
    return side_trees.grow(**drawn, **{**asked, **given})


def forest_of_the_tests(**given: Any) -> side_trees.Forest:
    """The forest of the made-up tissue, about its centre and outside what is barred."""
    asked = dict(allowed=outside_the_centre, outline=the_outline())
    return grown(drawn_by_hand(), **{**asked, **given})


@pytest.fixture(scope="module")
def drawn() -> Drawn:
    """The vessels of the made-up tissue."""
    return drawn_by_hand()


@pytest.fixture(scope="module")
def forest() -> side_trees.Forest:
    """The forest of the made-up tissue, grown once for the tests of this file."""
    with np.errstate(all="raise"):
        return forest_of_the_tests()


##############################################
# The way of a branch, a second time         #
##############################################


def wrapped(angle: float) -> float:
    """An angle as it is between -pi and pi."""
    return math.remainder(angle, 2.0 * math.pi)


def one(value: Any) -> float:
    """A hash that is one number, as a number of Python."""
    return float(np.asarray(value))


def planned(rule: side_trees.Rule, most: float, u: float) -> float:
    """The planned length of a branch by the power law: between the shortest length of the
    rule and the longest that a host allows, a length L is passed by the share of all in
    which L to the power 1 - ``power`` falls from the one to the other. With the power 1 the
    logarithms of the lengths are even between the two."""
    top = max(min(most, rule.longest), 1.05 * rule.shortest)
    if rule.power == 1.0:
        return math.exp((1.0 - u) * math.log(rule.shortest) + u * math.log(top))
    at_least, at_most = (long ** (1.0 - rule.power) for long in (rule.shortest, top))
    return (at_least - u * (at_least - at_most)) ** (1.0 / (1.0 - rule.power))


def between(rule: side_trees.Rule, long: float) -> float:
    """Where a planned length lies between the shortest (0) and the longest (1)."""
    share = math.log(long / rule.shortest) / math.log(rule.longest / rule.shortest)
    return min(max(share, 0.0), 1.0)


def angle_at_which_it_leaves(rule: side_trees.Rule, long: float, name: np.uint64) -> float:
    """The angle (radians) at which a branch of a planned length leaves its vessel: from
    that of a shortest to that of a longest, spread by a normal number, 18 to 90 degrees."""
    share = between(rule, long)
    degrees = (1.0 - share) * rule.leave_short + share * rule.leave_long
    degrees += rule.leave_sd * one(tissue.hash_normal(name, WAY, LEAVES))
    return math.radians(min(max(degrees, 18.0), 90.0))


def farthest_turn_of_a_step(rule: side_trees.Rule, long: float) -> float:
    """How far a branch of a planned length turns in one step at the most (radians): a step
    over the radius of its tightest curve, which lies between ``curve_short`` for a shortest
    and ``curve_long`` for a longest branch, and no more than 1. With a ``curve_long`` of 0
    nothing holds it."""
    if rule.curve_long == 0.0:
        return math.inf
    share = between(rule, long)
    radius = (1.0 - share) * rule.curve_short + share * rule.curve_long
    return 1.0 if radius <= rule.step else rule.step / radius


@dataclasses.dataclass(frozen=True)
class Way:
    """The way of a branch as it is laid: the places (n, 2) of its nodes, the headings with
    which it came to them, how many of its steps were held to the tightest curve that it may
    take, and how many to the farthest that it may point from its first direction."""

    places: np.ndarray
    headings: list[float]
    in_the_curve: int
    turned_back: int


def way_in_the_open(
    rule: side_trees.Rule,
    name: np.uint64,
    long: float,
    at: tuple[float, float],
    heading: float,
    first: float | None = None,
    goes_on: bool = False,
    until: float | None = None,
) -> Way:
    """The way of a branch of the power law that has nothing near it. It steps on until it is
    as long as planned, or until it has come ``until`` mm far, where it forks.

    In a step it bends a little more or less than before, and back a little towards its
    first direction, together by no more than the curve of its length allows. From its first
    direction it never points farther than ``turn``, or than ``turn_run`` if it is the end of
    a drawn vessel that goes on. That it turns away from what is near is left out: such a
    branch is grown with ``room`` 0."""
    first = heading if first is None else first
    spread = math.radians(rule.wind) * (1.0 - (1.0 - rule.wind_long) * between(rule, long))
    most = math.radians(rule.turn_run if goes_on else rule.turn)
    of_a_step = farthest_turn_of_a_step(rule, long)
    places: list[tuple[float, float]] = []
    headings: list[float] = []
    bend, in_the_curve, turned_back = 0.0, 0, 0
    while len(places) * rule.step < (long if until is None else until):
        draw = one(tissue.hash_normal(name, WAY, len(places), WINDS))
        bend = rule.wind_kept * bend + spread * draw
        turn = bend + rule.back * wrapped(first - heading)
        in_the_curve += abs(turn) > of_a_step
        heading = heading + min(max(turn, -of_a_step), of_a_step)
        off = wrapped(heading - first)
        if abs(off) > most:
            heading, bend = first + math.copysign(most, off), 0.0
            turned_back += 1
        at = (
            at[0] + rule.step * math.cos(heading),
            at[1] + rule.step * math.sin(heading),
        )
        places.append(at)
        headings.append(heading)
    return Way(np.array(places), headings, in_the_curve, turned_back)


def evened(places: np.ndarray, passes: int) -> np.ndarray:
    """The nodes of a line drawn towards the middle of the two beside them, half of the way
    in every pass and all at the same time; its two ends stay."""
    line = places.copy()
    for _ in range(passes):
        line[1:-1] = 0.5 * line[1:-1] + 0.25 * (line[:-2] + line[2:])
    return line


def nodes_of(forest: side_trees.Forest, branch: np.uint64) -> np.ndarray:
    """The rows of the nodes of a branch by its name, from its beginning: a node is named by
    its branch and by its number on it. None for a branch that the forest does not have."""
    names = tissue.hash_u64(branch, NODE, np.arange(len(forest.x)))
    row = {name: number for number, name in enumerate(forest.name.tolist())}
    found = []
    for name in names.tolist():
        if name not in row:
            break
        found.append(row[name])
    return np.array(found, dtype=np.int64)


def begins(forest: side_trees.Forest) -> tuple[np.ndarray, np.ndarray]:
    """Where the piece that ends at every node of a forest begins: at the port of its
    tree for a first node, at its parent for every other."""
    first, above = forest.parent < 0, np.maximum(forest.parent, 0)
    return (
        np.where(first, forest.port_x[forest.tree], forest.x[above]),
        np.where(first, forest.port_y[forest.tree], forest.y[above]),
    )


##############################################
# Vessels that stand alone                   #
##############################################


def test_the_numbers_of_the_tests_are_all_numbers_of_the_rule() -> None:
    """The record has the 79 numbers that are stated here, in their order, four of them
    whole numbers, and the defaults of a rule are of the same kinds. The four streams of the
    trees have the numbers under which the forests of this file were grown."""
    names = [entry.name for entry in dataclasses.fields(side_trees.Rule)]
    assert names == list(THE_NUMBERS_OF_THE_TESTS) and len(names) == 79
    assert dataclasses.asdict(numbers()) == THE_NUMBERS_OF_THE_TESTS
    for rule in (numbers(), side_trees.Rule()):
        for name, value in dataclasses.asdict(rule).items():
            assert type(value) is (int if name in WHOLE_NUMBERS else float), name
    streams = (
        side_trees.STREAM_PORT,
        side_trees.STREAM_WAY,
        side_trees.STREAM_CHILD,
        side_trees.STREAM_NODE,
    )
    assert streams == (PORT, WAY, CHILD, NODE)
    for name, number in THE_STREAMS_OF_THE_TREES.items():
        assert tissue.STREAMS[name] == number, name


def test_the_made_up_vessels_are_what_their_table_says(drawn: Drawn) -> None:
    """The vessels that are drawn by hand: eight vessels in pieces of no more than 12 um,
    each node but the three roots the end away from the root of one piece, seven nodes on
    which nothing hangs, and four at which two vessels hang or one more."""
    n = len(drawn["x"])
    as_a = np.bincount(drawn["a"], minlength=n)
    as_b = np.bincount(drawn["b"], minlength=n)
    assert (n, len(drawn["a"])) == (802, 799)
    assert np.bincount(as_a).tolist() == [3, 799]
    assert np.bincount(as_b).tolist() == [7, 791, 4]
    long = np.hypot(
        drawn["x"][drawn["a"]] - drawn["x"][drawn["b"]],
        drawn["y"][drawn["a"]] - drawn["y"][drawn["b"]],
    )
    assert 0.011 < long.min() and long.max() <= PIECE * (1 + 1e-12)
    assert (drawn["vtype"][drawn["a"]] == drawn["vtype"][drawn["b"]]).all()
    inside = (drawn["x"] > BOX[0]) & (drawn["x"] < BOX[1])
    assert outside_the_centre(drawn["x"][inside], drawn["y"][inside]).all()


# The vessel that stands alone, with lumens of 9, 20 and 40 um, in a few eyes.
RADII = (0.0045, 0.010, 0.020)
KEYS = tuple(tissue.seed_key(seed) for seed in range(2026, 2031))


# The radius of the tightest curve of a longest branch with each of them: 0 for any.
CURVES = (0.16, 0.0, 0.16)


@pytest.mark.parametrize("radius, curve", tuple(zip(RADII, CURVES)))
def test_the_end_of_a_vessel_goes_on_from_its_node(radius: float, curve: float) -> None:
    """The end of a drawn vessel goes on as a branch of generation 0, from its own node and
    in its own direction, over a length that a hash of its place draws between ``run_low``
    and ``run_high`` and that is longer for a wide vessel and shorter for a thin one, by the
    lumen over 20 um and no more than 0.7 and 1.4 times. It winds by its hashes, in a step
    by no more than the curve of its length allows (``curve_long``, ``curve_short``), is never
    turned by more than ``turn_run`` from its first direction, and is evened afterwards by
    ``even_long`` passes. The root of the vessel sends nothing."""
    rule = numbers(**ENDS_ALONE, room=0.0, wind=20.0, turn_run=20.0, curve_long=curve)
    drawn = alone(radius)
    heading = math.atan2(0.2 - 1.3, 0.1 - 4.9)
    in_the_curve, turned_back = 0, 0
    for key in KEYS:
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        cells = tissue.cell_names(drawn["x"][:1], drawn["y"][:1])
        name = tissue.hash_u64(key, CHILD, *cells, ARTERY, GOES_ON)[0]
        share = one(tissue.hash01(name, WAY, LENGTH))
        long = rule.run_low + (rule.run_high - rule.run_low) * share
        long *= min(max(2000.0 * radius / 20.0, 0.7), 1.4)
        way = way_in_the_open(rule, name, long, (0.1, 0.2), heading, goes_on=True)
        in_the_curve += way.in_the_curve
        turned_back += way.turned_back
        assert forest.record["trees"] == 1 and forest.record["ends_that_go_on"] == 1
        assert (forest.port_node.tolist(), forest.port_tip.tolist()) == ([0], [True])
        assert len(forest.x) == len(way.places) > 20
        found = np.column_stack([forest.x, forest.y])
        line = evened(way.places, rule.even_long)
        np.testing.assert_allclose(found, line, rtol=0, atol=1e-12)
        assert set(forest.generation.tolist()) == {0}
        assert np.array_equal(nodes_of(forest, name), np.arange(len(way.places)))
    assert turned_back > 5 and (in_the_curve > 50) == (curve > 0.0)


def turn_away(course: np.ndarray, before: int, at: int, beyond: int, side: int) -> float:
    """By how much a line turns away from a side of it (1 left, -1 right) at one of its nodes,
    radians: between the straight way to it from a node before it and the straight way on to a
    node beyond it, 0 where one of the two is the node itself."""
    if before == at or at == beyond:
        return 0.0
    came, goes = course[at] - course[before], course[beyond] - course[at]
    turn = math.atan2(goes[1], goes[0]) - math.atan2(came[1], came[0])
    return -side * wrapped(turn)


def where_it_bends(
    course: np.ndarray, far: np.ndarray, at: float, side: int, within: float
) -> int:
    """The node of a vessel at which a branch of a side leaves whose place lies ``at`` mm from
    its root: the first that lies so far, unless the branch looks for a bend. Then nine places
    are asked, from ``within`` mm before its own to ``within`` mm beyond it, none beyond the ends
    of the vessel. Each is worth the angle by which the vessel turns away from the side of the
    branch there, over 0.06 mm before it and 0.06 mm beyond it, less 0.03 radians times the share
    of ``within`` that it lies off; and the branch leaves where that is most. ``course`` and
    ``far`` are the nodes of the vessel from its root and the way to each."""

    def node(way: float) -> int:
        return int(np.searchsorted(far, min(max(way, 0.0), far[-1])))

    if within == 0.0:
        return node(at)
    asked = []
    for number in range(-4, 5):
        way = min(max(at + number / 4.0 * within, 0.0), far[-1])
        worth = turn_away(course, node(way - 0.06), node(way), node(way + 0.06), side)
        asked.append((worth - 0.03 * abs(number) / 4.0, node(way)))
    return max(asked, key=lambda one_of_them: one_of_them[0])[1]


def ports_on_the_sides(
    drawn: Drawn, rule: side_trees.Rule, key: np.uint64
) -> tuple[list[tuple[int, int, np.uint64]], np.ndarray]:
    """Where branches leave the two sides of the vessel that stands alone, by hashes under
    the name of the vessel: the node, the side (1 to the left of its way to its tip) and the
    name of each, from the root onward. And how often three rules had their say: the least
    and the greatest factor of a distance, and that of two branches that face each other.

    From one branch of a side to the next lie ``every`` mm times the root of the lumen over
    20 um, which is held between 0.7 and 1.7, times a factor of its own between 0.25 and 3;
    the first lies a share of that from the root. A branch leaves at the first node that lies
    so far, or at a bend near it (``where_it_bends``). Of two that follow each other on the two
    sides nearer than 0.22 of ``every`` the later goes."""
    x, y, root = drawn["x"], drawn["y"], len(drawn["x"]) - 1
    cells = tissue.cell_names(x[root:], y[root:])
    vessel = tissue.hash_u64(key, PORT, *cells, drawn["vtype"][root])[0]
    course = np.column_stack([x[::-1], y[::-1]])
    way = np.hypot(*np.diff(course, axis=0).T)
    far = np.concatenate([[0.0], np.cumsum(way)])
    wide = min(max(2000.0 * float(drawn["radius"][root]) / 20.0, 0.7), 1.7)
    said = np.zeros(3, dtype=np.int64)
    found = []
    for side in (1, -1):
        at, number = 0.0, 0
        while True:
            draw = one(tissue.hash_normal(vessel, PORT, side + 2, number, 1))
            factor = math.exp(rule.uneven * draw)
            said += (factor < 0.25, factor > 3.0, False)
            gap = rule.every * math.sqrt(wide) * min(max(factor, 0.25), 3.0)
            if number == 0:
                gap *= one(tissue.hash01(vessel, PORT, side + 2, number, 2))
            at += gap
            if at >= far[-1]:
                break
            name = tissue.hash_u64(vessel, CHILD, side + 2, number)
            node = where_it_bends(course, far, at, side, rule.bend_within)
            found.append((node, side, name[()]))
            number += 1
    found.sort(key=lambda port: port[0])
    ports = []
    for before, (node, side, name) in zip([None, *found], found):
        if before is not None and before[1] != side:
            if far[node] - far[before[0]] < 0.22 * rule.every:
                said[2] += 1
                continue
        ports.append((root - node, side, name))
    return ports, said


@pytest.mark.parametrize(
    "radius, power, curve, bend_within",
    tuple(zip(RADII, (2.19, 1.0, 2.19), CURVES, (0.0, 0.08, 0.3))),
)
def test_branches_leave_the_two_sides_of_a_vessel(
    radius: float, power: float, curve: float, bend_within: float
) -> None:
    """Every branch of the sides of the vessel that stands alone, counted again from the
    hashes of its place: the node that it leaves, its side, its planned length, which
    follows the power law and is at most ``per_lumen`` lumens of the vessel, the angle at
    which it leaves, smaller for a longer branch, and its way. It begins a lumen radius and
    1 um from its node in the direction in which it leaves, has generation 1, turns in a step
    by no more than the curve of its length allows, which is the wider the longer it is
    planned, never points farther than ``turn`` from its first direction and is evened by
    ``even`` passes. No other branch leaves the vessel, whose end is too short here to go
    on. The vessel is straight, so a branch leaves at its place, however far it looks for a bend
    (``bend_within``)."""
    changed = dict(
        ONE_BRANCH_A_TREE,
        **dict(every=0.9, uneven=0.9, per_lumen=14.0, leave_long=48.0, leave_short=75.0),
        **dict(leave_sd=5.0, room=0.0, clear_short=0.0, clear_long=0.0),
        **dict(wind=4.0, wind_kept=0.6, turn=9.0, run_low=0.0, run_high=0.001),
        power=power,
        curve_long=curve,
        bend_within=bend_within,
    )
    rule = numbers(**changed)
    drawn = alone(radius)
    along = math.atan2(0.2 - 1.3, 0.1 - 4.9)
    said, turned_back, lengths = np.zeros(3, dtype=np.int64), 0, []
    in_the_curve = {"short": 0, "long": 0}
    for key in KEYS:
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        ports, of_the_ports = ports_on_the_sides(drawn, rule, key)
        assert (
            ports
            == ports_on_the_sides(drawn, numbers(**{**changed, "bend_within": 0.0}), key)[0]
        )
        said += of_the_ports
        assert forest.record["branches_of_drawn_vessels"] == len(ports)
        assert forest.record["trees"] == len(ports) and forest.record["ends_that_go_on"] == 1
        for node, side, name in ports:
            most = rule.per_lumen * 2.0 * radius
            long = planned(rule, most, one(tissue.hash01(name, WAY, LENGTH)))
            heading = along + side * angle_at_which_it_leaves(rule, long, name)
            out = radius + 0.001
            at = (
                float(drawn["x"][node]) + out * math.cos(heading),
                float(drawn["y"][node]) + out * math.sin(heading),
            )
            way = way_in_the_open(rule, name, long, at, heading)
            turned_back += way.turned_back
            in_the_curve["short" if long < 0.09 else "long"] += way.in_the_curve
            lengths.append(long)
            rows = nodes_of(forest, name)
            assert len(rows) == len(way.places)
            found = np.column_stack([forest.x[rows], forest.y[rows]])
            line = evened(way.places, rule.even)
            np.testing.assert_allclose(found, line, rtol=0, atol=1e-12)
            tree = forest.tree[rows[0]]
            assert forest.port_node[tree] == node and not forest.port_tip[tree]
            assert set(forest.generation[rows].tolist()) == {1}
    assert len(lengths) > 20 and turned_back > 20 and (said > 0).all()
    assert (min(in_the_curve.values()) > 0) == (curve > 0.0)
    assert max(lengths) <= min(rule.longest, 14.0 * 2.0 * radius)
    assert rule.shortest <= min(lengths) < 1.2 * rule.shortest


@pytest.mark.parametrize("kind", (ARTERY, VEIN))
def test_a_branch_leaves_a_vessel_on_the_outer_side_of_a_bend(kind: int) -> None:
    """A vessel in waves. A branch looks along the vessel for a bend, as far as ``bend_within``
    to either side of its place, and leaves where the vessel turns most away from its side: a
    branch of the left side where it bends to the right, and one of the right side where it
    bends to the left. Every tree that stands leaves the node that the text says, counted from
    the hashes, on the side of its name; those of the power law at the sides of the vessel, and
    those of the filling. In the mean the vessel turns away from a branch by many degrees where
    it leaves, and to neither side where no bend is looked for."""
    drawn = in_waves(0.010, kind)
    course = np.column_stack([drawn["x"], drawn["y"]])[::-1]
    far = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(course, axis=0).T))])
    root = len(course) - 1
    of_the_power_law = dict(
        ONE_BRANCH_A_TREE,
        **dict(every=0.3, per_lumen=8.0, run_low=0.0, run_high=0.001, room=0.0),
        **dict(clear_short=0.0, clear_long=0.0),
    )
    of_the_filling = dict(A_FEW_BRANCHES, fill_every=1.0)
    for changed, least in ((of_the_power_law, 60), (of_the_filling, 40)):
        turns: dict[float, list[float]] = {0.0: [], 0.15: []}
        sides = {1: 0, -1: 0}
        for within, turned in turns.items():
            rule = numbers(**changed, bend_within=within)
            for key in KEYS:
                forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
                if changed is of_the_power_law:
                    ports = ports_on_the_sides(drawn, rule, key)[0]
                else:
                    of_it = ports_of_the_filling(drawn, rule, key)
                    ports = [(port.node, port.side, port.name) for port in of_it]
                stated = {int(name): (node, side) for node, side, name in ports}
                stand = 0
                for name, (node, side) in stated.items():
                    rows = nodes_of(forest, np.uint64(name))
                    if not len(rows):
                        continue
                    stand += 1
                    sides[side] += 1
                    assert forest.port_node[forest.tree[rows[0]]] == node
                    at = root - node
                    before, beyond = (
                        int(np.searchsorted(far, min(max(far[at] + way, 0.0), far[-1])))
                        for way in (-0.06, 0.06)
                    )
                    turned.append(turn_away(course, before, at, beyond, side))
                    out = np.array([forest.x[rows[0]], forest.y[rows[0]]]) - course[at]
                    way = course[min(at + 1, root)] - course[max(at - 1, 0)]
                    assert side * (way[0] * out[1] - way[1] * out[0]) > 0.0
                assert stand == int((~forest.port_tip).sum()) > 0.6 * len(stated)
        assert min(map(len, turns.values())) > least and min(sides.values()) > least
        straight_on, at_a_bend = (math.degrees(np.mean(found)) for found in turns.values())
        assert abs(straight_on) < 3.0 and at_a_bend > 6.0 + abs(straight_on)


def step_at_a_bend(course: np.ndarray, step: int, side: int) -> int:
    """The step of a branch of the filling at which another one of a side leaves it whose place
    is ``step``, with a ``bend_within`` of 0.08 mm, which are ten steps: nine steps are asked,
    none among the first four of the branch and none beyond its end. ``course`` has the places
    of its steps."""
    asked = []
    for off in (-10, -8, -5, -2, 0, 2, 5, 8, 10):
        to = min(max(step + off, 4), len(course) - 1)
        before, beyond = max(to - 8, 0), min(to + 8, len(course) - 1)
        worth = turn_away(course, before, to, beyond, side) - 0.03 * abs(off) / 10
        asked.append((worth, to))
    return max(asked, key=lambda one_of_them: one_of_them[0])[1]


def test_a_branch_of_the_filling_leaves_another_at_its_bend() -> None:
    """The same for a branch of the filling that leaves another one, asked of the step that finds
    it, for every step of three branches and for both sides: one that bends to the left half way,
    one that bends to the right, and a straight one. A step is as good a place to leave from as
    the branch turns away from the side there, between the way to it from 8 steps before and the
    way on to 8 steps beyond, less 0.03 radians times the share of ``bend_within`` that it lies
    off; nine steps are asked, none among the first four of the branch. On the straight one, and
    with ``bend_within`` 0, a branch leaves at its step."""
    drawn = alone(0.012)
    vessels = side_trees._Vessels(
        *(drawn[name] for name in ("x", "y", "radius", "vtype", "a", "b"))
    )
    rule = numbers(bend_within=0.08)

    def growth_with(rule: side_trees.Rule) -> side_trees._Growth:
        return side_trees._Growth(KEY, vessels, everywhere, ABOUT_THE_ONE, LUMEN, rule, None)

    growth = growth_with(rule)
    count, steps = 3, np.array([90, 70, 40])
    branch = growth._begin(np.arange(3, dtype=np.uint64), np.zeros(3, dtype=np.int64))
    # step by step, as the filling is laid: the nodes of the three lie between each other
    heading, at = np.zeros(count), np.array([[0.0, 0.0], [0.0, 0.5], [0.0, 1.0]])
    last, courses = np.full(count, -1), [[] for _ in range(count)]
    for step in range(steps.max()):
        go = np.flatnonzero(step < steps)
        heading[0] += 0.1 if 40 <= step < 50 else 0.0
        heading[1] -= 0.08 if 30 <= step < 36 else 0.0
        at[go] += rule.step * np.column_stack([np.cos(heading[go]), np.sin(heading[go])])
        last[go] = growth._lay(at[go], last[go], branch[go], heading[go])
        for one_of_them in go.tolist():
            courses[one_of_them].append(at[one_of_them].copy())
    nodes, begin = growth._nodes_of(branch)

    moved = {}
    for side in (1, -1):
        for number, course in enumerate(courses):
            line, step = np.array(course), np.arange(4, steps[number])
            of = np.full(len(step), number)
            leaves = growth._at_a_bend(nodes, begin[of], steps[of], step, side)
            by_the_text = [step_at_a_bend(line, one_step, side) for one_step in step.tolist()]
            assert leaves.tolist() == by_the_text
            assert np.abs(leaves - step).max() <= 10 and leaves.min() >= 4
            moved[number, side] = leaves[(step > 12) & (step < steps[number] - 12)]
            without = growth_with(numbers(bend_within=0.0))
            assert without._at_a_bend(nodes, begin[of], steps[of], step, side) is step
    # the outer side of a bend to the left is the right one
    for number, outer, first, end in ((0, -1, 40, 50), (1, 1, 30, 36)):
        in_the_bend = {
            side: ((moved[number, side] >= first) & (moved[number, side] < end)).sum()
            for side in (1, -1)
        }
        assert in_the_bend[outer] > 20 > 2 >= in_the_bend[-outer]
    for side in (1, -1):
        assert np.array_equal(moved[2, side], np.arange(13, 28))


def test_in_a_forest_the_filling_leaves_its_own_branches_at_their_bends() -> None:
    """The same in a forest that is grown on one vessel: every branch of the filling that hangs
    on another one hangs on the node of that step (``step_at_a_bend``), counted from the place
    that is drawn for it in the hashes of its host. Many of them leave beside that place."""
    changed = dict(fill_long=1.4, fill_short=0.2, fill_every=0.5, of_host=0.62)
    rule = numbers(**{**A_FEW_BRANCHES, **changed}, bend_within=0.08)
    classes, high = [], rule.fill_long
    while high > 1.001 * rule.fill_short:
        classes.append(high)
        high = max(high * rule.fill_ratio, rule.fill_short)
    at_the_step = beside_the_place = 0
    for key in KEYS:
        drawn = alone(0.014)
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        row = {name: number for number, name in enumerate(forest.name.tolist())}

        def nodes_of_it(branch: np.uint64) -> list[int]:
            names = tissue.hash_u64(branch, NODE, np.arange(400)).tolist()
            return list(
                itertools.takewhile(lambda at: at >= 0, (row.get(n, -1) for n in names))
            )

        hosts = [port.name for port in ports_of_the_filling(drawn, rule, key)]
        while hosts:
            host = np.uint64(hosts.pop())
            rows = nodes_of_it(host)
            course = np.column_stack([forest.x[rows], forest.y[rows]])
            for number, side in itertools.product(range(len(classes)), (1, -1)):
                every = rule.fill_every * classes[number]
                for stretch in range(int(len(rows) * rule.step / every) + 1):
                    place = one(tissue.hash01(host, PORT, side + 2, stretch, 40 + number))
                    step = int((stretch + place) * every / rule.step)
                    name = tissue.hash_u64(host, CHILD, side + 2, stretch, 60 + number)[()]
                    own = nodes_of_it(name)
                    if not own:
                        continue
                    leaves = step_at_a_bend(course, step, side)
                    assert forest.parent[own[0]] == rows[leaves]
                    at_the_step += 1
                    beside_the_place += leaves != step
                    hosts.append(name)
    assert at_the_step > 30 and beside_the_place > 0.5 * at_the_step


def test_a_long_branch_forks_into_a_stronger_and_a_weaker_arm() -> None:
    """A branch that is planned at least ``fork_from`` long ends in a fork: after a share of
    its planned length, between ``fork_low`` and ``fork_high``, two arms of the next
    generation go on from its last node. They turn off to either side by angles between
    ``fork_deg_low`` and ``fork_deg_high``, which side the stronger arm takes is drawn, and
    each is planned over a share of what the branch had left, or of 0.35 of its length where
    that is more, and over 45 um at the least. A branch of the last generation does not
    fork, and neither does one that is planned shorter than ``fork_from``."""
    rule = numbers(
        **dict(ENDS_ALONE, generations=1, every_branch=1e3),
        **dict(run_low=0.12, fork_from=0.2, fork_low=0.3, fork_high=0.9),
        **dict(clear_short=0.0, clear_long=0.0, room=0.0, wind=3.0),
    )
    drawn = alone(0.010)
    heading = math.atan2(0.2 - 1.3, 0.1 - 4.9)
    forks, sides, least, by_the_length = 0, set(), 0, 0
    for key in (tissue.seed_key(seed) for seed in range(2026, 2042)):
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        cells = tissue.cell_names(drawn["x"][:1], drawn["y"][:1])
        name = tissue.hash_u64(key, CHILD, *cells, ARTERY, GOES_ON)[0]
        long = rule.run_low + (rule.run_high - rule.run_low) * one(
            tissue.hash01(name, WAY, LENGTH)
        )
        if long < rule.fork_from:
            assert forest.record["branches"] == 1 and set(forest.generation.tolist()) == {0}
            continue
        forks += 1
        share = rule.fork_low + (rule.fork_high - rule.fork_low) * one(
            tissue.hash01(name, WAY, FORKS)
        )
        stem = way_in_the_open(
            rule, name, long, (0.1, 0.2), heading, goes_on=True, until=share * long
        )
        rows = nodes_of(forest, name)
        found = np.column_stack([forest.x, forest.y])
        np.testing.assert_allclose(
            found[rows], evened(stem.places, rule.even_long), rtol=0, atol=1e-12
        )
        assert forest.record["branches"] == 3 and len(np.unique(forest.tree)) == 1
        left = max(long - len(stem.places) * rule.step, 0.0)
        by_the_length += left < 0.35 * long
        stronger = 1 if one(tissue.hash01(name, WAY, ARM_SIDE)) < 0.5 else -1
        sides.add(stronger)
        nodes = len(rows)
        for sign, low, high in ((1, 0.80, 1.15), (-1, 0.45, 0.95)):
            arm = tissue.hash_u64(name, CHILD, sign + 2, 0)[()]
            share = low + (high - low) * one(tissue.hash01(arm, WAY, ARM_LENGTH))
            runs = share * max(left, 0.35 * long)
            least += runs < 0.045
            angle = rule.fork_deg_low + (rule.fork_deg_high - rule.fork_deg_low) * one(
                tissue.hash01(arm, WAY, ARM_ANGLE)
            )
            way = way_in_the_open(
                rule,
                arm,
                max(runs, 0.045),
                tuple(stem.places[-1]),
                stem.headings[-1] + stronger * sign * math.radians(angle),
            )
            of_arm = nodes_of(forest, arm)
            line = evened(np.vstack([stem.places[-1:], way.places]), rule.even)[1:]
            np.testing.assert_allclose(found[of_arm], line, rtol=0, atol=1e-12)
            assert forest.parent[of_arm[0]] == rows[-1]
            assert set(forest.generation[of_arm].tolist()) == {1}
            nodes += len(of_arm)
        assert nodes == len(forest.x)
    assert 5 < forks < 16 and sides == {1, -1} and by_the_length > 0 and least > 0


def test_a_branch_sends_branches_of_its_own() -> None:
    """The branches of a branch, counted again on an end that goes on for 3 mm. The first
    leaves 0.5 to 1.6 times ``every_branch`` from the beginning of its host, each other a
    distance of its own from the one before, none in the last 12 um; the next leaves on the
    other side in 72 of 100 cases. Each hangs on the node of its host that lies at its
    place, leaves at the angle of its planned length to the heading of its host there, is
    one generation after its host and sends none, because it is of the last generation. The
    longest that one is planned is ``of_host`` of what its host has left, or of 0.4 of the
    length of its host where that is more; one that could be no longer than ``shortest``
    does not leave."""
    drawn = alone(0.010)
    heading = math.atan2(0.2 - 1.3, 0.1 - 4.9)
    box = (-4.5, 5.5, -2.0, 2.8)
    count, sides, none_left, shorter = 0, [], 0, 0
    for run, every, of_host in ((3.0, 0.3, 0.624), (0.24, 0.07, 0.5)):
        rule = numbers(
            **dict(ENDS_ALONE, generations=1, every_branch=every, uneven=0.6),
            **dict(run_low=run, run_high=run, farthest=9.0, fork_from=99.0, of_host=of_host),
            **dict(clear_short=0.0, clear_long=0.0, room=0.0, wind=2.0, wind_kept=0.5),
            **dict(leave_long=50.0, leave_sd=5.0, even=0, even_long=0),
        )
        for key in KEYS:
            forest = grown(drawn, key=key, box=box, rule=rule)
            found = np.column_stack([forest.x, forest.y])
            cells = tissue.cell_names(drawn["x"][:1], drawn["y"][:1])
            name = tissue.hash_u64(key, CHILD, *cells, ARTERY, GOES_ON)[0]
            stem = way_in_the_open(rule, name, run, (0.1, 0.2), heading, goes_on=True)
            rows = nodes_of(forest, name)
            np.testing.assert_allclose(found[rows], stem.places, rtol=0, atol=1e-12)
            total = len(stem.places) * rule.step
            first = tissue.hash01(name, CHILD, FIRST_CHILD, np.arange(2))
            way, side, number = every * (0.5 + 1.1 * first[0]), 1, 0
            side = 1 if first[1] < 0.5 else -1
            nodes = len(rows)
            while way < total - 0.012:
                child = tissue.hash_u64(name, CHILD, NEXT_CHILD, number)[()]
                on = min(int(way / rule.step), len(rows) - 1)
                most = of_host * max(run - way, 0.4 * run)
                shorter += run - way < 0.4 * run
                of_child = nodes_of(forest, child)
                if most > rule.shortest:
                    long = planned(rule, most, one(tissue.hash01(child, WAY, LENGTH)))
                    turn = side * angle_at_which_it_leaves(rule, long, child)
                    places = way_in_the_open(
                        rule, child, long, tuple(stem.places[on]), stem.headings[on] + turn
                    ).places
                    np.testing.assert_allclose(found[of_child], places, rtol=0, atol=1e-12)
                    assert forest.parent[of_child[0]] == rows[on]
                    assert set(forest.generation[of_child].tolist()) == {1}
                    count, nodes = count + 1, nodes + len(places)
                    sides.append(side)
                else:
                    none_left += 1
                    assert not len(of_child)
                if one(tissue.hash01(child, WAY, SIDE)) < 0.72:
                    side = -side
                factor = math.exp(rule.uneven * one(tissue.hash_normal(child, WAY, NEXT)))
                way += every * min(max(factor, 0.3), 3.5)
                number += 1
            assert nodes == len(forest.x) and len(np.unique(forest.tree)) == 1
    assert count > 40 and set(sides) == {1, -1} and none_left > 0 and shorter > 0


def test_the_nodes_of_a_tree_are_evened_all_at_the_same_time() -> None:
    """Growth reads nothing of the evening, so a tree that is evened is the tree that was
    laid with its nodes moved: in every pass each node goes half of the way to the middle of
    the one before it and of the one after it on its branch, all at the same time,
    ``even_long`` times on an end that goes on and ``even`` times on its branches. The first
    node of a tree and the last of every branch stay. A node whose new place is none where a
    tree may stand stays where it was laid, and moves none of the others. The branches are
    held to no curve here, so that their nodes have a way to go."""
    changed = dict(ENDS_ALONE, generations=1, fork_from=99.0, run_low=0.9, run_high=0.9)
    changed.update(curve_long=0.0)
    laid = grown(
        alone(0.010), box=ABOUT_THE_ONE, rule=numbers(**changed, even=0, even_long=0)
    )
    rule = numbers(**changed, even=5, even_long=9)
    tree = grown(alone(0.010), box=ABOUT_THE_ONE, rule=rule)
    for entry in ("parent", "name", "generation", "tree", "along", "beyond"):
        assert np.array_equal(getattr(laid, entry), getattr(tree, entry)), entry
    n = len(laid.x)
    assert set(np.unique(laid.generation)) == {0, 1} and laid.record["branches"] > 4
    # a branch of the end is of generation 1 and hangs on the end alone: a node goes on
    # the branch of its parent where both are of one generation
    before = laid.parent.tolist()
    after: list[int | None] = [None] * n
    for node, above in enumerate(before):
        if above >= 0 and laid.generation[above] == laid.generation[node]:
            after[above] = node
    at = np.column_stack([laid.x, laid.y])
    for number in range(9):
        moved = at.copy()
        for node, (one_side, other_side) in enumerate(zip(before, after)):
            passes = 9 if laid.generation[node] == 0 else 5
            if one_side >= 0 and other_side is not None and number < passes:
                moved[node] = 0.5 * at[node] + 0.25 * (at[one_side] + at[other_side])
        at = moved
    np.testing.assert_allclose(np.column_stack([tree.x, tree.y]), at, rtol=0, atol=1e-12)
    far = np.hypot(tree.x - laid.x, tree.y - laid.y)
    assert far.max() > 0.002 and far[0] == 0.0
    ends = np.flatnonzero([following is None for following in after])
    assert len(ends) == laid.record["branches"] and (far[ends] == 0.0).all()

    # a disc of 0.5 um about the new place of the node that moved the most holds no place
    # at which a node was laid
    most = int(np.argmax(far))
    there = at[most]
    assert np.hypot(laid.x - there[0], laid.y - there[1]).min() > 0.0005

    def outside_the_disc(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        return np.hypot(px - there[0], py - there[1]) > 0.0005

    held = grown(alone(0.010), box=ABOUT_THE_ONE, rule=rule, allowed=outside_the_disc)
    stays = np.arange(n) == most
    for entry in ("x", "y"):
        expected = np.where(stays, getattr(laid, entry), getattr(tree, entry))
        assert np.array_equal(getattr(held, entry), expected), entry


# Where a line that rises (or falls) from the way of a branch bars it: the degrees by which
# the line rises, the radius of the tightest curve of the branch (0: any), the farthest that
# it may turn, and which of the turns aside it takes at the line, None where it ends there.
AT_A_LINE = (
    (10.0, 0.0, 55.0, 0.35),
    (-10.0, 0.0, 55.0, -0.35),
    (30.0, 0.0, 55.0, 0.75),
    (-30.0, 0.0, 55.0, -0.75),
    (50.0, 0.0, 55.0, None),
    (30.0, 0.0, 20.0, None),
    (5.0, 0.05, 55.0, 0.35),
    (-15.0, 0.05, 55.0, -0.75),
    (25.0, 0.05, 55.0, None),
    (-15.0, 0.05, 2.0, None),
    (-2.0, 0.16, 55.0, -0.35),
    (5.0, 0.16, 55.0, 0.75),
    (10.0, 0.16, 55.0, None),
)


@pytest.mark.parametrize("rises, curve, turn_run, aside", AT_A_LINE)
def test_a_branch_that_may_not_step_on_tries_a_turn_aside(
    rises: float, curve: float, turn_run: float, aside: float | None
) -> None:
    """A branch that runs straight along x comes after twelve steps of 8 um to the end of a
    line, and from there on nothing may stand on the side of the line on which its way
    lies. Where it may not step it tries 0.35 radians to the left, then to the right, then
    0.75 to the left and to the right, and goes on in the first of these directions in which
    it may. A branch that is held to a curve turns aside less: by these times 3.3 times the
    farthest that it turns in a step, where that is below 1. One that points more than 0.35
    radians beyond the farthest turn is not tried. Where it may step in none of them it
    ends."""
    drawn = drawn_by_hand(((ARTERY, 0.006, ((0.0, 0.0), (-1.0, 0.0))),), piece=0.01)
    rule = numbers(
        **ENDS_ALONE,
        **dict(run_low=0.4, run_high=0.4, wind=0.0, room=0.0, back=0.0, even=0, even_long=0),
        **dict(clear_short=0.0, clear_long=0.0, turn_run=turn_run, curve_long=curve),
    )
    slope = math.tan(math.radians(rises))

    def beside_the_line(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        beyond = (py - slope * (px - 0.096)) * math.copysign(1.0, slope) > 0.0
        return (px < 0.097) | beyond

    forest = grown(drawn, rule=rule, allowed=beside_the_line)
    straight = 0.008 * np.arange(1, 13)
    np.testing.assert_allclose(forest.x[:12], straight, rtol=0, atol=1e-12)
    assert np.array_equal(forest.y[:12], np.zeros(12))
    if aside is None:
        assert len(forest.x) == 12
        return
    # thinner than 14 um the vessel goes on over 0.7 of the length
    assert len(forest.x) == 35
    aside *= min(1.0, 3.3 * farthest_turn_of_a_step(rule, 0.28))
    steps = np.arange(1, 24)
    np.testing.assert_allclose(
        forest.x[12:], 0.096 + 0.008 * math.cos(aside) * steps, rtol=0, atol=1e-12
    )
    np.testing.assert_allclose(
        forest.y[12:], 0.008 * math.sin(aside) * steps, rtol=0, atol=1e-12
    )


def test_a_turn_aside_that_is_too_far_is_passed_over() -> None:
    """The same line, which falls by 30 degrees, and a vessel whose first direction points 40
    degrees to the right of the way that it runs, towards a centre, as far as it may turn. At
    the line it may not step on, nor turn by 0.35 radians to either side. By 0.75 to the left
    it would point farther from its first direction than it may: that turn is not tried, but
    the one to the right is, and there it goes on."""
    drawn = drawn_by_hand(((ARTERY, 0.006, ((0.0, 0.0), (-1.0, 0.0))),), piece=0.01)
    rule = numbers(
        **dict(ENDS_ALONE, rim_ends=0.0, rim_gap=9.0, aim_low=0.0, aim_high=0.0),
        **dict(run_low=0.4, run_high=0.4, wind=0.0, room=0.0, back=0.0, even=0, even_long=0),
        **dict(clear_short=0.0, clear_long=0.0, turn_run=40.0, curve_long=0.0),
    )
    centre = 0.2 * the_circle() + (0.5, -0.9)
    slope = math.tan(math.radians(-30.0))

    def below_the_line(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        return (px < 0.097) | (py < slope * (px - 0.096))

    forest = grown(drawn, rule=rule, allowed=below_the_line, outline=centre)
    steps = np.arange(1, 36)
    aside = np.maximum(steps - 12, 0)
    x = 0.008 * (np.minimum(steps, 12) + math.cos(0.75) * aside)
    np.testing.assert_allclose(forest.x, x, rtol=0, atol=1e-12)
    np.testing.assert_allclose(forest.y, -0.008 * math.sin(0.75) * aside, rtol=0, atol=1e-12)


def test_of_two_branches_that_meet_the_one_of_the_smaller_name_goes_on() -> None:
    """An artery and a vein whose ends go on towards each other along one line, as fast and
    as far as each other. After 29 steps each may step once more by what stands already, but
    the two new nodes would lie 18 um from each other, within what a branch keeps. The one
    of the greater name ends there and the other takes the step, after which nothing is free
    for it either. Which of the two that is hangs on the eye alone."""
    drawn = drawn_by_hand(
        (
            (ARTERY, 0.010, ((0.0, 0.0), (-0.5, 0.0))),
            (VEIN, 0.010, ((0.498, 0.0), (0.998, 0.0))),
        ),
        piece=0.01,
    )
    rule = numbers(
        **ENDS_ALONE,
        **dict(run_low=0.4, run_high=0.4, wind=0.0, room=0.0, back=0.0, even=0, even_long=0),
        **dict(clear_short=0.02, clear_long=0.02),
    )
    went_on = []
    for seed in range(12):
        key = tissue.seed_key(seed)
        forest = grown(drawn, key=key, rule=rule)
        cells = tissue.cell_names(np.array([0.0, 0.498]), np.zeros(2))
        names = tissue.hash_u64(key, CHILD, *cells, np.array([ARTERY, VEIN]), GOES_ON)
        rows = [nodes_of(forest, name) for name in names]
        farther = int(np.argmin(names))
        assert (len(rows[farther]), len(rows[1 - farther])) == (30, 29)
        went_on.append(farther)
        away = np.hypot(
            forest.x[rows[0]][:, None] - forest.x[rows[1]],
            forest.y[rows[0]][:, None] - forest.y[rows[1]],
        )
        # a branch takes 4 um off the distance of a node of another one
        assert away.min() == pytest.approx(0.026, abs=1e-12)
    assert set(went_on) == {0, 1}


def test_a_vessel_becomes_thinner_towards_its_end() -> None:
    """A vessel of 40 um in a wide free place. The branch that goes on from its end begins as
    wide as a branch at its end and ``thin`` more for every mm of its way; the vessel is as
    wide there, and wider by ``thin`` for every mm from its end until it is as wide as it was
    drawn. Where no tree may stand it ends as thin as a branch at its end. A vessel whose last
    node lies on the border of the box does not end there, and none is thinner with ``thin``
    0. Where a vessel parts, the longer of the two ways to an end counts."""
    drawn = alone(0.020)
    way = np.hypot(drawn["x"] - drawn["x"][0], drawn["y"] - drawn["y"][0])
    rule, thinnest = numbers(**ENDS_ALONE), 1.08 * LUMEN
    grows = grown(drawn, box=ABOUT_THE_ONE, rule=rule)
    long = 0.008 * len(grows.x)
    assert grows.lumen[0] == pytest.approx(thinnest + 0.0379 * long, rel=1e-12)
    none = grown(drawn, box=ABOUT_THE_ONE, rule=rule, allowed=nowhere)
    assert len(none.x) == 0 and 0.4 < long < 0.7
    for forest, begins in ((grows, grows.lumen[0]), (none, thinnest)):
        due = np.minimum(0.020, 0.5 * (begins + 0.0379 * way))
        np.testing.assert_allclose(forest.thinned, due, rtol=1e-12, atol=0)
        assert forest.record["drawn_nodes_thinner"] == (due < 0.020).sum() > 20
    on_the_border = grown(drawn, box=(0.1, 5.5, -1.2, 2.8), rule=rule)
    as_wide_as_it_was = grown(
        drawn, box=ABOUT_THE_ONE, rule=dataclasses.replace(rule, thin=0.0)
    )
    for forest in (on_the_border, as_wide_as_it_was):
        assert np.array_equal(forest.thinned, drawn["radius"])
        assert forest.record["drawn_nodes_thinner"] == 0
    parts = drawn_by_hand(
        (
            (ARTERY, 0.020, ((0.0, 0.0), (0.5, 0.0), (1.7, 0.0))),
            (ARTERY, 0.020, ((0.5, 0.25), (0.5, 0.0))),
        )
    )
    forest = grown(parts, rule=rule, allowed=nowhere)
    fork = np.flatnonzero((parts["x"] == 0.5) & (parts["y"] == 0.0))
    np.testing.assert_allclose(
        2.0 * forest.thinned[fork], thinnest + 0.0379 * 0.5, rtol=1e-12, atol=0
    )


def from_the_axes(px: np.ndarray, py: np.ndarray, drawn: Drawn) -> np.ndarray:
    """How far places lie from the wall of the nearest drawn vessel, counted against every
    drawn piece as a straight tube: below 0 inside a lumen."""
    a, b = drawn["a"], drawn["b"]
    ax, ay = drawn["x"][a], drawn["y"][a]
    ux, uy = drawn["x"][b] - ax, drawn["y"][b] - ay
    share = ((px[:, None] - ax) * ux + (py[:, None] - ay) * uy) / (ux * ux + uy * uy)
    share = np.clip(share, 0.0, 1.0)
    away = np.hypot(px[:, None] - ax - share * ux, py[:, None] - ay - share * uy)
    return (away - drawn["radius"][a]).min(axis=1)


def test_the_raster_of_the_walls_has_the_nearest_wall() -> None:
    """A wide vein, a thin artery that runs beside its wall, a thin vein within its lumen and
    a thin artery by itself, along no axis of the raster. In every cell of 10 um stands how
    far its middle lies beyond the nearest wall, counted against every piece, of the arteries,
    of the veins and of either: that of the wide vein also where the axis of a thin vessel is
    nearer. The middles of parts of the axes of no more than 6 um stand for the vessels, so
    within 46 um of a wall it is right to what that leaves, 3 um on an axis and before an end;
    farther out it is told no nearer than it is and no more than the way across a cell
    farther. Where there is no vessel of a kind it is 9."""
    vessels: tuple[Vessel, ...] = (
        (VEIN, 0.075, ((0.13, 0.31), (1.21, 0.52))),
        (ARTERY, 0.004, ((0.17, 0.22), (1.23, 0.43))),
        (VEIN, 0.005, ((0.21, 0.35), (1.07, 0.49))),
        (ARTERY, 0.004, ((0.33, 0.93), (0.61, 0.71))),
    )
    box = (0.0, 1.4, 0.0, 1.0)
    kinds = {what: (what,) for what in (ARTERY, VEIN)} | {"either": (ARTERY, VEIN)}

    def raster_of(some: tuple[Vessel, ...]) -> side_trees._Raster:
        with np.errstate(all="ignore"):
            return side_trees._Raster(side_trees._Vessels(**drawn_by_hand(some)), box)

    raster = raster_of(vessels)
    x, y = (0.01 * (np.arange(count) + 0.5) for count in raster.wall.shape)
    x, y = np.meshgrid(x, y, indexing="ij")
    beside_the_nearest_axis = 0
    for what, of_these in kinds.items():
        some = drawn_by_hand(tuple(vessel for vessel in vessels if vessel[0] in of_these))
        due = from_the_axes(x.ravel(), y.ravel(), some).reshape(x.shape)
        told = raster.wall if what == "either" else raster.of_kind[what]
        off = told - due
        near = due < 0.046
        assert off[near].min() > -1e-6 and off[near].max() < 0.003 + 1e-6
        assert off[~near].min() > -1e-6 and off[~near].max() < 0.0142
        axis, node = cKDTree(np.column_stack([some["x"], some["y"]])).query(
            np.column_stack([x.ravel(), y.ravel()])
        )
        of_the_nearest_axis = axis - some["radius"][node]
        beside_the_nearest_axis += (of_the_nearest_axis > due.ravel() + 0.02).sum()
    assert beside_the_nearest_axis > 300
    veins = raster_of(vessels[:1])
    assert (veins.of_kind[ARTERY] == 9.0).all()
    assert np.array_equal(veins.wall, veins.of_kind[VEIN])


def test_what_a_branch_keeps_from_walls_and_from_other_branches() -> None:
    """The branches of an artery and of a vein that lie 0.17 mm apart, crowded and each
    known by its name, as they were laid. Every node after the first of a branch keeps the
    clearance of the branch from every wall, and from every node that another branch had
    laid before it, less 4 um: from ``clear_short`` for a shortest branch to ``clear_long``
    for a longest one, and near its own beginning no more than 0.35 of its way so far less 3
    um. What stands is read off two rasters, so that this holds to the size of their cells,
    10 um for a wall and 5 um for a node; many nodes lie within 3 um of what they keep.

    Of a branch that ended before 40 um, or before 0.22 of its planned length, nothing is
    left."""
    rule = numbers(
        **dict(ONE_BRANCH_A_TREE, every=0.07, even=0, even_long=0, run_low=0.0),
        **dict(run_high=0.001, clear_short=0.012, clear_long=0.045),
    )
    one_vessel = drawn_by_hand(((ARTERY, 0.010, ((0.0, 0.1), (2.4, 0.3))),))
    other = drawn_by_hand(((VEIN, 0.014, ((0.0, 0.27), (2.4, 0.47))),))
    both = drawn_by_hand(
        ((ARTERY, 0.010, ((0.0, 0.1), (2.4, 0.3))), (VEIN, 0.014, ((0.0, 0.27), (2.4, 0.47))))
    )
    box = (-0.5, 2.9, -0.5, 1.1)
    at_a_wall, at_a_node, gone, asked = 0, 0, 0, 0
    for key in KEYS:
        forest = grown(both, key=key, box=box, rule=rule)
        n = len(forest.x)
        clear, way = np.full(n, np.nan), np.empty(n)
        for vessel in (one_vessel, other):
            for _, _, name in ports_on_the_sides(vessel, rule, key)[0]:
                most = rule.per_lumen * 2.0 * float(vessel["radius"][0])
                long = planned(rule, most, one(tissue.hash01(name, WAY, LENGTH)))
                rows = nodes_of(forest, name)
                asked += 1
                gone += not len(rows)
                if len(rows):
                    share = between(rule, long)
                    clear[rows] = (1.0 - share) * rule.clear_short + share * rule.clear_long
                    way[rows] = rule.step * np.arange(len(rows))
                    assert len(rows) * rule.step >= max(0.040, 0.22 * long) - 1e-12
        assert not np.isnan(clear).any()
        later = way > 0.0
        need = np.minimum(clear, 0.35 * way - 0.003)
        wall = from_the_axes(forest.x, forest.y, both) - need
        assert wall[later].min() > -0.010
        at_a_wall += int((np.abs(wall[later]) < 0.003).sum())
        for node in np.flatnonzero(later).tolist():
            others = forest.tree[:node] != forest.tree[node]
            dx, dy = forest.x[:node] - forest.x[node], forest.y[:node] - forest.y[node]
            away = np.hypot(dx[others], dy[others]).min(initial=9.0) - 0.004
            assert away - need[node] > -0.005
            at_a_node += away - need[node] < 0.003
    assert at_a_wall > 50 and at_a_node > 50 and 10 < gone < 0.5 * asked


def test_a_branch_of_a_branch_sees_the_other_kind_from_its_beginning_on() -> None:
    """A branch that hangs on another one begins within what it is to keep from its host and
    from whatever leaves that beside it: of its own kind nothing that stands within 34 um of
    its beginning counts. A tree of the other kind counts from its beginning on. In crowded
    trees, as they are laid, every node after the first of such a branch keeps from every node
    of the other kind that had been laid before it 0.35 of its way so far less 3 um, up to
    its clearance, and 4 um more; of their own kind nearly all lie nearer to one."""
    artery = (ARTERY, 0.012, ((0.0, 0.1), (2.4, 0.3)))
    told = dict(fill_long=0.0, fill_farthest=0.0, even=0, even_long=0, generations=3)
    told.update(clear_short=0.020, clear_long=0.020)
    crowded = [
        (key, apart, dict(told, every=every, every_branch=every_branch))
        for apart, every, every_branch in ((0.20, 0.06, 0.04), (0.24, 0.05, 0.03))
        for key in KEYS
    ]
    about = {"own": 0, "the other": 0}
    for key, apart, changed in crowded:
        vein = (VEIN, 0.014, ((0.0, 0.1 + apart), (2.4, 0.3 + apart)))
        pair, rule = drawn_by_hand((artery, vein)), numbers(**changed)
        laid = grown(pair, key=key, box=(-0.5, 2.9, -0.5, 1.2), rule=rule)
        at, above = np.column_stack([laid.x, laid.y]), laid.parent.tolist()
        # a branch that hangs on another one is of the generation after that of its host
        way, began = np.zeros(len(at)), np.full(at.shape, np.nan)
        for node, over in enumerate(above):
            if over >= 0 and laid.generation[node] == laid.generation[over]:
                way[node], began[node] = way[over] + rule.step, began[over]
            elif over >= 0:
                began[node] = at[over]
        need = np.minimum(0.020, 0.35 * way - 0.003)
        for node in np.flatnonzero((need > 0.0) & ~np.isnan(began[:, 0])).tolist():
            before = at[:node]
            near = np.hypot(*(before - began[node]).T) < 0.034
            away = np.hypot(*(before - at[node]).T) - 0.004
            for whose, some in (
                ("the other", laid.vtype[:node] != laid.vtype[node]),
                ("own", laid.vtype[:node] == laid.vtype[node]),
            ):
                room = away[near & some].min(initial=9.0) - need[node]
                about[whose] += room < 0.01
                assert room > -0.003 or whose == "own"
    assert about["the other"] > 10 and about["own"] > 1000


@pytest.mark.parametrize("share, goes_on", ((0.54, True), (0.56, False)))
def test_a_vessel_ends_where_nothing_nearly_as_wide_hangs_on_it(
    share: float, goes_on: bool
) -> None:
    """A drawn vessel ends where nothing hangs on it, or nothing that is at least 0.55 as
    wide: a wide vessel on which a thin one hangs goes on beside it as if it stood alone,
    and one that merely becomes thinner does not. A side tree goes on from either end."""
    drawn = drawn_by_hand(
        (
            (ARTERY, 0.010, ((0.0, 0.0), (1.0, 0.0))),
            (ARTERY, 0.010 * share, ((-0.3, 0.2), (0.0, 0.0))),
        )
    )
    forest = grown(drawn, rule=numbers(**ENDS_ALONE))
    ends = {tuple(at) for at in zip(forest.port_x.tolist(), forest.port_y.tolist())}
    assert forest.port_tip.all()
    assert ends == ({(0.0, 0.0), (-0.3, 0.2)} if goes_on else {(-0.3, 0.2)})


def test_how_far_a_branch_turns_in_a_step_by_its_planned_length() -> None:
    """Asked of the function that says it: a step over the radius of the tightest curve, which
    is ``curve_short`` for a shortest branch, ``curve_long`` for a longest and every longer
    one, and between the two by the logarithm of the length; 1 radian where that radius is
    shorter than a step; and more than any turn where ``curve_long`` is 0."""
    long = np.array([0.06, math.sqrt(0.06 * 0.213), 0.213, 1.6])
    bends = side_trees._most_bend(numbers(), long)
    np.testing.assert_allclose(bends, [0.16, 0.008 / 0.105, 0.05, 0.05], rtol=1e-12, atol=0)
    assert side_trees._most_bend(numbers(curve_short=0.0), long)[0] == 1.0
    assert (side_trees._most_bend(numbers(curve_long=0.0), long) > 2.0 * math.pi).all()


def test_no_branch_leaves_a_side_beside_which_nothing_may_stand() -> None:
    """A branch at the side of a vessel is planned only where a tree may stand 1 um outside
    the lumen radius of its node: where a strip of 4 um about the wall is barred none leaves
    the vessel, although its first step would come beyond the strip."""
    drawn = alone(0.010)
    way = np.array([4.9 - 0.1, 1.3 - 0.2])
    across = np.array([-way[1], way[0]]) / math.hypot(*way)

    def beyond_the_strip(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        off = np.abs((px - 0.1) * across[0] + (py - 0.2) * across[1])
        return off > 0.014

    rule = numbers(**ONE_BRANCH_A_TREE, run_low=0.0, run_high=0.001)
    free = grown(drawn, box=ABOUT_THE_ONE, rule=rule)
    assert free.record["branches_of_drawn_vessels"] > 30
    barred = grown(drawn, box=ABOUT_THE_ONE, rule=rule, allowed=beyond_the_strip)
    assert barred.record["branches_of_drawn_vessels"] == len(barred.x) == 0


def test_a_branch_turns_away_from_the_nearer_side() -> None:
    """The end of an artery goes on along a vein that lies 40 um beside it. Without the turn
    away from what is near (``room`` 0) it runs straight; with it the way bends off to the
    free side, and it does so from the 28 um on from which a branch looks about."""
    drawn = drawn_by_hand(
        (
            (ARTERY, 0.004, ((0.0, 0.05), (-0.5, 0.05))),
            (VEIN, 0.010, ((-0.5, 0.0), (1.0, 0.0))),
        )
    )
    changed = dict(ENDS_ALONE, wind=0.0, back=0.0, even=0, even_long=0, run_low=0.5)
    changed.update(run_high=0.5, clear_short=0.0, clear_long=0.0)
    ways = []
    for room in (0.0, 0.0605):
        forest = grown(drawn, rule=numbers(**changed, room=room))
        on = forest.vtype == ARTERY
        ways.append(forest.y[on])
    straight, bent = ways
    assert np.array_equal(straight, np.full(len(straight), 0.05)) and len(straight) > 40
    assert np.array_equal(bent[:4], straight[:4]) and (np.diff(bent[3:]) > 0.0).all()
    assert bent.max() > 0.1


def test_the_branches_are_laid_class_after_class_and_step_after_step() -> None:
    """The rows of a forest stand in the order in which its nodes were laid, and nothing
    about the rows of the drawn vessels enters it. The branches of the longest class run
    first: a class ends at 0.7 of the longest of its lengths, and the first begins at
    ``longest``. Those of one class run at the same time, a step of each after the other in
    the order of their names, and a planned length is shared out by its power law: about as
    many branches are shorter as the law says."""
    rule = numbers(**ONE_BRANCH_A_TREE, run_low=0.0, run_high=0.001)
    drawn = alone(0.010)
    lengths: list[float] = []
    for key in KEYS:
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        order = np.empty(len(forest.x), dtype=object)
        for _, _, name in ports_on_the_sides(drawn, rule, key)[0]:
            most = rule.per_lumen * 2.0 * 0.010
            long = planned(rule, most, one(tissue.hash01(name, WAY, LENGTH)))
            lengths.append(long)
            of_class, low = 0, 0.7 * rule.longest
            while long <= low:
                of_class, low = of_class + 1, 0.7 * low
            for number, row in enumerate(nodes_of(forest, name).tolist()):
                order[row] = (of_class, number, int(name))
        assert order.tolist() == sorted(order.tolist())
        assert {of_class for of_class, _, _ in order} == {0, 1, 2, 3}
    power = 1.0 - rule.power
    law = (rule.shortest**power - 0.1**power) / (rule.shortest**power - rule.longest**power)
    assert (np.array(lengths) < 0.1).mean() == pytest.approx(law, abs=0.08)


##############################################
# The forest of the made-up tissue           #
##############################################


def test_a_forest_is_made_of_trees_that_stand_where_they_may(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """Every node of a forest stands in the box and where the mask allows; a parent stands
    before its children, in their tree and of their kind; a tree has one first node and the
    kind of its port, and the port is the drawn node that it is said to be. As they are
    laid the pieces are a step long, but that the first of a tree at the side of a vessel
    begins on the axis of the vessel and holds its lumen radius and 1 um as well; evened,
    most are shorter. The arrays are closed to writing."""
    n, trees = len(forest.x), len(forest.port_x)
    assert n > 5000 and trees > 100
    for entry in PER_NODE:
        assert getattr(forest, entry).shape == (n,), entry
    for entry in PER_TREE + ("port_node",):
        assert getattr(forest, entry).shape == (trees,), entry
    assert forest.thinned.shape == drawn["radius"].shape
    for entry in ("x", "y", "along", "beyond", "lumen", "port_x", "port_y", "thinned"):
        assert getattr(forest, entry).dtype == np.float64, entry
    for entry in ("parent", "vtype", "generation", "tree", "port_vtype", "port_node"):
        assert getattr(forest, entry).dtype == np.int64, entry
    assert forest.name.dtype == np.uint64
    assert forest.arriving.dtype == forest.port_tip.dtype == bool
    for entry in PER_NODE + PER_TREE + ("port_node", "rim", "tips", "thinned"):
        with pytest.raises(ValueError, match="read-only"):
            getattr(forest, entry)[0] = 0

    x0, x1, y0, y1 = BOX
    assert ((forest.x > x0) & (forest.x < x1) & (forest.y > y0) & (forest.y < y1)).all()
    assert outside_the_centre(forest.x, forest.y).all()
    # the border, the centre and the disc are in the way of the trees
    assert forest.x.min() < x0 + 0.02 and forest.y.max() > y1 - 0.02
    from_the_disc = np.hypot(forest.x - BARRED[0], forest.y - BARRED[1]) - BARRED[2]
    assert 0.0 < from_the_disc.min() < 0.02
    # and trees would stand in the disc if they might
    free = forest_of_the_tests(allowed=outside_the_centre_alone)
    assert (np.hypot(free.x - BARRED[0], free.y - BARRED[1]) < BARRED[2]).sum() > 20

    child = np.flatnonzero(forest.parent >= 0)
    first = np.flatnonzero(forest.parent < 0)
    assert (forest.parent[child] < child).all()
    assert (forest.tree[forest.parent[child]] == forest.tree[child]).all()
    assert np.array_equal(forest.tree[first], np.arange(trees))
    assert (forest.vtype == forest.port_vtype[forest.tree]).all()
    assert np.array_equal(forest.port_x, drawn["x"][forest.port_node])
    assert np.array_equal(forest.port_y, drawn["y"][forest.port_node])
    assert np.array_equal(forest.port_vtype, drawn["vtype"][forest.port_node])
    assert len(np.unique(forest.name)) == n

    laid = forest_of_the_tests(rule=numbers(even=0, even_long=0))
    assert np.array_equal(laid.name, forest.name)
    assert np.array_equal(laid.parent, forest.parent)
    from_x, from_y = begins(laid)
    long = np.hypot(laid.x - from_x, laid.y - from_y)
    np.testing.assert_allclose(long[child], 0.008, rtol=0, atol=1e-12)
    np.testing.assert_allclose(long[first[forest.port_tip]], 0.008, rtol=0, atol=1e-12)
    at_a_side = ~forest.port_tip
    out = long[first] - drawn["radius"][forest.port_node]
    assert (out[at_a_side] <= 0.009 + 1e-12).all() and (out[at_a_side] > 0.008).all()
    from_x, from_y = begins(forest)
    long = np.hypot(forest.x - from_x, forest.y - from_y)
    assert (long[child] <= 0.008 + 1e-12).mean() > 0.95 and long[child].max() < 0.016

    record = forest.record
    assert (record["trees"], record["tree_nodes"]) == (trees, n)
    assert record["arrivals"] == len(forest.tips)
    assert record["ends_that_go_on"] == int((forest.generation[first] == 0).sum())
    filling, covering = (
        record[f"branches_of_the_{what}"] for what in ("filling", "covering")
    )
    assert filling > 30 and covering > 1
    assert record["arms_of_the_filling"] == 2 * (filling + covering)
    assert record["branches_of_drawn_vessels"] > 30
    assert record["branches"] > trees
    # the first two generations stand on drawn vessels, and the last is that of the rule; a
    # branch of the covering is of the first and can hang on one of a later generation
    assert set(forest.generation[first].tolist()) == {0, 1}
    of_child, of_parent = forest.generation[child], forest.generation[forest.parent[child]]
    assert ((of_child == of_parent) | (of_child == of_parent + 1) | (of_child == 1)).all()
    assert forest.generation.max() == numbers().generations == 2


def outside_the_centre_alone(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """The mask of the made-up tissue without the disc in which nothing may stand."""
    dx, dy = px - CENTRE[0], py - CENTRE[1]
    return np.hypot(dx, dy) >= radius_of_the_centre(np.arctan2(dy, dx))


@pytest.mark.parametrize("farthest", (0.25, 0.5))
def test_no_node_of_a_tree_lies_farther_from_its_port_than_farthest(farthest: float) -> None:
    """In a straight line, whatever way the tree takes: a branch that would come farther from
    the drawn node that its tree leaves than ``farthest`` ends there, one of the filling and
    a vessel on its way to the centre among them. Many trees reach nearly as far, and with a
    short reach the end that lies 0.34 mm from the outline no longer comes to it."""
    forest = forest_of_the_tests(rule=numbers(farthest=farthest))
    port_x, port_y = forest.port_x[forest.tree], forest.port_y[forest.tree]
    away = np.hypot(forest.x - port_x, forest.y - port_y)
    assert away.max() <= farthest + 1e-12
    reached = np.unique(forest.tree[away > farthest - 0.02])
    assert len(reached) > 5
    arrives = forest.port_tip & forest.arriving[forest.parent < 0]
    assert (0.95 in forest.port_x[arrives].tolist()) == (farthest > 0.34)
    assert forest.arriving.any()


def test_how_far_along_its_tree_a_node_lies_and_how_much_tree_beyond_it(
    forest: side_trees.Forest,
) -> None:
    """``along`` is a step for every piece from the port of a tree to a node, and
    ``beyond`` a step for every piece that hangs on the node, with the piece that ends at
    it: counted node by node, as a parent stands before its children."""
    above = forest.parent.tolist()
    pieces, hang = [1] * len(above), [1] * len(above)
    for node, over in enumerate(above):
        if over >= 0:
            pieces[node] = pieces[over] + 1
    for node in range(len(above) - 1, -1, -1):
        if above[node] >= 0:
            hang[above[node]] += hang[node]
    step = numbers().step
    np.testing.assert_allclose(forest.along, step * np.array(pieces), rtol=1e-12, atol=0)
    np.testing.assert_allclose(forest.beyond, step * np.array(hang), rtol=1e-12, atol=0)
    assert forest.along.max() > 0.6 and forest.beyond.max() > 1.0


def thinned_by_hand(
    drawn: Drawn, rule: side_trees.Rule, goes_on: dict[int, float], box: Box = BOX
) -> np.ndarray:
    """The radius of every drawn node with the vessels thinned towards their ends, counted on
    the way from every node back to its root. What goes on from a node begins with the lumen
    that ``goes_on`` has for it (mm), and where nothing does a vessel is as wide as a branch
    at its end; on the way back from there it is wider by ``thin`` for every mm, of several
    ways the widest counts, and no node is wider than it was. A vessel that comes from the
    border of the box or from outside it does not end there."""
    count = len(drawn["x"])
    above = np.full(count, -1)
    above[drawn["a"]] = drawn["b"]
    long = np.hypot(drawn["x"] - drawn["x"][above], drawn["y"] - drawn["y"][above])
    lumen = np.zeros(count)
    for node, at in enumerate(zip(drawn["x"].tolist(), drawn["y"].tolist())):
        inside = box[0] < at[0] < box[1] and box[2] < at[1] < box[3]
        wide = max(rule.end_lumen * LUMEN, goes_on.get(node, 0.0)) if inside else math.inf
        while node >= 0:
            lumen[node] = max(lumen[node], wide)
            wide, node = wide + rule.thin * long[node], above[node]
    return np.minimum(drawn["radius"], 0.5 * lumen)


@pytest.mark.parametrize("law, thin", ((2.8, 0.0379), (3.0, 0.0)))
def test_the_lumens_follow_from_the_tree_beyond_every_place(
    law: float, thin: float, drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The lumen of every piece, counted again node by node. It is that of a capillary times
    ``end_lumen`` up to ``beyond`` mm of tree beyond the piece and goes from there as that
    length to the power 1 / ``law``, no wider than ``widest`` capillary lumens, nor than
    ``rim_lumen`` of them and ``rim_slope`` more for every mm from the outline. A vessel on
    its way to the centre has at least ``rim_lumen`` of them at the outline, ``rim_lumen_out``
    from ``rim_over`` mm before it, and a share of the difference between.

    The end of a drawn vessel that goes on begins with the lumen of that vessel, where that is
    the wider, and comes to the law over ``ease`` mm, but the outline holds it as every other,
    and it is wider than a branch at its end by no more than ``thin`` for every mm of the
    longest way on. The drawn vessel is thinned from there up (``thinned_by_hand``), and a
    branch at a side has at most ``of_wall`` of what it is there. No piece is wider than the
    one before it, nor the first than the vessel, and none is thinner than ``end_lumen``. With
    ``thin`` 0 the drawn vessels are as wide as they were."""
    rule = numbers(law=law, thin=thin)
    forest = forest if rule == numbers() else forest_of_the_tests(rule=rule)
    parent, foot = forest.parent.tolist(), forest.port_node[forest.tree]
    of_vessel = 2.0 * drawn["radius"][foot]
    nearest = from_the_outline(forest.x, forest.y)
    goes_on, thinnest = of_an_end_that_goes_on(forest), rule.end_lumen * LUMEN
    # the longest way on from every piece, with the piece
    way = [rule.step] * len(parent)
    for node in range(len(parent) - 1, -1, -1):
        if parent[node] >= 0:
            way[parent[node]] = max(way[parent[node]], way[node] + rule.step)

    by_law = thinnest * np.maximum(forest.beyond / rule.beyond, 1.0) ** (1.0 / rule.law)
    wide = np.minimum(by_law, rule.widest * LUMEN)
    near_the_centre = rule.rim_lumen * LUMEN + rule.rim_slope * nearest
    said = {
        "law": thinnest < by_law,
        "widest": wide < by_law,
        "slope": near_the_centre < wide,
    }
    wide = np.minimum(wide, near_the_centre)
    share = np.minimum(nearest / rule.rim_over, 1.0)
    least = (1.0 - share) * rule.rim_lumen + share * rule.rim_lumen_out
    said["centre"] = forest.arriving & (wide < least * LUMEN)
    wide = np.where(said["centre"], least * LUMEN, wide)
    share = np.maximum(1.0 - forest.along / rule.ease, 0.0)
    of_an_end = wide + share * np.maximum(of_vessel - wide, 0.0)
    said["end"] = goes_on & (wide < of_an_end)
    said["end at the centre"] = goes_on & (near_the_centre < of_an_end)
    of_an_end = np.minimum(of_an_end, near_the_centre)
    if thin:
        by_the_way = thinnest + rule.thin * np.array(way)
        said["thin"] = goes_on & (by_the_way < of_an_end)
        of_an_end = np.minimum(of_an_end, by_the_way)

    begins: dict[int, float] = {}
    for node in np.flatnonzero((forest.parent < 0) & (goes_on | forest.arriving)).tolist():
        lumen_there = min(of_an_end[node], of_vessel[node])
        begins[foot[node]] = max(begins.get(foot[node], 0.0), lumen_there)
    thinner = thinned_by_hand(drawn, rule, begins) if thin else drawn["radius"]
    np.testing.assert_allclose(forest.thinned, thinner, rtol=1e-12, atol=0)
    assert forest.record["drawn_nodes_thinner"] == (thinner < drawn["radius"]).sum()
    assert np.array_equal(forest.thinned, drawn["radius"]) == (thin == 0.0)

    wall = 2.0 * thinner[foot]
    said["wall"] = ~goes_on & (rule.of_wall * wall < wide)
    wide = np.where(goes_on, of_an_end, np.minimum(wide, rule.of_wall * wall))
    lumen: list[float] = []
    for node, above in enumerate(parent):
        lumen.append(min(wide[node], lumen[above] if above >= 0 else wall[node]))
    said["held"] = np.array(lumen) < wide
    expected = np.maximum(np.array(lumen), thinnest)
    np.testing.assert_allclose(forest.lumen, expected, rtol=1e-9, atol=0)
    counts = {what: int(where.sum()) for what, where in said.items()}
    assert min(counts.values()) > 20, counts
    child = np.flatnonzero(forest.parent >= 0)
    assert (forest.lumen[child] <= forest.lumen[forest.parent[child]]).all()


def of_an_end_that_goes_on(forest: side_trees.Forest) -> np.ndarray:
    """Which nodes lie on the branch by which the end of a drawn vessel goes on, and not on
    one that hangs on it. A branch that hangs is of a later generation, but where it goes to
    the centre from a vessel that goes there: such a vessel is laid at one time, node after
    node, so its nodes stand in rows that follow each other."""
    goes_on: list[bool] = []
    for node, above in enumerate(forest.parent.tolist()):
        if above < 0:
            goes_on.append(bool(forest.port_tip[forest.tree[node]]))
        else:
            same = forest.generation[node] == forest.generation[above]
            follows = above == node - 1 or not forest.arriving[node]
            goes_on.append(goes_on[above] and bool(same and follows))
    return np.array(goes_on)


##############################################
# The filling and the covering               #
##############################################

# An artery and a vein along which the filling is counted, 0.9 mm apart from axis to axis, in
# a box that reaches a free place of 0.9 mm beyond either.
BESIDE_EACH_OTHER: tuple[Vessel, ...] = (
    (ARTERY, 0.012, ((-0.3, 0.1), (3.3, 0.2))),
    (VEIN, 0.014, ((-0.3, 1.0), (3.3, 1.1))),
)
ABOUT_THE_TWO: Box = (0.0, 3.0, -0.8, 2.0)
# The filling by itself, as it is laid: no vessel sends another branch, and no branch of the
# filling sends one.
FILLING_ALONE = dict(
    ENDS_ALONE, fill_long=1.61, of_host=0.0, run_low=0.0, run_high=0.001, farthest=5.0
)
# The same with branches of one class alone, a few along a whole vessel.
A_FEW_BRANCHES = dict(
    FILLING_ALONE, fill_long=0.5, fill_short=0.4, fill_every=4.0, even=0, even_long=0
)


@dataclasses.dataclass(frozen=True)
class PortOfTheFilling:
    """Where a branch of the filling may leave a straight vessel: the number of its class,
    the shortest length of that class, the node and the side of the vessel, the name of the
    branch, its planned length, the angle at which it leaves, and whether it may come up to a
    wall of the other kind."""

    of_class: int
    least: float
    node: int
    side: int
    name: np.uint64
    long: float
    angle: float
    reaches: bool


def ports_of_the_filling(
    vessel: Drawn, rule: side_trees.Rule, key: np.uint64
) -> list[PortOfTheFilling]:
    """The ports of the filling along one straight vessel, class after class of planned
    lengths, from ``fill_long`` down to ``fill_short`` by the ratio of the rule. On either
    side one lies anywhere in every stretch of ``fill_every`` times the longest length of
    the class, counted from the root. A length is drawn between the shortest and the longest
    of the class, and a vessel sends no class of which the shortest is longer than
    ``fill_per_lumen`` of its lumens. ``fill_reach`` is the share of the branches that may
    come up to a wall. A branch leaves at a bend near its place, if it looks for one
    (``where_it_bends``)."""
    x, y, root = vessel["x"], vessel["y"], len(vessel["x"]) - 1
    cells = tissue.cell_names(x[root:], y[root:])
    path = tissue.hash_u64(key, PORT, *cells, vessel["vtype"][root], 31)[0]
    course = np.column_stack([x[::-1], y[::-1]])
    way = np.hypot(*np.diff(course, axis=0).T)
    far = np.concatenate([[0.0], np.cumsum(way)])
    most = rule.fill_per_lumen * 2.0 * float(vessel["radius"][root])
    ports, high, number = [], rule.fill_long, 0
    while high > 1.001 * rule.fill_short:
        low = max(high * rule.fill_ratio, rule.fill_short)
        every = rule.fill_every * high
        for side in (1, -1):
            for stretch in range(int(far[-1] / every) + 1):
                place = tissue.hash01(path, PORT, side + 2, stretch, 40 + number)
                at = (stretch + one(place)) * every
                if at >= far[-1] or most < low:
                    continue
                name = tissue.hash_u64(path, CHILD, side + 2, stretch, 60 + number)[()]
                share = one(tissue.hash01(name, WAY, LENGTH))
                angle = rule.fill_leave
                angle += rule.leave_sd * one(tissue.hash_normal(name, WAY, LEAVES))
                ports.append(
                    PortOfTheFilling(
                        of_class=number,
                        least=low,
                        node=root - where_it_bends(course, far, at, side, rule.bend_within),
                        side=side,
                        name=name,
                        long=min(low * (high / low) ** share, max(most, low)),
                        angle=math.radians(min(max(angle, 24.0), 90.0)),
                        reaches=one(tissue.hash01(name, WAY, REACHES)) < rule.fill_reach,
                    )
                )
        high, number = low, number + 1
    return ports


@pytest.mark.parametrize("curve", (0.16, 0.0))
def test_a_branch_of_the_filling_turns_into_the_open(curve: float) -> None:
    """Branches of the filling of a vessel that stands alone, without winding and without a
    way back to their first direction. Each looks to its two sides and turns towards the
    wider one, away from its vessel, step by step on the tightest curve that it may take, or
    faster where none holds it, until it runs nearly square to the vessel, and straight on
    from there. It ends as long as it was planned, and the share ``fill_reach`` of them 1.6
    times as long."""
    rule = numbers(**A_FEW_BRANCHES, wind=0.0, back=0.0, leave_sd=0.0, curve_long=curve)
    drawn = alone(0.012)
    along = math.atan2(0.2 - 1.3, 0.1 - 4.9)
    counts = {True: 0, False: 0}
    for key in KEYS:
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        for port in ports_of_the_filling(drawn, rule, key):
            rows = nodes_of(forest, port.name)
            counts[port.reaches] += 1
            long = port.long * (1.6 if port.reaches else 1.0)
            assert len(rows) == math.ceil(long / rule.step)
            pieces = np.diff(np.column_stack([forest.x[rows], forest.y[rows]]), axis=0)
            heading = np.array(
                [
                    math.degrees(port.side * wrapped(math.atan2(y, x) - along))
                    for x, y in pieces.tolist()
                ]
            )
            # the first piece that is seen here comes after two steps on the curve
            on_the_curve = rule.fill_leave + math.degrees(0.05) * np.arange(2, 10)
            if curve:
                np.testing.assert_allclose(heading[:8], on_the_curve, rtol=0, atol=1e-9)
            else:
                assert (heading[:8] > on_the_curve + 5.0).all()
            assert (np.diff(heading) > -1e-9).all() and 80.0 < heading[-1] < 90.0
            assert np.abs(np.diff(heading[25:])).max() < 1e-9
    assert min(counts.values()) > 5


@pytest.mark.parametrize("reach", (1.0, 0.0))
def test_how_near_the_filling_comes_to_a_wall_of_the_other_kind(reach: float) -> None:
    """Branches of the filling, planned 0.4 to 0.5 mm long, of an artery and of a vein that
    lie 0.3 mm beside each other. Where ``fill_reach`` lets all of them come up to a wall of
    the other kind, many do, and end no more than a step before a strip of 10 um beyond it.
    They run as if the other vessel were not there, until a place at which they look to
    their sides lies in that strip, which is less than 0.065 mm from the wall. Where it lets
    none, they turn away from it farther off and keep ``fill_apart`` of their planned length
    over ``fill_same`` from it. The distances are read to half a cell of a raster."""
    pair: tuple[Vessel, ...] = (
        (ARTERY, 0.012, ((-0.3, 0.5), (3.3, 0.6))),
        (VEIN, 0.014, ((-0.3, 0.8), (3.3, 0.9))),
    )
    rule = numbers(**dict(A_FEW_BRANCHES, fill_every=1.0, fill_reach=reach))
    strip = 0.010 if reach else rule.fill_apart * 0.4 / rule.fill_same - 0.003
    ends: list[float] = []
    turns_away: list[float] = []
    for key in KEYS:
        told = dict(key=key, box=(0.0, 3.0, 0.0, 1.4), rule=rule)
        both = grown(drawn_by_hand(pair), **told)
        for vessel, other in (pair, pair[::-1]):
            single = drawn_by_hand((vessel,))
            by_itself = grown(single, **told)
            for port in ports_of_the_filling(single, rule, key):
                rows, free = nodes_of(both, port.name), nodes_of(by_itself, port.name)
                if not len(rows):
                    continue
                x, y = both.x[rows], both.y[rows]
                beyond = from_the_axes(x, y, drawn_by_hand((other,)))
                ends.append(float(beyond[-1]))
                free = free[: len(rows)]
                off = by_itself.x[free] != x[: len(free)]
                off |= by_itself.y[free] != y[: len(free)]
                if off.any():
                    turns_away.append(float(beyond[int(off.argmax()) - 1]))
    ends.sort()
    assert strip - 0.005 < ends[0] and ends[10] < strip + rule.step + 0.005
    assert (max(turns_away) < 0.065) if reach else (max(turns_away) > 0.10)


def test_a_branch_of_the_filling_parts_into_two_at_its_end() -> None:
    """At its end every branch of the filling parts: two branches of the power law and of the
    second generation hang on its last node and leave to either side of the direction in
    which it came there, at angles between ``fork_deg_low`` and ``fork_deg_high``, each
    planned 0.6 to 1.4 of ``fill_fan`` long. Counted again node by node, and nothing else
    stands. With ``fill_fan`` 0 a branch does not part, and neither does it where the first
    generation is the last."""
    changed = dict(A_FEW_BRANCHES, generations=2, every_branch=1e3, room=0.0)
    changed.update(clear_short=0.0, clear_long=0.0)
    rule, drawn, hosts = numbers(**changed), alone(0.012), 0
    for key in KEYS:
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        found, nodes = np.column_stack([forest.x, forest.y]), 0
        for port in ports_of_the_filling(drawn, rule, key):
            rows = nodes_of(forest, port.name)
            if not len(rows):
                continue
            assert set(forest.generation[rows].tolist()) == {1}
            before, last = found[rows[-2:]].tolist()
            heading = math.atan2(last[1] - before[1], last[0] - before[0])
            hosts, nodes = hosts + 1, nodes + len(rows)
            for sign in (1, -1):
                arm = tissue.hash_u64(port.name, CHILD, PARTS, sign + 2)[()]
                share = one(tissue.hash01(arm, WAY, ARM_ANGLE))
                angle = (1.0 - share) * rule.fork_deg_low + share * rule.fork_deg_high
                long = rule.fill_fan * (0.6 + 0.8 * one(tissue.hash01(arm, WAY, ARM_LENGTH)))
                way = way_in_the_open(
                    rule, arm, long, tuple(last), heading + sign * math.radians(angle)
                )
                of_arm = nodes_of(forest, arm)
                np.testing.assert_allclose(found[of_arm], way.places, rtol=0, atol=1e-9)
                assert forest.parent[of_arm[0]] == rows[-1]
                assert set(forest.generation[of_arm].tolist()) == {2}
                nodes += len(of_arm)
        assert nodes == len(forest.x) and forest.record["arms_of_the_filling"] == 2 * len(
            forest.port_x
        )
    assert hosts > 20
    for none in (dict(changed, fill_fan=0.0), dict(changed, generations=1)):
        forest = grown(drawn, box=ABOUT_THE_ONE, rule=numbers(**none))
        assert forest.record["arms_of_the_filling"] == 0 < len(forest.x)
        assert set(forest.generation.tolist()) == {1}


def test_no_arm_of_the_filling_waits_for_ever() -> None:
    """The branches of the power law run class after class of planned length, each down to 0.7
    of the one before, and the last class takes all that still wait: here it would else end at
    96 um. Arms of the filling that are planned 60 to 140 um long all stand, those that are
    shorter than that among them."""
    changed = dict(A_FEW_BRANCHES, generations=2, every_branch=1e3)
    changed.update(shortest=0.10, longest=0.40, fill_fan=0.10)
    rule, drawn, planned = numbers(**changed), alone(0.012), []
    for key in KEYS:
        forest = grown(drawn, key=key, box=ABOUT_THE_ONE, rule=rule)
        for port in ports_of_the_filling(drawn, rule, key):
            if not len(nodes_of(forest, port.name)):
                continue
            for sign in (1, -1):
                arm = tissue.hash_u64(port.name, CHILD, PARTS, sign + 2)[()]
                assert len(nodes_of(forest, arm)) > 0
                planned.append(0.06 + 0.08 * one(tissue.hash01(arm, WAY, ARM_LENGTH)))
    assert len(planned) > 40 and sum(long < 0.096 for long in planned) > 10


def test_the_filling_runs_into_the_free_places_between_the_vessels() -> None:
    """The filling between two vessels, as it is laid, each branch known by its name. All
    that stands left one of the ports at its angle, is no longer than it was planned and
    holds at least ``fill_least`` of the shortest length of its class: of a branch that
    ended before, nothing is left. No piece points farther than ``fill_turn`` from the
    direction in which its branch left, nor turns farther from the one before it than on a
    curve of the radius ``curve_long``.

    A branch keeps ``fill_apart`` of its planned length from the vessels that stood when its
    class began, drawn ones and branches of the classes before: ``fill_same`` times that
    from its own kind and the length over ``fill_same`` from the other, each to the size of
    a cell of the raster, and near its beginning no more than 0.38 of its way so far. Many
    nodes lie as near as they may. The share ``fill_reach`` of the branches keeps nothing
    from the other kind but 10 um from the walls, and may become 1.6 times as long as it was
    planned.

    From every place to which another branch of its own class had come, of whatever kind, it
    keeps ``fill_apart`` of its planned length as well, near its beginning no more than half
    of its way so far; from 30 um on, and to the last digit. What was laid since the last
    fourth step is not looked at."""
    rule = numbers(**FILLING_ALONE, even=0, even_long=0, fill_turn=50.0)
    both = drawn_by_hand(BESIDE_EACH_OTHER)
    single = [drawn_by_hand((vessel,)) for vessel in BESIDE_EACH_OTHER]
    along = math.atan2(-0.1, -3.6)
    most, of_a_step = math.radians(rule.fill_turn), rule.step / rule.curve_long
    classes = set()
    said = dict.fromkeys(("same", "other", "nearer", "longer", "turned", "in the curve"), 0)
    said["beside"] = 0
    for key in KEYS:
        forest = grown(both, key=key, box=ABOUT_THE_TWO, rule=rule)
        n = len(forest.x)
        of_class, keeps, way = np.full(n, -1), np.empty(n), np.empty(n)
        reaches = np.zeros(n, dtype=bool)
        for vessel, before in zip(single, (0, len(single[0]["x"]))):
            for port in ports_of_the_filling(vessel, rule, key):
                rows = nodes_of(forest, port.name)
                if not len(rows):
                    continue
                classes.add(port.of_class)
                assert forest.port_node[forest.tree[rows[0]]] == before + port.node
                farthest = port.long * (1.6 if port.reaches else 1.0)
                assert len(rows) * rule.step < farthest + rule.step
                assert len(rows) * rule.step >= rule.fill_least * port.least - 1e-12
                said["longer"] += len(rows) * rule.step > port.long + rule.step
                of_class[rows], reaches[rows] = port.of_class, port.reaches
                keeps[rows] = rule.fill_apart * port.long
                way[rows] = rule.step * np.arange(len(rows))
                pieces = np.diff(np.column_stack([forest.x[rows], forest.y[rows]]), axis=0)
                heading = np.arctan2(pieces[:, 1], pieces[:, 0])
                left = along + port.side * port.angle
                off = np.array([abs(wrapped(angle - left)) for angle in heading.tolist()])
                turn = np.array([abs(wrapped(angle)) for angle in np.diff(heading).tolist()])
                assert off.max() <= most + 1e-9 and turn.max() <= of_a_step + 1e-9
                said["turned"] += int((off > most - 1e-9).sum())
                said["in the curve"] += int((turn > of_a_step - 1e-9).sum())
        assert (of_class >= 0).all() and n > 3000
        assert len(forest.port_x) == forest.record["branches_of_the_filling"] > 40

        need = np.minimum(keeps, 0.38 * way) - 0.003
        for node in np.flatnonzero(way > 0.0).tolist():
            at = (forest.x[node : node + 1], forest.y[node : node + 1])
            # those that run with it: no branch of the filling has one of its own class
            seen = 4 * (round(way[node] / rule.step) // 4) * rule.step
            beside = (of_class == of_class[node]) & (way < seen - 1e-9)
            beside &= forest.tree != forest.tree[node]
            away = np.hypot(forest.x[beside] - at[0], forest.y[beside] - at[1])
            room = away.min(initial=9.0) - min(keeps[node], 0.5 * way[node])
            assert room > -1e-9 or way[node] < 0.03 - 1e-9
            said["beside"] += room < 0.02
            stood = of_class < of_class[node]
            for what, vtype in (
                ("same", forest.vtype[node]),
                ("other", 3 - forest.vtype[node]),
            ):
                pieces = both["vtype"][both["a"]] == vtype
                of_kind = {**both, "a": both["a"][pieces], "b": both["b"][pieces]}
                trees = stood & (forest.vtype == vtype)
                away = np.hypot(forest.x[trees] - at[0], forest.y[trees] - at[1])
                # a tree counts with a radius of 5 um
                room = min(from_the_axes(*at, of_kind)[0], away.min(initial=9.0) - 0.005)
                times = rule.fill_same if what == "same" else 1.0 / rule.fill_same
                if what == "other" and reaches[node]:
                    assert room > 0.010 - 0.010
                    said["nearer"] += room < times * need[node] - 0.010
                    continue
                assert room > times * need[node] - 0.010, what
                said[what] += room < times * need[node] + 0.010
    assert classes == {0, 1, 2, 3, 4} and said["same"] > 100 and said["other"] > 5
    assert said["nearer"] > 100 and said["longer"] > 5 and said["beside"] > 50
    assert said["turned"] > 100 and said["in the curve"] > 1000


@pytest.mark.parametrize("farthest", (0.15, 0.195, 0.25))
def test_a_place_that_is_far_from_every_vessel_is_covered(farthest: float) -> None:
    """Between an artery and a vein that lie 1.1 mm apart the covering alone, in as many
    rounds as it may have, leaves no place farther from every vessel than ``fill_farthest``,
    but for the 21 um by which a place can lie beside the nearest one that is asked: of a
    raster of 10 um that is every third cell of a row and of a column. A place at the border
    of the box can stay as it is, since no branch steps out of the box. One round is not
    enough, and no round and a distance of 0 cover nothing."""
    drawn = drawn_by_hand(
        ((ARTERY, 0.012, ((-0.3, 0.1), (2.3, 0.2))), (VEIN, 0.014, ((-0.3, 1.2), (2.3, 1.3))))
    )
    box = (0.0, 2.0, 0.0, 1.4)
    changed = dict(ENDS_ALONE, farthest=2.0, fill_farthest=farthest)
    x, y = np.meshgrid(np.arange(0.105, 1.9, 0.01), np.arange(0.105, 1.3, 0.01))
    x, y = x.ravel(), y.ravel()
    rows = np.array_split(np.arange(len(x)), 40)
    wall = np.concatenate([from_the_axes(x[some], y[some], drawn) for some in rows])
    assert wall.max() > 0.5

    def farthest_place(rounds: int, key: np.uint64) -> float:
        rule = numbers(**changed, fill_rounds=rounds)
        forest = grown(drawn, key=key, box=box, rule=rule)
        assert forest.record["branches_of_the_covering"] == forest.record["branches"] > 1
        tree = cKDTree(np.column_stack([forest.x, forest.y]))
        away = np.minimum(wall, tree.query(np.column_stack([x, y]))[0])
        return float(away.max())

    for key in KEYS[:3]:
        assert farthest_place(100, key) < farthest + 0.021 + 0.005
        assert farthest_place(1, key) > farthest + 0.05
    for nothing in (dict(changed, fill_rounds=0), dict(changed, fill_farthest=0.0)):
        forest = grown(drawn, box=box, rule=numbers(**nothing))
        assert len(forest.x) == 0 and forest.record["branches_of_the_covering"] == 0


@pytest.mark.parametrize("beside, kind", ((0.75, VEIN), (1.30, ARTERY)))
def test_the_branch_of_the_covering_comes_from_the_kind_that_is_farther_away(
    beside: float, kind: int
) -> None:
    """One place lies 0.7 mm from an artery below it, from one above it and from one to its
    left, and farther from a vein to its right. The branch that covers it in the first round
    comes from the vein, but from an artery where the vein is more than 1.2 mm away, and
    ends about 0.1 mm from it. How many of the filling may come up to a wall has no say in
    it."""
    drawn = drawn_by_hand(
        (
            (ARTERY, 0.010, ((-1.0, 0.0), (2.0, 0.0))),
            (ARTERY, 0.010, ((-1.0, 1.4), (2.0, 1.4))),
            (ARTERY, 0.010, ((-0.7, -0.503), (-0.7, 2.0))),
            (VEIN, 0.010, ((beside, -0.503), (beside, 2.0))),
        )
    )
    rule = numbers(**dict(ENDS_ALONE, fill_farthest=0.5), fill_rounds=1, farthest=2.0)
    box = (-0.72, beside + 0.02, -0.02, 1.42)
    for key in KEYS:
        forest = grown(drawn, key=key, box=box, rule=rule)
        assert forest.record["branches_of_the_covering"] == forest.record["branches"] == 1
        assert set(forest.vtype.tolist()) == {kind}
        assert np.hypot(forest.x, forest.y - 0.7).min() < 0.15
        for share in (0.0, 1.0):
            others = dataclasses.replace(rule, fill_reach=share)
            again = grown(drawn, key=key, box=box, rule=others)
            assert digest(again) == digest(forest)


def test_the_defaults_of_the_rule_grow_such_a_forest_as_well(drawn: Drawn) -> None:
    """The numbers of the module itself, which are those of a field and are set there anew
    from time to time, on the made-up tissue: what holds of every forest holds of this one,
    and all of its parts are there. Without a rule these numbers are taken."""
    forest = forest_of_the_tests(rule=None)
    rule = side_trees.Rule()
    assert digest(forest) == digest(forest_of_the_tests(rule=rule)) and len(forest.x) > 2000
    assert outside_the_centre(forest.x, forest.y).all()
    child = np.flatnonzero(forest.parent >= 0)
    assert (forest.parent[child] < child).all()
    assert (forest.lumen[child] <= forest.lumen[forest.parent[child]]).all()
    assert forest.lumen.min() >= rule.end_lumen * LUMEN * (1 - 1e-12)
    away = np.hypot(
        forest.x - forest.port_x[forest.tree], forest.y - forest.port_y[forest.tree]
    )
    assert away.max() <= rule.farthest and forest.generation.max() <= max(rule.generations, 1)
    assert len(np.unique(forest.name)) > 0.99 * len(forest.x)
    for what in ("arrivals", "branches_of_the_filling", "branches_of_drawn_vessels"):
        assert forest.record[what] > 2, what


@pytest.mark.parametrize("last", (1, 2, 3))
def test_a_branch_of_the_last_generation_sends_none_and_does_not_fork(last: int) -> None:
    """The generations of a forest end with that of the rule: a branch of the last one sends
    no branch and has no arms, whether it leaves a drawn vessel or belongs to the filling, to
    the covering or to a vessel on its way to the centre, all of which are of the first."""
    forest = forest_of_the_tests(rule=numbers(generations=last))
    assert forest.generation.max() == last
    for what in ("arrivals", "branches_of_the_filling", "branches_of_drawn_vessels"):
        assert forest.record[what] > 5, what


##############################################
# The centre                                 #
##############################################

# A centre by itself: a circle of 0.25 mm about the origin, as 480 points.
CIRCLE = 0.25
ABOUT_THE_CIRCLE: Box = (-1.5, 1.5, -1.2, 1.2)


def the_circle() -> np.ndarray:
    turn = np.arange(480) * (math.pi / 240)
    return np.round(CIRCLE * np.column_stack([np.cos(turn), np.sin(turn)]), 6)


def outside_the_circle(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.hypot(px, py) >= CIRCLE


def about_the_circle(drawn: Drawn, **given: Any) -> side_trees.Forest:
    """The forest of drawn vessels about the circle."""
    asked = dict(allowed=outside_the_circle, outline=the_circle(), box=ABOUT_THE_CIRCLE)
    return grown(drawn, **{**asked, **given})


def from_the_outline(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """How far places lie from the outline of the made-up tissue, mm."""
    return cKDTree(round_the_line(the_outline())).query(np.column_stack([px, py]))[0]


def test_the_vessels_near_the_centre_go_on_to_its_outline(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """Who arrives. The three vessels that end near the centre go on to its outline, the
    nearest first, and the others go on as branches; then branches go to the stretches of the
    outline to which nothing comes, until none between two arrivals is longer than
    ``rim_gap``. An arrival is the last node of a vessel that belongs to nothing but the way
    there, of its kind, and lies outside the outline and within 7.5 um of it. Without such
    stretches (a long ``rim_gap``) the three ends alone arrive, and with ``rim_ends`` 0 none
    does."""
    ends = [(0.28, 0.62), (0.45, -0.15), (0.95, 0.32)]
    from_an_end = forest.port_tip & forest.arriving[forest.parent < 0]
    ports = list(
        zip(forest.port_x[from_an_end].tolist(), forest.port_y[from_an_end].tolist())
    )
    assert ports == ends
    assert np.argsort(from_the_outline(*np.array(ends).T)).tolist() == [0, 1, 2]
    assert forest.port_tip.sum() == 8 and forest.record["ends_that_go_on"] == 5

    tips = forest.tips
    assert tips.shape == (forest.record["arrivals"], 3) and len(tips) > 7
    away = from_the_outline(tips[:, 0], tips[:, 1])
    assert 0.0 < away.min() and away.max() < 0.0075
    assert outside_the_centre(tips[:, 0], tips[:, 1]).all()
    leaves = np.ones(len(forest.x), dtype=bool)
    leaves[forest.parent[forest.parent >= 0]] = False
    arrived = np.flatnonzero(leaves & forest.arriving)
    of_tip = {tuple(row) for row in tips.tolist()}
    assert of_tip == set(
        zip(*(c[arrived].tolist() for c in (forest.x, forest.y, forest.vtype)))
    )
    assert {kind for _, _, kind in of_tip} == {ARTERY, VEIN}
    # the first arrivals are those of the three ends, from the nearest onward
    first = np.flatnonzero(forest.parent < 0)
    for number, tree in enumerate(np.flatnonzero(from_an_end).tolist()):
        stem = first[tree] + np.arange(len(forest.x) - first[tree])
        unbroken = np.cumprod(forest.parent[stem[1:]] == stem[:-1]).astype(bool)
        last = stem[: 1 + int(unbroken.sum())][-1]
        assert tuple(tips[number].tolist()) == (
            forest.x[last],
            forest.y[last],
            forest.vtype[last],
        )

    line = round_the_line(the_outline())
    around = float(np.hypot(*(line - np.roll(line, -1, axis=0)).T).sum())
    _, places = cKDTree(line).query(tips[:, :2])
    places = np.sort(places)
    stretches = np.diff(np.append(places, places[0] + len(line))) * around / len(line)
    assert stretches.max() < numbers().rim_gap < 0.3 * around

    ends_alone = forest_of_the_tests(rule=numbers(rim_gap=9.0))
    assert np.array_equal(ends_alone.tips, tips[:3])
    none = forest_of_the_tests(rule=numbers(rim_ends=0.0))
    assert none.tips.shape == (0, 3) and not none.arriving.any()
    assert none.record["ends_that_go_on"] == 8


def test_of_ends_side_by_side_each_goes_to_a_place_of_its_own() -> None:
    """Four thin vessels end 60 um beside each other before a centre, and go on without
    winding. The nearest goes to the place before it, the next to one that lies ``rim_apart``
    and a little more along the outline to the left of its own, where that is taken, the
    third to the right. For the fourth every place is taken: it goes on as a branch. A vessel
    arrives where it first comes to the outline, a few degrees before the place to which it
    goes. Where arrivals need not lie apart each of the four goes to the place before it."""
    drawn = drawn_by_hand(
        tuple(
            (kind, 0.004, ((x, y), (1.8, y)))
            for kind, x, y in (
                (ARTERY, 0.60, 0.0),
                (VEIN, 0.61, 0.06),
                (ARTERY, 0.62, -0.06),
                (VEIN, 0.63, 0.12),
            )
        )
    )
    rule = numbers(**ENDS_ALONE, rim_gap=9.0, wind=0.0)
    forest = about_the_circle(drawn, rule=rule)
    assert forest.record["arrivals"] == 3 and forest.record["ends_that_go_on"] == 1
    assert forest.port_x[~forest.arriving[forest.parent < 0]].tolist() == [0.63]
    assert forest.tips[:, 2].tolist() == [ARTERY, VEIN, ARTERY]
    aside = math.degrees(1.15 * rule.rim_apart / CIRCLE)
    turn = np.degrees(np.arctan2(forest.tips[:, 1], forest.tips[:, 0]))
    assert abs(turn[0]) < 1.0
    assert aside - 15.0 < turn[1] < aside + 10.0 and aside - 15.0 < -turn[2] < aside + 10.0

    beside = about_the_circle(drawn, rule=dataclasses.replace(rule, rim_apart=0.0))
    assert beside.record["arrivals"] == 4 and beside.record["ends_that_go_on"] == 0
    turn = np.degrees(np.arctan2(beside.tips[:, 1], beside.tips[:, 0]))
    assert np.abs(turn).max() < 20.0


def way_to_the_centre(
    rule: side_trees.Rule, key: np.uint64, end: tuple[float, float], heading: float
) -> tuple[np.ndarray, dict[str, int]]:
    """The way of an artery that ends at ``end`` with a heading and goes on to the outline of
    the circle in the open, a second time: the places (n, 2) of its nodes as they are laid,
    and in how many steps it was held to the curve that it may take, turned farther than that
    within 50 um of the outline, and turned aside.

    It goes to the place on the outline that is nearest to what lies 0.6 of its distance from
    the outline ahead of it. In a step it bends by a normal number with 0.45 of the spread of
    a shortest branch, takes back the share ``rim_pull`` of the angle to its goal, less where
    that is far and no more than 0.3 radians, and turns together by no more than on a curve of
    half ``curve_long``, until it is 50 um from the outline. Then it goes to the nearest place
    of the outline, and has arrived 7.5 um before it. A step that would point farther beside
    the goal than ``rim_turn``, or than the vessel did when it began less 2 radians for every
    mm, turns aside: to the left or to the right by 0.3, 0.6 or 0.95 radians, or as much less
    as the curve asks for."""
    line = round_the_line(the_circle())
    tree = cKDTree(line)
    ahead = 0.6 * one(tree.query(end)[0])
    ahead_of_it = (end[0] + ahead * math.cos(heading), end[1] + ahead * math.sin(heading))
    goal = line[int(tree.query(ahead_of_it)[1])]
    cell = tissue.cell_names(np.array(end[:1]), np.array(end[1:]))
    name = tissue.hash_u64(key, CHILD, *cell, ARTERY, ARRIVES)[0]
    began = abs(wrapped(math.atan2(goal[1] - end[1], goal[0] - end[0]) - heading))
    at, bend, places = end, 0.0, []
    said = dict.fromkeys(("in the curve", "out of it", "aside"), 0)
    while True:
        away, nearest = tree.query(at)
        if away < 0.0075:
            return np.array(places), said
        left = math.dist(at, goal)
        aim = goal if left > 0.05 else line[int(nearest)]
        towards = math.atan2(aim[1] - at[1], aim[0] - at[0])
        draw = one(tissue.hash_normal(name, WAY, len(places), WINDS))
        bend = rule.wind_kept * bend + 0.45 * math.radians(rule.wind) * draw
        pull = rule.rim_pull * min(1.0, 0.30 / max(left, 0.05))
        turn = bend + min(max(pull * wrapped(towards - heading), -0.3), 0.3)
        on_the_curve = 2.0 * rule.step / rule.curve_long if rule.curve_long else math.inf
        most = on_the_curve if away > 0.05 else math.inf
        said["in the curve"] += abs(turn) > most
        said["out of it"] += abs(turn) > on_the_curve and away <= 0.05
        heading += min(max(turn, -most), most)
        beside = max(math.radians(rule.rim_turn), began - 2.0 * rule.step * len(places))
        turns = [0.0, 0.3, -0.3, 0.6, -0.6, 0.95, -0.95]
        ways = [heading + aside * min(1.0, 3.3 * most) for aside in turns]
        taken = next(k for k, way in enumerate(ways) if abs(wrapped(way - towards)) <= beside)
        said["aside"] += taken > 0
        heading = ways[taken]
        at = (
            at[0] + rule.step * math.cos(heading),
            at[1] + rule.step * math.sin(heading),
        )
        places.append(at)


@pytest.mark.parametrize("beside, curve", ((20.0, 0.16), (-35.0, 0.0), (80.0, 0.16)))
def test_the_way_of_a_vessel_to_the_centre(beside: float, curve: float) -> None:
    """The end of an artery that points beside the centre goes on to its outline, counted
    again node by node (``way_to_the_centre``), and is evened as every end that goes on."""
    end = (0.75, 0.35)
    heading = math.atan2(-end[1], -end[0]) + math.radians(beside)
    root = (end[0] - 0.5 * math.cos(heading), end[1] - 0.5 * math.sin(heading))
    drawn = drawn_by_hand(((ARTERY, 0.006, (end, root)),))
    changed = dict(ENDS_ALONE, rim_ends=1.0, rim_gap=9.0, farthest=2.0, wind=20.0)
    rule = numbers(**changed, curve_long=curve)
    counts = np.zeros(3, dtype=np.int64)
    for key in KEYS:
        forest = about_the_circle(drawn, key=key, rule=rule, allowed=everywhere)
        places, said = way_to_the_centre(rule, key, end, heading)
        assert forest.record["arrivals"] == forest.record["trees"] == 1
        assert forest.arriving.all() and forest.port_tip.all()
        found, line = np.column_stack([forest.x, forest.y]), evened(places, rule.even_long)
        np.testing.assert_allclose(found, line, rtol=0, atol=1e-12)
        assert forest.tips.tolist() == [[*found[-1].tolist(), ARTERY]]
        counts += list(said.values())
    in_the_curve, out_of_it, aside = counts.tolist()
    assert aside > 20
    assert in_the_curve > 200 and out_of_it > 10 if curve else in_the_curve == out_of_it == 0


def test_a_vessel_is_as_wide_as_what_leaves_it_for_the_centre() -> None:
    """An artery ends beside a centre, and nothing goes on from its end. A vein touches the
    outline on the other side of the centre, so a branch leaves the artery, about 0.1 mm
    before its end, for the place that lies between. Where it leaves the artery is as wide as
    the outline lets a vessel begin there, which is more than ``thin`` gives it on the way
    from its end: from there up it is wider by ``thin`` again. Where no branch goes to the
    centre the artery is thinner by the way from its end alone."""
    drawn = drawn_by_hand(
        (
            (ARTERY, 0.012, ((-0.5, 0.0), (-0.5, -1.4))),
            (VEIN, 0.006, ((0.262, 0.0), (1.7, 0.0))),
        )
    )
    no_end_goes_on = dict(ENDS_ALONE, run_low=0.0, run_high=0.001, aim_from=0.0)
    changed = dict(no_end_goes_on, rim_ends=0.0, rim_aside=0.0, wind=0.0)
    rule = numbers(**changed, rim_gap=1.0)
    forest = about_the_circle(drawn, rule=rule)
    assert forest.record["arrivals"] == forest.record["trees"] == 1
    assert forest.port_vtype.tolist() == [ARTERY] and not forest.port_tip.any()
    (port,) = forest.port_node.tolist()
    circle = cKDTree(round_the_line(the_circle()))
    beyond = one(circle.query((forest.x[0], forest.y[0]))[0])
    begins = rule.rim_lumen * LUMEN + rule.rim_slope * beyond
    from_its_end = rule.end_lumen * LUMEN - rule.thin * drawn["y"][port]
    assert from_its_end + 0.001 < begins < 2.0 * 0.012
    held = thinned_by_hand(drawn, rule, {port: begins}, ABOUT_THE_CIRCLE)
    np.testing.assert_allclose(forest.thinned, held, rtol=1e-12, atol=0)

    without = about_the_circle(drawn, rule=numbers(**changed, rim_gap=9.0))
    alone_there = thinned_by_hand(drawn, rule, {}, ABOUT_THE_CIRCLE)
    np.testing.assert_allclose(without.thinned, alone_there, rtol=1e-12, atol=0)
    assert len(without.x) == 0
    assert 2.0 * alone_there[port] == pytest.approx(from_its_end, rel=1e-12)


@pytest.mark.parametrize("beside", (25.0, -70.0, 110.0))
def test_an_end_that_is_near_the_centre_turns_towards_it(beside: float) -> None:
    """An end within ``aim_from`` of the middle of the centre that does not go to its outline
    goes on in a direction that is turned towards that middle by up to ``aim_deg``, and over
    a share of its way to 0.1 mm before the outline between ``aim_low`` and ``aim_high``, no
    more than ``aim_most``, where that is farther than an end goes on otherwise. One whose
    way there is a turn of more than 100 degrees goes straight on, and so does one that ends
    farther from the middle."""
    towards = math.atan2(-0.4, -0.85)
    heading = towards - math.radians(beside)
    rule = numbers(
        **dict(ENDS_ALONE, rim_ends=0.0, rim_gap=9.0, run_low=0.12, run_high=0.2),
        **dict(aim_low=0.2, aim_high=0.95, aim_most=0.45, room=0.0, wind=3.0),
    )
    lengths = []
    for farther in (0.0, 0.5):
        end = (0.85 - farther * math.cos(towards), 0.4 - farther * math.sin(towards))
        root = (end[0] - 0.6 * math.cos(heading), end[1] - 0.6 * math.sin(heading))
        drawn = drawn_by_hand(((ARTERY, 0.010, (end, root)),))
        box = (-2.5, 2.5, -2.5, 2.5)
        for key in KEYS:
            forest = about_the_circle(drawn, key=key, rule=rule, box=box)
            cells = tissue.cell_names(drawn["x"][:1], drawn["y"][:1])
            name = tissue.hash_u64(key, CHILD, *cells, ARTERY, GOES_ON)[0]
            u = one(tissue.hash01(name, WAY, LENGTH))
            long, first = 0.12 + 0.08 * u, heading
            if abs(beside) < 100.0 and not farther:
                first += math.copysign(math.radians(min(abs(beside), 40.0)), beside)
                way = one(cKDTree(round_the_line(the_circle())).query(end)[0]) - 0.10
                long = max(long, min((0.2 + 0.75 * u) * way, 0.45))
                lengths.append(long)
            places = way_in_the_open(
                rule, name, long, end, heading, first=first, goes_on=True
            ).places
            found = np.column_stack([forest.x, forest.y])
            assert len(found) == len(places)
            np.testing.assert_allclose(
                found, evened(places, rule.even_long), rtol=0, atol=1e-9
            )
    if abs(beside) < 100.0:
        assert max(lengths) == 0.45 and min(lengths) < 0.3


def test_what_the_vessels_to_the_centre_and_the_others_keep_from_it(drawn: Drawn) -> None:
    """The strips about the outline, on the forest as it is laid. No branch leaves a vessel
    on its way to the centre nearer to the outline than ``rim_bare``. A branch of the power
    law keeps ``rim_keep`` less 30 um from the outline, and there also what it keeps from
    every wall. A vessel on its way there keeps ``rim_clear`` from what stands, near its
    beginning 0.35 of its way so far and 4 um, but for the drawn vessel that it leaves about
    its foot, and to the size of a cell from the nodes of others."""
    rule = numbers(even=0, even_long=0)
    left, near, kept = 0, 0, []
    for key in KEYS[:2]:
        laid = forest_of_the_tests(key=key, rule=rule)
        away = from_the_outline(laid.x, laid.y)
        child = np.flatnonzero(laid.parent >= 0)
        hangs = child[laid.arriving[laid.parent[child]] & ~follows(laid)[child]]
        left += len(hangs)
        assert away[laid.parent[hangs]].min(initial=9.0) > rule.rim_bare
        others = ~laid.arriving
        near += int((away[others] < 0.12).sum())
        assert away[others].min() > rule.rim_keep - 0.03 - 0.003

        way = np.zeros(len(laid.x))
        for node in np.flatnonzero(follows(laid)).tolist():
            way[node] = way[node - 1] + rule.step
        for node in np.flatnonzero(laid.arriving & (way > 0.0)).tolist():
            foot = laid.port_node[laid.tree[node]]
            at_the_foot = np.hypot(
                drawn["x"] - drawn["x"][foot], drawn["y"] - drawn["y"][foot]
            )
            counts = at_the_foot >= 0.05 + drawn["radius"][foot]
            walls = np.hypot(drawn["x"] - laid.x[node], drawn["y"] - laid.y[node])
            need = min(rule.rim_clear, 0.35 * way[node] + 0.004)
            assert (walls - drawn["radius"])[counts].min() > need - 1e-9
            stands = laid.tree[:node] != laid.tree[node]
            nodes = np.hypot(laid.x[:node] - laid.x[node], laid.y[:node] - laid.y[node])
            room = nodes[stands].min(initial=9.0) - 0.004 - need
            assert room > -0.005
            kept.append(room)
    assert left > 5 and near > 30 and min(kept) < 0.02


def test_a_vessel_on_its_way_to_the_centre_keeps_from_the_nearest_wall() -> None:
    """The end of an artery goes on straight to the circle, beside a wide vein whose wall comes
    as near as 10 um to that way, and over a thin vein that runs in the lumen of the wide one.
    All the nodes of the thin vein that are near lie nearer to it than any of the wide one,
    and none of its walls as near as ``rim_clear``. It keeps that from the wall of the wide
    vein all the same, and turns aside for it."""
    veins = (
        (VEIN, 0.065, ((0.55, -0.9), (0.55, -0.075), (1.45, -0.075))),
        (VEIN, 0.003, ((0.50, -0.9), (0.50, -0.030), (1.45, -0.030))),
    )
    drawn = drawn_by_hand(((ARTERY, 0.004, ((0.75, 0.0), (1.4, 0.0))), *veins), piece=0.01)
    rule = numbers(**dict(ENDS_ALONE, rim_ends=0.51, rim_gap=9.0, farthest=2.0, wind=0.0))
    forest = about_the_circle(drawn, rule=rule)
    assert forest.record["arrivals"] == forest.arriving[forest.parent < 0].sum() == 1
    arrives = np.flatnonzero(forest.arriving)
    x, y = forest.x[arrives], forest.y[arrives]
    way = rule.step * np.arange(len(x))
    wide, thin = (drawn["radius"] == radius for radius in (0.065, 0.003))
    counts = np.hypot(drawn["x"] - 0.75, drawn["y"]) >= 0.05 + 0.004
    need = np.minimum(rule.rim_clear, 0.35 * way + 0.004)
    beside = 0
    for at_x, at_y, keeps in zip(x.tolist(), y.tolist(), need.tolist()):
        away = np.hypot(drawn["x"] - at_x, drawn["y"] - at_y)
        # laid, it was evened a little afterwards
        assert (away - drawn["radius"])[counts].min() > keeps - 0.002
        beside += np.sort(away[wide])[0] > np.sort(away[thin])[5]
    assert beside > 15 and 0.010 < y.max() < 0.040


@pytest.mark.parametrize("keep, bare", ((0.10, 0.16), (0.40, 0.55)))
def test_the_strips_about_the_outline_are_as_wide_as_they_are_told(
    keep: float, bare: float
) -> None:
    """A vessel passes 0.5 mm beside the circle, below it. Its branches keep ``rim_keep`` less
    30 um from the outline and some come nearer to it than ``rim_keep``, and no branch of its
    filling begins nearer to it than ``rim_bare``: also where these are more than 0.2 mm."""
    drawn = drawn_by_hand(((ARTERY, 0.020, ((-1.4, -0.75), (1.45, -0.75))),))
    none = dict(rim_ends=0.0, rim_gap=9.0, rim_keep=keep, rim_bare=bare, even=0, even_long=0)
    branches = dict(ONE_BRANCH_A_TREE, every=0.06, shortest=0.3, longest=0.6, fill_fan=0.0)
    filling = dict(FILLING_ALONE, fill_long=0.5, fill_short=0.4, fill_every=0.2)
    nearest, first = [], []
    for key in KEYS[:3]:
        told = dict(key=key, allowed=everywhere)
        laid = about_the_circle(drawn, rule=numbers(**{**branches, **none}), **told)
        nearest.append(np.hypot(laid.x, laid.y).min() - CIRCLE)
        laid = about_the_circle(drawn, rule=numbers(**{**filling, **none}), **told)
        begins = laid.parent < 0
        first.append(np.hypot(laid.x[begins], laid.y[begins]).min() - CIRCLE)
    assert keep - 0.034 < min(nearest) < keep
    # a first node lies a step from the place at which its branch begins
    assert max(bare, 0.48) - 0.009 < min(first) < max(bare, 0.48) + 0.05


def test_the_filling_keeps_a_strip_about_the_outline_free() -> None:
    """The filling of a vessel that passes 0.45 mm beside the circle runs to it and ends
    ``rim_keep`` before its outline, although a tree might stand inside it. And of a vessel
    that passes 0.13 mm beside it no branch begins nearer to the outline than ``rim_bare``,
    where some would without that strip."""
    changed = dict(FILLING_ALONE, fill_long=1.0, fill_short=0.7, even=0, even_long=0)
    changed.update(rim_ends=0.0, rim_gap=9.0)
    rule = numbers(**changed)
    drawn = drawn_by_hand(((ARTERY, 0.020, ((-1.4, -0.7), (1.45, -0.7))),))
    for key in KEYS[:2]:
        forest = about_the_circle(drawn, key=key, rule=rule, allowed=everywhere)
        away = np.hypot(forest.x, forest.y) - CIRCLE
        assert rule.rim_keep < away.min() < rule.rim_keep + rule.step

    beside = drawn_by_hand(((ARTERY, 0.020, ((-1.4, -0.38), (1.45, -0.38))),))
    changed.update(fill_long=0.5, fill_short=0.4, fill_every=0.5)
    nearest = []
    for bare in (0.25, 0.0):
        rule = numbers(**changed, rim_bare=bare)
        for key in KEYS[:2]:
            forest = about_the_circle(beside, key=key, rule=rule, allowed=everywhere)
            first = forest.parent < 0
            nearest.append(np.hypot(forest.x[first], forest.y[first]).min() - CIRCLE)
    assert min(nearest[:2]) > 0.25 > 0.22 > max(nearest[2:])


def follows(laid: side_trees.Forest) -> np.ndarray:
    """Which nodes of vessels on their way to the centre follow the node before them on the
    same vessel: such a vessel is laid at one time, node after node."""
    rows = np.arange(len(laid.x))
    return laid.arriving & (laid.parent == rows - 1) & (laid.parent >= 0)


def test_the_rim_runs_from_arrival_to_arrival(forest: side_trees.Forest) -> None:
    """The rim of the forest of the made-up tissue is a closed line about the centre, of 240
    points in equal steps of direction about the middle of the outline, which goes through
    every arrival, to the corner that it has there between two of its points; between them it
    strays by a few hundredths of a millimetre, and lies no farther inside the outline than
    ``rim_deepest`` and its waves. Without an outline there is none, and it is the outline
    itself where fewer than three vessels arrive."""
    middle = round_the_line(the_outline()).mean(axis=0)
    to = forest.rim - middle
    turn = np.arange(240) * (math.pi / 120)
    assert forest.rim.shape == (240, 2)
    off = np.arctan2(to[:, 1], to[:, 0]) - turn
    assert np.abs(np.remainder(off + math.pi, 2.0 * math.pi) - math.pi).max() < 1e-9
    radius = np.hypot(to[:, 0], to[:, 1])
    of_tips = forest.tips[:, :2] - middle
    there = np.interp(
        np.arctan2(of_tips[:, 1], of_tips[:, 0]), turn, radius, period=2.0 * math.pi
    )
    np.testing.assert_allclose(there, np.hypot(*of_tips.T), rtol=0, atol=0.005)
    outline = the_outline() - middle
    way = np.arctan2(outline[:, 1], outline[:, 0])
    whole = np.interp(turn, way, np.hypot(*outline.T), period=2.0 * math.pi)
    rule = numbers()
    assert (whole - radius).max() < rule.rim_deepest + 4.0 * rule.rim_wavy
    assert 0.005 < np.abs(whole - radius).max() < 0.06

    alone = forest_of_the_tests(rule=numbers(rim_ends=0.0))
    assert np.array_equal(alone.rim, the_outline()) and alone.rim is not the_outline()
    without = forest_of_the_tests(outline=None)
    assert without.rim is None and without.tips.shape == (0, 3)
    assert not without.arriving.any() and without.record["arrivals"] == 0


def test_the_rim_between_drawn_vessels_that_touch_the_outline() -> None:
    """The rim, stated a second time where it is simple: three drawn vessels touch the circle
    and count as arrivals, though none comes to it. Between two of them that lie less than
    171 degrees apart it lies between the circle and their chord, at a share of the way that
    is drawn for every stretch about ``rim_taut``, where the chord counts as no farther
    inside than ``rim_deepest``; between two that lie farther apart it is the circle. With
    ``rim_wavy`` it strays from there, and not at the vessels."""
    directions = np.radians([12.0, 60.0, 150.0])
    drawn = drawn_by_hand(
        tuple(
            (kind, 0.006, ((0.2585 * math.cos(at), 0.2585 * math.sin(at)), (math.cos(at), y)))
            for kind, at, y in zip(
                (ARTERY, VEIN, ARTERY), directions.tolist(), np.sin(directions).tolist()
            )
        )
    )
    # a vessel touches the point of the outline that is nearest to it
    line, ends = round_the_line(the_circle()), np.column_stack([drawn["x"], drawn["y"]])
    ends = line[cKDTree(line).query(ends[np.hypot(*ends.T) < 0.26])[1]]
    directions = np.arctan2(ends[:, 1], ends[:, 0])
    turn = np.arange(240) * (math.pi / 120)
    shares = set()
    for key in KEYS:
        rule = numbers(**ENDS_ALONE, rim_ends=0.0, rim_gap=9.0, rim_wavy=0.0)
        forest = about_the_circle(drawn, key=key, rule=rule)
        assert forest.record["arrivals"] == 0 and forest.rim.shape == (240, 2)
        expected = np.full(240, CIRCLE)
        for number, (one_side, other) in enumerate(zip(directions[:-1], directions[1:])):
            between_them = (turn >= one_side) & (turn < other)
            half = 0.5 * (other - one_side)
            chord = CIRCLE * math.cos(half) / np.cos(turn[between_them] - one_side - half)
            taut = rule.rim_taut + 0.9 * (one(tissue.hash01(key, WAY, number, 21)) - 0.5)
            taut = min(max(taut, 0.0), 1.0)
            shares.add(taut)
            inside = CIRCLE - np.maximum(chord, CIRCLE - rule.rim_deepest)
            expected[between_them] -= taut * inside
        radius = np.hypot(forest.rim[:, 0], forest.rim[:, 1])
        np.testing.assert_allclose(radius, expected, rtol=0, atol=2e-5)
        waves = about_the_circle(
            drawn, key=key, rule=dataclasses.replace(rule, rim_wavy=0.01)
        )
        stray = np.hypot(waves.rim[:, 0], waves.rim[:, 1]) - radius
        assert 0.004 < np.abs(stray).max() < 0.05
        # less than half a step of direction from each
        at_a_vessel = np.round(directions / (math.pi / 120)).astype(int)
        assert np.abs(stray[at_a_vessel]).max() < 5e-4 and not stray[turn > 2.7].any()
    assert len(shares) > 5 and max(shares) > 0.4


##############################################
# One forest, however it is asked for        #
##############################################


def digest(forest: side_trees.Forest) -> str:
    """The SHA-256 of a forest: of every array of its nodes and trees but the numbers of the
    ports in the arrays of the call, of its rim and its arrivals and of its counts."""
    told = hashlib.sha256()
    arrays = [getattr(forest, entry) for entry in PER_NODE + PER_TREE]
    for column in (*arrays, np.zeros(0) if forest.rim is None else forest.rim, forest.tips):
        told.update(str((column.dtype.str, column.shape)).encode())
        told.update(np.ascontiguousarray(column).tobytes())
    told.update(repr(sorted(forest.record.items())).encode())
    return told.hexdigest()


def how_numbers_are_computed_here() -> str:
    """The SHA-256 of what the numerical libraries give here for the functions that the
    growth of a forest takes from them: the sine, the cosine, the arc tangent, the
    exponential, the logarithm, the hypotenuse, the root and powers of numpy, those of them
    that it takes from the standard library, the normal quantile and the distances of a KD
    tree, each of 20,000 numbers that are hashes. Where one of them has another last digit
    this is another one."""
    many = np.arange(20_000)
    u, v, w = (tissue.hash01(KEY, PORT, many, draw, 77) for draw in range(3))
    turn, long, more = 6.5 * (u - 0.5), 0.004 + 1.6 * v, 1.0 + 60.0 * w
    of_numpy = [np.sin(turn), np.cos(turn), np.arctan2(u - 0.5, v - 0.5), np.hypot(u, w)]
    of_numpy += [np.exp(turn), np.log(long), np.sqrt(long), np.cbrt(more), more ** (1 / 2.8)]
    of_numpy += [long**u, long**-0.84, tissue.hash_normal(KEY, PORT, many, 78)]
    away, _ = cKDTree(np.column_stack([u, v])).query(np.column_stack([v, w]), k=2)
    some = [
        (math.sin(a), math.cos(a), math.atan2(a, b), math.hypot(a, b), math.log(b))
        for a, b in zip(turn[:5000].tolist(), long[:5000].tolist())
    ]
    told = hashlib.sha256()
    for numbers_found in (*of_numpy, away, np.array(some)):
        told.update(np.ascontiguousarray(numbers_found, dtype="<f8").tobytes())
    return told.hexdigest()


# The forest of the made-up tissue, held as it is. A change of the module that is not meant
# to change forests leaves all of it. When the rule is meant to change (the order or the
# arithmetic of a decision, a draw, a stream, a number that stands in the module), every
# forest of every eye is another one: the change says so, and digest and counts are measured
# again. A number of the rule that is set anew moves nothing here, because this forest is
# grown with the numbers of this file.
#
# These are digest and counts of a time when no branch looked for a bend to leave from. The
# forest is grown with ``bend_within`` 0, and so it holds that with 0 nothing of that rule acts.
#
# The digest is asked where numbers are computed as where it was taken, which the second
# entry says; the counts everywhere, with room for a branch more or less. In 24 trials in
# which a fifth of all last digits was moved at random (``OtherLastDigits``), and in 144 more
# on the same tissue under the keys of twelve eyes, no branch was another one.
THE_FOREST_OF_THE_TESTS: dict[str, Any] = dict(
    sha256="1a3336406148e3412ce42f5af2255c86fcdefec71db2c37727a307dfc3b4c75c",
    computed="ceb235236018c1912653794e3271b8a022fc859c396dc1599714da64d533197d",
    nodes={ARTERY: 2804, VEIN: 4334},
    trees={ARTERY: 56, VEIN: 71},
    generations=[173, 4493, 2472],
    lumens_mm=72.44586373658589,
    thinned_mm=10.84423778924009,
    record=dict(
        arms_of_the_filling=124,
        arrivals=11,
        branches=363,
        branches_of_drawn_vessels=66,
        branches_of_the_covering=4,
        branches_of_the_filling=58,
        drawn_nodes_thinner=85,
        ends_that_go_on=5,
        tree_nodes=7138,
        trees=127,
    ),
)


def close_to_the_pin(forest: side_trees.Forest) -> None:
    """Hold a forest to the counts of the forest that is held here, with room for a branch
    more or less."""
    held = THE_FOREST_OF_THE_TESTS
    for kind in (ARTERY, VEIN):
        found = int((forest.vtype == kind).sum())
        assert found == pytest.approx(held["nodes"][kind], abs=40), kind
        assert int((forest.port_vtype == kind).sum()) == pytest.approx(
            held["trees"][kind], abs=3
        )
    by_generation = np.bincount(forest.generation, minlength=3).tolist()
    assert by_generation == pytest.approx(held["generations"], abs=60)
    assert float(forest.lumen.sum()) == pytest.approx(held["lumens_mm"], abs=0.6)
    assert float(forest.thinned.sum()) == pytest.approx(held["thinned_mm"], abs=0.05)
    assert set(forest.record) == set(held["record"])
    for name, count in held["record"].items():
        assert forest.record[name] == pytest.approx(
            count, abs=60 if name == "tree_nodes" else 4
        ), name


def test_the_forest_of_the_made_up_tissue_is_held_as_it_is(
    forest: side_trees.Forest,
) -> None:
    """The forest of the made-up tissue by its counts, and by its digest where numbers are
    computed as where that was taken: what ``THE_FOREST_OF_THE_TESTS`` says is measured again
    when the rule is meant to change."""
    held, here = THE_FOREST_OF_THE_TESTS, how_numbers_are_computed_here()
    print(f"\nnumbers are computed as {here[:16]} here, the forest is {digest(forest)[:16]}")
    close_to_the_pin(forest)
    if here == held["computed"]:
        assert forest.record == held["record"]
        assert float(forest.thinned.sum()) == pytest.approx(held["thinned_mm"], rel=1e-12)
        assert digest(forest) == held["sha256"]


class OtherLastDigits:
    """A module of numbers, numpy or ``math``, whose functions of ``names`` give another last
    digit for a fifth of their results, drawn at random: what another numerical library
    could give. Everything else is that of the module."""

    def __init__(self, module: Any, names: tuple[str, ...], seed: int) -> None:
        self.module, self.names = module, names
        self.draw, self.moved = np.random.default_rng(seed), 0

    def __getattr__(self, name: str) -> Any:
        function = getattr(self.module, name)
        if name not in self.names:
            return function

        def with_other_digits(*given: Any, **more: Any) -> Any:
            result = function(*given, **more)
            values = np.asarray(result, dtype=float)
            draw = self.draw.random(values.shape)
            beside = np.where(draw < 0.1, -np.inf, np.inf)
            values = np.where(draw < 0.2, np.nextafter(values, beside), values)
            self.moved += int((draw < 0.2).sum())
            return float(values) if type(result) is float else values[()]

        return with_other_digits


def test_other_last_digits_move_no_branch(
    monkeypatch: pytest.MonkeyPatch, forest: side_trees.Forest
) -> None:
    """Another numerical library gives a sine, a logarithm or a hypotenuse another last
    digit now and then. Where every fifth result has one, the nodes of the made-up tissue
    are those that they were, by their names, and within a millionth of a millimetre by their
    places: all but those of a branch, should a machine have one that hangs on its last
    digits."""
    names = ("sin", "cos", "arctan2", "atan2", "exp", "log", "hypot")
    of_numpy = OtherLastDigits(np, names, 1)
    of_python = OtherLastDigits(math, names, 2)
    monkeypatch.setattr(side_trees, "np", of_numpy)
    monkeypatch.setattr(side_trees, "math", of_python)
    other = forest_of_the_tests()
    assert of_numpy.moved > 50_000 and of_python.moved > 300
    close_to_the_pin(other)
    _, ours, theirs = np.intersect1d(forest.name, other.name, return_indices=True)
    assert len(ours) > len(forest.x) - 60
    off = np.hypot(forest.x[ours] - other.x[theirs], forest.y[ours] - other.y[theirs])
    assert (off < 1e-6).mean() > 0.99


def in_another_order(drawn: Drawn, seed: int) -> tuple[Drawn, np.ndarray, np.ndarray]:
    """The same vessels with their nodes and their pieces in another order, which nodes of
    before stand in it, and for every node of before its number afterwards."""
    shuffle = np.random.default_rng(seed)
    order = shuffle.permutation(len(drawn["x"]))
    number = np.empty(len(order), dtype=np.int64)
    number[order] = np.arange(len(order))
    pieces = shuffle.permutation(len(drawn["a"]))
    other = {entry: drawn[entry][order] for entry in ("x", "y", "radius", "vtype")}
    other["a"], other["b"] = number[drawn["a"]][pieces], number[drawn["b"]][pieces]
    return other, order, number


def test_the_drawn_vessels_in_another_order_give_the_same_forest(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The nodes and the pieces of the drawn vessels handed over in another order are the
    same vessels: the forest is the same bit for bit, a port is the node that it was, under
    its new number, and every drawn node becomes as thin as before."""
    other, order, number = in_another_order(drawn, 7)
    again = grown(other, allowed=outside_the_centre, outline=the_outline())
    assert digest(again) == digest(forest)
    assert np.array_equal(again.port_node, number[forest.port_node])
    assert np.array_equal(again.thinned, forest.thinned[order])


def test_an_outline_is_measured_by_its_length(forest: side_trees.Forest) -> None:
    """The way round an outline is as long as its sides are together, however many points it
    is given by and wherever it begins, and the module has points on it in equal steps of no
    more than 4 um: of a square whose first two corners lie 0.5 um from each other, begun at
    each of its corners, and of one that names its first corner twice. The outline of the
    made-up tissue with its first point named twice is the same line: the forest is the same
    bit for bit."""
    square = np.array(
        [[0.3, 0.0005], [0.3, 0.3], [-0.3, 0.3], [-0.3, -0.3], [0.3, -0.3], [0.3, 0.0]]
    )
    lines = [np.roll(square, begins, axis=0) for begins in range(6)]
    for line in (*lines, np.vstack([square[:1], square])):
        rim = side_trees._Rim(line, 0.2)
        steps = np.hypot(*(np.roll(rim.points, -1, axis=0) - rim.points).T)
        assert rim.around == pytest.approx(2.4, abs=1e-12)
        assert rim.count == len(rim.points) in (600, 601)
        # a step round a corner is shorter as the crow flies
        assert steps.max() == pytest.approx(2.4 / rim.count, abs=1e-12)
        assert steps.max() < 0.004 + 1e-9
        assert np.sort(steps)[4:].min() == pytest.approx(2.4 / rim.count, abs=1e-12)
        np.testing.assert_allclose(rim.points, round_the_line(line), rtol=0, atol=1e-12)
    twice = np.vstack([the_outline()[:1], the_outline()])
    assert digest(forest_of_the_tests(outline=twice)) == digest(forest)


def test_a_larger_box_gives_the_same_forest(drawn: Drawn) -> None:
    """The made-up tissue in a box that reaches 0.03 and 0.9 mm farther on every side, whole
    multiples of the 30 um from one place to the next that the covering asks: where no tree
    may stand within 0.1 mm of the border of the smaller box, every node has its name, its
    parent and, but for its last digits, its place, and every drawn node becomes as thin. The
    rasters begin at the corner of the box: 5 um farther, half a cell of the coarse one, they
    are others, and so is the forest."""
    # no vessel on the border between two cells
    x_off, y_off = 0.00137, 0.00271
    moved = {**drawn, "x": drawn["x"] + x_off, "y": drawn["y"] + y_off}
    x0, x1, y0, y1 = BOX

    def well_inside(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        inside = (px > x0 + 0.1) & (px < x1 - 0.1) & (py > y0 + 0.1) & (py < y1 - 0.1)
        return inside & outside_the_centre(px - x_off, py - y_off)

    def in_a_box(farther: float) -> side_trees.Forest:
        box = (x0 - farther, x1 + farther, y0 - farther, y1 + farther)
        outline = the_outline() + (x_off, y_off)
        return grown(moved, allowed=well_inside, outline=outline, box=box)

    small = in_a_box(0.0)
    assert len(small.x) > 4000
    for farther in (0.03, 0.9):
        large = in_a_box(farther)
        assert np.array_equal(large.name, small.name)
        assert np.array_equal(large.parent, small.parent)
        for entry in ("x", "y", "lumen", "thinned"):
            np.testing.assert_allclose(
                getattr(large, entry), getattr(small, entry), rtol=0, atol=1e-12
            )
        assert large.record == small.record
    assert digest(in_a_box(0.005)) != digest(small)


# What a process of its own runs to grow the forest of the made-up tissue with the helpers of
# this file. It is given where the package and the tests lie, and prints the digest.
IN_A_PROCESS = """
import sys
sys.path[:0] = sys.argv[1:3]
import test_retina_side_trees as tests
print(tests.digest(tests.forest_of_the_tests()))
"""


def test_a_process_of_its_own_grows_the_same_forest(forest: side_trees.Forest) -> None:
    """The forest of the made-up tissue from a fresh process, whose numpy warns where that of
    this one raises, is the same bit for bit."""
    package = Path(vivarium_eye_vessels.__file__).resolve().parents[1]
    tests = Path(__file__).resolve().parent
    run = subprocess.run(
        [sys.executable, "-B", "-c", IN_A_PROCESS, str(package), str(tests)],
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert run.returncode == 0, (run.stdout + run.stderr)[-3000:]
    assert run.stdout.strip().splitlines()[-1] == digest(forest)


def test_a_forest_draws_no_number_and_leaves_what_it_is_given(
    forest: side_trees.Forest,
) -> None:
    """The growth of a forest moves neither the generator of numpy nor that of Python, reads
    neither, and writes to none of the arrays that it is given; it hangs on nothing that
    numpy does where it would warn."""
    given = drawn_by_hand()
    kept = {entry: values.copy() for entry, values in given.items()}
    outline = the_outline()
    for values in given.values():
        values.setflags(write=False)
    np.random.seed(5)
    random.seed(5)
    before = (np.random.get_state()[1].tolist(), random.getstate())
    with np.errstate(all="ignore"):
        again = grown(given, allowed=outside_the_centre, outline=outline)
    assert (np.random.get_state()[1].tolist(), random.getstate()) == before
    assert digest(again) == digest(forest)
    assert np.array_equal(outline, the_outline())
    for entry, values in kept.items():
        assert np.array_equal(given[entry], values), entry


##############################################
# The trees of a box                         #
##############################################


def forest_for_the_cut() -> tuple[dict[str, np.ndarray], Drawn, Box]:
    """Five trees that are written out by hand, as a mapping of arrays, the drawn nodes that
    a box is given and the box. The first tree leaves a drawn artery inside the box, with a
    node outside the box and one inside that hangs on it; the second leaves a vein outside
    the box and comes into it, with a node on its border; the port of the third lies in the
    box and is none of the drawn nodes given; the fourth leaves a vein at the place of the
    artery of the first; the fifth stands outside the box with its port."""
    trees = {
        "x": np.array([1.0, 1.0, 1.0, 1.1, 1.9, 1.6, 1.5, 0.5, 0.5, 0.9, 0.1, 0.2]),
        "y": np.array([0.1, 0.2, 0.6, 0.45, 0.0, 0.0, 0.1, -0.3, -0.4, -0.1, 0.0, 0.0]),
        "parent": np.array([-1, 0, 1, 2, -1, 4, 5, -1, 7, -1, -1, 10]),
        "tree": np.array([0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 4]),
        "vtype": np.array([ARTERY] * 4 + [VEIN] * 3 + [ARTERY] * 2 + [VEIN] + [ARTERY] * 2),
        "generation": np.array([1, 1, 2, 2, 1, 1, 1, 0, 0, 1, 1, 1]),
        "along": 0.008 * np.array([1, 2, 3, 4, 1, 2, 3, 1, 2, 1, 1, 2]),
        "beyond": 0.008 * np.array([4, 3, 2, 1, 3, 2, 1, 2, 1, 1, 2, 1]),
        "lumen": np.linspace(0.02, 0.009, 12),
        "name": np.arange(100, 112, dtype=np.uint64),
        "port_x": np.array([1.0, 2.0, 0.5, 1.0, 0.0]),
        "port_y": np.array([0.0, 0.0, -0.2, 0.0, 0.0]),
        "port_vtype": np.array([ARTERY, VEIN, ARTERY, VEIN, ARTERY]),
    }
    drawn = {
        "x": np.array([0.0, 1.0, 2.0, 1.0, 0.5]),
        "y": np.array([0.0, 0.0, 0.0, 0.0, 0.5]),
        "vtype": np.array([ARTERY, ARTERY, VEIN, VEIN, ARTERY]),
    }
    return trees, drawn, (0.4, 1.6, -0.5, 0.5)


OF_A_NODE = ("x", "y", "vtype", "name", "generation", "tree", "along", "beyond", "lumen")


def test_the_trees_of_a_box_by_hand() -> None:
    """``cut_by_node`` keeps every tree node that lies in the box, its border included,
    whatever box its port lies in. A node whose parent is not kept has none among the kept:
    the part of a tree that begins there stands without its foot. Every node names the drawn
    node that its tree leaves, where that is one of those given: a port is found by its
    place as 64-bit numbers and by its vessel type, and of two nodes given at one place the
    first is it."""
    trees, drawn, box = forest_for_the_cut()
    given = (drawn["x"], drawn["y"], drawn["vtype"])
    cut = side_trees.cut_by_node(trees, *given, box)
    kept = [0, 1, 3, 5, 6, 7, 8, 9]
    assert set(cut) == {*OF_A_NODE, "parent", "first", "port", "of_forest"}
    assert cut["of_forest"].tolist() == kept
    assert cut["parent"].tolist() == [-1, 0, -1, -1, 3, -1, 5, -1]
    assert cut["first"].tolist() == [True, False, False, False, False, True, False, True]
    assert cut["port"].tolist() == [1, 1, 1, 2, 2, -1, -1, 3]
    for entry in OF_A_NODE:
        assert np.array_equal(cut[entry], trees[entry][kept]), entry
    # a box that holds everything keeps the forest as it is
    whole = side_trees.cut_by_node(trees, *given, (-1.0, 3.0, -1.0, 1.0))
    assert whole["of_forest"].tolist() == list(range(12))
    assert np.array_equal(whole["parent"], trees["parent"])
    assert whole["port"].tolist() == [1, 1, 1, 1, 2, 2, 2, -1, -1, 3, 0, 0]
    # a last digit beside its port a drawn node is none
    beside = dict(trees, port_x=trees["port_x"].copy())
    beside["port_x"][0] = np.nextafter(1.0, 2.0)
    assert side_trees.cut_by_node(beside, *given, box)["port"].tolist()[:3] == [-1, -1, -1]
    twice = [np.append(values, values[1]) for values in given]
    assert side_trees.cut_by_node(trees, *twice, box)["port"].tolist()[:3] == [1, 1, 1]
    # and a box in which nothing stands keeps nothing
    empty = side_trees.cut_by_node(trees, *given, (5.0, 6.0, 5.0, 6.0))
    assert all(len(values) == 0 for values in empty.values())


def test_the_trees_of_a_box_of_the_grown_forest(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The cut of the forest of the made-up tissue by a box inside it, counted from the
    places of the nodes; some of what lies in the box stands without its foot. A forest is
    read as a record and as a mapping of its arrays alike, and two boxes that overlap keep
    the same nodes where both hold them."""
    given = (drawn["x"], drawn["y"], drawn["vtype"])
    box = (0.3, 1.3, -0.4, 0.75)
    cut = side_trees.cut_by_node(forest, *given, box)
    inside = (forest.x >= box[0]) & (forest.x <= box[1])
    inside &= (forest.y >= box[2]) & (forest.y <= box[3])
    kept = np.flatnonzero(inside)
    assert np.array_equal(cut["of_forest"], kept) and 500 < len(kept) < len(forest.x) / 2
    above = forest.parent[kept]
    has_parent = cut["parent"] >= 0
    assert np.array_equal(has_parent, (above >= 0) & inside[np.maximum(above, 0)])
    assert np.array_equal(kept[cut["parent"][has_parent]], above[has_parent])
    assert np.array_equal(cut["first"], above < 0)
    assert np.array_equal(cut["port"], forest.port_node[forest.tree[kept]])
    assert (~has_parent & ~cut["first"]).sum() > 3
    for entry in OF_A_NODE:
        assert np.array_equal(cut[entry], getattr(forest, entry)[kept]), entry

    entries = (*OF_A_NODE, "parent", "port_x", "port_y", "port_vtype")
    saved = {entry: getattr(forest, entry) for entry in entries}
    of_saved = side_trees.cut_by_node(saved, *given, box)
    for entry, values in cut.items():
        assert np.array_equal(of_saved[entry], values), entry

    beside = side_trees.cut_by_node(forest, *given, (0.8, 1.7, -0.9, 0.2))
    both = np.intersect1d(cut["of_forest"], beside["of_forest"])
    in_both = inside & (forest.x >= 0.8) & (forest.y <= 0.2)
    assert np.array_equal(both, np.flatnonzero(in_both)) and len(both) > 100


def test_what_the_cut_cannot_use_is_refused_by_name() -> None:
    """Refused by name: what is neither a forest nor a mapping of its arrays, a mapping that
    lacks an entry that is read, drawn arrays of two lengths or on two axes, and a box that
    is none."""
    trees, drawn, box = forest_for_the_cut()
    given = [drawn["x"], drawn["y"], drawn["vtype"]]
    with pytest.raises(ValueError, match="'forest' of the side trees is a side_trees.Forest"):
        side_trees.cut_by_node(None, *given, box)
    for entry in trees:
        lacking = {name: values for name, values in trees.items() if name != entry}
        with pytest.raises(ValueError, match=f"has an entry '{entry}', which is read here"):
            side_trees.cut_by_node(lacking, *given, box)
    one_length = "'drawn_x', 'drawn_y' and 'drawn_vtype' of the side trees have one entry"
    for short in range(3):
        arrays = [values[: 5 - (row == short)] for row, values in enumerate(given)]
        with pytest.raises(ValueError, match=one_length):
            side_trees.cut_by_node(trees, *arrays, box)
    with pytest.raises(ValueError, match=r"got the shapes \(5, 1\), \(5,\) and \(5,\)"):
        side_trees.cut_by_node(trees, given[0].reshape(5, 1), given[1], given[2], box)
    for none in ((0.4, 1.6, 0.5), (1.6, 0.4, -0.5, 0.5), (0, 10**400, 0, 1), None):
        with pytest.raises(
            ValueError, match="'box' of the side trees is four finite numbers"
        ):
            side_trees.cut_by_node(trees, *given, none)


##############################################
# The doors                                  #
##############################################


Change = Callable[[Drawn], Drawn]


def little() -> Drawn:
    """Two short vessels for the doors: an artery of six nodes, 0 to 5 from its end to its
    root, and a vein of six, 6 to 11."""
    return drawn_by_hand(
        (
            (ARTERY, 0.015, ((0.1, 0.1), (0.145, 0.1))),
            (VEIN, 0.015, ((0.1, 0.6), (0.145, 0.6))),
        ),
        piece=0.01,
    )


def few_trees(vessels: Drawn | None = None, **given: Any) -> side_trees.Forest:
    """The forest of the two short vessels, or of others, in a small box."""
    asked = dict(box=(-0.2, 0.6, -0.2, 0.9))
    return grown(little() if vessels is None else vessels, **{**asked, **given})


def put(entry: str, rows: int | list[int], value: Any) -> Change:
    """A change of drawn vessels: one value at some rows of one of their arrays."""

    def change(drawn: Drawn) -> Drawn:
        column = drawn[entry].copy()
        column[rows] = value
        return {**drawn, entry: column}

    return change


def shorter(entry: str) -> Change:
    """A change of drawn vessels: one of their arrays without its last entry."""

    def change(drawn: Drawn) -> Drawn:
        return {**drawn, entry: drawn[entry][:-1]}

    return change


def as_type(entry: str, kind: type) -> Change:
    """A change of drawn vessels: one of their arrays as numbers of another type."""

    def change(drawn: Drawn) -> Drawn:
        return {**drawn, entry: drawn[entry].astype(kind)}

    return change


def two_nodes_at_one_place(drawn: Drawn) -> Drawn:
    """Node 2 of the artery at the place of its node 1."""
    return put("x", 2, drawn["x"][1])(drawn)


def on_two_axes(drawn: Drawn) -> Drawn:
    return {**drawn, "x": drawn["x"].reshape(2, -1)}


def in_a_ring(drawn: Drawn) -> Drawn:
    """The artery with a piece more, from its root back to its node 2."""
    return {**drawn, "a": np.append(drawn["a"], 5), "b": np.append(drawn["b"], 2)}


FINITE_PLACE = "of the drawn vessels is a finite place; node"
FAR_PLACE = r"of the drawn vessels is a place within 1e\+06 mm of zero; node"
RADIUS = "'radius' of the drawn vessels is a finite number above 0; node 2 has"
VTYPE = r"'vtype' of the drawn vessels is 1 \(artery\) or 2 \(vein\); node 4 has"
NAMES_A_NODE = "of the drawn vessels names a node, 0 to 11; piece 3 names"
NUMBERS = "of the drawn vessels is one array of numbers along one axis"
WHOLE = "of the drawn vessels is one array of whole numbers along one axis"
VESSELS_REFUSED: dict[str, tuple[Change, str]] = {
    "y of another length": (shorter("y"), "'x' and 'y' of the drawn vessels.*got 12 and 11"),
    "radius of another length": (shorter("radius"), "'x' and 'radius' of the drawn vessels"),
    "vtype of another length": (shorter("vtype"), "'x' and 'vtype' of the drawn vessels"),
    "b of another length": (shorter("b"), "'a' and 'b' of the drawn vessels.*got 10 and 9"),
    "an x that is no number": (put("x", [3, 7], np.nan), f"'x' {FINITE_PLACE} 3 has"),
    "a y without end": (put("y", [4, 9], -np.inf), f"'y' {FINITE_PLACE} 4 has"),
    "an x a little too far": (put("x", [5, 9], -1.000001e6), f"'x' {FAR_PLACE} 5 has"),
    "a y beyond every retina": (put("y", 4, 1e300), f"'y' {FAR_PLACE} 4 has"),
    "a radius of 0": (put("radius", [2, 8], 0.0), RADIUS),
    "a radius that is no number": (put("radius", 2, np.nan), RADIUS),
    "a radius without end": (put("radius", 2, np.inf), RADIUS),
    "a vessel type of 0": (put("vtype", [4, 10], 0), f"{VTYPE} 0"),
    "a vessel type of 3": (put("vtype", 4, 3), f"{VTYPE} 3"),
    "an a below 0": (put("a", [3, 8], -1), f"'a' {NAMES_A_NODE} -1"),
    "a b beyond the nodes": (put("b", 3, 12), f"'b' {NAMES_A_NODE} 12"),
    "two nodes of one kind at one place": (
        two_nodes_at_one_place,
        "Two drawn nodes of one kind stand at one place.*the nodes 1 and 2 of the type 1",
    ),
    "a node that is the a of two pieces": (
        put("a", 2, 1),
        r"the end away from the root \('a'\) of one piece at the most; node 1 is that",
    ),
    "a piece from an artery to a vein": (
        put("b", 4, 6),
        "The two nodes of a piece.*of one type; piece 4 joins the nodes 4 and 6 of the types "
        "1 and 2",
    ),
    "pieces in a ring": (
        in_a_ring,
        "are trees: from every node the way from 'a' to 'b' comes to a root; that from node "
        "0 comes back to itself",
    ),
    "an x that is text": (as_type("x", str), f"'x' {NUMBERS}"),
    "a radius of truth values": (as_type("radius", bool), f"'radius' {NUMBERS}"),
    "a vessel type in fractions": (as_type("vtype", float), f"'vtype' {WHOLE}"),
    "an a in fractions": (as_type("a", float), f"'a' {WHOLE}"),
    "an x on two axes": (on_two_axes, f"'x' {NUMBERS}.*shape \\(2, 6\\)"),
}


@pytest.mark.parametrize("what", list(VESSELS_REFUSED))
def test_drawn_vessels_that_are_none_are_refused_by_name(what: str) -> None:
    """``grow`` refuses drawn vessels that are none, with the name of the entry and the
    first row that has it: arrays of other lengths than they must have, a place that is not
    finite or lies farther than a million mm from zero, a radius that is not above 0, a
    vessel type that is neither 1 nor 2, a piece that names a node which is not there or
    joins two nodes of two types, two nodes of one kind at one place, a node that is the end
    away from the root of two pieces, pieces that run in a ring, and arrays that are no
    numbers along one axis."""
    change, message = VESSELS_REFUSED[what]
    vessels = little()
    assert (len(vessels["x"]), len(vessels["a"])) == (12, 10)
    with pytest.raises(ValueError, match=message):
        grown(change(vessels))


def test_what_drawn_vessels_may_be() -> None:
    """Taken: a node of an artery and a node of a vein at one place, where the two cross in
    a node; lists in the place of arrays; whole numbers for places; and no vessel at all, or
    a node without a piece, which give a forest without a tree. Such a node is an end and
    becomes as thin as one."""
    vessels = little()
    lists = {entry: values.tolist() for entry, values in vessels.items()}
    assert digest(few_trees(lists)) == digest(few_trees())
    at_one_place = put("y", [6], vessels["y"][0])(vessels)
    assert at_one_place["x"][6] == at_one_place["x"][0]
    assert len(few_trees(at_one_place).x) > 0
    whole = drawn_by_hand(((ARTERY, 0.015, ((1.0, 0.0), (0.0, 0.0))),), piece=2.0)
    as_whole = {**whole, "x": whole["x"].astype(np.int64), "y": whole["y"].astype(np.int32)}
    assert len(whole["x"]) == 2 and digest(grown(as_whole)) == digest(grown(whole))
    # no vessel, and one node that is the end of no piece
    for nodes in (0, 1):
        few = {
            entry: values[: nodes if entry not in "ab" else 0]
            for entry, values in vessels.items()
        }
        empty = grown(few, outline=the_outline())
        assert len(few["x"]) == nodes and len(empty.x) == len(empty.port_x) == 0
        assert np.array_equal(empty.rim, the_outline())
        assert empty.thinned.tolist() == [0.5 * numbers().end_lumen * LUMEN] * nodes
        none = dict.fromkeys(THE_FOREST_OF_THE_TESTS["record"], 0)
        assert empty.record == {**none, "drawn_nodes_thinner": nodes}


NO_ANSWER = (
    "'allowed' of the side trees answers with one truth value for every place that it is "
    r"asked, as an array of booleans, or of 0 and 1, of the shape \(\d+,\); "
)


def answering(answer: Callable[[int], Any]) -> side_trees.Mask:
    """A mask whose answer hangs on the number of the places that it is asked alone."""

    def allowed(px: np.ndarray, py: np.ndarray) -> Any:
        return answer(len(px))

    return allowed


BOX_REFUSED = "'box' of the side trees is four finite numbers x0, x1, y0, y1 with x0 <= x1"
FAR_BOX = r"'box' of the side trees lies within 1e\+06 mm of zero, as the places of the drawn"
NO_POLYGON = "'outline' of the side trees is a closed polygon, an array \\(n, 2\\)"
NO_LUMEN = (
    "'capillary_lumen' of the side trees is one finite number above 0 and at most 1, mm"
)
SQUARE = np.array([[0.0, 0.0], [0.2, 0.0], [0.2, 0.2], [0.0, 0.2]])
GROW_REFUSED: dict[str, tuple[dict[str, Any], str]] = {
    "a box of three numbers": ({"box": (0.0, 1.0, 0.0)}, BOX_REFUSED),
    "a box inside out in x": ({"box": (1.0, 0.0, 0.0, 1.0)}, BOX_REFUSED),
    "a box inside out in y": ({"box": (0.0, 1.0, 1.0, 0.0)}, BOX_REFUSED),
    "a box with a side that is no number": ({"box": (0.0, np.nan, 0.0, 1.0)}, BOX_REFUSED),
    "a box that is text": ({"box": ("0", "1", "0", "1")}, BOX_REFUSED),
    "a box of truth values": ({"box": (False, True, False, True)}, BOX_REFUSED),
    "no box": ({"box": None}, BOX_REFUSED),
    "a box beyond the 64-bit numbers": ({"box": (0, 10**400, 0, 1)}, BOX_REFUSED),
    "a box beyond every retina": ({"box": (0.0, 1.0, -1e300, 0.0)}, FAR_BOX),
    "a box a little too far": ({"box": (0.0, 1.000001e6, 0.0, 1.0)}, FAR_BOX),
    "a box with too many cells": (
        {"box": (0.0, 30.0, 0.0, 30.0)},
        r"'box' of the side trees holds at most 33554432 cells of 0.005 mm.*holds 36012001",
    ),
    "a seed for a key": ({"key": 2026}, "'key' of the side trees is the key of an eye.*int"),
    "a key of another type": ({"key": np.int64(5)}, "'key' of the side trees.*got int64"),
    "an array of keys": ({"key": np.array([KEY])}, "'key' of the side trees.*got ndarray"),
    "a mask that is no function": (
        {"allowed": None},
        "'allowed' of the side trees is a function of places x and y.*got NoneType",
    ),
    "numbers of the rule as a dict": (
        {"rule": {"step": 0.01}},
        "The numbers of the side trees are a side_trees.Rule, or None.*got dict",
    ),
    "a lumen of 0": ({"capillary_lumen": 0.0}, NO_LUMEN),
    "a lumen that is no number": ({"capillary_lumen": np.nan}, NO_LUMEN),
    "a lumen that is text": ({"capillary_lumen": "0.0055"}, NO_LUMEN),
    "a lumen in micrometres": ({"capillary_lumen": 5.5}, NO_LUMEN),
    "a lumen beyond the 64-bit numbers": ({"capillary_lumen": 10**400}, NO_LUMEN),
    "an outline of two points": ({"outline": SQUARE[:2]}, NO_POLYGON),
    "an outline of three columns": ({"outline": np.zeros((5, 3))}, NO_POLYGON),
    "an outline that is text": ({"outline": SQUARE.astype(str)}, NO_POLYGON),
    "an outline that leaves the box": (
        {"outline": SQUARE + (1.7, 0.0)},
        r"'outline' of the side trees lies in the box.*point 1 is \(1.9, 0.0\)",
    ),
    "an outline with a point that is no number": (
        {"outline": np.where(SQUARE == 0.2, np.nan, SQUARE)},
        "'outline' of the side trees lies in the box.*point 1 is",
    ),
    "an outline of one place": (
        {"outline": np.zeros((5, 2))},
        "'outline' of the side trees is a closed line about a centre, longer than 0.004 mm",
    ),
    "a mask that answers nothing": (
        {"allowed": answering(lambda count: None)},
        NO_ANSWER + r"got NoneType, as an array of the type object and the shape \(\)",
    ),
    "a mask that answers for fewer places": (
        {"allowed": answering(lambda count: np.ones(count - 1, dtype=bool))},
        NO_ANSWER + r"got ndarray, as an array of the type bool and the shape \(\d+,\)",
    ),
    "a mask that answers on two axes": (
        {"allowed": answering(lambda count: np.ones((count, 1), dtype=bool))},
        NO_ANSWER + r"got ndarray, as an array of the type bool and the shape \(\d+, 1\)",
    ),
    "a mask that answers once for all places": (
        {"allowed": answering(lambda count: True)},
        NO_ANSWER + r"got bool, as an array of the type bool and the shape \(\)",
    ),
    "a mask that answers with numbers that are no truth values": (
        {"allowed": answering(lambda count: np.full(count, 2.0))},
        NO_ANSWER + r"place 0 got",
    ),
    "a mask that answers with what is no number": (
        {"allowed": answering(lambda count: np.where(np.arange(count) == 1, np.nan, 1.0))},
        NO_ANSWER + r"place 1 got",
    ),
    "a mask that answers with a word for every place": (
        {"allowed": answering(lambda count: np.full(count, "yes"))},
        NO_ANSWER + r"got ndarray, as an array of the type <U3 and the shape \(\d+,\)",
    ),
}


@pytest.mark.parametrize("what", list(GROW_REFUSED))
def test_what_grow_cannot_use_is_refused_by_name(what: str) -> None:
    """``grow`` refuses, with the name of the argument: a box that is not four finite
    numbers with x0 <= x1 and y0 <= y1, that lies farther from zero than a place may or that
    has more cells than the raster of the tree nodes may have; a key that is no
    ``numpy.uint64``; a mask that is no function or that does not answer with one truth
    value for every place; numbers of the rule that are no ``Rule``; a capillary lumen that
    is none; and an outline that is no polygon in the box."""
    given, message = GROW_REFUSED[what]
    with pytest.raises(ValueError, match=message):
        grown(little(), **given)


def test_a_mask_is_held_at_every_asking() -> None:
    """A mask is asked many times while a forest grows. One that answers rightly at its
    first askings and with nothing at a later one is refused there, by the name of the
    mask. Taken are truth values, 0 and 1 as whole numbers and as fractions, and a list of
    them, which give one forest."""
    asked: list[int] = []

    def right_at_first(askings: int) -> side_trees.Mask:
        def allowed(px: np.ndarray, py: np.ndarray) -> Any:
            asked.append(len(px))
            return everywhere(px, py) if len(asked) <= askings else None

        return allowed

    whole = few_trees(allowed=right_at_first(10**6))
    many = len(asked)
    assert many > 100
    for askings in (1, 7, many - 1):
        asked.clear()
        with pytest.raises(ValueError, match=NO_ANSWER + "got NoneType"):
            few_trees(allowed=right_at_first(askings))
        assert len(asked) == askings + 1
    for kind in (np.int64, np.float64):
        ones = answering(lambda count, kind=kind: np.ones(count, dtype=kind))
        assert digest(few_trees(allowed=ones)) == digest(whole)
    listed = few_trees(allowed=answering(lambda count: [True] * count))
    assert digest(listed) == digest(whole)


# What a number of the rule may be, stated a second time. Whole numbers with their greatest;
# numbers that have to be above 0; shares from 0 to 1 and angles from 0 to 180 degrees; every
# other number is 0 or more. And the pairs of which the first is not above the second.
MOST_WHOLE = dict(even=1000, even_long=1000, generations=10, fill_rounds=100)
ABOVE_0 = """
    step every every_branch shortest longest power per_lumen farthest fill_ratio fill_apart
    fill_same fill_every fill_per_lumen run_high end_lumen beyond law widest of_wall
    rim_lumen rim_lumen_out rim_over
""".split()
SHARES = """
    of_host wind_long wind_kept back fork_low fork_high fill_ratio fill_least fill_reach
    aim_low aim_high of_wall rim_pull rim_aside rim_taut
""".split()
DEGREES = """
    leave_long leave_short leave_sd wind turn_run turn fork_deg_low fork_deg_high fill_turn
    fill_leave aim_deg rim_turn
""".split()
IN_ORDER = (
    ("fork_low", "fork_high"),
    ("fork_deg_low", "fork_deg_high"),
    ("run_low", "run_high"),
    ("aim_low", "aim_high"),
    ("end_lumen", "widest"),
    ("rim_from_low", "rim_from_high"),
)


def refused(name: str, words: str, **changed: Any) -> None:
    """Hold that the record refuses numbers with one sentence that names ``name`` and holds
    ``words``."""
    with pytest.raises(ValueError, match=f"^Number '{name}' of the rule.* is .*{words}"):
        side_trees.Rule(**{**THE_NUMBERS_OF_THE_TESTS, **changed})


@pytest.mark.parametrize("name", list(THE_NUMBERS_OF_THE_TESTS))
def test_every_number_of_the_rule_is_refused_by_its_name(name: str) -> None:
    """Whatever kind of number the record holds under a name, it refuses there text, nothing,
    a truth value, what is no finite number, a whole number beyond every 64-bit number and a
    number below 0, and by its name; a whole number also a fraction and more than its
    greatest; a number that has to be above 0 also 0; a share more than 1 and an angle more
    than 180 degrees. At its bound it is taken."""
    for value in ("1", None, True, [1.0], np.nan, np.inf, -np.inf, 10**400, -(10**400)):
        refused(name, "", **{name: value})
    if name in MOST_WHOLE:
        most = MOST_WHOLE[name]
        for value in (-1, most + 1, 2.0):
            refused(name, f"a whole number from 0 to {most}", **{name: value})
        for value in (0, most, np.int32(3)):
            assert getattr(numbers(**{name: value}), name) == value
        return
    refused(name, "above 0" if name in ABOVE_0 else "0 or more", **{name: -1e-9})
    if name in ABOVE_0:
        refused(name, "above 0", **{name: 0.0})
    if name in SHARES:
        refused(name, "a share from 0 to 1", **{name: 1.000001})
    if name in DEGREES:
        refused(name, "an angle from 0 to 180 degrees", **{name: 180.000001})
    # where no other number stands against it, the least and the greatest are taken
    in_a_pair = {number for pair in IN_ORDER for number in pair}
    if name in SHARES and name not in in_a_pair | {"of_host", "fill_ratio"}:
        assert getattr(numbers(**{name: 1.0}), name) == 1.0
    if name in DEGREES and name not in in_a_pair:
        assert getattr(numbers(**{name: 180.0}), name) == 180.0
    if name not in ABOVE_0 + ["fill_short"] + [high for _, high in IN_ORDER]:
        assert getattr(numbers(**{name: 0.0}), name) == 0.0


def test_numbers_of_the_rule_that_do_not_go_together_are_refused() -> None:
    """Refused by the name of one of them: two numbers of a pair the wrong way round; a
    shortest length that is not below the longest, and that of the filling above its
    longest; a length that a branch can run, or on which it looks for a bend, of more than
    1,000 steps, which is what a step that is next to nothing comes to; a curve of a longest
    branch that is tighter than a step
    or than that of a shortest one, and arms of the filling that are planned shorter than a
    shortest branch, where they are not 0; branches that leave nearer to each other than a
    step; a clearance of more than 0.5 mm; more than 0.95 from class to class of the filling;
    a power above 10; and a branch of a branch of more than 0.7 of what its host has left. The
    last number that is taken stands beside each."""
    for low, high in IN_ORDER:
        value = 1.01 * THE_NUMBERS_OF_THE_TESTS[high]
        refused(high, f"not below '{low}'", **{low: value})
        same = numbers(**{low: THE_NUMBERS_OF_THE_TESTS[high]})
        assert getattr(same, low) == getattr(same, high)
    refused("longest", "above 'shortest'", shortest=0.213)
    assert numbers(shortest=0.2129, fill_fan=0.0).shortest == 0.2129
    refused("fill_long", "0 or not below 'fill_short'", fill_short=1.62)
    assert numbers(fill_long=0.0).fill_long == 0.0
    lengths = ("longest", "fill_long", "fill_fan", "run_high", "aim_most", "rim_ends")
    for name in (*lengths, "rim_from_high", "bend_within"):
        refused(name, r"at most 1000 steps of a branch \('step', 0.008 mm\)", **{name: 8.001})
        assert getattr(numbers(**{name: 8.0}), name) == 8.0
    refused("longest", "at most 1000 steps", step=1e-320)
    refused("curve_long", "0 or not below 'step'", curve_long=0.0079, curve_short=0.0)
    refused("curve_long", "0 or not below 'curve_short'", curve_long=0.049)
    assert numbers(curve_long=0.008, curve_short=0.008).curve_long == 0.008
    refused("fill_fan", "0 or not below 'shortest'", fill_fan=0.059)
    assert numbers(fill_fan=0.06).fill_fan == 0.06
    for name in ("every", "every_branch"):
        refused(name, "not below a step of a branch", **{name: 0.0079})
        assert getattr(numbers(**{name: 0.008}), name) == 0.008
    refused("fill_every", "a share of 'fill_short' that is not below a step", fill_every=0.02)
    assert numbers(fill_every=0.02, fill_long=0.0).fill_every == 0.02
    for name, most, words in (
        ("clear_short", 0.5, "at most 0.5 mm"),
        ("clear_long", 0.5, "at most 0.5 mm"),
        ("rim_clear", 0.5, "at most 0.5 mm"),
        ("fill_ratio", 0.95, "at most 0.95 of the longest length of a class"),
        ("power", 10.0, "at most 10.0 as a power"),
        ("of_host", 0.7, "at most 0.7 of what the host has left"),
    ):
        refused(name, words, **{name: most + 1e-6})
        assert getattr(numbers(**{name: most}), name) == most


def test_the_record_of_the_numbers_and_what_it_takes() -> None:
    """The record cannot be written to, and a name that it does not have is an error of the
    record. It takes numbers of numpy and whole numbers for lengths, and the forest that is
    grown with them is that of the numbers of Python. Numbers without measure that it takes
    give a forest of finite numbers all the same."""
    rule = numbers()
    with pytest.raises(dataclasses.FrozenInstanceError):
        rule.step = 0.02  # type: ignore[misc]
    with pytest.raises(TypeError, match="unexpected keyword argument 'reach'"):
        side_trees.Rule(reach=1.0)  # type: ignore[call-arg]
    # a number of numpy that has fewer digits than one of Python stays what it is
    of_numpy, of_python = {}, {}
    for name, value in THE_NUMBERS_OF_THE_TESTS.items():
        short = np.int16(value) if name in WHOLE_NUMBERS else np.float32(value)
        of_numpy[name], of_python[name] = short, short.item()
    for one_kind, other in (
        (side_trees.Rule(**of_numpy), side_trees.Rule(**of_python)),
        (numbers(farthest=1), numbers(farthest=1.0)),
    ):
        assert digest(few_trees(rule=one_kind)) == digest(few_trees(rule=other))
    lengths = ("every", "per_lumen", "beyond", "ease", "curve_long", "thin")
    for name in ("uneven", "room", "fill_apart", *lengths):
        forest = few_trees(rule=numbers(**{name: 1e300}))
        for values in (forest.x, forest.y, forest.lumen, forest.thinned):
            assert np.isfinite(values).all(), name


def test_a_forest_that_grows_without_measure_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Numbers of the rule that lay more tree nodes in a box, or plan more branches, than
    the module holds are refused while the trees grow, by what lets branches leave too often
    or stand too near. The bound is 2^22; here it is a small one."""
    assert side_trees._MOST_NODES == 1 << 22
    monkeypatch.setattr(side_trees, "_MOST_NODES", 200)
    with pytest.raises(ValueError, match="lay more than 200 tree nodes in this box.*'every'"):
        forest_of_the_tests()
    monkeypatch.setattr(side_trees, "_MOST_NODES", 20)
    rule = numbers(**ONE_BRANCH_A_TREE, run_low=0.0, run_high=0.001)
    with pytest.raises(ValueError, match="plan more than 20 branches in this box.*'every'"):
        grown(alone(0.010), box=ABOUT_THE_ONE, rule=rule)


##############################################
# The module, read as its source             #
##############################################


def test_what_the_module_gives_to_others_and_how_it_is_written() -> None:
    """The names that the module defines without an underscore; every function, a nested one
    too, with a type hint on every argument and on what it returns; a docstring on the
    module, on every function and on every record of it; and every number of the rule with a
    line that says what it is."""
    path = Path(side_trees.__file__)
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    defined: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            defined.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                found = target.elts if isinstance(target, ast.Tuple) else [target]
                defined.update(name.id for name in found if isinstance(name, ast.Name))
    assert {name for name in defined if not name.startswith("_")} == {
        *("ARTERY", "VEIN", "Box", "Mask", "Rule", "Forest", "grow", "cut_by_node"),
        *("STREAM_PORT", "STREAM_WAY", "STREAM_CHILD", "STREAM_NODE"),
    }
    assert (side_trees.ARTERY, side_trees.VEIN) == (ARTERY, VEIN)
    assert ast.get_docstring(tree)
    functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    assert len(functions) > 50
    for function in functions:
        arguments = function.args
        every = arguments.posonlyargs + arguments.args + arguments.kwonlyargs
        every += [extra for extra in (arguments.vararg, arguments.kwarg) if extra is not None]
        assert function.returns is not None, function.name
        for argument in every:
            named = argument.annotation is not None or argument.arg in ("self", "cls")
            assert named, function.name
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            assert ast.get_docstring(node), node.name
    lines = text[text.index("class Rule:") : text.index("def __post_init__")].splitlines()
    for name in THE_NUMBERS_OF_THE_TESTS:
        (line,) = (line for line in lines if line.startswith(f"    {name}: "))
        assert "  # " in line, name


def test_every_hash_of_the_module_is_asked_under_a_stream_of_its_own() -> None:
    """Every random number of a forest is a hash, asked under one of the four streams that
    the module reads by their names; it asks for no other, and none with ``any_stream``."""
    tree = ast.parse(Path(side_trees.__file__).read_text(encoding="utf-8"))
    streams = {
        node.targets[0].id: ast.unparse(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id.startswith("STREAM_")
    }
    assert streams == {
        f"STREAM_{use.upper()}": f"tissue.STREAMS['side_tree_{use}']"
        for use in ("port", "way", "child", "node")
    }
    asked = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
    asked = [call for call in asked if ast.unparse(call.func).startswith("tissue.")]
    of_a_stream = 0
    for call in asked:
        function = ast.unparse(call.func)
        assert "any_stream" not in {keyword.arg for keyword in call.keywords}
        if function in ("tissue.cell_names", "tissue.noise"):
            continue
        assert function in ("tissue.hash_u64", "tissue.hash01", "tissue.hash_normal") or (
            function == "tissue.waves"
        )
        second = ast.unparse(call.args[1])
        # a draw of the ports is written once for its two numbers
        assert second in streams or second == "*draw", second
        of_a_stream += 1
    assert of_a_stream > 25
    assert "draw = (STREAM_PORT, side + 2, number)" in ast.unparse(tree)
