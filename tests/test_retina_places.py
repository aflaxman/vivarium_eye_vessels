"""The places of a field: where its pathways meet its capillary beds, the removal of
what lies on no way, and the ties of bare terminals.

The rules are held four ways. Graphs and trees are drawn by hand, so that the answer is
known before the module is asked. The rules of the places are stated here a second
time, one pathway and one node at a time and in the words of their items, and the
places of an eye that is grown on a coarse plexus have to be that statement, in a box at
the fovea, in one beside it, in one at the nerve head and in one far out. The removal
is held to what it is said to be: a piece stays when it lies on a way without a
repeated node from a drawn artery to a drawn vein, which is found here by going through
all such ways. And where the reference of the capillary beds is cached, the places of
its three eyes have to be those of the generator with which the pattern was built and
measured, to the last bit and in its order, and that generator has to save its networks
with the removal and the ties of the package in the place of its own.

The boxes are not square about the origin, so that a box read as x0, y0, x1, y1 where it
is x0, x1, y0, y1 is another piece of tissue and fails.
"""

import ast
import copy
import dataclasses
import functools
import itertools
import random
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from reference import compare, convert, record_stages, sources

from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    beds,
    fields,
    geometry,
    interchange,
    network,
    places,
    plexus,
    tissue,
    wiring,
)
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.retina.places import PathwayPlaces
from vivarium_eye_vessels.retina.tissue import Box

SEED = 11
KEY = tissue.seed_key(SEED)
# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
P = bed_params.PARAMS
# The plans of this file are made of the node table as it is, every row of it drawn,
# whatever the default of ``stems`` is: the trees drawn by hand and what is pinned of
# the seed were laid out and measured on that rule. What kept segments and stems make
# of a node table is held in ``test_retina_drawn_table.py``, and fields that are built
# with them in the tests of a field.
EVERY_ROW = {"stems": 0}
UM = 1e-3
PLACE, RING, COLLECTING, SWIRL = (
    tissue.STREAMS[name] for name in ("place", "ring", "collecting", "swirl")
)
PASSING, DRAINING, FEEDING = 0, 1, 2
CAPILLARY = 3
# The roles of the vessels that the places lay, as the files of a network number them.
ARTERIOLE, VENULE, ARTERIOLE_BETWEEN, VENULE_BETWEEN, COLLECTING_VENULE, TERMINAL_RING = (
    interchange.ROLES.index(name)
    for name in (
        "arteriole of a bed",
        "venule of a bed",
        "arteriole between beds",
        "venule between beds",
        "collecting venule of the deep bed",
        "terminal ring",
    )
)


#########################################
# What lies on no way: graphs by hand   #
#########################################


class Sketch:
    """A graph of a field drawn by hand: nodes at places, each of a drawn artery, of a
    drawn vein or of neither, and pieces between them."""

    def __init__(self) -> None:
        self.x: list[float] = []
        self.y: list[float] = []
        self.vessel: list[int] = []
        self.a: list[int] = []
        self.b: list[int] = []
        self.what: list[str] = []

    def node(self, x: float, y: float, vessel: int = 0) -> int:
        """A node; ``vessel`` makes it a node of a drawn artery or vein."""
        self.x.append(x)
        self.y.append(y)
        self.vessel.append(vessel)
        return len(self.x) - 1

    def piece(self, first: int, second: int, what: str = "may go") -> int:
        """A piece that may go, that stays (of the nerve fibre bed) or that is drawn."""
        self.a.append(first)
        self.b.append(second)
        self.what.append(what)
        return len(self.a) - 1

    def strand(
        self, first: int, last: int, pieces: int = 3, bow: float = 0.0, what: str = "may go"
    ) -> list[int]:
        """A chain of pieces from one node to another through new nodes, on a line
        that bows sideways by ``bow`` mm."""
        x0, y0, x1, y1 = self.x[first], self.y[first], self.x[last], self.y[last]
        long = max(np.hypot(x1 - x0, y1 - y0), 1e-12)
        made, before = [], first
        for k in range(1, pieces):
            share = k / pieces
            off = bow * np.sin(np.pi * share)
            node = self.node(
                x0 + share * (x1 - x0) - off * (y1 - y0) / long,
                y0 + share * (y1 - y0) + off * (x1 - x0) / long,
            )
            made.append(self.piece(before, node, what))
            before = node
        made.append(self.piece(before, last, what))
        return made

    def loop(self, at: int, size: float, pieces: int = 4, what: str = "may go") -> list[int]:
        """A loop of pieces that leaves a node and comes back to it."""
        turns = np.linspace(0.0, 2.0 * np.pi, pieces, endpoint=False)[1:]
        centre = (self.x[at] + 0.5 * size, self.y[at])
        made, before = [], at
        for turn in turns:
            node = self.node(
                centre[0] - 0.5 * size * np.cos(turn), centre[1] + 0.5 * size * np.sin(turn)
            )
            made.append(self.piece(before, node, what))
            before = node
        made.append(self.piece(before, at, what))
        return made

    def given(self) -> dict[str, Any]:
        """The graph as the removal takes it."""
        what, vessel = np.array(self.what), np.array(self.vessel, dtype=np.int64)
        return dict(
            n=len(self.x),
            a=np.array(self.a, dtype=np.int64),
            b=np.array(self.b, dtype=np.int64),
            may_go=what == "may go",
            stays=what == "stays",
            drawn_node=vessel > 0,
            vtype=vessel,
            x=np.array(self.x),
            y=np.array(self.y),
        )

    def removed(self, reach: float = 0.5) -> tuple[list[int], dict[str, Any]]:
        """The pieces that go, and the record of the removal."""
        dead, record = places.dead_branches(**self.given(), reach=reach)
        assert dead.dtype == bool and dead.shape == (len(self.a),)
        assert record["left"].dtype == bool and not (dead & record["left"]).any()
        return np.flatnonzero(dead).tolist(), record


def a_ladder() -> tuple[Sketch, int, int, list[int], list[int]]:
    """A drawn artery and a drawn vein 1 mm apart with two vessels between them, each
    of four pieces: the nodes of the two drawn vessels and the pieces of the upper and
    of the lower vessel."""
    sketch = Sketch()
    artery, vein = sketch.node(0.0, 0.0, ARTERY), sketch.node(1.0, 0.0, VEIN)
    upper = sketch.strand(artery, vein, 4, bow=0.2)
    lower = sketch.strand(artery, vein, 4, bow=-0.2)
    return sketch, artery, vein, upper, lower


def test_a_vessel_between_a_drawn_artery_and_a_drawn_vein_lies_on_a_way() -> None:
    """A loop between a node of an artery and a node of a vein stays, and the
    record says that nothing went and nothing was left."""
    sketch, _, _, upper, lower = a_ladder()

    dead, record = sketch.removed()

    assert dead == []
    assert record["strands"] == 0 and record["widest_branch_mm"] == 0.0
    assert not record["left"].any() and record["left_length_mm"] == 0.0
    assert record["left_strands"] == 0
    # a strand is the pieces between two junctions, and a piece on a way has no branch
    strand = record["strand"]
    assert len(set(strand[upper])) == 1 and len(set(strand[lower])) == 1
    assert strand[upper[0]] != strand[lower[0]] and np.isnan(record["branch_mm"]).all()
    # one vessel alone is a way as well
    one = Sketch()
    one.strand(one.node(0.0, 0.0, ARTERY), one.node(0.3, 0.1, VEIN), 5)
    assert one.removed()[0] == []


def test_a_branch_on_one_node_goes() -> None:
    """A blind vessel hangs on the rest at one node: no way from an artery to
    a vein runs through it without passing that node twice. So does a vessel that
    leaves a node and comes back to it, which is a branch by itself."""
    sketch, _, _, upper, lower = a_ladder()
    on_the_way = sketch.b[upper[1]]
    end = sketch.node(sketch.x[on_the_way], sketch.y[on_the_way] + 0.3)
    blind = sketch.strand(on_the_way, end, 3)
    loop = sketch.loop(sketch.b[lower[1]], 0.1, 5)

    dead, record = sketch.removed()

    assert dead == sorted(blind + loop)
    assert record["strands"] == 2 and record["widest_branch_mm"] == pytest.approx(0.3)
    assert record["branch_mm"][blind] == pytest.approx(0.3)
    of_loop = np.r_[np.array(sketch.a)[loop], np.array(sketch.b)[loop]]
    span = np.ptp(np.column_stack([sketch.x, sketch.y])[of_loop], axis=0)
    assert 0.09 < span[0] < 0.1 and record["branch_mm"][loop] == pytest.approx(
        np.hypot(*span)
    )
    assert np.isnan(record["branch_mm"][upper + lower]).all()


def test_what_is_joined_to_arteries_only_or_to_veins_only_goes() -> None:
    """A part that touches drawn arteries and no drawn vein carries no blood
    from an artery to a vein, however many arteries it touches; nor does a part between
    veins. What hangs together between arteries alone is one branch, as wide as all of
    it."""
    sketch, _, _, _, _ = a_ladder()
    arteries = [sketch.node(x, y, ARTERY) for x, y in ((0.0, 0.5), (0.2, 0.6), (0.4, 0.6))]
    between_arteries = sketch.strand(arteries[0], arteries[1], 3)
    between_arteries += sketch.strand(arteries[1], arteries[2], 2)
    veins = [sketch.node(x, y, VEIN) for x, y in ((1.0, -0.5), (0.8, -0.6))]
    between_veins = sketch.strand(veins[0], veins[1], 3)

    dead, record = sketch.removed()

    assert dead == sorted(between_arteries + between_veins)
    assert record["strands"] == 3
    assert record["branch_mm"][between_arteries] == pytest.approx(np.hypot(0.4, 0.1))
    assert record["branch_mm"][between_veins] == pytest.approx(np.hypot(0.2, 0.1))
    # so a reach between the two widths takes the part at the veins and leaves the other
    dead, record = sketch.removed(reach=0.3)
    assert dead == sorted(between_veins)
    assert np.flatnonzero(record["left"]).tolist() == sorted(between_arteries)
    assert record["left_strands"] == 2
    # joined to a vein at its far end, the same part lies on a way
    sketch.vessel[arteries[2]] = VEIN
    assert sketch.removed()[0] == sorted(between_veins)


def test_a_vessel_between_two_arteries_stays_where_a_way_leads_on_to_a_vein() -> None:
    """A way may begin at any node of a drawn artery and pass others: a vessel from one
    drawn artery to a node of another that also has a vessel to a vein lies on the way
    from the first artery to that vein. The same holds between veins."""
    sketch, artery, vein, upper, lower = a_ladder()
    other_artery, other_vein = sketch.node(0.0, 0.3, ARTERY), sketch.node(1.0, -0.3, VEIN)
    between_arteries = sketch.strand(other_artery, artery, 3, bow=0.05)
    between_veins = sketch.strand(vein, other_vein, 3, bow=0.05)

    dead, record = sketch.removed()

    assert dead == [] and np.isnan(record["branch_mm"]).all()
    assert ways_from_arteries_to_veins(sketch.given()).all()
    # without the ladder the two vessels are joined to one side each
    sketch.what = ["drawn" if k in upper + lower else "may go" for k in range(len(sketch.a))]
    assert sketch.removed()[0] == sorted(between_arteries + between_veins)


def test_an_island_goes() -> None:
    """A part that no drawn vessel touches goes whole: its branch is the whole
    island, however small its vessels are one by one. A ring without a junction is a
    branch by itself, and so is a loop on one node, on an island as anywhere."""
    sketch, _, _, _, _ = a_ladder()
    centre = sketch.node(0.4, 0.7)
    star = [
        sketch.strand(centre, sketch.node(x, y), 2)
        for x, y in ((0.3, 0.6), (0.5, 0.6), (0.4, 0.9))
    ]
    star = sum(star, [])
    around = [
        sketch.node(0.7 + 0.05 * np.cos(turn), -0.6 + 0.05 * np.sin(turn))
        for turn in np.arange(6) * np.pi / 3
    ]
    ring = [sketch.piece(around[k], around[(k + 1) % 6]) for k in range(6)]
    corners = [sketch.node(x, y) for x, y in ((0.3, 1.2), (0.5, 1.2), (0.4, 1.35))]
    triangle = [sketch.piece(corners[k], corners[(k + 1) % 3]) for k in range(3)]
    stalk = sketch.strand(corners[2], sketch.node(0.4, 1.5), 2)

    dead, record = sketch.removed()

    assert dead == sorted(star + ring + triangle + stalk)
    assert record["strands"] == 6
    width = record["branch_mm"]
    assert width[star] == pytest.approx(np.hypot(0.2, 0.3))
    assert width[ring] == pytest.approx(np.hypot(0.1, 0.1 * np.sin(np.pi / 3)))
    assert width[triangle] == pytest.approx(0.25) and width[stalk] == pytest.approx(0.15)
    assert record["widest_branch_mm"] == pytest.approx(np.hypot(0.2, 0.3))
    # with a reach below the width of the island nothing of it goes, though each of its
    # three vessels alone is at most 0.2 mm long
    dead, record = sketch.removed(reach=0.3)
    assert dead == sorted(ring + triangle + stalk)
    assert np.flatnonzero(record["left"]).tolist() == sorted(star)
    assert record["left_strands"] == 3 and record["left_length_mm"] == pytest.approx(
        2 * np.hypot(0.1, 0.1) + 0.2
    )
    # the loop on a node is held to its own width, not to that of what it hangs on
    dead, record = sketch.removed(reach=0.2)
    assert dead == sorted(ring + stalk) and record["left_strands"] == 4


def test_a_branch_wider_than_the_reach_stays_and_is_in_the_record() -> None:
    """The rule has a bound. A dead branch is taken out when the box that
    holds it is at most ``reach`` across; a wider one is left standing and counted."""
    sketch, _, _, upper, lower = a_ladder()
    on_the_way = sketch.b[upper[1]]
    far = sketch.node(sketch.x[on_the_way] + 0.3, sketch.y[on_the_way] + 0.4)
    blind = sketch.strand(on_the_way, far, 5)

    dead, record = sketch.removed(reach=0.51)
    assert dead == sorted(blind) and record["widest_branch_mm"] == pytest.approx(0.5)
    assert record["strands"] == 1 and not record["left"].any()
    assert record["left_length_mm"] == 0.0 and record["left_strands"] == 0

    dead, record = sketch.removed(reach=0.49)
    assert dead == [] and record["strands"] == 0 and record["widest_branch_mm"] == 0.0
    assert np.flatnonzero(record["left"]).tolist() == sorted(blind)
    assert record["left_length_mm"] == pytest.approx(0.5) and record["left_strands"] == 1
    assert record["branch_mm"][blind] == pytest.approx(0.5)

    # without a bound everything that lies on no way goes
    dead, record = sketch.removed(reach=np.inf)
    assert dead == sorted(blind) and not record["left"].any()
    # and with a reach of nothing, nothing that has a length
    dead, record = sketch.removed(reach=0.0)
    assert dead == [] and record["left"].sum() == len(blind)


def test_the_width_of_a_branch_is_that_of_all_that_hangs_on_it() -> None:
    """A branch is a block with every block that hangs on it, seen from the live
    block: a stalk with a bulb at its end is as wide as both together, the bulb as wide
    as itself and the hair on it. So the rule can take a bulb and leave its stalk."""
    sketch, _, _, upper, _ = a_ladder()
    foot = sketch.b[upper[1]]
    top = sketch.node(sketch.x[foot], sketch.y[foot] + 0.4)
    stalk = sketch.strand(foot, top, 4)
    crown = sketch.node(sketch.x[top], sketch.y[top] + 0.2)
    bulb = sketch.strand(top, crown, 4, bow=0.06) + sketch.strand(top, crown, 4, bow=-0.06)
    hair = sketch.strand(crown, sketch.node(sketch.x[crown], sketch.y[crown] + 0.05), 1)

    dead, record = sketch.removed(reach=np.inf)
    assert dead == sorted(stalk + bulb + hair)
    width = record["branch_mm"]
    assert width[stalk] == pytest.approx(np.hypot(0.12, 0.65))
    assert width[bulb] == pytest.approx(np.hypot(0.12, 0.25))
    assert width[hair] == pytest.approx(0.05)
    assert record["strands"] == 4
    assert record["widest_branch_mm"] == pytest.approx(np.hypot(0.12, 0.65))

    dead, record = sketch.removed(reach=0.3)
    assert dead == sorted(bulb + hair)
    assert np.flatnonzero(record["left"]).tolist() == sorted(stalk)
    assert record["strands"] == 3 and record["left_strands"] == 1
    assert record["widest_branch_mm"] == pytest.approx(np.hypot(0.12, 0.25))
    assert record["left_length_mm"] == pytest.approx(0.4)


def test_the_bed_of_the_nerve_fibre_layer_never_goes_and_is_part_of_the_graph() -> None:
    """A piece that ``stays`` is never taken out, whatever it lies on, and a
    vessel that reaches a vein through such a piece alone lies on a way."""
    sketch = Sketch()
    artery, vein = sketch.node(0.0, 0.0, ARTERY), sketch.node(0.4, 0.0, VEIN)
    meet = sketch.node(0.2, 0.0)
    from_the_artery = sketch.strand(artery, meet, 3)
    to_the_vein = sketch.strand(meet, vein, 3, what="stays")
    blind = sketch.strand(meet, sketch.node(0.2, 0.1), 2)
    blind_and_staying = sketch.strand(meet, sketch.node(0.2, -0.1), 2, what="stays")

    dead, record = sketch.removed()

    assert dead == sorted(blind)
    assert not record["left"].any() and (record["strand"] >= 0).all()
    assert record["strands"] == 1 and record["left_strands"] == 0
    # the dead branch of the nerve fibre bed has its width, and stays all the same
    assert record["branch_mm"][blind_and_staying] == pytest.approx(0.1)
    assert np.isnan(record["branch_mm"][from_the_artery + to_the_vein]).all()
    # were the staying pieces no part of the graph, the artery would lead nowhere
    sketch.what = ["drawn" if what == "stays" else what for what in sketch.what]
    dead, record = sketch.removed()
    assert dead == sorted(from_the_artery + blind)
    assert (record["strand"][to_the_vein + blind_and_staying] == -1).all()
    assert np.isnan(record["branch_mm"][to_the_vein + blind_and_staying]).all()
    assert record["branch_mm"][from_the_artery + blind] == pytest.approx(np.hypot(0.2, 0.1))


def test_of_a_strand_that_goes_the_pieces_that_may_go_do() -> None:
    """A strand can hold pieces of the nerve fibre bed and others: when it goes, the
    others do, and the strand is counted once."""
    sketch, _, _, upper, _ = a_ladder()
    foot = sketch.b[upper[1]]
    middle = sketch.node(sketch.x[foot], sketch.y[foot] + 0.1)
    end = sketch.node(sketch.x[foot], sketch.y[foot] + 0.2)
    first = sketch.strand(foot, middle, 2)
    second = sketch.strand(middle, end, 2, what="stays")

    dead, record = sketch.removed()

    assert dead == sorted(first) and record["strands"] == 1
    assert len(set(record["strand"][first + second])) == 1


def test_a_vessel_that_ends_on_a_drawn_vessel_lies_on_a_way() -> None:
    """A node of a drawn vessel is a junction, with one piece or with two: what ends on
    a drawn vein is drained there, and a vessel that passes through a node of a drawn
    artery is two vessels."""
    sketch, _, _, upper, lower = a_ladder()
    sketch.strand(sketch.b[upper[1]], sketch.node(0.5, 0.5, VEIN), 3)
    end = sketch.node(0.5, -0.5)
    to_nothing = sketch.strand(sketch.b[lower[1]], end, 3)
    assert sketch.removed()[0] == sorted(to_nothing)
    # an artery there: now a way runs from it through the vessel to the ladder
    sketch.vessel[end] = ARTERY
    assert sketch.removed()[0] == []

    through = Sketch()
    first, last = through.node(0.0, 0.0, VEIN), through.node(0.4, 0.0, VEIN)
    between = through.node(0.2, 0.0, ARTERY)
    pieces = through.strand(first, between, 2) + through.strand(between, last, 2)
    dead, record = through.removed()
    assert dead == [] and len(set(record["strand"][pieces])) == 2
    # the same vessel without the artery in its middle joins two veins
    through.vessel[between] = 0
    dead, record = through.removed()
    assert dead == sorted(pieces) and len(set(record["strand"][pieces])) == 1


def test_a_drawn_piece_is_no_part_of_the_graph() -> None:
    """The graph is what is not drawn: no way runs along a drawn vessel. A capillary
    that leaves an artery and comes back to it farther down goes, though the artery
    itself leads to the vein through its drawn pieces."""
    sketch = Sketch()
    artery = [sketch.node(0.1 * k, 0.0, ARTERY) for k in range(4)]
    vein = sketch.node(0.5, 0.2, VEIN)
    drawn = [sketch.piece(artery[k], artery[k + 1], "drawn") for k in range(3)]
    back = sketch.strand(artery[0], artery[2], 3, bow=0.05)
    across = sketch.strand(artery[3], vein, 3)

    dead, record = sketch.removed()

    assert dead == sorted(back)
    assert (record["strand"][drawn] == -1).all() and np.isnan(
        record["branch_mm"][drawn]
    ).all()
    assert (record["strand"][back + across] >= 0).all()


def ways_from_arteries_to_veins(given: dict[str, Any]) -> np.ndarray:
    """Which pieces of a graph lie on a way without a repeated node from a node of a
    drawn artery to a node of a drawn vein (bool per piece), found by going through
    every such way."""
    of_graph = np.flatnonzero(given["may_go"] | given["stays"])
    at: dict[int, list[tuple[int, int]]] = {}
    for piece in of_graph.tolist():
        first, second = int(given["a"][piece]), int(given["b"][piece])
        at.setdefault(first, []).append((piece, second))
        at.setdefault(second, []).append((piece, first))
    drawn, vessel = given["drawn_node"], given["vtype"]
    on_a_way = np.zeros(len(given["a"]), dtype=bool)

    def go_on(node: int, visited: set[int], behind: list[int]) -> None:
        if drawn[node] and vessel[node] == VEIN and behind:
            on_a_way[behind] = True
        for piece, other in at.get(node, []):
            if other not in visited:
                go_on(other, visited | {other}, behind + [piece])

    for start in np.flatnonzero(drawn & (vessel == ARTERY)).tolist():
        go_on(start, {start}, [])
    return on_a_way


