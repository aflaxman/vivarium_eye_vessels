"""The corners of vessels at their branches, on vessels that are drawn by hand.

In a field with side trees a vessel does not run straight on where a branch leaves it: it
makes a small corner, whose tip is on the side of the branch.
``capillaries._feet_of_branches`` finds where branches leave and how far each draws its
vessel, and ``capillaries._drawn_to_branches`` moves whatever lies about these places. Both
take plain arrays. Here they are given vessels of a few pieces, on which every number can be
counted by hand; what a field makes of them, the zone, the places in its description and its
blood, is held in ``test_retina_capillaries_side_trees.py``.

The rule is a device of the drawing, and nothing here says that a vessel of a retina has such
a corner. How far a branch pulls and how far that reaches are numbers of the tests, so that a
default that is set anew moves none of them. The numbers that stand in the rule itself are
stated here a second time.
"""

import math
from collections.abc import Iterator
from typing import Any

import numpy as np
import pytest
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import capillaries

Point = tuple[float, float]
Way = tuple[float, list[Point]]

# mm: how far a branch draws its foot, and how far from it anything moves, in these tests.
PULL, REACH = 0.016, 0.11
# The numbers of the rule: shares of the lumen of a vessel between which a branch pulls whole;
# the least lumen that counts and the stretch of a branch that gives its direction, mm; and by
# how much the places move at the most, one against the other, mm a mm.
WHOLE_FROM, WHOLE_TO, LEAST, STRETCH, MOST = 0.6, 0.9, 0.009, 0.05, 0.75


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn."""
    with np.errstate(all="raise"):
        yield


def straight(begin: Point, degrees: float, long: float, piece: float = 0.01) -> list[Point]:
    """The nodes of a straight vessel that runs from a place in a direction, that place among
    them, a piece apart."""
    way = np.array([math.cos(math.radians(degrees)), math.sin(math.radians(degrees))])
    steps = piece * np.arange(1, int(round(long / piece)) + 1)[:, None] * way
    return [begin, *map(tuple, (np.array(begin) + steps).tolist())]


# A vessel of 20 um along x through the origin, in two halves that meet there.
HALVES: tuple[Way, Way] = (
    (0.020, straight((0.0, 0.0), 180.0, 0.3)),
    (0.020, straight((0.0, 0.0), 0.0, 0.3)),
)


def graph_of(*ways: Way) -> tuple[np.ndarray, ...]:
    """Vessels as a graph: x and y of its nodes, the two nodes of every piece, and the lumens
    of the pieces. Each way is its lumen (mm) and its places; those of one place are
    joined."""
    places = list(dict.fromkeys(place for _, way in ways for place in way))
    number = {place: k for k, place in enumerate(places)}
    pieces = [
        (number[one], number[other], lumen)
        for lumen, way in ways
        for one, other in zip(way, way[1:])
    ]
    x, y = np.array(places).T
    a, b, lumens = (np.array(column) for column in zip(*pieces))
    return x, y, a, b, lumens


def feet_of(*ways: Way, pull: float = PULL, reach: float = REACH) -> np.ndarray:
    """The feet of the branches of vessels that are given as ways."""
    return capillaries._feet_of_branches(*graph_of(*ways), pull, reach)


def moved(at: np.ndarray, feet: np.ndarray, reach: float = REACH) -> np.ndarray:
    """Where places (n, 2) come to lie."""
    return np.column_stack(capillaries._drawn_to_branches(*at.T, feet, reach))


@pytest.mark.parametrize("degrees", (90.0, 60.0, 115.0))
def test_a_vessel_turns_away_from_a_branch_by_the_angle_that_follows(degrees: float) -> None:
    """A straight vessel with one branch, by hand. The foot of the branch moves by the whole
    pull in the direction of the branch, a place at the distance d from it by (1 - d / reach)
    of that, in the same direction, whatever it is a place of, and one as far as the reach or
    farther not at all. So either half of the vessel stays straight within the reach and
    leaves the foot at an angle of its own: with p the pull along the vessel and q that square
    to it the way on turns away from the branch by atan(q / (reach - p)) + atan(q / (reach +
    p)), 16.6 degrees for a square branch, a pull of 16 um and a reach of 110. The branch
    stays on its straight line, and stands more steeply to the way on."""
    way = np.array([math.cos(math.radians(degrees)), math.sin(math.radians(degrees))])
    branch = (0.014, straight((0.0, 0.0), degrees, 0.2))
    feet = feet_of(*HALVES, branch)
    assert feet == pytest.approx(np.array([[0.0, 0.0, *(PULL * way)]]), abs=1e-15)

    around = np.random.default_rng(4).uniform(-0.2, 0.2, (500, 2))
    far = np.hypot(*around.T)
    after = moved(around, feet)
    expected = around + PULL * np.maximum(1.0 - far / REACH, 0.0)[:, None] * way
    assert after == pytest.approx(expected, abs=1e-15)
    still = far >= REACH
    assert np.array_equal(after[still], around[still]) and 100 < still.sum() < 450

    (tip,) = moved(np.zeros((1, 2)), feet)
    assert tip == pytest.approx(PULL * way, abs=1e-15)
    along, aside = PULL * way
    back, on = (np.array(half[1][1:11]) for half in HALVES)
    turns = [math.atan2(aside, REACH + along), math.atan2(aside, REACH - along)]
    for places, turn, sign in ((back, turns[0], -1.0), (on, turns[1], 1.0)):
        leaves = moved(places, feet) - tip
        angle = np.arctan2(-leaves[:, 1], sign * leaves[:, 0])
        assert angle == pytest.approx(np.full(10, turn), abs=1e-12)
    if degrees == 90.0:
        assert math.degrees(sum(turns)) == pytest.approx(16.55, abs=0.01)
    of_the_branch = moved(np.array(branch[1][1:]), feet) - tip
    leaves = np.degrees(np.arctan2(of_the_branch[:, 1], of_the_branch[:, 0]))
    assert leaves == pytest.approx(np.full(len(leaves), degrees), abs=1e-9)
    # the angle between the branch and the way on is larger by what the way on turned
    assert leaves[0] + math.degrees(turns[1]) > degrees + 7.0


@pytest.mark.parametrize(
    "before, after, branch, share",
    [
        (0.020, 0.020, 0.012, 1.0),
        (0.020, 0.020, 0.018, 1.0),
        (0.020, 0.020, 0.010, 0.5 / WHOLE_FROM),
        (0.030, 0.030, LEAST, 0.3 / WHOLE_FROM),
        (0.020, 0.020, 0.0089, 0.0),
        # the thinner of the two pieces of the vessel counts
        (0.030, 0.020, 0.012, 1.0),
        (0.030, 0.020, 0.010, 0.5 / WHOLE_FROM),
        # the arms of a fork
        (0.020, 0.020, 0.019, (1.0 - 0.95) / (1.0 - WHOLE_TO)),
        (0.030, 0.020, 0.0198, (1.0 - 0.99) / (1.0 - WHOLE_TO)),
        (0.020, 0.020, 0.020, 0.0),
        (0.030, 0.020, 0.020, 0.0),
    ],
)
def test_how_far_a_branch_pulls_by_its_lumen(
    before: float, after: float, branch: float, share: float
) -> None:
    """A branch pulls whole from 0.6 to 0.9 of the lumen of its vessel, below that by less in
    proportion, and above it by less as well, to nothing where it is as wide: a fork of two
    arms of one width draws its vessel to neither, and which of them is wider by a last digit
    makes no difference. One of less than 9 um does not pull."""
    ways = ((before, HALVES[0][1]), (after, HALVES[1][1]))
    square = straight((0.0, 0.0), 90.0, 0.2)
    feet = feet_of(*ways, (branch, square))
    if share == 0.0:
        assert feet.shape == (0, 4)
    else:
        expected = np.array([[0.0, 0.0, 0.0, share * PULL]])
        assert feet == pytest.approx(expected, abs=1e-15)
    for digit in (np.inf, -np.inf):
        other = feet_of(*ways, (float(np.nextafter(branch, digit)), square))
        if branch != LEAST:
            assert np.abs(other[:, 2:]).max(initial=0.0) == pytest.approx(
                share * PULL, abs=1e-14
            )


def test_the_thinnest_of_three_is_the_branch() -> None:
    """Which of three pieces is the branch says the lumen alone: a vessel that becomes thinner
    than what leaves it is drawn to its own way on."""
    leaves = (0.016, straight((0.0, 0.0), 90.0, 0.2))
    feet = feet_of((0.020, HALVES[0][1]), (0.012, HALVES[1][1]), leaves)
    assert feet == pytest.approx(np.array([[0.0, 0.0, PULL, 0.0]]), abs=1e-15)


def test_the_direction_of_a_branch_is_that_of_its_first_50_um() -> None:
    """The direction in which a branch pulls is that of the straight way from its foot to its
    first node at least 0.05 mm along it. A branch that forks before, that ends before or that
    becomes thinner than 9 um says it by the way to there."""
    first = straight((0.0, 0.0), 90.0, 0.03)
    turned = straight(first[-1], 0.0, 0.10)
    whole = (0.014, [*first, *turned[1:]])

    def pulls(*ways: Way) -> np.ndarray:
        (foot,) = feet_of(*HALVES, *ways)[:1]
        assert foot[:2].tolist() == [0.0, 0.0]
        return foot[2:] / math.hypot(*foot[2:])

    def towards(*place: float) -> Any:
        return pytest.approx(np.array(place) / math.hypot(*place), abs=1e-12)

    # 0.03 mm up and 0.02 to the side; one that is bent in 0.1 mm steps goes on over its step
    assert pulls(whole) == towards(0.02, 0.03)
    assert pulls((0.014, [(0.0, 0.0), (0.0, 0.03), (0.1, 0.03)])) == towards(0.1, 0.03)
    assert pulls((0.014, first)) == towards(0.0, 1.0)
    fork = (0.012, straight(first[-1], 120.0, 0.2))
    assert pulls(whole, fork) == towards(0.0, 1.0)
    thin = (0.0085, turned[1:])
    assert pulls((0.014, [*first, turned[1]]), thin) == towards(0.01, 0.03)


def test_what_is_no_foot() -> None:
    """The end of a vessel from which one other goes on is no foot, whatever the two lumens
    and whatever the angle; two vessels that cross have no node in common and draw nothing,
    also where the one has a node on the other; and a branch that is thinner than 9 um where
    it begins is none, though it be wider farther on."""
    on = straight((0.0, 0.0), 70.0, 0.2)
    assert len(feet_of((0.030, HALVES[0][1]), (0.012, on))) == 0
    x, y, a, b, lumens = graph_of(*HALVES)
    across = np.array(straight((0.0, -0.1), 90.0, 0.2))
    more = np.arange(len(across) - 1) + len(x)
    crossing = (
        np.r_[x, across[:, 0]],
        np.r_[y, across[:, 1]],
        np.r_[a, more],
        np.r_[b, more + 1],
        np.r_[lumens, np.full(len(more), 0.014)],
    )
    assert np.abs(across).sum(axis=1).min() < 1e-15
    assert len(capillaries._feet_of_branches(*crossing, PULL, REACH)) == 0
    upward = straight((0.0, 0.0), 90.0, 0.2)
    assert len(feet_of(*HALVES, (0.008, upward[:2]), (0.014, upward[1:]))) == 0


def test_several_branches_of_one_foot() -> None:
    """Two trees can leave a vessel at one node. What they do is added: opposite branches
    leave the vessel straight, or bend it by what the stronger has more. And together they
    draw the foot no farther than one of them does by itself."""

    def pull(*branches: tuple[float, float]) -> np.ndarray:
        ways = [(lumen, straight((0.0, 0.0), at, 0.2)) for lumen, at in branches]
        feet = feet_of(*HALVES, *ways)
        return feet[0, 2:] if len(feet) else np.zeros(2)

    assert pull((0.014, 90.0), (0.013, -90.0)) == pytest.approx([0.0, 0.0], abs=1e-15)
    assert pull((0.014, 90.0), (0.0096, -90.0)) == pytest.approx([0.0, 0.2 * PULL], abs=1e-15)
    side_by_side = pull((0.014, 60.0), (0.013, 120.0))
    assert side_by_side == pytest.approx([0.0, PULL], abs=1e-15)
    apart = pull((0.014, 20.0), (0.013, 160.0))
    assert apart == pytest.approx([0.0, 2.0 * PULL * math.sin(math.radians(20.0))], abs=1e-15)
    of_three = pull((0.009, 80.0), (0.0096, 90.0), (0.0102, 100.0))
    assert math.hypot(*of_three) == pytest.approx(0.85 * PULL, rel=1e-12)
    assert abs(math.degrees(math.atan2(of_three[1], of_three[0])) - 90.0) < 1.0


def side_by_side(apart: float, count: int, turn: float = 0.0) -> list[Way]:
    """A vessel along x with branches at places that lie ``apart``, all to one side, each
    turned by some degrees more than the one before."""
    half = 0.5 * (count - 1)
    feet = [(round((k - half) * apart, 9), 0.0) for k in range(count)]
    line = sorted({*HALVES[0][1], *HALVES[1][1], *feet})
    upward = (0.0145, (90.0 + turn * (k - half) for k in range(count)))
    ways = [(0.020, line)]
    return [*ways, *((upward[0], straight(at, by, 0.1)) for at, by in zip(feet, upward[1]))]


@pytest.mark.parametrize(
    "apart, count, turn", ((0.004, 12, 0.0), (0.02, 9, 15.0), (0.05, 5, 0.0))
)
def test_feet_that_stand_close_together_do_not_fold_the_plane(
    apart: float, count: int, turn: float
) -> None:
    """Feet that lie within twice the reach of each other can move one place together, and
    each pulls the less the more of them there are: by 0.75 of the reach over the sum of what
    those within that distance do, itself among them, where the sum is more. So no two places
    are moved against each other by more than 0.75 of their distance: on a grid of 1 um about
    the feet every two neighbours keep a quarter of their distance at the least, the
    determinant of the map is above 0 everywhere, and no two places of the grid come to lie at
    one."""
    feet = feet_of(*side_by_side(apart, count, turn))
    assert len(feet) == count and (np.diff(feet[:, 0]) > 0.0).all()
    strength = np.hypot(*feet[:, 2:].T)
    for k in range(count):
        near = np.abs(feet[:, 0] - feet[k, 0]) <= 2.0 * REACH
        assert strength[k] == pytest.approx(
            PULL * min(1.0, MOST / (near.sum() * PULL / REACH)), rel=1e-12
        )
    assert strength.max() < PULL or count * PULL < MOST * REACH

    reach = 0.5 * count * apart + 0.03
    across, up = np.arange(-reach, reach, 1e-3), np.arange(-0.03, 0.05, 1e-3)
    grid = np.stack(np.meshgrid(across, up, indexing="ij"), axis=-1)
    after = moved(grid.reshape(-1, 2), feet).reshape(grid.shape)
    steps = [np.diff(after, axis=axis) for axis in (0, 1)]
    for axis, step in enumerate(steps):
        assert np.hypot(step[..., 0], step[..., 1]).min() > 0.2499e-3
        by = np.diff(after - grid, axis=axis)
        assert np.hypot(by[..., 0], by[..., 1]).max() < 0.7501e-3
    one, other = steps[0][:, :-1], steps[1][:-1]
    determinant = 1e6 * (one[..., 0] * other[..., 1] - one[..., 1] * other[..., 0])
    assert determinant.min() > 0.05
    nearest = cKDTree(after.reshape(-1, 2)).query(after.reshape(-1, 2), k=2)[0][:, 1]
    assert nearest.min() > 0.2499e-3
    # with the whole pull of every foot the closest of them would fold it
    whole = feet.copy()
    whole[:, 2:] *= (PULL / strength)[:, None]
    folded = np.diff(moved(grid.reshape(-1, 2), whole).reshape(grid.shape), axis=1)
    assert (folded[..., 1].min() < 0.0) == (apart == 0.004)


def test_a_foot_follows_from_what_lies_near_it_and_from_no_order() -> None:
    """The pieces in another order, numbered and turned otherwise give the same feet, to the
    last bit, in the order of their places. And a foot that lies farther than twice the reach
    from others leaves them as they are: what a place becomes follows from the feet within the
    reach of it, from those within twice the reach of these and from the beginnings of their
    branches, and so not from where the box of a field ends."""
    ways = side_by_side(0.03, 7, 12.0)
    x, y, a, b, lumens = graph_of(*ways)
    feet = capillaries._feet_of_branches(x, y, a, b, lumens, PULL, REACH)
    draw = np.random.default_rng(9)
    number, order = draw.permutation(len(x)), draw.permutation(len(a))
    turned = draw.random(len(a)) < 0.5
    ends = np.where(turned, b, a), np.where(turned, a, b)
    again = capillaries._feet_of_branches(
        *(at[np.argsort(number)] for at in (x, y)),
        *(number[end][order] for end in ends),
        lumens[order],
        PULL,
        REACH,
    )
    assert np.array_equal(again, feet) and len(feet) == 7

    far = feet[-1, 0] + 2.0 * REACH
    for beyond, same in ((1e-6, True), (-1e-6, False)):
        at = (far + beyond, 0.5)
        elsewhere = [
            (0.020, [(at[0] - 0.05, 0.0), (at[0], 0.0), (at[0] + 0.05, 0.0)]),
            (0.014, [(at[0], 0.0), (at[0], 0.06)]),
        ]
        more = feet_of(*ways, *elsewhere)
        assert len(more) == 8 and np.array_equal(more[:7], feet) == same
    places = draw.uniform(-0.2, 0.2, (300, 2))
    both = moved(places, feet)
    # the feet one after the other, each on what it is alone
    alone = places.copy()
    for foot in feet:
        off = np.hypot(*(places - foot[:2]).T)
        alone += np.maximum(1.0 - off / REACH, 0.0)[:, None] * foot[2:]
    assert both == pytest.approx(alone, abs=1e-15)
    shuffled = draw.permutation(300)
    assert np.array_equal(moved(places[shuffled], feet), both[shuffled])


def test_without_a_branch_nothing_moves() -> None:
    """Without a foot the places are handed back as they are, and so are no places. What is
    given is not written to."""
    places = np.random.default_rng(1).uniform(-0.1, 0.1, (50, 2))
    x, y = places.T
    given = capillaries._drawn_to_branches(x, y, np.zeros((0, 4)), REACH)
    assert given[0] is x and given[1] is y
    feet = feet_of(*HALVES, (0.014, straight((0.0, 0.0), 90.0, 0.2)))
    none = np.zeros(0)
    assert [len(at) for at in capillaries._drawn_to_branches(none, none, feet, REACH)] == [
        0,
        0,
    ]
    before = places.copy()
    for held in (places, feet):
        held.setflags(write=False)
    assert not np.array_equal(moved(places, feet), before) and np.array_equal(places, before)
    assert feet_of(HALVES[0]).shape == (0, 4)
