"""Crowns of the deep bed (``retina/crowns.py``), about feet that are placed here.

The module is given the names and the places of feet, a function of places that says where a
branch may stand, and the lumen of a capillary; it returns the crowns as plain arrays. The
tests hand it two kinds of tissue.

*A foot alone* in an open place, with numbers of the rule with which one of its rules acts at a
time: arms that run straight, arms that are too short to fork, a trunk and what leaves it. What
such a crown is follows from hashes and from a few lines of arithmetic, which stand here a
second time (``strength``, ``arms_of_the_foot``, ``trunk_with_its_arms``, ``way_in_the_open``):
how many arms there are and where they point, how long they are, how they run node by node, where
they fork, and how wide every piece is.

*The made-up tissue* (``the_feet``): 40 feet about a disc in which nothing may stand, some of
them next to each other. On its crowns is counted what holds of every crown: how far its nodes
lie from its foot, from each other and from those of the next crown, that no two pieces of one
cross, and what a crown hangs on.

The numbers of the rule stand here a second time (``THE_NUMBERS_OF_THE_TESTS``) and are not the
defaults of the module. A default that is set anew therefore moves no test of this file.

The growth takes sines, exponentials and powers, whose last digits differ between numerical
libraries. The crowns of the made-up tissue are held by their digest where they are computed as
where the digest was taken (``how_numbers_are_computed_here``), and by their counts within
tolerances everywhere else.

The crowns of this file are grown while numpy raises wherever it would warn, as it does in a
simulation and in a run of all tests.
"""

import dataclasses
import hashlib
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Iterator, NamedTuple

import numpy as np
import pytest
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist

import vivarium_eye_vessels
from vivarium_eye_vessels.retina import crowns, tissue

Mask = Callable[[np.ndarray, np.ndarray], np.ndarray]

# The eye of the tests and the lumen of its capillaries, mm.
KEY = tissue.seed_key(2026)
LUMEN = 0.0062
STEP = 0.010  # mm
# The streams of the crowns, by their numbers, and the place of a foot alone, mm: off the
# middle of a cell and away from the origin, about which nothing is to turn.
CROWN, STRAYS = 52055, 52056
ALONE = (1.3171, -0.7432)
# The disc of the made-up tissue in which no branch may stand: the x and the y of its middle
# and its radius, mm.
BARRED = (0.1, -0.05, 0.34)

# The numbers of the rule with which the crowns of this file are grown, all of them: a number
# that is renamed, or goes, is one here as well.
THE_NUMBERS_OF_THE_TESTS: dict[str, Any] = dict(
    arms=(5, 9),
    fans=0.35,
    long=0.24,
    spread=0.30,
    longest=0.42,
    shortest=0.04,
    unequal=0.30,
    trunks=0.5,
    trunk=(0.11, 0.29),
    clear=0.025,
    free=0.032,
    wander_deg=9.0,
    bend_deg=25.0,
    outward=0.10,
    fork=(0.35, 0.65),
    fork_deg=(25.0, 45.0),
    fork_again=0.5,
    lumen=1.05,
    more=0.5,
    more_mm=0.45,
    more_power=0.65,
    trunk_lumen=1.8,
    widest=3.0,
)
# With these beside them a branch runs straight, and nothing is too near to it as long as it
# crosses nothing; and with those of the second no crown is stronger than another, all arms are
# as long as planned in the middle, none stands on one side alone and there is no trunk.
STRAIGHT: dict[str, Any] = dict(wander_deg=0.0, bend_deg=0.0, outward=0.0, free=1.0)
PLAIN: dict[str, Any] = dict(**STRAIGHT, unequal=0.0, spread=0.0, fans=0.0, trunks=0.0)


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


def numbers(**changed: Any) -> crowns.Rule:
    """The numbers of the tests as a rule, with those of ``changed`` in their place."""
    return crowns.Rule(**{**THE_NUMBERS_OF_THE_TESTS, **changed})


def name_of(number: int) -> np.uint64:
    """The name of the foot of this number."""
    return tissue.hash_u64(KEY, CROWN, np.int64(number))