def branch_widths(
    given: dict[str, Any], on_a_way: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """How far across the branch of every piece that lies on no way is (NaN for the
    others), from what a branch is, and what kind of branch it is.

    A strand is the pieces between two junctions (a node of a drawn vessel, or one at
    which the pieces are not two). One that comes back to its own junction, or has
    none, is a branch by itself ("loop"). Of the others, with all arteries and all
    veins tied together: a node whose removal parts a strand from that tie cuts a
    branch off with it, and the branch of the strand is the least that any node cuts
    off with it, that node included ("node"; "side" where the arteries as a whole or
    the veins as a whole are what cuts it off); where nothing joins the strand to the
    tie, it is all that hangs together with it ("island"). The width is the diagonal of
    the box about the nodes of the strands of the branch."""
    a, b, x, y = given["a"], given["b"], given["x"], given["y"]
    of_graph = np.flatnonzero(given["may_go"] | given["stays"]).tolist()
    count = given["n"]
    source, sink = count, count + 1
    pieces_at = np.bincount(np.r_[a[of_graph], b[of_graph]], minlength=count)
    junction = (pieces_at != 2) | given["drawn_node"]

    strand_of: dict[int, list[int]] = {}
    for piece in of_graph:
        chain, edge = [piece], [piece]
        while edge:
            last = edge.pop()
            for node in (int(a[last]), int(b[last])):
                if not junction[node]:
                    for other in of_graph:
                        if other not in chain and node in (int(a[other]), int(b[other])):
                            chain.append(other)
                            edge.append(other)
        strand_of[piece] = sorted(chain)

    def ends_of(piece: int) -> list[int]:
        chain = strand_of[piece]
        return [node for node in np.r_[a[chain], b[chain]].tolist() if junction[node]]

    between_two = [piece for piece in of_graph if len(set(ends_of(piece))) == 2]
    joined = [(int(a[piece]), int(b[piece])) for piece in between_two]
    for node in np.flatnonzero(given["drawn_node"]).tolist():
        joined.append((source if given["vtype"][node] == ARTERY else sink, node))
    joined.append((source, sink))

    def reached(start: int, without: int) -> set[int]:
        found, edge = {start}, [start]
        while edge:
            node = edge.pop()
            for first, second in joined:
                for here, there in ((first, second), (second, first)):
                    if here == node and there != without and there not in found:
                        found.add(there)
                        edge.append(there)
        return found

    def across(pieces: list[int]) -> float:
        nodes = np.r_[a[pieces], b[pieces]]
        return float(np.hypot(np.ptp(x[nodes]), np.ptp(y[nodes])))

    def held(nodes: set[int]) -> list[int]:
        return [piece for piece in between_two if {int(a[piece]), int(b[piece])} & nodes]

    width = np.full(len(a), np.nan)
    kind = np.full(len(a), "", dtype=object)
    for piece in of_graph:
        if on_a_way[piece]:
            continue
        if piece not in between_two:
            width[piece], kind[piece] = across(strand_of[piece]), "loop"
            continue
        first, second = int(a[piece]), int(b[piece])
        if source not in reached(first, -1):
            width[piece], kind[piece] = across(held(reached(first, -1))), "island"
            continue
        cut_off = []
        for cut in [*np.flatnonzero(junction).tolist(), source, sink]:
            start = second if cut == first or junction[first] and cut != second else first
            far = reached(start, cut)
            if (sink if cut == source else source) not in far:
                cut_off.append(
                    (len(far), "side" if cut >= count else "node", far - {source, sink})
                )
        _, kind[piece], least = min(cut_off, key=lambda found: found[0])
        width[piece] = across(held(least))
    return width, kind


def a_random_graph(generator: random.Random) -> dict[str, Any]:
    """A small graph at random: up to ten nodes, a third of them on drawn arteries and
    veins, and about as many pieces as nodes, of which a few stay or are drawn."""
    count = generator.randint(8, 10)
    pairs = list(itertools.combinations(range(count), 2))
    generator.shuffle(pairs)
    pieces = pairs[: generator.randint(count - 2, count + 2)]
    vessel = np.array(
        [generator.choice((0, 0, 0, 0, ARTERY, VEIN)) for _ in range(count)], dtype=np.int64
    )
    what = [generator.choice(["may go"] * 8 + ["stays", "drawn"]) for _ in pieces]
    return dict(
        n=count,
        a=np.array([first for first, _ in pieces], dtype=np.int64),
        b=np.array([second for _, second in pieces], dtype=np.int64),
        may_go=np.array([kind == "may go" for kind in what]),
        stays=np.array([kind == "stays" for kind in what]),
        drawn_node=vessel > 0,
        vtype=vessel,
        x=np.array([generator.uniform(0.0, 0.6) for _ in range(count)]),
        y=np.array([generator.uniform(0.0, 0.6) for _ in range(count)]),
    )


def test_a_piece_stays_when_it_lies_on_a_way_without_a_repeated_node() -> None:
    """The rule on graphs at random, against what it is said to be: a piece stays when
    a way without a repeated node from a drawn artery to a drawn vein runs through it;
    every other piece that may go goes when its branch is at most the reach across, and
    is left standing when it is wider. The ways and the branches are found here by
    going through all of them."""
    generator = random.Random(31)
    seen = dict(on_a_way=0, dead=0, left=0, stays=0, graphs_with_all_three=0)
    kinds = dict(loop=0, island=0, side=0, node=0)
    for _ in range(300):
        given = a_random_graph(generator)
        reach = generator.choice((0.4, 0.5, 0.6))
        on_a_way = ways_from_arteries_to_veins(given)
        width, kind = branch_widths(given, on_a_way)
        of_graph = given["may_go"] | given["stays"]
        hangs = of_graph & ~on_a_way
        assert not (np.abs(width[hangs] - reach) < 1e-9).any()

        dead, record = places.dead_branches(**given, reach=reach)

        assert np.array_equal(np.isnan(record["branch_mm"]), ~hangs)
        assert np.allclose(record["branch_mm"][hangs], width[hangs], rtol=0, atol=1e-12)
        assert np.array_equal(dead, given["may_go"] & hangs & (width <= reach))
        assert np.array_equal(record["left"], given["may_go"] & hangs & (width > reach))
        long = np.hypot(
            given["x"][given["a"]] - given["x"][given["b"]],
            given["y"][given["a"]] - given["y"][given["b"]],
        )
        assert record["left_length_mm"] == pytest.approx(long[record["left"]].sum())
        assert record["strands"] == len(set(record["strand"][dead]))
        assert record["left_strands"] == len(set(record["strand"][record["left"]]))
        widest = width[dead].max() if dead.any() else 0.0
        assert record["widest_branch_mm"] == pytest.approx(widest, abs=1e-12)
        seen["on_a_way"] += int(on_a_way.sum())
        seen["dead"] += int(dead.sum())
        seen["left"] += int(record["left"].sum())
        seen["stays"] += int((given["stays"] & hangs).sum())
        seen["graphs_with_all_three"] += bool(
            on_a_way.any() and dead.any() and record["left"].any()
        )
        for name in kinds:
            kinds[name] += int((kind[hangs] == name).sum())
    # the graphs hold every case of the rule many times
    assert seen["on_a_way"] > 500 and seen["dead"] > 300 and seen["left"] > 300, seen
    assert seen["stays"] > 50 and seen["graphs_with_all_three"] > 20, seen
    assert min(kinds.values()) >= 30, kinds


def a_net(generator: np.random.Generator, side: int = 16) -> dict[str, Any]:
    """A net of some hundred nodes on a jittered lattice, joined to their neighbours
    with gaps, with a few nodes on drawn arteries and veins."""
    count = side * side
    column, row = np.divmod(np.arange(count), side)
    x = 0.05 * (column + generator.uniform(-0.3, 0.3, count))
    y = 0.05 * (row + generator.uniform(-0.3, 0.3, count))
    right = np.flatnonzero(column < side - 1)
    up = np.flatnonzero(row < side - 1)
    a = np.r_[right, up]
    b = np.r_[right + side, up + 1]
    keep = generator.random(len(a)) < 0.55
    vessel = generator.choice([0, ARTERY, VEIN], count, p=[0.9, 0.05, 0.05])
    stays = generator.random(int(keep.sum())) < 0.05
    return dict(
        n=count,
        a=a[keep],
        b=b[keep],
        may_go=~stays,
        stays=stays,
        drawn_node=vessel > 0,
        vtype=vessel.astype(np.int64),
        x=x,
        y=y,
    )


def test_the_live_block_is_that_of_a_graph_library() -> None:
    """The pieces on a way are those of the biconnected part that holds the
    tie between all arteries and all veins, as a graph library finds it, where one is
    installed. The package has a search of its own for them and does not need it."""
    networkx = pytest.importorskip("networkx")
    generator = np.random.default_rng(31)
    for _ in range(12):
        given = a_net(generator)
        graph = networkx.Graph()
        graph.add_edges_from(zip(given["a"].tolist(), given["b"].tolist()))
        touched = np.unique(np.r_[given["a"], given["b"]])
        for node in touched[given["drawn_node"][touched]].tolist():
            graph.add_edge("artery" if given["vtype"][node] == ARTERY else "vein", node)
        graph.add_edge("artery", "vein")
        live: set[frozenset[Any]] = set()
        for part in networkx.biconnected_component_edges(graph):
            pairs = {frozenset(pair) for pair in part}
            if frozenset(("artery", "vein")) in pairs:
                live = pairs
        on_a_way = np.array(
            [
                frozenset((first, second)) in live
                for first, second in zip(given["a"].tolist(), given["b"].tolist())
            ]
        )
        assert 0.2 < on_a_way.mean() < 0.95

        dead, record = places.dead_branches(**given, reach=np.inf)

        assert np.array_equal(dead, ~on_a_way & given["may_go"])
        assert np.array_equal(np.isnan(record["branch_mm"]), on_a_way)


def test_the_removal_does_not_depend_on_the_order_of_nodes_and_pieces() -> None:
    """Blocks are a property of the graph: the same pieces go when the nodes are
    numbered otherwise, the pieces stand in another order and their ends are
    exchanged."""
    generator = np.random.default_rng(32)
    for _ in range(4):
        given = a_net(generator)
        dead, record = places.dead_branches(**given, reach=0.25)
        assert dead.any() and record["left"].any()

        renumbered = generator.permutation(given["n"])
        order = generator.permutation(len(given["a"]))
        turn = generator.random(len(order)) < 0.5
        a, b = renumbered[given["a"]][order], renumbered[given["b"]][order]
        per_node = np.argsort(renumbered)
        again, said = places.dead_branches(
            n=given["n"],
            a=np.where(turn, b, a),
            b=np.where(turn, a, b),
            may_go=given["may_go"][order],
            stays=given["stays"][order],
            drawn_node=given["drawn_node"][per_node],
            vtype=given["vtype"][per_node],
            x=given["x"][per_node],
            y=given["y"][per_node],
            reach=0.25,
        )

        assert np.array_equal(again, dead[order])
        assert np.array_equal(said["left"], record["left"][order])
        assert np.array_equal(said["branch_mm"], record["branch_mm"][order], equal_nan=True)
        assert said["strands"] == record["strands"]
        assert said["left_strands"] == record["left_strands"]
        assert said["widest_branch_mm"] == record["widest_branch_mm"]
        assert said["left_length_mm"] == pytest.approx(record["left_length_mm"], rel=1e-12)


def test_a_graph_without_a_piece_or_without_a_drawn_vessel_has_no_way() -> None:
    nothing = Sketch()
    dead, record = nothing.removed()
    assert dead == [] and record["strands"] == 0 and len(record["strand"]) == 0

    alone = Sketch()
    pieces = alone.strand(alone.node(0.0, 0.0), alone.node(0.2, 0.0), 3)
    assert alone.removed()[0] == pieces
    alone.vessel[0] = ARTERY
    assert alone.removed()[0] == pieces


def test_what_is_no_graph_is_not_searched_for_ways() -> None:
    """Each in a sentence that names what is wrong: ends that are no nodes, marks that
    are not one truth value per piece, a piece that may go and stays, nodes without a
    place or without the type of their drawn vessel, and a reach that is none."""
    sketch, _, _, _, _ = a_ladder()
    good = sketch.given()

    def refused(message: str, reach: float = 0.5, **changed: Any) -> None:
        with pytest.raises(ValueError, match=message):
            places.dead_branches(**(good | changed), reach=reach)

    refused("number of nodes of a graph is a whole number from 0 up", n=-1)
    refused("number of nodes of a graph is a whole number from 0 up", n=7.0)
    refused("A piece joins two of the 3 nodes of its graph", n=3)
    # also where the piece is drawn and so no part of the graph that is searched
    first_piece = np.arange(len(good["a"])) == 0
    below_0 = np.where(first_piece, -1, good["a"])
    refused("A piece joins two of the 8 nodes of its graph, numbered from 0", a=below_0)
    refused(
        "A piece joins two of the 8 nodes of its graph, numbered from 0",
        a=below_0,
        may_go=~first_piece,
    )
    refused("given by the numbers of their two nodes", a=good["a"].astype(float))
    refused("given by the numbers of their two nodes", b=good["b"][:-1])
    refused("truth values, one per piece", may_go=good["may_go"].astype(int))
    refused("truth values, one per piece", may_go=good["may_go"][:-1])
    refused("truth values, one per piece", stays=good["stays"][:-1])
    refused("truth values, one per piece", drawn_node=good["vtype"])
    refused("marked both as pieces that may go and as pieces that stay", stays=good["may_go"])
    refused("one entry per node in drawn_node, vtype", x=good["x"][:-1])
    refused("one entry per node in drawn_node, vtype", vtype=good["vtype"].astype(float))
    refused("one entry per node in drawn_node, vtype", drawn_node=good["drawn_node"][:-1])
    refused("has a place: x and y are finite", y=np.where(good["vtype"] > 0, np.nan, 0.0))
    refused("has a place: x and y are finite", x=np.where(good["vtype"] > 0, np.inf, 0.0))
    refused("is of an artery .1. or of a vein .2.", vtype=3 * good["vtype"])
    for reach in (-0.1, np.nan, "far", True):
        refused("reach of the removal is a distance from 0 mm up", reach=reach)
    # the type of a vessel is read at the nodes of drawn vessels alone
    dead, _ = places.dead_branches(
        **(good | dict(vtype=good["vtype"] + 7 * ~good["drawn_node"])), reach=0.5
    )
    assert not dead.any()


def test_the_removal_changes_nothing_that_it_is_given() -> None:
    generator = np.random.default_rng(33)
    given = a_net(generator)
    before = copy.deepcopy(given)
    places.dead_branches(**given, reach=0.3)
    for name, value in before.items():
        assert np.array_equal(given[name], value), name


#########################################
# Bare terminals                        #
#########################################

LUMEN = 0.0056  # mm: a capillary lumen
REACH = P["tip_tie_reach"]


def terminals_at(*rows: tuple[int, float, float, int]) -> pd.DataFrame:
    """Bare terminals: the node, the place and the vessel type of each."""
    return pd.DataFrame(list(rows), columns=["node", "x", "y", "vessel"]).astype(
        {"node": np.int64, "x": float, "y": float, "vessel": np.int64}
    )


def nodes_at(*rows: tuple[int, float, float]) -> pd.DataFrame:
    """Nodes of a bed on which a piece stands: the node and the place of each."""
    return pd.DataFrame(list(rows), columns=["node", "x", "y"]).astype(
        {"node": np.int64, "x": float, "y": float}
    )


def one_tie(
    vessel: int, beds_of_the_field: dict[int, pd.DataFrame], **params: Any
) -> dict[str, Any]:
    """The tie of one bare terminal, the node 7 at (-3, 3), as a dictionary."""
    ties = places.bare_terminal_ties(
        terminals_at((7, -3.0, 3.0, vessel)), beds_of_the_field, LUMEN, params
    )
    assert list(ties.columns) == ["terminal", "node", "bed", "role", "radius", "a", "b"]
    assert len(ties) == 1 and ties["terminal"][0] == 7
    return ties.iloc[0].to_dict()


def test_a_bare_terminal_is_tied_to_the_superficial_bed_before_a_deeper_one() -> None:
    """With a node of the superficial bed at 0.05 mm and a node of the
    intermediate bed at 0.02 mm the terminal is tied to the superficial bed: the beds
    are asked in their order, and the distance decides within a bed alone. The tie is
    an arteriole or a venule of the bed, of ``a1`` or ``v1`` capillary lumens, and it
    runs from the terminal on an artery and to it on a vein."""
    standing = {
        1: nodes_at((100, -2.95, 3.0), (101, -3.0, 3.07)),
        2: nodes_at((200, -3.0, 3.02)),
        3: nodes_at((300, -3.0, 2.99)),
    }

    tie = one_tie(ARTERY, standing)
    assert (tie["node"], tie["bed"], tie["role"]) == (100, 1, ARTERIOLE)
    assert (tie["a"], tie["b"]) == (7, 100)
    assert tie["radius"] == pytest.approx(0.5 * LUMEN * P["a1"], rel=1e-15)

    tie = one_tie(VEIN, standing)
    assert (tie["node"], tie["bed"], tie["role"]) == (100, 1, VENULE)
    assert (tie["a"], tie["b"]) == (100, 7)
    assert tie["radius"] == pytest.approx(0.5 * LUMEN * P["v1"], rel=1e-15)
    # as the files of a network have them: a vessel of a bed with the label of its bed
    assert (
        tie["bed"] in interchange.ROLE_BEDS[ARTERIOLE] and 1 in interchange.ROLE_BEDS[VENULE]
    )
    assert interchange.ROLE_KINDS[ARTERIOLE] == (ARTERY,)
    assert interchange.ROLE_KINDS[VENULE] == (VEIN,)


def test_without_a_node_of_the_superficial_bed_in_reach_the_tie_goes_deeper() -> None:
    """Without a node of the superficial bed within 0.08 mm the terminal is
    tied to the intermediate bed, and without one of that bed to the deep bed. Such a
    tie is a vessel between beds: the label of its bed is 4, its role 4 on an artery
    and 5 on a vein."""
    standing = {
        1: nodes_at((100, -3.0 + REACH + 0.001, 3.0)),
        2: nodes_at((200, -3.0, 3.06)),
        3: nodes_at((300, -3.0, 2.99)),
    }
    assert one_tie(ARTERY, {1: nodes_at((100, -3.0 + REACH - 0.001, 3.0))})["node"] == 100

    tie = one_tie(ARTERY, standing)
    assert (tie["node"], tie["bed"], tie["role"]) == (200, 4, ARTERIOLE_BETWEEN)
    assert (tie["a"], tie["b"]) == (7, 200)
    assert tie["radius"] == pytest.approx(0.5 * LUMEN * P["a1"], rel=1e-15)
    tie = one_tie(VEIN, standing)
    assert (tie["node"], tie["bed"], tie["role"]) == (200, 4, VENULE_BETWEEN)
    assert (tie["a"], tie["b"]) == (200, 7)
    assert tie["radius"] == pytest.approx(0.5 * LUMEN * P["v1"], rel=1e-15)
    assert interchange.ROLE_BEDS[ARTERIOLE_BETWEEN] == interchange.ROLE_BEDS[VENULE_BETWEEN]
    assert interchange.ROLE_BEDS[VENULE_BETWEEN] == (tie["bed"],)

    standing[2] = nodes_at((200, -3.0, 3.0 + REACH + 0.001))
    tie = one_tie(VEIN, standing)
    assert (tie["node"], tie["bed"], tie["role"]) == (300, 4, VENULE_BETWEEN)
    # a field without one of the beds, or with a bed on which nothing stands
    assert one_tie(ARTERY, {3: standing[3]})["node"] == 300
    assert one_tie(ARTERY, {1: nodes_at(), 2: nodes_at(), 3: standing[3]})["node"] == 300
    # and the reach is that of the parameters in force
    assert one_tie(ARTERY, standing, tip_tie_reach=0.1)["node"] == 100
    assert one_tie(ARTERY, standing, tip_tie_reach=0.005)["node"] == -1
    assert one_tie(ARTERY, standing, a1=3.0)["radius"] == pytest.approx(1.5 * LUMEN)


@pytest.mark.parametrize("bed", [1, 2, 3])
def test_a_bare_terminal_is_tied_to_a_node_80_um_away_and_to_none_farther(bed: int) -> None:
    """How far a bare terminal is tied, in the numbers of the default: a node of a
    bed 79.9 um from it in the plane ties it, and one 80.1 um away leaves it bare, in
    every direction and for each of the three beds. With a reach of 81 um in the
    parameters the farther node ties it too."""
    for angle in np.linspace(0.0, 2 * np.pi, 7):
        inside = nodes_at((50, -3.0 + 0.0799 * np.cos(angle), 3.0 + 0.0799 * np.sin(angle)))
        outside = nodes_at((60, -3.0 + 0.0801 * np.cos(angle), 3.0 + 0.0801 * np.sin(angle)))
        assert one_tie(ARTERY, {bed: inside})["node"] == 50
        assert one_tie(VEIN, {bed: outside})["node"] == -1
        assert one_tie(VEIN, {bed: outside}, tip_tie_reach=0.081)["node"] == 60


def test_of_two_nodes_at_one_distance_the_one_of_the_smaller_x_is_taken() -> None:
    """The nearest node is taken; of nodes at one distance, rounded to 1e-9
    mm, the one of the smaller x, then of the smaller y, then the first listed. So a
    last digit of a distance does not decide."""
    at = terminals_at((7, 0.0, 0.0, ARTERY))

    def tied(*nodes: tuple[int, float, float]) -> int:
        return int(places.bare_terminal_ties(at, {2: nodes_at(*nodes)}, LUMEN, {})["node"][0])

    assert tied((1, 0.05, 0.0), (2, 0.0, 0.03), (3, -0.04, 0.0)) == 2
    assert tied((1, 0.03, 0.0), (2, -0.03, 0.0)) == 2
    assert tied((1, -0.03, 0.0), (2, 0.03, 0.0)) == 1
    assert tied((1, 0.0, 0.03), (2, 0.0, -0.03)) == 2
    assert tied((1, 0.0, -0.03), (2, 0.0, 0.03)) == 1
    # farther by less than the rounding, and of the smaller x
    assert tied((1, 0.03, 0.0), (2, -0.03 - 2e-10, 0.0)) == 2
    assert tied((1, 0.03, 0.0), (2, -0.03 - 2e-9, 0.0)) == 1
    # two nodes at one place: the first of the table
    assert tied((5, 0.0, 0.03), (4, 0.0, 0.03)) == 5


def test_a_tie_ends_on_a_node_that_is_listed_and_a_terminal_without_one_stays_bare() -> None:
    """Only a node on which a piece stands, one that is listed, is the end of
    a tie; a terminal with no node in reach is listed with the node -1 and stays bare.
    What is bare and what stands is what is given: a tie makes no node eligible for the
    next, and two terminals can be tied to one node."""
    ends = terminals_at(
        (7, -3.0, 3.0, ARTERY),
        (9, -3.02, 3.0, VEIN),
        (8, -2.0, 3.0, VEIN),
        (3, -3.0, 3.13, 1),
    )
    standing = {
        1: nodes_at((50, -3.01, 3.04)),
        3: nodes_at((60, -3.0, 3.15), (61, -1.0, 1.0)),
    }

    ties = places.bare_terminal_ties(ends, standing, LUMEN, {})

    assert ties["terminal"].tolist() == [7, 9, 8, 3]
    assert ties["node"].tolist() == [50, 50, -1, 60]
    assert ties["bed"].tolist() == [1, 1, -1, 4]
    assert ties["role"].tolist() == [ARTERIOLE, VENULE, -1, ARTERIOLE_BETWEEN]
    assert ties["a"].tolist() == [7, 50, -1, 3] and ties["b"].tolist() == [50, 9, -1, 60]
    assert np.isnan(ties["radius"][2]) and np.isfinite(ties["radius"][[0, 1, 3]]).all()
    assert [ties[name].dtype.kind for name in ties.columns] == list("iiiifii")
    # the terminal 9 lies 0.02 mm from the terminal 7, nearer than any node: no tie
    # ends on a terminal, tied or not
    assert 7 not in ties["node"].tolist() and 9 not in ties["node"].tolist()

    none = places.bare_terminal_ties(terminals_at(), standing, LUMEN, {})
    assert len(none) == 0 and list(none.columns) == list(ties.columns)
    alone = places.bare_terminal_ties(ends, {}, LUMEN, {})
    assert alone["node"].tolist() == [-1] * 4 and alone["terminal"].tolist() == [7, 9, 8, 3]


def test_what_is_no_terminal_no_bed_and_no_lumen_is_not_tied() -> None:
    """Each in a sentence that says what the ties are made of."""
    ends = terminals_at((7, -3.0, 3.0, ARTERY))
    standing = {1: nodes_at((50, -3.01, 3.04))}

    def refused(message: str, *given: Any) -> None:
        with pytest.raises(ValueError, match=message):
            places.bare_terminal_ties(*given)

    for lumen in (0.0, -0.005, 0.2, np.nan, True, "5.6 um"):
        refused(
            "capillary lumen of the eye .lumen. is a length in mm", ends, standing, lumen, {}
        )
    table = "bare terminals of a field are a table .a DataFrame. with the columns"
    refused(table, ends.to_numpy(), standing, LUMEN, {})
    refused(table, ends.drop(columns="vessel"), standing, LUMEN, {})
    refused(table, ends.assign(x=np.nan), standing, LUMEN, {})
    refused(table, ends.assign(node=7.0), standing, LUMEN, {})
    refused(table, ends.assign(y="north"), standing, LUMEN, {})
    refused(
        "terminal is of an artery .1. or of a vein .2.",
        ends.assign(vessel=3),
        *(standing, LUMEN, {}),
    )
    labels = "nodes of the beds are given as a dictionary of tables under the labels"
    refused(labels, ends, [standing[1]], LUMEN, {})
    for label in (0, 4, "1", True, 1.0):
        refused(labels, ends, {label: standing[1]}, LUMEN, {})
    nodes = "nodes of bed 2 are a table .a DataFrame. with the columns"
    refused(nodes, ends, {2: standing[1].drop(columns="node")}, LUMEN, {})
    refused(nodes, ends, {2: standing[1].assign(y=np.inf)}, LUMEN, {})
    refused("tip_tie_reach", ends, standing, LUMEN, {"tip_tie_reach": -0.01})
    refused("no_such_parameter", ends, standing, LUMEN, {"no_such_parameter": 1.0})
    # what was given is as it was
    before = (ends.copy(), standing[1].copy())
    places.bare_terminal_ties(ends, standing, LUMEN, {})
    assert ends.equals(before[0]) and standing[1].equals(before[1])


#########################################
# The places of a field: a grown eye    #
#########################################

# The boxes of the grown eye, x0, x1, y0, y1 in mm: about the fovea, where the rules of
# the fovea act and the terminal ring is laid whole; to one side of the fovea, where the
# box cuts the ring; about the nerve head, where a pathway has the superficial bed alone;
# and far out temporal, beyond the end of the intermediate bed.
BOXES: dict[str, Box] = {
    "fovea": (-1.5, 1.7, -1.3, 1.4),
    "beside the fovea": (-1.0, 0.6, 0.2, 1.4),
    "nerve head": (2.0, 6.5, -1.5, 2.5),
    "far": (-9.0, -5.5, 0.5, 3.5),
}
# How many ends of tips are made up for the intermediate and for the deep bed of a box.
ARRIVALS = {2: 40, 3: 50}

# The places of SEED on the coarse plexus as this version makes them, in the box about
# the fovea (held_of_a_field): for each bed the counts of its places, vessels, tips and
# arms, and the sums of the coordinates of its places (mm), of the headings of its tips
# (radians) and of the radii of the vessels laid between its places (mm); and what the
# pathways of the box have in the beds. A change that is not meant to alter the beds
# leaves them; one that is meant to measures them again.
THE_PLACES_OF_THE_SEED: dict[str, dict[str, Any]] = {
    "bed 1": dict(
        places=2195,
        draining=1052,
        feeding=970,
        ports=2195,
        on_vessels=2022,
        laid=173,
        tips=511,
        arms=0,
        free_steps=1999,
        sum_x=-202.24461798020144,
        sum_y=169.97053802557835,
        sum_headings=351.85176897937095,
        sum_radii=0.4949682926430198,
    ),
    "bed 2": dict(
        places=94,
        draining=42,
        feeding=52,
        ports=0,
        on_vessels=0,
        laid=0,
        tips=240,
        arms=94,
        free_steps=0,
        sum_x=-11.325096353195779,
        sum_y=14.864787034628943,
        sum_headings=1023.9121628257749,
        sum_radii=0.0,
    ),
    "bed 3": dict(
        places=404,
        draining=324,
        feeding=80,
        ports=0,
        on_vessels=0,
        laid=301,
        tips=298,
        arms=126,
        free_steps=0,
        sum_x=-80.51354564887441,
        sum_y=1.1561483369743355,
        sum_headings=517.3768373367282,
        sum_radii=2.3897289090288476,
    ),
    "pathways": dict(
        kinds={"I": 12, "ID": 10, "S": 17, "SD": 2, "SI": 59, "SID": 13},
        rows_on_twigs=262,
        venules=42,
        hubs=52,
        collecting_venules=23,
        landings=80,
    ),
}


class Remembering(Layers):
    """The layer model, which finds each of its lines about the fovea once: the drawn
    vessels and the fields of every box ask for the same three."""

    def inner_edge(self, extra_um: float = 0.0, spacing: float = 0.032) -> np.ndarray:
        return self._found(float(extra_um), float(spacing)).copy()

    @functools.cache
    def _found(self, extra_um: float, spacing: float) -> np.ndarray:
        return super().inner_edge(extra_um, spacing)


class Told(fields.BedFields):
    """The fields of a box, which remember what they are told of the collecting
    venules of the deep bed."""

    told: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None

    def set_collecting(self, points: np.ndarray, feet: np.ndarray, swirl: np.ndarray) -> None:
        self.told = (np.array(points), np.array(feet), np.array(swirl))
        super().set_collecting(points, feet, swirl)


@dataclasses.dataclass
class Field:
    """One box of an eye: its plan, its drawn vessels and its fields, the ends of tips
    that are made up for its two deeper beds, and what the module makes of them: the
    places of the three beds, and the pathways as the call for each bed returned them."""

    plan: wiring.EyePlan
    drawn: fields.Drawn
    of_box: Told
    arrivals: dict[int, pd.DataFrame]
    places: dict[int, beds.Places]
    pathways: dict[int, dict[int, PathwayPlaces]]


def arrivals_in(box: Box, count: int, seed: int) -> pd.DataFrame:
    """Ends of tips that left the bed above, made up: so many places spread over a box,
    each with the heading of its tip, as a bed hands them on."""
    drawn = np.random.default_rng(seed)
    x0, x1, y0, y1 = box
    turn = drawn.uniform(0.0, 2.0 * np.pi, count)
    return pd.DataFrame(
        {
            "node": np.arange(count),
            "x": drawn.uniform(x0, x1, count),
            "y": drawn.uniform(y0, y1, count),
            "hx": np.cos(turn),
            "hy": np.sin(turn),
        }
    )


def field_of(plan: wiring.EyePlan, box: Box, params: dict[str, Any] | None = None) -> Field:
    """The places of the three beds of a box of an eye, bed after bed as a field makes
    them, with ends of tips that are made up in the place of those of grown beds."""
    params = {} if params is None else params
    drawn = fields.drawn(plan, box, params)
    of_box = Told(plan, drawn, box, params)
    reaching = {bed: arrivals_in(box, count, bed) for bed, count in ARRIVALS.items()}
    made, ways = {}, {}
    made[1], ways[1] = places.superficial_places(plan, drawn, of_box, params)
    made[2], ways[2] = places.intermediate_places(
        plan, drawn, of_box, reaching[2], ways[1], params
    )
    made[3], ways[3] = places.deep_places(plan, drawn, of_box, reaching[3], ways[2], params)
    return Field(plan, drawn, of_box, reaching, made, ways)


@pytest.fixture(scope="module")
def eye() -> wiring.EyePlan:
    """The plan of an eye that was grown to the end on the coarse plexus."""
    state = plexus.run(SEED, COARSE_PLEXUS)
    nodes = network.vessel_network(state, SEED)
    return wiring.eye_plan(state, nodes, EVERY_ROW, Remembering.of_state(state))


@pytest.fixture(scope="module")
def grown(eye: wiring.EyePlan) -> dict[str, Field]:
    """The places of the boxes of the grown eye, by the names of the boxes."""
    return {name: field_of(eye, box) for name, box in BOXES.items()}


#########################################
# The rules, stated a second time       #
#########################################


def draw(stream: int, x: float, y: float, *numbers: int) -> float:
    """hash(E, stream, the cell of a place, numbers): the number in [0, 1) that the
    tissue of the eye of SEED gives the 1 um cell of a place."""
    cell_i, cell_j = tissue.cell_names(x, y)
    return float(tissue.hash01(KEY, stream, cell_i, cell_j, *numbers))


def point_of(x: float, y: float, number: int) -> tuple[float, float]:
    """ "point(s)" of a pathway with its terminal at x, y: the point 14 um from the
    terminal in the direction 2 pi hash(E, place, cell of the terminal, 30 + s)."""
    turn = 2.0 * np.pi * draw(PLACE, x, y, 30 + number)
    return float(x + 0.014 * np.cos(turn)), float(y + 0.014 * np.sin(turn))


class Stated:
    """The places of one bed as the rules state them: places, the vessels laid between
    them, the tips that leave them and what the first steps of an arm are, each in
    the order in which the rules name them."""

    def __init__(self, step: float) -> None:
        self.step = step  # mm: one step of the growth of a bed
        self.xy: list[tuple[float, float]] = []
        self.what: list[int] = []
        self.port: list[bool] = []
        self.node: list[int] = []
        # a, b, radius, kind, role, pathway
        self.links: list[tuple[int, int, float, int, int, int]] = []
        # place, angle, free steps, arm steps, row of the arms
        self.tips: list[tuple[int, float, int, int, int]] = []
        # radius, kind, role, pathway
        self.arm_rows: list[tuple[float, int, int, int]] = []

    def place(self, x: float, y: float, what: int, node: int = -1, port: bool = False) -> int:
        self.xy.append((float(x), float(y)))
        self.what.append(what)
        self.port.append(port)
        self.node.append(int(node))
        return len(self.xy) - 1

    def arms(
        self,
        place: int,
        count_and_length: tuple[int, float],
        number: int,
        vessel: tuple[float, int, int, int],
        away_from: tuple[float, float] | None = None,
    ) -> None:
        """n arms of the length l at a place, with the number s. The first has the
        direction 2 pi hash(E, place, cell, s), or, where a point to turn away from is
        named, the direction from that point to the place; arm k has that direction
        + 2 pi k / n + 0.5 (hash(E, place, cell, s, k + 1) - 0.5) radians, no free
        step, and max(1, round(l / step)) arm steps, halves to the even number."""
        count, length = count_and_length
        x, y = self.xy[place]
        first = 2.0 * np.pi * draw(PLACE, x, y, number)
        if away_from is not None:
            first = float(np.arctan2(y - away_from[1], x - away_from[0]))
        self.arm_rows.append(vessel)
        for k in range(count):
            turn = 0.5 * (draw(PLACE, x, y, number, k + 1) - 0.5)
            angle = first + 2.0 * np.pi * k / count + turn
            steps = max(1, round(length / self.step))
            self.tips.append((place, angle, 0, steps, len(self.arm_rows) - 1))


def assert_the_places(made: beds.Places, stated: Stated) -> None:
    """The places of a bed are those that the rules state: the same places in the same
    order, with the same vessels, tips and arms. Whole numbers are equal; a place, an
    angle and a radius agree to their last digits (a sum or a sine may be taken in
    another order)."""
    assert made.xy.shape == (len(stated.xy), 2)
    at = np.array(stated.xy, dtype=float).reshape(-1, 2)
    assert np.allclose(made.xy, at, rtol=0, atol=1e-12)
    assert made.what.tolist() == stated.what and made.what.dtype == np.int8
    assert made.port.tolist() == stated.port and made.port.dtype == bool
    assert made.node.tolist() == stated.node and made.node.dtype == np.int64

    def columns(rows: list[tuple], count: int) -> list[list]:
        return [list(column) for column in zip(*rows)] if rows else [[]] * count

    a, b, radius, kind, role, pathway = columns(stated.links, 6)
    assert list(made.links.columns) == ["a", "b", "radius", "kind", "role", "pathway"]
    assert made.links["a"].tolist() == a and made.links["b"].tolist() == b
    assert np.allclose(made.links["radius"], radius, rtol=1e-12, atol=0)
    assert made.links["kind"].tolist() == kind and made.links["role"].tolist() == role
    assert made.links["pathway"].tolist() == pathway

    place, angle, free, arm, attribute = columns(stated.tips, 5)
    assert list(made.tips.columns) == ["place", "angle", "free", "arm", "attribute"]
    assert made.tips["place"].tolist() == place
    assert np.allclose(made.tips["angle"], angle, rtol=0, atol=1e-12)
    assert made.tips["free"].tolist() == free and made.tips["arm"].tolist() == arm
    assert made.tips["attribute"].tolist() == attribute

    radius, kind, role, pathway = columns(stated.arm_rows, 4)
    assert list(made.arms.columns) == ["radius", "kind", "role", "pathway"]
    assert np.allclose(made.arms["radius"], radius, rtol=1e-12, atol=0)
    assert made.arms["kind"].tolist() == kind and made.arms["role"].tolist() == role
    assert made.arms["pathway"].tolist() == pathway
    whole = [made.links[name].dtype for name in ("a", "b", "kind", "role", "pathway")]
    whole += [made.tips[name].dtype for name in ("place", "free", "arm", "attribute")]
    whole += [made.arms[name].dtype for name in ("kind", "role", "pathway")]
    assert set(whole) == {np.dtype(np.int64)}


def node_of_every_row(plan: wiring.EyePlan, drawn: fields.Drawn) -> np.ndarray:
    """The node of the drawn vessels of a box that every row of the drawn table is, -1
    for a row that is none of the box."""
    of_row = np.full(len(plan.table), -1, dtype=np.int64)
    rows = np.flatnonzero(drawn.row >= 0)
    of_row[drawn.row[rows]] = rows
    return of_row


def pathways_by_the_rule(
    plan: wiring.EyePlan, drawn: fields.Drawn, box: Box
) -> list[dict[str, Any]]:
    """The pathways of a field: those of the plan whose terminal lies in the built box
    and is a node of its drawn vessels, in the order of the rows of their terminals.
    One whose terminal lies within 1.02 disc radii of the centre of the disc is on the
    nerve head and has the kind "S" in this field. Of the twig of each, the rows that
    are nodes of the box are known with their distance along the twig from the
    terminal."""
    of_row = node_of_every_row(plan, drawn)
    x0, x1, y0, y1 = box
    disc, disc_radius = plan.anat["disc"], plan.anat["disc_radius"]
    row_x, row_y = plan.table["x"].to_numpy(), plan.table["y"].to_numpy()
    found = []
    for way in plan.pathways.itertuples(index=False):
        inside = x0 <= way.x <= x1 and y0 <= way.y <= y1
        if not inside or of_row[way.terminal] < 0:
            continue
        twig = [int(row) for row in plan.twig(int(way.terminal)) if of_row[row] >= 0]
        along = [0.0]
        for below, above in zip(twig, twig[1:]):
            step = np.hypot(row_x[above] - row_x[below], row_y[above] - row_y[below])
            along.append(along[-1] + float(step))
        on_disc = bool(np.hypot(way.x - disc[0], way.y - disc[1]) < 1.02 * disc_radius)
        found.append(
            dict(
                name=int(way.name),
                terminal=int(way.terminal),
                vessel=int(way.vessel),
                kind="S" if on_disc else str(way.kind),
                x=float(way.x),
                y=float(way.y),
                on_disc=on_disc,
                flow=float(way.flow),
                begin=(float(way.begin_x), float(way.begin_y)),
                twig=twig,
                along=along,
            )
        )
    terminals = [way["terminal"] for way in found]
    assert terminals == sorted(terminals) and len(set(terminals)) == len(terminals)
    return found


def rows_on_twigs_by_the_rule(
    plan: wiring.EyePlan, ways: list[dict[str, Any]], p: dict[str, Any]
) -> None:
    """Items 1 to 3 of the superficial bed: the rows at which the twig of every
    pathway meets the bed, from the terminal upward (``rows`` of every pathway)."""
    layers = plan.layers
    row_x, row_y = plan.table["x"].to_numpy(), plan.table["y"].to_numpy()
    # 1. on twigs: for a pathway whose kind holds S, the rows of its twig within
    # twig_reach along the twig from the terminal
    for way in ways:
        within = [
            row for row, far in zip(way["twig"], way["along"]) if far <= p["twig_reach"]
        ]
        way["rows"] = way["within"] = within if "S" in way["kind"] else []
        way["kept_as_the_last"] = False

    # 2. kept apart: a feeding row that lies within apart of a draining row (of any
    # pathway) goes; a pathway that would lose all its rows keeps the one farthest
    # from its terminal. Then the same for the draining rows against the feeding rows
    # that are left.
    def kept_apart(givers: int, takers: int) -> None:
        others = [row for way in ways if way["vessel"] == takers for row in way["rows"]]
        if not others:
            return
        for way in ways:
            if way["vessel"] == givers and way["rows"]:
                stay = [
                    row
                    for row in way["rows"]
                    if np.hypot(row_x[row] - row_x[others], row_y[row] - row_y[others]).min()
                    > p["apart"]
                ]
                way["kept_as_the_last"] = not stay
                way["rows"] = stay if stay else way["rows"][-1:]

    kept_apart(ARTERY, VEIN)
    kept_apart(VEIN, ARTERY)
    for way in ways:
        way["apart"] = way["rows"]
    # 3. not closer than the bed is dense: gap = 0.8 / sqrt(max(points x density x
    # density_bed_1 x fall_1^2 x g_1, 1)), read at the terminal. From the terminal
    # upward a row stays when it lies at least gap, in a straight line, from the last
    # row that stayed; the first always stays.
    per_area = p["points"] * layers.traits["density"] * layers.traits["density_bed_1"]
    for way in ways:
        rows = way["rows"]
        if len(rows) > 1:
            fall = float(layers.fall(1, way["x"], way["y"]))
            dense = per_area * (fall**2 * float(layers.filled(1, way["x"], way["y"])))
            way["gap"] = gap = 0.8 / np.sqrt(max(dense, 1.0))
            stay = [rows[0]]
            for row in rows[1:]:
                last = stay[-1]
                if np.hypot(row_x[row] - row_x[last], row_y[row] - row_y[last]) >= gap:
                    stay.append(row)
            way["rows"] = stay


def towards_the_root(drawn: fields.Drawn, node: int) -> float:
    """beta: the direction of the vessel at a node towards its root, which is the
    direction of the sum of the unit vectors of all drawn pieces that end at the node,
    each from the side of its row to the side of the parent."""
    sum_x = sum_y = 0.0
    for piece in np.flatnonzero((drawn.a == node) | (drawn.b == node)).tolist():
        to_x = drawn.x[drawn.b[piece]] - drawn.x[drawn.a[piece]]
        to_y = drawn.y[drawn.b[piece]] - drawn.y[drawn.a[piece]]
        sum_x += to_x / np.hypot(to_x, to_y)
        sum_y += to_y / np.hypot(to_x, to_y)
    return float(np.arctan2(sum_y, sum_x))


def tip_on_a_vessel(
    plan: wiring.EyePlan, drawn: fields.Drawn, node: int, k: int, p: dict[str, Any]
) -> tuple[float, int]:
    """Tip k of a place on a drawn node: its angle and its free steps. It leaves at
    beta + 180 + s (25 + 30 u) degrees at a terminal and at beta + s (75 + 30 u)
    degrees elsewhere, u = hash(E, place, cell, 20 + k), s = +1 when (k is even) =
    (hash(E, place, cell, 19) < 0.5) and -1 otherwise. Its free steps are ceil((the
    sleeve number of the node + vessel_band) / step) + 2."""
    x, y = drawn.x[node], drawn.y[node]
    beta = towards_the_root(drawn, node)
    u = draw(PLACE, x, y, 20 + k)
    s = 1.0 if (k % 2 == 0) == (draw(PLACE, x, y, 19) < 0.5) else -1.0
    row = drawn.row[node]
    at_a_terminal = row >= 0 and plan.table["children"].to_numpy()[row] == 0
    if at_a_terminal:
        angle = beta + np.pi + s * np.deg2rad(25.0 + 30.0 * u)
    else:
        angle = beta + s * np.deg2rad(75.0 + 30.0 * u)
    free = int(np.ceil((drawn.sleeve[node] + p["vessel_band"]) / p["step"])) + 2
    return float(angle), free


def nodes_on_the_segments(drawn: fields.Drawn, rows: list[int]) -> list[int]:
    """The nodes on the segments of rows of the drawn table, in the order of their
    numbers: each row with the points between it and its parent."""
    on = drawn.a[np.isin(drawn.segment, np.array(rows, dtype=np.int64))]
    return sorted(set(on.tolist()))


def superficial_by_the_rules(
    plan: wiring.EyePlan, drawn: fields.Drawn, of_box: fields.BedFields, p: dict[str, Any]
) -> tuple[Stated, list[dict[str, Any]]]:
    """The places of the superficial bed of a box as the eight items of the rule state
    them, and the pathways of the box with the rows at which their twigs meet the
    bed."""
    layers = plan.layers
    lumen = UM * layers.traits["lumen"]
    ways = pathways_by_the_rule(plan, drawn, of_box.box)
    rows_on_twigs_by_the_rule(plan, ways, p)
    of_row = node_of_every_row(plan, drawn)
    count = len(drawn.x)
    in_sleeve = of_box.in_sleeve(drawn.x, drawn.y) if count else np.zeros(0, dtype=bool)
    stated = Stated(p["step"])

    # 4. places: every row that is left and is not in a sleeve is a place on its drawn
    # node, the draining ones in the order of the rows, then the feeding ones; each
    # sends two tips
    for what, vessel in ((DRAINING, VEIN), (FEEDING, ARTERY)):
        rows = {row for way in ways if way["vessel"] == vessel for row in way["rows"]}
        for row in sorted(rows):
            node = int(of_row[row])
            if not in_sleeve[node]:
                place = stated.place(drawn.x[node], drawn.y[node], what, node, port=True)
                for k in range(2):
                    stated.tips.append(
                        (place, *tip_on_a_vessel(plan, drawn, node, k, p), 0, -1)
                    )

    # 5. veins that take capillaries directly: a node of a drawn vein of
    # vein_strip_from_um and more whose lower wall lies less than 5 um above the sheet
    # and that is not in a sleeve is a draining place with one tip when hash(E, place,
    # cell, 15) < spare_drains x sqrt(fall_1^2 x g_1); in the order of the nodes
    veins = np.flatnonzero(
        (drawn.vtype == VEIN) & (2e3 * drawn.radius >= p["vein_strip_from_um"])
    )
    if len(veins):
        at_x, at_y = drawn.x[veins], drawn.y[veins]
        sheet = layers.bed_depth(1, at_x, at_y)
        above_the_sheet = sheet - (drawn.depth[veins] + drawn.radius[veins])
        share = p["spare_drains"] * np.sqrt(
            layers.fall(1, at_x, at_y) ** 2 * layers.filled(1, at_x, at_y)
        )
        for node, above, most in zip(veins.tolist(), above_the_sheet, share):
            x, y = drawn.x[node], drawn.y[node]
            if above < 0.005 and not in_sleeve[node] and draw(PLACE, x, y, 15) < most:
                place = stated.place(x, y, DRAINING, node, port=True)
                stated.tips.append((place, *tip_on_a_vessel(plan, drawn, node, 0, p), 0, -1))

    # 6. thin twigs take capillaries anywhere: for a pathway whose kind holds S and
    # whose twig has two rows or more among the nodes of the box, every node on its
    # twig within twig_reach of the terminal in a straight line, with a lumen under
    # twig_ports_under_um, not in a sleeve and not yet a place, is a place without a
    # tip, feeding on an arterial and draining on a venous twig
    taken = set(stated.node)

    def without_a_tip(node: int, vessel: int) -> None:
        if not in_sleeve[node] and node not in taken:
            taken.add(node)
            what = DRAINING if vessel == VEIN else FEEDING
            stated.place(drawn.x[node], drawn.y[node], what, node, port=True)

    for way in ways:
        if "S" in way["kind"] and len(way["twig"]) >= 2:
            for node in nodes_on_the_segments(drawn, way["twig"][:-1]):
                straight = np.hypot(drawn.x[node] - way["x"], drawn.y[node] - way["y"])
                thin = 2e3 * drawn.radius[node] < p["twig_ports_under_um"]
                if straight <= p["twig_reach"] and thin:
                    without_a_tip(node, way["vessel"])
    if not of_box.near_fovea:
        return stated, ways

    # 7. twigs at the ring: every node on the twig of a pathway of the field, of
    # whatever kind, that lies less than ring_twig_reach + ring_band outside the
    # declared outline, not in a sleeve and not yet a place, likewise
    band = p["ring_band"]
    below_the_topmost = sorted({row for way in ways for row in way["twig"][:-1]})
    for node in nodes_on_the_segments(drawn, below_the_topmost):
        x, y = drawn.x[node], drawn.y[node]
        outline = float(of_box.edge_radius(1, np.arctan2(y, x)))
        if (outline + p["ring_shift"] * band - np.hypot(x, y)) / band > -p[
            "ring_twig_reach"
        ] / band:
            without_a_tip(node, int(drawn.vtype[node]))

    # 8. the chain of the ring. With U the perimeter of the polygon of the declared
    # outline: n = max(24, round(U / step)); node k stands in the direction -pi + 2 pi
    # (k + 0.5) / n at the radius of the outline + ring_offset. The nodes within the
    # built box widened by 0.07 mm are passing places. Between two neighbours that
    # both stand runs a capillary of the ring, from node k to node k + 1, and
    # ring_arc_nodes nodes share one lumen. A tip leaves node k where hash(E, ring, k,
    # 1) < step / ring_spoke_every, with one free step, at the angle of the node + s
    # (35 + 35 hash(E, ring, k, 2)) degrees, s = +1 when hash(E, ring, k, 3) < 0.5.
    polygon = of_box.outline
    around = float(np.hypot(*(polygon - np.roll(polygon, 1, axis=0)).T).sum())
    nodes = max(24, round(around / p["step"]))
    x0, x1, y0, y1 = of_box.box
    theta = [-np.pi + 2.0 * np.pi * (k + 0.5) / nodes for k in range(nodes)]
    place_of: dict[int, int] = {}
    for k in range(nodes):
        radius = float(of_box.edge_radius(1, theta[k])) + p["ring_offset"]
        x, y = radius * np.cos(theta[k]), radius * np.sin(theta[k])
        if x0 - 0.07 <= x <= x1 + 0.07 and y0 - 0.07 <= y <= y1 + 0.07:
            place_of[k] = stated.place(x, y, PASSING, port=True)
    narrowest, widest = p["lumen_clip"]
    for k in range(nodes):
        after = (k + 1) % nodes
        if k in place_of and after in place_of:
            own = float(tissue.hash_normal(KEY, RING, k // p["ring_arc_nodes"]))
            own = np.clip(np.exp(p["vessel_lumen_sd"] * own), narrowest, widest)
            radius = 0.5 * lumen * p["lumen_base"] * own
            stated.links.append(
                (place_of[k], place_of[after], float(radius), CAPILLARY, TERMINAL_RING, -1)
            )
    least, most = p["ring_spoke_lean_deg"]
    for k in sorted(place_of):
        if float(tissue.hash01(KEY, RING, k, 1)) < p["step"] / p["ring_spoke_every"]:
            side = 1.0 if float(tissue.hash01(KEY, RING, k, 3)) < 0.5 else -1.0
            lean = least + (most - least) * float(tissue.hash01(KEY, RING, k, 2))
            stated.tips.append((place_of[k], theta[k] + side * np.deg2rad(lean), 1, 0, -1))
    return stated, ways


@pytest.mark.parametrize("box", list(BOXES))
def test_the_places_of_the_superficial_bed_are_those_of_the_rules(
    grown: dict[str, Field], box: str
) -> None:
    """The superficial bed. The places of a box of a grown eye are those that
    the eight items of the rule state, one pathway and one node at a time: the same
    places in the same order, each on its drawn node, with the same tips; and every
    pathway of the box is returned with the rows at which its twig meets the bed."""
    field = grown[box]
    stated, ways = superficial_by_the_rules(field.plan, field.drawn, field.of_box, P)

    assert_the_places(field.places[1], stated)
    returned = field.pathways[1]
    assert list(returned) == [way["name"] for way in ways]
    for way in ways:
        entry = returned[way["name"]]
        assert entry == PathwayPlaces(
            way["terminal"], way["vessel"], way["kind"], tuple(way["rows"])
        )
        assert (entry.venule, entry.hub, entry.begin, entry.foot) == (-1, -1, -1, -1)
        assert entry.landings == () and type(entry.terminal) is int
    assert len(ways) > 20 and len(stated.xy) > 500


def test_every_rule_of_the_superficial_bed_acts_in_a_box_of_the_grown_eye(
    grown: dict[str, Field],
) -> None:
    """What the boxes hold, so that the comparison with the rules holds every rule: at
    the fovea the whole ring with the tips that leave it; beside the fovea a ring that
    the box cuts; at the nerve head pathways whose kind is the superficial bed alone
    because they end on it; twigs that lost rows to the other kind and to the density
    of the bed; places with two tips, with one and with none; free steps of 4 and of
    5."""
    seen: dict[str, dict[str, int]] = {}
    for box, field in grown.items():
        plan, drawn, of_box = field.plan, field.drawn, field.of_box
        stated, ways = superficial_by_the_rules(plan, drawn, of_box, P)
        tips = np.bincount([tip[0] for tip in stated.tips], minlength=len(stated.xy))
        on_vessels = np.array(stated.node) >= 0
        plan_kind = dict(zip(plan.pathways["name"], plan.pathways["kind"]))
        seen[box] = dict(
            pathways=len(ways),
            on_the_nerve_head=sum(way["on_disc"] for way in ways),
            made_superficial=sum(way["kind"] != plan_kind[way["name"]] for way in ways),
            lost_to_the_other_kind=sum(
                len(way["within"]) - len(way["apart"]) for way in ways
            ),
            kept_as_the_last=sum(way["kept_as_the_last"] for way in ways),
            lost_to_the_gap=sum(len(way["apart"]) - len(way["rows"]) for way in ways),
            in_a_sleeve=sum(len(way["rows"]) for way in ways) - int((tips == 2).sum()),
            two_tips=int((tips[on_vessels] == 2).sum()),
            one_tip=int((tips[on_vessels] == 1).sum()),
            no_tip=int((tips[on_vessels] == 0).sum()),
            twice=len(stated.node) - int((~on_vessels).sum()) - len(set(stated.node) - {-1}),
            ring=int((~on_vessels).sum()),
            ring_vessels=len(stated.links),
            spokes=int((tips[~on_vessels] == 1).sum()),
            free_4=sum(tip[2] == 4 for tip in stated.tips),
            free_5=sum(tip[2] == 5 for tip in stated.tips),
        )
    fovea, beside, nerve_head, far = (seen[box] for box in BOXES)
    assert fovea["ring"] == fovea["ring_vessels"] > 100 and fovea["spokes"] > 5, seen
    assert 20 < beside["ring_vessels"] == beside["ring"] - 1 < fovea["ring"], seen
    assert nerve_head["ring"] == far["ring"] == 0, seen
    assert nerve_head["on_the_nerve_head"] > 20 and nerve_head["made_superficial"] > 20, seen
    assert fovea["on_the_nerve_head"] == far["on_the_nerve_head"] == 0, seen
    for of_box in seen.values():
        assert of_box["lost_to_the_other_kind"] > 10 and of_box["lost_to_the_gap"] > 10, seen
        assert of_box["kept_as_the_last"] >= 1 and of_box["in_a_sleeve"] >= 5, seen
        assert min(of_box["two_tips"], of_box["one_tip"], of_box["no_tip"]) >= 10, seen
        assert of_box["free_4"] > 50, seen
    assert nerve_head["free_5"] >= 3 and fovea["free_5"] == 0, seen


def a_deeper_bed_is_at(
    plan: wiring.EyePlan,
    of_box: fields.BedFields,
    bed: int,
    at: tuple[float, float],
    margin: float,
) -> bool:
    """A deeper bed "is at q, with the margin m": q lies farther than 1.03 disc radii
    from the centre of the disc and, where the box applies the rules of the fovea, not
    inside the inner edge of the bed and m."""
    x, y = at
    disc, disc_radius = plan.anat["disc"], plan.anat["disc_radius"]
    if np.hypot(x - disc[0], y - disc[1]) < 1.03 * disc_radius:
        return False
    if of_box.near_fovea:
        edge = float(of_box.edge_radius(bed, np.arctan2(y, x)))
        return not np.hypot(x, y) < edge + margin
    return True


def the_intermediate_bed_is_at(
    plan: wiring.EyePlan, of_box: fields.BedFields, at: tuple[float, float]
) -> bool:
    """The intermediate bed is at q: off the nerve head, not inside its inner edge and
    0.02 mm, and where the square of its fall is above 0.04."""
    falls = float(plan.layers.fall(2, at[0], at[1])) ** 2
    return a_deeper_bed_is_at(plan, of_box, 2, at, 0.02) and falls > 0.04


def intermediate_by_the_rules(
    plan: wiring.EyePlan,
    of_box: fields.BedFields,
    ways: list[dict[str, Any]],
    arrivals: pd.DataFrame,
    p: dict[str, Any],
) -> Stated:
    """The places of the intermediate bed of a box as the five items of the rule state
    them. Every pathway is given its kind as this bed leaves it, its ``venule`` and
    its ``hub`` among the places (-1 for none) and where the two lie."""
    lumen = UM * plan.layers.traits["lumen"]
    stated = Stated(p["step"])
    # 1. arrivals: every end of a tip that left the superficial bed is a passing place
    # that sends one tip, along the heading that the tip had
    for tip in arrivals.itertuples(index=False):
        place = stated.place(tip.x, tip.y, PASSING)
        stated.tips.append((place, float(np.arctan2(tip.hy, tip.hx)), 0, 0, -1))
    # 3. beyond the end of the bed: a venous pathway whose kind holds I, whose terminal
    # lies off the nerve head and farther than foveal_reach from the fovea, and at
    # whose point(1) the bed is not, drains the deep bed instead
    far = plan.layers.params["foveal_reach"][1]
    for way in ways:
        way["venule"], way["hub"], way["venule_at"], way["hub_at"] = -1, -1, None, None
        way["kind_above"], way["turned_away"] = way["kind"], False
        if way["vessel"] == VEIN and "I" in way["kind"] and not way["on_disc"]:
            beyond = np.hypot(way["x"], way["y"]) > far
            at = point_of(way["x"], way["y"], 1)
            if beyond and not the_intermediate_bed_is_at(plan, of_box, at):
                way["kind"] = ("S" if "S" in way["kind"] else "") + "D"
    # 4. venules: a venous pathway whose kind holds I and at whose point(1) the bed is
    # has a draining place there, with the arms arms_icp_drain (number 41): venules of
    # the bed
    venule = (0.5 * lumen * p["v1"], VEIN, VENULE)
    for way in ways:
        at = point_of(way["x"], way["y"], 1)
        if way["vessel"] == VEIN and "I" in way["kind"]:
            if the_intermediate_bed_is_at(plan, of_box, at):
                way["venule_at"] = at
                way["venule"] = stated.place(*at, DRAINING)
                stated.arms(way["venule"], p["arms_icp_drain"], 41, (*venule, way["name"]))
    # 5. hubs: an arterial pathway has its hub at point(6); but when a draining place of
    # item 4 lies within one and a half times apart of its terminal, at the distance
    # d, the hub lies (apart - 0.5 d) from the terminal on the side away from that
    # place. Off the nerve head, if the bed is at the hub, the hub is a feeding place
    # with the arms arms_icp_feed (number 42; the first away from that draining place)
    drains = [way["venule_at"] for way in ways if way["venule_at"] is not None]
    arteriole = (0.5 * lumen * p["a1"], ARTERY, ARTERIOLE)
    for way in ways:
        if way["vessel"] != ARTERY:
            continue
        x, y = way["x"], way["y"]
        hub, away_from = point_of(x, y, 6), None
        distance = [float(np.hypot(x - at[0], y - at[1])) for at in drains]
        if distance and min(distance) < 1.5 * p["apart"]:
            d = min(distance)
            away_from = drains[distance.index(d)]
            share = (p["apart"] - 0.5 * d) / d
            hub = (x + share * (x - away_from[0]), y + share * (y - away_from[1]))
            way["turned_away"] = True
        if not way["on_disc"] and the_intermediate_bed_is_at(plan, of_box, hub):
            way["hub_at"] = hub
            way["hub"] = stated.place(*hub, FEEDING)
            stated.arms(
                way["hub"], p["arms_icp_feed"], 42, (*arteriole, way["name"]), away_from
            )
    return stated


def deep_by_the_rules(
    plan: wiring.EyePlan,
    of_box: fields.BedFields,
    ways: list[dict[str, Any]],
    arrivals: pd.DataFrame,
    p: dict[str, Any],
) -> tuple[Stated, list[tuple[tuple[float, float], tuple[float, float], float]]]:
    """The places of the deep bed of a box as the three items of the rule state them,
    and what the fields of the box are to be told: for every draining place of the bed
    its place, the foot of its collecting venule and the swirl of that venule. Every
    pathway is given its ``begin_place``, ``foot_place`` and ``landing_places``."""
    lumen = UM * plan.layers.traits["lumen"]
    stated = Stated(p["step"])
    # 1. arrivals: every end of a tip that left the intermediate bed is a feeding place
    # that sends one tip along the heading that the tip had
    for tip in arrivals.itertuples(index=False):
        place = stated.place(tip.x, tip.y, FEEDING)
        stated.tips.append((place, float(np.arctan2(tip.hy, tip.hx)), 0, 0, -1))
    # 2. collecting venules: a venous pathway whose kind holds D, and at whose
    # beginning of the plan the deep bed is with the margin 0.03 mm, has a collecting
    # venule in the plane of the bed. Its foot is point(2) where the bed is (margin 0),
    # and else the beginning itself.
    told = []
    r_1 = 0.5 * lumen * p["v3"]
    r_0 = p["collecting_begins"] * r_1
    venule = (0.5 * lumen * p["v1"], VEIN, VENULE)
    for way in ways:
        way["begin_place"], way["foot_place"], way["landing_places"] = -1, -1, ()
        if way["vessel"] != VEIN or "D" not in way["kind"]:
            continue
        begin = way["begin"]
        if not a_deeper_bed_is_at(plan, of_box, 3, begin, 0.03):
            continue
        foot = point_of(way["x"], way["y"], 2)
        if not a_deeper_bed_is_at(plan, of_box, 3, foot, 0.0):
            foot = begin
        # with c the vector from the beginning to the foot and l its length, the venule
        # is the chain of draining places at beginning + s c + 0.12 l (2 hash(E,
        # collecting, cell of the beginning, 4) - 1) sin(pi s) n for s = k / count, k =
        # 0 to count, count = ceil(l / step), n being c turned by 90 degrees and
        # normalised; one place when l is nothing
        c = (foot[0] - begin[0], foot[1] - begin[1])
        long = float(np.hypot(*c))
        count = int(np.ceil(long / p["step"])) if long > 1e-6 else 0
        bow = 0.12 * long * (2.0 * draw(COLLECTING, *begin, 4) - 1.0)
        chain = []
        for k in range(count + 1):
            s = k / count if count else 0.0
            sideways = bow * np.sin(np.pi * s) / long if count else 0.0
            at = (
                begin[0] + s * c[0] - sideways * c[1],
                begin[1] + s * c[1] + sideways * c[0],
            )
            chain.append(stated.place(*at, DRAINING))
        # between neighbours runs a vessel of role 6, towards the foot, whose radius
        # rises in equal steps from r_0 at the beginning to r_1 at the foot; a venule
        # of one piece has r_0
        for m in range(count):
            radius = r_0 + (r_1 - r_0) * m / (count - 1) if count > 1 else r_0
            stated.links.append(
                (chain[m], chain[m + 1], radius, VEIN, COLLECTING_VENULE, way["name"])
            )
        # the arms arms_dcp_drain leave the beginning (number 43; the first away from
        # the foot) and, when l is not nothing, the arms arms_dcp_foot the foot (number
        # 45; away from the beginning): venules of the bed
        named = (*venule, way["name"])
        stated.arms(chain[0], p["arms_dcp_drain"], 43, named, foot if count else None)
        if count and p["arms_dcp_foot"][0] > 0:
            stated.arms(chain[-1], p["arms_dcp_foot"], 45, named, begin)
        # the swirl of the venule is swirl_deg x (2 hash(E, swirl, cell of the
        # beginning) - 1) degrees
        swirl = float(np.deg2rad(p["swirl_deg"]) * (2.0 * draw(SWIRL, *begin) - 1.0))
        way["begin_place"], way["foot_place"] = chain[0], chain[-1]
        way["pieces"] = count
        told += [(stated.xy[place], foot, swirl) for place in chain]

    # 3. landings: an arterial pathway off the nerve head, in a box that holds a
    # draining place of the deep bed, reaches the deep bed at one or two places: want =
    # clip(1 + floor(its flow / flow_per_landing), landings). Candidates are the
    # sixteen points 0.06 and 0.11 mm from its hub, or from its point(6) where the hub
    # is no place, in eight directions, at which the deep bed is with the margin 0.02
    # mm. They are gone through in the order of falling (distance to the nearest
    # draining place + 0.02 hash(E, place, cell, 8)), of equal ones the first; one is
    # taken when it lies farther than apart from every draining place and farther than
    # 0.08 mm from those taken, until want are taken. Each is a feeding place with the
    # arms arms_dcp_feed (number 44; the first away from the nearest draining place)
    drains = np.array([at for at, _, _ in told], dtype=float).reshape(-1, 2)
    arteriole = (0.5 * lumen * p["a1"], ARTERY, ARTERIOLE)
    directions = np.linspace(0.0, 2.0 * np.pi, 9)[:-1]
    for way in ways:
        if way["vessel"] != ARTERY or way["on_disc"] or len(drains) == 0:
            continue
        least, most = p["landings"]
        way["want"] = want = int(
            np.clip(1 + way["flow"] // p["flow_per_landing"], least, most)
        )
        origin = (
            way["hub_at"] if way["hub_at"] is not None else point_of(way["x"], way["y"], 6)
        )
        sixteen = [
            (origin[0] + far * np.cos(turn), origin[1] + far * np.sin(turn))
            for far in (0.06, 0.11)
            for turn in directions
        ]
        candidates = [at for at in sixteen if a_deeper_bed_is_at(plan, of_box, 3, at, 0.02)]
        from_drains = [
            np.hypot(drains[:, 0] - at[0], drains[:, 1] - at[1]) for at in candidates
        ]
        rank = [
            float(far.min()) + 0.02 * draw(PLACE, *at, 8)
            for at, far in zip(candidates, from_drains)
        ]
        taken: list[int] = []
        for k in sorted(range(len(candidates)), key=lambda number: -rank[number]):
            if len(taken) == want:
                break
            clear = all(
                np.hypot(
                    candidates[k][0] - candidates[t][0], candidates[k][1] - candidates[t][1]
                )
                > 0.08
                for t in taken
            )
            if from_drains[k].min() > p["apart"] and clear:
                taken.append(k)
        landings = []
        for k in taken:
            place = stated.place(*candidates[k], FEEDING)
            nearest = tuple(drains[int(np.argmin(from_drains[k]))].tolist())
            stated.arms(place, p["arms_dcp_feed"], 44, (*arteriole, way["name"]), nearest)
            landings.append(place)
        way["landing_places"] = tuple(landings)
    return stated, told


def deeper_by_the_rules(field: Field, p: dict[str, Any]) -> tuple[Any, ...]:
    """The places of the intermediate and of the deep bed of a field as the rules state
    them, what the fields are to be told, and the pathways with all that the rules
    give them."""
    plan, of_box = field.plan, field.of_box
    _, ways = superficial_by_the_rules(plan, field.drawn, of_box, p)
    second = intermediate_by_the_rules(plan, of_box, ways, field.arrivals[2], p)
    third, told = deep_by_the_rules(plan, of_box, ways, field.arrivals[3], p)
    return second, third, told, ways


@pytest.mark.parametrize("box", list(BOXES))
def test_the_places_of_the_deeper_beds_are_those_of_the_rules(
    grown: dict[str, Field], box: str
) -> None:
    """The intermediate and the deep bed. The places of a box of a grown eye
    are those that the rules state: the ends of the tips that left the bed above, each
    with one tip along its heading; the venules and the hubs of the intermediate bed;
    the collecting venules and the landings of the deep bed, with their arms. Every
    pathway is returned with the kind that the field gives it and with its places
    among those of the two beds, and the fields are told where the deep bed is
    drained."""
    field = grown[box]
    second, third, told, ways = deeper_by_the_rules(field, P)

    assert_the_places(field.places[2], second)
    assert_the_places(field.places[3], third)
    for bed in (2, 3):
        assert list(field.pathways[bed]) == [way["name"] for way in ways]
    for way in ways:
        above, here = field.pathways[2][way["name"]], field.pathways[3][way["name"]]
        on_twig = tuple(way["rows"])
        assert above == PathwayPlaces(
            way["terminal"], way["vessel"], way["kind"], on_twig, way["venule"], way["hub"]
        )
        assert here == dataclasses.replace(
            above,
            begin=way["begin_place"],
            foot=way["foot_place"],
            landings=way["landing_places"],
        )
    points, feet, swirl = field.of_box.told
    assert points.shape == feet.shape == (len(told), 2) and swirl.shape == (len(told),)
    assert np.allclose(points, [at for at, _, _ in told], rtol=0, atol=1e-12)
    assert np.allclose(feet, [foot for _, foot, _ in told], rtol=0, atol=1e-12)
    assert np.allclose(swirl, [turn for _, _, turn in told], rtol=0, atol=1e-12)
    # so the axis of the deep bed can be read, and it leans to the venules
    if len(told):
        _, _, coherence = field.of_box.axis(3, points[:, 0] + 0.05, points[:, 1])
        assert coherence.mean() > 0.5


def test_every_rule_of_the_deeper_beds_acts_in_a_box_of_the_grown_eye(
    grown: dict[str, Field],
) -> None:
    """What the boxes hold of the rules of the deeper beds: far out, venous pathways
    that drain the deep bed because the intermediate bed has ended, whose collecting
    venule runs from the terminal to the point beside it in two pieces; at the nerve
    head, pathways without a place in a deeper bed; at the fovea, pathways of the deep
    bed that begin where that bed is not; hubs that turn away from a venule and hubs
    that do not; collecting venules of many pieces; pathways that land once and
    twice."""
    seen: dict[str, dict[str, int]] = {}
    for box, field in grown.items():
        _, _, _, ways = deeper_by_the_rules(field, P)
        arterial = [way for way in ways if way["vessel"] == ARTERY]
        venous = [way for way in ways if way["vessel"] == VEIN]
        pieces = [way["pieces"] for way in venous if "pieces" in way]
        seen[box] = dict(
            to_the_deep_bed=sum(way["kind"] != way["kind_above"] for way in ways),
            venules=sum(way["venule"] >= 0 for way in venous),
            hubs=sum(way["hub"] >= 0 for way in arterial),
            no_hub=sum(way["hub"] < 0 for way in arterial),
            turned_away=sum(way["turned_away"] for way in arterial),
            not_turned=sum(not way["turned_away"] for way in arterial),
            collecting=sum(way["begin_place"] >= 0 for way in venous),
            deep_without=sum("D" in way["kind"] and way["begin_place"] < 0 for way in venous),
            fewest_pieces=min(pieces),
            most_pieces=max(pieces),
            no_landing=sum(len(way["landing_places"]) == 0 for way in arterial),
            one_landing=sum(len(way["landing_places"]) == 1 for way in arterial),
            two_landings=sum(len(way["landing_places"]) == 2 for way in arterial),
        )
    fovea, beside, nerve_head, far = (seen[box] for box in BOXES)
    assert far["to_the_deep_bed"] >= 10 and far["fewest_pieces"] == 2, seen
    assert fovea["to_the_deep_bed"] == nerve_head["to_the_deep_bed"] == 0, seen
    assert nerve_head["no_hub"] == nerve_head["no_landing"] >= 20, seen
    assert fovea["no_hub"] == fovea["no_landing"] == 0 and fovea["deep_without"] >= 1, seen
    for of_box in seen.values():
        assert of_box["venules"] >= 4 and of_box["hubs"] >= 8, seen
        assert of_box["turned_away"] >= 1 and of_box["not_turned"] >= 5, seen
        assert of_box["collecting"] >= 4 and of_box["most_pieces"] >= 15, seen
        assert of_box["one_landing"] >= 3 and of_box["two_landings"] >= 3, seen


#########################################
# The places of a field: what holds     #
#########################################


def places_on_twigs(field: Field) -> tuple[np.ndarray, np.ndarray]:
    """The places of the superficial bed of a field that stand on rows of twigs: for
    each its number among the places and the row of the drawn table. They are the
    places that send two tips."""
    made = field.places[1]
    with_two = np.flatnonzero(np.bincount(made.tips["place"], minlength=len(made.xy)) == 2)
    assert (made.node[with_two] >= 0).all()
    return with_two, field.drawn.row[made.node[with_two]]


@pytest.mark.parametrize("box", list(BOXES))
def test_no_place_on_a_drawn_vessel_lies_in_a_sleeve(
    grown: dict[str, Field], box: str
) -> None:
    """None in a sleeve. A place of the superficial bed on a drawn vessel is
    the node of that vessel, at its place, and lies in no sleeve of an artery; and the
    rows of twigs that the pathways are returned with are places unless they lie in
    one."""
    field = grown[box]
    made, drawn, of_box = field.places[1], field.drawn, field.of_box
    on_vessels = made.node >= 0
    node = made.node[on_vessels]

    assert np.array_equal(
        made.xy[on_vessels], np.column_stack([drawn.x[node], drawn.y[node]])
    )
    assert not of_box.in_sleeve(made.xy[on_vessels, 0], made.xy[on_vessels, 1]).any()
    assert made.port.all() and node.max() < len(drawn.x)
    assert set(made.what[~on_vessels]) <= {PASSING}
    assert set(made.what[on_vessels]) == {DRAINING, FEEDING}
    # a place drains on a vein and feeds on an artery
    assert np.array_equal(made.what[on_vessels] == FEEDING, drawn.vtype[node] == ARTERY)
    _, rows = places_on_twigs(field)
    on_twigs = {row for entry in field.pathways[1].values() for row in entry.on_twig}
    of_row = node_of_every_row(field.plan, drawn)
    free = {
        row
        for row in on_twigs
        if not of_box.in_sleeve(drawn.x[of_row[row]], drawn.y[of_row[row]])
    }
    assert set(rows.tolist()) == free and len(free) < len(on_twigs)


def test_a_feeding_and_a_draining_place_on_twigs_are_kept_apart(
    grown: dict[str, Field],
) -> None:
    """A feeding and a draining row of twigs are at least ``apart`` from each
    other unless one is the last of its pathway. As the rule runs, the feeding rows
    give way first, so of two rows that lie nearer the draining one is the only row
    that is left to its pathway: the one farthest from its terminal within the reach.
    And on a twig the rows are not closer together than the bed is dense at its
    terminal."""
    near = 0
    for field in grown.values():
        table, layers = field.plan.table, field.plan.layers
        x, y = table["x"].to_numpy(), table["y"].to_numpy()
        ways = pathways_by_the_rule(field.plan, field.drawn, field.of_box.box)
        twig = {way["name"]: way for way in ways}
        entries = field.pathways[1]
        of_type: dict[int, list[tuple[int, int]]] = {ARTERY: [], VEIN: []}
        for name, entry in entries.items():
            of_type[entry.vessel] += [(row, name) for row in entry.on_twig]
        for row, _ in of_type[ARTERY]:
            for other, name in of_type[VEIN]:
                if np.hypot(x[row] - x[other], y[row] - y[other]) <= P["apart"]:
                    near += 1
                    way = twig[name]
                    within = [
                        on
                        for on, far in zip(way["twig"], way["along"])
                        if far <= P["twig_reach"]
                    ]
                    assert entries[name].on_twig == (within[-1],) and len(within) > 1

        between = []
        per_area = P["points"] * layers.traits["density"] * layers.traits["density_bed_1"]
        for name, entry in entries.items():
            way = twig[name]
            fall = float(layers.fall(1, way["x"], way["y"]))
            dense = per_area * (fall**2 * float(layers.filled(1, way["x"], way["y"])))
            rows = list(entry.on_twig)
            steps = np.hypot(np.diff(x[rows]), np.diff(y[rows]))
            assert (steps >= 0.8 / np.sqrt(max(dense, 1.0)) - 1e-12).all()
            between += steps.tolist()
            assert set(rows) <= set(way["twig"]) and rows == sorted(
                rows, key=way["twig"].index
            )
            assert "S" in entry.kind or rows == []
        assert len(between) > 20 and 0.03 < min(between) < 0.2
    assert near >= 1


@pytest.mark.parametrize("box", list(BOXES))
def test_a_place_on_a_twig_sends_two_tips_with_four_free_steps_or_five(
    grown: dict[str, Field], box: str
) -> None:
    """A place on a twig has 4 free steps, and 5 where the sleeve number of
    its node passes 8 um. Its two tips leave to the two sides of the twig, 75 to 105
    degrees off the direction towards the root; at a terminal they leave forward, 25
    to 55 degrees to either side of straight on."""
    field = grown[box]
    made, drawn = field.places[1], field.drawn
    which, rows = places_on_twigs(field)
    tips = made.tips[np.isin(made.tips["place"], which)]
    node = made.node[tips["place"].to_numpy()]

    sleeve = drawn.sleeve[node]
    assert (sleeve <= drawn.radius[node] + 2 * UM + 1e-12).all()
    assert np.array_equal(tips["free"].to_numpy(), np.where(sleeve > 8 * UM, 5, 4))
    assert (tips["arm"] == 0).all() and (tips["attribute"] == -1).all()

    children = field.plan.table["children"].to_numpy()
    at_a_terminal = children[drawn.row[node]] == 0
    beta = np.array([towards_the_root(drawn, int(at)) for at in node])
    turn = np.rad2deg(tips["angle"].to_numpy() - beta)
    turn = (turn + 180.0) % 360.0 - 180.0  # from -180 to 180 degrees
    forward = np.abs(np.abs(turn[at_a_terminal]) - 180.0)
    assert ((forward >= 25.0 - 1e-9) & (forward <= 55.0 + 1e-9)).all()
    sideways = np.abs(turn[~at_a_terminal])
    assert ((sideways >= 75.0 - 1e-9) & (sideways <= 105.0 + 1e-9)).all()
    assert at_a_terminal.sum() > 10 and (~at_a_terminal).sum() > 10
    # the two tips of a place leave to opposite sides
    first, second = turn[0::2], turn[1::2]
    assert np.array_equal(tips["place"].to_numpy()[0::2], tips["place"].to_numpy()[1::2])
    at_end = at_a_terminal[0::2]
    side = np.where(
        at_end, np.sign(-first) * np.sign(-second), np.sign(first) * np.sign(second)
    )
    assert (side == -1).all()


@pytest.mark.parametrize("box", list(BOXES))
def test_a_pathway_on_the_nerve_head_has_the_superficial_bed_alone(
    grown: dict[str, Field], box: str
) -> None:
    """A pathway whose terminal lies within 1.02 disc radii of the centre of
    the disc has the kind "S", whatever the plan drew, and no place in a deeper bed;
    every other keeps the kind of the plan in the superficial bed. A venous pathway
    beyond the end of the intermediate bed drains the deep bed in the place of that
    bed, and no kind changes otherwise."""
    field = grown[box]
    plan = field.plan
    disc, disc_radius = plan.anat["disc"], plan.anat["disc_radius"]
    of_plan = plan.pathways.set_index("name")
    on_the_nerve_head = changed = 0
    for name, entry in field.pathways[3].items():
        row = of_plan.loc[name]
        from_disc = np.hypot(row["x"] - disc[0], row["y"] - disc[1])
        first = field.pathways[1][name].kind
        if from_disc < 1.02 * disc_radius:
            on_the_nerve_head += 1
            assert first == entry.kind == "S"
            assert (entry.venule, entry.hub, entry.begin, entry.foot) == (-1, -1, -1, -1)
            assert entry.landings == ()
        else:
            assert first == row["kind"]
            if entry.kind != first:
                changed += 1
                assert (
                    entry.vessel == VEIN
                    and "I" in first
                    and np.hypot(row["x"], row["y"]) > 1.5
                )
                assert entry.kind == first.replace("I", "").replace("D", "") + "D"
                assert entry.venule == -1
        assert (entry.terminal, entry.vessel) == (row["terminal"], row["vessel"])
        assert in_the_box(BOXES[box], row["x"], row["y"])
    assert on_the_nerve_head == (46 if box == "nerve head" else 0)
    assert changed == (20 if box == "far" else 0)


def in_the_box(box: Box, x: float, y: float) -> bool:
    """Whether a place lies in a box, x0, x1, y0, y1, with its border."""
    x0, x1, y0, y1 = box
    return bool(x0 <= x <= x1 and y0 <= y <= y1)


@pytest.mark.parametrize("box", list(BOXES))
def test_no_place_of_a_deeper_bed_is_a_port_and_none_is_a_node_of_a_drawn_vessel(
    grown: dict[str, Field], box: str
) -> None:
    """No place of the intermediate or of the deep bed is a port, and none is
    a node of the field already. The first places of each are the ends of the tips
    that left the bed above, in their order: passing places of the intermediate bed
    and feeding places of the deep bed, each with one tip along the heading of its
    tip, without a free step and without an arm."""
    field = grown[box]
    for bed, what in ((2, PASSING), (3, FEEDING)):
        made, tips = field.places[bed], field.arrivals[bed]
        count = len(tips)
        assert not made.port.any() and (made.node == -1).all()
        assert np.array_equal(made.xy[:count], tips[["x", "y"]].to_numpy())
        assert (made.what[:count] == what).all()
        first = made.tips.iloc[:count]
        assert first["place"].tolist() == list(range(count))
        assert np.allclose(np.cos(first["angle"]), tips["hx"]) and np.allclose(
            np.sin(first["angle"]), tips["hy"]
        )
        assert (first[["free", "arm"]] == 0).all().all() and (first["attribute"] == -1).all()
        # every other tip is an arm of a pathway: its first steps are a vessel
        arms = made.tips.iloc[count:]
        assert (arms["free"] == 0).all() and (arms["arm"] == 8).all()
        assert sorted(set(arms["attribute"])) == list(range(len(made.arms)))
        assert (made.what[count:] != PASSING).all()


@pytest.mark.parametrize("box", list(BOXES))
def test_the_venules_and_the_hubs_of_the_intermediate_bed(
    grown: dict[str, Field], box: str
) -> None:
    """A venule of the intermediate bed is a draining place 14 um beside its terminal
    with two arms, venules of the bed of ``v1`` capillary lumens that belong to the
    pathway. A hub is a feeding place with three arms, arterioles of the bed of ``a1``
    lumens: 14 um beside its terminal, or, where a venule lies within 0.15 mm of the
    terminal, ``apart`` less half that distance from the terminal, straight away from
    the venule, with its first arm pointing away from it as well."""
    field = grown[box]
    made, entries = field.places[2], field.pathways[2]
    lumen = UM * field.plan.layers.traits["lumen"]
    of_plan = field.plan.pathways.set_index("name")
    arms_of = {place: group for place, group in made.tips.groupby("place")}
    venules = np.array([entry.venule for entry in entries.values() if entry.venule >= 0])
    turned = beside = 0
    for name, entry in entries.items():
        terminal = of_plan.loc[name, ["x", "y"]].to_numpy(dtype=float)
        assert (entry.venule >= 0) <= (entry.vessel == VEIN and "I" in entry.kind)
        assert (entry.hub >= 0) <= (entry.vessel == ARTERY)
        for place, what, count, role, kind, lumens in (
            (entry.venule, DRAINING, 2, VENULE, VEIN, P["v1"]),
            (entry.hub, FEEDING, 3, ARTERIOLE, ARTERY, P["a1"]),
        ):
            if place < 0:
                continue
            assert made.what[place] == what
            tips = arms_of[place]
            assert len(tips) == count and tips["attribute"].nunique() == 1
            vessel = made.arms.iloc[tips["attribute"].iloc[0]]
            assert (vessel["kind"], vessel["role"], vessel["pathway"]) == (kind, role, name)
            assert vessel["radius"] == pytest.approx(0.5 * lumen * lumens, rel=1e-12)
            # the arms leave all round: 2 pi k / n from the first, a quarter radian
            # to either side at most
            spread = (
                tips["angle"].to_numpy() - tips["angle"].iloc[0]
            ) - 2 * np.pi * np.arange(count) / count
            assert (np.abs(spread) <= 0.5 + 1e-12).all()
        if entry.venule >= 0:
            assert np.hypot(*(made.xy[entry.venule] - terminal)) == pytest.approx(
                0.014, abs=1e-12
            )
        if entry.hub >= 0:
            from_venules = (
                np.hypot(*(made.xy[venules] - terminal).T)
                if len(venules)
                else np.array([np.inf])
            )
            d, hub = from_venules.min(), made.xy[entry.hub]
            if d < 1.5 * P["apart"]:
                turned += 1
                away = (terminal - made.xy[venules[from_venules.argmin()]]) / d
                assert np.allclose(
                    hub, terminal + (P["apart"] - 0.5 * d) * away, rtol=0, atol=1e-12
                )
                first = arms_of[entry.hub]["angle"].iloc[0]
                wobble = 0.5 * (draw(PLACE, hub[0], hub[1], 42, 1) - 0.5)
                assert first - wobble == pytest.approx(np.arctan2(away[1], away[0]), abs=1e-9)
            else:
                beside += 1
                assert np.hypot(*(hub - terminal)) == pytest.approx(0.014, abs=1e-12)
    assert turned >= 1 and beside >= 5 and len(venules) >= 4


@pytest.mark.parametrize("box", list(BOXES))
def test_a_collecting_venule_is_a_chain_of_draining_places_that_widens_to_its_foot(
    grown: dict[str, Field], box: str
) -> None:
    """The nodes of a collecting venule are at most 10 um apart along the line
    from its beginning to its foot, and its radius rises in equal steps from 0.8 x 0.5
    x lumen x ``v3`` at its beginning to 0.5 x lumen x ``v3`` at the foot. (In the
    plane two nodes lie up to 10.7 um apart: the venule bows sideways by up to 0.12 of
    its length.) It runs from where the plan lets it begin to the point 14 um beside
    the terminal, its pieces are collecting venules of its pathway that run towards
    the foot, and three venules of the bed leave it at either end."""
    field = grown[box]
    made, entries = field.places[3], field.pathways[3]
    lumen = UM * field.plan.layers.traits["lumen"]
    r_1 = 0.5 * lumen * P["v3"]
    of_plan = field.plan.pathways.set_index("name")
    links = made.links
    assert (links["role"] == COLLECTING_VENULE).all() and (links["kind"] == VEIN).all()
    assert (links["b"] == links["a"] + 1).all()
    seen = 0
    for name, entry in entries.items():
        if entry.begin < 0:
            assert entry.foot == -1
            continue
        seen += 1
        assert entry.vessel == VEIN and "D" in entry.kind and entry.foot > entry.begin
        chain = np.arange(entry.begin, entry.foot + 1)
        own = links[links["pathway"] == name]
        assert (
            own["a"].tolist() == chain[:-1].tolist() and (made.what[chain] == DRAINING).all()
        )
        begin, foot = made.xy[entry.begin], made.xy[entry.foot]
        terminal = of_plan.loc[name, ["x", "y"]].to_numpy(dtype=float)
        assert np.allclose(
            begin, of_plan.loc[name, ["begin_x", "begin_y"]].to_numpy(dtype=float)
        )
        assert np.hypot(*(foot - terminal)) == pytest.approx(0.014, abs=1e-12)
        long = np.hypot(*(foot - begin))
        pieces = len(chain) - 1
        assert pieces == int(np.ceil(long / 0.010)) >= 2
        along = (made.xy[chain] - begin) @ (foot - begin) / long
        assert np.allclose(np.diff(along), long / pieces, rtol=0, atol=1e-12)
        assert long / pieces <= 0.010 + 1e-12
        steps = np.hypot(*np.diff(made.xy[chain], axis=0).T)
        assert steps.max() <= 0.010 * np.hypot(1.0, 0.12 * np.pi)
        off_the_line = (
            (made.xy[chain] - begin)
            @ np.array([-(foot - begin)[1], (foot - begin)[0]])
            / long
        )
        assert np.abs(off_the_line).max() <= 0.12 * long + 1e-12
        radius = own["radius"].to_numpy()
        assert radius[0] == pytest.approx(P["collecting_begins"] * r_1, rel=1e-12)
        assert radius[-1] == pytest.approx(r_1, rel=1e-12)
        assert np.allclose(
            np.diff(radius), (r_1 - radius[0]) / (pieces - 1), rtol=1e-9, atol=0
        )
        # three venules of the bed leave the beginning, away from the foot, and three
        # the foot, away from the beginning
        for place, away_from, number in ((entry.begin, foot, 43), (entry.foot, begin, 45)):
            tips = made.tips[made.tips["place"] == place]
            assert len(tips) == 3 and tips["attribute"].nunique() == 1
            vessel = made.arms.iloc[tips["attribute"].iloc[0]]
            assert (vessel["kind"], vessel["role"], vessel["pathway"]) == (VEIN, VENULE, name)
            assert vessel["radius"] == pytest.approx(0.5 * lumen * P["v1"], rel=1e-12)
            at = made.xy[place]
            wobble = 0.5 * (draw(PLACE, at[0], at[1], number, 1) - 0.5)
            straight = np.arctan2(at[1] - away_from[1], at[0] - away_from[0])
            assert tips["angle"].iloc[0] - wobble == pytest.approx(straight, abs=1e-9)
    assert seen >= 4 and len(links) > 40


@pytest.mark.parametrize("box", list(BOXES))
def test_a_landing_lies_far_from_every_draining_place_of_the_deep_bed(
    grown: dict[str, Field], box: str
) -> None:
    """Every landing lies farther than 0.10 mm from every draining place of
    the deep bed. An arterial pathway lands once, and twice from 600 pL/s of flow:
    0.06 or 0.11 mm from its hub in one of eight directions, its two landings farther
    than 0.08 mm apart; each is a feeding place with two arms, arterioles of the bed,
    of which the first points away from the nearest draining place."""
    field = grown[box]
    made, entries = field.places[3], field.pathways[3]
    hubs = field.places[2].xy
    lumen = UM * field.plan.layers.traits["lumen"]
    of_plan = field.plan.pathways.set_index("name")
    drains = made.xy[made.what == DRAINING]
    once = twice = 0
    for name, entry in entries.items():
        if not entry.landings:
            continue
        flow = of_plan.loc[name, "flow"]
        assert entry.vessel == ARTERY and len(entry.landings) == (2 if flow >= 6e-4 else 1)
        once, twice = once + (len(entry.landings) == 1), twice + (len(entry.landings) == 2)
        terminal = of_plan.loc[name, ["x", "y"]].to_numpy(dtype=float)
        origin = hubs[entry.hub] if entry.hub >= 0 else np.array(point_of(*terminal, 6))
        at = made.xy[list(entry.landings)]
        assert (made.what[list(entry.landings)] == FEEDING).all()
        from_origin = np.hypot(*(at - origin).T)
        assert (
            np.isclose(from_origin, 0.06, atol=1e-12)
            | np.isclose(from_origin, 0.11, atol=1e-12)
        ).all()
        eighths = np.arctan2(*(at - origin).T[::-1]) / (np.pi / 4)
        assert np.allclose(eighths, np.round(eighths), atol=1e-9)
        if len(at) == 2:
            assert np.hypot(*(at[0] - at[1])) > 0.08
        for place in entry.landings:
            from_drains = np.hypot(*(drains - made.xy[place]).T)
            assert from_drains.min() > P["apart"]
            tips = made.tips[made.tips["place"] == place]
            assert len(tips) == 2 and tips["attribute"].nunique() == 1
            vessel = made.arms.iloc[tips["attribute"].iloc[0]]
            assert (vessel["kind"], vessel["role"], vessel["pathway"]) == (
                ARTERY,
                ARTERIOLE,
                name,
            )
            assert vessel["radius"] == pytest.approx(0.5 * lumen * P["a1"], rel=1e-12)
            nearest = drains[from_drains.argmin()]
            wobble = 0.5 * (draw(PLACE, *made.xy[place], 44, 1) - 0.5)
            straight = np.arctan2(*(made.xy[place] - nearest)[::-1])
            assert tips["angle"].iloc[0] - wobble == pytest.approx(straight, abs=1e-9)
    assert once >= 3 and twice >= 3
    # the places of the bed: the ends of tips, the collecting venules, then the landings
    count = ARRIVALS[3]
    landings = sorted(place for entry in entries.values() for place in entry.landings)
    assert landings == list(range(len(made.xy) - len(landings), len(made.xy)))
    assert (made.what[count : len(made.xy) - len(landings)] == DRAINING).all()


#########################################################
# The generator that the pattern was built and measured #
# with                                                  #
#########################################################


def the_reference(*names: str, its_bytes: bool = True) -> None:
    """Skip a test where a file of the reference that it needs is not in the data
    directory, or, where the bytes of the reference are asked for, where numpy
    computes otherwise than it did when the reference networks were made: there the
    generator itself grows another network."""
    absent = sources.missing(names)
    if absent:
        pytest.skip(f"not in the data directory: {sources.directory() / absent[0]}")
    if its_bytes and not sources.in_reference_environment():
        pytest.skip(
            "numpy computes here with other instructions than where the reference "
            "networks were made: their bytes are asked for in that environment alone"
        )


def reference_field(
    seed: int,
) -> tuple[wiring.EyePlan, fields.Drawn, fields.BedFields, dict[str, Any]]:
    """The reference field of an eye as the package has it: the plan of the eye with
    the numbers of the generator fed in where the package draws its own, the drawn
    vessels and the fields of the built box (the field with its margin and the halo),
    and the parameters with which the reference was built."""
    state, table = sources.cached_eye(seed)
    plan = sources.ReferencePlan.of_eye(state, table)
    params = bed_params.parameters(sources.pinned_parameters())
    half = sources.SIDE / 2 + sources.MARGIN + params["halo"]
    centre_x, centre_y = sources.CENTRE
    box = (centre_x - half, centre_x + half, centre_y - half, centre_y + half)
    drawn = fields.drawn(plan, box, params)
    return plan, drawn, fields.BedFields(plan, drawn, box, params), params


def places_of_the_generator(listed: Any, plan: wiring.EyePlan) -> beds.Places:
    """The generator's list of the places of a bed as ``Places``: the roles as a
    network numbers them, and a pathway by its name where the generator has the
    number of its terminal among the terminals."""
    names = plan.pathways["name"].to_numpy()

    def column(rows: list[tuple], which: int, kind: type = np.int64) -> np.ndarray:
        return np.array([row[which] for row in rows], dtype=kind)

    def role(rows: list[tuple], which: int) -> np.ndarray:
        return convert.ROLE_OF[column(rows, which)].astype(np.int64)

    def pathway(rows: list[tuple], which: int) -> np.ndarray:
        number = column(rows, which)
        return np.where(number >= 0, names[np.maximum(number, 0)], -1)

    laid, tips, arms = listed.links, listed.sprouts, listed.arm_attrs
    return beds.Places(
        xy=np.array(listed.xy, dtype=float).reshape(-1, 2),
        what=np.array(listed.what, dtype=np.int8),
        port=np.array(listed.port, dtype=bool),
        node=np.array(listed.ident, dtype=np.int64),
        links=pd.DataFrame(
            {
                "a": column(laid, 0),
                "b": column(laid, 1),
                "radius": column(laid, 2, float),
                "kind": column(laid, 3),
                "role": role(laid, 5),
                "pathway": pathway(laid, 6),
            }
        ),
        tips=pd.DataFrame(
            {
                "place": column(tips, 0),
                "angle": column(tips, 1, float),
                "free": column(tips, 2),
                "arm": column(tips, 3),
                "attribute": column(tips, 4),
            }
        ),
        arms=pd.DataFrame(
            {
                "radius": column(arms, 0, float),
                "kind": column(arms, 1),
                "role": role(arms, 2),
                "pathway": pathway(arms, 3),
            }
        ),
    )


def what_differs(ours: beds.Places, theirs: beds.Places) -> list[str]:
    """The parts of the places of a bed that are not the same to the last bit and in
    the same order."""
    differs = [
        name
        for name in ("xy", "what", "port", "node")
        if not np.array_equal(getattr(ours, name), getattr(theirs, name))
    ]
    for name in ("links", "tips", "arms"):
        one, other = getattr(ours, name), getattr(theirs, name)
        differs += [
            f"{name}.{column}"
            for column in one.columns
            if not np.array_equal(one[column].to_numpy(), other[column].to_numpy())
        ]
    return differs


class PlacesHeld:
    """Stands where the generator calls its function for one bed, and lets that
    function run. Before it does, the places of the bed are made by the package, of
    the plan, the drawn vessels and the fields of the reference field and of the ends
    of the tips that the generator's own bed above handed on, and are held against the
    list of places that the generator made for the bed itself."""

    def __init__(self, seed: int, original: Any) -> None:
        self.plan, self.drawn, self.of_box, self.params = reference_field(seed)
        self.original = original
        self.pathways: dict[int, PathwayPlaces] = {}
        self.arrivals = pd.DataFrame()
        self.made: dict[int, beds.Places] = {}
        self.differs: dict[int, list[str]] = {}

    def __call__(self, *, net: Any, name: str, label: int, **given: Any) -> Any:
        about = (self.plan, self.drawn, self.of_box)
        if label == 1:
            ours, self.pathways = places.superficial_places(*about, self.params)
        elif label == 2:
            ours, self.pathways = places.intermediate_places(
                *about, self.arrivals, self.pathways, self.params
            )
        else:
            ours, self.pathways = places.deep_places(
                *about, self.arrivals, self.pathways, self.params
            )
        self.made[label] = ours
        self.differs[label] = what_differs(
            ours, places_of_the_generator(given["special"], self.plan)
        )
        result = self.original(net=net, name=name, label=label, **given)
        dives = given["out"][name]["dives"]
        self.arrivals = pd.DataFrame(
            {
                column: np.asarray(dives[column], dtype=float)
                for column in ("x", "y", "hx", "hy")
            }
        )
        return result


class RemovalOfThePackage:
    """``places.dead_branches`` where the generator searches its graph for what lies on
    no way. The generator's own search runs beside it, and every call is kept with
    whether the two agree in what goes, in what is left standing and in what they
    count. An adapter holds no rule: it names the type of the drawn vessel at every
    node, where the generator gives the types of the first nodes."""

    def __init__(self, original: Any) -> None:
        self.original = original
        self.calls: list[dict[str, Any]] = []

    def __call__(
        self,
        n: int,
        a: np.ndarray,
        b: np.ndarray,
        cand: np.ndarray,
        stays: np.ndarray,
        drawn_node: np.ndarray,
        tree_nodes: int,
        t_type: np.ndarray,
        artery: int,
        vein: int,
        x: np.ndarray,
        y: np.ndarray,
        reach: float = np.inf,
    ) -> tuple[np.ndarray, dict[str, Any]]:
        assert (artery, vein) == (ARTERY, VEIN)
        assert drawn_node[:tree_nodes].all() and not drawn_node[tree_nodes:].any()
        vtype = np.zeros(n, dtype=np.int64)
        vtype[:tree_nodes] = t_type
        dead, record = places.dead_branches(
            n, a, b, cand, stays, drawn_node, vtype, x, y, reach
        )
        said = dict(
            vessels_taken_out=record["strands"],
            widest_branch_taken_out_mm=record["widest_branch_mm"],
            vessels_left_on_no_way=record["left_strands"],
            left_mm=record["left_length_mm"],
            left=record["left"],
        )
        its_dead, its = self.original(
            n, a, b, cand, stays, drawn_node, tree_nodes, t_type, artery, vein, x, y, reach
        )
        same = np.array_equal(dead, its_dead) and np.array_equal(said["left"], its["left"])
        same = same and all(said[name] == its[name] for name in said if name != "left")
        self.calls.append(
            dict(
                same=bool(same),
                graph=int((cand | stays).sum()),
                dead=int(dead.sum()),
                strands=record["strands"],
                left=int(record["left"].sum()),
                nerve_fibre=int(stays.sum()),
            )
        )
        return dead, said


class TiesOfThePackage:
    """``places.bare_terminal_ties`` where the generator ties its bare terminals. Which
    terminals are bare and on which nodes of the beds a vessel stands is read from the
    generator's graph as the generator reads it, and the ties of the package are
    written into that graph as the generator writes its own."""

    as_the_generator_numbers = {
        int(ours): theirs for theirs, ours in enumerate(convert.ROLE_OF)
    }

    def __init__(self) -> None:
        self.made = pd.DataFrame()

    def __call__(
        self,
        net: Any,
        tips: np.ndarray,
        t_type: np.ndarray,
        bed_nodes: dict[str, Any],
        trees: dict[str, Any],
        p: dict[str, Any],
        lumen: float,
        bed_label: dict[str, int],
        roles: dict[str, int],
    ) -> dict[str, int]:
        assert bed_label == {"svp": 1, "icp2": 4, "dcp": 4}
        tips = np.unique(tips)
        links = net.links
        not_drawn = links["role"] != 0
        touched = np.zeros(net.count, dtype=bool)
        touched[links["a"][not_drawn]] = True
        touched[links["b"][not_drawn]] = True
        bare = tips[~touched[tips]]
        terminals = pd.DataFrame(
            {
                "node": bare,
                "x": net.x[bare],
                "y": net.y[bare],
                "vessel": np.asarray(t_type)[bare].astype(np.int64),
            }
        )
        standing = {}
        for label, name in ((1, "svp"), (2, "icp2"), (3, "dcp")):
            if trees.get(name) is not None:
                node, at = bed_nodes[name]["id"], bed_nodes[name]["xy"]
                on = touched[node]
                standing[label] = pd.DataFrame(
                    {"node": node[on], "x": at[on, 0], "y": at[on, 1]}
                )
        self.made = places.bare_terminal_ties(
            terminals, standing, lumen, bed_params.parameters(sources.pinned_parameters())
        )
        tied = self.made[self.made["node"] >= 0]
        role = tied["role"].to_numpy()
        values = dict(
            a=tied["a"].to_numpy(),
            b=tied["b"].to_numpy(),
            radius=tied["radius"].to_numpy(),
            kind=np.array([interchange.ROLE_KINDS[of][0] for of in role], dtype=np.int64),
            bed=tied["bed"].to_numpy(),
            role=np.array([self.as_the_generator_numbers[int(of)] for of in role], np.int64),
            unit=np.full(len(tied), -1),
            before=np.full(len(tied), -1),
            after=np.full(len(tied), -1),
            side=np.zeros(len(tied)),
            strand=np.full(len(tied), -1),
        )
        assert set(values) == set(links)
        if len(tied):
            net.links = {
                name: np.r_[column, np.asarray(values[name], column.dtype)]
                for name, column in links.items()
            }
        return dict(
            tips=int(len(tips)),
            tips_bare=int(len(bare)),
            tips_tied=int(len(tied)),
            tips_left_bare=int(len(self.made) - len(tied)),
        )


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_generator_saves_its_networks_with_the_removal_and_the_ties_of_the_package(
    seed: int,
) -> None:
    """With ``places.dead_branches`` in the place of its own search for what lies on no
    way, and ``places.bare_terminal_ties`` in the place of its own ties, the generator
    with which the pattern was built and measured still saves the reference network of
    the eye, bit for bit; and in both of its calls, for the built box and for the box
    that is 0.3 mm smaller, the removal of the package takes out the pieces that the
    generator's own takes out and counts what it counts.

    In the same run the places of the package are held against the generator's: for
    each of the three beds they are its list of places, to the last bit and in its
    order, with the vessels laid between them, the tips and the arms; a place on a
    drawn vessel has the number of the node that the generator gives it; and the
    pathways of the field are those of its record, with the kinds that the box gives
    them."""
    pytest.importorskip("networkx")
    stages = record_stages.record_name(seed)
    the_reference(
        *sources.MODULE_FILES.values(),
        f"cache/eye{seed}.pkl",
        *sources.network_files(seed),
        stages,
    )
    ties = TiesOfThePackage()

    with sources.prototype() as generator:
        held = PlacesHeld(seed, generator["field"].grow_bed)
        removal = RemovalOfThePackage(generator["wire"]._no_blood)
        generator["field"].grow_bed = held
        generator["wire"]._no_blood = removal
        generator["wire"].tie_bare_tips = ties
        made = sources.run(generator, seed)

    assert held.differs == {1: [], 2: [], 3: []}
    assert [len(held.made[bed].xy) > 500 for bed in (1, 2, 3)] == [True] * 3
    assert len(held.made[1].links) > 200 and len(held.made[3].links) > 1000
    assert (held.made[1].node >= 0).sum() > 5000
    # the removal: the built box, and the box that is smaller
    assert [call["same"] for call in removal.calls] == [True, True]
    whole, smaller = removal.calls
    assert whole["dead"] > 3000 and whole["strands"] > 250 and whole["nerve_fibre"] > 20000
    assert smaller["graph"] < whole["graph"] and smaller["dead"] > 3000
    assert len(ties.made) > 20 and (ties.made["node"] >= 0).sum() > 20
    report = compare.compare_prototype(
        made["nodes"], made["segments"], sources.network_prefix(seed)
    )
    assert report.equal, str(report)
    assert report.notes == ("The tables are the saved tables bit for bit.",)
    wiring_said = made["meta"]["growth"]["wiring"]
    assert wiring_said["vessels_on_no_way_taken_out"] == whole["strands"]
    assert wiring_said["tips_bare"] == len(ties.made)

    # the pathways of the field, as the superficial bed returned them
    recorded = compare.stage_table(sources.verified(stages), "pathways")
    order = np.argsort(recorded["row"])
    first = places.superficial_places(held.plan, held.drawn, held.of_box, held.params)[1]
    assert [entry.terminal for entry in first.values()] == recorded["row"][order].tolist()
    assert [entry.kind for entry in first.values()] == recorded["kind"][order].tolist()
    assert [entry.vessel for entry in first.values()] == recorded["vessel"][order].tolist()
    assert list(held.pathways) == list(first)


def against_the_record(
    record: Path, plan: wiring.EyePlan, bed: int, given: beds.Places
) -> dict[str, str | None]:
    """What keeps the places of a bed, the vessels laid between them and its arms from
    being those of the record of the generator's build, stage by stage; None for a
    stage that is the record's. A pathway is named in a record by the place of its
    terminal."""
    of_name = plan.pathways.set_index("name")

    def terminal(pathway: pd.Series) -> tuple[np.ndarray, np.ndarray]:
        named = pathway.to_numpy() >= 0
        x, y = np.full(len(pathway), np.nan), np.full(len(pathway), np.nan)
        x[named] = of_name["x"].reindex(pathway[named]).to_numpy()
        y[named] = of_name["y"].reindex(pathway[named]).to_numpy()
        return x, y

    xy, links = given.xy, given.links
    first, second = links["a"].to_numpy(), links["b"].to_numpy()
    of_arms = given.tips[given.tips["attribute"] >= 0]
    arms = given.arms.iloc[of_arms["attribute"].to_numpy()]
    at, angle = of_arms["place"].to_numpy(), of_arms["angle"].to_numpy()
    tables = {
        "places": dict(
            x=xy[:, 0],
            y=xy[:, 1],
            what=given.what.astype(np.int64),
            port=given.port,
            drawn=given.node >= 0,
        ),
        "fixed_vessels": dict(
            xa=xy[first, 0],
            ya=xy[first, 1],
            xb=xy[second, 0],
            yb=xy[second, 1],
            radius=links["radius"].to_numpy(),
            kind=links["kind"].to_numpy(),
            role=links["role"].to_numpy(),
            pathway_x=terminal(links["pathway"])[0],
            pathway_y=terminal(links["pathway"])[1],
        ),
        "arms": dict(
            x=xy[at, 0],
            y=xy[at, 1],
            hx=np.cos(angle),
            hy=np.sin(angle),
            radius=arms["radius"].to_numpy(),
            kind=arms["kind"].to_numpy(),
            role=arms["role"].to_numpy(),
            pathway_x=terminal(arms["pathway"])[0],
            pathway_y=terminal(arms["pathway"])[1],
        ),
    }
    return {
        stage: compare.stage_difference(record, f"bed{bed}.{stage}", **columns)
        for stage, columns in tables.items()
    }


@pytest.mark.parametrize("seed", sources.REFERENCE_EYES)
def test_the_places_of_the_reference_eyes_are_those_of_the_record(seed: int) -> None:
    """Without a run of the generator: the places that the package makes for the
    reference field of an eye are those that the record of the generator's own build
    holds, bed for bed: every place with what it is, whether it is a port and whether
    it is a node of a drawn vessel; every vessel laid between two places; and every arm
    with its heading and with the vessel that its first steps are. The ends of the
    tips that left the bed above are those of the record, so nothing here hangs on how
    numpy computes the growth of a bed."""
    stages = record_stages.record_name(seed)
    the_reference(
        *(sources.MODULE_FILES[name] for name in ("hashing", "tissue", "layers", "beds")),
        f"cache/eye{seed}.pkl",
        stages,
        its_bytes=False,
    )
    record = sources.verified(stages)
    plan, drawn, of_box, params = reference_field(seed)

    def left_the_bed(bed: int) -> pd.DataFrame:
        ends = compare.stage_table(record, f"bed{bed}.dives")
        return pd.DataFrame({name: ends[name] for name in ("x", "y", "hx", "hy")})

    first, ways = places.superficial_places(plan, drawn, of_box, params)
    recorded = compare.stage_table(record, "pathways")
    order = np.argsort(recorded["row"])
    assert [entry.terminal for entry in ways.values()] == recorded["row"][order].tolist()
    assert [entry.kind for entry in ways.values()] == recorded["kind"][order].tolist()
    assert against_the_record(record, plan, 1, first) == dict.fromkeys(
        ("places", "fixed_vessels", "arms")
    )
    second, ways = places.intermediate_places(
        plan, drawn, of_box, left_the_bed(1), ways, params
    )
    assert against_the_record(record, plan, 2, second) == dict.fromkeys(
        ("places", "fixed_vessels", "arms")
    )
    third, ways = places.deep_places(plan, drawn, of_box, left_the_bed(2), ways, params)
    assert against_the_record(record, plan, 3, third) == dict.fromkeys(
        ("places", "fixed_vessels", "arms")
    )
    assert len(first.xy) > 5000 and len(second.xy) > 500 and len(third.xy) > 2000
    assert sum(entry.begin >= 0 for entry in ways.values()) > 80
    assert sum(len(entry.landings) for entry in ways.values()) > 150


#########################################
# The places of a field: trees by hand  #
#########################################

Rows = dict[str, tuple[str | None, float, float, float, int]]

# Trees drawn by hand, by the names of their rows: parent, x and y (mm), lumen (um) and
# vessel type; the segment of a row has the lumen of the row.
#
# An artery and a vein 1.6 to 2.2 mm temporal of the fovea, where the superficial bed is
# whole and no rule of the fovea reaches. The artery forks into a twig of six rows, 30
# to 80 um apart, and a short one; the vein into a twig of two rows, of which the
# terminal lies 90 um from the row a3 of the artery, and a short one.
TWIGS: Rows = {
    "a_root": (None, -2.20, 0.30, 40.0, ARTERY),
    "a_stem": ("a_root", -2.10, 0.30, 30.0, ARTERY),
    "a_fork": ("a_stem", -2.00, 0.30, 20.0, ARTERY),
    "a1": ("a_fork", -1.92, 0.30, 10.0, ARTERY),
    "a2": ("a1", -1.84, 0.30, 10.0, ARTERY),
    "a3": ("a2", -1.76, 0.30, 10.0, ARTERY),
    "a4": ("a3", -1.68, 0.30, 10.0, ARTERY),
    "a4b": ("a4", -1.63, 0.30, 10.0, ARTERY),
    "a5": ("a4b", -1.60, 0.30, 10.0, ARTERY),
    "a_side": ("a_fork", -1.85, 0.45, 10.0, ARTERY),
    "v_root": (None, -2.20, 0.60, 40.0, VEIN),
    "v_stem": ("v_root", -2.10, 0.60, 30.0, VEIN),
    "v_fork": ("v_stem", -2.00, 0.60, 20.0, VEIN),
    "v1": ("v_fork", -1.90, 0.52, 12.0, VEIN),
    "v2": ("v1", -1.76, 0.39, 12.0, VEIN),
    "v_side": ("v_fork", -2.00, 0.68, 12.0, VEIN),
}
# The same rows in an order in which a row may stand before its parent, as in the node
# table of a grown eye.
TWIGS_MIXED = (
    "v2 a3 a_root v_side a5 a1 v_fork a4b a_side v1 a_stem a2 v_root a4 a_fork v_stem"
)
TWIGS_BOX: Box = (-2.4, -1.5, 0.1, 0.9)
# The numbers from which the kinds of the four pathways follow: the long arterial twig
# feeds the superficial and the intermediate bed and the short one the intermediate bed
# alone; the long venous twig drains all three beds and the short one the superficial.
TWIG_KINDS = {"a5": 0.5, "a_side": 0.1, "v2": 0.6, "v_side": 0.1}
# The collecting venule of the long venous twig begins straight above its terminal, as
# far from it as a beginning is drawn.
TWIG_BEGINS = {"v2": (1.0, np.pi / 2)}
# An artery and a vein far from the fovea and from the nerve head.
FAR_AWAY: Rows = {
    "a0": (None, -6.20, 2.50, 30.0, ARTERY),
    "a1": ("a0", -6.20, 2.70, 30.0, ARTERY),
    "a2": ("a1", -6.20, 2.90, 20.0, ARTERY),
    "v0": (None, -6.00, 2.50, 30.0, VEIN),
    "v1": ("v0", -6.00, 2.70, 30.0, VEIN),
    "v2": ("v1", -6.00, 2.90, 20.0, VEIN),
}


def eye_of(seed: int = SEED) -> dict[str, Any]:
    """What a plan reads of the growth state of an eye, without its tissue and its
    vessels: the seed, the anatomy and the parameters of the engine."""
    return {"seed": seed, "anat": plexus.eye_anatomy(seed), "params": plexus.parameters()}


def by_hand(
    rows: Rows, order: list[str] | None = None
) -> tuple[dict[str, Any], pd.DataFrame, dict[str, int]]:
    """An eye whose node table is drawn by hand: what a plan reads of its state, the
    node table with the rows in ``order``, and the row of every name. A row carries
    one unit of flow for itself and for every row below it."""
    names = list(rows) if order is None else order
    row = {name: number for number, name in enumerate(names)}
    above, x, y, lumen_um, vtype = zip(*(rows[name] for name in names))
    parent = np.array([-1 if name is None else row[name] for name in above])
    flow = np.ones(len(names))
    for number in range(len(names)):
        up = parent[number]
        while up >= 0:
            flow[up] += 1.0
            up = parent[up]
    state = eye_of()
    nodes = pd.DataFrame(
        {
            "x": np.array(x),
            "y": np.array(y),
            "z": 0.0,
            "parent": parent,
            "radius": 0.5 * UM * np.array(lumen_um),
            "vtype": np.array(vtype),
            "layer": 0,
            "link": -1,
            "flow": flow,
            "site": -1,
        }
    )
    nodes.attrs["anat"] = geometry.landmarks(state["anat"])
    nodes.attrs["stats"] = {}
    return state, nodes, row


def plan_by_hand(
    rows: Rows,
    order: list[str] | None = None,
    kinds: dict[str, float] | None = None,
    begins: dict[str, tuple[float, float]] | None = None,
    layers: Layers | None = None,
) -> tuple[wiring.EyePlan, dict[str, int]]:
    """The plan of trees drawn by hand, and the row of every name. ``kinds`` gives, for
    the terminals it names, the number in [0, 1) from which the kind of the pathway
    follows, and ``begins`` the share and the direction with which its collecting
    venule begins; every other terminal draws as the tissue of the eye has it.
    ``layers`` is another layer model of the eye than the one of the defaults."""
    state, nodes, row = by_hand(rows, order)

    class Chosen(wiring.EyePlan):
        """A plan in which some terminals draw what they are told."""

        def _kind_draw(
            self, vtype: np.ndarray, site: np.ndarray, at: np.ndarray
        ) -> np.ndarray:
            drawn = np.array(super()._kind_draw(vtype, site, at), dtype=float)
            for name, number in (kinds or {}).items():
                drawn[np.asarray(at) == row[name]] = number
            return drawn

        def _begin_draws(
            self, vtype: np.ndarray, site: np.ndarray, at: np.ndarray
        ) -> tuple[np.ndarray, np.ndarray]:
            share, direction = (
                np.array(of, float) for of in super()._begin_draws(vtype, site, at)
            )
            for name, (far, turn) in (begins or {}).items():
                share[np.asarray(at) == row[name]] = far
                direction[np.asarray(at) == row[name]] = turn
            return share, direction

    return Chosen.of_eye(state, nodes, EVERY_ROW, layers), row


@pytest.fixture(scope="module")
def twigs() -> tuple[Field, dict[str, int]]:
    """The places of the box of the two trees with twigs, their rows in the mixed
    order, and the row of every name."""
    plan, row = plan_by_hand(TWIGS, TWIGS_MIXED.split(), TWIG_KINDS, TWIG_BEGINS)
    field = field_of(plan, TWIGS_BOX)
    assert not field.of_box.near_fovea
    assert plan.pathways["kind"].tolist() == [
        {"a5": "SI", "a_side": "I", "v2": "SID", "v_side": "S"}[name]
        for name in sorted(TWIG_KINDS, key=row.get)
    ]
    return field, row


def test_a_twig_meets_the_superficial_bed_at_rows_that_are_kept_apart(
    twigs: tuple[Field, dict[str, int]],
) -> None:
    """On trees drawn by hand. Of the long arterial twig the rows a5 (the
    terminal), a4b, a4, a3 and a2 lie within 0.3 mm along the twig, and a1, at 0.32
    mm, does not. The row a3 lies 90 um from the terminal of the vein and goes; the
    rows of the vein stay, 120 um and more from what is left. The row a4b lies 30 um
    from the terminal, nearer than the bed is dense (57 um in this eye), and goes. So
    the twig meets the bed at a5, a4 and a2. The arterial twig whose pathway feeds the
    intermediate bed alone meets it nowhere."""
    field, row = twigs
    plan, layers = field.plan, field.plan.layers
    dense = P["points"] * layers.traits["density"] * layers.traits["density_bed_1"]
    assert float(layers.fall(1, -1.6, 0.3)) == float(layers.filled(1, -1.6, 0.3)) == 1.0
    assert 0.03 < 0.8 / np.sqrt(dense) < 0.08

    by_terminal = {entry.terminal: entry for entry in field.pathways[1].values()}
    assert set(by_terminal) == {row[name] for name in ("a5", "a_side", "v2", "v_side")}
    assert list(by_terminal) == sorted(by_terminal)
    assert by_terminal[row["a5"]].on_twig == (row["a5"], row["a4"], row["a2"])
    assert by_terminal[row["v2"]].on_twig == (row["v2"], row["v1"])
    assert by_terminal[row["v_side"]].on_twig == (row["v_side"],)
    assert by_terminal[row["a_side"]].on_twig == ()
    assert [entry.kind for entry in by_terminal.values()] == plan.pathways["kind"].tolist()
    assert [entry.vessel for entry in by_terminal.values()] == plan.pathways[
        "vessel"
    ].tolist()
    names = plan.pathways["name"].tolist()
    assert list(field.pathways[1]) == names and all(type(name) is int for name in names)

    # A twig all of whose rows lie near a row of the other kind keeps the one farthest
    # from its terminal. Here the arterial twig has the two rows a5 and a4b, both about
    # 60 um from the terminal of the vein: it keeps a4b. Then the draining rows give
    # way to the feeding rows that are left: the terminal of the vein goes, and the
    # vein meets the bed at its other row, 0.23 mm from a4b.
    short = {name: TWIGS[name] for name in TWIGS if name not in ("a1", "a2", "a3", "a4")}
    short["a4b"] = ("a_fork", -1.63, 0.30, 10.0, ARTERY)
    short["v1"] = ("v_fork", -1.80, 0.45, 12.0, VEIN)
    short["v2"] = ("v1", -1.62, 0.36, 12.0, VEIN)
    plan, row = plan_by_hand(short, None, TWIG_KINDS, TWIG_BEGINS)
    by_terminal = {
        entry.terminal: entry for entry in field_of(plan, TWIGS_BOX).pathways[1].values()
    }
    assert by_terminal[row["a5"]].on_twig == (row["a4b"],)
    assert by_terminal[row["v2"]].on_twig == (row["v1"],)
    assert by_terminal[row["v_side"]].on_twig == (row["v_side"],)


def test_the_places_of_a_twig_are_its_rows_and_then_every_node_of_a_thin_twig(
    twigs: tuple[Field, dict[str, int]],
) -> None:
    """On trees drawn by hand. The six rows at which the twigs meet the bed
    are places with two tips each, the draining ones in the order of the rows and then
    the feeding ones, with 4 free steps: no twig here has a sleeve. At a terminal the
    two tips leave forward, and elsewhere to the two sides of the twig. Then every
    other node of the thin twigs within 0.3 mm of the terminal is a place without a
    tip: 25 on the artery, whose five segments are drawn in 3, 5, 7, 7 and 7 pieces,
    and 15 on the vein, whose one segment is drawn in 16."""
    field, row = twigs
    made, drawn = field.places[1], field.drawn
    tips = np.bincount(made.tips["place"], minlength=len(made.xy))
    assert len(made.xy) == 46 and tips.tolist() == [2] * 6 + [0] * 40
    assert made.port.all() and (made.node >= 0).all() and len(set(made.node)) == 46

    draining = sorted(row[name] for name in ("v1", "v2", "v_side"))
    feeding = sorted(row[name] for name in ("a2", "a4", "a5"))
    assert drawn.row[made.node[:6]].tolist() == draining + feeding
    assert made.what[:6].tolist() == [DRAINING] * 3 + [FEEDING] * 3
    assert np.array_equal(
        made.xy[:6], field.plan.table[["x", "y"]].to_numpy()[draining + feeding]
    )
    assert (made.tips["free"] == 4).all() and (drawn.sleeve[made.node[:6]] == 0.0).all()
    assert made.tips["place"].tolist() == [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5]

    # the artery runs towards +x: straight on at its terminal is 0 degrees, and the
    # sides of the twig are +90 and -90 degrees
    angle = dict(
        zip(zip(drawn.row[made.node[made.tips["place"]]], [0, 1] * 6), made.tips["angle"])
    )
    forward = np.rad2deg([angle[row["a5"], 0], angle[row["a5"], 1]])
    forward = (forward + 180.0) % 360.0 - 180.0
    assert (np.abs(forward) >= 25.0).all() and (np.abs(forward) <= 55.0).all()
    assert forward[0] * forward[1] < 0
    for name in ("a4", "a2"):
        sideways = np.rad2deg([angle[row[name], 0], angle[row[name], 1]])
        sideways = (sideways + 180.0) % 360.0 - 180.0
        assert (np.abs(sideways) >= 75.0).all() and (np.abs(sideways) <= 105.0).all()
        assert sideways[0] * sideways[1] < 0

    # the places without a tip: first those of the pathway whose terminal comes first
    rest = made.node[6:]
    on_the_artery = drawn.vtype[rest] == ARTERY
    assert on_the_artery.sum() == 25 and (~on_the_artery).sum() == 15
    assert np.array_equal(made.what[6:], np.where(on_the_artery, FEEDING, DRAINING))
    artery_first = row["a5"] < row["v2"]
    assert (
        on_the_artery[:25].all() == artery_first
        and (~on_the_artery[:15]).all() != artery_first
    )
    for of_type in (rest[on_the_artery], rest[~on_the_artery]):
        assert of_type.tolist() == sorted(of_type.tolist())
    from_the_terminal = np.hypot(drawn.x[rest] + 1.60, drawn.y[rest] - 0.30)
    assert from_the_terminal[on_the_artery].max() == pytest.approx(0.24 + 5 * 0.08 / 7)
    assert (2e3 * drawn.radius[rest] < 15.0).all()
    # with the restatement of the rules, which also asks the veins of 15 um and more
    stated, _ = superficial_by_the_rules(field.plan, drawn, field.of_box, P)
    assert_the_places(made, stated)


def test_a_twig_of_15_um_and_more_takes_capillaries_at_its_rows_alone() -> None:
    """A node between the rows of a twig is a place only where the twig is thinner
    than ``twig_ports_under_um``: with twigs of 16 um the places are the six rows,
    and a parameter of 17 um makes the 40 nodes between them places again. And a
    pathway whose kind does not hold S has no place on its twig, thin or not."""
    wide = {
        name: (above, x, y, 16.0 if lumen < 15.0 else lumen, vtype)
        for name, (above, x, y, lumen, vtype) in TWIGS.items()
    }
    plan, _ = plan_by_hand(wide, None, TWIG_KINDS, TWIG_BEGINS)
    drawn = fields.drawn(plan, TWIGS_BOX, {})
    of_box = fields.BedFields(plan, drawn, TWIGS_BOX, {})
    in_sleeve = of_box.in_sleeve(drawn.x, drawn.y)

    made, ways = places.superficial_places(plan, drawn, of_box, {})
    with_tips = np.bincount(made.tips["place"], minlength=len(made.xy)) > 0
    rows = {row for entry in ways.values() for row in entry.on_twig}
    of_row = node_of_every_row(plan, drawn)
    assert set(made.node[with_tips]) == {
        of_row[row] for row in rows if not in_sleeve[of_row[row]]
    }
    assert not (drawn.row[made.node[~with_tips]] >= 0).any() or with_tips.all()
    assert (2e3 * drawn.radius[made.node[~with_tips]] >= 15.0).all()

    thin, _ = places.superficial_places(plan, drawn, of_box, {"twig_ports_under_um": 17.0})
    assert len(thin.xy) > len(made.xy) + 20
    assert_the_places(
        thin,
        superficial_by_the_rules(
            plan, drawn, of_box, bed_params.parameters({"twig_ports_under_um": 17.0})
        )[0],
    )
    assert_the_places(made, superficial_by_the_rules(plan, drawn, of_box, P)[0])


def test_the_pathways_of_the_twigs_in_the_deeper_beds(
    twigs: tuple[Field, dict[str, int]],
) -> None:
    """On trees drawn by hand. In the intermediate bed the long venous twig
    has its venule 14 um beside its terminal; the long arterial twig, whose terminal
    lies 0.18 mm from that venule, has its hub 14 um beside its own; and the short
    arterial twig, 0.11 mm from the venule, has its hub 46 um from its terminal,
    straight away from the venule. In the deep bed the collecting venule of the long
    venous twig runs from 0.182 mm above its terminal to the point beside it, in 17
    pieces and more; each arterial pathway lands twice; and the venous pathway that
    drains the superficial bed alone has no place in a deeper bed."""
    field, row = twigs
    plan = field.plan
    terminal = {name: plan.table[["x", "y"]].to_numpy()[row[name]] for name in TWIG_KINDS}
    by_terminal = {entry.terminal: entry for entry in field.pathways[3].values()}
    a5, a_side, v2, v_side = (
        by_terminal[row[name]] for name in ("a5", "a_side", "v2", "v_side")
    )
    second, third = field.places[2], field.places[3]
    count = ARRIVALS[2]

    assert (v2.venule, v2.hub) == (count, -1) and (v_side.venule, v_side.hub) == (-1, -1)
    assert (
        sorted([a5.hub, a_side.hub]) == [count + 1, count + 2] and len(second.xy) == count + 3
    )
    assert (a5.hub < a_side.hub) == (row["a5"] < row["a_side"])
    venule = second.xy[v2.venule]
    assert np.hypot(*(venule - terminal["v2"])) == pytest.approx(0.014, abs=1e-12)
    assert np.hypot(*(second.xy[a5.hub] - terminal["a5"])) == pytest.approx(0.014, abs=1e-12)
    assert np.hypot(*(venule - terminal["a5"])) > 0.15
    d = np.hypot(*(venule - terminal["a_side"]))
    assert 0.09 < d < 0.13
    away = (terminal["a_side"] - venule) / d
    assert np.allclose(
        second.xy[a_side.hub], terminal["a_side"] + (0.10 - 0.5 * d) * away, atol=1e-12
    )
    assert second.what.tolist() == [PASSING] * count + [DRAINING, FEEDING, FEEDING]
    # two arms of the venule, three of every hub: eight steps each
    arms = second.tips.iloc[count:]
    assert arms["place"].tolist() == [count] * 2 + [count + 1] * 3 + [count + 2] * 3
    assert (arms["arm"] == 8).all() and (arms["free"] == 0).all()
    assert arms["attribute"].tolist() == [0] * 2 + [1] * 3 + [2] * 3
    assert second.arms["role"].tolist() == [VENULE, ARTERIOLE, ARTERIOLE]
    assert second.arms["kind"].tolist() == [VEIN, ARTERY, ARTERY]
    names = {entry.terminal: name for name, entry in field.pathways[3].items()}
    first_hub = "a5" if a5.hub < a_side.hub else "a_side"
    other_hub = "a_side" if first_hub == "a5" else "a5"
    assert second.arms["pathway"].tolist() == [
        names[row["v2"]],
        names[row[first_hub]],
        names[row[other_hub]],
    ]

    # the deep bed
    count = ARRIVALS[3]
    begin = terminal["v2"] + np.array([0.0, 0.7 * 0.26])
    assert np.allclose(third.xy[v2.begin], begin, atol=1e-12) and v2.begin == count
    foot = third.xy[v2.foot]
    assert np.hypot(*(foot - terminal["v2"])) == pytest.approx(0.014, abs=1e-12)
    pieces = v2.foot - v2.begin
    assert pieces == int(np.ceil(np.hypot(*(foot - begin)) / 0.010)) and 17 <= pieces <= 20
    assert len(third.links) == pieces and (third.links["pathway"] == names[row["v2"]]).all()
    assert (v_side.begin, v_side.foot, v_side.landings) == (-1, -1, ())
    assert (a5.begin, a_side.begin) == (-1, -1) and v2.landings == ()
    assert plan.pathways["flow"].min() > 600e-6
    assert len(a5.landings) == len(a_side.landings) == 2
    assert sorted(a5.landings + a_side.landings) == list(range(v2.foot + 1, len(third.xy)))
    # with as much flow asked for every landing as no pathway has, each lands once
    once = field_of(plan, TWIGS_BOX, {"flow_per_landing": 1.0})
    assert [len(entry.landings) for entry in once.pathways[3].values()] == [
        1 if entry.vessel == ARTERY else 0 for entry in once.pathways[3].values()
    ]
    assert np.array_equal(once.places[3].xy[: v2.foot + 1], third.xy[: v2.foot + 1])
    # and all of it is what the rules state
    stated_2, stated_3, _, _ = deeper_by_the_rules(field, P)
    assert_the_places(second, stated_2)
    assert_the_places(third, stated_3)


def test_a_collecting_venule_of_one_piece_and_one_of_one_place() -> None:
    """A collecting venule of a single piece has the radius of its beginning,
    0.8 x 0.5 x lumen x ``v3``. And where the deep bed is not at the point beside the
    terminal, the foot of the venule is its beginning: the venule is one place, with
    the three venules at its beginning and none at a foot."""
    plan, row = plan_by_hand(TWIGS, None, TWIG_KINDS)
    table = plan.table[["x", "y"]].to_numpy()
    terminal = table[row["v2"]]
    beside = np.array(point_of(*terminal, 2))
    turn = float(np.arctan2(*(beside - terminal)[::-1]))
    # a beginning 8.4 um from the terminal on the line to the point beside it, which
    # lies 14 um from the terminal: a venule of 5.6 um
    share = 0.6 * 0.014 / (0.7 * 0.26)
    plan, row = plan_by_hand(TWIGS, None, TWIG_KINDS, {"v2": (share, turn)})
    field = field_of(plan, TWIGS_BOX)
    lumen = UM * plan.layers.traits["lumen"]
    made = field.places[3]
    entry = next(entry for entry in field.pathways[3].values() if entry.terminal == row["v2"])

    assert entry.foot == entry.begin + 1 and len(made.links) == 1
    begin, foot = made.xy[entry.begin], made.xy[entry.foot]
    assert np.allclose(foot, beside, atol=1e-12)
    assert np.hypot(*(foot - begin)) == pytest.approx(0.4 * 0.014, abs=1e-9)
    laid = made.links.iloc[0]
    assert (laid["a"], laid["b"]) == (entry.begin, entry.foot)
    assert laid["radius"] == pytest.approx(0.8 * 0.5 * lumen * P["v3"], rel=1e-12)
    assert (laid["kind"], laid["role"]) == (VEIN, COLLECTING_VENULE)
    arms = made.tips.iloc[ARRIVALS[3] :]
    assert arms["place"].tolist()[:6] == [entry.begin] * 3 + [entry.foot] * 3
    stated = deeper_by_the_rules(field, P)[1]
    assert_the_places(made, stated)

    class NoFoot(Told):
        """Fields in which the deep bed is at no point beside a terminal."""

        def exists(
            self, bed: int, x: np.ndarray | float, y: np.ndarray | float, extra: float = 0.0
        ) -> np.ndarray:
            there = super().exists(bed, x, y, extra)
            return there & (bed != 3 or extra != 0.0)

    plan, row = plan_by_hand(TWIGS, None, TWIG_KINDS, TWIG_BEGINS)
    drawn = fields.drawn(plan, TWIGS_BOX, {})
    of_box = NoFoot(plan, drawn, TWIGS_BOX, {})
    _, ways = places.superficial_places(plan, drawn, of_box, {})
    _, ways = places.intermediate_places(
        plan, drawn, of_box, arrivals_in(TWIGS_BOX, 2, 0), ways, {}
    )
    made, ways = places.deep_places(
        plan, drawn, of_box, arrivals_in(TWIGS_BOX, 3, 0), ways, {}
    )
    entry = next(entry for entry in ways.values() if entry.terminal == row["v2"])

    assert entry.begin == entry.foot == 3 and len(made.links) == 0
    assert np.allclose(made.xy[3], table[row["v2"]] + np.array([0.0, 0.7 * 0.26]), atol=1e-12)
    assert made.what.tolist()[:4] == [FEEDING] * 3 + [DRAINING]
    arms = made.tips[made.tips["attribute"] >= 0]
    assert arms["place"].tolist()[:3] == [3] * 3 and (arms["place"].iloc[3:] > 3).all()
    # the first of the three leaves in the direction that the tissue gives the place
    first = 2 * np.pi * draw(PLACE, *made.xy[3], 43) + 0.5 * (
        draw(PLACE, *made.xy[3], 43, 1) - 0.5
    )
    assert arms["angle"].iloc[0] == pytest.approx(first, abs=1e-12)
    points, feet, _ = of_box.told
    assert np.array_equal(points, made.xy[3:4]) and np.array_equal(feet, points)


def test_the_terminal_ring_is_a_closed_chain_on_the_declared_outline() -> None:
    """The chain of the terminal ring, in a box at the fovea that holds no drawn
    vessel. With U the perimeter of the polygon of the declared outline it has max(24,
    round(U / 0.010)) nodes; node k stands in the direction -pi + 2 pi (k + 0.5) / n,
    1.5 um outside the outline. Every node is a passing place and a port, and from
    each a capillary of the ring runs to the next, from the last to the first; six
    nodes share one lumen. A tip leaves the ring at about one node in eleven, 35 to 70
    degrees off the direction from the fovea, to either side, with one free step. A
    box that cuts the ring holds the nodes of the chain within 0.07 mm of it, the
    same nodes, and the capillaries between those of them that are neighbours."""
    plan, _ = plan_by_hand(FAR_AWAY)
    box = (-0.9, 0.7, -0.8, 0.9)
    drawn = fields.drawn(plan, box, {})
    of_box = Told(plan, drawn, box, {})
    assert len(drawn.x) == 0 and of_box.near_fovea
    lumen = UM * plan.layers.traits["lumen"]

    made, ways = places.superficial_places(plan, drawn, of_box, {})

    assert ways == {}
    count = len(made.xy)
    polygon = of_box.outline
    around = np.hypot(*(polygon - np.roll(polygon, 1, axis=0)).T).sum()
    assert count == round(around / 0.010) > 100
    assert (made.what == PASSING).all() and made.port.all() and (made.node == -1).all()
    number = np.arange(count)
    theta = np.arctan2(made.xy[:, 1], made.xy[:, 0])
    assert np.allclose(theta, -np.pi + 2 * np.pi * (number + 0.5) / count, rtol=0, atol=1e-12)
    outside = of_box.outside(1, made.xy[:, 0], made.xy[:, 1])
    assert np.allclose(outside, P["ring_offset"], rtol=0, atol=1e-12)
    steps = np.hypot(*(made.xy - np.roll(made.xy, -1, axis=0)).T)
    assert 0.006 < steps.min() and steps.max() < 0.016
    assert steps.sum() == pytest.approx(around, rel=0.03)

    links = made.links
    assert links["a"].tolist() == number.tolist()
    assert links["b"].tolist() == [*range(1, count), 0]
    assert (links["kind"] == CAPILLARY).all() and (links["role"] == TERMINAL_RING).all()
    assert (links["pathway"] == -1).all()
    radius = links["radius"].to_numpy()
    own = np.exp(0.10 * tissue.hash_normal(KEY, RING, number // 6))
    assert np.allclose(radius, 0.5 * lumen * 0.95 * np.clip(own, 0.62, 1.45), rtol=1e-12)
    assert len(set(radius)) == -(-count // 6) and (radius == radius[6 * (number // 6)]).all()
    assert 0.62 < radius.min() / (0.475 * lumen) < 1.0 < radius.max() / (0.475 * lumen) < 1.45

    tips = made.tips
    leaves = np.flatnonzero(tissue.hash01(KEY, RING, number, 1) < 0.010 / 0.11)
    assert tips["place"].tolist() == leaves.tolist() and 5 < len(leaves) < count / 5
    assert (tips["free"] == 1).all() and (tips["arm"] == 0).all()
    assert (tips["attribute"] == -1).all() and len(made.arms) == 0
    lean = np.rad2deg(tips["angle"].to_numpy() - theta[leaves])
    assert ((np.abs(lean) >= 35.0) & (np.abs(lean) <= 70.0)).all()
    assert (lean > 0).any() and (lean < 0).any()
    stated, _ = superficial_by_the_rules(plan, drawn, of_box, P)
    assert_the_places(made, stated)

    # the deeper beds of a box without a pathway: the ends of tips and nothing else
    second, ways = places.intermediate_places(
        plan, drawn, of_box, arrivals_in(box, 4, 0), ways, {}
    )
    third, ways = places.deep_places(plan, drawn, of_box, arrivals_in(box, 5, 0), ways, {})
    assert ways == {} and len(second.xy) == 4 and len(third.xy) == 5
    assert len(second.links) == len(third.links) == len(third.arms) == 0
    assert [len(told) for told in of_box.told] == [0, 0, 0]
    assert np.isfinite(of_box.axis(3, 0.5, 0.5)[0])

    # a box that cuts the ring
    cut: Box = (0.1, 1.3, -0.9, 0.9)
    cut_drawn = fields.drawn(plan, cut, {})
    part, _ = places.superficial_places(
        plan, cut_drawn, fields.BedFields(plan, cut_drawn, cut, {}), {}
    )
    stands = (made.xy[:, 0] >= 0.1 - 0.07) & (made.xy[:, 0] <= 1.3 + 0.07)
    assert 20 < stands.sum() < count - 20
    assert np.array_equal(part.xy, made.xy[stands])
    place = np.cumsum(stands) - 1
    both = np.flatnonzero(stands & np.roll(stands, -1))
    assert len(both) == stands.sum() - 1
    assert part.links["a"].tolist() == place[both].tolist()
    assert part.links["b"].tolist() == place[(both + 1) % count].tolist()
    assert np.array_equal(part.links["radius"].to_numpy(), radius[both])
    of_cut = stands[leaves]
    assert part.tips["place"].tolist() == place[leaves[of_cut]].tolist()
    assert np.array_equal(part.tips["angle"].to_numpy(), tips["angle"].to_numpy()[of_cut])


def test_a_twig_at_the_avascular_zone_takes_capillaries_whatever_its_pathway_feeds() -> None:
    """A twig takes capillaries at every node that lies less than 39 um outside the
    declared outline of the avascular zone, of whatever kind its pathway is. Here an
    arterial twig runs straight towards the fovea and ends 10 um outside the outline,
    and its pathway feeds the intermediate bed alone, so that it meets the superficial
    bed at no row. Its nodes 10, 22 and 34 um outside the outline are feeding places
    without a tip, before the chain of the ring in the order of the places; the node
    at 46 um is none."""
    box: Box = (-1.2, 0.9, -0.8, 0.9)
    empty, _ = plan_by_hand(FAR_AWAY)
    edge = float(
        fields.BedFields(empty, fields.drawn(empty, box, {}), box, {}).edge_radius(1, np.pi)
    )
    assert 0.2 < edge < 0.6
    towards_the_fovea: Rows = {
        "root": (None, -(edge + 0.250), 0.0, 30.0, ARTERY),
        "r3": ("root", -(edge + 0.190), 0.0, 10.0, ARTERY),
        "r2": ("r3", -(edge + 0.130), 0.0, 10.0, ARTERY),
        "r1": ("r2", -(edge + 0.070), 0.0, 10.0, ARTERY),
        "end": ("r1", -(edge + 0.010), 0.0, 10.0, ARTERY),
    }
    plan, row = plan_by_hand(towards_the_fovea, None, {"end": 0.1})
    assert plan.pathways["kind"].tolist() == ["I"]
    drawn = fields.drawn(plan, box, {})
    of_box = fields.BedFields(plan, drawn, box, {})

    made, ways = places.superficial_places(plan, drawn, of_box, {})

    (entry,) = ways.values()
    assert (entry.terminal, entry.kind, entry.on_twig) == (row["end"], "I", ())
    on_vessels = made.node >= 0
    assert on_vessels.tolist() == [True] * 3 + [False] * (len(made.xy) - 3)
    assert np.allclose(made.xy[:3, 0], -(edge + np.array([0.010, 0.022, 0.034])), atol=1e-9)
    assert np.allclose(made.xy[:3, 1], 0.0, atol=1e-12)
    assert made.what[:3].tolist() == [FEEDING] * 3 and made.port.all()
    assert made.node[0] == node_of_every_row(plan, drawn)[row["end"]]
    assert (made.tips["place"] >= 3).all() and len(made.xy) > 100
    outside = of_box.outside(1, drawn.x, drawn.y)
    assert np.sort(outside)[:4] == pytest.approx([0.010, 0.022, 0.034, 0.046], abs=1e-9)
    assert_the_places(made, superficial_by_the_rules(plan, drawn, of_box, P)[0])
    # a longer reach takes the next node as well
    longer, _ = places.superficial_places(plan, drawn, of_box, {"ring_twig_reach": 0.045})
    assert (longer.node >= 0).sum() == 4
    # and a pathway that feeds the superficial bed has its rows and its thin twig
    plan, row = plan_by_hand(towards_the_fovea, None, {"end": 0.5})
    assert plan.pathways["kind"].tolist() == ["SI"]
    drawn = fields.drawn(plan, box, {})
    of_box = fields.BedFields(plan, drawn, box, {})
    made, ways = places.superficial_places(plan, drawn, of_box, {})
    assert next(iter(ways.values())).on_twig[0] == row["end"] and (made.node >= 0).sum() > 10
    assert_the_places(made, superficial_by_the_rules(plan, drawn, of_box, P)[0])


def test_no_twig_is_at_the_avascular_zone_where_the_rules_of_the_fovea_do_not_apply(
    twigs: tuple[Field, dict[str, int]],
) -> None:
    """The twigs at the avascular zone and the chain of the ring are of the boxes that
    apply the rules of the fovea. In a box that does not, a reach of the twigs at the
    ring that spans the box makes no place."""
    field, _ = twigs
    assert not field.of_box.near_fovea
    made, _ = places.superficial_places(
        field.plan, field.drawn, field.of_box, {"ring_twig_reach": 5.0}
    )
    assert what_differs(made, field.places[1]) == []


def test_what_is_no_node_of_the_drawn_vessels_of_a_box_is_no_place_of_its_field() -> None:
    """The drawn vessels of a box are the segments both of whose rows lie within 0.25
    mm of it. Here an arterial twig leaves the box: its terminal lies 20 um inside the
    border, and its next rows 0.08, 0.18 and 0.27 mm outside it, 0.10, 0.20 and 0.29
    mm along the twig. The row at 0.27 mm is no node of the box and no row at which
    the twig meets the bed, though it lies within the reach along the twig; in a box
    that holds it, it is one. And a terminal 30 um inside the box whose segment comes
    from a row 0.30 mm outside it is no node of the box, and its pathway is none of
    the field."""
    over_the_border: Rows = {
        "root": (None, -3.00, 0.50, 40.0, ARTERY),
        "fork": ("root", -2.80, 0.50, 30.0, ARTERY),
        "t4": ("fork", -2.55, 0.30, 10.0, ARTERY),
        "t3": ("t4", -2.27, 0.30, 10.0, ARTERY),
        "t2": ("t3", -2.18, 0.30, 10.0, ARTERY),
        "t1": ("t2", -2.08, 0.30, 10.0, ARTERY),
        "t0": ("t1", -1.98, 0.30, 10.0, ARTERY),
        "far": ("fork", -2.30, 0.75, 10.0, ARTERY),
        "lone": ("far", -1.97, 0.75, 10.0, ARTERY),
    }
    plan, row = plan_by_hand(over_the_border, None, {"t0": 0.5, "lone": 0.5})
    assert plan.pathways["terminal"].tolist() == [row["t0"], row["lone"]]
    assert plan.pathways["kind"].tolist() == ["SI", "SI"]

    box: Box = (-2.0, -1.5, 0.1, 0.9)
    field = field_of(plan, box)
    of_row = node_of_every_row(plan, field.drawn)
    assert [name for name in over_the_border if of_row[row[name]] >= 0] == ["t2", "t1", "t0"]
    for bed in (1, 2, 3):
        (entry,) = field.pathways[bed].values()
        assert entry.terminal == row["t0"]
        assert entry.on_twig == (row["t0"], row["t1"], row["t2"])
    made = field.places[1]
    with_tips = np.bincount(made.tips["place"], minlength=len(made.xy)) > 0
    assert field.drawn.row[made.node[with_tips]].tolist() == [
        row[name] for name in ("t2", "t1", "t0")
    ]
    assert (made.node >= 0).all() and len(made.xy) > 10
    assert_the_places(made, superficial_by_the_rules(plan, field.drawn, field.of_box, P)[0])

    wide: Box = (-2.6, -1.5, 0.1, 0.9)
    of_the_wide_box = field_of(plan, wide).pathways[1]
    first, second = of_the_wide_box.values()
    assert (first.terminal, second.terminal) == (row["t0"], row["lone"])
    assert first.on_twig == (row["t0"], row["t1"], row["t2"], row["t3"])
    assert second.on_twig == (row["lone"],)
    # and the pathways of the wide box are not those of the narrow one, though the
    # terminals of both lie in it
    for deeper in (places.intermediate_places, places.deep_places):
        with pytest.raises(ValueError, match="no node of the drawn vessels in the box"):
            deeper(plan, field.drawn, field.of_box, field.arrivals[2], of_the_wide_box, {})


def test_the_nerve_head_ends_1_02_disc_radii_from_the_centre_of_the_disc() -> None:
    """On trees drawn by hand about the nerve head. An artery ends 1.019 disc
    radii from the centre of the disc and a vein 1.015: their pathways are on the
    nerve head, have the kind "S" in the field whatever the plan drew, and nothing in
    a deeper bed, though the point 6 of the artery lies beyond 1.03 radii, where the
    intermediate and the deep bed are. Another artery and another vein end 1.025
    radii from the centre: their pathways keep the kinds of the plan, the vein has
    its venule, and the artery its hub and its two landings."""
    anat = plexus.eye_anatomy(SEED)
    disc, radius = np.array(anat["disc"]), float(anat["disc_radius"])

    def at(share: float, turn: float) -> tuple[float, float]:
        """The place so many disc radii from the centre of the disc in a direction."""
        return (
            float(disc[0] + share * radius * np.cos(turn)),
            float(disc[1] + share * radius * np.sin(turn)),
        )

    def radii(place: tuple[float, float]) -> float:
        """How many disc radii a place lies from the centre of the disc."""
        return float(np.hypot(place[0] - disc[0], place[1] - disc[1]) / radius)

    about_the_disc: Rows = {
        "a_root": (None, *at(0.2, 0.6), 60.0, ARTERY),
        "a_fork": ("a_root", *at(0.6, 0.6), 40.0, ARTERY),
        "a_on": ("a_fork", *at(1.019, 0.40), 12.0, ARTERY),
        "a_off": ("a_fork", *at(1.025, 0.92), 12.0, ARTERY),
        "v_root": (None, *at(0.2, -0.6), 60.0, VEIN),
        "v_fork": ("v_root", *at(0.6, -0.6), 40.0, VEIN),
        "v_on": ("v_fork", *at(1.015, -0.3), 12.0, VEIN),
        "v_off": ("v_fork", *at(1.025, -0.8), 12.0, VEIN),
        "v_out": ("v_fork", *at(1.3, -1.3), 12.0, VEIN),
    }
    kinds = {"a_on": 0.5, "a_off": 0.5, "v_on": 0.6, "v_off": 0.6, "v_out": 0.6}
    plan, row = plan_by_hand(about_the_disc, None, kinds)
    of_plan = dict(zip(plan.pathways["terminal"], plan.pathways["kind"]))
    assert [of_plan[row[name]] for name in kinds] == ["SI", "SI", "SID", "SID", "SID"]
    box: Box = (disc[0] - 1.5, disc[0] + 1.5, disc[1] - 1.5, disc[1] + 1.5)
    field = field_of(plan, box)

    # the beds are at the points 6 of both arteries
    for name in ("a_on", "a_off"):
        beside = point_of(*about_the_disc[name][1:3], 6)
        assert radii(beside) > 1.033
        assert field.of_box.exists(2, *beside) and field.of_box.exists(3, *beside, 0.02)
        assert float(plan.layers.fall(2, *beside)) ** 2 > 0.04
    assert radii(point_of(*about_the_disc["v_off"][1:3], 1)) > 1.033
    for bed in (1, 2, 3):
        by_terminal = {entry.terminal: entry for entry in field.pathways[bed].values()}
        a_on, a_off, v_on, v_off, v_out = (by_terminal[row[name]] for name in kinds)
        assert (a_on.kind, v_on.kind) == ("S", "S")
        assert (a_off.kind, v_off.kind, v_out.kind) == ("SI", "SID", "SID")
        for on_the_nerve_head in (a_on, v_on):
            in_the_beds = dataclasses.astuple(on_the_nerve_head)[4:]
            assert in_the_beds == (-1, -1, -1, -1, ())
    count = ARRIVALS[2]
    assert (v_off.venule, v_out.venule, a_off.hub) == (count, count + 1, count + 2)
    assert len(field.places[2].xy) == count + 3
    assert len(a_off.landings) == 2 and v_out.begin >= 0
    assert (field.places[3].what == DRAINING).sum() > 10
    assert_the_places(
        field.places[1], superficial_by_the_rules(plan, field.drawn, field.of_box, P)[0]
    )
    stated_2, stated_3, _, _ = deeper_by_the_rules(field, P)
    assert_the_places(field.places[2], stated_2)
    assert_the_places(field.places[3], stated_3)


def test_a_vein_beyond_the_end_of_the_intermediate_bed_drains_the_deep_bed_instead() -> None:
    """The venules and the hubs of the intermediate bed and the landings of the deep
    bed, on trees drawn by hand in an eye whose intermediate bed ends 1.1 mm temporal
    of the fovea: there the square of its fall passes 0.04. Three veins whose pathways
    drain the intermediate bed end 1.71, 1.29 and 1.03 mm from the fovea, and the bed
    is not at the first two. The first lies farther than 1.5 mm from the fovea and
    drains the deep bed instead; the second keeps its kind and has no venule; the
    third has its venule. An artery ends 70 um from that venule, so that its hub lies
    66 um from its terminal on the side away from the venule, where the bed is not:
    the hub is no place, and the artery lands in the deep bed about its point 6. In
    the eye as it is, the bed is at all of them: every vein has its venule, and the
    artery lands about its hub."""
    short_bed = Remembering.of_seed(SEED, None, {"icp_axes": (1.3, 10.0, 8.5, 7.0)})
    end_of_the_bed: Rows = {
        "v_root": (None, -2.20, 0.60, 40.0, VEIN),
        "v_stem": ("v_root", -1.90, 0.45, 30.0, VEIN),
        "v_far": ("v_stem", -1.70, 0.20, 12.0, VEIN),
        "v_fork": ("v_stem", -1.50, 0.50, 20.0, VEIN),
        "v_near": ("v_fork", -1.25, 0.30, 12.0, VEIN),
        "v_in": ("v_fork", -1.00, 0.25, 12.0, VEIN),
        "a_root": (None, -2.20, -0.10, 40.0, ARTERY),
        "a_stem": ("a_root", -1.60, -0.05, 30.0, ARTERY),
        "a_end": ("a_stem", -1.07, 0.25, 12.0, ARTERY),
    }
    names = ("v_far", "v_near", "v_in", "a_end")
    kinds = {"v_far": 0.4, "v_near": 0.4, "v_in": 0.4, "a_end": 0.5}
    begins = dict.fromkeys(("v_far", "v_near", "v_in"), (0.0, 0.0))
    box: Box = (-2.4, -0.8, -0.3, 0.8)
    terminal = {name: np.array(end_of_the_bed[name][1:3]) for name in names}
    from_the_fovea = [float(np.hypot(*terminal[name])) for name in names[:3]]
    assert np.round(from_the_fovea, 2).tolist() == [1.71, 1.29, 1.03]
    point_6 = np.array(point_of(*terminal["a_end"], 6))

    def in_a_ring(place: np.ndarray, about: np.ndarray) -> bool:
        """Whether a place lies 0.06 or 0.11 mm from another."""
        far = float(np.hypot(*(place - about)))
        return min(abs(far - 0.06), abs(far - 0.11)) < 1e-9

    def of_the_four(field: Field, row: dict[str, int], bed: int) -> list[PathwayPlaces]:
        """What the four pathways have after the places of a bed."""
        by_terminal = {entry.terminal: entry for entry in field.pathways[bed].values()}
        return [by_terminal[row[name]] for name in names]

    plan, row = plan_by_hand(end_of_the_bed, None, kinds, begins, short_bed)
    of_plan = dict(zip(plan.pathways["terminal"], plan.pathways["kind"]))
    assert [of_plan[row[name]] for name in names] == ["SID", "SID", "SI", "SI"]
    squared = [
        float(short_bed.fall(2, *point_of(*terminal[name], 1))) ** 2 for name in names[:3]
    ]
    assert squared[0] < squared[1] < 0.04 < squared[2]
    field = field_of(plan, box)
    second, third = field.places[2], field.places[3]
    assert [entry.kind for entry in of_the_four(field, row, 1)] == ["SID", "SID", "SI", "SI"]
    assert [entry.kind for entry in of_the_four(field, row, 2)] == ["SD", "SID", "SI", "SI"]
    v_far, v_near, v_in, a_end = of_the_four(field, row, 3)
    assert (v_far.kind, v_near.kind, v_in.kind, a_end.kind) == ("SD", "SID", "SI", "SI")
    assert (v_far.venule, v_near.venule, v_in.venule) == (-1, -1, ARRIVALS[2])
    assert len(second.xy) == ARRIVALS[2] + 1
    venule = second.xy[v_in.venule]
    d = float(np.hypot(*(venule - terminal["a_end"])))
    assert 0.056 < d < 0.084
    hub = terminal["a_end"] + (0.10 - 0.5 * d) * (terminal["a_end"] - venule) / d
    assert float(short_bed.fall(2, *hub)) ** 2 < 0.04 and a_end.hub == -1
    assert v_far.begin >= 0 and v_near.begin >= 0 and v_in.begin == -1
    assert len(a_end.landings) == 2
    assert all(in_a_ring(third.xy[landing], point_6) for landing in a_end.landings)
    assert not any(in_a_ring(third.xy[landing], hub) for landing in a_end.landings)
    stated_2, stated_3, _, _ = deeper_by_the_rules(field, P)
    assert_the_places(second, stated_2)
    assert_the_places(third, stated_3)

    # the eye as it is
    plan, row = plan_by_hand(end_of_the_bed, None, kinds, begins)
    field = field_of(plan, box)
    second, third = field.places[2], field.places[3]
    v_far, v_near, v_in, a_end = of_the_four(field, row, 3)
    assert (v_far.kind, v_near.kind, v_in.kind, a_end.kind) == ("SID", "SID", "SI", "SI")
    count = ARRIVALS[2]
    assert (v_far.venule, v_near.venule, v_in.venule) == (count, count + 1, count + 2)
    assert a_end.hub == count + 3 and np.allclose(second.xy[a_end.hub], hub, atol=1e-12)
    assert len(a_end.landings) == 2
    assert all(in_a_ring(third.xy[landing], hub) for landing in a_end.landings)


def test_a_collecting_venule_begins_where_the_deep_bed_is_with_a_margin_of_30_um() -> None:
    """The collecting venules of the deep bed, on trees drawn by hand at the fovea. Two
    veins whose pathways drain the deep bed end 20 um and 50 um outside the inner edge
    of that bed, and the plan lets their collecting venules begin at the terminals.
    The first has no collecting venule: the bed is not at its beginning with the
    margin of 30 um. The second has one of two pieces, from its terminal to its point
    2."""
    box: Box = (-1.2, 0.9, -0.8, 0.9)
    empty, _ = plan_by_hand(FAR_AWAY)
    of_empty = fields.BedFields(empty, fields.drawn(empty, box, {}), box, {})
    west, north = (float(of_empty.edge_radius(3, turn)) for turn in (np.pi, np.pi / 2))
    assert 0.3 < min(west, north) and max(west, north) < 0.5
    at_the_edge: Rows = {
        "v_root": (None, -1.10, 0.70, 40.0, VEIN),
        "v_fork": ("v_root", -0.60, 0.50, 20.0, VEIN),
        "v_near": ("v_fork", -(west + 0.020), 0.0, 12.0, VEIN),
        "v_far": ("v_fork", 0.0, north + 0.050, 12.0, VEIN),
        "a_root": (None, -1.10, -0.40, 40.0, ARTERY),
        "a_end": ("a_root", -0.80, -0.45, 12.0, ARTERY),
    }
    veins = ("v_near", "v_far")
    terminal = {name: np.array(at_the_edge[name][1:3]) for name in veins}
    plan, row = plan_by_hand(
        at_the_edge, None, dict.fromkeys(veins, 0.97), dict.fromkeys(veins, (0.0, 0.0))
    )
    of_plan = plan.pathways.set_index("terminal")
    for name in veins:
        way = of_plan.loc[row[name]]
        assert way["kind"] == "D"
        assert np.array_equal([way["begin_x"], way["begin_y"]], terminal[name])
    field = field_of(plan, box)
    assert field.of_box.near_fovea
    outside = [float(field.of_box.outside(3, *terminal[name])) for name in veins]
    assert outside == pytest.approx([0.020, 0.050], abs=1e-12)

    by_terminal = {entry.terminal: entry for entry in field.pathways[3].values()}
    near, far = (by_terminal[row[name]] for name in veins)
    assert (near.kind, near.begin, near.foot) == ("D", -1, -1)
    assert (far.kind, far.begin, far.foot) == ("D", ARRIVALS[3], ARRIVALS[3] + 2)
    made = field.places[3]
    assert np.array_equal(made.xy[far.begin], terminal["v_far"])
    assert np.allclose(made.xy[far.foot], point_of(*terminal["v_far"], 2), atol=1e-12)
    assert len(made.links) == 2 and (made.what == DRAINING).sum() == 3
    assert_the_places(made, deeper_by_the_rules(field, P)[1])


def test_a_landing_is_not_taken_within_0_10_mm_of_a_draining_place() -> None:
    """The landings of the deep bed, on trees drawn by hand. A collecting venule
    runs 0.18 mm straight past the point 6 of an arterial pathway, which is its hub.
    Of the sixteen points about the hub one lies farther than 0.10 mm from every
    draining place of the deep bed: 0.11 mm from the hub, on the side to which the
    venule does not bow. The pathway carries the flow of two landings and has that
    one."""
    artery = (-1.90, 0.30)
    hub = np.array(point_of(*artery, 6))
    past_the_hub: Rows = {
        "a_root": (None, -2.20, 0.30, 40.0, ARTERY),
        "a_end": ("a_root", *artery, 12.0, ARTERY),
        "v_root": (None, -2.20, 0.00, 40.0, VEIN),
        "v_end": ("v_root", float(hub[0]), float(hub[1]) - 0.09, 12.0, VEIN),
    }
    plan, row = plan_by_hand(
        past_the_hub, None, {"a_end": 0.5, "v_end": 0.97}, {"v_end": (1.0, np.pi / 2)}
    )
    assert plan.pathways["kind"].tolist() == ["SI", "D"]
    assert plan.pathways["flow"].min() > P["flow_per_landing"] and P["landings"] == (1, 2)
    field = field_of(plan, TWIGS_BOX)
    by_terminal = {entry.terminal: entry for entry in field.pathways[3].values()}
    a_end, v_end = by_terminal[row["a_end"]], by_terminal[row["v_end"]]
    second, third = field.places[2], field.places[3]
    assert v_end.venule == -1 and np.allclose(second.xy[a_end.hub], hub, atol=1e-12)
    assert 17 <= v_end.foot - v_end.begin <= 21

    drains = third.xy[third.what == DRAINING]
    turn = np.arange(8) * np.pi / 4
    sixteen = np.concatenate(
        [hub + far * np.column_stack([np.cos(turn), np.sin(turn)]) for far in (0.06, 0.11)]
    )
    clear = np.hypot(*(sixteen[:, None, :] - drains[None, :, :]).transpose(2, 0, 1)).min(
        axis=1
    )
    (the_one,) = np.flatnonzero(clear > 0.10)
    assert the_one in (8, 12) and clear[the_one] > 0.12 and np.sort(clear)[-2] < 0.095
    assert len(a_end.landings) == 1
    assert np.allclose(third.xy[a_end.landings[0]], sixteen[the_one], atol=1e-12)
    assert_the_places(third, deeper_by_the_rules(field, P)[1])


#########################################
# The places of a field: what they are  #
# a function of                         #
#########################################


def test_the_places_of_a_pathway_are_the_same_in_a_larger_box(
    eye: wiring.EyePlan, grown: dict[str, Field]
) -> None:
    """The places are a function of the tissue and not of the box. A pathway deep
    inside a box has, in a box that holds that box with 0.9 mm to spare, the same rows
    on its twig, the same kind, and its venule, its hub, its collecting venule and its
    landings at the same places; and every place of the superficial bed deep inside
    the box is there in the larger box, with the same tips."""
    inner = grown["fovea"]
    x0, x1, y0, y1 = BOXES["fovea"]
    wider: Box = (x0 - 0.9, x1 + 0.9, y0 - 0.9, y1 + 0.9)
    drawn = fields.drawn(eye, wider, {})
    of_box = fields.BedFields(eye, drawn, wider, {})
    first, ways = places.superficial_places(eye, drawn, of_box, {})
    second, ways = places.intermediate_places(eye, drawn, of_box, inner.arrivals[2], ways, {})
    third, ways = places.deep_places(eye, drawn, of_box, inner.arrivals[3], ways, {})
    larger = {1: first, 2: second, 3: third}

    def deep_inside(x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        return (x >= x0 + 0.6) & (x <= x1 - 0.6) & (y >= y0 + 0.6) & (y <= y1 - 0.6)

    of_plan = eye.pathways.set_index("name")
    compared = with_a_venule = landed = 0
    for name, entry in inner.pathways[3].items():
        if not deep_inside(of_plan.loc[name, "x"], of_plan.loc[name, "y"]):
            continue
        other = ways[name]
        compared += 1
        assert (other.terminal, other.vessel, other.kind) == (
            entry.terminal,
            entry.vessel,
            entry.kind,
        )
        assert other.on_twig == entry.on_twig and len(other.landings) == len(entry.landings)
        in_the_beds = (
            [(2, entry.venule, other.venule), (2, entry.hub, other.hub)]
            + [(3, entry.begin, other.begin), (3, entry.foot, other.foot)]
            + [(3, *pair) for pair in zip(entry.landings, other.landings)]
        )
        for bed, here, there in in_the_beds:
            assert (here >= 0) == (there >= 0)
            if here >= 0:
                assert np.array_equal(inner.places[bed].xy[here], larger[bed].xy[there])
        assert other.foot - other.begin == entry.foot - entry.begin
        with_a_venule += entry.begin >= 0
        landed += len(entry.landings)
    assert compared > 20 and with_a_venule >= 3 and landed >= 10

    def held(made: beds.Places) -> dict[tuple[float, ...], int]:
        """The places of a superficial bed deep inside the box, each with what it is
        and with its tips, and how often each stands there."""
        tips: dict[int, list[float]] = {}
        for tip in made.tips.itertuples(index=False):
            tips.setdefault(tip.place, []).extend([tip.angle, tip.free])
        found: dict[tuple[float, ...], int] = {}
        for place in np.flatnonzero(deep_inside(made.xy[:, 0], made.xy[:, 1])).tolist():
            key = (*made.xy[place].tolist(), int(made.what[place]), *tips.get(place, []))
            found[key] = found.get(key, 0) + 1
        return found

    assert held(first) == held(inner.places[1]) and len(held(first)) > 300
    # the ends of tips are the first places of a bed in both boxes
    for bed in (2, 3):
        count = ARRIVALS[bed]
        assert np.array_equal(larger[bed].xy[:count], inner.places[bed].xy[:count])


def test_the_pathways_are_gone_through_in_the_order_of_their_terminals(
    grown: dict[str, Field],
) -> None:
    """The pathways of a field are gone through in the order of the rows of their
    terminals, whatever the order of the dictionary that names them: the same places
    in the same order, and the dictionary that is returned in that order."""
    field = grown["far"]
    about = (field.plan, field.drawn, field.of_box)
    turned = dict(reversed(list(field.pathways[1].items())))

    second, ways = places.intermediate_places(*about, field.arrivals[2], turned, {})

    assert not what_differs(second, field.places[2])
    assert ways == field.pathways[2] and list(ways) == list(field.pathways[2])
    assert list(turned) == list(reversed(list(field.pathways[1])))
    mixed = list(ways.items())
    random.Random(5).shuffle(mixed)
    third, ways = places.deep_places(*about, field.arrivals[3], dict(mixed), {})
    assert not what_differs(third, field.places[3])
    assert ways == field.pathways[3] and list(ways) == list(field.pathways[3])
    terminals = [entry.terminal for entry in ways.values()]
    assert terminals == sorted(terminals) and len(terminals) > 50


def test_the_places_are_the_same_where_numpy_raises(
    eye: wiring.EyePlan, grown: dict[str, Field]
) -> None:
    """A simulation has numpy raise where it otherwise warns or says nothing; the
    places, the removal and the ties are the same to the last bit either way, and from
    call to call."""
    box = BOXES["beside the fovea"]
    with np.errstate(all="raise"):
        raising = field_of(eye, box)
    with np.errstate(all="ignore"):
        silent = field_of(eye, box)
    for bed in (1, 2, 3):
        assert not what_differs(raising.places[bed], silent.places[bed])
        assert not what_differs(raising.places[bed], grown["beside the fovea"].places[bed])
        assert raising.pathways[bed] == silent.pathways[bed]
    assert all(
        np.array_equal(one, other)
        for one, other in zip(raising.of_box.told, silent.of_box.told)
    )

    net = a_net(np.random.default_rng(34))
    ends = terminals_at((7, 0.0, 0.0, ARTERY), (8, 0.3, 0.3, VEIN))
    standing = {1: nodes_at((1, 0.02, 0.0), (2, 0.0, 0.02)), 3: nodes_at((3, 0.3, 0.35))}
    with np.errstate(all="raise"):
        dead, record = places.dead_branches(**net, reach=0.25)
        ties = places.bare_terminal_ties(ends, standing, LUMEN, {})
    with np.errstate(all="ignore"):
        again, said = places.dead_branches(**net, reach=0.25)
        assert ties.equals(places.bare_terminal_ties(ends, standing, LUMEN, {}))
    assert np.array_equal(dead, again) and dead.any()
    assert np.array_equal(record["branch_mm"], said["branch_mm"], equal_nan=True)


def test_the_places_change_nothing_that_they_are_given(eye: wiring.EyePlan) -> None:
    """The plan, the drawn vessels, the ends of tips, the dictionary of the pathways
    and the parameters are read and are as they were afterwards; a call returns a
    dictionary of its own; and no random generator is advanced. The fields alone are
    told something: where the deep bed is drained."""
    box = BOXES["beside the fovea"]
    params = {"apart": 0.09}
    drawn = fields.drawn(eye, box, {})
    of_box = Told(eye, drawn, box, {})
    table, pathways = eye.table.copy(deep=True), eye.pathways.copy(deep=True)
    held = {
        name: np.array(getattr(drawn, name))
        for name in ("x", "y", "depth", "sleeve", "a", "b")
    }
    reaching = arrivals_in(box, 7, 3)
    before = reaching.copy(deep=True)
    numpys, pythons = np.random.get_state(), random.getstate()

    first, ways_1 = places.superficial_places(eye, drawn, of_box, params)
    kept_1 = dict(ways_1)
    assert of_box.told is None
    second, ways_2 = places.intermediate_places(eye, drawn, of_box, reaching, ways_1, params)
    kept_2 = dict(ways_2)
    assert of_box.told is None
    third, ways_3 = places.deep_places(eye, drawn, of_box, reaching, ways_2, params)

    assert params == {"apart": 0.09} and of_box.told is not None
    assert eye.table.equals(table) and eye.pathways.equals(pathways)
    assert reaching.equals(before)
    assert all(np.array_equal(getattr(drawn, name), value) for name, value in held.items())
    assert ways_1 == kept_1 and ways_2 == kept_2
    assert ways_2 is not ways_1 and ways_3 is not ways_2 and ways_2 != ways_1 != ways_3
    after = np.random.get_state()
    assert numpys[0] == after[0] and np.array_equal(numpys[1], after[1])
    assert numpys[2:] == after[2:] and random.getstate() == pythons
    for made, call in (
        (first, lambda: places.superficial_places(eye, drawn, of_box, params)),
        (
            second,
            lambda: places.intermediate_places(eye, drawn, of_box, reaching, ways_1, params),
        ),
        (third, lambda: places.deep_places(eye, drawn, of_box, reaching, ways_2, params)),
    ):
        assert not what_differs(made, call()[0])


#########################################
# The parameters                        #
#########################################

# The parameters of the beds that the places of a field read, each with another value.
OTHER_VALUES: dict[str, Any] = dict(
    step=0.008,
    points=150.0,
    twig_reach=0.2,
    apart=0.07,
    vein_strip_from_um=12.0,
    spare_drains=0.3,
    twig_ports_under_um=13.0,
    vessel_band=0.025,
    ring_band=0.05,
    ring_shift=12.0,
    ring_twig_reach=0.2,
    ring_offset=0.003,
    ring_arc_nodes=4,
    lumen_base=0.9,
    vessel_lumen_sd=0.2,
    lumen_clip=(0.9, 1.1),
    ring_spoke_every=0.05,
    ring_spoke_lean_deg=(10.0, 20.0),
    arms_icp_drain=(3, 0.05),
    arms_icp_feed=(2, 0.06),
    arms_dcp_drain=(2, 0.04),
    arms_dcp_foot=(1, 0.03),
    arms_dcp_feed=(3, 0.07),
    v1=1.5,
    a1=1.3,
    v3=2.5,
    collecting_begins=0.6,
    swirl_deg=50.0,
    landings=(1, 3),
    flow_per_landing=3e-4,
)


def all_of_it(field: Field) -> list[np.ndarray]:
    """Everything that the places of a field are, as arrays: the places of the three
    beds with their vessels, tips and arms, what every pathway has in the beds, and
    what the fields were told."""
    arrays = []
    for bed in (1, 2, 3):
        made = field.places[bed]
        arrays += [made.xy, made.what, made.port, made.node]
        for table in (made.links, made.tips, made.arms):
            arrays += [table[name].to_numpy() for name in table.columns]
    entries = list(field.pathways[3].values())
    arrays += [np.array([dataclasses.astuple(entry)[:3] for entry in entries], dtype=object)]
    arrays += [np.array([str(dataclasses.astuple(entry)[3:]) for entry in entries])]
    return arrays + list(field.of_box.told)


def another(name: str, value: Any) -> Any:
    """Another value of the kind of a parameter of the beds."""
    if name in OTHER_VALUES:
        return OTHER_VALUES[name]
    if isinstance(value, tuple):
        return tuple(another(name, one) for one in value)
    if name in ("dive", "stems", "side_trees"):
        return 1 - value
    return value + 1 if isinstance(value, int) else 1.25 * value + 0.01


def test_the_places_read_the_parameters_that_the_rules_name(
    eye: wiring.EyePlan, grown: dict[str, Field]
) -> None:
    """With another value for every parameter that the places read, they are the
    places that the rules state with those values: each parameter is read where the
    rule names it. The fields of the box are those of the defaults."""
    p = bed_params.parameters(OTHER_VALUES)
    with_defaults = grown["fovea"]
    drawn, reaching = with_defaults.drawn, with_defaults.arrivals
    about = (eye, drawn, Told(eye, drawn, BOXES["fovea"], {}))
    made, ways = {}, {}
    made[1], ways[1] = places.superficial_places(*about, OTHER_VALUES)
    made[2], ways[2] = places.intermediate_places(*about, reaching[2], ways[1], OTHER_VALUES)
    made[3], ways[3] = places.deep_places(*about, reaching[3], ways[2], OTHER_VALUES)
    field = Field(eye, drawn, about[2], reaching, made, ways)

    first, _ = superficial_by_the_rules(eye, drawn, field.of_box, p)
    second, third, told, of_the_box = deeper_by_the_rules(field, p)

    for bed, stated in ((1, first), (2, second), (3, third)):
        assert_the_places(made[bed], stated)
        assert what_differs(made[bed], with_defaults.places[bed])
    assert np.allclose(
        field.of_box.told[2], [turn for _, _, turn in told], rtol=0, atol=1e-12
    )
    ways = ways[3]
    for way in of_the_box:
        entry = ways[way["name"]]
        assert (entry.on_twig, entry.venule, entry.hub) == (
            tuple(way["rows"]),
            way["venule"],
            way["hub"],
        )
        assert (entry.begin, entry.foot, entry.landings) == (
            way["begin_place"],
            way["foot_place"],
            way["landing_places"],
        )
    assert max(len(entry.landings) for entry in ways.values()) == 3
    assert set(made[1].tips["free"]) == {1, 6}


def test_every_parameter_that_the_places_read_moves_them_and_no_other_does(
    eye: wiring.EyePlan, grown: dict[str, Field]
) -> None:
    """Each of the thirty parameters that the places of a field read changes them, by
    itself, in a box at the fovea; the other 154 parameters of the beds, all changed
    together, change nothing. (The fields of the box read parameters of their own;
    they are those of the defaults here.)"""
    box = BOXES["fovea"]
    with_defaults = grown["fovea"]
    drawn = with_defaults.drawn

    def with_parameters(params: dict[str, Any]) -> list[np.ndarray]:
        of_box = Told(eye, drawn, box, {})
        made, ways = {}, {}
        made[1], ways[1] = places.superficial_places(eye, drawn, of_box, params)
        made[2], ways[2] = places.intermediate_places(
            eye, drawn, of_box, with_defaults.arrivals[2], ways[1], params
        )
        made[3], ways[3] = places.deep_places(
            eye, drawn, of_box, with_defaults.arrivals[3], ways[2], params
        )
        return all_of_it(Field(eye, drawn, of_box, with_defaults.arrivals, made, ways))

    def same(one: list[np.ndarray], other: list[np.ndarray]) -> bool:
        return all(
            first.shape == second.shape and np.array_equal(first, second)
            for first, second in zip(one, other)
        )

    usual = with_parameters({})
    assert same(usual, all_of_it(with_defaults)) and same(usual, with_parameters(dict(P)))
    assert len(OTHER_VALUES) == 30 and set(OTHER_VALUES) < set(P)
    for name, value in OTHER_VALUES.items():
        assert value != P[name] and not same(usual, with_parameters({name: value})), name
    others = {
        name: another(name, value) for name, value in P.items() if name not in OTHER_VALUES
    }
    assert len(others) == len(P) - 30 == 154
    assert same(usual, with_parameters(others))


def test_parameters_with_which_the_rules_say_nothing_are_refused(
    grown: dict[str, Field],
) -> None:
    """A length by which something is divided, a lumen or a count that is none: each
    is refused by its name, by the places of every bed and by the ties."""
    field = grown["beside the fovea"]
    about = (field.plan, field.drawn, field.of_box)
    calls = (
        lambda params: places.superficial_places(*about, params),
        lambda params: places.intermediate_places(
            *about, field.arrivals[2], field.pathways[1], params
        ),
        lambda params: places.deep_places(
            *about, field.arrivals[3], field.pathways[2], params
        ),
        lambda params: places.bare_terminal_ties(terminals_at(), {}, LUMEN, params),
    )
    refusals = [
        ("no_such_parameter", {"no_such_parameter": 1.0}),
        ("Parameter 'step' of the capillary beds is a number above 0", {"step": 0.0}),
        ("Parameter 'ring_band' .* is a number above 0", {"ring_band": -0.004}),
        ("Parameter 'ring_spoke_every' .* is a number above 0", {"ring_spoke_every": 0.0}),
        ("Parameter 'flow_per_landing' .* is a number above 0", {"flow_per_landing": 0.0}),
        ("Parameter 'lumen_base' .* is a number above 0", {"lumen_base": 0.0}),
        ("Parameter 'a1' .* is a number above 0", {"a1": -1.0}),
        ("Parameter 'v1' .* is a number above 0", {"v1": 0.0}),
        ("Parameter 'v3' .* is a number above 0", {"v3": 0.0}),
        ("Parameter 'collecting_begins' .* is a number above 0", {"collecting_begins": 0.0}),
        ("Parameter 'twig_reach' .* is a distance from 0 mm up", {"twig_reach": -0.3}),
        ("Parameter 'apart' .* is a distance from 0 mm up", {"apart": -0.1}),
        ("Parameter 'tip_tie_reach' .* is a distance from 0 mm up", {"tip_tie_reach": -1.0}),
        (
            "Parameter 'arms_icp_feed' .* a number of arms from 0",
            {"arms_icp_feed": (-1, 0.085)},
        ),
        ("Parameter 'arms_icp_drain' .* their length above 0", {"arms_icp_drain": (2, 0.0)}),
        ("Parameter 'arms_dcp_feed' .* a number of arms", {"arms_dcp_feed": (2, -0.1)}),
        ("Parameter 'arms_dcp_drain' .* a number of arms", {"arms_dcp_drain": (-3, 0.085)}),
        ("Parameter 'arms_dcp_foot' .* a number of arms", {"arms_dcp_foot": (3, 0.0)}),
        ("Parameter 'landings' .* the least and the greatest", {"landings": (2, 1)}),
        ("Parameter 'landings' .* the least and the greatest", {"landings": (-1, 2)}),
        ("Parameter 'lumen_clip' .* two factors above 0", {"lumen_clip": (1.5, 0.6)}),
        ("Parameter 'lumen_clip' .* two factors above 0", {"lumen_clip": (0.0, 1.0)}),
        ("Parameter 'ring_arc_nodes' .* a number of nodes from 1 up", {"ring_arc_nodes": 0}),
    ]
    for message, params in refusals:
        for call in calls:
            with pytest.raises(ValueError, match=message):
                call(params)
    # a place with no arm, and no landing at all, are rules like any other
    no_arms = {name: (0, 0.085) for name in P if name.startswith("arms_")}
    made, ways = calls[2](no_arms | {"landings": (0, 0)})
    assert len(made.arms) > 0 and (made.tips["attribute"] == -1).all()
    assert all(entry.landings == () for entry in ways.values())


def test_what_is_no_field_of_one_eye_is_refused(
    grown: dict[str, Field], twigs: tuple[Field, dict[str, int]]
) -> None:
    """Each in a sentence that says what the places are made of: a plan, the drawn
    vessels and the fields of one box of one eye; the ends of the tips that left the
    bed above; and the pathways that the bed above returned for the same box."""
    field = grown["beside the fovea"]
    usual = dict(
        plan=field.plan,
        drawn=field.drawn,
        fields=field.of_box,
        arrivals=field.arrivals[2],
        pathways=field.pathways[1],
    )

    def refused(message: str, deeper_alone: bool = False, **changed: Any) -> None:
        given = usual | changed
        about = (given["plan"], given["drawn"], given["fields"])
        below = (given["arrivals"], given["pathways"], {})
        calls = [
            lambda: places.intermediate_places(*about, *below),
            lambda: places.deep_places(*about, *below),
        ]
        if not deeper_alone:
            calls.append(lambda: places.superficial_places(*about, {}))
        for call in calls:
            with pytest.raises(ValueError, match=message):
                call()

    refused(
        "made of the plan of an eye, a wiring.EyePlan; got DataFrame", plan=field.plan.table
    )
    refused(
        "made of the drawn vessels of its box, as fields.drawn gives them", drawn=field.of_box
    )
    refused(
        "made of the fields of its box, a fields.BedFields; got Drawn", fields=field.drawn
    )
    refused("made for the box .* and these fields for the box", fields=grown["fovea"].of_box)
    refused(
        "name the row [0-9]+ of a drawn table, and the .* has 16 rows", plan=twigs[0].plan
    )

    table = field.arrivals[2]
    arrivals = "arrivals of a bed are the ends of the tips that left the bed above"
    refused(arrivals, True, arrivals=table.to_numpy())
    refused(arrivals, True, arrivals=table.drop(columns="hy"))
    refused(
        arrivals, True, arrivals=table.assign(x=np.where(table.index == 3, np.nan, table.x))
    )
    refused(arrivals, True, arrivals=table.assign(hx="east"))
    refused(arrivals, True, arrivals=None)

    ways = field.pathways[1]
    name, entry = next(iter(ways.items()))
    given = "given as the dictionary that the places of the bed above returned"
    refused(given, True, pathways=list(ways.values()))
    refused(given, True, pathways={name: dataclasses.astuple(entry)})
    of_this_plan = "is no pathway of this plan"
    refused(of_this_plan, True, pathways={name + 1: entry})
    other_type = dataclasses.replace(entry, vessel=ARTERY + VEIN - entry.vessel)
    refused(of_this_plan, True, pathways=ways | {name: other_type})
    refused(of_this_plan, True, pathways={name: dataclasses.replace(entry, terminal=0)})
    for kind in ("sid", "X", "S D", 5):
        refused(
            "a kind holds the letters of the beds that the pathway feeds or drains, of SID",
            True,
            pathways=ways | {name: dataclasses.replace(entry, kind=kind)},
        )
    refused(
        "which is no node of the drawn vessels in the box",
        True,
        pathways=grown["far"].pathways[1],
    )
    # a field without a pathway, and one without an end of a tip, are fields
    none = table.iloc[:0]
    made, ways = places.intermediate_places(
        field.plan, field.drawn, field.of_box, none, {}, {}
    )
    assert len(made.xy) == 0 and ways == {} and list(made.tips.columns)[0] == "place"
    made, ways = places.deep_places(field.plan, field.drawn, field.of_box, none, {}, {})
    assert len(made.xy) == 0 and ways == {} and made.xy.shape == (0, 2)


#########################################
# Side trees                            #
#########################################

TREE_TIP = tissue.STREAMS["side_tree_tip"]


def trees_by_hand(field: Field, count: int, seed: int, sprout_share: float = 0.0) -> Any:
    """Tree nodes that are made up, in the box on which the beds of a field are grown
    and a little beyond it, four of them on its border: about a third are leaves, and
    each has a piece of 10 um that ends at it. They stand for the side trees of an eye
    in a box, whose nodes a field writes into its graph after the drawn ones."""
    drawn = np.random.default_rng(seed)
    x0, x1, y0, y1 = field.of_box.padded_box
    x = drawn.uniform(x0 - 0.05, x1 + 0.05, count)
    y = drawn.uniform(y0 - 0.05, y1 + 0.05, count)
    x[:4] = (x0, x1, 0.5 * (x0 + x1), 0.5 * (x0 + x1))
    y[:4] = (0.5 * (y0 + y1), 0.5 * (y0 + y1), y0, y1)
    turn = drawn.uniform(-np.pi, np.pi, count)
    return places.SideTrees(
        x=x,
        y=y,
        from_x=x - 0.01 * np.cos(turn),
        from_y=y - 0.01 * np.sin(turn),
        vessel=np.where(drawn.uniform(size=count) < 0.5, ARTERY, VEIN),
        name=tissue.hash_u64(KEY, tissue.STREAMS["side_tree_node"], np.arange(count)),
        node=len(field.drawn.x) + np.arange(count),
        leaf=drawn.uniform(size=count) < 0.3,
        sprout_share=sprout_share,
    )


@pytest.mark.parametrize("box", tuple(BOXES))
def test_without_side_trees_the_places_are_those_of_the_call_without_them(
    box: str, grown: dict[str, Field]
) -> None:
    """The argument for the side trees is the last and has a default: told that a field
    has none, the function gives the places and the pathways that it gives when it is
    told nothing, to the last bit and in the same order."""
    field = grown[box]
    about = (field.plan, field.drawn, field.of_box, {})
    for made, ways in (
        places.superficial_places(*about, None),
        places.superficial_places(*about, trees=None),
    ):
        assert not what_differs(made, field.places[1])
        assert ways == field.pathways[1] and list(ways) == list(field.pathways[1])


@pytest.mark.parametrize("box", ("fovea", "nerve head"))
def test_the_nodes_of_side_trees_are_places_and_their_leaves_send_the_tips(
    box: str, grown: dict[str, Field]
) -> None:
    """Told the side trees of its box, the function gives the places of a field
    without side trees first, as they are and in their order, with their vessels; of
    their tips those of the rows of twigs are gone, which are the places with two tips
    on a drawn node, and the others stand as they stood. The pathways are what they
    were.

    Then every tree node that lies strictly inside the box on which the beds are grown
    and in no sleeve is a place, in the order of the nodes: feeding on an arterial tree
    and draining on a venous one, a port, and the node of the graph that it is. A leaf
    sends two tips, the first at the heading of its piece plus 25 + 30 u1 degrees and
    the second at the heading less 25 + 30 u2 degrees, u1 and u2 the draws 1 and 2 of
    the stream of these tips under the name of the node, each with two free steps; and
    no other tree node sends one while the share of the sides is 0."""
    field = grown[box]
    today = field.places[1]
    trees = trees_by_hand(field, 6000, seed=7)
    made, ways = places.superficial_places(field.plan, field.drawn, field.of_box, {}, trees)
    assert ways == field.pathways[1]

    count = len(today.xy)
    for name in ("xy", "what", "port", "node"):
        np.testing.assert_array_equal(getattr(made, name)[:count], getattr(today, name))
    pd.testing.assert_frame_equal(made.links, today.links, check_exact=True)
    pd.testing.assert_frame_equal(made.arms, today.arms, check_exact=True)
    tips_of = np.bincount(today.tips["place"].to_numpy(), minlength=count)
    on_a_twig = (tips_of == 2) & (today.node >= 0)
    left = today.tips[~on_a_twig[today.tips["place"].to_numpy()]].reset_index(drop=True)
    pd.testing.assert_frame_equal(made.tips.iloc[: len(left)], left, check_exact=True)
    assert on_a_twig.sum() > (20 if box == "fovea" else 5)
    if box == "fovea":
        assert len(left) > 20 and (today.node[left["place"].to_numpy()] == -1).any()

    x0, x1, y0, y1 = field.of_box.padded_box
    x, y = trees.x, trees.y
    inside = (x > x0) & (x < x1) & (y > y0) & (y < y1)
    in_a_sleeve = field.of_box.in_sleeve(x, y)
    there = inside & ~in_a_sleeve
    assert not inside[:4].any() and (~inside).sum() > 100
    assert (inside & in_a_sleeve).sum() > (5 if box == "fovea" else 0)
    np.testing.assert_array_equal(made.xy[count:], np.column_stack([x[there], y[there]]))
    np.testing.assert_array_equal(
        made.what[count:], np.where(trees.vessel[there] == ARTERY, FEEDING, DRAINING)
    )
    assert made.port[count:].all() and made.what.dtype == today.what.dtype
    np.testing.assert_array_equal(made.node[count:], trees.node[there])
    assert {FEEDING, DRAINING} == set(made.what[count:].tolist())

    place_of = np.full(len(x), -1)
    place_of[there] = count + np.arange(int(there.sum()))
    leaves = np.flatnonzero(there & trees.leaf)
    heading = np.arctan2(y - trees.from_y, x - trees.from_x)
    one = tissue.hash01(trees.name, TREE_TIP, 1)
    other = tissue.hash01(trees.name, TREE_TIP, 2)
    of_trees = made.tips.iloc[len(left) :]
    assert len(of_trees) == 2 * len(leaves) > 1000
    assert of_trees["place"].tolist() == np.repeat(place_of[leaves], 2).tolist()
    assert (of_trees["free"] == 2).all() and (of_trees["arm"] == 0).all()
    assert (of_trees["attribute"] == -1).all()
    angle = of_trees["angle"].to_numpy()
    np.testing.assert_allclose(
        angle[0::2],
        heading[leaves] + np.deg2rad(25.0 + 30.0 * one[leaves]),
        rtol=0,
        atol=1e-12,
    )
    np.testing.assert_allclose(
        angle[1::2],
        heading[leaves] - np.deg2rad(25.0 + 30.0 * other[leaves]),
        rtol=0,
        atol=1e-12,
    )
    off = np.rad2deg(angle[0::2] - heading[leaves]), np.rad2deg(heading[leaves] - angle[1::2])
    for turned in off:
        assert turned.min() >= 25.0 - 1e-9 and turned.max() < 55.0
        assert turned.min() < 26.0 and turned.max() > 54.0
    assert np.abs(off[0] - off[1]).max() > 20.0


def test_with_a_share_of_the_sides_a_node_that_is_no_leaf_sends_one_tip(
    grown: dict[str, Field],
) -> None:
    """With a share above 0 a tree place that is no leaf sends one tip where the third
    draw under its name is below the share: to the side that the first draw names, 75
    + 30 u2 degrees off the heading of its piece, with two free steps. These tips stand
    after those of all leaves, in the order of the nodes; the places and every other
    tip are those of the same trees without a share."""
    field = grown["beside the fovea"]
    about = (field.plan, field.drawn, field.of_box, {})
    without, _ = places.superficial_places(*about, trees_by_hand(field, 4000, seed=9))
    trees = trees_by_hand(field, 4000, seed=9, sprout_share=0.4)
    made, _ = places.superficial_places(*about, trees)

    for name in ("xy", "what", "port", "node"):
        np.testing.assert_array_equal(getattr(made, name), getattr(without, name))
    pd.testing.assert_frame_equal(
        made.tips.iloc[: len(without.tips)], without.tips, check_exact=True
    )
    x0, x1, y0, y1 = field.of_box.padded_box
    x, y = trees.x, trees.y
    there = (x > x0) & (x < x1) & (y > y0) & (y < y1) & ~field.of_box.in_sleeve(x, y)
    one, other, chance = (tissue.hash01(trees.name, TREE_TIP, draw) for draw in (1, 2, 3))
    sides = np.flatnonzero(there & ~trees.leaf & (chance < 0.4))
    of_sides = made.tips.iloc[len(without.tips) :]
    assert len(of_sides) == len(sides) > 500
    assert len(sides) == pytest.approx(0.4 * (there & ~trees.leaf).sum(), rel=0.1)
    count = len(field.places[1].xy)
    place_of = np.full(len(x), -1)
    place_of[there] = count + np.arange(int(there.sum()))
    assert of_sides["place"].tolist() == place_of[sides].tolist()
    assert (of_sides["free"] == 2).all() and (of_sides["attribute"] == -1).all()
    heading = np.arctan2(y - trees.from_y, x - trees.from_x)[sides]
    side = np.where(one[sides] < 0.5, 1.0, -1.0)
    np.testing.assert_allclose(
        of_sides["angle"].to_numpy(),
        heading + side * np.deg2rad(75.0 + 30.0 * other[sides]),
        rtol=0,
        atol=1e-12,
    )
    assert 0.4 < (side > 0).mean() < 0.6


def test_side_trees_that_are_none_are_refused(grown: dict[str, Field]) -> None:
    """The side trees of a box are flat arrays of one length, of trees that are arterial
    or venous, with a share of the sides that is a finite number of 0 or more; they are
    closed to writing; and the places take a ``SideTrees`` or nothing."""
    field = grown["beside the fovea"]
    trees = trees_by_hand(field, 50, seed=1)
    given = {name: getattr(trees, name) for name in places._TREE_ARRAYS}
    for name in given:
        assert not getattr(trees, name).flags.writeable, name
        with pytest.raises(ValueError, match="one entry per tree node"):
            places.SideTrees(**{**given, name: given[name][:-1]})
    with pytest.raises(ValueError, match="one entry per tree node"):
        places.SideTrees(**{name: held.reshape(5, 10) for name, held in given.items()})
    with pytest.raises(ValueError, match="arterial .1. or venous .2.; got the types"):
        places.SideTrees(**{**given, "vessel": np.full(50, 3)})
    for share in (-0.1, float("nan"), float("inf"), True, "0.1", None):
        with pytest.raises(ValueError, match="share of the nodes of a side tree"):
            places.SideTrees(**given, sprout_share=share)
    assert places.SideTrees(**given, sprout_share=1).sprout_share == 1.0
    about = (field.plan, field.drawn, field.of_box, {})
    for no_trees in ("trees", given, 1, [trees]):
        with pytest.raises(ValueError, match="given to the places of its superficial bed"):
            places.superficial_places(*about, no_trees)
    # no tree node at all is a field whose box holds none: the places of today, and
    # the rows of the twigs without their tips
    none = places.SideTrees(**{name: held[:0] for name, held in given.items()})
    made, _ = places.superficial_places(*about, none)
    today = field.places[1]
    np.testing.assert_array_equal(made.xy, today.xy)
    assert len(made.tips) < len(today.tips)


def test_the_pathways_with_a_part_in_the_superficial_bed(
    eye: wiring.EyePlan, grown: dict[str, Field]
) -> None:
    """``superficial_pathways`` says of every pathway of a plan whether a field that
    holds its terminal gives it a part in the superficial bed: its kind holds S, or
    its terminal lies on the nerve head, within 1.02 disc radii of the centre of the
    disc. It is what the fields say of their pathways, pathway for pathway."""
    holds = places.superficial_pathways(eye)
    table = eye.pathways
    assert holds.shape == (len(table),) and holds.dtype == bool
    by_kind = np.array(["S" in kind for kind in table["kind"]])
    disc = np.array(eye.anat["disc"], dtype=float)
    from_disc = np.hypot(table["x"].to_numpy() - disc[0], table["y"].to_numpy() - disc[1])
    on_the_head = from_disc < 1.02 * eye.anat["disc_radius"]
    np.testing.assert_array_equal(holds, by_kind | on_the_head)
    assert holds.any() and (~holds).any() and on_the_head.any()
    assert (on_the_head & ~by_kind).any()
    of_name = dict(zip(table["name"].tolist(), holds.tolist()))
    seen = 0
    for field in grown.values():
        for name, entry in field.pathways[1].items():
            assert ("S" in entry.kind) == of_name[name], (name, entry.kind)
            seen += 1
    assert seen > 300
    with pytest.raises(ValueError, match="those of its plan, a wiring.EyePlan"):
        places.superficial_pathways(table)


#########################################
# The module, and the places of a seed  #
#########################################


def test_the_module_reads_what_stands_above_it_and_makes_no_generator() -> None:
    """Read from its syntax tree, the module imports of the package the two vessel
    types, the parameters of the beds, the tissue, the places and the strands of the
    growth of a bed, the plan of an eye and the drawn vessels and fields of a box, and
    nothing of the module that builds a field; it needs no graph library; it makes no
    random generator; the hashes that it draws are those of five streams; and it
    offers eight names."""
    tree = ast.parse(Path(places.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0 and node.module is not None
            imported |= {f"{node.module}.{alias.name}" for alias in node.names}
    package = retina.__name__
    assert {name for name in imported if name.startswith("vivarium_eye_vessels")} == {
        f"{package}.ARTERY",
        f"{package}.VEIN",
        f"{package}.bed_params",
        f"{package}.tissue",
        f"{package}.whatever_numpy_reports",
        f"{package}.beds.Places",
        f"{package}.beds.chains",
        f"{package}.fields.BedFields",
        f"{package}.fields.Drawn",
        f"{package}.fields.in_box",
        f"{package}.wiring.EyePlan",
    }
    roots = {name.split(".")[0] for name in imported}
    assert roots == {"__future__", "dataclasses", "numbers", "operator", "typing"} | {
        "numpy",
        "pandas",
        "scipy",
        "vivarium_eye_vessels",
    }
    named = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    named |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not named & {"random", "default_rng", "Generator", "RandomState", "SeedSequence"}
    streams = {
        node.slice.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Subscript)
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "STREAMS"
        and isinstance(node.slice, ast.Constant)
    }
    assert streams == {"place", "ring", "collecting", "swirl", "side_tree_tip"}
    assert {tissue.STREAMS[name] for name in streams} == {
        PLACE,
        RING,
        COLLECTING,
        SWIRL,
        TREE_TIP,
    }
    offered = [
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_")
    ]
    assert offered == [
        "PathwayPlaces",
        "SideTrees",
        "superficial_pathways",
        "superficial_places",
        "intermediate_places",
        "deep_places",
        "dead_branches",
        "bare_terminal_ties",
    ]
    # the roles that the places lay are roles of the files of a network, of the kinds
    # and in the beds that the format gives them
    assert interchange.ROLE_KINDS[TERMINAL_RING] == (CAPILLARY,)
    assert interchange.ROLE_BEDS[TERMINAL_RING] == (1,) == interchange.ROLE_BEDS[0]
    assert interchange.ROLE_KINDS[COLLECTING_VENULE] == (VEIN,)
    assert interchange.ROLE_BEDS[COLLECTING_VENULE] == (3,)
    assert {2, 3} <= set(interchange.ROLE_BEDS[ARTERIOLE]) & set(
        interchange.ROLE_BEDS[VENULE]
    )
    assert set(interchange.PATHWAY_ROLES) >= {ARTERIOLE, VENULE, COLLECTING_VENULE}
    assert TERMINAL_RING == interchange.RING_ROLE


def test_a_pathway_of_a_field_is_a_record_that_cannot_be_changed() -> None:
    """What a pathway has in the beds is a frozen record of plain values: two with the
    same entries are equal, an entry cannot be set, and without a place in a bed it
    says -1 or ()."""
    entry = PathwayPlaces(terminal=7, vessel=VEIN, kind="SD")
    assert dataclasses.astuple(entry) == (7, VEIN, "SD", (), -1, -1, -1, -1, ())
    assert [field.name for field in dataclasses.fields(entry)] == [
        "terminal",
        "vessel",
        "kind",
        "on_twig",
        "venule",
        "hub",
        "begin",
        "foot",
        "landings",
    ]
    assert entry == PathwayPlaces(7, VEIN, "SD") and entry != PathwayPlaces(7, VEIN, "S")
    with pytest.raises(dataclasses.FrozenInstanceError):
        entry.kind = "S"  # type: ignore[misc]
    assert dataclasses.replace(entry, landings=(3, 4)).landings == (3, 4)


def held_of_a_field(field: Field) -> dict[str, Any]:
    """What is held of the places of a field, the ends of tips left out, which are
    made up: for each bed the number of its places, of those that drain and that feed,
    of its ports and of its places on drawn vessels, of the vessels laid between
    places, of its tips and of the kinds of its arms; the sums of the coordinates of
    its places, of the headings of its tips and of the radii of its laid vessels (mm,
    radians); and how many pathways of the field have each kind, a venule, a hub, a
    collecting venule, and how many landings."""
    held: dict[str, Any] = {}
    for bed in (1, 2, 3):
        made = field.places[bed]
        made_up = ARRIVALS.get(bed, 0)  # the ends of tips, which are no places of a rule
        held[f"bed {bed}"] = dict(
            places=len(made.xy) - made_up,
            draining=int((made.what == DRAINING).sum()),
            feeding=int((made.what[made_up:] == FEEDING).sum()),
            ports=int(made.port.sum()),
            on_vessels=int((made.node >= 0).sum()),
            laid=len(made.links),
            tips=len(made.tips) - made_up,
            arms=len(made.arms),
            free_steps=int(made.tips["free"].sum()),
            sum_x=float(made.xy[made_up:, 0].sum()),
            sum_y=float(made.xy[made_up:, 1].sum()),
            sum_headings=float(made.tips["angle"].iloc[made_up:].sum()),
            sum_radii=float(made.links["radius"].sum()),
        )
    entries = list(field.pathways[3].values())
    kinds: dict[str, int] = {}
    for entry in entries:
        kinds[entry.kind] = kinds.get(entry.kind, 0) + 1
    held["pathways"] = dict(
        kinds=dict(sorted(kinds.items())),
        rows_on_twigs=sum(len(entry.on_twig) for entry in entries),
        venules=sum(entry.venule >= 0 for entry in entries),
        hubs=sum(entry.hub >= 0 for entry in entries),
        collecting_venules=sum(entry.begin >= 0 for entry in entries),
        landings=sum(len(entry.landings) for entry in entries),
    )
    return held


def test_the_places_of_a_seed_are_those_that_they_were(grown: dict[str, Field]) -> None:
    """The places of one seed are held as they are: a change that is not meant to
    alter the beds leaves them, and one that is meant to measures them again. Whole
    numbers are held exactly, sums to nine digits behind the point: a sine or a
    square root may differ in its last digit between numerical libraries."""
    held = held_of_a_field(grown["fovea"])

    assert set(held) == set(THE_PLACES_OF_THE_SEED)
    for part, numbers in THE_PLACES_OF_THE_SEED.items():
        for name, number in numbers.items():
            if isinstance(number, float):
                assert held[part][name] == pytest.approx(number, rel=0, abs=1e-9), (
                    part,
                    name,
                )
            else:
                assert held[part][name] == number, (part, name)
