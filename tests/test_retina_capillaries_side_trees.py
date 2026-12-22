"""A field that is built with side trees (``side_trees`` 1).

With the parameter ``side_trees`` at 1 a field takes the side trees of its eye, the small
arterioles and venules that ``retina/side_trees.py`` grows once for an eye, keeps those of
its box and grows the superficial bed between them. The tests of the generator hold what a
forest is (``test_retina_side_trees.py``), and those of the places and of the fields hold
what the two modules make of the trees that they are told (``test_retina_places.py``,
``test_retina_fields.py``). Here a field is held as a whole, on the small field of the eye
of the session: 1.5 mm at (0.6137, -0.4051) of seed 12, under the default rule for what a
network draws, which is the one rule under which side trees are built.

The field is built once in the process of the tests, on a plan of its own that asks for
side trees: the plans of the session ask for none, and a field takes the parameters of
its plan. Held of that build: it is a network of the format and says what became of its
trees; its trees are those of the forest of the eye, piece for piece, in the graph and in
the files, and their leaves are leaves of the eye; nothing of it that is not drawn ends
blind or lies on no way in the field proper; the forest is grown once and kept with the
plan; and what a field with side trees cannot be built with is refused. Held without an
eye: the rule of the side trees and the dictionary of rules with which the net between
them is grown, as the parameters of the beds give them. In processes of their own the
same field with its blood, a second field that overlaps it, the same field from a fresh
process and the same field with a wider halo are built and held against it. And the field
is pinned, as the field without side trees is in ``test_retina_capillaries.py``.

The numbers of the side trees and of the net between them are start values, chosen by eye
on one field of one eye: nothing here says that such a bed looks like one of a retina.
What is pinned is to be measured again when a rule or a number of it is meant to change.
"""

import copy
import dataclasses
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from conftest import SMALL_FIELD, Eye, field_in_a_process
from reference import sources
from scipy.spatial import cKDTree
from test_retina_capillaries import (
    A_BED_MAY_MOVE_MM,
    THE_EYE_OF_THE_SMALL_FIELD,
    counted,
    network_of,
    node_table_of,
    sampled,
    whole_of,
)
from test_retina_capillaries_flow import balance, parts_of_the_solve
from test_retina_capillaries_rules import (
    OTHER_FIELD,
    files_of,
    held_together,
    tables_are_the_same,
)

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    beds,
    capillaries,
    fields,
    interchange,
    side_trees,
    wiring,
)
from vivarium_eye_vessels.vnv import capillary_anatomy

Network = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]

WITH_SIDE_TREES = {"side_trees": 1}
SUPERFICIAL = 1
KEPT = 0
ARTERIOLE, VENULE = (
    interchange.ROLES.index(name) for name in ("arteriole of a bed", "venule of a bed")
)
# The rules of a field with side trees that are no parameters, stated here a second time:
# how far a tree node and an asking point keep from the margin of the avascular zone (mm)
# and from the centre of the disc (disc radii), over what length of tree a node passes
# from the depth of its port to the superficial sheet and takes up the waviness of the
# tissue (mm), how many passes smooth the length of the trees that is taken off what the
# superficial bed is asked, and the longest drawn piece with which side trees are built
# (mm).
FROM_THE_ZONE, FROM_THE_DISC, BLEND, PASSES = 0.012, 1.05, 0.06, 18
LONGEST_DRAWN_PIECE = 0.017
# The parameters of the side trees and of the net between them: 19 names.
OF_THE_SIDE_TREES = tuple(
    name for name in bed_params.PARAMS if name.startswith(("side_tree", "net_"))
)
# The numbers of the rule of the side trees that the parameters of the beds give.
GIVEN_BY_PARAMETERS = {
    "port_every": "side_tree_port_every",
    "apart": "side_tree_apart",
    "forced_other": "side_tree_apart",
    "served": "side_tree_served",
    "lumen_lo_artery": "a1",
    "lumen_hi_artery": "side_tree_widest",
    "lumen_lo_vein": "v1",
    "lumen_hi_vein": "side_tree_widest",
    "lumen_unit": "side_tree_lumen_length",
}
# The eleven rules of a tip whose entry of the superficial bed a field with side trees
# takes from a parameter of its own, ``net_`` and the name of the rule, stated here a
# second time. The twelfth parameter of the net, ``net_life``, stands for ``life``.
RULES_OF_THE_NET = (
    "drive",
    "response",
    "seed_c",
    "seed_dev_deg",
    "third",
    "far",
    "far_even",
    "branch_mean",
    "align",
    "wobble_deg",
    "wobble_steps",
)
# Other values for everything that the dictionary of the net reads or sets, each of the
# kind of its default: the eleven rules with their three entries, the twelve parameters
# of the net, none equal to the entry in whose place it stands, the life of a tip, the
# two factors up to which a piece becomes wider by what it gathers, and the greatest
# gap of a seed candidate, which the net keeps.
OTHER_RULES_OF_A_TIP: dict[str, Any] = {
    "drive": (1.2, 0.6, 0.45),
    "response": (0.5, 0.6, 0.7),
    "seed_c": (0.2, 0.25, 0.35),
    "seed_dev_deg": (20.0, 40.0, 25.0),
    "third": (0.15, 0.35, 0.3),
    "far": (1.1, 1.2, 0.9),
    "far_even": (0.1, 0.4, 0.6),
    "branch_mean": (13.0, 10.0, 8.0),
    "align": (0.3, 0.25, 0.4),
    "wobble_deg": (5.0, 11.0, 13.0),
    "wobble_steps": (5, 3, 7),
    "net_drive": 0.5,
    "net_response": 0.8,
    "net_seed_c": 0.1,
    "net_seed_dev_deg": 30.0,
    "net_third": 0.2,
    "net_far": 0.95,
    "net_far_even": 0.3,
    "net_branch_mean": 6.0,
    "net_align": 0.2,
    "net_wobble_deg": 15.0,
    "net_wobble_steps": 2,
    "life": (10, 26),
    "net_life": (8, 20),
    "widest_venous": 1.6,
    "widest_arterial": 1.2,
    "greatest_gap": 0.3,
}
# What a field with side trees counts of its trees, in the order of its steps.
COUNTS_OF_A_FIELD = (
    "tree_nodes_kept",
    "trees_with_a_node_kept",
    "parts_without_their_foot",
    "nodes_in_parts_without_their_foot",
    "pieces",
    "tree_nodes_that_are_places",
    "tree_places_to_which_a_piece_of_the_bed_came",
    "tips_of_leaves",
    "tips_of_sides",
    "pieces_the_removal_took",
    "pieces_the_removal_left_standing",
    "pieces_the_last_step_took",
    "pieces_saved",
)


@pytest.fixture(scope="module")
def plan(capillary_eye: Eye) -> wiring.EyePlan:
    """The plan of the eye of the session for fields with side trees. The forest of the
    eye comes to it with the first field that is built on it."""
    return wiring.eye_plan(*capillary_eye, WITH_SIDE_TREES)


@pytest.fixture(scope="module")
def field(capillary_eye: Eye, plan: wiring.EyePlan) -> Any:
    """The build of the small field of the session with side trees, every stage made."""
    centre, side = SMALL_FIELD
    return capillaries._built(*capillary_eye, centre, side, plan=plan)


def ports_of(build: Any) -> np.ndarray:
    """For every tree node that a build keeps the drawn node of its box that is the port
    of its tree, -1 where the box has none: the drawn node of the kind of the tree at
    the place of the port, as 64-bit numbers."""
    drawn, forest = build.drawn, capillaries._side_trees_of_the_eye(build).forest
    at = {
        (float(x), float(y), int(vessel)): number
        for number, (x, y, vessel) in enumerate(zip(drawn.x, drawn.y, drawn.vtype))
    }
    of_tree = np.array(
        [
            at.get((float(x), float(y), int(vessel)), -1)
            for x, y, vessel in zip(forest.port_x, forest.port_y, forest.port_vtype)
        ]
    )
    return np.asarray(of_tree[forest.tree[build.side_trees.of_forest]])


def without_their_foot(build: Any) -> np.ndarray:
    """Which nodes of the graph of a build are tree nodes in a part of a tree without
    its foot: a tree node whose piece the box does not have, and every tree node that
    hangs on such a node."""
    trees = build.side_trees
    number = {int(node): k for k, node in enumerate(trees.node.tolist())}
    footless = np.zeros(len(trees.node), dtype=bool)
    for k, above in enumerate(trees.upper.tolist()):
        # a parent stands before its children
        footless[k] = above < 0 or (above in number and footless[number[above]])
    of_graph = np.zeros(len(build.graph.x), dtype=bool)
    of_graph[trees.node[footless]] = True
    return of_graph


