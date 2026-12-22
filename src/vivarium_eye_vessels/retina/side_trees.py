"""Side trees of drawn vessels: the small arterioles and venules of a capillary bed.

The module knows nothing of the retina. It is given plain arrays (the drawn vessels in
straight pieces: the places of their nodes, the radius and the vessel type of every node,
the two nodes of every piece), the key of an eye, a function of places that says where a
tree may stand, a box that holds every such place, and the numbers of the rule. It returns
a forest as plain arrays: every tree leaves a drawn node, its port, with a few forced
nodes and then grows towards points of the tissue that ask for a vessel of its kind, until
every point is served or the rounds are over. Of the package it imports ``tissue`` alone.

A forest is made once for an eye and is the same whatever is asked of it afterwards:
``cut`` gives the trees whose port is a drawn node of a box, ``cut_by_node`` the tree
nodes that lie in a box, and ``lumens`` the lumen of every tree piece.

How the rule decides:

* The arithmetic of every decision is sums, differences, products, quotients, square
  roots and comparisons of 64-bit numbers, and hashes. A port leaves its vessel along the
  normal plus a hashed lean times the tangent, made a unit vector. The points that ask
  stand on a jittered lattice at absolute coordinates whose jitter is two hashes. A KD
  tree only proposes neighbours: a distance that decides something is computed here from
  the two places. ``lumens`` is the one function that takes a cube root.
* A candidate one of whose forced first steps crosses the axis of a drawn piece is
  refused, each candidate for itself: the step and the piece have a point in common,
  their ends counted (``crossing``). The predicate answers for the 64-bit numbers as
  they are handed over: pieces of one straight vessel that lie apart have no point in
  common whatever its direction, so a tree goes on from the end of a straight vessel
  whatever the lengths of its pieces, and whether pieces that are meant to overlap or
  touch on a line that is not along an axis are a crossing is decided by their last
  bits. The drawn pieces that end at the port itself are not asked.
* No rule reads an order of rows. The candidates stand in the order of their names, the
  asking points in the order of the lattice, the grown nodes in the order of their
  parents; of two that clash the one of lower rank goes whether or not the other stays
  (both go when their ranks are equal); of equally near nodes a point pulls the one of
  the smaller name; of two equally near drawn nodes the wall is that of the wider.
* The two kinds keep ``apart`` from each other: a tree node from the walls and from the
  tree nodes of the other kind, the forced nodes of two candidates of two kinds from each
  other, and a point asks for a kind only farther than that from the other kind. A forced
  node keeps ``forced_other`` from the walls of the other kind.
* The walls of the drawn vessels are read at their nodes: a wall is the distance to the
  nearest drawn node of a kind less its radius. A grown tree node keeps its distances
  from the nearest drawn nodes, and only a forced step is held against a drawn piece.
  So that no tree piece crosses a drawn piece is a property of short drawn pieces, and
  no rule: ``grow`` says how short, and refuses no piece for its length.

Two things are done to find neighbours in less time, and neither changes what is grown.
A turn of a kind does not build the index of the other kind anew: it asks the index that
the other kind built for its own last turn and, by themselves, the nodes laid since. And
a point that has no node of a kind within its pull is left asleep until one can have
come that near. The round in which it is asked again is computed from a distance that
the library returns, and the forest does not hang on the last digit of that distance. A
new node stands one step from a node of its kind, so the nearest node of a kind comes
nearer by one step a round at the most. A point whose nearest node lies d away is asked
again j rounds later, j the whole number in (d - pull) / step less a millionth, and 1 at
the least. In the rounds between, the nearest node is no nearer than d less j - 1 steps,
which is the pull and one whole step more: the point could have pulled nothing. In the
round in which it is asked again no node lies within its pull yet either, and what it
pulls from then on is decided by distances that are computed here. So a point is asked a
round before it has to be, and asking a point that has no node within its pull changes
nothing. The distance of the library would have to be wrong by a whole step, where it is
right to its last digits, before a point were asked too late. ``grow`` has a private
argument that gives the plain rule (every index built anew, every point asked in every
round), for a test that holds the two to one forest.

What stays the library's: which neighbours a KD tree proposes when two lie equally far to
the last bit of its own distances (the fourth nearest tree node of a point, the second
nearest drawn node of a place, the nearest tree node of the other kind).

Lengths are mm; a lumen is a diameter. A box is x0, x1, y0, y1.
"""

from dataclasses import dataclass, field, fields
from typing import Callable, Mapping

import numpy as np
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import tissue

ARTERY, VEIN = 1, 2
Box = tuple[float, float, float, float]
Mask = Callable[[np.ndarray, np.ndarray], np.ndarray]

# One stream for every use: the lattice of the points that ask; the ports with the draws
# 1 (chance), 2 (side) and 3 (lean); the names of the nodes; the ranks.
STREAM_ASK = tissue.STREAMS["side_tree_ask"]
STREAM_PORT = tissue.STREAMS["side_tree_port"]
STREAM_NODE = tissue.STREAMS["side_tree_node"]
STREAM_RANK = tissue.STREAMS["side_tree_rank"]

_SLACK = 1.0 + 1e-9  # a KD tree is asked a little beyond every distance that decides
_GREATEST = np.uint64(0xFFFFFFFFFFFFFFFF)
_MOST_FORCED = 1000  # forced nodes of one port
_MOST_CELLS = 16_777_216  # cells of the asking lattice in a box, 2^24
_MOST_CELL = 4_611_686_018_427_387_904.0  # the number of a cell of the lattice, 2^62
_MOST_ROUNDS = 1000  # rounds of growth
_FARTHEST = 1e6  # mm from zero, the place of a drawn node and the sides of a box


def _as_float(value: object) -> float:
    """One number of Python or of numpy as a 64-bit number of Python, and infinity for
    what is none: text, a truth value, a whole number beyond every 64-bit number."""
    is_number = isinstance(value, (int, float, np.integer, np.floating))
    if not is_number or isinstance(value, bool):
        return float(np.inf)
    try:
        return float(value)
    except OverflowError:
        return float(np.inf)


@dataclass(frozen=True)
class Rule:
    """The numbers of the rule of the side trees, with their defaults.

    Lengths are mm unless a name ends in ``_um``. ``rounds``, ``children`` and
    ``tip_steps`` are whole numbers. The last six are the numbers of the lumen of a tree
    piece (``lumens``): the lumen of the thinnest and of the widest piece of a kind in
    capillary lumens, the length of tree beyond a piece at which its lumen begins to
    grow, and the share of the lumen of a drawn vessel that a tree has at its side.

    A number with which no forest can be grown is refused when the record is made, with
    a ``ValueError`` that names it and whatever kind of number it comes as: what is no
    finite number (a whole number beyond every 64-bit number among it), a length that is
    not above 0, more than 1,000 rounds, more than 1,000 forced nodes of a tree at the
    end of a drawn vessel (``tip_steps``), a jitter above 0.5, more than the whole lumen
    of a drawn vessel at a side, and a thinnest piece that is wider than the widest.
    """

    step: float = 0.010  # a step of a tree and the length of a piece
    pitch: float = 0.025  # the lattice of the points of tissue that ask
    jitter: float = 0.5  # share of the pitch by which a point lies off its cell's middle
    served: float = 0.055  # a point is served by a tree node of its kind within this
    served_drawn: float = 0.030  # and by the wall of a drawn vessel of its kind within this
    pull: float = 0.15  # how far a point pulls
    apart: float = 0.06  # a tree keeps this from the other kind
    straight: float = 0.35  # share of the pull that goes on in the direction of the node
    port_every: float = 0.14  # mm of drawn vessel to one side tree
    port_min_um: float = 10.0  # a side tree leaves a drawn vessel of at least this lumen
    port_gap: float = 0.05  # two ports of one kind are no nearer (by their forced nodes)
    lean: float = 0.47  # share of the tangent in the direction of a port, -lean to lean
    rounds: int = 60  # rounds of growth at the most
    children: int = 2  # children of a node at the most
    beyond_wall: float = 0.012  # the forced nodes of a side port reach this beyond its radius
    tip_steps: int = 2  # forced nodes of a tree that goes on from the end of a drawn vessel
    forced_other: float = 0.06  # a forced node keeps this from the walls of the other kind
    forced_own: float = 0.004  # the last forced node of a side port, from walls of its kind
    own_wall: float = 0.010  # a grown node keeps this from the walls of its kind
    near: float = 0.75  # steps, two nodes of one kind are no nearer
    weak: float = 0.2  # a node does not grow where its pulls sum to less than this per pull
    back: float = -0.3  # nor where the sum turns back by more than this cosine
    lumen_lo_artery: float = 1.22  # capillary lumens, the thinnest arterial tree piece
    lumen_hi_artery: float = 2.59  # and the widest
    lumen_lo_vein: float = 1.42  # capillary lumens, the thinnest venous tree piece
    lumen_hi_vein: float = 2.72  # and the widest
    lumen_unit: float = 0.025  # mm of tree beyond a piece from which its lumen grows
    lumen_port_share: float = 0.9  # share of the lumen of a drawn vessel at a side port

    def __post_init__(self) -> None:
        _check_rule(self)


