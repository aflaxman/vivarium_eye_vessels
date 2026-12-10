"""The capillary bed of the nerve fibre layer, behind the interface through which it is
exchanged.

The nerve fibre layer has capillaries of its own, above the superficial bed: long vessels
that run with the fibres towards the nerve head. How they are best laid is the least
settled part of the beds of an eye, so the bed is made behind an interface. A
*generator* is a function that is given a :class:`NerveFibreRequest` and returns a
:class:`NerveFibreBed`, and a field takes the bed of whatever generator it is given:

    request = NerveFibreRequest(key, layers, plan, box, drawn, nodes, pieces, feeding,
                                draining, lumen, params)
    bed = radial_capillaries(request)

The request is what stands in a field when the bed is laid: the eye, the box that the
field builds, its drawn vessels in pieces, the nodes and the pieces of its superficial
bed, and the nodes of drawn vessels at which blood may enter the bed or leave it where
no superficial bed is. The bed is what a generator adds to that: nodes and pieces of its
own, and joins that tie them to what stands.

**What every generator keeps.**

- It is a function of the request. Every choice in it is a hash of whole numbers that
  name something in the tissue (:mod:`~vivarium_eye_vessels.retina.tissue`), and it
  makes no random generator.
- What it lays at a place is the same in every box that holds the place with ``reach``
  to spare, so that two fields of an eye that overlap hold the same bed where they do.
- It adds, and changes nothing that it is given. A join ties one of its nodes to a node
  that stands (of the superficial bed, or of a drawn vessel) or to a point of a piece of
  the superficial bed, which the field then cuts there.
- Its pieces are radial capillaries of the nerve fibre layer. A join is the end of such
  a capillary where it dips to the bed below (role 10), a capillary between beds (11),
  or an arteriole or a venule that ties the bed to a drawn artery or vein (2, 3); the
  numbers are those of the roles in the files of a network. Only an arteriole or a
  venule can belong to a pathway.
- Every piece and every join has a name in the tissue, an unsigned 64-bit number that
  no other has, from which the field numbers the strands of the bed.

The field gives the nodes of the bed their share of the waviness of the tissue, writes
every piece along a smooth curve through the nodes that the piece names ``before`` and
``after`` it, and removes what is left as a blind end; a generator leaves that to it.
With the blind ends the field takes a strand that begins and ends at one node, or that
is a ring without a junction, where all its pieces carry the label of this bed (every
piece of a generator does, and every join but a capillary between beds). Beside the
second of two vessels between the same two nodes, of which a field keeps the one made
first whatever the two are, it takes nothing else with that label: its removal of what
lies on no way from a drawn artery to a drawn vein neither takes nor lists such a
piece. So what a generator lays on no such way in another form, as a part with a
junction of its own that hangs on one node does, stays in the network of the field.

**The generator of this module**, :func:`radial_capillaries`, lays long single
capillaries along the fibres, each on one level of the layer and tied at its two ends:
to the superficial bed beneath it, or, where there is none, as on the nerve head, to
the nearest drawn arteriole and venule. Of the layer model it reads the thickness of the
layer, the traits and the landmarks of the eye, and four parameters: the thickness from
which the layer has capillaries (``rpc_from``) and where and by how much its fibres lean
(``nfl_ring``, ``nfl_bend``, ``nfl_bend_floor``). It reads no member of the model that is
not public, so a subclass that changes the thickness of the layer changes the bed. Its
own numbers are the parameters of ``bed_params.PARAMS`` whose names begin with ``rpc``,
the lumens ``a1`` and ``v1`` and the spread of a lumen (``vessel_lumen_sd``,
``lumen_clip``). The numbers that stand in its rules are constants here: a change of
one is a change of the rule.

Lengths are mm and places are in the frame of the growth engine: the fovea at the
origin, the disc at positive x. A box is that of :mod:`tissue`: x0, x1, y0, y1.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from numbers import Real
from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.special import ndtri

from vivarium_eye_vessels.retina import bed_params, tissue
from vivarium_eye_vessels.retina.fields import Drawn
from vivarium_eye_vessels.retina.layers import Layers
from vivarium_eye_vessels.retina.tissue import Box
from vivarium_eye_vessels.retina.wiring import EyePlan

# The roles that a bed of the nerve fibre layer gives, by their numbers in the files of
# a network: an arteriole and a venule of a bed, a radial capillary of the nerve fibre
# layer and a capillary between beds.
_ARTERIOLE, _VENULE, _RADIAL_CAPILLARY, _BETWEEN_BEDS = 2, 3, 10, 11
_ROLES_OF_A_JOIN = (_RADIAL_CAPILLARY, _BETWEEN_BEDS, _ARTERIOLE, _VENULE)
_ROLES_WITH_A_PATHWAY = (_ARTERIOLE, _VENULE)
# The end from which a join runs: the node of the bed, or the node that stands.
_OWN, _NODE = "own", "node"

# What a column of a table holds: whole numbers, finite numbers, numbers that may be
# none (NaN), names in the tissue (unsigned 64 bit) or words.
_WHOLE, _NUMBER, _NUMBER_OR_NONE, _NAME, _WORD = "whole", "number", "share", "name", "word"
_KIND_TYPES = {
    _WHOLE: np.int64,
    _NUMBER: np.float64,
    _NUMBER_OR_NONE: np.float64,
    _NAME: np.uint64,
    _WORD: object,
}
_DRAWN = dict(x=_NUMBER, y=_NUMBER, depth=_NUMBER, radius=_NUMBER, vtype=_WHOLE, row=_WHOLE)
_NODES = dict(node=_WHOLE, x=_NUMBER, y=_NUMBER, depth=_NUMBER, lean=_NUMBER)
_PIECES = dict(a=_WHOLE, b=_WHOLE, name=_NAME)
_FEEDING = dict(node=_WHOLE, x=_NUMBER, y=_NUMBER, pathway=_WHOLE)
_DRAINING = dict(node=_WHOLE, x=_NUMBER, y=_NUMBER)
_JOINS = dict(
    own=_WHOLE,
    node=_WHOLE,
    piece=_WHOLE,
    share=_NUMBER_OR_NONE,
    first=_WORD,
    radius=_NUMBER,
    role=_WHOLE,
    pathway=_WHOLE,
    name=_NAME,
)
# mm: no capillary has a lumen this wide; a number from here on is not in mm
_NO_LUMEN = 0.1

# The numbers of the rule of radial capillaries.
# Candidates: the points of a process of this many per mm^2, drawn tile by tile in
# tiles of this side (mm) at absolute coordinates.
_CANDIDATES_PER_MM2 = 520.0
_TILE = 0.25
# A candidate stays where more capillaries than this are asked for per mm across the
# fibres, and farther than this many disc radii from the centre of the disc.
_FEWEST_PER_MM = 1.5
_CUP = 0.55
# A candidate keeps others out of an ellipse: this share of rpc_length along the
# fibres, and this over the number per mm across them (mm, semi-axes).
_ELLIPSE_ALONG = 0.55
_ELLIPSE_ACROSS = 0.567
# A capillary is traced in steps of this length (mm) and swings sideways by this much
# (mm) per step and unit of a noise with wavelengths between these two (mm).
_STEP = 0.012
_SWING = 0.0016
_SWING_LENGTHS = (0.12, 0.5)
# A side of a capillary ends within this many disc radii of the centre of the disc,
_DISC_END = 0.5
# and before the wall of a drawn vessel of this lumen (um) or more: within its radius
# and this much (mm) of the nearest of its nodes, looked for this far (mm).
_WIDE_UM = 30.0
_BEFORE_A_WALL = 0.004
_WIDE_WITHIN = 0.12
# A capillary of fewer points than this is none.
_FEWEST_POINTS = 8
# mm: no node of a capillary lies nearer to the inner limiting membrane.
_SHALLOWEST = 0.010
# The normal number of a lumen is the quantile of a share held this far from 0 and 1.
_QUANTILE_WITHIN = 1e-4
# The draws of a capillary under its name (i, j, k): its length, its level and its
# lumen; the name of the join at its end e is the draw 4 + e, that of its piece m the
# draw 10 + m.
_DRAW_LENGTH, _DRAW_LEVEL, _DRAW_LUMEN = 1, 2, 3
_DRAW_END = 4
_DRAW_PIECE = 10
# What became of an end of a capillary: nothing, a join to a node of the superficial
# bed, a tie to a feeding node or a tie to a draining node.
_LOOSE, _JOINED, _FED, _DRAINED = 0, 1, 2, 3
# Pairs of candidates are held against their ellipses this many at a time.
_PAIRS_AT_A_TIME = 1 << 20


def _given(value: Any) -> str:
    """What was given where something else is taken, in a few words."""
    if isinstance(value, np.ndarray):
        return f"an array of the type {value.dtype} and the shape {value.shape}"
    if isinstance(value, pd.DataFrame):
        return f"a table with the columns {list(value.columns)}"
    return (
        repr(value)
        if isinstance(value, (Real, str, tuple, type(None)))
        else type(value).__name__
    )


def _array(values: Any, kind: str, what: str) -> np.ndarray:
    """Values in a row as an array of one kind (64-bit whole numbers, finite numbers,
    numbers or NaN, unsigned 64-bit names, words), or an error that says ``what`` they
    are. An empty row is of every kind."""
    given = np.asarray(values)
    if given.ndim != 1:
        raise ValueError(f"{what} is one entry after the other; got {_given(given)}.")
    if len(given) == 0:
        return np.zeros(0, _KIND_TYPES[kind])
    if kind == _NAME:
        if given.dtype != np.uint64:
            raise TypeError(
                f"{what} holds names in the tissue, unsigned 64-bit numbers as a hash "
                f"makes them; got the type {given.dtype}."
            )
        return given
    if kind == _WORD:
        return given.astype(object)
    numbers = given.dtype.kind in "iuf"
    if numbers and kind != _NUMBER_OR_NONE and given.dtype.kind == "f":
        numbers = bool(np.all(np.isfinite(given)))
    if numbers and kind == _WHOLE and given.dtype.kind == "f":
        numbers = bool(np.all(given == np.rint(given)))
    if not numbers:
        asked = "whole numbers" if kind == _WHOLE else "numbers"
        raise ValueError(f"{what} holds {asked}; got {_given(given)}.")
    return given.astype(_KIND_TYPES[kind])


def _columns(table: Any, kinds: dict[str, str], what: str) -> dict[str, np.ndarray]:
    """The columns of a table as arrays of the kinds asked for, by their names, or an
    error that names the table and what it lacks."""
    if not isinstance(table, pd.DataFrame):
        raise ValueError(
            f"{what} is a table with the columns {', '.join(kinds)}; got {_given(table)}."
        )
    missing = [name for name in kinds if name not in table.columns]
    if missing:
        raise ValueError(
            f"{what} is a table with the columns {', '.join(kinds)}; this one has "
            f"{list(table.columns)} and lacks {missing}."
        )
    return {
        name: _array(
            table[name].to_numpy(),
            kind,
            f"The column {name!r} of {what[0].lower()}{what[1:]}",
        )
        for name, kind in kinds.items()
    }


def _table(columns: dict[str, np.ndarray], kinds: dict[str, str]) -> pd.DataFrame:
    """A table of the columns of ``kinds``, each of the type of its kind."""
    return pd.DataFrame(
        {
            name: pd.Series(columns[name], dtype=_KIND_TYPES[kind])
            for name, kind in kinds.items()
        }
    )


def _refuse(broken: np.ndarray, said: str) -> None:
    """Raise ``ValueError`` with what is ``said`` of the entries that break a rule and
    the first of them, if any does."""
    rows = np.flatnonzero(broken)
    if len(rows):
        raise ValueError(f"{said} (entry {rows[0]}, and {len(rows) - 1} more).")


def _checked_box(box: Any) -> Box:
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
            "The box of a request is x0, x1, y0, y1 in mm: four finite numbers with "
            f"x0 <= x1 and y0 <= y1; got {box!r}."
        )
    return x0, x1, y0, y1


def _drawn_nodes(drawn: Any) -> dict[str, np.ndarray]:
    """The nodes of the drawn vessels of a box by the names of their entries, or an
    error that says what they are."""
    said = (
        "The drawn vessels of a request are those of its box in pieces, as fields.drawn "
        f"gives them: per node {', '.join(_DRAWN)}"
    )
    missing = [name for name in _DRAWN if not hasattr(drawn, name)]
    if missing:
        raise ValueError(f"{said}; got {type(drawn).__name__} without {missing}.")
    nodes = {
        name: _array(getattr(drawn, name), kind, f"The entry {name!r} of the drawn vessels")
        for name, kind in _DRAWN.items()
    }
    if len({len(values) for values in nodes.values()}) > 1:
        lengths = {name: len(values) for name, values in nodes.items()}
        raise ValueError(f"{said}, one entry each; got {lengths} entries.")
    return nodes


@dataclass(frozen=True, eq=False)
class NerveFibreRequest:
    """What a generator of the bed of the nerve fibre layer is given: what stands in a
    field when the bed is laid. A generator reads what it needs of it by name and
    changes none of it.

    ``key``
        The eye: what ``tissue.seed_key`` makes of its seed.
    ``layers``
        The layer model of the eye: the thickness of the nerve fibre layer, the
        direction of its fibres, the traits and the landmarks.
    ``plan``
        The plan of the eye: its drawn table and its pathways.
    ``box``
        The box in which the beds of the field are grown, x0, x1, y0, y1.
    ``drawn``
        The drawn vessels of the box in pieces (``fields.drawn``): per node ``x``,
        ``y``, ``depth``, ``radius``, ``vtype`` and ``row``.
    ``nodes``
        The nodes of the superficial bed, in the order of their creation: ``node`` (its
        number in the graph of the field), ``x``, ``y``, ``depth`` and ``lean`` (the
        way along the bed to where it is drained less the way from where it is fed,
        mm). A place at which the bed meets the trees is none of them.
    ``pieces``
        The pieces of the superficial bed: ``a`` and ``b`` (numbers of nodes in the
        graph of the field) and ``name`` (in the tissue, unsigned 64 bit).
    ``feeding``
        The nodes of drawn vessels that may feed the bed where no superficial bed is:
        ``node``, ``x``, ``y`` and ``pathway`` (the name of the arterial pathway on
        whose twig the node lies).
    ``draining``
        The nodes of drawn vessels that may drain it there: ``node``, ``x``, ``y``.
    ``lumen``
        The lumen of a capillary of the eye, mm.
    ``params``
        The parameters of the beds: overrides of ``bed_params.PARAMS``, refused as
        ``bed_params.parameters`` refuses them. The attribute holds every parameter in
        force.

    What is no such thing is refused with ``ValueError`` (``TypeError`` for a key and
    for names that are no unsigned 64-bit numbers), in a sentence that names it: a key
    that is not that of the eye of the layers, a plan of another eye, a box that is
    inside out, a table without one of its columns or with a column of another kind,
    and a lumen that is no length of a capillary in mm.
    """

    key: np.uint64
    layers: Layers
    plan: EyePlan
    box: Box
    drawn: Drawn
    nodes: pd.DataFrame
    pieces: pd.DataFrame
    feeding: pd.DataFrame
    draining: pd.DataFrame
    lumen: float
    params: dict[str, Any]

    def __post_init__(self) -> None:
        if not isinstance(self.key, np.uint64):
            raise TypeError(
                "The key of a request is the key of the eye, what tissue.seed_key makes "
                f"of its seed; got {_given(self.key)}."
            )
        if not isinstance(self.layers, Layers):
            raise ValueError(
                "The layers of a request are the layer model of the eye, a Layers; got "
                f"{_given(self.layers)}."
            )
        if tissue.seed_key(self.layers.seed) != self.key:
            raise ValueError(
                f"The key of a request is the key of the eye of its layers, of seed "
                f"{self.layers.seed}; got {self.key}."
            )
        if not isinstance(self.plan, EyePlan):
            raise ValueError(
                f"The plan of a request is the plan of the eye, an EyePlan; got "
                f"{_given(self.plan)}."
            )
        if self.plan.seed != self.layers.seed:
            raise ValueError(
                f"The plan of a request is the plan of the eye of its layers, of seed "
                f"{self.layers.seed}; this one is of seed {self.plan.seed}."
            )
        box = _checked_box(self.box)
        _drawn_nodes(self.drawn)
        _columns(self.nodes, _NODES, "The nodes of the superficial bed")
        _columns(self.pieces, _PIECES, "The pieces of the superficial bed")
        _columns(self.feeding, _FEEDING, "The feeding nodes of a request")
        _columns(self.draining, _DRAINING, "The draining nodes of a request")
        lumen = self.lumen
        if not (isinstance(lumen, Real) and 0.0 < lumen < _NO_LUMEN):
            raise ValueError(
                "The lumen of a request is that of a capillary of the eye in mm, a number "
                f"above 0 and below {_NO_LUMEN}; got {lumen!r}."
            )
        if not isinstance(self.params, dict):
            raise ValueError(
                "The parameters of a request are those of the capillary beds, a "
                f"dictionary of overrides of bed_params.PARAMS; got {_given(self.params)}."
            )
        object.__setattr__(self, "box", box)
        object.__setattr__(self, "lumen", float(lumen))
        object.__setattr__(self, "params", bed_params.parameters(self.params))


def _no_joins() -> pd.DataFrame:
    """The table of the joins of a bed that has none."""
    return _table(
        {name: np.zeros(0, _KIND_TYPES[kind]) for name, kind in _JOINS.items()}, _JOINS
    )


@dataclass(frozen=True, eq=False)
class NerveFibreBed:
    """What a generator of the bed of the nerve fibre layer returns: nodes and pieces
    of its own, and the joins that tie them to what stands in the field. Without an
    argument: a bed of nothing.

    ``x``, ``y``, ``depth``
        Its nodes: the place and the depth below the inner limiting membrane, mm.
    ``a``, ``b``
        Its pieces, each between two of its own nodes, by their numbers from 0.
    ``radius``
        The radius of the lumen of every piece, mm.
    ``name``
        The name of every piece in the tissue, unsigned 64 bit.
    ``before``, ``after``
        Per piece, the node of the bed that a smooth course runs through before ``a``
        and after ``b``; -1 where there is none. A bed of straight pieces has -1
        everywhere.
    ``joins``
        The ties to what stands, one row each: ``own`` (a node of the bed) and either
        ``node`` (a node of the graph of the field, as the request numbers them) or
        ``piece`` and ``share`` (a row of the pieces of the request and the share of
        its length, between 0 and 1, at which the field cuts it and makes the node);
        the one that is not meant is -1, and the share is then NaN. ``first`` says
        from which end the join runs, ``"own"`` or ``"node"``; ``radius`` is that of its
        lumen, mm; ``role`` its role in the files of a network (10 the end of a radial
        capillary that dips to the bed below, 11 a capillary between beds, 2 an
        arteriole and 3 a venule that tie the bed to a drawn vessel); ``pathway`` the
        name of the pathway that an arteriole or a venule belongs to, -1 for none;
        ``name`` the name of the join in the tissue.
    ``reach``
        How far from a place the generator reads to decide what stands there, mm.
    ``record``
        What the generator counted, for the description of a network: plain values
        that a JSON file gives back as they are.

    A bed that is none is refused with ``ValueError`` (``TypeError`` for names that are
    no unsigned 64-bit numbers), by what it breaks and the first entry that breaks it:
    nodes without a place or a depth, a piece that does not join two different nodes of
    the bed or has no lumen, a join without a node of the bed or without one thing that
    it ties to, a share outside 0 to 1, a role that no join has, a pathway on a
    capillary, a reach below 0.
    """

    x: np.ndarray = field(default_factory=lambda: np.zeros(0))
    y: np.ndarray = field(default_factory=lambda: np.zeros(0))
    depth: np.ndarray = field(default_factory=lambda: np.zeros(0))
    a: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    b: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    radius: np.ndarray = field(default_factory=lambda: np.zeros(0))
    name: np.ndarray = field(default_factory=lambda: np.zeros(0, np.uint64))
    before: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    after: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))
    joins: pd.DataFrame = field(default_factory=_no_joins)
    reach: float = 0.0
    record: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        of_nodes = {
            name: _array(
                getattr(self, name), _NUMBER, f"The entry {name!r} of the nodes of a bed"
            )
            for name in ("x", "y", "depth")
        }
        of_pieces = {
            name: _array(
                getattr(self, name), kind, f"The entry {name!r} of the pieces of a bed"
            )
            for name, kind in dict(
                a=_WHOLE, b=_WHOLE, radius=_NUMBER, name=_NAME, before=_WHOLE, after=_WHOLE
            ).items()
        }
        for what, entries in (("nodes", of_nodes), ("pieces", of_pieces)):
            if len({len(values) for values in entries.values()}) > 1:
                lengths = {name: len(values) for name, values in entries.items()}
                raise ValueError(
                    f"The {what} of a bed of the nerve fibre layer have one entry each "
                    f"under every name; got {lengths} entries."
                )
        nodes = len(of_nodes["x"])
        a, b = of_pieces["a"], of_pieces["b"]
        _refuse(
            (np.minimum(a, b) < 0) | (np.maximum(a, b) >= nodes) | (a == b),
            f"A piece of a bed joins two different nodes of the bed, of which it has {nodes}",
        )
        _refuse(
            ~(of_pieces["radius"] > 0.0), "A piece of a bed has a lumen, a radius above 0 mm"
        )
        for name in ("before", "after"):
            _refuse(
                (of_pieces[name] < -1) | (of_pieces[name] >= nodes),
                f"The node {name} a piece is -1 or a node of the bed, which has {nodes}",
            )
        joins = _columns(self.joins, _JOINS, "The joins of a bed")
        _refuse(
            (joins["own"] < 0) | (joins["own"] >= nodes),
            f"A join ties a node of the bed, of which it has {nodes}",
        )
        to_node, to_piece = joins["node"] >= 0, joins["piece"] >= 0
        _refuse(
            (to_node == to_piece) | (joins["node"] < -1) | (joins["piece"] < -1),
            "A join ties to one thing: a node of the graph of the field, or a piece of the "
            "superficial bed with the share of its length at which it is cut, and the "
            "other is -1",
        )
        with np.errstate(invalid="ignore"):
            inside = (joins["share"] > 0.0) & (joins["share"] < 1.0)
        _refuse(
            to_piece & ~inside, "The share at which a join cuts a piece lies between 0 and 1"
        )
        _refuse(
            ~np.isin(joins["first"], (_OWN, _NODE)),
            f"A join runs from its end {_OWN!r}, the node of the bed, or from its end "
            f"{_NODE!r}, what it ties to",
        )
        _refuse(~(joins["radius"] > 0.0), "A join has a lumen, a radius above 0 mm")
        _refuse(
            ~np.isin(joins["role"], _ROLES_OF_A_JOIN),
            f"A join has one of the roles {_ROLES_OF_A_JOIN}",
        )
        belongs = joins["pathway"] >= 0
        _refuse(
            (joins["pathway"] < -1)
            | (belongs & ~np.isin(joins["role"], _ROLES_WITH_A_PATHWAY)),
            f"The pathway of a join is a name from 0 up on an arteriole or a venule "
            f"(roles {_ROLES_WITH_A_PATHWAY}) and -1 on every other join",
        )
        joins["share"] = np.where(to_piece, joins["share"], np.nan)
        reach = self.reach
        a_number = isinstance(reach, Real) and not isinstance(reach, (bool, np.bool_))
        if not (a_number and 0.0 <= reach < math.inf):
            raise ValueError(
                f"The reach of a bed is a length from 0 mm up, how far its generator "
                f"reads from a place; got {reach!r}."
            )
        try:
            plain = (
                isinstance(self.record, dict)
                and json.loads(json.dumps(self.record)) == self.record
            )
        except (TypeError, ValueError):
            plain = False
        if not plain:
            raise ValueError(
                "The record of a bed is a dictionary of plain values that a JSON file "
                f"gives back as they are; got {self.record!r}."
            )
        for name, values in (of_nodes | of_pieces).items():
            object.__setattr__(self, name, values)
        object.__setattr__(self, "joins", _table(joins, _JOINS))
        object.__setattr__(self, "reach", float(reach))


def _smoothstep(t: np.ndarray) -> np.ndarray:
    """0 up to t = 0, 1 from t = 1, and 3 t^2 - 2 t^3 between."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _normal(share: np.ndarray) -> np.ndarray:
    """The normal number of each share of 0 to 1: its normal quantile, the share held
    a little away from 0 and from 1."""
    return ndtri(np.clip(share, _QUANTILE_WITHIN, 1 - _QUANTILE_WITHIN))


