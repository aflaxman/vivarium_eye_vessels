"""The exchange format of a network: what is saved comes back bit for bit, and what breaks
a rule of the format is refused with a message that names the rule.

The network of these tests is made by hand: pieces of an artery, of a stem on its twig
and of a vein as they are drawn of the node table, and a vessel or more of every other
role, in a field of 0.2 mm. The tests put its rows into the order of the format with code of their
own, and they hold the names, types and codes of the format as literals, so that the
rules are stated twice. Each rule is then broken by itself, and the refusal has to say
which one it was.
"""

import ast
import json
import os
import re
import subprocess
import sys
import time
import warnings
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Tuple, Union

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

from vivarium_eye_vessels.retina import ARTERY, VEIN, interchange

CAPILLARY = 3
# The format as it is written down, so that a change of it is a change of these lines.
ROLES = [
    "kept segment of the node table",
    "stem",
    "arteriole of a bed",
    "venule of a bed",
    "arteriole between beds",
    "venule between beds",
    "collecting venule of the deep bed",
    "capillary of a bed",
    "terminal ring",
    "innermost capillary of a deeper bed",
    "radial capillary of the nerve fibre layer",
    "capillary between beds",
]
KINDS_OF_ROLE = {
    0: {ARTERY, VEIN},
    1: {ARTERY, VEIN},
    2: {ARTERY},
    3: {VEIN},
    4: {ARTERY},
    5: {VEIN},
    6: {VEIN},
    7: {CAPILLARY},
    8: {CAPILLARY},
    9: {CAPILLARY},
    10: {CAPILLARY},
    11: {CAPILLARY},
}
BEDS_OF_ROLE = {
    0: {1},
    1: {1},
    2: {0, 1, 2, 3},
    3: {0, 1, 2, 3},
    4: {4},
    5: {4},
    6: {3},
    7: {1, 2, 3},
    8: {1},
    9: {2, 3},
    10: {0},
    11: {4},
}
# The drawn pieces, the pieces that can belong to a pathway, and the terminal ring.
TREE_ROLES = (0, 1)
PATHWAY_ROLES = (1, 2, 3, 4, 5, 6)
RING_ROLE = 8
NODE_TYPES = {
    "x": "float64",
    "y": "float64",
    "depth": "float64",
    "pressure": "float64",
    "tree_node": "int64",
}
SEGMENT_TYPES = {
    "a": "int64",
    "b": "int64",
    "radius": "float64",
    "kind": "int8",
    "bed": "int8",
    "role": "int8",
    "flow": "float64",
    "speed": "float64",
    "strand": "int64",
    "pathway": "int64",
    "tree_segment": "int64",
}
SURFACES = [
    "z_ilm",
    "z_nfl_gcl",
    "z_gcl_ipl",
    "z_ipl_inl",
    "z_inl_opl",
    "z_opl_onl",
    "z_hfl_onl",
    "z_elm",
    "z_ez",
    "z_rpe",
    "z_bm",
]
DESCRIPTION_KEYS = [
    "format_version",
    "seed",
    "field",
    "anat",
    "traits",
    "roles",
    "avascular_zone",
    "pathways",
    "collecting_venules",
    "crossings",
    "removed",
    "flow",
    "parameters",
    "provenance",
]
# The entries of a description that are dicts, with the keys that the format names for
# three of them, and those that are lists of dicts, with the keys of every entry.
KEYS_OF_DICTS: Dict[str, List[str]] = {
    "field": ["centre", "side", "margin", "built_beyond", "to_fine_edge"],
    "anat": ["disc", "disc_radius", "fovea", "eye"],
    "traits": [],
    "avascular_zone": [
        "outline_mm",
        "ring_outline_deg_mm",
        "smooth_outline_deg_mm",
        "moved_by_vessels",
    ],
    "flow": ["solved", "note"],
    "parameters": [],
    "provenance": [],
}
# What the description of a flow that was solved has beside these two, the keys of each
# of its roots, and those of what was not solved.
SOLVED_FLOW_KEYS = [
    "blood_flow_mm3_s",
    "haematocrit",
    "artery_pressure_mmhg",
    "vein_pressure_mmhg",
    "cell_free_layer_um",
    "roots",
    "roots_below",
    "veins_giving",
    "largest_imbalance",
    "unsolved",
]
ROOT_KEYS = ["node", "vessel", "x", "y", "inflow_mm3_s", "tree_mmhg", "solved_mmhg"]
UNSOLVED_KEYS = ["parts", "pieces", "length_mm"]
KEYS_OF_ENTRIES: Dict[str, List[str]] = {
    "pathways": ["key", "vessel", "kind", "widened", "x", "y", "flow_mm3_s"],
    "collecting_venules": ["x", "y", "pathway"],
    "crossings": ["x", "y", "artery_on_top"],
}
# The traits that the eye of an anatomy has, as numbers above 0: the factor on every
# lumen of the eye, and the further factor on those of its veins.
CALIBER_TRAITS = ["caliber", "vein_to_artery"]

Point = Tuple[float, float, float, int]
Piece = Tuple[str, str, int, int, int, float, float, int, int, int]
# The network made by hand. Points by name: x, y, depth (mm) and the row of the node
# table that the point is, or -1.
POINTS: Dict[str, Point] = {
    # an artery of the node table along y = 0.05, rows 10 to 12, a segment in two pieces
    "artery_10": (-0.12, 0.05, 0.030, 10),
    "artery_cut_11": (-0.06, 0.05, 0.030, -1),
    "artery_11": (0.00, 0.05, 0.030, 11),
    "artery_cut_12": (0.06, 0.05, 0.030, -1),
    "artery_12": (0.12, 0.05, 0.030, 12),
    # a stem on its twig: row 13, in two pieces
    "twig_cut": (0.00, 0.03, 0.030, -1),
    "twig_13": (0.00, 0.01, 0.030, 13),
    # a vein along y = -0.08 whose parent lies at positive x: row 21, cut where two
    # venules enter it and once more
    "vein_20": (0.12, -0.08, 0.045, 20),
    "vein_root_far": (0.09, -0.08, 0.045, -1),
    "vein_root": (0.05, -0.08, 0.045, -1),
    "vein_cut": (0.00, -0.08, 0.045, -1),
    "vein_21": (-0.12, -0.08, 0.045, 21),
    # the superficial bed, with a piece of the terminal ring between s3 and s4
    "s1": (0.02, -0.01, 0.060, -1),
    "s2": (0.05, -0.03, 0.060, -1),
    "s3": (-0.03, -0.02, 0.060, -1),
    "s4": (-0.05, 0.00, 0.060, -1),
    # a capillary of the nerve fibre layer
    "n1": (-0.08, 0.02, 0.015, -1),
    "n2": (-0.06, 0.02, 0.015, -1),
    # the intermediate and the deep bed; i1 and d1 lie straight under s1
    "i1": (0.02, -0.01, 0.100, -1),
    "i2": (0.06, -0.02, 0.100, -1),
    "d1": (0.02, -0.01, 0.140, -1),
    "d2": (0.04, 0.01, 0.140, -1),
    "d3": (0.07, 0.02, 0.140, -1),
    "d4": (0.09, 0.00, 0.140, -1),
}
# Pieces: from, to, role, kind, bed, radius (mm), flow from the first point to the second
# (mm^3/s), strand, pathway, and the row of the node table on whose segment the piece lies.
PIECES: List[Piece] = [
    ("artery_10", "artery_cut_11", 0, ARTERY, 1, 0.020, 2.0e-3, -1, -1, 11),
    ("artery_cut_11", "artery_11", 0, ARTERY, 1, 0.020, 2.0e-3, -1, -1, 11),
    ("artery_11", "artery_cut_12", 0, ARTERY, 1, 0.018, 1.5e-3, -1, -1, 12),
    ("artery_cut_12", "artery_12", 0, ARTERY, 1, 0.018, 1.5e-3, -1, -1, 12),
    ("artery_11", "twig_cut", 1, ARTERY, 1, 0.006, 5.0e-4, -1, 111, 13),
    ("twig_cut", "twig_13", 1, ARTERY, 1, 0.006, 5.0e-4, -1, 111, 13),
    ("vein_20", "vein_root_far", 0, VEIN, 1, 0.025, -3.0e-3, -1, -1, 21),
    ("vein_root_far", "vein_root", 0, VEIN, 1, 0.025, -2.8e-3, -1, -1, 21),
    ("vein_root", "vein_cut", 0, VEIN, 1, 0.025, -2.5e-3, -1, -1, 21),
    ("vein_cut", "vein_21", 0, VEIN, 1, 0.025, -2.5e-3, -1, -1, 21),
    ("twig_13", "s1", 2, ARTERY, 1, 0.0055, 5.0e-4, 201, 111, -1),
    ("s1", "s2", 7, CAPILLARY, 1, 0.0032, 1.2e-4, 301, -1, -1),
    ("s1", "s3", 7, CAPILLARY, 1, 0.0030, 0.8e-4, 302, -1, -1),
    ("s3", "s4", 8, CAPILLARY, 1, 0.0031, 0.8e-4, 303, -1, -1),
    ("n1", "n2", 10, CAPILLARY, 0, 0.0029, float("nan"), 304, -1, -1),
    ("n2", "s4", 11, CAPILLARY, 4, 0.0033, -0.8e-4, 305, -1, -1),
    ("s2", "vein_root", 3, VEIN, 1, 0.0049, 1.2e-4, 202, 222, -1),
    ("s1", "i1", 4, ARTERY, 4, 0.0055, 3.0e-4, 203, 111, -1),
    ("i1", "i2", 7, CAPILLARY, 2, 0.0034, 1.0e-4, 306, -1, -1),
    ("i2", "vein_root", 5, VEIN, 4, 0.0060, 1.0e-4, 204, 222, -1),
    ("i1", "d1", 4, ARTERY, 4, 0.0042, 2.0e-4, 205, 111, -1),
    ("d1", "d2", 2, ARTERY, 3, 0.0042, 2.0e-4, 206, 111, -1),
    ("d2", "d3", 9, CAPILLARY, 3, 0.0035, 2.0e-4, 307, -1, -1),
    ("d3", "d4", 6, VEIN, 3, 0.0049, 2.0e-4, 207, 333, -1),
    ("d4", "vein_root_far", 5, VEIN, 4, 0.0094, 2.0e-4, 208, 333, -1),
]
NOT_SOLVED = ("n1", "n2")
# The largest x of the middle of a piece: that of the piece from vein_20 to vein_root_far.
FARTHEST_MIDDLE = 0.105


@dataclass
class Network:
    """The four parts of a network, and the ids of the points of the hand-made one."""

    nodes: Any
    segments: Any
    meta: Any
    layer_grid: Any
    ids: Dict[str, int]

    def parts(self) -> Tuple[Any, Any, Any, Any]:
        return self.nodes, self.segments, self.meta, self.layer_grid

    def segment(self, role: int) -> int:
        """The first row of the segments with this role."""
        return int(np.flatnonzero(self.segments["role"].to_numpy() == role)[0])

    def piece(self, start: str, end: str) -> int:
        """The row of the piece between two points of the hand-made network."""
        pair = {self.ids[start], self.ids[end]}
        ends = zip(self.segments["a"].tolist(), self.segments["b"].tolist())
        return [row for row, (a, b) in enumerate(ends) if {a, b} == pair][0]


Change = Callable[[Network], None]


@pytest.fixture(autouse=True)
def numpy_raises_as_in_a_simulation() -> Iterator[None]:
    """Vivarium makes numpy raise, for the whole process, where it would otherwise warn
    or carry on. Every test here runs in that state, whatever was imported before it."""
    with np.errstate(all="raise"):
        yield


def in_the_order_of_the_format(
    points: Dict[str, Point], pieces: List[Piece]
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, int]]:
    """Nodes by x, y and depth to the nanometre; a piece of the node table as it is
    given, from the side of the parent, any other from its lower node to its higher;
    segments by their two nodes."""
    names = list(points)
    place = np.array([points[name][:3] for name in names])
    to_the_nanometre = np.round(place, 6)
    order = np.lexsort(
        (to_the_nanometre[:, 2], to_the_nanometre[:, 1], to_the_nanometre[:, 0])
    )
    ids = {names[old]: new for new, old in enumerate(order)}
    nodes = pd.DataFrame(
        {
            "x": place[order, 0],
            "y": place[order, 1],
            "depth": place[order, 2],
            "pressure": [
                np.nan if names[old] in NOT_SOLVED else 60.0 - 250.0 * place[old, 2]
                for old in order
            ],
            "tree_node": np.array([points[names[old]][3] for old in order], dtype=np.int64),
        }
    )
    nodes.index.name = "node"
    rows = []
    for start, end, role, kind, bed, radius, flow, strand, pathway, row in pieces:
        a, b = ids[start], ids[end]
        if role > 1 and a > b:
            a, b, flow = b, a, -flow
        speed = abs(flow) / (np.pi * radius**2)
        rows.append((a, b, radius, kind, bed, role, flow, speed, strand, pathway, row))
    segments = pd.DataFrame(sorted(rows), columns=list(SEGMENT_TYPES)).astype(SEGMENT_TYPES)
    return nodes, segments, ids


