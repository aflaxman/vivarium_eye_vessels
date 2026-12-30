"""How much of its signal every small vessel gives, and the smooth numbers of the tissue
(``octa/uneven.py``).

The rule is stated a second time here, piece by piece and with whole numbers of Python: the
hash that gives a place of the tissue its number, the pairs of vessels that go on into each
other at a node, the walk along a line with its weights, and the cubic convolution between
the corners of a lattice. A crooked net of capillaries with a few venules, whose pieces stand
in no order, is drawn for it. Then what the numbers are to be is held by itself: each as
likely as every other, alike along a line as far as the rule says, the same in two fields of
an eye, in every order of the tables and for every vessel that they are not asked of.

No picture is made here: what a scene does with the shares is held with the scenes
(``tests/test_octa_scene.py``), the grey ground that goes by a smooth number with the
composition (``tests/test_octa_compose.py``) and both in a whole scan with the forms
(``tests/test_octa_forms.py``).
"""

import itertools
import math
from collections.abc import Iterator, Sequence
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd
import pytest

from vivarium_eye_vessels.octa import uneven
from vivarium_eye_vessels.octa.presets import Uneven
from vivarium_eye_vessels.octa.randomise import STREAMS
from vivarium_eye_vessels.octa.uneven import (
    LEAST_ANGLE_DEG,
    PIECES_OF_A_DIRECTION,
    along_lines,
    partners,
    shares,
    smooth_number,
)

ARTERY, VEIN, CAPILLARY = 1, 2, 3
NERVE_FIBRE, SUPERFICIAL, INTERMEDIATE, DEEP, BETWEEN = 0, 1, 2, 3, 4
NORMAL = NormalDist()
# Shares with every number another one, so that none can stand in the place of another.
SOME = Uneven(
    capillaries=(0.1, 2.3), venules=(0.3, 1.5), along_um=130.0, patches=(0.55, 300.0)
)
# A vessel of a drawing: its places (mm), its kind and its bed.
Drawn = tuple[Sequence[tuple[float, float]], int, int]


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# the networks of the tests
# ----------------------------------------------------------------------------
def network(drawn: Sequence[Drawn], order: int | None = None) -> tuple[Any, Any]:
    """The columns that the shares are read from, of vessels that are given by their places:
    each is a strand, and places that are alike to 0.01 um are one node. With an ``order``
    the pieces and the nodes stand in one that is drawn, every other piece names its ends the
    other way round and the strands have other names."""
    names: dict[tuple[int, int], int] = {}
    pieces: list[dict[str, int]] = []
    for strand, (places, kind, bed) in enumerate(drawn):
        of_it = [
            names.setdefault((round(1e5 * x), round(1e5 * y)), len(names)) for x, y in places
        ]
        for a, b in itertools.pairwise(of_it):
            pieces.append({"a": a, "b": b, "strand": strand, "kind": kind, "bed": bed})
    nodes = pd.DataFrame([(x / 1e5, y / 1e5) for x, y in names], columns=["x", "y"])
    segments = pd.DataFrame(pieces)
    if order is None:
        return nodes, segments
    numbers = np.random.default_rng(order)
    of_node = numbers.permutation(len(nodes))
    nodes = nodes.iloc[np.argsort(of_node)].reset_index(drop=True)
    turned = numbers.random(len(segments)) < 0.5
    a, b = (of_node[segments[name].to_numpy()] for name in ("a", "b"))
    segments["a"], segments["b"] = np.where(turned, b, a), np.where(turned, a, b)
    segments["strand"] = 3 * numbers.permutation(len(drawn))[segments["strand"].to_numpy()]
    return nodes, segments.iloc[numbers.permutation(len(segments))]


def course(
    begins: tuple[float, float], ends: tuple[float, float], bend: float, pieces: int
) -> list[tuple[float, float]]:
    """The places of a vessel from one point to another in so many pieces, bent sideways by
    a share of its length."""
    along = np.linspace(0.0, 1.0, pieces + 1)
    (x0, y0), (x1, y1) = begins, ends
    aside = bend * np.sin(np.pi * along)
    x = x0 + along * (x1 - x0) - aside * (y1 - y0)
    y = y0 + along * (y1 - y0) + aside * (x1 - x0)
    x[[0, -1]], y[[0, -1]] = (x0, x1), (y0, y1)
    return list(zip(x.tolist(), y.tolist()))


