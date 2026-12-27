"""What drains through every piece of a capillary bed, and how much wider a piece is for it.

The deep bed of a field with side trees drains at points, the *feet* of its collecting
venules. A capillary in the open carries what comes in along itself; one that leads to a foot
carries what all those bring that join it on the way. So the vessels about a foot are a small
tree: a few wide ones, more that are narrower, and fine ones between them.

    factor = wider(a, b, length, lumen, feet, rule)

The module knows nothing of the retina. It is given a bed as a graph, the nodes at which it
drains and the numbers of the pattern (:class:`Rule`), and says by how much every piece is
wider. Of the package it imports ``doors`` alone.

**The way out.** From every node that a foot can be reached from, blood takes the way along
the bed that costs the least: a piece costs its length over its lumen, so that a wide one is
taken before a narrow one. A piece below 0.3 capillary lumens costs no more than one of 0.3, and
one above 3 no less than one of 3. The ways of all nodes are trees, one about every foot.

**The share of a piece** is the length of the bed that drains through it: of a piece on a way
its own length and all that comes to its far end; of one on no way, which lies between two
branches of these trees, the half of its own, for each half drains to its own side.

**The factor** is the share over ``unit`` to the power ``power``, held between the two numbers
of ``held``. A piece that no foot is reached from keeps its lumen, as every piece does with a
power of 0.

Lengths are added as whole numbers of half nanometres, so that a share is the same in whatever
order they are added: a piece has the same factor in every box that holds what drains through
it and the feet that this could drain to. Lengths are mm, a lumen is a diameter. The module
makes no random choice.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from vivarium_eye_vessels.retina.doors import Door

_NM = 1e6  # nanometres in a mm
# mm: no piece counts as shorter, so that every piece costs something.
_LEAST_LENGTH = 1e-6
# Capillary lumens: a narrower piece costs no more than one of the first, a wider one no less
# than one of the second.
_LUMENS_THAT_COUNT = (0.3, 3.0)


@dataclass(frozen=True)
class Rule:
    """The numbers of the drainage of a bed, with their defaults.

    A number with which no lumen can be given is refused when the record is made, with a
    ``ValueError`` that names it: what is no finite number, a number below 0, a power above 1,
    a unit that is not above 0 and a pair that falls.
    """

    power: float = 0.10  # of the share of a piece in what it is wider by; 0: none is wider
    unit: float = (
        0.1  # mm: a piece through which so much of the bed drains is as wide as it was
    )
    held: tuple[float, float] = (0.65, 1.6)  # the least and the greatest factor

    def __post_init__(self) -> None:
        _DOOR.check(self)


# What every number of the rule may be by itself.
_DOOR = Door(
    of="the drainage of the deep bed",
    whole={},
    above_0=("unit",),
    within={"power": (0.0, 1.0, "a power from 0 to 1")},
)


def shares(
    a: np.ndarray, b: np.ndarray, length: np.ndarray, lumen: np.ndarray, feet: np.ndarray
) -> np.ndarray:
    """The length (mm) of the bed that drains through every piece; NaN for a piece from which
    no foot is reached.

    ``a`` and ``b`` are the two nodes of every piece, numbers from 0 up, ``length`` its length
    in mm and ``lumen`` its lumen in capillary lumens. ``feet`` are the nodes at which the bed
    drains."""
    pieces, long = len(a), np.maximum(np.asarray(length, dtype=float), _LEAST_LENGTH)
    if not pieces or not len(feet):
        return np.full(pieces, np.nan)
    nodes = int(max(a.max(), b.max(), np.max(feet))) + 1
    low, high = np.minimum(a, b).astype(np.int64), np.maximum(a, b).astype(np.int64)
    cost = long / np.clip(lumen, *_LUMENS_THAT_COUNT)
    # of several pieces between the same two nodes the one that costs the least is the way
    order = np.lexsort((np.arange(pieces), cost, high, low))
    pair = low[order] * nodes + high[order]
    first = np.r_[True, pair[1:] != pair[:-1]]
    ways, of_pair = order[first], pair[first]
    graph = coo_matrix((cost[ways], (low[ways], high[ways])), shape=(nodes, nodes)).tocsr()
    far, before, _ = dijkstra(
        graph,
        directed=False,
        indices=np.unique(feet),
        min_only=True,
        return_predecessors=True,
    )
    reached = np.isfinite(far)
    on = np.flatnonzero(reached & (before >= 0))
    onto = before[on].astype(np.int64)
    leads = np.full(nodes, -1, dtype=np.int64)
    sought = np.minimum(on, onto) * nodes + np.maximum(on, onto)
    leads[on] = ways[np.searchsorted(of_pair, sought)]

    # in halves of a nanometre: the half of a piece is a whole number of them
    half = np.rint(long * _NM).astype(np.int64)
    share = half.copy()
    on_a_way = np.zeros(pieces, dtype=bool)
    on_a_way[leads[on]] = True
    beside = np.flatnonzero(~on_a_way)
    comes = np.zeros(nodes, dtype=np.int64)
    np.add.at(comes, a[beside], half[beside])
    np.add.at(comes, b[beside], half[beside])
    # from the farthest node inward every node hands on what has come to it
    for node in on[np.argsort(-far[on], kind="stable")].tolist():
        piece = leads[node]
        share[piece] = comes[node] + 2 * half[piece]
        comes[before[node]] += share[piece]
    return np.where(reached[a] & reached[b], share / (2.0 * _NM), np.nan)


def wider(
    a: np.ndarray,
    b: np.ndarray,
    length: np.ndarray,
    lumen: np.ndarray,
    feet: np.ndarray,
    rule: Rule,
) -> np.ndarray:
    """By how much the lumen of every piece is multiplied for what drains through it. The
    arguments are those of :func:`shares`."""
    if rule.power == 0.0:
        return np.ones(len(a))
    share = shares(a, b, length, lumen, feet)
    drains = np.isfinite(share)
    factor = np.ones(len(a))
    factor[drains] = np.clip((share[drains] / rule.unit) ** rule.power, *rule.held)
    return factor
