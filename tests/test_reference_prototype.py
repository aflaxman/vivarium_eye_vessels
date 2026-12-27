"""The harness that holds the capillary beds of the package against the prototype's.

The pattern of the beds was grown and measured with a prototype before the package had
it, and ``tests/reference`` is what holds the two together: where the prototype's files
lie and that they are the files that were copied, its code as modules that run, its
networks as tables of the exchange format, the comparison of two networks and the
records of what it made at every stage of a build.

The first half of this file holds that harness to networks, records and a stand-in for
the prototype that are made up here, small enough to be read, so that it is tested
where the reference is not. The second half holds it to the reference itself: the
files in ``capillary_reference`` of the data directory, which are not distributed. A
test of that half is skipped where a file that it needs is absent, with the name of the
file, and fails where a file is there with other bytes than those that were copied.
Tests that run the prototype also need ``networkx``, which the package does not
require. A test that holds a run to the saved bytes is skipped where numpy computes
with other instructions than where the reference was made: there the prototype itself
grows another network.

Among the runs of the prototype are those with functions of the package in the place
of its own: the hashes and the noises of ``tissue``, the grower of ``beds``, the plan of
``wiring``, the drawn vessels and the fields of ``fields``, and the bed of the nerve
fibre layer through the interface of ``nerve_fibre``, as the prototype's own rule lays
it and as the rule of the package does. The adapters that put them there stand here;
they translate arguments and results and hold no rule.

What a build of the package is fed when it is held against a reference network (the
layer model and the plan with the prototype's numbers, the prototype's bed of the nerve
fibre layer, and its draws for the rule of the package for that bed) is held twice: to
the stand-in, where what it is given is known, and to the prototype itself, whose
layers, plan and bed it has to give.
"""

import contextlib
import dataclasses
import hashlib
import json
import math
import pickle
import shutil
import sys
import types
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from reference import compare, convert, record_stages, remake, sources

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    beds,
    fields,
    interchange,
    layers,
    nerve_fibre,
    network,
    plexus,
    tissue,
    whatever_numpy_reports,
    wiring,
)
from vivarium_eye_vessels.vnv import capillary_anatomy

REPOSITORY = Path(__file__).resolve().parent.parent

# What the prototype saved for the three eyes of the reference test: nodes, pieces and
# drawn pieces of each network, and the points of its declared outline.
THE_NETWORKS = {
    6001: (147930, 155275, 10966, 59),
    6002: (137179, 143623, 9863, 72),
    6003: (132259, 138471, 10256, 68),
}


# ----------------------------------------------------------------------------
# a network made by hand, as the prototype would have saved it
# ----------------------------------------------------------------------------
FIELD = {"centre": [0.0, 0.0], "side": 1.0, "margin": 0.2}
HALF = 0.7
# x, y, depth of the nodes
PLACES = (
    (-0.50, 0.00, 0.0200),  # 0: on a drawn artery, where row 1 of the node table is
    (-0.40, 0.00, 0.0210),  # 1: its end, where row 2 is
    (-0.40, 0.10, 0.0500),  # 2
    (-0.30, 0.10, 0.0510),  # 3
    (-0.30, 0.00, 0.0520),  # 4
    (0.10, 0.05, 0.0450),  # 5: the ring
    (0.10, -0.05, 0.0460),  # 6
    (-0.05, 0.00, 0.0470),  # 7
    (-0.30, -0.10, 0.0900),  # 8: where row 3 of the node table is, with no drawn piece
    (-0.45, 0.00, 0.0205),  # 9: on the drawn artery between two rows
)
# a, b, radius, kind, bed, role as the prototype numbers it, unit, link
PIECES = (
    (1, 9, 0.0100, 1, 1, 0, -1, 100),  # drawn, from the row towards its parent
    (9, 0, 0.0100, 1, 1, 0, -1, 101),
    (1, 2, 0.0030, 3, 1, 3, -1, 0),
    (2, 3, 0.0030, 3, 1, 3, -1, 0),
    (3, 4, 0.0031, 3, 1, 3, -1, 1),
    (4, 1, 0.0031, 3, 1, 3, -1, 1),
    (5, 6, 0.0032, 3, 1, 4, -1, 2),
    (6, 7, 0.0032, 3, 1, 4, -1, 2),
    (7, 5, 0.0032, 3, 1, 4, -1, 2),
    (4, 8, 0.0050, 2, 3, 2, 3, 3),
    (3, 8, 0.0050, 2, 3, 2, 3, 4),
    (2, 8, 0.0045, 2, 3, 2, 4, 5),
)
# pieces whose middles lie on the border of what is saved, each with two nodes of its own
AT_THE_BORDER = tuple(
    ((0.69, y, 0.05), (0.71, y, 0.05), (0.0030, 3, 1, 3, -1, 6 + k))
    for k, y in enumerate((0.5, 0.3, 0.1, -0.1))
)
OUTLINE = tuple(
    (0.09 * math.cos(math.radians(angle)), 0.07 * math.sin(math.radians(angle)))
    for angle in range(0, 360, 30)
)
CROSSINGS = (
    {"x": 0.2, "y": 0.3, "artery_on_top": True},
    {"x": -0.2, "y": 0.4, "artery_on_top": False},
)
# the anatomy of the eye as the prototype wrote it into a description: the landmarks of
# the node table, the traits of the eye among them
ANATOMY = {
    "disc": [4.5, 0.5],
    "disc_radius": 0.9,
    "fovea": [0.0, 0.0],
    "cup_radius": 0.35,
    "eye": {"caliber": 1.02, "vein_to_artery": 0.98, "faz_radius": 0.3},
}
WIRING = {
    "reach_mm": 0.5,
    "vessels_on_no_way_taken_out": 7,
    "widest_branch_taken_out_mm": 0.31,
    "their_length_mm": 1.5,
    "share_of_the_length_not_drawn": 0.02,
    "by_bed_mm": {"0": 0.0, "1": 0.5, "2": 0.6, "3": 0.3, "4": 0.1},
    "ring_pieces_taken_out": 0,
    "left_standing_on_no_way_in_the_built_box": {"vessels": 1, "mm": 0.6},
    "taken_out_of_what_is_saved_mm": 0.25,
    "share_of_the_length_not_drawn_in_what_is_saved": 0.004,
    "left_standing_on_no_way_in_what_is_saved": {"pieces": 0, "mm": 0.0, "by_bed": {}},
    "what_is_saved_decided_otherwise_with_a_box_smaller_by_mm": {
        "0.3": {"pieces": 0, "mm": 0.0, "by_bed": {}, "where": []}
    },
    "seconds": 0.1,
    "tips": 12,
    "tips_bare": 3,
    "tips_tied": 2,
    "tips_left_bare": 1,
}
# the node table of the eye of that network, and what a growth state says of its retina
NODE_TABLE = pd.DataFrame(
    {
        "x": [-0.60, -0.50, -0.40, -0.30],
        "y": [0.00, 0.00, 0.00, -0.10],
        "z": 0.0,
        "parent": [-1, 0, 1, -1],
        "radius": [0.0120, 0.0110, 0.0100, 0.0080],
        "vtype": [1, 1, 1, 2],
        "layer": 0,
        "link": -1,
        "flow": [3.0, 2.0, 1.0, 1.0],
        "site": [0, 1, 2, 3],
    }
)
STATE = {"params": {"fine_axes": (11.2, 8.8)}}
# the six surfaces of a layer file of the prototype
ITS_SURFACES = ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe")


