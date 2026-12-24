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
does not have. The package has two, and the parameter ``stems`` says which a plan
takes. :func:`drawn_table` (``stems`` 1, the default) keeps the wider segments as they
are and lets every thinner vessel that leaves a kept one end in a short stem: the stem
follows the course of the node table, hands its blood to the capillary beds on its
way, thins with the blood that it has left and ends where half of it is gone; what
the node table has beyond is not drawn, its tissue being supplied through the beds.
:func:`every_row` (``stems`` 0) draws every row as it is.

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
the 1 um cell of the node of the segment of the node table on which it lies; never by
the number of a row. No random generator is made, and the growth state and the node
table are read and not changed. Lengths are mm, and places are in the frame of the
growth engine: the fovea at the origin, the disc at positive x.
"""

from __future__ import annotations

import copy
import json
import operator
from collections.abc import Callable, Hashable
from numbers import Integral
from typing import Any, Self, TypeVar

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, bed_params, tissue
from vivarium_eye_vessels.retina.layers import Layers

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
    factors: dict[int, float],
    laws: dict[int, Callable[[float], float]],
    p: dict[str, Any],
    bare: np.ndarray,
) -> tuple[dict[str, list[Any]], int]:
    """The rows of the stems of a node table, in the order in which they are laid,
    and the number of stems.

    ``kept`` says which rows of the node table are kept, ``factors`` gives the calibre
    factor of each vessel type and ``laws`` its law of lumen against flow in an eye of
    average calibre (um for mm^2 of tissue). A stem begins with every row that is not
    kept and whose parent is, in the order of the rows, and is walked branch by
    branch: the first child of a row of the node table first, and its whole branch
    before the next child. A row of a stem names its parent by the number that it has
    in the drawn table, in which the kept rows stand first.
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

    begins = np.flatnonzero(~kept & ~bare & has_parent & kept[np.maximum(parent, 0)])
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


TRIAL_TRIM = None
TRIAL_TAPER = None  # (um at an end, um more for every mm of vessel beyond)
TRIAL_EASE = 0.0  # um a mm: how fast the main stem at the end of a kept vessel thins
TRIAL_RIM = None  # (um at the rim of the avascular zone, um more for every mm from it)


def _held_at_the_rim(
    x: np.ndarray, y: np.ndarray, parent: np.ndarray, radius: np.ndarray, factor: np.ndarray, layers: Layers, at: float, slope: float
) -> np.ndarray:
    """The radii of vessels, none wider than ``at`` um at the rim of the avascular zone and ``slope``
    um more for every mm from it (in an eye of average calibre), and none wider than the one before."""
    beyond = np.maximum(np.hypot(x, y) - layers.zone_radius(np.arctan2(y, x)), 0.0)
    held = np.where(parent >= 0, np.minimum(radius, 0.5e-3 * (at + slope * beyond) * factor), radius)
    level = _levels(parent)
    order = np.argsort(level, kind="stable")
    ends = np.searchsorted(level[order], np.arange(1, int(level.max()) + 2 if len(level) else 1))
    start = int(ends[0]) if len(ends) else 0
    for stop in ends[1:].tolist():
        some = order[start:stop]
        above = held[parent[some]]
        root = parent[parent[some]] < 0
        held[some] = np.where(root | ~np.isfinite(above), held[some], np.minimum(held[some], above))
        start = stop
    return held


def _eased(
    laid: dict[str, list[Any]], kept: np.ndarray, x: np.ndarray, y: np.ndarray, parent: np.ndarray, radius: np.ndarray, slope: float
) -> None:
    """The main stem at the end of a kept vessel, which is the widest there, begins with the
    lumen of that end and thins by ``slope`` um a mm until it has the lumen of its blood."""
    rows = np.flatnonzero(kept)
    row_of = np.full(len(parent), -1, np.int64)
    row_of[rows] = np.arange(len(rows))
    up = parent[rows]
    goes_on = np.bincount(up[up >= 0], minlength=len(parent)) > 0
    below: dict[int, list[int]] = {}
    for k, at in enumerate(laid["parent"]):
        below.setdefault(int(at), []).append(k)
    for end in rows[(up >= 0) & ~goes_on[rows]].tolist():
        node, from_x, from_y = int(row_of[end]), float(x[end]), float(y[end])
        begins, before, gone = float(radius[end]), float(radius[end]), 0.0
        while below.get(node):
            k = max(below[node], key=lambda j: (laid["radius"][j], laid["x"][j], laid["y"][j]))
            gone += float(np.hypot(laid["x"][k] - from_x, laid["y"][k] - from_y))
            bound = begins - 0.5e-3 * slope * gone
            if bound <= laid["radius"][k]:
                break
            before = min(bound, before)
            laid["radius"][k] = before
            node, from_x, from_y = len(rows) + k, laid["x"][k], laid["y"][k]