def tree_pieces_in_the_files(build: Any) -> tuple[np.ndarray, np.ndarray]:
    """The rows of the segment table of a build that are pieces of side trees, and the
    vessel of the graph of each: found by the places of the two ends of every piece of
    the course of a tree vessel among the nodes of the files."""
    course = build.courses
    nodes, segments = build.result[0], build.result[1]
    place = np.column_stack([course.x, course.y, course.depth])
    pieces = np.flatnonzero(capillaries._of_side_trees(build)[course.vessel])
    saved = cKDTree(nodes[["x", "y", "depth"]].to_numpy())
    (far_a, at_a), (far_b, at_b) = (
        saved.query(place[ends[pieces]]) for ends in (course.a, course.b)
    )
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    code = np.minimum(a, b) * len(nodes) + np.maximum(a, b)
    order = np.argsort(code)
    mine = np.minimum(at_a, at_b) * len(nodes) + np.maximum(at_a, at_b)
    at = np.minimum(np.searchsorted(code[order], mine), len(code) - 1)
    found = (far_a == 0) & (far_b == 0) & (code[order][at] == mine)
    return order[at[found]], course.vessel[pieces[found]]


###########################################
# Without the parameter                   #
###########################################


def test_without_the_parameter_a_field_has_no_side_trees(
    small_field: Any, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Side trees are off by default. The small field of the session, which is built
    with the defaults, has none: its description has the keys that it had, without that
    of the side trees, and names the 19 parameters of the side trees and of the net
    between them with their defaults, which is all that the parameters change of a
    network while the switch is 0. And no forest is grown for such a field: the step of
    the side trees returns the build as it was given."""
    meta = small_field.result[2]
    assert bed_params.PARAMS["side_trees"] == 0 and small_field.params["side_trees"] == 0
    assert small_field.side_trees is None
    assert set(meta) == set(interchange.DESCRIPTION_KEYS) | {"drawn"}
    written = meta["parameters"]["fields"]
    assert len(OF_THE_SIDE_TREES) == 19 and "side_trees" in OF_THE_SIDE_TREES
    for name in OF_THE_SIDE_TREES:
        assert written[name] == json.loads(json.dumps(bed_params.PARAMS[name])), name
    assert set(written) == set(bed_params.PARAMS)

    def grown(*given: Any, **named: Any) -> None:
        raise AssertionError("a forest was grown for a field without side trees")

    monkeypatch.setattr(side_trees, "grow", grown)
    centre, side = SMALL_FIELD
    build = capillaries._begin(
        *capillary_eye, centre, side, None, None, small_field.plan, False, None
    )
    step = capillaries._STEPS.index(capillaries._side_trees_of_the_box)
    assert capillaries._STEPS[step + 1] is capillaries._superficial_bed
    for earlier in capillaries._STEPS[:step]:
        build = earlier(build)
    nodes, vessels = len(build.graph.x), len(build.graph.a)
    assert capillaries._side_trees_of_the_box(build) is build
    assert build.side_trees is None
    assert (len(build.graph.x), len(build.graph.a)) == (nodes, vessels)


def test_the_parameters_of_the_beds_give_the_rule_of_the_side_trees() -> None:
    """With the defaults of the beds the side trees of an eye are grown by the rule of
    their module as it stands, ``side_trees.Rule()``. Nine of its numbers follow the
    parameters of the beds: one tree to ``side_tree_port_every`` mm of drawn vessel,
    ``side_tree_apart`` between the two kinds for a grown node and for a forced one, a
    point served within ``side_tree_served``, the thinnest pieces ``a1`` and ``v1``
    capillary lumens and the widest those of ``side_tree_widest``, and the lumen growing
    from ``side_tree_lumen_length`` of tree beyond a piece."""
    given = capillaries._side_tree_rule(capillaries.parameters(WITH_SIDE_TREES))
    assert given == side_trees.Rule()
    assert set(GIVEN_BY_PARAMETERS) < {entry.name for entry in dataclasses.fields(given)}
    other = {
        "side_tree_port_every": 0.2,
        "side_tree_apart": 0.07,
        "side_tree_served": 0.05,
        "side_tree_widest": (3.0, 3.1),
        "side_tree_lumen_length": 0.03,
        "a1": 1.3,
        "v1": 1.5,
    }
    moved = capillaries._side_tree_rule(capillaries.parameters(other))
    assert moved == dataclasses.replace(
        side_trees.Rule(),
        port_every=0.2,
        apart=0.07,
        forced_other=0.07,
        served=0.05,
        lumen_lo_artery=1.3,
        lumen_hi_artery=3.0,
        lumen_lo_vein=1.5,
        lumen_hi_vein=3.1,
        lumen_unit=0.03,
    )


@pytest.mark.parametrize(
    "overrides", [{}, OTHER_RULES_OF_A_TIP], ids=["the defaults", "other values"]
)
def test_the_net_between_side_trees_is_grown_with_a_dictionary_of_its_own(
    overrides: dict[str, Any],
) -> None:
    """The superficial bed of a field with side trees is grown with a dictionary of
    parameters of its own, made of those of the build for that one bed. In it the entry
    of the superficial bed in each of eleven rules of a tip, the first of three, is the
    value of the parameter ``net_`` and the name of the rule, and the entries of the
    intermediate and of the deep bed are those of the build; the life of a tip is
    ``net_life``; and the two factors up to which a piece becomes wider by what it
    gathers, ``widest_venous`` and ``widest_arterial``, are 1, so that the arterioles
    and venules of the bed are its side trees. So the rules that the growth of a bed
    takes out of that dictionary for the superficial bed are those of the net.

    Every other parameter is that of the build, the greatest gap of a seed candidate
    among them, which acts in the middle of a field where trees are dense. And the
    parameters of the build are left as they are: the description of the network
    writes them, and the two deeper beds are grown with them.

    Held for the defaults and for one set of other values, without an eye. A field
    that is grown with another dictionary differs in the last digits of a few lumens or
    in a few seeds, which the pin of the small field sees only where it holds the field
    to the bit."""
    assert capillaries._RULES_OF_THE_NET == RULES_OF_THE_NET
    of_the_net = {name for name in bed_params.PARAMS if name.startswith("net_")}
    assert of_the_net == {f"net_{name}" for name in RULES_OF_THE_NET} | {"net_life"}
    assert set(RULES_OF_THE_NET) <= set(beds.BY_BED) and "life" not in beds.BY_BED
    p = capillaries.parameters({**WITH_SIDE_TREES, **overrides})
    assert all(p[name] == value for name, value in overrides.items())
    as_it_was = copy.deepcopy(p)
    between = capillaries._rules_between_side_trees(p)
    assert between is not p and p == as_it_was
    assert set(between) == set(p)

    for name in RULES_OF_THE_NET:
        rule, of_net = p[name], p[f"net_{name}"]
        assert len(rule) == 3 and between[name] == (of_net, rule[1], rule[2]), name
        assert type(between[name]) is tuple and rule[0] != of_net, name
    assert between["life"] == p["net_life"]
    if overrides:
        assert p["life"] != p["net_life"]
    for name in ("widest_venous", "widest_arterial"):
        assert between[name] == 1.0 and type(between[name]) is float, name
        assert p[name] > 1.0, name
    set_for_the_net = {*RULES_OF_THE_NET, "life", "widest_venous", "widest_arterial"}
    others = [name for name in p if name not in set_for_the_net]
    assert len(others) == len(p) - 14 > 150
    for name in others:
        assert between[name] == p[name], name
    assert between["greatest_gap"] == p["greatest_gap"] > 0.0

    # what the growth of a bed reads of it for the superficial bed
    of_bed = beds.rules(between, SUPERFICIAL)
    for name in RULES_OF_THE_NET:
        assert of_bed[name] == p[f"net_{name}"], name
    assert of_bed["life"] == p["net_life"] and of_bed["greatest_gap"] == p["greatest_gap"]
    assert of_bed["widest_venous"] == of_bed["widest_arterial"] == 1.0
    for deeper in (2, 3):
        for name in RULES_OF_THE_NET:
            assert beds.rules(between, deeper)[name] == beds.rules(p, deeper)[name], name


###########################################
# The small field with side trees         #
###########################################


def test_a_field_with_side_trees_is_a_network_of_the_format(
    field: Any, tmp_path: Path
) -> None:
    """The field is a network of the exchange format and comes back from its four
    files as it is. Its description has one key more than that of a field without side
    trees, ``side_trees``: the numbers of the rule that no parameter gives, the rules of
    the field that are no parameters, the way in which the trees of the box were taken
    ("by the node"), the record of the forest of the eye and the counts of the field.

    The counts say what became of the trees: every tree node that the box keeps has a
    piece but the first of a part without its foot; most kept nodes are places of the
    superficial bed; the leaves send two tips each and, with the default, no node sends
    one from its side; and what the removal took, what it left standing in the built
    box and what the last step took are counted apart from what the files hold."""
    nodes, segments, meta, layer_grid = field.result
    interchange.validate(nodes, segments, meta, layer_grid)
    assert set(meta) == set(interchange.DESCRIPTION_KEYS) | {"drawn", "side_trees"}
    assert list(meta)[-1] == "side_trees"
    written = meta["parameters"]["fields"]
    assert written["side_trees"] == 1 and written["stems"] == 1
    assert {name: written[name] for name in written if name != "side_trees"} == {
        name: json.loads(json.dumps(value))
        for name, value in bed_params.PARAMS.items()
        if name != "side_trees"
    }

    said = meta["side_trees"]
    assert json.loads(json.dumps(said)) == said
    assert list(said) == [
        "rule",
        "from_the_zone_mm",
        "from_the_disc_radii",
        "blend_mm",
        "take_off_passes",
        "trees_of_the_box",
        "forest",
        "field",
    ]
    rule = dataclasses.asdict(side_trees.Rule())
    assert set(said["rule"]) == set(rule) - set(GIVEN_BY_PARAMETERS)
    assert said["rule"] == {name: rule[name] for name in said["rule"]}
    assert len(rule) == 28 and len(said["rule"]) == 19
    assert said["from_the_zone_mm"] == FROM_THE_ZONE
    assert said["from_the_disc_radii"] == FROM_THE_DISC
    assert said["blend_mm"] == BLEND and said["take_off_passes"] == PASSES
    assert said["trees_of_the_box"] == "by the node"

    of_eye = capillaries._side_trees_of_the_eye(field)
    forest = said["forest"]
    assert forest["tree_nodes"] == len(of_eye.forest.x) > 200_000
    assert forest["trees"] == len(of_eye.forest.port_x) > 3_000
    assert forest["trees"] == forest["trees_at_ends"] + forest["trees_at_sides"]
    assert forest["fine_axes_mm"] == list(field.state["params"]["fine_axes"])
    assert forest["longest_tree_mm"] == of_eye.longest == of_eye.forest.along.max()
    assert 0.3 < forest["longest_tree_mm"] <= bed_params.PARAMS["halo"]

    counts = said["field"]
    assert tuple(counts) == COUNTS_OF_A_FIELD
    assert all(type(count) is int and count >= 0 for count in counts.values())
    trees = field.side_trees
    assert counts == trees.record
    assert counts["tree_nodes_kept"] == len(trees.node) > 10_000
    assert counts["tree_nodes_kept"] == counts["pieces"] + counts["parts_without_their_foot"]
    assert counts["pieces"] == int((trees.upper >= 0).sum())
    footless = int(without_their_foot(field).sum())
    assert counts["nodes_in_parts_without_their_foot"] == footless
    assert 0 < counts["parts_without_their_foot"] <= footless < 0.1 * len(trees.node)
    assert 0 < counts["trees_with_a_node_kept"] <= forest["trees"]
    assert 0.9 * len(trees.node) < counts["tree_nodes_that_are_places"] <= len(trees.node)
    reached = counts["tree_places_to_which_a_piece_of_the_bed_came"]
    assert 1_000 < reached < counts["tree_nodes_that_are_places"]
    leaves = int(trees.as_places.leaf.sum())
    assert 1_000 < counts["tips_of_leaves"] <= 2 * leaves
    assert counts["tips_of_leaves"] % 2 == 0 and counts["tips_of_sides"] == 0
    standing = int(capillaries._of_side_trees(field).sum())
    assert standing == counts["pieces"] - counts["pieces_the_removal_took"]
    assert 0 < counts["pieces_the_removal_took"] < 0.1 * counts["pieces"]
    assert counts["pieces_the_removal_left_standing"] <= standing
    assert counts["pieces_saved"] <= standing - counts["pieces_the_last_step_took"]
    assert 1_000 < counts["pieces_saved"]

    interchange.save(tmp_path / "field", nodes, segments, meta, layer_grid)
    back = interchange.load(tmp_path / "field")
    pd.testing.assert_frame_equal(back[0], nodes, check_exact=True)
    pd.testing.assert_frame_equal(back[1], segments, check_exact=True)
    assert back[2] == meta


def test_the_side_trees_of_a_field_are_those_of_the_forest_of_its_eye(field: Any) -> None:
    """In the graph of the field every tree node that the box keeps stands where the
    forest of the eye has it, to the bit. A node at 0.06 mm and more from its port along
    its tree has the depth of the superficial sheet as the fields give it; a nearer one
    lies between the depth of its port and that of the sheet by its share of that
    length; and its share of the waviness of the tissue is that share, 1 at the most,
    times the share that a node of the superficial bed takes at its place. The first
    node of a tree hangs on the drawn node of its port, which is of the kind of the
    tree.

    The places of the superficial bed are told which of the kept nodes are leaves, and
    a leaf is a leaf of the eye: a node that has no child in the whole forest. Where
    the border of the box cuts a tree, a kept node whose children all lie outside the
    box has no child among the kept nodes and is no leaf all the same, so it sends no
    tips of a leaf: the build has such nodes, and none of them is told as a leaf.

    A piece of a side tree runs to its node from the node before, with half the lumen
    that the forest gives the node for its radius, the kind of its tree, the label of
    the superficial bed, the role of an arteriole or of a venule of a bed, the name of
    its node and no pathway. So it is in the files: every piece of a tree that the
    files hold has that lumen and those labels, belongs to no pathway and to no segment
    of the node table, and has a strand as every vessel that is not drawn; and but for
    a few, the pieces of those two roles in the superficial bed are pieces of side
    trees."""
    graph, trees, of_box = field.graph, field.side_trees, field.fields
    of_eye = capillaries._side_trees_of_the_eye(field)
    forest, kept, node = of_eye.forest, trees.of_forest, trees.node
    assert (np.diff(kept) > 0).all() and (np.diff(node) == 1).all()
    assert node[0] == len(field.drawn.x)
    x, y = graph.x[node], graph.y[node]
    assert np.array_equal(x, forest.x[kept]) and np.array_equal(y, forest.y[kept])
    x0, x1, y0, y1 = of_box.padded_box
    assert ((x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)).all()
    inside = (forest.x >= x0) & (forest.x <= x1) & (forest.y >= y0) & (forest.y <= y1)
    assert int(inside.sum()) == len(kept)

    along = forest.along[kept]
    share = np.minimum(along / BLEND, 1.0)
    sheet = of_box.depth(SUPERFICIAL, x, y)
    port = ports_of(field)
    near = along < BLEND
    assert 1_000 < near.sum() < 0.3 * len(kept) and (port[near] >= 0).all()
    assert np.array_equal(graph.depth[node][~near], sheet[~near])
    at_port = graph.depth[np.maximum(port, 0)]
    assert np.array_equal(
        graph.depth[node][near], (at_port + share * (sheet - at_port))[near]
    )
    assert (np.abs(graph.depth[node][near] - sheet[near]) > 1e-6).sum() > 100
    assert np.array_equal(graph.warp[node], share * of_box.warp_share(x, y))
    first = forest.parent[kept] < 0
    assert first.sum() > 300 and np.array_equal(trees.upper[first], port[first])
    assert np.array_equal(field.drawn.vtype[port[first]], forest.vtype[kept][first])
    # every other node with a piece hangs on the node of its parent
    number = np.full(len(forest.x), -1, dtype=np.int64)
    number[kept] = node
    above = number[np.maximum(forest.parent[kept], 0)]
    assert np.array_equal(
        trees.upper[~first], np.where(above[~first] >= 0, above[~first], -1)
    )
    # a leaf is a leaf of the eye: a node without a child in the whole forest. A kept
    # node whose children the box does not keep is none, though no child of it stands
    # in the graph
    has_parent = forest.parent >= 0
    children = np.bincount(forest.parent[has_parent], minlength=len(forest.x))
    told = trees.as_places
    assert told.leaf.dtype == bool and np.array_equal(told.leaf, children[kept] == 0)
    assert np.array_equal(told.node, node) and 1_000 < told.leaf.sum() < len(kept)
    is_kept = np.zeros(len(forest.x), dtype=bool)
    is_kept[kept] = True
    kept_children = np.bincount(forest.parent[has_parent & is_kept], minlength=len(forest.x))
    cut_off = (children[kept] > 0) & (kept_children[kept] == 0)
    assert cut_off.sum() > 0 and not told.leaf[cut_off].any()

    of_trees = capillaries._of_side_trees(field)
    lumen, kind = np.full(len(graph.x), np.nan), np.zeros(len(graph.x), dtype=np.int64)
    name = np.zeros(len(graph.x), dtype=np.uint64)
    lumen[node], kind[node], name[node] = (
        of_eye.lumen[kept],
        forest.vtype[kept],
        forest.name[kept],
    )
    end = graph.b[of_trees]
    assert of_trees.sum() > 10_000
    assert np.array_equal(graph.radius[of_trees], 0.5 * lumen[end])
    assert np.array_equal(graph.kind[of_trees], kind[end])
    assert set(np.unique(kind[end]).tolist()) == {ARTERY, VEIN}
    assert (graph.bed[of_trees] == SUPERFICIAL).all()
    assert np.array_equal(
        graph.role[of_trees], np.where(kind[end] == ARTERY, ARTERIOLE, VENULE)
    )
    assert np.array_equal(graph.name[of_trees], name[end])
    assert (graph.pathway[of_trees] == -1).all() and (graph.segment[of_trees] == -1).all()
    # the lumens are those of the forest of the eye, in capillary lumens of this eye: no
    # piece is wider than the widest of the rule, and but for a tree that leaves a thin
    # drawn vessel none is thinner than the thinnest
    thinnest = bed_params.PARAMS["a1"] * field.lumen
    assert (2 * graph.radius[of_trees] >= thinnest * (1 - 1e-12)).mean() > 0.9
    assert 2 * graph.radius[of_trees].max() <= 2.72 * field.lumen * (1 + 1e-12)

    rows, vessels = tree_pieces_in_the_files(field)
    segments = field.result[1]
    assert len(np.unique(rows)) == len(rows) > 3_000
    assert len(np.unique(vessels)) == trees.record["pieces_saved"]
    assert of_trees[vessels].all()
    for column, held in (
        ("radius", graph.radius),
        ("role", graph.role),
        ("kind", graph.kind),
    ):
        assert np.array_equal(segments[column].to_numpy()[rows], held[vessels]), column
    assert (segments["bed"].to_numpy()[rows] == SUPERFICIAL).all()
    assert (segments["pathway"].to_numpy()[rows] == -1).all()
    assert (segments["tree_segment"].to_numpy()[rows] == -1).all()
    assert (segments["strand"].to_numpy()[rows] >= 0).all()
    of_the_roles = np.isin(segments["role"].to_numpy(), (ARTERIOLE, VENULE))
    of_the_roles &= segments["bed"].to_numpy() == SUPERFICIAL
    assert len(rows) <= of_the_roles.sum() <= len(rows) + 0.01 * len(rows)
    # no piece of a part of a tree without its foot is in the files
    assert without_their_foot(field).sum() > 100
    assert not without_their_foot(field)[graph.b[vessels]].any()


def test_nothing_of_a_field_with_side_trees_ends_blind_or_lies_on_no_way(field: Any) -> None:
    """In the field proper no vessel that is not drawn ends blind and none lies on no
    way from a drawn artery to a drawn vein, the pieces of the side trees among them: a
    side tree to which no capillary came is a dead branch, which the removal takes
    where it is within its reach, and the last step takes what still ends blind.

    The removal leaves nothing standing in what the field saves. In the built box
    beyond it, where a tree stands without the vessels about it, it can leave a branch
    that is wider than its reach, and lists it as it does in every field: in this build
    some strands with pieces of side trees among them, which the description counts
    apart. The vessels of this field that are not drawn hang together as one part
    which reaches the border of what is saved, so nothing is said here of parts that a
    network holds whole."""
    found = capillary_anatomy.without_a_way(network_of(field))
    assert found["vessels"] > 1_500
    for name in (
        "blind_ends",
        "islands",
        "on_no_way",
        "arteries_only",
        "veins_only",
        "neither",
    ):
        assert found[name] == 0, name
    assert found["on_no_way_mm"] == 0.0
    removed = field.result[2]["removed"]
    assert removed["strands"] > 100 and removed["widest_branch_mm"] <= 0.5
    assert removed["left_saved"]["pieces"] == 0 and removed["left_saved"]["length_mm"] == 0.0
    assert removed["smaller_box"]["pieces"] == 0
    counts = field.side_trees.record
    left = removed["left_built"]
    assert (left["strands"] == 0) == (left["length_mm"] == 0.0)
    assert counts["pieces_the_removal_left_standing"] == 0 or left["strands"] > 0
    assert counts["pieces_the_last_step_took"] <= counts["pieces_the_removal_left_standing"]


def test_a_field_with_side_trees_and_its_blood_is_the_field_without(
    field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """Asked for its flow, the field with side trees has the nodes, the pieces, the
    lumens and the labels that it has without: nothing but the three columns of the
    blood and the entry of the description that says how they were solved differs. The
    field with its blood is built in a process of its own and read from its files, so
    that one build of the field stands in the process of the tests and no second.

    The solve reads the two tables of the network. A side tree is solved with the beds,
    as every piece is that is no kept segment: the roots of the solve are the nodes at
    which such a piece stands on a kept segment, the ports of the trees on kept vessels
    among them. Blood is kept at every node of the solve that is no root to 1e-7 of what
    passes through it. A part that reaches no node of a kept vein in what is saved has
    no flow and is counted: such parts lie at the border of what the field saves, where
    the square cuts trees and capillaries, and none lies in the field proper. No piece
    of a part of a tree without its foot is in the tables at all: such a part lies in
    the built box beyond what is saved, which another test of this file holds."""
    centre, side = SMALL_FIELD
    field_in_a_process(
        capillary_eye_file, centre, side, tmp_path / "blood", WITH_SIDE_TREES, flow=True
    )
    nodes, segments, meta, layer_grid = interchange.load(tmp_path / "blood")
    bare_nodes, bare_segments, bare_meta, bare_grid = field.result
    blood = ["flow", "speed"]
    pd.testing.assert_frame_equal(
        nodes.drop(columns="pressure"), bare_nodes.drop(columns="pressure"), check_exact=True
    )
    pd.testing.assert_frame_equal(
        segments.drop(columns=blood), bare_segments.drop(columns=blood), check_exact=True
    )
    assert list(meta) == list(bare_meta)
    assert {name: meta[name] for name in meta if name != "flow"} == {
        name: bare_meta[name] for name in bare_meta if name != "flow"
    }
    assert list(layer_grid) == list(bare_grid)
    for name, surface in bare_grid.items():
        assert np.array_equal(layer_grid[name], surface), name
    assert field.flow is None and bare_meta["flow"]["solved"] is False
    assert bare_segments["flow"].isna().all() and meta["flow"]["solved"] is True
    interchange.validate(nodes, segments, meta, layer_grid)

    flow, role, bed = (segments[name].to_numpy() for name in ("flow", "role", "bed"))
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    made, known = role != KEPT, np.isfinite(flow)
    assert known[~made].all() and known.mean() > 0.97
    # a part with a node of a kept vein is solved whole, and a part without one not at all
    count, part = parts_of_the_solve(nodes, segments)
    on_vein = np.zeros(len(nodes), dtype=bool)
    veins = ~made & (segments["kind"].to_numpy() == VEIN)
    on_vein[a[veins]] = True
    on_vein[b[veins]] = True
    drained = np.zeros(count, dtype=bool)
    drained[part[made & (on_vein[a] | on_vein[b])]] = True
    assert np.array_equal(known[made], drained[part[made]])
    unsolved = meta["flow"]["unsolved"]
    assert unsolved["parts"] == int((~drained).sum()) > 0
    assert unsolved["pieces"] == int((made & ~known).sum()) < 0.01 * len(segments)
    # what is not solved lies at the border of what is saved, pieces of trees among it
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    half = side / 2 + bed_params.PARAMS["margin"]
    from_the_border = np.minimum(
        half - np.abs((x[a] + x[b]) / 2 - centre[0]),
        half - np.abs((y[a] + y[b]) / 2 - centre[1]),
    )
    assert from_the_border[made & ~known].max() < 0.25 < bed_params.PARAMS["margin"]
    of_trees = np.isin(role, (ARTERIOLE, VENULE)) & (bed == SUPERFICIAL)
    assert known[of_trees].mean() > 0.99

    # the ports of trees on kept vessels are roots, and there are more roots for them
    roots = meta["flow"]["roots"]
    arterial = [root for root in roots if root["vessel"] == ARTERY]
    assert len(arterial) > 30 and len(roots) - len(arterial) > 30
    assert all(root["solved_mmhg"] is not None for root in arterial)
    leaving, through = balance(nodes, segments)
    is_root = np.zeros(len(nodes), dtype=bool)
    is_root[[root["node"] for root in roots]] = True
    inner = (through > 1e-12) & ~is_root
    assert inner.sum() > 10_000
    assert (np.abs(leaving[inner]) <= 1e-7 * through[inner]).all()
    assert 0 < meta["flow"]["largest_imbalance"] < 1e-7
    speed = segments["speed"].to_numpy()
    assert np.array_equal(
        speed[known],
        np.abs(flow[known]) / (np.pi * segments["radius"].to_numpy()[known] ** 2),
    )


def test_the_forest_of_an_eye_is_grown_once_and_kept_with_its_plan(
    field: Any, plan: wiring.EyePlan, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The side trees of an eye are grown when the first field with side trees is built
    on its plan, and are kept with the plan: a second field on that plan reads them and
    grows none. What is kept is closed to writing, the forest, its lumens and what the
    fields read of its pieces; the lumens are those that the generator gives the forest
    with the capillary lumen of the eye and the radii of the ports; and the trees stand
    on the fine mesh, away from the avascular zone and from the nerve head.

    The fields of the second box are told the pieces of all the trees of the eye, as
    those of the first were: at the tree nodes that both boxes hold, the superficial bed
    is asked the same length in both, to the last bit, and less than fields that were
    told of no tree ask there."""
    of_eye = capillaries._side_trees_of_the_eye(field)
    forest = of_eye.forest
    assert isinstance(forest, side_trees.Forest) and of_eye.rule == side_trees.Rule()
    held = [of_eye.lumen, of_eye.from_x, of_eye.from_y, of_eye.children]
    held += [getattr(forest, name) for name in ("x", "y", "parent", "vtype", "name", "along")]
    for array in held:
        assert not array.flags.writeable
        with pytest.raises(ValueError, match="read-only"):
            array[0] = array[0]
    assert all(len(array) == len(forest.x) for array in held)

    # the other end of a piece is the node before, or the port; and a leaf has no child
    has_parent = forest.parent >= 0
    before = np.maximum(forest.parent, 0)
    assert np.array_equal(of_eye.from_x[has_parent], forest.x[before][has_parent])
    assert np.array_equal(of_eye.from_y[has_parent], forest.y[before][has_parent])
    assert np.array_equal(of_eye.from_x[~has_parent], forest.port_x[forest.tree[~has_parent]])
    assert np.array_equal(of_eye.from_y[~has_parent], forest.port_y[forest.tree[~has_parent]])
    children = np.bincount(forest.parent[has_parent], minlength=len(forest.x))
    assert np.array_equal(of_eye.children, children) and children.max() <= 2
    long = np.hypot(forest.x - of_eye.from_x, forest.y - of_eye.from_y)
    assert long.max() < 0.02 and of_eye.longest == forest.along.max()
    assert of_eye.fine_axes == tuple(
        float(axis) for axis in field.state["params"]["fine_axes"]
    )

    # where the trees stand
    anat, (axis_x, axis_y) = field.state["anat"], of_eye.fine_axes
    assert ((forest.x / axis_x) ** 2 + (forest.y / axis_y) ** 2 < 1.0).all()
    disc = np.hypot(forest.x - anat["disc"][0], forest.y - anat["disc"][1])
    assert disc.min() > FROM_THE_DISC * anat["disc_radius"]
    zone = field.layers.zone_radius(np.arctan2(forest.y, forest.x))
    assert (np.hypot(forest.x, forest.y) > zone).all()

    # the lumens: those of the generator, for the capillary lumen of this eye and the
    # radii of the ports among the drawn vessels of the whole fine mesh
    whole = fields.drawn(plan, (-axis_x, axis_x, -axis_y, axis_y), plan.params)
    assert len(whole.x) == field.result[2]["side_trees"]["forest"]["drawn_nodes"]
    assert np.array_equal(whole.x[forest.port_node], forest.port_x)
    again = side_trees.lumens(
        forest, field.lumen, whole.radius[forest.port_node], of_eye.rule
    )
    assert np.array_equal(of_eye.lumen, again) and np.isfinite(of_eye.lumen).all()
    assert of_eye.lumen.max() <= 2.72 * field.lumen * (1 + 1e-12)
    # a tree that leaves a thin drawn vessel is as thin as that vessel lets it be, below
    # the thinnest of the rule: the pieces of most trees are not
    for vessel, least in ((ARTERY, "a1"), (VEIN, "v1")):
        thin = bed_params.PARAMS[least] * field.lumen
        of_kind = of_eye.lumen[forest.vtype == vessel]
        assert 0.75 < (of_kind >= thin * (1 - 1e-12)).mean() < 1.0

    def grown(*given: Any, **named: Any) -> None:
        raise AssertionError("the side trees of the eye were grown a second time")

    monkeypatch.setattr(side_trees, "grow", grown)
    centre, side = OTHER_FIELD
    build = capillaries._begin(*capillary_eye, centre, side, None, None, plan, False, None)
    step = capillaries._STEPS.index(capillaries._side_trees_of_the_box)
    for made in capillaries._STEPS[: step + 1]:
        build = made(build)
    assert capillaries._side_trees_of_the_eye(build) is of_eye
    assert build.side_trees is not None and build.side_trees is not field.side_trees
    assert plan.kept(capillaries._KEPT_WITH_THE_PLAN, lambda: None) is of_eye

    # the fields of that box were told the pieces of every tree of the eye: at the tree
    # nodes that both boxes hold the superficial bed is asked the same length in both, to
    # the bit, and less than fields of that box ask that were told of no tree
    def holds(of_box: Any) -> np.ndarray:
        x0, x1, y0, y1 = of_box.padded_box
        return (forest.x > x0) & (forest.x < x1) & (forest.y > y0) & (forest.y < y1)

    both = np.flatnonzero(holds(build.fields) & holds(field.fields))
    at = forest.x[both], forest.y[both]
    told = build.fields.length(SUPERFICIAL, *at)
    assert len(both) > 10_000 and (told >= 0.0).all()
    assert np.array_equal(told, field.fields.length(SUPERFICIAL, *at))
    untold = fields.BedFields(plan, build.drawn, build.box, build.params)
    bare = untold.length(SUPERFICIAL, *at)
    assert (told <= bare).all() and (told < bare).mean() > 0.99
    assert (bare - told).mean() > 5.0


def test_a_tree_node_whose_port_the_box_does_not_have_is_a_fault_of_the_build(
    field: Any, plan: wiring.EyePlan, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first node of a tree hangs on the drawn node of its port, and a node nearer
    to its port along its tree than 0.06 mm reads its depth there: the drawn vessels of
    a box have to hold the port of every such node that the box keeps. In every build
    that was made they do. A build in which they did not would be a fault of the package
    and none of what it was given: it ends with an error that says how many nodes were
    found and which of the two they are, before a node of a tree comes into the graph."""
    centre, side = SMALL_FIELD
    step = capillaries._STEPS.index(capillaries._side_trees_of_the_box)
    forest = capillaries._side_trees_of_the_eye(field).forest
    kept = field.side_trees.of_forest
    firsts = int((forest.parent[kept] < 0).sum())
    near = int((forest.along[kept] < BLEND).sum())
    assert 300 < firsts < near < len(kept)

    def begun() -> Any:
        build = capillaries._begin(
            *capillary_eye, centre, side, None, None, plan, False, None
        )
        for made in capillaries._STEPS[:step]:
            build = made(build)
        return build

    ports = capillaries._ports_of_the_box

    def no_port(*given: Any) -> np.ndarray:
        return np.full_like(ports(*given), -1)

    monkeypatch.setattr(capillaries, "_ports_of_the_box", no_port)
    build = begun()
    nodes = len(build.graph.x)
    assert nodes == len(build.drawn.x)
    with pytest.raises(RuntimeError) as fault:
        capillaries._side_trees_of_the_box(build)
    assert str(fault.value).startswith(f"{firsts} first nodes of side trees lie in the box")
    assert "their ports are no drawn nodes of the box" in str(fault.value)
    assert len(build.graph.x) == nodes and build.side_trees is None

    # with no first node among those that are kept, the nodes near their ports are found
    cut = side_trees.cut_by_node

    def no_first(*given: Any) -> dict[str, Any]:
        found = dict(cut(*given))
        found["first"] = np.zeros_like(found["first"])
        return found

    monkeypatch.setattr(side_trees, "cut_by_node", no_first)
    build = begun()
    with pytest.raises(RuntimeError) as fault:
        capillaries._side_trees_of_the_box(build)
    assert str(fault.value).startswith(f"{near} nodes of side trees lie nearer to their port")
    assert "along the tree than 0.06 mm" in str(fault.value)
    assert len(build.graph.x) == nodes and build.side_trees is None


###########################################
# What is refused                         #
###########################################


def test_a_halo_below_the_longest_side_tree_is_refused(
    field: Any, capillary_eye: Eye
) -> None:
    """A part of a tree whose foot lies outside the built box stands in that box without
    its foot, and such a part must not reach what a field saves. A node of it lies no
    farther inside the box than the tree is long, so a field whose halo is smaller than
    the longest side tree of its eye along its course is refused, by the name of the
    parameter and with that length; a halo of that length is taken."""
    state, table = capillary_eye
    centre, side = SMALL_FIELD
    of_eye = capillaries._side_trees_of_the_eye(field)
    assert 0.5 < of_eye.longest < bed_params.PARAMS["halo"]

    def with_halo(halo: float) -> wiring.EyePlan:
        made = wiring.eye_plan(state, table, {**WITH_SIDE_TREES, "halo": halo})
        made.kept(capillaries._KEPT_WITH_THE_PLAN, lambda: of_eye)
        return made

    short = round(of_eye.longest - 0.1, 3)
    with pytest.raises(ValueError) as refused:
        capillaries.network(state, table, centre, side, plan=with_halo(short))
    message = str(refused.value)
    assert f"Parameter 'halo' of the capillary beds is {short} mm" in message
    assert f"reaches {of_eye.longest:.3f} mm along its course" in message
    # the refusal is that of the step of the side trees: a halo of the length is taken
    build = capillaries._begin(
        state, table, centre, side, None, None, with_halo(of_eye.longest), False, None
    )
    step = capillaries._STEPS.index(capillaries._side_trees_of_the_box)
    for made in capillaries._STEPS[: step + 1]:
        build = made(build)
    assert build.side_trees is not None
    # without side trees a halo of that size is a halo as any other
    assert capillaries.check_field(state, centre, side, {"halo": short}) > 0.0


def test_side_trees_of_another_fine_mesh_are_refused(field: Any, capillary_eye: Eye) -> None:
    """The side trees of an eye are grown on its fine mesh, and a plan keeps them for
    the fields of one growth state: a field whose growth state has other half axes of
    the fine mesh than those on which the kept trees were grown is refused, and the
    message gives both."""
    state, table = capillary_eye
    centre, side = SMALL_FIELD
    of_eye = capillaries._side_trees_of_the_eye(field)
    wider = (of_eye.fine_axes[0] + 0.5, of_eye.fine_axes[1])
    other = wiring.eye_plan(state, table, WITH_SIDE_TREES)
    other.kept(
        capillaries._KEPT_WITH_THE_PLAN, lambda: dataclasses.replace(of_eye, fine_axes=wider)
    )
    with pytest.raises(ValueError) as refused:
        capillaries.network(state, table, centre, side, plan=other)
    message = str(refused.value)
    assert "The side trees that this plan keeps were grown on a fine mesh" in message
    assert str(wider) in message and str(of_eye.fine_axes) in message
    assert "state['params']['fine_axes']" in message


def test_side_trees_are_refused_with_every_row_of_the_node_table_drawn(
    capillary_eye: Eye,
) -> None:
    """Side trees are built with stems only. With every row of the node table drawn
    (``stems`` 0) a field with side trees is refused, by the names of the two
    parameters and with the reason: where a field is asked for, where it is checked
    before an eye is grown, and where it is given a plan that was made so. Each of the
    two parameters alone is taken, and the parameters themselves refuse neither."""
    state, table = capillary_eye
    centre, side = SMALL_FIELD
    both = {"side_trees": 1, "stems": 0}
    assert bed_params.parameters(both)["side_trees"] == 1
    refusal = "Parameter 'side_trees' of the capillary beds is 1 and parameter 'stems' is 0"
    with pytest.raises(ValueError, match=refusal):
        capillaries.network(state, table, centre, side, both)
    with pytest.raises(ValueError, match="side trees are built with stems only"):
        capillaries.check_field(state, centre, side, both)
    made_so = wiring.eye_plan(state, table, both)
    with pytest.raises(ValueError, match=refusal):
        capillaries.network(state, table, centre, side, plan=made_so)
    with pytest.raises(ValueError, match=refusal):
        capillaries.network(state, table, centre, side, both, plan=made_so)
    for alone in ({"side_trees": 1}, {"stems": 0}, {"side_trees": 0, "stems": 0}):
        assert capillaries.check_field(state, centre, side, alone) > 0.0


@pytest.mark.parametrize(
    "name, value, words",
    [
        ("tree_piece", 0.018, "is at most 0.017 mm where a field is built with side trees"),
        ("tree_piece", 0.05, "is at most 0.017 mm where a field is built with side trees"),
        ("side_tree_port_every", 0.0, "is a length above 0 mm, like 0.14"),
        ("side_tree_port_every", -0.14, "is a length above 0 mm, like 0.14"),
        ("side_tree_lumen_length", 0.0, "is a length above 0 mm, like 0.025"),
        ("side_tree_apart", -0.01, "is a distance from 0 mm up, like 0.06"),
        ("side_tree_served", -0.055, "is a distance from 0 mm up, like 0.055"),
        ("side_tree_widest", (1.0, 2.72), "each not below the thinnest piece of its kind"),
        ("side_tree_widest", (2.59, 1.4), "each not below the thinnest piece of its kind"),
        ("side_tree_sprout_every", -0.1, "is a length from 0 mm up, 0 for no tip"),
        (
            "side_tree_sprout_every",
            1e-320,
            "got 1e-320, with which the share of the tree nodes that send such a tip, "
            "the step of a tree (0.01 mm) over it, is no finite number",
        ),
    ],
)
def test_a_field_with_side_trees_refuses_what_no_forest_is_grown_with(
    name: str, value: Any, words: str, capillary_eye: Eye
) -> None:
    """A number with which the side trees of an eye cannot be grown is refused by the
    name of its parameter, where a field is asked for and where it is checked, before
    anything is built: drawn pieces of more than 0.017 mm, for which the generator of
    the side trees does not keep a tree from crossing a drawn vessel; a length that is
    not above 0; a distance below 0; and a widest piece that is thinner than the
    thinnest of its kind. So is a length of tree to one tip from its side that is above
    0 and so small that the share of the tree nodes which send such a tip, the step of
    a tree over it, is no finite number: the places of the superficial bed would refuse
    that share when the field is built, and name no parameter. Without side trees the
    same value is not read, and the field is checked as it was."""
    state, table = capillary_eye
    centre, side = SMALL_FIELD
    assert LONGEST_DRAWN_PIECE == capillaries._LONGEST_PIECE_UNDER_TREES
    assert bed_params.PARAMS["tree_piece"] <= LONGEST_DRAWN_PIECE
    asked = {**WITH_SIDE_TREES, name: value}
    for refuses in (
        lambda: capillaries.check_field(state, centre, side, asked),
        lambda: capillaries.network(state, table, centre, side, asked),
    ):
        with pytest.raises(ValueError) as refused:
            refuses()
        assert f"Parameter {name!r} of the capillary beds" in str(refused.value)
        assert words in str(refused.value)
    assert capillaries.check_field(state, centre, side, {name: value}) > 0.0


def test_the_longest_drawn_piece_under_side_trees_is_taken_at_its_bound(
    capillary_eye: Eye,
) -> None:
    """Drawn pieces of exactly 0.017 mm are taken with side trees, and so is a tip from
    the side of a tree every so many mm (``side_tree_sprout_every``), which the default
    leaves out."""
    state, _ = capillary_eye
    centre, side = SMALL_FIELD
    for taken in ({"tree_piece": LONGEST_DRAWN_PIECE}, {"side_tree_sprout_every": 0.5}):
        assert (
            capillaries.check_field(state, centre, side, {**WITH_SIDE_TREES, **taken}) > 0.0
        )


def test_the_parameters_of_a_field_are_asked_without_an_eye(
    capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``check_parameters`` is the door of the parameters of a field for whoever has no
    eye yet. It refuses what ``check_field`` refuses of the parameters, in the same
    words: what the parameters of the beds themselves refuse, a margin or a halo below
    0, a longest piece that is no length, and under the switch every row drawn, drawn
    pieces that are too long, and a number of the side trees with which no forest is
    grown or no share of the sides is a finite number. It takes what a field takes,
    None for the defaults among it, and returns nothing. What only a build finds it
    takes as ``check_field`` does: a wrong value of a rule of the net, and a halo that
    may be below the longest side tree of an eye. And it builds nothing: no plan is
    made, no drawn vessel is cut, no forest and no bed is grown."""
    state, _ = capillary_eye
    centre, side = SMALL_FIELD

    def not_to_be_asked(*given: Any, **more: Any) -> None:
        raise AssertionError("the door of the parameters builds nothing")

    for module, name in (
        (wiring, "eye_plan"),
        (fields, "drawn"),
        (side_trees, "grow"),
        (beds, "grow_bed"),
    ):
        monkeypatch.setattr(module, name, not_to_be_asked)

    no_dictionary: Any = 0.4
    refused: list[tuple[Any, str]] = [
        ({"margin": -0.1}, "Parameter 'margin' of the capillary beds is a distance from 0"),
        ({"halo": -1.5}, "Parameter 'halo' of the capillary beds is a distance from 0 mm up"),
        ({"piece": 0.0}, "Parameter 'piece' of the capillary beds is a length above 0 mm"),
        ({"hallo": 1.0}, "Unknown parameters"),
        ({"side_trees": 2}, "side_trees"),
        ({"margin": "0.4"}, "margin"),
        (no_dictionary, "given as a dictionary of overrides"),
        ({"side_trees": 1, "stems": 0}, "side trees are built with stems only"),
        ({**WITH_SIDE_TREES, "tree_piece": 0.018}, "Parameter 'tree_piece' of the capillary"),
        ({**WITH_SIDE_TREES, "side_tree_port_every": 0.0}, "is a length above 0 mm, like"),
        ({**WITH_SIDE_TREES, "side_tree_apart": -0.01}, "is a distance from 0 mm up, like"),
        ({**WITH_SIDE_TREES, "side_tree_widest": (1.0, 2.72)}, "each not below the thinnest"),
        ({**WITH_SIDE_TREES, "side_tree_sprout_every": -0.1}, "is a length from 0 mm up, 0"),
        ({**WITH_SIDE_TREES, "side_tree_sprout_every": 1e-320}, "is no finite number"),
    ]
    for params, words in refused:
        with pytest.raises(ValueError) as of_a_field:
            capillaries.check_field(state, centre, side, params)
        with pytest.raises(ValueError, match=words) as without_an_eye:
            capillaries.check_parameters(params)
        assert str(without_an_eye.value) == str(of_a_field.value), params

    in_force = capillaries.parameters()
    taken: list[Any] = [
        None,
        {},
        in_force,
        {"halo": 0.0, "margin": 0.0},
        {"stems": 0},
        WITH_SIDE_TREES,
        {**in_force, **WITH_SIDE_TREES},
        {**WITH_SIDE_TREES, "tree_piece": LONGEST_DRAWN_PIECE},
        {**WITH_SIDE_TREES, "side_tree_sprout_every": 0.5},
        # what only a build finds: a rule of the net that the growth of a bed refuses,
        # and a halo that the longest side tree of an eye may reach beyond
        {**WITH_SIDE_TREES, "net_drive": -1.0},
        {**WITH_SIDE_TREES, "halo": 0.3},
    ]
    for params in taken:
        assert capillaries.check_parameters(params) is None
        if params is not None:
            assert capillaries.check_field(state, centre, side, params) > 0.0
    # a field off the fine mesh is none of the parameters: the door of a field refuses it
    with pytest.raises(ValueError, match="finely meshed part"):
        capillaries.check_field(state, (13.0, 3.0), 3.0, {})


###########################################
# In processes of their own               #
###########################################


def test_two_fields_with_side_trees_hold_the_same_tissue(
    field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """A second field of the eye that overlaps the small field, built with side trees
    in a process of its own, holds the pieces of the small field where both save
    tissue: every piece is in both with its two ends and its lumen to the last bit and
    with its labels, the pieces of the side trees and the capillaries between them
    among them, no strand that both hold whole has two numbers, the layer grids agree
    and both give the same terminal ring. That process is given no plan: it grows the
    forest of the eye for itself, so the trees of an eye are the same from every
    process, and a field takes from them what its own box holds."""
    centre, side = OTHER_FIELD
    told = field_in_a_process(
        capillary_eye_file, centre, side, tmp_path / "other", WITH_SIDE_TREES
    )
    other = interchange.load(tmp_path / "other")
    print(f"\nthe field took {told['seconds']:.0f} s and {told['peak_bytes'] / 2**20:.0f} MB")
    assert other[2]["side_trees"]["forest"] == field.result[2]["side_trees"]["forest"]
    assert other[2]["side_trees"]["field"] != field.result[2]["side_trees"]["field"]
    held_together(other, field.result)
    trees = np.isin(other[1]["role"].to_numpy(), (ARTERIOLE, VENULE))
    assert (trees & (other[1]["bed"].to_numpy() == SUPERFICIAL)).sum() > 2_000


def test_a_field_with_side_trees_is_the_same_bytes_from_another_process(
    field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """The four files of the small field with side trees are byte for byte the same
    from this process, where the forest of the eye was kept with a plan, and from a
    fresh process that hashes its text otherwise and grows the forest for itself:
    nothing in the growth of a forest or in a build with it depends on the order of a
    set or a dictionary, or on what was built before."""
    interchange.save(tmp_path / "here", *field.result)
    centre, side = SMALL_FIELD
    field_in_a_process(
        capillary_eye_file,
        centre,
        side,
        tmp_path / "apart",
        WITH_SIDE_TREES,
        PYTHONHASHSEED="4242",
    )
    here = files_of(tmp_path / "here")
    assert all(len(held) > 10_000 for held in here.values())
    for ending, held in files_of(tmp_path / "apart").items():
        assert held == here[ending], ending


def test_a_wider_halo_saves_the_same_network_with_side_trees(
    field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """Built with a halo of 2.0 mm, in a process of its own, the small field with side
    trees saves the network that it saves with the default halo of 1.5 mm, to the last
    bit: the wider box keeps more trees, has more parts of trees without their foot and
    grows more of every bed, and what the field saves does not change.

    This holds the reach of growth on one field, as the tests of the reach do without
    side trees, and it holds what the length that the trees take off the superficial
    bed is made for: the same bits in every box. Under side trees the superficial bed is
    asked little wherever trees are dense, so its seed candidates have wide gaps in the
    middle of a field and not only where a bed fades. Counted once for this field: of
    685 candidates of the superficial bed in the box of the default halo three have a
    gap above the greatest gap of 0.5 mm, the widest 0.79 mm, and of 865 in the wider
    box four; the held gaps decide four other candidates otherwise than gaps that are
    not held would, the same four in both boxes, two of them in what the field saves.
    So the field is built where the bound on the gap acts under side trees: built with
    ``greatest_gap`` 0 it is another network, with 86 pieces that only one of the two
    has (counted once). It does not show what the bound is for: with ``greatest_gap`` 0
    the two halos saved one network too, because the candidate that the wider box alone
    holds decides none. A field in which a wider box decides a seed otherwise without
    the bound is held without side trees (``test_retina_capillaries_rules.py``). Under
    side trees one was looked for once, on the seed candidates of the superficial bed
    of eleven eyes, and not found (``docs/model.md``, 12.15): a search outside the
    tests, and no proof."""
    centre, side = SMALL_FIELD
    wide_halo = 2.0
    told = field_in_a_process(
        capillary_eye_file,
        centre,
        side,
        tmp_path / "wide",
        {**WITH_SIDE_TREES, "halo": wide_halo},
    )
    wide, default = interchange.load(tmp_path / "wide"), field.result
    print(f"\nthe field took {told['seconds']:.0f} s and {told['peak_bytes'] / 2**20:.0f} MB")
    assert wide[2]["field"]["built_beyond"] == wide_halo
    assert default[2]["field"]["built_beyond"] == bed_params.PARAMS["halo"] == 1.5
    assert bed_params.PARAMS["greatest_gap"] == 0.5
    assert len(wide[2]["pathways"]) > len(default[2]["pathways"])
    tables_are_the_same(wide, default)
    for entry in ("saved_length_mm", "saved_share", "left_saved"):
        assert wide[2]["removed"][entry] == default[2]["removed"][entry], entry
    mine, theirs = default[2]["side_trees"], wide[2]["side_trees"]
    assert theirs["forest"] == mine["forest"]
    for name in ("tree_nodes_kept", "parts_without_their_foot", "tips_of_leaves"):
        assert theirs["field"][name] > mine["field"][name], name
    assert theirs["field"]["pieces_saved"] == mine["field"]["pieces_saved"]


###########################################
# The small field with side trees, pinned #
###########################################

# The small field of the eye of the fixtures with side trees as the package builds it,
# under the default rule for what a network draws: measured where numpy computes as it
# did when the reference networks were made, on the eye of ``THE_EYE_OF_THE_SMALL_FIELD``.
# ``whole`` is ``whole_of`` the field and the rest ``counted`` of it, both of
# ``test_retina_capillaries.py``. To be measured again, and said to be, when a rule or a
# number of the side trees, of the net between them or of the beds is meant to change.
THE_SMALL_FIELD_WITH_SIDE_TREES: dict[str, Any] = {
    "whole": "b6a9758bfb0da662fe578dfb0773627452e61f301bdb96634272f04ec2229c46",
    "nodes": 37056,
    "pieces_by_role": [1223, 602, 3104, 3118, 607, 227, 165, 26990, 265, 277, 1054, 1131],
    "length_by_bed_mm": [12.8235161, 137.78328, 123.410022, 103.408882, 22.8429263],
    "radius_by_role_um": [
        14.2522224,
        7.42732682,
        4.44361622,
        5.70193533,
        5.92912739,
        6.73492019,
        8.3919815,
        3.10232628,
        3.0505818,
        3.1973787,
        3.23813778,
        3.26101077,
    ],
}
# ``sampled`` of that field: two pieces of every role, the places of their nodes to a
# tenth of a nanometre and their lumens to a tenth of a femtometre.
PIECES_OF_THE_SMALL_FIELD_WITH_SIDE_TREES = """
+0.7689123503 -1.3908750561 +0.0309727297 +0.7610000661 -1.3819996234 +0.0311469397 0.0132816505098 0 1 2
+1.3047365683 +0.4488848947 +0.0336093709 +1.3035580220 +0.4385768540 +0.0335144918 0.0123495490817 0 1 2
+0.5167119943 -0.7596657800 +0.0431306511 +0.5091470997 -0.7615480621 +0.0431306511 0.0062190317072 1 1 1
+1.1085687292 -0.8425625621 +0.0305047070 +1.1036111577 -0.8368173828 +0.0304182082 0.0118519520045 1 1 2
+0.1720532818 -1.4981021389 +0.0683611963 +0.1790284585 -1.5084129779 +0.0617203764 0.0083484326930 2 1 1
+0.8383687353 -0.8499740006 +0.0705124723 +0.8447169665 -0.8537397659 +0.0728323122 0.0039324663650 2 1 1
+0.5082187711 +0.0779846816 +0.0259890003 +0.5144571951 +0.0681432386 +0.0231052757 0.0045771329823 3 1 2
+1.1052249237 +0.2081953015 +0.0703306756 +1.1114307093 +0.2050978590 +0.0675414712 0.0045771329823 3 1 2
+0.3085380193 +0.4620544549 +0.0582906023 +0.3103676812 +0.4599046683 +0.0703906007 0.0070913327894 4 4 1
+1.0188817056 +0.1409129542 +0.0757115515 +1.0196844854 +0.1399106967 +0.0636516146 0.0070913327894 4 4 1
+0.2146503509 +0.6047081080 +0.0609802062 +0.2176233147 +0.6041080543 +0.0716988048 0.0056408329007 5 4 2
+1.0032264565 -0.7977274850 +0.0596745485 +1.0038845654 -0.7961143130 +0.0481773480 0.0056408329007 5 4 2
+0.6946678087 +0.6250647975 +0.1506527753 +0.7024667773 +0.6273540759 +0.1502022021 0.0085464374397 6 3 2
+1.1433375878 +0.2938710927 +0.1561879695 +1.1511742263 +0.2869946032 +0.1567418398 0.0089737593117 6 3 2
+0.4285119013 -0.8311625075 +0.0991231076 +0.4369937082 -0.8336027758 +0.0954536853 0.0026070390674 7 2 3
+1.1002480590 -0.6045677144 +0.1303284757 +1.1104223323 -0.6052002365 +0.1236790313 0.0025524185112 7 2 3
-0.1804122922 +0.2853151769 +0.0395182395 -0.1752080059 +0.2927387575 +0.0402509663 0.0031563870469 8 1 3
+0.1592477310 -0.2583344059 +0.0382650466 +0.1646450545 -0.2529925413 +0.0380224020 0.0026636164715 8 1 3
-0.1203994003 +0.4098394149 +0.0678248286 -0.1114014010 +0.4125128687 +0.0671661957 0.0035401599665 9 3 3
+0.2281728104 +0.3679822752 +0.0470079334 +0.2367016114 +0.3725265393 +0.0474358477 0.0030623433920 9 2 3
+1.2751952241 +0.7129230083 +0.0100000000 +1.2904474500 +0.7127497066 +0.0100000000 0.0030245310365 10 0 3
+1.5511168755 -0.6236711245 +0.0360157947 +1.5586440661 -0.6284127128 +0.0445871413 0.0030615537408 10 0 3
+0.4130562824 -1.4924857738 +0.1092029145 +0.4166428006 -1.4869613958 +0.1178265731 0.0027621357855 11 4 3
+1.0558414417 -1.5499546169 +0.1218178628 +1.0558414417 -1.5499546169 +0.1315660778 0.0036769000255 11 4 3
"""


def test_the_small_field_with_side_trees_is_the_field_that_is_pinned(
    field: Any, capillary_eye: Eye
) -> None:
    """The small field with side trees is held as it is, so that a change of what a
    field with side trees is, is seen: the forest of the eye and its lumens, the trees
    that the box keeps, their depth, the tips of their leaves, the rules of the net
    between them, the length that the trees take off the superficial bed, and what
    every later step makes of all of it.

    Where numpy computes as it did when the numbers were taken and the eye that is
    grown here is the eye of that machine in every digit of its node table
    (``THE_EYE_OF_THE_SMALL_FIELD``), every count is the pinned one, lengths and lumens
    are the pinned ones to their last stored digit, every stored piece is in the field
    and the hash of what is whole in it is the stored one. Everywhere else the field is
    held within tolerances, as the field without side trees is: its nodes, its pieces
    by role, its length by bed and the mean lumen of every role near the pinned ones,
    and of the stored pieces, two of every role, all but two at most in it. These
    tolerances are twice those of the field without side trees. They were held once,
    on one machine: in a process whose numpy was told to leave its code beyond AVX2
    unused (the features that ``reference.other_environment.numpy_features_beyond_avx2``
    names) and that grew the eye itself, the eye had another node table, with the same
    number of rows, and the field had 37,058 nodes against 37,056; its pieces by role
    moved by 5 at the most, its length by bed by 0.051 mm at the most and the mean
    lumen of a role by 4.8e-4 of itself at the most, and all 24 stored pieces were in
    it; and the tests of this file passed in such a process, the 26 that it then had.
    That is one measurement and no bound. The trees of an eye follow its drawn
    vessels, so a node table with a node more or fewer moves the trees about that node
    with the capillaries: how far a field then lies from the pinned one is not known,
    and a machine with another kernel of the linear algebra library was not measured."""
    made = field.result
    nodes, segments = made[0], made[1]
    pinned, found = THE_SMALL_FIELD_WITH_SIDE_TREES, counted(made)
    by_role = np.array(pinned["pieces_by_role"])
    assert found["nodes"] == pytest.approx(pinned["nodes"], rel=4e-3)
    moved = np.abs(np.array(found["pieces_by_role"]) - by_role)
    assert (moved <= np.maximum(10, 0.02 * by_role)).all()
    assert found["length_by_bed_mm"] == pytest.approx(
        pinned["length_by_bed_mm"], rel=1e-2, abs=2 * A_BED_MAY_MOVE_MM
    )
    assert found["radius_by_role_um"] == pytest.approx(pinned["radius_by_role_um"], rel=4e-3)

    lines = PIECES_OF_THE_SMALL_FIELD_WITH_SIDE_TREES.strip().splitlines()
    stored = np.array([line.split() for line in lines], dtype=float)
    assert len(stored) == 2 * np.count_nonzero(by_role)
    assert np.array_equal(np.unique(stored[:, 7]), np.flatnonzero(by_role))
    tree = cKDTree(nodes[["x", "y", "depth"]].to_numpy())
    (far_a, node_a), (far_b, node_b) = tree.query(stored[:, :3]), tree.query(stored[:, 3:6])
    a, b, radius, role, label, kind = (
        segments[name].to_numpy() for name in ("a", "b", "radius", "role", "bed", "kind")
    )
    in_order = a * len(nodes) + b
    assert (np.diff(in_order) > 0).all()
    at = np.minimum(np.searchsorted(in_order, node_a * len(nodes) + node_b), len(a) - 1)
    there = (in_order[at] == node_a * len(nodes) + node_b) & (
        np.maximum(far_a, far_b) <= 1.1e-9
    )
    there &= np.abs(radius[at] - stored[:, 6]) <= 1.1e-12
    for labels, column in ((role, 7), (label, 8), (kind, 9)):
        there &= labels[at] == stored[:, column]
    assert there.sum() >= len(stored) - 2

    eye = node_table_of(capillary_eye)
    print(f"\nnumpy computes as {sources.environment()[:16]}, the node table is {eye[:16]}")
    if sources.in_reference_environment() and eye == THE_EYE_OF_THE_SMALL_FIELD:
        assert there.all() and np.array_equal(sampled(made)[:, 7:], stored[:, 7:])
        assert found["nodes"] == pinned["nodes"] and found["pieces_by_role"] == list(by_role)
        for name in ("length_by_bed_mm", "radius_by_role_um"):
            assert found[name] == pytest.approx(pinned[name], rel=1e-8), name
        assert whole_of(made) == pinned["whole"]
