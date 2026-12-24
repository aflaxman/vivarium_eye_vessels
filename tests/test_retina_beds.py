"""The growth of one planar capillary bed, the graph that growth leaves, and the bed
that is made of both.

A bed is held to its rules here, on tissue that the tests make up: squares without a
retina, with the seeds, the tips, the places of the second wave and the functions of the
place that a test needs. Three things are asked of growth above all. What stands at a
place does not depend on the box that was grown: the seeds and the grown bed of a box
are those of a larger box, to the last bit and in the same order, away from the border.
What may not be entered is not entered. And every tip ends in one of the ways that the
rules name. The functions that work on the graph are held to graphs drawn by hand whose
answer is known.

A whole bed (``grow_bed``) is held in four ways. Its rules are stated a second time, by
the test, on a bed between a place that feeds and a place that drains: the ways and
what a vessel gathers on them, the names, the lumens, the roles. Scenes that are small
enough to count by hand have their answer written down: one tip from a place to a
place, rays of laid vessels about a hub, two strands about a mesh that is too small.
Three whole beds of tissue that has everything a bed can meet are held as they are
(``THE_BEDS_OF_AN_EYE``). And where the reference is in the data directory, the
generator with which the pattern was built and measured is run with ``grow_bed`` in the
place of its own function, and has to save its networks bit for bit.

The boxes are not square about the origin, so that a box read as x0, y0, x1, y1 where it
is x0, x1, y0, y1 is another piece of tissue and fails.
"""

import ast
import random
import types
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from reference import compare, convert, record_stages, sources
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import bed_params, beds, interchange, tissue

SEED = 11
EYE = tissue.seed_key(SEED)
# The key of the superficial bed of that eye, and the uses of its numbers.
KEY = tissue.hash_u64(EYE, tissue.STREAMS["bed"], 1)
SEEDS = tissue.STREAMS["seeds_1"]
SECOND = tissue.STREAMS["second_wave"]
BRANCH = tissue.STREAMS["branch"]
WOBBLE = tissue.STREAMS["wobble"]
PITCH = 0.020
HARD = 0.45
CELL = 0.012
STEP = 0.010
REACH = 0.024
FAR = 0.043

SMALL = (-1.0, 0.6, 0.2, 1.4)
WIDE = (-0.5, 0.5, 0.1, 1.1)
ALIVE, FUSED, ENDED, UNFUSED, LEFT_THE_PLANE, JOINED_THE_BED_ABOVE = range(6)

# The rules of a tip that differ between the beds, as the superficial, the intermediate
# and the deep bed have them.
BY_BED = dict(
    drive=(1.30, 0.53, 0.40),
    response=(0.55, 0.55, 0.78),
    seed_c=(0.15, 0.30, 0.30),
    seed_dev_deg=(18.0, 45.0, 18.0),
    third=(0.10, 0.40, 0.25),
    third_angle_deg=((70.0, 110.0), (60.0, 120.0), (60.0, 110.0)),
    far=(1.15, 1.05, 1.00),
    far_even=(0.0, 0.5, 0.5),
    branch_mean=(14.0, 9.0, 9.0),
    branch_angle_deg=((50.0, 85.0), (50.0, 85.0), (40.0, 70.0)),
    dive=(1, 1, 0),
    cone_deg=(45.0, 75.0, 55.0),
    align=(0.35, 0.22, 0.35),
    wobble_deg=(4.0, 12.0, 12.0),
    wobble_steps=(6, 4, 6),
    lumen_sd=(0.14, 0.10, 0.10),
)


#############################
# Tissue made for the tests #
#############################


def rules_of(bed: int, **changed: Any) -> dict[str, Any]:
    """The rules of a tip in one bed, with the rules of ``changed`` in their place."""
    return beds.rules(bed_params.PARAMS, bed) | changed


def larger(box: tissue.Box, by: float) -> tissue.Box:
    """The box that reaches ``by`` mm farther on every side."""
    return (box[0] - by, box[1] + by, box[2] - by, box[3] + by)