def surface(number: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The depth of a made-up surface at the points of a grid, as a layer file holds it."""
    grid_x, grid_y = np.meshgrid(x, y)
    return (0.03 * (number + 1) + 0.004 * grid_x - 0.003 * grid_y).astype(np.float32)


def save_by_hand(prefix: Path, at_the_border: int = 0, **changes: Any) -> Path:
    """Write the network made by hand as the four files of the prototype, with so many
    pieces on the border of what is saved and with entries of its description changed."""
    places, pieces = list(PLACES), list(PIECES)
    for first, second, labels in AT_THE_BORDER[:at_the_border]:
        pieces.append((len(places), len(places) + 1, *labels))
        places += [first, second]
    nodes = pd.DataFrame(places, columns=["x", "y", "depth"]).assign(pressure=np.nan)
    nodes.index.name = "node"
    a, b, radius, kind, bed, role, unit, link = zip(*pieces)
    segments = pd.DataFrame(
        {
            "a": np.array(a, np.int64),
            "b": np.array(b, np.int64),
            "radius": radius,
            "kind": np.array(kind, np.int8),
            "bed": np.array(bed, np.int8),
            "flow": np.nan,
            "speed": np.nan,
            "role": np.array(role, np.int8),
            "unit": np.array(unit, np.int32),
            "link": np.array(link, np.int32),
        }
    )
    meta = {
        "what": "made by hand",
        "seed": 5,
        "field": FIELD,
        "built": {"halo": 0.2, "flow_solved": False},
        "growth": {"wiring": WIRING},
        "anat": ANATOMY,
        "traits": {"t_crit": 70.0},
        "avascular_zone_outline_mm": [list(point) for point in OUTLINE],
        "roles": list(convert.PROTOTYPE_ROLES),
        "units": [
            {
                "index": 3,
                "vessel": 2,
                "pattern": "SD",
                "x": -0.3,
                "y": -0.1,
                "flow_mm3_s": 1e-4,
            },
            {
                "index": 4,
                "vessel": 2,
                "pattern": "D",
                "x": -0.3,
                "y": -0.1,
                "flow_mm3_s": 2e-4,
            },
        ],
        "crossings": list(CROSSINGS),
        **changes,
    }
    prefix.parent.mkdir(parents=True, exist_ok=True)
    nodes.to_parquet(f"{prefix}_nodes.parquet")
    segments.to_parquet(f"{prefix}_segments.parquet")
    Path(f"{prefix}.json").write_text(json.dumps(meta), encoding="utf-8")
    # as the prototype wrote it: over its built box, from the corner
    axis = np.arange(-0.9, 0.9 + 0.01, 0.02)
    surfaces = {name: surface(k, axis, axis) for k, name in enumerate(ITS_SURFACES)}
    np.savez_compressed(f"{prefix}_layers.npz", x=axis, y=axis, **surfaces)
    return prefix


def in_the_format(seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """The network made by hand as another generator would give it in the format: its
    rows in another order, its nodes numbered otherwise, its roles and its pathways by
    other numbers. Only the columns that a comparison reads are there."""
    shuffled = np.random.default_rng(seed)
    order = shuffled.permutation(len(PLACES))
    number = np.empty(len(PLACES), dtype=np.int64)
    number[order] = np.arange(len(PLACES))
    nodes = pd.DataFrame(np.array(PLACES)[order], columns=["x", "y", "depth"])
    a, b, radius, kind, bed, role, unit, _ = (np.array(column) for column in zip(*PIECES))
    turn = shuffled.random(len(a)) < 0.5
    segments = pd.DataFrame(
        {
            "a": number[np.where(turn, b, a)],
            "b": number[np.where(turn, a, b)],
            "radius": radius,
            "kind": kind,
            "bed": bed,
            "role": convert.ROLE_OF[role],
            "pathway": np.where(unit >= 0, 1000 - 7 * unit, -1),
        }
    )
    segments = segments.iloc[shuffled.permutation(len(segments))].reset_index(drop=True)
    ring = np.array(PLACES)[[5, 6, 7], :2]
    meta = {
        "avascular_zone": {"outline_mm": ring.tolist()},
        "crossings": [dict(crossing) for crossing in reversed(CROSSINGS)],
    }
    return nodes, segments, meta


def a_layer_grid() -> dict[str, np.ndarray]:
    """The layer grid of the format over the field made by hand, with the surfaces that
    the prototype's file holds and Bruch's membrane under its own name."""
    axis = 0.02 * np.arange(-35, 36)
    grid = {"x": axis, "y": axis.copy()}
    for k, name in enumerate(compare.SHARED_SURFACES):
        grid[name] = surface(k, axis, axis)
    return grid


def test_two_networks_that_are_one_are_equal(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    for seed in range(3):
        nodes, segments, meta = in_the_format(seed)

        report = compare.compare(
            nodes, segments, meta, a_layer_grid(), prefix, outline=np.array(OUTLINE)
        )

        assert report.equal, str(report)
        assert [equality.name for equality in report.equalities] == [
            "Q2",
            "Q3",
            "Q4",
            "Q5",
            "Q6 surfaces",
            "Q6 outline",
            "Q6 ring",
            "Q6 crossings",
        ]
        assert report.holds("Q2", "Q3", "Q4", "Q5", "Q6")
        assert not report.notes
        assert "DOES NOT HOLD" not in str(report)


def test_what_was_not_compared_is_not_equal(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, meta = in_the_format()

    report = compare.compare(nodes, segments, meta, None, prefix)

    assert not report.equal
    assert report.holds("Q2", "Q3", "Q4", "Q5")
    assert not report.holds("Q6")
    by_name = {equality.name: equality for equality in report.equalities}
    assert by_name["Q6 surfaces"].holds is None and by_name["Q6 outline"].holds is None
    assert by_name["Q6 ring"].holds is True and by_name["Q6 crossings"].holds is True
    assert "not compared. No layer grid was given." in str(report)
    with pytest.raises(ValueError, match="no equality 'Q7'"):
        report.holds("Q7")


def difference(
    tmp_path: Path, change: Callable[[pd.DataFrame, pd.DataFrame, dict[str, Any]], None]
) -> compare.Report:
    """What a comparison finds when the network made by hand is changed in one thing."""
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, meta = in_the_format()
    change(nodes, segments, meta)
    return compare.compare(
        nodes, segments, meta, a_layer_grid(), prefix, outline=np.array(OUTLINE)
    )


def the_piece(segments: pd.DataFrame, radius: float) -> int:
    """The row of the first piece of the network made by hand with that radius."""
    return int(np.flatnonzero(segments["radius"].to_numpy() == radius)[0])


def test_a_node_that_is_moved_is_found_and_named(tmp_path: Path) -> None:
    def moved(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        nodes.loc[nodes["depth"] == 0.0500, "x"] += 1e-6

    report = difference(tmp_path, moved)

    assert not report.holds("Q2") and not report.holds("Q3")
    assert report.holds("Q4", "Q5")
    said = str(report)
    assert "1 nodes of this network have no node of the other within 1e-09 mm" in said
    assert f"at ({-0.40 + 1e-6!r}, 0.1, 0.05)" in said and "at (-0.4, 0.1, 0.05)" in said
    # its three pieces are in each network alone: two capillaries and a venule
    assert "3 pieces of this network alone: 2 of bed 1, role 7, 1 of bed 3, role 3" in said
    assert "3 pieces of the reference alone: 2 of bed 1, role 7, 1 of bed 3, role 3" in said
    assert "The nearest to the fovea at (-0.35, 0.0, " in said
    assert "(capillary of a bed)" in said and "(venule of a bed)" in said


def test_a_node_that_is_moved_by_a_last_digit_is_the_same_node(tmp_path: Path) -> None:
    def moved(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        nodes["x"] += 3e-10
        nodes["depth"] -= 2e-10

    assert difference(tmp_path, moved).equal


def test_a_lumen_that_is_changed_is_found_with_both_values(tmp_path: Path) -> None:
    def wider(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        segments.loc[the_piece(segments, 0.0045), "radius"] += 1e-9

    report = difference(tmp_path, wider)

    assert not report.holds("Q4") and report.holds("Q2", "Q3", "Q5", "Q6")
    assert "1 differ in their radius by more than 1e-12 mm" in str(report)
    assert f"radius {0.0045 + 1e-9!r} against 0.0045" in str(report)

    def hardly(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        segments.loc[the_piece(segments, 0.0045), "radius"] += 5e-13

    assert difference(tmp_path, hardly).equal


@pytest.mark.parametrize(
    "label, other, said",
    [
        ("role", 9, "role 9 against 7"),
        ("kind", 2, "kind 2 against 3"),
        ("bed", 2, "bed 2 against 1"),
    ],
)
def test_a_label_that_is_changed_is_found_with_both_values(
    tmp_path: Path, label: str, other: int, said: str
) -> None:
    def relabelled(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        segments.loc[the_piece(segments, 0.0030 if label != "bed" else 0.0031), label] = other

    report = difference(tmp_path, relabelled)

    assert not report.holds("Q5") and report.holds("Q2", "Q3", "Q4")
    assert f"matched pieces differ in their {label}" in str(report)
    assert said in str(report)


def test_pathways_have_to_cut_the_pieces_into_the_same_groups(tmp_path: Path) -> None:
    def renamed(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        segments["pathway"] = np.where(segments["pathway"] >= 0, segments["pathway"] + 99, -1)

    def split(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        segments.loc[(segments["radius"] == 0.0050).idxmax(), "pathway"] = 5

    def joined(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        segments.loc[segments["pathway"] >= 0, "pathway"] = 5

    def without(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        segments.loc[the_piece(segments, 0.0045), "pathway"] = -1

    assert difference(tmp_path, renamed).equal
    for change, said in (
        (split, "1 pathways of the reference are several pathways of this network"),
        (joined, "1 pathways of this network are several pathways of the reference"),
        (without, "1 matched pieces have a pathway in one network and none in the other"),
    ):
        report = difference(tmp_path, change)
        assert not report.holds("Q5") and report.holds("Q2", "Q3", "Q4"), change
        assert said in str(report)


def test_a_piece_that_is_missing_or_too_many_is_found(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, meta = in_the_format()

    fewer = segments.drop(index=the_piece(segments, 0.0045))
    report = compare.compare(nodes, fewer, meta, None, prefix)
    assert not report.holds("Q3") and report.holds("Q2", "Q4", "Q5")
    assert "11 pieces against 12 of the reference" in str(report)
    assert "1 pieces of the reference alone: 1 of bed 3, role 3" in str(report)

    twice = pd.concat([segments, segments.iloc[[the_piece(segments, 0.0045)]]])
    report = compare.compare(nodes, twice, meta, None, prefix)
    assert not report.holds("Q3") and report.holds("Q2", "Q4", "Q5")
    assert "1 pieces of the reference are matched by several pieces of this network" in str(
        report
    )


def test_a_piece_on_the_border_of_what_is_saved_may_be_in_one_network_alone(
    tmp_path: Path,
) -> None:
    nodes, segments, meta = in_the_format()
    grid, outline = a_layer_grid(), np.array(OUTLINE)

    one = save_by_hand(tmp_path / "one", at_the_border=1)
    report = compare.compare(nodes, segments, meta, grid, one, outline=outline)
    assert report.equal, str(report)
    assert report.notes == (
        "1 pieces are in one network alone within 1e-06 mm of the border of what is saved "
        "(0 of this network, 1 of the reference): allowed for.",
    )

    three = save_by_hand(tmp_path / "three", at_the_border=3)
    assert compare.compare(nodes, segments, meta, grid, three, outline=outline).equal

    four = save_by_hand(tmp_path / "four", at_the_border=4)
    report = compare.compare(nodes, segments, meta, grid, four, outline=outline)
    assert not report.holds("Q3") and report.holds("Q2")
    assert "4 pieces are in one network alone" in str(report) and "3 are allowed" in str(
        report
    )


def test_a_piece_that_is_alone_inside_what_is_saved_is_not_allowed_for(
    tmp_path: Path,
) -> None:
    def more(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        nodes.loc[len(nodes)] = (0.30, 0.30, 0.05)
        nodes.loc[len(nodes)] = (0.31, 0.30, 0.05)
        segments.loc[len(segments)] = segments.loc[the_piece(segments, 0.0030)]
        segments.loc[len(segments) - 1, ["a", "b"]] = (len(nodes) - 2, len(nodes) - 1)

    report = difference(tmp_path, more)

    assert not report.holds("Q2") and not report.holds("Q3")
    assert "2 nodes of this network have no node of the other" in str(report)
    assert "1 pieces of this network alone: 1 of bed 1, role 7" in str(report)


def test_the_surfaces_are_held_on_the_points_of_the_layer_grid(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, meta = in_the_format()

    def surfaces(grid: dict[str, np.ndarray]) -> compare.Equality:
        report = compare.compare(nodes, segments, meta, grid, prefix)
        return {equality.name: equality for equality in report.equalities}["Q6 surfaces"]

    held = surfaces(a_layer_grid())
    assert held.holds is True and held.found == "6 boundaries on 5041 grid points."
    # the surfaces that only the format has are not compared
    more = a_layer_grid()
    more["z_ilm"] = np.zeros_like(more["z_bm"])
    more["z_ez"] = more["z_bm"] - np.float32(0.01)
    assert surfaces(more).holds is True

    lower = a_layer_grid()
    lower["z_bm"][3, 5] += np.float32(1e-6)
    found = surfaces(lower)
    assert found.holds is False
    assert "z_bm differs from the reference's z_rpe at 1 grid points" in found.found
    assert f"x = {0.02 * -30!r}, y = {0.02 * -32!r}" in found.found

    last_digit = a_layer_grid()
    last_digit["z_gcl_ipl"][0, 0] = np.nextafter(last_digit["z_gcl_ipl"][0, 0], np.float32(1))
    assert surfaces(last_digit).holds is True

    shifted = a_layer_grid()
    shifted["x"] = shifted["x"] + 1e-6
    found = surfaces(shifted)
    assert found.holds is False
    assert "71 of the 71 x of the layer grid have no x of the reference" in found.found


def test_the_declared_outline_is_held_point_for_point(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, meta = in_the_format()

    def outline(points: np.ndarray) -> compare.Equality:
        report = compare.compare(nodes, segments, meta, None, prefix, outline=points)
        return {equality.name: equality for equality in report.equalities}["Q6 outline"]

    assert outline(np.array(OUTLINE) + 4e-10).holds is True
    moved = np.array(OUTLINE)
    moved[4, 1] += 1e-6
    found = outline(moved)
    assert found.holds is False and "the first is point 4" in found.found
    found = outline(np.array(OUTLINE)[:-1])
    assert found.holds is False and found.found == "11 points against 12 of the reference."
    # the same points from another beginning are not the same outline
    assert outline(np.roll(np.array(OUTLINE), 1, axis=0)).holds is False


def test_the_label_of_the_zone_runs_through_the_nodes_of_the_ring(tmp_path: Path) -> None:
    def beside(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        meta["avascular_zone"]["outline_mm"][1][0] += 1e-6

    def none(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        meta["avascular_zone"]["outline_mm"] = None

    def outside(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        meta["avascular_zone"]["outline_mm"].append([5.0, 5.0])

    report = difference(tmp_path, beside)
    assert not report.holds("Q6") and report.holds("Q2", "Q3", "Q4", "Q5")
    assert "1 of these are no node of a piece of the ring; the first is point 1" in str(
        report
    )
    assert "has 3 pieces of the ring" in str(difference(tmp_path, none))
    # a point outside what is saved cannot be a node of the network
    report = difference(tmp_path, outside)
    assert report.equal and "4 points, 3 of them in what is saved" in str(report)


def test_the_crossings_are_the_same_places_with_the_same_vessel_on_top(
    tmp_path: Path,
) -> None:
    def other(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        meta["crossings"][0]["artery_on_top"] = not meta["crossings"][0]["artery_on_top"]

    def moved(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        meta["crossings"][1]["y"] += 1e-6

    def fewer(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None:
        del meta["crossings"][0]

    for change, said in (
        (other, "1 have the other vessel on top; the first at (-0.2, 0.4)"),
        (moved, "1 have not one crossing of the reference within 1e-09 mm"),
        (fewer, "1 crossings against 2 of the reference"),
    ):
        report = difference(tmp_path, change)
        assert not report.holds("Q6") and report.holds("Q2", "Q3", "Q4", "Q5"), change
        assert said in str(report)


def test_tables_of_the_prototype_are_held_to_its_saved_network(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, _ = convert.delivered(prefix)

    report = compare.compare_prototype(nodes, segments, prefix)
    assert report.equal and [equality.name for equality in report.equalities] == [
        "Q2",
        "Q3",
        "Q4",
        "Q5",
    ]
    assert report.notes == ("The tables are the saved tables bit for bit.",)

    # the same network with its rows in another order and its nodes numbered otherwise
    order = np.arange(len(nodes))[::-1]
    number = np.empty(len(order), dtype=np.int64)
    number[order] = np.arange(len(order))
    turned = segments.assign(a=number[segments["b"]], b=number[segments["a"]]).iloc[::-1]
    report = compare.compare_prototype(nodes.iloc[order], turned, prefix)
    assert report.equal
    assert report.notes == ("The tables are not the saved tables bit for bit.",)

    wider = segments.assign(radius=segments["radius"] + 1e-9)
    report = compare.compare_prototype(nodes, wider, prefix)
    assert not report.holds("Q4") and report.holds("Q2", "Q3", "Q5")
    other_unit = segments.assign(unit=np.where(segments["unit"] == 4, 3, segments["unit"]))
    assert not compare.compare_prototype(nodes, other_unit, prefix).holds("Q5")


# ----------------------------------------------------------------------------
# the converter
# ----------------------------------------------------------------------------
def test_files_that_are_no_network_of_the_prototype_are_refused(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, meta = convert.delivered(prefix)
    assert list(nodes.columns) == ["x", "y", "depth", "pressure"] and len(segments) == 12
    assert meta["what"] == "made by hand"

    other_roles = save_by_hand(tmp_path / "roles", roles=list(convert.PROTOTYPE_ROLES[:-1]))
    with pytest.raises(ValueError, match="names the roles"):
        convert.delivered(other_roles)
    segments.drop(columns="link").to_parquet(f"{prefix}_segments.parquet")
    with pytest.raises(ValueError, match="The segments of .* have the columns"):
        convert.delivered(prefix)


def test_the_format_of_the_package_has_the_roles_that_the_harness_is_written_for() -> None:
    """The converter and the comparison number the roles themselves, so that a change
    of the roles of the format is seen here and is not converted without a word."""
    assert tuple(interchange.ROLES) == convert.FORMAT_ROLES
    # the drawn pieces, which a comparison takes to be the roles up to 1, and the ring
    assert interchange.TREE_ROLES == (convert.KEPT, convert.FORMAT_ROLES.index("stem"))
    assert max(interchange.TREE_ROLES) == 1 and compare.RING == interchange.RING_ROLE
    # the vessels that carry a unit in a network of the prototype have, in the format,
    # the roles whose pieces may have a pathway: all of these but the stem
    with_units = {"precapillary arteriole", "postcapillary venule", "collecting venule"}
    with_units |= {"descending arteriole", "ascending venule"}
    assert {
        int(convert.ROLE_OF[convert.PROTOTYPE_ROLES.index(name)]) for name in with_units
    } == set(interchange.PATHWAY_ROLES) - {convert.FORMAT_ROLES.index("stem")}


def test_a_network_is_converted_only_to_the_roles_that_the_list_is_written_for(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert convert.ROLE_OF.tolist() == [0, 2, 3, 7, 8, 6, 4, 5, 11, 10, 9]
    assert len(convert.PROTOTYPE_ROLES) == 11 and len(convert.FORMAT_ROLES) == 12
    # every role of the format but the stem, which the prototype's networks do not have
    named = {
        theirs: convert.FORMAT_ROLES[ours]
        for theirs, ours in zip(convert.PROTOTYPE_ROLES, convert.ROLE_OF)
    }
    assert named == {
        "drawn vessel": "kept segment of the node table",
        "precapillary arteriole": "arteriole of a bed",
        "postcapillary venule": "venule of a bed",
        "capillary": "capillary of a bed",
        "terminal ring": "terminal ring",
        "collecting venule": "collecting venule of the deep bed",
        "descending arteriole": "arteriole between beds",
        "ascending venule": "venule between beds",
        "capillary between beds": "capillary between beds",
        "radial peripapillary capillary": "radial capillary of the nerve fibre layer",
        "border arcade": "innermost capillary of a deeper bed",
    }
    assert "stem" not in named.values() and convert.FORMAT_ROLES[1] == "stem"

    prefix = save_by_hand(tmp_path / "saved")
    monkeypatch.setattr(interchange, "ROLES", convert.FORMAT_ROLES[::-1])
    with pytest.raises(ValueError, match="The exchange format of the package has the roles"):
        convert.as_format(prefix, STATE, NODE_TABLE)


def test_a_network_made_by_hand_becomes_a_network_of_the_format(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")

    nodes, segments, meta = convert.as_format(prefix, STATE, NODE_TABLE)

    interchange.validate(nodes, segments, meta)
    # the nodes in the order of the format, each with the row of the prototype's file
    order = np.lexsort(np.array(PLACES).T[::-1])
    assert nodes.attrs["row"].tolist() == order.tolist()
    assert nodes[["x", "y", "depth"]].to_numpy().tolist() == np.array(PLACES)[order].tolist()
    # where a node stands at a row of the node table, it is that row: also the one on
    # which no drawn piece ends
    rows = {0: 1, 1: 2, 8: 3}
    assert nodes["tree_node"].tolist() == [rows.get(row, -1) for row in order]

    number = np.empty(len(order), dtype=np.int64)
    number[order] = np.arange(len(order))
    row, turned = segments.attrs["row"], segments.attrs["turned"]
    assert sorted(row.tolist()) == list(range(len(PIECES)))
    for place, (was, exchanged) in enumerate(zip(row, turned)):
        a, b, radius, kind, bed, role, unit, link = PIECES[was]
        piece = segments.iloc[place]
        ends = (number[b], number[a]) if exchanged else (number[a], number[b])
        assert (piece["a"], piece["b"]) == ends
        assert (piece["radius"], piece["kind"], piece["bed"]) == (radius, kind, bed)
        assert piece["role"] == convert.ROLE_OF[role]
        if role == 0:
            # a drawn piece runs from the side of the parent, on the segment of row 2
            assert nodes["x"][int(piece["a"])] < nodes["x"][int(piece["b"])] and exchanged
            assert (piece["tree_segment"], piece["strand"], piece["pathway"]) == (2, -1, -1)
        else:
            assert piece["a"] < piece["b"]
            assert (piece["tree_segment"], piece["pathway"]) == (-1, unit)
    assert segments[["a", "b"]].to_numpy().tolist() == sorted(
        segments[["a", "b"]].to_numpy().tolist()
    )
    assert np.isnan(segments["flow"]).all() and np.isnan(nodes["pressure"]).all()


def test_the_strands_of_a_converted_network_are_those_of_the_format(tmp_path: Path) -> None:
    """A strand of the format is the vessel between two junctions of the network as it
    stands. The prototype's link names a strand of growth and is not carried under that
    name: in the network made by hand the link 0 runs through a node at which a venule
    leaves, and so is two strands, where the ring, which closes on itself without a
    junction, is one."""
    prefix = save_by_hand(tmp_path / "saved")

    nodes, segments, _ = convert.as_format(prefix, STATE, NODE_TABLE)

    strand, row = segments["strand"].to_numpy(), segments.attrs["row"]
    together: dict[int, set[int]] = {}
    for was, name in zip(row.tolist(), strand.tolist()):
        together.setdefault(name, set()).add(was)
    drawn = together.pop(-1)
    assert drawn == {0, 1} and sorted(together) == list(range(8))
    assert sorted(map(sorted, together.values())) == [
        [2],
        [3],
        [4],
        [5],
        [6, 7, 8],
        [9],
        [10],
        [11],
    ]
    # the links of the same pieces, which the prototype's file still holds
    link = convert.delivered(prefix)[1]["link"].to_numpy()[row]
    assert link[strand >= 0].tolist() != strand[strand >= 0].tolist()
    assert len(set(link[np.isin(row, (2, 3))])) == 1
    assert np.array_equal(strand, convert.finished_strands(nodes, segments))


def test_a_network_saved_with_its_flow_lacks_what_the_format_asks_of_a_solved_flow(
    tmp_path: Path,
) -> None:
    """The prototype's description says of a flow only whether it was solved. A network
    that says so is converted with that word, nothing is made up for it, and the format
    refuses it by the keys that it lacks."""
    prefix = save_by_hand(tmp_path / "saved", built={"halo": 0.2, "flow_solved": True})

    nodes, segments, meta = convert.as_format(prefix, STATE, NODE_TABLE)

    assert meta["flow"] == {
        "solved": True,
        "note": "the prototype's own solve of this field",
    }
    with pytest.raises(ValueError, match="says that the flow was solved and lacks") as told:
        interchange.validate(nodes, segments, meta)
    assert all(name in str(told.value) for name in interchange.SOLVED_FLOW_KEYS)


def test_the_description_says_what_the_prototypes_says_and_no_more(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")

    nodes, segments, meta = convert.as_format(prefix, STATE, NODE_TABLE)

    assert meta["format_version"] == 1 and meta["seed"] == 5
    assert meta["roles"] == list(interchange.ROLES)
    # whose eye it is: the anatomy as the prototype wrote it, with the caliber traits
    assert meta["anat"] == ANATOMY and meta["traits"] == {"t_crit": 70.0}
    assert set(interchange.CALIBER_TRAITS) <= set(meta["anat"]["eye"])
    # what is saved, how far beyond it the network was built, and the room between it
    # and the edge of the finely meshed part of the retina
    to_fine_edge = (1.0 - math.hypot(HALF / 11.2, HALF / 8.8)) * 8.8
    assert meta["field"] == {
        **FIELD,
        "built_beyond": 0.2,
        "to_fine_edge": pytest.approx(to_fine_edge, rel=1e-12),
    }
    zone = meta["avascular_zone"]
    # the label of the zone: the nodes of the ring in the order of their directions
    assert zone["outline_mm"] == [[0.1, -0.05], [0.1, 0.05], [-0.05, 0.0]]
    assert zone["moved_by_vessels"] is None
    assert [pair[0] for pair in zone["ring_outline_deg_mm"]] == list(range(0, 360, 2))
    read = dict(map(tuple, zone["ring_outline_deg_mm"]))
    assert read[0] == pytest.approx(0.09) and read[90] == pytest.approx(0.07)
    assert min(read.values()) > 0.065 and max(read.values()) < 0.0901
    assert meta["converted"]["declared_outline_mm"] == [list(point) for point in OUTLINE]
    assert "avascular_zone.smooth_outline_deg_mm" in meta["converted"]["stands_in"]
    assert meta["pathways"] == [
        {
            "key": 3,
            "vessel": 2,
            "kind": "SD",
            "widened": None,
            "x": -0.3,
            "y": -0.1,
            "flow_mm3_s": 1e-4,
        },
        {
            "key": 4,
            "vessel": 2,
            "kind": "D",
            "widened": None,
            "x": -0.3,
            "y": -0.1,
            "flow_mm3_s": 2e-4,
        },
    ]
    assert meta["collecting_venules"] == [] and meta["parameters"] == {}
    assert meta["crossings"] == list(CROSSINGS)
    assert meta["flow"] == {"solved": False, "note": "not solved"}
    assert meta["removed"] == {
        "reach_mm": 0.5,
        "strands": 7,
        "widest_branch_mm": 0.31,
        "length_mm": 1.5,
        "length_by_bed_mm": [0.0, 0.5, 0.6, 0.3, 0.1],
        "ring_pieces": 0,
        "left_built": {"strands": 1, "length_mm": 0.6},
        "saved_length_mm": 0.25,
        "saved_share": 0.004,
        "left_saved": {"pieces": 0, "length_mm": 0.0, "by_bed_mm": [0.0] * 5, "places": []},
        "smaller_box": {"shrink_mm": 0.3, "pieces": 0, "length_mm": 0.0},
        # one terminal was left bare, and the prototype did not say where
        "bare_terminals": {"terminals": 3, "tied": 2, "left": None},
    }
    # a description of the format, which a JSON file gives back as it is
    assert json.loads(json.dumps(meta)) == meta

    left = dict(
        WIRING,
        left_standing_on_no_way_in_what_is_saved={
            "pieces": 2,
            "mm": 0.7,
            "by_bed": {"2": 0.7},
        },
    )
    other = save_by_hand(tmp_path / "left", growth={"wiring": dict(left, tips_left_bare=0)})
    removed = convert.as_format(other, STATE, NODE_TABLE)[2]["removed"]
    assert removed["left_saved"] == {
        "pieces": 2,
        "length_mm": 0.7,
        "by_bed_mm": [0.0, 0.0, 0.7, 0.0, 0.0],
        "places": None,
    }
    assert removed["bare_terminals"]["left"] == []


def test_a_network_that_does_not_say_whose_eye_it_is_is_no_network_of_the_format(
    tmp_path: Path,
) -> None:
    """A network is converted with the anatomy that its description holds, and nothing
    is made up for it: without the traits of the eye, or without one of its two caliber
    traits, the format refuses the converted network by the name of what it lacks."""
    landmarks = {name: value for name, value in ANATOMY.items() if name != "eye"}
    no_factor = dict(ANATOMY, eye={"caliber": 1.02})
    refused = (
        (landmarks, r"'anat' of the description lacks \['eye'\]"),
        (no_factor, r"'eye' of the anatomy of the description lacks \['vein_to_artery'\]"),
    )
    for number, (anatomy, refusal) in enumerate(refused):
        prefix = save_by_hand(tmp_path / f"saved_{number}", anat=anatomy)
        nodes, segments, meta = convert.as_format(prefix, STATE, NODE_TABLE)
        assert meta["anat"] == anatomy
        with pytest.raises(ValueError, match=refusal):
            interchange.validate(nodes, segments, meta)


def test_a_drawn_piece_that_is_not_of_the_node_table_is_refused(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    convert.as_format(prefix, STATE, NODE_TABLE.assign(x=NODE_TABLE["x"] + 4e-10))
    for change in (
        {"y": NODE_TABLE["y"] + 1e-6},
        {"radius": NODE_TABLE["radius"] + 1e-9},
        {"vtype": 2},
        {"parent": [-1, 0, -1, -1]},
    ):
        with pytest.raises(
            ValueError, match="lies on 0 segments of the node table, not on one"
        ):
            convert.as_format(prefix, STATE, NODE_TABLE.assign(**change))
    # two rows whose segments lie on each other
    twice = pd.concat([NODE_TABLE, NODE_TABLE.iloc[[2]]], ignore_index=True)
    with pytest.raises(ValueError, match="lies on 2 segments of the node table"):
        convert.as_format(prefix, STATE, twice)


def test_a_unit_on_a_piece_without_pathways_is_refused(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    segments.loc[2, "unit"] = 3
    segments.to_parquet(f"{prefix}_segments.parquet")

    with pytest.raises(ValueError, match="has the role 'capillary' and the unit 3"):
        convert.as_format(prefix, STATE, NODE_TABLE)


# ----------------------------------------------------------------------------
# stage records
# ----------------------------------------------------------------------------
MADE_UP_STAGES = [
    {
        "name": "nodes",
        "what": "nodes made up",
        "columns": ["x", "y", "depth", "name", "on", "kind"],
        "types": {"x": "f8", "y": "f8", "depth": "f8", "name": "u8", "on": "?", "kind": "U3"},
        "place": ["x", "y"],
        "tolerance": {},
    },
    {
        "name": "pieces",
        "what": "pieces made up, whose direction says nothing",
        "columns": ["xa", "ya", "xb", "yb", "radius"],
        "types": {name: "f8" for name in ("xa", "ya", "xb", "yb", "radius")},
        "place": ["xa", "ya", "xb", "yb"],
        "tolerance": {"radius": 1e-12},
        "ends": [["xa", "ya"], ["xb", "yb"]],
    },
    {
        "name": "tips",
        "what": "tips made up, several at one place",
        "columns": ["x", "y", "name", "rank"],
        "types": {"x": "f8", "y": "f8", "name": "u8", "rank": "f8"},
        "place": ["x", "y"],
        "tolerance": {"rank": 1e-12},
    },
]


def made_up_tables() -> dict[str, dict[str, np.ndarray]]:
    """Tables for the stages made up, as a build would give them."""
    drawn = np.random.default_rng(7)
    x, y = drawn.uniform(-1, 1, 40), drawn.uniform(-1, 1, 40)
    depth = drawn.uniform(0.01, 0.1, 40)
    depth[3], depth[4] = np.nan, np.inf
    at = np.repeat(np.arange(8), 3)
    return {
        "nodes": {
            "x": x,
            "y": y,
            "depth": depth,
            "name": drawn.integers(0, 2**63, 40).astype(np.uint64) * np.uint64(2),
            "on": drawn.random(40) < 0.5,
            "kind": np.array(["S", "SI", "SID", "D"] * 10),
        },
        "pieces": {
            "xa": x[:-1],
            "ya": y[:-1],
            "xb": x[1:],
            "yb": y[1:],
            "radius": drawn.uniform(0.002, 0.005, 39),
        },
        "tips": {
            "x": x[at],
            "y": y[at],
            "name": np.arange(24, dtype=np.uint64) + np.uint64(2**60),
            "rank": drawn.random(24),
        },
    }


@pytest.fixture
def record(tmp_path: Path) -> Path:
    """A record of the stages made up."""
    path = tmp_path / "record.npz"
    recorded = {
        entry["name"]: compare.as_recorded(made_up_tables()[entry["name"]], entry)
        for entry in MADE_UP_STAGES
    }
    record_stages.write(path, recorded, MADE_UP_STAGES)
    return path


def test_a_record_lists_its_stages_and_holds_their_tables(record: Path) -> None:
    assert compare.stages(record) == MADE_UP_STAGES
    table = compare.stage_table(record, "nodes")
    assert list(table) == ["x", "y", "depth", "name", "on", "kind"]
    assert [column.dtype.str[1:] for column in table.values()] == [
        "f8",
        "f8",
        "f8",
        "u8",
        "b1",
        "U3",
    ]
    # the rows in the order of their places
    assert (np.diff(table["x"]) > 0).all()
    assert sorted(table["name"].tolist()) == sorted(
        made_up_tables()["nodes"]["name"].tolist()
    )
    with pytest.raises(ValueError, match="has no stage 'beds'"):
        compare.stage_table(record, "beds")
    with pytest.raises(ValueError, match="has no stage 'beds'"):
        compare.stage_difference(record, "beds", x=np.zeros(1))


def test_the_same_tables_give_the_same_record(record: Path, tmp_path: Path) -> None:
    again = tmp_path / "again.npz"
    tables = made_up_tables()
    backwards = {
        name: {column: values[::-1] for column, values in table.items()}
        for name, table in tables.items()
    }
    recorded = {
        entry["name"]: compare.as_recorded(backwards[entry["name"]], entry)
        for entry in MADE_UP_STAGES
    }
    record_stages.write(again, recorded, MADE_UP_STAGES)

    assert again.read_bytes() == record.read_bytes()


def test_a_stage_is_its_record_in_any_order_of_its_rows(record: Path) -> None:
    shuffled = np.random.default_rng(11)
    for name, table in made_up_tables().items():
        assert compare.stage_difference(record, name, **table) is None
        order = shuffled.permutation(len(next(iter(table.values()))))
        mixed = {column: values[order] for column, values in table.items()}
        assert compare.stage_difference(record, name, **mixed) is None, name
    # a piece whose direction says nothing may be given from either end
    pieces = made_up_tables()["pieces"]
    turned = dict(pieces, xa=pieces["xb"], ya=pieces["yb"], xb=pieces["xa"], yb=pieces["ya"])
    assert compare.stage_difference(record, "pieces", **turned) is None


def test_a_row_that_is_moved_has_no_partner_and_is_named(record: Path) -> None:
    nodes = made_up_tables()["nodes"]
    first = int(np.argmin(nodes["x"]))
    nodes["y"][first] += 1e-6

    said = compare.stage_difference(record, "nodes", **nodes)

    assert said is not None and said.startswith(
        "Stage 'nodes' (nodes made up): 40 rows in the record and 40 given. 1 rows of the "
        "record have no partner among the rows given; the first, in the order of its "
        "place: x = "
    )
    for column in ("y = ", "depth = ", "name = ", "on = ", "kind = "):
        assert column in said
    assert repr(float(made_up_tables()["nodes"]["y"][first])) in said

    hardly = made_up_tables()["nodes"]
    hardly["x"] = hardly["x"] + 4e-10
    hardly["depth"] = hardly["depth"] - 4e-10
    assert compare.stage_difference(record, "nodes", **hardly) is None


@pytest.mark.parametrize(
    "stage, column, change",
    [
        ("nodes", "depth", lambda values: values + 1e-6),
        ("nodes", "name", lambda values: values + np.uint64(1)),
        ("nodes", "on", lambda values: ~values),
        ("nodes", "kind", lambda values: np.where(values == "SI", "I", values)),
        ("pieces", "radius", lambda values: values + 1e-11),
        ("tips", "rank", lambda values: values + 1e-11),
    ],
)
def test_a_value_that_differs_is_found_with_both_rows(
    record: Path, stage: str, column: str, change: Callable[[np.ndarray], np.ndarray]
) -> None:
    table = made_up_tables()[stage]
    table[column] = change(table[column])

    said = compare.stage_difference(record, stage, **table)

    assert said is not None and "rows differ from their partners; the first" in said
    assert " in the record and " in said and said.endswith(" as given.")


def test_numbers_that_are_none_or_without_end_agree_with_themselves(record: Path) -> None:
    nodes = made_up_tables()["nodes"]
    assert np.isnan(nodes["depth"][3]) and np.isinf(nodes["depth"][4])
    assert compare.stage_difference(record, "nodes", **nodes) is None
    for row, other in ((3, 0.05), (4, -np.inf), (5, np.nan)):
        changed = made_up_tables()["nodes"]
        changed["depth"][row] = other
        assert "1 rows differ" in str(compare.stage_difference(record, "nodes", **changed))


def test_a_row_too_few_or_too_many_is_found(record: Path) -> None:
    nodes = made_up_tables()["nodes"]
    fewer = {column: values[1:] for column, values in nodes.items()}
    said = compare.stage_difference(record, "nodes", **fewer)
    assert (
        said is not None
        and "40 rows in the record and 39 given. 1 rows of the record" in said
    )

    more = {column: np.concatenate([values, values[:1]]) for column, values in nodes.items()}
    more["x"][-1] += 0.5
    said = compare.stage_difference(record, "nodes", **more)
    assert said is not None and "1 of the rows given are no rows of the record" in said


def test_rows_at_one_place_are_told_apart_by_their_other_columns(record: Path) -> None:
    tips = made_up_tables()["tips"]
    backwards = {column: values[::-1] for column, values in tips.items()}
    assert compare.stage_difference(record, "tips", **backwards) is None

    other = made_up_tables()["tips"]
    other["name"][4] = np.uint64(5)
    said = compare.stage_difference(record, "tips", **other)
    assert said is not None and "1 rows differ from their partners" in said
    assert f"name = {2**60 + 4}" in said and "name = 5," in said

    twice = made_up_tables()["tips"]
    twice["name"][4] = twice["name"][3]
    twice["rank"][4] = twice["rank"][3]
    assert "1 rows differ" in str(compare.stage_difference(record, "tips", **twice))

    fewer = {
        column: np.delete(values, 4) for column, values in made_up_tables()["tips"].items()
    }
    said = compare.stage_difference(record, "tips", **fewer)
    assert said is not None and "1 rows of the record have no partner" in said
    assert f"name = {2**60 + 4}" in said


def test_a_table_that_is_not_the_stage_is_refused_in_words(record: Path) -> None:
    nodes = made_up_tables()["nodes"]

    without = {column: values for column, values in nodes.items() if column != "depth"}
    said = compare.stage_difference(record, "nodes", radius=nodes["depth"], **without)
    assert said is not None and "['depth'] were not given, and ['radius'] are none" in said

    said = compare.stage_difference(record, "nodes", **dict(nodes, name=nodes["depth"]))
    assert said is not None
    assert "column 'name' is whole numbers in the record and numbers as given" in said

    said = compare.stage_difference(record, "nodes", **dict(nodes, on=nodes["on"][:5]))
    assert said is not None and "not one value per row each" in said

    empty = {column: values[:0] for column, values in nodes.items()}
    said = compare.stage_difference(record, "nodes", **empty)
    assert said is not None and "40 rows in the record and 0 given" in said


def test_a_comparison_does_not_depend_on_how_numpy_reports_errors(
    record: Path, tmp_path: Path
) -> None:
    prefix = save_by_hand(tmp_path / "saved")
    nodes, segments, meta = in_the_format()
    tables = made_up_tables()
    lower = dict(tables["nodes"], depth=tables["nodes"]["depth"] - 1e-6)
    saved_nodes, saved_segments, _ = convert.delivered(prefix)

    with np.errstate(all="raise"):
        report = compare.compare(
            nodes, segments, meta, a_layer_grid(), prefix, outline=np.array(OUTLINE)
        )
        own = compare.compare_prototype(saved_nodes, saved_segments, prefix)
        same = compare.stage_difference(record, "nodes", **tables["nodes"])
        other = compare.stage_difference(record, "nodes", **lower)
        convert.as_format(prefix, STATE, NODE_TABLE)

    assert report.equal and own.equal and same is None
    assert other is not None and "rows differ from their partners" in other


# ----------------------------------------------------------------------------
# the stages, and the copy of the prototype that records them
# ----------------------------------------------------------------------------
def test_the_stages_are_those_of_a_build_in_its_order() -> None:
    names = [entry["name"] for entry in record_stages.STAGES]
    assert len(names) == len(set(names)) == 69
    of_a_bed = [name.split(".")[1] for name in names if name.startswith("bed2.")]
    assert of_a_bed == [
        "places",
        "fixed_vessels",
        "seed_candidates",
        "seeds",
        "tips",
        "arms",
        "second_wave",
        "far_places",
        "rounds",
        "tips_grown",
        "grown",
        "joined",
        "regressed",
        "split",
        "pieces",
        "nodes",
        "dives",
        "rises",
        "places_reached",
    ]
    beds = [f"bed{label}.{stage}" for label in (1, 2, 3) for stage in of_a_bed]
    assert names == [
        "drawn.nodes",
        "drawn.pieces",
        "drawn.crossings",
        "pathways",
        "drawn.sleeves",
        *beds,
        "between",
        "nerve_fibre.nodes",
        "nerve_fibre.pieces",
        "doubles",
        "removed",
        "ties",
        "courses.nodes",
    ]
    for entry in record_stages.STAGES:
        assert entry["columns"] == list(entry["types"]), entry["name"]
        assert entry["columns"][: len(entry["place"])] == entry["place"], entry["name"]
        assert all(entry["types"][column] == "f8" for column in entry["place"])
        assert set(entry["types"].values()) <= {"f8", "i8", "u8", "?", "U3"}
        assert set(entry["tolerance"]) == set(entry["columns"]) & {
            "radius",
            "factor",
            "rank",
            "flow",
        }
        assert set(entry["tolerance"].values()) <= {1e-12}
        assert entry["what"] and not entry["what"].endswith(".")
    undirected = [entry["name"] for entry in record_stages.STAGES if "ends" in entry]
    assert undirected == ["drawn.pieces"]
    assert record_stages.STAGES[1]["ends"] == [["xa", "ya"], ["xb", "yb"]]
    assert json.loads(json.dumps(record_stages.STAGES)) == list(record_stages.STAGES)


def test_a_record_is_made_at_borders_that_the_recorder_knows() -> None:
    borders = [border for _, _, _, border in record_stages.RECORDS]
    assert len(borders) == len(set(borders)) == 16
    for module, where, begins, border in record_stages.RECORDS:
        assert module in ("field", "bedgrow", "assemble") and where in ("before", "after")
        assert begins.startswith("    ") and not begins.startswith("     ")
        assert callable(getattr(record_stages.Recorder(), f"_{border}"))


def test_what_a_graph_has_lost_is_found_by_what_is_left_in_its_order() -> None:
    names = ("a", "b", "radius", "kind", "bed", "role", "unit")
    before = {name: np.arange(7) + (name == "radius") * 0.5 for name in names}
    before["a"] = np.array([0, 1, 1, 2, 3, 3, 4])
    stay = np.array([True, False, True, True, False, False, True])

    after = {name: values[stay] for name, values in before.items()}
    assert record_stages._gone(before, after).tolist() == (~stay).tolist()
    assert not record_stages._gone(before, before).any()
    # what was added at the end is nothing that was lost
    more = {name: np.concatenate([values, values[:2]]) for name, values in before.items()}
    assert not record_stages._gone(before, more).any()


# ----------------------------------------------------------------------------
# where the reference lies: a stand-in for it, made up
# ----------------------------------------------------------------------------
STAND_IN = {
    "hashing": (
        "import numpy as np\n\n\n"
        "def double(value):\n    return 2 * value\n\n\n"
        "def tiny():\n    return float(np.exp(np.float64(-1000.0)))\n"
    ),
    "tissue": (
        "import numpy as np\n\n\n"
        "class Noise:\n"
        "    def __init__(self, seed, stream, wavelengths, waves=24, components=1):\n"
        "        self.seed, self.stream, self.components = seed, stream, components\n"
        "        self.short, self.long = wavelengths\n"
        "        self.fields = [\n"
        "            (np.array([self.short, 1.0 + c]), np.array([self.long, 2.0 + c]),\n"
        "             np.array([float(stream), float(seed)]))\n"
        "            for c in range(components)\n"
        "        ]\n\n"
        "    def __call__(self, x, y, component=0):\n"
        "        assert 0 <= component < self.components\n"
        "        wave = np.sin(self.short * x + self.long * y + self.stream + component)\n"
        "        return wave + 1e-4 * self.seed\n\n\n"
        "def candidates(seed, stream, box, density):\n"
        "    x0, y0, x1, y1 = box\n"
        "    middle = [0.5 * (x0 + x1), 0.5 * (y0 + y1)]\n"
        "    places = np.array([[x0, y0], [x1, y0], [x0, y1], middle])\n"
        "    marks = np.array([seed % 7 / 10.0, stream / 100.0, density / 1000.0, 0.5])\n"
        "    return places, marks\n"
    ),
    "layers": (
        "def eye_traits(seed, anat):\n"
        "    return dict(\n"
        "        seed=seed, disc=list(anat['disc']), pit_width=1.1, t_crit=70.0,\n"
        "        pit_floor=5.0, outer_centre=220.0, layer_scale=1.02, nfl_scale=0.97,\n"
        "        hump_shift=[3.0, -4.0], density=1.05, density_bed=[0.9, 1.0, 1.1, 1.2],\n"
        "        lumen_um=6.4, free_zone_um=28.0, blood_flow_ul_min=44.0,\n"
        "        vortex_bias=0.5, outline_phase=0.25,\n"
        "    )\n"
    ),
    "beds": (
        "import numpy as np\n"
        "import layers\n"
        "import tissue\n\n"
        "STREAMS = dict(ring=7, depth=8, warp=9, rpc=11)\n\n\n"
        "def _hash01(x, y, salt=0.0):\n"
        "    return np.mod(np.asarray(x) + 0.25 * np.asarray(y) + salt / 100.0, 1.0)\n"
    ),
    "bedgrow": "",
    "interchange": "",
    "wire": "MARK = 'wire'\n",
    "grow": "def grown(seed):\n    raise RuntimeError('the prototype grew an eye itself')\n",
    "plan": (
        "from grow import grown\n\n"
        "STREAM_FEED, STREAM_DRAIN, STREAM_VORTEX = 101, 102, 103\n\n\n"
        "def eye_plan(seed):\n    return grown(seed)\n"
    ),
    "sprout": "import hashing as H\n\n\ndef steps(seed):\n    return H.double(seed) + 1\n",
    "field": (
        "import sprout as SP\nfrom plan import eye_plan\n\n\n"
        "def build(seed):\n"
        "    state, nodes = eye_plan(seed)\n"
        "    import wire\n\n"
        "    return SP.steps(seed), wire.MARK, len(nodes)\n"
    ),
    "assemble": (
        "import hashing as H\nimport pandas as pd\nfrom field import build\n\n\n"
        "def make(seed, centre, side, margin, prefix=None):\n"
        "    steps, mark, rows = build(seed)\n"
        "    nodes = pd.DataFrame({'steps': [steps], 'tiny': [H.tiny()]})\n"
        "    segments = pd.DataFrame({'rows': [rows], 'mark': [mark]})\n"
        "    return {'nodes': nodes, 'segments': segments, 'field': (centre, side, margin, prefix)}\n"
    ),
}


@pytest.fixture
def stand_in(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A data directory with a stand-in for the prototype and the eye of one seed, and
    the record of their checksums; the directory of the reference in it."""
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setattr(sources, "CHECKSUMS", tmp_path / "checksums.json")
    directory = sources.directory()
    assert directory == tmp_path / "data" / "capillary_reference"
    files = {sources.MODULE_FILES[name]: text.encode() for name, text in STAND_IN.items()}
    eye = ({"params": {}, "seed": 6001}, NODE_TABLE)
    files["cache/eye6001.pkl"] = pickle.dumps(eye)
    for name, data in files.items():
        (directory / name).parent.mkdir(parents=True, exist_ok=True)
        (directory / name).write_bytes(data)
    sources.record_checksums(files)
    return directory


def test_a_file_is_used_only_with_the_bytes_that_were_recorded(stand_in: Path) -> None:
    name = "proto/sprout.py"
    assert sources.read(name) == STAND_IN["sprout"].encode()
    assert sources.verified(name) == stand_in / name
    assert sources.missing() == [] and len(sources.checksums()) == 13
    assert all(len(digest) == 64 for digest in sources.checksums().values())

    (stand_in / name).write_text(STAND_IN["sprout"] + "\n")
    with pytest.raises(sources.Changed, match="is not the file that was copied: its SHA-256"):
        sources.read(name)
    with pytest.raises(sources.Changed):
        sources.verified(name)
    assert sources.missing() == []

    (stand_in / name).unlink()
    with pytest.raises(sources.Missing, match="sprout.py is not there"):
        sources.read(name)
    assert isinstance(sources.Missing(), FileNotFoundError)
    assert sources.missing() == [name] and sources.missing(["proto/field.py"]) == []
    with pytest.raises(ValueError, match="'proto/other.py' is no file of the reference"):
        sources.read("proto/other.py")


def test_the_prototype_is_run_from_the_bytes_that_were_checked(stand_in: Path) -> None:
    other = types.ModuleType("sprout")
    sys.modules["sprout"] = other
    try:
        with sources.prototype() as modules:
            assert list(modules) == list(sources.MODULE_FILES)
            assert sys.modules["sprout"] is modules["sprout"] is not other
            assert modules["sprout"].H is modules["hashing"]
            assert modules["sprout"].__file__ == str(stand_in / "proto" / "sprout.py")
            assert modules["sprout"].steps(4) == 9
            made = sources.run(modules, 6001, Path("somewhere"))
        # whatever else had such a name is back, and nothing of the prototype is left
        assert sys.modules["sprout"] is other
        assert not [
            name for name in sources.MODULE_FILES if name != "sprout" and name in sys.modules
        ]
    finally:
        del sys.modules["sprout"]
    assert made["field"] == (sources.CENTRE, sources.SIDE, sources.MARGIN, Path("somewhere"))
    assert (sources.CENTRE, sources.SIDE, sources.MARGIN) == ((0.0, 0.0), 3.0, 0.4)

    # a file that was changed is not run, and a compiled file beside it is not read
    (stand_in / "proto" / "hashing.py").write_text("def double(value):\n    return 0\n")
    with pytest.raises(sources.Changed, match="hashing.py is not the file that was copied"):
        with sources.prototype():
            raise AssertionError("the changed file was run")
    assert "hashing" not in sys.modules


def test_a_copy_of_the_prototype_can_have_other_text(stand_in: Path) -> None:
    triple = "def double(value):\n    return 3 * value\n\n\ndef tiny():\n    return 0.0\n"
    with sources.prototype({"hashing": triple}) as modules:
        assert modules["sprout"].steps(4) == 13
        assert modules["hashing"].__file__.endswith("hashing.py (changed)")
    with pytest.raises(ValueError, match="The prototype has no module \\['other'\\]"):
        with sources.prototype({"other": ""}):
            pass


def test_the_eye_of_a_run_is_the_cached_eye_and_no_other(stand_in: Path) -> None:
    state, nodes = sources.cached_eye(6001)
    assert state == {"params": {}, "seed": 6001}
    pd.testing.assert_frame_equal(nodes, NODE_TABLE)
    # the stand-in's own way to an eye raises; the run does not take it
    nodes, segments = sources.substituted(6001)
    assert segments["rows"].tolist() == [len(NODE_TABLE)]
    for seed in (6004, 11, -1):
        with pytest.raises(ValueError, match="holds the grown eyes of the seeds"):
            sources.cached_eye(seed)
        with pytest.raises(ValueError, match="holds the grown eyes of the seeds"):
            sources.substituted(seed)


def test_a_function_is_replaced_where_the_prototype_calls_it(stand_in: Path) -> None:
    nodes, segments = sources.substituted(6001)
    assert nodes["steps"].tolist() == [2 * 6001 + 1] and segments["mark"].tolist() == ["wire"]

    nodes, _ = sources.substituted(6001, **{"hashing.double": lambda value: 3 * value})
    assert nodes["steps"].tolist() == [3 * 6001 + 1]
    # a name that a module took from another is replaced in the module that calls it
    nodes, _ = sources.substituted(6001, **{"assemble.build": lambda seed: (7, "other", 0)})
    assert nodes["steps"].tolist() == [7]
    nodes, _ = sources.substituted(
        6001, **{"sprout.steps": lambda seed: -seed, "hashing.tiny": lambda: 1.5}
    )
    assert (nodes["steps"].tolist(), nodes["tiny"].tolist()) == ([-6001], [1.5])


def test_a_replacement_that_the_run_never_calls_has_judged_nothing(stand_in: Path) -> None:
    with pytest.raises(RuntimeError, match="never called what stood for \\['field.build'\\]"):
        sources.substituted(6001, **{"field.build": lambda seed: (7, "other", 0)})
    with pytest.raises(
        RuntimeError, match="never called what stood for \\['hashing.double'\\]"
    ):
        sources.substituted(
            6001, **{"sprout.steps": lambda seed: 0, "hashing.double": lambda value: value}
        )
    for name in ("sprout.stride", "weave.steps", "steps", "sprout."):
        with pytest.raises(ValueError, match="The prototype has no "):
            sources.substituted(6001, **{name: lambda seed: 0})
    with pytest.raises(ValueError, match="'wire.MARK' cannot be called"):
        sources.substituted(6001, **{"wire.MARK": "other"})


def test_what_a_replacement_raises_is_raised(stand_in: Path) -> None:
    def refuses(value: int) -> int:
        raise KeyError("no such tissue")

    with pytest.raises(KeyError, match="no such tissue"):
        sources.substituted(6001, **{"hashing.double": refuses})
    assert not [name for name in sources.MODULE_FILES if name in sys.modules]


def test_a_run_is_made_however_numpy_reports_errors(stand_in: Path) -> None:
    with pytest.raises(FloatingPointError):
        with np.errstate(all="raise"):
            np.exp(np.float64(-1000.0))
    with np.errstate(all="raise"):
        nodes, _ = sources.substituted(6001)
    assert nodes["tiny"].tolist() == [0.0]


def test_the_prototype_is_loaded_in_the_part_that_is_asked_for(stand_in: Path) -> None:
    without_wire = {"wire": "raise ModuleNotFoundError('no graph library')\n"}
    with pytest.raises(ModuleNotFoundError, match="no graph library"):
        with sources.prototype(without_wire):
            raise AssertionError("a module that cannot be loaded was loaded")
    assert not [name for name in sources.MODULE_FILES if name in sys.modules]

    # a module is loaded with those that it imports, and no other is
    with sources.prototype(without_wire, only=["sprout"]) as modules:
        assert list(modules) == ["hashing", "sprout"]
        assert sys.modules["sprout"] is modules["sprout"] and "wire" not in sys.modules
    assert not [name for name in sources.MODULE_FILES if name in sys.modules]
    # what a block gave can be used after it
    assert modules["sprout"].steps(4) == 9
    with sources.prototype(without_wire, only=("field", "tissue")) as modules:
        assert list(modules) == ["hashing", "tissue", "grow", "plan", "sprout", "field"]
        assert modules["plan"].grown is sources.cached_eye is modules["grow"].grown
    with sources.prototype(only=()) as modules:
        assert modules == {}
    with pytest.raises(ValueError, match="The prototype has no module \\['weave'\\]"):
        with sources.prototype(only=["sprout", "weave"]):
            pass
    # every file is checked, also when a part is asked for
    (stand_in / "proto" / "wire.py").write_text("MARK = 'other'\n")
    with pytest.raises(sources.Changed, match="wire.py is not the file that was copied"):
        with sources.prototype(only=["sprout"]):
            raise AssertionError("a part of a changed prototype was run")


def test_a_run_with_other_text_calls_what_the_package_gives_by_a_name(stand_in: Path) -> None:
    """What the prototype defines inside a function has no name by which it could be
    replaced: its text is changed so that it asks a name of its module."""
    asks = (
        "import hashing as H\n\nGIVEN = None\n\n\n"
        "def steps(seed):\n    return GIVEN(seed) + H.double(1)\n"
    )
    nodes, _ = sources.substituted(
        6001, {"sprout": asks}, **{"sprout.GIVEN": lambda seed: 40}
    )
    assert nodes["steps"].tolist() == [42]
    # other text alone is a run of that text
    nodes, _ = sources.substituted(6001, changed={"sprout": asks.replace("GIVEN(seed)", "5")})
    assert nodes["steps"].tolist() == [7]
    with pytest.raises(
        RuntimeError, match="never called what stood for \\['sprout.GIVEN'\\]"
    ):
        sources.substituted(
            6001,
            {"sprout": asks.replace("GIVEN(seed)", "seed")},
            **{"sprout.GIVEN": lambda seed: 40},
        )
    with pytest.raises(ValueError, match="The prototype has no 'sprout.GIVEN'"):
        sources.substituted(6001, **{"sprout.GIVEN": lambda seed: 40})
    with pytest.raises(ValueError, match="The prototype has no module \\['weave'\\]"):
        sources.substituted(6001, {"weave": asks})


def test_records_cannot_be_made_of_another_prototype(stand_in: Path) -> None:
    with pytest.raises(ValueError, match="0 lines of the prototype's assemble begin with"):
        record_stages.with_records()


def test_the_reference_is_copied_once_and_not_written_over(
    stand_in: Path, tmp_path: Path
) -> None:
    origin = tmp_path / "origin"
    origin.mkdir()
    (origin / "one.txt").write_text("one")
    (origin / "two.txt").write_text("two")
    copied = {
        "networks/one.txt": origin / "one.txt",
        "measurement/flow/two.txt": origin / "two.txt",
    }

    sources.collect(copied)
    sources.collect(copied)

    assert sources.read("networks/one.txt") == b"one"
    assert sources.read("measurement/flow/two.txt") == b"two"
    assert (
        len(sources.checksums()) == 15 and sources.read("proto/wire.py") == b"MARK = 'wire'\n"
    )
    (origin / "one.txt").write_text("another")
    with pytest.raises(sources.Changed, match="is there with other bytes"):
        sources.collect(copied)
    assert sources.read("networks/one.txt") == b"one"
    with pytest.raises(FileNotFoundError, match="Not there to be copied"):
        sources.collect({"networks/three.txt": origin / "three.txt"})


# A stand-in for the module of the generator that builds and saves a field: it asks for
# the eye as the generator does and writes four small files.
ASSEMBLE_THAT_SAVES = (
    "from pathlib import Path\n\nfrom plan import eye_plan\n\n\n"
    "def make(seed, centre, side, margin, prefix=None):\n"
    "    state, nodes = eye_plan(seed)\n"
    "    for ending in ('_nodes.parquet', '_segments.parquet', '.json', '_layers.npz'):\n"
    "        Path(f'{prefix}{ending}').write_text(f'{state[\"seed\"]} {side} {len(nodes)}')\n"
)


def test_the_reference_is_made_again_of_what_is_absent_and_nothing_is_written_over(
    stand_in: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``reference.remake`` with a stand-in for the generator: it asks for every source
    file first; then makes the eyes that are not cached, the networks, for which the
    generator is handed the cached eyes and grown ones, and the stage records, in that
    order; records the checksum of every file that it made; leaves a file that is
    there as it is; makes nothing a second time; and refuses a network of which only
    some files are there."""
    grown: list[int] = []
    recorded: list[int] = []

    def an_eye(seed: int) -> tuple[dict[str, Any], pd.DataFrame]:
        grown.append(seed)
        return {"params": {}, "seed": seed}, NODE_TABLE

    def a_stage_record(arguments: list[str]) -> None:
        (seed,) = arguments
        name = record_stages.record_name(int(seed))
        (stand_in / name).parent.mkdir(parents=True, exist_ok=True)
        (stand_in / name).write_text(f"stages of {seed}")
        sources.record_checksums([name])
        recorded.append(int(seed))

    monkeypatch.setattr(remake, "grown_as_the_generator_keeps_it", an_eye)
    monkeypatch.setattr(record_stages, "main", a_stage_record)
    (stand_in / "proto" / "assemble.py").write_text(ASSEMBLE_THAT_SAVES)
    sources.record_checksums(["proto/assemble.py"])

    # the rule for what a network draws is a source file too, and it is not there yet
    with pytest.raises(ValueError, match="'drawn_table/dissolve.py' is no file of the"):
        remake.remake(say=lambda line: None)
    (stand_in / "drawn_table").mkdir()
    (stand_in / "drawn_table" / "dissolve.py").write_text("RULE = 1\n")
    sources.record_checksums(["drawn_table/dissolve.py"])
    (stand_in / "proto" / "wire.py").rename(stand_in / "wire.py")
    with pytest.raises(sources.Missing, match="wire.py is not there"):
        remake.remake(say=lambda line: None)
    (stand_in / "wire.py").rename(stand_in / "proto" / "wire.py")
    assert grown == [] and recorded == []

    cached = (stand_in / "cache" / "eye6001.pkl").read_bytes()
    said: list[str] = []
    made = remake.remake(say=said.append)

    networks = [
        name for seed in sources.EYES for name in sources.network_files(seed, sources.FIELD)
    ] + sources.network_files(sources.WIDE_EYE, sources.WIDE_FIELD)
    stages = [record_stages.record_name(seed) for seed in sources.REFERENCE_EYES]
    assert made == ["cache/eye6002.pkl", "cache/eye6003.pkl", *networks, *stages]
    assert len(made) == 2 + 36 + 3 and sources.missing(made) == []
    # the eye that was there is the eye that it was, and each other eye was grown once
    assert (stand_in / "cache" / "eye6001.pkl").read_bytes() == cached
    assert grown == [6002, 6003, 6004, 6005, 6006, 6007, 6008] and recorded == [
        6001,
        6002,
        6003,
    ]
    # the generator was handed the eye of every network, and the side of its field
    assert (stand_in / "networks" / "eye6001_6mm_fovea.json").read_text() == "6001 6.0 4"
    assert (stand_in / "networks" / "eye6007_3mm_fovea.json").read_text() == "6007 3.0 4"
    assert set(made) <= set(sources.checksums())
    assert said[0].startswith("numpy computes here ")
    assert said[1] == "made cache/eye6002.pkl: no checksum was recorded for it before"
    assert all(name in " ".join(said) for name in made)

    # nothing is made a second time, and nothing is written over
    assert remake.remake(say=lambda line: None) == []
    assert len(grown) == 7 and len(recorded) == 3
    # a file that is made again with the bytes that were recorded is said to have them
    (stand_in / "cache" / "eye6002.pkl").unlink()
    said.clear()
    assert remake.remake(say=said.append) == ["cache/eye6002.pkl"]
    assert said[1] == "made cache/eye6002.pkl: the bytes that were recorded"
    (stand_in / "networks" / "eye6004_3mm_fovea_layers.npz").unlink()
    with pytest.raises(ValueError, match="eye 6004, 3mm_fovea, some are in .* whole or not"):
        remake.remake(say=lambda line: None)
    assert remake.source_files() == [
        *sources.MODULE_FILES.values(),
        "drawn_table/dissolve.py",
    ]
    assert len(remake.source_files()) == 13


def test_the_copies_are_the_files_that_the_checksums_name() -> None:
    there = Path("/there")
    origin = sources.copies(
        there / "prototype", there / "kit", there / "measured", there / "d.py"
    )
    recorded = sources.checksums()

    stages = [record_stages.record_name(seed) for seed in sources.REFERENCE_EYES]
    assert stages == [f"stages/eye{seed}_3mm_fovea.npz" for seed in (6001, 6002, 6003)]
    assert sorted(recorded) == sorted([*origin, *stages])
    assert all(
        len(digest) == 64 and set(digest) <= set("0123456789abcdef")
        for digest in recorded.values()
    )
    by_directory: dict[str, int] = {}
    for name in recorded:
        by_directory[name.split("/")[0]] = by_directory.get(name.split("/")[0], 0) + 1
    assert by_directory == {
        "cache": 3,
        "drawn_table": 1,
        "kit": 1,
        "measurement": 7,
        "networks": 36,
        "proto": 11,
        "stages": 3,
    }
    assert origin["proto/field.py"] == there / "prototype" / "proto" / "field.py"
    assert origin["kit/interchange.py"] == there / "kit" / "interchange.py"
    assert origin["cache/eye6002.pkl"] == there / "prototype" / "cache" / "eye6002.pkl"
    assert (
        origin["networks/eye6001_6mm_fovea_layers.npz"]
        == there / "prototype" / "networks" / "eye6001_6mm_fovea_layers.npz"
    )
    assert origin["measurement/report.json"] == there / "measured" / "report.json"
    assert (
        origin["measurement/flow/combined_6003_fovea3_flow.npz"]
        == there / "measured" / "work" / "flow" / "combined_6003_fovea3_flow.npz"
    )
    assert origin["drawn_table/dissolve.py"] == there / "d.py"
    assert sources.network_files(6008) == [
        "networks/eye6008_3mm_fovea_nodes.parquet",
        "networks/eye6008_3mm_fovea_segments.parquet",
        "networks/eye6008_3mm_fovea.json",
        "networks/eye6008_3mm_fovea_layers.npz",
    ]


def test_the_reference_is_looked_for_in_the_data_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path))
    assert sources.directory() == tmp_path / "capillary_reference"
    assert sorted(sources.missing()) == sorted(sources.checksums())
    with pytest.raises(
        sources.Missing, match="is data that is not distributed with the package"
    ):
        sources.network_prefix(6001)
    with pytest.raises(sources.Missing):
        sources.cached_eye(6001)
    with pytest.raises(sources.Missing):
        with sources.prototype():
            raise AssertionError("there is no prototype to run")
    assert not list(tmp_path.iterdir())


# ----------------------------------------------------------------------------
# what is fed in, with the stand-in for the prototype
# ----------------------------------------------------------------------------
# The numbers of the stand-in: the streams of its noises and of its draws for the
# pathways, and the eye and its tissue sites.
ITS_STREAMS = {"ring": 7, "depth": 8, "warp": 9, "feed": 101, "drain": 102, "begin": 103}
ITS_STREAM_OF_THE_NERVE_FIBRE_BED = 11
EYE, SITES = 6001, 7


def its_noise(
    stream: int, lengths: tuple[float, float], component: int, x: Any, y: Any
) -> np.ndarray:
    """What the noise of the stand-in gives for the eye at places."""
    return np.sin(lengths[0] * x + lengths[1] * y + stream + component) + 1e-4 * EYE


def its_sine(x: Any, y: Any, salt: float) -> np.ndarray:
    """What the stand-in gives for its number of a place."""
    return np.mod(np.asarray(x) + 0.25 * np.asarray(y) + salt / 100.0, 1.0)


def an_eye_made_by_hand() -> tuple[dict[str, Any], pd.DataFrame]:
    """A growth state that was not grown, with the anatomy of its seed and seven tissue
    sites, and a node table made by hand that carries its landmarks: an arterial tree
    with two terminals and a venous tree with three, the last of them without a site."""
    anat = plexus.eye_anatomy(EYE)
    state = {
        "seed": EYE,
        "anat": anat,
        "params": plexus.parameters(),
        "pts": np.zeros((SITES, 2)),
    }
    nodes = pd.DataFrame(
        {
            "x": [1.2, 1.1, 1.0, 1.0, 1.2, 1.1, 1.0, 1.0, 1.05],
            "y": [0.5, 0.5, 0.55, 0.45, -0.6, -0.6, -0.55, -0.65, -0.7],
            "z": 0.0,
            "parent": [-1, 0, 1, 1, -1, 4, 5, 5, 5],
            "radius": [0.012, 0.011, 0.005, 0.005, 0.014, 0.013, 0.006, 0.006, 0.006],
            "vtype": [1, 1, 1, 1, 2, 2, 2, 2, 2],
            "layer": 0,
            "link": -1,
            "flow": [2.0, 2.0, 1.0, 1.0, 3.0, 3.0, 1.0, 1.0, 1.0],
            "site": [0, 4, 3, 5, 1, 0, 2, 6, -1],
        }
    )
    nodes.attrs["anat"] = {
        "disc": [float(value) for value in anat["disc"]],
        "disc_radius": float(anat["disc_radius"]),
        "fovea": [0.0, 0.0],
        "cup_radius": float(anat["cup_radius"]),
        "eye": dict(anat["eye"]),
    }
    return state, nodes


def test_the_layers_that_are_fed_in_have_the_traits_and_the_noises_of_the_prototype(
    stand_in: Path,
) -> None:
    state, _ = an_eye_made_by_hand()

    model = sources.reference_layers(EYE, state)

    assert isinstance(model, sources.ReferenceLayers) and isinstance(model, layers.Layers)
    assert model.params == layers.parameters(sources.pinned_layer_parameters())
    # the traits are the prototype's, under the names of the package and in their order
    assert list(model.traits) == list(layers.TRAITS)
    assert model.traits == {
        "pit_width": 1.1,
        "t_crit": 70.0,
        "pit_floor": 5.0,
        "outer_centre": 220.0,
        "layer_scale": 1.02,
        "nfl_scale": 0.97,
        "hump_shift_superior": 3.0,
        "hump_shift_inferior": -4.0,
        "density": 1.05,
        "density_bed_0": 0.9,
        "density_bed_1": 1.0,
        "density_bed_2": 1.1,
        "density_bed_3": 1.2,
        "lumen": 6.4,
        "free_zone": 28.0,
        "blood_flow": 44.0,
        "ring_phase": 0.25,
    }
    assert model.prototype_traits["outline_phase"] == 0.25
    assert model.prototype_traits["hump_shift"] == [3.0, -4.0]
    assert model.prototype_traits["disc"] == list(state["anat"]["disc"])

    # the two noises are the prototype's: of the eye, its streams and its wavelengths,
    # the noise of the depth with a component for each bed; places broadcast
    x, y = np.array([[0.1, 0.2, 0.3]]), np.array([[1.0], [2.0]])
    ring = model.ring_noise(x, y)
    assert ring.shape == (2, 3)
    assert np.array_equal(ring, its_noise(ITS_STREAMS["ring"], (0.10, 0.40), 0, x, y))
    assert float(model.ring_noise(0.5, -0.5)) == its_noise(7, (0.10, 0.40), 0, 0.5, -0.5)
    for bed in (1, 2, 3):
        depth = model.depth_noise(bed, x, y)
        theirs = its_noise(ITS_STREAMS["depth"], (0.06, 0.25), bed - 1, x, y)
        assert depth.shape == (2, 3) and np.array_equal(depth, theirs)
    for no_bed in (0, 4, True, 2.0, "deep"):
        with pytest.raises(ValueError, match="The bed|The beds are numbered"):
            model.depth_noise(no_bed, x, y)

    # every rule is the package's: a model of the package with these traits and these
    # noises put into it by hand has the same layers, lines and beds
    class ByHand(layers.Layers):
        def ring_noise(self, px: Any, py: Any) -> np.ndarray:
            px, py = np.broadcast_arrays(np.asarray(px, float), np.asarray(py, float))
            return its_noise(ITS_STREAMS["ring"], (0.10, 0.40), 0, px, py)

        def depth_noise(self, bed: int, px: Any, py: Any) -> np.ndarray:
            px, py = np.broadcast_arrays(np.asarray(px, float), np.asarray(py, float))
            return its_noise(ITS_STREAMS["depth"], (0.06, 0.25), bed - 1, px, py)

    by_hand = ByHand(EYE, state["anat"], state["params"], sources.pinned_layer_parameters())
    by_hand.traits = dict(model.traits)
    px, py = np.linspace(-2.0, 3.0, 41), np.linspace(1.5, -1.0, 41)
    for name, thickness in model.thickness(px, py).items():
        assert np.array_equal(thickness, by_hand.thickness(px, py)[name]), name
    theta = np.linspace(0.0, 2.0 * np.pi, 37)
    assert np.array_equal(model.zone_radius(theta), by_hand.zone_radius(theta))
    for extra_um, spacing in ((0.0, 0.032), (2.0, 0.040), (32.0, 0.042)):
        edge = model.inner_edge(extra_um, spacing)
        assert len(edge) >= 12 and np.array_equal(edge, by_hand.inner_edge(extra_um, spacing))
    for bed in (1, 2, 3):
        assert np.array_equal(model.bed_depth(bed, px, py), by_hand.bed_depth(bed, px, py))
        assert np.array_equal(model.bed_length(bed, px, py), by_hand.bed_length(bed, px, py))
    # and they are not the layers that the package draws for the seed itself
    own = layers.Layers(
        EYE, state["anat"], state["params"], sources.pinned_layer_parameters()
    )
    assert own.traits["t_crit"] != 70.0
    assert not np.array_equal(model.inner_edge(0.0, 0.032), own.inner_edge(0.0, 0.032))
    assert not np.array_equal(model.bed_depth(3, px, py), own.bed_depth(3, px, py))

    # the model says what it was given
    described = model.describe()
    assert json.loads(json.dumps(described)) == described
    assert described["model"] == "reference.sources.ReferenceLayers"
    assert described["traits"] == model.traits
    assert described["noises_of_the_prototype"] == {
        "ring": [7, 0.10, 0.40],
        "depth": [8, 0.06, 0.25],
    }
    # what is no growth state, or the state of another eye, is refused
    with pytest.raises(ValueError, match="made of the growth state of an eye"):
        sources.reference_layers(EYE, {"seed": EYE})
    with pytest.raises(ValueError, match="This anatomy is not that of seed 6002"):
        sources.reference_layers(6002, state)


def test_a_trait_that_the_prototype_did_not_give_is_not_made_up(
    stand_in: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state, _ = an_eye_made_by_hand()
    monkeypatch.setattr(sources, "TRAITS", (*layers.TRAITS, "a_new_trait"))
    with pytest.raises(ValueError, match="cannot be made of the one for the other"):
        sources.reference_layers(EYE, state)


def test_the_plan_that_is_fed_in_draws_what_the_prototype_drew(stand_in: Path) -> None:
    state, nodes = an_eye_made_by_hand()
    before = nodes.copy(deep=True)

    plan = sources.ReferencePlan.of_eye(state, nodes)

    # it is the plan of the package, made with the pinned parameters and the layers of
    # the reference
    assert isinstance(plan, sources.ReferencePlan) and isinstance(plan, wiring.EyePlan)
    assert plan.params == bed_params.parameters(sources.pinned_parameters())
    assert isinstance(plan.layers, sources.ReferenceLayers) and plan.seed == EYE
    assert plan.drawn_record["rule"] == "every row" and nodes.equals(before)
    pathways = plan.pathways
    assert pathways["terminal"].tolist() == [2, 3, 6, 7, 8]
    # the blood of the eye is the trait of the prototype
    assert plan.table["flow"][0] == pytest.approx(44.0 / 60.0, rel=1e-12)
    assert pathways["flow"].tolist() == pytest.approx([44.0 / 120.0] * 5, rel=1e-12)

    # the kind of a pathway: one number per tissue site from a generator seeded with the
    # eye, for arteries and for veins, read at the site of the terminal, and for a
    # terminal without a site at its row number counted round the sites
    feed = np.random.default_rng([EYE, ITS_STREAMS["feed"]]).random(SITES)
    drain = np.random.default_rng([EYE, ITS_STREAMS["drain"]]).random(SITES)
    vessel, site, row = (
        pathways["vessel"].to_numpy(),
        nodes["site"].to_numpy(),
        [2, 3, 6, 7, 8],
    )
    at = [3, 5, 2, 6, 8 % SITES]
    drawn = plan._kind_draw(vessel, site[row], np.array(row))
    assert drawn.tolist() == [feed[3], feed[5], drain[2], drain[6], drain[1]]
    limits = np.cumsum(plan.params["venous_kinds"])
    of_veins = ("S", "SI", "SID", "ID", "I", "D", "SD")
    for k, (kind, widened) in enumerate(zip(pathways["kind"], pathways["widened"])):
        if vessel[k] == ARTERY:
            assert kind == ("I" if feed[at[k]] < plan.params["artery_fed_straight"] else "SI")
        else:
            as_drawn = of_veins[int(np.searchsorted(limits, drain[at[k]], side="right"))]
            assert kind == as_drawn + ("D" if widened else "")
    # where a collecting venule begins: first the directions of all sites, then their
    # shares, from one generator; the share is handed over as it was drawn
    generator = np.random.default_rng([EYE, ITS_STREAMS["begin"]])
    direction = generator.uniform(0.0, 2.0 * np.pi, SITES)
    share = generator.uniform(0.25, 1.0, SITES)
    shares, directions = plan._begin_draws(vessel, site[row], np.array(row))
    assert shares.tolist() == share[at].tolist() and (0.25 <= shares).all()
    assert directions.tolist() == direction[at].tolist()
    deep = np.array(["D" in kind for kind in pathways["kind"]]) & (vessel == VEIN)
    moved = np.hypot(pathways["begin_x"] - pathways["x"], pathways["begin_y"] - pathways["y"])
    assert deep.any() and (moved[deep] > 0.0).all() and (moved[~deep] == 0.0).all()
    assert (moved <= plan.params["collecting_from_terminal"] + 1e-12).all()

    # which vessel lies on top at a crossing: the prototype's number of the place as it
    # is given, against the share of its side of the disc
    disc_x = float(state["anat"]["disc"][0])
    x = np.array([0.123456789, disc_x - 1e-9, disc_x + 1e-9, 6.5, -2.25])
    y = np.array([0.5, -0.5, 1.5, 0.0, 3.0])
    temporal, nasal = plan.params["artery_on_top"]
    assert (temporal, nasal) == (0.77, 0.62)
    on_top = its_sine(x, y, 3.0) < np.where(x > disc_x, nasal, temporal)
    assert plan.artery_on_top(x, y).tolist() == on_top.tolist()
    assert plan.artery_on_top(x[:, None], y[None, :]).shape == (5, 5)
    # a number between the two shares puts the artery on top temporal of the centre of
    # the disc and the vein nasal of it; the centre itself is temporal
    between = 4.0 * ((0.70 - 0.03 - disc_x) % 1.0)
    beside = np.array([0.0, disc_x - 1e-9, disc_x, disc_x + 1e-9, disc_x + 1.0])
    assert np.allclose(its_sine(beside, between - 4.0 * (beside - disc_x), 3.0), 0.70)
    there = plan.artery_on_top(beside, between - 4.0 * (beside - disc_x))
    assert there.tolist() == [True, True, True, False, False]
    # and a number just below a share is below it under the salt of a crossing alone
    assert plan.artery_on_top(0.235, 2.0) and its_sine(0.235, 2.0, 4.0) > temporal
    assert plan.artery_on_top(5.085, 2.0) and its_sine(5.085, 2.0, 4.0) > nasal
    # the four numbers of the course of a vessel, along the last axis
    course = plan.course_draws(x, y)
    assert course.shape == (5, 4)
    for k, salt in enumerate((31.0, 32.0, 33.0, 34.0)):
        assert np.array_equal(course[:, k], its_sine(x, y, salt))
    assert plan.course_draws(x[:, None], y[None, :]).shape == (5, 5, 4)
    # the waviness of the tissue: the two components of one noise of the prototype
    lengths = plan.params["warp_lengths"]
    in_x, in_y = plan.warp(x, y)
    assert np.array_equal(in_x, its_noise(ITS_STREAMS["warp"], lengths, 0, x, y))
    assert np.array_equal(in_y, its_noise(ITS_STREAMS["warp"], lengths, 1, x, y))
    assert plan.warp(x[:, None], y[None, :])[1].shape == (5, 5)

    # the plan of the package for the same eye draws otherwise
    own = wiring.eye_plan(state, nodes, sources.pinned_parameters(), layers=plan.layers)
    assert own.pathways["terminal"].tolist() == [2, 3, 6, 7, 8]
    assert not np.array_equal(own.course_draws(x, y), course)
    assert not np.array_equal(own._kind_draw(vessel, site[row], np.array(row)), drawn)
    # and its numbers are of the cell that holds a place, where the prototype's are of
    # the place as it is given
    beside = 0.1 + 1e-9
    assert np.array_equal(own.course_draws(0.1, 0.2), own.course_draws(beside, 0.2))
    assert plan.course_draws(0.1, 0.2)[0] != plan.course_draws(beside, 0.2)[0]


def test_a_plan_is_fed_only_with_what_is_of_the_reference(stand_in: Path) -> None:
    state, nodes = an_eye_made_by_hand()
    own_layers = layers.Layers.of_state(state)
    with pytest.raises(ValueError, match="made with the layers of the reference"):
        sources.ReferencePlan.of_eye(state, nodes, layers=own_layers)
    for no_state in ({"seed": EYE, "anat": state["anat"]}, None, {**state, "seed": "one"}):
        with pytest.raises(ValueError, match="made of the growth state of an eye"):
            sources.ReferencePlan.of_eye(no_state, nodes)
    with pytest.raises(ValueError, match="Unknown parameter"):
        sources.ReferencePlan.of_eye(state, nodes, {"no_such_rule": 1.0})
    # other parameters and other layers of the reference are taken
    wider = {**sources.pinned_parameters(), "warp_lengths": (0.05, 0.2)}
    given = sources.reference_layers(EYE, state)
    plan = sources.ReferencePlan(state, nodes, wider, given)
    assert plan.layers is given and plan.params["warp_lengths"] == (0.05, 0.2)
    assert np.array_equal(plan.warp(0.3, 0.4)[1], its_noise(9, (0.05, 0.2), 1, 0.3, 0.4))


def a_request_without_vessels(
    state: dict[str, Any], table: pd.DataFrame, of_the_eye: layers.Layers, box: tissue.Box
) -> nerve_fibre.NerveFibreRequest:
    """What stands in a box of an eye in which nothing stands: no drawn vessel, no
    superficial bed and no node that feeds or drains."""
    none, no_row = np.zeros(0), np.zeros(0, dtype=np.int64)
    places = {"node": no_row, "x": none, "y": none}
    return nerve_fibre.NerveFibreRequest(
        key=tissue.seed_key(of_the_eye.seed),
        layers=of_the_eye,
        plan=wiring.eye_plan(state, table, sources.pinned_parameters(), of_the_eye),
        box=box,
        drawn=types.SimpleNamespace(
            x=none, y=none, depth=none, radius=none, vtype=no_row, row=no_row
        ),
        nodes=pd.DataFrame({**places, "depth": none, "lean": none}),
        pieces=pd.DataFrame({"a": no_row, "b": no_row, "name": no_row.astype(np.uint64)}),
        feeding=pd.DataFrame({**places, "pathway": no_row}),
        draining=pd.DataFrame(places),
        lumen=0.0065,
        params=sources.pinned_parameters(),
    )


def test_the_rule_of_the_nerve_fibre_bed_is_fed_the_draws_of_the_prototype(
    stand_in: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """For as long as its block runs, the rule of the package for the bed of the nerve
    fibre layer draws what the prototype drew, through the three functions through
    which it draws: the candidates of the box that the prototype is asked for as it
    reads a box, under its stream of that bed and at 520 per mm^2, each named by its
    number in the box; the three numbers of a capillary as the prototype's sine of the
    place of its candidate; and the waves of the swing as those of the prototype's
    noise of the stream after. Afterwards the rule draws as the package has it. And
    the rule does ask through these three names while it lays a bed, each once: the
    block counts it, and the generator of the reference refuses a bed for which a
    draw was not asked for."""
    key = tissue.seed_key(EYE)
    box = (1.0, 2.0, -0.5, 0.25)
    drawing = ("_candidates", "_capillary_draws", "_swing_waves")
    own = [getattr(nerve_fibre, name) for name in drawing]

    with sources.nerve_fibre_draws_of_the_prototype(EYE) as asked:
        assert all(
            getattr(nerve_fibre, name) is not function for name, function in zip(drawing, own)
        )
        assert asked == dict.fromkeys(drawing, 0)
        names, places, marks = nerve_fibre._candidates(key, box)
        assert places.tolist() == [[1.0, -0.5], [2.0, -0.5], [1.0, 0.25], [1.5, -0.125]]
        stream = ITS_STREAM_OF_THE_NERVE_FIBRE_BED
        assert marks.tolist() == [EYE % 7 / 10.0, stream / 100.0, 0.52, 0.5]
        assert names.dtype == np.int64
        assert names.tolist() == [[0, 0, 0], [0, 0, 1], [0, 0, 2], [0, 0, 3]]

        chosen = [3, 1]
        draws = nerve_fibre._capillary_draws(key, names[chosen])
        at_x, at_y = places[chosen, 0], places[chosen, 1]
        for drawn, salt in zip(draws, (21.0, 22.0, 23.0), strict=True):
            assert np.array_equal(drawn, its_sine(at_x, at_y, salt))

        vectors, phase = nerve_fibre._swing_waves(key)
        assert vectors.tolist() == [[0.12, 0.5], [1.0, 2.0]]
        assert phase.tolist() == [stream + 1.0, float(EYE)]
        assert np.isfinite(tissue.noise(places, (vectors, phase))).all()

        with pytest.raises(ValueError, match="the rule draws for another eye"):
            nerve_fibre._candidates(tissue.seed_key(EYE + 1), box)
        assert asked == dict.fromkeys(drawing, 1)
    assert [getattr(nerve_fibre, name) for name in drawing] == own

    # the rule draws as the package has it also after a block that was left by an error
    with pytest.raises(RuntimeError, match="stopped"):
        with sources.nerve_fibre_draws_of_the_prototype(EYE):
            raise RuntimeError("stopped")
    assert [getattr(nerve_fibre, name) for name in drawing] == own
    of_the_package = nerve_fibre._candidates(key, box)[1]
    assert len(of_the_package) > 100 and not np.array_equal(of_the_package[:4], places)

    # the generator is the rule of the package with these draws, for a request of the
    # reference and for no other
    state, table = an_eye_made_by_hand()
    request = a_request_without_vessels(
        state, table, sources.reference_layers(EYE, state), box
    )
    bed = sources.reference_radial_capillaries(request)
    assert isinstance(bed, nerve_fibre.NerveFibreBed)
    assert (bed.record["rule"], bed.record["candidates"]) == ("radial capillaries", 4)
    assert [getattr(nerve_fibre, name) for name in drawing] == own
    # while it lays that request, the rule asks for each of its three draws through the
    # name under which the prototype's numbers stand, once: a rule that drew one of them
    # by another way would lay a bed of its own numbers
    assert bed.record["asked_for"] > 0
    with sources.nerve_fibre_draws_of_the_prototype(EYE) as asked:
        again = nerve_fibre.radial_capillaries(request)
        assert asked == dict.fromkeys(drawing, 1)
    assert again.record == bed.record and np.array_equal(again.x, bed.x)
    # and the generator says so where a rule does not
    fed = sources.nerve_fibre_draws_of_the_prototype

    @contextlib.contextmanager
    def unread(seed: int) -> Iterator[dict[str, int]]:
        with fed(seed) as asked:
            yield {**asked, "_swing_waves": 0, "_candidates": 1, "_capillary_draws": 1}

    monkeypatch.setattr(sources, "nerve_fibre_draws_of_the_prototype", unread)
    with pytest.raises(RuntimeError, match="did not ask for its draws through"):
        sources.reference_radial_capillaries(request)
    monkeypatch.setattr(sources, "nerve_fibre_draws_of_the_prototype", fed)
    assert nerve_fibre.radial_capillaries(request).record["candidates"] == len(of_the_package)
    own_layers = layers.Layers.of_state(state)
    with pytest.raises(ValueError, match="belong to the layers of the reference"):
        sources.reference_radial_capillaries(
            a_request_without_vessels(state, table, own_layers, box)
        )
    with pytest.raises(TypeError, match="as a NerveFibreRequest"):
        sources.reference_radial_capillaries({"box": box})


def test_what_is_fed_in_is_made_with_the_pinned_parameters(
    stand_in: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The layers and the plan of the reference are made with the parameters of the two
    files beside the harness, whatever the defaults of the package are."""
    of_layers = {**sources.pinned_layer_parameters(), "cover": 7.5, "svp_blend": 44.0}
    of_beds = {**sources.pinned_parameters(), "warp_lengths": [0.05, 0.2], "deep_cover": 0.5}
    for name, pinned in (("LAYER_PARAMETERS", of_layers), ("PARAMETERS", of_beds)):
        file = tmp_path / f"{name}.json"
        file.write_text(json.dumps(pinned), encoding="utf-8")
        monkeypatch.setattr(sources, name, file)
    state, nodes = an_eye_made_by_hand()

    model = sources.reference_layers(EYE, state)
    plan = sources.ReferencePlan.of_eye(state, nodes)

    assert (model.params["cover"], model.params["svp_blend"]) == (7.5, 44.0)
    assert layers.LAYER_PARAMS["cover"] == 6.0 and model.params["ride"] == 0.3
    assert (plan.params["warp_lengths"], plan.params["deep_cover"]) == ((0.05, 0.2), 0.5)
    assert bed_params.PARAMS["deep_cover"] == 0.45 and plan.params["halo"] == 1.0
    assert plan.layers.params["cover"] == 7.5
    assert np.array_equal(plan.warp(0.3, 0.4)[0], its_noise(9, (0.05, 0.2), 0, 0.3, 0.4))


# ----------------------------------------------------------------------------
# what is kept beside the code
# ----------------------------------------------------------------------------
def test_the_parameters_of_the_reference_are_pinned() -> None:
    pinned = sources.pinned_parameters()

    # every parameter is pinned, so that none follows a default that changes later
    assert list(pinned) == list(bed_params.PARAMS)
    assert pinned["stems"] == 0 and pinned["side_trees"] == 0
    assert pinned["greatest_gap"] == 0.0 and pinned["ring_lumen"] == 1.0
    merged = bed_params.parameters(pinned)
    for name, value in merged.items():
        default = bed_params.PARAMS[name]
        assert type(value) is type(default), name
        if isinstance(default, tuple):
            assert [type(item) for item in value] == [type(item) for item in default], name
    # the lengths of the field and of a round, as the reference networks were built
    assert (merged["margin"], merged["halo"], merged["rounds"]) == (0.4, 1.0, 24)
    assert (merged["step"], merged["reach"], merged["lattice"]) == (0.010, 0.024, 0.020)

    # and so is every parameter of the layer model
    of_layers = sources.pinned_layer_parameters()
    assert list(of_layers) == list(layers.LAYER_PARAMS)
    merged = layers.parameters(of_layers)
    for name, value in merged.items():
        assert type(value) is type(layers.LAYER_PARAMS[name]), name
        if isinstance(value, tuple):
            assert len(value) == len(layers.LAYER_PARAMS[name]), name
    # how much of a bed is asked for, and where it begins, as the networks were built
    assert [merged[f"length_{bed}"] for bed in ("svp", "icp", "dcp")] == [26.9, 23.6, 21.7]
    assert (merged["rise_icp"], merged["rise_dcp"]) == ((0.25, 60.0, 2.0), (0.25, 60.0, 32.0))
    assert merged["rise_power"] == (0.75, 0.5, 0.5) and merged["icp_blend"] == (2.0, 30.0)
    assert (merged["t_crit"], merged["zone_cap"], merged["rpc_from"]) == (
        (67.0, 9.0),
        0.93,
        17.9,
    )
    # the noises of the prototype have the wavelengths that those of the package have
    assert merged["ring_wobble"][1:] == sources.RING_NOISE_LENGTHS
    assert merged["depth_noise"] == sources.DEPTH_NOISE_LENGTHS
    assert merged["ring_wobble"][0] == 0.09 and merged["large_from_disc"] == 0.3
    assert merged["sheet_level"] == 0.0
    assert sources.LUMEN_CLIP == bed_params.parameters(pinned)["lumen_clip"]


def test_what_the_tests_read_beside_their_code_is_in_the_source_distribution() -> None:
    included = [
        line.split()
        for line in (REPOSITORY / "MANIFEST.in").read_text(encoding="utf-8").splitlines()
        if line.startswith("recursive-include tests")
    ]
    assert included == [["recursive-include", "tests", "*.py", "*.json"]]
    kept = sorted(
        path.name for path in (REPOSITORY / "tests" / "reference").iterdir() if path.is_file()
    )
    assert kept == [
        "__init__.py",
        "checksums.json",
        "compare.py",
        "convert.py",
        "layer_params.json",
        "other_environment.py",
        "params.json",
        "record_stages.py",
        "remake.py",
        "sources.py",
    ]


# ----------------------------------------------------------------------------
# the reference itself
# ----------------------------------------------------------------------------
def the_reference(*names: str) -> None:
    """Skip a test where a file of the reference that it needs is not in the data
    directory. A file that is there with other bytes is found where it is read."""
    absent = sources.missing(names)
    if absent:
        more = f" and {len(absent) - 1} more" if len(absent) > 1 else ""
        pytest.skip(f"not in the data directory: {sources.directory() / absent[0]}{more}")


def where_the_reference_was_made() -> None:
    """Skip a test that holds a run to the saved bytes where numpy computes otherwise
    than it did when they were saved: there the prototype itself grows another network,
    a few of its capillaries on another course, and the geometry gives a node table
    other last digits."""
    if not sources.in_reference_environment():
        pytest.skip(
            "numpy computes here with other instructions than where the reference "
            "networks were made (the wave vectors of the probe have other last digits): "
            "the bytes of the reference are asked for in that environment alone"
        )


def test_the_environment_of_the_reference_is_known_by_the_waves_of_one_noise(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    probe = sources.environment()
    assert len(probe) == 64 and set(probe) <= set("0123456789abcdef")
    assert sources.environment() == probe
    assert sources.in_reference_environment() == (probe == sources.ENVIRONMENT)
    # the probe is a noise of the pattern as the package makes it: the six orientations
    # of the tissue of eye 6001, whose wave vectors the package computes to the same bits
    lengths = tuple(sources.pinned_parameters()["axis_lengths"])
    assert (sources.PROBE_STREAM, sources.PROBE_LENGTHS) == (tissue.STREAMS["axis"], lengths)
    digest = hashlib.sha256()
    for component in range(sources.PROBE_COMPONENTS):
        vectors, _ = tissue.waves(
            tissue.seed_key(sources.PROBE_EYE),
            sources.PROBE_STREAM,
            sources.PROBE_LENGTHS,
            sources.PROBE_WAVES,
            component=component,
        )
        digest.update(vectors[:, 0].tobytes() + vectors[:, 1].tobytes())
    assert digest.hexdigest() == probe

    # where numpy computes otherwise, a test that asks for the bytes is skipped and says why
    monkeypatch.setattr(sources, "ENVIRONMENT", probe)
    where_the_reference_was_made()
    monkeypatch.setattr(sources, "ENVIRONMENT", probe[::-1])
    assert not sources.in_reference_environment()
    with pytest.raises(pytest.skip.Exception, match="asked for in that environment alone"):
        where_the_reference_was_made()


def test_the_reference_files_are_the_files_that_were_copied() -> None:
    recorded = sources.checksums()
    absent = sources.missing()
    for name in recorded:
        if name not in absent:
            sources.read(name)
    if absent:
        pytest.skip(
            f"{len(absent)} of the {len(recorded)} files of the reference are not in "
            f"{sources.directory()}; the first is {absent[0]}"
        )


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_package_grows_the_eyes_of_the_reference(seed: int) -> None:
    """Q1: the eye on which a reference network was built is the eye of its seed, grown with
    the numbers that the engine had then."""
    the_reference(f"cache/eye{seed}.pkl")
    cached_state, cached = sources.cached_eye(seed)

    state = plexus.run(seed, sources.GROWTH_PARAMETERS)
    nodes = network.vessel_network(state, seed)

    # what development leaves is the same on every processor
    assert np.array_equal(state["pts"], cached_state["pts"])
    for vessel in (ARTERY, VEIN):
        ours, theirs = state["trees"][vessel], cached_state["trees"][vessel]
        for name in ("par", "flow", "attached"):
            assert np.array_equal(getattr(ours, name), getattr(theirs, name)), (vessel, name)
    assert list(nodes.columns) == list(cached.columns) and len(nodes.columns) == 10
    # a node table has other last digits, and a path can have a node more or less, where
    # the numerical library computes with other instructions: its bytes are asked for
    # where the eyes were cached, and there any difference is another engine
    where_the_reference_was_made()
    assert len(nodes) == len(cached), (
        "Development is the same and the node table has other rows: the geometry of the "
        "package is not the one that drew the eye, or the numerical library computes it "
        "otherwise where it computes the probe alike."
    )
    other = [
        name
        for name in cached.columns
        if nodes[name].dtype != cached[name].dtype
        or nodes[name].to_numpy().tobytes() != cached[name].to_numpy().tobytes()
    ]
    assert not other, (
        f"The node table of seed {seed} is not the cached one in {other}: the geometry of "
        "the package is not the one that drew the eye, or the numerical library computes "
        "it otherwise where it computes the probe alike."
    )


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_a_reference_network_is_held_to_itself(seed: int) -> None:
    the_reference(*sources.network_files(seed))
    prefix = sources.network_prefix(seed)
    nodes, segments, meta = convert.delivered(prefix)
    count, pieces, drawn, outline = THE_NETWORKS[seed]
    assert (len(nodes), len(segments)) == (count, pieces)
    assert int((segments["role"] == 0).sum()) == drawn
    assert len(meta["avascular_zone_outline_mm"]) == outline
    assert meta["field"] == {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4}
    assert meta["built"] == {"halo": 1.0, "flow_solved": False}

    report = compare.compare_prototype(nodes, segments, prefix)
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)

    # a piece moved by 1e-6 mm, a lumen changed by 1e-9 mm and a role changed
    piece = len(segments) // 2
    node = int(segments["a"][piece])
    moved = nodes.copy()
    moved.loc[node, "x"] += 1e-6
    report = compare.compare_prototype(moved, segments, prefix)
    assert not report.holds("Q2") and not report.holds("Q3") and report.holds("Q4", "Q5")
    was = _place_of(nodes, node)
    assert f"the first, in the order of (x, y, depth), at {was}" in str(report)
    assert "pieces of this network alone" in str(report)

    wider = segments.copy()
    wider.loc[piece, "radius"] += 1e-9
    report = compare.compare_prototype(nodes, wider, prefix)
    assert not report.holds("Q4") and report.holds("Q2", "Q3", "Q5")
    assert "1 differ in their radius by more than 1e-12 mm" in str(report)
    assert f"against {float(segments['radius'][piece])!r}" in str(report)

    capillary = int(np.flatnonzero(segments["role"].to_numpy() == 3)[1000])
    relabelled = segments.copy()
    relabelled.loc[capillary, "role"] = 10
    report = compare.compare_prototype(nodes, relabelled, prefix)
    assert not report.holds("Q5") and report.holds("Q2", "Q3", "Q4")
    assert "1 matched pieces differ in their role" in str(report)
    assert "role 9 against 7" in str(report)


def _place_of(nodes: pd.DataFrame, node: int) -> str:
    """The place of a node as a comparison writes it."""
    return (
        "(" + ", ".join(repr(float(nodes[name][node])) for name in ("x", "y", "depth")) + ")"
    )


def a_format_layer_grid(prefix: Path) -> dict[str, np.ndarray]:
    """The layer grid of the format over the field of a network of the prototype, with
    the boundaries that its layer file holds, read at the nearest points of it."""
    with np.load(f"{prefix}_layers.npz") as file:
        saved = {name: file[name] for name in file.files}
    half = sources.SIDE / 2 + sources.MARGIN
    count = round(half / 0.02)
    axis = 0.02 * np.arange(-count, count + 1)
    nearest_x = np.abs(saved["x"][None, :] - axis[:, None]).argmin(axis=1)
    nearest_y = np.abs(saved["y"][None, :] - axis[:, None]).argmin(axis=1)
    grid = {"x": axis, "y": axis.copy()}
    for ours, theirs in compare.SHARED_SURFACES.items():
        grid[ours] = saved[theirs][np.ix_(nearest_y, nearest_x)]
    return grid


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_a_reference_network_is_a_network_of_the_format(seed: int) -> None:
    the_reference(*sources.network_files(seed), f"cache/eye{seed}.pkl")
    prefix = sources.network_prefix(seed)
    state, table = sources.cached_eye(seed)
    count, pieces, drawn_pieces, outline = THE_NETWORKS[seed]

    nodes, segments, meta = convert.as_format(prefix, state, table)

    interchange.validate(nodes, segments, meta)
    assert (len(nodes), len(segments)) == (count, pieces)
    # every drawn piece is found again in the cached node table: it lies on the segment
    # of its row, from the side of the parent, with the radius and the type of the row
    drawn = segments[segments["role"] == 0]
    assert len(drawn) == drawn_pieces and (drawn["tree_segment"] >= 0).all()
    assert (segments["tree_segment"][segments["role"] != 0] == -1).all()
    row = drawn["tree_segment"].to_numpy()
    parent = table["parent"].to_numpy()[row]
    assert (parent >= 0).all()
    assert np.array_equal(drawn["radius"].to_numpy(), table["radius"].to_numpy()[row])
    assert np.array_equal(drawn["kind"].to_numpy(), table["vtype"].to_numpy()[row])
    start = table[["x", "y"]].to_numpy()[parent]
    along = table[["x", "y"]].to_numpy()[row] - start
    length = np.hypot(*along.T)
    place = nodes[["x", "y"]].to_numpy()
    reached = []
    for end in ("a", "b"):
        offset = place[drawn[end].to_numpy()] - start
        reached.append((offset * along).sum(axis=1) / length)
        beside = np.abs(offset[:, 0] * along[:, 1] - offset[:, 1] * along[:, 0]) / length
        assert beside.max() < 1e-12
    assert (reached[0] > -1e-12).all() and (reached[1] < length + 1e-12).all()
    assert (reached[0] < reached[1]).all()
    # a node that stands at a row of the node table is that row
    named = nodes["tree_node"].to_numpy() >= 0
    assert np.array_equal(
        place[named], table[["x", "y"]].to_numpy()[nodes["tree_node"].to_numpy()[named]]
    )
    assert named.sum() > 2000 and not named[drawn["a"].to_numpy()].all()

    # the tables are the saved tables in another order, and say in which
    saved_nodes, saved_segments, saved_meta = convert.delivered(prefix)
    assert np.array_equal(
        nodes[["x", "y", "depth"]].to_numpy(),
        saved_nodes[["x", "y", "depth"]].to_numpy()[nodes.attrs["row"]],
    )
    was = saved_segments.iloc[segments.attrs["row"]]
    number = np.empty(count, dtype=np.int64)
    number[nodes.attrs["row"]] = np.arange(count)
    turned = segments.attrs["turned"]
    assert np.array_equal(segments["a"], number[np.where(turned, was["b"], was["a"])])
    assert np.array_equal(segments["b"], number[np.where(turned, was["a"], was["b"])])
    assert np.array_equal(segments["radius"], was["radius"])
    assert np.array_equal(segments["role"], convert.ROLE_OF[was["role"].to_numpy()])
    assert turned[segments["role"] == 0].all()
    assert meta["removed"]["saved_share"] == (
        saved_meta["growth"]["wiring"]["share_of_the_length_not_drawn_in_what_is_saved"]
    )
    assert len(meta["converted"]["declared_outline_mm"]) == outline
    assert len(meta["pathways"]) == len(saved_meta["units"])

    # and it is the reference network: every equality holds
    report = compare.compare(
        nodes,
        segments,
        meta,
        a_format_layer_grid(prefix),
        prefix,
        outline=np.array(meta["converted"]["declared_outline_mm"]),
    )
    assert report.equal, str(report)
    assert not report.notes
    lower = a_format_layer_grid(prefix)
    lower["z_inl_opl"][40, 50] += np.float32(1e-6)
    report = compare.compare(nodes, segments, meta, lower, prefix)
    assert not report.holds("Q6") and "z_inl_opl differs" in str(report)


@pytest.fixture(scope="module")
def built_again(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[dict[str, Any], dict[str, Any], Path]:
    """The reference field of eye 6001 built again by the copy of the prototype that
    makes records: the tables of the stages, what the prototype returns, and the
    beginning of the names of the four files that it wrote."""
    pytest.importorskip("networkx")
    the_reference(
        *sources.MODULE_FILES.values(), "cache/eye6001.pkl", *sources.network_files(6001)
    )
    where_the_reference_was_made()
    prefix = tmp_path_factory.mktemp("built_again") / "eye6001"
    before = sorted(path for path in sources.directory().rglob("*"))
    tables, made = record_stages.recorded(6001, prefix)
    assert sorted(path for path in sources.directory().rglob("*")) == before
    return tables, made, prefix


def test_the_copy_that_makes_records_builds_the_saved_network(
    built_again: tuple[dict[str, Any], dict[str, Any], Path], tmp_path: Path
) -> None:
    tables, made, prefix = built_again

    assert record_stages.not_as_saved(prefix, 6001) == []
    report = compare.compare_prototype(
        made["nodes"], made["segments"], sources.network_prefix(6001)
    )
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)
    assert list(tables) == [entry["name"] for entry in record_stages.STAGES]
    # a network with another lumen, or built in another time, is not the saved network
    other = tmp_path / "other"
    for ending in sources.NETWORK_ENDINGS:
        shutil.copyfile(f"{prefix}{ending}", f"{other}{ending}")
    assert record_stages.not_as_saved(other, 6001) == []
    segments = pd.read_parquet(f"{other}_segments.parquet")
    segments.loc[5, "radius"] += 1e-12
    segments.to_parquet(f"{other}_segments.parquet")
    described = json.loads(Path(f"{other}.json").read_text(encoding="utf-8"))
    described["seconds"]["geometry"] += 1.0
    described["growth"]["svp"]["fused"] += 1
    Path(f"{other}.json").write_text(json.dumps(described), encoding="utf-8")
    assert record_stages.not_as_saved(other, 6001) == [
        "column 'radius' of the segments",
        "the description",
    ]


def test_the_stage_records_are_what_the_prototype_makes(
    built_again: tuple[dict[str, Any], dict[str, Any], Path],
) -> None:
    tables, _, _ = built_again
    the_reference(record_stages.record_name(6001))
    record = sources.verified(record_stages.record_name(6001))

    assert compare.stages(record) == json.loads(json.dumps(record_stages.STAGES))
    for name, table in tables.items():
        assert compare.stage_difference(record, name, **table) is None, name
    # a tip of the superficial bed that is named otherwise is found at its place
    rounds = {column: values.copy() for column, values in tables["bed1.rounds"].items()}
    rounds["name"][1000] += np.uint64(1)
    said = compare.stage_difference(record, "bed1.rounds", **rounds)
    assert said is not None and "1 rows differ from their partners" in said
    assert f"x = {float(rounds['x'][1000])!r}" in said and "round = " in said


def test_a_network_built_again_is_the_reference_network(
    built_again: tuple[dict[str, Any], dict[str, Any], Path],
) -> None:
    _, made, prefix = built_again
    state, table = sources.cached_eye(6001)

    nodes, segments, meta = convert.as_format(prefix, state, table)

    interchange.validate(nodes, segments, meta)
    report = compare.compare(
        nodes,
        segments,
        meta,
        a_format_layer_grid(prefix),
        sources.network_prefix(6001),
        outline=np.array(made["meta"]["avascular_zone_outline_mm"]),
    )
    assert report.equal, str(report)


class NoiseOfThePackage:
    """The noise of ``tissue`` where the prototype makes one of its own: called as the
    prototype calls its class, with the waves of ``tissue.waves``, one field for every
    component, summed by ``tissue.noise``."""

    def __init__(
        self,
        key: np.uint64,
        stream: int,
        wavelengths: tuple[float, float],
        waves: int = 24,
        components: int = 1,
    ) -> None:
        self.fields = [
            tissue.waves(np.uint64(key), stream, wavelengths, waves, component=component)
            for component in range(components)
        ]

    def __call__(self, x: np.ndarray, y: np.ndarray, component: int = 0) -> np.ndarray:
        """The noise of one component at the places (x, y)."""
        places = np.stack([np.asarray(x, dtype=float), np.asarray(y, dtype=float)], axis=-1)
        return tissue.noise(places, self.fields[component])


def test_the_prototype_grows_its_beds_with_the_hashes_of_the_package() -> None:
    """The functions of ``tissue`` in the place of the prototype's own hashes and of
    its noises."""
    pytest.importorskip("networkx")
    the_reference(
        *sources.MODULE_FILES.values(), "cache/eye6001.pkl", *sources.network_files(6001)
    )
    where_the_reference_was_made()
    replaced: dict[str, Callable[..., Any]] = {
        "hashing.seed_key": tissue.seed_key,
        "hashing.mix": tissue.rehash,
        "hashing.hash_u64": tissue.hash_u64,
        "hashing.hash01": tissue.hash01,
        "hashing.hash_normal": tissue.hash_normal,
        "hashing.normal": tissue.normal_of,
        "hashing.cell_names": tissue.cell_names,
        "hashing.Noise": NoiseOfThePackage,
    }

    nodes, segments = sources.substituted(6001, **replaced)

    report = compare.compare_prototype(nodes, segments, sources.network_prefix(6001))
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)


# The rules of a tip that the prototype has and the package does not carry: with the
# values with which the pattern was built and measured they open nothing.
RULES_NOT_CARRIED = (
    "link",
    "seek_cap_deg",
    "rim_arrive_sin",
    "rim_ends",
    "rim_far",
    "stop_turn_share",
    "stop_turn_deg",
    "branch_room",
    "start_spread",
    "second_turn_deg",
)
PrototypeBox = tuple[float, float, float, float]


def turned(box: PrototypeBox) -> tissue.Box:
    """A box of the prototype, (x0, y0, x1, y1), as the package has a box: (x0, x1, y0,
    y1)."""
    x0, y0, x1, y1 = box
    return x0, x1, y0, y1


def seeds_of_the_package(
    key: np.uint64,
    stream: int,
    box: PrototypeBox,
    pitch: float,
    per_area: beds.Field,
    hard: float,
    jitter: float = 0.45,
) -> dict[str, np.ndarray]:
    """``beds.seeds``, called as the prototype calls its ``matern_seeds``."""
    return beds.seeds(key, stream, turned(box), pitch, per_area, hard, jitter)


def lattice_places_of_the_package(
    key: np.uint64, stream: int, box: PrototypeBox, pitch: float, jitter: float = 0.45
) -> dict[str, np.ndarray]:
    """``beds.lattice_places``, called as the prototype calls its ``lattice_sites``."""
    return beds.lattice_places(key, stream, turned(box), pitch, jitter)


def growth_of_the_package(
    key: np.uint64,
    box: PrototypeBox,
    fixed: dict[str, np.ndarray],
    seeds: dict[str, np.ndarray],
    axis: beds.Axis,
    barrier: beds.Barrier,
    params: dict[str, Any],
    second: dict[str, np.ndarray] | None = None,
    side_room: beds.Field | None = None,
    can_dive: beds.Mask | None = None,
    rim: beds.Barrier | None = None,
    rise: beds.Mask | None = None,
    stop: beds.Mask | None = None,
) -> dict[str, Any]:
    """``beds.grow``, called as the prototype calls its ``grow``, and what it returns
    under the names of the prototype.

    An adapter holds no rule. What the package does not carry of the prototype's growth
    has to stand so that it never acts, and a call that asks for it fails here: a rule
    beside those of ``beds.GROW_NAMES`` that is none of ``RULES_NOT_CARRIED``, a vessel
    that is found and not fused with at once, a tip that turns back at a seam, that
    starts later, that stays in its plane or that runs along an inner edge, a fixed node
    that no tip may fuse with, a place of the second wave on an inner edge, and a side
    whose room no function of the place gives.
    """
    beside = set(params) - set(beds.GROW_NAMES)
    assert beside <= set(RULES_NOT_CARRIED), sorted(beside)
    assert params["link"] == params["reach"] and params["start_spread"] == 0
    assert len(params["stop_turn_deg"]) == 0 and (rim is None or params["rim_ends"])
    assert side_room is not None and params["branch_room"][1] <= params["room_most"]
    assert np.all(fixed["capture"]) and not np.any(seeds["start"])
    assert not np.any(seeds.get("stays", False))
    assert second is None or "rim" not in second
    rules = {name: params[name] for name in beds.GROW_NAMES if name in params}
    rules["dive"] = int(rules["dive"])
    far = None
    if second is not None:
        far = {name: second[name] for name in ("x", "y", "rank", "hx", "hy", "far")}
        far["name"] = second["key"]
    grown = beds.grow(
        key,
        turned(box),
        {
            "x": fixed["x"],
            "y": fixed["y"],
            "port": fixed["port"],
            "a": fixed["ea"],
            "b": fixed["eb"],
        },
        {
            "node": seeds["node"],
            "name": seeds["key"],
            "hx": seeds["hx"],
            "hy": seeds["hy"],
            "across": seeds["cross"],
            "free": seeds["free"],
            "arm": seeds["arm"],
        },
        axis,
        barrier,
        rules,
        side_room,
        second=far,
        can_dive=can_dive,
        rim=rim,
        rise=rise,
        stop=stop,
    )
    return {
        "x": grown["x"],
        "y": grown["y"],
        "own": grown["node_tip"],
        "order": grown["node_step"],
        "made": grown["node_round"],
        "ea": grown["a"],
        "eb": grown["b"],
        "es": grown["piece_tip"],
        "earm": grown["piece_arm"],
        "key": grown["tip_name"],
        "parent": grown["tip_parent"],
        "born": grown["tip_born"],
        "rank": grown["tip_rank"],
        "ended": grown["tip_end"],
        "dive_node": grown["dive_node"],
        "dive_hx": grown["dive_hx"],
        "dive_hy": grown["dive_hy"],
        "rise_node": grown["rise_node"],
        "second_made": grown["far_places"],
        "sprouts": len(grown["tip_name"]),
        "n_fixed": len(fixed["x"]),
        "origin": seeds.get("origin"),
    }


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_prototype_grows_its_beds_with_the_grower_of_the_package(seed: int) -> None:
    """The functions of ``beds`` in the place of the prototype's own for the seeds, the
    places of the second wave, growth, crossings, junctions, strands and regression: the
    prototype still saves the reference network of the eye. The meshes of the plane are
    then those of ``beds`` as well, which its regression reads. And the rules of a tip
    that the prototype hands its growth are the pinned parameters of the package, bed
    by bed."""
    pytest.importorskip("networkx")
    the_reference(
        *sources.MODULE_FILES.values(), f"cache/eye{seed}.pkl", *sources.network_files(seed)
    )
    where_the_reference_was_made()
    handed: list[tuple[int, dict[str, Any]]] = []

    def growth(key: np.uint64, *given: Any, **named: Any) -> dict[str, Any]:
        """The growth of the package, keeping the rules that it was handed."""
        handed.append((int(key), dict(given[5])))
        return growth_of_the_package(key, *given, **named)

    replaced: dict[str, Callable[..., Any]] = {
        "sprout.matern_seeds": seeds_of_the_package,
        "sprout.lattice_sites": lattice_places_of_the_package,
        "sprout.grow": growth,
        "sprout.resolve_crossings": beds.resolve_crossings,
        "sprout.split_junctions": beds.split_junctions,
        "sprout.chains": beds.chains,
        "sprout.regress": beds.regress,
    }

    nodes, segments = sources.substituted(seed, **replaced)

    report = compare.compare_prototype(nodes, segments, sources.network_prefix(seed))
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)

    pinned = bed_params.parameters(sources.pinned_parameters())
    eye = tissue.seed_key(seed)
    bed_of = {int(tissue.hash_u64(eye, tissue.STREAMS["bed"], bed)): bed for bed in (1, 2, 3)}
    assert [bed_of[key] for key, _ in handed] == [1, 2, 3]
    for key, theirs in handed:
        ours = beds.rules(pinned, bed_of[key])
        # of what a bed becomes after growth the prototype keeps two rules elsewhere,
        # and it has no greatest gap of a seed candidate: the pinned parameters have 0
        # for it, a gap that is not held
        assert set(ours) - set(theirs) <= {"greatest_gap", "lumen_sd", "ring_warp"}
        assert ours["greatest_gap"] == 0.0 and "greatest_gap" not in theirs
        for name in set(ours) & set(theirs):
            if name == "life" and not ours["dive"]:
                # no tip of this bed leaves its plane, and nothing reads how long it lives
                assert not theirs["dive"]
                continue
            listed = isinstance(ours[name], tuple)
            there = tuple(theirs[name]) if listed else theirs[name]
            assert there == ours[name], (bed_of[key], name)


