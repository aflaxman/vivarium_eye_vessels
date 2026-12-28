"""The ways on which a bed in lines drains: from every place downhill to the foot of a venule,
joining each other as small streams do.

In pictures of the deep bed fine vessels come from afar, join one after another and reach the
place where a venule goes up as a few, so that what gathers there looks like a small tree of
veins. Lines that are the ridges of a noise (:mod:`~vivarium_eye_vessels.retina.lines`) know
of no such place: they pass each other and cross like the threads of a web. Here a line is a
way through which enough of the bed drains.

    flow = towards_the_feet(side, first, shape, x, y, parent, outside, rule)
    line = streams(flow, angle, height, allowed, side, rule)

The module knows nothing of the retina. It is given the lattice of the lines, the branches that
gather at every foot (its *crown*, :mod:`~vivarium_eye_vessels.retina.crowns`) as nodes, how
far places lie outside the inner edge of the bed, the filtered noise whose ridges are the lines
of the other beds, and the numbers of the pattern (:class:`Rule`). Of the package it imports
``doors`` alone. The lines are made in two steps, and between them ``lines`` lets the
directions stray and filters the noise along them.

1. *Downhill.* A place drains to the branch that costs it the least. A node of a branch costs
   the way to it and ``road`` times the way from there along the branches to the foot, and one
   of a small crown up to ``weak`` more, so that a strong gathering takes more of the bed than
   a weak one beside it. Asked are the 96 nodes that lie the nearest: where many lie about a
   place, a farther one can cost less and is not taken. The slope of that cost, smoothed over
   0.03 mm, is the direction in which the bed drains. Near the inner edge ways that stood
   square to it would be the teeth of a comb: there the direction turns along the edge, to the
   side to which it leans already, within a bell of ``edge_mm`` where it leads away from the
   edge and of twice that where it leads towards it. Where no branch lies within ``reach``
   nothing drains.
2. *Streams.* From every cell of the lattice a way goes on to one of the eight cells beside it:
   to the highest of those that lie ahead, a higher one being nearer to the middle of a ridge
   and one that is straight ahead counting as higher by up to 0.6. So ways run on the ridges,
   and two that meet are one from there on. Nearly all end on a branch; one with nothing ahead
   of it ends where it is. A line runs where ``from_mm2`` of the bed or more drain through a
   cell; it begins where so much has come together.

That is a device of the drawing. In what order the capillaries of a retina join each other was
not measured for it.

**The same tissue from every box.** The lattice lies at absolute coordinates, nothing is drawn
at random here, and whether a line runs in a cell follows from the crowns that have a node
within :meth:`Rule.reads` of it, each as a whole, and from the noise within
:meth:`Rule.upstream` of it, which is filtered elsewhere and reads what it reads there. Lengths
are mm, an angle is in radians from +x towards +y, and a node without a parent is a foot.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina.doors import Door

Field = Callable[[np.ndarray, np.ndarray], np.ndarray]

# Numbers that stand in the rule itself: a change of one is a change of the rule.
# The slope is read on a lattice whose cells have so many sides of a cell of the lines.
_COARSER = 4
# So many nodes at the most are asked for what a place costs: those that lie the nearest.
_NEAREST = 96
# mm: the widths of the bells that smooth the cost, the directions that follow from it, and
# the way in which the inner edge runs.
_SMOOTH_COST, _SMOOTH_WAY, _SMOOTH_EDGE = 0.03, 0.03, 0.04
_BELLS = 4.0  # a bell is cut at so many of its widths
# Directions that cancel to less than this are none: on the line between two feet.
_LEAST_OF_A_WAY = 0.05
# A cell lies ahead from this cosine to the direction of its place on; and by so much times
# that cosine it counts as higher. A height counts no further than the third number.
_AHEAD, _STRAIGHT, _MOST_HEIGHT = 0.2, 0.6, 2.0
# Cells beside the cell of a node in which a way ends as well. With none the ways slip through
# between two nodes; with more of them a line comes to its end before it is near enough to a fine
# branch to stand on it (within some 7 um of a node). That holds of cells of about 5 um: of wider
# ones fewer lines stand on the branches.
_ENDS_WITHIN = 1
# So many cells have to drain through one at the least for a line to run there. With one or two
# every cell is a line, and a plane of lines has no middle: the bed would be left empty.
_FEWEST_CELLS = 8
# Places are asked for their nearest nodes so many at a time.
_AT_ONCE = 1 << 15
# The cells beside a cell, in the order in which they are asked: the first of two that count
# the same is taken.
_BESIDE = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))


@dataclass(frozen=True)
class Rule:
    """The numbers of the ways, with their defaults.

    A number with which no way can be laid, or with which one would take memory or time without
    bound, is refused when the record is made, with a ``ValueError`` that names it: what is no
    finite number, a number below 0, one that is not above 0 where it has to be, a way along the
    branches that counts more than one beside them, a ``reach``, a ``weak`` or an ``edge_mm`` of
    more than 3 mm, an ``edge_mm`` of less than 0.001 mm, a pair that is none, falls or has a
    number above 100 mm, and more of a bed than 0.02 mm^2 before a line begins. How little of a
    bed that can be hangs on the lattice of the lines (:meth:`check_cells`).
    """

    from_mm2: float = 0.0016  # a line runs where so much of the bed drains; 0: no way does
    road: float = 0.7  # a mm along a branch costs so much of one beside it
    reach: float = 0.9  # mm: a place farther from every branch drains nowhere
    weak: float = 0.3  # mm: so much more costs a node of the smallest crown
    weak_mm: tuple[float, float] = (0.3, 1.2)  # one of no more than the first, all its
    # branches together; from the second on it costs nothing more
    edge_mm: float = 0.16  # the width of the bell in which ways turn along the inner edge

    def __post_init__(self) -> None:
        _DOOR.check(self)

    def check_cells(self, side: float) -> None:
        """Refuse, by its name, less of a bed before a line begins than eight cells of ``side`` mm,
        with which nearly every cell would be a line. 0, with which no way is one, is taken.
        """
        least = _FEWEST_CELLS * side**2
        if 0.0 < self.from_mm2 < 0.999 * least:
            cells = f"{_FEWEST_CELLS} cells of the lattice of the lines, {least:.4g} mm^2"
            raise _DOOR.refused("from_mm2", f"0, or at least {cells}", self.from_mm2)

    def upstream(self, side: float) -> float:
        """How far (mm) from a cell of ``side`` mm the ways can begin at the most, and what turns
        them lie, from which it follows whether a line runs through it: were one longer, it alone
        would bring enough."""
        smoothed = _BELLS * (_SMOOTH_COST + _SMOOTH_WAY) + 3.0 * _COARSER * side
        return math.sqrt(2.0) * side * _enough(self, side) + smoothed

    def reads(self, side: float) -> float:
        """How far (mm) from a cell of ``side`` mm the nearest node of a crown can lie at the most
        from which it follows whether a line runs through it. Such a crown counts as a whole: by
        the way from the node to its foot and by how long all its branches are, wherever they
        lie."""
        return self.reach + self.upstream(side)


# What every number of the rule may be by itself.
_DOOR = Door(
    of="the ways of the deep bed",
    whole={},
    above_0=("reach", "edge_mm"),
    within={
        "from_mm2": (0.0, 0.02, "at most 0.02 mm^2"),
        "road": (0.0, 1.0, "a share from 0 to 1"),
        "reach": (0.0, 3.0, "at most 3 mm"),
        "weak": (0.0, 3.0, "at most 3 mm"),
        "weak_mm": (0.0, 100.0, "two lengths of at most 100 mm"),
        "edge_mm": (0.001, 3.0, "from 0.001 to 3 mm"),
    },
)


@dataclass(frozen=True, eq=False)
class Flow:
    """How a bed drains, in the cells of the lattice of its lines."""

    # the direction, 0 where the bed has none
    angle: np.ndarray
    # whether it has one
    runs: np.ndarray
    # whether a branch lies within reach
    drains: np.ndarray
    # whether a branch lies there, on which a way ends
    ends: np.ndarray


def _enough(rule: Rule, side: float) -> int:
    """How many cells of ``side`` mm have to drain through a cell for a line to run there."""
    return max(int(round(rule.from_mm2 / side**2)), 1)


def _along_the_branches(
    x: np.ndarray, y: np.ndarray, parent: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """For every node how far it is along its branches to the foot, and how long all branches of
    its crown are together."""
    count = len(x)
    onto = np.where(parent >= 0, parent, np.arange(count))
    own = np.hypot(x - x[onto], y - y[onto])
    far = own
    # every round doubles how many pieces of the way are taken together
    for _ in range(max(count, 1).bit_length()):
        far = far + far[onto]
        onto = onto[onto]
    return far, np.bincount(onto, weights=own, minlength=count)[onto]


def _costs(
    x: np.ndarray, y: np.ndarray, parent: np.ndarray, places: np.ndarray, rule: Rule
) -> tuple[np.ndarray, np.ndarray]:
    """What it costs (mm) to drain from every one of some ``places``, (n, 2), and whether a
    branch lies within reach of it. No place costs more than one out of reach."""
    along, crown = _along_the_branches(x, y, parent)
    low, high = rule.weak_mm
    weak = np.clip((high - crown) / max(high - low, 1e-9), 0.0, 1.0)
    # what a node costs from the place at which it lies; one more for a node that is none
    of_node = np.r_[rule.road * along + rule.weak * weak, 0.0]
    most = 2.0 * rule.reach + rule.weak
    cost, near = np.full(len(places), most), np.zeros(len(places), dtype=bool)
    if len(x):
        tree = cKDTree(np.column_stack([x, y]))
        nearest = np.arange(1, min(_NEAREST, len(x)) + 1)
        for k in range(0, len(places), _AT_ONCE):
            some = slice(k, k + _AT_ONCE)
            away, node = tree.query(places[some], k=nearest, distance_upper_bound=rule.reach)
            near[some] = np.isfinite(away[:, 0])
            cost[some] = np.minimum((away + of_node[node]).min(axis=1), most)
    return cost, near


def _of_length_1(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vectors at their length of 1, and 0 and 0 where they have next to none."""
    size = np.hypot(x, y)
    has = size > 1e-6
    size = np.where(has, size, 1.0)
    return np.where(has, x / size, 0.0), np.where(has, y / size, 0.0)