_WHOLE = ("rounds", "children", "tip_steps")
_ABOVE_0 = ("step", "pitch", "pull", "port_every", "lumen_unit", "lumen_port_share")
_ANY_SIGN = ("back", "straight")


def _check_rule(rule: Rule) -> None:
    """Refuses, by its name, a number with which no forest can be grown."""
    for entry in fields(rule):
        name, value = entry.name, getattr(rule, entry.name)
        is_whole = isinstance(value, (int, np.integer)) and not isinstance(value, bool)
        is_number = is_whole or isinstance(value, (float, np.floating))
        if name in _WHOLE:
            least = 0 if name == "rounds" else 1
            if not is_whole or value < least:
                raise ValueError(
                    f"Number {name!r} of the rule of the side trees is a whole number of "
                    f"{least} or more; got {value!r}."
                )
            continue
        if not is_number or not -np.inf < _as_float(value) < np.inf:
            raise ValueError(
                f"Number {name!r} of the rule of the side trees is one finite number; got "
                f"{value!r}."
            )
        if name in _ABOVE_0 and not value > 0:
            raise ValueError(
                f"Number {name!r} of the rule of the side trees is above 0; got {value!r}."
            )
        if name not in _ANY_SIGN and value < 0:
            raise ValueError(
                f"Number {name!r} of the rule of the side trees is 0 or more; got {value!r}."
            )
    if rule.rounds > _MOST_ROUNDS:
        raise ValueError(
            f"Number 'rounds' of the rule of the side trees is at most {_MOST_ROUNDS}; got "
            f"{rule.rounds!r}."
        )
    if rule.tip_steps > _MOST_FORCED:
        raise ValueError(
            f"Number 'tip_steps' of the rule of the side trees is at most {_MOST_FORCED}, "
            f"the most forced nodes that a port has; got {rule.tip_steps!r}."
        )
    if rule.jitter > 0.5:
        raise ValueError(
            "Number 'jitter' of the rule of the side trees is at most 0.5, with which a "
            f"point lies anywhere in its cell; got {rule.jitter!r}."
        )
    if rule.lumen_port_share > 1:
        raise ValueError(
            "Number 'lumen_port_share' of the rule of the side trees is at most 1, the "
            f"whole lumen of the drawn vessel that a tree leaves; got "
            f"{rule.lumen_port_share!r}."
        )
    for low, high in (
        ("lumen_lo_artery", "lumen_hi_artery"),
        ("lumen_lo_vein", "lumen_hi_vein"),
    ):
        if not 0 < getattr(rule, low) <= getattr(rule, high):
            raise ValueError(
                f"Numbers {low!r} and {high!r} of the rule of the side trees are above 0 "
                f"and the first is not above the second; got {getattr(rule, low)!r} and "
                f"{getattr(rule, high)!r}."
            )


def _checked_rule(rule: Rule | None) -> Rule:
    """The numbers of the rule as numbers of Python: a number of numpy raises in the
    arithmetic of a door where numpy is set to raise, and a number of Python does not."""
    if rule is None:
        return Rule()
    if not isinstance(rule, Rule):
        raise ValueError(
            "The numbers of the side trees are a side_trees.Rule, or None for the "
            f"defaults; got {type(rule).__name__}."
        )
    return Rule(
        **{
            entry.name: (int if entry.name in _WHOLE else float)(getattr(rule, entry.name))
            for entry in fields(rule)
        }
    )


@dataclass(frozen=True, eq=False)
class Forest:
    """The side trees of drawn vessels, as arrays.

    One entry per tree node, in the order of their making (the forced first nodes of the
    trees in the order of the names of their ports, then round after round, arterial
    before venous, in the order of their parents; a parent stands before its children):
    ``x``, ``y`` (mm), ``parent`` (a tree node, -1 for the first node of a tree),
    ``vtype`` (1 or 2), ``name`` (uint64), ``born`` (the round in which the node was
    grown, -1 for a forced node), ``tree`` (the number of its tree), ``along`` (mm, how
    far the node lies along its tree from the port: the pieces from the port to the node
    times the step) and ``beyond`` (mm, how much tree lies beyond the piece that ends at
    the node, that piece with it: the nodes that hang on the node, the node with them,
    times the step).

    One entry per tree, in the order of the names of the ports: ``port_x``, ``port_y``
    (the place of the drawn node that the tree leaves, the 64-bit numbers that were
    handed over: by them and the vessel type every box finds the node among its own drawn
    nodes), ``port_vtype``, ``port_tip`` (whether the tree goes on from the end of a
    drawn vessel) and ``port_node`` (the number of that node in the arrays of the call
    that grew the forest; no name).

    ``record`` holds plain counts of the growth.
    """

    x: np.ndarray
    y: np.ndarray
    parent: np.ndarray
    vtype: np.ndarray
    name: np.ndarray
    born: np.ndarray
    tree: np.ndarray
    along: np.ndarray
    beyond: np.ndarray
    port_x: np.ndarray
    port_y: np.ndarray
    port_vtype: np.ndarray
    port_tip: np.ndarray
    port_node: np.ndarray
    record: dict = field(default_factory=dict)