def description() -> Dict[str, Any]:
    directions = range(0, 360, 2)
    return {
        "format_version": 1,
        "seed": 11,
        "field": {
            "centre": [0.0, 0.0],
            "side": 0.2,
            "margin": 0.05,
            "built_beyond": 1.1,
            "to_fine_edge": 2.5,
        },
        "anat": {
            "disc": [4.7, 0.5],
            "disc_radius": 0.9,
            "fovea": [0.0, 0.0],
            "cup_radius": 0.4,
            "eye": {"caliber": 1.03, "vein_to_artery": 0.97, "faz_radius": 0.28},
        },
        "traits": {"pit_width": 1.02, "t_crit": 67.5},
        "roles": list(ROLES),
        "avascular_zone": {
            "outline_mm": [[-0.03, -0.02], [-0.05, 0.0], [-0.04, 0.03], [-0.01, 0.02]],
            "ring_outline_deg_mm": [[angle, 0.30 + angle / 3600] for angle in directions],
            "smooth_outline_deg_mm": [[angle, 0.31] for angle in directions],
            "moved_by_vessels": None,
        },
        "pathways": [
            {
                "key": key,
                "vessel": vessel,
                "kind": kind,
                "widened": widened,
                "x": x,
                "y": y,
                "flow_mm3_s": flow,
            }
            for key, vessel, kind, widened, x, y, flow in (
                (111, ARTERY, "SID", False, 0.0, 0.01, 5.0e-4),
                (222, VEIN, "SI", False, 0.05, -0.08, 2.2e-4),
                (333, VEIN, "D", True, 0.09, -0.08, 2.0e-4),
            )
        ],
        "collecting_venules": [{"x": 0.09, "y": 0.0, "pathway": 333}],
        "crossings": [{"x": 0.3, "y": -0.2, "artery_on_top": True}],
        "removed": {
            "reach_mm": 0.5,
            "strands": 0,
            "length_by_bed_mm": [0.0, 0.0, 0.0, 0.0, 0.0],
            "saved_share": 0.0,
            "left_saved": {"pieces": 0, "length_mm": 0.0, "places": []},
        },
        "flow": {
            "solved": True,
            "note": "red cells: abs(flow) / (pi (radius - 0.0009)^2)",
            "blood_flow_mm3_s": 2.0e-3,
            "haematocrit": [0.42, 0.36],
            "artery_pressure_mmhg": 62.0,
            "vein_pressure_mmhg": 18.0,
            "cell_free_layer_um": 0.9,
            "roots": [
                {
                    "node": 3,
                    "vessel": ARTERY,
                    "x": 0.0,
                    "y": 0.01,
                    "inflow_mm3_s": 5.0e-4,
                    "tree_mmhg": 41.0,
                    "solved_mmhg": 47.5,
                },
                {
                    "node": 9,
                    "vessel": VEIN,
                    "x": 0.05,
                    "y": -0.08,
                    "inflow_mm3_s": None,
                    "tree_mmhg": 21.0,
                    "solved_mmhg": 21.0,
                },
            ],
            "roots_below": 1.0,
            "veins_giving": 0.0,
            "largest_imbalance": 1.5e-9,
            "unsolved": {"parts": 0, "pieces": 1, "length_mm": 0.02},
        },
        "parameters": {"margin": 0.05, "halo": 1.1, "length": [21.0, 26.9, 23.6, 21.7]},
        "provenance": {"package_version": "unknown", "note": None},
    }


def layers() -> Dict[str, np.ndarray]:
    """Surfaces over the square of the hand-made field and a little more in x: eighteen
    columns and sixteen rows, so that the two axes cannot be taken for each other."""
    x = -0.17 + 0.02 * np.arange(18)
    y = -0.15 + 0.02 * np.arange(16)
    depths = [0.0, 0.020, 0.050, 0.085, 0.120, 0.150, 0.180, 0.230, 0.255, 0.290, 0.310]
    slope = 0.02 * x[None, :] + 0.01 * y[:, None]
    grid = {"x": x, "y": y}
    for name, depth in zip(SURFACES, depths):
        grid[name] = (depth + slope * (name != "z_ilm")).astype(np.float32)
    # the inner surface rises over a wide vessel
    grid["z_ilm"][7:9, 3:6] = -0.004
    return grid


def hand_made() -> Network:
    nodes, segments, ids = in_the_order_of_the_format(POINTS, PIECES)
    return Network(nodes, segments, description(), layers(), ids)


def bits(values: Any) -> bytes:
    return np.ascontiguousarray(values).tobytes()


def with_bits(values: pd.Series, row: int, pattern: int) -> np.ndarray:
    """The values of a column of 64-bit numbers, with one of them made of these bits."""
    changed = values.to_numpy().copy()
    changed.view(np.uint64)[row] = pattern
    return changed


def assert_same_table(given: pd.DataFrame, back: pd.DataFrame) -> None:
    """Every column of a table has come back with its name, its type and its bits."""
    assert list(back.columns) == list(given.columns)
    assert back.index.name == given.index.name
    assert back.index.dtype == given.index.dtype
    assert back.index.tolist() == given.index.tolist()
    for name in given.columns:
        assert back[name].dtype == given[name].dtype, name
        assert bits(back[name].to_numpy()) == bits(given[name].to_numpy()), name


def assert_same_grid(given: Dict[str, np.ndarray], back: Dict[str, np.ndarray]) -> None:
    assert set(back) == set(given)
    for name, array in given.items():
        assert back[name].dtype == array.dtype, name
        assert back[name].shape == array.shape, name
        assert bits(back[name]) == bits(array), name


def files_of(prefix: Path) -> Dict[str, Path]:
    return {
        "nodes": prefix.with_name(prefix.name + "_nodes.parquet"),
        "segments": prefix.with_name(prefix.name + "_segments.parquet"),
        "layers": prefix.with_name(prefix.name + "_layers.npz"),
        "description": prefix.with_name(prefix.name + ".json"),
    }


##############
# The format #
##############


def test_the_format_is_the_one_written_down_here() -> None:
    assert interchange.FORMAT_VERSION == 1
    assert list(interchange.ROLES) == ROLES
    assert {name: str(kind) for name, kind in interchange.NODE_COLUMNS.items()} == NODE_TYPES
    assert list(interchange.NODE_COLUMNS) == list(NODE_TYPES)
    segment_types = {name: str(kind) for name, kind in interchange.SEGMENT_COLUMNS.items()}
    assert segment_types == SEGMENT_TYPES
    assert list(interchange.SEGMENT_COLUMNS) == list(SEGMENT_TYPES)
    assert list(interchange.SURFACES) == SURFACES
    assert list(interchange.GRID_ARRAYS) == ["x", "y", *SURFACES]
    assert interchange.GRID_STEP == 0.02
    assert list(interchange.DESCRIPTION_KEYS) == DESCRIPTION_KEYS
    for key in DESCRIPTION_KEYS:
        inner = KEYS_OF_DICTS.get(key, KEYS_OF_ENTRIES.get(key, []))
        assert list(interchange.DESCRIPTION_KEYS[key]) == inner, key
    assert list(interchange.CALIBER_TRAITS) == CALIBER_TRAITS
    assert list(interchange.SOLVED_FLOW_KEYS) == SOLVED_FLOW_KEYS
    assert list(interchange.ROOT_KEYS) == ROOT_KEYS
    assert list(interchange.UNSOLVED_KEYS) == UNSOLVED_KEYS
    assert (interchange.ARTERY, interchange.VEIN, interchange.CAPILLARY) == (1, 2, 3)
    beds = (interchange.NFL_BED, interchange.SUPERFICIAL, interchange.INTERMEDIATE)
    assert beds + (interchange.DEEP, interchange.CONNECTING) == (0, 1, 2, 3, 4)
    assert len(ROLES) == len(interchange.ROLE_KINDS) == len(interchange.ROLE_BEDS) == 12
    for role in range(len(ROLES)):
        assert set(interchange.ROLE_KINDS[role]) == KINDS_OF_ROLE[role], role
        assert set(interchange.ROLE_BEDS[role]) == BEDS_OF_ROLE[role], role
    assert interchange.TREE_ROLES == TREE_ROLES
    assert interchange.PATHWAY_ROLES == PATHWAY_ROLES
    assert interchange.RING_ROLE == RING_ROLE == ROLES.index("terminal ring")
    # a capillary is a piece of the roles 7 to 11, and of no other
    capillaries = [role for role in range(12) if KINDS_OF_ROLE[role] == {CAPILLARY}]
    assert capillaries == [7, 8, 9, 10, 11]
    assert all(CAPILLARY not in KINDS_OF_ROLE[role] for role in range(7))


def test_the_network_made_by_hand_is_a_network() -> None:
    net = hand_made()
    interchange.validate(net.nodes, net.segments, net.meta)
    interchange.validate(*net.parts())
    # and it is one that meets every rule: each role, kind and bed, pieces of the node
    # table that run against the numbers of their nodes, places that differ in y alone
    # and in depth alone, a flow that is not solved
    segments = net.segments
    assert sorted(set(segments["role"])) == list(range(12))
    assert sorted(set(segments["kind"])) == [1, 2, 3]
    assert sorted(set(segments["bed"])) == [0, 1, 2, 3, 4]
    of_table = segments["role"] <= 1
    assert (segments["a"] > segments["b"])[of_table].any()
    assert (segments["a"] < segments["b"])[~of_table].all()
    assert net.ids["s1"] + 2 == net.ids["i1"] + 1 == net.ids["d1"]
    assert net.ids["vein_cut"] + 2 == net.ids["twig_13"] + 1 == net.ids["twig_cut"]
    assert segments["flow"].isna().sum() == 1 and net.nodes["pressure"].isna().sum() == 2
    x = net.nodes["x"].to_numpy()
    middle_x = (x[segments["a"].to_numpy()] + x[segments["b"].to_numpy()]) / 2
    assert middle_x.max() == pytest.approx(FARTHEST_MIDDLE, abs=1e-12)
    assert middle_x[net.piece("vein_20", "vein_root_far")] == middle_x.max()


def test_validating_changes_nothing() -> None:
    net, same = hand_made(), hand_made()
    interchange.validate(*net.parts())
    assert_same_table(same.nodes, net.nodes)
    assert_same_table(same.segments, net.segments)
    assert_same_grid(same.layer_grid, net.layer_grid)
    assert net.meta == same.meta


def one_piece(role: int, kind: int, bed: int) -> Network:
    """A network of one piece of a role, with the kind and the bed that are asked for."""
    of_table = role <= 1
    nodes = pd.DataFrame(
        {
            "x": [-0.01, 0.01],
            "y": [0.0, 0.0],
            "depth": [0.05, 0.05],
            "pressure": [40.0, 39.0],
            "tree_node": np.array([-1, 4 if of_table else -1], dtype=np.int64),
        }
    )
    nodes.index.name = "node"
    radius, flow = 0.004, 1.0e-4
    piece = {
        "a": 0,
        "b": 1,
        "radius": radius,
        "kind": kind,
        "bed": bed,
        "role": role,
        "flow": flow,
        "speed": flow / (np.pi * radius**2),
        "strand": -1 if of_table else 77,
        "pathway": 5 if role in PATHWAY_ROLES else -1,
        "tree_segment": 4 if of_table else -1,
    }
    segments = pd.DataFrame([piece]).astype(SEGMENT_TYPES)
    return Network(nodes, segments, description(), layers(), {})


@pytest.mark.parametrize("role", range(12))
def test_kind_and_bed_follow_from_the_role(role: int) -> None:
    for kind in range(0, 5):
        for bed in range(-1, 6):
            net = one_piece(role, kind, bed)
            if kind not in KINDS_OF_ROLE[role]:
                refusal = f"role {role} \\({ROLES[role]}\\) and the kind {kind}; "
            elif bed not in BEDS_OF_ROLE[role]:
                refusal = f"role {role} \\({ROLES[role]}\\) and the bed {bed}; "
            else:
                interchange.validate(*net.parts())
                continue
            with pytest.raises(ValueError, match=refusal):
                interchange.validate(*net.parts())


#################################
# What breaks a rule is refused #
#################################

BROKEN: List[Any] = []


def breaks(message: str) -> Callable[[Change], Change]:
    """Register a way of breaking the hand-made network with the refusal that it earns."""

    def register(change: Change) -> Change:
        BROKEN.append(pytest.param(change, message, id=change.__name__))
        return change

    return register


def breaking(name: str, message: str, change: Change) -> None:
    BROKEN.append(pytest.param(change, message, id=name))


def described(value: Any, *path: Union[str, int]) -> Change:
    """A change that puts a value into the description, at the end of a path of keys."""

    def change(net: Network) -> None:
        part = net.meta
        for step in path[:-1]:
            part = part[step]
        part[path[-1]] = value

    return change


