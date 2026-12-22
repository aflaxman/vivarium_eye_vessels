"""Side trees of drawn vessels (``retina/side_trees.py``), on tissue that is made up here.

The module is given drawn vessels as plain arrays, the key of an eye, a mask and a box,
and returns a forest. Nearly every test below hands it vessels that are drawn by hand:
an arterial trunk with a branch and a twig, a venous trunk with a branch that crosses the
arterial trunk, and a disc in which nothing may stand. What a rule decides is then
counted here a second time, node by node and with arithmetic of this file: where a tree
leaves its vessel, the order and the names of the rows, the distances that the two kinds
keep, that no piece crosses another, how far a node lies along its tree and how much
tree lies beyond it. The lumens and the two cuts are held on forests that are written
out by hand, as mappings of arrays, where a tree can be given what growth never gives
it. One test grows the forest of a grown eye, the eye that the session keeps for the
fields of the capillary beds: of that forest nothing is pinned.

The growth of a forest is sums, differences, products, quotients, square roots and
hashes of 64-bit numbers, so two forests of made-up vessels are held as they are, each
by a digest (``THE_FOREST_OF_THE_TESTS``, ``THE_FOREST_OF_TWO_STRAIGHT_VESSELS``). The
lumens take a cube root of the numerical library and are compared to twelve digits
where a cube root enters them.

The forests of this file are grown while numpy raises wherever it would warn, as it does
in a simulation and in a run of all tests; one test grows a forest a second time while
numpy says nothing, and holds the two to each other.
"""

import ast
import dataclasses
import hashlib
import math
import random
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable, Iterator

import numpy as np
import pytest
from scipy.spatial import cKDTree

import vivarium_eye_vessels
from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import fields, plexus, side_trees, tissue, wiring
from vivarium_eye_vessels.retina.tissue import Box

ARTERY, VEIN = retina.ARTERY, retina.VEIN
Drawn = dict[str, np.ndarray]
Vessel = tuple[int, float, tuple[tuple[float, float], ...]]

# The eye of the made-up tissue, the box that holds it (x0, x1, y0, y1 in mm) and a disc
# in which no tree may stand: the x and the y of its centre and its radius.
KEY = tissue.seed_key(2026)
BOX: Box = (-0.3, 2.6, -0.7, 1.5)
ZONE = (0.45, 0.65, 0.25)
# The vessels of the made-up tissue: the vessel type, the radius of the lumen in mm and
# the corners of the course from the end of the vessel to its root, or to the corner of
# an earlier vessel of its type at which it joins that vessel. The arterial trunk has a
# branch of 14 um and a twig of 8 um, which is too thin for a side tree; the branch of
# the vein crosses the arterial trunk.
VESSELS: tuple[Vessel, ...] = (
    (ARTERY, 0.016, ((0.25, 0.30), (1.2, 0.22), (1.8, 0.32), (2.35, 0.40))),
    (ARTERY, 0.007, ((0.75, -0.45), (1.2, 0.22))),
    (ARTERY, 0.004, ((2.05, -0.40), (1.8, 0.32))),
    (VEIN, 0.020, ((0.05, 1.05), (1.0, 0.95), (2.45, 1.10))),
    (VEIN, 0.009, ((1.75, -0.50), (1.0, 0.95))),
)
THE_TWIG = 0.004
# No drawn piece is longer, mm: the drawn vessels of a field come in such pieces.
PIECE = 0.012
RULE = side_trees.Rule()
PER_NODE = ("x", "y", "parent", "vtype", "name", "born", "tree", "along", "beyond")
PER_TREE = ("port_x", "port_y", "port_vtype", "port_tip")
NO_CROSSING = (
    "tree pieces of one kind",
    "tree pieces of two kinds",
    "a tree piece and a drawn piece of its kind",
    "a tree piece and a drawn piece of the other kind",
)

# The numbers of the rule, stated a second time: a number of the rule that is changed
# is changed here as well, and the forests that are held below are then other forests.
THE_NUMBERS_OF_THE_RULE = dict(
    step=0.010,
    pitch=0.025,
    jitter=0.5,
    served=0.055,
    served_drawn=0.030,
    pull=0.15,
    apart=0.06,
    straight=0.35,
    port_every=0.14,
    port_min_um=10.0,
    port_gap=0.05,
    lean=0.47,
    rounds=60,
    children=2,
    beyond_wall=0.012,
    tip_steps=2,
    forced_other=0.06,
    forced_own=0.004,
    own_wall=0.010,
    near=0.75,
    weak=0.2,
    back=-0.3,
    lumen_lo_artery=1.22,
    lumen_hi_artery=2.59,
    lumen_lo_vein=1.42,
    lumen_hi_vein=2.72,
    lumen_unit=0.025,
    lumen_port_share=0.9,
)
THE_STREAMS_OF_THE_TREES = dict(
    side_tree_ask=52020, side_tree_port=52021, side_tree_node=52022, side_tree_rank=52023
)

# The forest of the made-up tissue, held as it is: the SHA-256 of the places, the
# parents, the kinds and the names of its nodes, and its counts. The growth of a forest
# takes no function of the numerical library but the square root, so these are the same
# wherever a KD tree proposes the same neighbours. A change of the module that is not
# meant to change forests leaves all of it. When the rule is meant to change (a number
# of ``Rule``, a stream or a draw, the order or the arithmetic of a decision), every
# forest of every eye is another forest: the change says so, the digests and the counts
# of the two forests that are held here are measured again on their vessels and stored,
# and whatever was counted on the forest of an eye under the rule as it was is counted
# again. The two forests see a change of a rule only as far as their tissue comes to it,
# and cases by hand below hold rules that it does not come to. Known to be held by no
# test of this file, each a tie to the last bit that no forest of the tests has: that of
# equally near nodes a point pulls the one of the smaller name, that of two equally near
# drawn nodes the wall is that of the wider, that of two candidates or of two new nodes
# of equal rank both go, and that a point pulls no node which lies at its pull exactly.
THE_FOREST_OF_THE_TESTS: dict[str, Any] = dict(
    sha256="0ac384d5412367846abf0277bd855911c617b036d11ffab1f6c6ae4293d1aac1",
    nodes={ARTERY: 2603, VEIN: 3146},
    trees={ARTERY: 18, VEIN: 22},
    last_round=41,
    record=dict(
        drawn_nodes=651,
        drawn_pieces=649,
        barred_by_sends=0,
        candidates=56,
        candidates_at_ends=5,
        candidates_of_one_name=0,
        barred_by_the_place=2,
        refused_for_a_crossing=0,
        refused_for_a_crossing_alone=0,
        refused_for_a_crossing_alone_at_ends=0,
        lost_a_clash=14,
        trees=40,
        trees_at_ends=5,
        trees_at_sides=35,
        forced_nodes=121,
        asking_points_in_the_box=10208,
        asking_points_allowed=9891,
        asking_at_first={ARTERY: 8413, VEIN: 8454},
        rounds=60,
        tree_nodes=5749,
        still_asking={ARTERY: 689, VEIN: 668},
    ),
)
# A second forest that is held as it is: of an artery along y = 0 and a vein along
# y = 0.5, under the key of another eye and with nothing barred.
THE_FOREST_OF_TWO_STRAIGHT_VESSELS: dict[str, Any] = dict(
    seed=6001,
    box=(-0.5, 2.5, -1.0, 1.5),
    sha256="913daf19b477eedccf3bdd79286e6eeefc7512ed5f62d82ae8b4bc3de4edd434",
    nodes=4964,
    trees=25,
)
# One small tree, held by its parents: the tree that goes on from the end of an artery
# along y = 0 when no other node may send one, after five rounds.
THE_SMALL_TREE = (-1, 0, 1, 2, 3, 3, 4, 1, 4, 5, 6)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


def drawn_by_hand(vessels: tuple[Vessel, ...] = VESSELS, piece: float = PIECE) -> Drawn:
    """Vessels as the module takes them, drawn by hand: every course is cut into straight
    pieces of at most ``piece`` mm, ``a`` is the end of a piece away from the root and
    ``b`` the end towards it. A vessel whose last corner is a corner of an earlier
    vessel of its type joins that vessel there. The place of a node is one quotient, one
    product and one sum of 64-bit numbers, so it is the same on every machine."""
    x: list[float] = []
    y: list[float] = []
    radius: list[float] = []
    vtype: list[int] = []
    a: list[int] = []
    b: list[int] = []
    corner: dict[tuple[int, float, float], int] = {}
    for kind, half, corners in vessels:
        before = -1
        for number, (first, second) in enumerate(zip(corners[:-1], corners[1:])):
            long = math.sqrt((second[0] - first[0]) ** 2 + (second[1] - first[1]) ** 2)
            count = int(math.ceil(long / piece))
            for step in range(count):
                share = step / count
                x.append(first[0] + (second[0] - first[0]) * share)
                y.append(first[1] + (second[1] - first[1]) * share)
                radius.append(half)
                vtype.append(kind)
                node = len(x) - 1
                if step == 0:
                    corner[kind, first[0], first[1]] = node
                if before >= 0:
                    a.append(before)
                    b.append(node)
                before = node
            if number == len(corners) - 2:
                # the last corner: the root of the vessel, or the node that it joins
                joined = corner.get((kind, second[0], second[1]), -1)
                if joined < 0:
                    x.append(second[0])
                    y.append(second[1])
                    radius.append(half)
                    vtype.append(kind)
                    joined = len(x) - 1
                    corner[kind, second[0], second[1]] = joined
                a.append(before)
                b.append(joined)
    return {
        "x": np.array(x),
        "y": np.array(y),
        "radius": np.array(radius),
        "vtype": np.array(vtype, dtype=np.int64),
        "a": np.array(a, dtype=np.int64),
        "b": np.array(b, dtype=np.int64),
    }


def two_straight_vessels() -> Drawn:
    """An artery along y = 0 and a vein along y = 0.5, each 2 mm long in pieces of 10 um
    with its root at its right end; lumens of 30 um."""
    count = 201
    along = np.linspace(0.0, 2.0, count)
    pieces = np.arange(count - 1)
    a = np.concatenate([pieces, count + pieces])
    return {
        "x": np.concatenate([along, along]),
        "y": np.concatenate([np.zeros(count), np.full(count, 0.5)]),
        "radius": np.full(2 * count, 0.015),
        "vtype": np.repeat([ARTERY, VEIN], count),
        "a": a,
        "b": a + 1,
    }


def one_artery() -> Drawn:
    """An artery of 12 um along y = 0 from its end at the origin to its root at x = 1,
    in pieces of 10 um: node 0 is its end."""
    return drawn_by_hand(((ARTERY, 0.006, ((0.0, 0.0), (1.0, 0.0))),), piece=0.01)


def little() -> Drawn:
    """Two short vessels for the doors: an artery of six nodes, 0 to 5 from its end to
    its root, and a vein of six, 6 to 11."""
    return drawn_by_hand(
        (
            (ARTERY, 0.015, ((0.0, 0.0), (0.045, 0.0))),
            (VEIN, 0.015, ((0.0, 0.5), (0.045, 0.5))),
        ),
        piece=0.01,
    )


def only(drawn: Drawn, *nodes: int) -> np.ndarray:
    """For every drawn node whether it may send a tree: the nodes that are named may."""
    sends = np.zeros(len(drawn["x"]), dtype=bool)
    sends[list(nodes)] = True
    return sends


