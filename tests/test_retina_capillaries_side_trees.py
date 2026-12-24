"""A field that is built with side trees (``side_trees`` 1).

With the parameter ``side_trees`` at 1 a field draws the vessels of the node table by a rule
of its own, takes the side trees of its eye, the small arterioles and venules that
``retina/side_trees.py`` grows once for an eye, keeps those of its box, and has its
superficial bed laid in lines between them by ``retina/lines.py``; the two deeper beds are
grown as in every field. What a forest is and what a bed in lines is, the tests of the two
modules hold (``test_retina_side_trees.py``, ``test_retina_lines.py``), and what the drawn
table, the plan, the fields and the layers make of side trees those of these modules
(``test_retina_drawn_table.py``, ``test_retina_wiring.py``, ``test_retina_fields.py``,
``test_retina_layers.py``). Here a field is held as a whole.

Two fields of the eye of the session, seed 12, are read. The *small field*, 1.5 mm at
(0.6137, -0.4051), is built in a process of its own, and its build is read from a file with
every stage: the side trees of a whole eye take about 0.4 GB while they grow, which the
process of the tests is not to carry. It is given the layers that belong to side trees
(``layers.SIDE_TREE_LAYERS``); every other field here says nothing of its layers. The
*little field*, 0.4 mm at (0.25, 0.1), is built in the process of the tests, on the same eye
with a fine mesh that is made small, so that its forest is small; what a field hands to the
modules that grow the trees and lay the beds is written down while it is built.

Held of the small field: it is a network of the format and says what became of its trees;
its trees are those of the forest of the eye, node for node and piece for piece, in the
graph and in the files; its drawn vessels stand where the plan of the eye has them, beside
the segments of the node table, and thin towards the ends from which side trees go on; its
terminal ring lies on the line from arrival to arrival, the arrivals are joined to it, and
it has gaps; the label of its avascular zone is the innermost closed way of its vessels;
nothing of the field that is not drawn ends blind or lies on no way in the field proper. In processes of their own the same field with its blood, a second field that
overlaps it and the same field with a wider halo are built and held against it. And the
field is pinned, as the field without side trees is in ``test_retina_capillaries.py``.

The numbers of the side trees and of the lines were set on one field of one eye. Nothing
here says that such a bed looks like one of a retina. What is pinned is to be measured again
when a rule or a number of it is meant to change.
"""

import dataclasses
import inspect
import json
import os
import pickle
import subprocess
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from conftest import PEAK_OF_A_PROCESS, SMALL_FIELD, Eye, field_in_a_process
from reference import sources
from scipy import ndimage
from scipy.spatial import cKDTree
from test_retina_capillaries import (
    A_BED_MAY_MOVE_MM,
    THE_EYE_OF_THE_SMALL_FIELD,
    counted,
    fingerprint,
    network_of,
    node_table_of,
    ring_of,
    sampled,
    whole_of,
    whole_parts,
)
from test_retina_capillaries_flow import (
    balance,
    parts_of_the_solve,
    pressures_of_the_trees,
)
from test_retina_capillaries_rules import (
    OTHER_FIELD,
    files_of,
    first_alone,
    same_tissue,
    tables_are_the_same,
)

import vivarium_eye_vessels
from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    beds,
    capillaries,
    fields,
    interchange,
    layers,
    lines,
    places,
    side_trees,
    tissue,
    wiring,
)
from vivarium_eye_vessels.vnv import capillary_anatomy

WITH_SIDE_TREES = {"side_trees": 1}
SUPERFICIAL, INTERMEDIATE, DEEP = 1, 2, 3
PASSING, DRAINING, FEEDING = 0, 1, 2
CAPILLARY = 3
KEPT = 0
ARTERIOLE, VENULE, CAPILLARY_OF_A_BED, RING = (
    interchange.ROLES.index(name)
    for name in (
        "arteriole of a bed",
        "venule of a bed",
        "capillary of a bed",
        "terminal ring",
    )
)
# The rules of a field with side trees that are no parameters, stated here a second time:
# how far a tree node and a line keep from the centre of the disc (disc radii), over what
# length of tree a node passes from the depth of its port to the superficial sheet and takes
# up the waviness of the tissue (mm), how many passes smooth the length of the trees that is
# taken off what the superficial bed is asked, how near an arrival is joined to a node of the
# terminal ring (mm), how long a stretch of the ring is that has a capillary or none (mm) and
# how near an arrival every stretch has one (mm), and the longest drawn piece with which side
# trees are built (mm).
TREES_FROM_THE_DISC, LINES_FROM_THE_DISC, BLEND, PASSES = 1.05, 1.03, 0.06, 18
TO_THE_RING, STRETCH, BY_AN_ARRIVAL = 0.03, 0.10, 0.04
LONGEST_DRAWN_PIECE = 0.017
# Three parameters of the terminal ring, with their defaults, a second time: its lumen
# (capillary lumens), how far outside the declared outline the vessels arrive (mm), and the
# share of it that has no capillary.
RING_LUMEN, RING_FARTHER, RING_BROKEN = 0.916, 0.015, 0.18
# The layers that belong to side trees, a second time.
THE_LAYERS: dict[str, Any] = {
    "sheet_level": 1.0,
    "rise_svp": (0.69, 60.0, 0.0),
    "rise_icp": (0.0, 90.0, 32.0),
    "icp_blend": (32.0, 30.0),
    "rise_dcp": (0.0, 90.0, 40.0),
}
# The numbers of a field with side trees: those of its drawn vessels and of its trees, whose
# names begin alike, and those of the lines of its superficial bed.
OF_THE_TREES = tuple(name for name in bed_params.PARAMS if name.startswith("side_tree_"))
OF_THE_LINES = tuple(name for name in bed_params.PARAMS if name.startswith("line_"))
# What a field with side trees counts of its trees, in the order of its steps.
COUNTS_OF_A_FIELD = (
    "tree_nodes_kept",
    "trees_with_a_node_kept",
    "parts_without_their_foot",
    "nodes_in_parts_without_their_foot",
    "pieces",
    "ring_pieces_left_out",
    "arrivals_joined_to_the_ring",
    "pieces_the_removal_took",
    "pieces_the_removal_left_standing",
    "pieces_the_last_step_took",
    "pieces_saved",
)
# The little field: the half axes of the fine mesh that is made small for it, its centre and
# side, and its parameters.
LITTLE_MESH = (1.3, 1.2)
LITTLE_FIELD = ((0.25, 0.1), 0.4)
LITTLE_PARAMS = {"side_trees": 1, "margin": 0.1, "halo": 0.5, "side_tree_farthest": 0.5}
# A field of half a millimetre that is built without side trees.
A_PLAIN_FIELD = ((2.0, 0.6), 0.5)

# What a process of its own runs to build a field with side trees, on the layers that belong
# to them as it hands them over, while numpy raises, and to pickle the build with every
# stage. It is given where the package lies, the file of the eye, the file of the build, the
# centre and the side of the field. The eye is not written a second time, nor the bed of the
# nerve fibre layer, which no test reads.
BUILD_IN_A_PROCESS = (
    """
import json, pickle, sys, time
sys.path.insert(0, sys.argv[1])
import numpy as np
from vivarium_eye_vessels.retina import capillaries, wiring
np.seterr(all="raise")
with open(sys.argv[2], "rb") as file:
    state, table = pickle.load(file)
centre, side = (float(sys.argv[4]), float(sys.argv[5])), float(sys.argv[6])
start = time.perf_counter()
layers = capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS)
plan = wiring.eye_plan(state, table, {"side_trees": 1}, layers)
build = capillaries._built(state, table, centre, side, plan=plan)
seconds = time.perf_counter() - start
build.state = build.table = build.nerve_fibre = None
with open(sys.argv[3], "wb") as file:
    pickle.dump(build, file, protocol=pickle.HIGHEST_PROTOCOL)
"""
    + PEAK_OF_A_PROCESS
    + """
print(json.dumps({"seconds": seconds, "peak_bytes": peak}))
"""
)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


def built_in_a_process(eye: Path, centre: tuple[float, float], side: float, to: Path) -> Any:
    """The build of a field with side trees of a pickled eye, made in a fresh process and
    read from the file ``to``, which is taken away again: it has about 90 MB. The growth
    state and the node table of the eye are not in it."""
    package = Path(os.path.abspath(vivarium_eye_vessels.__file__)).parents[1]
    arguments = [package, eye, to, centre[0], centre[1], side]
    run = subprocess.run(
        [
            sys.executable,
            "-c",
            BUILD_IN_A_PROCESS,
            *(str(argument) for argument in arguments),
        ],
        capture_output=True,
        text=True,
        timeout=900,
    )
    assert run.returncode == 0, (run.stdout + run.stderr)[-3000:]
    told = json.loads(run.stdout.strip().splitlines()[-1])
    print(f"\nthe field took {told['seconds']:.0f} s and {told['peak_bytes'] / 2**20:.0f} MB")
    with open(to, "rb") as file:
        build = pickle.load(file)
    to.unlink()
    return build


@pytest.fixture(scope="module")
def field(
    capillary_eye: Eye, capillary_eye_file: Path, tmp_path_factory: pytest.TempPathFactory
) -> Any:
    """The build of the small field with side trees, every stage made, from a process of its
    own, with the growth state and the node table of the session in it."""
    to = tmp_path_factory.mktemp("with_side_trees") / "build.pkl"
    build = built_in_a_process(capillary_eye_file, *SMALL_FIELD, to)
    build.state, build.table = capillary_eye
    return build


@dataclasses.dataclass(frozen=True)
class Little:
    """The little field: its build with every stage, its growth state, the eye of the session
    as it was before (``fingerprint``), and by the name of a function what the build gave it
    at every call, its arguments by their names, with what it was given back under
    ``returned``."""

    build: Any
    state: dict[str, Any]
    eye_before: str
    asked: dict[str, list[dict[str, Any]]]


def noted(function: Callable[..., Any], calls: list[dict[str, Any]]) -> Callable[..., Any]:
    """A function that does what ``function`` does and writes down in ``calls`` what it was
    given, by the names of its arguments, and what it gave back."""
    names = inspect.signature(function)

    def in_its_place(*given: Any, **named: Any) -> Any:
        held = names.bind(*given, **named)
        held.apply_defaults()
        returned = function(*given, **named)
        calls.append({**held.arguments, "returned": returned})
        return returned

    return in_its_place


@pytest.fixture(scope="module")
def little(capillary_eye: Eye) -> Little:
    """The little field, built once while numpy raises. The growth state is that of the
    session with other half axes of its fine mesh, and is not changed."""
    state, table = capillary_eye
    on_a_little_mesh = {**state, "params": {**state["params"], "fine_axes": LITTLE_MESH}}
    before = fingerprint(capillary_eye)
    noting = ((side_trees, "grow"), (lines, "lay"), (beds, "grow_bed"))
    asked: dict[str, list[dict[str, Any]]] = {name: [] for _, name in noting}
    with pytest.MonkeyPatch.context() as patch, np.errstate(all="raise"):
        for module, name in noting:
            patch.setattr(module, name, noted(getattr(module, name), asked[name]))
        plan = wiring.eye_plan(on_a_little_mesh, table, LITTLE_PARAMS)
        build = capillaries._built(on_a_little_mesh, table, *LITTLE_FIELD, plan=plan)
    return Little(build, on_a_little_mesh, before, asked)


def forest_of(build: Any) -> side_trees.Forest:
    """The side trees of the eye of a build, as its plan keeps them."""
    return capillaries._side_trees_of_the_eye(build).forest


def kept_of_the_forest(build: Any) -> np.ndarray:
    """The numbers in the forest of the eye of the tree nodes that lie in the box on which
    the beds of a build are grown, its border included, in the order of the forest."""
    forest, (x0, x1, y0, y1) = forest_of(build), build.fields.padded_box
    inside = (forest.x >= x0) & (forest.x <= x1) & (forest.y >= y0) & (forest.y <= y1)
    return np.flatnonzero(inside)


def ports_of(build: Any) -> np.ndarray:
    """For every tree node that a build keeps the drawn node of its box that is the port of
    its tree, -1 where the box has none: the drawn node of the kind of the tree at the place
    of the port, as 64-bit numbers."""
    drawn, forest = build.drawn, forest_of(build)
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
    return np.asarray(of_tree[forest.tree[kept_of_the_forest(build)]])