def _meaning(params: dict[str, Any], layers: Layers) -> None:
    """Raise ``ValueError`` for a parameter with which the rule of radial capillaries
    says nothing."""
    least_gap = params["rpc_spacing_um"][2]
    shortest, longest = params["rpc_length_range"]
    shallow, deep = params["rpc_depth"]
    narrowest, widest = params["lumen_clip"]
    refused = {
        "rpc_spacing_um": (
            not least_gap > 0.0,
            "its third number, the least gap, is above 0",
        ),
        "rpc_full_um": (
            not params["rpc_full_um"] > layers.params["rpc_from"],
            f"it is above rpc_from of the layer model ({layers.params['rpc_from']}), the "
            "thickness from which the layer has capillaries",
        ),
        "rpc_more": (params["rpc_more"] < 0.0, "it is no share below 0"),
        "rpc_length": (not params["rpc_length"] > 0.0, "it is a length above 0"),
        "rpc_length_range": (
            not 0.0 < shortest <= longest,
            "it is two lengths above 0, the shorter first",
        ),
        "rpc_depth": (
            not 0.0 <= shallow <= deep <= 1.0,
            "it is two shares of the layer from 0 to 1, the shallower first",
        ),
        "rpc_join": (params["rpc_join"] < 0.0, "it is no distance below 0"),
        "rpc_reach": (params["rpc_reach"] < 0.0, "it is no distance below 0"),
        "a1": (not params["a1"] > 0.0, "it is a lumen above 0"),
        "v1": (not params["v1"] > 0.0, "it is a lumen above 0"),
        "vessel_lumen_sd": (params["vessel_lumen_sd"] < 0.0, "it is no spread below 0"),
        "lumen_clip": (
            not 0.0 < narrowest <= widest,
            "it is two factors above 0, the lesser first",
        ),
    }
    for name, (wrong, asked) in refused.items():
        if wrong:
            raise ValueError(
                f"Parameter {name!r} of the capillary beds is {params[name]!r}; the bed of "
                f"the nerve fibre layer asks that {asked}."
            )


