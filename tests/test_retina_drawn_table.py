"""What a network draws of the node table: kept segments and stems.

The rule (``wiring.drawn_table``) keeps the wider segments of the node table as they are
and lets every thinner vessel that leaves a kept one end in a short stem. It is held
here in six ways.

- A tree is drawn by hand, with numbers that binary floating point holds, so that every
  row of its drawn table can be counted on paper.
- On two grown eyes the rule is stated a second time, one stem at a time from the text
  of its steps, and what the two statements give is held together row for row; what any
  drawn table of the rule has to keep is asked of these tables directly; and what the
  rule cannot be given is refused by name.
- The plan of an eye takes the rule where the parameter ``stems`` asks for it, which it
  does by default, and names the tips of its stems by the tissue.
- Fields are built with the drawn table, whatever the default of the parameter ``stems``
  is, and held to what the rule promises of a network: every wide segment whole, no wide
  stem, no stem wider than its place in the node table, no drawn vessel across another
  of its kind, the same tissue in every field and the same bytes from every process.
- No choice that belongs to the tip of a stem hangs on the number of a row: with the
  rows of the table in other orders the pathways keep their names and their draws.
- Where the reference files are present, the rule is the code of the design from which
  it was taken, row for row, on three eyes.
"""

import math
import random
import types
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from conftest import (
    EVERY_ROW,
    FOVEA_FIELD,
    SMALL_FIELD,
    STEMS,
    Eye,
    FieldsOfAnEye,
    field_in_a_process,
)
from reference import sources
from scipy.spatial import cKDTree
from test_retina_capillaries import in_square, network_of, the_reference
from test_retina_capillaries_rules import files_of, held_together

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    capillaries,
    geometry,
    interchange,
    plexus,
    tissue,
    wiring,
)
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.vnv import capillary_anatomy

Network = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]
Row = tuple[str | None, float, float, float, float, int, int]

UM = 1e-3
SEED = 11
KEPT, STEM = 0, 1
SUPERFICIAL = 1
DRAWN_COLUMNS = "x y parent radius vtype site node segment role along flow".split()
WHOLE_COLUMNS = ("parent", "vtype", "site", "node", "segment", "role")
# The parameters that the rule reads, with their defaults, stated a second time.
RULES = {
    "keep_um": (15.0, 23.5),
    "keep_radii": (0.8, 1.2),
    "stem_give": 1.2,
    "stem_tip_share": 0.5,
    "stem_piece": 0.025,
    "stem_least": 0.008,
}


def columns(table: pd.DataFrame, *names: str) -> tuple[np.ndarray, ...]:
    """Columns of a table as arrays."""
    return tuple(table[name].to_numpy() for name in names)


#########################
# A tree drawn by hand  #
#########################

# Where the tree stands: temporal and superior, far beyond the distance from which a
# segment is kept only from the wider of the two lumens.
CORNER = (-8.0, 4.0)
# The two calibre traits of the hand-made eye: its arteries are those of an eye of
# average calibre, its veins half as wide.
CALIBER, VEIN_TO_ARTERY = 1.0, 0.5
# The parameters with which the tree is drawn: numbers that halve without a remainder.
BY_HAND = {
    "stem_give": 4.0,
    "stem_tip_share": 0.5,
    "stem_piece": 1 / 32,
    "stem_least": 1 / 128,
}
# The tree, by the names of its rows: parent, x and y (mm from the corner), flow (mm^2
# of tissue), lumen in an eye of average calibre (um), vessel type, tissue site. Among
# the rows of one type the lumen is a function of the flow that never falls with it, as
# in the node table of a grown eye.
TREE: dict[str, Row] = {
    # an artery of three kept segments; its last row has no child and is kept
    "root": (None, 0.0, 0.0, 64.0, 80.0, ARTERY, 10),
    "trunk": ("root", 1.0, 0.0, 64.0, 80.0, ARTERY, 11),
    "on": ("trunk", 2.0, 0.0, 32.0, 48.0, ARTERY, -1),
    "end": ("on", 3.0, 0.0, 2.0, 24.0, ARTERY, 12),
    # a stem that runs its first segment whole, forks, and ends inside both branches
    "a1": ("trunk", 1.0, 1 / 16, 1.0, 16.0, ARTERY, 13),
    "a2": ("a1", 1.0 + 1 / 16, 1 / 16, 0.75, 14.0, ARTERY, -1),
    "a3": ("a1", 1.0 - 1 / 32, 1 / 16, 0.25, 10.0, ARTERY, 14),
    "a4": ("a2", 1.0 + 1 / 8, 1 / 16, 0.75, 14.0, ARTERY, 18),
    # a stem that ends at a node with blood to spare, because too little of the next
    # segment would be drawn
    "c1": ("on", 2.0, 31 / 256, 1.0, 16.0, ARTERY, -1),
    "c2": ("c1", 2.0 + 1 / 16, 31 / 256, 1.0, 16.0, ARTERY, 15),
    # a stem that ends at a row without a child, with blood to spare
    "d1": ("on", 2.0, -1 / 32, 1.0, 16.0, ARTERY, 16),
    # a stem of which nothing is drawn
    "e1": ("trunk", 1.0, -1 / 16, 1 / 32, 8.0, ARTERY, 17),
    # a vein, with a stem that carries no more than the node table does
    "vein": (None, 0.0, -1.0, 64.0, 80.0, VEIN, 20),
    "v1": ("vein", 1.0, -1.0, 64.0, 80.0, VEIN, 21),
    "w1": ("v1", 1.0, -1.0 - 1 / 16, 1.0, 20.0, VEIN, 22),
    "w2": ("w1", 1.0 + 1 / 16, -1.0 - 1 / 16, 0.625, 14.0, VEIN, 23),
}
# The same rows in an order in which a row may stand before its parent, as in the node
# table of a grown eye; the rows with which a stem begins stand in the order a1, e1,
# c1, w1, d1.
MIXED = "c2 a1 a4 end e1 vein on root c1 a3 w2 trunk w1 a2 v1 d1".split()


def by_hand(
    tree: dict[str, Row], order: list[str] | None = None
) -> tuple[pd.DataFrame, dict[str, int]]:
    """The node table of a tree drawn by hand, with its rows in ``order``, and the row
    of every name. It carries the two calibre traits of the hand-made eye."""
    names = list(tree) if order is None else order
    row = {name: number for number, name in enumerate(names)}
    above, x, y, flow, lumen, vtype, site = zip(*(tree[name] for name in names))
    factor = np.where(np.array(vtype) == VEIN, CALIBER * VEIN_TO_ARTERY, CALIBER)
    nodes = pd.DataFrame(
        {
            "x": np.array(x) + CORNER[0],
            "y": np.array(y) + CORNER[1],
            "z": 0.0,
            "parent": np.array([-1 if name is None else row[name] for name in above]),
            "radius": np.array(lumen) * factor / 2000.0,
            "vtype": np.array(vtype),
            "layer": 0,
            "link": -1,
            "flow": np.array(flow),
            "site": np.array(site),
        }
    )
    nodes.attrs["anat"] = {"eye": {"caliber": CALIBER, "vein_to_artery": VEIN_TO_ARTERY}}
    return nodes, row


@pytest.fixture(scope="module")
def layers() -> Layers:
    """The layer model of an eye that is not grown: the rule reads the capillary lumen
    of the eye from it."""
    return Layers.of_seed(SEED)


# What the rule lays on the tree, branch by branch of its stems: the row of the node
# table on whose segment the rows lie, with what the first of them hangs on (a kept row,
# or the last row of another branch), and for every row its place (mm from the corner),
# the blood that is left there (mm^2 of tissue), the mm from the foot of its stem, and
# its lumen in an eye of average calibre (um; None where the law of lumen against flow
# is not linear: below the least flow of the table).
# - a1 runs its segment whole in two rows of 1/32 mm; at the fork 0.75 of blood is left.
# - a2 takes three quarters of it and runs three quarters of its segment in two rows.
# - a3 takes one quarter and runs half of its segment.
# - c1 runs 31/256 mm in four rows and ends at its node: of the next segment 1/256 mm
#   would be drawn, which is less than stem_least.
# - d1 ends at a row that has no child, with more blood than half of what it began with.
# - e1 would run 1/256 mm of its first segment: nothing of it is drawn.
# - w1 leaves 0.75 for its one child, which carries 0.625 in the node table: w2 is drawn
#   with that, half of its segment long.
BRANCHES: dict[str, tuple[str, list[tuple[float, float, float, float, float | None]]]] = {
    "a1": (
        "trunk",
        [(1.0, 1 / 32, 0.875, 1 / 32, 15.0), (1.0, 1 / 16, 0.75, 1 / 16, 14.0)],
    ),
    "a2": (
        "a1",
        [
            (1.0 + 3 / 128, 1 / 16, 0.46875, 11 / 128, 11.75),
            (1.0 + 3 / 64, 1 / 16, 0.375, 7 / 64, 11.0),
        ],
    ),
    "a3": ("a1", [(1.0 - 1 / 64, 1 / 16, 0.125, 5 / 64, 8.0 + 2.0 * 3 / 7)]),
    "c1": (
        "on",
        [
            (2.0, 31 / 1024, 0.87890625, 31 / 1024, 15.03125),
            (2.0, 31 / 512, 0.7578125, 31 / 512, 14.0625),
            (2.0, 93 / 1024, 0.63671875, 93 / 1024, 13.09375),
            (2.0, 31 / 256, 0.515625, 31 / 256, 12.125),
        ],
    ),
    "d1": ("on", [(2.0, -1 / 32, 0.875, 1 / 32, 15.0)]),
    "w1": (
        "v1",
        [
            (1.0, -1.0 - 1 / 32, 0.875, 1 / 32, 18.0),
            (1.0, -1.0 - 1 / 16, 0.75, 1 / 16, 16.0),
        ],
    ),
    "w2": ("w1", [(1.0 + 1 / 32, -1.0 - 1 / 16, 0.5, 3 / 32, None)]),
}
# The branches that run their segment to its node: their last row stands there.
TO_THE_NODE = ("a1", "c1", "d1", "w1")
KEPT_BY_HAND = ("root", "trunk", "on", "end", "vein", "v1")