def test_the_prototype_regresses_with_the_strands_and_the_meshes_of_the_package() -> None:
    """``beds.chains`` and ``beds.faces`` under the prototype's own regression, which is
    the one caller of its meshes: a run with the regression of ``beds`` in its place
    never calls them through the prototype."""
    pytest.importorskip("networkx")
    the_reference(
        *sources.MODULE_FILES.values(), "cache/eye6001.pkl", *sources.network_files(6001)
    )
    where_the_reference_was_made()

    nodes, segments = sources.substituted(
        6001, **{"sprout.chains": beds.chains, "sprout.faces": beds.faces}
    )

    report = compare.compare_prototype(nodes, segments, sources.network_prefix(6001))
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)


def test_the_measurements_read_a_reference_network() -> None:
    """A network of the prototype, as tables of the format, is a network to the
    measuring functions: they find its drawn vessels and its capillaries by the roles,
    and what its maker reports of the removal of dead branches where they look for it."""
    the_reference(*sources.network_files(6001), "cache/eye6001.pkl")
    prefix = sources.network_prefix(6001)
    saved = convert.delivered(prefix)[1]

    measured = capillary_anatomy.network(
        *convert.as_format(prefix, *sources.cached_eye(6001))
    )

    assert (measured.node_count, measured.piece_count) == THE_NETWORKS[6001][:2]
    role = saved["role"].to_numpy()
    named = {name: number for number, name in enumerate(convert.PROTOTYPE_ROLES)}
    drawn = THE_NETWORKS[6001][2]
    assert measured.drawn.sum() == (role == named["drawn vessel"]).sum() == drawn
    capillaries = ("capillary", "terminal ring", "capillary between beds")
    capillaries += ("radial peripapillary capillary", "border arcade")
    assert (
        measured.capillary.sum() == np.isin(role, [named[name] for name in capillaries]).sum()
    )
    assert measured.made.sum() == len(saved) - drawn
    assert not (measured.role == capillary_anatomy.STEM).any()
    assert (measured.role == capillary_anatomy.RING).sum() == (
        role == named["terminal ring"]
    ).sum()
    reported = json.loads(Path(f"{prefix}.json").read_text(encoding="utf-8"))
    share = reported["growth"]["wiring"]["share_of_the_length_not_drawn_in_what_is_saved"]
    assert capillary_anatomy.removed_share(measured) == share and 0.0 < share < 0.01
    # the lengths of the beds in a window of the field, by the labels and the roles
    lengths = capillary_anatomy.bed_lengths(measured, (0.0, 0.8), 1.0)
    assert (lengths["stems"] == 0.0).all() and lengths["kept_segments"][1] > 1.0
    assert (lengths["capillaries"] <= lengths["vessels"]).all()
    assert (lengths.loc[[1, 2, 3], "capillaries"] > 15.0).all()