def not_described(*path: Union[str, int]) -> Change:
    """A change that takes an entry out of the description."""

    def change(net: Network) -> None:
        part = net.meta
        for step in path[:-1]:
            part = part[step]
        del part[path[-1]]

    return change


def of_type(table: str, column: str, kind: str) -> Change:
    """A change that gives a column of the nodes or of the segments another type."""

    def change(net: Network) -> None:
        values = getattr(net, table)[column]
        getattr(net, table)[column] = values.where(values >= 0, 0).astype(kind)

    return change


def in_cell(table: str, row: int, column: str, value: Any) -> Change:
    """A change of one value of the nodes or of the segments."""

    def change(net: Network) -> None:
        getattr(net, table).loc[row, column] = value

    return change


# ----------------------------------------------------------------------------
# the description
# ----------------------------------------------------------------------------
@breaks("The description of a network is a dict; this one is of the type list")
def a_description_that_is_a_list(net: Network) -> None:
    net.meta = [net.meta]


breaking(
    "a_tuple_in_the_description",
    r"does not give back as it is: meta\['field'\]\['centre'\] is of the type tuple\. It may",
    described((0.0, 0.0), "field", "centre"),
)
breaking(
    "a_whole_number_of_numpy_in_the_description",
    r"meta\['seed'\] is of the type numpy.int64\.",
    described(np.int64(11), "seed"),
)
breaking(
    "a_truth_value_of_numpy_in_the_description",
    r"meta\['crossings'\]\[0\]\['artery_on_top'\] is of the type numpy.bool_?\.",
    described(np.bool_(True), "crossings", 0, "artery_on_top"),
)
breaking(
    "an_array_in_the_description",
    r"meta\['parameters'\]\['length'\] is of the type numpy.ndarray\.",
    described(np.array([21.0, 26.9]), "parameters", "length"),
)
breaking(
    "a_nan_in_the_description",
    r"meta\['pathways'\]\[1\]\['flow_mm3_s'\] is nan\.",
    described(float("nan"), "pathways", 1, "flow_mm3_s"),
)
breaking(
    "an_infinite_number_in_the_description",
    r"meta\['flow'\]\['blood_flow_mm3_s'\] is inf\.",
    described(float("inf"), "flow", "blood_flow_mm3_s"),
)
breaking(
    "a_key_that_is_no_text",
    r"meta\['removed'\] has the key 1, which is of the type int\.",
    described({1: 0.0}, "removed"),
)

for missing in DESCRIPTION_KEYS:
    breaking(
        f"a_description_without_{missing}",
        f"The description lacks \\['{missing}'\\]; format version 1 has the keys",
        not_described(missing),
    )

for number, other_version in enumerate((0, 2, "1", True, 1.0, None)):
    breaking(
        f"another_format_version_{number}",
        f"The description says format version {other_version!r}; this is format version 1",
        described(other_version, "format_version"),
    )

for number, no_seed in enumerate((-1, 1.5, "11", True, None)):
    breaking(
        f"no_seed_{number}",
        f"The seed of the description is {no_seed!r}; a seed is a whole number from 0 up",
        described(no_seed, "seed"),
    )

for part, keys in KEYS_OF_DICTS.items():
    breaking(
        f"{part}_that_is_a_list",
        f"'{part}' of the description is of the type list, not a dict",
        described([], part),
    )
    for missing in keys:
        breaking(
            f"{part}_without_{missing}",
            f"'{part}' of the description lacks \\['{missing}'\\]; format version 1 gives it",
            not_described(part, missing),
        )

breaking(
    "a_flow_that_is_nothing",
    "'flow' of the description is None, not a dict",
    described(None, "flow"),
)

# A description says whether the flow of its network was solved, and how; one that
# was solved has what the format gives the description of a solve.
for number, no_answer in enumerate(("yes", 1, 0, None, [True])):
    breaking(
        f"a_flow_that_does_not_say_whether_it_was_solved_{number}",
        f"'solved' of 'flow' of the description is {re.escape(repr(no_answer))}; it says "
        "with True or False whether the flow of the network was solved",
        described(no_answer, "flow", "solved"),
    )

for number, no_text in enumerate((None, 7, ["solved by hand"])):
    breaking(
        f"a_flow_whose_note_is_no_text_{number}",
        "'note' of 'flow' of the description is .*; it is text, in which the maker of a "
        "network says how its flow was solved, or that it was not",
        described(no_text, "flow", "note"),
    )

for missing in SOLVED_FLOW_KEYS:
    breaking(
        f"a_solved_flow_without_{missing}",
        f"'flow' of the description says that the flow was solved and lacks "
        f"\\['{missing}'\\]; format version 1 gives a solved flow",
        not_described("flow", missing),
    )

breaking(
    "a_solved_flow_whose_roots_are_a_dict",
    "'roots' of 'flow' of the description is of the type dict, not a list",
    described({}, "flow", "roots"),
)
breaking(
    "a_root_that_is_a_list",
    "Root 1 of 'flow' of the description is of the type list; a root is a dict with "
    "the keys \\['node', 'vessel', 'x', 'y', 'inflow_mm3_s', 'tree_mmhg', 'solved_mmhg'\\]",
    described([9, VEIN], "flow", "roots", 1),
)
for missing in ROOT_KEYS:
    breaking(
        f"a_root_without_{missing}",
        f"Root 0 of 'flow' of the description lacks \\['{missing}'\\]; a root is a dict",
        not_described("flow", "roots", 0, missing),
    )

for missing in UNSOLVED_KEYS:
    breaking(
        f"what_was_not_solved_without_{missing}",
        f"'unsolved' of 'flow' of the description lacks \\['{missing}'\\]; it is a dict "
        "with the keys \\['parts', 'pieces', 'length_mm'\\]",
        not_described("flow", "unsolved", missing),
    )
breaking(
    "what_was_not_solved_as_a_number",
    "'unsolved' of 'flow' of the description lacks \\['parts', 'pieces', 'length_mm'\\]",
    described(0, "flow", "unsolved"),
)

for part, keys in KEYS_OF_ENTRIES.items():
    breaking(
        f"{part}_that_are_a_dict",
        f"'{part}' of the description is of the type dict, not a list",
        described({}, part),
    )
    breaking(
        f"an_entry_of_{part}_that_is_a_list",
        f"Entry 0 of '{part}' of the description is of the type list, not a dict",
        described([0.0, 0.0], part, 0),
    )
    for missing in keys:
        breaking(
            f"an_entry_of_{part}_without_{missing}",
            f"Entry 0 of '{part}' of the description lacks \\['{missing}'\\]; format "
            "version 1 gives it",
            not_described(part, 0, missing),
        )

for number, no_centre in enumerate(
    ([0.0, 0.0, 0.0], [0.0], ["0", 0.0], [True, 0.0], 0.0, None)
):
    breaking(
        f"a_field_without_a_centre_{number}",
        "The centre of the field is .*; it is a list of x and y in mm",
        described(no_centre, "field", "centre"),
    )

for number, (length, no_length) in enumerate(
    (
        ("side", 0),
        ("side", 0.0),
        ("side", -0.2),
        ("side", "0.2"),
        ("side", True),
        ("side", None),
        ("margin", -0.05),
        ("margin", [0.05]),
        ("built_beyond", -1.1),
        ("built_beyond", None),
        ("to_fine_edge", "far"),
        ("to_fine_edge", None),
    )
):
    breaking(
        f"a_field_whose_{length}_is_no_length_{number}",
        f"'{length}' of the field is {re.escape(repr(no_length))}; it is a length in mm",
        described(no_length, "field", length),
    )

# A network says whose eye it is: its anatomy holds the traits of the eye, with the two
# caliber traits as numbers above 0.
for number, no_eye in enumerate(([], None, "the eye of seed 11", 1.03)):
    breaking(
        f"an_anatomy_whose_eye_holds_no_traits_{number}",
        "'eye' of the anatomy of the description is .*, not a dict: it holds the traits "
        "of the individual eye, \\['caliber', 'vein_to_artery'\\] among them",
        described(no_eye, "anat", "eye"),
    )

for trait in CALIBER_TRAITS:
    breaking(
        f"an_eye_without_its_{trait}",
        f"'eye' of the anatomy of the description lacks \\['{trait}'\\]; format version 1 "
        "gives it \\['caliber', 'vein_to_artery'\\], the caliber traits of the eye",
        not_described("anat", "eye", trait),
    )
    for number, no_factor in enumerate((0, 0.0, -1.03, "1.03", True, None, [1.03])):
        breaking(
            f"an_eye_whose_{trait}_is_no_factor_{number}",
            f"'{trait}' of the eye of the description is {re.escape(repr(no_factor))}; it "
            "is a factor on the lumens of the eye, a number above 0",
            described(no_factor, "anat", "eye", trait),
        )

breaking(
    "an_eye_without_a_caliber_trait",
    "'eye' of the anatomy of the description lacks \\['caliber', 'vein_to_artery'\\]",
    described({"faz_radius": 0.28}, "anat", "eye"),
)

breaking(
    "a_role_by_another_name",
    "The roles of the description are .*; format version 1 has .*, in this order",
    described("capillary", "roles", 7),
)
breaking(
    "roles_in_another_order",
    "The roles of the description are",
    described(ROLES[::-1], "roles"),
)
breaking(
    "the_roles_of_an_earlier_design",
    "The roles of the description are .*'feeding arteriole'.*; format version 1 has "
    ".*'stem', 'arteriole of a bed'",
    described(
        [
            "kept vessel of the node table",
            "pathway vessel of the node table",
            "feeding arteriole",
            "postcapillary venule",
            "diving arteriole",
            "terminal arteriole of the deep bed",
            "venule of the intermediate bed",
            "collecting venule of the deep bed",
            "converging venule of the deep bed",
            "capillary of a bed",
            "terminal ring",
            "radial capillary of the nerve fibre layer",
            "capillary between beds",
        ],
        "roles",
    ),
)
breaking(
    "a_role_too_many",
    "The roles of the description are",
    described(ROLES + ["lymph vessel"], "roles"),
)
breaking(
    "roles_that_are_their_number",
    "The roles of the description are 12; format version 1 has",
    described(12, "roles"),
)

for number, no_polygon in enumerate(
    ([], [[0.0, 0.0], [0.1, 0.0]], [[0.0, 0.0, 0.0]] * 3, [0.0, 0.1, 0.2], "ring", {})
):
    breaking(
        f"a_label_of_the_zone_that_is_no_polygon_{number}",
        "'outline_mm' of the avascular zone is a closed polygon, a list of three or more",
        described(no_polygon, "avascular_zone", "outline_mm"),
    )

for outline in ("ring_outline_deg_mm", "smooth_outline_deg_mm"):
    for name, other_directions in (
        ("from_1_degree", [[angle + 1, 0.3] for angle in range(0, 360, 2)]),
        ("in_steps_of_1_degree", [[angle, 0.3] for angle in range(360)]),
        ("closed_at_360_degrees", [[angle, 0.3] for angle in range(0, 362, 2)]),
        ("backward", [[angle, 0.3] for angle in range(358, -2, -2)]),
        ("of_radii_alone", [0.3] * 180),
        ("that_is_missing", None),
    ):
        breaking(
            f"a_{outline}_{name}",
            f"'{outline}' of the avascular zone is a list of 180 pairs \\[direction in "
            "degrees, radius in mm\\] in the directions 0, 2, ... 358; got",
            described(other_directions, "avascular_zone", outline),
        )


# ----------------------------------------------------------------------------
# the nodes
# ----------------------------------------------------------------------------
@breaks("The nodes are a pandas DataFrame; these are of the type dict")
def nodes_that_are_no_table(net: Network) -> None:
    net.nodes = {name: net.nodes[name].to_numpy() for name in net.nodes}


@breaks(
    r"The nodes lack \['pressure'\]; format version 1 has the columns \['x', 'y', 'depth'"
)
def nodes_without_pressure(net: Network) -> None:
    net.nodes = net.nodes.drop(columns="pressure")


@breaks(r"The nodes have \['z'\], which the format does not have; format version 1")
def nodes_with_a_column_of_their_own(net: Network) -> None:
    net.nodes["z"] = 0.0


@breaks(r"The nodes lack \['depth'\] and have \['z'\], which the format does not have")
def nodes_with_depth_by_another_name(net: Network) -> None:
    net.nodes = net.nodes.rename(columns={"depth": "z"})


@breaks(r"The nodes have their columns in the order \['y', 'x', 'depth'")
def nodes_with_their_columns_in_another_order(net: Network) -> None:
    net.nodes = net.nodes[["y", "x", "depth", "pressure", "tree_node"]]


for column, other_type in (
    ("x", "float32"),
    ("depth", "float32"),
    ("pressure", "float32"),
    ("tree_node", "int32"),
    ("tree_node", "Int64"),
    ("tree_node", "float64"),
):
    breaking(
        f"nodes_with_{column}_as_{other_type}",
        f"Column '{column}' of the nodes is of the type {other_type}; "
        f"format version 1 has it as {NODE_TYPES[column]}",
        of_type("nodes", column, other_type),
    )


