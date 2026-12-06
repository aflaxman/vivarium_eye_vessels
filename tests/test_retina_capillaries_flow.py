"""The blood of a network: what ``capillaries.network(..., flow=True)`` solves.

Three kinds of test hold it. Networks drawn by hand, each with a handful of vessels, in
which the answer of every rule is computed by hand: the pressures along a tree, the
demand of the tissue on its grid, which node is a root of which kind, what an arterial
root is given, the flow and the pressure that follow, what is not solved. Then the
fields of an eye that the package grows itself (``conftest.py``): a field with its
blood is the field without it, every piece has a flow or lies in a part that is listed,
blood is kept at every node, and each rule holds there as it is stated here a second
time. Last the solve itself is held to the one that was measured: run on the networks
that the prototype of the beds saved for three eyes, it gives the flow that the
measurement of those networks saved. These need the reference files, which are not
distributed, and are skipped without them.

What a network draws of the node table has two rules: every row as it is, or kept
segments and stems. The trees of the solve are the kept segments, and a stem is solved
with the beds, so the two rules give the solve other roots and other blood at each of
them. The four fields of the session are built under the rule that is in force; what
is asked of every field is asked of the small field under the other rule as well, and
what a stem is in the solve is asked of fields that are built with stems whatever the
default is.

No flow of a field is pinned here. A flow follows from one sparse solve, whose last
digits are those of the numerical library, and the beds of a field can differ between
machines in a few capillaries; what is held is the law, the givens and the balance.
"""

import dataclasses
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from conftest import SMALL_FIELD, field_in_a_process
from reference import convert, sources
from scipy import sparse
from scipy.sparse import csgraph

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    capillaries,
    hemo,
    interchange,
    plexus,
)
from vivarium_eye_vessels.vnv import capillary_anatomy

Eye = tuple[dict[str, Any], pd.DataFrame]
Network = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]

FIXTURES = ("fovea_field", "small_field", "disc_edge_field", "temporal_field")
# The two builds of the small field, under the rule for what a network draws of the node
# table that is in force and under the other: what is asked of every field with its
# blood is asked of both, and so under both rules.
SMALL_UNDER_BOTH_RULES = ("small_field", "small_field_under_the_other_rule")
UNDER_BOTH_RULES = (*FIXTURES, "small_field_under_the_other_rule")
WITH_STEMS = ("small_field_with_stems", "fovea_field_with_stems")
CAPILLARY = 3
# The roles of the pieces of a network by their numbers in its files.
KEPT, STEM, CAPILLARY_OF_A_BED = 0, 1, 7
SUPERFICIAL = 1
# Blood as the solve has it, stated here a second time: the viscosity of plasma (Pa s),
# Pascal in one mmHg, the haematocrit in the vessels of the node table and in every
# other vessel, the pressure at the root of an arterial and of a venous tree (mmHg), the
# reach of the kernel of the demand and the side of a cell of its grid (mm), the least
# length of a segment of a tree and of a piece of the solve (mm), and from how much
# blood through its pieces a node counts as carrying blood (mm^3 per second).
PLASMA, MMHG = 1.2e-3, 133.322
OF_THE_TREES, OF_THE_BEDS = 0.42, 0.36
AT_THE_ARTERIAL_ROOT, AT_THE_VENOUS_ROOT = 62.0, 18.0
REACH, CELL = 0.35, 0.02
SHORTEST_OF_A_TREE, SHORTEST_OF_THE_SOLVE = 1e-5, 1e-6
CARRIES_BLOOD = 1e-12
# A piece shorter than this (mm) conducts so well that the pressures at its two ends
# differ in their last digits only.
HARDLY_A_LENGTH = 1e-4
PARAMS = capillaries.parameters()
# What the description of a network says of a flow that was solved, of a root and of
# what was not solved.
FLOW_KEYS = {
    "solved",
    "note",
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
}
ROOT_KEYS = {"node", "vessel", "x", "y", "inflow_mm3_s", "tree_mmhg", "solved_mmhg"}
UNSOLVED_KEYS = {"parts", "pieces", "length_mm"}
# They are the keys that the format gives the description of a flow, and of a solve.
assert FLOW_KEYS == {*interchange.DESCRIPTION_KEYS["flow"], *interchange.SOLVED_FLOW_KEYS}
assert ROOT_KEYS == set(interchange.ROOT_KEYS)
assert UNSOLVED_KEYS == set(interchange.UNSOLVED_KEYS)


def conducts(radius: Any, length: Any, haematocrit: float) -> Any:
    """The conductance of a straight vessel by Poiseuille's law, in mm^3 per second per
    mmHg: pi r^4 / (8 x viscosity x length), with the viscosity of blood in a living
    vessel of that lumen (``hemo.relative_viscosity``, which has tests of its own)."""
    viscosity = PLASMA * hemo.relative_viscosity(2000.0 * np.asarray(radius), haematocrit)
    return math.pi * np.asarray(radius) ** 4 / (8.0 * viscosity * np.asarray(length)) * MMHG


def columns(table: pd.DataFrame, *names: str) -> tuple[np.ndarray, ...]:
    """Columns of a table as arrays."""
    return tuple(table[name].to_numpy() for name in names)


def ends_of(count: int, a: np.ndarray, b: np.ndarray, pieces: np.ndarray) -> np.ndarray:
    """Which of ``count`` nodes are an end of one of the chosen pieces (a mask)."""
    at = np.zeros(count, dtype=bool)
    at[a[pieces]] = True
    at[b[pieces]] = True
    return at


def length_in_space(nodes: pd.DataFrame, segments: pd.DataFrame) -> np.ndarray:
    """The length of every piece of a network between its two nodes, in mm."""
    place = nodes[["x", "y", "depth"]].to_numpy()
    a, b = columns(segments, "a", "b")
    return np.sqrt(((place[a] - place[b]) ** 2).sum(axis=1))


def cells(saved: tuple[float, float, float, float]) -> np.ndarray:
    """The centres of the cells of the grid of the demand over a square (x0, x1, y0,
    y1), (n, 2): cells of 20 um counted from the corner of the least x and y, as many
    in a row as have their centre in the square, row after row from the least y."""
    x0, x1, y0, y1 = saved
    across = math.ceil((x1 - x0 - CELL / 2) / CELL)
    up = math.ceil((y1 - y0 - CELL / 2) / CELL)
    x = x0 + CELL / 2 + CELL * np.arange(across)
    y = y0 + CELL / 2 + CELL * np.arange(up)
    assert x[-1] < x1 <= x[-1] + CELL + 1e-12 and y[-1] < y1 <= y[-1] + CELL + 1e-12
    return np.array([(of_x, of_y) for of_y in y for of_x in x])


def asked_at(places: np.ndarray, sites: np.ndarray, asked: np.ndarray) -> np.ndarray:
    """What the tissue asks for per mm^2 at places, in the unit of ``asked``: every
    site spreads its demand about it with the weight (1 - (d / reach)^2)^2 out to the
    reach of the kernel, times 3 / (pi reach^2), so that the whole of it is its
    demand."""
    per_area = np.zeros(len(places))
    for (site_x, site_y), demand in zip(sites, asked):
        distance = np.hypot(places[:, 0] - site_x, places[:, 1] - site_y)
        weight = np.where(distance < REACH, (1.0 - (distance / REACH) ** 2) ** 2, 0.0)
        per_area += 3.0 / (math.pi * REACH**2) * weight * demand
    return per_area


def given_to(
    roots: np.ndarray, saved: tuple[float, float, float, float], sites: Any, asked: Any
) -> np.ndarray:
    """What every arterial root at the places ``roots`` (n, 2) is given: the demand of
    the cells of the grid over the saved square that lie nearer to it than to any
    other of them, each cell with the demand per area at its centre times its area."""
    grid = cells(saved)
    of_cell = asked_at(grid, np.asarray(sites, dtype=float), np.asarray(asked)) * CELL**2
    distance = np.hypot(
        grid[:, None, 0] - roots[None, :, 0], grid[:, None, 1] - roots[None, :, 1]
    )
    nearest = distance.argmin(axis=1)
    return np.array([of_cell[nearest == root].sum() for root in range(len(roots))])


###################################################
# Networks drawn by hand: every rule with its sum #
###################################################

# A node table of five rows (x, y, parent, radius, vessel type, flow): an artery from its
# root at the left along y = 0.2 with a branch upward at its end, and a vein from its
# root along y = -0.2. The arterial root carries 4 units of flow, so with the blood flow
# of this eye one unit is 0.002 mm^3 per second.
#
#      0.5                                   4
#                                            |
#      0.2   0 ----------------------------- 1      artery
#
#     -0.2   2 ----------------------------- 3      vein
#           x = 0                           0.4
TREE = pd.DataFrame(
    [
        (0.0, 0.2, -1, 0.030, ARTERY, 4.0),
        (0.4, 0.2, 0, 0.020, ARTERY, 3.0),
        (0.0, -0.2, -1, 0.035, VEIN, 4.0),
        (0.4, -0.2, 2, 0.025, VEIN, 2.5),
        (0.4, 0.5, 1, 0.012, ARTERY, 1.0),
    ],
    columns=["x", "y", "parent", "radius", "vtype", "flow"],
)
BLOOD_FLOW = 0.008
PER_UNIT = BLOOD_FLOW / 4.0
# The pressure of the two trees at the five rows: at a root what the parameters give,
# and below it less, or in a vein more, by the flow of the row over the conductance of
# its segment.
AT_ROW = [AT_THE_ARTERIAL_ROOT, 0.0, AT_THE_VENOUS_ROOT, 0.0, 0.0]
AT_ROW[1] = AT_ROW[0] - 3.0 * PER_UNIT / conducts(0.020, 0.4, OF_THE_TREES)
AT_ROW[3] = AT_ROW[2] + 2.5 * PER_UNIT / conducts(0.025, 0.4, OF_THE_TREES)
AT_ROW[4] = AT_ROW[1] - 1.0 * PER_UNIT / conducts(0.012, 0.3, OF_THE_TREES)
# Tissue sites (x, y) with what each asks for: two in the square that is saved, one
# beside it within the reach of the kernel, and one far away, which gives nothing.
SITES = np.array([(0.05, 0.1), (0.35, -0.1), (0.7, 0.4), (3.0, 3.0)])
ASKED = np.array([1.0, 2.5, 3.0, 9.0])
# What is saved, x0, x1, y0, y1: no square, so that x and y cannot be taken for each
# other, and with no centre of a cell on the line between the two arterial roots.
SAVED = (-0.21, 0.63, -0.405, 0.57)
# The nodes that every network drawn here begins with (x, y, depth, the row of the node
# table at whose place the node stands), and the kept segments between them (a, b,
# radius, kind, role, the row on whose segment the piece lies). Nodes 1 and 4 lie
# inside a segment, at a quarter and at three quarters of it.
ON_THE_TREES = [
    (0.0, 0.2, 0.010, 0),
    (0.1, 0.2, 0.010, -1),
    (0.4, 0.2, 0.010, 1),
    (0.0, -0.2, 0.020, 2),
    (0.3, -0.2, 0.020, -1),
    (0.4, -0.2, 0.020, 3),
]
KEPT_SEGMENTS = [
    (0, 1, 0.020, ARTERY, KEPT, 1),
    (1, 2, 0.020, ARTERY, KEPT, 1),
    (3, 4, 0.025, VEIN, KEPT, 3),
    (4, 5, 0.025, VEIN, KEPT, 3),
]
AT_NODE_1 = AT_ROW[0] + 0.25 * (AT_ROW[1] - AT_ROW[0])
AT_NODE_4 = AT_ROW[2] + 0.75 * (AT_ROW[3] - AT_ROW[2])