def test_a_stage_record_holds_the_whole_built_box() -> None:
    name = record_stages.record_name(6001)
    the_reference(name, *sources.network_files(6001))
    record = sources.verified(name)
    half = sources.SIDE / 2 + sources.MARGIN

    listed = compare.stages(record)
    assert [entry["name"] for entry in listed] == [
        entry["name"] for entry in record_stages.STAGES
    ]
    # the beds are grown on field, margin and halo, and a little beyond
    for bed in (1, 2, 3):
        seeds = compare.stage_table(record, f"bed{bed}.seeds")
        assert seeds["x"].min() < -(half + 1.0) and seeds["x"].max() > half + 1.0
        rounds = compare.stage_table(record, f"bed{bed}.rounds")
        assert set(np.unique(rounds["round"])) == set(range(24))
        assert np.abs(rounds["x"]).max() > half + 1.0
        pieces = compare.stage_table(record, f"bed{bed}.pieces")
        assert set(np.unique(pieces["role"])) <= {2, 3, 6, 7, 8, 9}
        assert len(compare.stage_table(record, f"bed{bed}.split")["xa"]) == len(pieces["xa"])
    # what is saved of the drawn pieces is the drawn part of the saved network
    drawn = compare.stage_table(record, "drawn.pieces")
    inside = (np.abs(0.5 * (drawn["xa"] + drawn["xb"])) <= half) & (
        np.abs(0.5 * (drawn["ya"] + drawn["yb"])) <= half
    )
    assert int(inside.sum()) == THE_NETWORKS[6001][2]
    assert len(compare.stage_table(record, "drawn.crossings")["x"]) == 269
    assert len(compare.stage_table(record, "pathways")["x"]) == 448