@breaks("The index of the nodes has the name None; it is named 'node' and numbers the nodes")
def nodes_whose_index_has_no_name(net: Network) -> None:
    net.nodes.index.name = None


@breaks("The index of the nodes has the number 1 in row 0; it is named 'node' and numbers")
def nodes_numbered_from_1(net: Network) -> None:
    net.nodes.index = net.nodes.index + 1


@breaks("The index of the nodes is of the type float64; it is named 'node' and numbers")
def nodes_numbered_in_fractions(net: Network) -> None:
    net.nodes.index = net.nodes.index.astype(float)


@breaks("The index of the nodes is of the type int32; it is .* the nodes from 0, as int64")
def nodes_numbered_in_32_bits(net: Network) -> None:
    net.nodes.index = net.nodes.index.astype(np.int32)


@breaks("The index of the nodes has the number 4 in row 3; it is named 'node' and numbers")
def nodes_numbered_in_another_order(net: Network) -> None:
    numbers = np.arange(len(net.nodes))
    numbers[[3, 4]] = numbers[[4, 3]]
    net.nodes.index = pd.Index(numbers, name="node")


for column, no_place in (("x", np.nan), ("y", np.inf), ("depth", -np.inf), ("depth", np.nan)):
    breaking(
        f"a_node_whose_{column}_is_{no_place}",
        f"Node 5 has {column} {no_place}; a place is three finite numbers of mm\\.",
        in_cell("nodes", 5, column, no_place),
    )


@breaks(r"Node 2 has x nan; a place is three finite numbers of mm \(3 such nodes\)\.")
def three_nodes_without_a_place(net: Network) -> None:
    net.nodes.loc[[2, 6, 7], "x"] = np.nan


breaking(
    "a_depth_in_micrometres",
    "Node 4 has the depth 45.0; depths are mm below the inner limiting membrane, and no "
    "vessel of a retina lies outside -0.3 to 1.5 mm",
    in_cell("nodes", 4, "depth", 45.0),
)
breaking(
    "a_depth_far_above_the_retina",
    "Node 4 has the depth -0.31; depths are mm",
    in_cell("nodes", 4, "depth", -0.31),
)
breaking(
    "a_depth_just_below_the_deepest",
    "Node 23 has the depth 1.51; depths are mm",
    in_cell("nodes", 23, "depth", 1.51),
)
breaking(
    "an_infinite_pressure",
    "Node 9 has the pressure -inf; a pressure is a finite number of mmHg, or NaN",
    in_cell("nodes", 9, "pressure", -np.inf),
)
breaking(
    "a_row_of_the_node_table_below_zero",
    "Node 1 has tree_node -2; it is a row of the node table, from 0, or -1",
    in_cell("nodes", 1, "tree_node", -2),
)


@breaks("Nodes 4 and 10 are both row 11 of the node table; a node of the node table is one")
def two_nodes_that_are_one_row_of_the_node_table(net: Network) -> None:
    assert (net.ids["artery_cut_11"], net.ids["artery_11"]) == (4, 10)
    net.nodes.loc[4, "tree_node"] = 11


# ----------------------------------------------------------------------------
# the segments, row by row
# ----------------------------------------------------------------------------
@breaks(r"The segments lack \['strand'\]; format version 1 has the columns \['a', 'b'")
def segments_without_strand(net: Network) -> None:
    net.segments = net.segments.drop(columns="strand")


@breaks(r"The segments have \['unit'\], which the format does not have")
def segments_with_a_column_of_their_own(net: Network) -> None:
    net.segments["unit"] = 0


@breaks(r"The segments have their columns in the order \['b', 'a', 'radius'")
def segments_with_their_columns_in_another_order(net: Network) -> None:
    names = list(net.segments.columns)
    net.segments = net.segments[[names[1], names[0], *names[2:]]]


for column, other_type in (
    ("a", "int32"),
    ("b", "float64"),
    ("radius", "float32"),
    ("kind", "int64"),
    ("bed", "int16"),
    ("role", "uint8"),
    ("flow", "float32"),
    ("speed", "float32"),
    ("strand", "uint64"),
    ("pathway", "int32"),
    ("tree_segment", "Int64"),
):
    breaking(
        f"segments_with_{column}_as_{other_type}",
        f"Column '{column}' of the segments is of the type {other_type}; "
        f"format version 1 has it as {SEGMENT_TYPES[column]}",
        of_type("segments", column, other_type),
    )


@breaks("The index of the segments has the number 4 in row 3; the segments have no index")
def segments_with_the_numbers_of_a_larger_table(net: Network) -> None:
    net.segments = net.segments.drop(index=3)


@breaks("The index of the segments has the name 'segment'; the segments have no index of")
def segments_whose_index_has_a_name(net: Network) -> None:
    net.segments.index.name = "segment"


breaking(
    "a_segment_to_a_node_that_is_not_there",
    "Segment 2 joins the nodes 3 and 24; the network has 24 nodes, numbered from 0",
    in_cell("segments", 2, "b", 24),
)
breaking(
    "a_segment_from_a_node_below_zero",
    "Segment 2 joins the nodes -1 and 5; the network has 24 nodes",
    in_cell("segments", 2, "a", -1),
)

for no_radius in (0.0, -0.003, np.nan, np.inf):
    breaking(
        f"a_radius_of_{no_radius}",
        f"Segment 7 has the radius {no_radius}; the radius of a lumen is a finite "
        "number of mm above 0",
        in_cell("segments", 7, "radius", no_radius),
    )

breaking(
    "a_radius_in_micrometres",
    "Segment 7 has the radius 3.2; radii are mm, and no vessel of a retina has a lumen "
    "wider than 0.4 mm",
    in_cell("segments", 7, "radius", 3.2),
)
breaking(
    "a_radius_just_above_the_widest",
    "Segment 7 has the radius 0.21; radii are mm",
    in_cell("segments", 7, "radius", 0.21),
)

for no_role in (12, 13, -1, 127):
    breaking(
        f"a_role_that_the_format_does_not_have_{no_role}",
        f"Segment 6 has the role {no_role}; the roles are 0 to 11",
        in_cell("segments", 6, "role", no_role),
    )


@breaks(
    r"Segment 5 has the role 7 \(capillary of a bed\) and the kind 1; the kind of that "
    r"role is 3 \(capillary\) \(3 such segments\)\."
)
def capillaries_that_are_called_arteries(net: Network) -> None:
    net.segments.loc[net.segments["role"] == 7, "kind"] = ARTERY


@breaks(
    r"has the role 2 \(arteriole of a bed\) and the kind 2; the kind of that role is "
    r"1 \(artery\)\."
)
def an_arteriole_of_a_bed_that_is_called_a_vein(net: Network) -> None:
    net.segments.loc[net.segment(role=2), "kind"] = VEIN


@breaks(
    r"has the role 5 \(venule between beds\) and the kind 1; the kind of that role is "
    r"2 \(vein\) \(2 such segments\)\."
)
def venules_between_beds_that_are_called_arteries(net: Network) -> None:
    net.segments.loc[net.segments["role"] == 5, "kind"] = ARTERY


@breaks(
    r"has the role 0 \(kept segment of the node table\) and the kind 3; the kind of that "
    r"role is 1 \(artery\) or 2 \(vein\)\."
)
def a_kept_segment_that_is_called_a_capillary(net: Network) -> None:
    net.segments.loc[net.segment(role=0), "kind"] = CAPILLARY


@breaks(r"has the role 1 \(stem\) and the kind 3; the kind of that role is 1 \(artery\) or")
def a_stem_that_is_called_a_capillary(net: Network) -> None:
    net.segments.loc[net.segments["role"] == 1, "kind"] = CAPILLARY


@breaks(
    r"has the role 6 \(collecting venule of the deep bed\) and the bed 4; the bed of "
    r"that role is 3\."
)
def a_collecting_venule_outside_the_deep_bed(net: Network) -> None:
    net.segments.loc[net.segment(role=6), "bed"] = 4


@breaks(r"has the role 11 \(capillary between beds\) and the bed 1; .* role is 4\.")
def a_capillary_between_beds_with_the_label_of_a_bed(net: Network) -> None:
    net.segments.loc[net.segment(role=11), "bed"] = 1


@breaks(r"has the role 4 \(arteriole between beds\) and the bed 2; .* role is 4\.")
def an_arteriole_between_beds_with_the_label_of_a_bed(net: Network) -> None:
    net.segments.loc[net.segment(role=4), "bed"] = 2


@breaks(r"has the role 7 \(capillary of a bed\) and the bed 4; .* role is 1 or 2 or 3\.")
def a_capillary_of_a_bed_without_its_bed(net: Network) -> None:
    net.segments.loc[net.segment(role=7), "bed"] = 4


@breaks(r"has the role 7 \(capillary of a bed\) and the bed 0; .* role is 1 or 2 or 3\.")
def a_capillary_of_a_bed_in_the_bed_of_the_nerve_fibre_layer(net: Network) -> None:
    net.segments.loc[net.segment(role=7), "bed"] = 0


@breaks(r"has the role 3 \(venule of a bed\) and the bed 4; .* role is 0 or 1 or 2 or 3\.")
def a_venule_of_a_bed_without_its_bed(net: Network) -> None:
    net.segments.loc[net.segment(role=3), "bed"] = 4


@breaks(r"has the role 1 \(stem\) and the bed 0; the bed of that role is 1 \(2 such")
def a_drawn_vessel_outside_the_superficial_bed(net: Network) -> None:
    net.segments.loc[net.segments["role"] == 1, "bed"] = 0


@breaks(r"has the role 8 \(terminal ring\) and the bed 2; the bed of that role is 1\.")
def a_terminal_ring_outside_the_superficial_bed(net: Network) -> None:
    net.segments.loc[net.segment(role=8), "bed"] = 2


@breaks(
    r"has the role 9 \(innermost capillary of a deeper bed\) and the bed 1; the bed of "
    r"that role is 2 or 3\."
)
def an_innermost_capillary_of_the_superficial_bed(net: Network) -> None:
    net.segments.loc[net.segment(role=9), "bed"] = 1


@breaks(r"has the role 10 \(radial capillary of the nerve fibre layer\) and the bed 1; ")
def a_radial_capillary_outside_the_bed_of_the_nerve_fibre_layer(net: Network) -> None:
    net.segments.loc[net.segment(role=10), "bed"] = 1


breaking(
    "an_infinite_flow",
    "Segment 4 has the flow inf; a flow is a finite number, or NaN where it is not solved",
    in_cell("segments", 4, "flow", np.inf),
)
breaking(
    "an_infinite_speed",
    "Segment 4 has the speed -inf; a speed is a finite number, or NaN",
    in_cell("segments", 4, "speed", -np.inf),
)
breaking(
    "a_speed_that_is_missing_where_the_flow_is_solved",
    r"Segment 4 has the speed nan with the flow -8e-05 and the radius 0.0031; the speed "
    r"is the mean over the lumen, abs\(flow\) / \(pi radius\^2\), here 2.6\d*, and NaN",
    in_cell("segments", 4, "speed", np.nan),
)
breaking(
    "a_speed_where_the_flow_is_not_solved",
    "Segment 1 has the speed 0.0 with the flow nan",
    in_cell("segments", 1, "speed", 0.0),
)


@breaks(
    "Segment 4 has the speed 2.6.* with the flow .*; the speed is the mean over the lumen"
)
def a_speed_that_the_flow_does_not_give(net: Network) -> None:
    net.segments.loc[4, "speed"] *= 1.0 + 1e-6


@breaks("Segment 4 has the speed -2.6.* with the flow")
def a_speed_with_a_direction(net: Network) -> None:
    net.segments.loc[4, "speed"] *= -1.0


breaking(
    "a_lumen_so_thin_that_its_area_is_nothing",
    r"Segment 4 has the speed 2.6\d* with the flow -8e-05 and the radius 1e-170; the speed "
    r"is the mean over the lumen, abs\(flow\) / \(pi radius\^2\), here inf",
    in_cell("segments", 4, "radius", 1e-170),
)


@breaks(
    r"Segment 0 has the role 0 \(kept segment of the node table\) and the strand 5; a piece "
    r"that is not of the node table has a strand from 0 up, every other piece -1\."
)
def a_drawn_vessel_with_a_strand(net: Network) -> None:
    net.segments.loc[net.segment(role=0), "strand"] = 5


@breaks(r"has the role 1 \(stem\) and the strand 5; a piece that is not of the node table")
def a_stem_with_a_strand(net: Network) -> None:
    net.segments.loc[net.segment(role=1), "strand"] = 5


@breaks(r"has the role 7 \(capillary of a bed\) and the strand -1; a piece that is not")
def a_capillary_without_a_strand(net: Network) -> None:
    net.segments.loc[net.segment(role=7), "strand"] = -1


@breaks(r"has the role 3 \(venule of a bed\) and the strand -7; a piece that is not")
def a_strand_below_zero(net: Network) -> None:
    net.segments.loc[net.segment(role=3), "strand"] = -7