def without_their_foot(build: Any) -> np.ndarray:
    """Which of the tree nodes that a build keeps lie in a part of a tree without its foot:
    a node that is no first node of its tree and whose parent the build does not keep, and
    every node that hangs on such a node."""
    forest, kept = forest_of(build), kept_of_the_forest(build)
    footless = np.zeros(len(forest.x), dtype=bool)
    is_kept = np.zeros(len(forest.x), dtype=bool)
    is_kept[kept] = True
    parent = forest.parent
    for node in kept.tolist():
        # a parent stands before its children
        above = int(parent[node])
        footless[node] = above >= 0 and (not is_kept[above] or footless[above])
    return footless[kept]


def tree_vessels(build: Any) -> tuple[np.ndarray, np.ndarray]:
    """The vessels of the graph of a build that are pieces of side trees, and for each the
    tree node at its end, as a number among the nodes that the build keeps: a vessel that
    runs to a tree node from the node of its parent, or from its port, by the forest of the
    eye alone."""
    graph, forest, kept = build.graph, forest_of(build), kept_of_the_forest(build)
    first_node = len(build.drawn.x)
    number = np.full(len(forest.x), -1, dtype=np.int64)
    number[kept] = first_node + np.arange(len(kept))
    above, port = forest.parent[kept], ports_of(build)
    upper = np.where(above >= 0, number[np.maximum(above, 0)], port)
    end = graph.b - first_node
    of_a_tree = (end >= 0) & (end < len(kept))
    of_a_tree &= graph.a == np.where(of_a_tree, upper[np.where(of_a_tree, end, 0)], -2)
    return np.flatnonzero(of_a_tree), end[of_a_tree]


def drawn_over_the_mesh(build: Any) -> fields.Drawn:
    """The drawn vessels of the eye of a build over its whole fine mesh, as the plan has
    them: those on which its side trees are grown, in the order of ``Forest.thinned``."""
    axis_x, axis_y = (float(axis) for axis in build.state["params"]["fine_axes"])
    return fields.drawn(build.plan, (-axis_x, axis_x, -axis_y, axis_y), build.params)