def crooked_net(cells: int = 6, seed: int = 3) -> list[Drawn]:
    """A net of small vessels about the origin: the corners of ``cells`` x ``cells`` squares
    of 0.07 mm, moved, joined to their neighbours and some also across, by bent vessels of
    one to nine pieces; two in three are capillaries of the deep bed, the others capillaries
    of the intermediate one, venules of the deep one or vessels that are not asked for."""
    numbers = np.random.default_rng(seed)
    kinds = [(CAPILLARY, DEEP)] * 6 + [(CAPILLARY, INTERMEDIATE), (VEIN, DEEP), (ARTERY, 1)]
    lattice = np.stack(np.meshgrid(np.arange(cells + 1), np.arange(cells + 1)), axis=-1)
    corners = 0.07 * (
        lattice - cells / 2 + 0.6 * (numbers.random((*lattice.shape[:2], 2)) - 0.5)
    )
    drawn: list[Drawn] = []
    for i, j in itertools.product(range(cells + 1), repeat=2):
        for down, right in ((0, 1), (1, 0), (1, 1)):
            if (
                i + down > cells
                or j + right > cells
                or (down and right and numbers.random() < 0.7)
            ):
                continue
            begins, ends = (
                tuple(corners[at].tolist()) for at in ((i, j), (i + down, j + right))
            )
            kind = kinds[numbers.integers(len(kinds))]
            bend, pieces = 0.3 * (numbers.random() - 0.5), int(numbers.integers(1, 10))
            drawn.append((course(begins, ends, bend, pieces), *kind))
    return drawn


def straight(
    long_mm: float, piece_mm: float = 0.01, bed: int = DEEP, y: float = 0.0
) -> Drawn:
    """One level capillary along x."""
    x = np.arange(round(long_mm / piece_mm) + 1) * piece_mm
    return [(float(at), y) for at in x], CAPILLARY, bed


# ----------------------------------------------------------------------------
# the rule a second time
# ----------------------------------------------------------------------------
def hash_by_hand(seed: int, stream: int, *names: int) -> float:
    """The number of a place of the tissue: the word of the seed and of the stream, into
    which every whole number that names the place is mixed by a step of splitmix64, and of
    the last word the upper 53 bits as the middle of their step between 0 and 1."""
    of_64 = 2**64
    sequence = np.random.SeedSequence([seed, stream])
    word = int(sequence.generate_state(1, np.uint64)[0])
    for name in names:
        word = ((word ^ (name % of_64)) + 0x9E3779B97F4A7C15) % of_64
        word = (word ^ (word >> 30)) * 0xBF58476D1CE4E5B9 % of_64
        word = (word ^ (word >> 27)) * 0x94D049BB133111EB % of_64
        word ^= word >> 31
    return ((word >> 11) + 0.5) / 2**53


def smooth_by_hand(seed: int, stream: int, x_um: float, y_um: float, step_um: float) -> float:
    """The cubic convolution of Keys, with -1/2, over the numbers of all corners that lie
    less than two steps away along both axes, held between 0 and 1."""

    def weight(away: float) -> float:
        away = abs(away)
        if away < 1:
            return 1.5 * away**3 - 2.5 * away**2 + 1
        return -0.5 * away**3 + 2.5 * away**2 - 4 * away + 2 if away < 2 else 0.0

    column, row = x_um / step_um, y_um / step_um
    total = 0.0
    for i in range(math.floor(column) - 2, math.floor(column) + 4):
        for j in range(math.floor(row) - 2, math.floor(row) + 4):
            total += weight(column - i) * weight(row - j) * hash_by_hand(seed, stream, i, j)
    return min(max(total, 0.0), 1.0)


End = tuple[int, int]