def _nerve_head(layers: Layers) -> tuple[np.ndarray, float]:
    """The centre of the disc of an eye, (2,), and the radius of the disc, mm."""
    disc = np.array(layers.anat["disc"], dtype=float).ravel()[:2]
    return disc, float(layers.anat["disc_radius"])


def _layer(layers: Layers, places: np.ndarray) -> np.ndarray:
    """The thickness of the nerve fibre layer at places (n, 2), mm."""
    return layers.thickness(places[:, 0], places[:, 1])["nfl"]


def _fibre_direction(layers: Layers, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The unit vector (n, 2) along the nerve fibres at places, pointing towards the
    disc.

    The fibres leave the disc radially. Beyond the circle on which the layer model
    gives the layer round the disc, and off the directions of the fovea and of the far
    arcades, they lean to the side of the fovea, the more the farther from the disc
    and the more across that direction they started: to the unit vector away from the
    disc is added, across it and on the side of the fovea, its distance times the lean
    of the bundles per mm times the square of the sine of the angle from the direction
    of the fovea.
    """
    p = layers.params
    disc, _ = _nerve_head(layers)
    to_fovea = -disc / np.hypot(*disc)
    vx, vy = np.asarray(x) - disc[0], np.asarray(y) - disc[1]
    distance = np.maximum(np.hypot(vx, vy), 1e-6)
    ex, ey = vx / distance, vy / distance
    along = ex * to_fovea[0] + ey * to_fovea[1]
    across = -(to_fovea[0] * ey - to_fovea[1] * ex)
    phi = np.arctan2(across, along)
    tx, ty = -ey, ex
    turn = np.sign(to_fovea[0] * tx + to_fovea[1] * ty)
    leaning = (
        np.sin(phi) ** 2
        * (distance > p["nfl_ring"])
        * (np.abs(np.degrees(phi)) > p["nfl_bend_floor"])
    )
    slope = distance * np.deg2rad(p["nfl_bend"]) * leaning
    fx, fy = ex + slope * turn * tx, ey + slope * turn * ty
    norm = np.hypot(fx, fy)
    return -np.column_stack([fx / norm, fy / norm])


def _points_of_a_tile(share: np.ndarray) -> np.ndarray:
    """How many candidates a tile holds, for the share of 0 to 1 that the tile draws:
    the quantile of a Poisson number with the mean of a tile, the least count that
    such a number does not pass with a probability of at least that share."""
    mean = _CANDIDATES_PER_MM2 * _TILE * _TILE
    term = math.exp(-mean)
    reached = [term]
    count = 0
    while count < mean or term > 2.0**-64:
        count += 1
        term *= mean / count
        reached.append(reached[-1] + term)
    return np.minimum(np.searchsorted(reached, share, side="left"), len(reached) - 1)


def _candidates(key: np.uint64, box: Box) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The candidates of an eye that lie in a box (x0 <= x < x1, y0 <= y < y1): their
    names (n, 3), their places (n, 2) in mm and their marks (n,) in 0 to 1, in the
    order of the names.

    The candidates are the points of a process that is fixed in the tissue, drawn tile
    by tile at absolute coordinates: the number of points of the tile (i, j) and the
    place and the mark of its point k are hashes of the eye and of these whole
    numbers, and (i, j, k) is the name of the point. A box holds the candidates of
    every larger box that fall into it.
    """
    x0, x1, y0, y1 = box
    stream = tissue.STREAMS["nfl_points"]
    columns = np.arange(math.floor(x0 / _TILE), math.floor(x1 / _TILE) + 1, dtype=np.int64)
    rows = np.arange(math.floor(y0 / _TILE), math.floor(y1 / _TILE) + 1, dtype=np.int64)
    i, j = (index.ravel() for index in np.meshgrid(columns, rows, indexing="ij"))
    count = _points_of_a_tile(tissue.hash01(key, stream, i, j, np.int64(0)))
    first = np.repeat(np.cumsum(count) - count, count)
    i, j = np.repeat(i, count), np.repeat(j, count)
    k = np.arange(len(i), dtype=np.int64) - first
    x = _TILE * (i + tissue.hash01(key, stream, i, j, k + 1, np.int64(1)))
    y = _TILE * (j + tissue.hash01(key, stream, i, j, k + 1, np.int64(2)))
    mark = tissue.hash01(key, stream, i, j, k + 1, np.int64(3))
    inside = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    return np.column_stack([i, j, k])[inside], np.column_stack([x, y])[inside], mark[inside]


def _per_mm(layers: Layers, params: dict[str, Any], places: np.ndarray) -> np.ndarray:
    """How many capillaries are asked for per mm across the fibres at places (n, 2):
    one over their gap, which narrows as the layer thickens, times the share to which
    the layer has capillaries at its thickness, the two density traits of the eye and
    the share that is asked for."""
    widest_gap, narrowing, least_gap = params["rpc_spacing_um"]
    begins = layers.params["rpc_from"]
    layer = 1e3 * _layer(layers, places)
    per_mm = (
        1e3
        / np.maximum(least_gap, widest_gap - narrowing * layer)
        * _smoothstep((layer - begins) / (params["rpc_full_um"] - begins))
    )
    return (
        per_mm
        * layers.traits["density"]
        * layers.traits["density_bed_0"]
        * params["rpc_more"]
    )


def _thin(
    places: np.ndarray,
    mark: np.ndarray,
    along: np.ndarray,
    across: np.ndarray,
    direction: np.ndarray,
) -> np.ndarray:
    """Which of the candidates at ``places`` (n, 2) stay: a candidate goes when another
    with a lower mark lies inside its ellipse, whose semi-axes are ``along`` its
    ``direction`` (n, 2; a unit vector) and ``across`` it, mm. One pass: a candidate
    that goes still takes others with it. The others are looked for within the
    greatest of ``along``."""
    goes = np.zeros(len(places), bool)
    if len(places) == 0:
        return ~goes
    pairs = cKDTree(places).query_pairs(float(np.max(along)), output_type="ndarray")
    for begin in range(0, len(pairs), _PAIRS_AT_A_TIME):
        some = pairs[begin : begin + _PAIRS_AT_A_TIME]
        i = np.concatenate([some[:, 0], some[:, 1]])
        j = np.concatenate([some[:, 1], some[:, 0]])
        delta = places[j] - places[i]
        u = delta[:, 0] * direction[i, 0] + delta[:, 1] * direction[i, 1]
        v = -delta[:, 0] * direction[i, 1] + delta[:, 1] * direction[i, 0]
        inside = (u / along[i]) ** 2 + (v / across[i]) ** 2 < 1.0
        goes[i[inside & (mark[j] < mark[i])]] = True
    return ~goes


def _capillary_draws(
    key: np.uint64, names: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The three numbers in [0, 1) of the capillary of every name (n, 3): for its
    length, for its level in the layer and for its lumen."""
    stream = tissue.STREAMS["nfl_capillary"]
    i, j, k = names[:, 0], names[:, 1], names[:, 2]
    length, level, lumen = (
        tissue.hash01(key, stream, i, j, k, np.int64(draw))
        for draw in (_DRAW_LENGTH, _DRAW_LEVEL, _DRAW_LUMEN)
    )
    return length, level, lumen


def _swing_waves(key: np.uint64) -> tuple[np.ndarray, np.ndarray]:
    """The waves of the noise by which a capillary swings sideways as it is traced."""
    return tissue.waves(key, tissue.STREAMS["nfl_wave"], _SWING_LENGTHS, component=0)


def _trace(
    way: float,
    start: np.ndarray,
    length: np.ndarray,
    layers: Layers,
    waves: tuple[np.ndarray, np.ndarray],
    wide: tuple[cKDTree, np.ndarray] | None,
) -> tuple[np.ndarray, np.ndarray]:
    """One side of every capillary, traced from its candidate at ``start`` (n, 2)
    along the fibres: towards the disc (``way`` +1) or away from it (-1). Returns the
    places after every step (steps, n, 2) and the number of steps of each side (n,).

    A step goes from where the march stands by the length of a step along the
    direction of the fibres there, and sideways, to the left of that direction on
    both ways, by the noise of ``waves`` at that place. A side ends before the first
    step that would pass half the ``length`` of the capillary, or whose place lies
    where the layer has no capillaries, on the inner part of the nerve head, or before
    the wall of a wide drawn vessel (``wide``: a tree of the nodes of such vessels and
    their radii).
    """
    disc, disc_radius = _nerve_head(layers)
    begins = layers.params["rpc_from"]
    steps = int(np.ceil(0.5 * length.max() / _STEP))
    place = start
    alive = np.ones(len(start), bool)
    places = np.empty((steps, len(start), 2))
    taken = np.zeros(len(start), np.int64)
    for number in range(1, steps + 1):
        heading = _fibre_direction(layers, place[:, 0], place[:, 1])
        left = np.column_stack([-heading[:, 1], heading[:, 0]])
        place = (
            place
            + way * _STEP * heading
            + _SWING * tissue.noise(place, waves)[:, None] * left
        )
        alive &= number * _STEP <= 0.5 * length
        alive &= 1e3 * _layer(layers, place) > begins
        alive &= (
            np.hypot(place[:, 0] - disc[0], place[:, 1] - disc[1]) > _DISC_END * disc_radius
        )
        if wide is not None:
            tree, radius = wide
            distance, nearest = tree.query(place, distance_upper_bound=_WIDE_WITHIN)
            found = np.isfinite(distance)
            found[found] = distance[found] < radius[nearest[found]] + _BEFORE_A_WALL
            alive &= ~found
        places[number - 1] = place
        taken += alive
    return places, taken


def _by_distance(places: np.ndarray, found: list[int], end: np.ndarray) -> np.ndarray:
    """The rows ``found`` of ``places`` (n, 2) in the order of their distance from
    ``end``, then of x, then of y."""
    rows = np.asarray(found, dtype=np.int64)
    x, y = places[rows, 0], places[rows, 1]
    return rows[np.lexsort((y, x, np.hypot(x - end[0], y - end[1])))]


def _ends(
    params: dict[str, Any],
    nodes: dict[str, np.ndarray],
    feeding: dict[str, np.ndarray],
    draining: dict[str, np.ndarray],
    ends: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """What becomes of the two ends of every capillary, ``ends`` (n, 2, 2): end 0 away
    from the disc and end 1 towards it. Returns, per capillary and end, what the end is
    (loose, joined to a node of the superficial bed, tied to a feeding node, tied to a
    draining node) and the row of that node in its table, -1 for none.

    An end joins the superficial bed when nodes of that bed lie within ``rpc_join`` of
    it. If both ends have such nodes, one end takes its node of the largest lean and
    the other its node of the least, whichever way round the two leans lie farther
    apart; if one end has them, it takes the nearest. An end that has none is tied to a
    drawn vessel within ``rpc_reach``: of the two ends, the feeding one is that for
    which the way to the nearest feeding node and the way of the other end to the
    nearest draining node are shorter together.

    Of nodes of one lean an end takes the nearest. So where every node within reach
    of the two ends has the same lean, each end takes its nearest node, and the two
    ends of a short capillary can be given one and the same node. This rule says so
    as it is; what becomes of such a capillary is decided by whoever reads the ends.
    """
    count = len(ends)
    became = np.full((count, 2), _LOOSE, dtype=np.int64)
    row = np.full((count, 2), -1, dtype=np.int64)
    flat = ends.reshape(-1, 2)
    if len(nodes["x"]) and count:
        mesh = np.column_stack([nodes["x"], nodes["y"]])
        lean = nodes["lean"]
        near = cKDTree(mesh).query_ball_point(flat, params["rpc_join"])
        for capillary in range(count):
            first, second = (
                _by_distance(mesh, near[2 * capillary + end], ends[capillary, end])
                for end in (0, 1)
            )
            if len(first) and len(second):
                lean_0, lean_1 = lean[first], lean[second]
                if lean_0.max() - lean_1.min() >= lean_1.max() - lean_0.min():
                    picked = first[np.argmax(lean_0)], second[np.argmin(lean_1)]
                else:
                    picked = first[np.argmin(lean_0)], second[np.argmax(lean_1)]
            else:
                picked = (
                    first[0] if len(first) else -1,
                    second[0] if len(second) else -1,
                )
            row[capillary] = picked
        became[row >= 0] = _JOINED
    if len(feeding["x"]) and len(draining["x"]) and count:
        to_feed, fed_by = cKDTree(np.column_stack([feeding["x"], feeding["y"]])).query(flat)
        to_drain, drained_by = cKDTree(np.column_stack([draining["x"], draining["y"]])).query(
            flat
        )
        to_feed, fed_by = to_feed.reshape(count, 2), fed_by.reshape(count, 2)
        to_drain, drained_by = to_drain.reshape(count, 2), drained_by.reshape(count, 2)
        capillary = np.arange(count)
        feeds = np.where(
            to_feed[:, 0] + to_drain[:, 1] <= to_feed[:, 1] + to_drain[:, 0], 0, 1
        )
        drains = 1 - feeds
        loose = became == _LOOSE
        fed = loose[capillary, feeds] & (to_feed[capillary, feeds] <= params["rpc_reach"])
        drained = loose[capillary, drains] & (
            to_drain[capillary, drains] <= params["rpc_reach"]
        )
        became[capillary[fed], feeds[fed]] = _FED
        row[capillary[fed], feeds[fed]] = fed_by[capillary[fed], feeds[fed]]
        became[capillary[drained], drains[drained]] = _DRAINED
        row[capillary[drained], drains[drained]] = drained_by[
            capillary[drained], drains[drained]
        ]
    return became, row


def radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed:
    """The bed of the nerve fibre layer as long single capillaries along the fibres,
    each on one level of the layer and tied at its two ends.

    1. *Candidates*: the points of a process of 520 per mm^2 that is fixed in the
       tissue, each with a mark, as far as they lie in the box of the request.
    2. *How many.* Across the fibres the capillaries lie ``rpc_spacing_um`` apart, less
       in a thick layer: the first number less the second times the thickness of the
       layer, and at least the third. None are where the layer is thinner than
       ``rpc_from`` of the layer model, and their number is whole from ``rpc_full_um``.
       The number per mm is that, times the two density traits of the eye and
       ``rpc_more``. A candidate stays where it is above 1.5 and farther than 0.55 disc
       radii from the centre of the disc.
    3. *No two side by side.* A candidate goes when another with a lower mark lies
       inside its ellipse: 0.55 of ``rpc_length`` along the fibres and 0.567 over the
       number per mm across them, looked for within the first of the two.
    4. *One capillary per candidate that stays*, with a length between the two of
       ``rpc_length_range``, a level between the two shares of ``rpc_depth`` of the
       thickness of the layer, and half the lumen of the request times a factor of its
       own (``vessel_lumen_sd``, held within ``lumen_clip``) for its radius; the three
       are hashes of the name of the candidate.
    5. *Tracing.* From the candidate both ways along the fibres in steps of 12 um,
       with a small swing to the side, each way for half the length. A side ends
       earlier where the layer has no capillaries, 0.5 disc radii from the centre of
       the disc and 4 um before the wall of a drawn vessel of 30 um or more. A
       capillary of fewer than 8 points is none.
    6. *Its two ends.* End 0 lies away from the disc and end 1 towards it. An end
       joins a node of the superficial bed within ``rpc_join``; where none is, it is
       tied to a feeding node by an arteriole of ``a1`` capillary lumens, which runs
       from the drawn node and belongs to the pathway of that node, or to a draining
       node by a venule of ``v1`` lumens, which runs from the end and belongs to no
       pathway, each within ``rpc_reach``. A request without feeding nodes or without
       draining nodes ties no end. A capillary one of whose ends is neither joined
       nor tied is none, and so is one whose two ends are joined to one and the same
       node: it would begin and end at that node, where no blood runs through it.
    7. *Depth*: its level times the thickness of the layer at each node, and at least
       10 um.

    The nodes of a capillary run from end 0 to end 1, capillary after capillary in
    the order of the names of their candidates, and so do the pieces, each with the
    node before and the node after it on its capillary. A join to the superficial bed
    is a radial capillary with the lumen of its own (role 10) and runs from the end.
    The name of piece m of the capillary of the candidate (i, j, k), counted from end
    0, is the hash of (i, j, k, 10 + m), and that of the join at its end e the hash of
    (i, j, k, 4 + e).

    ``reach`` is half the longest capillary, a join and the ellipse of a candidate
    together, 0.69 mm with the defaults. The rule does not bound what it reads by
    that number. A capillary stands only when both its ends are joined or tied, so
    what stands at a place near one end of a capillary hangs on what stands at its
    other end, up to its whole length and a join or a tie away; and which end is the
    feeding one follows from the nearest feeding and the nearest draining node of the
    request, wherever they are. The record counts the candidates in the box, those
    that are asked for and those that stay, the capillaries that are too short, those
    that are none for their ends (``without_an_end``: one that lacks an end, and one
    whose two ends are joined to one node), and what was made.
    """
    if not isinstance(request, NerveFibreRequest):
        raise TypeError(
            "radial_capillaries takes what stands in a field as a NerveFibreRequest; got "
            f"{_given(request)}."
        )
    params, layers, key = request.params, request.layers, request.key
    _meaning(params, layers)
    disc, disc_radius = _nerve_head(layers)
    reach = (
        0.5 * params["rpc_length_range"][1]
        + params["rpc_join"]
        + _ELLIPSE_ALONG * params["rpc_length"]
    )
    record: dict[str, Any] = dict(
        rule="radial capillaries",
        candidates=0,
        asked_for=0,
        standing=0,
        too_short=0,
        without_an_end=0,
        capillaries=0,
        nodes=0,
        pieces=0,
        joined_ends=0,
        fed_ends=0,
        drained_ends=0,
    )

    # the candidates, those that are asked for and those that stay
    names, start, mark = _candidates(key, request.box)
    record["candidates"] = len(mark)
    per_mm = _per_mm(layers, params, start)
    from_disc = np.hypot(start[:, 0] - disc[0], start[:, 1] - disc[1])
    asked = (per_mm > _FEWEST_PER_MM) & (from_disc > _CUP * disc_radius)
    names, start, mark, per_mm = names[asked], start[asked], mark[asked], per_mm[asked]
    record["asked_for"] = len(mark)
    if len(mark) == 0:
        return NerveFibreBed(reach=reach, record=record)
    stays = _thin(
        start,
        mark,
        np.full(len(mark), _ELLIPSE_ALONG * params["rpc_length"]),
        _ELLIPSE_ACROSS / per_mm,
        _fibre_direction(layers, start[:, 0], start[:, 1]),
    )
    names, start = names[stays], start[stays]
    record["standing"] = len(names)

    # one capillary of each: its length, its level and its lumen, and its two sides
    drawn_length, drawn_level, drawn_lumen = _capillary_draws(key, names)
    shortest, longest = params["rpc_length_range"]
    length = shortest + (longest - shortest) * drawn_length
    shallow, deep = params["rpc_depth"]
    level = shallow + (deep - shallow) * drawn_level
    radius = (
        0.5
        * request.lumen
        * np.clip(
            np.exp(params["vessel_lumen_sd"] * _normal(drawn_lumen)), *params["lumen_clip"]
        )
    )

    drawn = _drawn_nodes(request.drawn)
    is_wide = 2e3 * drawn["radius"] >= _WIDE_UM
    wide = None
    if is_wide.any():
        wide = (
            cKDTree(np.column_stack([drawn["x"][is_wide], drawn["y"][is_wide]])),
            drawn["radius"][is_wide],
        )
    waves = _swing_waves(key)
    towards, towards_steps = _trace(+1.0, start, length, layers, waves, wide)
    away, away_steps = _trace(-1.0, start, length, layers, waves, wide)

    # the two ends of those that are long enough
    long_enough = np.flatnonzero(away_steps + 1 + towards_steps >= _FEWEST_POINTS)
    record["too_short"] = len(names) - len(long_enough)
    ends = np.stack(
        [
            np.where(
                (steps[long_enough] > 0)[:, None],
                side[np.maximum(steps[long_enough] - 1, 0), long_enough],
                start[long_enough],
            )
            for side, steps in ((away, away_steps), (towards, towards_steps))
        ],
        axis=1,
    )
    nodes = _columns(request.nodes, _NODES, "The nodes of the superficial bed")
    feeding = _columns(request.feeding, _FEEDING, "The feeding nodes of a request")
    draining = _columns(request.draining, _DRAINING, "The draining nodes of a request")
    became, row = _ends(params, nodes, feeding, draining, ends)
    whole = (became != _LOOSE).all(axis=1)
    # two ends that are joined to one node would close the capillary on that node
    whole &= ~((became == _JOINED).all(axis=1) & (row[:, 0] == row[:, 1]))
    record["without_an_end"] = int((~whole).sum())
    made, became, row = long_enough[whole], became[whole], row[whole]
    record["capillaries"] = len(made)
    if len(made) == 0:
        return NerveFibreBed(reach=reach, record=record)

    # the nodes and the pieces of those that are whole, from end 0 to end 1
    points = np.concatenate(
        [
            np.concatenate(
                [
                    away[: away_steps[capillary], capillary][::-1],
                    start[capillary : capillary + 1],
                    towards[: towards_steps[capillary], capillary],
                ]
            )
            for capillary in made
        ]
    )
    per_capillary = away_steps[made] + 1 + towards_steps[made]
    last = np.cumsum(per_capillary) - 1
    first = last - per_capillary + 1
    of_capillary = np.repeat(np.arange(len(made)), per_capillary)
    depth = np.maximum(_SHALLOWEST, level[made][of_capillary] * _layer(layers, points))
    is_last = np.zeros(len(points), bool)
    is_last[last] = True
    a = np.flatnonzero(~is_last)
    b = a + 1
    piece_of = of_capillary[a]
    number = a - first[piece_of]
    stream = tissue.STREAMS["nfl_capillary"]
    i, j, k = (names[made][:, column] for column in range(3))
    piece_names = tissue.hash_u64(
        key, stream, i[piece_of], j[piece_of], k[piece_of], _DRAW_PIECE + number
    )

    # the joins of their ends
    end = np.tile(np.array([0, 1]), len(made))
    capillary = np.repeat(np.arange(len(made)), 2)
    became, row = became.ravel(), row.ravel()
    joined, fed, drained = became == _JOINED, became == _FED, became == _DRAINED
    node = np.full(len(end), -1, dtype=np.int64)
    node[joined] = nodes["node"][row[joined]]
    node[fed] = feeding["node"][row[fed]]
    node[drained] = draining["node"][row[drained]]
    pathway = np.full(len(end), -1, dtype=np.int64)
    pathway[fed] = feeding["pathway"][row[fed]]
    joins = _table(
        dict(
            own=np.where(end == 0, first[capillary], last[capillary]),
            node=node,
            piece=np.full(len(end), -1, dtype=np.int64),
            share=np.full(len(end), np.nan),
            first=np.where(fed, _NODE, _OWN).astype(object),
            radius=np.where(
                joined,
                radius[made][capillary],
                0.5 * request.lumen * np.where(fed, params["a1"], params["v1"]),
            ),
            role=np.where(joined, _RADIAL_CAPILLARY, np.where(fed, _ARTERIOLE, _VENULE)),
            pathway=pathway,
            name=tissue.hash_u64(
                key, stream, i[capillary], j[capillary], k[capillary], _DRAW_END + end
            ),
        ),
        _JOINS,
    )
    record.update(
        nodes=len(points),
        pieces=len(a),
        joined_ends=int(joined.sum()),
        fed_ends=int(fed.sum()),
        drained_ends=int(drained.sum()),
    )
    return NerveFibreBed(
        x=points[:, 0].copy(),
        y=points[:, 1].copy(),
        depth=depth,
        a=a,
        b=b,
        radius=radius[made][piece_of],
        name=piece_names,
        before=np.where(number > 0, a - 1, -1),
        after=np.where(is_last[b], -1, b + 1),
        joins=joins,
        reach=reach,
        record=record,
    )