@breaks(
    r"has the role 0 \(kept segment of the node table\) and the pathway 111; a piece of "
    r"the roles 1 to 6 has the name of its pathway, from 0 up, or -1 where it belongs to "
    r"none, and every other piece -1 \(8 such segments\)\."
)
def kept_segments_with_a_pathway(net: Network) -> None:
    net.segments.loc[net.segments["role"] == 0, "pathway"] = 111


for role_without_pathway in (0, 7, 8, 9, 10, 11):
    for number, no_pathway in enumerate((0, 111, -2)):

        def with_a_pathway(
            net: Network, role: int = role_without_pathway, pathway: int = no_pathway
        ) -> None:
            net.segments.loc[net.segment(role=role), "pathway"] = pathway

        breaking(
            f"the_role_{role_without_pathway}_with_the_pathway_{number}",
            f"has the role {role_without_pathway} \\({ROLES[role_without_pathway]}\\) "
            f"and the pathway {no_pathway}; a piece of the roles 1 to 6 has the name of "
            "its pathway, from 0 up, or -1 where it belongs to none, and every other "
            "piece -1",
            with_a_pathway,
        )

for role_with_pathway in PATHWAY_ROLES:
    for no_pathway in (-2, -111):

        def with_no_name(
            net: Network, role: int = role_with_pathway, pathway: int = no_pathway
        ) -> None:
            net.segments.loc[net.segments["role"] == role, "pathway"] = pathway

        breaking(
            f"the_role_{role_with_pathway}_with_the_pathway_{-no_pathway}_below_zero",
            f"has the role {role_with_pathway} \\({ROLES[role_with_pathway]}\\) and "
            f"the pathway {no_pathway}; a piece of the roles 1 to 6 has the name of its "
            "pathway, from 0 up, or -1",
            with_no_name,
        )


@breaks(
    r"has the role 0 \(kept segment of the node table\) and the tree_segment -1; a piece "
    r"of the node table has a tree_segment from 0 up, every other piece -1\."
)
def a_drawn_vessel_without_its_row(net: Network) -> None:
    net.segments.loc[net.segment(role=0), "tree_segment"] = -1


@breaks(r"has the role 1 \(stem\) and the tree_segment -1; a piece of the node table has")
def a_stem_without_its_row(net: Network) -> None:
    net.segments.loc[net.segment(role=1), "tree_segment"] = -1


@breaks(
    r"has the role 4 \(arteriole between beds\) and the tree_segment 12; a piece of the node"
)
def a_vessel_that_is_not_drawn_with_a_row(net: Network) -> None:
    net.segments.loc[net.segment(role=4), "tree_segment"] = 12


# ----------------------------------------------------------------------------
# the network as a whole
# ----------------------------------------------------------------------------
@breaks("Segment 5 joins the nodes 6 and 6, which lie at one place; a piece has a length")
def a_piece_from_a_node_to_itself(net: Network) -> None:
    row = net.segment(role=7)
    net.segments.loc[row, "b"] = net.segments.loc[row, "a"]


@breaks("Segment 13 joins the nodes 12 and 13, which lie at one place; a piece has a length")
def a_piece_between_two_nodes_at_one_place(net: Network) -> None:
    net.nodes.loc[net.ids["d1"], "depth"] = net.nodes.loc[net.ids["i1"], "depth"]


@breaks("Segments 3 and 4 both join the nodes 4 and 10; a piece is written once")
def a_piece_that_is_written_twice(net: Network) -> None:
    rows = [0, 1, 2, 3, 3, *range(4, len(net.segments))]
    net.segments = net.segments.iloc[rows].reset_index(drop=True)


@breaks("Segments 7 and 9 both join the nodes 8 and 9; a piece is written once")
def a_capillary_along_a_piece_of_the_node_table(net: Network) -> None:
    # the piece of the twig runs from its higher node to its lower one, the capillary
    # between the same two nodes the other way
    twig = net.segments.iloc[[net.piece("twig_cut", "twig_13")]]
    capillary = twig.assign(
        a=twig["b"],
        b=twig["a"],
        role=7,
        kind=CAPILLARY,
        strand=9,
        pathway=-1,
        tree_segment=-1,
    )
    table = pd.concat([net.segments, capillary.astype(SEGMENT_TYPES)])
    net.segments = table.sort_values(["a", "b"]).reset_index(drop=True)


@breaks("Node 24 is the end of no segment; a node is in the files when a piece uses it")
def a_node_without_a_piece(net: Network) -> None:
    last = pd.DataFrame(
        {"x": [0.13], "y": [0.0], "depth": [0.03], "pressure": [np.nan], "tree_node": [-1]}
    )
    net.nodes = pd.concat([net.nodes, last], ignore_index=True).rename_axis("node")


@breaks(
    r"Node 4 at \(-0.061, 0.05, 0.03\) stands after node 3 at \(-0.06, 0.02, 0.015\); nodes "
    "stand in the order of x, y and depth rounded to 1 nm"
)
def a_node_before_its_place(net: Network) -> None:
    net.nodes.loc[4, "x"] = -0.061


@breaks("Node 10 at .* stands after node 9 at .*; nodes stand in the order of x, y and depth")
def two_nodes_in_the_order_of_x_and_not_of_x_to_the_nanometre(net: Network) -> None:
    # 0.3 nm apart in x, which is one place in x, and then the higher y comes first
    assert net.ids["twig_cut"] + 1 == net.ids["artery_11"] == 10
    net.nodes.loc[9, ["x", "y"]] = [-3e-7, 0.06]


@breaks(
    "Node 12 at .* stands after node 11 at .*; nodes stand in the order of x, y and depth"
)
def two_nodes_at_one_x_and_y_with_the_deeper_one_first(net: Network) -> None:
    net.nodes.loc[net.ids["s1"], "depth"] = 0.11


@breaks(
    r"Segment 5 of the role 7 \(capillary of a bed\) runs from node 11 to node 6; a piece "
    "that is not of the node table has a < b"
)
def a_capillary_from_its_higher_node_to_its_lower(net: Network) -> None:
    row = net.segment(role=7)
    net.segments.loc[row, ["a", "b"]] = net.segments.loc[row, ["b", "a"]].to_numpy()
    net.segments.loc[row, "flow"] *= -1


@breaks(
    r"Segment 6 lies on the segment of row 21 of the node table and runs from node 0 "
    r"\(tree_node 21\) to node 7 \(tree_node -1\); a piece of the node table runs from "
    "the side of the parent to the side of its row, so its a is never that row and its b "
    "no other row"
)
def a_piece_of_the_node_table_from_its_row_toward_the_parent(net: Network) -> None:
    row = net.piece("vein_cut", "vein_21")
    net.segments.loc[row, ["a", "b"]] = net.segments.loc[row, ["b", "a"]].to_numpy()


@breaks(
    r"Segment 3 lies on the segment of row 12 of the node table and runs from node 4 "
    r"\(tree_node -1\) to node 10 \(tree_node 11\); a piece of the node table runs"
)
def a_piece_of_the_node_table_that_ends_at_another_row(net: Network) -> None:
    # the two pieces that lead to row 11 are given to row 12: the second of them then
    # ends at a row that is not its own
    net.segments.loc[net.segments["tree_segment"] == 11, "tree_segment"] = 12


@breaks(
    r"Segment 6 \(nodes 6 and 11\) stands after segment 5 \(nodes 7 and 0\); segments stand "
    r"in the order of \(a, b\)"
)
def segments_in_another_order(net: Network) -> None:
    rows = np.arange(len(net.segments))
    rows[[5, 6]] = rows[[6, 5]]
    net.segments = net.segments.iloc[rows].reset_index(drop=True)


@breaks(
    r"Segment 12 \(nodes 11 and 12\) stands after segment 11 \(nodes 11 and 16\); segments "
    r"stand in the order of \(a, b\)"
)
def two_segments_from_one_node_in_another_order(net: Network) -> None:
    rows = np.arange(len(net.segments))
    rows[[11, 12]] = rows[[12, 11]]
    net.segments = net.segments.iloc[rows].reset_index(drop=True)


breaking(
    "a_field_smaller_than_its_network",
    "Segment 24 has its middle at x = 0.10\\d*, outside field and margin, which reach "
    "from -0.1 to 0.1; a piece is in the files when its middle, rounded to 1 nm, lies in",
    described(0.1, "field", "side"),
)


@breaks("has its middle at y = -0.08, outside field and margin, which reach from -0.05")
def a_field_beside_its_network(net: Network) -> None:
    net.meta["field"]["centre"] = [0.0, 0.1]
    net.layer_grid["y"] = net.layer_grid["y"] + 0.1


breaking(
    "a_piece_with_its_middle_a_nanometre_outside",
    "Segment 24 has its middle at x = 0.10\\d*, outside field and margin",
    described(2 * (FARTHEST_MIDDLE - 1e-6 - 0.05), "field", "side"),
)
breaking(
    "a_node_so_far_away_that_its_nanometres_are_no_number",
    "Segment 20 has its middle at x = 5e\\+304, outside field and margin",
    in_cell("nodes", 23, "x", 1e305),
)


@breaks(
    "Segments 10 and 20 lie on the segment of row 12 of the node table and have the "
    "kind 1 and 2; the pieces of one row have one kind"
)
def a_row_of_the_node_table_that_is_artery_and_vein(net: Network) -> None:
    net.segments.loc[net.piece("artery_cut_12", "artery_12"), "kind"] = VEIN


@breaks(
    "Segments 10 and 20 lie on the segment of row 12 of the node table and have the "
    "role 0 and 1; the pieces of one row have one role"
)
def a_row_of_the_node_table_that_is_kept_segment_and_stem(net: Network) -> None:
    net.segments.loc[net.piece("artery_cut_12", "artery_12"), "role"] = 1


@breaks(
    "Segments 8 and 9 lie on the segment of row 13 of the node table and have the "
    "pathway -1 and 111; the pieces of one row have one pathway"
)
def a_stem_that_is_on_a_twig_in_one_piece_and_not_in_the_next(net: Network) -> None:
    net.segments.loc[net.piece("twig_cut", "twig_13"), "pathway"] = -1


@breaks(
    "Segments 8 and 9 lie on the segment of row 13 of the node table and have the "
    "pathway 112 and 111; the pieces of one row have one pathway"
)
def a_row_of_the_node_table_in_two_pathways(net: Network) -> None:
    net.segments.loc[net.piece("twig_cut", "twig_13"), "pathway"] = 112


breaking(
    "a_ring_without_the_label_of_its_zone",
    "The segments hold pieces of the terminal ring and 'outline_mm' of the avascular "
    "zone is None",
    described(None, "avascular_zone", "outline_mm"),
)


# ----------------------------------------------------------------------------
# the layer grid
# ----------------------------------------------------------------------------
@breaks("A layer grid is a dict of arrays; this one is of the type list")
def a_layer_grid_that_is_a_list(net: Network) -> None:
    net.layer_grid = list(net.layer_grid.values())


for missing in ("x", "y", *SURFACES):

    def without_an_array(net: Network, name: str = missing) -> None:
        del net.layer_grid[name]

    breaking(
        f"a_layer_grid_without_{missing}",
        f"The layer grid lacks \\['{missing}'\\]; format version 1 has the arrays",
        without_an_array,
    )


@breaks(r"The layer grid has \['lowered'\], which the format does not have")
def a_layer_grid_with_an_array_of_its_own(net: Network) -> None:
    net.layer_grid["lowered"] = np.zeros_like(net.layer_grid["z_ilm"])


@breaks(r"The layer grid lacks \['z_bm'\] and has \['z_bruch'\], which the format does not")
def a_surface_by_another_name(net: Network) -> None:
    net.layer_grid["z_bruch"] = net.layer_grid.pop("z_bm")


@breaks(
    r"'x' of the layer grid is an array of the type float32 and the shape \(18,\); it is "
    "an array of the type float64 with one axis and two values or more"
)
def grid_coordinates_of_32_bits(net: Network) -> None:
    net.layer_grid["x"] = net.layer_grid["x"].astype(np.float32)


@breaks(r"'y' of the layer grid is an array of the type float64 and the shape \(16, 18\)")
def grid_coordinates_at_every_point(net: Network) -> None:
    net.layer_grid["y"] = np.repeat(net.layer_grid["y"][:, None], 18, axis=1)


@breaks("'x' of the layer grid is of the type list; it is an array of the type float64")
def grid_coordinates_that_are_a_list(net: Network) -> None:
    net.layer_grid["x"] = net.layer_grid["x"].tolist()


@breaks(
    r"'x' of the layer grid has steps from 0.02\d* to 0.02\d*; the grid has a step of 0.02"
)
def a_grid_of_25_micrometres(net: Network) -> None:
    net.layer_grid["x"] = -0.2 + 0.025 * np.arange(18)


@breaks(r"'y' of the layer grid has steps from -0.02\d* to -0.0\d*; the grid has a step")
def a_grid_from_superior_to_inferior(net: Network) -> None:
    net.layer_grid["y"] = net.layer_grid["y"][::-1].copy()


