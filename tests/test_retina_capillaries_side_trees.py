"""A field that is built with side trees (``side_trees`` 1).

With the parameter ``side_trees`` at 1 a field draws the vessels of the node table by a rule
of its own, takes the side trees of its eye, the small arterioles and venules that
``retina/side_trees.py`` grows once for an eye, keeps those of its box, and has its three beds
laid in lines by ``retina/lines.py``: the superficial one between the side trees, the deep one
on the ways that ``retina/downhill.py`` finds to the crowns that ``retina/crowns.py`` grows at
the feet of the collecting venules. What a forest is, what a crown is, what a way is and what a
bed in lines is, the tests of the four modules hold (``test_retina_side_trees.py``,
``test_retina_crowns.py``, ``test_retina_downhill.py``, ``test_retina_lines.py``), how a
branch draws its vessel to its side ``test_retina_capillaries_corners.py``, and what the drawn
table, the plan, the fields, the places and the layers make of side trees those of these
modules (``test_retina_drawn_table.py``, ``test_retina_wiring.py``, ``test_retina_fields.py``,
``test_retina_places.py``, ``test_retina_layers.py``). By how much a vessel is wider for what
drains through it holds ``test_retina_drains.py``. Here a field is held as a whole.

Two fields of the eye of the session, seed 12, are read. The *small field*, 1.5 mm at
(0.6137, -0.4051), is built in a process of its own, and its build is read from a file with
every stage: the side trees of a whole eye take about 0.4 GB while they grow, which the
process of the tests is not to carry. It is given the layers that belong to side trees
(``layers.SIDE_TREE_LAYERS``); every other field here says nothing of its layers. The
*little field*, 0.4 mm at (0.25, 0.1), is built in the process of the tests, on the same eye
with a fine mesh that is made small, so that its forest is small; what a field hands to the
modules that grow the trees and lay the beds is written down while it is built.

Held of the small field: it is a network of the format and says what became of its trees; its
trees are those of the forest of the eye, node for node and piece for piece, in the graph and
in the files; its drawn vessels stand where the plan of the eye has them, beside the segments
of the node table, but for the corners that they make where branches leave them, which move
all that lies about these places, and thin towards the ends from which side trees go on; its
terminal ring lies on the line from arrival to arrival, the arrivals are joined to it, and it
has gaps; the label of its avascular zone is the innermost closed way of its vessels; its deep
bed drains by the crowns of its collecting venules; nothing of the field that is not drawn
ends blind or lies on no way in the field proper. In processes of their own the same field
with its blood, a second field that overlaps it and the same field with a wider halo are built
and held against it. And the field is pinned, as the field without side trees is in
``test_retina_capillaries.py``.

Nothing here says that such a bed looks like one of a retina, and no test but the pin holds a
default of a number of the trees, of the lines or of the crowns. What is pinned is to be
measured again when a rule or a number of it is meant to change.
"""

