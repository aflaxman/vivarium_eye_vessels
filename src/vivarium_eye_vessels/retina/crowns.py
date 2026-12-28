"""The small trees by which the deep bed drains, one about the foot of every collecting
venule.

In pictures of the deep bed capillaries run together at points, from all sides or from one,
and a venule goes up from there. Such a point is the *foot* of a collecting venule, and what
gathers there is its *crown*: arms that leave the foot, fork and end, and in a share of the
crowns, by default in all, a *trunk* with arms at its side and at its end. The lines of the bed
(:mod:`~vivarium_eye_vessels.retina.lines`) stand on the crowns as those of the superficial
bed stand on the side trees.

    grown = grow(names, x, y, allowed, lumen, rule)

The module knows nothing of the retina. It is given the feet with their names, a function of
places that says where a branch may stand, the capillary lumen and the numbers of the pattern
(:class:`Rule`). Of the package it imports ``tissue`` and ``doors`` alone.

**How a crown grows.** A branch is a way of steps of 10 um. How long it is to be is planned
before it runs. It bends a little one way, strays from step to step and turns away from the
foot.

1. *Strength.* Every crown has one, a number about 1: a strong crown has more and longer
   arms, and wider ones where a branch is wider for what hangs on it.
2. *Trunk.* A share of the crowns has one. It leaves the foot and runs before every arm.
3. *Arms.* They leave the foot on all sides, or, in a share of the crowns, on one side alone.
   Every fourth node of a trunk sends one to one of its sides, and its end sends three. The
   one that is planned the longest runs first.
4. *Forks.* An arm of 0.09 mm and more forks on its way. The branch that leaves it there and
   the rest of the arm fork once more in a share of the cases, and so does what leaves these.
5. *Lumens.* A branch has the lumen of an end where it ends and is the wider the more of the
   crown hangs on it, by default by nothing: what gathers in a field is made wider there by
   what of the whole bed drains through it. A trunk has a lumen of its own at the least. No
   piece is wider than a bound for all crowns.

A branch keeps ``clear`` of every other branch of its crown, but for a stretch at its
beginning (``free``), and crosses none there either; nor does it cross itself. Where the next
step would come too near it turns aside, and where no turn leads to a place that is clear by
0.8 of ``clear`` at the least it ends, as it does where no branch may stand.

**What the strength does.** The numbers of a rule are those of a crown of strength 1. The
strength multiplies the number of the arms by its root, by 1.3 at the most, and no crown is
planned with fewer than 3; the length of an arm by its root, by 1.4 at the most; the length of
a trunk by itself, by 1.5 at the most; what a trunk is wider than one capillary lumen by itself,
by 1.4 at the most; and what a branch is wider where the crown hangs on it by itself, by 1.6 at
the most. So a weak crown has a shorter trunk, which is thinner as well where trunks are wider
than a capillary, and, where the rule names more than 3 at the least, it can have fewer arms
than that; a strong one can have more than the most. A trunk that is no wider than one
capillary lumen is as wide in every crown.
The bound on the lumens is no number of a crown of strength 1: it holds whatever the strength.

**One crown by itself.** What grows about a foot follows from its name, from the places of the
feet about it, from ``allowed`` and from the numbers of the rule, and from no branch of
another crown. A branch ends where it would come farther than ``longest`` from its foot, and
where another foot is not farther by ``clear`` than its own. So the nodes of two crowns lie
``clear`` or more from each other though neither crown knows the other, and a crown is the
same wherever its foot and the feet within twice ``longest`` and ``clear`` of it are known,
whether a crown is asked of those feet too or not (``others`` of :func:`grow`).

Whether a branch may stand at a place is read at the middle of the cell that holds the place,
of a square lattice of 10 um at absolute coordinates. Every random number is a hash of the
name of a foot, of a branch or of a step along it (``tissue.STREAMS``: ``crown`` and
``crown_way``). The module makes no random generator. The last digits of its sines and
exponentials are those of the numerical library, so a crown that is grown elsewhere can
differ in a branch. Lengths are mm, a lumen is a diameter, directions are radians.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import tissue
from vivarium_eye_vessels.retina.doors import Door, as_float

Mask = Callable[[np.ndarray, np.ndarray], np.ndarray]

STEP = 0.010  # mm: a step of a branch, and a cell in which it is read where one may stand

# Numbers that stand in the rule itself: a change of one is a change of the rule.
# Radians: a branch takes the first of these turns that leads to where it is clear.
_ASIDE = np.array([0.0, 0.26, -0.26, 0.52, -0.52])
# A branch ends where no turn finds it this share of ``clear``.
_LEAST_CLEAR = 0.8
# Of the stray of a step so much goes on into the next, and so much of it is turned.
_STRAY_KEPT, _STRAY_TURNED = 0.75, 0.5
# mm: a branch bends by its own bend over this much of its length; and nearer to the foot than
# the second it is not turned away from it.
_BENDS_OVER = 0.3
_NEAR_THE_FOOT = 0.02
# The least number of arms; and the bounds within which the strength of a crown acts on their
# number, on their length, on the length of a trunk and on the lumens of arms and trunk.
_FEWEST_ARMS = 3
_MOST_ARMS_OF_THE_STRONG, _LONGEST_OF_THE_STRONG, _TRUNK_OF_THE_STRONG = 1.3, 1.4, 1.5
_WIDEST_OF_THE_STRONG, _WIDEST_TRUNK_OF_THE_STRONG = 1.6, 1.4
# Radians: the arms of a crown that has them on one side lie within so much; and how much an
# arm strays from its place among the others, as a share of what lies between two.
_ONE_SIDE = (2.4, 4.0)
_OFF_ITS_PLACE = 0.22
# The first node of a trunk that sends an arm, and every so many after it; the degrees at
# which these leave it, and their length against that of an arm of the foot; and the ways on
# from its end (radians), each times a share of its own.
_FIRST_OF_A_TRUNK, _EVERY_OF_A_TRUNK = 3, 4
_ASIDE_OF_A_TRUNK_DEG = (40.0, 65.0)
_ARM_OF_A_TRUNK = 0.8
_ON_FROM_A_TRUNK, _SHARE_OF_THAT = (-0.9, 0.0, 0.9), (0.5, 1.0)
# Nodes: a shorter branch does not fork; the most forks one after another; and the length of a
# branch that leaves at a fork against what is left of the one that it leaves.
_FORKS_FROM = 9
_MOST_FORKS = 3
_AT_A_FORK = (0.8, 1.3)
# The draws of a crown, under the name of its foot.
_STRENGTH, _FIRST_WAY, _IS_ONE_SIDED, _HOW_WIDE, _HOW_MANY, _HAS_TRUNK, _TRUNK_LONG = range(7)
# The draws of a branch, under its own name.
(
    _LENGTH,
    _BEND,
    _PLACE,
    _SIDE,
    _ANGLE,
    _FORKS,
    _FORK_AT,
    _FORK_SIDE,
    _FORK_ANGLE,
    _FORK_LONG,
) = range(10)
# The numbers of the branches: of a foot its trunk, the arms along that, those at its end and
# those that leave the foot; of a branch the one that leaves it and what is left of itself.
_TRUNK, _ALONG_THE_TRUNK, _AT_ITS_END, _OF_THE_FOOT = 1000, 1100, 1200, 1300
_LEAVES, _GOES_ON = 1001, 1002

_SHARES = ("fans", "trunks", "outward", "fork_again")
_SPREADS = ("spread", "unequal", "more_power")
_ANGLES = ("wander_deg", "bend_deg")
_MOST_ARMS = 32
_FARTHEST = 1.0  # mm


@dataclass(frozen=True)
class Rule:
    """The numbers of the crowns, with their defaults.

    Lengths are mm, a pair are the least and the greatest, a spread is a standard deviation.
    ``arms``, ``long``, ``trunk``, ``more`` and ``trunk_lumen`` are those of a crown of strength
    1: a crown has them times what its own strength makes of them (the module says how much),
    and so do the bounds of a pair. ``widest`` holds for every crown.

    A number with which no crown can be grown, or with which one would take memory or time
    without bound, is refused when the record is made, with a ``ValueError`` that names it:
    what is no finite number, a number below 0, one that is not above 0 where it has to be, a
    share above 1, an angle above 180 degrees, a spread or a power above 5, a pair that falls,
    arms that are no whole numbers or more than 32, a fork behind the end of its branch,
    crowns that reach farther than 1 mm, a shortest branch that is longer than the longest, a
    clearance below a step, with which two branches could cross, and a free stretch so short
    that no branch would come clear of the place that it leaves.
    """

    # --- the arms
    arms: tuple[int, int] = (2, 4)  # how many leave a foot at strength 1, whole numbers
    fans: float = 0.9  # share of the crowns that have them on one side alone
    long: float = 0.16  # the length of an arm, in the middle of all
    spread: float = 0.35  # of the logarithm of that length
    longest: float = 0.48  # no branch is longer, and none comes farther from its foot
    shortest: float = 0.045  # and one that would be shorter is none
    unequal: float = 0.8  # spread of the logarithm of the strength of a crown
    # --- the trunk
    trunks: float = 1.0  # share of the crowns that have one
    trunk: tuple[float, float] = (0.12, 0.4)  # its length at strength 1
    # --- how a branch runs
    clear: float = 0.024  # what it keeps from another crown, and 0.8 of it from a branch
    free: float = 0.05  # from its beginning, as far as which it does not
    wander_deg: float = 10.0  # spread of what its direction strays in a step
    bend_deg: float = 45.0  # spread of what it bends one way over 0.3 mm
    outward: float = 0.12  # share of the turn away from the foot that a step makes
    # --- how it forks
    fork: tuple[float, float] = (0.12, 0.45)  # at this share of its length
    fork_deg: tuple[float, float] = (18.0, 34.0)  # and by this angle
    fork_again: float = 0.85  # share of the branches beyond a fork that do
    # --- lumens, in capillary lumens
    lumen: float = 0.77  # a branch at its end,
    more: float = 0.0  # and so much more where as much of the crown hangs on it
    more_mm: float = 0.50  # as this, in mm;
    more_power: float = 0.60  # where less does, by this power of it
    trunk_lumen: float = 0.77  # a trunk at strength 1, at the least
    widest: float = 1.46  # and no piece of any crown is wider

    def __post_init__(self) -> None:
        _check_rule(self)

    @property
    def apart(self) -> float:
        """How far (mm) from a foot another can lie at the most from which it follows what
        stands about the first: no farther one is as near to a place as the own foot can be.
        """
        return 2.0 * self.longest + self.clear


# What every number of the rule may be by itself.
_DOOR = Door(
    of="the crowns of the deep bed",
    whole={},
    above_0=(
        "long",
        "longest",
        "shortest",
        "clear",
        "lumen",
        "more_mm",
        "trunk_lumen",
        "widest",
    ),
    within={
        **{name: (0.0, 1.0, "a share from 0 to 1") for name in _SHARES},
        **{name: (0.0, 180.0, "an angle from 0 to 180 degrees") for name in _ANGLES},
        **{name: (0.0, 5.0, "at most 5") for name in _SPREADS},
        "longest": (0.0, _FARTHEST, f"at most {_FARTHEST:g} mm"),
    },
)


def _check_rule(rule: Rule) -> None:
    """Refuse, by its name, a number with which no crown can be grown or with which one would
    take memory or time without bound."""
    _DOOR.check(rule)
    if any(as_float(count) % 1.0 or as_float(count) > _MOST_ARMS for count in rule.arms):
        raise _DOOR.refused(
            "arms", f"two whole numbers of at most {_MOST_ARMS}, like (6, 10)", rule.arms
        )
    if as_float(rule.fork[1]) > 1.0:
        raise _DOOR.refused("fork", "two shares above 0 and at most 1", rule.fork)
    if as_float(rule.fork_deg[1]) > 180.0:
        raise _DOOR.refused("fork_deg", "two angles of at most 180 degrees", rule.fork_deg)
    if as_float(rule.shortest) > as_float(rule.longest):
        raise _DOOR.refused(
            "shortest", f"not above 'longest' ({rule.longest!r}), mm", rule.shortest
        )
    if as_float(rule.clear) < STEP:
        raise _DOOR.refused("clear", f"at least one step ({STEP} mm)", rule.clear)
    # how far from there the first node beyond the free stretch lies at the most
    beyond = STEP * (math.floor(as_float(rule.free) / STEP) + 1)
    if beyond <= _LEAST_CLEAR * as_float(rule.clear):
        raise _DOOR.refused(
            "free",
            "long enough for a branch to come clear of the place that it leaves ('clear', "
            f"{rule.clear!r} mm)",
            rule.free,
        )


@dataclass(frozen=True, eq=False)
class Crowns:
    """The crowns about the feet of a field as nodes: the feet first, in their order, and
    then crown after crown, every node behind the one that it hangs on.

    ``parent``
        The node before it on the way to the foot, -1 for a foot.
    ``foot``
        The number of its foot.
    ``lumen``
        The lumen (mm, a diameter) of the piece from the node to its parent; of a foot that of
        the widest piece that ends there, or of an end of a branch where none does.
    ``along_x``, ``along_y``
        The unit vector along that piece away from the foot, 0 and 0 for a foot.
    """

    x: np.ndarray
    y: np.ndarray
    parent: np.ndarray
    foot: np.ndarray
    lumen: np.ndarray
    along_x: np.ndarray
    along_y: np.ndarray


def _uniform(name: np.uint64, draw: int, bounds: tuple[float, float] = (0.0, 1.0)) -> float:
    """A number between two bounds, the draw of this number under a name."""
    share = float(tissue.hash01(name, tissue.STREAMS["crown"], np.int64(draw)))
    return bounds[0] + (bounds[1] - bounds[0]) * share


def _normal(name: np.uint64, draw: int) -> float:
    """A normal number, the draw of this number under a name."""
    return float(tissue.hash_normal(name, tissue.STREAMS["crown"], np.int64(draw)))


def _either_side(name: np.uint64, draw: int) -> float:
    """1 or -1 with the same chance, the draw of this number under a name."""
    return 1.0 if _uniform(name, draw) < 0.5 else -1.0


def _named(name: np.uint64, number: int) -> np.uint64:
    """The name of a branch of a crown, or of a branch of a branch, by its number."""
    return tissue.hash_u64(name, tissue.STREAMS["crown"], np.int64(number))


@dataclass(frozen=True)
class _Planned:
    """A branch before it runs: its name, the node that it leaves, the direction in which it
    does and how long it is to be."""

    name: np.uint64
    node: int
    angle: float
    length: float


def _crosses(
    at: np.ndarray, to: np.ndarray, before: np.ndarray, after: np.ndarray
) -> np.ndarray:
    """Which of the steps from ``at``, (2,), to the places ``to``, (2, n), cross one of the
    pieces from ``before`` to ``after``, (2, m). A piece that ends where the steps begin
    crosses none of them."""

    def side(of: np.ndarray, begin: np.ndarray, end: np.ndarray) -> np.ndarray:
        """On which side of the line from ``begin`` to ``end`` places lie: 1, -1 or 0."""
        way = end - begin
        return np.sign(way[0] * (of[1] - begin[1]) - way[1] * (of[0] - begin[0]))

    at, to = at[:, None, None], to[:, :, None]
    before, after = before[:, None], after[:, None]
    apart = side(before, at, to) * side(after, at, to) < 0.0
    return (apart & (side(at, before, after) * side(to, before, after) < 0.0)).any(axis=1)


class _Ground:
    """Where a branch may stand about one foot: what ``allowed`` says of the middles of the
    cells about it, as far as a crown can reach."""

    def __init__(self, x: float, y: float, allowed: Mask, reach: float) -> None:
        self._i0, self._j0 = (math.floor((v - reach) / STEP) for v in (x, y))
        count = math.ceil(2.0 * reach / STEP) + 2
        at = STEP * (np.arange(count) + 0.5)
        middle_x, middle_y = np.meshgrid(
            STEP * self._i0 + at, STEP * self._j0 + at, indexing="ij"
        )
        self._may = np.asarray(allowed(middle_x, middle_y))
        if self._may.shape != middle_x.shape or self._may.dtype != np.bool_:
            raise ValueError(
                "Where a branch of a crown may stand is told as a function of places, "
                "allowed(x, y), that gives one truth value for every place; for places of the "
                f"shape {middle_x.shape} it gave an array of the shape {self._may.shape} and "
                f"the type {self._may.dtype}."
            )

    def may(self, x: float, y: float) -> bool:
        """Whether a branch may stand at a place; not where the lattice does not reach."""
        i, j = math.floor(x / STEP) - self._i0, math.floor(y / STEP) - self._j0
        count = len(self._may)
        return 0 <= i < count and 0 <= j < count and bool(self._may[i, j])


class _Crown:
    """One crown while it grows: the places of its nodes, the foot first, and the node before
    each of them.

    ``others`` are the other feet that lie within twice ``longest`` and ``clear`` of its own,
    (n, 2): no farther one is as near to a place as the own foot can be."""

    def __init__(
        self, x: float, y: float, others: np.ndarray, allowed: Mask, rule: Rule
    ) -> None:
        self.rule, self.others = rule, others
        self.x, self.y, self.parent = [x], [y], [-1]
        # a step farther than a crown reaches: a branch looks where it may go before it asks
        # how far that is from the foot
        self._ground = _Ground(x, y, allowed, rule.longest + STEP)
        # nodes of its own that a branch does not look at: the last ones, which are near it
        # however straight it runs
        self._behind = math.ceil((rule.free + rule.clear) / STEP)

    def way(self, node: int) -> float:
        """The direction in which a branch comes to one of its nodes."""
        before = self.parent[node]
        return math.atan2(self.y[node] - self.y[before], self.x[node] - self.x[before])

    def _beyond_the_crown(self, x: float, y: float) -> bool:
        """Whether a place is none of this crown: farther than ``longest`` from its foot, or
        with another foot that is not farther by ``clear`` than its own."""
        own = math.hypot(x - self.x[0], y - self.y[0])
        nearest = np.hypot(self.others[:, 0] - x, self.others[:, 1] - y).min(initial=np.inf)
        return bool(own > self.rule.longest or nearest < own + self.rule.clear)

    def _room(
        self,
        at: tuple[float, float],
        to: np.ndarray,
        begin: tuple[float, float],
        seen: np.ndarray,
        pieces: tuple[np.ndarray, np.ndarray],
        own: tuple[np.ndarray, np.ndarray],
    ) -> np.ndarray:
        """How far the places ``to``, (2, n), to which a step from ``at`` can lead lie from
        the nodes that a branch has ``seen``, (2, m). Within ``free`` of the place at which
        the branch began nothing is too near. Below 0 is a place where no branch may stand,
        and one to which the step would cross a piece: one of the ``pieces`` of the crown
        where the step begins or ends within ``free``, and one of the ``own`` of the branch
        anywhere. Pieces are given by the places of their two ends. A step whose two ends lie
        beyond ``free`` crosses no piece of another branch: both are farther from its nodes
        than that takes."""
        room = np.hypot(to[0][:, None] - seen[0], to[1][:, None] - seen[1]).min(axis=1)
        free = np.hypot(to[0] - begin[0], to[1] - begin[1]) <= self.rule.free
        begins_free = math.hypot(at[0] - begin[0], at[1] - begin[1]) <= self.rule.free
        room[free] = np.inf
        if begins_free or free.any():
            room[(begins_free | free) & _crosses(np.array(at), to, *pieces)] = -1.0
        room[_crosses(np.array(at), to, *own)] = -1.0
        may = [self._ground.may(*place) for place in to.T.tolist()]
        return np.where(may, room, -1.0)

    def lay(self, planned: _Planned) -> list[int]:
        """Let a branch run; its nodes, none where it would be shorter than ``shortest``."""
        rule, first = self.rule, len(self.x)
        steps = int(round(min(planned.length, rule.longest) / STEP))
        strays = tissue.hash_u64(planned.name, tissue.STREAMS["crown_way"], np.arange(steps))
        strays = math.radians(rule.wander_deg) * tissue.normal_of(strays)
        bend = math.radians(rule.bend_deg) * _normal(planned.name, _BEND) * STEP / _BENDS_OVER
        places = np.empty((2, first + steps))
        places[:, :first] = self.x, self.y
        pieces = places[:, self.parent[1:]], places[:, 1:first].copy()
        # where its own pieces begin: they end at its nodes
        ways = np.empty((2, steps))
        begin = x, y = self.x[planned.node], self.y[planned.node]
        angle, turn, made = planned.angle, 0.0, 0
        for stray in strays.tolist():
            off, out_x, out_y = 0.0, x - self.x[0], y - self.y[0]
            if math.hypot(out_x, out_y) > _NEAR_THE_FOOT:
                off = math.remainder(math.atan2(out_y, out_x) - angle, 2.0 * math.pi)
            turn = _STRAY_KEPT * turn + stray
            angle += bend + _STRAY_TURNED * turn + rule.outward * off
            turned = angle + _ASIDE
            to = np.array([x + STEP * np.cos(turned), y + STEP * np.sin(turned)])
            seen = places[:, : first + max(made - self._behind, 0)]
            own = ways[:, :made], places[:, first : first + made]
            room = self._room((x, y), to, begin, seen, pieces, own)
            clear = np.flatnonzero(room >= rule.clear)
            way = int(clear[0]) if len(clear) else int(np.argmax(room))
            before = x, y
            x, y, angle = float(to[0, way]), float(to[1, way]), float(turned[way])
            if room[way] < _LEAST_CLEAR * rule.clear or self._beyond_the_crown(x, y):
                break
            ways[:, made], places[:, first + made] = before, (x, y)
            made += 1
        if made * STEP < rule.shortest:
            return []
        nodes = list(range(first, first + made))
        self.x += places[0, first : first + made].tolist()
        self.y += places[1, first : first + made].tolist()
        self.parent += [planned.node, *nodes[:-1]]
        return nodes

    def lumens(self, trunk: list[int], strong: float) -> np.ndarray:
        """The lumen of the piece that ends at every node, and of the foot that of the widest
        that ends there, in capillary lumens. ``strong`` is the strength of the crown."""
        rule, count = self.rule, len(self.x)
        beyond = np.zeros(count)
        for node in range(count - 1, 0, -1):
            beyond[self.parent[node]] += beyond[node] + STEP
        share = np.minimum(1.0, beyond / rule.more_mm) ** rule.more_power
        out = rule.lumen + rule.more * min(_WIDEST_OF_THE_STRONG, strong) * share
        above = max(rule.trunk_lumen - 1.0, 0.0) * min(_WIDEST_TRUNK_OF_THE_STRONG, strong)
        wide = min(rule.trunk_lumen, 1.0) + above
        out[trunk] = np.maximum(out[trunk], wide)
        out = np.minimum(out, rule.widest)
        at_the_foot = [node for node in range(1, count) if self.parent[node] == 0]
        out[0] = out[at_the_foot].max(initial=min(rule.lumen, rule.widest))
        return out


def _trunk_and_arms(
    crown: _Crown, name: np.uint64, strong: float
) -> tuple[list[int], list[_Planned]]:
    """The trunk of a crown, which is laid here, as its nodes, and the arms that the crown is
    to have."""
    rule = crown.rule
    first = _uniform(name, _FIRST_WAY, (0.0, 2.0 * math.pi))
    one_sided = _uniform(name, _IS_ONE_SIDED) < rule.fans
    wide = _uniform(name, _HOW_WIDE, _ONE_SIDE) if one_sided else 2.0 * math.pi
    least, most = rule.arms
    asked = least + math.floor((most - least + 1) * _uniform(name, _HOW_MANY))
    arms = round(asked * min(_MOST_ARMS_OF_THE_STRONG, math.sqrt(strong)))
    arms = max(_FEWEST_ARMS, arms)
    has_trunk = _uniform(name, _HAS_TRUNK) < rule.trunks
    reach = rule.long * min(_LONGEST_OF_THE_STRONG, math.sqrt(strong))
    trunk: list[int] = []
    planned: list[_Planned] = []

    def plan(of: np.uint64, node: int, angle: float, share: float = 1.0) -> None:
        """Plan an arm, of a length of its own times ``share``."""
        length = share * reach * math.exp(rule.spread * _normal(of, _LENGTH))
        planned.append(_Planned(of, node, angle, length))

    if has_trunk:
        length = _uniform(name, _TRUNK_LONG, rule.trunk) * min(_TRUNK_OF_THE_STRONG, strong)
        trunk = crown.lay(_Planned(_named(name, _TRUNK), 0, first, length))
        for number, node in enumerate(trunk[_FIRST_OF_A_TRUNK:-1:_EVERY_OF_A_TRUNK]):
            of = _named(name, _ALONG_THE_TRUNK + number)
            aside = math.radians(_uniform(of, _ANGLE, _ASIDE_OF_A_TRUNK_DEG))
            aside *= _either_side(of, _SIDE)
            plan(of, node, crown.way(node) + aside, _ARM_OF_A_TRUNK)
        for number, aside in enumerate(_ON_FROM_A_TRUNK if trunk else ()):
            of = _named(name, _AT_ITS_END + number)
            aside *= _uniform(of, _ANGLE, _SHARE_OF_THAT)
            plan(of, trunk[-1], crown.way(trunk[-1]) + aside)
    # the arms of the foot: a trunk stands in the place of the first of them, and arms on one
    # side lie on the side away from it
    middle = first + (math.pi if has_trunk and one_sided else 0.0)
    for number in range(1 if has_trunk else 0, arms):
        of = _named(name, _OF_THE_FOOT + number)
        share = (number + _OFF_ITS_PLACE * _normal(of, _PLACE)) / arms
        plan(of, 0, middle + wide * (share - (0.5 if one_sided else 0.0)))
    return trunk, planned


def _forked(crown: _Crown, arms: list[tuple[np.uint64, list[int]]]) -> None:
    """Let the ``arms`` of a crown, each its name and its nodes, fork, and what leaves them
    and what is left of them fork again."""
    rule = crown.rule
    waiting = [(name, nodes, 1) for name, nodes in arms]
    while waiting:
        name, nodes, order = waiting.pop(0)
        if len(nodes) < _FORKS_FROM or order > _MOST_FORKS:
            continue
        if order > 1 and _uniform(name, _FORKS) >= rule.fork_again:
            continue
        at = min(int(len(nodes) * _uniform(name, _FORK_AT, rule.fork)), len(nodes) - 1)
        turn = math.radians(_uniform(name, _FORK_ANGLE, rule.fork_deg))
        turn *= _either_side(name, _FORK_SIDE)
        left = (len(nodes) - at) * STEP
        leaves = _Planned(
            _named(name, _LEAVES),
            nodes[at],
            crown.way(nodes[at]) + turn,
            left * _uniform(name, _FORK_LONG, _AT_A_FORK),
        )
        waiting.append((leaves.name, crown.lay(leaves), order + 1))
        if order == 1:
            waiting.append((_named(name, _GOES_ON), nodes[at:], order + 1))


def _grown(
    name: np.uint64, foot: np.ndarray, others: np.ndarray, allowed: Mask, rule: Rule
) -> tuple[_Crown, np.ndarray]:
    """The crown of one foot, and the lumens of its nodes in capillary lumens."""
    crown = _Crown(float(foot[0]), float(foot[1]), others, allowed, rule)
    strong = math.exp(rule.unequal * _normal(name, _STRENGTH))
    trunk, planned = _trunk_and_arms(crown, name, strong)
    planned.sort(key=lambda arm: -arm.length)
    _forked(crown, [(arm.name, crown.lay(arm)) for arm in planned])
    return crown, crown.lumens(trunk, strong)


def _checked_feet(names: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The places of the feet, (n, 2), or an error for feet that are none."""
    feet = [np.asarray(values, dtype=float) for values in (x, y)]
    shapes = [np.shape(names), *(values.shape for values in feet)]
    flat = len(shapes[0]) == 1 and shapes[0] == shapes[1] == shapes[2]
    if not flat or not all(np.isfinite(values).all() for values in feet):
        raise ValueError(
            "The feet of crowns are given as their names and their places x and y, three flat "
            f"arrays of one length, the places finite; got the shapes {shapes}."
        )
    return np.column_stack(feet)