# ----------------------------------------------------------------------------
# what is fed in, against the prototype itself
# ----------------------------------------------------------------------------
PROTOTYPE = tuple(sources.MODULE_FILES.values())


def built_box() -> tissue.Box:
    """The box on which the reference field is built: the field with its margin and
    the halo that is built beyond them."""
    half = sources.SIDE / 2 + sources.MARGIN + sources.pinned_parameters()["halo"]
    return -half, half, -half, half


def as_it_was_recorded(ours: Any, theirs: Any) -> bool:
    """Whether numbers are those of a file of the reference: to the last bit where the
    reference was made, and within what a stage record allows where numpy computes a
    cosine or an exponential with other instructions."""
    ours, theirs = np.asarray(ours), np.asarray(theirs)
    if sources.in_reference_environment():
        return np.array_equal(ours, theirs)
    return ours.shape == theirs.shape and bool(
        (np.abs(ours - theirs) <= compare.STAGE_TOLERANCE).all()
    )


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
@whatever_numpy_reports
def test_the_layers_of_the_reference_are_the_layers_of_the_prototype(seed: int) -> None:
    """With the prototype's traits and noises fed in, the layer model of the package is
    the prototype's: every thickness, the boundaries of the inner retina and Bruch's
    membrane, the lines about the fovea, the three edges that the beds read, the two
    noises and the depth of a drawn vessel, to the last bit; the last everywhere but in
    the 0.3 mm outside the rim of the disc, over which the package lets a thin vessel
    sink where the prototype has a step.

    The prototype's own functions are called here as they were written, under numpy's
    own settings, whatever a simulation has set."""
    the_reference(*PROTOTYPE, f"cache/eye{seed}.pkl", sources.network_files(seed)[2])
    state, table = sources.cached_eye(seed)

    model = sources.reference_layers(seed, state)

    with sources.prototype(only=["field"]) as modules:
        theirs, noise, field = modules["layers"], modules["tissue"].Noise, modules["field"]
        in_force, smoothstep = modules["beds"].PARAMS, modules["beds"]._smoothstep
        eye = theirs.eye_traits(seed, state["anat"])
    assert model.prototype_traits == eye and list(model.traits) == list(layers.TRAITS)
    assert (
        model.traits["t_crit"] == eye["t_crit"] and model.traits["lumen"] == eye["lumen_um"]
    )
    assert model.traits != layers.Layers.of_state(state).traits

    places = np.random.default_rng(seed)
    for reach, count in ((3.2, 20000), (9.0, 5000)):
        x, y = places.uniform(-reach, reach, (2, count))
        its = theirs.layers(x, y, eye)
        thickness, depth = model.thickness(x, y), model.boundaries(x, y)
        for name in layers.LAYER_NAMES:
            assert np.array_equal(thickness[name], its[name]), name
        for name in layers.BOUNDARIES[:5]:
            assert np.array_equal(depth[name], its[name]), name
        assert np.array_equal(depth["z_bm"], its["z_rpe"])
        assert np.array_equal(model.inner(x, y), theirs.inner_thickness(x, y, eye))
        # the noises: seeded with the eye and the numbers 41122 and 41121
        assert np.array_equal(model.ring_noise(x, y), noise(seed, 41122, (0.10, 0.40))(x, y))
        of_depth = noise(seed, 41121, (0.06, 0.25), components=3)
        for bed in (1, 2, 3):
            assert np.array_equal(model.depth_noise(bed, x, y), of_depth(x, y, bed - 1))

    # the lines about the fovea, and the edges with their wobble
    theta = np.linspace(0.0, 2.0 * np.pi, 721)[:-1]
    begins = {1: 0.0, 2: in_force["icp_from_um"], 3: in_force["dcp_from_um"]}
    assert (begins[2], begins[3]) == (
        model.params["rise_icp"][2],
        model.params["rise_dcp"][2],
    )
    for extra_um in begins.values():
        its_line = theirs.zone_radius(theta, eye, eye["t_crit"] + extra_um, extra_um <= 0.0)
        assert np.array_equal(model.zone_radius(theta, extra_um), its_line)
    pinned = sources.pinned_parameters()
    assert in_force["ring_spacing"] == pinned["ring_spacing"]
    assert in_force["ring_wobble"] == model.params["ring_wobble"][0]
    for bed, spacing in ((1, pinned["ring_spacing"]), (2, 0.040), (3, 0.042)):
        its_edge = field.outline(eye, seed, begins[bed], spacing, in_force["ring_wobble"])
        assert np.array_equal(model.inner_edge(begins[bed], spacing), its_edge), bed
    # the declared outline is that of the description of the saved network
    declared = model.inner_edge(0.0, pinned["ring_spacing"])
    saved = json.loads(sources.read(sources.network_files(seed)[2]))
    assert len(declared) == THE_NETWORKS[seed][3]
    assert as_it_was_recorded(declared, np.array(saved["avascular_zone_outline_mm"]))

    # the depth of a drawn vessel: the prototype's rule, written out, at every row
    rows = table[np.isfinite(table["radius"]) & (table["radius"] > 0.0)]
    x, y, radius, vessel = (rows[name].to_numpy() for name in ("x", "y", "radius", "vtype"))
    its = theirs.layers(x, y, eye)
    from_rim = np.hypot(x - eye["disc"][0], y - eye["disc"][1]) - eye["disc_radius"]
    cover = 1e-3 * in_force["vessel_cover_um"]
    above, below = in_force["artery_above_um"], in_force["vein_below_um"]
    at_boundary = its["z_nfl_gcl"] + 1e-3 * np.where(vessel == ARTERY, -above, below)
    riding = radius + cover + 0.3 * np.clip(its["nfl"] - 2 * radius - cover, 0.0, None)
    large = np.where(from_rim < 0.0, 1.0, smoothstep((2e3 * radius - 20.0) / 40.0))
    its_depth = np.maximum(radius + cover, (1 - large) * at_boundary + large * riding)
    differs = model.vessel_depth(x, y, radius, vessel) != its_depth
    sinks_over = model.params["large_from_disc"]
    assert differs.any() and (from_rim[differs] > 0.0).all()
    assert (from_rim[differs] < sinks_over).all()
    # none of these rows is drawn in the reference field: not within what is built
    # and the quarter mm beyond it from which a drawn piece is taken
    reaches = built_box()[1] + 0.25
    assert not differs[np.maximum(np.abs(x), np.abs(y)) <= reaches].any()
    # with a step at the rim of the disc in the place of the 0.3 mm, the rule is the
    # prototype's at every row
    stepped = sources.ReferenceLayers(
        seed, state["anat"], state["params"], {**model.params, "large_from_disc": 0.0}
    )
    assert np.array_equal(stepped.vessel_depth(x, y, radius, vessel), its_depth)


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
@whatever_numpy_reports
def test_the_plan_of_the_reference_is_the_plan_of_the_prototype(seed: int) -> None:
    """With the prototype's numbers fed in, the plan of the package is the plan that
    the prototype makes of the eye, to the last bit: the rows, their children and
    flows, the terminals with their twigs, the kinds, the flows and the beginnings of
    the collecting venules. The three draws of the tissue are the prototype's, and the
    pathways and the crossings of the built box are those of the stage record."""
    record_name = record_stages.record_name(seed)
    the_reference(*PROTOTYPE, f"cache/eye{seed}.pkl", record_name)
    state, table = sources.cached_eye(seed)
    before = table.copy(deep=True)

    plan = sources.ReferencePlan.of_eye(state, table)

    with sources.prototype(only=["plan", "beds", "tissue"]) as modules:
        its = modules["plan"].eye_plan(seed)
        sine, noise = modules["beds"]._hash01, modules["tissue"].Noise
    drawn, pathways = plan.table, plan.pathways
    assert table.equals(before) and len(drawn) == len(table)
    assert plan.drawn_record["rule"] == "every row" and plan.params["stems"] == 0
    for name in ("x", "y", "parent", "radius", "vtype", "site", "children"):
        assert np.array_equal(drawn[name], its[name]), name
    assert np.array_equal(drawn["flow"], its["carried"])
    assert np.array_equal(pathways["terminal"], its["terminals"])
    assert pathways["kind"].tolist() == its["pattern"].tolist()
    assert np.array_equal(pathways["flow"], its["unit_flow"])
    assert np.array_equal(pathways[["begin_x", "begin_y"]].to_numpy(), its["vortex"])
    on_twig = np.full(len(drawn), -1)
    for terminal, rows in its["twigs"].items():
        assert plan.twig(terminal).tolist() == rows, terminal
        on_twig[rows] = terminal
    assert np.array_equal(drawn["twig"], on_twig)
    widened = np.array([len(kind) for kind in pathways["kind"]])[pathways["widened"]]
    assert 400 < pathways["widened"].sum() < 900 and (widened >= 2).all()

    # the three draws of the tissue: the prototype's sine of the place with the salts 3
    # and 31 to 34, and its noise seeded with the eye and the number 41120
    places = np.random.default_rng(seed)
    x, y = places.uniform(-3.0, 3.0, (2, 2000))
    course = plan.course_draws(x, y)
    for column, salt in enumerate((31.0, 32.0, 33.0, 34.0)):
        assert np.array_equal(course[:, column], sine(x, y, salt))
    waviness = noise(seed, 41120, (0.045, 0.14), components=2)
    in_x, in_y = plan.warp(x, y)
    assert np.array_equal(in_x, waviness(x, y, 0)) and np.array_equal(in_y, waviness(x, y, 1))
    temporal, nasal = plan.params["artery_on_top"]
    share = np.where(x > state["anat"]["disc"][0], nasal, temporal)
    assert np.array_equal(plan.artery_on_top(x, y), sine(x, y, 3.0) < share)

    # the record of the prototype's build: which vessel lies on top at every crossing
    # of the built box, and the pathways whose terminals lie in it
    record = sources.verified(record_name)
    crossings = compare.stage_table(record, "drawn.crossings")
    on_top = plan.artery_on_top(crossings["x"], crossings["y"])
    assert len(on_top) > 200 and np.array_equal(on_top, crossings["artery_on_top"])
    recorded = compare.stage_table(record, "pathways")
    order = np.argsort(recorded["row"])
    x0, x1, y0, y1 = built_box()
    inside = pathways["x"].between(x0, x1) & pathways["y"].between(y0, y1)
    here = pathways[inside]
    assert here["terminal"].tolist() == recorded["row"][order].tolist() and len(here) > 300
    assert here["vessel"].tolist() == recorded["vessel"][order].tolist()
    for ours, theirs in (("flow", "flow"), ("begin_x", "begin_x"), ("begin_y", "begin_y")):
        assert as_it_was_recorded(here[ours], recorded[theirs][order]), ours
    # on the nerve head a field gives a pathway another kind than the plan has
    off_the_disc = ~recorded["on_disc"][order]
    assert (
        here["kind"][off_the_disc].tolist() == recorded["kind"][order][off_the_disc].tolist()
    )


