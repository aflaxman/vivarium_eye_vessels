"""What a network draws of the node table: kept segments and stems, and what a field with
side trees draws of it.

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

A field with side trees (``side_trees`` 1) draws kept segments and stems by a rule of its own
(``wiring.drawn_with_side_trees``), which draws the lumens apart about a knee, moves every row
by a smooth map of the tissue, that turns the vessels about the fovea and about places of the
tissue, the eddies, and lets them wind, lets some ends of kept vessels go and thins the vessels
towards their ends and towards the avascular zone. It is held in the same ways as far as they
are its own: the law of the lumens, the ends, the thinning and the main stems on numbers and
vessels that are drawn by hand; the map of the tissue against its text, against its own
derivative and on lattices of places, its eddies counted by hand from their hashes and their
map turned back; the whole rule, stated a second
time, on the two grown eyes, with what any table of it keeps and with its rows in another
order; which parameters it reads and what it refuses; and the plan that takes it. Fields that
are built so have their tests in ``test_retina_capillaries_side_trees.py``.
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
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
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
    parameters of the rule. Here is what is kept, steps 1 to 3 of the text; what is laid of
    it states ``laid_by_the_text``.
    """
    x, y, parent, radius = columns(nodes, "x", "y", "parent", "radius")
    vtype = nodes["vtype"].to_numpy()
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
    return laid_by_the_text(
        nodes, capillary_um, p, kept, [not held for held in kept], radius, radius
    )


def laid_by_the_text(
    nodes: pd.DataFrame,
    capillary_um: float,
    p: dict[str, Any],
    kept: list[bool],
    begins: list[bool],
    of_the_law: Any,
    as_drawn: Any,
) -> dict[str, np.ndarray]:
    """The columns of a drawn table of kept rows and stems by the text of the rule, steps 4
    to 6, one stem at a time. ``kept`` says which rows are kept and ``begins`` with which a
    stem begins where their parent is kept; the law of lumen against flow is read from the
    radii ``of_the_law``, and the kept rows have the radii ``as_drawn``."""
    x, y, parent = columns(nodes, "x", "y", "parent")
    vtype, flow, site = columns(nodes, "vtype", "flow", "site")
    eye = nodes.attrs["anat"]["eye"]
    factor = {ARTERY: eye["caliber"], VEIN: eye["caliber"] * eye["vein_to_artery"]}
    count = len(nodes)
    average = [2000.0 * of_the_law[row] / factor[vtype[row]] for row in range(count)]
    children: list[list[int]] = [[] for _ in range(count)]
    for row in np.flatnonzero(parent >= 0).tolist():
        children[parent[row]].append(row)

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
        "radius": [as_drawn[row] for row in kept_rows],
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
        if parent[row] >= 0 and kept[parent[row]] and begins[row]:
            stems += 1
            walk(row, number[parent[row]], flow[row], tip_share * flow[row], 0.0)
    stated = {name: np.array(values) for name, values in made.items()}
    stated["stems"] = np.array(stems)
    return stated


def assert_as_stated(
    drawn: pd.DataFrame, stated: dict[str, np.ndarray], near: float = 1e-12
) -> None:
    """Hold a drawn table to the rule as it is stated a second time: the same rows in
    the same order, whole numbers equal and the others to what the last digits of
    another order of the same arithmetic can differ: ``near`` mm, and a hundred times that
    share of a radius and of a flow where it is more than the 1e-12 of plain arithmetic."""
    assert len(drawn) == len(stated["x"])
    for name in WHOLE_COLUMNS:
        assert np.array_equal(drawn[name], stated[name]), name
    for name in ("x", "y", "along"):
        np.testing.assert_allclose(drawn[name], stated[name], rtol=0, atol=near)
    share = 1e-11 if near <= 1e-12 else 100.0 * near
    for name in ("radius", "flow"):
        np.testing.assert_allclose(drawn[name], stated[name], rtol=share, atol=0)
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
    if name in ("dive", "stems", "side_trees"):
        return 1 - value
    return value + 1 if isinstance(value, int) else 1.25 * value + 0.01


