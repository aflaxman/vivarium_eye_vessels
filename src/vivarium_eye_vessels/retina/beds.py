"""The growth of one planar capillary bed, and the graph that growth leaves.

A bed is not laid out, it grows. Tips leave nodes that stand before growth: seeds on a
lattice that is fixed in the tissue, and places that the caller gives. In every round
every tip that is alive does the same, and all do it at the same time: it fuses with a
vessel that its filopodia find in front of it, or it turns a little and advances one
step; now and then it leaves a branch. Half way, tissue that is still far from every
vessel sends out tips of its own. After the last round a tip that is left fuses with
what is near it, or ends.

    bed = grow_bed(key, 1, box, length, depth, barrier, axis, places, params, lumen, 26.9)

``grow_bed`` makes one bed of all this: it is told how much capillary is asked for at
every place, where the bed lies in depth, what may not be entered, the axis that tips
lean to and the places at which the bed meets what was laid down before it
(``Places``). It chooses the seeds and their tips, lets the bed grow, takes out what a
bed loses, and gives every piece that is left its lumen, its kind and its role, a name
in the tissue and the direction in which blood is meant to run through it (``Bed``).

Its steps are functions of their own, for whoever grows otherwise:

    key = tissue.hash_u64(tissue.seed_key(seed), tissue.STREAMS["bed"], 1)
    stream = tissue.STREAMS["seeds_1"]
    box = (-1.0, 0.6, 0.2, 1.4)                              # x0, x1, y0, y1 in mm
    found = seeds(key, stream, box, 0.020, per_area, 0.45)   # x, y, i, j, rank
    grown = grow(key, box, fixed, tips, axis, barrier, rules(params, 1), side_room)

What growth leaves is a graph of nodes and straight pieces. A part of the module works
on such a graph: it gives a crossing a node (``resolve_crossings``), makes junctions of
three of a junction of four (``split_junctions``), finds the strands between junctions
(``chains``), the meshes of the plane (``faces``) and the innermost closed way about the
origin (``way_about_the_origin``), and takes out what a bed loses, its blind ends and the
longest side of a mesh that is too small (``regress``).

The module knows nothing of the retina. What a bed is to be like where, it is told by
functions of the place: how much of it is asked for, the axis that tips lean to, what
may not be entered, where the bed below stands. Its numbers are the rules of a tip:
``GROW_NAMES`` lists them, and ``rules(params, bed)`` takes those of one bed out of a
dictionary of parameters, which the module is given and does not import.

Two things make the same tissue of every field that holds a place. Every choice is a
hash of whole numbers that name something in the tissue (:mod:`tissue`): the cell of a
lattice at absolute coordinates, the name of a tip, the number of a branch or of a
step, the cell of 1 um that holds the middle of a piece. And every order is an order of
the tissue. Nodes, tips and pieces stand in the order of their creation: the nodes that
stood before growth as they are given, places and then seeds; then, round after round,
what the tips made, in the order of the tips; a branch stands after every tip that was
there when it was born; then the nodes of crossings and those of split junctions. Where
a rule needs the first of several, it is the first in that order, or the one of the
highest rank, which is a hash.

Lengths are mm, coordinates those of the growth engine, angles radians (a rule whose
name ends in ``_deg`` is in degrees) and counter-clockwise. A box is that of
:mod:`tissue`: x0, x1, y0, y1.
"""

from __future__ import annotations

import math
import operator
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from numbers import Integral, Real
from typing import Any

import numpy as np
import pandas as pd
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import tissue
from vivarium_eye_vessels.retina.tissue import Box

# What a bed is told of the tissue, as functions of places x and y (arrays of one shape,
# mm). A field gives one number for each place and a mask one truth value. A barrier
# gives how deep a place lies in the margin before what may not be entered (0 outside
# the margin, 1 and more where nothing may enter) and the unit vector that points out of
# it; an axis gives a unit vector whose sign does not matter and its coherence, from 0
# (no axis) to 1.
Field = Callable[[np.ndarray, np.ndarray], np.ndarray]
Mask = Callable[[np.ndarray, np.ndarray], np.ndarray]
Barrier = Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray, np.ndarray]]
Axis = Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray, np.ndarray]]

# The rules of a tip: the parameters by which a bed is grown and by which what growth
# leaves becomes a bed. A dictionary of parameters holds each under its name.
GROW_NAMES: tuple[str, ...] = (
    "step",
    "cell",
    "rounds",
    "lattice",
    "hard",
    "greatest_gap",
    "least_length",
    "drive",
    "response",
    "seed_c",
    "seed_dev_deg",
    "seed_dev_tight",
    "third",
    "third_angle_deg",
    "far",
    "far_even",
    "second_at",
    "second_dev_deg",
    "branch_least",
    "branch_mean",
    "branch_angle_deg",
    "branch_until",
    "room",
    "room_probes",
    "room_least",
    "room_most",
    "dive",
    "life",
    "reach",
    "cone_deg",
    "tip_reach",
    "own_after",
    "birth_clear",
    "last_reach",
    "align",
    "align_cross",
    "wobble_deg",
    "wobble_steps",
    "turn_cap_deg",
    "barrier_turn_deg",
    "rim_split",
    "tiny",
    "gather",
    "gather_power",
    "gather_reach",
    "widest_venous",
    "widest_arterial",
    "lumen_base",
    "lumen_sd",
    "ripple",
    "ripple_lengths",
    "ring_depth",
    "ring_warp",
)
# Those of them whose entry holds the values of the superficial, of the intermediate and
# of the deep bed one after the other: three numbers, or three pairs.
BY_BED: tuple[str, ...] = (
    "drive",
    "response",
    "seed_c",
    "seed_dev_deg",
    "third",
    "third_angle_deg",
    "far",
    "far_even",
    "branch_mean",
    "branch_angle_deg",
    "dive",
    "cone_deg",
    "align",
    "wobble_deg",
    "wobble_steps",
    "lumen_sd",
)
_PAIRS_BY_BED = ("third_angle_deg", "branch_angle_deg")
_BEDS = (1, 2, 3)


def rules(params: dict[str, Any], bed: int) -> dict[str, Any]:
    """The rules of a tip in one bed: every name of ``GROW_NAMES`` with its value in
    ``params``, and of a rule that differs between the beds (``BY_BED``) the value of
    ``bed`` alone, one number or one pair.

    ``params`` is a dictionary of parameters that holds the rules under their names,
    among whatever else it holds; ``bed`` is 1 for the superficial, 2 for the
    intermediate and 3 for the deep bed. A rule that the dictionary lacks, and a rule
    by bed that does not hold three values, is an error.
    """
    a_number = isinstance(bed, Integral) and not isinstance(bed, (bool, np.bool_))
    if not a_number or bed not in _BEDS:
        raise ValueError(
            "The beds that are grown are 1 (superficial), 2 (intermediate) and 3 (deep); "
            f"got {bed!r}."
        )
    if not isinstance(params, Mapping):
        raise ValueError(
            "The rules of a tip are taken out of a dictionary of parameters, which holds "
            f"each under its name; got {type(params).__name__}."
        )
    missing = [name for name in GROW_NAMES if name not in params]
    if missing:
        raise ValueError(f"The parameters lack these rules of a tip: {missing}.")
    of_bed: dict[str, Any] = {}
    for name in GROW_NAMES:
        value = params[name]
        if name in BY_BED:
            width = 2 if name in _PAIRS_BY_BED else 1
            listed = hasattr(value, "__len__") and not isinstance(value, (str, bytes, dict))
            if not listed or len(value) != 3 * width:
                raise ValueError(
                    f"The rule {name!r} holds {3 * width} numbers, those of the three beds "
                    f"one after the other; got {value!r}."
                )
            first = width * (bed - 1)
            value = value[first] if width == 1 else tuple(value[first : first + width])
        of_bed[name] = value
    return of_bed


##########################
# Lattices in the tissue #
##########################


def _checked_box(box: Box) -> Box:
    """The four numbers of a box, or an error that says what a box is."""
    try:
        numbers = all(isinstance(value, Real) for value in box)
        x0, x1, y0, y1 = (float(value) if numbers else math.nan for value in box)
    except (TypeError, ValueError):
        ordered = False
    else:
        ordered = all(map(math.isfinite, (x0, x1, y0, y1))) and x0 <= x1 and y0 <= y1
    if not ordered:
        raise ValueError(
            "A box is x0, x1, y0, y1 in mm: four finite numbers with x0 <= x1 and "
            f"y0 <= y1; got {box!r}."
        )
    return x0, x1, y0, y1


def _length(value: float, what: str) -> float:
    """A length above 0 as a number, or an error that says ``what`` it is."""
    a_number = isinstance(value, Real) and not isinstance(value, (bool, np.bool_))
    if not (a_number and 0.0 < value < math.inf):
        raise ValueError(f"{what} is a number above 0, got {value!r}.")
    return float(value)