def _along_the_edge(
    way_x: np.ndarray, way_y: np.ndarray, outside: np.ndarray, side: float, rule: Rule
) -> tuple[np.ndarray, np.ndarray]:
    """The directions of a lattice of ``side`` mm, turned along the inner edge of the bed near
    it; a cell without one is given none, and where ``outside``, how far (mm) the cells lie
    outside that edge, does not say on which side it lies, a direction stays what it was."""
    smooth = ndimage.gaussian_filter(outside, _SMOOTH_EDGE / side, truncate=_BELLS)
    out_x, out_y = _of_length_1(*np.gradient(smooth, side))
    off = np.clip(outside / rule.edge_mm, 0.0, 16.0)
    at_the_edge, about_it = np.exp(-(off**2)), np.exp(-((0.5 * off) ** 2))
    away = way_x * out_x + way_y * out_y
    beside = way_y * out_x - way_x * out_y
    away = away * (1.0 - np.where(away < 0.0, about_it, at_the_edge))
    turned = np.where(beside < 0.0, -1.0, 1.0) * np.sqrt(np.maximum(1.0 - away**2, 0.0))
    turned = np.where(np.hypot(way_x, way_y) > 0.0, turned, 0.0)
    beside = about_it * turned + (1.0 - about_it) * beside
    flat = (out_x == 0.0) & (out_y == 0.0)
    return (
        np.where(flat, way_x, away * out_x - beside * out_y),
        np.where(flat, way_y, away * out_y + beside * out_x),
    )