@breaks(r"'y' of the layer grid has steps from 0.0\d* to 0.0\d*; the grid has a step of 0.02")
def a_grid_with_a_gap(net: Network) -> None:
    net.layer_grid["y"][8:] += 0.02


@breaks(r"'x' of the layer grid has steps from 0.0199998\d* to 0.0200001\d*; the grid has")
def a_grid_with_a_point_a_tenth_of_a_nanometre_off(net: Network) -> None:
    net.layer_grid["x"][5] += 1e-7


@breaks("'x' of the layer grid has steps from nan to nan")
def a_grid_coordinate_that_is_no_number(net: Network) -> None:
    net.layer_grid["x"][5] = np.nan


@breaks("'y' of the layer grid has steps from nan to nan")
def a_grid_that_ends_nowhere(net: Network) -> None:
    net.layer_grid["y"][-2:] = np.inf


@breaks(
    r"'x' of the layer grid reaches from -0.13\d* to 0.21\d*; the grid covers field and "
    r"margin, which reach from -0.15\d* to 0.15"
)
def a_grid_that_begins_inside_the_field(net: Network) -> None:
    net.layer_grid["x"] = net.layer_grid["x"] + 0.04


@breaks(r"'y' of the layer grid reaches from -0.15\d* to 0.13\d*; the grid covers field")
def a_grid_that_ends_inside_the_field(net: Network) -> None:
    net.layer_grid["y"] = net.layer_grid["y"][:-1]
    for name in SURFACES:
        net.layer_grid[name] = net.layer_grid[name][:-1]


@breaks(
    r"'z_ipl_inl' of the layer grid is an array of the type float64 and the shape "
    r"\(16, 18\); it is an array of the type float32"
)
def a_surface_of_64_bits(net: Network) -> None:
    net.layer_grid["z_ipl_inl"] = net.layer_grid["z_ipl_inl"].astype(np.float64)


@breaks(
    r"'z_ilm' of the layer grid is an array of the type float32 and the shape \(18, 16\); "
    r"it is an array of the type float32 and the shape \(16, 18\): one value for every y"
)
def surfaces_with_x_before_y(net: Network) -> None:
    for name in SURFACES:
        net.layer_grid[name] = net.layer_grid[name].T.copy()


@breaks("'z_elm' of the layer grid is not finite at 2 of the grid points")
def a_surface_with_holes(net: Network) -> None:
    net.layer_grid["z_elm"][3, 4:6] = np.nan


@breaks(r"'z_ilm' of the layer grid reaches 0.001\d*; the inner surface lies at")
def an_inner_surface_below_the_layer_model(net: Network) -> None:
    net.layer_grid["z_ilm"][2, 2] = 0.001


@breaks(r"'z_nfl_gcl' of the layer grid reaches -0.002\d*; the borders of the layers lie at")
def a_border_above_the_layer_model(net: Network) -> None:
    assert net.layer_grid["z_ilm"][7, 4] < -0.002
    net.layer_grid["z_nfl_gcl"][7, 4] = -0.002


for inner_surface, outer_surface in zip(SURFACES[1:-1], SURFACES[2:]):

    def of_negative_thickness(
        net: Network, upper: str = inner_surface, lower: str = outer_surface
    ) -> None:
        net.layer_grid[lower][6, 6] = net.layer_grid[upper][6, 6] - np.float32(0.001)

    breaking(
        f"a_layer_of_negative_thickness_above_{outer_surface}",
        f"'{outer_surface}' of the layer grid lies above '{inner_surface}' at 1 of the "
        "grid points; the surfaces are in this order from the inside",
        of_negative_thickness,
    )


@breaks(
    "'z_rpe' of the layer grid lies above 'z_ez' at 288 of the grid points; the surfaces "
    r"are in this order from the inside: \['z_ilm', 'z_nfl_gcl'"
)
def two_surfaces_in_each_other_s_place(net: Network) -> None:
    grid = net.layer_grid
    grid["z_ez"], grid["z_rpe"] = grid["z_rpe"], grid["z_ez"]


@pytest.mark.parametrize("change, message", BROKEN)
def test_what_breaks_a_rule_is_refused_by_name(change: Change, message: str) -> None:
    net = hand_made()
    change(net)
    with pytest.raises(ValueError, match=message):
        interchange.validate(*net.parts())


def test_a_layer_grid_is_judged_only_where_one_is_given() -> None:
    net = hand_made()
    del net.layer_grid["z_bm"]
    interchange.validate(net.nodes, net.segments, net.meta)
    with pytest.raises(ValueError, match="The layer grid lacks"):
        interchange.validate(net.nodes, net.segments, net.meta, net.layer_grid)


@pytest.mark.parametrize("report", ["ignore", "warn", "raise"])
def test_a_refusal_does_not_depend_on_how_numpy_reports_errors(report: str) -> None:
    """Numbers that overflow, underflow or are no numbers while they are checked are
    refused in words, in a simulation as anywhere else, and numpy is left as it was."""
    changes: List[Tuple[Change, str]] = [
        (in_cell("nodes", 23, "x", 1e305), "has its middle at x = 5e\\+304, outside field"),
        (in_cell("segments", 4, "radius", 1e-170), "the mean over the lumen, .* here inf"),
        (
            in_cell("segments", 4, "flow", 5e-324),
            "the mean over the lumen, .* here 1.6\\d*e-319",
        ),
        (in_cell("nodes", 5, "y", np.nan), "Node 5 has y nan"),
        (in_cell("segments", 7, "radius", np.nan), "Segment 7 has the radius nan"),
        (a_grid_that_ends_nowhere, "'y' of the layer grid has steps from nan to nan"),
        (a_surface_with_holes, "'z_elm' of the layer grid is not finite"),
    ]
    with np.errstate(all=report), warnings.catch_warnings():
        warnings.simplefilter("error")
        before = np.geterr()
        for change, message in changes:
            net = hand_made()
            change(net)
            with pytest.raises(ValueError, match=message):
                interchange.validate(*net.parts())
        interchange.validate(*hand_made().parts())
        assert np.geterr() == before


################################
# What keeps the rules is kept #
################################

KEPT: List[Any] = []


def keeps(change: Change) -> Change:
    """Register a change of the hand-made network that breaks no rule."""
    KEPT.append(pytest.param(change, id=change.__name__))
    return change


@keeps
def entries_of_the_maker_s_own(net: Network) -> None:
    net.meta["what"] = "a network made by hand"
    net.meta["field"]["name"] = "fovea"
    net.meta["anat"]["cup_center"] = [4.6, 0.5]
    net.meta["pathways"][0]["note"] = None
    net.meta["flow"]["solver"] = "one sparse direct solve"
    net.meta["flow"]["roots"][0]["note"] = None


@keeps
def a_description_of_a_flow_that_was_not_solved(net: Network) -> None:
    # it says so, and needs nothing of what the description of a solve has
    net.meta["flow"] = {"solved": False, "note": "not solved"}


@keeps
def a_solved_flow_without_a_root(net: Network) -> None:
    net.meta["flow"]["roots"] = []


@keeps
def an_eye_of_whole_caliber_traits_and_of_no_other_trait(net: Network) -> None:
    net.meta["anat"]["eye"] = {"caliber": 1, "vein_to_artery": 2}


@keeps
def a_vessel_that_rises_above_the_layer_model(net: Network) -> None:
    net.nodes.loc[net.ids["artery_10"], "depth"] = -0.004


@keeps
def vessels_at_the_limits_of_a_retina(net: Network) -> None:
    # as high and as deep as a vessel of a retina can lie, and as wide as one can be
    net.nodes.loc[net.ids["artery_10"], "depth"] = -0.3
    net.nodes.loc[net.ids["artery_12"], "depth"] = 1.5
    widest = net.segment(role=0)
    net.segments.loc[widest, "radius"] = 0.2
    net.segments.loc[widest, "speed"] = abs(net.segments.loc[widest, "flow"]) / (
        np.pi * 0.2**2
    )


@keeps
def a_network_without_a_solved_flow(net: Network) -> None:
    net.nodes["pressure"] = np.nan
    net.segments["flow"] = np.nan
    net.segments["speed"] = np.nan


@keeps
def blood_that_stands_still(net: Network) -> None:
    net.segments["flow"] = np.where(net.segments["flow"] > 0, 0.0, -0.0)
    net.segments["speed"] = 0.0


@keeps
def a_piece_with_its_middle_on_the_edge_of_the_square(net: Network) -> None:
    net.meta["field"]["side"] = 2 * (FARTHEST_MIDDLE - net.meta["field"]["margin"])


@keeps
def a_piece_with_its_middle_less_than_half_a_nanometre_outside(net: Network) -> None:
    net.meta["field"]["side"] = 2 * (FARTHEST_MIDDLE - 4e-7 - net.meta["field"]["margin"])


@keeps
def two_nodes_in_the_order_of_x_to_the_nanometre_and_not_of_x(net: Network) -> None:
    # 0.3 nm further in x than the node after it, which is the same x, and lower in y
    assert net.ids["vein_cut"] + 1 == net.ids["twig_13"]
    net.nodes.loc[net.ids["vein_cut"], "x"] = 3e-7


@keeps
def a_grid_that_ends_where_field_and_margin_end(net: Network) -> None:
    net.layer_grid["x"] = net.layer_grid["x"][1:-1]
    for name in SURFACES:
        net.layer_grid[name] = net.layer_grid[name][:, 1:-1]


@keeps
def a_grid_that_reaches_far_beyond_the_field(net: Network) -> None:
    net.layer_grid["y"] = -0.25 + 0.02 * np.arange(26)
    for name in SURFACES:
        net.layer_grid[name] = np.pad(net.layer_grid[name], ((5, 5), (0, 0)), mode="edge")


@keeps
def a_field_without_the_ring_and_without_its_label(net: Network) -> None:
    net.segments.loc[net.segments["role"] == RING_ROLE, "role"] = 7
    net.meta["avascular_zone"]["outline_mm"] = None


@keeps
def a_ring_that_lies_beyond_the_margin(net: Network) -> None:
    # the network was built as far as the ring, so it has the label, and holds no piece
    net.segments.loc[net.segments["role"] == RING_ROLE, "role"] = 7


for role_with_pathway in PATHWAY_ROLES:

    def without_a_pathway(net: Network, role: int = role_with_pathway) -> None:
        net.segments.loc[net.segments["role"] == role, "pathway"] = -1

    KEPT.append(
        pytest.param(without_a_pathway, id=f"the_role_{role_with_pathway}_without_a_pathway")
    )


@keeps
def nothing_that_belongs_to_a_pathway(net: Network) -> None:
    # every stem above the fork of a stem, every vessel grown wide or tying a bare end
    net.segments["pathway"] = -1
    net.meta["pathways"], net.meta["collecting_venules"] = [], []


@keeps
def a_stem_in_three_pieces_on_one_segment_of_the_node_table(net: Network) -> None:
    # the stem on the twig ends inside the segment of row 13: its last node is no row of
    # the node table, and neither are its two inner nodes
    net.nodes.loc[net.ids["twig_13"], "tree_node"] = -1
    first = net.piece("artery_11", "twig_cut")
    assert net.nodes.loc[net.ids["twig_cut"], "tree_node"] == -1
    assert net.segments.loc[first, ["role", "tree_segment"]].tolist() == [1, 13]
    rows = net.segments["tree_segment"] == 13
    assert rows.sum() == 2 and (net.segments.loc[rows, "role"] == 1).all()
    # a third piece of the stem, between two points of the segment
    between = (0.0, 0.02, 0.030)
    nodes = net.nodes.copy()
    nodes.loc[len(nodes)] = [*between, 50.0, -1]
    order = np.lexsort(
        (
            np.round(nodes["depth"], 6),
            np.round(nodes["y"], 6),
            np.round(nodes["x"], 6),
        )
    )
    new = np.empty(len(order), dtype=np.int64)
    new[order] = np.arange(len(order))
    old_cut, old_end, added = net.ids["twig_cut"], net.ids["twig_13"], len(nodes) - 1
    segments = net.segments.copy()
    lower = net.piece("twig_cut", "twig_13")
    third = segments.loc[[lower]].assign(a=added, b=old_end)
    segments.loc[lower, "b"] = added
    segments = pd.concat([segments, third], ignore_index=True)
    segments["a"], segments["b"] = new[segments["a"]], new[segments["b"]]
    net.nodes = (
        nodes.iloc[order]
        .reset_index(drop=True)
        .rename_axis("node")
        .astype({"tree_node": np.int64})
    )
    net.segments = (
        segments.sort_values(["a", "b"]).reset_index(drop=True).astype(SEGMENT_TYPES)
    )
    net.ids = {name: int(new[old]) for name, old in net.ids.items()}
    on_the_segment = net.segments[net.segments["tree_segment"] == 13]
    assert len(on_the_segment) == 3 and (on_the_segment["role"] == 1).all()
    ends = set(on_the_segment["a"]) | set(on_the_segment["b"])
    assert (net.nodes.loc[sorted(ends), "tree_node"] == [-1, -1, -1, 11]).all()