def _lattice_points(
    key: np.uint64, stream: int, box: Box, pitch: float, jitter: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The cells (i, j) of a square lattice at absolute coordinates whose points can lie
    in ``box``, with one cell more on every side, and the point (x, y) of each. The
    cells stand in the order of i, then of j."""
    x0, x1, y0, y1 = _checked_box(box)
    pitch = _length(pitch, "The pitch of a lattice, in mm,")
    if not 0.0 <= jitter < math.inf:
        raise ValueError(
            f"The jitter of a lattice is a share of its pitch from 0 up, got {jitter!r}."
        )
    columns = np.arange(int(np.floor(x0 / pitch)) - 1, int(np.floor(x1 / pitch)) + 2)
    rows = np.arange(int(np.floor(y0 / pitch)) - 1, int(np.floor(y1 / pitch)) + 2)
    i, j = np.meshgrid(columns, rows, indexing="ij")
    i, j = i.ravel(), j.ravel()
    x = pitch * (i + 0.5 + jitter * (2 * tissue.hash01(key, stream, i, j, 0) - 1))
    y = pitch * (j + 0.5 + jitter * (2 * tissue.hash01(key, stream, i, j, 1) - 1))
    return i, j, x, y


def seeds(
    key: np.uint64,
    stream: int,
    box: Box,
    pitch: float,
    per_area: Field,
    hard: float,
    jitter: float = 0.45,
    greatest_gap: float = 0.0,
) -> dict[str, np.ndarray]:
    """Seeds of ``per_area(x, y)`` per mm^2 on a jittered square lattice at absolute
    coordinates: their places ``x`` and ``y``, the cells ``i`` and ``j`` of the lattice
    that they belong to, and their ``rank``.

    The point of a cell is a candidate when a hash of the cell is below what the
    density at the point asks for. A candidate keeps others away as far as its gap,
    ``hard`` over the root of the density at its point, held at ``greatest_gap`` mm
    where that is above 0: two candidates clash when they are nearer than half the sum
    of their gaps, and a candidate goes when it clashes with one of higher rank (another
    hash of its cell), whether or not that one stays itself. So no candidate reads the
    tissue beyond its own gap and that of a neighbour, and the seeds of a box are those
    of a larger box, as far as they lie farther inside the lattice of the box than the
    largest gap. More candidates are drawn than seeds are asked for, by as much as the
    clash takes; ``hard`` is below 0.564, where it would take them all.

    The largest gap has a bound only with ``greatest_gap``: two candidates that clash
    are then nearer to each other than that, whatever the density. Without it (0, the
    rule as the pattern of the beds was built) the gap grows without limit where the
    density fades (a density below 1e-9 per mm^2 is taken as that, which with ``hard``
    0.45 is a gap of 14,230 mm), and one candidate where next to nothing is asked takes
    candidates of lower rank out millimetres away: the seeds of a box then hang on
    whether its lattice holds that candidate. Where a gap is held, the clash takes
    fewer candidates than were drawn for it, and more seeds stand than the density
    asks for: at the most as many as were drawn, 1.59 times with ``hard`` 0.45.

    Every candidate that the clash leaves is returned, those of the cells one beyond
    ``box`` among them, in the order of the cells: i, then j. ``key`` is the key of
    the numbers (a bed), ``stream`` their use and ``pitch`` the pitch of the lattice in
    mm; the point of a cell lies up to ``jitter`` pitches from its middle in x and in y.
    """
    hard = _length(hard, "The share of its spacing that a seed keeps free (hard)")
    cover = np.pi * hard * hard
    if cover >= 1.0:
        raise ValueError(
            "Seeds that keep each other away as far as `hard` over the root of their "
            f"density leave no seed from hard = 0.564 on; got {hard!r}."
        )
    a_number = isinstance(greatest_gap, Real) and not isinstance(
        greatest_gap, (bool, np.bool_)
    )
    if not (a_number and 0.0 <= greatest_gap < math.inf):
        raise ValueError(
            "The greatest gap of a seed candidate (greatest_gap) is a finite number of 0 "
            f"mm or more, 0 for a gap that is not held; got {greatest_gap!r}."
        )
    i, j, x, y = _lattice_points(key, stream, box, pitch, jitter)
    asked = np.maximum(per_area(x, y), 0.0)
    drawn_per_seed = -np.log(1.0 - cover) / cover
    keep = tissue.hash01(key, stream, i, j, 2) < asked * drawn_per_seed * pitch * pitch
    i, j, x, y, asked = i[keep], j[keep], x[keep], y[keep], asked[keep]
    rank = tissue.hash01(key, stream, i, j, 3)
    gap = hard / np.sqrt(np.maximum(asked, 1e-9))
    if greatest_gap > 0.0:
        gap = np.minimum(gap, float(greatest_gap))
    stay = _unclashed(x, y, gap, rank)
    return dict(x=x[stay], y=y[stay], i=i[stay], j=j[stay], rank=rank[stay])


def _unclashed(x: np.ndarray, y: np.ndarray, gap: np.ndarray, rank: np.ndarray) -> np.ndarray:
    """Which of the points stay: a point goes when one of higher rank lies nearer than
    half the sum of the gaps of the two, whether or not that one stays itself."""
    stay = np.ones(len(x), bool)
    if len(x) > 1:
        pairs = cKDTree(np.column_stack([x, y])).query_pairs(
            float(gap.max()), output_type="ndarray"
        )
        if len(pairs):
            a, b = pairs[:, 0], pairs[:, 1]
            near = np.hypot(x[a] - x[b], y[a] - y[b]) < 0.5 * (gap[a] + gap[b])
            a, b = a[near], b[near]
            stay[a[rank[b] > rank[a]]] = False
            stay[b[rank[a] > rank[b]]] = False
    return stay


def lattice_places(
    key: np.uint64, stream: int, box: Box, pitch: float, jitter: float = 0.45
) -> dict[str, np.ndarray]:
    """Every point of a jittered square lattice at absolute coordinates whose cell can
    reach into ``box``: the places ``x`` and ``y``, their cells ``i`` and ``j`` and a
    ``rank``, a hash of the cell.

    The cells are those of :func:`seeds` for the same box and pitch, one beyond the box
    on every side, in the order of i, then j; with another stream the points are others.
    """
    i, j, x, y = _lattice_points(key, stream, box, pitch, jitter)
    return dict(x=x, y=y, i=i, j=j, rank=tissue.hash01(key, stream, i, j, 3))


##########
# Growth #
##########

# How a tip ended (``tip_end`` of what ``grow`` returns).
_ALIVE, _FUSED, _ENDED, _UNFUSED, _LEFT_THE_PLANE, _JOINED_THE_BED_ABOVE = 0, 1, 2, 3, 4, 5
# No tip: -1 is the tip of a node that stood before growth, so it cannot say "none"
# where tips are compared with the tips of nodes.
_NO_TIP = -9
# The life of a tip in a bed whose tips do not leave the plane.
_NO_END = np.iinfo(np.int64).max
# A tip whose step is barred tries these turns, in degrees, to one side first.
_WAYS_ROUND = (25.0, -25.0, 50.0, -50.0, 75.0, -75.0, 100.0, -100.0)

_WOBBLE = tissue.STREAMS["wobble"]
_BRANCH = tissue.STREAMS["branch"]

# What ``grow`` is given as tables: the names of each and the kind of its numbers.
_FIXED_NODES = dict(x=float, y=float, port=bool)
_FIXED_PIECES = dict(a=np.int64, b=np.int64)
_TIPS = dict(
    node=np.int64,
    name=np.uint64,
    hx=float,
    hy=float,
    across=bool,
    free=np.int64,
    arm=np.int64,
)
_SECOND = dict(x=float, y=float, rank=float, name=np.uint64, hx=float, hy=float, far=float)


def _table(
    given: dict[str, np.ndarray], kinds: dict[str, type], what: str
) -> dict[str, np.ndarray]:
    """The arrays of ``given`` under the names of ``kinds``, each as a new array of its
    kind, or an error that says what the table has to hold: these names and no other,
    one entry of each for every row, names as unsigned 64-bit numbers and counts as
    whole numbers."""
    if set(given) != set(kinds):
        raise ValueError(
            f"{what} are given as arrays under the names {sorted(kinds)}; "
            f"got {sorted(given)}."
        )
    table = {}
    for name, kind in kinds.items():
        column = np.asarray(given[name])
        if kind is np.uint64 and column.dtype != np.uint64:
            raise TypeError(
                f"{what}: {name!r} holds names that a hash made, as an array of the type "
                f"uint64; got an array of the type {column.dtype}."
            )
        if kind is np.int64 and column.dtype.kind not in "iu":
            raise ValueError(
                f"{what}: {name!r} holds whole numbers; got an array of the type "
                f"{column.dtype}."
            )
        table[name] = np.array(column, dtype=kind)
    lengths = {name: column.shape for name, column in table.items()}
    if any(column.ndim != 1 for column in table.values()) or len(set(lengths.values())) > 1:
        raise ValueError(
            f"{what} have one entry under every name for each of them; got the shapes "
            f"{lengths}."
        )
    return table


def _standing(
    fixed: dict[str, np.ndarray], tips: dict[str, np.ndarray]
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray], dict[str, np.ndarray]]:
    """What stands before the first round, as tables: the fixed nodes, the vessels
    between them and the tips, or an error where a vessel or a tip names a node that
    is not there."""
    names = set(_FIXED_NODES) | set(_FIXED_PIECES)
    if set(fixed) != names:
        raise ValueError(
            "What stands before growth (fixed) is given as arrays under the names "
            f"{sorted(names)}; got {sorted(fixed)}."
        )
    nodes = _table(
        {name: fixed[name] for name in _FIXED_NODES},
        _FIXED_NODES,
        "The nodes that stand before growth (fixed)",
    )
    vessels = _table(
        {name: fixed[name] for name in _FIXED_PIECES},
        _FIXED_PIECES,
        "The vessels that stand before growth (fixed)",
    )
    given = _table(tips, _TIPS, "The tips of a bed (tips)")
    count = len(nodes["x"])
    for what, numbers in (
        ("a vessel that stands before growth", np.concatenate([vessels["a"], vessels["b"]])),
        ("a tip", given["node"]),
    ):
        if len(numbers) and not (0 <= numbers.min() and numbers.max() < count):
            raise ValueError(
                f"The node of {what} is one of the {count} nodes that stand before growth, "
                f"numbered from 0; got numbers from {numbers.min()} to {numbers.max()}."
            )
    return nodes, vessels, given


@dataclass(frozen=True)
class _TipRules:
    """The rules that growth itself reads, as the numbers it computes with."""

    step: float
    cell: float
    rounds: int
    reach: float
    cos_cone: float
    tip_reach: float
    own_after: int
    birth_clear: float
    last_reach: float
    align: float
    align_cross: float
    wobble: float
    wobble_steps: int
    turn_cap: float
    barrier_turn: float
    rim_split: float
    branch_least: int
    branch_mean: float
    branch_angle_deg: tuple[float, float]
    branch_until: int
    room_probes: tuple[float, ...]
    room_least: float
    room_most: float
    second_at: int
    dive: bool
    life: tuple[int, int]


def _rule(rules: dict[str, Any], name: str) -> Any:
    """A rule of one bed as it is given, or an error where the rules lack it."""
    if name not in rules:
        raise ValueError(f"Growth lacks the rule {name!r} of a tip.")
    return rules[name]


def _rule_number(
    rules: dict[str, Any], name: str, above: float = -math.inf, least: float = -math.inf
) -> float:
    """A rule that is one finite number: above a bound where it has one, or of a least
    value or more."""
    value = _rule(rules, name)
    a_number = isinstance(value, Real) and not isinstance(value, (bool, np.bool_))
    if not (a_number and above < value < math.inf and value >= least):
        bound = "" if above == -math.inf else f" above {above:g}"
        bound = bound if least == -math.inf else f" of {least:g} or more"
        raise ValueError(
            f"The rule {name!r} of a tip is one finite number{bound} in the rules of "
            f"one bed, got {value!r}."
        )
    return float(value)


def _rule_count(rules: dict[str, Any], name: str, value: Any, least: int = 0) -> int:
    """One whole number of a rule that counts, from ``least`` up."""
    try:
        whole = operator.index(value)
    except TypeError:
        whole = least - 1
    if isinstance(value, (bool, np.bool_)) or whole < least:
        raise ValueError(
            f"The rule {name!r} of a tip counts in whole numbers from {least} up, "
            f"got {_rule(rules, name)!r}."
        )
    return whole


def _rule_numbers(
    rules: dict[str, Any], name: str, length: int | None = None
) -> tuple[Any, ...]:
    """A rule that is a list: of ``length`` values, or of one or more."""
    value = _rule(rules, name)
    listed = hasattr(value, "__len__") and not isinstance(value, (str, bytes, dict))
    if not listed or len(value) == 0 or (length is not None and len(value) != length):
        many = "one number or more" if length is None else f"{length} numbers"
        raise ValueError(
            f"The rule {name!r} of a tip holds {many} in the rules of one bed, "
            f"got {value!r}."
        )
    return tuple(value)


def _rule_pair(rules: dict[str, Any], name: str) -> tuple[float, float]:
    """A rule that is two finite numbers."""
    first, second = _rule_numbers(rules, name, 2)
    for value in (first, second):
        a_number = isinstance(value, Real) and not isinstance(value, (bool, np.bool_))
        if not (a_number and math.isfinite(value)):
            raise ValueError(
                f"The rule {name!r} of a tip holds 2 finite numbers in the rules of one "
                f"bed, got {rules[name]!r}."
            )
    return float(first), float(second)


def _tip_rules(rules: dict[str, Any]) -> _TipRules:
    """The rules of one bed as growth reads them, or an error that names the rule that
    it cannot use: one that is no rule of a tip, one that is missing, one that is not
    what it has to be."""
    unknown = sorted(set(rules) - set(GROW_NAMES))
    if unknown:
        raise ValueError(
            f"No rules of a tip: {unknown}. Growth takes the rules of one bed, as "
            f"rules(params, bed) gives them; beds.GROW_NAMES has: {sorted(GROW_NAMES)}."
        )

    def number(name: str, above: float = -math.inf) -> float:
        return _rule_number(rules, name, above)

    def count(name: str, least: int = 0) -> int:
        return _rule_count(rules, name, _rule(rules, name), least)

    dive = _rule(rules, "dive")
    if isinstance(dive, (bool, np.bool_)) or dive not in (0, 1):
        raise ValueError(f"The rule 'dive' of a tip is a switch, 0 or 1, got {dive!r}.")
    shortest, longest = (
        _rule_count(rules, "life", steps) for steps in _rule_numbers(rules, "life", 2)
    )
    least, most = (float(angle) for angle in _rule_numbers(rules, "branch_angle_deg", 2))
    room_least, room_most = number("room_least", above=0.0), number("room_most", above=0.0)
    if shortest > longest or room_least > room_most:
        raise ValueError(
            "The rules 'life' and 'room_least', 'room_most' of a tip hold the least and "
            f"then the greatest; got {rules['life']!r} and {room_least!r}, {room_most!r}."
        )
    return _TipRules(
        step=number("step", above=0.0),
        cell=number("cell", above=0.0),
        rounds=count("rounds"),
        reach=number("reach", above=0.0),
        cos_cone=np.cos(np.deg2rad(number("cone_deg"))),
        tip_reach=number("tip_reach"),
        own_after=count("own_after"),
        birth_clear=number("birth_clear"),
        last_reach=number("last_reach"),
        align=number("align"),
        align_cross=number("align_cross"),
        wobble=np.deg2rad(number("wobble_deg")),
        wobble_steps=count("wobble_steps", least=1),
        turn_cap=np.deg2rad(number("turn_cap_deg")),
        barrier_turn=np.deg2rad(number("barrier_turn_deg")),
        rim_split=number("rim_split"),
        branch_least=count("branch_least"),
        branch_mean=number("branch_mean"),
        branch_angle_deg=(least, most),
        branch_until=count("branch_until"),
        room_probes=tuple(float(share) for share in _rule_numbers(rules, "room_probes")),
        room_least=room_least,
        room_most=room_most,
        second_at=count("second_at"),
        dive=bool(dive),
        life=(shortest, longest),
    )


class _Occupancy:
    """A square lattice of cells at absolute coordinates that holds at most one node
    per cell, over a box and a border of ``pad`` cells about it.

    Nothing is ever entered into the border: a node beyond the box is entered into the
    nearest cell on the edge of the box, so that the cells about every node can be
    read without asking where the lattice ends.
    """

    def __init__(self, box: Box, cell: float, pad: int) -> None:
        x0, x1, y0, y1 = box
        self.cell, self.pad = cell, pad
        self.first_column, self.first_row = int(np.floor(x0 / cell)), int(np.floor(y0 / cell))
        columns = int(np.floor(x1 / cell)) - self.first_column + 1
        rows = int(np.floor(y1 / cell)) - self.first_row + 1
        self.shape = (rows + 2 * pad, columns + 2 * pad)
        self.node = np.full(self.shape, -1, np.int64)

    def index(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Row and column of the cell that takes each place: its own cell, or the
        nearest cell on the edge of the box for a place beyond it."""
        column = np.floor(x / self.cell).astype(np.int64) - self.first_column + self.pad
        row = np.floor(y / self.cell).astype(np.int64) - self.first_row + self.pad
        return (
            np.clip(row, self.pad, self.shape[0] - self.pad - 1),
            np.clip(column, self.pad, self.shape[1] - self.pad - 1),
        )

    def write(
        self, x: np.ndarray, y: np.ndarray, nodes: np.ndarray, rank: np.ndarray
    ) -> None:
        """Enter one batch of nodes. Of those that fall into one cell the one of the
        highest rank stays, and it takes the place of what the cell held."""
        by_rank = np.argsort(rank, kind="stable")
        row, column = self.index(x[by_rank], y[by_rank])
        self.node[row, column] = nodes[by_rank]

    def about(self, x: np.ndarray, y: np.ndarray, cells: int) -> np.ndarray:
        """The nodes in the square of 2 ``cells`` + 1 cells a side about the cell of
        each place, (n, cells of the square), row after row and -1 for an empty cell."""
        row, column = self.index(x, y)
        offsets = np.arange(-cells, cells + 1)
        rows, columns = (
            grid.ravel() for grid in np.meshgrid(offsets, offsets, indexing="ij")
        )
        return self.node[row[:, None] + rows[None, :], column[:, None] + columns[None, :]]


def _no(kind: type = float) -> Any:
    """A column of a table that has no rows yet."""
    return field(default_factory=lambda: np.zeros(0, kind))


@dataclass
class _Growth:
    """A bed while it grows: what it reads, and its nodes, tips and pieces in the
    order of their creation."""

    rules: _TipRules
    occupancy: _Occupancy
    axis: Axis
    barrier: Barrier
    side_room: Field
    # where the bed below stands, in a bed whose tips may leave the plane; else None
    below: Mask | None
    rim: Barrier | None
    rise: Mask | None
    stop: Mask | None
    # the nodes: place; the tip that made it (-1: none did), the number of the step of
    # that tip and the round; whether a fusion with it may run through what is barred
    x: np.ndarray = _no()
    y: np.ndarray = _no()
    node_tip: np.ndarray = _no(np.int64)
    node_step: np.ndarray = _no(np.int64)
    node_round: np.ndarray = _no(np.int64)
    port: np.ndarray = _no(bool)
    # the tips: name; the node at the end; heading; steps taken; alive; born across the
    # axis; steps left for which it may run inside what is barred; steps left that are a
    # vessel of its pathway; where it was born
    name: np.ndarray = _no(np.uint64)
    end: np.ndarray = _no(np.int64)
    hx: np.ndarray = _no()
    hy: np.ndarray = _no()
    age: np.ndarray = _no(np.int64)
    alive: np.ndarray = _no(bool)
    across: np.ndarray = _no(bool)
    free: np.ndarray = _no(np.int64)
    arm: np.ndarray = _no(np.int64)
    born: np.ndarray = _no(np.int64)
    born_x: np.ndarray = _no()
    born_y: np.ndarray = _no()
    # steps since its last branch; the count of them at which the next is due; branches
    since: np.ndarray = _no(np.int64)
    due: np.ndarray = _no(np.int64)
    branches: np.ndarray = _no(np.int64)
    # the tip it left as a branch; that tip while it may not fuse with it; the tip that
    # joined its end last, and the one before
    parent: np.ndarray = _no(np.int64)
    shuns: np.ndarray = _no(np.int64)
    joined: np.ndarray = _no(np.int64)
    joined_before: np.ndarray = _no(np.int64)
    # the weight of its own turns; its rank; the steps of its life; how it ended
    gain: np.ndarray = _no()
    rank: np.ndarray = _no()
    life: np.ndarray = _no(np.int64)
    how_ended: np.ndarray = _no(np.int64)
    # the pieces, batch after batch: first node, second node, the tip that made them
    # (-1 for a vessel that stood before growth), whether they are steps of an arm
    pieces: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = field(
        default_factory=list
    )
    far_places: int = 0


def _rotate(
    hx: np.ndarray, hy: np.ndarray, angle: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The vectors (hx, hy) turned by ``angle``."""
    cosine, sine = np.cos(angle), np.sin(angle)
    return hx * cosine - hy * sine, hx * sine + hy * cosine


def _signed_angle(
    hx: np.ndarray, hy: np.ndarray, gx: np.ndarray, gy: np.ndarray
) -> np.ndarray:
    """The angle by which (hx, hy) has to turn to point along (gx, gy)."""
    return np.arctan2(hx * gy - hy * gx, hx * gx + hy * gy)


def _life(rules: _TipRules, names: np.ndarray) -> np.ndarray:
    """The steps after which each tip leaves the plane if it has met no vessel."""
    shortest, longest = rules.life
    share = tissue.hash01(names, _BRANCH, 77)
    return (shortest + np.floor(share * (longest - shortest + 1))).astype(np.int64)


def _branch_due(rules: _TipRules, names: np.ndarray, number: np.ndarray) -> np.ndarray:
    """The steps that each tip takes before its branch ``number``: the least, and
    beyond it a number with an exponential distribution about the mean."""
    share = tissue.hash01(names, _BRANCH, number, 0)
    beyond = max(rules.branch_mean - rules.branch_least, 0.0)
    return (rules.branch_least + np.floor(-np.log(1.0 - share) * beyond)).astype(np.int64)


def _own_turn(rules: _TipRules, names: np.ndarray, age: np.ndarray) -> np.ndarray:
    """The turn that is a tip's own at its step ``age``: a smooth course through one
    hashed normal number every ``wobble_steps`` steps."""
    knot = age // rules.wobble_steps
    share = (age % rules.wobble_steps) / rules.wobble_steps
    share = share * share * (3 - 2 * share)
    before = tissue.hash_normal(names, _WOBBLE, knot)
    after = tissue.hash_normal(names, _WOBBLE, knot + 1)
    return rules.wobble * ((1 - share) * before + share * after)


def _add_nodes(
    growth: _Growth,
    x: np.ndarray,
    y: np.ndarray,
    tip: np.ndarray,
    step: np.ndarray,
    number: int,
) -> np.ndarray:
    """Put new nodes behind those that stand; their numbers."""
    first, count = len(growth.x), len(x)
    growth.x, growth.y = np.concatenate([growth.x, x]), np.concatenate([growth.y, y])
    growth.node_tip = np.concatenate([growth.node_tip, tip])
    growth.node_step = np.concatenate([growth.node_step, step])
    growth.node_round = np.concatenate([growth.node_round, np.full(count, number, np.int64)])
    growth.port = np.concatenate([growth.port, np.zeros(count, bool)])
    return np.arange(first, first + count)


def _add_tips(
    growth: _Growth,
    name: np.ndarray,
    end: np.ndarray,
    hx: np.ndarray,
    hy: np.ndarray,
    across: np.ndarray,
    free: np.ndarray,
    arm: np.ndarray,
    parent: np.ndarray | None = None,
) -> None:
    """Put new tips behind those that stand, each at the node ``end`` at which it is
    born. A tip with a ``parent`` is a branch: its first branch is due two steps later,
    and it does not fuse with the tip it left until it is three steps old."""
    g, rules, count = growth, growth.rules, len(name)
    none = np.full(count, -1, np.int64)
    leaves = g.below is not None
    life = _life(rules, name) + free + arm if leaves else np.full(count, _NO_END, np.int64)
    late = 0 if parent is None else 2
    new = dict(
        name=name,
        end=end,
        hx=hx,
        hy=hy,
        age=np.zeros(count, np.int64),
        alive=np.ones(count, bool),
        across=across,
        free=free,
        arm=arm,
        born=end,
        born_x=g.x[end],
        born_y=g.y[end],
        since=np.zeros(count, np.int64),
        due=_branch_due(rules, name, np.zeros(count, np.int64)) + late,
        branches=np.zeros(count, np.int64),
        parent=none if parent is None else parent,
        shuns=np.full(count, _NO_TIP, np.int64) if parent is None else parent,
        joined=np.full(count, _NO_TIP, np.int64),
        joined_before=np.full(count, _NO_TIP, np.int64),
        gain=0.6 + 0.8 * tissue.hash01(name, _WOBBLE, 7),
        rank=tissue.hash01(name, tissue.STREAMS["rank"], 1),
        life=life,
        how_ended=np.full(count, _ALIVE, np.int64),
    )
    for column, values in new.items():
        setattr(g, column, np.concatenate([getattr(g, column), values]))


def _found(
    growth: _Growth, act: np.ndarray, radius: float, cone: bool
) -> tuple[np.ndarray, np.ndarray]:
    """For each of the tips ``act`` the nearest node within ``radius`` that it can fuse
    with (-1 for none), and whether that node is the end of a live tip whose heading is
    not opposed to its own.

    The nodes are those of the cells of the occupancy within the reach of the filopodia
    about the cell of the tip. With ``cone`` a node counts only in front of the tip,
    unless it is the end of a live tip within ``tip_reach``. Of two nodes at one
    distance the first in the order of the cells is taken, row after row. A fusion may
    not run through what is barred, measured at its middle, unless it ends at a port
    or the tip has free steps: then the second nearest is tried, and no third.
    """
    g, rules = growth, growth.rules
    px, py = g.x[g.end[act]], g.y[g.end[act]]
    nodes = g.occupancy.about(px, py, int(np.ceil(rules.reach / rules.cell)))
    its_tip = g.node_tip[nodes]
    any_tip = np.maximum(its_tip, 0)
    node_x, node_y = g.x[nodes], g.y[nodes]
    to_x, to_y = node_x - px[:, None], node_y - py[:, None]
    apart2 = to_x * to_x + to_y * to_y
    age, me = g.age[act][:, None], act[:, None]

    ok = (nodes >= 0) & (apart2 <= radius * radius) & (age > 0)
    # not its own last steps
    ok &= ~((its_tip == me) & (g.node_step[nodes] > age - rules.own_after))
    # not the tip it left, while it is young; nor a young branch of its own
    ok &= its_tip != g.shuns[act][:, None]
    ok &= ~((its_tip >= 0) & (g.parent[any_tip] == me) & (g.age[any_tip] <= 3))
    # not the last three nodes of a tip that joined its end
    last_nodes = g.node_step[nodes] >= g.age[any_tip] - 2
    joined = (its_tip == g.joined[act][:, None]) | (its_tip == g.joined_before[act][:, None])
    ok &= ~(last_nodes & joined)
    # not the place where it was born; nor, while it is young, a tip born at the same node
    from_birth2 = (node_x - g.born_x[act][:, None]) ** 2 + (
        node_y - g.born_y[act][:, None]
    ) ** 2
    ok &= from_birth2 >= rules.birth_clear**2
    ok &= ~((its_tip >= 0) & (g.born[any_tip] == g.born[act][:, None]) & (age <= 3))
    ahead = to_x * g.hx[act][:, None] + to_y * g.hy[act][:, None]
    in_cone = ahead >= rules.cos_cone * np.sqrt(apart2) if cone else np.ones(ok.shape, bool)
    # the end of another tip that is alive and has taken a step: this tip has the lower
    # rank, or the two head against each other
    of_a_tip = its_tip >= 0
    other = np.where(of_a_tip, its_tip, 0)
    live_end = of_a_tip & g.alive[other] & (g.end[other] == nodes) & (g.age[other] > 0)
    opposed = (g.hx[act][:, None] * g.hx[other] + g.hy[act][:, None] * g.hy[other]) < -0.5
    lower = g.rank[act][:, None] < g.rank[other]
    near_tip = apart2 <= rules.tip_reach * rules.tip_reach
    ok &= np.where(live_end, (lower | opposed) & (in_cone | near_tip), in_cone)

    apart2 = np.where(ok, apart2, np.inf)
    nearest = np.argmin(apart2, axis=1)
    every = np.arange(len(act))
    found = np.where(np.isfinite(apart2[every, nearest]), nodes[every, nearest], -1)
    into_tip = live_end[every, nearest] & ~opposed[every, nearest]

    has = np.flatnonzero(found >= 0)
    if len(has):
        middle = 0.5 * (px[has] + g.x[found[has]]), 0.5 * (py[has] + g.y[found[has]])
        depth, _, _ = growth.barrier(*middle)
        bad = has[(depth >= 1.0) & ~g.port[found[has]] & (g.free[act[has]] <= 0)]
        if len(bad):
            apart2[bad, nearest[bad]] = np.inf
            next_nearest = np.argmin(apart2[bad], axis=1)
            reached = np.isfinite(apart2[bad, next_nearest])
            second = np.where(reached, nodes[bad, next_nearest], -1)
            if reached.any():
                tried = bad[reached]
                node = second[reached]
                middle = 0.5 * (px[tried] + g.x[node]), 0.5 * (py[tried] + g.y[node])
                depth, _, _ = growth.barrier(*middle)
                second[np.flatnonzero(reached)[~((depth < 1.0) | g.port[node])]] = -1
            found[bad] = second
            into_second = live_end[bad, next_nearest] & ~opposed[bad, next_nearest]
            into_tip[bad] = np.where(second >= 0, into_second, False)
    return found, into_tip


def _fuse(growth: _Growth, tips: np.ndarray, nodes: np.ndarray, into_tip: np.ndarray) -> None:
    """Each of ``tips`` makes a piece from its end to its node and ends. A live tip
    whose end was joined remembers who joined it, so that it does not fuse back: of
    several the one of the highest rank, and the one it remembered before as well."""
    g = growth
    g.pieces.append((g.end[tips], nodes.astype(np.int64), tips, g.arm[tips] > 0))
    g.alive[tips] = False
    g.how_ended[tips] = _FUSED
    if into_tip.any():
        joining, joined_node = tips[into_tip], nodes[into_tip]
        by_rank = np.argsort(g.rank[joining], kind="stable")
        joining, joined_tip = joining[by_rank], g.node_tip[joined_node[by_rank]]
        g.joined_before[joined_tip] = g.joined[joined_tip]
        g.joined[joined_tip] = joining


def _fuse_or_end(growth: _Growth, tips: np.ndarray, below: Mask | None) -> None:
    """Tips that cannot go on: each fuses with the nearest node that its filopodia
    reach in any direction, or ends where it stands. With ``below``, one that ends
    where the bed below stands, and has taken a step, has left the plane."""
    g = growth
    found, into_tip = _found(g, tips, g.rules.reach, cone=False)
    has = found >= 0
    if has.any():
        _fuse(g, tips[has], found[has], into_tip[has])
    lost = tips[~has]
    g.alive[lost] = False
    g.how_ended[lost] = _ENDED
    if below is not None and len(lost):
        stands = below(g.x[g.end[lost]], g.y[g.end[lost]])
        g.how_ended[lost[stands & (g.age[lost] > 0)]] = _LEFT_THE_PLANE


def _second_wave(growth: _Growth, second: dict[str, np.ndarray]) -> int:
    """Tissue that is still far from every vessel sends out tips. Returns how many
    places did.

    A cell of the occupancy is supplied when it holds a node or is barred; what is
    barred is asked at one corner of every second cell and holds for the four cells
    about that corner. A place is far when the nearest supplied cell is farther from its
    cell than its own distance. Of two far places nearer than half the sum of their
    distances the one of lower rank goes. A far place becomes a node and sends one tip
    along its heading and one against it.
    """
    g, lattice = growth, growth.occupancy
    empty = lattice.node < 0
    row, column = np.meshgrid(
        np.arange(lattice.shape[0]), np.arange(lattice.shape[1]), indexing="ij"
    )
    cell_row = row + lattice.first_row - lattice.pad
    cell_column = column + lattice.first_column - lattice.pad
    even = ((cell_row % 2) == 0) & ((cell_column % 2) == 0)
    corner_y = (cell_row[even] + 1.0) * lattice.cell
    corner_x = (cell_column[even] + 1.0) * lattice.cell
    depth, _, _ = growth.barrier(corner_x, corner_y)
    barred_row, barred_column = row[even][depth >= 1.0], column[even][depth >= 1.0]
    for down in (0, 1):
        for right in (0, 1):
            empty[
                np.minimum(barred_row + down, lattice.shape[0] - 1),
                np.minimum(barred_column + right, lattice.shape[1] - 1),
            ] = False
    to_supplied = ndimage.distance_transform_edt(empty) * lattice.cell
    far = np.flatnonzero(to_supplied[lattice.index(second["x"], second["y"])] > second["far"])
    if len(far) > 1:
        stay = _unclashed(
            second["x"][far], second["y"][far], second["far"][far], second["rank"][far]
        )
        far = far[stay]
    count = len(far)
    if count == 0:
        return 0
    none = np.full(count, -1, np.int64)
    nodes = _add_nodes(
        g, second["x"][far], second["y"][far], none, np.zeros(count, np.int64), 0
    )
    lattice.write(g.x[nodes], g.y[nodes], nodes, second["rank"][far])
    twice = np.concatenate([far, far])
    way = np.concatenate([np.ones(count), -np.ones(count)])
    arm = np.concatenate([np.zeros(count, np.int64), np.ones(count, np.int64)])
    _add_tips(
        g,
        name=tissue.hash_u64(second["name"][twice], _BRANCH, arm, 5),
        end=np.concatenate([nodes, nodes]),
        hx=way * second["hx"][twice],
        hy=way * second["hy"][twice],
        across=np.zeros(2 * count, bool),
        free=np.zeros(2 * count, np.int64),
        arm=np.zeros(2 * count, np.int64),
    )
    return count


def _fuse_with_what_is_found(growth: _Growth, act: np.ndarray) -> np.ndarray:
    """A tip whose filopodia find a node in front of it fuses with it. Returns the
    tips that found none."""
    found, into_tip = _found(growth, act, growth.rules.reach, cone=True)
    has = found >= 0
    if has.any():
        _fuse(growth, act[has], found[has], into_tip[has])
    return act[~has]


def _leave_at_the_end_of_life(growth: _Growth, act: np.ndarray) -> np.ndarray:
    """A tip whose life is over leaves the plane where the bed below stands. Returns
    the tips that stay."""
    g = growth
    if g.below is None or len(act) == 0:
        return act
    over = np.flatnonzero(g.age[act] >= g.life[act])
    if len(over) == 0:
        return act
    over = over[g.below(g.x[g.end[act[over]]], g.y[g.end[act[over]]])]
    g.alive[act[over]] = False
    g.how_ended[act[over]] = _LEFT_THE_PLANE
    stays = np.ones(len(act), bool)
    stays[over] = False
    return act[stays]


def _turned(
    growth: _Growth, act: np.ndarray, px: np.ndarray, py: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The new headings of the tips ``act``, which stand at (px, py): each leans to the
    axis of its place by a share of the angle between them, takes the turn that is its
    own, and in the margin of what may not be entered turns along the edge."""
    g, rules = growth, growth.rules
    hx, hy = g.hx[act], g.hy[act]
    ux, uy, coherence = growth.axis(px, py)
    side = np.where(hx * ux + hy * uy < 0, -1.0, 1.0)
    to_axis = _signed_angle(hx, hy, side * ux, side * uy)
    align = np.where(g.across[act], rules.align_cross, rules.align)
    turn = align * coherence * to_axis + g.gain[act] * _own_turn(
        rules, g.name[act], g.age[act]
    )
    depth, out_x, out_y = growth.barrier(px, py)
    in_margin = (depth > 0) & (g.free[act] <= 0)
    if in_margin.any():
        # along the edge on the side to which the tip heads, and out of the margin the
        # more the deeper it stands
        side = np.where(hx * out_y - hy * out_x >= 0, 1.0, -1.0)
        along_x, along_y = side * out_y, -side * out_x
        outward = np.clip(2.0 * depth - 1.0, 0.0, 1.5)
        to_x, to_y = along_x + outward * out_x, along_y + outward * out_y
        share = np.minimum(1.0, 1.5 * depth)
        away = np.clip(
            _signed_angle(hx, hy, to_x, to_y), -rules.barrier_turn, rules.barrier_turn
        )
        turn = np.where(in_margin, (1 - share) * turn + away * share, turn)
    turn = np.clip(turn, -rules.turn_cap, rules.turn_cap)
    return _rotate(hx, hy, turn)


def _step(
    growth: _Growth,
    act: np.ndarray,
    px: np.ndarray,
    py: np.ndarray,
    hx: np.ndarray,
    hy: np.ndarray,
) -> tuple[np.ndarray, ...]:
    """Where the tips ``act`` step to. A tip without free steps whose step is barred
    ends at a seam, fusing with a node in reach if there is one; elsewhere it tries to
    pass beside what is barred, and fuses or ends if it cannot. Returns the tips that
    step, their new ends (x, y), their headings and how deep the new ends lie in the
    margin of what is barred."""
    g, step = growth, growth.rules.step
    qx, qy = px + step * hx, py + step * hy
    depth, _, _ = growth.barrier(qx, qy)
    stuck = (depth >= 1.0) & (g.free[act] <= 0)
    if growth.stop is not None and stuck.any():
        barred = np.flatnonzero(stuck)
        at_seam = barred[growth.stop(qx[barred], qy[barred])]
        if len(at_seam):
            _fuse_or_end(g, act[at_seam], below=None)
            on = np.ones(len(act), bool)
            on[at_seam] = False
            act, px, py, qx, qy, hx, hy, depth, stuck = (
                values[on] for values in (act, px, py, qx, qy, hx, hy, depth, stuck)
            )
    if stuck.any():
        first = np.where(tissue.hash01(g.name[act], _WOBBLE, g.age[act], 9) < 0.5, 1.0, -1.0)
        for angle in _WAYS_ROUND:
            barred = np.flatnonzero(stuck)
            if len(barred) == 0:
                break
            try_x, try_y = _rotate(hx[barred], hy[barred], np.deg2rad(angle) * first[barred])
            to_x, to_y = px[barred] + step * try_x, py[barred] + step * try_y
            depth_there, _, _ = growth.barrier(to_x, to_y)
            free = depth_there < 1.0
            passing = barred[free]
            hx[passing], hy[passing] = try_x[free], try_y[free]
            qx[passing], qy[passing] = to_x[free], to_y[free]
            depth[passing] = depth_there[free]
            stuck[passing] = False
    if stuck.any():
        _fuse_or_end(g, act[stuck], below=g.below)
        on = ~stuck
        act, qx, qy, hx, hy, depth = (values[on] for values in (act, qx, qy, hx, hy, depth))
    return act, qx, qy, hx, hy, depth


def _lay(
    growth: _Growth,
    act: np.ndarray,
    qx: np.ndarray,
    qy: np.ndarray,
    hx: np.ndarray,
    hy: np.ndarray,
    depth: np.ndarray,
    number: int,
) -> None:
    """Every tip of ``act`` makes a node at its new end and a piece to it, and the new
    nodes are entered into the occupancy as one batch. A tip that has used its free
    steps and still stands in what is barred ends."""
    g = growth
    nodes = _add_nodes(g, qx, qy, act, g.age[act] + 1, number)
    g.pieces.append((g.end[act], nodes, act, g.arm[act] > 0))
    g.end[act], g.hx[act], g.hy[act] = nodes, hx, hy
    g.age[act] += 1
    g.since[act] += 1
    g.arm[act] = np.maximum(g.arm[act] - 1, 0)
    g.free[act] = np.where(depth < 1.0, 0, np.maximum(g.free[act] - 1, 0))
    late = act[(g.free[act] <= 0) & (depth >= 1.0)]
    g.alive[late] = False
    g.how_ended[late] = _ENDED
    g.occupancy.write(qx, qy, nodes, g.rank[act])


def _arrive_at_the_inner_edge(
    growth: _Growth, act: np.ndarray, qx: np.ndarray, qy: np.ndarray
) -> None:
    """A tip whose new end lies deep enough in the margin of the inner edge of its bed
    ends there: it has joined the bed above where a vessel of that bed is in reach."""
    g = growth
    if g.rim is None:
        return
    there = np.flatnonzero(g.alive[act] & (g.free[act] <= 0))
    if len(there):
        depth, _, _ = g.rim(qx[there], qy[there])
        there = there[depth >= g.rules.rim_split]
    if len(there) and g.rise is not None:
        up = g.rise(qx[there], qy[there])
        g.alive[act[there[up]]] = False
        g.how_ended[act[there[up]]] = _JOINED_THE_BED_ABOVE
        there = there[~up]
    g.alive[act[there]] = False
    g.how_ended[act[there]] = _ENDED


def _branch(growth: _Growth, act: np.ndarray) -> None:
    """A tip whose next branch is due sends it out where its side is free: no node but
    its own in the cells about three probes along the direction of the branch, and the
    first probe well outside what is barred. Without room it asks again two steps on."""
    g, rules = growth, growth.rules
    asks = act[g.alive[act] & (g.since[act] >= g.due[act]) & (g.free[act] <= 0)]
    if len(asks) == 0:
        return
    side = np.where(
        tissue.hash01(g.name[asks], _BRANCH, g.branches[asks], 1) < 0.5, 1.0, -1.0
    )
    least, most = rules.branch_angle_deg
    share = tissue.hash01(g.name[asks], _BRANCH, g.branches[asks], 2)
    angle = np.deg2rad(least + (most - least) * share) * side
    hx, hy = _rotate(g.hx[asks], g.hy[asks], angle)
    x, y = g.x[g.end[asks]], g.y[g.end[asks]]
    room = np.clip(g.side_room(x, y), rules.room_least, rules.room_most)
    probes = [share * room for share in rules.room_probes]
    clear = np.ones(len(asks), bool)
    for probe in probes:
        nodes = g.occupancy.about(x + probe * hx, y + probe * hy, 1)
        clear &= ((nodes < 0) | (g.node_tip[nodes] == asks[:, None])).all(axis=1)
    depth, _, _ = g.barrier(x + probes[0] * hx, y + probes[0] * hy)
    clear &= depth < 0.5
    g.due[asks[~clear]] += 2
    parents, hx, hy = asks[clear], hx[clear], hy[clear]
    if len(parents) == 0:
        return
    none = np.zeros(len(parents), np.int64)
    _add_tips(
        g,
        name=tissue.hash_u64(g.name[parents], _BRANCH, g.branches[parents], 3),
        end=g.end[parents],
        hx=hx,
        hy=hy,
        across=np.ones(len(parents), bool),
        free=none,
        arm=none,
        parent=parents,
    )
    g.branches[parents] += 1
    g.since[parents] = 0
    g.due[parents] = _branch_due(rules, g.name[parents], g.branches[parents])


def _round(growth: _Growth, act: np.ndarray, number: int) -> None:
    """One round of the tips ``act``: fusions, the end of life, the turn, the step, the
    inner edge, branches."""
    g = growth
    act = _fuse_with_what_is_found(g, act)
    act = _leave_at_the_end_of_life(g, act)
    if len(act) == 0:
        return
    px, py = g.x[g.end[act]], g.y[g.end[act]]
    hx, hy = _turned(g, act, px, py)
    act, qx, qy, hx, hy, depth = _step(g, act, px, py, hx, hy)
    _lay(g, act, qx, qy, hx, hy, depth, number)
    _arrive_at_the_inner_edge(g, act, qx, qy)
    if number < g.rules.branch_until:
        _branch(g, act)
    # a branch may fuse with the tip it left once it is three steps old
    g.shuns[(g.age == 3) & (g.shuns >= 0)] = _NO_TIP


def _last_fusions(growth: _Growth) -> None:
    """After the last round every tip that is alive and has taken a step fuses with the
    nearest node in reach, in any direction; one that finds none is unfused, or has
    left the plane where the bed below stands."""
    g, rules = growth, growth.rules
    act = np.flatnonzero(g.alive & (g.age > 0))
    if len(act):
        found, _ = _found(g, act, min(rules.last_reach, rules.reach), cone=False)
        has = found >= 0
        if has.any():
            _fuse(g, act[has], found[has], np.zeros(int(has.sum()), bool))
        lost = act[~has]
        g.how_ended[lost] = _UNFUSED
        if g.below is not None and len(lost):
            stands = g.below(g.x[g.end[lost]], g.y[g.end[lost]])
            g.how_ended[lost[stands]] = _LEFT_THE_PLANE
    g.alive[:] = False


def grow(
    key: np.uint64,
    box: Box,
    fixed: dict[str, np.ndarray],
    tips: dict[str, np.ndarray],
    axis: Axis,
    barrier: Barrier,
    rules: dict[str, Any],
    side_room: Field,
    second: dict[str, np.ndarray] | None = None,
    can_dive: Mask | None = None,
    rim: Barrier | None = None,
    rise: Mask | None = None,
    stop: Mask | None = None,
) -> dict[str, Any]:
    """Grow one bed: what the tips make of what stands before the first round.

    ``key`` is the key of the bed and ``box`` the box that the occupancy covers.
    Nothing holds a tip inside it, and a node beyond it is entered into the nearest
    cell on its edge.

    ``fixed``: the nodes that stand before growth, ``x``, ``y`` and ``port`` (the node
    lies on a vessel that tips may not approach otherwise: a fusion with it may run
    through what is barred), and the vessels between them, ``a`` and ``b`` (numbers of
    these nodes; a vessel runs from a to b). The rank of such a node in the occupancy
    is a hash of the key and of the 1 um cell of its place.

    ``tips``: one row per tip, in the order in which the tips are made: ``node`` (the
    fixed node that it leaves, where it is born), ``name`` (unsigned 64 bit: the key of
    every number that is the tip's own), ``hx`` and ``hy`` (its heading, a unit
    vector), ``across`` (it was born across the axis and leans to it less), ``free``
    (steps for which it may run inside what is barred) and ``arm`` (first steps that
    are a vessel of its pathway).

    ``axis(x, y)`` gives the unit vector of the axis to which a tip leans, and its
    coherence. ``barrier(x, y)`` gives for what may not be entered how deep a place
    lies in the margin before it, and the unit vector that points out of it.
    ``rules`` are the rules of a tip in this bed, as :func:`rules` gives them: a name
    that ``GROW_NAMES`` does not have is refused, and so is a rule that growth reads
    and cannot follow. ``side_room(x, y)`` is the distance in mm over which the side of
    a tip has to be free of vessels for a branch to leave it, before it is held between
    ``room_least`` and ``room_most``.

    ``second``: the places of the second wave, which send out two tips each before the
    round after ``second_at`` where no vessel and nothing barred lies within their
    distance: ``x``, ``y``, ``rank``, ``name``, ``hx``, ``hy`` (the heading) and
    ``far`` (the distance, mm); there is no second wave where that round is none of
    the ``rounds``. ``can_dive(x, y)``: where the bed below stands; with the rule
    ``dive`` a tip whose life is over leaves the plane there. ``rim(x, y)``: the margin
    of the inner edge of the bed alone, as a barrier: a tip that arrives ``rim_split``
    deep in it ends, and has joined the bed above where ``rise(x, y)`` says that a
    vessel of that bed is in reach. ``stop(x, y)``: barred places of another kind, a
    seam: a tip whose step would enter one does not try to pass beside it but fuses
    with a node in reach or ends.

    Returns, in the order of creation: per node ``x``, ``y``, ``node_tip`` (the tip
    that made it; -1 for a fixed node and for a far place of the second wave),
    ``node_step`` (the number of the step of that tip, from 1) and ``node_round`` (the
    round of that step; 0 where no tip made the node); per piece ``a``, ``b``,
    ``piece_tip`` (-1 for a fixed vessel) and ``piece_arm`` (it is a step of an arm);
    per tip ``tip_name``, ``tip_parent`` (the tip that it left as a branch, -1),
    ``tip_born`` (the node), ``tip_rank`` and ``tip_end`` (0 alive: it never acted; 1
    fused; 2 ended; 3 unfused after the last round; 4 left the plane; 5 joined the bed
    above). ``dive_node``, ``dive_hx`` and ``dive_hy`` are the ends of the tips that
    left the plane, with their headings, ``rise_node`` those of the tips that joined
    the bed above, and ``far_places`` is the number of places of the second wave that
    sent out tips.
    """
    tip_rules = _tip_rules(rules)
    nodes, vessels, given = _standing(fixed, tips)
    count = len(nodes["x"])
    if second is not None:
        second = _table(second, _SECOND, "The places of the second wave (second)")

    x0, x1, y0, y1 = _checked_box(box)
    widest = max(tip_rules.reach, tip_rules.last_reach, tip_rules.room_most + tip_rules.cell)
    pad = int(np.ceil(widest / tip_rules.cell)) + 1
    growth = _Growth(
        rules=tip_rules,
        occupancy=_Occupancy((x0, x1, y0, y1), tip_rules.cell, pad),
        axis=axis,
        barrier=barrier,
        side_room=side_room,
        below=can_dive if tip_rules.dive else None,
        rim=rim,
        rise=rise,
        stop=stop,
    )
    # what stands before the first round: the fixed nodes with their vessels, the tips
    growth.x, growth.y, growth.port = nodes["x"], nodes["y"], nodes["port"]
    growth.node_tip = np.full(count, -1, np.int64)
    growth.node_step, growth.node_round = np.zeros(count, np.int64), np.zeros(count, np.int64)
    if count:
        rank = tissue.hash01(
            key, tissue.STREAMS["place"], *tissue.cell_names(growth.x, growth.y)
        )
        growth.occupancy.write(growth.x, growth.y, np.arange(count), rank)
    made_by_none = np.full(len(vessels["a"]), -1, np.int64)
    growth.pieces.append(
        (vessels["a"], vessels["b"], made_by_none, np.zeros(len(vessels["a"]), bool))
    )
    _add_tips(
        growth,
        name=given["name"],
        end=given["node"],
        hx=given["hx"],
        hy=given["hy"],
        across=given["across"],
        free=given["free"],
        arm=given["arm"],
    )

    for number in range(tip_rules.rounds):
        if second is not None and number == tip_rules.second_at + 1 and len(second["x"]):
            growth.far_places = _second_wave(growth, second)
        act = np.flatnonzero(growth.alive)
        if len(act) == 0:
            if second is None or number > tip_rules.second_at:
                break
            continue
        _round(growth, act, number)
    _last_fusions(growth)

    a, b, piece_tip, piece_arm = (np.concatenate(column) for column in zip(*growth.pieces))
    down = np.flatnonzero((growth.how_ended == _LEFT_THE_PLANE) & (growth.age > 0))
    risen = np.flatnonzero(growth.how_ended == _JOINED_THE_BED_ABOVE)
    return dict(
        x=growth.x,
        y=growth.y,
        node_tip=growth.node_tip,
        node_step=growth.node_step,
        node_round=growth.node_round,
        a=a,
        b=b,
        piece_tip=piece_tip,
        piece_arm=piece_arm,
        tip_name=growth.name,
        tip_parent=growth.parent,
        tip_born=growth.born,
        tip_rank=growth.rank,
        tip_end=growth.how_ended,
        dive_node=growth.end[down],
        dive_hx=growth.hx[down],
        dive_hy=growth.hy[down],
        rise_node=growth.end[risen],
        far_places=growth.far_places,
    )


################################
# The graph that growth leaves #
################################


def _graph(
    x: np.ndarray, y: np.ndarray, a: np.ndarray, b: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Nodes and pieces as arrays of numbers and of whole numbers, or an error where a
    piece names a node that is not there."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    a, b = _pieces(len(x), a, b)
    if x.ndim != 1 or x.shape != y.shape:
        raise ValueError(
            "The nodes of a graph have one x and one y each; got the shapes "
            f"{x.shape} and {y.shape}."
        )
    return x, y, a, b


def _pieces(nodes: int, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The two ends of every piece as whole numbers, or an error where an end is no
    node of the graph."""
    a, b = np.asarray(a), np.asarray(b)
    whole = a.dtype.kind in "iu" and b.dtype.kind in "iu"
    if not whole or a.ndim != 1 or a.shape != b.shape:
        raise ValueError(
            "The pieces of a graph are given by the numbers of their two nodes, a and b, "
            f"one of each for every piece; got {a.dtype} of the shape {a.shape} and "
            f"{b.dtype} of the shape {b.shape}."
        )
    a, b = a.astype(np.int64, copy=False), b.astype(np.int64, copy=False)
    if len(a) and not (0 <= min(a.min(), b.min()) and max(a.max(), b.max()) < nodes):
        raise ValueError(
            f"A piece joins two of the {nodes} nodes of its graph, numbered from 0; got "
            f"numbers from {min(a.min(), b.min())} to {max(a.max(), b.max())}."
        )
    return a, b


def _first_pieces(a: np.ndarray, b: np.ndarray, *more: np.ndarray) -> tuple[np.ndarray, ...]:
    """The pieces without doubles and without pieces from a node to itself: of several
    pieces between the same two nodes the first stays, in its place. Returns a, b and
    every array of ``more`` for the pieces that stay."""
    low, high = np.minimum(a, b), np.maximum(a, b)
    pair = low.astype(np.int64) * (int(high.max()) + 1 if len(high) else 1) + high
    _, first = np.unique(pair, return_index=True)
    first = first[(low != high)[first]]
    first.sort()
    return (a[first], b[first]) + tuple(values[first] for values in more)


def resolve_crossings(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    longest: float = 0.02,
    passes: int = 3,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]:
    """Give a node to every place where two pieces cross that share no node, and cut
    both there. Returns the nodes x and y with the new ones behind the old, the pieces
    a and b, for every piece the piece of the graph as given that it is a part of, and
    the number of nodes made.

    Two pieces cross when the crossing lies strictly inside both. Pairs are looked for
    among the pieces whose middles are at most ``longest`` mm apart. In one pass a
    piece is cut once at most: the crossing pairs are gone through in the order of
    their first piece, then of their second, for every piece only the first pair in
    which it stands first is tried, and a pair is taken when neither of its pieces was
    cut in this pass. So a piece that several others cross needs several ``passes``,
    and can keep a crossing without a node when it has more of them than passes can
    cut.

    A piece that is cut keeps its first node and its place among the pieces, and ends
    at the new node. Its other part runs from the new node to its old second node and
    stands behind all pieces: the parts of the first pieces of all pairs of a pass
    before those of the second. The place of a node is computed on the first piece of
    its pair.
    """
    x, y, a, b = _graph(x, y, a, b)
    part_of = np.arange(len(a))
    made = 0
    for _ in range(passes):
        middle = np.column_stack([0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])])
        pairs = cKDTree(middle).query_pairs(longest, output_type="ndarray")
        if len(pairs) == 0:
            break
        i, j = pairs[:, 0], pairs[:, 1]
        apart = (a[i] != a[j]) & (a[i] != b[j]) & (b[i] != a[j]) & (b[i] != b[j])
        i, j = i[apart], j[apart]
        x1, y1, x2, y2 = x[a[i]], y[a[i]], x[b[i]], y[b[i]]
        x3, y3, x4, y4 = x[a[j]], y[a[j]], x[b[j]], y[b[j]]
        across = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
        across = np.where(np.abs(across) < 1e-18, np.nan, across)
        on_first = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / across
        on_second = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / across
        inside_first = (on_first > 1e-9) & (on_first < 1 - 1e-9)
        inside_second = (on_second > 1e-9) & (on_second < 1 - 1e-9)
        hit = inside_first & inside_second
        i, j, on_first = i[hit], j[hit], on_first[hit]
        if len(i) == 0:
            break
        in_order = np.lexsort((j, i))
        i, j, on_first = i[in_order], j[in_order], on_first[in_order]
        cut_now = np.zeros(len(a), bool)
        take = np.zeros(len(i), bool)
        for pair in np.flatnonzero(np.r_[True, i[1:] != i[:-1]]):
            if not cut_now[i[pair]] and not cut_now[j[pair]]:
                take[pair] = True
                cut_now[i[pair]] = cut_now[j[pair]] = True
        i, j, on_first = i[take], j[take], on_first[take]
        new_x = x[a[i]] + on_first * (x[b[i]] - x[a[i]])
        new_y = y[a[i]] + on_first * (y[b[i]] - y[a[i]])
        new = len(x) + np.arange(len(i))
        x, y = np.r_[x, new_x], np.r_[y, new_y]
        cut = np.r_[i, j]
        node = np.r_[new, new]
        far_end = b[cut].copy()
        b = b.copy()
        b[cut] = node
        a, b = np.r_[a, node], np.r_[b, far_end]
        part_of = np.r_[part_of, part_of[cut]]
        made += len(i)
    return x, y, a, b, part_of, made


def split_junctions(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    exempt: np.ndarray | None = None,
    passes: int = 3,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]:
    """Make junctions of three of every node at which four pieces or more meet.
    Returns the nodes x and y with the new ones behind the old, the pieces a and b, for
    every piece the piece of the graph as given that it is a part of, and the number
    of times a node was split.

    Of the two pieces that leave such a node side by side at the smallest angle, the
    shorter is moved to the middle of the other, which is cut there: a vessel joins its
    neighbour a little before the junction. Of two equal smallest angles the pair is
    taken that stands first in the order of the pieces at the node. The piece that is
    cut keeps its place among the pieces, with the new node in the place of its far
    end, and the moved piece keeps its own, with the new node in the place of the
    junction; the new piece runs from the new node to the far end and stands behind all
    pieces.

    A node loses one piece in a pass, so that one of five pieces needs two passes and
    one of more than six keeps four after three. The nodes are handled in the order of
    their places, x and then y, and a node one of whose pieces was moved or cut in the
    pass waits for the next. ``exempt`` marks nodes that keep their pieces, for the
    first nodes of the graph: one truth value each.
    """
    x, y, a, b = _graph(x, y, a, b)
    x, y, a, b = x.copy(), y.copy(), a.copy(), b.copy()
    if exempt is not None:
        exempt = np.asarray(exempt, dtype=bool)
        if exempt.ndim != 1 or len(exempt) > len(x):
            raise ValueError(
                "The nodes that keep their pieces (exempt) are marked by one truth value "
                f"for each of the first nodes; got the shape {exempt.shape} for "
                f"{len(x)} nodes."
            )
    part_of = np.arange(len(a))
    split = 0
    for _ in range(passes):
        nodes = len(x)
        pieces_at = np.bincount(np.r_[a, b], minlength=nodes)
        big = pieces_at >= 4
        if exempt is not None:
            big[: len(exempt)] &= ~exempt
        if not big.any():
            break
        at: dict[int, list[int]] = {}
        for piece in np.flatnonzero(big[a] | big[b]):
            for node in (int(a[piece]), int(b[piece])):
                if big[node]:
                    at.setdefault(node, []).append(int(piece))
        junctions = np.flatnonzero(big)
        junctions = junctions[np.lexsort((y[junctions], x[junctions]))]
        touched: set[int] = set()
        new_x: list[float] = []
        new_y: list[float] = []
        new_a: list[int] = []
        new_b: list[int] = []
        new_part: list[int] = []
        for junction in junctions:
            pieces = at[int(junction)]
            if any(piece in touched for piece in pieces):
                continue
            others = [
                int(b[piece]) if a[piece] == junction else int(a[piece]) for piece in pieces
            ]
            angle = [
                float(np.arctan2(y[other] - y[junction], x[other] - x[junction]))
                for other in others
            ]
            around = sorted(range(len(pieces)), key=lambda k: angle[k])
            _, first, second = min(
                (
                    (angle[around[(t + 1) % len(around)]] - angle[around[t]]) % (2 * np.pi),
                    around[t],
                    around[(t + 1) % len(around)],
                )
                for t in range(len(around))
            )
            length_first = float(
                np.hypot(x[others[first]] - x[junction], y[others[first]] - y[junction])
            )
            length_second = float(
                np.hypot(x[others[second]] - x[junction], y[others[second]] - y[junction])
            )
            moved, host = (
                (first, second) if length_second >= length_first else (second, first)
            )
            moved_piece, host_piece, far = pieces[moved], pieces[host], others[host]
            new = nodes + len(new_x)
            new_x.append(0.5 * (x[junction] + x[far]))
            new_y.append(0.5 * (y[junction] + y[far]))
            if a[host_piece] == far:
                a[host_piece] = new
            else:
                b[host_piece] = new
            new_a.append(new)
            new_b.append(far)
            new_part.append(part_of[host_piece])
            if a[moved_piece] == junction:
                a[moved_piece] = new
            else:
                b[moved_piece] = new
            touched.update(pieces)
            split += 1
        if not new_x:
            break
        x, y = np.r_[x, new_x], np.r_[y, new_y]
        a, b, part_of = np.r_[a, new_a], np.r_[b, new_b], np.r_[part_of, new_part]
    return x, y, a, b, part_of, split


def chains(
    n: int, a: np.ndarray, b: np.ndarray, hold: np.ndarray | None = None
) -> tuple[np.ndarray, int, np.ndarray, np.ndarray, np.ndarray]:
    """The strands of a graph of ``n`` nodes: the chains of pieces between junctions.
    A junction is a node with other than two pieces, or a node that ``hold`` marks.

    Returns the strand of every piece, the number of strands, the number of pieces at
    every node, and for every strand the junctions at its two ends: -1 and -1 for a
    closed ring without a junction, the same node twice for a ring that hangs on one.
    """
    a, b = _pieces(n, a, b)
    pieces = len(a)
    pieces_at = np.bincount(np.r_[a, b], minlength=n)
    through = pieces_at == 2
    if hold is not None:
        through &= ~np.asarray(hold, dtype=bool)
    node, piece = np.r_[a, b], np.r_[np.arange(pieces), np.arange(pieces)]
    passing = through[node]
    node, piece = node[passing], piece[passing]
    # the two pieces at every node that a strand runs through stand side by side
    side_by_side = piece[np.argsort(node, kind="stable")]
    one, other = side_by_side[0::2], side_by_side[1::2]
    joined = coo_matrix((np.ones(len(one)), (one, other)), shape=(pieces, pieces))
    count, strand = connected_components(joined, directed=False)
    strand = strand.astype(np.int64)
    end_node, end_strand = np.r_[a, b], np.r_[strand, strand]
    at_junction = ~through[end_node]
    end_node, end_strand = end_node[at_junction], end_strand[at_junction]
    by_strand = np.argsort(end_strand, kind="stable")
    end_node, end_strand = end_node[by_strand], end_strand[by_strand]
    end_a, end_b = np.full(count, -1, np.int64), np.full(count, -1, np.int64)
    if len(end_strand):
        first = np.r_[True, end_strand[1:] != end_strand[:-1]]
        last = np.r_[end_strand[1:] != end_strand[:-1], True]
        end_a[end_strand[first]] = end_node[first]
        end_b[end_strand[last & ~first]] = end_node[last & ~first]
    return strand, int(count), pieces_at, end_a, end_b


def _faces(
    x: np.ndarray, y: np.ndarray, a: np.ndarray, b: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, int, np.ndarray]:
    """The borders of the faces of a plane graph. A piece is two half-edges, one each way:
    first every piece from a to b, and behind these every piece from b to a. Returned are
    the node from which each half-edge runs and the one to which it runs, the half-edge that
    follows it on the border of the face on its left, how many faces there are and the face
    of every half-edge."""
    pieces = len(a)
    tail, head = np.r_[a, b], np.r_[b, a]
    angle = np.arctan2(y[head] - y[tail], x[head] - x[tail])
    around = np.lexsort((angle, tail))
    place = np.empty(2 * pieces, np.int64)
    place[around] = np.arange(2 * pieces)
    tails = tail[around]
    first = np.r_[True, tails[1:] != tails[:-1]]
    start = np.flatnonzero(first)
    node = np.cumsum(first) - 1
    leaving = np.diff(np.r_[start, 2 * pieces])
    # the next half-edge of a face: at the head of h, the one before the twin of h in
    # the order by angle
    twin = (np.arange(2 * pieces) + pieces) % (2 * pieces)
    at = node[place[twin]]
    before = start[at] + (place[twin] - start[at] - 1) % leaving[at]
    following = around[before]
    on_a_border = coo_matrix(
        (np.ones(2 * pieces), (np.arange(2 * pieces), following)),
        shape=(2 * pieces, 2 * pieces),
    )
    count, face = connected_components(on_a_border, directed=True, connection="weak")
    return tail, head, following, int(count), face.astype(np.int64)


def faces(
    x: np.ndarray, y: np.ndarray, a: np.ndarray, b: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The faces of a plane graph, a graph in which no two pieces cross. Returns for
    every piece the face on its left as it runs from a to b and the face on its left
    from b to a, and the signed area of every face in mm^2: positive for an enclosed
    mesh, negative for the outside of a connected part. A piece with the same face on
    both sides is a bridge.
    """
    x, y, a, b = _graph(x, y, a, b)
    tail, head, _, count, face = _faces(x, y, a, b)
    swept = 0.5 * (x[tail] * y[head] - x[head] * y[tail])
    area = np.bincount(face, swept, minlength=count)
    return face[: len(a)], face[len(a) :], area


def way_about_the_origin(
    x: np.ndarray, y: np.ndarray, a: np.ndarray, b: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The innermost closed way of a graph about the origin of its coordinates: its nodes
    one after the other, counter-clockwise, and the piece from every one of them to the
    next; both empty where the graph has no closed way about the origin.

    It is the border of the face that holds the origin. What hangs into that face from its
    border, a blind end or a loop on a stalk, is no part of the way. The graph is taken as it
    is: where two pieces cross without a node (``resolve_crossings`` makes one) no way turns
    from the one to the other.
    """
    x, y, a, b = _graph(x, y, a, b)
    none = np.zeros(0, dtype=np.int64)
    if not len(a):
        return none, none
    tail, head, following, count, face = _faces(x, y, a, b)
    across = x[tail] * y[head] - x[head] * y[tail]
    turned = np.arctan2(across, x[tail] * x[head] + y[tail] * y[head]) / (2.0 * math.pi)
    about = np.flatnonzero(np.rint(np.bincount(face, turned, minlength=count)) == 1.0)
    if not len(about):
        return none, none
    # parts of the graph that are not joined can lie round each other
    area = np.bincount(face, across, minlength=count)
    half_edge = int(np.flatnonzero(face == about[np.argmin(area[about])])[0])
    way: list[int] = []
    place: dict[int, int] = {}
    for _ in range(int((face == face[half_edge]).sum()) + 1):
        node = int(tail[half_edge])
        if node in place:
            # the border comes back to a node: what lies between is closed by itself
            closed = way[place[node] :]
            if np.rint(turned[closed].sum()) == 1.0:
                return tail[closed], np.array(closed, dtype=np.int64) % len(a)
            for one in closed:
                del place[int(tail[one])]
            del way[len(way) - len(closed) :]
        place[node] = len(way)
        way.append(half_edge)
        half_edge = int(following[half_edge])
    return none, none


def regress(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    held: np.ndarray,
    fixed: np.ndarray,
    rank: np.ndarray,
    tiny: float = 6.0e-4,
    passes: int = 2,
) -> np.ndarray:
    """What a bed loses of what growth left: which pieces stay, one truth value each.

    A piece that ends at a node with no other piece goes, again and again, back to a
    junction, unless the node is ``held`` (one truth value per node: a place, the end of
    a tip that left the plane) or the piece is ``fixed`` (one per piece). Then, in each
    of the ``passes``: of every mesh that is smaller than ``tiny`` mm^2 a side may go.
    A strand may go when it borders such a mesh, is no bridge, holds no fixed piece and
    each of its two junctions is the end of three strands or more. At every junction
    the candidate is the strand, of those that may go, with the least value of one
    sum: minus its length in mm, rounded to 1e-9, plus 1e-6 times the least ``rank``
    among its pieces (one number per piece, in [0, 1)). That is the longest strand,
    and of several of one length the one with the least rank; but the two are weighed
    in one sum and not one after the other, a rank of 1 like a length of 1e-6 mm, so
    of two strands whose lengths differ by less than a nanometre the shorter is the
    candidate where its rank is the smaller by more than their difference over 1e-6
    mm. A strand goes when it is the candidate at both of its junctions, so that a
    junction loses one strand in a pass at most; blind ends go again. The graph is a
    plane graph: its crossings have their nodes.
    """
    x, y, a, b = _graph(x, y, a, b)
    nodes = len(x)
    held = np.asarray(held, dtype=bool)
    fixed = np.asarray(fixed, dtype=bool)
    rank = np.asarray(rank, dtype=float)
    if held.shape != x.shape or fixed.shape != a.shape or rank.shape != a.shape:
        raise ValueError(
            "regress takes one truth value per node (held) and one truth value and one "
            f"rank per piece (fixed, rank); got the shapes {held.shape} for {nodes} nodes "
            f"and {fixed.shape} and {rank.shape} for {len(a)} pieces."
        )
    stay = np.ones(len(a), bool)

    def blind_ends() -> None:
        """Take out pieces that end at a node with no other piece, until none is left."""
        while True:
            pieces_at = np.bincount(np.r_[a[stay], b[stay]], minlength=nodes)
            loose = (pieces_at == 1) & ~held
            gone = stay & ~fixed & (loose[a] | loose[b])
            if not gone.any():
                return
            stay[gone] = False

    blind_ends()
    for _ in range(passes):
        left_standing = np.flatnonzero(stay)
        a_now, b_now = a[left_standing], b[left_standing]
        left, right, area = faces(x, y, a_now, b_now)
        small = (area > 0) & (area < tiny)
        if not small.any():
            break
        strand, count, _, end_a, end_b = chains(nodes, a_now, b_now, held)
        beside_small = (small[left] | small[right]) & (left != right)
        may_go = np.zeros(count, bool)
        may_go[strand[beside_small]] = True
        may_go[strand[fixed[left_standing]]] = False
        whole = (end_a >= 0) & (end_b >= 0)
        may_go &= whole
        first_end, second_end = np.maximum(end_a, 0), np.maximum(end_b, 0)
        strands_at = np.bincount(np.r_[end_a[whole], end_b[whole]], minlength=nodes)
        may_go &= (strands_at[first_end] >= 3) & (strands_at[second_end] >= 3)
        length = np.bincount(
            strand, np.hypot(x[a_now] - x[b_now], y[a_now] - y[b_now]), minlength=count
        )
        least_rank = np.full(count, np.inf)
        np.minimum.at(least_rank, strand, rank[left_standing])
        order = np.where(may_go, -np.round(length, 9) + 1e-6 * least_rank, np.inf)
        candidate = np.full(nodes, np.inf)
        np.minimum.at(candidate, first_end, order)
        np.minimum.at(candidate, second_end, order)
        goes = may_go & (order <= candidate[first_end]) & (order <= candidate[second_end])
        if not goes.any():
            break
        stay[left_standing[goes[strand]]] = False
        blind_ends()
    return stay


#################################
# One bed, of fields and places #
#################################

# What a place is to its bed (``Places.what``).
_PASSING, _DRAINING, _FEEDING = 0, 1, 2
# The kinds and the roles of the pieces of a grown bed, by their numbers in a network.
_ARTERY, _VEIN, _CAPILLARY = 1, 2, 3
_ARTERIOLE_OF_A_BED, _VENULE_OF_A_BED, _CAPILLARY_OF_A_BED = 2, 3, 7
_TERMINAL_RING, _INNERMOST_OF_A_DEEPER_BED = 8, 9
# A candidate for a seed is a seed where it lies this shallow in the margin of what may
# not be entered, and at least so far (mm) from every place.
_SEED_MARGIN, _SEED_FROM_PLACE = 0.3, 0.016
# Nodes whose coordinates agree when they are rounded to so many decimals of a mm are
# one node.
_SAME_NODE_DECIMALS = 7
# A grown piece is an arteriole or a venule of its bed from this share of the lumen of
# such a vessel on.
_WIDE_FROM = 0.98
# The innermost vessels: the directions about the centre, and where a piece is sampled.
_DIRECTIONS = 720
_SAMPLED_AT = (0.0, 0.25, 0.5, 0.75, 1.0)

# What ``grow_bed`` is given as tables of places: the columns of each and the kind of
# their numbers.
_PLACE_COLUMNS = dict(what=np.int64, port=bool, node=np.int64)
_LINKS = dict(
    a=np.int64, b=np.int64, radius=float, kind=np.int64, role=np.int64, pathway=np.int64
)
_PLACE_TIPS = dict(
    place=np.int64, angle=float, free=np.int64, arm=np.int64, attribute=np.int64
)
_ARMS = dict(radius=float, kind=np.int64, role=np.int64, pathway=np.int64)


def _no_rows(kinds: dict[str, type]) -> pd.DataFrame:
    """A table of the columns of ``kinds`` that has no rows."""
    return pd.DataFrame({name: np.zeros(0, kind) for name, kind in kinds.items()})


@dataclass(eq=False)
class Places:
    """What stands before a bed is grown: the places at which the bed meets what was
    laid down before it, the vessels that are laid between places, and the tips that
    leave them. Without an argument: no place at all.

    A place is a point in the plane of the bed. Tips that come near it fuse with it; no
    seed stands within 16 um of it; and it is never a node of the bed for a later rule,
    whatever comes to it. No two places stand at one point: of two that agree to 1e-7
    mm the second is no node of the bed, and a vessel that was laid to it is a vessel of
    the first that has lost what its place gave it.
    """

    # (n, 2) mm
    xy: np.ndarray = field(default_factory=lambda: np.zeros((0, 2)))
    # (n,) whole numbers: 0 passing, 1 draining (blood leaves the bed there), 2 feeding
    what: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int8))
    # (n,) truth values: it lies on a vessel that tips may not approach otherwise, so
    # a fusion with it may run through what is barred
    port: np.ndarray = field(default_factory=lambda: np.zeros(0, bool))
    # (n,) whole numbers: the node of the graph of the field that the place is, where
    # it is one already; -1 for a place that the bed gives its depth
    node: np.ndarray = field(default_factory=lambda: np.full(0, -1, np.int64))
    # the vessels laid between places: a, b (rows of the places; the vessel runs from a
    # to b), radius (mm), kind, role, pathway (-1 for none)
    links: pd.DataFrame = field(default_factory=lambda: _no_rows(_LINKS))
    # the tips that leave places, in the order in which each place sends its own:
    # place (row), angle (radians, the heading), free (steps for which the tip may run
    # inside what is barred), arm (first steps that are a vessel of its pathway) and
    # attribute (row of ``arms`` that says what those steps are; -1 for none)
    tips: pd.DataFrame = field(default_factory=lambda: _no_rows(_PLACE_TIPS))
    # what the first steps of an arm are: radius (mm, the least that they have), kind,
    # role, pathway
    arms: pd.DataFrame = field(default_factory=lambda: _no_rows(_ARMS))


@dataclass(frozen=True, eq=False)
class Bed:
    """One grown bed: the nodes on which a piece stands and the pieces, both in the
    order of their creation.

    The nodes are the places to which a piece came, in the order of the places; then
    the seeds; then, round by round, the far places of the second wave and the nodes
    that the tips made; then the nodes of crossings; then those of split junctions.
    """

    # per node: the place, mm
    x: np.ndarray
    y: np.ndarray
    # per node: the depth (mm) that the bed gives it, and its share of the waviness of
    # the tissue; NaN for a place that was a node of the graph of the field already
    depth: np.ndarray
    warp: np.ndarray
    # per place: its node, -1 where no piece came to it
    place_node: np.ndarray
    # per node: it is a place. "A node of the bed", in every rule that reads a bed, is
    # a node for which this is false
    of_place: np.ndarray
    # per piece: its first and its second node. Blood is meant to run from a to b: on a
    # way to a draining place towards that place, else on a way from a feeding place
    # away from it, else as the piece was made
    a: np.ndarray
    b: np.ndarray
    # per piece: radius of the lumen (mm), kind (1 artery, 2 vein, 3 capillary), role
    # (its number in a network) and the pathway that it was made for (-1: none)
    radius: np.ndarray
    kind: np.ndarray
    role: np.ndarray
    pathway: np.ndarray
    # per piece: what it is wider by for the blood that it gathers or hands on, from 1
    factor: np.ndarray
    # per piece: its name in the tissue, and the name of its strand, the least name of
    # the pieces between the same two junctions (unsigned 64 bit)
    name: np.ndarray
    strand: np.ndarray
    # per node: the way along the bed to a draining place less the way from a feeding
    # place (mm); 0 where either is none
    lean: np.ndarray
    # per node: the way along the bed to a draining place (mm, and 1e-9 mm more than
    # its pieces), infinite where there is none within reach
    way_out: np.ndarray
    # per node: it is an end of an innermost vessel
    on_edge: np.ndarray
    # the ends of the tips that left the plane, as far as a piece stands on them: node,
    # x, y and the heading hx, hy
    dives: pd.DataFrame
    # the ends of the tips that joined the bed above, likewise: node, x, y
    rises: pd.DataFrame
    # what was made and what became of it, in whole numbers: the seeds; the tips (of
    # seeds, of places, of branches and of the second wave) and the far_places that
    # sent some; the tips that fused, that ended where they stood and that were left
    # unfused after the last round; the ends that are handed on in dives
    # (left_the_plane) and in rises (joined_the_bed_above); the crossings that got a
    # node; pieces_grown and pieces_kept; junctions_split; and the nodes with three
    # pieces and with four or more (junctions_of_three, junctions_of_four_or_more)
    counts: dict[str, int]


@dataclass(frozen=True)
class _BedRules:
    """The rules that make a bed of its fields and of what growth leaves, as the
    numbers that are computed with."""

    step: float
    lattice: float
    hard: float
    # the greatest gap of a seed candidate, in mm; 0 where the gap is not held
    greatest_gap: float
    least_length: float
    drive: float
    response: float
    seed_c: float
    seed_dev_deg: float
    seed_dev_tight: float
    third: float
    third_angle_deg: tuple[float, float]
    far: float
    far_even: float
    second_dev_deg: float
    room: float
    tiny: float
    gather: float
    gather_power: float
    gather_reach: float
    widest_venous: float
    widest_arterial: float
    lumen_base: float
    lumen_sd: float
    ripple: float
    ripple_lengths: tuple[float, float]
    ring_depth: float
    ring_warp: float
    # the lumen of a short arteriole of a bed, in capillary lumens
    wide: float
    # what the factor on its lumen that a vessel has by its own number is held within
    own_lumen: tuple[float, float]


def _bed_rules(rules: dict[str, Any], params: dict[str, Any]) -> _BedRules:
    """The rules of one bed that ``grow_bed`` reads beside those of growth, with two
    entries out of the parameters that are no rules of a tip: the lumen of a short
    arteriole of a bed (``a1``) and the two factors within which a vessel is held by
    its own number (``lumen_clip``); or an error that names what it cannot use."""

    def number(name: str, above: float = -math.inf, least: float = -math.inf) -> float:
        return _rule_number(rules, name, above, least)

    if "a1" not in params:
        raise ValueError(
            "The parameters of a bed lack 'a1', the lumen of a short arteriole of a bed "
            "in capillary lumens, from which a grown vessel is an arteriole or a venule."
        )
    wide = params["a1"]
    a_number = isinstance(wide, Real) and not isinstance(wide, (bool, np.bool_))
    if not (a_number and 0.0 < wide < math.inf):
        raise ValueError(
            f"The parameter 'a1' of a bed is one finite number above 0, got {wide!r}."
        )
    if "lumen_clip" not in params:
        raise ValueError(
            "The parameters of a bed lack 'lumen_clip', the two factors within which the "
            "lumen of a vessel is held by its own number."
        )
    held = params["lumen_clip"]
    try:
        numbers = all(
            isinstance(value, Real) and not isinstance(value, (bool, np.bool_))
            for value in held
        )
        narrowest, widest = (float(value) if numbers else math.nan for value in held)
    except (TypeError, ValueError):
        narrowest = widest = math.nan
    if not 0.0 < narrowest <= widest < math.inf:
        raise ValueError(
            "The parameter 'lumen_clip' of a bed is two finite factors above 0 of which "
            f"the second is not the smaller, got {held!r}."
        )
    return _BedRules(
        step=number("step", above=0.0),
        lattice=number("lattice", above=0.0),
        hard=number("hard", above=0.0),
        greatest_gap=number("greatest_gap", least=0.0),
        least_length=number("least_length"),
        drive=number("drive", above=0.0),
        response=number("response", above=0.0),
        seed_c=number("seed_c"),
        seed_dev_deg=number("seed_dev_deg"),
        seed_dev_tight=number("seed_dev_tight"),
        third=number("third"),
        third_angle_deg=_rule_pair(rules, "third_angle_deg"),
        far=number("far"),
        far_even=number("far_even"),
        second_dev_deg=number("second_dev_deg"),
        room=number("room"),
        tiny=number("tiny"),
        gather=number("gather", above=0.0),
        gather_power=number("gather_power"),
        gather_reach=number("gather_reach"),
        widest_venous=number("widest_venous"),
        widest_arterial=number("widest_arterial"),
        lumen_base=number("lumen_base"),
        lumen_sd=number("lumen_sd"),
        ripple=number("ripple"),
        ripple_lengths=_rule_pair(rules, "ripple_lengths"),
        ring_depth=number("ring_depth"),
        ring_warp=number("ring_warp"),
        wide=float(wide),
        own_lumen=(narrowest, widest),
    )


@dataclass(frozen=True)
class _Standing:
    """The places of a bed as arrays of the kinds that are computed with: what
    ``Places`` holds, its three tables as columns under their names."""

    xy: np.ndarray
    what: np.ndarray
    port: np.ndarray
    node: np.ndarray
    links: dict[str, np.ndarray]
    tips: dict[str, np.ndarray]
    arms: dict[str, np.ndarray]


def _frame(frame: pd.DataFrame, kinds: dict[str, type], what: str) -> dict[str, np.ndarray]:
    """The columns of a table of ``Places`` as arrays, each of its kind, or an error
    that says what the table has to hold."""
    if not isinstance(frame, pd.DataFrame) or set(frame.columns) != set(kinds):
        got = sorted(map(str, frame.columns)) if isinstance(frame, pd.DataFrame) else frame
        raise ValueError(
            f"{what} are a table (a DataFrame) with the columns {sorted(kinds)}; "
            f"got {got!r}."
        )
    if len(frame) == 0:
        return {name: np.zeros(0, kind) for name, kind in kinds.items()}
    return _table({name: frame[name].to_numpy() for name in kinds}, kinds, what)


def _standing_places(places: Places) -> _Standing:
    """The places of a bed as arrays, or an error that says what places have to be:
    x and y for each, what it is, whether it is a port and which node of the field; and
    in the three tables rows that name places and arms that are there, steps that are
    counted from 0, lumens above 0 and kinds that a vessel has."""
    if not isinstance(places, Places):
        raise ValueError(f"The places of a bed are given as beds.Places; got {places!r}.")
    try:
        xy = np.array(places.xy, dtype=float)
    except (TypeError, ValueError):
        xy = np.full(0, np.nan)
    if xy.ndim != 2 or xy.shape[1] != 2 or not np.isfinite(xy).all():
        raise ValueError(
            "The places of a bed (Places.xy) are x and y in mm, one row for each place: "
            f"finite numbers of the shape (n, 2); got the shape {np.shape(places.xy)}."
        )
    count = len(xy)
    of_places = "The places of a bed (Places)"
    given = {name: getattr(places, name) for name in _PLACE_COLUMNS}
    columns = _table(given, _PLACE_COLUMNS, of_places)
    if len(columns["what"]) != count:
        raise ValueError(
            f"{of_places} have one entry of what, port and node for each of them; got "
            f"{len(columns['what'])} for {count} places."
        )
    if not np.isin(columns["what"], (_PASSING, _DRAINING, _FEEDING)).all():
        raise ValueError(
            "What a place is to its bed (Places.what) is 0 (passing), 1 (draining) or "
            f"2 (feeding); got {np.unique(columns['what']).tolist()}."
        )
    if count and columns["node"].min() < -1:
        raise ValueError(
            "The node of the field that a place is (Places.node) is a number from 0 "
            f"up, or -1 for none; got {columns['node'].min()}."
        )
    links = _frame(places.links, _LINKS, "The vessels between places (Places.links)")
    tips = _frame(places.tips, _PLACE_TIPS, "The tips of the places (Places.tips)")
    arms = _frame(places.arms, _ARMS, "The arms of the places (Places.arms)")
    for whose, rows in (
        ("a vessel between places (Places.links)", np.concatenate([links["a"], links["b"]])),
        ("a tip (Places.tips)", tips["place"]),
    ):
        if len(rows) and not (0 <= rows.min() and rows.max() < count):
            raise ValueError(
                f"The place of {whose} is one of the {count} places, numbered from 0; "
                f"got numbers from {rows.min()} to {rows.max()}."
            )
    if len(tips["place"]):
        fewest = min(tips["free"].min(), tips["arm"].min())
        if fewest < 0:
            raise ValueError(
                "The free steps and the arm steps of a tip (Places.tips) are counted "
                f"from 0 up; got {fewest}."
            )
        first, last = tips["attribute"].min(), tips["attribute"].max()
        if not (-1 <= first and last < len(arms["kind"])):
            raise ValueError(
                f"The attribute of a tip (Places.tips) is one of the {len(arms['kind'])} "
                f"rows of Places.arms, or -1 for none; got numbers from {first} to {last}."
            )
        if not np.isfinite(tips["angle"]).all():
            raise ValueError("The heading of a tip (Places.tips) is a finite angle.")
    for whose, laid in (("Places.links", links), ("Places.arms", arms)):
        if not ((0.0 < laid["radius"]) & np.isfinite(laid["radius"])).all():
            raise ValueError(f"A radius of {whose} is a finite length above 0 mm.")
        if not np.isin(laid["kind"], (_ARTERY, _VEIN, _CAPILLARY)).all():
            raise ValueError(
                f"A kind of {whose} is 1 (artery), 2 (vein) or 3 (capillary); got "
                f"{np.unique(laid['kind']).tolist()}."
            )
    return _Standing(
        xy=xy,
        what=columns["what"],
        port=columns["port"],
        node=columns["node"],
        links=links,
        tips=tips,
        arms=arms,
    )


def _of_places(function: Any, name: str, gives: int = 1) -> Any:
    """What a bed is told of the tissue as a function of places that is held, the first
    time it is called, to what such a function returns: for every place one number, or
    one truth value, as an array of the shape of x; or, with ``gives`` 3, three such
    arrays (a barrier, an axis). What is no function, or returns something else, is
    refused with ``ValueError`` and the name under which it was given, where the rule
    that reads it would otherwise fail in words of its own. None stays None."""
    if function is None:
        return None
    one = "one number" if gives == 1 else f"{gives} numbers"
    takes = (
        f"What a bed is told of the tissue as `{name}` is a function of places, "
        f"{name}(x, y), that returns {one} for every place"
    )
    if not callable(function):
        raise ValueError(f"{takes}; got {function!r}.")
    held = False

    def of_places(x: np.ndarray, y: np.ndarray) -> Any:
        nonlocal held
        found = function(x, y)
        if not held:
            parts = (found,) if gives == 1 else found
            fits = isinstance(parts, (tuple, list)) and len(parts) == gives
            if not (fits and all(np.shape(part) == np.shape(x) for part in parts)):
                shapes = (
                    [np.shape(part) for part in parts]
                    if isinstance(parts, (tuple, list))
                    else type(found).__name__
                )
                raise ValueError(
                    f"{takes}, {gives} array(s) of the shape of x; for places of the "
                    f"shape {np.shape(x)} it returned {shapes}."
                )
            held = True
        return found

    return of_places


def _drive(read: _BedRules, plateau: float, length: Field) -> Field:
    """What growth is driven for at a place, in mm per mm^2. Growth leaves less length
    where more is asked for, by a power below one, so it is driven for the length that
    is asked, as a share of the plateau, raised by the inverse of that power."""

    def driven_for(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        asked = np.maximum(length(x, y), 1e-6) / plateau
        return read.drive * plateau * asked ** (1.0 / read.response)

    return driven_for


def _before_the_first_round(
    bed_key: np.uint64,
    stream: int,
    box: Box,
    read: _BedRules,
    plateau: float,
    length: Field,
    barrier: Barrier,
    axis: Axis,
    standing: _Standing,
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray], dict[str, np.ndarray] | None]:
    """What a bed is grown from, as ``grow`` takes it: the fixed nodes (the places in
    their order, then the seeds) with the vessels between places; the tips (one along
    the heading of every seed, then one against it of every seed, then the third tips,
    then the tips of the places); and the places of the second wave, None for a bed
    without one. ``stream`` is that of the seeds of the bed."""
    xy, places = standing.xy, len(standing.xy)
    driven_for = _drive(read, plateau, length)

    # Seeds: of the candidates of the lattice those that lie outside what is barred,
    # where the bed stands, and on no place. A candidate that is sorted out here has
    # clashed all the same: it has kept others away as far as its gap, which the rules
    # hold at the greatest that a candidate may have.
    found = seeds(
        bed_key,
        stream,
        box,
        read.lattice,
        lambda x, y: read.seed_c * driven_for(x, y) ** 2,
        read.hard,
        greatest_gap=read.greatest_gap,
    )
    in_margin, _, _ = barrier(found["x"], found["y"])
    keep = (in_margin < _SEED_MARGIN) & (length(found["x"], found["y"]) >= read.least_length)
    if places:
        to_place, _ = cKDTree(xy).query(
            np.column_stack([found["x"], found["y"]]), distance_upper_bound=0.05
        )
        keep &= ~(to_place < _SEED_FROM_PLACE)
    x, y, i, j = (found[name][keep] for name in ("x", "y", "i", "j"))
    count = len(x)

    # The tips of a seed: its heading is the axis, turned the less the more coherent
    # the axis is; a share of the seeds send a third tip across it.
    axis_x, axis_y, coherence = axis(x, y)
    spread = np.deg2rad(read.seed_dev_deg) * (1.0 - read.seed_dev_tight * coherence)
    hx, hy = _rotate(axis_x, axis_y, spread * tissue.hash_normal(bed_key, stream, i, j, 5))
    third = tissue.hash01(bed_key, stream, i, j, 6) < read.third
    side = np.where(tissue.hash01(bed_key, stream, i, j, 7) < 0.5, 1.0, -1.0)
    least, most = read.third_angle_deg
    across = least + (most - least) * tissue.hash01(bed_key, stream, i, j, 8)
    third_x, third_y = _rotate(hx, hy, side * np.deg2rad(across))
    seed = np.arange(count)
    of_seed = np.r_[seed, seed, seed[third]]
    arm = np.r_[
        np.zeros(count, np.int64), np.ones(count, np.int64), np.full(int(third.sum()), 2)
    ]
    of_seeds = len(of_seed)

    # The tips of the places: those of one place are numbered in the order in which
    # they are given, and a tip is named by the 1 um cell of its place and its number.
    place = standing.tips["place"]
    earlier = np.zeros(places, np.int64)
    number = np.empty(len(place), np.int64)
    for row, of in enumerate(place.tolist()):
        number[row] = earlier[of]
        earlier[of] += 1
    cell_x, cell_y = tissue.cell_names(xy[place, 0], xy[place, 1])

    fixed = dict(
        x=np.r_[xy[:, 0], x],
        y=np.r_[xy[:, 1], y],
        port=np.r_[standing.port, np.zeros(count, bool)],
        a=standing.links["a"],
        b=standing.links["b"],
    )
    tips = dict(
        node=np.r_[of_seed + places, place],
        name=np.r_[
            tissue.hash_u64(bed_key, stream, i[of_seed], j[of_seed], 10 + arm),
            tissue.hash_u64(bed_key, tissue.STREAMS["place"], cell_x, cell_y, number),
        ],
        hx=np.r_[hx, -hx, third_x[third], np.cos(standing.tips["angle"])],
        hy=np.r_[hy, -hy, third_y[third], np.sin(standing.tips["angle"])],
        across=np.r_[arm == 2, np.zeros(len(place), bool)],
        free=np.r_[np.zeros(of_seeds, np.int64), standing.tips["free"]],
        arm=np.r_[np.zeros(of_seeds, np.int64), standing.tips["arm"]],
    )

    # The places of the second wave: a second lattice, where nothing is barred and the
    # bed stands. Each has a heading about the axis and the distance within which it
    # wants a vessel, the longer the less is asked for.
    if read.far <= 0:
        return fixed, tips, None
    wave = tissue.STREAMS["second_wave"]
    sites = lattice_places(bed_key, wave, box, read.lattice)
    in_margin, _, _ = barrier(sites["x"], sites["y"])
    asked = length(sites["x"], sites["y"])
    ok = (in_margin <= 0.0) & (asked >= read.least_length)
    x, y, i, j = (sites[name][ok] for name in ("x", "y", "i", "j"))
    axis_x, axis_y, _ = axis(x, y)
    turn = np.deg2rad(read.second_dev_deg) * tissue.hash_normal(bed_key, wave, i, j, 5)
    hx, hy = _rotate(axis_x, axis_y, turn)
    far = read.far / (asked[ok] ** (1.0 - read.far_even) * plateau**read.far_even)
    second = dict(
        x=x,
        y=y,
        rank=sites["rank"][ok],
        name=tissue.hash_u64(bed_key, wave, i, j, 9),
        hx=hx,
        hy=hy,
        far=far,
    )
    return fixed, tips, second


@dataclass
class _Left:
    """What growth left, while a bed is made of it: the nodes; the pieces, and of each
    the tip that made it (-1 for none), whether it is a step of an arm, and the vessel
    of the places that it is (-1 for none); the nodes that are held, of which a blind
    end does not regress and at which a strand ends; the ends of the tips that left
    the plane and of those that joined the bed above."""

    x: np.ndarray
    y: np.ndarray
    a: np.ndarray
    b: np.ndarray
    tip: np.ndarray
    arm_step: np.ndarray
    link: np.ndarray
    held: np.ndarray
    dive_node: np.ndarray
    rise_node: np.ndarray
    crossings: int = 0
    split: int = 0

    def keep(self, pieces: np.ndarray) -> None:
        """Keep the pieces that are named or marked, each with what is known of it."""
        self.a, self.b = self.a[pieces], self.b[pieces]
        self.tip, self.arm_step = self.tip[pieces], self.arm_step[pieces]
        self.link = self.link[pieces]


def _as_one_graph(grown: dict[str, Any], fixed: dict[str, np.ndarray], places: int) -> _Left:
    """What ``grow`` returns as one graph. Nodes whose coordinates agree when they are
    rounded to 1e-7 mm are one node, the first made: two tips that left one node and
    turned to the same vessel have made the same step. Of two pieces between the same
    two nodes the first made stays, and a piece from a node to itself goes. The vessels
    that were laid between places are found again among the pieces that stay; the
    first ``places`` nodes are held, and so are the ends of the tips that left the
    plane or joined the bed above."""
    rounded = np.column_stack(
        [
            np.round(grown["x"] * 10**_SAME_NODE_DECIMALS),
            np.round(grown["y"] * 10**_SAME_NODE_DECIMALS),
        ]
    ).astype(np.int64)
    _, first, inverse = np.unique(rounded, axis=0, return_index=True, return_inverse=True)
    same = first[np.ravel(inverse)]
    a, b, tip, arm_step = _first_pieces(
        same[grown["a"]], same[grown["b"]], grown["piece_tip"], grown["piece_arm"]
    )
    link = np.full(len(a), -1, np.int64)
    if len(fixed["a"]):
        span = len(grown["x"]) + 1
        laid = np.minimum(fixed["a"], fixed["b"]) * span + np.maximum(fixed["a"], fixed["b"])
        piece = np.minimum(a, b) * span + np.maximum(a, b)
        in_order = np.argsort(laid, kind="stable")
        at = np.clip(np.searchsorted(laid[in_order], piece), 0, len(laid) - 1)
        found = (laid[in_order][at] == piece) & (tip < 0)
        link[found] = in_order[at[found]]
    dive_node, rise_node = same[grown["dive_node"]], same[grown["rise_node"]]
    held = np.zeros(len(grown["x"]), bool)
    held[:places] = True
    held[dive_node] = True
    held[rise_node] = True
    return _Left(
        x=grown["x"],
        y=grown["y"],
        a=a,
        b=b,
        tip=tip,
        arm_step=arm_step,
        link=link,
        held=held,
        dive_node=dive_node,
        rise_node=rise_node,
    )


def _lose(left: _Left, bed_key: np.uint64, places: int, tiny: float) -> None:
    """What a bed loses of what growth left, in this order: crossings get nodes; blind
    ends regress, and a mesh that is too small loses its longest side, by the rank of
    a piece, a hash of the 1 um cell of its middle; junctions of four become junctions
    of three, but for the first ``places`` nodes."""
    left.x, left.y, a, b, part_of, left.crossings = resolve_crossings(
        left.x, left.y, left.a, left.b
    )
    left.keep(part_of)
    left.a, left.b = a, b
    left.held = np.r_[left.held, np.zeros(len(left.x) - len(left.held), bool)]
    middle = tissue.cell_names(
        0.5 * (left.x[left.a] + left.x[left.b]), 0.5 * (left.y[left.a] + left.y[left.b])
    )
    rank = tissue.hash01(bed_key, tissue.STREAMS["rank"], *middle)
    left.keep(regress(left.x, left.y, left.a, left.b, left.held, left.link >= 0, rank, tiny))
    exempt = np.zeros(len(left.x), bool)
    exempt[:places] = True
    left.x, left.y, a, b, part_of, left.split = split_junctions(
        left.x, left.y, left.a, left.b, exempt
    )
    left.keep(part_of)
    left.a, left.b = a, b
    left.held = np.r_[left.held, np.zeros(len(left.x) - len(left.held), bool)]


def ways(
    nodes: int,
    a: np.ndarray,
    b: np.ndarray,
    length: np.ndarray,
    roots: np.ndarray,
    reach: float,
) -> tuple[np.ndarray, np.ndarray]:
    """The shortest way along the pieces from every node to one of ``roots``: its
    length in mm, and the next node on it (-1 at a root and where there is no way).

    The length of a way counts 1e-9 mm more than its pieces. A way that is longer than
    ``reach`` by more than 1e-6 mm is none (its length is infinite): a way lies within
    its length of its node, so it is the same in every box that holds the tissue so
    far about the node.
    """
    if len(roots) == 0:
        return np.full(nodes, np.inf), np.full(nodes, -1, np.int64)
    # one node more, joined to every root: the ways to it are the ways to the nearest
    rows, columns = np.r_[a, b, np.full(len(roots), nodes)], np.r_[b, a, roots]
    lengths = np.r_[length, length, np.full(len(roots), 1e-9)]
    graph = coo_matrix((lengths, (rows, columns)), shape=(nodes + 1, nodes + 1)).tocsr()
    cost, following = dijkstra(
        graph, indices=nodes, return_predecessors=True, limit=reach + 1e-6
    )
    cost, following = cost[:nodes], following[:nodes].astype(np.int64)
    following = np.where(
        (following < 0) | (following == nodes) | ~np.isfinite(cost), -1, following
    )
    following[roots] = -1
    return cost, following


def _gathered(following: np.ndarray, cost: np.ndarray, reach: float) -> np.ndarray:
    """The number of nodes whose way passes through each node, itself included.
    ``following`` and ``cost`` are those of :func:`ways`. A node is counted when its
    way is at most ``reach`` long; one whose way is up to 1e-6 mm longer has a way and
    is not counted."""
    steps = np.zeros(len(following), np.int32)
    walker = np.flatnonzero(following >= 0)
    at = following[walker]
    while len(walker):  # every node walks its way and counts its steps
        steps[walker] += 1
        at = following[at]
        on = at >= 0
        walker, at = walker[on], at[on]
    through = (np.isfinite(cost) & (cost <= reach)).astype(np.int64)
    if len(through) == 0:
        return through
    farthest_first = np.argsort(-steps, kind="stable")
    level = steps[farthest_first]
    bounds = np.flatnonzero(np.r_[True, level[1:] != level[:-1], True])
    for k in range(len(bounds) - 1):  # from the far ends inward, one step at a time
        if level[bounds[k]] == 0:
            break
        nodes = farthest_first[bounds[k] : bounds[k + 1]]
        np.add.at(through, following[nodes], through[nodes])
    return through


def _innermost(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    centre: tuple[float, float],
    inner_limit: Callable[[np.ndarray], np.ndarray],
    depth: float,
) -> np.ndarray:
    """Which pieces are the innermost vessels of a bed: in each of 720 directions about
    ``centre`` the piece that comes nearest to it, if it does so less than ``depth`` mm
    outside the inner edge of the bed, whose radius in a direction ``inner_limit``
    gives. A piece is sampled at its ends, its quarters and its middle."""
    share = np.array(_SAMPLED_AT)
    from_x = (x[a][:, None] * (1 - share) + x[b][:, None] * share - centre[0]).ravel()
    from_y = (y[a][:, None] * (1 - share) + y[b][:, None] * share - centre[1]).ravel()
    piece = np.repeat(np.arange(len(a)), len(share))
    radius, direction = np.hypot(from_x, from_y), np.arctan2(from_y, from_x)
    near = radius < inner_limit(direction) + depth
    radius, direction, piece = radius[near], direction[near], piece[near]
    turn = np.floor((direction + np.pi) / (2 * np.pi) * _DIRECTIONS).astype(np.int64)
    turn %= _DIRECTIONS
    nearest_first = np.lexsort((radius, turn))
    first = nearest_first
    if len(nearest_first):
        of_turn = turn[nearest_first]
        first = nearest_first[np.r_[True, of_turn[1:] != of_turn[:-1]]]
    innermost = np.zeros(len(a), bool)
    innermost[piece[first]] = True
    return innermost


def grow_bed(
    key: np.uint64,
    bed: int,
    box: Box,
    length: Field,
    depth: Field,
    barrier: Barrier,
    axis: Axis,
    places: Places,
    params: dict[str, Any],
    lumen: float,
    plateau: float,
    centre: tuple[float, float] | None = None,
    inner_limit: Callable[[np.ndarray], np.ndarray] | None = None,
    can_dive: Mask | None = None,
    rim: Barrier | None = None,
    rise: Mask | None = None,
    stop: Mask | None = None,
    warp: Field | None = None,
    node_depth: Callable[..., np.ndarray] | None = None,
) -> Bed:
    """Grow the bed ``bed`` (1 superficial, 2 intermediate, 3 deep) of an eye in a
    box: choose its seeds and their tips, let it grow from them and from its places,
    take out what a bed loses, and give every piece that is left its lumen, its kind
    and role, its name and the direction in which blood is meant to run.

    ``key`` is the key of the eye (``tissue.seed_key``); the numbers of a bed are
    drawn under a key of its own that is made of it, so two beds of one eye share
    none. ``box`` is the box that is grown, x0, x1, y0, y1; nothing holds a tip inside
    it. ``params`` is a dictionary of parameters, of which the rules of a tip
    (``GROW_NAMES``, for this bed), ``a1`` and ``lumen_clip`` are read. ``lumen`` is
    the capillary lumen of the eye in mm and ``plateau`` the length of the bed where
    it is whole, in mm per mm^2.

    What the bed is told of the tissue, as functions of places: ``length(x, y)``, the
    mm of vessel per mm^2 that are asked for, and ``axis(x, y)``, the axis to which
    tips lean with its coherence, both as they are read on a lattice at absolute
    coordinates, so that a place reads the same in every box; ``depth(x, y)``, how
    deep the bed lies (mm); ``barrier(x, y)``, how deep a place lies in the margin
    before what may not be entered, with the direction out of it. Optional:
    ``can_dive``, ``rim``, ``rise`` and ``stop`` as :func:`grow` takes them;
    ``warp(x, y)``, the share of the waviness of the tissue that a node takes (without
    it the ends of the innermost vessels take ``ring_warp`` and every other node all of
    it); and ``node_depth``, a rule that gives the nodes their depth by the graph of
    the bed where ``depth`` gives it by the place alone. It is called once, with the
    nodes x and y, the pieces a and b, the strand of every piece (a number from 0), the
    name of every strand, the junctions at the two ends of every strand (-1 and -1 for
    a ring without one) and which nodes are held, and returns one depth per node. Its
    nodes are all that the bed made, also those on which no piece stands any more, and
    its pieces those that are left, each as it was made.

    ``centre`` and ``inner_limit`` are given where the innermost vessels of the bed
    are to be marked: the point about which the bed has an inner edge, and the radius
    of that edge in a direction (radians from +x towards +y). Of the pieces that come
    within ``ring_depth`` of the edge, the nearest to the centre in each of 720
    directions is innermost; where it is a capillary of the bed, its role becomes that
    of the terminal ring in the superficial bed and that of an innermost capillary in
    a deeper one. The ends of the innermost pieces are the nodes on the edge.

    How a bed is made of what growth leaves, in this order. Nodes that agree to 1e-7
    mm are one, the first made; of two pieces between the same two nodes the first
    stays. Crossings get nodes. Blind ends regress, but for a place and for the end of
    a tip that left the plane or joined the bed above, and a mesh that is too small
    loses its longest side. Junctions of four become junctions of three, but for
    places. A piece on a way to a draining place, or from a feeding place, is wider by
    the number of nodes that it gathers from, or hands on to, by ways of at most
    ``gather_reach``: that number over the nodes of ``gather`` mm of vessel, to the
    power ``gather_power``, from 1 to ``widest_venous`` or ``widest_arterial``; on both
    ways it takes the larger of the two. The name of a piece is a hash of the 1 um
    cell of its middle, and that of a strand the least name of its pieces. The lumen of
    a piece is that of the eye times ``lumen_base``, times a number of its strand
    that is held within the two factors of ``lumen_clip``, times a ripple along it,
    times what it gathers. A piece that is wider from the feeding side by 0.98 of
    ``a1`` or more, and by no less than from the draining side, is an arteriole of the
    bed; another that is wider by as much from the draining side is a venule of the
    bed; the rest are its capillaries. A vessel that was laid between places is what
    its place says, and the first steps of an arm of a pathway are a vessel of that
    pathway, at least as wide as its arm.

    Raises ``ValueError`` for a bed that is none of the three, for parameters that
    lack a rule or hold one that cannot be followed, for a lumen or a plateau that is
    no length above 0, for a box that is none, for places that are not what
    ``Places`` holds, and for what it is told of the tissue where that is no function
    of places or does not return one array for the places that it is asked for, or
    three (the barrier, the axis, the rim); ``TypeError`` for a key that is not one
    unsigned 64-bit number.
    """
    of_bed = rules(params, bed)
    bed = int(bed)
    read = _bed_rules(of_bed, params)
    box = _checked_box(box)
    lumen = _length(lumen, "The capillary lumen of the eye (lumen), in mm,")
    plateau = _length(plateau, "The length of a bed on its plateau, in mm per mm^2,")
    if centre is not None:
        try:
            centre_x, centre_y = (float(value) for value in centre)
        except (TypeError, ValueError):
            centre_x = centre_y = math.nan
        if not (math.isfinite(centre_x) and math.isfinite(centre_y)):
            raise ValueError(
                "The point about which a bed has its inner edge (centre) is x and y in "
                f"mm, two finite numbers; got {centre!r}."
            )
        centre = (centre_x, centre_y)
    if not isinstance(key, np.uint64):
        raise TypeError(
            "The key of a bed is that of its eye, one unsigned 64-bit number as "
            f"tissue.seed_key gives it; got {key!r}."
        )
    standing = _standing_places(places)
    count = len(standing.xy)
    bed_key = tissue.hash_u64(key, tissue.STREAMS["bed"], bed)
    length, depth = _of_places(length, "length"), _of_places(depth, "depth")
    barrier, axis = _of_places(barrier, "barrier", 3), _of_places(axis, "axis", 3)
    can_dive, rim = _of_places(can_dive, "can_dive"), _of_places(rim, "rim", 3)
    rise, stop = _of_places(rise, "rise"), _of_places(stop, "stop")
    warp = _of_places(warp, "warp")

    fixed, tips, second = _before_the_first_round(
        bed_key,
        tissue.STREAMS[f"seeds_{bed}"],
        box,
        read,
        plateau,
        length,
        barrier,
        axis,
        standing,
    )
    driven_for = _drive(read, plateau, length)
    grown = grow(
        bed_key,
        box,
        fixed,
        tips,
        axis,
        barrier,
        of_bed,
        lambda x, y: read.room / driven_for(x, y),
        second=second,
        can_dive=can_dive,
        rim=rim,
        rise=rise,
        stop=stop,
    )
    left = _as_one_graph(grown, fixed, count)
    _lose(left, bed_key, count, read.tiny)
    x, y, a, b, held = left.x, left.y, left.a, left.b, left.held
    nodes = len(x)
    pieces_at = np.bincount(np.r_[a, b], minlength=nodes)
    used = pieces_at > 0

    # The way of the blood, from geometry: a piece on a way to a draining place, or
    # from a feeding place, is wider by what it gathers, or hands on.
    long = np.hypot(x[a] - x[b], y[a] - y[b])
    reach = read.gather_reach
    draining = np.flatnonzero(standing.what == _DRAINING)
    feeding = np.flatnonzero(standing.what == _FEEDING)
    out, next_out = ways(nodes, a, b, long, draining, reach)
    back, next_back = ways(nodes, a, b, long, feeding, reach)
    on_out = (next_out[a] == b) | (next_out[b] == a)
    on_back = (next_back[a] == b) | (next_back[b] == a)
    far_out = np.where(next_out[a] == b, a, b)
    far_back = np.where(next_back[a] == b, a, b)
    of_one = read.gather / read.step
    gathers = _gathered(next_out, out, reach)[far_out] / of_one
    hands_on = _gathered(next_back, back, reach)[far_back] / of_one
    wide_out = np.where(
        on_out, np.clip(gathers**read.gather_power, 1.0, read.widest_venous), 1.0
    )
    wide_back = np.where(
        on_back, np.clip(hands_on**read.gather_power, 1.0, read.widest_arterial), 1.0
    )

    # Lumens: one number for every strand, a ripple along it, and what the piece
    # gathers. A piece is named by the 1 um cell of its middle, a strand by the least
    # name of its pieces, and the number of a strand is drawn from its name mixed again.
    strand, strands, _, end_a, end_b = chains(nodes, a, b, held)
    middle_x, middle_y = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    name = tissue.hash_u64(
        bed_key, tissue.STREAMS["lumen"], *tissue.cell_names(middle_x, middle_y)
    )
    strand_name = np.full(strands, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(strand_name, strand, name)
    of_strand = tissue.normal_of(tissue.rehash(strand_name)[strand])
    own = np.clip(np.exp(read.lumen_sd * of_strand), *read.own_lumen)
    ripple = tissue.noise(
        np.stack([middle_x, middle_y], axis=-1),
        tissue.waves(bed_key, tissue.STREAMS["ripple"], read.ripple_lengths, component=0),
    )
    own = own * np.exp(read.ripple * np.clip(ripple, -2.0, 2.0))
    radius = 0.5 * lumen * read.lumen_base * own * np.maximum(wide_out, wide_back)

    # Kinds and roles: a capillary of the bed, or an arteriole or a venule of it where
    # it gathers enough for one; the first steps of an arm and the vessels that were
    # laid between places are what their place says.
    kind = np.full(len(a), _CAPILLARY, np.int64)
    role = np.full(len(a), _CAPILLARY_OF_A_BED, np.int64)
    pathway = np.full(len(a), -1, np.int64)
    arteriole = (wide_back >= read.wide * _WIDE_FROM) & (wide_back >= wide_out)
    venule = (wide_out >= read.wide * _WIDE_FROM) & ~arteriole
    kind[arteriole], role[arteriole] = _ARTERY, _ARTERIOLE_OF_A_BED
    kind[venule], role[venule] = _VEIN, _VENULE_OF_A_BED
    of_seeds = len(tips["node"]) - len(standing.tips["place"])
    attribute = np.r_[np.full(of_seeds, -1, np.int64), standing.tips["attribute"]]
    armed = left.arm_step & (left.tip >= 0) & (left.tip < len(attribute))
    if len(attribute):
        armed &= attribute[np.clip(left.tip, 0, len(attribute) - 1)] >= 0
    if armed.any():
        arm = attribute[left.tip[armed]]
        radius[armed] = np.maximum(radius[armed], standing.arms["radius"][arm])
        kind[armed], role[armed] = standing.arms["kind"][arm], standing.arms["role"][arm]
        pathway[armed] = standing.arms["pathway"][arm]
    laid = np.flatnonzero(left.link >= 0)
    link = left.link[laid]
    radius[laid] = standing.links["radius"][link]
    kind[laid], role[laid] = standing.links["kind"][link], standing.links["role"][link]
    pathway[laid] = standing.links["pathway"][link]

    # The innermost vessels, and the nodes on the edge.
    on_edge = np.zeros(nodes, bool)
    if centre is not None and inner_limit is not None and len(a):
        innermost = _innermost(x, y, a, b, centre, inner_limit, read.ring_depth)
        role[innermost & (role == _CAPILLARY_OF_A_BED)] = (
            _TERMINAL_RING if bed == 1 else _INNERMOST_OF_A_DEEPER_BED
        )
        on_edge[a[innermost]] = True
        on_edge[b[innermost]] = True

    # Depth and waviness of the nodes that the bed made: those on which a piece stands
    # and that were no nodes of the field before.
    in_field = np.full(nodes, -1, np.int64)
    in_field[:count] = standing.node
    new = used & (in_field < 0)
    deep, wavy = np.full(nodes, np.nan), np.full(nodes, np.nan)
    if node_depth is None:
        deep[new] = depth(x[new], y[new])
    else:
        deep[new] = node_depth(x, y, a, b, strand, strand_name, end_a, end_b, held)[new]
    if warp is None:
        wavy[new] = np.where(on_edge[new], read.ring_warp, 1.0)
    else:
        wavy[new] = warp(x[new], y[new])

    # As blood is meant to run: towards the draining place on a way to one, else away
    # from the feeding place on a way from one, else as the piece was made.
    turned = np.where(on_out, next_out[b] == a, np.where(on_back, next_back[a] == b, False))
    first, last = np.where(turned, b, a), np.where(turned, a, b)
    with np.errstate(invalid="ignore"):
        lean = np.where(np.isfinite(back) & np.isfinite(out), out - back, 0.0)
    number = np.cumsum(used) - 1
    dives = np.flatnonzero(used[left.dive_node])
    dive_node = left.dive_node[dives]
    rise_node = left.rise_node[used[left.rise_node]]
    ended = grown["tip_end"]
    return Bed(
        x=x[used],
        y=y[used],
        depth=deep[used],
        warp=wavy[used],
        place_node=np.where(used[:count], number[:count], -1),
        of_place=np.flatnonzero(used) < count,
        a=number[first],
        b=number[last],
        radius=radius,
        kind=kind,
        role=role,
        pathway=pathway,
        factor=np.maximum(wide_out, wide_back),
        name=name,
        strand=strand_name[strand],
        lean=lean[used],
        way_out=out[used],
        on_edge=on_edge[used],
        dives=pd.DataFrame(
            dict(
                node=number[dive_node],
                x=x[dive_node],
                y=y[dive_node],
                hx=grown["dive_hx"][dives],
                hy=grown["dive_hy"][dives],
            )
        ),
        rises=pd.DataFrame(dict(node=number[rise_node], x=x[rise_node], y=y[rise_node])),
        counts=dict(
            seeds=len(fixed["x"]) - count,
            tips=len(ended),
            far_places=int(grown["far_places"]),
            crossings=int(left.crossings),
            fused=int((ended == _FUSED).sum()),
            ended=int((ended == _ENDED).sum()),
            unfused=int((ended == _UNFUSED).sum()),
            left_the_plane=len(dive_node),
            joined_the_bed_above=len(rise_node),
            pieces_grown=len(grown["a"]),
            pieces_kept=len(a),
            junctions_split=int(left.split),
            junctions_of_three=int((pieces_at == 3).sum()),
            junctions_of_four_or_more=int((pieces_at >= 4).sum()),
        ),
    )