def towards_the_feet(
    side: float,
    first: tuple[int, int],
    shape: tuple[int, int],
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    outside: Field | None,
    rule: Rule,
) -> Flow:
    """How a bed drains to the branches that gather at its feet, in the cells of a lattice.

    Cell (i, j) of the lattice of the lines has its centre at (i + 0.5, j + 0.5) times ``side``
    mm; ``first`` is the first that is asked for and ``shape`` how many there are. ``x`` and
    ``y`` are the nodes of the branches and ``parent`` for each the node before it on the way to
    its foot, -1 for a foot. ``outside(x, y)`` is how far (mm) a place lies outside the inner
    edge of the bed, None for a bed without one."""
    rule = _DOOR.taken(rule, Rule)
    wide = _COARSER * side
    low = [i // _COARSER - 1 for i in first]
    count = [-(-(i + n) // _COARSER) + 1 - k for i, n, k in zip(first, shape, low)]
    at = [wide * (k + np.arange(n) + 0.5) for k, n in zip(low, count)]
    at_x, at_y = np.meshgrid(*at, indexing="ij")
    places = np.column_stack([at_x.ravel(), at_y.ravel()])
    cost, near = (v.reshape(count) for v in _costs(x, y, parent, places, rule))
    smooth = ndimage.gaussian_filter(cost, _SMOOTH_COST / wide, truncate=_BELLS)
    way_x, way_y = _of_length_1(*(-slope for slope in np.gradient(smooth, wide)))
    if outside is not None:
        way_x, way_y = _of_length_1(
            *_along_the_edge(way_x, way_y, outside(at_x, at_y), wide, rule)
        )
    # the middles of the finer cells among those of the wide ones
    among = np.meshgrid(
        *(
            (np.arange(i, i + n) + 0.5) / _COARSER - 0.5 - k
            for i, n, k in zip(first, shape, low)
        ),
        indexing="ij",
    )
    way_x, way_y = (
        ndimage.map_coordinates(
            ndimage.gaussian_filter(way, _SMOOTH_WAY / wide, truncate=_BELLS),
            among,
            order=1,
            mode="nearest",
        )
        for way in (way_x, way_y)
    )
    runs = np.hypot(way_x, way_y) > _LEAST_OF_A_WAY
    ends = np.zeros(shape, dtype=bool)
    i, j = (np.floor(v / side).astype(np.int64) - k for v, k in zip((x, y), first))
    held = (i >= 0) & (i < shape[0]) & (j >= 0) & (j < shape[1])
    ends[i[held], j[held]] = True
    return Flow(
        angle=np.where(runs, np.arctan2(way_y, way_x), 0.0),
        runs=runs,
        drains=near[tuple(np.floor(k + 0.5).astype(np.int64) for k in among)],
        ends=ndimage.binary_dilation(ends, iterations=_ENDS_WITHIN),
    )


def _onto(
    way_x: np.ndarray, way_y: np.ndarray, height: np.ndarray, allowed: np.ndarray
) -> np.ndarray:
    """The number of the cell to which the way from every cell goes on, -1 where none does. The
    cells have their numbers row by row."""
    n, m = height.shape
    number = np.arange(n * m).reshape(n, m)
    best, onto = np.full((n, m), -np.inf), np.full((n, m), -1, dtype=np.int64)
    for i, j in _BESIDE:
        here = (slice(max(-i, 0), n - max(i, 0)), slice(max(-j, 0), m - max(j, 0)))
        there = (slice(max(i, 0), n - max(-i, 0)), slice(max(j, 0), m - max(-j, 0)))
        ahead = (way_x[here] * i + way_y[here] * j) / math.hypot(i, j)
        worth = height[there] + _STRAIGHT * ahead
        takes = (ahead >= _AHEAD) & allowed[there] & (worth > best[here])
        best[here] = np.where(takes, worth, best[here])
        onto[here] = np.where(takes, number[there], onto[here])
    return onto


def _gathered(onto: np.ndarray, allowed: np.ndarray, enough: int) -> np.ndarray:
    """How many cells drain through every cell, itself among them: all where they are fewer than
    ``enough``, and no fewer than so many where they are not. ``onto`` is the cell to which
    each one leads, or -1. Cells that lead round in a ring are counted over again, so that such
    a ring is a line; of the 2.56 million cells of a bed two lay on one."""
    cells, onto = allowed.ravel().astype(np.float64), onto.ravel()
    # after so many rounds the cells within ``enough`` - 1 steps have been counted, and a way of
    # as many cells is enough by itself
    for _ in range((enough - 1).bit_length()):
        leads = np.flatnonzero(onto >= 0)
        cells = cells + np.bincount(onto[leads], cells[leads], minlength=len(cells))
        farther = np.full(len(onto), -1, dtype=np.int64)
        farther[leads] = onto[onto[leads]]
        onto = farther
    return cells.reshape(allowed.shape)


def streams(
    flow: Flow,
    angle: np.ndarray,
    height: np.ndarray,
    allowed: np.ndarray,
    side: float,
    rule: Rule,
) -> np.ndarray:
    """The cells of the lattice in which a line runs because enough of the bed drains through
    them; the lines are as wide as the ways that lie beside each other.

    ``flow`` is what :func:`towards_the_feet` gives for the cells, ``angle`` the direction in
    each, which strays from that of the flow, ``height`` the height of the filtered noise in its
    local spread, ``allowed`` where a line may run, and ``side`` the side of a cell (mm). With a
    ``from_mm2`` of 0 there is none."""
    rule = _DOOR.taken(rule, Rule)
    if rule.from_mm2 == 0.0:
        return np.zeros(allowed.shape, dtype=bool)
    enough = _enough(rule, side)
    way_x, way_y = (np.where(flow.runs, of(angle), 0.0) for of in (np.cos, np.sin))
    onto = _onto(way_x, way_y, np.clip(height, -_MOST_HEIGHT, _MOST_HEIGHT), allowed)
    onto[flow.ends] = -1
    line = _gathered(onto, allowed, enough) >= enough
    # two ways with no more than two cells between them are one line
    between = ndimage.binary_closing(line, np.ones((3, 3), dtype=bool))
    return (line | between) & allowed
