"""A capillary bed in lines (``retina/lines.py``), on vessels that are planted here.

The module is told the vessels on which the lines stand, as nodes with a place, a radius, a
depth, a kind and a direction, and by functions of the place how much is asked for, how deep
the bed lies and where it stands; it returns a ``beds.Bed``. The tests hand it straight
vessels whose surroundings are easy to count.

*Strict lines.* With numbers that switch off what is uneven (``STRICT``) the lines between an
artery and a vein are nearly those of a ruler: their directions and their distances are
counted against what is asked, beside an inner edge as well.

*Lines as they are found.* With numbers under which nothing is done to a line once it is found
(``AS_FOUND``) its nodes are cells of a lattice at absolute coordinates. On these is held
where a line may stand and where it is cut, and every later step (leaving out short lines and
some of the others, easing, thinning, joining ends) is counted as what it does to them.

*Lines that are ways* (``WAYS``) run to the feet of the veins of a bed, which are planted here as
small crowns of straight branches. They are counted against the ways themselves, and against
the lines of the same bed that is told of no way.

*The planted tissue* (``PLANTED``) has all that a bed can meet: arteries and veins, twigs too
thin to say a direction at whose tips branches end, an inner edge with a chain of a ring
about it that is laid between places, tissue under which no bed lies. On its bed the names,
the strands, the lumens, the depths and the way of the blood are counted again, piece by
piece.

The numbers of the pattern stand here a second time (``THE_NUMBERS_OF_THE_TESTS``) and are not
read from the module: a default that is set anew moves no test of this file.

The pattern takes Fourier transforms, exponentials and logarithms, whose last digits differ
between numerical libraries. The bed of the planted tissue is held by its digest where they
are computed as where that was taken (``how_numbers_are_computed_here``), and by its counts
within tolerances everywhere else.
"""

import ast
import dataclasses
import hashlib
import itertools
import math
import random
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Iterator

import numpy as np
import pandas as pd
import pytest
from scipy import fft, ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

import vivarium_eye_vessels
from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import beds, downhill, interchange, lines, tissue
from vivarium_eye_vessels.retina.tissue import Box

ARTERY, VEIN = retina.ARTERY, retina.VEIN
NEITHER = 0
RING_ROLE = interchange.RING_ROLE
Point = tuple[float, float]
Field = Callable[[np.ndarray, np.ndarray], np.ndarray]

# The eyes of the tests, the key of the first and that of its superficial bed, and the lumen
# of the capillaries, mm.
SEEDS = (2026, 11, 12)
KEY = tissue.seed_key(SEEDS[0])
BED_KEY = tissue.hash_u64(KEY, tissue.STREAMS["bed"], 1)
LUMEN = 0.0055
# Two tiles of the lattice of the lines, x0, x1, y0, y1 in mm.
BOX: Box = (0.0, 1.6, 0.0, 0.8)
CELL = 0.005

# The numbers of the pattern with which the beds of this file are laid, all of them: a number
# that is renamed, or goes, is one here as well. They lie near those of a field, but for
# ``edge_calm``, ``lumen_along`` and ``lumen_tie``: here the directions stray at the inner
# edge as they do elsewhere, every strand has a lumen of its own and a tie that of any other,
# and so the bed that is held below is, to the bit, the one that it was before these rules.
THE_NUMBERS_OF_THE_TESTS: dict[str, Any] = dict(
    cell=0.005,
    amount=1.19,
    between=(0.024, 0.130),
    uneven=0.233,
    uneven_lengths=(0.35, 0.80),
    edge_between=0.0734,
    edge_between_mm=0.165,
    edge_sides=1.0,
    distance_sd=0.22,
    level=0.423,
    direction_sd_deg=16.5,
    directions=16,
    steer=7.51,
    steer_uneven=1.18,
    steer_lengths=(0.50, 1.20),
    steer_wall=2.0,
    steer_wall_mm=0.06,
    steer_edge=5.36,
    sight=0.475,
    way_lumen=2.26,
    lean=0.925,
    lean_mm=0.111,
    smooth=0.114,
    wander_deg=9.14,
    wander_lengths=(0.50, 1.10),
    wiggle_deg=6.87,
    wiggle_lengths=(0.10, 0.22),
    edge_mm=0.105,
    edge_level=0.396,
    edge_contrast=0.7,
    edge_lengths=(0.35, 0.80),
    around=0.554,
    around_mm=0.639,
    edge_calm=0.0,
    edge_calm_mm=0.35,
    beyond_artery=0.0215,
    beyond_vein=0.0143,
    beyond_uneven=0.588,
    beyond_lengths=(0.40, 0.90),
    beyond_lumens=1.0,
    left_out=0.0224,
    left_out_most=0.12,
    shortest=0.03,
    join_mm=0.0542,
    join_share=0.7,
    dive_every=0.35,
    rung_mm=0.12,
    rung_aside=2.5,
    tip_mm=0.09,
    tip_aside=2.0,
    gap=0.0,
    gap_most=0.0,
    gap_outside=0.0,
    gap_edge=0.0,
    gap_bow=0.004,
    gap_lumen=0.6,
    gap_lumen_sd=0.25,
    ease_rounds=30,
    ease=0.2,
    piece=0.0125,
    lumen=1.08,
    foot=0.0816,
    foot_mm=0.055,
    edge_lumen=0.18,
    edge_lumen_mm=0.20,
    lumen_sd=0.0435,
    lumen_held=(0.75, 1.35),
    lumen_along=0.0,
    lumen_tie=1.0,
    sink=0.05,
    waviness=0.435,
)
# What is uneven, or slants, is switched off, and the lines keep closely to their directions
# and distances.
STRICT: dict[str, Any] = dict(
    lean=0.0,
    wander_deg=0.0,
    wiggle_deg=0.0,
    steer=40.0,
    steer_edge=40.0,
    steer_uneven=0.0,
    steer_wall=0.0,
    directions=32,
    direction_sd_deg=10.0,
    uneven=0.0,
    distance_sd=0.15,
    beyond_uneven=0.0,
    left_out=0.0,
)
# Nothing is done to a line that is found: none is left out or too short but a cell by
# itself, no node is drawn aside or taken out, no end goes on and nothing is tied.
AS_FOUND: dict[str, Any] = dict(
    left_out=0.0, shortest=1e-6, ease_rounds=0, piece=1e-9, join_mm=0.0, rung_mm=0.0
)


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


def numbers(**changed: Any) -> lines.Rule:
    """The numbers of the tests as a rule, with those of ``changed`` in their place."""
    return lines.Rule(**{**THE_NUMBERS_OF_THE_TESTS, **changed})


@dataclasses.dataclass(frozen=True)
class Vessel:
    """A straight vessel from its root to its tip, its nodes 10 um apart: its kind, its
    radius and the depth of its axis, mm, whether a branch ends at its tip, and how far
    beyond its wall it keeps the bed free of lines, mm."""

    kind: int
    radius: float
    root: Point
    tip: Point
    depth: float = 0.02
    ends: bool = False
    free: float = 0.0


def banks_of(*vessels: Vessel) -> lines.Banks:
    """The nodes of straight vessels as the banks of a bed, vessel after vessel, each from
    its root on: the parent of a node is the one before it."""
    rows = [np.zeros((0, 10))]
    for vessel in vessels:
        way = np.subtract(vessel.tip, vessel.root)
        long = float(np.hypot(*way))
        share = np.linspace(0.0, 1.0, int(round(long / 0.010)) + 1)
        at = np.array(vessel.root) + share[:, None] * way
        same = [vessel.radius, vessel.depth, vessel.kind, *(way / long), vessel.free]
        ends = vessel.ends * (share == 1.0)
        parent = sum(map(len, rows)) + np.arange(len(at)) - 1.0
        parent[0] = -1.0
        rows.append(np.column_stack([at, np.tile(same, (len(at), 1)), ends, parent]))
    x, y, radius, depth, kind, along_x, along_y, free, ends, parent = np.concatenate(rows).T
    return lines.Banks(
        *(x, y, radius, depth, kind.astype(np.int64), along_x, along_y),
        tip=ends > 0.0,
        parent=parent.astype(np.int64),
        free=free,
    )


def places_of(banks: lines.Banks, **given: Any) -> beds.Places:
    """The banks as the places of the bed: an artery feeds it, a vein drains it. Each is a
    node of its field already."""
    what = np.where(banks.vtype == ARTERY, 2, np.where(banks.vtype == VEIN, 1, 0))
    count = len(banks.x)
    held = dict(port=np.zeros(count, dtype=bool), node=np.arange(count))
    return beds.Places(np.column_stack([banks.x, banks.y]), what, **{**held, **given})


def links_between(a: np.ndarray, b: np.ndarray, radius: float, role: int) -> pd.DataFrame:
    """Capillaries of one role that were laid between places before the bed, from ``a`` to
    ``b``, as the links of its places."""
    same = dict(radius=radius, kind=3, role=role, pathway=-1)
    return pd.DataFrame(dict(a=a, b=b)).assign(**same)


NO_LINKS = links_between(np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64), 0.0, 0)


def even(value: float) -> Field:
    """The same number at every place."""
    return lambda x, y: np.full(np.shape(x), value)


def everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.ones(np.shape(x), dtype=bool)


def nowhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.zeros(np.shape(x), dtype=bool)


def laid(
    banks: lines.Banks, /, rule: lines.Rule, asked: float = 30.0, **given: Any
) -> beds.Bed:
    """A bed in lines on banks, 30 um deep, where ``asked`` mm per mm^2 are asked for and a
    line may stand anywhere, unless something else is given."""
    told = dict(
        key=KEY,
        bed=1,
        box=BOX,
        length=even(asked),
        depth=even(0.030),
        stands=everywhere,
        banks=banks,
        places=places_of(banks),
        lumen=LUMEN,
        rule=rule,
    )
    return lines.lay(**{**told, **given})


# An artery and a vein beside each other, 0.4 mm apart from axis to axis, their tips at the
# right.
LOW_ARTERY = Vessel(ARTERY, 0.012, (-0.3, 0.2), (1.9, 0.2))
HIGH_VEIN = Vessel(VEIN, 0.014, (-0.3, 0.6), (1.9, 0.6))


@dataclasses.dataclass(frozen=True)
class Lines:
    """The pieces of a bed that lie between two nodes of its lines, not those to an axis:
    their two nodes, the middle of each and its way from the one to the other."""

    a: np.ndarray
    b: np.ndarray
    x: np.ndarray
    y: np.ndarray
    way_x: np.ndarray
    way_y: np.ndarray

    @property
    def long(self) -> np.ndarray:
        """The length of every piece, mm."""
        return np.hypot(self.way_x, self.way_y)


def lines_of(bed: beds.Bed) -> Lines:
    """The pieces between the nodes of the lines of a bed."""
    of_a_line = ~bed.of_place[bed.a] & ~bed.of_place[bed.b]
    a, b = bed.a[of_a_line], bed.b[of_a_line]
    return Lines(
        a,
        b,
        0.5 * (bed.x[a] + bed.x[b]),
        0.5 * (bed.y[a] + bed.y[b]),
        bed.x[b] - bed.x[a],
        bed.y[b] - bed.y[a],
    )


def feet_of(bed: beds.Bed) -> tuple[np.ndarray, np.ndarray]:
    """The nodes of the lines from which a piece runs to the axis of a vessel, and the bank
    at the other end of each."""
    is_foot = bed.of_place[bed.a] != bed.of_place[bed.b]
    a, b = bed.a[is_foot], bed.b[is_foot]
    bank_of_node = np.full(len(bed.x), -1)
    used = np.flatnonzero(bed.place_node >= 0)
    bank_of_node[bed.place_node[used]] = used
    on_the_axis = np.where(bed.of_place[a], a, b)
    return np.where(bed.of_place[a], b, a), bank_of_node[on_the_axis]


def direction(found: Lines, some: np.ndarray) -> tuple[float, float]:
    """The mean direction of some pieces, weighted by their lengths, as an angle in degrees
    from -90 to 90 that does not hang on their sense, and how much they agree in it: 1 where
    all point the same way, 0 where they point anywhere."""
    long, angle = found.long[some], np.arctan2(found.way_y[some], found.way_x[some])
    mean = complex((long * np.exp(2j * angle)).sum() / long.sum())
    return math.degrees(math.atan2(mean.imag, mean.real)) / 2.0, abs(mean)


##############################################
# The directions of the lines                #
##############################################


def test_the_numbers_of_the_tests_are_all_numbers_of_the_pattern() -> None:
    """The record has the 71 numbers that are stated here, in their order: two of them whole
    numbers, eight of them pairs. The defaults of a rule are of the same kinds."""
    names = [entry.name for entry in dataclasses.fields(lines.Rule)]
    assert names == list(THE_NUMBERS_OF_THE_TESTS) and len(names) == 71
    assert dataclasses.asdict(numbers()) == THE_NUMBERS_OF_THE_TESTS
    kinds = {name: type(value) for name, value in THE_NUMBERS_OF_THE_TESTS.items()}
    assert [name for name, kind in kinds.items() if kind is int] == [
        "directions",
        "ease_rounds",
    ]
    assert sum(kind is tuple for kind in kinds.values()) == 8
    for name, value in dataclasses.asdict(lines.Rule()).items():
        assert type(value) is kinds[name], name


@pytest.mark.parametrize("turn", (0.0, 25.0, -70.0))
def test_between_an_artery_and_a_vein_the_lines_run_square_to_them(turn: float) -> None:
    """Strict lines between two vessels that run beside each other lie square to them,
    whatever direction the two have on the lattice: in the mean within 4 degrees, and all of
    them nearly so."""
    cosine, sine = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def turned(along: float, across: float) -> Point:
        # about the middle of the box
        return (0.8 + along * cosine - across * sine, 0.4 + along * sine + across * cosine)

    pair = banks_of(
        Vessel(ARTERY, 0.012, turned(-1.4, -0.18), turned(1.4, -0.18)),
        Vessel(VEIN, 0.014, turned(-1.4, 0.18), turned(1.4, 0.18)),
    )
    found = lines_of(laid(pair, numbers(**STRICT)))
    along = (found.x - 0.8) * cosine + (found.y - 0.4) * sine
    across = (found.y - 0.4) * cosine - (found.x - 0.8) * sine
    between = (np.abs(across) < 0.13) & (np.abs(along) < 0.4)
    angle, agree = direction(found, between)
    off = (angle - turn - 90.0 + 90.0) % 180.0 - 90.0
    assert abs(off) < 4.0 and agree > 0.8


@pytest.mark.parametrize("tip", (1, -1))
def test_beside_a_vessel_a_line_leans_towards_its_tip(tip: int) -> None:
    """With ``lean`` 1 a line leaves a wall as much along the vessel as away from it, towards
    the tip of that vessel, on either side of it and beside an artery as beside a vein, and
    the slant fades over ``lean_mm``: half way between two vessels the lines are square to
    them again. Which way is up on the page has no say: the vessels turned round have the
    lines turned round."""
    root, end = (-0.3, 1.9)[::tip], (1.9, -0.3)[::tip]
    pair = banks_of(
        Vessel(ARTERY, 0.012, (root[0], 0.2), (end[0], 0.2)),
        Vessel(VEIN, 0.014, (root[0], 0.6), (end[0], 0.6)),
    )
    # beside the artery above and below it, half way, and beside the vein below and above
    strips = ((0.24, 0.30), (0.09, 0.16), (0.37, 0.43), (0.50, 0.56), (0.64, 0.72))
    found = lines_of(laid(pair, numbers(**dict(STRICT, lean=1.0, lean_mm=0.12, smooth=0.02))))
    slant = []
    for low, high in strips:
        angle, agree = direction(found, (found.y > low) & (found.y < high))
        assert agree > 0.6
        # from square to the vessels, positive where a line leans to the right going up
        slant.append(math.remainder(90.0 - angle, 180.0))
    above, below, half_way, below_the_vein, above_the_vein = np.array(slant) * tip
    assert 20.0 < above < 45.0 and -45.0 < below < -20.0
    assert abs(half_way) < 10.0
    assert -45.0 < below_the_vein < -20.0 and 20.0 < above_the_vein < 45.0


def test_what_says_nothing_of_a_direction() -> None:
    """A vessel thinner than ``way_lumen`` capillary lumens says nothing of the direction of
    a line, nor does one that is neither an artery nor a vein, as a terminal ring, and
    neither does one farther away than ``sight``; lines stand on the first two as on every
    other. Between two of those vessels the lines therefore run along x, the direction that
    they have where nothing says another, and so they do beyond the sight of two wide ones."""
    thin = banks_of(
        Vessel(ARTERY, 0.0061, (-0.3, 0.2), (1.9, 0.2)),
        Vessel(VEIN, 0.0061, (-0.3, 0.6), (1.9, 0.6)),
    )
    assert 2.0 * 0.0061 < 2.26 * LUMEN < 2.0 * 0.0063
    wide = dataclasses.replace(thin, radius=thin.radius + 0.0002)
    neither = dataclasses.replace(wide, vtype=np.full(len(wide.x), NEITHER))
    for pair, across in ((thin, 0.0), (wide, 90.0), (neither, 0.0)):
        bed = laid(pair, numbers(**STRICT))
        found = lines_of(bed)
        angle, agree = direction(found, (found.y > 0.25) & (found.y < 0.55))
        assert abs(math.remainder(angle - across, 180.0)) < 4.0 and agree > 0.8
        assert len(feet_of(bed)[0]) > 5
    # two vessels 0.76 mm apart: half way the lines lie beyond their sight, and beyond the 0.1
    # mm more over which the smoothing hands a direction on
    apart = banks_of(
        Vessel(ARTERY, 0.010, (-0.3, 0.02), (1.9, 0.02)),
        Vessel(VEIN, 0.010, (-0.3, 0.78), (1.9, 0.78)),
    )
    for sight, across in ((0.10, 0.0), (0.475, 90.0)):
        rule = numbers(**dict(STRICT, sight=sight, smooth=0.02))
        found = lines_of(laid(apart, rule))
        angle, agree = direction(found, (found.y > 0.33) & (found.y < 0.47))
        assert abs(math.remainder(angle - across, 180.0)) < 4.0 and agree > 0.8


def test_a_vessel_beyond_the_box_says_a_direction_and_no_line_stands_on_it() -> None:
    """A box need not hold every vessel from which its lines take their directions. One that a
    bed is told beside its banks (``beyond``) says what a bank says: a vein above the box gives
    the lines that it gives as a bank on which none can stand, piece for piece, and without it
    they run otherwise. A thin one says nothing, as a bank says nothing. Where such a vessel
    runs through the box the lines have its direction, but none is cut at it and none stands on
    it."""
    rule = numbers(**STRICT)
    above = banks_of(Vessel(VEIN, 0.012, (-0.5, 0.95), (2.1, 0.95)))
    beside = banks_of(Vessel(ARTERY, 0.012, (0.2, -0.1), (0.2, 0.9)))
    nothing = as_pieces(laid(beside, rule))
    of_both = as_pieces(laid(beside.and_those(above), rule))
    assert as_pieces(laid(beside, rule, beyond=above)) == of_both != nothing
    assert len(of_both - nothing) > 0.2 * len(of_both)
    thin = dataclasses.replace(above, radius=np.full(len(above.x), 0.0061))
    for says_nothing in (thin, banks_of(), None):
        assert as_pieces(laid(beside, rule, beyond=says_nothing)) == nothing

    through = banks_of(HIGH_VEIN)
    bed, as_a_bank = laid(beside, rule, beyond=through), laid(beside.and_those(through), rule)
    assert not (feet_of(bed)[1] >= len(beside.x)).any() and len(bed.place_node) == len(
        beside.x
    )
    assert (feet_of(as_a_bank)[1] >= len(beside.x)).sum() > 10
    near = np.abs(lines_of(bed).y - 0.6) < 0.012
    assert near.sum() > 5 and not (np.abs(lines_of(as_a_bank).y - 0.6) < 0.012).any()
    found, other = (as_pieces(one) for one in (bed, as_a_bank))
    assert len(found & other) > 0.3 * len(other)

    # the banks with others behind them: every node keeps the one before it
    parent = beside.and_those(above).parent
    assert np.array_equal(parent[: len(beside.x)], beside.parent)
    hangs = above.parent >= 0
    assert np.array_equal(parent[len(beside.x) :][hangs] - len(beside.x), above.parent[hangs])
    assert (parent[len(beside.x) :][~hangs] == -1).all() and (~hangs).sum() == 1


@pytest.mark.parametrize("kind", (ARTERY, VEIN))
def test_the_direction_at_a_wall_and_ahead_of_a_tip(kind: int) -> None:
    """The direction of the lines about a vessel that stands alone, asked of the step that
    finds it: beside the vessel square to it, ahead of its tip straight away from the tip,
    and in either place with the slant towards the tip, ``lean`` at the wall and fading over
    ``lean_mm``. The step says which places lie in the lumen."""
    vessel = banks_of(Vessel(kind, 0.022, (-0.5, 0.0), (0.0, 0.0)))
    along, across = (0.01 * (np.arange(-20 * n, 20 * n) + 0.5) for n in (2, 1))
    x, y = np.meshgrid(along, across, indexing="ij")
    axis = np.minimum(np.rint(x / 0.01) * 0.01, 0.0)
    away = np.hypot(x - axis, y)
    for lean in (0.0, 0.8):
        rule = numbers(lean=lean, lean_mm=0.1)
        way, inside = lines._between_the_vessels(vessel, x, y, rule)
        assert np.array_equal(inside, away <= 0.022) and inside.sum() > 100
        slant = lean * np.exp(-(away - 0.022) / 0.1)
        beside = (x < -0.03) & (x > -0.3) & ~inside & (away < 0.17)
        ahead = (x > np.abs(y)) & ~inside & (away < 0.17)
        due = np.where(
            ahead, np.arctan2(y / away, x / away + slant), np.arctan2(np.sign(y), slant)
        )
        off = np.degrees(np.abs(np.angle(way * np.exp(-2j * due)))) / 2.0
        assert off[beside].max() < 0.5 and off[ahead].max() < 3.0
        assert beside.sum() > 500 and ahead.sum() > 100


def test_which_wall_is_the_nearest_to_a_place() -> None:
    """Asked of the step that finds it: the wall that is left nearest when the radius is taken
    off the way to every axis, here that of a wide vessel behind three nodes of a thin one,
    whose axes are all nearer. A place in a lumen lies 0 beyond its wall, and one that has no
    wall as near as it is asked lies that far from none. Of walls that are equally near that
    of the bank with the smaller x counts, then y, in whatever order they are handed over.
    And counted again over every one of 400 banks of all widths, for places on a lattice and
    for places anywhere."""

    def nodes(x: Any, y: Any, radius: Any) -> lines.Banks:
        none = np.zeros(len(x))
        kind = np.full(len(x), ARTERY)
        return lines.Banks(np.array(x), np.array(y), np.array(radius), none, kind, none, none)

    def nearest(
        banks: lines.Banks, x: np.ndarray, y: np.ndarray, within: float
    ) -> tuple[np.ndarray, np.ndarray]:
        return lines._Walls(banks, np.ones(len(banks.x), dtype=bool)).nearest(x, y, within)

    behind = nodes([0.0, 0.060, 0.062, 0.064], np.zeros(4), [0.030, 0.002, 0.002, 0.002])
    found, at = nearest(behind, np.array([0.040, 0.010, 0.5]), np.zeros(3), 0.1)
    np.testing.assert_allclose(found, [0.010, 0.0, 0.1], rtol=0, atol=1e-12)
    assert at.tolist() == [0, 0, -1]
    # the marked ones of the banks alone, by their numbers among all of them
    found, at = lines._Walls(behind, np.array([False, True, False, True])).nearest(
        np.array([[0.040, 0.066]]), np.zeros((1, 2)), 0.1
    )
    np.testing.assert_allclose(found, [[0.018, 0.0]], rtol=0, atol=1e-12)
    assert at.tolist() == [[1, 3]]
    corners = nodes([0.25, -0.25, 0.25, -0.25], [0.25, 0.25, -0.25, -0.25], np.full(4, 0.125))
    for order in ([0, 1, 2, 3], [3, 1, 0, 2], [2, 0, 3, 1]):
        _, at = nearest(corners.taken(np.array(order)), np.zeros(1), np.zeros(1), 1.0)
        assert order[at[0]] == 3

    draw = np.random.default_rng(3)
    x, y = draw.uniform(-0.5, 0.5, (2, 400))
    banks = nodes(x, y, draw.choice([0.002, 0.005, 0.012, 0.040], 400))
    lattice = np.meshgrid(*(CELL * (np.arange(-70, 70) + 0.5),) * 2, indexing="ij")
    for x, y in (lattice, draw.uniform(-0.6, 0.6, (2, 3000))):
        every = np.hypot(*(np.subtract.outer(a, b) for a, b in ((x, banks.x), (y, banks.y))))
        every = every - banks.radius
        for within in (0.02, 0.3):
            found, at = nearest(banks, x, y, within)
            due = np.clip(every.min(axis=-1), 0.0, within)
            np.testing.assert_allclose(found, due, rtol=0, atol=1e-14)
            assert np.array_equal(at, np.where(every.min(-1) < within, every.argmin(-1), -1))


def test_the_directions_are_smoothed_on_either_side_of_a_vessel_by_itself() -> None:
    """Asked of the step that smooths them. A single cell is spread as by a normal curve of
    the spread that is asked for, here four cells, and nothing is lost. Across the cells of a
    lumen nothing is handed on: what lies on one side of a vessel stays there, however long it
    is smoothed, and the lumen has nothing."""
    cell = np.zeros((61, 41), dtype=complex)
    cell[30, 20] = 1.0 + 2.0j
    wall = np.zeros(cell.shape, dtype=bool)
    spread = lines._diffused(cell, wall, lines._diffusion_steps(4.0))
    off = np.arange(61) - 30.0
    assert spread.sum() == pytest.approx(1.0 + 2.0j)
    assert (spread.real.sum(axis=1) * off**2).sum() == pytest.approx(16.0)
    wall[30] = True
    sides = np.where(off[:, None] < 0.0, 1.0, 1.0j) * np.ones(cell.shape)
    apart = np.where(wall, 0.0, sides)
    np.testing.assert_allclose(lines._diffused(sides, wall, 500), apart, rtol=0, atol=1e-12)


@pytest.mark.parametrize("level, along", ((1.0, True), (0.0, False)))
def test_beside_the_inner_edge_the_lines_follow_it(level: float, along: bool) -> None:
    """The bed has an inner edge, a circle, and no vessel. On a side of the edge that has
    such lines (``edge_level`` of them, here all or none) the lines within ``edge_mm``
    outside it run round it; where nothing else says a direction either they run along x.
    No node of a line lies inside the edge."""
    changed = dict(STRICT, edge_level=level, edge_contrast=0.0, edge_sides=0.0, around=0.0)
    rule = numbers(**changed)
    bed = laid(banks_of(), rule, outside=outside_a_circle, box=(0.0, 1.6, 0.0, 1.6))
    found = lines_of(bed)
    off, out_x, out_y = from_the_circle(found.x, found.y)
    assert outside_a_circle(bed.x, bed.y).min() > 0.0
    near = off < 0.08
    across = np.abs(found.way_x * out_x + found.way_y * out_y)[near] / found.long[near]
    turned = math.sqrt(float(np.average(across**2, weights=found.long[near])))
    assert (turned < 0.25) == along
    angle, agree = direction(found, near)
    assert (abs(angle) < 6.0 and agree > 0.7) == (not along)
    # with a weight of its own the way round the edge is that of the lines far outside it
    far = dataclasses.replace(rule, around=0.5)
    found = lines_of(
        laid(banks_of(), far, outside=outside_a_circle, box=(0.0, 1.6, 0.0, 1.6))
    )
    off, out_x, out_y = from_the_circle(found.x, found.y)
    some = (off > 0.15) & (off < 0.40)
    across = np.abs(found.way_x * out_x + found.way_y * out_y)[some] / found.long[some]
    assert math.sqrt(float(np.average(across**2, weights=found.long[some]))) < 0.35


def test_beside_the_inner_edge_the_directions_stray_less() -> None:
    """Asked of the step that finds the directions. What they stray is ``wander_deg`` of a
    noise of long waves and ``wiggle_deg`` of one of short waves. At the inner edge the share
    ``edge_calm`` of both is missing, inside it as well, and outside it exp(-1) of that share at
    ``edge_calm_mm`` and next to nothing at three times that. With ``edge_calm`` 0 nothing is
    missing, whatever ``edge_calm_mm`` is, and nothing is in a bed without an inner edge: the
    directions are the same to the bit."""
    coarse, fine = lines._lattices((0.0, 1.6, 0.0, 1.6), CELL)
    x, y = fine.centres()
    off = np.maximum(from_the_circle(x, y)[0], 0.0)
    guides = banks_of(Vessel(ARTERY, 0.012, (-0.3, 0.1), (1.9, 0.1)))
    straying = dict(wander_deg=12.0, wiggle_deg=7.0)
    due = math.radians(12.0) * noise_there("line_wander", (0.50, 1.10), x, y)
    due = due + math.radians(7.0) * noise_there("line_wiggle", (0.10, 0.22), x, y)
    for outside in (outside_a_circle, None):

        def angles(**changed: Any) -> np.ndarray:
            rule = numbers(**changed)
            edge = lines._edge_of(outside, fine, rule)
            return lines._angles(BED_KEY, guides, coarse, fine, outside, edge, None, rule)

        straight, whole = angles(wander_deg=0.0, wiggle_deg=0.0), angles(**straying)
        np.testing.assert_allclose(whole - straight, due, rtol=0, atol=1e-12)
        assert np.array_equal(angles(**straying, edge_calm=0.0, edge_calm_mm=0.05), whole)
        for calm, over in ((0.7, 0.2), (1.0, 0.1)):
            found = angles(**straying, edge_calm=calm, edge_calm_mm=over)
            if outside is None:
                assert np.array_equal(found, whole)
                continue
            left = 1.0 - calm * np.exp(-((off / over) ** 2))
            np.testing.assert_allclose(found - straight, left * due, rtol=0, atol=1e-12)
            assert np.abs(found - whole)[off == 0.0].max() > calm * math.radians(10.0)
            assert np.abs(found - whole)[off > 3.0 * over].max() < math.radians(0.01)


def from_the_circle(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, ...]:
    """How far places lie outside a circle of 0.3 mm about (0.8, 0.8), and the unit vector
    that leads away from it."""
    out_x, out_y = x - 0.8, y - 0.8
    away = np.maximum(np.hypot(out_x, out_y), 1e-9)
    return away - 0.3, out_x / away, out_y / away