def partners_by_hand(nodes: pd.DataFrame, segments: pd.DataFrame) -> dict[End, End]:
    """With which end of which piece a line goes on at every end, where it does: ends are
    (row of the piece, 0 at its node ``a`` and 1 at ``b``)."""
    places = [complex(x, y) for x, y in zip(nodes["x"], nodes["y"])]
    rows = list(segments[["a", "b", "strand", "bed"]].itertuples(index=False))
    at: dict[int, list[End]] = {}
    for n, row in enumerate(rows):
        for side in (0, 1):
            at.setdefault(row[side], []).append((n, side))
    onto: dict[End, End] = {}
    for ends in at.values():
        for end in ends:
            others = [
                o for o in ends if o != end and rows[o[0]].strand == rows[end[0]].strand
            ]
            if len(others) == 1:
                onto[end] = others[0]
    within = dict(onto)

    def leaves(end: End) -> complex:
        """The place three pieces on along the strand, or its other end, from the node."""
        far = (end[0], 1 - end[1])
        for _ in range(2):
            if far in within:
                there = within[far]
                far = (there[0], 1 - there[1])
        return places[rows[far[0]][far[1]]] - places[rows[end[0]][end[1]]]

    pairs = []
    for ends in at.values():
        free = [end for end in ends if end not in within]
        for one, other in itertools.combinations(free, 2):
            if rows[one[0]].bed != rows[other[0]].bed:
                continue
            way, back = leaves(one), leaves(other)
            cosine = (way * back.conjugate()).real / abs(way) / abs(back)
            between = math.degrees(math.acos(min(max(cosine, -1.0), 1.0)))
            if between >= 110:
                pairs.append((-between, one, other))
    for _, one, other in sorted(pairs):
        if one not in onto and other not in onto:
            onto[one], onto[other] = other, one
    return onto


def asked_for(segments: pd.DataFrame) -> pd.DataFrame:
    """The small vessels that have a share: capillaries of the intermediate and of the deep
    bed and venules of the deep one."""
    capillary = (segments["kind"] == 3) & ((segments["bed"] == 2) | (segments["bed"] == 3))
    return segments[capillary | (segments["kind"] == 2) & (segments["bed"] == 3)]


def shares_by_hand(
    nodes: pd.DataFrame, segments: pd.DataFrame, seed: int, rule: Uneven
) -> pd.Series:
    """The share of every piece that has one, by the rule as the module states it."""
    small = asked_for(segments)
    onto = partners_by_hand(nodes, small)
    x, y = (1000.0 * nodes[name].to_numpy() for name in ("x", "y"))
    rows = list(small[["a", "b", "kind", "bed"]].itertuples(index=False))
    long = [max(math.hypot(x[r.a] - x[r.b], y[r.a] - y[r.b]), 1.0) for r in rows]
    middle = [((x[r.a] + x[r.b]) / 2, (y[r.a] + y[r.b]) / 2) for r in rows]
    own = [
        NORMAL.inv_cdf(
            hash_by_hand(seed, 7011, math.floor(at_x), math.floor(at_y), int(r.bed))
        )
        for (at_x, at_y), r in zip(middle, rows)
    ]
    found = []
    for n, row in enumerate(rows):
        total, square = own[n], 1.0
        for side in (0, 1):
            end, here, away = (n, side), n, 0.0
            while end in onto:
                there, entered = onto[end]
                away += (long[here] + long[there]) / 2
                if away >= rule.along_um or there == n:
                    break
                weight = (1 - (away / rule.along_um) ** 2) ** 2
                total, square = total + weight * own[there], square + weight**2
                end, here = (there, 1 - entered), there
        u = NORMAL.cdf(total / math.sqrt(square))
        least, power = rule.capillaries if row.kind == CAPILLARY else rule.venules
        lowest, lattice_um = rule.patches
        v = smooth_by_hand(seed, 7012, *middle[n], lattice_um)
        found.append((least + (1 - least) * u**power) * (lowest + (1 - lowest) * v))
    return pd.Series(found, index=small.index)


# ----------------------------------------------------------------------------
# the shares
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("seed", [0, 12, 2**70 + 9])
def test_the_share_of_every_piece_is_that_of_the_rule(seed: int) -> None:
    """A crooked net whose pieces, nodes and strands stand in no order: every piece of its
    capillaries and small venules has the share that the rule gives when it is worked out
    piece by piece, and every other vessel gives all of its signal."""
    nodes, segments = network(crooked_net(), order=5)
    found = pd.Series(shares(nodes, segments, seed, SOME), index=segments.index)
    small = asked_for(segments)
    by_hand = shares_by_hand(nodes, segments, seed, SOME)

    np.testing.assert_allclose(found[small.index], by_hand[small.index], rtol=1e-11)
    assert (found.drop(small.index) == 1.0).all() and len(small) < len(segments)
    # the net has all three kinds, and lines that run on through its junctions
    assert set(zip(small["kind"], small["bed"])) == {(3, 2), (3, 3), (2, 3)}
    strand = small["strand"].to_numpy()
    onto = partners_by_hand(nodes, small)
    through = [end for end, there in onto.items() if strand[end[0]] != strand[there[0]]]
    assert len(through) > 50 and found[small.index].std() > 0.1