def _checked_others(others: np.ndarray | None) -> np.ndarray:
    """The places of the feet of which no crown is asked, (m, 2), or an error for what is
    none."""
    if others is None:
        return np.zeros((0, 2))
    held = np.asarray(others, dtype=float)
    if held.ndim != 2 or held.shape[1] != 2 or not np.isfinite(held).all():
        raise ValueError(
            "The other feet, of which no crown is asked, are given as their places (m, 2), "
            f"finite numbers of mm; got an array of the shape {held.shape}."
        )
    return held


def grow(
    names: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    allowed: Mask,
    lumen: float,
    rule: Rule | None = None,
    others: np.ndarray | None = None,
) -> Crowns:
    """Grow the crown of every foot.

    ``names`` are the names of the feet in the tissue, unsigned 64-bit numbers that a hash
    made, no two of them alike, and ``x``, ``y`` their places (mm). ``allowed(x, y)`` says for
    arrays of places whether a branch may stand there, and ``lumen`` is the capillary lumen of
    the eye (mm, a diameter). ``rule`` are the numbers of the pattern, :class:`Rule` with its
    defaults where None is given. ``others`` are the places (m, 2) of feet that are known and
    of which no crown is asked, as those that lie outside the box of a field.

    A crown is right where every foot within twice ``longest`` and ``clear`` of its own is
    among the feet or among the ``others``. It can be a foot alone: where no branch may stand
    about it, and where another foot is as near as ``clear``.
    """
    rule = _DOOR.taken(rule, Rule)
    feet = _checked_feet(names, x, y)
    known = np.vstack([feet, _checked_others(others)])
    if not 0.0 < as_float(lumen) < math.inf:
        raise ValueError(
            f"The capillary lumen of an eye is one finite number above 0 mm; got {lumen!r}."
        )
    near = []
    if len(feet):
        near = cKDTree(known).query_ball_point(feet, rule.apart, return_sorted=True)
    count = len(feet)
    at_the_feet = np.zeros(count)
    # x, y, parent, foot and lumen of every node, crown after crown behind the feet
    beyond: list[tuple[np.ndarray, ...]] = []
    for number, about in enumerate(near):
        beside = known[[other for other in about if other != number]]
        crown, lumens = _grown(names[number], feet[number], beside, allowed, rule)
        at_the_feet[number] = lumens[0]
        before = np.array(crown.parent[1:], dtype=np.int64)
        beyond.append(
            (
                np.array(crown.x[1:]),
                np.array(crown.y[1:]),
                np.where(before > 0, before - 1 + count, number),
                np.full(len(before), number),
                lumens[1:],
            )
        )
        count += len(before)
    some = np.arange(len(feet))
    of_feet = (feet[:, 0], feet[:, 1], np.full(len(feet), -1), some, at_the_feet)
    at_x, at_y, parent, foot, wide = (
        np.concatenate(column) for column in zip(of_feet, *beyond)
    )
    parent, foot = parent.astype(np.int64), foot.astype(np.int64)
    hangs = parent >= 0
    along_x = np.where(hangs, at_x - at_x[parent], 0.0)
    along_y = np.where(hangs, at_y - at_y[parent], 0.0)
    long = np.where(hangs, np.hypot(along_x, along_y), 1.0)
    return Crowns(
        x=at_x,
        y=at_y,
        parent=parent,
        foot=foot,
        lumen=lumen * wide,
        along_x=along_x / long,
        along_y=along_y / long,
    )