def plan_as_the_prototype_reads_it(seed: int) -> dict[str, Any]:
    """The plan of the package for an eye of the reference, with the numbers of the
    reference fed in, as the dictionary that the prototype reads of its own plan.

    An adapter holds no rule. The prototype's plan also carries a weight for every
    collecting venule, which it reads and uses nowhere: zeros stand for it. What else
    the prototype's plan holds (the flows in the units of the engine, the levels of
    the rows) nothing of a build reads, and it is not given.
    """
    state, table = sources.cached_eye(seed)
    plan = sources.ReferencePlan.of_eye(state, table)
    drawn, pathways = plan.table, plan.pathways
    terminals = pathways["terminal"].to_numpy()
    return {
        "seed": seed,
        "state": state,
        "table": table,
        "traits": plan.layers.prototype_traits,
        "x": drawn["x"].to_numpy(),
        "y": drawn["y"].to_numpy(),
        "parent": drawn["parent"].to_numpy(),
        "radius": drawn["radius"].to_numpy(),
        "vtype": drawn["vtype"].to_numpy().astype(np.int8),
        "site": drawn["site"].to_numpy(),
        "children": drawn["children"].to_numpy().astype(np.int32),
        "carried": drawn["flow"].to_numpy(),
        "terminals": terminals,
        "pattern": pathways["kind"].to_numpy(),
        "unit_flow": pathways["flow"].to_numpy(),
        "twigs": {int(terminal): plan.twig(int(terminal)).tolist() for terminal in terminals},
        "vortex": pathways[["begin_x", "begin_y"]].to_numpy(),
        "vortex_weight": np.zeros(len(terminals)),
    }


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_prototype_builds_its_field_on_the_plan_of_the_package(seed: int) -> None:
    """``wiring.EyePlan``, with the draws of the reference, in the place of the
    prototype's own plan of an eye: the prototype still saves the reference network."""
    pytest.importorskip("networkx")
    the_reference(*PROTOTYPE, f"cache/eye{seed}.pkl", *sources.network_files(seed))
    where_the_reference_was_made()

    nodes, segments = sources.substituted(
        seed, **{"field.eye_plan": plan_as_the_prototype_reads_it}
    )

    report = compare.compare_prototype(nodes, segments, sources.network_prefix(seed))
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)