@keeps
def the_rule_by_which_the_drawn_vessels_were_taken(net: Network) -> None:
    net.meta["drawn"] = {
        "rule": "stems",
        "rows_of_the_node_table": 14,
        "rows_kept": 5,
        "stems": 1,
        "rows_of_stems": 1,
    }


@keeps
def an_outline_that_vessels_moved(net: Network) -> None:
    net.meta["avascular_zone"]["moved_by_vessels"] = {"share": 0.1, "largest_mm": 0.02}


@keeps
def an_arteriole_and_a_venule_of_the_bed_of_the_nerve_fibre_layer(net: Network) -> None:
    # the ties of a radial capillary to a drawn vessel carry the label of its bed
    net.segments.loc[net.segment(role=2), "bed"] = 0
    net.segments.loc[net.segment(role=3), ["bed", "pathway"]] = [0, -1]


@keeps
def a_seed_of_forty_digits(net: Network) -> None:
    net.meta["seed"] = 10**40 + 7


@keeps
def the_seed_the_row_and_the_names_0(net: Network) -> None:
    net.meta["seed"] = 0
    net.nodes.loc[net.ids["twig_13"], "tree_node"] = 0
    net.segments.loc[net.segments["tree_segment"] == 13, "tree_segment"] = 0
    net.segments.loc[net.segments["pathway"] == 111, "pathway"] = 0
    net.segments.loc[net.segments["strand"] == 301, "strand"] = 0


@keeps
def a_field_without_a_margin(net: Network) -> None:
    net.meta["field"].update(side=0.3, margin=0.0, built_beyond=0.0)


@keeps
def a_label_of_three_points(net: Network) -> None:
    del net.meta["avascular_zone"]["outline_mm"][3:]


@keeps
def a_speed_from_the_same_numbers_in_another_order(net: Network) -> None:
    radius, flow = net.segments["radius"].to_numpy(), net.segments["flow"].to_numpy()
    net.segments["speed"] = np.abs(flow) / radius / np.pi / radius
    assert (net.segments["speed"] != np.abs(flow) / (np.pi * radius**2)).sum() > 3


@keeps
def layers_without_thickness(net: Network) -> None:
    # at the centre of the fovea the inner layers are not there
    grid = net.layer_grid
    for name in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl"):
        grid[name][7:9, 8:10] = 0.0
    assert (grid["z_ilm"][7:9, 8:10] == 0).all()


@keeps
def a_field_given_in_whole_numbers(net: Network) -> None:
    net.meta["field"].update(centre=[0, 0], built_beyond=1, to_fine_edge=-1)


@keeps
def tables_numbered_by_numbers_and_not_by_a_range(net: Network) -> None:
    net.nodes.index = pd.Index(np.arange(len(net.nodes)), dtype=np.int64, name="node")
    net.segments.index = pd.Index(np.arange(len(net.segments)), dtype=np.int64)
    assert not isinstance(net.nodes.index, pd.RangeIndex)


@pytest.mark.parametrize("change", KEPT)
def test_what_keeps_the_rules_is_a_network(change: Change, tmp_path: Path) -> None:
    net = hand_made()
    change(net)
    interchange.validate(*net.parts())
    interchange.save(tmp_path / "kept", *net.parts())
    nodes, segments, meta, layer_grid = interchange.load(tmp_path / "kept")
    assert_same_table(net.nodes, nodes)
    assert_same_table(net.segments, segments)
    assert_same_grid(net.layer_grid, layer_grid)
    assert meta == net.meta


def test_a_field_without_a_vessel_is_a_network(tmp_path: Path) -> None:
    net = hand_made()
    net.nodes, net.segments = net.nodes.iloc[:0], net.segments.iloc[:0]
    interchange.validate(*net.parts())
    interchange.save(tmp_path / "empty", *net.parts())
    nodes, segments, meta, layer_grid = interchange.load(tmp_path / "empty")
    assert len(nodes) == len(segments) == 0
    assert_same_table(net.nodes, nodes)
    assert_same_table(net.segments, segments)
    assert_same_grid(net.layer_grid, layer_grid)
    assert meta == net.meta


#########
# Files #
#########


def test_what_is_saved_comes_back_bit_for_bit(tmp_path: Path) -> None:
    net = hand_made()
    # numbers that a writer may change without a word: the NaN that a division of 0 by 0
    # gives, which has its sign set, and one that carries a number of its own; a zero
    # with a sign; the smallest number above zero; the largest whole number
    n1, n2 = net.ids["n1"], net.ids["n2"]
    net.nodes["pressure"] = with_bits(net.nodes["pressure"], n1, 0xFFF8000000000000)
    net.nodes["pressure"] = with_bits(net.nodes["pressure"], n2, 0x7FF8000000000123)
    not_solved = net.segment(role=10)
    net.segments["flow"] = with_bits(net.segments["flow"], not_solved, 0xFFF8000000000000)
    net.segments["speed"] = with_bits(net.segments["speed"], not_solved, 0x7FF80000DEADBEEF)
    still, slow = net.segment(role=8), net.segment(role=11)
    net.segments.loc[still, ["flow", "speed"]] = [-0.0, 0.0]
    with np.errstate(under="ignore"):
        slowest = 5e-324 / (np.pi * net.segments.loc[slow, "radius"] ** 2)
    net.segments.loc[slow, ["flow", "speed"]] = [5e-324, slowest]
    net.segments.loc[net.segment(role=7), "strand"] = 2**63 - 1
    net.segments.loc[net.segment(role=2), "pathway"] = 2**63 - 1
    net.nodes.loc[net.ids["vein_21"], "depth"] = -0.0
    net.meta["seed"] = 2**70 + 1
    net.meta["traits"].update(
        tenth=0.1, sum=0.1 + 0.2, least=5e-324, most=1.7976931348623157e308
    )
    net.meta["provenance"]["note"] = 'lumen in µm, "quoted", and a line\nbreak'
    assert np.signbit(net.nodes["pressure"].to_numpy()[n1])
    assert net.nodes["pressure"].isna().sum() == 2 and net.segments["flow"].isna().sum() == 1
    interchange.validate(*net.parts())

    prefix = tmp_path / "networks" / "of_eye_11" / "fovea"
    assert interchange.save(prefix, *net.parts()) is None
    nodes, segments, meta, layer_grid = interchange.load(prefix)

    assert_same_table(net.nodes, nodes)
    assert_same_table(net.segments, segments)
    assert_same_grid(net.layer_grid, layer_grid)
    assert list(layer_grid) == ["x", "y", *SURFACES]
    assert meta == net.meta
    # with every key in its place and every number as it was written
    assert json.dumps(meta) == json.dumps(net.meta)
    # and once more, from what was read
    interchange.save(tmp_path / "again", nodes, segments, meta, layer_grid)
    for name, path in files_of(tmp_path / "again").items():
        assert path.read_bytes() == files_of(prefix)[name].read_bytes(), name


def random_network(count: int, seed: int) -> Network:
    """Capillaries between points thrown into the hand-made field, with flows of which a
    third is not solved, in NaNs of several kinds."""
    rng = np.random.default_rng(seed)
    place = rng.uniform([-0.149, -0.149, 0.01], [0.149, 0.149, 0.15], (count, 3))
    to_the_nanometre = np.round(place, 6)
    place = place[
        np.lexsort((to_the_nanometre[:, 2], to_the_nanometre[:, 1], to_the_nanometre[:, 0]))
    ]
    not_solved = np.array(
        [0x7FF8000000000000, 0xFFF8000000000000, 0x7FF8000000000001, 0x7FFFFFFFFFFFFFFF],
        dtype=np.uint64,
    )
    pressure = rng.normal(40.0, 5.0, count)
    unknown = rng.random(count) < 0.3
    pressure.view(np.uint64)[unknown] = rng.choice(not_solved, int(unknown.sum()))
    nodes = pd.DataFrame(
        {
            "x": place[:, 0],
            "y": place[:, 1],
            "depth": place[:, 2],
            "pressure": pressure,
            "tree_node": np.full(count, -1, dtype=np.int64),
        }
    )
    nodes.index.name = "node"
    near, far = np.arange(count - 1), np.arange(0, count - 9, 4)
    a, b = np.concatenate([near, far]), np.concatenate([near + 1, far + 9])
    order = np.lexsort((b, a))
    a, b = a[order], b[order]
    radius = rng.uniform(0.002, 0.005, len(a))
    flow = rng.normal(0.0, 1e-4, len(a))
    unknown = rng.random(len(a)) < 0.3
    flow.view(np.uint64)[unknown] = rng.choice(not_solved, int(unknown.sum()))
    segments = pd.DataFrame(
        {
            "a": a,
            "b": b,
            "radius": radius,
            "kind": np.full(len(a), CAPILLARY, dtype=np.int8),
            "bed": rng.integers(1, 4, len(a)).astype(np.int8),
            "role": np.full(len(a), 7, dtype=np.int8),
            "flow": flow,
            "speed": np.abs(flow) / (np.pi * radius**2),
            "strand": rng.integers(0, 2**63 - 1, len(a), dtype=np.int64),
            "pathway": np.full(len(a), -1, dtype=np.int64),
            "tree_segment": np.full(len(a), -1, dtype=np.int64),
        }
    )
    return Network(nodes, segments, description(), layers(), {})


def test_a_large_network_comes_back_bit_for_bit(tmp_path: Path) -> None:
    net = random_network(30_000, seed=5)
    pressure = net.nodes["pressure"].to_numpy()
    assert len(set(pressure[np.isnan(pressure)].view(np.uint64).tolist())) == 4
    interchange.save(tmp_path / "large", *net.parts())
    nodes, segments, meta, layer_grid = interchange.load(tmp_path / "large")
    assert_same_table(net.nodes, nodes)
    assert_same_table(net.segments, segments)
    assert_same_grid(net.layer_grid, layer_grid)
    assert meta == net.meta
    pd.testing.assert_frame_equal(nodes, net.nodes, check_exact=True)
    pd.testing.assert_frame_equal(segments, net.segments, check_exact=True)


def test_a_network_is_four_files_that_hold_the_tables_and_nothing_else(
    tmp_path: Path,
) -> None:
    net = hand_made()
    # a name with a point in it, given as text
    prefix = tmp_path / "57_disc4.5"
    interchange.save(str(prefix), *net.parts())
    files = files_of(prefix)
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(
        ["57_disc4.5_nodes.parquet", "57_disc4.5_segments.parquet"]
        + ["57_disc4.5_layers.npz", "57_disc4.5.json"]
    )

    arrow_types = {"float64": "double", "int64": "int64", "int8": "int8"}
    for part, columns in (("nodes", NODE_TYPES), ("segments", SEGMENT_TYPES)):
        schema = pq.read_schema(files[part])
        assert schema.names == list(columns)
        assert [str(kind) for kind in schema.types] == [
            arrow_types[c] for c in columns.values()
        ]
        assert not schema.metadata
    # a number that is not solved is a NaN in the file, not a value that is missing
    pressure = pq.read_table(files["nodes"])["pressure"]
    assert pressure.null_count == 0 and np.isnan(pressure.to_numpy()).sum() == 2
    # pandas reads the tables without this module, the id of a node as the number of its row
    assert_same_table(net.segments, pd.read_parquet(files["segments"]))
    assert_same_table(net.nodes, pd.read_parquet(files["nodes"]).rename_axis("node"))

    with np.load(files["layers"]) as arrays:
        assert arrays.files == ["x", "y", *SURFACES]
        assert_same_grid(net.layer_grid, {name: arrays[name] for name in arrays.files})
    with zipfile.ZipFile(files["layers"]) as archive:
        assert all(
            member.compress_type == zipfile.ZIP_DEFLATED for member in archive.infolist()
        )

    text = files["description"].read_text(encoding="utf-8")
    assert text.endswith("}\n") and text.isascii()

    def no_number(name: str) -> None:
        raise AssertionError(f"{name} is not JSON")

    assert json.loads(text, parse_constant=no_number) == net.meta


def test_the_same_network_gives_the_same_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    net = hand_made()
    interchange.save(tmp_path / "first", *net.parts())

    # the same network held otherwise, and written on another day
    again = hand_made()
    again.nodes.index = pd.Index(np.arange(len(again.nodes)), dtype=np.int64, name="node")
    again.nodes.attrs["note"] = "held in memory"
    again.segments.attrs["seed"] = 11
    again.layer_grid = dict(reversed(list(again.layer_grid.items())))
    another_day = time.struct_time((2031, 5, 6, 7, 8, 10, 1, 126, 0))
    monkeypatch.setattr(time, "time", lambda: 1936000000.0)
    monkeypatch.setattr(time, "localtime", lambda *moment: another_day)
    interchange.save(tmp_path / "second", *again.parts())
    monkeypatch.undo()

    for name, path in files_of(tmp_path / "first").items():
        assert path.read_bytes() == files_of(tmp_path / "second")[name].read_bytes(), name
    with zipfile.ZipFile(files_of(tmp_path / "second")["layers"]) as archive:
        assert {member.date_time for member in archive.infolist()} == {(1980, 1, 1, 0, 0, 0)}