def test_every_vessel_but_the_small_ones_of_the_two_deeper_beds_gives_all() -> None:
    """One vessel of every kind in every bed: the capillaries of the intermediate and of the
    deep bed and the venule of the deep bed have a share below 1, and nothing else has. A
    network without any of them, and one without a piece, are taken as well."""
    drawn = [
        (straight(0.1, y=0.02 * n)[0], kind, bed)
        for n, (kind, bed) in enumerate(itertools.product((1, 2, 3), range(5)))
    ]
    nodes, segments = network(drawn)
    given = shares(nodes, segments, 4, SOME)
    of_vessel = {
        (int(kind), int(bed)): given[rows]
        for (kind, bed), rows in segments.groupby(["kind", "bed"]).indices.items()
    }
    small = {(CAPILLARY, INTERMEDIATE), (CAPILLARY, DEEP), (VEIN, DEEP)}
    assert len(of_vessel) == 15
    for name, of_it in of_vessel.items():
        assert (of_it < 1.0).all() if name in small else (of_it == 1.0).all(), name

    others = segments[segments["bed"] == SUPERFICIAL]
    assert np.array_equal(shares(nodes, others, 4, SOME), np.ones(len(others)))
    assert shares(nodes, segments.iloc[:0], 4, SOME).shape == (0,)


def test_a_share_lies_between_the_least_one_and_all_and_most_are_faint() -> None:
    """Each number u is as likely as every other. So of capillaries without patches the
    share is s + (1 - s) u^p, with a tenth of them below its value for u = 0.1 and so on, and
    the mean s + (1 - s) / (1 + p). The numbers are read on 3,000 vessels that touch no
    other, and those of one vessel are alike: of each one piece is taken."""
    apart = 0.02 * np.stack(np.meshgrid(np.arange(60), np.arange(50)), axis=-1).reshape(-1, 2)
    drawn: list[Drawn] = [
        ([(x, y), (x + 0.005, y), (x + 0.01, y)], kind, DEEP)
        for kind, (x, y) in zip(itertools.cycle((CAPILLARY, VEIN)), apart.tolist())
    ]
    nodes, segments = network(drawn)
    plain = Uneven((0.2, 3.0), (0.4, 0.5), 130.0, (1.0, 300.0))
    given = shares(nodes, segments, 11, plain)[::2]
    kind = segments["kind"].to_numpy()[::2]
    for which, (least, power) in ((CAPILLARY, (0.2, 3.0)), (VEIN, (0.4, 0.5))):
        of_it = given[kind == which]
        assert len(of_it) == 1500 and least <= of_it.min() and of_it.max() <= 1.0
        u = ((of_it - least) / (1.0 - least)) ** (1.0 / power)
        tenths = np.histogram(u, bins=10, range=(0.0, 1.0))[0]
        # 150 expected in each, with a standard deviation of 11.6
        assert np.abs(tenths - 150).max() < 45, which
        expected = least + (1.0 - least) / (1.0 + power)
        assert of_it.mean() == pytest.approx(expected, abs=0.03), which
    # most capillaries are faint: half of them give less than a third
    assert np.median(given[kind == CAPILLARY]) < 0.33


def test_a_faint_vessel_may_be_as_good_as_nothing() -> None:
    """With a least share of 0 and a great power most shares are too small for a number, and
    nothing is raised for it: they are 0 or next to it."""
    nodes, segments = network(crooked_net())
    faint = Uneven((0.0, 100.0), (0.0, 100.0), 130.0, (0.0, 300.0))
    given = shares(nodes, segments, 2, faint)
    small = np.isin(segments.index, asked_for(segments).index)
    assert given.min() >= 0.0 and given[small].min() < 1e-60
    assert np.median(given[small]) < 1e-3 and (given[~small] == 1.0).all()