class NerveFibreBedThroughTheInterface:
    """A generator of the bed of the nerve fibre layer where the prototype calls its
    own rule for that bed: called as the prototype calls it, it says what stands in the
    prototype's graph as a request, asks the generator for the bed, and lays the bed
    into the graph as the prototype lays its own, capillary after capillary: its
    pieces, the tie of its end away from the disc, the tie of the other. A bed whose
    joins are not these two for every capillary, in this order, is not laid. It keeps
    the requests and the beds.

    An adapter holds no rule. A pathway is named by its number among the pathways of
    the field, as the prototype numbers it; the request says nothing of the depth and
    the type of the drawn vessels or of the pieces of the superficial bed, which the
    prototype does not hand to its rule either.
    """

    def __init__(
        self, generator: Callable[[Any], Any], layers_of_the_eye: layers.Layers
    ) -> None:
        self.generator, self.layers = generator, layers_of_the_eye
        self.requests: list[Any] = []
        self.beds: list[Any] = []

    def __call__(
        self,
        net: Any,
        seed: int,
        eye: dict[str, Any],
        p: dict[str, Any],
        box: PrototypeBox,
        units: list[dict[str, Any]],
        plan: dict[str, Any],
        gid: np.ndarray,
        tx: np.ndarray,
        ty: np.ndarray,
        t_radius: np.ndarray,
        t_diam_um: np.ndarray,
        bed_nodes: dict[str, dict[str, np.ndarray]],
        trees: dict[str, Any],
        lumen: float,
        svp_drain_nodes: np.ndarray,
    ) -> int:
        """Lay the bed of the generator into the graph ``net``; the number of its
        capillaries."""
        state, table = sources.cached_eye(seed)
        pinned = bed_params.parameters(sources.pinned_parameters())
        assert eye == self.layers.prototype_traits
        assert p["rpc_from_um"] == self.layers.params["rpc_from"]
        for theirs, ours in (("lumen_sd", "vessel_lumen_sd"), ("rpc_length_range",) * 2):
            assert p[theirs] == pinned[ours], theirs
        for name in ("rpc_spacing_um", "rpc_full_um", "rpc_more", "rpc_depth", "a1", "v1"):
            assert p[name] == pinned[name], name
        assert (p["rpc_length"][0], p["rpc_join"], p["rpc_reach"]) == (
            pinned["rpc_length"],
            pinned["rpc_join"],
            pinned["rpc_reach"],
        )
        # of every arterial pathway the first six rows of its twig that are in the box
        feeds = [
            (row, u["index"]) for u in units if u["vtype"] == ARTERY for row in u["twig"][:6]
        ]
        row, pathway = (np.array(column, dtype=np.int64) for column in zip(*feeds))
        mesh = bed_nodes["svp"]
        places = {"x": mesh["xy"][:, 0], "y": mesh["xy"][:, 1]}
        nothing = np.zeros(0, dtype=np.int64)
        request = nerve_fibre.NerveFibreRequest(
            key=tissue.seed_key(seed),
            layers=self.layers,
            plan=sources.ReferencePlan.of_eye(state, table, layers=self.layers),
            box=turned(box),
            drawn=types.SimpleNamespace(
                x=tx,
                y=ty,
                depth=np.zeros(len(tx)),
                radius=t_radius,
                vtype=np.full(len(tx), ARTERY),
                row=np.full(len(tx), -1),
            ),
            nodes=pd.DataFrame(
                {"node": mesh["id"], **places, "depth": 0.0, "lean": mesh["lean"]}
            ),
            pieces=pd.DataFrame(
                {"a": nothing, "b": nothing, "name": nothing.astype(np.uint64)}
            ),
            feeding=pd.DataFrame(
                {
                    "node": gid[row],
                    "x": plan["x"][row],
                    "y": plan["y"][row],
                    "pathway": pathway,
                }
            ),
            draining=pd.DataFrame(
                {
                    "node": gid[svp_drain_nodes],
                    "x": plan["x"][svp_drain_nodes],
                    "y": plan["y"][svp_drain_nodes],
                }
            ),
            lumen=lumen,
            params=sources.pinned_parameters(),
        )
        bed = self.generator(request)
        self.requests.append(request)
        self.beds.append(bed)

        nerve_fibre_bed, capillary_kind = 0, 3
        its_role = {int(ours): theirs for theirs, ours in enumerate(convert.ROLE_OF)}
        node = net.add_nodes(bed.x, bed.y, bed.depth, 0.35)
        joins = bed.joins.to_dict("list")
        starts = np.r_[np.flatnonzero(bed.before < 0), len(bed.a)]
        # the prototype lays a capillary with the ties of its two ends: a bed that has
        # other joins, or has them in another order, is not laid as something else
        assert len(bed.joins) == 2 * (len(starts) - 1), "two joins for every capillary"
        for capillary, (first, beyond) in enumerate(zip(starts[:-1], starts[1:])):
            own = slice(first, beyond)
            before = np.where(bed.before[own] >= 0, node[np.maximum(bed.before[own], 0)], -1)
            after = np.where(bed.after[own] >= 0, node[np.maximum(bed.after[own], 0)], -1)
            net.add_links(
                node[bed.a[own]],
                node[bed.b[own]],
                bed.radius[own],
                capillary_kind,
                nerve_fibre_bed,
                its_role[10],
                -1,
                before,
                after,
            )
            its_ends = bed.a[first], bed.b[beyond - 1]
            for tie, end in ((2 * capillary, its_ends[0]), (2 * capillary + 1, its_ends[1])):
                assert joins["own"][tie] == end, "the join of the first end, then the other"
                ends = node[joins["own"][tie]], joins["node"][tie]
                (kind,) = interchange.ROLE_KINDS[joins["role"][tie]]
                net.add_links(
                    *(ends if joins["first"][tie] == "own" else ends[::-1]),
                    joins["radius"][tie],
                    kind,
                    nerve_fibre_bed,
                    its_role[joins["role"][tie]],
                    joins["pathway"][tie],
                )
        return int(len(starts) - 1)


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_prototype_lays_its_nerve_fibre_bed_through_the_interface(seed: int) -> None:
    """The prototype's bed of the nerve fibre layer as a generator of the package's
    interface (``reference_nerve_fibre_bed``), in the place of the prototype's own call
    of its rule: what stands in the field goes into a request, the bed comes back and
    is laid into the prototype's graph, and the prototype still saves the reference
    network. The nodes of the bed are those of the stage record, in the whole built
    box, and every piece and every join has a name of its own."""
    pytest.importorskip("networkx")
    record_name = record_stages.record_name(seed)
    the_reference(
        *PROTOTYPE, f"cache/eye{seed}.pkl", *sources.network_files(seed), record_name
    )
    where_the_reference_was_made()
    state, table = sources.cached_eye(seed)
    through = NerveFibreBedThroughTheInterface(
        sources.reference_nerve_fibre_bed, sources.reference_layers(seed, state)
    )

    nodes, segments = sources.substituted(seed, **{"field._radial_capillaries": through})

    report = compare.compare_prototype(nodes, segments, sources.network_prefix(seed))
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)

    (bed,), (request,) = through.beds, through.requests
    assert isinstance(bed, nerve_fibre.NerveFibreBed)
    record = sources.verified(record_name)
    made = {"x": bed.x, "y": bed.y, "depth": bed.depth}
    assert compare.stage_difference(record, "nerve_fibre.nodes", **made) is None
    joins = bed.joins
    counted = bed.record
    assert counted["capillaries"] == (bed.before < 0).sum() == len(joins) // 2 > 500
    assert (counted["nodes"], counted["pieces"]) == (len(bed.x), len(bed.a))
    assert len(bed.x) == len(bed.a) + counted["capillaries"]
    by_role = joins["role"].value_counts().to_dict()
    assert by_role.get(10, 0) == counted["joined_ends"] > 1000
    assert (by_role.get(2, 0), by_role.get(3, 0)) == (
        counted["fed_ends"],
        counted["drained_ends"],
    )
    # an arteriole runs from the drawn node and belongs to its pathway; every other
    # join runs from the end of its capillary and belongs to none
    fed = joins["role"] == 2
    assert (joins["first"][fed] == "node").all() and (joins["first"][~fed] == "own").all()
    assert (joins["pathway"][fed] >= 0).all() and (joins["pathway"][~fed] == -1).all()
    assert set(joins["node"][fed]) <= set(request.feeding["node"])
    assert set(joins["node"][joins["role"] == 3]) <= set(request.draining["node"])
    assert set(joins["node"][joins["role"] == 10]) <= set(request.nodes["node"])
    names = np.r_[bed.name, joins["name"].to_numpy()]
    assert names.dtype == np.uint64 and len(np.unique(names)) == len(names)
    assert bed.reach == pytest.approx(0.6875)
    # a capillary has its two joins after each other, that of its end away from the
    # disc first; its pieces and its joins are named by the 1 um cells of its two ends
    # and by the number of the piece, from 10, or of the end, 4 and 5
    first = np.flatnonzero(bed.before < 0)
    last = np.r_[first[1:], len(bed.a)] - 1
    ends = bed.a[first], bed.b[last]
    of_piece = np.cumsum(bed.before < 0) - 1
    of_join, end = np.repeat(np.arange(len(first)), 2), np.tile([0, 1], len(first))
    assert np.array_equal(
        joins["own"], np.where(end == 0, ends[0][of_join], ends[1][of_join])
    )
    cells = [*tissue.cell_names(bed.x[ends[0]], bed.y[ends[0]])]
    cells += [*tissue.cell_names(bed.x[ends[1]], bed.y[ends[1]])]
    stream = tissue.STREAMS["nfl_capillary"]
    number = np.arange(len(bed.a)) - first[of_piece]
    of_pieces = tissue.hash_u64(
        request.key, stream, *(c[of_piece] for c in cells), 10 + number
    )
    of_joins = tissue.hash_u64(request.key, stream, *(c[of_join] for c in cells), 4 + end)
    assert np.array_equal(bed.name, of_pieces) and np.array_equal(joins["name"], of_joins)

    # the same request gives the same bed, and what is no request of the reference is
    # refused
    again = sources.reference_nerve_fibre_bed(request)
    for name in ("x", "y", "depth", "a", "b", "radius", "name", "before", "after"):
        assert np.array_equal(getattr(again, name), getattr(bed, name)), name
    assert again.joins.equals(joins)
    own_layers = layers.Layers.of_state(state)
    of_the_package = dataclasses.replace(
        request,
        layers=own_layers,
        plan=wiring.eye_plan(state, table, sources.pinned_parameters(), own_layers),
    )
    with pytest.raises(ValueError, match="in the layers of the reference"):
        sources.reference_nerve_fibre_bed(of_the_package)
    narrower = {**sources.pinned_parameters(), "lumen_clip": (0.7, 1.3)}
    with pytest.raises(ValueError, match="within the factors \\(0.62, 1.45\\)"):
        sources.reference_nerve_fibre_bed(dataclasses.replace(request, params=narrower))
    with pytest.raises(TypeError, match="as a NerveFibreRequest"):
        sources.reference_nerve_fibre_bed({"box": request.box})
    # a box without tissue of the nerve fibre layer has no bed
    x0, x1, y0, y1 = request.box
    nowhere = dataclasses.replace(request, box=(x0 + 60.0, x1 + 60.0, y0, y1))
    none = sources.reference_nerve_fibre_bed(nowhere)
    assert len(none.x) == len(none.a) == len(none.joins) == 0
    assert none.record["capillaries"] == 0 and none.reach == bed.reach


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_prototype_lays_the_nerve_fibre_bed_of_the_package(seed: int) -> None:
    """``nerve_fibre.radial_capillaries``, with the draws of the reference
    (``reference_radial_capillaries``), in the place of the prototype's own rule for
    the bed of the nerve fibre layer: the prototype still saves the reference network.
    The bed is the one that the prototype's own rule lays in the same request, node
    for node, piece for piece and join for join, but for the names, which each of the
    two makes in its own way; and its nodes are those of the stage record."""
    pytest.importorskip("networkx")
    record_name = record_stages.record_name(seed)
    the_reference(
        *PROTOTYPE, f"cache/eye{seed}.pkl", *sources.network_files(seed), record_name
    )
    where_the_reference_was_made()
    state, _ = sources.cached_eye(seed)
    through = NerveFibreBedThroughTheInterface(
        sources.reference_radial_capillaries, sources.reference_layers(seed, state)
    )

    nodes, segments = sources.substituted(seed, **{"field._radial_capillaries": through})

    report = compare.compare_prototype(nodes, segments, sources.network_prefix(seed))
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)

    (bed,), (request,) = through.beds, through.requests
    assert bed.record["rule"] == "radial capillaries" and bed.record["capillaries"] > 500
    record = sources.verified(record_name)
    made = {"x": bed.x, "y": bed.y, "depth": bed.depth}
    assert compare.stage_difference(record, "nerve_fibre.nodes", **made) is None
    its = sources.reference_nerve_fibre_bed(request)
    for name in ("x", "y", "depth", "a", "b", "radius", "before", "after"):
        assert np.array_equal(getattr(bed, name), getattr(its, name)), name
    unnamed = [name for name in bed.joins.columns if name != "name"]
    assert len(unnamed) == 8 and bed.joins[unnamed].equals(its.joins[unnamed])
    assert bed.reach == its.reach
    for counted in ("capillaries", "nodes", "pieces", "joined_ends", "fed_ends"):
        assert bed.record[counted] == its.record[counted], counted
    assert bed.record["drained_ends"] == its.record["drained_ends"]
    names = np.r_[bed.name, bed.joins["name"].to_numpy()]
    assert names.dtype == np.uint64 and len(np.unique(names)) == len(names)
    assert not np.array_equal(bed.name, its.name)
    # with its own draws the rule lays another bed in the same request
    own = nerve_fibre.radial_capillaries(request)
    assert own.record["capillaries"] > 500 and len(own.x) != len(bed.x)


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_drawn_vessels_of_the_package_are_those_of_the_record(seed: int) -> None:
    """What ``fields.drawn`` makes of the plan of the reference in the built box of
    the reference field is what the prototype made there, by the record of its build:
    the nodes of the drawn vessels with their depth, the pieces, the crossings with
    the vessel on top, and the sleeve of every node."""
    record_name = record_stages.record_name(seed)
    the_reference(*PROTOTYPE, f"cache/eye{seed}.pkl", record_name)
    state, table = sources.cached_eye(seed)
    plan = sources.ReferencePlan.of_eye(state, table)
    params = sources.pinned_parameters()

    drawn = fields.drawn(plan, built_box(), params)
    bed_fields = fields.BedFields(plan, drawn, built_box(), params)

    record = sources.verified(record_name)
    of_segment = plan.table.iloc[drawn.segment]
    crossings = drawn.crossings
    made = {
        "drawn.nodes": {
            name: getattr(drawn, name)
            for name in ("x", "y", "depth", "radius", "vtype", "row")
        },
        "drawn.pieces": {
            "xa": drawn.x[drawn.a],
            "ya": drawn.y[drawn.a],
            "xb": drawn.x[drawn.b],
            "yb": drawn.y[drawn.b],
            "radius": of_segment["radius"].to_numpy(),
            "vtype": of_segment["vtype"].to_numpy(),
            "segment": drawn.segment,
        },
        "drawn.crossings": {name: crossings[name].to_numpy() for name in crossings.columns},
        "drawn.sleeves": {
            "x": drawn.x,
            "y": drawn.y,
            "sleeve": drawn.sleeve,
            "has_sleeve": drawn.has_sleeve,
            "in_sleeve": bed_fields.in_sleeve(drawn.x, drawn.y),
            "on_twig": drawn.on_twig,
        },
    }
    for stage, columns in made.items():
        differs = compare.stage_difference(record, stage, **columns)
        assert differs is None, differs
    assert len(drawn.x) > 20000 and drawn.has_sleeve.sum() > 1000 and len(crossings) > 200
    # a depth that is off by a hundredth of a micrometre is found
    lower = dict(made["drawn.nodes"], depth=drawn.depth + 1e-5 * (drawn.row == drawn.row[0]))
    said = compare.stage_difference(record, "drawn.nodes", **lower)
    assert said is not None and "1 rows differ from their partners" in said