def in_a_gap(build: Any, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Which pieces of the terminal ring a build leaves out, by their middles, as the text
    of the rule has it: about the fovea the ring is cut into stretches of equal angle, as
    many as the line from arrival to arrival is tenths of a mm long, and a stretch has no
    capillary where the hash of its number is below ``side_tree_ring_broken``; within 0.04
    mm of an arrival no piece is left out."""
    forest = forest_of(build)
    around = np.hypot(*(np.roll(forest.rim, -1, axis=0) - forest.rim).T).sum()
    share = (np.arctan2(y, x) + np.pi) / (2 * np.pi)
    stretch = np.floor(share * round(around / STRETCH)).astype(np.int64)
    number = tissue.hash01(build.key, tissue.STREAMS["ring"], stretch, 9)
    away, _ = cKDTree(forest.tips[:, :2]).query(np.column_stack([x, y]))
    return np.asarray((number < RING_BROKEN) & (away > BY_AN_ARRIVAL))


def pieces_in_the_files(build: Any, vessels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The rows of the segment table of a build that lie on the course of one of the given
    vessels of its graph, and the vessel of each: found by the places of the two ends of
    every piece of a course among the nodes of the files."""
    course = build.courses
    nodes, segments = build.result[0], build.result[1]
    place = np.column_stack([course.x, course.y, course.depth])
    pieces = np.flatnonzero(np.isin(course.vessel, vessels))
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


def test_without_the_parameter_nothing_of_side_trees_is_asked(
    capillary_eye: Eye, capillary_plan: wiring.EyePlan, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Side trees are off by default. A field that is built with the defaults takes no
    other drawn vessels, grows and cuts no forest, lays no bed in lines, and tells its
    fields of no rim and of no tree: none of the functions that a field with side trees asks
    is called, neither for the field nor for its plan.

    And with the switch at 0 none of the numbers of a field with side trees is read. With
    every one of them at -1, with which no such field can be built, the field has the nodes,
    the segments and the layer grid that it has with the defaults, to the last bit, and its
    description differs in the values of these parameters alone. It has no key for side
    trees."""
    assert bed_params.PARAMS["side_trees"] == 0
    assert len(OF_THE_TREES) + len(OF_THE_LINES) == 158
    at_minus_one = {
        name: (
            tuple(type(entry)(-1) for entry in default)
            if isinstance(default, tuple)
            else type(default)(-1)
        )
        for name, default in bed_params.PARAMS.items()
        if name in OF_THE_TREES + OF_THE_LINES
    }
    with pytest.raises(ValueError, match="side_tree_"):
        capillaries.check_parameters({**WITH_SIDE_TREES, **at_minus_one})

    def asked(*given: Any, **named: Any) -> None:
        raise AssertionError("a field without side trees asked for something of side trees")

    for holder, name in (
        (side_trees, "grow"),
        (side_trees, "cut_by_node"),
        (lines, "lay"),
        (wiring, "drawn_with_side_trees"),
        (wiring, "steepened"),
        (wiring, "Meander"),
        (fields.BedFields, "set_rim"),
        (fields.BedFields, "set_side_trees"),
    ):
        monkeypatch.setattr(holder, name, asked)
    plain = capillaries.network(*capillary_eye, *A_PLAIN_FIELD, plan=capillary_plan)
    other = capillaries.network(*capillary_eye, *A_PLAIN_FIELD, at_minus_one)
    assert len(plain[1]) > 3_000
    tables_are_the_same(other, plain)
    assert set(plain[2]) == set(interchange.DESCRIPTION_KEYS) | {"drawn"}
    said, others = plain[2]["parameters"]["fields"], other[2]["parameters"]["fields"]
    assert {name for name in said if said[name] != others[name]} == set(at_minus_one)
    without = {**other[2], "parameters": plain[2]["parameters"]}
    assert without == plain[2]


###########################################
# The numbers of a field with side trees  #
###########################################


def a_little_other(rule: Any, name: str) -> Any:
    """Another value for one number of a rule, near the one that it has and of its kind,
    with which the rule can be made."""
    value = getattr(rule, name)
    for way in (1, -1):

        def moved(entry: Any) -> Any:
            return (
                entry + way if type(entry) is int else entry * (1 + 0.01 * way) + 0.001 * way
            )

        other = tuple(map(moved, value)) if isinstance(value, tuple) else moved(value)
        try:
            dataclasses.replace(rule, **{name: other})
        except ValueError:
            continue
        return other
    raise AssertionError(f"no other value of {name} was found near {value}")


@pytest.mark.parametrize(
    "rule, prefix, made",
    [
        (side_trees.Rule(), "side_tree_", capillaries._tree_rule),
        (lines.Rule(), "line_", capillaries._line_rule),
    ],
    ids=["the trees", "the lines"],
)
def test_every_number_of_the_two_rules_is_the_parameter_of_its_name(
    rule: Any, prefix: str, made: Callable[[dict[str, Any]], Any]
) -> None:
    """The module of the trees and that of the lines know no parameters: a field makes
    their rules of the parameters of the beds, every number of the one of the rule that
    follows ``side_tree_`` or ``line_`` in its name. With the defaults the two rules are
    those of the modules as they stand; and another value of one parameter is another value
    of that number of the rule and of no other."""
    assert made(capillaries.parameters()) == rule
    names = [entry.name for entry in dataclasses.fields(rule)]
    assert len(names) > 50
    for name in names:
        other = a_little_other(rule, name)
        moved = made(capillaries.parameters({prefix + name: other}))
        assert moved == dataclasses.replace(rule, **{name: other}) != rule, name


def test_a_field_with_side_trees_has_the_layers_that_belong_to_them(
    capillary_eye: Eye, field: Any, little: Little
) -> None:
    """``SIDE_TREE_LAYERS`` are the parameters of the layer model that belong to the numbers
    of a field with side trees. They are five, each another than the default. A field with
    side trees that is given neither layers nor a plan has them, and so has one whose plan
    was given none; a field without side trees has the defaults. A layer model that a field
    is given it has as it is. The description of a network says which were in force."""
    state, table = capillary_eye
    assert capillaries.SIDE_TREE_LAYERS is layers.SIDE_TREE_LAYERS
    assert layers.SIDE_TREE_LAYERS == THE_LAYERS
    defaults = layers.parameters()
    in_force = {**defaults, **THE_LAYERS}
    assert sum(in_force[name] != defaults[name] for name in defaults) == 5

    def begun(params: dict[str, Any] | None, of_eye: layers.Layers | None) -> Any:
        return capillaries._begin(
            state, table, *SMALL_FIELD, params, of_eye, None, False, None
        )

    assert begun(WITH_SIDE_TREES, None).layers.params == in_force
    assert begun(None, None).layers.params == defaults
    assert begun({"side_trees": 0}, None).layers.params == defaults
    given = capillaries.eye_layers(state)
    assert given.params == defaults and begun(WITH_SIDE_TREES, given).layers is given

    assert little.build.plan.layers.params == field.layers.params == in_force
    for build in (field, little.build):
        assert build.layers is build.plan.layers
        written = build.result[2]["parameters"]["layers"]["parameters"]
        assert written == json.loads(json.dumps(in_force))


###########################################
# The small field with side trees         #
###########################################


def test_a_field_with_side_trees_is_a_network_of_the_format(
    field: Any, tmp_path: Path
) -> None:
    """The field is a network of the exchange format and comes back from its four files as
    it is. Its description has one key more than that of a field without side trees,
    ``side_trees``: the numbers of a field with side trees that are no parameters, the way in
    which the trees of the box were taken, the record of the forest of the eye with the fine
    mesh on which it stands, the counts of the lines of the superficial bed and the counts of
    the field.

    The counts say what became of the trees, and are counted here a second time from the
    forest of the eye and from the graph: every tree node that the box keeps has a piece but
    the first of a part without its foot; a vessel that arrives at the avascular zone is
    joined to the ring; and what the removal took, what it left standing in the built box and
    what the last step took are counted apart from what the files hold a part of. Few pieces
    of side trees go: from the end of a branch a capillary goes on to a line or to a vessel
    ahead of it, so that few branches are dead."""
    nodes, segments, meta, layer_grid = field.result
    interchange.validate(nodes, segments, meta, layer_grid)
    assert set(meta) == set(interchange.DESCRIPTION_KEYS) | {"drawn", "side_trees"}
    assert list(meta)[-1] == "side_trees"
    written = meta["parameters"]["fields"]
    of_the_defaults = json.loads(json.dumps(bed_params.PARAMS))
    assert {name for name in written if written[name] != of_the_defaults[name]} == {
        "side_trees"
    }
    assert written["side_trees"] == 1 and set(written) == set(bed_params.PARAMS)
    assert meta["drawn"]["rule"] == "stems with side trees"
    assert meta["drawn"] == json.loads(json.dumps(field.plan.drawn_record))

    said = meta["side_trees"]
    assert json.loads(json.dumps(said)) == said
    assert list(said) == [
        "from_the_disc_radii",
        "lines_from_the_disc_radii",
        "blend_mm",
        "take_off_passes",
        "trees_of_the_box",
        "forest",
        "lines",
        "field",
    ]
    assert said["from_the_disc_radii"] == TREES_FROM_THE_DISC
    assert said["lines_from_the_disc_radii"] == LINES_FROM_THE_DISC
    assert said["blend_mm"] == BLEND and said["take_off_passes"] == PASSES
    assert said["trees_of_the_box"] == "by the node"
    forest = forest_of(field)
    axes = [float(axis) for axis in field.state["params"]["fine_axes"]]
    assert said["forest"] == {**forest.record, "fine_axes_mm": axes}
    assert len(forest.x) == said["forest"]["tree_nodes"] > 150_000
    assert said["lines"] == field.beds[SUPERFICIAL].bed.counts
    assert said["lines"]["pieces_kept"] > 30_000
    assert said["lines"]["from_ends_to_lines"] > 300
    assert said["lines"]["from_ends_to_vessels"] > 100

    counts = said["field"]
    assert tuple(counts) == COUNTS_OF_A_FIELD
    kept, footless = kept_of_the_forest(field), without_their_foot(field)
    parent = forest.parent[kept]
    begins = footless & ~np.isin(parent, kept)
    assert counts["tree_nodes_kept"] == len(kept) > 20_000
    assert counts["trees_with_a_node_kept"] == len(np.unique(forest.tree[kept])) > 500
    assert counts["parts_without_their_foot"] == int(begins.sum()) > 10
    assert counts["nodes_in_parts_without_their_foot"] == int(footless.sum()) > 100
    assert counts["pieces"] == len(kept) - int(begins.sum())
    assert counts["arrivals_joined_to_the_ring"] == len(forest.tips) >= 5
    standing, _ = tree_vessels(field)
    assert len(standing) == counts["pieces"] - counts["pieces_the_removal_took"]
    assert 0 < counts["pieces_the_removal_took"] < 0.1 * counts["pieces"]
    in_the_files = np.unique(pieces_in_the_files(field, standing)[1])
    assert counts["pieces_saved"] == len(in_the_files) > 1_000
    assert counts["pieces_the_last_step_took"] <= len(standing) - counts["pieces_saved"]
    assert counts["pieces_the_removal_left_standing"] <= len(standing)

    interchange.save(tmp_path / "field", nodes, segments, meta, layer_grid)
    back = interchange.load(tmp_path / "field")
    pd.testing.assert_frame_equal(back[0], nodes, check_exact=True)
    pd.testing.assert_frame_equal(back[1], segments, check_exact=True)
    assert back[2] == meta


def test_the_side_trees_of_a_field_are_those_of_the_forest_of_its_eye(field: Any) -> None:
    """In the graph of the field every tree node of the eye that lies in the box on which
    the beds are grown stands where the forest has it, to the bit, after the drawn nodes and
    before everything of a bed. A node at 0.06 mm and more from its port along its tree has
    the depth of the superficial sheet as the fields give it, which is lowered under drawn
    vessels; a nearer one lies between the depth of its port and that of the sheet by its
    share of that length. Its share of the waviness of the tissue is that share, 1 at the
    most, times ``side_tree_waviness`` (0.32), times the share that a node of the superficial
    bed takes at its place. The first node of a tree hangs on the drawn node of its port,
    which is of the kind of the tree, and every other on the node of its parent.

    A piece of a side tree runs to its node with half the lumen that the forest gives the
    node for its radius, the kind of its tree, the label of the superficial bed, the role of
    an arteriole or of a venule of a bed, the name of its node and no pathway. So it is in
    the files: every piece of a tree that the files hold has that lumen and those labels,
    belongs to no pathway and to no segment of the node table, and has a strand as every
    vessel that is not drawn. The pieces of those two roles in the superficial bed are the
    pieces of side trees, but for the ties of bare terminals to that bed, of which there are
    a few. No piece of a part of a tree without its foot is in the files."""
    graph, trees, of_box = field.graph, field.side_trees, field.fields
    forest, kept = forest_of(field), kept_of_the_forest(field)
    node = len(field.drawn.x) + np.arange(len(kept))
    assert np.array_equal(trees.node, node) and len(kept) > 20_000
    x, y = graph.x[node], graph.y[node]
    assert np.array_equal(x, forest.x[kept]) and np.array_equal(y, forest.y[kept])
    of_beds = np.concatenate([field.beds[bed].nodes for bed in (1, 2, 3)])
    assert of_beds.min() > node[-1]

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
    assert (np.abs(graph.depth[node][near] - sheet[near]) > 1e-6).sum() > 1_000
    # the sheet is the one that is lowered under drawn vessels
    assert (sheet[~near] != field.layers.bed_depth(SUPERFICIAL, x, y)[~near]).sum() > 5
    waviness = bed_params.PARAMS["side_tree_waviness"]
    assert waviness == 0.32
    assert graph.warp[node] == pytest.approx(
        waviness * share * of_box.warp_share(x, y), rel=1e-14, abs=0.0
    )

    first = forest.parent[kept] < 0
    assert first.sum() > 300 and np.array_equal(trees.upper[first], port[first])
    assert np.array_equal(field.drawn.vtype[port[first]], forest.vtype[kept][first])
    number = np.full(len(forest.x), -1, dtype=np.int64)
    number[kept] = node
    above = number[np.maximum(forest.parent[kept], 0)]
    assert np.array_equal(trees.upper[~first], above[~first])

    vessels, end = tree_vessels(field)
    of_tree = np.zeros(len(graph.a), dtype=bool)
    of_tree[vessels] = True
    assert np.array_equal(capillaries._of_side_trees(field), of_tree)
    kind = forest.vtype[kept][end]
    assert len(vessels) > 10_000 and set(np.unique(kind).tolist()) == {ARTERY, VEIN}
    assert np.array_equal(graph.radius[vessels], 0.5 * forest.lumen[kept][end])
    assert np.array_equal(graph.kind[vessels], kind)
    assert (graph.bed[vessels] == SUPERFICIAL).all()
    assert np.array_equal(graph.role[vessels], np.where(kind == ARTERY, ARTERIOLE, VENULE))
    assert np.array_equal(graph.name[vessels], forest.name[kept][end])
    assert (graph.pathway[vessels] == -1).all() and (graph.segment[vessels] == -1).all()

    rows, of_vessel = pieces_in_the_files(field, vessels)
    segments = field.result[1]
    assert len(np.unique(rows)) == len(rows) > 2_000
    for column, held in (
        ("radius", graph.radius),
        ("role", graph.role),
        ("kind", graph.kind),
    ):
        assert np.array_equal(segments[column].to_numpy()[rows], held[of_vessel]), column
    assert (segments["pathway"].to_numpy()[rows] == -1).all()
    assert (segments["tree_segment"].to_numpy()[rows] == -1).all()
    assert (segments["strand"].to_numpy()[rows] >= 0).all()
    of_the_roles = np.isin(segments["role"].to_numpy(), (ARTERIOLE, VENULE))
    of_the_roles &= segments["bed"].to_numpy() == SUPERFICIAL
    ties = len(graph.a) - 1 - np.arange(len(field.ties.vessels))
    of_ties, _ = pieces_in_the_files(field, ties[graph.bed[ties] == SUPERFICIAL])
    assert len(of_ties) < 0.02 * len(rows)
    assert np.array_equal(np.flatnonzero(of_the_roles), np.union1d(rows, of_ties))
    footless = without_their_foot(field)
    assert footless.sum() > 100
    assert not footless[graph.b[of_vessel] - node[0]].any()


def test_a_field_with_side_trees_draws_its_vessels_where_its_plan_has_them(
    field: Any, capillary_eye: Eye
) -> None:
    """The drawn vessels of a field with side trees wind: a node of them that stands at a row
    of the node table (``tree_node``) has the place to which the plan of the eye displaces
    that row (``EyePlan.x``, ``y``), to the bit, and not its place in the node table, beside
    which it lies by up to a few hundredths of a mm. The pieces of a kept segment lie on the
    straight line between two such places. No drawn artery crosses an artery, and no drawn
    vein a vein. The node table of the eye keeps its places."""
    _, table = capillary_eye
    nodes, segments = field.result[0], field.result[1]
    plan, places_of_nodes = field.plan, nodes[["x", "y"]].to_numpy()
    of_plan = np.column_stack([plan.x, plan.y])
    row = nodes["tree_node"].to_numpy()
    stands = row >= 0
    assert np.array_equal(places_of_nodes[stands], of_plan[row[stands]])
    in_place = table[["x", "y"]].to_numpy()[row[stands]]
    beside = np.hypot(*(places_of_nodes[stands] - in_place).T)
    assert stands.sum() > 200 and (beside > 0.0).all() and 0.02 < beside.max() < 0.07

    kept = segments["role"].to_numpy() == KEPT
    on, parent = segments["tree_segment"].to_numpy()[kept], table["parent"].to_numpy()
    begin, way = of_plan[parent[on]], of_plan[on] - of_plan[parent[on]]
    for end in ("a", "b"):
        from_begin = places_of_nodes[segments[end].to_numpy()[kept]] - begin
        share = (from_begin * way).sum(axis=1) / (way**2).sum(axis=1)
        off = np.hypot(*(from_begin - share[:, None] * way).T)
        assert off.max() < 1e-12 and share.min() > -1e-9 and share.max() < 1 + 1e-9

    crossings = capillary_anatomy.crossings_without_a_junction(network_of(field), True)
    for vessel in ("drawn artery", "drawn vein"):
        assert crossings.loc[(vessel, vessel), "crossings"] == 0, vessel


def test_the_drawn_vessels_of_a_field_thin_towards_the_ends_from_which_trees_go_on(
    field: Any, capillary_eye: Eye
) -> None:
    """A drawn piece of a field with side trees has the lumen that the rule of the drawn
    vessels under side trees gives its row of the drawn table, or, where that is less, the
    one that the forest of the eye gives the node at its end away from the root
    (``Forest.thinned``): a drawn vessel and the side tree that goes on from its end thin as
    one. A node is found by its place and its type, which every box of an eye gives alike.
    So the pieces of one kept segment can have several lumens. For a kept segment the plan
    has the lumen of the first of the two (``EyePlan.radius``), which is not that of the node
    table: thinner below the knee of the rule and wider above it. The node table of the eye
    keeps its own. The drawn vessels that the fields of the box read are those before."""
    _, table = capillary_eye
    graph, drawn, plan = field.graph, field.drawn, field.plan
    whole, thinned = drawn_over_the_mesh(field), forest_of(field).thinned
    assert len(whole.x) == len(thinned) and (thinned <= whole.radius).all()
    there = {
        (float(x), float(y), int(vessel)): float(radius)
        for x, y, vessel, radius in zip(whole.x, whole.y, whole.vtype, thinned)
    }
    at_a_node = np.array(
        [
            there[float(x), float(y), int(vessel)]
            for x, y, vessel in zip(drawn.x, drawn.y, drawn.vtype)
        ]
    )
    before = fields.drawn(plan, field.box, field.params)
    assert np.array_equal(drawn.radius, at_a_node)
    assert (drawn.radius < before.radius).sum() > 500
    pieces = len(drawn.a)
    of_row = plan.table["radius"].to_numpy()[drawn.segment]
    assert np.array_equal(graph.radius[:pieces], np.minimum(of_row, at_a_node[drawn.a]))
    assert np.array_equal(graph.segment[:pieces], drawn.segment)

    nodes, segments = field.result[0], field.result[1]
    on, radius, role, kind, end = (
        segments[name].to_numpy() for name in ("tree_segment", "radius", "role", "kind", "b")
    )
    kept = np.flatnonzero(role == KEPT)
    x, y = nodes["x"].to_numpy()[end[kept]], nodes["y"].to_numpy()[end[kept]]
    thin = np.array(
        [there[float(a), float(b), int(vessel)] for a, b, vessel in zip(x, y, kind[kept])]
    )
    of_plan = plan.radius[on[kept]]
    assert np.array_equal(radius[kept], np.minimum(of_plan, thin)) and len(kept) > 500
    assert 50 < (radius[kept] < of_plan).sum() < 0.5 * len(kept)
    lumens = pd.Series(radius[kept]).groupby(on[kept]).nunique()
    assert (lumens > 1).sum() > 20 and (lumens == 1).sum() > 100
    of_the_table = table["radius"].to_numpy()[on[kept]]
    assert (of_plan < of_the_table).sum() > 100 and (of_plan > of_the_table).sum() > 10


def ring_as_laid(build: Any) -> beds.Places:
    """The places of a superficial bed that is grown, on the fields and with the parameters
    of a build with side trees: of them such a field reads the terminal ring alone, whose
    whole chain they hold."""
    params = {**build.params, "ring_lumen": build.params["side_tree_ring_lumen"]}
    standing, _ = places.superficial_places(build.plan, build.drawn, build.fields, params)
    assert (standing.links["role"].to_numpy() == RING).all()
    return standing


def in_the_waves(build: Any, places_of_lines: np.ndarray) -> np.ndarray:
    """Where the waviness of the tissue puts nodes of a bed in lines that is laid at the given
    places, (n, 2)."""
    share = bed_params.PARAMS["line_waviness"] * build.fields.warp_share(*places_of_lines.T)
    waves = np.column_stack(build.plan.warp(*places_of_lines.T))
    return places_of_lines + 1e-3 * bed_params.PARAMS["warp_um"] * share[:, None] * waves


def test_the_terminal_ring_lies_on_the_line_from_arrival_to_arrival(field: Any) -> None:
    """The vessels that arrive at the avascular zone end 0.015 mm outside its declared
    outline (``side_tree_ring_farther``), to a step, and make its rim. In a field with side
    trees that line, which the forest carries, stands in the place of the declared outline:
    the chain of the terminal ring is laid 1.5 um outside it, one node after the other all
    round, each where the waviness of the tissue puts it. The description has the line in 72
    directions (``ring_outline_deg_mm``).

    Every arrival is joined to the node of the ring nearest to it, which lies within 0.03
    mm, by a capillary of the bed with the lumen of a capillary of the eye. They stay joined
    but where the removal takes both: no line may stand on the piece of the ring between two
    gaps to which a vessel arrives, and then that piece and the end of the vessel are a dead
    branch, as one of seven was in this field when it was pinned. The capillaries
    of the ring have ``side_tree_ring_lumen`` (0.916) in the place of ``ring_lumen`` (1) in
    their lumens.

    No node of a bed and none of a side tree lies in the zone. What is not drawn can enter it
    in one way: a line that has no way on is tied to another up to 0.2 mm away, by a straight
    capillary, and that can cut across a bay of the rim. In this field none did when it was
    pinned. Nothing else may."""
    of_box, graph, forest = field.fields, field.graph, forest_of(field)
    assert np.array_equal(of_box.outline, forest.rim) and len(forest.rim) > 100
    declared = fields.BedFields(field.plan, field.drawn, field.box, field.params)
    assert not np.array_equal(declared.outline, forest.rim)
    assert bed_params.PARAMS["side_tree_ring_farther"] == RING_FARTHER
    arrive = declared.outside(SUPERFICIAL, forest.tips[:, 0], forest.tips[:, 1])
    assert len(arrive) >= 5 and np.abs(arrive - RING_FARTHER).max() < 0.01

    grown, standing = field.beds[SUPERFICIAL], ring_as_laid(field)
    chain = np.unique(standing.links[["a", "b"]].to_numpy())
    count, laid = len(chain), standing.xy[chain]
    assert (np.bincount(standing.links[["a", "b"]].to_numpy().ravel())[chain] == 2).all()
    of_the_ring = grown.places.what == PASSING
    assert count > 100 and np.array_equal(grown.places.xy[of_the_ring], laid)
    offset = bed_params.PARAMS["ring_offset"]
    assert of_box.outside(SUPERFICIAL, laid[:, 0], laid[:, 1]) == pytest.approx(
        offset, abs=1e-12
    )

    wavy = in_the_waves(field, laid)
    course, node = field.courses, grown.place_node[of_the_ring]
    held = node >= 0
    assert np.column_stack([course.x[node], course.y[node]])[held] == pytest.approx(
        wavy[held], abs=1e-12
    )
    assert held.sum() > 0.8 * count
    degrees, radius = np.array(field.result[2]["avascular_zone"]["ring_outline_deg_mm"]).T
    theta = np.deg2rad(np.where(degrees > 180, degrees - 360, degrees))
    assert radius == pytest.approx(of_box.edge_radius(SUPERFICIAL, theta), abs=1e-12)

    # the arrivals: each joined to the nearest node of the ring
    links = grown.places.links
    arrivals = links[links["role"].to_numpy() == CAPILLARY_OF_A_BED]
    assert len(arrivals) == len(forest.tips)
    place = grown.places.xy
    tip, at_the_ring = (place[arrivals[end].to_numpy()] for end in ("a", "b"))
    gap, of_the_ring = cKDTree(laid).query(forest.tips[:, :2])
    assert 0.0 < gap.min() and gap.max() < TO_THE_RING
    assert np.array_equal(tip, forest.tips[:, :2])
    assert np.array_equal(at_the_ring, laid[of_the_ring])
    assert (arrivals["radius"] == 0.5 * field.lumen).all()
    assert (arrivals["kind"] == CAPILLARY).all() and (arrivals["pathway"] == -1).all()
    first, last = (grown.place_node[arrivals[end].to_numpy()] for end in ("a", "b"))
    pieces = {frozenset(ends) for ends in zip(graph.a.tolist(), graph.b.tolist())}
    joined = np.array([frozenset(ends) in pieces for ends in zip(first, last)])
    of_a_vessel = np.isin(np.r_[first, last], np.r_[graph.a, graph.b]).reshape(2, -1)
    assert np.array_equal(joined, of_a_vessel[0]) and joined.sum() >= 5
    kind = forest.tips[:, 2].astype(int)
    of_the_tips = {ARTERY: FEEDING, VEIN: DRAINING}
    assert grown.places.what[arrivals["a"]].tolist() == [of_the_tips[k] for k in kind]

    # the lumens of the ring, by those of a field without side trees on the same rim
    plain, _ = places.superficial_places(field.plan, field.drawn, of_box, field.params)
    assert bed_params.PARAMS["ring_lumen"] == 1.0
    assert standing.links["radius"].to_numpy() == pytest.approx(
        RING_LUMEN * plain.links["radius"].to_numpy(), rel=1e-12
    )

    # what is not drawn, at its nodes and between them
    made = np.isin(graph.role, interchange.TREE_ROLES, invert=True)
    at_nodes = np.r_[graph.a[made], graph.b[made]]
    assert of_box.outside(SUPERFICIAL, graph.x[at_nodes], graph.y[at_nodes]).min() > -0.001
    outside = of_box.outside(SUPERFICIAL, course.x, course.y)
    inside = np.minimum(outside[course.a], outside[course.b]) < -0.003
    vessels = np.unique(course.vessel[inside & made[course.vessel]])
    a, b = graph.a[vessels], graph.b[vessels]
    long = np.hypot(graph.x[a] - graph.x[b], graph.y[a] - graph.y[b])
    assert len(vessels) <= field.result[2]["side_trees"]["lines"]["tied_to_others"] <= 3
    assert (graph.role[vessels] == CAPILLARY_OF_A_BED).all()
    assert (long < 0.2).all() and bed_params.PARAMS["line_rung_mm"] == 0.2


def area_of(polygon: np.ndarray) -> float:
    """The area of a closed polygon, (n, 2), above 0 where it runs counter-clockwise."""
    (x, y), (next_x, next_y) = polygon.T, np.roll(polygon, -1, axis=0).T
    return 0.5 * float(np.sum(x * next_y - y * next_x))


def test_the_label_of_the_zone_is_the_innermost_closed_way_of_the_vessels(field: Any) -> None:
    """The label of the avascular zone in the description of a field with side trees,
    ``outline_mm``, is a closed way about the fovea on the vessels of the finished network, of
    whatever bed, as they lie in the plane. Every point of it is a node of the network or lies
    where two of its pieces cross, and to the next point runs a piece.

    It is the innermost such way: on a picture of the vessels with 1 um a pixel the free place
    that holds the fovea fills it. Only vessels lie inside besides, and they hang into the zone
    from the way itself, by less than 0.012 mm: the ends of vessels that arrive, and what ties
    them back to the ring.

    The ring has gaps, and in a gap the way goes round by the lines behind it: the label is not
    the chain of the ring and holds more than that chain does. The chain it is where there is
    no closed way, as without any vessel."""
    nodes, segments, meta, _ = field.result
    label = np.array(meta["avascular_zone"]["outline_mm"])
    at_nodes, size = nodes[["x", "y"]].to_numpy(), 1 + int(np.abs(label).max() / 1e-3 + 20)
    begin, end = (at_nodes[segments[name].to_numpy()] for name in ("a", "b"))
    near = (np.maximum(np.abs(begin), np.abs(end)) < size * 1e-3).all(axis=1)
    # a capillary between two beds can run straight down
    near &= (begin != end).any(axis=1)
    begin, way = begin[near], (end - begin)[near]
    assert len(begin) > 1_000

    from_begin = label[:, None] - begin
    share = np.clip((from_begin * way).sum(axis=2) / (way**2).sum(axis=1), 0.0, 1.0)
    on = np.hypot(*np.moveaxis(from_begin - share[..., None] * way, 2, 0)) < 1e-9
    assert len(label) > 100 and (on.sum(axis=1) >= 2).all()
    assert (on & np.roll(on, -1, axis=0)).any(axis=1).all()
    turn = np.angle(np.roll(label, -1, axis=0) @ [1, 1j] / (label @ [1, 1j]))
    assert turn.sum() == pytest.approx(2 * np.pi, abs=1e-9)

    def picture(first: np.ndarray, along: np.ndarray) -> np.ndarray:
        """The pixels through which straight pieces of less than 0.02 mm run."""
        steps = first[:, None] + np.linspace(0.0, 1.0, 81)[:, None] * along[:, None]
        assert np.hypot(*along.T).max() < 0.02
        column, row = (np.floor(steps / 1e-3).astype(int) + size).reshape(-1, 2).T
        seen = np.zeros((2 * size, 2 * size), dtype=bool)
        seen[row, column] = True
        return seen

    vessels = picture(begin, way)
    line = picture(label, np.roll(label, -1, axis=0) - label)
    parts, _ = ndimage.label(~vessels)
    free, inside = parts == parts[size, size], ndimage.binary_fill_holes(line)
    assert parts[size, size] > 0 and not (free & ~inside).any()
    besides = inside & ~free
    assert (besides & ~vessels).sum() < 1e-3 * inside.sum()
    assert ndimage.distance_transform_edt(~line)[besides].max() < 12.0
    assert area_of(label) == pytest.approx(1e-6 * (inside & ~line).sum(), rel=1e-2)

    chain = in_the_waves(field, ring_as_laid(field).xy)
    chain = chain[np.unique(ring_as_laid(field).links[["a", "b"]].to_numpy())]
    chain = chain[np.argsort(np.arctan2(*chain.T[::-1]))]
    assert area_of(label) > 1.01 * area_of(chain)
    assert (cKDTree(chain).query(label)[0] > 0.02).sum() > 10
    no_vessel = np.zeros(len(field.courses.a), dtype=bool)
    without = capillaries._outline_of_the_zone(field, no_vessel)
    assert without == pytest.approx(chain, abs=1e-12)


def test_a_share_of_the_terminal_ring_has_no_capillary(field: Any) -> None:
    """The terminal ring of a field with side trees has gaps: of its stretches of about 0.1
    mm the share ``side_tree_ring_broken`` (0.18) has no capillary, by a hash of the number
    of the stretch, but none is left out within 0.04 mm of an arrival. The capillaries of the
    bed's ring are those of the whole chain without these, with their lumens, and the
    description counts the ones that are left out. So in the network the ring is no closed
    chain and falls into parts, and every piece of its role lies on the chain and in no gap.
    With a share of 0 none is left out, and with 1 all but those by an arrival."""
    assert field.params["side_tree_ring_broken"] == RING_BROKEN
    grown, standing = field.beds[SUPERFICIAL].places, ring_as_laid(field)
    a, b = (standing.xy[standing.links[end].to_numpy()] for end in ("a", "b"))
    middle = (0.5 * (a + b)).T
    gap = in_a_gap(field, *middle)
    of_the_ring = grown.links[grown.links["role"].to_numpy() == RING]
    assert len(of_the_ring) == len(gap) - gap.sum()
    for end, there in (("a", a), ("b", b)):
        assert np.array_equal(grown.xy[of_the_ring[end].to_numpy()], there[~gap])
    lumens = standing.links["radius"].to_numpy()
    assert np.array_equal(of_the_ring["radius"], lumens[~gap])
    counts = field.result[2]["side_trees"]["field"]
    assert counts["ring_pieces_left_out"] == gap.sum() > 10

    found = capillary_anatomy.terminal_ring(network_of(field))
    assert found["pieces"] == int((field.result[1]["role"] == RING).sum()) > 100
    assert not found["chain_closed"] and found["parts"] > 1 and found["branches"] == 0
    ring, graph = ring_of(field), field.graph
    assert not len(ring["beside"]) and len(ring["chain"]) > 100
    first, second = graph.a[ring["chain"]], graph.b[ring["chain"]]
    at = 0.5 * (graph.x[first] + graph.x[second]), 0.5 * (graph.y[first] + graph.y[second])
    assert not in_a_gap(field, *at).any()

    away, _ = cKDTree(forest_of(field).tips[:, :2]).query(np.column_stack(middle))
    for broken, left_out in ((0.0, away < 0.0), (1.0, away > BY_AN_ARRIVAL)):
        params = {**field.params, "side_tree_ring_broken": broken}
        other = dataclasses.replace(field, params=params)
        assert np.array_equal(capillaries._in_a_gap(other, *middle), left_out), broken


def test_nothing_of_a_field_with_side_trees_ends_blind_or_lies_on_no_way(field: Any) -> None:
    """In the field proper no vessel that is not drawn ends blind and none lies on no way
    from a drawn artery to a drawn vein, the pieces of the side trees among them: a side tree
    to which no capillary came is a dead branch, which the removal takes where it is within
    its reach, and the last step takes what still ends blind.

    The removal leaves nothing standing in what the field saves, and on a smaller box it
    would decide on every vessel there as it did. In the built box beyond it can leave a
    branch that is wider than its reach, and lists it as it does in every field: in this
    build some strands with pieces of side trees among them, which the description counts
    apart. Every part of these vessels that the network holds whole stands on a drawn artery
    and on a drawn vein."""
    found = capillary_anatomy.without_a_way(network_of(field))
    assert found["vessels"] > 1_000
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
    parts = whole_parts(network_of(field))
    assert parts["on_both_sides"] == parts["parts"]
    removed = field.result[2]["removed"]
    assert removed["strands"] > 100
    assert (
        removed["widest_branch_mm"] <= removed["reach_mm"] == bed_params.PARAMS["prune_reach"]
    )
    assert removed["left_saved"]["pieces"] == 0 and removed["left_saved"]["length_mm"] == 0.0
    assert removed["smaller_box"]["pieces"] == 0
    counts, left = field.side_trees.record, removed["left_built"]
    assert (left["strands"] == 0) == (left["length_mm"] == 0.0)
    assert counts["pieces_the_removal_left_standing"] == 0 or left["strands"] > 0
    assert counts["pieces_the_last_step_took"] <= counts["pieces_the_removal_left_standing"]


###########################################
# The little field: what a field hands on #
###########################################


def test_the_side_trees_are_grown_on_the_drawn_vessels_over_the_whole_fine_mesh(
    little: Little, field: Any
) -> None:
    """The forest of an eye is grown for the eye and not for a box: the generator of the side
    trees is given the drawn vessels of the box about the whole fine mesh, as the fields of
    that box would list them; the key and the capillary lumen of the eye; the rule that the
    parameters make; and for the
    outline to which vessels arrive the declared one of the avascular zone, moved outward by
    0.015 mm on the lines from the fovea.

    A tree node may stand on the fine mesh less ``fine_inset``, outside the declared outline
    and farther than 1.05 disc radii from the centre of the disc. The little fine mesh holds
    no disc, so that rule is held on the forest of the whole eye, which stands on the fine
    mesh, outside the zone and off the nerve head, and comes near to each of the three."""
    (given,) = little.asked["grow"]
    build, (axis_x, axis_y) = little.build, LITTLE_MESH
    box = (-axis_x, axis_x, -axis_y, axis_y)
    whole = drawn_over_the_mesh(build)
    declared = fields.BedFields(build.plan, whole, box, build.params)
    assert given["box"] == box and given["key"] == tissue.seed_key(little.state["seed"])
    for name in ("x", "y", "radius", "vtype", "a", "b"):
        assert np.array_equal(given[name], getattr(whole, name)), name
    assert given["capillary_lumen"] == build.lumen
    assert given["rule"] == dataclasses.replace(side_trees.Rule(), farthest=0.5)
    outline, way = given["outline"], declared.outline
    assert outline.shape == way.shape
    farther = np.hypot(*outline.T) - np.hypot(*way.T)
    assert farther == pytest.approx(RING_FARTHER, abs=1e-12)
    assert np.arctan2(*outline.T) == pytest.approx(np.arctan2(*way.T), abs=1e-12)
    assert not np.array_equal(build.fields.outline, declared.outline)

    x, y = np.meshgrid(np.linspace(-1.4, 1.4, 281), np.linspace(-1.3, 1.3, 261))
    inset = bed_params.PARAMS["fine_inset"]
    on_the_mesh = (x / (axis_x - inset)) ** 2 + (y / (axis_y - inset)) ** 2 <= 1.0
    off_the_zone = declared.outside(SUPERFICIAL, x, y) >= 0.0
    may = given["allowed"](x, y)
    assert np.array_equal(may, on_the_mesh & off_the_zone)
    assert (on_the_mesh & ~off_the_zone).sum() > 1_000 and (~on_the_mesh).sum() > 1_000

    forest, anat = forest_of(field), field.state["anat"]
    axis_x, axis_y = (float(axis) - inset for axis in field.state["params"]["fine_axes"])
    of_the_mesh = np.hypot(forest.x / axis_x, forest.y / axis_y)
    assert 0.99 < of_the_mesh.max() <= 1.0
    from_the_disc = np.hypot(forest.x - anat["disc"][0], forest.y - anat["disc"][1])
    radii = from_the_disc / anat["disc_radius"]
    assert TREES_FROM_THE_DISC < radii.min() < TREES_FROM_THE_DISC + 0.02
    declared = fields.BedFields(field.plan, field.drawn, field.box, field.params)
    beyond = declared.outside(SUPERFICIAL, forest.x, forest.y)
    assert 0.0 <= beyond.min() < 0.02


def test_the_side_trees_of_an_eye_are_grown_once_and_kept_with_its_plan(
    little: Little, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The side trees of an eye are grown when the first field with side trees is built on
    its plan, and are kept with the plan: a second field on that plan reads them and grows
    none. What is kept is closed to writing: the forest; the places of the other ends of its
    pieces, the node before, or the port for the first node of a tree; which nodes are the
    end of a branch, on which no other hangs; and the drawn nodes that are thinner than their
    vessels were handed over, with place, type and radius. A plan keeps with them the fine
    mesh on which they stand.

    The fields of the second box are told the rim and the pieces of all the trees of the
    eye, as those of the first were: at places that both boxes hold, the superficial bed is
    asked the same length in both, to the last bit, and nowhere more than fields without a
    dip about the avascular zone ask that were told of the rim alone. Neither the growth
    state nor the node table of the eye is changed by any of it."""
    build, table = little.build, capillary_eye[1]
    of_eye = build.plan.kept(capillaries._KEPT_WITH_THE_PLAN, lambda: None)
    (given,) = little.asked["grow"]
    forest = of_eye.forest
    assert forest is given["returned"] and of_eye.fine_axes == LITTLE_MESH
    held = [of_eye.from_x, of_eye.from_y, of_eye.ends, of_eye.thinner]
    held += [
        getattr(forest, entry.name)
        for entry in dataclasses.fields(forest)
        if isinstance(getattr(forest, entry.name), np.ndarray)
    ]
    assert len(held) == 23
    for array in held:
        assert not array.flags.writeable
        with pytest.raises(ValueError, match="read-only"):
            array[0] = array[0]
    has_parent, before = forest.parent >= 0, np.maximum(forest.parent, 0)
    port = forest.tree[~has_parent]
    for ends, at, of_port in (
        (of_eye.from_x, forest.x, forest.port_x),
        (of_eye.from_y, forest.y, forest.port_y),
    ):
        assert np.array_equal(ends[has_parent], at[before][has_parent])
        assert np.array_equal(ends[~has_parent], of_port[port])
    bears = np.isin(np.arange(len(forest.x)), forest.parent)
    assert np.array_equal(of_eye.ends, ~bears) and 50 < of_eye.ends.sum() < bears.sum()
    thin = forest.thinned < given["radius"]
    of_thin = [given["x"], given["y"], given["vtype"], forest.thinned]
    assert np.array_equal(of_eye.thinner, np.column_stack(of_thin)[thin])
    assert 100 < thin.sum() < len(thin)

    def grown(*given: Any, **named: Any) -> None:
        raise AssertionError("the side trees of the eye were grown a second time")

    monkeypatch.setattr(side_trees, "grow", grown)
    second = capillaries._built(little.state, table, (0.5, -0.1), 0.3, plan=build.plan)
    assert capillaries._side_trees_of_the_eye(second) is of_eye
    interchange.validate(*second.result)
    said = second.result[2]["side_trees"]
    assert said["forest"] == build.result[2]["side_trees"]["forest"]
    assert said["field"] != build.result[2]["side_trees"]["field"]

    def holds(of_box: Any) -> np.ndarray:
        x0, x1, y0, y1 = of_box.padded_box
        return (forest.x > x0) & (forest.x < x1) & (forest.y > y0) & (forest.y < y1)

    both = np.flatnonzero(holds(build.fields) & holds(second.fields))
    at = forest.x[both], forest.y[both]
    told = second.fields.length(SUPERFICIAL, *at)
    assert len(both) > 500 and (told >= 0.0).all()
    assert np.array_equal(told, build.fields.length(SUPERFICIAL, *at))
    without_a_dip = {**second.params, "foveal_dip": (0.0, 0.03, 0.27, 0.75)}
    untold = fields.BedFields(build.plan, second.drawn, second.box, without_a_dip)
    untold.set_rim(forest.rim)
    bare = untold.length(SUPERFICIAL, *at)
    assert (told <= bare).all() and (bare - told).mean() > 1.0
    untold.set_side_trees(forest.x, forest.y, of_eye.from_x, of_eye.from_y, PASSES)
    assert np.array_equal(untold.length(SUPERFICIAL, *at), told)

    assert fingerprint(capillary_eye) == little.eye_before


def test_the_superficial_bed_is_laid_in_lines_on_the_vessels_of_the_box(
    little: Little, capillary_eye: Eye
) -> None:
    """In a field with side trees no superficial bed is grown: it is laid in lines, once, and
    what ``lines.lay`` returns is the bed of the field. The two deeper beds are grown, with
    the parameters of the build as they are.

    The lines stand on the drawn vessels of the box, on its side trees and on the chain of
    its terminal ring, in this order. A drawn node has the wall and the depth with which it
    is drawn, a tree node the wall of its piece and the depth at which it stands in the
    graph, and a node of the ring the wall of a capillary and no depth of its own. An artery
    feeds the bed, a vein drains it and the ring is neither. Every drawn node and every tree
    node says which way the tip of its vessel lies: along the piece that ends there from the
    side of the root, and at a root along one that begins there. The end of every branch of a
    side tree, a node on which no other hangs in the forest of the eye, is told as a tip,
    from which a capillary goes on, and nothing else is. Every node names the one at the
    other end of its piece on the side of the root, a tree node its parent or the drawn node of
    its port, and a root, a tree node whose parent the box does not hold and a node of the
    ring none: across these pieces no way of the bed is laid. An artery, drawn or of a side
    tree, says how far beyond its wall it keeps the lines away, which is what its lumen and
    its place give (``BedFields.free_beside_an_artery``); a vein and the ring keep nothing
    free. The same nodes are the places of the bed; the ones that are nodes of the graph keep
    their numbers, and the links between them are those of the ring but for its gaps and one
    for every arrival.

    The bed is told by functions of the place how much is asked of it, that length with the
    side trees taken off; its depth, which is that of the layer model and is not lowered under
    the drawn vessels; that no line stands within 1.03 disc radii of the centre of the disc;
    how far outside its inner edge a place lies; where the intermediate bed stands, for which
    a line may leave the plane; and the share of the waviness."""
    build = little.build
    drawn, trees, of_box, graph = build.drawn, build.side_trees, build.fields, build.graph
    (laid,) = little.asked["lay"]
    grown = little.asked["grow_bed"]
    assert build.beds[SUPERFICIAL].bed is laid["returned"]
    assert [call["bed"] for call in grown] == [INTERMEDIATE, DEEP]
    assert all(call["params"] is build.params for call in grown)
    assert build.params == capillaries.parameters(LITTLE_PARAMS)
    assert laid["bed"] == SUPERFICIAL and laid["key"] == build.key
    assert laid["box"] == of_box.padded_box and laid["lumen"] == build.lumen
    assert laid["rule"] == lines.Rule()

    # the vessels on which the lines stand
    banks, at, links = laid["banks"], laid["places"], laid["places"].links
    of_drawn, of_trees = len(drawn.x), len(trees.x)
    solid = of_drawn + of_trees
    standing = ring_as_laid(build)
    ring = np.unique(standing.links[["a", "b"]].to_numpy())
    of_ring = len(ring)
    assert of_drawn > 200 and of_trees > 1_000 and of_ring > 60
    assert np.array_equal(banks.x, np.r_[drawn.x, trees.x, standing.xy[ring, 0]])
    assert np.array_equal(banks.y, np.r_[drawn.y, trees.y, standing.xy[ring, 1]])
    forest, kept = forest_of(build), kept_of_the_forest(build)
    a_capillary = np.full(of_ring, 0.5 * build.lumen)
    assert np.array_equal(
        banks.radius, np.r_[drawn.radius, 0.5 * forest.lumen[kept], a_capillary]
    )
    assert np.array_equal(banks.depth[:of_drawn], drawn.depth)
    assert np.array_equal(banks.depth[of_drawn:solid], graph.depth[trees.node])
    assert np.isnan(banks.depth[solid:]).all()
    nothing = np.zeros(of_ring, dtype=int)
    assert np.array_equal(banks.vtype, np.r_[drawn.vtype, forest.vtype[kept], nothing])
    of_a_branch = ~np.isin(kept, forest.parent)
    assert banks.tip.dtype == bool and 50 < of_a_branch.sum() < 0.5 * of_trees
    assert np.array_equal(banks.tip[of_drawn:solid], of_a_branch)
    assert not banks.tip[:of_drawn].any() and not banks.tip[solid:].any()

    # the piece of its vessel that ends at a node
    parent = np.full(len(banks.x), -1)
    parent[drawn.a] = drawn.b
    hangs, port = forest.parent[kept], ports_of(build)
    number = np.full(len(forest.x), -1)
    number[kept] = of_drawn + np.arange(of_trees)
    parent[of_drawn:solid] = np.where(hangs >= 0, number[np.maximum(hangs, 0)], port)
    assert np.array_equal(banks.parent, parent)
    assert (parent[of_drawn:solid] >= 0).sum() > 1_000 and (parent[solid:] == -1).all()

    # the zone beside an artery that stays free
    artery = banks.vtype == ARTERY
    beside = of_box.free_beside_an_artery(
        banks.x[artery], banks.y[artery], banks.radius[artery]
    )
    assert np.array_equal(banks.free[artery], beside) and not banks.free[~artery].any()
    for some in (slice(0, of_drawn), slice(of_drawn, solid)):
        assert (banks.free[some] > 0.0).sum() > 10

    # which way the tip of the vessel lies
    along = np.column_stack([banks.along_x, banks.along_y])
    of_eye = capillaries._side_trees_of_the_eye(build)
    way = np.column_stack([forest.x - of_eye.from_x, forest.y - of_eye.from_y])[kept]
    way /= np.hypot(*way.T)[:, None]
    assert along[of_drawn:solid] == pytest.approx(way, abs=1e-12)
    piece = np.column_stack(
        [drawn.x[drawn.a] - drawn.x[drawn.b], drawn.y[drawn.a] - drawn.y[drawn.b]]
    )
    piece /= np.hypot(*piece.T)[:, None]
    assert along[drawn.a] == pytest.approx(piece, abs=1e-12)
    roots = np.setdiff1d(drawn.b, drawn.a)
    for root in roots.tolist():
        begins = piece[drawn.b == root]
        assert np.abs(begins - along[root]).max(axis=1).min() < 1e-12
    assert len(roots) > 3 and (along[solid:] == 0.0).all()

    # the same nodes as places
    assert np.array_equal(at.xy, np.column_stack([banks.x, banks.y]))
    asks = np.select([banks.vtype == ARTERY, banks.vtype == VEIN], [FEEDING, DRAINING])
    assert np.array_equal(at.what, asks) and at.port.all()
    assert np.array_equal(at.node[:solid], np.arange(solid)) and (at.node[solid:] == -1).all()
    chain = links["role"].to_numpy() == RING
    whole = [standing.xy[standing.links[end].to_numpy()] for end in ("a", "b")]
    gap = in_a_gap(build, *(0.5 * (whole[0] + whole[1])).T)
    assert trees.record["ring_pieces_left_out"] == gap.sum() > 10
    for end, there in zip(("a", "b"), whole):
        assert np.array_equal(at.xy[links[end].to_numpy()[chain]], there[~gap]), end
        assert (links[end].to_numpy()[chain] >= solid).all()
    assert np.array_equal(links["radius"][chain], standing.links["radius"][~gap])
    arrivals = links[~chain]
    assert len(arrivals) == trees.record["arrivals_joined_to_the_ring"] >= 3
    assert ((arrivals["a"] < solid) & (arrivals["b"] >= solid)).all()

    # what the bed is told of the tissue
    x0, x1, y0, y1 = of_box.padded_box
    x, y = np.meshgrid(np.linspace(x0, x1, 120), np.linspace(y0, y1, 110))
    assert np.array_equal(laid["length"](x, y), of_box.length(SUPERFICIAL, x, y))
    deep = laid["depth"](x, y)
    assert np.array_equal(deep, build.layers.bed_depth(SUPERFICIAL, x, y))
    assert (deep != of_box.depth(SUPERFICIAL, x, y)).any()
    assert np.array_equal(laid["outside"](x, y), of_box.outside(SUPERFICIAL, x, y))
    assert np.array_equal(laid["warp"](x, y), of_box.warp_share(x, y))
    below = of_box.barrier(INTERMEDIATE, x, y)[0] <= 0.0
    below &= of_box.length(INTERMEDIATE, x, y) >= build.params["least_length"]
    assert np.array_equal(laid["can_dive"](x, y), below) and 0 < below.mean() < 1
    (disc_x, disc_y), radius = (
        little.state["anat"]["disc"],
        little.state["anat"]["disc_radius"],
    )
    away = np.array([0.0, 0.5, 1.029, 1.031, 1.04, 2.0]) * radius
    for angle in np.linspace(0.0, 2 * np.pi, 7):
        about = disc_x + away * np.cos(angle), disc_y + away * np.sin(angle)
        assert laid["stands"](*about).tolist() == [False] * 3 + [True] * 3


def test_a_field_with_side_trees_at_the_nerve_head_has_no_ring_and_no_line_on_it(
    field: Any, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Far from the fovea a field with side trees has no terminal ring and no inner edge: its
    lines stand on the drawn vessels and on the side trees alone, and are told of no edge.
    Here the field lies half on the nerve head, 0.5 mm at its temporal edge. No tree node
    stands within 1.05 disc radii of the centre of the disc and no node of a line within
    1.03, while a line may stand on a drawn vessel nearer to it. The field is built on the
    plan of the small field, whose side trees are those of the whole eye, and grows none.

    It is a network of the format in which nothing ends blind or lies on no way in the field
    proper, and its description has the counts that every field with side trees has, in the
    same order: of the arrivals at the avascular zone none is joined to a ring."""

    def grown(*given: Any, **named: Any) -> None:
        raise AssertionError("the side trees of the eye were grown a second time")

    calls: list[dict[str, Any]] = []
    monkeypatch.setattr(side_trees, "grow", grown)
    monkeypatch.setattr(lines, "lay", noted(lines.lay, calls))
    (disc_x, disc_y), radius = (capillary_eye[0]["anat"][n] for n in ("disc", "disc_radius"))
    edge = float(disc_x) - float(radius), float(disc_y)
    build = capillaries._built(*capillary_eye, edge, 0.5, plan=field.plan)
    nodes, segments, meta, layer_grid = build.result
    interchange.validate(nodes, segments, meta, layer_grid)
    assert not build.fields.near_fovea and forest_of(build) is forest_of(field)
    (laid,) = calls
    assert laid["outside"] is None and len(laid["places"].links) == 0
    assert len(laid["banks"].x) == len(build.drawn.x) + len(build.side_trees.x)
    assert not (segments["role"] == RING).any()
    assert meta["avascular_zone"]["outline_mm"] is None
    counts = meta["side_trees"]["field"]
    assert tuple(counts) == COUNTS_OF_A_FIELD
    assert counts["arrivals_joined_to_the_ring"] == counts["ring_pieces_left_out"] == 0
    assert counts["tree_nodes_kept"] == len(kept_of_the_forest(build)) > 5_000

    of_lines = laid["returned"]
    in_the_open = ~of_lines.of_place
    for at_x, at_y, nearest in (
        (of_lines.x[in_the_open], of_lines.y[in_the_open], LINES_FROM_THE_DISC),
        (build.side_trees.x, build.side_trees.y, TREES_FROM_THE_DISC),
    ):
        radii = np.hypot(at_x - disc_x, at_y - disc_y) / radius
        assert nearest < radii.min() < nearest + 0.02
    of_the_roles = np.isin(segments["role"].to_numpy(), (ARTERIOLE, VENULE))
    assert (of_the_roles & (segments["bed"].to_numpy() == SUPERFICIAL)).sum() > 100
    found = capillary_anatomy.without_a_way(network_of(build))
    assert found["vessels"] > 50
    assert found["blind_ends"] == found["on_no_way"] == found["islands"] == 0


def test_a_tree_node_whose_port_the_box_does_not_have_is_a_fault_of_the_build(
    little: Little, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first node of a tree hangs on the drawn node of its port, and a node nearer to
    its port along its tree than 0.06 mm reads its depth there: the drawn vessels of a box
    have to hold the port of every such node that the box keeps. In every build that was
    made they do. A build in which they did not would be a fault of the package and none of
    what it was given: it ends with an error that says how many such nodes were found,
    before a node of a tree comes into the graph. A node that is neither may have its port
    outside the box."""
    build, table = little.build, capillary_eye[1]
    forest, kept = forest_of(build), kept_of_the_forest(build)
    needed = (forest.parent[kept] < 0) | (forest.along[kept] < BLEND)
    assert 100 < needed.sum() < 0.8 * len(kept)
    cut = side_trees.cut_by_node
    step = capillaries._STEPS.index(capillaries._side_trees_of_the_box)

    def without_ports(which: np.ndarray) -> Any:
        """The field up to its side trees, on a cut in which the nodes given have no port."""

        def of_the_box(*given: Any) -> dict[str, np.ndarray]:
            found = cut(*given)
            return {**found, "port": np.where(which, -1, found["port"])}

        monkeypatch.setattr(side_trees, "cut_by_node", of_the_box)
        begun = capillaries._begin(
            little.state, table, *LITTLE_FIELD, None, None, build.plan, False, None
        )
        for made in capillaries._STEPS[:step]:
            begun = made(begun)
        return begun

    begun = without_ports(np.ones(len(kept), dtype=bool))
    nodes = len(begun.graph.x)
    with pytest.raises(RuntimeError) as fault:
        capillaries._side_trees_of_the_box(begun)
    message = str(fault.value)
    assert message.startswith(f"{int(needed.sum())} nodes of side trees")
    assert "than 0.06 mm" in message and "are no drawn nodes of the box" in message
    assert len(begun.graph.x) == nodes == len(begun.drawn.x) and begun.side_trees is None
    begun = capillaries._side_trees_of_the_box(without_ports(~needed))
    assert len(begun.graph.x) == nodes + len(kept)


def test_side_trees_of_another_fine_mesh_are_refused(
    little: Little, capillary_eye: Eye
) -> None:
    """The side trees of an eye are grown on its fine mesh, and a plan keeps them for the
    fields of one growth state: a field whose growth state has other half axes of the fine
    mesh than those on which the kept trees were grown is refused, and the message gives
    both."""
    state, table = capillary_eye
    wider = {**state, "params": {**state["params"], "fine_axes": (1.4, 1.2)}}
    with pytest.raises(ValueError) as refused:
        capillaries.network(wider, table, *LITTLE_FIELD, plan=little.build.plan)
    message = str(refused.value)
    assert "The side trees that this plan keeps were grown on a fine mesh" in message
    assert str(LITTLE_MESH) in message and str((1.4, 1.2)) in message
    assert "state['params']['fine_axes']" in message


###########################################
# What is refused                         #
###########################################


# A value for a parameter with which no field with side trees is built, and how the refusal
# begins: of the field, of its drawn vessels, of the trees and of the lines.
OF_THE_BEDS = "of the capillary beds is"
REFUSED: list[tuple[str, Any, str]] = [
    ("tree_piece", 0.018, f"'tree_piece' {OF_THE_BEDS} at most 0.017 mm where a field is"),
    ("halo", 1.39, f"'halo' {OF_THE_BEDS} 1.39 mm, and a side tree reaches up to 1.4 mm"),
    (
        "side_tree_farthest",
        1.51,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and a side tree reaches up to 1.51 mm",
    ),
    (
        "side_tree_waviness",
        1.01,
        f"'side_tree_waviness' {OF_THE_BEDS} a share from 0 to 1, like 0.32; got 1.01",
    ),
    (
        "side_tree_waviness",
        -0.01,
        f"'side_tree_waviness' {OF_THE_BEDS} a share from 0 to 1, like 0.32; got -0.01",
    ),
    (
        "side_tree_ring_lumen",
        0.0,
        f"'side_tree_ring_lumen' {OF_THE_BEDS} a number above 0, like 0.916; got 0.0",
    ),
    (
        "side_tree_ring_farther",
        0.51,
        f"'side_tree_ring_farther' {OF_THE_BEDS} a distance from 0 to 0.5 mm, like 0.015; "
        "got 0.51",
    ),
    (
        "side_tree_ring_farther",
        -0.01,
        f"'side_tree_ring_farther' {OF_THE_BEDS} a distance from 0 to 0.5 mm, like 0.015",
    ),
    (
        "side_tree_ring_broken",
        1.01,
        f"'side_tree_ring_broken' {OF_THE_BEDS} a share from 0 to 1, like 0.18; got 1.01",
    ),
    (
        "side_tree_ring_broken",
        -0.01,
        f"'side_tree_ring_broken' {OF_THE_BEDS} a share from 0 to 1, like 0.18; got -0.01",
    ),
    ("side_tree_knee_um", 0.0, f"'side_tree_knee_um' {OF_THE_BEDS} a lumen above 0 um"),
    (
        "side_tree_meander_um",
        30.0,
        f"'side_tree_meander_um' {OF_THE_BEDS} 30.0: over waves of 0.28 to 0.7 mm",
    ),
    (
        "side_tree_generations",
        11,
        "'side_tree_generations' of the rule of the side trees is a whole number from 0",
    ),
    (
        "side_tree_longest",
        0.05,
        "'side_tree_longest' of the rule of the side trees is above 'side_tree_shortest'",
    ),
    ("line_cell", 0.0, "'line_cell' of the rule of a bed in lines is above 0; got 0.0"),
    (
        "line_between",
        (0.130, 0.024),
        "'line_between' of the rule of a bed in lines is two finite numbers above 0",
    ),
    (
        "line_dive_every",
        0.001,
        "'line_dive_every' of the rule of a bed in lines is at least one cell ('line_cell'",
    ),
    ("line_tip_mm", 0.6, "'line_tip_mm' of the rule of a bed in lines is at most 0.5 mm"),
]


@pytest.mark.parametrize(
    "name, value, words", REFUSED, ids=[f"{name} {value}" for name, value, _ in REFUSED]
)
def test_a_field_with_side_trees_refuses_what_nothing_can_be_built_with(
    name: str, value: Any, words: str, capillary_eye: Eye
) -> None:
    """A number with which a field with side trees cannot be built is refused by the name of
    its parameter, where a field is asked for, where it is checked and where there is no eye
    yet, in the same words and before anything is built. Drawn pieces of more than 0.017 mm,
    since a side tree reads the walls of the drawn vessels at their nodes; a halo below the
    farthest that a side tree reaches from its port, since a part of a tree that stands
    without its foot must not come into what is saved; a share of the waviness outside 0 to
    1; a ring without a lumen, one of which more than all or less than nothing is broken and
    vessels that arrive inside the declared outline or more than 0.5 mm outside it; and
    every number that the rule of the drawn vessels, that of the trees or that of the lines
    refuses, with the names of the numbers of these rules given as those of their
    parameters. Without side trees none of them is asked, and the same value is taken."""
    state, table = capillary_eye
    asked = {**WITH_SIDE_TREES, name: value}
    said = []
    for refuses in (
        lambda: capillaries.check_parameters(asked),
        lambda: capillaries.check_field(state, *SMALL_FIELD, asked),
        lambda: capillaries.network(state, table, *SMALL_FIELD, asked),
    ):
        with pytest.raises(ValueError) as refused:
            refuses()
        said.append(str(refused.value))
    assert said[0] == said[1] == said[2]
    assert said[0].startswith(f"Parameter {words}")
    assert capillaries.check_field(state, *SMALL_FIELD, {name: value}) > 0.0


def test_side_trees_are_refused_with_every_row_of_the_node_table_drawn(
    capillary_eye: Eye,
) -> None:
    """Side trees are built with stems only. With every row of the node table drawn
    (``stems`` 0) a field with side trees is refused, by the names of the two parameters:
    where a field is asked for, where it is checked, where its plan is made and where there
    is no eye yet. Each of the two parameters alone is taken, and the parameters of the beds
    themselves refuse neither."""
    state, table = capillary_eye
    both = {**WITH_SIDE_TREES, "stems": 0}
    assert bed_params.parameters(both)["side_trees"] == 1
    for refuses in (
        lambda: capillaries.network(state, table, *SMALL_FIELD, both),
        lambda: capillaries.check_field(state, *SMALL_FIELD, both),
        lambda: capillaries.check_parameters(both),
        lambda: wiring.eye_plan(state, table, both),
    ):
        with pytest.raises(ValueError) as refused:
            refuses()
        message = str(refused.value)
        assert "Parameter 'side_trees' of the capillary beds is 1" in message
        assert "parameter 'stems' is 0: side trees are built with stems only" in message
    for alone in (WITH_SIDE_TREES, {"stems": 0}, {"side_trees": 0, "stems": 0}):
        assert capillaries.check_field(state, *SMALL_FIELD, alone) > 0.0


def test_what_a_field_with_side_trees_takes_at_its_bounds(
    capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Taken are drawn pieces of exactly 0.017 mm, a halo of exactly the farthest that a side
    tree reaches, a share of the waviness of 0 and of 1, a terminal ring of which nothing or
    all is broken and vessels that arrive on the declared outline or 0.5 mm outside it, and
    the defaults. The door of the parameters builds nothing and returns nothing: no plan is
    made, no drawn vessel is cut, no forest is grown and no bed is laid or grown."""
    state, _ = capillary_eye

    def not_to_be_asked(*given: Any, **more: Any) -> None:
        raise AssertionError("the door of the parameters builds nothing")

    for module, name in (
        (wiring, "eye_plan"),
        (wiring, "drawn_with_side_trees"),
        (fields, "drawn"),
        (side_trees, "grow"),
        (lines, "lay"),
        (beds, "grow_bed"),
    ):
        monkeypatch.setattr(module, name, not_to_be_asked)
    assert LONGEST_DRAWN_PIECE == capillaries._LONGEST_PIECE_UNDER_TREES
    farthest = bed_params.PARAMS["side_tree_farthest"]
    for taken in (
        {},
        capillaries.parameters(WITH_SIDE_TREES),
        {"tree_piece": LONGEST_DRAWN_PIECE},
        {"halo": farthest},
        {"halo": 1.0, "side_tree_farthest": 1.0},
        {"side_tree_waviness": 0.0, "side_tree_ring_broken": 0.0},
        {"side_tree_waviness": 1.0, "side_tree_ring_broken": 1.0},
        {"side_tree_ring_farther": 0.0},
        {"side_tree_ring_farther": 0.5},
    ):
        asked = {**taken, **WITH_SIDE_TREES}
        assert capillaries.check_parameters(asked) is None
        assert capillaries.check_field(state, *SMALL_FIELD, asked) > 0.0


###########################################
# In processes of their own               #
###########################################


def test_a_field_with_side_trees_from_another_process_and_with_its_blood_is_the_field(
    field: Any, capillary_eye: Eye, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """A fresh process that hashes its text otherwise, that is told nothing of the layers of
    the eye where the small field was handed them, that grows the forest of the eye for
    itself and that is asked for the blood of the field builds the same field: the nodes, the
    pieces, the lumens, the labels, the layer grid and the description are those that the
    field has without its blood, to the last bit, but for the three columns of the blood and
    the entry of the description that says how it was solved. So nothing in the growth of a
    forest, in a bed in lines or in a build with them depends on the order of a set or a
    dictionary, or on what was built before, and nothing of a network follows from its
    blood.

    A side tree is solved with the beds, as every piece is that is no kept segment, and blood
    is kept at every node of the solve that is no root to 1e-7 of what passes through it. The
    trees have the pressures that follow from the places and the lumens with which they are
    drawn: those of the plan, thinned towards the ends from which side trees go on, and not
    those of the node table. A part that reaches no node of a kept vein in what is saved has
    no flow and is counted: such parts lie at the border of what the field saves, and none
    lies in the field proper."""
    (centre, side), (_, table) = SMALL_FIELD, capillary_eye
    field_in_a_process(
        capillary_eye_file,
        centre,
        side,
        tmp_path / "blood",
        WITH_SIDE_TREES,
        flow=True,
        PYTHONHASHSEED="4242",
    )
    nodes, segments, meta, layer_grid = interchange.load(tmp_path / "blood")
    interchange.validate(nodes, segments, meta, layer_grid)
    assert meta["flow"]["solved"] is True and np.isfinite(segments["flow"]).mean() > 0.97
    bare_meta = field.result[2]
    assert bare_meta["flow"]["solved"] is False and field.result[1]["flow"].isna().all()
    nothing = np.nan
    without_blood = (
        nodes.assign(pressure=nothing),
        segments.assign(flow=nothing, speed=nothing),
        {**meta, "flow": bare_meta["flow"]},
        layer_grid,
    )
    tables_are_the_same(without_blood, field.result)
    assert list(meta) == list(bare_meta) and without_blood[2] == bare_meta
    interchange.save(tmp_path / "here", *field.result)
    interchange.save(tmp_path / "there", *without_blood)
    here, there = files_of(tmp_path / "here"), files_of(tmp_path / "there")
    assert here == there and all(len(held) > 10_000 for held in here.values())

    flow, role, bed = (segments[name].to_numpy() for name in ("flow", "role", "bed"))
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    made, known = role != KEPT, np.isfinite(flow)
    assert known[~made].all()
    count, part = parts_of_the_solve(nodes, segments)
    on_vein = np.zeros(len(nodes), dtype=bool)
    veins = ~made & (segments["kind"].to_numpy() == VEIN)
    on_vein[a[veins]] = True
    on_vein[b[veins]] = True
    drained = np.zeros(count, dtype=bool)
    drained[part[made & (on_vein[a] | on_vein[b])]] = True
    assert np.array_equal(known[made], drained[part[made]])
    unsolved = meta["flow"]["unsolved"]
    assert unsolved["parts"] == int((~drained).sum())
    assert unsolved["pieces"] == int((made & ~known).sum()) < 0.02 * len(segments)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    outside = np.maximum(
        np.abs((x[a] + x[b]) / 2 - centre[0]), np.abs((y[a] + y[b]) / 2 - centre[1])
    )
    assert outside[made & ~known].min(initial=np.inf) > side / 2
    of_trees = np.isin(role, (ARTERIOLE, VENULE)) & (bed == SUPERFICIAL)
    assert known[of_trees].mean() > 0.95

    roots = meta["flow"]["roots"]
    leaving, through = balance(nodes, segments)
    is_root = np.zeros(len(nodes), dtype=bool)
    is_root[[root["node"] for root in roots]] = True
    inner = (through > 1e-12) & ~is_root
    assert inner.sum() > 10_000 and is_root.sum() > 60
    assert (np.abs(leaving[inner]) <= 1e-7 * through[inner]).all()

    # the pressures of the trees, by the places and the lumens with which they are drawn
    plan, whole = field.plan, drawn_over_the_mesh(field)
    drawn_with, at_a_row = plan.radius.copy(), whole.row >= 0
    row_of_table = plan.table["node"].to_numpy()[whole.row[at_a_row]]
    thinned = forest_of(field).thinned[at_a_row][row_of_table >= 0]
    np.minimum.at(drawn_with, row_of_table[row_of_table >= 0], thinned)
    assert (drawn_with < plan.radius).sum() > 1_000
    blood_flow = meta["flow"]["blood_flow_mm3_s"]
    as_drawn = pressures_of_the_trees(
        table.assign(x=plan.x, y=plan.y, radius=drawn_with), blood_flow
    )
    of_the_plan = pressures_of_the_trees(table.assign(radius=plan.radius), blood_flow)
    of_the_table = pressures_of_the_trees(table, blood_flow)
    on_kept = np.zeros(len(nodes), dtype=bool)
    on_kept[np.r_[a[~made], b[~made]]] = True
    row = nodes["tree_node"].to_numpy()
    stands = np.flatnonzero(on_kept & (row >= 0))
    pressure = nodes["pressure"].to_numpy()[stands]
    assert len(stands) > 100
    assert pressure == pytest.approx(as_drawn[row[stands]], abs=1e-9)
    for other in (of_the_plan, of_the_table):
        assert np.abs(pressure - other[row[stands]]).max() > 0.1


def test_two_fields_with_side_trees_hold_the_same_tissue(
    field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """A second field of the eye that overlaps the small field, built with side trees in a
    process of its own, holds the pieces of the small field where both save tissue: every
    piece is in both with its two ends and its lumen to the last bit and with its labels, the
    pieces of the side trees and the lines between them among them, no strand that both hold
    whole has two numbers, the layer grids agree and both give the same terminal ring. That
    process is given no plan: it grows the forest of the eye for itself, so the trees of an
    eye are the same from every process, and a field takes from them what its own box
    holds."""
    told = field_in_a_process(
        capillary_eye_file,
        *OTHER_FIELD,
        tmp_path / "other",
        WITH_SIDE_TREES,
    )
    other = interchange.load(tmp_path / "other")
    print(f"\nthe field took {told['seconds']:.0f} s and {told['peak_bytes'] / 2**20:.0f} MB")
    assert other[2]["side_trees"]["forest"] == field.result[2]["side_trees"]["forest"]
    assert other[2]["side_trees"]["field"] != field.result[2]["side_trees"]["field"]
    found = same_tissue(other, field.result)
    assert found["pieces"] > 5_000 and found["whole_strands"] > 500
    assert not len(found["alone"]), first_alone(found["alone"])
    assert found["whole_under_two_numbers"] == 0
    same_grid, points = found["grid"]
    assert same_grid and points > 5_000 and found["outline"]
    of_trees = np.isin(other[1]["role"].to_numpy(), (ARTERIOLE, VENULE))
    assert (of_trees & (other[1]["bed"].to_numpy() == SUPERFICIAL)).sum() > 1_000


def test_a_wider_halo_saves_the_same_network_with_side_trees(
    field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """Built with a halo of 2.0 mm, in a process of its own, the small field with side trees
    saves the network that it saves with the default halo of 1.5 mm, to the last bit: the
    wider box keeps more trees, has more parts of trees without their foot and lays more
    lines, and what the field saves does not change.

    That is the reach of the rules as it was measured on one field. How far a line that is
    joined to others reads has no proven bound, and a failure here is a rule that read
    beyond 1.5 mm."""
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
    assert len(wide[2]["pathways"]) > len(default[2]["pathways"])
    tables_are_the_same(wide, default)
    for entry in ("saved_length_mm", "saved_share", "left_saved"):
        assert wide[2]["removed"][entry] == default[2]["removed"][entry], entry
    mine, theirs = default[2]["side_trees"], wide[2]["side_trees"]
    assert theirs["forest"] == mine["forest"]
    assert theirs["lines"]["pieces_kept"] > mine["lines"]["pieces_kept"]
    for name in ("tree_nodes_kept", "parts_without_their_foot"):
        assert theirs["field"][name] > mine["field"][name], name
    assert theirs["field"]["pieces_saved"] == mine["field"]["pieces_saved"]


###########################################
# The small field with side trees, pinned #
###########################################

# The small field of the eye of the fixtures with side trees as the package builds it, on
# the layers that go with them: measured where numpy computes as it did when the reference
# networks were made, on the eye of ``THE_EYE_OF_THE_SMALL_FIELD``. ``whole`` is
# ``whole_of`` the field and the rest ``counted`` of it, both of
# ``test_retina_capillaries.py``. To be measured again, and said to be, when a rule or a
# number of a field with side trees or of the beds is meant to change.
THE_SMALL_FIELD_WITH_SIDE_TREES: dict[str, Any] = {
    "whole": "a820337b64b12955c3f683a1ce5d8943079b44a95e2fc63439d7525443ead29e",
    "nodes": 37306,
    "pieces_by_role": [1075, 360, 2935, 1958, 546, 152, 62, 27483, 170, 289, 1046, 2836],
    "length_by_bed_mm": [12.3980903, 126.636758, 110.631099, 97.0237628, 40.2292159],
    "radius_by_role_um": [
        14.5523139,
        6.61941563,
        4.59904503,
        4.84195994,
        5.86516744,
        6.71386352,
        8.46674536,
        3.26073578,
        2.80336008,
        3.06697914,
        3.23906602,
        3.24344121,
    ],
}
# ``sampled`` of that field: two pieces of every role, the places of their nodes to a
# tenth of a nanometre and their lumens to a tenth of a femtometre.
PIECES_OF_THE_SMALL_FIELD_WITH_SIDE_TREES = """
+0.9367634418 +0.7051367796 +0.0302494912 +0.9264457081 +0.7019786778 +0.0307267659 0.0110346616425 0 1 2
+1.3217829754 -1.5161017769 +0.0310416326 +1.3100503553 -1.5165799757 +0.0310114883 0.0200798665624 0 1 2
+0.5334397603 -0.7242487802 +0.0157350828 +0.5257148996 -0.7265954225 +0.0154904580 0.0089132936755 1 1 1
+0.9716340781 +0.5664999908 +0.0296271956 +0.9636513913 +0.5641137668 +0.0294564837 0.0096306165421 1 1 2
+0.3191530380 -0.6931710086 +0.0412285295 +0.3238753441 -0.6995612896 +0.0384745157 0.0049200622916 2 1 1
+0.9484493598 -0.8881987093 +0.1063368101 +0.9553666730 -0.8880798467 +0.1076349936 0.0039324663650 2 2 1
+0.5199957245 -0.2293841046 +0.0338374421 +0.5268275829 -0.2342178584 +0.0350848903 0.0044096508865 3 1 2
+0.9273252151 +0.3347498091 +0.0649038170 +0.9326521981 +0.3296411432 +0.0683315726 0.0064329999471 3 1 2
+0.3144659243 +0.4999876933 +0.0212596777 +0.3158608602 +0.5012168217 +0.0326287464 0.0070913327894 4 4 1
+1.0260718317 -0.7156039320 +0.1232043990 +1.0313876646 -0.7089073791 +0.1279108320 0.0050928662760 4 4 1
+0.5589708949 -0.3002999153 +0.0507156324 +0.5613360556 -0.3001446485 +0.0396474564 0.0056408329007 5 4 2
+0.7740778652 -0.1477579337 +0.0420397231 +0.7763077498 -0.1460373110 +0.0313268613 0.0056408329007 5 4 2
+0.6877110286 +0.6536945195 +0.1506401908 +0.6955914158 +0.6528762583 +0.1503525545 0.0087244882197 6 3 2
+0.9582065743 +0.6534838765 +0.1562560246 +0.9663342200 +0.6502363478 +0.1563169376 0.0083090363997 6 3 2
+0.4628065542 +0.2364488790 +0.0247213340 +0.4678899248 +0.2316906197 +0.0236226748 0.0038324435282 7 1 3
+1.1427411100 -0.1672813164 +0.1266185177 +1.1487534712 -0.1681994176 +0.1307027802 0.0029493185256 7 2 3
-0.2803494948 -0.2133407707 +0.0057493647 -0.2752249410 -0.2042924203 +0.0051742068 0.0025290234539 8 1 3
+0.0593217526 -0.3186840909 +0.0056818552 +0.0673755482 -0.3183594489 +0.0061059953 0.0024473524073 8 1 3
-0.2159073739 -0.5034955852 +0.0227173991 -0.2153682237 -0.5085228547 +0.0270540550 0.0027047393496 9 2 3
+0.3256074120 -0.3905001291 +0.0465207834 +0.3348618696 -0.3877937201 +0.0497190034 0.0033793609850 9 2 3
+1.2823356722 -0.8675643001 +0.0220308716 +1.2938214700 -0.8647389797 +0.0221356081 0.0034361611891 10 0 3
+1.5430747004 +0.2464223174 +0.0244196725 +1.5542624915 +0.2487340469 +0.0245958645 0.0034668032005 10 0 3
+0.3796355545 -0.6813496184 +0.1041686876 +0.3964356500 -0.6782814499 +0.1102210184 0.0035560823807 11 4 3
+1.0457921877 +0.4866389181 +0.0978097296 +1.0463697068 +0.4868975660 +0.0867508139 0.0032898871402 11 4 3
"""


def test_the_small_field_with_side_trees_is_the_field_that_is_pinned(
    field: Any, capillary_eye: Eye
) -> None:
    """The small field with side trees is held as it is, so that a change of what a field
    with side trees is, is seen: the drawn vessels under side trees, the forest of the eye
    and its lumens, the trees that the box keeps and their depth, the terminal ring on the
    line from arrival to arrival, the lines of the superficial bed, and what every later
    step makes of all of it.

    Where numpy computes as it did when the numbers were taken and the eye that is grown here
    is the eye of that machine in every digit of its node table
    (``THE_EYE_OF_THE_SMALL_FIELD``), every count is the pinned one, lengths and lumens are
    the pinned ones to their last stored digit, every stored piece is in the field and the
    hash of what is whole in it is the stored one. Everywhere else the field is held within
    tolerances: its nodes, its pieces by role, its length by bed and the mean lumen of every
    role near the pinned ones, and of the stored pieces, two of every role, all but two at
    most in it.

    The tolerances are about twice the most by which the field moved in twenty trials on the
    machine of the pin. No other machine was at hand: the trials imitate one. In ten of them
    the node table of the eye had other last digits; or, in the modules of the beds, a fifth
    of the numbers that numpy's exponentials, logarithms, powers, sines, cosines, hypotenuses
    and arc tangents gave was moved by its last digit, and the filtered noise of the lines by
    the last digit of its largest number; or both. The field then had at most 4 nodes more or
    less than the 38,191 of the pin, 5 pieces of a role and 0.055 mm of a bed, the mean lumen
    of a role moved by 1.5e-3 of itself at the most, and all 24 stored pieces were in it. In
    the other ten the node table had one node less as well, drawn at random in and about the
    field, since the path of a vessel can have a node more or less where another library
    computes it. Nine of these fields moved by up to 13 nodes, 19 pieces of a role, 0.2 mm of
    a bed and 1.6e-3 of a lumen. One moved farther, in which an artery of 12 um in the field
    had lost the node: 96 nodes, 63 pieces of the largest role and 5 % of a small one, 1.3 %
    of the length of a bed, 4.4e-3 of a lumen, and one of the stored pieces was not in it.
    That is an imitation and no bound: how far the field of another library lies from the
    pinned one was not measured."""
    made = field.result
    nodes, segments = made[0], made[1]
    pinned, found = THE_SMALL_FIELD_WITH_SIDE_TREES, counted(made)
    by_role = np.array(pinned["pieces_by_role"])
    print(f"\nthe field has {found['nodes']} nodes, pieces by role {found['pieces_by_role']}")
    print(f"length by bed {found['length_by_bed_mm']}, lumens {found['radius_by_role_um']}")
    assert found["nodes"] == pytest.approx(pinned["nodes"], rel=5e-3)
    moved = np.abs(np.array(found["pieces_by_role"]) - by_role)
    assert (moved <= np.maximum(30, 0.04 * by_role)).all()
    assert found["length_by_bed_mm"] == pytest.approx(
        pinned["length_by_bed_mm"], rel=2.5e-2, abs=2 * A_BED_MAY_MOVE_MM
    )
    assert found["radius_by_role_um"] == pytest.approx(pinned["radius_by_role_um"], rel=1e-2)

    rows = PIECES_OF_THE_SMALL_FIELD_WITH_SIDE_TREES.strip().splitlines()
    stored = np.array([row.split() for row in rows], dtype=float)
    assert len(stored) == 2 * np.count_nonzero(by_role) == 24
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
    print(f"{int(there.sum())} of the {len(stored)} stored pieces are in it")
    assert there.sum() >= len(stored) - 2

    eye = node_table_of(capillary_eye)
    print(f"numpy computes as {sources.environment()[:16]}, the node table is {eye[:16]}")
    if sources.in_reference_environment() and eye == THE_EYE_OF_THE_SMALL_FIELD:
        assert there.all() and np.array_equal(sampled(made)[:, 7:], stored[:, 7:])
        assert found["nodes"] == pinned["nodes"] and found["pieces_by_role"] == list(by_role)
        for name in ("length_by_bed_mm", "radius_by_role_um"):
            assert found[name] == pytest.approx(pinned[name], rel=1e-8), name
        assert whole_of(made) == pinned["whole"]
