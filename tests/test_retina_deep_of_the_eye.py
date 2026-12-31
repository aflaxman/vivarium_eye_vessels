"""The deep bed of one eye beside that of another (``deep_eyes_differ``): which numbers an eye has
for itself, that every field of the eye has the same, what stays as it is without the switch, and
the two rules of the ways that came with it, the power of ``downhill_across`` and the least length
of a way (``downhill_shortest_mm``), each worked out a second time here.

The fields are those of the eye 12 of the session, at the fovea. Nothing is downloaded, and no test
reads a file from outside the package.
"""

import dataclasses
from collections.abc import Iterator
from typing import Any

import numpy as np
import pandas as pd
import pytest

from vivarium_eye_vessels.retina import (
    bed_params,
    capillaries,
    downhill,
    interchange,
    tissue,
)

ON = {"side_trees": 1, "deep_eyes_differ": 1, "halo": 1.85}
# Two fields of the eye that overlap in a square of 0.4 mm.
FIELDS = ((0.9, -0.3), (1.2, 0.0))
SIDE = 0.7
A_LINE_OF = 0.005  # mm: the cells in which the rules of the ways are asked here


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process."""
    with np.errstate(all="raise"):
        yield


def of_the_seed(seed: int) -> list[bool]:
    """Which entries an eye has at their second value, by the hash of the eye."""
    key = tissue.seed_key(seed)
    stream = tissue.STREAMS["deep_of_the_eye"]
    return [
        bool(tissue.hash01(key, stream, np.array([place]))[0] >= 0.5)
        for place in range(len(bed_params.DEEP_OF_AN_EYE))
    ]


def test_every_entry_has_parameters_of_the_deep_bed_with_two_values_that_a_field_takes() -> (
    None
):
    """No parameter stands in two entries, each has the kind and the length of its default,
    and a field can be built with the first of all, with the second of all, and with every
    choice of the two entries by which the ways read."""
    names = [name for entry in bed_params.DEEP_OF_AN_EYE for name in entry]
    assert len(names) == len(set(names)) == 30 and len(bed_params.DEEP_OF_AN_EYE) == 25
    for entry in bed_params.DEEP_OF_AN_EYE:
        for name, values in entry.items():
            assert len(values) == 2
            for value in values:
                assert bed_params.parameters({name: value})[name] == value
    capillaries.check_parameters(ON)
    with pytest.raises(ValueError, match="'halo' of the capillary beds is 1.81 mm.*1.813 mm"):
        capillaries.check_parameters({**ON, "halo": 1.81})
    # without side trees the switch says nothing
    capillaries.check_parameters({"deep_eyes_differ": 1, "halo": 1.2})


def test_an_eye_has_the_first_or_the_second_value_and_keeps_what_it_was_given() -> None:
    """The number that somebody gave stands, and so does every parameter of no entry."""
    given = bed_params.parameters({**ON, "deep_line_gap": 0.8})
    second = of_the_seed(12)
    assert 0 < sum(second) < len(second)
    own = bed_params.of_the_deep_bed(given, second)
    expected = dict(given)
    for entry, takes_the_second in zip(bed_params.DEEP_OF_AN_EYE, second):
        for name, values in entry.items():
            expected[name] = values[takes_the_second]
    expected["deep_line_gap"] = 0.8
    assert own == expected and own is not given
    with pytest.raises(ValueError):
        bed_params.of_the_deep_bed(given, second[1:])


def test_about_half_of_the_eyes_have_either_value_and_no_two_entries_go_together() -> None:
    """Over 2,000 seeds; the least and the most of 24 shares, and of 276 pairs of them, are
    held to five of their standard errors."""
    drawn = np.array([of_the_seed(seed)[:24] for seed in range(2000)], dtype=float)
    assert np.abs(drawn.mean(axis=0) - 0.5).max() < 5 * 0.5 / np.sqrt(2000)
    alike = np.corrcoef(drawn.T) - np.eye(24)
    assert np.abs(alike).max() < 5 / np.sqrt(2000)


@pytest.fixture(scope="module")
def fields(capillary_eye: Any) -> list[Any]:
    """The two fields with the numbers of the eye."""
    with np.errstate(all="raise"):
        return [capillaries.network(*capillary_eye, at, SIDE, ON) for at in FIELDS]


def pieces_within(network: Any, box: tuple[float, float, float, float]) -> pd.DataFrame:
    """The pieces of a network both of whose ends lie in a box, by the places of their ends to
    a nanometre, their lumen and their bed, sorted."""
    nodes, segments = network[0], network[1]
    x, y, z = (nodes[name].to_numpy() for name in ("x", "y", "depth"))
    a, b = (segments[name].to_numpy() for name in ("a", "b"))
    x0, x1, y0, y1 = box
    within = (x > x0) & (x < x1) & (y > y0) & (y < y1)
    of = within[a] & within[b]
    ends = np.stack([np.column_stack([v[a[of]], v[b[of]]]) for v in (x, y, z)], axis=-1)
    ends = np.round(ends, 6) + 0.0
    turned = [tuple(map(tuple, sorted(piece.tolist()))) for piece in ends]
    return pd.DataFrame(
        {
            "ends": turned,
            "radius": np.round(segments["radius"].to_numpy()[of], 9),
            "bed": segments["bed"].to_numpy()[of],
        }
    ).sort_values("ends", ignore_index=True)


def test_two_fields_of_an_eye_hold_the_same_vessels_where_they_overlap(
    fields: list[Any],
) -> None:
    """The numbers belong to the eye: in what the two fields proper have in common every piece
    of the one is in the other, of the same lumen and of the same bed."""
    half = SIDE / 2
    box = (
        max(x for x, _ in FIELDS) - half,
        min(x for x, _ in FIELDS) + half,
        max(y for _, y in FIELDS) - half,
        min(y for _, y in FIELDS) + half,
    )
    one, other = (pieces_within(network, box) for network in fields)
    assert (one["bed"] == 3).sum() > 200
    pd.testing.assert_frame_equal(one, other)


def test_a_field_says_its_numbers_and_is_a_network(fields: list[Any]) -> None:
    """The description holds the parameters that were given and, under the side trees, those
    of the deep bed that are the eye's own; the exchange format takes the network."""
    given = bed_params.parameters(ON)
    own = bed_params.of_the_deep_bed(given, of_the_seed(12))
    for network in fields:
        described = network[2]
        interchange.validate(*network)
        assert described["parameters"]["fields"]["deep_line_gap"] == given["deep_line_gap"]
        assert described["parameters"]["fields"]["deep_eyes_differ"] == 1
        said = described["side_trees"]["deep_of_the_eye"]
        assert set(said) == {name for entry in bed_params.DEEP_OF_AN_EYE for name in entry}
        for name, value in said.items():
            assert np.array_equal(value, own[name]), name


