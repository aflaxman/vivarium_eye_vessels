"""The ways on which a bed in lines drains (``retina/downhill.py``), on branches, edges and noises
that are made here.

The module is given the nodes of branches, each with the node before it on the way to its foot,
how far places lie outside the inner edge of the bed, and the height of a noise in the cells of a
lattice. It returns the directions in which the bed drains and the cells in which a line runs.

What the rule says is stated here a second time, for one place or one cell at a time and without
a library: what it costs to drain from a place (``cost_by_hand``), how a direction leads round the origin
(``to_a_foot``) and turns beside the edge (``turned_by_hand``), to which cell a way goes on
(``onward_by_hand``) and how many cells drain through one (``walked``). Beside that stand the
consequences that can be said by hand: the angle at which ways meet a branch, where the tissue
between two feet is divided, that ways which meet stay together and end on a branch, and how far
away what a cell reads can lie at the most.

The numbers of the rule stand here a second time as well (``THE_NUMBERS_OF_THE_TESTS``) and are
not the defaults of the module, and the side of a cell is another than in a field. With them a way
round the origin counts as any other does, and a line needs no more at the inner edge than
elsewhere: the tests that hold these two rules turn them on.

The tests run while numpy raises wherever it would warn, as it does in a simulation and in a run
of all tests.
"""

import ast
import dataclasses
import math
from pathlib import Path
from typing import Any, Callable, Iterator, NamedTuple

import numpy as np
import pytest
from scipy import ndimage

from vivarium_eye_vessels.retina import downhill

Field = Callable[[np.ndarray, np.ndarray], np.ndarray]

