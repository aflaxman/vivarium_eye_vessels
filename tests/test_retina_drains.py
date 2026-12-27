"""What drains through every piece of a bed (``retina.drains``), on small nets that are made up
for it: the way out of every node, the length of bed that comes through a piece, and by how
much the piece is wider for that.

The rule is stated a second time here, on nets whose answer can be said by hand and by a
search without a library (:func:`shares_by_hand`), which walks from every node to its foot.
"""

import heapq
import math

import numpy as np
import pytest

from vivarium_eye_vessels.retina import drains

# relative: whole nanometres are added
CLOSE = 1e-5


@pytest.fixture(autouse=True)
def numpy_raises():
    """Numpy raises for the whole process where Vivarium was imported: so it does here."""
    with np.errstate(all="raise"):
        yield


def net(*pieces: tuple[int, int, float]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The two nodes and the length of every piece."""
    a, b, length = zip(*pieces)
    return np.array(a), np.array(b), np.array(length, dtype=float)


def even(pieces: np.ndarray) -> np.ndarray:
    """Every piece one capillary lumen wide."""
    return np.ones(len(pieces))


def shares_by_hand(a, b, length, lumen, feet) -> np.ndarray:
    """The rule a second time: from every node that a foot can be reached from a walker goes
    the way that costs the least and counts, on every piece, what it brings with it."""
    beside: dict[int, list[tuple[int, int]]] = {}
    for piece, (one, other) in enumerate(zip(a.tolist(), b.tolist())):
        beside.setdefault(one, []).append((other, piece))
        beside.setdefault(other, []).append((one, piece))
    far = {foot: 0.0 for foot in set(feet)}
    onward: dict[int, tuple[int, int]] = {}
    heap = [(0.0, foot) for foot in sorted(far)]
    done = set()
    while heap:
        cost, node = heapq.heappop(heap)
        if node in done:
            continue
        done.add(node)
        for other, piece in beside.get(node, []):
            there = cost + length[piece] / lumen[piece]
            if there < far.get(other, math.inf):
                far[other], onward[other] = there, (node, piece)
                heapq.heappush(heap, (there, other))
    on_a_way = {piece for _, piece in onward.values()}
    share = np.zeros(len(a))
    for piece in range(len(a)):
        if a[piece] not in done or b[piece] not in done:
            share[piece] = np.nan
            continue
        if piece in on_a_way:
            share[piece] += length[piece]
            begins = [
                (a[piece] if onward.get(a[piece], (0, -1))[1] == piece else b[piece], 1)
            ]
            begins = [(onward[begins[0][0]][0], length[piece])]
        else:
            share[piece] += length[piece] / 2.0
            begins = [(a[piece], length[piece] / 2.0), (b[piece], length[piece] / 2.0)]
        for node, brought in begins:
            while node in onward:
                node, through = onward[node]
                share[through] += brought
    return share


def test_what_comes_along_a_chain_adds_up_towards_the_foot():
    a, b, length = net((0, 1, 0.1), (1, 2, 0.2), (2, 3, 0.4))
    share = drains.shares(a, b, length, even(a), np.array([0]))
    assert share == pytest.approx([0.7, 0.6, 0.4], rel=CLOSE)


def test_two_branches_join_in_a_stem():
    a, b, length = net((0, 1, 0.05), (1, 2, 0.1), (1, 3, 0.3))
    share = drains.shares(a, b, length, even(a), np.array([0]))
    assert share == pytest.approx([0.45, 0.1, 0.3], rel=CLOSE)


def test_a_piece_between_two_branches_drains_to_both_sides():
    """The piece from 2 to 3 is on no way: a half of it goes through each branch."""
    a, b, length = net((0, 1, 0.1), (1, 2, 0.1), (1, 3, 0.1), (2, 3, 0.18))
    share = drains.shares(a, b, length, even(a), np.array([0]))
    assert share == pytest.approx([0.48, 0.19, 0.19, 0.09], rel=CLOSE)


def test_a_wide_way_is_taken_before_a_narrow_one():
    """From node 3 two ways of one length lead to the foot: the blood takes the wide one."""
    a, b, length = net((0, 1, 0.1), (1, 3, 0.1), (0, 2, 0.1), (2, 3, 0.1), (3, 4, 0.5))
    for wide in ((0, 1), (2, 3)):
        lumen = even(a)
        lumen[list(wide)] = 1.5
        share = drains.shares(a, b, length, lumen, np.array([0]))
        narrow = tuple(sorted({0, 1, 2, 3} - set(wide)))
        assert share[list(wide)].min() > 0.55
        assert share[list(narrow)].max() < 0.2


def test_a_lumen_counts_between_two_bounds():
    """From node 3 a way of 0.2 mm through capillaries and one through pieces of another lumen
    lead to the foot. A piece counts as no wider than three capillary lumens and as no narrower
    than 0.3 of one, however wide or narrow it is: so the long way is taken up to the length at
    which it costs as much as the other, and not beyond."""
    for lumen, counts in ((5.0, 3.0), (3.0, 3.0), (0.1, 0.3), (0.3, 0.3)):
        for times, is_taken in ((0.9, True), (1.1, False)):
            along = 0.1 * counts * times
            a, b, length = net(
                (0, 1, 0.1), (1, 3, 0.1), (0, 2, along), (2, 3, along), (3, 4, 2)
            )
            share = drains.shares(
                a, b, length, np.array([1, 1, lumen, lumen, 1]), np.array([0])
            )
            assert (share[3] > 2.0) == is_taken == (share[1] < 2.0), (lumen, times)


def test_every_node_drains_to_the_nearest_foot():
    a, b, length = net((0, 1, 0.1), (1, 2, 0.1), (2, 3, 0.1), (3, 4, 0.1), (4, 5, 0.1))
    share = drains.shares(a, b, length, even(a), np.array([0, 5]))
    assert share == pytest.approx([0.25, 0.15, 0.05, 0.15, 0.25], rel=CLOSE)


def test_the_whole_bed_drains_through_what_ends_at_a_foot():
    rng = np.random.default_rng(3)
    a, b, length, lumen = random_net(rng, nodes=120, pieces=260)
    feet = np.array([4, 17, 80])
    share = drains.shares(a, b, length, lumen, feet)
    reached = np.isfinite(share)
    ends = np.isin(a, feet) != np.isin(b, feet)
    # what lies between two pieces of a way goes on; only half of a piece on no way ends there
    hand = shares_by_hand(a, b, length, lumen, feet.tolist())
    into = np.nansum(hand[ends])
    assert np.nansum(share[ends]) == pytest.approx(into, rel=CLOSE)
    assert into == pytest.approx(length[reached].sum(), rel=0.02)


def random_net(rng: np.random.Generator, nodes: int, pieces: int):
    """A net without two pieces between the same nodes and without a loop of one piece."""
    a, b = rng.integers(0, nodes, (2, 3 * pieces))
    a, b = np.minimum(a, b), np.maximum(a, b)
    keep = np.unique(a[a != b] * nodes + b[a != b])
    keep = rng.permutation(keep)[:pieces]
    return (
        keep // nodes,
        keep % nodes,
        rng.uniform(0.01, 0.1, pieces),
        rng.uniform(0.5, 2.0, pieces),
    )


@pytest.mark.parametrize("seed", range(6))
def test_the_shares_are_those_of_walkers(seed):
    rng = np.random.default_rng(seed)
    a, b, length, lumen = random_net(rng, nodes=60, pieces=75 + 20 * (seed % 3))
    feet = rng.choice(60, 1 + seed % 4, replace=False)
    share = drains.shares(a, b, length, lumen, feet)
    hand = shares_by_hand(a, b, length, lumen, feet.tolist())
    assert np.array_equal(np.isfinite(share), np.isfinite(hand))
    assert np.nan_to_num(share) == pytest.approx(np.nan_to_num(hand), rel=1e-4, abs=1e-5)


def test_of_two_pieces_between_the_same_nodes_the_cheaper_is_the_way():
    a, b, length = net((0, 1, 0.10), (1, 0, 0.12), (1, 2, 0.30))
    share = drains.shares(a, b, length, even(a), np.array([0]))
    assert share == pytest.approx([0.10 + 0.30 + 0.06, 0.06, 0.30], rel=CLOSE)


def test_the_order_of_the_pieces_changes_no_bit():
    rng = np.random.default_rng(8)
    a, b, length, lumen = random_net(rng, nodes=200, pieces=420)
    feet = np.array([3, 90, 150])
    share = drains.shares(a, b, length, lumen, feet)
    for _ in range(3):
        order = rng.permutation(len(a))
        turned = rng.random(len(a)) < 0.5
        one, other = np.where(turned, b, a)[order], np.where(turned, a, b)[order]
        again = drains.shares(one, other, length[order], lumen[order], feet[::-1])
        assert np.array_equal(again, share[order], equal_nan=True)


def test_what_drains_to_another_foot_is_not_read():
    """More bed that drains elsewhere changes no factor: so a piece is as wide in every box
    that holds what drains through it."""
    a, b, length = net((0, 1, 0.1), (1, 2, 0.2), (2, 3, 0.2))
    more_a, more_b, more = net((3, 4, 0.3), (4, 5, 0.1), (5, 6, 0.4))
    alone = drains.shares(a, b, length, even(a), np.array([0]))
    a, b, length = np.r_[a, more_a], np.r_[b, more_b], np.r_[length, more]
    share = drains.shares(a, b, length, even(a), np.array([0, 4]))
    # node 3 lies 0.3 mm from the foot 4 and 0.5 mm from the foot 0: the last piece turns
    assert share[:2] == pytest.approx(alone[:2] - 0.1, rel=CLOSE)
    farther = np.r_[length[:3], 0.9, length[4:]]
    share = drains.shares(a, b, farther, even(a), np.array([0, 4]))
    assert share[:3] == pytest.approx(alone + 0.45, rel=CLOSE)


def test_a_piece_from_which_no_foot_is_reached_keeps_its_lumen():
    a, b, length = net((0, 1, 0.2), (5, 6, 0.4), (6, 7, 0.4))
    share = drains.shares(a, b, length, even(a), np.array([0]))
    assert np.isnan(share).tolist() == [False, True, True]
    factor = drains.wider(a, b, length, even(a), np.array([0]), drains.Rule())
    assert factor[1:].tolist() == [1.0, 1.0] and factor[0] > 1.0


@pytest.mark.parametrize("feet", [np.zeros(0, dtype=np.int64)])
def test_without_a_foot_every_piece_keeps_its_lumen(feet):
    a, b, length = net((0, 1, 0.2), (1, 2, 0.4))
    assert drains.wider(a, b, length, even(a), feet, drains.Rule()).tolist() == [1.0, 1.0]


def test_a_net_without_a_piece_has_no_factor():
    none = np.zeros(0, dtype=np.int64)
    assert (
        len(drains.wider(none, none, np.zeros(0), np.zeros(0), np.array([0]), drains.Rule()))
        == 0
    )


def test_a_power_of_0_leaves_every_lumen():
    a, b, length = net((0, 1, 0.2), (1, 2, 0.4))
    factor = drains.wider(a, b, length, even(a), np.array([0]), drains.Rule(power=0.0))
    assert factor.tolist() == [1.0, 1.0]


def test_the_factor_is_a_power_of_the_share_held_between_two_numbers():
    a, b, length = net((0, 1, 0.01), (1, 2, 0.05), (2, 3, 0.1), (3, 4, 0.8), (1, 5, 2e-3))
    rule = drains.Rule(power=0.25, unit=0.1, held=(0.6, 1.5))
    share = drains.shares(a, b, length, even(a), np.array([0]))
    factor = drains.wider(a, b, length, even(a), np.array([0]), rule)
    expected = [min(max((s / 0.1) ** 0.25, 0.6), 1.5) for s in share.tolist()]
    assert factor == pytest.approx(expected, rel=1e-12)
    assert factor.max() == 1.5 and factor.min() == 0.6


@pytest.mark.parametrize(
    "name, value",
    [
        ("power", -0.1),
        ("power", 1.2),
        ("power", math.nan),
        ("power", "0.2"),
        ("unit", 0.0),
        ("unit", math.inf),
        ("held", (0.0, 1.5)),
        ("held", (1.5, 0.5)),
        ("held", 1.5),
    ],
)
def test_a_number_with_which_no_lumen_can_be_given_is_refused_by_its_name(name, value):
    with pytest.raises(ValueError, match=f"Number '{name}' of the rule of the drainage"):
        drains.Rule(**{name: value})
