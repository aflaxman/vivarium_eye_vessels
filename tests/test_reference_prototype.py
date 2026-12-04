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
of its own: the hashes and the noises of ``tissue``, and the grower of ``beds``. The
adapters that put them there stand here; they translate arguments and results and hold
no rule.
"""

import hashlib
import json
import math
import pickle
import shutil
import sys
import types
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from reference import compare, convert, record_stages, sources

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    beds,
    interchange,
    network,
    plexus,
    tissue,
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
        "anat": {"disc": [4.5, 0.5], "disc_radius": 0.9, "fovea": [0.0, 0.0]},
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
            assert (piece["tree_segment"], piece["strand"], piece["pathway"]) == (
                -1,
                link,
                unit,
            )
    assert segments[["a", "b"]].to_numpy().tolist() == sorted(
        segments[["a", "b"]].to_numpy().tolist()
    )
    assert np.isnan(segments["flow"]).all() and np.isnan(nodes["pressure"]).all()


def test_the_description_says_what_the_prototypes_says_and_no_more(tmp_path: Path) -> None:
    prefix = save_by_hand(tmp_path / "saved")

    nodes, segments, meta = convert.as_format(prefix, STATE, NODE_TABLE)

    assert meta["format_version"] == 1 and meta["seed"] == 5
    assert meta["roles"] == list(interchange.ROLES)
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
    "tissue": "",
    "layers": "",
    "beds": "",
    "bedgrow": "",
    "interchange": "",
    "wire": "MARK = 'wire'\n",
    "grow": "def grown(seed):\n    raise RuntimeError('the prototype grew an eye itself')\n",
    "plan": "from grow import grown\n\n\ndef eye_plan(seed):\n    return grown(seed)\n",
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
# what is kept beside the code
# ----------------------------------------------------------------------------
def test_the_parameters_of_the_reference_are_pinned() -> None:
    pinned = sources.pinned_parameters()

    # every parameter is pinned, so that none follows a default that changes later
    assert list(pinned) == list(bed_params.PARAMS)
    assert pinned["stems"] == 0
    merged = bed_params.parameters(pinned)
    for name, value in merged.items():
        default = bed_params.PARAMS[name]
        assert type(value) is type(default), name
        if isinstance(default, tuple):
            assert [type(item) for item in value] == [type(item) for item in default], name
    # the lengths of the field and of a round, as the reference networks were built
    assert (merged["margin"], merged["halo"], merged["rounds"]) == (0.4, 1.0, 24)
    assert (merged["step"], merged["reach"], merged["lattice"]) == (0.010, 0.024, 0.020)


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
        "params.json",
        "record_stages.py",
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
    """Q1: the eye on which a reference network was built is the eye of its seed."""
    the_reference(f"cache/eye{seed}.pkl")
    cached_state, cached = sources.cached_eye(seed)

    state = plexus.run(seed)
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
        # of what a bed becomes after growth the prototype keeps two rules elsewhere
        assert set(ours) - set(theirs) <= {"lumen_sd", "ring_warp"}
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