def test_the_patches_are_one_more_share_that_goes_with_the_place() -> None:
    """The share with patches is that without them times q + (1 - q) v, v being the smooth
    number of the stream ``patches`` at the middle of the piece: the same for capillaries of
    both beds and for venules."""
    nodes, segments = network(crooked_net())
    small = asked_for(segments).index
    alone, with_patches = (
        shares(nodes, segments, 6, Uneven((0.1, 2.3), (0.3, 1.5), 130.0, patches))[small]
        for patches in ((1.0, 90.0), (0.55, 90.0))
    )
    x, y = (nodes[name].to_numpy() for name in ("x", "y"))
    a, b = (segments.loc[small, name].to_numpy() for name in ("a", "b"))
    v = smooth_number(6, "patches", (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, 90.0)
    np.testing.assert_allclose(with_patches, alone * (0.55 + 0.45 * v), rtol=1e-12)
    assert v.min() < 0.2 and v.max() > 0.8


# ----------------------------------------------------------------------------
# the tissue and not the tables
# ----------------------------------------------------------------------------
def of_pieces(
    nodes: pd.DataFrame, segments: pd.DataFrame, given: np.ndarray
) -> dict[Any, float]:
    """The share of every piece by the places of its two ends, in either order."""
    places = [tuple(at) for at in nodes[["x", "y"]].to_numpy().round(8).tolist()]
    ends = zip(segments["a"], segments["b"], segments["bed"], given.tolist())
    return {(frozenset((places[a], places[b])), int(bed)): share for a, b, bed, share in ends}


def test_the_order_of_the_tables_and_the_names_in_them_do_not_matter() -> None:
    """The same vessels with their pieces, nodes and strands in another order and under other
    names, and with every other piece named from its other end: each has its share again."""
    drawn = crooked_net()
    first, second = (
        of_pieces(*tables, shares(*tables, 9, SOME))
        for tables in (network(drawn), network(drawn, order=8))
    )
    assert first.keys() == second.keys() and len(first) > 400
    for piece, share in first.items():
        assert second[piece] == pytest.approx(share, rel=1e-11)


def test_two_fields_of_an_eye_have_the_same_shares_where_they_overlap() -> None:
    """Of a net two parts are cut that overlap. A piece from which the whole reach along its
    line lies in both has one share in both and in the whole net; one beside a cut need
    not."""
    drawn = crooked_net(cells=10)
    nodes, segments = network(drawn)
    x = nodes["x"].to_numpy()
    middle = (x[segments["a"]] + x[segments["b"]]) / 2
    rule = Uneven((0.1, 2.3), (0.3, 1.5), 60.0, (0.55, 300.0))
    whole = pd.Series(shares(nodes, segments, 3, rule), index=segments.index)
    parts = []
    for within in (middle < 0.17, middle > -0.17):
        part = segments[within]
        parts.append(pd.Series(shares(nodes, part, 3, rule), index=part.index))
    left, right = parts
    # a reach of 60 um, and as much again as the direction of a vessel is read over
    inside = segments.index[np.abs(middle) < 0.17 - 0.075]
    assert len(inside) > 200
    np.testing.assert_allclose(left[inside], whole[inside], rtol=1e-11)
    np.testing.assert_allclose(right[inside], whole[inside], rtol=1e-11)
    assert np.abs(left - whole[left.index]).max() > 0.01


def test_the_number_of_a_piece_is_that_of_the_micrometre_in_which_it_lies() -> None:
    """The own number of a piece is named by the cell of 1 um of its middle and by its bed,
    so that a last digit of a place does not turn a bright vessel into a faint one: a vessel
    that lies 0.2 um aside has the shares that it had, one that lies 1 um aside others, and
    so has the same course in the other bed."""
    alone = Uneven((0.1, 2.3), (0.3, 1.5), 0.0, (1.0, 300.0))

    def of(x_um: float, bed: int = DEEP) -> np.ndarray:
        places = [(1e-3 * (x_um + 10.0 * n), 1e-3 * 4.5) for n in range(30)]
        return shares(*network([(places, CAPILLARY, bed)]), 5, alone)

    assert np.array_equal(of(0.3), of(0.5))
    for other in (of(1.3), of(0.3, INTERMEDIATE)):
        assert (of(0.3) != other).all()


def test_another_eye_has_other_shares_and_a_seed_is_a_whole_number() -> None:
    nodes, segments = network([straight(0.3)])
    one, other, again = (shares(nodes, segments, seed, SOME) for seed in (1, 2, 1))
    assert np.array_equal(one, again) and (one != other).all()
    for refused in (-1, 1.0, "1", None, True):
        with pytest.raises(ValueError, match="A seed is a whole number from 0 up"):
            shares(nodes, segments, refused, SOME)  # type: ignore[arg-type]


# ----------------------------------------------------------------------------
# which vessels are one line
# ----------------------------------------------------------------------------
def star(degrees: Sequence[float], pieces: int = 4, beds: Sequence[int] = ()) -> list[Drawn]:
    """Straight capillaries of pieces of 10 um that leave the origin at these angles."""
    drawn: list[Drawn] = []
    for n, angle in enumerate(degrees):
        way = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
        places = [(0.01 * step * way[0], 0.01 * step * way[1]) for step in range(pieces + 1)]
        drawn.append((places, CAPILLARY, beds[n] if beds else DEEP))
    return drawn


def joined(drawn: Sequence[Drawn]) -> set[frozenset[int]]:
    """Which vessels of a drawing are one line, two by two."""
    nodes, segments = network(drawn)
    a, b, strand, bed = (segments[name].to_numpy() for name in ("a", "b", "strand", "bed"))
    found = partners(nodes["x"].to_numpy(), nodes["y"].to_numpy(), a, b, strand, bed)
    on = np.flatnonzero(found >= 0)
    assert np.array_equal(found[found[on]], on)
    assert np.array_equal(
        np.stack([a, b], 1).ravel()[on], np.stack([a, b], 1).ravel()[found[on]]
    )
    return {
        frozenset((int(strand[end >> 1]), int(strand[found[end] >> 1])))
        for end in on
        if strand[end >> 1] != strand[found[end] >> 1]
    }


def test_two_vessels_are_one_line_from_110_degrees_between_them_on() -> None:
    assert LEAST_ANGLE_DEG == 110.0
    assert joined(star([0.0, 180.0])) == {frozenset((0, 1))}
    assert joined(star([20.0, 131.0])) == {frozenset((0, 1))}
    assert joined(star([20.0, 129.0])) == set()
    # the angle between two directions is that of the shorter way round
    assert joined(star([10.0, 250.0])) == {frozenset((0, 1))}
    assert joined(star([10.0, 260.5])) == set()


def test_at_a_junction_the_straightest_pair_goes_on_first_and_each_end_once() -> None:
    """Of three vessels at 125, 115 and 120 degrees from each other the two with the widest
    angle go on into each other and the third ends. Of four two pairs can go on, the
    straightest first, although each of the first pair would also fit another. A line that
    another one comes to from the side runs on, and that one ends."""
    assert joined(star([0.0, 125.0, 240.0])) == {frozenset((0, 1))}
    assert joined(star([0.0, 90.0, 180.0])) == {frozenset((0, 2))}
    assert joined(star([0.0, 60.0, 181.0, 236.0])) == {frozenset((0, 2)), frozenset((1, 3))}
    assert joined(star([0.0, 178.0, 170.0])) == {frozenset((0, 1))}
    # a straight pair first even if that leaves the two others without one
    assert joined(star([0.0, 180.0, 120.0, 235.0])) == {frozenset((0, 1)), frozenset((2, 3))}
    assert joined(star([0.0, 180.0, 120.0, 225.0])) == {frozenset((0, 1))}


def test_vessels_of_two_beds_are_no_line() -> None:
    across = star([0.0, 180.0, 90.0, 270.0], beds=[DEEP, INTERMEDIATE, INTERMEDIATE, DEEP])
    assert joined(across) == set()
    turned = star([0.0, 180.0, 90.0, 270.0], beds=[DEEP, DEEP, INTERMEDIATE, INTERMEDIATE])
    assert joined(turned) == {frozenset((0, 1)), frozenset((2, 3))}


def test_a_vessel_leaves_a_junction_towards_the_end_of_its_third_piece() -> None:
    """A capillary leaves the origin upwards, with one piece, and runs on to the left. By its
    first piece it would stand at 90 degrees from one that leaves to the right; its third
    piece ends at 150 degrees or so, and the two are a line. One of a single piece has no
    other direction than that of it."""
    assert PIECES_OF_A_DIRECTION == 3
    right = star([0.0])[0]
    hook = [(0.0, 0.0), (0.0, 0.01), (-0.01, 0.01), (-0.02, 0.01), (-0.03, -0.02)]
    assert joined([right, (hook, CAPILLARY, DEEP)]) == {frozenset((0, 1))}
    assert joined([right, (hook[:2], CAPILLARY, DEEP)]) == set()
    # what comes after the third piece is not asked: this one turns back there
    back = [(0.0, 0.0), (0.0, 0.01), (0.0, 0.02), (0.001, 0.03), (-0.2, 0.0)]
    assert joined([right, (back, CAPILLARY, DEEP)]) == set()


def test_within_a_vessel_the_line_goes_on_where_one_other_piece_shares_the_node() -> None:
    """The pieces of a strand go on into each other whatever the angle, and where three
    pieces of one strand meet none does by that rule: there they are ends that meet, and the
    straightest two go on."""
    zigzag = [(0.0, 0.0), (0.01, 0.0), (0.002, 0.003), (0.01, 0.006), (0.0, 0.006)]
    nodes, segments = network([(zigzag, CAPILLARY, DEEP)])
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b, strand, bed = (segments[name].to_numpy() for name in ("a", "b", "strand", "bed"))
    assert partners(x, y, a, b, strand, bed).tolist() == [-1, 2, 1, 4, 3, 6, 5, -1]
    nodes, segments = network(star([0.0, 180.0, 90.0], pieces=1))
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b, strand, bed = (segments[name].to_numpy() for name in ("a", "b", "strand", "bed"))
    of_one = np.zeros(3, dtype=np.int64)
    assert partners(x, y, a, b, of_one, bed).tolist() == [2, -1, 0, -1, -1, -1]


def test_where_more_vessels_meet_than_a_junction_has_all_lines_end() -> None:
    """Up to 32 vessels of a bed that end in one node are paired there. With more of them
    none goes on, so that no node takes memory with the square of its vessels."""
    many = uneven._MOST_ENDS
    assert many == 32
    assert len(joined(star(np.arange(many) * 360.0 / many))) == many / 2
    assert joined(star(np.arange(many + 1) * 360.0 / (many + 1))) == set()


# ----------------------------------------------------------------------------
# numbers that change slowly along a line
# ----------------------------------------------------------------------------
def in_a_row(pieces: int, around: bool = False) -> np.ndarray:
    """The partners of pieces that stand one behind the other, or in a ring."""
    found = np.arange(2 * pieces).reshape(-1, 2)
    found = np.stack([found[:, 0] - 1, found[:, 1] + 1], axis=1).ravel()
    found[0], found[-1] = (2 * pieces - 1, 0) if around else (-1, -1)
    return found


def test_a_number_along_a_line_is_a_standard_normal_one_and_fades_with_the_distance() -> None:
    """The number of every piece is a sum over the own numbers of the pieces of its line, so
    that what each takes of each other says all of them: here a row of 60 pieces of 10 um, of
    which one after the other has the number 1 and the rest 0. The squares of what a piece
    takes come to 1, at the ends of the row as in its middle: a standard normal number again.
    Two places of a line go together by 0.69 at half the reach, by 0.20 at the reach and not
    at all from twice the reach on, as the entry of the record ``Uneven`` says."""
    pieces, reach_um = 60, 100.0
    each = np.eye(pieces)
    onto = in_a_row(pieces)
    all_rows = np.where(onto < 0, -1, onto + 2 * pieces * np.arange(pieces)[:, None]).ravel()
    long_um = np.full(pieces**2, 10.0)
    takes = along_lines(each.ravel(), long_um, all_rows, reach_um).reshape(pieces, pieces).T
    together = takes @ takes.T
    np.testing.assert_allclose(np.diag(together), 1.0, rtol=1e-12)
    # the numbers of the documentation, in the middle of the row
    assert together[30, 35] == pytest.approx(0.69, abs=0.005)
    assert together[30, 40] == pytest.approx(0.20, abs=0.005)
    assert together[30, 50] == 0.0 and together[30, 10] == 0.0
    assert (np.diff(together[30, 30:50]) < 0).all()


def test_the_weights_along_a_line_are_those_of_the_rule() -> None:
    """One piece of a row of 21 has the number 1 and all others 0: what every piece takes of
    it is (1 - (d / r)^2)^2 over the root of the sum of the squares of all its weights, with d
    the way from middle to middle, for pieces of unlike length. A piece shorter than 1 um
    counts as one of 1 um."""
    long_um = np.array([4.0, 9.0, 0.2] * 7)
    counted = np.maximum(long_um, 1.0)
    middle = np.cumsum(counted) - counted / 2
    own = np.zeros(21)
    own[9] = 1.0
    found = along_lines(own, long_um, in_a_row(21), 25.0)
    away = np.abs(middle[:, None] - middle[None])
    weights = np.where(away < 25.0, (1.0 - (away / 25.0) ** 2) ** 2, 0.0)
    np.testing.assert_allclose(
        found, weights[:, 9] / np.sqrt((weights**2).sum(axis=1)), atol=1e-14
    )
    assert (found[:4] == 0.0).all() and found[9] < 1.0


def test_a_reach_of_nothing_leaves_every_piece_its_own_number() -> None:
    own = np.random.default_rng(4).standard_normal(12)
    long_um = np.full(12, 10.0)
    assert np.array_equal(along_lines(own, long_um, in_a_row(12), 0.0), own)
    # nor does a line that has no other piece within its reach change it
    assert np.array_equal(along_lines(own, long_um, in_a_row(12), 9.9), own)
    assert np.array_equal(along_lines(own, long_um, np.full(24, -1), 500.0), own)


def test_a_closed_line_is_not_gone_round_twice() -> None:
    """A ring of eight pieces of 10 um under a reach of 1 mm: the walk to either side ends
    where it comes back to the piece that it left, after seven pieces."""
    own = np.random.default_rng(6).standard_normal(8)
    found = along_lines(own, np.full(8, 10.0), in_a_row(8, around=True), 1000.0)
    by_hand = []
    for n in range(8):
        total, square = own[n], 1.0
        for step in (-1, 1):
            for k in range(1, 8):
                weight = (1.0 - (k / 100.0) ** 2) ** 2
                total, square = total + weight * own[(n + step * k) % 8], square + weight**2
        by_hand.append(total / math.sqrt(square))
    np.testing.assert_allclose(found, by_hand, rtol=1e-12)


# ----------------------------------------------------------------------------
# numbers that change smoothly with the place
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("stream", ["patches", "veil"])
def test_a_smooth_number_is_the_cubic_convolution_between_hashed_corners(stream: str) -> None:
    """At 200 places on both sides of the origin the number is that of the corners about the
    place, each with the hash of its two whole numbers, under the kernel of Keys. On a corner
    it is the number of the corner."""
    numbers = np.random.default_rng(2)
    x_mm, y_mm = 3.0 * numbers.random((2, 20, 10)) - 1.5
    found = smooth_number(12, stream, x_mm, y_mm, 350.0)
    by_hand = [
        smooth_by_hand(12, STREAMS[stream], 1000 * x, 1000 * y, 350.0)
        for x, y in zip(x_mm.ravel(), y_mm.ravel())
    ]
    assert found.shape == (20, 10)
    np.testing.assert_allclose(found.ravel(), by_hand, atol=1e-12)
    i, j = np.arange(-3, 4), np.arange(4, -3, -1)
    on_corners = smooth_number(12, stream, 0.25 * i, 0.25 * j, 250.0)
    of_them = [hash_by_hand(12, STREAMS[stream], int(a), int(b)) for a, b in zip(i, j)]
    np.testing.assert_allclose(on_corners, of_them, atol=1e-12)


def test_a_smooth_number_lies_between_0_and_1_and_is_smooth() -> None:
    """Over 10 x 10 mm with corners 0.3 mm apart: no number lies beyond 0 or 1, the numbers
    spread about a half as the mean of the rule over the numbers of the corners does, and a
    step of 10 um changes one by no more than the steepest slope between four corners."""
    along = np.arange(-5.0, 5.0, 0.01)
    x_mm, y_mm = np.meshgrid(along, along)
    found = smooth_number(3, "veil", x_mm, y_mm, 300.0)
    assert found.min() == 0.0 and found.max() == 1.0
    assert found.mean() == pytest.approx(0.5, abs=0.02)
    assert found.std() == pytest.approx(0.232, abs=0.01)
    assert np.abs(np.diff(found, axis=1)).max() < 0.1
    assert np.abs(np.diff(found, axis=0)).max() < 0.1


def test_the_streams_of_the_tissue_have_numbers_of_their_own() -> None:
    """The lines, the patches and the grey ground of an eye are drawn apart: no two of them
    go together, and nor do two eyes."""
    along = np.arange(0.0, 9.0, 0.03)
    x_mm, y_mm = np.meshgrid(along, along)
    maps = [
        smooth_number(seed, stream, x_mm, y_mm, 100.0).ravel()
        for seed, stream in ((3, "veil"), (3, "patches"), (3, "lines"), (4, "veil"))
    ]
    alike = np.corrcoef(maps)
    assert np.abs(alike[np.triu_indices(4, 1)]).max() < 0.05