SIDE = 0.006  # mm
# The numbers of the rule in this file, all of them: a number that is renamed, or goes, is one
# here as well. 16 cells have to drain through a cell before a line runs there.
THE_NUMBERS_OF_THE_TESTS: dict[str, Any] = dict(
    from_mm2=16 * SIDE**2,
    road=0.6,
    reach=0.5,
    weak=0.2,
    weak_mm=(0.15, 0.55),
    edge_mm=0.12,
    around=1.0,
    around_edge=1.0,
    around_edge_mm=0.2,
    from_edge=1.0,
    from_edge_mm=0.2,
    hold_mm=(0.05, 0.2),
    hold_over_mm=0.06,
    free=0.5,
    free_deg=20.0,
    free_lengths=(0.1, 0.3),
    across=0.2,
    shortest_mm=0.0,
)
ENOUGH = 16


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise where
    it would otherwise warn."""
    with np.errstate(all="raise"):
        yield


def numbers(**changed: Any) -> downhill.Rule:
    """The rule of this file, with some of its numbers set otherwise."""
    return downhill.Rule(**{**THE_NUMBERS_OF_THE_TESTS, **changed})


##############################################
# Branches and lattices made for the tests   #
##############################################


class Branches(NamedTuple):
    """Nodes, each with the row of the one before it on the way to its foot, -1 for a foot."""

    x: np.ndarray
    y: np.ndarray
    parent: np.ndarray


def branches(*ways: list[tuple[float, float]], onto: tuple[int, ...] = ()) -> Branches:
    """Every way as a branch from its first point, a node every point. The first node of the way
    ``k`` hangs on the row ``onto[k]``, or is a foot where that is -1 or is not said."""
    x, y, parent = [], [], []
    for k, way in enumerate(ways):
        before = onto[k] if k < len(onto) else -1
        for one, other in way:
            x.append(one)
            y.append(other)
            parent.append(before)
            before = len(x) - 1
    return Branches(np.array(x, float), np.array(y, float), np.array(parent, np.int64))


def straight(
    begin: tuple[float, float], end: tuple[float, float], step: float = 0.01
) -> list[tuple[float, float]]:
    """Points from one to another, about ``step`` mm from each other."""
    parts = max(int(round(math.dist(begin, end) / step)), 1)
    at = np.linspace(0.0, 1.0, parts + 1)
    return [
        (begin[0] + t * (end[0] - begin[0]), begin[1] + t * (end[1] - begin[1]))
        for t in at.tolist()
    ]


def in_another_order(given: Branches, seed: int) -> Branches:
    """The same branches with their rows in no order."""
    order = np.random.default_rng(seed).permutation(len(given.x))
    row = np.empty(len(order), dtype=np.int64)
    row[order] = np.arange(len(order))
    before = given.parent[order]
    parent = np.where(before >= 0, row[before], -1)
    return Branches(given.x[order], given.y[order], parent)


def no_branches() -> Branches:
    """A bed without a foot."""
    return Branches(np.zeros(0), np.zeros(0), np.zeros(0, dtype=np.int64))


def some_crowns(
    seed: int, count: int = 14, within: float = 0.9, step: float = 0.01
) -> Branches:
    """Crowns of one to five straight branches about feet that lie at random, with a node about
    every ``step`` mm."""
    rng = np.random.default_rng(seed)
    ways: list[list[tuple[float, float]]] = []
    onto: list[int] = []
    nodes = 0
    for _ in range(count):
        foot = tuple(rng.uniform(-within, within, 2).tolist())
        ways.append([foot])
        onto.append(-1)
        at_foot, nodes = nodes, nodes + 1
        for _ in range(int(rng.integers(0, 6))):
            turn, long = rng.uniform(-math.pi, math.pi), rng.uniform(0.03, 0.25)
            tip = (foot[0] + long * math.cos(turn), foot[1] + long * math.sin(turn))
            arm = straight(foot, tip, step)[1:]
            ways.append(arm)
            onto.append(at_foot)
            nodes += len(arm)
    return in_another_order(branches(*ways, onto=tuple(onto)), seed)


class Cells(NamedTuple):
    """A lattice as the module takes one: its first cell and how many there are."""

    first: tuple[int, int]
    shape: tuple[int, int]

    def middles(self) -> tuple[np.ndarray, np.ndarray]:
        """The x and the y (mm) of the middles of the cells."""
        of = [(i + np.arange(n) + 0.5) * SIDE for i, n in zip(self.first, self.shape)]
        return tuple(np.meshgrid(*of, indexing="ij"))


def about(half: float) -> Cells:
    """The lattice of a square of twice ``half`` mm about the origin."""
    n = int(math.ceil(half / SIDE))
    return Cells((-n, -n), (2 * n, 2 * n))


def flow_of(
    given: Branches,
    cells: Cells,
    rule: downhill.Rule,
    outside: Field | None = None,
) -> downhill.Flow:
    """How a bed drains to branches in the cells of a lattice."""
    at = (SIDE, cells.first, cells.shape)
    return downhill.towards_the_feet(*at, given.x, given.y, given.parent, outside, rule)


def off_by(angle: np.ndarray, other: np.ndarray | float) -> np.ndarray:
    """How far (degrees) directions are off from others."""
    return np.abs(np.degrees((angle - other + math.pi) % (2.0 * math.pi) - math.pi))


##############################################
# What it costs to drain from a place        #
##############################################


def on_the_way_down(given: Branches, node: int) -> list[int]:
    """The nodes from one to its foot, both among them."""
    way = [node]
    while given.parent[way[-1]] >= 0:
        way.append(int(given.parent[way[-1]]))
    return way


def as_far_as(one: tuple[float, float], other: tuple[float, float], around: float) -> float:
    """How far it is from one place to another where a mm round the origin counts ``around`` times
    one towards it: the side of a triangle that has the origin for its third corner and there
    ``around`` times the angle between the two, on the shorter way round."""
    r, s = math.hypot(*one), math.hypot(*other)
    turn = abs(math.atan2(one[1], one[0]) - math.atan2(other[1], other[0]))
    turn = around * min(turn, 2.0 * math.pi - turn)
    return math.sqrt(max(r**2 + s**2 - 2.0 * r * s * math.cos(turn), 0.0))


def cost_by_hand(
    given: Branches, place: tuple[float, float], rule: downhill.Rule, around: float = 1.0
) -> tuple[float, bool]:
    """The rule a second time, for one place: of the branches within reach, or of the 96 nodes
    of them that lie the nearest, the node that costs the least."""
    x, y = given.x, given.y
    along, foot = [], []
    for node in range(len(x)):
        way = on_the_way_down(given, node)
        along.append(
            math.fsum(math.dist((x[a], y[a]), (x[b], y[b])) for a, b in zip(way, way[1:]))
        )
        foot.append(way[-1])
    long: dict[int, float] = {}
    for node in range(len(x)):
        before = given.parent[node]
        piece = 0.0 if before < 0 else math.dist((x[node], y[node]), (x[before], y[before]))
        long[foot[node]] = long.get(foot[node], 0.0) + piece
    away = sorted((as_far_as((x[n], y[n]), place, around), n) for n in range(len(x)))
    most = 2.0 * rule.reach + rule.weak
    costs = [most]
    for far, node in away[:96]:
        if far >= rule.reach:
            break
        low, high = rule.weak_mm
        share = min(max((high - long[foot[node]]) / (high - low), 0.0), 1.0)
        costs.append(far + rule.road * along[node] + rule.weak * share)
    return min(costs), len(costs) > 1


def test_the_ways_along_the_branches() -> None:
    """How far a node is from its foot along the branches, and how long all branches of its crown
    are together, whatever the order of the rows; a chain of 200 nodes is followed to its end.
    """
    chain = branches([(0.01 * k, 0.0) for k in range(200)], [(3.0, 3.0)])
    for given in (some_crowns(3), in_another_order(chain, 5), chain):
        far, crown = downhill._along_the_branches(*given)
        for node in range(len(given.x)):
            way = on_the_way_down(given, node)
            steps = [
                math.dist(*((given.x[k], given.y[k]) for k in s)) for s in zip(way, way[1:])
            ]
            assert far[node] == pytest.approx(math.fsum(steps), abs=1e-12)
            of_it = [
                math.dist(*((given.x[k], given.y[k]) for k in (n, given.parent[n])))
                for n in range(len(given.x))
                if given.parent[n] >= 0 and on_the_way_down(given, n)[-1] == way[-1]
            ]
            assert crown[node] == pytest.approx(math.fsum(of_it), abs=1e-12)
    assert far.max() == pytest.approx(1.99) and crown.max() == pytest.approx(1.99)


@pytest.mark.parametrize("seed", (1, 2))
def test_what_it_costs_to_drain_from_a_place(seed: int) -> None:
    """A place drains to the node that costs the least: the way to it, a share of the way from
    there along the branches, and more for a small crown. Out of reach of every branch it costs
    the most that any place can."""
    given, rule = some_crowns(seed), numbers()
    places = np.random.default_rng([seed, 9]).uniform(-1.6, 1.6, (400, 2))
    cost, near = downhill._costs(*given, places, rule, 1.0)
    by_hand = [cost_by_hand(given, tuple(place), rule) for place in places.tolist()]
    np.testing.assert_allclose(cost, [c for c, _ in by_hand], rtol=1e-9)
    np.testing.assert_array_equal(near, [n for _, n in by_hand])
    assert 40 < near.sum() < 360, "places within reach and out of it"
    assert cost[~near] == pytest.approx(2.0 * rule.reach + rule.weak)
    # crowns of every strength are among them, and each part of the cost decides something
    for without in (dict(road=0.0), dict(weak=0.0), dict(reach=0.1)):
        other, _ = downhill._costs(*given, places, numbers(**without), 1.0)
        assert np.count_nonzero(np.abs(other - cost) > 1e-6) > 40, without


@pytest.mark.parametrize("around", (0.2, 0.45, 0.75, 0.99))
def test_a_way_round_the_origin_costs_less_than_one_towards_it(around: float) -> None:
    """A mm round the origin counts ``around`` times one towards it, for how far a node lies and
    for whether it lies within reach, and every node is found on the shorter way round, wherever
    about the origin the place and the node lie. The way along the branches and the strength of a
    crown count as they do without."""
    given = some_crowns(4, step=0.12)
    rule = numbers(reach=0.32)
    turn = np.linspace(-math.pi, math.pi, 49)
    far = np.resize([0.0, 0.002, 0.15, 0.4, 0.7, 1.1], len(turn))
    ring = np.column_stack([far * np.cos(turn), far * np.sin(turn)])
    on_the_axes = [(-0.4, 0.0), (-0.4, -0.0), (0.4, -0.0), (0.0, 0.4), (-0.0, -0.4)]
    some = np.random.default_rng(6).uniform(-1.3, 1.3, (400, 2))
    places = np.vstack([ring, on_the_axes, some])
    # so few lie within reach of a place that every one of them is asked
    for place in places.tolist():
        within = [as_far_as(at, tuple(place), around) for at in zip(given.x, given.y)]
        assert np.count_nonzero(np.array(within) < rule.reach) < 48
    cost, near = downhill._costs(*given, places, rule, around)
    by_hand = [cost_by_hand(given, tuple(place), rule, around) for place in places.tolist()]
    np.testing.assert_allclose(cost, [c for c, _ in by_hand], rtol=1e-9)
    np.testing.assert_array_equal(near, [n for _, n in by_hand])
    assert 40 < near.sum() < len(near) - 40, "places within reach and out of it"
    as_elsewhere, less = downhill._costs(*given, places, rule, 1.0)
    assert (cost <= as_elsewhere + 1e-12).all() and (near >= less).all()
    assert around > 0.9 or np.count_nonzero(cost < as_elsewhere - 0.01) > 40


def test_every_place_is_asked_however_many_there_are() -> None:
    """The places are asked some 30,000 at a time. What one costs does not hang on where it stands
    among them, to the last of 70,000."""
    given, rule = some_crowns(1), numbers()
    places = np.random.default_rng(3).uniform(-1.6, 1.6, (700, 2))
    for around in (1.0, 0.6):
        cost, near = downhill._costs(*given, places, rule, around)
        of_all, within_reach = downhill._costs(
            *given, np.tile(places, (100, 1)), rule, around
        )
        np.testing.assert_array_equal(of_all, np.tile(cost, 100))
        np.testing.assert_array_equal(within_reach, np.tile(near, 100))
        assert len(of_all) > 2 * downhill._AT_ONCE and 0 < near.sum() < len(near)


def test_of_many_nodes_within_reach_the_nearest_are_asked() -> None:
    """No more than 96 nodes are asked for one place: a foot that would cost less than the
    branches beside a place is not asked for where 96 nodes of them lie nearer."""
    rule = numbers(weak=0.0, road=1.0)
    place = np.array([[0.0, 0.0]])
    # a branch that winds about the place, nearer and nearer, and whose foot is far away along it
    arc = [
        ((0.12 - 0.003 * t) * math.cos(t), (0.12 - 0.003 * t) * math.sin(t))
        for t in np.linspace(0.0, 6.0, 300).tolist()
    ]
    away = [(0.12 + 0.01 * k, 0.0) for k in range(20, 0, -1)]
    for some, cheaper in ((60, True), (200, False)):
        given = branches(away + arc[:some], [(-0.15, -0.15)])
        cost, near = downhill._costs(*given, place, rule, 1.0)
        far = math.hypot(0.15, 0.15)
        assert near[0] and cost_by_hand(given, (0.0, 0.0), rule)[0] == pytest.approx(cost[0])
        assert (cost[0] == pytest.approx(far)) == cheaper, some


##############################################
# The directions                             #
##############################################


def test_a_bed_drains_to_the_foot_that_lies_there() -> None:
    """About a foot alone every place within reach drains straight to it, from every side, and
    none beyond. The slope is that of a cost that is smoothed and is read on cells four times as
    wide as those of the lines."""
    foot, rule = (0.07, -0.04), numbers()
    cells = about(0.8)
    flow = flow_of(branches([foot]), cells, rule)
    x, y = cells.middles()
    away = np.hypot(x - foot[0], y - foot[1])
    there = np.arctan2(foot[1] - y, foot[0] - x)
    ring = (away > 0.2) & (away < rule.reach - 0.1)
    assert flow.runs[ring].all() and ring.sum() > 10_000
    assert off_by(flow.angle, there)[ring].max() < 1.5
    wide = 4 * SIDE
    assert flow.drains[away < rule.reach - wide].all()
    assert not flow.drains[away > rule.reach + wide].any()
    beyond = away > rule.reach + 0.3
    assert beyond.any() and not flow.runs[beyond].any() and (flow.angle[beyond] == 0.0).all()


@pytest.mark.parametrize("road", (0.0, 0.6, 0.85))
def test_ways_meet_a_branch_aslant(road: float) -> None:
    """Beside a long branch a place drains to it at the angle whose cosine is ``road``, turned to
    the foot: a mm along the branch costs so much of one beside it. So ways run into a branch as
    small streams do, and with a ``road`` of 0 they would stand square to it."""
    arm = branches(straight((-0.6, 0.0), (0.9, 0.0)))
    cells = about(0.4)
    flow = flow_of(arm, cells, numbers(road=road))
    x, y = cells.middles()
    beside = (np.abs(x) < 0.15) & (np.abs(y) > 0.1) & (np.abs(y) < 0.2)
    down = np.where(y > 0.0, -1.0, 1.0)
    # towards the branch and towards the foot, which lies at the smaller x
    due = np.arctan2(down * math.sqrt(1.0 - road**2), -road)
    assert off_by(flow.angle, due)[beside].max() < 1.5
    assert off_by(due, down * math.pi / 2.0)[beside].min() == pytest.approx(
        math.degrees(math.asin(road))
    )


@pytest.mark.parametrize("small, shift", ((0.6, 0.0), (0.35, 0.05), (0.1, 0.1)))
def test_a_strong_gathering_takes_more_of_the_bed_than_a_weak_one(
    small: float, shift: float
) -> None:
    """Of the tissue between two feet each takes its half where both crowns are strong. A crown
    whose branches are no longer than the first of ``weak_mm`` costs ``weak`` more, so that the
    divide between the two feet lies half of that nearer to it; one half way to the second of
    them half as much."""
    # crowns whose branches lead away from each other: between the feet nothing else lies
    far = straight((-0.2, 0.0), (-0.2, 0.6))
    near = straight((0.2, 0.0), (0.2, small))
    given = branches(far, near)
    rule = numbers(road=1.0)
    cells = about(0.3)
    flow = flow_of(given, cells, rule)
    x, y = cells.middles()
    row = np.flatnonzero(np.abs(y[0]) < 0.51 * SIDE)[0]
    between = np.abs(x[:, row]) < 0.17
    right = np.cos(flow.angle[between, row]) > 0.0
    turns = np.flatnonzero(np.diff(right))
    assert len(turns) == 1 and not right[0] and right[-1]
    assert x[between, row][turns[0]] == pytest.approx(shift, abs=1.5 * SIDE)


def smoothed_by_hand(values: np.ndarray, step: float, width: float) -> np.ndarray:
    """A profile that lies ``step`` mm from value to value, smoothed with a bell that is cut at
    four of its widths; as much as that is missing at either end."""
    far = np.arange(-int(round(4.0 * width / step)), int(round(4.0 * width / step)) + 1)
    bell = np.exp(-0.5 * (far * step / width) ** 2)
    return np.convolve(values, bell / bell.sum(), mode="valid")


def test_on_the_divide_between_two_feet_the_direction_turns_by_degrees() -> None:
    """Between two feet that are alike the ways of either side lead away from the divide. The
    cost and the directions that follow from it are smoothed, each with a bell of 0.03 mm: so
    the direction does not leap there but turns, over a tenth of a mm, from the one foot to the
    other, and lines that begin near a divide do not lie back to back."""
    cells = about(0.55)
    flow = flow_of(branches([(-0.4, 0.0)], [(0.4, 0.0)]), cells, numbers(reach=0.9))
    x, y = cells.middles()
    row = np.flatnonzero(np.abs(y[0] - 0.2) < 0.51 * SIDE)[0]
    at, step = float(y[0, row]), 0.0005
    # the slope across the divide and along it, on a line between the feet
    fine = step * np.arange(-1000, 1001)
    to_a_foot = np.hypot(0.4 - np.abs(fine), at)
    across = smoothed_by_hand(np.sign(fine) * (0.4 - np.abs(fine)) / to_a_foot, step, 0.03)
    down = smoothed_by_hand(-at / to_a_foot, step, 0.03)
    long = np.hypot(across, down)
    across, down = (smoothed_by_hand(v / long, step, 0.03) for v in (across, down))
    middle = step * (np.arange(len(across)) - len(across) // 2)
    near = np.flatnonzero(np.abs(x[:, row]) < 0.15)
    by_hand = np.interp(x[near, row], middle, np.unwrap(np.arctan2(down, across)))
    assert off_by(flow.angle[near, row], by_hand).max() < 3.0
    # from the one to the other it turns by more than 100 degrees, and nowhere by 20 at once
    turns = np.abs(np.diff(np.degrees(np.unwrap(flow.angle[near, row]))))
    assert turns.sum() > 100.0 and turns.max() < 20.0


def to_a_foot(
    x: np.ndarray, y: np.ndarray, foot: tuple[float, float], around: float
) -> np.ndarray:
    """The rule a second time: the direction (radians) in which a place drains to a foot alone
    where a mm round the origin counts ``around`` times one towards it. In the triangle with
    ``around`` times the angle at the origin the way is straight; what of it leads round the
    origin is longer by 1 / ``around`` in the plane."""
    r, at = np.hypot(x, y), np.arctan2(y, x)
    turn = (math.atan2(foot[1], foot[0]) - at + math.pi) % (2.0 * math.pi) - math.pi
    far = math.hypot(*foot)
    out, round_it = far * np.cos(around * turn) - r, far * np.sin(around * turn) / around
    return at + np.arctan2(round_it, out)


def where_nothing_is_smoothed(
    x: np.ndarray, y: np.ndarray, foot: tuple[float, float]
) -> np.ndarray:
    """The places of a lattice at which the bells that smooth the cost and the ways turn no way
    to a foot alone: well inside its border, not near the foot or the origin, and not beside the
    line behind the origin on which both ways round it are alike."""
    inside = (np.abs(x) < 0.6) & (np.abs(y) < 0.6)
    across = np.abs(x * foot[1] - y * foot[0]) / math.hypot(*foot)
    behind = (x * foot[0] + y * foot[1] < 0.0) & (across < 0.15)
    away = np.hypot(x - foot[0], y - foot[1])
    return inside & (np.hypot(x, y) > 0.15) & (away > 0.15) & ~behind


@pytest.mark.parametrize("around", (0.4, 0.75, 1.0))
@pytest.mark.parametrize("degrees", (10.0, 100.0, 180.0, 265.0))
def test_ways_lead_round_the_origin(around: float, degrees: float) -> None:
    """To a foot alone every place drains on the way that is the shortest where a mm round the
    origin counts less than one towards it: such ways bow out round the origin, the more the less
    it counts, on whichever side of the origin the foot lies; and where it counts the same they
    are straight."""
    foot = tuple(0.5 * of(math.radians(degrees)) for of in (math.cos, math.sin))
    cells = about(0.9)
    flow = flow_of(branches([foot]), cells, numbers(reach=2.0, around=around))
    x, y = cells.middles()
    among = where_nothing_is_smoothed(x, y, foot)
    assert among.sum() > 25_000 and flow.runs[among].all()
    due = to_a_foot(x, y, foot, around)
    assert off_by(flow.angle, due)[among].max() < 3.0
    # how far the ways lead off the straight one, at the most
    straight_there = np.arctan2(foot[1] - y, foot[0] - x)
    bow = off_by(due, straight_there)[among].max()
    assert bow < 1e-6 if around == 1.0 else bow > 15.0


@pytest.mark.parametrize(
    "held, share", ((-0.1, 1.0), (0.0, 1.0), (0.2, math.exp(-1.0)), (9.0, 0.0))
)
def test_at_the_edge_ways_lead_round_the_origin_by_another_number(
    held: float, share: float
) -> None:
    """At the inner edge and inside it a mm round the origin counts ``around_edge`` times one
    towards it. Farther outside the direction goes over to that of ``around``: it is that of the
    two, each by its share, and the share of the edge fades as a bell of ``around_edge_mm``. How
    far a place lies outside is one number everywhere here, so that no way turns along the edge.
    """
    foot, cells = (0.4, 0.3), about(0.9)
    rule = numbers(reach=2.0, around=0.8, around_edge=0.35, around_edge_mm=0.2)
    flow = flow_of(branches([foot]), cells, rule, lambda x, y: np.full(x.shape, held))
    x, y = cells.middles()
    ways = [to_a_foot(x, y, foot, number) for number in (rule.around_edge, rule.around)]
    due = np.arctan2(
        *(share * of(ways[0]) + (1.0 - share) * of(ways[1]) for of in (np.sin, np.cos))
    )
    among = where_nothing_is_smoothed(x, y, foot)
    assert off_by(flow.angle, due)[among].max() < 4.0 and among.sum() > 25_000
    # the two numbers lead to ways that differ by more than that
    assert off_by(*ways)[among].max() > 20.0
    # without an edge every place drains as one far outside it
    without = flow_of(branches([foot]), cells, rule)
    assert off_by(without.angle, ways[1])[among].max() < 3.0


def test_a_bed_without_a_foot_drains_nowhere() -> None:
    """Without a branch no cell has a direction and none lies within reach, and no line runs,
    whether a way round the origin counts as any other does or not."""
    cells, rule = about(0.2), numbers()
    for asked in (numbers(around=0.6, around_edge=0.4), rule):
        flow = flow_of(no_branches(), cells, asked, lambda x, y: x + 0.1)
        for what in (flow.runs, flow.drains, flow.ends):
            assert what.shape == cells.shape and not what.any()
        assert (flow.angle == 0.0).all()
    noise = np.random.default_rng(4).normal(size=cells.shape)
    every = np.ones(cells.shape, dtype=bool)
    assert not downhill.streams(flow, flow.angle, noise, every, SIDE, rule).any()


def test_a_way_ends_within_one_cell_of_a_node() -> None:
    """The cells in which a way ends are those of the nodes and the four beside each of them; a
    node beside the lattice ends none in it. Were they more, a line would come to its end before
    it is near enough to a fine branch to stand on it (``test_retina_lines.py``)."""
    cells = Cells((-7, 5), (30, 26))
    given = branches([(0.031, 0.101)], [(-0.0401, 0.031)], [(0.5, 0.1)])
    flow = flow_of(given, cells, numbers())
    due = np.zeros(cells.shape, dtype=bool)
    for x, y in zip(given.x, given.y):
        i, j = math.floor(x / SIDE) + 7, math.floor(y / SIDE) - 5
        for k in range(cells.shape[0]):
            for m in range(cells.shape[1]):
                due[k, m] |= abs(k - i) + abs(m - j) <= 1 and i < cells.shape[0]
    np.testing.assert_array_equal(flow.ends, due)
    assert 5 < due.sum() < 10, "the second node lies at a corner of the lattice"


##############################################
# Beside the inner edge                      #
##############################################


def turned_by_hand(
    way: tuple[float, float], out: tuple[float, float], outside: float, edge: float
) -> tuple[float, float]:
    """The rule a second time, for one place: a direction of the length 1, ``outside`` mm outside
    an edge that lies towards minus ``out``, turned along that edge."""
    away = way[0] * out[0] + way[1] * out[1]
    side = (-out[1], out[0])
    beside = way[0] * side[0] + way[1] * side[1]
    off = min(max(outside / edge, 0.0), 16.0)
    wide = math.exp(-((off / 2.0) ** 2))
    away *= 1.0 - (wide if away < 0.0 else math.exp(-(off**2)))
    turned = math.copysign(math.sqrt(max(1.0 - away**2, 0.0)), beside)
    beside = wide * turned + (1.0 - wide) * beside
    return (
        away * out[0] + beside * side[0],
        away * out[1] + beside * side[1],
    )


@pytest.mark.parametrize("towards", (0.0, 30.0, 110.0, 200.0, 290.0))
def test_beside_the_inner_edge_the_ways_turn_along_it(towards: float) -> None:
    """At the inner edge a direction runs along it, to the side to which it leans; farther out it
    turns back to what it was, sooner where it leads away from the edge than where it leads
    towards it. The edge is a straight one here, square to a direction of 25 degrees."""
    rule, wide = numbers(), 4 * SIDE
    out = (math.cos(math.radians(25.0)), math.sin(math.radians(25.0)))
    i, j = np.meshgrid(np.arange(-40, 40), np.arange(-40, 40), indexing="ij")
    outside = wide * (i * out[0] + j * out[1])
    way = (math.cos(math.radians(towards)), math.sin(math.radians(towards)))
    x, y = downhill._along_the_edge(
        np.full(i.shape, way[0]), np.full(i.shape, way[1]), outside, wide, rule
    )
    inside = (np.abs(i) < 30) & (np.abs(j) < 30)
    due = [turned_by_hand(way, out, far, rule.edge_mm) for far in outside[inside].tolist()]
    np.testing.assert_allclose(np.column_stack([x[inside], y[inside]]), due, atol=1e-9)
    leans = -way[0] * out[1] + way[1] * out[0]
    at_it = inside & (np.abs(outside) < 0.25 * rule.edge_mm)
    along = -x * out[1] + y * out[0]
    assert (along[at_it] * math.copysign(1.0, leans) > 0.98).all() and at_it.any()
    # half way back to what it was: how far from the edge the part square to it has half of what
    # it had, by the bell of the one kind or of the other
    leads = way[0] * out[0] + way[1] * out[1]
    square = (x * out[0] + y * out[1]) / leads
    half = rule.edge_mm * math.sqrt(math.log(2.0)) * (2.0 if leads < 0.0 else 1.0)
    assert outside[inside & (square < 0.5)].max() == pytest.approx(half, abs=wide)


def test_far_from_the_edge_a_way_stays_what_it_was() -> None:
    """Many widths of the bell outside the edge no way is turned, those as little that lead straight
    away from it or straight to it. There the arithmetic has its two traps, for which numpy raises
    here: a bell that is less than the least number of the machine, and the part of a direction
    beside another of the same course, the square of whose length can come out below 0 by a last
    digit."""
    rule, wide = numbers(), 4 * SIDE
    i, j = np.meshgrid(np.arange(-8, 8), np.arange(-8, 8), indexing="ij")
    for turn in np.linspace(0.0, 2.0 * math.pi, 90, endpoint=False).tolist():
        out = (math.cos(turn), math.sin(turn))
        outside = 40.0 * rule.edge_mm + wide * (i * out[0] + j * out[1])
        for way in (out, (-out[0], -out[1]), (out[1], -out[0])):
            as_they_were = [np.full(i.shape, part) for part in way]
            x, y = downhill._along_the_edge(*as_they_were, outside, wide, rule)
            np.testing.assert_allclose([x, y], as_they_were, atol=1e-9)


def test_the_teeth_of_an_edge_turn_no_way() -> None:
    """The inner edge of a bed is rough. The way in which it runs is read on an outline that is
    smoothed with a bell of 0.04 mm, so that teeth of a few hundredths of a mm turn no way: it
    runs along the edge as it does along one without teeth."""
    rule, wide = numbers(), 4 * SIDE
    i, j = np.meshgrid(np.arange(-40, 40), np.arange(-40, 40), indexing="ij")
    x, y = wide * i, wide * j
    teeth = 0.02 * np.sin(2.0 * math.pi * y / 0.075)
    way = (np.full(i.shape, -math.sqrt(0.5)), np.full(i.shape, math.sqrt(0.5)))
    with_teeth = np.arctan2(*downhill._along_the_edge(*way, x + teeth, wide, rule)[::-1])
    without = np.arctan2(*downhill._along_the_edge(*way, x, wide, rule)[::-1])
    inside = (np.abs(i) < 30) & (np.abs(j) < 30) & (x > 0.02)
    assert off_by(with_teeth, without)[inside].max() < 8.0
    # the outline as it is would lean by up to a third of a right angle
    leans = np.degrees(np.arctan(np.abs(np.gradient(teeth, wide, axis=1))))
    assert leans[inside].max() > 30.0


def test_no_way_leads_square_to_a_round_edge() -> None:
    """The bed lies outside a circle and drains to a foot far out on one side: the ways that would
    stand square to the edge run round it, on either side of it, and those far from the edge lead
    to the foot as they do without one."""

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x, y) - 0.3

    given, cells = branches([(1.1, 0.0)]), about(0.75)
    rule = numbers(reach=2.0)
    without = flow_of(given, cells, rule)
    flow = flow_of(given, cells, rule, outside)
    x, y = cells.middles()
    far, round_ = np.hypot(x, y) - 0.3, np.arctan2(y, x)
    at_it = (np.abs(far) < 0.02) & (np.abs(y) > 0.05)
    square = np.abs(np.cos(flow.angle - round_))[at_it]
    assert square.max() < 0.35 and np.abs(np.cos(without.angle - round_))[at_it].max() > 0.9
    # round it towards the foot
    assert (np.cos(flow.angle)[at_it & (np.abs(y) > 0.15)] > 0.0).all()
    beyond = far > 0.35
    assert off_by(flow.angle, without.angle)[beyond].max() < 5.0
    np.testing.assert_array_equal(flow.drains, without.drains)


def test_beside_an_edge_from_which_nothing_drains_no_direction_is_made() -> None:
    """An edge turns the ways that there are and makes none. The bed lies outside a circle whose
    far side no branch reaches: there no cell has a direction, on the edge as little as beyond
    it, but for what the smoothing of the slope and of the ways carries from the cells that
    drain, 0.12 mm each and three cells of the wide lattice. On the side of the foot the ways
    beside the edge run along it."""

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x, y) - 0.3

    given, cells, rule = branches([(0.6, 0.0)]), about(0.7), numbers()
    flow = flow_of(given, cells, rule, outside)
    x, y = cells.middles()
    away, off_the_edge = np.hypot(x - 0.6, y), np.abs(np.hypot(x, y) - 0.3)
    beyond_all = away > rule.reach + 2 * 0.12 + 3 * 4 * SIDE
    assert (beyond_all & (off_the_edge < 0.02)).sum() > 200
    assert not (flow.runs | flow.drains)[beyond_all].any()
    at_it = (off_the_edge < 0.02) & (away < 0.4)
    assert flow.runs[at_it].all()
    assert (
        np.abs(np.cos(flow.angle - np.arctan2(y, x)))[at_it & (np.abs(y) > 0.1)].max() < 0.35
    )


@pytest.mark.parametrize("held", (0.0, 0.05, 5.0))
def test_an_edge_that_does_not_say_its_side_turns_no_way(held: float) -> None:
    """How far a place lies outside the inner edge can be one number everywhere, or be held at one
    far from it. Such a number does not say on which side the edge lies: a bed told it drains as
    one without an edge, and one whose distance is held a little way out turns its ways beside the
    edge alone."""
    given, cells, rule = some_crowns(5), about(0.5), numbers()
    without = flow_of(given, cells, rule)
    flat = flow_of(given, cells, rule, lambda x, y: np.full(x.shape, held))
    assert without.runs.any()
    np.testing.assert_array_equal(flat.runs, without.runs)
    assert off_by(flat.angle, without.angle)[flat.runs].max() < 1e-6
    held_far_out = flow_of(given, cells, rule, lambda x, y: np.minimum(x + 0.5, 0.45 + held))
    x, _ = cells.middles()
    beyond = without.runs & (x > held + 0.3)
    assert off_by(held_far_out.angle, without.angle)[beyond].max(initial=0.0) < 8.0
    assert held_far_out.runs[beyond].all()


##############################################
# The ways from cell to cell                 #
##############################################

BESIDE = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


def onward_by_hand(
    way: tuple[np.ndarray, np.ndarray],
    height: np.ndarray,
    allowed: np.ndarray,
    i: int,
    j: int,
) -> int:
    """The rule a second time, for one cell: the number of the cell to which its way goes on."""
    n, m = height.shape
    best, onto = -math.inf, -1
    for k, l in BESIDE:
        a, b = i + k, j + l
        if not (0 <= a < n and 0 <= b < m) or not allowed[a, b]:
            continue
        ahead = (way[0][i, j] * k + way[1][i, j] * l) / math.hypot(k, l)
        if ahead < 0.2:
            continue
        worth = height[a, b] + 0.6 * ahead
        if worth > best:
            best, onto = worth, a * m + b
    return onto


def test_a_way_goes_on_to_the_highest_cell_ahead() -> None:
    """From a cell the way goes on to that of the eight beside it that is the highest, one that
    lies straight ahead counting for more, and to none that lies beside it or behind, that no
    line may stand in, or that is none of the lattice. A cell without a direction leads nowhere.
    """
    rng = np.random.default_rng(12)
    shape = (23, 17)
    turn, height = rng.uniform(-math.pi, math.pi, shape), rng.normal(0.0, 0.5, shape)
    allowed, runs = rng.random(shape) > 0.15, rng.random(shape) > 0.1
    way = (np.where(runs, np.cos(turn), 0.0), np.where(runs, np.sin(turn), 0.0))
    onto = downhill._onto(*way, height, allowed)
    due = [
        [onward_by_hand(way, height, allowed, i, j) for j in range(shape[1])]
        for i in range(shape[0])
    ]
    np.testing.assert_array_equal(onto, due)
    assert (onto[~runs] == -1).all() and (onto >= 0).mean() > 0.7
    # of cells that count the same the first is taken
    flat = np.zeros((3, 3))
    way = (np.full((3, 3), math.sqrt(0.5)), np.full((3, 3), -math.sqrt(0.5)))
    assert downhill._onto(*way, flat, np.ones((3, 3), dtype=bool))[1, 1] == 6
    way = (np.zeros((3, 3)), np.ones((3, 3)))
    flat[1, 2] = -1.0
    assert downhill._onto(*way, flat, np.ones((3, 3), dtype=bool))[1, 1] == 2


def walked(onto: np.ndarray, allowed: np.ndarray) -> np.ndarray:
    """How many cells drain through every cell, by a walk from each of them to where its way
    ends."""
    count = np.zeros(onto.size, dtype=np.int64)
    for cell in np.flatnonzero(allowed.ravel()).tolist():
        for _ in range(onto.size):
            count[cell] += 1
            cell = int(onto.ravel()[cell])
            if cell < 0:
                break
        else:
            raise AssertionError("a way of the tests runs into itself")
    return count.reshape(onto.shape)


@pytest.mark.parametrize("enough", (1, 2, 3, 8, 9, 40, 64))
def test_what_drains_through_a_cell_is_counted_as_far_as_it_is_asked(enough: int) -> None:
    """The count is that of a walk from every cell where it is less than what is asked for, and no
    less than that where it is not. The ways lead to one side, so that none runs into itself.
    """
    rng = np.random.default_rng(enough)
    shape = (70, 40)
    # no cell beside a cell lies ahead of it, so that every step leads on
    turn, height = rng.uniform(-0.19, 0.19, shape), rng.normal(0.0, 1.0, shape)
    allowed = rng.random(shape) > 0.03
    onto = downhill._onto(np.cos(turn), np.sin(turn), height, allowed)
    onto[~allowed] = -1
    due = walked(onto, allowed)
    count = downhill._gathered(onto, allowed, enough)
    less = due < enough
    np.testing.assert_array_equal(count[less], due[less])
    assert (count[~less] >= enough).all() and due.max() > 64


def a_flow(
    angle: np.ndarray, ends: np.ndarray | None = None, runs: np.ndarray | None = None
) -> downhill.Flow:
    """A flow that is said here cell by cell."""
    every, none = np.ones(angle.shape, dtype=bool), np.zeros(angle.shape, dtype=bool)
    return downhill.Flow(
        angle=angle,
        runs=every if runs is None else runs,
        drains=every,
        ends=none if ends is None else ends,
    )


def test_a_line_begins_where_enough_of_the_bed_has_come_together() -> None:
    """On a single ridge that no other cell drains to, a line begins at the cell through which
    ``from_mm2`` drain, its own cell among them, and goes on from there to the end of the ridge;
    for twice as much it begins later. A cell in which none may run cuts the way: what comes to
    it goes elsewhere or nowhere, and behind it the count begins anew."""
    shape = (60, 9)
    # every other cell lies out of the way: no line may stand there
    allowed = np.zeros(shape, dtype=bool)
    allowed[:, 4] = True
    flow, height = a_flow(np.zeros(shape)), np.zeros(shape)
    for cells in (1, 2, ENOUGH, 2 * ENOUGH):
        rule = numbers(from_mm2=cells * SIDE**2)
        line = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule)
        due = np.zeros(shape, dtype=bool)
        due[cells - 1 :, 4] = True
        np.testing.assert_array_equal(line, due)
    allowed[30, 4] = False
    line = downhill.streams(flow, flow.angle, height, allowed, SIDE, numbers())
    assert np.flatnonzero(line[:, 4]).tolist() == [
        *range(ENOUGH - 1, 30),
        *range(30 + ENOUGH, 60),
    ]


def needed(outside: float, rule: downhill.Rule) -> int:
    """The rule a second time: how many whole cells have to drain through one that lies so far
    (mm) outside the inner edge, for a line to begin there."""
    bell = math.exp(-((max(outside, 0.0) / rule.from_edge_mm) ** 2))
    return round(ENOUGH * (1.0 + (rule.from_edge - 1.0) * bell))


@pytest.mark.parametrize("from_edge", (1.0, 1.5, 2.6))
def test_at_the_edge_a_line_begins_where_more_has_come_together(from_edge: float) -> None:
    """At the inner edge and inside it a line begins only where ``from_edge`` times as much of
    the bed has come together, and the less the farther outside, as a bell of ``from_edge_mm``;
    far outside, and without an edge, where ``from_mm2`` has."""
    shape = (80, 9)
    allowed = np.zeros(shape, dtype=bool)
    allowed[:, 4] = True
    flow, height, rule = (
        a_flow(np.zeros(shape)),
        np.zeros(shape),
        numbers(from_edge=from_edge),
    )
    begins = []
    for outside in (-0.3, 0.0, 0.1, 0.2, 0.3, 5.0, 1e6, None):
        off = None if outside is None else np.full(shape, outside)
        line = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule, off)
        begins.append(1 + int(np.flatnonzero(line[:, 4])[0]))
        assert line[begins[-1] - 1 :, 4].all()
        assert begins[-1] == (ENOUGH if outside is None else needed(outside, rule))
    assert begins[0] == begins[1] == round(from_edge * ENOUGH)
    assert begins[-3:] == [ENOUGH] * 3 and begins == sorted(begins, reverse=True)
    assert from_edge == 1.0 or begins[1] > begins[2] > begins[3] > begins[4]


def test_a_line_that_has_begun_goes_on_to_the_end_of_its_way() -> None:
    """A line that begins outside the edge, where less is needed, goes on to the edge and beyond
    it, though there no line would begin with as much; and one that meets a way on which no line
    has begun yet goes on along it."""
    shape, rule = (76, 9), numbers(from_edge=5.0, from_edge_mm=0.05)
    allowed = np.zeros(shape, dtype=bool)
    allowed[:, 4] = True
    flow = a_flow(np.zeros(shape))
    # from 0.24 mm outside the edge to 0.21 inside it, where 80 cells are needed
    outside = np.repeat(SIDE * (40.0 - np.arange(76.0))[:, None], 9, axis=1)
    line = downhill.streams(flow, flow.angle, np.zeros(shape), allowed, SIDE, rule, outside)
    begins = [k + 1 >= needed(float(outside[k, 4]), rule) for k in range(76)]
    assert np.flatnonzero(line[:, 4]).tolist() == list(range(ENOUGH - 1, 76))
    assert begins[ENOUGH - 1] and not any(begins[35:])
    # the same by a walk from every cell where one begins, on ways that run together
    rng = np.random.default_rng(17)
    shape = (70, 40)
    turn, height = rng.uniform(-0.19, 0.19, shape), rng.normal(0.0, 1.0, shape)
    onto = downhill._onto(np.cos(turn), np.sin(turn), height, np.ones(shape, dtype=bool))
    begun = rng.random(shape) > 0.98
    due = begun.copy()
    for cell in np.flatnonzero(begun).tolist():
        while cell >= 0:
            due.ravel()[cell] = True
            cell = int(onto.ravel()[cell])
    found = downhill._on_to_the_end(begun, onto)
    np.testing.assert_array_equal(found.reshape(shape), due)
    assert begun.sum() < 80 and due.sum() > 5 * begun.sum() and not due.all()


def test_so_much_of_a_bed_is_a_whole_number_of_cells() -> None:
    """``from_mm2`` is rounded to whole cells, and less than one is one. The default is 64 of
    0.005 mm, also where the machine divides to a last digit less."""
    for cells, due in ((0.2, 1), (1.4, 1), (1.6, 2), (15.7, 16), (16.3, 16)):
        assert downhill._enough(numbers(from_mm2=cells * SIDE**2), SIDE) == due
    assert downhill._enough(downhill.Rule(), 0.005) == 64
    just_less = numbers(from_mm2=np.nextafter(ENOUGH * SIDE**2, 0.0).item())
    assert downhill._enough(just_less, SIDE) == ENOUGH


def test_a_way_ends_on_a_branch() -> None:
    """What comes to a cell of a branch drains there: it is not counted in the cells behind it,
    from which the count begins anew. A line runs up to the branch and into its cell."""
    shape = (60, 9)
    allowed = np.zeros(shape, dtype=bool)
    allowed[:, 4] = True
    ends = np.zeros(shape, dtype=bool)
    ends[30, :] = True
    flow = a_flow(np.zeros(shape), ends=ends)
    line = downhill.streams(flow, flow.angle, np.zeros(shape), allowed, SIDE, numbers())
    assert np.flatnonzero(line[:, 4]).tolist() == [
        *range(ENOUGH - 1, 31),
        *range(30 + ENOUGH, 60),
    ]


def test_where_a_bed_has_no_direction_no_way_goes_on() -> None:
    """In cells without a direction nothing is handed on, whatever the angle there says."""
    shape = (60, 9)
    runs = np.ones(shape, dtype=bool)
    runs[20:, :] = False
    flow = a_flow(np.zeros(shape), runs=runs)
    height = np.zeros(shape)
    height[:, 4] = 1.0
    every = np.ones(shape, dtype=bool)
    line = downhill.streams(flow, flow.angle, height, every, SIDE, numbers())
    assert line[ENOUGH - 1 : 20, 4].all() and line[20, 4] and not line[21:, :].any()


def test_a_height_counts_no_further_than_two() -> None:
    """A cell of any height above 2 counts as one of 2: the way goes straight on to a cell of that
    height, past a higher one that lies aslant."""
    shape = (3, 3)
    flow = a_flow(np.zeros(shape))
    height = np.zeros(shape)
    height[2, 1], height[2, 2] = 2.0, 50.0
    allowed = np.zeros(shape, dtype=bool)
    allowed[1, 1] = allowed[2, 1] = allowed[2, 2] = True
    rule = numbers(from_mm2=2 * SIDE**2)
    line = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule)
    assert line[2, 1] and not line[2, 2]
    height[2, 1] = 1.0
    line = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule)
    assert line[2, 2] and not line[2, 1]


@pytest.mark.parametrize("cells, are_one", ((1, True), (2, True), (3, False)))
def test_two_ways_that_lie_close_beside_each_other_are_one_line(
    cells: int, are_one: bool
) -> None:
    """Ways that run beside each other with one or two cells between them are one line with
    those cells, where a line may run there; with three between them they are two."""
    shape = (60, 14)
    ways = [4, 4 + cells + 1]
    of_a_way = np.zeros(shape, dtype=bool)
    of_a_way[:, ways] = True
    allowed = of_a_way.copy()
    allowed[30:40, :] = True
    height = np.where(of_a_way, 2.0, 0.0)
    flow = a_flow(np.zeros(shape), runs=of_a_way)
    line = downhill.streams(flow, flow.angle, height, allowed, SIDE, numbers())
    due = np.zeros(shape, dtype=bool)
    due[ENOUGH - 1 :, ways] = True
    if are_one:
        due[30:40, ways[0] : ways[1]] = True
    np.testing.assert_array_equal(line, due)


@pytest.mark.parametrize("apart, are_one", ((3, True), (5, True), (6, False)))
def test_ways_that_run_aslant_beside_each_other_are_one_line_as_well(
    apart: int, are_one: bool
) -> None:
    """Of ways along a diagonal those are one line whose middles lie less than four cells from
    each other, as of ways along the lattice: ``apart`` cells in a row are 0.71 times as many
    across them."""
    shape = (60, 70)
    i, j = np.indices(shape)
    of_a_way = (j - i == 0) | (j - i == apart)
    flow = a_flow(np.full(shape, math.pi / 4.0), runs=of_a_way)
    every, height = np.ones(shape, dtype=bool), np.where(of_a_way, 2.0, 0.0)
    line = downhill.streams(flow, flow.angle, height, every, SIDE, numbers())
    among = (i > 30) & (i < 45)
    assert line[of_a_way & among].all()
    between = among & (j > i) & (j < i + apart)
    assert (line[between] == are_one).all()
    assert not line[among & ((j < i) | (j > i + apart))].any()
    assert are_one == (apart * math.sqrt(0.5) < 4.0)


##############################################
# Streams of a bed                           #
##############################################


class Bed(NamedTuple):
    """A made-up bed that drains: its branches, its flow, its noise and its lines."""

    given: Branches
    cells: Cells
    flow: downhill.Flow
    height: np.ndarray
    line: np.ndarray


def waves(cells: Cells, seed: int = 8, apart: float = 0.05) -> np.ndarray:
    """A noise whose ridges lie about ``apart`` mm from each other: waves in every direction, of
    the same height at a place whatever lattice asks."""
    rng = np.random.default_rng(seed)
    turn, begin = rng.uniform(0.0, 2.0 * math.pi, (2, 40))
    x, y = cells.middles()
    sum_ = np.zeros(cells.shape)
    for one, other in zip(turn.tolist(), begin.tolist()):
        along = x * math.cos(one) + y * math.sin(one)
        sum_ += np.cos(2.0 * math.pi / apart * along + other)
    return sum_ / math.sqrt(20.0)


def a_bed(
    cells: Cells, given: Branches, rule: downhill.Rule, outside: Field | None = None
) -> Bed:
    """The streams of a bed that drains to branches, over a made-up noise."""
    flow, height = flow_of(given, cells, rule, outside), waves(cells)
    every = np.ones(cells.shape, dtype=bool)
    off = None if outside is None else outside(*cells.middles())
    line = downhill.streams(flow, flow.angle, height, every, SIDE, rule, off)
    return Bed(given, cells, flow, height, line)


def test_ways_that_meet_stay_together_and_end_on_a_branch() -> None:
    """Every line goes on until it reaches a branch: from a cell of a line the way leads to a cell
    of a line, but where it ends on a branch or leaves the lattice. So the lines run together:
    as many as cross a circle far from the foot are a third of that on one a third as wide, with
    the distance between them what it was, where nothing that ends in the open has gone."""
    crown = branches(straight((0.0, 0.0), (0.12, 0.05)), straight((-0.01, 0.0), (-0.1, 0.06)))
    rule = numbers(reach=0.8)
    bed = a_bed(about(0.75), crown, rule)
    way = [np.where(bed.flow.runs, of(bed.flow.angle), 0.0) for of in (np.cos, np.sin)]
    every = np.ones(bed.cells.shape, dtype=bool)
    onto = downhill._onto(*way, np.clip(bed.height, -2.0, 2.0), every)
    onto[bed.flow.ends] = -1
    line = downhill._gathered(onto, every, ENOUGH) >= ENOUGH
    assert (bed.line | ~line).all()
    goes_on = line & (onto >= 0)
    assert line.ravel()[onto[goes_on]].all()
    at_the_border = np.ones(bed.cells.shape, dtype=bool)
    at_the_border[1:-1, 1:-1] = False
    assert (bed.flow.ends | at_the_border)[line & (onto < 0)].all()
    assert (bed.flow.ends & line).any()
    x, y = bed.cells.middles()
    away = np.hypot(x, y)

    def crossing(at: float) -> int:
        """How many lines a circle about the foot crosses."""
        ring = bed.line & (np.abs(away - at) < 1.1 * SIDE)
        return int(ndimage.label(ring, np.ones((3, 3)))[1])

    far, near = crossing(0.6), crossing(0.2)
    assert far > 40 and near == pytest.approx(far / 3.0, rel=0.2)


def test_a_line_that_begins_later_is_a_line_that_was_there() -> None:
    """The more of the bed has to come together before a line begins, the less there is of them:
    what is a line for more is one for less, but for the cells between two ways that lie beside
    each other."""
    given, cells = some_crowns(6, count=5, within=0.4), about(0.5)
    more = [a_bed(cells, given, numbers(from_mm2=n * SIDE**2)).line for n in (4, 16, 64)]
    for less, line in zip(more, more[1:]):
        assert (line & ~less).sum() < 0.002 * line.sum()
        assert 0.2 * less.sum() < line.sum() < 0.85 * less.sum()


def test_the_noise_and_the_place_alone_decide_nothing_else_is_read() -> None:
    """The same is laid again from the same arrays, which are left as they were."""
    given, cells, rule = some_crowns(6, count=5, within=0.4), about(0.3), numbers()
    one = a_bed(cells, given, rule)
    before = [np.array(v) for v in (*given, one.flow.angle, one.height)]
    other = a_bed(cells, given, rule)
    np.testing.assert_array_equal(one.line, other.line)
    for was, now in zip(before, (*given, one.flow.angle, one.height)):
        np.testing.assert_array_equal(was, now)


##############################################
# How far a foot holds the lines             #
##############################################


def held_by_hand(
    place: tuple[float, float], feet: list[tuple[float, float, float]], rule: downhill.Rule
) -> float:
    """The rule a second time, for one place: how far it lies out of the hold of the nearest of
    the feet, each its x, its y and its number from 0 to 1."""
    if not feet:
        return 1.0
    x, y, number = min(feet, key=lambda foot: math.dist(foot[:2], place))
    least, most = rule.hold_mm
    held = least + (most - least) * number * number * number
    part = (math.dist((x, y), place) - held) / rule.hold_over_mm
    part = min(max(part, 0.0), 1.0)
    return part * part * (3.0 - 2.0 * part)


def test_a_foot_holds_the_lines_over_a_length_of_its_own() -> None:
    """A place is held by the nearest foot, whatever a farther one holds: within the length that
    the number of that foot gives it, no less than the first of the two and no more than the
    second, it is not out of hold at all, ``hold_over_mm`` beyond it is wholly, and between the
    two it is more so the farther away. Most feet hold the lines over little more than the
    least. Without a foot every place is out of hold."""
    rng, rule = np.random.default_rng(8), numbers()
    at, number = rng.uniform(-0.6, 0.6, (2, 30)), rng.uniform(size=30)
    x, y = rng.uniform(-0.8, 0.8, (2, 40, 30))
    out = downhill.out_of_hold(x, y, *at, number, rule)
    feet = list(zip(*at.tolist(), number.tolist()))
    by_hand = [
        held_by_hand(p, feet, rule) for p in zip(x.ravel().tolist(), y.ravel().tolist())
    ]
    assert out.shape == x.shape
    np.testing.assert_allclose(out.ravel(), by_hand, atol=1e-12)
    assert (out == 0.0).sum() > 40 and (out == 1.0).sum() > 40
    assert ((out > 0.0) & (out < 1.0)).sum() > 100
    order = rng.permutation(30)
    other = downhill.out_of_hold(x, y, *at[:, order], number[order], rule)
    np.testing.assert_array_equal(other, out)
    # one foot, along a line from it: the least, the most, and what half the feet have at the most
    far = np.linspace(0.0, 0.4, 401)
    for of_foot, held in ((0.0, 0.05), (1.0, 0.2), (0.5, 0.05 + 0.15 / 8.0)):
        out = downhill.out_of_hold(far, 0.0 * far, *np.array([[0.0], [0.0], [of_foot]]), rule)
        assert (out[far < held - 1e-9] == 0.0).all() and (np.diff(out) >= 0.0).all()
        assert (out[far > held + 0.06 + 1e-9] == 1.0).all()
        assert out[np.argmin(np.abs(far - held - 0.03))] == pytest.approx(0.5, abs=0.02)
    nothing = np.zeros(0)
    assert (downhill.out_of_hold(x, y, nothing, nothing, nothing, rule) == 1.0).all()


def test_a_line_that_is_let_go_takes_the_direction_without_ways_downhill() -> None:
    """The direction of a line is that of its way with the share by which it is out of hold,
    times ``free``, of the direction that it would have without ways: in the sense of the two that
    leads downhill, and with a share that falls to 0 where it is square to the way downhill.
    """
    rng, shape = np.random.default_rng(4), (30, 40)
    flow = a_flow(rng.uniform(-math.pi, math.pi, shape))
    angle = flow.angle + rng.normal(scale=0.3, size=shape)
    free, out = rng.uniform(-4.0, 4.0, shape), np.clip(
        rng.uniform(-0.3, 1.3, shape), 0.0, 1.0
    )
    rule = numbers(free=0.8)
    found = downhill.let_go(flow, angle, free, out, rule)
    for i, j in np.ndindex(shape):
        down = math.cos(free[i, j] - flow.angle[i, j])
        share = 0.8 * out[i, j] * abs(down) ** THE_NUMBERS_OF_THE_TESTS["across"]
        sense = 1.0 if down >= 0.0 else -1.0
        way = [
            share * sense * of(free[i, j]) + (1.0 - share) * of(angle[i, j])
            for of in (math.cos, math.sin)
        ]
        assert off_by(found[i, j], math.atan2(way[1], way[0])) < 1e-9
    # none is let go where a foot holds it, and none by a rule whose share is 0
    assert np.count_nonzero(out == 0.0) > 100 and np.count_nonzero(out == 1.0) > 100
    assert off_by(found, angle)[out == 0.0].max() < 1e-9
    assert (
        off_by(downhill.let_go(flow, angle, free, out, numbers(free=0.0)), angle).max() < 1e-9
    )
    # and one that is wholly out of hold runs in that direction, never up the way downhill
    wholly = downhill.let_go(flow, flow.angle, free, np.ones(shape), numbers(free=1.0))
    assert np.cos(wholly - flow.angle).min() > 0.0
    along = np.abs(np.cos(free - flow.angle)) > 0.5
    assert np.abs(np.sin(wholly - free))[along].max() < 0.13
    square = downhill.let_go(flow, angle, flow.angle + 0.5 * math.pi, out, numbers(free=1.0))
    assert off_by(square, angle).max() < 1.0


def test_a_cell_that_has_no_way_keeps_its_direction() -> None:
    """Where nothing drains a line has the direction that it is given, however far it is from a
    foot: there it is no way."""
    rng, shape = np.random.default_rng(5), (20, 20)
    flow = dataclasses.replace(a_flow(np.zeros(shape)), runs=rng.uniform(size=shape) < 0.5)
    angle, free = rng.uniform(-3.0, 3.0, (2, *shape))
    found = downhill.let_go(flow, angle, free, np.ones(shape), numbers(free=1.0))
    np.testing.assert_array_equal(found[~flow.runs], angle[~flow.runs])
    assert off_by(found, angle)[flow.runs].max() > 20.0


##############################################
# The same tissue from every box             #
##############################################


def within(cells: Cells, of: Cells, margin: float) -> tuple[slice, slice]:
    """The cells of ``of`` that lie in ``cells`` and ``margin`` mm or more inside its border."""
    wide = int(math.ceil(margin / SIDE))
    rows = [
        slice(max(i + wide - a, 0), i + n - wide - a)
        for i, n, a in zip(cells.first, cells.shape, of.first)
    ]
    return rows[0], rows[1]


ROUND_THE_ORIGIN = dict(
    reach=0.28, around=0.8, around_edge=0.5, from_edge=1.25, from_edge_mm=0.15
)


@pytest.mark.parametrize("off", ((0, 0), (1, -3), (-2, 5)))
@pytest.mark.parametrize("changed", ({}, ROUND_THE_ORIGIN), ids=("as elsewhere", "round"))
def test_a_box_holds_the_lines_of_a_wider_one(
    off: tuple[int, int], changed: dict[str, float]
) -> None:
    """Whether a line runs in a cell follows from what lies within ``upstream`` of it and from the
    branches within ``reads``: a box that is as much wider than the place of the cell gives the
    same line there, bit for bit, whatever its first cell is, and the branches farther away can
    be left out. The directions follow from less. So it is as well for ways that lead round the
    origin and for lines that begin later at an edge."""

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x, y) - 0.2

    edge = outside if changed else None
    given, rule = some_crowns(6, count=30, within=1.6), numbers(**changed)
    wide = Cells((-250, -250), (500, 500))
    narrow = Cells((-107 + off[0], -95 + off[1]), (211, 200))
    whole = a_bed(wide, given, rule, edge)
    x, y = (np.array(narrow.first) * SIDE, (np.array(narrow.first) + narrow.shape) * SIDE)
    # the branches of which a box is told: whole crowns that have a node so near to it
    beside = np.maximum(np.maximum(x[0] - given.x, given.x - y[0]), 0.0)
    above = np.maximum(np.maximum(x[1] - given.y, given.y - y[1]), 0.0)
    foot = np.array([on_the_way_down(given, k)[-1] for k in range(len(given.x))])
    farthest = rule.reads(SIDE) - rule.upstream(SIDE)
    told = np.isin(foot, foot[np.hypot(beside, above) <= farthest])
    assert told.sum() < len(told)
    row = np.cumsum(told) - 1
    some = Branches(
        given.x[told],
        given.y[told],
        np.where(given.parent[told] >= 0, row[given.parent[told]], -1),
    )
    part = a_bed(narrow, some, rule, edge)
    turns = rule.upstream(SIDE) - math.sqrt(2.0) * SIDE * math.ceil(rule.from_edge * ENOUGH)
    held = within(narrow, wide, turns)
    inner = within(narrow, narrow, turns)
    np.testing.assert_array_equal(whole.flow.angle[held], part.flow.angle[inner])
    np.testing.assert_array_equal(whole.flow.runs[held], part.flow.runs[inner])
    held = within(narrow, wide, rule.upstream(SIDE))
    inner = within(narrow, narrow, rule.upstream(SIDE))
    np.testing.assert_array_equal(whole.line[held], part.line[inner])
    assert part.line[inner].size > 1000 and 0.05 < part.line[inner].mean() < 0.6
    assert farthest == pytest.approx(rule.reach / (0.5 if changed else 1.0))


def test_a_way_can_come_from_as_far_as_is_said() -> None:
    """A single way that runs aslant from cell to cell makes a line where it has as many cells as
    are asked for: the first of them lies one cell less than that many diagonals away, and the
    line goes when it does. No smaller number than ``upstream`` would hold that."""
    rule = numbers()
    n = ENOUGH + 4
    allowed = np.eye(n, dtype=bool)
    flow = a_flow(np.full((n, n), math.pi / 4.0))
    line = downhill.streams(flow, flow.angle, np.zeros((n, n)), allowed, SIDE, rule)
    assert line[ENOUGH - 1, ENOUGH - 1] and not line[ENOUGH - 2, ENOUGH - 2]
    allowed[0, 0] = False
    line = downhill.streams(flow, flow.angle, np.zeros((n, n)), allowed, SIDE, rule)
    assert not line[ENOUGH - 1, ENOUGH - 1]
    farthest = math.hypot(ENOUGH - 1, ENOUGH - 1) * SIDE
    assert farthest < rule.upstream(SIDE) < farthest + 0.5
    # at the inner edge from as much farther as more has to come together there
    n = 2 * ENOUGH + 4
    rule, allowed = numbers(from_edge=2.0), np.eye(n, dtype=bool)
    flow, off = a_flow(np.full((n, n), math.pi / 4.0)), np.zeros((n, n))
    for there in (True, False):
        allowed[0, 0] = there
        line = downhill.streams(flow, flow.angle, np.zeros((n, n)), allowed, SIDE, rule, off)
        assert line[2 * ENOUGH - 1, 2 * ENOUGH - 1] == there
    farthest = math.hypot(2 * ENOUGH - 1, 2 * ENOUGH - 1) * SIDE
    assert farthest < rule.upstream(SIDE) < farthest + 0.5


def test_a_branch_can_be_read_from_as_far_as_is_said() -> None:
    """Round the origin a node lies within reach that is farther away in the plane, by as much as
    a way round it counts less, at the edge or elsewhere: no smaller number than ``reads`` would
    hold that."""
    # a place and a foot at one distance from the origin, far out, where the round is flat
    far, turn = 40.0, 0.3 / 0.4 / 40.0
    for some in (dict(around=0.9, around_edge=0.4), dict(around=0.4, around_edge=0.9)):
        rule = numbers(reach=0.3, **some)
        for more, within in ((0.999, True), (1.001, False)):
            foot = (far * math.cos(more * turn), far * math.sin(more * turn))
            _, near = downhill._costs(*branches([foot]), np.array([[far, 0.0]]), rule, 0.4)
            assert near[0] == within
            away = math.dist(foot, (far, 0.0))
            assert away == pytest.approx(rule.reads(SIDE) - rule.upstream(SIDE), rel=2e-3)
    # a foot that holds the lines from farther than any branch is reached is read from there
    rule = numbers(reach=0.1, hold_mm=(0.05, 0.4))
    assert rule.reads(SIDE) - rule.upstream(SIDE) == pytest.approx(0.4 + 0.06)
    for away, held in ((0.459, True), (0.461, False)):
        out = downhill.out_of_hold(np.array([away]), *np.array([[0.0]] * 3), np.ones(1), rule)
        assert (out[0] < 1.0) == held


##############################################
# The door                                   #
##############################################

NO_NUMBER = ("1", None, True, [1.0], np.nan, np.inf, -np.inf, 10**400, -(10**400))
AT_MOST = dict(from_mm2=0.02, road=1.0, reach=3.0, weak=3.0, edge_mm=3.0)
AT_MOST |= dict(around=1.0, around_edge=1.0, around_edge_mm=3.0)
AT_MOST |= dict(from_edge=20.0, from_edge_mm=3.0)
AT_MOST |= dict(hold_over_mm=3.0, free=1.0, free_deg=180.0, across=1.0, shortest_mm=0.3)
AT_LEAST = dict(edge_mm=0.001, around=0.2, around_edge=0.2, around_edge_mm=0.001)
AT_LEAST |= dict(from_edge=1.0, from_edge_mm=0.001, hold_over_mm=0.001)
THE_PAIRS = dict(weak_mm=100, hold_mm=3, free_lengths=100)


def refused(name: str, words: str, **changed: Any) -> None:
    """Hold that the record refuses numbers with one sentence that names ``name`` and holds
    ``words``."""
    told = rf"^Number '{name}' of the rule of the ways of the deep bed is .*{words}.*; got "
    with pytest.raises(ValueError, match=told):
        numbers(**changed)


@pytest.mark.parametrize("name", list(THE_NUMBERS_OF_THE_TESTS))
def test_every_number_of_the_rule_is_refused_by_its_name(name: str) -> None:
    """Text, nothing, a truth value, what is no finite number and a number below 0 are refused
    under every name; 0 where a number has to be above it; more than the greatest that a number
    may be, and less than the least of those that have one: the width of a bell, the share that a
    way round the origin counts, and how much more a line needs at the edge; and a pair that is
    none, falls or has a number above the greatest."""
    for value in NO_NUMBER:
        refused(name, "", **{name: value})
    if name in THE_PAIRS:
        words, most = (
            "two finite numbers above 0, the first not above the second",
            THE_PAIRS[name],
        )
        for value in (0.3, (), (0.3,), (0.3, 0.4, 0.5), (0.4, 0.3), (0.0, 0.3), (-0.1, 0.3)):
            refused(name, words, **{name: value})
        for value in ((0.3, most + 0.1), (1e300, 1e300)):
            refused(name, f"two lengths of at most {most} mm", **{name: value})
        for value in ((0.3, 0.3), (0.3, float(most))):
            assert getattr(numbers(**{name: value}), name) == value
        return
    a_length = name in ("reach", "edge_mm", "around_edge_mm", "from_edge_mm", "hold_over_mm")
    refused(name, "above 0" if a_length else "0 or more", **{name: -1e-9})
    if a_length:
        refused(name, "above 0", **{name: 0.0})
    elif name not in AT_LEAST:
        assert getattr(numbers(**{name: 0.0}), name) == 0.0
    if name in AT_MOST:
        most = AT_MOST[name]
        refused(name, f"(at most|to) {most:g}", **{name: most + 1e-9})
        assert getattr(numbers(**{name: most}), name) == most
    if name in AT_LEAST:
        least = AT_LEAST[name]
        refused(name, f"from {least:g} to {AT_MOST[name]:g}", **{name: 0.99 * least})
        assert getattr(numbers(**{name: least}), name) == least


@pytest.mark.parametrize("side", (0.005, SIDE, 0.01))
def test_so_little_of_a_bed_that_every_cell_would_be_a_line_is_refused(side: float) -> None:
    """Where a line begins with what drains from fewer than eight cells, it is refused for the
    lattice on which it is so little, by the name of the number and with the least that it can be
    there; 0, with which no way is a line, is taken. With one cell every cell of a bed that drains
    is a line, with sixteen most are none."""
    words = f"0, or at least 8 cells of the lattice of the lines, {8 * side**2:.4g} mm"
    told = rf"^Number 'from_mm2' of the rule of the ways of the deep bed is {words}\^2; got "
    for cells in (1e-6, 1.0, 4.0, 7.9):
        with pytest.raises(ValueError, match=told):
            numbers(from_mm2=cells * side**2).check_cells(side)
    for cells in (0.0, 8.0, 64.0):
        assert numbers(from_mm2=cells * side**2).check_cells(side) is None
    shape = (40, 40)
    flow, height = a_flow(np.zeros(shape)), np.random.default_rng(2).normal(size=shape)
    every = np.ones(shape, dtype=bool)
    for cells, least, most in ((0, 0.0, 0.0), (1, 1.0, 1.0), (16, 0.05, 0.6)):
        rule = numbers(from_mm2=cells * side**2)
        line = downhill.streams(flow, flow.angle, height, every, side, rule)
        assert least <= line.mean() <= most


def test_a_step_of_the_strength_is_taken() -> None:
    """With two equal numbers of ``weak_mm`` a crown costs ``weak`` more up to that length and
    nothing more beyond it."""
    rule = numbers(weak_mm=(0.2, 0.2), road=0.0)
    for long, more in ((0.19, rule.weak), (0.21, 0.0)):
        arm = branches(straight((0.0, 0.0), (0.0, long)))
        cost, _ = downhill._costs(*arm, np.array([[0.0, -0.1]]), rule, 1.0)
        assert cost[0] == pytest.approx(0.1 + more)


def test_the_record_of_the_rule() -> None:
    """The record has the numbers of this file and no other, cannot be written to, and refuses a
    name that it does not have."""
    names = [entry.name for entry in dataclasses.fields(downhill.Rule)]
    assert names == list(THE_NUMBERS_OF_THE_TESTS)
    rule = numbers()
    with pytest.raises(dataclasses.FrozenInstanceError):
        rule.road = 0.5
    with pytest.raises(TypeError):
        downhill.Rule(bend=1.0)
    for name, value in THE_NUMBERS_OF_THE_TESTS.items():
        # no way is left out here for being short, as by default (test_retina_deep_of_the_eye.py)
        alike = value == getattr(downhill.Rule(), name)
        assert getattr(rule, name) == value and alike == (name == "shortest_mm"), name


def test_the_numbers_of_a_rule_are_computed_with_as_numbers_of_python() -> None:
    """A rule whose numbers are those of numpy, or a list, as a file gives them, lays the ways of
    the rule with the same numbers of Python, bit for bit; without a rule those of the defaults
    are laid. What is no rule is refused at both doors, with its type."""
    given, cells = some_crowns(3), about(0.3)
    held = dict(road=np.float32(0.7), reach=np.float32(0.6), weak_mm=[0.2, 0.9])
    held |= dict(from_mm2=np.float64(ENOUGH * SIDE**2), edge_mm=np.float64(0.125))
    held |= dict(around=np.float32(0.75), around_edge=np.float32(0.5), from_edge=np.int64(2))
    held |= dict(hold_mm=[np.float32(0.0625), 0.25], free=np.float32(0.75))
    as_they_are = dict(held, road=float(np.float32(0.7)), reach=float(np.float32(0.6)))
    as_they_are |= dict(weak_mm=(0.2, 0.9), from_mm2=ENOUGH * SIDE**2, edge_mm=0.125)
    as_they_are |= dict(around=0.75, around_edge=0.5, from_edge=2.0)
    as_they_are |= dict(hold_mm=(0.0625, 0.25), free=0.75)
    height = np.random.default_rng(5).normal(size=cells.shape)
    allowed = np.ones(cells.shape, dtype=bool)

    def laid(rule: downhill.Rule | None) -> tuple[np.ndarray, ...]:
        flow = flow_of(given, cells, rule, lambda x, y: x + 0.2)
        off = cells.middles()[0] + 0.2
        ways = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule, off)
        out = downhill.out_of_hold(*cells.middles(), *np.full((3, 1), np.float32(0.1)), rule)
        angle = downhill.let_go(flow, flow.angle, height, out, rule)
        return flow.angle, flow.runs, flow.drains, flow.ends, ways, out, angle

    for one, other in ((numbers(**held), numbers(**as_they_are)), (None, downhill.Rule())):
        found, due = laid(one), laid(other)
        assert all(np.array_equal(value, then) for value, then in zip(found, due))
    flow = flow_of(given, cells, numbers())
    words = "^The numbers of the ways of the deep bed are a downhill.Rule, or None for the "
    out = np.ones(cells.shape)
    for none in ({}, 0.0016, THE_NUMBERS_OF_THE_TESTS):
        for asked in (
            lambda rule: flow_of(given, cells, rule),
            lambda rule: downhill.streams(flow, flow.angle, height, allowed, SIDE, rule),
            lambda rule: downhill.out_of_hold(*cells.middles(), *np.zeros((3, 1)), rule),
            lambda rule: downhill.let_go(flow, flow.angle, flow.angle, out, rule),
        ):
            with pytest.raises(
                ValueError, match=f"{words}defaults; got {type(none).__name__}"
            ):
                asked(none)


def test_how_far_a_line_reads_with_the_numbers_of_a_field() -> None:
    """With the defaults and cells of 0.005 mm a line follows from what lies within 1.431 mm of it
    and from the branches within 3.431 mm; with more that has to come together from farther, with
    no more at the edge than elsewhere from within 0.753 mm, and from branches within 0.9 mm of
    that where a way round the origin counts as any other does."""
    rule = downhill.Rule()
    assert rule.upstream(0.005) == pytest.approx(160 * math.sqrt(2.0) * 0.005 + 0.24 + 0.06)
    assert rule.reads(0.005) == pytest.approx(rule.upstream(0.005) + 0.9 / 0.45)
    assert round(rule.upstream(0.005), 3) == 1.431 and round(rule.reads(0.005), 3) == 3.431
    twice = dataclasses.replace(rule, from_mm2=2.0 * rule.from_mm2)
    assert twice.upstream(0.005) > rule.upstream(0.005) + 0.4
    plain = dataclasses.replace(rule, from_edge=1.0, around=1.0, around_edge=1.0)
    assert plain.upstream(0.005) == pytest.approx(64 * math.sqrt(2.0) * 0.005 + 0.24 + 0.06)
    assert plain.reads(0.005) == pytest.approx(plain.upstream(0.005) + 0.9)


##############################################
# The module, read as its source             #
##############################################


def test_what_the_module_gives_to_others_and_how_it_is_written() -> None:
    """The names that the module defines without an underscore; every function with a type hint on
    every argument and on what it returns and with a docstring; and every number of the rule with
    a line that says what it is."""
    text = Path(downhill.__file__).read_text(encoding="utf-8")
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
        *("Field", "Rule", "Flow", "towards_the_feet", "out_of_hold", "let_go", "streams"),
    }
    assert ast.get_docstring(tree)
    functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    assert len(functions) > 8
    for function in functions:
        assert function.returns is not None, function.name
        for argument in function.args.args + function.args.kwonlyargs:
            assert argument.annotation is not None or argument.arg == "self", function.name
        assert ast.get_docstring(function) or function.name.startswith("__"), function.name
    rows = text[text.index("class Rule:") : text.index("def __post_init__")].splitlines()
    for name in THE_NUMBERS_OF_THE_TESTS:
        (row,) = (row for row in rows if row.startswith(f"    {name}: "))
        assert "  # " in row, name