def test_the_beds_above_are_built_with_the_parameters_that_were_given(
    capillary_eye: Any, fields: list[Any]
) -> None:
    """Without the switch the field has another deep bed, and the lines and the trees above it
    are laid as they were: their counts are the same."""
    plain = capillaries.network(
        *capillary_eye, FIELDS[0], SIDE, {**ON, "deep_eyes_differ": 0}
    )
    with_it, without = (network[2]["side_trees"] for network in (fields[0], plain))
    assert "deep_of_the_eye" not in without
    alike = [name for name in without if with_it[name] == without[name]]
    assert "forest" in alike
    of_lines = [
        name
        for name in without
        if name.startswith("lines") and name != "lines_from_the_disc_radii"
    ]
    differ = [name for name in of_lines if name not in alike]
    assert len(of_lines) == 3 and differ == ["lines_of_the_deep_bed"]


def test_the_share_of_the_free_direction_falls_with_the_power_across() -> None:
    """At a place out of hold the way is the free direction and the way to the foot, mixed by
    the cosine between the two to the power ``across``; with 0 it is the free one alone."""
    turn = np.radians(np.array([[0.0, 30.0, 60.0, 80.0, 100.0, 150.0]]))
    shape = turn.shape
    yes = np.ones(shape, dtype=bool)
    flow = downhill.Flow(np.zeros(shape), yes, yes, ~yes)
    for across in (0.0, 0.02, 0.15, 1.0):
        rule = dataclasses.replace(downhill.Rule(), across=across)
        found = downhill.let_go(flow, np.zeros(shape), turn, np.ones(shape), rule)
        for free, angle in zip(turn[0], found[0]):
            share = abs(np.cos(free)) ** across
            sense = 1.0 if np.cos(free) >= 0 else -1.0
            x = share * sense * np.cos(free) + 1.0 - share
            y = share * sense * np.sin(free)
            assert angle == pytest.approx(np.arctan2(y, x), abs=1e-12)