import collections
import copy
import dataclasses
import inspect
import json
import math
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
from scipy.spatial.distance import cdist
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
from test_retina_capillaries_flow import OF_THE_BEDS as OF_THE_BEDS_BLOOD
from test_retina_capillaries_flow import (
    balance,
    conducts,
    length_in_space,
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
    crowns,
    downhill,
    drains,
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
ARTERIOLE_BETWEEN_BEDS = interchange.ROLES.index("arteriole between beds")
ARTERIOLE, VENULE, CAPILLARY_OF_A_BED, RING, COLLECTING_VENULE, VENULE_BETWEEN_BEDS = (
    interchange.ROLES.index(name)
    for name in (
        "arteriole of a bed",
        "venule of a bed",
        "capillary of a bed",
        "terminal ring",
        "collecting venule of the deep bed",
        "venule between beds",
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
# And of the two deeper beds: the radius of a point at which a vessel comes to a bed and that
# is no artery and no vein to its lines (mm), how far from its terminal a foot lies (mm), and
# which noise of its stream each of three things of these beds is.
A_POINT, A_FOOT_BESIDE = 0.004, 0.014
OF_THE_LEVEL, OF_THE_EDGE, OF_THE_LUMENS = ("levels", 0), ("edge", 2), ("patch", 3)
OF_THE_LUMENS_ABOVE, OF_THE_SUPERFICIAL_LUMENS = ("patch", 4), ("patch", 5)
# Three parameters of the terminal ring: its lumen (capillary lumens), how far outside the
# declared outline the vessels arrive (mm), and the share of it that has no capillary.
RING_LUMEN, RING_FARTHER, RING_BROKEN = (
    bed_params.PARAMS[f"side_tree_ring_{name}"] for name in ("lumen", "farther", "broken")
)
# How far a branch draws its foot, and how far from it anything moves (mm).
PULLED = 1e-3 * bed_params.PARAMS["side_tree_pull_um"]
PULLED_WITHIN = bed_params.PARAMS["side_tree_pull_mm"]
# The layers that belong to side trees, a second time.
THE_LAYERS: dict[str, Any] = {
    "pit_oval": 0.09,
    "ring_wobble": (0.045, 0.10, 0.40),
    "sheet_level": 1.0,
    "rise_svp": (0.69, 60.0, 0.0),
    "rise_icp": (0.0, 90.0, 32.0),
    "icp_blend": (0.0, 30.0),
    "icp_depth": (5.0, 6.0),
    "rise_dcp": (0.0, 90.0, 40.0),
}
# The numbers of a field with side trees: those of its drawn vessels and of its trees, whose
# names begin alike, those of the lines of its superficial bed, those in which the two deeper
# beds and the vessels between them differ from that, and those of the crowns.
OF_THE_TREES, OF_THE_LINES, OF_THE_DEEPER_BEDS, OF_THE_CROWNS = (
    tuple(name for name in bed_params.PARAMS if name.startswith(prefixes))
    for prefixes in (
        ("side_tree_",),
        ("line_", "superficial_patch_"),
        (
            *("middle_", "deep_line_", "deep_edge_", "deep_patch_", "pathway_lumen"),
            *("deep_rim_", "deep_drain_", "deep_sway_", "deep_held_", "downhill_"),
            *("deep_points_", "deep_crowns_"),
        ),
        ("crown_",),
    )
)
OF_A_FIELD_WITH_SIDE_TREES = (
    *OF_THE_TREES,
    *OF_THE_LINES,
    *OF_THE_DEEPER_BEDS,
    *OF_THE_CROWNS,
    "deep_eyes_differ",
)
# What the names of the numbers of the lines of a bed begin with: the first of these names that
# there is counts.
NAMES_OF_THE_LINES = {
    SUPERFICIAL: ("line_",),
    INTERMEDIATE: ("middle_line_", "deep_line_", "line_"),
    DEEP: ("deep_line_", "line_"),
}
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
    "gaps_crossed_after_the_removal",
    "pieces_the_last_step_took",
    "pieces_saved",
)
# The little field: the half axes of the fine mesh that is made small for it, its centre and
# side, and its parameters.
LITTLE_MESH = (1.3, 1.2)
LITTLE_FIELD = ((0.25, 0.1), 0.4)
LITTLE_PARAMS = {
    **dict(side_trees=1, margin=0.1, halo=0.5, side_tree_farthest=0.5),
    # small crowns, corners and lines and ways that begin early, so that the little halo is as
    # wide as they ask, and lines that see less far than their ways read
    **dict(crown_longest=0.14, crown_shortest=0.04, crown_clear=0.025, crown_free=0.03),
    **dict(side_tree_pull_um=14.0, side_tree_pull_mm=0.1, line_lumen_along=0.1),
    **dict(deep_line_lumen_along=0.1, deep_line_sight=0.6),
    **dict(downhill_from_mm2=0.00045, downhill_from_edge=1.5),
}
# A field of half a millimetre that is built without side trees.
A_PLAIN_FIELD = ((2.0, 0.6), 0.5)
# Far from the fovea of the eye of the fixtures: two fields of 1 mm that overlap where the
# intermediate bed thins out and ends, and one at a place where nothing is left of it. Each is
# built in the process of the tests, on the plan of the small field.
WHERE_A_BED_ENDS = ((5.0, -5.45), (5.9, -5.45))
BEYOND_THE_END = (-9.4, 0.0)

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
    noting = {
        "grow": (side_trees, "grow"),
        "lay": (lines, "lay"),
        "crowns": (crowns, "grow"),
        "grow_bed": (beds, "grow_bed"),
    }
    asked: dict[str, list[dict[str, Any]]] = {called: [] for called in noting}
    with pytest.MonkeyPatch.context() as patch, np.errstate(all="raise"):
        patch.setattr(capillaries, "_THE_DRAINAGE_READS", LITTLE_PARAMS["halo"])
        for called, (module, name) in noting.items():
            patch.setattr(module, name, noted(getattr(module, name), asked[called]))
        plan = wiring.eye_plan(on_a_little_mesh, table, LITTLE_PARAMS)
        build = capillaries._built(on_a_little_mesh, table, *LITTLE_FIELD, plan=plan)
    return Little(build, on_a_little_mesh, before, asked)


@pytest.fixture(autouse=True)
def the_little_field_is_taken(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The little field has a halo of 0.5 mm, less than what the lumens of a deep bed follow
    from, and a field that is asked for so is refused. A test that builds the little field
    again holds its lumens against no other field, and for it that halo is enough."""
    if "little" in request.fixturenames:
        monkeypatch.setattr(capillaries, "_THE_DRAINAGE_READS", LITTLE_PARAMS["halo"])


@dataclasses.dataclass(frozen=True)
class FarOut:
    """A field of 1 mm far from the fovea: its centre, its network, its built box, what is
    asked of its beds, and the crown about every foot of its box, by the hash of the foot: x,
    y and lumen of its nodes."""

    centre: tuple[float, float]
    network: Any
    box: tuple[float, float, float, float]
    asked: fields.BedFields
    crowns: dict[int, np.ndarray]


@pytest.fixture(scope="module")
def far_out(field: Any, capillary_eye: Eye) -> dict[tuple[float, float], FarOut]:
    """The three fields far from the fovea, by their centres."""
    found = {}
    for centre in (*WHERE_A_BED_ENDS, BEYOND_THE_END):
        calls: list[dict[str, Any]] = []
        with pytest.MonkeyPatch.context() as patch, np.errstate(all="raise"):
            patch.setattr(crowns, "grow", noted(crowns.grow, calls))
            build = capillaries._built(*capillary_eye, centre, 1.0, plan=field.plan)
        made = calls[0]["returned"]
        nodes = np.column_stack([made.x, made.y, made.lumen])
        of_feet = {
            name: nodes[made.foot == foot]
            for foot, name in enumerate(calls[0]["names"].tolist())
        }
        found[centre] = FarOut(centre, build.result, build.box, build.fields, of_feet)
    return found


def without_corners(build: Any) -> Any:
    """The courses of a build as they are before its vessels get their corners: those of a
    field whose branches do not pull."""
    still = {**build.params, "side_tree_pull_um": 0.0}
    return capillaries._courses(dataclasses.replace(build, params=still)).courses


def cornered(build: Any, places_before: np.ndarray) -> np.ndarray:
    """Where the feet of the branches of a build bring places (n, 2)."""
    reach = build.params["side_tree_pull_mm"]
    moved = capillaries._drawn_to_branches(*places_before.T, build.feet, reach)
    return np.column_stack(moved)


def on_the_plan(build: Any) -> np.ndarray:
    """The nodes of the network of a build with the places that they have before the corners,
    (n, 2): those of its drawn vessels where the plan of the eye has them."""
    before = without_corners(build)
    return np.column_stack([before.x[build.points], before.y[build.points]])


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
    other drawn vessels, grows and cuts no forest, grows no crown, lays no bed in lines, and
    tells its fields of no rim and of no tree: none of the functions that a field with side
    trees asks is called, neither for the field nor for its plan.

    And with the switch at 0 none of the numbers of a field with side trees is read. With
    every one of them at -1, and the switch among them turned, with which no such field
    can be built, the field has the nodes,
    the segments and the layer grid that it has with the defaults, to the last bit, and its
    description differs in the values of these parameters alone. It has no key for side
    trees."""
    assert bed_params.PARAMS["side_trees"] == 0
    names = list(bed_params.PARAMS)
    of_side_trees = names[names.index("side_trees") + 1 : names.index("rpc_spacing_um")]
    assert sorted(OF_A_FIELD_WITH_SIDE_TREES) == sorted(of_side_trees)
    assert min(map(len, (OF_THE_TREES, OF_THE_LINES, OF_THE_DEEPER_BEDS, OF_THE_CROWNS))) > 20
    at_minus_one = {
        name: (
            tuple(type(entry)(-1) for entry in default)
            if isinstance(default, tuple)
            else type(default)(-1)
        )
        for name, default in bed_params.PARAMS.items()
        if name in OF_A_FIELD_WITH_SIDE_TREES
    }
    at_minus_one["deep_eyes_differ"] = 1 - bed_params.PARAMS["deep_eyes_differ"]
    with pytest.raises(ValueError, match="side_tree_"):
        capillaries.check_parameters({**WITH_SIDE_TREES, **at_minus_one})

    def asked(*given: Any, **named: Any) -> None:
        raise AssertionError("a field without side trees asked for something of side trees")

    for holder, name in (
        (side_trees, "grow"),
        (side_trees, "cut_by_node"),
        (crowns, "grow"),
        (lines, "lay"),
        (fields.BedFields, "intermediate_depth_in_lines"),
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
    with which the rule can be made; the share of a gap from which one is crossed is 0 or at
    least 0.4, and is moved as far as that."""
    value = getattr(rule, name)
    for way in (1, -1, 10, 500):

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
        (crowns.Rule(), "crown_", capillaries._crown_rule),
        (downhill.Rule(), "downhill_", capillaries._way_rule),
        (drains.Rule(), "deep_drain_", capillaries._drainage_rule),
    ],
    ids=["the trees", "the lines", "the crowns", "the ways", "the drainage"],
)
def test_every_number_of_the_five_rules_is_the_parameter_of_its_name(
    rule: Any, prefix: str, made: Callable[[dict[str, Any]], Any]
) -> None:
    """The module of the trees, that of the lines, that of the crowns, that of the ways and
    that of the drainage know no parameters: a field makes their rules of the parameters of the
    beds, every number of the one of the rule that follows ``side_tree_``, ``line_``,
    ``crown_``, ``downhill_`` or ``deep_drain_`` in its name. With the defaults the five rules
    are those of the modules as they stand; and another value of one parameter is another value
    of that number of the rule and of no other."""
    assert made(capillaries.parameters()) == rule
    names = [entry.name for entry in dataclasses.fields(rule)]
    of_a_few = {
        "deep_drain_": ["power", "unit", "held"],
        "downhill_": [
            *("from_mm2", "road", "reach", "weak", "weak_mm", "edge_mm"),
            *("around", "around_edge", "around_edge_mm", "from_edge", "from_edge_mm"),
            *("hold_mm", "hold_over_mm", "free", "free_deg", "free_lengths"),
            *("across", "shortest_mm"),
        ],
    }
    assert names == of_a_few[prefix] if prefix in of_a_few else len(names) > 20
    for name in names:
        other = a_little_other(rule, name)
        moved = made(capillaries.parameters({prefix + name: other}))
        assert moved == dataclasses.replace(rule, **{name: other}) != rule, name


def of_the_lines(p: dict[str, Any], bed: int, name: str) -> Any:
    """A number of the lines of a bed by its parameter: the first of the names under which the
    bed can have it that there is."""
    return next(p[first + name] for first in NAMES_OF_THE_LINES[bed] if first + name in p)


@pytest.mark.parametrize("bed", (INTERMEDIATE, DEEP))
def test_a_number_of_the_lines_of_a_deeper_bed_is_its_own_or_that_of_a_bed_above(
    bed: int,
) -> None:
    """The three beds are laid by one rule with numbers of their own. A number of the deep bed
    is the parameter of its name behind ``deep_line_`` and, where there is none, that behind
    ``line_`` of the superficial bed; one of the intermediate bed that behind
    ``middle_line_``, and else that of the deep bed. So another value of a number of the
    superficial bed moves it in a deeper bed that has none of its own, and in no other; and a
    wrong one is refused by the name of the parameter that has it."""
    defaults = capillaries.parameters()
    rule = capillaries._line_rule(defaults, bed)
    names = [entry.name for entry in dataclasses.fields(rule)]
    inherited = 0
    for name in names:
        assert getattr(rule, name) == of_the_lines(defaults, bed, name), name
        for first in ("line_", "deep_line_", "middle_line_"):
            if first + name not in defaults:
                continue
            of_whom = {"line_": 1, "deep_line_": 3, "middle_line_": 2}[first]
            other = a_little_other(capillaries._line_rule(defaults, of_whom), name)
            p = capillaries.parameters({first + name: other})
            reads = [each + name for each in NAMES_OF_THE_LINES[bed]]
            counts = next(each for each in reads if each in defaults) == first + name
            moved = dataclasses.replace(rule, **{name: other}) if counts else rule
            assert capillaries._line_rule(p, bed) == moved, first + name
            inherited += counts and first == "line_"
    assert 20 < inherited < len(names)
    for named in ("deep_line_lumen_tie", "line_piece"):
        with pytest.raises(ValueError, match=f"^Parameter '{named}' of the rule of a bed in"):
            capillaries._line_rule(capillaries.parameters({named: 0.0}), bed)


def test_the_deeper_beds_have_a_calm_and_whole_lines_of_their_own() -> None:
    """How much less the directions of the lines stray at the inner edge of a bed is a number
    of the superficial bed, ``line_edge_calm``, and another one of the two deeper beds,
    ``deep_line_edge_calm``: what is set for the one leaves the others as they are. The
    distance over which it holds is one number for all. So it is with the distance over which
    the strands of a line share their lumens and with the lumen of a tie
    (``line_lumen_along``, ``line_lumen_tie``, ``deep_line_lumen_along`` and
    ``deep_line_lumen_tie``)."""
    whole = {"lumen_along": (0.13, 0.07), "lumen_tie": (0.8, 0.9)}
    for name, (one, other) in whole.items():
        for of_the_first, of_the_deeper in ((one, other), (0.0 if one < 0.5 else 1.0, other)):
            p = capillaries.parameters(
                {f"line_{name}": of_the_first, f"deep_line_{name}": of_the_deeper}
            )
            rules = [capillaries._line_rule(p, b) for b in (SUPERFICIAL, INTERMEDIATE, DEEP)]
            held = [getattr(rule, name) for rule in rules]
            assert held == [of_the_first, of_the_deeper, of_the_deeper], name
    asked = {"line_edge_calm": 0.55, "deep_line_edge_calm": 0.25, "line_edge_calm_mm": 0.31}
    for changed, calms in (
        (asked, [0.55, 0.25, 0.25]),
        ({**asked, "line_edge_calm": 0.0}, [0.0, 0.25, 0.25]),
        ({**asked, "deep_line_edge_calm": 0.0}, [0.55, 0.0, 0.0]),
    ):
        p = capillaries.parameters(changed)
        rules = [capillaries._line_rule(p, bed) for bed in (SUPERFICIAL, INTERMEDIATE, DEEP)]
        assert [rule.edge_calm for rule in rules] == calms
        assert [rule.edge_calm_mm for rule in rules] == [0.31] * 3


def test_with_the_numbers_that_switch_them_off_six_rules_are_asked_nothing(
    little: Little, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Six rules have a number with which they are off: the bend at which a branch leaves its
    vessel (``side_tree_bend_within``), the calm of the lines at the inner edge of their bed
    (``line_edge_calm``, and ``deep_line_edge_calm`` of the two deeper ones), the corners that
    vessels make at their branches (``side_tree_pull_um``), the lumens that whole lines have in
    common (``line_lumen_along`` 0 and ``line_lumen_tie`` 1, and those of the deeper beds), the
    fine capillaries across gaps (``line_gap`` and ``deep_line_gap``; a ``line_gap_most``
    above 0 does nothing then) and the ways of the deep bed (``downhill_from_mm2``). With all of
    them so the little field is built without a place being weighed as a bend, without a foot of
    a branch being looked for, without a line being followed through a junction, without a gap
    being looked for and without a way being laid, no bed is told of a calm, and it is a
    network, another one than with the rules. Its courses are, to the bit, those that the
    waviness of the tissue leaves.

    That such a field is, to the last bit, the one that was built before there were these rules
    is held rule by rule, with numbers that no default moves and by pins that are older than the
    rules: a forest (``THE_FOREST_OF_THE_TESTS``, ``test_retina_side_trees.py``) and a bed in
    lines (``THE_BED_OF_THE_TISSUE``, ``test_retina_lines.py``)."""
    off = {
        "side_tree_bend_within": 0.0,
        **dict.fromkeys(("line_edge_calm", "deep_line_edge_calm"), 0.0),
        **dict.fromkeys(("line_lumen_along", "deep_line_lumen_along"), 0.0),
        **dict.fromkeys(("line_lumen_tie", "deep_line_lumen_tie"), 1.0),
        **dict.fromkeys(("side_tree_pull_um", "line_gap", "deep_line_gap"), 0.0),
        "downhill_from_mm2": 0.0,
    }
    assert capillaries.PARAMS["line_gap_most"] > 0.0

    def not_to_be_asked(*given: Any, **named: Any) -> None:
        raise AssertionError("a rule that is off was asked")

    laid: list[dict[str, Any]] = []
    monkeypatch.setattr(side_trees, "_worth_leaving_at", not_to_be_asked)
    monkeypatch.setattr(capillaries, "_feet_of_branches", not_to_be_asked)
    monkeypatch.setattr(lines._Strands, "of", not_to_be_asked)
    monkeypatch.setattr(lines, "_across_the_gaps", not_to_be_asked)
    monkeypatch.setattr(downhill, "towards_the_feet", not_to_be_asked)
    monkeypatch.setattr(downhill, "streams", not_to_be_asked)
    monkeypatch.setattr(lines, "lay", noted(lines.lay, laid))
    plan = wiring.eye_plan(little.state, capillary_eye[1], {**LITTLE_PARAMS, **off})
    build = capillaries._built(little.state, capillary_eye[1], *LITTLE_FIELD, plan=plan)
    interchange.validate(*build.result)
    counts = build.result[2]["side_trees"]["field"]
    assert tuple(counts) == COUNTS_OF_A_FIELD
    assert counts["gaps_crossed_after_the_removal"] == 0
    assert [call["rule"].edge_calm for call in laid] == [0.0] * 3
    assert whole_of(build.result) != whole_of(little.build.result)
    assert build.feet.shape == (0, 4) and build.courses.cornered == 0.0
    nodes, share = len(build.graph.x), build.graph.warp
    waves = np.column_stack(build.plan.warp(build.graph.x, build.graph.y))
    amplitude = 1e-3 * build.params["warp_um"]
    for at, grown, wave in (
        (build.courses.x, build.graph.x, waves[:, 0]),
        (build.courses.y, build.graph.y, waves[:, 1]),
    ):
        assert np.array_equal(at[:nodes], grown + amplitude * share * wave)
    # what is not the places is the same with the corners
    pulled = {**build.params, "side_tree_pull_um": 14.0}
    monkeypatch.undo()
    again = capillaries._courses(dataclasses.replace(build, params=pulled))
    assert len(again.feet) > 20 and again.courses.cornered > 0.005
    for name in ("depth", "a", "b", "vessel"):
        mine, theirs = (getattr(one.courses, name) for one in (build, again))
        assert np.array_equal(mine, theirs), name


def test_a_field_with_side_trees_has_the_layers_that_belong_to_them(
    capillary_eye: Eye, field: Any, little: Little
) -> None:
    """``SIDE_TREE_LAYERS`` are the parameters of the layer model that belong to the numbers
    of a field with side trees. They are eight, each another than the default. A field with
    side trees that is given neither layers nor a plan has them, and so has one whose plan
    was given none; a field without side trees has the defaults. A layer model that a field
    is given it has as it is. The description of a network says which were in force."""
    state, table = capillary_eye
    assert capillaries.SIDE_TREE_LAYERS is layers.SIDE_TREE_LAYERS
    assert layers.SIDE_TREE_LAYERS == THE_LAYERS
    defaults = layers.parameters()
    in_force = {**defaults, **THE_LAYERS}
    assert sum(in_force[name] != defaults[name] for name in defaults) == 8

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
    mesh on which it stands, the counts of the lines of each of the three beds, those of the
    crowns, those of the corners at the branches and those of the field.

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
        "lines_of_the_intermediate_bed",
        "lines_of_the_deep_bed",
        "crowns",
        "corners",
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
    assert said["lines"]["rose"] == 0 < said["lines"]["left_from_one_sided_lines"]
    # the counts of the deeper beds, by the way in which their ends leave them: none from
    # inside a line, down where the deep bed lies below and up where none does; and where none
    # lies below a few lines on vessels of one kind are tied to another (``deep_line_rung_mm``)
    for label, called in ((INTERMEDIATE, "intermediate"), (DEEP, "deep")):
        of_bed = said[f"lines_of_the_{called}_bed"]
        assert of_bed == field.beds[label].bed.counts and of_bed["pieces_kept"] > 30_000
        assert of_bed["left_from_one_sided_lines"] == 0
        assert (0 < of_bed["tied_to_others"] < 100) == (label == DEEP)
        assert of_bed["ends_in_the_open"] == of_bed["left_the_plane"] + of_bed["rose"]
        assert of_bed["left_the_plane"] == len(field.beds[label].bed.dives)
        assert (of_bed["left_the_plane"] > 0) == (label == INTERMEDIATE)
    of_crowns = said["crowns"]
    assert list(of_crowns) == [
        *("feet", "feet_without_a_branch", "nodes", "ends_of_branches", "length_mm"),
    ]
    feet = [entry.foot for entry in field.pathways.values() if entry.foot >= 0]
    links = field.beds[DEEP].places.links
    assert of_crowns["feet"] == len(feet) > 20
    assert of_crowns["nodes"] == len(links) > 2_000
    bare = set(feet) - set(links["b"].tolist())
    assert of_crowns["feet_without_a_branch"] == len(bare) < 0.2 * len(feet)
    ends = set(links["a"].tolist()) - set(links["b"].tolist())
    assert of_crowns["ends_of_branches"] == len(ends)
    assert of_crowns["length_mm"] == pytest.approx(0.010 * len(links))
    assert list(said["corners"]) == ["feet", "farthest_mm"]
    assert said["corners"]["feet"] == len(field.feet) > 200
    before, after = without_corners(field), field.courses
    by = np.hypot(after.x - before.x, after.y - before.y)
    assert said["corners"]["farthest_mm"] == by.max() > 0.5 * PULLED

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
    assert counts["arrivals_joined_to_the_ring"] == len(forest.tips) >= 3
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
    most, times ``side_tree_waviness``, times the share that a node of the superficial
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
    """The drawn vessels of a field with side trees wind: a node of them that stands at a row of the node table (``tree_node``) has the place to which
    the plan of the eye moves that row (``EyePlan.x``, ``y``), but for the corners that the
    vessels make at their branches: a kept row to the bit, and one of a stem, whose places are
    worked out along the way to it, to the last digit or two. It has not its place in the node
    table, beside which it lies, no farther than the description says
    (``drawn.meander.farthest_mm`` and
    ``side_trees.corners.farthest_mm``). The pieces of a kept segment lie on the straight line
    between two such places before the corners. No drawn artery crosses an artery, and no
    drawn vein a vein. The node table of the eye keeps its places."""
    _, table = capillary_eye
    nodes, segments = field.result[0], field.result[1]
    plan, places_of_nodes = field.plan, on_the_plan(field)
    of_plan = np.column_stack([plan.x, plan.y])
    row = nodes["tree_node"].to_numpy()
    stands = row >= 0
    off_the_plan = np.abs(places_of_nodes[stands] - of_plan[row[stands]]).max(axis=1)
    of_kept = np.isin(row[stands], plan.table["node"][plan.table["role"] == KEPT])
    assert of_kept.any() and not of_kept.all()
    assert not off_the_plan[of_kept].any() and off_the_plan.max() < 1e-14
    in_the_network = nodes[["x", "y"]].to_numpy()
    assert np.array_equal(in_the_network, cornered(field, places_of_nodes))
    by = np.hypot(*(in_the_network - places_of_nodes)[stands].T)
    assert 0.5 * PULLED < by.max() <= field.result[2]["side_trees"]["corners"]["farthest_mm"]
    in_place = table[["x", "y"]].to_numpy()[row[stands]]
    beside = np.hypot(*(places_of_nodes[stands] - in_place).T)
    farthest = field.result[2]["drawn"]["meander"]["farthest_mm"]
    assert stands.sum() > 200 and (beside > 0.0).all() and 0.02 < beside.max() <= farthest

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


def test_the_vessels_of_a_field_have_corners_where_branches_leave_them(field: Any) -> None:
    """The feet of a field are nodes at which three pieces or more of its drawn vessels and of
    its side trees meet that have 9 um of lumen or more, and all but a few of these nodes are
    (where two arms are as wide or two branches leave to either side none is). The forks of
    the crowns of the deep bed are none, though some of their branches are as wide. Every
    point of the built box moves with the feet near it, whatever vessel it is a point of, and
    none by itself; counted again for some of them, foot by foot. What lies within the reach
    of no foot does not move. No piece is shorter than a quarter of what it was, where it has
    a length in the plane."""
    graph, feet = field.graph, field.feet
    of_trees = np.zeros(len(graph.a), dtype=bool)
    of_trees[tree_vessels(field)[0]] = True
    wide = 2.0 * graph.radius >= 0.009
    of_vessels = np.isin(graph.role, interchange.TREE_ROLES) | of_trees

    def forks(some: np.ndarray) -> np.ndarray:
        """The nodes at which three of some pieces or more meet."""
        count = np.bincount(np.r_[graph.a[some], graph.b[some]], minlength=len(graph.x))
        return np.flatnonzero(count > 2)

    before, after = without_corners(field), field.courses
    at_forks = forks(of_vessels & wide)
    places_of_forks = np.column_stack([before.x[at_forks], before.y[at_forks]])
    away, _ = cKDTree(places_of_forks).query(feet[:, :2])
    assert (away == 0.0).all() and 0.85 * len(at_forks) < len(feet) <= len(at_forks)
    of_the_crowns = forks((graph.role == VENULE) & (graph.bed == DEEP) & wide)
    assert len(of_the_crowns) > 5 and not np.isin(of_the_crowns, at_forks).any()
    strength = np.hypot(*feet[:, 2:].T)
    assert strength.max() == pytest.approx(PULLED, rel=1e-9)
    assert (strength > 0.99 * PULLED).mean() > 0.1

    was, now = (np.column_stack([course.x, course.y]) for course in (before, after))
    assert np.array_equal(now, cornered(field, was))
    some = np.random.default_rng(3).choice(len(was), 2_000, replace=False)
    expected = was[some].copy()
    for foot in feet:
        off = np.hypot(*(was[some] - foot[:2]).T)
        expected += np.maximum(1.0 - off / PULLED_WITHIN, 0.0)[:, None] * foot[2:]
    assert now[some] == pytest.approx(expected, abs=1e-15)
    still = cKDTree(feet[:, :2]).query(was)[0] >= PULLED_WITHIN
    assert np.array_equal(now[still], was[still]) and 0.1 < still.mean() < 0.9
    shorter = [np.hypot(*(at[after.a] - at[after.b]).T) for at in (now, was)]
    assert (shorter[0] >= 0.25 * shorter[1] - 1e-12).all()


def test_the_places_of_a_description_lie_on_the_vessels_of_the_network(field: Any) -> None:
    """The crossings that the description of a field with side trees lists are places at which
    a drawn artery and a drawn vein of the built box cross, to less than 2 um, which is as far
    as the truth in depth of a scene looks for the two (``octa.truth.CROSSING_REACH_UM``):
    they were moved with the vessels by the corners, half of them farther than that. The end
    of every pathway is a node of a drawn vessel, and the foot of every collecting venule one
    at which a venule goes up from the deep bed, but for the waviness of the tissue. In the
    network lie the ones that are in its box."""
    graph, course, meta = field.graph, field.courses, field.result[2]
    at = np.column_stack([course.x, course.y])
    drawn = np.isin(graph.role, interchange.TREE_ROLES)[course.vessel]
    ends = {
        vessel: np.flatnonzero(drawn & (graph.kind[course.vessel] == vessel))
        for vessel in (ARTERY, VEIN)
    }
    listed = {
        name: np.array([[entry["x"], entry["y"]] for entry in meta[name]])
        for name in ("crossings", "pathways", "collecting_venules")
    }
    away = []
    for place in listed["crossings"]:
        (p, u), (q, v) = (
            (at[course.a[pieces]] - place, at[course.b[pieces]] - at[course.a[pieces]])
            for pieces in (
                rows[np.hypot(*(at[course.a[rows]] - place).T) < 0.03]
                for rows in ends.values()
            )
        )
        apart = q[None] - p[:, None]
        across = u[:, None, 0] * v[None, :, 1] - u[:, None, 1] * v[None, :, 0]
        on_u = (apart[..., 0] * v[None, :, 1] - apart[..., 1] * v[None, :, 0]) / across
        on_v = (apart[..., 0] * u[:, None, 1] - apart[..., 1] * u[:, None, 0]) / across
        meet = (np.abs(on_u - 0.5) <= 0.5 + 1e-9) & (np.abs(on_v - 0.5) <= 0.5 + 1e-9)
        found = (p[:, None] + on_u[..., None] * u[:, None])[meet]
        away.append(np.hypot(*found.T).min(initial=np.inf))
    assert max(away) < 0.002
    assert len(away) == len(listed["crossings"]) > 1
    before = field.drawn.crossings[["x", "y"]].to_numpy()
    assert np.array_equal(listed["crossings"], cornered(field, before))
    assert np.median(np.hypot(*(listed["crossings"] - before).T)) > 0.002

    of_drawn = cKDTree(at[np.unique(np.r_[course.a[drawn], course.b[drawn]])])
    assert len(listed["pathways"]) > 100
    assert of_drawn.query(listed["pathways"])[0].max() < 1e-12
    up = np.flatnonzero((graph.role == VENULE_BETWEEN_BEDS)[course.vessel])
    from_the_bed = cKDTree(at[np.unique(np.r_[course.a[up], course.b[up]])])
    waves = 2.0e-3 * field.params["warp_um"]
    assert len(listed["collecting_venules"]) > 20
    assert from_the_bed.query(listed["collecting_venules"])[0].max() < waves

    nodes, segments, _, _ = field.result
    x0, x1, y0, y1 = field.saved
    here = (listed["pathways"] > (x0, y0)).all(1) & (listed["pathways"] < (x1, y1)).all(1)
    of_files = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    held = np.unique(segments.loc[of_files, ["a", "b"]].to_numpy())
    in_the_files = cKDTree(nodes[["x", "y"]].to_numpy()[held])
    assert here.sum() > 20
    assert in_the_files.query(listed["pathways"][here])[0].max() < 1e-12


def test_the_corners_leave_the_avascular_zone_where_it_is(field: Any) -> None:
    """The vessels that arrive at the avascular zone have no branch near it, and the others
    keep from it, so a foot lies about as far from the terminal ring as it can move anything.
    The nodes of the ring move by a small share of what a branch draws its vessel, if at all,
    and so does the label of the zone, whose area is the same to a hundredth."""
    grown = field.beds[SUPERFICIAL]
    ring = grown.place_node[grown.places.what == PASSING]
    ring = ring[ring >= 0]
    before, after = without_corners(field), field.courses
    by = np.hypot(after.x - before.x, after.y - before.y)
    assert len(ring) > 100 and by[ring].max() < 0.35 * PULLED

    role = field.graph.role[after.vessel]
    of_drawn = np.isin(role, interchange.TREE_ROLES)
    free, _, _ = capillaries._strands_that_stay(
        len(after.x),
        after.a,
        after.b,
        of_drawn,
        field.graph.bed[after.vessel] == 0,
    )
    stay = of_drawn.copy()
    stay[free] = True
    label = np.array(field.result[2]["avascular_zone"]["outline_mm"])
    assert np.array_equal(label, capillaries._outline_of_the_zone(field, stay))
    without = capillaries._outline_of_the_zone(
        dataclasses.replace(field, courses=before), stay
    )
    assert area_of(label) == pytest.approx(area_of(without), rel=0.01)
    for one, other in ((label, without), (without, label)):
        assert cKDTree(one).query(other)[0].max() < 0.6 * PULLED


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
    x, y = on_the_plan(field)[end[kept]].T
    thin = np.array(
        [there[float(a), float(b), int(vessel)] for a, b, vessel in zip(x, y, kind[kept])]
    )
    of_plan = plan.radius[on[kept]]
    assert np.array_equal(radius[kept], np.minimum(of_plan, thin)) and len(kept) > 500
    assert 50 < (radius[kept] < of_plan).sum() < 0.5 * len(kept)
    lumens = pd.Series(radius[kept]).groupby(on[kept]).nunique()
    assert (lumens > 1).sum() > 20 and (lumens == 1).sum() > 100
    of_the_table = table["radius"].to_numpy()[on[kept]]
    assert (of_plan < of_the_table).sum() > 20 and (of_plan > of_the_table).sum() > 10


def noise_of(
    build: Any,
    which: tuple[str, int],
    lengths: tuple[float, float],
    x: np.ndarray,
    y: np.ndarray,
) -> np.ndarray:
    """A smooth noise of the tissue of a build at places, of the waves between two lengths
    (mm), by its stream and its number there: of unit variance and held within two of its
    spreads."""
    stream, number = which
    waves = tissue.waves(build.key, tissue.STREAMS[stream], lengths, component=number)
    at = np.column_stack([np.ravel(x), np.ravel(y)])
    return np.clip(tissue.noise(at, waves), -2.0, 2.0).reshape(np.shape(x))


def outside_the_deep_lines(build: Any, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How far places lie outside the inner edge of the lines of the deep bed of a build, mm:
    that edge lies ``deep_edge_farther`` outside the one of the bed, by the share of
    ``deep_edge_wide`` that belongs to the angle about the fovea farther, all of it to its left
    and right and none above and below it, more or less from place to place by a noise of
    ``deep_edge_rough``."""
    p = build.params
    rough = noise_of(build, OF_THE_EDGE, p["deep_edge_lengths"], x, y)
    share = np.cos(np.arctan2(y, x)) ** 2
    begins = (
        p["deep_edge_farther"] + p["deep_edge_wide"] * share + p["deep_edge_rough"] * rough
    )
    return np.asarray(build.fields.outside(DEEP, x, y) - begins)


def middles_of(bed: beds.Bed) -> tuple[np.ndarray, np.ndarray]:
    """The middles of the pieces of a bed."""
    x, y = (0.5 * (of[bed.a] + of[bed.b]) for of in (bed.x, bed.y))
    return x, y


def of_the_place(build: Any, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """By how much a vessel of the deep bed is wider for the place in which it lies: by a
    noise of the tissue of ``deep_patch_sd``, and by ``deep_rim_wider`` at the inner edge of the
    lines and inside it, the less the farther outside, as a bell of ``deep_rim_wider_mm``."""
    p = build.params
    off = np.maximum(outside_the_deep_lines(build, x, y), 0.0) / p["deep_rim_wider_mm"]
    patch = noise_of(build, OF_THE_LUMENS, p["deep_patch_lengths"], x, y)
    of_the_edge = 1.0 + p["deep_rim_wider"] * np.exp(-np.minimum(off, 8.0) ** 2)
    return of_the_edge * np.exp(p["deep_patch_sd"] * patch)


def strands_of(bed: beds.Bed) -> np.ndarray:
    """The strand of every piece of a bed: the pieces that one comes to from it without
    passing a node at which one or three and more pieces meet. A strand has the number of the
    first of its pieces."""
    ends = np.column_stack([bed.a, bed.b]).tolist()
    at = collections.defaultdict(list)
    for piece, nodes in enumerate(ends):
        for node in nodes:
            at[node].append(piece)
    strand = np.full(len(ends), -1)
    for first in range(len(ends)):
        to_do = [first] if strand[first] < 0 else []
        while to_do:
            piece = to_do.pop()
            strand[piece] = first
            meet = [at[node] for node in ends[piece] if len(at[node]) == 2]
            to_do += [other for two in meet for other in two if strand[other] < 0]
    return strand


def of_the_way(build: Any, label: int, bed: beds.Bed) -> np.ndarray:
    """By how much the vessels of a deeper bed are wider and narrower along their way: by a
    noise of ``deep_sway_sd`` that every strand reads as if it lay elsewhere, two shares of 100
    mm away, which follow from its name: the least of the hashes of the 1 um cells in which the
    middles of its pieces lie. A piece beside another one is that one."""
    first = first_between_two(bed)
    once, stands_for = np.unique(first, return_inverse=True)
    if len(once) < len(first):
        return of_the_way(build, label, with_pieces(bed, once))[stands_for]
    p, (x, y), strand = build.params, middles_of(bed), strands_of(bed).tolist()
    cells = tissue.cell_names(x, y)
    hashes = tissue.hash_u64(build.key, tissue.STREAMS["strand_name"], label, *cells)
    least: dict[int, int] = {}
    for of_strand, name in zip(strand, hashes.tolist()):
        least[of_strand] = min(name, least.get(of_strand, name))
    names = np.array([least[of_strand] for of_strand in strand], dtype=np.uint64)
    stream = tissue.STREAMS["strand_sway"]
    far_x, far_y = (100.0 * tissue.hash01(names, stream, draw) for draw in (1, 2))
    lengths, which = p["deep_sway_lengths"], ("strand_sway", label)
    return np.exp(p["deep_sway_sd"] * noise_of(build, which, lengths, x + far_x, y + far_y))


def first_between_two(bed: beds.Bed) -> np.ndarray:
    """For every piece of a bed the first piece between the same two nodes: itself, but for a
    piece beside another one."""
    first: dict[frozenset[int], int] = {}
    ends = zip(bed.a.tolist(), bed.b.tolist())
    return np.array([first.setdefault(frozenset(two), at) for at, two in enumerate(ends)])


def with_pieces(bed: beds.Bed, pieces: np.ndarray) -> beds.Bed:
    """A bed with some of its pieces, by their numbers, one of them as often as it is
    named, and with all of its nodes."""
    of_pieces = ("a", "b", "radius", "kind", "role", "pathway", "factor", "name", "strand")
    return dataclasses.replace(
        bed, **{name: getattr(bed, name)[pieces] for name in of_pieces}
    )


def as_held(build: Any, radius: np.ndarray) -> np.ndarray:
    """Radii (mm) of a deeper bed as the field has them: a lumen below the first of
    ``deep_held_um`` is that one, and one above the second is the second."""
    least, most = build.params["deep_held_um"]
    return np.minimum(np.maximum(radius, least / 2000.0), most / 2000.0)


def lumens_of_the_deep_bed(build: Any, bed: beds.Bed, laid: np.ndarray) -> np.ndarray:
    """The radii of the pieces of the deep bed of a build, from those that the lines and the
    crowns gave them: times the factor of the place, then that of what drains through a piece
    on the way to a foot, which reads the lumens as they are by then, then that of the way,
    and what comes of it held between the two bounds of a deeper bed. Of two pieces between
    the same two nodes the first drains the bed, and the other has its factor."""
    at_places = laid * of_the_place(build, *middles_of(bed))
    feet = [
        bed.place_node[entry.foot] for entry in build.pathways.values() if entry.foot >= 0
    ]
    long = np.hypot(bed.x[bed.a] - bed.x[bed.b], bed.y[bed.a] - bed.y[bed.b])
    named = {name: build.params[f"deep_drain_{name}"] for name in ("power", "unit", "held")}
    first = first_between_two(bed)
    drain = np.unique(first)
    of_what_drains = np.full(len(first), np.nan)
    of_what_drains[drain] = drains.wider(
        *(of[drain] for of in (bed.a, bed.b, long, 2.0 * at_places / build.lumen)),
        np.array([foot for foot in feet if foot >= 0]),
        drains.Rule(**named),
    )
    wider = of_what_drains[first] * of_the_way(build, DEEP, bed)
    return as_held(build, at_places * wider)


def ring_as_laid(build: Any) -> beds.Places:
    """The places of a superficial bed that is grown, on the fields and with the parameters
    of a build with side trees: of them such a field reads the terminal ring alone, whose
    whole chain they hold."""
    params = {**build.params, "ring_lumen": build.params["side_tree_ring_lumen"]}
    standing, _ = places.superficial_places(build.plan, build.drawn, build.fields, params)
    assert (standing.links["role"].to_numpy() == RING).all()
    return standing


def from_a_closed_line(places_beside: np.ndarray, line: np.ndarray) -> np.ndarray:
    """How far places, (n, 2), lie from a closed polygon."""
    way = np.roll(line, -1, axis=0) - line
    from_begin = places_beside[:, None] - line
    share = np.clip((from_begin * way).sum(axis=2) / (way**2).sum(axis=1), 0.0, 1.0)
    away = from_begin - share[..., None] * way
    return np.hypot(away[..., 0], away[..., 1]).min(axis=1)


def in_the_waves(build: Any, places_of_lines: np.ndarray) -> np.ndarray:
    """Where the waviness of the tissue puts nodes of a bed in lines that is laid at the given
    places, (n, 2)."""
    share = bed_params.PARAMS["line_waviness"] * build.fields.warp_share(*places_of_lines.T)
    waves = np.column_stack(build.plan.warp(*places_of_lines.T))
    return places_of_lines + 1e-3 * bed_params.PARAMS["warp_um"] * share[:, None] * waves


def test_the_terminal_ring_lies_on_the_line_from_arrival_to_arrival(field: Any) -> None:
    """The vessels that arrive at the avascular zone end on a line that lies
    ``side_tree_ring_farther`` mm outside its declared outline on the way out from the fovea,
    nearer to it than the 7.5 um at which one has arrived, and make its rim. In a field with
    side trees the rim, which the forest carries, stands in the place of the declared outline:
    the chain of the terminal ring is laid 1.5 um outside it, one node after the other all
    round, each where the waviness of the tissue puts it. The description has the line in 72
    directions (``ring_outline_deg_mm``).

    Every arrival is joined to the node of the ring nearest to it, which lies within 0.03
    mm, by a capillary of the bed with the lumen of a capillary of the eye. They stay joined
    but where the removal takes both: no line may stand on the piece of the ring between two
    gaps to which a vessel arrives, and then that piece and the end of the vessel are a dead
    branch. The capillaries
    of the ring have ``side_tree_ring_lumen`` in the place of ``ring_lumen`` in
    their lumens.

    No node of a bed and none of a side tree lies in the zone, but for the ends of the vessels
    that arrive: the line goes through them, and has a point in every 1.5 degrees, so that an
    arrival between two of these lies beside it by a um or two. What is not drawn can enter the
    zone in one way: a line that has no way on is tied to another that is near, by a straight
    capillary, and that can cut across a bay of the rim. In this field none did when it was
    pinned. Nothing else may."""
    of_box, graph, forest = field.fields, field.graph, forest_of(field)
    assert np.array_equal(of_box.outline, forest.rim) and len(forest.rim) > 100
    declared = fields.BedFields(field.plan, field.drawn, field.box, field.params)
    assert not np.array_equal(declared.outline, forest.rim)
    assert bed_params.PARAMS["side_tree_ring_farther"] == RING_FARTHER
    out = declared.outline * (1.0 + RING_FARTHER / np.hypot(*declared.outline.T))[:, None]
    beside_it = from_a_closed_line(forest.tips[:, :2], out)
    assert len(beside_it) >= 3 and beside_it.max() < 0.0075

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

    # where the waviness puts the ring; how far the corners move it is asked by another test
    wavy = in_the_waves(field, laid)
    course, node = without_corners(field), grown.place_node[of_the_ring]
    held = node >= 0
    assert np.column_stack([course.x[node], course.y[node]])[held] == pytest.approx(
        wavy[held], abs=1e-12
    )
    # the ring has its gaps, and beside them a piece here and there that went as a dead branch
    assert held.sum() > (0.9 - RING_BROKEN) * count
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
    assert np.array_equal(joined, of_a_vessel[0]) and joined.sum() >= 3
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
    at_nodes = np.unique(np.r_[graph.a[made], graph.b[made]])
    of_a_node = of_box.outside(SUPERFICIAL, graph.x[at_nodes], graph.y[at_nodes])
    places_of_nodes = np.column_stack([graph.x[at_nodes], graph.y[at_nodes]])
    at_an_arrival = cKDTree(forest.tips[:, :2]).query(places_of_nodes)[0] < 0.02
    assert of_a_node.min() > -0.003 and of_a_node[~at_an_arrival].min() > 0.0
    outside = of_box.outside(SUPERFICIAL, course.x, course.y)
    inside = np.minimum(outside[course.a], outside[course.b]) < -0.003
    vessels = np.unique(course.vessel[inside & made[course.vessel]])
    a, b = graph.a[vessels], graph.b[vessels]
    long = np.hypot(graph.x[a] - graph.x[b], graph.y[a] - graph.y[b])
    tied = field.result[2]["side_trees"]["lines"]["tied_to_others"]
    assert len(vessels) <= min(tied, 3)
    assert (graph.role[vessels] == CAPILLARY_OF_A_BED).all()
    assert (long <= bed_params.PARAMS["line_rung_mm"]).all()


def area_of(polygon: np.ndarray) -> float:
    """The area of a closed polygon, (n, 2), above 0 where it runs counter-clockwise."""
    (x, y), (next_x, next_y) = polygon.T, np.roll(polygon, -1, axis=0).T
    return 0.5 * float(np.sum(x * next_y - y * next_x))


def test_the_label_of_the_zone_is_the_innermost_closed_way_of_the_vessels(field: Any) -> None:
    """The label of the avascular zone in the description of a field with side trees,
    ``outline_mm``, is a closed way about the fovea on the vessels of the finished network, of
    whatever bed, as they lie in the plane. Every point of it is a node of the network or lies
    where two of its pieces cross, and to the next point runs a piece. A capillary that runs
    straight down between two beds is one point of it.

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
    assert len(begin) > 500

    from_begin = label[:, None] - begin
    share = np.clip((from_begin * way).sum(axis=2) / (way**2).sum(axis=1), 0.0, 1.0)
    on = np.hypot(*np.moveaxis(from_begin - share[..., None] * way, 2, 0)) < 1e-9
    assert len(label) > 100 and (on.sum(axis=1) >= 2).all()
    assert (on & np.roll(on, -1, axis=0)).any(axis=1).all()
    assert np.hypot(*(np.roll(label, -1, axis=0) - label).T).min() > 1e-6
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
    assert area_of(label) > 1.005 * area_of(chain)
    assert (cKDTree(chain).query(label)[0] > 0.02).sum() > 3
    no_vessel = np.zeros(len(field.courses.a), dtype=bool)
    without = capillaries._outline_of_the_zone(field, no_vessel)
    assert without == pytest.approx(chain, abs=1e-12)


@pytest.mark.parametrize("turn", range(0, 360, 40))
def test_a_capillary_that_runs_straight_down_is_one_place_of_the_label(
    turn: int, field: Any
) -> None:
    """The innermost closed way about the fovea of vessels in two beds that are joined by
    capillaries straight down, by hand and in nine directions: a half ring in the one bed and
    one in the other, whose ends lie above each other, and in the lower bed a chord that
    begins where the one half ends and cuts a segment off the other. The way runs along the
    chord. The pieces of such a capillary have no length in the plane and so no direction
    there: with its ends for two nodes the way would turn past the chord."""
    upper = np.radians(np.linspace(0.0, 180.0, 37) + turn)
    lower = np.radians(np.linspace(180.0, 360.0, 37) + turn)
    ring = [0.3 * np.column_stack([np.cos(of), np.sin(of)]) for of in (upper, lower)]
    # the capillaries straight down, each with a point between its ends, to a last digit there
    middle = [ring[0][-1] * (1.0 + 1e-16), ring[0][0] * (1.0 - 1e-16)]
    ends = ring[1][0], ring[1][12]
    chord = ends[0] + np.linspace(0.0, 1.0, 16)[1:-1, None] * (ends[1] - ends[0])
    at = np.vstack([*ring, middle, chord])
    first = np.arange(74)
    pieces = [(k, k + 1) for k in (*range(36), *range(37, 73))]
    pieces += [(36, 74), (74, 37), (0, 75), (75, 73)]
    of_chord = [37, *range(76, 76 + len(chord)), 37 + 12]
    pieces += list(zip(of_chord, of_chord[1:]))
    a, b = np.array(pieces).T
    assert len(first) == 74 and np.hypot(*(at[36] - at[37])) < 1e-15
    drawn_by_hand = capillaries._Courses(
        *(*at.T, np.zeros(len(at)), a, b, np.zeros(len(a), dtype=np.int64)), 0.0
    )
    build = dataclasses.replace(field, courses=drawn_by_hand)
    label = capillaries._outline_of_the_zone(build, np.ones(len(a), dtype=bool))
    expected = at[[*range(36), *of_chord[:-1], *range(49, 73)]]
    assert len(label) == len(expected) == 36 + 15 + 24
    away, of_expected = cKDTree(expected).query(label)
    assert away.max() < 1e-12
    assert (np.diff(np.r_[of_expected, of_expected[0]]) % len(expected) == 1).all()


def test_a_share_of_the_terminal_ring_has_no_capillary(field: Any) -> None:
    """The terminal ring of a field with side trees has gaps: of its stretches of about 0.1
    mm the share ``side_tree_ring_broken`` has no capillary, by a hash of the number
    of the stretch, but none is left out within 0.04 mm of an arrival. The capillaries of the
    bed's ring are those of the whole chain without these, with their lumens, and the
    description counts the ones that are left out. So in the network the ring is no closed
    chain and has no more parts than gaps, and every piece of its role lies on the chain and
    in no gap. With a share of 0 none is left out, and with 1 all but those by an arrival."""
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
    assert counts["ring_pieces_left_out"] == gap.sum() > 0

    found = capillary_anatomy.terminal_ring(network_of(field))
    assert found["pieces"] == int((field.result[1]["role"] == RING).sum()) > 100
    around = np.argsort(np.arctan2(middle[1], middle[0]))
    gaps = int((gap[around] & ~np.roll(gap[around], 1)).sum())
    assert not found["chain_closed"] and 1 <= found["parts"] <= gaps
    assert found["branches"] == 0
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


def test_the_deep_bed_of_a_field_with_side_trees_drains_by_its_crowns(field: Any) -> None:
    """The foot of a collecting venule lies in the deep bed 14 um beside its terminal, and about
    it stands its crown: venules of the bed, whose pieces in the files belong to the pathway of
    that venule and lie as near to its foot as a crown may reach, but for the waviness of the
    tissue. No collecting venule runs in the plane of the bed. From the foot a venule between
    beds goes up to the place of the pathway in the intermediate bed, or to the terminal where
    it has none, with ``crown_venule`` capillary lumens; without side trees it has ``v3``.
    It and every other vessel of a pathway between the beds have the share ``pathway_lumen``
    of the lumen of its kind.

    In the deep bed nothing else has the role of a venule but the ties of bare terminals, of
    which there are few. Of what drains through the bed the most comes through the pieces at
    its feet: they are wider for it than any other quarter of the crowns."""
    p, graph, bed = bed_params.PARAMS, field.graph, field.beds[DEEP]
    nodes, segments, meta, _ = field.result
    role, label, pathway, radius = (
        segments[name].to_numpy() for name in ("role", "bed", "pathway", "radius")
    )
    vessel_of = {entry["key"]: entry["vessel"] for entry in meta["pathways"]}
    foot_of = {
        name: bed.places.xy[entry.foot]
        for name, entry in field.pathways.items()
        if entry.foot >= 0
    }
    assert len(foot_of) > 20 and not (role == COLLECTING_VENULE).any()
    of_plan = field.plan.pathways.set_index("name")
    for name, foot in foot_of.items():
        assert field.pathways[name].vessel == VEIN and "D" in field.pathways[name].kind
        terminal = of_plan.loc[name, ["x", "y"]].to_numpy(dtype=float)
        assert np.hypot(*(foot - terminal)) == pytest.approx(A_FOOT_BESIDE, abs=1e-12)

    of_crowns = np.flatnonzero((role == VENULE) & (label == DEEP) & (pathway >= 0))
    at = nodes[["x", "y"]].to_numpy()
    middle = 0.5 * (at[segments["a"]] + at[segments["b"]])[of_crowns]
    assert len(of_crowns) > 500 and len(np.unique(pathway[of_crowns])) > 5
    away = np.hypot(*(middle - [foot_of[name] for name in pathway[of_crowns].tolist()]).T)
    assert 0.1 < away.max() <= p["crown_longest"] + 1e-3 * p["warp_um"] * 2.0
    assert {vessel_of[name] for name in np.unique(pathway[of_crowns]).tolist()} == {VEIN}
    said = [(entry["x"], entry["y"]) for entry in meta["collecting_venules"]]
    where_they_lie = cornered(field, np.array(list(foot_of.values())))
    assert sorted(said) == sorted(map(tuple, where_they_lie.tolist()))
    assert ((role == VENULE) & (label == DEEP) & (pathway < 0)).sum() < 0.05 * len(of_crowns)

    # what goes up from a foot, in the graph of the built box
    up = np.flatnonzero(graph.role == VENULE_BETWEEN_BEDS)
    place_node = bed.place_node
    feet = {
        int(place_node[entry.foot]): name
        for name, entry in field.pathways.items()
        if entry.foot >= 0 and place_node[entry.foot] >= 0
    }
    from_a_foot = [vessel for vessel in up.tolist() if int(graph.a[vessel]) in feet]
    assert len(from_a_foot) > 10
    assert np.array_equal(
        [graph.pathway[vessel] for vessel in from_a_foot],
        [feet[int(graph.a[vessel])] for vessel in from_a_foot],
    )
    share = 0.5 * field.lumen * p["pathway_lumen"]
    assert graph.radius[from_a_foot] == pytest.approx(share * p["crown_venule"], rel=1e-12)
    others = {
        VENULE_BETWEEN_BEDS: ("v2", "crown_venule"),
        ARTERIOLE_BETWEEN_BEDS: ("a2", "a3"),
    }
    for of_a_role, kinds in others.items():
        some = graph.radius[(graph.role == of_a_role) & (graph.pathway >= 0)] / share
        of_kinds = np.array([p[kind] for kind in kinds])
        nearest = np.abs(some[:, None] - of_kinds).argmin(axis=1)
        assert some == pytest.approx(of_kinds[nearest], rel=1e-12), of_a_role
        assert set(nearest.tolist()) == {0, 1}, of_a_role

    # the lumens of the crowns by the distance from the foot, without what the place and the
    # way of a piece make of them, where neither bound of ``deep_held_um`` holds them
    links = bed.places.links
    held = np.flatnonzero(bed.bed.role == VENULE)
    assert len(held) == len(links)
    other = of_the_place(field, *middles_of(bed.bed)) * of_the_way(field, DEEP, bed.bed)
    wider = bed.bed.radius[held] / (links["radius"].to_numpy() * other[held])
    centre = np.column_stack(middles_of(bed.bed))[held]
    from_foot = np.hypot(*(centre - [foot_of[name] for name in links["pathway"]]).T)
    least, most = (0.0005 * um for um in p["deep_held_um"])
    lumens = bed.bed.radius[held]
    assert least <= lumens.min() and lumens.max() <= most
    free = (lumens > least) & (lumens < most)
    assert free.mean() > 0.4
    wider, from_foot = wider[free], from_foot[free]
    quarters = [
        float(np.median(wider[part]))
        for part in np.array_split(np.argsort(from_foot, kind="stable"), 4)
    ]
    print(f"wider for what drains, by the distance from the foot: {np.round(quarters, 3)}")
    assert quarters == sorted(quarters, reverse=True) and quarters[0] > 1.08 * quarters[3]
    least, most = p["deep_drain_held"]
    assert least - 1e-9 <= wider.min() < wider.max() <= most + 1e-9


def test_the_measures_of_the_beds_find_the_venules_of_the_crowns_by_their_lumen(
    field: Any,
) -> None:
    """``capillary_anatomy.collecting_venules`` takes for a collecting venule a vein between
    beds of a least lumen that stands on the deep bed, whatever its role, and counts beside it
    by the role of such a venule. No vessel of a field with side trees has that role, so the
    second count is 0. By lumen the venule that goes up from a foot is found as long as the
    least lumen is not above its own, ``pathway_lumen`` of ``crown_venule`` capillary lumens,
    with that lumen, and none is where it is above."""
    net, p = capillary_anatomy.network(*field.result), bed_params.PARAMS
    lumen_um = 1e3 * field.lumen * p["crown_venule"] * p["pathway_lumen"]
    found = capillary_anatomy.collecting_venules(net, least_lumen_um=0.99 * lumen_um)
    f = field.result[2]["field"]
    feet = {
        tuple(np.round(field.beds[DEEP].places.xy[entry.foot], 6).tolist())
        for entry in field.pathways.values()
        if entry.foot >= 0
        and np.abs(field.beds[DEEP].places.xy[entry.foot] - f["centre"]).max() < f["side"] / 2
    }
    print(f"feet in the field {len(feet)}, collecting venules by lumen {found}")
    assert 0 < found["feet"] <= len(feet) and found["by_role"] == 0
    assert found["lumen_um"] == pytest.approx(lumen_um, rel=0.05)
    wider = capillary_anatomy.collecting_venules(net, least_lumen_um=1.01 * lumen_um)
    assert (wider["feet"], wider["by_role"]) == (0, 0)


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


def walls_that_the_removal_left(build: Any) -> pd.DataFrame:
    """The nodes of the drawn vessels of a build and those of its side trees at which a piece
    ends that did not go with the removal: place, radius of the lumen, depth and kind."""
    graph, drawn, trees = build.graph, build.drawn, build.side_trees
    gone = set(zip(build.removed.vessels["a"], build.removed.vessels["b"]))
    pieces = [
        (int(upper), int(node))
        for upper, node in zip(trees.upper, trees.node)
        if upper >= 0 and (upper, node) not in gone
    ]
    assert len(pieces) == build.side_trees.record["pieces"] - (
        build.side_trees.record["pieces_the_removal_took"]
    )
    left = np.isin(trees.node, np.unique(pieces))
    forest, kept = forest_of(build), kept_of_the_forest(build)
    of_trees = {
        "x": graph.x[trees.node],
        "y": graph.y[trees.node],
        "radius": 0.5 * forest.lumen[kept],
        "depth": graph.depth[trees.node],
        "vtype": forest.vtype[kept],
    }
    return pd.DataFrame(
        {name: np.r_[getattr(drawn, name), values[left]] for name, values in of_trees.items()}
    )


def test_the_gaps_that_the_removal_opened_are_crossed(field: Any) -> None:
    """The lines of the superficial bed keep their distance from every branch, so where one
    went with the removal nothing of the bed is left. The gaps are crossed after that by fine
    capillaries, as many as the description counts: capillaries of the bed, each by nodes of
    its own, which come after all others, from a node of the bed on which something stands to
    another. In the built box each passes within 0.05 mm of a vessel of the bed that went;
    beyond it, where the lines come to the end of their lattice, some do not. Their nodes lie
    at the depth of the bed and wave with the tissue as those of its lines do, and like these
    they come within ``line_sink`` beyond the wall of a vessel that is left from the depth of
    its axis to that of the bed, in even steps of the way. Their lumens are those of the fine
    capillaries of the bed times the factor of the place: what one strays by follows from the
    least of the names that its pieces have in the network."""
    graph, laid, p = field.graph, field.beds[SUPERFICIAL], field.params
    of_bed = np.flatnonzero((graph.bed == SUPERFICIAL) & (graph.role == CAPILLARY_OF_A_BED))
    both = np.isin(graph.a[of_bed], laid.node) & np.isin(graph.b[of_bed], laid.node)
    new = of_bed[~both]
    a, b, count = graph.a[new], graph.b[new], len(graph.x)
    ends = np.unique(np.r_[a, b])
    own = ends[~np.isin(ends, laid.node)]
    assert np.array_equal(own, np.arange(count - len(own), count))
    crossed = field.side_trees.record["gaps_crossed_after_the_removal"]
    assert len(new) - len(own) == crossed > 3
    others = np.setdiff1d(np.arange(len(graph.a)), new)
    standing = np.unique(np.r_[graph.a[others], graph.b[others]])
    assert np.isin(ends[np.isin(ends, laid.node)], standing).all()
    assert np.bincount(np.r_[a, b], minlength=count)[own].min() >= 2

    gone = field.removed.vessels
    gone = gone[gone["bed"].to_numpy() == SUPERFICIAL]
    at = np.column_stack([graph.x, graph.y])
    left = 0.5 * (at[gone["a"].to_numpy()] + at[gone["b"].to_numpy()])
    middle = 0.5 * (at[a] + at[b])
    strand, strands = beds.chains(count, a, b, np.arange(count) < own[0])[:2]
    x0, x1, y0, y1 = field.box
    x, y = middle.T
    beyond = (x < x0) | (x > x1) | (y < y0) | (y > y1)
    nearest = np.full(strands, np.inf)
    np.minimum.at(nearest, strand, cKDTree(left).query(middle)[0])
    of_the_box = np.bincount(strand, beyond, strands) == 0
    assert of_the_box.sum() > 50
    assert nearest[of_the_box].max() < 0.05

    # a wide artery, which can keep a zone of its own free of lines, says nothing here
    of_bed = field.layers.bed_depth(SUPERFICIAL, *at[own].T)
    walls = walls_that_the_removal_left(field)
    free = np.zeros(len(walls))
    artery = walls["vtype"].to_numpy() == ARTERY
    free[artery] = field.fields.free_beside_an_artery(
        *walls.loc[artery, ["x", "y", "radius"]].to_numpy().T
    )
    beyond = [
        cdist(at[own], some[["x", "y"]].to_numpy()) - some["radius"].to_numpy()
        for some in (walls[free == 0.0], walls[free > 0.0])
    ]
    share = np.clip(beyond[0].min(axis=1) / p["line_sink"], 0.0, 1.0)
    axis = walls["depth"].to_numpy()[free == 0.0][beyond[0].argmin(axis=1)]
    due, clear = share * of_bed + (1.0 - share) * axis, beyond[1].min(axis=1) > p["line_sink"]
    print(f"{len(own)} nodes, {clear.sum()} clear, {(share < 1.0).sum()} beside a vessel")
    np.testing.assert_allclose(graph.depth[own][clear], due[clear], rtol=0.0, atol=1e-12)
    assert clear.mean() > 0.8 and (share[clear] == 1.0).sum() > 100
    assert (np.abs(due - of_bed)[clear] > 0.002).sum() > 20
    waves = p["line_waviness"] * field.fields.warp_share(*at[own].T)
    np.testing.assert_allclose(graph.warp[own], waves, rtol=1e-14, atol=0.0)
    noise = noise_of(
        field, OF_THE_SUPERFICIAL_LUMENS, p["superficial_patch_lengths"], *middle.T
    )
    number = 2.0 * graph.radius[new] / field.lumen / p["line_gap_lumen"]
    number = np.log(number / np.exp(p["superficial_patch_sd"] * noise))
    assert np.abs(number).max() <= 2.0 * p["line_gap_lumen_sd"] + 1e-9
    assert np.std(number) > 0.3 * p["line_gap_lumen_sd"]
    least = np.full(strands, np.iinfo(np.uint64).max, dtype=np.uint64)
    np.minimum.at(least, strand, graph.name[new])
    strays = np.clip(tissue.normal_of(tissue.rehash(least)), -2.0, 2.0)
    assert len(np.unique(least)) == strands
    np.testing.assert_allclose(
        number, p["line_gap_lumen_sd"] * strays[strand], rtol=0.0, atol=1e-9
    )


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
    ``side_tree_ring_farther`` on the lines from the fovea.

    A tree node may stand on the fine mesh less ``fine_inset``, outside the declared outline
    and farther than 1.05 disc radii from the centre of the disc. The little fine mesh holds
    no disc, so that rule is held on the forest of the whole eye, which stands on the fine
    mesh, outside the zone and off the nerve head. It comes near to the edge of the mesh and
    to the nerve head, and to the zone as near as the line at which vessels arrive,
    ``side_tree_ring_farther`` outside its declared outline."""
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
    assert RING_FARTHER - 0.001 < beyond.min() < RING_FARTHER + 0.005


def test_the_side_trees_of_an_eye_are_grown_once_and_kept_with_its_plan(
    little: Little, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The side trees of an eye are grown when the first field with side trees is built on
    its plan, and are kept with the plan: a second field on that plan reads them and grows
    none. What is kept is closed to writing: the forest; the places of the other ends of its
    pieces, the node before, or the port for the first node of a tree; which nodes are the
    end of a branch, on which no other hangs; for every tree the row of the drawn table on
    whose segment its port lies; and the drawn nodes that are thinner than their vessels were
    handed over, with place, type and radius. A plan keeps with them the fine mesh on which
    they stand.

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
    held = [of_eye.from_x, of_eye.from_y, of_eye.ends, of_eye.port_segment, of_eye.thinner]
    held += [
        getattr(forest, entry.name)
        for entry in dataclasses.fields(forest)
        if isinstance(getattr(forest, entry.name), np.ndarray)
    ]
    assert len(held) == 24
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
    on = of_eye.port_segment
    drawn_rows = build.plan.table
    ends = [drawn_rows[name].to_numpy() for name in ("x", "y")]
    low = np.column_stack([of[on] for of in ends])
    high = np.column_stack([of[drawn_rows["parent"].to_numpy()[on]] for of in ends])
    port_at = np.column_stack([forest.port_x, forest.port_y])
    along = np.hypot(*(port_at - low).T) + np.hypot(*(port_at - high).T)
    np.testing.assert_allclose(along, np.hypot(*(low - high).T), rtol=0, atol=1e-9)
    assert np.array_equal(drawn_rows["vtype"].to_numpy()[on], forest.port_vtype)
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


def assert_a_bed_but_for_its_lumens(bed: beds.Bed, laid: beds.Bed) -> None:
    """A bed of a field is the one that ``lines.lay`` gave, array for array, but that its
    vessels have other lumens."""
    for name in (entry.name for entry in dataclasses.fields(beds.Bed)):
        if name != "radius":
            assert getattr(bed, name) is getattr(laid, name), name
    assert len(bed.radius) == len(laid.radius)


def test_the_superficial_bed_is_laid_in_lines_on_the_vessels_of_the_box(
    little: Little, capillary_eye: Eye
) -> None:
    """In a field with side trees no bed is grown: each of the three is laid in lines, once,
    the superficial one first, and what ``lines.lay`` returns is the bed of the field but for
    its lumens.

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
    side trees taken off; how much the layer model asks of it as a whole; its depth, which is that of the layer model and is not lowered under
    the drawn vessels; that no line stands within 1.03 disc radii of the centre of the disc;
    how far outside its inner edge a place lies; where the intermediate bed stands, for which
    a line may leave the plane; and the share of the waviness."""
    build = little.build
    drawn, trees, of_box, graph = build.drawn, build.side_trees, build.fields, build.graph
    laid = little.asked["lay"][0]
    assert not little.asked["grow_bed"]
    assert [call["bed"] for call in little.asked["lay"]] == [SUPERFICIAL, INTERMEDIATE, DEEP]
    assert_a_bed_but_for_its_lumens(build.beds[SUPERFICIAL].bed, laid["returned"])
    assert build.params == capillaries.parameters(LITTLE_PARAMS)
    assert laid["key"] == build.key and laid["rise"] is False
    assert laid["box"] == of_box.padded_box and laid["lumen"] == build.lumen
    assert laid["rule"] == lines.Rule(lumen_along=LITTLE_PARAMS["line_lumen_along"])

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
        assert (banks.free[some] > 0.0).any()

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
    assert trees.record["ring_pieces_left_out"] == gap.sum() > 0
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
    as_a_whole = laid["whole"](x, y)
    assert np.array_equal(as_a_whole, build.layers.bed_length(SUPERFICIAL, x, y))
    assert (as_a_whole > laid["length"](x, y)).mean() > 0.8
    assert [call["whole"] for call in little.asked["lay"][1:]] == [None, None]
    deep = laid["depth"](x, y)
    assert np.array_equal(deep, build.layers.bed_depth(SUPERFICIAL, x, y))
    assert (deep != of_box.depth(SUPERFICIAL, x, y)).any()
    assert np.array_equal(laid["outside"](x, y), of_box.outside(SUPERFICIAL, x, y))
    assert np.array_equal(laid["warp"](x, y), of_box.warp_share(x, y))
    below = of_box.barrier(INTERMEDIATE, x, y)[0] <= 0.0
    below &= of_box.length(INTERMEDIATE, x, y) >= build.params["least_length"]
    at_its_edge = of_box.outside(INTERMEDIATE, x, y) <= build.params["middle_edge_farther"]
    assert (below & at_its_edge).any()
    below &= ~at_its_edge
    assert np.array_equal(laid["can_dive"](x, y), below) and 0 < below.mean() < 1
    (disc_x, disc_y), radius = (
        little.state["anat"]["disc"],
        little.state["anat"]["disc_radius"],
    )
    away = np.array([0.0, 0.5, 1.029, 1.031, 1.04, 2.0]) * radius
    for angle in np.linspace(0.0, 2 * np.pi, 7):
        about = disc_x + away * np.cos(angle), disc_y + away * np.sin(angle)
        assert laid["stands"](*about).tolist() == [False] * 3 + [True] * 3


def test_the_intermediate_bed_is_laid_in_lines_between_the_points_of_the_pathways(
    little: Little,
) -> None:
    """The lines of the intermediate bed stand on its places, which are those of the bed in
    every field and send no arm here: the ends of the lines that left the superficial bed, the
    venous places and the hubs of the arterial pathways. Each is a point from which a capillary
    goes on where no line meets it: from an arrival ahead, in the direction in which its line
    left the bed above, and from a place of a pathway, which has no direction in the plane, to
    any side. Hubs feed the bed and are arteries to its lines, venous places drain it and are
    veins, each with the wall of a capillary; an arrival says nothing of the direction of a
    line and has a wall of 4 um. None has a piece on the side of a root, a zone that stays
    free, or a depth of its own.

    The bed is told how much is asked of it; its depth, which goes up and down in its
    thickness by a noise of ``middle_level_um``; that no line stands on the nerve head, and
    none where the bed has ended towards the periphery, which is nowhere in this box; how far
    a place lies outside the edge at which its lines begin, ``middle_edge_farther`` outside the
    inner edge of the bed; that a line may leave the plane where the lines of the deep bed
    stand, and that one rises where none do; the share of the waviness; and that it can
    thin out farther from the fovea than the rules of the foveal slope reach."""
    build = little.build
    of_box, p, laid = build.fields, build.params, little.asked["lay"][1]
    bed, above = build.beds[INTERMEDIATE], build.beds[SUPERFICIAL].bed
    assert laid["returned"].counts == bed.bed.counts and laid["places"] is bed.places
    assert laid["rule"] == capillaries._line_rule(p, INTERMEDIATE) and laid["rise"] is True
    assert laid["box"] == of_box.padded_box and laid["key"] == build.key

    banks, at, dives = laid["banks"], laid["places"], above.dives
    arrivals = len(dives)
    assert np.array_equal(at.xy, np.column_stack([banks.x, banks.y]))
    assert np.array_equal(at.xy[:arrivals], dives[["x", "y"]]) and arrivals > 20
    assert (at.what[:arrivals] == PASSING).all() and len(at.links) == 0
    places_of = {FEEDING: "hub", DRAINING: "venule"}
    for what, name in places_of.items():
        held = [getattr(entry, name) for entry in build.pathways.values()]
        assert (
            sorted(place for place in held if place >= 0)
            == np.flatnonzero(at.what == what).tolist()
        )
    kinds = {PASSING: 0, DRAINING: VEIN, FEEDING: ARTERY}
    assert banks.vtype.tolist() == [kinds[what] for what in at.what.tolist()]
    walls = np.where(at.what == PASSING, A_POINT, 0.5 * build.lumen)
    assert np.array_equal(banks.radius, walls)
    assert np.array_equal(banks.along_x[:arrivals], dives["hx"])
    assert np.array_equal(banks.along_y[:arrivals], dives["hy"])
    assert not banks.along_x[arrivals:].any() and not banks.along_y[arrivals:].any()
    assert banks.tip.all() and (banks.parent == -1).all() and not banks.free.any()
    assert np.isnan(banks.depth).all()

    x0, x1, y0, y1 = of_box.padded_box
    x, y = np.meshgrid(np.linspace(x0, x1, 120), np.linspace(y0, y1, 110))
    assert np.array_equal(laid["length"](x, y), of_box.length(INTERMEDIATE, x, y))
    off = noise_of(build, OF_THE_LEVEL, p["middle_level_lengths"], x, y)
    deep = of_box.intermediate_depth_in_lines(x, y, 1e-3 * p["middle_level_um"] * off)
    np.testing.assert_allclose(laid["depth"](x, y), deep, rtol=0, atol=1e-12)
    outside = of_box.outside(INTERMEDIATE, x, y) - p["middle_edge_farther"]
    assert np.array_equal(laid["outside"](x, y), outside) and p["middle_edge_farther"] > 0.1
    assert np.array_equal(laid["warp"](x, y), of_box.warp_share(x, y))
    below = of_box.barrier(DEEP, x, y)[0] <= 0.0
    below &= of_box.length(DEEP, x, y) >= p["least_length"]
    out = outside_the_deep_lines(build, x, y)
    assert (below & (out < 0.0)).any()
    below &= out > 0.0
    sure = np.abs(out) > 1e-9
    assert np.array_equal(laid["can_dive"](x, y)[sure], below[sure]) and 0 < below.mean() < 1
    assert laid["stands"](x, y).all()
    far = np.array([0.4, 1.0, 1.49, 1.51, 3.0, 9.0])
    for bed_in_lines in little.asked["lay"][1:]:
        assert bed_in_lines["thins"](far, 0.0 * far).tolist() == [False] * 3 + [True] * 3
        assert bed_in_lines["thins"](0.0 * far, -far).tolist() == [False] * 3 + [True] * 3
    assert little.asked["lay"][0]["thins"] is None


def test_the_deep_bed_is_laid_on_the_ways_to_the_crowns_of_its_feet(little: Little) -> None:
    """The places of the deep bed are the ends of the lines that left the intermediate bed, the
    feet of the collecting venules and the landings of the arterial pathways, the last two only
    where a line of the bed may stand: off the nerve head and ``deep_points_from_edge_mm`` and
    more outside the inner edge of its lines. The crowns are grown about all the feet of the box
    in one call, each under a hash of the name of its pathway, with the capillary lumen of the
    eye and the rule that the parameters make, where a line may stand and
    ``deep_crowns_from_edge_mm`` outside that edge. They are told the
    feet of the other pathways of the eye, as far outside the box as one says what stands about
    a foot that is asked: twice ``crown_longest`` and ``crown_clear``. In a second call the
    crowns of those of them are grown that say something of a line that is saved, of its
    direction or of the ways that lead to it: they come to the lines as vessels beyond the box,
    each with the node before it, on which no line stands. Of the three beds the deep one alone
    is given the numbers of its ways.

    The lines stand on the points, which say nothing of the direction of a line, and on the
    nodes of the crowns, which are veins: a foot is both. A node of a crown has the wall of its
    piece, the direction in which that runs away from the foot and the node before it as its
    parent; the end of a branch sends a capillary on. The crowns drain the bed, and their
    pieces come into it as they are, venules of the pathway of their foot. No bed lies below,
    and an end in the open rises."""
    build = little.build
    of_box, p, laid = build.fields, build.params, little.asked["lay"][2]
    grown, grown_beyond = little.asked["crowns"]
    bed, above = build.beds[DEEP], build.beds[INTERMEDIATE].bed
    assert laid["places"] is bed.places and laid["returned"].counts == bed.bed.counts
    assert laid["rule"] == capillaries._line_rule(p, DEEP) and laid["rise"] is True

    # the feet, and where a branch may stand
    feet = {entry.foot: name for name, entry in build.pathways.items() if entry.foot >= 0}
    at, count = bed.places, len(feet)
    of_feet = sorted(feet)
    assert count >= 2 and np.array_equal(
        np.column_stack([grown["x"], grown["y"]]), at.xy[of_feet]
    )
    names = np.array([feet[foot] for foot in of_feet])
    assert np.array_equal(
        grown["names"], tissue.hash_u64(build.key, tissue.STREAMS["crown"], names)
    )
    assert grown["lumen"] == build.lumen
    assert grown["rule"] == capillaries._crown_rule(p) != crowns.Rule()
    x0, x1, y0, y1 = of_box.padded_box
    x, y = np.meshgrid(np.linspace(x0, x1, 120), np.linspace(y0, y1, 110))
    outside = outside_the_deep_lines(build, x, y)
    feet_from, crowns_from = p["deep_points_from_edge_mm"], p["deep_crowns_from_edge_mm"]
    assert 0.0 < crowns_from < feet_from
    sure = np.abs(outside - crowns_from) > 1e-9
    may = grown["allowed"](x, y)
    assert np.array_equal(may[sure], (outside > crowns_from)[sure])
    assert 0.1 < may.mean() < 0.9
    np.testing.assert_allclose(laid["outside"](x, y), outside, rtol=0, atol=1e-12)
    others = grown["others"]
    # how far from what is saved the foot of a crown can lie that a line of it reads: by its
    # direction, and by the ways that lead to it
    ways = capillaries._way_rule(p)
    assert [call["ways"] for call in little.asked["lay"]] == [None, None, ways]
    of_the_direction = p["deep_line_sight"] + 6.5 * p["deep_line_smooth"]
    of_the_direction += ways.upstream(laid["rule"].cell)
    of_the_ways = ways.reads(laid["rule"].cell)
    assert ways.free > 0.0 and of_the_ways > of_the_direction
    reads = of_the_ways + p["crown_longest"]
    names_of_others, told = places.feet_of_others(
        *(build.plan, build.drawn, of_box, build.pathways, p),
        lambda px, py: outside_the_deep_lines(build, px, py) > feet_from,
        (reads - p["halo"]) + 2 * p["crown_longest"] + p["crown_clear"] + 2 * A_FOOT_BESIDE,
    )
    assert reads > p["halo"] and np.array_equal(told, others) and len(others) >= 3
    assert not set(map(tuple, others.tolist())) & set(map(tuple, at.xy[of_feet].tolist()))
    x0, x1, y0, y1 = build.saved
    away = np.maximum(np.maximum(x0 - others[:, 0], others[:, 0] - x1), 0.0)
    away = np.maximum(away, np.maximum(y0 - others[:, 1], others[:, 1] - y1))
    near = away <= reads
    assert 3 <= near.sum() < len(others)
    asked_beyond = np.column_stack([grown_beyond["x"], grown_beyond["y"]])
    assert np.array_equal(asked_beyond, others[near])
    stream = tissue.STREAMS["crown"]
    assert np.array_equal(
        grown_beyond["names"], tissue.hash_u64(build.key, stream, names_of_others[near])
    )
    assert set(map(tuple, grown_beyond["others"].tolist())) == {
        *map(tuple, at.xy[of_feet].tolist()),
        *map(tuple, others[~near].tolist()),
    }
    assert (grown_beyond["lumen"], grown_beyond["rule"]) == (grown["lumen"], grown["rule"])
    assert np.array_equal(grown_beyond["allowed"](x, y), may)
    made_beyond, beyond = grown_beyond["returned"], laid["beyond"]
    for name in ("x", "y", "along_x", "along_y", "parent"):
        assert np.array_equal(getattr(beyond, name), getattr(made_beyond, name)), name
    assert np.array_equal(beyond.radius, 0.5 * made_beyond.lumen)
    assert (beyond.vtype == VEIN).all() and len(beyond.x) > 100
    assert [call["beyond"] for call in little.asked["lay"][:2]] == [None, None]
    landings = [place for entry in build.pathways.values() for place in entry.landings]
    stand = at.xy[[*of_feet, *landings]]
    from_the_edge = outside_the_deep_lines(build, *stand.T)
    assert len(landings) >= 2 and (from_the_edge > feet_from).all()

    # the points and the crowns as banks and as places
    dives, banks, made = above.dives, laid["banks"], grown["returned"]
    points, more = len(at.xy) - (len(made.x) - count), len(made.x) - count
    assert np.array_equal(at.xy[: len(dives)], dives[["x", "y"]]) and more > 100
    assert sorted([*range(len(dives)), *of_feet, *landings]) == list(range(points))
    bank = np.r_[of_feet, points + np.arange(more)]
    assert np.array_equal(banks.x[bank], made.x) and np.array_equal(banks.y[bank], made.y)
    assert np.array_equal(banks.radius[bank], 0.5 * made.lumen)
    assert np.array_equal(banks.along_x[bank], made.along_x)
    assert np.array_equal(banks.along_y[bank], made.along_y)
    parent = np.where(made.parent >= 0, bank[np.maximum(made.parent, 0)], -1)
    assert np.array_equal(banks.parent[bank], parent)
    ends = np.setdiff1d(np.arange(len(made.x)), made.parent)
    assert np.array_equal(np.flatnonzero(banks.tip[bank]), ends)
    assert (banks.vtype[bank] == VEIN).all() and (at.what[bank] == DRAINING).all()
    others = np.setdiff1d(np.arange(points), of_feet)
    assert not banks.vtype[others].any() and (banks.radius[others] == A_POINT).all()
    assert banks.tip[others].all() and (at.what[others] == FEEDING).all()
    assert (banks.parent[others] == -1).all() and not banks.free.any()
    links, hangs = at.links, np.flatnonzero(made.parent >= 0)
    assert np.array_equal(links["a"], bank[hangs]) and np.array_equal(
        links["b"], parent[hangs]
    )
    assert np.array_equal(links["radius"], 0.5 * made.lumen[hangs])
    assert (links["kind"] == VEIN).all() and (links["role"] == VENULE).all()
    assert np.array_equal(links["pathway"], names[made.foot[hangs]])

    assert np.array_equal(laid["length"](x, y), of_box.length(DEEP, x, y))
    assert np.array_equal(laid["depth"](x, y), of_box.depth(DEEP, x, y))
    assert not laid["can_dive"](x, y).any() and laid["stands"](x, y).all()


def test_the_branches_that_a_line_reads_lie_within_a_length_that_follows_from_the_rules() -> (
    None
):
    """Without ways a line reads the branches of its direction: within the sight, and as far
    beyond it as directions are smoothed over. On ways it reads what drains to it, and if a way
    can be let go the directions along the whole way that leads to it as well: the farther of
    the two counts."""
    rule = lines.Rule(cell=0.005, sight=0.9, smooth=0.1)
    held, let_go = downhill.Rule(free=0.0), downhill.Rule(free=0.4)
    read_from = capillaries._branches_read_from
    assert read_from(rule, downhill.Rule(from_mm2=0.0)) == pytest.approx(0.9 + 0.65)
    upstream = let_go.upstream(0.005)
    of_ways = 0.9 / 0.45 + upstream
    assert read_from(rule, held) == read_from(rule, let_go) == pytest.approx(of_ways)
    far = dataclasses.replace(rule, sight=2.0)
    assert 2.0 + 0.65 < of_ways < 2.0 + 0.65 + upstream
    assert read_from(far, held) == pytest.approx(of_ways)
    assert read_from(far, let_go) == pytest.approx(2.0 + 0.65 + upstream)


def test_a_line_that_is_saved_reads_the_crowns_that_the_eye_has_there(little: Little) -> None:
    """A line of the deep bed that is no way takes its direction from the nearest crown within
    ``deep_line_sight``, smoothed with the directions about it over ``deep_line_smooth``; and
    whether a way is a line follows from the crowns to which the bed drains upstream of it. So
    what the lines of a field are told of crowns, those of its banks and those beyond its box,
    has to be what the eye has. At every place as near to what is saved as 6.5 widths of that
    smoothing the nearest wall of a crown is the one that is the nearest of the crowns of all
    feet of the eye, grown together. And in every cell of the lattice of the lines from which a
    way can bring enough into what is saved the bed drains as it does to all these crowns, in
    the same direction. The halo of the little field is narrower than a line reads, and without
    the crowns beyond its box both are otherwise at many of these places."""
    build, laid = little.build, little.asked["lay"][2]
    p, banks, beyond = build.params, laid["banks"], laid["beyond"]
    names, feet = places.feet_of_others(
        *(build.plan, build.drawn, build.fields, {}, p),
        lambda x, y: outside_the_deep_lines(build, x, y) > p["deep_points_from_edge_mm"],
        2.5,
    )
    of_the_eye = crowns.grow(
        tissue.hash_u64(build.key, tissue.STREAMS["crown"], names),
        *feet.T,
        little.asked["crowns"][0]["allowed"],
        build.lumen,
        capillaries._crown_rule(p),
    )
    more = 6.5 * p["deep_line_smooth"]
    x0, x1, y0, y1 = build.saved
    draws = np.random.default_rng(12)
    x = draws.uniform(x0 - more, x1 + more, 4_000)
    y = draws.uniform(y0 - more, y1 + more, 4_000)

    def beyond_the_walls(*of: tuple[np.ndarray, np.ndarray, np.ndarray]) -> np.ndarray:
        """How far the places lie beyond the nearest wall of some vessels, as far as a line
        sees: of a wider one that lies a little farther away than another it can be that."""
        at_x, at_y, radius = (np.concatenate(column) for column in zip(*of))
        tree = cKDTree(np.column_stack([at_x, at_y]))
        away, node = tree.query(np.column_stack([x, y]), k=40)
        beyond = (away - radius[node]).min(axis=1)
        return np.asarray(np.minimum(beyond, p["deep_line_sight"]))

    of_veins = banks.vtype == VEIN
    in_the_box = (banks.x[of_veins], banks.y[of_veins], banks.radius[of_veins])
    known = beyond_the_walls(in_the_box, (beyond.x, beyond.y, beyond.radius))
    truth = beyond_the_walls((of_the_eye.x, of_the_eye.y, 0.5 * of_the_eye.lumen))
    assert known == pytest.approx(truth, rel=0, abs=1e-12)
    assert (np.abs(beyond_the_walls(in_the_box) - truth) > 1e-6).mean() > 0.05

    # the ways: what lies about the saved square as far as a way of enough cells is long, with
    # as much again about it as the directions of these cells are smoothed over
    side, enough = laid["rule"].cell, round(p["downhill_from_mm2"] / laid["rule"].cell ** 2)
    enough = math.ceil(p["downhill_from_edge"] * enough)
    along, about = math.sqrt(2.0) * side * enough, 0.3
    low = [int(np.floor((v - along - about) / side)) for v in (x0, y0)]
    high = [int(np.ceil((v + along + about) / side)) for v in (x1, y1)]
    lattice = (side, tuple(low), tuple(j - i for i, j in zip(low, high)))
    within = 2 * (slice(int(about / side), -int(about / side)),)

    def draining_to(vessels: Any) -> tuple[np.ndarray, ...]:
        """How the bed drains to some vessels, in the cells from which a way can come."""
        nodes = (vessels.x, vessels.y, vessels.parent)
        rule = capillaries._way_rule(p)
        flow = downhill.towards_the_feet(*lattice, *nodes, laid["outside"], rule)
        way = np.where(flow.runs, np.exp(1j * flow.angle), 0.0)
        return way[within], flow.drains[within]

    told = banks.and_those(beyond)
    way, drains_there = draining_to(told.taken(told.vtype == VEIN))
    way_of_the_eye, drains_in_the_eye = draining_to(of_the_eye)
    assert min(way.shape) > 150 and np.abs(way - way_of_the_eye).max() < 1e-9
    assert np.array_equal(drains_there, drains_in_the_eye)
    in_the_box_alone, _ = draining_to(banks.taken(of_veins))
    assert (np.abs(in_the_box_alone - way_of_the_eye) > 1e-6).mean() > 0.05


def test_of_two_nodes_at_one_distance_a_capillary_between_beds_takes_the_smaller_x() -> None:
    """The nodes of lines lie on a lattice, and two of a bed can lie at one distance from a node
    of the next. Which of them a search tree gives follows from all that it holds; a field takes
    the one of the smaller x, then of the smaller y, then the first, whatever else is in the
    tree. A node a little nearer than another is the nearest, and one beyond the reach is
    none."""
    about = np.array([[0.01, 0.0], [-0.01, 0.0], [0.0, 0.01], [0.0, -0.01]])
    twice = np.array([[0.31, 0.2], [0.29, 0.2], [0.29, 0.2]])
    draw = np.random.default_rng(4)
    at = np.array([[0.0, 0.0], [0.3, 0.2], [0.3, 0.2001], [5.0, 5.0]])
    for more in (0, 3, 40, 400):
        others = draw.uniform(0.6, 2.0, (more, 2))
        for order in (np.arange(7), np.array([6, 3, 0, 2, 5, 1, 4])):
            nodes = np.vstack([about, twice])[order]
            places_of_all = np.vstack([others[: more // 2], nodes, others[more // 2 :]])
            found = capillaries._nearest(cKDTree(places_of_all), at, 0.05)
            assert places_of_all[found[0]].tolist() == [-0.01, 0.0]
            assert places_of_all[found[1]].tolist() == [0.29, 0.2]
            first = np.flatnonzero((places_of_all == [0.29, 0.2]).all(axis=1))[0]
            assert found[1] == first and found[3] == -1
            nearest = np.hypot(*(places_of_all - at[2]).T).min()
            assert np.hypot(*(places_of_all[found[2]] - at[2])) == nearest
    nearer = np.vstack([[0.0099, 0.0], about])
    assert capillaries._nearest(cKDTree(nearer), at[:1], 0.05).tolist() == [0]


def test_a_field_with_side_trees_at_the_nerve_head_has_no_ring_and_no_line_on_it(
    field: Any, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Far from the fovea a field with side trees has no terminal ring: the lines of its
    superficial bed stand on the drawn vessels and on the side trees alone, and those of every
    bed are told that they lie far outside its inner edge. Here the field lies half on the
    nerve head, 0.5 mm at its temporal edge. No tree node stands within 1.05 disc radii of the
    centre of the disc and no node of a line or of a crown within 1.03, while a line may stand
    on a drawn vessel nearer to it. The field is built on the plan of the small field, whose
    side trees are those of the whole eye, and grows none.

    It is a network of the format in which nothing ends blind or lies on no way in the field
    proper, and its description has the counts that every field with side trees has, in the
    same order: of the arrivals at the avascular zone none is joined to a ring."""

    def grown(*given: Any, **named: Any) -> None:
        raise AssertionError("the side trees of the eye were grown a second time")

    calls: list[dict[str, Any]] = []
    of_crowns: list[dict[str, Any]] = []
    monkeypatch.setattr(side_trees, "grow", grown)
    monkeypatch.setattr(lines, "lay", noted(lines.lay, calls))
    monkeypatch.setattr(crowns, "grow", noted(crowns.grow, of_crowns))
    (disc_x, disc_y), radius = (capillary_eye[0]["anat"][n] for n in ("disc", "disc_radius"))
    edge = float(disc_x) - float(radius), float(disc_y)
    build = capillaries._built(*capillary_eye, edge, 0.5, plan=field.plan)
    nodes, segments, meta, layer_grid = build.result
    interchange.validate(nodes, segments, meta, layer_grid)
    assert not build.fields.near_fovea and forest_of(build) is forest_of(field)
    laid, intermediate, deep = calls
    for call in calls:
        assert call["outside"](*(np.array([value]) for value in edge))[0] > 2.0
    assert len(laid["places"].links) == 0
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
    # those about the feet of the box, and those about feet outside it that its lines read
    made, _ = of_crowns
    of_a_crown = made["returned"].parent >= 0
    assert of_a_crown.sum() > 500
    for at_x, at_y in (
        *(
            (bed.x[~bed.of_place], bed.y[~bed.of_place])
            for bed in (intermediate["returned"], deep["returned"])
        ),
        (made["returned"].x[of_a_crown], made["returned"].y[of_a_crown]),
    ):
        assert (
            np.hypot(at_x - disc_x, at_y - disc_y).min() / radius > LINES_FROM_THE_DISC - 0.01
        )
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


def test_a_segment_on_which_a_tree_stands_is_taken_however_far_away_its_ends_lie(
    little: Little, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The drawn vessels of a box are the segments of the drawn table whose two rows lie in it
    or within a quarter of a mm of it. The map of the tissue can draw two rows farther apart
    than that, and then a tree of the box can stand on a segment that is not among them. So the
    segments on which the trees of the box stand are taken wherever their rows lie. Here the
    quarter of a mm is made nothing: a segment that passes the border of the box is one of
    those, and the field is built, with the port of every tree node that reads one."""
    whole, table = little.build, capillary_eye[1]
    asked: list[dict[str, Any]] = []
    monkeypatch.setattr(fields, "_BEYOND_THE_BOX", 0.0)
    monkeypatch.setattr(fields, "drawn", noted(fields.drawn, asked))
    build = capillaries._built(little.state, table, *LITTLE_FIELD, plan=whole.plan)
    forest, kept = forest_of(build), kept_of_the_forest(build)
    reads = (forest.parent[kept] < 0) | (forest.along[kept] < BLEND)
    (call,) = asked
    drawn, also = build.drawn, call["also"]
    ports = np.unique(ports_of(build)[reads])
    assert ports[0] >= 0 and len(ports) > 20
    for port in ports.tolist():
        at_the_port = (drawn.a == port) | (drawn.b == port)
        assert np.isin(drawn.segment[at_the_port], also).any()
    # some of them the box would not have by their rows
    x, y, parent = (build.plan.table[name].to_numpy() for name in ("x", "y", "parent"))
    inside = fields.in_box(build.box, x, y)
    assert (~(inside[also] & inside[parent[also]])).sum() >= 3
    assert len(build.drawn.x) < len(whole.drawn.x)
    interchange.validate(*build.result)


def test_the_lumens_of_the_superficial_bed_change_from_place_to_place(
    little: Little, capillary_eye: Eye
) -> None:
    """The lumens of the superficial bed, its lines and what of the terminal ring stands, are
    those of its lines times a factor of the place, whose logarithm is a smooth noise of the
    tissue of ``superficial_patch_sd`` with wavelengths between the two
    ``superficial_patch_lengths``. It is another noise than those of the two deeper beds. The
    side trees and the drawn vessels keep their lumens, and with the parameter 0 the bed has
    those of its lines."""
    build, laid = little.build, little.asked["lay"][0]["returned"]
    p, bed = build.params, build.beds[SUPERFICIAL].bed
    x, y = (0.5 * (of[bed.a] + of[bed.b]) for of in (bed.x, bed.y))
    lengths = p["superficial_patch_lengths"]
    noise = noise_of(build, OF_THE_SUPERFICIAL_LUMENS, lengths, x, y)
    factor = np.exp(p["superficial_patch_sd"] * noise)
    assert bed.radius == pytest.approx(laid.radius * factor, rel=1e-9)
    assert (bed.role == RING).sum() > 20 and factor.max() - factor.min() > 0.1
    for other in (OF_THE_LUMENS, OF_THE_LUMENS_ABOVE):
        assert np.abs(noise - noise_of(build, other, lengths, x, y)).max() > 0.5
    with np.errstate(all="raise"):
        plan = wiring.eye_plan(
            little.state, capillary_eye[1], {**LITTLE_PARAMS, "superficial_patch_sd": 0.0}
        )
        even = capillaries._built(little.state, capillary_eye[1], *LITTLE_FIELD, plan=plan)
    assert np.array_equal(even.beds[SUPERFICIAL].bed.radius, laid.radius)
    of_vessels = [
        graph.radius[np.isin(graph.role, (*interchange.TREE_ROLES, ARTERIOLE, VENULE))]
        for graph in (build.graph, even.graph)
    ]
    assert np.array_equal(*of_vessels) and len(of_vessels[0]) > 1_000


def test_the_lumens_of_the_intermediate_bed_change_from_place_to_place(
    little: Little, capillary_eye: Eye
) -> None:
    """The lumens of the intermediate bed are those of its lines times a factor of the way of
    a vessel (:func:`of_the_way`) and times one of the place, whose logarithm is a smooth noise
    of the tissue of ``middle_patch_sd`` with wavelengths between the two
    ``middle_patch_lengths``, held between the two ``middle_patch_lumens``. What comes of it is
    held between the bounds of a deeper bed (:func:`as_held`). The noise is another one than
    that of the lumens of the deep bed. A place that is a node of two pieces is no place of a
    piece: a factor is that of the middle of each. By default the noise of the place is weak,
    and no factor comes to a bound of its own; with five times as much some do."""
    laid = little.asked["lay"][1]["returned"]
    more = {**LITTLE_PARAMS, "middle_patch_sd": 5 * bed_params.PARAMS["middle_patch_sd"]}
    with np.errstate(all="raise"):
        plan = wiring.eye_plan(little.state, capillary_eye[1], more)
        patchy = capillaries._built(little.state, capillary_eye[1], *LITTLE_FIELD, plan=plan)
    for build, at_a_bound in ((little.build, False), (patchy, True)):
        p, bed = build.params, build.beds[INTERMEDIATE].bed
        x, y = (0.5 * (of[bed.a] + of[bed.b]) for of in (bed.x, bed.y))
        noise = noise_of(build, OF_THE_LUMENS_ABOVE, p["middle_patch_lengths"], x, y)
        factor, (least, most) = np.exp(p["middle_patch_sd"] * noise), p["middle_patch_lumens"]
        held = np.minimum(np.maximum(factor, least), most)
        come_to = laid.radius * held * of_the_way(build, INTERMEDIATE, bed)
        assert bed.radius == pytest.approx(as_held(build, come_to), rel=1e-9)
        assert (as_held(build, come_to) != come_to).any()
        assert (held != factor).any() == at_a_bound and len(held) > 500
        assert held.max() - held.min() > 0.2
    of_the_deep = noise_of(build, OF_THE_LUMENS, p["middle_patch_lengths"], x, y)
    assert np.abs(noise - of_the_deep).max() > 0.5


def test_the_lumens_of_the_deep_bed_have_four_factors_beside_those_of_its_lines(
    little: Little, capillary_eye: Eye
) -> None:
    """A piece of the deep bed, of a line as of a crown, is as wide as the line or the crown
    made it, times what its place, the inner edge of the lines, what drains through it and its
    way make of it, one after the other, and what comes of it is held between two bounds
    (:func:`lumens_of_the_deep_bed`): in the little field some vessels would lie below the
    first and some above the second. Nothing else of the bed is another for them. Three of the
    four have a number with which they are off, ``deep_rim_wider`` 0, ``deep_drain_power`` 0
    and ``deep_sway_sd`` 0: with all of them so the noise of the place is left, and the lumens
    of the intermediate bed are those of its lines and its places."""
    laid = little.asked["lay"][2]["returned"]
    off = {"deep_rim_wider": 0.0, "deep_drain_power": 0.0, "deep_sway_sd": 0.0}
    with np.errstate(all="raise"):
        plan = wiring.eye_plan(little.state, capillary_eye[1], {**LITTLE_PARAMS, **off})
        plain = capillaries._built(little.state, capillary_eye[1], *LITTLE_FIELD, plan=plan)
    for build in (little.build, plain):
        bed = build.beds[DEEP].bed
        assert_a_bed_but_for_its_lumens(little.build.beds[DEEP].bed, laid)
        assert np.array_equal(bed.a, laid.a) and np.array_equal(bed.b, laid.b)
        assert np.array_equal(bed.x, laid.x) and np.array_equal(bed.y, laid.y)
        expected = lumens_of_the_deep_bed(build, bed, laid.radius)
        assert bed.radius == pytest.approx(expected, rel=1e-9) and len(expected) > 500
    p = plain.params
    noise = noise_of(plain, OF_THE_LUMENS, p["deep_patch_lengths"], *middles_of(bed))
    factor = np.exp(p["deep_patch_sd"] * noise)
    assert bed.radius == pytest.approx(as_held(plain, laid.radius * factor), rel=1e-9)
    assert np.ptp(factor) > 0.2
    above = plain.beds[INTERMEDIATE].bed
    assert of_the_way(plain, INTERMEDIATE, above).tolist() == [1.0] * len(above.a)

    # what each of the three does by itself in the little field, which holds the inner edge
    build, bed = little.build, little.build.beds[DEEP].bed
    least, greatest = (um / 2000.0 for um in build.params["deep_held_um"])
    assert bed.radius.min() == pytest.approx(least) and (bed.radius <= least).sum() > 10
    assert bed.radius.max() == pytest.approx(greatest) and (bed.radius >= greatest).sum() > 10
    x, y = middles_of(bed)
    outside = outside_the_deep_lines(build, x, y)
    of_the_edge = of_the_place(build, x, y) / of_the_place(plain, x, y)
    nearest = np.argsort(outside, kind="stable")
    assert outside.min() < 0.03 and (np.diff(of_the_edge[nearest]) < 1e-12).all()
    most = 1.0 + build.params["deep_rim_wider"]
    assert 0.98 * most < of_the_edge.max() <= most * (1.0 + 1e-12)
    along = np.log(of_the_way(build, DEEP, bed)) / build.params["deep_sway_sd"]
    assert 0.6 < along.std() < 1.4 and np.abs(along).max() <= 2.0 + 1e-9


def test_two_pieces_between_the_same_two_nodes_are_one_vessel(little: Little) -> None:
    """A line and a branch of a crown can run between the same two nodes, and the network has
    the first of them alone. So the first alone is reckoned, for what drains through it and for
    the strand to which it belongs: a bed in which other pieces lie beside some of its own has
    the factors that it has without them, and each of these that of the one beside which it
    lies, whatever its own lumen is and whichever way round it runs."""
    build, bed = little.build, little.build.beds[DEEP].bed
    feet = np.array([entry.foot for entry in build.pathways.values() if entry.foot >= 0])
    alone = with_pieces(bed, np.unique(first_between_two(bed)))
    beside = np.arange(0, len(alone.a), 7)
    both = with_pieces(alone, np.r_[np.arange(len(alone.a)), beside])
    both.a[-len(beside) :], both.b[-len(beside) :] = alone.b[beside], alone.a[beside]
    both.radius[-len(beside) :] *= 3.0
    assert len(beside) > 50
    for wider in (
        lambda of: capillaries._wider_towards_the_feet(build, of, feet),
        lambda of: capillaries._wider_along_the_way(build, DEEP, of),
    ):
        by_itself = wider(alone).radius / alone.radius
        assert np.ptp(by_itself[beside]) > 0.3
        found = wider(both).radius / both.radius
        assert found == pytest.approx(np.r_[by_itself, by_itself[beside]], rel=1e-12)


def test_a_vessel_goes_up_and_down_along_its_way_by_itself(little: Little) -> None:
    """Along one strand the factor of the way changes smoothly: two pieces that meet at a node
    of a strand differ by far less than two pieces that meet at a junction, which are of two
    strands and have nothing in common. So two vessels side by side do not grow wide and narrow
    together. The two deeper beds have a noise each, and names of their own. The factor is the
    one that the package gives a bed, and :func:`of_the_way` states it again."""
    build = little.build
    for label in (INTERMEDIATE, DEEP):
        bed = build.beds[label].bed
        factor = capillaries._wider_along_the_way(build, label, bed).radius / bed.radius
        assert factor == pytest.approx(of_the_way(build, label, bed), rel=1e-9)
        way = np.log(factor) / build.params["deep_sway_sd"]
        strand, at = strands_of(bed), collections.defaultdict(list)
        for piece, nodes in enumerate(np.column_stack([bed.a, bed.b]).tolist()):
            for node in nodes:
                at[node].append(piece)
        steps: dict[bool, list[float]] = {True: [], False: []}
        for pieces in at.values():
            for one, other in zip(pieces[:-1], pieces[1:]):
                steps[bool(strand[one] == strand[other])].append(way[one] - way[other])
        within, between = (np.sqrt(np.mean(np.square(steps[own]))) for own in (True, False))
        print(
            f"bed {label}: a step within a strand {within:.3f}, at a junction {between:.3f}"
        )
        assert len(steps[True]) > 200 and len(steps[False]) > 50
        assert within < 0.25 * between and between > 1.0
        other_name = of_the_way(build, DEEP + INTERMEDIATE - label, bed)
        assert np.abs(np.log(other_name) / build.params["deep_sway_sd"] - way).max() > 1.0


def test_a_field_of_whose_beds_no_line_stands_is_a_field(
    little: Little, capillary_eye: Eye
) -> None:
    """With numbers that leave out every line the three beds have none, and the intermediate one
    not a node; nor does a fine capillary cross what a bed without a line leaves open, though
    the gaps of the deep bed are crossed by default. That is no error of a build: it has its
    side trees, its terminal ring and its crowns, and what lies of them on a way from an
    artery to a vein is a network of the format."""
    plan = copy.copy(little.build.plan)
    plan.params = {
        **plan.params,
        **dict(line_left_out=1.0, line_left_out_most=0.0, deep_line_left_out=1.0),
    }
    assert plan.params["deep_line_gap"] > 0.0
    build = capillaries._built(little.state, capillary_eye[1], *LITTLE_FIELD, plan=plan)
    interchange.validate(*build.result)
    assert len(build.beds[INTERMEDIATE].bed.x) == 0 < len(build.beds[DEEP].places.xy)
    for bed in build.beds.values():
        assert bed.bed.counts["left_out"] > 0 and bed.bed.counts["nodes_of_lines"] == 0
        assert bed.bed.of_place.all()
    trees = build.side_trees
    assert trees.record["pieces"] > 100 and trees.of_beds["crowns"]["nodes"] > 100
    roles = set(build.result[1]["role"].tolist())
    assert RING in roles and roles & {ARTERIOLE, VENULE}


###########################################
# Far from the fovea                      #
###########################################


def test_two_fields_far_from_the_fovea_hold_the_same_crowns_and_the_same_tissue(
    far_out: dict[tuple[float, float], FarOut],
) -> None:
    """Two fields that overlap hold the same pieces where both save tissue, to the last bit. A
    crown follows from the feet about its own, so a field is told those that lie outside its
    box: every foot that lies in the built boxes of both has one crown, node for node, those
    whose neighbours lie in one of the two alone among them."""
    one, other = (far_out[centre] for centre in WHERE_A_BED_ENDS)
    found = same_tissue(one.network, other.network)
    assert found["pieces"] > 2_000 and found["whole_strands"] > 300
    assert not len(found["alone"]), first_alone(found["alone"])
    assert found["whole_under_two_numbers"] == 0 and found["grid"][0]
    both = set(one.crowns) & set(other.crowns)
    assert len(both) > 10 and len(both) < min(len(one.crowns), len(other.crowns))
    for name in both:
        assert np.array_equal(one.crowns[name], other.crowns[name]), name
    # some of them stand so near to the border of a box that a foot outside it can say what
    # stands there, and have more than one branch
    x0, x1 = one.box[1] - bed_params.PARAMS["crown_longest"], one.box[1]
    near = [name for name in both if x0 < one.crowns[name][0, 0] <= x1]
    assert len(near) > 2 and max(len(one.crowns[name]) for name in near) > 50


def test_the_lines_of_a_bed_know_their_edge_in_a_box_that_is_far_from_the_fovea(
    capillary_eye: Eye,
) -> None:
    """The lines of every bed lean round the fovea over some millimetres, and how far outside
    the inner edge of the deep bed its lines begin is said by parameters: either reaches
    farther than the 0.75 mm within which a box applies the rules of the fovea. The lines are
    told their edge in every box all the same: two fields that overlap, of which one applies
    those rules and the other does not, hold the same pieces where both save tissue."""
    params = {"side_trees": 1, "deep_edge_farther": 0.5, "deep_edge_wide": 0.5}
    plan = wiring.eye_plan(*capillary_eye, params)
    with np.errstate(all="raise"):
        near, beyond = (
            capillaries._built(*capillary_eye, centre, 1.0, params=params, plan=plan)
            for centre in ((3.72, 0.0), (3.76, 0.0))
        )
    assert near.fields.near_fovea and not beyond.fields.near_fovea
    found = same_tissue(near.result, beyond.result)
    assert found["pieces"] > 10_000
    assert not len(found["alone"]), first_alone(found["alone"])


def held_against_asked(field: FarOut, bed: int) -> tuple[np.ndarray, ...]:
    """In cells of 0.05 mm of what a field saves: how much of a bed its network holds there,
    how much is asked of the bed (mm per mm^2), and how far the cells lie from the fovea."""
    nodes, segments = field.network[0], field.network[1]
    half, cell = 0.5 + bed_params.PARAMS["margin"], 0.05
    count = int(round(2 * half / cell))
    at = nodes[["x", "y"]].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    of_the_bed = segments["bed"].to_numpy() == bed
    middle = 0.5 * (at[a] + at[b])[of_the_bed]
    long = np.hypot(*(at[a] - at[b]).T)[of_the_bed]
    held, _, _ = np.histogram2d(
        *(middle - np.array(field.centre)).T,
        bins=count,
        range=[(-half, half)] * 2,
        weights=long,
    )
    steps = -half + cell * (np.arange(count) + 0.5)
    x, y = np.meshgrid(field.centre[0] + steps, field.centre[1] + steps, indexing="ij")
    return held / cell**2, field.asked.length(bed, x, y), np.hypot(x, y)


def test_a_deeper_bed_thins_out_with_what_is_asked_of_it_and_ends(
    far_out: dict[tuple[float, float], FarOut],
) -> None:
    """Far from the fovea the layer model asks less and less of the intermediate bed, and where
    it asks less than ``least_length`` the bed has ended, as in every other field: no line of
    it stands there. Before that end it holds more than is asked, and less than two and a half
    times as much: its lines lie no farther from each other than the greater of
    ``line_between``, and the rule by which some of them are left out there takes away less
    than they have too much. The deep bed, of which more is asked, is there."""
    p = bed_params.PARAMS
    least, at_the_most = p["least_length"], p["middle_line_amount"] / p["line_between"][1]
    fields_there = [far_out[centre] for centre in WHERE_A_BED_ENDS]
    held, asked, far = (
        np.concatenate([part.ravel() for part in parts])
        for parts in zip(*(held_against_asked(one, INTERMEDIATE) for one in fields_there))
    )
    assert far.min() > 1.5 and held.sum() > 0.0
    # a course strays from its line by some micrometres, a cell is 0.05 mm wide, and the
    # length asked for changes by less than 3 mm per mm^2 on a mm
    ended, thin = asked < least - 0.35, (asked >= least + 0.15) & (asked < 0.9 * at_the_most)
    assert ended.mean() > 0.1 and thin.mean() > 0.2
    assert not held[ended].any()
    told, stands = asked[thin].mean(), held[thin].mean()
    print(f"asked {told:.1f} mm per mm^2 of the intermediate bed, and it holds {stands:.1f}")
    assert told < stands < 2.5 * told

    beyond = far_out[BEYOND_THE_END]
    held, asked, _ = held_against_asked(beyond, INTERMEDIATE)
    assert asked.max() < least and not held.any()
    held, asked, _ = held_against_asked(beyond, DEEP)
    assert asked.min() > least and 0.5 < held.mean() / asked.mean() < 2.0


@pytest.mark.parametrize("centre", (*WHERE_A_BED_ENDS, BEYOND_THE_END))
def test_a_field_is_whole_where_a_deeper_bed_has_ended(
    far_out: dict[tuple[float, float], FarOut], centre: tuple[float, float]
) -> None:
    """Where the intermediate bed ends the capillaries that would come down to it do not end in
    the open: in the field proper no vessel but a drawn one ends blind and none lies on no way
    from a drawn artery to a drawn vein. The network is one of the format."""
    network = far_out[centre].network
    interchange.validate(*network)
    found = capillary_anatomy.without_a_way(capillary_anatomy.network(*network))
    assert found["vessels"] > 300
    assert found["blind_ends"] == found["on_no_way"] == found["islands"] == 0


###########################################
# What is refused                         #
###########################################


def like(name: str) -> str:
    """The default of a parameter, as a refusal gives it."""
    return f"like {bed_params.PARAMS[name]}"


# A value for a parameter with which no field with side trees is built, and how the refusal
# begins: of the field, of its drawn vessels, of the trees, of the lines of its beds and of its
# crowns.
OF_THE_BEDS = "of the capillary beds is"
OF_THE_CROWN = "of the rule of the crowns of the deep bed is"
OF_THE_DRAINAGE = "of the rule of the drainage of the deep bed is"
OF_THE_WAYS = "of the rule of the ways of the deep bed is"
A_REACH = 3 * 0.5 + bed_params.PARAMS["crown_clear"] + A_FOOT_BESIDE
REFUSED: list[tuple[str, Any, str]] = [
    ("tree_piece", 0.018, f"'tree_piece' {OF_THE_BEDS} at most 0.017 mm where a field is"),
    ("halo", 0.9, f"'halo' {OF_THE_BEDS} 0.9 mm, and a side tree reaches up to "),
    (
        "crown_longest",
        0.5,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and the crowns of the deep bed at a place follow from "
        f"the venules up to {A_REACH:.4g} mm from it (three times 'crown_longest', 0.5 mm, and "
        "'crown_clear', ",
    ),
    (
        "side_tree_farthest",
        1.51,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and a side tree reaches up to 1.51 mm",
    ),
    (
        "side_tree_waviness",
        1.01,
        f"'side_tree_waviness' {OF_THE_BEDS} a share from 0 to 1, "
        f"{like('side_tree_waviness')}; got 1.01",
    ),
    (
        "side_tree_waviness",
        -0.01,
        f"'side_tree_waviness' {OF_THE_BEDS} a share from 0 to 1, "
        f"{like('side_tree_waviness')}; got -0.01",
    ),
    (
        "side_tree_ring_lumen",
        0.0,
        f"'side_tree_ring_lumen' {OF_THE_BEDS} a number above 0, "
        f"{like('side_tree_ring_lumen')}; got 0.0",
    ),
    (
        "side_tree_ring_farther",
        0.51,
        f"'side_tree_ring_farther' {OF_THE_BEDS} a distance from 0 to 0.5 mm, "
        f"{like('side_tree_ring_farther')}; got 0.51",
    ),
    (
        "side_tree_ring_farther",
        -0.01,
        f"'side_tree_ring_farther' {OF_THE_BEDS} a distance from 0 to 0.5 mm, "
        f"{like('side_tree_ring_farther')}; got -0.01",
    ),
    (
        "side_tree_ring_broken",
        1.01,
        f"'side_tree_ring_broken' {OF_THE_BEDS} a share from 0 to 1, "
        f"{like('side_tree_ring_broken')}; got 1.01",
    ),
    (
        "side_tree_ring_broken",
        -0.01,
        f"'side_tree_ring_broken' {OF_THE_BEDS} a share from 0 to 1, "
        f"{like('side_tree_ring_broken')}; got -0.01",
    ),
    *(
        (name, value, f"'{name}' {OF_THE_BEDS} {what}, {like(name)}; got {value}")
        for name, value, what in (
            ("side_tree_pull_mm", 0.0, "a distance above 0 and of at most 0.5 mm"),
            ("side_tree_pull_mm", 0.51, "a distance above 0 and of at most 0.5 mm"),
            *(
                (
                    "side_tree_pull_um",
                    value,
                    "a distance from 0 um to 0.75 of 'side_tree_pull_mm' "
                    f"({PULLED_WITHIN} mm), so that what one branch does moves no place past "
                    "another",
                )
                for value in (-0.1, 751.0 * PULLED_WITHIN)
            ),
        )
    ),
    (
        "side_tree_pull_mm",
        0.5,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and where the branches draw a vessel follows from the "
        "branches up to 1.567 mm from it (three times 'side_tree_pull_mm', 0.5 mm, and the ",
    ),
    ("side_tree_knee_um", 0.0, f"'side_tree_knee_um' {OF_THE_BEDS} a lumen above 0 um"),
    ("side_tree_meander_um", 90.0, f"'side_tree_meander_um' {OF_THE_BEDS} 90.0: over waves"),
    (
        "side_tree_bend_within",
        -0.01,
        "'side_tree_bend_within' of the rule of the side trees is 0 or more; got -0.01",
    ),
    (
        "side_tree_bend_within",
        9.0,
        "'side_tree_bend_within' of the rule of the side trees is at most 1000 steps of a "
        "branch ('side_tree_step', ",
    ),
    *(
        (name, value, f"'{name}' {OF_THE_BEDS} {what}, {like(name)}; got {value}")
        for name, value, what in (
            ("middle_level_um", -1.0, "a depth from 0 to 50 um"),
            ("middle_level_um", 50.1, "a depth from 0 to 50 um"),
            ("middle_edge_farther", -0.01, "a distance from 0 to 0.5 mm"),
            ("middle_edge_farther", 0.51, "a distance from 0 to 0.5 mm"),
            ("deep_edge_farther", -0.11, "a distance from -0.1 to 0.5 mm"),
            ("deep_edge_farther", 0.51, "a distance from -0.1 to 0.5 mm"),
            ("deep_edge_wide", -0.01, "a distance from 0 to 0.5 mm"),
            ("deep_edge_wide", 0.51, "a distance from 0 to 0.5 mm"),
            ("deep_edge_rough", -0.01, "a distance from 0 to 0.5 mm"),
            ("deep_edge_rough", 0.51, "a distance from 0 to 0.5 mm"),
            ("deep_points_from_edge_mm", -0.01, "a distance from 0 to 0.5 mm"),
            ("deep_points_from_edge_mm", 0.51, "a distance from 0 to 0.5 mm"),
            ("deep_crowns_from_edge_mm", -0.01, "a distance from 0 to 0.5 mm"),
            ("deep_crowns_from_edge_mm", 0.51, "a distance from 0 to 0.5 mm"),
            ("deep_patch_sd", -0.1, "a spread from 0 to 5"),
            ("deep_patch_sd", 5.1, "a spread from 0 to 5"),
            ("deep_rim_wider", -0.1, "a number from 0 to 5"),
            ("deep_rim_wider", 5.1, "a number from 0 to 5"),
            ("deep_rim_wider_mm", 0.0, "a distance above 0 mm"),
            ("deep_sway_sd", -0.1, "a spread from 0 to 5"),
            ("deep_sway_sd", 5.1, "a spread from 0 to 5"),
            *(
                (
                    "deep_held_um",
                    value,
                    "two lumens above 0 um, the second no less than the first",
                )
                for value in ((0.0, 12.0), (-3.0, 12.0), (12.0, 3.0))
            ),
            ("superficial_patch_sd", -0.1, "a spread from 0 to 5"),
            ("superficial_patch_sd", 5.1, "a spread from 0 to 5"),
            ("middle_patch_sd", -0.1, "a spread from 0 to 5"),
            ("middle_patch_sd", 5.1, "a spread from 0 to 5"),
            *(
                (
                    "middle_patch_lumens",
                    value,
                    "a number above 0 and of at most 1, and one from 1 up",
                )
                for value in ((0.0, 1.5), (1.1, 1.5), (0.2, 0.9))
            ),
            ("crown_venule", 0.0, "a number above 0"),
            ("crown_venule", -1.6, "a number above 0"),
            ("pathway_lumen", 0.0, "a number above 0"),
            *(
                (name, value, "two wavelengths above 0 mm, the shorter first")
                for name in (
                    "middle_level_lengths",
                    "superficial_patch_lengths",
                    "middle_patch_lengths",
                    "deep_edge_lengths",
                    "deep_patch_lengths",
                    "deep_sway_lengths",
                )
                for value in ((0.6, 0.5), (0.0, 0.5))
            ),
        )
    ),
    ("crown_arms", (6, 33), f"'crown_arms' {OF_THE_CROWN} two whole numbers of at most 32"),
    ("crown_fans", 1.01, f"'crown_fans' {OF_THE_CROWN} a share from 0 to 1; got 1.01"),
    ("crown_clear", 0.009, f"'crown_clear' {OF_THE_CROWN} at least one step (0.01 mm)"),
    (
        "crown_free",
        0.0,
        f"'crown_free' {OF_THE_CROWN} long enough for a branch to come clear of the place that "
        "it leaves ('crown_clear', ",
    ),
    ("crown_shortest", 0.9, f"'crown_shortest' {OF_THE_CROWN} not above 'crown_longest'"),
    ("deep_drain_power", 1.1, f"'deep_drain_power' {OF_THE_DRAINAGE} a power from 0 to 1"),
    ("deep_drain_unit", 0.0, f"'deep_drain_unit' {OF_THE_DRAINAGE} above 0; got 0.0"),
    ("deep_drain_held", (1.6, 0.6), f"'deep_drain_held' {OF_THE_DRAINAGE} "),
    (
        "downhill_from_mm2",
        0.0018,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and whether a line of the deep bed runs at a place "
        "follows from the ways up to 1.573 mm from it ('downhill_from_mm2', 0.0018 mm^2, at "
        "the inner edge 'downhill_from_edge' times as much, 2.5)",
    ),
    (
        "downhill_from_edge",
        3.0,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and whether a line of the deep bed runs at a place "
        "follows from the ways up to 1.658 mm from it ('downhill_from_mm2', 0.0016 mm^2, at "
        "the inner edge 'downhill_from_edge' times as much, 3.0)",
    ),
    (
        "downhill_from_edge",
        0.9,
        f"'downhill_from_edge' {OF_THE_WAYS} a number from 1 to 20; got 0.9.",
    ),
    (
        "downhill_around",
        0.1,
        f"'downhill_around' {OF_THE_WAYS} a share from 0.2 to 1; got 0.1.",
    ),
    (
        "downhill_around_edge",
        1.1,
        f"'downhill_around_edge' {OF_THE_WAYS} a share from 0.2 to 1; got 1.1.",
    ),
    ("downhill_from_mm2", 0.021, f"'downhill_from_mm2' {OF_THE_WAYS} at most 0.02 mm^2"),
    (
        "downhill_from_mm2",
        1e-9,
        f"'downhill_from_mm2' {OF_THE_WAYS} 0, or at least 8 cells of the lattice of the lines, "
        "0.0002 mm^2; got 1e-09",
    ),
    ("downhill_road", 1.1, f"'downhill_road' {OF_THE_WAYS} a share from 0 to 1; got 1.1"),
    ("downhill_reach", 0.0, f"'downhill_reach' {OF_THE_WAYS} above 0; got 0.0"),
    ("downhill_weak", 3.1, f"'downhill_weak' {OF_THE_WAYS} at most 3 mm; got 3.1"),
    ("downhill_weak_mm", (1.2, 0.3), f"'downhill_weak_mm' {OF_THE_WAYS} two finite numbers"),
    (
        "downhill_weak_mm",
        (0.3, 101.0),
        f"'downhill_weak_mm' {OF_THE_WAYS} two lengths of at most 100 mm; got (0.3, 101.0)",
    ),
    ("downhill_edge_mm", 0.0, f"'downhill_edge_mm' {OF_THE_WAYS} above 0; got 0.0"),
    (
        "downhill_edge_mm",
        3.1,
        f"'downhill_edge_mm' {OF_THE_WAYS} from 0.001 to 3 mm; got 3.1",
    ),
    ("deep_line_lumen", 0.0, "'deep_line_lumen' of the rule of a bed in lines is above 0"),
    ("middle_line_lean", -1.0, "'middle_line_lean' of the rule of a bed in lines is 0 or"),
    (
        "deep_line_edge_between",
        0.5,
        "'deep_line_edge_between' of the rule of a bed in lines is not outside the distances "
        "of the bed ('line_between', ",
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
        "'line_dive_every' of the rule of a bed in lines is 0 or at least one cell "
        "('line_cell'",
    ),
    ("line_tip_mm", 0.6, "'line_tip_mm' of the rule of a bed in lines is at most 0.5 mm"),
    ("line_edge_calm", 1.1, "'line_edge_calm' of the rule of a bed in lines is from 0 to 1"),
    (
        "line_edge_calm_mm",
        0.0,
        "'line_edge_calm_mm' of the rule of a bed in lines is above 0",
    ),
    (
        "deep_line_edge_calm",
        -0.1,
        "'deep_line_edge_calm' of the rule of a bed in lines is 0 or more; got -0.1",
    ),
    *(
        (first + name, value, f"'{first + name}' of the rule of a bed in lines is {what}")
        for first in ("line_", "deep_line_")
        for name, value, what in (
            ("lumen_along", -0.01, "0 or more; got -0.01"),
            ("lumen_along", 0.51, "at most 0.5 mm; got 0.51"),
            ("lumen_tie", 0.0, "above 0; got 0.0"),
            ("lumen_tie", 5.1, "at most 5 times that of a line; got 5.1"),
            ("gap", 0.39, "0 or at least 0.4 of the distance of the lines; got 0.39"),
        )
    ),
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
    vessels that arrive inside the declared outline or more than 0.5 mm outside it; crowns that
    reach so far that a halo does not hold the venules from which they follow; branches that
    draw their vessel so far, over so short a way, that one of them would move places past
    each other, and corners so wide that a halo does not hold the branches from which they
    follow; an intermediate bed that goes up and down by more than 50 um or whose lumens are
    held between numbers of which none is 1 or between, lines of the deep bed that begin
    inside its edge or more than 0.5 mm outside it, vessels of that bed that are narrower at
    the edge than elsewhere, two bounds of a lumen that are turned or 0, waves that are turned
    and a venule without a lumen; and every number that the rule of the drawn vessels, that of
    the trees, that of the lines of a bed, that of the crowns, that of the ways or that of the
    drainage refuses, with the names of the numbers of these rules given as those of their
    parameters; and a line that begins where so much has come together that a halo does not
    hold what lies upstream of it. Without
    side trees none of them is asked, and the same value is taken."""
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


def test_a_halo_holds_what_a_corner_a_lumen_and_a_way_read(
    capillary_eye: Eye,
) -> None:
    """With small trees and small crowns a field may have a small halo, but none below three
    times ``side_tree_pull_mm`` and the beginning of a branch, 0.067 mm with the pieces of the
    defaults, below three times the distance over which the strands of a line share their
    lumens, in whichever bed, below the way of as many cells as have to drain through one for a
    line to run there at the inner edge, where it takes the most, from corner to corner, and the
    0.3 mm over which directions are smoothed, or, where the vessels of the deep bed are wider for what drains through them, below the 1.5
    mm that this was seen to follow from. It is refused by its own name, with the number that
    asks for more, and one that is just as wide is taken."""
    small = {
        **WITH_SIDE_TREES,
        **{name: value for name, value in LITTLE_PARAMS.items() if name != "margin"},
        **dict(side_tree_pull_mm=0.05, line_lumen_along=0.0, deep_line_lumen_along=0.0),
        "deep_drain_power": 0.0,
    }
    for changed, reads, words in (
        ({"side_tree_pull_mm": 0.15}, 0.517, "three times 'side_tree_pull_mm', 0.15 mm"),
        ({"line_lumen_along": 0.18}, 0.54, "'line_lumen_along' or 'deep_line_lumen_along'"),
        (
            {"deep_line_lumen_along": 0.2},
            0.6,
            "'line_lumen_along' or 'deep_line_lumen_along'",
        ),
        (
            {"downhill_from_mm2": 0.0016, "downhill_from_edge": 1.0},
            0.3 + math.sqrt(2.0) * 0.005 * 64,
            "('downhill_from_mm2', 0.0016 mm^2, at the inner edge 'downhill_from_edge' times as "
            "much, 1.0)",
        ),
        (
            {"downhill_from_mm2": 0.0011, "downhill_from_edge": 1.51},
            0.3 + math.sqrt(2.0) * 0.005 * 67,  # 44 cells, and 66.44 at the edge
            "('downhill_from_mm2', 0.0011 mm^2, at the inner edge 'downhill_from_edge' times as "
            "much, 1.51)",
        ),
        ({"deep_drain_power": 0.01}, 1.5, "drains through it ('deep_drain_power' 0.01)"),
    ):
        asked = {**small, **changed}
        with pytest.raises(ValueError) as refused:
            capillaries.check_parameters({**asked, "halo": reads - 0.001})
        said = str(refused.value)
        assert said.startswith("Parameter 'halo' of the capillary beds is") and words in said
        assert f"{reads:.4g} mm" in said
        assert capillaries.check_parameters({**asked, "halo": reads + 1e-9}) is None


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
    tree reaches or that a crown reads, a share of the waviness of 0 and of 1, a terminal ring
    of which nothing or all is broken and vessels that arrive on the declared outline or 0.5
    mm outside it, deeper beds that go neither up nor down and whose edge and lumens are even,
    vessels that nothing makes wider at the edge, for what drains or along their way, two
    bounds of a lumen that are one number or that hold every vessel, no bend and no calm of the
    lines, lines that do not stray at all at the inner edge, branches that do not draw their
    vessel or as far as one may, lines whose strands have nothing in common or as much as may
    be, a deep bed without ways or with lines that begin as late as the halo allows, ways to
    which all crowns are alike, and the defaults. The door of the parameters builds nothing and
    returns nothing: no plan is made, no drawn vessel is cut, no forest and no crown is grown,
    no way is looked for and no bed is laid or grown."""
    state, _ = capillary_eye

    def not_to_be_asked(*given: Any, **more: Any) -> None:
        raise AssertionError("the door of the parameters builds nothing")

    for module, name in (
        (wiring, "eye_plan"),
        (wiring, "drawn_with_side_trees"),
        (fields, "drawn"),
        (side_trees, "grow"),
        (crowns, "grow"),
        (downhill, "towards_the_feet"),
        (lines, "lay"),
        (beds, "grow_bed"),
    ):
        monkeypatch.setattr(module, name, not_to_be_asked)
    assert LONGEST_DRAWN_PIECE == capillaries._LONGEST_PIECE_UNDER_TREES
    farthest = bed_params.PARAMS["side_tree_farthest"]
    even = {"crown_longest": 0.25, "deep_line_lumen_along": 0.25}
    little_ones = {**even, "deep_drain_power": 0.0, "downhill_from_edge": 1.0}
    of_crowns = 3.0 * 0.25 + bed_params.PARAMS["crown_clear"] + A_FOOT_BESIDE
    for taken in (
        {},
        capillaries.parameters(WITH_SIDE_TREES),
        {"tree_piece": LONGEST_DRAWN_PIECE},
        {"halo": farthest, **little_ones},
        {"halo": 1.0, "side_tree_farthest": 1.0, **little_ones},
        {"halo": 1.5, "side_tree_farthest": 1.0, **even},
        {"halo": of_crowns, "side_tree_farthest": of_crowns, **little_ones},
        {"middle_level_um": 0.0, "deep_edge_rough": 0.0, "deep_patch_sd": 0.0},
        {"deep_rim_wider": 0.0, "deep_drain_power": 0.0, "deep_sway_sd": 0.0},
        {"deep_rim_wider": 5.0, "deep_drain_power": 1.0, "deep_sway_sd": 5.0},
        {"deep_held_um": (5.0, 5.0)},
        {"deep_held_um": (0.1, 100.0)},
        {"middle_level_um": 50.0, "deep_edge_farther": 0.0, "crown_trunks": 0.0},
        {"deep_points_from_edge_mm": 0.0, "deep_crowns_from_edge_mm": 0.0},
        {"deep_points_from_edge_mm": 0.5, "deep_crowns_from_edge_mm": 0.5},
        {"side_tree_waviness": 0.0, "side_tree_ring_broken": 0.0},
        {"side_tree_waviness": 1.0, "side_tree_ring_broken": 1.0},
        {"side_tree_bend_within": 0.0, "line_edge_calm": 0.0},
        {"line_edge_calm": 1.0, "deep_line_edge_calm": 1.0, "line_edge_calm_mm": 0.01},
        {"side_tree_ring_farther": 0.0},
        {"side_tree_ring_farther": 0.5},
        {"side_tree_pull_um": 0.0},
        {"side_tree_pull_um": 90.0, "side_tree_pull_mm": 0.12},
        {"side_tree_pull_mm": 0.47},
        {"line_lumen_along": 0.0, "line_lumen_tie": 1.0},
        {"line_lumen_along": 0.5, "line_lumen_tie": 5.0, "deep_line_lumen_along": 0.5},
        {"downhill_from_mm2": 0.0},
        {"downhill_from_mm2": 0.001675},
        {"downhill_from_mm2": 0.0042, "downhill_from_edge": 1.0},
        {"downhill_around": 0.2, "downhill_around_edge": 1.0},
        {"downhill_road": 1.0, "downhill_weak": 0.0, "downhill_weak_mm": (0.5, 0.5)},
        {"downhill_road": 0.0, "downhill_reach": 3.0, "downhill_weak": 3.0},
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
    is kept at every node of the solve that is no root to 1e-7 of what passes through it, or
    to the last digits of the pressures: a flow is the difference of two pressures times a
    conductance, and where little blood runs that has fewer digits than they have. The trees
    have the pressures that follow from the places and the lumens with which they are drawn:
    those of the plan, thinned towards the ends from which side trees go on, and not those of
    the node table; and from one row to the next they go by the share of the length of the
    segment, which the corners at the branches leave as it is, falling along an artery and
    along a vein as the blood runs. A part that reaches no node of a kept vein in what is
    saved has no flow and is counted: such parts lie at the border of what the field saves,
    and none lies in the field proper."""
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
    pressure, long = nodes["pressure"].to_numpy(), length_in_space(nodes, segments)
    solved = np.flatnonzero(made & known)
    conductance = conducts(
        segments["radius"].to_numpy()[solved], long[solved], OF_THE_BEDS_BLOOD
    )
    of_a_piece = conductance * np.maximum(pressure[a[solved]], pressure[b[solved]])
    digits = np.zeros(len(nodes))
    np.add.at(digits, a[solved], np.finfo(float).eps * of_a_piece)
    np.add.at(digits, b[solved], np.finfo(float).eps * of_a_piece)
    kept_to = np.maximum(1e-7 * through, 16.0 * digits)
    assert (np.abs(leaving[inner]) <= kept_to[inner]).all()
    assert (kept_to[inner] <= 1e-7 * through[inner]).mean() > 0.95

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

    # between two rows: by the share of the straight segment on which a node was laid
    on, at = segments["tree_segment"].to_numpy(), on_the_plan(field)
    above = table["parent"].to_numpy()
    of_the_nodes = nodes["pressure"].to_numpy()
    only = np.bincount(np.r_[a[~made], b[~made]], minlength=len(nodes)) == 2
    for end in (a, b):
        between = np.flatnonzero(~made & (row[end] < 0) & only[end])
        low, node = on[between], end[between]
        begin = np.array([plan.x[above[low]], plan.y[above[low]]]).T
        way = np.array([plan.x[low], plan.y[low]]).T - begin
        share = ((at[node] - begin) * way).sum(axis=1) / (way**2).sum(axis=1)
        expected = (1.0 - share) * as_drawn[above[low]] + share * as_drawn[low]
        assert len(between) > 200
        assert of_the_nodes[node] == pytest.approx(expected, abs=1e-9)
    # a kept piece runs away from the root, and the pressure falls from the arterial root and
    # to the venous one
    fall = (of_the_nodes[a] - of_the_nodes[b])[~made]
    of_an_artery = segments["kind"].to_numpy()[~made] == ARTERY
    assert (fall[of_an_artery] > 0.0).mean() > 0.98 and (
        fall[~of_an_artery] < 0.0
    ).mean() > 0.98


def test_two_fields_with_side_trees_hold_the_same_tissue(
    field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """A second field of the eye that overlaps the small field, built with side trees in a
    process of its own, holds the pieces of the small field where both save tissue: every
    piece is in both with its two ends and its lumen to the last bit and with its labels, the
    pieces of the side trees and the lines between them among them, no strand that both hold
    whole has two numbers, the layer grids agree and both give the same terminal ring. That
    process is given no plan: it moves the drawn vessels of the eye and grows its forest for
    itself, so the vessels and the trees of an eye are the same from every
    process, and a field takes from them what its own box holds."""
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
    winds = other[2]["drawn"]["meander"]
    assert winds == field.result[2]["drawn"]["meander"] and winds["farthest_mm"] > 0.0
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
    saves the network that it saves with the default halo of 1.5 mm: the wider box keeps more
    trees, has more parts of trees without their foot, grows more crowns and lays more lines,
    and every node and every piece that the field saves is the same to the last bit, but for
    the lumens of a few vessels of the deep bed at the border of what is saved. A vessel of
    that bed is the wider the more of the bed drains through it, and what does can come from
    where the lines differ, up to a mm inside the border of the box in which they are laid. So
    at most one piece in a thousand has another lumen, by at most 2 %, and none of them lies in
    the field proper.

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
    lumen, by_default = (made[1]["radius"].to_numpy() for made in (wide, default))
    tables_are_the_same((wide[0], wide[1].assign(radius=by_default), *wide[2:]), default)
    other = np.flatnonzero(lumen != by_default)
    print(f"{len(other)} of {len(lumen)} pieces have another lumen")
    assert len(other) <= len(lumen) / 1_000
    assert lumen[other] == pytest.approx(by_default[other], rel=0.02)
    assert (default[1]["bed"].to_numpy()[other] == DEEP).all()
    for end in ("a", "b"):
        at = default[0].iloc[default[1][end].to_numpy()[other]]
        beside = [np.abs(at[name].to_numpy() - of) for name, of in zip("xy", centre)]
        assert (np.maximum(*beside) > side / 2.0).all()
    for entry in ("saved_length_mm", "saved_share", "left_saved"):
        assert wide[2]["removed"][entry] == default[2]["removed"][entry], entry
    mine, theirs = default[2]["side_trees"], wide[2]["side_trees"]
    assert theirs["forest"] == mine["forest"]
    for name in ("lines", "lines_of_the_intermediate_bed", "lines_of_the_deep_bed"):
        assert theirs[name]["pieces_kept"] > mine[name]["pieces_kept"], name
    assert theirs["crowns"]["feet"] > mine["crowns"]["feet"]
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
    "whole": "0cd4429a8975f8371b66a94c62c067ec4769edf824061f1f56f1780320a6ddac",
    "nodes": 38333,
    "pieces_by_role": [1169, 267, 2513, 3131, 519, 117, 0, 28127, 230, 0, 1132, 2835],
    "length_by_bed_mm": [13.4664094, 145.411111, 59.4366478, 121.426079, 38.8988616],
    "radius_by_role_um": [
        15.7604371,
        6.4840049,
        5.09983135,
        4.4431595,
        3.55706917,
        3.59723972,
        0.0,
        3.49793138,
        3.99995211,
        0.0,
        3.21478995,
        3.25489748,
    ],
}
# ``sampled`` of that field: two pieces of every role, the places of their nodes to a
# tenth of a nanometre and their lumens to a tenth of a femtometre.
PIECES_OF_THE_SMALL_FIELD_WITH_SIDE_TREES = """
+0.8109757243 -0.4065503893 +0.0197222541 +0.8059790642 -0.3941651244 +0.0197222541 0.0137222540889 0 1 1
+1.3402701919 +0.2359028230 +0.0298278179 +1.3334978079 +0.2249605520 +0.0296726621 0.0124002071639 0 1 2
+0.5709614136 +0.7056154420 +0.0255134520 +0.5644275731 +0.7021437830 +0.0257503913 0.0057329192236 1 1 2
+1.0627048808 -0.7946298391 +0.0187992333 +1.0543755585 -0.7900524325 +0.0186696241 0.0111935850039 1 1 1
+0.2518533397 -1.4251219057 +0.0610867824 +0.2585486386 -1.4208234496 +0.0632654053 0.0038679997033 2 1 1
+0.7129931257 -0.0966822094 +0.0427481792 +0.7178566027 -0.1030383415 +0.0460022181 0.0047686239995 2 1 1
+0.8343357937 -1.4775545926 +0.0383445797 +0.8344124747 -1.4858679541 +0.0361490565 0.0045497597627 3 1 2
+1.3012182449 -0.9116092314 +0.1459798402 +1.3106893967 -0.9129180943 +0.1474545138 0.0027500000000 3 3 2
+0.5337654938 -1.0398758679 +0.1464072746 +0.5450568465 -1.0465398191 +0.1424571092 0.0030557197656 4 4 1
+0.9519492701 -0.7730281075 +0.1308341324 +0.9597018641 -0.7819011576 +0.1284292730 0.0030557197656 4 4 1
+0.5279086614 +0.6895747669 +0.1354398903 +0.5300534506 +0.6960714186 +0.1453518541 0.0040227196915 5 4 2
+1.4186589054 -0.8524697745 +0.0339086401 +1.4198911322 -0.8512134252 +0.0450464184 0.0033844997404 5 4 2
+0.4735713086 +0.0758331391 +0.0123772093 +0.4767916293 +0.0863309795 +0.0127226524 0.0045164872688 7 1 3
+1.1489930131 -1.1280641745 +0.1188731220 +1.1532600642 -1.1220820665 +0.1171521344 0.0027500000000 7 2 3
-0.0521266666 +0.3848805119 +0.0102915284 -0.0427735843 +0.3855715195 +0.0112084810 0.0042971083366 8 1 3
+0.2197725175 +0.3120200171 +0.0079826141 +0.2247123614 +0.3038237798 +0.0066622495 0.0040001858262 8 1 3
+1.2712847843 -1.4945804958 +0.0228819054 +1.2802120114 -1.4897321397 +0.0228948899 0.0039762548535 10 0 3
+1.5491195005 -0.5941735691 +0.0351888704 +1.5515491111 -0.5840411456 +0.0435321046 0.0030615537408 10 0 3
+0.5670498155 +0.3917195101 +0.0698416000 +0.5670498155 +0.3917195101 +0.0803086692 0.0027169113916 11 4 3
+1.1752404515 -0.5685775856 +0.0719090369 +1.1769238269 -0.5766351444 +0.0816760467 0.0030076793820 11 4 3
"""


def test_the_small_field_with_side_trees_is_the_field_that_is_pinned(
    field: Any, capillary_eye: Eye
) -> None:
    """The small field with side trees is held as it is, so that a change of what a field
    with side trees is, is seen: the drawn vessels under side trees, the forest of the eye
    and its lumens, the trees that the box keeps and their depth, the terminal ring on the
    line from arrival to arrival, the lines of the three beds, the crowns of the deep one, and
    what every later step makes of all of it.

    Where numpy computes as it did when the numbers were taken and the eye that is grown here
    is the eye of that machine in every digit of its node table
    (``THE_EYE_OF_THE_SMALL_FIELD``), every count is the pinned one, lengths and lumens are
    the pinned ones to their last stored digit, every stored piece is in the field and the
    hash of what is whole in it is the stored one. Everywhere else the field is held within
    tolerances: its nodes, its pieces by role, its length by bed and the mean lumen of every
    role near the pinned ones, and of the stored pieces, two of every role, all but two at
    most in it.

    The tolerances are wider than twice the most by which the field moved in trials on the
    machine of the pin. No other machine was at hand: the trials imitate one. In six of them
    the node table of the eye had other last digits; or, in the modules of the beds, a fifth
    of the numbers that numpy's exponentials, logarithms, powers, sines, cosines, hypotenuses
    and arc tangents gave was moved by its last digit, and the filtered noise of the lines by
    the last digit of its largest number; or both. In four more the node table had one node
    less as well, drawn at random in and about the field, since the path of a vessel can have
    a node more or less where another library computes it. The field had 44,834 nodes then.
    In nine of the ten the side trees, the crowns and the lines stayed as they were, piece for
    piece; the bed of the nerve fibre layer, which is grown, and a few capillaries between beds
    were others, by at most 11 nodes, 10 pieces of a role and 0.13 mm. One moved farther, in
    which a vein of 39 um had lost the node: 937 pieces of 47,219 were others, and it had 20
    nodes, 8 pieces of a role and 0.32 mm of a bed less, and another mean lumen of a role by
    5e-4 of itself. All stored pieces were in every one. In twenty trials on fields whose two
    deeper beds were grown one had moved by 96 nodes, 63 pieces of a role, 1.3 % of the length
    of a bed and 4.4e-3 of a lumen. That is an imitation and no bound: how far the field of
    another library lies from the pinned one was not measured."""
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
    assert len(stored) == 2 * np.count_nonzero(by_role) == 20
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