def _unit(dx: np.ndarray, dy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    size = np.maximum(np.sqrt(dx * dx + dy * dy), 1e-12)
    return dx / size, dy / size


def _bits(values: np.ndarray) -> np.ndarray:
    return np.ascontiguousarray(values, dtype=np.float64).view(np.uint64)


class _Walls:
    """The drawn vessels as walls: the distance from a place to the nearest drawn node of
    a kind less the radius of that node; of two equally near nodes the wider counts."""

    def __init__(
        self, x: np.ndarray, y: np.ndarray, radius: np.ndarray, vtype: np.ndarray
    ) -> None:
        self._x, self._y, self._radius = x, y, radius
        self._of = {k: np.flatnonzero(vtype == k) for k in (ARTERY, VEIN)}
        self._tree = {
            k: (cKDTree(np.column_stack([x[i], y[i]])) if len(i) else None)
            for k, i in self._of.items()
        }

    def distance(self, px: np.ndarray, py: np.ndarray, kind: int) -> np.ndarray:
        rows = self._of[kind]
        if self._tree[kind] is None or len(px) == 0:
            return np.full(len(px), np.inf)
        asked = min(2, len(rows))
        _, found = self._tree[kind].query(np.column_stack([px, py]), k=asked)
        near = rows[found.reshape(len(px), asked)]
        dx, dy = px[:, None] - self._x[near], py[:, None] - self._y[near]
        d2, radius = dx * dx + dy * dy, self._radius[near]
        if asked == 2:
            first = (d2[:, 0] < d2[:, 1]) | (
                (d2[:, 0] == d2[:, 1]) & (radius[:, 0] >= radius[:, 1])
            )
            d2 = np.where(first, d2[:, 0], d2[:, 1])
            radius = np.where(first, radius[:, 0], radius[:, 1])
        else:
            d2, radius = d2[:, 0], radius[:, 0]
        return np.sqrt(d2) - radius


def _sides(
    px: np.ndarray,
    py: np.ndarray,
    qx: np.ndarray,
    qy: np.ndarray,
    cx: np.ndarray,
    cy: np.ndarray,
) -> np.ndarray:
    """On which side of the line from p to q the point c lies, by the sign of a number."""
    return (qx - px) * (cy - py) - (qy - py) * (cx - px)


def crossing(
    px: np.ndarray,
    py: np.ndarray,
    qx: np.ndarray,
    qy: np.ndarray,
    cx: np.ndarray,
    cy: np.ndarray,
    dx: np.ndarray,
    dy: np.ndarray,
) -> np.ndarray:
    """Whether the straight piece p-q and the straight piece c-d have a point in common
    (their ends count), one answer per row. They have one where neither lies wholly on
    one side of the line of the other, by the signs of four differences of products, and
    the extents of the two meet in x and in y. Where the products are exact, as for
    pieces along an axis and for coordinates that are whole numbers, two pieces on one
    line so have a point in common where they overlap or touch, and none where they lie
    apart. The answer is for the 64-bit numbers as they are given. The nodes of a
    straight vessel in another direction do not lie on one line as numbers: two of its
    pieces that lie apart have no point in common, because the extents decide, and
    whether two pieces that are meant to overlap or touch have one is decided by their
    last bits. Where a product is rounded the predicate can call a crossing that the
    numbers miss by a last bit; that it calls none where the numbers have a point in
    common was counted on half a million pairs and is not proven. Products, differences
    and comparisons alone."""
    o1, o2 = _sides(px, py, qx, qy, cx, cy), _sides(px, py, qx, qy, dx, dy)
    o3, o4 = _sides(cx, cy, dx, dy, px, py), _sides(cx, cy, dx, dy, qx, qy)
    apart_1 = ((o1 > 0) & (o2 > 0)) | ((o1 < 0) & (o2 < 0))
    apart_2 = ((o3 > 0) & (o4 > 0)) | ((o3 < 0) & (o4 < 0))
    beside = (
        (np.maximum(px, qx) < np.minimum(cx, dx))
        | (np.maximum(cx, dx) < np.minimum(px, qx))
        | (np.maximum(py, qy) < np.minimum(cy, dy))
        | (np.maximum(cy, dy) < np.minimum(py, qy))
    )
    return ~apart_1 & ~apart_2 & ~beside


def _checked_box(box: Box) -> Box:
    """A box as four 64-bit numbers, or an error that says what a box is: also for a
    side that is a whole number beyond every 64-bit number, which is no finite one."""
    refusal = (
        "'box' of the side trees is four finite numbers x0, x1, y0, y1 with x0 <= x1 "
        f"and y0 <= y1; got {box!r}."
    )
    try:
        x0, x1, y0, y1 = (float(v) for v in box)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(refusal) from None
    if any(isinstance(v, (str, bytes, bool, np.bool_)) for v in box) or not (
        np.isfinite([x0, x1, y0, y1]).all() and x0 <= x1 and y0 <= y1
    ):
        raise ValueError(refusal)
    return x0, x1, y0, y1


def _box_of_the_tissue(box: Box) -> Box:
    """A box in which points of the tissue are laid: four numbers as ``_checked_box``
    gives them, none farther from zero than the place of a drawn node may lie. Beyond
    that the cells of a lattice have no whole numbers to be counted with."""
    x0, x1, y0, y1 = _checked_box(box)
    if not (-_FARTHEST <= x0 and x1 <= _FARTHEST and -_FARTHEST <= y0 and y1 <= _FARTHEST):
        raise ValueError(
            f"'box' of the side trees lies within {_FARTHEST:g} mm of zero, as the places "
            f"of the drawn vessels do; got {box!r}."
        )
    return x0, x1, y0, y1


def _checked_pitch(pitch: float, box: Box, entry: str) -> float:
    """The pitch of the asking lattice as a number of Python, or an error that names the
    entry: for what is no finite number above 0, for a pitch that lays more points in a
    box than a lattice may have, and for one so small that the cells of the box have no
    whole numbers of 64 bits. The count is made with numbers of Python, which say
    infinity where a number of numpy raises."""
    size = _as_float(pitch)
    if not 0 < size < np.inf:
        raise ValueError(
            f"{entry} of the side trees is one finite number above 0, mm; got {pitch!r}."
        )
    x0, x1, y0, y1 = box
    ends = [x0 / size, x1 / size, y0 / size, y1 / size]
    cells = np.inf
    if np.isfinite(ends).all():
        cells = (float(np.ceil(ends[1])) - float(np.floor(ends[0])) + 5.0) * (
            float(np.ceil(ends[3])) - float(np.floor(ends[2])) + 5.0
        )
    if not cells <= _MOST_CELLS:
        raise ValueError(
            f"{entry} of the side trees ({pitch!r}) lays more than {_MOST_CELLS} asking "
            f"points in the box {(x0, x1, y0, y1)}."
        )
    if max(-ends[0], ends[1], -ends[2], ends[3]) > _MOST_CELL:
        raise ValueError(
            f"{entry} of the side trees ({pitch!r}) gives the cells of the box "
            f"{(x0, x1, y0, y1)} numbers beyond the whole numbers of 64 bits."
        )
    return size


def asking_lattice(
    key: np.uint64, pitch: float, box: Box, jitter: float
) -> tuple[np.ndarray, np.ndarray]:
    """The points of tissue that ask for a vessel, as far as they fall in a box: the
    points of a jittered square lattice at absolute coordinates, row after row. The point
    of cell (i, j) lies at pitch x (i + 0.5 + jitter x (2 u - 1), j + 0.5 + jitter x
    (2 v - 1)), u and v two hashes of the two indices under the key. The same points in
    the same order from every box that holds them; hashes, sums and products alone.

    Refused with a ``ValueError`` that names the entry: a box that is not four finite
    numbers with x0 <= x1 and y0 <= y1 or that lies farther than 1e6 mm from zero, as
    far as the place of a drawn node may lie, a pitch that is not one finite number
    above 0, a jitter that is not one finite number from 0 to 0.5, text or a truth value
    for either, a pitch that lays more than 2^24 points in the box, and a pitch so small
    that the cells of the box have no whole numbers of 64 bits. The key is the hash's
    own to refuse."""
    x0, x1, y0, y1 = _box_of_the_tissue(box)
    pitch = _checked_pitch(pitch, (x0, x1, y0, y1), "'pitch' of the asking lattice")
    share = _as_float(jitter)
    if not 0 <= share <= 0.5:
        raise ValueError(
            "'jitter' of the asking lattice of the side trees is one finite number from "
            f"0 to 0.5, with which a point lies anywhere in its cell; got {jitter!r}."
        )
    jitter = share
    i = np.arange(int(np.floor(x0 / pitch)) - 2, int(np.ceil(x1 / pitch)) + 3, dtype=np.int64)
    j = np.arange(int(np.floor(y0 / pitch)) - 2, int(np.ceil(y1 / pitch)) + 3, dtype=np.int64)
    ii, jj = np.tile(i, len(j)), np.repeat(j, len(i))
    px = pitch * (ii + 0.5 + jitter * (2.0 * tissue.hash01(key, STREAM_ASK, ii, jj, 1) - 1.0))
    py = pitch * (jj + 0.5 + jitter * (2.0 * tissue.hash01(key, STREAM_ASK, ii, jj, 2) - 1.0))
    keep = (px >= x0) & (px < x1) & (py >= y0) & (py < y1)
    return px[keep], py[keep]


def _pairs_within(
    tree: cKDTree, points: np.ndarray, reach: float
) -> tuple[np.ndarray, np.ndarray]:
    """Every pair (row of ``points``, point of ``tree``) that the tree proposes within
    ``reach``; the order of the pairs decides nothing."""
    if len(points) == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    found = tree.query_ball_point(points, reach * _SLACK)
    sizes = np.fromiter((len(f) for f in found), dtype=np.int64, count=len(found))
    if sizes.sum() == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    return np.repeat(np.arange(len(points)), sizes), np.concatenate(
        [np.asarray(f, dtype=np.int64) for f in found if len(f)]
    )


def _checked_answer(answer: object, shape: tuple[int, ...]) -> np.ndarray:
    """What the mask answered for the places that it was asked, as truth values, or an
    error that names ``allowed``: one truth value for every place, as an array of
    booleans, or of 0 and 1, of the shape of the places."""
    refusal = (
        "'allowed' of the side trees answers with one truth value for every place that it "
        f"is asked, as an array of booleans, or of 0 and 1, of the shape {shape}; "
    )
    try:
        told = np.asarray(answer)
    except (TypeError, ValueError):
        told = np.asarray(None)
    if told.shape != shape or told.dtype.kind not in "biuf":
        raise ValueError(
            f"{refusal}got {type(answer).__name__}, as an array of the type {told.dtype} "
            f"and the shape {told.shape}."
        )
    if told.dtype.kind == "b":
        return told
    wrong = (told != 0) & (told != 1)
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(f"{refusal}place {row} got {told[row]!r}.")
    return told != 0


def _column(values: np.ndarray, entry: str, whole: bool) -> np.ndarray:
    """One array of numbers along one axis, or an error that names the entry."""
    column = np.asarray(values)
    kinds = "iu" if whole else "iuf"
    if column.ndim != 1 or column.dtype.kind not in kinds:
        raise ValueError(
            f"{entry!r} of the drawn vessels is one array of "
            f"{'whole numbers' if whole else 'numbers'} along one axis; got an array of the "
            f"type {column.dtype} and the shape {column.shape}."
        )
    return column.astype(np.int64 if whole else np.float64)


def _checked_vessels(
    x: np.ndarray,
    y: np.ndarray,
    radius: np.ndarray,
    vtype: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The drawn vessels as arrays of 64-bit numbers, or an error that names the entry
    and the first row that has it."""
    x, y = _column(x, "x", False), _column(y, "y", False)
    radius, vtype = _column(radius, "radius", False), _column(vtype, "vtype", True)
    a, b = _column(a, "a", True), _column(b, "b", True)
    n = len(x)
    for entry, column in (("y", y), ("radius", radius), ("vtype", vtype)):
        if len(column) != n:
            raise ValueError(
                f"'x' and {entry!r} of the drawn vessels have one entry per node; got "
                f"{n} and {len(column)}."
            )
    if len(a) != len(b):
        raise ValueError(
            "'a' and 'b' of the drawn vessels have one entry per piece; got "
            f"{len(a)} and {len(b)}."
        )
    for entry, column in (("x", x), ("y", y)):
        if not np.isfinite(column).all():
            row = int(np.flatnonzero(~np.isfinite(column))[0])
            raise ValueError(
                f"{entry!r} of the drawn vessels is a finite place; node {row} has "
                f"{column[row]!r}."
            )
        far = (column > _FARTHEST) | (column < -_FARTHEST)
        if far.any():
            row = int(np.flatnonzero(far)[0])
            raise ValueError(
                f"{entry!r} of the drawn vessels is a place within {_FARTHEST:g} mm of "
                f"zero; node {row} has {column[row]!r}."
            )
    wrong = ~(np.isfinite(radius) & (radius > 0))
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(
            f"'radius' of the drawn vessels is a finite number above 0; node {row} has "
            f"{radius[row]!r}."
        )
    wrong = (vtype != ARTERY) & (vtype != VEIN)
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(
            f"'vtype' of the drawn vessels is {ARTERY} (artery) or {VEIN} (vein); node "
            f"{row} has {int(vtype[row])}."
        )
    for entry, column in (("a", a), ("b", b)):
        wrong = (column < 0) | (column >= n)
        if wrong.any():
            row = int(np.flatnonzero(wrong)[0])
            raise ValueError(
                f"{entry!r} of the drawn vessels names a node, 0 to {n - 1}; piece {row} "
                f"names {int(column[row])}."
            )
    order = np.lexsort((vtype, y, x))
    same = (
        (x[order][1:] == x[order][:-1])
        & (y[order][1:] == y[order][:-1])
        & (vtype[order][1:] == vtype[order][:-1])
    )
    if same.any():
        at = int(np.flatnonzero(same)[0])
        first, second = sorted((int(order[at]), int(order[at + 1])))
        raise ValueError(
            "Two drawn nodes of one kind stand at one place, where a port is known by its "
            f"place and its kind: the nodes {first} and {second} of the type "
            f"{int(vtype[first])} at ({x[first]!r}, {y[first]!r})."
        )
    twice = np.bincount(a, minlength=n) > 1
    if twice.any():
        raise ValueError(
            "A node of a drawn vessel is the end away from the root ('a') of one piece at "
            f"the most; node {int(np.flatnonzero(twice)[0])} is that of several."
        )
    return x, y, radius, vtype, a, b


def grow(
    key: np.uint64,
    x: np.ndarray,
    y: np.ndarray,
    radius: np.ndarray,
    vtype: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    allowed: Mask,
    box: Box,
    rule: Rule | None = None,
    sends: np.ndarray | None = None,
    _plain: bool = False,
) -> Forest:
    """The side trees of drawn vessels.

    ``key`` is the key of the eye (one ``np.uint64``, ``tissue.seed_key(seed)``). ``x``,
    ``y``, ``radius`` and ``vtype`` have one entry per node of the drawn vessels (mm; 1
    artery, 2 vein); ``a`` and ``b`` are the two nodes of every piece, ``a`` the end away
    from the root and ``b`` the end towards it. A node that is the ``a`` of a piece and
    the ``b`` of none is the end of a drawn vessel. ``allowed(x, y)`` says of places
    whether a tree node and an asking point may stand there, with one truth value for
    every place; ``box`` (x0, x1, y0, y1) holds every such place. ``rule`` are the
    numbers of the rule (``Rule()`` without it); ``sends`` (one truth value per node, all
    True without it) says which drawn nodes may send a tree.

    The drawn vessels have to be whole wherever a tree may stand and a pull about it: a
    vessel that is cut off there reads as the end of a vessel. And they have to come in
    short pieces. The walls of the drawn vessels are read at their nodes: a grown tree
    node keeps its distances from the nearest drawn nodes, and only a forced step is
    held against a drawn piece. That no tree piece crosses a drawn piece is therefore a
    property of short drawn pieces and no rule of the growth. Counted once, on a
    straight artery of 30 um beside a vein: in pieces of 0.01 mm no tree piece had a
    point in common with a drawn piece, in pieces of 0.1 mm 3 had and in pieces of
    0.5 mm 15. By a reckoning, not a proof: with a step of 10 um and 10 um kept from a
    wall of its own kind, a tree piece between two grown nodes cannot cross a drawn
    piece of its own kind that is no longer than 17 um. The drawn vessels of an eye come
    in pieces of at most 12 um (``fields.drawn``). No piece is refused for its length:
    whoever calls holds the length of its pieces.

    Refused with a ``ValueError`` that names the entry and, for an array, the first row
    that has it: a key that is no ``np.uint64``; a mask that is no function, and a mask
    that does not answer with one truth value for every place that it is asked (an array
    of booleans, or of 0 and 1, of the shape of the places); arrays of the drawn vessels
    that are no numbers along one axis or of other lengths than they must have, a place
    that is not finite or lies farther than 1e6 mm from zero, a radius that is not finite
    or not above 0, a vessel type that is neither 1 nor 2, a piece that names a node
    which is not there, two drawn nodes of one kind at one place, a node that is the
    ``a`` of two pieces; a box that is not four finite numbers with x0 <= x1 and y0 <= y1
    or that lies farther than 1e6 mm from zero, as far as a place may lie; numbers of the
    rule that are no ``Rule`` (a ``Rule`` refuses, when it is made, a number with which
    no forest can be grown, more than 1,000 forced nodes of a tree at an end,
    ``tip_steps``, among them); ``sends`` that is not one truth value per drawn node; two
    numbers with which a forest would take memory without bound: a pitch that lays more
    than 2^24 asking points in the box, and a step with which a side port has more than
    1,000 forced nodes; and a pitch so small that the cells of the box have no whole
    numbers of 64 bits. The mask is held at every asking, the first as the last.

    ``_plain`` gives the plain rule, which builds every index anew and asks every point
    in every round. It grows the same forest and is there for the test of that.
    """
    p = _checked_rule(rule)
    if not isinstance(key, np.uint64):
        raise ValueError(
            "'key' of the side trees is the key of an eye, one numpy.uint64 as "
            f"tissue.seed_key gives it; got {type(key).__name__}."
        )
    if not callable(allowed):
        raise ValueError(
            "'allowed' of the side trees is a function of places x and y that says where "
            f"a tree may stand; got {type(allowed).__name__}."
        )
    x, y, radius, vtype, a, b = _checked_vessels(x, y, radius, vtype, a, b)
    x0, x1, y0, y1 = _box_of_the_tissue(box)
    n, step = len(x), float(p.step)
    if sends is not None:
        sends = np.asarray(sends)
        if sends.shape != (n,) or sends.dtype.kind != "b":
            raise ValueError(
                f"'sends' of the side trees is one truth value per drawn node ({n}); got "
                f"an array of the type {sends.dtype} and the shape {sends.shape}."
            )
    _checked_pitch(p.pitch, (x0, x1, y0, y1), "Number 'pitch' of the rule")
    if n and (float(radius.max()) + p.beyond_wall) / step > _MOST_FORCED:
        raise ValueError(
            f"Number 'step' of the rule of the side trees ({p.step!r}) gives a port more "
            f"than {_MOST_FORCED} forced nodes: the widest drawn vessel has the radius "
            f"{float(radius.max())!r}."
        )
    walls = _Walls(x, y, radius, vtype)

    def may(px: np.ndarray, py: np.ndarray) -> np.ndarray:
        if len(px) == 0:
            return np.zeros(0, dtype=bool)
        inside = (px >= x0) & (px < x1) & (py >= y0) & (py < y1)
        return inside & _checked_answer(allowed(px, py), px.shape)

    # ---- the ports ---------------------------------------------------------------------
    as_b = np.bincount(b, minlength=n)
    piece_of = np.full(n, -1, dtype=np.int64)
    piece_of[a] = np.arange(len(a))
    has = piece_of >= 0
    along_x, along_y = x[b] - x[a], y[b] - y[a]
    piece_long = np.sqrt(along_x * along_x + along_y * along_y)
    long = np.zeros(n)
    long[a] = piece_long
    to_x, to_y = np.zeros(n), np.zeros(n)
    to_x[a], to_y[a] = _unit(along_x, along_y)  # towards the root
    ci, cj = tissue.cell_names(x, y)
    is_end = has & (as_b == 0)
    side_port = has & (as_b == 1) & (2e3 * radius >= p.port_min_um)
    side_port &= tissue.hash01(key, STREAM_PORT, vtype, ci, cj, 1) < long / p.port_every
    wanted = (is_end | side_port) & (long > 0.0)
    barred_by_sends = 0
    if sends is not None:
        barred_by_sends = int((wanted & ~sends).sum())
        wanted &= sends
    candidate = np.flatnonzero(wanted)
    port_name = tissue.hash_u64(
        key, STREAM_NODE, vtype[candidate], ci[candidate], cj[candidate]
    )
    candidate = candidate[np.lexsort((_bits(y[candidate]), _bits(x[candidate]), port_name))]
    port_name = tissue.hash_u64(
        key, STREAM_NODE, vtype[candidate], ci[candidate], cj[candidate]
    )
    same_name = int((port_name[1:] == port_name[:-1]).sum())
    kind_c = vtype[candidate]
    is_tip = is_end[candidate]
    side = np.where(
        tissue.hash01(key, STREAM_PORT, kind_c, ci[candidate], cj[candidate], 2) < 0.5,
        -1.0,
        1.0,
    )
    lean = p.lean * (
        2.0 * tissue.hash01(key, STREAM_PORT, kind_c, ci[candidate], cj[candidate], 3) - 1.0
    )
    ax, ay = to_x[candidate], to_y[candidate]
    out_x, out_y = _unit(-side * ay + lean * ax, side * ax + lean * ay)
    dir_x, dir_y = np.where(is_tip, -ax, out_x), np.where(is_tip, -ay, out_y)
    forced = np.where(
        is_tip,
        int(p.tip_steps),
        np.ceil((radius[candidate] + p.beyond_wall) / step).astype(np.int64),
    )
    rank = tissue.hash01(key, STREAM_RANK, kind_c, ci[candidate], cj[candidate])
    of = np.repeat(np.arange(len(candidate)), forced)
    number = np.arange(len(of)) - (np.cumsum(forced) - forced)[of]
    chain_x = x[candidate][of] + dir_x[of] * (step * (number + 1))
    chain_y = y[candidate][of] + dir_y[of] * (step * (number + 1))
    from_x = x[candidate][of] + dir_x[of] * (step * number)
    from_y = y[candidate][of] + dir_y[of] * (step * number)
    at_port = number == 0
    from_x[at_port], from_y[at_port] = x[candidate][of][at_port], y[candidate][of][at_port]
    bad = ~may(chain_x, chain_y)
    for k in (ARTERY, VEIN):
        other = kind_c[of] != k
        bad[other] |= walls.distance(chain_x[other], chain_y[other], k) < p.forced_other
        own_last = (number == forced[of] - 1) & (kind_c[of] == k) & ~is_tip[of]
        bad[own_last] |= (
            walls.distance(chain_x[own_last], chain_y[own_last], k) < p.forced_own
        )
    barred_by_place = np.zeros(len(candidate), dtype=bool)
    barred_by_place[of[bad]] = True
    # a forced step that crosses the axis of a drawn piece, but for the pieces that end at
    # the port itself
    crosses = np.zeros(len(candidate), dtype=bool)
    if len(of) and len(a):
        mid = cKDTree(np.column_stack([0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])]))
        reach = 0.5 * step + 0.5 * float(piece_long.max())
        i, j = _pairs_within(
            mid, np.column_stack([0.5 * (from_x + chain_x), 0.5 * (from_y + chain_y)]), reach
        )
        port = candidate[of[i]]
        apart_from_port = (a[j] != port) & (b[j] != port)
        i, j = i[apart_from_port], j[apart_from_port]
        hit = crossing(
            from_x[i], from_y[i], chain_x[i], chain_y[i], x[a[j]], y[a[j]], x[b[j]], y[b[j]]
        )
        crosses[of[i[hit]]] = True
    stays = ~barred_by_place & ~crosses
    # clashes: a candidate goes when one of higher or equal rank comes too near, whether or
    # not that one stays itself (only candidates that the place does not bar are held)
    live = stays[of]
    lx, ly, owner = chain_x[live], chain_y[live], of[live]
    lost = np.zeros(len(candidate), dtype=bool)
    if len(lx) > 1:
        pairs = cKDTree(np.column_stack([lx, ly])).query_pairs(
            max(p.apart, p.port_gap) * _SLACK, output_type="ndarray"
        )
        if len(pairs):
            i, j = pairs[:, 0], pairs[:, 1]
            ex, ey = lx[i] - lx[j], ly[i] - ly[j]
            need = np.where(kind_c[owner[i]] == kind_c[owner[j]], p.port_gap, p.apart)
            clash = (owner[i] != owner[j]) & (ex * ex + ey * ey < need * need)
            one, two = owner[i][clash], owner[j][clash]
            lost[one[rank[two] >= rank[one]]] = True
            lost[two[rank[one] >= rank[two]]] = True
    clashed = stays & lost
    stays &= ~lost
    keep = stays[of]
    pos_x, pos_y = chain_x[keep], chain_y[keep]
    cand_of, num = of[keep], number[keep]
    par = np.where(num == 0, -1, np.arange(len(pos_x)) - 1)
    knd = kind_c[cand_of].astype(np.int64)
    inc_x, inc_y = dir_x[cand_of], dir_y[cand_of]
    name = tissue.hash_u64(
        key, STREAM_NODE, knd, ci[candidate][cand_of], cj[candidate][cand_of], num
    )
    tree_number = np.cumsum(stays) - 1
    tree_of = tree_number[cand_of]
    born = np.full(len(pos_x), -1, dtype=np.int64)
    pieces = num + 1  # pieces from the port to the node
    kids = np.bincount(par[par >= 0], minlength=len(pos_x))
    record = {
        "drawn_nodes": int(n),
        "drawn_pieces": int(len(a)),
        "barred_by_sends": barred_by_sends,
        "candidates": int(len(candidate)),
        "candidates_at_ends": int(is_tip.sum()),
        "candidates_of_one_name": same_name,
        "barred_by_the_place": int(barred_by_place.sum()),
        "refused_for_a_crossing": int(crosses.sum()),
        "refused_for_a_crossing_alone": int((crosses & ~barred_by_place).sum()),
        "refused_for_a_crossing_alone_at_ends": int(
            (crosses & ~barred_by_place & is_tip).sum()
        ),
        "lost_a_clash": int(clashed.sum()),
        "trees": int(stays.sum()),
        "trees_at_ends": int((stays & is_tip).sum()),
        "trees_at_sides": int((stays & ~is_tip).sum()),
        "forced_nodes": int(len(pos_x)),
    }

    # ---- the asking points ---------------------------------------------------------------
    ask_x, ask_y = asking_lattice(key, p.pitch, (x0, x1, y0, y1), p.jitter)
    q_tree = cKDTree(np.column_stack([ask_x, ask_y])) if len(ask_x) else None
    free = may(ask_x, ask_y)
    alive = {}
    for k in (ARTERY, VEIN):
        alive[k] = (
            free
            & (walls.distance(ask_x, ask_y, k) > p.served_drawn)
            & (walls.distance(ask_x, ask_y, 3 - k) > p.apart)
        )
    record["asking_points_in_the_box"] = int(len(ask_x))
    record["asking_points_allowed"] = int(free.sum())
    record["asking_at_first"] = {int(k): int(alive[k].sum()) for k in (ARTERY, VEIN)}
    served2, apart2 = p.served * p.served, p.apart * p.apart

    def kill(new_x: np.ndarray, new_y: np.ndarray, k: int) -> None:
        if q_tree is None:
            return
        i, j = _pairs_within(q_tree, np.column_stack([new_x, new_y]), max(p.served, p.apart))
        ex, ey = new_x[i] - ask_x[j], new_y[i] - ask_y[j]
        d2 = ex * ex + ey * ey
        alive[k][j[d2 <= served2]] = False
        alive[3 - k][j[d2 <= apart2]] = False

    for k in (ARTERY, VEIN):
        if (knd == k).any():
            kill(pos_x[knd == k], pos_y[knd == k], k)

    # ---- the rounds ----------------------------------------------------------------------
    limit, pull2 = int(p.children), p.pull * p.pull
    near2 = (p.near * step) * (p.near * step)
    rounds, grown_by_round = 0, []
    # the index of a kind as it was built for its last turn, and the nodes of the kind
    # that were laid since
    index: dict[int, tuple[cKDTree, np.ndarray] | None] = {ARTERY: None, VEIN: None}
    since: dict[int, np.ndarray] = {k: np.flatnonzero(knd == k) for k in (ARTERY, VEIN)}
    # the round in which a point is next asked for the nodes within its pull
    wake: dict[int, np.ndarray] = {
        k: np.zeros(len(ask_x), dtype=np.int64) for k in (ARTERY, VEIN)
    }

    def indexed(rows: np.ndarray) -> cKDTree:
        return cKDTree(np.column_stack([pos_x[rows], pos_y[rows]]))

    while rounds < int(p.rounds):
        added = 0
        for k in (ARTERY, VEIN):
            mine = np.flatnonzero(knd == k)
            asking = np.flatnonzero(alive[k] if _plain else alive[k] & (wake[k] <= rounds))
            if len(mine) == 0 or len(asking) == 0:
                continue
            tree = indexed(mine)
            asked = min(4, len(mine))
            _, found = tree.query(
                np.column_stack([ask_x[asking], ask_y[asking]]),
                k=asked,
                distance_upper_bound=p.pull * _SLACK,
            )
            found = found.reshape(len(asking), asked)
            there = found < len(mine)
            if not _plain:
                # A point without a node within its pull pulls nothing: the arithmetic of
                # the pulls is done for the others alone, in the order of the lattice.
                # And it sleeps: a new node stands one step from a node of its kind, so
                # the nearest node comes nearer by a step a round at the most, and a
                # point whose nearest node lies d away has none within its pull for the
                # next (d - pull) / step rounds, whatever grows. It is woken a round
                # before that (the docstring of the module says why that is enough).
                some = there[:, 0]
                far = asking[~some]
                if len(far):
                    away, _ = tree.query(np.column_stack([ask_x[far], ask_y[far]]))
                    wake[k][far] = rounds + np.maximum(
                        1, np.floor((away - p.pull) / step - 1e-6).astype(np.int64)
                    )
                asking, found, there = asking[some], found[some], there[some]
            near = mine[np.minimum(found, len(mine) - 1)]
            ex = ask_x[asking][:, None] - pos_x[near]
            ey = ask_y[asking][:, None] - pos_y[near]
            d2 = ex * ex + ey * ey
            can = there & (d2 < pull2) & (kids[near] < limit)
            d2 = np.where(can, d2, np.inf)
            least = d2.min(axis=1)
            reached = least < np.inf
            # of equally near nodes the one of the smaller name
            pick = np.where(can & (d2 == least[:, None]), name[near], _GREATEST).argmin(
                axis=1
            )
            source = near[np.arange(len(asking)), pick][reached]
            px, py = _unit(
                ask_x[asking[reached]] - pos_x[source], ask_y[asking[reached]] - pos_y[source]
            )
            # sums in the order of the lattice
            tx = np.bincount(source, weights=px, minlength=len(pos_x))
            ty = np.bincount(source, weights=py, minlength=len(pos_x))
            count = np.bincount(source, minlength=len(pos_x))
            grow_from = np.flatnonzero((count > 0) & (kids < limit))
            if len(grow_from) == 0:
                continue
            wx = tx[grow_from] + p.straight * count[grow_from] * inc_x[grow_from]
            wy = ty[grow_from] + p.straight * count[grow_from] * inc_y[grow_from]
            norm = np.sqrt(wx * wx + wy * wy)
            fine = norm > p.weak * count[grow_from]
            grow_from, wx, wy, norm = grow_from[fine], wx[fine], wy[fine], norm[fine]
            wx, wy = wx / norm, wy / norm
            fine = wx * inc_x[grow_from] + wy * inc_y[grow_from] > p.back
            grow_from, wx, wy = grow_from[fine], wx[fine], wy[fine]
            new_x, new_y = pos_x[grow_from] + step * wx, pos_y[grow_from] + step * wy
            fine = may(new_x, new_y)
            fine &= walls.distance(new_x, new_y, 3 - k) > p.apart
            fine &= walls.distance(new_x, new_y, k) > p.own_wall
            if len(new_x):
                _, nearest = tree.query(np.column_stack([new_x, new_y]))
                at = mine[nearest]
                ex, ey = new_x - pos_x[at], new_y - pos_y[at]
                fine &= ex * ex + ey * ey > near2
                others = np.flatnonzero(knd == 3 - k)
                if len(others):
                    if not _plain and index[3 - k] is not None:
                        # the index that the other kind built for its last turn, and by
                        # themselves the nodes that it laid since
                        old_tree, old_rows = index[3 - k]
                        far2 = np.full(len(new_x), np.inf)
                        for rows, of_them in ((old_rows, old_tree), (since[3 - k], None)):
                            if len(rows) == 0:
                                continue
                            if of_them is None:
                                of_them = indexed(rows)
                            _, nearest = of_them.query(np.column_stack([new_x, new_y]))
                            at = rows[nearest]
                            ex, ey = new_x - pos_x[at], new_y - pos_y[at]
                            far2 = np.minimum(far2, ex * ex + ey * ey)
                    else:
                        _, nearest = indexed(others).query(np.column_stack([new_x, new_y]))
                        at = others[nearest]
                        ex, ey = new_x - pos_x[at], new_y - pos_y[at]
                        far2 = ex * ex + ey * ey
                    fine &= far2 > apart2
            grow_from, wx, wy = grow_from[fine], wx[fine], wy[fine]
            new_x, new_y = new_x[fine], new_y[fine]
            new_name = tissue.hash_u64(name[grow_from], STREAM_NODE, kids[grow_from])
            if len(new_x) > 1:
                close = cKDTree(np.column_stack([new_x, new_y])).query_pairs(
                    p.near * step * _SLACK, output_type="ndarray"
                )
                if len(close):
                    i, j = close[:, 0], close[:, 1]
                    ex, ey = new_x[i] - new_x[j], new_y[i] - new_y[j]
                    clash = ex * ex + ey * ey < near2
                    i, j = i[clash], j[clash]
                    new_rank = tissue.hash01(new_name, STREAM_RANK, 0)
                    gone = np.zeros(len(new_x), dtype=bool)
                    gone[i[new_rank[j] >= new_rank[i]]] = True
                    gone[j[new_rank[i] >= new_rank[j]]] = True
                    grow_from, wx, wy = grow_from[~gone], wx[~gone], wy[~gone]
                    new_x, new_y, new_name = new_x[~gone], new_y[~gone], new_name[~gone]
            if not _plain:
                index[k] = (tree, mine)
                since[k] = np.arange(len(pos_x), len(pos_x) + len(new_x))
            if len(new_x) == 0:
                continue
            pos_x, pos_y = np.concatenate([pos_x, new_x]), np.concatenate([pos_y, new_y])
            par = np.concatenate([par, grow_from])
            knd = np.concatenate([knd, np.full(len(new_x), k, dtype=np.int64)])
            inc_x, inc_y = np.concatenate([inc_x, wx]), np.concatenate([inc_y, wy])
            name = np.concatenate([name, new_name])
            tree_of = np.concatenate([tree_of, tree_of[grow_from]])
            born = np.concatenate([born, np.full(len(new_x), rounds, dtype=np.int64)])
            pieces = np.concatenate([pieces, pieces[grow_from] + 1])
            kids = np.concatenate([kids, np.zeros(len(new_x), dtype=np.int64)])
            kids[grow_from] += 1
            kill(new_x, new_y, k)
            added += len(new_x)
        rounds += 1
        grown_by_round.append(int(added))
        if added == 0:
            break
    record["rounds"] = int(rounds)
    record["grown_by_round"] = grown_by_round
    record["tree_nodes"] = int(len(pos_x))
    record["still_asking"] = {int(k): int(alive[k].sum()) for k in (ARTERY, VEIN)}
    # the nodes that hang on every node, the node with them: the deepest nodes hand their
    # count to their parents first
    hang = np.ones(len(pos_x), dtype=np.int64)
    for depth in range(int(pieces.max()) if len(pieces) else 0, 1, -1):
        at_depth = np.flatnonzero(pieces == depth)
        hang += np.bincount(
            par[at_depth], weights=hang[at_depth], minlength=len(hang)
        ).astype(np.int64)
    kept = candidate[stays]
    return Forest(
        x=pos_x,
        y=pos_y,
        parent=par,
        vtype=knd,
        name=name,
        born=born,
        tree=tree_of,
        along=step * pieces,
        beyond=step * hang,
        port_x=x[kept].copy(),
        port_y=y[kept].copy(),
        port_vtype=vtype[kept].copy(),
        port_tip=is_tip[stays].copy(),
        port_node=kept,
        record=record,
    )


def _getter(
    forest: Forest | Mapping[str, np.ndarray], read: tuple[str, ...]
) -> Callable[[str], np.ndarray]:
    """How the arrays of a forest are read: of the record, or of a mapping of arrays as a
    saved forest is. What is neither is refused by name, and so is a mapping that lacks
    one of the entries that are read."""

    def of_record(entry: str) -> np.ndarray:
        return getattr(forest, entry)

    def of_mapping(entry: str) -> np.ndarray:
        return np.asarray(forest[entry])

    if isinstance(forest, Forest):
        return of_record
    if not isinstance(forest, Mapping):
        raise ValueError(
            "'forest' of the side trees is a side_trees.Forest or a mapping of its arrays, "
            f"as a saved forest is; got {type(forest).__name__}."
        )
    for entry in read:
        if entry not in forest:
            raise ValueError(
                f"'forest' of the side trees has an entry {entry!r}, which is read here; "
                "the mapping that was given lacks it."
            )
    return of_mapping


_OF_THE_LUMENS = ("vtype", "tree", "parent", "beyond", "port_tip")


def _entries(column: np.ndarray) -> str:
    """How many entries an array has, as a refusal says it: the number along its one
    axis, and its shape where it has no axis or several."""
    return (
        str(column.shape[0]) if column.ndim == 1 else f"an array of the shape {column.shape}"
    )


def lumens(
    forest: Forest | Mapping[str, np.ndarray],
    capillary_lumen: float,
    port_radius: np.ndarray,
    rule: Rule | None = None,
) -> np.ndarray:
    """The lumen of the piece that ends at every node of a forest (mm, a diameter).

    ``capillary_lumen`` is the capillary lumen of the eye (mm) and ``port_radius`` the
    radius of the lumen of the drawn vessel at the port of every tree (mm, one per tree).
    A piece is as wide as the capillary lumen times the thinnest piece of its kind
    (``lumen_lo_artery``, ``lumen_lo_vein``) times the cube root of the tree beyond it
    (``beyond``) over ``lumen_unit``, not below the thinnest and not above the widest
    piece of its kind (``lumen_hi_artery``, ``lumen_hi_vein``); the first piece of a tree
    is at most ``lumen_port_share`` of the lumen of the drawn vessel that the tree
    leaves, and the whole of it where the tree goes on from the end of a drawn vessel;
    and no piece is wider than the piece before it. A lumen is so known when the forest
    is made and is the same in every field. This is the one function of the module that
    takes a cube root.

    Refused with a ``ValueError`` that names the entry: what is neither a ``Forest`` nor
    a mapping of its arrays, a mapping that lacks an entry that is read here (``vtype``,
    ``tree``, ``parent``, ``beyond``, ``port_tip``), a ``beyond`` that is not one finite
    number above 0 for every node (a piece has at least its own length beyond it), a
    capillary lumen that is not one finite number above 0 (a whole number beyond every
    64-bit number among it), port radii that are not one finite number above 0 for every
    tree, and numbers of the rule that are no ``Rule``.
    Taken as given: that the arrays are those of one forest, in which every node names
    its tree and its parent. The least lumen is handed down from a piece to the next in
    as many passes as there are nodes at the most, so the function ends whatever the
    parents are.
    """
    p = _checked_rule(rule)
    get = _getter(forest, _OF_THE_LUMENS)
    vtype, tree, parent = get("vtype"), get("tree"), get("parent")
    port_tip = np.asarray(get("port_tip"), dtype=bool)
    beyond = np.asarray(get("beyond"))
    if beyond.shape != parent.shape or beyond.dtype.kind not in "iuf":
        raise ValueError(
            f"'beyond' of the side trees is one number per node ({_entries(parent)}); got "
            f"an array of the type {beyond.dtype} and the shape {beyond.shape}."
        )
    beyond = beyond.astype(np.float64)
    wrong = ~(np.isfinite(beyond) & (beyond > 0))
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(
            "'beyond' of the side trees is a finite number above 0, the tree beyond a "
            f"piece with the piece itself; node {row} has {beyond[row]!r}."
        )
    capillary = _as_float(capillary_lumen)
    if not 0 < capillary < np.inf:
        raise ValueError(
            "'capillary_lumen' of the side trees is one finite number above 0, mm; got "
            f"{capillary_lumen!r}."
        )
    port_radius = np.asarray(port_radius)
    if port_radius.shape != port_tip.shape or port_radius.dtype.kind not in "iuf":
        raise ValueError(
            f"'port_radius' of the side trees is one number per tree "
            f"({_entries(port_tip)}); got an array of the type {port_radius.dtype} and the "
            f"shape {port_radius.shape}."
        )
    port_radius = port_radius.astype(np.float64)
    wrong = ~(np.isfinite(port_radius) & (port_radius > 0))
    if wrong.any():
        row = int(np.flatnonzero(wrong)[0])
        raise ValueError(
            f"'port_radius' of the side trees is a finite number above 0; tree {row} has "
            f"{port_radius[row]!r}."
        )
    artery = vtype == ARTERY
    thinnest = capillary * np.where(artery, p.lumen_lo_artery, p.lumen_lo_vein)
    widest = capillary * np.where(artery, p.lumen_hi_artery, p.lumen_hi_vein)
    lumen = np.minimum(
        np.maximum(thinnest * np.cbrt(beyond / p.lumen_unit), thinnest), widest
    )
    at_port = np.where(port_tip, 1.0, p.lumen_port_share) * (2.0 * port_radius)
    lumen = np.minimum(lumen, at_port[tree])
    # never wider than the piece before: the least from the port to the node, handed down
    # one piece a pass until nothing changes, which is so after a pass for every node at
    # the most
    has_parent, above = parent >= 0, np.maximum(parent, 0)
    for _ in range(len(lumen)):
        narrower = np.where(has_parent, np.minimum(lumen, lumen[above]), lumen)
        if (narrower == lumen).all():
            break
        lumen = narrower
    return lumen


def _ports_among(
    get: Callable[[str], np.ndarray],
    drawn_x: np.ndarray,
    drawn_y: np.ndarray,
    drawn_vtype: np.ndarray,
) -> tuple[np.ndarray, int]:
    """For every tree the number of its port among the drawn nodes that are given, found
    by its place as 64-bit numbers and its vessel type (-1 where it is not among them),
    and how many of the given places stand a second time. Drawn arrays that are not of
    one length along one axis are refused by name."""
    shapes = [np.asarray(column).shape for column in (drawn_x, drawn_y, drawn_vtype)]
    if len(shapes[0]) != 1 or shapes[1] != shapes[0] or shapes[2] != shapes[0]:
        raise ValueError(
            "'drawn_x', 'drawn_y' and 'drawn_vtype' of the side trees have one entry per "
            f"drawn node along one axis; got the shapes {shapes[0]}, {shapes[1]} and "
            f"{shapes[2]}."
        )
    place: dict[tuple[int, int, int], int] = {}
    twice = 0
    given = zip(
        _bits(drawn_x).tolist(), _bits(drawn_y).tolist(), np.asarray(drawn_vtype).tolist()
    )
    for number, entry in enumerate(given):
        if entry in place:
            twice += 1
        else:
            place[entry] = number
    ports = zip(
        _bits(get("port_x")).tolist(),
        _bits(get("port_y")).tolist(),
        get("port_vtype").tolist(),
    )
    here = np.array([place.get(entry, -1) for entry in ports], dtype=np.int64)
    return here, twice


_PER_NODE = ("x", "y", "vtype", "name", "born", "tree", "along", "beyond")
_OF_A_CUT = _PER_NODE + ("parent", "port_x", "port_y", "port_vtype")


def cut(
    forest: Forest | Mapping[str, np.ndarray],
    drawn_x: np.ndarray,
    drawn_y: np.ndarray,
    drawn_vtype: np.ndarray,
    box: Box,
) -> dict[str, np.ndarray | int]:
    """Of a forest, the trees whose port is a drawn node of a box: the port lies in the box
    (its border included) and is found, by its place as 64-bit numbers and its vessel type,
    among the drawn nodes that are given. Returns the tree nodes that are kept, in the
    order of the forest, with what the forest has of each (``x``, ``y``, ``vtype``,
    ``name``, ``born``, ``tree``, ``along``, ``beyond``), ``parent`` numbered among them,
    ``port`` (for the first node of a tree the number of its drawn node among those given,
    else -1) and ``of_forest`` (the number of the node in the forest), and three counts.

    Refused with a ``ValueError`` that names the entry: what is neither a ``Forest`` nor
    a mapping of its arrays, a mapping that lacks an entry that is read here, a box that
    is not four finite numbers with x0 <= x1 and y0 <= y1, and drawn arrays that are not
    of one length along one axis. Taken as given: that the arrays are those of one
    forest, and that the drawn arrays hold places and vessel types."""
    get = _getter(forest, _OF_A_CUT)
    x0, x1, y0, y1 = _checked_box(box)
    here, twice = _ports_among(get, drawn_x, drawn_y, drawn_vtype)
    port_x, port_y = get("port_x"), get("port_y")
    inside = (port_x >= x0) & (port_x <= x1) & (port_y >= y0) & (port_y <= y1)
    kept_tree = inside & (here >= 0)
    tree, parent = get("tree"), get("parent")
    keep = kept_tree[tree]
    renumbered = np.cumsum(keep) - 1
    found: dict[str, np.ndarray | int] = {entry: get(entry)[keep] for entry in _PER_NODE}
    found["parent"] = np.where(parent >= 0, renumbered[np.maximum(parent, 0)], -1)[keep]
    found["port"] = np.where(parent < 0, here[tree], -1)[keep]
    found["of_forest"] = np.flatnonzero(keep)
    found["trees_kept"] = int(kept_tree.sum())
    found["ports_in_the_box_not_found"] = int((inside & (here < 0)).sum())
    found["drawn_places_given_twice"] = int(twice)
    return found


def cut_by_node(
    forest: Forest | Mapping[str, np.ndarray],
    drawn_x: np.ndarray,
    drawn_y: np.ndarray,
    drawn_vtype: np.ndarray,
    box: Box,
) -> dict[str, np.ndarray | int]:
    """Of a forest, every tree node that lies in a box (its border included), whatever
    box its port lies in: the trees of a box as the drawn vessels of a box are the drawn
    vessels of the eye in it. Returns the tree nodes that are kept, in the order of the
    forest, with what the forest has of each (``x``, ``y``, ``vtype``, ``name``,
    ``born``, ``tree``, ``along``, ``beyond``), ``parent`` numbered among them (-1 for
    the first node of a tree and where the parent is not kept), ``first`` (whether the
    node is the first node of its tree), ``port`` (for a first node the number of its
    drawn node among those given, found by its place as 64-bit numbers and its vessel
    type; -1 where the port is not among them, and for every other node) and
    ``of_forest`` (the number of the node in the forest), and four counts. A node whose
    parent is not kept and that is no first node begins a part of a tree that stands
    without its foot.

    Refused and taken as given: what ``cut`` refuses and takes."""
    get = _getter(forest, _OF_A_CUT)
    x0, x1, y0, y1 = _checked_box(box)
    here, twice = _ports_among(get, drawn_x, drawn_y, drawn_vtype)
    x, y, tree, parent = get("x"), get("y"), get("tree"), get("parent")
    keep = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    renumbered = np.cumsum(keep) - 1
    above = np.maximum(parent, 0)
    parent_kept = (parent >= 0) & keep[above]
    found: dict[str, np.ndarray | int] = {entry: get(entry)[keep] for entry in _PER_NODE}
    found["parent"] = np.where(parent_kept, renumbered[above], -1)[keep]
    found["first"] = (parent < 0)[keep]
    found["port"] = np.where(parent < 0, here[tree], -1)[keep]
    found["of_forest"] = np.flatnonzero(keep)
    found["trees_with_a_node_kept"] = int(len(np.unique(tree[keep])))
    found["first_nodes_kept_whose_port_is_not_given"] = int(
        ((parent < 0) & keep & (here[tree] < 0)).sum()
    )
    found["nodes_kept_without_their_parent"] = int(
        (keep & (parent >= 0) & ~parent_kept).sum()
    )
    found["drawn_places_given_twice"] = int(twice)
    return found