def outside_the_zone(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """Where a tree of the made-up tissue may stand: outside the disc."""
    dx, dy = px - ZONE[0], py - ZONE[1]
    return dx * dx + dy * dy > ZONE[2] * ZONE[2]


def everywhere(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.ones(len(px), dtype=bool)


def grown(drawn: Drawn, **given: Any) -> side_trees.Forest:
    """The forest of drawn vessels: under the key, the mask and the box of the made-up
    tissue unless others are given, and while numpy raises wherever it would warn."""
    key, allowed = given.pop("key", KEY), given.pop("allowed", outside_the_zone)
    box = given.pop("box", BOX)
    with np.errstate(all="raise"):
        return side_trees.grow(
            key,
            drawn["x"],
            drawn["y"],
            drawn["radius"],
            drawn["vtype"],
            drawn["a"],
            drawn["b"],
            allowed,
            box,
            **given,
        )


def forest_of_the_tests() -> side_trees.Forest:
    """The forest of the made-up tissue, with the numbers of the rule as they are."""
    return grown(drawn_by_hand())


def digest(forest: side_trees.Forest) -> str:
    """The SHA-256 of the places, the parents, the kinds and the names of the nodes of a
    forest, in the order of their rows."""
    told = hashlib.sha256()
    for column in (forest.x, forest.y, forest.parent, forest.vtype, forest.name):
        told.update(np.ascontiguousarray(column).tobytes())
    return told.hexdigest()


def counts(forest: side_trees.Forest) -> dict[str, Any]:
    """The counts of the growth of a forest, without the nodes of every round."""
    return {name: count for name, count in forest.record.items() if name != "grown_by_round"}


def same_forest(first: side_trees.Forest, second: side_trees.Forest) -> None:
    """Hold two forests to each other in every array, bit for bit, but for the number of
    a port in the arrays of the call that grew it, which is no name."""
    for entry in PER_NODE + PER_TREE:
        one, other = getattr(first, entry), getattr(second, entry)
        assert one.dtype == other.dtype and one.shape == other.shape, entry
        assert one.tobytes() == other.tobytes(), entry
    assert first.record == second.record


def in_another_order(drawn: Drawn, seed: int) -> tuple[Drawn, np.ndarray]:
    """The same vessels with their nodes and their pieces in another order, and for every
    node of before its number afterwards."""
    shuffle = np.random.default_rng(seed)
    order = shuffle.permutation(len(drawn["x"]))
    number = np.empty(len(order), dtype=np.int64)
    number[order] = np.arange(len(order))
    pieces = shuffle.permutation(len(drawn["a"]))
    other = {entry: drawn[entry][order] for entry in ("x", "y", "radius", "vtype")}
    other["a"], other["b"] = number[drawn["a"]][pieces], number[drawn["b"]][pieces]
    return other, number


def begins(forest: Any) -> tuple[np.ndarray, np.ndarray]:
    """Where the piece that ends at every node of a forest begins: at the port of its
    tree for a first node, at its parent for every other."""
    first, above = forest.parent < 0, np.maximum(forest.parent, 0)
    return (
        np.where(first, forest.port_x[forest.tree], forest.x[above]),
        np.where(first, forest.port_y[forest.tree], forest.y[above]),
    )


def meet(
    px: np.ndarray,
    py: np.ndarray,
    qx: np.ndarray,
    qy: np.ndarray,
    cx: np.ndarray,
    cy: np.ndarray,
    dx: np.ndarray,
    dy: np.ndarray,
) -> np.ndarray:
    """Whether the straight piece p-q and the straight piece c-d have a point in common,
    row by row, written for these tests: by the signs of four areas, and for two pieces
    on one line by their extents."""

    def side(
        ax: np.ndarray,
        ay: np.ndarray,
        bx: np.ndarray,
        by: np.ndarray,
        ex: np.ndarray,
        ey: np.ndarray,
    ) -> np.ndarray:
        return np.sign((bx - ax) * (ey - ay) - (by - ay) * (ex - ax))

    s1, s2 = side(px, py, qx, qy, cx, cy), side(px, py, qx, qy, dx, dy)
    s3, s4 = side(cx, cy, dx, dy, px, py), side(cx, cy, dx, dy, qx, qy)
    on_one_line = (s1 == 0) & (s2 == 0) & (s3 == 0) & (s4 == 0)
    overlap = (np.maximum(px, qx) >= np.minimum(cx, dx)) & (
        np.maximum(cx, dx) >= np.minimum(px, qx)
    )
    overlap &= (np.maximum(py, qy) >= np.minimum(cy, dy)) & (
        np.maximum(cy, dy) >= np.minimum(py, qy)
    )
    return (s1 * s2 <= 0) & (s3 * s4 <= 0) & (~on_one_line | overlap)


def near_pairs(points: np.ndarray, others: np.ndarray, reach: float) -> np.ndarray:
    """Every pair (row of ``points``, row of ``others``) that lies within ``reach``."""
    found = cKDTree(others).query_ball_point(points, reach)
    sizes = np.fromiter((len(near) for near in found), dtype=np.int64, count=len(found))
    if not sizes.sum():
        return np.zeros((0, 2), dtype=np.int64)
    rows = np.repeat(np.arange(len(points)), sizes)
    of_others = np.concatenate([np.asarray(near, dtype=np.int64) for near in found if near])
    return np.column_stack([rows, of_others])


def crossings(forest: Any, drawn: Drawn) -> dict[str, int]:
    """How many pairs of pieces have a point in common in the plane, their ends counted:
    two tree pieces that share no node, of one kind and of two; and a tree piece with a
    drawn piece of its kind and of the other, but for the drawn pieces that end at the
    port which the first piece of a tree leaves. ``forest`` has the arrays of a forest
    and, as ``port_node``, the numbers of its ports in ``drawn``."""
    parent, kind = forest.parent, forest.vtype
    from_x, from_y = begins(forest)
    to_x, to_y = forest.x, forest.y
    middle = np.column_stack([0.5 * (from_x + to_x), 0.5 * (from_y + to_y)])
    long = np.sqrt((to_x - from_x) ** 2 + (to_y - from_y) ** 2)
    pairs = cKDTree(middle).query_pairs(1.001 * float(long.max()), output_type="ndarray")
    i, j = pairs[:, 0], pairs[:, 1]
    shared = (parent[i] == j) | (parent[j] == i)
    shared |= (parent[i] == parent[j]) & (parent[i] >= 0)
    i, j = i[~shared], j[~shared]
    hit = meet(from_x[i], from_y[i], to_x[i], to_y[i], from_x[j], from_y[j], to_x[j], to_y[j])
    counted = {
        "pairs of tree pieces asked": int(len(i)),
        "tree pieces of one kind": int((hit & (kind[i] == kind[j])).sum()),
        "tree pieces of two kinds": int((hit & (kind[i] != kind[j])).sum()),
    }
    a, b = drawn["a"], drawn["b"]
    ax, ay, bx, by = drawn["x"][a], drawn["y"][a], drawn["x"][b], drawn["y"][b]
    drawn_long = np.sqrt((bx - ax) ** 2 + (by - ay) ** 2)
    pairs = near_pairs(
        middle,
        np.column_stack([0.5 * (ax + bx), 0.5 * (ay + by)]),
        0.5005 * (float(long.max()) + float(drawn_long.max())),
    )
    i, j = pairs[:, 0], pairs[:, 1]
    port = forest.port_node[forest.tree]
    at_the_port = (parent[i] < 0) & ((a[j] == port[i]) | (b[j] == port[i]))
    i, j = i[~at_the_port], j[~at_the_port]
    hit = meet(from_x[i], from_y[i], to_x[i], to_y[i], ax[j], ay[j], bx[j], by[j])
    own = kind[i] == drawn["vtype"][a[j]]
    counted["pairs of a tree piece and a drawn piece asked"] = int(len(i))
    counted["a tree piece and a drawn piece of its kind"] = int((hit & own).sum())
    counted["a tree piece and a drawn piece of the other kind"] = int((hit & ~own).sum())
    return counted


def wall(px: np.ndarray, py: np.ndarray, drawn: Drawn, kind: int) -> np.ndarray:
    """The distance from places to the wall of the drawn vessels of a kind, as the rule
    reads it: to the nearest drawn node of the kind, less the radius of that node, and of
    equally near nodes the wider. Counted against every drawn node of the kind, a few
    hundred places at a time."""
    rows = np.flatnonzero(drawn["vtype"] == kind)
    found = np.empty(len(px))
    for begin in range(0, len(px), 256):
        some = slice(begin, begin + 256)
        dx = px[some, None] - drawn["x"][rows]
        dy = py[some, None] - drawn["y"][rows]
        d2 = dx * dx + dy * dy
        least = d2.min(axis=1)
        widest = np.where(d2 == least[:, None], drawn["radius"][rows], 0.0).max(axis=1)
        found[some] = np.sqrt(least) - widest
    return found


def least_between(forest: side_trees.Forest, kind: int, other: int) -> float:
    """The least distance from a node of one kind to another node of a kind, computed
    from the two places that a KD tree proposes as the nearest."""
    mine, theirs = np.flatnonzero(forest.vtype == kind), np.flatnonzero(forest.vtype == other)
    asked = 2 if kind == other else 1
    _, found = cKDTree(np.column_stack([forest.x[theirs], forest.y[theirs]])).query(
        np.column_stack([forest.x[mine], forest.y[mine]]), k=asked
    )
    nearest = theirs[found.reshape(len(mine), asked)[:, asked - 1]]
    dx, dy = forest.x[mine] - forest.x[nearest], forest.y[mine] - forest.y[nearest]
    return float(np.sqrt(dx * dx + dy * dy).min())


def by_a_loop(parent: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For every node of a forest the pieces from its port to it and the nodes that hang
    on it, the node with them, counted node by node: a parent stands before its
    children."""
    above = parent.tolist()
    pieces, hang = [0] * len(above), [1] * len(above)
    for node, over in enumerate(above):
        pieces[node] = 1 + (pieces[over] if over >= 0 else 0)
    for node in range(len(above) - 1, -1, -1):
        if above[node] >= 0:
            hang[above[node]] += hang[node]
    return np.array(pieces, dtype=np.int64), np.array(hang, dtype=np.int64)


# What a process of its own runs to grow a forest with the helpers of this file. It is
# given where the package and the tests lie, and prints the digest of the forest.
OF_THE_TESTS_IN_A_PROCESS = """
import sys
sys.path[:0] = sys.argv[1:3]
import test_retina_side_trees as tests
print(tests.digest(tests.forest_of_the_tests()))
"""
OF_AN_EYE_IN_A_PROCESS = """
import pickle, sys
sys.path[:0] = sys.argv[1:3]
import test_retina_side_trees as tests
from vivarium_eye_vessels.retina import wiring
with open(sys.argv[3], "rb") as file:
    state, table = pickle.load(file)
print(tests.digest(tests.forest_of_an_eye(state, wiring.eye_plan(state, table))[0]))
"""


def in_a_process(script: str, *arguments: str) -> str:
    """The last line that a script prints in a process of its own, which is given where
    the package and the tests lie and then ``arguments``."""
    package = Path(vivarium_eye_vessels.__file__).resolve().parents[1]
    tests = Path(__file__).resolve().parent
    run = subprocess.run(
        [sys.executable, "-B", "-c", script, str(package), str(tests), *arguments],
        capture_output=True,
        text=True,
        timeout=900,
    )
    assert run.returncode == 0, (run.stdout + run.stderr)[-3000:]
    return run.stdout.strip().splitlines()[-1]


def mask_of_an_eye(
    state: dict[str, Any], plan: wiring.EyePlan
) -> tuple[side_trees.Mask, Box]:
    """Where a tree of a grown eye may stand, for these tests, and the box about its
    finely meshed retina: on that retina less the inset of a field, 12 um outside the
    avascular zone that the engine planned, and farther than 1.05 disc radii from the
    centre of the disc."""
    axis_x, axis_y = (float(value) for value in state["params"]["fine_axes"])
    inset = float(plan.params["fine_inset"])
    anatomy = state["anat"]
    fovea_x, fovea_y = (float(value) for value in anatomy["fovea"])
    disc_x, disc_y = (float(value) for value in anatomy["disc"])
    keep = 1.05 * float(anatomy["disc_radius"])

    def allowed(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        ex, ey = px / (axis_x - inset), py / (axis_y - inset)
        on_the_mesh = ex * ex + ey * ey <= 1.0
        fx, fy = px - fovea_x, py - fovea_y
        zone = plexus.avascular_zone_radius(anatomy, np.arctan2(fy, fx))
        beyond_the_zone = np.sqrt(fx * fx + fy * fy) > zone + 0.012
        dx, dy = px - disc_x, py - disc_y
        return on_the_mesh & beyond_the_zone & (dx * dx + dy * dy > keep * keep)

    return allowed, (-axis_x, axis_x, -axis_y, axis_y)


def forest_of_an_eye(
    state: dict[str, Any], plan: wiring.EyePlan
) -> tuple[side_trees.Forest, Drawn, side_trees.Mask]:
    """The forest of a grown eye on the drawn vessels of its plan, with the mask of
    these tests and with every drawn node free to send a tree; the drawn vessels that it
    was grown on; and the mask."""
    allowed, box = mask_of_an_eye(state, plan)
    of_the_box = fields.drawn(plan, box, plan.params)
    drawn = {
        entry: getattr(of_the_box, entry) for entry in ("x", "y", "radius", "vtype", "a", "b")
    }
    forest = grown(drawn, key=tissue.seed_key(plan.seed), allowed=allowed, box=box)
    return forest, drawn, allowed


@pytest.fixture(scope="module")
def drawn() -> Drawn:
    """The vessels of the made-up tissue."""
    return drawn_by_hand()


@pytest.fixture(scope="module")
def forest(drawn: Drawn) -> side_trees.Forest:
    """The forest of the made-up tissue, grown once for the tests of this file."""
    return grown(drawn)


##############################################
# A forest: what it is made of               #
##############################################


def test_the_numbers_of_the_rule_are_those_that_the_forests_were_grown_with() -> None:
    """The record of the numbers has the 28 numbers that are stated here, in their
    order, three of them whole numbers; and the four streams of the trees have the
    numbers under which the forests of this file were grown."""
    assert dataclasses.asdict(RULE) == THE_NUMBERS_OF_THE_RULE
    assert [entry.name for entry in dataclasses.fields(RULE)] == list(THE_NUMBERS_OF_THE_RULE)
    assert len(THE_NUMBERS_OF_THE_RULE) == 28
    for name, value in dataclasses.asdict(RULE).items():
        whole = name in ("rounds", "children", "tip_steps")
        assert type(value) is (int if whole else float), name
    streams = (
        side_trees.STREAM_ASK,
        side_trees.STREAM_PORT,
        side_trees.STREAM_NODE,
        side_trees.STREAM_RANK,
    )
    assert streams == tuple(THE_STREAMS_OF_THE_TREES.values())
    for name, number in THE_STREAMS_OF_THE_TREES.items():
        assert tissue.STREAMS[name] == number, name


def test_the_made_up_vessels_are_what_their_table_says(drawn: Drawn) -> None:
    """The vessels that are drawn by hand: five ends, two roots, three nodes at which a
    branch joins, pieces of no more than 12 um, every node but a root the end away from
    the root of one piece, and one place where the venous branch crosses the arterial
    trunk."""
    n = len(drawn["x"])
    as_a = np.bincount(drawn["a"], minlength=n)
    as_b = np.bincount(drawn["b"], minlength=n)
    assert (n, len(drawn["a"])) == (651, 649)
    assert np.bincount(as_a).tolist() == [2, 649]
    assert np.bincount(as_b).tolist() == [5, 643, 3]
    long = np.hypot(
        drawn["x"][drawn["a"]] - drawn["x"][drawn["b"]],
        drawn["y"][drawn["a"]] - drawn["y"][drawn["b"]],
    )
    assert 0.011 < long.min() and long.max() <= PIECE
    assert (drawn["vtype"][drawn["a"]] == drawn["vtype"][drawn["b"]]).all()
    assert sorted(set(drawn["radius"].tolist())) == [THE_TWIG, 0.007, 0.009, 0.016, 0.020]
    a, b = drawn["a"], drawn["b"]
    i, j = np.triu_indices(len(a), 1)
    two_kinds = drawn["vtype"][a[i]] != drawn["vtype"][a[j]]
    i, j = i[two_kinds], j[two_kinds]
    x, y = drawn["x"], drawn["y"]
    cross = meet(x[a[i]], y[a[i]], x[b[i]], y[b[i]], x[a[j]], y[a[j]], x[b[j]], y[b[j]])
    assert cross.sum() == 1


def test_a_forest_is_made_of_trees_that_stand_where_they_may(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """Every node of a forest stands in the box and where the mask allows; every piece
    is one step long; a parent stands before its children, in their tree and of their
    kind, and has two at the most; a tree has one first node and the kind of its port;
    and a port is the drawn node that it is said to be."""
    n, trees = len(forest.x), len(forest.port_x)
    assert n > 5000 and trees > 30
    for entry in PER_NODE:
        assert getattr(forest, entry).shape == (n,), entry
    for entry in PER_TREE + ("port_node",):
        assert getattr(forest, entry).shape == (trees,), entry
    assert forest.x.dtype == forest.y.dtype == np.float64
    assert forest.along.dtype == forest.beyond.dtype == np.float64
    assert forest.name.dtype == np.uint64 and forest.port_tip.dtype == bool
    for entry in ("parent", "vtype", "born", "tree", "port_vtype", "port_node"):
        assert getattr(forest, entry).dtype == np.int64, entry

    x0, x1, y0, y1 = BOX
    assert ((forest.x >= x0) & (forest.x < x1) & (forest.y >= y0) & (forest.y < y1)).all()
    assert outside_the_zone(forest.x, forest.y).all()
    # the disc and the border of the box are in the way of the trees
    from_the_disc = np.hypot(forest.x - ZONE[0], forest.y - ZONE[1])
    assert ZONE[2] < from_the_disc.min() < ZONE[2] + 2 * RULE.step
    assert forest.x.min() < x0 + 0.05 and forest.y.max() > y1 - 0.05
    assert forest.record["asking_points_allowed"] < forest.record["asking_points_in_the_box"]

    from_x, from_y = begins(forest)
    long = np.sqrt((forest.x - from_x) ** 2 + (forest.y - from_y) ** 2)
    assert np.abs(long - RULE.step).max() < 1e-12

    child = forest.parent >= 0
    rows = np.flatnonzero(child)
    assert (forest.parent[rows] < rows).all()
    assert (forest.tree[forest.parent[rows]] == forest.tree[rows]).all()
    assert (forest.vtype == forest.port_vtype[forest.tree]).all()
    assert sorted(forest.tree[~child].tolist()) == list(range(trees))
    children = np.bincount(forest.parent[rows], minlength=n)
    assert children.max() == RULE.children == 2 and (children == 2).sum() > 100
    assert len(np.unique(forest.name)) == n

    assert np.array_equal(forest.port_x, drawn["x"][forest.port_node])
    assert np.array_equal(forest.port_y, drawn["y"][forest.port_node])
    assert np.array_equal(forest.port_vtype, drawn["vtype"][forest.port_node])
    assert len(np.unique(forest.port_node)) == trees
    record = forest.record
    assert record["trees"] == trees and record["tree_nodes"] == n
    assert record["trees_at_ends"] == int(forest.port_tip.sum())
    assert record["forced_nodes"] == int((forest.born < 0).sum())
    assert record["forced_nodes"] + sum(record["grown_by_round"]) == n
    assert len(record["grown_by_round"]) == record["rounds"] == int(forest.born.max()) + 1
    assert record["candidates"] == (
        trees
        + record["lost_a_clash"]
        + record["barred_by_the_place"]
        + record["refused_for_a_crossing_alone"]
    )


def test_a_tree_leaves_a_drawn_node_by_the_rule_of_the_ports(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The port of a tree, counted again from the hashes of its place. No tree leaves a
    root or a node at which a branch joins. A tree goes on from the end of a drawn
    vessel, in the direction of that vessel and with ``tip_steps`` forced nodes; or it
    leaves the side of a vessel of 10 um and more whose hashed chance is below the
    length of its piece over ``port_every``, along the normal on the hashed side plus
    the hashed lean times the tangent, with forced nodes to ``beyond_wall`` beyond the
    wall. The forced nodes of a tree stand in one straight line, a step apart."""
    x, y, radius, kind = drawn["x"], drawn["y"], drawn["radius"], drawn["vtype"]
    n, port, trees = len(x), forest.port_node, len(forest.port_node)
    as_b = np.bincount(drawn["b"], minlength=n)
    piece = np.full(n, -1, dtype=np.int64)
    piece[drawn["a"]] = np.arange(len(drawn["a"]))
    assert (piece[port] >= 0).all()
    assert np.array_equal(forest.port_tip, as_b[port] == 0)
    at_a_side = ~forest.port_tip
    assert (as_b[port[at_a_side]] == 1).all()
    assert (2e3 * radius[port[at_a_side]] >= RULE.port_min_um).all()
    # the twig of 8 um sends a tree from its end and from nowhere else; the branch of
    # 14 um sends trees from its sides
    assert forest.port_tip[radius[port] == THE_TWIG].tolist() == [True]
    assert (~forest.port_tip[radius[port] == 0.007]).sum() >= 2
    # every end of the made-up vessels sends a tree
    assert (
        sorted(port[forest.port_tip].tolist())
        == np.flatnonzero((piece >= 0) & (as_b == 0)).tolist()
    )

    towards = drawn["b"][piece[port]]
    tx, ty = x[towards] - x[port], y[towards] - y[port]
    long = np.sqrt(tx * tx + ty * ty)
    tx, ty = tx / long, ty / long
    stream = tissue.STREAMS["side_tree_port"]
    cells = tissue.cell_names(x[port], y[port])
    chance = tissue.hash01(KEY, stream, kind[port], *cells, 1)
    assert (chance[at_a_side] < long[at_a_side] / RULE.port_every).all()
    side = np.where(tissue.hash01(KEY, stream, kind[port], *cells, 2) < 0.5, -1.0, 1.0)
    lean = RULE.lean * (2.0 * tissue.hash01(KEY, stream, kind[port], *cells, 3) - 1.0)
    assert set(side[at_a_side].tolist()) == {-1.0, 1.0}
    assert np.abs(lean).max() <= RULE.lean and lean[at_a_side].min() < 0.0 < lean.max()
    out_x, out_y = -side * ty + lean * tx, side * tx + lean * ty
    size = np.sqrt(out_x * out_x + out_y * out_y)
    way_x = np.where(forest.port_tip, -tx, out_x / size)
    way_y = np.where(forest.port_tip, -ty, out_y / size)

    forced = np.flatnonzero(forest.born < 0)
    of_tree = forest.tree[forced]
    assert np.array_equal(
        np.bincount(of_tree, minlength=trees),
        np.where(
            forest.port_tip,
            RULE.tip_steps,
            np.ceil((radius[port] + RULE.beyond_wall) / RULE.step).astype(np.int64),
        ),
    )
    reach = forest.along[forced]
    np.testing.assert_allclose(
        forest.x[forced], x[port][of_tree] + way_x[of_tree] * reach, rtol=0, atol=1e-13
    )
    np.testing.assert_allclose(
        forest.y[forced], y[port][of_tree] + way_y[of_tree] * reach, rtol=0, atol=1e-13
    )
    # a tree at a side leaves on the side of its vessel that its hash names
    first = forced[forest.parent[forced] < 0]
    tree = forest.tree[first]
    turn = tx[tree] * (forest.y[first] - y[port][tree]) - ty[tree] * (
        forest.x[first] - x[port][tree]
    )
    assert np.array_equal(np.sign(turn)[at_a_side[tree]], side[tree][at_a_side[tree]])


def test_the_rows_of_a_forest_stand_in_an_order_that_names_decide(
    forest: side_trees.Forest,
) -> None:
    """No row number of the drawn vessels decides where a node stands in a forest or
    how it is named. The trees stand in the order of the names of their ports, which are
    hashes of the kind and of the 1 um cell of the port. The forced nodes come first,
    tree after tree and each chain from its port outward, named by the port and their
    number; then round after round, in a round the arterial nodes before the venous,
    and of a kind in the order of their parents. A grown node is named by its parent and
    by how many children the parent had before it."""
    stream = tissue.STREAMS["side_tree_node"]
    cells = tissue.cell_names(forest.port_x, forest.port_y)
    port_name = tissue.hash_u64(KEY, stream, forest.port_vtype, *cells)
    assert (port_name[1:] > port_name[:-1]).all()

    forced = forest.born < 0
    count = int(forced.sum())
    assert forced[:count].all() and not forced[count:].any()
    tree = forest.tree[:count]
    assert (np.diff(tree) >= 0).all()
    number = np.arange(count) - np.searchsorted(tree, tree)
    assert np.array_equal(
        forest.parent[:count], np.where(number == 0, -1, np.arange(count) - 1)
    )
    assert np.array_equal(
        forest.name[:count],
        tissue.hash_u64(
            KEY, stream, forest.vtype[:count], cells[0][tree], cells[1][tree], number
        ),
    )

    turn = 2 * forest.born[count:] + (forest.vtype[count:] == VEIN)
    assert (np.diff(turn) >= 0).all()
    in_one_turn = np.diff(turn) == 0
    assert (np.diff(forest.parent[count:])[in_one_turn] > 0).all()
    assert set(np.unique(forest.born[count:]).tolist()) == set(range(forest.record["rounds"]))

    child = np.flatnonzero(forest.parent >= 0)
    by_parent = child[np.argsort(forest.parent[child], kind="stable")]
    above = forest.parent[by_parent]
    begin = np.flatnonzero(np.r_[True, above[1:] != above[:-1]])
    earlier = np.empty(len(forest.x), dtype=np.int64)
    earlier[by_parent] = np.arange(len(by_parent)) - np.repeat(
        begin, np.diff(np.r_[begin, len(by_parent)])
    )
    made = np.flatnonzero(~forced)
    assert np.array_equal(
        forest.name[made],
        tissue.hash_u64(forest.name[forest.parent[made]], stream, earlier[made]),
    )
    # a forced node that is not the last of its chain had one child before it grew one
    assert set(earlier[made].tolist()) == {0, 1}


def test_the_asking_points_stand_on_one_lattice_whatever_box_asks() -> None:
    """The points of tissue that ask for a vessel: one in every cell of a square lattice
    at absolute coordinates, anywhere in its cell by two hashes of the two indices of
    the cell, row after row. A box inside another has the points of the larger one that
    fall in it, in their order; without jitter a point is the middle of its cell."""
    pitch = RULE.pitch
    x, y = side_trees.asking_lattice(KEY, pitch, BOX, RULE.jitter)
    assert len(x) == THE_FOREST_OF_THE_TESTS["record"]["asking_points_in_the_box"]
    x0, x1, y0, y1 = BOX
    assert ((x >= x0) & (x < x1) & (y >= y0) & (y < y1)).all()
    assert len(x) == pytest.approx((x1 - x0) * (y1 - y0) / pitch**2, rel=0.01)
    i, j = np.floor(x / pitch).astype(np.int64), np.floor(y / pitch).astype(np.int64)
    assert len(np.unique(i * 100_000 + j)) == len(x)
    assert (np.diff(j) >= 0).all() and (np.diff(i)[np.diff(j) == 0] == 1).all()
    stream = tissue.STREAMS["side_tree_ask"]
    u, v = tissue.hash01(KEY, stream, i, j, 1), tissue.hash01(KEY, stream, i, j, 2)
    assert np.array_equal(x, pitch * (i + 0.5 + RULE.jitter * (2.0 * u - 1.0)))
    assert np.array_equal(y, pitch * (j + 0.5 + RULE.jitter * (2.0 * v - 1.0)))

    inner = (0.31, 1.07, -0.2, 0.44)
    px, py = side_trees.asking_lattice(KEY, pitch, inner, RULE.jitter)
    inside = (x >= inner[0]) & (x < inner[1]) & (y >= inner[2]) & (y < inner[3])
    assert 700 < len(px) < 900
    assert np.array_equal(px, x[inside]) and np.array_equal(py, y[inside])

    mx, my = side_trees.asking_lattice(KEY, pitch, inner, 0.0)
    np.testing.assert_allclose(mx / pitch - np.floor(mx / pitch), 0.5, rtol=0, atol=1e-9)
    np.testing.assert_allclose(my / pitch - np.floor(my / pitch), 0.5, rtol=0, atol=1e-9)
    other_x, _ = side_trees.asking_lattice(tissue.seed_key(2027), pitch, inner, RULE.jitter)
    assert len(other_x) != len(px) or not np.array_equal(other_x, px)
    with pytest.raises(ValueError, match="'box' of the side trees is four finite numbers"):
        side_trees.asking_lattice(KEY, pitch, (1.0, 0.0, 0.0, 1.0), RULE.jitter)


##############################################
# One forest, however it is asked for        #
##############################################


def test_the_forests_of_made_up_vessels_are_held_as_they_are(
    forest: side_trees.Forest,
) -> None:
    """The forest of the made-up tissue by its digest and its counts, and the forest of
    two straight vessels by its digest: what ``THE_FOREST_OF_THE_TESTS`` says is
    measured again when the rule is meant to change."""
    held = THE_FOREST_OF_THE_TESTS
    assert counts(forest) == held["record"]
    assert forest.record["grown_by_round"][-1] == held["last_round"]
    for kind in (ARTERY, VEIN):
        assert int((forest.vtype == kind).sum()) == held["nodes"][kind]
        assert int((forest.port_vtype == kind).sum()) == held["trees"][kind]
    assert digest(forest) == held["sha256"]

    held = THE_FOREST_OF_TWO_STRAIGHT_VESSELS
    straight = grown(
        two_straight_vessels(),
        key=tissue.seed_key(held["seed"]),
        allowed=everywhere,
        box=held["box"],
    )
    assert (len(straight.x), len(straight.port_x)) == (held["nodes"], held["trees"])
    assert digest(straight) == held["sha256"]


def test_the_drawn_vessels_in_another_order_give_the_same_forest(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The nodes and the pieces of the drawn vessels handed over in another order are
    the same vessels: the forest is the same in every array, bit for bit, and a port is
    the node that it was, under its new number. What may send a tree goes with its
    node."""
    for seed in (7, 8):
        other, number = in_another_order(drawn, seed)
        again = grown(other)
        same_forest(again, forest)
        assert np.array_equal(again.port_node, number[forest.port_node])
    sends = drawn["radius"] != 0.009
    some = grown(drawn, sends=sends)
    other, number = in_another_order(drawn, 9)
    moved = np.empty(len(sends), dtype=bool)
    moved[number] = sends
    again = grown(other, sends=moved)
    same_forest(again, some)
    assert np.array_equal(again.port_node, number[some.port_node])
    assert digest(some) != digest(forest)


def test_a_process_of_its_own_grows_the_same_forest(forest: side_trees.Forest) -> None:
    """The forest of the made-up tissue from a fresh process has the digest of the
    forest of this one."""
    assert in_a_process(OF_THE_TESTS_IN_A_PROCESS) == digest(forest)


def test_the_plain_rule_grows_the_same_forest(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The private argument of ``grow`` gives the plain rule, which builds every index
    anew and asks every point in every round. It grows the forest that is grown without
    it: of the made-up tissue, of two straight vessels, and with other numbers of the
    rule, under which points sleep longer or not at all."""
    same_forest(grown(drawn, _plain=True), forest)
    straight = two_straight_vessels()
    for changes in (
        {},
        {"pull": 0.08, "served": 0.03},
        {"pull": 0.3, "rounds": 25},
        {"apart": 0.02, "forced_other": 0.02, "step": 0.008},
    ):
        rule = dataclasses.replace(RULE, **changes)
        quick = grown(straight, rule=rule, allowed=everywhere)
        plain = grown(straight, rule=rule, allowed=everywhere, _plain=True)
        same_forest(plain, quick)
        assert np.array_equal(plain.port_node, quick.port_node)
        assert len(quick.x) > 500, changes


def test_a_forest_does_not_hang_on_how_numpy_reports_errors_and_draws_no_number(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The forest is the same while numpy says nothing where it raises in a simulation,
    and growing one advances neither numpy's generator nor Python's."""
    numpy_before, python_before = np.random.get_state(), random.getstate()
    with np.errstate(all="ignore"):
        calm = side_trees.grow(
            KEY,
            drawn["x"],
            drawn["y"],
            drawn["radius"],
            drawn["vtype"],
            drawn["a"],
            drawn["b"],
            outside_the_zone,
            BOX,
        )
    same_forest(calm, forest)
    numpy_after = np.random.get_state()
    assert numpy_after[0] == numpy_before[0] and numpy_after[2:] == numpy_before[2:]
    np.testing.assert_array_equal(numpy_after[1], numpy_before[1])
    assert random.getstate() == python_before


def test_no_tree_leaves_a_node_that_may_not_send_one(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """``sends`` says which drawn nodes may send a tree. Without it every node may, as
    with all of it true; with none of it true there is no tree, and every node that
    would have been a candidate is counted; and with the venous branch barred no tree
    leaves that branch."""
    n = len(drawn["x"])
    same_forest(grown(drawn, sends=np.ones(n, dtype=bool)), forest)
    none = grown(drawn, sends=np.zeros(n, dtype=bool))
    assert len(none.x) == len(none.port_x) == 0
    assert none.record["barred_by_sends"] == forest.record["candidates"]
    assert none.record["candidates"] == none.record["trees"] == 0
    assert none.x.dtype == np.float64 and none.name.dtype == np.uint64

    of_the_branch = drawn["radius"] == 0.009
    assert of_the_branch[forest.port_node].sum() >= 3
    some = grown(drawn, sends=~of_the_branch)
    assert not of_the_branch[some.port_node].any() and len(some.port_x) > 20
    barred = some.record["barred_by_sends"]
    assert barred >= of_the_branch[forest.port_node].sum()
    assert some.record["candidates"] == forest.record["candidates"] - barred


def test_a_forest_of_nothing_and_a_forest_without_a_round() -> None:
    """Without a drawn vessel there is no tree; without a round a forest is the forced
    nodes of its trees; and the vessels of one kind alone have trees of that kind."""
    nothing = {entry: np.zeros(0) for entry in ("x", "y", "radius")}
    nothing.update({entry: np.zeros(0, dtype=np.int64) for entry in ("vtype", "a", "b")})
    empty = grown(nothing)
    assert len(empty.x) == len(empty.port_x) == 0 and empty.record["trees"] == 0
    assert empty.record["asking_at_first"] == {ARTERY: 9891, VEIN: 9891}

    artery = one_artery()
    still = grown(artery, rule=dataclasses.replace(RULE, rounds=0), allowed=everywhere)
    assert len(still.x) == still.record["forced_nodes"] > 0
    assert (still.born == -1).all() and still.record["rounds"] == 0
    whole = grown(artery, allowed=everywhere)
    assert set(whole.vtype.tolist()) == {ARTERY} and len(whole.x) > 500
    assert np.array_equal(whole.port_node, still.port_node)
    same = slice(0, len(still.x))
    assert np.array_equal(whole.x[same], still.x) and np.array_equal(
        whole.name[same], still.name
    )


##############################################
# What a tree keeps away from                #
##############################################


def test_the_predicate_of_a_crossing_by_hand() -> None:
    """Two straight pieces have a point in common or not, their ends counted. Pieces
    that do not lie on one line: pieces that cross, that touch with an end, that share
    an end, pieces that pass each other, and parallel pieces. Pieces on one line, along
    an axis and slanted: they have a point in common where they overlap, where one lies
    in the other and where they touch at one end, and none where they lie apart. A piece
    of no length is a point: on the other piece, and beside it. The predicate of the
    module and the count of these tests give the same answer in every case."""
    cases = (
        # p, q, c, d, whether they meet
        ((0.0, 0.0), (1.0, 1.0), (0.0, 1.0), (1.0, 0.0), True),
        ((0.0, 0.0), (1.0, 0.0), (0.5, 0.0), (0.5, 1.0), True),
        ((0.0, 0.0), (1.0, 0.0), (0.5, 1e-9), (0.5, 1.0), False),
        ((0.0, 0.0), (1.0, 0.0), (1.0, 0.0), (2.0, 1.0), True),
        ((0.0, 0.0), (1.0, 0.0), (0.0, 0.5), (1.0, 0.5), False),
        ((0.0, 0.0), (1.0, 0.0), (1.5, -1.0), (1.5, 1.0), False),
        ((0.0, 0.0), (1.0, 0.0), (2.0, 1.0), (3.0, -1.0), False),
        ((0.0, 0.0), (0.0, 1.0), (-1.0, 0.5), (1.0, 0.5), True),
        ((0.0, 0.0), (1.0, 1.0), (1.0, 1.0 + 1e-9), (2.0, 0.0), False),
        # parallel and apart, slanted
        ((0.0, 0.0), (1.0, 2.0), (1.0, 0.0), (2.0, 2.0), False),
        # on one line and apart: along x, along y and slanted
        ((0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (3.0, 0.0), False),
        ((0.0, 0.0), (0.0, 1.0), (0.0, 2.0), (0.0, 3.0), False),
        ((0.0, 0.0), (1.0, 2.0), (2.0, 4.0), (3.0, 6.0), False),
        ((0.0, 0.0), (1.0, -2.0), (3.0, -6.0), (2.0, -4.0), False),
        # on one line and overlapping, and one in the other
        ((0.0, 0.0), (2.0, 0.0), (1.0, 0.0), (3.0, 0.0), True),
        ((0.0, 0.0), (0.0, 2.0), (0.0, 1.0), (0.0, 3.0), True),
        ((0.0, 0.0), (2.0, 4.0), (1.0, 2.0), (3.0, 6.0), True),
        ((0.0, 0.0), (3.0, 6.0), (1.0, 2.0), (2.0, 4.0), True),
        # on one line and touching at one end
        ((0.0, 0.0), (1.0, 0.0), (1.0, 0.0), (2.0, 0.0), True),
        ((0.0, 0.0), (0.0, 1.0), (0.0, 1.0), (0.0, 2.0), True),
        ((0.0, 0.0), (1.0, 2.0), (1.0, 2.0), (3.0, 6.0), True),
        # a point: on the other piece, at its end, beside it on its line, and off its line
        ((0.5, 0.0), (0.5, 0.0), (0.0, 0.0), (1.0, 0.0), True),
        ((1.0, 2.0), (1.0, 2.0), (0.0, 0.0), (1.0, 2.0), True),
        ((2.0, 0.0), (2.0, 0.0), (0.0, 0.0), (1.0, 0.0), False),
        ((0.5, 0.5), (0.5, 0.5), (0.0, 0.0), (1.0, 0.0), False),
    )
    columns = [np.array(values) for values in zip(*(sum(case[:4], ()) for case in cases))]
    expected = [case[4] for case in cases]
    assert side_trees.crossing(*columns).tolist() == expected
    assert meet(*columns).tolist() == expected
    # the answer does not hang on which piece is named first, or on its direction
    px, py, qx, qy, cx, cy, dx, dy = columns
    assert side_trees.crossing(cx, cy, dx, dy, px, py, qx, qy).tolist() == expected
    assert side_trees.crossing(qx, qy, px, py, dx, dy, cx, cy).tolist() == expected
    assert side_trees.crossing(px, py, qx, qy, dx, dy, cx, cy).tolist() == expected


def straight_artery_with_short_last_pieces(way_x: float, way_y: float) -> Drawn:
    """One artery of 12 um from its end at (0.1, 0.2) along a direction to its root 1 mm
    away: its ten pieces at the end are 3 um long and its 97 others 10 um. Node 0 is its
    end. The place of a node is one product and one sum of 64-bit numbers."""
    along = np.concatenate([0.003 * np.arange(11), 0.03 + 0.01 * np.arange(1, 98)])
    count = len(along)
    return {
        "x": 0.1 + way_x * along,
        "y": 0.2 + way_y * along,
        "radius": np.full(count, 0.006),
        "vtype": np.full(count, ARTERY, dtype=np.int64),
        "a": np.arange(count - 1),
        "b": np.arange(1, count),
    }


def test_a_tree_goes_on_from_the_end_of_a_straight_vessel_whatever_its_pieces() -> None:
    """A case by hand: a straight artery whose last pieces are 3 um long and whose
    others are 10 um. The forced steps of the tree at its end go on in the direction of
    the vessel, where no drawn piece lies; the search for crossings proposes the second
    piece from the end, which lies on the line of those steps and apart from them. The
    candidate is not refused and the tree stands: along x, along y, and in a hundred
    slanted directions, in which the four differences of products are 0 but for their
    last bits and the extents of the pieces decide."""
    ways = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
    for number in range(100):
        way_x, way_y = float(3 + number), float(4 + 2 * number)
        size = math.sqrt(way_x * way_x + way_y * way_y)
        ways.append((way_x / size, way_y / size))
    still = dataclasses.replace(RULE, rounds=0)
    for way_x, way_y in ways:
        vessel = straight_artery_with_short_last_pieces(way_x, way_y)
        long = np.hypot(np.diff(vessel["x"]), np.diff(vessel["y"]))
        assert abs(long[:10] - 0.003).max() < 1e-12 and abs(long[10:] - 0.01).max() < 1e-12
        tree = grown(
            vessel,
            rule=still,
            sends=only(vessel, 0),
            allowed=everywhere,
            box=(-1.5, 1.5, -1.5, 1.5),
        )
        record = tree.record
        assert record["candidates"] == record["candidates_at_ends"] == 1, (way_x, way_y)
        assert record["refused_for_a_crossing"] == 0, (way_x, way_y)
        assert record["trees"] == 1 and tree.port_node.tolist() == [0], (way_x, way_y)
        assert tree.port_tip.tolist() == [True] and tree.parent.tolist() == [-1, 0]
        reach = np.array([RULE.step, 2 * RULE.step])
        np.testing.assert_allclose(tree.x, 0.1 - way_x * reach, rtol=0, atol=1e-12)
        np.testing.assert_allclose(tree.y, 0.2 - way_y * reach, rtol=0, atol=1e-12)
    # the whole forest of such a vessel has the tree at its end, and crosses nothing
    vessel = straight_artery_with_short_last_pieces(1.0, 0.0)
    whole = grown(vessel, allowed=everywhere, box=(-1.5, 1.5, -1.5, 1.5))
    assert 0 in whole.port_node.tolist() and whole.record["refused_for_a_crossing"] == 0
    counted = crossings(whole, vessel)
    assert [counted[what] for what in NO_CROSSING] == [0, 0, 0, 0]


def test_the_count_of_crossings_finds_what_is_planted() -> None:
    """The count by which these tests hold that nothing crosses, on a forest that is
    written out by hand: a tree piece across one of the other kind, one across a piece
    of another tree of its kind, one across a drawn piece of its kind and one across a
    drawn piece of the other kind are each found once, and the drawn pieces that end at
    the port of a first piece are not counted."""
    drawn = {
        "x": np.array([-0.02, -0.01, 0.0, 0.01, 0.02, -0.015, -0.015]),
        "y": np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.015, 0.03]),
        "radius": np.full(7, 0.002),
        "vtype": np.array([ARTERY] * 5 + [VEIN] * 2),
        "a": np.array([0, 1, 2, 3, 5]),
        "b": np.array([1, 2, 3, 4, 6]),
    }
    planted = SimpleNamespace(
        x=np.array([0.0, 0.0, -0.005, 0.005, -0.025, -0.008, -0.008]),
        y=np.array([0.01, 0.02, 0.015, 0.015, 0.02, 0.022, -0.004]),
        parent=np.array([-1, 0, -1, 2, -1, 4, 5]),
        vtype=np.array([ARTERY, ARTERY, VEIN, VEIN, VEIN, VEIN, VEIN]),
        tree=np.array([0, 0, 1, 1, 2, 2, 2]),
        port_x=np.array([0.0, -0.015, -0.015]),
        port_y=np.array([0.0, 0.015, 0.03]),
        port_node=np.array([2, 5, 6]),
    )
    counted = crossings(planted, drawn)
    assert [counted[what] for what in NO_CROSSING] == [1, 1, 1, 1]
    # without the last piece of the third tree two of them are gone
    shorter = SimpleNamespace(**{name: value.copy() for name, value in vars(planted).items()})
    for name in ("x", "y", "parent", "vtype", "tree"):
        setattr(shorter, name, getattr(planted, name)[:-1])
    counted = crossings(shorter, drawn)
    assert [counted[what] for what in NO_CROSSING] == [0, 1, 1, 0]


def test_no_piece_of_a_forest_crosses_another_or_a_drawn_piece(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """In the forest of the made-up tissue no tree piece has a point in common with a
    tree piece that shares no node with it, of its kind or of the other, and none with
    a drawn piece of either kind but the pieces that end at its own port: also where the
    venous branch crosses the arterial trunk and where the branches join."""
    counted = crossings(forest, drawn)
    assert [counted[what] for what in NO_CROSSING] == [0, 0, 0, 0]
    for vessels in (two_straight_vessels(), one_artery()):
        other = grown(vessels, allowed=everywhere)
        counted = crossings(other, vessels)
        assert [counted[what] for what in NO_CROSSING] == [0, 0, 0, 0]


def test_a_candidate_whose_forced_step_crosses_a_drawn_piece_is_refused() -> None:
    """A case by hand: an artery along y = 0, and a second artery that comes down on it
    and ends above it. The tree that would go on from that end has two forced steps of
    10 um straight down. Where the end stands 12 um above the axis of the first artery,
    the second step crosses a drawn piece, and where it stands 20 um above, the second
    forced node lies on that piece: the candidate is refused for the crossing alone, each
    candidate for itself, so the tree at the end of the first artery stands. Where the
    end stands 50 um above, nothing is crossed and the tree stands."""
    for above, crosses in ((0.012, True), (0.02, True), (0.05, False)):
        vessels = drawn_by_hand(
            (
                (ARTERY, 0.006, ((0.0, 0.0), (1.0, 0.0))),
                (ARTERY, 0.006, ((0.505, above), (0.505, 0.6))),
            ),
            piece=0.01,
        )
        (end,) = np.flatnonzero((vessels["x"] == 0.505) & (vessels["y"] == above)).tolist()
        assert end == 101 and not (vessels["b"] == end).any()

        alone = grown(vessels, sends=only(vessels, end), allowed=everywhere)
        record = alone.record
        assert record["candidates"] == record["candidates_at_ends"] == 1
        assert record["barred_by_the_place"] == record["lost_a_clash"] == 0
        refused = (
            record["refused_for_a_crossing"],
            record["refused_for_a_crossing_alone"],
            record["refused_for_a_crossing_alone_at_ends"],
        )
        assert refused == ((1, 1, 1) if crosses else (0, 0, 0)), above
        assert len(alone.port_x) == (0 if crosses else 1), above
        if not crosses:
            assert alone.port_node.tolist() == [end] and alone.port_tip.tolist() == [True]
            np.testing.assert_allclose(alone.x[:2], [0.505, 0.505], rtol=0, atol=1e-15)
            np.testing.assert_allclose(alone.y[:2], [above - 0.01, above - 0.02], atol=1e-15)

        both = grown(vessels, sends=only(vessels, 0, end), allowed=everywhere)
        assert both.record["candidates"] == 2
        assert both.record["refused_for_a_crossing_alone_at_ends"] == int(crosses)
        assert sorted(both.port_node.tolist()) == ([0] if crosses else [0, end])
        counted = crossings(both, vessels)
        assert [counted[what] for what in NO_CROSSING] == [0, 0, 0, 0]
        assert len(both.x) > 500


def test_the_two_kinds_keep_their_distance(drawn: Drawn, forest: side_trees.Forest) -> None:
    """A tree keeps ``apart`` from the other kind: no arterial tree node lies within it
    of a venous one, and no forced node lies nearer to a wall of the other kind than
    ``forced_other``. A grown node keeps ``own_wall`` from the walls of its own kind, and
    two nodes of one kind are no nearer to each other than ``near`` steps. The kinds
    come as near as they may. No grown node of this forest lies within ``apart`` of a
    wall of the other kind either, which is counted here and which in this tissue the
    other rules see to: the rule of those walls is held by a case by hand,
    ``test_a_grown_node_keeps_from_the_walls_of_the_other_kind``."""
    assert RULE.apart < least_between(forest, ARTERY, VEIN) < RULE.apart + 0.002
    forced = forest.born < 0
    for kind in (ARTERY, VEIN):
        mine = forest.vtype == kind
        from_the_other = wall(forest.x[mine], forest.y[mine], drawn, 3 - kind)
        assert RULE.apart < from_the_other[~forced[mine]].min() < 1.5 * RULE.apart
        assert from_the_other[forced[mine]].min() >= RULE.forced_other
        from_its_own = wall(forest.x[mine], forest.y[mine], drawn, kind)
        assert RULE.own_wall < from_its_own[~forced[mine]].min() < 1.5 * RULE.own_wall
        assert RULE.near * RULE.step < least_between(forest, kind, kind) < RULE.step


def test_a_forced_node_keeps_from_the_walls_of_the_other_kind() -> None:
    """A case by hand: an artery along y = 0 and a vein 80 um beside it. A tree that
    leaves a side of one towards the other would have its second forced node about 54 um
    from the wall of the other, which is nearer than ``forced_other``: every such
    candidate is barred by its place, and the side trees of the artery stand below it
    and those of the vein above. With ``forced_other`` 0 trees leave both sides of both,
    and a forced node stands nearer to the other kind than 60 um."""
    gap = 0.08
    vessels = drawn_by_hand(
        ((ARTERY, 0.006, ((0.0, 0.0), (2.0, 0.0))), (VEIN, 0.006, ((0.0, gap), (2.0, gap)))),
        piece=0.01,
    )

    def first_nodes_at_sides(forest: side_trees.Forest, kind: int) -> np.ndarray:
        first = (forest.parent < 0) & ~forest.port_tip[forest.tree] & (forest.vtype == kind)
        return forest.y[first]

    kept = grown(vessels, allowed=everywhere)
    assert kept.record["barred_by_the_place"] >= 10
    arterial, venous = first_nodes_at_sides(kept, ARTERY), first_nodes_at_sides(kept, VEIN)
    assert len(arterial) >= 2 and (arterial < 0.0).all()
    assert len(venous) >= 2 and (venous > gap).all()
    forced = kept.born < 0
    for kind in (ARTERY, VEIN):
        mine = forced & (kept.vtype == kind)
        assert wall(kept.x[mine], kept.y[mine], vessels, 3 - kind).min() >= RULE.forced_other

    free = grown(
        vessels, rule=dataclasses.replace(RULE, forced_other=0.0), allowed=everywhere
    )
    assert free.record["barred_by_the_place"] == 0
    arterial, venous = first_nodes_at_sides(free, ARTERY), first_nodes_at_sides(free, VEIN)
    assert (arterial > 0.0).any() and (arterial < 0.0).any()
    assert (venous < gap).any() and (venous > gap).any()
    forced = free.born < 0
    nearest = min(
        wall(free.x[mine], free.y[mine], vessels, 3 - kind).min()
        for kind in (ARTERY, VEIN)
        for mine in (forced & (free.vtype == kind),)
    )
    assert 0.05 < nearest < RULE.forced_other
    # what is grown keeps its distance all the same
    for kind in (ARTERY, VEIN):
        mine = ~forced & (free.vtype == kind)
        assert wall(free.x[mine], free.y[mine], vessels, 3 - kind).min() > RULE.apart


def test_a_grown_node_keeps_from_the_walls_of_the_other_kind() -> None:
    """A case by hand: an artery along y = 0 that ends 0.1 mm before a vein across its
    way, and the tree that goes on from its end. The points of tissue near the vein ask
    for no artery, and the tree steps towards the vein all the same: its grown nodes
    stop ``apart`` from the wall of the vein, none nearer and the nearest within a step
    of that."""
    vessels = drawn_by_hand(
        (
            (ARTERY, 0.006, ((0.0, 0.0), (1.0, 0.0))),
            (VEIN, 0.006, ((-0.1, -0.4), (-0.1, 0.4))),
        ),
        piece=0.01,
    )
    tree = grown(
        vessels, sends=only(vessels, 0), allowed=everywhere, box=(-0.6, 1.2, -0.6, 0.6)
    )
    assert tree.port_node.tolist() == [0] and tree.port_tip.tolist() == [True]
    made = tree.born >= 0
    assert made.sum() > 200 and set(tree.vtype.tolist()) == {ARTERY}
    from_the_vein = wall(tree.x[made], tree.y[made], vessels, VEIN)
    assert RULE.apart < from_the_vein.min() < RULE.apart + RULE.step


##############################################
# Rules of the growth, each by a case        #
##############################################


def facing_ends(
    first: int, second: int, gap: float, y: float = 0.0
) -> tuple[Drawn, list[int]]:
    """Two vessels of 12 um on the line of one y whose ends face each other, and their
    two ends: the trees that go on from the ends have two forced nodes each, and the
    last forced nodes of the two lie ``gap`` apart."""
    half = 0.5 * gap + 2 * RULE.step
    vessels = drawn_by_hand(
        ((first, 0.006, ((-half, y), (-1.0, y))), (second, 0.006, ((half, y), (1.0, y)))),
        piece=0.01,
    )
    as_b = np.bincount(vessels["b"], minlength=len(vessels["x"]))
    ends = np.flatnonzero(as_b == 0).tolist()
    assert len(ends) == 2 and vessels["x"][ends].tolist() == [-half, half]
    return vessels, ends


def test_the_forced_nodes_of_two_kinds_keep_apart_from_each_other() -> None:
    """A case by hand: an artery and a vein on one line whose ends face each other, so
    that the last forced nodes of the trees at the two ends lie 55 um apart. That is
    nearer than ``apart`` and farther than ``port_gap``: the two candidates clash
    because they are of two kinds, the one of lower rank goes and one tree stands. With
    65 um between them both stand; and two arteries, or two veins, stand both with 55 um
    between their forced nodes, which is farther than two ports of one kind keep."""
    still = dataclasses.replace(RULE, rounds=0)
    box = (-1.5, 1.5, -1.0, 1.0)
    assert RULE.port_gap < 0.055 < RULE.apart < 0.065
    for kinds, gap, trees in (
        ((ARTERY, VEIN), 0.055, 1),
        ((ARTERY, VEIN), 0.065, 2),
        ((ARTERY, ARTERY), 0.055, 2),
        ((VEIN, VEIN), 0.055, 2),
    ):
        vessels, ends = facing_ends(*kinds, gap)
        forest = grown(
            vessels, rule=still, sends=only(vessels, *ends), allowed=everywhere, box=box
        )
        record = forest.record
        assert record["candidates"] == record["candidates_at_ends"] == 2, (kinds, gap)
        assert record["barred_by_the_place"] == record["refused_for_a_crossing"] == 0
        assert (record["lost_a_clash"], record["trees"]) == (2 - trees, trees), (kinds, gap)
        if trees == 2:
            last = forest.x[forest.parent >= 0]
            assert abs(last[0] - last[1]) == pytest.approx(gap, abs=1e-12)
            assert sorted(forest.port_node.tolist()) == ends
        else:
            cells = tissue.cell_names(vessels["x"][ends], vessels["y"][ends])
            stream = tissue.STREAMS["side_tree_rank"]
            rank = tissue.hash01(KEY, stream, vessels["vtype"][ends], *cells)
            assert rank[0] != rank[1]
            assert forest.port_node.tolist() == [ends[int(np.argmax(rank))]]


def test_two_new_nodes_of_one_turn_do_not_both_stay_and_the_lower_rank_goes() -> None:
    """A case by hand, with a number of the rule under which a tree goes straight on
    (``straight`` a billion: a node steps in its own direction whatever pulls it). Two
    arteries on one line whose ends face each other: the trees at the two ends run
    towards each other, a step a round each, and after two rounds their tips stand 25 um
    apart. In the third round each tip would lay a node, the two 5 um from each other:
    nearer than ``near`` steps, and each farther than that from every node that stands.
    They do not both stay. One node is laid: that of the tip whose new node has the
    higher rank, a hash of the name that the node is given. On the two lines of this
    case the tip that stands first in the forest wins once and loses once: no order of
    rows decides."""
    straight_on = dataclasses.replace(RULE, straight=1e9)
    streams = tissue.STREAMS
    winners = []
    for y in (0.0, 0.3):
        vessels, ends = facing_ends(ARTERY, ARTERY, 0.065, y)
        given = dict(
            sends=only(vessels, *ends), allowed=everywhere, box=(-1.5, 1.5, -1.0, 1.0)
        )
        before = grown(vessels, rule=dataclasses.replace(straight_on, rounds=2), **given)
        assert before.born.tolist() == [-1, -1, -1, -1, 0, 0, 1, 1]
        tips = np.flatnonzero(before.born == 1)
        np.testing.assert_allclose(
            np.sort(before.x[tips]), [-0.0125, 0.0125], rtol=0, atol=1e-9
        )
        np.testing.assert_allclose(before.y, y, rtol=0, atol=1e-9)
        # the names and the ranks that the next nodes of the two tips are given: neither
        # tip has a child yet
        name = tissue.hash_u64(
            before.name[tips], streams["side_tree_node"], np.zeros(2, dtype=np.int64)
        )
        rank = tissue.hash01(name, streams["side_tree_rank"], 0)
        assert rank[0] != rank[1]
        winner = int(np.argmax(rank))

        after = grown(vessels, rule=dataclasses.replace(straight_on, rounds=3), **given)
        assert after.born.tolist() == before.born.tolist() + [2]
        assert np.array_equal(after.x[:8], before.x) and np.array_equal(after.y[:8], before.y)
        assert np.array_equal(after.name[:8], before.name)
        assert after.parent[8] == tips[winner] and after.name[8] == name[winner]
        # the node that is laid stands a step from its tip towards the other tip, where
        # the node of the other tip would stand 5 um from it
        towards = np.sign(before.x[tips[1 - winner]] - before.x[tips[winner]])
        laid = before.x[tips[winner]] + towards * RULE.step
        not_laid = before.x[tips[1 - winner]] - towards * RULE.step
        assert after.x[8] == pytest.approx(laid, abs=1e-9)
        assert abs(laid - not_laid) == pytest.approx(0.005, abs=1e-9)
        assert abs(laid - not_laid) < RULE.near * RULE.step < abs(laid - before.x[tips]).min()
        winners.append(winner)
    assert sorted(winners) == [0, 1]


def planted(points: tuple[tuple[float, float], ...]) -> side_trees.Mask:
    """A mask for tissue whose asking points are planted by hand: a tree may stand within
    20 um of the x axis left of the origin, where a lattice of 50 um without jitter has
    no point, and a point may ask within 1 um of each of the places that are given."""

    def allowed(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        fine = (np.abs(py) < 0.02) & (px < 0.0)
        for x, y in points:
            fine |= (np.abs(px - x) < 0.001) & (np.abs(py - y) < 0.001)
        return fine

    return allowed


def test_a_node_does_not_grow_where_its_pulls_nearly_cancel_or_turn_it_back() -> None:
    """Cases by hand, in tissue whose asking points are planted: the lattice has a pitch
    of 50 um and no jitter, so a point is the middle of its cell, and the mask lets a
    point ask at the places that are given and nowhere else. A tree goes on from the end
    of an artery at (0.005, 0) along -x, and ``straight`` is 0, so a node steps along
    the sum of its pulls alone.

    ``weak``: two points pull the tip at (-0.015, 0), from (-0.025, 0.075) and from
    (-0.025, -0.075). The sum of the two unit pulls is 0.26 long, which is less than
    ``weak`` (0.2) for each of the two: the tip does not grow. From (-0.075, 0.075) and
    (-0.075, -0.075) the sum is 1.25 long, and the tip steps straight on; and with
    ``weak`` 0.1 the first two points make it step as well.

    ``back``: with one child at the most, a tree of three forced nodes is pulled at its
    tip alone, at (-0.025, 0). A point at (0.025, 0.075) lies behind the tip: the cosine
    of the pull with the direction of the tip is -0.55, below ``back`` (-0.3), and the
    tip does not grow. A point at (-0.025, 0.075), straight beside the tip, makes it
    step sideways; and with ``back`` -0.6 the point behind makes it step back."""
    artery = drawn_by_hand(((ARTERY, 0.006, ((0.005, 0.0), (1.005, 0.0))),), piece=0.01)
    box = (-0.5, 1.5, -0.5, 0.5)
    base = dataclasses.replace(RULE, pitch=0.05, jitter=0.0, straight=0.0, rounds=1)

    def tree(rule: side_trees.Rule, *points: tuple[float, float]) -> side_trees.Forest:
        forest = grown(
            artery, rule=rule, sends=only(artery, 0), allowed=planted(points), box=box
        )
        record = forest.record
        assert record["asking_points_allowed"] == len(points)
        assert record["asking_at_first"][ARTERY] == len(points)
        assert record["forced_nodes"] == rule.tip_steps and record["trees"] == 1
        return forest

    near_the_tip = ((-0.025, 0.075), (-0.025, -0.075))
    ahead = ((-0.075, 0.075), (-0.075, -0.075))
    # how long the sum of the two unit pulls is, from 10 um and from 60 um ahead of the tip
    nearly_none = 2 * 0.01 / math.hypot(0.01, 0.075)
    much = 2 * 0.06 / math.hypot(0.06, 0.075)
    assert 2 * 0.1 < nearly_none < 2 * RULE.weak < much
    weak = tree(base, *near_the_tip)
    assert weak.x.tolist() == pytest.approx([-0.005, -0.015], abs=1e-12)
    assert weak.record["grown_by_round"] == [0] and weak.born.tolist() == [-1, -1]
    for rule, points in ((base, ahead), (dataclasses.replace(base, weak=0.1), near_the_tip)):
        on = tree(rule, *points)
        assert on.born.tolist() == [-1, -1, 0] and on.parent.tolist() == [-1, 0, 1]
        assert on.x.tolist() == pytest.approx([-0.005, -0.015, -0.025], abs=1e-12)
        assert on.y.tolist() == pytest.approx([0.0, 0.0, 0.0], abs=1e-12)

    one_child = dataclasses.replace(base, children=1, tip_steps=3)
    behind, beside = (0.025, 0.075), (-0.025, 0.075)
    cosine = -0.05 / math.hypot(0.05, 0.075)
    assert -0.6 < cosine < RULE.back < 0.0
    back = tree(one_child, behind)
    assert back.x.tolist() == pytest.approx([-0.005, -0.015, -0.025], abs=1e-12)
    assert back.record["grown_by_round"] == [0] and back.born.tolist() == [-1, -1, -1]
    sideways = tree(one_child, beside)
    assert sideways.born.tolist() == [-1, -1, -1, 0] and sideways.parent[3] == 2
    assert (sideways.x[3], sideways.y[3]) == pytest.approx((-0.025, 0.01), abs=1e-12)
    turned = tree(dataclasses.replace(one_child, back=-0.6), behind)
    assert turned.born.tolist() == [-1, -1, -1, 0] and turned.parent[3] == 2
    step = RULE.step / math.hypot(0.05, 0.075)
    assert (turned.x[3], turned.y[3]) == pytest.approx(
        (-0.025 + 0.05 * step, 0.075 * step), abs=1e-12
    )


def test_a_side_tree_leaves_a_vessel_of_exactly_the_least_lumen() -> None:
    """A case by hand: an artery whose lumen is exactly ``port_min_um``, 10 um. A side
    tree leaves a vessel of 10 um and more: this artery sends trees from its sides, from
    the nodes from which an artery of 10.2 um sends them; an artery of 9.99 um sends a
    tree from its end alone."""
    still = dataclasses.replace(RULE, rounds=0)
    assert 2e3 * 0.005 == RULE.port_min_um == 10.0
    at_sides = {}
    for radius in (0.005, 0.0051, 0.004995):
        artery = drawn_by_hand(((ARTERY, radius, ((0.0, 0.0), (2.0, 0.0))),), piece=0.01)
        forest = grown(artery, rule=still, allowed=everywhere, box=(-0.5, 2.5, -0.5, 0.5))
        record = forest.record
        assert record["candidates_at_ends"] == 1 and forest.port_tip.sum() == 1
        at_sides[radius] = (
            record["candidates"] - 1,
            sorted(forest.port_node[~forest.port_tip].tolist()),
        )
    assert at_sides[0.005][0] >= 10 and len(at_sides[0.005][1]) >= 5
    assert at_sides[0.005] == at_sides[0.0051]
    assert at_sides[0.004995] == (0, [])


def test_the_search_for_crossings_reaches_pieces_that_cross_at_their_ends() -> None:
    """A case by hand for how far the search for crossings reaches: half a step and half
    the longest drawn piece, the farthest that the middle of a forced step lies from the
    middle of a drawn piece which it crosses. An artery along y = 0 in pieces of 10 um,
    and a second artery that comes down on it and ends above it, half a um from the end
    of a piece. The second forced step of the tree at that end crosses the piece half a
    um from the end of the piece and half a um from its own beginning or its own end:
    the two middles lie 6.4 um apart, farther than a search of half that reach finds.
    The candidate is refused for the crossing."""
    for x, above in ((0.5095, 0.0105), (0.5005, 0.0105), (0.5095, 0.0195)):
        vessels = drawn_by_hand(
            (
                (ARTERY, 0.006, ((0.0, 0.0), (1.0, 0.0))),
                (ARTERY, 0.006, ((x, above), (x, 0.6))),
            ),
            piece=0.01,
        )
        (end,) = np.flatnonzero((vessels["x"] == x) & (vessels["y"] == above)).tolist()
        long = np.hypot(
            vessels["x"][vessels["a"]] - vessels["x"][vessels["b"]],
            vessels["y"][vessels["a"]] - vessels["y"][vessels["b"]],
        )
        reach = 0.5 * RULE.step + 0.5 * float(long.max())
        middles = math.hypot(x - 0.505, above - 1.5 * RULE.step)
        assert 0.5 * reach < middles < reach and long.max() == pytest.approx(0.01, abs=1e-12)
        record = grown(vessels, sends=only(vessels, end), allowed=everywhere).record
        assert record["candidates"] == record["candidates_at_ends"] == 1, (x, above)
        assert record["barred_by_the_place"] == record["lost_a_clash"] == 0
        assert record["refused_for_a_crossing_alone_at_ends"] == 1, (x, above)
        assert record["trees"] == 0, (x, above)


##############################################
# Along a tree, and beyond a piece           #
##############################################


def test_along_and_beyond_on_a_small_tree_by_hand() -> None:
    """One tree, from the end of an artery when no other node may send one. Without a
    round it is its two forced nodes: the first lies one step along the tree with two
    steps of tree beyond the piece that ends at it, the second two steps along with one
    step beyond. After five rounds it has eleven nodes and three forks, and what lies
    along and beyond is counted here by hand from its parents. A tree at the side of a
    vessel of 12 um has two forced nodes as well: 6 um and 12 um are 1.8 steps."""
    artery = one_artery()
    step = RULE.step
    chain = grown(
        artery,
        rule=dataclasses.replace(RULE, rounds=0),
        sends=only(artery, 0),
        allowed=everywhere,
    )
    assert chain.parent.tolist() == [-1, 0] and chain.port_tip.tolist() == [True]
    assert chain.along.tolist() == [step, 2 * step]
    assert chain.beyond.tolist() == [2 * step, step]
    np.testing.assert_allclose(chain.x, [-step, -2 * step], rtol=0, atol=1e-15)
    assert chain.y.tolist() == [0.0, 0.0]

    small = grown(
        artery,
        rule=dataclasses.replace(RULE, rounds=5),
        sends=only(artery, 0),
        allowed=everywhere,
    )
    assert tuple(small.parent.tolist()) == THE_SMALL_TREE
    assert small.born.tolist() == [-1, -1, 0, 1, 2, 3, 3, 4, 4, 4, 4]
    # the pieces from the port to every node, and the nodes that hang on it: node 3 has
    # the children 4 and 5, node 1 the children 2 and 7, node 4 the children 6 and 8
    pieces = np.array([1, 2, 3, 4, 5, 5, 6, 3, 6, 6, 7])
    hang = np.array([11, 10, 8, 7, 4, 2, 2, 1, 1, 1, 1])
    assert np.array_equal(small.along, step * pieces)
    assert np.array_equal(small.beyond, step * hang)

    whole = grown(artery, allowed=everywhere)
    side = int(whole.port_node[~whole.port_tip][0])
    chain = grown(
        artery,
        rule=dataclasses.replace(RULE, rounds=0),
        sends=only(artery, side),
        allowed=everywhere,
    )
    assert chain.port_node.tolist() == [side] and chain.port_tip.tolist() == [False]
    assert chain.along.tolist() == [step, 2 * step] and chain.beyond.tolist() == [
        2 * step,
        step,
    ]


def test_along_and_beyond_of_a_forest_node_by_node(forest: side_trees.Forest) -> None:
    """In the forest of the made-up tissue every node lies as far along its tree as the
    pieces from its port to it are long, and has as much tree beyond the piece that ends
    at it as the nodes that hang on it, the node with them, each counted here node by
    node. The first node of a tree has its whole tree beyond it, a node without a child
    one step; and what lies beyond falls from a piece to the next."""
    pieces, hang = by_a_loop(forest.parent)
    assert np.array_equal(forest.along, RULE.step * pieces)
    assert np.array_equal(forest.beyond, RULE.step * hang)
    first = forest.parent < 0
    assert np.array_equal(forest.along[first], np.full(int(first.sum()), RULE.step))
    assert np.array_equal(hang[first], np.bincount(forest.tree))
    children = np.bincount(forest.parent[~first], minlength=len(forest.x))
    assert (hang[children == 0] == 1).all() and (hang[children > 0] > 1).all()
    rows = np.flatnonzero(~first)
    assert (forest.beyond[rows] < forest.beyond[forest.parent[rows]]).all()
    assert (pieces[rows] == pieces[forest.parent[rows]] + 1).all()
    # a tree reaches no farther than its forced nodes and its rounds
    most = int(np.ceil((0.020 + RULE.beyond_wall) / RULE.step)) + RULE.rounds
    assert 40 < pieces.max() <= most
    from_the_port = np.hypot(
        forest.x - forest.port_x[forest.tree], forest.y - forest.port_y[forest.tree]
    )
    assert (from_the_port <= forest.along + 1e-12).all()


##############################################
# The lumens                                 #
##############################################

CAPILLARY = 0.007
LO = {ARTERY: CAPILLARY * 1.22, VEIN: CAPILLARY * 1.42}
HI = {ARTERY: CAPILLARY * 2.59, VEIN: CAPILLARY * 2.72}


def by_hand(**columns: list[Any]) -> dict[str, np.ndarray]:
    """A forest that is written out by hand, as a mapping of arrays."""
    return {entry: np.array(values) for entry, values in columns.items()}


def test_the_lumens_by_hand() -> None:
    """Four trees that are written out by hand, with a capillary lumen of 7 um.

    The first, arterial at the side of a wide vessel, has pieces with 27, 8, 1 and 0.4
    units of 25 um of tree beyond them: the widest that an arterial piece may be
    (2.59 capillary lumens), twice the thinnest (the cube root of 8), the thinnest
    (1.22) and the thinnest again, because no piece is thinner. The second, venous at
    the side of a vessel of 10 um, is nowhere wider than 0.9 of that lumen, which is
    less than the thinnest venous piece. The third, venous, goes on from the end of
    such a vessel and begins with its whole lumen. The fourth is given more tree beyond
    a later piece than beyond an earlier one, which growth never gives: no piece is
    wider than the piece before it, also two pieces on."""
    unit = RULE.lumen_unit
    forest = by_hand(
        vtype=[ARTERY] * 4 + [VEIN] * 4 + [ARTERY] * 4,
        tree=[0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 3, 3],
        parent=[-1, 0, 1, 2, -1, 4, -1, 6, -1, 8, 9, 8],
        beyond=[
            *(27 * unit, 8 * unit, unit, 0.4 * unit),
            *(27 * unit, 0.4 * unit),
            *(27 * unit, 0.4 * unit),
            *(unit, 8 * unit, 27 * unit, 0.4 * unit),
        ],
        port_tip=[False, False, True, False],
    )
    port_radius = np.array([0.02, 0.005, 0.005, 0.02])
    with np.errstate(all="raise"):
        lumen = side_trees.lumens(forest, CAPILLARY, port_radius)
    assert lumen.shape == (12,) and lumen.dtype == np.float64
    assert lumen[0] == HI[ARTERY]
    assert lumen[1] == pytest.approx(2.0 * LO[ARTERY], rel=1e-12)
    assert lumen[2] == pytest.approx(LO[ARTERY], rel=1e-12) and lumen[3] == LO[ARTERY]
    assert lumen[4] == lumen[5] == 0.9 * (2.0 * 0.005) < LO[VEIN]
    assert lumen[6] == 2.0 * 0.005 and lumen[7] == LO[VEIN] < lumen[6]
    assert lumen[8] == pytest.approx(LO[ARTERY], rel=1e-12)
    assert lumen[9] == lumen[10] == lumen[8] and lumen[11] == LO[ARTERY]
    # the widest venous piece, where the port does not bind
    wide = side_trees.lumens(forest, CAPILLARY, np.array([0.02, 0.02, 0.02, 0.02]))
    assert wide[4] == wide[6] == HI[VEIN] and wide[5] == wide[7] == LO[VEIN]
    assert np.array_equal(wide[:4], lumen[:4]) and np.array_equal(wide[8:], lumen[8:])
    # other numbers of the rule: a smaller share at the port, another unit of length
    half = side_trees.lumens(
        forest, CAPILLARY, port_radius, dataclasses.replace(RULE, lumen_port_share=0.5)
    )
    assert half[4] == half[5] == 0.5 * (2.0 * 0.005) and half[6] == 2.0 * 0.005
    longer = side_trees.lumens(
        forest, CAPILLARY, port_radius, dataclasses.replace(RULE, lumen_unit=8 * unit)
    )
    assert longer[0] == pytest.approx(1.5 * LO[ARTERY], rel=1e-12)
    assert longer[1] == pytest.approx(LO[ARTERY], rel=1e-12) and longer[2] == LO[ARTERY]


def test_the_lumens_of_a_forest_follow_the_rule_node_by_node(
    drawn: Drawn, forest: side_trees.Forest
) -> None:
    """The lumens of the forest of the made-up tissue, counted again node by node: the
    cube root of the tree beyond a piece between the thinnest and the widest of its
    kind, the bound at the port, and never wider than the piece before. A lumen is the
    same for the forest and for a mapping of its arrays, as a saved forest is. With
    ports of 8 um no piece is wider than 0.9 of them, and none than 8 um where its tree
    goes on from an end."""
    port_radius = drawn["radius"][forest.port_node]
    with np.errstate(all="raise"):
        lumen = side_trees.lumens(forest, CAPILLARY, port_radius)
    arterial = forest.vtype == ARTERY
    lo = np.where(arterial, LO[ARTERY], LO[VEIN])
    hi = np.where(arterial, HI[ARTERY], HI[VEIN])
    asked = np.clip(lo * np.cbrt(forest.beyond / RULE.lumen_unit), lo, hi)
    bound = np.where(forest.port_tip, 1.0, 0.9) * 2.0 * port_radius
    expected = np.minimum(asked, bound[forest.tree]).tolist()
    for node, above in enumerate(forest.parent.tolist()):
        if above >= 0:
            expected[node] = min(expected[node], expected[above])
    np.testing.assert_allclose(lumen, expected, rtol=1e-12, atol=0)
    assert (lumen <= hi).all() and lumen.max() == HI[VEIN]
    assert (lumen >= np.minimum(lo, bound[forest.tree])).all()
    rows = np.flatnonzero(forest.parent >= 0)
    assert (lumen[rows] <= lumen[forest.parent[rows]]).all()
    # the tree at the end of the twig of 8 um is as thin as the twig, below the thinnest
    # arterial piece of the rule; the trees of the wide vessels are not held by a port
    of_the_twig = (port_radius == THE_TWIG)[forest.tree]
    assert (lumen[of_the_twig] == 2.0 * THE_TWIG).all() and 2.0 * THE_TWIG < LO[ARTERY]
    wide = (port_radius >= 0.016)[forest.tree]
    np.testing.assert_allclose(lumen[wide], asked[wide], rtol=1e-12, atol=0)

    saved = {entry: getattr(forest, entry) for entry in PER_NODE + PER_TREE}
    assert np.array_equal(side_trees.lumens(saved, CAPILLARY, port_radius), lumen)
    thin = side_trees.lumens(forest, CAPILLARY, np.full(len(port_radius), 0.004))
    most = np.where(forest.port_tip, 1.0, 0.9)[forest.tree] * 0.008
    assert (thin <= most).all() and thin.max() == 0.008


##############################################
# The trees of a box                         #
##############################################


def forest_for_the_cuts() -> tuple[dict[str, np.ndarray], Drawn, Box]:
    """Five trees that are written out by hand, the drawn nodes that a box is given and
    the box. The first tree leaves a drawn artery inside the box, with a node outside
    the box and one inside that hangs on it; the second leaves a vein outside the box
    and comes into it, with a node on its border; the port of the third lies in the box
    and is none of the drawn nodes given; the fourth leaves a vein at the place of the
    artery of the first; the fifth stands outside the box with its port."""
    forest = by_hand(
        x=[1.0, 1.0, 1.0, 1.1, 1.9, 1.6, 1.5, 0.5, 0.5, 0.9, 0.1, 0.2],
        y=[0.1, 0.2, 0.6, 0.45, 0.0, 0.0, 0.1, -0.3, -0.4, -0.1, 0.0, 0.0],
        parent=[-1, 0, 1, 2, -1, 4, 5, -1, 7, -1, -1, 10],
        tree=[0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 4, 4],
        vtype=[ARTERY] * 4 + [VEIN] * 3 + [ARTERY] * 2 + [VEIN] + [ARTERY] * 2,
        born=[-1, 0, 1, 2, -1, 0, 1, -1, 0, -1, -1, 0],
        along=[0.01, 0.02, 0.03, 0.04, 0.01, 0.02, 0.03, 0.01, 0.02, 0.01, 0.01, 0.02],
        beyond=[0.04, 0.03, 0.02, 0.01, 0.03, 0.02, 0.01, 0.02, 0.01, 0.01, 0.02, 0.01],
        port_x=[1.0, 2.0, 0.5, 1.0, 0.0],
        port_y=[0.0, 0.0, -0.2, 0.0, 0.0],
        port_vtype=[ARTERY, VEIN, ARTERY, VEIN, ARTERY],
        port_tip=[False, False, True, False, True],
    )
    forest["name"] = np.arange(100, 112, dtype=np.uint64)
    drawn = {
        "x": np.array([0.0, 1.0, 2.0, 1.0, 0.5]),
        "y": np.array([0.0, 0.0, 0.0, 0.0, 0.5]),
        "vtype": np.array([ARTERY, ARTERY, VEIN, VEIN, ARTERY]),
    }
    return forest, drawn, (0.4, 1.6, -0.5, 0.5)


def test_the_trees_of_a_box_by_the_port_by_hand() -> None:
    """``cut`` keeps the trees whose port lies in the box and is one of the drawn nodes
    given, found by its place and its vessel type, each with all of its nodes: also the
    node that lies outside the box. The nodes are numbered anew, and the first node of a
    tree names its drawn node."""
    forest, drawn, box = forest_for_the_cuts()
    cut = side_trees.cut(forest, drawn["x"], drawn["y"], drawn["vtype"], box)
    kept = [0, 1, 2, 3, 9]
    assert cut["of_forest"].tolist() == kept
    assert cut["parent"].tolist() == [-1, 0, 1, 2, -1]
    assert cut["port"].tolist() == [1, -1, -1, -1, 3]
    assert (cut["trees_kept"], cut["ports_in_the_box_not_found"]) == (2, 1)
    assert cut["drawn_places_given_twice"] == 0
    for entry in ("x", "y", "vtype", "name", "born", "tree", "along", "beyond"):
        assert np.array_equal(cut[entry], forest[entry][kept]), entry
    assert set(cut) == {
        *("x", "y", "vtype", "name", "born", "tree", "along", "beyond"),
        *("parent", "port", "of_forest"),
        *("trees_kept", "ports_in_the_box_not_found", "drawn_places_given_twice"),
    }
    # a port is found by its place as 64-bit numbers: a last digit beside it, it is none
    beside = dict(forest, port_x=forest["port_x"].copy())
    beside["port_x"][0] = np.nextafter(1.0, 2.0)
    cut = side_trees.cut(beside, drawn["x"], drawn["y"], drawn["vtype"], box)
    assert cut["of_forest"].tolist() == [9] and cut["ports_in_the_box_not_found"] == 2
    # the border of the box is of the box, and a drawn place that is given twice is
    # counted, the first of the two being the node
    wider = (0.4, 2.0, -0.5, 0.5)
    again = {entry: np.r_[values, values[1]] for entry, values in drawn.items()}
    cut = side_trees.cut(forest, again["x"], again["y"], again["vtype"], wider)
    assert cut["of_forest"].tolist() == [0, 1, 2, 3, 4, 5, 6, 9]
    assert cut["port"].tolist() == [1, -1, -1, -1, 2, -1, -1, 3]
    assert (cut["trees_kept"], cut["drawn_places_given_twice"]) == (3, 1)
    with pytest.raises(ValueError, match="'box' of the side trees is four finite numbers"):
        side_trees.cut(forest, drawn["x"], drawn["y"], drawn["vtype"], (1.6, 0.4, -0.5, 0.5))


def test_the_trees_of_a_box_by_the_node_by_hand() -> None:
    """``cut_by_node`` keeps every tree node that lies in the box, its border included,
    whatever box its port lies in. A node whose parent is not kept has none among the
    kept: the part of a tree that begins there stands without its foot. A first node
    names its drawn node where that is one of those given."""
    forest, drawn, box = forest_for_the_cuts()
    cut = side_trees.cut_by_node(forest, drawn["x"], drawn["y"], drawn["vtype"], box)
    kept = [0, 1, 3, 5, 6, 7, 8, 9]
    assert cut["of_forest"].tolist() == kept
    assert cut["parent"].tolist() == [-1, 0, -1, -1, 3, -1, 5, -1]
    assert cut["first"].tolist() == [True, False, False, False, False, True, False, True]
    assert cut["port"].tolist() == [1, -1, -1, -1, -1, -1, -1, 3]
    assert cut["trees_with_a_node_kept"] == 4
    assert cut["first_nodes_kept_whose_port_is_not_given"] == 1
    assert cut["nodes_kept_without_their_parent"] == 2
    assert cut["drawn_places_given_twice"] == 0
    for entry in ("x", "y", "vtype", "name", "born", "tree", "along", "beyond"):
        assert np.array_equal(cut[entry], forest[entry][kept]), entry
    assert set(cut) == {
        *("x", "y", "vtype", "name", "born", "tree", "along", "beyond"),
        *("parent", "first", "port", "of_forest"),
        *("trees_with_a_node_kept", "first_nodes_kept_whose_port_is_not_given"),
        *("nodes_kept_without_their_parent", "drawn_places_given_twice"),
    }
    # a box that holds everything keeps the forest as it is
    whole = side_trees.cut_by_node(
        forest, drawn["x"], drawn["y"], drawn["vtype"], (-1.0, 3.0, -1.0, 1.0)
    )
    assert whole["of_forest"].tolist() == list(range(12))
    assert np.array_equal(whole["parent"], forest["parent"])
    assert whole["port"].tolist() == [1, -1, -1, -1, 2, -1, -1, -1, -1, 3, 0, -1]
    assert whole["nodes_kept_without_their_parent"] == 0
    with pytest.raises(ValueError, match="'box' of the side trees is four finite numbers"):
        side_trees.cut_by_node(forest, drawn["x"], drawn["y"], drawn["vtype"], None)


def test_the_two_cuts_of_a_grown_forest(drawn: Drawn, forest: side_trees.Forest) -> None:
    """Both cuts of the forest of the made-up tissue by a box inside it, counted here
    from the places of the ports and of the nodes: by the port whole trees, some of
    whose nodes lie outside the box; by the node what lies in the box, some of it
    without its foot. A cut reads a forest and a mapping of its arrays alike."""
    box = (0.6, 1.9, -0.2, 0.7)
    x0, x1, y0, y1 = box
    given = (drawn["x"], drawn["y"], drawn["vtype"])
    by_port = side_trees.cut(forest, *given, box)
    port_in = (
        (forest.port_x >= x0)
        & (forest.port_x <= x1)
        & (forest.port_y >= y0)
        & (forest.port_y <= y1)
    )
    kept = np.flatnonzero(port_in[forest.tree])
    assert np.array_equal(by_port["of_forest"], kept)
    assert by_port["trees_kept"] == int(port_in.sum()) and 5 < port_in.sum() < 30
    assert by_port["ports_in_the_box_not_found"] == 0
    first = by_port["parent"] < 0
    assert np.array_equal(by_port["port"][first], forest.port_node[by_port["tree"][first]])
    assert np.array_equal(kept[by_port["parent"][~first]], forest.parent[kept[~first]])

    by_node = side_trees.cut_by_node(forest, *given, box)
    inside = (forest.x >= x0) & (forest.x <= x1) & (forest.y >= y0) & (forest.y <= y1)
    kept = np.flatnonzero(inside)
    assert np.array_equal(by_node["of_forest"], kept)
    whole = forest.parent[kept]
    with_parent = by_node["parent"] >= 0
    assert np.array_equal(kept[by_node["parent"][with_parent]], whole[with_parent])
    assert np.array_equal(with_parent, (whole >= 0) & inside[np.maximum(whole, 0)])
    assert np.array_equal(by_node["first"], whole < 0)
    firsts = by_node["first"]
    assert np.array_equal(
        by_node["port"][firsts], forest.port_node[forest.tree[kept[firsts]]]
    )
    assert (by_node["port"][~firsts] == -1).all()
    without_a_foot = int((~with_parent & ~firsts).sum())
    assert by_node["nodes_kept_without_their_parent"] == without_a_foot > 3
    assert by_node["first_nodes_kept_whose_port_is_not_given"] == 0
    # the two cuts keep other nodes
    only_by_port = np.setdiff1d(by_port["of_forest"], by_node["of_forest"])
    only_by_node = np.setdiff1d(by_node["of_forest"], by_port["of_forest"])
    assert len(only_by_port) > 50 and len(only_by_node) > 50

    saved = {entry: getattr(forest, entry) for entry in PER_NODE + PER_TREE}
    for cut, of_forest in ((side_trees.cut, by_port), (side_trees.cut_by_node, by_node)):
        of_saved = cut(saved, *given, box)
        assert set(of_saved) == set(of_forest)
        for entry, value in of_forest.items():
            assert np.array_equal(of_saved[entry], value), entry


##############################################
# The doors                                  #
##############################################


Change = Callable[[Drawn], Drawn]


def put(entry: str, rows: int | list[int] | slice, value: Any) -> Change:
    """A change of drawn vessels: one value at some rows of one of their arrays."""

    def change(drawn: Drawn) -> Drawn:
        column = drawn[entry].copy()
        column[rows] = value
        return {**drawn, entry: column}

    return change


def shorter(entry: str) -> Change:
    """A change of drawn vessels: one of their arrays without its last entry."""

    def change(drawn: Drawn) -> Drawn:
        return {**drawn, entry: drawn[entry][:-1]}

    return change


def as_type(entry: str, kind: type) -> Change:
    """A change of drawn vessels: one of their arrays as numbers of another type."""

    def change(drawn: Drawn) -> Drawn:
        return {**drawn, entry: drawn[entry].astype(kind)}

    return change


def two_nodes_at_one_place(drawn: Drawn) -> Drawn:
    """Node 2 of the artery at the place of its node 1."""
    return put("x", 2, drawn["x"][1])(drawn)


def on_two_axes(drawn: Drawn) -> Drawn:
    return {**drawn, "x": drawn["x"].reshape(2, -1)}


FINITE_PLACE = "of the drawn vessels is a finite place; node"
FAR_PLACE = r"of the drawn vessels is a place within 1e\+06 mm of zero; node"
RADIUS = "'radius' of the drawn vessels is a finite number above 0; node 2 has"
VTYPE = r"'vtype' of the drawn vessels is 1 \(artery\) or 2 \(vein\); node 4 has"
NAMES_A_NODE = "of the drawn vessels names a node, 0 to 11; piece 3 names"
NUMBERS = "of the drawn vessels is one array of numbers along one axis"
WHOLE_NUMBERS = "of the drawn vessels is one array of whole numbers along one axis"
VESSELS_REFUSED: dict[str, tuple[Change, str]] = {
    "y of another length": (shorter("y"), "'x' and 'y' of the drawn vessels.*got 12 and 11"),
    "radius of another length": (shorter("radius"), "'x' and 'radius' of the drawn vessels"),
    "vtype of another length": (shorter("vtype"), "'x' and 'vtype' of the drawn vessels"),
    "b of another length": (shorter("b"), "'a' and 'b' of the drawn vessels.*got 10 and 9"),
    "an x that is no number": (put("x", [3, 7], np.nan), f"'x' {FINITE_PLACE} 3 has"),
    "an x without end": (put("x", 3, np.inf), f"'x' {FINITE_PLACE} 3 has"),
    "a y that is no number": (put("y", [4, 9], np.nan), f"'y' {FINITE_PLACE} 4 has"),
    "a y without end": (put("y", 4, -np.inf), f"'y' {FINITE_PLACE} 4 has"),
    "an x beyond every retina": (put("x", [3, 7], 1e300), f"'x' {FAR_PLACE} 3 has"),
    "an x a little too far": (put("x", 5, -1.000001e6), f"'x' {FAR_PLACE} 5 has"),
    "a y beyond every retina": (put("y", [4, 9], -1e300), f"'y' {FAR_PLACE} 4 has"),
    "a radius of 0": (put("radius", [2, 8], 0.0), RADIUS),
    "a radius below 0": (put("radius", 2, -0.01), RADIUS),
    "a radius that is no number": (put("radius", 2, np.nan), RADIUS),
    "a radius without end": (put("radius", 2, np.inf), RADIUS),
    "a vessel type of 0": (put("vtype", [4, 10], 0), f"{VTYPE} 0"),
    "a vessel type of 3": (put("vtype", 4, 3), f"{VTYPE} 3"),
    "an a below 0": (put("a", [3, 8], -1), f"'a' {NAMES_A_NODE} -1"),
    "an a beyond the nodes": (put("a", 3, 12), f"'a' {NAMES_A_NODE} 12"),
    "a b below 0": (put("b", [3, 8], -1), f"'b' {NAMES_A_NODE} -1"),
    "a b beyond the nodes": (put("b", 3, 12), f"'b' {NAMES_A_NODE} 12"),
    "two nodes of one kind at one place": (
        two_nodes_at_one_place,
        "Two drawn nodes of one kind stand at one place.*the nodes 1 and 2 of the type 1",
    ),
    "a node that is the a of two pieces": (
        put("a", 2, 1),
        r"the end away from the root \('a'\) of one piece at the most; node 1 is that",
    ),
    "an x that is text": (as_type("x", str), f"'x' {NUMBERS}"),
    "a radius of truth values": (as_type("radius", bool), f"'radius' {NUMBERS}"),
    "a vessel type in fractions": (as_type("vtype", float), f"'vtype' {WHOLE_NUMBERS}"),
    "an a in fractions": (as_type("a", float), f"'a' {WHOLE_NUMBERS}"),
    "a b that is text": (as_type("b", str), f"'b' {WHOLE_NUMBERS}"),
    "an x on two axes": (on_two_axes, f"'x' {NUMBERS}.*shape \\(2, 6\\)"),
}


@pytest.mark.parametrize("what", list(VESSELS_REFUSED))
def test_drawn_vessels_that_are_none_are_refused_by_name(what: str) -> None:
    """``grow`` refuses drawn vessels that are none, with the name of the entry and the
    first row that has it: arrays of other lengths than they must have, a place that is
    not finite or lies farther than a million mm from zero (where the arithmetic of the
    growth would raise while numpy raises), a radius that is not above 0, a vessel type
    that is neither 1 nor 2, a piece that names a node which is not there, two drawn
    nodes of one kind at one place, a node that is the end away from the root of two
    pieces, and arrays that are no numbers along one axis."""
    change, message = VESSELS_REFUSED[what]
    vessels = little()
    assert (len(vessels["x"]), len(vessels["a"])) == (12, 10)
    with pytest.raises(ValueError, match=message):
        grown(change(vessels))


def test_what_drawn_vessels_may_be() -> None:
    """Taken: the little vessels as they are; a node of an artery and a node of a vein
    at one place, where an artery and a vein cross in a node; lists in the place of
    arrays; and whole numbers for places."""
    vessels = little()
    assert len(grown(vessels).x) > 0
    at_one_place = put("y", 6, 0.0)(vessels)
    assert at_one_place["x"][6] == at_one_place["x"][0]
    assert grown(at_one_place).record["drawn_nodes"] == 12
    as_lists = {entry: values.tolist() for entry, values in vessels.items()}
    same_forest(grown(as_lists), grown(vessels))
    whole = put("y", slice(6, 12), 1.0)(vessels)
    whole["y"] = whole["y"].astype(np.int64)
    same_forest(grown(whole), grown(put("y", slice(6, 12), 1.0)(vessels)))
    # a place a million mm from zero is taken, in a box that holds no asking point
    far_x = np.tile(1e6 - 0.0078125 * np.arange(5, -1, -1), 2)
    far = put("x", slice(0, 12), far_x)(vessels)
    assert far["x"].max() == 1e6 and far["x"].min() == 1e6 - 5 * 0.0078125
    assert grown(far, box=(0.0, 0.0, 0.0, 0.0)).record["drawn_nodes"] == 12


def answers_nothing(px: np.ndarray, py: np.ndarray) -> None:
    """A mask that is a function and gives no answer."""


def answers_for_fewer(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.ones(len(px) - 1, dtype=bool)


def answers_on_two_axes(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.ones((len(px), 1), dtype=bool)


def answers_once(px: np.ndarray, py: np.ndarray) -> bool:
    return True


def answers_with_twos(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.full(len(px), 2.0)


def answers_with_no_number(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    answer = np.ones(len(px))
    answer[1] = np.nan
    return answer


def answers_with_text(px: np.ndarray, py: np.ndarray) -> str:
    return "everywhere"


def answers_with_words(px: np.ndarray, py: np.ndarray) -> np.ndarray:
    return np.full(len(px), "yes")


BOX_REFUSED = "'box' of the side trees is four finite numbers x0, x1, y0, y1 with x0 <= x1"
FAR_BOX = r"'box' of the side trees lies within 1e\+06 mm of zero, as the places of the drawn"
NO_CELL_NUMBERS = (
    r"of the side trees \(1e-13\) gives the cells of the box \(1000000.0, 1000000.0, 0.0, "
    r"0.0\) numbers beyond the whole numbers of 64 bits"
)
NO_ANSWER = (
    "'allowed' of the side trees answers with one truth value for every place that it is "
    r"asked, as an array of booleans, or of 0 and 1, of the shape \(\d+,\); "
)
GROW_REFUSED = {
    "a box of three numbers": ({"box": (0.0, 1.0, 0.0)}, BOX_REFUSED),
    "a box inside out in x": ({"box": (1.0, 0.0, 0.0, 1.0)}, BOX_REFUSED),
    "a box inside out in y": ({"box": (0.0, 1.0, 1.0, 0.0)}, BOX_REFUSED),
    "a box with a side that is no number": ({"box": (0.0, np.nan, 0.0, 1.0)}, BOX_REFUSED),
    "a box without end": ({"box": (0.0, np.inf, 0.0, 1.0)}, BOX_REFUSED),
    "a box that is text": ({"box": ("0", "1", "0", "1")}, BOX_REFUSED),
    "a box of truth values": ({"box": (False, True, False, True)}, BOX_REFUSED),
    "no box": ({"box": None}, BOX_REFUSED),
    "a box beyond the 64-bit numbers": ({"box": (0, 10**400, 0, 1)}, BOX_REFUSED),
    "a box beyond every retina": ({"box": (1e19, 1e19, 0.0, 1.0)}, FAR_BOX),
    "a box beyond every retina the other way": ({"box": (0.0, 1.0, -1e300, 0.0)}, FAR_BOX),
    "a box a little too far": ({"box": (0.0, 1.000001e6, 0.0, 1.0)}, FAR_BOX),
    "a pitch with which the cells of a box have no whole numbers": (
        {"box": (1e6, 1e6, 0.0, 0.0), "rule": dataclasses.replace(RULE, pitch=1e-13)},
        f"Number 'pitch' of the rule {NO_CELL_NUMBERS}",
    ),
    "a seed for a key": ({"key": 2026}, "'key' of the side trees is the key of an eye.*int"),
    "a key of another type": ({"key": np.int64(5)}, "'key' of the side trees.*got int64"),
    "an array of keys": ({"key": np.array([KEY])}, "'key' of the side trees.*got ndarray"),
    "a mask that is no function": (
        {"allowed": None},
        "'allowed' of the side trees is a function of places x and y.*got NoneType",
    ),
    "numbers of the rule as a dict": (
        {"rule": {"step": 0.01}},
        "The numbers of the side trees are a side_trees.Rule, or None.*got dict",
    ),
    "sends of another length": (
        {"sends": np.ones(11, dtype=bool)},
        r"'sends' of the side trees is one truth value per drawn node \(12\).*\(11,\)",
    ),
    "sends that are numbers": (
        {"sends": np.ones(12)},
        r"'sends' of the side trees is one truth value per drawn node \(12\).*float64",
    ),
    "a step with which a port has too many forced nodes": (
        {"rule": dataclasses.replace(RULE, step=1e-6)},
        r"Number 'step' of the rule of the side trees \(1e-06\) gives a port more than "
        "1000 forced nodes",
    ),
    "a step of numpy that is next to nothing": (
        {"rule": dataclasses.replace(RULE, step=np.float64(1e-320))},
        r"Number 'step' of the rule of the side trees \(1e-320\) gives a port more than "
        "1000 forced nodes",
    ),
    "a pitch that lays too many asking points": (
        {"rule": dataclasses.replace(RULE, pitch=1e-4)},
        r"Number 'pitch' of the rule of the side trees \(0.0001\) lays more than "
        "16777216 asking points in the box",
    ),
    "a pitch of numpy that is next to nothing": (
        {"rule": dataclasses.replace(RULE, pitch=np.float64(1e-320))},
        r"Number 'pitch' of the rule of the side trees \(1e-320\) lays more than "
        "16777216 asking points in the box",
    ),
    "a mask that answers nothing": (
        {"allowed": answers_nothing},
        NO_ANSWER + r"got NoneType, as an array of the type object and the shape \(\)",
    ),
    "a mask that answers for fewer places": (
        {"allowed": answers_for_fewer},
        NO_ANSWER + r"got ndarray, as an array of the type bool and the shape \(\d+,\)",
    ),
    "a mask that answers on two axes": (
        {"allowed": answers_on_two_axes},
        NO_ANSWER + r"got ndarray, as an array of the type bool and the shape \(\d+, 1\)",
    ),
    "a mask that answers once for all places": (
        {"allowed": answers_once},
        NO_ANSWER + r"got bool, as an array of the type bool and the shape \(\)",
    ),
    "a mask that answers with numbers that are no truth values": (
        {"allowed": answers_with_twos},
        NO_ANSWER + r"place 0 got",
    ),
    "a mask that answers with what is no number": (
        {"allowed": answers_with_no_number},
        NO_ANSWER + r"place 1 got",
    ),
    "a mask that answers with text": (
        {"allowed": answers_with_text},
        NO_ANSWER + r"got str, as an array of the type <U10 and the shape \(\)",
    ),
    "a mask that answers with a word for every place": (
        {"allowed": answers_with_words},
        NO_ANSWER + r"got ndarray, as an array of the type <U3 and the shape \(\d+,\)",
    ),
}


@pytest.mark.parametrize("what", list(GROW_REFUSED))
def test_what_grow_cannot_use_is_refused_by_name(what: str) -> None:
    """``grow`` refuses, with the name of the argument: a box that is not four finite
    numbers with x0 <= x1 and y0 <= y1 or that lies farther from zero than a place may,
    where the cells of the asking lattice would have no whole numbers (and a pitch so
    small that they have none in a box that is taken), a key that is no
    ``numpy.uint64``, a mask that is no function, numbers of the rule that are no
    ``Rule``, ``sends`` that is not one truth value per drawn node, and two numbers with
    which a forest would take memory without bound, also where they are numbers of numpy
    so small that a quotient by them would raise while numpy raises. And it holds what
    the mask answers where it asks:
    one truth value for every place, as an array of booleans or of 0 and 1 of the shape
    of the places. A function that returns nothing, an answer for another number of
    places, numbers that are no truth values and text are refused by the name of the
    mask."""
    given, message = GROW_REFUSED[what]
    with pytest.raises(ValueError, match=message):
        grown(little(), **given)


def test_a_mask_is_held_at_every_asking() -> None:
    """A mask is asked more than once while a forest grows: for the forced nodes of the
    candidates, for the asking points, and in every round for the nodes that are new.
    One that answers rightly at its first askings and with nothing at a later one is
    refused there by the name of the mask, at the second asking as at the fourth; and
    one that answers rightly at every asking is asked more often than that."""
    asked: list[int] = []

    def right_at_first(askings: int) -> side_trees.Mask:
        def allowed(px: np.ndarray, py: np.ndarray) -> Any:
            asked.append(len(px))
            return everywhere(px, py) if len(asked) <= askings else None

        return allowed

    whole = grown(little(), allowed=right_at_first(10**6))
    assert len(asked) > 4 and len(whole.x) > asked[0] > 0
    assert asked[1] == whole.record["asking_points_in_the_box"]
    for askings in (1, 3):
        asked.clear()
        with pytest.raises(ValueError, match=NO_ANSWER + "got NoneType"):
            grown(little(), allowed=right_at_first(askings))
        assert len(asked) == askings + 1


def test_what_a_mask_may_answer(drawn: Drawn, forest: side_trees.Forest) -> None:
    """Taken: truth values, 0 and 1 as whole numbers or as fractions, and a list of
    them. Each gives the forest that the booleans give."""

    def as_whole_numbers(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        return outside_the_zone(px, py).astype(np.int64)

    def as_fractions(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        return outside_the_zone(px, py).astype(np.float64)

    def as_a_list(px: np.ndarray, py: np.ndarray) -> list[bool]:
        return outside_the_zone(px, py).tolist()

    for answer in (as_whole_numbers, as_fractions, as_a_list):
        same_forest(grown(drawn, allowed=answer), forest)


RULE_REFUSED = (
    ("step", 0.0, "is above 0"),
    ("step", -0.01, "is above 0"),
    ("step", np.nan, "is one finite number"),
    ("step", "0.01", "is one finite number"),
    ("step", True, "is one finite number"),
    ("step", 10**400, "is one finite number"),
    ("pull", -(10**400), "is one finite number"),
    ("pitch", 0.0, "is above 0"),
    ("pull", 0.0, "is above 0"),
    ("pull", np.inf, "is one finite number"),
    ("port_every", 0.0, "is above 0"),
    ("lumen_unit", 0.0, "is above 0"),
    ("lumen_port_share", 0.0, "is above 0"),
    ("apart", -0.01, "is 0 or more"),
    ("served", -1.0, "is 0 or more"),
    ("forced_other", -0.06, "is 0 or more"),
    ("jitter", -0.1, "is 0 or more"),
    ("jitter", 0.6, "is at most 0.5"),
    ("rounds", -1, "is a whole number of 0 or more"),
    ("rounds", 60.0, "is a whole number of 0 or more"),
    ("rounds", True, "is a whole number of 0 or more"),
    ("rounds", 1001, "is at most 1000"),
    ("rounds", 10**12, "is at most 1000"),
    ("lumen_port_share", 1.000001, "is at most 1, the whole lumen of the drawn vessel"),
    ("lumen_port_share", 5.0, "is at most 1, the whole lumen of the drawn vessel"),
    ("children", 0, "is a whole number of 1 or more"),
    ("tip_steps", 0, "is a whole number of 1 or more"),
    ("tip_steps", 2.5, "is a whole number of 1 or more"),
    ("tip_steps", 1001, "is at most 1000, the most forced nodes that a port has"),
    ("tip_steps", 50000, "is at most 1000, the most forced nodes that a port has"),
    ("tip_steps", 10**400, "is at most 1000, the most forced nodes that a port has"),
    ("lean", np.nan, "is one finite number"),
    ("back", np.nan, "is one finite number"),
    ("straight", None, "is one finite number"),
)


@pytest.mark.parametrize("name, value, words", RULE_REFUSED)
def test_a_number_with_which_no_forest_can_be_grown_is_refused_by_name(
    name: str, value: Any, words: str
) -> None:
    """The record of the numbers refuses, when it is made, a number with which no forest
    can be grown, by the name of the number: among them more than 1,000 rounds, more
    than 1,000 forced nodes of a tree at the end of a drawn vessel, a tree that is wider
    at a side than the vessel which it leaves, and a whole number beyond every 64-bit
    number, which is no finite number of the rule whatever its sign."""
    with pytest.raises(ValueError, match=f"Number '{name}' of the rule of the side trees"):
        side_trees.Rule(**{name: value})
    with pytest.raises(ValueError, match=words):
        dataclasses.replace(RULE, **{name: value})


def test_the_record_of_the_numbers_and_what_it_takes() -> None:
    """Every number of the record is refused by its name when it is given as text; the
    thinnest piece of a kind is not above its widest; the record cannot be written to; a
    name that it does not have is a ``TypeError`` of the record. Taken: no round at all
    and a thousand rounds, a thousand forced nodes of a tree at an end, a share that goes
    back, the whole lumen of a drawn vessel at a side, numbers of numpy, and whole
    numbers for lengths, also one that only a 64-bit number holds."""
    for name in THE_NUMBERS_OF_THE_RULE:
        with pytest.raises(ValueError, match=f"Number '{name}' of the rule"):
            side_trees.Rule(**{name: "1"})
    for kind, low, high in (
        ("artery", 0.0, 2.59),
        ("artery", 3.0, 2.59),
        ("vein", 1.42, 1.0),
    ):
        names = f"Numbers 'lumen_lo_{kind}' and 'lumen_hi_{kind}' of the rule"
        with pytest.raises(ValueError, match=names):
            side_trees.Rule(**{f"lumen_lo_{kind}": low, f"lumen_hi_{kind}": high})
    with pytest.raises(dataclasses.FrozenInstanceError):
        RULE.step = 0.02  # type: ignore[misc]
    with pytest.raises(TypeError, match="unexpected keyword argument 'reach'"):
        side_trees.Rule(reach=1.0)  # type: ignore[call-arg]
    taken = side_trees.Rule(
        rounds=0, back=-1.0, straight=-0.5, pull=np.float64(0.2), children=np.int64(3), near=1
    )
    assert (taken.rounds, taken.back, taken.near) == (0, -1.0, 1)
    most = side_trees.Rule(rounds=1000, lumen_port_share=1.0, tip_steps=1000)
    assert (most.rounds, most.lumen_port_share, most.tip_steps) == (1000, 1.0, 1000)
    assert side_trees.Rule(pull=10**30).pull == 10**30
    assert side_trees.Rule(lumen_lo_vein=2.0, lumen_hi_vein=2.0).lumen_hi_vein == 2.0
    assert RULE == side_trees.Rule() and RULE != taken


def put_in(values: tuple[float, ...], rows: list[int], value: float) -> np.ndarray:
    """Numbers as an array, with one value at some rows."""
    column = np.array(values, dtype=float)
    column[rows] = value
    return column


def cuts_with(**entries: Any) -> dict[str, np.ndarray]:
    """The forest of the cuts as a mapping of arrays, with entries in the place of its
    own; an entry that is given as None is left out."""
    forest, _, _ = forest_for_the_cuts()
    for entry, values in entries.items():
        if values is None:
            del forest[entry]
        else:
            forest[entry] = np.asarray(values)
    return forest


BEYOND_OF_THE_CUTS = tuple(forest_for_the_cuts()[0]["beyond"].tolist())
NO_BEYOND = (
    "'beyond' of the side trees is a finite number above 0, the tree beyond a piece with "
    "the piece itself; node"
)
NO_CAPILLARY = "'capillary_lumen' of the side trees is one finite number above 0, mm; got"
LUMENS_REFUSED = {
    "a capillary lumen of 0": ({"capillary_lumen": 0.0}, NO_CAPILLARY),
    "a capillary lumen below 0": ({"capillary_lumen": -0.007}, NO_CAPILLARY),
    "a capillary lumen that is text": ({"capillary_lumen": "0.007"}, NO_CAPILLARY),
    "a capillary lumen without end": ({"capillary_lumen": np.inf}, NO_CAPILLARY),
    "a capillary lumen that is no number": ({"capillary_lumen": np.nan}, NO_CAPILLARY),
    "a capillary lumen that is a truth value": ({"capillary_lumen": True}, NO_CAPILLARY),
    "no capillary lumen": ({"capillary_lumen": None}, NO_CAPILLARY),
    "a capillary lumen beyond every 64-bit number": (
        {"capillary_lumen": 10**400},
        NO_CAPILLARY,
    ),
    "port radii of another length": (
        {"port_radius": np.full(4, 0.02)},
        r"'port_radius' of the side trees is one number per tree \(5\).*\(4,\)",
    ),
    "port radii that are text": (
        {"port_radius": np.full(5, "0.02")},
        r"'port_radius' of the side trees is one number per tree \(5\)",
    ),
    "a port radius of 0": (
        {"port_radius": np.array([0.02, 0.0, 0.02, 0.0, 0.02])},
        "'port_radius' of the side trees is a finite number above 0; tree 1 has",
    ),
    "a port radius that is no number": (
        {"port_radius": np.array([0.02, 0.02, 0.02, np.nan, 0.02])},
        "'port_radius' of the side trees is a finite number above 0; tree 3 has",
    ),
    "numbers of the rule as a dict": (
        {"rule": {"lumen_unit": 0.025}},
        "The numbers of the side trees are a side_trees.Rule, or None",
    ),
    "a beyond that is no number": (
        {"forest": cuts_with(beyond=put_in(BEYOND_OF_THE_CUTS, [3, 7], np.nan))},
        f"{NO_BEYOND} 3 has",
    ),
    "a beyond of 0": (
        {"forest": cuts_with(beyond=put_in(BEYOND_OF_THE_CUTS, [5, 9], 0.0))},
        f"{NO_BEYOND} 5 has",
    ),
    "a beyond below 0": (
        {"forest": cuts_with(beyond=put_in(BEYOND_OF_THE_CUTS, [1], -0.01))},
        f"{NO_BEYOND} 1 has",
    ),
    "a beyond without end": (
        {"forest": cuts_with(beyond=put_in(BEYOND_OF_THE_CUTS, [2], np.inf))},
        f"{NO_BEYOND} 2 has",
    ),
    "a beyond that is text": (
        {"forest": cuts_with(beyond=[str(value) for value in BEYOND_OF_THE_CUTS])},
        r"'beyond' of the side trees is one number per node \(12\); got an array of the "
        "type <U",
    ),
    "a beyond of truth values": (
        {"forest": cuts_with(beyond=[True] * 12)},
        r"'beyond' of the side trees is one number per node \(12\).*type bool",
    ),
    "a beyond of another length": (
        {"forest": cuts_with(beyond=BEYOND_OF_THE_CUTS[:-1])},
        r"'beyond' of the side trees is one number per node \(12\).*shape \(11,\)",
    ),
    "a beyond for nodes whose parents have no axis": (
        {"forest": cuts_with(parent=np.array(-1))},
        r"'beyond' of the side trees is one number per node \(an array of the shape \(\)\); "
        r"got an array of the type float64 and the shape \(12,\)",
    ),
    "port radii for trees whose ports have no axis": (
        {"forest": cuts_with(port_tip=np.array(True))},
        r"'port_radius' of the side trees is one number per tree \(an array of the shape "
        r"\(\)\); got an array of the type float64 and the shape \(5,\)",
    ),
    "a forest without what lies beyond": (
        {"forest": cuts_with(beyond=None)},
        "'forest' of the side trees has an entry 'beyond', which is read here; the "
        "mapping that was given lacks it",
    ),
    "a forest that does not say which trees go on from an end": (
        {"forest": cuts_with(port_tip=None)},
        "'forest' of the side trees has an entry 'port_tip', which is read here",
    ),
    "no forest": (
        {"forest": None},
        "'forest' of the side trees is a side_trees.Forest or a mapping of its arrays, as "
        "a saved forest is; got NoneType",
    ),
    "a list for a forest": (
        {"forest": [BEYOND_OF_THE_CUTS]},
        "'forest' of the side trees is a side_trees.Forest or a mapping.*got list",
    ),
}


@pytest.mark.parametrize("what", list(LUMENS_REFUSED))
def test_what_the_lumens_cannot_use_is_refused_by_name(what: str) -> None:
    """``lumens`` refuses, with the name of the argument, a capillary lumen that is not
    one finite number above 0, a whole number beyond every 64-bit number among it, port
    radii that are not one finite number above 0 for every tree, numbers of the rule
    that are no ``Rule``, what is neither a forest nor a mapping of its arrays, a
    mapping that lacks an entry that is read, and a ``beyond`` that is not one finite
    number above 0 for every node. The two refusals that count the nodes and the trees
    say their words also where the array that is counted has no axis."""
    given, message = LUMENS_REFUSED[what]
    asked = {
        "forest": cuts_with(),
        "capillary_lumen": CAPILLARY,
        "port_radius": np.full(5, 0.02),
        **given,
    }
    with pytest.raises(ValueError, match=message):
        side_trees.lumens(**asked)


def test_the_lumens_end_whatever_they_are_given() -> None:
    """A forest of three nodes that is written out by hand, as a saved forest is, with a
    ``beyond`` that is no number: it is refused by name before the lumens are handed
    down from piece to piece, where a number that is not equal to itself would never
    come to rest. Without that door this test fails for want of an error, because the
    passes are counted. And parents that run in a ring, which growth never gives, come
    to rest as well: every node of the ring has the least lumen of the ring. A forest of
    nothing has no lumen."""
    forest = by_hand(
        vtype=[ARTERY, ARTERY, ARTERY],
        tree=[0, 0, 0],
        parent=[-1, 0, 1],
        beyond=[0.03, np.nan, 0.01],
        port_tip=[True],
    )
    with pytest.raises(ValueError, match=f"{NO_BEYOND} 1 has"):
        side_trees.lumens(forest, CAPILLARY, np.array([0.02]))
    forest["beyond"] = np.array([0.03, 0.02, 0.01])
    assert (np.diff(side_trees.lumens(forest, CAPILLARY, np.array([0.02]))) <= 0).all()

    unit = RULE.lumen_unit
    ring = by_hand(
        vtype=[ARTERY] * 5,
        tree=[0] * 5,
        parent=[4, 0, 1, 2, 3],
        beyond=[27 * unit, 8 * unit, 27 * unit, 0.4 * unit, 27 * unit],
        port_tip=[True],
    )
    lumen = side_trees.lumens(ring, CAPILLARY, np.array([0.02]))
    assert lumen.tolist() == [LO[ARTERY]] * 5

    nothing = {entry: np.zeros(0, dtype=np.int64) for entry in ("vtype", "tree", "parent")}
    nothing.update(beyond=np.zeros(0), port_tip=np.zeros(0, dtype=bool))
    assert side_trees.lumens(nothing, CAPILLARY, np.zeros(0)).shape == (0,)


LATTICE_REFUSED = {
    "a pitch of 0": ({"pitch": 0.0}, "'pitch' of the asking lattice of the side trees is"),
    "a pitch below 0": ({"pitch": -0.025}, "'pitch' of the asking lattice.*above 0, mm"),
    "a pitch that is no number": ({"pitch": np.nan}, "'pitch' of the asking lattice"),
    "a pitch without end": ({"pitch": np.inf}, "'pitch' of the asking lattice"),
    "a pitch that is text": ({"pitch": "0.025"}, "'pitch' of the asking lattice.*'0.025'"),
    "a pitch that is a truth value": ({"pitch": True}, "'pitch' of the asking lattice"),
    "a pitch beyond every 64-bit number": ({"pitch": 10**400}, "'pitch' of the asking"),
    "no pitch": ({"pitch": None}, "'pitch' of the asking lattice.*got None"),
    "a pitch that lays too many points": (
        {"pitch": 1e-4},
        r"'pitch' of the asking lattice of the side trees \(0.0001\) lays more than "
        "16777216 asking points in the box",
    ),
    "a pitch of numpy that is next to nothing": (
        {"pitch": np.float64(1e-320)},
        r"'pitch' of the asking lattice of the side trees \(.*1e-320.*\) lays more than",
    ),
    "a jitter below 0": ({"jitter": -0.1}, "'jitter' of the asking lattice.*from 0 to 0.5"),
    "a jitter above a half": ({"jitter": 0.6}, "'jitter' of the asking lattice"),
    "a jitter of 5": ({"jitter": 5}, "'jitter' of the asking lattice.*got 5"),
    "a jitter that is no number": ({"jitter": np.nan}, "'jitter' of the asking lattice"),
    "a jitter that is text": ({"jitter": "0.5"}, "'jitter' of the asking lattice.*'0.5'"),
    "a jitter that is a truth value": ({"jitter": False}, "'jitter' of the asking lattice"),
    "a box inside out": ({"box": (1.0, 0.0, 0.0, 1.0)}, BOX_REFUSED),
    "a box beyond the 64-bit numbers": ({"box": (0, 10**400, 0, 1)}, BOX_REFUSED),
    "a box beyond every retina": ({"box": (1e19, 1e19, 0.0, 1.0)}, FAR_BOX),
    "a box beyond every retina the other way": ({"box": (-1e19, 0.0, 0.0, 1.0)}, FAR_BOX),
    "a box a little too far": ({"box": (0.0, 1.0, 0.0, 1.000001e6)}, FAR_BOX),
    "a pitch with which the cells of a box have no whole numbers": (
        {"pitch": 1e-13, "box": (1e6, 1e6, 0.0, 0.0)},
        f"'pitch' of the asking lattice {NO_CELL_NUMBERS}",
    ),
}


@pytest.mark.parametrize("what", list(LATTICE_REFUSED))
def test_what_the_asking_lattice_cannot_use_is_refused_by_name(what: str) -> None:
    """``asking_lattice`` has doors of its own: a pitch that is not one finite number
    above 0, a jitter that is not one finite number from 0 to 0.5, text and a truth
    value for either, a box that is none or that lies farther from zero than a place
    may, a pitch that lays more than 2^24 points in the box and a pitch so small that
    the cells of the box have no whole numbers of 64 bits are refused by name, before an
    array is made and also while numpy raises."""
    given, message = LATTICE_REFUSED[what]
    asked = {"key": KEY, "pitch": RULE.pitch, "box": BOX, "jitter": RULE.jitter, **given}
    with pytest.raises(ValueError, match=message):
        side_trees.asking_lattice(**asked)


def test_what_the_asking_lattice_takes() -> None:
    """Taken: numbers of numpy and whole numbers for the pitch and the jitter, which give
    the points that the same numbers of Python give. The bound on the points is 2^24: a
    box of 4,092 by 4,091 cells, which with the five more each way that the count takes
    are 4,097 by 4,096, is refused before an array is made. A box may lie as far from
    zero as a place may, a million mm, and has its points there."""
    box = (0.0, 6.0, -2.0, 3.0)
    x, y = side_trees.asking_lattice(KEY, 0.5, box, 0.25)
    assert len(x) == 120
    for pitch, jitter in ((np.float64(0.5), np.float64(0.25)), (np.float32(0.5), 0.25)):
        px, py = side_trees.asking_lattice(KEY, pitch, box, jitter)
        assert np.array_equal(px, x) and np.array_equal(py, y)
    wx, wy = side_trees.asking_lattice(KEY, 1, box, 0)
    assert sorted(wx.tolist()) == sorted([0.5, 1.5, 2.5, 3.5, 4.5, 5.5] * 5)
    assert sorted(wy.tolist()) == sorted([-1.5, -0.5, 0.5, 1.5, 2.5] * 6)
    assert (4091 + 5) ** 2 == 2**24 == 16_777_216
    with pytest.raises(ValueError, match="lays more than 16777216 asking points"):
        side_trees.asking_lattice(KEY, 1.0, (0.0, 4092.0, 0.0, 4091.0), 0.5)
    far_x, far_y = side_trees.asking_lattice(
        KEY, 0.5, (1e6 - 2.0, 1e6, -1e6, 1.0 - 1e6), 0.25
    )
    assert len(far_x) == 8 and far_x.min() >= 1e6 - 2.0 and far_x.max() < 1e6
    assert far_y.min() >= -1e6 and far_y.max() < 1.0 - 1e6


def test_what_the_cuts_cannot_use_is_refused_by_name() -> None:
    """Both cuts refuse by name what is neither a forest nor a mapping of its arrays, a
    mapping that lacks an entry that they read, drawn arrays of two lengths or on two
    axes, and a box that is none, one with a side that is a whole number beyond every
    64-bit number among them. An entry that they do not read may be missing, and what
    the arrays hold they take as given."""
    forest, drawn, box = forest_for_the_cuts()
    given = (drawn["x"], drawn["y"], drawn["vtype"])
    one_length = "'drawn_x', 'drawn_y' and 'drawn_vtype' of the side trees have one entry"
    for cut in (side_trees.cut, side_trees.cut_by_node):
        with pytest.raises(ValueError, match="'forest' of the side trees is a side_trees"):
            cut(None, *given, box)
        for entry in ("born", "port_vtype", "parent", "along"):
            lacks = f"'forest' of the side trees has an entry '{entry}', which is read here"
            with pytest.raises(ValueError, match=lacks):
                cut(cuts_with(**{entry: None}), *given, box)
        for short in range(3):
            arrays = [
                values[:-1] if number == short else values
                for number, values in enumerate(given)
            ]
            with pytest.raises(ValueError, match=f"{one_length} per drawn node along one"):
                cut(forest, *arrays, box)
        with pytest.raises(ValueError, match=r"got the shapes \(5, 1\), \(5,\) and \(5,\)"):
            cut(forest, given[0].reshape(5, 1), given[1], given[2], box)
        with pytest.raises(ValueError, match=BOX_REFUSED):
            cut(forest, *given, (0.4, 1.6, 0.5))
        with pytest.raises(ValueError, match=BOX_REFUSED):
            cut(forest, *given, (0, 10**400, 0, 1))
        without = cuts_with(port_tip=None)
        assert np.array_equal(
            cut(without, *given, box)["of_forest"], cut(forest, *given, box)["of_forest"]
        )


##############################################
# The module, read as its source             #
##############################################

OF_NUMPY = {
    *("arange", "array", "asarray", "ascontiguousarray", "bincount", "bool_", "cbrt"),
    *("ceil", "column_stack", "concatenate", "cumsum", "flatnonzero", "float64"),
    *("floating", "floor", "fromiter", "full", "inf", "int64", "integer", "isfinite"),
    *("lexsort", "maximum", "minimum", "ndarray", "ones", "repeat", "sqrt", "tile"),
    *("uint64", "unique", "where", "zeros"),
}
OF_TISSUE = {"STREAMS", "cell_names", "hash01", "hash_u64"}
OF_A_KD_TREE = {"query", "query_ball_point", "query_pairs"}
IMPORTED = {
    "dataclasses.dataclass",
    "dataclasses.field",
    "dataclasses.fields",
    "typing.Callable",
    "typing.Mapping",
    "numpy",
    "scipy.spatial.cKDTree",
    "vivarium_eye_vessels.retina.tissue",
}
PUBLIC = {
    *("ARTERY", "VEIN", "Box", "Mask", "Rule", "Forest"),
    *("STREAM_ASK", "STREAM_PORT", "STREAM_NODE", "STREAM_RANK"),
    *("asking_lattice", "crossing", "grow", "lumens", "cut", "cut_by_node"),
}
# Names under which a function of the numerical library would decide something that the
# rule decides with sums, products, quotients and square roots.
NOT_OF_THE_RULE = {
    *("hypot", "sin", "cos", "tan", "arctan", "arctan2", "arcsin", "arccos", "exp"),
    *("log", "log2", "log10", "power", "float_power", "pow", "dot", "matmul", "einsum"),
    *("linalg", "deg2rad", "radians", "pi", "math"),
}


def source_of_the_module() -> ast.Module:
    return ast.parse(Path(side_trees.__file__).read_text(encoding="utf-8"))


def test_the_module_computes_with_the_names_that_are_listed_and_no_others() -> None:
    """Read from its syntax tree: the names of numpy that the module uses are exactly
    those listed here, with no hypotenuse, no sine and no cosine among them; it has no
    power operator and no matrix product; the one cube root stands in ``lumens``; of a
    KD tree it asks three things, and of ``tissue`` four names."""
    tree = source_of_the_module()
    of: dict[str, set[str]] = {"np": set(), "tissue": set()}
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            if node.value.id in of:
                of[node.value.id].add(node.attr)
    assert of["np"] == OF_NUMPY and len(OF_NUMPY) == 33
    assert of["tissue"] == OF_TISSUE
    assert not any(isinstance(node, (ast.Pow, ast.MatMult)) for node in ast.walk(tree))
    names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not names & NOT_OF_THE_RULE
    assert OF_A_KD_TREE <= names and not names & {"query_ball_tree", "sparse_distance_matrix"}

    def cube_roots(part: ast.AST) -> int:
        return sum(
            isinstance(node, ast.Attribute) and node.attr == "cbrt" for node in ast.walk(part)
        )

    (lumens,) = (
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "lumens"
    )
    assert cube_roots(tree) == cube_roots(lumens) == 1


def test_the_module_imports_tissue_alone_of_the_package_and_makes_no_generator() -> None:
    """The module knows nothing of the retina: of the package it imports ``tissue``
    alone, and beside it numpy, the KD tree of scipy and two modules of the standard
    library. It makes no random generator and names none. Every hash that it asks is
    asked under one of its four streams, which it reads from ``tissue.STREAMS`` by
    their names, and none is asked with ``any_stream``."""
    tree = source_of_the_module()
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0 and node.module is not None
            imported.update(f"{node.module}.{alias.name}" for alias in node.names)
    assert imported == IMPORTED
    names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not names & {"random", "default_rng", "RandomState", "Generator", "SeedSequence"}

    streams: dict[str, Any] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name.startswith("STREAM_"):
                value = node.value
                assert isinstance(value, ast.Subscript) and isinstance(
                    value.slice, ast.Constant
                )
                assert ast.unparse(value.value) == "tissue.STREAMS"
                streams[name] = value.slice.value
    assert streams == {
        "STREAM_ASK": "side_tree_ask",
        "STREAM_PORT": "side_tree_port",
        "STREAM_NODE": "side_tree_node",
        "STREAM_RANK": "side_tree_rank",
    }
    hashes = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            assert "any_stream" not in {keyword.arg for keyword in node.keywords}
            if ast.unparse(node.func) in ("tissue.hash_u64", "tissue.hash01"):
                hashes += 1
                assert isinstance(node.args[1], ast.Name) and node.args[1].id in streams
    assert hashes == 11
    assert "any_stream" not in Path(side_trees.__file__).read_text(encoding="utf-8")


def test_what_the_module_gives_to_others_and_how_it_is_written() -> None:
    """The names that the module defines without an underscore; every function, a
    nested one too, with a type hint on every argument and on what it returns; and a
    docstring on the module and on what it gives to others."""
    tree = source_of_the_module()
    defined: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            defined.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                found = target.elts if isinstance(target, ast.Tuple) else [target]
                defined.update(name.id for name in found if isinstance(name, ast.Name))
    assert {name for name in defined if not name.startswith("_")} == PUBLIC
    for name in PUBLIC:
        assert hasattr(side_trees, name), name
    assert (side_trees.ARTERY, side_trees.VEIN) == (ARTERY, VEIN)

    functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    assert len(functions) > 20
    assert not any(
        isinstance(node, (ast.Lambda, ast.AsyncFunctionDef)) for node in ast.walk(tree)
    )
    for function in functions:
        arguments = function.args
        every = arguments.posonlyargs + arguments.args + arguments.kwonlyargs
        every += [extra for extra in (arguments.vararg, arguments.kwarg) if extra is not None]
        assert function.returns is not None, function.name
        for argument in every:
            assert argument.annotation is not None or argument.arg == "self", function.name
    assert ast.get_docstring(tree)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in PUBLIC:
            assert ast.get_docstring(node), node.name


##############################################
# The forest of a grown eye                  #
##############################################


def test_the_forest_of_a_grown_eye_stands_on_the_fine_mesh_and_crosses_nothing(
    capillary_eye: tuple[dict[str, Any], Any],
    capillary_plan: wiring.EyePlan,
    capillary_eye_file: Path,
) -> None:
    """The forest of the eye that the session keeps for the fields of the capillary
    beds, grown once on the drawn vessels of its plan over the whole of its finely
    meshed retina. It has trees of both kinds in their thousands; every node stands on
    the fine mesh less the inset of a field, outside the avascular zone and the nerve
    head, and the forest reaches the border of the mesh; no tree piece has a point in
    common with another or with a drawn piece; the two kinds keep their distance; and a
    process of its own, which is handed the eye in a file, grows the same forest.
    Nothing of this forest is pinned: the node table of an eye is not the same on every
    machine."""
    state, _ = capillary_eye
    forest, drawn, allowed = forest_of_an_eye(state, capillary_plan)
    assert len(forest.x) > 100_000
    for kind in (ARTERY, VEIN):
        assert (forest.port_vtype == kind).sum() > 1000, kind
    assert forest.port_tip.sum() > 300 and (~forest.port_tip).sum() > 1000

    axis_x, axis_y = (float(value) for value in state["params"]["fine_axes"])
    inset = float(capillary_plan.params["fine_inset"])
    on_the_mesh = (forest.x / (axis_x - inset)) ** 2 + (forest.y / (axis_y - inset)) ** 2
    assert 0.98 < on_the_mesh.max() <= 1.0
    assert allowed(forest.x, forest.y).all()
    assert np.hypot(forest.x, forest.y).min() < 0.6
    disc = np.asarray(state["anat"]["disc"], dtype=float)
    from_the_disc = np.hypot(forest.x - disc[0], forest.y - disc[1])
    assert 1.05 < from_the_disc.min() / float(state["anat"]["disc_radius"]) < 1.2

    counted = crossings(forest, drawn)
    assert counted["pairs of tree pieces asked"] > 20
    assert counted["pairs of a tree piece and a drawn piece asked"] > 20
    assert [counted[what] for what in NO_CROSSING] == [0, 0, 0, 0]
    assert least_between(forest, ARTERY, VEIN) > RULE.apart
    pieces, hang = by_a_loop(forest.parent)
    assert np.array_equal(forest.along, RULE.step * pieces)
    assert np.array_equal(forest.beyond, RULE.step * hang)

    assert in_a_process(OF_AN_EYE_IN_A_PROCESS, str(capillary_eye_file)) == digest(forest)
