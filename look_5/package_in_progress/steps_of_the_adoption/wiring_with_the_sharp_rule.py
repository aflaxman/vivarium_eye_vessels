"""The plan of an eye: what its capillary beds read of its arterioles and venules.

The node table of an eye holds its two trees down to twigs that are hardly wider than a
capillary. A network of one field of the eye, its capillary beds in three dimensions,
has to know of these trees which of their vessels it draws, where a tree ends in the
beds, which beds such an end feeds or drains and how much blood passes there. All of
that is decided here, once for the eye and before any field is laid. No field enters
the plan, so every field of an eye reads the same one. What a module that stands on the
plan makes once for the eye, and not for a field, it can keep with the plan
(:meth:`EyePlan.kept`).

    plan = eye_plan(state, nodes)         # a growth state and its node table
    plan.table                            # the drawn table: one row per drawn node
    plan.pathways                         # one row per terminal: kind, flow, name
    plan.twig(terminal)                   # the rows of a twig, from its terminal upward

**The drawn table** is what a network draws of the node table, and all that the beds
know of the trees. A rule makes it of the node table (``DrawnRule``): a rule may leave
rows of the node table out and may lay rows of its own on segments of the node table,
never wider than the segment; it moves nothing and adds no course that the node table
does not have. The package has three, and the parameters ``stems`` and ``side_trees``
say which a plan takes. :func:`drawn_table` (``stems`` 1, the default) keeps the wider
segments as they are and lets every thinner vessel that leaves a kept one end in a
short stem: the stem follows the course of the node table, hands its blood to the
capillary beds on its way, thins with the blood that it has left and ends where half
of it is gone; what the node table has beyond is not drawn, its tissue being supplied
through the beds. :func:`every_row` (``stems`` 0) draws every row as it is.

The third is an exception to what a rule may do. :func:`drawn_with_side_trees`
(``side_trees`` 1) is the first of the two for a field whose drawn vessels branch on in
side trees. It gives the node table lumens and places of its own before anything is drawn
of it: thin vessels become thinner and wide ones wider, and every node is moved by a smooth
map of the plane, so that the vessels lie less along the horizontal through the fovea, run
round the fovea as well as towards it, and wind (:class:`Meander`). The thinner vessels, which
turn from edge to edge of the tissue mesh of the engine, are ironed to arcs after that
(:func:`ironed`). Then it leaves out ends of
kept vessels that run into others, turn round or leave their vessel backwards, lets a vessel
go on with the lumen that it had where such an end was a branch of it, and thins the vessels
towards their ends and towards the avascular zone. Its rows are held against the lumens and
the places that it gives the node table; beyond a branch that is gone, and in a stem, a row
can be wider than the segment on which it lies, but never wider than the row on which it
hangs. The node table itself is not changed, so the drawn vessels of such a field do not lie
on it but beside it, by as much as the record of the rule says at the most, and a plan has the
places that its rows have in a network (``EyePlan.x``, ``EyePlan.y``). A field moves them once
more, by some hundredths of a mm at the most: last of all it gives its vessels corners where
branches leave them (:mod:`~vivarium_eye_vessels.retina.capillaries`), which a plan does not
know, because it knows no side tree.

**Terminals, twigs and pathways.** A terminal is a row of the drawn table that has a
parent and no child. Its twig is the last unbranched stretch of its tree: the terminal
and, going upward row by row, every row that has one child and is no root, up to the
first row that has two children or more or is a root, which is not part of it. A
pathway is a terminal with its twig and the vessels that will tie it to the beds; there
is one for every terminal. An arterial pathway feeds the superficial bed and goes on to
the intermediate one (the kind ``"SI"``) or dives to the intermediate bed straight
(``"I"``). A venous pathway drains the beds whose letters its kind holds, of ``S``
(superficial), ``I`` (intermediate) and ``D`` (deep), with the shares of the parameter
``venous_kinds``; then every venous pathway whose terminal has no pathway that drains
the deep bed within ``deep_cover`` of it drains the deep bed as well. A pathway that
drains the deep bed has a place near its terminal where its collecting venule begins.

**Flow.** What leaves an arterial tree at a row, or enters a venous one, is the flow
of the row less that of its children. Every row hands it to the terminal beyond it,
away from the root, to which the way along the tree is shortest; what a terminal is
handed is the flow of its pathway, and the flow of a row is the sum over the terminals
beyond it. Both are scaled so that the arterial roots together carry the blood flow of
the eye (the trait ``blood_flow`` of the layer model) and are given in mm^3 per second.

**Three draws of the tissue** go with the plan because they belong to the eye and to
no bed: which vessel lies on top where an artery crosses a vein
(:meth:`EyePlan.artery_on_top`), the waviness of the tissue (:meth:`EyePlan.warp`) and
the four numbers of the course of a vessel (:meth:`EyePlan.course_draws`).

Everything random here is a hash of the eye and of whole numbers that name something in
its tissue (:mod:`~vivarium_eye_vessels.retina.tissue`): a terminal is named by its
vessel type and its tissue site, or, where its row has no site, by its vessel type and
the 1 um cell of the node of the segment on which it lies, at the place that the plan
gives that node; never by the number of a row. No random generator is made, and the
growth state and the node table are read and not changed. Lengths are mm, and places are
in the frame of the growth engine: the fovea at the origin, the disc at positive x.
"""

from __future__ import annotations

import copy
import json
import math
import operator
from collections.abc import Callable, Hashable, Mapping
from dataclasses import dataclass
from numbers import Integral
from typing import Any, Self, TypeVar

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, bed_params, tissue
from vivarium_eye_vessels.retina.layers import SIDE_TREE_LAYERS, Layers

# A rule for what a network draws of the node table: it is given the node table (all
# its columns and its attrs), the layer model of the eye and the parameters of the beds
# in force, and returns the drawn table. :class:`EyePlan` says what the table holds.
DrawnRule = Callable[[pd.DataFrame, Layers, dict[str, Any]], pd.DataFrame]
_Made = TypeVar("_Made")

# The roles of the pieces of a drawn vessel in the files of a network.
_KEPT_SEGMENT, _STEM = 0, 1
# The kinds of an arterial pathway: straight to the intermediate bed, or through the
# superficial bed. Those of a venous one stand in the order of the shares of the
# parameter venous_kinds.
_FED_STRAIGHT, _FED_THROUGH = "I", "SI"
_VENOUS_KINDS = ("S", "SI", "SID", "ID", "I", "D", "SD")
_DEEP = "D"

# Numbers that stand in the rules themselves: a change of one is a change of the rule.
# A collecting venule begins this share of collecting_from_terminal, times a share of
# its own, from its terminal.
_BEGIN_WITHIN = 0.7
# Beginnings that are too near move apart in this many rounds, each by this share of
# what they lack.
_ROUNDS_APART = 12
_MOVE = 0.25
# The deep bed is not where the inner retina is less than this much (um) thicker than
# at the edge of the avascular zone, within this distance (mm) of the fovea,
_DEEP_BED_FROM_UM = 45.0
_FOVEAL_REACH = 1.5
# nor within this many disc radii of the centre of the disc.
_DISC_RADII = 1.05
# Decimals of a mm to which the place of a crossing is rounded before its cell is taken.
_CROSSING_DECIMALS = 6
# In the rule of kept segments and stems: below the least flow of the node table the
# lumen of a vessel goes with this power of the blood that it carries,
_LUMEN_BELOW_THE_TABLE = 1.0 / 3.0
# and the law of lumen against flow is read at no less blood than this (mm^2 of tissue).
_LEAST_BLOOD = 1e-12
# The two distances of keep_radii are taken to lie at least this far apart (mm), and a
# segment to hand over at least this much along its length (mm^2 of tissue): what
# keeps a division from nothing.
_LEAST_BETWEEN_RADII = 1e-9
_LEAST_HANDED = 1e-12
# Under side trees, mm: how far up from its tip the end of a kept vessel is looked at;
# the longest stretch at a tip that goes because it runs into another vessel or turns
# round; how much farther up the direction lies with which that of a place is compared;
# what of an end that runs beside another vessel does not count, from its fork on; what
# would stay of an end at the least; and the distance between the points of an axis.
_LOOKS_UP = 1.6
_MOST_OF_AN_END = 0.55
_TURNS_WITHIN = 0.32
_ABOUT_A_FORK = 0.22
_STUMP = 0.25
_ALONG_AXES = 0.010
# So many times at the most the ends that are left are looked at again.
_ROUNDS_OF_ENDS = 8
# The two distances at which an end lies near another vessel are at most this (mm), and
# the two powers of the law of lumens at most that.
_FARTHEST_BESIDE = 0.5
_GREATEST_POWER = 10.0
# The component of the two noises of the waviness of the tissue (``warp_x``, ``warp_y``) by
# which the drawn vessels wind; the waviness is made of the same streams without a component.
_MEANDER = 7
# How much the displacement of a meander may change from place to place (mm a mm): with
# more than the first, root mean square, the map of the tissue folds whatever the eye (it did
# for each of 400 keys), and where it is below the second everywhere the map is one-to-one.
_FOLDS_IN_EVERY_EYE = 0.45
_ONE_TO_ONE = 1.0
# Radians: with a turn away from the horizontal of so much or more places on one circle about
# the fovea come to one place, and the map folds.
_TURN_FOLDS = 0.5
# Of an eddy of the drawn vessels: how far its middle strays in its lattice (spacings); the
# spread of the logarithm of its width, and how many standard deviations its turn and its
# width are off at the most; how many widths the avascular zone and the nerve head lie away
# from its middle at the least, and the narrowest that there is (mm); and where it ends, the
# square of the distance from its middle over twice that of the width, 8 widths off, where a
# turn has fallen to a part in 1e14. And its draws in the stream of the eddies, behind the two
# by which its middle strays (``tissue.lattice``).
_EDDY_JITTER = 0.3
_EDDY_UNEVEN = 0.2
_EDDY_MOST = 2.0
_EDDY_FROM_WHAT_STAYS = 3.0
_EDDY_LEAST = 0.12
_EDDY_ENDS = 32.0
_EDDY_TURNS, _EDDY_IS_WIDE = 3, 4
# Radians: the greatest standard deviation of the turns of the eddies, with which none turns by
# as much as half a circle. And the greatest shear of the tissue by the eddies, root mean square
# (mm a mm). Their map is one-to-one whatever that is, but a drawn vessel is straight from row
# to row: in eleven eyes one to three pairs of vessels of one type came to cross with numbers
# that shear by 2.0 (three settings), and 15 and 36 with such as shear by 2.5 (two). The turn
# about the fovea is held to the same bound, together with the eddies: beside eddies that
# shear by 0.68 it made none, three and four pairs cross where the two came to 2.04, and 18 and
# 14 where they came to 6.4 and to 9.7.
_GREATEST_EDDY = 1.5
_SHEARED_APART = 2.0
# mm: the farthest from the fovea that eddies lie, the radius of the retina of the growth
# engine. And so many spacings of their lattice from the fovea to where they end at the most:
# every eddy is a pass over the rows of the node table, and this makes a thousand of them.
_FARTHEST_EDDY = 16.0
_MOST_SPACINGS = 16.0
# mm: farther from the fovea than this no place lies inside an avascular zone, which the
# layer model looks for within 1.2 mm.
BEYOND_EVERY_ZONE = 2.0
# Where vessels are ironed, mm: the longest bending length that there is, and the shortest
# length that a segment is taken to have, which keeps a direction from nothing. And in how
# many rounds rows fall back to where they lay, by one row of their tree more in every round,
# before none is ironed.
_LONGEST_BEND = 1.0
_SHORTEST_PIECE = 1e-6
_ROUNDS_BACK = 40
# Degrees by which a wide vessel turns at a row, the one before it and the one beyond it, added:
# from the first on it is ironed there, and from the second on as a thin one is.
_SHARP_FROM, _SHARP_WHOLE = 60.0, 110.0

# What a drawn table is held to: a row lies within this (mm) of the segment of the node
# table that it names, and of the row of the node table at which it stands; a radius and
# a flow may pass their bounds by these shares, which is what arithmetic on them can add.
_ON_SEGMENT = 1e-9
_RADIUS_SLACK = 1e-12
_FLOW_SLACK = 1e-9

_NODE_COLUMNS = ("x", "y", "parent", "radius", "vtype", "flow", "site")
_DRAWN_COLUMNS = (
    "x",
    "y",
    "parent",
    "radius",
    "vtype",
    "site",
    "node",
    "segment",
    "role",
    "along",
    "flow",
)
_WHOLE_COLUMNS = ("parent", "vtype", "site", "node", "segment", "role")
_RECORD_COUNTS = ("rows_of_the_node_table", "rows_kept", "stems", "rows_of_stems")


def _column(table: pd.DataFrame, name: str, whole: bool, of: str) -> np.ndarray:
    """One column of a table as 64-bit whole numbers or as floating-point numbers, or
    an error that names the column."""
    values = np.asarray(table[name])
    numbers = values.dtype.kind in "iuf"
    if whole:
        if numbers and values.dtype.kind == "f":
            numbers = bool(np.all(np.isfinite(values)) and np.all(values == np.rint(values)))
        if numbers:
            return values.astype(np.int64)
    elif numbers:
        return values.astype(np.float64)
    kind = "whole numbers" if whole else "numbers"
    raise ValueError(f"Column {name!r} of {of} holds {kind}; this one does not.")


def _node_table(nodes: pd.DataFrame) -> dict[str, np.ndarray]:
    """The columns of a node table that a plan reads, or an error that says what a
    node table is."""
    if not isinstance(nodes, pd.DataFrame):
        raise ValueError(
            "A node table is the table of the vessel nodes of an eye, as "
            f"geometry.vessel_nodes and network.generate give it; got {type(nodes).__name__}."
        )
    missing = [name for name in _NODE_COLUMNS if name not in nodes.columns]
    if missing:
        raise ValueError(
            f"The node table lacks the columns {missing}; a plan reads "
            f"{list(_NODE_COLUMNS)} of it."
        )
    count = len(nodes)
    if not np.array_equal(np.asarray(nodes.index), np.arange(count)):
        raise ValueError(
            "The rows of a node table are numbered from 0 up in the order in which they "
            "stand, as geometry.vessel_nodes numbers them: a parent, a segment and a "
            "node are named by these numbers. This table has another index."
        )
    tree = {
        name: _column(nodes, name, name in _WHOLE_COLUMNS, "the node table")
        for name in _NODE_COLUMNS
    }
    if not (np.isfinite(tree["x"]).all() and np.isfinite(tree["y"]).all()):
        raise ValueError(
            "The node table has a row without a place: x and y are numbers of mm."
        )
    parent = tree["parent"]
    if ((parent < -1) | (parent >= count) | (parent == np.arange(count))).any():
        raise ValueError(
            "The node table names parents that are not among its rows: a parent is "
            "another row, or -1 for a root."
        )
    return tree