def tables(points: list[Any], pieces: list[Any]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Nodes and segments of a network drawn by hand, with the columns of the format:
    the points as (x, y, depth, tree_node) and the pieces as (a, b, radius, kind, role,
    tree_segment). The solve reads no other column, and nothing of it is solved yet."""
    nodes = pd.DataFrame(points, columns=["x", "y", "depth", "tree_node"])
    nodes["pressure"] = np.nan
    nodes = nodes[list(interchange.NODE_COLUMNS)].astype(interchange.NODE_COLUMNS)
    segments = pd.DataFrame(
        pieces, columns=["a", "b", "radius", "kind", "role", "tree_segment"]
    )
    drawn = segments["role"].isin(interchange.TREE_ROLES)
    segments = segments.assign(
        bed=SUPERFICIAL, flow=np.nan, speed=np.nan, strand=np.where(drawn, -1, 0), pathway=-1
    )
    segments = segments[list(interchange.SEGMENT_COLUMNS)]
    return nodes, segments.astype(interchange.SEGMENT_COLUMNS)


def solved_by_hand(
    points: list[Any], pieces: list[Any], table: pd.DataFrame = TREE, **params: Any
) -> Any:
    """The blood of a network drawn by hand on the tissue and the trees above."""
    nodes, segments = tables(points, pieces)
    in_force = capillaries.parameters(params)
    return capillaries._solved(
        SITES, ASKED, table, BLOOD_FLOW, in_force, nodes, segments, SAVED
    )


def between(points: list[Any], a: int, b: int) -> float:
    """How far two points of a drawing lie apart in space."""
    return math.dist(points[a][:3], points[b][:3])


def test_a_tree_loses_pressure_by_flow_over_conductance() -> None:
    """The pressure of an arterial tree falls from 62 mmHg at its root and that of a
    venous tree rises from 18 mmHg at its root, row by row, by the flow of the row over
    the conductance of its segment: its radius, its length in the plane and the
    haematocrit of the trees. The flows are scaled so that the arterial roots carry the
    blood flow of the eye, whatever the venous root carries. A segment without length
    counts as one of 0.01 um, and a table without an arterial root that carries blood
    is refused."""
    pressure, per_unit = capillaries._tree_pressures(TREE, BLOOD_FLOW, PARAMS)
    assert per_unit == PER_UNIT
    assert pressure.tolist() == pytest.approx(AT_ROW, rel=1e-13)
    assert AT_ROW[0] - AT_ROW[1] > 0.01 and AT_ROW[3] - AT_ROW[2] > 0.003
    assert AT_ROW[1] - AT_ROW[4] > 0.05

    more_veins = TREE.assign(flow=np.where(TREE["vtype"] == VEIN, 9.0, TREE["flow"]))
    assert capillaries._tree_pressures(more_veins, BLOOD_FLOW, PARAMS)[1] == PER_UNIT
    other = capillaries.parameters(
        {"artery_pressure": 80.0, "vein_pressure": 10.0, "haematocrit": (0.30, 0.36)}
    )
    pressure, _ = capillaries._tree_pressures(TREE, BLOOD_FLOW, other)
    assert pressure[1] == pytest.approx(80.0 - 3.0 * PER_UNIT / conducts(0.020, 0.4, 0.30))
    assert pressure[3] == pytest.approx(10.0 + 2.5 * PER_UNIT / conducts(0.025, 0.4, 0.30))

    # a row at the place of its parent, and a row beyond it
    on_the_spot = pd.DataFrame(
        [
            (0.0, 0.0, -1, 0.02, ARTERY, 2.0),
            (0.0, 0.0, 0, 0.01, ARTERY, 2.0),
            (0.3, 0.0, 1, 0.01, ARTERY, 1.0),
        ],
        columns=TREE.columns,
    )
    pressure, per_unit = capillaries._tree_pressures(on_the_spot, BLOOD_FLOW, PARAMS)
    over_nothing = 2.0 * per_unit / conducts(0.01, SHORTEST_OF_A_TREE, OF_THE_TREES)
    assert AT_THE_ARTERIAL_ROOT - pressure[1] == pytest.approx(over_nothing, rel=1e-9)
    assert over_nothing > 1e-4
    assert pressure[1] - pressure[2] == pytest.approx(
        1.0 * per_unit / conducts(0.01, 0.3, OF_THE_TREES), rel=1e-9
    )

    for bloodless in (
        TREE[TREE["vtype"] == VEIN].assign(parent=[-1, 0]),
        TREE.assign(flow=0),
    ):
        with pytest.raises(ValueError, match="no arterial root that carries blood"):
            capillaries._tree_pressures(bloodless, BLOOD_FLOW, PARAMS)


def test_a_node_of_a_kept_piece_has_the_pressure_of_its_tree_at_its_place() -> None:
    """A node at which a kept piece ends has the pressure of the tree of that piece: at
    a row of that tree the pressure of the row, and anywhere else the pressure at the
    foot of the perpendicular from the node on the segment that the piece names,
    between the pressures of the two ends of the segment by the share of its length,
    and that of the nearer end for a node beyond it. Of a tree of which no kept piece
    ends at the node, the node has none. On a segment without length a node has the
    pressure at the upper end."""
    at_row, _ = capillaries._tree_pressures(TREE, BLOOD_FLOW, PARAMS)
    points = [
        (0.0, 0.2, 0.010, 0),
        (0.1, 0.2, 0.010, -1),
        (0.2, 0.23, 0.010, -1),
        (0.45, 0.2, 0.010, -1),
        (-0.03, 0.21, 0.010, -1),
        (0.4, 0.2, 0.010, 1),
        (0.4, -0.2, 0.020, 3),
        (0.2, -0.2, 0.020, -1),
        (0.3, 0.0, 0.050, -1),
    ]
    pieces = [
        (4, 0, 0.020, ARTERY, KEPT, 1),
        (0, 1, 0.020, ARTERY, KEPT, 1),
        (1, 2, 0.020, ARTERY, KEPT, 1),
        (2, 5, 0.020, ARTERY, KEPT, 1),
        (5, 3, 0.020, ARTERY, KEPT, 1),
        (7, 6, 0.025, VEIN, KEPT, 3),
        (2, 8, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (8, 7, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    ]
    of_tree = capillaries._on_the_trees(TREE, at_row, *tables(points, pieces))
    fall = at_row[1] - at_row[0]
    arterial = [at_row[0], at_row[0] + 0.25 * fall, at_row[0] + 0.5 * fall, at_row[1]]
    assert of_tree[ARTERY][:6].tolist() == pytest.approx(
        [*arterial, at_row[0], at_row[1]], rel=1e-14
    )
    assert of_tree[ARTERY][[0, 4, 5]].tolist() == [at_row[0], at_row[0], at_row[1]]
    assert at_row[0] - at_row[1] > 0.01
    assert np.isnan(of_tree[ARTERY][6:]).all()
    assert np.isnan(of_tree[VEIN][[0, 1, 2, 3, 4, 5, 8]]).all()
    assert of_tree[VEIN][6] == at_row[3]
    assert of_tree[VEIN][7] == pytest.approx(18.0 + 0.5 * (at_row[3] - 18.0), rel=1e-14)

    # a row at the place of its parent: the node on its segment has the pressure above
    on_the_spot = pd.DataFrame(
        [
            (0.0, 0.0, -1, 0.02, ARTERY, 2.0),
            (0.0, 0.0, 0, 0.01, ARTERY, 2.0),
        ],
        columns=TREE.columns,
    )
    at_row, _ = capillaries._tree_pressures(on_the_spot, BLOOD_FLOW, PARAMS)
    assert at_row[0] - at_row[1] > 1e-4
    there = tables(
        [(0.0, 0.0, 0.010, -1), (0.0, 0.0, 0.010, 1)], [(0, 1, 0.01, ARTERY, KEPT, 1)]
    )
    assert capillaries._on_the_trees(on_the_spot, at_row, *there)[ARTERY].tolist() == [
        at_row[0],
        at_row[1],
    ]


def test_the_demand_of_the_tissue_is_spread_on_a_grid_of_cells_from_the_corner() -> None:
    """The grid of the demand is the centres of cells of 20 um counted from the corner
    of the least x and y of what is saved, row after row; a cell is counted when its
    centre lies in the square. At each the demand per area is the sum over the sites
    within the reach of the kernel of their demand times 3 / (pi reach^2) (1 - (d /
    reach)^2)^2, so that all that a site asks for is found again on a grid that holds
    its whole kernel. A site beyond the reach of the square gives nothing."""
    grid, per_area = capillaries._demand(SITES, ASKED, SAVED, REACH)
    mine = cells(SAVED)
    assert grid.shape == mine.shape == (42 * 49, 2)
    assert np.abs(grid - mine).max() < 1e-12
    assert grid[0].tolist() == pytest.approx([-0.20, -0.395])
    assert grid[1].tolist() == pytest.approx([-0.18, -0.395])
    assert grid[-1].tolist() == pytest.approx([0.62, 0.565])
    assert per_area.tolist() == pytest.approx(
        asked_at(mine, SITES, ASKED).tolist(), rel=1e-11
    )
    assert per_area.min() >= 0 and per_area.max() > 10

    # a square that holds the whole kernel of one site holds all that the site asks for
    alone = np.array([(0.513, -0.207)])
    wide = (-0.1, 1.1, -0.8, 0.4)
    _, per_area = capillaries._demand(alone, np.array([2.0]), wide, REACH)
    assert per_area.sum() * CELL**2 == pytest.approx(2.0, rel=2e-4)
    _, narrower = capillaries._demand(alone, np.array([2.0]), wide, 0.2)
    assert narrower.sum() * CELL**2 == pytest.approx(2.0, rel=1e-3)
    assert narrower.max() == pytest.approx(per_area.max() * (REACH / 0.2) ** 2, rel=0.02)

    # a square whose sides are no whole number of cells: two cells by one
    grid, _ = capillaries._demand(SITES, ASKED, (0.0, 0.05, 0.0, 0.03), REACH)
    assert grid.ravel().tolist() == pytest.approx([0.01, 0.01, 0.03, 0.01])
    # no site in reach, and no cell
    far = np.array([(5.0, 5.0)])
    assert capillaries._demand(far, np.array([1.0]), SAVED, REACH)[1].tolist() == [0.0] * 2058
    grid, per_area = capillaries._demand(SITES, ASKED, (0.0, 0.005, 0.0, 0.5), REACH)
    assert grid.shape == (0, 2) and per_area.shape == (0,)


# A bed of three capillaries: from node 1 and from node 2 of the artery to a node of the
# bed, node 6, and from there to node 4 of the vein.
BED_NODE = (0.2, 0.0, 0.050, -1)
THREE_CAPILLARIES = [
    (1, 6, 0.0030, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    (2, 6, 0.0040, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    (4, 6, 0.0035, CAPILLARY, CAPILLARY_OF_A_BED, -1),
]


def test_blood_runs_from_the_arterial_roots_through_a_bed_to_a_venous_root() -> None:
    """Two nodes of a kept artery on which a capillary stands are arterial roots, and
    the node of a kept vein on which one stands is a venous root. Each arterial root
    is given the demand of the cells that lie nearer to it than to the other; the
    venous root holds the pressure of its tree; and the pressures between them are
    those at which every capillary carries its blood by Poiseuille's law, with its
    length in space and the haematocrit of the beds. A kept segment has the flow of
    its row, positive on the artery and negative on the vein, and its nodes the
    pressure of their tree, also where the solve needs another."""
    points = [*ON_THE_TREES, BED_NODE]
    pieces = [*KEPT_SEGMENTS, *THREE_CAPILLARIES]
    blood = solved_by_hand(points, pieces)
    record = blood.record

    given = given_to(np.array([(0.1, 0.2), (0.4, 0.2)]), SAVED, SITES, ASKED * PER_UNIT)
    assert given.min() > 1e-4 and given[1] > 1.5 * given[0]
    conductance = [
        conducts(piece[2], between(points, piece[0], piece[1]), OF_THE_BEDS)
        for piece in THREE_CAPILLARIES
    ]
    at_the_bed = AT_NODE_4 + given.sum() / conductance[2]
    needed = [at_the_bed + given[0] / conductance[0], at_the_bed + given[1] / conductance[1]]

    assert blood.flow[4:].tolist() == pytest.approx(
        [given[0], given[1], -given.sum()], rel=1e-9
    )
    assert blood.flow[:4].tolist() == pytest.approx(
        [3.0 * PER_UNIT, 3.0 * PER_UNIT, -2.5 * PER_UNIT, -2.5 * PER_UNIT], rel=1e-14
    )
    assert blood.pressure.tolist() == pytest.approx(
        [AT_ROW[0], AT_NODE_1, AT_ROW[1], AT_ROW[2], AT_NODE_4, AT_ROW[3], at_the_bed],
        rel=1e-12,
    )
    assert blood.pressure[[0, 2, 3, 5]].tolist() == [AT_ROW[0], AT_ROW[1], 18.0, AT_ROW[3]]

    assert set(record) == FLOW_KEYS and record["solved"] is True
    assert [root["node"] for root in record["roots"]] == [1, 2, 4]
    assert [root["vessel"] for root in record["roots"]] == [ARTERY, ARTERY, VEIN]
    for root, place in zip(record["roots"], ((0.1, 0.2), (0.4, 0.2), (0.3, -0.2))):
        assert set(root) == ROOT_KEYS and (root["x"], root["y"]) == place
    first, second, venous = record["roots"]
    assert first["inflow_mm3_s"] == pytest.approx(given[0], rel=1e-9)
    assert second["inflow_mm3_s"] == pytest.approx(given[1], rel=1e-9)
    assert (first["tree_mmhg"], second["tree_mmhg"]) == (blood.pressure[1], AT_ROW[1])
    assert first["solved_mmhg"] == pytest.approx(needed[0], rel=1e-12)
    assert second["solved_mmhg"] == pytest.approx(needed[1], rel=1e-12)
    assert venous["inflow_mm3_s"] is None
    assert venous["tree_mmhg"] == venous["solved_mmhg"] == blood.pressure[4]
    # the solve needs more at both roots than their tree has there
    assert needed[0] > AT_NODE_1 and needed[1] > AT_ROW[1] and record["roots_below"] == 1.0
    assert record["veins_giving"] == 0.0
    assert record["largest_imbalance"] < 1e-12
    assert record["unsolved"] == {"parts": 0, "pieces": 0, "length_mm": 0.0}
    assert record["blood_flow_mm3_s"] == BLOOD_FLOW
    assert record["haematocrit"] == [OF_THE_TREES, OF_THE_BEDS]
    assert (record["artery_pressure_mmhg"], record["vein_pressure_mmhg"]) == (62.0, 18.0)
    assert record["cell_free_layer_um"] == 0.9
    assert json.loads(json.dumps(record)) == record

    # with wider capillaries the same blood runs, the roots need less pressure for it,
    # and the second of them less than its tree has there
    wide = [
        (a, b, radius, kind, role, row)
        for (a, b, _, kind, role, row), radius in zip(
            THREE_CAPILLARIES, (0.006, 0.012, 0.0105)
        )
    ]
    wider = solved_by_hand(points, [*KEPT_SEGMENTS, *wide])
    assert wider.flow[4:].tolist() == pytest.approx(blood.flow[4:].tolist(), rel=1e-9)
    roots = wider.record["roots"]
    assert needed[0] > roots[0]["solved_mmhg"] > roots[0]["tree_mmhg"] == AT_NODE_1
    assert roots[1]["solved_mmhg"] < roots[1]["tree_mmhg"] == AT_ROW[1]
    assert wider.record["roots_below"] == 0.5

    # other blood: another haematocrit of the beds changes the pressures and no flow
    thinner = solved_by_hand(points, pieces, haematocrit=(OF_THE_TREES, 0.2))
    assert thinner.flow.tolist() == pytest.approx(blood.flow.tolist(), rel=1e-9)
    assert thinner.pressure[6] == pytest.approx(
        AT_NODE_4 + given.sum() / conducts(0.0035, between(points, 4, 6), 0.2), rel=1e-12
    )
    assert thinner.pressure[6] < blood.pressure[6]


def test_a_part_that_reaches_no_vein_is_not_solved_and_is_listed() -> None:
    """A chain of capillaries that hangs on an artery and reaches no vein, and one
    that hangs on nothing, have no flow and no pressure: they are counted as two parts
    with their pieces and their length. The root of the first is listed with what it
    was given and with no pressure of the solve, and is not counted among the roots
    whose tree has less than the solve needs. Without any vein nothing is solved, and
    the kept segments still carry the blood of their trees."""
    points = [
        *ON_THE_TREES,
        BED_NODE,
        (0.4, 0.5, 0.010, 4),
        (0.5, 0.5, 0.030, -1),
        (0.6, 0.45, 0.030, -1),
        (0.0, 0.0, 0.030, -1),
        (0.05, 0.0, 0.040, -1),
    ]
    blind = [
        (7, 8, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (8, 9, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (10, 11, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    ]
    branch = (2, 7, 0.012, ARTERY, KEPT, 4)
    blood = solved_by_hand(points, [*KEPT_SEGMENTS, branch, *THREE_CAPILLARIES, *blind])
    record = blood.record
    assert np.isnan(blood.flow[8:]).all() and np.isfinite(blood.flow[:8]).all()
    assert np.isnan(blood.pressure[8:]).all() and np.isfinite(blood.pressure[:8]).all()
    assert blood.flow[4] == pytest.approx(1.0 * PER_UNIT) and blood.pressure[7] == AT_ROW[4]
    lost = between(points, 7, 8) + between(points, 8, 9) + between(points, 10, 11)
    assert record["unsolved"] == {"parts": 2, "pieces": 3, "length_mm": pytest.approx(lost)}

    roots = {root["node"]: root for root in record["roots"]}
    assert list(roots) == [1, 2, 4, 7]
    given = given_to(
        np.array([(0.1, 0.2), (0.4, 0.2), (0.4, 0.5)]), SAVED, SITES, ASKED * PER_UNIT
    )
    assert [roots[node]["inflow_mm3_s"] for node in (1, 2, 7)] == pytest.approx(
        given.tolist(), rel=1e-9
    )
    assert given[2] > 1e-4
    assert roots[7]["solved_mmhg"] is None and roots[7]["tree_mmhg"] == AT_ROW[4]
    assert blood.flow[5:8].tolist() == pytest.approx(
        [given[0], given[1], -(given[0] + given[1])], rel=1e-9
    )
    assert record["roots_below"] == 1.0 and record["largest_imbalance"] < 1e-12

    arteries = [piece for piece in [*KEPT_SEGMENTS, branch] if piece[3] == ARTERY]
    blood = solved_by_hand(points, [*arteries, *THREE_CAPILLARIES, *blind])
    record = blood.record
    assert np.isnan(blood.flow[3:]).all()
    assert blood.flow[:3].tolist() == pytest.approx([3.0 * PER_UNIT] * 2 + [1.0 * PER_UNIT])
    assert record["unsolved"]["parts"] == 3 and record["unsolved"]["pieces"] == 6
    assert record["roots_below"] is None and record["veins_giving"] is None
    assert record["largest_imbalance"] == 0.0
    assert [root["vessel"] for root in record["roots"]] == [ARTERY] * 3
    assert all(root["solved_mmhg"] is None for root in record["roots"])
    assert json.loads(json.dumps(record)) == record


def test_a_node_of_an_artery_and_of_a_vein_is_a_venous_root() -> None:
    """A node at which a kept artery and a kept vein end, and on which a capillary
    stands, is a venous root: it holds the pressure of the venous tree there, which it
    also carries in the files, and it is given no blood."""
    tree = pd.DataFrame(
        [
            (0.0, 0.2, -1, 0.030, ARTERY, 4.0),
            (0.4, 0.2, 0, 0.020, ARTERY, 3.0),
            (0.0, -0.2, -1, 0.035, VEIN, 4.0),
            (0.4, 0.2, 2, 0.025, VEIN, 2.5),
        ],
        columns=TREE.columns,
    )
    points = [
        (0.0, 0.2, 0.010, 0),
        (0.1, 0.2, 0.010, -1),
        (0.4, 0.2, 0.010, 1),
        (0.0, -0.2, 0.020, 2),
        (0.2, 0.0, 0.050, -1),
    ]
    pieces = [
        (0, 1, 0.020, ARTERY, KEPT, 1),
        (1, 2, 0.020, ARTERY, KEPT, 1),
        (3, 2, 0.025, VEIN, KEPT, 3),
        (1, 4, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (2, 4, 0.004, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    ]
    blood = solved_by_hand(points, pieces, table=tree)
    of_the_vein = 18.0 + 2.5 * PER_UNIT / conducts(0.025, math.hypot(0.4, 0.4), OF_THE_TREES)
    first, second = blood.record["roots"]
    assert (first["node"], first["vessel"]) == (1, ARTERY)
    assert (second["node"], second["vessel"]) == (2, VEIN)
    assert second["inflow_mm3_s"] is None
    assert second["tree_mmhg"] == second["solved_mmhg"] == blood.pressure[2]
    assert blood.pressure[2] == pytest.approx(of_the_vein, rel=1e-13)
    assert blood.pressure[2] < 20 < AT_ROW[1]
    # all that the tissue of the square asks for enters at the one arterial root
    (given,) = given_to(np.array([(0.1, 0.2)]), SAVED, SITES, ASKED * PER_UNIT)
    assert first["inflow_mm3_s"] == pytest.approx(given, rel=1e-9)
    assert blood.flow[3:].tolist() == pytest.approx([given, -given], rel=1e-9)
    assert blood.record["veins_giving"] == 0.0


def test_a_vein_gives_blood_where_another_has_less_pressure() -> None:
    """Two venous roots that a bed joins hold the pressures of their tree, and blood
    runs through the bed from the one farther from the root of the tree, where the
    pressure is higher, to the one nearer: that root gives blood, and is counted. No
    artery feeds this bed, so no root is given anything."""
    points = [*ON_THE_TREES, BED_NODE]
    pieces = [
        *KEPT_SEGMENTS,
        (3, 6, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (5, 6, 0.004, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    ]
    blood = solved_by_hand(points, pieces)
    record = blood.record
    slow = 1.0 / conducts(0.003, between(points, 3, 6), OF_THE_BEDS) + 1.0 / conducts(
        0.004, between(points, 5, 6), OF_THE_BEDS
    )
    through = (AT_ROW[3] - AT_ROW[2]) / slow
    assert through > 0
    assert blood.flow[4:].tolist() == pytest.approx([-through, through], rel=1e-9)
    assert [(root["node"], root["vessel"]) for root in record["roots"]] == [
        (3, VEIN),
        (5, VEIN),
    ]
    assert [root["solved_mmhg"] for root in record["roots"]] == [18.0, AT_ROW[3]]
    assert record["veins_giving"] == 0.5 and record["roots_below"] is None
    assert record["unsolved"]["pieces"] == 0


def test_a_stem_is_solved_with_the_beds() -> None:
    """A stem is no kept segment: its pieces are solved with the bed that hangs on
    them, with the haematocrit of the beds and their length in space, and its nodes
    have the pressure of the solve, not that of the tree on whose course it lies. The
    node of the kept artery at which it begins is the root, and the node before it,
    on which nothing but kept segments stands, is none."""
    points = [
        *ON_THE_TREES,
        (0.4, 0.3, 0.012, -1),
        (0.4, 0.38, 0.020, -1),
        (0.3, 0.1, 0.050, -1),
    ]
    stem = [(2, 6, 0.008, ARTERY, STEM, 4), (6, 7, 0.006, ARTERY, STEM, 4)]
    bed = [
        (7, 8, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (4, 8, 0.0035, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    ]
    blood = solved_by_hand(points, [*KEPT_SEGMENTS, *stem, *bed])
    record = blood.record
    assert [(root["node"], root["vessel"]) for root in record["roots"]] == [
        (2, ARTERY),
        (4, VEIN),
    ]
    (given,) = given_to(np.array([(0.4, 0.2)]), SAVED, SITES, ASKED * PER_UNIT)
    assert blood.flow[4:].tolist() == pytest.approx([given, given, given, -given], rel=1e-9)

    def needed(haematocrit: float) -> list[float]:
        """The pressure at the nodes 8, 7, 6 and 2 with that haematocrit in the stem."""
        at = [AT_NODE_4 + given / conducts(0.0035, between(points, 4, 8), OF_THE_BEDS)]
        at.append(at[-1] + given / conducts(0.003, between(points, 7, 8), OF_THE_BEDS))
        at.append(at[-1] + given / conducts(0.006, between(points, 6, 7), haematocrit))
        at.append(at[-1] + given / conducts(0.008, between(points, 2, 6), haematocrit))
        return at

    at_8, at_7, at_6, at_2 = needed(OF_THE_BEDS)
    assert blood.pressure[[8, 7, 6]].tolist() == pytest.approx([at_8, at_7, at_6], rel=1e-12)
    assert blood.pressure[2] == AT_ROW[1]
    assert record["roots"][0]["solved_mmhg"] == pytest.approx(at_2, rel=1e-12)
    # the haematocrit of the trees in the stem would ask for more than rounding
    assert needed(OF_THE_TREES)[3] - at_2 > 1e-4 * at_2
    # a piece of the stem that runs in depth is longer than in the plane
    assert between(points, 6, 7) > 0.0803


def test_a_piece_of_the_solve_without_length_counts_as_a_nanometre() -> None:
    """Two nodes of a bed at one place are joined by a piece that conducts as one of
    1 nm: the pressure falls over it by its flow over that conductance."""
    points = [*ON_THE_TREES, BED_NODE, BED_NODE]
    pieces = [
        *KEPT_SEGMENTS,
        (1, 6, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (6, 7, 0.003, CAPILLARY, CAPILLARY_OF_A_BED, -1),
        (4, 7, 0.0035, CAPILLARY, CAPILLARY_OF_A_BED, -1),
    ]
    blood = solved_by_hand(points, pieces)
    (given,) = given_to(np.array([(0.1, 0.2)]), SAVED, SITES, ASKED * PER_UNIT)
    assert blood.flow[4:].tolist() == pytest.approx([given, given, -given], rel=1e-9)
    fall = given / conducts(0.003, SHORTEST_OF_THE_SOLVE, OF_THE_BEDS)
    assert blood.pressure[6] - blood.pressure[7] == pytest.approx(fall, rel=1e-6)
    assert 1e-5 < fall < 0.1


def test_the_largest_imbalance_is_that_of_the_nodes_that_carry_blood() -> None:
    """The largest imbalance is taken over the nodes that are no venous roots and
    through whose pieces more than 1e-12 mm^3 per second runs, an attolitre: in an eye
    with so little blood that less runs through every node it is 0, and with a little
    more it is that of the nodes above that line and of no other."""
    points = [*ON_THE_TREES, BED_NODE]
    nodes, segments = tables(points, [*KEPT_SEGMENTS, *THREE_CAPILLARIES])
    given = given_to(np.array([(0.1, 0.2), (0.4, 0.2)]), SAVED, SITES, ASKED * PER_UNIT)
    assert 0.2 < given[0] / given.sum() < 0.4
    # through the bed node runs twice what the two roots are given together
    cases: list[tuple[float, list[int]]] = [
        (0.4e-12, []),
        (0.8e-12, [6]),
        (2e-12, [2, 6]),
        (8e-12, [1, 2, 6]),
    ]
    for given_together, counted in cases:
        blood_flow = BLOOD_FLOW * given_together / given.sum()
        blood = capillaries._solved(
            SITES, ASKED, TREE, blood_flow, PARAMS, nodes, segments, SAVED
        )
        leaving, through = balance(nodes, segments.assign(flow=blood.flow))
        assert [node for node in (1, 2, 6) if through[node] > CARRIES_BLOOD] == counted
        inflow = {root["node"]: root["inflow_mm3_s"] for root in blood.record["roots"]}
        out_of_balance = [
            abs(leaving[node] - (inflow.get(node) or 0.0)) / through[node] for node in counted
        ]
        largest = max(out_of_balance, default=0.0)
        assert blood.record["largest_imbalance"] == pytest.approx(largest, rel=1e-6, abs=0.0)
        # so little blood is the last digits of the pressures: no node balances exactly
        assert bool(largest > 0) == bool(counted) and largest < 1e-5


def test_a_network_is_solved_with_the_node_table_of_its_eye() -> None:
    """A kept segment that names a row which the node table does not have, or the
    segment of a root, and a node that stands at a row beyond the table, are refused:
    the pressures of the trees are those of the node table of the eye."""
    points = [*ON_THE_TREES, BED_NODE]
    pieces = [*KEPT_SEGMENTS, *THREE_CAPILLARIES]
    for wrong in (5, 0, 2):
        misnamed = [(0, 1, 0.020, ARTERY, KEPT, wrong), *pieces[1:]]
        with pytest.raises(ValueError, match="solved with the node table of its eye"):
            solved_by_hand(points, misnamed)
    with pytest.raises(ValueError, match="solved with the node table of its eye"):
        solved_by_hand([(0.0, 0.2, 0.010, 9), *points[1:]], pieces)


###########################################
# The fields of an eye, with their blood  #
###########################################


@pytest.fixture(scope="module")
def small_field_with_blood(capillary_eye: Eye, capillary_plan: Any) -> Network:
    """The network of the small field with its blood solved, as ``network`` gives it
    when it is asked for the flow."""
    state, table = capillary_eye
    centre, side = SMALL_FIELD
    return capillaries.network(state, table, centre, side, plan=capillary_plan, flow=True)


@pytest.fixture(scope="module")
def with_blood(
    request: pytest.FixtureRequest, small_field_with_blood: Network
) -> dict[str, Network]:
    """The four fields of the eye and the small field under the other rule for what a
    network draws, each as its network with the blood solved. The small field was built
    anew with its flow asked for; of the others the blood of the build that the session
    shares is solved, on a copy of that build."""
    made = {"small_field": small_field_with_blood}
    for name in UNDER_BOTH_RULES:
        if name not in made:
            made[name] = solved_on_a_copy(request.getfixturevalue(name))
    return made


def solved_on_a_copy(build: Any) -> Network:
    """The network of a build with its blood solved, on a copy of the build."""
    result: Network = capillaries._flow(dataclasses.replace(build, with_flow=True)).result
    return result


def from_a_file(value: Any) -> Any:
    """A value as a JSON file gives it back."""
    return json.loads(json.dumps(value))


def test_a_field_with_its_blood_is_the_field_without(
    small_field: Any, small_field_with_blood: Network, tmp_path: Path
) -> None:
    """Asked for its flow, the small field has the nodes, the pieces, the lumens and
    the labels that it has without: nothing but the three columns of the blood and the
    entry of the description that says how they were solved differs. It is a network
    of the format, with the speed that its flow gives, and comes back from its four
    files as it is. A field of which no flow is asked has solved none."""
    nodes, segments, meta, layer_grid = small_field_with_blood
    bare_nodes, bare_segments, bare_meta, bare_grid = small_field.result
    blood = ["flow", "speed"]
    pd.testing.assert_frame_equal(
        nodes.drop(columns="pressure"), bare_nodes.drop(columns="pressure"), check_exact=True
    )
    pd.testing.assert_frame_equal(
        segments.drop(columns=blood), bare_segments.drop(columns=blood), check_exact=True
    )
    assert list(nodes.columns) == list(bare_nodes.columns)
    assert list(segments.columns) == list(bare_segments.columns)
    assert list(meta) == list(bare_meta)
    assert {name: meta[name] for name in meta if name != "flow"} == {
        name: bare_meta[name] for name in bare_meta if name != "flow"
    }
    assert list(layer_grid) == list(bare_grid)
    for name, surface in bare_grid.items():
        assert np.array_equal(layer_grid[name], surface), name

    assert small_field.flow is None and small_field.with_flow is False
    assert bare_meta["flow"]["solved"] is False and set(bare_meta["flow"]) == {
        "solved",
        "note",
    }
    assert bare_nodes["pressure"].isna().all() and bare_segments["flow"].isna().all()
    assert meta["flow"]["solved"] is True
    assert np.isfinite(segments["flow"]).mean() > 0.97
    assert np.isfinite(nodes["pressure"]).mean() > 0.97

    interchange.validate(nodes, segments, meta, layer_grid)
    flow, speed, radius = columns(segments, "flow", "speed", "radius")
    known = np.isfinite(flow)
    assert np.array_equal(speed[known], np.abs(flow[known]) / (np.pi * radius[known] ** 2))
    assert np.isnan(speed[~known]).all() and (speed[known] >= 0).all()
    interchange.save(tmp_path / "field", nodes, segments, meta, layer_grid)
    back = interchange.load(tmp_path / "field")
    pd.testing.assert_frame_equal(back[0], nodes, check_exact=True)
    pd.testing.assert_frame_equal(back[1], segments, check_exact=True)
    assert back[2] == meta


def parts_of_the_solve(nodes: pd.DataFrame, segments: pd.DataFrame) -> tuple[int, np.ndarray]:
    """The pieces of a network that are no kept segments, sorted into the parts that
    hang together: the number of parts, and for every piece of the network the number
    of its part (-1 for a kept segment)."""
    a, b, role = columns(segments, "a", "b", "role")
    made = np.flatnonzero(role != KEPT)
    count = len(nodes)
    joined = sparse.coo_matrix((np.ones(len(made)), (a[made], b[made])), shape=(count, count))
    _, of_node = csgraph.connected_components(joined, directed=False)
    used, renumbered = np.unique(of_node[a[made]], return_inverse=True)
    part = np.full(len(segments), -1)
    part[made] = renumbered
    return len(used), part


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_every_piece_has_a_flow_or_lies_in_a_part_that_is_listed(
    fixture: str, with_blood: dict[str, Network]
) -> None:
    """Every kept segment has a flow. Of the pieces that are no kept segments, those
    that hang together are solved together: a part with a node of a kept vein has a
    flow in every piece and a pressure at every node, and a part without one has
    neither. The description counts the parts that are not solved, their pieces and
    their length, and no number of the blood is infinite. With what is solved and what
    is not, the field is a network of the format."""
    nodes, segments, meta, layer_grid = with_blood[fixture]
    interchange.validate(nodes, segments, meta, layer_grid)
    a, b, role, kind, flow = columns(segments, "a", "b", "role", "kind", "flow")
    pressure = nodes["pressure"].to_numpy()
    kept = role == KEPT
    assert np.isfinite(flow[kept]).all() and not np.isinf(flow).any()
    assert not np.isinf(pressure).any()
    on_vein = ends_of(len(nodes), a, b, kept & (kind == VEIN))
    on_kept = ends_of(len(nodes), a, b, kept)
    assert np.isfinite(pressure[on_kept]).all()

    count, part = parts_of_the_solve(nodes, segments)
    made = ~kept
    solved = np.isfinite(flow)
    drained = np.zeros(count, dtype=bool)
    drained[part[made & (on_vein[a] | on_vein[b])]] = True
    assert np.array_equal(solved[made], drained[part[made]])
    assert 0 < drained.sum() <= count
    # a node of a part that is not solved has no pressure unless a kept segment gives it
    of_lost = ends_of(len(nodes), a, b, made & ~solved)
    assert np.isnan(pressure[of_lost & ~on_kept]).all()
    assert np.isfinite(pressure[~of_lost]).all()

    unsolved = meta["flow"]["unsolved"]
    assert set(unsolved) == UNSOLVED_KEYS
    assert unsolved["parts"] == int((~drained).sum())
    assert unsolved["pieces"] == int((made & ~solved).sum())
    lost = length_in_space(nodes, segments)[made & ~solved].sum()
    assert unsolved["length_mm"] == pytest.approx(lost, rel=1e-9, abs=1e-12)
    # what is not solved is little, and lies at the border of what is saved
    assert unsolved["pieces"] < 0.03 * made.sum()


def balance(nodes: pd.DataFrame, segments: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """For every node of a network what leaves it through the solved pieces that are
    no kept segments, less what arrives through them, and the sum of the sizes of
    their flows (mm^3 per second)."""
    a, b, role, flow = columns(segments, "a", "b", "role", "flow")
    of_solve = (role != KEPT) & np.isfinite(flow)
    leaving, through = np.zeros(len(nodes)), np.zeros(len(nodes))
    np.add.at(leaving, a[of_solve], flow[of_solve])
    np.add.at(leaving, b[of_solve], -flow[of_solve])
    np.add.at(through, a[of_solve], np.abs(flow[of_solve]))
    np.add.at(through, b[of_solve], np.abs(flow[of_solve]))
    return leaving, through


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_blood_is_kept_at_every_node_of_the_solve(
    fixture: str, with_blood: dict[str, Network]
) -> None:
    """At every node of the solve that is no root, as much blood arrives as leaves, to
    1e-7 of what passes through the node; an arterial root passes on what it was
    given; and the largest imbalance of any node that is no venous root and carries
    blood is the one that the description states. A node at which a vessel ends
    because the field does carries none.

    One kind of node is held to 1e-5 instead: an end of a piece shorter than 0.1 um.
    The flow of a piece is its conductance times the difference of the pressures at
    its two ends, and a piece of a few nanometres conducts so well that the two differ
    in their last digits only, so its flow has seven digits where another has twelve
    (``hemo.solve``). The deep bed of the temporal field has four junctions within 20
    nm of each other where every row of the node table is drawn, and there a node is
    out of balance by 1e-7 of what passes; the other fields balance to 1e-9. The small
    field is held to 1e-7 at every node, under either rule for what is drawn."""
    nodes, segments, meta, _ = with_blood[fixture]
    a, b, role = columns(segments, "a", "b", "role")
    leaving, through = balance(nodes, segments)
    count = len(nodes)
    roots = meta["flow"]["roots"]
    is_root = np.zeros(count, dtype=bool)
    is_root[[root["node"] for root in roots]] = True
    venous = np.zeros(count, dtype=bool)
    venous[[root["node"] for root in roots if root["vessel"] == VEIN]] = True
    given = np.zeros(count)
    for root in roots:
        if root["vessel"] == ARTERY and root["solved_mmhg"] is not None:
            given[root["node"]] = root["inflow_mm3_s"]

    carries = through > CARRIES_BLOOD
    inner = carries & ~is_root
    assert inner.sum() > 10_000
    hardly_long = (role != KEPT) & (length_in_space(nodes, segments) < HARDLY_A_LENGTH)
    kept_to = np.where(ends_of(count, a, b, hardly_long), 1e-5, 1e-7) * through
    assert (np.abs(leaving[inner]) <= kept_to[inner]).all()
    if fixture in SMALL_UNDER_BOTH_RULES:
        assert (np.abs(leaving[inner]) <= 1e-7 * through[inner]).all()
    fed = carries & is_root & ~venous
    assert (np.abs(leaving[fed] - given[fed]) <= kept_to[fed]).all()
    busy = carries & ~venous
    largest = float((np.abs(leaving[busy] - given[busy]) / through[busy]).max())
    assert meta["flow"]["largest_imbalance"] == pytest.approx(largest, rel=1e-4)
    assert 0 < largest < 1e-5

    # an end of a vessel that is no root carries nothing: nothing runs through a cut
    made = role != KEPT
    ends = np.bincount(np.r_[a[made], b[made]], minlength=count)
    on_kept = ends_of(count, a, b, role == KEPT)
    cut = (ends == 1) & ~on_kept & (through > 0)
    assert cut.any() and through[cut].max() < CARRIES_BLOOD


def pressures_of_the_trees(table: pd.DataFrame, blood_flow: float) -> np.ndarray:
    """The pressure of the two trees at every row of a node table, stated a second
    time: from the roots outward, each row from the pressure of its parent."""
    x, y, parent, radius, vtype, flow = columns(
        table, "x", "y", "parent", "radius", "vtype", "flow"
    )
    artery = vtype == ARTERY
    per_unit = blood_flow / flow[(parent < 0) & artery].sum()
    pressure = np.where(artery, AT_THE_ARTERIAL_ROOT, AT_THE_VENOUS_ROOT)
    pressure = np.where(parent < 0, pressure, np.nan)
    waiting = np.flatnonzero(parent >= 0)
    while len(waiting):
        ready = waiting[np.isfinite(pressure[parent[waiting]])]
        assert len(ready)
        up = parent[ready]
        length = np.hypot(x[ready] - x[up], y[ready] - y[up])
        over = flow[ready] * per_unit / conducts(radius[ready], length, OF_THE_TREES)
        pressure[ready] = pressure[up] + np.where(artery[ready], -over, over)
        waiting = waiting[np.isnan(pressure[waiting])]
    return pressure


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_the_kept_segments_carry_the_flow_and_the_pressure_of_their_trees(
    fixture: str, with_blood: dict[str, Network], capillary_eye: Eye, small_field: Any
) -> None:
    """A kept segment carries the flow of its row of the node table, scaled so that
    the arterial root of the eye carries its blood flow: away from the parent in an
    artery, towards it in a vein. A node that stands at a row has the pressure of its
    tree there, which falls from 62 mmHg in the arteries and rises from 18 mmHg in the
    veins, and a node inside a segment the pressure between its two ends by the share
    of the length; so along every kept piece the pressure falls as its blood runs."""
    _, table = capillary_eye
    nodes, segments, meta, _ = with_blood[fixture]
    blood_flow = small_field.layers.traits["blood_flow"] / 60.0
    assert meta["flow"]["blood_flow_mm3_s"] == blood_flow
    assert 0.3 < blood_flow < 1.5
    a, b, role, kind, flow, on_row = columns(
        segments, "a", "b", "role", "kind", "flow", "tree_segment"
    )
    kept = role == KEPT
    of_table = table["flow"].to_numpy()
    root = (table["parent"].to_numpy() < 0) & (table["vtype"].to_numpy() == ARTERY)
    per_unit = blood_flow / of_table[root].sum()
    sign = np.where(kind[kept] == ARTERY, 1.0, -1.0)
    assert flow[kept].tolist() == pytest.approx(
        (sign * of_table[on_row[kept]] * per_unit).tolist(), rel=1e-13
    )
    assert (flow[kept & (kind == ARTERY)] > 0).all() and (
        flow[kept & (kind == VEIN)] < 0
    ).all()
    assert (kept & (kind == ARTERY)).sum() > 100 and (kept & (kind == VEIN)).sum() > 100

    of_tree = pressures_of_the_trees(table, blood_flow)
    x, y, pressure, at_row = columns(nodes, "x", "y", "pressure", "tree_node")
    on_kept = ends_of(len(nodes), a, b, kept)
    stands = on_kept & (at_row >= 0)
    assert stands.sum() > 100
    assert pressure[stands].tolist() == pytest.approx(
        of_tree[at_row[stands]].tolist(), abs=1e-9
    )
    # a node inside a segment: between the parent of the row and the row, by its place
    parent = table["parent"].to_numpy()
    of_x, of_y = table["x"].to_numpy(), table["y"].to_numpy()
    inside = np.flatnonzero(kept & (at_row[b] < 0))
    assert len(inside) > 100
    low, up = on_row[inside], parent[on_row[inside]]
    whole = np.hypot(of_x[low] - of_x[up], of_y[low] - of_y[up])
    share = np.hypot(x[b[inside]] - of_x[up], y[b[inside]] - of_y[up]) / whole
    assert share.min() > 0 and share.max() < 1
    between_the_rows = of_tree[up] + share * (of_tree[low] - of_tree[up])
    assert pressure[b[inside]].tolist() == pytest.approx(between_the_rows.tolist(), abs=1e-9)
    # the pressure falls from a to b in an artery and from b to a in a vein
    fall = (pressure[a] - pressure[b])[kept]
    assert (fall * sign > 0).all()
    arteries, veins = (
        pressure[ends_of(len(nodes), a, b, kept & (kind == ARTERY))],
        pressure[ends_of(len(nodes), a, b, kept & (kind == VEIN))],
    )
    assert 18.0 < veins.min() and arteries.max() < 62.0
    assert np.median(arteries) > np.median(veins) + 5.0


@pytest.mark.parametrize("fixture", SMALL_UNDER_BOTH_RULES)
def test_the_roots_of_a_field_are_given_what_the_tissue_nearest_to_them_asks_for(
    fixture: str,
    with_blood: dict[str, Network],
    capillary_eye: Eye,
    request: pytest.FixtureRequest,
) -> None:
    """The roots of the description are the nodes of the kept segments on which a
    piece that is no kept segment stands, venous on a vein and arterial on an artery,
    in the order of the nodes. An arterial root is given the demand of the tissue
    sites of the eye, spread by the kernel and scaled as the flows of the trees are,
    over the cells of the grid over what is saved that lie nearest to it; a venous
    root is given nothing, and holds the pressure of its tree. It is asked under both
    rules for what a network draws of the node table."""
    state, table = capillary_eye
    nodes, segments, meta, _ = with_blood[fixture]
    a, b, role, kind = columns(segments, "a", "b", "role", "kind")
    count = len(nodes)
    kept = role == KEPT
    touched = ends_of(count, a, b, ~kept)
    on_vein = ends_of(count, a, b, kept & (kind == VEIN))
    on_artery = ends_of(count, a, b, kept & (kind == ARTERY))
    assert not (on_vein & on_artery).any()
    roots = meta["flow"]["roots"]
    listed = np.array([root["node"] for root in roots])
    vessel = np.array([root["vessel"] for root in roots])
    assert listed.tolist() == np.flatnonzero(touched & (on_vein | on_artery)).tolist()
    assert np.array_equal(vessel == VEIN, on_vein[listed])
    assert (vessel == ARTERY).sum() > 20 and (vessel == VEIN).sum() > 20
    x, y, pressure = columns(nodes, "x", "y", "pressure")
    for root in roots:
        assert set(root) == ROOT_KEYS
        assert (root["x"], root["y"]) == (x[root["node"]], y[root["node"]])
        assert root["tree_mmhg"] == pressure[root["node"]]
        if root["vessel"] == VEIN:
            assert root["inflow_mm3_s"] is None and root["solved_mmhg"] == root["tree_mmhg"]
        else:
            assert root["inflow_mm3_s"] >= 0

    arterial = listed[vessel == ARTERY]
    of_table = table["flow"].to_numpy()
    of_root = (table["parent"].to_numpy() < 0) & (table["vtype"].to_numpy() == ARTERY)
    per_unit = meta["flow"]["blood_flow_mm3_s"] / of_table[of_root].sum()
    sites, asked = np.asarray(state["pts"], dtype=float), plexus.site_demand(state)
    saved = request.getfixturevalue(fixture).saved
    near = (np.abs(sites[:, 0] - sum(saved[:2]) / 2) < 2.0) & (
        np.abs(sites[:, 1] - sum(saved[2:]) / 2) < 2.0
    )
    given = given_to(
        np.column_stack([x[arterial], y[arterial]]),
        saved,
        sites[near],
        asked[near] * per_unit,
    )
    inflow = np.array([root["inflow_mm3_s"] for root in roots if root["vessel"] == ARTERY])
    assert inflow.tolist() == pytest.approx(given.tolist(), rel=1e-9, abs=1e-18)
    # together the roots are given what the tissue of the saved square asks for: about
    # its share of the blood of the eye by its share of the demand
    grid = cells(saved)
    assert len(grid) == 115 * 115
    whole = asked_at(grid, sites[near], asked[near] * per_unit).sum() * CELL**2
    assert inflow.sum() == pytest.approx(whole, rel=1e-9)
    assert 0.002 < inflow.sum() / meta["flow"]["blood_flow_mm3_s"] < 0.05
    # the sum of all that the sites ask for is what the arterial root carries
    assert asked.sum() == pytest.approx(of_table[of_root].sum(), rel=1e-12)


@pytest.mark.parametrize("fixture", SMALL_UNDER_BOTH_RULES)
def test_the_law_holds_in_every_solved_piece_of_a_field(
    fixture: str, with_blood: dict[str, Network]
) -> None:
    """Through every solved piece that is no kept segment runs its conductance times
    the fall of the pressure from its node a to its node b: Poiseuille's law with the
    lumen of the piece, its length in space and the haematocrit of the beds. The
    pressure of an arterial root is there the one that the solve needs, which the
    description lists; a venous root holds that of its tree."""
    nodes, segments, meta, _ = with_blood[fixture]
    a, b, role, radius, flow = columns(segments, "a", "b", "role", "radius", "flow")
    of_solve = np.flatnonzero((role != KEPT) & np.isfinite(flow))
    needed = nodes["pressure"].to_numpy().copy()
    for root in meta["flow"]["roots"]:
        if root["vessel"] == ARTERY:
            solved = root["solved_mmhg"]
            needed[root["node"]] = np.nan if solved is None else solved
    length = np.maximum(length_in_space(nodes, segments), SHORTEST_OF_THE_SOLVE)[of_solve]
    conductance = conducts(radius[of_solve], length, OF_THE_BEDS)
    first, second = needed[a[of_solve]], needed[b[of_solve]]
    assert np.isfinite(first).all() and np.isfinite(second).all()
    by_the_law = conductance * (first - second)
    slack = 1e-11 * conductance * (np.abs(first) + np.abs(second))
    assert (np.abs(flow[of_solve] - by_the_law) <= slack).all()
    assert len(of_solve) > 30_000 and np.abs(flow[of_solve]).max() > 1e-6
    # blood runs through the beds, and at nearly every arterial root into them
    arterial = [root for root in meta["flow"]["roots"] if root["vessel"] == ARTERY]
    solved_roots = [root for root in arterial if root["solved_mmhg"] is not None]
    assert len(solved_roots) > 0.8 * len(arterial)
    assert all(math.isfinite(root["solved_mmhg"]) for root in solved_roots)


@pytest.mark.parametrize("fixture", UNDER_BOTH_RULES)
def test_the_description_says_how_the_blood_was_solved(
    fixture: str, with_blood: dict[str, Network], request: pytest.FixtureRequest
) -> None:
    """The description of a network with its blood has, under ``flow``, the keys of
    the format: that it was solved and a note on how, the blood flow of the eye, the
    haematocrits, the pressures at the roots of the trees, the layer without red
    cells, every root with what it was given and both its pressures, the share of
    arterial roots whose tree has less pressure than the solve needs, the share of
    venous roots that give blood, the largest imbalance and what was not solved. It
    comes back from a JSON file as it is, and the shares are those of its roots. In
    every field the solve needs more pressure than the tree has at some arterial root;
    with stems drawn it can be at every one of them, as it is at the edge of the nerve
    head."""
    nodes, segments, meta, _ = with_blood[fixture]
    said = meta["flow"]
    assert set(said) == FLOW_KEYS and said["solved"] is True
    assert from_a_file(said) == said
    note = said["note"]
    assert isinstance(note, str)
    for word in ("Poiseuille", "conserved", "uneven", "field proper", "red cells"):
        assert word in note, word
    params = request.getfixturevalue(fixture).params
    assert said["haematocrit"] == list(params["haematocrit"]) == [OF_THE_TREES, OF_THE_BEDS]
    assert said["artery_pressure_mmhg"] == params["artery_pressure"] == AT_THE_ARTERIAL_ROOT
    assert said["vein_pressure_mmhg"] == params["vein_pressure"] == AT_THE_VENOUS_ROOT
    assert said["cell_free_layer_um"] == params["cell_free_layer"] == 0.9
    assert set(said["unsolved"]) == UNSOLVED_KEYS

    roots = said["roots"]
    assert [root["node"] for root in roots] == sorted({root["node"] for root in roots})
    arterial = [root for root in roots if root["vessel"] == ARTERY]
    venous = [root for root in roots if root["vessel"] == VEIN]
    assert len(arterial) + len(venous) == len(roots) and len(arterial) > 10 < len(venous)
    solved = [root for root in arterial if root["solved_mmhg"] is not None]
    below = sum(root["tree_mmhg"] < root["solved_mmhg"] for root in solved) / len(solved)
    assert said["roots_below"] == pytest.approx(below, rel=1e-12) and 0 < below <= 1

    leaving, _ = balance(nodes, segments)
    out_of = leaving[[root["node"] for root in venous]]
    giving = float((out_of > 1e-9 * np.abs(out_of).max()).mean())
    assert said["veins_giving"] == pytest.approx(giving, abs=1e-12) and giving < 0.5
    # the veins take back what the arterial roots of the solved parts were given
    given = sum(root["inflow_mm3_s"] for root in solved)
    assert -out_of.sum() == pytest.approx(given, rel=1e-6)


@pytest.mark.parametrize("fixture", SMALL_UNDER_BOTH_RULES)
def test_the_measuring_functions_read_the_blood_of_a_field(
    fixture: str, with_blood: dict[str, Network]
) -> None:
    """The functions that measure flow on a network of the format read a field of the
    package with its blood, with stems and without: blood is kept at the nodes of the
    solve, the roots of the veins that give blood and the arterial roots with a solved
    piece are those of the description, and the capillaries of every bed have a
    speed."""
    nodes, segments, meta, layer_grid = with_blood[fixture]
    net = capillary_anatomy.network(nodes, segments, meta, layer_grid)
    kept = capillary_anatomy.flow_balance(net, tolerance=1e-7)
    assert kept["nodes"] > 5000 and kept["out_of_balance"] == 0
    roots = meta["flow"]["roots"]
    venous = [root for root in roots if root["vessel"] == VEIN]
    solved = [
        root for root in roots if root["vessel"] == ARTERY and root["solved_mmhg"] is not None
    ]
    ties = capillary_anatomy.ties_against_the_flow(net, with_margin=True)
    assert ties["vein_roots"] == len(venous) and ties["artery_roots"] == len(solved)
    assert ties["vein_roots_giving_share"] == pytest.approx(meta["flow"]["veins_giving"])
    assert capillary_anatomy.pressures(net)["roots_below"] == meta["flow"]["roots_below"]
    beds = capillary_anatomy.capillary_flow(net)["beds"]
    for label in (1, 2, 3):
        assert beds.loc[label, "vessels"] > 100
        assert 0 < beds.loc[label, "speed_mm_s"] < 50
        assert beds.loc[label, "red_cell_speed_mm_s"] > beds.loc[label, "speed_mm_s"]


@pytest.mark.parametrize("fixture", WITH_STEMS)
def test_the_stems_of_a_field_are_solved_with_its_beds(
    fixture: str, request: pytest.FixtureRequest, capillary_eye: Eye
) -> None:
    """In a field that is built with kept segments and stems, whatever the default, a
    stem is drawn and is no kept segment: the solve takes it with the beds. The node
    at which a stem leaves a kept segment is a root of the kind of both, arterial on
    an artery and venous on a vein, and nearly all the blood that the field is given
    enters at the feet of its arterial stems. Through every solved piece of a stem
    runs what Poiseuille's law gives for its lumen, its length in space and the
    haematocrit of the beds, between the pressures of the solve; with the haematocrit
    of the vessels of the node table it would be more than a tenth less. A node of a
    stem that is no node of a kept segment has the pressure of the solve and not that
    of the tree at the row where it stands, and a piece of a stem carries what the beds
    beyond it take, not the flow of its row of the node table."""
    _, table = capillary_eye
    nodes, segments, meta, _ = solved_on_a_copy(request.getfixturevalue(fixture))
    assert meta["drawn"]["rule"] == "stems"
    a, b, role, kind, radius, flow, on_row = columns(
        segments, "a", "b", "role", "kind", "radius", "flow", "tree_segment"
    )
    pressure, at_row = columns(nodes, "pressure", "tree_node")
    count = len(nodes)
    stem, kept = role == STEM, role == KEPT
    assert stem.sum() > 300 and np.isin(kind[stem], (ARTERY, VEIN)).all()
    solved = stem & np.isfinite(flow)
    assert solved.sum() > 0.95 * stem.sum()

    # the foot of a stem is a root, of the kind of the stem and of the kept segment
    on_stem, on_kept = ends_of(count, a, b, stem), ends_of(count, a, b, kept)
    feet = np.flatnonzero(on_stem & on_kept)
    of_roots = {root["node"]: root for root in meta["flow"]["roots"]}
    assert len(feet) > 30 and set(feet.tolist()) <= set(of_roots)
    for vessel in (ARTERY, VEIN):
        of_stems = ends_of(count, a, b, stem & (kind == vessel))
        of_kept = ends_of(count, a, b, kept & (kind == vessel))
        here = feet[of_stems[feet]]
        assert len(here) > 15 and of_kept[here].all()
        assert all(of_roots[node]["vessel"] == vessel for node in here.tolist())
    given = {
        node: root["inflow_mm3_s"]
        for node, root in of_roots.items()
        if root["vessel"] == ARTERY
    }
    at_the_feet = sum(inflow for node, inflow in given.items() if on_stem[node])
    assert at_the_feet > 0.9 * sum(given.values())

    # the law, with the haematocrit of the beds and the pressures of the solve
    needed = pressure.copy()
    for node, root in of_roots.items():
        if root["vessel"] == ARTERY:
            needed[node] = np.nan if root["solved_mmhg"] is None else root["solved_mmhg"]
    length = np.maximum(length_in_space(nodes, segments), SHORTEST_OF_THE_SOLVE)[solved]
    fall = needed[a[solved]] - needed[b[solved]]
    assert np.isfinite(fall).all()
    by_the_law = conducts(radius[solved], length, OF_THE_BEDS) * fall
    slack = (
        1e-11
        * conducts(radius[solved], length, OF_THE_BEDS)
        * (np.abs(needed[a[solved]]) + np.abs(needed[b[solved]]))
    )
    assert (np.abs(flow[solved] - by_the_law) <= slack).all()
    runs = np.abs(flow[solved]) > CARRIES_BLOOD
    assert runs.sum() > 0.9 * solved.sum()
    as_in_a_tree = conducts(radius[solved], length, OF_THE_TREES) * fall
    assert (np.abs(as_in_a_tree[runs]) < 0.9 * np.abs(flow[solved][runs])).all()

    # the pressure of the solve, where a tree has another at the same row
    blood_flow = meta["flow"]["blood_flow_mm3_s"]
    of_tree = pressures_of_the_trees(table, blood_flow)
    stands = on_stem & ~on_kept & (at_row >= 0) & np.isfinite(pressure)
    apart = np.abs(pressure[stands] - of_tree[at_row[stands]])
    assert stands.sum() > 50 and np.median(apart) > 0.3 and (apart > 1e-9).mean() > 0.95
    # and not the flow of the row on whose segment the piece lies
    of_table = table["flow"].to_numpy()
    root = (table["parent"].to_numpy() < 0) & (table["vtype"].to_numpy() == ARTERY)
    of_row = of_table[on_row[solved]] * blood_flow / of_table[root].sum()
    assert (np.abs(np.abs(flow[solved]) - of_row) > 1e-9 * of_row).mean() > 0.95
    # while a kept piece of the same field carries the flow of its row
    sign = np.where(kind[kept] == ARTERY, 1.0, -1.0)
    carried = sign * of_table[on_row[kept]] * blood_flow / of_table[root].sum()
    assert flow[kept].tolist() == pytest.approx(carried.tolist(), rel=1e-13)


def test_the_blood_of_a_field_is_the_same_however_numpy_reports_and_changes_nothing(
    small_field: Any, small_field_with_blood: Network, capillary_eye: Eye
) -> None:
    """Solved a second time on the build that the session shares, while numpy raises
    wherever it would warn or say nothing, as a simulation sets it, the blood of the
    small field is the blood of the field that was built with its flow asked for, to
    the last bit. The solve changes neither the growth state nor the node table nor
    the network that stood, and draws from no generator."""
    state, table = capillary_eye
    nodes, segments, meta, _ = small_field_with_blood
    sites, weight = state["pts"].copy(), state["mesh"]["weight"].copy()
    rows = table.copy(deep=True)
    bare = [part.copy(deep=True) for part in small_field.result[:2]]
    numpy_before = np.random.get_state()
    with np.errstate(all="raise"):
        again = capillaries._flow(dataclasses.replace(small_field, with_flow=True))
    assert np.random.get_state()[1].tobytes() == numpy_before[1].tobytes()
    assert again is not small_field and small_field.flow is None
    pd.testing.assert_frame_equal(again.result[0], nodes, check_exact=True)
    pd.testing.assert_frame_equal(again.result[1], segments, check_exact=True)
    assert again.result[2] == meta
    assert again.flow.record == meta["flow"]
    assert again.flow.flow.tobytes() == segments["flow"].to_numpy().tobytes()
    assert again.flow.pressure.tobytes() == nodes["pressure"].to_numpy().tobytes()

    assert np.array_equal(state["pts"], sites)
    assert np.array_equal(state["mesh"]["weight"], weight)
    pd.testing.assert_frame_equal(table, rows, check_exact=True)
    pd.testing.assert_frame_equal(small_field.result[0], bare[0], check_exact=True)
    pd.testing.assert_frame_equal(small_field.result[1], bare[1], check_exact=True)
    assert small_field.result[2]["flow"]["solved"] is False


def test_a_field_with_its_blood_is_the_same_bytes_from_every_process(
    small_field_with_blood: Network, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """The four files of the small field with its blood are byte for byte the same from
    two fresh processes that hash their text otherwise (``PYTHONHASHSEED`` 0 and 4242)
    and from this process, which was given the plan of the eye: the solve numbers its
    nodes and its roots by nothing that the order of a set or a dictionary decides, and
    what it records of itself stands in one order."""
    endings = ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json")
    interchange.save(tmp_path / "here", *small_field_with_blood)
    centre, side = SMALL_FIELD
    for seed in ("0", "4242"):
        field_in_a_process(
            capillary_eye_file,
            centre,
            side,
            tmp_path / f"apart_{seed}",
            flow=True,
            PYTHONHASHSEED=seed,
        )
    here = {ending: Path(f"{tmp_path / 'here'}{ending}").read_bytes() for ending in endings}
    assert all(len(held) > 10_000 for held in here.values())
    assert b'"solved": true' in here[".json"]
    for apart in ("apart_0", "apart_4242"):
        for ending, held in here.items():
            assert Path(f"{tmp_path / apart}{ending}").read_bytes() == held, apart + ending


def test_a_field_refuses_what_its_blood_cannot_be_solved_with(
    capillary_eye: Eye, capillary_plan: Any
) -> None:
    """Whether the flow is solved is said with True or False. Where it is asked for, a
    growth state without the tissue of an eye, a kernel of the demand without a reach
    and a haematocrit that is no share of the blood are refused with ``ValueError``,
    each by its name and before anything is built; where it is not asked for, the
    parameters of the blood are not read."""
    state, table = capillary_eye
    centre, side = (2.0, 0.6), 0.5
    no_answers: list[Any] = ["yes", 1, 0, None, "False"]
    for no_answer in no_answers:
        with pytest.raises(ValueError, match="said with True or False"):
            capillaries.network(
                state, table, centre, side, plan=capillary_plan, flow=no_answer
            )

    told = ("seed", "anat", "params", "done", "step", "time_days")
    without_tissue = {name: state[name] for name in told}
    for not_grown in (without_tissue, {**without_tissue, "pts": state["pts"]}):
        with pytest.raises(ValueError, match="what the tissue of its eye asks for"):
            capillaries.network(
                not_grown, table, centre, side, plan=capillary_plan, flow=True
            )
        # before anything is built: where the build of a field begins
        with pytest.raises(ValueError, match="what the tissue of its eye asks for"):
            capillaries._begin(
                not_grown, table, centre, side, None, None, capillary_plan, True, None
            )
        assert not capillaries._begin(
            not_grown, table, centre, side, None, None, capillary_plan, False, None
        ).with_flow
    refused: list[tuple[dict[str, Any], str]] = [
        ({"demand_kernel": 0.0}, "'demand_kernel' .* length above 0 mm"),
        ({"demand_kernel": -0.35}, "'demand_kernel'"),
        ({"haematocrit": (0.42, 1.0)}, "'haematocrit' .* from 0 to below 1"),
        ({"haematocrit": (-0.1, 0.36)}, "'haematocrit'"),
        ({"haematocrit": (42.0, 36.0)}, "'haematocrit'"),
    ]
    for params, words in refused:
        with pytest.raises(ValueError, match=words):
            capillaries.network(state, table, centre, side, params=params, flow=True)
        build = capillaries._begin(
            state, table, centre, side, params, None, None, False, None
        )
        assert build.with_flow is False and build.params[next(iter(params))] != (
            capillaries.PARAMS[next(iter(params))]
        )
    build = capillaries._begin(
        state, table, centre, side, None, None, capillary_plan, np.True_, None
    )
    assert build.with_flow is True and build.flow is None
    assert capillaries._STEPS[-1] is capillaries._flow


#############################################################
# The reference: the solve of the package on the networks  #
# of the prototype, against the flow that was measured     #
#############################################################


def the_reference(*names: str) -> None:
    """Skip a test where a file of the reference that it needs is not in the data
    directory. A file that is there with other bytes is found where it is read."""
    absent = sources.missing(names)
    if absent:
        more = f" and {len(absent) - 1} more" if len(absent) > 1 else ""
        pytest.skip(f"not in the data directory: {sources.directory() / absent[0]}{more}")


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_solve_of_the_package_is_the_solve_that_was_measured(seed: int) -> None:
    """The flow of the pattern of the beds was measured with a solve that was run on
    the networks that the prototype saved. Run on the same network, as tables of the
    format, with the eye that the network was built on and the blood flow that the
    prototype gave it, the solve of the package gives the flow that the measurement
    saved: in every piece that is not drawn to a millionth of the largest flow, with
    the same pieces not solved and the same pressure at every node off the drawn
    vessels. Its record has the roots, the shares and the pressures that the
    measurement recorded, and the network with its blood is a network of the format.

    What the two differ in is the last digits of a sparse solve of the same equations
    with the nodes in another order, so this is asked wherever the reference is."""
    flow_file = f"measurement/flow/combined_{seed}_fovea3_flow.npz"
    record_file = f"measurement/flow/combined_{seed}_fovea3.json"
    the_reference(
        *sources.MODULE_FILES.values(),
        f"cache/eye{seed}.pkl",
        *sources.network_files(seed),
        flow_file,
        record_file,
    )
    state, table = sources.cached_eye(seed)
    nodes, segments, meta = convert.as_format(sources.network_prefix(seed), state, table)
    layers = sources.reference_layers(seed, state)
    blood_flow = layers.traits["blood_flow"] / 60.0
    assert blood_flow == meta["traits"]["blood_flow_ul_min"] / 60.0
    params = capillaries.parameters(sources.pinned_parameters())
    (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2 + sources.MARGIN
    blood = capillaries._solved(
        state["pts"],
        plexus.site_demand(state),
        table,
        blood_flow,
        params,
        nodes,
        segments,
        (cx - half, cx + half, cy - half, cy + half),
    )

    measured = np.load(sources.verified(flow_file))
    not_drawn = np.flatnonzero(segments["role"].to_numpy() != KEPT)
    # the measurement saved its flows for the pieces that are not drawn, by their rows
    # in the prototype's file and from the first to the second node as they stand there
    row, turned = segments.attrs["row"][not_drawn], segments.attrs["turned"][not_drawn]
    at = np.full(len(segments), -1)
    at[measured["segment"]] = np.arange(len(measured["segment"]))
    assert len(measured["segment"]) == len(not_drawn) > 120_000 and (at[row] >= 0).all()
    theirs = np.where(turned, -1.0, 1.0) * measured["flow"][at[row]]
    ours = blood.flow[not_drawn]
    assert np.array_equal(np.isnan(ours), np.isnan(theirs))
    largest = np.nanmax(np.abs(theirs))
    assert np.nanmax(np.abs(ours - theirs)) <= 1e-6 * largest
    assert 100 < np.isnan(theirs).sum() < 0.01 * len(theirs) and largest > 1e-4

    kept = segments["role"].to_numpy() == KEPT
    a, b = columns(segments, "a", "b")
    off = ~ends_of(len(nodes), a, b, kept)
    their_pressure = measured["pressure"][nodes.attrs["row"]]
    assert np.array_equal(np.isnan(blood.pressure[off]), np.isnan(their_pressure[off]))
    assert np.nanmax(np.abs(blood.pressure[off] - their_pressure[off])) < 1e-6
    assert np.isfinite(blood.pressure[~off]).all()

    recorded = json.loads(sources.read(record_file))
    (case,) = (block for name, block in recorded["cases"].items() if name.startswith("A:"))
    roots = blood.record["roots"]
    arterial = [root for root in roots if root["vessel"] == ARTERY]
    venous = [root for root in roots if root["vessel"] == VEIN]
    assert len(arterial) == recorded["roots"]["arterial"] > 400
    assert len(venous) == recorded["roots"]["venous"] > 400
    solved = [root for root in arterial if root["solved_mmhg"] is not None]
    not_solved = case["not_solved"]["arterial_roots_in_such_parts"]
    assert len(arterial) - len(solved) == not_solved > 0
    inflow = np.array([root["inflow_mm3_s"] for root in arterial])
    assert 60 * inflow.sum() == pytest.approx(
        recorded["demand"]["total_inflow_ul_min"], rel=1e-4
    )
    of_roots = case["arterial_roots"]
    needed = np.array([root["solved_mmhg"] for root in solved])
    given = np.array([root["inflow_mm3_s"] for root in solved])
    tree = np.array([root["tree_mmhg"] for root in solved])
    assert np.average(needed, weights=given) == pytest.approx(
        of_roots["solved_pressure_mmhg (weighted by inflow)"]["mean"], rel=1e-4
    )
    assert needed.max() == pytest.approx(of_roots["highest_solved_pressure_mmhg"], rel=1e-4)
    assert np.average(tree, weights=given) == pytest.approx(
        of_roots["tree_pressure_there_mmhg (weighted by inflow)"]["mean"], rel=1e-4
    )
    assert blood.record["roots_below"] == pytest.approx(
        of_roots["share_of_roots_whose_tree_pressure_lies_below_the_solved_one"], rel=1e-4
    )
    assert blood.record["veins_giving"] == pytest.approx(
        case["venous_roots"]["share_that_give_blood_to_the_bed"], rel=1e-4
    )
    assert blood.record["largest_imbalance"] < 1e-7
    assert blood.record["unsolved"]["pieces"] == int(np.isnan(theirs).sum())

    speed = np.abs(blood.flow) / (np.pi * segments["radius"].to_numpy() ** 2)
    with_blood = (
        nodes.assign(pressure=blood.pressure),
        segments.assign(flow=blood.flow, speed=speed),
        {**meta, "flow": blood.record},
    )
    interchange.validate(*with_blood)
    # the drawn vessels: every one with the flow of its row, by the sign of its type
    kind, flow = with_blood[1]["kind"].to_numpy(), blood.flow
    assert (flow[kept & (kind == ARTERY)] > 0).all() and (
        flow[kept & (kind == VEIN)] < 0
    ).all()