def test_another_process_writes_the_same_bytes(tmp_path: Path) -> None:
    """Whatever order Python gives to what it hashes, and without Vivarium, which the
    format does not need."""
    net = hand_made()
    interchange.save(tmp_path / "here" / "eye", *net.parts())
    script = (
        "import sys;"
        "from vivarium_eye_vessels.retina import interchange;"
        "interchange.save(sys.argv[2], *interchange.load(sys.argv[1]));"
        "assert 'vivarium' not in sys.modules, 'the format imported vivarium'"
    )
    for hash_seed in ("0", "987654"):
        there = tmp_path / hash_seed / "eye"
        subprocess.run(
            [sys.executable, "-c", script, str(tmp_path / "here" / "eye"), str(there)],
            check=True,
            env={**os.environ, "PYTHONHASHSEED": hash_seed},
        )
        for name, path in files_of(tmp_path / "here" / "eye").items():
            assert files_of(there)[name].read_bytes() == path.read_bytes(), name


def test_nothing_is_written_of_a_network_that_breaks_a_rule(tmp_path: Path) -> None:
    for change, message in (
        (in_cell("segments", 5, "kind", ARTERY), "has the role 7 .* and the kind 1"),
        (not_described("seed"), "The description lacks"),
        (in_cell("nodes", 3, "x", np.nan), "Node 3 has x nan"),
        (a_surface_by_another_name, "The layer grid lacks"),
    ):
        net = hand_made()
        change(net)
        with pytest.raises(ValueError, match=message):
            interchange.save(tmp_path / "new" / "eye", *net.parts())
        assert list(tmp_path.iterdir()) == []

    # nor of one whose description cannot be written: a seed of more digits than Python
    # is set to turn into text
    net = hand_made()
    net.meta["seed"] = 10**700
    interchange.validate(*net.parts())
    digits = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(640)
    try:
        with pytest.raises(ValueError, match="digits"):
            interchange.save(tmp_path / "new" / "eye", *net.parts())
    finally:
        sys.set_int_max_str_digits(digits)
    assert list(tmp_path.iterdir()) == []

    # and a network that is there stays as it is
    net = hand_made()
    interchange.save(tmp_path / "eye", *net.parts())
    before = {name: path.read_bytes() for name, path in files_of(tmp_path / "eye").items()}
    net.nodes.loc[4, "depth"] = 45.0
    with pytest.raises(ValueError, match="Node 4 has the depth 45.0"):
        interchange.save(tmp_path / "eye", *net.parts())
    after = {name: path.read_bytes() for name, path in files_of(tmp_path / "eye").items()}
    assert after == before


def test_a_prefix_is_the_beginning_of_the_names_of_the_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    net = hand_made()
    monkeypatch.chdir(tmp_path)
    for no_name in ("", ".", Path("")):
        with pytest.raises(ValueError, match="names no file: a network needs the beginning"):
            interchange.save(no_name, *net.parts())
        with pytest.raises(ValueError, match="names no file"):
            interchange.load(no_name)
    assert list(tmp_path.iterdir()) == []
    interchange.save("eye", *net.parts())
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(
        path.name for path in files_of(tmp_path / "eye").values()
    )


def test_a_directory_is_no_prefix(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Given a directory, a save would put four files beside it under its name."""
    net = hand_made()
    (tmp_path / "out").mkdir()
    refusal = "is a directory: a network needs the beginning of the names of its files, like"
    for directory in (tmp_path / "out", str(tmp_path / "out"), str(tmp_path / "out") + "/"):
        with pytest.raises(ValueError, match=f"out/?' {refusal} '.*out/eye11_fovea'"):
            interchange.save(directory, *net.parts())
        with pytest.raises(ValueError, match=refusal):
            interchange.load(directory)
    # also one that is not there yet, when it is named as a directory
    with pytest.raises(ValueError, match=f"new/' {refusal}"):
        interchange.save(str(tmp_path / "new") + os.sep, *net.parts())
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match=f"'out' {refusal} 'out/eye11_fovea'"):
        interchange.save("out", *net.parts())
    assert sorted(path.name for path in tmp_path.iterdir()) == ["out"]
    assert list((tmp_path / "out").iterdir()) == []
    # in the directory a network is saved as anywhere
    interchange.save(tmp_path / "out" / "eye", *net.parts())
    assert_same_table(net.nodes, interchange.load("out/eye")[0])


def test_a_network_is_saved_with_its_layer_grid(tmp_path: Path) -> None:
    net = hand_made()
    net.layer_grid = None
    with pytest.raises(ValueError, match="A network is saved with its layer grid"):
        interchange.save(tmp_path / "eye", *net.parts())
    assert list(tmp_path.iterdir()) == []


def test_files_of_another_version_are_not_read(tmp_path: Path) -> None:
    net = hand_made()
    interchange.save(tmp_path / "eye", *net.parts())
    description_file = files_of(tmp_path / "eye")["description"]
    for other in (dict(net.meta, format_version=0), dict(net.meta, format_version=2)):
        description_file.write_text(json.dumps(other))
        with pytest.raises(
            ValueError,
            match="eye.json does not describe a network of format version 1: its "
            f"format_version is {other['format_version']}",
        ):
            interchange.load(tmp_path / "eye")
    # a description that names no version, and what is no description
    unnamed = {key: value for key, value in net.meta.items() if key != "format_version"}
    for other in (unnamed, [unnamed], True):
        description_file.write_text(json.dumps(other))
        with pytest.raises(ValueError, match="its format_version is None"):
            interchange.load(tmp_path / "eye")


def test_files_that_break_a_rule_are_not_read(tmp_path: Path) -> None:
    net = hand_made()
    prefix = tmp_path / "eye"
    refusal = "The files of .*eye are not a network of format version 1. "

    interchange.save(prefix, *net.parts())
    other = net.segments.copy()
    other.loc[5, "kind"] = ARTERY
    other.to_parquet(files_of(prefix)["segments"])
    with pytest.raises(
        ValueError, match=refusal + "Segment 5 has the role 7 .* and the kind 1"
    ):
        interchange.load(prefix)

    # a table that pandas wrote with the index as a column
    interchange.save(prefix, *net.parts())
    net.nodes.reset_index().to_parquet(files_of(prefix)["nodes"])
    with pytest.raises(ValueError, match=refusal + r"The nodes have \['node'\], which the"):
        interchange.load(prefix)

    interchange.save(prefix, *net.parts())
    without_bruch = {name: array for name, array in net.layer_grid.items() if name != "z_bm"}
    np.savez_compressed(files_of(prefix)["layers"], **without_bruch)
    with pytest.raises(ValueError, match=refusal + r"The layer grid lacks \['z_bm'\]"):
        interchange.load(prefix)

    interchange.save(prefix, *net.parts())
    files_of(prefix)["description"].write_text(json.dumps(dict(net.meta, seed=-1)))
    with pytest.raises(ValueError, match=refusal + "The seed of the description is -1"):
        interchange.load(prefix)

    interchange.save(prefix, *net.parts())
    assert_same_table(net.nodes, interchange.load(prefix)[0])


def test_a_file_that_is_missing_is_named(tmp_path: Path) -> None:
    net = hand_made()
    four_names = "eye_nodes.parquet, eye_segments.parquet, eye_layers.npz, eye.json"
    for part in ("nodes", "segments", "layers", "description"):
        prefix = tmp_path / part / "eye"
        interchange.save(prefix, *net.parts())
        files_of(prefix)[part].unlink()
        with pytest.raises(
            FileNotFoundError,
            match=f"{files_of(prefix)[part].name} is not there. A network is four files "
            f"whose names begin alike; for the prefix '.*eye' they are {four_names}",
        ):
            interchange.load(prefix)
    # the name of one of the files in the place of the prefix: the names that were
    # looked for say what was asked
    interchange.save(tmp_path / "eye", *net.parts())
    with pytest.raises(FileNotFoundError, match="eye.json_nodes.parquet is not there.*eye"):
        interchange.load(tmp_path / "eye.json")
    with pytest.raises(
        FileNotFoundError, match="they are nothing_nodes.parquet, nothing_seg"
    ):
        interchange.load(tmp_path / "nothing")


@pytest.mark.parametrize(
    "part, what",
    [
        ("description", "description"),
        ("nodes", "nodes"),
        ("segments", "segments"),
        ("layers", "layer file"),
    ],
)
def test_a_file_that_is_damaged_is_named(tmp_path: Path, part: str, what: str) -> None:
    """A save that was interrupted leaves a file of no bytes or a file cut short. Each
    is refused as the file of a network that it cannot be read as, by its name, and not
    in the words of whatever library tried to read it."""
    net = hand_made()
    prefix = tmp_path / "eye"
    interchange.save(prefix, *net.parts())
    damaged = files_of(prefix)[part]
    whole = damaged.read_bytes()
    refusal = f"{re.escape(damaged.name)} cannot be read as the {what} of a network: \\S"
    for content in (b"", whole[: len(whole) // 2], whole[:7], b"not a file of a network"):
        damaged.write_bytes(content)
        with pytest.raises(ValueError, match=refusal):
            interchange.load(prefix)
    damaged.write_bytes(whole)
    assert_same_table(net.segments, interchange.load(prefix)[1])


def test_nothing_that_a_layer_file_holds_is_run(tmp_path: Path) -> None:
    """A file comes from whoever wrote it. An array of objects in a layer file is a
    pickle, and to unpickle is to run what the writer of the file chose: such a file is
    refused, and nothing of it has been run."""
    net = hand_made()
    prefix = tmp_path / "eye"
    interchange.save(prefix, *net.parts())
    run = tmp_path / "this_was_run"

    class Trap:
        def __reduce__(self) -> Tuple[Any, Tuple[str, str]]:
            return open, (str(run), "w")

    trapped = dict(net.layer_grid, z_bm=np.array([Trap()], dtype=object))
    np.savez(files_of(prefix)["layers"], **trapped)
    assert not run.exists()
    # the trap works: read as numpy reads when it is told to trust a file, it is sprung
    with np.load(files_of(prefix)["layers"], allow_pickle=True) as trusted:
        trusted["z_bm"][0].close()
    assert run.exists()
    run.unlink()

    with pytest.raises(
        ValueError,
        match="eye_layers.npz cannot be read as the layer file of a network: 'z_bm' in "
        "it is not an array of numbers",
    ):
        interchange.load(prefix)
    assert not run.exists()


def test_tables_that_pandas_and_numpy_wrote_are_read(tmp_path: Path) -> None:
    """Whoever writes the four files with the tools at hand has written a network: the
    tables from frames that are numbered by a range, the arrays in any order."""
    net = hand_made()
    files = files_of(tmp_path / "eye")
    net.nodes.to_parquet(files["nodes"])
    net.segments.to_parquet(files["segments"])
    np.savez(files["layers"], **dict(reversed(list(net.layer_grid.items()))))
    files["description"].write_text(json.dumps(net.meta), encoding="utf-8")
    assert pq.read_table(files["nodes"])["pressure"].null_count == 2

    nodes, segments, meta, layer_grid = interchange.load(tmp_path / "eye")

    assert_same_table(net.nodes, nodes)
    assert_same_table(net.segments, segments)
    assert_same_grid(net.layer_grid, layer_grid)
    assert list(layer_grid) == ["x", "y", *SURFACES]
    assert meta == net.meta

    # and from frames whose numbers pandas writes into the file, as the index that they are
    nodes_numbered = pd.Index(np.arange(len(net.nodes)), dtype=np.int64, name="node")
    segments_numbered = pd.Index(np.arange(len(net.segments)), dtype=np.int64)
    net.nodes.set_axis(nodes_numbered).to_parquet(files["nodes"])
    net.segments.set_axis(segments_numbered).to_parquet(files["segments"])
    assert "node" in pq.read_schema(files["nodes"]).names
    assert len(pq.read_schema(files["segments"]).names) == len(SEGMENT_TYPES) + 1
    nodes, segments, _, _ = interchange.load(tmp_path / "eye")
    assert_same_table(net.nodes, nodes)
    assert_same_table(net.segments, segments)


def test_the_module_needs_nothing_of_the_package_but_the_two_vessel_types() -> None:
    """The format stands by itself: it imports no module of the model, and no library
    that draws or computes more than the tables need."""
    tree = ast.parse(Path(interchange.__file__).read_text(encoding="utf-8"))
    imported: Dict[str, List[str]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update({alias.name: [] for alias in node.names})
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0 and node.module
            imported.setdefault(node.module, []).extend(alias.name for alias in node.names)
    own = {name: names for name, names in imported.items() if "vivarium" in name}
    assert own == {"vivarium_eye_vessels.retina": ["ARTERY", "VEIN"]}
    assert not any(name.split(".")[0] in ("PIL", "scipy", "matplotlib") for name in imported)