def assert_the_tree_by_hand(
    drawn: pd.DataFrame,
    nodes: pd.DataFrame,
    row: dict[str, int],
    walked: list[str],
    capillary_um: float,
) -> None:
    """Hold a drawn table of the hand-made tree to what the rule lays on it, the
    branches of its stems in the order ``walked``; ``capillary_um`` is the capillary
    lumen of the eye."""
    assert list(drawn.columns) == DRAWN_COLUMNS
    for name in DRAWN_COLUMNS:
        kind = np.int64 if name in WHOLE_COLUMNS else np.float64
        assert drawn[name].dtype == kind, name
    assert list(drawn.index) == list(range(len(drawn)))
    assert drawn.attrs == {
        "drawn": {
            "rule": "stems",
            "rows_of_the_node_table": 16,
            "rows_kept": 6,
            "stems": 5,
            "rows_of_stems": 13,
        }
    }

    # the kept rows, in the order of the node table and to the last bit
    rows = np.sort([row[name] for name in KEPT_BY_HAND])
    of_kept = drawn.iloc[: len(rows)]
    assert of_kept["node"].tolist() == of_kept["segment"].tolist() == rows.tolist()
    assert (of_kept["role"] == KEPT).all() and (of_kept["along"] == 0.0).all()
    for name in ("x", "y", "radius", "vtype", "site", "flow"):
        assert of_kept[name].to_numpy().tobytes() == nodes[name].to_numpy()[rows].tobytes()
    drawn_row = {int(number): place for place, number in enumerate(rows)}
    above = nodes["parent"].to_numpy()[rows]
    assert of_kept["parent"].tolist() == [drawn_row.get(int(up), -1) for up in above]

    # the stems, branch by branch
    last_of = {name: drawn_row[row[name]] for name in KEPT_BY_HAND}
    number = len(rows)
    for branch in walked:
        on, laid = BRANCHES[branch]
        up = last_of[on]
        vessel, site = TREE[branch][5], TREE[branch][6]
        factor = CALIBER * VEIN_TO_ARTERY if vessel == VEIN else CALIBER
        for place, (x, y, blood, along, lumen) in enumerate(laid):
            found = drawn.iloc[number]
            at_node = branch in TO_THE_NODE and place == len(laid) - 1
            assert found["role"] == STEM and found["vtype"] == vessel, (branch, place)
            assert found["segment"] == row[branch] and found["parent"] == up
            assert found["x"] == CORNER[0] + x and found["y"] == CORNER[1] + y
            assert found["flow"] == blood and found["along"] == along, (branch, place)
            assert found["node"] == (row[branch] if at_node else -1), (branch, place)
            assert found["site"] == (site if at_node else -1), (branch, place)
            if lumen is None:
                # below the least flow of the veins of the table, 0.625 with 14 um: the
                # cube root of the blood, and never less than a capillary of the eye
                lumen = max(14.0 * (blood / 0.625) ** (1 / 3), capillary_um / factor)
            assert found["radius"] == pytest.approx(0.0005 * lumen * factor, rel=1e-13)
            up = number
            number += 1
        last_of[branch] = up
    assert number == len(drawn)


def test_the_stems_of_a_tree_drawn_by_hand(layers: Layers) -> None:
    """The drawn table of the hand-made tree, row for row.

    The four rows of the artery and the two of the vein that are wide enough are kept
    as they are. Five thinner rows hang on them and begin a stem each. The first runs
    its first segment whole, in two rows; at the fork the blood that is left is shared
    three to one, as the node table shares its flow, and each branch ends inside its
    segment where half of its share of what the stem began with is gone. The second
    ends at a node with blood to spare, because less than ``stem_least`` of the next
    segment would be drawn; the third ends at a row that has no child; of the fourth
    nothing is drawn; and the stem of the vein carries no more than the node table
    does. What the node table has beyond the end of a stem is not drawn, and the node
    table is what it was."""
    nodes, row = by_hand(TREE)
    before = nodes.copy(deep=True)
    drawn = wiring.drawn_table(nodes, layers, BY_HAND)
    pd.testing.assert_frame_equal(nodes, before, check_exact=True)
    assert nodes.attrs == before.attrs
    walked = ["a1", "a2", "a3", "c1", "d1", "w1", "w2"]
    assert_the_tree_by_hand(drawn, nodes, row, walked, layers.traits["lumen"])
    # the rows a4 and c2 lie beyond the end of a stem, and e1 on a stem that draws nothing
    for name in ("a4", "c2", "e1"):
        assert row[name] not in set(drawn["segment"])
    # the whole dictionary of parameters is taken as overrides are
    again = wiring.drawn_table(nodes, layers, bed_params.parameters(BY_HAND))
    pd.testing.assert_frame_equal(again, drawn, check_exact=True)
    assert again.attrs == drawn.attrs


def test_the_rows_of_a_stem_follow_the_order_of_the_node_table(layers: Layers) -> None:
    """With the rows of the node table in another order, in which rows stand before
    their parents, the drawn table holds the same rows: the kept rows in the order of
    the node table, then the stems in the order of the rows with which they begin, each
    walked with the first child of a row first. Here the stem of the vein comes before
    the last arterial one, and the shorter branch of the fork before the longer."""
    nodes, row = by_hand(TREE, MIXED)
    assert (nodes["parent"].to_numpy() > np.arange(len(nodes))).sum() >= 5
    drawn = wiring.drawn_table(nodes, layers, BY_HAND)
    walked = ["a1", "a3", "a2", "c1", "w1", "w2", "d1"]
    assert row["a3"] < row["a2"] and row["c1"] < row["w1"] < row["d1"]
    assert_the_tree_by_hand(drawn, nodes, row, walked, layers.traits["lumen"])


@pytest.mark.parametrize("capillary_um", (5.0, 6.4, 6.6, 9.0))
def test_no_stem_is_thinner_than_a_capillary_of_the_eye(
    layers: Layers, capillary_um: float
) -> None:
    """Below the least flow of the node table the lumen of a stem falls with the cube
    root of its blood, and it is never below the capillary lumen of the eye over the
    calibre factor of its type. The tip of the venous stem of the hand-made tree has
    13.0 um by the cube root, as a lumen of an eye of average calibre; its veins are
    half as wide as those, so that is a lumen of 6.5 um, and a capillary of the eye
    that is wider than that decides."""
    nodes, row = by_hand(TREE)
    of_eye = Layers.of_seed(SEED)
    of_eye.traits = dict(of_eye.traits, lumen=capillary_um)
    drawn = wiring.drawn_table(nodes, of_eye, BY_HAND)
    tip = drawn[drawn["segment"] == row["w2"]]
    assert len(tip) == 1
    by_cube_root = 14.0 * 0.8 ** (1 / 3)
    assert by_cube_root == pytest.approx(12.996448, abs=1e-6)
    widest = max(by_cube_root, capillary_um / VEIN_TO_ARTERY)
    assert tip["radius"].iloc[0] == pytest.approx(0.0005 * widest * VEIN_TO_ARTERY, rel=1e-13)
    assert (widest > by_cube_root) == (capillary_um > 6.5)
    # an arterial stem of 8.9 um at its thinnest: a capillary of 9 um is wider
    thinnest = drawn[drawn["segment"] == row["a3"]]["radius"].iloc[0]
    assert thinnest == pytest.approx(0.0005 * max(8.0 + 6 / 7, capillary_um), rel=1e-13)
    walked = ["a1", "a2", "a3", "c1", "d1", "w1", "w2"]
    if capillary_um < 8.0:
        assert_the_tree_by_hand(drawn, nodes, row, walked, capillary_um)


def test_a_stem_is_not_wider_than_the_row_on_which_it_hangs(layers: Layers) -> None:
    """Where the law of lumen against flow would make a row of a stem wider than the
    row on which it hangs, it has the lumen of that row: here the eye has a kept twig
    of 28 um for a flow that a vessel of 16 um carries elsewhere, so the law gives
    the stem beside it 28 um, and the stem hangs on a kept row of 24 um. A stem that
    hangs on a root is not held to the root, which has no segment and so no lumen
    that means one."""
    tree: dict[str, Row] = {
        "root": (None, 0.0, 0.0, 4.0, 40.0, ARTERY, 1),
        "kept": ("root", 1.0, 0.0, 2.0, 24.0, ARTERY, 2),
        "wide": ("kept", 2.0, 0.0, 0.75, 28.0, ARTERY, 3),
        "thin": ("kept", 1.0, 1 / 16, 1.0, 16.0, ARTERY, 4),
        "from_root": ("root", 0.0, 1 / 16, 1.0, 16.0, ARTERY, 5),
    }
    nodes, row = by_hand(tree)
    drawn = wiring.drawn_table(nodes, layers, BY_HAND)
    assert drawn.attrs["drawn"]["rows_kept"] == 3 and drawn.attrs["drawn"]["stems"] == 2
    held = drawn[drawn["segment"] == row["thin"]]
    free = drawn[drawn["segment"] == row["from_root"]]
    assert len(held) == len(free) == 2
    # the law has 28 um from 0.75 mm^2 of tissue on: 0.014 mm of radius
    assert held["radius"].tolist() == [nodes["radius"][row["kept"]]] * 2
    assert held["radius"].iloc[0] == pytest.approx(0.012, rel=1e-13)
    assert free["radius"].tolist() == pytest.approx([0.014, 0.014], rel=1e-13)
    assert (free["radius"] > nodes["radius"][row["from_root"]]).all()