def lines_by_hand(onto: np.ndarray, line: np.ndarray, cells: int) -> np.ndarray:
    """The ways of at least ``cells`` steps, one after another: from the longest down, a way is
    followed from where it begins to a cell that a longer one has, and stays if it has run so
    many steps by then, or as many as that to its end."""
    count = onto.size
    onto, line = onto.ravel(), line.ravel()
    before: list[list[int]] = [[] for _ in range(count)]
    for cell in np.flatnonzero(line & (onto >= 0)):
        before[onto[cell]].append(int(cell))

    def come(cell: int) -> int:
        """Steps of the longest way to a cell, counted to ``cells``."""
        return min(max((come(up) + 1 for up in before[cell]), default=0), cells)

    kept = np.zeros(count, dtype=bool)
    for end in np.flatnonzero(line):
        if come(int(end)) < cells:
            continue
        cell = int(end)
        kept[cell] = True
        while come(cell) and come(cell) <= cells and before[cell]:
            cell = max(before[cell], key=lambda up: (come(up), -up))
            kept[cell] = True
    return kept


def test_a_way_that_has_run_less_far_than_the_least_is_left_out() -> None:
    """On trees of ways drawn at random down a lattice: what stays is every way that has run
    through so many cells where it joins another, with its beginning, and none that has not.
    """
    rng = np.random.default_rng(3)
    for cells in (1, 2, 4, 7):
        rows, columns = 30, 25
        number = np.arange(rows * columns).reshape(rows, columns)
        onto = np.full((rows, columns), -1)
        step = rng.integers(-1, 2, size=(rows - 1, columns))
        ahead = np.clip(np.arange(columns) + step, 0, columns - 1)
        onto[:-1] = number[1:][np.arange(rows - 1)[:, None], ahead]
        begins = rng.random((rows, columns)) < 0.03
        line = begins.copy()
        for row in range(rows - 1):
            line[row + 1][ahead[row][line[row]]] = True
        found = downhill._without_short_ways(line, onto, cells)
        assert (found <= line).all() and found.any()
        assert np.array_equal(found.ravel(), lines_by_hand(onto, line, cells))


@pytest.mark.parametrize("least_mm", [0.02, 0.1])
def test_a_rule_reads_farther_by_the_ways_that_it_leaves_out(least_mm: float) -> None:
    """A step goes on by 1.2 sides of a cell in the mean, a way is asked for so many whole
    steps, and as many cells to either side of a place can decide about it, each as far away as
    the corner of a cell. With 0 the reach is that of before."""
    plain = downhill.Rule()
    steps = round(least_mm / (1.2 * A_LINE_OF))
    longer = dataclasses.replace(plain, shortest_mm=least_mm)
    more = longer.upstream(A_LINE_OF) - plain.upstream(A_LINE_OF)
    assert more == pytest.approx(2 * steps * np.sqrt(2.0) * A_LINE_OF)
    for wrong in ({"shortest_mm": 0.31}, {"across": 1.01}, {"across": -0.01}):
        with pytest.raises(ValueError, match=next(iter(wrong))):
            dataclasses.replace(plain, **wrong)