def depth_inside(box: tissue.Box, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How far inside the box each place lies: below 0 outside."""
    return np.minimum(np.minimum(x - box[0], box[1] - x), np.minimum(y - box[2], box[3] - y))


def uniform(per_mm2: float) -> beds.Field:
    """The same number at every place."""
    return lambda x, y: np.full(np.shape(x), per_mm2)


def no_axis(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """An axis without coherence: no tip leans to it."""
    return np.ones(np.shape(x)), np.zeros(np.shape(x)), np.zeros(np.shape(x))


def nothing_barred(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A barrier that bars nothing."""
    return np.zeros(np.shape(x)), np.zeros(np.shape(x)), np.zeros(np.shape(x))


def everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A mask that is true at every place."""
    return np.ones(np.shape(x), bool)


def nowhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A mask that is true at no place."""
    return np.zeros(np.shape(x), bool)


def disc(centre: tuple[float, float], radius: float, band: float) -> beds.Barrier:
    """A disc that may not be entered, with a margin of ``band`` mm about it."""

    def barrier(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        dx, dy = np.asarray(x) - centre[0], np.asarray(y) - centre[1]
        r = np.hypot(dx, dy)
        away = np.maximum(r, 1e-12)
        return np.clip(1.0 - (r - radius) / band, 0.0, None), dx / away, dy / away

    return barrier


def strip(middle: float, half_width: float, band: float) -> beds.Barrier:
    """A strip about the line x = ``middle`` that may not be entered, with a margin."""

    def barrier(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        beside = np.asarray(x) - middle
        depth = np.clip(1.0 - (np.abs(beside) - half_width) / band, 0.0, 1.0)
        return depth, np.where(beside < 0, -1.0, 1.0), np.zeros(np.shape(x))

    return barrier


def fixed_nodes(
    x: Any, y: Any, port: Any = None, a: Any = (), b: Any = ()
) -> dict[str, np.ndarray]:
    """What stands before growth: nodes, and the vessels between them."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return dict(
        x=x,
        y=y,
        port=np.zeros(len(x), bool) if port is None else np.asarray(port, dtype=bool),
        a=np.asarray(a, dtype=np.int64),
        b=np.asarray(b, dtype=np.int64),
    )


def tips_at(
    node: Any, angle: Any, name: np.ndarray, free: Any = 0, arm: Any = 0, across: Any = False
) -> dict[str, np.ndarray]:
    """Tips that leave fixed nodes at the angles given (radians)."""
    node = np.asarray(node, dtype=np.int64)
    angle = np.asarray(angle, dtype=float)
    return dict(
        node=node,
        name=name,
        hx=np.cos(angle),
        hy=np.sin(angle),
        across=np.broadcast_to(np.asarray(across, dtype=bool), node.shape).copy(),
        free=np.broadcast_to(np.asarray(free, dtype=np.int64), node.shape).copy(),
        arm=np.broadcast_to(np.asarray(arm, dtype=np.int64), node.shape).copy(),
    )


def no_tips() -> dict[str, np.ndarray]:
    """A bed without a tip."""
    return tips_at([], [], np.zeros(0, np.uint64))


def place_names(x: Any, y: Any, number: Any = 0) -> np.ndarray:
    """The names of tips that leave places: a hash of the 1 um cell of the place and of
    the number of the tip at it."""
    i, j = tissue.cell_names(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
    return tissue.hash_u64(KEY, tissue.STREAMS["place"], i, j, np.asarray(number, np.int64))


def seeded(
    box: tissue.Box, barrier: beds.Barrier = nothing_barred, per_mm2: float = 180.0
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """The seeds of a box where the barrier is low, and two tips of each: one along a
    heading that is a hash of its cell and one against it."""
    found = beds.seeds(KEY, SEEDS, box, PITCH, uniform(per_mm2), HARD)
    depth, _, _ = barrier(found["x"], found["y"])
    keep = depth < 0.3
    x, y, i, j = (found[name][keep] for name in ("x", "y", "i", "j"))
    count = len(x)
    heading = 2.0 * np.pi * tissue.hash01(KEY, SEEDS, i, j, 5)
    both = np.r_[np.arange(count), np.arange(count)]
    arm = np.r_[np.zeros(count, np.int64), np.ones(count, np.int64)]
    names = tissue.hash_u64(KEY, SEEDS, i[both], j[both], 10 + arm)
    return fixed_nodes(x, y), tips_at(both, np.r_[heading, heading + np.pi], names)


def second_wave(
    box: tissue.Box, barrier: beds.Barrier = nothing_barred, far: float = FAR
) -> dict[str, np.ndarray]:
    """The places of the second wave of a box where nothing is barred, each with a
    heading that is a hash of its cell and the distance ``far``."""
    places = beds.lattice_places(KEY, SECOND, box, PITCH)
    depth, _, _ = barrier(places["x"], places["y"])
    keep = depth <= 0.0
    x, y, i, j, rank = (places[name][keep] for name in ("x", "y", "i", "j", "rank"))
    heading = 2.0 * np.pi * tissue.hash01(KEY, SECOND, i, j, 5)
    return dict(
        x=x,
        y=y,
        rank=rank,
        name=tissue.hash_u64(KEY, SECOND, i, j, 9),
        hx=np.cos(heading),
        hy=np.sin(heading),
        far=np.full(len(x), far),
    )


def grown(
    box: tissue.Box,
    rules: dict[str, Any],
    barrier: beds.Barrier = nothing_barred,
    wave: bool = True,
    **more: Any,
) -> dict[str, Any]:
    """The bed that the seeds of a box grow, with a second wave unless it is left out
    and a room of 0.02 mm for a branch."""
    fixed, tips = seeded(box, barrier)
    second = second_wave(box, barrier) if wave else None
    return beds.grow(
        KEY, box, fixed, tips, no_axis, barrier, rules, uniform(0.02), second=second, **more
    )


def lone(
    fixed: dict[str, np.ndarray],
    tips: dict[str, np.ndarray],
    rules: dict[str, Any],
    barrier: beds.Barrier = nothing_barred,
    box: tissue.Box = SMALL,
    axis: beds.Axis = no_axis,
    **more: Any,
) -> dict[str, Any]:
    """What grows of tissue that a test has set out by hand: a few tips, or the places
    of a second wave."""
    return beds.grow(KEY, box, fixed, tips, axis, barrier, rules, uniform(0.02), **more)


def ages(bed: dict[str, Any]) -> np.ndarray:
    """The steps that each tip took."""
    steps = np.zeros(len(bed["tip_name"]), np.int64)
    made = bed["node_tip"] >= 0
    np.maximum.at(steps, bed["node_tip"][made], bed["node_step"][made])
    return steps


def ends(bed: dict[str, Any]) -> np.ndarray:
    """The node at the end of each tip: its last step, or the node it was born at."""
    end = bed["tip_born"].copy()
    made = np.flatnonzero(bed["node_tip"] >= 0)
    in_order = made[np.argsort(bed["node_step"][made], kind="stable")]
    end[bed["node_tip"][in_order]] = in_order
    return end


def lives(bed: dict[str, Any], rules: dict[str, Any]) -> np.ndarray:
    """The life of each tip that was given neither free nor arm steps: the least, and
    beyond it a hash of its name."""
    least, most = rules["life"]
    share = tissue.hash01(bed["tip_name"], BRANCH, 77)
    return (least + np.floor(share * (most - least + 1))).astype(np.int64)


def crossings(x: np.ndarray, y: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The pairs of pieces that share no node and cross strictly inside both, (n, 2)."""
    i, j = np.triu_indices(len(a), 1)
    apart = (a[i] != a[j]) & (a[i] != b[j]) & (b[i] != a[j]) & (b[i] != b[j])
    i, j = i[apart], j[apart]
    ux, uy = x[b[i]] - x[a[i]], y[b[i]] - y[a[i]]
    vx, vy = x[b[j]] - x[a[j]], y[b[j]] - y[a[j]]
    wx, wy = x[a[j]] - x[a[i]], y[a[j]] - y[a[i]]
    across = ux * vy - uy * vx
    with np.errstate(divide="ignore", invalid="ignore"):
        on_first = (wx * vy - wy * vx) / across
        on_second = (wx * uy - wy * ux) / across
    inside = (on_first > 1e-9) & (on_first < 1 - 1e-9) & (on_second > 1e-9)
    inside &= on_second < 1 - 1e-9
    return np.column_stack([i[inside], j[inside]])


def as_places(x: np.ndarray, y: np.ndarray, a: np.ndarray, b: np.ndarray) -> tuple[set, set]:
    """A graph without its numbering: the places of its nodes that hold a piece, and its
    pieces as pairs of places."""
    place = list(zip(x.tolist(), y.tolist()))
    pieces = {frozenset((place[first], place[second])) for first, second in zip(a, b)}
    return {place[node] for node in set(a.tolist()) | set(b.tolist())}, pieces


def straight(bed: int = 1, **changed: Any) -> dict[str, Any]:
    """The rules of a bed for tips that take no turn of their own and send no branch:
    what such a tip does follows from its place alone."""
    return rules_of(bed, **{"wobble_deg": 0.0, "branch_least": 99, **changed})


def step_wall(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Everything right of the line x = 0 may not be entered; there is no margin."""
    barred = np.asarray(x) > 0.0
    return np.where(barred, 1.0, 0.0), np.full(np.shape(x), -1.0), np.zeros(np.shape(x))


######################
# The rules of a tip #
######################


def test_the_rules_of_a_tip_are_a_run_of_the_parameters_of_the_beds() -> None:
    """Every rule is a parameter of the beds, and the rules are the parameters from the
    step of a tip to the waviness of the innermost vessels, in their order: no rule of a
    tip is left out of the list, and no other parameter is in it."""
    names = list(bed_params.PARAMS)
    assert set(beds.GROW_NAMES) <= set(names)
    first, last = names.index("step"), names.index("ring_warp")
    assert list(beds.GROW_NAMES) == names[first : last + 1]
    assert len(beds.GROW_NAMES) == len(set(beds.GROW_NAMES)) == 53


def test_the_rules_by_bed_hold_three_values_or_three_pairs() -> None:
    assert set(beds.BY_BED) == set(BY_BED) and len(beds.BY_BED) == len(BY_BED)
    assert [name for name in beds.GROW_NAMES if name in BY_BED] == list(beds.BY_BED)
    for name, values in BY_BED.items():
        pair = isinstance(values[0], tuple)
        entry = bed_params.PARAMS[name]
        assert len(entry) == (6 if pair else 3), name
        assert tuple(np.ravel(values).tolist()) == entry, name


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_the_rules_of_a_bed_are_its_values_and_what_all_beds_share(bed: int) -> None:
    rules = beds.rules(bed_params.PARAMS, bed)
    assert list(rules) == list(beds.GROW_NAMES)
    for name, value in rules.items():
        if name in BY_BED:
            assert value == BY_BED[name][bed - 1], name
            assert type(value) is type(BY_BED[name][bed - 1]), name
        else:
            assert value == bed_params.PARAMS[name] and value is bed_params.PARAMS[name], name
    # and the dictionary is as it was
    assert bed_params.PARAMS["cone_deg"] == (45.0, 75.0, 55.0)


def test_the_rules_are_taken_out_of_whatever_dictionary_holds_them() -> None:
    """Overrides are merged by the dictionary of the parameters; the rules of a bed are
    read from what it gives."""
    params = bed_params.parameters({"cone_deg": [40, 70, 50], "branch_angle_deg": range(6)})
    assert beds.rules(params, 2)["cone_deg"] == 70.0
    assert beds.rules(params, 3)["branch_angle_deg"] == (4.0, 5.0)
    assert beds.rules(dict(params, something_else=1), 1) == beds.rules(params, 1)


@pytest.mark.parametrize("bed", [0, 4, -1, True, 1.5, "1", None, 1.0, np.array([1, 2])])
def test_only_the_three_planar_beds_have_rules(bed: Any) -> None:
    """A bed is a whole number: 1.0 is none, though it equals one."""
    with pytest.raises(ValueError, match="1 .superficial., 2 .intermediate. and 3 .deep."):
        beds.rules(bed_params.PARAMS, bed)
    assert beds.rules(bed_params.PARAMS, np.int64(2)) == beds.rules(bed_params.PARAMS, 2)


def test_a_dictionary_without_a_rule_or_with_a_rule_of_another_length_is_refused() -> None:
    without = {name: value for name, value in bed_params.PARAMS.items() if name != "reach"}
    with pytest.raises(ValueError, match="lack these rules of a tip: .'reach'."):
        beds.rules(without, 1)
    for no_dictionary in (None, 1.22, "reach", [("reach", 0.024)]):
        with pytest.raises(ValueError, match="taken out of a dictionary of parameters"):
            beds.rules(no_dictionary, 1)  # type: ignore[arg-type]
    for name, value in (
        ("cone_deg", 45.0),
        ("cone_deg", (45.0, 75.0)),
        ("branch_angle_deg", (50.0, 85.0, 40.0)),
        ("dive", "110"),
    ):
        many = 6 if name == "branch_angle_deg" else 3
        with pytest.raises(ValueError, match=f"'{name}' holds {many} numbers"):
            beds.rules(dict(bed_params.PARAMS, **{name: value}), 1)


def test_growth_refuses_a_rule_that_is_none_and_names_a_rule_that_it_lacks() -> None:
    """A name that is no rule of a tip is an error and not a rule that is silently not
    followed; so is the whole dictionary of the parameters where the rules of one bed
    are asked for."""
    fixed, tips = fixed_nodes([0.0], [0.5]), tips_at([0], [0.0], place_names([0.0], [0.5]))
    rules = rules_of(1)

    def grow(with_rules: dict[str, Any]) -> dict[str, Any]:
        return lone(fixed, tips, with_rules)

    assert len(grow(rules)["x"]) > 1
    for name in ("seek_cap_deg", "link", "rim_ends", "halo"):
        with pytest.raises(ValueError, match=f"No rules of a tip: .'{name}'."):
            grow(dict(rules, **{name: 1}))
    with pytest.raises(ValueError, match="No rules of a tip: .'a1'"):
        grow(bed_params.PARAMS)

    read = []
    for name in rules:
        without = {other: value for other, value in rules.items() if other != name}
        try:
            grow(without)
        except ValueError as error:
            assert f"lacks the rule '{name}'" in str(error)
            read.append(name)
    assert set(read) == {
        *("step", "cell", "rounds", "reach", "cone_deg", "tip_reach", "own_after"),
        *("birth_clear", "last_reach", "align", "align_cross", "wobble_deg", "wobble_steps"),
        *("turn_cap_deg", "barrier_turn_deg", "rim_split", "branch_least", "branch_mean"),
        *("branch_angle_deg", "branch_until", "room_probes", "room_least", "room_most"),
        *("second_at", "dive", "life"),
    }


@pytest.mark.parametrize(
    "name, value, message",
    [
        ("cone_deg", (45.0, 75.0, 55.0), "'cone_deg' of a tip is one finite number"),
        ("reach", "0.024", "'reach' of a tip is one finite number above 0"),
        ("step", 0.0, "'step' of a tip is one finite number above 0"),
        ("cell", -0.012, "'cell' of a tip is one finite number above 0"),
        ("align", float("nan"), "'align' of a tip is one finite number"),
        ("turn_cap_deg", True, "'turn_cap_deg' of a tip is one finite number"),
        ("rounds", 24.5, "'rounds' of a tip counts in whole numbers from 0 up"),
        ("rounds", -1, "'rounds' of a tip counts in whole numbers from 0 up"),
        ("wobble_steps", 0, "'wobble_steps' of a tip counts in whole numbers from 1 up"),
        ("own_after", True, "'own_after' of a tip counts in whole numbers from 0 up"),
        ("life", 12, "'life' of a tip holds 2 numbers"),
        ("life", (12.5, 30), "'life' of a tip counts in whole numbers from 0 up"),
        ("life", (30, 12), "the least and then the greatest"),
        ("room_least", 0.09, "the least and then the greatest"),
        ("room_probes", (), "'room_probes' of a tip holds one number or more"),
        ("branch_angle_deg", (50.0, 85.0, 40.0, 70.0), "'branch_angle_deg' of a tip holds 2"),
        ("dive", 2, "'dive' of a tip is a switch, 0 or 1"),
        ("dive", True, "'dive' of a tip is a switch, 0 or 1"),
    ],
)
def test_growth_refuses_a_rule_that_it_cannot_follow(
    name: str, value: Any, message: str
) -> None:
    fixed, tips = fixed_nodes([0.0], [0.5]), tips_at([0], [0.0], place_names([0.0], [0.5]))
    with pytest.raises(ValueError, match=message):
        lone(fixed, tips, rules_of(1, **{name: value}))


######################
# Seeds and lattices #
######################


def falling(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Seeds asked for per mm^2: 180 at the left border of the small box, falling
    evenly in the logarithm to 5 at its right border, and no fewer beyond it."""
    share = np.clip((x - SMALL[0]) / (SMALL[1] - SMALL[0]), 0.0, 1.0)
    return 180.0 * (5.0 / 180.0) ** share


LARGEST_GAP = HARD / np.sqrt(5.0)


def test_the_seeds_of_a_box_are_those_of_a_larger_box_that_fall_into_it() -> None:
    """With the same cells, places and ranks and in the same order, as far as they lie
    farther from the border than the largest gap: a seed reads no tissue beyond its own
    gap and that of a neighbour."""
    small = beds.seeds(KEY, SEEDS, SMALL, PITCH, falling, HARD)
    large = beds.seeds(KEY, SEEDS, larger(SMALL, 0.5), PITCH, falling, HARD)
    inner = depth_inside(SMALL, small["x"], small["y"]) > LARGEST_GAP
    of_large = depth_inside(SMALL, large["x"], large["y"]) > LARGEST_GAP
    assert inner.sum() > 40 and LARGEST_GAP > 0.2
    for name in ("i", "j", "x", "y", "rank"):
        np.testing.assert_array_equal(small[name][inner], large[name][of_large], err_msg=name)

    # and seed by seed: as far as half the sum of its own gap and the largest
    def reads(found: dict[str, np.ndarray]) -> np.ndarray:
        own = HARD / np.sqrt(falling(found["x"], found["y"]))
        return depth_inside(SMALL, found["x"], found["y"]) > 0.5 * (own + LARGEST_GAP)

    assert reads(small).sum() > 60
    for name in ("i", "j", "x", "y", "rank"):
        np.testing.assert_array_equal(small[name][reads(small)], large[name][reads(large)])
    # nearer the border the two boxes do differ: the test compares where it has to
    assert len(small["x"]) != (depth_inside(SMALL, large["x"], large["y"]) > -2 * PITCH).sum()
    # it is the tissue of this box: the seeds fill it, densely at the left and thinly at
    # the right, and none lies farther out than the cells one beyond it
    beyond = -depth_inside(SMALL, small["x"], small["y"])
    assert beyond.max() < 2 * PITCH and (beyond > 0).any()
    middle = 0.5 * (SMALL[0] + SMALL[1])
    left = (small["x"] < middle) & ~(beyond > 0)
    right = (small["x"] >= middle) & ~(beyond > 0)
    assert left.sum() > 4 * right.sum() > 40
    # a seed stands at the point of its cell, and the cells are in the order of i, then j
    np.testing.assert_array_equal(np.floor(small["x"] / PITCH), small["i"])
    np.testing.assert_array_equal(np.floor(small["y"] / PITCH), small["j"])
    assert np.all(np.diff(small["i"] * 10**6 + small["j"]) > 0)
    assert small["i"].dtype == np.int64 and small["rank"].dtype == np.float64


def test_seeds_keep_apart_by_their_gap_and_come_as_many_as_asked() -> None:
    """On a uniform density no two seeds are nearer than hard over its root, and the
    clash leaves about as many seeds as were asked for."""
    found = beds.seeds(KEY, SEEDS, SMALL, PITCH, uniform(180.0), HARD)
    points = np.column_stack([found["x"], found["y"]])
    nearest, _ = cKDTree(points).query(points, 2)
    gap = HARD / np.sqrt(180.0)
    assert gap <= nearest[:, 1].min() < 1.02 * gap
    inside = depth_inside(SMALL, found["x"], found["y"]) >= 0
    area = (SMALL[1] - SMALL[0]) * (SMALL[3] - SMALL[2])
    assert inside.sum() / area == pytest.approx(180.0, rel=0.03)
    # they fill this box, x0 to x1 and y0 to y1, into its four corners
    for corner_x in SMALL[:2]:
        for corner_y in SMALL[2:]:
            assert np.hypot(found["x"] - corner_x, found["y"] - corner_y).min() < 0.15
    # the rank that decides a clash is a hash of the cell, and so is the place
    rank = tissue.hash01(KEY, SEEDS, found["i"], found["j"], 3)
    np.testing.assert_array_equal(found["rank"], rank)
    jitter = 2.0 * tissue.hash01(KEY, SEEDS, found["i"], found["j"], 0) - 1.0
    np.testing.assert_array_equal(found["x"], PITCH * (found["i"] + 0.5 + 0.45 * jitter))


def test_a_candidate_goes_when_one_of_higher_rank_is_too_near() -> None:
    """The rule stated a second time, pair by pair, on a density that falls: whether a
    candidate stays depends on the candidates and not on which of them stay."""
    found = beds.seeds(KEY, SEEDS, SMALL, PITCH, falling, HARD)
    cells_x = np.arange(np.floor(SMALL[0] / PITCH) - 1, np.floor(SMALL[1] / PITCH) + 2)
    cells_y = np.arange(np.floor(SMALL[2] / PITCH) - 1, np.floor(SMALL[3] / PITCH) + 2)
    i, j = np.meshgrid(cells_x.astype(np.int64), cells_y.astype(np.int64), indexing="ij")
    i, j = i.ravel(), j.ravel()
    x = PITCH * (i + 0.5 + 0.45 * (2.0 * tissue.hash01(KEY, SEEDS, i, j, 0) - 1.0))
    y = PITCH * (j + 0.5 + 0.45 * (2.0 * tissue.hash01(KEY, SEEDS, i, j, 1) - 1.0))
    asked = falling(x, y)
    cover = np.pi * HARD**2
    drawn_per_seed = -np.log(1.0 - cover) / cover
    drawn = tissue.hash01(KEY, SEEDS, i, j, 2) < asked * drawn_per_seed * PITCH**2
    i, j, x, y, asked = i[drawn], j[drawn], x[drawn], y[drawn], asked[drawn]
    rank, gap = tissue.hash01(KEY, SEEDS, i, j, 3), HARD / np.sqrt(asked)
    apart = np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :])
    clash = apart < 0.5 * (gap[:, None] + gap[None, :])
    goes = (clash & (rank[None, :] > rank[:, None])).any(axis=1)
    assert 0.2 < goes.mean() < 0.6
    np.testing.assert_array_equal(found["i"], i[~goes])
    np.testing.assert_array_equal(found["j"], j[~goes])
    np.testing.assert_array_equal(found["x"], x[~goes])


########################################
# The greatest gap of a seed candidate #
########################################

GREATEST_GAP = 0.5
# Tissue in which a bed fades, and a box that holds the whole fade.
FADE = (-0.4, 6.4, 0.2, 1.8)


def fading(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Seeds asked for per mm^2 where a bed fades: 180 at x = 0 and left of it, falling
    evenly in the logarithm to 0.01 at x = 6, and no fewer beyond."""
    share = np.clip(np.asarray(x) / 6.0, 0.0, 1.0)
    return 180.0 * (0.01 / 180.0) ** share + 0.0 * np.asarray(y)


def thinning(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Seeds asked for per mm^2 about a point: 150 at (0.5, 0.8), thinning with the
    sixth power of the distance over 0.9 mm."""
    away = np.hypot(np.asarray(x) - 0.5, np.asarray(y) - 0.8) / 0.9
    return 150.0 / (1.0 + away**6)


def superficial_key(seed: int) -> np.uint64:
    """The key of the superficial bed of the eye of a seed."""
    return tissue.hash_u64(tissue.seed_key(seed), tissue.STREAMS["bed"], 1)


def candidates_of(key: np.uint64, box: tissue.Box, density: beds.Field) -> dict[str, Any]:
    """The candidates of a box as the rule draws them, stated a second time: the cell,
    the place and the rank of each, and its gap where no gap is held."""
    cells_x = np.arange(np.floor(box[0] / PITCH) - 1, np.floor(box[1] / PITCH) + 2)
    cells_y = np.arange(np.floor(box[2] / PITCH) - 1, np.floor(box[3] / PITCH) + 2)
    i, j = np.meshgrid(cells_x.astype(np.int64), cells_y.astype(np.int64), indexing="ij")
    i, j = i.ravel(), j.ravel()
    x = PITCH * (i + 0.5 + 0.45 * (2.0 * tissue.hash01(key, SEEDS, i, j, 0) - 1.0))
    y = PITCH * (j + 0.5 + 0.45 * (2.0 * tissue.hash01(key, SEEDS, i, j, 1) - 1.0))
    asked = density(x, y)
    cover = np.pi * HARD**2
    drawn_per_seed = -np.log(1.0 - cover) / cover
    drawn = tissue.hash01(key, SEEDS, i, j, 2) < asked * drawn_per_seed * PITCH**2
    i, j, x, y, asked = i[drawn], j[drawn], x[drawn], y[drawn], asked[drawn]
    rank = tissue.hash01(key, SEEDS, i, j, 3)
    return dict(i=i, j=j, x=x, y=y, rank=rank, gap=HARD / np.sqrt(asked))


def cells_of(found: dict[str, Any]) -> np.ndarray:
    """The cells of seeds or of candidates, each as one number."""
    cells: np.ndarray = found["i"] * 10**6 + found["j"]
    return cells


def inside_the_lattice(box: tissue.Box, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How far inside the lattice of a box each place lies: inside the cells that the
    box touches and one more on every side; below 0 outside."""
    x0, x1 = PITCH * (np.floor(box[0] / PITCH) - 1), PITCH * (np.floor(box[1] / PITCH) + 2)
    y0, y1 = PITCH * (np.floor(box[2] / PITCH) - 1), PITCH * (np.floor(box[3] / PITCH) + 2)
    return depth_inside((x0, x1, y0, y1), x, y)


# A seed that one candidate takes out from afar, found by a search over the keys of
# forty eyes: on the fading tissue, under the key of the superficial bed of this eye,
# the candidate of the first cell goes for one candidate alone, that of the second cell,
# which stands so far away (mm) and has this gap (mm) where no gap is held.
TAKEN_FROM_AFAR = dict(eye=35, taken=(195, 51), taker=(291, 25), apart=1.9944, gap=3.9150)


def test_a_candidate_far_away_takes_a_seed_out_unless_the_gaps_are_held() -> None:
    """What the greatest gap is for. Where little is asked the gap of a candidate is
    millimetres, and it takes candidates of lower rank out as far as half the sum of
    the two gaps: here one that stands 2 mm away, and that nothing else takes out. With
    the gaps held at 0.5 mm the two do not clash, and the candidate is a seed. A gap
    that is held takes no seed away: every seed of the rule without a bound stands."""
    case = TAKEN_FROM_AFAR
    key = superficial_key(case["eye"])
    drawn = candidates_of(key, FADE, fading)
    cells = cells_of(drawn)
    (taken,) = np.flatnonzero(cells == case["taken"][0] * 10**6 + case["taken"][1])
    (taker,) = np.flatnonzero(cells == case["taker"][0] * 10**6 + case["taker"][1])
    apart = np.hypot(drawn["x"] - drawn["x"][taken], drawn["y"] - drawn["y"][taken])
    clash = apart < 0.5 * (drawn["gap"] + drawn["gap"][taken])
    takes_it_out = np.flatnonzero(clash & (drawn["rank"] > drawn["rank"][taken]))
    assert takes_it_out.tolist() == [taker]
    assert apart[taker] == pytest.approx(case["apart"], abs=1e-4)
    assert drawn["gap"][taker] == pytest.approx(case["gap"], abs=1e-4)
    assert apart[taker] > 3 * GREATEST_GAP and drawn["gap"][taken] > GREATEST_GAP

    without = beds.seeds(key, SEEDS, FADE, PITCH, fading, HARD)
    held = beds.seeds(key, SEEDS, FADE, PITCH, fading, HARD, greatest_gap=GREATEST_GAP)
    assert cells[taken] not in cells_of(without) and cells[taken] in cells_of(held)
    assert np.isin(cells_of(without), cells_of(held)).all()
    assert len(held["x"]) == len(without["x"]) + 1 > 300
    # the rule with its bound, stated a second time: the gaps held, then the clash
    gap = np.minimum(drawn["gap"], GREATEST_GAP)
    x, y = drawn["x"], drawn["y"]
    far = np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :])
    clash = far < 0.5 * (gap[:, None] + gap[None, :])
    goes = (clash & (drawn["rank"][None, :] > drawn["rank"][:, None])).any(axis=1)
    np.testing.assert_array_equal(cells_of(held), cells[~goes])
    np.testing.assert_array_equal(held["x"], drawn["x"][~goes])
    assert far[clash].max() < GREATEST_GAP


# The boxes in which seeds are asked twice: a box and a larger one that holds it, two
# pairs for each tissue. And the cases, found by a search, in which the seeds of the
# smaller box are not those of the larger where no gap is held: the tissue, the number
# of the pair and the eye.
BOXES_IN_BOXES = {
    "fading": (
        ((1.0, 5.0, 0.0, 2.0), (0.0, 8.0, -1.0, 3.0)),
        ((0.4, 4.4, 0.2, 1.8), (0.4, 7.4, 0.2, 1.8)),
    ),
    "thinning": (
        ((-2.5, 3.5, -2.2, 3.8), (-4.5, 5.5, -4.2, 5.8)),
        ((-1.7, 2.7, -1.4, 3.0), (-3.2, 4.2, -2.9, 4.5)),
    ),
}
EYES_OF_THE_BOXES = (0, 19, 27, 35, 36)
OTHER_SEEDS_WITHOUT_A_BOUND = {
    ("fading", 0, 35),
    ("fading", 1, 35),
    ("thinning", 0, 19),
    ("thinning", 0, 27),
    ("thinning", 0, 36),
}


def test_with_a_greatest_gap_the_seeds_of_a_box_are_those_of_every_larger_box() -> None:
    """Two candidates that clash are nearer to each other than the greatest gap, so a
    candidate that lies farther inside the lattice of a box than that reads nothing
    beyond the lattice: the seeds of a box are those of a larger box there, with the
    same cells, places and ranks and in the same order, whatever the tissue asks. Held
    under the keys of five eyes, on two kinds of tissue in which a bed fades and for two
    pairs of boxes each. Without a bound that is not so: in five of the twenty cases a
    candidate of the larger box, outside the smaller, takes a seed out that the smaller
    box has farther inside than the bound."""
    other_seeds = set()
    for name, density in (("fading", fading), ("thinning", thinning)):
        for number, (small, large) in enumerate(BOXES_IN_BOXES[name]):
            corners = np.array(small[:2]), np.array(small[2:])
            assert depth_inside(large, *corners).min() >= 0, "the larger box holds the other"
            for eye in EYES_OF_THE_BOXES:
                key = superficial_key(eye)
                for bound in (GREATEST_GAP, 0.0):
                    here = beds.seeds(key, SEEDS, small, PITCH, density, HARD, 0.45, bound)
                    there = beds.seeds(key, SEEDS, large, PITCH, density, HARD, 0.45, bound)
                    inner, of_large = (
                        inside_the_lattice(small, found["x"], found["y"]) > GREATEST_GAP
                        for found in (here, there)
                    )
                    assert inner.sum() >= 8
                    same = inner.sum() == of_large.sum() and all(
                        np.array_equal(here[column][inner], there[column][of_large])
                        for column in ("i", "j", "x", "y", "rank")
                    )
                    if bound:
                        assert same, (name, number, eye)
                    elif not same:
                        other_seeds.add((name, number, eye))
    assert other_seeds == OTHER_SEEDS_WITHOUT_A_BOUND


def test_a_greatest_gap_of_nothing_is_the_rule_without_one() -> None:
    """With 0 no gap is held: the seeds are those of the call without the argument, to
    the bit, on every tissue of these tests. A greatest gap that no candidate comes to
    changes nothing either, and one below the gaps of the tissue leaves more seeds."""
    for box, density in ((SMALL, falling), (SMALL, uniform(180.0)), (FADE, fading)):
        plain = beds.seeds(KEY, SEEDS, box, PITCH, density, HARD)
        for nothing in (0, 0.0, np.float64(0.0), np.int64(0)):
            held = beds.seeds(KEY, SEEDS, box, PITCH, density, HARD, greatest_gap=nothing)
            assert list(held) == list(plain) == ["x", "y", "i", "j", "rank"]
            for name in plain:
                assert held[name].dtype == plain[name].dtype, name
                assert held[name].tobytes() == plain[name].tobytes(), name
    plain = beds.seeds(KEY, SEEDS, SMALL, PITCH, falling, HARD)
    assert LARGEST_GAP < 0.25
    wide = beds.seeds(KEY, SEEDS, SMALL, PITCH, falling, HARD, greatest_gap=0.25)
    np.testing.assert_array_equal(wide["x"], plain["x"])
    narrow = beds.seeds(KEY, SEEDS, SMALL, PITCH, falling, HARD, greatest_gap=0.05)
    assert len(narrow["x"]) > len(plain["x"]) + 5
    assert np.isin(cells_of(plain), cells_of(narrow)).all()


def test_the_seeds_refuse_what_is_no_greatest_gap() -> None:
    """A greatest gap is a finite number of 0 mm or more. What is none is refused by
    its name before a candidate is drawn: a number below 0 or one that is not finite,
    text, a truth value, nothing and a list."""

    def never_asked(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        raise AssertionError("the density was asked for a greatest gap that is none")

    no_gaps: list[Any] = [-0.5, -1e-12, np.inf, -np.inf, np.nan, "0.5", True, False]
    no_gaps += [np.True_, None, (0.5,), [0.5], np.array([0.5])]
    for value in no_gaps:
        with pytest.raises(ValueError, match=r"greatest gap of a seed candidate \(greatest"):
            beds.seeds(KEY, SEEDS, SMALL, PITCH, never_asked, HARD, greatest_gap=value)
    with pytest.raises(ValueError, match="got 'a wide one'"):
        beds.seeds(KEY, SEEDS, SMALL, PITCH, never_asked, HARD, 0.45, "a wide one")
    # a whole number of mm is a length as well
    whole = beds.seeds(KEY, SEEDS, SMALL, PITCH, falling, HARD, greatest_gap=1)
    np.testing.assert_array_equal(
        whole["x"], beds.seeds(KEY, SEEDS, SMALL, PITCH, falling, HARD)["x"]
    )


def test_the_lattice_places_of_a_box_are_those_of_a_larger_box() -> None:
    small = beds.lattice_places(KEY, SECOND, SMALL, PITCH)
    large = beds.lattice_places(KEY, SECOND, larger(SMALL, 0.5), PITCH)
    cells = (int(np.floor(1.6 / PITCH)) + 3) * (int(np.floor(1.2 / PITCH)) + 3)
    assert len(small["x"]) == cells == 83 * 63
    of_large = np.isin(large["i"] * 10**6 + large["j"], small["i"] * 10**6 + small["j"])
    for name in ("i", "j", "x", "y", "rank"):
        np.testing.assert_array_equal(small[name], large[name][of_large], err_msg=name)
    # one place in every cell, those of the cells one beyond the box among them
    np.testing.assert_array_equal(np.floor(small["x"] / PITCH), small["i"])
    np.testing.assert_array_equal(np.floor(small["y"] / PITCH), small["j"])
    assert small["i"].min() == np.floor(SMALL[0] / PITCH) - 1 == -51
    assert small["i"].max() == np.floor(SMALL[1] / PITCH) + 1 == 31
    assert small["j"].min() == np.floor(SMALL[2] / PITCH) - 1 == 9
    assert small["j"].max() == np.floor(SMALL[3] / PITCH) + 1 == 71
    assert np.all(np.diff(small["i"] * 10**6 + small["j"]) > 0)
    # the places of another use are other places, with the cells of the seeds
    seeds_of_all = beds.lattice_places(KEY, SEEDS, SMALL, PITCH)
    np.testing.assert_array_equal(seeds_of_all["i"], small["i"])
    assert np.abs(seeds_of_all["x"] - small["x"]).max() > 0.5 * PITCH


def test_the_places_of_a_lattice_have_the_rank_of_their_cell() -> None:
    places = beds.lattice_places(KEY, SECOND, SMALL, PITCH)
    rank = tissue.hash01(KEY, SECOND, places["i"], places["j"], 3)
    np.testing.assert_array_equal(places["rank"], rank)
    other = tissue.hash01(KEY, SECOND, places["i"], places["j"], 2)
    assert np.abs(other - rank).max() > 0.9


def test_lattices_refuse_what_is_no_box_no_pitch_and_no_share() -> None:
    for box in (
        (0.6, -1.0, 0.2, 1.4),
        (-1.0, 0.6, 1.4, 0.2),
        (0.0, 1.0, 0.0),
        (0, 1, 0, np.nan),
    ):
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            beds.seeds(KEY, SEEDS, box, PITCH, uniform(180.0), HARD)
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            beds.lattice_places(KEY, SECOND, box, PITCH)
    for pitch in (0.0, -0.02, np.inf, "0.02"):
        with pytest.raises(ValueError, match="The pitch of a lattice"):
            beds.lattice_places(KEY, SECOND, SMALL, pitch)
    with pytest.raises(ValueError, match="The jitter of a lattice"):
        beds.lattice_places(KEY, SECOND, SMALL, PITCH, jitter=-0.1)
    for hard in (0.0, -0.45, 0.565, 1.0):
        with pytest.raises(ValueError, match="hard"):
            beds.seeds(KEY, SEEDS, SMALL, PITCH, uniform(180.0), hard)
    # a stream that the tissue does not list, and a key that is no name
    with pytest.raises(ValueError, match="tissue.STREAMS"):
        beds.seeds(KEY, 51002 + 5, SMALL, PITCH, uniform(180.0), HARD)
    with pytest.raises(TypeError):
        beds.lattice_places(SEED, SECOND, SMALL, PITCH)


###################################################
# Growth does not depend on the box that is grown #
###################################################

FIELD = (-1.3, 1.9, 0.4, 3.6)
WIDER_BY = 1.5
COMPARED_FROM = 1.4


@pytest.fixture(scope="module")
def two_boxes() -> tuple[dict[str, Any], dict[str, Any]]:
    """The bed of a box of 3.2 mm and that of a box 1.5 mm larger on every side, grown
    by the rules of the superficial bed on tissue without places, barrier or axis."""
    rules = rules_of(1)
    return grown(FIELD, rules), grown(larger(FIELD, WIDER_BY), rules)


def test_the_bed_of_a_box_is_that_of_a_larger_box_deep_inside_it(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """The nodes and pieces of the part of the smaller box that lies more than 1.4 mm
    inside it are those of the larger box, to the last bit, made by tips of the same
    names in the same rounds, and any two of them were made in the same order in both.
    (By rule the rounds of a bed read at most 14 x 0.064 + 10 x 0.034 = 1.24 mm of tissue
    with this room, and a seed and the second wave 0.08 mm more.)"""
    small, large = two_boxes

    def deep(bed: dict[str, Any], least: float) -> np.ndarray:
        return depth_inside(FIELD, bed["x"], bed["y"]) > least

    def makers(bed: dict[str, Any], nodes: np.ndarray) -> np.ndarray:
        tip = bed["node_tip"][nodes]
        return np.where(tip >= 0, bed["tip_name"][np.maximum(tip, 0)], np.uint64(0))

    mine = np.flatnonzero(deep(small, COMPARED_FROM))
    theirs = np.flatnonzero(deep(large, COMPARED_FROM))
    assert len(mine) > 300
    for name in ("x", "y", "node_step", "node_round"):
        np.testing.assert_array_equal(small[name][mine], large[name][theirs], err_msg=name)
    np.testing.assert_array_equal(makers(small, mine), makers(large, theirs))
    assert (small["node_tip"][mine] == -1).sum() > 10 < (small["node_round"][mine] > 12).sum()

    def pieces(bed: dict[str, Any]) -> np.ndarray:
        inside = deep(bed, COMPARED_FROM)
        both = inside[bed["a"]] & inside[bed["b"]]
        a, b = bed["a"][both], bed["b"][both]
        return np.column_stack([bed["x"][a], bed["y"][a], bed["x"][b], bed["y"][b]])

    assert len(pieces(small)) > 300
    np.testing.assert_array_equal(pieces(small), pieces(large))

    # printed, and held only to the bound: how far inside the smaller box the first
    # difference lies
    def places(bed: dict[str, Any]) -> set[tuple[float, float]]:
        inside = deep(bed, 0.0)
        return set(zip(bed["x"][inside].tolist(), bed["y"][inside].tolist()))

    differing = np.array(sorted(places(small) ^ places(large)))
    deepest = float(depth_inside(FIELD, differing[:, 0], differing[:, 1]).max())
    print(f"\nthe first difference lies {deepest:.3f} mm inside the smaller box")
    assert len(differing) > 0 and deepest < COMPARED_FROM


def test_nothing_holds_a_tip_inside_its_box(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """A tip that leaves the box goes on like any other: nodes are made beyond it, also
    by tips that were born beyond it, and their courses are as long as any."""
    small, _ = two_boxes
    beyond = -depth_inside(FIELD, small["x"], small["y"])
    made = small["node_tip"] >= 0
    assert (beyond[made] > 0).sum() > 500 and beyond.max() > 0.1
    born_beyond = beyond[small["tip_born"]] > 0
    assert born_beyond.sum() > 100 and ages(small)[born_beyond].max() >= 12
    # and it branches there: tips are born farther out than any seed stands
    assert (beyond[small["tip_born"]] > 2 * PITCH).sum() > 5


def test_a_bed_is_the_same_bed_when_it_is_grown_again(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """The same bytes from the same tissue, whatever numpy's generator and Python's have
    done in between, and neither is advanced; what growth was given is as it was."""
    small, _ = two_boxes
    fixed, tips = seeded(FIELD)
    second = second_wave(FIELD)
    given = [
        {name: values.copy() for name, values in part.items()}
        for part in (fixed, tips, second)
    ]
    np.random.seed(5)
    random.seed(5)
    numpy_before, python_before = np.random.get_state(), random.getstate()
    again = lone(fixed, tips, rules_of(1), box=FIELD, second=second)
    assert np.random.get_state()[1].tobytes() == numpy_before[1].tobytes()
    assert random.getstate() == python_before
    assert list(again) == list(small)
    for name, values in small.items():
        if name == "far_places":
            assert again[name] == values
        else:
            assert again[name].tobytes() == values.tobytes(), name
            assert again[name].dtype == values.dtype, name
    for part, before in zip((fixed, tips, second), given):
        for name, values in part.items():
            assert values.tobytes() == before[name].tobytes(), name


################################################
# What a bed is made of: the order of creation #
################################################


def test_nodes_tips_and_pieces_stand_in_the_order_of_their_creation(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """The fixed nodes as they were given, then round after round what was made; the
    tips that were given first, then branches and the tips of the second wave; a tip
    lays one node for every step, each a piece from its last end."""
    bed, _ = two_boxes
    fixed, tips = seeded(FIELD)
    count, given = len(fixed["x"]), len(tips["node"])
    np.testing.assert_array_equal(bed["x"][:count], fixed["x"])
    np.testing.assert_array_equal(bed["y"][:count], fixed["y"])
    assert np.all(bed["node_tip"][:count] == -1) and np.all(bed["node_step"][:count] == 0)
    np.testing.assert_array_equal(bed["tip_name"][:given], tips["name"])
    np.testing.assert_array_equal(bed["tip_born"][:given], tips["node"])
    assert np.all(bed["tip_parent"][:given] == -1)

    # the nodes that tips made: later rounds behind earlier ones, within a round in the
    # order of the tips; the step of a node is the number of the step of its tip
    made = np.flatnonzero(bed["node_tip"] >= 0)
    rounds, makers = bed["node_round"][made], bed["node_tip"][made]
    assert np.all(np.diff(rounds) >= 0) and rounds.min() == 0 and rounds.max() == 23
    same_round = np.diff(rounds) == 0
    assert np.all(np.diff(makers)[same_round] > 0)
    steps = ages(bed)
    assert np.bincount(makers, minlength=len(steps)).tolist() == steps.tolist()

    # the pieces: a step runs from the last end of its tip to the new node, a fusion
    # from the end of its tip to a node that stood, and a tip fuses once at most
    a, b, tip = bed["a"], bed["b"], bed["piece_tip"]
    assert np.all(tip >= 0) and not bed["piece_arm"].any()
    step = np.zeros(len(a), bool)
    step[np.unique(b, return_index=True)[1]] = True
    step &= bed["node_tip"][b] == tip
    assert step.sum() == len(made)
    np.testing.assert_array_equal(b[step], made)
    first = bed["node_step"][b] == 1
    assert np.all(a[step & first] == bed["tip_born"][tip[step & first]])
    later = step & ~first
    assert np.all(bed["node_tip"][a[later]] == tip[later])
    assert np.all(bed["node_step"][a[later]] == bed["node_step"][b[later]] - 1)
    fusions = np.bincount(tip[~step], minlength=len(steps))
    assert set(fusions.tolist()) == {0, 1}
    np.testing.assert_array_equal(fusions == 1, bed["tip_end"] == FUSED)
    np.testing.assert_array_equal(a[~step], ends(bed)[tip[~step]])
    # the pieces of a round: its fusions, then its steps, each in the order of the tips
    of_round = np.where(step, bed["node_round"][b], -1)
    for number in (0, 5, 13, 23):
        stepping = np.flatnonzero(of_round == number)
        assert np.all(np.diff(stepping) == 1) and np.all(np.diff(tip[stepping]) > 0)
        before = np.flatnonzero(of_round == number - 1)
        between = np.arange(before[-1] + 1, stepping[0]) if number else np.arange(0)
        assert not step[between].any() and np.all(np.diff(tip[between]) > 0)


def test_a_branch_is_named_by_its_tip_and_the_number_of_the_branch(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """A branch is born at a node that its tip has just made, is named by a hash of the
    name of that tip and of how many branches the tip has sent before, and stands
    behind every tip that was there when it was born."""
    bed, _ = two_boxes
    parent = bed["tip_parent"]
    branch = np.flatnonzero(parent >= 0)
    assert len(branch) > 400 and np.all(parent[branch] < branch)
    np.testing.assert_array_equal(bed["node_tip"][bed["tip_born"][branch]], parent[branch])
    number = np.zeros(len(branch), np.int64)
    seen: dict[int, int] = {}
    for place, tip in enumerate(parent[branch].tolist()):
        number[place] = seen.get(tip, 0)
        seen[tip] = number[place] + 1
    assert number.max() >= 1
    names = tissue.hash_u64(bed["tip_name"][parent[branch]], BRANCH, number, 3)
    np.testing.assert_array_equal(bed["tip_name"][branch], names)
    # no branch is born from round 14 on, and none before its tip has taken four steps
    born_in = bed["node_round"][bed["tip_born"][branch]]
    assert born_in.max() == 13 and bed["node_step"][bed["tip_born"][branch]].min() >= 4
    # the rank of every tip is a hash of its name
    rank = tissue.hash01(bed["tip_name"], tissue.STREAMS["rank"], 1)
    np.testing.assert_array_equal(bed["tip_rank"], rank)


def test_every_tip_ends_in_one_of_the_ways_that_the_rules_name(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """Without a barrier, an inner edge or a bed below, a tip fuses or is left unfused
    after the last round; nearly all fuse, and no tip is still alive."""
    bed, _ = two_boxes
    end = np.bincount(bed["tip_end"], minlength=6)
    assert end[ALIVE] == end[ENDED] == end[LEFT_THE_PLANE] == end[JOINED_THE_BED_ABOVE] == 0
    assert end[FUSED] > 0.95 * len(bed["tip_end"]) and end[UNFUSED] > 0
    assert len(bed["dive_node"]) == len(bed["rise_node"]) == 0
    # a piece is a step of 10 um or a fusion over the reach of the filopodia at most
    length = np.hypot(
        bed["x"][bed["a"]] - bed["x"][bed["b"]], bed["y"][bed["a"]] - bed["y"][bed["b"]]
    )
    fusion = bed["node_tip"][bed["b"]] != bed["piece_tip"]
    np.testing.assert_allclose(length[~fusion], STEP, rtol=0, atol=1e-15)
    assert length.max() <= REACH


def numbered(bed: dict[str, Any]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The branches of a bed, the number of each among the branches of its tip, and
    the steps that its tip took since its last branch, or since its own birth."""
    parent = bed["tip_parent"]
    branch = np.flatnonzero(parent >= 0)
    at_step = bed["node_step"][bed["tip_born"][branch]]
    number, since = np.zeros(len(branch), np.int64), np.zeros(len(branch), np.int64)
    seen: dict[int, tuple[int, int]] = {}
    for place, tip in enumerate(parent[branch].tolist()):
        count, last = seen.get(tip, (0, 0))
        number[place], since[place] = count, at_step[place] - last
        seen[tip] = (count + 1, int(at_step[place]))
    return branch, number, since


def test_a_branch_is_due_after_a_hashed_number_of_steps(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """A branch is born when its tip has taken as many steps since its last branch as a
    hash of its name and of the number of the branch says: the least, and beyond it an
    exponential number about the mean; or an even number of steps later, where its side
    was not free. A branch waits two steps longer for its own first branch."""
    bed, _ = two_boxes
    rules = rules_of(1)
    branch, number, since = numbered(bed)
    parent = bed["tip_parent"][branch]
    share = tissue.hash01(bed["tip_name"][parent], BRANCH, number, 0)
    beyond = rules["branch_mean"] - rules["branch_least"]
    due = rules["branch_least"] + np.floor(-np.log(1.0 - share) * beyond).astype(np.int64)
    of_a_branch = (number == 0) & (bed["tip_parent"][parent] >= 0)
    waited = since - due - np.where(of_a_branch, 2, 0)
    assert np.all(waited >= 0) and np.all(waited % 2 == 0)
    assert (waited == 0).sum() > 200 and (waited > 0).sum() > 30 and number.max() >= 1
    assert (waited[of_a_branch] == 0).sum() >= 3
    assert rules["branch_least"] == 4 and beyond == 10.0
    assert due.min() == 4 and due.max() > 10


def test_a_branch_leaves_to_a_hashed_side_at_a_hashed_angle() -> None:
    """On tips that take no turn of their own: a branch leaves the heading with which
    its tip came to the node, to the left or to the right and at an angle between the
    two of the rule, as two hashes of the name of its tip and of the number of the
    branch say; it takes its first step in the round after."""
    rules = rules_of(1, wobble_deg=0.0)
    bed = grown(SMALL, rules)
    branch, number, _ = numbered(bed)
    assert len(branch) > 60
    born, name = bed["tip_born"][branch], bed["tip_name"][bed["tip_parent"][branch]]
    step_to = np.full(len(bed["x"]), -1)
    steps = np.flatnonzero(bed["node_tip"][bed["b"]] == bed["piece_tip"])
    step_to[bed["b"][steps][::-1]] = steps[::-1]
    came = step_to[born]
    heading = np.arctan2(
        bed["y"][bed["b"][came]] - bed["y"][bed["a"][came]],
        bed["x"][bed["b"][came]] - bed["x"][bed["a"][came]],
    )
    first_node = np.full(len(bed["tip_name"]), -1)
    firsts = np.flatnonzero(bed["node_step"] == 1)
    first_node[bed["node_tip"][firsts]] = firsts
    stepped = first_node[branch] >= 0
    to, of = first_node[branch][stepped], born[stepped]
    assert stepped.sum() > 50
    left = np.arctan2(bed["y"][to] - bed["y"][of], bed["x"][to] - bed["x"][of])
    side = np.where(tissue.hash01(name, BRANCH, number, 1) < 0.5, 1.0, -1.0)
    least, most = rules["branch_angle_deg"]
    angle = np.deg2rad(least + (most - least) * tissue.hash01(name, BRANCH, number, 2)) * side
    turned = np.angle(np.exp(1j * (left - heading[stepped])))
    np.testing.assert_allclose(turned, angle[stepped], rtol=0, atol=1e-9)
    assert (least, most) == (50.0, 85.0) and set(side[stepped].tolist()) == {1.0, -1.0}
    np.testing.assert_array_equal(bed["node_round"][to], bed["node_round"][of] + 1)


def test_a_tip_on_its_free_steps_sends_no_branch_and_owes_none() -> None:
    """Tips are born in the middle of a strip that may not be entered, with free steps
    to leave it, and by the rules of this test a branch is due at every step. The
    first branch of each is born at its first node outside the strip, where its free
    steps have ended: it did not ask for one before, and so did not put one off."""
    wide = strip(0.0, 0.03, 0.002)
    x, y = np.zeros(8), 0.2 + 0.1 * np.arange(8)
    tips = tips_at(np.arange(8), np.zeros(8), place_names(x, y), free=5)
    rules = rules_of(1, wobble_deg=0.0, branch_least=1, branch_mean=1.0, rounds=5)
    bed = lone(fixed_nodes(x, y), tips, rules, wide, box=WIDE)
    inside = (wide(bed["x"], bed["y"])[0] >= 1.0) & (bed["node_tip"] >= 0)
    assert bed["node_step"][inside].max() == 3 and inside.sum() == 3 * 8
    branch = np.flatnonzero(bed["tip_parent"] >= 0)
    first = branch[np.unique(bed["tip_parent"][branch], return_index=True)[1]]
    assert bed["tip_parent"][first].tolist() == list(range(8))
    born = bed["tip_born"][first]
    assert bed["node_step"][born].tolist() == [4] * 8
    np.testing.assert_allclose(bed["x"][born], 0.040, rtol=0, atol=1e-15)


#########################
# What a tip fuses with #
#########################


def test_a_tip_that_has_taken_no_step_finds_nothing() -> None:
    """A node 15 um in front of a new tip is not fused with at once: the tip steps, and
    fuses with it in the next round."""
    fixed = fixed_nodes([0.0, 0.015], [0.6, 0.6])
    tips = tips_at([0], [0.0], place_names([0.0], [0.6]))
    bed = lone(fixed, tips, rules_of(1), box=WIDE)
    assert bed["tip_end"].tolist() == [FUSED] and ages(bed).tolist() == [1]
    assert bed["a"].tolist() == [0, 2] and bed["b"].tolist() == [2, 1]
    assert bed["node_round"].tolist() == [0, 0, 0]


@pytest.mark.parametrize("side", (1.0, -1.0))
def test_after_the_last_round_a_tip_fuses_with_what_lies_within_24_um_of_its_end(
    side: float,
) -> None:
    """After the last round a tip that is still alive fuses with the nearest node
    within ``last_reach`` of its end, in any direction, and no farther than its
    filopodia reach. With the defaults both are 24 um, so that a longer ``last_reach``
    alone changes no bed; what the number is shows where the filopodia reach farther.

    A tip takes five steps along x and ends beside a node, to its left or to its
    right, which it never had in front of it. With filopodia of 30 um it fuses with a
    node 23.9 um from its end and is left unfused 24.1 um from one: the 24 um of
    ``last_reach``. With filopodia of 20 um it fuses 19.9 um from its end and not
    20.1 um: the reach of the filopodia."""
    assert bed_params.PARAMS["last_reach"] == bed_params.PARAMS["reach"] == REACH

    def beside(apart: float, reach: float) -> dict[str, Any]:
        fixed = fixed_nodes([0.0, 0.050], [0.6, 0.6 + side * apart])
        tips = tips_at([0], [0.0], place_names([0.0], [0.6]))
        return lone(fixed, tips, straight(1, rounds=5, reach=reach), box=WIDE)

    for reach, near, far in ((0.030, 0.0239, 0.0241), (0.020, 0.0199, 0.0201)):
        fused, unfused = beside(near, reach), beside(far, reach)
        assert fused["tip_end"].tolist() == [FUSED] and ages(fused).tolist() == [5]
        assert (fused["a"][-1], fused["b"][-1]) == (6, 1) and len(fused["a"]) == 6
        assert unfused["tip_end"].tolist() == [UNFUSED] and ages(unfused).tolist() == [5]
        assert len(unfused["a"]) == 5
        end = ends(unfused)[0]
        assert unfused["x"][end] == pytest.approx(0.050, abs=1e-12)
        assert unfused["y"][end] == pytest.approx(0.6, abs=1e-12)


def test_a_tip_fuses_with_its_own_course_only_some_steps_back() -> None:
    """An axis leads a tip round a ring of six steps, back to the node of its first
    step. The tip fuses with a node of its own course that lies `own_after` steps back
    or more, and passes one that is nearer in steps."""
    centre_y = 0.6

    def around(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        dx, dy = np.asarray(x), np.asarray(y) - centre_y
        from_centre = np.maximum(np.hypot(dx, dy), 1e-12)
        return -dy / from_centre, dx / from_centre, np.ones(np.shape(x))

    fixed = fixed_nodes([0.010], [centre_y])
    tips = tips_at([0], [np.deg2rad(60.0)], place_names([0.010], [centre_y]))

    def led_round(own_after: int) -> dict[str, Any]:
        rules = straight(1, align=2.0, turn_cap_deg=60.0, cone_deg=95.0, rounds=9)
        return lone(fixed, tips, dict(rules, own_after=own_after), box=WIDE, axis=around)

    # with four, the tip that has taken five steps finds the node of its first step in
    # front of it, four steps back
    four = led_round(4)
    assert four["tip_end"].tolist() == [FUSED] and ages(four).tolist() == [5]
    assert (four["a"][-1], four["b"][-1]) == (5, 1)
    from_centre = np.hypot(four["x"], four["y"] - centre_y)
    np.testing.assert_allclose(from_centre, 0.010, rtol=0, atol=1e-9)
    # with five it has to take one step more, onto the place where it was born
    five = led_round(5)
    assert five["tip_end"].tolist() == [FUSED] and ages(five).tolist() == [6]
    assert (five["a"][-1], five["b"][-1]) == (6, 1)
    # with six it goes round until the last round: when the node of its first step lies
    # six steps back the tip stands on it, and the cell holds the node it has just made
    six = led_round(6)
    assert six["tip_end"].tolist() == [UNFUSED] and ages(six).tolist() == [9]


def test_tips_that_leave_one_node_let_each_other_be_for_three_steps() -> None:
    """Two tips leave one node 30 degrees apart. When growth ends after three steps,
    their ends are 16 um apart, well within reach, and neither has fused with the
    course of the other; after four steps both have. The same two tips from two nodes
    at one place fuse after their first step: it is the node of birth that counts."""
    names = place_names([0.0, 0.0], [0.6, 0.6], [0, 1])
    rank = tissue.hash01(names, tissue.STREAMS["rank"], 1)
    assert rank[0] < rank[1]

    def side_by_side(rounds: int, nodes: int = 1) -> dict[str, Any]:
        fixed = fixed_nodes([0.0] * nodes, [0.6] * nodes)
        tips = tips_at([0, nodes - 1], np.deg2rad([0.0, 30.0]), names)
        return lone(fixed, tips, straight(1, rounds=rounds), box=WIDE)

    for rounds in (1, 2, 3):
        bed = side_by_side(rounds)
        assert bed["tip_end"].tolist() == [UNFUSED, UNFUSED]
        assert ages(bed).tolist() == [rounds, rounds] and len(bed["a"]) == 2 * rounds
    first, second = ends(bed)
    apart = np.hypot(bed["x"][first] - bed["x"][second], bed["y"][first] - bed["y"][second])
    assert apart == pytest.approx(0.060 * np.sin(np.deg2rad(15.0)), abs=1e-12)
    assert 0.015 < apart < REACH
    # after four steps the tip of lower rank joins the end of the other, and the other
    # a node on the course of the first
    four = side_by_side(4)
    assert four["tip_end"].tolist() == [FUSED, FUSED] and ages(four).tolist() == [4, 4]
    assert four["a"][-2:].tolist() == [7, 8] and four["b"][-2:].tolist() == [8, 5]
    # from two nodes at one place: the tip of lower rank joins the end of the other
    two = side_by_side(1, nodes=2)
    assert two["tip_end"].tolist() == [FUSED, UNFUSED]
    assert two["a"].tolist() == [0, 1, 2] and two["b"].tolist() == [2, 3, 3]


def test_a_tip_does_not_fuse_back_with_the_tips_that_joined_its_end() -> None:
    """A tip runs along x. A second tip joins its end from above when it has taken two
    steps, a third from below when it has taken three; both have the lower rank. When
    growth ends after its fourth step, nodes of both lie within reach of its end, and
    besides them only its own last steps, and it stays unfused: a tip remembers the tip
    that joined its end last and the one before, and does not fuse with their last
    three nodes."""
    end = np.array([0.0045, 0.6085])  # of the first tip after two steps
    born = end + np.array([[-0.020, 0.0], [0.009, 0.026], [0.019, -0.036]])
    fixed = fixed_nodes(born[:, 0], born[:, 1])
    names = place_names(born[:, 0], born[:, 1])
    rank = tissue.hash01(names, tissue.STREAMS["rank"], 1)
    assert rank[0] > rank[1] and rank[0] > rank[2]
    tips = tips_at([0, 1, 2], np.deg2rad([0.0, -90.0, 90.0]), names)

    bed = lone(fixed, tips, straight(1, rounds=4), box=WIDE)
    assert bed["tip_end"].tolist() == [UNFUSED, FUSED, FUSED]
    assert ages(bed).tolist() == [4, 2, 3]
    # the end of the second tip with the second node of the first, then the end of the
    # third with its third node
    fusion = bed["node_tip"][bed["b"]] != bed["piece_tip"]
    assert bed["a"][fusion].tolist() == [7, 10] and bed["b"][fusion].tolist() == [6, 9]
    assert bed["node_tip"][[7, 10, 6, 9]].tolist() == [1, 2, 0, 0]
    assert bed["node_step"][[7, 10, 6, 9]].tolist() == [2, 3, 2, 3]
    # what the first tip does not fuse with: the end of the second tip lies 12.5 um
    # from its own, and the node before the end of the third 16 um
    last = ends(bed)[0]
    from_end = np.hypot(bed["x"] - bed["x"][last], bed["y"] - bed["y"][last])
    assert from_end[7] == pytest.approx(0.01253, abs=1e-5)
    assert from_end[8] == pytest.approx(0.01603, abs=1e-5) and bed["node_tip"][8] == 2
    # one round earlier only the second tip has joined: the first fuses with that node
    # of the third, 18 um away, and not with the end of the second, 6 um away
    earlier = lone(fixed, tips, straight(1, rounds=3), box=WIDE)
    assert earlier["tip_end"].tolist() == [FUSED, FUSED, FUSED]
    assert earlier["a"][-2:].tolist() == [9, 10] and earlier["b"][-2:].tolist() == [8, 9]


def test_of_two_tips_that_join_an_end_at_once_the_higher_rank_is_remembered() -> None:
    """Two tips join the end of a third in one round, one from above and one from
    below. When growth ends after its next step, the third fuses with the end of the
    one of lower rank, be it the nearer or the farther of the two: it remembers the
    other alone."""
    end = np.array([0.0045, 0.60625])  # of the first tip after two steps
    born = end + np.array([[-0.020, 0.0], [0.009, 0.026], [0.0085, -0.0265]])
    fixed = fixed_nodes(born[:, 0], born[:, 1])
    # the tip from above ends at node 7, 6.1 um from the last end of the first tip, and
    # the tip from below at node 8, 6.7 um from it
    for number_of_third, lower in ((0, 7), (1, 8)):
        names = place_names(born[:, 0], born[:, 1], [0, 0, number_of_third])
        rank = tissue.hash01(names, tissue.STREAMS["rank"], 1)
        assert rank[0] > max(rank[1], rank[2]) and (rank[1] < rank[2]) == (lower == 7)
        tips = tips_at([0, 1, 2], np.deg2rad([0.0, -90.0, 90.0]), names)
        bed = lone(fixed, tips, straight(1, rounds=3), box=WIDE)
        assert bed["tip_end"].tolist() == [FUSED, FUSED, FUSED]
        assert bed["a"][-4:].tolist() == [7, 8, 6, 9]
        assert bed["b"][-4:].tolist() == [6, 6, 9, lower]
        from_end = np.hypot(bed["x"][[7, 8]] - bed["x"][9], bed["y"][[7, 8]] - bed["y"][9])
        np.testing.assert_allclose(from_end, [0.00608, 0.00667], rtol=0, atol=1e-5)


#########################
# The turn and the step #
#########################


def test_a_tip_leans_to_the_axis_of_its_place() -> None:
    """Per step it takes back a share of the angle between its heading and the axis,
    `align` times the coherence, to whichever end of the axis is nearer; a tip that was
    born across the axis takes back less (`align_cross`)."""

    def along_x(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        return np.ones(np.shape(x)), np.zeros(np.shape(x)), np.full(np.shape(x), 0.5)

    x, y = np.array([-0.3, -0.1, 0.1, 0.3]), np.full(4, 0.6)
    start = np.array([60.0, 120.0, -60.0, 60.0])
    born_across = [False, False, False, True]
    tips = tips_at(np.arange(4), np.deg2rad(start), place_names(x, y), across=born_across)
    rules = straight(1, rounds=8)
    bed = lone(fixed_nodes(x, y), tips, rules, box=WIDE, axis=along_x)
    assert ages(bed).tolist() == [8, 8, 8, 8]
    steps = np.arange(1, 9)
    kept = (1.0 - rules["align"] * 0.5) ** steps
    kept_across = (1.0 - rules["align_cross"] * 0.5) ** steps
    expected = [60.0 * kept, 180.0 - 60.0 * kept, -60.0 * kept, 60.0 * kept_across]
    for tip in range(4):
        nodes = np.flatnonzero(bed["node_tip"] == tip)
        px, py = np.r_[x[tip], bed["x"][nodes]], np.r_[y[tip], bed["y"][nodes]]
        heading = np.rad2deg(np.arctan2(np.diff(py), np.diff(px)))
        np.testing.assert_allclose(heading, expected[tip], rtol=0, atol=1e-9)
    assert rules["align"] == 0.35 and rules["align_cross"] == 0.06
    # an axis without coherence turns no tip, and the largest turn of a step is held
    bed = lone(fixed_nodes(x, y), tips, rules, box=WIDE)
    straight_on = STEP * np.cos(np.deg2rad(start))
    np.testing.assert_allclose(bed["x"][4:8] - x, straight_on, atol=1e-15)

    def along_y(px: np.ndarray, py: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        return np.zeros(np.shape(px)), np.ones(np.shape(px)), np.ones(np.shape(px))

    hard = straight(1, rounds=1, align=3.0)
    one = tips_at([0], [0.0], place_names(x[:1], y[:1]))
    bed = lone(fixed_nodes(x[:1], y[:1]), one, hard, box=WIDE, axis=along_y)
    turn = np.rad2deg(np.arctan2(bed["y"][1] - y[0], bed["x"][1] - x[0]))
    assert hard["turn_cap_deg"] == 40.0 and turn == pytest.approx(40.0, abs=1e-9)


def test_a_tip_in_the_margin_turns_along_the_edge_and_out_of_it() -> None:
    """The rule stated a second time, for tips at eight depths in the margin of a disc
    and with eight headings, one of them born inside what is barred. A tip turns
    towards the edge as it runs on the side to which it heads, and outward the more
    the deeper it stands; the turn is held to `barrier_turn_deg`, and the deeper the
    tip stands the more of it is taken."""
    (cx, cy), radius, band = HOLE
    depth = np.array([0.1, 0.3, 0.5, 0.7, 0.9, 0.95, 1.2, 0.6])
    around = np.deg2rad([10.0, 60.0, 110.0, 160.0, 200.0, 250.0, 300.0, 340.0])
    from_centre = radius + band * (1.0 - depth)
    x, y = cx + from_centre * np.cos(around), cy + from_centre * np.sin(around)
    heading = around + np.deg2rad([80.0, -100.0, 120.0, -60.0, 95.0, -85.0, 50.0, 170.0])
    tips = tips_at(np.arange(8), heading, place_names(x, y))
    rules = straight(1, rounds=1)
    bed = lone(fixed_nodes(x, y), tips, rules, disc(*HOLE))
    assert ages(bed).tolist() == [1] * 8

    out_x, out_y = np.cos(around), np.sin(around)
    hx, hy = np.cos(heading), np.sin(heading)
    side = np.where(hx * out_y - hy * out_x >= 0, 1.0, -1.0)
    outward = np.clip(2.0 * depth - 1.0, 0.0, 1.5)
    to_x, to_y = side * out_y + outward * out_x, -side * out_x + outward * out_y
    away = np.arctan2(hx * to_y - hy * to_x, hx * to_x + hy * to_y)
    held = np.deg2rad(rules["barrier_turn_deg"])
    turn = np.minimum(1.0, 1.5 * depth) * np.clip(away, -held, held)
    # some of these turns are held and some are not, and none reaches the largest turn
    assert (np.abs(away) > held).sum() == 2 and rules["barrier_turn_deg"] == 38.0
    assert np.abs(turn).max() <= np.deg2rad(rules["turn_cap_deg"]) and outward.max() > 1.3
    np.testing.assert_allclose(bed["x"][8:], x + STEP * np.cos(heading + turn), atol=1e-12)
    np.testing.assert_allclose(bed["y"][8:], y + STEP * np.sin(heading + turn), atol=1e-12)


def test_a_tip_whose_step_is_barred_tries_the_side_that_a_hash_names_first() -> None:
    """It tries its heading turned by 25, 50, 75 and 100 degrees, to one side and then
    to the other, and takes the first step that is free. Eight um before a wall that is
    50 degrees, two um before it 100; where no turn is free it ends."""
    y = 0.2 + 0.1 * np.arange(8)
    for before, turned in ((0.008, 50.0), (0.002, 100.0)):
        x = np.full(8, -before)
        names = place_names(x, y)
        tips = tips_at(np.arange(8), np.zeros(8), names)
        bed = lone(fixed_nodes(x, y), tips, straight(1, rounds=1), step_wall, box=WIDE)
        side = np.where(tissue.hash01(names, WOBBLE, 0, 9) < 0.5, 1.0, -1.0)
        assert set(side.tolist()) == {1.0, -1.0} and ages(bed).tolist() == [1] * 8
        angle = np.deg2rad(turned) * side
        np.testing.assert_allclose(bed["x"][8:], x + STEP * np.cos(angle), rtol=0, atol=1e-15)
        np.testing.assert_allclose(bed["y"][8:], y + STEP * np.sin(angle), rtol=0, atol=1e-15)
    # the side is drawn anew at every step: a hash of the name of the tip and of its age
    x = np.full(8, -0.018)
    names = place_names(x, y)
    tips = tips_at(np.arange(8), np.zeros(8), names)
    bed = lone(fixed_nodes(x, y), tips, straight(1, rounds=2), step_wall, box=WIDE)
    side = np.where(tissue.hash01(names, WOBBLE, 1, 9) < 0.5, 1.0, -1.0)
    beside = y + STEP * np.sin(np.deg2rad(50.0)) * side
    np.testing.assert_allclose(bed["y"][16:], beside, atol=1e-15)

    # in a slot that is narrower than a step is long no turn is free
    def slot(px: np.ndarray, py: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        open_ = (np.abs(np.asarray(py) - 0.6) < 0.001) & (np.asarray(px) < 0.0)
        return np.where(open_, 0.0, 1.0), np.zeros(np.shape(px)), np.ones(np.shape(px))

    one = tips_at([0], [0.0], place_names([-0.015], [0.6]))
    bed = lone(fixed_nodes([-0.015], [0.6]), one, straight(1), slot, box=WIDE)
    assert bed["tip_end"].tolist() == [ENDED] and ages(bed).tolist() == [1]


def test_a_tip_that_cannot_take_its_first_step_has_not_left_the_plane() -> None:
    """A tip that ends where the bed below stands has left the plane only when it has
    taken a step; and one that is born in what is barred without free steps takes none."""
    wide = strip(0.0, 0.03, 0.002)
    fixed = fixed_nodes([-0.015], [0.6])
    tips = tips_at([0], [0.0], place_names([-0.015], [0.6]))
    bed = lone(fixed, tips, rules_of(1), wide, box=WIDE, can_dive=everywhere)
    assert bed["tip_end"].tolist() == [ENDED] and len(bed["x"]) == 1
    assert len(bed["dive_node"]) == 0


def test_free_steps_end_when_a_tip_has_left_what_is_barred() -> None:
    """A tip that is born inside what is barred with four free steps and comes out
    after two has none left: the next barrier turns it like any other tip."""

    def two_walls(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        x = np.asarray(x)
        barred = (x < -0.030) | (x > 0.0)
        out_x = np.where(x > -0.015, -1.0, 1.0)
        return np.where(barred, 1.0, 0.0), out_x, np.zeros(np.shape(x))

    fixed = fixed_nodes([-0.045], [0.6])
    tips = tips_at([0], [0.0], place_names([-0.045], [0.6]), free=4)
    bed = lone(fixed, tips, straight(1, rounds=6), two_walls, box=WIDE)
    barred = two_walls(bed["x"], bed["y"])[0] >= 1.0
    # its first node lies in the wall that it leaves, and none in the wall that it meets
    assert barred.tolist() == [True, True, False, False, False, False, False]
    np.testing.assert_allclose(bed["x"][1:4], [-0.035, -0.025, -0.015], atol=1e-15)
    assert np.all(bed["x"][4:] < 0.0) and ages(bed).tolist() == [6]
    # with a port in reach it fuses from inside the wall, on its free steps; a tip
    # whose free steps are used while it stands in what is barred ends at once, and
    # does not live to fuse
    nodes = fixed_nodes([-0.065, -0.040], [0.6, 0.612], port=[False, True])
    for free, how, steps in ((4, FUSED, 1), (1, ENDED, 1)):
        tips = tips_at([0], [0.0], place_names([-0.065], [0.6]), free=free)
        bed = lone(nodes, tips, straight(1, rounds=6), two_walls, box=WIDE)
        assert bed["tip_end"].tolist() == [how] and ages(bed).tolist() == [steps]
        assert len(bed["a"]) == (2 if how == FUSED else 1)


#########################################
# The occupancy and the ranks in a cell #
#########################################


def test_a_cell_of_the_occupancy_holds_the_node_of_the_highest_rank_of_a_batch() -> None:
    """Of the nodes of one batch that fall into one cell the one of the highest rank
    stays, and a later batch takes the place of what an earlier one left. A node beyond
    the box is entered into the nearest cell on its edge."""
    box = (-0.030, 0.030, 0.600, 0.660)
    lattice = beds._Occupancy(box, CELL, 3)
    assert lattice.shape == (6 + 6, 6 + 6) and (lattice.node == -1).all()
    x = np.array([0.001, 0.002, 0.011, 0.013, -0.029])
    y = np.array([0.601, 0.602, 0.611, 0.601, 0.659])
    lattice.write(x, y, np.arange(5), np.array([0.3, 0.9, 0.5, 0.1, 0.2]))
    row, column = lattice.index(x, y)
    assert row.tolist() == [3, 3, 3, 3, 7] and column.tolist() == [6, 6, 6, 7, 3]
    assert lattice.node[3, 6] == 1 and lattice.node[3, 7] == 3 and lattice.node[7, 3] == 4
    assert (lattice.node >= 0).sum() == 3
    # a later batch replaces, whatever its rank
    lattice.write(x[:1], y[:1], np.array([9]), np.array([0.0]))
    assert lattice.node[3, 6] == 9
    # beyond the box: the cell on its edge, and never the border
    row, column = lattice.index(np.array([-1.0, 1.0, 0.0]), np.array([0.0, 2.0, 0.63]))
    assert row.tolist() == [3, 8, 5] and column.tolist() == [3, 8, 6]
    lattice.write(np.array([5.0]), np.array([-5.0]), np.array([7]), np.array([0.5]))
    assert lattice.node[3, 8] == 7 and (lattice.node[:3] == -1).all()
    assert (lattice.node[:, :3] == -1).all() and (lattice.node[:, 9:] == -1).all()
    # the cells about a place, row after row
    about = lattice.about(np.array([0.001]), np.array([0.601]), 1)
    assert about.shape == (1, 9)
    assert about[0].tolist() == [-1, -1, -1, -1, 9, 3, -1, -1, -1]


def test_of_the_fixed_nodes_of_one_cell_a_tip_finds_the_one_of_the_highest_rank() -> None:
    """The rank of a node that stands before growth is a hash of the bed and of the 1 um
    cell of its place. A tip beside two such nodes in one cell of the occupancy fuses
    with the one of the higher rank, also where the other is nearer."""
    y = 0.15 + 0.1 * np.arange(8)
    cell_y = CELL * np.floor(y / CELL)
    near_x, near_y = np.full(8, 0.001), cell_y + 0.001
    far_x, far_y = np.full(8, 0.004), cell_y + 0.008
    x = np.r_[np.full(8, -0.018), near_x, far_x]
    fixed = fixed_nodes(x, np.r_[cell_y + 0.001, near_y, far_y])
    tips = tips_at(np.arange(8), np.zeros(8), place_names(x[:8], cell_y + 0.001))
    bed = lone(fixed, tips, straight(1, rounds=1), box=WIDE)
    assert bed["tip_end"].tolist() == [FUSED] * 8

    def rank(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        return tissue.hash01(KEY, tissue.STREAMS["place"], *tissue.cell_names(px, py))

    farther_wins = rank(far_x, far_y) > rank(near_x, near_y)
    assert 2 <= farther_wins.sum() <= 6
    fused_with = bed["b"][8:]
    np.testing.assert_array_equal(fused_with, np.where(farther_wins, 16, 8) + np.arange(8))


###################
# The second wave #
###################


def test_tissue_far_from_every_vessel_sends_out_two_tips() -> None:
    """With one node in a corner and nothing else, most places of the second wave are
    far from every vessel. The far places that stay keep apart by their distance; each
    is a node and sends one tip along its heading and one against it, named by a hash
    of its name."""
    box = (0.2, 0.8, -0.9, -0.4)
    second = second_wave(box)
    fixed = fixed_nodes([box[0] + 0.006], [box[2] + 0.006])
    bed = lone(fixed, no_tips(), rules_of(3), box=box, second=second)
    far = np.flatnonzero((bed["node_tip"] == -1) & (np.arange(len(bed["x"])) > 0))
    assert bed["far_places"] == len(far) > 50
    np.testing.assert_array_equal(far, np.arange(1, 1 + len(far)))
    number = {at: k for k, at in enumerate(zip(second["x"].tolist(), second["y"].tolist()))}
    of_second = np.array(
        [number[at] for at in zip(bed["x"][far].tolist(), bed["y"][far].tolist())]
    )
    assert np.all(np.diff(of_second) > 0)
    # they keep apart; which places are far, and which of them stay, is the next test
    points = np.column_stack([second["x"], second["y"]])[of_second]
    nearest, _ = cKDTree(points).query(points, 2)
    assert nearest[:, 1].min() >= FAR
    # the two tips of each: all along their headings, then all against
    count = len(far)
    assert len(bed["tip_name"]) >= 2 * count
    np.testing.assert_array_equal(bed["tip_born"][: 2 * count], np.r_[far, far])
    arm = np.r_[np.zeros(count, np.int64), np.ones(count, np.int64)]
    twice = np.r_[of_second, of_second]
    names = tissue.hash_u64(second["name"][twice], BRANCH, arm, 5)
    np.testing.assert_array_equal(bed["tip_name"][: 2 * count], names)
    assert np.all(bed["tip_parent"][: 2 * count] == -1)
    # they first act in the round after `second_at`, and step off along and against
    first = np.flatnonzero((bed["node_step"] == 1) & (bed["node_tip"] < 2 * count))
    assert len(first) == 2 * count and set(bed["node_round"][first].tolist()) == {13}
    tip = bed["node_tip"][first]
    step_x = bed["x"][first] - bed["x"][bed["tip_born"][tip]]
    step_y = bed["y"][first] - bed["y"][bed["tip_born"][tip]]
    way = np.where(tip < count, 1.0, -1.0)
    heading_x, heading_y = second["hx"][twice[tip]], second["hy"][twice[tip]]
    along = (step_x * heading_x + step_y * heading_y) * way / STEP
    assert along.min() > np.cos(np.deg2rad(40.0)) - 1e-9 and np.median(along) > 0.98


def test_the_second_wave_by_its_rule() -> None:
    """The rule stated a second time, cell by cell, with a node, a disc that is barred
    and a wall beyond the box: which cells are supplied, which places are far, which of
    them stay."""
    box = (0.2, 0.8, -0.9, -0.4)
    hole = disc((0.55, -0.6), 0.08, 0.01)

    def barrier(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        depth, out_x, out_y = hole(x, y)
        beyond = np.asarray(x) > box[1] + 0.05
        return np.where(beyond, 1.0, depth), np.where(beyond, -1.0, out_x), out_y

    places = beds.lattice_places(KEY, SECOND, box, PITCH)
    keep = barrier(places["x"], places["y"])[0] <= 0.0
    x, y, i, j, rank = (places[name][keep] for name in ("x", "y", "i", "j", "rank"))
    far = 0.04 + 0.06 * tissue.hash01(KEY, SECOND, i, j, 6)
    heading = 2.0 * np.pi * tissue.hash01(KEY, SECOND, i, j, 5)
    second = dict(x=x, y=y, rank=rank, far=far, hx=np.cos(heading), hy=np.sin(heading))
    second["name"] = tissue.hash_u64(KEY, SECOND, i, j, 9)
    node_x, node_y = box[0] + 0.306, box[2] + 0.106
    rules = rules_of(3)
    bed = lone(fixed_nodes([node_x], [node_y]), no_tips(), rules, barrier, box, second=second)

    # the lattice of cells: the box, and a border of nine cells about it
    pad = int(np.ceil((rules["room_most"] + CELL) / CELL)) + 1
    assert pad == 9
    first_column, first_row = int(np.floor(box[0] / CELL)), int(np.floor(box[2] / CELL))
    last_column, last_row = int(np.floor(box[1] / CELL)), int(np.floor(box[3] / CELL))
    columns = np.arange(first_column - pad, last_column + pad + 1)
    rows = np.arange(first_row - pad, last_row + pad + 1)
    supplied = np.zeros((len(rows), len(columns)), bool)
    node_row, node_column = int(np.floor(node_y / CELL)), int(np.floor(node_x / CELL))
    supplied[node_row - rows[0], node_column - columns[0]] = True
    # what is barred: asked at the far corner of every cell whose two numbers are even,
    # for that cell and the three that share the corner
    for column in columns[columns % 2 == 0]:
        for row in rows[rows % 2 == 0]:
            corner = np.array([CELL * (column + 1)]), np.array([CELL * (row + 1)])
            if barrier(*corner)[0][0] >= 1.0:
                down, right = row - rows[0], column - columns[0]
                supplied[down : down + 2, right : right + 2] = True
    at_row, at_column = np.nonzero(supplied)
    cell_column = np.clip(np.floor(x / CELL), first_column, last_column) - columns[0]
    cell_row = np.clip(np.floor(y / CELL), first_row, last_row) - rows[0]
    to_supplied = CELL * np.hypot(
        cell_column[:, None] - at_column[None, :], cell_row[:, None] - at_row[None, :]
    ).min(axis=1)
    is_far = np.flatnonzero(to_supplied > far)
    apart = np.hypot(
        x[is_far][:, None] - x[is_far][None, :], y[is_far][:, None] - y[is_far][None, :]
    )
    clash = apart < 0.5 * (far[is_far][:, None] + far[is_far][None, :])
    goes = (clash & (rank[is_far][None, :] > rank[is_far][:, None])).any(axis=1)
    stays = is_far[~goes]

    assert bed["far_places"] == len(stays) > 25 and goes.sum() > 100
    np.testing.assert_array_equal(bed["x"][1 : 1 + len(stays)], x[stays])
    np.testing.assert_array_equal(bed["y"][1 : 1 + len(stays)], y[stays])
    # the wall beyond the box counts, four to five cells from the last cells of the
    # box: a place there whose distance is larger is not far, though it is far where
    # the wall is not
    beside = (x > box[1] - 0.02) & (far > 0.065)
    assert beside.sum() > 20 and not beside[is_far].any()
    open_ = lone(fixed_nodes([node_x], [node_y]), no_tips(), rules, hole, box, second=second)
    without_wall = set(open_["x"][1 : 1 + open_["far_places"]].tolist())
    assert without_wall & set(x[beside].tolist())
    # a far place is a node of the occupancy: tips fuse with it
    fusion = bed["node_tip"][bed["b"]] != bed["piece_tip"]
    assert np.isin(bed["b"][fusion], np.arange(1, 1 + len(stays))).any()


def test_a_second_wave_is_made_once_and_only_where_tissue_is_far(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """In a grown bed few places are still far when the second wave is due; without
    places of the second wave, and with a wave that would be due after the last round,
    there is none."""
    bed, _ = two_boxes
    far = (bed["node_tip"] == -1) & (np.arange(len(bed["x"])) >= len(seeded(FIELD)[0]["x"]))
    assert bed["far_places"] == far.sum() and 20 < far.sum() < 0.01 * len(bed["x"])
    box = larger(SMALL, -0.3)
    assert grown(box, rules_of(1), wave=False)["far_places"] == 0
    assert grown(box, rules_of(1, second_at=23))["far_places"] == 0
    assert grown(box, rules_of(1, second_at=3))["far_places"] > 0


#########################################
# What may not be entered, and the seam #
#########################################

HOLE = ((-0.2, 0.8), 0.15, 0.02)


def test_no_tip_enters_what_is_barred() -> None:
    """No node that a tip made lies where the barrier is 1 or more, and no far place of
    the second wave; the bed stands all round the disc."""
    barrier = disc(*HOLE)
    bed = grown(SMALL, rules_of(1), barrier)
    depth, _, _ = barrier(bed["x"], bed["y"])
    count = len(seeded(SMALL, barrier)[0]["x"])
    assert depth[count:].max() < 1.0
    from_centre = np.hypot(bed["x"] - HOLE[0][0], bed["y"] - HOLE[0][1])
    ring = (from_centre > HOLE[1]) & (from_centre < HOLE[1] + 0.05)
    turn = np.arctan2(bed["y"] - HOLE[0][1], bed["x"] - HOLE[0][0])[ring]
    assert len(np.unique(np.floor(turn / (2 * np.pi) * 24))) == 24
    assert set(np.unique(bed["tip_end"]).tolist()) <= {FUSED, ENDED, UNFUSED}


def test_a_tip_with_free_steps_may_run_inside_what_is_barred_for_as_many_steps() -> None:
    """A tip that leaves a place inside the disc towards its edge comes out; one that
    heads for the middle ends when its free steps are used, with its nodes made. Their
    nodes inside what is barred are the only ones, and none is beyond its free steps."""
    barrier = disc(*HOLE)
    (cx, cy), radius, _ = HOLE
    inside_x, inside_y = cx + radius - 0.015, cy
    fixed, tips = seeded(SMALL, barrier)
    count = len(fixed["x"])
    place = np.array([count, count])
    fixed = fixed_nodes(np.r_[fixed["x"], inside_x], np.r_[fixed["y"], inside_y])
    names = place_names([inside_x] * 2, [inside_y] * 2, [0, 1])
    of_place = tips_at(place, [0.0, np.pi], names, free=[4, 3])
    tips = {name: np.r_[tips[name], of_place[name]] for name in tips}
    bed = beds.grow(KEY, SMALL, fixed, tips, no_axis, barrier, rules_of(1), uniform(0.02))
    out, inward = len(tips["node"]) - 2, len(tips["node"]) - 1
    depth, _, _ = barrier(bed["x"], bed["y"])
    barred = np.flatnonzero((depth >= 1.0) & (bed["node_tip"] >= 0))
    assert set(bed["node_tip"][barred].tolist()) == {out, inward}
    assert np.all(bed["node_step"][barred] <= np.where(bed["node_tip"][barred] == out, 4, 3))
    assert ages(bed)[inward] == 3 and bed["tip_end"][inward] == ENDED
    assert (bed["node_tip"][barred] == inward).sum() == 3
    assert ages(bed)[out] > 2 and (bed["node_tip"][barred] == out).sum() <= 2
    # without free steps a tip that would step into what is barred is not born there
    no_free = {name: values.copy() for name, values in tips.items()}
    no_free["free"][:] = 0
    bed = beds.grow(KEY, SMALL, fixed, no_free, no_axis, barrier, rules_of(1), uniform(0.02))
    depth, _, _ = barrier(bed["x"], bed["y"])
    assert not ((depth >= 1.0) & (bed["node_tip"] >= 0)).any()


SEAM_AT, SEAM_HALF_WIDTH, SEAM_BAND = -0.2, 0.020, 0.002


def seam(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Where the strip is a seam: all of what it bars."""
    return np.abs(np.asarray(x) - SEAM_AT) < SEAM_HALF_WIDTH


def test_no_piece_crosses_a_seam() -> None:
    """A seam wider than the reach of the filopodia is crossed by no piece, and holds
    no node; a tip at it does not run along it as it would along another barrier."""
    barrier = strip(SEAM_AT, SEAM_HALF_WIDTH, SEAM_BAND)
    assert 2 * SEAM_HALF_WIDTH > REACH
    bed = grown(SMALL, rules_of(1), barrier, stop=seam, can_dive=everywhere)
    count = len(seeded(SMALL, barrier)[0]["x"])
    assert not seam(bed["x"], bed["y"])[count:].any()
    side = np.sign(bed["x"] - SEAM_AT)
    assert np.all(side[bed["a"]] == side[bed["b"]])
    assert (side[bed["a"]] < 0).sum() > 1000 < (side[bed["a"]] > 0).sum()

    def at_the_strip(of: dict[str, Any]) -> np.ndarray:
        """The tips whose end lies within a step of the strip."""
        x = of["x"][ends(of)]
        return np.abs(np.abs(x - SEAM_AT) - SEAM_HALF_WIDTH) < STEP + SEAM_BAND

    def beside(of: dict[str, Any]) -> tuple[int, float]:
        """The pieces within 10 um of the strip: how many, and the mean square of the
        cosine of their angle to it."""
        dx, dy = of["x"][of["b"]] - of["x"][of["a"]], of["y"][of["b"]] - of["y"][of["a"]]
        middle = 0.5 * (of["x"][of["a"]] + of["x"][of["b"]])
        near = np.abs(np.abs(middle - SEAM_AT) - SEAM_HALF_WIDTH) < 0.010
        along = dy[near] ** 2 / (dx[near] ** 2 + dy[near] ** 2)
        return int(near.sum()), float(np.mean(along))

    # every tip that ended at the seam is recorded as ended or fused, also where the bed
    # below stands and tips leave the plane elsewhere; and every tip that ended, ended there
    how = bed["tip_end"]
    assert set(how[at_the_strip(bed)].tolist()) == {ENDED, FUSED}
    assert (how[at_the_strip(bed)] == ENDED).sum() == (how == ENDED).sum() > 10
    assert (how == LEFT_THE_PLANE).sum() > 20
    # along a barrier that is no seam tips turn and run; at the seam they do not
    plain = grown(SMALL, rules_of(1), barrier, can_dive=everywhere)
    assert not (plain["tip_end"] == ENDED).any()
    (pieces, along), (pieces_plain, along_plain) = beside(bed), beside(plain)
    assert pieces_plain > 3 * pieces > 30 and along < 0.6 < 0.75 < along_plain


def test_a_tip_at_a_seam_fuses_or_ends_and_does_not_leave_the_plane() -> None:
    """Tips that head straight for a seam with no vessel near end where they stand,
    also where the bed below stands; one with a node beside it within the reach of its
    filopodia, though not in front, fuses with that node. At a barrier that is no seam
    the same tips pass beside it and go on."""
    barrier = strip(SEAM_AT, SEAM_HALF_WIDTH, SEAM_BAND)
    edge = SEAM_AT - SEAM_HALF_WIDTH
    y = np.array([0.4, 0.6, 0.8, 1.0, 1.2])
    x = np.full(5, edge - 0.015)
    # a node beside the third tip: 18 um to its side once it has taken a step
    fixed = fixed_nodes(np.r_[x, edge - 0.006], np.r_[y, y[2] + 0.018])
    tips = tips_at(np.arange(5), np.zeros(5), place_names(x, y))
    rules = rules_of(1)
    bed = lone(fixed, tips, rules, barrier, stop=seam, can_dive=everywhere)
    assert bed["tip_end"].tolist() == [ENDED, ENDED, FUSED, ENDED, ENDED]
    assert len(bed["dive_node"]) == 0
    assert ages(bed).tolist() == [1, 1, 1, 1, 1] and len(bed["a"]) == 6
    last = ends(bed)
    assert np.all(bed["x"][last] < edge) and np.all(bed["x"][last] > edge - STEP - SEAM_BAND)
    fusion = np.flatnonzero(bed["node_tip"][bed["b"]] != bed["piece_tip"])
    assert bed["b"][fusion].tolist() == [5] and bed["a"][fusion].tolist() == [last[2]]
    assert not seam(bed["x"], bed["y"]).any()

    # the same strip as a barrier that is no seam: a tip turns and passes beside it
    passing = lone(fixed, tips, rules, barrier, can_dive=everywhere)
    assert np.all(ages(passing)[:5] >= 10) and not (passing["tip_end"] == ENDED).any()
    assert not seam(passing["x"], passing["y"]).any()

    # and one that cannot pass, in a pocket of the barrier, has left the plane where
    # the bed below stands and has ended where it does not
    def pocket(px: np.ndarray, py: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        open_ = (np.abs(np.asarray(py) - 0.8) < 0.004) & (np.abs(np.asarray(px) + 0.3) < 0.03)
        return np.where(open_, 0.0, 1.0), np.zeros(np.shape(px)), np.ones(np.shape(px))

    caught = fixed_nodes([-0.32], [0.8])
    one = tips_at([0], [0.0], place_names([-0.32], [0.8]))
    for below, how in ((everywhere, LEFT_THE_PLANE), (nowhere, ENDED), (None, ENDED)):
        bed = lone(caught, one, rules, pocket, can_dive=below)
        assert bed["tip_end"].tolist() == [how] and ages(bed).tolist() == [5]
        assert len(bed["dive_node"]) == (how == LEFT_THE_PLANE)


def test_a_fusion_is_held_against_what_is_barred_at_its_middle() -> None:
    """A tip does not fuse with a node behind a wall, unless that node is a port; then
    the second nearest node is tried, and no third."""
    wall = strip(0.0, 0.004, 0.0005)
    rules = rules_of(1, rounds=1)

    def one_tip(
        nodes_x: list[float], nodes_y: list[float], port: Any = None
    ) -> dict[str, Any]:
        """A tip that takes one step to (-0.008, 0.6), 4 um before the wall, and then
        fuses with what is near, in any direction."""
        x, y = [-0.018, *nodes_x], [0.6, *nodes_y]
        tips = tips_at([0], [0.0], place_names(x[:1], y[:1]))
        bed = lone(fixed_nodes(x, y, port=port), tips, rules, wall, box=WIDE)
        assert bed["x"][-1] == pytest.approx(-0.008, abs=2e-4) and ages(bed).tolist() == [1]
        return bed

    behind = one_tip([0.010], [0.6])
    assert behind["tip_end"].tolist() == [UNFUSED] and len(behind["a"]) == 1
    through = one_tip([0.010], [0.6], port=[False, True])
    assert through["tip_end"].tolist() == [FUSED] and through["b"].tolist() == [2, 1]
    # the nearest is behind the wall: the second nearest is taken, which is free
    second = one_tip([0.010, -0.009], [0.6, 0.621])
    assert second["tip_end"].tolist() == [FUSED] and second["b"].tolist() == [3, 2]
    # two behind the wall, each in a cell of its own, and a third that is free and in
    # reach: no third is tried
    third = one_tip([0.010, 0.0105, -0.009], [0.6, 0.592, 0.622])
    assert third["tip_end"].tolist() == [UNFUSED]
    assert one_tip([-0.009], [0.622])["b"].tolist() == [2, 1]
    tip_x, tip_y = third["x"][-1], third["y"][-1]
    apart = np.hypot(third["x"][1:4] - tip_x, third["y"][1:4] - tip_y)
    assert apart[0] < apart[1] < apart[2] < REACH


def test_the_second_nearest_node_may_be_a_port_behind_the_wall() -> None:
    """Two nodes behind a wall, and the nearest no port: the tip fuses with the second
    nearest where that one is a port, and stays unfused where it is not."""
    wall = strip(0.0, 0.004, 0.0005)
    x, y = [-0.018, 0.010, 0.0105], [0.6, 0.6, 0.592]
    tips = tips_at([0], [0.0], place_names(x[:1], y[:1]))
    rules = rules_of(1, rounds=1)
    for port, how, joined in ((True, FUSED, [3, 2]), (False, UNFUSED, [3])):
        fixed = fixed_nodes(x, y, port=[False, False, port])
        bed = lone(fixed, tips, rules, wall, box=WIDE)
        assert bed["tip_end"].tolist() == [how] and bed["b"].tolist() == joined


def test_a_tip_with_free_steps_fuses_through_what_is_barred() -> None:
    """While it runs inside what is barred on its free steps, a tip fuses with a node
    in front of it though the piece lies in what is barred; without them it is not
    there."""
    wide = strip(0.0, 0.03, 0.002)
    x, y = [-0.015, 0.012], [0.6, 0.6]

    def one_tip(free: int) -> dict[str, Any]:
        tips = tips_at([0], [0.0], place_names(x[:1], y[:1]), free=free)
        rules = rules_of(1, rounds=2)
        return lone(fixed_nodes(x, y), tips, rules, wide, box=WIDE)

    bed = one_tip(5)
    assert bed["tip_end"].tolist() == [FUSED] and bed["b"].tolist() == [2, 1]
    assert wide(bed["x"], bed["y"])[0].min() >= 1.0
    # with one free step it ends at its first node, in what is barred
    assert one_tip(1)["tip_end"].tolist() == [ENDED] and ages(one_tip(1)).tolist() == [1]
    # and without any it cannot step at all: every way round is barred
    assert one_tip(0)["tip_end"].tolist() == [ENDED] and len(one_tip(0)["x"]) == 2


######################################
# The end of life: leaving the plane #
######################################

APART = (0.3, 1.5, -1.6, -0.4)


def scattered() -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Twenty-five nodes 0.3 mm apart, two tips each: far enough apart for most tips to
    meet no vessel in their lives."""
    x, y = (grid.ravel() for grid in np.meshgrid(0.3 * np.arange(5), 0.3 * np.arange(5)))
    x, y = x + APART[0], y + APART[2]
    node = np.r_[np.arange(25), np.arange(25)]
    angle = 2.0 * np.pi * tissue.hash01(KEY, SEEDS, np.arange(25), 0, 5)
    names = place_names(x[node], y[node], np.repeat([0, 1], 25))
    return fixed_nodes(x, y), tips_at(node, np.r_[angle, angle + np.pi], names)


def test_a_tip_whose_life_is_over_leaves_the_plane_where_the_bed_below_stands() -> None:
    """Its life is a hash of its name; it ends at the age of its life, its end is among
    the ends that are handed to the bed below, with its heading, and no tip lives
    longer than its life."""
    fixed, tips = scattered()
    rules = rules_of(1)
    bed = lone(fixed, tips, rules, box=APART, can_dive=everywhere)
    age, life = ages(bed), lives(bed, rules)
    left = bed["tip_end"] == LEFT_THE_PLANE
    assert left.sum() > 40 and np.all(age <= life)
    assert life.min() >= 12 and life.max() <= 30 and len(np.unique(life)) > 10
    # at the end of its life, or after the last round if it was still alive then
    born_in = np.where(bed["tip_parent"] >= 0, bed["node_round"][bed["tip_born"]] + 1, 0)
    still_alive = born_in + age == rules["rounds"]
    assert np.all(((age == life) | still_alive)[left])
    assert (age == life)[left].sum() > 20 and (still_alive & (age < life))[left].sum() > 5
    np.testing.assert_array_equal(bed["dive_node"], ends(bed)[left])
    np.testing.assert_allclose(np.hypot(bed["dive_hx"], bed["dive_hy"]), 1.0, atol=1e-12)
    last = ends(bed)[left]
    before = bed["a"][np.searchsorted(bed["b"], last)]
    last_step = bed["x"][last] - bed["x"][before]
    np.testing.assert_allclose(last_step, STEP * bed["dive_hx"], atol=1e-12)
    # a tip that is given free and arm steps lives so many steps longer
    longer = {name: values.copy() for name, values in tips.items()}
    longer["free"][:], longer["arm"][:] = 2, 3
    aged = ages(lone(fixed, longer, rules, box=APART, can_dive=everywhere))
    assert np.all(aged[:50] <= life[:50] + 5) and (aged[:50] == life[:50] + 5).sum() > 5


def test_where_the_bed_below_does_not_stand_a_tip_goes_on() -> None:
    fixed, tips = scattered()
    rules = rules_of(1)
    bed = lone(fixed, tips, rules, box=APART, can_dive=nowhere)
    assert not (bed["tip_end"] == LEFT_THE_PLANE).any() and len(bed["dive_node"]) == 0
    assert (ages(bed) > lives(bed, rules)).sum() > 10
    assert len(bed["dive_hx"]) == len(bed["dive_hy"]) == 0

    # below a line the bed stands, above it not: every end that is handed on lies below
    def lower_half(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.asarray(y) < -1.0

    half = lone(fixed, tips, rules, box=APART, can_dive=lower_half)
    assert len(half["dive_node"]) > 10 and np.all(half["y"][half["dive_node"]] < -1.0)
    over = ages(half) > lives(half, rules)
    assert over.sum() > 5 and np.all(half["y"][half["tip_born"]][over] > -1.0 - 24 * STEP)


def test_the_tips_of_a_bed_without_the_rule_do_not_leave_the_plane() -> None:
    """The deep bed has no bed below: with its rules no tip leaves the plane, whatever
    is said to stand below; and without a word on what stands below none does either."""
    fixed, tips = scattered()
    assert rules_of(3)["dive"] == 0 and rules_of(1)["dive"] == rules_of(2)["dive"] == 1
    deep = lone(fixed, tips, rules_of(3), box=APART, can_dive=everywhere)
    assert not (deep["tip_end"] == LEFT_THE_PLANE).any() and len(deep["dive_node"]) == 0
    unasked = lone(fixed, tips, rules_of(1), box=APART)
    assert not (unasked["tip_end"] == LEFT_THE_PLANE).any()
    switched = lone(fixed, tips, rules_of(3, dive=1), box=APART, can_dive=everywhere)
    assert (switched["tip_end"] == LEFT_THE_PLANE).sum() > 40


##################
# The inner edge #
##################


def test_a_tip_that_arrives_at_the_inner_edge_ends_or_joins_the_bed_above() -> None:
    """Where the margin of the inner edge is `rim_split` deep a tip ends: it has joined
    the bed above where a vessel of that bed is in reach, and its end is handed on."""
    (cx, cy), radius, _ = HOLE
    barrier, rim = disc(*HOLE), disc(HOLE[0], radius, 0.045)
    rules = rules_of(3)

    def upper(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.asarray(y) > cy

    def stepped_on_from_the_margin(of: dict[str, Any]) -> int:
        """The nodes that a tip made `rim_split` deep in the margin of the inner edge or
        deeper, and from which it stepped on."""
        depth, _, _ = rim(of["x"], of["y"])
        stepped_from = np.zeros(len(of["x"]), bool)
        stepped_from[of["a"][of["node_tip"][of["b"]] == of["piece_tip"]]] = True
        so_deep = (of["node_tip"] >= 0) & (depth >= rules["rim_split"])
        return int((stepped_from & so_deep).sum())

    bed = grown(SMALL, rules, barrier, rim=rim, rise=upper)
    joined = bed["tip_end"] == JOINED_THE_BED_ABOVE
    last = ends(bed)
    deep, _, _ = rim(bed["x"][last], bed["y"][last])
    assert joined.sum() > 5 and np.all(deep[joined] >= rules["rim_split"])
    assert np.all(bed["y"][last][joined] > cy)
    np.testing.assert_array_equal(bed["rise_node"], last[joined])
    at_edge = (bed["tip_end"] == ENDED) & (deep >= rules["rim_split"]) & (deep < 1.0)
    assert at_edge.sum() > 5 and np.all(bed["y"][last][at_edge & (ages(bed) > 0)] <= cy)
    # no tip steps on from so deep in the margin: the nodes there are ends
    assert stepped_on_from_the_margin(bed) == 0

    # without a bed above every such tip ends, and without an inner edge they run along
    alone = grown(SMALL, rules, barrier, rim=rim)
    assert not (alone["tip_end"] == JOINED_THE_BED_ABOVE).any()
    assert len(alone["rise_node"]) == 0 and stepped_on_from_the_margin(alone) == 0
    assert stepped_on_from_the_margin(grown(SMALL, rules, barrier)) > 20


#########################
# Beds held as they are #
#########################

TISSUE = (-0.7, 0.3, 0.3, 1.1)
IN_THE_WAY = ((-0.25, 0.75), 0.10)
SEAM_OF_THE_TISSUE = (0.10, 0.02)


def tissue_barrier(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """What may not be entered in the tissue of the pinned beds: a disc with a margin of
    30 um, and a strip with a margin of 2 um."""
    hole, out_x, out_y = disc(IN_THE_WAY[0], IN_THE_WAY[1], 0.03)(x, y)
    band, band_x, band_y = strip(SEAM_OF_THE_TISSUE[0], SEAM_OF_THE_TISSUE[1], 0.002)(x, y)
    deeper = band > hole
    return (
        np.where(deeper, band, hole),
        np.where(deeper, band_x, out_x),
        np.where(deeper, band_y, out_y),
    )


def all_of_it(bed: int) -> dict[str, Any]:
    """What growth is given for one bed of a piece of tissue that has everything: a
    barrier with its margin, a seam, an inner edge with a bed above on one side of it, a
    bed below in a part of it, an axis of changing direction and coherence, a room for
    branches that changes, places on a ring with vessels between them, ports among
    them, and tips with free steps, arm steps and births across the axis; seeds and the
    places of a second wave with distances of their own."""
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], bed)
    stream = tissue.STREAMS[f"seeds_{bed}"]
    (cx, cy), radius = IN_THE_WAY

    def axis(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        x, y = np.asarray(x), np.asarray(y)
        angle = 0.6 * np.sin(4.0 * x) + 0.4 * np.cos(3.0 * y)
        coherence = np.clip(0.5 + 0.4 * np.sin(5.0 * x + 2.0 * y), 0, 1)
        return np.cos(angle), np.sin(angle), coherence

    def seam_of_the_tissue(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.abs(np.asarray(x) - SEAM_OF_THE_TISSUE[0]) < SEAM_OF_THE_TISSUE[1]

    found = beds.seeds(key, stream, TISSUE, PITCH, uniform(150.0), HARD)
    keep = tissue_barrier(found["x"], found["y"])[0] < 0.3
    seed_x, seed_y, i, j = (found[name][keep] for name in ("x", "y", "i", "j"))
    seeds = len(seed_x)
    turn = 2.0 * np.pi * np.arange(12) / 12
    from_centre = radius + np.where(np.arange(12) % 3 == 0, -0.012, 0.014)
    place_x, place_y = cx + from_centre * np.cos(turn), cy + from_centre * np.sin(turn)
    fixed = fixed_nodes(
        np.r_[place_x, seed_x],
        np.r_[place_y, seed_y],
        port=np.r_[np.arange(12) % 2 == 0, np.zeros(seeds, bool)],
        a=np.arange(12),
        b=(np.arange(12) + 1) % 12,
    )
    heading = 2.0 * np.pi * tissue.hash01(key, stream, i, j, 5)
    of_seed = 12 + np.r_[np.arange(seeds), np.arange(seeds)]
    arm = np.r_[np.zeros(seeds, np.int64), np.ones(seeds, np.int64)]
    cell_i, cell_j = tissue.cell_names(place_x, place_y)
    both = np.r_[np.arange(12), np.arange(12)]
    number = np.r_[np.zeros(12, np.int64), np.ones(12, np.int64)]
    names = np.r_[
        tissue.hash_u64(key, stream, np.r_[i, i], np.r_[j, j], 10 + arm),
        tissue.hash_u64(key, tissue.STREAMS["place"], cell_i[both], cell_j[both], number),
    ]
    tips = tips_at(
        np.r_[of_seed, both],
        np.r_[heading, heading + np.pi, turn + 0.4, turn - 0.5],
        names,
        free=np.r_[np.zeros(2 * seeds, np.int64), np.arange(12) % 5, np.zeros(12, np.int64)],
        arm=np.r_[np.zeros(2 * seeds + 12, np.int64), np.arange(12) % 6],
        across=np.r_[np.zeros(2 * seeds, bool), np.arange(24) % 3 == 1],
    )
    places = beds.lattice_places(key, SECOND, TISSUE, PITCH)
    free = tissue_barrier(places["x"], places["y"])[0] <= 0.0
    x, y, i, j, rank = (places[name][free] for name in ("x", "y", "i", "j", "rank"))
    second_heading = 2.0 * np.pi * tissue.hash01(key, SECOND, i, j, 5)
    second = dict(x=x, y=y, rank=rank, hx=np.cos(second_heading), hy=np.sin(second_heading))
    second["name"] = tissue.hash_u64(key, SECOND, i, j, 9)
    second["far"] = 0.03 + 0.05 * tissue.hash01(key, SECOND, i, j, 6)
    return dict(
        key=key,
        box=TISSUE,
        fixed=fixed,
        tips=tips,
        axis=axis,
        barrier=tissue_barrier,
        rules=rules_of(bed),
        side_room=lambda x, y: 0.035 + 0.02 * np.sin(6.0 * np.asarray(x)) * np.cos(5.0 * y),
        second=second,
        can_dive=lambda x, y: np.asarray(x) + np.asarray(y) < 0.9,
        rim=disc(IN_THE_WAY[0], radius, 0.06),
        rise=lambda x, y: np.asarray(y) > cy,
        stop=seam_of_the_tissue,
    )


def facts(bed: dict[str, Any]) -> dict[str, Any]:
    """What a bed is in whole numbers, and where its nodes lie in sum: the counts of its
    nodes, pieces and tips, how the tips ended, the nodes that each round made, the
    names of the tips folded into one number, the pieces folded into another."""
    made = bed["node_tip"] >= 0
    return dict(
        nodes=len(bed["x"]),
        pieces=len(bed["a"]),
        tips=len(bed["tip_name"]),
        ends=np.bincount(bed["tip_end"], minlength=6).tolist(),
        far_places=bed["far_places"],
        rounds=np.bincount(bed["node_round"][made], minlength=24).tolist(),
        left_the_plane=len(bed["dive_node"]),
        joined_the_bed_above=len(bed["rise_node"]),
        arm_steps=int(bed["piece_arm"].sum()),
        names=int(np.bitwise_xor.reduce(bed["tip_name"])),
        joins=int((bed["a"] * 1_000_003 + bed["b"]).sum()),
        x=float(bed["x"].sum()),
        y=float(bed["y"].sum()),
    )


THE_BEDS_OF_THE_TISSUE: dict[int, dict[str, Any]] = {
    1: dict(
        nodes=2740,
        pieces=2819,
        tips=334,
        ends=[0, 212, 53, 18, 36, 15],
        far_places=13,
        rounds=[259, 223, 207, 184, 168, 158, 148, 131, 119, 111, 104, 100]
        + [90, 99, 90, 71, 57, 50, 45, 40, 37, 37, 35, 32],
        left_the_plane=36,
        joined_the_bed_above=15,
        arm_steps=8,
        names=14953885339899379478,
        joins=3652259855134,
        x=-494.5860996536839,
        y=1974.7185718713743,
    ),
    2: dict(
        nodes=2474,
        pieces=2606,
        tips=360,
        ends=[0, 274, 43, 10, 21, 12],
        far_places=9,
        rounds=[285, 258, 220, 191, 181, 169, 152, 124, 99, 87, 74, 58]
        + [52, 67, 59, 46, 38, 33, 27, 23, 23, 19, 18, 17],
        left_the_plane=21,
        joined_the_bed_above=12,
        arm_steps=8,
        names=12514110962464333777,
        joins=3047325428432,
        x=-443.0774747062077,
        y=1777.0596262641218,
    ),
    3: dict(
        nodes=2660,
        pieces=2778,
        tips=360,
        ends=[0, 261, 51, 28, 0, 20],
        far_places=12,
        rounds=[281, 252, 215, 190, 170, 159, 135, 123, 102, 90, 84, 78]
        + [73, 90, 81, 66, 56, 53, 45, 37, 32, 32, 31, 30],
        left_the_plane=0,
        joined_the_bed_above=20,
        arm_steps=8,
        names=17522228004707832794,
        joins=3500973231770,
        x=-602.4425941608424,
        y=1942.9360398194688,
    ),
}


# The bed of the box of 3.2 mm that the tests above read (``two_boxes``): seeds and a
# second wave on tissue without places, barrier or axis, by the rules of the
# superficial bed.
THE_BED_OF_THE_FIELD: dict[str, Any] = dict(
    nodes=29254,
    pieces=31670,
    tips=4574,
    ends=[0, 4487, 0, 87, 0, 0],
    far_places=77,
    rounds=[3988, 3826, 3335, 2775, 2363, 1955, 1609, 1307, 1067, 872, 683, 539]
    + [412, 461, 409, 354, 277, 215, 166, 138, 120, 111, 102, 99],
    left_the_plane=0,
    joined_the_bed_above=0,
    arm_steps=0,
    names=14956356425609025290,
    joins=437604413243569,
    x=8894.076661415145,
    y=58840.60605902972,
)


def held_as_it_is(bed: dict[str, Any], held: dict[str, Any], places_to: float) -> None:
    """Holds a bed to the numbers that were measured on it: the whole numbers exactly,
    the places in sum to ``places_to`` mm, because a cosine can differ in its last
    digit between machines."""
    found = facts(bed)
    assert set(found) == set(held)
    for name in found:
        if name in ("x", "y"):
            assert found[name] == pytest.approx(held[name], rel=0, abs=places_to), name
        else:
            assert found[name] == held[name], name


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_a_bed_with_all_that_a_bed_has_is_the_bed_it_was(bed: int) -> None:
    """Held as it is, for the rules of each of the three beds: a change of a rule of
    growth that is not meant to change the beds must leave these numbers, and one that
    is meant to measures them again."""
    grown_bed = beds.grow(**all_of_it(bed))
    held_as_it_is(grown_bed, THE_BEDS_OF_THE_TISSUE[bed], places_to=1e-9)
    # and it is a bed in which every rule had its say
    found = facts(grown_bed)
    ends_ = np.array(found["ends"])
    assert ends_[ALIVE] == 0 and np.all(ends_[[FUSED, ENDED, UNFUSED]] > 0)
    assert found["far_places"] > 5 and found["arm_steps"] > 5
    assert (found["left_the_plane"] > 0) == (bed < 3) and found["joined_the_bed_above"] > 0


def test_the_bed_of_a_field_is_the_bed_it_was(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """Thirty thousand nodes, held like the three beds above."""
    held_as_it_is(two_boxes[0], THE_BED_OF_THE_FIELD, places_to=1e-8)


#############################################
# What growth is given, and what it refuses #
#############################################


def test_growth_refuses_tables_that_are_not_what_it_reads() -> None:
    fixed = fixed_nodes([0.0, 0.1], [0.5, 0.5])
    tips = tips_at([0], [0.0], place_names([0.0], [0.5]))
    rules = rules_of(1)

    def grow(
        fixed_: dict[str, Any], tips_: dict[str, Any], second: Any = None
    ) -> dict[str, Any]:
        return beds.grow(
            KEY, SMALL, fixed_, tips_, no_axis, nothing_barred, rules, uniform(0.02), second
        )

    with pytest.raises(ValueError, match=r"fixed.*\['a', 'b', 'port', 'x', 'y'\]"):
        grow({name: fixed[name] for name in ("x", "y", "port")}, tips)
    with pytest.raises(ValueError, match=r"fixed.*got \['a', 'b', 'capture', 'port', 'x'"):
        grow(dict(fixed, capture=np.ones(2, bool)), tips)
    with pytest.raises(ValueError, match="one entry under every name"):
        grow(dict(fixed, port=np.zeros(3, bool)), tips)
    with pytest.raises(ValueError, match=r"The tips of a bed \(tips\) are given"):
        grow(fixed, {name: tips[name] for name in tips if name != "arm"})
    with pytest.raises(ValueError, match=r"The tips of a bed \(tips\) are given"):
        grow(fixed, dict(tips, key=tips["name"]))
    with pytest.raises(TypeError, match="'name' holds names that a hash made"):
        grow(fixed, dict(tips, name=np.array([5])))
    with pytest.raises(ValueError, match="'free' holds whole numbers"):
        grow(fixed, dict(tips, free=np.array([1.5])))
    for node in (2, -1):
        with pytest.raises(ValueError, match="The node of a tip is one of the 2 nodes"):
            grow(fixed, dict(tips, node=np.array([node])))
    with pytest.raises(ValueError, match="The node of a vessel that stands before growth"):
        grow(dict(fixed, a=np.array([0]), b=np.array([2])), tips)
    second = second_wave(SMALL)
    with pytest.raises(ValueError, match=r"places of the second wave \(second\) are given"):
        grow(fixed, tips, {name: second[name] for name in second if name != "far"})
    with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
        lone(fixed, tips, rules, box=(0.6, -1.0, 0.2, 1.4))
    with pytest.raises(TypeError, match="The key of a hash"):
        beds.grow(SEED, SMALL, fixed, tips, no_axis, nothing_barred, rules, uniform(0.02))


def test_a_bed_without_a_tip_is_what_stood_before() -> None:
    """The fixed nodes and the vessels between them, in their order; and a bed of
    nothing is nothing."""
    fixed = fixed_nodes([0.0, 0.01, 0.02], [0.5, 0.5, 0.51], a=[0, 1], b=[1, 2])
    bed = lone(fixed, no_tips(), rules_of(1))
    assert bed["x"].tolist() == [0.0, 0.01, 0.02] and bed["node_tip"].tolist() == [-1, -1, -1]
    assert bed["a"].tolist() == [0, 1] and bed["b"].tolist() == [1, 2]
    assert bed["piece_tip"].tolist() == [-1, -1] and not bed["piece_arm"].any()
    assert len(bed["tip_name"]) == 0 and bed["far_places"] == 0
    assert bed["node_step"] is not bed["node_round"]
    empty = lone(fixed_nodes([], []), no_tips(), rules_of(2), can_dive=everywhere)
    assert all(len(empty[name]) == 0 for name in empty if name != "far_places")
    assert empty["tip_name"].dtype == np.uint64 and empty["piece_arm"].dtype == bool
    # a tip that never acts is still alive when growth is over
    idle = lone(fixed, tips_at([0], [0.0], place_names([0.0], [0.5])), rules_of(1, rounds=0))
    assert idle["tip_end"].tolist() == [ALIVE] and len(idle["x"]) == 3


def test_the_steps_of_an_arm_are_marked_and_a_fixed_vessel_keeps_its_place() -> None:
    """The first steps of a tip that are a vessel of its pathway are marked piece by
    piece, also a fusion that it makes within them; the vessels that stood before
    growth come first among the pieces."""
    fixed = fixed_nodes([0.0, 0.05, 0.4], [0.5, 0.5, 0.9], a=[0], b=[1])
    tips = tips_at([0, 2], [np.pi, 0.0], place_names([0.0, 0.4], [0.5, 0.9]), arm=[3, 0])
    bed = lone(fixed, tips, rules_of(1))
    assert bed["a"][0] == 0 and bed["b"][0] == 1 and bed["piece_tip"][0] == -1
    of_first = np.flatnonzero(bed["piece_tip"] == 0)
    steps = bed["node_step"][bed["b"][of_first]]
    assert len(of_first) > 3
    np.testing.assert_array_equal(bed["piece_arm"][of_first], steps <= 3)
    assert not bed["piece_arm"][bed["piece_tip"] != 0].any()


def test_growth_computes_the_same_however_numpy_reports_errors() -> None:
    """A simulation has numpy raise on every floating-point event; a bed with a barrier,
    a seam, an inner edge and a second wave is then the bed it is otherwise, and so are
    the seeds and what the functions of the graph make of it."""

    def right_of_its_centre(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The right half of the disc is a seam."""
        return np.asarray(x) > HOLE[0][0]

    def everything() -> list[np.ndarray]:
        barrier, rim = disc(*HOLE), disc(HOLE[0], HOLE[1], 0.045)
        box = larger(SMALL, -0.2)
        more = dict(rim=rim, rise=nowhere, stop=right_of_its_centre, can_dive=everywhere)
        bed = grown(box, rules_of(2), barrier, **more)
        x, y, a, b, _, _ = beds.resolve_crossings(bed["x"], bed["y"], bed["a"], bed["b"])
        held, fixed = np.zeros(len(x), bool), np.zeros(len(a), bool)
        stay = beds.regress(x, y, a, b, held, fixed, np.linspace(0, 1, len(a)))
        x, y, a, b, _, _ = beds.split_junctions(x, y, a[stay], b[stay])
        strand, _, _, _, _ = beds.chains(len(x), a, b)
        _, _, area = beds.faces(x, y, a, b)
        found = beds.seeds(KEY, SEEDS, box, PITCH, falling, HARD)
        of_growth = [bed[name] for name in ("x", "y", "a", "tip_end")]
        return [*of_growth, x, y, a, b, strand, area, found["x"]]

    with np.errstate(all="warn"):
        usual = everything()
    with np.errstate(all="raise"):
        raising = everything()
    assert len(usual[0]) > 2000
    for one, other in zip(usual, raising):
        assert one.tobytes() == other.tobytes()


###############################
# Equal pieces, and crossings #
###############################


def test_of_two_pieces_between_the_same_nodes_the_first_stays() -> None:
    """Whichever way they run; a piece from a node to itself goes; what stays keeps its
    order, and whatever is given with the pieces is cut alike."""
    a = np.array([0, 1, 1, 2, 3, 3, 0, 4])
    b = np.array([1, 0, 2, 2, 4, 4, 1, 3])
    mark = np.arange(8) * 10
    kept_a, kept_b, kept_mark = beds._first_pieces(a, b, mark)
    assert kept_a.tolist() == [0, 1, 3] and kept_b.tolist() == [1, 2, 4]
    assert kept_mark.tolist() == [0, 20, 40]
    none = np.zeros(0, np.int64)
    assert [len(part) for part in beds._first_pieces(none, none, none)] == [0, 0, 0]


def test_the_first_pieces_keep_the_order_in_which_they_were_made() -> None:
    a, b = np.array([5, 2, 0, 3, 2]), np.array([6, 3, 1, 2, 3])
    kept_a, kept_b = beds._first_pieces(a, b)
    assert kept_a.tolist() == [5, 2, 0] and kept_b.tolist() == [6, 3, 1]


def test_two_pieces_that_cross_get_one_node_and_are_four_pieces() -> None:
    x = np.array([0.0, 0.012, 0.004, 0.006])
    y = np.array([0.0, 0.006, -0.003, 0.009])
    a, b = np.array([0, 2]), np.array([1, 3])
    new_x, new_y, new_a, new_b, part_of, made = beds.resolve_crossings(x, y, a, b)
    # where the two lines meet: A + s (B - A) = C + t (D - C)
    s, _ = np.linalg.solve(
        [[x[1] - x[0], x[2] - x[3]], [y[1] - y[0], y[2] - y[3]]], [x[2] - x[0], y[2] - y[0]]
    )
    assert made == 1 and len(new_x) == 5
    np.testing.assert_array_equal(new_x[:4], x)
    assert new_x[4] == pytest.approx(x[0] + s * (x[1] - x[0]), abs=1e-12)
    assert new_y[4] == pytest.approx(y[0] + s * (y[1] - y[0]), abs=1e-12)
    # a piece that is cut keeps its first node and its place; its other part stands
    # behind all pieces, that of the first piece before that of the second
    assert new_a.tolist() == [0, 2, 4, 4] and new_b.tolist() == [4, 4, 1, 3]
    assert part_of.tolist() == [0, 1, 0, 1]
    assert len(crossings(new_x, new_y, new_a, new_b)) == 0
    # the graph that was given is as it was
    assert a.tolist() == [0, 2] and b.tolist() == [1, 3] and len(x) == 4


def test_pieces_that_touch_or_miss_are_left_as_they_are() -> None:
    """Two pieces that share a node, two that meet at an end of one, two that are
    parallel and two whose middles are farther apart than is looked for."""
    for x, y in (
        ([0.0, 0.01, 0.01, 0.02], [0.0, 0.0, 0.0, 0.005]),
        ([0.0, 0.01, 0.005, 0.005], [0.0, 0.0, 0.0, 0.01]),
        ([0.0, 0.01, 0.0, 0.01], [0.0, 0.0, 0.002, 0.002]),
        ([0.0, 0.1, 0.09, 0.09], [0.0, 0.0, -0.001, 0.001]),
    ):
        same_node = x[1] == x[2] and y[1] == y[2]
        a, b = np.array([0, 1 if same_node else 2]), np.array([1, 3])
        result = beds.resolve_crossings(np.array(x), np.array(y), a, b)
        assert result[5] == 0 and result[2].tolist() == a.tolist() and len(result[0]) == 4
    # the last pair crosses, and is found when pieces so far apart are looked at
    far = beds.resolve_crossings(np.array(x), np.array(y), a, b, longest=0.05)
    assert far[5] == 1


def test_a_crossing_at_the_end_of_a_piece_gets_no_node() -> None:
    """Whichever of the two pieces was made first: a piece that ends on another has not
    crossed it."""
    x = np.array([0.005, 0.005, 0.0, 0.01])
    y = np.array([0.0, 0.01, 0.0, 0.0])
    for a, b in (([0, 2], [1, 3]), ([2, 0], [3, 1])):
        result = beds.resolve_crossings(x, y, np.array(a), np.array(b))
        assert result[5] == 0 and len(result[0]) == 4


def test_the_node_of_a_crossing_is_computed_on_the_piece_that_was_made_first() -> None:
    """To the last bit: the place on the first piece at the share of it where the
    second crosses. Computed on the other piece, the place of this crossing differs in
    a last digit, and that is the node when the other piece was made first."""
    x = np.array([0.1026, 0.1100, 0.1102, 0.1038])
    y = np.array([0.2034, 0.2052, 0.2065, 0.2011])
    places = []
    for first, second in ((0, 2), (2, 0)):
        a, b = np.array([first, second]), np.array([first + 1, second + 1])
        x1, y1, x2, y2 = x[first], y[first], x[first + 1], y[first + 1]
        x3, y3, x4, y4 = x[second], y[second], x[second + 1], y[second + 1]
        across = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
        share = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / across
        new_x, new_y, _, _, _, made = beds.resolve_crossings(x, y, a, b)
        assert made == 1 and 0.2 < share < 0.8
        assert new_x[4] == x1 + share * (x2 - x1) and new_y[4] == y1 + share * (y2 - y1)
        places.append((float(new_x[4]), float(new_y[4])))
    assert places[0] != places[1] and places[0] == pytest.approx(places[1], abs=1e-15)


def test_ten_chains_across_ten_chains_get_their_hundred_nodes() -> None:
    """Chains of pieces of 10 um, 25 um apart: every piece is crossed once at most, so
    one pass gives every crossing its node, and no two pieces of the result cross."""
    along = 0.010 * np.arange(26)
    lines = 0.0125 + 0.025 * np.arange(10)
    x = np.r_[np.tile(along, 10), np.repeat(lines, 26)]
    y = np.r_[np.repeat(lines, 26), np.tile(along, 10)]
    first = np.concatenate([26 * chain + np.arange(25) for chain in range(20)])
    a, b = first, first + 1
    assert len(crossings(x, y, a, b)) == 100
    new_x, new_y, new_a, new_b, part_of, made = beds.resolve_crossings(x, y, a, b, passes=1)
    assert made == 100 and len(new_x) == len(x) + 100 and len(new_a) == len(a) + 200
    assert len(crossings(new_x, new_y, new_a, new_b)) == 0
    expected = {(float(u), float(v)) for u in lines for v in lines}
    found = {
        (round(float(u), 12), round(float(v), 12))
        for u, v in zip(new_x[len(x) :], new_y[len(x) :])
    }
    assert found == {(round(u, 12), round(v, 12)) for u, v in expected}
    np.testing.assert_array_equal(new_a[: len(a)], a)
    assert sorted(part_of[len(a) :].tolist()) == sorted(np.unique(part_of[len(a) :]).tolist())
    # the same crossings, the same nodes: a second pass finds nothing to do
    again = beds.resolve_crossings(new_x, new_y, new_a, new_b)
    assert again[5] == 0 and len(again[0]) == len(new_x)


def crossed(at: list[float], length: float) -> tuple[np.ndarray, ...]:
    """A piece of ``length`` along x from the origin (piece 0), and one short piece
    across it at each x of ``at``, in that order."""
    x = np.r_[0.0, length, np.repeat(at, 2)]
    y = np.r_[0.0, 0.0, np.tile([-0.002, 0.002], len(at))]
    a = np.r_[0, 2 + 2 * np.arange(len(at))]
    return x, y, a, a + 1


def test_a_piece_is_cut_once_in_a_pass_and_only_its_first_partner_is_tried() -> None:
    """A piece that three others cross has its three nodes after two passes when the
    one made first crosses between the other two, and after three otherwise; one that
    four others cross can keep a crossing without a node."""
    middle_first = crossed([0.008, 0.004, 0.012], 0.016)
    in_a_row = crossed([0.004, 0.008, 0.012], 0.016)

    def nodes_made(graph: tuple[np.ndarray, ...]) -> list[int]:
        return [beds.resolve_crossings(*graph, passes=passes)[5] for passes in (1, 2, 3)]

    assert nodes_made(middle_first) == [1, 3, 3] and nodes_made(in_a_row) == [1, 2, 3]
    for graph in (middle_first, in_a_row):
        x, y, a, b, part_of, made = beds.resolve_crossings(*graph)
        assert made == 3 and len(crossings(x, y, a, b)) == 0
        assert sorted(x[-3:].tolist()) == pytest.approx([0.004, 0.008, 0.012], abs=1e-15)
        assert a[:4].tolist() == graph[2].tolist() and (part_of == 0).sum() == 4
    four = crossed([0.004, 0.008, 0.012, 0.016], 0.020)
    x, y, a, b, part_of, made = beds.resolve_crossings(*four)
    assert made == 3
    left = crossings(x, y, a, b)
    assert len(left) == 1 and part_of[left[0]].tolist() == [4, 0]
    assert beds.resolve_crossings(*four, passes=4)[5] == 4


def test_crossings_get_their_nodes_in_the_order_of_the_first_pieces() -> None:
    """Two crossings in one pass: the node of the pair whose first piece was made first
    comes first, and behind all pieces stand the other parts of the two first pieces,
    then those of the two second pieces."""
    #   piece 0 crosses piece 3, piece 1 crosses piece 2
    x = np.array([0.0, 0.01, 0.0, 0.01, 0.005, 0.005, 0.005, 0.005])
    y = np.array([0.0, 0.0, 0.05, 0.05, 0.045, 0.055, -0.005, 0.005])
    a, b = np.array([0, 2, 4, 6]), np.array([1, 3, 5, 7])
    new_x, new_y, new_a, new_b, part_of, made = beds.resolve_crossings(x, y, a, b)
    assert made == 2 and new_y[8:].tolist() == pytest.approx([0.0, 0.05], abs=1e-15)
    assert new_a.tolist() == [0, 2, 4, 6, 8, 9, 8, 9]
    assert new_b.tolist() == [8, 9, 9, 8, 1, 3, 7, 5]
    assert part_of.tolist() == [0, 1, 2, 3, 0, 1, 3, 2]


def test_only_the_first_partner_of_a_piece_is_tried_in_a_pass() -> None:
    """Pieces 0 and 1 cross piece 2, and piece 1 crosses piece 3 as well. Piece 2 is
    cut with piece 0; piece 1, whose first partner it was, waits for the next pass
    though its second partner is uncut."""
    x = np.array([0.004, 0.004, 0.008, 0.008, 0.0, 0.012, 0.006, 0.010])
    y = np.array([-0.002, 0.002, -0.002, 0.006, 0.0, 0.0, 0.004, 0.004])
    a, b = np.array([0, 2, 4, 6]), np.array([1, 3, 5, 7])
    assert crossings(x, y, a, b).tolist() == [[0, 2], [1, 2], [1, 3]]
    assert [beds.resolve_crossings(x, y, a, b, passes=n)[5] for n in (1, 2, 3)] == [1, 2, 3]
    once = beds.resolve_crossings(x, y, a, b, passes=1)
    assert once[0][8] == pytest.approx(0.004) and once[1][8] == pytest.approx(0.0)


#####################
# Junctions of four #
#####################


def star(angles_deg: list[float], lengths: list[float]) -> tuple[np.ndarray, ...]:
    """Pieces from one node at the origin (node 0) to a node at each angle and length."""
    turn = np.deg2rad(angles_deg)
    x = np.r_[0.0, np.array(lengths) * np.cos(turn)]
    y = np.r_[0.0, np.array(lengths) * np.sin(turn)]
    return x, y, np.zeros(len(turn), np.int64), 1 + np.arange(len(turn))


FIVE = ([0.0, 50.0, 130.0, 200.0, 290.0], [0.010, 0.012, 0.009, 0.014, 0.011])


def test_a_star_of_five_pieces_becomes_junctions_of_three() -> None:
    """Of the two pieces at the smallest angle the shorter moves to the middle of the
    other, which is cut there; a node loses one piece in a pass."""
    x, y, a, b = star(*FIVE)
    new_x, new_y, new_a, new_b, part_of, split = beds.split_junctions(x, y, a, b)
    assert split == 2 and len(new_x) == 8 and len(new_a) == 7
    assert np.bincount(np.r_[new_a, new_b]).tolist() == [3, 1, 1, 1, 1, 1, 3, 3]
    # first the pieces at 0 and at 50 degrees: the one of 10 um joins the one of 12 um
    # at its middle; then those at 130 and at 200 degrees, the one of 9 um moves
    np.testing.assert_allclose([new_x[6], new_y[6]], [0.5 * x[2], 0.5 * y[2]], atol=1e-18)
    np.testing.assert_allclose([new_x[7], new_y[7]], [0.5 * x[4], 0.5 * y[4]], atol=1e-18)
    assert new_a.tolist() == [6, 0, 7, 0, 0, 6, 7]
    assert new_b.tolist() == [1, 6, 3, 7, 5, 2, 4]
    assert part_of.tolist() == [0, 1, 2, 3, 4, 1, 3]
    # one pass splits it once, and the graph that was given is as it was
    once = beds.split_junctions(x, y, a, b, passes=1)
    assert once[5] == 1 and np.bincount(np.r_[once[2], once[3]]).max() == 4
    assert a.tolist() == [0, 0, 0, 0, 0] and len(x) == 6


def test_a_star_is_split_by_the_angles_of_its_pieces_and_not_by_their_order() -> None:
    """The two pieces that leave side by side at the smallest angle are found by angle,
    whatever the order in which the pieces stand."""
    angles, lengths = [200.0, 0.0, 130.0, 50.0], [0.014, 0.010, 0.009, 0.012]
    x, y, a, b = star(angles, lengths)
    new_x, new_y, new_a, new_b, part_of, split = beds.split_junctions(x, y, a, b)
    assert split == 1
    # the pieces at 0 and at 50 degrees: the shorter, at 0, joins the other at its middle
    np.testing.assert_allclose([new_x[5], new_y[5]], [0.5 * x[4], 0.5 * y[4]], atol=1e-18)
    assert new_a.tolist() == [0, 5, 0, 0, 5] and new_b.tolist() == [1, 2, 3, 5, 4]
    assert part_of.tolist() == [0, 1, 2, 3, 3]


def test_an_exempt_node_keeps_its_pieces_and_a_junction_of_three_is_left_alone() -> None:
    x, y, a, b = star(*FIVE)
    exempt = np.array([True, False, False])
    kept = beds.split_junctions(x, y, a, b, exempt)
    assert kept[5] == 0 and kept[2].tolist() == a.tolist() and len(kept[0]) == 6
    three = star(FIVE[0][:3], FIVE[1][:3])
    assert beds.split_junctions(*three)[5] == 0
    with pytest.raises(ValueError, match="exempt"):
        beds.split_junctions(x, y, a, b, np.zeros(7, bool))


def test_a_node_of_more_than_six_pieces_keeps_four_after_three_passes() -> None:
    angles = [0.0, 40.0, 95.0, 140.0, 200.0, 250.0, 310.0]
    x, y, a, b = star(angles, [0.010 + 0.001 * k for k in range(7)])
    result = beds.split_junctions(x, y, a, b)
    assert result[5] == 3 and np.bincount(np.r_[result[2], result[3]])[0] == 4
    assert beds.split_junctions(x, y, a, b, passes=4)[5] == 4


def test_junctions_are_split_in_the_order_of_their_places() -> None:
    """Two junctions of four that share a piece, each with that piece among its two
    closest: which is split first decides what becomes of the other. The result is the
    same set of places and pieces when the nodes are numbered otherwise."""
    x = np.array([0.0, 0.020, 0.008, -0.009, -0.004, 0.027, 0.031, 0.012])
    y = np.array([0.0, 0.0, 0.006, 0.007, -0.010, 0.008, -0.006, -0.009])
    a = np.array([0, 0, 0, 0, 1, 1, 1])
    b = np.array([1, 2, 3, 4, 5, 6, 7])
    result = beds.split_junctions(x, y, a, b)
    assert result[5] == 2 and np.bincount(np.r_[result[2], result[3]]).max() == 3
    first = as_places(*result[:4])
    for order in (
        [1, 0, 2, 3, 4, 5, 6, 7],
        [7, 6, 5, 4, 3, 2, 1, 0],
        [3, 5, 0, 7, 1, 6, 2, 4],
    ):
        number = np.argsort(order)
        other = beds.split_junctions(x[order], y[order], number[a], number[b])
        assert other[5] == 2 and as_places(*other[:4]) == first
    # the junction with the smaller x was split first: the piece between the two was
    # moved along its neighbour, away from that junction
    assert (0.0, 0.0) not in {
        place for piece in first[1] if (0.020, 0.0) in piece for place in piece
    }


def test_a_junction_waits_when_one_of_its_pieces_was_cut_in_the_pass() -> None:
    """Two junctions of four with a piece between them, which is cut when the first is
    split: the second is split in the next pass, with the pieces that it has then."""
    turn = np.deg2rad([20.0, 150.0, 250.0, 60.0, 160.0, 290.0])
    reach = np.array([0.008, 0.010, 0.009, 0.009, 0.007, 0.010])
    from_x, from_y = np.r_[np.zeros(3), np.full(3, 0.020)], np.zeros(6)
    x = np.r_[0.0, 0.020, from_x + reach * np.cos(turn)]
    y = np.r_[0.0, 0.0, from_y + reach * np.sin(turn)]
    a = np.array([0, 0, 0, 0, 1, 1, 1])
    b = np.array([1, 2, 3, 4, 5, 6, 7])
    assert beds.split_junctions(x, y, a, b, passes=1)[5] == 1
    new_x, new_y, new_a, new_b, part_of, split = beds.split_junctions(x, y, a, b)
    assert split == 2 and np.bincount(np.r_[new_a, new_b]).max() == 3
    # the first: the piece at 20 degrees joins the piece between the two at its middle;
    # the second: the piece at 160 degrees joins what is left of that piece at its middle
    np.testing.assert_allclose(
        [new_x[8:], new_y[8:]], [[0.010, 0.015], [0.0, 0.0]], atol=1e-18
    )
    assert new_a.tolist() == [0, 8, 0, 0, 1, 9, 1, 9, 9]
    assert new_b.tolist() == [8, 2, 3, 4, 5, 6, 7, 1, 8]
    assert part_of.tolist() == [0, 1, 2, 3, 4, 5, 6, 0, 0]


#####################
# Strands and faces #
#####################


def ladder() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Two rails of four nodes, 10 um apart, with a rung at every node: the nodes 0 to 3
    below, 4 to 7 above; the pieces of the lower rail, of the upper rail, the rungs."""
    x = np.tile(0.010 * np.arange(4), 2)
    y = np.repeat([0.0, 0.010], 4)
    a = np.array([0, 1, 2, 4, 5, 6, 0, 1, 2, 3])
    b = np.array([1, 2, 3, 5, 6, 7, 4, 5, 6, 7])
    return x, y, a, b


def test_the_strands_of_a_ladder() -> None:
    """The corners are no junctions: a strand runs round each end of the ladder."""
    _, _, a, b = ladder()
    strand, count, pieces_at, end_a, end_b = beds.chains(8, a, b)
    assert count == 6 and pieces_at.tolist() == [2, 3, 3, 2, 2, 3, 3, 2]
    assert strand[0] == strand[6] == strand[3] and strand[2] == strand[9] == strand[5]
    assert len({strand[0], strand[2], strand[1], strand[4], strand[7], strand[8]}) == 6
    assert strand.dtype == np.int64 and end_a.dtype == np.int64
    ends_of = {int(s): {int(end_a[s]), int(end_b[s])} for s in range(count)}
    assert ends_of[strand[0]] == {1, 5} and ends_of[strand[2]] == {2, 6}
    assert ends_of[strand[1]] == {1, 2} and ends_of[strand[7]] == {1, 5}
    assert np.all(end_a >= 0) and np.all(end_b >= 0)


def test_a_ring_without_a_junction_is_one_strand_and_held_nodes_cut_strands() -> None:
    a, b = np.arange(6), (np.arange(6) + 1) % 6
    strand, count, pieces_at, end_a, end_b = beds.chains(6, a, b)
    assert count == 1 and set(strand.tolist()) == {0} and pieces_at.tolist() == [2] * 6
    assert end_a.tolist() == [-1] and end_b.tolist() == [-1]
    # one held node: the ring hangs on it, the same node at both ends
    hold = np.zeros(6, bool)
    hold[2] = True
    strand, count, _, end_a, end_b = beds.chains(6, a, b, hold)
    assert count == 1 and end_a.tolist() == [2] and end_b.tolist() == [2]
    # two held nodes: two strands between them
    hold[5] = True
    strand, count, _, end_a, end_b = beds.chains(6, a, b, hold)
    assert count == 2 and strand[2] == strand[3] == strand[4]
    assert strand[5] == strand[0] == strand[1] != strand[2]
    assert {end_a[0], end_b[0]} == {end_a[1], end_b[1]} == {2, 5}
    # a chain with two blind ends is one strand between them, and a node without a
    # piece is in no strand
    strand, count, pieces_at, end_a, end_b = beds.chains(7, a[:5], b[:5])
    assert count == 1 and {end_a[0], end_b[0]} == {0, 5} and pieces_at[6] == 0
    none = np.zeros(0, np.int64)
    strand, count, pieces_at, end_a, end_b = beds.chains(3, none, none)
    assert count == 0 and len(strand) == 0 and pieces_at.tolist() == [0, 0, 0]


def test_the_faces_of_a_grid_of_three_by_three_squares() -> None:
    """Nine faces of the area of a square and the outer one; a piece has the square on
    its left on one side and the square or the outside on the other."""
    side = 0.020
    column, row = (grid.ravel() for grid in np.meshgrid(np.arange(4), np.arange(4)))
    x, y = side * column, side * row
    node = np.arange(16).reshape(4, 4)
    a = np.r_[node[:, :-1].ravel(), node[:-1, :].ravel()]
    b = np.r_[node[:, 1:].ravel(), node[1:, :].ravel()]
    left, right, area = beds.faces(x, y, a, b)
    assert len(area) == 10 and len(left) == len(right) == 24
    outer = int(np.argmin(area))
    assert area[outer] == pytest.approx(-9 * side**2, rel=1e-12)
    np.testing.assert_allclose(np.delete(area, outer), side**2, rtol=1e-12)
    assert np.all(left != right)
    border = (left == outer) | (right == outer)
    assert border.sum() == 12
    # a piece along the lower border runs to the right: the square above it is on its
    # left and the outside on its right; along the left border, upward, the reverse
    assert a[0] == 0 and b[0] == 1 and right[0] == outer and area[left[0]] > 0
    assert a[12] == 0 and b[12] == 4 and left[12] == outer and area[right[12]] > 0
    # the two squares beside an inner piece are neighbours
    assert np.bincount(np.r_[left, right], minlength=10)[outer] == 12
    assert sorted(np.delete(np.bincount(np.r_[left, right], minlength=10), outer)) == [4] * 9
    # a bridge has the same face on both sides, and a graph of nothing has no face
    bridge = beds.faces(np.array([0.0, 0.01]), np.zeros(2), np.array([0]), np.array([1]))
    assert bridge[0].tolist() == bridge[1].tolist() == [0] and bridge[2].tolist() == [0.0]
    none = np.zeros(0, np.int64)
    nothing = beds.faces(np.zeros(2), np.zeros(2), none, none)
    assert [len(part) for part in nothing] == [0, 0, 0]


def test_the_innermost_closed_way_about_the_origin_by_hand() -> None:
    """A square about the origin, with a blind end and a triangle on a stalk that hang into
    it and a loop that touches it at one corner from within, and a wider square about it that
    is not joined to it: the way is the inner square, counter-clockwise, each of its nodes
    with the piece to the next. Without one of its sides it goes on over the wider square
    where the two are joined, and is that square alone where they are not. There is none
    where a gap leads out, for a ring that does not hold the origin, for a graph without a
    piece, and where two pieces only cross: a crossing is no node."""
    places = {
        **dict(zip("abcd", ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)))),
        **dict(zip("ABCD", ((-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)))),
        **dict(zip("eml", ((-0.4, 0.8), (0.0, -1.0), (-1.5, 0.9)))),
        **dict(zip("stu", ((0.0, -0.8), (-0.1, -0.6), (0.1, -0.6)))),
        **dict(zip("vw", ((0.7, 0.8), (0.8, 0.7)))),
    }
    names = "".join(places)
    x, y = np.array(list(places.values())).T

    def way(*pieces: str) -> str:
        """The names of the nodes of the way through some pieces, each given by the names of
        its two nodes, from the least name on; every piece of it joins its two nodes."""
        ends = [[names.index(piece[end]) for piece in pieces] for end in (0, 1)]
        a, b = np.array(ends, dtype=np.int64).reshape(2, -1)
        nodes, on = beds.way_about_the_origin(x, y, a, b)
        for node, following, piece in zip(nodes, np.roll(nodes, -1), on):
            assert {node, following} == {a[piece], b[piece]}
        found = "".join(names[node] for node in nodes)
        first = found.find(min(found, default=""))
        return found[first:] + found[:first]

    inner = ("ma", "mb", "bc", "cd", "da")
    hangs = ("de", "ms", "st", "tu", "us", "cv", "vw", "wc")
    outer = ("BA", "BC", "CD", "AD")
    assert way(*inner, *hangs, *outer) == "ambcd"
    without_a_side = (*inner[:3], *inner[4:])
    assert way(*without_a_side, *hangs, *outer) == "ABCD"
    assert way(*without_a_side, *hangs, *outer, "cC", "dD") == "CDdambc"
    for none in (
        (*without_a_side, *hangs),
        ("st", "tu", "us"),
        (),
        ("ma", "mb", "bc", "cl", "da"),
    ):
        assert way(*none) == ""


def test_the_innermost_closed_way_about_the_origin_of_many_graphs() -> None:
    """Pieces of a grid of nine by nine meshes, whose nodes are set a little aside, are left
    out at random; the origin lies in the middle one. What lies about it without a piece
    between is found mesh by mesh. Where that reaches the outside there is no way. Else the
    way holds these meshes and all that cannot be reached from the outside from mesh to mesh
    without crossing them, and nothing else: a part that they shut in, or that hangs into
    them from one node. No node is on it twice."""
    draw = np.random.default_rng(6)
    count = 9
    column, row = (grid.ravel() for grid in np.meshgrid(*[np.arange(count + 1)] * 2))
    node = np.arange((count + 1) ** 2).reshape(count + 1, count + 1)
    a = np.r_[node[:, :-1].ravel(), node[:-1, :].ravel()]
    b = np.r_[node[:, 1:].ravel(), node[1:, :].ravel()]
    centre = np.arange(count) - 0.5 * (count - 1)
    along, up = (grid.ravel() for grid in np.meshgrid(centre, centre))
    ways, shut_in = 0, 0
    for _ in range(120):
        x, y = (of - 0.5 * count + draw.uniform(-0.2, 0.2, len(of)) for of in (column, row))
        stands = draw.random(len(a)) < 0.62
        # by mesh (row, column) whether its lower and its left side stands
        lower = stands[: (count + 1) * count].reshape(count + 1, count)
        left = stands[(count + 1) * count :].reshape(count, count + 1)

        def reached(first: list[tuple[int, int]], through: Any) -> set[tuple[int, int]]:
            """The meshes that are reached from some, from one to the next beside it, a rim of
            one mesh about the grid among them."""
            found, asks = set(first), list(first)
            while asks:
                i, j = asks.pop()
                for on, side in (
                    ((i - 1, j), 0),
                    ((i + 1, j), 0),
                    ((i, j - 1), 1),
                    ((i, j + 1), 1),
                ):
                    if on in found or not all(-1 <= k <= count for k in on):
                        continue
                    if through((i, j), on, side):
                        found.add(on)
                        asks.append(on)
            return found

        def open_between(one: tuple[int, int], other: tuple[int, int], side: int) -> bool:
            i, j = max(one[0], other[0]), max(one[1], other[1])
            if side == 0:
                return not (0 <= j < count and 0 <= i <= count and lower[i, j])
            return not (0 <= i < count and 0 <= j <= count and left[i, j])

        about = reached([(count // 2, count // 2)], open_between)
        nodes, _ = beds.way_about_the_origin(x, y, a[stands], b[stands])
        if (-1, -1) in about:
            assert len(nodes) == 0
            continue
        ways += 1
        assert len(nodes) == len(set(nodes.tolist())) >= 4
        beyond = reached([(-1, -1)], lambda one, other, side: other not in about)
        within = {(i, j) for i in range(count) for j in range(count) if (i, j) not in beyond}
        shut_in += len(within) > len(about)
        px, py = x[nodes], y[nodes]
        qx, qy = np.roll(px, -1), np.roll(py, -1)
        assert (px * qy - qx * py).sum() > 0.0
        crosses = (py > up[:, None]) != (qy > up[:, None])
        with np.errstate(all="ignore"):
            at = px + (up[:, None] - py) * (qx - px) / (qy - py)
        inside = (crosses & (along[:, None] < at)).sum(axis=1) % 2 == 1
        found = {(k // count, k % count) for k in np.flatnonzero(inside).tolist()}
        assert found == within
    assert ways > 50 and shut_in > 3


def test_the_functions_of_the_graph_refuse_a_piece_without_its_nodes() -> None:
    x, y = np.zeros(3), np.zeros(3)
    for a, b in ((np.array([0]), np.array([3])), (np.array([-1]), np.array([1]))):
        for call in (
            lambda: beds.resolve_crossings(x, y, a, b),
            lambda: beds.split_junctions(x, y, a, b),
            lambda: beds.chains(3, a, b),
            lambda: beds.faces(x, y, a, b),
            lambda: beds.way_about_the_origin(x, y, a, b),
            lambda: beds.regress(
                x, y, a, b, np.zeros(3, bool), np.zeros(1, bool), np.zeros(1)
            ),
        ):
            with pytest.raises(ValueError, match="A piece joins two of the 3 nodes"):
                call()
    with pytest.raises(ValueError, match="one of each for every piece"):
        beds.chains(3, np.array([0, 1]), np.array([1]))
    with pytest.raises(ValueError, match="one of each for every piece"):
        beds.chains(3, np.array([0.0]), np.array([1.0]))
    with pytest.raises(ValueError, match="one x and one y each"):
        beds.faces(np.zeros(3), np.zeros(2), np.array([0]), np.array([1]))
    with pytest.raises(ValueError, match="one truth value per node"):
        one = np.array([0]), np.array([1])
        beds.regress(x, y, *one, np.zeros(2, bool), np.zeros(1, bool), np.zeros(1))


##############
# Regression #
##############


def triangle(
    area_um2: float, sides: tuple[float, float, float] = (40.0, 35.0, 30.0)
) -> dict[str, Any]:
    """A triangle of the area given whose sides have the proportions of ``sides``, each
    side in two pieces, with a vessel that leaves each corner outward to a held node.

    The corners are the nodes 0, 1, 2, the middles of the sides 3 (between 1 and 2), 4
    (between 2 and 0), 5 (between 0 and 1), the outer ends 6, 7, 8. The pieces 0 and 1
    are the side opposite corner 0, which has the first of the three lengths; 2 and 3
    the side opposite corner 1; 4 and 5 that opposite corner 2; 6 to 8 lead outward.
    """
    first, second, third = sides
    cx = (second**2 + third**2 - first**2) / (2 * third)
    corners = np.array([[0.0, 0.0], [third, 0.0], [cx, np.sqrt(second**2 - cx**2)]])
    (ux, uy), (vx, vy) = corners[1] - corners[0], corners[2] - corners[0]
    twice = abs(ux * vy - uy * vx)
    corners = corners * np.sqrt(2e-6 * area_um2 / twice) + np.array([0.3, -0.7])
    middles = 0.5 * (corners[[1, 2, 0]] + corners[[2, 0, 1]])
    outward = corners + 1.5 * (corners - corners.mean(axis=0))
    x, y = np.vstack([corners, middles, outward]).T
    a = np.array([1, 3, 2, 4, 0, 5, 0, 1, 2])
    b = np.array([3, 2, 4, 0, 5, 1, 6, 7, 8])
    held = np.zeros(9, bool)
    held[6:] = True
    return dict(x=x, y=y, a=a, b=b, held=held, fixed=np.zeros(9, bool), rank=np.full(9, 0.5))


def test_a_blind_end_goes_back_to_its_junction() -> None:
    """A vessel that ends at a node with no other piece goes, piece after piece; one
    that ends at a held node stays, and so does one whose last piece is fixed."""
    graph = triangle(2000.0)
    assert beds.regress(**graph).all()
    loose = dict(graph, held=np.zeros(9, bool))
    assert beds.regress(**loose).tolist() == [True] * 6 + [False] * 3
    # a tail of three pieces on one corner: all of it goes, and nothing of the triangle
    x = np.r_[graph["x"][:6], graph["x"][0] - 0.01 * np.arange(1, 4)]
    y = np.r_[graph["y"][:6], np.full(3, graph["y"][0])]
    a, b = np.r_[graph["a"][:6], 0, 6, 7], np.r_[graph["b"][:6], 6, 7, 8]
    tail = dict(
        x=x, y=y, a=a, b=b, held=np.zeros(9, bool), fixed=np.zeros(9, bool), rank=np.zeros(9)
    )
    assert beds.regress(**tail).tolist() == [True] * 6 + [False] * 3
    held = np.zeros(9, bool)
    held[8] = True
    assert beds.regress(**dict(tail, held=held)).all()
    fixed = np.zeros(9, bool)
    fixed[8] = True
    assert beds.regress(**dict(tail, fixed=fixed)).all()
    fixed[:] = False
    fixed[7] = True
    assert beds.regress(**dict(tail, fixed=fixed)).tolist() == [True] * 8 + [False]


def test_a_mesh_that_is_too_small_loses_its_longest_side() -> None:
    """A face of 500 um^2 loses the longest strand about it that is no bridge and whose
    two junctions are the ends of three strands; a face of 700 um^2 keeps all."""
    small = triangle(500.0)
    area = beds.faces(small["x"], small["y"], small["a"], small["b"])[2]
    assert area.max() == pytest.approx(5e-4, rel=1e-9)
    first_side_gone = [False, False] + [True] * 7
    assert beds.regress(**small).tolist() == first_side_gone
    assert beds.regress(**triangle(700.0)).all()
    assert beds.regress(**dict(triangle(700.0), tiny=8e-4)).tolist() == first_side_gone
    assert beds.regress(**dict(small, passes=0)).all()
    # the longest side is the one that goes, whichever it is
    second_side_gone = [True, True, False, False] + [True] * 5
    assert beds.regress(**triangle(500.0, (30.0, 40.0, 35.0))).tolist() == second_side_gone
    # the vessels outward are bridges and stay, long as they are; where they end blind
    # they go, and the mesh is then a ring without a junction, which has no side to lose
    loose = dict(small, held=np.zeros(9, bool))
    assert beds.regress(**loose).tolist() == [True] * 6 + [False] * 3


def test_a_vessel_that_hangs_inside_a_small_mesh_is_no_side_of_it() -> None:
    """A strand with the same mesh on both sides is a bridge and stays, though the mesh
    is too small and no other strand may go: a vessel from a corner to a junction inside
    the mesh, at which two vessels end that are held. With a second vessel from that
    junction to a corner, both are sides of smaller meshes: the longer goes, and the
    other is a bridge again."""
    graph = triangle(500.0)
    corners = np.column_stack([graph["x"][:3], graph["y"][:3]])
    middle = corners.mean(axis=0)
    inside = middle + 0.2 * (corners[1:] - middle)
    x = np.r_[graph["x"], middle[0], inside[:, 0]]
    y = np.r_[graph["y"], middle[1], inside[:, 1]]
    a, b = np.r_[graph["a"], 0, 9, 9], np.r_[graph["b"], 9, 10, 11]
    held = np.r_[graph["held"], False, True, True]
    sides_fixed = np.arange(12) < 6
    left, right, area = beds.faces(x, y, a, b)
    assert left[9] == right[9] and area[left[9]] == pytest.approx(5e-4, rel=1e-9)
    assert beds.regress(x, y, a, b, held, sides_fixed, np.full(12, 0.5)).all()

    a, b = np.r_[a, 9], np.r_[b, 1]
    left, right, area = beds.faces(x, y, a, b)
    assert left[9] != right[9] and left[12] != right[12] and (area > 0).sum() == 2
    to_first, to_second = (np.hypot(x[9] - x[corner], y[9] - y[corner]) for corner in (0, 1))
    assert to_second > to_first
    stay = beds.regress(x, y, a, b, held, np.arange(13) < 6, np.full(13, 0.5))
    assert stay.tolist() == [True] * 12 + [False]


def test_a_small_mesh_between_junctions_of_two_strands_keeps_its_sides() -> None:
    """A strand goes only where both of its junctions are the ends of three strands or
    more: a mesh whose corners are held and have no other vessel stays as it is."""
    graph = triangle(500.0)

    def stays(pieces: np.ndarray, held: Any) -> list[bool]:
        a, b = graph["a"][pieces], graph["b"][pieces]
        fixed, rank = np.zeros(len(a), bool), np.full(len(a), 0.5)
        held = np.asarray(held, dtype=bool)
        return beds.regress(graph["x"], graph["y"], a, b, held, fixed, rank).tolist()

    assert stays(np.arange(6), np.arange(9) < 3) == [True] * 6
    # with a vessel outward at two of its corners, the side between those two may go
    held = [False, False, True, False, False, False, True, True, False]
    assert stays(np.arange(8), held) == [True] * 4 + [False, False] + [True] * 2


def test_of_two_sides_of_one_length_the_one_with_the_least_hash_goes() -> None:
    """The rank of a piece is a hash of the bed and of the 1 um cell of its middle, and
    a strand has the least rank of its pieces."""
    graph = triangle(500.0, (30.0, 40.0, 40.0))
    a, b = graph["a"], graph["b"]
    middle = 0.5 * (graph["x"][a] + graph["x"][b]), 0.5 * (graph["y"][a] + graph["y"][b])
    rank = tissue.hash01(KEY, tissue.STREAMS["rank"], *tissue.cell_names(*middle))
    length = np.hypot(graph["x"][a] - graph["x"][b], graph["y"][a] - graph["y"][b])
    # the two long sides are of one length as lengths are compared, rounded to 1e-9 mm,
    # though the sums of their pieces differ in a last digit
    assert round(length[2] + length[3], 9) == round(length[4] + length[5], 9)
    assert length[2] + length[3] != length[4] + length[5]
    # as the hashes of this bed are: a piece of the side opposite corner 1 has the least
    assert rank[:6].round(6).tolist() == THE_RANKS_OF_THE_SIDES
    one_goes = [True, True, False, False, True, True, True, True, True]
    other_goes = [True, True, True, True, False, False, True, True, True]
    assert beds.regress(**dict(graph, rank=rank)).tolist() == one_goes
    # with the hashes the other way round, the other side goes
    turned = rank.copy()
    turned[[2, 3, 4, 5]] = rank[[4, 5, 2, 3]]
    assert beds.regress(**dict(graph, rank=turned)).tolist() == other_goes
    # a side that is longer goes whatever its hash; one that is longer by less than
    # lengths are compared to is of one length with the other
    longer = triangle(500.0, (30.0, 40.0, 40.0 + 1e-2))
    assert beds.regress(**dict(longer, rank=rank)).tolist() == other_goes
    hair = triangle(500.0, (30.0, 40.0, 40.0 + 1e-9))
    assert beds.regress(**dict(hair, rank=rank)).tolist() == one_goes
    # the hash is weighed against the length, a hash of 1 like 1e-6 mm: a side that is
    # longer by less than the difference of the hashes in nanometres can still stay
    between = triangle(500.0, (30.0, 40.0, 40.0 + 1e-4))
    a, b = between["a"], between["b"]
    length = np.hypot(between["x"][a] - between["x"][b], between["y"][a] - between["y"][b])
    by = (length[4] + length[5]) - (length[2] + length[3])
    assert 1e-9 < by < 1e-6 * (min(rank[4], rank[5]) - min(rank[2], rank[3]))
    assert beds.regress(**dict(between, rank=rank)).tolist() == one_goes


THE_RANKS_OF_THE_SIDES = [0.483882, 0.656407, 0.383049, 0.497998, 0.528064, 0.879117]


def test_two_sides_of_one_length_and_one_rank_both_go() -> None:
    """Lengths are compared as rounded to 1e-9 mm: two sides that differ in a last
    digit are of one length, and with one rank both are the candidate of the corner
    between them. (The ranks of a bed are hashes of places and do not agree.)"""
    graph = triangle(500.0, (30.0, 40.0, 40.0))
    length = np.hypot(
        graph["x"][graph["a"]] - graph["x"][graph["b"]],
        graph["y"][graph["a"]] - graph["y"][graph["b"]],
    )
    assert length[2] + length[3] != length[4] + length[5]
    stay = beds.regress(**graph)
    assert stay.tolist() == [True, True, False, False, False, False, False, True, True]


def test_a_fixed_vessel_stays_and_the_next_side_goes() -> None:
    """A strand that holds a fixed piece may not go: the longest of the others does, and
    none where every side holds one."""
    graph = triangle(500.0)
    fixed = np.zeros(9, bool)

    def stays() -> list[bool]:
        return beds.regress(**dict(graph, fixed=fixed)).tolist()

    fixed[1] = True
    assert stays() == [True, True, False, False] + [True] * 5
    fixed[3] = True
    assert stays() == [True] * 4 + [False, False] + [True] * 3
    fixed[4] = True
    assert all(stays())


def test_what_growth_left_becomes_a_bed_without_blind_ends_and_tiny_meshes(
    two_boxes: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """On the bed of a box: doubled pieces go and crossings get their nodes; regression
    leaves no node with one piece that is not held and no mesh that is too small; the
    junctions of four and more become junctions of three. The counts are those of this
    bed, held as they are."""
    bed, _ = two_boxes
    a, b = beds._first_pieces(bed["a"], bed["b"])
    assert (len(bed["a"]), len(a)) == (31670, 31342)
    x, y, a, b, part_of, made = beds.resolve_crossings(bed["x"], bed["y"], a, b)
    assert made == 89 and len(x) == len(bed["x"]) + made and len(a) == len(part_of)
    near_new = np.flatnonzero(np.isin(a, np.arange(len(bed["x"]), len(x))))
    assert len(crossings(x, y, a[near_new], b[near_new])) == 0
    held = np.zeros(len(x), bool)
    held[bed["tip_born"][:40]] = True
    i, j = tissue.cell_names(0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]))
    rank = tissue.hash01(KEY, tissue.STREAMS["rank"], i, j)
    stay = beds.regress(x, y, a, b, held, np.zeros(len(a), bool), rank)
    assert (int(stay.sum()), len(stay)) == (29731, 31520)
    pieces_at = np.bincount(np.r_[a[stay], b[stay]], minlength=len(x))
    assert np.all(held[pieces_at == 1])
    area_before, area = beds.faces(x, y, a, b)[2], beds.faces(x, y, a[stay], b[stay])[2]
    assert ((area_before > 0) & (area_before < 6e-4)).sum() > 100
    assert not ((area > 0) & (area < 6e-4)).any() and (area > 0).sum() > 1500
    fours = int((pieces_at >= 4).sum())
    x, y, a, b, _, split = beds.split_junctions(x, y, a[stay], b[stay])
    assert (fours, split) == (219, 222) and np.bincount(np.r_[a, b]).max() == 3
    assert (len(x), len(a)) == (29565, 29953)


#################################
# One bed, of fields and places #
#################################

LUMEN = 0.0065
PLATEAU = {1: 26.9, 2: 23.6, 3: 21.7}
DEPTH = 0.05
SQUARE = (-0.9, 0.3, 0.3, 1.5)
FEEDS, DRAINS = (-0.65, 0.92), (0.05, 0.88)
ARTERY, VEIN, CAPILLARY = 1, 2, 3
ARTERIOLE, VENULE, OF_A_BED, RING, INNERMOST = 2, 3, 7, 8, 9
PASSING, DRAINING, FEEDING = 0, 1, 2


def level(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A bed that lies at one depth."""
    return np.full(np.shape(x), DEPTH)


def table(**columns: Any) -> pd.DataFrame:
    """A table of places, of the columns given."""
    return pd.DataFrame({name: np.asarray(values) for name, values in columns.items()})


def places_at(
    xy: Any, what: Any, port: Any = False, node: Any = -1, **tables: Any
) -> beds.Places:
    """Places at the points ``xy``: new nodes that are no ports, unless it is said."""
    xy = np.asarray(xy, dtype=float).reshape(-1, 2)
    return beds.Places(
        xy=xy,
        what=np.asarray(what, dtype=np.int8),
        port=np.broadcast_to(np.asarray(port, dtype=bool), len(xy)).copy(),
        node=np.broadcast_to(np.asarray(node, dtype=np.int64), len(xy)).copy(),
        **tables,
    )


def a_bed(
    bed: int = 1,
    box: tissue.Box = SQUARE,
    places: beds.Places | None = None,
    length: beds.Field | None = None,
    params: dict[str, Any] | None = None,
    **more: Any,
) -> beds.Bed:
    """A bed of the eye of the tests on tissue without barrier and axis, asked for the
    length of its plateau everywhere, unless it is said otherwise."""
    given = dict(depth=level, barrier=nothing_barred, axis=no_axis, lumen=LUMEN) | more
    return beds.grow_bed(
        EYE,
        bed,
        box,
        uniform(PLATEAU[bed]) if length is None else length,
        places=beds.Places() if places is None else places,
        params=bed_params.PARAMS if params is None else params,
        plateau=PLATEAU[bed],
        **given,
    )


def no_bed(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A length below what a bed stands on: no seed and no place of a second wave."""
    return np.full(np.shape(x), 1.0)


def pieces_at(bed: beds.Bed) -> np.ndarray:
    """The number of pieces at every node of a bed."""
    return np.bincount(np.r_[bed.a, bed.b], minlength=len(bed.x))


def long(bed: beds.Bed) -> np.ndarray:
    """The length of every piece of a bed in the plane, mm."""
    return np.hypot(bed.x[bed.a] - bed.x[bed.b], bed.y[bed.a] - bed.y[bed.b])


def ways(bed: beds.Bed, root: int) -> tuple[np.ndarray, np.ndarray]:
    """The shortest way along a bed from every node to the node ``root``, by a search of
    the test's own: its length, and the next node on it (-1 at the root and where no
    way is)."""
    count = len(bed.x)
    lengths = long(bed)
    graph = coo_matrix(
        (np.r_[lengths, lengths], (np.r_[bed.a, bed.b], np.r_[bed.b, bed.a])),
        shape=(count, count),
    ).tocsr()
    way, following = dijkstra(graph, indices=root, return_predecessors=True)
    return way, np.where(following < 0, -1, following)


def gathered(bed: beds.Bed, way: np.ndarray, following: np.ndarray) -> np.ndarray:
    """For every node the number of nodes whose way passes through it, itself included:
    counted are the nodes whose way is, with the 1e-9 mm that a way counts more than
    its pieces, no longer than the reach of a way."""
    reach = bed_params.PARAMS["gather_reach"]
    through = (way + 1e-9 <= reach).astype(np.int64)
    for node in np.argsort(-way, kind="stable"):
        if np.isfinite(way[node]) and following[node] >= 0:
            through[following[node]] += through[node]
    return through


def on_ways(
    bed: beds.Bed, root: int, widest: float, gather: float = 0.8
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """What the rule of the ways makes of a bed, stated by the test: for every piece
    whether it lies on a way to ``root``, its end farther from the root, and what it is
    wider by; and the length of the way of every node, infinite beyond the reach.
    ``gather`` is the length of vessel, in mm, that one capillary gathers from."""
    way, following = ways(bed, root)
    reach = bed_params.PARAMS["gather_reach"]
    has_way = way + 1e-9 <= reach + 1e-6
    following = np.where(has_way, following, -1)
    through = gathered(bed, np.where(has_way, way, np.inf), following)
    forward, backward = following[bed.a] == bed.b, following[bed.b] == bed.a
    far_end = np.where(forward, bed.a, bed.b)
    nodes_of_one = gather / bed_params.PARAMS["step"]
    wider = np.clip((through[far_end] / nodes_of_one) ** 0.4, 1.0, widest)
    on_way = forward | backward
    return (
        on_way,
        far_end,
        np.where(on_way, wider, 1.0),
        np.where(has_way, way + 1e-9, np.inf),
    )


@pytest.fixture(scope="module")
def between_two_places() -> tuple[beds.Bed, beds.Places]:
    """The superficial bed of a square of 1.2 mm with one feeding and one draining
    place, 0.7 mm apart, each of which sends three tips."""
    places = places_at(
        [FEEDS, DRAINS],
        [FEEDING, DRAINING],
        tips=table(
            place=[0, 0, 0, 1, 1, 1],
            angle=[0.3, 2.4, 4.5, 1.1, 3.2, 5.3],
            free=[0] * 6,
            arm=[0] * 6,
            attribute=[-1] * 6,
        ),
    )
    return a_bed(1, SQUARE, places), places


def test_a_bed_between_a_feeding_and_a_draining_place(
    between_two_places: tuple[beds.Bed, beds.Places],
) -> None:
    """No vessel ends blind but at a place, no junction of four stands off the places,
    and every place to which a piece came is a node that is no node of the bed."""
    bed, places = between_two_places
    count = pieces_at(bed)
    assert len(bed.x) > 3000 and count.min() >= 1
    assert np.all(bed.of_place[count == 1])
    assert count[~bed.of_place].max() == 3
    # the two places are the first nodes, each at its point, and no other node is one
    assert bed.place_node.tolist() == [0, 1]
    assert bed.of_place[:2].all() and bed.of_place.sum() == 2
    np.testing.assert_array_equal(np.c_[bed.x, bed.y][bed.place_node], places.xy)
    apart = np.hypot(bed.x[2:, None] - places.xy[:, 0], bed.y[2:, None] - places.xy[:, 1])
    assert apart.min() > 0.001
    # the bed is one graph of the plane: no piece without length, no two pieces between
    # the same two nodes
    assert long(bed).min() > 1e-6 and (bed.a != bed.b).all()
    pair = np.minimum(bed.a, bed.b) * len(bed.x) + np.maximum(bed.a, bed.b)
    assert len(np.unique(pair)) == len(pair)
    # every array is of its nodes or of its pieces
    of_nodes = ("x", "y", "depth", "warp", "of_place", "lean", "way_out", "on_edge")
    of_pieces = ("a", "b", "radius", "kind", "role", "pathway", "factor", "name", "strand")
    assert all(getattr(bed, name).shape == bed.x.shape for name in of_nodes)
    assert all(getattr(bed, name).shape == bed.a.shape for name in of_pieces)
    assert bed.name.dtype == bed.strand.dtype == np.uint64 and bed.a.dtype == np.int64
    assert bed.of_place.dtype == bed.on_edge.dtype == bool
    assert bed.counts["pieces_kept"] == len(bed.a) < bed.counts["pieces_grown"]
    assert bed.counts["seeds"] > 200 and bed.counts["tips"] > 2 * bed.counts["seeds"]
    assert bed.counts["junctions_of_four_or_more"] == 0


def test_a_piece_on_a_way_is_wider_by_what_it_gathers_and_runs_as_blood_does(
    between_two_places: tuple[beds.Bed, beds.Places],
) -> None:
    """The ways of a bed stated a second time, by a search of the test's own from each
    of the two places: a piece on a way of at most 0.30 mm to the draining place is
    wider by (the nodes whose way passes through its far end over 80) to the power 0.4,
    up to 1.75, and runs towards that place; one on a way from the feeding place
    likewise up to 1.3, and runs away from it; every other piece has the factor 1."""
    bed, _ = between_two_places
    to_drain, far_out, wide_out, way_out = on_ways(bed, 1, 1.75)
    from_feed, far_back, wide_back, way_back = on_ways(bed, 0, 1.3)
    # the two places are farther apart than two ways are long: no piece is on both
    assert not (to_drain & from_feed).any() and to_drain.sum() > 300 < from_feed.sum()
    np.testing.assert_allclose(bed.way_out, way_out, rtol=0, atol=1e-12)
    assert np.isinf(bed.way_out).sum() > 2000 and bed.way_out[1] == 1e-9
    np.testing.assert_allclose(bed.factor, np.maximum(wide_out, wide_back), rtol=1e-12)
    assert 1.3 < bed.factor.max() < 1.75 and 1.2 < bed.factor[from_feed].max() <= 1.3
    assert (bed.factor[~(to_drain | from_feed)] == 1.0).all()
    # ... and so no piece farther than 0.30 mm along the bed from every place is wider
    nearest = np.minimum(way_out, way_back)
    assert (bed.factor[np.maximum(nearest[bed.a], nearest[bed.b]) > 0.30 + 1e-6] == 1.0).all()
    # towards the draining place, away from the feeding place
    np.testing.assert_array_equal(bed.a[to_drain], far_out[to_drain])
    assert (way_out[bed.b[to_drain]] < way_out[bed.a[to_drain]]).all()
    np.testing.assert_array_equal(bed.b[from_feed], far_back[from_feed])
    assert (way_back[bed.a[from_feed]] < way_back[bed.b[from_feed]]).all()
    # along a way to the draining place no piece is narrower than those that drain into it
    into = np.zeros(len(bed.x))
    np.maximum.at(into, bed.b[to_drain], bed.factor[to_drain])
    assert (bed.factor[to_drain] >= into[bed.a[to_drain]]).all()
    # the lean of a node is its way out less its way in, where it has both
    both = np.isfinite(way_out) & np.isfinite(way_back)
    assert not both.any() and (bed.lean == 0.0).all()


def test_a_wide_piece_is_an_arteriole_or_a_venule_of_its_bed(
    between_two_places: tuple[beds.Bed, beds.Places],
) -> None:
    """From 0.98 of the lumen of a short arteriole on (``a1``, in capillary lumens): a
    venule on the draining side, an arteriole on the feeding side; every other piece
    that grew is a capillary of the bed. The kind follows from the role, and no piece
    that grew belongs to a pathway. Shown on a bed whose vessels gather from 0.2 mm of
    vessel each, so that many are wide."""
    _, places = between_two_places
    bed = a_bed(1, SQUARE, places, params=dict(bed_params.PARAMS, gather=0.2))
    np.testing.assert_array_equal(bed.x, between_two_places[0].x)
    to_drain, _, wide_out, _ = on_ways(bed, 1, 1.75, gather=0.2)
    _, _, wide_back, _ = on_ways(bed, 0, 1.3, gather=0.2)
    np.testing.assert_allclose(bed.factor, np.maximum(wide_out, wide_back), rtol=1e-12)
    assert bed.factor.max() == 1.75 and bed.factor[~to_drain].max() == 1.3
    wide = bed.factor >= 0.98 * bed_params.PARAMS["a1"]
    venule, arteriole = wide & to_drain, wide & ~to_drain
    assert 20 < arteriole.sum() < venule.sum() < 0.1 * len(bed.a)
    assert between_two_places[0].role.tolist().count(VENULE) < 10
    # a piece is a venule from the factor 1.1956 on and a capillary below it
    assert 1.1956 <= bed.factor[venule].min() < 1.25 and bed.factor[~wide].max() > 1.15
    np.testing.assert_array_equal(bed.role == VENULE, venule)
    np.testing.assert_array_equal(bed.role == ARTERIOLE, arteriole)
    np.testing.assert_array_equal(bed.role == OF_A_BED, ~wide)
    kind_of = np.array([0, 0, ARTERY, VEIN, 0, 0, 0, CAPILLARY])
    np.testing.assert_array_equal(bed.kind, kind_of[bed.role])
    assert (bed.pathway == -1).all()
    # in the words and the numbers of a network
    assert interchange.ROLES[ARTERIOLE] == "arteriole of a bed"
    assert interchange.ROLES[VENULE] == "venule of a bed"
    assert interchange.ROLES[OF_A_BED] == "capillary of a bed"
    assert interchange.ROLES[RING] == "terminal ring" and RING == interchange.RING_ROLE
    assert interchange.ROLES[INNERMOST] == "innermost capillary of a deeper bed"
    assert (ARTERY, VEIN, CAPILLARY) == (retina.ARTERY, retina.VEIN, interchange.CAPILLARY)
    for role in np.unique(bed.role):
        assert set(bed.kind[bed.role == role]) <= set(interchange.ROLE_KINDS[role])
        assert interchange.SUPERFICIAL in interchange.ROLE_BEDS[role]


def held_nodes(bed: beds.Bed) -> np.ndarray:
    """The nodes at which a strand ends whatever stands on them: the places and the
    ends of the tips that left the plane or joined the bed above."""
    held = bed.of_place.copy()
    held[bed.dives["node"].to_numpy()] = True
    held[bed.rises["node"].to_numpy()] = True
    return held


def test_a_piece_is_named_by_the_cell_of_its_middle_and_a_strand_by_its_least_piece(
    between_two_places: tuple[beds.Bed, beds.Places],
) -> None:
    """The name of a piece is a hash, under the key of its bed, of the 1 um cell that
    holds its middle as the piece stands in the bed that is handed on; the name of a
    strand is the least name of its pieces. Two beds of one eye name one place
    otherwise."""
    bed, places = between_two_places
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], 1)
    middle = 0.5 * (bed.x[bed.a] + bed.x[bed.b]), 0.5 * (bed.y[bed.a] + bed.y[bed.b])
    cells = tissue.cell_names(*middle)
    lumen = tissue.STREAMS["lumen"]
    np.testing.assert_array_equal(bed.name, tissue.hash_u64(key, lumen, *cells))
    # (two pieces whose middles lie in one cell of 1 um share their name: here two pairs)
    assert len(bed.name) - 4 < len(np.unique(bed.name)) <= len(bed.name)
    strand, strands, _, end_a, end_b = beds.chains(len(bed.x), bed.a, bed.b, held_nodes(bed))
    least = np.full(strands, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(least, strand, bed.name)
    np.testing.assert_array_equal(bed.strand, least[strand])
    assert 400 < strands < len(bed.a) / 3 and strands - 2 <= len(np.unique(bed.strand))
    # the ends of a strand are junctions, places or free of this bed's other strands
    ends = np.r_[end_a, end_b]
    count = pieces_at(bed)
    assert np.all((count[ends[ends >= 0]] != 2) | bed.of_place[ends[ends >= 0]])

    for other in (2, 3):
        other_key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], other)
        named = tissue.hash_u64(other_key, lumen, *cells)
        assert not np.isin(named, bed.name).any()
    # the bed of the same place under the label 2 is another bed altogether
    intermediate = a_bed(2, SQUARE, places)
    assert not np.isin(intermediate.name, bed.name).any()
    assert not np.isin(np.round(intermediate.x[2:], 9), np.round(bed.x[2:], 9)).any()


def test_the_lumen_of_a_piece_is_that_of_its_strand_with_a_ripple_and_what_it_gathers(
    between_two_places: tuple[beds.Bed, beds.Places],
) -> None:
    """The rule of the lumens stated a second time: half the capillary lumen of the
    eye, times ``lumen_base``, times a number of the strand that is drawn from its name
    mixed again and held within the two factors of ``lumen_clip``, 0.62 and 1.45,
    times a ripple along the vessel, times the factor of the piece."""
    bed, _ = between_two_places
    assert bed_params.PARAMS["lumen_clip"] == (0.62, 1.45)
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], 1)
    of_strand = np.exp(0.14 * tissue.normal_of(tissue.rehash(bed.strand)))
    waves = tissue.waves(key, tissue.STREAMS["ripple"], (0.025, 0.07), component=0)
    middle = np.c_[0.5 * (bed.x[bed.a] + bed.x[bed.b]), 0.5 * (bed.y[bed.a] + bed.y[bed.b])]
    ripple = np.exp(0.11 * np.clip(tissue.noise(middle, waves), -2.0, 2.0))
    expected = 0.5 * LUMEN * 0.95 * np.clip(of_strand, 0.62, 1.45) * ripple * bed.factor
    np.testing.assert_allclose(bed.radius, expected, rtol=1e-12)
    # one number for a strand: without the ripple and what is gathered, its pieces agree
    bare = bed.radius / (ripple * bed.factor)
    spread = pd.Series(bare).groupby(bed.strand).agg(["min", "max"])
    assert (spread["max"] / spread["min"] - 1.0).max() < 1e-12
    # and the lumens are those of capillaries: about the lumen of the eye in the mean
    diameter = 2.0 * bed.radius[bed.role == OF_A_BED]
    assert diameter.mean() == pytest.approx(0.95 * LUMEN, rel=0.03)
    assert 0.1 < np.std(np.log(diameter)) < 0.2 and diameter.min() > 0.5 * LUMEN
    twice = a_bed(1, SQUARE, between_two_places[1], lumen=2 * LUMEN)
    np.testing.assert_allclose(twice.radius, 2.0 * bed.radius, rtol=1e-15)
    np.testing.assert_array_equal(twice.x, bed.x)


def test_the_own_number_of_a_grown_strand_is_held_within_lumen_clip(
    between_two_places: tuple[beds.Bed, beds.Places],
) -> None:
    """The two factors of ``lumen_clip`` hold the number of a strand in the bed that
    is grown, as they hold the lumen of a capillary that a rule lays: with the factors
    0.9 and 1.1, and a spread of the strands that is three times the default so that
    many strands meet a limit, the lumen of every piece without its ripple and without
    what it gathers lies between 0.9 and 1.1 of ``lumen_base`` capillary lumens, and
    strands stand at both limits. The same bed with the default factors has strands
    beyond either. Nothing else of the bed hangs on the two factors: the nodes, the
    pieces and their names are the same."""
    bed, places = between_two_places
    wide_spread = dict(bed_params.PARAMS, lumen_sd=(0.42, 0.10, 0.10), ripple=0.0)
    free = a_bed(1, SQUARE, places, params=wide_spread)
    held = a_bed(1, SQUARE, places, params=dict(wide_spread, lumen_clip=(0.9, 1.1)))
    base = 0.5 * LUMEN * bed_params.PARAMS["lumen_base"]
    own = held.radius / (base * held.factor)
    assert own.min() == pytest.approx(0.9, rel=1e-12)
    assert own.max() == pytest.approx(1.1, rel=1e-12)
    at_a_limit = np.isclose(own, 0.9, rtol=1e-12) | np.isclose(own, 1.1, rtol=1e-12)
    assert 0.5 < at_a_limit.mean() < 0.95
    own_free = free.radius / (base * free.factor)
    assert own_free.min() < 0.7 and own_free.max() > 1.4
    np.testing.assert_allclose(own, np.clip(own_free, 0.9, 1.1), rtol=1e-12)
    for name in ("x", "y", "a", "b", "name", "strand", "factor", "role"):
        np.testing.assert_array_equal(getattr(held, name), getattr(free, name), name)
        np.testing.assert_array_equal(getattr(held, name), getattr(bed, name), name)
    # one pair of factors that are equal gives every strand one number
    one = a_bed(1, SQUARE, places, params=dict(wide_spread, lumen_clip=(1.0, 1.0)))
    np.testing.assert_allclose(one.radius, base * one.factor, rtol=1e-15)


######################################
# One tip from a place to a place    #
######################################

FROM, TO = (-0.3003, 0.8002), (-0.2003, 0.8002)
STRAIGHT = dict(bed_params.PARAMS, wobble_deg=(0.0, 0.0, 0.0), branch_least=99)
ARM = dict(radius=0.0045, kind=ARTERY, role=ARTERIOLE, pathway=77)


def one_tip(
    what: tuple[int, int] = (FEEDING, DRAINING),
    node: Any = -1,
    arm: int = 3,
    attribute: int = 0,
    tips: int = 1,
    **more: Any,
) -> beds.Bed:
    """What grows where no bed stands of one place that sends a tip straight to
    another, 0.1 mm away: eight steps and a fusion, nine pieces in a row. The first
    ``arm`` steps are an arteriole of a pathway unless ``attribute`` is -1."""
    places = places_at(
        [FROM, TO],
        what,
        node=node,
        tips=table(
            place=[0] * tips,
            angle=[0.0] * tips,
            free=[0] * tips,
            arm=[arm] * tips,
            attribute=[attribute] * tips,
        ),
        arms=table(**{name: [value] for name, value in ARM.items()}),
    )
    return a_bed(1, SMALL, places, length=no_bed, params=STRAIGHT, **more)


def test_one_tip_from_a_place_to_a_place_makes_a_vessel_of_nine_pieces() -> None:
    bed = one_tip()
    assert bed.counts == dict(
        seeds=0,
        tips=1,
        far_places=0,
        crossings=0,
        fused=1,
        ended=0,
        unfused=0,
        left_the_plane=0,
        joined_the_bed_above=0,
        pieces_grown=9,
        pieces_kept=9,
        junctions_split=0,
        junctions_of_three=0,
        junctions_of_four_or_more=0,
    )
    # the two places, then the eight nodes that the tip made, a step of 10 um apart
    np.testing.assert_allclose(bed.x, np.r_[FROM[0], TO[0], FROM[0] + 0.01 * np.arange(1, 9)])
    np.testing.assert_array_equal(bed.y, np.full(10, FROM[1]))
    assert bed.of_place.tolist() == [True, True] + [False] * 8
    assert bed.place_node.tolist() == [0, 1]
    assert bed.a.tolist() == [0, 2, 3, 4, 5, 6, 7, 8, 9]
    assert bed.b.tolist() == [2, 3, 4, 5, 6, 7, 8, 9, 1]
    # the depth of the bed, and all of the waviness of the tissue
    assert (bed.depth == DEPTH).all() and (bed.warp == 1.0).all()
    assert not bed.on_edge.any() and len(bed.dives) == len(bed.rises) == 0
    assert list(bed.dives.columns) == ["node", "x", "y", "hx", "hy"]
    assert list(bed.rises.columns) == ["node", "x", "y"]
    # one strand between two places, named by the least of its pieces
    assert len(set(bed.strand.tolist())) == 1 and bed.strand[0] == bed.name.min()
    # the way out, with the 1e-9 mm that a way counts more than its pieces, and the lean
    along = np.r_[0.0, 0.1, 0.01 * np.arange(1, 9)]
    np.testing.assert_allclose(bed.way_out, 0.1 - along + 1e-9, rtol=0, atol=1e-12)
    np.testing.assert_allclose(bed.lean, 0.1 - 2.0 * along, rtol=0, atol=1e-12)
    assert (bed.factor == 1.0).all()


def test_the_first_steps_of_an_arm_are_a_vessel_of_its_pathway() -> None:
    """With the kind, the role and the pathway that the place gives, and at least as
    wide as the arm; the steps beyond are capillaries of the bed. A tip whose steps
    are counted as those of an arm and that names no arm lays capillaries."""
    bed = one_tip(arm=3)
    assert bed.role.tolist() == [ARTERIOLE] * 3 + [OF_A_BED] * 6
    assert bed.kind.tolist() == [ARTERY] * 3 + [CAPILLARY] * 6
    assert bed.pathway.tolist() == [77] * 3 + [-1] * 6
    plain = one_tip(arm=3, attribute=-1)
    assert (plain.role == OF_A_BED).all() and (plain.pathway == -1).all()
    assert (plain.radius < 0.0045).all() and (plain.radius > 0.002).all()
    np.testing.assert_array_equal(bed.radius[:3], np.full(3, 0.0045))
    np.testing.assert_array_equal(bed.radius[3:], plain.radius[3:])
    # an arm is never narrower than the vessel would have grown: with an arm thinner
    # than a capillary the steps keep the lumen that they have
    thin = dict(ARM, radius=0.001)
    places = places_at(
        [FROM, TO],
        [FEEDING, DRAINING],
        tips=table(place=[0], angle=[0.0], free=[0], arm=[12], attribute=[0]),
        arms=table(**{name: [value] for name, value in thin.items()}),
    )
    all_arm = a_bed(1, SMALL, places, length=no_bed, params=STRAIGHT)
    np.testing.assert_array_equal(all_arm.radius, plain.radius)
    # the fusion at the end of an arm that is longer than the way is a step of the arm
    assert (all_arm.role == ARTERIOLE).all() and (all_arm.pathway == 77).all()


@pytest.mark.parametrize(
    "what, towards_the_first",
    [
        ((FEEDING, DRAINING), False),
        ((PASSING, DRAINING), False),
        ((FEEDING, PASSING), False),
        ((PASSING, PASSING), False),
        ((DRAINING, PASSING), True),
        ((PASSING, FEEDING), True),
        ((DRAINING, FEEDING), True),
    ],
)
def test_a_piece_runs_as_blood_is_meant_to_run(
    what: tuple[int, int], towards_the_first: bool
) -> None:
    """Towards a draining place, else away from a feeding place, else as it was made:
    from the old end of the tip to the new one."""
    bed = one_tip(what)
    made_a, made_b = [0, 2, 3, 4, 5, 6, 7, 8, 9], [2, 3, 4, 5, 6, 7, 8, 9, 1]
    if towards_the_first:
        assert (bed.a.tolist(), bed.b.tolist()) == (made_b, made_a)
    else:
        assert (bed.a.tolist(), bed.b.tolist()) == (made_a, made_b)
    # which way a piece runs changes nothing else of it
    as_made = one_tip((PASSING, PASSING))
    for name in ("x", "y", "radius", "name", "strand", "role"):
        np.testing.assert_array_equal(getattr(bed, name), getattr(as_made, name))
    assert np.isinf(as_made.way_out).all() and (as_made.lean == 0.0).all()


def test_a_piece_on_both_ways_runs_towards_the_draining_place() -> None:
    """Where the two rules of the direction disagree the first decides. A vessel that
    leaves a feeding place away from a draining place beside it lies on the ways to the
    one and from the other: it runs towards the draining place, and so towards the
    place that feeds it."""
    beside = (FROM[0] - 0.01, FROM[1])
    laid = table(a=[0], b=[2], radius=[0.004], kind=[VEIN], role=[VENULE], pathway=[-1])
    places = places_at(
        [FROM, TO, beside],
        [FEEDING, PASSING, DRAINING],
        links=laid,
        tips=table(place=[0], angle=[0.0], free=[0], arm=[0], attribute=[-1]),
    )
    bed = a_bed(1, SMALL, places, length=no_bed, params=STRAIGHT)
    # the vessel that was laid, then the nine pieces of the tip against the way they
    # were made
    assert bed.a.tolist() == [0, 3, 4, 5, 6, 7, 8, 9, 10, 1]
    assert bed.b.tolist() == [2, 0, 3, 4, 5, 6, 7, 8, 9, 10]
    # the way to the draining place is 10 um longer than the way from the feeding one
    lean = np.full(11, 0.01)
    lean[2] = -0.01
    np.testing.assert_allclose(bed.lean, lean, rtol=0, atol=1e-12)
    assert bed.way_out[2] == 1e-9 and bed.way_out[1] == pytest.approx(0.11, abs=1e-8)
    # a place is the end of a strand whatever stands on it: the vessel that was laid to
    # the feeding place and the vessel of the tip that leaves it are two strands, each
    # named by the least of its own pieces
    assert pieces_at(bed)[0] == 2 and bed.strand[0] == bed.name[0]
    assert (bed.strand[1:] == bed.name[1:].min()).all()


@pytest.mark.parametrize(
    "widest_venous, roles",
    [(1.75, [ARTERIOLE] + [VENULE] * 8), (1.3, [ARTERIOLE] * 8 + [VENULE])],
)
def test_a_piece_wide_from_both_sides_is_an_arteriole_where_that_side_is_no_narrower(
    widest_venous: float, roles: list[int]
) -> None:
    """On one vessel of nine pieces from a feeding to a draining place, where a vessel
    gathers from 10 um of vessel: piece k of 0 to 8 gathers from k + 1 nodes and hands
    on to 9 - k. Its factor is the larger of the two, (k + 1)^0.4 up to the widest of a
    venule and (9 - k)^0.4 up to 1.3. It is an arteriole where the factor of the
    feeding side is at least 0.98 of ``a1`` and no smaller than that of the draining
    side, else a venule where that of the draining side is as large. With venules that
    widen to 1.3 and no further, the two sides are equal on seven pieces."""
    places = places_at(
        [FROM, TO],
        [FEEDING, DRAINING],
        tips=table(place=[0], angle=[0.0], free=[0], arm=[0], attribute=[-1]),
    )
    params = dict(STRAIGHT, gather=0.01, widest_venous=widest_venous)
    bed = a_bed(1, SMALL, places, length=no_bed, params=params)
    piece = np.arange(9)
    draining = np.clip((piece + 1.0) ** 0.4, 1.0, widest_venous)
    feeding = np.clip((9.0 - piece) ** 0.4, 1.0, 1.3)
    np.testing.assert_allclose(bed.factor, np.maximum(draining, feeding), rtol=1e-12)
    assert bed.role.tolist() == roles
    assert bed.kind.tolist() == [ARTERY if role == ARTERIOLE else VEIN for role in roles]
    # every piece is on a way to the draining place and runs towards it
    assert (bed.a.tolist(), bed.b.tolist()) == (
        [0, 2, 3, 4, 5, 6, 7, 8, 9],
        [2, 3, 4, 5, 6, 7, 8, 9, 1],
    )


def test_a_place_that_is_a_node_of_the_field_gets_no_depth_from_the_bed() -> None:
    """The bed gives depth and waviness to the nodes that it made, places among them;
    a place that stood in the graph of the field before keeps what it has there. The
    depth is asked for the new nodes and no others."""
    asked: list[np.ndarray] = []

    def depth(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        asked.append(np.c_[x, y])
        return 0.04 + 0.1 * (np.asarray(x) - FROM[0])

    def warp(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        asked.append(np.c_[x, y])
        return 0.2 + (np.asarray(x) - FROM[0])

    bed = one_tip(node=[41, -1], depth=depth, warp=warp)
    assert np.isnan(bed.depth[0]) and np.isnan(bed.warp[0])
    np.testing.assert_allclose(bed.depth[1:], 0.04 + 0.1 * (bed.x[1:] - FROM[0]), rtol=1e-15)
    np.testing.assert_allclose(bed.warp[1:], 0.2 + (bed.x[1:] - FROM[0]), rtol=1e-15)
    assert len(asked) == 2
    for points in asked:
        np.testing.assert_array_equal(points, np.c_[bed.x[1:], bed.y[1:]])
    # of the depth nothing else follows: the same vessel
    np.testing.assert_array_equal(bed.radius, one_tip().radius)


def test_the_depth_of_a_node_can_be_a_rule_on_the_graph_of_the_bed() -> None:
    """``node_depth`` is given the graph as the bed has it when its strands are found:
    all its nodes, its pieces as they were made, the strand of every piece and the name
    of every strand, the two ends of every strand, and the nodes that are held."""
    given: list[tuple[np.ndarray, ...]] = []

    def node_depth(*graph: np.ndarray) -> np.ndarray:
        given.append(graph)
        x, y, a, b, strand, strand_name, end_a, end_b, held = graph
        return 0.06 + 0.001 * np.arange(len(x))

    def never(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        raise AssertionError("the depth by the place is not asked for")

    bed = one_tip((DRAINING, PASSING), node=[-1, 7], node_depth=node_depth, depth=never)
    assert len(given) == 1
    x, y, a, b, strand, strand_name, end_a, end_b, held = given[0]
    np.testing.assert_array_equal(np.c_[x, y], np.c_[bed.x, bed.y])
    # as the pieces were made, and not as blood runs through them
    assert (a.tolist(), b.tolist()) == (
        [0, 2, 3, 4, 5, 6, 7, 8, 9],
        [2, 3, 4, 5, 6, 7, 8, 9, 1],
    )
    assert (bed.a.tolist(), bed.b.tolist()) == (b.tolist(), a.tolist())
    assert strand.tolist() == [0] * 9 and strand_name.tolist() == [bed.name.min()]
    assert (end_a.tolist(), end_b.tolist()) == ([0], [1]) or (end_a[0], end_b[0]) == (1, 0)
    assert held.tolist() == [True, True] + [False] * 8
    assert np.isnan(bed.depth[1]) and bed.depth[0] == 0.06
    np.testing.assert_array_equal(bed.depth[2:], 0.06 + 0.001 * np.arange(2, 10))


def test_two_tips_that_make_the_same_steps_make_one_vessel() -> None:
    """Nodes that agree to 1e-7 mm are one node, the first made; of two pieces between
    the same two nodes the first stays, and a piece from a node to itself goes: two tips
    that leave a place the same way make their steps twice, and one of them fuses with
    the end of the other where it stands."""
    once, twice = one_tip(), one_tip(tips=2)
    assert twice.counts["tips"] == 2 and twice.counts["fused"] == 2
    assert twice.counts["pieces_grown"] > 9 == twice.counts["pieces_kept"]
    for name in ("x", "y", "a", "b", "radius", "role", "name", "strand", "way_out"):
        np.testing.assert_array_equal(getattr(twice, name), getattr(once, name))


def test_of_two_places_at_one_point_the_first_is_the_node() -> None:
    """And no piece comes to the second: what was laid to it is a vessel of the first,
    and no longer what its place gave it. One point is what agrees when it is rounded
    to 1e-7 mm: a place 4e-8 mm beside another is the same node, and one 2e-6 mm
    beside it a node of its own."""
    spot = (-0.25, 0.85)
    beside, apart = (spot[0] + 4e-8, spot[1]), (spot[0] + 2e-6, spot[1])
    laid = table(a=[0, 1, 1, 0], b=[2, 3, 4, 5], radius=[0.009, 0.008, 0.007, 0.006])
    laid["kind"], laid["role"], laid["pathway"] = VEIN, 6, [5, 6, 7, 8]
    places = places_at([FROM, TO, spot, spot, beside, apart], [PASSING] * 6, links=laid)
    bed = a_bed(1, SMALL, places, length=no_bed)
    assert bed.place_node.tolist() == [0, 1, 2, -1, -1, 3] and len(bed.x) == 4
    # the two vessels that were laid to the second and to the third place at the point
    # are one vessel of the first, and what was laid to the place beside it is itself
    assert (bed.a.tolist(), bed.b.tolist()) == ([0, 1, 0], [2, 2, 3])
    assert bed.role.tolist() == [6, OF_A_BED, 6] and bed.pathway.tolist() == [5, -1, 8]
    assert bed.radius[0] == 0.009 and bed.radius[1] < 0.005 and bed.radius[2] == 0.006


################################
# Vessels laid between places  #
################################

HUB = (-0.2, 0.8)
SPACING = 0.0097


def a_fan(chains: int, links_of: int = 32) -> tuple[np.ndarray, pd.DataFrame]:
    """Places on ``chains`` rays about a hub, 9.7 um apart, with a vessel laid from
    each to the next one inward, and one place more beside the hub with a vessel laid
    to it from the hub: the points (the hub, the place beside it, then ray after ray
    outward) and the vessels (from the hub outward first, then ray after ray)."""
    points, a, b = (
        [HUB, (HUB[0] + SPACING * np.cos(0.5), HUB[1] + SPACING * np.sin(0.5))],
        [0],
        [1],
    )
    for chain in range(chains):
        turn = 0.5 + 2.0 * np.pi * (chain + 0.5) / chains
        for k in range(1, links_of + 1):
            points.append(
                (HUB[0] + SPACING * k * np.cos(turn), HUB[1] + SPACING * k * np.sin(turn))
            )
            a.append(len(points) - 1)
            b.append(0 if k == 1 else len(points) - 2)
    count = len(a)
    laid = table(a=a, b=b, radius=np.full(count, 0.004) + 1e-5 * np.arange(count))
    laid["kind"], laid["role"], laid["pathway"] = VEIN, 6, np.arange(count) % 7 - 1
    return np.array(points), laid


@pytest.mark.parametrize(
    "what, widest, gather, at_the_hub",
    [
        (DRAINING, 1.75, 0.8, (175 / 80) ** 0.4),
        (DRAINING, 1.75, 0.2, 1.75),
        (FEEDING, 1.3, 0.8, 1.3),
        (FEEDING, 1.3, 1.6, (175 / 160) ** 0.4),
    ],
)
def test_a_vessel_gathers_from_the_nodes_whose_way_passes_through_it(
    what: int, widest: float, gather: float, at_the_hub: float
) -> None:
    """Counted by hand on six rays of laid vessels that meet at a hub, from which one
    vessel leads to the place where the blood leaves, or enters: a node whose way is
    longer than 0.30 mm has none; the vessel at the hub gathers from 175 nodes, and one
    on a ray from the nodes beyond it. It is wider by that number over the nodes of
    ``gather`` mm of vessel, 10 um apart, to the power 0.4, from 1 up to the widest."""
    points, laid = a_fan(6)
    kinds = np.full(len(points), PASSING)
    kinds[1] = what
    bed = a_bed(
        1,
        SMALL,
        places_at(points, kinds, links=laid),
        length=no_bed,
        params=dict(bed_params.PARAMS, gather=gather),
    )
    # every place is a node and every vessel a piece, in the order in which they were given
    np.testing.assert_array_equal(np.c_[bed.x, bed.y], points)
    assert bed.of_place.all() and bed.place_node.tolist() == list(range(len(points)))
    assert len(bed.a) == len(laid) == 1 + 6 * 32
    # a vessel that was laid keeps what its place gave it, whatever it gathers
    np.testing.assert_array_equal(bed.radius, laid["radius"])
    np.testing.assert_array_equal(bed.role, laid["role"])
    np.testing.assert_array_equal(bed.kind, laid["kind"])
    np.testing.assert_array_equal(bed.pathway, laid["pathway"])

    place_on_ray = np.r_[0, 0, np.tile(np.arange(1, 33), 6)]
    way = SPACING * (place_on_ray + 1) + 1e-9
    way[1] = 1e-9
    within = way <= 0.30 + 1e-6
    assert within.sum() == 2 + 6 * 29
    if what == DRAINING:
        np.testing.assert_allclose(bed.way_out[within], way[within], rtol=0, atol=1e-12)
        assert np.isinf(bed.way_out[~within]).all()
    else:
        assert np.isinf(bed.way_out).all()
    through = np.where(within, 30 - place_on_ray, 0)
    through[0] = 1 + 6 * 29
    piece_on_ray = np.r_[0, np.tile(np.arange(1, 33), 6)]
    counted = np.r_[through[0], through[2:]]
    expected = np.clip((counted / (gather / 0.010)) ** 0.4, 1.0, widest)
    expected[piece_on_ray > 29] = 1.0
    np.testing.assert_allclose(bed.factor, expected, rtol=1e-12)
    assert bed.factor[0] == pytest.approx(at_the_hub, rel=1e-12)
    # towards the place where blood leaves, away from the one where it enters; beyond
    # the reach of a way as the vessel was laid
    on_way = piece_on_ray <= 29
    inward = (bed.a == laid["a"]) & (bed.b == laid["b"])
    outward = (bed.a == laid["b"]) & (bed.b == laid["a"])
    np.testing.assert_array_equal(inward, ~on_way | (what == DRAINING))
    np.testing.assert_array_equal(outward, on_way & (what == FEEDING))


def test_of_the_vessels_laid_between_the_same_two_places_the_first_stays() -> None:
    """One piece between two places, as the first vessel was laid and with what its
    place gave the first: on a row of 64 places with three vessels laid from each to
    the next, the third of them the other way round."""
    row = np.c_[FROM[0] + SPACING * np.arange(64), np.full(64, FROM[1])]
    near, far = np.arange(63), np.arange(1, 64)
    laid = table(a=np.r_[near, near, far], b=np.r_[far, far, near])
    laid["radius"] = np.repeat([0.004, 0.005, 0.006], 63) + 1e-6 * np.tile(near, 3)
    laid["kind"] = np.repeat([VEIN, ARTERY, CAPILLARY], 63)
    laid["role"] = np.repeat([6, ARTERIOLE, OF_A_BED], 63)
    laid["pathway"] = np.arange(189)
    bed = a_bed(1, SMALL, places_at(row, [PASSING] * 64, links=laid), length=no_bed)
    assert bed.counts["pieces_grown"] == 189 and len(bed.a) == 63
    np.testing.assert_array_equal(np.c_[bed.a, bed.b], np.c_[near, far])
    np.testing.assert_array_equal(bed.radius, laid["radius"][:63])
    assert (bed.kind == VEIN).all() and (bed.role == 6).all()
    np.testing.assert_array_equal(bed.pathway, near)


def test_a_vessel_between_places_stays_where_everything_about_it_regresses() -> None:
    """A blind end regresses to its junction and a mesh that is too small loses its
    longest side, but a vessel that was laid between places stays. A chain of laid
    vessels that ends blind stays whole. And of a triangle of 200 um^2 between three
    places, each of them a junction of three strands, the side that was laid stays
    although it is the longest, 30 um, and one of the two sides that grew goes, 20 um
    each."""
    chain = np.c_[FROM[0] + 0.01 * np.arange(5), np.full(5, FROM[1])]
    laid = table(a=[0, 1, 2, 3], b=[1, 2, 3, 4], radius=np.full(4, 0.003))
    laid["kind"], laid["role"], laid["pathway"] = CAPILLARY, RING, -1
    bed = a_bed(1, SMALL, places_at(chain, [PASSING] * 5, links=laid), length=no_bed)
    assert len(bed.a) == 4 and bed.place_node.tolist() == list(range(5))
    np.testing.assert_array_equal(np.c_[bed.a, bed.b], laid[["a", "b"]])
    assert (bed.role == RING).all() and (bed.radius == 0.003).all()

    turn = np.arccos(0.75)
    up = 0.02 * np.sin(turn)
    for k in range(1, 5):
        x0, y0 = -0.6 + 0.11 * k, 0.5 + 0.017 * k
        corners = [(x0, y0), (x0 + 0.03, y0), (x0 + 0.015, y0 + up)]
        beside = [(x0 - 0.02, y0), (x0 + 0.05, y0), (x0 + 0.015, y0 + up + 0.02)]
        laid = table(a=[0, 0, 1, 2], b=[1, 3, 4, 5], radius=[0.0031, 0.003, 0.003, 0.003])
        laid["kind"], laid["role"], laid["pathway"] = CAPILLARY, RING, -1
        tips = table(place=[0, 1], angle=[turn, np.pi - turn], free=0, arm=0, attribute=-1)
        places = places_at(corners + beside, [PASSING] * 6, links=laid, tips=tips)
        bed = a_bed(1, SMALL, places, length=no_bed, params=STRAIGHT)
        # each of the two tips makes a step and fuses with the third corner
        assert bed.counts["pieces_grown"] == 8 and bed.counts["pieces_kept"] == 6
        assert (bed.a[:4].tolist(), bed.b[:4].tolist()) == ([0, 0, 1, 2], [1, 3, 4, 5])
        assert bed.radius[0] == 0.0031 and (bed.role[:4] == RING).all()
        assert (bed.role[4:] == OF_A_BED).all() and bed.b[5] == 2 and len(bed.x) == 7


def test_a_way_just_beyond_the_reach_is_a_way_that_no_vessel_gathers_from() -> None:
    """A way is looked for as far as 1e-6 mm beyond ``gather_reach`` and counted as far
    as the reach: a node whose way is longer than 0.30 mm by less than that has a way,
    and its vessel runs as the blood does, but it is none of the nodes that a vessel
    gathers from. On a chain of vessels laid outward from the place where blood
    leaves, with nodes 10 um apart as far as 0.29 mm, one at 0.3000004 mm and one at
    0.31 mm; a vessel gathers from 50 um of vessel."""
    start = (-0.5, 0.8)
    along = np.r_[0.0, 0.01 * np.arange(1, 30), 0.3000004, 0.31]
    points = np.c_[start[0] + along, np.full(32, start[1])]
    laid = table(a=np.arange(31), b=np.arange(1, 32), radius=np.full(31, 0.003))
    laid["kind"], laid["role"], laid["pathway"] = CAPILLARY, OF_A_BED, -1
    bed = a_bed(
        1,
        SMALL,
        places_at(points, [DRAINING] + [PASSING] * 31, links=laid),
        length=no_bed,
        params=dict(bed_params.PARAMS, gather=0.05),
    )
    np.testing.assert_allclose(bed.way_out[:31], along[:31] + 1e-9, rtol=0, atol=1e-12)
    assert bed.way_out[30] > 0.30 and np.isinf(bed.way_out[31])
    # the vessel between the nodes k and k + 1 gathers from the nodes k + 1 to 29
    gathers_from = np.r_[29 - np.arange(29), 0, 0]
    wider = np.clip((gathers_from / 5.0) ** 0.4, 1.0, 1.75)
    wider[29:] = 1.0
    np.testing.assert_allclose(bed.factor, wider, rtol=1e-12)
    assert bed.factor[0] == 1.75 and len(np.unique(bed.factor)) > 15
    # towards the place on a way, and as it was laid beyond every way
    assert (bed.a.tolist(), bed.b.tolist()) == (
        list(range(1, 31)) + [30],
        list(range(0, 30)) + [31],
    )


def a_mesh_of_two_strands(
    x0: float, y0: float, apart: float = 0.03, turn: float = 0.5, **rules: Any
) -> tuple[beds.Bed, dict[int, tuple]]:
    """What is left where two tips leave a place to either side of the line to another
    place and fuse with it when their filopodia reach it: two strands of one length
    about a mesh. With the places 30 um apart and tips that turn 0.5 radians from the
    line, each tip makes one step, and the mesh has 144 um^2. A vessel is laid from
    each of the two places, so that both are junctions of three strands. With the
    bed, the first corner of the upper (+1) and of the lower (-1) strand."""
    spots = [(x0, y0), (x0 + apart, y0), (x0 - 0.02, y0), (x0 + apart + 0.02, y0)]
    laid = table(a=[0, 1], b=[2, 3], radius=[0.003, 0.003], kind=CAPILLARY, role=OF_A_BED)
    laid["pathway"] = -1
    tips = table(place=[0, 0], angle=[turn, -turn], free=0, arm=0, attribute=-1)
    places = places_at(spots, [PASSING] * 4, links=laid, tips=tips)
    bed = a_bed(1, SMALL, places, length=no_bed, params=dict(STRAIGHT, **rules))
    across, up = 0.01 * np.cos(turn), 0.01 * np.sin(turn)
    return bed, {+1: (x0 + across, y0 + up), -1: (x0 + across, y0 - up)}


def test_of_two_equal_strands_about_a_small_mesh_that_of_the_least_rank_goes() -> None:
    """A mesh that is too small loses its longest side, and of two sides of one length
    the one of the least rank. The rank of a piece is a hash, under the key of its bed,
    of the 1 um cell of its middle, and that of a strand the least of its pieces. On
    twelve meshes of two strands each, at places that give the least rank to the upper
    strand and at places that give it to the lower one."""
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], 1)
    stayed = []
    for k in range(12):
        x0, y0 = -0.6 + 0.07 * k, 0.5 + 0.013 * k
        bed, corner = a_mesh_of_two_strands(x0, y0)
        least = {}
        for side, (x, y) in corner.items():
            middle_x = np.array([0.5 * (x0 + x), 0.5 * (x0 + 0.03 + x)])
            middle_y = np.full(2, 0.5 * (y0 + y))
            cells = tissue.cell_names(middle_x, middle_y)
            least[side] = tissue.hash01(key, tissue.STREAMS["rank"], *cells).min()
        stays = max(least, key=least.get)
        assert bed.counts["pieces_grown"] == 6 and bed.counts["pieces_kept"] == 4
        assert len(bed.x) == 5 and not bed.of_place[4]
        np.testing.assert_allclose([bed.x[4], bed.y[4]], corner[stays], rtol=0, atol=1e-12)
        stayed.append(stays)
    assert 3 <= stayed.count(+1) <= 9


def test_a_mesh_that_is_large_enough_keeps_its_sides() -> None:
    """Too small is below ``tiny``, 600 um^2. Two tips that turn 8 degrees from the
    line to a place 97.2 um on make eight steps each before they fuse with it: both
    strands about the mesh of 1082 um^2 stay, and one of them goes where ``tiny`` is
    twice what it is."""
    turn, apart = np.deg2rad(8.0), 0.0972
    assert apart * 0.08 * np.sin(turn) == pytest.approx(1.082e-3, rel=1e-3)
    whole, _ = a_mesh_of_two_strands(-0.62, 0.517, apart, turn)
    assert whole.counts["fused"] == 2 and whole.counts["pieces_grown"] == 20
    assert whole.counts["pieces_kept"] == 20 and len(whole.x) == 20
    assert pieces_at(whole).tolist() == [3, 3, 1, 1] + [2] * 16
    less, _ = a_mesh_of_two_strands(-0.62, 0.517, apart, turn, tiny=1.2e-3)
    assert less.counts["pieces_grown"] == 20 and less.counts["pieces_kept"] == 11


#########################################
# What stands before the first round    #
#########################################

HERE = (-0.5, 0.1, 0.5, 1.1)
HOLE_HERE = ((-0.2, 0.8), 0.08, 0.03)


def a_slope(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A length asked for that rises across a box from where no bed stands."""
    return 2.0 + 60.0 * (np.asarray(x) - HERE[0]) + 0.0 * np.asarray(y)


def a_swirl(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """An axis whose direction and coherence change from place to place."""
    x, y = np.asarray(x), np.asarray(y)
    angle = 0.6 * np.sin(4.0 * x) + 0.4 * np.cos(3.0 * y)
    return np.cos(angle), np.sin(angle), np.clip(0.5 + 0.4 * np.sin(5.0 * x + 2.0 * y), 0, 1)


def standing_before(
    bed: int, places: beds.Places, **changed: Any
) -> tuple[dict, dict, dict | None, dict]:
    """What a bed is grown from on the tissue of these tests (a slope of the length
    asked for, a disc that may not be entered, an axis that changes), as growth is
    given it, with the rules that were read: those of the bed, with the parameters of
    ``changed`` in their place."""
    params = bed_params.PARAMS | changed
    of_bed = beds.rules(params, bed)
    read = beds._bed_rules(of_bed, params)
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], bed)
    stream = tissue.STREAMS[f"seeds_{bed}"]
    fixed, tips, second = beds._before_the_first_round(
        key,
        stream,
        HERE,
        read,
        PLATEAU[bed],
        a_slope,
        disc(*HOLE_HERE),
        a_swirl,
        beds._standing_places(places),
    )
    return fixed, tips, second, of_bed


def some_places() -> beds.Places:
    """Six places on the tissue of these tests, the last where another stands, with
    tips of their own and a vessel between two of them."""
    xy = [(-0.3, 0.4), (-0.1, 0.5), (-0.2, 0.9), (-0.4, 1.0), (-0.05, 0.95), (-0.3, 0.4)]
    return places_at(
        xy,
        [FEEDING, DRAINING, PASSING, PASSING, DRAINING, FEEDING],
        port=[True, False, True, False, False, False],
        tips=table(
            place=[1, 0, 1, 4, 1, 0],
            angle=[0.1, 1.2, 2.3, 3.4, 4.5, 5.6],
            free=[0, 2, 0, 0, 4, 0],
            arm=[0, 0, 8, 0, 0, 3],
            attribute=[-1, -1, 0, -1, -1, 0],
        ),
        arms=table(radius=[0.004], kind=[VEIN], role=[VENULE], pathway=[3]),
        links=table(a=[2], b=[3], radius=[0.005], kind=[VEIN], role=[6], pathway=[9]),
    )


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_the_seeds_of_a_bed_are_the_candidates_where_the_bed_stands(bed: int) -> None:
    """Growth is driven for the length that is asked, as a share of the plateau, to
    the power one over ``response``, times ``drive``; candidates are asked for by
    ``seed_c`` times the square of that. A candidate is a seed where the barrier is
    below 0.3, the length asked is at least ``least_length`` and no place is nearer
    than 16 um. The fixed nodes are the places and then the seeds."""
    places = some_places()
    # (with the least length of the defaults, 3 mm per mm^2, hardly a candidate stands
    # where the bed does not: here a bed stands on 26)
    fixed, _, _, rule = standing_before(bed, places, least_length=26.0)
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], bed)
    stream = tissue.STREAMS[f"seeds_{bed}"]

    def asked_for(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        share = np.maximum(a_slope(x, y), 1e-6) / PLATEAU[bed]
        driven = rule["drive"] * PLATEAU[bed] * share ** (1.0 / rule["response"])
        return rule["seed_c"] * driven**2

    found = beds.seeds(key, stream, HERE, 0.020, asked_for, 0.45)
    x, y = found["x"], found["y"]
    in_margin = disc(*HOLE_HERE)(x, y)[0]
    to_places = np.hypot(x[:, None] - places.xy[:, 0], y[:, None] - places.xy[:, 1])
    stands = a_slope(x, y) >= 26.0
    seed = (in_margin < 0.3) & stands & (to_places.min(axis=1) >= 0.016)
    assert 8 < seed.sum() < len(x) and not stands.all()
    np.testing.assert_array_equal(fixed["x"], np.r_[places.xy[:, 0], x[seed]])
    np.testing.assert_array_equal(fixed["y"], np.r_[places.xy[:, 1], y[seed]])
    np.testing.assert_array_equal(
        fixed["port"], np.r_[places.port, np.zeros(seed.sum(), bool)]
    )
    assert (fixed["a"].tolist(), fixed["b"].tolist()) == ([2], [3])


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_the_seeds_of_a_bed_are_asked_with_the_greatest_gap_of_its_rules(bed: int) -> None:
    """A bed hands the greatest gap of its rules to the clash of its seed candidates:
    its seeds are those of ``seeds`` with that gap, sorted out as a bed sorts them out.
    With 0 no gap is held; with the default nothing is held on this tissue, where no
    candidate comes to it; and with a gap of 0.02 mm, below that of every candidate
    where the bed stands, more seeds stand. The greatest gap is a rule of the seeds
    alone: the places of the second wave and the distances within which they want a
    vessel, which lie above 0.02 mm here, are the same for the three gaps."""
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], bed)
    stream = tissue.STREAMS[f"seeds_{bed}"]
    seeds_with = {}
    second_with = {}
    for greatest in (0.0, bed_params.PARAMS["greatest_gap"], 0.02):
        standing, _, second, rule = standing_before(
            bed, beds.Places(), least_length=26.0, greatest_gap=greatest
        )
        assert rule["greatest_gap"] == greatest and second is not None
        second_with[greatest] = second

        def asked_for(x: np.ndarray, y: np.ndarray) -> np.ndarray:
            share = np.maximum(a_slope(x, y), 1e-6) / PLATEAU[bed]
            driven = rule["drive"] * PLATEAU[bed] * share ** (1.0 / rule["response"])
            return rule["seed_c"] * driven**2

        found = beds.seeds(key, stream, HERE, 0.020, asked_for, 0.45, greatest_gap=greatest)
        x, y = found["x"], found["y"]
        seed = (disc(*HOLE_HERE)(x, y)[0] < 0.3) & (a_slope(x, y) >= 26.0)
        np.testing.assert_array_equal(standing["x"], x[seed])
        np.testing.assert_array_equal(standing["y"], y[seed])
        seeds_with[greatest] = set(zip(standing["x"].tolist(), standing["y"].tolist()))
    assert bed_params.PARAMS["greatest_gap"] == 0.5
    assert seeds_with[0.0] == seeds_with[0.5]
    assert seeds_with[0.0] < seeds_with[0.02] and len(seeds_with[0.0]) > 8
    for greatest in (0.5, 0.02):
        for name in ("x", "y", "far", "rank"):
            np.testing.assert_array_equal(
                second_with[greatest][name],
                second_with[0.0][name],
                err_msg=f"{name} {greatest}",
            )
    assert len(second_with[0.0]["x"]) > 100 and second_with[0.0]["far"].min() > 0.02


def test_no_seed_stands_on_a_place() -> None:
    """A candidate that lies within 16 um of a place is no seed, one that lies farther
    is: shown on a place that is put where a seed would stand, and beside it."""
    fixed, _, _, _ = standing_before(1, beds.Places())
    seed = np.array([fixed["x"][40], fixed["y"][40]])
    for apart, stands in ((0.0, False), (0.0159, False), (0.0161, True)):
        there, _, _, _ = standing_before(1, places_at([seed + (apart, 0.0)], [PASSING]))
        is_seed = (there["x"][1:] == seed[0]) & (there["y"][1:] == seed[1])
        assert is_seed.any() == stands, apart
        assert len(there["x"]) - 1 == len(fixed["x"]) - (not stands)


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_the_seeds_of_a_grown_bed_are_the_candidates_of_its_own_stream(bed: int) -> None:
    """Every bed of an eye has seeds of its own: those of ``grow_bed`` are the
    candidates of the stream of the bed, under the key of the bed. And where the bed
    stands, a candidate in the margin of what may not be entered is a seed as long as
    it lies less than 0.3 deep in it."""
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], bed)
    stream = tissue.STREAMS[f"seeds_{bed}"]
    in_the_way = disc((0.0, 0.6), 0.1, 0.2)
    grown = a_bed(bed, WIDE, barrier=in_the_way, length=uniform(40.0))
    drive, response, seed_c = (
        BY_BED[name][bed - 1] for name in ("drive", "response", "seed_c")
    )
    driven = drive * PLATEAU[bed] * (40.0 / PLATEAU[bed]) ** (1.0 / response)
    found = beds.seeds(key, stream, WIDE, 0.020, uniform(seed_c * driven**2), HARD)
    in_margin = in_the_way(found["x"], found["y"])[0]
    is_node = np.isin(found["x"], grown.x) & np.isin(found["y"], grown.y)
    shallow, deep = (in_margin > 0) & (in_margin < 0.3), (in_margin >= 0.3) & (in_margin < 1)
    assert shallow.sum() > 10 and deep.sum() > 10
    assert is_node[shallow].mean() > 0.8 and not is_node[deep].any()
    assert grown.counts["seeds"] == (in_margin < 0.3).sum()


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_a_seed_sends_a_tip_each_way_along_its_heading_and_some_a_third(bed: int) -> None:
    """The heading of a seed is the axis of its place, turned by a hashed normal number
    times ``seed_dev_deg``, less where the axis is coherent. A share ``third`` of the
    seeds send a third tip, at an angle between the two of ``third_angle_deg`` to the
    left or to the right; it is born across the axis. A tip is named by the cell of
    its seed and its number, 10 for the first."""
    fixed, tips, _, rule = standing_before(bed, beds.Places())
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], bed)
    stream = tissue.STREAMS[f"seeds_{bed}"]
    x, y = fixed["x"], fixed["y"]
    count = len(x)
    i, j = np.floor(x / 0.020).astype(np.int64), np.floor(y / 0.020).astype(np.int64)
    axis_x, axis_y, coherence = a_swirl(x, y)
    spread = np.deg2rad(rule["seed_dev_deg"]) * (1.0 - 0.5 * coherence)
    heading = np.arctan2(axis_y, axis_x) + spread * tissue.hash_normal(key, stream, i, j, 5)
    third = tissue.hash01(key, stream, i, j, 6) < rule["third"]
    assert 0.5 * rule["third"] < third.mean() < 1.6 * rule["third"]
    least, most = rule["third_angle_deg"]
    side = np.where(tissue.hash01(key, stream, i, j, 7) < 0.5, 1.0, -1.0)
    across = np.deg2rad(least + (most - least) * tissue.hash01(key, stream, i, j, 8))
    angle = np.r_[heading, heading + np.pi, (heading + side * across)[third]]
    seed = np.r_[np.arange(count), np.arange(count), np.flatnonzero(third)]
    number = np.r_[np.full(count, 10), np.full(count, 11), np.full(third.sum(), 12)]

    assert len(tips["node"]) == 2 * count + third.sum()
    np.testing.assert_array_equal(tips["node"], seed)
    np.testing.assert_allclose(tips["hx"], np.cos(angle), rtol=0, atol=1e-13)
    np.testing.assert_allclose(tips["hy"], np.sin(angle), rtol=0, atol=1e-13)
    np.testing.assert_array_equal(
        tips["name"], tissue.hash_u64(key, stream, i[seed], j[seed], number)
    )
    np.testing.assert_array_equal(tips["across"], number == 12)
    assert not tips["free"].any() and not tips["arm"].any()
    assert tips["name"].dtype == np.uint64 and len(np.unique(tips["name"])) == len(seed)
    # to either side of the heading, in the range of the bed
    assert 0.2 < (side[third] > 0).mean() < 0.8
    assert np.all((np.deg2rad(least) <= across) & (across <= np.deg2rad(most)))


def test_the_tips_of_the_places_follow_those_of_the_seeds() -> None:
    """In the order in which they are given: each leaves its place along its angle,
    with its free steps and its steps as an arm, is not born across the axis, and is
    named by the 1 um cell of its place and its number among the tips of that place."""
    places = some_places()
    fixed, tips, _, _ = standing_before(1, places)
    without, of_seeds, _, _ = standing_before(1, beds.Places())
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], 1)
    first = len(tips["node"]) - 6
    # the tips of the seeds come first, as they are without a place
    assert first > 100 and set(tips["node"][:first]) == set(range(6, len(fixed["x"])))
    np.testing.assert_array_equal(tips["name"][:first], of_seeds["name"])
    np.testing.assert_array_equal(fixed["x"][6:], without["x"])
    given = places.tips
    np.testing.assert_array_equal(tips["node"][first:], given["place"])
    np.testing.assert_allclose(tips["hx"][first:], np.cos(given["angle"]), rtol=1e-15)
    np.testing.assert_allclose(tips["hy"][first:], np.sin(given["angle"]), rtol=1e-15)
    np.testing.assert_array_equal(tips["free"][first:], given["free"])
    np.testing.assert_array_equal(tips["arm"][first:], given["arm"])
    assert not tips["across"][first:].any()
    number = np.array([0, 0, 1, 0, 2, 1])
    cell_x, cell_y = tissue.cell_names(
        places.xy[given["place"], 0], places.xy[given["place"], 1]
    )
    named = tissue.hash_u64(key, tissue.STREAMS["place"], cell_x, cell_y, number)
    np.testing.assert_array_equal(tips["name"][first:], named)
    assert len(np.unique(tips["name"])) == len(tips["name"])


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_the_places_of_the_second_wave_want_a_vessel_within_their_distance(bed: int) -> None:
    """A second lattice, where nothing is barred and the bed stands. A place heads
    along the axis, turned by a hashed normal number times ``second_dev_deg``, and
    wants a vessel within ``far`` over the length asked: over the length itself with
    ``far_even`` 0, over the root of length times plateau with 0.5."""
    _, _, second, rule = standing_before(bed, some_places())
    key = tissue.hash_u64(EYE, tissue.STREAMS["bed"], bed)
    wave = tissue.STREAMS["second_wave"]
    sites = beds.lattice_places(key, wave, HERE, 0.020)
    x, y, i, j = (sites[name] for name in ("x", "y", "i", "j"))
    stands = (disc(*HOLE_HERE)(x, y)[0] == 0.0) & (a_slope(x, y) >= 3.0)
    assert 800 < stands.sum() < len(x) - 100
    assert second is not None and set(second) == {"x", "y", "rank", "name", "hx", "hy", "far"}
    np.testing.assert_array_equal(second["x"], x[stands])
    np.testing.assert_array_equal(second["y"], y[stands])
    np.testing.assert_array_equal(second["rank"], sites["rank"][stands])
    np.testing.assert_array_equal(
        second["name"], tissue.hash_u64(key, wave, i[stands], j[stands], 9)
    )
    axis_x, axis_y, _ = a_swirl(x[stands], y[stands])
    turn = np.deg2rad(25.0) * tissue.hash_normal(key, wave, i[stands], j[stands], 5)
    heading = np.arctan2(axis_y, axis_x) + turn
    np.testing.assert_allclose(second["hx"], np.cos(heading), rtol=0, atol=1e-13)
    np.testing.assert_allclose(second["hy"], np.sin(heading), rtol=0, atol=1e-13)
    asked = a_slope(x[stands], y[stands])
    even = rule["far_even"]
    assert even == (0.0 if bed == 1 else 0.5)
    far = rule["far"] / (asked ** (1.0 - even) * PLATEAU[bed] ** even)
    np.testing.assert_allclose(second["far"], far, rtol=1e-14)
    assert second["far"].max() > 3.0 * second["far"].min() > 0.05


def test_a_bed_whose_rule_has_no_distance_has_no_second_wave() -> None:
    params = dict(bed_params.PARAMS, far=(0.0, 1.05, 1.0))
    with_one = a_bed(1, WIDE)
    without = a_bed(1, WIDE, params=params)
    assert with_one.counts["far_places"] > 3 and without.counts["far_places"] == 0
    assert without.counts["tips"] < with_one.counts["tips"]
    assert a_bed(2, WIDE, params=params).counts["far_places"] > 3


##################################
# The innermost vessels of a bed #
##################################

ABOUT = (0.0, 0.6)
EDGE = 0.2


def inner_edge(direction: np.ndarray) -> np.ndarray:
    """The radius of an inner edge about a point, as a function of the direction."""
    return EDGE + 0.01 * np.cos(3.0 * np.asarray(direction))


def edge_barrier(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Nothing enters within the inner edge; the margin before it is 10 um."""
    dx, dy = np.asarray(x) - ABOUT[0], np.asarray(y) - ABOUT[1]
    r = np.hypot(dx, dy)
    away = np.maximum(r, 1e-12)
    depth = np.clip(1.0 - (r - inner_edge(np.arctan2(dy, dx))) / 0.01, 0.0, None)
    return depth, dx / away, dy / away


def innermost_of(bed: beds.Bed) -> np.ndarray:
    """The innermost pieces of a bed about the point, by the rule: in each of 720
    directions the piece that comes nearest to the point, among the samples (ends,
    quarters and middle) that lie less than 80 um outside the edge."""
    best: dict[int, tuple[float, int]] = {}
    for piece, (a, b) in enumerate(zip(bed.a.tolist(), bed.b.tolist())):
        for share in (0.0, 0.25, 0.5, 0.75, 1.0):
            x = bed.x[a] * (1 - share) + bed.x[b] * share - ABOUT[0]
            y = bed.y[a] * (1 - share) + bed.y[b] * share - ABOUT[1]
            radius, direction = float(np.hypot(x, y)), float(np.arctan2(y, x))
            if radius < inner_edge(direction) + 0.08:
                turn = int(np.floor((direction + np.pi) / (2 * np.pi) * 720)) % 720
                if turn not in best or radius < best[turn][0]:
                    best[turn] = (radius, piece)
    marked = np.zeros(len(bed.a), bool)
    marked[[piece for _, piece in best.values()]] = True
    return marked


@pytest.mark.parametrize("bed", [1, 2])
def test_the_innermost_vessels_of_a_bed_are_marked_about_its_inner_edge(bed: int) -> None:
    """Where the point and the edge are given. A capillary of the bed that is innermost
    is of the terminal ring in the superficial bed, an innermost capillary in a deeper
    one; what is wider keeps its role. The ends of the innermost pieces are the nodes
    on the edge, which take ``ring_warp`` of the waviness where no rule is given."""
    drain = places_at(
        [(ABOUT[0] + EDGE + 0.022, ABOUT[1])],
        [DRAINING],
        tips=table(place=[0, 0], angle=[0.9, -0.9], free=0, arm=0, attribute=-1),
    )
    params = dict(bed_params.PARAMS, gather=0.2)
    given = dict(places=drain, barrier=edge_barrier, params=params)
    grown = a_bed(bed, WIDE, centre=ABOUT, inner_limit=inner_edge, **given)
    plain = a_bed(bed, WIDE, **given)
    innermost = innermost_of(grown)
    assert 60 < innermost.sum() < 0.1 * len(grown.a)
    marked = RING if bed == 1 else INNERMOST
    np.testing.assert_array_equal(grown.role == marked, innermost & (plain.role == OF_A_BED))
    wide = innermost & (plain.role != OF_A_BED)
    assert wide.any() and (grown.role[wide] == VENULE).all()
    np.testing.assert_array_equal(grown.role[~innermost], plain.role[~innermost])
    on_edge = np.zeros(len(grown.x), bool)
    on_edge[grown.a[innermost]] = on_edge[grown.b[innermost]] = True
    np.testing.assert_array_equal(grown.on_edge, on_edge)
    np.testing.assert_array_equal(grown.warp, np.where(on_edge, 0.15, 1.0))
    # they lie about the edge, all the way round, and nothing lies inside it
    from_point = np.hypot(grown.x - ABOUT[0], grown.y - ABOUT[1])
    direction = np.arctan2(grown.y - ABOUT[1], grown.x - ABOUT[0])
    assert (from_point >= inner_edge(direction) - 1e-12).all()
    assert (from_point[on_edge] < inner_edge(direction[on_edge]) + 0.08 + REACH).all()
    assert len(np.unique(np.floor(direction[on_edge] * 20 / np.pi))) > 30
    # marking them changes nothing else of the bed
    for name in ("x", "y", "a", "b", "radius", "kind", "name", "strand", "factor", "depth"):
        np.testing.assert_array_equal(getattr(grown, name), getattr(plain, name))
    assert not plain.on_edge.any() and (plain.warp == 1.0).all()
    assert not np.isin(plain.role, (RING, INNERMOST)).any()
    # with the point alone, or the edge alone, nothing is marked
    for part in (dict(centre=ABOUT), dict(inner_limit=inner_edge)):
        np.testing.assert_array_equal(a_bed(bed, WIDE, **given, **part).role, plain.role)
    # a share of the waviness that is given is taken as it is given
    shared = a_bed(
        bed,
        WIDE,
        centre=ABOUT,
        inner_limit=inner_edge,
        warp=lambda x, y: 0.3 + 0 * x,
        **given,
    )
    assert (shared.warp == 0.3).all() and shared.on_edge.sum() == on_edge.sum()


################################################
# Ends of tips that leave the plane of a bed   #
################################################


def left_their_plane(bed: beds.Bed) -> int:
    """The number of tips of a bed that neither fused nor ended in their plane: those
    that left it for the bed below, or joined the bed above."""
    counts = bed.counts
    return counts["tips"] - counts["fused"] - counts["ended"] - counts["unfused"]


def test_the_ends_of_the_tips_that_left_the_plane_are_handed_on() -> None:
    """With their headings, as far as a piece stands on them; such an end is held, so
    the vessel that leads to it does not regress, and a strand ends there. Where the
    bed below does not stand no tip leaves, and a bed without the rule hands on none."""
    below = lambda x, y: np.asarray(y) > 0.6  # noqa: E731
    bed = a_bed(1, WIDE, can_dive=below)
    dives = bed.dives
    assert len(dives) == bed.counts["left_the_plane"] > 20
    node = dives["node"].to_numpy()
    np.testing.assert_array_equal(dives["x"], bed.x[node])
    np.testing.assert_array_equal(dives["y"], bed.y[node])
    np.testing.assert_allclose(np.hypot(dives["hx"], dives["hy"]), 1.0, rtol=1e-12)
    assert (dives["y"] > 0.6).all() and not bed.of_place.any()
    count = pieces_at(bed)
    assert set(np.flatnonzero(count == 1)) <= set(node) and (count[node] == 1).sum() > 10
    strand, _, _, end_a, end_b = beds.chains(len(bed.x), bed.a, bed.b, held_nodes(bed))
    assert set(node) <= set(end_a) | set(end_b)
    assert len(a_bed(3, WIDE, can_dive=below).dives) == 0
    assert len(a_bed(1, WIDE).dives) == 0 and pieces_at(a_bed(1, WIDE)).min() == 2
    # as far as a piece stands on them: a vessel can regress from its other end as far
    # as the end of its tip, which is then no node of the bed and is not handed on.
    # Here, in a bed that is asked for 12 mm per mm^2, of one tip in 41
    sparse = a_bed(1, WIDE, length=uniform(12.0), can_dive=below)
    assert left_their_plane(sparse) > len(sparse.dives) > 20
    assert len(sparse.dives) == sparse.counts["left_the_plane"]
    node = sparse.dives["node"].to_numpy()
    np.testing.assert_array_equal(sparse.dives["x"], sparse.x[node])
    np.testing.assert_array_equal(sparse.dives["y"], sparse.y[node])
    assert (pieces_at(sparse)[node] == 1).all() and len(set(node)) == len(node)


def test_the_ends_of_the_tips_that_joined_the_bed_above_are_handed_on() -> None:
    """A tip that arrives at the inner edge of a deeper bed where a bed above is in
    reach ends there, and its end is held; elsewhere it ends and regresses. The ends
    are handed on as far as a piece stands on them."""
    rim = disc(ABOUT, EDGE, 0.045)
    above = lambda x, y: np.asarray(x) > ABOUT[0]  # noqa: E731
    bed = a_bed(3, WIDE, barrier=disc(ABOUT, EDGE - 0.03, 0.01), rim=rim, rise=above)
    rises = bed.rises
    assert len(rises) == bed.counts["joined_the_bed_above"] > 5
    node = rises["node"].to_numpy()
    np.testing.assert_array_equal(rises["x"], bed.x[node])
    np.testing.assert_array_equal(rises["y"], bed.y[node])
    assert (rises["x"] > ABOUT[0]).all()
    assert (rim(rises["x"].to_numpy(), rises["y"].to_numpy())[0] >= 0.3).all()
    count = pieces_at(bed)
    assert set(np.flatnonzero(count == 1)) <= set(node)
    # no vessel stays in the margin of the edge where no bed above is in reach
    left = (bed.x < ABOUT[0]) & (rim(bed.x, bed.y)[0] >= 0.3)
    assert (count[left] >= 2).all()
    # the vessel of one of the 19 tips that joined the bed above in the intermediate
    # bed of this tissue, asked for 30 mm per mm^2, has regressed from its other end
    other = a_bed(
        2,
        WIDE,
        length=uniform(30.0),
        barrier=disc(ABOUT, EDGE - 0.03, 0.01),
        rim=rim,
        rise=above,
    )
    assert left_their_plane(other) > len(other.rises) > 10
    assert len(other.rises) == other.counts["joined_the_bed_above"]
    node = other.rises["node"].to_numpy()
    np.testing.assert_array_equal(other.rises["x"], other.x[node])
    np.testing.assert_array_equal(other.rises["y"], other.y[node])
    assert (pieces_at(other)[node] >= 1).all() and len(set(node)) == len(node)


#######################################
# The bed of a box, and of a larger   #
#######################################

OF_A_FIELD = (-1.3, 2.5, 0.4, 4.2)
MIDDLE = (0.6, 2.3)
BY_RULE = 1.7


def by_place(bed: beds.Bed, box: tissue.Box, deeper_than: float) -> dict[tuple, tuple]:
    """The pieces of a bed that lie deeper than so far inside a box, each by the places
    of its two ends in their order, with everything else that the bed says of it."""
    xa, ya, xb, yb = bed.x[bed.a], bed.y[bed.a], bed.x[bed.b], bed.y[bed.b]
    deep = np.minimum(depth_inside(box, xa, ya), depth_inside(box, xb, yb)) > deeper_than
    says = zip(
        *(
            getattr(bed, name)[deep].tolist()
            for name in ("radius", "kind", "role", "pathway")
        ),
        *(getattr(bed, name)[deep].tolist() for name in ("factor", "name", "strand")),
        bed.lean[bed.a][deep].tolist(),
        bed.way_out[bed.b][deep].tolist(),
        np.flatnonzero(deep).tolist(),
    )
    ends = zip(xa[deep].tolist(), ya[deep].tolist(), xb[deep].tolist(), yb[deep].tolist())
    return dict(zip(ends, says))


def test_a_whole_bed_of_a_box_is_that_of_a_larger_box_deep_inside_it() -> None:
    """What stands at a place does not depend on the box that was grown: the pieces of
    a box of 3.8 mm that lie more than 1.7 mm inside it are those of a box 1.8 mm
    larger on every side, with the same ends in the same order, lumens, labels,
    factors, names and strands, to the last bit, and any two of them were made in the
    same order in both. (By rule the 24 rounds of the superficial bed read at most 1.3
    mm, a seed and the second wave 0.08 mm more, and a way 0.30 mm.) In the middle
    stand a feeding and a draining place, so that there are ways to be the same."""
    places = places_at(
        [(MIDDLE[0] - 0.08, MIDDLE[1]), (MIDDLE[0] + 0.08, MIDDLE[1] + 0.03)],
        [FEEDING, DRAINING],
        tips=table(
            place=[0, 0, 1, 1], angle=[1.0, 3.0, 0.5, 4.0], free=0, arm=0, attribute=-1
        ),
    )
    small = a_bed(1, OF_A_FIELD, places)
    large = a_bed(1, larger(OF_A_FIELD, 1.8), places)
    assert len(large.x) > 3.5 * len(small.x) > 100000
    here, there = by_place(small, OF_A_FIELD, BY_RULE), by_place(large, OF_A_FIELD, BY_RULE)
    assert len(here) > 400 and set(here) == set(there)
    order_here, order_there = [], []
    for ends, says in here.items():
        assert says[:-1] == there[ends][:-1], ends
        order_here.append(says[-1])
        order_there.append(there[ends][-1])
    assert np.array_equal(np.argsort(order_here), np.argsort(order_there))
    roles = {says[2] for says in here.values()}
    assert {ARTERIOLE, VENULE, OF_A_BED} <= roles
    # nearer the border the two do differ: the test compares where it has to
    assert by_place(small, OF_A_FIELD, 0.0).keys() != by_place(large, OF_A_FIELD, 0.0).keys()


def test_a_bed_is_the_same_bed_when_it_is_grown_again_and_however_numpy_reports() -> None:
    def everything(bed: beds.Bed) -> list[bytes]:
        arrays = [
            getattr(bed, name)
            for name in vars(bed)
            if name not in ("dives", "rises", "counts")
        ]
        tables = [bed.dives.to_numpy(), bed.rises.to_numpy()]
        return [np.asarray(values).tobytes() for values in arrays + tables] + [
            repr(bed.counts).encode()
        ]

    grown = dict(places=some_places(), length=a_slope, barrier=disc(*HOLE_HERE), axis=a_swirl)
    grown |= dict(
        centre=HOLE_HERE[0], inner_limit=lambda direction: np.full(np.shape(direction), 0.08)
    )
    with np.errstate(all="warn"):
        once = everything(a_bed(2, HERE, can_dive=everywhere, **grown))
    with np.errstate(all="raise"):
        again = everything(a_bed(2, HERE, can_dive=everywhere, **grown))
    assert once == again and len(once[0]) > 8 * 1000


def test_tissue_without_a_place_and_without_a_seed_has_no_bed() -> None:
    """A bed of nothing is nothing, and says so in every array; a bed without places
    has no node that is one."""
    for bed in (1, 2, 3):
        empty = a_bed(bed, SMALL, length=no_bed)
        assert all(len(getattr(empty, name)) == 0 for name in vars(empty) if name != "counts")
        assert set(empty.counts.values()) == {0}
        assert empty.name.dtype == np.uint64 and empty.a.dtype == np.int64
    alone = a_bed(1, WIDE)
    assert len(alone.place_node) == 0 and not alone.of_place.any() and len(alone.x) > 2000
    assert np.isinf(alone.way_out).all() and (alone.factor == 1.0).all()
    # places without a vessel and without a tip, where no bed stands: nothing comes to them
    lonely = a_bed(1, SMALL, places_at([FROM, TO], [FEEDING, DRAINING]), length=no_bed)
    assert lonely.place_node.tolist() == [-1, -1] and len(lonely.x) == 0


#################################
# Whole beds held as they are   #
#################################


def all_of_a_bed(bed: int) -> dict[str, Any]:
    """What ``grow_bed`` is given for one bed of a piece of tissue that has everything:
    a length asked for that changes, with a part where the bed does not stand; a depth
    that changes; a disc that may not be entered, with its margin, and a seam; an axis
    of changing direction and coherence; a ring of places about the disc with vessels
    laid between them, places that feed and that drain with arms of a pathway, tips
    with free steps, a place that is a node of the field, and two places at one point;
    a bed below in a part of the tissue; the disc as an inner edge about which the
    innermost vessels are marked; and, as the three beds of an eye have them, a seam
    and a share of the waviness for the superficial bed, an inner edge with a bed above
    on one side of it for the two deeper ones, and for the intermediate bed a depth
    that is a rule on its graph."""
    (cx, cy), radius = IN_THE_WAY
    turn = 2.0 * np.pi * np.arange(16) / 16
    ring = np.c_[cx + (radius + 0.008) * np.cos(turn), cy + (radius + 0.008) * np.sin(turn)]
    others = [(-0.5, 0.5), (-0.05, 0.45), (0.15, 0.9), (-0.45, 0.95), (0.2, 0.5), (-0.5, 0.5)]
    what = [PASSING] * 16 + [DRAINING, FEEDING, DRAINING, FEEDING, PASSING, DRAINING]
    laid = table(a=np.arange(16), b=(np.arange(16) + 1) % 16)
    laid["radius"] = 0.003 + 0.0001 * (np.arange(16) // 4)
    laid["kind"], laid["role"], laid["pathway"] = (
        CAPILLARY,
        RING if bed == 1 else INNERMOST,
        -1,
    )
    arms = table(radius=[0.5 * LUMEN * 1.42, 0.5 * LUMEN * 1.22], kind=[VEIN, ARTERY])
    arms["role"], arms["pathway"] = [VENULE, ARTERIOLE], [3, 2**62 + 5]
    tips = table(
        place=[16, 16, 17, 17, 17, 18, 19, 19, 20, 0, 4, 21],
        angle=[0.4, 2.5, 1.0, 3.1, 5.2, 4.0, 5.5, 0.3, 2.0, 0.1, 1.6, 4.4],
        free=[0, 0, 0, 0, 0, 0, 0, 0, 3, 1, 1, 0],
        arm=[8, 8, 8, 8, 8, 5, 8, 8, 0, 0, 0, 4],
        attribute=[0, 0, 1, 1, 1, 0, 1, 1, -1, -1, -1, -1],
    )
    places = places_at(
        np.r_[ring, others],
        what,
        port=np.r_[np.ones(16, bool), np.zeros(6, bool)] if bed == 1 else False,
        node=np.r_[np.full(16, -1), [-1, -1, -1, 30, -1, -1]],
        links=laid,
        tips=tips,
        arms=arms,
    )

    def length(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        x, y = np.asarray(x), np.asarray(y)
        asked = PLATEAU[bed] * (1.0 + 0.3 * np.sin(4.0 * x) * np.cos(3.0 * y))
        return np.where(x < TISSUE[0] + 0.08, 1.0, asked)

    def depth(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return 0.05 + 0.01 * np.sin(5.0 * np.asarray(x)) + 0.002 * np.asarray(y)

    def node_depth(*graph: np.ndarray) -> np.ndarray:
        x, y, a, b, strand, strand_name, end_a, end_b, held = graph
        of_node = np.zeros(len(x), np.int64)
        of_node[a] = of_node[b] = strand
        named = (strand_name[of_node] % np.uint64(1000)).astype(float)
        ends = (end_a[of_node] + 2 * end_b[of_node]) % 97
        return 0.08 + 0.01 * x + 1e-6 * named + 1e-5 * ends + 0.001 * held

    given = dict(
        key=EYE,
        bed=bed,
        box=TISSUE,
        length=length,
        depth=depth,
        barrier=tissue_barrier if bed == 1 else disc(IN_THE_WAY[0], radius, 0.03),
        axis=a_swirl,
        places=places,
        params=bed_params.PARAMS,
        lumen=LUMEN,
        plateau=PLATEAU[bed],
        centre=IN_THE_WAY[0],
        inner_limit=lambda direction: radius + 0.004 * np.cos(2.0 * np.asarray(direction)),
        can_dive=lambda x, y: np.asarray(x) + np.asarray(y) < 0.9,
    )
    if bed == 1:
        given["stop"] = lambda x, y: (
            np.abs(np.asarray(x) - SEAM_OF_THE_TISSUE[0]) < SEAM_OF_THE_TISSUE[1]
        )
        given["warp"] = lambda x, y: 0.15 + 0.85 * np.clip(
            (np.hypot(np.asarray(x) - cx, np.asarray(y) - cy) - radius) / 0.03, 0, 1
        )
    else:
        given["rim"] = disc(IN_THE_WAY[0], radius, 0.06)
        given["rise"] = lambda x, y: np.asarray(y) > cy
    if bed == 2:
        given["node_depth"] = node_depth
    return given


def facts_of(bed: beds.Bed) -> dict[str, Any]:
    """What a bed is in whole numbers, and its lengths, lumens and depths in sum: the
    counts of its nodes and pieces, of its roles and kinds, of the places that pieces
    came to, of the nodes on the edge and of those with a way out; its names, its
    strands and the joins of its pieces, each folded into one number."""
    with_way = np.isfinite(bed.way_out)
    return dict(
        nodes=len(bed.x),
        pieces=len(bed.a),
        counts=list(bed.counts.values()),
        roles=np.bincount(bed.role, minlength=10).tolist(),
        kinds=np.bincount(bed.kind, minlength=4).tolist(),
        on_pathways=int((bed.pathway >= 0).sum()),
        places=int((bed.place_node >= 0).sum()),
        on_edge=int(bed.on_edge.sum()),
        with_way=int(with_way.sum()),
        dives=len(bed.dives),
        rises=len(bed.rises),
        names=int(np.bitwise_xor.reduce(bed.name)),
        strands=int(np.bitwise_xor.reduce(np.unique(bed.strand))),
        joins=int((bed.a * 1_000_003 + bed.b).sum()),
        x=float(bed.x.sum()),
        y=float(bed.y.sum()),
        depth=float(np.nansum(bed.depth)),
        warp=float(np.nansum(bed.warp)),
        radius=float(bed.radius.sum()),
        factor=float(bed.factor.sum()),
        way_out=float(bed.way_out[with_way].sum()),
        lean=float(bed.lean.sum()),
    )


THE_BEDS_OF_AN_EYE: dict[int, dict[str, Any]] = {
    1: {
        "nodes": 2142,
        "pieces": 2230,
        "counts": [173, 413, 3, 11, 338, 33, 15, 25, 0, 2952, 2230, 5, 200, 0],
        "roles": [0, 0, 28, 7, 0, 0, 0, 2034, 161, 0],
        "kinds": [0, 28, 7, 2195],
        "on_pathways": 26,
        "places": 20,
        "on_edge": 171,
        "with_way": 269,
        "dives": 25,
        "rises": 0,
        "names": 6865608570577855941,
        "strands": 2507841985072221424,
        "joins": 2271842246876,
        "x": -550.6170646251428,
        "y": 1594.797151523735,
        "depth": 103.95162247795267,
        "warp": 2123.200253187437,
        "radius": 6.870972226192325,
        "factor": 2233.514009849994,
        "way_out": 52.10677160767213,
        "lean": 0.03790038545441246,
    },
    2: {
        "nodes": 1883,
        "pieces": 1960,
        "counts": [43, 236, 32, 4, 195, 7, 7, 19, 8, 2163, 1960, 5, 180, 0],
        "roles": [0, 0, 29, 19, 0, 0, 0, 1805, 0, 107],
        "kinds": [0, 29, 19, 1912],
        "on_pathways": 48,
        "places": 21,
        "on_edge": 116,
        "with_way": 441,
        "dives": 19,
        "rises": 8,
        "names": 4784912915226700191,
        "strands": 7719899081898081627,
        "joins": 1797708238181,
        "x": -295.85220992250083,
        "y": 1340.4091383220957,
        "depth": 149.51211490077498,
        "warp": 1783.4,
        "radius": 6.186516093471938,
        "factor": 1963.9047953977963,
        "way_out": 82.35753259726073,
        "lean": -0.008780940069092802,
    },
    3: {
        "nodes": 1515,
        "pieces": 1572,
        "counts": [20, 205, 55, 4, 158, 7, 35, 0, 5, 2085, 1572, 3, 120, 0],
        "roles": [0, 0, 40, 20, 0, 0, 0, 1433, 0, 79],
        "kinds": [0, 40, 20, 1512],
        "on_pathways": 60,
        "places": 21,
        "on_edge": 86,
        "with_way": 349,
        "dives": 0,
        "rises": 5,
        "names": 15568393536493485137,
        "strands": 628715722987081404,
        "joins": 1164719692733,
        "x": -245.92356883115616,
        "y": 1097.5659817966025,
        "depth": 75.6904844769657,
        "warp": 1440.9,
        "radius": 4.972915270987269,
        "factor": 1573.7257670568993,
        "way_out": 61.420956344441734,
        "lean": 0.0,
    },
}


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_a_whole_bed_with_all_that_a_bed_has_is_the_bed_it_was(bed: int) -> None:
    """Held as it is, for each of the three beds: a change that is not meant to change
    the beds must leave these numbers, and one that is meant to measures them again.
    The whole numbers are held exactly, the sums to a billionth of a mm, or of
    themselves, because an exponential and a cosine can differ in their last digit
    between machines."""
    grown = beds.grow_bed(**all_of_a_bed(bed))
    found, held = facts_of(grown), THE_BEDS_OF_AN_EYE[bed]
    assert set(found) == set(held)
    for name in found:
        if isinstance(found[name], float):
            assert found[name] == pytest.approx(held[name], rel=1e-9, abs=1e-9), name
        else:
            assert found[name] == held[name], name
    # and it is a bed in which every rule had its say
    assert found["roles"][ARTERIOLE] > 10 and found["roles"][VENULE] > 5
    assert found["roles"][RING if bed == 1 else INNERMOST] > 20
    assert found["on_pathways"] > 20 and found["on_edge"] > 30
    # no piece comes to the second of two places at one point, nor, in the superficial
    # bed, to the place whose tip ends at the seam
    assert grown.place_node[21] == -1 and found["places"] == (20 if bed == 1 else 21)
    assert (grown.place_node[18] == -1) == (bed == 1)
    assert (found["dives"] > 0) == (bed < 3) and (found["rises"] > 0) == (bed > 1)
    assert np.isnan(grown.depth).sum() == 1 and np.isnan(grown.depth[grown.place_node[19]])
    assert set(grown.pathway.tolist()) == {-1, 3, 2**62 + 5}
    assert 0 < grown.counts["crossings"] and 0 < grown.counts["junctions_split"]
    assert 0 < grown.counts["far_places"] and 0 < grown.counts["unfused"]


####################################
# What a bed is not made of        #
####################################


def test_a_bed_refuses_what_it_cannot_be_made_of() -> None:
    """In words that name what is wrong: the bed, a rule, the lumen of the eye, the
    plateau, the box, the point of the inner edge, and the key."""

    def grow(**changed: Any) -> beds.Bed:
        given = dict(key=EYE, bed=1, box=WIDE, length=uniform(26.9), depth=level)
        given |= dict(barrier=nothing_barred, axis=no_axis, places=beds.Places())
        given |= dict(params=bed_params.PARAMS, lumen=LUMEN, plateau=26.9)
        return beds.grow_bed(**(given | changed))

    def with_rules(**changed: Any) -> beds.Bed:
        return grow(params=dict(bed_params.PARAMS, **changed))

    assert len(grow().x) > 2000
    for bed in (0, 4, True, "1", 1.5, 1.0):
        with pytest.raises(ValueError, match="1 .superficial., 2 .intermediate. and 3"):
            grow(bed=bed)
    np.testing.assert_array_equal(grow(bed=np.int64(1)).name, grow().name)
    without = {name: value for name, value in bed_params.PARAMS.items() if name != "tiny"}
    with pytest.raises(ValueError, match="lack these rules of a tip: .'tiny'."):
        grow(params=without)
    without = {name: value for name, value in bed_params.PARAMS.items() if name != "a1"}
    with pytest.raises(ValueError, match="lack 'a1', the lumen of a short arteriole"):
        grow(params=without)
    for value in (0.0, -1.22, "1.22", True, np.nan):
        with pytest.raises(ValueError, match="'a1' of a bed is one finite number above 0"):
            with_rules(a1=value)
    without = {
        name: value for name, value in bed_params.PARAMS.items() if name != "lumen_clip"
    }
    with pytest.raises(ValueError, match="lack 'lumen_clip', the two factors within which"):
        grow(params=without)
    for value in ((0.0, 1.45), (1.45, 0.62), (0.62, np.inf), (0.62,), 0.62, ("a", 1.45)):
        with pytest.raises(ValueError, match="'lumen_clip' of a bed is two finite factors"):
            with_rules(lumen_clip=value)
    for value in ((True, 1.45), (0.62, np.nan), None):
        with pytest.raises(ValueError, match="'lumen_clip' of a bed is two finite factors"):
            with_rules(lumen_clip=value)
    for name, value, message in (
        ("drive", (0.0, 0.53, 0.40), "'drive' of a tip is one finite number above 0"),
        ("response", (-0.55, 0.55, 0.78), "'response' of a tip is one finite number above"),
        ("gather", 0.0, "'gather' of a tip is one finite number above 0"),
        ("lattice", 0.0, "'lattice' of a tip is one finite number above 0"),
        ("seed_c", ("a", 0.3, 0.3), "'seed_c' of a tip is one finite number"),
        ("far", (np.inf, 1.05, 1.0), "'far' of a tip is one finite number"),
        ("tiny", None, "'tiny' of a tip is one finite number"),
        ("lumen_sd", (True, 0.1, 0.1), "'lumen_sd' of a tip is one finite number"),
        ("ripple_lengths", (0.025, np.nan), "'ripple_lengths' of a tip holds 2 finite"),
        ("ripple_lengths", 0.025, "'ripple_lengths' of a tip holds 2 numbers"),
        ("ripple_lengths", (0.0, 0.07), "wavelengths of a noise are two lengths above 0"),
        ("third_angle_deg", (70.0, "a") * 3, "'third_angle_deg' of a tip holds 2 finite"),
        ("hard", 0.6, "leave no seed from hard = 0.564 on"),
        ("greatest_gap", -0.5, "'greatest_gap' of a tip is one finite number of 0 or more"),
        ("greatest_gap", np.inf, "'greatest_gap' of a tip is one finite number of 0 or"),
        ("greatest_gap", np.nan, "'greatest_gap' of a tip is one finite number of 0 or"),
        ("greatest_gap", "0.5", "'greatest_gap' of a tip is one finite number of 0 or"),
        ("greatest_gap", True, "'greatest_gap' of a tip is one finite number of 0 or"),
        ("greatest_gap", (0.5, 0.5, 0.5), "'greatest_gap' of a tip is one finite number"),
        ("rounds", 2.5, "'rounds' of a tip counts in whole numbers"),
    ):
        with pytest.raises(ValueError, match=message):
            with_rules(**{name: value})
    for lumen in (0.0, -0.0065, np.inf, "0.0065", True):
        with pytest.raises(ValueError, match="The capillary lumen of the eye .lumen."):
            grow(lumen=lumen)
    for plateau in (0.0, -26.9, np.nan, None):
        with pytest.raises(ValueError, match="The length of a bed on its plateau"):
            grow(plateau=plateau)
    for box in ((0.5, -0.5, 0.1, 1.1), (0.0, 1.0, 0.0), (0, 1, 0, np.nan)):
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            grow(box=box)
    for centre in ((0.0,), (0.0, np.nan), ("a", "b"), 0.5):
        with pytest.raises(ValueError, match="inner edge .centre. is x and y in mm"):
            grow(centre=centre, inner_limit=inner_edge)
    for key in (SEED, int(EYE), np.array([EYE]), float(EYE)):
        with pytest.raises(TypeError, match="The key of a bed is that of its eye"):
            grow(key=key)


def test_a_bed_refuses_what_it_is_told_of_the_tissue_where_that_is_no_function_of_places() -> (
    None
):
    """What a bed is told of the tissue is a function of places that returns one array
    for the places it is asked for, or three: a number where a function is asked for,
    a function that returns one number for many places, a barrier that returns one
    array and an axis that returns two are refused in a sentence that names the
    argument, where growth would otherwise fail somewhere inside in words of its own.
    The functions that are given are called as they are, so a bed that is told the
    same in another way is the same bed."""

    def grow(**changed: Any) -> beds.Bed:
        given = dict(key=EYE, bed=2, box=SMALL, length=uniform(23.6), depth=level)
        given |= dict(barrier=nothing_barred, axis=no_axis, places=beds.Places())
        given |= dict(params=bed_params.PARAMS, lumen=LUMEN, plateau=23.6)
        return beds.grow_bed(**(given | changed))

    def one_number(x: np.ndarray, y: np.ndarray) -> float:
        return 23.6

    def one_array(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.zeros(np.shape(x))

    def two_arrays(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return np.ones(np.shape(x)), np.zeros(np.shape(x))

    def of_another_shape(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.zeros(len(np.atleast_1d(x)) + 1)

    whole = grow()
    for name, given, gives in (
        ("length", 23.6, "one number"),
        ("length", one_number, "one number"),
        ("length", of_another_shape, "one number"),
        ("depth", 0.05, "one number"),
        ("depth", two_arrays, "one number"),
        ("barrier", one_array, "3 numbers"),
        ("barrier", two_arrays, "3 numbers"),
        ("axis", two_arrays, "3 numbers"),
        ("axis", "radial", "3 numbers"),
        ("can_dive", True, "one number"),
        ("can_dive", one_number, "one number"),
        ("rim", one_array, "3 numbers"),
        ("stop", "at the sleeve", "one number"),
        ("rise", 0.05, "one number"),
        ("warp", one_number, "one number"),
    ):
        words = f"told of the tissue as `{name}` is a function of places, .* returns {gives}"
        with pytest.raises(ValueError, match=words):
            grow(**{name: given})
    # told the same by other functions, the bed is the same to the last bit
    again = grow(
        length=lambda x, y: np.full(np.shape(x), 23.6),
        depth=lambda x, y: level(x, y),
        barrier=lambda x, y: nothing_barred(x, y),
        axis=lambda x, y: no_axis(x, y),
    )
    for name in ("x", "y", "depth", "a", "b", "radius", "name", "role"):
        np.testing.assert_array_equal(getattr(again, name), getattr(whole, name), name)


def test_a_bed_refuses_places_that_are_not_what_places_hold() -> None:
    """Each in a sentence that names the entry: what is no ``Places``, coordinates that
    are no points, a column of another length or kind, a table without its columns, a
    row that names a place or an arm that is not there, steps below 0, a lumen that is
    none and a kind that no vessel has."""
    xy = [FROM, TO]
    tips = table(place=[0], angle=[0.0], free=[0], arm=[2], attribute=[0])
    arms = table(radius=[0.004], kind=[VEIN], role=[VENULE], pathway=[3])
    links = table(a=[0], b=[1], radius=[0.005], kind=[VEIN], role=[6], pathway=[9])
    good = dict(xy=np.array(xy), what=np.array([1, 2]), port=np.zeros(2, bool))
    good |= dict(node=np.array([-1, 4]), links=links, tips=tips, arms=arms)

    def refused(message: str, kind: type = ValueError, **changed: Any) -> None:
        with pytest.raises(kind, match=message):
            a_bed(1, SMALL, beds.Places(**(good | changed)), length=no_bed)

    assert len(a_bed(1, SMALL, beds.Places(**good), length=no_bed).x) > 2
    with pytest.raises(ValueError, match="given as beds.Places"):
        a_bed(1, SMALL, good, length=no_bed)
    for points in (
        np.zeros(4),
        np.zeros((2, 3)),
        np.array([[0.0, np.nan], [0.0, 0.0]]),
        "xy",
    ):
        refused("Places.xy. are x and y in mm, one row for each place", xy=points)
    refused("one entry under every name", what=np.array([1, 2, 0]))
    refused("one entry of what, port and node for each of them", xy=np.zeros((3, 2)))
    refused("'what' holds whole numbers", what=np.array([1.0, 2.0]))
    refused("'node' holds whole numbers", node=np.array([-1.0, 4.0]))
    refused("Places.what. is 0 .passing., 1 .draining. or 2 .feeding.", what=np.array([1, 3]))
    refused("Places.node. is a number from 0 up, or -1 for none", node=np.array([-2, 4]))
    for name, columns in (
        ("links", sorted(links)),
        ("tips", sorted(tips)),
        ("arms", sorted(arms)),
    ):
        told = f"Places.{name}. are a table .a DataFrame. with the columns"
        refused(told, **{name: good[name].drop(columns=columns[0])})
        refused(told, **{name: good[name].assign(more=1)})
        refused(told, **{name: {column: good[name][column] for column in columns}})
    refused("'a' holds whole numbers", links=links.assign(a=[0.5]))
    refused("could not convert string to float", links=links.assign(radius=["wide"]))
    refused(
        "The place of a vessel between places .Places.links. is one of the 2",
        links=links.assign(b=[2]),
    )
    refused("The place of a tip .Places.tips. is one of the 2", tips=tips.assign(place=[-1]))
    refused(
        "free steps and the arm steps of a tip .Places.tips. are counted from 0",
        tips=tips.assign(free=[-1]),
    )
    refused(
        "free steps and the arm steps of a tip .Places.tips. are counted from 0",
        tips=tips.assign(arm=[-3]),
    )
    refused(
        "attribute of a tip .Places.tips. is one of the 1 rows of Places.arms",
        tips=tips.assign(attribute=[1]),
    )
    refused(
        "attribute of a tip .Places.tips. is one of the 1 rows of Places.arms",
        tips=tips.assign(attribute=[-2]),
    )
    refused("attribute of a tip .Places.tips. is one of the 0 rows", arms=arms.iloc[:0])
    refused(
        "The heading of a tip .Places.tips. is a finite angle",
        tips=tips.assign(angle=[np.inf]),
    )
    refused(
        "A radius of Places.links is a finite length above 0",
        links=links.assign(radius=[0.0]),
    )
    refused(
        "A radius of Places.arms is a finite length above 0",
        arms=arms.assign(radius=[np.nan]),
    )
    refused(
        "A kind of Places.links is 1 .artery., 2 .vein. or 3 .capillary.",
        links=links.assign(kind=[0]),
    )
    refused(
        "A kind of Places.arms is 1 .artery., 2 .vein. or 3 .capillary.",
        arms=arms.assign(kind=[4]),
    )
    # tables without rows are taken whatever the kinds of their columns
    for name in ("links", "tips", "arms"):
        empty = pd.DataFrame(columns=list(good[name].columns))
        fewer = dict(tips=tips.assign(attribute=[-1])) if name == "arms" else {}
        a_bed(1, SMALL, beds.Places(**(good | fewer | {name: empty})), length=no_bed)
    # and what was given is as it was
    assert good["links"].equals(links) and good["what"].tolist() == [1, 2]


#########################################################
# The beds of the generator that the pattern was built  #
# and measured with                                     #
#########################################################


def the_reference(*names: str) -> None:
    """Skip a test where a file of the reference that it needs is not in the data
    directory, or where numpy computes otherwise than it did when the reference
    networks were made: there the generator itself grows another network."""
    absent = sources.missing(names)
    if absent:
        pytest.skip(f"not in the data directory: {sources.directory() / absent[0]}")
    if not sources.in_reference_environment():
        pytest.skip(
            "numpy computes here with other instructions than where the reference "
            "networks were made: their bytes are asked for in that environment alone"
        )


class BedsOfThePackage:
    """``beds.grow_bed`` where the generator calls its own ``grow_bed``: called as the
    generator calls it, it makes the places of the generator's list, grows the bed, and
    writes it into the generator's graph as the generator does. It keeps every bed
    that it grew.

    An adapter holds no rule. What the package does not carry of the generator's call
    has to stand so that it never acts, and a call that asks for it fails here: a bed in
    two planes, places on an inner edge for the second wave, a fixed node that no tip
    may fuse with, a tip that stays in its plane, and the removal of a part that no
    place drains.
    """

    labels = {"svp": 1, "icp": 2, "dcp": 3}
    as_the_generator_numbers = {
        int(ours): theirs for theirs, ours in enumerate(convert.ROLE_OF)
    }

    def __init__(self) -> None:
        self.grown: list[tuple[int, beds.Bed, beds.Places]] = []
        self.params = bed_params.parameters(sources.pinned_parameters())

    def places(self, listed: Any) -> beds.Places:
        """The generator's list of places as ``Places``: its vessels between places,
        its tips and what the first steps of its arms are, with the roles as a network
        numbers them."""
        assert all(listed.capture) and not any(tip[6] for tip in listed.sprouts)
        number: dict[int, int] = {}
        for tip in listed.sprouts:  # a place numbers its tips in the order of the list
            assert tip[5] == number.get(tip[0], 0)
            number[tip[0]] = tip[5] + 1

        def column(rows: list[tuple], which: int, kind: type = np.int64) -> np.ndarray:
            return np.array([row[which] for row in rows], dtype=kind)

        def role(rows: list[tuple], which: int) -> np.ndarray:
            return convert.ROLE_OF[column(rows, which)].astype(np.int64)

        laid, tips, arms = listed.links, listed.sprouts, listed.arm_attrs
        return beds.Places(
            xy=np.array(listed.xy, dtype=float).reshape(-1, 2),
            what=np.array(listed.what, dtype=np.int8),
            port=np.array(listed.port, dtype=bool),
            node=np.array(listed.ident, dtype=np.int64),
            links=table(
                a=column(laid, 0),
                b=column(laid, 1),
                radius=column(laid, 2, float),
                kind=column(laid, 3),
                role=role(laid, 5),
                pathway=column(laid, 6),
            ),
            tips=table(
                place=column(tips, 0),
                angle=column(tips, 1, float),
                free=column(tips, 2),
                arm=column(tips, 3),
                attribute=column(tips, 4),
            ),
            arms=table(
                radius=column(arms, 0, float),
                kind=column(arms, 1),
                role=role(arms, 2),
                pathway=column(arms, 3),
            ),
        )

    def __call__(self, *, net: Any, name: str, label: int, **given: Any) -> np.ndarray:
        """Grow the bed and write it into the graph ``net``; the node of every place,
        -1 where no piece came to it."""
        p, x0, y0, x1, y1 = given["p"], *given["box"]
        assert self.labels[name] == label and not p["drop_undrained"]
        assert (
            given.get("rim_sites") is None and not given.get("sub") and "store" not in given
        )
        assert p["a1"] == self.params["a1"] and p["ring_warp"] == self.params["ring_warp"]
        places = self.places(given["special"])
        bed = beds.grow_bed(
            given["key"],
            label,
            (x0, x1, y0, y1),
            given["length_fn"],
            given["depth_fn"],
            given["barrier"],
            given["axis"],
            places,
            self.params,
            given["lumen"],
            given["plateau"] if given.get("plateau") else p["length"][name],
            centre=given.get("centre"),
            inner_limit=given.get("inner_limit"),
            can_dive=given.get("can_dive"),
            rim=given.get("rim"),
            rise=given.get("rise"),
            stop=given.get("stop"),
            warp=given.get("warp_fn"),
            node_depth=given.get("depth_nodes"),
        )
        self.grown.append((label, bed, places))

        # into the graph of the field: a place that is a node of it keeps its number,
        # every other node is new; the generator numbers the strands through the field
        node = np.full(len(bed.x), -1, np.int64)
        reached = np.flatnonzero(bed.place_node >= 0)
        node[bed.place_node[reached]] = places.node[reached]
        new = node < 0
        node[new] = net.add_nodes(bed.x[new], bed.y[new], bed.depth[new], bed.warp[new])
        strand, strands, _, _, _ = beds.chains(len(bed.x), bed.a, bed.b, held_nodes(bed))
        role = np.array([self.as_the_generator_numbers[int(of)] for of in bed.role], np.int64)
        labels = (bed.radius, bed.kind, label, role, bed.pathway)
        net.add_links(node[bed.a], node[bed.b], *labels, strand=net.strands + strand)
        net.strands += strands
        of_bed, dives, rises = ~bed.of_place, bed.dives, bed.rises
        given["out"][name] = dict(
            xy=np.c_[bed.x[of_bed], bed.y[of_bed]],
            id=node[of_bed],
            chain=bed.on_edge[of_bed],
            lean=bed.lean[of_bed],
            cost=bed.way_out[of_bed],
            dives={name: dives[name].to_numpy() for name in ("x", "y", "hx", "hy")}
            | {"id": node[dives["node"].to_numpy()]},
            rises={name: rises[name].to_numpy() for name in ("x", "y")}
            | {"id": node[rises["node"].to_numpy()]},
            inner_polygon=np.zeros((0, 2)),
        )
        given["stats"][name] = dict(bed.counts, length_mm=float(long(bed).sum()))
        return np.where(bed.place_node >= 0, node[np.maximum(bed.place_node, 0)], -1)


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_generator_saves_its_networks_with_the_beds_of_the_package(seed: int) -> None:
    """With ``beds.grow_bed`` in the place of its own function for one bed, the
    generator with which the pattern was built and measured still saves the reference
    network of the eye, bit for bit. And what each of the three beds hands on is what
    the record of the generator's own build holds of it: the pieces with their ends in
    their order, lumens, factors, kinds, roles, names, strands and pathways; the nodes
    with their depth, their share of the waviness, their lean and their way out, the
    places among them and the nodes on the edge; the ends of the tips that left the
    plane and of those that joined the bed above; and the places that a piece came to."""
    pytest.importorskip("networkx")
    stages = record_stages.record_name(seed)
    the_reference(
        *sources.MODULE_FILES.values(),
        f"cache/eye{seed}.pkl",
        *sources.network_files(seed),
        stages,
    )
    grows = BedsOfThePackage()

    with sources.prototype() as generator:
        generator["field"].grow_bed = grows
        made = sources.run(generator, seed)
        plan = generator["plan"].eye_plan(seed)

    assert [label for label, _, _ in grows.grown] == [1, 2, 3]
    report = compare.compare_prototype(
        made["nodes"], made["segments"], sources.network_prefix(seed)
    )
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)

    record = sources.verified(stages)
    terminal_x, terminal_y = plan["x"][plan["terminals"]], plan["y"][plan["terminals"]]
    for label, bed, places in grows.grown:
        of_pathway = np.maximum(bed.pathway, 0)
        handed_on = {
            "pieces": dict(
                xa=bed.x[bed.a],
                ya=bed.y[bed.a],
                xb=bed.x[bed.b],
                yb=bed.y[bed.b],
                radius=bed.radius,
                factor=bed.factor,
                kind=bed.kind,
                role=bed.role,
                name=bed.name,
                strand=bed.strand,
                pathway_x=np.where(bed.pathway >= 0, terminal_x[of_pathway], np.nan),
                pathway_y=np.where(bed.pathway >= 0, terminal_y[of_pathway], np.nan),
            ),
            "nodes": dict(
                x=bed.x,
                y=bed.y,
                of_place=bed.of_place,
                depth=bed.depth,
                warp=bed.warp,
                on_edge=bed.on_edge,
                lean=bed.lean,
                way_out=bed.way_out,
            ),
            "dives": {name: bed.dives[name].to_numpy() for name in ("x", "y", "hx", "hy")},
            "rises": {name: bed.rises[name].to_numpy() for name in ("x", "y")},
            "places_reached": dict(
                x=places.xy[:, 0], y=places.xy[:, 1], reached=bed.place_node >= 0
            ),
        }
        for stage, columns in handed_on.items():
            differs = compare.stage_difference(record, f"bed{label}.{stage}", **columns)
            assert differs is None, differs
        assert len(bed.x) > 50000 and bed.counts["pieces_kept"] == len(bed.a)


#########################################################
# Growth and whole beds against the generator, on       #
# tissue that the eyes of the reference do not have     #
#########################################################

# What the generator's growth returns, by the names under which ``beds.grow`` returns it.
AS_THE_GENERATOR_NAMES_IT = dict(
    x="x",
    y="y",
    own="node_tip",
    order="node_step",
    made="node_round",
    ea="a",
    eb="b",
    es="piece_tip",
    earm="piece_arm",
    key="tip_name",
    parent="tip_parent",
    ended="tip_end",
    born="tip_born",
    rank="tip_rank",
    dive_node="dive_node",
    dive_hx="dive_hx",
    dive_hy="dive_hy",
    rise_node="rise_node",
    second_made="far_places",
)
SCENES_OF_GROWTH = 12
SCENES_OF_A_BED = 24


def the_generator() -> None:
    """Skip a test where the modules of the generator are not in the data directory.
    A test that runs the generator and the package side by side on the same tissue
    asks nothing of how numpy computes: both compute here."""
    absent = sources.missing(sources.MODULE_FILES.values())
    if absent:
        pytest.skip(f"not in the data directory: {sources.directory() / absent[0]}")


def differences(what: str, ours: Any, theirs: Any) -> list[str]:
    """In words, how two arrays differ: not at all, in their shapes, or in so many
    entries. Numbers with a point are held bit for bit, and none is equal to none."""
    ours, theirs = np.asarray(ours), np.asarray(theirs)
    if ours.shape != theirs.shape:
        return [f"{what}: shapes {ours.shape} and {theirs.shape}"]
    if "f" in (ours.dtype.kind, theirs.dtype.kind):
        same = ours.astype(float).tobytes() == theirs.astype(float).tobytes()
    else:
        same = bool(np.array_equal(ours, theirs))
    return [] if same else [f"{what}: {int((ours != theirs).sum())} of {ours.size} differ"]


def grown_by_the_generator(sprout: Any, given: dict[str, Any]) -> dict[str, Any]:
    """What the generator's growth makes of what ``beds.grow`` is given: the same
    tissue under its names, a box as it writes one, and the rules that it has beside
    those of the package set so that they open nothing."""
    rules = given["rules"]
    its_rules = dict(sprout.GROW, **rules)
    its_rules.update(
        link=rules["reach"],
        rim_ends=True,
        dive=bool(rules["dive"]),
        stop_turn_deg=(),
        start_spread=0,
    )
    x0, x1, y0, y1 = given["box"]
    fixed, tips, second = given["fixed"], given["tips"], given["second"]
    count = len(tips["node"])
    far = None
    if second is not None:
        far = {name: second[name] for name in ("x", "y", "far", "rank", "hx", "hy")}
        far["key"] = second["name"]
    with np.errstate(all="ignore"):
        made: dict[str, Any] = sprout.grow(
            given["key"],
            (x0, y0, x1, y1),
            dict(
                x=fixed["x"],
                y=fixed["y"],
                capture=np.ones(len(fixed["x"]), bool),
                port=fixed["port"],
                ea=fixed["a"],
                eb=fixed["b"],
            ),
            dict(
                node=tips["node"],
                hx=tips["hx"],
                hy=tips["hy"],
                key=tips["name"],
                start=np.zeros(count, np.int64),
                cross=tips["across"],
                free=tips["free"],
                arm=tips["arm"],
                stays=np.zeros(count, bool),
            ),
            given["axis"],
            given["barrier"],
            its_rules,
            far,
            side_room=given["side_room"],
            can_dive=given.get("can_dive"),
            rim=given.get("rim"),
            rise=given.get("rise"),
            stop=given.get("stop"),
        )
    return made


def a_scene_of_growth(number: int) -> dict[str, Any]:
    """What growth is given in a scene that is made up by its number: a box somewhere,
    with a disc that may not be entered and a ring of places about it, some of them
    inside its margin, vessels between the places and ports among them; a second disc
    that is a seam; a strip along one side with a pocket from which a tip cannot step;
    tips with free steps, arm steps and births across the axis; and, by the number, the
    rules of one of the three beds with tips that leave the plane or not, fewer rounds,
    a second wave or none, an inner edge, a bed above, a seam and a bed below or none.
    The places and what the tips are given are drawn from a generator of the test."""
    draw = np.random.default_rng([2026, number])
    bed = 1 + number % 3
    rules = rules_of(bed)
    if number % 4 == 1:
        rules["dive"] = 1 - rules["dive"]
    if number % 5 == 2:
        rules.update(rounds=17, second_at=6, branch_until=9)
    key = tissue.hash_u64(tissue.seed_key(7000 + number), tissue.STREAMS["bed"], bed)
    stream = tissue.STREAMS[f"seeds_{bed}"]
    x0, y0 = draw.uniform(-2.0, 1.0, 2)
    width, height = draw.uniform(0.5, 0.9, 2)
    box = (float(x0), float(x0 + width), float(y0), float(y0 + height))
    cx, cy = x0 + 0.5 * width, y0 + 0.5 * height
    hole, seam = ((cx - 0.18, cy + 0.05), 0.07), ((cx + 0.2, cy - 0.1), 0.05)
    wall = x0 + 0.08

    def barrier(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        beside = np.clip(1.0 - (x - wall) / 0.015, 0.0, None)
        pocket = (np.abs(y - cy) < 0.012) & (x > wall - 0.05)
        barred = (
            disc(hole[0], hole[1], 0.02)(x, y),
            disc(seam[0], seam[1], 0.004)(x, y),
            (np.where(pocket, 0.0, beside), np.ones(x.shape), np.zeros(x.shape)),
        )
        depth, out_x, out_y = barred[0]
        for other, other_x, other_y in barred[1:]:
            deeper = other > depth
            depth = np.where(deeper, other, depth)
            out_x, out_y = np.where(deeper, other_x, out_x), np.where(deeper, other_y, out_y)
        return depth, out_x, out_y

    def axis(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        x, y = np.asarray(x), np.asarray(y)
        angle = 0.7 * np.sin(3.1 * x) + 0.5 * np.cos(2.3 * y) + 0.01 * number
        return (
            np.cos(angle),
            np.sin(angle),
            np.clip(0.5 + 0.5 * np.sin(5.0 * x + 1.3 * y), 0, 1),
        )

    found = beds.seeds(
        key, stream, box, PITCH, uniform((60.0, 180.0, 320.0)[number % 3]), HARD
    )
    keep = barrier(found["x"], found["y"])[0] < 0.3
    seed_x, seed_y, i, j = (found[name][keep] for name in ("x", "y", "i", "j"))
    seeds, ring = len(seed_x), 14
    turn = np.linspace(0.0, 2.0 * np.pi, ring, endpoint=False)
    from_centre = hole[1] + np.where(np.arange(ring) % 3 == 0, -0.01, 0.012)
    place_x = hole[0][0] + from_centre * np.cos(turn)
    place_y = hole[0][1] + from_centre * np.sin(turn)
    fixed = fixed_nodes(
        np.r_[place_x, seed_x],
        np.r_[place_y, seed_y],
        port=np.r_[np.arange(ring) % 2 == 0, np.zeros(seeds, bool)],
        a=np.arange(ring),
        b=(np.arange(ring) + 1) % ring,
    )
    heading = 2.0 * np.pi * tissue.hash01(key, stream, i, j, 5)
    leaving = turn + draw.uniform(-0.6, 0.6, ring)
    of_seed = ring + np.r_[np.arange(seeds), np.arange(seeds)]
    arm = np.r_[np.zeros(seeds, np.int64), np.ones(seeds, np.int64)]
    cell_i, cell_j = tissue.cell_names(place_x, place_y)
    both = np.r_[np.arange(ring), np.arange(ring)]
    numbered = np.r_[np.zeros(ring, np.int64), np.ones(ring, np.int64)]
    names = np.r_[
        tissue.hash_u64(key, stream, np.r_[i, i], np.r_[j, j], 10 + arm),
        tissue.hash_u64(key, tissue.STREAMS["place"], cell_i[both], cell_j[both], numbered),
    ]
    tips = tips_at(
        np.r_[of_seed, both],
        np.r_[heading, heading + np.pi, leaving, leaving + np.pi],
        names,
        free=np.r_[
            np.zeros(2 * seeds, np.int64), draw.integers(0, 6, ring), np.zeros(ring, int)
        ],
        arm=np.r_[np.zeros(2 * seeds + ring, np.int64), draw.integers(0, 9, ring)],
        across=np.r_[np.zeros(2 * seeds, bool), draw.random(2 * ring) < 0.3],
    )
    second = None
    if number % 7 != 3:
        places = beds.lattice_places(key, SECOND, box, PITCH)
        free = barrier(places["x"], places["y"])[0] <= 0.0
        x, y, i, j, rank = (places[name][free] for name in ("x", "y", "i", "j", "rank"))
        turned = 2.0 * np.pi * tissue.hash01(key, SECOND, i, j, 5)
        second = dict(x=x, y=y, rank=rank, hx=np.cos(turned), hy=np.sin(turned))
        second["name"] = tissue.hash_u64(key, SECOND, i, j, 9)
        second["far"] = 0.03 + 0.05 * tissue.hash01(key, SECOND, i, j, 6)
    return dict(
        key=key,
        box=box,
        fixed=fixed,
        tips=tips,
        axis=axis,
        barrier=barrier,
        rules=rules,
        side_room=lambda x, y: 0.05 + 0.03 * np.sin(4.0 * np.asarray(x)) * np.cos(3.0 * y),
        second=second,
        can_dive=(
            None
            if number % 5 == 4
            else lambda x, y: np.asarray(x) + 0.3 * np.asarray(y) > cx + 0.3 * cy - 0.1
        ),
        rim=disc(hole[0], hole[1], 0.04) if number % 2 == 0 else None,
        rise=(lambda x, y: np.asarray(y) > hole[0][1]) if number % 4 == 0 else None,
        stop=(
            None
            if number % 3 == 2
            else lambda x, y: np.hypot(np.asarray(x) - seam[0][0], np.asarray(y) - seam[0][1])
            < seam[1]
        ),
    )


def what_growth_is_given(case: str) -> dict[str, Any]:
    """The arguments of ``beds.grow`` for a case of the test below."""
    if case == "the bed of a field":
        fixed, tips = seeded(FIELD)
        return dict(
            key=KEY,
            box=FIELD,
            fixed=fixed,
            tips=tips,
            axis=no_axis,
            barrier=nothing_barred,
            rules=rules_of(1),
            side_room=uniform(0.02),
            second=second_wave(FIELD),
        )
    kind, number = case.rsplit(" ", 1)
    return (
        all_of_it(int(number))
        if kind == "the tissue of bed"
        else a_scene_of_growth(int(number))
    )


@pytest.mark.parametrize(
    "case",
    [f"the tissue of bed {bed}" for bed in (1, 2, 3)]
    + ["the bed of a field"]
    + [f"scene {number}" for number in range(SCENES_OF_GROWTH)],
)
def test_growth_is_the_growth_of_the_generator_on_tissue_made_for_the_tests(
    case: str,
) -> None:
    """The reference holds growth to the generator on three eyes, and an eye does not
    open every path of the rules. Here both grow the same made-up tissue side by side,
    and every array that growth returns is the generator's, bit for bit: the four beds
    that this file holds as they are, which are thereby beds of the pattern and not of
    the package alone, and scenes with what the eyes lack: an inner edge without a bed
    above, tips with free steps that start inside what is barred, ports, arms, a seam,
    a pocket from which a tip cannot step, a box that tips leave, no second wave."""
    the_generator()
    given = what_growth_is_given(case)

    ours = beds.grow(**given)
    with sources.prototype(only=("sprout",)) as generator:
        theirs = grown_by_the_generator(generator["sprout"], given)

    differing = [
        said
        for its, name in AS_THE_GENERATOR_NAMES_IT.items()
        for said in differences(name, ours[name], theirs[its])
    ]
    assert differing == []
    assert len(ours["x"]) > 300 and len(ours["tip_name"]) == theirs["sprouts"] > 50
    held = {f"the tissue of bed {bed}": THE_BEDS_OF_THE_TISSUE[bed] for bed in (1, 2, 3)}
    held["the bed of a field"] = THE_BED_OF_THE_FIELD
    if case in held:
        held_as_it_is(ours, held[case], places_to=1e-8)


def test_the_scenes_of_growth_open_what_the_eyes_do_not() -> None:
    """Taken together the scenes end tips in every way that the rules name, make nodes
    beyond their boxes, start tips inside what is barred and have places of a second
    wave; one scene has none."""
    ended = np.zeros(6, np.int64)
    beyond = inside_barred = far_places = without_a_second_wave = 0
    for number in range(SCENES_OF_GROWTH):
        given = a_scene_of_growth(number)
        bed = beds.grow(**given)
        ended += np.bincount(bed["tip_end"], minlength=6)
        beyond += int((depth_inside(given["box"], bed["x"], bed["y"]) < 0).sum())
        free = given["tips"]["free"]
        born_at = bed["tip_born"][: len(free)][free > 0]
        inside_barred += int(
            (given["barrier"](bed["x"][born_at], bed["y"][born_at])[0] >= 1.0).sum()
        )
        far_places += int(bed["far_places"])
        without_a_second_wave += given["second"] is None
    assert ended[ALIVE] == 0 and np.all(ended[1:] > 0), ended.tolist()
    assert beyond > 50 and inside_barred > 3 and far_places > 50
    assert without_a_second_wave >= 1


BED_NAMES = {1: "svp", 2: "icp", 3: "dcp"}
COLLECTING = 6
# What a bed counts of itself, by the names under which the generator counts it where
# these are others.
AS_THE_GENERATOR_COUNTS = dict(
    seeds="lattice_seeds",
    tips="sprouts",
    far_places="second_wave_places",
    crossings="crossings_made_junctions",
    ended="barred",
    junctions_of_three="junctions_three",
    junctions_of_four_or_more="junctions_four_or_more",
)
# The name of a pathway that a table of floating-point numbers cannot hold stands in
# the generator's list of arms under a small number of this kind.
STAND_IN = 1_000_000


def whole_bed_of_the_generator(
    generator: dict[str, Any], given: dict[str, Any]
) -> tuple[dict[str, Any], np.ndarray]:
    """What the generator's ``grow_bed`` makes of what ``beds.grow_bed`` is given: its
    own variables where it hands the bed on, and the node of every place.

    The places go into its list as it writes one, the roles under its numbers, the
    box as it writes a box. It is given the rules of the tip and the two numbers of a
    whole bed that the package was given, so that both grow by the same rules whatever
    the defaults of either are. The generator keeps the pathway of an arm in a table of
    floating-point numbers: a name beyond 2^53 is handed to it as a small number and
    put back in what it made."""
    its_beds, its_field, bedgrow = (generator[name] for name in ("beds", "field", "bedgrow"))
    bed, places, params = given["bed"], given["places"], given["params"]
    name = BED_NAMES[bed]
    as_it_numbers = {int(ours): theirs for theirs, ours in enumerate(convert.ROLE_OF)}
    long_names = sorted({int(n) for n in places.arms["pathway"] if int(n) > 2**53})
    short = {name_: STAND_IN + k for k, name_ in enumerate(long_names)}
    listed = types.SimpleNamespace(
        xy=[np.asarray(point, dtype=float) for point in places.xy],
        ident=places.node.tolist(),
        what=places.what.tolist(),
        port=places.port.tolist(),
        capture=[True] * len(places.xy),
        links=[
            (int(v.a), int(v.b), float(v.radius), int(v.kind), bed)
            + (as_it_numbers[int(v.role)], int(v.pathway), -1, -1)
            for v in places.links.itertuples()
        ],
        sprouts=[],
        arm_attrs=[
            (float(v.radius), int(v.kind), as_it_numbers[int(v.role)])
            + (short.get(int(v.pathway), int(v.pathway)),)
            for v in places.arms.itertuples()
        ],
    )
    sent: dict[int, int] = {}
    for tip in places.tips.itertuples():
        number = sent.get(int(tip.place), 0)
        sent[int(tip.place)] = number + 1
        listed.sprouts.append(
            (int(tip.place), float(tip.angle), int(tip.free), int(tip.arm))
            + (int(tip.attribute), number, False)
        )

    its_rules = its_beds.PARAMS["grow"]
    known = {**generator["sprout"].GROW, **its_rules["all"], **its_rules[name]}
    rules = {
        rule: value
        for rule, value in beds.rules(params, bed).items()
        if rule in known or rule == "lumen_sd"
    }
    # the generator has no greatest gap of a seed candidate: it holds no gap, and no
    # candidate of the tissue of these cases has a gap that the package holds
    assert set(beds.rules(params, bed)) - set(rules) == {"greatest_gap", "ring_warp"}
    rules["dive"] = bool(rules["dive"])
    assert tuple(params["lumen_clip"]) == (0.62, 1.45), "the generator has these two alone"
    its_params = its_field.merged(
        its_beds.PARAMS,
        {"grow": {name: rules}, "a1": params["a1"], "ring_warp": params["ring_warp"]},
    )
    assert not its_params["drop_undrained"]
    roles = {
        role: getattr(its_beds, role)
        for role in ("ARTERY", "VEIN", "CAPILLARY", "MESH", "A1", "V1", "RING", "BORDER")
    }
    net = its_beds.Net()
    standing = int(places.node.max(initial=-1)) + 1
    net.add_nodes(np.zeros(standing), np.zeros(standing), np.zeros(standing))
    scope: dict[str, Any] = {}

    def record(border: str, variables: dict[str, Any]) -> None:
        if border == "bed_handed":
            scope.update(variables)

    bedgrow.record = record
    x0, x1, y0, y1 = given["box"]
    with np.errstate(all="ignore"):
        nodes_of_places = bedgrow.grow_bed(
            key=given["key"],
            net=net,
            name=name,
            label=bed,
            box=(x0, y0, x1, y1),
            length_fn=given["length"],
            depth_fn=given["depth"],
            barrier=given["barrier"],
            axis=given["axis"],
            special=listed,
            p=its_params,
            lumen=given["lumen"],
            roles=roles,
            centre=given.get("centre"),
            stats={},
            out={},
            inner_limit=given.get("inner_limit"),
            can_dive=given.get("can_dive"),
            rim=given.get("rim"),
            rise=given.get("rise"),
            stop=given.get("stop"),
            plateau=given["plateau"],
            warp_fn=given.get("warp"),
            depth_nodes=given.get("node_depth"),
        )
    unit = scope["unit"]
    for name_, stand_in in short.items():
        unit = np.where(unit == stand_in, name_, unit)
    return dict(scope, unit=unit), nodes_of_places


def whole_bed_differences(
    bed: beds.Bed, places: beds.Places, scope: dict[str, Any], nodes_of_places: np.ndarray
) -> list[str]:
    """How a bed of the package differs from what the generator's ``grow_bed`` held
    where it handed its bed on (``scope``: its own variables there): every array of
    the bed against the variable that it is in the generator, bit for bit."""
    used = scope["used"]
    number = np.cumsum(used) - 1
    depth, warp = np.full(len(used), np.nan), np.full(len(used), np.nan)
    depth[scope["new"]], warp[scope["new"]] = scope["net"].z[-1], scope["net"].warp[-1]
    node = np.full(len(bed.x), -1, np.int64)
    reached = np.flatnonzero(bed.place_node >= 0)
    node[bed.place_node[reached]] = places.node[reached]
    new = node < 0
    node[new] = scope["net"].count - int(scope["new"].sum()) + np.arange(int(new.sum()))
    strand, strands, _, _, _ = beds.chains(len(bed.x), bed.a, bed.b, held_nodes(bed))
    dives, rises, left = bed.dives, bed.rises, scope["dives"]
    pairs = {
        "x": (bed.x, scope["x"][used]),
        "y": (bed.y, scope["y"][used]),
        "a": (bed.a, number[scope["fa"]]),
        "b": (bed.b, number[scope["fb"]]),
        "radius": (bed.radius, scope["radius"]),
        "kind": (bed.kind, scope["kind"]),
        "role": (bed.role, convert.ROLE_OF[scope["role"]]),
        "pathway": (bed.pathway, scope["unit"]),
        "factor": (bed.factor, np.maximum(scope["wide_v"], scope["wide_a"])),
        "name": (bed.name, scope["piece_hash"]),
        "strand": (bed.strand, scope["chain_hash"][scope["chain"]]),
        "lean": (bed.lean, scope["lean"][used]),
        "way_out": (bed.way_out, scope["cost_v"][used]),
        "on_edge": (bed.on_edge, scope["ring_node"][used]),
        "of_place": (bed.of_place, np.flatnonzero(used) < scope["n_sp"]),
        "depth": (bed.depth, depth[used]),
        "warp": (bed.warp, warp[used]),
        "the nodes of the tips that joined the bed above": (
            rises["node"].to_numpy(),
            number[scope["rn"]],
        ),
        "the places that a piece came to": (bed.place_node >= 0, nodes_of_places >= 0),
        "the nodes in the graph of the field": (node, scope["ids"][used]),
        "the nodes of the places in that graph": (
            np.where(bed.place_node >= 0, node[np.maximum(bed.place_node, 0)], -1),
            nodes_of_places,
        ),
        "the nodes of the tips that left the plane": (
            node[dives["node"].to_numpy()],
            left["id"],
        ),
        "the numbers of the strands": (strand, scope["chain"]),
        "the number of strands": (strands, scope["n_chain"]),
    }
    for column in ("x", "y", "hx", "hy"):
        pairs[f"dives.{column}"] = (dives[column].to_numpy(), left[column])
    for column in ("x", "y"):
        pairs[f"rises.{column}"] = (rises[column].to_numpy(), scope[column][scope["rn"]])
    differing = [
        said
        for what, (ours, theirs) in pairs.items()
        for said in differences(what, ours, theirs)
    ]
    counted = scope["stats"][scope["store"]]
    ours = {
        AS_THE_GENERATOR_COUNTS.get(name, name): count for name, count in bed.counts.items()
    }
    ours["length_mm"] = float(long(bed).sum())
    return differing + ([] if ours == counted else [f"counts: {ours} against {counted}"])


def a_scene_of_a_bed(number: int) -> dict[str, Any]:
    """What ``grow_bed`` is given in a scene that is made up by its number, for what
    the eyes of the reference do not have: places that stand at one point, to the bit
    or within a nanometre; places inside what is barred; vessels laid between places
    in chains that cross themselves; arms without an attribute; a bed without places,
    a part where no bed stands, no second wave; and every function of the place that
    a bed may be told or none of them. Drawn from a generator of the test."""
    draw = np.random.default_rng([4052, number])

    def chance(share: float) -> bool:
        return bool(draw.random() < share)

    bed = int(draw.integers(1, 4))
    x0, y0 = draw.uniform(-2.0, 2.0, 2)
    width, height = draw.uniform(0.35, 0.8, 2)
    box = (float(x0), float(x0 + width), float(y0), float(y0 + height))
    cx, cy = x0 + 0.5 * width, y0 + 0.5 * height
    base, waves = float(draw.uniform(8.0, 30.0)), draw.uniform(3.0, 9.0, 2)
    with_a_gap, barred = chance(0.5), chance(0.7)
    hole = (cx + draw.uniform(-0.2, 0.2) * width, cy + draw.uniform(-0.2, 0.2) * height)
    radius, band = float(draw.uniform(0.04, 0.12)), float(draw.uniform(0.004, 0.03))
    seam = x0 + 0.75 * width if chance(0.4) else None

    def length(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        asked = base * (1.0 + 0.4 * np.sin(waves[0] * x) * np.cos(waves[1] * y))
        return np.where(x - x0 < 0.2 * width, 1.0, asked) if with_a_gap else asked

    def on_the_seam(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.abs(np.asarray(x) - seam) < 0.02

    def barrier(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        depth, out_x, out_y = disc(hole, radius, band)(x, y)
        depth = depth if barred else np.zeros(np.shape(x))
        if seam is not None:
            depth = np.where(on_the_seam(x, y), np.maximum(depth, 1.0), depth)
        return depth, out_x, out_y

    standing = int(draw.integers(0, 12))
    count = int(draw.integers(0, 40)) if chance(0.85) else 0
    points: list[np.ndarray] = []
    for k in range(count):
        if k and chance(0.12):
            point = points[int(draw.integers(0, k))] + (1e-9 if chance(0.5) else 0.0)
        elif barred and chance(0.3):
            turn = draw.uniform(0.0, 2.0 * np.pi)
            out = radius + draw.uniform(-0.5, 1.5) * band
            point = np.array(hole) + out * np.array([np.cos(turn), np.sin(turn)])
        else:
            point = np.array([draw.uniform(box[0], box[1]), draw.uniform(box[2], box[3])])
        points.append(np.asarray(point, dtype=float))
    node = [
        int(draw.integers(0, standing)) if standing and chance(0.4) else -1 for _ in points
    ]
    what = draw.choice([PASSING, DRAINING, FEEDING], size=count, p=[0.3, 0.35, 0.35])
    port = draw.random(count) < 0.5

    laid: list[tuple[int, int, float, int, int, int]] = []
    for _ in range(int(draw.integers(0, 6)) if count > 1 else 0):
        many = int(draw.integers(2, min(count, 8) + 1))
        chain = draw.choice(count, size=many, replace=chance(0.2))
        for a, b in zip(chain[:-1].tolist(), chain[1:].tolist()):
            # two vessels between the same two places are told apart by the order of a
            # sort, which is no rule: a scene has one at most
            if a != b and {a, b} not in [{v[0], v[1]} for v in laid]:
                role = int(draw.choice([RING, COLLECTING, OF_A_BED]))
                lumen = float(draw.uniform(0.002, 0.01))
                laid.append((a, b, lumen, int(draw.integers(1, 4)), role))
                laid[-1] += (int(draw.integers(-1, 50)),)
    arms = [
        (float(draw.uniform(0.003, 0.008)), int(draw.integers(1, 3)))
        + (int(draw.choice([ARTERIOLE, VENULE])), int(draw.integers(0, 50)))
        for _ in range(int(draw.integers(0, 4)))
    ]
    tips: list[tuple[int, float, int, int, int]] = []
    for _ in range(int(draw.integers(0, 2 * count + 1)) if count else 0):
        attribute = int(draw.integers(0, len(arms))) if arms and chance(0.5) else -1
        free = int(draw.integers(0, 5)) if chance(0.4) else 0
        steps = int(draw.integers(1, 10)) if attribute >= 0 or chance(0.15) else 0
        tips.append((int(draw.integers(0, count)), float(draw.uniform(0.0, 2.0 * np.pi))))
        tips[-1] += (free, steps, attribute)
    places = places_at(
        np.array(points).reshape(-1, 2),
        what,
        port=port,
        node=np.array(node, dtype=np.int64),
        links=pd.DataFrame(laid, columns=["a", "b", "radius", "kind", "role", "pathway"]),
        tips=pd.DataFrame(tips, columns=["place", "angle", "free", "arm", "attribute"]),
        arms=pd.DataFrame(arms, columns=["radius", "kind", "role", "pathway"]),
    )

    def side(sign: float) -> beds.Mask:
        return lambda x, y: sign * (np.asarray(x) - cx) + 0.3 * (np.asarray(y) - cy) > 0

    changed: dict[str, Any] = {}
    if chance(0.2):
        changed["far"] = tuple(
            0.0 if k + 1 == bed else value for k, value in enumerate(bed_params.PARAMS["far"])
        )
    if chance(0.3) and bed < 3:
        leaves = int(chance(0.5))
        changed["dive"] = tuple(
            leaves if k + 1 == bed else value
            for k, value in enumerate(bed_params.PARAMS["dive"])
        )
    if chance(0.3):
        changed["gather"] = 0.2
    given = dict(
        key=tissue.seed_key(1000 + number),
        bed=bed,
        box=box,
        length=length,
        depth=lambda x, y: 0.05 + 0.01 * np.sin(5.0 * np.asarray(x)) + 0.002 * np.asarray(y),
        barrier=barrier,
        axis=a_swirl,
        places=places,
        params=bed_params.parameters(changed),
        lumen=float(draw.uniform(0.005, 0.008)),
        plateau=PLATEAU[bed],
        centre=hole if chance(0.6) else None,
        inner_limit=(
            (lambda direction: radius + 0.01 * np.cos(3.0 * np.asarray(direction)))
            if chance(0.7)
            else None
        ),
        can_dive=side(1.0) if chance(0.6) else None,
        rim=disc(hole, radius, 3.0 * band) if chance(0.5) and bed > 1 else None,
        rise=side(-1.0) if chance(0.5) else None,
        stop=on_the_seam if seam is not None else None,
        warp=(
            (
                lambda x, y: 0.15
                + 0.85
                * np.clip(
                    np.hypot(np.asarray(x) - hole[0], np.asarray(y) - hole[1]) / 0.3, 0, 1
                )
            )
            if chance(0.5)
            else None
        ),
    )
    return {name: value for name, value in given.items() if value is not None}


@pytest.mark.parametrize(
    "case",
    [f"the tissue of bed {bed}" for bed in (1, 2, 3)]
    + [f"scene {number}" for number in range(SCENES_OF_A_BED)],
)
def test_a_whole_bed_is_the_bed_of_the_generator_on_tissue_made_for_the_tests(
    case: str,
) -> None:
    """``grow_bed`` and the generator's function of that name, side by side on the same
    made-up tissue: every array of the bed that the package hands on is what the
    generator held where it handed its bed on, bit for bit, with the same counts. Held
    for the three whole beds that this file keeps as they are, which are thereby beds
    of the pattern, and for scenes with what the eyes of the reference lack."""
    pytest.importorskip("networkx")
    the_generator()
    kind, number = case.rsplit(" ", 1)
    pinned = kind == "the tissue of bed"
    given = all_of_a_bed(int(number)) if pinned else a_scene_of_a_bed(int(number))

    ours = beds.grow_bed(**given)
    with sources.prototype({"bedgrow": record_stages.with_records()["bedgrow"]}) as generator:
        scope, nodes_of_places = whole_bed_of_the_generator(generator, given)

    assert whole_bed_differences(ours, given["places"], scope, nodes_of_places) == []
    if pinned:
        assert facts_of(ours)["nodes"] == THE_BEDS_OF_AN_EYE[int(number)]["nodes"] > 1000


##############
# The module #
##############


def test_the_module_imports_tissue_alone_and_makes_no_generator() -> None:
    """It is given the rules that it reads and does not import the dictionary of the
    parameters; it leans on no library that the package does not require."""
    tree = ast.parse(Path(beds.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            imported.update(f"{node.module}.{alias.name}" for alias in node.names)
    of_the_package = {name for name in imported if name.startswith("vivarium")}
    assert of_the_package == {
        "vivarium_eye_vessels.retina.tissue",
        "vivarium_eye_vessels.retina.tissue.Box",
    }
    assert {"numpy", "scipy.spatial.cKDTree", "scipy.ndimage"} <= imported
    for name in imported:
        assert "random" not in name and "networkx" not in name, name
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 100, "the module was not read"
    assert not (names | attributes) & {"default_rng", "RandomState", "Generator", "random"}
    assert "bed_params" not in names | attributes
    # the functions of the place that a bed is told are four kinds, by their names
    assert {"Field", "Mask", "Barrier", "Axis"} <= set(vars(beds))


def test_no_test_of_this_file_stands_in_the_place_of_another() -> None:
    """Of two functions of one name in a file the second takes the place of the first,
    and a test that is hidden so is never run."""
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    names = [node.name for node in tree.body if isinstance(node, ast.FunctionDef)]
    assert len(names) > 150, "the file was not read"
    assert sorted(name for name in set(names) if names.count(name) > 1) == []