def _tapered(
    x: np.ndarray, y: np.ndarray, parent: np.ndarray, radius: np.ndarray, kept: np.ndarray, base: float, slope: float
) -> np.ndarray:
    """The radii of kept vessels, none wider than ``base`` um and ``slope`` um for every mm of
    its longest way on to an end."""
    beyond = np.zeros(len(x))
    level = _levels(parent)
    inward = np.argsort(-level, kind="stable")
    rows = inward[kept[inward] & (parent[inward] >= 0)]
    long = np.hypot(x - x[np.maximum(parent, 0)], y - y[np.maximum(parent, 0)])
    at = np.searchsorted(-level[rows], -np.arange(int(level.max()) if len(level) else 0, 0, -1), side="right")
    start = 0
    for stop in at:
        some = rows[start:stop]
        np.maximum.at(beyond, parent[some], beyond[some] + long[some])
        start = stop
    return np.minimum(radius, 0.5e-3 * (base + slope * beyond))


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
    tree = _node_table(nodes)
    factors = _calibre_factors(nodes)
    if not isinstance(layers, Layers):
        raise ValueError(
            "The rule of kept segments and stems reads the capillary lumen of the eye "
            f"from its layer model, a layers.Layers; got {type(layers).__name__}."
        )
    x, y, parent, radius = tree["x"], tree["y"], tree["parent"], tree["radius"]
    vtype, flow, site = tree["vtype"], tree["flow"], tree["site"]
    has_parent = parent >= 0
    with np.errstate(all="ignore"):
        no_tree = ~_hangs_on_a_root(parent)
        no_vessel = ~np.isin(vtype, (ARTERY, VEIN))
        no_lumen = has_parent & ~(np.isfinite(radius) & (radius > 0.0))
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

    with np.errstate(all="ignore"):
        factor = np.where(vtype == VEIN, factors[VEIN], factors[ARTERY])
        average = np.where(has_parent, 2000.0 * radius / factor, np.inf)
        (inner, outer), (near, far) = p["keep_um"], p["keep_radii"]
        beyond = (np.hypot(x, y) - near) / max(far - near, _LEAST_BETWEEN_RADII)
        cut = inner + (outer - inner) * np.clip(beyond, 0.0, 1.0)
        kept = _kept(parent, average >= cut)
        bare = np.zeros(len(kept), dtype=bool)
        if TRIAL_TRIM is not None:
            before = kept
            kept = TRIAL_TRIM(x, y, parent, radius, vtype, kept)
            bare = before & ~kept
        if TRIAL_TAPER is not None:
            radius = np.where(kept & has_parent, _tapered(x, y, parent, radius, kept, *TRIAL_TAPER), radius)
            tree = {**tree, "radius": radius}
        if TRIAL_RIM is not None:
            radius = np.where(kept & has_parent, _held_at_the_rim(x, y, parent, radius, factor, layers, *TRIAL_RIM), radius)
            tree = {**tree, "radius": radius}
        capillary = float(layers.traits["lumen"])
        laws = {}
        for kind in (ARTERY, VEIN):
            of_kind = has_parent & (vtype == kind)
            if of_kind.any():
                laws[kind] = _lumen_law(
                    flow[of_kind], average[of_kind], capillary / factors[kind]
                )
        laid, stems = _stems(tree, kept, factors, laws, p, bare)
        if TRIAL_EASE > 0.0:
            _eased(laid, kept, x, y, parent, radius, TRIAL_EASE)

    rows = np.flatnonzero(kept)
    row_of = np.full(len(parent), -1, np.int64)
    row_of[rows] = np.arange(len(rows))
    of_stems = len(laid["x"])
    drawn = pd.DataFrame(
        {
            "x": np.r_[x[rows], np.array(laid["x"], dtype=float)],
            "y": np.r_[y[rows], np.array(laid["y"], dtype=float)],
            "parent": np.r_[
                np.where(has_parent[rows], row_of[np.maximum(parent[rows], 0)], -1),
                np.array(laid["parent"], dtype=np.int64),
            ],
            "radius": np.r_[radius[rows], np.array(laid["radius"], dtype=float)],
            "vtype": np.r_[vtype[rows], np.array(laid["vtype"], dtype=np.int64)],
            "site": np.r_[site[rows], np.array(laid["site"], dtype=np.int64)],
            "node": np.r_[rows, np.array(laid["node"], dtype=np.int64)],
            "segment": np.r_[rows, np.array(laid["segment"], dtype=np.int64)],
            "role": np.r_[
                np.full(len(rows), _KEPT_SEGMENT, dtype=np.int64),
                np.full(of_stems, _STEM, dtype=np.int64),
            ],
            "along": np.r_[np.zeros(len(rows)), np.array(laid["along"], dtype=float)],
            "flow": np.r_[flow[rows], np.array(laid["flow"], dtype=float)],
        }
    )
    drawn.attrs["drawn"] = {
        "rule": "stems",
        "rows_of_the_node_table": len(parent),
        "rows_kept": len(rows),
        "stems": stems,
        "rows_of_stems": of_stems,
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
    drawn: pd.DataFrame, tree: dict[str, np.ndarray]
) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """The columns of the drawn table that a rule returned, and its record; or an
    error that names the first rule of a drawn table that it breaks, with the first
    row that breaks it.

    ``tree`` are the columns of the node table of which the rule made it. What is held:
    the table has its columns and its record; its rows are trees whose roots are roots
    of the node table; every row lies on the segment of the node table that it names,
    hanging on the row above that segment or on a row inside it; a row that stands at
    a row of the node table has its place and its tissue site, and no row of the node
    table is named twice; no row is wider, or carries more, than the row of the node
    table on whose segment it lies, and none carries more than its parent.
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
        _refuse(
            (radius > tree["radius"][segment] * (1.0 + _RADIUS_SLACK)) & ((TRIAL_EASE <= 0.0) | (role == _KEPT_SEGMENT)),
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

    ``state`` is the growth state of the eye and ``nodes`` its node table.
    ``params`` are overrides of ``bed_params.PARAMS``, refused as
    ``bed_params.parameters`` refuses them; of the parameters the plan reads
    ``stems``, ``artery_fed_straight``, ``venous_kinds``, ``deep_cover``,
    ``collecting_apart``, ``collecting_from_terminal``, ``artery_on_top``,
    ``crossing_cell`` and ``warp_lengths``. ``layers`` is the layer model of the eye;
    without one it is ``Layers.of_state(state)``. ``drawn_rule`` makes the drawn table
    of the node table; without one the parameter ``stems`` names the rule:
    :func:`every_row` for 0 and :func:`drawn_table` for 1, which reads the parameters
    of its own (``keep_um``, ``keep_radii``, ``stem_give``, ``stem_tip_share``,
    ``stem_piece``, ``stem_least``).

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
    its own parent, but for what rounding adds.

    The attributes:

    ``seed``, ``layers``, ``params``
        The seed of the eye, its layer model and the parameters of the beds in force.
    ``anat``
        The landmarks and the traits of the eye as the node table carries them.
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
        self.anat = _landmarks(state, nodes)
        self.seed, self.layers = _eye(state, layers)
        self._key = tissue.seed_key(self.seed)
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
            rule(nodes, self.layers, dict(self.params)), tree
        )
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
        segment of the node table on which it lies. ``hashed`` is the hash function of
        the tissue that gives the number.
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
        gives them the amplitude and the share of the node."""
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


def _eye(state: dict[str, Any], layers: Layers | None) -> tuple[int, Layers]:
    """The seed of the eye of a growth state and its layer model: the one that is
    given, if it is of that eye, or the one of the state."""
    try:
        seed = operator.index(state["seed"])
    except (KeyError, IndexError, TypeError):
        raise ValueError(
            "The plan of an eye is made of its growth state, as plexus.init_state and "
            f"plexus.run give it; got {type(state).__name__} without the seed of an eye."
        ) from None
    if layers is None:
        return seed, Layers.of_state(state)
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
    table for ``stems`` 0, kept segments and stems for 1."""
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
    ``bed_params.PARAMS``, ``layers`` the layer model of the eye, and ``drawn_rule``
    the rule that makes the drawn table of the node table: without one
    :func:`every_row` where the parameter ``stems`` is 0 and :func:`drawn_table`
    where it is 1. It is ``EyePlan.of_eye`` with the same arguments; :class:`EyePlan`
    says what the plan holds and what is refused.
    """
    return EyePlan.of_eye(state, nodes, params, layers, drawn_rule)