def everywhere(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """A mask with which a branch may stand at every place."""
    return np.ones(np.shape(px), dtype=bool)


def nowhere(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """A mask with which none may stand anywhere."""
    return np.zeros(np.shape(px), dtype=bool)


def outside_the_disc(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """Where a branch may stand in the made-up tissue: outside its disc."""
    x, y, radius = BARRED
    return np.hypot(px - x, py - y) > radius


def alone(
    number: int, allowed: Mask = everywhere, at: tuple[float, float] = ALONE, **changed: Any
) -> crowns.Crowns:
    """The crown of the foot of this number, by itself."""
    return crowns.grow(
        name_of(number)[None], *np.array([at]).T, allowed, LUMEN, numbers(**changed)
    )


def the_feet() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The feet of the made-up tissue: names, x and y. They lie in a square of 2.4 mm, 0.03
    mm and more outside the disc, where their hashes put them, so that some lie next to each
    other; every place is one product and one sum of 64-bit numbers."""
    names = tissue.hash_u64(KEY, CROWN, np.arange(60))
    x, y = (-1.2 + 2.4 * tissue.hash01(names, CROWN, np.int64(draw)) for draw in (90, 91))
    stays = np.flatnonzero(np.hypot(x - BARRED[0], y - BARRED[1]) > BARRED[2] + 0.03)[:40]
    return names[stays], x[stays], y[stays]


def of_the_tissue(**changed: Any) -> crowns.Crowns:
    """The crowns of the made-up tissue."""
    return crowns.grow(*the_feet(), outside_the_disc, LUMEN, numbers(**changed))


@pytest.fixture(scope="module")
def grown() -> crowns.Crowns:
    """The crowns of the made-up tissue with the numbers of the tests."""
    with np.errstate(all="raise"):
        return of_the_tissue()


##############################################
# The rule of a crown, a second time         #
##############################################


def share_of(name: np.uint64, draw: int, low: float = 0.0, high: float = 1.0) -> float:
    """A number between two bounds, the draw of this number under a name."""
    return low + (high - low) * float(tissue.hash01(name, CROWN, np.int64(draw)))


def normal(name: np.uint64, draw: int) -> float:
    """A normal number, the draw of this number under a name."""
    return float(tissue.hash_normal(name, CROWN, np.int64(draw)))


def named(name: np.uint64, number: int) -> np.uint64:
    """The name of the branch of this number of a crown or of a branch."""
    return tissue.hash_u64(name, CROWN, np.int64(number))


class Branch(NamedTuple):
    """A branch as it is planned: its name, the place that it leaves, the direction in which
    it does (radians), and how many steps it is to run."""

    name: np.uint64
    x: float
    y: float
    way: float
    steps: int

    def at(self, step: int) -> tuple[float, float]:
        """The place of a node of a branch that runs straight, 1 for its first."""
        long = step * STEP
        return self.x + long * math.cos(self.way), self.y + long * math.sin(self.way)


def strength(rule: crowns.Rule, name: np.uint64) -> float:
    """How strong a crown is: 1 in the middle of all."""
    return math.exp(rule.unequal * normal(name, 0))


def steps_of(rule: crowns.Rule, long: float) -> int:
    """How many steps a branch of a planned length runs: none longer than ``longest``."""
    return round(min(long, rule.longest) / STEP)


def arms_of_the_foot(
    rule: crowns.Rule,
    name: np.uint64,
    at: tuple[float, float] = ALONE,
    with_a_trunk: bool = False,
) -> list[Branch]:
    """The arms that leave a foot. Their number lies between the two of the rule and grows
    with the root of the strength, to 1.3 times that, and is 3 at the least; they share the
    whole turn, or the 2.4 to 4.0 radians of a crown on one side, and stray from their places
    by 0.22 of what lies between two. Their length grows with the root of the strength too, to
    1.4 times. A trunk stands in the place of the first, and the arms of a crown on one side
    lie opposite to it."""
    root = math.sqrt(strength(rule, name))
    first = share_of(name, 1, 0.0, 2.0 * math.pi)
    one_sided = share_of(name, 2) < rule.fans
    wide = share_of(name, 3, 2.4, 4.0) if one_sided else 2.0 * math.pi
    least, most = rule.arms
    asked = least + math.floor((most - least + 1) * share_of(name, 4))
    count = max(3, round(asked * min(1.3, root)))
    if with_a_trunk and one_sided:
        first += math.pi
    found = []
    for number in range(1 if with_a_trunk else 0, count):
        of = named(name, 1300 + number)
        share = (number + 0.22 * normal(of, 2)) / count - (0.5 if one_sided else 0.0)
        long = rule.long * min(1.4, root) * math.exp(rule.spread * normal(of, 0))
        found.append(Branch(of, *at, first + wide * share, steps_of(rule, long)))
    return found


def trunk_with_its_arms(
    rule: crowns.Rule, name: np.uint64, at: tuple[float, float] = ALONE
) -> tuple[Branch, list[Branch]]:
    """The trunk of a crown that has one and runs straight, and the arms that it sends: from
    its fourth node and every fourth after it, but for its last, one to one of its sides, at 40
    to 65 degrees and 0.8 times as long as another arm; and from its end three, straight on and
    up to 0.9 radians to either side."""
    strong = strength(rule, name)
    long = share_of(name, 6, *rule.trunk) * min(1.5, strong)
    first = share_of(name, 1, 0.0, 2.0 * math.pi)
    trunk = Branch(named(name, 1000), *at, first, steps_of(rule, long))
    reach = rule.long * min(1.4, math.sqrt(strong))

    def arm(number: int, step: int, times: float) -> tuple[np.uint64, float, float, int]:
        of = named(name, number)
        long = times * reach * math.exp(rule.spread * normal(of, 0))
        return of, *trunk.at(step), steps_of(rule, long)

    sent = []
    for number, step in enumerate(range(4, trunk.steps, 4)):
        of, x, y, steps = arm(1100 + number, step, 0.8)
        side = 1.0 if share_of(of, 3) < 0.5 else -1.0
        aside = side * math.radians(share_of(of, 4, 40.0, 65.0))
        sent.append(Branch(of, x, y, first + aside, steps))
    for number, aside in enumerate((-0.9, 0.0, 0.9)):
        of, x, y, steps = arm(1200 + number, trunk.steps, 1.0)
        sent.append(Branch(of, x, y, first + aside * share_of(of, 4, 0.5, 1.0), steps))
    return trunk, sent


def forks_of(rule: crowns.Rule, arm: Branch, order: int = 1) -> list[Branch]:
    """What leaves a straight arm where it forks, and what leaves that and the rest of the arm
    where these fork again. A branch of fewer than 9 nodes does not fork, no branch does that
    left at a third fork, and beyond a first fork only a share does. What leaves is 0.8 to 1.3
    times as long as what is left of the branch that it leaves."""
    if arm.steps < 9 or order > 3 or (order > 1 and share_of(arm.name, 5) >= rule.fork_again):
        return []
    at = int(arm.steps * share_of(arm.name, 6, *rule.fork))
    side = 1.0 if share_of(arm.name, 7) < 0.5 else -1.0
    turn = side * math.radians(share_of(arm.name, 8, *rule.fork_deg))
    left = (arm.steps - at) * STEP
    long = left * share_of(arm.name, 9, 0.8, 1.3)
    leaves = Branch(
        named(arm.name, 1001), *arm.at(at + 1), arm.way + turn, steps_of(rule, long)
    )
    found = [leaves, *forks_of(rule, leaves, order + 1)]
    if order == 1:
        rest = Branch(named(arm.name, 1002), *arm.at(at), arm.way, arm.steps - at)
        found += forks_of(rule, rest, order + 1)
    return found


def way_in_the_open(
    rule: crowns.Rule, arm: Branch, foot: tuple[float, float] = ALONE
) -> np.ndarray:
    """The nodes of a branch that has nothing near it, (n, 2). In every step it bends by its
    own bend over 0.3 mm, strays by half of what has gathered of its strays, of which 0.75
    goes on into the next step, and turns by the share ``outward`` away from the foot, unless
    it is within 0.02 mm of that."""
    x, y, way, gathered = arm.x, arm.y, arm.way, 0.0
    bend = math.radians(rule.bend_deg) * normal(arm.name, 1) * STEP / 0.3
    places = []
    for step in range(arm.steps):
        stray = float(tissue.hash_normal(arm.name, STRAYS, np.int64(step)))
        gathered = 0.75 * gathered + math.radians(rule.wander_deg) * stray
        away = 0.0
        if math.hypot(x - foot[0], y - foot[1]) > 0.02:
            away = math.remainder(math.atan2(y - foot[1], x - foot[0]) - way, 2.0 * math.pi)
        way += bend + 0.5 * gathered + rule.outward * away
        x, y = x + STEP * math.cos(way), y + STEP * math.sin(way)
        places.append((x, y))
    return np.array(places)


##############################################
# What crowns are, read from their nodes     #
##############################################


def branches_of(grown: crowns.Crowns) -> list[np.ndarray]:
    """The branches of crowns as they were laid, each as the numbers of its nodes: a branch
    begins with a node that hangs on a foot or not on the one before it. An arm that goes on
    from the end of a trunk and is laid just after it is one branch with the trunk here."""
    hangs = np.flatnonzero(grown.parent >= 0)
    before = grown.parent[hangs]
    begins = (before != hangs - 1) | (grown.parent[before] < 0)
    return np.split(hangs, np.flatnonzero(begins)[1:]) if len(hangs) else []


def as_planned(grown: crowns.Crowns, planned: list[Branch], begins: float = 1e-9) -> None:
    """Hold that crowns whose branches run straight are the planned branches, each as long as
    it was planned, and no other."""
    found = {}
    for nodes in branches_of(grown):
        last, before = nodes[-1], grown.parent[nodes[0]]
        found[tuple(np.round([grown.x[last], grown.y[last]], 7))] = (before, len(nodes))
    expected = {tuple(np.round(branch.at(branch.steps), 7)): branch for branch in planned}
    assert set(found) == set(expected)
    for end, branch in expected.items():
        before, count = found[end]
        assert count == branch.steps
        assert math.hypot(grown.x[before] - branch.x, grown.y[before] - branch.y) < begins


def cross(planned: list[Branch]) -> bool:
    """Whether two straight branches cross each other away from the places that they leave."""

    def side(p: tuple[float, float], q: tuple[float, float], r: tuple[float, float]) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    ends = [((one.x, one.y), one.at(one.steps)) for one in planned]
    for number, (a, b) in enumerate(ends):
        for c, d in ends[:number]:
            if (
                side(a, b, c) * side(a, b, d) < -1e-15
                and side(c, d, a) * side(c, d, b) < -1e-15
            ):
                return True
    return False


def crossings(grown: crowns.Crowns) -> int:
    """How many pairs of pieces cross each other, of those that share no node."""
    hangs = np.flatnonzero(grown.parent >= 0)
    before = grown.parent[hangs]
    at = np.column_stack([grown.x, grown.y])
    a, b = at[hangs], at[before]
    i, j = cKDTree(0.5 * (a + b)).query_pairs(1.01 * STEP, output_type="ndarray").T
    apart = (hangs[i] != before[j]) & (before[i] != hangs[j]) & (before[i] != before[j])
    i, j = i[apart], j[apart]

    def side(p: np.ndarray, q: np.ndarray, r: np.ndarray) -> np.ndarray:
        way, to = q - p, r - p
        return np.sign(way[:, 0] * to[:, 1] - way[:, 1] * to[:, 0])

    one = side(a[i], b[i], a[j]) * side(a[i], b[i], b[j]) < 0
    return int((one & (side(a[j], b[j], a[i]) * side(a[j], b[j], b[i]) < 0)).sum())


##############################################
# A foot alone                               #
##############################################


def test_the_numbers_of_the_tests_are_all_numbers_of_the_rule() -> None:
    """The record of the rule holds these numbers and no other, and with the numbers of the
    tests in it every one of them is another than its default: no test of this file hangs on a
    default."""
    defaults = dataclasses.asdict(crowns.Rule())
    assert set(defaults) == set(THE_NUMBERS_OF_THE_TESTS)
    assert dataclasses.asdict(numbers()) == THE_NUMBERS_OF_THE_TESTS
    assert crowns.STEP == STEP
    assert (tissue.STREAMS["crown"], tissue.STREAMS["crown_way"]) == (CROWN, STRAYS)


@pytest.mark.parametrize("fans", (0.0, 0.5, 1.0))
@pytest.mark.parametrize("unequal", (0.0, 0.9))
def test_the_arms_of_a_foot_are_as_many_as_long_and_where_its_name_says(
    fans: float, unequal: float
) -> None:
    """Of 24 crowns without a trunk, whose arms run straight and are too short to fork: as many
    arms as the rule has it, each in its direction and as long as planned. A strong crown has
    more and longer ones, up to a bound; and a crown is about its whole foot or on one side.
    """
    rule = {**PLAIN, "fans": fans, "unequal": unequal, "spread": 0.1}
    rule |= dict(long=0.04, shortest=0.01)
    many, long, in_common = set(), set(), []
    for number in range(24):
        planned = arms_of_the_foot(numbers(**rule), name_of(number))
        assert all(1 <= arm.steps <= 8 for arm in planned)
        grown = alone(number, **rule)
        as_planned(grown, planned)
        many.add(len(planned))
        long.update(arm.steps for arm in planned)
        first = np.flatnonzero(grown.parent == 0)
        ways = np.arctan2(grown.y[first] - grown.y[0], grown.x[first] - grown.x[0])
        in_common.append(abs(np.exp(1j * ways).mean()))
    assert len(many) >= 4 and min(many) == (3 if unequal else 5) and len(long) >= 3
    assert max(many) == 9
    # how far the arms have one way in common: arms on one side over 4 radians have 0.45 of
    # it and over 2.4 radians 0.78, arms on all sides next to nothing
    expected = {0.0: (0.0, 0.25), 0.5: (0.25, 0.5), 1.0: (0.5, 0.8)}[fans]
    assert expected[0] <= np.mean(in_common) <= expected[1], np.mean(in_common)


@pytest.mark.parametrize("fans", (0.0, 1.0))
def test_a_trunk_leaves_the_foot_and_sends_arms_from_its_sides_and_from_its_end(
    fans: float,
) -> None:
    """Of the crowns with a trunk among 60, whose branches run straight and are too short to
    fork, those of which no two planned branches would cross are what the rule has: the trunk in
    the first direction of the foot, one arm to a side from every fourth of its nodes, three
    from its end, and the other arms of the foot, which leave out the first of them and lie away
    from the trunk where the crown is on one side."""
    rule = {**PLAIN, "fans": fans, "trunks": 1.0, "unequal": 0.3}
    rule |= dict(long=0.055, shortest=0.02, longest=0.8)
    held, sent = 0, set()
    for number in range(60):
        name = name_of(number)
        trunk, of_the_trunk = trunk_with_its_arms(numbers(**rule), name)
        arms = arms_of_the_foot(numbers(**rule), name, with_a_trunk=True)
        planned = [trunk, *of_the_trunk, *arms]
        assert all(2 <= arm.steps <= 8 for arm in planned[1:])
        if cross(planned):
            continue
        grown = alone(number, **rule)
        # the first arm that goes straight on from the end of the trunk is one with it here
        nodes = np.arange(1, trunk.steps + 1)
        assert np.array_equal(grown.parent[nodes], nodes - 1)
        places = [trunk.at(step) for step in range(1, trunk.steps + 1)]
        np.testing.assert_allclose(
            np.column_stack([grown.x[nodes], grown.y[nodes]]), places, atol=1e-9
        )
        assert len(grown.x) == 1 + sum(arm.steps for arm in planned)
        ends = {tuple(np.round(arm.at(arm.steps), 7)) for arm in planned[1:]}
        with_none_behind = np.setdiff1d(np.arange(1, len(grown.x)), grown.parent)
        assert ends == {
            tuple(np.round([grown.x[node], grown.y[node]], 7)) for node in with_none_behind
        }
        held += 1
        sent.add(len(of_the_trunk) - 3)
    assert held >= 10 and len(sent) >= 3


def test_a_share_of_the_crowns_has_a_trunk() -> None:
    """A crown has a trunk where the draw of its name for it lies below the share: with the
    share 0 none has one, with 1 all, and with 0.5 the crowns that the draw says. Seen in the
    lumens, since a trunk alone is as wide as this."""
    rule = {**PLAIN, "trunk_lumen": 5.0, "widest": 9.0}
    for trunks in (0.0, 0.5, 1.0):
        has = [
            bool((alone(number, **{**rule, "trunks": trunks}).lumen > 4.9 * LUMEN).any())
            for number in range(20)
        ]
        assert has == [share_of(name_of(number), 5) < trunks for number in range(20)]
        assert (0 < sum(has) < 20) == (trunks == 0.5)


def test_an_arm_runs_node_by_node_as_its_hashes_say() -> None:
    """Three arms about a foot alone bend, stray from step to step and turn away from the foot:
    every node of every arm that crosses no other stands where the rule puts it, to a millionth
    of a millimetre."""
    rule = numbers(arms=(3, 3), fans=0.0, trunks=0.0, free=1.0, unequal=0.0)
    held = 0
    for number in range(12):
        arms = arms_of_the_foot(rule, name_of(number))
        grown = alone(number, arms=(3, 3), fans=0.0, trunks=0.0, free=1.0, unequal=0.0)
        of_the_foot = [nodes for nodes in branches_of(grown) if grown.parent[nodes[0]] == 0]
        # laid in the order of their planned lengths, the longest first
        ways = sorted((way_in_the_open(rule, arm) for arm in arms), key=len, reverse=True)
        assert len(of_the_foot) == 3
        for nodes, way in zip(sorted(of_the_foot, key=len, reverse=True), ways):
            places = np.column_stack([grown.x[nodes], grown.y[nodes]])
            if len(places) == len(way) and np.abs(places - way).max() < 1e-6:
                held += 1
    assert held >= 34


@pytest.mark.parametrize("outward", (0.0, 0.6))
def test_a_branch_turns_away_from_the_foot(outward: float) -> None:
    """With ``outward`` the ends of the arms point away from the foot, however they bent on
    their way there; without it a bend stays what it is."""
    rule = dict(arms=(4, 4), fans=0.0, trunks=0.0, wander_deg=0.0, bend_deg=80.0, unequal=0.0)
    off = []
    for number in range(20):
        grown = alone(number, **rule, outward=outward)
        for nodes in branches_of(grown):
            if grown.parent[nodes[0]] == 0:
                out = math.atan2(grown.y[nodes[-1]] - ALONE[1], grown.x[nodes[-1]] - ALONE[0])
                way = math.atan2(grown.along_y[nodes[-1]], grown.along_x[nodes[-1]])
                off.append(abs(math.remainder(way - out, 2.0 * math.pi)))
    assert len(off) > 60
    assert np.median(off) < 0.06 if outward else np.median(off) > 0.2


def test_the_arm_that_is_planned_the_longest_runs_first() -> None:
    """The arms of a crown are laid in the order of their planned lengths, so that a long one is
    not ended by a short one that stands in its way."""
    rule = {**PLAIN, "spread": 0.5, "long": 0.10, "arms": (6, 6)}
    longer_later = 0
    for number in range(12):
        planned = arms_of_the_foot(numbers(**rule), name_of(number))
        grown = alone(number, **rule)
        laid = [len(n) for n in branches_of(grown) if grown.parent[n[0]] == 0]
        assert laid == sorted((arm.steps for arm in planned if arm.steps >= 4), reverse=True)
        longer_later += [arm.steps for arm in planned] != sorted(laid, reverse=True)
    assert longer_later >= 10


@pytest.mark.parametrize("fork_again", (0.0, 0.5, 1.0))
def test_an_arm_forks_on_its_way_and_what_leaves_it_forks_again(fork_again: float) -> None:
    """Every arm of nine nodes and more forks once, between two shares of its length and by an
    angle between the two of the rule; the branch that leaves it and what is left of the arm
    fork once more in a share of the cases, and so does what leaves these, to a third fork."""
    rule = {**PLAIN, "arms": (3, 3), "long": 0.36, "fork_again": fork_again}
    held, many = 0, []
    for number in range(30):
        arms = arms_of_the_foot(numbers(**rule), name_of(number))
        planned = [
            branch for arm in arms for branch in (arm, *forks_of(numbers(**rule), arm))
        ]
        planned = [branch for branch in planned if branch.steps * STEP >= 0.04 - 1e-9]
        reach = max(
            math.hypot(x - ALONE[0], y - ALONE[1])
            for x, y in (branch.at(branch.steps) for branch in planned)
        )
        if cross(planned) or reach > 0.41:
            continue
        as_planned(alone(number, **rule), planned)
        held += 1
        many.append(len(planned) / len(arms))
    assert held >= 8
    if fork_again == 0.0:
        assert set(many) == {2.0}
    else:
        assert np.mean(many) > (2.5 if fork_again == 0.5 else 3.5)


def test_a_piece_is_the_wider_the_more_of_the_crown_hangs_on_it() -> None:
    """The lumen of a piece is that of an end, and so much more as the length of the crown
    beyond it has it, by a power of that length and up to a length from which it is whole. How
    much more it is, and how wide a trunk is at the least, follows the strength of the crown up
    to a bound. A foot has the lumen of the widest piece that ends there."""
    rule = numbers(unequal=0.8, trunks=1.0)
    widest_of_all, of_trunks = 0.0, 0
    for number in range(16):
        grown = alone(number, unequal=0.8, trunks=1.0)
        strong = strength(rule, name_of(number))
        beyond = np.zeros(len(grown.x))
        for node in range(len(grown.x) - 1, 0, -1):
            beyond[grown.parent[node]] += beyond[node] + STEP
        share = np.minimum(1.0, beyond / rule.more_mm) ** rule.more_power
        wide = rule.lumen + rule.more * min(1.6, strong) * share
        trunk, _ = trunk_with_its_arms(rule, name_of(number))
        of_the_trunk = np.arange(1, trunk.steps + 1)
        least = 1.0 + (rule.trunk_lumen - 1.0) * min(1.4, strong)
        # one that is planned shorter than a shortest branch is none
        if trunk.steps * STEP >= rule.shortest:
            assert np.array_equal(grown.parent[of_the_trunk], of_the_trunk - 1)
            wide[of_the_trunk] = np.maximum(wide[of_the_trunk], least)
            of_trunks += 1
        wide[0] = wide[np.flatnonzero(grown.parent == 0)].max()
        np.testing.assert_allclose(grown.lumen, LUMEN * wide, rtol=1e-12)
        # an end is what the rule calls one, and no piece is wider than the one before it
        # but where a trunk ends
        ends = np.setdiff1d(np.arange(1, len(grown.x)), grown.parent)
        np.testing.assert_allclose(grown.lumen[ends], LUMEN * rule.lumen, rtol=1e-12)
        hangs = np.flatnonzero(grown.parent > 0)
        assert (grown.lumen[hangs] <= grown.lumen[grown.parent[hangs]] + 1e-15).all()
        widest_of_all = max(widest_of_all, float(grown.lumen.max()))
    assert 10 < of_trunks < 16 and widest_of_all == pytest.approx(LUMEN * (1.0 + 0.8 * 1.4))


@pytest.mark.parametrize("trunk_lumen, above", ((1.8, 0.8), (1.0, 0.0), (0.6, 0.0)))
def test_the_trunk_of_a_stronger_crown_is_never_the_narrower(
    trunk_lumen: float, above: float
) -> None:
    """A trunk on which nothing hangs that would make it wider has ``trunk_lumen``, and what
    that has above one capillary lumen follows the strength of the crown up to a bound. Where
    it has nothing above it, the trunks of all crowns are alike: none is narrower for the
    strength of its crown."""
    given = dict(unequal=0.8, trunks=1.0, lumen=0.4, more=0.0, trunk_lumen=trunk_lumen)
    rule, strengths = numbers(**given), []
    for number in range(16):
        grown, strong = alone(number, **given), strength(rule, name_of(number))
        trunk, _ = trunk_with_its_arms(rule, name_of(number))
        if trunk.steps * STEP >= rule.shortest:
            wide = min(1.0, trunk_lumen) + above * min(1.4, strong)
            found = grown.lumen[1 : trunk.steps + 1]
            np.testing.assert_allclose(found, LUMEN * wide, rtol=1e-12)
            strengths.append(strong)
    assert min(strengths) < 0.8 and max(strengths) > 1.4


def test_no_piece_is_wider_than_the_bound_whatever_the_strength() -> None:
    """With ``widest`` every piece, of an arm as of a trunk, and the foot have the lesser of
    that bound and of the lumen that they have without it. The bound moves no node."""
    places = ("x", "y", "parent", "foot", "along_x", "along_y")
    bound = {1.7: 0, 1.2: 0, 0.8: 0}
    for number in range(8):
        free = alone(number, unequal=0.8, trunks=1.0, widest=9.0)
        for widest in bound:
            held = alone(number, unequal=0.8, trunks=1.0, widest=widest)
            for column in places:
                np.testing.assert_array_equal(getattr(held, column), getattr(free, column))
            least = np.minimum(free.lumen, widest * LUMEN)
            np.testing.assert_allclose(held.lumen, least, rtol=1e-12)
            bound[widest] += int((held.lumen < free.lumen).sum())
    # the last is below the lumen of an end, so that it binds everywhere
    assert 0 < bound[1.7] < bound[1.2] < bound[0.8]


@pytest.mark.parametrize("longest", (0.152, 0.302))
def test_no_branch_is_longer_than_longest_and_none_shorter_than_shortest(
    longest: float,
) -> None:
    """A branch that is planned longer than ``longest`` runs so far and no farther; one that
    would be shorter than ``shortest`` is none, whatever ended it. The arms of these crowns are
    planned long enough for the first and some of them short enough for the second."""
    rule = {**PLAIN, "longest": longest, "long": 0.12, "spread": 0.9, "shortest": 0.075}
    long, short, laid = 0, 0, 0
    for number in range(20):
        planned = arms_of_the_foot(numbers(**rule), name_of(number))
        steps = sorted(arm.steps for arm in planned if arm.steps >= 8)
        grown = alone(number, **rule)
        arms = [len(n) for n in branches_of(grown) if grown.parent[n[0]] == 0]
        assert sorted(arms) == steps
        assert min(len(nodes) for nodes in branches_of(grown)) >= 8
        long += sum(count == round(longest / STEP) for count in arms)
        short += len(planned) - len(steps)
        laid += len(arms)
    assert long >= 5 and short >= 5 and laid > 40


##############################################
# What a branch keeps from                   #
##############################################


def test_a_branch_turns_along_what_stands_beside_its_way_and_ends_before_it() -> None:
    """A wall beside the way of an arm, which runs straight otherwise. Most arms that come to it
    at 25 degrees turn along it and are as long as they were planned; one that comes at 80
    degrees ends there, and so would every arm if none turned. No node of either stands behind
    the wall, as far as the cells of the lattice have it."""
    rule = {**PLAIN, "arms": (3, 3), "long": 0.24}
    along, against = 0, 0
    for number in range(12):
        arm = arms_of_the_foot(numbers(**rule), name_of(number))[0]
        for degrees, turns in ((25.0, True), (80.0, False)):
            # a wall through the place at 0.10 mm of the arm, so many degrees to its way
            (x, y), of_it = arm.at(10), arm.at(5)
            normal_to = arm.way + math.pi / 2.0 - math.radians(degrees)
            to = math.cos(normal_to), math.sin(normal_to)

            def before(px: np.ndarray, py: np.ndarray) -> np.ndarray:
                return (px - x) * to[0] + (py - y) * to[1] < 0.0

            grown = alone(number, allowed=before, **rule)
            behind = (grown.x - x) * to[0] + (grown.y - y) * to[1]
            assert behind.max() < 0.75 * STEP
            first = [
                nodes
                for nodes in branches_of(grown)
                if grown.parent[nodes[0]] == 0
                and np.hypot(grown.x[nodes] - of_it[0], grown.y[nodes] - of_it[1]).min()
                < 1e-9
            ]
            assert len(first) == 1
            if turns:
                along += len(first[0]) == 24
            else:
                against += len(first[0]) < 13
    assert along >= 7 and against == 12


def test_where_a_branch_may_stand_is_read_at_the_middles_of_the_cells_of_a_lattice() -> None:
    """The mask is asked once for a foot, at the middles of cells of 0.01 mm at absolute
    coordinates, as far about it as a crown can reach; and a node stands in a cell whose middle
    may be stood on. So two feet that ask about one place hear the same of it."""
    asked = []

    def spotted(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        asked.append((px.copy(), py.copy()))
        i, j = np.floor(px / STEP).astype(int), np.floor(py / STEP).astype(int)
        return tissue.hash01(KEY, CROWN, i // 6, j // 6, 5) > 0.12

    names, x, y = (column[:6] for column in the_feet())
    grown = crowns.grow(names, x, y, spotted, LUMEN, numbers())
    assert len(asked) == 6
    for (px, py), at_x, at_y in zip(asked, x, y):
        for places, at in ((px, at_x), (py, at_y)):
            cells = places / STEP - 0.5
            assert np.abs(cells - np.round(cells)).max() < 1e-6
            assert places.min() < at - 0.42 + 0.005 and places.max() > at + 0.42 - 0.005
    hangs = grown.parent >= 0
    middle = [(np.floor(v[hangs] / STEP) + 0.5) * STEP for v in (grown.x, grown.y)]
    assert spotted(*middle).all() and hangs.sum() > 300
    # and some branch would have stood on a spot: without them the crowns are others
    free = crowns.grow(names, x, y, everywhere, LUMEN, numbers())
    middle = [(np.floor(v / STEP) + 0.5) * STEP for v in (free.x[6:], free.y[6:])]
    assert not spotted(*middle).all()


def test_a_branch_keeps_from_the_others_but_for_its_beginning() -> None:
    """Beyond ``free`` of the place that it left, no node of a branch lies nearer than 0.8 of
    ``clear`` to a node of its crown that was laid before it, nor to one of its own that lies
    farther behind it than ``free`` and ``clear`` together; and nearly all lie farther than
    ``clear``. Within ``free`` they do lie nearer."""
    for changed in ({}, dict(clear=0.04), dict(free=0.05, bend_deg=120.0)):
        rule, grown = numbers(**changed), of_the_tissue(**changed)
        at = np.column_stack([grown.x, grown.y])
        feet = len(the_feet()[0])
        behind = math.ceil((rule.free + rule.clear) / STEP)
        nearest, near_the_beginning = [], []
        for nodes in branches_of(grown):
            begin = at[grown.parent[nodes[0]]]
            foot = grown.foot[nodes[0]]
            of_the_crown = np.flatnonzero(grown.foot[: nodes[0]] == foot)
            for number, node in enumerate(nodes):
                seen = np.concatenate([of_the_crown, nodes[: max(number - behind, 0)]])
                away = np.hypot(*(at[seen] - at[node]).T).min()
                if np.hypot(*(at[node] - begin)) > rule.free:
                    nearest.append(away)
                else:
                    near_the_beginning.append(away)
        assert len(nearest) > 1000 and feet == 40
        assert min(nearest) >= 0.8 * rule.clear
        assert np.mean(np.array(nearest) >= rule.clear) > 0.85
        assert min(near_the_beginning) < 0.5 * rule.clear


@pytest.mark.parametrize("free", (0.032, 0.09))
def test_no_two_pieces_of_a_crown_cross(free: float) -> None:
    """Not even near the beginning of a branch, where it does not keep from the others: with a
    wide ``free`` arms that stray would cross there by the dozen."""
    for changed in ({}, dict(wander_deg=20.0, arms=(9, 12))):
        grown = of_the_tissue(free=free, **changed)
        assert (grown.parent >= 0).sum() > 3000
        assert crossings(grown) == 0


def of_feet_far_apart(count: int, **changed: Any) -> crowns.Crowns:
    """The crowns of so many feet in the open, 1.1 mm from each other: none reads another."""
    x, y = 1.1 * (np.arange(count) % 10), 1.1 * (np.arange(count) // 10)
    names = tissue.hash_u64(KEY, CROWN, 1000 + np.arange(count))
    return crowns.grow(names, x, y, everywhere, LUMEN, numbers(**changed))


@pytest.mark.parametrize(
    "changed, short",
    [
        (dict(clear=0.010), 0.010),
        (dict(clear=0.012), 0.012),
        (dict(wander_deg=20.0, arms=(9, 12)), 0.025),
        (dict(wander_deg=40.0), 0.025),
        (dict(wander_deg=90.0, bend_deg=180.0, clear=0.010), 0.010),
    ],
)
def test_a_branch_crosses_no_other_and_not_itself_whatever_the_numbers(
    changed: dict[str, Any], short: float
) -> None:
    """On the crowns of 150 feet. With a clearance of little more than a step a branch keeps so
    near to others that a step which begins in its free stretch and ends beyond it could cross
    one: such a step is asked as one that ends within the stretch is. And a branch that strays
    by tens of degrees a step curls: it does not look at its last nodes, which are near it
    however straight it runs, but it crosses none of its own pieces. With each of these numbers
    a rule that asks a step for crossings only where it ends within the free stretch, and never
    of its own branch, leaves pairs of pieces that cross. No node beyond the free stretch lies
    nearer to those of others than 0.8 of the clearance."""
    rule, grown = numbers(**changed), of_feet_far_apart(150, **changed)
    assert rule.clear == short and (grown.parent >= 0).sum() > 8_000
    assert crossings(grown) == 0
    at = np.column_stack([grown.x, grown.y])
    for nodes in branches_of(grown)[::25]:
        begin = at[grown.parent[nodes[0]]]
        foot = grown.foot[nodes[0]]
        others = np.flatnonzero(grown.foot[: nodes[0]] == foot)
        beyond = nodes[np.hypot(*(at[nodes] - begin).T) > rule.free]
        if len(beyond):
            assert cdist(at[beyond], at[others]).min() >= 0.8 * short - 1e-12


##############################################
# The crowns of a tissue                     #
##############################################


def test_crowns_are_trees_about_their_feet(grown: crowns.Crowns) -> None:
    """The feet stand first, in their order and at their places. Every other node hangs on one
    that stands before it and belongs to the foot of that; its piece is one step long, and the
    vector along it leads away from the foot."""
    names, x, y = the_feet()
    count = len(names)
    assert np.array_equal(grown.x[:count], x) and np.array_equal(grown.y[:count], y)
    assert np.array_equal(grown.foot[:count], np.arange(count))
    assert (grown.parent[:count] == -1).all()
    assert not grown.along_x[:count].any() and not grown.along_y[:count].any()
    hangs = np.arange(count, len(grown.x))
    before = grown.parent[hangs]
    assert (before >= 0).all() and (before < hangs).all()
    assert np.array_equal(grown.foot[hangs], grown.foot[before])
    assert (np.diff(grown.foot[hangs]) >= 0).all(), "crown after crown"
    ahead_x, ahead_y = grown.x[hangs] - grown.x[before], grown.y[hangs] - grown.y[before]
    np.testing.assert_allclose(np.hypot(ahead_x, ahead_y), STEP, rtol=1e-9)
    np.testing.assert_allclose(grown.along_x[hangs], ahead_x / STEP, atol=1e-9)
    np.testing.assert_allclose(grown.along_y[hangs], ahead_y / STEP, atol=1e-9)
    assert {column.dtype for column in (grown.parent, grown.foot)} == {np.dtype(np.int64)}
    assert (grown.lumen > LUMEN * 1.04).all() and (grown.lumen < LUMEN * 2.2).all()
    # nearly every foot has a crown, though 40 feet share a square of 2.4 mm
    sizes = np.bincount(grown.foot[hangs], minlength=count)
    assert (sizes > 0).sum() >= 35 and np.median(sizes) > 80


def test_no_node_lies_farther_from_its_foot_than_longest_and_some_as_far(
    grown: crowns.Crowns,
) -> None:
    """A branch that leaves an arm far out ends where it would come farther than ``longest``
    from the foot, so that nothing beyond says what stands at a place."""
    for longest, crown in ((0.42, grown), (0.25, of_the_tissue(longest=0.25))):
        away = np.hypot(crown.x - crown.x[crown.foot], crown.y - crown.y[crown.foot])
        assert 0.97 * longest < away.max() <= longest


def test_the_crowns_of_two_feet_keep_clear_of_each_other(grown: crowns.Crowns) -> None:
    """No node of one crown lies nearer than ``clear`` to a node of another, though none knows
    the other: a branch ends where another foot is not farther by ``clear`` than its own. A
    foot as near to another as ``clear`` is bare, and so is the other."""
    at = np.column_stack([grown.x, grown.y])
    hangs = np.flatnonzero(grown.parent >= 0)
    away, other = cKDTree(at).query(at[hangs], k=60)
    another = grown.foot[other] != grown.foot[hangs][:, None]
    nearest = np.where(another, away, np.inf).min(axis=1)
    assert 0.025 <= nearest.min() < 0.030
    # the feet as well: a node is nearer to its own foot than to any other, by clear
    names, x, y = the_feet()
    to_feet = cdist(at[hangs], np.column_stack([x, y]))
    own = to_feet[np.arange(len(hangs)), grown.foot[hangs]]
    to_feet[np.arange(len(hangs)), grown.foot[hangs]] = np.inf
    assert (to_feet.min(axis=1) >= own + 0.025 - 1e-12).all()

    for apart, bare in ((0.0249, True), (0.06, False)):
        two = crowns.grow(
            names[:2], np.array([0.0, apart]), np.zeros(2), everywhere, LUMEN, numbers()
        )
        assert (len(two.x) == 2) == bare


def test_no_branch_stands_where_none_may(grown: crowns.Crowns) -> None:
    """The nodes of the made-up tissue lie outside its disc, as far as a cell of the lattice on
    which that is read has it, and some lie at it. Where no branch may stand anywhere a foot is
    a foot alone, with the lumen of an end; and it stands where it is put all the same."""
    x, y, radius = BARRED
    hangs = grown.parent >= 0
    away = np.hypot(grown.x[hangs] - x, grown.y[hangs] - y)
    assert radius - 0.0071 < away.min() < radius + 0.02
    bare = crowns.grow(*the_feet(), nowhere, LUMEN, numbers())
    assert len(bare.x) == 40 and (bare.parent == -1).all()
    np.testing.assert_allclose(bare.lumen, LUMEN * 1.05, rtol=1e-12)


def of_a_foot(grown: crowns.Crowns, foot: int) -> list[np.ndarray]:
    """The nodes of one crown: places, the lumen, and how many nodes before each stands the one
    that it hangs on, 0 for one that hangs on the foot."""
    nodes = np.flatnonzero((grown.foot == foot) & (grown.parent >= 0))
    before = grown.parent[nodes]
    back = np.where(before == foot, 0, nodes - before)
    return [grown.x[nodes], grown.y[nodes], grown.lumen[nodes], back]


def test_a_crown_follows_from_the_feet_about_it_and_from_nothing_else(
    grown: crowns.Crowns,
) -> None:
    """The crown of a foot is the same bit for bit whether it is grown among all feet or only
    among those within twice ``longest`` and ``clear`` of it, in whatever order they are given,
    and whether or not the other crowns are there. Without the nearest of them it is another
    one."""
    names, x, y = the_feet()
    others = 0
    for foot in range(0, 40, 5):
        away = np.hypot(x - x[foot], y - y[foot])
        near = np.flatnonzero(away <= 2 * 0.42 + 0.025)
        assert len(near) < 40
        near = near[np.argsort(tissue.hash01(names[near], CROWN, np.int64(77)))]
        again = crowns.grow(names[near], x[near], y[near], outside_the_disc, LUMEN, numbers())
        for one, two in zip(of_a_foot(grown, foot), of_a_foot(again, list(near).index(foot))):
            assert np.array_equal(one, two), foot
        without = near[near != np.where(away > 0, away, np.inf).argmin()]
        other = crowns.grow(
            names[without], x[without], y[without], outside_the_disc, LUMEN, numbers()
        )
        others += len(of_a_foot(other, list(without).index(foot))[0]) != len(
            of_a_foot(grown, foot)[0]
        )
    assert others >= 5


def test_a_foot_of_which_no_crown_is_asked_is_known_to_the_others(
    grown: crowns.Crowns,
) -> None:
    """A field asks for the crowns of the feet in its box and names the places of those outside
    (``others``). The crowns are then those that grow among all feet, bit for bit, in whatever
    order the others are named; none grows about these, and nothing of them is in what comes
    back. Without a word of them some crowns are other ones."""
    names, x, y = the_feet()
    inside = x < 0.1
    feet, places_of_others = np.flatnonzero(inside), np.column_stack([x, y])[~inside]
    assert 10 < len(feet) < 30
    asked = names[inside], x[inside], y[inside], outside_the_disc, LUMEN, numbers()
    for told in (places_of_others, places_of_others[::-1], places_of_others.tolist()):
        some = crowns.grow(*asked, others=told)
        assert np.array_equal(some.x[: len(feet)], x[inside])
        assert set(some.foot.tolist()) == set(range(len(feet)))
        for number, foot in enumerate(feet.tolist()):
            for one, two in zip(of_a_foot(grown, foot), of_a_foot(some, number)):
                assert np.array_equal(one, two), foot
    alone_in_the_box = crowns.grow(*asked)
    assert digest(alone_in_the_box) == digest(crowns.grow(*asked, others=np.zeros((0, 2))))
    assert digest(alone_in_the_box) != digest(crowns.grow(*asked, others=places_of_others))
    # how far another foot can say what stands about one
    rule = numbers()
    assert rule.apart == 2 * rule.longest + rule.clear


def test_a_crown_is_that_of_its_name() -> None:
    """Two feet of one name have the same crown at their two places, and another name another
    one."""
    one, two = alone(3), alone(3, at=(ALONE[0] + 1.0, ALONE[1] - 2.0))
    other = alone(4)
    assert len(one.x) == len(two.x) != len(other.x)
    np.testing.assert_allclose(two.x - one.x, 1.0, atol=1e-9)
    np.testing.assert_allclose(two.y - one.y, -2.0, atol=1e-9)
    assert np.array_equal(one.parent, two.parent)


def test_the_defaults_of_the_rule_grow_crowns_as_well() -> None:
    """Without numbers a crown has the defaults of the rule, and what holds of every crown holds
    of theirs."""
    names, x, y = the_feet()
    rule = crowns.Rule()
    by_default = crowns.grow(names, x, y, outside_the_disc, LUMEN)
    assert digest(by_default) == digest(
        crowns.grow(names, x, y, outside_the_disc, LUMEN, rule)
    )
    foot = by_default.foot
    away = np.hypot(by_default.x - x[foot], by_default.y - y[foot])
    assert away.max() <= rule.longest and (by_default.parent >= 0).sum() > 2000
    assert crossings(by_default) == 0


def test_no_feet_have_no_crowns() -> None:
    """A field without a collecting venule is a field: every array is empty, of its kind."""
    none = crowns.grow(
        np.zeros(0, np.uint64), np.zeros(0), np.zeros(0), everywhere, LUMEN, numbers()
    )
    for entry in dataclasses.fields(crowns.Crowns):
        values = getattr(none, entry.name)
        assert len(values) == 0, entry.name
        assert values.dtype == (np.int64 if entry.name in ("parent", "foot") else float)


##############################################
# Crowns as they are held                    #
##############################################


def digest(grown: crowns.Crowns) -> str:
    """The SHA-256 of crowns: of every array of theirs."""
    told = hashlib.sha256()
    for entry in dataclasses.fields(crowns.Crowns):
        values = getattr(grown, entry.name)
        told.update(str((entry.name, values.dtype.str, values.shape)).encode())
        told.update(np.ascontiguousarray(values).tobytes())
    return told.hexdigest()


def how_numbers_are_computed_here() -> str:
    """The SHA-256 of what the numerical libraries give here for the functions that the growth
    of a crown takes from them: the sine, the cosine and the hypotenuse of numpy and of the
    standard library, the arc tangent and the exponential, powers and the normal quantile, each
    of 20,000 numbers that are hashes. Where one of them has another last digit this is another
    one."""
    many = np.arange(20_000)
    u, v, w = (tissue.hash01(KEY, CROWN, many, draw, 77) for draw in range(3))
    turn, long = 6.5 * (u - 0.5), 0.004 + 1.6 * v
    of_numpy = [np.sin(turn), np.cos(turn), np.hypot(u, w), v**0.65, v**0.6]
    of_numpy.append(tissue.hash_normal(KEY, CROWN, many, 78))
    some = [
        (math.sin(a), math.cos(a), math.atan2(a, b), math.hypot(a, b), math.exp(a))
        for a, b in zip(turn.tolist(), long.tolist())
    ]
    told = hashlib.sha256()
    for found in (*of_numpy, np.array(some)):
        told.update(np.ascontiguousarray(found, dtype="<f8").tobytes())
    return told.hexdigest()


# The crowns of the made-up tissue, held as they are. A change of the module that is not meant
# to change crowns leaves all of it. When the rule is meant to change (the order or the
# arithmetic of a decision, a draw, a stream, a number that stands in the module), every crown of
# every eye is another one: the change says so, and digest and counts are measured again. A
# number of the rule that is set anew moves nothing here, because these crowns are grown with the
# numbers of this file.
#
# The digest is asked where numbers are computed as where it was taken, which the second entry
# says; the counts everywhere, with room for a branch more or less. In 24 trials in which a
# fifth of the last digits of the sines, exponentials and the like was moved at random no node
# came to lie elsewhere.
THE_CROWNS_OF_THE_TESTS: dict[str, Any] = dict(
    sha256="7f8f8fb4ae1927c4045154166979b3ad67af06361d6c6a27cc7ea2afaec31e47",
    computed="d0b685e18af80b631ad083140dbac7c59a97002818fb22dc620f759591ced5b4",
    nodes=3920,
    bare_feet=3,
    ends=296,
    lumens_mm=31.42886739259943,
)


def counts(grown: crowns.Crowns) -> dict[str, Any]:
    """The counts by which crowns are held where numbers are computed otherwise."""
    feet = int((grown.parent < 0).sum())
    hangs = np.flatnonzero(grown.parent >= 0)
    return dict(
        nodes=len(hangs),
        bare_feet=feet - len(np.unique(grown.foot[hangs])),
        ends=len(np.setdiff1d(hangs, grown.parent)),
        lumens_mm=float(grown.lumen.sum()),
    )


def test_the_crowns_of_the_made_up_tissue_are_held_as_they_are(grown: crowns.Crowns) -> None:
    """The crowns of the made-up tissue by their counts, and by their digest where numbers are
    computed as where that was taken: what ``THE_CROWNS_OF_THE_TESTS`` says is measured again
    when the rule is meant to change."""
    held, here = THE_CROWNS_OF_THE_TESTS, how_numbers_are_computed_here()
    print(f"\nnumbers are computed as {here[:16]} here, the crowns are {digest(grown)[:16]}")
    found = counts(grown)
    assert found["nodes"] == pytest.approx(held["nodes"], abs=60)
    assert found["bare_feet"] == held["bare_feet"]
    assert found["ends"] == pytest.approx(held["ends"], abs=3)
    assert found["lumens_mm"] == pytest.approx(held["lumens_mm"], abs=0.5)
    if here == held["computed"]:
        assert digest(grown) == held["sha256"]


IN_A_PROCESS = """
import sys
sys.path[:0] = sys.argv[1:3]
import test_retina_crowns as tests
print(tests.digest(tests.of_the_tissue()))
"""


def test_a_process_of_its_own_grows_the_same_crowns(grown: crowns.Crowns) -> None:
    """The crowns of the made-up tissue from a fresh process, whose numpy warns where that of
    this one raises, are the same bit for bit."""
    package = Path(vivarium_eye_vessels.__file__).resolve().parents[1]
    tests = Path(__file__).resolve().parent
    run = subprocess.run(
        [sys.executable, "-B", "-c", IN_A_PROCESS, str(package), str(tests)],
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert run.returncode == 0, (run.stdout + run.stderr)[-3000:]
    assert run.stdout.strip().splitlines()[-1] == digest(grown)


def test_crowns_draw_no_number_and_leave_what_they_are_given(grown: crowns.Crowns) -> None:
    """The growth of crowns moves neither the generator of numpy nor that of Python, reads
    neither, and writes to none of the arrays that it is given."""
    given = the_feet()
    for values in given:
        values.setflags(write=False)
    np.random.seed(5)
    random.seed(5)
    before = (np.random.get_state()[1].tolist(), random.getstate())
    again = crowns.grow(*given, outside_the_disc, LUMEN, numbers())
    assert (np.random.get_state()[1].tolist(), random.getstate()) == before
    assert digest(again) == digest(grown)


##############################################
# What is refused                            #
##############################################

# What a number of the rule may be, stated a second time: numbers that have to be above 0,
# shares from 0 to 1, angles from 0 to 180 degrees, spreads and a power up to 5. A pair is two
# numbers above 0 of which the first is not above the second; every other number is 0 or more.
ABOVE_0 = "long longest shortest clear lumen more_mm trunk_lumen widest".split()
SHARES = "fans trunks outward fork_again".split()
DEGREES = "wander_deg bend_deg".split()
UP_TO_5 = "spread unequal more_power".split()
PAIRS = "arms trunk fork fork_deg".split()


def refused(name: str, words: str, **changed: Any) -> None:
    """Hold that the record refuses numbers with one sentence that names ``name`` and holds
    ``words``."""
    with pytest.raises(
        ValueError, match=f"^Number '{name}' of the rule of the crowns.* is .*{words}"
    ):
        numbers(**changed)


@pytest.mark.parametrize("name", list(THE_NUMBERS_OF_THE_TESTS))
def test_every_number_of_the_rule_is_refused_by_its_name(name: str) -> None:
    """Whatever kind of number the record holds under a name, it refuses there text, nothing, a
    truth value, what is no finite number, a whole number beyond every 64-bit number and a
    number below 0, and by its name; a number that has to be above 0 also 0; a share more than
    1, an angle more than 180 degrees and a spread more than 5. At its bound it is taken."""
    for value in ("1", None, True, [1.0], np.nan, np.inf, -np.inf, 10**400, -(10**400)):
        refused(name, "", **{name: value})
    if name in PAIRS:
        low, high = THE_NUMBERS_OF_THE_TESTS[name]
        for value in ((high, low), (0.0, high), (-low, high), (low, np.nan), (low,), low):
            refused(name, "two finite numbers above 0, the first not above", **{name: value})
        assert getattr(numbers(**{name: (high, high)}), name) == (high, high)
        return
    refused(name, "above 0" if name in ABOVE_0 else "0 or more", **{name: -1e-9})
    if name in ABOVE_0:
        refused(name, "above 0", **{name: 0.0})
    else:
        others = dict(clear=0.012) if name == "free" else {}
        assert getattr(numbers(**{name: 0.0, **others}), name) == 0.0
    for names, most, words in (
        (SHARES, 1.0, "a share from 0 to 1"),
        (DEGREES, 180.0, "an angle from 0 to 180 degrees"),
        (UP_TO_5, 5.0, "at most 5"),
        (["longest"], 1.0, "at most 1 mm"),
    ):
        if name in names:
            refused(name, words, **{name: most + 1e-6})
            assert getattr(numbers(**{name: most}), name) == most


def test_numbers_that_no_crown_can_have_are_refused() -> None:
    """Refused by the name of the number: arms that are no whole numbers, and more than 32 of
    them, which would take time without bound; a fork behind the end of its branch; an angle of
    a fork above 180 degrees; a shortest branch that is longer than the longest; a clearance
    below a step, with which two branches could pass through each other; and a free stretch
    after which a branch would still be too near to the place that it leaves, so that every
    foot would be bare. The last number that is taken stands beside each."""
    for arms in ((5.5, 9), (5, 9.5), (5, 33), (1, 10**6)):
        refused("arms", "two whole numbers of at most 32", arms=arms)
    assert numbers(arms=(1, 32)).arms == (1, 32) and numbers(arms=(5.0, 9.0)).arms == (5, 9)
    refused("fork", "two shares above 0 and at most 1", fork=(0.3, 1.01))
    assert numbers(fork=(0.3, 1.0)).fork == (0.3, 1.0)
    refused("fork_deg", "two angles of at most 180 degrees", fork_deg=(20.0, 181.0))
    refused("shortest", r"not above 'longest' \(0.42\)", shortest=0.43)
    assert numbers(shortest=0.42).shortest == 0.42
    refused("clear", r"at least one step \(0.01 mm\)", clear=0.0099)
    assert numbers(clear=0.01).clear == 0.01
    for free in (0.0, 0.0099, 0.0101):
        refused("free", r"long enough for a branch to come clear .*'clear', 0.025", free=free)
    # with the shortest that is taken there are crowns, and one step is enough for a small
    # clearance; a fork at the end of its branch is one at its last node
    assert len(alone(1, free=0.0201).x) > 100 and numbers(free=0.0, clear=0.012).free == 0.0
    at_the_end = dict(fork=(1.0, 1.0), fork_again=0.0, shortest=0.01, arms=(3, 3))
    ends = alone(1, **{**PLAIN, **at_the_end})
    arms = [nodes for nodes in branches_of(ends) if ends.parent[nodes[0]] == 0]
    assert len(arms) == 3 and all((ends.parent == nodes[-1]).sum() == 1 for nodes in arms)


def test_numbers_of_numpy_and_lists_are_the_numbers_that_they_hold() -> None:
    """A rule whose numbers are those of numpy, or lists, as a file gives them, grows the crowns
    of the same numbers of Python; what is no rule of the crowns is refused."""
    held = dict(arms=np.array([5, 9]), trunk=[0.11, 0.29], long=np.float64(0.24))
    held |= dict(fork_deg=(25, 45), wander_deg=9, clear=np.float64(0.025))
    assert digest(alone(2, **held)) == digest(alone(2))
    for rule in (THE_NUMBERS_OF_THE_TESTS, 0.24, "Rule"):
        with pytest.raises(
            ValueError, match="numbers of the crowns of the deep bed are a crow"
        ):
            crowns.grow(*the_feet(), everywhere, LUMEN, rule)


def test_feet_that_are_none_are_refused() -> None:
    """Names and places of other lengths, places that are no finite numbers and a table in the
    place of a list: each is refused before a crown is grown."""
    names, x, y = (column[:3] for column in the_feet())
    for given in (
        (names[:2], x, y),
        (names, x[:2], y),
        (names, x, np.array([0.0, np.nan, 0.0])),
        (names, np.array([0.0, np.inf, 0.0]), y),
        (names[None], x[None], y[None]),
        (names[0], x[0], y[0]),
    ):
        with pytest.raises(
            ValueError, match="The feet of crowns are given as their names and"
        ):
            crowns.grow(*given, everywhere, LUMEN, numbers())


def test_other_feet_that_are_none_are_refused() -> None:
    """Three numbers a place, a flat list and a place that is no finite number."""
    for others in (np.zeros((4, 3)), np.zeros(4), [(0.0, np.nan)], [(np.inf, 0.0)], [[]]):
        with pytest.raises(ValueError, match="The other feet, of which no crown is asked"):
            crowns.grow(*the_feet(), everywhere, LUMEN, numbers(), others)


def test_a_lumen_that_is_none_is_refused() -> None:
    for lumen in (0.0, -0.006, np.nan, np.inf, None, "0.006", True):
        with pytest.raises(ValueError, match="The capillary lumen of an eye is one finite"):
            crowns.grow(*the_feet(), everywhere, lumen, numbers())


def test_a_mask_that_does_not_answer_place_for_place_is_refused() -> None:
    """Numbers where truth values are asked, one answer for all places and none: a crown would
    be grown on them without a word."""
    for allowed in (
        lambda px, py: np.ones(px.shape),
        lambda px, py: True,
        lambda px, py: None,
        lambda px, py: np.ones(len(px), dtype=bool),
    ):
        with pytest.raises(ValueError, match="gives one truth value for every place"):
            crowns.grow(*the_feet(), allowed, LUMEN, numbers())