def every_row(nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
    """The node table as it is, as a drawn table: every row is drawn, none is left
    out, moved or made thinner.

    The columns ``x``, ``y``, ``parent``, ``radius``, ``vtype``, ``site`` and ``flow``
    are those of the node table, in its order and to the last bit; every row stands at
    its own row of the node table (``node``) and on its own segment (``segment``), as a
    kept segment (``role`` 0, ``along`` 0). ``attrs["drawn"]`` says so in the words of
    the description of a network. ``layers`` and ``params`` are what every rule is
    given; this one reads neither.
    """
    tree = _node_table(nodes)
    rows = np.arange(len(nodes), dtype=np.int64)
    drawn = pd.DataFrame(
        {
            "x": tree["x"],
            "y": tree["y"],
            "parent": tree["parent"],
            "radius": tree["radius"],
            "vtype": tree["vtype"],
            "site": tree["site"],
            "node": rows,
            "segment": rows,
            "role": np.full(len(rows), _KEPT_SEGMENT, dtype=np.int64),
            "along": np.zeros(len(rows)),
            "flow": tree["flow"],
        }
    )
    drawn.attrs["drawn"] = {
        "rule": "every row",
        "rows_of_the_node_table": len(rows),
        "rows_kept": len(rows),
        "stems": 0,
        "rows_of_stems": 0,
    }
    return drawn


def _levels(parent: np.ndarray) -> np.ndarray:
    """The number of rows above every row of a forest: 0 for a root."""
    level = np.zeros(len(parent), np.int32)
    current = parent.copy()
    while True:
        alive = current >= 0
        if not alive.any():
            return level
        level[alive] += 1
        current[alive] = parent[current[alive]]


def _stem_rules(params: dict[str, Any] | None) -> dict[str, Any]:
    """The parameters of the beds in force, or an error for those with which the rule
    of kept segments and stems says nothing."""
    p = bed_params.parameters(params)
    like = bed_params.PARAMS
    if min(p["keep_um"]) < 0.0:
        raise ValueError(
            "Parameter 'keep_um' of the capillary beds takes two lumens in um, none "
            f"below 0, like {like['keep_um']}; got {p['keep_um']}."
        )
    near, far = p["keep_radii"]
    if not 0.0 <= near <= far:
        raise ValueError(
            "Parameter 'keep_radii' of the capillary beds takes two distances from the "
            f"fovea in mm, from 0 up and the nearer first, like {like['keep_radii']}; got "
            f"{p['keep_radii']}."
        )
    if p["stem_give"] < 0.0:
        raise ValueError(
            "Parameter 'stem_give' of the capillary beds is what a stem hands over per "
            f"mm, from 0 mm^2 of tissue up, like {like['stem_give']}; got {p['stem_give']}."
        )
    if not 0.0 <= p["stem_tip_share"] <= 1.0:
        raise ValueError(
            "Parameter 'stem_tip_share' of the capillary beds is a share from 0 to 1, "
            f"like {like['stem_tip_share']}; got {p['stem_tip_share']}."
        )
    if not p["stem_piece"] > 0.0:
        raise ValueError(
            "Parameter 'stem_piece' of the capillary beds is a length above 0 mm, like "
            f"{like['stem_piece']}; got {p['stem_piece']}."
        )
    if p["stem_least"] < 0.0:
        raise ValueError(
            "Parameter 'stem_least' of the capillary beds is a length from 0 mm up, like "
            f"{like['stem_least']}; got {p['stem_least']}."
        )
    return p


def _calibre_factors(nodes: pd.DataFrame) -> dict[int, float]:
    """By which the lumens of the arteries and of the veins of an eye differ from
    those of an eye of average calibre, from the two calibre traits that its node
    table carries; or an error where it carries none."""
    try:
        eye = nodes.attrs["anat"]["eye"]
        caliber, vein_to_artery = float(eye["caliber"]), float(eye["vein_to_artery"])
    except (KeyError, IndexError, TypeError, ValueError):
        caliber = vein_to_artery = np.nan
    if not (0.0 < caliber < np.inf and 0.0 < vein_to_artery < np.inf):
        raise ValueError(
            "A node table carries the traits of its eye in attrs['anat']['eye'], as "
            "geometry.vessel_nodes and network.load_network give them; the rule of kept "
            "segments and stems reads 'caliber' and 'vein_to_artery' there, two numbers "
            "above 0, and this table has none."
        )
    return {ARTERY: caliber, VEIN: caliber * vein_to_artery}


def _lumen_law(
    flow: np.ndarray, lumen: np.ndarray, least_lumen: float
) -> Callable[[float], float]:
    """The law of lumen against flow of the vessels of one type of an eye, read from
    rows of its node table: a function that gives the lumen of a vessel that carries
    so much blood.

    ``flow`` is the flow of every row and ``lumen`` its lumen, in whatever unit the
    law is to give. For every flow that occurs the law has the largest lumen of its
    rows, and where that would fall with the flow the largest so far; between two such
    flows it is linear in the flow; below the least of them the lumen there falls
    with the cube root of the blood; and it is nowhere below ``least_lumen``.
    """
    in_order = np.argsort(flow, kind="stable")
    flows, first = np.unique(flow[in_order], return_index=True)
    widest = np.maximum.accumulate(np.maximum.reduceat(lumen[in_order], first))

    def law(blood: float) -> float:
        carried = np.maximum(np.asarray(blood, dtype=float), _LEAST_BLOOD)
        if carried < flows[0]:
            of_table = widest[0] * (carried / flows[0]) ** _LUMEN_BELOW_THE_TABLE
        else:
            of_table = np.interp(carried, flows, widest)
        return float(np.maximum(of_table, least_lumen))

    return law


def _kept(parent: np.ndarray, wide_enough: np.ndarray) -> np.ndarray:
    """Which rows of a node table are kept (bool per row): a root, and a row that is
    ``wide_enough`` and whose parent is kept. The rows are gone through from the roots
    outward, whatever order they stand in."""
    kept = (parent < 0) | wide_enough
    level = _levels(parent)
    outward = np.argsort(level, kind="stable")
    deepest = int(level.max()) if len(level) else 0
    ends = np.searchsorted(level[outward], np.arange(1, deepest + 2))
    for begin, end in zip(ends[:-1], ends[1:]):
        rows = outward[begin:end]
        kept[rows] &= kept[parent[rows]]
    return kept


def _stems(
    tree: dict[str, np.ndarray],
    kept: np.ndarray,
    thin: np.ndarray,
    factors: dict[int, float],
    laws: dict[int, Callable[[float], float]],
    p: dict[str, Any],
) -> tuple[dict[str, list[Any]], int]:
    """The rows of the stems of a node table, in the order in which they are laid,
    and the number of stems.

    ``kept`` says which rows of the node table are kept and ``thin`` which are not
    because they are too thin, ``factors`` gives the calibre factor of each vessel type
    and ``laws`` its law of lumen against flow in an eye of average calibre (um for mm^2
    of tissue). A stem begins with every row that is too thin and whose parent is kept,
    in the order of the rows, and is walked branch by branch: the first child of a row
    of the node table first, and its whole branch before the next child. A row of a
    stem names its parent by the number that it has in the drawn table, in which the
    kept rows stand first.
    """
    x, y, parent, flow = tree["x"], tree["y"], tree["parent"], tree["flow"]
    vtype, site, radius = tree["vtype"], tree["site"], tree["radius"]
    count = len(parent)
    has_parent = parent >= 0
    # the children of every row, in the order of the node table
    by_parent = np.argsort(parent, kind="stable")
    by_parent = by_parent[parent[by_parent] >= 0]
    first = np.searchsorted(parent[by_parent], np.arange(count), side="left")
    last = np.searchsorted(parent[by_parent], np.arange(count), side="right")

    kept_rows = np.flatnonzero(kept)
    drawn_row = np.full(count, -1, np.int64)
    drawn_row[kept_rows] = np.arange(len(kept_rows))
    # of every row of the drawn table so far: its radius, and whether it has a parent
    radius_of: list[float] = radius[kept_rows].tolist()
    hangs: list[bool] = has_parent[kept_rows].tolist()
    give, tip_share = float(p["stem_give"]), float(p["stem_tip_share"])
    longest, least = float(p["stem_piece"]), float(p["stem_least"])
    names = (
        "x",
        "y",
        "parent",
        "radius",
        "vtype",
        "site",
        "node",
        "segment",
        "along",
        "flow",
    )
    laid: dict[str, list[Any]] = {name: [] for name in names}

    begins = np.flatnonzero(thin & has_parent & kept[np.maximum(parent, 0)])
    for begin in begins:
        blood = float(flow[begin])
        # a branch that is still to be walked: the row of the node table whose segment
        # it runs next, the row of the drawn table on which it hangs, the blood that it
        # carries there, the blood at which it ends, and its length so far
        waiting = [(int(begin), int(drawn_row[parent[begin]]), blood, tip_share * blood, 0.0)]
        while waiting:
            row, up, carried, at_the_tip, run = waiting.pop()
            carried = min(carried, float(flow[row]))
            from_x, from_y, to_x, to_y = x[parent[row]], y[parent[row]], x[row], y[row]
            length = float(np.hypot(to_x - from_x, to_y - from_y))
            if carried <= at_the_tip or length <= 0.0:
                continue
            # the part of the segment that the stem runs before its blood is spent
            share = min(1.0, (carried - at_the_tip) / max(give * length, _LEAST_HANDED))
            if share * length < least and share < 1.0:
                continue
            pieces = max(1, int(np.ceil(share * length / longest)))
            kind = int(vtype[row])
            for piece in range(1, pieces + 1):
                along = share * piece / pieces
                left = carried - give * length * along
                lumen = 0.5e-3 * laws[kind](left) * factors[kind]
                if hangs[up]:
                    lumen = min(lumen, radius_of[up])
                at_the_node = share == 1.0 and piece == pieces
                laid["x"].append(from_x + along * (to_x - from_x))
                laid["y"].append(from_y + along * (to_y - from_y))
                laid["parent"].append(up)
                laid["radius"].append(lumen)
                laid["vtype"].append(kind)
                laid["site"].append(int(site[row]) if at_the_node else -1)
                laid["node"].append(row if at_the_node else -1)
                laid["segment"].append(row)
                laid["along"].append(run + along * length)
                laid["flow"].append(left)
                up = len(radius_of)
                radius_of.append(lumen)
                hangs.append(True)
            if share < 1.0:
                continue
            left = carried - give * length
            children = by_parent[first[row] : last[row]]
            of_children = float(flow[children].sum())
            if len(children) == 0 or of_children <= 0.0:
                continue
            # the first child is walked first: it is taken from the end of the list
            for child in children[::-1]:
                part = float(flow[child]) / of_children
                waiting.append((int(child), up, left * part, at_the_tip * part, run + length))
    return laid, len(begins)


def drawn_table(nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame:
    """Kept segments and stems: the wider vessels of the node table as they are, and
    of every thinner vessel that leaves one of them a short stem that hands its blood
    to the capillary beds and ends.

    ``nodes`` is the node table of an eye, ``layers`` its layer model and ``params``
    the parameters of the beds in force, or overrides of ``bed_params.PARAMS``. The
    rule is a function of these three and of nothing else: no field enters it and
    nothing in it is random.

    **Kept segments** (``role`` 0). The *average lumen* of a row is the lumen that its
    segment would have in an eye of average calibre: 2000 times its radius over the
    trait ``caliber`` of the eye, and for a vein also over ``vein_to_artery``; the
    product of these traits for the type of a row is its *calibre factor*. A root is
    kept. Any other row is kept when its parent is kept and its average lumen is at
    least the cut at its place: the first lumen of ``keep_um`` within the first
    distance of ``keep_radii`` from the fovea, the second beyond the second distance,
    and linear between. A kept row is the row of the node table, with its place,
    radius, type, tissue site and flow to the last bit.

    **Stems** (``role`` 1). A row that is not kept and whose parent is kept begins a
    stem at the node of its parent, with the flow that its segment has in the node
    table. The stem follows the course of the node table. Along it the blood that is
    left falls by ``stem_give`` (mm^2 of tissue per mm) and is never more than the
    flow of the row of the node table there. At a fork of the node table the blood
    that is left, and the blood at which the stem is to end, are shared among the
    children as the node table shares its flow, and each child goes on as a branch of
    the stem. A branch ends where its blood is ``stem_tip_share`` of what the stem
    began with, by the share of the branch: inside a segment if need be, or at a row
    that has no child. A branch of which less than ``stem_least`` would be drawn is
    not drawn, and the part of a segment that a stem runs is cut into rows at most
    ``stem_piece`` apart. The lumen of a row of a stem is that of the law of lumen
    against flow of the eye for the blood that is left there, and is not wider than the
    row of the stem or the kept row on which it hangs, where that row has a parent.

    **The law of lumen against flow** is read from the node table itself, one for
    arteries and one for veins, of the rows that have a parent: for every flow that
    occurs the largest average lumen of its rows, never falling with the flow, linear
    between two such flows, with the cube root of the blood below the least of them,
    and never below the capillary lumen of the eye (the trait ``lumen`` of the layer
    model) over the calibre factor. In a node table of the growth engine the lumen is
    a function of flow and type alone, so the law gives a row of a stem at most the
    lumen of the row of the node table on whose segment it lies.

    **What is not drawn.** The rows of the node table beyond the end of a stem are no
    part of the drawn table. No row is moved, and no vessel is laid where the node
    table has none.

    The rows of the result are the kept rows in the order of the node table, then the
    stems in the order of the rows with which they begin, each as it is walked: the
    first child of a row of the node table first, with its whole branch, before the
    next. The columns are those that :class:`EyePlan` asks of a rule. A kept row
    stands at its row of the node table (``node``) and on its own segment
    (``segment``), with ``along`` 0. A row of a stem names the row of the node table
    on whose segment it lies and has the mm from the foot of its stem under
    ``along``; the row with which a stem reaches the end of a segment stands at the
    node of that segment, to the last digit or two of its place, and has its number
    and its tissue site, and every other has -1 for both. ``flow`` is the flow of the
    node table for a kept row and the blood that is left for a row of a stem (mm^2 of
    tissue). ``attrs["drawn"]`` is the record of the rule: ``rule`` ("stems"),
    ``rows_of_the_node_table``, ``rows_kept``, ``stems`` (the stems that were begun,
    of which some are too short to be drawn) and ``rows_of_stems``.

    Raises ``ValueError`` for what is no node table, for a node table that does not
    carry the two calibre traits of its eye under ``attrs["anat"]["eye"]``, for a row
    with a parent whose radius is no length above 0 or whose flow is no number from 0
    up, for what is no layer model, and for parameters that
    ``bed_params.parameters`` refuses or with which the rule says nothing.
    """
    p = _stem_rules(params)
    tree, factors = _vessels(nodes, layers)
    parent = tree["parent"]
    with np.errstate(all="ignore"):
        average = _average_lumens(tree, factors)
        (inner, outer), (near, far) = p["keep_um"], p["keep_radii"]
        beyond = np.hypot(tree["x"], tree["y"]) - near
        beyond = beyond / max(far - near, _LEAST_BETWEEN_RADII)
        cut = inner + (outer - inner) * np.clip(beyond, 0.0, 1.0)
        kept = _kept(parent, average >= cut)
        laws = _lumen_laws(tree, average, factors, float(layers.traits["lumen"]))
        laid, stems = _stems(tree, kept, ~kept, factors, laws, p)
    drawn = _table_of(tree, kept, laid)
    drawn.attrs["drawn"] = {"rule": "stems", **_counted(kept, laid, stems)}
    return drawn


def _vessels(
    nodes: pd.DataFrame, layers: Layers
) -> tuple[dict[str, np.ndarray], dict[int, float]]:
    """The columns of a node table of which kept segments and stems are made, and the
    calibre factor of each vessel type of its eye; or an error for a node table, or a layer
    model, of which none can be made."""
    tree = _node_table(nodes)
    factors = _calibre_factors(nodes)
    if not isinstance(layers, Layers):
        raise ValueError(
            "The rule of kept segments and stems reads the capillary lumen of the eye "
            f"from its layer model, a layers.Layers; got {type(layers).__name__}."
        )
    parent, radius, vtype, flow = (tree[n] for n in ("parent", "radius", "vtype", "flow"))
    with np.errstate(all="ignore"):
        no_tree = ~_hangs_on_a_root(parent)
        no_vessel = ~np.isin(vtype, (ARTERY, VEIN))
        no_lumen = (parent >= 0) & ~(np.isfinite(radius) & (radius > 0.0))
        no_flow = ~(np.isfinite(flow) & (flow >= 0.0))
    for broken, rule in (
        (no_tree, "every row hangs on a root, and none on itself"),
        (no_vessel, f"a vessel is an artery ({ARTERY}) or a vein ({VEIN})"),
        (no_lumen, "the radius of a row that has a parent is a length above 0 mm"),
        (no_flow, "the flow of a row is a number from 0 up, in mm^2 of tissue supplied"),
    ):
        if broken.any():
            raise ValueError(
                f"Kept segments and stems cannot be made of this node table: {rule}. "
                f"Row {int(np.flatnonzero(broken)[0])} is the first of "
                f"{int(broken.sum())} that are otherwise."
            )
    return tree, factors


def _average_lumens(tree: dict[str, np.ndarray], factors: dict[int, float]) -> np.ndarray:
    """The average lumen of every row of a node table: the lumen (um) that its segment
    would have in an eye of average calibre, infinite for a root."""
    factor = np.where(tree["vtype"] == VEIN, factors[VEIN], factors[ARTERY])
    return np.where(tree["parent"] >= 0, 2000.0 * tree["radius"] / factor, np.inf)


def _lumen_laws(
    tree: dict[str, np.ndarray],
    average: np.ndarray,
    factors: dict[int, float],
    capillary_um: float,
) -> dict[int, Callable[[float], float]]:
    """The law of average lumen against flow of every vessel type that a node table has."""
    laws = {}
    for kind in (ARTERY, VEIN):
        of_kind = (tree["parent"] >= 0) & (tree["vtype"] == kind)
        if of_kind.any():
            laws[kind] = _lumen_law(
                tree["flow"][of_kind], average[of_kind], capillary_um / factors[kind]
            )
    return laws


def _table_of(
    tree: dict[str, np.ndarray], kept: np.ndarray, laid: dict[str, list[Any]]
) -> pd.DataFrame:
    """The drawn table of the kept rows of a node table, whose columns are ``tree``, and of
    the rows ``laid`` of its stems (:func:`_stems`)."""
    parent = tree["parent"]
    rows, of_stems = np.flatnonzero(kept), len(laid["x"])
    row_of = np.full(len(parent), -1, np.int64)
    row_of[rows] = np.arange(len(rows))
    above = np.where(parent[rows] >= 0, row_of[np.maximum(parent[rows], 0)], -1)

    def column(name: str) -> np.ndarray:
        """A column of the node table for the kept rows, and behind it that of the stems."""
        return np.r_[tree[name][rows], np.array(laid[name], dtype=tree[name].dtype)]

    return pd.DataFrame(
        {
            "x": column("x"),
            "y": column("y"),
            "parent": np.r_[above, np.array(laid["parent"], dtype=np.int64)],
            "radius": column("radius"),
            "vtype": column("vtype"),
            "site": column("site"),
            "node": np.r_[rows, np.array(laid["node"], dtype=np.int64)],
            "segment": np.r_[rows, np.array(laid["segment"], dtype=np.int64)],
            "role": np.r_[
                np.full(len(rows), _KEPT_SEGMENT, dtype=np.int64),
                np.full(of_stems, _STEM, dtype=np.int64),
            ],
            "along": np.r_[np.zeros(len(rows)), np.array(laid["along"], dtype=float)],
            "flow": column("flow"),
        }
    )


def _counted(kept: np.ndarray, laid: dict[str, list[Any]], stems: int) -> dict[str, int]:
    """The counts that every record of a drawn table has, for kept segments and stems."""
    return {
        "rows_of_the_node_table": len(kept),
        "rows_kept": int(kept.sum()),
        "stems": stems,
        "rows_of_stems": len(laid["x"]),
    }


# ----------------------------------------------------------------------------------
# the drawn vessels of a field with side trees
# ----------------------------------------------------------------------------------
def steepened(
    radius: np.ndarray,
    knee_um: float,
    powers: tuple[float, float],
    held_um: tuple[float, float],
) -> np.ndarray:
    """The radii (mm) of vessels whose lumens are drawn apart about a knee.

    A lumen d below the knee k becomes k (d / k)^p with the first of the two ``powers``,
    one from the knee on with the second, so a power above 1 makes thin vessels thinner and
    wide ones wider. Between the two lumens ``held_um`` the law holds: a vessel that it would
    make thinner than the first keeps that lumen, or its own if that is thinner still, and
    one that it would make wider than the second keeps that, or its own if that is wider
    still. The law never falls: of two vessels the one that was the wider is not the thinner
    afterwards. A radius that is no finite number stays what it is.
    """
    radius = np.asarray(radius, dtype=float)
    least, most = held_um
    with np.errstate(all="ignore"):
        lumen = 2000.0 * radius
        steep = np.where(
            lumen < knee_um,
            knee_um * (lumen / knee_um) ** powers[0],
            knee_um * (np.maximum(lumen, 1e-6) / knee_um) ** powers[1],
        )
        steep = np.maximum(steep, np.minimum(lumen, least))
        steep = np.minimum(steep, np.maximum(lumen, most))
        return np.where(np.isfinite(radius), steep / 2000.0, radius)


@dataclass(frozen=True, eq=False)
class _End:
    """The end of a drawn vessel as it is looked at from its tip: the ``rows`` of the node
    table from the tip upward, to a root or to the first that lies ``_LOOKS_UP`` along the
    vessel or more, the place of each (``course``) and its way from the tip (``way``, mm);
    the place among them of the fork at which the end begins, or of the last where there is
    none (``fork``); and whether there is one (``forks``). The rows before the fork are the
    end; the row of the fork is no part of it."""

    rows: np.ndarray
    course: np.ndarray
    way: np.ndarray
    fork: int
    forks: bool

    @property
    def long(self) -> float:
        """How long the end is from its tip to the fork, as far as it is looked at."""
        return float(self.way[self.fork])

    def heading(self, at: float, half: float) -> float:
        """The direction towards the tip ``at`` mm from it, over ``half`` to either side."""
        nearer, farther = (
            [float(np.interp(where, self.way, self.course[:, k])) for k in (0, 1)]
            for where in (at - half, at + half)
        )
        return math.atan2(nearer[1] - farther[1], nearer[0] - farther[0])


def _end_of(
    tip: int, x: np.ndarray, y: np.ndarray, parent: np.ndarray, children: np.ndarray
) -> _End:
    """The end of a drawn vessel whose tip is a row of the node table. ``children`` is the
    number of drawn children of every row."""
    rows, way, fork = [tip], [0.0], -1
    row = tip
    while way[-1] < _LOOKS_UP and parent[row] >= 0:
        up = int(parent[row])
        way.append(way[-1] + math.hypot(x[row] - x[up], y[row] - y[up]))
        rows.append(up)
        if children[up] > 1 and fork < 0:
            fork = len(rows) - 1
        row = up
    number = np.array(rows)
    return _End(
        rows=number,
        course=np.column_stack([x[number], y[number]]),
        way=np.array(way),
        fork=fork if fork >= 0 else len(rows) - 1,
        forks=fork >= 0,
    )


class _Axes:
    """The axes of the drawn vessels of one type as points at most ``_ALONG_AXES`` apart,
    and the row of the node table on whose segment each lies."""

    def __init__(
        self, x: np.ndarray, y: np.ndarray, parent: np.ndarray, rows: np.ndarray
    ) -> None:
        up = parent[rows]
        long = np.hypot(x[rows] - x[up], y[rows] - y[up])
        parts = np.maximum(1, np.ceil(long / _ALONG_AXES)).astype(int)
        self.row = np.repeat(rows, parts)
        first = np.repeat(np.cumsum(parts) - parts, parts)
        share = (np.arange(len(self.row)) - first) / np.repeat(parts, parts)
        up = parent[self.row]
        self.tree = cKDTree(
            np.column_stack(
                [
                    x[self.row] + share * (x[up] - x[self.row]),
                    y[self.row] + share * (y[up] - y[self.row]),
                ]
            )
        )


def _met(end: _End, others: _Axes, radius: np.ndarray, artery: bool, apart: float) -> int:
    """How many rows of an end go because it runs into a vessel of the other type: those
    from the tip on that lie nearer than ``apart`` to one, where that is a stretch of less
    than ``_MOST_OF_AN_END`` and the vessel nearest to the tip is the wider. Of two as wide
    the artery ends; of vessels as near the widest counts."""
    away, _ = others.tree.query(end.course[: end.fork])
    near = int(np.argmin(np.append(away < apart, False)))
    if near == 0 or not end.way[near] < _MOST_OF_AN_END:
        return 0
    at_the_tip = others.tree.query_ball_point(end.course[0], away[0] * (1.0 + 1e-12))
    widest = float(radius[others.row[at_the_tip]].max())
    mine = float(radius[end.rows[0]])
    return near if mine < widest or (mine == widest and artery) else 0


def _between_ways(one: float, other: float) -> float:
    """The angle between two directions, from 0 to 180 degrees."""
    return math.degrees(abs(math.remainder(one - other, 2.0 * math.pi)))


def _leaves_backwards(end: _End, most_deg: float) -> bool:
    """Whether an end leaves its vessel by more than ``most_deg`` degrees from the way on of
    that vessel: the direction of the end just beyond the fork is held against that of the
    vessel just before it. An end without a fork leaves none."""
    if not end.forks:
        return False
    begins = end.heading(max(end.long - 0.09, 0.5 * end.long), min(0.05, 0.4 * end.long))
    on = end.heading(min(end.long + 0.12, float(end.way[-1]) - 0.05), 0.08)
    return _between_ways(begins, on) > most_deg


def _turned_round(end: _End, most_deg: float) -> int:
    """How many rows of an end go because it turns round: those up to the turn. A place is
    in a turn where the direction there differs by more than ``most_deg`` degrees from the
    one ``_TURNS_WITHIN`` farther up, or from that at the beginning of the end where this is
    nearer: the vessel beyond the fork, which an end may leave at any angle, says nothing. The
    turn that is farthest from the tip counts, with what follows on it as long as the
    difference is more than half as large. An end is looked at over ``_MOST_OF_AN_END`` from
    its tip."""
    at = np.arange(0.03, min(_MOST_OF_AN_END, end.long - 0.14), 0.02)
    turn = np.array(
        [
            _between_ways(
                end.heading(one, 0.03),
                end.heading(min(one + _TURNS_WITHIN, end.long - 0.06), 0.06),
            )
            for one in at.tolist()
        ]
    )
    in_a_turn = np.flatnonzero(turn > most_deg)
    if not len(in_a_turn):
        return 0
    place = int(in_a_turn[-1])
    while place + 1 < len(at) and turn[place + 1] > 0.5 * most_deg:
        place += 1
    return min(int(np.searchsorted(end.way, at[place])), end.fork)


def _runs_beside(end: _End, own: _Axes, twin: float) -> int:
    """How many rows of an end go because it runs beside another vessel of its own type: all
    of them, where it does so nearer than ``twin`` over more than 0.25 mm and over more than
    0.45 of its length. The first ``_ABOUT_A_FORK`` from the fork at which it begins do not
    count: there it lies near the vessel that it leaves."""
    if not end.long > 0.5:
        return 0
    course, mine = end.course[: end.fork], end.rows[: end.fork]
    near = own.tree.query_ball_point(course, twin)
    place = np.repeat(np.arange(len(course)), [len(found) for found in near])
    other = ~np.isin(own.row[np.concatenate(near).astype(np.int64)], mine)
    beside = np.bincount(place[other], minlength=len(course)) > 0
    beside &= np.hypot(*(course - end.course[end.fork]).T) > _ABOUT_A_FORK
    along = float((np.diff(end.way)[: end.fork] * beside).sum())
    enough = max(0.25, 0.45 * max(end.long - _ABOUT_A_FORK, 0.1))
    return end.fork if along > enough else 0


def shortened(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    radius: np.ndarray,
    vtype: np.ndarray,
    kept: np.ndarray,
    apart: float,
    turn_deg: float,
    leave_deg: float,
    twin: float,
) -> tuple[np.ndarray, dict[str, int]]:
    """Which kept rows of a node table stay when some ends of its vessels go, and how many
    ends went for each of three reasons.

    The columns are those of the node table (mm; ``parent`` -1 for a root) and ``kept`` says
    of every row whether it is kept, a row only with its parent. An end is a vessel from its
    tip, a kept row without a kept child, up to the first fork of the kept vessels. A part
    of it from the tip on goes, or all of it,

    - ``met``: where it runs into a wider vessel of the other type (nearer than ``apart``
      mm, axis to axis, at its tip);
    - ``turned``: where it turns round (by more than ``turn_deg`` degrees within about 0.3
      mm of its own course), and whole where it leaves its vessel backwards (by more than
      ``leave_deg`` degrees from the way on of that vessel);
    - ``beside``: where it runs beside another vessel of its own type (nearer than ``twin``
      mm over a good part of its length).

    With 0 in the place of one of the four numbers no end goes for that reason. Of the
    first two the longer part goes. An end of which less than 0.25 mm would stay goes whole,
    and one shorter than 0.12 mm has no course that could turn. At what angle an end leaves
    its vessel is no turn: a branch may leave square to it.
    All ends are looked at with the vessels as they stand, and then those go that have to;
    that is done again, eight times at the most, until none has to, since what stays has new
    ends. So nothing depends on the order of the rows: every rule reads places, lengths and
    radii, and a tie between two types is an artery's to lose.
    """
    kept = np.array(kept, dtype=bool)
    counts = {"met": 0, "turned": 0, "beside": 0}
    for _ in range(_ROUNDS_OF_ENDS):
        rows = np.flatnonzero(kept & (parent >= 0))
        children = np.bincount(parent[rows], minlength=len(parent))
        axes = {
            kind: _Axes(x, y, parent, rows[vtype[rows] == kind]) for kind in (ARTERY, VEIN)
        }
        goes: list[np.ndarray] = []
        for tip in rows[children[rows] == 0].tolist():
            end, kind = _end_of(tip, x, y, parent, children), int(vtype[tip])
            went, why = 0, ""
            if apart > 0.0:
                went, why = (
                    _met(end, axes[ARTERY + VEIN - kind], radius, kind == ARTERY, apart),
                    "met",
                )
            if end.long > 0.12 and end.way[-1] > 0.45:
                turned = _turned_round(end, turn_deg) if turn_deg > 0.0 else 0
                if leave_deg > 0.0 and _leaves_backwards(end, leave_deg):
                    turned = end.fork
                went, why = (turned, "turned") if turned > went else (went, why)
            if twin > 0.0 and _runs_beside(end, axes[kind], twin):
                went, why = end.fork, "beside"
            if not went:
                continue
            if end.forks and end.long - end.way[went] < _STUMP:
                went = end.fork
            goes.append(end.rows[:went])
            counts[why] += 1
        if not goes:
            break
        kept[np.concatenate(goes)] = False
    return kept, counts


def without_steps(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    radius: np.ndarray,
    kept: np.ndarray,
    gone: np.ndarray,
    um_per_mm: float,
) -> np.ndarray:
    """The radii (mm) of the rows of a node table, those of its kept vessels without a step
    where a branch was taken away.

    A vessel of the node table is narrower beyond a branch by what it gave to it. Where that
    branch is not drawn, because it is among the rows that are ``gone``, nothing leaves the
    vessel, and it keeps the lumen that it had: the widest kept row that goes on from there
    (of two as wide the one that lies farther to positive x, and then to positive y) begins
    with it and thins by ``um_per_mm`` at the most until it has the lumen of its row. Where
    a kept branch leaves it on the way it is narrower beyond that by the same share as its
    row is. Every other row, and one that hangs on a root, keeps its radius, and no row is
    made wider than the one before it. With ``um_per_mm`` 0 every row keeps its radius.
    """
    out = np.array(radius, dtype=float)
    if not um_per_mm > 0.0:
        return out
    lost = np.zeros(len(x), dtype=bool)
    lost[parent[gone & (parent >= 0)]] = True
    rows = np.flatnonzero(kept & (parent >= 0))
    rows = rows[parent[parent[rows]] >= 0]
    # of the rows that hang on one the widest, and level after level from the roots outward
    rows = rows[np.lexsort((-y[rows], -x[rows], -radius[rows], parent[rows]))]
    rows = rows[np.append(True, np.diff(parent[rows]) != 0)[: len(rows)]]
    level = _levels(parent)[rows]
    rows, level = rows[np.argsort(level, kind="stable")], np.sort(level)
    for some in np.split(rows, np.flatnonzero(np.diff(level)) + 1):
        up = parent[some]
        begins = np.where(lost[up], out[up], radius[some] * (out[up] / radius[up]))
        thins = 0.5e-3 * um_per_mm * np.hypot(x[some] - x[up], y[some] - y[up])
        out[some] = np.maximum(radius[some], begins - thins)
    return out


def tapered(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    radius: np.ndarray,
    kept: np.ndarray,
    end_um: float,
    um_per_mm: float,
) -> np.ndarray:
    """The radii (mm) of the rows of a node table, those of its kept vessels held to thin
    towards their ends: a kept row that has a parent has at most the lumen ``end_um`` and
    ``um_per_mm`` more for every mm of the longest way from its node along the kept vessels
    to an end. A row that is not kept and a root keep their radii."""
    beyond, level = np.zeros(len(x)), _levels(parent)
    has_parent = parent >= 0
    up = np.maximum(parent, 0)
    long = np.hypot(x - x[up], y - y[up])
    # from the farthest level inward, all rows of a level at one time
    inward = np.argsort(-level, kind="stable")
    rows = inward[(kept & has_parent)[inward]]
    for some in np.split(rows, np.flatnonzero(np.diff(level[rows])) + 1):
        np.maximum.at(beyond, parent[some], beyond[some] + long[some])
    held = np.minimum(radius, 0.5e-3 * (end_um + um_per_mm * beyond))
    return np.where(kept & has_parent, held, radius)


def _outside_the_zone(x: np.ndarray, y: np.ndarray, layers: Layers) -> np.ndarray:
    """How far (mm) places lie outside the smooth contour of the avascular zone, on the line
    from the fovea: below 0 inside it. An eye without that contour has none about the fovea,
    and its places lie as far outside as they lie from the fovea."""
    contour = np.nan_to_num(layers.zone_radius(np.arctan2(y, x)), nan=0.0)
    return np.hypot(x, y) - contour


class Meander:
    """The map by which the drawn vessels of an eye with side trees leave the places that they
    have in the node table: a smooth map of the plane of the eye, the same for every vessel and
    every field. A place is turned about the fovea first, then about the eddies one after the
    other, and what comes of that is displaced.

    **The turn** takes vessels away from the horizontal, along which the vessels of the engine
    run more often than those of pictures. A place at the angle a from the horizontal through
    the fovea comes to a + ``away`` sin 2a (radians), at the distance from the fovea that it
    had: what lies on the horizontal, and straight above or below the fovea, stays, and what
    lies between comes nearer to the vertical. The turn is whole out to the first of the two
    distances ``away_mm``, and fades to none at the second by 1 - 3 t^2 + 2 t^3, t being the
    share of the way between them. The avascular zone and the nerve head are not turned with
    the vessels. With ``away`` 0 nothing is turned.

    **The eddies** turn the vessels about places of the tissue, about some to the left and
    about others to the right, so that they run round the fovea as well as towards it, where
    those of the engine run towards it. This is a device of the drawing: it was chosen because
    published pictures have larger vessels that run round the fovea as often as towards it. It
    is no finding about how vessels grow. An eddy lies in every cell of a triangular lattice
    whose spacing is ``eddy_every`` (mm), up to 0.3 of that from the place of its cell, as far
    as ``eddy_within`` (mm) from the fovea. A place at the distance r from the middle of an
    eddy keeps that distance and is turned about the middle by the turn of the eddy times
    exp(-r^2 / (2 w^2)), w being its width: by all of it at the middle, by 0.61 of it one
    width away and by 0.011 of it three widths away. The turns are normal numbers of the
    standard deviation ``eddy`` (radians), and a width is ``eddy_mm`` (mm) times a factor whose
    logarithm is one of the standard deviation 0.2; each is held within two of its standard
    deviations. So that the avascular zone and the nerve head stay where they are, an eddy is
    no wider than a third of the way from its middle to the nearer of the two (to the zone on
    the line from the fovea), one that would be narrower than 0.12 mm is none, and none lies in
    either. What lies at their edges is moved by what is left of the turns there, by the more the
    more eddies lie about one place (``docs/model.md``, 12.6, has how far in eleven eyes). With
    ``eddy`` 0 there are none.

    **The displacement** makes the vessels wind. A place is displaced along x by one smooth
    noise of the tissue and along y by another (``tissue.noise``), each of ``um`` in the root
    mean square and of waves between the two ``lengths`` (mm). Towards the avascular zone and
    the nerve head it fades to nothing: with t the distance of a place from the nearer of the
    two over ``fade`` (mm), held between 0 and 1, a place takes the share 3 t^2 - 2 t^3 of it.
    The zone is the smooth contour of the ``layers`` (``Layers.zone_radius``), or the fovea in
    an eye that has none, and the nerve head the circle of ``disc_radius`` about ``disc`` (mm).
    ``key`` is the key of the eye. With ``um`` 0 nothing is displaced. Without a displacement
    and without eddies neither the zone nor the nerve head is read.

    The two noises are the component 7 of the streams ``warp_x`` and ``warp_y``. The waviness
    of the tissue (:meth:`EyePlan.warp`), which displaces the vessels that are not drawn, is
    made of the same streams without a component. Nothing else reads them. The middle, the turn
    and the width of an eddy are four hashes of its cell in the stream ``eddy``, which nothing
    else reads.

    **Whether vessels come to cross.** Where the map is one-to-one, two lines that do not
    cross have images that do not, and two that cross have images that cross as often. The turn
    is one-to-one for every ``away`` below 0.5, in every eye, since on a circle about the fovea
    the order of the places stays; one of 0.5 and more is refused. An eddy is one-to-one
    whatever its turn and its width, and keeps every area: it turns each circle about its middle
    as a whole. The displacement is one-to-one as long as it changes by less than 1 mm from a
    place to any other 1 mm away (:meth:`change`). That is a matter of the numbers and of the
    waves that an eye has: the change goes with ``um`` over the lengths. The greatest change over
    a square of 16 mm was 2.5 to 4.6 times the root mean square of that of one noise for 400
    keys, and with a root mean square above 0.43 the map folded for each of these keys. Numbers
    with which it is above 0.45 are refused (:func:`side_tree_numbers`), and with others it
    depends on the eye: its plan (:class:`EyePlan`) refuses an eye in which the displacement
    changes by 1 or more at a node of its vessels where a field can lie.

    What the map does to lines it does to the drawn vessels but for one thing: their pieces
    are straight between two displaced nodes, and where two nodes lie far apart a straight
    piece lies a little beside the image of the segment that it stands for. Vessels that lie
    nearer to each other than that can change sides, so that an artery and a vein come to
    cross, or cease to, where the one ends at the axis of the other. ``docs/model.md``, 12.6,
    has how often that was found in eleven eyes. The more the eddies shear the tissue the more
    often it is, and so it is with the turn about the fovea, which shears the ring in which it
    fades, by the more the narrower that is. Numbers with which either, or the two together,
    would shear the tissue by more than 2 mm a mm in the root mean square are refused
    (:func:`side_tree_numbers`).
    """

    def __init__(
        self,
        key: np.uint64,
        um: float,
        lengths: tuple[float, float],
        fade: float,
        layers: Layers,
        disc: tuple[float, float],
        disc_radius: float,
        away: float = 0.0,
        away_mm: tuple[float, float] = (0.0, math.inf),
        eddy: float = 0.0,
        eddy_mm: float = 1.0,
        eddy_every: float = 1.0,
        eddy_within: float = 0.0,
    ) -> None:
        self.um, self.lengths, self.fade = float(um), lengths, float(fade)
        self.away, self.away_mm = float(away), away_mm
        self._layers = layers
        self._disc_x, self._disc_y = float(disc[0]), float(disc[1])
        self._disc_radius = float(disc_radius)
        self._noises = tuple(
            tissue.waves(key, tissue.STREAMS[stream], lengths, component=_MEANDER)
            for stream in ("warp_x", "warp_y")
        )
        # one eddy a row: x and y of its middle (mm), its turn (radians, to the left above 0)
        # and its width (mm)
        self.eddies = np.zeros((0, 4))
        if eddy:
            self.eddies = self._drawn_eddies(key, eddy, eddy_mm, eddy_every, eddy_within)
        self.eddies.setflags(write=False)

    def _drawn_eddies(
        self, key: np.uint64, turn: float, width: float, every: float, within: float
    ) -> np.ndarray:
        """The eddies of the tissue in the order of their cells, as ``eddies`` has them."""
        stream = tissue.STREAMS["eddy"]
        box = (-within, within, -within, within)
        at, i, j = tissue.lattice(key, stream, every, box, _EDDY_JITTER)
        of_turn, of_width = (
            np.clip(tissue.hash_normal(key, stream, i, j, draw), -_EDDY_MOST, _EDDY_MOST)
            for draw in (_EDDY_TURNS, _EDDY_IS_WIDE)
        )
        room, _ = self._room(at[:, 0], at[:, 1], math.inf)
        wide = width * np.exp(_EDDY_UNEVEN * of_width)
        wide = np.minimum(wide, room / _EDDY_FROM_WHAT_STAYS)
        there = (np.hypot(at[:, 0], at[:, 1]) <= within) & (wide > _EDDY_LEAST)
        return np.column_stack([at, turn * of_turn, wide])[there]

    def _room(
        self, x: np.ndarray, y: np.ndarray, reach: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """How far (mm) places lie from the nearer of the avascular zone and the nerve head,
        and whether that is the zone. The layer model, which takes its time, is not asked for a
        place so far from the fovea that the zone lies farther than ``reach`` from it."""
        room = np.hypot(x - self._disc_x, y - self._disc_y) - self._disc_radius
        of_zone = np.zeros(len(x), dtype=bool)
        near = np.flatnonzero(np.hypot(x, y) < BEYOND_EVERY_ZONE + reach)
        outside = _outside_the_zone(x[near], y[near], self._layers)
        of_zone[near] = outside < room[near]
        room[near] = np.minimum(outside, room[near])
        return room, of_zone

    def turned(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Where the places ``x``, ``y`` (mm, arrays) come to lie by the turn about the fovea
        alone."""
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        if not self.away:
            return x.copy(), y.copy()
        whole, none = self.away_mm
        far, angle = np.hypot(x, y), np.arctan2(y, x)
        t = np.clip((far - whole) / (none - whole), 0.0, 1.0)
        angle = angle + self.away * (1.0 - t * t * (3.0 - 2.0 * t)) * np.sin(2.0 * angle)
        return far * np.cos(angle), far * np.sin(angle)

    def eddied(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Where the places ``x``, ``y`` (mm, one-dimensional arrays) come to lie by the turn
        about the fovea and by the eddies, before they are displaced."""
        x, y = self.turned(x, y)
        for at_x, at_y, turn, width in self.eddies.tolist():
            from_x, from_y = x - at_x, y - at_y
            off = (from_x * from_x + from_y * from_y) / (2.0 * width * width)
            near = np.flatnonzero(off < _EDDY_ENDS)
            by = turn * np.exp(-off[near])
            along, across = np.cos(by), np.sin(by)
            from_x, from_y = from_x[near], from_y[near]
            x[near] = at_x + along * from_x - across * from_y
            y[near] = at_y + across * from_x + along * from_y
        return x, y

    def moved(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Where the places ``x``, ``y`` (mm, one-dimensional arrays) come to lie."""
        x, y = self.eddied(x, y)
        if not self.um:
            return x, y
        xy = np.column_stack([x, y])
        along_x, along_y = (tissue.noise(xy, waves) for waves in self._noises)
        room, _ = self._room(x, y, self.fade)
        t = np.clip(room / self.fade, 0.0, 1.0)
        much = 1e-3 * self.um * t * t * (3.0 - 2.0 * t)
        return x + much * along_x, y + much * along_y

    def change(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """How much the displacement changes at the places to which the turns bring ``x`` and
        ``y`` (mm, one-dimensional arrays), in mm a mm over a small step in the direction in
        which it changes most: the greatest singular value of its derivative. The wobble of the
        contour of the zone is left out of the direction in which the displacement fades there.
        The turns are no part of it: that about the fovea and that of every eddy are one-to-one
        by themselves."""
        x, y = self.eddied(x, y)
        if not self.um:
            return np.zeros(len(x))
        room, of_zone = self._room(x, y, self.fade)
        t = np.clip(room / self.fade, 0.0, 1.0)
        share = t * t * (3.0 - 2.0 * t)
        from_x = np.where(of_zone, x, x - self._disc_x)
        from_y = np.where(of_zone, y, y - self._disc_y)
        steep = 6.0 * t * (1.0 - t) / self.fade / np.maximum(np.hypot(from_x, from_y), 1e-12)
        fades = steep * from_x, steep * from_y
        by = []
        for vectors, phase in self._noises:
            size = 1e-3 * self.um * math.sqrt(2.0 / len(phase))
            value, slope_x, slope_y = (np.zeros(len(x)) for _ in range(3))
            for (per_x, per_y), shift in zip(vectors.tolist(), phase.tolist()):
                at = x * per_x + y * per_y + shift
                falls = np.sin(at)
                value += np.cos(at)
                slope_x -= per_x * falls
                slope_y -= per_y * falls
            by.append(size * (share * slope_x + fades[0] * value))
            by.append(size * (share * slope_y + fades[1] * value))
        xx, xy, yx, yy = by
        return 0.5 * (np.hypot(xx + yy, yx - xy) + np.hypot(xx - yy, xy + yx))


def _meander(nodes: pd.DataFrame, layers: Layers, p: dict[str, Any]) -> Meander:
    """The meander of the drawn vessels of the eye of a node table, with the numbers of the
    parameters of the beds; or an error for a table that does not say where the nerve head
    of its eye lies, which one of 0 um and without eddies does not need."""
    um, eddy = p["side_tree_meander_um"], p["side_tree_eddy"]
    try:
        anat = nodes.attrs["anat"]
        disc_x, disc_y = (float(value) for value in np.asarray(anat["disc"]).ravel()[:2])
        disc_radius = float(anat["disc_radius"])
    except (KeyError, IndexError, TypeError, ValueError):
        disc_x = disc_y = disc_radius = math.nan
    known = math.isfinite(disc_x) and math.isfinite(disc_y) and disc_radius >= 0.0
    if (um or eddy) and not known:
        raise ValueError(
            "A node table carries the nerve head of its eye in attrs['anat'] (disc and "
            "disc_radius), as geometry.vessel_nodes and network.load_network give them: "
            "the drawn vessels of a field with side trees wind and are turned about places of "
            "the tissue, and there they stay where they are. This table has none."
        )
    return Meander(
        tissue.seed_key(layers.seed),
        um,
        p["side_tree_meander_lengths"],
        p["side_tree_meander_fade"],
        layers,
        (disc_x, disc_y),
        disc_radius,
        p["side_tree_away"],
        p["side_tree_away_mm"],
        eddy,
        p["side_tree_eddy_mm"],
        p["side_tree_eddy_every"],
        p["side_tree_eddy_within"],
    )


def _one_to_one(
    meander: Meander, x: np.ndarray, y: np.ndarray, state: dict[str, Any]
) -> None:
    """Refuse a meander with which the drawn vessels of the eye of a growth state could come
    to cross where a field can lie: one whose displacement changes by 1 mm a mm or more at a
    row of the node table (``x``, ``y``) on the finely meshed part of the retina."""
    axis_x, axis_y = (float(value) for value in state["params"]["fine_axes"])
    some = np.flatnonzero((x / axis_x) ** 2 + (y / axis_y) ** 2 <= 1.0)
    change = meander.change(x[some], y[some])
    steepest = int(np.argmax(change)) if len(change) else 0
    if len(change) and not change[steepest] < _ONE_TO_ONE:
        raise ValueError(
            f"Parameter 'side_tree_meander_um' of the capillary beds is {meander.um}, "
            "and with it the drawn vessels of this eye could come to cross: at "
            f"({x[some][steepest]:.3f}, {y[some][steepest]:.3f}) mm the displacement "
            f"changes by {change[steepest]:.3f} mm a mm, and the map of the tissue is "
            f"one-to-one only where it changes by less than {_ONE_TO_ONE:g}."
        )


def _crossing_rows(place: np.ndarray, parent: np.ndarray, vtype: np.ndarray) -> np.ndarray:
    """The pairs of rows (n x 2, the smaller number first) of trees that lie at ``place``
    whose segments cross: rows of one type that share no node."""
    rows = np.flatnonzero(parent >= 0)
    if len(rows) < 2:
        return np.zeros((0, 2), np.int64)
    begin, end = place[parent[rows]], place[rows]
    reach = float(np.hypot(*(end - begin).T).max()) + 1e-9
    pairs = cKDTree((begin + end) / 2.0).query_pairs(reach, output_type="ndarray")
    one, other = np.sort(pairs.astype(np.int64), axis=1).T
    a, b = rows[one], rows[other]
    apart = (parent[a] != b) & (parent[b] != a) & (parent[a] != parent[b])
    apart &= vtype[a] == vtype[b]
    one, other = one[apart], other[apart]

    def side(from_: np.ndarray, to: np.ndarray, of: np.ndarray) -> np.ndarray:
        u, v = to - from_, of - from_
        return np.sign(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])

    cross = side(begin[one], end[one], begin[other]) * side(begin[one], end[one], end[other])
    back = side(begin[other], end[other], begin[one])
    back *= side(begin[other], end[other], end[one])
    hit = (cross < 0) & (back < 0)
    return np.column_stack([rows[one[hit]], rows[other[hit]]])


def ironed(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    radius: np.ndarray,
    vtype: np.ndarray,
    stays: np.ndarray,
    bend: float,
    widest: float,
    outside: Callable[[np.ndarray, np.ndarray], np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    """The places (mm) of the rows of a node table when the courses of its vessels are ironed:
    where the balance of an elastic rod and of the tissue that holds it brings them.

    A vessel of the growth engine turns from edge to edge of a mesh of tissue sites, and a thin
    one keeps these corners. Here every vessel is a rod, which the tissue holds at the places
    ``x``, ``y``, as firmly for every mm of it. At a row where its lumen is at most ``widest``
    (um) its bending length L is ``bend`` (mm). A wider vessel, whose course the growth engine
    has pulled straighter already, bends freely, L being 0, but where it goes to and fro as on
    a stair or turns round a corner: with s the degrees by which it turns at a row, at the row
    before it and at the one beyond it, added, L is there the share of ``bend`` that s has gone
    from 60 to 110 degrees. With h the half of the length of the segments that meet at a row, t
    the direction of the segment to a row from the row before it (its difference over its
    length) and l the mean length of the two segments at a row, the places make the least of

        sum over rows of h |place - (x, y)|^2 + sum over rows of L^4 |t beyond - t|^2 / l

    where the segment beyond a row is that to its *main child*, the widest of its children, and
    of those alike in width the one that goes on the straightest; the lumen at a row is that of
    the wider of the two. So a course is smooth on the main way through a fork, a side branch
    hangs on it by a hinge and turns freely where it leaves, and a zigzag of the wavelength w
    keeps the share 1 / (1 + (2 pi L / w)^4) of its height.

    A row of ``stays`` keeps its place. ``outside`` says how far (mm) places lie outside the
    avascular zone. Where the balance makes two vessels of one type cross that do not cross at
    the places ``x``, ``y``, or brings a row into the zone that lies outside it there, the rows
    of the segments that cross, or that row, fall back to their places, and those next to them
    in the tree half the way; in every round of it so do their neighbours one row farther, and
    if that does not do it after 40 rounds none is ironed. With ``bend`` 0 nothing moves.
    """
    if not bend > 0.0 or not (parent >= 0).any():
        return x, y
    # the rows in the order of their places, so that no last digit hangs on that of the table
    order = np.lexsort((vtype, y, x))
    now = np.empty_like(order)
    now[order] = np.arange(len(order))
    up = np.where(parent[order] >= 0, now[parent[order]], -1)
    kind, from_ = vtype[order], np.column_stack([x[order], y[order]])
    way = _balanced(from_, up, radius[order], stays[order], bend, widest) - from_
    were = {tuple(pair) for pair in _crossing_rows(from_, up, kind).tolist()}
    was_outside = outside(*from_.T) >= 0.0
    share = np.ones(len(order))
    for more in range(_ROUNDS_BACK + 1):
        place = from_ + share[:, None] * way
        wrong = (outside(*place.T) < 0.0) & was_outside
        for one, other in _crossing_rows(place, up, kind).tolist():
            if (one, other) not in were:
                wrong[[one, other, up[one], up[other]]] = True
        if not wrong.any():
            return place[now, 0], place[now, 1]
        for _ in range(more):
            wrong = _with_neighbours(wrong, up)
        share[wrong] = 0.0
        half = _with_neighbours(wrong, up)
        share[half] = np.minimum(share[half], 0.5)
    return x, y


def _balanced(
    from_: np.ndarray,
    parent: np.ndarray,
    radius: np.ndarray,
    stays: np.ndarray,
    bend: float,
    widest: float,
) -> np.ndarray:
    """The places (n x 2, mm) at which the sum of :func:`ironed` is the least, of rows that lie
    at ``from_`` and of which those of ``stays`` stay there."""
    n, has = len(parent), np.flatnonzero(parent >= 0)
    length = np.zeros(n)
    length[has] = np.hypot(*(from_[has] - from_[parent[has]]).T)
    length = np.maximum(length, _SHORTEST_PIECE)
    held = np.zeros(n)
    np.add.at(held, has, length[has] / 2.0)
    np.add.at(held, parent[has], length[has] / 2.0)
    held = np.where(held > 0.0, held, 1.0)
    along = np.zeros((n, 2))
    along[has] = (from_[has] - from_[parent[has]]) / length[has, None]
    turns_back = -(along[has] * along[parent[has]]).sum(axis=1)
    by_width = has[np.lexsort((has, turns_back, -radius[has], parent[has]))]
    first = np.r_[True, parent[by_width][1:] != parent[by_width][:-1]]
    main = np.full(n, -1, np.int64)
    main[parent[by_width[first]]] = by_width[first]
    at = np.flatnonzero((parent >= 0) & (main >= 0))
    thin = 2e3 * np.maximum(radius[at], radius[main[at]]) <= widest
    turns, way, on = np.zeros(n), along[at], along[main[at]]
    aside, ahead = way[:, 0] * on[:, 1] - way[:, 1] * on[:, 0], (way * on).sum(axis=1)
    turns[at] = np.degrees(np.abs(np.arctan2(aside, ahead)))
    of_three = turns[at] + turns[main[at]]
    of_three += np.where(main[parent[at]] == at, turns[parent[at]], 0.0)
    sharp = np.clip((of_three - _SHARP_FROM) / (_SHARP_WHOLE - _SHARP_FROM), 0.0, 1.0)
    share = np.where(thin, 1.0, sharp)
    at, share = at[share > 0.0], share[share > 0.0]
    before, beyond = 1.0 / length[at], 1.0 / length[main[at]]
    of = np.arange(len(at))
    turn = sparse.coo_matrix(
        (
            np.r_[before, -before - beyond, beyond],
            (np.r_[of, of, of], np.r_[parent[at], at, main[at]]),
        ),
        shape=(len(at), n),
    ).tocsr()
    stiff = (bend * share) ** 4 * 2.0 / (length[at] + length[main[at]])
    pull = (sparse.diags(held) + turn.T @ sparse.diags(stiff) @ turn).tocsr()
    # a row at which no such segment begins or ends keeps its place to the last bit
    bends = np.zeros(n, dtype=bool)
    bends[np.r_[parent[at], at, main[at]]] = True
    stays = stays | ~bends
    free = np.flatnonzero(~stays)
    of_the_free = pull[free]
    towards = held[free, None] * from_[free] - of_the_free[:, stays] @ from_[stays]
    place = from_.copy()
    if len(free):
        place[free] = splu(of_the_free[:, free].tocsc()).solve(towards)
    return place


def _with_neighbours(some: np.ndarray, parent: np.ndarray) -> np.ndarray:
    """``some`` of the rows of a table, a flag for each, and those next to them in their
    tree."""
    has = parent >= 0
    more = some.copy()
    more[parent[some & has]] = True
    more[has] |= some[parent[has]]
    return more


def _laid(
    meander: Meander, tree: dict[str, np.ndarray], layers: Layers, p: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray]:
    """The places of the rows of a node table in a field with side trees: where the ``meander``
    moves them, and from there where the vessels lie when they are ironed. The roots
    and what lies on the nerve head stay."""
    x, y = meander.moved(tree["x"], tree["y"])
    stays = tree["parent"] < 0
    if math.isfinite(meander._disc_x):
        from_the_disc = np.hypot(x - meander._disc_x, y - meander._disc_y)
        stays = stays | (from_the_disc <= meander._disc_radius)

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        far = np.hypot(x, y)
        near = far < BEYOND_EVERY_ZONE
        far[near] = _outside_the_zone(x[near], y[near], layers)
        return far

    return ironed(
        x,
        y,
        tree["parent"],
        tree["radius"],
        tree["vtype"],
        stays,
        p["side_tree_course_mm"],
        p["side_tree_course_um"],
        outside,
    )


def narrowed(
    parent: np.ndarray, radius: np.ndarray, kept: np.ndarray, most: np.ndarray
) -> np.ndarray:
    """The radii (mm) of the rows of a node table, those of its kept vessels held below a
    bound that every row has: a kept row that has a parent has at most the radius ``most``
    (mm) of its row, and it is no wider than the row before it where that has a parent. So a
    vessel that has become thin at one place does not become wide again beyond it. A row that
    is not kept and a root keep their radii. ``kept`` has a row only with its parent."""
    of_vessel = kept & (parent >= 0)
    held = np.where(of_vessel, np.minimum(radius, most), radius)
    level = _levels(parent)
    outward = np.argsort(level, kind="stable")
    rows = outward[of_vessel[outward]]
    # from the roots outward, all rows of a level at one time
    for some in np.split(rows, np.flatnonzero(np.diff(level[rows])) + 1):
        up = parent[some]
        held[some] = np.where(parent[up] < 0, held[some], np.minimum(held[some], held[up]))
    return held


def _most_near_the_zone(
    tree: dict[str, np.ndarray],
    factors: dict[int, float],
    layers: Layers,
    at_um: float,
    um_per_mm: float,
) -> np.ndarray:
    """The greatest radius (mm) that a drawn vessel may have at the place of every row of a
    node table: an average lumen of ``at_um`` at the smooth contour of the avascular zone and
    ``um_per_mm`` more for every mm outside it. A row that is thinner wherever the contour
    lies has no bound (infinite), and the layer model is not asked for it."""
    x, y, radius = tree["x"], tree["y"], tree["radius"]
    factor = np.where(tree["vtype"] == VEIN, factors[VEIN], factors[ARTERY])
    from_fovea = np.hypot(x, y)
    nearest = np.maximum(from_fovea - BEYOND_EVERY_ZONE, 0.0)
    read = np.flatnonzero(radius > 0.5e-3 * (at_um + um_per_mm * nearest) * factor)
    outside = np.maximum(_outside_the_zone(x[read], y[read], layers), 0.0)
    most = np.full(len(x), np.inf)
    most[read] = 0.5e-3 * (at_um + um_per_mm * outside) * factor[read]
    return most


def _eased(
    laid: dict[str, list[Any]],
    tree: dict[str, np.ndarray],
    kept: np.ndarray,
    um_per_mm: float,
) -> int:
    """Let the main stem at the end of every kept vessel begin with the lumen of that end
    and thin by ``um_per_mm`` until it has the lumen of its blood; how many rows of stems
    became wider. ``laid`` are the rows of the stems as :func:`_stems` lays them, whose radii
    are changed, and ``tree`` the columns of the node table with the radii that are drawn.

    The main stem goes from row to row by the widest that hangs there (of two as wide the
    one that lies farther to positive x, and then to positive y).
    """
    x, y, parent, radius = tree["x"], tree["y"], tree["parent"], tree["radius"]
    rows = np.flatnonzero(kept)
    row_of = np.full(len(parent), -1, np.int64)
    row_of[rows] = np.arange(len(rows))
    up = parent[rows]
    goes_on = np.bincount(up[up >= 0], minlength=len(parent)) > 0
    hangs: dict[int, list[int]] = {}
    for number, above in enumerate(laid["parent"]):
        hangs.setdefault(int(above), []).append(number)
    wider = 0
    for end in rows[(up >= 0) & ~goes_on[rows]].tolist():
        node, from_x, from_y = int(row_of[end]), float(x[end]), float(y[end])
        begins, gone = float(radius[end]), 0.0
        while node in hangs:
            one = max(
                hangs[node], key=lambda k: (laid["radius"][k], laid["x"][k], laid["y"][k])
            )
            gone += float(np.hypot(laid["x"][one] - from_x, laid["y"][one] - from_y))
            held = begins - 0.5e-3 * um_per_mm * gone
            if held <= laid["radius"][one]:
                break
            laid["radius"][one] = held
            wider += 1
            node, from_x, from_y = len(rows) + one, laid["x"][one], laid["y"][one]
    return wider


def _usual_change(um: float, lengths: tuple[float, float], fade: float) -> float:
    """How much the displacement of a :class:`Meander` with these numbers changes from place
    to place (mm a mm), root mean square: that of one noise, whose waves lie between two
    lengths evenly in their logarithm, and what the fading adds where it is steepest."""
    shortest, longest = lengths
    spread = 2.0 * (math.log(longest) - math.log(shortest))
    of_the_shortest = -math.expm1(-spread) / spread if spread > 0.0 else 1.0
    of_waves = 2.0 * math.pi * math.sqrt(of_the_shortest) / shortest
    return 1e-3 * um * math.hypot(of_waves, 1.5 / fade)


def _usual_shear(turn: float, width: float, every: float) -> float:
    """How much the eddies of a :class:`Meander` with these numbers shear the tissue (mm a mm),
    root mean square over the places: the sum over the eddies of r times the change of the turn
    with r, the distance from the middle, with one eddy of the usual width in every cell of the
    lattice. Those that are narrower beside the avascular zone and the nerve head shear less.
    """
    return turn * width / every * math.sqrt(4.0 * math.pi / math.sqrt(3.0))


def _usual_shear_of_the_turn(away: float, whole: float, none: float) -> float:
    """How much the turn about the fovea of a :class:`Meander` with these numbers shears the
    tissue (mm a mm), root mean square over the places of the ring in which it fades, between
    the distances ``whole`` and ``none``: r times the change of the turn with r, the distance
    from the fovea, which is ``away`` sin 2a 6 t (1 - t) over the width of the ring, t being
    the share of the way through it."""
    over = none - whole
    # the integrals of r^3 t^2 (1 - t)^2 and of r over t from 0 to 1, r = whole + t over
    of_the_slope = whole**3 / 30 + whole**2 * over / 20 + whole * over**2 / 35 + over**3 / 168
    return away / over * math.sqrt(0.5 * 36.0 * of_the_slope / (whole + 0.5 * over))


def side_tree_numbers(params: dict[str, Any] | None = None) -> dict[str, Any]:
    """The parameters of the beds in force, for the drawn vessels of a field with side
    trees; or an error that names the parameter for those with which their rule
    (:func:`drawn_with_side_trees`) says nothing. ``params`` are overrides of
    ``bed_params.PARAMS``."""
    p = _stem_rules(params)
    if not p["stems"]:
        raise ValueError(
            "Parameter 'side_trees' of the capillary beds is 1 and parameter 'stems' is "
            "0: side trees are built with stems only. The drawn vessels of such a field are "
            "kept segments and stems, and no rule makes them of every row of the node table."
        )
    least, most = p["side_tree_held_um"]
    at_the_end, per_mm = p["side_tree_taper_um"]
    meander, fade = p["side_tree_meander_um"], p["side_tree_meander_fade"]
    shorter, longer = p["side_tree_meander_lengths"]
    every, within = p["side_tree_eddy_every"], p["side_tree_eddy_within"]
    near = _FARTHEST_BESIDE
    for name, holds, what in (
        ("side_tree_knee_um", p["side_tree_knee_um"] > 0.0, "a lumen above 0 um"),
        (
            "side_tree_knee_powers",
            0.0 < min(p["side_tree_knee_powers"])
            and max(p["side_tree_knee_powers"]) <= _GREATEST_POWER,
            f"two powers above 0 and at most {_GREATEST_POWER:g}",
        ),
        (
            "side_tree_held_um",
            0.0 <= least <= most,
            "two lumens in um, from 0 up and the smaller first",
        ),
        ("side_tree_meander_um", meander >= 0.0, "a displacement from 0 um up"),
        (
            "side_tree_meander_lengths",
            0.0 < shorter <= longer,
            "two wavelengths above 0 mm, the shorter first",
        ),
        ("side_tree_meander_fade", fade > 0.0, "a distance above 0 mm"),
        (
            "side_tree_course_mm",
            0.0 <= p["side_tree_course_mm"] <= _LONGEST_BEND,
            f"a bending length from 0 to {_LONGEST_BEND:g} mm",
        ),
        ("side_tree_course_um", p["side_tree_course_um"] >= 0.0, "a lumen from 0 um up"),
        (
            "side_tree_away",
            0.0 <= p["side_tree_away"] < _TURN_FOLDS,
            f"a turn from 0 to below {_TURN_FOLDS} radians, with which the map of the drawn "
            "vessels does not fold",
        ),
        (
            "side_tree_away_mm",
            0.0 <= p["side_tree_away_mm"][0] < p["side_tree_away_mm"][1],
            "two distances from 0 mm up, the shorter first",
        ),
        (
            "side_tree_eddy",
            0.0 <= p["side_tree_eddy"] <= _GREATEST_EDDY,
            f"a turn from 0 to {_GREATEST_EDDY} radians",
        ),
        (
            "side_tree_eddy_mm",
            p["side_tree_eddy_mm"] >= _EDDY_LEAST,
            f"a width of at least {_EDDY_LEAST} mm, the narrowest that an eddy has",
        ),
        (
            "side_tree_eddy_within",
            0.0 <= within <= _FARTHEST_EDDY,
            f"a distance from 0 to {_FARTHEST_EDDY:g} mm, the radius of the retina of the "
            "growth engine",
        ),
        (
            "side_tree_eddy_every",
            every > 0.0 and within <= _MOST_SPACINGS * every,
            f"a spacing above 0 mm of which at most {_MOST_SPACINGS:g} lie within "
            f"'side_tree_eddy_within' ({within} mm)",
        ),
        ("side_tree_keep_um", p["side_tree_keep_um"] >= 0.0, "a lumen from 0 um up"),
        (
            "side_tree_end_apart",
            0.0 <= p["side_tree_end_apart"] <= near,
            f"a distance from 0 to {near} mm",
        ),
        (
            "side_tree_end_turn_deg",
            0.0 <= p["side_tree_end_turn_deg"] <= 180.0,
            "an angle from 0 to 180 degrees",
        ),
        (
            "side_tree_end_leave_deg",
            0.0 <= p["side_tree_end_leave_deg"] <= 180.0,
            "an angle from 0 to 180 degrees",
        ),
        (
            "side_tree_end_twin",
            0.0 <= p["side_tree_end_twin"] <= near,
            f"a distance from 0 to {near} mm",
        ),
        (
            "side_tree_lost_taper_um",
            p["side_tree_lost_taper_um"] >= 0.0,
            "a fall from 0 um per mm up",
        ),
        (
            "side_tree_taper_um",
            at_the_end > 0.0 and per_mm >= 0.0,
            "a lumen above 0 um and a rise from 0 um per mm up",
        ),
        ("side_tree_zone_um", p["side_tree_zone_um"] > 0.0, "a lumen above 0 um"),
        (
            "side_tree_zone_rise_um",
            p["side_tree_zone_rise_um"] >= 0.0,
            "a rise from 0 um per mm up",
        ),
        (
            "side_tree_stem_taper_um",
            p["side_tree_stem_taper_um"] >= 0.0,
            "a fall from 0 um per mm up",
        ),
    ):
        if not holds:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is {what}, like "
                f"{bed_params.PARAMS[name]}; got {p[name]}."
            )
    change = _usual_change(meander, (shorter, longer), fade) if meander else 0.0
    if not change <= _FOLDS_IN_EVERY_EYE:
        raise ValueError(
            f"Parameter 'side_tree_meander_um' of the capillary beds is {meander}: over "
            f"waves of {shorter} to {longer} mm ('side_tree_meander_lengths') and a fading "
            f"over {fade} mm ('side_tree_meander_fade') the displacement of the drawn "
            f"vessels changes by {change:.3g} mm a mm in the root mean square. With more "
            f"than {_FOLDS_IN_EVERY_EYE} the map of the tissue folds, and vessels that do "
            "not cross come to cross."
        )
    eddy, width = p["side_tree_eddy"], p["side_tree_eddy_mm"]
    shear = _usual_shear(eddy, width, every)
    if not shear <= _SHEARED_APART:
        raise ValueError(
            f"Parameter 'side_tree_eddy' of the capillary beds is {eddy}: with eddies of "
            f"{width} mm ('side_tree_eddy_mm') in a lattice of {every} mm "
            f"('side_tree_eddy_every') the tissue is sheared by {shear:.3g} mm a mm in the "
            f"root mean square. With more than {_SHEARED_APART:g} drawn vessels, which are "
            "straight from row to row, come to cross others of their type."
        )
    away, (whole, none) = p["side_tree_away"], p["side_tree_away_mm"]
    turn = _usual_shear_of_the_turn(away, whole, none)
    if not math.hypot(turn, shear) <= _SHEARED_APART:
        raise ValueError(
            f"Parameter 'side_tree_away_mm' of the capillary beds is {(whole, none)}: a turn "
            f"of {away} radians ('side_tree_away') that fades between these distances shears "
            f"the tissue there by {turn:.3g} mm a mm in the root mean square, and with the "
            f"eddies ('side_tree_eddy'), which shear it by {shear:.3g}, by "
            f"{math.hypot(turn, shear):.3g}. With more than {_SHEARED_APART:g} drawn vessels, "
            "which are straight from row to row, come to cross others of their type."
        )
    return p


def _steep(radius: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    """The radii of the rows of a node table by the law of :func:`steepened` with the
    parameters of the beds."""
    return steepened(
        radius, p["side_tree_knee_um"], p["side_tree_knee_powers"], p["side_tree_held_um"]
    )


def drawn_with_side_trees(
    nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]
) -> pd.DataFrame:
    """The drawn vessels of a field with side trees: kept segments and stems, as
    :func:`drawn_table` lays them, of vessels that wind and that thin sooner towards their
    ends and towards the avascular zone.

    The arguments are those of every rule; of the parameters it reads those of
    :func:`drawn_table` but for ``keep_um`` and ``keep_radii``, and 24 of its own. Like that
    rule it is made for the whole eye. What is random in it, the eddies and the two noises of
    the second step, is fixed in the tissue of the eye. Where a drawn vessel ends a side tree
    goes on, so this rule says where that is and how wide the vessel is there. In this order:

    1. **Lumens.** Every row of the node table gets the lumen that the law of
       :func:`steepened` makes of its own: ``side_tree_knee_powers`` about the knee
       ``side_tree_knee_um``, held within ``side_tree_held_um``. Everything below reads
       these lumens, and nothing the lumens of the node table.
    2. **Places.** Every row of the node table is moved by a :class:`Meander`: turned about
       the fovea away from the horizontal by ``side_tree_away``, whole and none at the two
       distances ``side_tree_away_mm``; turned about places of the tissue, which lie in a
       lattice of the spacing ``side_tree_eddy_every`` out to ``side_tree_eddy_within`` from
       the fovea, by turns of the standard deviation ``side_tree_eddy`` that fall off over
       about ``side_tree_eddy_mm``; and then displaced by two smooth noises of
       ``side_tree_meander_um`` and of waves between the two ``side_tree_meander_lengths``,
       which fade to nothing over ``side_tree_meander_fade`` towards the avascular zone and
       the nerve head. With ``side_tree_away``, ``side_tree_eddy`` and
       ``side_tree_meander_um`` 0 the rows stay where they are.
    3. **Courses** (:func:`ironed`). The vessels are ironed: each is an elastic rod, which the
       tissue holds at these places, of the bending length ``side_tree_course_mm`` up to a
       lumen of ``side_tree_course_um``, and a wider one where it turns sharply. The roots and
       what lies on the nerve head stay. Everything below reads the places to which that comes,
       and nothing the places of the node table. With ``side_tree_course_mm`` 0 nothing is
       ironed.
    4. **What is kept.** A root, and a row whose parent is kept and whose average lumen is
       at least ``side_tree_keep_um``, near the fovea as far from it.
    5. **Ends that go** (:func:`shortened`): an end of a kept vessel that runs into a wider
       vessel of the other type (``side_tree_end_apart``), whose own course turns round
       (``side_tree_end_turn_deg``), that leaves its vessel backwards
       (``side_tree_end_leave_deg``) or that runs beside another vessel of its own type
       (``side_tree_end_twin``) goes in part or whole. Such rows are not drawn, and no stem
       begins with them.
    6. **No step where a branch went** (:func:`without_steps`): where such an end was a
       branch and is gone, nothing leaves the vessel, which keeps the lumen that it had and
       thins by ``side_tree_lost_taper_um`` per mm at the most until it has that of its row.
    7. **Thinner towards the ends** (:func:`tapered`): a kept row has at most the first
       lumen of ``side_tree_taper_um`` and the second more for every mm of its way on to an
       end.
    8. **Thin at the avascular zone** (:func:`narrowed`): a kept row has at most an average
       lumen of ``side_tree_zone_um`` at the smooth contour of the zone and inside it, and
       ``side_tree_zone_rise_um`` more for every mm outside it; and it is no wider than
       the row before it.
    9. **Stems.** Every row that was too thin to be kept and whose parent stays begins a
       stem, as in :func:`drawn_table`. The law of lumen against flow is read from the
       lumens of the first step.
    10. **The main stem at the end of a kept vessel**, the widest there and on from fork to
        fork, begins with the lumen of that end and thins by ``side_tree_stem_taper_um`` per
        mm until it has the lumen of its blood. So a drawn vessel does not become thinner in
        one step where its stem begins.

    By the sixth and by the last step a row can be wider than the row of the node table on
    whose segment it lies. It is no wider than the row on which it hangs, and one that hangs
    on a root is no wider than its row of the node table with the lumen of the first step.

    The rows of the result stand as those of :func:`drawn_table` and have its columns; a
    kept row has the type, the tissue site and the flow of its row of the node table to the
    last bit, its own radius, and the place to which that row is moved. So a drawn vessel
    does not lie on the segments of the node table but on those between the moved rows,
    and the number of a row under ``node`` says which row stands there, not that the node
    table has a node at that place. Vessels that do not cross in the node table do not cross
    here, but for such as nearly touch there (:class:`Meander` says when, and why), and an
    artery and a vein whose courses are ironed apart or across each other.

    The record in ``attrs["drawn"]`` has the ``rule`` "stems with side trees", the four
    counts of every record, and ``meander`` (``farthest_mm``, how far a row of the node table
    is moved at the most, by the turn, the eddies, the displacement and the ironing together;
    ``eddies``, how many there are; and ``greatest_change``, :meth:`Meander.change` at the node
    at which it is greatest, wherever in the eye that lies), ``ends_that_went`` (how many ends
    went, in part or whole, by the reason: ``met``; ``turned``, those that leave their vessel
    backwards among them; ``beside``), ``rows_of_those_ends``,
    ``rows_wider_where_a_branch_went``, ``rows_thinner_towards_an_end``,
    ``rows_thinner_towards_the_zone`` and ``rows_of_stems_made_wider``.

    Raises ``ValueError`` for what :func:`drawn_table` refuses, for ``stems`` 0, for a number
    of this rule with which it says nothing (:func:`side_tree_numbers`), and for a node table
    that does not say where the nerve head lies (not with ``side_tree_meander_um`` and
    ``side_tree_eddy`` 0). An eye whose vessels could come to cross by the displacement is
    refused by its plan (:class:`EyePlan`), which knows where a field can lie.
    """
    p = side_tree_numbers(params)
    tree, factors = _vessels(nodes, layers)
    parent, vtype = tree["parent"], tree["vtype"]
    with np.errstate(all="ignore"):
        tree["radius"] = _steep(tree["radius"], p)
        meander = _meander(nodes, layers, p)
        change = meander.change(tree["x"], tree["y"])
        x, y = _laid(meander, tree, layers, p)
        farthest = float(np.hypot(x - tree["x"], y - tree["y"]).max(initial=0.0))
        tree["x"], tree["y"] = x, y
        average = _average_lumens(tree, factors)
        laws = _lumen_laws(tree, average, factors, float(layers.traits["lumen"]))
        wide = _kept(parent, average >= p["side_tree_keep_um"])
        kept, went = shortened(
            x,
            y,
            parent,
            tree["radius"],
            vtype,
            wide,
            p["side_tree_end_apart"],
            p["side_tree_end_turn_deg"],
            p["side_tree_end_leave_deg"],
            p["side_tree_end_twin"],
        )
        radius = without_steps(
            x,
            y,
            parent,
            tree["radius"],
            kept,
            wide & ~kept,
            p["side_tree_lost_taper_um"],
        )
        where_one_went = int((radius > tree["radius"]).sum())
        tree["radius"] = radius
        radius = tapered(x, y, parent, tree["radius"], kept, *p["side_tree_taper_um"])
        thinner = int((radius < tree["radius"]).sum())
        tree["radius"] = radius
        most = _most_near_the_zone(
            tree, factors, layers, p["side_tree_zone_um"], p["side_tree_zone_rise_um"]
        )
        radius = narrowed(parent, tree["radius"], kept, most)
        at_the_zone = int((radius < tree["radius"]).sum())
        tree["radius"] = radius
        laid, stems = _stems(tree, kept, ~wide, factors, laws, p)
        wider = _eased(laid, tree, kept, p["side_tree_stem_taper_um"])
    drawn = _table_of(tree, kept, laid)
    drawn.attrs["drawn"] = {
        "rule": "stems with side trees",
        **_counted(kept, laid, stems),
        "meander": {
            "farthest_mm": farthest,
            "eddies": len(meander.eddies),
            "greatest_change": float(change.max(initial=0.0)),
        },
        "ends_that_went": went,
        "rows_of_those_ends": int((wide & ~kept).sum()),
        "rows_wider_where_a_branch_went": where_one_went,
        "rows_thinner_towards_an_end": thinner,
        "rows_thinner_towards_the_zone": at_the_zone,
        "rows_of_stems_made_wider": wider,
    }
    return drawn


def _hangs_on_a_root(parent: np.ndarray) -> np.ndarray:
    """Whether every row comes to a root by going from parent to parent (bool per
    row): a row that is its own ancestor does not."""
    above = parent.copy()
    for _ in range(max(1, len(parent).bit_length())):
        above = np.where(above >= 0, above[np.maximum(above, 0)], -1)
    return above < 0


def _refuse(broken: np.ndarray, rule: str) -> None:
    """Raise ``ValueError`` for the first row of a drawn table that breaks a rule."""
    rows = np.flatnonzero(broken)
    if len(rows):
        raise ValueError(
            f"The drawn table is not what a network may draw of the node table: {rule}. "
            f"Row {int(rows[0])} is the first of {len(rows)} that are otherwise."
        )


def _record(
    drawn: pd.DataFrame, role: np.ndarray, rows_of_the_node_table: int
) -> dict[str, Any]:
    """The record of a drawn table for the description of a network, or an error that
    says what a record holds."""
    record = drawn.attrs.get("drawn")
    try:
        plain = json.loads(json.dumps(record, allow_nan=False))
    except (TypeError, ValueError):
        plain = None
    described = isinstance(record, dict) and plain == record
    if described:
        counted = all(
            isinstance(record.get(name), int)
            and not isinstance(record[name], bool)
            and record[name] >= 0
            for name in _RECORD_COUNTS
        )
        described = isinstance(record.get("rule"), str) and bool(record["rule"]) and counted
    if not described:
        raise ValueError(
            "A drawn table carries its record in attrs['drawn']: a dict of plain values, "
            "as a description file holds them, with the name of its rule under 'rule' "
            f"and the whole numbers from 0 up {list(_RECORD_COUNTS)}; got {record!r}."
        )
    said = (record["rows_of_the_node_table"], record["rows_kept"], record["rows_of_stems"])
    held = (
        rows_of_the_node_table,
        int((role == _KEPT_SEGMENT).sum()),
        int((role == _STEM).sum()),
    )
    if said != held:
        raise ValueError(
            "The record of the drawn table does not say what the table holds: it gives "
            f"{said[0]} rows of the node table, {said[1]} rows kept and {said[2]} rows of "
            f"stems; the node table has {held[0]} rows and the drawn table {held[1]} rows "
            f"of role {_KEPT_SEGMENT} and {held[2]} of role {_STEM}."
        )
    return copy.deepcopy(record)


def _contract(
    drawn: pd.DataFrame, tree: dict[str, np.ndarray], eased: bool = False
) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """The columns of the drawn table that a rule returned, and its record; or an
    error that names the first rule of a drawn table that it breaks, with the first
    row that breaks it.

    ``tree`` are the columns of the node table of which the rule made it, with the radii
    and the places that its rows are held against: those of the node table, and under side
    trees the lumens and the places that their rule gives its rows. What is held:
    the table has its columns and its record; its rows are trees whose roots are roots
    of the node table; every row lies on the segment of the node table that it names,
    hanging on the row above that segment or on a row inside it; a row that stands at
    a row of the node table has its place and its tissue site, and no row of the node
    table is named twice; no row is wider, or carries more, than the row of the node
    table on whose segment it lies, and none carries more than its parent. Where vessels
    may be ``eased``, and so go on with the lumen that they had beyond a branch that is not
    drawn and into their stem, a row that hangs on a row with a parent is held against that
    row in the place of the segment on which it lies: it is not wider.
    """
    if not isinstance(drawn, pd.DataFrame):
        raise ValueError(
            "A rule for what is drawn returns the drawn table, a pandas DataFrame; got "
            f"{type(drawn).__name__}."
        )
    missing = [name for name in _DRAWN_COLUMNS if name not in drawn.columns]
    if missing:
        raise ValueError(
            f"The drawn table lacks the columns {missing}; a rule for what is drawn "
            f"returns {list(_DRAWN_COLUMNS)}."
        )
    table = {
        name: _column(drawn, name, name in _WHOLE_COLUMNS, "the drawn table")
        for name in _DRAWN_COLUMNS
    }
    count, of_node_table = len(drawn), len(tree["x"])
    rows = np.arange(count)
    parent, vtype, role = table["parent"], table["vtype"], table["role"]
    node, segment, site = table["node"], table["segment"], table["site"]
    # the numbers may be anything, and what numpy would warn of or raise is refused in
    # words: a simulation makes numpy raise for the whole process
    with np.errstate(all="ignore"):
        _refuse(
            (parent < -1) | (parent >= count) | (parent == rows),
            "a parent is another row of the table, or -1 for a root",
        )
        _refuse(~_hangs_on_a_root(parent), "every row hangs on a root, and none on itself")
        has_parent = parent >= 0
        above = np.maximum(parent, 0)
        _refuse(
            ~np.isin(vtype, (ARTERY, VEIN)),
            f"a vessel is an artery ({ARTERY}) or a vein ({VEIN})",
        )
        _refuse(has_parent & (vtype != vtype[above]), "a row is of the type of its parent")
        _refuse(
            ~np.isin(role, (_KEPT_SEGMENT, _STEM)),
            f"a role is {_KEPT_SEGMENT} (a kept segment) or {_STEM} (a stem)",
        )
        _refuse(
            (segment < 0) | (segment >= of_node_table),
            "a segment is the row of the node table on whose segment the row lies",
        )
        _refuse(
            vtype != tree["vtype"][segment],
            "a row is of the type of the row of the node table on whose segment it lies",
        )
        _refuse(
            (node < -1) | (node >= of_node_table),
            "a node is the row of the node table at whose place the row stands, or -1",
        )
        at_node = node >= 0
        there = np.maximum(node, 0)
        named = np.bincount(node[at_node], minlength=of_node_table)
        _refuse(
            at_node & (named[there] > 1), "no row of the node table is the node of two rows"
        )
        _refuse(
            at_node & (segment != node),
            "a row that stands at a row of the node table lies on the segment of that row",
        )
        _refuse(
            ~(np.isfinite(table["x"]) & np.isfinite(table["y"])),
            "a row has a place: x and y are numbers of mm",
        )
        away = np.hypot(table["x"] - tree["x"][there], table["y"] - tree["y"][there])
        _refuse(
            at_node & ~(away <= _ON_SEGMENT),
            "a row that stands at a row of the node table has its place",
        )
        _refuse(
            np.where(at_node, site != tree["site"][there], site != -1),
            "a row has the tissue site of the row of the node table at which it stands, "
            "and -1 where it stands at none",
        )
        _refuse(
            ~has_parent & ~(at_node & (tree["parent"][there] < 0)),
            "a root stands at a root of the node table",
        )
        upper = tree["parent"][segment]
        inside = (node[above] < 0) & (segment[above] == segment)
        _refuse(
            has_parent & ((upper < 0) | ~((node[above] == upper) | inside)),
            "a row hangs on the row that stands at the upper end of its segment of the "
            "node table, or on a row inside that segment",
        )
        on_segment = has_parent & ~at_node
        from_x, from_y = tree["x"][np.maximum(upper, 0)], tree["y"][np.maximum(upper, 0)]
        along_x, along_y = tree["x"][segment] - from_x, tree["y"][segment] - from_y
        squared = np.maximum(along_x**2 + along_y**2, 1e-300)
        share = ((table["x"] - from_x) * along_x + (table["y"] - from_y) * along_y) / squared
        share = np.clip(share, 0.0, 1.0)
        off = np.hypot(
            table["x"] - (from_x + share * along_x), table["y"] - (from_y + share * along_y)
        )
        _refuse(
            on_segment & ~(off <= _ON_SEGMENT),
            "a row that stands at no row of the node table lies on the segment that it "
            "names: a rule moves nothing and adds no course",
        )
        radius, flow, along = table["radius"], table["flow"], table["along"]
        _refuse(
            ~(np.isfinite(radius) & (radius > 0.0)),
            "the radius of a row is a length above 0 mm",
        )
        hangs = eased & has_parent & (parent[above] >= 0)
        _refuse(
            hangs & (radius > radius[above] * (1.0 + _RADIUS_SLACK)),
            "no row is wider than the row on which it hangs",
        )
        _refuse(
            ~hangs & (radius > tree["radius"][segment] * (1.0 + _RADIUS_SLACK)),
            "no row is wider than the row of the node table on whose segment it lies",
        )
        _refuse(
            ~(np.isfinite(flow) & (flow >= 0.0)),
            "the flow of a row is a number from 0 up, in mm^2 of tissue supplied",
        )
        _refuse(
            flow > tree["flow"][segment] * (1.0 + _FLOW_SLACK),
            "no row carries more than the row of the node table on whose segment it lies",
        )
        _refuse(
            has_parent & (flow > flow[above] * (1.0 + _FLOW_SLACK)),
            "no row carries more than its parent",
        )
        _refuse(
            ~(np.isfinite(along) & (along >= 0.0)),
            "along is the length from the foot of a stem, from 0 mm up",
        )
    return table, _record(drawn, role, of_node_table)


def _handed_over(
    parent: np.ndarray, flow: np.ndarray, length: np.ndarray, terminal: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """What every terminal is handed and what every row then carries, in the unit of
    ``flow``.

    What leaves a tree at a row is its flow less that of its children, not below 0.
    The rows are gone through from the deepest level upward and within a level in
    their order; a row takes the terminal of the first child that makes its way, by
    the lengths of the segments, strictly shorter, and hands what leaves at it to that
    terminal. A row carries the sum over the terminals beyond it.
    """
    count = len(parent)
    has_parent = parent >= 0
    of_children = np.zeros(count)
    np.add.at(of_children, parent[has_parent], flow[has_parent])
    leaves = np.clip(flow - of_children, 0.0, None)
    upward = np.argsort(-_levels(parent), kind="stable")
    way = np.where(terminal, 0.0, np.inf)
    nearest = np.where(terminal, np.arange(count), -1)
    for row in upward:
        up = parent[row]
        if up >= 0 and way[row] + length[row] < way[up]:
            way[up] = way[row] + length[row]
            nearest[up] = nearest[row]
    handed = np.zeros(count)
    reached = nearest >= 0
    np.add.at(handed, nearest[reached], leaves[reached])
    carried = handed.copy()
    for row in upward:
        up = parent[row]
        if up >= 0:
            carried[up] += carried[row]
    return handed, carried


def _twigs(parent: np.ndarray, children: np.ndarray, terminals: np.ndarray) -> np.ndarray:
    """For every row the terminal on whose twig it lies, -1 for a row on none."""
    twig = np.full(len(parent), -1, np.int64)
    for end in terminals:
        row = end
        twig[row] = end
        while children[parent[row]] == 1 and parent[parent[row]] >= 0:
            row = parent[row]
            twig[row] = end
    return twig


def _widened(
    x: np.ndarray, y: np.ndarray, kinds: np.ndarray, venous: np.ndarray, cover: float
) -> np.ndarray:
    """Give the deep bed a venule everywhere: which pathways drain it beyond what their
    kind said (bool per pathway); ``kinds`` gets the letter of the deep bed for them.

    Every venous pathway whose kind holds the deep bed covers the disc of the radius
    ``cover`` about its terminal (``x``, ``y``). The other venous pathways are gone
    through in their order, and one whose terminal is covered by none drains the deep
    bed as well and covers from then on.
    """
    widened = np.zeros(len(kinds), dtype=bool)
    taken: dict[tuple[int, int], list[tuple[float, float]]] = {}

    def cell(px: float, py: float) -> tuple[int, int]:
        return int(np.floor(px / cover)), int(np.floor(py / cover))

    def covered(px: float, py: float) -> bool:
        i, j = cell(px, py)
        for near_i in (i - 1, i, i + 1):
            for near_j in (j - 1, j, j + 1):
                for qx, qy in taken.get((near_i, near_j), ()):
                    if (qx - px) ** 2 + (qy - py) ** 2 < cover**2:
                        return True
        return False

    places = [(float(x[k]), float(y[k])) for k in venous]
    for k, place in zip(venous, places):
        if _DEEP in kinds[k]:
            taken.setdefault(cell(*place), []).append(place)
    for k, place in zip(venous, places):
        if _DEEP not in kinds[k] and not covered(*place):
            kinds[k] = kinds[k] + _DEEP
            widened[k] = True
            taken.setdefault(cell(*place), []).append(place)
    return widened


def _meaning(params: dict[str, Any]) -> None:
    """Refuse parameters of the plan that cannot mean what they are for."""
    shares = params["venous_kinds"]
    if min(shares) < 0.0 or abs(sum(shares) - 1.0) > 1e-9:
        raise ValueError(
            "Parameter 'venous_kinds' of the capillary beds takes the shares of the "
            f"venous pathways of the kinds {list(_VENOUS_KINDS)}: none below 0, and 1 in "
            f"all, like {bed_params.PARAMS['venous_kinds']}; got {shares}."
        )
    if not 0.0 <= params["artery_fed_straight"] <= 1.0:
        raise ValueError(
            "Parameter 'artery_fed_straight' of the capillary beds is a share from 0 to "
            f"1, like {bed_params.PARAMS['artery_fed_straight']}; got "
            f"{params['artery_fed_straight']}."
        )
    for name in ("deep_cover", "crossing_cell"):
        if not params[name] > 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a length above 0 mm, like "
                f"{bed_params.PARAMS[name]}; got {params[name]}."
            )
    for name in ("collecting_apart", "collecting_from_terminal"):
        if params[name] < 0.0:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is a distance from 0 mm up, "
                f"like {bed_params.PARAMS[name]}; got {params[name]}."
            )


def _landmarks(state: dict[str, Any], nodes: pd.DataFrame) -> dict[str, Any]:
    """The landmarks that a node table carries, or an error where it carries none or
    those of another eye than the state."""
    carried = nodes.attrs.get("anat")
    try:
        mine = {
            "disc": [float(value) for value in np.asarray(carried["disc"]).ravel()[:2]],
            "disc_radius": float(carried["disc_radius"]),
            "eye": {name: float(value) for name, value in carried["eye"].items()},
        }
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        raise ValueError(
            "A node table carries the landmarks of its eye in attrs['anat'] (disc, "
            "disc_radius and the traits under eye), as geometry.vessel_nodes and "
            "network.load_network give them; this one does not."
        ) from None
    try:
        anat = state["anat"]
        theirs = {
            "disc": [float(value) for value in np.asarray(anat["disc"]).ravel()[:2]],
            "disc_radius": float(anat["disc_radius"]),
            "eye": {name: float(value) for name, value in anat["eye"].items()},
        }
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        raise ValueError(
            "The plan of an eye is made of its growth state, as plexus.init_state and "
            f"plexus.run give it; got {type(state).__name__} without the anatomy of an eye."
        ) from None
    other = [name for name in mine if mine[name] != theirs[name]]
    if len(mine["disc"]) != 2 or other:
        raise ValueError(
            "This node table is not that of the eye of the growth state: its landmarks "
            f"differ in {other or ['disc']}. A plan is made of the state of an eye and "
            "of the node table of that state."
        )
    return copy.deepcopy(carried)


class EyePlan:
    """What is decided once for an eye before any field of it is laid: the drawn
    table, the terminals with their twigs, and the pathways.

    ``state`` is the growth state of the eye and ``nodes`` its node table. ``params``
    are overrides of ``bed_params.PARAMS``, refused as ``bed_params.parameters``
    refuses them; of the parameters the plan reads ``stems``, ``side_trees``,
    ``artery_fed_straight``, ``venous_kinds``, ``deep_cover``, ``collecting_apart``,
    ``collecting_from_terminal``, ``artery_on_top``, ``crossing_cell`` and
    ``warp_lengths``. ``layers`` is the layer model of the eye, taken as it is;
    without one it is that of :func:`eye_layers` for these parameters. ``drawn_rule``
    makes the drawn table of the node table; without one two parameters name the rule:
    :func:`every_row` for ``stems`` 0, :func:`drawn_table` for 1, which reads the
    parameters of its own (``keep_um``, ``keep_radii``, ``stem_give``,
    ``stem_tip_share``, ``stem_piece``, ``stem_least``), and with ``side_trees`` 1
    :func:`drawn_with_side_trees`, which has 24 more.

    A drawn table that breaks what a rule has to keep is refused with ``ValueError``,
    by the name of what it breaks and the first row. A rule returns the columns ``x``,
    ``y``, ``parent`` (a row of the drawn table, -1 for a root), ``radius`` (mm, of
    the segment from the parent to the row), ``vtype``, ``site`` (the tissue site of
    the row, -1 for none), ``node`` (the row of the node table at whose place the row
    stands, -1 for a row that the rule laid elsewhere), ``segment`` (the row of the
    node table on whose segment the row lies), ``role`` (0 a kept segment, 1 a stem),
    ``along`` (mm from the foot of its stem, 0 for a kept row) and ``flow`` (mm^2 of
    tissue, the unit of the node table), and in ``attrs["drawn"]`` its record: the
    name of the ``rule`` and the counts ``rows_of_the_node_table``, ``rows_kept``,
    ``stems`` and ``rows_of_stems``, which say what the table holds.

    The rows are trees, in any order, whose roots stand at roots of the node table. A
    row lies on the segment that it names and hangs on the row at the upper end of
    that segment or on a row inside it. One that stands at a row of the node table has
    its place and its tissue site, and no row of the node table is the ``node`` of two
    rows; one that stands at none has no site. A row is not wider than the row of the
    node table on whose segment it lies, and it carries no more than that row or than
    its own parent, but for what rounding adds. With ``side_trees`` 1 all of this is held
    against the node table as :func:`drawn_with_side_trees` reads it, whatever rule is
    given: with the lumens that the law of :func:`steepened` gives its rows and with the
    places to which its :class:`Meander` and the ironing of their courses (:func:`ironed`)
    move them; and the lumen of a row is held
    against that of the row on which it hangs, where that has a parent. An eye whose vessels
    could come to cross by that displacement is refused: one in which it changes by 1 mm a mm
    or more at a row on the finely meshed part of the retina (``fine_axes`` of the growth
    engine), which is where a field can lie. What it does farther out no network holds.

    The attributes:

    ``seed``, ``layers``, ``params``
        The seed of the eye, its layer model and the parameters of the beds in force.
    ``anat``
        The landmarks and the traits of the eye as the node table carries them.
    ``x``, ``y``, ``radius``
        The place and the radius (mm) of every row of the node table as the trees of a
        network have them. They are those of the node table without side trees. With
        ``side_trees`` 1 the places are those to which the drawn vessels are moved
        (:class:`Meander`, :func:`ironed`), before a field gives them corners at their branches
        (``side_tree_pull_um``), and the radius is that of the drawn table for a row that is
        kept and what the law of :func:`steepened` makes of its own for any other. Closed to
        writing.
    ``table``
        The drawn table, one row per node: the columns of the rule, with ``children``
        (their number), ``twig`` (the terminal on whose twig the row lies, -1 for a
        row on none) and ``flow``, which is the flow of the plan in the segment of the
        row, mm^3 per second.
    ``pathways``
        One row per terminal, in the order of the rows of the terminals: ``terminal``
        (its row of the drawn table), ``vessel`` (1 artery, 2 vein), ``kind`` (letters
        of S, I and D), ``widened`` (the deep bed was added to its kind because no
        other pathway drains it near), ``flow`` (mm^3 per second), ``x`` and ``y`` (the
        place of the terminal), ``begin_x`` and ``begin_y`` (where its collecting
        venule begins; the terminal itself where the kind does not hold the deep bed)
        and ``name`` (a whole number from 0 up that no other pathway of the eye has,
        the same whatever order the rows stand in).
    ``drawn_record``
        The record of the rule that made the drawn table, for the description of a
        network.

    :meth:`kept` keeps with the plan what a module that stands on it made once for the
    eye, as the build of a field keeps the side trees of its eye there. The plan reads
    none of it, and nothing else of the plan is changed after it is made.

    A subclass may give other draws: the kinds and the beginnings of the collecting
    venules are drawn through :meth:`_kind_draw` and :meth:`_begin_draws`, and the
    three draws of the tissue are methods.
    """

    def __init__(
        self,
        state: dict[str, Any],
        nodes: pd.DataFrame,
        params: dict[str, Any] | None = None,
        layers: Layers | None = None,
        drawn_rule: DrawnRule | None = None,
    ) -> None:
        self.params = bed_params.parameters(params)
        _meaning(self.params)
        self._kept: dict[Hashable, Any] = {}
        tree = _node_table(nodes)
        between_side_trees = bool(self.params["side_trees"])
        if between_side_trees:
            side_tree_numbers(self.params)
        self.anat = _landmarks(state, nodes)
        self.seed, self.layers = _eye(state, layers, self.params)
        self._key = tissue.seed_key(self.seed)
        if between_side_trees:
            tree["radius"] = _steep(tree["radius"], self.params)
            with np.errstate(all="ignore"):
                meander = _meander(nodes, self.layers, self.params)
                _one_to_one(meander, tree["x"], tree["y"], state)
                tree["x"], tree["y"] = _laid(meander, tree, self.layers, self.params)
        self._disc = (float(self.anat["disc"][0]), float(self.anat["disc"][1]))
        self._disc_radius = float(self.anat["disc_radius"])
        self._warp = tuple(
            tissue.waves(self._key, tissue.STREAMS[stream], self.params["warp_lengths"])
            for stream in ("warp_x", "warp_y")
        )

        rule = _rule_of(self.params) if drawn_rule is None else drawn_rule
        if not callable(rule):
            raise ValueError(
                "A rule for what is drawn is a function of the node table, the layer "
                "model and the parameters of the beds that returns the drawn table, as "
                f"wiring.drawn_table and wiring.every_row are; got {rule!r}."
            )
        drawn, self.drawn_record = _contract(
            rule(nodes, self.layers, dict(self.params)), tree, eased=between_side_trees
        )
        kept = drawn["role"] == _KEPT_SEGMENT
        self.x, self.y, self.radius = (tree[name].copy() for name in ("x", "y", "radius"))
        self.radius[drawn["segment"][kept]] = drawn["radius"][kept]
        for held in (self.x, self.y, self.radius):
            held.setflags(write=False)
        segment = drawn["segment"]
        self._segment_cell = tissue.cell_names(tree["x"][segment], tree["y"][segment])

        x, y, parent, vtype = drawn["x"], drawn["y"], drawn["parent"], drawn["vtype"]
        count = len(parent)
        has_parent = parent >= 0
        above = parent[has_parent]
        children = np.zeros(count, np.int64)
        np.add.at(children, above, 1)
        terminal = has_parent & (children == 0)
        length = np.zeros(count)
        length[has_parent] = np.hypot(x[has_parent] - x[above], y[has_parent] - y[above])
        handed, carried = _handed_over(parent, drawn["flow"], length, terminal)
        entering = float(carried[~has_parent & (vtype == ARTERY)].sum())
        if not entering > 0.0:
            raise ValueError(
                "The drawn table has no arterial tree that hands blood to a terminal: "
                "the plan of an eye shares the blood flow of the eye among the "
                "terminals of its arteries."
            )
        # mm^3 per second for one mm^2 of tissue supplied
        per_unit = self.layers.traits["blood_flow"] / 60.0 / entering
        terminals = np.flatnonzero(terminal)
        self.table = pd.DataFrame(
            {
                **{name: drawn[name] for name in _DRAWN_COLUMNS[:-1]},
                "children": children,
                "twig": _twigs(parent, children, terminals),
                "flow": carried * per_unit,
            }
        )
        self.pathways = self._pathways(drawn, terminals, handed[terminals] * per_unit)

    @classmethod
    def of_eye(
        cls,
        state: dict[str, Any],
        nodes: pd.DataFrame,
        params: dict[str, Any] | None = None,
        layers: Layers | None = None,
        drawn_rule: DrawnRule | None = None,
    ) -> Self:
        """The plan of the eye of a growth state and its node table: what
        :func:`eye_plan` returns, as an object of this class."""
        return cls(state, nodes, params, layers, drawn_rule)

    # ------------------------------------------------------------------ the pathways
    def _pathways(
        self, drawn: dict[str, np.ndarray], terminals: np.ndarray, flow: np.ndarray
    ) -> pd.DataFrame:
        """The pathways of the terminals of the drawn table, with the flow that each
        was handed."""
        vessel, site = drawn["vtype"][terminals], drawn["site"][terminals]
        ends = np.column_stack([drawn["x"][terminals], drawn["y"][terminals]])
        kinds = self._kinds(vessel, site, terminals)
        venous = np.flatnonzero(vessel == VEIN)
        widened = _widened(ends[:, 0], ends[:, 1], kinds, venous, self.params["deep_cover"])
        deep = np.array([_DEEP in kind for kind in kinds], dtype=bool) & (vessel == VEIN)
        begins = self._beginnings(ends, deep, vessel, site, terminals)
        hashes = self._of_terminals(
            tissue.hash_u64, tissue.STREAMS["pathway"], vessel, site, terminals
        )
        names = (hashes >> np.uint64(1)).astype(np.int64)
        ordered = np.argsort(names, kind="stable")
        twice = np.flatnonzero(names[ordered][1:] == names[ordered][:-1])
        if len(twice):
            first, second = terminals[ordered[twice[0]]], terminals[ordered[twice[0] + 1]]
            raise ValueError(
                "Two pathways of this eye come to one name: the terminals at the rows "
                f"{int(min(first, second))} and {int(max(first, second))} of the drawn "
                "table are of one vessel type and have one tissue site, or lie on one "
                "segment of the node table without a site."
            )
        return pd.DataFrame(
            {
                "terminal": terminals.astype(np.int64),
                "vessel": vessel,
                "kind": pd.Series(kinds, dtype=object),
                "widened": widened,
                "flow": flow,
                "x": ends[:, 0],
                "y": ends[:, 1],
                "begin_x": begins[:, 0],
                "begin_y": begins[:, 1],
                "name": names,
            }
        )

    def _of_terminals(
        self,
        hashed: Callable[..., np.ndarray],
        stream: int,
        vtype: np.ndarray,
        site: np.ndarray,
        row: np.ndarray,
        *draw: int,
    ) -> np.ndarray:
        """One number per terminal from a hash under the name of the terminal, and
        under ``draw`` where the terminal has several numbers of one use.

        A terminal is named by its vessel type and its tissue site. One whose row has
        no site is named by its vessel type and the 1 um cell of the node of the
        segment of the node table on which it lies (``x`` and ``y`` of the plan at that
        row). ``hashed`` is the hash function of the tissue that gives the number.
        """
        vtype, site = np.asarray(vtype, dtype=np.int64), np.asarray(site, dtype=np.int64)
        of_site = site >= 0
        by_site = hashed(self._key, stream, vtype, np.where(of_site, site, 0), *draw)
        cell_i, cell_j = (cells[np.asarray(row)] for cells in self._segment_cell)
        by_cell = hashed(self._key, stream, vtype, cell_i, cell_j, *draw)
        return np.where(of_site, by_site, by_cell)

    def _kind_draw(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) -> np.ndarray:
        """The number in [0, 1) from which the kind of a pathway follows, one per
        terminal: by its vessel type, its tissue site (-1 for none) and its row of the
        drawn table."""
        return self._of_terminals(
            tissue.hash01, tissue.STREAMS["pathway_kind"], vtype, site, row
        )

    def _begin_draws(
        self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        """Where the collecting venule of a pathway begins before the beginnings move
        apart, one pair per terminal: the share in [0.25, 1) of the distance that a
        beginning may have from its terminal, and the direction from the terminal in
        radians."""
        stream = tissue.STREAMS["collecting_begin"]
        share = self._of_terminals(tissue.hash01, stream, vtype, site, row, 1)
        direction = self._of_terminals(tissue.hash01, stream, vtype, site, row, 2)
        return 0.25 + 0.75 * share, 2.0 * np.pi * direction

    def _one_per_terminal(self, draws: Any, count: int, what: str) -> np.ndarray:
        """What was drawn for the terminals as one number for each, or an error."""
        draws = np.asarray(draws, dtype=float)
        if draws.shape != (count,) or not np.isfinite(draws).all():
            raise ValueError(
                f"{type(self).__name__} draws {what} as one finite number per terminal, "
                f"{count} here; got an array of the shape {draws.shape}."
            )
        return draws

    def _kinds(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) -> np.ndarray:
        """The kind of every pathway as it is drawn, before the deep bed is given a
        venule everywhere."""
        drawn = self._one_per_terminal(
            self._kind_draw(vtype, site, row), len(row), "the kinds"
        )
        limits = np.cumsum(self.params["venous_kinds"])
        of_veins = np.searchsorted(limits, drawn, side="right").clip(0, len(limits) - 1)
        venous = np.asarray(_VENOUS_KINDS, dtype=object)[of_veins]
        straight = drawn < self.params["artery_fed_straight"]
        arterial = np.where(straight, _FED_STRAIGHT, _FED_THROUGH).astype(object)
        return np.where(vtype == ARTERY, arterial, venous)

    def _beginnings(
        self,
        ends: np.ndarray,
        deep: np.ndarray,
        vtype: np.ndarray,
        site: np.ndarray,
        row: np.ndarray,
    ) -> np.ndarray:
        """Where the collecting venule of every pathway begins ((k, 2), mm): beside
        the terminal for the pathways ``deep`` that drain the deep bed, the terminal
        itself (``ends``) for every other.

        A beginning lies a drawn share of ``collecting_from_terminal`` from its
        terminal in a drawn direction. Then, in rounds, all at once: two beginnings
        nearer than ``collecting_apart`` move apart along their line, and each is
        held within ``collecting_from_terminal`` of its terminal. Last, a beginning
        that lies where the deep bed is not, near the fovea or on the nerve head, goes
        back to its terminal.
        """
        within, apart = (
            self.params["collecting_from_terminal"],
            self.params["collecting_apart"],
        )
        share, direction = self._begin_draws(vtype, site, row)
        share = self._one_per_terminal(share, len(row), "the shares of the beginnings")
        direction = self._one_per_terminal(
            direction, len(row), "the directions of the beginnings"
        )
        begins = ends.copy()
        offset = within * share * _BEGIN_WITHIN
        begins[deep, 0] += offset[deep] * np.cos(direction[deep])
        begins[deep, 1] += offset[deep] * np.sin(direction[deep])
        moving = np.flatnonzero(deep)
        if len(moving) == 0:
            return begins
        for _ in range(_ROUNDS_APART):
            places = begins[moving]
            pairs = cKDTree(places).query_pairs(apart, output_type="ndarray")
            push = np.zeros_like(places)
            if len(pairs):
                line = places[pairs[:, 0]] - places[pairs[:, 1]]
                distance = np.maximum(np.hypot(line[:, 0], line[:, 1]), 1e-6)
                move = (apart - distance)[:, None] * line / distance[:, None] * _MOVE
                np.add.at(push, pairs[:, 0], move)
                np.add.at(push, pairs[:, 1], -move)
            places = places + push
            away = places - ends[moving]
            far = np.maximum(np.hypot(away[:, 0], away[:, 1]), 1e-9)
            places = ends[moving] + away * np.minimum(1.0, within / far)[:, None]
            begins[moving] = places
        at_x, at_y = begins[moving, 0], begins[moving, 1]
        thick_enough = self.layers.traits["t_crit"] + _DEEP_BED_FROM_UM
        thin = (1e3 * self.layers.inner(at_x, at_y) < thick_enough) & (
            np.hypot(at_x, at_y) < _FOVEAL_REACH
        )
        from_disc = np.hypot(at_x - self._disc[0], at_y - self._disc[1])
        back = moving[thin | (from_disc < _DISC_RADII * self._disc_radius)]
        begins[back] = ends[back]
        return begins

    # ------------------------------------------------------------------ what is read
    def twig(self, terminal: int) -> np.ndarray:
        """The rows of the twig of a terminal, from the terminal upward: the terminal
        and every row above it that has one child and is no root, up to the first row
        that has two children or more or is a root, which is not part of it. The last
        of them is the topmost row of the twig."""
        parent = self.table["parent"].to_numpy()
        twig = self.table["twig"].to_numpy()
        whole = isinstance(terminal, Integral) and not isinstance(terminal, (bool, np.bool_))
        row = operator.index(terminal) if whole else -1
        if not 0 <= row < len(twig) or twig[row] != row:
            raise ValueError(
                f"{terminal!r} is no terminal of the drawn table: a terminal is a row "
                "that has a parent and no child, and plan.pathways lists them."
            )
        rows = [row]
        # every row of a twig has a parent: a root is part of none
        while twig[parent[rows[-1]]] == row:
            rows.append(int(parent[rows[-1]]))
        return np.array(rows, dtype=np.int64)

    def kept(self, name: Hashable, make: Callable[[], _Made]) -> _Made:
        """What ``make()`` gives, made at the first call under ``name`` and kept with
        the plan for as long as the plan lives: every later call under that name
        returns what was made then, and does not call ``make``. It is for what a
        module that stands on the plan makes once for the eye, of the plan and of what
        the plan cannot read, as the build of a field makes the side trees of its eye.
        The plan reads nothing of what it keeps, and whoever makes it closes its
        arrays to writing, so that no field reads what another wrote."""
        if name not in self._kept:
            self._kept[name] = make()
        return self._kept[name]

    # ------------------------------------------------------------------ three draws
    def artery_on_top(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Whether the artery lies above the vein where the two cross at the places
        ``x``, ``y`` (mm; bool, one per place).

        It does with the first share of the parameter ``artery_on_top`` temporal of
        the centre of the disc and with the second nasal of it, by a number of the
        tissue: a hash of the cell, ``crossing_cell`` wide, that holds the crossing
        point rounded to 1 nm. The point is given as it was computed.
        """
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        cell_i, cell_j = tissue.cell_names(
            np.round(x, _CROSSING_DECIMALS),
            np.round(y, _CROSSING_DECIMALS),
            self.params["crossing_cell"],
        )
        temporal, nasal = self.params["artery_on_top"]
        share = np.where(x > self._disc[0], nasal, temporal)
        return tissue.hash01(self._key, tissue.STREAMS["crossing"], cell_i, cell_j) < share

    def warp(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The waviness of the tissue at the places ``x``, ``y`` (mm): two smooth
        noises of zero mean and unit variance with the wavelengths ``warp_lengths``,
        by which a node there is displaced in x and in y. Whoever displaces a node
        gives them the amplitude and the share of the node. Under side trees the drawn
        vessels are displaced by two other noises (:class:`Meander`)."""
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        places = np.stack([x, y], axis=-1)
        return tissue.noise(places, self._warp[0]), tissue.noise(places, self._warp[1])

    def course_draws(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The four numbers in [0, 1) of the course of a vessel whose straight line
        has its middle at ``x``, ``y`` (mm), along the last axis: (n, 4) for n places.
        The first is for the bow of the vessel and the other three for its swing: its
        turns, its size and its phase.

        They are hashes of the 1 um cell that holds the middle, which is given as it
        was computed of the two ends of the vessel.
        """
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        cell_i, cell_j = tissue.cell_names(x, y)
        stream = tissue.STREAMS["course"]
        draws = [
            tissue.hash01(self._key, stream, cell_i, cell_j, draw) for draw in range(1, 5)
        ]
        return np.stack(draws, axis=-1)


def layer_overrides(
    layer_params: dict[str, Any] | None, params: dict[str, Any] | None
) -> dict[str, Any] | None:
    """The overrides of the layer model with which the fields of an eye are built: those that
    are given, and under side trees those that belong to the numbers of the side trees.

    ``layer_params`` are overrides of ``layers.LAYER_PARAMS``, None for none, and ``params``
    the parameters of the beds in force or overrides of ``bed_params.PARAMS``. Where they ask
    for side trees (``side_trees`` 1) the overrides are ``layers.SIDE_TREE_LAYERS``, and each
    of ``layer_params`` stands in the place of the one of its name there, one that says the
    default of the layer model as well. Otherwise ``layer_params`` come back as they are.
    What they may hold is for ``layers.parameters`` to say.
    """
    if not bed_params.parameters(params)["side_trees"]:
        return layer_params
    if layer_params is not None and not isinstance(layer_params, Mapping):
        return layer_params
    return {**SIDE_TREE_LAYERS, **(layer_params or {})}


def eye_layers(
    state: dict[str, Any],
    layer_params: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
) -> Layers:
    """The layer model of the eye of a growth state: ``Layers.of_state`` with ``layer_params``
    in place of the defaults of the layer model. It is the model that a plan and a field have
    where they are given none.

    ``params`` are the parameters of the beds for whose fields the model is made, in force or
    as overrides of ``bed_params.PARAMS``. They decide one thing: with ``side_trees`` 1 among
    them the model has the overrides ``layers.SIDE_TREE_LAYERS``, with which the numbers of
    the side trees were set, and ``layer_params`` stand over them name by name
    (:func:`layer_overrides`). Without side trees, and without ``params``, the model is that
    of ``layer_params`` alone."""
    return Layers.of_state(state, layer_overrides(layer_params, params))


def _eye(
    state: dict[str, Any], layers: Layers | None, params: dict[str, Any]
) -> tuple[int, Layers]:
    """The seed of the eye of a growth state and its layer model: the one that is
    given, if it is of that eye, or the one that an eye has under the parameters of the beds
    (:func:`eye_layers`)."""
    try:
        seed = operator.index(state["seed"])
    except (KeyError, IndexError, TypeError):
        raise ValueError(
            "The plan of an eye is made of its growth state, as plexus.init_state and "
            f"plexus.run give it; got {type(state).__name__} without the seed of an eye."
        ) from None
    if layers is None:
        return seed, eye_layers(state, None, params)
    if not isinstance(layers, Layers):
        raise ValueError(
            "The layers of a plan are the layer model of the eye, a layers.Layers; got "
            f"{type(layers).__name__}."
        )
    if layers.seed != seed:
        raise ValueError(
            f"These layers are those of seed {layers.seed} and the growth state is the "
            f"eye of seed {seed}: a plan is made of the layers of its own eye."
        )
    return seed, layers


def _rule_of(params: dict[str, Any]) -> DrawnRule:
    """The rule for what is drawn that the parameters ask for: every row of the node
    table for ``stems`` 0, kept segments and stems for 1, and those of a field with side
    trees for ``side_trees`` 1."""
    if params["side_trees"]:
        return drawn_with_side_trees
    return every_row if params["stems"] == 0 else drawn_table


def eye_plan(
    state: dict[str, Any],
    nodes: pd.DataFrame,
    params: dict[str, Any] | None = None,
    layers: Layers | None = None,
    drawn_rule: DrawnRule | None = None,
) -> EyePlan:
    """The plan of an eye: what is decided for it once, before any field is laid.

    ``state`` is the growth state of the eye and ``nodes`` its node table; both are
    read and not changed. Of the state the plan reads the seed and the anatomy and,
    where no layer model is given, what ``Layers.of_state`` reads, so an eye whose
    node table was saved need not be grown again. ``params`` are overrides of
    ``bed_params.PARAMS``, ``layers`` the layer model of the eye (without one that of
    :func:`eye_layers` for these parameters, which under side trees is another than
    without), and ``drawn_rule`` the rule that makes the drawn table of the node
    table: without one :func:`every_row` where the parameter ``stems`` is 0,
    :func:`drawn_table` where it is 1 and :func:`drawn_with_side_trees` where
    ``side_trees`` is 1. It is ``EyePlan.of_eye`` with the same arguments;
    :class:`EyePlan` says what the plan holds and what is refused.
    """
    return EyePlan.of_eye(state, nodes, params, layers, drawn_rule)
