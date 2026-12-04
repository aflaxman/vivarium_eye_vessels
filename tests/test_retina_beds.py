"""The growth of one planar capillary bed, and the graph that growth leaves.

A bed is held to its rules here, on tissue that the tests make up: squares without a
retina, with the seeds, the tips, the places of the second wave and the functions of the
place that a test needs. Three things are asked of growth above all. What stands at a
place does not depend on the box that was grown: the seeds and the grown bed of a box
are those of a larger box, to the last bit and in the same order, away from the border.
What may not be entered is not entered. And every tip ends in one of the ways that the
rules name. The functions that work on the graph are held to graphs drawn by hand whose
answer is known.

The boxes are not square about the origin, so that a box read as x0, y0, x1, y1 where it
is x0, x1, y0, y1 is another piece of tissue and fails.
"""

import ast
import random
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import bed_params, beds, tissue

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
    assert len(beds.GROW_NAMES) == len(set(beds.GROW_NAMES)) == 52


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


@pytest.mark.parametrize("bed", [0, 4, -1, True, 1.5, "1", None])
def test_only_the_three_planar_beds_have_rules(bed: Any) -> None:
    with pytest.raises(ValueError, match="1 .superficial., 2 .intermediate. and 3 .deep."):
        beds.rules(bed_params.PARAMS, bed)


def test_a_dictionary_without_a_rule_or_with_a_rule_of_another_length_is_refused() -> None:
    without = {name: value for name, value in bed_params.PARAMS.items() if name != "reach"}
    with pytest.raises(ValueError, match="lack these rules of a tip: .'reach'."):
        beds.rules(without, 1)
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
    record_property: Callable[[str, Any], None],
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

    # reported and not asserted: how far inside the smaller box the first difference lies
    def places(bed: dict[str, Any]) -> set[tuple[float, float]]:
        inside = deep(bed, 0.0)
        return set(zip(bed["x"][inside].tolist(), bed["y"][inside].tolist()))

    differing = np.array(sorted(places(small) ^ places(large)))
    deepest = float(depth_inside(FIELD, differing[:, 0], differing[:, 1]).max())
    record_property("deepest_difference_inside_the_smaller_box_mm", round(deepest, 4))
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


def test_the_functions_of_the_graph_refuse_a_piece_without_its_nodes() -> None:
    x, y = np.zeros(3), np.zeros(3)
    for a, b in ((np.array([0]), np.array([3])), (np.array([-1]), np.array([1]))):
        for call in (
            lambda: beds.resolve_crossings(x, y, a, b),
            lambda: beds.split_junctions(x, y, a, b),
            lambda: beds.chains(3, a, b),
            lambda: beds.faces(x, y, a, b),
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