def test_a_segment_is_kept_from_a_lumen_that_rises_with_the_distance_from_the_fovea(
    layers: Layers,
) -> None:
    """A row is kept when its parent is kept and its lumen in an eye of average calibre
    is at least the cut at its place: 15 um within 0.8 mm of the fovea, 23.5 um from
    1.2 mm on, and 19.25 um half way between. A row that is wide enough at its place
    under a row that is not kept is not kept, and a root is kept whatever it is. The
    lumen of a vein is taken over both calibre traits."""
    # two roots far out; at each of three distances from the fovea a row of each type
    # just above the cut there and one just below, each with a child of 24 um farther
    # out, which passes the cut of its own place
    distance = {"near": 0.5, "between": 1.0, "far": 2.0}
    cut = {"near": 15.0, "between": 19.25, "far": 23.5}
    rows: list[tuple[str, str | None, float, float, int]] = [
        ("root", None, 3.0, 9.0, ARTERY),
        ("vein", None, 3.5, 9.0, VEIN),
    ]
    expected = {"root": True, "vein": True}
    for place, from_fovea in distance.items():
        for vessel, of in ((ARTERY, "root"), (VEIN, "vein")):
            for wide in (True, False):
                name = f"{place} {vessel} {'wide' if wide else 'thin'}"
                lumen = cut[place] + (0.125 if wide else -0.125)
                rows.append((name, of, from_fovea, lumen, vessel))
                rows.append((f"{name}, on", name, from_fovea + 2.5, 24.0, vessel))
                expected[name] = expected[f"{name}, on"] = wide
    names = [name for name, *_ in rows]
    number = {name: at for at, name in enumerate(names)}
    vessel = np.array([row[4] for row in rows])
    from_fovea = np.array([row[2] for row in rows])
    lumen = np.array([row[3] for row in rows])
    direction = 0.1 * np.arange(len(rows))
    nodes = pd.DataFrame(
        {
            "x": from_fovea * np.cos(direction),
            "y": from_fovea * np.sin(direction),
            "parent": [-1 if row[1] is None else number[row[1]] for row in rows],
            "radius": lumen * np.where(vessel == VEIN, 1.25 * 0.5, 1.25) / 2000.0,
            "vtype": vessel,
            # a flow that rises with the lumen, so that the eye has one law of the two
            "flow": lumen**3 / 1000.0,
            "site": -1,
        }
    )
    nodes.attrs["anat"] = {"eye": {"caliber": 1.25, "vein_to_artery": 0.5}}
    drawn = wiring.drawn_table(nodes, layers, {})
    kept = np.zeros(len(nodes), dtype=bool)
    kept[drawn["node"][drawn["role"] == KEPT]] = True
    assert {name: bool(kept[number[name]]) for name in names} == expected
    assert sum(expected.values()) == 14 and len(expected) == 26

    # the cut in the words of the parameters: the two lumens, and the two distances
    for keep_um, keep_radii, kept_rows in (
        ((15.0, 23.5), (0.8, 1.2), 14),
        ((30.0, 30.0), (0.8, 1.2), 2),
        ((0.0, 0.0), (0.8, 1.2), 26),
        ((15.0, 23.5), (0.0, 0.4), 2 + 2 * 2),
        ((15.0, 23.5), (2.25, 2.25), 2 + 2 * 10),
        ((20.0, 20.0), (0.8, 1.2), 2 + 2 * 4),
    ):
        changed = wiring.drawn_table(
            nodes, layers, {"keep_um": keep_um, "keep_radii": keep_radii}
        )
        assert changed.attrs["drawn"]["rows_kept"] == kept_rows, (keep_um, keep_radii)
    # with nothing below the cut, the drawn table is the node table
    whole = wiring.drawn_table(nodes, layers, {"keep_um": (0.0, 0.0)})
    every = wiring.every_row(nodes, layers, {})
    pd.testing.assert_frame_equal(whole, every, check_exact=True)
    assert whole.attrs["drawn"] == dict(every.attrs["drawn"], rule="stems")


#######################################################
# On grown eyes: the rule, stated a second time       #
#######################################################

# Other values for the six parameters of the rule, with which it gives another table.
OTHER_RULES = {
    "keep_um": (12.0, 20.0),
    "keep_radii": (0.6, 1.5),
    "stem_give": 2.0,
    "stem_tip_share": 0.3,
    "stem_piece": 0.04,
    "stem_least": 0.02,
}


def by_the_text(
    nodes: pd.DataFrame, capillary_um: float, p: dict[str, Any]
) -> dict[str, np.ndarray]:
    """The drawn table of a node table by the rule as its text has it, step by step,
    one row and one stem at a time: the columns of the table, as arrays.

    ``capillary_um`` is the capillary lumen of the eye and ``p`` holds the six
    parameters of the rule.
    """
    x, y, parent, radius = columns(nodes, "x", "y", "parent", "radius")
    vtype, flow, site = columns(nodes, "vtype", "flow", "site")
    eye = nodes.attrs["anat"]["eye"]
    factor = {ARTERY: eye["caliber"], VEIN: eye["caliber"] * eye["vein_to_artery"]}
    count = len(nodes)
    children: list[list[int]] = [[] for _ in range(count)]
    roots = []
    for row in range(count):
        if parent[row] >= 0:
            children[parent[row]].append(row)
        else:
            roots.append(row)

    # 1: the average lumen of a row, and 2: the cut at its place
    average = [2000.0 * radius[row] / factor[vtype[row]] for row in range(count)]
    (inner, outer), (near, far) = p["keep_um"], p["keep_radii"]

    def cut(row: int) -> float:
        beyond = (math.hypot(x[row], y[row]) - near) / (far - near)
        return inner + (outer - inner) * min(1.0, max(0.0, beyond))

    # 3: a root is kept, and a row whose parent is kept and that passes its cut
    kept = [False] * count
    reached = list(roots)
    for root in roots:
        kept[root] = True
    while reached:
        row = reached.pop()
        for child in children[row]:
            kept[child] = kept[row] and average[child] >= cut(child)
            reached.append(child)

    # 4: the law of lumen against flow of each vessel type
    table: dict[int, tuple[list[float], list[float]]] = {}
    for vessel in (ARTERY, VEIN):
        widest: dict[float, float] = {}
        for row in range(count):
            if parent[row] >= 0 and vtype[row] == vessel:
                widest[flow[row]] = max(widest.get(flow[row], 0.0), average[row])
        flows = sorted(widest)
        lumens: list[float] = []
        for value in flows:
            lumens.append(max(widest[value], lumens[-1] if lumens else 0.0))
        table[vessel] = (flows, lumens)

    def law(vessel: int, blood: float) -> float:
        flows, lumens = table[vessel]
        least = capillary_um / factor[vessel]
        if blood < flows[0]:
            return max(lumens[0] * (blood / flows[0]) ** (1.0 / 3.0), least)
        at = int(np.searchsorted(flows, blood, side="right")) - 1
        if at == len(flows) - 1:
            return max(lumens[at], least)
        share = (blood - flows[at]) / (flows[at + 1] - flows[at])
        return max(lumens[at] + share * (lumens[at + 1] - lumens[at]), least)

    # 6: the kept rows in the order of the node table ...
    kept_rows = [row for row in range(count) if kept[row]]
    number = {row: at for at, row in enumerate(kept_rows)}
    made: dict[str, list[Any]] = {
        "x": [x[row] for row in kept_rows],
        "y": [y[row] for row in kept_rows],
        "parent": [number.get(parent[row], -1) for row in kept_rows],
        "radius": [radius[row] for row in kept_rows],
        "vtype": [vtype[row] for row in kept_rows],
        "site": [site[row] for row in kept_rows],
        "node": list(kept_rows),
        "segment": list(kept_rows),
        "role": [KEPT] * len(kept_rows),
        "along": [0.0] * len(kept_rows),
        "flow": [flow[row] for row in kept_rows],
    }
    give, tip_share = p["stem_give"], p["stem_tip_share"]
    longest, least_drawn = p["stem_piece"], p["stem_least"]

    # 5: ... then the stems, each walked with the first child of a row first
    def walk(row: int, up: int, carried: float, last: float, run: float) -> None:
        carried = min(carried, flow[row])
        above = parent[row]
        length = float(np.hypot(x[row] - x[above], y[row] - y[above]))
        if carried <= last or length == 0.0:
            return
        share = min(1.0, (carried - last) / (give * length))
        if share < 1.0 and share * length < least_drawn:
            return
        pieces = max(1, math.ceil(share * length / longest))
        for piece in range(1, pieces + 1):
            t = share * piece / pieces
            left = carried - give * length * t
            lumen = 0.0005 * law(vtype[row], left) * factor[vtype[row]]
            if made["parent"][up] >= 0:
                lumen = min(lumen, made["radius"][up])
            whole = share == 1.0 and piece == pieces
            made["x"].append(x[above] + t * (x[row] - x[above]))
            made["y"].append(y[above] + t * (y[row] - y[above]))
            made["parent"].append(up)
            made["radius"].append(lumen)
            made["vtype"].append(vtype[row])
            made["site"].append(site[row] if whole else -1)
            made["node"].append(row if whole else -1)
            made["segment"].append(row)
            made["role"].append(STEM)
            made["along"].append(run + t * length)
            made["flow"].append(left)
            up = len(made["x"]) - 1
        if share < 1.0:
            return
        left = carried - give * length
        of_children = float(sum(flow[child] for child in children[row]))
        if not children[row] or of_children <= 0.0:
            return
        for child in children[row]:
            part = flow[child] / of_children
            walk(child, up, left * part, last * part, run + length)

    stems = 0
    for row in range(count):
        if parent[row] >= 0 and kept[parent[row]] and not kept[row]:
            stems += 1
            walk(row, number[parent[row]], flow[row], tip_share * flow[row], 0.0)
    stated = {name: np.array(values) for name, values in made.items()}
    stated["stems"] = np.array(stems)
    return stated


def assert_as_stated(drawn: pd.DataFrame, stated: dict[str, np.ndarray]) -> None:
    """Hold a drawn table to the rule as it is stated a second time: the same rows in
    the same order, whole numbers equal and the others to what the last digits of
    another order of the same arithmetic can differ."""
    assert len(drawn) == len(stated["x"])
    for name in WHOLE_COLUMNS:
        assert np.array_equal(drawn[name], stated[name]), name
    for name in ("x", "y", "along"):
        np.testing.assert_allclose(drawn[name], stated[name], rtol=0, atol=1e-12)
    for name in ("radius", "flow"):
        np.testing.assert_allclose(drawn[name], stated[name], rtol=1e-12, atol=0)
    assert drawn.attrs["drawn"]["stems"] == stated["stems"]
    assert drawn.attrs["drawn"]["rows_kept"] == (stated["role"] == KEPT).sum()
    assert drawn.attrs["drawn"]["rows_of_stems"] == (stated["role"] == STEM).sum()


@pytest.fixture(scope="module")
def grown_eyes(capillary_eye: Eye, grown_default_eye: Eye) -> list[Eye]:
    """Two eyes of the default plexus: the eye of the fields of the capillary beds and
    the eye of the default model, each with its growth state and its node table."""
    return [capillary_eye, grown_default_eye]


@pytest.fixture(scope="module")
def drawn_tables(grown_eyes: list[Eye]) -> list[tuple[pd.DataFrame, pd.DataFrame, Layers]]:
    """For each of the two grown eyes its node table, the drawn table that the rule
    makes of it with the defaults, and its layer model."""
    made = []
    for state, nodes in grown_eyes:
        of_eye = Layers.of_state(state)
        made.append((nodes, wiring.drawn_table(nodes, of_eye, {}), of_eye))
    return made