def test_every_parameter_of_the_rule_moves_the_table_and_no_other_does(
    drawn_tables: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """Each of the six parameters of the rule changes the drawn table of a grown eye by
    itself; the other 419 parameters of the beds, all changed together, change nothing,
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
    assert len(others) == 419 and {"stems", "side_trees"} < set(others)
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


#######################################################
# The drawn vessels of a field with side trees        #
#######################################################

# The 24 parameters that the rule has of its own, at their defaults: no test here holds one of
# them, which the table of ``tests/test_retina_bed_params.py`` does. Of the six of the rule of
# stems it reads the four of the stems.
UNDER_SIDE_TREES = {name: bed_params.PARAMS[name] for name in """
        side_tree_knee_um side_tree_knee_powers side_tree_held_um side_tree_meander_um
        side_tree_meander_lengths side_tree_meander_fade side_tree_away side_tree_away_mm
        side_tree_eddy side_tree_eddy_mm side_tree_eddy_every side_tree_eddy_within
        side_tree_course_mm side_tree_course_um side_tree_keep_um side_tree_end_apart
        side_tree_end_turn_deg side_tree_end_leave_deg side_tree_end_twin
        side_tree_lost_taper_um side_tree_taper_um side_tree_zone_um side_tree_zone_rise_um
        side_tree_stem_taper_um
    """.split()}
OF_THE_STEMS = ("stem_give", "stem_tip_share", "stem_piece", "stem_least")
# mm: so near lie the places of a course that is ironed when its equations are put together
# in another order and solved again.
SOLVED = 1e-8
# The numbers of the map by which the drawn vessels leave their places, for the tests of the
# map itself: vessels that wind and turn neither about the fovea nor about the tissue. The three
# last numbers are those that eddies have here where a test turns them on.
WINDING = {
    "side_tree_meander_um": 12.0,
    "side_tree_meander_lengths": (0.28, 0.7),
    "side_tree_meander_fade": 0.3,
    "side_tree_away": 0.0,
    "side_tree_away_mm": (2.0, 3.6),
    "side_tree_eddy": 0.0,
    "side_tree_eddy_mm": 0.45,
    "side_tree_eddy_every": 0.8,
    "side_tree_eddy_within": 3.0,
}
# What the rule has in itself of an eddy, stated here a second time: how far its middle strays
# from the place of its cell (spacings), the spread of the logarithm of its width, how many
# standard deviations a turn and a width are off at the most, how many widths the avascular
# zone and the nerve head lie away at the least, and the narrowest that there is (mm).
STRAYS, UNEVEN, AT_MOST, FROM_WHAT_STAYS, NARROWEST = 0.3, 0.2, 2.0, 3.0, 0.12
# Values for sixteen of them with which the rule changes no lumen, moves no row, takes no
# end and thins nothing: kept segments and stems from one lumen on, near the fovea as far from
# it. The lengths and the fading of a meander of 0 um are not read, nor the distances of a turn
# of 0, the lattice and the width of eddies that do not turn and the lumen up to which a
# course is ironed over 0 mm.
NOTHING_MORE = {
    "side_tree_knee_um": 32.0,
    "side_tree_knee_powers": (1.0, 1.0),
    "side_tree_held_um": (0.0, 1e6),
    "side_tree_meander_um": 0.0,
    "side_tree_away": 0.0,
    "side_tree_eddy": 0.0,
    "side_tree_course_mm": 0.0,
    "side_tree_keep_um": 23.5,
    "side_tree_end_apart": 0.0,
    "side_tree_end_turn_deg": 0.0,
    "side_tree_end_leave_deg": 0.0,
    "side_tree_end_twin": 0.0,
    "side_tree_lost_taper_um": 0.0,
    "side_tree_taper_um": (1e6, 0.0),
    "side_tree_zone_um": 1e6,
    "side_tree_stem_taper_um": 1e6,
}
RECORD_UNDER_SIDE_TREES = [
    "rule",
    "rows_of_the_node_table",
    "rows_kept",
    "stems",
    "rows_of_stems",
    "meander",
    "ends_that_went",
    "rows_of_those_ends",
    "rows_wider_where_a_branch_went",
    "rows_thinner_towards_an_end",
    "rows_thinner_towards_the_zone",
    "rows_of_stems_made_wider",
]


def test_lumens_are_drawn_apart_about_a_knee() -> None:
    """A lumen below the knee follows the first power and one from the knee on the second:
    with a knee of 32 um and the powers 2 and 1.5 a vessel of 24 um has 18 and one of 50 um
    has 62.5. The law holds between the two lumens that are given, 8 and 64 um: a vessel
    that it would make thinner than 8 um keeps 8, or its own lumen if that is less, and one
    that it would make wider than 64 um keeps 64, or its own if that is more. A radius that
    is no finite number stays what it is.

    With these numbers, with one of the two powers at 1 and with the defaults, whatever they
    are: the law never falls; nothing below the lesser of the two lumens becomes thinner and
    nothing above the greater wider, and where the knee lies between the two neither changes;
    and a power above 1 draws every vessel that is not held by them away from the knee,
    thinner below it and wider above it, one below 1 draws it nearer, and one of 1 leaves it
    as it is."""
    lumens = {6: 6, 8: 8, 12: 8, 16: 8, 24: 18, 32: 32, 50: 62.5, 56: 64, 64: 64, 72: 72}
    radius = np.array([*lumens, np.nan, np.inf]) / 2000.0
    made = wiring.steepened(radius, 32.0, (2.0, 1.5), (8.0, 64.0))
    assert 2000.0 * made[:-2] == pytest.approx(list(lumens.values()), rel=1e-14)
    assert np.isnan(made[-2]) and np.isinf(made[-1])
    assert 2000.0 * radius[: len(lumens)] == pytest.approx(list(lumens), rel=1e-14)

    lumen = np.linspace(0.5, 200.0, 4000)
    defaults = tuple(
        UNDER_SIDE_TREES[f"side_tree_{name}"]
        for name in ("knee_um", "knee_powers", "held_um")
    )
    of_the_test = [
        (32.0, powers, (8.0, 64.0)) for powers in ((2.0, 1.5), (1.0, 1.5), (2.0, 1.0))
    ]
    for knee, powers, (least, most) in (*of_the_test, defaults):
        drawn = 2000.0 * wiring.steepened(lumen / 2000.0, knee, powers, (least, most))
        assert (np.diff(drawn) >= 0.0).all(), powers
        below, above = lumen < least, lumen > most
        assert (drawn[below] > lumen[below] - 1e-9).all(), powers
        assert (drawn[above] < lumen[above] + 1e-9).all(), powers
        if least <= knee <= most and min(powers) >= 1.0:
            for beyond in (below, above):
                assert drawn[beyond] == pytest.approx(lumen[beyond], rel=1e-14), powers
        thin = (lumen > 1.05 * least) & (lumen < 0.99 * knee)
        wide = (lumen > 1.01 * knee) & (lumen < 0.99 * most)
        assert thin.sum() + wide.sum() > 100, powers
        for some, power, side in ((thin, powers[0], -1), (wide, powers[1], 1)):
            away = side * (drawn[some] - lumen[some])
            if power == 1.0:
                assert away == pytest.approx(np.zeros(some.sum()), abs=1e-9), powers
            else:
                assert ((away > 0.0) == (power > 1.0)).all(), powers


def whole_displacement(
    x: np.ndarray, y: np.ndarray, seed: int, p: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray]:
    """By how much (mm) the meander displaces places along x and along y where nothing of it
    fades, as the text of the rule has it: two smooth noises of the tissue, the component 7
    of the two streams of its waviness, times ``side_tree_meander_um``."""
    key, places = tissue.seed_key(seed), np.column_stack([x, y])
    along_x, along_y = (
        tissue.waves(key, tissue.STREAMS[stream], p["side_tree_meander_lengths"], component=7)
        for stream in ("warp_x", "warp_y")
    )
    mm = p["side_tree_meander_um"] / 1000.0
    return mm * tissue.noise(places, along_x), mm * tissue.noise(places, along_y)


def turned_by_the_text(
    x: np.ndarray, y: np.ndarray, p: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray]:
    """Where places come to lie by the turn away from the horizontal through the fovea, as the
    text of the rule has it: a place at the angle a from +x comes to the angle a and
    ``side_tree_away`` sin 2a, as far from the fovea as it was, out to the first of two
    distances; from there on the turn fades by 1 - 3 t^2 + 2 t^3, t being the share of the
    way to the second, at which it is gone."""
    whole, gone = p["side_tree_away_mm"]
    far, angle = np.hypot(x, y), np.arctan2(y, x)
    t = np.clip((far - whole) / (gone - whole), 0.0, 1.0)
    angle = angle + p["side_tree_away"] * (1.0 - 3.0 * t**2 + 2.0 * t**3) * np.sin(
        2.0 * angle
    )
    return far * np.cos(angle), far * np.sin(angle)


# An eddy: x and y of its middle (mm), its turn (radians, to the left above 0), its width (mm).
Eddy = tuple[float, float, float, float]


def eddies_by_the_text(of_eye: Layers, anat: dict[str, Any], p: dict[str, Any]) -> list[Eddy]:
    """The eddies of an eye by hand, cell after cell of their lattice from the lowest row up, by
    the hashes of the cell (i, j) in the stream ``eddy``.

    The cells are those of a triangular lattice with ``side_tree_eddy_every`` from one to the
    next. The middle lies up to 0.3 of that from the place of its cell, anywhere in the disc of
    that radius: by the draws 1 and 2. The turn is ``side_tree_eddy`` times the normal number of
    the draw 3, and the width ``side_tree_eddy_mm`` times exp(0.2 times that of the draw 4),
    both numbers held within 2. The width is at most a third of the way from the middle to the
    contour of the avascular zone, on the line from the fovea, or to the rim of the nerve head.
    There is no eddy that would have 0.12 mm or less, and none beyond
    ``side_tree_eddy_within``."""
    key, stream = tissue.seed_key(of_eye.seed), tissue.STREAMS["eddy"]
    every, within = p["side_tree_eddy_every"], p["side_tree_eddy_within"]
    found: list[Eddy] = []
    rows, columns_of_a_row = (
        math.ceil(1.2 * within / every) + 2,
        math.ceil(within / every) + 3,
    )
    for j in range(-rows, rows + 1):
        for i in range(-2 * columns_of_a_row, 2 * columns_of_a_row + 1):
            cell = np.int64(i), np.int64(j)
            strays = STRAYS * every * math.sqrt(tissue.hash01(key, stream, *cell, 1))
            angle = 2.0 * math.pi * float(tissue.hash01(key, stream, *cell, 2))
            x = every * (i + 0.5 * (j % 2)) + strays * math.cos(angle)
            y = every * j * math.sqrt(3.0) / 2.0 + strays * math.sin(angle)
            of_turn, of_width = (
                min(
                    max(float(tissue.hash_normal(key, stream, *cell, draw)), -AT_MOST),
                    AT_MOST,
                )
                for draw in (3, 4)
            )
            contour = float(of_eye.zone_radius(np.array([math.atan2(y, x)]))[0])
            from_the_head = math.hypot(x - anat["disc"][0], y - anat["disc"][1])
            room = min(math.hypot(x, y) - contour, from_the_head - anat["disc_radius"])
            width = min(p["side_tree_eddy_mm"] * math.exp(UNEVEN * of_width), room / 3.0)
            if width > NARROWEST and math.hypot(x, y) <= within:
                found.append((x, y, p["side_tree_eddy"] * of_turn, width))
    return found


def eddied_by_the_text(
    x: np.ndarray, y: np.ndarray, eddies: list[Eddy]
) -> tuple[np.ndarray, np.ndarray]:
    """Where eddies bring places, one after the other: each turns a place about its middle by
    its turn times exp(-r^2 / (2 w^2)), r being the distance of the place from the middle and
    w the width. A place is a complex number here, and is turned by a product."""
    at = np.asarray(x) + 1j * np.asarray(y)
    for middle_x, middle_y, turn, width in eddies:
        off = at - (middle_x + 1j * middle_y)
        share = np.exp(-(np.minimum(np.abs(off) / width, 30.0) ** 2) / 2.0)
        at = middle_x + 1j * middle_y + off * np.exp(1j * turn * share)
    return at.real, at.imag


def moved_by_the_text(
    x: np.ndarray, y: np.ndarray, of_eye: Layers, anat: dict[str, Any], p: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray]:
    """Where places of an eye come to lie by the map of its drawn vessels, as the text of the
    rule has it: they are turned about the fovea and by the eddies, if the numbers have them
    turn, and of there a place takes the share 3 t^2 - 2 t^3 of the whole displacement, where t
    is its distance from the nearer of the avascular zone and the nerve head over that of the
    fading, held between 0 and 1."""
    if p["side_tree_away"]:
        x, y = turned_by_the_text(x, y, p)
    if p["side_tree_eddy"]:
        x, y = eddied_by_the_text(x, y, eddies_by_the_text(of_eye, anat, p))
    disc_x, disc_y = anat["disc"]
    from_the_zone = np.hypot(x, y) - of_eye.zone_radius(np.arctan2(y, x))
    from_the_head = np.hypot(x - disc_x, y - disc_y) - anat["disc_radius"]
    t = np.minimum(from_the_zone, from_the_head) / p["side_tree_meander_fade"]
    t = np.clip(t, 0.0, 1.0)
    share = 3.0 * t**2 - 2.0 * t**3
    by_x, by_y = whole_displacement(x, y, of_eye.seed, p)
    return x + share * by_x, y + share * by_y


def meander_of(of_eye: Layers, anat: dict[str, Any], **changed: Any) -> wiring.Meander:
    """The map of an eye with the numbers of ``WINDING``, but for those that are ``changed``,
    by the names that they have behind ``side_tree_``."""
    p = {**WINDING, **{f"side_tree_{name}": value for name, value in changed.items()}}
    return wiring.Meander(
        tissue.seed_key(of_eye.seed),
        p["side_tree_meander_um"],
        p["side_tree_meander_lengths"],
        p["side_tree_meander_fade"],
        of_eye,
        anat["disc"],
        anat["disc_radius"],
        p["side_tree_away"],
        p["side_tree_away_mm"],
        p["side_tree_eddy"],
        p["side_tree_eddy_mm"],
        p["side_tree_eddy_every"],
        p["side_tree_eddy_within"],
    )


def meander_of_the_defaults(
    of_eye: Layers, anat: dict[str, Any], **changed: Any
) -> wiring.Meander:
    """The map of an eye with the defaults, but for the numbers that are ``changed``."""
    names = [name.removeprefix("side_tree_") for name in WINDING]
    of_the_rule = {name: UNDER_SIDE_TREES[f"side_tree_{name}"] for name in names}
    return meander_of(of_eye, anat, **{**of_the_rule, **changed})


def test_the_drawn_vessels_wind_by_two_smooth_noises_of_the_tissue(young_eye: Eye) -> None:
    """The map by which the drawn vessels of an eye wind is the one of its text: a place is
    displaced along x and along y by two smooth noises, each of 12 um in the root mean square.
    A place in the avascular zone or on the nerve head stays where it is, to the bit; one
    that lies 0.3 mm and more from both has all of the displacement, and between the two it
    comes in. Where an eye has no contour of the zone the displacement fades towards the fovea.
    With 0 um nothing is displaced, and neither landmark is read."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    draws = np.random.default_rng(5)
    x, y = np.vstack(
        [
            draws.uniform(-1.2, 1.2, (3000, 2)),
            draws.uniform(-1.5, 1.5, (3000, 2)) + anat["disc"],
            draws.uniform(-9.0, 9.0, (20_000, 2)),
        ]
    ).T
    to_x, to_y = meander_of(of_eye, anat).moved(x, y)
    by_text = moved_by_the_text(x, y, of_eye, anat, WINDING)
    assert to_x == pytest.approx(by_text[0], rel=0, abs=1e-14)
    assert to_y == pytest.approx(by_text[1], rel=0, abs=1e-14)

    from_the_zone = np.hypot(x, y) - of_eye.zone_radius(np.arctan2(y, x))
    disc_x, disc_y = anat["disc"]
    from_the_head = np.hypot(x - disc_x, y - disc_y) - anat["disc_radius"]
    for inside in (from_the_zone <= 0.0, from_the_head <= 0.0):
        assert inside.sum() > 100
        assert np.array_equal(to_x[inside], x[inside])
        assert np.array_equal(to_y[inside], y[inside])
    whole = np.minimum(from_the_zone, from_the_head) >= 0.3
    for to, at in ((to_x, x), (to_y, y)):
        assert np.sqrt(np.mean((to - at)[whole] ** 2)) == pytest.approx(0.012, rel=0.03)

    class WithoutAZone(Layers):
        """The layer model of the eye, whose retina is nowhere thin enough for a zone."""

        def zone_radius(self, theta: Any, *more: Any) -> np.ndarray:
            return np.full(np.shape(theta), np.nan)

    near = np.array([0.0, 0.15, 0.3, 0.6]), np.zeros(4)
    whole_of_it = whole_displacement(*near, SEED, WINDING)
    without = meander_of(WithoutAZone.of_state(state), anat).moved(*near)
    for to, at, by in zip(without, near, whole_of_it):
        assert to - at == pytest.approx(np.array([0.0, 0.5, 1.0, 1.0]) * by, abs=1e-15)

    nowhere = {"disc": (np.nan, np.nan), "disc_radius": np.nan}
    still = meander_of(of_eye, nowhere, meander_um=0.0)
    assert np.array_equal(still.moved(x, y), [x, y]) and not still.change(x, y).any()


def test_the_drawn_vessels_turn_away_from_the_horizontal_through_the_fovea(
    young_eye: Eye,
) -> None:
    """The turn of the map, by the text of the rule: every place stays as far from the fovea
    as it was; what lies on the horizontal or straight above or below the fovea stays; what
    lies between comes nearer to the vertical, by the whole of ``away`` at 45 degrees out to
    the first distance and by nothing from the second on. On a circle about the fovea no
    place overtakes another, however near ``away`` is to 0.5, and with 0.5 they do: so the
    map is one-to-one for all below that. A place that is displaced as well is displaced from
    where the turn brings it, and how much the displacement changes is asked there."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    draws = np.random.default_rng(8)
    x, y = draws.uniform(-5.0, 5.0, (2, 20_000))
    for away, away_mm in ((0.12, (2.0, 3.6)), (0.4, (0.0, 1.5)), (0.49, (1.0, 1.1))):
        p = {**WINDING, "side_tree_away": away, "side_tree_away_mm": away_mm}
        numbers = dict(away=away, away_mm=away_mm)
        turns = meander_of(of_eye, anat, meander_um=0.0, **numbers)
        to_x, to_y = turns.moved(x, y)
        assert np.array_equal([to_x, to_y], turns.turned(x, y))
        by_text = turned_by_the_text(x, y, p)
        assert to_x == pytest.approx(by_text[0], rel=0, abs=1e-14)
        assert to_y == pytest.approx(by_text[1], rel=0, abs=1e-14)
        far = np.hypot(x, y)
        assert np.hypot(to_x, to_y) == pytest.approx(far, rel=1e-14)
        beyond = far >= away_mm[1]
        assert to_x[beyond] == pytest.approx(x[beyond], rel=0, abs=1e-14)
        # nearer to the vertical, and in the quarter in which it was
        inside = far < 0.99 * away_mm[1]
        assert (np.abs(to_y) >= np.abs(y) - 1e-13).all() and inside.sum() > 500
        assert (np.abs(to_y[inside]) > np.abs(y[inside])).mean() > 0.99
        assert np.array_equal(np.sign(to_x), np.sign(x))
        # the axes stay, and the diagonal turns by the whole of it
        on_axes = np.array([0.0, 0.7, -0.7, 0.0]), np.array([0.0, 0.0, 0.0, 0.7])
        for to, at in zip(turns.turned(*on_axes), on_axes):
            assert to == pytest.approx(at, rel=0, abs=1e-15)
        near = max(away_mm[0], 0.0005)
        diagonal = turns.turned(*(near * np.array([[0.5**0.5]]) for _ in range(2)))
        turn = float(np.arctan2(diagonal[1], diagonal[0])[0, 0]) - math.pi / 4.0
        assert turn == pytest.approx(away, rel=1e-3)
        # both: displaced from where the turn brings it
        both = meander_of(of_eye, anat, **numbers)
        winds = meander_of(of_eye, anat)
        assert np.array_equal(both.moved(x, y), winds.moved(to_x, to_y))
        assert np.array_equal(both.change(x, y), winds.change(to_x, to_y))

    round_the_fovea = np.linspace(-math.pi, math.pi, 40_001)
    for away, in_order in ((0.12, True), (0.499, True), (0.51, False)):
        angle = round_the_fovea + away * np.sin(2.0 * round_the_fovea)
        turns = meander_of(of_eye, anat, meander_um=0.0, away=away)
        to = np.arctan2(*turns.turned(np.cos(round_the_fovea), np.sin(round_the_fovea))[::-1])
        off = np.angle(np.exp(1j * (to - angle)))
        assert np.abs(off).max() < 1e-12
        assert (np.diff(angle) > 0.0).all() == in_order


def test_the_eddies_of_an_eye_by_hand(young_eye: Eye) -> None:
    """The eddies of an eye are those of the text, counted by hand from the hashes of the cells
    of their lattice, in the order of the cells and to the last digits: the middle, the turn
    and the width of each. Here the nerve head lies among them. Some turn to the left and some
    to the right, some turns are held at two standard deviations, and near the avascular zone
    and the nerve head some are narrower than their hash would have them: neither lies nearer to
    a middle than three widths, and none is as narrow as 0.12 mm. The turn of an eddy does not
    follow from how far its middle strays, nor its width from where to. With 0 there are none,
    and the lattice is not asked."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    changed = dict(eddy=0.9, eddy_within=6.5)
    p = {**WINDING, "side_tree_eddy": 0.9, "side_tree_eddy_within": 6.5}
    by_hand_of_it = np.array(eddies_by_the_text(of_eye, anat, p))
    eddies = meander_of(of_eye, anat, **changed).eddies
    np.testing.assert_allclose(eddies, by_hand_of_it, rtol=0, atol=1e-14)
    assert not eddies.flags.writeable

    x, y, turn, width = eddies.T
    assert 200 < len(eddies) and 6.0 < np.hypot(x, y).max() <= 6.5
    assert (np.abs(turn) == 1.8).sum() > 3 and np.abs(turn).max() == 1.8
    assert min((turn > 0.0).sum(), (turn < 0.0).sum()) > 0.4 * len(turn)
    from_the_zone = np.hypot(x, y) - of_eye.zone_radius(np.arctan2(y, x))
    from_the_head = np.hypot(x - anat["disc"][0], y - anat["disc"][1]) - anat["disc_radius"]
    room = np.minimum(from_the_zone, from_the_head)
    assert (room >= 3.0 * width * (1 - 1e-12)).all() and width.min() > NARROWEST
    for beside in (from_the_zone, from_the_head):
        assert ((beside < 3.0 * width * (1 + 1e-12)) & (beside == room)).sum() > 5
    assert width.max() == pytest.approx(0.45 * math.exp(0.4), rel=0.05)
    # the lattice from which the middles stray
    row = np.rint(y / (0.8 * math.sqrt(3.0) / 2.0))
    in_row = 0.8 * (np.rint(x / 0.8 - 0.5 * (row % 2)) + 0.5 * (row % 2))
    strays = np.hypot(x - in_row, y - 0.8 * row * math.sqrt(3.0) / 2.0)
    assert strays.max() <= 0.3 * 0.8 * (1 + 1e-12)
    assert abs(np.corrcoef(strays, turn)[0, 1]) < 0.25

    def not_asked(*given: Any) -> None:
        raise AssertionError("the lattice of the eddies was asked where there are none")

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(tissue, "lattice", not_asked)
        assert meander_of(of_eye, anat, away=0.12).eddies.shape == (0, 4)


def test_one_eddy_turns_what_lies_about_it_and_keeps_every_distance_from_its_middle(
    young_eye: Eye,
) -> None:
    """One eddy turns every place about its middle by a normal curve of the distance: by all of
    its turn at the middle, by exp(-1/2) of it one width away and by exp(-9/2) three widths
    away, to the left where the turn is above 0 and to the right where it is below. Every place
    keeps its distance from the middle, the middle stays, and what lies farther off than eight
    widths does to the bit. Two eddies act one after the other, the first first."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    draws = np.random.default_rng(9)
    x, y = draws.uniform(-4.0, 4.0, (2, 20_000))
    one, other = (0.7, -0.4, 1.4, 0.35), (0.9, 0.2, -2.9, 0.5)
    for eddies in ([one], [other], [one, other], [other, one]):
        turns = meander_of(of_eye, anat, meander_um=0.0)
        turns.eddies = np.array(eddies)
        to_x, to_y = turns.moved(x, y)
        assert np.array_equal([to_x, to_y], turns.eddied(x, y))
        by_text = eddied_by_the_text(x, y, eddies)
        # an eddy ends eight widths off, where it still turns by a part in 1e14
        assert to_x == pytest.approx(by_text[0], rel=0, abs=1e-12)
        assert to_y == pytest.approx(by_text[1], rel=0, abs=1e-12)
        if len(eddies) > 1:
            continue
        middle_x, middle_y, turn, width = eddies[0]
        far = np.hypot(x - middle_x, y - middle_y)
        assert np.hypot(to_x - middle_x, to_y - middle_y) == pytest.approx(far, rel=1e-13)
        beyond = far > 8.0 * width
        assert np.array_equal(to_x[beyond], x[beyond]) and beyond.sum() > 1_000
        assert np.array_equal(to_y[beyond], y[beyond])
        # along one line from the middle: at it, one width, three widths and eight away
        widths = np.array([0.0, 1e-3, 1.0, 3.0, 7.9])
        at_x, at_y = turns.moved(middle_x + widths * width, np.full(5, middle_y))
        assert (at_x[0], at_y[0]) == (middle_x, middle_y)
        by = np.unwrap(np.arctan2(at_y - middle_y, at_x - middle_x)[:0:-1])[::-1]
        share = np.array([1.0, math.exp(-0.5), math.exp(-4.5), 0.0])
        assert by == pytest.approx(turn * share, abs=1e-5)
    forth, back = (eddied_by_the_text(x, y, both) for both in ([one, other], [other, one]))
    assert np.abs(forth[0] - back[0]).max() > 0.1


def test_what_the_turns_bring_to_a_place_is_displaced_as_the_place_is(young_eye: Eye) -> None:
    """A place is turned about the fovea, then by the eddies, and what comes of that is
    displaced: by as much, and by as much more from place to place, as the displacement alone
    has where the turns brought it. So a plan asks whether the displacement folds the tissue
    where the vessels then are, and not where the node table has them."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    x, y = np.random.default_rng(11).uniform(-3.0, 3.0, (2, 5_000))
    whole = meander_of(of_eye, anat, away=0.2, eddy=0.7)
    winds, turns = (
        meander_of(of_eye, anat),
        meander_of(of_eye, anat, away=0.2, eddy=0.7, meander_um=0.0),
    )
    there = turns.moved(x, y)
    assert np.hypot(there[0] - x, there[1] - y).max() > 0.3
    assert np.array_equal(whole.moved(x, y), winds.moved(*there))
    assert np.array_equal(whole.change(x, y), winds.change(*there))
    assert not turns.change(x, y).any()


def test_the_eddies_keep_every_area_and_bring_no_two_places_to_one(young_eye: Eye) -> None:
    """With the greatest turns that are taken, and with eddies as wide and as close together as
    is taken with these, the map of the eddies is one-to-one and keeps every area, and lines that
    do not cross do not come to cross by it. It can be turned back: the same eddies the other
    way round and in the opposite order bring every place to where it was. The determinant of
    its derivative is 1. And of a lattice of places 1 um apart no triangle of neighbours turns
    over; together they are as large as they were."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    greatest = dict(eddy=1.5, eddy_mm=0.42, eddy_every=0.85, eddy_within=4.0)
    # without the turn about the fovea, which shears the tissue as well
    still = {"side_tree_away": 0.0}
    by_name = {f"side_tree_{name}": value for name, value in greatest.items()}
    assert wiring.side_tree_numbers({**still, **by_name})
    turns = meander_of(of_eye, anat, meander_um=0.0, **greatest)
    with pytest.raises(ValueError, match="'side_tree_eddy' .* is 1.5: with eddies of 0.421 "):
        wiring.side_tree_numbers({**still, **by_name, "side_tree_eddy_mm": 0.421})
    assert len(turns.eddies) > 60 and np.abs(turns.eddies[:, 2]).max() == 3.0
    draws, half = np.random.default_rng(10), 1e-6
    x, y = draws.uniform(-4.0, 4.0, (2, 20_000))
    to = turns.moved(x, y)
    assert np.hypot(to[0] - x, to[1] - y).max() > 1.0
    back = meander_of(of_eye, anat, meander_um=0.0)
    back.eddies = turns.eddies[::-1] * (1.0, 1.0, -1.0, 1.0)
    for at, was in zip(back.moved(*to), (x, y)):
        assert at == pytest.approx(was, rel=0, abs=1e-9)

    by_x, by_y = (
        (np.stack(turns.moved(x + a, y + b)) - np.stack(turns.moved(x - a, y - b)))
        / (2 * half)
        for a, b in ((half, 0.0), (0.0, half))
    )
    determinant = by_x[0] * by_y[1] - by_x[1] * by_y[0]
    assert determinant == pytest.approx(1.0, abs=1e-4)
    # and it is no rigid turn: what lies beside each other is drawn far apart
    assert np.hypot(*by_x).max() > 5.0

    for corner_x, corner_y in ((0.8, 0.5), (-1.6, -0.2), (-0.3, -1.9)):
        side = 0.001 * np.arange(400)
        moved = turns.moved(
            *(v.ravel() for v in np.meshgrid(corner_x + side, corner_y + side))
        )
        at = np.stack(moved).reshape(2, 400, 400)
        here, right, above, across = (
            at[:, i : i + 399, j : j + 399] for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))
        )
        areas = [
            (b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]
            for a, b, c in ((here, right, above), (across, above, right))
        ]
        assert min(area.min() for area in areas) > 0.0
        assert sum(area.sum() for area in areas) == pytest.approx(2.0 * 0.399**2, rel=1e-3)


def test_the_eddies_leave_the_avascular_zone_and_the_nerve_head_where_they_are(
    young_eye: Eye,
) -> None:
    """The middle of an eddy lies three widths and more from the avascular zone and from the
    nerve head, where its turn has fallen to 0.011 of itself. So what lies at the edge of either
    or inside is moved by some hundredths of a mm at the most, while vessels between the two are
    moved by some tenths. Where the eddies are as wide as the spacing of their lattice what is
    left of the turns of many adds up, and an edge is moved by up to 0.14 mm in this eye. No
    place is moved farther than all that is left there brings it: the sum over the eddies of the
    chord of each."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    angle = np.linspace(-math.pi, math.pi, 720, endpoint=False)
    contour, (disc_x, disc_y) = of_eye.zone_radius(angle), anat["disc"]
    for changed, farthest in (({}, 0.05), (dict(eddy_mm=1.0, eddy_every=1.0), 0.16)):
        turns = meander_of(
            of_eye, anat, meander_um=0.0, eddy=0.75, eddy_within=5.0, **changed
        )
        x, y, turn, width = turns.eddies.T
        assert len(x) > 40
        for share in (1.0, 0.5):
            zone = share * contour * np.cos(angle), share * contour * np.sin(angle)
            of_the_head = share * anat["disc_radius"]
            head = disc_x + of_the_head * np.cos(angle), disc_y + of_the_head * np.sin(angle)
            for at in (zone, head):
                to = turns.moved(*at)
                by = np.hypot(to[0] - at[0], to[1] - at[1])
                far = np.hypot(np.subtract.outer(at[0], x), np.subtract.outer(at[1], y))
                left = np.abs(turn) * np.exp(-(far**2) / (2.0 * width**2))
                # the way to the zone is counted on the line from the fovea, and the nearest
                # place of its contour lies a little nearer
                assert left.max() <= 1.2 * 1.5 * math.exp(-4.5)
                most = (2.0 * far * np.sin(left / 2.0)).sum(axis=1)
                assert (by <= 1.05 * most + 1e-12).all() and by.max() < farthest
        between = np.linspace(-2.5, 2.5, 200)
        px, py = (v.ravel() for v in np.meshgrid(between, between))
        to = turns.moved(px, py)
        assert np.hypot(to[0] - px, to[1] - py).max() > 0.2


# Where the package brought eight places of the young eye by the map with the numbers of
# ``WINDING`` and a turn of 0.12 about the fovea before it had eddies, and by how much the
# displacement changes there.
BEFORE_THE_EDDIES: dict[tuple[float, float], tuple[float, float, float]] = {
    (0.5, 0.25): (0.4921117117032588, 0.31009898184664375, 0.37944720209120153),
    (-0.4, 0.1): (-0.3901758447117307, 0.11753352915082395, 0.10441442224173253),
    (1.1, -0.9): (1.008544455370371, -1.021249338090872, 0.15042428922312961),
    (-1.7, 1.3): (-1.5409563119966463, 1.4936751988710983, 0.23288348554172192),
    (2.9, 0.6): (2.9019850205260402, 0.632342801019134, 0.19419839889883683),
    (3.3, -0.2): (3.3134824980450626, -0.206250664211916, 0.2221987019833657),
    (-6.0, -4.5): (-6.005190450061019, -4.478198807312501, 0.14463004516315414),
    (0.05, 0.02): (0.04817558928724851, 0.024064758399500865, 0.0),
}


def test_without_eddies_the_map_is_the_one_that_it_was(young_eye: Eye) -> None:
    """With ``side_tree_eddy`` 0 a place comes to where it came before the package had eddies,
    whatever the three other numbers of the eddies are, to the last digits."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    at, held = (
        np.array(list(some)).T for some in (BEFORE_THE_EDDIES, BEFORE_THE_EDDIES.values())
    )
    for more in ({}, dict(eddy_mm=0.2, eddy_every=0.3, eddy_within=5.0)):
        still = meander_of(of_eye, anat, away=0.12, **more)
        assert np.array_equal(still.eddied(*at), still.turned(*at))
        found = np.stack([*still.moved(*at), still.change(*at)])
        np.testing.assert_allclose(found[:2], held[:2], rtol=0, atol=1e-14)
        np.testing.assert_allclose(found[2], held[2], rtol=1e-12, atol=0)


def test_the_map_of_the_tissue_folds_nowhere_where_it_changes_by_less_than_one(
    young_eye: Eye,
) -> None:
    """``Meander.change`` is how much the displacement changes from place to place, the
    greatest singular value of its derivative: it is held against differences over 20 nm,
    where nothing fades and where the displacement fades towards the nerve head. (Towards the
    zone it leaves the wobble of the contour out and is off by a few hundredths.)

    With 12 um it is below 1 everywhere, and the map is one-to-one: of a lattice
    of places 0.02 mm apart over 8 x 8 mm, which holds the avascular zone, no triangle of
    neighbours turns over, so that no two lines that do not cross come to cross. With 30 um
    it passes 1, and triangles do turn over."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    draws, half = np.random.default_rng(6), 1e-5
    x, y = np.vstack(
        [
            draws.uniform(-1.5, 1.5, (3000, 2)) + anat["disc"],
            draws.uniform(-9.0, 9.0, (10_000, 2)),
        ]
    ).T
    from_the_head = np.hypot(x - anat["disc"][0], y - anat["disc"][1]) - anat["disc_radius"]
    # not at the two circles at which the fading begins and ends, nor beside the zone
    smooth = (np.abs(from_the_head) > 1e-4) & (np.abs(from_the_head - 0.3) > 1e-4)
    x, y = (column[smooth & (np.hypot(x, y) > 1.0)] for column in (x, y))
    winds = meander_of(of_eye, anat)

    def displaced(at_x: np.ndarray, at_y: np.ndarray) -> np.ndarray:
        return np.stack(winds.moved(at_x, at_y)) - np.stack([at_x, at_y])

    by_x = (displaced(x + half, y) - displaced(x - half, y)) / (2.0 * half)
    by_y = (displaced(x, y + half) - displaced(x, y - half)) / (2.0 * half)
    of_places = np.linalg.norm(np.stack([by_x, by_y], axis=-1).transpose(1, 0, 2), 2, (1, 2))
    change = winds.change(x, y)
    assert change == pytest.approx(of_places, abs=1e-7) and 0.5 < change.max() < 0.9

    lattice = np.meshgrid(np.arange(-7.0, 1.0, 0.02), np.arange(-4.0, 4.0, 0.02))

    def turned_over(um: float) -> int:
        """How many triangles of neighbours of the lattice turn over by the map: a place
        with the one to its right and the one above it, and the two with the fourth corner."""
        winds = meander_of(of_eye, anat, meander_um=um)
        moved = winds.moved(*(at.ravel() for at in lattice))
        at = np.stack(moved).reshape(2, *lattice[0].shape)
        here, right, above, across = (
            at[:, :-1, :-1],
            at[:, :-1, 1:],
            at[:, 1:, :-1],
            at[:, 1:, 1:],
        )

        def area(one: np.ndarray, two: np.ndarray, three: np.ndarray) -> np.ndarray:
            (ax, ay), (bx, by) = two - one, three - one
            return ax * by - ay * bx

        areas = np.stack([area(here, right, above), area(across, above, right)])
        return int((areas <= 0.0).sum())

    assert turned_over(12.0) == 0 < turned_over(30.0)


# A vessel that is drawn by its corners: its type, its lumen (um) and the corners (mm).
Line = tuple[int, float, list[tuple[float, float]]]
Lines = dict[str, Line]


def by_corners(
    vessels: Lines, piece: float = 0.02
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Vessels that are drawn by their corners, in straight pieces of ``piece`` mm, as the
    columns of a node table that the rule of the ends reads, and the rows of every vessel
    from its beginning to its tip. A vessel whose first corner is a node of an earlier one of
    its type hangs on that node; any other begins with a root of its own, which is none of
    its rows."""
    x: list[float] = []
    y: list[float] = []
    parent: list[int] = []
    radius: list[float] = []
    vtype: list[int] = []
    rows: dict[str, np.ndarray] = {}

    def add(at: tuple[float, float], up: int, lumen: float, kind: int) -> int:
        for column, value in zip(
            (x, y, parent, radius, vtype), (*at, up, lumen / 2000, kind)
        ):
            column.append(value)
        return len(x) - 1

    for name, (kind, lumen, corners) in vessels.items():
        course = []
        for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
            parts = round(math.hypot(x1 - x0, y1 - y0) / piece)
            shares = [part / parts for part in range(1, parts + 1)]
            course += [(x0 + (x1 - x0) * s, y0 + (y1 - y0) * s) for s in shares]
        first = corners[0]
        there = [
            row
            for row in range(len(x))
            if vtype[row] == kind and math.hypot(x[row] - first[0], y[row] - first[1]) < 1e-9
        ]
        up = there[0] if there else add(first, -1, lumen, kind)
        own = []
        for at in course:
            up = add(at, up, lumen, kind)
            own.append(up)
        rows[name] = np.array(own)
    columns_of = {
        "x": np.array(x),
        "y": np.array(y),
        "parent": np.array(parent),
        "radius": np.array(radius),
        "vtype": np.array(vtype),
    }
    return columns_of, rows


# What goes of an end: vessels that are drawn by hand, how many mm of each stay where not the
# whole of it does, and how many ends go because they run into another vessel, turn round, or
# run beside another. An artery comes up and forks at (1, 0): a branch goes straight on from
# there, and a wide arm of 2.2 mm leaves to the side, so that the branch has an end of its
# own. Most vessels lie on a lattice of 0.02 mm, and no node lies at a distance on which a
# rule turns.
TO_THE_FORK: Lines = {
    "below": (ARTERY, 40.0, [(1.0, -2.0), (1.0, 0.0)]),
    "arm": (ARTERY, 40.0, [(1.0, 0.0), (3.0, -1.0)]),
}


def a_branch(*corners: tuple[float, float]) -> Lines:
    """The artery up to its fork, its arm, and a branch of 20 um from (1, 0) through the
    corners that are given."""
    return {**TO_THE_FORK, "branch": (ARTERY, 20.0, [(1.0, 0.0), *corners])}


def across(y: float, lumen: float) -> Line:
    """A vein that runs across, ``y`` mm above the fork."""
    return (VEIN, lumen, [(0.0, y), (3.0, y)])


def types_exchanged(vessels: Lines) -> Lines:
    """The same vessels, the arteries as veins and the veins as arteries."""
    return {
        name: (ARTERY + VEIN - kind, lumen, corners)
        for name, (kind, lumen, corners) in vessels.items()
    }


def beside_the_way_on(corner: tuple[float, float]) -> Lines:
    """The artery, which goes straight on from (1, 0), and a branch of 20 um that leaves it
    there and ends at a corner."""
    return {
        "below": TO_THE_FORK["below"],
        "goes on": (ARTERY, 40.0, [(1.0, 0.0), (1.0, 3.0)]),
        "branch": (ARTERY, 20.0, [(1.0, 0.0), corner]),
    }


def turned_from_the_way_on(degrees: float, long: float) -> tuple[float, float]:
    """The place ``long`` mm from (1, 0) in a direction that is turned by so many degrees
    from the way on of the artery."""
    turn = math.radians(degrees)
    return (1.0 + long * math.sin(turn), long * math.cos(turn))


STRAIGHT = a_branch((1.0, 1.0))
ENDS: dict[str, tuple[Lines, dict[str, float], tuple[int, int, int]]] = {
    "it runs into a wider vein": (
        {**STRAIGHT, "vein": across(1.05, 30.0)},
        {"branch": 0.92},
        (1, 0, 0),
    ),
    "it runs into a thinner vein": ({**STRAIGHT, "vein": across(1.05, 15.0)}, {}, (0, 0, 0)),
    "an artery runs into a vein as wide": (
        {**STRAIGHT, "vein": across(1.05, 20.0)},
        {"branch": 0.92},
        (1, 0, 0),
    ),
    "a vein runs into an artery as wide": (
        types_exchanged({**STRAIGHT, "other": across(1.05, 20.0)}),
        {},
        (0, 0, 0),
    ),
    "a vein runs into a wider artery": (
        types_exchanged({**STRAIGHT, "other": across(1.05, 30.0)}),
        {"branch": 0.92},
        (1, 0, 0),
    ),
    "its last 0.48 mm lie along a wider vein": (
        {**STRAIGHT, "vein": (VEIN, 30.0, [(1.1, 2.0), (1.1, 0.6)])},
        {"branch": 0.52},
        (1, 0, 0),
    ),
    "its last 0.78 mm lie along a wider vein": (
        {**STRAIGHT, "vein": (VEIN, 30.0, [(1.1, 2.0), (1.1, 0.3)])},
        {},
        (0, 0, 0),
    ),
    "it turns by a right angle 0.2 mm from its tip": (
        a_branch((1.0, 1.0), (1.2, 1.0)),
        {"branch": 0.98},
        (0, 1, 0),
    ),
    "it turns by 30 degrees 0.2 mm from its tip": (
        a_branch((1.0, 1.0), (1.1, 1.0 + 0.1 * math.sqrt(3.0))),
        {},
        (0, 0, 0),
    ),
    "it turns by a right angle 1 mm from its tip": (
        a_branch((1.0, 1.0), (2.0, 1.0)),
        {},
        (0, 0, 0),
    ),
    "it turns by a right angle 0.3 mm beyond its fork": (
        a_branch((1.0, 0.3), (1.3, 0.3)),
        {"branch": 0.28},
        (0, 1, 0),
    ),
    "it leaves its vessel square to it, 0.4 mm long": (
        beside_the_way_on((1.4, 0.0)),
        {},
        (0, 0, 0),
    ),
    "it leaves its vessel by 120 degrees, 1 mm long": (
        beside_the_way_on(turned_from_the_way_on(120.0, 1.0)),
        {},
        (0, 0, 0),
    ),
    "it leaves its vessel backwards, by 130 degrees, 1 mm long": (
        beside_the_way_on(turned_from_the_way_on(130.0, 1.0)),
        {"branch": 0.0},
        (0, 1, 0),
    ),
    "it leaves its vessel backwards, by 130 degrees, 0.3 mm long": (
        beside_the_way_on(turned_from_the_way_on(130.0, 0.3)),
        {"branch": 0.0},
        (0, 1, 0),
    ),
    "it leaves its vessel backwards and is 0.1 mm long": (
        beside_the_way_on(turned_from_the_way_on(130.0, 0.1)),
        {},
        (0, 0, 0),
    ),
    "it runs 0.1 mm beside a longer artery": (
        {**STRAIGHT, "longer": (ARTERY, 20.0, [(1.1, 0.1), (1.1, 3.0)])},
        {"branch": 0.0},
        (0, 0, 1),
    ),
    "it runs 0.2 mm beside a longer artery": (
        {**STRAIGHT, "longer": (ARTERY, 20.0, [(1.2, 0.1), (1.2, 3.0)])},
        {},
        (0, 0, 0),
    ),
    "less than 0.25 mm of it would stay": (
        {**a_branch((1.0, 0.3)), "vein": across(0.35, 30.0)},
        {"branch": 0.0},
        (1, 0, 0),
    ),
    "more than 0.25 mm of it stay": (
        {**a_branch((1.0, 0.4)), "vein": across(0.45, 30.0)},
        {"branch": 0.32},
        (1, 0, 0),
    ),
    "both arms of its fork go, and then its own end": (
        {
            **STRAIGHT,
            "to the left": (ARTERY, 20.0, [(1.0, 1.0), (0.88, 1.16)]),
            "to the right": (ARTERY, 20.0, [(1.0, 1.0), (1.12, 1.16)]),
            "vein": across(1.09, 30.0),
        },
        {"to the left": 0.0, "to the right": 0.0, "branch": 0.96},
        (3, 0, 0),
    ),
}
REASONS = ("met", "turned", "beside")
# The four numbers of the rule of the ends, in the order of its arguments, and the reason
# for which an end goes by each.
ENDS_GO_BY = {
    name: UNDER_SIDE_TREES[f"side_tree_end_{name}"]
    for name in ("apart", "turn_deg", "leave_deg", "twin")
}
WHY = dict(apart="met", turn_deg="turned", leave_deg="turned", twin="beside")


@pytest.mark.parametrize("why", list(ENDS))
def test_an_end_of_a_kept_vessel_goes_where_it_meets_turns_or_runs_beside(why: str) -> None:
    """What goes of the ends of vessels that are drawn by hand, in mm. An end that runs into
    a vessel of the other type nearer than 0.12 mm goes as far as it is that near, where the
    other is the wider, and of two as wide the artery's goes; one that lies along the other
    for more than 0.55 mm stays. An end that turns by more than 48 degrees within its last
    0.55 mm, against its own direction 0.32 mm farther up or at its beginning, goes up to the
    turn. How it leaves its vessel is no turn: one that leaves square to it stays, and one
    that leaves by more than 125 degrees from the way on of that vessel goes whole, if it is
    longer than 0.12 mm. One that runs nearer than 0.13 mm beside another vessel of its type
    over a good part of its length goes whole, the first 0.22 mm from its fork not counted.
    An end of which less than 0.25 mm would stay goes whole. And the ends that are left are
    looked at again: where both arms of a fork have gone, the vessel that bore them has an end
    of its own.

    With 0 in the place of a number no end goes by it. The vessels in any other order of
    their rows lose the same rows, and what the rule is given stays as it was."""
    vessels, left, counts = ENDS[why]
    given, rows = by_corners(vessels)
    before = {name: column.copy() for name, column in given.items()}
    every = np.ones(len(given["x"]), dtype=bool)
    stays, went = wiring.shortened(**given, kept=every, **ENDS_GO_BY)
    assert went == dict(zip(REASONS, counts))
    for name in vessels:
        of_it = stays[rows[name]]
        # what stays of a vessel is its beginning
        assert not (np.diff(of_it.astype(int)) > 0).any(), name
        mm = 0.02 * of_it.sum() if name in left else 0.0
        assert mm == pytest.approx(left.get(name, 0.0), abs=1e-9), name
        assert of_it.all() == (name not in left), name
    assert every.all() and stays[given["parent"] < 0].all()
    for name, column in before.items():
        assert np.array_equal(given[name], column), name

    for reason, count in zip(REASONS, counts):
        none = {number: 0.0 for number in ENDS_GO_BY if WHY[number] == reason}
        without, less = wiring.shortened(**given, kept=every, **{**ENDS_GO_BY, **none})
        assert less[reason] == 0 and (without.all() or not count)
    if counts[1]:
        # each of the two numbers by which an end has turned takes its own ends
        backwards = "backwards" in why
        for number, takes in (("turn_deg", not backwards), ("leave_deg", backwards)):
            stay, _ = wiring.shortened(**given, kept=every, **{**ENDS_GO_BY, number: 0.0})
            assert stay.all() == takes, number

    order = np.random.default_rng(4).permutation(len(every))
    moved_to = np.argsort(order)
    moved = {name: column[order] for name, column in given.items()}
    above = moved["parent"]
    moved["parent"] = np.where(above >= 0, moved_to[np.maximum(above, 0)], -1)
    again, counted_again = wiring.shortened(**moved, kept=every, **ENDS_GO_BY)
    assert np.array_equal(again, stays[order]) and counted_again == went


def test_a_vessel_keeps_its_lumen_where_a_branch_was_taken_away() -> None:
    """A vessel is narrower beyond a branch by what it gave to it. Where that branch is not
    drawn, because it went with an end, the vessel goes on with the lumen that it had and
    thins by 12 um per mm until it has that of its row: 50 um before the branch and 30 beyond
    it make 46, 42, 38, 34, 30 and 30 at every third of a mm. Where another branch leaves on
    the way, one that is drawn, the vessel is narrower beyond it by the share by which its row
    is, here from 24 to 18 um; and the branch has the lumen of its own row. Of two vessels
    that go on from the place the wider carries the lumen on, of two as wide the one farther
    to the right. A row that hangs on a root, a row that is not kept and a vessel from which
    nothing was taken keep their lumens, and so do all with 0 in the place of the number. The
    rows may stand in any order, and what the rule is given stays as it was."""
    third = 1.0 / 3.0
    given, rows = by_corners(
        {
            "before": (ARTERY, 50.0, [(0.0, 0.0), (1.0, 0.0)]),
            "beyond": (ARTERY, 30.0, [(1.0, 0.0), (3.0, 0.0)]),
            "went": (ARTERY, 40.0, [(1.0, 0.0), (1.0, 1.0)]),
            "leaves": (ARTERY, 20.0, [(2.0, 0.0), (2.0, -1.0)]),
            "a vein": (VEIN, 50.0, [(0.0, 5.0), (1.0, 5.0)]),
            "to the left": (VEIN, 30.0, [(1.0, 5.0), (0.5, 6.0)]),
            "to the right": (VEIN, 30.0, [(1.0, 5.0), (1.5, 6.0)]),
            "went as well": (VEIN, 40.0, [(1.0, 5.0), (2.0, 5.0)]),
        },
        piece=third,
    )
    given["radius"][rows["beyond"][3:]] = 0.0125
    gone = np.zeros(len(given["x"]), dtype=bool)
    gone[np.r_[rows["went"], rows["went as well"]]] = True
    x, y, parent, radius, _ = given.values()
    before = [column.copy() for column in (x, y, parent, radius, gone)]

    def lumens(um_per_mm: float, order: np.ndarray) -> np.ndarray:
        moved_to = np.argsort(order)
        up = np.where(parent[order] >= 0, moved_to[np.maximum(parent[order], 0)], -1)
        lost = gone[order]
        held = wiring.without_steps(
            x[order], y[order], up, radius[order], ~lost, lost, um_per_mm
        )
        return 2000.0 * held[moved_to]

    in_order = np.arange(len(x))
    expected = 2000.0 * radius
    expected[rows["beyond"]] = [46.0, 42.0, 38.0, 38.0 * 25 / 30 - 4.0, 25.0, 25.0]
    long = 0.5 * math.sqrt(5.0) / len(rows["to the right"])
    carried = 50.0 - 12.0 * long * (1 + np.arange(len(rows["to the right"])))
    expected[rows["to the right"]] = np.maximum(carried, 30.0)
    assert len(carried) == 3 and carried[-1] > 30.0
    shuffled = np.random.default_rng(3).permutation(len(x))
    for order in (in_order, in_order[::-1], shuffled):
        assert lumens(12.0, order) == pytest.approx(expected, rel=1e-12)
        assert np.array_equal(lumens(0.0, order), 2000.0 * radius)
    nothing = np.zeros(len(x), dtype=bool)
    held = wiring.without_steps(x, y, parent, radius, ~nothing, nothing, 12.0)
    assert np.array_equal(held, radius)
    for column, then in zip((x, y, parent, radius, gone), before):
        assert np.array_equal(column, then)


def test_a_kept_vessel_thins_towards_its_ends() -> None:
    """A kept row has at most the lumen that is given for an end and so much more for every
    mm of its way on, by the longest way along the kept vessels: with 20 um at an end and 10
    um per mm a row 1.5 mm before the farthest end has 35 um at the most, where the vessel
    forks into an arm of 1 mm and one of 0.5 mm. A row that is thinner already stays as it
    is. A root keeps its lumen, and so does a row that is not kept, whose way does not count
    for the kept row on which it hangs."""
    given, rows = by_corners(
        {
            "stem": (ARTERY, 60.0, [(0.0, 0.0), (1.0, 0.0)]),
            "long arm": (ARTERY, 60.0, [(1.0, 0.0), (1.0, 1.0)]),
            "short arm": (ARTERY, 60.0, [(1.0, 0.0), (1.0, -0.5)]),
            "not kept": (ARTERY, 60.0, [(1.0, -0.5), (1.0, -4.5)]),
        },
        piece=0.5,
    )
    given["radius"][rows["long arm"][0]] = 0.011
    kept = np.ones(len(given["x"]), dtype=bool)
    kept[rows["not kept"]] = False
    x, y, parent, radius, _ = given.values()
    before = radius.copy()
    lumen = 2000.0 * wiring.tapered(x, y, parent, radius, kept, 20.0, 10.0)
    assert lumen[rows["stem"]] == pytest.approx([35.0, 30.0], rel=1e-14)
    assert lumen[rows["long arm"]] == pytest.approx([22.0, 20.0], rel=1e-14)
    assert lumen[rows["short arm"]] == pytest.approx([20.0], rel=1e-14)
    assert lumen[rows["not kept"]] == pytest.approx([60.0] * 8, rel=1e-14)
    assert lumen[parent < 0] == pytest.approx([60.0], rel=1e-14)
    assert np.array_equal(radius, before)


def test_a_kept_row_is_no_wider_than_its_bound_and_than_the_row_before_it() -> None:
    """A kept row that has a parent has at most the lumen that is given for its place, and is
    no wider than the row before it where that has a parent: a vessel that has become thin at
    one place does not become wide again beyond it. A root keeps its lumen, a row that hangs
    on a root is held to its own bound alone, and a row that is not kept stays as it is. The
    rows may stand in any order."""
    # an artery of five rows with a side branch that is not kept, and a vein of two rows;
    # the bound in the middle of the artery is 10 um, and beyond it there is none
    parent = np.array([-1, 0, 1, 2, 3, 2, -1, 6])
    lumen = np.array([80.0, 40.0, 36.0, 32.0, 6.0, 24.0, 60.0, 60.0])
    most = np.array([1.0, np.inf, 10.0, 26.0, np.inf, 5.0, 1.0, 58.0])
    kept = np.array([True, True, True, True, True, False, True, True])
    expected = np.array([80.0, 40.0, 10.0, 10.0, 6.0, 24.0, 60.0, 58.0])
    for order in (np.arange(8), np.arange(8)[::-1], np.array([4, 7, 2, 0, 5, 3, 6, 1])):
        moved_to = np.argsort(order)
        up = np.where(parent[order] >= 0, moved_to[np.maximum(parent[order], 0)], -1)
        given = lumen[order] / 2000.0, kept[order], most[order] / 2000.0
        before = [column.copy() for column in given]
        assert 2000.0 * wiring.narrowed(up, *given) == pytest.approx(expected[order])
        assert all(np.array_equal(one, other) for one, other in zip(given, before))
    no_root_wider = wiring.narrowed(parent[:2], np.array([np.nan, 0.03]), kept[:2], most[:2])
    assert np.isnan(no_root_wider[0]) and no_root_wider[1] == 0.03


def test_a_drawn_vessel_is_thin_at_the_avascular_zone(layers: Layers) -> None:
    """The hand-made tree, laid so that its artery runs through the avascular zone: its
    trunk ends 1.1 mm nasal of the fovea, the next segment inside the zone and the last 0.9
    mm temporal of the fovea. With 10 um at the contour of the zone and 40 um more for every
    mm from it, the trunk of 80 um has what its distance from the contour allows, the second
    row 10 um, and the last, whose own 24 um are allowed at its place, no more than the row
    before it. The bound is one of the lumen in an eye of average calibre, so that of a vein
    of this eye, whose veins are half as wide, is half as large. The places, the stems and
    everything else of the table stay; and a vessel that is thin enough stays as it is."""
    nodes, row = by_hand(TREE)
    nodes["x"] = 2.1 - (nodes["x"] - CORNER[0])
    nodes["y"] = nodes["y"] - CORNER[1]
    under = {**BY_HAND, **NOTHING_MORE}
    held = {**under, "side_tree_zone_um": 10.0, "side_tree_zone_rise_um": 40.0}
    as_wide = wiring.drawn_with_side_trees(nodes, layers, under)
    thin = wiring.drawn_with_side_trees(nodes, layers, held)
    lumen = dict(zip(thin["segment"], 2000.0 * thin["radius"]))
    nasal, temporal = layers.zone_radius(np.array([0.0, np.pi]))
    assert 0.1 < nasal < 0.9 and 0.1 < temporal < 0.9
    assert lumen[row["trunk"]] == pytest.approx(10.0 + 40.0 * (1.1 - nasal), rel=1e-12)
    assert lumen[row["trunk"]] < 80.0 and 24.0 < 10.0 + 40.0 * (0.9 - temporal)
    assert lumen[row["on"]] == lumen[row["end"]] == pytest.approx(10.0, rel=1e-12)
    beside = math.hypot(1.1, 1.0) - layers.zone_radius(np.array([math.atan2(-1.0, 1.1)]))[0]
    assert lumen[row["v1"]] == pytest.approx(0.5 * (10.0 + 40.0 * beside), rel=1e-12)
    assert lumen[row["v1"]] < 0.5 * 80.0 and math.isclose(lumen[row["root"]], 80.0)
    record = thin.attrs["drawn"]
    assert record["rows_thinner_towards_the_zone"] == 4
    assert record["rows_thinner_towards_an_end"] == 0
    assert as_wide.attrs["drawn"]["rows_thinner_towards_the_zone"] == 0
    for name in set(DRAWN_COLUMNS) - {"radius"}:
        assert np.array_equal(thin[name], as_wide[name]), name


def test_the_main_stem_at_the_end_of_a_kept_vessel_begins_with_its_lumen(
    layers: Layers,
) -> None:
    """With the numbers that do nothing more, the drawn table of the hand-made tree is that
    of kept segments and stems, but for the record. With a stem that thins by 64 um per mm
    from the end of a kept vessel, two stems of the tree begin with the lumen of that end:
    the arterial one that is added at the end of the kept artery, which forks, and the venous
    one. Along each the widest row that hangs there goes on, over the fork in the wider of
    the two arms, and has the lumen of the end less 64 um for every mm of its way, until the
    lumen of its blood is the wider. The other arm keeps its lumens, and so do the stems that
    leave a kept vessel which goes on.

    A stem of the vein is held to lumens as they are drawn: its end has 40 um, half of what
    it would have in an eye of average calibre."""
    tree = {
        **TREE,
        "s1": ("end", 3.0, 1 / 16, 1.0, 16.0, ARTERY, 30),
        "s2": ("s1", 3.0 + 1 / 16, 1 / 16, 0.75, 14.0, ARTERY, -1),
        "s3": ("s1", 3.0 - 1 / 32, 1 / 16, 0.25, 10.0, ARTERY, 31),
        "s4": ("s2", 3.0 + 1 / 8, 1 / 16, 0.75, 14.0, ARTERY, 32),
    }
    nodes, row = by_hand(tree)
    before = nodes.copy(deep=True)
    plain = wiring.drawn_table(nodes, layers, {**BY_HAND, "keep_um": (23.5, 23.5)})
    under = {**BY_HAND, **NOTHING_MORE, "stems": 1}
    same = wiring.drawn_with_side_trees(nodes, layers, under)
    for name in DRAWN_COLUMNS:
        assert same[name].to_numpy() == pytest.approx(plain[name].to_numpy(), rel=1e-14), name
    record = dict(same.attrs["drawn"])
    assert list(record) == RECORD_UNDER_SIDE_TREES
    assert record.pop("rule") == "stems with side trees"
    still = {"farthest_mm": 0.0, "eddies": 0, "greatest_change": 0.0}
    assert record.pop("meander") == still
    assert record.pop("ends_that_went") == dict.fromkeys(REASONS, 0)
    for name in RECORD_UNDER_SIDE_TREES[-5:]:
        assert record.pop(name) == 0, name
    assert {"rule": "stems", **record} == plain.attrs["drawn"]

    eased = wiring.drawn_with_side_trees(
        nodes, layers, {**under, "side_tree_stem_taper_um": 64.0}
    )
    pd.testing.assert_frame_equal(nodes, before, check_exact=True)
    for name in set(DRAWN_COLUMNS) - {"radius"}:
        assert eased[name].to_numpy().tobytes() == same[name].to_numpy().tobytes(), name
    lumen, by_blood = 2000.0 * eased["radius"], 2000.0 * same["radius"]
    segment, along = columns(eased, "segment", "along")
    main = {"s1": 24.0, "s2": 24.0, "w1": 40.0, "w2": 40.0}
    moved = np.zeros(len(eased), dtype=bool)
    for name, at_the_end in main.items():
        of_it = segment == row[name]
        moved |= of_it
        assert of_it.sum() in (1, 2), name
        assert lumen[of_it].tolist() == pytest.approx(
            (at_the_end - 64.0 * along[of_it]).tolist(), rel=1e-13
        ), name
    assert moved.sum() == eased.attrs["drawn"]["rows_of_stems_made_wider"] == 7
    assert (lumen > by_blood)[moved].all() and (lumen == by_blood)[~moved].all()
    assert row["s3"] in set(segment[~moved]) and row["a1"] in set(segment[~moved])

    # a stem that thins faster: after the first row the lumen of its blood is the wider
    fast = wiring.drawn_with_side_trees(
        nodes, layers, {**under, "side_tree_stem_taper_um": 256.0}
    )
    first = (segment == row["s1"]) & (along == 1 / 32)
    assert 2000.0 * fast["radius"][first].iloc[0] == pytest.approx(24.0 - 8.0, rel=1e-13)
    rest = np.isin(segment, [row["s1"], row["s2"]]) & ~first
    assert (fast["radius"] == same["radius"])[rest].all()


def test_the_lumen_of_a_stem_follows_vessels_that_are_not_thinned_yet(layers: Layers) -> None:
    """The law of lumen against flow, by which a stem thins with its blood, is read from the
    lumens that the first step gives, and not from those of vessels that are thinned towards
    their ends. Here a kept twig of 28 um carries less than a vessel of 16 um that leaves the
    root, so by the law that vessel has 28 um; and it has them where every kept vessel is
    held to 20."""
    tree: dict[str, Row] = {
        "root": (None, 0.0, 0.0, 4.0, 40.0, ARTERY, 1),
        "kept": ("root", 1.0, 0.0, 2.0, 24.0, ARTERY, 2),
        "wide": ("kept", 2.0, 0.0, 0.75, 28.0, ARTERY, 3),
        "from_root": ("root", 0.0, 1 / 16, 1.0, 16.0, ARTERY, 5),
    }
    nodes, row = by_hand(tree)
    held = {**BY_HAND, **NOTHING_MORE, "side_tree_taper_um": (20.0, 0.0)}
    drawn = wiring.drawn_with_side_trees(nodes, layers, held)
    lumen = dict(zip(drawn["segment"], 2000.0 * drawn["radius"]))
    assert [lumen[row[name]] for name in ("kept", "wide")] == pytest.approx([20.0, 20.0])
    assert drawn["role"].tolist() == [KEPT, KEPT, KEPT, STEM, STEM]
    assert lumen[row["from_root"]] == pytest.approx(28.0, rel=1e-13)


def ends_by_the_text(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    radius: list[float],
    vtype: np.ndarray,
    kept: list[bool],
    p: dict[str, Any],
) -> tuple[list[bool], dict[str, int]]:
    """Which kept rows of a node table stay when ends go, by the rule as its text has it, one
    end after the other, and how many ends went for each reason."""
    apart, turn, leave, twin = (p[f"side_tree_end_{name}"] for name in ENDS_GO_BY)
    kept = list(kept)
    counts = dict.fromkeys(REASONS, 0)
    for _ in range(8):
        drawn = [row for row in range(len(x)) if kept[row] and parent[row] >= 0]
        children = [0] * len(x)
        for row in drawn:
            children[parent[row]] += 1
        # the axes of either type as points at most 10 um apart
        points: dict[int, list[tuple[float, float]]] = {ARTERY: [], VEIN: []}
        owner: dict[int, list[int]] = {ARTERY: [], VEIN: []}
        for row in drawn:
            up, kind = parent[row], int(vtype[row])
            parts = max(1, math.ceil(math.hypot(x[row] - x[up], y[row] - y[up]) / 0.010))
            for part in range(parts):
                share = part / parts
                points[kind].append(
                    (x[row] + share * (x[up] - x[row]), y[row] + share * (y[up] - y[row]))
                )
                owner[kind].append(row)
        near_to = {kind: cKDTree(np.array(points[kind])) for kind in (ARTERY, VEIN)}
        goes: list[list[int]] = []
        for tip in drawn:
            if children[tip]:
                continue
            # the way up from the tip, and the fork at which the end begins
            way, long, fork, row = [tip], [0.0], None, tip
            while long[-1] < 1.6 and parent[row] >= 0:
                up = int(parent[row])
                long.append(long[-1] + math.hypot(x[row] - x[up], y[row] - y[up]))
                way.append(up)
                if fork is None and children[up] > 1:
                    fork = len(way) - 1
                row = up
            end = len(way) - 1 if fork is None else fork
            course = [(float(x[row]), float(y[row])) for row in way]
            kind, other = int(vtype[tip]), ARTERY + VEIN - int(vtype[tip])

            def heading(at: float, half: float) -> float:
                """The direction towards the tip about a place of the way."""
                at_x, at_y = zip(*course)
                one, two = (
                    (np.interp(where, long, at_x), np.interp(where, long, at_y))
                    for where in (at - half, at + half)
                )
                return math.atan2(one[1] - two[1], one[0] - two[0])

            went, why = 0, ""
            if apart > 0:
                away = near_to[other].query(course[:end])[0]
                near = 0
                while near < end and away[near] < apart:
                    near += 1
                at_the_tip = near_to[other].query_ball_point(course[0], away[0] * (1 + 1e-12))
                widest = max(radius[owner[other][point]] for point in at_the_tip)
                thinner = radius[tip] < widest or (radius[tip] == widest and kind == ARTERY)
                if near and long[near] < 0.55 and thinner:
                    went, why = near, "met"
            if long[end] > 0.12 and long[-1] > 0.45:

                def apart_by(one: float, two: float) -> float:
                    """The degrees between two directions."""
                    off = abs(one - two) % (2 * math.pi)
                    return math.degrees(min(off, 2 * math.pi - off))

                up_to = 0
                places = np.arange(0.03, min(0.55, long[end] - 0.14), 0.02)
                turned = [
                    apart_by(
                        heading(at, 0.03), heading(min(at + 0.32, long[end] - 0.06), 0.06)
                    )
                    for at in places
                ]
                in_a_turn = [k for k, by in enumerate(turned) if by > turn > 0]
                if in_a_turn:
                    last = in_a_turn[-1]
                    while last + 1 < len(places) and turned[last + 1] > turn / 2:
                        last += 1
                    up_to = min(sum(one < places[last] for one in long), end)
                if leave > 0 and fork is not None:
                    begins = heading(
                        max(long[end] - 0.09, long[end] / 2), min(0.05, 0.4 * long[end])
                    )
                    on = heading(min(long[end] + 0.12, long[-1] - 0.05), 0.08)
                    if apart_by(begins, on) > leave:
                        up_to = end
                if up_to > went:
                    went, why = up_to, "turned"
            if twin > 0 and long[end] > 0.5:
                own, along = set(way[:end]), 0.0
                for k in range(end):
                    others = near_to[kind].query_ball_point(course[k], twin)
                    beside = any(owner[kind][point] not in own for point in others)
                    if beside and math.dist(course[k], course[end]) > 0.22:
                        along += long[k + 1] - long[k]
                if along > 0.25 and along > 0.45 * max(long[end] - 0.22, 0.1):
                    went, why = end, "beside"
            if went:
                if fork is not None and long[end] - long[went] < 0.25:
                    went = end
                goes.append(way[:went])
                counts[why] += 1
        if not goes:
            break
        for rows in goes:
            for row in rows:
                kept[row] = False
    return kept, counts


def way_along(*points: tuple[float, float], step: float = 0.02) -> np.ndarray:
    """Places (n x 2, mm) on the way over the points, straight between them, about ``step``
    apart; the first point is left out, so that a way can hang on a row that stands there."""
    made = []
    for begin, end in zip(np.array(points[:-1], float), np.array(points[1:], float)):
        many = max(int(round(np.hypot(*(end - begin)) / step)), 1)
        made.append(begin + (end - begin) * np.arange(1, many + 1)[:, None] / many)
    return np.concatenate(made)


class Vessels:
    """Vessels that are drawn by hand, for the ironing of their courses: each a root or the
    row of another vessel on which it hangs, a way, a lumen in um and a type."""

    def __init__(self) -> None:
        self.place, self.parent = np.zeros((0, 2)), np.zeros(0, np.int64)
        self.lumen, self.vtype = np.zeros(0), np.zeros(0, np.int64)

    def add(
        self, *points: tuple[float, float], lumen: float, on: int = -1, vtype: int = VEIN
    ) -> np.ndarray:
        """The rows of a new vessel over ``points``, which begins at the first of them: at a
        root of its own, or at the row ``on``, which stands there."""
        way = way_along(*points)
        first = len(self.place)
        if on < 0:
            way = np.concatenate([[points[0]], way])
        else:
            assert tuple(self.place[on]) == pytest.approx(points[0], abs=1e-12)
        rows = first + np.arange(len(way))
        self.place = np.concatenate([self.place, way])
        self.parent = np.concatenate([self.parent, np.r_[on, rows[:-1]]])
        self.lumen = np.concatenate([self.lumen, np.full(len(way), float(lumen))])
        self.vtype = np.concatenate([self.vtype, np.full(len(way), vtype)])
        return rows

    def ironed(self, bend: float = 0.12, widest: float = 32.0, zone: float = 0.0) -> Any:
        """The places of the rows when the courses are ironed, the roots staying, with an
        avascular zone of the radius ``zone`` (mm) about the origin."""
        to = wiring.ironed(
            *self.place.T,
            self.parent,
            self.lumen / 2000.0,
            self.vtype,
            self.parent < 0,
            bend,
            widest,
            lambda x, y: np.hypot(x, y) - zone,
        )
        return np.column_stack(to)

    def crossings(self, place: np.ndarray) -> int:
        """How many pairs of segments of one type cross with the rows at these places."""
        hangs = np.flatnonzero(self.parent >= 0)
        table = pd.DataFrame({"x": place[:, 0], "y": place[:, 1]})
        pieces = pd.DataFrame({"a": hangs, "b": self.parent[hangs]})
        of_kinds = [np.flatnonzero(self.vtype[hangs] == kind) for kind in (ARTERY, VEIN)]
        return sum(pieces_that_cross(table, pieces, rows) for rows in of_kinds if len(rows))


def test_a_zigzag_of_a_thin_vessel_keeps_the_share_of_its_height_that_the_text_gives() -> (
    None
):
    """A thin vessel that swings by 1 um about a straight line keeps 1 / (1 + (2 pi x 0.12 /
    w)^4) of its height for the wavelength w (mm) when its course is ironed with a bending
    length of 0.12 mm: 0.6 % of it over 0.21 mm, 29 % over 0.6 mm, 87 % over 1.2 mm. One that is
    wider than the lumen up to which courses are ironed keeps its places, and so does every
    vessel with a bending length of 0. A straight vessel stays straight."""
    x = 0.01 * np.arange(1001)
    parent = np.arange(1001) - 1
    middle = slice(300, 700)

    def ironed(y: np.ndarray, lumen: float, bend: float) -> np.ndarray:
        """The heights of a vessel along x with these heights, when it is ironed."""
        full = np.full(1001, lumen / 2000.0)
        to = wiring.ironed(
            x, y, parent, full, np.full(1001, VEIN), parent < 0, bend, 32.0, np.hypot
        )
        assert np.abs(to[0] - x).max() < 1e-5
        return to[1]

    for wave in (0.21, 0.6, 1.2):
        y = 1e-3 * np.sin(2.0 * np.pi * x / wave)
        keeps = 1.0 / (1.0 + (2.0 * np.pi * 0.12 / wave) ** 4)
        assert np.ptp(ironed(y, 20.0, 0.12)[middle]) == pytest.approx(
            keeps * np.ptp(y[middle]), rel=0.02
        )
        assert np.array_equal(ironed(y, 33.0, 0.12), y)
        assert np.array_equal(ironed(y, 20.0, 0.0), y)
    assert np.abs(ironed(np.zeros(1001), 20.0, 0.12)).max() < 1e-12


def test_a_wide_vessel_keeps_its_course_whatever_hangs_on_it() -> None:
    """Thin branches leave a wide vessel at a right angle and turn after 40 um, one to each
    side, and beyond them the vessel goes on as a thin one that turns there. All three are
    ironed, and hang on the rows of the wide one, which stay to the last bit: also where that
    goes up a stair. Were a row of it free, a branch would draw it aside, by 20 um here."""
    for bent in (False, True):
        way = [(-1.0, 0.0), (0.0, 0.0), (0.0, 0.1), (0.1, 0.1)] if bent else [(-1.0, 0.0)]
        vessel = Vessels()
        wide = vessel.add(*way, (1.0, way[-1][1]), lumen=48.0)
        branches = []
        for x, side in ((-0.5, -1.0), (0.5, 1.0)):
            foot = int(wide[np.argmin(np.abs(vessel.place[wide, 0] - x))])
            from_x, from_y = vessel.place[foot]
            corner = (from_x, from_y + 0.04 * side)
            branches.append(
                vessel.add(
                    (from_x, from_y), corner, (from_x + 0.4, corner[1]), lumen=20.0, on=foot
                )
            )
        end = vessel.place[wide[-1]]
        beyond = [
            (end[0], end[1]),
            (end[0] + 0.05, end[1] + 0.05),
            (end[0] + 0.05, end[1] + 0.6),
        ]
        branches.append(vessel.add(*beyond, lumen=31.0, on=int(wide[-1])))

        place = vessel.ironed()

        assert np.array_equal(place[wide], vessel.place[wide])
        for rows in branches:
            assert np.hypot(*(place[rows] - vessel.place[rows]).T).max() > 0.005
        # the same vessels with no lumen up to which they stay: the wide one is drawn aside
        free = vessel.ironed(widest=100.0)
        assert np.hypot(*(free[wide] - vessel.place[wide]).T).max() > 0.005


def test_a_course_is_ironed_on_the_main_way_and_a_side_branch_hangs_on_it_by_a_hinge() -> (
    None
):
    """At a fork the course goes on in the widest child, and in the straightest of those alike.
    So where a thin branch leaves a straight vessel at a right angle nothing moves, and nothing
    where the two that leave are alike; and where the wide vessel turns by a right angle
    and a thin one goes straight on, the corner of the wide one becomes an arc, whose turn over
    60 um before and after the fork is less than half of that, and the foot of the thin one goes
    with it. A root stays."""
    for other in (10.0, 20.0):
        straight = Vessels()
        trunk = straight.add((0.0, 0.0), (1.0, 0.0), lumen=20.0)
        straight.add((1.0, 0.0), (1.0, 0.8), lumen=other, on=int(trunk[-1]))
        straight.add((1.0, 0.0), (2.0, 0.0), lumen=20.0, on=int(trunk[-1]))
        assert np.abs(straight.ironed() - straight.place).max() < 1e-12

    turning = Vessels()
    trunk = turning.add((0.0, 0.0), (1.0, 0.0), lumen=24.0)
    main = turning.add((1.0, 0.0), (1.0, 1.0), lumen=20.0, on=int(trunk[-1]))
    turning.add((1.0, 0.0), (1.8, 0.0), lumen=10.0, on=int(trunk[-1]))
    place = turning.ironed()
    assert np.array_equal(place[0], turning.place[0])
    fork = int(trunk[-1])
    before, after = place[fork] - place[trunk[-4]], place[main[2]] - place[fork]
    turn = math.degrees(
        abs(math.atan2(after[1], after[0]) - math.atan2(before[1], before[0]))
    )
    assert turn < 45.0
    assert 0.02 < np.hypot(*(place[fork] - turning.place[fork])) < 0.08


def test_ironing_brings_no_two_vessels_of_one_type_to_cross() -> None:
    """A wide vein with a peak and a thin one that goes over the peak close to it: ironed alone
    the thin one would lie lower than the peak and cross the wide one, twice. It does not:
    there its rows fall back to where they lay, and those some way off are ironed as they are
    without the wide vein. An artery may cross it, and is ironed as if it were alone."""
    over = [(-1.0, 0.03), (-0.2, 0.03), (0.0, 0.24), (0.2, 0.03), (1.0, 0.03)]
    peak = [(-1.0, 0.0), (-0.19, 0.0), (0.0, 0.2), (0.19, 0.0), (1.0, 0.0)]
    alone = Vessels()
    thin = alone.add(*over, lumen=20.0)
    by_itself = alone.ironed()
    for vtype, crossings in ((VEIN, 0), (ARTERY, None)):
        both = Vessels()
        rows = both.add(*over, lumen=20.0, vtype=vtype)
        both.add(*peak, lumen=40.0)
        assert both.crossings(both.place) == 0 and np.array_equal(rows, thin)
        place = both.ironed()
        if vtype == ARTERY:
            assert place[rows] == pytest.approx(by_itself, rel=0, abs=1e-12)
            as_a_vein = Vessels()
            as_a_vein.add(*over, lumen=20.0)
            as_a_vein.add(*peak, lumen=40.0)
            assert as_a_vein.crossings(place) == 2
            continue
        assert both.crossings(place) == crossings
        top = rows[int(np.argmax(both.place[rows, 1]))]
        assert np.array_equal(place[top], both.place[top])
        far = np.abs(both.place[rows, 0]) > 0.6
        assert place[rows][far] == pytest.approx(by_itself[far], rel=0, abs=1e-12)
        moved = np.hypot(*(place[rows] - both.place[rows]).T)
        assert moved.max() > 0.01


def test_ironing_brings_no_row_into_the_avascular_zone() -> None:
    """A thin vessel that turns by a right angle just outside the avascular zone would cut the
    corner through the zone when it is ironed. Its rows there fall back, so that none lies
    inside that lay outside; one that lay inside is not held."""
    around = Vessels()
    rows = around.add((0.3, -1.0), (0.3, 0.3), (-1.0, 0.3), lumen=20.0)
    zone = 0.4
    outside = np.hypot(*around.place.T) >= zone
    assert outside[rows].sum() > 60 and (~outside).any()
    assert (np.hypot(*around.ironed().T)[outside] < zone).any()
    held = around.ironed(zone=zone)
    assert (np.hypot(*held.T)[outside] >= zone).all()
    assert np.hypot(*(held - around.place).T).max() > 0.01


def ironed_by_the_text(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    radius: list[float],
    vtype: np.ndarray,
    stays: np.ndarray,
    bend: float,
    widest: float,
    zone: Callable[[np.ndarray, np.ndarray], np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    """The places of the rows of a node table with the courses of its vessels ironed,
    as the text of ``wiring.ironed`` has it, one row at a time: the equations by which the
    places make the sum the least, solved with the rows that stay, those at the ends of wide
    segments among them, moved to the other side; and the rows that fall back, looked for
    among all pairs of segments of one type."""
    if not bend:
        return x, y
    count, up = len(parent), parent.tolist()
    children: dict[int, list[int]] = {}
    for row, above in enumerate(up):
        if above >= 0:
            children.setdefault(above, []).append(row)
    at = (x + 1j * y).tolist()
    long = [
        max(abs(at[row] - at[up[row]]), 1e-6) if up[row] >= 0 else 0.0 for row in range(count)
    ]
    on, off, much = [], [], []

    def term(rows: list[int], shares: list[float], weight: float) -> None:
        """The square of a sum of shares of places, times a weight, in the equations."""
        for one, share in zip(rows, shares):
            for other, share_of_other in zip(rows, shares):
                on.append(one), off.append(other)
                much.append(weight * share * share_of_other)

    holds = [0.0] * count
    for row, above in enumerate(up):
        if above >= 0:
            holds[row] += long[row] / 2.0
            holds[above] += long[row] / 2.0
    main_of = {}
    for row, above in enumerate(up):
        if above < 0 or row not in children:
            continue
        way = (at[row] - at[above]) / long[row]

        def width_and_straightness(child: int) -> tuple[float, float]:
            on_from_here = (at[child] - at[row]) / long[child]
            return radius[child], (on_from_here * way.conjugate()).real

        main_of[row] = max(children[row], key=width_and_straightness)
    stays = stays.copy()
    for row, above in enumerate(up):
        if above >= 0 and 2000.0 * radius[row] > widest:
            stays[[row, above]] = True
    for row, main in main_of.items():
        if 2000.0 * max(radius[row], radius[main]) <= widest:
            a, b = 1.0 / long[row], 1.0 / long[main]
            mean = (long[row] + long[main]) / 2.0
            term([up[row], row, main], [a, -a - b, b], bend**4 / mean)
    for row in range(count):
        term([row], [1.0], holds[row] or 1.0)
    pull = coo_matrix((much, (on, off)), shape=(count, count)).tocsr()
    held = np.array([hold or 1.0 for hold in holds]) * (x + 1j * y)
    free, still = np.flatnonzero(~stays), np.flatnonzero(stays)
    known = held[free] - pull[free][:, still] @ (x + 1j * y)[still]
    way_of = np.zeros(count, dtype=complex)
    way_of[free] = spsolve(pull[free][:, free].tocsc(), known) - (x + 1j * y)[free]

    hangs = np.flatnonzero(parent >= 0)
    pieces = pd.DataFrame({"a": hangs, "b": parent[hangs]})

    def crossed(places: np.ndarray) -> set[tuple[int, int]]:
        table = pd.DataFrame({"x": places.real, "y": places.imag})
        of_kinds = [np.flatnonzero(vtype[hangs] == kind) for kind in (ARTERY, VEIN)]
        return {
            tuple(pair)
            for of_kind in of_kinds
            if len(of_kind)
            for pair in hangs[of_kind[crossing_pairs(table, pieces, of_kind)]].tolist()
        }

    def with_those_beside(rows: set[int]) -> set[int]:
        above = {up[row] for row in rows if up[row] >= 0}
        return rows | above | {child for row in rows for child in children.get(row, [])}

    before, share = crossed(x + 1j * y), np.ones(count)
    outside = zone(x, y) >= 0.0
    for rounds in range(41):
        places = x + 1j * y + share * way_of
        new = crossed(places) - before
        wrong = {end for pair in new for row in pair for end in (row, up[row])}
        wrong |= set(
            np.flatnonzero(outside & (zone(places.real, places.imag) < 0.0)).tolist()
        )
        if not wrong:
            return places.real, places.imag
        for _ in range(rounds):
            wrong = with_those_beside(wrong)
        share[list(wrong)] = 0.0
        beside = list(with_those_beside(wrong))
        share[beside] = np.minimum(share[beside], 0.5)
    return x, y


def places_by_the_text(
    nodes: pd.DataFrame, steep: Any, of_eye: Layers, p: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray]:
    """Where the rows of a node table lie in a field with side trees, as the text of the rule
    has it: where the map of the tissue brings them, and of there with the courses ironed of
    the vessels with a lumen of at most ``side_tree_course_um`` by the law of the lumens. The
    roots, what lies on the nerve head and the wider vessels stay."""
    anat = nodes.attrs["anat"]
    parent, vtype = columns(nodes, "parent", "vtype")
    x, y = moved_by_the_text(*columns(nodes, "x", "y"), of_eye, anat, p)
    on_the_head = np.hypot(x - anat["disc"][0], y - anat["disc"][1]) <= anat["disc_radius"]
    return ironed_by_the_text(
        x,
        y,
        parent,
        list(steep),
        vtype,
        (parent < 0) | on_the_head,
        p["side_tree_course_mm"],
        p["side_tree_course_um"],
        lambda x, y: np.hypot(x, y) - of_eye.zone_radius(np.arctan2(y, x)),
    )


def under_side_trees_by_the_text(
    nodes: pd.DataFrame, of_eye: Layers, p: dict[str, Any]
) -> dict[str, Any]:
    """The drawn table of a field with side trees by the rule as the text of its ten steps
    has it: the columns of the table, as arrays, with the counts of its record."""
    # with such a taper no stem becomes wider: the lumens of the package before the last step
    before_the_last = wiring.drawn_with_side_trees(
        nodes, of_eye, {**p, "side_tree_stem_taper_um": 1e6}
    )["radius"].to_numpy()
    parent, vtype = columns(nodes, "parent", "vtype")
    eye = nodes.attrs["anat"]["eye"]
    factor = {ARTERY: eye["caliber"], VEIN: eye["caliber"] * eye["vein_to_artery"]}
    count = len(nodes)

    # 1: the lumens
    knee, powers = p["side_tree_knee_um"], p["side_tree_knee_powers"]
    least, most = p["side_tree_held_um"]
    steep = []
    for radius in nodes["radius"].tolist():
        lumen = 2000.0 * radius
        drawn = knee * (lumen / knee) ** powers[0 if lumen < knee else 1]
        drawn = min(max(drawn, min(lumen, least)), max(lumen, most))
        steep.append(drawn / 2000.0 if math.isfinite(radius) else radius)

    # 2 and 3: the places, and the courses of the thinner vessels
    of_table = columns(nodes, "x", "y")
    x, y = places_by_the_text(nodes, steep, of_eye, p)
    farthest = float(np.hypot(x - of_table[0], y - of_table[1]).max())
    nodes = nodes.assign(x=x, y=y)

    # 4: what is kept
    order = wiring._levels(parent).argsort(kind="stable").tolist()
    wide = [False] * count
    for row in order:
        above = parent[row]
        wide[row] = above < 0 or (
            wide[above] and 2000.0 * steep[row] / factor[vtype[row]] >= p["side_tree_keep_um"]
        )

    # 5: the ends that go
    kept, went = ends_by_the_text(x, y, parent, steep, vtype, wide, p)

    # 6: no step where a branch went: the widest vessel that goes on from there carries on
    lost = {parent[row] for row in range(count) if wide[row] and not kept[row]}
    carries: dict[int, int] = {}
    for row in range(count):
        above = parent[row]
        if kept[row] and above >= 0 and parent[above] >= 0:
            other = carries.setdefault(above, row)
            as_wide = [(steep[one], x[one], y[one]) for one in (row, other)]
            carries[above] = row if as_wide[0] > as_wide[1] else other
    carried = list(steep)
    for row in order if p["side_tree_lost_taper_um"] > 0.0 else []:
        above = parent[row]
        if carries.get(above) == row:
            long = math.hypot(x[row] - x[above], y[row] - y[above])
            share = 1.0 if above in lost else steep[row] / steep[above]
            thinner = carried[above] * share - p["side_tree_lost_taper_um"] * long / 2000.0
            carried[row] = max(steep[row], thinner)

    # 7: thinner towards the ends
    at_an_end, per_mm = p["side_tree_taper_um"]
    beyond = [0.0] * count
    for row in reversed(order):
        above = parent[row]
        if kept[row] and above >= 0:
            long = math.hypot(x[row] - x[above], y[row] - y[above])
            beyond[above] = max(beyond[above], beyond[row] + long)
    to_the_ends = [
        (
            min(carried[row], (at_an_end + per_mm * beyond[row]) / 2000.0)
            if kept[row] and parent[row] >= 0
            else carried[row]
        )
        for row in range(count)
    ]

    # 8: thin at the avascular zone, and no wider than the row before it
    at_the_zone, per_mm = p["side_tree_zone_um"], p["side_tree_zone_rise_um"]
    contour = of_eye.zone_radius(np.arctan2(y, x)).tolist()
    drawn_with = list(to_the_ends)
    for row in order:
        above = parent[row]
        if kept[row] and above >= 0:
            outside = max(0.0, math.hypot(x[row], y[row]) - contour[row])
            bound = factor[vtype[row]] * (at_the_zone + per_mm * outside) / 2000.0
            before = drawn_with[above] if parent[above] >= 0 else math.inf
            drawn_with[row] = min(drawn_with[row], bound, before)

    # 9: the stems, which begin with rows that were too thin to be kept
    made = laid_by_the_text(
        nodes,
        of_eye.traits["lumen"],
        p,
        kept,
        [not held for held in wide],
        steep,
        drawn_with,
    )

    # 10: the main stem at the end of a kept vessel. Two stems that supply equal areas are as
    # wide but for a last digit, and the digit says which is the main one: it is read off the
    # package, since another order of the same arithmetic has another
    np.testing.assert_allclose(before_the_last, made["radius"], rtol=100.0 * SOLVED, atol=0)
    hangs: dict[int, list[int]] = {}
    for number, up in enumerate(made["parent"].tolist()):
        hangs.setdefault(up, []).append(number)
    wider = 0
    for number in np.flatnonzero(made["role"] == KEPT).tolist():
        if made["parent"][number] < 0 or any(
            made["role"][one] == KEPT for one in hangs.get(number, [])
        ):
            continue
        at, gone = number, 0.0
        while at in hangs:
            main = max(
                hangs[at], key=lambda k: (before_the_last[k], made["x"][k], made["y"][k])
            )
            gone += math.hypot(
                made["x"][main] - made["x"][at], made["y"][main] - made["y"][at]
            )
            eased = made["radius"][number] - p["side_tree_stem_taper_um"] * gone / 2000.0
            if eased <= made["radius"][main]:
                break
            made["radius"][main] = eased
            wider += 1
            at = main
    record = {
        "ends_that_went": went,
        "rows_of_those_ends": sum(w and not k for w, k in zip(wide, kept)),
        "rows_wider_where_a_branch_went": sum(d > s for d, s in zip(carried, steep)),
        "rows_thinner_towards_an_end": sum(d < s for d, s in zip(to_the_ends, carried)),
        "rows_thinner_towards_the_zone": sum(d < s for d, s in zip(drawn_with, to_the_ends)),
        "rows_of_stems_made_wider": wider,
    }
    return {**made, "record": record, "farthest_mm": farthest}


# Other values for the 24 parameters of the rule and for the four of the stems.
OTHER_VESSELS = {
    "side_tree_knee_um": 26.0,
    "side_tree_knee_powers": (1.2, 1.1),
    "side_tree_held_um": (15.0, 60.0),
    "side_tree_meander_um": 15.0,
    "side_tree_meander_lengths": (0.4, 0.9),
    "side_tree_meander_fade": 0.6,
    "side_tree_away": 0.33,
    "side_tree_away_mm": (0.9, 5.2),
    "side_tree_eddy": 1.1,
    "side_tree_eddy_mm": 0.3,
    "side_tree_eddy_every": 0.7,
    "side_tree_eddy_within": 3.4,
    "side_tree_course_mm": 0.2,
    "side_tree_course_um": 60.0,
    "side_tree_keep_um": 21.0,
    "side_tree_end_apart": 0.09,
    "side_tree_end_turn_deg": 65.0,
    "side_tree_end_leave_deg": 70.0,
    "side_tree_end_twin": 0.4,
    "side_tree_lost_taper_um": 5.0,
    "side_tree_taper_um": (18.0, 20.0),
    "side_tree_zone_um": 5.0,
    "side_tree_zone_rise_um": 6.0,
    "side_tree_stem_taper_um": 60.0,
    **{name: OTHER_RULES[name] for name in OF_THE_STEMS},
}


@pytest.fixture(scope="module")
def young_eye() -> Eye:
    """An eye on a coarse plexus after 40 steps of its development: its growth state and its
    node table, which has about 10,000 rows. A test that makes many drawn tables makes them
    of it."""
    state = plexus.init_state(SEED, {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0})
    for _ in range(40):
        plexus.step(state)
    return state, geometry.vessel_nodes(state)


@pytest.fixture(scope="module")
def drawn_of_the_young_eye(young_eye: Eye) -> tuple[pd.DataFrame, pd.DataFrame, Layers]:
    """The node table of the young eye, its drawn table under side trees with the defaults,
    and its layer model."""
    state, nodes = young_eye
    of_eye = Layers.of_state(state)
    return nodes, wiring.drawn_with_side_trees(nodes, of_eye, {}), of_eye


@pytest.fixture(scope="module")
def drawn_under_side_trees(
    grown_eyes: list[Eye],
) -> list[tuple[pd.DataFrame, pd.DataFrame, Layers]]:
    """For each of the two grown eyes its node table, its drawn table under side trees with
    the defaults, and its layer model."""
    made = []
    for state, nodes in grown_eyes:
        of_eye = Layers.of_state(state)
        made.append((nodes, wiring.drawn_with_side_trees(nodes, of_eye, {}), of_eye))
    return made


def test_the_rule_under_side_trees_does_what_its_text_says(
    drawn_under_side_trees: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
    drawn_of_the_young_eye: tuple[pd.DataFrame, pd.DataFrame, Layers],
) -> None:
    """The drawn table of a field with side trees is the table of the rule as the text of its
    ten steps states it, one row, one end and one stem at a time: of two grown eyes with
    the defaults, and of a young one with another value for every parameter that it reads.
    The counts of the record are those of the text. The record also says how far a row was
    moved at the most, by the turn, the eddies, the displacement and the ironing together, how
    many eddies there are and how much the displacement changes at the row at which it changes
    most."""
    others = {name: RULES[name] for name in OF_THE_STEMS}
    for nodes, drawn, of_eye in drawn_under_side_trees:
        stated = under_side_trees_by_the_text(nodes, of_eye, {**UNDER_SIDE_TREES, **others})
        assert_as_stated(drawn, stated, near=SOLVED)
        record = drawn.attrs["drawn"]
        assert list(record) == RECORD_UNDER_SIDE_TREES
        assert {name: record[name] for name in stated["record"]} == stated["record"]
        assert record["rule"] == "stems with side trees"
        winds, anat = record["meander"], nodes.attrs["anat"]
        assert winds["farthest_mm"] == pytest.approx(stated["farthest_mm"], abs=SOLVED)
        assert winds["eddies"] == len(eddies_by_the_text(of_eye, anat, UNDER_SIDE_TREES)) > 0
        by_the_map = meander_of_the_defaults(of_eye, nodes.attrs["anat"])
        assert winds["greatest_change"] == by_the_map.change(*columns(nodes, "x", "y")).max()
        assert winds["farthest_mm"] > 0.02 and 0.0 < winds["greatest_change"] < 1.0
        assert record["rows_of_the_node_table"] == len(nodes)
        assert min(record["ends_that_went"][why] for why in ("met", "turned")) > 10
        assert record["rows_of_those_ends"] > 300
        assert record["rows_wider_where_a_branch_went"] > 100
        assert record["rows_thinner_towards_an_end"] > 500
        assert record["rows_of_stems_made_wider"] > 500
    nodes, _, of_eye = drawn_of_the_young_eye
    other = wiring.drawn_with_side_trees(nodes, of_eye, OTHER_VESSELS)
    stated = under_side_trees_by_the_text(nodes, of_eye, OTHER_VESSELS)
    assert_as_stated(other, stated, near=SOLVED)
    record = other.attrs["drawn"]
    assert {name: record[name] for name in stated["record"]} == stated["record"]
    assert min(record["ends_that_went"].values()) > 0
    assert record["rows_thinner_towards_the_zone"] > 100


def test_every_parameter_of_the_rule_under_side_trees_moves_the_table(
    drawn_of_the_young_eye: tuple[pd.DataFrame, pd.DataFrame, Layers],
) -> None:
    """Each of the 24 parameters of the rule and each of the four of the stems changes the
    drawn table of an eye by itself: where all have other values than their defaults, the
    table is another one with any of them at its default. (With the defaults the bound at the
    avascular zone holds no row of this eye, whose vessels are still far from the fovea.) The
    other 396 parameters of the beds, all changed together, change nothing, the two of the
    rule of stems among them that say what is kept there (``keep_um``, ``keep_radii``). The
    switch ``stems`` is read: with it at 0 there is no such table."""
    nodes, drawn, of_eye = drawn_of_the_young_eye
    assert set(OTHER_VESSELS) == {*UNDER_SIDE_TREES, *OF_THE_STEMS}
    all_other = wiring.drawn_with_side_trees(nodes, of_eye, OTHER_VESSELS)
    for name in OTHER_VESSELS:
        params = {**OTHER_VESSELS, name: bed_params.PARAMS[name]}
        changed = wiring.drawn_with_side_trees(nodes, of_eye, params)
        same = len(changed) == len(all_other) and all(
            np.array_equal(changed[column], all_other[column]) for column in DRAWN_COLUMNS
        )
        assert not same, name
    others = {
        name: another(name, value)
        for name, value in bed_params.PARAMS.items()
        if name not in OTHER_VESSELS and name != "stems"
    }
    assert len(others) == 396 and {"keep_um", "keep_radii", "side_trees"} < set(others)
    unmoved = wiring.drawn_with_side_trees(nodes, of_eye, others)
    pd.testing.assert_frame_equal(unmoved, drawn, check_exact=True)
    assert unmoved.attrs == drawn.attrs


def test_what_a_drawn_table_under_side_trees_keeps(
    drawn_under_side_trees: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """What holds of the drawn table of any grown eye under side trees, asked of it directly.

    A kept row is a row of the node table with its type, its tissue site and its flow to the
    last bit. It stands beside its place there, no farther than the record says, and has a
    lumen of its own, which has ``side_tree_keep_um`` or more in an eye of average calibre
    before it is thinned. No kept row is wider than the one on which it hangs, and one that
    hangs on a root is no wider than the law makes the lumen of its row. Some others are: such
    a row lies on a vessel beyond a place from which a branch was taken away. The end of every
    kept vessel is at the most as wide as the first of ``side_tree_taper_um``, and nothing is
    wider than that and the second more for every mm to it, nor, in an eye of average calibre,
    than ``side_tree_zone_um`` and ``side_tree_zone_rise_um`` more for every mm from the
    avascular zone. No stem begins with a row that went with an end: a stem lies
    on rows that were too thin to be kept. No row of a stem is wider than the row on which it
    hangs, where that is no root, and some are wider than the row of the node table on whose
    segment they lie."""
    p = UNDER_SIDE_TREES
    law_of = [p[f"side_tree_{name}"] for name in ("knee_um", "knee_powers", "held_um")]
    keep, (at_an_end, to_an_end) = p["side_tree_keep_um"], p["side_tree_taper_um"]
    for nodes, drawn, of_eye in drawn_under_side_trees:
        x, y, parent, radius, vtype = columns(nodes, "x", "y", "parent", "radius", "vtype")
        eye = nodes.attrs["anat"]["eye"]
        factor = np.where(
            vtype == VEIN, eye["caliber"] * eye["vein_to_artery"], eye["caliber"]
        )
        law = wiring.steepened(radius, *law_of)
        role, node, segment, up, lumen = columns(
            drawn, "role", "node", "segment", "parent", "radius"
        )
        kept, stems = np.flatnonzero(role == KEPT), np.flatnonzero(role == STEM)
        rows = node[kept]
        for name in ("vtype", "site", "flow"):
            held = nodes[name].to_numpy()[rows]
            assert drawn[name].to_numpy()[kept].tobytes() == held.tobytes(), name
        has_parent = parent[rows] >= 0
        on_a_root = has_parent & (up[np.maximum(up[kept], 0)] < 0)
        assert (lumen[kept] <= law[rows])[on_a_root].all() and on_a_root.sum() > 2
        before = np.where(has_parent & ~on_a_root, lumen[np.maximum(up[kept], 0)], np.inf)
        assert (lumen[kept] <= before).all()
        # up from a row that is wider than its own comes one from which a branch went
        with np.errstate(invalid="ignore"):
            wide = 2000.0 * law / factor >= keep
        is_kept = np.zeros(len(nodes), dtype=bool)
        is_kept[rows] = True
        above_it = np.maximum(parent, 0)
        went = np.flatnonzero(wide & ~is_kept & (parent >= 0) & is_kept[above_it])
        wider = rows[lumen[kept] > law[rows] * (1 + 1e-12)]
        at, from_here = above_it[wider], np.isin(np.arange(len(nodes)), parent[went])
        while not from_here[at].all():
            assert (at != parent[at]).all() and (parent[at[~from_here[at]]] >= 0).all()
            at = np.where(from_here[at], at, parent[at])
        assert len(wider) > 100
        with np.errstate(invalid="ignore"):
            assert (2000.0 * law[rows] / factor[rows] >= keep)[has_parent].all()
        assert 0.3 < len(rows) / len(nodes) < 0.6

        # beside its place in the node table
        at_x, at_y = columns(drawn, "x", "y")
        beside = np.hypot(at_x[kept] - x[rows], at_y[kept] - y[rows])
        assert 0.02 < beside.max() <= drawn.attrs["drawn"]["meander"]["farthest_mm"]

        # by the avascular zone, on the line from the fovea
        contour = of_eye.zone_radius(np.arctan2(at_y[kept], at_x[kept]))
        outside = np.maximum(np.hypot(at_x[kept], at_y[kept]) - contour, 0.0)
        rise = p["side_tree_zone_rise_um"] * outside
        bound = factor[rows] * (p["side_tree_zone_um"] + rise) / 2000.0
        assert (lumen[kept] <= bound * (1 + 1e-12))[has_parent].all()

        # towards an end
        goes_on = np.bincount(up[kept][up[kept] >= 0], minlength=len(drawn))[kept] > 0
        ends = kept[~goes_on & has_parent]
        assert len(ends) > 200 and 2000.0 * lumen[ends].max() <= at_an_end * (1 + 1e-12)
        above = up[kept][has_parent]
        long = np.hypot(
            at_x[kept][has_parent] - at_x[above], at_y[kept][has_parent] - at_y[above]
        )
        rises = 2000.0 * (lumen[above] - lumen[kept][has_parent])
        thinned = lumen[above] < law[node[above]] * (1 - 1e-12)
        assert (
            thinned.sum() > 200
            and (rises[thinned] <= to_an_end * long[thinned] + 1e-9).mean() > 0.8
        )

        # the stems: on rows too thin to be kept, and not wider than what they hang on
        on, above = segment[stems], up[stems]
        begins = role[above] == KEPT
        assert (2000.0 * law[on[begins]] / factor[on[begins]] < keep).all()
        on_a_segment = up[above] >= 0
        assert (lumen[stems] <= lumen[above] * (1 + 1e-12))[on_a_segment].all()
        wider = lumen[stems] > law[on] * (1 + 1e-12)
        assert 100 < wider.sum() <= drawn.attrs["drawn"]["rows_of_stems_made_wider"]
        assert (2000.0 * lumen[stems]).min() >= of_eye.traits["lumen"] * (1 - 1e-12)


def test_no_drawn_vessel_becomes_thinner_in_one_step_where_nothing_leaves_it(
    drawn_under_side_trees: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """A step is a kept row that is thinner than the row on which it hangs by more than 4 um
    and by more than 0.12 of that lumen beyond what a vessel thins per mm towards its end
    (``side_tree_taper_um``), where nothing else of the drawn table hangs on that row, no kept
    vessel and no stem, and which is no root. In either grown eye there is a dozen at the
    most, of more than 30,000 kept rows: near the end of a vessel, where the blood that one
    tissue site takes is a large part of what it carries. Where the lumen that a branch gave
    back is not carried on (``side_tree_lost_taper_um`` 0) there are half as many again and
    more: at the others a branch of the node table left that went with the end of a vessel."""
    to_an_end = UNDER_SIDE_TREES["side_tree_taper_um"][1]

    def steps(drawn: pd.DataFrame) -> int:
        role, up, lumen, x, y = columns(drawn, "role", "parent", "radius", "x", "y")
        hang = np.bincount(up[up >= 0], minlength=len(drawn))
        rows = np.flatnonzero((role == KEPT) & (up >= 0))
        rows = rows[(hang[up[rows]] == 1) & (up[up[rows]] >= 0)]
        before = 2000.0 * lumen[up[rows]]
        long = np.hypot(x[rows] - x[up[rows]], y[rows] - y[up[rows]])
        falls = before - 2000.0 * lumen[rows] - to_an_end * long
        return int(((falls > 4.0) & (falls > 0.12 * before)).sum())

    found = []
    for nodes, drawn, of_eye in drawn_under_side_trees:
        at_once = wiring.drawn_with_side_trees(
            nodes, of_eye, {"side_tree_lost_taper_um": 0.0}
        )
        found.append((steps(drawn), steps(at_once)))
    print(f"\nsteps with the lumen carried on and without: {found}")
    assert all(with_it <= 12 and without > 1.5 * with_it for with_it, without in found)


def test_vessels_that_wind_cross_where_they_crossed(
    drawn_under_side_trees: list[tuple[pd.DataFrame, pd.DataFrame, Layers]],
) -> None:
    """The drawn vessels of an eye turn and wind by one map of its tissue, so they do not come
    to cross by it, and where their courses are ironed after that two of one type that would
    cross fall back: on the two grown eyes no drawn artery crosses an artery and no drawn vein a
    vein, their stems among them. Of the kept vessels an artery crosses a vein about a hundred
    times in an eye. By the map alone it does so where it does with every row at its place in the
    node table: on the same two segments, but for a few crossings beside a row, which lie on
    the next segment. Ironed, some of them move to other segments or go, others come, and there
    are as many to a fifth. That is held of these eyes. Vessels that nearly touch can change
    sides, since their pieces are straight between two rows, and so can the end of a stem that
    lies on the axis of another vessel."""

    def pieces_of(drawn: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, pd.DataFrame]:
        """The rows that hang on another, what they hang on, and the pieces between."""
        up = drawn["parent"].to_numpy()
        hangs = np.flatnonzero(up >= 0)
        return hangs, up[hangs], pd.DataFrame({"a": hangs, "b": up[hangs]})

    for nodes, ironed, of_eye in drawn_under_side_trees:
        by_the_map = wiring.drawn_with_side_trees(nodes, of_eye, {"side_tree_course_mm": 0.0})
        for drawn in (ironed, by_the_map):
            hangs, _, pieces = pieces_of(drawn)
            for vessel in (ARTERY, VEIN):
                of_kind = np.flatnonzero(drawn["vtype"].to_numpy()[hangs] == vessel)
                assert len(of_kind) > 10_000
                assert pieces_that_cross(drawn, pieces, of_kind) == 0

        hangs, above, pieces = pieces_of(by_the_map)
        kept = np.flatnonzero(by_the_map["role"].to_numpy()[hangs] == KEPT)
        node = np.maximum(by_the_map["node"].to_numpy(), 0)
        of_table = nodes[["x", "y"]].to_numpy()[node]
        in_place = by_the_map.assign(x=of_table[:, 0], y=of_table[:, 1])
        # the rows at the two ends of the artery and of the vein of every crossing
        rows = np.column_stack([hangs, above])[kept]
        as_drawn, as_they_were = (
            rows[crossing_pairs(table, pieces, kept)] for table in (by_the_map, in_place)
        )
        assert 60 < len(as_drawn) == len(as_they_were) < 200
        alike = (as_drawn[:, None] == as_they_were[None]).all(axis=(2, 3))
        assert alike.sum() >= len(alike) - 5
        shared = as_drawn[:, None, :, :, None] == as_they_were[None, :, :, None, :]
        beside = shared.any(axis=(3, 4)).all(axis=2)
        assert beside.any(axis=0).all() and beside.any(axis=1).all()

        hangs, _, pieces = pieces_of(ironed)
        kept = np.flatnonzero(ironed["role"].to_numpy()[hangs] == KEPT)
        after = pieces_that_cross(ironed, pieces, kept)
        print(f"\narteries across veins: by the map {len(as_drawn)}, ironed {after}")
        assert abs(after - len(as_drawn)) <= 0.2 * len(as_drawn)


def test_an_eye_whose_vessels_could_come_to_cross_by_their_meander_is_refused(
    drawn_of_the_young_eye: tuple[pd.DataFrame, pd.DataFrame, Layers], young_eye: Eye
) -> None:
    """How much the displacement changes from place to place goes with its size and with the
    waves that an eye has. Where it changes by 1 mm a mm or more at a row of the node table on
    the finely meshed part of the retina, where alone a field can lie, the map need not be
    one-to-one, and the plan of the eye refuses it with these numbers: by the name of the
    parameter, with the place and the change there. A little less is taken, and so is an eye
    in which it changes by more than that only farther out, here the same one with a smaller
    fine mesh. The door of the numbers, which knows no eye, and the rule, which knows no fine
    mesh, take them; the record of the rule says how much it changes anywhere. A node table
    that does not say where the nerve head of its eye lies is refused as well, unless nothing
    is displaced and there are no eddies."""
    nodes, _, of_eye = drawn_of_the_young_eye
    state, _ = young_eye
    x, y = columns(nodes, "x", "y")
    of_12_um = meander_of_the_defaults(of_eye, nodes.attrs["anat"], meander_um=12.0)
    change = of_12_um.change(x, y)

    def on_a_mesh(axis_x: float, axis_y: float) -> tuple[dict[str, Any], int]:
        """The growth state with a fine mesh of these half axes, and the row on it at which
        the displacement changes most."""
        inside = (x / axis_x) ** 2 + (y / axis_y) ** 2 <= 1.0
        params = {**state["params"], "fine_axes": (axis_x, axis_y)}
        return {**state, "params": params}, int(np.argmax(np.where(inside, change, 0.0)))

    whole, row = on_a_mesh(*state["params"]["fine_axes"])
    smaller, inner = on_a_mesh(3.0, 2.5)
    assert change[inner] < 0.98 * change[row]
    just_one = 12.0 / change[row]
    little_less, too_much = (
        {"side_tree_meander_um": share * just_one, "side_trees": 1}
        for share in (0.999, 1.001)
    )
    record = wiring.eye_plan(whole, nodes, little_less).drawn_record["meander"]
    assert record["greatest_change"] == pytest.approx(0.999 * change.max() / change[row])
    words = (
        f"Parameter 'side_tree_meander_um' of the capillary beds is {1.001 * just_one}, and "
        f"with it the drawn vessels of this eye could come to cross: at ({x[row]:.3f}, "
        f"{y[row]:.3f}) mm the displacement changes by 1.001 mm a mm"
    )
    with pytest.raises(ValueError) as refused:
        wiring.eye_plan(whole, nodes, too_much)
    assert str(refused.value).startswith(words)
    taken = wiring.eye_plan(smaller, nodes, too_much)
    drawn = wiring.drawn_with_side_trees(nodes, of_eye, too_much)
    assert taken.drawn_record == drawn.attrs["drawn"]
    assert drawn.attrs["drawn"]["meander"]["greatest_change"] > 1.0
    assert wiring.side_tree_numbers(too_much)["side_tree_meander_um"] == 1.001 * just_one

    without_a_head = nodes.copy()
    without_a_head.attrs["anat"] = {"eye": nodes.attrs["anat"]["eye"]}
    # nothing is displaced and there are no eddies: the turn about the fovea alone asks for no
    # nerve head, and without it no row moves unless its course is ironed
    still = {"side_tree_meander_um": 0.0, "side_tree_eddy": 0.0}
    eddies_alone = {"side_tree_meander_um": 0.0, "side_tree_eddy": 0.7}
    for params in ({}, {"side_tree_eddy": 0.0}, eddies_alone):
        with pytest.raises(ValueError, match="the nerve head of its eye in attrs"):
            wiring.drawn_with_side_trees(without_a_head, of_eye, params)
    turned = wiring.drawn_with_side_trees(without_a_head, of_eye, still)
    assert turned.attrs["drawn"]["meander"]["greatest_change"] == 0.0
    unmoved = wiring.drawn_with_side_trees(
        without_a_head, of_eye, {**still, "side_tree_away": 0.0, "side_tree_course_mm": 0.0}
    )
    rows = unmoved["node"].to_numpy()[unmoved["role"] == KEPT]
    for name in ("x", "y"):
        assert np.array_equal(unmoved[name][unmoved["role"] == KEPT], nodes[name][rows])


def test_the_rule_under_side_trees_reads_no_order_of_rows_and_changes_nothing(
    drawn_of_the_young_eye: tuple[pd.DataFrame, pd.DataFrame, Layers],
) -> None:
    """The rows of a node table in another order give the same drawn vessels: the same rows
    are kept with the same lumens to the last bit, and the same stems leave them, whose blood
    is a sum over the children of a row and can differ in its last digits. The record is the
    same. The node table is afterwards what it was, no generator is drawn from, and the rule
    runs while numpy raises on every floating-point event."""
    nodes, drawn, of_eye = drawn_of_the_young_eye
    before, numpy_before = nodes.copy(deep=True), np.random.get_state()[1].tobytes()
    order = np.random.default_rng(12).permutation(len(nodes))
    moved_to = np.argsort(order)
    moved = nodes.iloc[order].reset_index(drop=True)
    above = moved["parent"].to_numpy()
    moved["parent"] = np.where(above >= 0, moved_to[np.maximum(above, 0)], -1)
    moved.attrs = dict(nodes.attrs)
    with np.errstate(all="raise"):
        again = wiring.drawn_with_side_trees(moved, of_eye, {})
        same = wiring.drawn_with_side_trees(nodes, of_eye, {})
    pd.testing.assert_frame_equal(same, drawn, check_exact=True)
    pd.testing.assert_frame_equal(nodes, before, check_exact=True)
    assert np.random.get_state()[1].tobytes() == numpy_before
    assert again.attrs == drawn.attrs

    def by_place(table: pd.DataFrame) -> pd.DataFrame:
        names = ["role", "vtype", "x", "y"]
        return table.sort_values(names, kind="stable").reset_index(drop=True)

    one, other = by_place(drawn), by_place(again)
    of_kept = one["role"] == KEPT
    for name in ("x", "y", "radius", "flow", "site"):
        assert np.array_equal(one[name][of_kept], other[name][of_kept]), name
        assert other[name].to_numpy() == pytest.approx(
            one[name].to_numpy(), rel=1e-11, abs=1e-12
        ), name


NO_VESSELS: dict[str, tuple[dict[str, Any], str]] = {
    "every row drawn": ({"stems": 0}, "side trees are built with stems only"),
    "a knee of nothing": (
        {"side_tree_knee_um": 0.0},
        "'side_tree_knee_um' .* a lumen above 0",
    ),
    "a power of nothing": (
        {"side_tree_knee_powers": (0.0, 1.39)},
        "'side_tree_knee_powers' .* two powers above 0 and at most 10, like",
    ),
    "a power above 10": (
        {"side_tree_knee_powers": (1.03, 10.5)},
        "'side_tree_knee_powers' .* two powers above 0 and at most 10, like",
    ),
    "two lumens that are turned": (
        {"side_tree_held_um": (90.0, 9.0)},
        "'side_tree_held_um' .* from 0 up and the smaller first",
    ),
    "a displacement below nothing": (
        {"side_tree_meander_um": -12.0},
        "'side_tree_meander_um' .* a displacement from 0 um up",
    ),
    "waves that are turned": (
        {"side_tree_meander_lengths": (0.7, 0.28)},
        "'side_tree_meander_lengths' .* above 0 mm, the shorter first",
    ),
    "a wave of nothing": (
        {"side_tree_meander_lengths": (0.0, 0.7)},
        "'side_tree_meander_lengths' .* above 0 mm, the shorter first",
    ),
    "a displacement that comes in at once": (
        {"side_tree_meander_fade": 0.0},
        "'side_tree_meander_fade' .* a distance above 0 mm",
    ),
    "a bending length below nothing": (
        {"side_tree_course_mm": -0.01},
        "'side_tree_course_mm' .* a bending length from 0 to 1 mm, like",
    ),
    "a bending length above 1 mm": (
        {"side_tree_course_mm": 1.01},
        "'side_tree_course_mm' .* a bending length from 0 to 1 mm, like",
    ),
    "a lumen below nothing up to which courses are ironed": (
        {"side_tree_course_um": -1.0},
        "'side_tree_course_um' .* a lumen from 0 um up, like",
    ),
    "a displacement that folds the tissue of every eye": (
        {**WINDING, "side_tree_meander_um": 30.0},
        "'side_tree_meander_um' of the capillary beds is 30.0: over waves of 0.28 to 0.7 mm "
        ".* changes by 0.48 mm a mm .* With more than 0.45 the map of the tissue folds",
    ),
    "waves that are too short for the displacement": (
        {"side_tree_meander_lengths": (0.05, 0.1)},
        "'side_tree_meander_um' .* over waves of 0.05 to 0.1 mm",
    ),
    "a displacement that comes in too soon": (
        {"side_tree_meander_fade": 0.02},
        "'side_tree_meander_um' .* a fading over 0.02 mm",
    ),
    "a turn that brings two places to one": (
        {"side_tree_away": 0.5},
        "'side_tree_away' .* a turn from 0 to below 0.5 radians, with which the map of the "
        "drawn vessels does not fold, like",
    ),
    "a turn towards the horizontal": (
        {"side_tree_away": -0.1},
        "'side_tree_away' .* a turn from 0 to below 0.5 radians",
    ),
    "a turn that fades before it is whole": (
        {"side_tree_away_mm": (3.6, 2.0)},
        "'side_tree_away_mm' .* two distances from 0 mm up, the shorter first",
    ),
    "a turn that fades at once": (
        {"side_tree_away_mm": (2.0, 2.0)},
        "'side_tree_away_mm' .* two distances from 0 mm up, the shorter first",
    ),
    "a turn that is whole nowhere": (
        {"side_tree_away_mm": (-0.1, 2.0)},
        "'side_tree_away_mm' .* two distances from 0 mm up, the shorter first",
    ),
    "eddies that turn by less than nothing": (
        {"side_tree_eddy": -0.1},
        "'side_tree_eddy' .* a turn from 0 to 1.5 radians, like",
    ),
    "eddies that turn too far": (
        {"side_tree_eddy": 1.51},
        "'side_tree_eddy' .* a turn from 0 to 1.5 radians, like .*; got 1.51",
    ),
    "eddies that are too narrow": (
        {"side_tree_eddy_mm": 0.119},
        "'side_tree_eddy_mm' .* a width of at least 0.12 mm, the narrowest that an eddy has",
    ),
    "eddies beyond the retina": (
        {"side_tree_eddy_within": 16.1},
        "'side_tree_eddy_within' .* a distance from 0 to 16 mm, the radius of the retina",
    ),
    "eddies that end before the fovea": (
        {"side_tree_eddy_within": -0.1},
        "'side_tree_eddy_within' .* a distance from 0 to 16 mm",
    ),
    "a lattice without a spacing": (
        {"side_tree_eddy_every": 0.0},
        "'side_tree_eddy_every' .* a spacing above 0 mm of which at most 16 lie within "
        "'side_tree_eddy_within'",
    ),
    "a lattice below nothing": (
        {"side_tree_eddy_every": -0.9},
        "'side_tree_eddy_every' .* a spacing above 0 mm",
    ),
    "eddies without number": (
        {"side_tree_eddy_every": 0.18, "side_tree_eddy_within": 3.0},
        r"'side_tree_eddy_every' .* within 'side_tree_eddy_within' \(3.0 mm\), like .*; got 0.18",
    ),
    "eddies that shear the tissue": (
        {"side_tree_eddy": 1.5, "side_tree_eddy_mm": 0.42, "side_tree_eddy_every": 0.84},
        r"'side_tree_eddy' of the capillary beds is 1.5: with eddies of 0.42 mm .* in a "
        r"lattice of 0.84 mm .* sheared by 2.02 mm a mm in the root mean square\. With more "
        "than 2 drawn vessels, which are straight from row to row, come to cross others",
    ),
    "a turn that fades over too narrow a ring": (
        {
            "side_tree_away": 0.3,
            "side_tree_away_mm": (2.0, 2.05),
            "side_tree_eddy": 0.0,
        },
        r"'side_tree_away_mm' of the capillary beds is \(2.0, 2.05\): a turn of 0.3 radians "
        r"\('side_tree_away'\) that fades between these distances shears the tissue there by "
        r"9.41 mm a mm in the root mean square, and with the eddies .* by 0, by 9.41\. With "
        "more than 2 drawn vessels, which are straight from row to row, come to cross others",
    ),
    "a turn and eddies that shear the tissue together": (
        {
            "side_tree_away": 0.3,
            "side_tree_away_mm": (2.0, 2.4),
            "side_tree_eddy": 1.3,
            "side_tree_eddy_mm": 0.42,
            "side_tree_eddy_every": 0.84,
        },
        "'side_tree_away_mm' .* shears the tissue there by 1.28 mm a mm in the root mean "
        r"square, and with the eddies .* which shear it by 1.75, by 2.17\. With more than 2",
    ),
    "a lumen below nothing": ({"side_tree_keep_um": -1.0}, "'side_tree_keep_um'"),
    "a distance below nothing": (
        {"side_tree_end_apart": -0.01},
        "'side_tree_end_apart' .* a distance from 0 to 0.5 mm",
    ),
    "a distance above half a millimetre": (
        {"side_tree_end_twin": 0.51},
        "'side_tree_end_twin' .* a distance from 0 to 0.5 mm",
    ),
    "more than a turn round": (
        {"side_tree_end_turn_deg": 181.0},
        "'side_tree_end_turn_deg' .* an angle from 0 to 180 degrees",
    ),
    "more than a turn back": (
        {"side_tree_end_leave_deg": 181.0},
        "'side_tree_end_leave_deg' .* an angle from 0 to 180 degrees",
    ),
    "a vessel that widens where a branch went": (
        {"side_tree_lost_taper_um": -1.0},
        "'side_tree_lost_taper_um' .* a fall from 0 um per mm up",
    ),
    "an end without a lumen": (
        {"side_tree_taper_um": (0.0, 30.3)},
        "'side_tree_taper_um' .* a lumen above 0 um and a rise from 0 um per mm up",
    ),
    "a vessel that widens towards its end": (
        {"side_tree_taper_um": (21.0, -1.0)},
        "'side_tree_taper_um'",
    ),
    "no lumen at the avascular zone": (
        {"side_tree_zone_um": 0.0},
        "'side_tree_zone_um' .* a lumen above 0 um",
    ),
    "a vessel that widens towards the avascular zone": (
        {"side_tree_zone_rise_um": -1.0},
        "'side_tree_zone_rise_um' .* a rise from 0 um per mm up",
    ),
    "a stem that widens": ({"side_tree_stem_taper_um": -30.3}, "'side_tree_stem_taper_um'"),
    "a share of the stems": ({"stem_tip_share": 1.5}, "'stem_tip_share'"),
    "an unknown name": ({"side_tree_knee": 32.5}, "Unknown parameters"),
}


@pytest.mark.parametrize("fault", list(NO_VESSELS))
def test_numbers_with_which_no_vessels_are_drawn_under_side_trees_are_refused(
    fault: str, layers: Layers
) -> None:
    """A number of the rule with which it says nothing is refused by the name of its
    parameter, by the rule and by the door that a field asks before it has an eye
    (``side_tree_numbers``), in the same words; and so are ``stems`` 0 and what the rule of
    stems refuses. What the numbers may be at their bounds is taken."""
    params, words = NO_VESSELS[fault]
    nodes, _ = by_hand(TREE)
    said = []
    for refuses in (
        lambda: wiring.side_tree_numbers(params),
        lambda: wiring.drawn_with_side_trees(nodes, layers, params),
    ):
        with pytest.raises(ValueError, match=words) as refused:
            refuses()
        said.append(str(refused.value))
    assert said[0] == said[1]
    at_the_bounds = {
        **NOTHING_MORE,
        "side_tree_knee_powers": (10.0, 10.0),
        "side_tree_held_um": (9.0, 9.0),
        "side_tree_away": 0.499,
        "side_tree_away_mm": (0.0, 0.01),
        "side_tree_keep_um": 0.0,
        "side_tree_end_apart": 0.5,
        "side_tree_end_turn_deg": 180.0,
        "side_tree_end_leave_deg": 180.0,
        "side_tree_end_twin": 0.5,
        "side_tree_lost_taper_um": 0.0,
        "side_tree_zone_rise_um": 0.0,
        "side_tree_stem_taper_um": 0.0,
    }
    assert wiring.side_tree_numbers(at_the_bounds) == bed_params.parameters(at_the_bounds)
    assert len(wiring.drawn_with_side_trees(nodes, layers, at_the_bounds)) > 0
    assert wiring._FARTHEST_EDDY == plexus.PARAMS["retina_radius"]
    of_eddies = ("eddy", "eddy_mm", "eddy_within", "eddy_every")
    for values in (
        (1.5, 0.12, 16.0, 1.0),
        (0.0, 0.12, 0.0, 1e-9),
        (1.0, 0.12, 3.0, 0.1875),
        (1.5, 0.42, 2.6, 0.8487),
    ):
        taken = {f"side_tree_{name}": value for name, value in zip(of_eddies, values)}
        # by themselves: the turn about the fovea shears the tissue as well
        taken["side_tree_away"] = 0.0
        assert wiring.side_tree_numbers(taken) == bed_params.parameters(taken)


def shear_of_a_turn(away: float, away_mm: tuple[float, float]) -> float:
    """How much the turn about the fovea shears the tissue in the ring in which it fades, mm a
    mm, root mean square over places that lie there as densely everywhere: how much the angle
    to which the text of the rule brings a place changes with its distance from the fovea,
    times that distance."""
    p, (whole, gone) = {"side_tree_away": away, "side_tree_away_mm": away_mm}, away_mm
    far = whole + (np.arange(4_000) + 0.5) / 4_000 * (gone - whole)
    angle = 2.0 * math.pi * (np.arange(32) + 0.5) / 32
    far, angle = np.meshgrid(far, angle, indexing="ij")
    step = 1e-5 * (gone - whole)
    nearer, farther = (
        np.arctan2(*turned_by_the_text(at * np.cos(angle), at * np.sin(angle), p)[::-1])
        for at in (far - step, far + step)
    )
    shear = far * np.angle(np.exp(1j * (farther - nearer))) / (2.0 * step)
    return math.sqrt((far * shear**2).sum() / far.sum())


@pytest.mark.parametrize(
    "away, whole, eddy",
    ((0.3, 2.0, 0.0), (0.12, 1.0, 0.0), (0.307, 2.0, 0.75), (0.4, 0.5, 1.2)),
)
def test_a_turn_shears_the_tissue_no_more_than_eddies_may(
    away: float, whole: float, eddy: float
) -> None:
    """Between the two distances at which the turn about the fovea is whole and gone it shears
    the tissue, by the more the nearer they lie to each other, and a drawn vessel is straight
    from row to row. In the root mean square over that ring the shear is held to the 2 mm a mm
    to which that of the eddies is held, both together, as the root of the sum of their
    squares. The narrowest ring that keeps to that is found here by the map itself: one that is
    narrower by a hundredth is refused, and one that is as much wider is taken. A turn that
    fades from the fovea on shears no more however near the second distance is, and what does
    not turn shears nothing."""
    eddies = {
        "side_tree_eddy": eddy,
        "side_tree_eddy_mm": 0.42,
        "side_tree_eddy_every": 0.84,
    }
    by_eddies = eddy * 0.42 / 0.84 * math.sqrt(4.0 * math.pi / math.sqrt(3.0))
    narrow, wide = 1e-3, 10.0
    while wide - narrow > 1e-4 * narrow:
        width = math.sqrt(narrow * wide)
        together = math.hypot(shear_of_a_turn(away, (whole, whole + width)), by_eddies)
        narrow, wide = (width, wide) if together > 2.0 else (narrow, width)
    assert 0.02 < width < 5.0

    def numbers(first: float, second: float, turn: float = away) -> dict[str, Any]:
        return {**eddies, "side_tree_away": turn, "side_tree_away_mm": (first, second)}

    with pytest.raises(ValueError, match="'side_tree_away_mm' .* shears the tissue there by"):
        wiring.side_tree_numbers(numbers(whole, whole + 0.99 * width))
    for taken in (
        numbers(whole, whole + 1.01 * width),
        numbers(0.0, 1e-3),
        numbers(whole, whole + 1e-3, 0.0),
    ):
        assert wiring.side_tree_numbers(taken) == bed_params.parameters(taken)


@pytest.mark.parametrize("fault", list(NO_NODE_TABLES))
def test_a_node_table_of_which_no_vessels_can_be_drawn_under_side_trees_is_refused(
    fault: str, layers: Layers
) -> None:
    """What the rule of stems refuses of a node table and of a layer model, the rule under
    side trees refuses in the same words."""
    given, attrs, words = NO_NODE_TABLES[fault]
    nodes = pd.DataFrame(given)
    nodes.attrs.update(attrs)
    with pytest.raises(ValueError, match=words):
        wiring.drawn_with_side_trees(nodes, layers, {})
    no_layers: Any = {"lumen": 6.5}
    with pytest.raises(ValueError, match="from its layer model, a layers.Layers; got dict"):
        wiring.drawn_with_side_trees(by_hand(TREE)[0], no_layers, {})


def test_a_plan_with_side_trees_takes_the_rule_with_its_places_and_lumens(
    young_eye: Eye,
) -> None:
    """With ``side_trees`` 1 the plan of an eye makes its drawn table by the rule under side
    trees, with the layers and the parameters of the plan. Whatever rule is given or not, it
    holds the table against the places to which the meander moves the rows of the node
    table; a row that hangs on a root against the lumen that the law gives the row of the node
    table on whose segment it lies, and every other against the row on which it hangs.

    ``EyePlan.x``, ``y`` and ``radius`` are the place and the radius with which every row of
    the node table is drawn: the radius that of the drawn table for a kept row, and for any
    other what the law makes of its own. They are closed to writing. Without side trees they
    are those of the node table, under either rule. The node table keeps its own. A terminal
    whose row has no tissue site is named by the cell of the displaced node of its segment."""
    state, nodes = young_eye
    untouched = nodes.copy(deep=True)
    before = nodes["radius"].to_numpy().copy()
    plan = wiring.eye_plan(state, nodes, {"side_trees": 1})
    drawn = wiring.drawn_with_side_trees(nodes, plan.layers, plan.params)
    assert plan.drawn_record == drawn.attrs["drawn"]
    for name in DRAWN_COLUMNS[:-1]:
        assert plan.table[name].to_numpy().tobytes() == drawn[name].to_numpy().tobytes(), name
    law_of = ("side_tree_knee_um", "side_tree_knee_powers", "side_tree_held_um")
    law = wiring.steepened(before, *(UNDER_SIDE_TREES[name] for name in law_of))
    laid = places_by_the_text(nodes, law, plan.layers, UNDER_SIDE_TREES)
    assert plan.x == pytest.approx(laid[0], rel=0, abs=SOLVED)
    assert plan.y == pytest.approx(laid[1], rel=0, abs=SOLVED)
    kept = drawn["role"].to_numpy() == KEPT
    rows = drawn["node"].to_numpy()[kept]
    assert np.array_equal(plan.x[rows], drawn["x"].to_numpy()[kept])
    assert np.array_equal(plan.y[rows], drawn["y"].to_numpy()[kept])
    others = np.setdiff1d(np.arange(len(nodes)), rows)
    assert np.array_equal(plan.radius[rows], drawn["radius"].to_numpy()[kept], equal_nan=True)
    assert np.array_equal(plan.radius[others], law[others]) and len(others) > 3_000
    assert (plan.radius[rows] < law[rows]).sum() > 100
    for name in ("x", "y", "radius"):
        with pytest.raises(ValueError, match="read-only"):
            getattr(plan, name)[0] = 0.01
        for stems in (STEMS, EVERY_ROW):
            without = getattr(wiring.eye_plan(state, nodes, {"stems": stems}), name)
            assert np.array_equal(without, nodes[name], equal_nan=True), name
            assert not without.flags.writeable, name
    pd.testing.assert_frame_equal(nodes, untouched, check_exact=True)

    ends = plan.pathways["terminal"].to_numpy()
    site, segment = columns(plan.table, "site", "segment")
    ends = ends[site[ends] < 0]
    at = segment[ends]
    by_cell = tissue.hash_u64(
        tissue.seed_key(SEED),
        tissue.STREAMS["pathway"],
        nodes["vtype"].to_numpy()[at],
        *tissue.cell_names(plan.x[at], plan.y[at]),
    )
    names = plan.pathways.set_index("terminal")["name"][ends].to_numpy()
    assert len(ends) > 300 and np.array_equal(names, (by_cell >> np.uint64(1)).astype(int))

    # a rule of one's own is held against these places: those of the node table are none
    with pytest.raises(ValueError, match="at a row of the node table has its place"):
        wiring.eye_plan(state, nodes, {"side_trees": 1}, drawn_rule=wiring.drawn_table)

    def with_a_wide_row(role: int, on_a_root: bool, by: float) -> wiring.DrawnRule:
        """The rule with one row of a role ``by`` times as wide as it may be: as the row on
        which it hangs, or, on a root, as the law makes the lumen of its own."""

        def rule(table: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
            made = wiring.drawn_with_side_trees(table, layers, params)
            up = made["parent"].to_numpy()
            hangs = (made["role"] == role).to_numpy() & (up >= 0)
            hangs &= (up[np.maximum(up, 0)] < 0) == on_a_root
            one = int(np.flatnonzero(hangs)[-1])
            of_a_root = law[made["segment"][one]]
            made.loc[one, "radius"] = by * (
                of_a_root if on_a_root else made["radius"][up[one]]
            )
            return made

        return rule

    on_its_row = "no row is wider than the row on which it hangs"
    on_its_segment = "no row is wider than the row of the node table"
    for role, on_a_root, words in (
        (STEM, False, on_its_row),
        (KEPT, False, on_its_row),
        (KEPT, True, on_its_segment),
    ):
        too_wide, as_wide = (with_a_wide_row(role, on_a_root, by) for by in (1.001, 1.0))
        with pytest.raises(ValueError, match=words):
            wiring.eye_plan(state, nodes, {"side_trees": 1}, drawn_rule=too_wide)
        taken = wiring.eye_plan(state, nodes, {"side_trees": 1}, drawn_rule=as_wide)
        assert taken.drawn_record["rule"] == "stems with side trees"


#######################################
# The plan of an eye with stems       #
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


def crossing_pairs(
    nodes: pd.DataFrame, segments: pd.DataFrame, which: np.ndarray
) -> np.ndarray:
    """The pairs of the pieces ``which`` of a network that cross in the plane without a node
    in common, each with its two ends strictly on either side of the other: (n, 2) places
    in ``which``, the smaller first, in their order."""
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
    found = np.sort(np.column_stack([one, other])[crosses], axis=1)
    return found[np.lexsort((found[:, 1], found[:, 0]))]


def pieces_that_cross(nodes: pd.DataFrame, segments: pd.DataFrame, which: np.ndarray) -> int:
    """How many pairs of the pieces ``which`` of a network cross (``crossing_pairs``)."""
    return len(crossing_pairs(nodes, segments, which))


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
    one: str, other: str, fields_with_stems: dict[str, Network]
) -> None:
    """With stems as with every row drawn, every piece of a field whose middle lies in
    what another field saves is a piece of that field, to the last bit and with the
    same labels, the kept segments and the stems among them; a strand that both hold
    whole has one number, the layer grids agree and the terminal ring is one polygon.
    Held on the four fields of the design, pair by pair, in every bed and in the
    margins as in the fields proper: the bed of the nerve fibre layer, whose rule reads
    farthest, among them."""
    first, second = fields_with_stems[one], fields_with_stems[other]
    for network in (first, second):
        assert network[2]["drawn"]["rule"] == "stems"
        assert network[2]["parameters"]["fields"]["stems"] == 1
        assert (network[1]["role"] == STEM).sum() > 1500
    held_together(first, second)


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