# The lines of the prototype's build of a field at which it is given what the package
# makes of the eye in the box, each by its beginning, with where the lines that are
# added stand (before it, after it, or in its place). The functions that a build
# defines inside itself have no names by which they could be replaced, so its text is
# changed: after each of them is defined, its name is given to the function of the
# package, and the depths and the sleeves of the drawn vessels are taken as numbers.
FIELDS_OF_THE_PACKAGE: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        '    lumen = 1e-3 * eye["lumen_um"]',
        "after",
        ("    of_layers, of_drawn, of_fields = PACKAGE(seed, box)",),
    ),
    (
        "    net.z = [t_depth.copy()]",
        "before",
        (
            "    assert np.array_equal(tx, of_drawn.x) and np.array_equal(ty, of_drawn.y)",
            "    assert np.array_equal(a, of_drawn.a) and np.array_equal(b, of_drawn.b)",
            "    assert np.array_equal(artery_top, of_drawn.crossings['artery_on_top'])",
            "    t_depth = of_drawn.depth.copy()",
        ),
    ),
    (
        "    fovea_near = (abs(cx) - half < 1.3) and (abs(cy) - half < 1.3)",
        "instead",
        ("    fovea_near = of_fields.near_fovea",),
    ),
    (
        "    bed_nodes: dict[str, dict[str, np.ndarray]] = {}",
        "before",
        (
            "    depth_svp = lambda px, py: of_layers.bed_depth(1, px, py)",
            "    icp_node_depth = lambda *given: of_fields.intermediate_depth(*given)",
            "    depth_dcp = lambda px, py: of_fields.depth(3, px, py)",
        ),
    ),
    (
        '        return _piecewise(np.hypot(px, py), p["svp_fall"]) ** 2 * rise(px, py, "svp"',
        "instead",
        ("        return of_layers.fall(1, px, py) ** 2 * of_layers.filled(1, px, py)",),
    ),
    (
        '    svp_base = p["points"]["svp"] * density_eye',
        "before",
        ("    svp_length = lambda px, py: of_fields.length(1, px, py)",),
    ),
    (
        "    sleeve = np.flatnonzero(zone_all > t_radius",
        "before",
        ("    zone_all, twig_node = of_drawn.sleeve.copy(), of_drawn.on_twig.copy()",),
    ),
    (
        "    sleeve = np.flatnonzero(zone_all > t_radius",
        "after",
        ("    assert np.array_equal(sleeve, np.flatnonzero(of_drawn.has_sleeve))",),
    ),
    (
        "    in_sleeve = svp_stop(tx, ty)",
        "before",
        ("    svp_stop = lambda px, py: of_fields.in_sleeve(px, py)",),
    ),
    (
        "    all_tree = cKDTree(np.column_stack([tx, ty])) if tree_nodes else None",
        "before",
        ("    svp_barrier = lambda px, py: of_fields.barrier(1, px, py)",),
    ),
    (
        "    def av_axis(px, py, weight):",
        "before",
        (
            "    depth_svp_clear = lambda px, py: of_fields.depth(1, px, py)",
            "    svp_warp = lambda px, py: of_fields.warp_share(px, py)",
        ),
    ),
    (
        '    svp_axis = LatticeField(pad_box, p["axis_pitch"], svp_axis_raw)',
        "instead",
        ("    svp_axis = lambda px, py: of_fields.axis(1, px, py)",),
    ),
    (
        "        return exists(point, icp_edge, 0.02) and icp_density(point[0], point[1], p)",
        "instead",
        (
            "        return exists(point, icp_edge, 0.02) and "
            "of_layers.fall(2, point[0], point[1]) ** 2 > 0.04",
        ),
    ),
    (
        '    edge_noise = H.Noise(tissue, H.STREAMS["edge"]',
        "before",
        (
            "    of_edge = lambda edge: 2 if edge is icp_edge else 3",
            "    exists = lambda point, edge, extra: bool("
            "of_fields.exists(of_edge(edge), point[0], point[1], extra))",
        ),
    ),
    (
        "    icp_barrier, dcp_barrier = inner_barrier(icp_rim), inner_barrier(dcp_rim)",
        "after",
        (
            "    icp_rim = (lambda px, py: of_fields.rim(2, px, py)) if fovea_near else None",
            "    dcp_rim = (lambda px, py: of_fields.rim(3, px, py)) if fovea_near else None",
            "    icp_barrier = lambda px, py: of_fields.barrier(2, px, py)",
            "    dcp_barrier = lambda px, py: of_fields.barrier(3, px, py)",
            "    icp_length = lambda px, py: of_fields.length(2, px, py)",
            "    dcp_length = lambda px, py: of_fields.length(3, px, py)",
        ),
    ),
    (
        '    icp_axis = LatticeField(pad_box, p["axis_pitch"], icp_axis_raw)',
        "instead",
        ("    icp_axis = lambda px, py: of_fields.axis(2, px, py)",),
    ),
    (
        '    dcp_ids = grow_bed(key=tissue, net=net, name="dcp"',
        "before",
        ("    of_fields.set_collecting(dcp_drains, foot_of, swirl_of)",),
    ),
    (
        '                       barrier=dcp_barrier, axis=LatticeField(pad_box, p["axis_pitch"]',
        "instead",
        (
            "                       barrier=dcp_barrier, "
            "axis=lambda px, py: of_fields.axis(3, px, py),",
        ),
    ),
)


def field_that_asks_the_package() -> str:
    """The text of the prototype's ``field`` with the lines of
    ``FIELDS_OF_THE_PACKAGE`` put in, and with the name ``PACKAGE`` for what it calls
    to be given the layers, the drawn vessels and the fields of a box. A line that is
    to be found once and is not raises ``ValueError``."""
    lines = sources.read(sources.MODULE_FILES["field"]).decode("utf-8").split("\n")
    for begins, where, added in FIELDS_OF_THE_PACKAGE:
        found = [number for number, line in enumerate(lines) if line.startswith(begins)]
        if len(found) != 1:
            raise ValueError(
                f"{len(found)} lines of the prototype's field begin with {begins!r}; the "
                "package is put in at a line that is found once."
            )
        at = found[0]
        lines[at + (where == "after") : at + (where != "before")] = added
    return "\n".join([*lines, "", "PACKAGE = None", ""])


def test_the_field_that_asks_the_package_is_the_prototypes_with_lines_put_in() -> None:
    the_reference(sources.MODULE_FILES["field"])
    original = sources.read(sources.MODULE_FILES["field"]).decode("utf-8").split("\n")

    changed = field_that_asks_the_package().split("\n")

    compile("\n".join(changed), "field", "exec")
    added = [line for _, _, lines in FIELDS_OF_THE_PACKAGE for line in lines]
    replaced = [
        line
        for begins, where, _ in FIELDS_OF_THE_PACKAGE
        if where == "instead"
        for line in original
        if line.startswith(begins)
    ]
    assert {where for _, where, _ in FIELDS_OF_THE_PACKAGE} == {"before", "after", "instead"}
    assert len(replaced) == 6 and len(added) == 30
    # every line of the prototype stands, in its order, but those that were replaced,
    # and every line that was put in stands once
    kept = [line for line in changed[:-3] if line not in added]
    assert kept == [line for line in original if line not in replaced]
    assert all(changed.count(line) == 1 for line in added)
    assert changed[-3:] == ["", "PACKAGE = None", ""] and "PACKAGE = None" not in original
    # the package is asked once, before anything of the box is made of the eye
    asked = changed.index("    of_layers, of_drawn, of_fields = PACKAGE(seed, box)")
    assert changed[asked - 1] == '    lumen = 1e-3 * eye["lumen_um"]'
    assert "    net = Net()" == changed[asked + 1]
    sleeve = next(k for k, line in enumerate(changed) if line.startswith("    sleeve = np."))
    assert changed[sleeve - 1].startswith("    zone_all, twig_node = of_drawn.sleeve.copy()")
    assert changed[sleeve + 1].startswith("    assert np.array_equal(sleeve, np.flatnonzero(")


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_prototype_builds_its_field_with_the_fields_of_the_package(seed: int) -> None:
    """Everything that the prototype's build of a field reads of the eye in its box,
    taken from the package: the drawn vessels in depth with their sleeves
    (``fields.drawn``), what the three beds read (``fields.BedFields``: the lengths
    asked, the barriers and inner edges, the depths, the axes, where a bed is), and of
    the layer model the fall and the fill-in that the places read. The prototype still
    saves the reference network, bit for bit: the package computes these numbers in
    the prototype's order of operations."""
    pytest.importorskip("networkx")
    the_reference(*PROTOTYPE, f"cache/eye{seed}.pkl", *sources.network_files(seed))
    where_the_reference_was_made()
    params = sources.pinned_parameters()

    def of_the_package(eye: int, box: PrototypeBox) -> tuple[Any, Any, Any]:
        """The layers of the reference, and the drawn vessels and the fields that the
        package makes of its plan in the box."""
        plan = sources.ReferencePlan.of_eye(*sources.cached_eye(eye))
        drawn = fields.drawn(plan, turned(box), params)
        return plan.layers, drawn, fields.BedFields(plan, drawn, turned(box), params)

    nodes, segments = sources.substituted(
        seed, {"field": field_that_asks_the_package()}, **{"field.PACKAGE": of_the_package}
    )

    report = compare.compare_prototype(nodes, segments, sources.network_prefix(seed))
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",), (
        "The network is the reference network to the tolerances of a comparison, and "
        "not to the last bit: a number of the layer model that is saved or enters "
        "growth is not computed in the prototype's order of operations (the depth of a "
        "drawn vessel, the depth and the blend of the superficial sheet, the length "
        "that a bed is asked for)."
    )