def outside_a_circle(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return from_the_circle(x, y)[0]


##############################################
# Their distances                            #
##############################################


@pytest.mark.parametrize("asked", (1.0, 15.0, 30.0, 45.0, 500.0))
def test_the_lines_lie_as_far_apart_as_is_asked(asked: float) -> None:
    """Strict lines lie ``amount`` over the asked mm per mm^2 from each other, at least and at
    most as far as ``between`` says: so many cross a line half way between an artery and a
    vein as its length holds of that distance, within a sixth."""
    rule = numbers(**STRICT)
    distance = min(max(rule.amount / asked, rule.between[0]), rule.between[1])
    crossed = []
    for seed in SEEDS:
        bed = laid(banks_of(LOW_ARTERY, HIGH_VEIN), rule, asked, key=tissue.seed_key(seed))
        found = lines_of(bed)
        low, high = np.sort(np.stack([bed.y[found.a], bed.y[found.b]]), axis=0)
        crossed.append(int(((low < 0.4) & (high >= 0.4)).sum()))
    assert np.mean(crossed) * distance / 1.6 == pytest.approx(1.05, abs=0.14)


def test_the_distance_of_the_lines_follows_what_is_asked_from_place_to_place() -> None:
    """Where the length that is asked for doubles from one half of a box to the other, twice
    as many lines cross the middle there."""

    def twice_on_the_right(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.where(x < 0.8, 15.0, 30.0)

    pair = banks_of(LOW_ARTERY, HIGH_VEIN)
    halves = np.zeros(2)
    for seed in SEEDS:
        bed = laid(
            pair, numbers(**STRICT), length=twice_on_the_right, key=tissue.seed_key(seed)
        )
        found = lines_of(bed)
        low, high = np.sort(np.stack([bed.y[found.a], bed.y[found.b]]), axis=0)
        cross = (low < 0.4) & (high >= 0.4)
        halves += np.bincount((found.x[cross] > 0.8).astype(int), minlength=2)
    assert 1.6 < halves[1] / halves[0] < 2.4


##############################################
# What is uneven from place to place         #
##############################################


def noise_there(
    stream: str,
    lengths: tuple[float, float],
    x: np.ndarray,
    y: np.ndarray,
    seed: int = SEEDS[0],
) -> np.ndarray:
    """A noise of the superficial bed of an eye as the module says that it reads it: of unit
    variance, held within two of its spreads, computed at the points of a lattice of 20 um at
    absolute coordinates and linear between them."""
    key = tissue.hash_u64(tissue.seed_key(seed), tissue.STREAMS["bed"], 1)
    waves = tissue.waves(key, tissue.STREAMS[stream], lengths, component=0)
    i, j = np.floor(x / 0.02), np.floor(y / 0.02)
    right, up = x / 0.02 - i, y / 0.02 - j
    value = np.zeros(np.shape(x))
    for di, of_x in ((0, 1.0 - right), (1, right)):
        for dj, of_y in ((0, 1.0 - up), (1, up)):
            points = np.stack([0.02 * (i + di), 0.02 * (j + dj)], axis=-1)
            value += of_x * of_y * np.clip(tissue.noise(points, waves), -2.0, 2.0)
    return value


@pytest.mark.parametrize(
    "what, stream, lengths",
    (("wander", "line_wander", (0.50, 1.10)), ("wiggle", "line_wiggle", (0.20, 0.40))),
)
def test_the_directions_stray_by_two_noises(
    what: str, stream: str, lengths: tuple[float, float]
) -> None:
    """The directions of the lines stray by a noise of long waves, ``wander_deg`` of them,
    and by one of short waves, ``wiggle_deg``: strict lines between two vessels agree best
    in one direction when just so much is taken off theirs, and less when half of it or half
    as much again is."""
    changed = {f"{what}_deg": 20.0, f"{what}_lengths": lengths}
    agree = np.zeros(4, dtype=complex)
    for seed in SEEDS:
        rule = numbers(**dict(STRICT, **changed))
        bed = laid(banks_of(LOW_ARTERY, HIGH_VEIN), rule, 40.0, key=tissue.seed_key(seed))
        found = lines_of(bed)
        some = np.abs(found.y - 0.4) < 0.13
        angle = np.arctan2(found.way_y, found.way_x)[some] - math.pi / 2
        due = math.radians(20.0) * noise_there(
            stream, lengths, found.x[some], found.y[some], seed
        )
        for number, share in enumerate((0.0, 0.5, 1.0, 1.5)):
            agree[number] += (found.long[some] * np.exp(2j * (angle - share * due))).sum()
    none, half, whole, more = np.abs(agree)
    assert whole > 1.03 * max(half, more) and whole > 1.15 * none
    assert abs(math.degrees(np.angle(agree[2])) / 2.0) < 4.0


def test_the_distance_of_the_lines_is_uneven_by_a_noise() -> None:
    """``uneven`` is the spread of the logarithm of the distance between the lines from place
    to place: where the noise is low, in the middle and high, strict lines are as long
    together per mm^2 as the distance that is due there says, 1 over it, within a fifth."""
    rule = numbers(**dict(STRICT, uneven=0.6))
    cells = CELL * (np.arange(320) + 0.5), 0.25 + CELL * (np.arange(60) + 0.5)
    x, y = (values.ravel() for values in np.meshgrid(*cells, indexing="ij"))
    bounds = np.array([-2.1, -0.5, 0.5, 2.1])
    long, due = np.zeros(3), np.zeros(3)
    for seed in SEEDS:
        found = lines_of(
            laid(banks_of(LOW_ARTERY, HIGH_VEIN), rule, key=tissue.seed_key(seed))
        )
        here = np.abs(found.y - 0.4) < 0.15
        there = noise_there("line_patch", (0.35, 0.80), found.x[here], found.y[here], seed)
        long += np.histogram(there, bounds, weights=found.long[here])[0]
        patch = noise_there("line_patch", (0.35, 0.80), x, y, seed)
        distance = np.clip(rule.amount / 30.0 * np.exp(0.6 * patch), *rule.between)
        due += np.histogram(patch, bounds, weights=CELL**2 / distance)[0]
    assert due.min() > 4.0
    np.testing.assert_allclose(long / due, 1.05, rtol=0, atol=0.2)


def test_how_closely_the_lines_keep_to_their_directions() -> None:
    """``steer`` says how closely: with 0 the lines run anywhere, and the more, the more they
    agree. Within ``steer_wall_mm`` beyond a wall they keep to it ``1 + steer_wall`` times as
    closely, and farther away no more than without. ``steer_uneven`` is the spread of the
    logarithm from place to place: where that noise is high the lines agree and where it is
    low they do not."""
    pair = banks_of(LOW_ARTERY, HIGH_VEIN)

    def agreement(found: Lines, some: np.ndarray) -> float:
        return direction(found, some)[1]

    keeps = []
    for steer in (0.0, 1.0, 40.0):
        found = lines_of(laid(pair, numbers(**dict(STRICT, steer=steer))))
        keeps.append(agreement(found, np.abs(found.y - 0.4) < 0.13))
    assert keeps[0] < 0.25 and 0.45 < keeps[1] < 0.75 and keeps[2] > 0.8

    at_a_wall, half_way = [], []
    for more in (0.0, 30.0):
        changed = dict(STRICT, steer=1.0, steer_wall=more, steer_wall_mm=0.02)
        found = lines_of(laid(pair, numbers(**changed)))
        off = np.minimum(np.abs(found.y - 0.2), np.abs(found.y - 0.6))
        at_a_wall.append(agreement(found, off < 0.05))
        half_way.append(agreement(found, off > 0.13))
    assert at_a_wall[1] > at_a_wall[0] + 0.25 and abs(half_way[1] - half_way[0]) < 0.12

    for seed in SEEDS:
        rule = numbers(**dict(STRICT, steer=2.0, steer_uneven=2.0))
        found = lines_of(laid(pair, rule, key=tissue.seed_key(seed)))
        there = noise_there("line_steer", (0.50, 1.20), found.x, found.y, seed)
        here = np.abs(found.y - 0.4) < 0.15
        assert agreement(found, here & (there > 0.5)) > 0.75
        assert agreement(found, here & (there < -0.5)) < 0.45


def test_the_filters_that_find_the_lines() -> None:
    """The filters have ``directions`` directions over half a turn, the first along x: with
    one alone every line runs along x, whatever the vessels say. The narrower they are in
    direction (``direction_sd_deg``) the straighter are the lines, and the narrower in
    distance (``distance_sd``) the more even the ways from line to line."""
    pair = banks_of(LOW_ARTERY, HIGH_VEIN)
    for count, across in ((1, 0.0), (2, 90.0)):
        found = lines_of(laid(pair, numbers(**dict(STRICT, directions=count))))
        angle, agree = direction(found, np.abs(found.y - 0.4) < 0.13)
        assert abs(math.remainder(angle - across, 180.0)) < 5.0 and agree > 0.8
    straight = []
    for width in (1.0, 25.0, 60.0):
        rule = numbers(**dict(STRICT, direction_sd_deg=width))
        found = lines_of(laid(pair, rule, 40.0))
        straight.append(direction(found, np.abs(found.y - 0.4) < 0.13)[1])
    assert straight[0] > 0.9 > 0.8 > straight[1] > 0.6 > 0.5 > straight[2]
    even_ways = []
    for width in (0.05, 0.5):
        ways: list[float] = []
        for seed in SEEDS:
            rule = numbers(**dict(STRICT, distance_sd=width))
            bed = laid(pair, rule, key=tissue.seed_key(seed))
            found = lines_of(bed)
            low, high = np.sort(np.stack([bed.y[found.a], bed.y[found.b]]), axis=0)
            ways += np.diff(np.sort(found.x[(low < 0.4) & (high >= 0.4)])).tolist()
        even_ways.append(np.std(ways) / np.mean(ways))
    assert even_ways[0] < 0.2 and even_ways[1] > 0.3


##############################################
# The inner edge, and farther out from it    #
##############################################

# A bed whose inner edge is a circle of 0.3 mm about the origin, between an artery at the
# left and a vein at the right that both run up: left and right of the circle the lines
# between the vessels run away from it, and the way round it is square to them.
UPRIGHT = (
    Vessel(ARTERY, 0.012, (-0.7, -1.1), (-0.7, 1.1)),
    Vessel(VEIN, 0.012, (0.7, -1.1), (0.7, 1.1)),
)
ABOUT_THE_ORIGIN: Box = (-0.8, 0.8, -0.8, 0.8)


def outside_the_origin(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return np.hypot(x, y) - 0.3


@dataclasses.dataclass(frozen=True)
class BesideTheEdge:
    """The lines left and right of the circle about the origin: how far outside it each piece
    lies, on which side (its angle about the origin), its length, and how much of that leads
    away from the circle."""

    off: np.ndarray
    turn: np.ndarray
    long: np.ndarray
    away: np.ndarray

    def share_away(self, some: np.ndarray) -> float:
        """The root of the mean square of the cosine between the lines and the way out: 1
        where they lead straight away from the circle, 0 where they run round it."""
        squares = float((self.away[some] ** 2 / self.long[some]).sum())
        return math.sqrt(squares / float(self.long[some].sum()))


def beside_the_edge(seed: int = SEEDS[0], **changed: Any) -> BesideTheEdge:
    """Strict lines beside that circle, with some numbers changed."""
    rule = numbers(**dict(STRICT, smooth=0.03, **changed))
    found = lines_of(
        laid(
            banks_of(*UPRIGHT),
            rule,
            40.0,
            outside=outside_the_origin,
            box=ABOUT_THE_ORIGIN,
            key=tissue.seed_key(seed),
        )
    )
    turn = np.arctan2(found.y, found.x)
    some = np.abs(np.cos(turn)) > 0.75
    away = found.way_x * np.cos(turn) + found.way_y * np.sin(turn)
    off = outside_the_origin(found.x, found.y)
    return BesideTheEdge(off[some], turn[some], found.long[some], away[some])


def test_the_sides_of_the_inner_edge_that_the_lines_follow() -> None:
    """A side of the edge has lines along it by a noise of the direction about the origin of
    the coordinates: ``edge_level`` and ``edge_contrast`` times the noise, from none to all.
    Where that is 0 the lines beside the edge run as the vessels say, and where it is 1 they
    run round it."""
    shares = np.zeros((2, 2))
    waves = (0.35, 0.80)
    for seed in (*SEEDS, 5):
        found = beside_the_edge(
            seed, edge_level=0.5, edge_contrast=1.0, edge_mm=0.15, around=0.0
        )
        key = tissue.hash_u64(tissue.seed_key(seed), tissue.STREAMS["bed"], 1)
        places = 0.45 * np.column_stack([np.cos(found.turn), np.sin(found.turn)])
        noise = tissue.noise(
            places, tissue.waves(key, tissue.STREAMS["line_edge"], waves, component=0)
        )
        for number, side in enumerate((noise < -0.6, noise > 0.6)):
            some = side & (found.off < 0.08)
            shares[number] += (
                (found.away[some] ** 2 / found.long[some]).sum(),
                found.long[some].sum(),
            )
    without, along = np.sqrt(shares[:, 0] / shares[:, 1])
    assert without > 0.75 and along < 0.45


def test_the_way_round_the_edge_farther_out() -> None:
    """The lines that follow the edge do so within ``edge_mm`` of it, here 0.1 mm, and 0.2 mm
    away they run as the vessels say. Farther out than these the way round it has the weight
    ``around`` against that of the vessels, which fades over ``around_mm``: with 0 the lines
    run as the vessels say, with 3 they run round the edge, and with an ``around_mm`` of 0.1
    mm they do so beside it and no longer 0.2 mm away."""
    changed = dict(edge_level=0.0, edge_contrast=0.0)
    follow_it = beside_the_edge(around=0.0, edge_level=1.0, edge_contrast=0.0, edge_mm=0.1)
    none = beside_the_edge(around=0.0, **changed)
    everywhere_round = beside_the_edge(around=3.0, around_mm=5.0, **changed)
    fading = beside_the_edge(around=3.0, around_mm=0.1, **changed)
    for found, near_the_edge, far_from_it in (
        (follow_it, True, False),
        (none, False, False),
        (everywhere_round, True, True),
        (fading, True, False),
    ):
        beside = found.share_away(found.off < 0.08)
        far = found.share_away((found.off > 0.2) & (found.off < 0.32))
        assert (beside < 0.5) == near_the_edge and (far < 0.5) == far_from_it
        assert abs(beside - 0.6) > 0.15 and abs(far - 0.6) > 0.15


def test_the_distance_at_the_edge_goes_over_to_that_of_the_bed() -> None:
    """At the inner edge the lines lie ``edge_between`` from each other whatever is asked
    there, and over ``edge_between_mm`` outside it that goes over to the distance of the bed:
    here 0.03 mm at the edge and 0.119 mm in the bed. The length of the lines per mm^2 is 1
    over the distance."""
    changed = dict(STRICT, edge_level=1.0, edge_contrast=0.0)
    rings = np.array([0.0, 0.05, 0.15, 0.25, 0.45])
    area = math.pi * np.diff((0.3 + rings) ** 2)
    dense = {}
    for fades in (0.05, 0.5):
        rule = numbers(**dict(changed, edge_between=0.03, edge_between_mm=fades))
        long = np.zeros(4)
        for seed in SEEDS[:2]:
            found = lines_of(
                laid(
                    banks_of(),
                    rule,
                    10.0,
                    outside=outside_a_circle,
                    box=(0.0, 1.6, 0.0, 1.6),
                    key=tissue.seed_key(seed),
                )
            )
            off, _, _ = from_the_circle(found.x, found.y)
            long += np.histogram(off, rings, weights=found.long)[0]
        dense[fades] = long / (2.0 * area)
    of_the_edge, of_the_bed = 1.0 / 0.03, 1.0 / 0.119
    assert dense[0.05][0] > 0.8 * of_the_edge and dense[0.05][2:].max() < 1.5 * of_the_bed
    assert dense[0.5][:3].min() > 0.75 * of_the_edge
    assert of_the_bed < dense[0.5][3] < 0.8 * of_the_edge


@pytest.mark.parametrize("edge_sides", (0.0, 0.6, 1.0))
def test_the_lines_are_to_lie_closer_on_the_bare_sides_of_the_edge(edge_sides: float) -> None:
    """How far apart the lines are to lie, asked of the step that says it for the cells of a
    lattice and counted again for some of them. In the bed that is ``amount`` over the length
    that is asked for, uneven by the noise of the distances and held within ``between``; at
    the inner edge it is ``edge_between``, uneven by half as much; and the one goes over to
    the other by the shares of a power. On a side of the edge that has no lines along it the
    distance there is less, by ``edge_sides`` of 0.35 of itself, and on one that has some by
    so much less of that."""
    changed = dict(edge_level=0.3, edge_contrast=0.8, between=(0.04, 0.08))
    rule = numbers(**changed, edge_sides=edge_sides)
    grid = lines._lattices(ABOUT_THE_ORIGIN, rule.cell)[1]
    edge = lines._edge_of(outside_the_origin, grid, rule)
    found = lines._distances(BED_KEY, grid, asked_there, edge, rule)[::7, ::7]
    x, y = (values[::7, ::7] for values in grid.centres())
    patch = noise_there("line_patch", rule.uneven_lengths, x, y)
    of_the_bed = rule.amount / asked_there(x, y) * np.exp(rule.uneven * patch)
    turn = np.arctan2(y, x)
    waves = tissue.waves(BED_KEY, tissue.STREAMS["line_edge"], rule.edge_lengths, component=0)
    places = 0.45 * np.stack([np.cos(turn), np.sin(turn)], axis=-1)
    along_it = np.clip(0.3 + 0.8 * np.clip(tissue.noise(places, waves), -2.0, 2.0), 0.0, 1.0)
    at_the_edge = rule.edge_between * np.exp(0.5 * rule.uneven * patch)
    at_the_edge = at_the_edge * (1.0 - 0.35 * edge_sides * (1.0 - along_it))
    share = np.exp(-((np.maximum(outside_the_origin(x, y), 0.0) / rule.edge_between_mm) ** 2))
    due = np.clip(of_the_bed, *rule.between) ** (1.0 - share) * at_the_edge**share
    np.testing.assert_allclose(found, due, rtol=1e-9, atol=0)
    assert (of_the_bed < 0.04).any() and (of_the_bed > 0.08).any()
    near = share > 0.99
    assert (along_it[near] == 0.0).any() and (along_it[near] == 1.0).any()


def test_how_closely_the_lines_keep_to_the_way_round_the_edge() -> None:
    """At the edge the lines keep to their directions as closely as ``steer_edge`` says, and
    not as ``steer`` does: with 0 they run anywhere beside it."""
    changed = dict(steer=1.0, edge_level=1.0, edge_contrast=0.0)
    loose, close = (beside_the_edge(steer_edge=value, **changed) for value in (0.0, 40.0))
    assert loose.share_away(loose.off < 0.08) > 0.5
    assert close.share_away(close.off < 0.08) < 0.35


##############################################
# The lines as they are found                #
##############################################

# An artery and a vein that lie along no axis of the lattice.
ASLANT = (
    Vessel(ARTERY, 0.012, (-0.3, 0.13), (1.9, 0.27)),
    Vessel(VEIN, 0.014, (-0.3, 0.54), (1.9, 0.68)),
)
Pieces = set[tuple[Point, Point]]


def beyond_the_walls(
    banks: lines.Banks, x: np.ndarray, y: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """How far places lie beyond the nearest wall, below 0 inside a lumen, and the bank that
    has it: the least over all banks of the way to the axis less the radius."""
    off = np.hypot(np.subtract.outer(x, banks.x), np.subtract.outer(y, banks.y))
    off = off - banks.radius
    bank = off.argmin(axis=1)
    return off[np.arange(len(x)), bank], bank


def crosses(one: np.ndarray, other: np.ndarray, pieces: np.ndarray) -> bool:
    """Whether the straight way between two places has a place in common with one of some
    pieces, each a row with x and y of its two ends: whether the two lines meet inside of
    both, or an end of the one lies on the other. A way that begins or ends at an end of a
    piece does not cross it."""

    def off(at: np.ndarray, begin: np.ndarray, end: np.ndarray) -> np.ndarray:
        """How far places lie from straight pieces."""
        way = end - begin
        share = ((at - begin) * way).sum(axis=1) / np.maximum((way**2).sum(axis=1), 1e-300)
        return np.hypot(*(begin + np.clip(share, 0.0, 1.0)[:, None] * way - at).T)

    first, last = pieces[:, :2], pieces[:, 2:]
    begin, end = (np.broadcast_to(place, first.shape) for place in (one, other))
    touch = np.zeros(len(pieces), dtype=bool)
    for at, *piece in ((first, begin, end), (last, begin, end)):
        touch |= off(at, *piece) <= 1e-9
    for at in (begin, end):
        touch |= off(at, first, last) <= 1e-9
    way, piece, to = end - begin, last - first, first - begin
    across = way[:, 0] * piece[:, 1] - way[:, 1] * piece[:, 0]
    some = np.abs(across) > 1e-18
    on_the_way = (to[some, 0] * piece[some, 1] - to[some, 1] * piece[some, 0]) / across[some]
    on_the_piece = (to[some, 0] * way[some, 1] - to[some, 1] * way[some, 0]) / across[some]
    places = np.stack([on_the_way, on_the_piece])
    touch[some] |= ((places > 0.0) & (places < 1.0)).all(axis=0)
    for at in (begin, end):
        for of_a_piece in (first, last):
            touch &= (at != of_a_piece).any(axis=1)
    return bool(touch.any())


def standing_in(bed: beds.Bed, banks: lines.Banks) -> np.ndarray:
    """The pieces across which no way is laid, each with x and y of its two ends: those of the
    vessels, from every node to its parent, and those of a bed."""
    node = np.flatnonzero(banks.parent >= 0)
    up = banks.parent[node]
    return np.vstack(
        [
            np.column_stack([banks.x[node], banks.y[node], banks.x[up], banks.y[up]]),
            np.column_stack([bed.x[bed.a], bed.y[bed.a], bed.x[bed.b], bed.y[bed.b]]),
        ]
    )


def first_free(
    begin: np.ndarray, end: np.ndarray, cost: np.ndarray, standing: np.ndarray
) -> tuple[int, bool]:
    """Of ways from ``begin`` to ``end`` (n, 2) the number of the one that costs least of
    those that cross nothing that stands, -1 where there is none, and whether one that costs
    less does cross something. An infinite cost is no way."""
    ways = np.argsort(cost, kind="stable")[: int(np.isfinite(cost).sum())].tolist()
    for way in ways:
        if not crosses(begin[way], end[way], standing):
            return way, way != ways[0]
    return -1, len(ways) > 0


def as_pieces(bed: beds.Bed) -> Pieces:
    """The pieces of the lines of a bed as pairs of the places of their nodes."""
    place = list(zip(bed.x.tolist(), bed.y.tolist()))
    found = lines_of(bed)
    pairs = zip(found.a.tolist(), found.b.tolist())
    return {(min(place[a], place[b]), max(place[a], place[b])) for a, b in pairs}


def graph_of(bed: beds.Bed) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The lines of a bed as a graph by themselves: the places (n, 2) of their nodes, the two
    nodes of every piece, and which nodes stand on a vessel."""
    nodes = np.flatnonzero(~bed.of_place)
    number = np.full(len(bed.x), -1)
    number[nodes] = np.arange(len(nodes))
    found = lines_of(bed)
    stands = np.zeros(len(nodes), dtype=bool)
    stands[number[feet_of(bed)[0]]] = True
    at = np.column_stack([bed.x[nodes], bed.y[nodes]])
    return at, number[found.a], number[found.b], stands


def parts_of(count: int, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The part of every node of a graph, the least node to which it is joined."""
    part = np.arange(count)
    while True:
        low = part.copy()
        np.minimum.at(low, a, part[b])
        np.minimum.at(low, b, part[a])
        low = low[low]
        if np.array_equal(low, part):
            return part
        part = low


def drawn_lines(*ways: tuple[Point, ...]) -> lines._Lines:
    """Lines drawn by hand, as the module holds them while a bed is made of them: each way
    leads from place to place, and ways that have a place in common are joined there. No node
    stands on a vessel."""
    places = list(dict.fromkeys(place for way in ways for place in way))
    pieces = [
        (places.index(one), places.index(other))
        for way in ways
        for one, other in zip(way, way[1:])
    ]
    x, y = np.array(places).T
    a, b = np.array(pieces).T
    return lines._Lines(x, y, a, b, np.full(len(places), -1))


def test_the_lines_are_cells_of_one_lattice_and_are_cut_before_the_vessels() -> None:
    """A line as it is found is a way from cell to cell of a lattice at absolute coordinates,
    whose cells follow each other in the order of their two numbers, in the whole tiles of
    0.8 mm that hold the box. It runs on where it may stand, outside the inner edge, and as
    long as it lies farther beyond the nearest wall than the strip in which lines are cut:
    ``beyond_artery`` or ``beyond_vein`` mm, and no more than ``beyond_lumens`` lumens of a
    thin vessel. What stands on a vessel is a cell beside one that is cut."""

    def outside_a_disc(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x - 1.0, y - 0.4) > 0.08

    def below_a_line(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return 0.75 - 0.1 * x - y

    twig = Vessel(VEIN, 0.0035, (0.31, 0.42), (0.52, 0.31))
    banks = banks_of(*ASLANT, twig)
    rule = numbers(**AS_FOUND, beyond_uneven=0.0)
    strip = np.where(banks.vtype == ARTERY, rule.beyond_artery, rule.beyond_vein)
    strip = np.minimum(strip, 2.0 * banks.radius)
    assert strip.min() == 0.007 < rule.beyond_vein
    box = (0.1, 1.5, 0.2, 0.7)
    bed = laid(banks, rule, stands=outside_a_disc, outside=below_a_line, box=box)
    x, y = bed.x[~bed.of_place], bed.y[~bed.of_place]
    i, j = np.rint(x / CELL - 0.5), np.rint(y / CELL - 0.5)
    np.testing.assert_allclose(x, CELL * (i + 0.5), rtol=0, atol=1e-12)
    np.testing.assert_allclose(y, CELL * (j + 0.5), rtol=0, atol=1e-12)
    assert (np.diff(1000 * i + j) > 0).all() and len(x) > 2000
    # two tiles for a box that lies inside them
    assert (i.min(), i.max(), j.min()) == (0, 319, 0) and j.max() < 160
    found = lines_of(bed)
    assert np.abs(np.rint(found.way_x / CELL)).max() == 1.0
    assert np.abs(np.rint(found.way_y / CELL)).max() == 1.0
    assert outside_a_disc(x, y).all() and below_a_line(x, y).min() > 0.0
    beyond, bank = beyond_the_walls(banks, x, y)
    assert (beyond > strip[bank]).all() and (beyond - strip[bank]).min() < 0.001
    feet, _ = feet_of(bed)
    assert len(feet) > 80
    for foot in feet.tolist():
        about = np.array([(p, q) for p in (-1, 0, 1) for q in (-1, 0, 1)]) * CELL
        beside, at = beyond_the_walls(
            banks, bed.x[foot] + about[:, 0], bed.y[foot] + about[:, 1]
        )
        assert (beside <= strip[at] + 1e-12).any()


def test_how_cells_are_joined_to_a_line() -> None:
    """Cells of a lattice as the module makes a graph of them, by hand. Two that touch at a
    side are joined, and two that touch at a corner where no third joins them already. A cell
    in which a line may not run on is none: what touches it stands on its bank, where it
    touches two such cells on the one of the two whose wall is the nearer, whatever their
    order, and on none where the cell has none."""
    grid = lines._Lattice(CELL, 100, -20, (4, 5))
    line = np.zeros(grid.shape, dtype=bool)
    # a way round a corner and on from corner to corner, and three cells that are cut
    cells = [(0, 0), (1, 0), (1, 1), (2, 2), (3, 3)]
    line[tuple(np.array(cells).T)] = True
    middles = [(CELL * (i + 100.5), CELL * (j - 19.5)) for i, j in cells]
    beside, last = np.array(middles[3]), np.array(middles[4])
    # beside the fourth cell a wide vessel whose wall is near and a thin one whose axis is,
    # and one more ahead of the last
    at = np.array([beside + (0.05, 0.0), beside - (0.0, 0.03), last + (0.0, 0.02)])
    for order in ([0, 1, 2], [2, 1, 0]):
        x, y = at[order].T
        radius = np.array([0.045, 0.005, 0.005])[order]
        none, kind = np.zeros(3), np.full(3, VEIN)
        banks = lines.Banks(x, y, radius, none, kind, none, none)
        wide, thin, ahead = np.argsort(order).tolist()
        for stands, foot in (
            ([thin, wide, ahead], [wide, ahead]),
            ([-1, thin, -1], [thin, -1]),
        ):
            runs_on, bank = np.ones(grid.shape, dtype=bool), np.full(grid.shape, -1)
            every = line.copy()
            for cell, its_bank in zip(((3, 1), (1, 3), (2, 4)), stands):
                every[cell], runs_on[cell], bank[cell] = True, False, its_bank
            found = lines._traced(every, runs_on, bank, banks, grid)
            np.testing.assert_allclose(
                np.column_stack([found.x, found.y]), middles, rtol=0, atol=1e-15
            )
            pieces = {frozenset(piece) for piece in zip(found.a.tolist(), found.b.tolist())}
            assert pieces == {frozenset((one, one + 1)) for one in range(4)}
            assert len(found.a) == 4 and found.foot.tolist() == [-1, -1, -1, *foot]


def test_the_strip_before_a_vessel_is_uneven() -> None:
    """With ``beyond_uneven`` the strip is as many times wider or narrower as a smooth noise
    says, whose logarithm is held within two of its spreads: the lines end nearer to a wall
    at one place than at another, but nowhere farther from it than ``beyond_lumens`` lumens of
    that vessel, however wide the noise makes the strip. Counted again with that noise at the
    place itself: every cell of a line lies beyond the strip of its own place, and beside
    every cell that stands on a vessel is one that does not."""
    # the lumens of the two bound the strip where the noise is high, those of the third
    # nearly everywhere
    banks = banks_of(
        *(dataclasses.replace(vessel, radius=0.0145) for vessel in ASLANT),
        Vessel(VEIN, 0.0035, (0.31, 0.42), (0.62, 0.31)),
    )
    rule = numbers(**AS_FOUND, beyond_uneven=0.5)
    bed = laid(banks, rule)
    waves = tissue.waves(
        BED_KEY, tissue.STREAMS["line_beyond"], rule.beyond_lengths, component=0
    )

    def left_of_the_strip(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        beyond, bank = beyond_the_walls(banks, x, y)
        strip = np.where(banks.vtype[bank] == ARTERY, rule.beyond_artery, rule.beyond_vein)
        there = np.clip(tissue.noise(np.column_stack([x, y]), waves), -2.0, 2.0)
        uneven, lumen = strip * np.exp(0.5 * there), 2.0 * banks.radius[bank]
        spread.append(uneven / strip)
        held.append(uneven > lumen)
        return beyond - np.minimum(uneven, lumen)

    spread: list[np.ndarray] = []
    held: list[np.ndarray] = []
    new = ~bed.of_place
    left = left_of_the_strip(bed.x[new], bed.y[new])
    assert left.min() > -1e-12
    assert spread[0].min() < 0.6 and spread[0].max() > 1.7
    # lines come up to where the lumen holds the strip
    assert (left[held[0]] < CELL).sum() > 10
    feet, _ = feet_of(bed)
    about = np.array([(p, q) for p in (-1, 0, 1) for q in (-1, 0, 1)]) * CELL
    beside = left_of_the_strip(
        (bed.x[feet][:, None] + about[:, 0]).ravel(),
        (bed.y[feet][:, None] + about[:, 1]).ravel(),
    )
    assert (beside.reshape(-1, 9).min(axis=1) <= 1e-12).all() and len(feet) > 80


def test_a_line_stands_on_the_node_at_whose_wall_it_was_cut() -> None:
    """From every node at which a line was cut before a vessel a piece runs to the axis of
    that vessel, to the node whose wall is the nearest to a cell beside it that lies in the
    strip, whatever way the line had: so no foot is longer than the strip, the radius and the
    way to the next cell, and none runs across another vessel, a line or another foot. Counted
    again for every foot, between two vessels that lie aslant and beside a third that is
    thin."""
    twig = Vessel(VEIN, 0.0035, (0.31, 0.46), (0.72, 0.31))
    banks = banks_of(*ASLANT, twig)
    rule = numbers(**dict(AS_FOUND, beyond_uneven=0.0))
    strip = np.where(banks.vtype == ARTERY, rule.beyond_artery, rule.beyond_vein)
    strip = np.minimum(strip, 2.0 * banks.radius)
    about = np.array([(p, q) for p in (-1, 0, 1) for q in (-1, 0, 1)]) * CELL
    feet_seen, aslant = 0, 0
    for seed in SEEDS:
        bed = laid(banks, rule, key=tissue.seed_key(seed))
        feet, bank = feet_of(bed)
        for foot, stands_on in zip(feet.tolist(), bank.tolist()):
            beside, at = beyond_the_walls(
                banks, bed.x[foot] + about[:, 0], bed.y[foot] + about[:, 1]
            )
            assert stands_on in at[beside <= strip[at] + 1e-12]
        way = np.column_stack([bed.x[feet] - banks.x[bank], bed.y[feet] - banks.y[bank]])
        long = np.hypot(way[:, 0], way[:, 1])
        assert (long <= (banks.radius + strip)[bank] + math.sqrt(2.0) * CELL + 1e-12).all()
        standing = standing_in(bed, banks)
        for foot, stands_on in zip(feet.tolist(), bank.tolist()):
            axis = np.array([banks.x[stands_on], banks.y[stands_on]])
            assert not crosses(np.array([bed.x[foot], bed.y[foot]]), axis, standing)
        feet_seen += len(feet)
        # the lines come to their vessels at a slant, and the feet stand square to these
        head = np.column_stack([banks.along_x[bank], banks.along_y[bank]])
        aslant += int((np.abs((way * head).sum(axis=1)) > 0.5 * long).sum())
    assert feet_seen > 300 and aslant < 0.05 * feet_seen


def test_a_wide_artery_keeps_a_zone_beside_it_free_of_lines() -> None:
    """An artery and a vein beside each other, of which the artery keeps 36 um beyond its wall
    free (``Banks.free``). No cell of a line lies nearer to that wall than this, wherever the
    strip in which lines are cut before a vessel is the narrower, and nothing of the bed
    stands on the artery: a line that comes to the zone ends at its border, in the open. The
    vein, of nearly the same lumen, has its feet as before. An artery whose zone is no wider
    than the strip, 10 um here, has the bed of one without a zone to the last bit."""
    vein = dataclasses.replace(HIGH_VEIN, radius=LOW_ARTERY.radius)
    rule = numbers(**dict(AS_FOUND, beyond_uneven=0.0))
    assert 0.010 < rule.beyond_artery < 0.036
    found: dict[float, beds.Bed] = {}
    for free in (0.0, 0.010, 0.036):
        banks = banks_of(dataclasses.replace(LOW_ARTERY, free=free), vein)
        bed = found[free] = laid(banks, rule)
        x, y = bed.x[~bed.of_place], bed.y[~bed.of_place]
        beyond, bank = beyond_the_walls(banks, x, y)
        beside = beyond[banks.vtype[bank] == ARTERY]
        least = max(free, rule.beyond_artery)
        assert least < beside.min() < least + math.sqrt(2.0) * CELL
        on = banks.vtype[feet_of(bed)[1]]
        assert (on == VEIN).sum() > 25 and ((on == ARTERY).sum() > 25) == (free < 0.036)
        assert (on == ARTERY).any() == (free < 0.036)
    assert digest(found[0.010]) == digest(found[0.0])
    kept, without = found[0.036].counts, found[0.0].counts
    assert kept["feet"] < without["feet"]
    assert kept["ends_in_the_open"] > without["ends_in_the_open"] + 20


def test_what_lies_in_the_free_zone_of_an_artery() -> None:
    """A thin vein runs beside an artery that keeps 36 um free, 24 um beyond its wall and so
    inside its zone. A line that comes from the other side to the strip before the vein stands
    on the vein, as anywhere: the nearest wall is that of the vein. Between the two there is
    no line, though the vein by itself would let lines stand there. And no line ends nearer to
    the artery than its zone where the vein is not between them."""
    artery = dataclasses.replace(LOW_ARTERY, free=0.036)
    beside = Vessel(VEIN, 0.004, (0.2, 0.2 + 0.012 + 0.024), (1.0, 0.2 + 0.012 + 0.024))
    banks = banks_of(artery, HIGH_VEIN, beside)
    rule = numbers(**dict(AS_FOUND, beyond_uneven=0.0))
    of_the_thin = np.flatnonzero((banks.vtype == VEIN) & (banks.radius == 0.004))
    seen = 0
    for seed in SEEDS:
        bed = laid(banks, rule, key=tissue.seed_key(seed))
        new = ~bed.of_place
        above = (np.abs(bed.x[new] - 0.6) < 0.35) & (bed.y[new] > 0.2)
        assert bed.y[new][above].min() > beside.root[1]
        feet, bank = feet_of(bed)
        stands = np.isin(bank, of_the_thin)
        assert (banks.vtype[bank] == VEIN).all()
        assert (bed.y[feet[stands]] > beside.root[1]).all()
        seen += int(stands.sum())
        from_the_artery = np.abs(bed.y[new] - 0.2) - artery.radius
        assert from_the_artery[~above].min() > 0.036
    assert seen > 10


def test_nothing_goes_on_to_an_artery_that_keeps_a_free_zone() -> None:
    """Where no bed lies below, a line on a vein alone is tied to the artery beside it, and
    from the end of a venous branch a capillary goes on to the artery ahead of it. To an
    artery that keeps a free zone wider than the strip before it no tie leads and no
    capillary: the lines stay as they are, and so does the end."""
    told = dict(asked=6.0, can_dive=nowhere, key=tissue.seed_key(SEEDS[1]))
    rule = numbers(**dict(STRICT, steer=60.0, level=1.0, join_mm=0.0, rung_mm=0.2))
    branch = Vessel(VEIN, 0.004, (0.9, 0.4), (0.5, 0.4), ends=True)
    for free, stands in ((0.0, True), (0.036, False)):
        beside = banks_of(dataclasses.replace(LOW_ARTERY, free=free), HIGH_VEIN)
        bed = laid(beside, rule, **told)
        assert (beside.vtype[feet_of(bed)[1]] == ARTERY).any() == stands
        assert bool(bed.counts["tied_to_others"]) == stands
        ahead = banks_of(branch, dataclasses.replace(across_at(0.44, ARTERY), free=free))
        bed = laid(ahead, numbers(**{**STRICT, "level": 50.0}))
        assert len(bed.a) == bed.counts["from_ends_to_vessels"] == stands


def test_which_ways_cross_a_piece_that_stands() -> None:
    """Asked of the record of what stands, by pairs of places drawn anywhere: whether a way
    crosses one of the pieces, short ones of 10 um and long ones of up to 0.4 mm, is what the
    place at which each two lines meet says (``crosses``). One that begins or ends at an end
    of a piece does not cross it; one that runs through an end of a piece, ends on a piece or
    runs along one does, also where the last digit of a place says otherwise. One that is laid
    stands for those that ask after it, and the pieces of a bed are those of the vessels, of
    its links, of its lines and of their feet."""
    draw = np.random.default_rng(4)
    begin = draw.uniform(0.0, 1.0, (600, 2))
    turn, long = draw.uniform(0.0, 7.0, 600), np.where(draw.random(600) < 0.9, 0.01, 0.4)
    end = begin + (long * draw.random(600))[:, None] * np.column_stack(
        [np.cos(turn), np.sin(turn)]
    )
    pieces = np.column_stack([begin, end])
    standing = lines._Standing(begin, end)
    one = draw.uniform(0.0, 1.0, (400, 2))
    other = one + draw.uniform(-0.1, 0.1, (400, 2))
    # some that begin at an end of a piece
    one[:50] = end[:50]
    due = np.array([crosses(a, b, pieces) for a, b in zip(one, other)])
    assert np.array_equal(standing._crossed(one, other), due) and 0.2 < due.mean() < 0.8

    # places of cells, one of them half way between two others but for its last digits
    cells = 0.005 * (np.array([[(217, 53), (189, 49)], [(210, 52), (210, 50)]]) + 0.5)
    alone = lines._Standing(cells[1:, 0], cells[1:, 1])
    digit = np.array([1e-16, -1e-16])
    for begins, ends, crossed in (
        (cells[0, 0], cells[0, 1], True),  # through an end of the piece
        (cells[0, 0] + digit, cells[0, 1] - digit, True),
        (cells[0, 0], cells[1, 0], False),  # to an end of it
        (cells[0, 0], cells[1].mean(axis=0), True),  # to its middle
        (cells[1, 0] + (0.0, 0.01), cells[1, 1] - (0.0, 0.01), True),  # along it
        (cells[1, 1] - (0.0, 0.03), cells[1, 1] - (0.0, 0.01), False),  # beyond it
    ):
        assert alone._crossed(begins[None], ends[None])[0] == crossed, (begins, ends)
        assert crosses(begins, ends, cells[1:].reshape(1, 4)) == crossed

    nothing = lines._Standing(np.zeros((0, 2)), np.zeros((0, 2)))
    square = np.array([(0.0, 0.0), (1.0, 1.0), (0.0, 1.0), (1.0, 0.0)])
    across, up = (square[:1], square[1:2]), (square[2:3], square[3:])
    around = (square[[2, 2]], np.array([(1.0, 0.0), (0.0, 2.0)]))
    ways = [(*across, np.ones(1)), (*up, np.ones(1)), (*around, np.array([1.0, 5.0]))]
    ways += [(*around, np.array([1.0, np.inf])), (one[:0], one[:0], np.zeros(0))]
    # the last but one has a single way, and the last has none
    assert nothing.lay(ways) == [0, -1, 1, -1, -1] and nothing.kept_from_crossing == 3
    # what was laid stands for the next as well
    assert nothing.lay([(*up, np.ones(1))]) == [-1] and nothing.kept_from_crossing == 4

    banks, places = planted()
    line = drawn_lines(((0.2, 0.7), (0.3, 0.7)), ((0.9, 0.2), (0.9, 0.14)))
    line.foot[3] = 150
    held = lines._Standing.of(line, banks, places.links)
    axis = (float(banks.x[150]), float(banks.y[150]))
    for way, crossed in (
        (((0.25, 0.6), (0.25, 0.8)), True),  # a line
        (((0.25, 0.71), (0.25, 0.8)), False),
        (((1.405, 0.0), (1.405, 0.3)), True),  # a vessel
        (((0.803, 1.05), (0.803, 1.2)), True),  # the ring
        (((axis[0] - 0.02, 0.12), (0.92, 0.12)), True),  # a foot
    ):
        ((a, b),) = [np.array(way)]
        assert held._crossed(a[None], b[None])[0] == crossed, way


@pytest.mark.parametrize("longest", (0.03, 0.2))
def test_a_way_is_held_against_every_way_that_was_laid_before_it(longest: float) -> None:
    """Of 500 ways that are asked for one after the other a way is laid if it crosses none of
    those that were laid, wherever they lie, and not otherwise: short ones and long ones, each
    at a place of its own, on tissue on which nothing stands and on tissue with pieces. Counted
    again by holding every way against all."""
    draw = np.random.default_rng(7)
    begin = draw.uniform(-0.4, 0.4, (500, 2))
    turn, long = draw.uniform(0.0, 7.0, 500), longest * draw.random(500)
    end = begin + long[:, None] * np.column_stack([np.cos(turn), np.sin(turn)])
    pieces = np.column_stack([begin[:20] + 0.1, end[:20] + 0.1])
    for standing in (np.zeros((0, 4)), pieces):
        of_the_module = lines._Standing(standing[:, :2], standing[:, 2:])
        asked = [(one[None], other[None], np.ones(1)) for one, other in zip(begin, end)]
        laid_ways = of_the_module.lay(asked)
        held, expected = standing.copy(), []
        for one, other in zip(begin, end):
            free = not len(held) or not crosses(one, other, held)
            expected.append(0 if free else -1)
            if free:
                held = np.vstack([held, [*one, *other]])
        assert laid_ways == expected and 10 < expected.count(-1) < 490
        # and all that were laid stand for whoever asks later
        assert of_the_module.lay([asked[k] for k in range(0, 500, 9)]).count(0) == sum(
            not crosses(begin[k], end[k], held) for k in range(0, 500, 9)
        )


def test_lines_that_are_short_together_go() -> None:
    """Lines that are joined to each other and shorter together than ``shortest`` go, and all
    others stay as they are: counted on the parts of the lines as they are found."""
    banks = banks_of(*ASLANT)
    found = laid(banks, numbers(**AS_FOUND))
    at, a, b, _ = graph_of(found)
    long = np.hypot(*(at[a] - at[b]).T)
    part = parts_of(len(at), a, b)
    together = np.bincount(part[a], weights=long, minlength=len(at))
    stay = together[part[a]] >= 0.1001
    assert 10 < len(np.unique(part[a][~stay])) and stay.sum() > 1000
    kept = laid(banks, numbers(**dict(AS_FOUND, shortest=0.1001)))
    place = list(map(tuple, at.tolist()))
    expected = {
        (min(place[one], place[two]), max(place[one], place[two]))
        for one, two in zip(a[stay].tolist(), b[stay].tolist())
    }
    assert as_pieces(kept) == expected


@pytest.mark.parametrize("longest", (0.0, 0.08))
def test_a_share_of_the_lines_between_two_junctions_is_left_out(longest: float) -> None:
    """``left_out`` of the lines between two junctions or feet go, each by a hash of the least
    name of its pieces, which are named by the cells of 1 um of their middles, but none that
    is longer than ``left_out_most``, where that is not 0; what is left is as it was."""
    banks = banks_of(*ASLANT)
    found = laid(banks, numbers(**AS_FOUND))
    at, a, b, stands = graph_of(found)
    strand, count, _, _, _ = beds.chains(len(at), a, b, stands)
    stream = tissue.STREAMS["line_left_out"]
    middle = 0.5 * (at[a] + at[b])
    name = tissue.hash_u64(BED_KEY, stream, *tissue.cell_names(middle[:, 0], middle[:, 1]))
    least = np.array([name[strand == one].min() for one in range(count)], dtype=np.uint64)
    goes = tissue.hash01(least, stream, 1) < 0.3
    assert 0.2 < goes.mean() < 0.4 and count > 100
    if longest:
        long = np.bincount(strand, weights=np.hypot(*(at[a] - at[b]).T))
        assert (goes & (long > longest)).sum() > 20 and (goes & (long <= longest)).sum() > 20
        goes &= long <= longest
    left = laid(banks, numbers(**dict(AS_FOUND, left_out=0.3, left_out_most=longest)))
    place = list(map(tuple, at.tolist()))
    expected = {
        (min(place[one], place[two]), max(place[one], place[two]))
        for one, two, out in zip(a.tolist(), b.tolist(), goes[strand].tolist())
        if not out
    }
    assert as_pieces(left) == expected
    assert left.counts["left_out"] == int(goes.sum()) and found.counts["left_out"] == 0


def asked_less_and_less(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """From 24 mm per mm^2 at the left border of a box of 3.2 mm to 1.6 at the right one: 1.19
    over 0.13 mm, the greatest distance of the lines of the tests, is 9.2, at x = 2.12."""
    return 24.0 - 7.0 * x


def on_the_right(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return x > 1.8


def test_where_a_bed_thins_out_the_lines_that_lie_too_close_are_left_out() -> None:
    """Lines lie no farther from each other than the greater of ``between``, so where less is
    asked than they hold at that distance they hold too much. Where a bed is told that it thins
    out (``thins``) a line between two junctions goes there with the share by which it lies too
    close: 1 less that distance over the one that the length asked for would have, ``amount``
    over it and uneven by the noise of the distances, in the mean over its pieces. The hash is
    that of the lines that are left out anyway, and how long a line is does not count. What is
    left is as it was; and a bed that is told nothing, or that is asked for more than that
    everywhere, loses no line by it.

    So what stands follows what is asked: of the length that a bed without the rule has, what is
    left goes with the length that is asked for."""
    rule = numbers(**dict(AS_FOUND, uneven=0.3, left_out=0.05, left_out_most=0.06))
    of_all = numbers(**dict(AS_FOUND, uneven=0.3))
    told = dict(length=asked_less_and_less, box=(0.0, 3.2, 0.0, 3.2))
    found = laid(banks_of(), of_all, **told)
    at, a, b, stands = graph_of(found)
    strand, count, _, _, _ = beds.chains(len(at), a, b, stands)
    x, y = (0.5 * (at[a] + at[b])).T
    waves = tissue.waves(
        BED_KEY, tissue.STREAMS["line_patch"], rule.uneven_lengths, component=0
    )
    patch = np.clip(tissue.noise(np.stack([x, y], axis=-1), waves), -2.0, 2.0)
    apart = 1.19 / np.maximum(asked_less_and_less(x, y), 1e-3) * np.exp(0.3 * patch)
    too_close = np.where(on_the_right(x, y), np.maximum(1.0 - 0.130 / apart, 0.0), 0.0)
    share = np.bincount(strand, weights=too_close) / np.bincount(strand)
    stream = tissue.STREAMS["line_left_out"]
    name = tissue.hash_u64(BED_KEY, stream, *tissue.cell_names(x, y))
    least = np.array([name[strand == one].min() for one in range(count)], dtype=np.uint64)
    chance = tissue.hash01(least, stream, 1)
    long = np.bincount(strand, weights=np.hypot(*(at[a] - at[b]).T))
    anyway = (chance < 0.05) & (long <= 0.06)
    goes = anyway | (chance < share)
    assert (goes & ~anyway & (long > 0.06)).sum() > 25 and anyway.sum() > 5

    left = laid(banks_of(), rule, thins=on_the_right, **told)
    place = list(map(tuple, at.tolist()))
    expected = {
        (min(place[one], place[two]), max(place[one], place[two]))
        for one, two, out in zip(a.tolist(), b.tolist(), goes[strand].tolist())
        if not out
    }
    assert as_pieces(left) == expected
    assert left.counts["left_out"] == int(goes.sum())
    for thins in (None, nowhere):
        assert laid(banks_of(), rule, thins=thins, **told).counts["left_out"] == anyway.sum()
    enough = dict(told, length=even(24.0))
    assert digest(laid(banks_of(), rule, thins=everywhere, **enough)) == digest(
        laid(banks_of(), rule, **enough)
    )

    # what is left of the length, by what is asked: all of it at 9.2 mm per mm^2, uneven
    # distances apart, and in proportion less below
    remains = np.bincount(strand, weights=np.hypot(*(at[a] - at[b]).T)) * ~goes
    middle = np.bincount(strand, weights=x) / np.bincount(strand)
    for begins, ends in ((2.1, 2.5), (2.5, 2.9), (2.8, 3.2)):
        some = (middle >= begins) & (middle < ends)
        asked = asked_less_and_less(np.array([0.5 * (begins + ends)]), np.zeros(1))[0]
        assert remains[some].sum() / long[some].sum() == pytest.approx(
            asked / 9.15, abs=0.13
        ), begins


def test_the_lines_are_eased() -> None:
    """In every round a node on which two pieces of lines or more stand goes ``ease`` of the
    way to the middle of its neighbours, all at the same time; an end stays, and so does one
    that stands on a vessel. Counted again node by node for three rounds."""
    banks = banks_of(*ASLANT)
    at, a, b, _ = graph_of(laid(banks, numbers(**AS_FOUND)))
    beside: list[list[int]] = [[] for _ in range(len(at))]
    for one_node, other in zip(a.tolist(), b.tolist()):
        beside[one_node].append(other)
        beside[other].append(one_node)
    expected = at.copy()
    for _ in range(3):
        moved = expected.copy()
        for node, others in enumerate(beside):
            if len(others) > 1:
                moved[node] += 0.35 * (expected[others].mean(axis=0) - expected[node])
        expected = moved
    eased, _, _, _ = graph_of(
        laid(banks, numbers(**dict(AS_FOUND, ease_rounds=3, ease=0.35)))
    )
    np.testing.assert_allclose(eased, expected, rtol=0, atol=1e-12)
    assert np.hypot(*(eased - at).T).max() > 0.001


def test_a_line_has_no_two_short_pieces_after_each_other() -> None:
    """Nodes between two pieces go until no two pieces that follow each other are together as
    short as ``piece``; the others stay where they were, with every junction, every end and
    every foot, and no line is lost."""
    banks = banks_of(*ASLANT)
    at, a, b, stands = graph_of(laid(banks, numbers(**AS_FOUND)))
    thinned, c, d, still = graph_of(laid(banks, numbers(**dict(AS_FOUND, piece=0.0125))))
    before, after = set(map(tuple, at.tolist())), set(map(tuple, thinned.tolist()))
    assert after < before and len(after) < 0.7 * len(before)
    pieces = np.bincount(np.r_[a, b], minlength=len(at))
    held = {tuple(place) for place in at[(pieces != 2) | stands].tolist()}
    assert held <= after and still.sum() == stands.sum()
    long = np.hypot(*(thinned[c] - thinned[d]).T)
    pieces = np.bincount(np.r_[c, d], minlength=len(thinned))
    both = np.bincount(np.r_[c, d], weights=np.r_[long, long], minlength=len(thinned))
    through = (pieces == 2) & ~still
    assert through.sum() > 500 and both[through].min() > 0.0125
    parts = [
        len(np.unique(parts_of(len(x), p, q))) for x, p, q in ((at, a, b), (thinned, c, d))
    ]
    assert parts[0] == parts[1]
    # and so no piece is longer than two that were together short
    assert long.max() <= 0.0125


def test_what_is_left_of_a_line_that_is_thinned_as_far_as_it_may_be() -> None:
    """A line drawn by hand, thinned with no bound on the length of a piece: its ends, its
    junction and a node inside it that stands on a vessel are left, joined as they were."""
    along = tuple((0.003 * step, 0.0) for step in range(7))
    line = drawn_lines(along, (along[4], (0.012, 0.004), (0.012, 0.008)))
    line.foot[2] = 5
    lines._thinned(line, BED_KEY, 1.0)
    place = list(zip(line.x.tolist(), line.y.tolist()))
    end, foot, junction, other = (along[node] for node in (0, 2, 4, 6))
    assert set(place) == {end, foot, junction, other, (0.012, 0.008)}
    assert {frozenset((place[a], place[b])) for a, b in zip(line.a, line.b)} == {
        frozenset((end, foot)),
        frozenset((foot, junction)),
        frozenset((junction, other)),
        frozenset((junction, (0.012, 0.008))),
    }
    assert line.foot[place.index(foot)] == 5 and (line.foot >= 0).sum() == 1


##############################################
# The ways to the feet of the veins          #
##############################################

# A crown of a collecting venule, two straight branches on one foot, and the numbers of ways
# with which a line begins where 0.0009 mm^2 of the bed have come together and what lies more
# than half a mm from both branches drains nowhere. The box holds much of both. With them every
# line keeps to its way however far the foot is; with the second numbers it does so within
# 0.08 to 0.13 mm of the foot alone.
FOOT: Point = (0.4, 0.4)
CROWN = (
    Vessel(VEIN, 0.006, FOOT, (0.52, 0.46)),
    Vessel(VEIN, 0.006, FOOT, (0.30, 0.31)),
)
WAYS = downhill.Rule(
    **dict(from_mm2=0.0009, road=0.7, reach=0.5, weak=0.0, weak_mm=(0.3, 1.2), edge_mm=0.1),
    **dict(around=0.75, around_edge=0.45, around_edge_mm=0.25),
    **dict(from_edge=2.5, from_edge_mm=0.30, hold_mm=(0.03, 0.30), hold_over_mm=0.10),
    **dict(free=0.0, free_deg=35.0, free_lengths=(0.14, 0.45)),
)
LET_GO = dataclasses.replace(
    WAYS,
    hold_mm=(0.08, 0.08),
    hold_over_mm=0.05,
    free=1.0,
    free_deg=20.0,
    free_lengths=(0.2, 0.4),
)
A_LONG_BOX: Box = (0.0, 2.4, 0.0, 0.8)


def about_the_foot(bed: beds.Bed) -> dict[str, Any]:
    """What a bed holds within 0.38 mm of the foot: how many pieces cross three circles about
    it, how many parts, junctions, rings and ends that stand on nothing there are, and which
    share of the parts stands on a branch."""
    at, a, b, stands = graph_of(bed)
    off = np.hypot(*(at - FOOT).T)
    within = (off[a] < 0.38) & (off[b] < 0.38)
    a, b = a[within], b[within]
    pieces = np.bincount(np.r_[a, b], minlength=len(at))
    part = parts_of(len(at), a, b)
    held = np.unique(part[pieces > 0])
    on_a_branch = np.bincount(part[stands & (pieces > 0)], minlength=len(at))[held]
    return {
        "across": [
            int(((off[a] < far) != (off[b] < far)).sum()) for far in (0.10, 0.20, 0.30)
        ],
        "parts": len(held),
        "junctions": int((pieces > 2).sum()),
        "rings": len(a) - int((pieces > 0).sum()) + len(held),
        "open_ends": int(((pieces == 1) & ~stands & (off < 0.37)).sum()),
        "on_a_branch": float((on_a_branch >= 1).mean()),
    }


def test_where_no_vein_is_near_a_line_is_a_ridge_whatever_ways_are_told() -> None:
    """A bed is that of the ridges, bit for bit, where it is told of no ways, or of ways of which
    none is a line (``from_mm2`` 0), or where the branches are those of an artery. With ways it
    is another one about the crown of a vein, and from 1.0 mm beyond the branches of that crown
    on, twice as far as it reaches, it is that of the ridges again, piece for piece."""
    banks, rule = banks_of(*CROWN), numbers()
    given = dict(rule=rule, box=A_LONG_BOX)
    on_ridges = laid(banks, **given)
    none_is_a_line = dataclasses.replace(WAYS, from_mm2=0.0)
    assert digest(laid(banks, **given, ways=none_is_a_line)) == digest(on_ridges)
    of_an_artery = banks_of(*(dataclasses.replace(one, kind=ARTERY) for one in CROWN))
    with_ways, without = (laid(of_an_artery, **given, ways=ways) for ways in (WAYS, None))
    assert digest(with_ways) == digest(without) != digest(on_ridges)

    def beyond(bed: beds.Bed, x: float) -> Pieces:
        return {(one, other) for one, other in as_pieces(bed) if min(one[0], other[0]) > x}

    drained = laid(banks, **given, ways=WAYS)
    near, far = ((beyond(drained, x), beyond(on_ridges, x)) for x in (0.0, 1.52))
    assert len(near[0] & near[1]) < 0.7 * len(near[1])
    assert far[0] == far[1] and len(far[0]) > 100


def test_the_lines_of_a_bed_that_drains_run_to_the_foot_and_join() -> None:
    """Between 0.15 and 0.38 mm from a foot the lines that are ways run towards it, where those
    that are ridges run anywhere. They join on the way: the nearer to the foot, the fewer they
    are, and what is found about it is a few small trees and not many pieces. Nearly each of
    these stands on a branch, and none holds a ring but where two ways ran so near to each other
    that they were taken for one."""
    rule = numbers(**AS_FOUND, wander_deg=0.0, wiggle_deg=0.0, beyond_uneven=0.0)
    towards, held = [], []
    for ways in (None, WAYS):
        bed = laid(banks_of(*CROWN), rule, ways=ways)
        found = lines_of(bed)
        x, y = found.x - FOOT[0], found.y - FOOT[1]
        away = np.hypot(x, y)
        some = (away > 0.15) & (away < 0.38)
        cosine = np.abs(x * found.way_x + y * found.way_y)[some] / away[some]
        towards.append(cosine.sum() / found.long[some].sum())
        held.append(about_the_foot(bed))
    ridges, drained = held
    assert towards[0] < 0.7 and towards[1] > 0.85
    near, half_way, far = drained["across"]
    assert far > 1.3 * half_way > 1.5 * near > 20 and drained["on_a_branch"] > 0.8
    assert drained["parts"] < 0.2 * ridges["parts"]
    assert drained["junctions"] > 5 * ridges["junctions"] and drained["rings"] <= 3
    assert drained["open_ends"] < 0.3 * ridges["open_ends"]


def test_the_lines_that_no_foot_holds_run_as_they_would_without_ways() -> None:
    """A foot holds the lines about it: there they run towards it as they do where every line
    keeps to its way. Farther out they do so little more than the lines of a bed without ways:
    of what the ways add more than 0.7 is gone. They join on the way to the foot all the same,
    as often as lines do that keep to their ways, where ridges hardly join; few of them close to
    a ring, and more of them end in the open than of those that keep to their ways."""
    rule = numbers(**AS_FOUND, wander_deg=0.0, wiggle_deg=0.0, beyond_uneven=0.0)
    towards, counted = [], []
    for ways in (None, WAYS, LET_GO):
        bed = laid(banks_of(*CROWN), rule, ways=ways)
        found = lines_of(bed)
        x, y = found.x - FOOT[0], found.y - FOOT[1]
        away = np.hypot(x, y)
        cosine = np.abs(x * found.way_x + y * found.way_y) / away
        some = [(away > low) & (away < high) for low, high in ((0.03, 0.08), (0.2, 0.38))]
        towards.append([cosine[one].sum() / found.long[one].sum() for one in some])
        counted.append(about_the_foot(bed))
    of_ridges, held, let_go = towards
    assert min(held) > 0.85 and let_go[0] > 0.85
    assert held[1] - let_go[1] > 0.7 * (held[1] - of_ridges[1]) > 0.1
    ridges, ways_kept, ways_left = counted
    assert ways_left["junctions"] > 0.8 * ways_kept["junctions"] > 4 * ridges["junctions"]
    assert ways_left["rings"] <= 10
    assert ways_kept["open_ends"] < ways_left["open_ends"] < 0.5 * ridges["open_ends"]


def test_what_the_lines_are_told_that_no_foot_holds(monkeypatch: pytest.MonkeyPatch) -> None:
    """How far a foot holds the lines follows from a number of its own, a hash of its 1 um cell,
    whichever branches it has; and the direction that a line takes beyond that is the one that it
    has without ways, with what it strays from that and with ``free_deg`` of a noise of its own.
    What comes of the two is the direction in which the noise is filtered and a way is asked for.
    """
    asked: dict[str, tuple[Any, ...]] = {}
    for module, name in (
        (downhill, "towards_the_feet"),
        (downhill, "out_of_hold"),
        (downhill, "let_go"),
        (downhill, "streams"),
        (lines, "_heights"),
    ):

        def heard(*given: Any, _name: str = name, _of: Any = getattr(module, name)) -> Any:
            asked[_name] = (*given, _of(*given))
            return asked[_name][-1]

        monkeypatch.setattr(module, name, heard)
    other_foot = Vessel(VEIN, 0.006, (0.7005, 0.3005), (0.7005, 0.42))
    banks, rule = banks_of(CROWN[0], other_foot, CROWN[1]), numbers(**AS_FOUND)
    laid(banks, rule)
    without = asked["_heights"][2]
    laid(banks, rule, ways=WAYS)
    assert "out_of_hold" not in asked and "let_go" not in asked
    kept = asked["_heights"][2]
    laid(banks, rule, ways=LET_GO)

    at_x, at_y, foot_x, foot_y, of_foot, ways, out = asked["out_of_hold"]
    feet = np.array([FOOT, other_foot.root, FOOT])
    assert ways is LET_GO and np.array_equal(np.column_stack([foot_x, foot_y]), feet)
    cells = tissue.cell_names(feet[:, 0], feet[:, 1])
    due = tissue.hash01(BED_KEY, tissue.STREAMS["way_hold"], *cells)
    assert np.array_equal(of_foot, due) and of_foot[0] == of_foot[2] != of_foot[1]
    flow, angle, free, of_hold, ways, turned = asked["let_go"]
    assert flow is asked["towards_the_feet"][-1] and of_hold is out and ways is LET_GO
    assert np.array_equal(angle, kept)
    more = math.radians(20.0) * noise_there("way_free", (0.2, 0.4), at_x, at_y)
    np.testing.assert_allclose(free, without + more, rtol=0, atol=1e-12)
    assert asked["_heights"][2] is turned and asked["streams"][1] is turned
    held = np.hypot(at_x - FOOT[0], at_y - FOOT[1]) < 0.08
    assert held.any() and np.allclose(
        turned[held & flow.runs], np.angle(np.exp(1j * kept))[held & flow.runs]
    )
    assert not np.allclose(turned[~held], kept[~held])


def test_a_line_that_is_a_way_stands_on_the_branch_at_which_it_ends() -> None:
    """A way goes on until it is as near to a branch as a line has to be to stand on it, and that
    is nearer the finer the branch is. So hardly one line ends in the open within 0.03 mm of a
    branch, on crowns of branches 9 um wide and on the same of 6 um, and about as many lines
    stand on the one as on the other, at two places of the tissue together."""
    feet, stand = ((0.30, 0.30), (0.75, 0.50), (1.25, 0.30)), []
    turns = [(k, k + turn) for k in range(3) for turn in (0.5, 2.4, 4.6)]
    rule = numbers(**AS_FOUND, wander_deg=0.0, wiggle_deg=0.0)
    for radius, of_x in itertools.product((0.0045, 0.0030), (0.0, 1.6)):
        crowns = []
        for k, turn in turns:
            foot = feet[k][0] + of_x, feet[k][1]
            tip = foot[0] + 0.13 * math.cos(turn), foot[1] + 0.13 * math.sin(turn)
            crowns.append(Vessel(VEIN, radius, foot, tip))
        banks = banks_of(*crowns)
        bed = laid(banks, rule, box=(of_x, of_x + 1.6, 0.0, 0.8), ways=WAYS)
        at, a, b, stands = graph_of(bed)
        in_the_open = (np.bincount(np.r_[a, b], minlength=len(at)) == 1) & ~stands
        off = np.hypot(*(at[in_the_open][:, None] - np.column_stack([banks.x, banks.y])).T)
        assert (off.min(axis=0) < 0.03).sum() <= 2
        stand.append(int(stands.sum()))
    assert min(stand) > 25 and sum(stand[2:]) > 0.8 * sum(stand[:2])


def test_a_crown_beyond_the_box_draws_lines_as_one_inside_it() -> None:
    """A foot whose branches the box does not hold can be told beside the banks: its lines are
    those that the same branches give as banks, piece for piece, and others than without it. Of
    what is told so an artery says nothing of a way."""
    beside = banks_of(Vessel(ARTERY, 0.012, (0.2, -0.1), (0.2, 0.9)))
    crown = (Vessel(VEIN, 0.006, (0.90, 0.40), (0.99, 0.52)),)
    given = dict(rule=numbers(), box=(0.0, 0.8, 0.0, 0.8), ways=WAYS)
    nothing = as_pieces(laid(beside, **given))
    told = as_pieces(laid(beside, **given, beyond=banks_of(*crown)))
    assert told == as_pieces(laid(beside.and_those(banks_of(*crown)), **given))
    assert len(told - nothing) > 0.3 * len(told)
    of_an_artery = banks_of(*(dataclasses.replace(one, kind=ARTERY) for one in crown))
    assert as_pieces(laid(beside, **given, beyond=of_an_artery)) == nothing


def test_what_a_bed_that_drains_asks_of_its_ways(monkeypatch: pytest.MonkeyPatch) -> None:
    """The steps of a bed with ways, held at what each hands to the next. The flow is asked for
    the cells of the lattice, with the nodes of the veins of the bed and those beyond it, each
    with its parent, with the inner edge and with the numbers of the ways. Where the bed has a
    direction in which it drains, the lines have that and what they stray from it; there the
    noise is filtered along it by ``steer`` itself, beside a wall and the inner edge as well.
    Elsewhere both are those of a bed without ways. A way is asked for with that direction and
    that noise, with how far every cell lies outside the inner edge, and may run where a line
    may stand outside it; and where a branch lies within reach the lines are cells of a way,
    and elsewhere of a ridge."""
    asked: dict[str, tuple[Any, ...]] = {}

    def heard(module: Any, name: str) -> None:
        of_the_module = getattr(module, name)

        def step(*given: Any) -> Any:
            asked[name] = (*given, of_the_module(*given))
            return asked[name][-1]

        monkeypatch.setattr(module, name, step)

    heard(downhill, "towards_the_feet")
    heard(downhill, "streams")
    heard(lines, "_heights")

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x - 1.1, y - 0.4) - 0.2

    def left_of_a_line(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return x < 1.5

    artery = Vessel(ARTERY, 0.012, (-0.3, 0.7), (1.9, 0.7))
    inside = banks_of(CROWN[0], artery, CROWN[1])
    far = banks_of(artery, Vessel(VEIN, 0.006, (0.1, 1.0), (0.2, 0.9)))
    rule = numbers(**AS_FOUND, beyond_uneven=0.0)
    given = dict(outside=outside, stands=left_of_a_line, beyond=far)
    laid(inside, rule, **given)
    without = {name: value for name, value in asked.items()}
    assert set(without) == {"_heights"}
    bed = laid(inside, rule, **given, ways=WAYS)

    side, first, shape, x, y, parent, edge, ways, flow = asked["towards_the_feet"]
    assert (side, first, shape) == (CELL, (0, 0), (320, 160)) and ways is WAYS
    veins = [banks_of(CROWN[0]), banks_of(CROWN[1]), banks_of(Vessel(VEIN, *far_vein(far)))]
    assert np.array_equal(x, np.concatenate([one.x for one in veins]))
    assert np.array_equal(y, np.concatenate([one.y for one in veins]))
    before = np.cumsum([0] + [len(one.x) for one in veins])
    due = [np.where(one.parent < 0, -1, one.parent + k) for one, k in zip(veins, before)]
    assert np.array_equal(parent, np.concatenate(due))
    at = np.array([0.3, 1.1]), np.array([0.2, 0.4])
    assert np.array_equal(edge(*at), outside(*at))

    grid_x, grid_y = np.meshgrid(
        CELL * (np.arange(320) + 0.5), CELL * (np.arange(160) + 0.5), indexing="ij"
    )
    strays = math.radians(9.14) * noise_there("line_wander", (0.50, 1.10), grid_x, grid_y)
    strays += math.radians(6.87) * noise_there("line_wiggle", (0.10, 0.22), grid_x, grid_y)
    _, _, angle, between, steer, _, height = asked["_heights"]
    _, _, other_angle, other_between, other_steer, _, _ = without["_heights"]
    assert flow.runs.any() and not flow.runs.all() and flow.drains.any()
    np.testing.assert_allclose(
        (angle - strays)[flow.runs], flow.angle[flow.runs], rtol=0, atol=1e-12
    )
    assert np.array_equal(angle[~flow.runs], other_angle[~flow.runs])
    assert (steer[flow.runs] == rule.steer).all()
    assert np.array_equal(steer[~flow.runs], other_steer[~flow.runs])
    assert not np.allclose(other_steer[flow.runs], rule.steer)
    assert np.array_equal(between, other_between)

    of_flow, of_angle, of_height, allowed, of_side, of_ways, off, way = asked["streams"]
    assert of_flow is flow and of_ways is WAYS and of_side == CELL
    np.testing.assert_allclose(off, outside(grid_x, grid_y), rtol=0, atol=1e-12)
    assert np.array_equal(of_angle, angle) and np.array_equal(of_height, height)
    may = left_of_a_line(grid_x, grid_y) & (outside(grid_x, grid_y) > 0.0)
    assert np.array_equal(allowed, may)
    ridge = (height > rule.level) & may
    line = skeletonize(np.where(flow.drains, way, ridge))
    nodes = ~bed.of_place
    i, j = (np.rint(v[nodes] / CELL - 0.5).astype(int) for v in (bed.x, bed.y))
    assert line[i, j].all() and nodes.sum() > 0.85 * line.sum()
    # and neither the ways alone nor the ridges alone are these lines
    assert not skeletonize(way)[i, j].all() and not skeletonize(ridge)[i, j].all()


def far_vein(banks: lines.Banks) -> tuple[float, Point, Point]:
    """The radius, the root and the tip of the last vessel of some banks."""
    root = int(np.flatnonzero(banks.parent < 0)[-1])
    ends = [(float(banks.x[k]), float(banks.y[k])) for k in (root, -1)]
    return float(banks.radius[root]), ends[0], ends[1]


##############################################
# Where a line goes at its end               #
##############################################


def goes_on_to(
    at: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    end: int,
    reach: float,
    behind: float,
    aside: float,
    standing: np.ndarray,
) -> tuple[int, bool]:
    """The node to which the line of an end goes on: of the nodes of other lines within
    ``reach`` the one that costs least, its distance and ``aside`` of it more where it lies
    square to the line, less the farther it lies ahead (the cosine between the way to it and
    the line), none that lies farther behind than ``behind`` and none behind one of the pieces
    that are ``standing``. -1 where there is none; and whether one that costs less lies
    behind such a piece."""
    strand, _, _, _, _ = beds.chains(len(at), a, b)
    of_node: list[set[int]] = [set() for _ in range(len(at))]
    for nodes in (a, b):
        for node, one_strand in zip(nodes.tolist(), strand.tolist()):
            of_node[node].add(one_strand)
    (own,) = of_node[end]
    (piece,) = np.flatnonzero((a == end) | (b == end))
    head = at[end] - at[b[piece] if a[piece] == end else a[piece]]
    head = head / np.hypot(*head)
    way = at - at[end]
    far = np.hypot(way[:, 0], way[:, 1])
    others = np.array([own not in strands for strands in of_node]) & (far <= reach)
    ahead = (way @ head) / np.maximum(far, 1e-9)
    cost = np.where(others & (ahead >= behind), far * (1.0 + aside * (1.0 - ahead)), np.inf)
    return first_free(np.broadcast_to(at[end], at.shape), at, cost, standing)


def test_an_end_in_the_open_goes_on_to_a_line_ahead_of_it() -> None:
    """Above a bed an end goes on with the chance ``join_share``, which is a hash of its
    place, to the nearest line within ``join_mm`` ahead of it, one straight ahead before one
    aside, and to none for which its way would cross a vessel, a line or the way of an end
    before it. Counted again for every end, by the lines as they are found: the pieces that
    are added are these, and nothing else changes. Two ends that go on to each other are
    joined by one piece."""
    twigs = [Vessel(VEIN, 0.003, (x, 0.60), (x + 0.02, 0.24)) for x in (0.31, 0.72, 1.27)]
    banks = banks_of(*ASLANT, *twigs)
    before = laid(banks, numbers(**AS_FOUND))
    at, a, b, stands = graph_of(before)
    ends = np.flatnonzero((np.bincount(np.r_[a, b], minlength=len(at)) == 1) & ~stands)
    chance = tissue.hash01(
        BED_KEY, tissue.STREAMS["line_join"], *tissue.cell_names(*at[ends].T)
    )
    place = list(map(tuple, at.tolist()))
    joined = laid(banks, numbers(**dict(AS_FOUND, join_mm=0.09, join_share=0.8)))
    expected: Pieces = set()
    standing, kept_from_it = standing_in(before, banks), 0
    for end, draw in zip(ends.tolist(), chance.tolist()):
        if draw >= 0.8:
            continue
        to, crosses_one = goes_on_to(at, a, b, end, 0.09, 0.2, 0.6, standing)
        kept_from_it += crosses_one
        if to >= 0:
            expected.add((min(place[end], place[to]), max(place[end], place[to])))
            standing = np.vstack([standing, [*place[end], *place[to]]])
    assert as_pieces(joined) == as_pieces(before) | expected
    assert len(ends) > 200 and 50 < len(expected) <= joined.counts["joined_ahead"]
    assert joined.counts["kept_from_crossing"] == kept_from_it > 5


def test_an_end_goes_on_to_no_node_of_its_own_line() -> None:
    """Lines drawn by hand, asked of the step that lets their ends go on. The end of one that
    winds back has its own line 0.02 mm ahead of it and another line beyond that: it goes on
    to neither, for the way to the other crosses its own. Where its own line does not come so
    far it goes on to the other. And two ends that point at each other go on to each other, by
    one piece."""
    winds = ((0.0, 0.0), (0.03, 0.0), (0.06, 0.0), (0.06, 0.03), (0.03, 0.03), (0.03, 0.02))
    beyond = ((-0.2, -0.02), (0.028, -0.02), (0.3, -0.02))
    rule = numbers(join_mm=0.05, join_share=1.0)
    from_above = ((0.0, 0.06), *winds[-2:])
    for ways, count, kept_from_it, joined in (
        ((winds, beyond), 0, 1, set()),
        ((from_above, beyond), 1, 0, {winds[-1], beyond[1]}),
        (
            (((-0.1, 0.0), (-0.01, 0.0)), ((0.01, 0.0), (0.1, 0.0))),
            2,
            0,
            {(-0.01, 0), (0.01, 0)},
        ),
    ):
        line = drawn_lines(*ways)
        standing, before = lines._Standing.of(line, banks_of(), NO_LINKS), len(line.a)
        below = np.ones(len(line.x), bool)
        assert lines._ends_go_on(line, standing, BED_KEY, below, rule) == count
        assert standing.kept_from_crossing == kept_from_it
        assert len(line.a) == before + bool(joined)
        added = np.r_[line.a[before:], line.b[before:]]
        assert set(zip(line.x[added].tolist(), line.y[added].tolist())) == joined


def test_where_no_bed_lies_below_every_end_goes_on() -> None:
    """In tissue without a bed below every end goes on, whatever its chance, to a line within
    ``rung_mm`` where that is farther than ``join_mm``, and to one a little behind it as well;
    a way square to its own costs it ``rung_aside`` of its length more, and so it goes rather
    straight on. Beside it, where a bed lies below, only those go on that would anyway. None
    of these ends leaves the plane. With ``rung_mm`` 0 they stay where they are."""
    banks = banks_of(*ASLANT)

    def below(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return x < 0.8

    before = laid(banks, numbers(**AS_FOUND), can_dive=below)
    at, a, b, stands = graph_of(before)
    ends = np.flatnonzero((np.bincount(np.r_[a, b], minlength=len(at)) == 1) & ~stands)
    rule = numbers(**dict(AS_FOUND, join_mm=0.03, join_share=0.0, rung_mm=0.08))
    joined = laid(banks, rule, can_dive=below)
    place = list(map(tuple, at.tolist()))
    expected: Pieces = set()
    standing, lonely = standing_in(before, banks), 0
    for end in ends[at[ends][:, 0] >= 0.8].tolist():
        to, _ = goes_on_to(at, a, b, end, 0.08, -0.2, rule.rung_aside, standing)
        lonely += to < 0
        if to >= 0:
            expected.add((min(place[end], place[to]), max(place[end], place[to])))
            standing = np.vstack([standing, [*place[end], *place[to]]])
    added = as_pieces(joined) - as_pieces(before)
    assert expected <= added and as_pieces(before) <= as_pieces(joined)
    # what is added beside them are ties of lines on one kind of vessel
    assert len(added - expected) <= joined.counts["tied_to_others"] < 0.2 * len(expected)
    assert len(expected) > 80 and lonely < 5
    dives = joined.dives["x"].to_numpy()
    assert dives.max() < 0.8 and (before.dives["x"].to_numpy() < 0.8).all()
    # an end to which another one went on is none any more
    touched = {node for piece in added for node in piece}
    left = sum(tuple(place) not in touched for place in at[ends].tolist())
    assert joined.counts["ends_in_the_open"] == left > 100
    stay = laid(banks, dataclasses.replace(rule, rung_mm=0.0), can_dive=below)
    assert as_pieces(stay) == as_pieces(before)


##############################################
# Lines on vessels of one kind alone         #
##############################################


def kinds_of_the_parts(
    bed: beds.Bed, banks: lines.Banks
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The part of every node of the lines (its least node), the length of the lines of
    every part, and by part whether it stands on neither kind, on an artery and on a vein:
    a row for each of the types 0, 1 and 2."""
    at, a, b, _ = graph_of(bed)
    nodes = np.flatnonzero(~bed.of_place)
    part = parts_of(len(at), a, b)
    long = np.bincount(part[a], weights=np.hypot(*(at[a] - at[b]).T), minlength=len(at))
    feet, bank = feet_of(bed)
    stands_on = np.zeros((3, len(at)), dtype=bool)
    stands_on[banks.vtype[bank], part[np.searchsorted(nodes, feet)]] = True
    return part, long, stands_on


def test_lines_on_one_kind_of_vessel_leave_the_plane() -> None:
    """Above a bed, lines that are joined to each other and stand on arteries alone, or on
    veins alone, leave the plane: at their ends in the open and, where those are fewer than
    one in ``dive_every`` mm of them, at nodes inside as well, at one at the least. These are
    the nodes that lie farthest from the walls, among those that lie about as far (to 4 um)
    the one of the least hash, none within 0.4 of ``dive_every`` of another. Lines that stand
    on both kinds leave at their ends alone. Counted again for every part."""
    banks = banks_of(*ASLANT)
    rule = numbers(**dict(STRICT, dive_every=0.09))
    bed = laid(banks, rule)
    part, long, stands_on = kinds_of_the_parts(bed, banks)
    nodes = np.flatnonzero(~bed.of_place)
    at = np.column_stack([bed.x[nodes], bed.y[nodes]])
    leaves = np.searchsorted(nodes, bed.dives["node"].to_numpy())
    ends, inside = np.split(leaves, [bed.counts["ends_in_the_open"]])
    found = lines_of(bed)
    a, b = np.searchsorted(nodes, found.a), np.searchsorted(nodes, found.b)
    pieces = np.bincount(np.r_[a, b], minlength=len(nodes))
    beyond, _ = beyond_the_walls(banks, at[:, 0], at[:, 1])
    far = np.rint(np.minimum(beyond, 0.2) / 0.004).tolist()
    rank = tissue.hash01(
        BED_KEY, tissue.STREAMS["line_rank"], *tissue.cell_names(at[:, 0], at[:, 1]), 1
    ).tolist()
    expected: set[int] = set()
    of_one_kind, by_the_length = 0, 0
    for one_part in np.unique(part).tolist():
        if stands_on[ARTERY, one_part] == stands_on[VEIN, one_part]:
            continue
        of_one_kind += 1
        wanted = max(1, int(np.rint(long[one_part] / rule.dive_every)))
        by_the_length += wanted > 1
        wanted -= int((part[ends] == one_part).sum())
        members = np.flatnonzero((part == one_part) & (pieces >= 2)).tolist()
        taken: list[int] = []
        for node in sorted(members, key=lambda node: (-far[node], rank[node])):
            if len(taken) >= wanted:
                break
            away = [math.hypot(*(at[node] - at[other])) for other in taken]
            if min(away, default=1.0) > 0.4 * rule.dive_every:
                taken.append(node)
        expected |= set(taken)
        assert taken or (part[ends] == one_part).any()
    assert set(inside.tolist()) == expected and len(expected) > 40
    assert of_one_kind > 20 and by_the_length > 5
    assert (pieces[ends] == 1).all()
    assert bed.counts["left_from_one_sided_lines"] == len(expected)
    assert bed.counts["left_the_plane"] == len(bed.dives) == len(ends) + len(inside)
    # with 0 they leave at their ends in the open alone, whatever they stand on
    of_the_ends = laid(banks, numbers(**dict(STRICT, dive_every=0.0)))
    assert as_pieces(of_the_ends) == as_pieces(bed)
    assert of_the_ends.counts["left_from_one_sided_lines"] == 0
    assert of_the_ends.dives.equals(bed.dives[: len(ends)])


def ties_that_are_due(
    at: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    feet: np.ndarray,
    bank: np.ndarray,
    banks: lines.Banks,
    rule: lines.Rule,
    standing: np.ndarray,
) -> tuple[set[Any], int]:
    """The ties of the lines with the pieces from ``a`` to ``b`` that stand with ``feet`` on
    the banks ``bank``: for every part that stands on arteries alone or on veins alone the
    way from one of its nodes to the axis of a vessel that is not of that kind, or to a node
    of lines that stand on both kinds, that is no longer than ``rung_mm``, crosses none of the
    pieces that are ``standing`` nor a tie of a part before it, and costs least: its length,
    and ``rung_aside`` of it more where it is square to the line on which it begins, and again
    where it is to the one at which it ends. A tie to an axis is a pair (node, bank), one to a
    line the two nodes. And how many parts have none."""
    # the direction of the lines at a node, the mean of the doubled angles of its pieces; of
    # two pieces square to each other that is what the rounding of these angles leaves
    angle = np.arctan2(at[b, 1] - at[a, 1], at[b, 0] - at[a, 0])
    doubled = np.zeros(len(at), dtype=complex)
    for nodes in (a, b):
        np.add.at(doubled, nodes, np.exp(2j * angle))
    along = np.exp(0.5j * np.angle(doubled))

    def ways_of(
        members: np.ndarray, others: np.ndarray, line: np.ndarray | None = None
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The ways from some nodes to other places, where these are nodes of lines with the
        directions ``line``: the node and the number of the other place of each, and what it
        costs."""
        away = np.hypot(*(others[None] - at[members, None]).transpose(2, 0, 1))
        node, place = np.nonzero(away <= rule.rung_mm)
        node = members[node]
        to = (others[place] - at[node]) @ np.array([1.0, 1j])
        off = 1.0 - np.abs((np.conj(along[node]) * to).real) / np.abs(to)
        if line is not None:
            off = off + 1.0 - np.abs((np.conj(line[place]) * to).real) / np.abs(to)
        return node, place, np.abs(to) * (1.0 + rule.rung_aside * off)

    part = parts_of(len(at), a, b)
    stands_on = np.zeros((3, len(at)), dtype=bool)
    stands_on[banks.vtype[bank], part[feet]] = True
    whole = np.flatnonzero((stands_on[ARTERY] & stands_on[VEIN])[part])
    due: set[Any] = set()
    to_nothing = 0
    for one_part in np.unique(part).tolist():
        if stands_on[ARTERY, one_part] == stands_on[VEIN, one_part]:
            continue
        own = ARTERY if stands_on[ARTERY, one_part] else VEIN
        members = np.flatnonzero(part == one_part)
        other = np.flatnonzero(banks.vtype != own)
        axes = np.column_stack([banks.x[other], banks.y[other]])
        to_an_axis = ways_of(members, axes)
        to_a_line = ways_of(members, at[whole], along[whole])
        ends = np.vstack([axes[to_an_axis[1]], at[whole][to_a_line[1]]])
        node, there, cost = (np.r_[one, more] for one, more in zip(to_an_axis, to_a_line))
        way, _ = first_free(at[node], ends, cost, standing)
        if way < 0:
            to_nothing += 1
            continue
        standing = np.vstack([standing, np.r_[at[node[way]], ends[way]]])
        if way < len(to_an_axis[0]):
            due.add((int(node[way]), int(other[there[way]])))
        else:
            due.add(frozenset((int(node[way]), int(whole[there[way]]))))
    return due, to_nothing


@pytest.mark.parametrize("asked, level, seed", ((30.0, 0.6, 2), (6.0, 1.0, 5)))
def test_lines_on_one_kind_of_vessel_are_tied_where_no_bed_lies_below(
    asked: float, level: float, seed: int
) -> None:
    """Where no bed lies below, lines that are joined to each other and stand on arteries
    alone, or on veins alone, are tied once: from a node of theirs to a vessel of the other
    kind or to lines that stand on both, by a piece no longer than ``rung_mm`` that runs
    rather along the lines than square to them (``rung_aside``) and crosses nothing; where
    there is none they stay as they are, as those beyond the two vessels do. Counted again
    for every part (``ties_that_are_due``) of a dense bed and of a sparse one whose ends stay
    in the open. With ``rung_mm`` 0 no part is tied and everything else is the same: the ties
    are what is laid last. Nothing leaves the plane, and beside an artery alone nothing can
    be tied."""
    banks = banks_of(*ASLANT)
    rule = numbers(**dict(STRICT, steer=60.0, level=level, join_mm=0.0, rung_mm=0.2))
    told = dict(asked=asked, can_dive=nowhere, key=tissue.seed_key(seed))
    bed = laid(banks, rule, **told)
    before = laid(banks, dataclasses.replace(rule, rung_mm=0.0), **told)
    for one in (bed, before):
        assert len(one.dives) == one.counts["left_the_plane"] == 0
    at, a, b, _ = graph_of(before)
    nodes = np.flatnonzero(~before.of_place)
    feet, bank = feet_of(before)
    feet = np.searchsorted(nodes, feet)
    due, to_nothing = ties_that_are_due(
        at, a, b, feet, bank, banks, rule, standing_in(before, banks)
    )

    with_ties, ours, theirs, _ = graph_of(bed)
    assert np.array_equal(with_ties, at)
    # the way of the blood through a piece can be another one with the ties
    first = np.sort(np.stack([ours, theirs])[:, : len(a)], axis=0)
    assert np.array_equal(first, np.sort(np.stack([a, b]), axis=0))
    ties: set[Any] = set(
        map(frozenset, zip(ours[len(a) :].tolist(), theirs[len(a) :].tolist()))
    )
    stand, on = feet_of(bed)
    stand = np.searchsorted(np.flatnonzero(~bed.of_place), stand)
    assert np.array_equal(stand[: len(feet)], feet) and np.array_equal(on[: len(bank)], bank)
    ties |= set(zip(stand[len(feet) :].tolist(), on[len(bank) :].tolist()))
    assert ties == due
    # to vessels and to lines, and past what lies across the shortest way
    to_a_vessel = {tie for tie in ties if isinstance(tie, tuple)}
    assert len(to_a_vessel) > 2 and len(ties - to_a_vessel) > 2
    assert bed.counts["tied_to_others"] == len(ties) and before.counts["tied_to_others"] == 0
    assert bed.counts["kept_from_crossing"] > 10 and before.counts["kept_from_crossing"] == 0

    part, _, stands_on = kinds_of_the_parts(bed, banks)
    parts = np.unique(part)
    assert (stands_on[ARTERY, parts] ^ stands_on[VEIN, parts]).sum() == to_nothing > 3
    alone = laid(banks_of(ASLANT[0]), rule, **told)
    assert alone.counts["tied_to_others"] == len(alone.dives) == 0 < alone.counts["feet"]


def test_a_tie_runs_along_the_lines_rather_than_square_to_them() -> None:
    """A line of 0.1 mm that runs along x and stands on an artery with its left end, asked of
    the step that ties such lines. Another vessel lies 0.12 mm ahead of its right end and one
    more 0.08 mm beside its middle, veins or vessels that are neither. With ``rung_aside`` 0
    the tie is the shortest, from the middle to the one beside it; one that is square to the
    line may cost up to half of its length more until that changes, and then it runs on from
    the end. Where a vessel lies across the way beside it runs on from the end as well, and
    where one lies across every way there is no tie; nor does one lead to a vessel on which no
    line can stand. A line that stands on a vessel that is neither as well has no tie, and
    neither has one of which a single node lies above a bed."""
    x = np.linspace(0.0, 0.1, 9)
    line = lines._Lines(x, np.zeros(9), np.arange(8), np.arange(1, 9), np.full(9, -1))
    foot, ahead, beside, ring = range(4)
    on_an_artery = np.where(x == 0.0, foot, -1)
    on_a_ring_too = np.where(x == 0.025, ring, on_an_artery)
    nowhere_below, below_one = np.zeros(9, dtype=bool), x == 0.05

    def tie(
        aside: float,
        within: float = 0.2,
        kind: int = VEIN,
        stands_on: np.ndarray = on_an_artery,
        below: np.ndarray = nowhere_below,
        across: tuple[tuple[Point, Point], ...] = (),
        bears: tuple[bool, ...] = (True,) * 4,
    ) -> list[tuple[float, int]]:
        vessels = lines.Banks(
            x=np.array([-0.02, 0.22, 0.05, 0.5]),
            y=np.array([0.0, 0.0, 0.08, 0.5]),
            radius=np.full(4, 0.006),
            depth=np.full(4, 0.03),
            vtype=np.array([ARTERY, kind, kind, NEITHER]),
            along_x=np.zeros(4),
            along_y=np.zeros(4),
        )
        begin, end = np.array(across, dtype=float).reshape(-1, 2, 2).transpose(1, 0, 2)
        standing, can_bear = lines._Standing(begin, end), np.array(bears)
        nodes, bank, node = lines._rungs(
            line, standing, stands_on, below, vessels, can_bear, within, aside
        )
        assert (node == -1).all()
        return list(zip(x[nodes].tolist(), bank.tolist()))

    for kind in (VEIN, NEITHER):
        assert tie(0.0, kind=kind) == [(0.05, beside)]
        assert tie(1.0, kind=kind) == tie(2.5, kind=kind) == [(0.1, ahead)]
    assert tie(2.5, within=0.119) != [(0.1, ahead)] and tie(2.5, within=0.07) == []
    assert tie(2.5, kind=ARTERY) == [] == tie(2.5, stands_on=on_a_ring_too)
    assert tie(2.5, below=below_one) == []
    over_the_line, before_the_end = ((-0.5, 0.04), (0.2, 0.04)), ((0.15, -0.5), (0.15, 0.2))
    assert tie(0.0, across=(over_the_line,)) == [(0.1, ahead)]
    assert tie(0.0, across=(over_the_line, before_the_end)) == []
    assert tie(0.0, bears=(True, True, False, True)) == [(0.1, ahead)]
    assert tie(0.0, bears=(True, False, False, True)) == []


##############################################
# The ends of branches                       #
##############################################


def across_at(x: float, kind: int = VEIN) -> Vessel:
    """A vessel that crosses the way of a branch which runs along x."""
    return Vessel(kind, 0.006, (x, -0.3), (x, 1.1))


# A thin artery that ends at (0.5, 0.4) on its way to the right, and beside it another vessel;
# the numbers of the capillary that goes on from the end; and where it comes to, if it does.
BESIDE_AN_END: dict[str, tuple[Vessel, dict[str, float], Point | None]] = {
    "a vein ahead": (across_at(0.56), {}, (0.56, 0.4)),
    "a vein as far as it may be": (across_at(0.58), {}, (0.58, 0.4)),
    "a vein that is too far": (across_at(0.60), {}, None),
    "a vein within a shorter reach": (across_at(0.58), dict(tip_mm=0.07), None),
    "no reach": (across_at(0.56), dict(tip_mm=0.0), None),
    "a vein behind": (across_at(0.44), {}, None),
    "an artery ahead": (across_at(0.56, ARTERY), {}, None),
    "a vessel that is neither": (across_at(0.56, NEITHER), {}, (0.56, 0.4)),
    "a vein that keeps a zone": (dataclasses.replace(across_at(0.56), free=0.03), {}, None),
    "a vein beside": (Vessel(VEIN, 0.006, (0.9, 0.45), (0.1, 0.45)), {}, (0.54, 0.45)),
    "a vein beside, the nearest": (
        Vessel(VEIN, 0.006, (0.9, 0.45), (0.1, 0.45)),
        dict(tip_aside=0.0),
        (0.53, 0.45),
    ),
}


@pytest.mark.parametrize("what", list(BESIDE_AN_END))
def test_a_capillary_goes_on_from_the_end_of_a_branch(what: str) -> None:
    """From the end of a branch a capillary goes on to a vessel of another kind that lies
    within ``tip_mm`` and no more than 60 degrees aside of the way of the branch, here in a
    bed without a line. Of the nodes of that vessel it takes the nearest, where one square to
    the branch counts as farther by ``tip_aside`` of its distance. It is a capillary of the
    bed through which the blood runs from the artery to the vein. It comes to no vessel that
    keeps a zone beside it free of lines, and to none that lies behind another one. A vessel
    that ends, but not as a branch, has none."""
    other, changed, comes_to = BESIDE_AN_END[what]
    artery = Vessel(ARTERY, 0.004, (0.1, 0.4), (0.5, 0.4), ends=True)
    rule = numbers(**{**STRICT, "level": 50.0, **changed})
    bed = laid(banks_of(artery, other), rule)
    assert bed.counts["nodes_of_lines"] == bed.counts["from_ends_to_lines"] == 0
    assert len(bed.a) == bed.counts["from_ends_to_vessels"] == (comes_to is not None)
    if comes_to is not None:
        ends = np.column_stack([bed.x, bed.y])[np.r_[bed.a, bed.b]]
        np.testing.assert_allclose(ends, [(0.5, 0.4), comes_to], rtol=0, atol=1e-12)
        assert (bed.kind.tolist(), bed.role.tolist()) == (
            [3],
            [interchange.ROLES.index("capillary of a bed")],
        )
    does_not_end = dataclasses.replace(artery, ends=False)
    assert len(laid(banks_of(does_not_end, other), rule).a) == 0
    # an artery runs across the way ahead: only the vein beside has a node before it
    between = Vessel(ARTERY, 0.003, (0.535, 0.30), (0.535, 0.50))
    bed = laid(banks_of(artery, other, between), rule)
    before_it = bed.x[bed.b].tolist() if len(bed.a) else []
    assert before_it == ([0.53] if what.startswith("a vein beside") else [])
    kept_from_it = comes_to is not None and what != "a vein beside, the nearest"
    assert bed.counts["kept_from_crossing"] == kept_from_it


def test_an_end_that_is_linked_to_something_sends_no_capillary() -> None:
    """Where a vessel that was laid between places before the bed, as the piece of a ring at
    which a vessel arrives, begins or ends at the end of a branch, no capillary goes on from
    there: with a link from it to the root of its artery the bed holds the link alone."""
    artery = Vessel(ARTERY, 0.004, (0.1, 0.4), (0.5, 0.4), ends=True)
    banks, rule = banks_of(artery, across_at(0.56)), numbers(**{**STRICT, "level": 50.0})
    (end,) = np.flatnonzero(banks.tip)
    for one_end, other in ((end, 0), (0, end), (1, 0)):
        links = links_between(np.array([one_end]), np.array([other]), 0.002, RING_ROLE)
        bed = laid(banks, rule, places=places_of(banks, links=links))
        goes_on = int(end not in (one_end, other))
        assert bed.counts["from_ends_to_vessels"] == goes_on and len(bed.a) == 1 + goes_on
        assert bed.role[0] == RING_ROLE


def test_a_place_without_a_direction_is_joined_to_the_nearest_line_on_any_side() -> None:
    """Points between an artery and a vein at which a vessel comes to the bed from above or
    from below: each is a bank that sends a capillary on and has no direction in the plane. The
    capillary goes to the node of a line that is the nearest of all about it within ``tip_mm``,
    of those to which it crosses nothing that stands, and to no vessel, be one ever so near. A
    point on which a line stands already has none, and neither has one that asks for none.
    Counted again for every point, in the order of their places."""
    vessels = banks_of(LOW_ARTERY, HIGH_VEIN)
    draw = np.random.default_rng(3)
    x, y = draw.uniform(0.1, 1.5, 40), draw.uniform(0.23, 0.57, 40)
    count, none = len(vessels.x), np.zeros(40)
    asks = np.arange(40) % 8 != 7
    banks = lines.Banks(
        x=np.r_[vessels.x, x],
        y=np.r_[vessels.y, y],
        radius=np.r_[vessels.radius, np.full(40, 0.004)],
        depth=np.r_[vessels.depth, np.full(40, np.nan)],
        vtype=np.r_[vessels.vtype, np.full(40, NEITHER)],
        along_x=np.r_[vessels.along_x, none],
        along_y=np.r_[vessels.along_y, none],
        tip=np.r_[vessels.tip, asks],
        parent=np.r_[vessels.parent, np.full(40, -1)],
    )
    node = np.r_[np.arange(count), np.full(40, -1)]
    told = dict(places=places_of(banks, node=node))
    before = laid(banks, numbers(tip_mm=0.0), **told)
    after = laid(banks, numbers(tip_mm=0.05), **told)
    at = graph_of(before)[0]
    feet, bank = feet_of(before)
    standing, expected, met, far_away = standing_in(before, banks), set(), 0, 0
    for point in (count + np.lexsort((y, x))).tolist():
        if point in bank.tolist():
            met += 1
            continue
        here = np.array([banks.x[point], banks.y[point]])
        away = np.hypot(*(at - here).T)
        cost = np.where(away <= 0.05, away, np.inf)
        way, _ = first_free(np.broadcast_to(here, at.shape), at, cost, standing)
        if way >= 0 and banks.tip[point]:
            expected.add((way, point))
            standing = np.vstack([standing, [*here, *at[way]]])
        far_away += way < 0
    nodes = np.flatnonzero(~after.of_place)
    more, on = feet_of(after)
    found = list(zip(np.searchsorted(nodes, more).tolist(), on.tolist()))
    assert set(found[len(feet) :]) == expected and len(expected) >= 10 and met >= 3
    assert after.counts["from_ends_to_lines"] == len(expected)
    assert after.counts["from_ends_to_vessels"] == 0
    # the points that have a line stand in the bed, at the depth of it, and no other does
    joined = np.unique(np.r_[bank[bank >= count], [point for _, point in expected]])
    stands = np.flatnonzero(after.place_node[count:] >= 0) + count
    assert np.array_equal(stands, joined)
    np.testing.assert_allclose(after.depth[after.place_node[stands]], 0.030, rtol=1e-12)


def test_an_end_goes_on_to_a_line_before_a_vessel_that_counts_alike() -> None:
    """The end of an artery that runs along x, asked of the step that lets it go on, with the
    end of a line and the node of a vein as far ahead of it and as far aside, to its left and
    to its right; all places are whole multiples of a 64th of a millimetre, so that the two
    cost the same to the last bit. It goes on to the line, to the vein where that lies less
    aside or where a piece stands across the way to the line, and to nothing where another
    line stands ahead of it on the end already."""
    side = 1.0 / 64.0

    def goes_on(
        aside: float, foot: bool, across: bool = False
    ) -> tuple[list[int], list[int]]:
        line = lines._Lines(
            x=side * np.array([4.0, 5.0, 1.0, 2.0]),
            y=side * np.array([1.0, 1.0, 0.0, 0.0]),
            a=np.array([0, 2]),
            b=np.array([1, 3]),
            foot=np.array([-1, -1, -1, -1]),
        )
        vessels = lines.Banks(
            x=side * np.array([-1.0, 0.0, 4.0]),
            y=side * np.array([0.0, 0.0, -aside]),
            radius=np.full(3, 0.004),
            depth=np.full(3, 0.03),
            vtype=np.array([ARTERY, ARTERY, VEIN]),
            along_x=np.array([1.0, 1.0, 0.0]),
            along_y=np.array([0.0, 0.0, 1.0]),
            tip=np.array([False, True, False]),
        )
        if not foot:
            # the line on the axis is none
            line = lines._Lines(line.x[:2], line.y[:2], line.a[:1], line.b[:1], line.foot[:2])
        feet = np.array([2] if foot else [], dtype=np.int64)
        before_the_line = side * np.array([[(3.0, 0.5), (3.0, 2.0)]])[: int(across)]
        standing = lines._Standing(before_the_line[:, 0], before_the_line[:, 1])
        found = lines._from_the_tips(
            line,
            standing,
            vessels,
            np.ones(3, dtype=bool),
            feet,
            np.ones(len(feet), dtype=np.int64),
            NO_LINKS,
            numbers(),
        )
        assert set(found.to_node_from.tolist()) | set(found.to_bank_from.tolist()) <= {1}
        return found.node.tolist(), found.bank.tolist()

    assert goes_on(1.0, foot=False) == ([0], [])
    assert goes_on(0.5, foot=False) == ([], [2]) == goes_on(1.0, foot=False, across=True)
    assert goes_on(1.0, foot=True) == ([], [])


def goes_on_from(
    at: np.ndarray,
    feet: np.ndarray,
    bank: np.ndarray,
    banks: lines.Banks,
    end: int,
    standing: np.ndarray,
) -> tuple[str, int]:
    """What the capillary comes to that goes on from the bank ``end``, at which a branch ends:
    a node of a line, by its number among the places ``at``, or a bank of another kind; of all
    that lie within 0.09 mm and no more than 60 degrees aside of the branch, and behind none
    of the pieces that are ``standing``, the one that costs least, its distance and twice of
    it more where it is square to the branch; and nothing where a line stands on that end
    already and lies no more than 53 degrees aside. ``feet`` are the nodes of lines that stand
    on the banks ``bank``."""
    here = np.array([banks.x[end], banks.y[end]])
    along = np.array([banks.along_x[end], banks.along_y[end]])

    def seen(places: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The distance of places and the cosine between the way to each and the branch."""
        way = places - here
        far = np.maximum(np.hypot(way[:, 0], way[:, 1]), 1e-9)
        return far, way @ along / far

    if (seen(at[feet[bank == end]])[1] >= 0.6).any():
        return "a line stands on it", -1
    of_another_kind = np.flatnonzero(banks.vtype != banks.vtype[end])
    places = np.vstack([at, np.column_stack([banks.x, banks.y])[of_another_kind]])
    far, cosine = seen(places)
    cost = np.where((far <= 0.09) & (cosine >= 0.5), far * (3.0 - 2.0 * cosine), np.inf)
    way, _ = first_free(np.broadcast_to(here, places.shape), places, cost, standing)
    if way < 0:
        return "nothing", -1
    if way < len(at):
        return "a line", way
    return "a vessel", int(of_another_kind[way - len(at)])


def test_from_the_ends_of_branches_among_lines() -> None:
    """Twelve branches that end between an artery and a vein, among lines, and one that ends
    beyond them. From the end of each a capillary goes on to the line, or to the vessel of the
    other kind, that lies ahead of it, unless a line stands on that end already, and it crosses
    nothing on its way. Counted again for every end (``goes_on_from``), in the order of their
    places, on the bed without these capillaries, of which nothing else changes; one that comes
    to a line is a foot of that line."""
    twigs = [Vessel(ARTERY, 0.004, (0.83, 0.2), (0.83, -0.05), ends=True)]
    for number in range(6):
        x, long = 0.15 + 0.24 * number, 0.10 + 0.045 * number
        twigs.append(Vessel(ARTERY, 0.004, (x, 0.2), (x + 0.03, 0.2 + long), ends=True))
        twigs.append(Vessel(VEIN, 0.004, (x + 0.12, 0.6), (x + 0.10, 0.6 - long), ends=True))
    banks = banks_of(LOW_ARTERY, HIGH_VEIN, *twigs)
    ends = np.flatnonzero(banks.tip)
    ends = ends[np.lexsort((banks.y[ends], banks.x[ends]))]
    assert len(ends) == 13
    said: dict[str, int] = {}
    for seed in SEEDS:
        told = dict(key=tissue.seed_key(seed))
        before = laid(banks, numbers(tip_mm=0.0), **told)
        after = laid(banks, numbers(), **told)
        at, a, b, _ = graph_of(before)
        assert np.array_equal(graph_of(after)[0], at) and as_pieces(after) == as_pieces(
            before
        )
        nodes = np.flatnonzero(~before.of_place)
        feet, bank = feet_of(before)
        feet = np.searchsorted(nodes, feet)
        due_lines, due_vessels = set(), set()
        standing = standing_in(before, banks)
        for end in ends.tolist():
            what, to = goes_on_from(at, feet, bank, banks, end, standing)
            said[what] = said.get(what, 0) + 1
            if what == "a line":
                due_lines.add((to, end))
                there = at[to]
            elif what == "a vessel":
                due_vessels.add(frozenset((to, end)))
                there = np.array([banks.x[to], banks.y[to]])
            else:
                continue
            standing = np.vstack([standing, [banks.x[end], banks.y[end], *there]])
        nodes = np.flatnonzero(~after.of_place)
        more, on = feet_of(after)
        found = list(zip(np.searchsorted(nodes, more).tolist(), on.tolist()))
        assert found[: len(feet)] == list(zip(feet.tolist(), bank.tolist()))
        assert set(found[len(feet) :]) == due_lines
        assert after.counts["from_ends_to_lines"] == len(due_lines) == len(found) - len(feet)
        bank_of_node = np.flatnonzero(after.place_node >= 0)
        between = after.of_place[after.a] & after.of_place[after.b]
        pairs = np.column_stack([after.a[between], after.b[between]])
        assert {frozenset(bank_of_node[pair].tolist()) for pair in pairs} == due_vessels
        assert after.counts["from_ends_to_vessels"] == len(due_vessels) == between.sum()
    assert set(said) == {"a line stands on it", "a line", "a vessel", "nothing"}, said


##############################################
# One line through its junctions             #
##############################################


@dataclasses.dataclass(frozen=True)
class Drawn:
    """Lines that are drawn by hand, in strands: what the module finds of them, the strand of
    every piece, and the lines themselves."""

    found: lines._Strands
    strand: np.ndarray
    lines: lines._Lines

    def between(self, one: Point, other: Point) -> int:
        """The strand of the piece between two places."""
        at = list(zip(self.lines.x.tolist(), self.lines.y.tolist()))
        ends = {at.index(one), at.index(other)}
        pairs = zip(self.lines.a.tolist(), self.lines.b.tolist())
        (piece,) = [k for k, pair in enumerate(pairs) if set(pair) == ends]
        return int(self.strand[piece])

    def goes_on(self, strand: int) -> set[int]:
        """The strands in which the line of a strand goes on at its two ends."""
        into = self.found.on[[2 * strand, 2 * strand + 1]]
        for end, other in zip((2 * strand, 2 * strand + 1), into.tolist()):
            assert other < 0 or self.found.on[other] == end
        return set((into[into >= 0] // 2).tolist())


def in_strands(*ways: tuple[Point, ...], held: tuple[Point, ...] = ()) -> Drawn:
    """Lines drawn by hand, as :func:`drawn_lines` joins them, in strands. The places that are
    ``held`` are those of vessels, at which a line ends."""
    drawn = drawn_lines(*ways)
    at = list(zip(drawn.x.tolist(), drawn.y.tolist()))
    hold = np.isin(np.arange(len(at)), [at.index(place) for place in held])
    strand, count = beds.chains(len(at), drawn.a, drawn.b, hold)[:2]
    whole = lines._Whole(None, drawn.x, drawn.y, drawn.a, drawn.b)
    return Drawn(lines._Strands.of(whole, hold, strand, count), strand, drawn)


def straight(begin: Point, degrees: float, long: float = 0.1, parts: int = 4) -> list[Point]:
    """The places of a straight way that leaves a place in a direction, the place among
    them."""
    way = np.array([math.cos(math.radians(degrees)), math.sin(math.radians(degrees))])
    steps = long * np.arange(parts + 1)[:, None] / parts * way
    return [begin, *map(tuple, (np.array(begin) + steps[1:]).round(12).tolist())]


HERE: Point = (0.1, 0.0)


@pytest.mark.parametrize(
    "first, second, line",
    [
        (0.0, -90.0, "first"),
        (39.0, -90.0, "first"),
        (41.0, -90.0, None),
        (60.0, -90.0, "the two"),
        (30.0, -20.0, "second"),
        (120.0, -120.0, None),
    ],
)
def test_a_line_goes_on_in_the_strand_that_leaves_a_junction_the_straightest(
    first: float, second: float, line: str | None
) -> None:
    """A strand comes to a junction from the left, and two leave it at two angles to its way
    on. It goes on in the one that turns the least, if that is by less than 40 degrees, and
    the third stands on their line. Where the two that leave lie nearly on one straight they
    are the line and the first stands on it. Where no two lie so none goes on, and none stands
    on a line either: there is none. An end in the open goes on in nothing and stands on
    nothing.
    """
    ways = [straight(HERE, degrees) for degrees in (180.0, first, second)]
    drawn = in_strands(*map(tuple, ways))
    came, one, other = (drawn.between(way[0], way[1]) for way in ways)
    pairs = {"first": (came, one), "second": (came, other), "the two": (one, other)}
    joined = pairs.get(line, ()) if line else ()
    stands = set()
    for strand in (came, one, other):
        expected = set(joined) - {strand} if strand in joined else set()
        assert drawn.goes_on(strand) == expected, line
        if drawn.found.on_a_line[[2 * strand, 2 * strand + 1]].any():
            stands.add(strand)
        assert drawn.found.on_a_line[[2 * strand, 2 * strand + 1]].sum() <= 1
    assert stands == ({came, one, other} - set(joined) if joined else set())
    assert drawn.found.long == pytest.approx([0.1, 0.1, 0.1])
    assert not drawn.found.ties().any()


def test_two_lines_cross_at_a_junction_of_four_strands() -> None:
    """Of four strands at one node each goes on in the one across, whichever was drawn first,
    and none stands on a line. A fifth stands on them."""
    ways = [straight(HERE, degrees) for degrees in (180.0, 85.0, 0.0, -95.0, 40.0)]
    for order in ((0, 1, 2, 3), (3, 0, 2, 1)):
        drawn = in_strands(*(tuple(ways[k]) for k in order))
        left, up, right, down = (drawn.between(way[0], way[1]) for way in ways[:4])
        assert drawn.goes_on(left) == {right} and drawn.goes_on(up) == {down}
        assert not drawn.found.on_a_line.any()
    drawn = in_strands(*map(tuple, ways))
    fifth = drawn.between(ways[4][0], ways[4][1])
    assert not drawn.goes_on(fifth) and drawn.found.on_a_line.sum() == 1
    assert drawn.found.on_a_line[[2 * fifth, 2 * fifth + 1]].any()


def test_the_way_of_a_strand_is_read_over_30_um() -> None:
    """The way in which a strand leaves a junction is that to its first node that lies 0.03 mm
    or more away from the junction, and not that of its first piece; of a shorter strand it is
    that to its end."""
    kinked = (HERE, (0.11, 0.012), (0.131, 0.0), (0.2, 0.0))
    left, down = straight(HERE, 180.0), straight(HERE, -90.0)
    drawn = in_strands(tuple(left), kinked, tuple(down))
    came, on = drawn.between(left[0], left[1]), drawn.between(HERE, kinked[1])
    assert drawn.goes_on(came) == {on} and drawn.goes_on(on) == {came}
    # the node 0.0299 mm away says nothing of its way
    before = (HERE, (0.11, 0.012), (0.1299, 0.0), (0.13, 0.05), (0.13, 0.1))
    drawn = in_strands(tuple(left), before, tuple(down))
    assert not drawn.goes_on(drawn.between(left[0], left[1]))
    short = (HERE, (0.105, 0.0), (0.11, 0.012))
    drawn = in_strands(tuple(left), short, tuple(down))
    assert not drawn.goes_on(drawn.between(left[0], left[1]))


def test_of_two_strands_between_the_same_junctions_the_line_runs_through_the_shorter() -> (
    None
):
    """Two strands between two junctions 0.02 mm apart leave each of them in one direction,
    that of the other junction. The line runs through the shorter, at both junctions and
    whichever of them was drawn first, and the longer stands on it at both ends. Of two of one
    length it runs through one, at both junctions through the same."""
    there: Point = (0.12, 0.0)
    left, right = tuple(straight(HERE, 180.0)), tuple(straight(there, 0.0))
    near, far = (HERE, (0.11, 0.002), there), (HERE, (0.11, -0.006), there)
    for ways in (
        (left, near, far, right),
        (right, far, left, near),
        (far, near, right, left),
    ):
        drawn = in_strands(*ways)
        through, beside = drawn.between(HERE, near[1]), drawn.between(HERE, far[1])
        came, on = drawn.between(left[0], left[1]), drawn.between(right[0], right[1])
        assert drawn.goes_on(through) == {came, on} and not drawn.goes_on(beside)
        assert np.flatnonzero(drawn.found.ties()).tolist() == [beside]
    alike = in_strands(left, near, (HERE, (0.11, -0.002), there), right)
    assert alike.found.ties().sum() == 1 and (alike.found.on >= 0).sum() == 4


def test_the_strands_of_a_line_share_their_numbers_by_the_formula() -> None:
    """A straight line in seven strands of known lengths, with a strand that leaves it at
    every junction. The number of each strand is the sum of those of the strands of its line
    that begin within three times the length of the rule of its middle, each times its length
    and exp(-d / the length of the rule), d from middle to middle, over the root of the sum of
    the squares of these weights. The strands beside the line keep their numbers, and with 0
    all do.
    """
    long = np.array([0.05, 0.04, 0.10, 0.06, 0.02, 0.30, 0.05])
    ends = np.r_[0.0, np.cumsum(long)].round(12)
    line = [(float(x), 0.0) for x in ends]
    beside = [tuple(straight(place, 90.0)) for place in line[1:-1]]
    drawn = in_strands(tuple(line), *beside)
    of_line = [drawn.between(one, other) for one, other in zip(line, line[1:])]
    assert len(set(of_line)) == 7 and drawn.found.long[of_line] == pytest.approx(long)
    number = tissue.normal_of(tissue.hash_u64(KEY, 7, np.arange(13), any_stream=True))
    along, middle, counted = 0.1, 0.5 * (ends[1:] + ends[:-1]), []
    shared = drawn.found.shared(number, along)
    for one in range(7):
        weights = {}
        for other in range(7):
            begins = abs(middle[one] - middle[other]) - 0.5 * long[other]
            if one == other or begins < 3.0 * along:
                away = abs(middle[one] - middle[other])
                weights[of_line[other]] = long[other] * math.exp(-away / along)
        size = math.sqrt(sum(weight**2 for weight in weights.values()))
        expected = sum(weight * number[strand] for strand, weight in weights.items()) / size
        assert shared[of_line[one]] == pytest.approx(expected, rel=1e-12)
        counted.append(len(weights))
    # the sixth begins 0.245 mm from the middle of the first, and its middle lies 0.395 mm
    # away
    assert counted == [6, 6, 6, 6, 6, 5, 2] and np.abs(shared - number).max() > 0.3
    others = np.setdiff1d(np.arange(13), of_line)
    assert shared[others] == pytest.approx(number[others], rel=1e-14)
    assert drawn.found.shared(number, 0.0) is number


def test_a_line_that_closes_on_itself_is_followed_once_round() -> None:
    """A ring of 24 nodes and 0.439 mm with a strand that leaves it at three nodes is a line
    without an end, of three strands that go on in each other. Each shares the numbers of the
    two others once, by the nearer way round, though either way comes to both and back to
    itself. A ring without a junction is one strand and keeps its number, and so does one that
    a single strand leaves, whose line goes on in itself. However many strands leave a ring,
    each stands on it. Whatever the lines are, a shared number is a standard normal one if
    those of the strands are: the squares of the shares of every strand add up to 1."""

    def ring_with(*spokes: int) -> tuple[Drawn, list[Point]]:
        turn = 2.0 * math.pi * np.arange(24) / 24
        at = np.column_stack([np.cos(turn), np.sin(turn)]).round(9)
        ring: list[Point] = list(map(tuple, (0.07 * at).round(12).tolist()))
        ways = [(ring[k], tuple((0.13 * at[k]).round(12).tolist())) for k in spokes]
        return in_strands((*ring, ring[0]), *ways), ring

    def shares(drawn: Drawn, along: float) -> np.ndarray:
        """What every strand (a row) has of the number of every other."""
        count = len(drawn.found.long)
        found = [drawn.found.shared(one, along) for one in np.eye(count)]
        return np.array(found).T

    drawn, ring = ring_with(0, 6, 16)
    first, second, third = (drawn.between(ring[k], ring[k + 1]) for k in (0, 6, 16))
    assert drawn.goes_on(first) == {second, third} and drawn.goes_on(second) == {first, third}
    piece = 2.0 * 0.07 * math.sin(math.pi / 24)
    long = {first: 6 * piece, second: 10 * piece, third: 8 * piece}
    found = shares(drawn, 0.15)
    for one, others in ((first, (second, third)), (second, (first, third))):
        weight = {one: long[one]}
        for other in others:
            # the middles lie half of either strand apart, by the nearer way
            away = 0.5 * (long[one] + long[other])
            assert away < 24 * piece - away
            weight[other] = long[other] * math.exp(-away / 0.15)
        size = math.sqrt(sum(value**2 for value in weight.values()))
        for other, value in weight.items():
            assert found[one, other] == pytest.approx(value / size, rel=1e-6)
    for spokes, strands in (((), 1), ((0,), 2), ((0, 12), 4), ((0, 6, 16), 6)):
        drawn, _ = ring_with(*spokes)
        assert len(drawn.found.long) == strands
        found = shares(drawn, 0.15)
        assert (found**2).sum(axis=1) == pytest.approx(np.ones(strands), rel=1e-12)
        assert drawn.found.on_a_line.sum() == len(spokes) and not drawn.found.ties().any()
        assert (drawn.found.on >= 0).sum() == 2 * len(spokes)
        if strands < 3:
            assert np.array_equal(found, np.eye(strands))
    # three times round is 1.32 mm, and three times this length is 1.5
    drawn, _ = ring_with(0, 12)
    assert (shares(drawn, 0.5) ** 2).sum(axis=1) == pytest.approx(np.ones(4), rel=1e-12)


def test_a_tie_stands_on_a_line_at_both_ends() -> None:
    """A strand between two lines that go on through its two junctions is a tie. One that
    stands on a vessel at one end is none, nor one that ends in the open, nor one that ends at
    a node at which three strands meet of which none goes on in another; and the two lines are
    none."""
    low, high = 0.0, 0.05
    lower = tuple((0.05 * k, low) for k in range(7))
    upper = tuple((0.05 * k, high) for k in range(7))
    rung = (lower[2], (0.1, 0.025), upper[2])
    on_a_vessel = (lower[3], (0.15, -0.03), (0.15, -0.06))
    in_the_open = (upper[4], (0.2, 0.08), (0.2, 0.11))
    fork: Point = (0.25, -0.05)
    to_a_fork = (lower[5], fork)
    arms = (tuple(straight(fork, -30.0)), tuple(straight(fork, -150.0)))
    drawn = in_strands(
        *(lower, upper, rung, on_a_vessel, in_the_open, to_a_fork, *arms),
        held=(on_a_vessel[-1],),
    )
    tie = drawn.between(rung[0], rung[1])
    assert np.flatnonzero(drawn.found.ties()).tolist() == [tie]
    of_the_fork = drawn.between(*to_a_fork)
    ends = drawn.found.on_a_line[[2 * of_the_fork, 2 * of_the_fork + 1]]
    assert ends.sum() == 1 and not drawn.goes_on(of_the_fork)
    # held at a place in its middle neither line goes on there, and the tie is none
    drawn = in_strands(lower, upper, rung, held=(lower[2],))
    assert not drawn.found.ties().any() and not drawn.goes_on(drawn.between(*lower[1:3]))


##############################################
# The planted tissue, and its bed            #
##############################################

# An artery that keeps 36 um beside it free of lines and a vein, four thinner vessels that
# come to the ring, and four twigs, too thin to say a direction, at whose tips branches end,
# one of them close before a vein. The tissue holds the inner edge, a circle, and about it a
# chain of a ring that was laid between places before the bed.
PLANTED = (
    Vessel(ARTERY, 0.012, (-0.6, 0.05), (2.2, 0.14), 0.022, free=0.036),
    Vessel(VEIN, 0.014, (-0.6, 1.46), (2.2, 1.53), 0.034),
    Vessel(ARTERY, 0.007, (-0.6, 1.30), (0.60, 1.04), 0.024),
    Vessel(VEIN, 0.008, (2.2, 1.28), (1.03, 1.03), 0.031),
    Vessel(ARTERY, 0.0065, (2.2, 0.42), (1.09, 0.63), 0.024),
    Vessel(VEIN, 0.007, (-0.6, 0.38), (0.51, 0.63), 0.031),
    Vessel(ARTERY, 0.0035, (0.93, 0.10), (0.97, 0.31), 0.026, ends=True),
    Vessel(VEIN, 0.0035, (0.31, 1.48), (0.36, 1.27), 0.033, ends=True),
    Vessel(ARTERY, 0.0035, (0.21, 1.13), (0.18, 1.44), 0.025, ends=True),
    Vessel(VEIN, 0.0035, (1.41, 1.11), (1.37, 0.84), 0.032, ends=True),
)
ABOUT_THE_RING: Box = (0.0, 1.6, 0.0, 1.6)
RING = 160
RING_RADIUS = 0.0026


def planted() -> tuple[lines.Banks, beds.Places]:
    """The banks of the planted tissue, the nodes of its ring behind those of its vessels,
    and the same nodes as places: the vessels are nodes of their field already, the ring is
    not, and its pieces are links between its places."""
    vessels = banks_of(*PLANTED)
    turn = np.arange(RING) * (2.0 * math.pi / RING)
    # rounded, so that they are the same on every machine
    x, y = np.round(0.8 + 0.312 * np.cos(turn), 6), np.round(0.8 + 0.312 * np.sin(turn), 6)
    none, count = np.zeros(RING), len(vessels.x)
    banks = lines.Banks(
        x=np.r_[vessels.x, x],
        y=np.r_[vessels.y, y],
        radius=np.r_[vessels.radius, np.full(RING, RING_RADIUS)],
        depth=np.r_[vessels.depth, np.full(RING, np.nan)],
        vtype=np.r_[vessels.vtype, np.full(RING, NEITHER)],
        along_x=np.r_[vessels.along_x, none],
        along_y=np.r_[vessels.along_y, none],
        tip=np.r_[vessels.tip, none > 0.0],
        parent=np.r_[vessels.parent, np.full(RING, -1)],
        free=np.r_[vessels.free, none],
    )
    chain = count + np.arange(RING)
    links = links_between(chain, np.roll(chain, -1), RING_RADIUS, RING_ROLE)
    node = np.r_[np.arange(count), np.full(RING, -1)]
    return banks, places_of(banks, node=node, links=links)


def asked_there(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return 24.0 + 8.0 * np.cos(2.0 * x) * np.sin(3.0 * y + 1.0)


def deep_there(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return 0.028 + 0.004 * x + 0.002 * np.sin(5.0 * y)


def wavy_there(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return 0.5 + 0.4 * np.sin(3.0 * x + 1.0)


def a_bed_lies_below(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return x + 0.3 * y < 1.55


def bed_of_the_tissue(**given: Any) -> beds.Bed:
    """The bed of the planted tissue, with the numbers of the tests."""
    banks, places = planted()
    told = dict(
        box=ABOUT_THE_RING,
        length=asked_there,
        depth=deep_there,
        places=places,
        outside=outside_a_circle,
        can_dive=a_bed_lies_below,
        warp=wavy_there,
    )
    return laid(given.pop("banks", banks), given.pop("rule", numbers()), **{**told, **given})


@pytest.fixture(scope="module")
def tissue_bed() -> beds.Bed:
    """The bed of the planted tissue, laid once for the tests of this file."""
    with np.errstate(all="raise"):
        return bed_of_the_tissue()


def test_a_bed_in_lines_holds_what_a_grown_bed_holds(tissue_bed: beds.Bed) -> None:
    """The nodes of the bed are the places on which a piece stands, in the order of the
    places, and the nodes of its lines behind them. Its pieces are the links between places,
    as they were laid, then those of the lines, the feet and what goes on from the end of a
    branch to a vessel, each a capillary of a bed that belongs to no pathway. No node is an
    innermost end, no tip joins the bed above, and no piece is wider for what it gathers. The
    counts are those of what is there."""
    bed, (banks, places) = tissue_bed, planted()
    used = np.flatnonzero(bed.place_node >= 0)
    count = len(used)
    assert np.array_equal(bed.place_node[used], np.arange(count)) and count < len(banks.x)
    assert bed.of_place[:count].all() and not bed.of_place[count:].any()
    assert np.array_equal(bed.x[:count], banks.x[used])
    assert np.array_equal(bed.y[:count], banks.y[used])
    assert set(np.unique(np.r_[bed.a, bed.b])) == set(range(len(bed.x)))

    links = places.links
    kinds = np.column_stack([bed.kind, bed.role, bed.pathway])
    assert (kinds[:RING] == (3, RING_ROLE, -1)).all()
    capillary = interchange.ROLES.index("capillary of a bed")
    assert (kinds[RING:] == (3, capillary, -1)).all()
    ends = np.sort(np.stack([bed.a[:RING], bed.b[:RING]]), axis=0)
    laid_before = bed.place_node[links[["a", "b"]].to_numpy()]
    assert np.array_equal(ends, np.sort(laid_before, axis=1).T)
    counts = bed.counts
    ends_at = bed.of_place[bed.a].astype(int) + bed.of_place[bed.b]
    feet, to_vessels = counts["feet"], counts["from_ends_to_vessels"]
    assert feet > 100 and to_vessels > 0 and counts["from_ends_to_lines"] > 0
    of_the_lines = len(bed.a) - RING - feet - to_vessels
    expected = np.repeat([2, 0, 1, 2], [RING, of_the_lines, feet, to_vessels])
    assert np.array_equal(ends_at, expected)

    assert np.array_equal(bed.factor, np.ones(len(bed.a))) and not bed.on_edge.any()
    assert list(bed.rises.columns) == ["node", "x", "y"] and len(bed.rises) == 0
    assert counts["nodes_of_lines"] == len(bed.x) - count
    assert counts["pieces_kept"] == len(bed.a)
    assert counts["left_the_plane"] == len(bed.dives)
    assert counts["left_out"] > 0 and counts["joined_ahead"] > 100
    assert set(counts) == {
        *("nodes_of_lines", "strands", "feet", "left_out", "joined_ahead", "pieces_kept"),
        *("ends_in_the_open", "left_the_plane", "left_from_one_sided_lines", "rose"),
        *("tied_to_others", "across_gaps", "from_ends_to_lines", "from_ends_to_vessels"),
        "kept_from_crossing",
    }


def test_the_names_and_the_lumens_of_a_bed_in_lines(tissue_bed: beds.Bed) -> None:
    """The name of a piece is a hash of the cell of 1 um of its middle, and the name of its
    strand the least of those between the same two junctions or places. A link keeps its
    lumen. Every other piece has ``lumen`` capillary lumens times a number of its strand,
    which lies about 1 by ``lumen_sd`` and between the two of ``lumen_held``, and is wider
    where it stands on a vessel, by ``foot`` at the wall and less beyond it, or at the inner
    edge, by ``edge_lumen``: the wider of the two counts. Counted again for every piece."""
    bed, (banks, _) = tissue_bed, planted()
    x, y = 0.5 * (bed.x[bed.a] + bed.x[bed.b]), 0.5 * (bed.y[bed.a] + bed.y[bed.b])
    names = tissue.hash_u64(BED_KEY, tissue.STREAMS["lumen"], *tissue.cell_names(x, y))
    assert np.array_equal(bed.name, names)
    strand, count, _, _, _ = beds.chains(len(bed.x), bed.a, bed.b, bed.of_place)
    least = np.array([names[strand == one].min() for one in range(count)], dtype=np.uint64)
    assert np.array_equal(bed.strand, least[strand]) and count == bed.counts["strands"]

    rule = numbers()
    beyond, _ = beyond_the_walls(banks, x, y)
    beyond = np.clip(beyond, 0.0, 4.0 * rule.foot_mm)
    wide = 1.0 + rule.foot * np.exp(-beyond / rule.foot_mm)
    off = np.maximum(outside_a_circle(x, y), 0.0) / rule.edge_lumen_mm
    wide = np.maximum(wide, 1.0 + rule.edge_lumen * np.exp(-(off**2)))
    own = np.exp(rule.lumen_sd * tissue.normal_of(tissue.rehash(bed.strand)))
    expected = 0.5 * LUMEN * rule.lumen * np.clip(own, *rule.lumen_held) * wide
    expected[:RING] = RING_RADIUS
    np.testing.assert_allclose(bed.radius, expected, rtol=1e-12, atol=0)
    assert np.unique(bed.strand[RING:]).size > 300
    # pieces at a wall, at the inner edge and in the open
    assert (beyond < 0.005).sum() > 100 and (off < 0.3).sum() > 100
    assert ((off > 1.5) & (beyond >= 4.0 * rule.foot_mm)).sum() > 20
    held = bed_of_the_tissue(rule=numbers(lumen_sd=1.0, lumen_held=(0.9, 1.1)))
    share = held.radius[RING:].max() / held.radius[RING:].min()
    assert 1.2 < share < 1.1 / 0.9 * (1.0 + rule.edge_lumen) + 1e-9


def test_lines_can_be_narrower_at_the_inner_edge(tissue_bed: beds.Bed) -> None:
    """With an ``edge_lumen`` below 0 the lines run as they do, and the lumen of a piece is
    what it is in the open or at a wall times a factor that is so much less than 1 at the
    inner edge and comes back over ``edge_lumen_mm``: a vessel does not make up for the edge.
    The pieces of the ring and the links keep theirs."""
    in_the_open = bed_of_the_tissue(rule=numbers(edge_lumen=0.0))
    narrower = bed_of_the_tissue(rule=numbers(edge_lumen=-0.35, edge_lumen_mm=0.16))
    for name in ("x", "y", "a", "b", "name", "strand"):
        assert np.array_equal(getattr(narrower, name), getattr(tissue_bed, name)), name
    x = 0.5 * (narrower.x[narrower.a] + narrower.x[narrower.b])
    y = 0.5 * (narrower.y[narrower.a] + narrower.y[narrower.b])
    off = np.maximum(outside_a_circle(x, y), 0.0) / 0.16
    share = narrower.radius[RING:] / in_the_open.radius[RING:]
    np.testing.assert_allclose(share, (1.0 - 0.35 * np.exp(-(off**2)))[RING:], rtol=1e-12)
    assert np.array_equal(narrower.radius[:RING], in_the_open.radius[:RING])
    assert (share < 0.7).sum() > 50 and (share > 0.999).sum() > 50


def on_one_line(bed: beds.Bed) -> tuple[np.ndarray, list[dict[int, float]], np.ndarray]:
    """The strands of a bed as one after the other finds them by hand: the strand of every
    piece; for every strand how far (mm, from middle to middle) along its line the strands lie
    that begin within 0.45 mm of its middle, by their numbers; and which strands are ties."""
    count, x, y = len(bed.x), bed.x.tolist(), bed.y.tolist()
    strand, strands = beds.chains(count, bed.a, bed.b, bed.of_place)[:2]
    at: list[list[tuple[int, int]]] = [[] for _ in range(count)]
    for piece, (a, b) in enumerate(zip(bed.a.tolist(), bed.b.tolist())):
        at[a].append((piece, b))
        at[b].append((piece, a))
    long = np.zeros(strands)
    np.add.at(
        long, strand, np.hypot(bed.x[bed.a] - bed.x[bed.b], bed.y[bed.a] - bed.y[bed.b])
    )
    # where a line goes on: from a strand and the junction at its end to a strand
    into: dict[tuple[int, int], int] = {}
    ends_at: list[list[int]] = [[] for _ in range(strands)]
    for node in range(count):
        if len(at[node]) == 2 and not bed.of_place[node]:
            continue
        leaving = []
        for piece, there in at[node]:
            ends_at[strand[piece]].append(node)
            of = piece
            while math.hypot(x[there] - x[node], y[there] - y[node]) < 0.03:
                if len(at[there]) != 2 or bed.of_place[there]:
                    break
                (of, there), *_ = [step for step in at[there] if step[0] != of]
            way = math.atan2(y[there] - y[node], x[there] - x[node])
            leaving.append((int(strand[piece]), way))
        if bed.of_place[node]:
            continue
        pairs = []
        for k, (one, way) in enumerate(leaving):
            for other, back in leaving[k + 1 :]:
                turn = abs((way - back + 2.0 * math.pi) % (2.0 * math.pi) - math.pi)
                if turn < math.radians(40.0):
                    pairs.append((turn, long[one] + long[other], one, other))
        for _, _, one, other in sorted(pairs):
            if (one, node) not in into and (other, node) not in into:
                into[one, node], into[other, node] = other, one
    lines_at = {node for _, node in into}
    ties = np.array(
        [
            len(nodes) == 2
            and all((one, node) not in into and node in lines_at for node in nodes)
            for one, nodes in enumerate(ends_at)
        ]
    )
    away: list[dict[int, float]] = []
    for one in range(strands):
        found = {one: 0.0}
        for node in dict.fromkeys(ends_at[one]):
            here, gone = one, 0.5 * long[one]
            while gone < 0.45 and into.get((here, node), one) != one:
                here = into[here, node]
                found[here] = min(found.get(here, math.inf), gone + 0.5 * long[here])
                gone += long[here]
                (node,) = [other for other in ends_at[here] if other != node] or [node]
        away.append(found)
    return strand, away, ties


def test_the_lumens_of_whole_lines_and_of_ties(tissue_bed: beds.Bed) -> None:
    """With ``lumen_along`` the strands of a line share their numbers, and with ``lumen_tie``
    a tie is narrower, by that much of the lumen that it would have; counted again for every
    strand of the planted tissue, and nothing else of the bed is another. The number of a
    strand is held within ``lumen_held`` first, so a tie can be narrower than that has it. The
    pieces of the ring, which were laid before, keep their lumen. The lumens spread as they
    did where every strand had its own."""
    rule = numbers(lumen_sd=0.2, lumen_held=(0.7, 1.4), lumen_along=0.15, lumen_tie=0.7)
    alone = bed_of_the_tissue(rule=dataclasses.replace(rule, lumen_along=0.0, lumen_tie=1.0))
    bed = bed_of_the_tissue(rule=rule)
    for entry in dataclasses.fields(bed):
        if entry.name not in ("radius", "dives", "rises", "counts"):
            mine, theirs = getattr(bed, entry.name), getattr(tissue_bed, entry.name)
            assert np.array_equal(mine, theirs, equal_nan=mine.dtype.kind == "f"), entry.name
    assert bed.counts == tissue_bed.counts and np.array_equal(
        bed.radius[:RING], alone.radius[:RING]
    )

    strand, away, ties = on_one_line(bed)
    least = np.zeros(len(away), dtype=np.uint64)
    least[strand] = bed.strand
    own = tissue.normal_of(tissue.rehash(least))
    long = np.zeros(len(away))
    np.add.at(
        long, strand, np.hypot(bed.x[bed.a] - bed.x[bed.b], bed.y[bed.a] - bed.y[bed.b])
    )
    shared = np.empty(len(away))
    for one, found in enumerate(away):
        others = np.array(list(found))
        weight = long[others] * np.exp(-np.array(list(found.values())) / 0.15)
        shared[one] = (weight * own[others]).sum() / np.sqrt((weight**2).sum())
    held = [np.clip(np.exp(0.2 * number), 0.7, 1.4) for number in (shared, own)]
    share = np.where(ties, 0.7, 1.0) * held[0] / held[1]
    expected = alone.radius[RING:] * share[strand[RING:]]
    np.testing.assert_allclose(bed.radius[RING:], expected, rtol=1e-10, atol=0)
    together = np.array([len(found) for found in away])
    assert ties.sum() > 15 and (together > 2).sum() > 100 and together.max() > 5
    assert (np.abs(shared - own) > 0.1).sum() > 100
    of_a_tie = np.unique(strand[RING:][ties[strand[RING:]]])
    assert held[0][of_a_tie].min() * 0.7 < 0.7 < held[0].min() + 1e-12
    of_lines = np.unique(strand[RING:])
    assert shared[of_lines].std() == pytest.approx(own[of_lines].std(), abs=0.15)
    assert own[of_lines].std() == pytest.approx(1.0, abs=0.1)
    assert len(laid(banks_of(LOW_ARTERY, HIGH_VEIN), rule, stands=nowhere).radius) == 0


def test_with_0_and_1_every_strand_has_a_lumen_of_its_own(
    monkeypatch: pytest.MonkeyPatch, tissue_bed: beds.Bed
) -> None:
    """With ``lumen_along`` 0 and ``lumen_tie`` 1 nothing is asked of how the lines go on: the
    bed is laid where that cannot be found out. With another number of either it is asked."""

    def nobody(*given: Any, **more: Any) -> Any:
        raise AssertionError("how the lines go on was asked")

    monkeypatch.setattr(lines._Strands, "of", nobody)
    assert digest(bed_of_the_tissue()) == digest(tissue_bed)
    for changed in ({"lumen_along": 0.1}, {"lumen_tie": 0.9}):
        with pytest.raises(AssertionError, match="how the lines go on was asked"):
            bed_of_the_tissue(rule=numbers(**changed))


def depth_beside_the_banks(
    banks: lines.Banks, x: np.ndarray, y: np.ndarray, rule: lines.Rule
) -> tuple[np.ndarray, np.ndarray]:
    """The depth of nodes of the bed of the planted tissue at places, and which of them come
    from a vessel: within ``sink`` beyond the wall of a bank on which a line can stand and that
    has a depth, from that depth at the wall to the depth of the bed, in even steps."""
    bearing = banks.taken(banks.free == 0.0)
    beyond, bank = beyond_the_walls(bearing, x, y)
    share = np.clip(beyond / rule.sink, 0.0, 1.0)
    axis, of_bed = bearing.depth[bank], deep_there(x, y)
    comes = (share < 1.0) & np.isfinite(axis)
    return np.where(comes, share * of_bed + (1.0 - share) * axis, of_bed), comes


def test_the_depth_and_the_waviness_of_a_bed_in_lines(tissue_bed: beds.Bed) -> None:
    """A node of a line lies at the depth of the bed at its place; within ``sink`` beyond the
    wall of a vessel on which a line can stand it comes from there to the axis of that vessel,
    in even steps of the way: beside the artery that keeps a zone free of lines it stays in
    the bed. The nodes of the ring, which have no depth yet, get that of the bed. A place that
    is a node of its
    field already keeps what it has: the bed gives it no depth and no waviness. Every other
    node takes ``waviness`` of the share that the tissue has there."""
    bed, (banks, places) = tissue_bed, planted()
    new = np.ones(len(bed.x), dtype=bool)
    used = np.flatnonzero(bed.place_node >= 0)
    new[: len(used)] = places.node[used] < 0
    assert np.isnan(bed.depth[~new]).all() and np.isnan(bed.warp[~new]).all()
    assert 50 < (~new).sum() < 200
    x, y = bed.x[new], bed.y[new]
    keeps_a_zone = banks.free > 0.0
    assert (beyond_the_walls(banks.taken(keeps_a_zone), x, y)[0] < 0.045).sum() > 50
    expected, comes = depth_beside_the_banks(banks, x, y, numbers())
    np.testing.assert_allclose(bed.depth[new], expected, rtol=0, atol=1e-12)
    np.testing.assert_allclose(
        bed.warp[new], numbers().waviness * wavy_there(x, y), rtol=0, atol=1e-12
    )
    bearing = banks.taken(~keeps_a_zone)
    beyond, bank = beyond_the_walls(bearing, x, y)
    at_the_ring = (beyond < numbers().sink) & np.isnan(bearing.depth[bank])
    assert comes.sum() > 200 and at_the_ring.sum() > RING
    np.testing.assert_allclose(
        bed_of_the_tissue(warp=None).warp[new], numbers().waviness, rtol=0, atol=0
    )


def shortest_ways(bed: beds.Bed, roots: np.ndarray) -> np.ndarray:
    """The length of the shortest way along the pieces of a bed from every node to one of
    ``roots`` (mm), infinite where it is longer than 0.6 mm or there is none."""
    long = np.hypot(bed.x[bed.a] - bed.x[bed.b], bed.y[bed.a] - bed.y[bed.b])
    graph = coo_matrix((long, (bed.a, bed.b)), shape=(len(bed.x), len(bed.x))).tocsr()
    return dijkstra(graph, directed=False, indices=roots, min_only=True, limit=0.6)


def test_the_blood_of_a_bed_in_lines_runs_from_the_arteries_to_the_veins(
    tissue_bed: beds.Bed,
) -> None:
    """``way_out`` is the way along the bed from a node to a vein, within 0.6 mm, and
    ``lean`` that way less the one from an artery, 0 where either is none. A piece on the
    shortest way to a vein runs from its node a to its node b towards that vein, and one that
    is on none but on the shortest way from an artery runs away from it. Counted again on the
    graph of the bed."""
    bed, (banks, _) = tissue_bed, planted()
    kind = np.full(len(bed.x), -1)
    used = np.flatnonzero(bed.place_node >= 0)
    kind[: len(used)] = banks.vtype[used]
    out = shortest_ways(bed, np.flatnonzero(kind == VEIN))
    back = shortest_ways(bed, np.flatnonzero(kind == ARTERY))
    there = np.isfinite(out)
    assert np.array_equal(np.isfinite(bed.way_out), there)
    np.testing.assert_allclose(bed.way_out[there], out[there], rtol=0, atol=1e-8)
    both = there & np.isfinite(back)
    lean = np.zeros(len(bed.x))
    lean[both] = out[both] - back[both]
    np.testing.assert_allclose(bed.lean, lean, rtol=0, atol=1e-8)
    assert 0.2 < both.mean() < 0.95 and (lean > 0.1).any() and (lean < -0.1).any()

    long = np.hypot(bed.x[bed.a] - bed.x[bed.b], bed.y[bed.a] - bed.y[bed.b])
    falls, comes = np.full(len(long), np.inf), np.full(len(long), np.inf)
    ends = there[bed.a] & there[bed.b]
    falls[ends] = out[bed.a[ends]] - out[bed.b[ends]]
    ends = np.isfinite(back[bed.a]) & np.isfinite(back[bed.b])
    comes[ends] = back[bed.b[ends]] - back[bed.a[ends]]
    towards_a_vein = np.abs(np.abs(falls) - long) < 1e-9
    assert (falls[towards_a_vein] > 0.0).all() and towards_a_vein.sum() > 1000
    from_an_artery = np.abs(np.abs(comes) - long) < 1e-9
    assert (comes[from_an_artery & ~towards_a_vein] > 0.0).all()
    assert (from_an_artery & ~towards_a_vein).sum() > 100


def test_where_and_how_the_lines_leave_the_plane(tissue_bed: beds.Bed) -> None:
    """The nodes at which lines leave the plane for the bed below lie above that bed, no node
    twice: first the ends in the open, each in the direction of its line, and then the nodes
    inside lines that stand on one kind of vessel alone, to the side. No end above the bed is
    left out, and one where no bed lies below, if it goes on to nothing, stays an end."""
    bed = tissue_bed
    dives = bed.dives
    node = dives["node"].to_numpy()
    assert list(dives.columns) == ["node", "x", "y", "hx", "hy"]
    assert np.array_equal(dives["x"], bed.x[node]) and np.array_equal(dives["y"], bed.y[node])
    assert a_bed_lies_below(bed.x[node], bed.y[node]).all()
    assert len(np.unique(node)) == len(node) and not bed.of_place[node].any()
    head = dives[["hx", "hy"]].to_numpy()
    np.testing.assert_allclose(np.hypot(head[:, 0], head[:, 1]), 1.0, rtol=0, atol=1e-12)
    pieces = np.bincount(np.r_[bed.a, bed.b], minlength=len(bed.x))
    ends = np.flatnonzero((pieces == 1) & ~bed.of_place)
    above = a_bed_lies_below(bed.x[ends], bed.y[ends])
    assert len(ends) == bed.counts["ends_in_the_open"]
    count = int(above.sum())
    assert np.array_equal(node[:count], ends[above]) and count > 30
    assert len(node) - count == bed.counts["left_from_one_sided_lines"] > 5
    assert (pieces[node[count:]] >= 2).all()
    for number, (one_node, way) in enumerate(zip(node.tolist(), head)):
        rows = np.flatnonzero((bed.a == one_node) | (bed.b == one_node))
        others = np.where(bed.a[rows] == one_node, bed.b[rows], bed.a[rows])
        to = np.column_stack([bed.x[others], bed.y[others]]) - (
            bed.x[one_node],
            bed.y[one_node],
        )
        along = (to / np.hypot(to[:, 0], to[:, 1])[:, None]) @ way
        if number < count:
            assert along[0] == pytest.approx(-1.0, abs=1e-9)
        else:
            assert np.abs(along).min() < 1e-9


def test_an_end_above_no_bed_rises_where_one_lies_above(tissue_bed: beds.Bed) -> None:
    """Told that a bed lies above it, a bed hands on every end in the open that has no bed
    below as one that rises, by its node and its place, and leaves it an end of its own: whoever
    lays the bed ties it. The bed is the same in everything else, and without a word of a bed
    above no end rises."""
    bed = bed_of_the_tissue(rise=True)
    rises, dives = bed.rises, bed.dives
    node = rises["node"].to_numpy()
    assert list(rises.columns) == ["node", "x", "y"]
    assert np.array_equal(rises["x"], bed.x[node]) and np.array_equal(rises["y"], bed.y[node])
    pieces = np.bincount(np.r_[bed.a, bed.b], minlength=len(bed.x))
    ends = np.flatnonzero((pieces == 1) & ~bed.of_place)
    above_none = ~a_bed_lies_below(bed.x[ends], bed.y[ends])
    assert np.array_equal(node, ends[above_none]) and len(node) >= 3
    assert bed.counts["rose"] == len(node) and not set(node) & set(dives["node"])
    assert bed.counts["ends_in_the_open"] == len(ends)
    assert tissue_bed.counts == {**bed.counts, "rose": 0} and len(tissue_bed.rises) == 0
    as_it_is = dataclasses.replace(bed, rises=tissue_bed.rises, counts=tissue_bed.counts)
    assert digest(as_it_is) == digest(tissue_bed)
    # where a bed lies below everywhere every end leaves, and where none does all of them rise
    assert len(bed_of_the_tissue(rise=True, can_dive=everywhere).rises) == 0
    alone = bed_of_the_tissue(rise=True, can_dive=nowhere)
    assert alone.counts["rose"] == alone.counts["ends_in_the_open"] > 0 == len(alone.dives)


##############################################
# The gaps between the vessels of a bed      #
##############################################

# With these the gaps of a bed are crossed.
ACROSS: dict[str, Any] = dict(gap=0.7, gap_bow=0.004, gap_lumen=0.5, gap_lumen_sd=0.25)


@pytest.fixture(scope="module")
def crossed_bed() -> beds.Bed:
    """The bed of the planted tissue, its gaps crossed by fine capillaries, laid once."""
    with np.errstate(all="raise"):
        return bed_of_the_tissue(rule=numbers(**ACROSS))


@dataclasses.dataclass(frozen=True)
class Across:
    """The fine capillaries of a bed whose lines are those of another: the number of its nodes
    that are the other's too, which come first, its own pieces, by their numbers in the bed,
    and the capillary of each, by the least of its nodes."""

    known: int
    pieces: np.ndarray
    capillary: np.ndarray


def across_in(bed: beds.Bed, without: beds.Bed) -> Across:
    """The fine capillaries of ``bed``. Two of their own nodes that are joined belong to one."""
    known = len(without.x)
    own = np.flatnonzero((bed.a >= known) | (bed.b >= known))
    both = own[(bed.a[own] >= known) & (bed.b[own] >= known)]
    # a capillary that ends on another one is joined to a node of it that has two pieces of
    # the other: the numbers of its own nodes follow each other, those of the two do not
    next_to = both[np.abs(bed.a[both] - bed.b[both]) == 1]
    part = parts_of(len(bed.x), bed.a[next_to], bed.b[next_to])
    return Across(known, own, part[np.maximum(bed.a[own], bed.b[own])])


def way_to_the_nearest(
    bed: beds.Bed, banks: lines.Banks, x: np.ndarray, y: np.ndarray
) -> np.ndarray:
    """How far places lie from the nearest piece of a bed or of the vessels on which its lines
    stand, to within 0.5 um, mm."""
    pieces = standing_in(bed, banks)
    begin, way = pieces[:, :2], pieces[:, 2:] - pieces[:, :2]
    parts = np.ceil(np.hypot(*way.T) / 0.001).astype(int) + 1
    piece = np.repeat(np.arange(len(parts)), parts)
    share = (np.arange(len(piece)) - (np.cumsum(parts) - parts)[piece]) / (parts - 1)[piece]
    tree = cKDTree(begin[piece] + share[:, None] * way[piece])
    return tree.query(np.column_stack([x, y]))[0]


def test_with_its_gaps_crossed_a_bed_has_the_lines_that_it_had(
    tissue_bed: beds.Bed, crossed_bed: beds.Bed
) -> None:
    """The lines of a bed do not see the capillaries across its gaps: every node and every
    piece that the bed has without them stands in it, with its lumen, its name, its kind and
    its depth. What is new are chains of nodes behind those of the lines, one for every
    capillary that the bed counts, each of three pieces or more of about 0.012 mm."""
    known = len(tissue_bed.x)
    for column in ("x", "y", "of_place", "warp"):
        np.testing.assert_array_equal(
            getattr(crossed_bed, column)[:known], getattr(tissue_bed, column)
        )

    def rows(bed: beds.Bed, some: np.ndarray) -> set[tuple[Any, ...]]:
        a, b = np.sort(np.stack([bed.a, bed.b]), axis=0)
        columns = (a, b, bed.radius, bed.kind, bed.role, bed.pathway, bed.name)
        return set(zip(*(column[some].tolist() for column in columns)))

    across = across_in(crossed_bed, tissue_bed)
    of_the_lines = np.setdiff1d(np.arange(len(crossed_bed.a)), across.pieces)
    assert rows(crossed_bed, of_the_lines) == rows(tissue_bed, np.arange(len(tissue_bed.a)))
    assert tissue_bed.counts["across_gaps"] == 0
    many = np.unique(across.capillary, return_counts=True)[1]
    assert len(many) == crossed_bed.counts["across_gaps"] > 40 and many.min() >= 3
    a, b = crossed_bed.a[across.pieces], crossed_bed.b[across.pieces]
    long = np.hypot(crossed_bed.x[a] - crossed_bed.x[b], crossed_bed.y[a] - crossed_bed.y[b])
    assert 0.008 < np.median(long) < 0.016 and long.max() < 0.04


def test_the_ways_that_a_bed_asks_for_are_held_against_what_stands_in_lots(
    monkeypatch: pytest.MonkeyPatch, crossed_bed: beds.Bed
) -> None:
    """The gaps of a bed ask for many ways at once, thousands in the planted tissue and tens
    of thousands in a field, and the wider a gap the more parts of vessels lie near each. They
    are held against so many parts at a time, here 200, and no more than those of one way
    beyond, so that they take no more memory than that; and the bed is the same."""
    whole, one_by_one = lines._Standing._crossed, lines._cross
    asked, held, of_one = [], [], []

    def all_of_them(self: Any, begin: np.ndarray, end: np.ndarray) -> np.ndarray:
        asked.append(len(begin))
        return whole(self, begin, end)

    def a_lot(begin: np.ndarray, *others: np.ndarray) -> np.ndarray:
        if begin.ndim == 2:
            of_a_way = np.unique(begin, axis=0, return_counts=True)[1]
            held.append(len(begin))
            of_one.append(of_a_way.max(initial=0))
        return one_by_one(begin, *others)

    monkeypatch.setattr(lines, "_PARTS_AT_ONCE", 200)
    monkeypatch.setattr(lines._Standing, "_crossed", all_of_them)
    monkeypatch.setattr(lines, "_cross", a_lot)
    bed = bed_of_the_tissue(rule=numbers(**ACROSS))
    assert max(asked) > 1000 and len(held) > 10 * len(asked)
    # ways that begin at the middle of one gap are told apart by nothing here
    assert max(held) < 200 + max(of_one)
    for column in ("x", "y", "a", "b", "radius", "name"):
        np.testing.assert_array_equal(getattr(bed, column), getattr(crossed_bed, column))


def test_no_gap_is_crossed_where_an_artery_keeps_the_bed_away() -> None:
    """A gap is measured to the vessels on which the lines stand as to the lines, and the zone
    that an artery keeps free of the bed is none. So beside an artery with a zone of 0.05 mm
    a bed whose gaps are crossed has its fine capillaries outside that zone, but for one that
    cuts its border, and none runs along the artery."""
    artery = dataclasses.replace(LOW_ARTERY, free=0.05)
    banks = banks_of(artery, HIGH_VEIN)
    bare = laid(banks, numbers(), asked=20.0)
    crossed = laid(banks, numbers(**ACROSS), asked=20.0)
    assert crossed.counts["across_gaps"] >= 5
    from_the_axis = np.abs(crossed.y[len(bare.x) :] - artery.root[1])
    clear = artery.radius + artery.free
    assert from_the_axis.min() > 0.9 * clear
    assert (from_the_axis < clear).mean() < 0.1


def test_a_gap_stays_open_where_lines_are_left_out_for_what_is_asked() -> None:
    """Where a bed thins out and the lines cannot lie as far apart as they would have to,
    lines are left out, so that the bed holds what is asked. What that leaves open no fine
    capillary crosses again; where more is asked gaps are crossed in a bed that thins out as
    in another."""
    banks = banks_of(HIGH_VEIN)

    def length(asked: float, gap: float) -> tuple[float, int]:
        rule = numbers(**{**ACROSS, "gap": gap})
        bed = laid(banks, rule, asked=asked, thins=everywhere)
        a, b = (np.column_stack([bed.x, bed.y])[end] for end in (bed.a, bed.b))
        return float(np.hypot(*(a - b).T).sum()), bed.counts["across_gaps"]

    for asked in (1.5, 3.0):
        assert length(asked, 0.7) == (pytest.approx(length(asked, 0.0)[0]), 0)
    assert length(20.0, 0.7)[1] > 3


def test_gaps_that_wait_are_crossed_when_those_of_a_round_have_no_two_ends(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The gaps of a bed are asked in rounds, and one that lies near a wider one waits for it.
    Where none of the gaps of a round has two ends, on what stands of the bed or on the
    vessels, the next round comes all the same: what a box crosses does not hang on whether
    another gap lies far away in it."""
    two_ends, rounds = lines._two_ends, []

    def none_at_first(*args: Any) -> np.ndarray:
        ends = two_ends(*args)
        rounds.append(len(ends))
        return np.full_like(ends, -1) if len(rounds) <= 2 else ends

    monkeypatch.setattr(lines, "_two_ends", none_at_first)
    bed = bed_of_the_tissue(rule=numbers(**ACROSS))
    assert len(rounds) > 3 and rounds[0] == rounds[1] > 20
    assert bed.counts["across_gaps"] > 5


def test_a_bed_whose_lines_are_all_left_out_crosses_no_gap() -> None:
    """A bed without a line is no one gap: with every line left out nothing crosses it."""
    left = numbers(**ACROSS, left_out=1.0, left_out_most=0.0)
    bed = bed_of_the_tissue(rule=left)
    assert bed.counts["left_out"] > 100 and bed.counts["across_gaps"] == 0


def test_the_gaps_that_are_wide_for_their_place_are_crossed() -> None:
    """Where the lines of the planted tissue lie at the distance that is asked for, a round gap
    outside the inner edge of more than 0.7 of that distance is crossed: of the places that lie
    farther than that from every vessel hardly one is left, and with a share of 0.8 hardly one
    farther than 0.8 of it, but more of the others. The zone that an artery keeps free is no
    such place."""
    at = np.arange(0.1025, 1.5, 0.005)
    x, y = (axis.ravel() for axis in np.meshgrid(at, at, indexing="ij"))
    asked = 1.19 / asked_there(x, y)
    free = outside_a_circle(x, y)
    banks, far = planted()[0], {}
    for gap in (0.0, 0.7, 0.8):
        bed = bed_of_the_tissue(rule=numbers(**{**ACROSS, "gap": gap}, uneven=0.0))
        far[gap] = way_to_the_nearest(bed, banks, x, y) / asked
    # a gap that reaches over the inner edge is none
    clear = free > far[0.0] * asked + 0.005
    keeps = np.flatnonzero(banks.free > 0.0)
    tree = cKDTree(np.column_stack([banks.x, banks.y])[keeps])
    clear &= tree.query(np.column_stack([x, y]))[0] > (banks.radius + banks.free)[keeps].max()
    beyond = {
        (gap, share): int((clear & (far[gap] > share + 0.02)).sum())
        for gap in far
        for share in (0.7, 0.8)
    }
    assert beyond[0.0, 0.7] > 250 and beyond[0.0, 0.8] > 50
    assert beyond[0.7, 0.7] < 0.05 * beyond[0.0, 0.7]
    assert beyond[0.8, 0.8] < 0.05 * beyond[0.0, 0.8]
    assert beyond[0.8, 0.7] > 5 * beyond[0.7, 0.7]


def test_beside_a_crowd_of_vessels_a_gap_is_crossed_by_its_radius_alone() -> None:
    """Where little is asked of the lines they lie far apart, and a share of their distance
    leaves wide gaps. With a radius from which on every gap is crossed, 0.03 mm here, hardly a
    place is farther than that from every vessel, where hundreds are without it, and where
    much is asked, so that the share is the less, it changes nothing."""
    banks = banks_of(LOW_ARTERY, HIGH_VEIN)

    def far_places(bed: beds.Bed) -> int:
        at = np.arange(0.2025, 0.6, 0.005)
        x, y = (axis.ravel() for axis in np.meshgrid(at + 0.2, at, indexing="ij"))
        return int((way_to_the_nearest(bed, banks, x, y) > 0.03 + 0.002).sum())

    alone, with_a_radius = (
        numbers(**ACROSS, gap_most=most, uneven=0.0) for most in (0.0, 0.03)
    )
    few = [laid(banks, rule, asked=9.0) for rule in (alone, with_a_radius)]
    assert far_places(few[0]) > 400 and far_places(few[1]) < 0.05 * far_places(few[0])
    assert few[1].counts["across_gaps"] > 2 * few[0].counts["across_gaps"]
    # 0.7 of 1.19 / 30 mm is 0.028 mm, less than the radius
    many = [laid(banks, rule, asked=30.0) for rule in (alone, with_a_radius)]
    assert digest(many[0]) == digest(many[1]) and many[0].counts["across_gaps"] > 20


def test_a_wide_gap_is_none_where_little_is_asked_of_the_whole_bed() -> None:
    """``whole`` is what is asked of a bed with all that its branches bring. A gap wider than
    ``gap_most`` stays open where its radius is no more than the share ``gap`` of the distance
    at which lines alone would hold that. So with a whole that asks for much it is as without
    one, with one that is no more than what is asked of the lines the share alone counts, and
    in between a bed has few places farther than that share of the distance from every vessel,
    and more places farther than ``gap_most`` than without a whole. The unevenness of the
    distances is no part of it."""
    banks = banks_of(LOW_ARTERY, HIGH_VEIN)
    at = np.arange(0.2025, 0.6, 0.005)
    x, y = (axis.ravel() for axis in np.meshgrid(at + 0.2, at, indexing="ij"))

    def bed_of(most: float, whole: float | None, **given: Any) -> beds.Bed:
        rule = numbers(**ACROSS, gap_most=most, **{"uneven": 0.0, **given})
        told = {} if whole is None else {"whole": even(whole)}
        return laid(banks, rule, asked=9.0, **told)

    def beyond(bed: beds.Bed, radius: float) -> int:
        return int((way_to_the_nearest(bed, banks, x, y) > radius + 0.002).sum())

    none_told, much, no_more = (bed_of(0.03, whole) for whole in (None, 40.0, 9.0))
    assert digest(much) == digest(none_told) != digest(no_more)
    assert digest(no_more) == digest(bed_of(0.0, None))
    # 0.7 of 1.19 / 17 mm is 0.049 mm
    between = bed_of(0.03, 17.0)
    assert beyond(no_more, 0.049) > 100 and beyond(between, 0.049) < 5
    assert beyond(between, 0.03) > 10 * max(beyond(none_told, 0.03), 1)
    counts = [bed.counts["across_gaps"] for bed in (none_told, between, no_more)]
    assert counts == sorted(counts, reverse=True) and len(set(counts)) == 3
    # just below the distance at which the share is as much as the radius nothing changes,
    # though the distances of the lines go up and down by a fifth
    uneven = [bed_of(0.03, whole, uneven=0.2) for whole in (None, 0.7 * 1.19 / 0.03 + 0.01)]
    assert digest(uneven[0]) == digest(uneven[1])


# A square of 0.12 mm that four thin branches close, by its sides.
LEFT, RIGHT, LOW, HIGH = 0.90, 1.02, 0.30, 0.42


def the_square(free: float = 0.0) -> lines.Banks:
    """The branches that close the square. The one on its left is an artery that keeps a zone
    of ``free`` mm to itself."""
    left = Vessel(ARTERY, 0.005, (LEFT, LOW - 0.02), (LEFT, HIGH + 0.02), free=free)
    low = Vessel(ARTERY, 0.005, (LEFT - 0.02, LOW), (RIGHT + 0.02, LOW))
    high = Vessel(VEIN, 0.005, (LEFT - 0.02, HIGH), (RIGHT + 0.02, HIGH))
    right = Vessel(VEIN, 0.005, (RIGHT, LOW - 0.02), (RIGHT, HIGH + 0.02))
    return banks_of(left, low, high, right)


def beyond_the_square(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How far places lie outside the square, below 0 in it."""
    return np.maximum(np.maximum(LEFT - x, x - RIGHT), np.maximum(LOW - y, y - HIGH))


# In the square too little is asked for a line, and none comes near to it from outside.
IN_THE_SQUARE: dict[str, Any] = dict(
    stands=lambda x, y: np.abs(beyond_the_square(x, y) - 0.02) > 0.02,
    length=lambda x, y: np.where(beyond_the_square(x, y) > 0.0, 30.0, 1.0),
)


def ends_in_the_square(bed: beds.Bed) -> np.ndarray:
    """The nodes of a bed on its places at which a capillary ends that lies in the square."""
    inside = beyond_the_square(bed.x, bed.y) < -0.002
    a, b = bed.a, bed.b
    feet = (inside[a] & bed.of_place[b]) | (inside[b] & bed.of_place[a])
    on = np.unique(np.r_[a[feet], b[feet]])
    return on[bed.of_place[on]]


def test_a_gap_between_vessels_alone_is_crossed_from_one_of_them_to_another() -> None:
    """Four branches close a square of 0.12 mm in which too little is asked for a line, and no
    line comes nearer to them from outside than 0.04 mm. So no piece of the bed ends beside
    that gap, and the capillary that crosses it stands on the branches themselves, on one
    side and on the other; once what is left on its two sides is crossed as well hardly a
    place in the square is far from every vessel."""
    banks = the_square()
    rules = (numbers(gap=0.0), numbers(**ACROSS, gap_most=0.03))
    bare, crossed = (laid(banks, rule, **IN_THE_SQUARE) for rule in rules)
    assert not bare.of_place.any()
    assert not (beyond_the_square(bare.x, bare.y) < -0.002).any()
    on = ends_in_the_square(crossed)
    # one capillary goes from a vessel to that on the other side of the square
    across = np.ptp(crossed.x[on]) > 0.11 or np.ptp(crossed.y[on]) > 0.11
    assert (beyond_the_square(crossed.x, crossed.y) < -0.002).sum() > 10
    assert len(on) >= 2 and across
    at = np.arange(0.0025, 0.12, 0.005)
    x, y = (axis.ravel() for axis in np.meshgrid(LEFT + at, LOW + at, indexing="ij"))
    far = [way_to_the_nearest(bed, banks, x, y) for bed in (bare, crossed)]
    assert (far[0] > 0.032).sum() > 100 and (far[1] > 0.032).sum() < 5


def test_no_capillary_across_a_gap_ends_on_a_vessel_that_keeps_the_bed_away() -> None:
    """Of the vessels about a gap on which nothing stands those are asked on which a line can
    stand. Of the capillaries across the square one ends on the branch at its left; with a
    zone of 0.04 mm about that branch, wider than the strip in which a line is cut before a
    vessel, none does, though the middle of the gap lies outside the zone and capillaries
    cross the square between the other branches."""
    ends = {}
    for free in (0.0, 0.04):
        bed = laid(the_square(free), numbers(**ACROSS, gap_most=0.03), **IN_THE_SQUARE)
        ends[free] = bed.x[ends_in_the_square(bed)]
        assert len(ends[free]) >= 2, free
    assert np.isclose(ends[0.0], LEFT).any() and not np.isclose(ends[0.04], LEFT).any()


def test_a_capillary_across_a_gap_goes_from_a_line_to_a_bare_vessel(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Where a gap has no two ends among the nodes at which something of the bed ends, the
    vessels are asked together with these. Here three branches on which nothing stands and
    the lines on the right close a place of 0.12 by 0.16 mm: the first capillary across it
    goes from a node of a line to a branch."""
    left, right, low, high = 0.90, 1.02, 0.28, 0.44
    banks = banks_of(
        Vessel(ARTERY, 0.005, (left, low - 0.02), (left, high + 0.02)),
        Vessel(ARTERY, 0.005, (left - 0.02, low), (right, low)),
        Vessel(VEIN, 0.005, (left - 0.02, high), (right, high)),
    )

    def in_the_place(x: np.ndarray, y: np.ndarray, more: float = 0.0) -> np.ndarray:
        beside = (x > left - more) & (x < right) & (y > low - more) & (y < high + more)
        return np.asarray(beside)

    given = dict(
        stands=lambda x, y: in_the_place(x, y) | ~in_the_place(x, y, 0.04),
        length=lambda x, y: np.where(in_the_place(x, y, 0.04), 1.0, 30.0),
    )
    monkeypatch.setattr(lines, "_ROUNDS_OF_GAPS", 1)
    rules = (numbers(gap=0.0), numbers(**ACROSS, gap_most=0.03))
    bare, bed = (laid(banks, rule, **given) for rule in rules)
    known = set(zip(bare.x.tolist(), bare.y.tolist()))
    new = [at not in known for at in zip(bed.x.tolist(), bed.y.tolist())]
    own = np.array(new) & ~bed.of_place
    a, b = bed.a, bed.b
    joined = own[a] & own[b]
    part = parts_of(len(bed.x), a[joined], b[joined])
    (it,) = np.unique(part[own & in_the_place(bed.x, bed.y, -0.002)])
    of_it = own & (part == it)
    ends = np.r_[b[of_it[a] & ~own[b]], a[of_it[b] & ~own[a]]]
    assert len(ends) == 2 and bed.of_place[ends].sum() == 1


def test_near_the_inner_edge_every_gap_stays_open(tissue_bed: beds.Bed) -> None:
    """With ``gap_outside`` no gap is crossed whose middle lies nearer to the inner edge than
    that: a fine capillary comes no nearer than that less the radius of its gap, where without
    it many do; farther out as many stand as before, but for those beside the border."""
    rules = [numbers(**ACROSS, gap_outside=outside) for outside in (0.0, 0.2)]
    crossed = [bed_of_the_tissue(rule=rule) for rule in rules]
    known = len(tissue_bed.x)
    outside = [outside_a_circle(bed.x[known:], bed.y[known:]) for bed in crossed]
    widest = 0.7 * 1.19 / asked_there(*np.meshgrid(*[np.arange(0.0, 1.6, 0.05)] * 2)).min()
    assert (outside[0] < 0.1).sum() > 20 and outside[1].min() > 0.2 - 2 * widest
    assert (outside[1] < 0.15).sum() < 0.2 * (outside[0] < 0.15).sum()
    beyond = [(one > 0.35).sum() for one in outside]
    assert beyond[1] == pytest.approx(beyond[0], rel=0.1) and beyond[1] > 60


def test_near_the_inner_edge_a_gap_of_some_width_is_crossed_where_the_rule_has_it() -> None:
    """With a ``gap_edge`` a gap nearer to the inner edge than ``gap_outside`` is crossed as
    well, but only where its radius is above it: fewer than half as many places there lie
    farther than that from every vessel as with 0, and more of the narrower gaps stay open
    than where no such border is."""
    at = np.arange(0.1025, 1.5, 0.005)
    x, y = (axis.ravel() for axis in np.meshgrid(at, at, indexing="ij"))
    out, banks, wide, narrow = outside_a_circle(x, y), planted()[0], [], []
    for given in (dict(gap_outside=0.2), dict(gap_outside=0.2, gap_edge=0.04), {}):
        bed = bed_of_the_tissue(rule=numbers(**ACROSS, **given))
        far = way_to_the_nearest(bed, banks, x, y)
        # a gap that reaches over the inner edge is none
        near = (out < 0.18) & (out > far + 0.005)
        wide.append(int((near & (far > 0.042)).sum()))
        narrow.append(int((near & (far > 0.036)).sum()))
    assert wide[0] > 40 and wide[1] < 0.5 * wide[0]
    assert narrow[0] > narrow[1] > narrow[2]


def test_a_capillary_across_a_gap_ends_on_two_vessels_and_crosses_none(
    tissue_bed: beds.Bed, crossed_bed: beds.Bed
) -> None:
    """Every capillary across a gap runs from a node of the bed to another one, neither of
    them its own, so that no end is left in the open that was not; its nodes lie outside the
    inner edge; and none of its pieces crosses a piece of the bed or of a vessel."""
    bed, across = crossed_bed, across_in(crossed_bed, tissue_bed)
    a, b = bed.a[across.pieces], bed.b[across.pieces]
    pieces_at = np.bincount(np.r_[bed.a, bed.b], minlength=len(bed.x))
    assert pieces_at[across.known :].min() == 2
    for capillary in np.unique(across.capillary)[:200]:
        some = across.capillary == capillary
        nodes, many = np.unique(np.r_[a[some], b[some]], return_counts=True)
        ends = nodes[many == 1]
        assert len(ends) == 2 and len(nodes) == some.sum() + 1
    assert outside_a_circle(bed.x[across.known :], bed.y[across.known :]).min() > 0.0
    standing = standing_in(bed, planted()[0])
    ends = np.column_stack([bed.x[a], bed.y[a], bed.x[b], bed.y[b]])
    for one in ends:
        low, high = np.minimum(one[:2], one[2:]), np.maximum(one[:2], one[2:])
        near = (np.minimum(standing[:, :2], standing[:, 2:]) <= high).all(axis=1)
        near &= (np.maximum(standing[:, :2], standing[:, 2:]) >= low).all(axis=1)
        same = (standing == one).all(axis=1) | (standing == one[[2, 3, 0, 1]]).all(axis=1)
        assert not crosses(one[:2], one[2:], standing[near & ~same])


def test_the_lumen_of_a_capillary_across_a_gap(
    tissue_bed: beds.Bed, crossed_bed: beds.Bed
) -> None:
    """A capillary across a gap has ``gap_lumen`` capillary lumens times a number of its own,
    one between two junctions, whose logarithm has the spread ``gap_lumen_sd`` and lies within
    two of it; and it is wider near a wall and at the inner edge as a line is there."""
    bed, across = crossed_bed, across_in(crossed_bed, tissue_bed)
    a, b = bed.a[across.pieces], bed.b[across.pieces]
    x, y = 0.5 * (bed.x[a] + bed.x[b]), 0.5 * (bed.y[a] + bed.y[b])
    off, _ = beyond_the_walls(planted()[0], x, y)
    of_a_foot = 1.0 + 0.0816 * np.exp(-off / 0.055)
    near_the_edge = outside_a_circle(x, y) / 0.20
    wide = np.maximum(of_a_foot, 1.0 + 0.18 * np.exp(-(near_the_edge**2)))
    own = bed.radius[across.pieces] / (0.5 * LUMEN * 0.5 * wide)
    # the way to a wall is not read beyond four times ``foot_mm``
    middle = off < 0.2
    assert middle.sum() > 200
    numbers_of = np.log(own[middle])
    # the wall is taken from the nodes of the vessels here, and from their pieces there
    assert np.abs(numbers_of).max() < 2 * 0.25 + 0.02
    one = {
        strand: np.ptp(numbers_of[bed.strand[across.pieces][middle] == strand])
        for strand in np.unique(bed.strand[across.pieces][middle])
    }
    assert max(one.values()) < 0.03 and len(one) > 40
    first = np.unique(bed.strand[across.pieces][middle], return_index=True)[1]
    assert np.std(numbers_of[first]) == pytest.approx(0.25, rel=0.25)
    assert abs(np.mean(numbers_of[first])) < 0.08
    # all alike without a spread
    alike = bed_of_the_tissue(rule=numbers(**{**ACROSS, "gap_lumen_sd": 0.0}))
    own = alike.radius[across.pieces] / (0.5 * LUMEN * 0.5 * wide)
    np.testing.assert_allclose(own[middle], 1.0, rtol=0.02)


def test_two_boxes_cross_the_same_gaps(crossed_bed: beds.Bed) -> None:
    """The planted tissue in a box that is larger by 0.8 mm on every side has the same fine
    capillaries as the smaller one from 0.45 mm inside this on: what crosses a gap follows
    from what stands about it, and from what crosses the next."""
    larger = bed_of_the_tissue(box=(-0.8, 2.4, -0.8, 2.4), rule=numbers(**ACROSS))
    inside = (0.45, 1.15, 0.45, 1.15)
    ours, theirs = held_in(crossed_bed, inside), held_in(larger, inside)
    assert ours["lines"] == theirs["lines"] and len(ours["lines"]) > 400


##############################################
# Gaps that open after a bed was laid        #
##############################################


def vessels_beside(banks: lines.Banks) -> tuple[np.ndarray, np.ndarray]:
    """The places at which the pieces of the vessels begin and end, from every node to its
    parent."""
    at, node = np.column_stack([banks.x, banks.y]), np.flatnonzero(banks.parent >= 0)
    return at[node], at[banks.parent[node]]


def all_of(banks: lines.Banks) -> np.ndarray:
    """That every bank of a bed stands."""
    return np.ones(len(banks.x), dtype=bool)


@dataclasses.dataclass(frozen=True)
class Opened:
    """The bed of the planted tissue, what it handed on, the middles of the holes that were
    made in it later, the numbers of the pieces that stayed, and what crossed the holes."""

    bed: beds.Bed
    gaps: lines.Gaps
    holes: np.ndarray
    stays: np.ndarray
    found: lines.Crossings

    @property
    def nodes(self) -> np.ndarray:
        """The nodes of the bed and behind them those of what crosses the holes, (n, 2)."""
        x, y = np.r_[self.bed.x, self.found.x], np.r_[self.bed.y, self.found.y]
        return np.column_stack([x, y])


def opened_about(bed: beds.Bed, gaps: lines.Gaps, holes: np.ndarray) -> Opened:
    """The planted bed without its pieces within 0.065 mm of some places, and what crosses
    the holes."""
    at, (banks, _) = np.column_stack([bed.x, bed.y]), planted()
    middle = 0.5 * (at[bed.a] + at[bed.b])
    away = np.hypot(*np.moveaxis(middle[:, None] - holes[None], 2, 0)).min(axis=1)
    stays = np.flatnonzero(away >= 0.065)
    with np.errstate(all="raise"):
        found = gaps.crossed(
            at, bed.a[stays], bed.b[stays], *vessels_beside(banks), all_of(banks)
        )
    return Opened(bed, gaps, holes, stays, found)


@pytest.fixture(scope="module")
def opened() -> Opened:
    """The planted bed with a hole about every one of some of its pieces, which lie 0.25 mm
    from each other at least and away from the walls, the inner edge and the border of the
    box, and the holes crossed."""
    told: list[lines.Gaps] = []
    with np.errstate(all="raise"):
        bed = bed_of_the_tissue(rule=numbers(**ACROSS), keeps=told.append)
        (gaps,), (banks, _) = told, planted()
        at = np.column_stack([bed.x, bed.y])
        middle = 0.5 * (at[bed.a] + at[bed.b])
        inside = ((middle > 0.3) & (middle < 1.3)).all(axis=1)
        inside &= outside_a_circle(*middle.T) > 0.12
        inside &= beyond_the_walls(banks, *middle.T)[0] > 0.06
        holes = np.zeros((0, 2))
        for place in middle[inside]:
            if not len(holes) or np.hypot(*(holes - place).T).min() > 0.25:
                holes = np.vstack([holes, place])
    return opened_about(bed, gaps, holes)


@pytest.fixture(scope="module")
def opened_beside(opened: Opened) -> Opened:
    """The same with holes about 0.05 mm beyond the walls of the vessels, of those on which a
    line can stand as of the artery that keeps a zone free of lines."""
    bed, (banks, _) = opened.bed, planted()
    at, bearing = np.column_stack([bed.x, bed.y]), banks.free == 0.0
    middle = 0.5 * (at[bed.a] + at[bed.b])
    holes = []
    for some, least, every in ((bearing, 0.2, 12), (~bearing, 0.13, 6)):
        beside = np.abs(beyond_the_walls(banks.taken(some), *middle.T)[0] - 0.05) < 0.01
        beside &= ((middle > (0.2, least)) & (middle < 1.4)).all(axis=1)
        beside &= outside_a_circle(*middle.T) > 0.12
        holes.append(middle[beside][::every])
    return opened_about(bed, opened.gaps, np.vstack(holes))


def test_a_bed_hands_on_once_what_the_rule_of_its_gaps_reads(
    tissue_bed: beds.Bed, crossed_bed: beds.Bed, opened: Opened
) -> None:
    """Where gaps are crossed ``keeps`` is told once what their rule reads, and not at all
    where none is; the bed is the same to the last bit. While all of it stands nothing is
    left to cross."""
    assert digest(opened.bed) == digest(crossed_bed)
    assert opened.gaps.rule == numbers(**ACROSS)
    told: list[lines.Gaps] = []
    assert digest(bed_of_the_tissue(keeps=told.append)) == digest(tissue_bed) and not told
    at, (banks, _) = np.column_stack([crossed_bed.x, crossed_bed.y]), planted()
    beside = (*vessels_beside(banks), all_of(banks))
    none = opened.gaps.crossed(at, crossed_bed.a, crossed_bed.b, *beside)
    assert none.count == 0
    of_what = {entry.name for entry in dataclasses.fields(none)} - {"count"}
    assert of_what == {"x", "y", "depth", "warp", "a", "b", "lumens", "name"}
    assert all(len(getattr(none, of)) == 0 for of in of_what)


def test_a_gap_that_opens_later_is_crossed(opened: Opened) -> None:
    """Every hole that was made is crossed, and nothing else is: at the middle of each the way
    to the nearest vessel is a fraction of what it was, and every node that is new lies in a
    hole or beside it."""
    bed, found, count = opened.bed, opened.found, len(opened.bed.x)
    assert len(opened.holes) >= 8 and len(found.x) > 3 * len(opened.holes)
    a, b = np.r_[bed.a[opened.stays], found.a], np.r_[bed.b[opened.stays], found.b]
    x, y = opened.nodes.T
    before = dataclasses.replace(bed, a=bed.a[opened.stays], b=bed.b[opened.stays])
    after = dataclasses.replace(bed, x=x, y=y, a=a, b=b)
    was, now = (
        way_to_the_nearest(one, planted()[0], *opened.holes.T) for one in (before, after)
    )
    assert was.min() > 0.04 and now.max() < 0.02
    away = np.hypot(*np.moveaxis(opened.nodes[count:, None] - opened.holes[None], 2, 0))
    assert away.min(axis=1).max() < 0.13


@pytest.mark.parametrize("where", ["opened", "opened_beside"])
def test_what_crosses_a_gap_that_opened_joins_two_vessels_that_stand(
    where: str, request: pytest.FixtureRequest
) -> None:
    """A capillary across a gap that opened later runs from a node on which a piece of the bed
    stands to another one, by nodes of its own behind those that were given; its pieces cross
    nothing that stands, no line and no vessel beside the bed, and none of each other."""
    opened: Opened = request.getfixturevalue(where)
    bed, found, count = opened.bed, opened.found, len(opened.bed.x)
    assert found.count > 5
    pieces_at = np.bincount(np.r_[found.a, found.b], minlength=count + len(found.x))
    assert (pieces_at[count:] >= 2).all()
    ends = np.flatnonzero(pieces_at[:count])
    standing = np.r_[bed.a[opened.stays], bed.b[opened.stays]]
    assert np.isin(ends, standing).all()
    # each has one piece more than it has nodes of its own
    assert found.count == len(found.a) - len(found.x)
    old = np.column_stack([bed.a[opened.stays], bed.b[opened.stays]])
    begin, end = vessels_beside(planted()[0])
    at = opened.nodes
    every = np.vstack(
        [
            np.column_stack([begin, end]),
            at[old].reshape(-1, 4),
            at[np.column_stack([found.a, found.b])].reshape(-1, 4),
        ]
    )
    for one in every[-len(found.a) :]:
        low, high = np.minimum(one[:2], one[2:]), np.maximum(one[:2], one[2:])
        near = (np.minimum(every[:, :2], every[:, 2:]) <= high).all(axis=1)
        near &= (np.maximum(every[:, :2], every[:, 2:]) >= low).all(axis=1)
        same = (every == one).all(axis=1)
        assert not crosses(one[:2], one[2:], every[near & ~same])


def test_what_crosses_a_gap_that_opened_comes_from_a_vessel_as_a_line_does(
    opened_beside: Opened,
) -> None:
    """The nodes of a capillary across a gap that opened later lie at the depth of the bed, and
    within ``sink`` beyond the wall of a vessel on which a line can stand they come from there
    to the axis of that vessel, in even steps of the way, as those of a line do; they take
    ``waviness`` of the share that the tissue has there. A vessel that no longer stands gives
    them no depth: where all are gone every node lies at the depth of the bed, and nothing else
    of the capillaries is another. Nor does the artery that keeps a zone free of lines, however
    near a capillary comes to it."""
    bed, found, stays = opened_beside.bed, opened_beside.found, opened_beside.stays
    (banks, _), whole, x, y = planted(), numbers(**ACROSS), found.x, found.y
    due, comes = depth_beside_the_banks(banks, x, y, whole)
    keeps_a_zone = banks.taken(banks.free > 0.0)
    at_the_zone = ~comes & (beyond_the_walls(keeps_a_zone, x, y)[0] < whole.sink)
    assert comes.sum() > 20 and (~comes).sum() > 20 and at_the_zone.sum() > 5
    np.testing.assert_allclose(found.depth, due, rtol=0, atol=1e-12)
    np.testing.assert_allclose(
        found.warp, whole.waviness * wavy_there(x, y), rtol=0, atol=1e-12
    )
    assert np.abs(due - deep_there(x, y))[comes].max() > 0.003

    at = np.column_stack([bed.x, bed.y])
    given = (at, bed.a[stays], bed.b[stays], *vessels_beside(banks))
    gone = opened_beside.gaps.crossed(*given, ~all_of(banks))
    np.testing.assert_array_equal(gone.depth, deep_there(x, y))
    # only the vessels that still stand
    some = np.arange(len(banks.x)) % 2 == 0
    half, _ = depth_beside_the_banks(banks.taken(some), x, y, whole)
    assert (np.abs(half - due) > 1e-4).any()
    left = opened_beside.gaps.crossed(*given, some)
    np.testing.assert_allclose(left.depth, half, rtol=0, atol=1e-12)
    for other in (gone, left):
        for name in ("x", "y", "warp", "a", "b", "lumens", "name"):
            np.testing.assert_array_equal(getattr(other, name), getattr(found, name))
        assert other.count == found.count > 5


def test_the_lumen_and_the_name_of_what_crosses_a_gap_that_opened(opened: Opened) -> None:
    """The pieces of one capillary have one lumen, ``gap_lumen`` capillary lumens times a
    number whose logarithm has the spread ``gap_lumen_sd`` and lies within two of it, whatever
    is near; and a piece is named like every piece of the bed, by the key of the bed and by the
    1 um cell of its middle."""
    found, at = opened.found, opened.nodes
    middle = 0.5 * (at[found.a] + at[found.b])
    named = tissue.hash_u64(
        opened.gaps.key, tissue.STREAMS["lumen"], *tissue.cell_names(*middle.T)
    )
    np.testing.assert_array_equal(found.name, named)
    of_the_bed = np.column_stack([opened.bed.x, opened.bed.y])
    middle = 0.5 * (of_the_bed[opened.bed.a] + of_the_bed[opened.bed.b])
    named = tissue.hash_u64(
        opened.gaps.key, tissue.STREAMS["lumen"], *tissue.cell_names(*middle.T)
    )
    np.testing.assert_array_equal(opened.bed.name, named)
    strand = beds.chains(len(at), found.a, found.b, np.arange(len(at)) < len(opened.bed.x))[0]
    number = np.log(found.lumens / ACROSS["gap_lumen"]) / ACROSS["gap_lumen_sd"]
    assert np.abs(number).max() <= 2.0 + 1e-12 and np.std(number) > 0.5
    for one in np.unique(strand):
        assert np.ptp(found.lumens[strand == one]) == 0.0
    assert len(np.unique(found.lumens)) == len(np.unique(strand)) >= found.count


##############################################
# One bed, however it is asked for           #
##############################################

# What a bed says of a node and of a piece, apart from their places.
PER_NODE = ("depth", "warp", "lean", "way_out", "of_place")
PER_PIECE = ("radius", "kind", "role", "pathway", "factor", "name", "strand")
Held = dict[str, set[tuple[Any, ...]]]


def held_in(bed: beds.Bed, box: Box) -> Held:
    """What a bed holds in a box, whatever the order of its rows: its ``lines``, the pieces
    with their middle in the box as the places of their two nodes and all that the bed says
    of a piece, once as they lie and once as the ``blood`` runs through them; its ``nodes``
    with all that it says of a node; and the places at which lines leave the plane, with
    their directions (``dives``). Every number to a millionth, a name in full."""

    def rows(x: np.ndarray, y: np.ndarray, *columns: np.ndarray) -> set[tuple[Any, ...]]:
        inside = (x > box[0]) & (x < box[1]) & (y > box[2]) & (y < box[3])
        values = [column[inside] for column in (x, y, *columns)]
        values = [v.round(6) if v.dtype.kind == "f" else v for v in values]
        # what is no number is not equal to itself
        some = zip(*(column.tolist() for column in values))
        return {tuple(None if one != one else one for one in row) for row in some}

    a, b = bed.a, bed.b
    ends = np.stack([bed.x[a], bed.y[a], bed.x[b], bed.y[b]])
    turned = (ends[0] > ends[2]) | ((ends[0] == ends[2]) & (ends[1] > ends[3]))
    as_they_lie = np.where(turned, ends[[2, 3, 0, 1]], ends)
    middle = 0.5 * (ends[0] + ends[2]), 0.5 * (ends[1] + ends[3])
    of_a_piece = [getattr(bed, entry) for entry in PER_PIECE]
    dives = [bed.dives[column].to_numpy() for column in ("x", "y", "hx", "hy")]
    return dict(
        lines=rows(*middle, *as_they_lie, *of_a_piece),
        blood=rows(*middle, *ends, *of_a_piece),
        nodes=rows(bed.x, bed.y, *(getattr(bed, entry) for entry in PER_NODE)),
        dives=rows(*dives),
    )


def digest(bed: beds.Bed) -> str:
    """The SHA-256 of a bed: of every array and table of it, with their types and shapes, and
    of its counts."""
    told = hashlib.sha256()
    for entry in dataclasses.fields(bed):
        value = getattr(bed, entry.name)
        if isinstance(value, dict):
            told.update(repr(sorted(value.items())).encode())
            continue
        columns = [value] if isinstance(value, np.ndarray) else [value[c] for c in value]
        for column in map(np.asarray, columns):
            told.update(str((entry.name, column.dtype.str, column.shape)).encode())
            told.update(np.ascontiguousarray(column).tobytes())
    return told.hexdigest()


def test_two_boxes_hold_the_same_lines_where_they_overlap(tissue_bed: beds.Bed) -> None:
    """The planted tissue in a box that is larger by 0.8 mm on every side: from 0.35 mm inside
    the smaller box on the lines are the same, with their lumens and names, and from 0.4 mm on
    also the way of the blood, the depths and the places at which lines leave the plane; at
    the border of the smaller box a quarter of its pieces are others. A box gives the whole
    tiles that hold it: one inside the same tiles gives the same bed bit for bit."""
    larger = bed_of_the_tissue(box=(-0.8, 2.4, -0.8, 2.4))

    def inside(by: float) -> tuple[Held, Held]:
        box = (by, 1.6 - by, by, 1.6 - by)
        return held_in(tissue_bed, box), held_in(larger, box)

    ours, theirs = inside(0.35)
    assert ours["lines"] == theirs["lines"] and len(ours["lines"]) > 800
    ours, theirs = inside(0.4)
    assert ours == theirs and min(map(len, ours.values())) > 10
    ours, theirs = inside(0.0)
    assert len(ours["lines"] - theirs["lines"]) > 0.15 * len(ours["lines"])
    same_tiles = bed_of_the_tissue(box=(0.1, 1.5, 0.7, 1.3))
    assert digest(same_tiles) == digest(tissue_bed)


def test_two_boxes_hold_the_same_lumens_of_whole_lines() -> None:
    """Where the strands of a line share their numbers a lumen follows from what stands
    farther off: from the strands that begin within three times ``lumen_along`` along the
    line, each as long as it is. With 0.06 mm the planted tissue in two boxes, the one larger
    by 0.8 mm on every side, has the same lumens about the inner edge, 0.44 mm and more
    inside the smaller, to the last digit; at the border of the smaller they are others."""
    rule = numbers(lumen_sd=0.2, lumen_along=0.06, lumen_tie=0.7)
    assert rule.shared_within == pytest.approx(0.18)
    found = [
        bed_of_the_tissue(rule=rule, box=box) for box in (ABOUT_THE_RING, (-0.8, 2.4) * 2)
    ]

    def lumens(bed: beds.Bed, within: float) -> dict[tuple[float, ...], float]:
        x, y = 0.5 * (bed.x[bed.a] + bed.x[bed.b]), 0.5 * (bed.y[bed.a] + bed.y[bed.b])
        inside = np.maximum(np.abs(x - 0.8), np.abs(y - 0.8)) < within
        return dict(zip(zip(x[inside].tolist(), y[inside].tolist()), bed.radius[inside]))

    ours, theirs = (lumens(bed, 0.36) for bed in found)
    assert ours == theirs and len(ours) > 300
    ours, theirs = (lumens(bed, 0.8) for bed in found)
    both = [middle for middle in ours if middle in theirs]
    assert len(both) > 1_000 and any(ours[middle] != theirs[middle] for middle in both)


def test_a_line_does_not_hang_on_the_tile_in_which_it_lies(
    monkeypatch: pytest.MonkeyPatch, tissue_bed: beds.Bed
) -> None:
    """The lines are found in one tile of 160 cells a side after the other, with 48 cells more
    on every side of it. With twice as many the planted tissue has the same lines, piece for
    piece: the filters see nothing beyond."""
    monkeypatch.setattr(lines, "_PAD", 96)
    assert as_pieces(bed_of_the_tissue()) == as_pieces(tissue_bed)


def test_the_banks_in_another_order_give_the_same_lines(tissue_bed: beds.Bed) -> None:
    """The banks handed over in another order, with their places, and the links in another
    one, are the same vessels: every piece, every node and every place at which a line leaves
    the plane is the same, and so are the counts."""
    banks, places = planted()
    everything = (-9.0, 9.0, -9.0, 9.0)
    shuffle = np.random.default_rng(7)
    order = shuffle.permutation(len(banks.x))
    number = np.empty(len(order), dtype=np.int64)
    number[order] = np.arange(len(order))
    links = places.links.iloc[shuffle.permutation(RING)].reset_index(drop=True)
    links = links.assign(a=number[links["a"]], b=number[links["b"]])
    other = banks.taken(order)
    again = bed_of_the_tissue(
        banks=other, places=places_of(other, node=places.node[order], links=links)
    )
    assert held_in(again, everything) == held_in(tissue_bed, everything)
    assert again.counts == tissue_bed.counts and digest(again) != digest(tissue_bed)


# What a process of its own runs to lay the bed of the planted tissue with the helpers of this
# file. It is given where the package and the tests lie, and prints the digest.
IN_A_PROCESS = """
import sys
sys.path[:0] = sys.argv[1:3]
import test_retina_lines as tests
print(tests.digest(tests.bed_of_the_tissue()))
"""


def test_a_process_of_its_own_lays_the_same_bed(tissue_bed: beds.Bed) -> None:
    """The bed of the planted tissue from a fresh process, whose numpy warns where that of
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
    assert run.stdout.strip().splitlines()[-1] == digest(tissue_bed)


def test_a_bed_draws_no_number_and_leaves_what_it_is_given(tissue_bed: beds.Bed) -> None:
    """Laying a bed moves neither the generator of numpy nor that of Python, reads neither,
    and writes to nothing that it is given."""
    banks, places = planted()
    given = [getattr(banks, entry.name) for entry in dataclasses.fields(banks)]
    given += [places.xy, places.what, places.port, places.node]
    kept = [values.copy() for values in given]
    links = places.links.copy()
    for values in given:
        values.setflags(write=False)
    np.random.seed(5)
    random.seed(5)
    before = (np.random.get_state()[1].tolist(), random.getstate())
    again = bed_of_the_tissue(banks=banks, places=places)
    assert (np.random.get_state()[1].tolist(), random.getstate()) == before
    assert digest(again) == digest(tissue_bed)
    for values, then in zip(given, kept):
        assert np.array_equal(values, then, equal_nan=values.dtype.kind == "f")
    pd.testing.assert_frame_equal(places.links, links)


def how_numbers_are_computed_here() -> str:
    """The SHA-256 of what the numerical libraries give here for the functions that a bed in
    lines takes from them, each of numbers that are hashes: the functions and powers of
    numpy, the normal quantile, a noise of the tissue, the Fourier transforms, the filters
    and the interpolation of scipy, the middles of the ridges of scikit-image and the
    distances of a KD tree. Where one of them has another last digit this is another one."""
    many = np.arange(20_000)
    u, v, w = (tissue.hash01(KEY, 7, many, draw, any_stream=True) for draw in range(3))
    turn, long = 6.5 * (u - 0.5), 0.004 + 1.6 * v
    found = [np.sin(turn), np.cos(turn), np.arctan2(u - 0.5, v - 0.5), np.hypot(u, w)]
    found += [np.exp(turn), np.log(long), np.sqrt(long), long**u, np.angle(np.exp(2j * turn))]
    waves = tissue.waves(KEY, tissue.STREAMS["line_patch"], (0.35, 0.80), component=0)
    found.append(tissue.noise(np.column_stack([u, v]), waves))
    side = np.arange(256)
    white = tissue.hash_normal(KEY, tissue.STREAMS["line_noise"], side[:, None], side[None])
    spectrum = fft.rfft2(white)
    found += [white, spectrum.real, spectrum.imag]
    smooth = fft.irfft2(spectrum * np.exp(-((np.hypot(*np.ogrid[:256, :129]) / 40.0) ** 2)))
    found += [smooth, ndimage.gaussian_filter(smooth**2, 12.0, truncate=4.0)]
    found.append(
        ndimage.map_coordinates(smooth, 200.0 * np.stack([u, v]), order=1, mode="nearest")
    )
    found.append(skeletonize(smooth > 0.0).astype(float))
    away, _ = cKDTree(np.column_stack([u, v])).query(np.column_stack([v, w]), k=3)
    told = hashlib.sha256()
    for numbers_found in (*found, away):
        told.update(np.ascontiguousarray(numbers_found, dtype="<f8").tobytes())
    return told.hexdigest()


# The bed of the planted tissue, held as it is. A change of the module that is not meant to
# change beds leaves all of it. When the pattern is meant to change (the order or the
# arithmetic of a step, a draw, a stream, a number that stands in the module), every bed of
# every eye is another one: the change says so, and digest and counts are measured again. A
# number of the pattern that is set anew moves nothing here, because this bed is laid with the
# numbers of this file. It is the bed of a time when the directions strayed at the inner edge
# as they do elsewhere: with ``edge_calm`` 0, as here, nothing of that rule acts.
#
# The digest is asked where numbers are computed as where it was taken, which the second entry
# says; the counts everywhere, with room for a line more or less. In 24 trials in which a
# fifth of all last digits was moved at random (``OtherLastDigits``) no line was another one,
# and in four in which every number was off by about a hundred-thousandth of itself none was
# either; the first are where they are off by a ten-thousandth.
THE_BED_OF_THE_TISSUE: dict[str, Any] = dict(
    sha256="ca728523bb085512130fdf13b256984a195aba9fb462df409d39862217cddd25",
    computed="32f807c7772058e449feab66ea20bf60948eeab4ac48ad98d8b3d7897f1eb27e",
    lines_mm=42.38414149219666,
    counts=dict(
        across_gaps=0,
        ends_in_the_open=112,
        feet=114,
        from_ends_to_lines=3,
        from_ends_to_vessels=1,
        joined_ahead=306,
        kept_from_crossing=12,
        left_from_one_sided_lines=12,
        left_out=7,
        left_the_plane=121,
        nodes_of_lines=3949,
        pieces_kept=4219,
        rose=0,
        strands=594,
        tied_to_others=2,
    ),
)


def close_to_the_pin(bed: beds.Bed) -> None:
    """Hold a bed to the counts of the bed that is held here, with room for a line more or
    less."""
    held = THE_BED_OF_THE_TISSUE
    assert set(bed.counts) == set(held["counts"])
    for name, count in held["counts"].items():
        room = 12 if name in ("nodes_of_lines", "pieces_kept") else 3
        assert bed.counts[name] == pytest.approx(count, abs=room), name
    assert float(lines_of(bed).long.sum()) == pytest.approx(held["lines_mm"], abs=0.1)


def test_the_bed_of_the_planted_tissue_is_held_as_it_is(tissue_bed: beds.Bed) -> None:
    """The bed of the planted tissue by its counts, and by its digest where numbers are
    computed as where that was taken: what ``THE_BED_OF_THE_TISSUE`` says is measured again
    when the pattern is meant to change."""
    held, here = THE_BED_OF_THE_TISSUE, how_numbers_are_computed_here()
    print(f"\nnumbers are computed as {here[:16]} here, the bed is {digest(tissue_bed)[:16]}")
    close_to_the_pin(tissue_bed)
    if here == held["computed"]:
        assert tissue_bed.counts == held["counts"]
        assert digest(tissue_bed) == held["sha256"]


class OtherLastDigits:
    """A module of numbers whose functions of ``names`` give another last digit for a fifth
    of their results, drawn at random: what another numerical library could give. Everything
    else is that of the module."""

    def __init__(self, module: Any, names: tuple[str, ...], seed: int) -> None:
        self.module, self.names = module, names
        self.draw, self.moved = np.random.default_rng(seed), 0

    def __getattr__(self, name: str) -> Any:
        function = getattr(self.module, name)
        if name not in self.names:
            return function

        def with_other_digits(*given: Any, **more: Any) -> Any:
            result = np.array(function(*given, **more))
            # a complex number is two numbers
            parts = np.atleast_1d(result).view(np.float64)
            draw = self.draw.random(parts.shape)
            moves = (draw < 0.2) & (parts != 0.0)
            beside = np.where(draw < 0.1, -np.inf, np.inf)
            parts[moves] = np.nextafter(parts, beside)[moves]
            self.moved += int(moves.sum())
            return result[()]

        return with_other_digits


def test_other_last_digits_move_no_line(
    monkeypatch: pytest.MonkeyPatch, tissue_bed: beds.Bed
) -> None:
    """Another numerical library gives an exponential, an arc tangent or a Fourier transform
    another last digit now and then. Where every fifth result has one, the lines of the
    planted tissue are the lines that they were, node for node within a millionth of a
    millimetre: a cell would have to lie at its level to nearly the last digit to be another
    one. All but a few of them, should a machine have such a cell."""
    names = ("exp", "log", "cos", "sin", "arctan2", "hypot", "angle")
    others = {
        "np": OtherLastDigits(np, names, 1),
        "fft": OtherLastDigits(fft, ("rfft2", "irfft2"), 2),
        "ndimage": OtherLastDigits(ndimage, ("gaussian_filter", "map_coordinates"), 3),
    }
    for name, module in others.items():
        monkeypatch.setattr(lines, name, module)
    other = bed_of_the_tissue()
    assert all(module.moved > 50_000 for module in others.values())
    close_to_the_pin(other)
    ours, theirs = (np.column_stack([bed.x, bed.y]) for bed in (tissue_bed, other))
    away, _ = cKDTree(theirs).query(ours)
    assert (away > 1e-6).sum() <= 12


def test_the_defaults_of_the_rule_lay_such_a_bed_as_well() -> None:
    """Without a rule a bed is laid with the defaults of :class:`lines.Rule`, whatever these
    are: it has lines that stand on the vessels, and every number of it is finite. Nothing
    here holds a default."""
    bed = bed_of_the_tissue(rule=None)
    assert digest(bed) == digest(bed_of_the_tissue(rule=lines.Rule()))
    assert bed.counts["nodes_of_lines"] > 500 and bed.counts["feet"] > 20
    new = ~bed.of_place
    for values in (bed.x, bed.y, bed.radius, bed.lean, bed.depth[new], bed.warp[new]):
        assert np.isfinite(values).all()
    assert bed.radius.min() > 0.0


@pytest.mark.parametrize(
    "what, given",
    (
        ("nothing stands", dict(stands=nowhere)),
        ("no ridge is as high", dict(rule=numbers(level=50.0))),
        ("no lines are as long together", dict(rule=numbers(shortest=1e3))),
        ("all are left out", dict(rule=numbers(left_out=1.0, left_out_most=0.0))),
    ),
)
def test_where_no_line_can_be_laid_the_bed_has_none(what: str, given: dict[str, Any]) -> None:
    """Where a line may stand nowhere, where no ridge is as high as asked, where all lines are
    shorter together than ``shortest`` and where all are left out, a bed has no line and no
    error: every array of it is there, of its type and without an entry. The links between
    the places stay, with the places that they join, and so does the capillary from the end of
    a branch to the vein that is close before it."""
    empty = laid(banks_of(*ASLANT), **{"rule": numbers(), **given})
    whole = laid(banks_of(*ASLANT), numbers())
    for entry in dataclasses.fields(beds.Bed):
        none, some = getattr(empty, entry.name), getattr(whole, entry.name)
        if entry.name == "counts":
            assert set(none) == set(some)
            assert all(count == 0 for name, count in none.items() if name != "left_out")
        elif isinstance(some, pd.DataFrame):
            assert len(none) == 0 and dict(none.dtypes) == dict(some.dtypes)
        else:
            assert none.dtype == some.dtype, entry.name
            assert len(none) == (len(ASLANT) * 221 if entry.name == "place_node" else 0)
    planted_too = bed_of_the_tissue(**given)
    counts = planted_too.counts
    assert len(planted_too.a) == RING + 1 == counts["strands"] == counts["pieces_kept"]
    assert (planted_too.role[:RING] == RING_ROLE).all()
    assert counts["from_ends_to_vessels"] == 1 and len(planted_too.x) == RING + 2


def test_lines_without_a_vessel_and_where_little_is_asked() -> None:
    """Without a vessel lines lie all over the tiles of the box, stand on nothing and leave
    the plane at every end. Where less is asked than the lines have at their greatest
    distance, nothing or less than nothing among it, they lie at that distance."""
    bed = laid(banks_of(), numbers())
    counts = bed.counts
    assert counts["feet"] == counts["tied_to_others"] == counts["left_from_one_sided_lines"]
    assert counts["feet"] == 0 < counts["left_the_plane"] == counts["ends_in_the_open"]
    assert not bed.of_place.any() and np.ptp(bed.x) > 1.5 and np.ptp(bed.y) > 0.7
    assert np.array_equal(bed.lean, np.zeros(len(bed.x))) and np.isinf(bed.way_out).all()
    little = {digest(laid(banks_of(*ASLANT), numbers(), asked)) for asked in (0.0, -5.0, 5.0)}
    assert len(little) == 1 and digest(laid(banks_of(*ASLANT), numbers(), 15.0)) not in little


# For every number of the pattern another one, with which the planted tissue has another bed.
# The strip before a vein is narrower, because a wider one is held by the lumen of the vein.
OTHERWISE: dict[str, Any] = dict(
    cell=0.0048,
    amount=1.3,
    between=(0.03, 0.08),
    uneven=0.3,
    uneven_lengths=(0.30, 0.70),
    edge_between=0.06,
    edge_between_mm=0.2,
    edge_sides=0.5,
    distance_sd=0.25,
    level=0.5,
    direction_sd_deg=20.0,
    directions=12,
    steer=9.0,
    steer_uneven=1.0,
    steer_lengths=(0.40, 1.00),
    steer_wall=3.0,
    steer_wall_mm=0.08,
    steer_edge=7.0,
    sight=0.2,
    way_lumen=2.6,
    lean=0.7,
    lean_mm=0.09,
    smooth=0.08,
    wander_deg=12.0,
    wander_lengths=(0.40, 0.90),
    wiggle_deg=9.0,
    wiggle_lengths=(0.15, 0.30),
    edge_mm=0.15,
    edge_level=0.6,
    edge_contrast=0.5,
    edge_lengths=(0.30, 0.70),
    around=0.8,
    around_mm=0.3,
    edge_calm=0.9,
    edge_calm_mm=0.2,
    beyond_artery=0.03,
    beyond_vein=0.009,
    beyond_uneven=0.4,
    beyond_lengths=(0.30, 0.70),
    beyond_lumens=0.8,
    left_out=0.1,
    left_out_most=0.05,
    shortest=0.1,
    join_mm=0.045,
    join_share=0.5,
    dive_every=0.25,
    rung_mm=0.04,
    rung_aside=0.0,
    tip_mm=0.03,
    tip_aside=0.0,
    gap=1.1,
    gap_most=0.02,
    gap_outside=0.15,
    gap_edge=0.03,
    gap_bow=0.008,
    gap_lumen=0.8,
    gap_lumen_sd=0.1,
    ease_rounds=20,
    ease=0.3,
    piece=0.010,
    lumen=1.2,
    foot=0.12,
    foot_mm=0.07,
    edge_lumen=0.1,
    edge_lumen_mm=0.1,
    lumen_sd=0.08,
    lumen_held=(0.95, 1.05),
    lumen_along=0.15,
    lumen_tie=0.7,
    sink=0.03,
    waviness=0.3,
)


def test_every_number_of_the_pattern_acts() -> None:
    """Whatever number of the pattern is another one, one of two tiles of the planted tissue
    has another bed: no number is read by nothing. More lines are left out here, so that the
    longest of them is seen, the directions stray less at the inner edge, so that it is seen
    over which distance they do, the gaps of the bed are crossed but for those near the inner
    edge, and in half of the tissue no bed lies below."""
    assert list(OTHERWISE) == list(THE_NUMBERS_OF_THE_TESTS)
    others_here = dict(left_out=0.2, edge_calm=0.5, gap=0.7, gap_outside=0.3)
    of_the_test = {**THE_NUMBERS_OF_THE_TESTS, **others_here}
    tiles: tuple[Box, ...] = ((0.0, 0.8, 0.0, 0.8), (0.0, 0.8, 0.8, 1.6))

    def below(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return x > 0.4

    def bed_with(box: Box, **changed: Any) -> str:
        rule = lines.Rule(**{**of_the_test, **changed})
        return digest(bed_of_the_tissue(rule=rule, box=box, can_dive=below))

    before = [bed_with(box) for box in tiles]
    for name, value in OTHERWISE.items():
        assert value != of_the_test[name]
        # the second tile is asked where the first is as it was
        others = (bed_with(box, **{name: value}) for box in tiles)
        assert any(other != bed for other, bed in zip(others, before)), name


##############################################
# The doors                                  #
##############################################

# What a number of the pattern may be, stated a second time: whole numbers from and to;
# numbers that have to be above 0; shares from 0 to 1; numbers with a greatest of their own;
# every other number is 0 or more, but for the level of a ridge, which may be below 0, and for
# what a line is wider at the inner edge, which may be as low as -0.9.
WHOLE_NUMBERS = dict(directions=(1, 64), ease_rounds=(0, 1000))
ABOVE_0 = """
    cell amount edge_between edge_between_mm distance_sd direction_sd_deg steer_wall_mm
    sight lean_mm edge_mm around_mm edge_calm_mm piece lumen foot_mm edge_lumen_mm lumen_tie
    gap_lumen sink
""".split()
SHARES = "uneven edge_level edge_sides edge_calm left_out join_share ease waviness".split()
AT_MOST = dict(
    distance_sd=5.0,
    direction_sd_deg=180.0,
    steer_uneven=5.0,
    beyond_uneven=5.0,
    join_mm=0.5,
    rung_mm=0.5,
    tip_mm=0.5,
    lumen_along=0.5,
    lumen_tie=5.0,
    gap=5.0,
    gap_bow=0.012,
    gap_lumen_sd=5.0,
)
PAIRS = [name for name, value in THE_NUMBERS_OF_THE_TESTS.items() if type(value) is tuple]
NO_NUMBER = ("1", None, True, [1.0], np.nan, np.inf, -np.inf, 10**400, -(10**400))


def refused(name: str, words: str, **changed: Any) -> None:
    """Hold that the record refuses numbers with one sentence that names ``name`` and holds
    ``words``."""
    told = f"^Number '{name}' of the rule of a bed in lines is .*{words}.*; got "
    with pytest.raises(ValueError, match=told):
        numbers(**changed)


@pytest.mark.parametrize("name", list(THE_NUMBERS_OF_THE_TESTS))
def test_every_number_of_the_pattern_is_refused_by_its_name(name: str) -> None:
    """Whatever kind of number the record holds under a name, it refuses there text, nothing,
    a truth value, what is no finite number, a whole number beyond every 64-bit number and a
    number below 0, and by its name; a whole number also a fraction and what lies outside its
    bounds; a number that has to be above 0 also 0; a share more than 1; a width, a spread
    and a reach more than their greatest; and a pair what is no two numbers above 0 of which
    the first is not above the second."""
    for value in NO_NUMBER:
        refused(name, "", **{name: value})
    if name in PAIRS:
        low, high = THE_NUMBERS_OF_THE_TESTS[name]
        words = "two finite numbers above 0, the first not above the second"
        for one in (*NO_NUMBER, 0.0, -0.1):
            refused(name, words, **{name: (one, high)})
            refused(name, words, **{name: (low, one)})
        for value in (low, (), (low,), (low, high, high), (high, low), {low: high}):
            refused(name, words, **{name: value})
        # the distance at the inner edge lies between those of the bed
        more = dict(edge_between=high) if name == "between" else {}
        for value in ([low, high], np.array([low, high]), (high, high)):
            assert tuple(getattr(numbers(**{name: value}, **more), name)) == tuple(value)
        return
    if name in WHOLE_NUMBERS:
        least, most = WHOLE_NUMBERS[name]
        for value in (least - 1, most + 1, 2.0):
            refused(name, f"a whole number from {least} to {most}", **{name: value})
        for value in (least, most, np.int32(3)):
            assert getattr(numbers(**{name: value}), name) == value
        return
    if name == "level":
        assert numbers(level=-3.0).level == -3.0
        return
    if name == "edge_lumen":
        refused(name, "at least -0.9: a line keeps a tenth of its lumen", edge_lumen=-0.901)
        for value in (-0.9, 0.0, 3.0):
            assert numbers(edge_lumen=value).edge_lumen == value
        return
    refused(name, "above 0" if name in ABOVE_0 else "0 or more", **{name: -1e-9})
    if name in ABOVE_0:
        refused(name, "above 0", **{name: 0.0})
    else:
        assert getattr(numbers(**{name: 0.0}), name) == 0.0
    if name in SHARES:
        refused(name, "from 0 to 1", **{name: 1.000001})
        assert getattr(numbers(**{name: 1.0}), name) == 1.0
    if name in AT_MOST:
        most = AT_MOST[name]
        refused(name, f"(at most|to) {most:g}", **{name: most + 1e-6})
        # lines that keep so unevenly to their directions keep to them more closely than any
        # filter answers, unless they do not keep to them at all
        more = dict(steer=0.0) if name == "steer_uneven" else {}
        assert getattr(numbers(**{name: most}, **more), name) == most


def test_numbers_of_the_pattern_that_do_not_go_together_are_refused() -> None:
    """Refused by the name of one of them: a distance between lines of less than two cells or
    of more than 48; one at the inner edge outside the two of the bed; a smoothing of the
    directions of more than 10,000 steps; lines that leave the plane more than once a cell; a
    radius from which on every gap is crossed that would fill the bed without bound; a
    filter so narrow that it lets next to nothing through; and a line that keeps so closely
    to its direction that no filter answers it. The last number that is taken stands beside
    each, and a bed that is laid with it has lines."""
    cells = r"at least 2 and at most 48 cells \('cell', "
    refused("between", cells, between=(0.0099, 0.130))
    refused("between", cells, between=(0.024, 0.2401))
    refused("between", cells, cell=0.0121)
    refused("between", cells, cell=0.0027)
    assert numbers(between=(0.010, 0.240)).between == (0.010, 0.240)
    outside = r"not outside the distances of the bed \('between', "
    refused("edge_between", outside, edge_between=0.0239)
    refused("edge_between", outside, edge_between=0.1301)
    assert numbers(edge_between=0.130).edge_between == 0.130
    refused("smooth", "at most 10000 steps of diffusion", smooth=0.633)
    assert numbers(smooth=0.632).smooth == 0.632
    refused("dive_every", r"0 or at least one cell \('cell', 0.005 mm\)", dive_every=0.00499)
    assert numbers(dive_every=0.005).dive_every == 0.005
    refused("gap_most", "0 or at least 0.01 mm", gap_most=0.00999)
    assert numbers(gap_most=0.01).gap_most == 0.01
    refused("distance_sd", "from 0.01 to 5.0 as the width of a filter", distance_sd=0.0099)
    refused(
        "direction_sd_deg",
        "from 0.1 to 180.0 as the width of a filter",
        direction_sd_deg=0.09,
    )
    # the nearest of 16 filters lies 1 - cos(pi / 16) = 0.0192 off at the most
    closely = dict(steer_uneven=0.0, steer_wall=0.0, wander_deg=0.0, wiggle_deg=0.0)
    answers = "no closer than a filter of the 16 'directions' still answers"
    refused("steer", answers, steer=31227.0, **closely)
    refused("steer", answers, steer_edge=31227.0, **closely)
    refused("steer", answers, steer=1000.0, steer_uneven=2.0, steer_wall=0.0)
    for bounds in (
        dict(steer=31226.0, **closely),
        dict(distance_sd=0.01),
        dict(distance_sd=5.0),
        dict(direction_sd_deg=0.1),
        dict(direction_sd_deg=180.0),
    ):
        bed = laid(banks_of(*ASLANT), numbers(**bounds))
        assert bed.counts["nodes_of_lines"] > 1000 and np.isfinite(bed.x).all(), bounds


def test_the_record_of_the_pattern_and_what_it_takes() -> None:
    """The record cannot be written to, and a name that it does not have is an error of the
    record. It takes numbers of numpy, whole numbers for lengths and pairs as lists, and the
    bed that is laid with them is that of the numbers of Python."""
    rule = numbers()
    with pytest.raises(dataclasses.FrozenInstanceError):
        rule.cell = 0.004  # type: ignore[misc]
    with pytest.raises(TypeError, match="unexpected keyword argument 'reach'"):
        lines.Rule(reach=1.0)  # type: ignore[call-arg]
    # a number of numpy that has fewer digits than one of Python stays what it is
    of_numpy: dict[str, Any] = {}
    of_python: dict[str, Any] = {}
    for name, value in THE_NUMBERS_OF_THE_TESTS.items():
        kind = np.int16 if name in WHOLE_NUMBERS else np.float32
        short = [kind(one) for one in value] if name in PAIRS else kind(value)
        of_numpy[name] = short
        of_python[name] = (
            tuple(one.item() for one in short) if name in PAIRS else short.item()
        )
    banks = banks_of(*ASLANT)
    assert digest(laid(banks, lines.Rule(**of_numpy))) == digest(
        laid(banks, lines.Rule(**of_python))
    )
    whole, fraction = (laid(banks, numbers(sight=one)) for one in (1, 1.0))
    assert digest(whole) == digest(fraction)


BANKS_REFUSED: dict[str, tuple[dict[str, Any], str]] = {
    "text": (dict(x=["a", "b"]), "Entry 'x' of the banks .* is an array of numbers; got"),
    "truth values": (dict(radius=[True, True]), "Entry 'radius' .* is an array of numbers"),
    "complex numbers": (dict(y=[1j, 0j]), "Entry 'y' .* is an array of numbers"),
    "one entry less": (
        dict(depth=[0.02]),
        r"flat arrays of one length; got .*'depth': \(1,\)",
    ),
    "two axes": (
        {
            **{entry.name: [[1.0, 1.0]] for entry in dataclasses.fields(lines.Banks)},
            "tip": [[True, False]],
        },
        r"flat arrays of one length; got .*'x': \(1, 2\)",
    ),
    "a number alone": (
        dict(along_x=0.0),
        r"flat arrays of one length; got .*'along_x': \(\)",
    ),
    "another type": (dict(vtype=[1, 3]), r"neither \(0\); got the types \[1, 3\]"),
    "a type below 0": (dict(vtype=[-1, 1]), r"got the types \[-1, 1\]"),
    "a place that is none": (dict(x=[0.0, np.nan]), "Entry 'x' .* is a finite number"),
    "a place without end": (dict(y=[np.inf, 0.0]), "Entry 'y' .* is a finite number"),
    "a direction that is none": (dict(along_y=[np.nan, 0.0]), "Entry 'along_y' .* finite"),
    "a radius that is none": (dict(radius=[0.01, np.nan]), "Entry 'radius' .* is a finite"),
    "no radius": (dict(radius=[0.01, 0.0]), "'radius' .* above 0 mm .*; the least .* is 0.0"),
    "a radius below 0": (dict(radius=[-0.01, 0.01]), "the least that was given is -0.01"),
    "an end of a branch in numbers": (
        dict(tip=[0, 1]),
        "Entry 'tip' of the banks .* says of every node whether a branch ends there, an "
        "array of truth values; got one of the type int64",
    ),
    "ends of branches for fewer nodes": (
        dict(tip=[True]),
        r"flat arrays of one length; got .*'tip': \(1,\)",
    ),
    "a parent beyond the last": (
        dict(parent=[-1, 2]),
        r"Entry 'parent' .* names another bank for every node, 0 to 1, or none \(-1\); some",
    ),
    "a parent before the first": (dict(parent=[-2, 0]), "Entry 'parent' .* names another"),
    "a node that is its own parent": (
        dict(parent=[-1, 1]),
        "Entry 'parent' .* names another",
    ),
    "a parent between two": (dict(parent=[-1, 0.5]), "Entry 'parent' .* names another"),
    "a parent that is none": (dict(parent=[-1, np.nan]), "Entry 'parent' .* names another"),
    "parents for fewer nodes": (
        dict(parent=[-1]),
        r"flat arrays of one length; got .*'parent': \(1,\)",
    ),
    "a zone that is none": (dict(free=[0.0, np.nan]), "Entry 'free' .* is a finite number"),
    "a zone below 0": (
        dict(free=[0.0, -0.01]),
        "Entry 'free' .* is a length of 0 mm or more .*; the least that was given is -0.01",
    ),
}


@pytest.mark.parametrize("what", list(BANKS_REFUSED))
def test_banks_that_are_none_are_refused_by_name(what: str) -> None:
    """The banks refuse, with the name of the entry: what is no array of numbers, arrays that
    are not flat and of one length, a type that is neither 0, 1 nor 2, a place, a radius or a
    direction that is not finite, a radius that is not above 0, what says of a node whether a
    branch ends there and is no truth value, a parent that is no other bank and a free zone
    below 0. A node may have no depth. Without the last three entries no branch ends anywhere,
    no node has a parent and none keeps a free zone. Of some of the banks one has the parent
    that it had, in whatever order they are taken, and none where that is not among them."""
    two = dict(x=[0.1, 0.2], y=[0.1, 0.1], radius=[0.01, 0.01], depth=[0.02, 0.02])
    two |= dict(vtype=[1, 2], along_x=[1.0, 1.0], along_y=[0.0, 0.0])
    changed, message = BANKS_REFUSED[what]
    with pytest.raises(ValueError, match=message):
        lines.Banks(**{**two, **changed})
    taken = lines.Banks(**{**two, "depth": [np.nan, 0.02], "vtype": [0.0, 2.0]})
    assert taken.vtype.dtype == np.int64 and taken.x.dtype == np.float64
    assert np.isnan(taken.depth[0]) and len(taken.taken(np.array([False, True])).x) == 1
    assert taken.tip.tolist() == [False, False] and taken.tip.dtype == bool
    assert taken.parent.tolist() == [-1, -1] and taken.free.tolist() == [0.0, 0.0]
    chain = banks_of(Vessel(ARTERY, 0.01, (0.0, 0.0), (0.03, 0.0), free=0.02))
    assert chain.parent.tolist() == [-1, 0, 1, 2]
    assert chain.taken(np.array([True, False, True, True])).parent.tolist() == [-1, -1, 1]
    assert chain.taken(np.array([3, 1, 2])).parent.tolist() == [2, -1, 1]
    assert chain.taken(np.array([3, 1, 2])).free.tolist() == [0.02] * 3


def of_the_shape(value: Any) -> Field:
    """A function of places that answers everywhere with one value, of its own type."""
    return lambda x, y: np.full(np.shape(x), value)


A_NUMBER = (
    "is a function of places, {0}\\(x, y\\), that gives one finite number for every place"
)
A_TRUTH = "is a function of places, {0}\\(x, y\\), that gives one truth value for every place"
NO_BOX = (
    "The box of a bed in lines is x0, x1, y0, y1 in mm, four finite numbers with x0 <= x1"
)
NO_LUMEN = "The capillary lumen of an eye is one finite number above 0 mm; got"
OTHER_PLACES = "The places of a bed in lines are its banks, one for each and in their order"
LAY_REFUSED: dict[str, tuple[dict[str, Any], str]] = {
    "a dictionary for a rule": (
        dict(rule={}),
        "^The numbers of a bed in lines are a lines.Rule, or None for the defaults; got dict",
    ),
    "places for banks": (dict(banks=beds.Places()), "are a lines.Banks; got Places"),
    "places beyond the box": (
        dict(beyond=beds.Places()),
        "^The vessels beyond the box of a bed in lines are a lines.Banks, or None; got Places",
    ),
    "banks for places": (dict(places=banks_of()), "are a beds.Places; got Banks"),
    "no places": (dict(places=beds.Places()), f"{OTHER_PLACES}: 442 banks and 0 places"),
    "places in another order": (
        dict(places=beds.Places(places_of(banks_of(*ASLANT)).xy[::-1], np.ones(442, int))),
        f"{OTHER_PLACES}: 442 banks and 442 places that are not the same places",
    ),
    "a length that is none": (
        dict(length=None),
        f"'length' {A_NUMBER.format('length')}; got",
    ),
    "a depth that is a number": (
        dict(depth=0.03),
        f"'depth' {A_NUMBER.format('depth')}; got",
    ),
    "one length for all": (
        dict(length=lambda x, y: 30.0),
        r"it gave an array of the shape \(\)",
    ),
    "a length that is no number": (
        dict(length=of_the_shape(np.nan)),
        f"'length' {A_NUMBER.format('length')}; for places of the shape .* not finite",
    ),
    "a length in text": (dict(length=of_the_shape("a")), "'length' .* the type <U1"),
    "stands nowhere told": (dict(stands=None), f"'stands' {A_TRUTH.format('stands')}; got"),
    "stands in fractions": (
        dict(stands=of_the_shape(1.0)),
        f"'stands' {A_TRUTH.format('stands')}; for .* the type float64",
    ),
    "a dive in whole numbers": (
        dict(can_dive=of_the_shape(1)),
        f"'can_dive' {A_TRUTH.format('can_dive')}; for .* the type int64",
    ),
    "an edge without end": (
        dict(outside=of_the_shape(np.inf)),
        f"'outside' {A_NUMBER.format('outside')}; for",
    ),
    "a warp of truth values": (
        dict(warp=everywhere),
        f"'warp' {A_NUMBER.format('warp')}; for .* the type bool",
    ),
    "a bed that thins by a number": (
        dict(thins=of_the_shape(0.5)),
        f"'thins' {A_TRUTH.format('thins')}; for .* the type float64",
    ),
    "a whole without end": (
        dict(whole=of_the_shape(np.inf)),
        f"'whole' {A_NUMBER.format('whole')}; for .* not finite",
    ),
    "a dictionary for the ways": (
        dict(ways={}),
        "^The ways on which a bed in lines drains are a downhill.Rule, or None; got dict",
    ),
    "ways of which every cell is a line": (
        dict(ways=downhill.Rule(from_mm2=1e-9)),
        "^Number 'from_mm2' of the rule of the ways of the deep bed is 0, or at least 8 cells "
        r"of the lattice of the lines, 0\.0002 mm\^2; got 1e-09\.$",
    ),
    "a box of three": (dict(box=(0.0, 1.0, 0.0)), NO_BOX),
    "a box that is none": (dict(box=None), NO_BOX),
    "a box the wrong way round": (dict(box=(1.0, 0.0, 0.0, 1.0)), NO_BOX),
    "a box without end": (dict(box=(0.0, np.inf, 0.0, 1.0)), NO_BOX),
    "a box in text": (dict(box=("0", "1", "0", "1")), NO_BOX),
    "a box of too many cells": (
        dict(box=(0.0, 21.0, 0.0, 21.0)),
        r"^Number 'cell' .* so large that the lattice of a box has at most 2\^24 cells",
    ),
    "a box out of all measure": (
        dict(box=(-1e300, 1e300, 0.0, 1.0)),
        r"^Number 'cell' .* so large that the lattice of a box has at most 2\^24 cells",
    ),
    "no lumen": (dict(lumen=0.0), NO_LUMEN),
    "a lumen that is none": (dict(lumen=np.nan), NO_LUMEN),
    "a lumen beyond every number": (dict(lumen=10**400), NO_LUMEN),
    "a lumen in text": (dict(lumen="0.0055"), NO_LUMEN),
}


@pytest.mark.parametrize("what", list(LAY_REFUSED))
def test_what_lay_cannot_use_is_refused_by_name(what: str) -> None:
    """``lay`` refuses, with the name of the argument: numbers that are no ``Rule``, numbers of
    the ways that are no ``downhill.Rule``, banks and vessels beyond the box that are no
    ``Banks``, places that are none or not the banks in their order, a function that is none or
    that does not give one finite number, or one truth value, for every place, a box that is
    not four finite numbers with x0 <= x1 and y0 <= y1 or whose lattice has more than 2^24
    cells, and a capillary lumen that is none."""
    given, message = LAY_REFUSED[what]
    with pytest.raises(ValueError, match=message):
        laid(banks_of(*ASLANT), **{"rule": numbers(), **given})


def test_a_key_that_is_none_is_an_error_of_its_type() -> None:
    """A key or the number of a bed that is no whole number is a ``TypeError``. Another key
    and another number of the bed give other lines."""
    banks = banks_of(*ASLANT)
    for given in (dict(key=1.5), dict(key="2026"), dict(bed=1.0)):
        with pytest.raises(TypeError):
            laid(banks, numbers(), **given)
    one, other_eye, other_bed = (
        as_pieces(laid(banks, numbers(), **given))
        for given in (dict(), dict(key=tissue.seed_key(11)), dict(bed=2))
    )
    assert len(one & other_eye) < 0.05 * len(one) and len(one & other_bed) < 0.05 * len(one)


def test_a_function_of_places_is_held_at_every_asking() -> None:
    """The inner edge is asked on two lattices and at the pieces of the bed: a function that
    answers rightly at its first askings and with something else at a later one is refused
    there, by its name."""
    asked: list[int] = []

    def right_at_first(askings: int) -> Field:
        def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
            asked.append(np.size(x))
            return outside_a_circle(x, y) if len(asked) <= askings else np.zeros(1)

        return outside

    bed_of_the_tissue(outside=right_at_first(100))
    many = len(asked)
    assert many > 2
    for askings in range(many):
        asked.clear()
        with pytest.raises(ValueError, match="'outside' is a function of places"):
            bed_of_the_tissue(outside=right_at_first(askings))
        assert len(asked) == askings + 1


##############################################
# The module, read as its source             #
##############################################


def test_what_the_module_gives_to_others_and_how_it_is_written() -> None:
    """The names that the module defines without an underscore; every function, a nested one
    too, with a type hint on every argument and on what it returns; a docstring on the
    module, on every function and on every record of it; and every number of the pattern with
    a line that says what it is."""
    text = Path(lines.__file__).read_text(encoding="utf-8")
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
        *("ARTERY", "VEIN", "Field", "Rule", "Banks", "Crossings", "Gaps", "lay"),
    }
    assert (lines.ARTERY, lines.VEIN) == (ARTERY, VEIN)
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
        # a method that Python calls by its own rules says nothing of itself
        assert ast.get_docstring(function) or function.name.startswith("__"), function.name
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            assert ast.get_docstring(node), node.name
    rows = text[text.index("class Rule:") : text.index("def __post_init__")].splitlines()
    for name in THE_NUMBERS_OF_THE_TESTS:
        (row,) = (row for row in rows if row.startswith(f"    {name}: "))
        assert "  # " in row, name


def test_every_hash_of_the_module_is_asked_under_a_stream_of_its_own() -> None:
    """Every random number of a bed in lines is a hash under one of the streams of such beds,
    each of which stands in the source once, but for the rank of a node, which is asked for
    two uses that differ in one number, and for the noise of the distances, which is one noise
    asked of cells and, where a bed thins out, of pieces; or it belongs to the key of the bed or
    to the lumen of a piece, as in a bed that is grown. None is asked with ``any_stream``."""
    text = Path(lines.__file__).read_text(encoding="utf-8")
    of_lines = {name for name in tissue.STREAMS if name.startswith("line_")}
    named = re.findall(r'"(line_\w+|lumen|bed)"', text)
    # two of these words are names of arguments or of numbers as well
    count = {name: named.count(name) for name in set(named)}
    assert set(count) == of_lines | {"lumen", "bed"}
    assert {name for name in of_lines if count[name] != 1} == {"line_rank", "line_patch"}
    assert count["line_rank"] == 2 and text.count("np.int64(1)") == 2
    assert count["line_patch"] == 2 and text.count('"line_patch", rule.uneven_lengths') == 2
    assert text.count('tissue.STREAMS["lumen"]') == text.count('tissue.STREAMS["bed"]') == 1
    assert "any_stream" not in text
