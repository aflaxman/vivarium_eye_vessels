"""The plan of an eye: the drawn table, terminals and twigs, pathways, and three draws.

Small trees are drawn by hand, so that every terminal, every twig and every flow is known
before the plan is asked. Three eyes are grown on a coarse plexus for what holds of any
eye: flows that add up, the shares of the kinds, a venule for the deep bed everywhere.
The rules by which a terminal is named and a number is drawn are stated here a second
time, hash for hash.
"""

import ast
import copy
import json
import random
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    geometry,
    interchange,
    network,
    plexus,
    tissue,
    wiring,
)
from vivarium_eye_vessels.retina.layers import LAYER_PARAMS, SIDE_TREE_LAYERS, Layers

SEED = 11
# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
GROWN_SEEDS = (11, 12, 13)

# What a rule for what is drawn returns, what the plan makes of it, and what it says of a
# pathway: stated a second time.
DRAWN_COLUMNS = "x y parent radius vtype site node segment role along flow".split()
TABLE_COLUMNS = (
    "x y parent radius vtype site node segment role along children twig flow".split()
)
PATHWAY_COLUMNS = "terminal vessel kind widened flow x y begin_x begin_y name".split()
WHOLE = {"parent", "vtype", "site", "node", "segment", "role", "children", "twig"}
# The kinds of a venous pathway in the order of their shares, and those shares.
VENOUS_KINDS = ("S", "SI", "SID", "ID", "I", "D", "SD")
VENOUS_SHARES = (0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01)
FED_STRAIGHT = 0.21

# The plan of SEED on the coarse plexus as this version makes it: what is drawn for its
# pathways and for its tissue. Flows are mm^3 per second, distances mm. A change that is
# not meant to alter the eyes leaves it; one that is meant to measures it again.
THE_PLAN_OF_THE_SEED: dict[str, Any] = dict(
    pathways=2769,
    arterial=1396,
    kinds={"D": 43, "I": 352, "ID": 257, "S": 265, "SD": 207, "SI": 1295, "SID": 350},
    widened=340,
    first_names=(4498437872993637605, 2751547895560175349, 3355888456008386483),
    last_names=(5401667118621594719, 4104406548305816838, 2570188332258225276),
    first_flow=0.00022664843846894358,
    largest_flow=0.003895520036184968,
    last_begin_from_its_terminal=(-0.07335082974275942, 0.06001945456857971),
    mean_begin_from_its_terminal=0.11255356140024562,
    artery_on_top=(True, True, True, False, True, False, False, True),
    course_draws=(
        0.1023943861938843,
        0.1625696557081403,
        0.6673361879322678,
        0.9135736570881895,
    ),
    warp=(0.5362609900632354, -0.10032810675680527),
)

# A trunk that forks twice, by the names of its rows: parent, x and y (mm), flow (mm^2 of
# tissue), vessel type, tissue site. Under the first fork hangs a chain of three short
# rows and beyond the second a chain of two, so that the terminal with the shortest way
# is not the one with the fewest rows between. Beside the trunk stands a vein of one
# segment.
TRUNK: dict[str, tuple[str | None, float, float, float, int, int]] = {
    "root": (None, 0.0, 0.0, 10.0, ARTERY, 100),
    "trunk": ("root", 1.0, 0.0, 10.0, ARTERY, 101),
    "fork": ("trunk", 2.0, 0.0, 9.0, ARTERY, 102),
    "up_1": ("fork", 2.0, 0.2, 4.0, ARTERY, -1),
    "up_2": ("up_1", 2.0, 0.4, 4.0, ARTERY, -1),
    "up_end": ("up_2", 2.0, 0.6, 3.0, ARTERY, 103),
    "second": ("fork", 3.0, 0.0, 4.0, ARTERY, 104),
    "down_end": ("second", 3.0, -1.0, 1.0, ARTERY, 105),
    "on": ("second", 3.1, 0.0, 2.0, ARTERY, -1),
    "on_end": ("on", 3.2, 0.0, 2.0, ARTERY, -1),
    "vein": (None, 0.0, -3.0, 5.0, VEIN, 200),
    "vein_end": ("vein", 1.0, -3.0, 5.0, VEIN, 201),
}
# The same rows in an order in which a row may stand before its parent, as in the node
# table of a grown eye.
MIXED = "up_end up_2 root down_end fork trunk on up_1 second on_end vein_end vein".split()
# Where the hand-made trees stand: temporal and superior, far from fovea and disc.
CORNER = (-9.0, 4.0)


def eye_of(seed: int = SEED) -> dict[str, Any]:
    """What a plan reads of the growth state of an eye, without its tissue and its
    vessels: the seed, the anatomy and the parameters of the engine."""
    return {"seed": seed, "anat": plexus.eye_anatomy(seed), "params": plexus.parameters()}


# The plans of this file are made of the node table as it is, every row of it drawn:
# the trees drawn by hand and the pinned plan of the seed are laid out on that rule,
# which is named here whatever the default of ``stems`` is. What kept segments and
# stems make of a node table, and of its plan, is held in
# ``test_retina_drawn_table.py``.
EVERY_ROW = {"stems": 0}


def eye_plan(
    state: dict[str, Any],
    nodes: pd.DataFrame,
    params: dict[str, Any] | None = None,
    layers: Layers | None = None,
) -> wiring.EyePlan:
    """``wiring.eye_plan`` with every row of the node table drawn, and ``params``
    beside."""
    return wiring.eye_plan(state, nodes, {**EVERY_ROW, **(params or {})}, layers)


def by_hand(
    tree: dict[str, tuple[str | None, float, float, float, int, int]],
    order: list[str] | None = None,
    seed: int = SEED,
    corner: tuple[float, float] = CORNER,
) -> tuple[dict[str, Any], pd.DataFrame, dict[str, int]]:
    """An eye whose node table is a tree drawn by hand: what a plan reads of its
    state, the node table with the rows in ``order``, and the row of every name. The
    places of the tree are counted from ``corner``."""
    names = list(tree) if order is None else order
    row = {name: number for number, name in enumerate(names)}
    above, x, y, flow, vtype, site = zip(*(tree[name] for name in names))
    state = eye_of(seed)
    nodes = pd.DataFrame(
        {
            "x": np.array(x) + corner[0],
            "y": np.array(y) + corner[1],
            "z": 0.0,
            "parent": np.array([-1 if name is None else row[name] for name in above]),
            "radius": 0.004 * np.cbrt(np.array(flow)),
            "vtype": np.array(vtype),
            "layer": 0,
            "link": -1,
            "flow": np.array(flow),
            "site": np.array(site),
        }
    )
    nodes.attrs["anat"] = geometry.landmarks(state["anat"])
    nodes.attrs["stats"] = {}
    return state, nodes, row


def terminal_rows(parent: np.ndarray) -> np.ndarray:
    """The rows of a table that have a parent and no child."""
    has_child = np.zeros(len(parent), dtype=bool)
    has_child[parent[parent >= 0]] = True
    return np.flatnonzero((parent >= 0) & ~has_child)


def twig_of(parent: np.ndarray, terminal: int) -> list[int]:
    """The twig of a terminal by its definition: the terminal and, upward, every row
    that has one child and is no root."""
    children = np.bincount(parent[parent >= 0], minlength=len(parent))
    rows = [int(terminal)]
    while True:
        up = int(parent[rows[-1]])
        if children[up] != 1 or parent[up] < 0:
            return rows
        rows.append(up)


def name_of(seed: int, stream: str, vtype: int, *keys: int) -> np.ndarray:
    """The hash of a use under the name of a terminal: its vessel type and its tissue
    site, or its vessel type and the two indices of a 1 um cell."""
    return tissue.hash_u64(tissue.seed_key(seed), tissue.STREAMS[stream], vtype, *keys)


def kind_as_drawn(pathways: pd.DataFrame) -> np.ndarray:
    """The kind of every pathway before the deep bed was added to those that were
    widened."""
    return np.array(
        [
            kind[:-1] if widened else kind
            for kind, widened in zip(pathways["kind"], pathways["widened"])
        ]
    )


@pytest.fixture(scope="module")
def grown() -> list[tuple[dict[str, Any], pd.DataFrame]]:
    """Three eyes grown to the end on the coarse plexus, each with its node table."""
    eyes = []
    for seed in GROWN_SEEDS:
        state = plexus.run(seed, COARSE_PLEXUS)
        eyes.append((state, network.vessel_network(state, seed)))
    return eyes


@pytest.fixture(scope="module")
def plans(grown: list[tuple[dict[str, Any], pd.DataFrame]]) -> list[wiring.EyePlan]:
    """The plans of the three grown eyes."""
    return [eye_plan(state, nodes) for state, nodes in grown]


@pytest.fixture(scope="module")
def trunk() -> tuple[wiring.EyePlan, dict[str, int]]:
    """The plan of the hand-made trunk with its rows in the mixed order, and the row
    of every name."""
    state, nodes, row = by_hand(TRUNK, MIXED)
    return eye_plan(state, nodes), row


###############################
# Terminals, twigs, the table #
###############################