def test_the_rule_reads_its_parameters_where_the_text_names_them(
    drawn_tables: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """On two grown eyes the drawn table is the table of the rule as its text states
    it, one stem at a time: with the defaults, and with another value for each of its
    six parameters. The defaults are those that the rule was taken with."""
    assert {name: bed_params.PARAMS[name] for name in RULES} == RULES
    for nodes, drawn, of_eye in drawn_tables:
        capillary_um = of_eye.traits["lumen"]
        assert_as_stated(drawn, by_the_text(nodes, capillary_um, RULES))
        assert drawn.attrs["drawn"]["stems"] > 3000
        assert 10_000 < drawn.attrs["drawn"]["rows_of_stems"] < 20_000
    nodes, drawn, of_eye = drawn_tables[0]
    other = wiring.drawn_table(nodes, of_eye, OTHER_RULES)
    assert_as_stated(other, by_the_text(nodes, of_eye.traits["lumen"], OTHER_RULES))
    assert len(other) != len(drawn)


def another(name: str, value: Any) -> Any:
    """Another value of the kind of a parameter of the beds."""
    if isinstance(value, tuple):
        return tuple(another(name, one) for one in value)
    if name in ("dive", "stems"):
        return 1 - value
    return value + 1 if isinstance(value, int) else 1.25 * value + 0.01


def test_every_parameter_of_the_rule_moves_the_table_and_no_other_does(
    drawn_tables: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """Each of the six parameters of the rule changes the drawn table of a grown eye by
    itself; the other 158 parameters of the beds, all changed together, change nothing,
    the switch ``stems`` among them, which says whether a plan takes this rule and is
    not read by it."""
    nodes, drawn, of_eye = drawn_tables[0]
    for name in RULES:
        changed = wiring.drawn_table(nodes, of_eye, {name: OTHER_RULES[name]})
        same = len(changed) == len(drawn) and all(
            np.array_equal(changed[column], drawn[column]) for column in DRAWN_COLUMNS
        )
        assert not same, name
    others = {
        name: another(name, value)
        for name, value in bed_params.PARAMS.items()
        if name not in RULES
    }
    assert len(others) == 158 and "stems" in others
    unmoved = wiring.drawn_table(nodes, of_eye, others)
    pd.testing.assert_frame_equal(unmoved, drawn, check_exact=True)
    assert unmoved.attrs == drawn.attrs


def test_what_a_drawn_table_of_the_rule_keeps(
    drawn_tables: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """What holds of the drawn table of any grown eye, asked of it directly.

    The kept rows are rows of the node table, in its order and to the last bit: every
    row of 23.5 um and more in an eye of average calibre, no row under 15 um, and a row
    between the two only within 1.2 mm of the fovea and only where every row above it
    is kept. A row of a stem lies on the segment of the node table that it names; it
    carries no more than the row above it, less by ``stem_give`` for every mm between
    the two, and no more than the node table does there; it has under 23.5 um of
    average lumen and at least the lumen of a capillary of the eye, is not wider than
    the row on which it hangs and, to the last digits, not wider than the row of the
    node table on whose segment it lies. The row with which a stem reaches the node of
    a segment stands there, and no other row of a stem does. A stem begins with every
    row that is not kept and whose parent is."""
    for nodes, drawn, of_eye in drawn_tables:
        x, y, parent, radius, vtype, flow = columns(
            nodes, "x", "y", "parent", "radius", "vtype", "flow"
        )
        eye = nodes.attrs["anat"]["eye"]
        factor_of = np.where(
            vtype == VEIN, eye["caliber"] * eye["vein_to_artery"], eye["caliber"]
        )
        average = 2000.0 * radius / factor_of
        role, node, segment, up = columns(drawn, "role", "node", "segment", "parent")
        at_x, at_y, lumen, blood, along = columns(drawn, "x", "y", "radius", "flow", "along")

        # the kept rows
        kept = np.flatnonzero(role == KEPT)
        rows = node[kept]
        assert np.array_equal(kept, np.arange(len(kept))) and (np.diff(rows) > 0).all()
        assert np.array_equal(segment[kept], rows) and (along[kept] == 0.0).all()
        for name in ("x", "y", "radius", "vtype", "site", "flow"):
            held = nodes[name].to_numpy()[rows]
            assert drawn[name].to_numpy()[kept].tobytes() == held.tobytes(), name
        is_kept = np.zeros(len(nodes), dtype=bool)
        is_kept[rows] = True
        number = np.full(len(nodes), -1)
        number[rows] = kept
        assert np.array_equal(up[kept], np.where(parent[rows] >= 0, number[parent[rows]], -1))
        has_parent = parent >= 0
        from_fovea = np.hypot(x, y)
        assert is_kept[~has_parent].all() and is_kept[has_parent & (average >= 23.5)].all()
        assert not is_kept[has_parent & (average < 15.0)].any()
        between = is_kept & has_parent & (average < 23.5)
        assert 100 < between.sum() < 2000 and from_fovea[between].max() < 1.2
        # a row that passes the cut of its place and is not kept hangs on a row that
        # is not: a vessel that thins below the cut on its way in stays a stem
        (inner, outer), (near, far) = RULES["keep_um"], RULES["keep_radii"]
        cut = inner + (outer - inner) * np.clip((from_fovea - near) / (far - near), 0, 1)
        passes = has_parent & (average >= cut)
        assert not (is_kept & has_parent & ~passes).any()
        assert not is_kept[parent[passes & ~is_kept]].any()
        assert 0.35 < is_kept.mean() < 0.5

        # the stems
        stems = np.flatnonzero(role == STEM)
        assert np.array_equal(stems, np.arange(len(kept), len(drawn)))
        on, above = segment[stems], up[stems]
        assert not is_kept[on].any() and (above >= 0).all() and (above < stems).all()
        assert np.array_equal(drawn["vtype"].to_numpy()[stems], vtype[on])
        from_x, from_y = x[parent[on]], y[parent[on]]
        way_x, way_y = x[on] - from_x, y[on] - from_y
        long = np.hypot(way_x, way_y)
        share = ((at_x[stems] - from_x) * way_x + (at_y[stems] - from_y) * way_y) / long**2
        assert share.min() > 0.0 and share.max() <= 1.0 + 1e-12
        off = np.hypot(
            at_x[stems] - (from_x + share * way_x), at_y[stems] - (from_y + share * way_y)
        )
        assert off.max() <= 1e-12
        at_node = node[stems] >= 0
        assert np.array_equal(node[stems][at_node], on[at_node])
        to_node = np.hypot(at_x[stems] - x[on], at_y[stems] - y[on])
        assert to_node[at_node].max() <= 1e-12 and to_node[~at_node].min() > 1e-9
        assert np.array_equal(
            drawn["site"].to_numpy()[stems],
            np.where(at_node, nodes["site"].to_numpy()[on], -1),
        )
        # a row hangs on the kept row at the upper end of its segment, on the row of a
        # stem that stands there, or on the row before it inside the segment
        first = (role[above] == KEPT) | (segment[above] != on)
        assert np.array_equal(node[above][first], parent[on][first])
        assert (role[above][role[above] == KEPT] == KEPT).all()
        # a stem begins with every row that is not kept and whose parent is; of a few
        # of them nothing is drawn, because too little of their first segment would be
        begins = role[above] == KEPT
        begun = has_parent & ~is_kept & is_kept[np.maximum(parent, 0)]
        assert drawn.attrs["drawn"]["stems"] == begun.sum() > 3000
        assert begun[on[begins]].all() and len(np.unique(on[begins])) == begins.sum()
        assert 0.99 * begun.sum() < begins.sum() <= begun.sum()

        # blood: never more than above or than the node table has, and less by what
        # the stem hands over on its way
        step = np.hypot(at_x[stems] - at_x[above], at_y[stems] - at_y[above])
        assert (blood[stems] <= blood[above] * (1 + 1e-9)).all()
        assert (blood[stems] <= flow[on] * (1 + 1e-9)).all()
        within = ~first
        handed = blood[above][within] - blood[stems][within]
        np.testing.assert_allclose(handed, 1.2 * step[within], rtol=1e-9, atol=1e-13)
        assert step.max() <= 0.025 + 1e-12 and step.min() > 0.0
        assert np.allclose(along[stems][within] - along[above][within], step[within])
        assert 0.0 < along[stems].max() < 0.3

        # lumens
        factor = factor_of[on]
        assert (2000.0 * lumen[stems] / factor).max() < 23.5
        assert (2000.0 * lumen[stems]).min() >= of_eye.traits["lumen"] * (1 - 1e-12)
        hangs_on_a_segment = up[above] >= 0
        assert (lumen[stems] <= lumen[above])[hangs_on_a_segment].all()
        assert (lumen[stems] <= radius[on] * (1 + 1e-12)).all()
        record = drawn.attrs["drawn"]
        assert record == {
            "rule": "stems",
            "rows_of_the_node_table": len(nodes),
            "rows_kept": len(kept),
            "stems": record["stems"],
            "rows_of_stems": len(stems),
        }


def test_the_rule_is_a_function_of_the_node_table_and_draws_from_no_generator(
    grown_eyes: list[Eye],
    drawn_tables: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """The drawn table of an eye is the same table, to the last bit, when it is made a
    second time, while numpy raises on every floating-point event as a simulation has
    it, and while numpy's generator and Python's are set to other numbers; the node
    table, its landmarks and both generators are afterwards what they were."""
    nodes, drawn, of_eye = drawn_tables[0]
    before = nodes.copy(deep=True)
    anatomy = repr(nodes.attrs["anat"])
    numpy_before, python_before = np.random.get_state(), random.getstate()
    try:
        np.random.seed(20261204)
        random.seed(4242)
        seeded = np.random.get_state()[1].tobytes(), random.getstate()
        with np.errstate(all="raise"):
            again = wiring.drawn_table(nodes, of_eye, {})
        assert (np.random.get_state()[1].tobytes(), random.getstate()) == seeded
    finally:
        np.random.set_state(numpy_before)
        random.setstate(python_before)
    pd.testing.assert_frame_equal(again, drawn, check_exact=True)
    for name in DRAWN_COLUMNS:
        assert again[name].to_numpy().tobytes() == drawn[name].to_numpy().tobytes(), name
    assert again.attrs == drawn.attrs
    pd.testing.assert_frame_equal(nodes, before, check_exact=True)
    assert repr(nodes.attrs["anat"]) == anatomy
    # the layer model of a subclass is read like any other, and of it the lumen alone
    state, _ = grown_eyes[0]

    class Thick(Layers):
        """The layer model of the eye, with other lengths asked of its beds."""

        def bed_length(self, bed: int, x: Any, y: Any) -> np.ndarray:
            return 2.0 * super().bed_length(bed, x, y)

    of_subclass = wiring.drawn_table(nodes, Thick.of_state(state), {})
    pd.testing.assert_frame_equal(of_subclass, drawn, check_exact=True)


# A node table of two rows, as columns, for what the rule refuses.
TWO_ROWS = {
    "x": [3.0, 3.1],
    "y": [0.0, 0.0],
    "parent": [-1, 0],
    "radius": [0.02, 0.008],
    "vtype": [ARTERY, ARTERY],
    "flow": [1.0, 1.0],
    "site": [0, 1],
}
TRAITS = {"anat": {"eye": {"caliber": 1.0, "vein_to_artery": 1.0}}}
NO_NODE_TABLES: dict[str, tuple[dict[str, Any], dict[str, Any], str]] = {
    "no column of flows": (
        {name: TWO_ROWS[name] for name in TWO_ROWS if name != "flow"},
        TRAITS,
        "lacks the columns",
    ),
    "no landmarks": (TWO_ROWS, {}, r"attrs\['anat'\]\['eye'\]"),
    "no traits": (TWO_ROWS, {"anat": {"disc": [4.0, 0.0]}}, "'caliber' and 'vein_to_artery'"),
    "one trait": (TWO_ROWS, {"anat": {"eye": {"caliber": 1.0}}}, "two numbers above 0"),
    "a calibre of nothing": (
        TWO_ROWS,
        {"anat": {"eye": {"caliber": 0.0, "vein_to_artery": 1.0}}},
        "two numbers above 0",
    ),
    "a trait that is a word": (
        TWO_ROWS,
        {"anat": {"eye": {"caliber": 1.0, "vein_to_artery": "equal"}}},
        "two numbers above 0",
    ),
    "a vessel without a lumen": (
        dict(TWO_ROWS, radius=[0.02, float("nan")]),
        TRAITS,
        "radius of a row that has a parent is a length above 0 mm. Row 1 is the first of 1",
    ),
    "a lumen of nothing": (
        dict(TWO_ROWS, radius=[0.02, 0.0]),
        TRAITS,
        "radius of a row that has a parent",
    ),
    "a flow below nothing": (
        dict(TWO_ROWS, flow=[1.0, -0.5]),
        TRAITS,
        "the flow of a row is a number from 0 up",
    ),
    "a flow that is no number": (
        dict(TWO_ROWS, flow=[float("inf"), 1.0]),
        TRAITS,
        "the flow of a row is a number from 0 up, in mm.2 of tissue supplied. Row 0 is the first",
    ),
    "a vessel of no type": (
        dict(TWO_ROWS, vtype=[ARTERY, 3]),
        TRAITS,
        "a vessel is an artery",
    ),
    "a row that is its own parent": (
        dict(TWO_ROWS, parent=[-1, 1]),
        TRAITS,
        "parents that are not among its rows",
    ),
    "two rows above each other": (
        dict(TWO_ROWS, parent=[1, 0]),
        TRAITS,
        "every row hangs on a root, and none on itself. Row 0 is the first of 2",
    ),
}
NO_RULES: dict[str, tuple[Any, str]] = {
    "an unknown name": ({"stem_gives": 1.2}, "Unknown parameters"),
    "no dictionary": ("stems", "given as a dictionary of overrides .* got str"),
    "a lumen below nothing": ({"keep_um": (-1.0, 23.5)}, "'keep_um'"),
    "one lumen": ({"keep_um": 23.5}, "'keep_um' of the capillary beds takes 2 values"),
    "distances that are turned": ({"keep_radii": (1.2, 0.8)}, "'keep_radii'"),
    "a distance below nothing": ({"keep_radii": (-0.1, 0.8)}, "'keep_radii'"),
    "blood that is taken": ({"stem_give": -1.2}, "'stem_give'"),
    "more than a whole share": ({"stem_tip_share": 1.5}, "'stem_tip_share'"),
    "a share below nothing": ({"stem_tip_share": -0.5}, "'stem_tip_share'"),
    "a piece of no length": ({"stem_piece": 0.0}, "'stem_piece'"),
    "a least length below nothing": ({"stem_least": -0.008}, "'stem_least'"),
    "a word for a number": ({"stem_give": "much"}, "'stem_give'"),
}


@pytest.mark.parametrize("fault", list(NO_NODE_TABLES))
def test_a_node_table_of_which_no_stems_can_be_made_is_refused(
    fault: str, layers: Layers
) -> None:
    """What is no node table, a node table that does not carry the calibre traits of
    its eye, and one in which a vessel has no lumen, no flow, no type or no root is
    refused with ``ValueError``, in a sentence that names what is wrong and, of rows,
    the first of them."""
    given, attrs, words = NO_NODE_TABLES[fault]
    nodes = pd.DataFrame(given)
    nodes.attrs.update(attrs)
    with pytest.raises(ValueError, match=words):
        wiring.drawn_table(nodes, layers, {})


@pytest.mark.parametrize("fault", list(NO_RULES))
def test_parameters_with_which_the_rule_says_nothing_are_refused(
    fault: str, layers: Layers
) -> None:
    """Parameters that the beds do not have, and values of the six parameters of the
    rule that mean nothing, are refused with ``ValueError``, each by its name."""
    params, words = NO_RULES[fault]
    nodes, _ = by_hand(TREE)
    with pytest.raises(ValueError, match=words):
        wiring.drawn_table(nodes, layers, params)


def test_what_is_no_node_table_and_what_is_no_layer_model_is_refused(layers: Layers) -> None:
    """The rule is given a node table and the layer model of its eye; anything else is
    refused in words. The ends of what a parameter may be are taken: nothing handed
    over, nothing of the blood left at the tip, and all of it."""
    nodes, _ = by_hand(TREE)
    no_table: Any = "the nodes"
    with pytest.raises(ValueError, match="A node table is the table of the vessel nodes"):
        wiring.drawn_table(no_table, layers, {})
    with pytest.raises(ValueError, match="rows of a node table are numbered from 0"):
        wiring.drawn_table(nodes.iloc[::-1], layers, {})
    no_layers: Any = {"lumen": 6.5}
    with pytest.raises(ValueError, match="from its layer model, a layers.Layers; got dict"):
        wiring.drawn_table(nodes, no_layers, {})

    # a stem that hands nothing over runs to the last row of the node table
    whole = wiring.drawn_table(nodes, layers, dict(BY_HAND, stem_give=0.0))
    assert set(whole["segment"]) == set(range(len(nodes)))
    assert (whole["flow"] <= nodes["flow"].to_numpy()[whole["segment"]]).all()
    # a stem that ends with all of its blood draws nothing, and one that ends with
    # none runs until its blood is gone
    none = wiring.drawn_table(nodes, layers, dict(BY_HAND, stem_tip_share=1.0))
    assert none.attrs["drawn"]["rows_of_stems"] == 0 and none.attrs["drawn"]["stems"] == 5
    spent = wiring.drawn_table(nodes, layers, dict(BY_HAND, stem_tip_share=0.0))
    assert spent.attrs["drawn"]["rows_of_stems"] > 13
    assert spent["flow"][spent["role"] == STEM].min() == 0.0
    # and an empty node table has an empty drawn table
    empty = wiring.drawn_table(nodes.iloc[:0], layers, {})
    assert len(empty) == 0 and list(empty.columns) == DRAWN_COLUMNS
    assert empty.attrs["drawn"]["rows_of_the_node_table"] == 0


#######################################
# The plan of an eye with stems       #
#######################################


def test_a_plan_takes_the_rule_that_the_parameter_stems_names(
    capillary_eye: Eye, capillary_fields: FieldsOfAnEye
) -> None:
    """The plan of an eye makes its drawn table by ``every_row`` where the parameter
    ``stems`` is 0 and by ``drawn_table`` where it is 1, with the layers and the
    parameters of the plan; a rule that is given is taken whatever the parameter says.
    With ``stems`` 0 the drawn table is the node table, column for column and bit for
    bit."""
    state, nodes = capillary_eye
    with_stems, of_every_row = capillary_fields.plan(STEMS), capillary_fields.plan(EVERY_ROW)
    for plan, rule, name in (
        (with_stems, wiring.drawn_table, "stems"),
        (of_every_row, wiring.every_row, "every row"),
    ):
        drawn = rule(nodes, plan.layers, plan.params)
        assert plan.drawn_record == drawn.attrs["drawn"] and plan.drawn_record["rule"] == name
        for column in DRAWN_COLUMNS[:-1]:
            held = plan.table[column].to_numpy()
            assert held.tobytes() == drawn[column].to_numpy().tobytes(), column
    assert with_stems.params["stems"] == 1 and of_every_row.params["stems"] == 0

    table = of_every_row.table
    for column in ("x", "y", "parent", "radius", "vtype", "site"):
        assert table[column].to_numpy().tobytes() == nodes[column].to_numpy().tobytes()
    assert table["node"].tolist() == table["segment"].tolist() == list(range(len(nodes)))
    assert (table["role"] == KEPT).all() and (table["along"] == 0.0).all()
    assert of_every_row.drawn_record == {
        "rule": "every row",
        "rows_of_the_node_table": len(nodes),
        "rows_kept": len(nodes),
        "stems": 0,
        "rows_of_stems": 0,
    }

    # the six parameters of the rule reach it through the plan
    other = wiring.eye_plan(state, nodes, {"stems": 1, **OTHER_RULES})
    drawn = wiring.drawn_table(nodes, other.layers, OTHER_RULES)
    assert other.drawn_record == drawn.attrs["drawn"] != with_stems.drawn_record
    assert np.array_equal(other.table["radius"], drawn["radius"])

    given = wiring.eye_plan(state, nodes, {"stems": 0}, drawn_rule=wiring.drawn_table)
    assert given.params["stems"] == 0 and given.drawn_record == with_stems.drawn_record
    pd.testing.assert_frame_equal(given.table, with_stems.table, check_exact=True)
    pd.testing.assert_frame_equal(given.pathways, with_stems.pathways, check_exact=True)


def test_the_tip_of_a_stem_is_a_terminal_named_by_the_node_of_its_segment(
    grown_eyes: list[Eye], capillary_fields: FieldsOfAnEye
) -> None:
    """With stems the pathways of an eye begin and end at the tips of its stems: one
    tip on a segment of the node table at most. A tip that stands at a row of the node
    table which has a tissue site is named as that row is with every row drawn, by
    vessel type and site; every other tip by its vessel type and the 1 um cell of the
    node of the segment on which it lies. The blood of the eye is shared among the
    tips of the arteries, and the venous tips collect as much."""
    named_alike = 0
    for number, (state, nodes) in enumerate(grown_eyes):
        plan = (
            capillary_fields.plan(STEMS)
            if number == 0
            else wiring.eye_plan(state, nodes, {"stems": 1})
        )
        table, ends = plan.table, plan.pathways
        role, site, segment, node, children = columns(
            table, "role", "site", "segment", "node", "children"
        )
        rows, vessel = columns(ends, "terminal", "vessel")
        assert np.array_equal(rows, np.flatnonzero((role == STEM) & (children == 0)))
        assert 3000 < len(rows) == len(np.unique(segment[rows]))
        assert np.array_equal(vessel, nodes["vtype"].to_numpy()[segment[rows]])

        at_a_site = site[rows] >= 0
        of_node_table = nodes["site"].to_numpy()[segment[rows]]
        assert np.array_equal(at_a_site, (node[rows] >= 0) & (of_node_table >= 0))
        assert 20 < at_a_site.sum() < 0.05 * len(rows)

        key, stream = tissue.seed_key(state["seed"]), tissue.STREAMS["pathway"]
        cell_i, cell_j = tissue.cell_names(
            nodes["x"].to_numpy()[segment[rows]], nodes["y"].to_numpy()[segment[rows]]
        )
        by_cell = tissue.hash_u64(key, stream, vessel, cell_i, cell_j)
        by_site = tissue.hash_u64(key, stream, vessel, np.maximum(site[rows], 0))
        named = np.where(at_a_site, by_site, by_cell) >> np.uint64(1)
        assert np.array_equal(ends["name"], named.astype(np.int64))
        assert len(np.unique(ends["name"])) == len(ends)

        every = (
            capillary_fields.plan(EVERY_ROW)
            if number == 0
            else wiring.eye_plan(state, nodes, {"stems": 0})
        )
        name_of_row = dict(zip(every.pathways["terminal"], every.pathways["name"]))
        ends_there = [int(row) for row in node[rows][at_a_site] if int(row) in name_of_row]
        name_of_tip = dict(zip(node[rows].tolist(), ends["name"].tolist()))
        assert all(name_of_tip[row] == name_of_row[row] for row in ends_there)
        named_alike += len(ends_there)

        blood = plan.layers.traits["blood_flow"] / 60.0
        for of_plan in (plan, every):
            flow, of_vessel = columns(of_plan.pathways, "flow", "vessel")
            assert (flow >= 0.0).all()
            assert flow[of_vessel == ARTERY].sum() == pytest.approx(blood, rel=1e-9)
        venous = ends["flow"][vessel == VEIN].sum()
        assert 0.5 * blood < venous < 2.0 * blood
    # few stems end at a row of the node table that has a site and no child
    assert named_alike >= 1


def test_an_eye_on_its_way_has_stems_and_develops_as_one_left_alone() -> None:
    """The node table of an eye that is still developing has a drawn table as that of
    a finished eye has, from the first step on, when its vessels are those of the nerve
    head alone: kept segments and stems that a plan takes. Making it draws nothing from
    the generator of the engine, and the eye goes on as it would have."""
    coarse_plexus = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
    records = []

    def as_grown(steps: int, asked: bool) -> dict[str, Any]:
        state = plexus.init_state(SEED, coarse_plexus)
        for _ in range(steps):
            if asked:
                nodes = geometry.vessel_nodes(state)
                plan = wiring.eye_plan(state, nodes, {"stems": 1})
                record = plan.drawn_record
                assert record["rule"] == "stems" and len(plan.pathways) > 10
                assert record["rows_of_the_node_table"] == len(nodes)
                assert record["rows_kept"] + record["rows_of_stems"] == len(plan.table)
                records.append(record)
            plexus.step(state)
        return state

    alone, asked = as_grown(12, asked=False), as_grown(12, asked=True)
    assert len(records) == 12 and records[-1]["stems"] > records[0]["stems"] > 0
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


#############################################
# The order of the rows names nothing       #
#############################################


def in_the_order(order_of: Callable[[pd.DataFrame], np.ndarray]) -> wiring.DrawnRule:
    """The rule of kept segments and stems with the rows of its table in another order:
    ``order_of`` gives, for a drawn table, its rows in the order in which they are to
    stand."""

    def rule(nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
        drawn = wiring.drawn_table(nodes, layers, params)
        order = order_of(drawn)
        assert np.array_equal(np.sort(order), np.arange(len(drawn)))
        moved_to = np.empty(len(drawn), dtype=np.int64)
        moved_to[order] = np.arange(len(drawn))
        moved = drawn.iloc[order].reset_index(drop=True)
        above = moved["parent"].to_numpy()
        moved["parent"] = np.where(above >= 0, moved_to[np.maximum(above, 0)], -1)
        moved.attrs = dict(drawn.attrs)
        return moved

    return rule


def stems_last_first(drawn: pd.DataFrame) -> np.ndarray:
    """The kept rows, then the stems from the last to the first, the rows of each as
    they were walked: every row still stands after its parent."""
    role, parent = columns(drawn, "role", "parent")
    kept, of_stems = np.flatnonzero(role == KEPT), np.flatnonzero(role == STEM)
    begins = role[parent[of_stems]] == KEPT
    stem = np.cumsum(begins) - 1
    return np.r_[kept, of_stems[np.lexsort((of_stems, -stem))]]


def rows_of_stems_first(drawn: pd.DataFrame) -> np.ndarray:
    """The rows of the stems from the last to the first, then the kept rows: nearly
    every row stands before its parent."""
    role = drawn["role"].to_numpy()
    return np.r_[np.flatnonzero(role == STEM)[::-1], np.flatnonzero(role == KEPT)]


def terminals_as_they_were(drawn: pd.DataFrame) -> np.ndarray:
    """Every row that is no terminal from the last to the first, then the terminals in
    the order that they had."""
    parent = drawn["parent"].to_numpy()
    children = np.bincount(parent[parent >= 0], minlength=len(parent))
    terminal = (parent >= 0) & (children == 0)
    return np.r_[np.flatnonzero(~terminal)[::-1], np.flatnonzero(terminal)]


def by_their_places(plan: wiring.EyePlan) -> pd.DataFrame:
    """The pathways of a plan in the order of the places of their terminals, with what
    was drawn for each before the pathways were held against one another: the number
    of its kind, the kind as that number gives it, and the share and the direction of
    the beginning of its collecting venule."""
    ends = plan.pathways
    rows, vessel = columns(ends, "terminal", "vessel")
    site = plan.table["site"].to_numpy()[rows]
    share, direction = plan._begin_draws(vessel, site, rows)
    told = ends.assign(
        kind_draw=plan._kind_draw(vessel, site, rows),
        kind_drawn=[
            kind[:-1] if widened else kind
            for kind, widened in zip(ends["kind"], ends["widened"])
        ],
        begin_share=share,
        begin_direction=direction,
    )
    order = np.lexsort((told["vessel"], told["y"], told["x"]))
    told = told.iloc[order].reset_index(drop=True)
    place = told[["x", "y", "vessel"]].to_numpy()
    assert len(np.unique(place, axis=0)) == len(told)
    return told


@pytest.mark.parametrize(
    "order_of", (stems_last_first, rows_of_stems_first, terminals_as_they_were)
)
def test_no_choice_at_the_tip_of_a_stem_hangs_on_the_number_of_its_row(
    order_of: Callable[[pd.DataFrame], np.ndarray],
    capillary_eye: Eye,
    capillary_fields: FieldsOfAnEye,
) -> None:
    """With the rows of the drawn table in another order the pathways, matched by the
    places of their terminals, have the names that they had, and what is drawn for
    each is what was drawn: the number of its kind, the kind that the number gives,
    and the share and the direction of the beginning of its collecting venule. A tip
    without a tissue site is named by the segment on which it lies and not by its row.

    Two things are decided among the pathways in the order of the rows of their
    terminals, and are the same where that order is: which venous pathways drain the
    deep bed besides those whose kind says so, because no other does near them, and
    with it the kinds and the beginnings as the plan holds them. With the stems written
    from the last to the first some 270 of 3,400 pathways are given the deep bed
    otherwise; with every row moved but the terminals, none is."""
    state, nodes = capillary_eye
    usual = by_their_places(capillary_fields.plan(STEMS))
    moved_plan = wiring.eye_plan(
        state, nodes, {"stems": 1}, drawn_rule=in_the_order(order_of)
    )
    moved = by_their_places(moved_plan)
    assert moved_plan.drawn_record == capillary_fields.plan(STEMS).drawn_record
    assert not np.array_equal(moved_plan.table["x"], capillary_fields.plan(STEMS).table["x"])
    assert len(moved) == len(usual) > 3000 and (usual["kind_draw"] < 1.0).all()
    without_a_site = moved_plan.table["site"].to_numpy()[moved["terminal"]] < 0
    assert without_a_site.mean() > 0.9
    for name in ("x", "y", "vessel", "name", "kind_draw", "begin_share", "begin_direction"):
        assert moved[name].to_numpy().tobytes() == usual[name].to_numpy().tobytes(), name
    assert moved["kind_drawn"].tolist() == usual["kind_drawn"].tolist()
    assert moved["flow"].sum() == pytest.approx(usual["flow"].sum(), rel=1e-9)

    same_order = np.array_equal(
        moved_plan.pathways["name"], capillary_fields.plan(STEMS).pathways["name"]
    )
    assert same_order == (order_of is terminals_as_they_were)
    other_cover = int((moved["widened"] != usual["widened"]).sum())
    if same_order:
        assert other_cover == 0 and moved["kind"].tolist() == usual["kind"].tolist()
        for name in ("begin_x", "begin_y"):
            assert moved[name].to_numpy().tobytes() == usual[name].to_numpy().tobytes()
    else:
        assert 0 < other_cover < 0.15 * len(usual)
        differs = (moved["kind"] != usual["kind"]).to_numpy()
        assert np.array_equal(differs, (moved["widened"] != usual["widened"]).to_numpy())


###########################################
# Fields that are built with stems        #
###########################################


@pytest.fixture(params=("fovea_field_with_stems", "small_field_with_stems"))
def field_with_stems(request: pytest.FixtureRequest) -> Any:
    """The field at the fovea and the small field beside it, each built with kept
    segments and stems whatever the default of the parameter ``stems`` is."""
    return request.getfixturevalue(request.param)


def average_lumen(table: pd.DataFrame) -> np.ndarray:
    """The lumen of every row of a node table in an eye of average calibre, um: twice
    its radius over the calibre factor of its vessel type."""
    eye = table.attrs["anat"]["eye"]
    veins = eye["caliber"] * eye["vein_to_artery"]
    factor = np.where(table["vtype"].to_numpy() == VEIN, veins, eye["caliber"])
    return 2000.0 * table["radius"].to_numpy() / factor


def on_their_segments(
    network: Network, table: pd.DataFrame, pieces: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """For pieces of a network that name a row of the node table (``tree_segment``):
    how far, at most, an end of each lies beside the segment of that row or beyond one
    of its two ends (mm), and the length of each piece in the plane (mm)."""
    nodes, segments = network[0], network[1]
    x, y, parent = columns(table, "x", "y", "parent")
    at_x, at_y = columns(nodes, "x", "y")
    a, b, on = (segments[name].to_numpy()[pieces] for name in ("a", "b", "tree_segment"))
    above = parent[on]
    way_x, way_y = x[on] - x[above], y[on] - y[above]
    length = np.hypot(way_x, way_y)
    off = np.zeros(len(on))
    for end in (a, b):
        from_x, from_y = at_x[end] - x[above], at_y[end] - y[above]
        along = (from_x * way_x + from_y * way_y) / length
        beside = np.abs(from_x * way_y - from_y * way_x) / length
        off = np.maximum(off, np.maximum(beside, np.maximum(-along, along - length)))
    return off, np.hypot(at_x[a] - at_x[b], at_y[a] - at_y[b])


def test_kept_segments_are_complete(field_with_stems: Any, capillary_eye: Eye) -> None:
    """Every row of the node table with 23.5 um of average lumen or more whose segment
    lies in field and margin is in the network over its whole length: the pieces that
    name it lie on its segment and add up to its length, both to 1e-9 mm, are pieces
    of a kept segment and have its radius and its type exactly. The measuring function
    that reads a network for it says the same."""
    build, table = field_with_stems, capillary_eye[1]
    network = build.result
    nodes, segments, meta, _ = network
    assert meta["drawn"]["rule"] == "stems" and build.params["stems"] == 1
    x, y, parent, radius, vtype = columns(table, "x", "y", "parent", "radius", "vtype")
    role, on, lumen, kind = columns(segments, "role", "tree_segment", "radius", "kind")

    inside = in_square(x, y, build.saved, inset=1e-6)
    wide = (parent >= 0) & (average_lumen(table) >= RULES["keep_um"][1])
    whole = np.flatnonzero(wide & inside & inside[np.maximum(parent, 0)])
    assert len(whole) > 150

    of_them = np.flatnonzero(np.isin(on, whole))
    row = on[of_them]
    assert (role[of_them] == KEPT).all()
    assert np.array_equal(lumen[of_them], radius[row])
    assert np.array_equal(kind[of_them], vtype[row])
    off, piece = on_their_segments(network, table, of_them)
    assert off.max() <= 1e-9
    covered = np.bincount(row, weights=piece, minlength=len(table))[whole]
    asked = np.hypot(x[whole] - x[parent[whole]], y[whole] - y[parent[whole]])
    assert np.abs(covered - asked).max() <= 1e-9

    found = capillary_anatomy.segments_kept(network_of(build), table)
    assert found["segments"] >= len(whole) and found["not_whole"] == 0
    assert found["wide_stem_pieces"] == 0


def test_no_piece_of_a_stem_is_as_wide_as_a_kept_vessel(
    field_with_stems: Any, capillary_eye: Eye
) -> None:
    """No piece of a stem has 23.5 um of average lumen or more, and none is thinner
    than a capillary of the eye. A piece is one of a stem exactly where the row of the
    node table on whose segment it lies is not kept; it lies on that segment, has its
    vessel type and lies in the superficial bed."""
    build, table = field_with_stems, capillary_eye[1]
    network = build.result
    segments = network[1]
    role, on, lumen, kind, bed = columns(
        segments, "role", "tree_segment", "radius", "kind", "bed"
    )
    stems = np.flatnonzero(role == STEM)
    assert len(stems) > 500
    eye = table.attrs["anat"]["eye"]
    of_veins = eye["caliber"] * eye["vein_to_artery"]
    average = 2000.0 * lumen[stems] / np.where(kind[stems] == VEIN, of_veins, eye["caliber"])
    assert average.max() < RULES["keep_um"][1]
    assert (2000.0 * lumen[stems]).min() >= build.layers.traits["lumen"] * (1 - 1e-12)

    plan = build.plan.table
    is_kept = np.zeros(len(table), dtype=bool)
    is_kept[plan["node"].to_numpy()[plan["role"].to_numpy() == KEPT]] = True
    drawn = np.flatnonzero(np.isin(role, (KEPT, STEM)))
    assert (on[drawn] >= 0).all() and (on[~np.isin(role, (KEPT, STEM))] == -1).all()
    assert np.array_equal(role[drawn] == STEM, ~is_kept[on[drawn]])
    assert np.array_equal(kind[drawn], table["vtype"].to_numpy()[on[drawn]])
    assert (bed[drawn] == SUPERFICIAL).all()
    off, piece = on_their_segments(network, table, drawn)
    assert off.max() <= 1e-9 and piece.max() <= build.params["tree_piece"] + 1e-12
    # the lumen of a piece of a stem is that of a row of the stem on its segment
    lumens_of_rows = set(zip(plan["segment"].tolist(), plan["radius"].tolist()))
    assert set(zip(on[stems].tolist(), lumen[stems].tolist())) <= lumens_of_rows


def test_no_piece_of_a_stem_is_wider_than_its_place_in_the_node_table(
    field_with_stems: Any, capillary_eye: Eye
) -> None:
    """No piece of a stem is wider than the row of the node table on whose segment it
    lies, but for the last digits of a lumen that is computed from the flow, nor than
    the drawn piece on which it hangs: a stem never widens on its way out."""
    build, table = field_with_stems, capillary_eye[1]
    nodes, segments = build.result[0], build.result[1]
    a, b, role, on, lumen = columns(segments, "a", "b", "role", "tree_segment", "radius")
    stems = np.flatnonzero(role == STEM)
    assert (lumen[stems] <= table["radius"].to_numpy()[on[stems]] * (1 + 1e-12)).all()

    # a drawn piece runs from the side of the parent: the one piece that ends where a
    # piece of a stem begins is the piece on which it hangs
    drawn = np.flatnonzero(np.isin(role, (KEPT, STEM)))
    arriving = np.full(len(nodes), -1)
    assert len(np.unique(b[drawn])) == len(drawn)
    arriving[b[drawn]] = drawn
    hangs_on = arriving[a[stems]]
    hung = hangs_on >= 0
    assert hung.mean() > 0.95
    assert (lumen[stems][hung] <= lumen[hangs_on[hung]]).all()
    on_kept = hung & (role[np.maximum(hangs_on, 0)] == KEPT)
    assert on_kept.sum() > 50 and (lumen[stems][on_kept] < lumen[hangs_on[on_kept]]).any()


def pieces_that_cross(nodes: pd.DataFrame, segments: pd.DataFrame, which: np.ndarray) -> int:
    """How many pairs of the pieces ``which`` of a network cross in the plane without
    a node in common: each with its two ends strictly on either side of the other."""
    x, y = columns(nodes, "x", "y")
    a, b = (segments[name].to_numpy()[which] for name in ("a", "b"))
    middle = np.column_stack([(x[a] + x[b]) / 2, (y[a] + y[b]) / 2])
    longest = float(np.hypot(x[a] - x[b], y[a] - y[b]).max())
    pairs = cKDTree(middle).query_pairs(longest * (1 + 1e-9), output_type="ndarray")
    one, other = pairs[:, 0], pairs[:, 1]
    apart = (a[one] != a[other]) & (a[one] != b[other])
    apart &= (b[one] != a[other]) & (b[one] != b[other])
    one, other = one[apart], other[apart]

    def side(piece: np.ndarray, end: np.ndarray) -> np.ndarray:
        """On which side of the line of a piece a node lies: a signed area."""
        way_x, way_y = x[b[piece]] - x[a[piece]], y[b[piece]] - y[a[piece]]
        return way_x * (y[end] - y[a[piece]]) - way_y * (x[end] - x[a[piece]])

    crosses = (side(one, a[other]) * side(one, b[other]) < 0.0) & (
        side(other, a[one]) * side(other, b[one]) < 0.0
    )
    return int(crosses.sum())


def test_no_drawn_vessel_crosses_another_of_its_kind(field_with_stems: Any) -> None:
    """No drawn piece crosses a drawn piece of its kind in the plane without a node,
    arteries among themselves and veins among themselves, in what is saved; an artery
    crosses a vein there. Counted here pair by pair, and by the measuring function
    that reads a network for it."""
    build = field_with_stems
    nodes, segments = build.result[0], build.result[1]
    role, kind = columns(segments, "role", "kind")
    drawn = np.isin(role, (KEPT, STEM))
    for vessel in (ARTERY, VEIN):
        of_kind = np.flatnonzero(drawn & (kind == vessel))
        assert len(of_kind) > 400
        assert pieces_that_cross(nodes, segments, of_kind) == 0
    assert pieces_that_cross(nodes, segments, np.flatnonzero(drawn)) > 0

    found = capillary_anatomy.crossings_without_a_junction(network_of(build), True)
    assert found.loc[("drawn artery", "drawn artery"), "crossings"] == 0
    assert found.loc[("drawn vein", "drawn vein"), "crossings"] == 0
    between = found.loc[("drawn artery", "drawn vein"), "crossings"]
    assert between == pieces_that_cross(nodes, segments, np.flatnonzero(drawn))


def test_a_stem_carries_the_pathway_of_its_twig_and_ends_at_a_terminal(
    field_with_stems: Any, capillary_eye: Eye
) -> None:
    """A piece of a stem names the pathway on whose twig it lies and none above the
    last fork of its stem; the pathway is one of the description and of its vessel
    type. A node of the network that is a row of the node table stands at the place of
    that row; off the border of what is saved, a node of a drawn vessel at which one
    piece ends and none begins is the tip of a stem or a root. The description carries
    the record of the rule."""
    build, table = field_with_stems, capillary_eye[1]
    nodes, segments, meta, _ = build.result
    plan = build.plan
    assert (
        meta["drawn"]
        == plan.drawn_record
        == {
            "rule": "stems",
            "rows_of_the_node_table": len(table),
            "rows_kept": int((plan.table["role"] == KEPT).sum()),
            "stems": plan.drawn_record["stems"],
            "rows_of_stems": int((plan.table["role"] == STEM).sum()),
        }
    )
    a, b, role, on, pathway, kind = columns(
        segments, "a", "b", "role", "tree_segment", "pathway", "kind"
    )
    stems = np.flatnonzero(role == STEM)
    vessel_of = {unit["key"]: unit["vessel"] for unit in meta["pathways"]}
    named = stems[pathway[stems] >= 0]
    assert 0.5 * len(stems) < len(named) < len(stems)
    assert set(pathway[named].tolist()) <= set(vessel_of)
    assert kind[named].tolist() == [vessel_of[name] for name in pathway[named].tolist()]
    assert (pathway[role == KEPT] == -1).all()

    # the pieces of a pathway are those of one twig: on the segments of the node table
    # that the rows of the twig lie on
    name_of = dict(zip(plan.pathways["terminal"], plan.pathways["name"]))
    twig, segment = columns(plan.table, "twig", "segment")
    twig_segments: dict[int, set[int]] = {}
    for row in np.flatnonzero((plan.table["role"].to_numpy() == STEM) & (twig >= 0)):
        twig_segments.setdefault(int(name_of[twig[row]]), set()).add(int(segment[row]))
    for name, rows in zip(pathway[named].tolist(), on[named].tolist()):
        assert rows in twig_segments[name]

    row_of = nodes["tree_node"].to_numpy()
    is_row = np.flatnonzero(row_of >= 0)
    assert len(is_row) > 100 and len(np.unique(row_of[is_row])) == len(is_row)
    at = np.hypot(
        nodes["x"].to_numpy()[is_row] - table["x"].to_numpy()[row_of[is_row]],
        nodes["y"].to_numpy()[is_row] - table["y"].to_numpy()[row_of[is_row]],
    )
    assert at.max() <= 1e-12

    drawn = np.isin(role, (KEPT, STEM))
    arrive = np.bincount(b[drawn], minlength=len(nodes))
    leave = np.bincount(a[drawn], minlength=len(nodes))
    off_the_border = in_square(*columns(nodes, "x", "y"), build.saved, inset=0.02)
    tips = np.flatnonzero((arrive == 1) & (leave == 0) & off_the_border)
    last = np.full(len(nodes), -1)
    last[b[drawn]] = np.flatnonzero(drawn)
    assert len(tips) > 30 and (role[last[tips]] == STEM).all()
    assert set(pathway[last[tips]].tolist()) <= set(vessel_of)
    assert len(np.unique(pathway[last[tips]])) == len(tips)


def test_a_field_is_built_with_stems_unless_it_is_told_to_draw_every_row(
    capillary_eye: Eye,
    small_field: Any,
    small_field_with_stems: Any,
    small_field_of_every_row: Any,
    capillary_fields: FieldsOfAnEye,
) -> None:
    """Kept segments and stems are what a network draws by default. The small fixture,
    which is built with the defaults, is the small field with stems; a field that is
    given nothing but its eye has stems, and its description says so; and with
    ``stems`` 0 every row of the node table is drawn."""
    assert bed_params.PARAMS["stems"] == 1 and capillary_fields.in_force() == STEMS
    assert small_field is small_field_with_stems
    assert small_field_with_stems.result[2]["drawn"]["rule"] == "stems"
    assert small_field_of_every_row.result[2]["drawn"]["rule"] == "every row"
    state, nodes = capillary_eye
    assert (
        wiring.eye_plan(state, nodes).drawn_record
        == capillary_fields.plan(STEMS).drawn_record
    )
    _, segments, meta, _ = capillaries.network(state, nodes, (2.0, 0.6), 0.5)
    assert meta["drawn"]["rule"] == "stems" and meta["parameters"]["fields"]["stems"] == 1
    assert (segments["role"] == STEM).sum() > 50
    _, segments, meta, _ = capillaries.network(state, nodes, (2.0, 0.6), 0.5, {"stems": 0})
    assert meta["drawn"]["rule"] == "every row" and not (segments["role"] == STEM).any()
    assert meta["parameters"]["fields"]["stems"] == 0


# The fields on which the rule was held against every row drawn when it was designed:
# 3 mm at the fovea, and three fields that hold it or lie across it.
FIELDS_OF_THE_DESIGN: dict[str, tuple[tuple[float, float], float]] = {
    "fovea": FOVEA_FIELD,
    "four": ((0.5, 0.0), 4.0),
    "beside": ((0.137, -0.291), 3.0),
    "six": ((0.0, 0.0), 6.0),
}
PAIRS_OF_THE_DESIGN = (
    ("fovea", "four"),
    ("fovea", "beside"),
    ("fovea", "six"),
    ("four", "beside"),
    ("four", "six"),
    ("beside", "six"),
)


@pytest.fixture(scope="module")
def fields_with_stems(
    fovea_field_with_stems: Any,
    capillary_eye_file: Path,
    tmp_path_factory: pytest.TempPathFactory,
) -> dict[str, Network]:
    """The four fields of the design, built with stems: the field at the fovea in this
    process, the three others in a process each, so that none holds another's memory."""
    directory = tmp_path_factory.mktemp("fields_with_stems")
    networks = {"fovea": fovea_field_with_stems.result}
    for name, (centre, side) in FIELDS_OF_THE_DESIGN.items():
        if name not in networks:
            field_in_a_process(
                capillary_eye_file, centre, side, directory / name, {"stems": 1}
            )
            networks[name] = interchange.load(directory / name)
    return networks


@pytest.mark.parametrize("one, other", PAIRS_OF_THE_DESIGN)
def test_two_fields_of_an_eye_hold_the_same_pieces_with_stems(
    one: str,
    other: str,
    fields_with_stems: dict[str, Network],
    record_property: Callable[[str, Any], None],
) -> None:
    """With stems as with every row drawn, every piece of a field whose middle lies in
    what another field saves is a piece of that field, to the last bit and with the
    same labels, the kept segments and the stems among them; a strand that both hold
    whole has one number, the layer grids agree and the terminal ring is one polygon.
    Held on the four fields of the design, pair by pair. Of the bed of the nerve fibre
    layer, whose rule has no room to spare in the default halo, nothing may differ in
    a field proper."""
    first, second = fields_with_stems[one], fields_with_stems[other]
    for network in (first, second):
        assert network[2]["drawn"]["rule"] == "stems"
        assert network[2]["parameters"]["fields"]["stems"] == 1
        assert (network[1]["role"] == STEM).sum() > 1500
    of_nerve_fibre = held_together(first, second, record_property)
    margin = first[2]["field"]["margin"]
    in_a_field = of_nerve_fibre[of_nerve_fibre["inside"] >= margin]
    assert not len(in_a_field), f"{len(in_a_field)} pieces of the nerve fibre bed differ"


def test_a_field_with_stems_is_the_same_bytes_from_every_process(
    small_field_with_stems: Any,
    capillary_eye: Eye,
    capillary_fields: FieldsOfAnEye,
    capillary_eye_file: Path,
    tmp_path: Path,
) -> None:
    """The four files of the small field with stems are byte for byte the same from
    two fresh processes that hash their text otherwise (``PYTHONHASHSEED`` 0 and 4242)
    and are given the rule as a parameter, from this process, which was given a plan,
    and from a second build in this process while numpy raises wherever it would warn
    or say nothing."""
    centre, side = SMALL_FIELD
    interchange.save(tmp_path / "here", *small_field_with_stems.result)
    with np.errstate(all="raise"):
        again = capillaries.network(
            *capillary_eye, centre, side, plan=capillary_fields.plan(STEMS)
        )
    interchange.save(tmp_path / "again", *again)
    for seed in ("0", "4242"):
        field_in_a_process(
            capillary_eye_file,
            centre,
            side,
            tmp_path / f"apart_{seed}",
            {"stems": 1},
            PYTHONHASHSEED=seed,
        )
    here = files_of(tmp_path / "here")
    assert all(len(held) > 10_000 for held in here.values())
    assert (small_field_with_stems.result[1]["role"] == STEM).sum() > 500
    for other in ("again", "apart_0", "apart_4242"):
        for ending, held in files_of(tmp_path / other).items():
            assert held == here[ending], f"{other}{ending}"


###########################################################
# The rule and the code of the design that it was taken from
###########################################################


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_drawn_table_is_the_table_of_the_design(seed: int) -> None:
    """On a cached eye of the reference, with the layers of the reference, the drawn
    table is the table that the code of the design makes with its defaults, row for
    row: the place within 1e-12 mm, the radius within 1e-15 mm, the flow within 1e-12
    of it, and parent, vessel type and site equal. A row is one of a stem exactly
    where the design says so, lies on the segment that the design calls its origin, as
    far along its stem, and names a row of the node table exactly where it stands at
    the node of the row on whose segment it lies. And with every row drawn the drawn
    table is the node table, column for column and bit for bit."""
    the_reference(
        *sources.MODULE_FILES.values(), "drawn_table/dissolve.py", f"cache/eye{seed}.pkl"
    )
    design = types.ModuleType("dissolve")
    text = sources.read("drawn_table/dissolve.py").decode("utf-8")
    exec(compile(text, "dissolve.py", "exec"), design.__dict__)
    assert {
        "keep_um": (design.PARAMS["cut_inner_um"], design.PARAMS["cut_um"]),
        "keep_radii": tuple(design.PARAMS["cut_radii"]),
        "stem_give": design.PARAMS["give_per_mm"],
        "stem_tip_share": design.PARAMS["tip_share"],
        "stem_piece": design.PARAMS["step"],
        "stem_least": design.PARAMS["least"],
    } == RULES
    # the two things of the design that were not taken are off in it
    assert tuple(design.PARAMS["floor_lumens"]) == (0.0, 0.0)
    assert design.PARAMS["wave_um"] == 0.0

    state, nodes = sources.cached_eye(seed)
    of_eye = sources.reference_layers(seed, state)
    theirs = design.apply(nodes, of_eye.prototype_traits)
    ours = wiring.drawn_table(nodes, of_eye, sources.pinned_parameters())
    assert len(ours) == len(theirs) > 40_000
    for name, within in (("x", 1e-12), ("y", 1e-12), ("radius", 1e-15), ("along", 1e-12)):
        apart = np.abs(ours[name].to_numpy() - theirs[name].to_numpy())
        assert apart.max() <= within, name
    np.testing.assert_allclose(ours["flow"], theirs["flow"], rtol=1e-12, atol=0)
    for name in ("parent", "vtype", "site"):
        assert np.array_equal(ours[name], theirs[name]), name
    assert np.array_equal(ours["role"] == STEM, theirs["stem"])
    assert np.array_equal(ours["segment"], theirs["origin"])

    x, y = columns(nodes, "x", "y")
    role, node, segment = columns(ours, "role", "node", "segment")
    to_the_node = np.hypot(ours["x"] - x[segment], ours["y"] - y[segment]).to_numpy()
    stands_there = node >= 0
    assert np.array_equal(node[stands_there], segment[stands_there])
    assert stands_there[role == KEPT].all() and to_the_node[role == KEPT].max() == 0.0
    of_stems = role == STEM
    assert 3000 < (of_stems & stands_there).sum() < 4000
    assert to_the_node[of_stems & stands_there].max() <= 1e-12
    assert to_the_node[of_stems & ~stands_there].min() > 1e-9
    told, record = theirs.attrs["dissolve"], ours.attrs["drawn"]
    assert record["rows_kept"] == told["rows_kept"]
    assert record["stems"] == told["stems"] and record["rows_of_stems"] > 14_000

    every = wiring.every_row(nodes, of_eye, sources.pinned_parameters())
    for name in ("x", "y", "parent", "radius", "vtype", "site", "flow"):
        assert every[name].to_numpy().tobytes() == nodes[name].to_numpy().tobytes(), name
    assert every["node"].tolist() == every["segment"].tolist() == list(range(len(nodes)))
    assert (every["role"] == KEPT).all() and (every["along"] == 0.0).all()