def test_terminals_and_twigs_of_a_trunk_that_forks_twice(
    trunk: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """A terminal has a parent and no child. Its twig is the terminal and every row
    above it that has one child and is no root: the chain of three rows under the
    first fork is a twig of three rows, and neither a fork nor a root is part of one."""
    plan, row = trunk
    ends = ("up_end", "down_end", "on_end", "vein_end")
    assert plan.pathways["terminal"].tolist() == sorted(row[name] for name in ends)
    twigs = {
        "up_end": ["up_end", "up_2", "up_1"],
        "down_end": ["down_end"],
        "on_end": ["on_end", "on"],
        "vein_end": ["vein_end"],
    }
    for end, rows in twigs.items():
        twig = plan.twig(row[end])
        assert twig.dtype == np.int64 and twig.tolist() == [row[name] for name in rows], end
    # the topmost row of a twig is its last: the row just below the fork
    assert plan.twig(row["up_end"])[-1] == row["up_1"]
    on_a_twig = {name: end for end, rows in twigs.items() for name in rows}
    children = dict(root=1, trunk=1, fork=2, up_1=1, up_2=1, second=2, on=1, vein=1)
    for name, number in row.items():
        expected = row[on_a_twig[name]] if name in on_a_twig else -1
        assert plan.table["twig"][number] == expected, name
        assert plan.table["children"][number] == children.get(name, 0), name
    for name in ("root", "fork", "up_1", "vein"):
        with pytest.raises(ValueError, match="is no terminal of the drawn table"):
            plan.twig(row[name])
    for no_row in (-1, len(row), 1.0, True, "up_end", None):
        with pytest.raises(ValueError, match="is no terminal of the drawn table"):
            plan.twig(no_row)  # type: ignore[arg-type]
    assert plan.twig(np.int64(row["on_end"])).tolist() == [row["on_end"], row["on"]]


def test_every_row_hands_its_blood_to_the_nearest_terminal_beyond_it(
    trunk: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """What leaves a tree at a row is its flow less that of its children, and goes to
    the terminal with the shortest way down the tree. A pathway carries what its
    terminal was handed, a row the sum over the terminals beyond it, and the arterial
    root the blood flow of the eye."""
    plan, row = trunk
    # mm^2 of tissue: at "fork" 9 - (4 + 4) leaves, and the way to "up_end" (0.6 mm
    # through three rows) is shorter than that to "on_end" (1.2 mm); "trunk" hands over
    # likewise and "up_2" to its own end; at "second" 4 - (1 + 2) leaves, for "on_end"
    # (0.2 mm through two rows) and not for "down_end" (1 mm through one)
    handed = dict(up_end=3.0 + 1.0 + 1.0 + 1.0, down_end=1.0, on_end=2.0 + 1.0, vein_end=5.0)
    carried = dict(
        root=10.0, trunk=10.0, fork=10.0, up_1=6.0, up_2=6.0, second=4.0, on=3.0, vein=5.0
    )
    blood_flow = plan.layers.traits["blood_flow"]
    per_unit = blood_flow / 60.0 / 10.0
    flows = dict(zip(plan.pathways["terminal"], plan.pathways["flow"]))
    for name, flow in handed.items():
        assert flows[row[name]] == pytest.approx(flow * per_unit, rel=1e-14), name
    for name, flow in {**carried, **handed}.items():
        assert plan.table["flow"][row[name]] == pytest.approx(flow * per_unit, rel=1e-14)
    # uL per minute are mm^3 per minute
    assert plan.table["flow"][row["root"]] * 60.0 == pytest.approx(blood_flow, rel=1e-14)


def test_of_two_terminals_at_one_distance_the_first_child_in_the_order_of_the_rows_is_taken() -> (
    None
):
    """A row takes the terminal of the first child that makes its way strictly
    shorter, and the children are gone through in the order of their rows."""
    fork = {
        "root": (None, 0.0, 0.0, 6.0, ARTERY, 1),
        "fork": ("root", 1.0, 0.0, 6.0, ARTERY, 2),
        "left": ("fork", 1.0, 1.0, 2.0, ARTERY, 3),
        "right": ("fork", 1.0, -1.0, 2.0, ARTERY, 4),
    }
    for order, first in (("root fork left right", "left"), ("right root left fork", "right")):
        state, nodes, row = by_hand(fork, order.split())
        plan = eye_plan(state, nodes)
        flows = dict(zip(plan.pathways["terminal"], plan.pathways["flow"]))
        other = "right" if first == "left" else "left"
        # the 2 mm^2 that leave at the fork go to one of the two
        assert flows[row[first]] == pytest.approx(2.0 * flows[row[other]], rel=1e-14), order


def test_what_leaves_a_tree_at_a_row_is_not_below_nothing() -> None:
    """Where the children of a row carry more than the row, nothing leaves at it; the
    row then carries what its terminals were handed, which is more than the rule
    gave it."""
    tree = {
        "root": (None, 0.0, 0.0, 8.0, ARTERY, 1),
        "fork": ("root", 1.0, 0.0, 4.0, ARTERY, 2),
        "left": ("fork", 1.0, 1.0, 3.0, ARTERY, 3),
        "right": ("fork", 1.0, -1.0, 3.0, ARTERY, 4),
    }
    state, nodes, row = by_hand(tree)
    plan = eye_plan(state, nodes)
    # 8 - 4 leave at the root, for the first of the two ends; at the fork 4 - 6 do not
    per_unit = plan.layers.traits["blood_flow"] / 60.0 / 10.0
    expected = dict(left=3.0 + 4.0, right=3.0, fork=10.0, root=10.0)
    for name, flow in expected.items():
        assert plan.table["flow"][row[name]] == pytest.approx(flow * per_unit, rel=1e-14)
    assert (plan.pathways["flow"] > 0.0).all()


def test_the_table_of_a_plan_has_its_columns(
    trunk: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The drawn table as the plan holds it, and the pathways: columns and kinds."""
    plan, row = trunk
    assert list(plan.table.columns) == TABLE_COLUMNS
    for column in TABLE_COLUMNS:
        kind = np.int64 if column in WHOLE else np.float64
        assert plan.table[column].dtype == kind, column
    assert list(plan.table.index) == list(range(len(row)))
    assert list(plan.pathways.columns) == PATHWAY_COLUMNS
    kinds = dict(terminal=np.int64, vessel=np.int64, widened=bool, name=np.int64)
    for column in PATHWAY_COLUMNS:
        if column == "kind":
            assert plan.pathways[column].dtype == object
            assert all(type(kind) is str for kind in plan.pathways[column])
        else:
            assert plan.pathways[column].dtype == kinds.get(column, np.float64), column
    assert list(plan.pathways.index) == list(range(4))
    ends = plan.pathways["terminal"].to_numpy()
    for column, of_table in (("x", "x"), ("y", "y"), ("vessel", "vtype"), ("flow", "flow")):
        np.testing.assert_array_equal(plan.pathways[column], plan.table[of_table][ends])


#######################
# Every row is drawn  #
#######################


def test_every_row_is_the_node_table_as_it_is(
    grown: list[tuple[dict[str, Any], pd.DataFrame]],
) -> None:
    """With every row drawn the drawn table is the node table: in its order, column
    for column and bit for bit, each row at its own row and on its own segment."""
    state, nodes = grown[0]
    before = nodes.copy(deep=True)
    drawn = wiring.every_row(nodes, Layers.of_state(state), bed_params.parameters())
    assert list(drawn.columns) == DRAWN_COLUMNS
    for column in ("x", "y", "parent", "radius", "vtype", "site", "flow"):
        assert drawn[column].dtype == nodes[column].dtype, column
        assert (
            drawn[column].to_numpy().tobytes() == nodes[column].to_numpy().tobytes()
        ), column
    rows = np.arange(len(nodes))
    np.testing.assert_array_equal(drawn["node"], rows)
    np.testing.assert_array_equal(drawn["segment"], rows)
    assert (drawn["role"] == 0).all() and (drawn["along"] == 0.0).all()
    assert drawn.attrs == {
        "drawn": {
            "rule": "every row",
            "rows_of_the_node_table": len(nodes),
            "rows_kept": len(nodes),
            "stems": 0,
            "rows_of_stems": 0,
        }
    }
    # the rows of a node table do not stand after their parents, so no plan can ask it
    parent = nodes["parent"].to_numpy()
    assert (parent > rows).sum() > 1000
    pd.testing.assert_frame_equal(nodes, before, check_exact=True)
    assert nodes.attrs == before.attrs


def test_the_plan_takes_the_rule_that_the_parameter_stems_names(
    grown: list[tuple[dict[str, Any], pd.DataFrame]],
) -> None:
    """Without a rule the plan takes the rule that the parameter ``stems`` names: every
    row for 0, kept segments and stems for 1, each with the layers and the parameters
    of the plan. A rule that is given is taken, whatever the parameter says."""
    for state, nodes in grown:
        for stems, rule, name in (
            (0, wiring.every_row, "every row"),
            (1, wiring.drawn_table, "stems"),
        ):
            plan = wiring.eye_plan(state, nodes, {"stems": stems})
            drawn = rule(nodes, plan.layers, plan.params)
            for column in DRAWN_COLUMNS[:-1]:
                np.testing.assert_array_equal(
                    plan.table[column], drawn[column], err_msg=column
                )
            assert plan.drawn_record == drawn.attrs["drawn"]
            assert plan.drawn_record["rule"] == name
            assert (plan.drawn_record["rows_of_stems"] > 0) == (stems == 1)
    state, nodes = grown[0]
    every = wiring.eye_plan(state, nodes, {"stems": 0})
    given = wiring.eye_plan(state, nodes, {"stems": 1}, drawn_rule=wiring.every_row)
    pd.testing.assert_frame_equal(given.table, every.table, check_exact=True)
    pd.testing.assert_frame_equal(given.pathways, every.pathways, check_exact=True)


#######################
# On grown eyes       #
#######################


def test_the_flows_of_a_grown_eye_add_up(plans: list[wiring.EyePlan]) -> None:
    """At every fork the flows of the children add up to the flow of the row, to
    1e-12 of it, and at the arterial root to the blood flow of the eye. No pathway
    carries less than nothing, and the arterial pathways carry all of it."""
    for plan in plans:
        table, pathways = plan.table, plan.pathways
        parent, flow = table["parent"].to_numpy(), table["flow"].to_numpy()
        has_parent = parent >= 0
        of_children = np.bincount(parent[has_parent], flow[has_parent], minlength=len(table))
        forks = table["children"].to_numpy() > 0
        assert forks.sum() > 30_000
        np.testing.assert_allclose(of_children[forks], flow[forks], rtol=1e-12, atol=0.0)
        mm3_per_s = plan.layers.traits["blood_flow"] / 60.0
        arterial_roots = ~has_parent & (table["vtype"].to_numpy() == ARTERY)
        assert arterial_roots.sum() == 1
        assert flow[arterial_roots].sum() == pytest.approx(mm3_per_s, rel=1e-12)
        assert (pathways["flow"] >= 0.0).all() and (flow >= 0.0).all()
        arterial = pathways["vessel"] == ARTERY
        assert pathways["flow"][arterial].sum() == pytest.approx(mm3_per_s, rel=1e-12)
        # the veins take up what the tissue was given, which the engine counts alike
        assert pathways["flow"][~arterial].sum() == pytest.approx(mm3_per_s, rel=1e-9)
        np.testing.assert_array_equal(pathways["flow"], flow[pathways["terminal"]])


def test_the_pathways_of_a_grown_eye_stand_in_the_order_of_their_terminals(
    plans: list[wiring.EyePlan],
) -> None:
    """One pathway per terminal, in the order of the rows of the terminals; every
    terminal of a node table has a tissue site, and its twig is the one of the
    definition."""
    for plan in plans:
        table, pathways = plan.table, plan.pathways
        parent = table["parent"].to_numpy()
        ends = terminal_rows(parent)
        assert len(ends) > 2500
        np.testing.assert_array_equal(pathways["terminal"], ends)
        assert (table["children"].to_numpy()[ends] == 0).all()
        assert (table["site"].to_numpy()[ends] >= 0).all()
        twig = table["twig"].to_numpy()
        on_twigs = 0
        for end in ends[:: max(1, len(ends) // 300)]:
            rows = twig_of(parent, end)
            assert plan.twig(int(end)).tolist() == rows
            assert (twig[rows] == end).all()
            on_twigs += len(rows)
        assert on_twigs > 600
        # a row lies on one twig or on none, and every terminal on its own
        np.testing.assert_array_equal(twig[ends], ends)
        assert set(np.unique(twig)) == {-1, *ends.tolist()}
        assert (twig[table["children"].to_numpy() >= 2] == -1).all()
        assert (twig[parent < 0] == -1).all()


def test_no_two_pathways_of_an_eye_have_one_name(plans: list[wiring.EyePlan]) -> None:
    """The name of a pathway is the hash of the eye and of the name of its terminal,
    its vessel type and its tissue site, shifted right by one bit: a whole number from 0
    up that no other pathway of the eye has, and another in another eye."""
    names = []
    for plan in plans:
        pathways = plan.pathways
        name = pathways["name"].to_numpy()
        assert (
            name.dtype == np.int64 and (name >= 0).all() and len(np.unique(name)) == len(name)
        )
        site = plan.table["site"].to_numpy()[pathways["terminal"]]
        hashed = name_of(plan.seed, "pathway", pathways["vessel"].to_numpy(), site)
        np.testing.assert_array_equal(name, (hashed >> np.uint64(1)).astype(np.int64))
        names.append(name)
    assert len(np.unique(np.concatenate(names))) == sum(map(len, names))


def test_the_kinds_of_three_grown_eyes_have_their_shares(plans: list[wiring.EyePlan]) -> None:
    """Of the arterial pathways 0.21 dive straight to the intermediate bed and the
    others pass through the superficial one; the venous pathways have the kinds of the
    table with its shares, before the deep bed is given a venule everywhere. Within
    0.04 over three eyes together."""
    pathways = pd.concat([plan.pathways for plan in plans], ignore_index=True)
    drawn = kind_as_drawn(pathways)
    arterial = (pathways["vessel"] == ARTERY).to_numpy()
    assert arterial.sum() > 4000 and (~arterial).sum() > 4000
    assert set(drawn[arterial]) == {"I", "SI"}
    assert abs((drawn[arterial] == "I").mean() - FED_STRAIGHT) < 0.04
    assert not pathways["widened"][arterial].any()
    assert set(drawn[~arterial]) == set(VENOUS_KINDS)
    for kind, share in zip(VENOUS_KINDS, VENOUS_SHARES):
        assert abs((drawn[~arterial] == kind).mean() - share) < 0.04, kind
    # what was widened is the kind as drawn with the deep bed added
    widened = pathways["widened"].to_numpy()
    assert 500 < widened.sum() < 2000
    assert set(pathways["kind"][widened]) == {"SD", "SID", "ID"}
    assert set(drawn[widened]) == {"S", "SI", "I"}


def test_the_kind_of_a_pathway_is_drawn_under_the_name_of_its_terminal(
    plans: list[wiring.EyePlan],
) -> None:
    """One number in [0, 1) per pathway, the hash of the eye and of the vessel type
    and the tissue site of its terminal: below 0.21 an arterial pathway dives
    straight, and a venous one takes the kind in whose stretch of the shares the
    number falls."""
    plan = plans[0]
    pathways = plan.pathways
    site = plan.table["site"].to_numpy()[pathways["terminal"]]
    key, stream = tissue.seed_key(plan.seed), tissue.STREAMS["pathway_kind"]
    drawn = tissue.hash01(key, stream, pathways["vessel"].to_numpy(), site)
    limits = np.cumsum(VENOUS_SHARES)
    venous = np.array(VENOUS_KINDS)[np.minimum(np.searchsorted(limits, drawn, "right"), 6)]
    arterial = np.where(drawn < FED_STRAIGHT, "I", "SI")
    expected = np.where(pathways["vessel"] == ARTERY, arterial, venous)
    np.testing.assert_array_equal(kind_as_drawn(pathways), expected)


def test_the_deep_bed_has_a_venule_everywhere(plans: list[wiring.EyePlan]) -> None:
    """After the rule of cover every venous terminal lies within ``deep_cover`` of the
    terminal of a pathway that drains the deep bed. A pathway is widened only where
    none that drains it by its draw, and none that was widened before it, covers its
    terminal."""
    cover = bed_params.PARAMS["deep_cover"]
    for plan in plans:
        venous = plan.pathways[plan.pathways["vessel"] == VEIN].reset_index(drop=True)
        ends = venous[["x", "y"]].to_numpy()
        deep = venous["kind"].str.contains("D").to_numpy()
        widened = venous["widened"].to_numpy()
        assert widened.sum() > 200 and (deep & ~widened).sum() > 300 and (~deep).sum() > 300
        nearest, _ = cKDTree(ends[deep]).query(ends)
        assert (nearest < cover).all()
        by_draw, _ = cKDTree(ends[deep & ~widened]).query(ends[widened])
        assert (by_draw >= cover).all()
        among, _ = cKDTree(ends[widened]).query(ends[widened], k=2)
        assert (among[:, 1] >= cover).all()
        # the pathways are asked in the order of their rows: one that stays as it is was
        # covered by a draw, or by a pathway that was widened before it
        were_widened = np.flatnonzero(widened)
        by_draw, _ = cKDTree(ends[deep & ~widened]).query(ends)
        for pathway in np.flatnonzero(~deep & (by_draw >= cover)):
            before = were_widened[were_widened < pathway]
            assert (np.hypot(*(ends[before] - ends[pathway]).T) < cover).any(), pathway
        assert (~deep & (by_draw >= cover)).sum() > 50


def test_a_collecting_venule_begins_near_its_terminal_where_the_deep_bed_is(
    plans: list[wiring.EyePlan],
) -> None:
    """The beginning of a pathway that does not drain the deep bed is its terminal.
    Every other lies within ``collecting_from_terminal`` of its terminal, and at the
    terminal itself where the deep bed is not: near the fovea, on the nerve head."""
    within = bed_params.PARAMS["collecting_from_terminal"]
    at_the_terminal = 0
    for plan in plans:
        pathways = plan.pathways
        ends = pathways[["x", "y"]].to_numpy()
        begins = pathways[["begin_x", "begin_y"]].to_numpy()
        deep = pathways["kind"].str.contains("D").to_numpy()
        assert not deep[pathways["vessel"] == ARTERY].any()
        np.testing.assert_array_equal(begins[~deep], ends[~deep])
        away = np.hypot(*(begins[deep] - ends[deep]).T)
        assert (away <= within * (1.0 + 1e-12)).all()
        assert (away > 0.0).mean() > 0.95 and np.median(away) > 0.3 * within
        disc = np.asarray(plan.anat["disc"])
        on_disc = np.hypot(*(begins[deep] - disc).T) < 1.05 * plan.anat["disc_radius"]
        inner_um = 1e3 * plan.layers.inner(begins[deep, 0], begins[deep, 1])
        thin = (inner_um < plan.layers.traits["t_crit"] + 45.0) & (
            np.hypot(*begins[deep].T) < 1.5
        )
        assert (away[on_disc | thin] == 0.0).all()
        at_the_terminal += int((away == 0.0).sum())
    assert at_the_terminal > 5


def test_a_beginning_is_drawn_under_the_name_of_its_terminal_and_then_moves_apart(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """Where nothing moves the beginnings apart, a beginning lies where it was drawn:
    0.7 of ``collecting_from_terminal`` times a share of 0.25 to 1 from its terminal,
    in a direction, both hashes under the name of the terminal. Moved apart, few
    beginnings are left with a neighbour well within ``collecting_apart``."""
    state, nodes = grown[0]
    plan = plans[0]
    pathways = eye_plan(state, nodes, {"collecting_apart": 0.0}).pathways
    np.testing.assert_array_equal(pathways["kind"], plan.pathways["kind"])
    deep = pathways["kind"].str.contains("D").to_numpy()
    ends = pathways[["x", "y"]].to_numpy()
    begins = pathways[["begin_x", "begin_y"]].to_numpy()
    moved = np.hypot(*(begins - ends).T) > 0.0
    site = plan.table["site"].to_numpy()[pathways["terminal"]]
    key, stream = tissue.seed_key(plan.seed), tissue.STREAMS["collecting_begin"]
    share = 0.25 + 0.75 * tissue.hash01(key, stream, VEIN, site, 1)
    direction = 2.0 * np.pi * tissue.hash01(key, stream, VEIN, site, 2)
    reach = 0.7 * bed_params.PARAMS["collecting_from_terminal"] * share
    drawn = ends + reach[:, None] * np.column_stack([np.cos(direction), np.sin(direction)])
    assert (deep & moved).sum() > 800
    np.testing.assert_allclose(begins[deep & moved], drawn[deep & moved], rtol=0, atol=1e-13)
    apart = plan.pathways[["begin_x", "begin_y"]].to_numpy()[deep]
    as_drawn, _ = cKDTree(begins[deep]).query(begins[deep], k=2)
    after, _ = cKDTree(apart).query(apart, k=2)
    near = 0.75 * bed_params.PARAMS["collecting_apart"]
    assert (as_drawn[:, 1] < near).sum() > 50
    assert (after[:, 1] < near).sum() < 0.2 * (as_drawn[:, 1] < near).sum()


class Chosen(wiring.EyePlan):
    """A plan whose venous pathways all drain the deep bed alone and whose collecting
    venules begin where the test says: ``begins`` holds, by tissue site, the share and
    the direction of a beginning."""

    begins: dict[int, tuple[float, float]] = {}

    def _kind_draw(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) -> np.ndarray:
        return np.full(len(row), 0.97)

    def _begin_draws(
        self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        drawn = [self.begins.get(int(number), (1.0, 0.0)) for number in site]
        share, direction = np.array(drawn).reshape(-1, 2).T
        return share, direction


def two_veins(gap: float) -> dict[str, tuple[str | None, float, float, float, int, int]]:
    """An artery of one segment and two veins of one segment each, whose terminals
    stand ``gap`` apart along x."""
    return {
        "artery": (None, 0.0, 2.0, 4.0, ARTERY, 1),
        "artery_end": ("artery", 1.0, 2.0, 4.0, ARTERY, 2),
        "west": (None, 0.0, 1.0, 2.0, VEIN, 3),
        "west_end": ("west", 0.0, 0.0, 2.0, VEIN, 4),
        "east": (None, gap, 1.0, 2.0, VEIN, 5),
        "east_end": ("east", gap, 0.0, 2.0, VEIN, 6),
    }


def test_two_beginnings_move_apart_along_their_line_by_a_quarter_of_what_they_lack() -> None:
    """In each of twelve rounds two beginnings nearer than ``collecting_apart`` move
    apart by a quarter of what they lack, each: the lack halves in every round."""
    state, nodes, row = by_hand(two_veins(0.125))

    class Outward(Chosen):
        # the western beginning west of its terminal, the eastern one east of its own
        begins = {4: (0.25, np.pi), 6: (0.25, 0.0)}

    plan = Outward.of_eye(state, nodes, EVERY_ROW)
    assert type(plan) is Outward
    venous = plan.pathways[plan.pathways["vessel"] == VEIN]
    assert venous["kind"].tolist() == ["D", "D"] and not venous["widened"].any()
    west, east = venous[["begin_x", "begin_y"]].to_numpy()
    apart, within = bed_params.PARAMS["collecting_apart"], 0.26
    at_first = 0.125 + 2 * 0.7 * within * 0.25
    assert at_first < apart
    assert east[0] - west[0] == pytest.approx(apart - (apart - at_first) / 2**12, abs=1e-12)
    assert abs(east[1] - west[1]) < 1e-12 and abs(west[1] - CORNER[1]) < 1e-12
    middle = CORNER[0] + 0.0625
    assert 0.5 * (west[0] + east[0]) == pytest.approx(middle, abs=1e-12)

    class Far(Chosen):
        # both pushed out of reach of their terminals, and held within it
        begins = {4: (1.0, np.pi), 6: (1.0, 0.0)}

    held = Far.of_eye(state, nodes, {**EVERY_ROW, "collecting_apart": 5.0})
    venous = held.pathways[held.pathways["vessel"] == VEIN]
    away = np.hypot(venous["begin_x"] - venous["x"], venous["begin_y"] - venous["y"])
    np.testing.assert_allclose(away, within, rtol=1e-12)


def test_a_beginning_goes_back_to_its_terminal_where_the_deep_bed_is_not() -> None:
    """No collecting venule begins within 1.05 disc radii of the centre of the disc,
    nor, within 1.5 mm of the fovea, where the inner retina is less than 45 um
    thicker than at the edge of the avascular zone."""
    anat = plexus.eye_anatomy(SEED)
    disc, radius = np.asarray(anat["disc"], dtype=float), float(anat["disc_radius"])
    reach = 0.7 * bed_params.PARAMS["collecting_from_terminal"]
    # two terminals 1.2 disc radii either side of the centre of the disc, and beginnings
    # drawn towards it that land 1.02 and 1.08 disc radii from it
    shares = [(1.2 - landing) * radius / reach for landing in (1.02, 1.08)]
    assert all(0.25 <= share < 1.0 for share in shares)

    class TowardsTheDisc(Chosen):
        begins = {4: (shares[0], 0.0), 6: (shares[1], np.pi)}

    state, nodes, row = by_hand(
        two_veins(2.4 * radius), corner=(disc[0] - 1.2 * radius, disc[1])
    )
    venous = TowardsTheDisc.of_eye(state, nodes, EVERY_ROW).pathways.iloc[1:]
    from_disc = np.hypot(venous["begin_x"] - disc[0], venous["begin_y"] - disc[1]) / radius
    np.testing.assert_allclose(from_disc, [1.2, 1.08], rtol=1e-12)
    assert venous["kind"].tolist() == ["D", "D"]

    class Thin(Layers):
        """An eye whose inner retina is nowhere thicker than at the edge of its
        avascular zone."""

        def inner(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
            return np.full(np.shape(x), 1e-3 * self.traits["t_crit"])

    class Nasalward(Chosen):
        begins = {4: (0.5, 0.0), 6: (0.5, 0.0)}

    # two terminals 1.45 mm temporal and 1.55 mm nasal of the fovea, whose beginnings are
    # drawn 0.09 mm farther nasal: 1.36 mm and 1.64 mm from the fovea
    state, nodes, row = by_hand(two_veins(3.0), corner=(-1.45, 0.0))
    for layers, back in ((Thin.of_state(state), [True, False]), (None, [False, False])):
        venous = Nasalward.of_eye(state, nodes, EVERY_ROW, layers).pathways.iloc[1:]
        at_the_terminal = (venous["begin_x"] == venous["x"]) & (
            venous["begin_y"] == venous["y"]
        )
        assert at_the_terminal.tolist() == back
        moved = np.hypot(venous["begin_x"] - venous["x"], venous["begin_y"] - venous["y"])
        np.testing.assert_allclose(moved[~at_the_terminal], 0.5 * reach, rtol=1e-12)


def test_two_beginnings_at_one_place_do_not_move_each_other() -> None:
    """Two points at exactly one place have no line along which to part."""
    state, nodes, row = by_hand(two_veins(0.0))
    plan = Chosen.of_eye(state, nodes, EVERY_ROW)
    venous = plan.pathways[plan.pathways["vessel"] == VEIN]
    begins = venous[["begin_x", "begin_y"]].to_numpy()
    np.testing.assert_array_equal(begins[0], begins[1])
    assert begins[0, 0] == CORNER[0] + 0.7 * 0.26 and begins[0, 1] == CORNER[1]


#######################
# Names               #
#######################


def test_a_terminal_is_named_by_its_site_or_by_the_cell_of_the_node_of_its_segment(
    trunk: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """A terminal with a tissue site is named by its vessel type and the site. One
    without is named by its vessel type and the 1 um cell of the node of the segment of
    the node table on which it lies. Name, kind and beginning follow from that name
    and from no number of a row: the same tree with its rows in another order has
    them alike."""
    plan, row = trunk
    names = dict(zip(plan.pathways["terminal"], plan.pathways["name"]))
    for end in ("up_end", "down_end", "vein_end"):
        vtype, site = TRUNK[end][4], TRUNK[end][5]
        hashed = name_of(SEED, "pathway", vtype, site)
        assert names[row[end]] == int(hashed >> np.uint64(1)), end
    x, y = TRUNK["on_end"][1] + CORNER[0], TRUNK["on_end"][2] + CORNER[1]
    cell = (int(np.floor(x / 0.001)), int(np.floor(y / 0.001)))
    assert cell == tuple(int(index) for index in tissue.cell_names(x, y))
    assert names[row["on_end"]] == int(
        name_of(SEED, "pathway", ARTERY, *cell) >> np.uint64(1)
    )
    stream = tissue.STREAMS["pathway_kind"]
    drawn = float(tissue.hash01(tissue.seed_key(SEED), stream, ARTERY, *cell))
    kinds = dict(zip(plan.pathways["terminal"], plan.pathways["kind"]))
    assert kinds[row["on_end"]] == ("I" if drawn < FED_STRAIGHT else "SI")

    state, nodes, in_order = by_hand(TRUNK)
    other = eye_plan(state, nodes)
    assert in_order != row
    by_place = {
        (x, y): (name, kind, begin_x, begin_y)
        for x, y, name, kind, begin_x, begin_y in zip(
            *(
                other.pathways[column]
                for column in ("x", "y", "name", "kind", "begin_x", "begin_y")
            )
        )
    }
    for _, pathway in plan.pathways.iterrows():
        name, kind, begin_x, begin_y = by_place[(pathway["x"], pathway["y"])]
        assert (pathway["name"], pathway["kind"]) == (name, kind)
        assert (pathway["begin_x"], pathway["begin_y"]) == (begin_x, begin_y)
    # and another eye names the same tree otherwise
    state, nodes, _ = by_hand(TRUNK, MIXED, seed=SEED + 1)
    assert not set(eye_plan(state, nodes).pathways["name"]) & set(names.values())


def test_two_pathways_that_come_to_one_name_are_refused() -> None:
    """Two terminals of one vessel type at one tissue site would share every number
    that is drawn for them."""
    tree = dict(TRUNK)
    tree["down_end"] = (*TRUNK["down_end"][:5], TRUNK["up_end"][5])
    state, nodes, row = by_hand(tree, MIXED)
    rows = sorted((row["up_end"], row["down_end"]))
    with pytest.raises(
        ValueError, match=f"one name: the terminals at the rows {rows[0]} and {rows[1]}"
    ):
        eye_plan(state, nodes)
    # an artery and a vein at one site are two names
    tree["down_end"] = TRUNK["down_end"]
    tree["vein_end"] = (*TRUNK["vein_end"][:5], TRUNK["up_end"][5])
    state, nodes, row = by_hand(tree, MIXED)
    assert eye_plan(state, nodes).pathways["name"].is_unique


#######################
# Another rule        #
#######################


def no_row_under_15_um(
    nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]
) -> pd.DataFrame:
    """A rule that leaves out every row whose lumen is under 15 um, and every row that
    then hangs on none."""
    parent = nodes["parent"].to_numpy()
    kept = (2000.0 * nodes["radius"].to_numpy() >= 15.0) | (parent < 0)
    while True:
        lost = kept & (parent >= 0) & ~kept[np.maximum(parent, 0)]
        if not lost.any():
            break
        kept &= ~lost
    number = np.cumsum(kept) - 1
    rows = np.flatnonzero(kept)
    drawn = pd.DataFrame(
        {
            "x": nodes["x"].to_numpy()[rows],
            "y": nodes["y"].to_numpy()[rows],
            "parent": np.where(parent[rows] >= 0, number[np.maximum(parent[rows], 0)], -1),
            "radius": nodes["radius"].to_numpy()[rows],
            "vtype": nodes["vtype"].to_numpy()[rows],
            "site": nodes["site"].to_numpy()[rows],
            "node": rows,
            "segment": rows,
            "role": 0,
            "along": 0.0,
            "flow": nodes["flow"].to_numpy()[rows],
        }
    )
    drawn.attrs["drawn"] = {
        "rule": "no row under 15 um",
        "rows_of_the_node_table": len(nodes),
        "rows_kept": len(rows),
        "stems": 0,
        "rows_of_stems": 0,
    }
    return drawn


def test_another_rule_gives_the_plan_of_the_table_that_it_leaves(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """A rule that leaves out every row under 15 um of lumen gives a plan whose table
    lacks those rows and whose terminals and twigs are those of the table that is
    left; a terminal that is left without a tissue site has a name all the same."""
    state, nodes = grown[0]
    plan = wiring.eye_plan(state, nodes, drawn_rule=no_row_under_15_um)
    table, whole = plan.table, plans[0].table
    wide = 2000.0 * nodes["radius"].to_numpy() >= 15.0
    assert 0.2 * len(nodes) < len(table) < 0.9 * len(nodes)
    np.testing.assert_array_equal(table["node"], np.flatnonzero(wide))
    assert (2000.0 * table["radius"] >= 15.0).all()
    assert plan.drawn_record["rule"] == "no row under 15 um"
    assert plan.drawn_record["rows_kept"] == len(table) == wide.sum()
    for column in ("x", "y", "radius", "vtype", "site"):
        np.testing.assert_array_equal(table[column], whole[column][wide], err_msg=column)
    parent = table["parent"].to_numpy()
    np.testing.assert_array_equal(
        table["node"].to_numpy()[parent[parent >= 0]],
        nodes["parent"].to_numpy()[wide][parent >= 0],
    )
    ends = terminal_rows(parent)
    np.testing.assert_array_equal(plan.pathways["terminal"], ends)
    assert 500 < len(ends) < len(plans[0].pathways)
    for end in ends:
        assert plan.twig(int(end)).tolist() == twig_of(parent, end)
    # some of these terminals are rows that the geometry laid where a branch leaves
    without_site = table["site"].to_numpy()[ends] < 0
    assert without_site.sum() >= 5 and (~without_site).sum() > 500
    assert plan.pathways["name"].is_unique
    key = tissue.seed_key(plan.seed)
    cells = tissue.cell_names(table["x"].to_numpy()[ends], table["y"].to_numpy()[ends])
    vessel = plan.pathways["vessel"].to_numpy()
    by_cell = tissue.hash_u64(key, tissue.STREAMS["pathway"], vessel, *cells)
    by_site = tissue.hash_u64(
        key, tissue.STREAMS["pathway"], vessel, table["site"].to_numpy()[ends]
    )
    hashed = np.where(without_site, by_cell, by_site)
    np.testing.assert_array_equal(
        plan.pathways["name"], (hashed >> np.uint64(1)).astype(np.int64)
    )
    # the blood of the eye is shared among the terminals that are left
    arterial = plan.pathways["vessel"] == ARTERY
    in_all = plan.layers.traits["blood_flow"] / 60.0
    assert plan.pathways["flow"][arterial].sum() == pytest.approx(in_all, rel=1e-12)


def test_a_rule_is_given_the_node_table_the_layers_and_the_parameters_in_force() -> None:
    """What a rule does to the parameters that it is given, and to the table that it
    returned, stays with the rule."""
    state, nodes, row = by_hand(TRUNK, MIXED)
    given: list[tuple[Any, ...]] = []

    def rule(table: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
        given.append((table, layers, dict(params)))
        params["deep_cover"] = 99.0
        returned.append(wiring.every_row(table, layers, params))
        return returned[0]

    returned: list[pd.DataFrame] = []
    plan = wiring.eye_plan(state, nodes, {"deep_cover": 0.3}, drawn_rule=rule)
    assert len(given) == 1 and given[0][0] is nodes and given[0][1] is plan.layers
    assert given[0][2] == bed_params.parameters({"deep_cover": 0.3}) == plan.params
    # and what the rule does to its table afterwards stays with the rule too
    returned[0].attrs["drawn"]["rule"] = "another"
    returned[0].loc[0, "x"] = 99.0
    assert plan.drawn_record["rule"] == "every row" and plan.table["x"][0] == nodes["x"][0]


def with_a_stem(nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
    """A rule that lays a row of its own in the middle of the last segment of the
    hand-made trunk, between "on" and "on_end", and makes a stem of the two."""
    drawn = wiring.every_row(nodes, layers, params)
    end = int(np.flatnonzero((nodes["x"] == 3.2 + CORNER[0]) & (nodes["vtype"] == ARTERY))[0])
    on = int(nodes["parent"][end])
    laid = drawn.loc[[end]].copy()
    laid["x"] = 0.5 * (nodes["x"][on] + nodes["x"][end])
    laid["y"] = 0.5 * (nodes["y"][on] + nodes["y"][end])
    laid[["site", "node", "role", "along"]] = [-1, -1, 1, 0.5]
    drawn.loc[end, ["parent", "role", "along"]] = [len(drawn), 1, 1.0]
    record = dict(drawn.attrs["drawn"], rule="one stem", stems=1, rows_of_stems=2)
    drawn = pd.concat([drawn, laid], ignore_index=True)
    drawn["along"] = drawn["along"].astype(float)
    drawn.attrs["drawn"] = dict(record, rows_kept=len(nodes) - 1)
    return drawn


def test_a_rule_may_lay_rows_of_its_own_on_the_segments_of_the_node_table() -> None:
    """A row that a rule lays on a segment stands at no row of the node table, has no
    tissue site and lies on the twig of the terminal below it."""
    state, nodes, row = by_hand(TRUNK, MIXED)
    plan = wiring.eye_plan(state, nodes, drawn_rule=with_a_stem)
    laid = len(nodes)
    assert len(plan.table) == laid + 1
    assert plan.table.loc[laid, ["node", "site", "segment", "role"]].tolist() == [
        -1,
        -1,
        row["on_end"],
        1,
    ]
    assert plan.twig(row["on_end"]).tolist() == [row["on_end"], laid, row["on"]]
    assert plan.drawn_record == {
        "rule": "one stem",
        "rows_of_the_node_table": laid,
        "rows_kept": laid - 1,
        "stems": 1,
        "rows_of_stems": 2,
    }
    whole = eye_plan(state, nodes)
    np.testing.assert_array_equal(plan.pathways["name"], whole.pathways["name"])
    np.testing.assert_array_equal(plan.pathways["flow"], whole.pathways["flow"])


def test_a_plan_speaks_of_roles_and_pathways_as_the_files_of_a_network_do(
    trunk: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The role of a row of the drawn table is the role that its pieces have in the
    files of a network, a kept segment or a stem and no other role of the format, and
    the name of a pathway is a number that the column ``pathway`` of those files
    takes. What the description of a network says of a pathway and of what is drawn,
    the plan has."""
    kept, stem = interchange.TREE_ROLES
    assert interchange.ROLES[kept] == "kept segment of the node table"
    assert interchange.ROLES[stem] == "stem"
    plan, row = trunk
    assert (plan.table["role"] == kept).all()
    state, nodes, _ = by_hand(TRUNK, MIXED)
    laid = wiring.eye_plan(state, nodes, drawn_rule=with_a_stem)
    assert sorted(laid.table["role"][laid.twig(row["on_end"])[:2]]) == [stem, stem]
    assert (laid.table["role"] == stem).sum() == 2 == laid.drawn_record["rows_of_stems"]
    for role in sorted(set(range(len(interchange.ROLES))) - {kept, stem}):

        def rule(
            table: pd.DataFrame, layers: Layers, params: dict[str, Any], role: int = role
        ) -> pd.DataFrame:
            drawn = wiring.every_row(table, layers, params)
            drawn.loc[row["on"], "role"] = role
            return drawn

        with pytest.raises(
            ValueError, match=r"a role is 0 \(a kept segment\) or 1 \(a stem\)"
        ):
            wiring.eye_plan(state, nodes, drawn_rule=rule)

    # a pathway: its name as the files take it, and what a description says of it
    name = plan.pathways["name"]
    assert name.dtype == interchange.SEGMENT_COLUMNS["pathway"] and (name >= 0).all()
    assert stem in interchange.PATHWAY_ROLES and kept not in interchange.PATHWAY_ROLES
    assert set(plan.pathways["vessel"]) <= set(interchange.KIND_NAMES) - {
        interchange.CAPILLARY
    }
    said_otherwise = {"key": "name", "flow_mm3_s": "flow"}
    for key in interchange.DESCRIPTION_KEYS["pathways"]:
        assert said_otherwise.get(key, key) in plan.pathways.columns, key
    # and the record of the rule is what a description holds beside its fourteen keys
    assert "drawn" not in interchange.DESCRIPTION_KEYS
    assert json.loads(json.dumps(laid.drawn_record)) == laid.drawn_record
    assert list(laid.drawn_record) == [
        "rule",
        "rows_of_the_node_table",
        "rows_kept",
        "stems",
        "rows_of_stems",
    ]


Break = Callable[[pd.DataFrame, dict[str, int]], Any]


def put(column: str, name: str, value: Any) -> Break:
    """A change of one value of the drawn table of the hand-made trunk."""

    def change(drawn: pd.DataFrame, row: dict[str, int]) -> None:
        drawn.loc[row[name], column] = (
            row.get(value, value) if isinstance(value, str) else value
        )

    return change


def scale(column: str, name: str, factor: float) -> Break:
    """A change of one value of the drawn table by a factor."""

    def change(drawn: pd.DataFrame, row: dict[str, int]) -> None:
        drawn.loc[row[name], column] = factor * drawn.loc[row[name], column]

    return change


def both_veins_as_arteries(drawn: pd.DataFrame, row: dict[str, int]) -> None:
    drawn.loc[[row["vein"], row["vein_end"]], "vtype"] = ARTERY


def record_of(**entries: Any) -> Break:
    """A change of the record of the drawn table; None takes an entry out."""

    def change(drawn: pd.DataFrame, row: dict[str, int]) -> None:
        record = {**drawn.attrs["drawn"], **entries}
        drawn.attrs["drawn"] = {
            key: value for key, value in record.items() if value is not None
        }

    return change


BROKEN: dict[str, tuple[Break, str]] = {
    "a column is missing": (
        lambda drawn, row: drawn.pop("along"),
        r"lacks the columns \['along'\]",
    ),
    "no record": (lambda drawn, row: drawn.attrs.clear(), r"its record in attrs\['drawn'\]"),
    "a record without the number of stems": (record_of(stems=None), "its record in attrs"),
    "a record without the name of its rule": (record_of(rule=""), "its record in attrs"),
    "a record with a number of numpy": (record_of(stems=np.int64(0)), "its record in attrs"),
    "a record with a tuple": (record_of(cut=(15.0, 23.5)), "its record in attrs"),
    "a record with a count below 0": (record_of(stems=-1), "its record in attrs"),
    "a record that miscounts": (
        record_of(rows_kept=3),
        "does not say what the table holds: it gives 12 rows of the node table, 3 rows kept",
    ),
    "a parent that is no row": (put("parent", "on", 99), "a parent is another row"),
    "a parent below -1": (put("parent", "on", -2), "a parent is another row"),
    "a row that is its own parent": (put("parent", "on", "on"), "a parent is another row"),
    "a row that is its own ancestor": (
        put("parent", "up_1", "up_end"),
        "every row hangs on a root, and none on itself",
    ),
    "a vessel of no type": (put("vtype", "on_end", 3), r"an artery \(1\) or a vein \(2\)"),
    "a vein on an artery": (put("vtype", "on_end", VEIN), "of the type of its parent"),
    "a tree of another type than its segments": (
        both_veins_as_arteries,
        "of the type of the row of the node table on whose segment it lies",
    ),
    "a role that no drawn vessel has": (put("role", "on", 2), "a role is 0"),
    "a segment that is no row of the node table": (
        put("segment", "on", 12),
        "a segment is the row of the node table on whose segment the row lies",
    ),
    "a node that is no row of the node table": (
        put("node", "on", 12),
        "a node is the row of the node table at whose place the row stands, or -1",
    ),
    "a row of the node table that is the node of two rows": (
        put("node", "on_end", "on"),
        "no row of the node table is the node of two rows",
    ),
    "a row that was moved": (scale("x", "on", 1.0 + 1e-6), "has its place"),
    "a row without a place": (put("y", "on", np.nan), "x and y are numbers of mm"),
    "a tissue site of its own": (put("site", "on", 7), "has the tissue site of the row"),
    "a second root": (
        put("parent", "trunk", -1),
        "a root stands at a root of the node table",
    ),
    "a row that skips the row above it": (
        put("parent", "on_end", "second"),
        "hangs on the row that stands at the upper end of its segment",
    ),
    "a row wider than its segment": (
        scale("radius", "on", 1.5),
        "no row is wider than the row of the node table on whose segment it lies",
    ),
    "a row without a lumen": (put("radius", "on", 0.0), "a length above 0 mm"),
    "a radius that is no number": (put("radius", "on", np.nan), "a length above 0 mm"),
    "more blood than its segment has": (
        scale("flow", "on", 1.5),
        "no row carries more than the row of the node table on whose segment it lies",
    ),
    "more blood than its parent": (
        scale("flow", "on", 0.5),
        "no row carries more than its parent",
    ),
    "a flow below 0": (put("flow", "on_end", -1.0), "a number from 0 up"),
    "a length along a stem below 0": (put("along", "on", -0.1), "from 0 mm up"),
    "a fraction for a row": (
        put("node", "on", 2.5),
        "Column 'node' of the drawn table holds whole",
    ),
    "a word for a place": (
        lambda drawn, row: drawn.__setitem__("x", drawn["x"].astype(str)),
        "Column 'x' of the drawn table holds numbers",
    ),
}


@pytest.mark.parametrize("fault", BROKEN)
def test_a_drawn_table_that_breaks_what_a_rule_has_to_keep_is_refused(fault: str) -> None:
    """The plan names what the table breaks, and the first row that breaks it."""
    change, message = BROKEN[fault]
    state, nodes, row = by_hand(TRUNK, MIXED)

    def rule(table: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
        drawn = wiring.every_row(table, layers, params)
        if "fraction" in fault:
            drawn["node"] = drawn["node"].astype(float)
        change(drawn, row)
        return drawn

    with pytest.raises(ValueError, match=message):
        wiring.eye_plan(state, nodes, drawn_rule=rule)


def test_a_refusal_names_the_first_row_that_breaks_the_rule() -> None:
    """Of three rows that are wider than their segments the first is named, and
    their number."""
    state, nodes, row = by_hand(TRUNK, MIXED)

    def rule(table: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
        drawn = wiring.every_row(table, layers, params)
        drawn.loc[[row["on"], row["up_1"], row["second"]], "radius"] *= 2.0
        return drawn

    first = min(row["on"], row["up_1"], row["second"])
    with pytest.raises(ValueError, match=f"Row {first} is the first of 3 that are otherwise"):
        wiring.eye_plan(state, nodes, drawn_rule=rule)


def test_a_row_that_a_rule_lays_off_its_segment_is_refused() -> None:
    """A rule moves nothing and adds no course that the node table does not have: a
    row of its own lies on the segment that it names, to a millionth of a micrometre,
    carries no site and hangs inside that segment or at its upper end."""
    state, nodes, row = by_hand(TRUNK, MIXED)
    laid = len(nodes)

    def broken(change: Break) -> wiring.DrawnRule:
        def rule(table: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
            drawn = with_a_stem(table, layers, params)
            change(drawn, {**row, "laid": laid})
            return drawn

        return rule

    faults = {
        "lies on the segment that it names": scale("y", "laid", 1.0 + 1e-8),
        "and -1 where it stands at none": put("site", "laid", 105),
        "hangs on the row that stands at the upper end": put("parent", "laid", "second"),
        "no row is wider than the row of the node table": scale("radius", "laid", 1.01),
        "a root stands at a root of the node table": put("parent", "laid", -1),
    }
    for message, change in faults.items():
        with pytest.raises(ValueError, match=message):
            wiring.eye_plan(state, nodes, drawn_rule=broken(change))
    # a hair off the line is on it, and so is a last digit more of lumen or of blood
    for change in (
        scale("y", "laid", 1.0 + 1e-12),
        scale("radius", "laid", 1.0 + 1e-14),
        scale("flow", "laid", 1.0 + 1e-12),
    ):
        wiring.eye_plan(state, nodes, drawn_rule=broken(change))
    for no_table in (None, {"x": [0.0]}, np.zeros((3, 11))):
        with pytest.raises(ValueError, match="returns the drawn table, a pandas DataFrame"):
            wiring.eye_plan(state, nodes, drawn_rule=lambda *given: no_table)
    for no_rule in (3, "every_row", (wiring.every_row,)):
        with pytest.raises(ValueError, match="A rule for what is drawn is a function of"):
            wiring.eye_plan(state, nodes, drawn_rule=no_rule)  # type: ignore[arg-type]


#######################
# What a plan is of   #
#######################


def test_no_field_enters_the_plan(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """A plan is made of the eye alone, so two plans of one eye are equal: table,
    pathways, record and draws."""
    state, nodes = grown[0]
    first, second = plans[0], eye_plan(state, nodes)
    assert second is not first
    pd.testing.assert_frame_equal(first.table, second.table, check_exact=True)
    pd.testing.assert_frame_equal(first.pathways, second.pathways, check_exact=True)
    for table in ("table", "pathways"):
        for column in getattr(first, table).columns:
            ours, theirs = getattr(first, table)[column], getattr(second, table)[column]
            if ours.dtype != object:
                assert ours.to_numpy().tobytes() == theirs.to_numpy().tobytes(), column
    assert first.drawn_record == second.drawn_record and first.params == second.params
    assert first.anat == second.anat and first.seed == second.seed == GROWN_SEEDS[0]
    x, y = np.linspace(-3.0, 3.0, 500), np.linspace(2.0, -2.0, 500)
    np.testing.assert_array_equal(first.artery_on_top(x, y), second.artery_on_top(x, y))
    np.testing.assert_array_equal(first.course_draws(x, y), second.course_draws(x, y))
    for ours, theirs in zip(first.warp(x, y), second.warp(x, y)):
        np.testing.assert_array_equal(ours, theirs)
    # and the plan of another eye is another
    assert len(plans[1].table) != len(first.table)
    assert (plans[1].artery_on_top(x, y) != first.artery_on_top(x, y)).mean() > 0.2


def test_the_plan_of_a_seed_is_the_plan_it_was(plans: list[wiring.EyePlan]) -> None:
    """The kinds, names, flows and beginnings of one eye and the three draws of its
    tissue, as this version makes them. The numbers of rows are not held: a node table
    can have a node more or less on another processor."""
    plan, held = plans[0], THE_PLAN_OF_THE_SEED
    assert plan.seed == SEED
    pathways = plan.pathways
    assert len(pathways) == held["pathways"]
    assert (pathways["vessel"] == ARTERY).sum() == held["arterial"]
    assert pathways["kind"].value_counts().to_dict() == held["kinds"]
    assert pathways["widened"].sum() == held["widened"]
    assert tuple(pathways["name"][:3]) == held["first_names"]
    assert tuple(pathways["name"][-3:]) == held["last_names"]
    assert pathways["flow"].iloc[0] == pytest.approx(held["first_flow"], rel=1e-9)
    assert pathways["flow"].max() == pytest.approx(held["largest_flow"], rel=1e-9)
    from_terminal = np.column_stack(
        [pathways["begin_x"] - pathways["x"], pathways["begin_y"] - pathways["y"]]
    )
    np.testing.assert_allclose(
        from_terminal[-1], held["last_begin_from_its_terminal"], rtol=0, atol=1e-9
    )
    deep = pathways["kind"].str.contains("D").to_numpy()
    mean = np.hypot(*from_terminal[deep].T).mean()
    assert mean == pytest.approx(held["mean_begin_from_its_terminal"], abs=1e-9)
    x = np.array([-2.0, -1.0, 0.0, 1.0, 2.0, 5.5, 6.5, 7.5])
    y = np.array([0.3, -0.2, 0.1, 0.0, -0.4, 0.25, 0.35, -0.15])
    assert tuple(plan.artery_on_top(x, y).tolist()) == held["artery_on_top"]
    place = (0.1234567, -0.7654321)
    assert tuple(plan.course_draws(*place).tolist()) == held["course_draws"]
    np.testing.assert_allclose(np.array(plan.warp(*place)), held["warp"], rtol=0, atol=1e-9)


def test_the_plan_of_a_node_table_that_was_saved_is_the_plan_of_the_eye(
    grown: list[tuple[dict[str, Any], pd.DataFrame]],
    plans: list[wiring.EyePlan],
    tmp_path: Path,
) -> None:
    """A node table that was written and read again gives the plan of the eye. The
    eye need not be grown again for it: of its state a plan reads the seed, the
    anatomy and the parameters of the engine."""
    state, nodes = grown[1]
    table_path, _ = network.save_network(nodes, tmp_path / "eye.parquet")
    read = network.load_network(table_path)
    anatomy = plexus.eye_anatomy(state["seed"], COARSE_PLEXUS)
    of_the_eye = {
        "seed": state["seed"],
        "anat": anatomy,
        "params": plexus.parameters(COARSE_PLEXUS),
    }
    plan = eye_plan(of_the_eye, read)
    pd.testing.assert_frame_equal(plan.table, plans[1].table, check_exact=True)
    pd.testing.assert_frame_equal(plan.pathways, plans[1].pathways, check_exact=True)
    assert plan.anat == plans[1].anat and plan.drawn_record == plans[1].drawn_record
    assert plan.layers.describe() == plans[1].layers.describe()


def test_a_plan_is_made_of_the_layers_and_the_landmarks_of_its_eye(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """Without a layer model the plan makes the one of the state; one that is given is
    the one it keeps. The landmarks are those that the node table carries, the
    parameters those of the beds with what was given in their place."""
    state, nodes = grown[0]
    plan = plans[0]
    assert type(plan) is wiring.EyePlan and type(plan.layers) is Layers
    assert plan.layers.describe() == Layers.of_state(state).describe()
    assert plan.anat == nodes.attrs["anat"] and plan.anat is not nodes.attrs["anat"]
    assert plan.anat["eye"] is not nodes.attrs["anat"]["eye"]
    assert plan.params == bed_params.parameters(EVERY_ROW)
    assert plan.params is not bed_params.PARAMS

    class Changed(Layers):
        """A layer model of the same eye that is another object."""

    given = Changed.of_state(state, {"t_crit": (110.0, 0.0)})
    with_layers = eye_plan(state, nodes, {"deep_cover": 0.3}, given)
    assert with_layers.layers is given and with_layers.params["deep_cover"] == 0.3
    assert with_layers.pathways["widened"].sum() > plan.pathways["widened"].sum()
    # the blood flow of the eye is a trait of its layers
    assert given.traits["blood_flow"] == plan.layers.traits["blood_flow"]
    np.testing.assert_array_equal(with_layers.table["flow"], plan.table["flow"])
    # a thicker retina asked of the deep bed: more beginnings go back to their terminals
    deep = with_layers.pathways["kind"].str.contains("D")
    back = (with_layers.pathways["begin_x"] == with_layers.pathways["x"]) & deep
    usual = plan.pathways["kind"].str.contains("D")
    assert back.sum() > ((plan.pathways["begin_x"] == plan.pathways["x"]) & usual).sum()


def test_the_layers_of_an_eye_follow_what_is_asked_of_its_beds(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """The numbers of the side trees belong to layers of their own, eight overrides of the
    layer model (``layers.SIDE_TREE_LAYERS``). Where the parameters of the beds ask for side
    trees the layers of an eye have them without a word, those of ``eye_layers`` as those of
    a plan; overrides that are given stand over them name by name, also one that says the
    default of the layer model. Where the parameters do not ask for side trees, or nothing is
    said of the beds, the overrides that are given are all and none of the eight is taken. A
    layer model that a plan is given is taken as it is. What overrides may be is for the
    layer model to say, in its own words, with side trees as without."""
    state, nodes = grown[0]
    asked = {"side_trees": 1}
    own = {"sheet_level": LAYER_PARAMS["sheet_level"], "cover": 7.0}
    over_them = {**SIDE_TREE_LAYERS, **own}
    assert len(over_them) == 9 and SIDE_TREE_LAYERS["sheet_level"] == 1.0
    before = copy.deepcopy(SIDE_TREE_LAYERS), dict(own)

    def described(overrides: dict[str, Any] | None) -> dict[str, Any]:
        return Layers.of_state(state, overrides).describe()

    models = [described(each) for each in (None, own, SIDE_TREE_LAYERS, over_them)]
    assert all(models.count(model) == 1 for model in models)

    for of_beds in (None, {}, {"side_trees": 0}, bed_params.parameters()):
        assert wiring.layer_overrides(None, of_beds) is None
        assert wiring.layer_overrides(own, of_beds) is own
        assert wiring.eye_layers(state, None, of_beds).describe() == described(None)
        assert wiring.eye_layers(state, own, of_beds).describe() == described(own)
    for of_beds in (asked, bed_params.parameters(asked)):
        for nothing in (None, {}):
            assert wiring.layer_overrides(nothing, of_beds) == SIDE_TREE_LAYERS
        assert wiring.layer_overrides(own, of_beds) == over_them
        made = wiring.eye_layers(state, None, of_beds)
        assert type(made) is Layers and made.describe() == described(SIDE_TREE_LAYERS)
        assert wiring.eye_layers(state, own, of_beds).describe() == described(over_them)
    assert (SIDE_TREE_LAYERS, own) == before

    assert plans[0].layers.describe() == described(None)
    plan = wiring.eye_plan(state, nodes, asked)
    assert plan.layers.describe() == described(SIDE_TREE_LAYERS)
    given = Layers.of_state(state)
    assert wiring.eye_plan(state, nodes, asked, given).layers is given
    for refused, words in (
        ({"sheet": 1.0}, "Unknown parameters of the layer model"),
        ({"sheet_level": 1.5}, "'sheet_level' of the layer model is a share from 0 to 1"),
        ("sheet_level", "parameters of the layer model are given as a dictionary"),
    ):
        for of_beds in ({}, asked):
            with pytest.raises(ValueError, match=words):
                wiring.eye_layers(state, refused, of_beds)  # type: ignore[arg-type]


def test_the_parameters_of_the_plan_are_read(
    grown: list[tuple[dict[str, Any], pd.DataFrame]],
) -> None:
    """The shares of the kinds, the cover of the deep bed and the reach of a
    beginning are the parameters in force."""
    state, nodes = grown[0]

    def pathways(**params: Any) -> pd.DataFrame:
        return eye_plan(state, nodes, params).pathways

    arterial = pathways()["vessel"] == ARTERY
    assert set(pathways(artery_fed_straight=1.0)["kind"][arterial]) == {"I"}
    assert set(pathways(artery_fed_straight=0.0)["kind"][arterial]) == {"SI"}
    only_deep = pathways(venous_kinds=(0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0))
    assert set(only_deep["kind"][~arterial]) == {"D"} and not only_deep["widened"].any()
    only_superficial = pathways(venous_kinds=[1, 0, 0, 0, 0, 0, 0])
    assert set(only_superficial["kind"][~arterial]) == {"S", "SD"}
    assert (only_superficial["kind"] == "SD").equals(only_superficial["widened"])
    assert pathways(deep_cover=20.0)["widened"].sum() <= 1
    at_once = pathways(collecting_from_terminal=0.0)
    np.testing.assert_array_equal(at_once[["begin_x", "begin_y"]], at_once[["x", "y"]])


#######################
# Three draws         #
#######################


def test_which_vessel_is_on_top_is_a_hash_of_the_cell_of_the_crossing(
    plans: list[wiring.EyePlan],
) -> None:
    """The artery lies on top with 0.77 temporal of the centre of the disc and with
    0.62 nasal of it, by a hash of the cell of 20 um that holds the crossing point
    rounded to 1 nm."""
    plan = plans[0]
    numbers = np.arange(40_000)
    # the middles of 800 by 50 cells
    x = -8.0 + 0.020 * (numbers % 800) + 0.010
    y = -4.0 + 0.020 * (numbers // 800) + 0.010
    on_top = plan.artery_on_top(x, y)
    assert on_top.dtype == bool and on_top.shape == x.shape
    disc_x = plan.anat["disc"][0]
    nasal = x > disc_x
    assert nasal.sum() > 5000 and (~nasal).sum() > 5000
    assert (
        abs(on_top[~nasal].mean() - 0.77) < 0.02 and abs(on_top[nasal].mean() - 0.62) < 0.02
    )
    key, stream = tissue.seed_key(plan.seed), tissue.STREAMS["crossing"]
    cell_i = np.floor(np.round(x, 6) / 0.020).astype(np.int64)
    cell_j = np.floor(np.round(y, 6) / 0.020).astype(np.int64)
    drawn = tissue.hash01(key, stream, cell_i, cell_j)
    np.testing.assert_array_equal(on_top, drawn < np.where(nasal, 0.62, 0.77))
    # one cell, one answer, but for the cells through which the line of the disc runs
    off_the_line = np.abs(x - disc_x) > 0.020
    for across, along in ((0.009, 0.004), (-0.009, -0.009)):
        elsewhere = plan.artery_on_top(x + across, y + along)
        np.testing.assert_array_equal(elsewhere[off_the_line], on_top[off_the_line])
    # and the next cell another, in a third of the cells
    assert 0.25 < (plan.artery_on_top(x + 0.020, y) != on_top)[off_the_line].mean() < 0.5
    # the place is rounded to 1 nm before its cell is taken: two places a hair to either
    # side of the border of two cells are one crossing
    border = x - 0.010
    np.testing.assert_array_equal(
        plan.artery_on_top(border - 4.0e-10, y), plan.artery_on_top(border + 4.0e-10, y)
    )
    # and two places 3 nm to either side of it are two
    two = plan.artery_on_top(border - 3.0e-6, y) != plan.artery_on_top(border + 3.0e-6, y)
    assert 0.25 < two[off_the_line].mean() < 0.5
    # a place alone as in an array
    assert plan.artery_on_top(x[7], y[7]) == on_top[7]
    squares = plan.artery_on_top(x.reshape(50, 800), y.reshape(50, 800))
    np.testing.assert_array_equal(squares.ravel(), on_top)


def test_which_vessel_is_on_top_follows_its_parameters(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """The two shares of ``artery_on_top`` hold temporal and nasal of the centre of
    the disc, and ``crossing_cell`` is the side of the cells."""
    state, nodes = grown[0]
    x = np.linspace(-6.0, 8.0, 3001)
    y = np.linspace(-3.0, 3.0, 3001)
    disc_x = plans[0].anat["disc"][0]
    always = eye_plan(state, nodes, {"artery_on_top": (1.0, 0.0)})
    np.testing.assert_array_equal(always.artery_on_top(x, y), x <= disc_x)
    wide = eye_plan(state, nodes, {"crossing_cell": 0.5})
    on_top = wide.artery_on_top(x, y)
    same_cell = (
        np.floor(np.round(x[1:], 6) / 0.5) == np.floor(np.round(x[:-1], 6) / 0.5)
    ) & (np.floor(np.round(y[1:], 6) / 0.5) == np.floor(np.round(y[:-1], 6) / 0.5))
    same_side = (x[1:] > disc_x) == (x[:-1] > disc_x)
    assert (on_top[1:] == on_top[:-1])[same_cell & same_side].all()
    assert (plans[0].artery_on_top(x, y) != on_top).mean() > 0.1


def test_the_waviness_of_the_tissue_is_two_smooth_noises(plans: list[wiring.EyePlan]) -> None:
    """Two noises of zero mean and unit variance with wavelengths of 0.045 to 0.14 mm,
    one for x and one for y: the noises of the streams ``warp_x`` and ``warp_y`` of
    the eye, the same for a place wherever it stands in an array."""
    plan = plans[0]
    grid = np.linspace(-1.5, 1.5, 301)
    x, y = (axis.ravel() for axis in np.meshgrid(grid, grid))
    in_x, in_y = plan.warp(x, y)
    key = tissue.seed_key(plan.seed)
    places = np.column_stack([x, y])
    for values, stream in ((in_x, "warp_x"), (in_y, "warp_y")):
        assert values.shape == x.shape and values.dtype == np.float64
        assert abs(values.mean()) < 0.05 and abs(values.var() - 1.0) < 0.1
        field = tissue.waves(key, tissue.STREAMS[stream], (0.045, 0.14))
        np.testing.assert_array_equal(values, tissue.noise(places, field))
    assert abs(np.corrcoef(in_x, in_y)[0, 1]) < 0.1
    # smooth: a place 1 um away has nearly the same number, one 0.1 mm away another
    assert (plan.warp(x + 0.001, y)[0] - in_x).std() < 0.1
    assert (plan.warp(x + 0.1, y)[0] - in_x).std() > 1.0
    some = np.array([5, 77_777, 300, 90_600, 1234])
    for ours, theirs in zip(plan.warp(x[some], y[some]), (in_x, in_y)):
        np.testing.assert_array_equal(ours, theirs[some])
    alone = plan.warp(x[some[1]], y[some[1]])
    assert (float(alone[0]), float(alone[1])) == (in_x[some[1]], in_y[some[1]])
    squares = plan.warp(x.reshape(301, 301), y.reshape(301, 301))
    np.testing.assert_array_equal(squares[1].ravel(), in_y)
    other = plans[1].warp(x, y)[0]
    assert abs(np.corrcoef(in_x, other)[0, 1]) < 0.1


def test_the_four_numbers_of_a_course_are_hashes_of_the_cell_of_its_middle(
    plans: list[wiring.EyePlan],
) -> None:
    """Four numbers in [0, 1) for a vessel, hashes of the 1 um cell that holds the
    middle of its straight line and of the numbers 1 to 4."""
    plan = plans[0]
    numbers = np.arange(30_000)
    # a third of a um and three quarters of a um into 30,000 cells
    x = 0.001 * (37 * (numbers % 300) - 1500) + 3.3e-4
    y = 0.001 * (750 - 53 * (numbers // 300)) + 7.7e-4
    draws = plan.course_draws(x, y)
    assert draws.shape == (len(x), 4) and draws.dtype == np.float64
    assert (draws >= 0.0).all() and (draws < 1.0).all()
    assert (np.abs(draws.mean(axis=0) - 0.5) < 0.01).all()
    assert (np.abs(np.corrcoef(draws.T) - np.eye(4)) < 0.03).all()
    key, stream = tissue.seed_key(plan.seed), tissue.STREAMS["course"]
    cell_i, cell_j = np.floor(x / 0.001).astype(np.int64), np.floor(y / 0.001).astype(
        np.int64
    )
    for draw in (1, 2, 3, 4):
        expected = tissue.hash01(key, stream, cell_i, cell_j, draw)
        np.testing.assert_array_equal(draws[:, draw - 1], expected)
    # the same within a cell, whatever the last digits of the middle
    np.testing.assert_array_equal(plan.course_draws(x + 2.0e-4, y - 3.0e-4), draws)
    np.testing.assert_array_equal(plan.course_draws(x[11], y[11]), draws[11])
    np.testing.assert_array_equal(
        plan.course_draws(x.reshape(100, 300), y.reshape(100, 300)),
        draws.reshape(100, 300, 4),
    )
    assert (plans[1].course_draws(x, y) != draws).all()


#######################
# What is refused     #
#######################


def test_parameters_that_the_beds_do_not_have_or_cannot_mean_are_refused(
    trunk: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """The parameters are merged as the dictionary of the beds merges them, and those
    of the plan are held to what they mean."""
    state, nodes, _ = by_hand(TRUNK, MIXED)
    refused = {
        "Unknown parameters of the capillary beds": {"deep_covers": 0.45},
        "'venous_kinds' of the capillary beds takes 7 values": {"venous_kinds": (0.5, 0.5)},
        "none below 0, and 1 in all": {
            "venous_kinds": (0.3, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01)
        },
        "none below 0, and 1 in all, like": {"venous_kinds": (1.2, -0.2, 0, 0, 0, 0, 0)},
        "'artery_fed_straight' of the capillary beds is a share from 0 to 1": {
            "artery_fed_straight": 1.5
        },
        "'deep_cover' of the capillary beds is a length above 0 mm": {"deep_cover": 0.0},
        "'crossing_cell' of the capillary beds is a length above 0 mm": {
            "crossing_cell": -0.02
        },
        "'collecting_apart' of the capillary beds is a distance from 0 mm up": {
            "collecting_apart": -0.1
        },
        "'collecting_from_terminal' of the capillary beds is a distance from 0": {
            "collecting_from_terminal": -0.26
        },
        "wavelengths of a noise are two lengths above 0 mm": {"warp_lengths": (0.0, 0.14)},
        "'stems' of the capillary beds is a switch": {"stems": 2},
    }
    for message, params in refused.items():
        with pytest.raises(ValueError, match=message):
            eye_plan(state, nodes, params)
    # every parameter in force is taken as it is
    plan, _ = trunk
    again = eye_plan(state, nodes, plan.params)
    pd.testing.assert_frame_equal(again.pathways, plan.pathways, check_exact=True)


def test_a_plan_is_made_of_one_eye(
    grown: list[tuple[dict[str, Any], pd.DataFrame]],
) -> None:
    """The state, the node table and the layers are those of one eye; what is none of
    them is refused in words."""
    state, nodes = grown[0]
    other_state, other_nodes = grown[1]
    with pytest.raises(
        ValueError, match="not that of the eye of the growth state.*differ in"
    ):
        eye_plan(state, other_nodes)
    with pytest.raises(
        ValueError, match="layers are those of seed 12 and the growth state is"
    ):
        eye_plan(state, nodes, layers=Layers.of_state(other_state))
    with pytest.raises(
        ValueError, match="the layer model of the eye, a layers.Layers; got dict"
    ):
        eye_plan(state, nodes, layers={"seed": GROWN_SEEDS[0]})  # type: ignore[arg-type]
    for no_state in (None, 11, {"seed": GROWN_SEEDS[0]}, {"anat": {"disc": [4.0, 0.5]}}):
        with pytest.raises(ValueError, match="made of its growth state.*without the anatomy"):
            eye_plan(no_state, nodes)  # type: ignore[arg-type]
    without_seed = {name: state[name] for name in ("anat", "params")}
    with pytest.raises(ValueError, match="made of its growth state.*without the seed"):
        eye_plan(without_seed, nodes)
    for no_seed in (None, 11.0, "11"):
        with pytest.raises(ValueError, match="without the seed"):
            eye_plan({**without_seed, "seed": no_seed}, nodes)
    with pytest.raises(ValueError, match="Layers.of_state takes a growth state"):
        eye_plan({"seed": state["seed"], "anat": state["anat"]}, nodes)


def test_what_is_no_node_table_is_refused() -> None:
    """A node table has the columns that a plan reads, rows numbered from 0, parents
    among its rows and the landmarks of its eye."""
    state, nodes, row = by_hand(TRUNK, MIXED)
    layers = Layers.of_state(state)

    def refused(table: Any, message: str) -> None:
        with pytest.raises(ValueError, match=message):
            eye_plan(state, table)
        with pytest.raises(ValueError, match=message):
            wiring.every_row(table, layers, bed_params.parameters())

    refused(
        nodes.to_numpy(), "as geometry.vessel_nodes and network.generate give it; got ndarray"
    )
    refused(nodes.drop(columns=["site", "flow"]), r"lacks the columns \['flow', 'site'\]")
    late = nodes.set_axis(np.arange(1, len(nodes) + 1))
    late.attrs = nodes.attrs
    refused(late, "numbered from 0 up in the order in which they stand")
    for column, value, message in (
        ("parent", 99, "names parents that are not among its rows"),
        ("parent", row["on"], "names parents that are not among its rows"),
        ("x", np.inf, "a row without a place"),
        ("site", 2.5, "Column 'site' of the node table holds whole numbers"),
        ("radius", "wide", "Column 'radius' of the node table holds numbers"),
    ):
        changed = nodes.astype({column: object if isinstance(value, str) else float})
        changed.loc[row["on"], column] = value
        refused(changed, message)
    bare = nodes.copy()
    bare.attrs = {}
    with pytest.raises(ValueError, match=r"landmarks of its eye in attrs\['anat'\]"):
        eye_plan(state, bare)
    bare.attrs["anat"] = {"disc": [4.6, 0.5]}
    with pytest.raises(ValueError, match=r"landmarks of its eye in attrs\['anat'\]"):
        eye_plan(state, bare)


def test_a_table_without_an_artery_that_ends_has_no_plan() -> None:
    """The blood flow of the eye is shared among the terminals of its arteries."""
    veins = {name: entry for name, entry in TRUNK.items() if name.startswith("vein")}
    alone = {**veins, "artery": (None, 0.0, 0.0, 10.0, ARTERY, 1)}
    for tree in (veins, alone):
        state, nodes, _ = by_hand(tree)
        with pytest.raises(
            ValueError, match="no arterial tree that hands blood to a terminal"
        ):
            eye_plan(state, nodes)
    state, nodes, _ = by_hand(TRUNK)
    with pytest.raises(ValueError, match="no arterial tree that hands blood to a terminal"):
        eye_plan(state, nodes.iloc[:0])
    # an eye without a vein has a plan
    arteries = {name: entry for name, entry in TRUNK.items() if not name.startswith("vein")}
    state, nodes, row = by_hand(arteries)
    plan = eye_plan(state, nodes)
    assert set(plan.pathways["kind"]) <= {"I", "SI"} and len(plan.pathways) == 3
    np.testing.assert_array_equal(
        plan.pathways[["begin_x", "begin_y"]], plan.pathways[["x", "y"]]
    )


def test_a_subclass_gives_other_draws(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """The kinds and the beginnings are drawn through two methods, which are given the
    vessel type, the tissue site and the row of every terminal; what is not one
    number per terminal is refused."""
    state, nodes = grown[0]
    seen: dict[str, tuple[np.ndarray, ...]] = {}

    class Other(wiring.EyePlan):
        def _kind_draw(
            self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray
        ) -> np.ndarray:
            seen["kinds"] = (vtype, site, row)
            return np.where(row % 2 == 0, 0.0, 0.999)

        def _begin_draws(
            self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray
        ) -> tuple[np.ndarray, np.ndarray]:
            seen["begins"] = (vtype, site, row)
            return super()._begin_draws(vtype, site, row)

    plan = Other.of_eye(state, nodes, EVERY_ROW)
    assert type(plan) is Other and type(eye_plan(state, nodes)) is wiring.EyePlan
    usual = plans[0].pathways
    even = (plan.pathways["terminal"] % 2 == 0).to_numpy()
    arterial = (plan.pathways["vessel"] == ARTERY).to_numpy()
    assert set(plan.pathways["kind"][arterial & even]) == {"I"}
    assert set(plan.pathways["kind"][arterial & ~even]) == {"SI"}
    assert set(kind_as_drawn(plan.pathways)[~arterial & even]) == {"S"}
    assert set(plan.pathways["kind"][~arterial & ~even]) == {"SD"}
    np.testing.assert_array_equal(plan.pathways["name"], usual["name"])
    np.testing.assert_array_equal(plan.pathways["flow"], usual["flow"])
    for given in seen.values():
        np.testing.assert_array_equal(given[0], usual["vessel"])
        np.testing.assert_array_equal(given[1], plan.table["site"][usual["terminal"]])
        np.testing.assert_array_equal(given[2], usual["terminal"])

    class Short(wiring.EyePlan):
        def _kind_draw(
            self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray
        ) -> np.ndarray:
            return np.zeros(3)

    with pytest.raises(
        ValueError, match="Short draws the kinds as one finite number per terminal"
    ):
        Short.of_eye(state, nodes, EVERY_ROW)

    class Nowhere(wiring.EyePlan):
        def _begin_draws(
            self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray
        ) -> tuple[np.ndarray, np.ndarray]:
            return np.full(len(row), 0.5), np.full(len(row), np.nan)

    with pytest.raises(ValueError, match="Nowhere draws the directions of the beginnings"):
        Nowhere.of_eye(state, nodes, EVERY_ROW)


#######################
# The eye is left     #
#######################


def test_a_plan_changes_nothing_of_its_eye(
    grown: list[tuple[dict[str, Any], pd.DataFrame]],
) -> None:
    """The growth state and the node table are read and not changed, and no generator
    of random numbers is advanced: that of the engine, numpy's and Python's."""
    state, nodes = grown[2]
    state_before, nodes_before = copy.deepcopy(state), nodes.copy(deep=True)
    attrs_before = copy.deepcopy(nodes.attrs)
    numpy_before, python_before = np.random.get_state(), random.getstate()
    plan = eye_plan(state, nodes)
    x, y = plan.table["x"].to_numpy()[:2000], plan.table["y"].to_numpy()[:2000]
    plan.artery_on_top(x, y), plan.warp(x, y), plan.course_draws(x, y)
    plan.twig(int(plan.pathways["terminal"][0]))
    numpy_after = np.random.get_state()
    assert numpy_after[0] == numpy_before[0] and numpy_after[2:] == numpy_before[2:]
    np.testing.assert_array_equal(numpy_after[1], numpy_before[1])
    assert random.getstate() == python_before
    pd.testing.assert_frame_equal(nodes, nodes_before, check_exact=True)
    assert nodes.attrs == attrs_before
    assert set(state) == set(state_before)
    np.testing.assert_array_equal(state["pts"], state_before["pts"])
    assert repr(state["anat"]) == repr(state_before["anat"])
    assert state["params"] == state_before["params"]
    for vessel_type in (ARTERY, VEIN):
        for entry in ("par", "flow", "attached"):
            np.testing.assert_array_equal(
                getattr(state["trees"][vessel_type], entry),
                getattr(state_before["trees"][vessel_type], entry),
            )
    if "rng" in state:
        assert state["rng"].bit_generator.state == state_before["rng"].bit_generator.state


def test_a_plan_keeps_what_was_made_once_for_its_eye(
    trunk: tuple[wiring.EyePlan, dict[str, int]],
) -> None:
    """``EyePlan.kept`` makes what it is asked for at the first call under a name and
    returns that at every later call, without making it again: the same object, whatever
    the later call would have made. Every name has its own, a subclass has the method,
    two plans keep apart, and the plan itself is what it was: its table, its pathways
    and its parameters are not touched."""
    plan, _ = trunk
    table, pathways = plan.table.copy(deep=True), plan.pathways.copy(deep=True)
    params = dict(plan.params)
    calls: list[str] = []

    def make(name: str) -> dict[str, Any]:
        calls.append(name)
        return {"of": name, "values": np.arange(3)}

    first = plan.kept("forest", lambda: make("first"))
    again = plan.kept("forest", lambda: make("again"))
    assert again is first and first["of"] == "first" and calls == ["first"]
    other = plan.kept(("forest", 2), lambda: make("other"))
    assert other is not first and other["of"] == "other" and calls == ["first", "other"]
    assert plan.kept(("forest", 2), lambda: make("never")) is other
    # what is kept may be anything, None too: it is made once all the same
    assert plan.kept("nothing", lambda: calls.append("nothing")) is None
    assert plan.kept("nothing", lambda: calls.append("nothing")) is None
    assert calls == ["first", "other", "nothing"]

    state, nodes, _ = by_hand(TRUNK, MIXED)
    another = eye_plan(state, nodes)
    assert another.kept("forest", lambda: make("of another plan")) is not first

    class WithOtherDraws(wiring.EyePlan):
        """A plan of another class, as the reference of the beds has one."""

    of_a_subclass = WithOtherDraws.of_eye(state, nodes)
    made = of_a_subclass.kept("forest", lambda: make("of a subclass"))
    assert of_a_subclass.kept("forest", lambda: make("never")) is made

    pd.testing.assert_frame_equal(plan.table, table, check_exact=True)
    pd.testing.assert_frame_equal(plan.pathways, pathways, check_exact=True)
    assert plan.params == params


def test_an_eye_whose_plan_is_asked_at_every_step_develops_as_one_left_alone() -> None:
    """The plan of an eye can be made on the way, and making it draws nothing from the
    generator of the engine: the eye goes on as it would have."""

    def as_grown(steps: int, asked: bool) -> dict[str, Any]:
        state = plexus.init_state(SEED, COARSE_PLEXUS)
        for _ in range(steps):
            if asked:
                nodes = geometry.vessel_nodes(state)
                plan = eye_plan(state, nodes)
                assert len(plan.pathways) > 10 and len(plan.table) == len(nodes)
                x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
                plan.artery_on_top(x, y), plan.warp(x, y), plan.course_draws(x, y)
            plexus.step(state)
        return state

    alone, asked = as_grown(12, asked=False), as_grown(12, asked=True)
    for vessel_type in (ARTERY, VEIN):
        for entry in ("par", "flow", "attached"):
            np.testing.assert_array_equal(
                getattr(asked["trees"][vessel_type], entry),
                getattr(alone["trees"][vessel_type], entry),
            )
    np.testing.assert_array_equal(asked["pts"], alone["pts"])
    pd.testing.assert_frame_equal(
        geometry.vessel_nodes(asked), geometry.vessel_nodes(alone), check_exact=True
    )
    assert asked["step"] == 12 and asked["trees"][ARTERY].attached.sum() > 50


def test_the_plan_is_the_same_where_numpy_raises(
    grown: list[tuple[dict[str, Any], pd.DataFrame]], plans: list[wiring.EyePlan]
) -> None:
    """A simulation has numpy raise for every floating-point event; the plan and its
    draws are computed there as anywhere."""
    state, nodes = grown[1]
    x, y = np.linspace(-2.0, 6.0, 400), np.linspace(-1.0, 1.0, 400)
    with np.errstate(all="raise"):
        plan = eye_plan(state, nodes)
        draws = (plan.artery_on_top(x, y), *plan.warp(x, y), plan.course_draws(x, y))
        with pytest.raises(
            ValueError, match="no row is wider than the row of the node table"
        ):
            wiring.eye_plan(
                state,
                nodes,
                drawn_rule=lambda *given: wiring.every_row(*given).assign(radius=0.2),
            )
        with pytest.raises(ValueError, match="x and y are numbers of mm"):
            wiring.eye_plan(
                state,
                nodes,
                drawn_rule=lambda *given: wiring.every_row(*given).assign(y=np.nan),
            )
    usual = plans[1]
    pd.testing.assert_frame_equal(plan.table, usual.table, check_exact=True)
    pd.testing.assert_frame_equal(plan.pathways, usual.pathways, check_exact=True)
    expected = (usual.artery_on_top(x, y), *usual.warp(x, y), usual.course_draws(x, y))
    for ours, theirs in zip(draws, expected):
        np.testing.assert_array_equal(ours, theirs)


#######################
# The module          #
#######################


def test_the_module_reads_the_tissue_the_layers_and_the_parameters_and_makes_no_generator() -> (
    None
):
    """Of the modules of the capillary beds the plan imports the randomness of the
    tissue, the layer model and the parameters, and none that is built on it; like
    them it makes no random generator. Its public names are the plan, the kind of
    rule that says what is drawn, and the three rules: every row, kept segments and
    stems, and kept segments and stems under side trees, with the steps of the last that
    are made on plain arrays, the map by which its vessels wind and the check of its
    numbers; and the layers that an eye has under the parameters of its beds."""
    tree = ast.parse(Path(wiring.__file__).read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "a relative import is an import of the package"
            assert node.module is not None
            imported.update(f"{node.module}.{alias.name}" for alias in node.names)
    of_package = {name for name in imported if name.startswith("vivarium")}
    retina = "vivarium_eye_vessels.retina"
    assert of_package == {
        f"{retina}.ARTERY",
        f"{retina}.VEIN",
        f"{retina}.bed_params",
        f"{retina}.tissue",
        f"{retina}.layers.Layers",
        f"{retina}.layers.SIDE_TREE_LAYERS",
    }
    for module in imported:
        assert "random" not in module and "networkx" not in module, module
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 100, "the module was not read"
    assert not (names | attributes) & {"default_rng", "RandomState", "Generator", "random"}
    public = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_")
    }
    assert public == {
        "EyePlan",
        "every_row",
        "drawn_table",
        "drawn_with_side_trees",
        "steepened",
        "Meander",
        "ironed",
        "shortened",
        "without_steps",
        "tapered",
        "narrowed",
        "side_tree_numbers",
        "layer_overrides",
        "eye_layers",
        "eye_plan",
    }
    assigned = {
        target.id
        for node in tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name) and not target.id.startswith("_")
    }
    assert assigned == {"DrawnRule", "BEYOND_EVERY_ZONE"}
    # the streams that the plan reads are uses of the tissue
    for stream in (
        "pathway_kind",
        "collecting_begin",
        "crossing",
        "course",
        "warp_x",
        "pathway",
    ):
        assert stream in tissue.STREAMS
