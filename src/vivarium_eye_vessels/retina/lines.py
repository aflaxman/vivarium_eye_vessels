"""A capillary bed in lines: fine vessels that run from the arteries to the veins beside
them.

The lines of such a bed keep the direction of the tissue, lie at an even distance from each
other and stand on the vessels beside them like the barbs of a feather. :func:`lay` makes
one bed in a plane and returns it as a ``beds.Bed``, as the growth of a bed does, so that
whatever reads a grown bed reads this one.

    bed = lay(key, 1, box, length, depth, stands, banks, places, lumen, rule)

The module knows nothing of the retina. It is told the vessels on which the lines stand
(:class:`Banks`: drawn vessels, side trees, the chain of a terminal ring); by functions of
the place how much vessel is asked for, how deep the bed lies, where a line may stand, how
far outside its inner edge a place lies and where a bed below stands; and the numbers of
the pattern (:class:`Rule`). Of the package it imports ``tissue`` and ``beds`` alone.

A bed is made in this order:

1. *Directions.* Between an artery and a vein a line goes from the one to the other, along
   the gradient of dV / (dA + dV), the distances to the nearest wall of each kind. Beside a
   vessel it leaves the wall at a slant towards the tip of that vessel. Beside the inner
   edge of the bed it follows the edge, on some sides more than on others. The directions
   are smoothed by a diffusion in which no cell of a vessel takes part, so that the slants
   on the two sides of a vessel do not cancel, and stray a little from place to place.
2. *Lines.* White noise is filtered, at every place, to the distance and to the direction
   that the lines have there. Where what is left lies above a level is a ridge, and the
   middle of a ridge is a line. Where the ways spread, lines split; where they run together,
   lines end. The filter knows nothing of the vessels: the lines run into them and are cut
   a little outside their walls.
3. *Feet.* A line that was cut at a wall stands on that vessel, at the node of its axis that
   lies ahead of the line.
4. *Ends of lines.* An end in the open goes on to a line that is near and ahead of it, or
   else leaves the plane for the bed below. Where no bed lies below, every end goes on to
   what is near.
5. *Ends of branches.* Where a branch of a vessel ends, a capillary goes on from it to a
   line, or to a vessel of another kind, that is near and ahead of it, unless a line stands
   on that end already.
6. *Ways of the blood.* Lines that are joined to each other and stand on arteries alone, or
   on veins alone, leave the plane for the bed below at some of their nodes; where no bed
   lies below they are tied once to a vessel of the other kind, to the ring or to lines that
   stand on both kinds, by a tie that runs along the lines rather than square to them.
7. *Lumens.* A line is widest where it stands on a vessel and thinner from point to point as
   it goes away from it.

**The same tissue comes out of every box** that holds a place with room to spare. Every
place is a cell of a lattice at absolute coordinates, every random number is a hash of whole
numbers that name such a cell, the noise is filtered on tiles that lie at fixed places, and
the lines stand in the order of the cells. What a place holds follows from the banks within
``sight``, from the directions about it, which the diffusion smooths over ``smooth``, from
the filtered noise within 0.24 mm and from the lines that are joined to those about it, as
far as they run. How much room that is together is measured on fields and is not proven.

**The last digit.** The pattern computes with Fourier transforms, exponentials, logarithms
and arc tangents, whose last digits can differ between numerical libraries and processors. A
ridge that lies at its level to the last digit then has a cell more or less, and a bed that
is laid elsewhere can differ in some lines. On one machine with one set of libraries the
same tissue gives the same bed in every process.

Lengths are mm. The module makes no random generator. A box is that of
:mod:`~vivarium_eye_vessels.retina.tissue`: x0, x1, y0, y1.
"""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy import fft, ndimage
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

from vivarium_eye_vessels.retina import beds, tissue
from vivarium_eye_vessels.retina.tissue import Box

ARTERY, VEIN = 1, 2
Field = Callable[[np.ndarray, np.ndarray], np.ndarray]

# The kind and the role of a line in the files of a network: a capillary of a bed.
_CAPILLARY, _CAPILLARY_OF_A_BED = 3, 7
_NONE = -1

# Numbers that stand in the rule itself: a change of one is a change of the rule.
# Cells of the fine lattice on a side of a tile, and beside it for its filters.
_TILE, _PAD = 160, 48
# The filters lie at these steps of the logarithm of the distance between lines, and a cell
# takes them by a bell of this width on that scale; a filter that no cell of a tile asks for
# by more than the third number is not laid on it.
_SCALE_STEP, _SCALE_WIDTH = 0.2, 0.12
_LEAST_WEIGHT = 1e-4
# mm: the noises of a bed are computed at points this far apart, and linear between.
_NOISE_SIDE = 0.02
# mm: the width of the bell over which the local spread of the filtered noise is taken.
_LOCAL = 0.06
# mm per mm^2: where less is asked of the bed than this, the lines lie as far apart as where
# this is asked, or as far as they may.
_LEAST_ASKED = 1e-3
# mm beyond a wall within which a line leaves it and does not yet run to the other kind.
_LEAVES_WITHIN = 0.03
# By so much of their distance at the inner edge lie the lines closer, at the most, on the
# sides of the edge that they do not follow.
_CLOSER = 0.35
# An end above a bed below goes on where the way to what is ahead of it has at least the
# first number for the cosine to its direction, and one that has to go on from the second; a
# way square to its direction counts for the first as longer by the third number.
_AHEAD, _HARDLY_BEHIND, _ASIDE = 0.2, -0.2, 0.6
# The same for a capillary that goes on from the end of a branch; and a line that stands on
# such an end stands ahead of it from the second number on.
_AHEAD_OF_A_TIP, _MET_AHEAD = 0.5, 0.6
# The share of a step that a diffusion hands from a cell to each neighbour.
_RATE = 0.2
# mm along the lines: how far the way of the blood to a vein and from an artery is looked for.
_WAY_REACH = 0.6
# mm: a node that lies as far from every wall as this lies as far as any.
_FAR_FROM_WALLS = 0.2
# Places for which the nearest walls are asked at one time.
_AT_ONCE = 1 << 18

_MOST_CELLS = 1 << 24  # of the fine lattice of a box
_MOST_DIFFUSION = 10_000  # steps of the diffusion of the directions
_MOST_ROUNDS = 1000  # of easing
_MOST_REACH = 0.5  # mm, of an end or of a tie


# ----------------------------------------------------------------------------------
# the numbers of the pattern, and the vessels on which the lines stand
# ----------------------------------------------------------------------------------
@dataclass(frozen=True)
class Rule:
    """The numbers of the pattern of a bed in lines, with their defaults.

    Lengths are mm, a pair of ``_lengths`` are the wavelengths between which the waves of a
    noise lie, a spread is a standard deviation. ``directions`` and ``ease_rounds`` are
    whole numbers.

    A number with which no bed can be laid, or with which one would take memory or time
    without bound, is refused when the record is made, with a ``ValueError`` that names it
    and whatever kind of number it comes as: what is no finite number, a whole number
    beyond every 64-bit number among it; a number below 0 (``level`` alone may be) or a
    length that is not above 0 where it has to be; a share above 1; a pair that is none or
    falls; a distance between lines of less than two cells or more than 48; one at the inner
    edge outside the two distances of ``between``; a spread of the distance above 1, or one
    of the closeness, of the slant or of the strip before a vessel above 5; a filter so
    narrow that it lets next to nothing through, or wider than anything it can tell apart
    (``distance_sd`` from 0.01 to 5, ``direction_sd_deg`` from 0.1 to 180); directions that
    are not from 1 to 64; a line that keeps so closely to its direction that none of the
    filters answers it; a smoothing of more than 10,000 steps of diffusion; more than 1,000
    rounds of easing; ends or ties that reach farther than 0.5 mm; and lines that leave the
    plane more than once in a cell of their length.
    """

    cell: float = 0.005  # a cell of the lattice on which lines are found
    # --- how far the lines lie from each other
    amount: float = 1.16  # their distance, times the mm per mm^2 that are asked for
    between: tuple[float, float] = (0.024, 0.130)  # the least and the greatest distance
    uneven: float = 0.409  # spread of the logarithm of the distance from place to place
    uneven_lengths: tuple[float, float] = (0.35, 0.80)  # the wavelengths of that
    edge_between: float = 0.13  # the distance at the inner edge, whatever is asked there
    edge_between_mm: float = 0.17  # outside it, over which it goes over to that of the bed
    edge_sides: float = 1.0  # share of 0.35 of it by which they lie closer on bare sides
    distance_sd: float = 0.332  # width of a filter, relative to its distance
    level: float = 0.298  # a ridge begins at this height, in local spreads of the noise
    # --- how closely they keep to the direction of their place
    direction_sd_deg: float = 18.7  # width of a filter about its direction
    directions: int = 16  # filters over half a turn
    steer: float = 4.5  # how closely a line keeps to its direction
    steer_uneven: float = 0.7  # spread of the logarithm of that from place to place
    steer_lengths: tuple[float, float] = (0.50, 1.20)  # the wavelengths of that
    steer_wall: float = 2.04  # so much more closely at a wall, relative
    steer_wall_mm: float = 0.06  # beyond the wall, over which that fades
    steer_edge: float = 5.6  # how closely at the inner edge, within edge_between_mm
    # --- the direction of a place
    sight: float = 0.622  # a vessel farther away says nothing of a direction
    way_lumen: float = 2.22  # capillary lumens: neither does a thinner one
    lean: float = 1.58  # at a wall, the part along the vessel over the part away from it
    lean_mm: float = 0.0788  # beyond the wall, over which that slant fades
    lean_uneven: float = 0.0  # spread of the logarithm of the slant from place to place
    lean_lengths: tuple[float, float] = (0.35, 0.80)  # the wavelengths of that
    lean_vein: float = 1.0  # the slant beside a vein, relative to that beside an artery
    smooth: float = 0.0991  # width of the smoothing of the directions between the vessels
    wander_deg: float = 11.3  # spread by which the directions stray over a long way
    wander_lengths: tuple[float, float] = (0.50, 1.10)  # the wavelengths of that
    wiggle_deg: float = 20.0  # and over a short one
    wiggle_lengths: tuple[float, float] = (0.10, 0.22)  # the wavelengths of that
    edge_mm: float = 0.105  # outside the inner edge, within which lines follow it
    edge_level: float = 0.2  # share of the edge that has such lines
    edge_contrast: float = 0.8  # how sharply its sides are parted
    edge_lengths: tuple[float, float] = (0.35, 0.80)  # the wavelengths of the sides
    around: float = 0.7  # weight of the way round the edge farther out, against 1
    around_mm: float = 0.639  # outside the edge, over which that weight fades
    # --- where a line is cut before a vessel
    beyond_artery: float = 0.0176  # beyond the wall of an artery
    beyond_vein: float = 0.0117  # beyond that of a vein, or of a vessel that is neither
    beyond_lumens: float = 1.0  # but no farther than so many lumens of that vessel
    beyond_uneven: float = 0.588  # spread of the logarithm of that strip
    beyond_lengths: tuple[float, float] = (0.40, 0.90)  # the wavelengths of that
    # --- which lines stay, and where their ends go
    left_out: float = 0.0224  # share of the lines between two junctions that are left out
    left_out_most: float = 0.12  # but none that is longer than this; 0: whatever its length
    shortest: float = 0.03  # lines that are joined and shorter together than this go
    join_mm: float = 0.0542  # an end in the open goes on to a line ahead within this,
    join_share: float = 0.482  # with this chance
    dive_every: float = 0.35  # lines on one kind of vessel leave the plane once in so much
    rung_mm: float = 0.2  # and are tied to others within this where no bed lies below
    rung_aside: float = 2.5  # by so much of its length a tie square to its line counts more
    tip_mm: float = 0.09  # the end of a branch goes on to what lies ahead within this
    tip_aside: float = 2.0  # by so much of its length a way square to the branch counts more
    # --- their course
    ease_rounds: int = 30  # rounds that draw a line towards the middle of its neighbours
    ease: float = 0.2  # share of that way, in a round
    piece: float = 0.0125  # two pieces that are together no longer than this become one
    # --- lumens, depth and waviness
    lumen: float = 1.06  # capillary lumens: a line in the open
    foot: float = 0.0816  # so much more where it stands on a vessel, relative
    foot_mm: float = 0.055  # beyond the wall, over which that fades
    edge_lumen: float = 0.18  # so much more at the inner edge, relative
    edge_lumen_mm: float = 0.20  # outside the edge, over which that fades
    lumen_sd: float = 0.0435  # spread of the logarithm of the lumen from line to line
    lumen_held: tuple[float, float] = (0.75, 1.35)  # that factor is held between these
    sink: float = 0.05  # beyond a wall, from the axis of the vessel to the depth of the bed
    waviness: float = 0.21  # share of the waviness of the tissue that a node takes

    def __post_init__(self) -> None:
        _check_rule(self)


_WHOLE = {"directions": (1, 64), "ease_rounds": (0, _MOST_ROUNDS)}
_ABOVE_0 = (
    "cell",
    "amount",
    "edge_between",
    "edge_between_mm",
    "distance_sd",
    "direction_sd_deg",
    "steer_wall_mm",
    "sight",
    "lean_mm",
    "edge_mm",
    "around_mm",
    "dive_every",
    "piece",
    "lumen",
    "foot_mm",
    "edge_lumen_mm",
    "sink",
)
_SHARES = (
    "edge_level",
    "edge_sides",
    "left_out",
    "join_share",
    "ease",
    "waviness",
    "uneven",
)
_WIDTHS = {"distance_sd": (0.01, 5.0), "direction_sd_deg": (0.1, 180.0)}
_ANY_SIGN = ("level",)
_REACHES = ("join_mm", "rung_mm", "tip_mm")


def _as_float(value: object) -> float:
    """One number of Python or of numpy as a 64-bit number of Python, and infinity for
    what is none: text, a truth value, a whole number beyond every 64-bit number."""
    is_number = isinstance(value, (int, float, np.integer, np.floating))
    if not is_number or isinstance(value, bool):
        return math.inf
    try:
        return float(value)
    except OverflowError:
        return math.inf


def _refused(name: str, what: str, value: object) -> ValueError:
    """The refusal of a number of the pattern: its name, what it is to be and what it is."""
    return ValueError(
        f"Number {name!r} of the rule of a bed in lines is {what}; got {value!r}."
    )


def _check_one(name: str, value: object, default: object) -> None:
    """Refuse one number of the pattern by itself, by its name."""
    if name in _WHOLE:
        least, most = _WHOLE[name]
        whole = isinstance(value, (int, np.integer)) and not isinstance(value, bool)
        if not whole or not least <= value <= most:
            raise _refused(name, f"a whole number from {least} to {most}", value)
        return
    if isinstance(default, tuple):
        listed = isinstance(value, (tuple, list, np.ndarray)) and len(value) == 2
        low, high = (_as_float(one) for one in value) if listed else (math.inf, math.inf)
        if not 0.0 < low <= high < math.inf:
            raise _refused(
                name,
                "two finite numbers above 0, the first not above the second, like "
                f"{default!r}",
                value,
            )
        return
    number = _as_float(value)
    if not -math.inf < number < math.inf:
        raise _refused(name, "one finite number", value)
    if name in _ABOVE_0 and not number > 0.0:
        raise _refused(name, "above 0", value)
    if name not in _ANY_SIGN and number < 0.0:
        raise _refused(name, "0 or more", value)
    if name in _SHARES and number > 1.0:
        raise _refused(name, "from 0 to 1", value)
    if name in _REACHES and number > _MOST_REACH:
        raise _refused(name, f"at most {_MOST_REACH} mm", value)
    if name in _WIDTHS and not _WIDTHS[name][0] <= number <= _WIDTHS[name][1]:
        least, most = _WIDTHS[name]
        raise _refused(name, f"from {least} to {most} as the width of a filter", value)


def _check_rule(rule: Rule) -> None:
    """Refuse, by its name, a number with which no bed can be laid or with which one would
    take memory or time without bound."""
    for entry in dataclasses.fields(rule):
        _check_one(entry.name, getattr(rule, entry.name), entry.default)
    cell, (least, most) = _as_float(rule.cell), (_as_float(one) for one in rule.between)
    if least < 2.0 * cell or most > _PAD * cell:
        raise _refused(
            "between",
            f"two distances of at least 2 and at most {_PAD} cells ('cell', "
            f"{rule.cell!r} mm)",
            rule.between,
        )
    if not least <= _as_float(rule.edge_between) <= most:
        raise _refused(
            "edge_between",
            f"not outside the distances of the bed ('between', {rule.between!r}), mm",
            rule.edge_between,
        )
    if _as_float(rule.smooth) / (2.0 * cell) > math.sqrt(2.0 * _RATE * _MOST_DIFFUSION):
        raise _refused(
            "smooth",
            f"smoothed in at most {_MOST_DIFFUSION} steps of diffusion over the cells of the "
            f"directions, twice as wide as 'cell' ({rule.cell!r} mm)",
            rule.smooth,
        )
    # the filter whose direction is nearest answers a cell by exp(-steer x off), with off
    # this at the most
    off = 1.0 - math.cos(math.pi / rule.directions)
    closest = _as_float(rule.steer) * (1.0 + _as_float(rule.steer_wall))
    for name in ("steer_uneven", "lean_uneven", "beyond_uneven"):
        if _as_float(getattr(rule, name)) > 5.0:
            raise _refused(name, "at most 5", getattr(rule, name))
    if _as_float(rule.dive_every) < cell:
        raise _refused(
            "dive_every", f"at least one cell ('cell', {rule.cell!r} mm)", rule.dive_every
        )
    closest = max(closest * math.exp(2.0 * rule.steer_uneven), _as_float(rule.steer_edge))
    if closest * off > 600.0:
        raise _refused(
            "steer",
            "with 'steer_uneven', 'steer_wall' and 'steer_edge' no closer than a filter of "
            f"the {rule.directions} 'directions' still answers",
            rule.steer,
        )


@dataclass(frozen=True, eq=False)
class Banks:
    """The vessels on which the lines of a bed stand, one entry per node of them, all as
    flat arrays of one length:

    ``x``, ``y``
        The place of the node, mm.
    ``radius``, ``depth``
        The radius of the lumen there and the depth of its axis, mm; the depth is NaN where
        the node has none yet, and what stands on it then has the depth of the bed.
    ``vtype``
        1 for an artery, 2 for a vein, 0 for a vessel that is neither, as a terminal ring:
        lines are cut at it and stand on it, and it says nothing of their directions.
    ``along_x``, ``along_y``
        The unit vector along the vessel towards its tip, 0 and 0 where it has none.
    ``tip``
        Whether a branch ends at the node, from which a capillary goes on to what lies ahead
        of it (truth values). Without it no branch does.
    """

    x: np.ndarray
    y: np.ndarray
    radius: np.ndarray
    depth: np.ndarray
    vtype: np.ndarray
    along_x: np.ndarray
    along_y: np.ndarray
    tip: np.ndarray | None = None

    def __post_init__(self) -> None:
        if self.tip is None:
            object.__setattr__(self, "tip", np.zeros(np.shape(self.x), dtype=bool))
        columns = {
            e.name: np.asarray(getattr(self, e.name)) for e in dataclasses.fields(self)
        }
        if columns["tip"].dtype != np.bool_:
            raise ValueError(
                "Entry 'tip' of the banks of a bed in lines says of every node whether a "
                "branch ends there, an array of truth values; got one of the type "
                f"{columns['tip'].dtype}."
            )
        for name, values in columns.items():
            if name != "tip" and values.dtype.kind not in "fiu":
                raise ValueError(
                    f"Entry '{name}' of the banks of a bed in lines is an array of numbers; "
                    f"got one of the type {values.dtype}."
                )
        shapes = {name: values.shape for name, values in columns.items()}
        if any(len(shape) != 1 for shape in shapes.values()) or len(set(shapes.values())) > 1:
            raise ValueError(
                "The banks of a bed in lines have one entry per node in each of "
                f"{list(shapes)}, flat arrays of one length; got the shapes {shapes}."
            )
        if not np.isin(columns["vtype"], (0, ARTERY, VEIN)).all():
            raise ValueError(
                f"A bank of a bed in lines is an artery ({ARTERY}), a vein ({VEIN}) or "
                f"neither (0); got the types {np.unique(columns['vtype']).tolist()}."
            )
        kinds = {"vtype": np.int64, "tip": np.bool_}
        for name, values in columns.items():
            if name not in ("vtype", "depth") and not np.isfinite(values).all():
                raise ValueError(
                    f"Entry '{name}' of the banks of a bed in lines is a finite number for "
                    "every node; some of those given are not."
                )
            kind = kinds.get(name, np.float64)
            object.__setattr__(self, name, values.astype(kind, copy=False))
        if not (self.radius > 0.0).all():
            raise ValueError(
                "Entry 'radius' of the banks of a bed in lines is a length above 0 mm for "
                f"every node; the least that was given is {self.radius.min()}."
            )

    def taken(self, which: np.ndarray) -> "Banks":
        """The banks that are marked."""
        return Banks(
            **{e.name: getattr(self, e.name)[which] for e in dataclasses.fields(self)}
        )


# ----------------------------------------------------------------------------------
# lattices, noises and walls
# ----------------------------------------------------------------------------------
@dataclass(frozen=True)
class _Lattice:
    """The cells of a lattice at absolute coordinates that cover a box: cell (i, j) has
    its centre at (i + 0.5, j + 0.5) sides, and the first is cell (i0, j0)."""

    side: float
    i0: int
    j0: int
    shape: tuple[int, int]

    def centres(self) -> tuple[np.ndarray, np.ndarray]:
        """x and y of the centres of all cells, each of the shape of the lattice."""
        x = self.side * (np.arange(self.i0, self.i0 + self.shape[0]) + 0.5)
        y = self.side * (np.arange(self.j0, self.j0 + self.shape[1]) + 0.5)
        return np.broadcast_to(x[:, None], self.shape), np.broadcast_to(y[None], self.shape)


def _lattices(box: Box, cell: float) -> tuple[_Lattice, _Lattice]:
    """The lattices of a box: that of the directions, whose cells have two sides ``cell``,
    and that of the lines, whose cells have one. Both cover the box with whole tiles, which
    lie at fixed places. A box that is none is refused, and so is a cell so small that the
    lines would have a lattice of more than 2^24 cells."""
    try:
        numbers = tuple(_as_float(value) for value in box)
    except TypeError:
        numbers = ()
    if len(numbers) != 4 or not all(map(math.isfinite, numbers)):
        numbers = (0.0, -1.0, 0.0, -1.0)
    x0, x1, y0, y1 = numbers
    if not (x0 <= x1 and y0 <= y1):
        raise ValueError(
            "The box of a bed in lines is x0, x1, y0, y1 in mm, four finite numbers with "
            f"x0 <= x1 and y0 <= y1; got {box!r}."
        )
    side, whole = 2.0 * cell, _TILE // 2
    tile = side * whole
    cells = math.inf
    if max(map(abs, numbers)) / tile < 2.0**31:
        low = [math.floor(v / tile) * whole for v in (x0, y0)]
        high = [math.ceil(v / tile) * whole for v in (x1, y1)]
        shape = (max(high[0] - low[0], whole), max(high[1] - low[1], whole))
        cells = 4 * shape[0] * shape[1]
    if cells > _MOST_CELLS:
        raise _refused(
            "cell",
            "so large that the lattice of a box has at most 2^24 cells, in whole tiles of "
            f"{_TILE} cells a side, and that of the box {box!r} has more",
            cell,
        )
    coarse = _Lattice(side, low[0], low[1], shape)
    return coarse, _Lattice(cell, 2 * low[0], 2 * low[1], (2 * shape[0], 2 * shape[1]))


def _noise(
    key: np.uint64, stream: str, lengths: tuple[float, float], x: np.ndarray, y: np.ndarray
) -> np.ndarray:
    """A smooth noise of unit variance of the tissue, held within two of its spreads."""
    waves = tissue.waves(key, tissue.STREAMS[stream], lengths, component=0)
    places = np.stack([np.ravel(x), np.ravel(y)], axis=-1)
    return np.clip(tissue.noise(places, waves), -2.0, 2.0).reshape(np.shape(x))


def _noise_over(
    key: np.uint64, stream: str, lengths: tuple[float, float], grid: _Lattice
) -> np.ndarray:
    """The noise of :func:`_noise` in the cells of a lattice: computed at the points of a
    lattice of ``_NOISE_SIDE`` at absolute coordinates and linear between them."""
    parts = []
    for first, count in zip((grid.i0, grid.j0), grid.shape):
        at = grid.side * (first + np.arange(count) + 0.5) / _NOISE_SIDE
        low = np.floor(at).astype(np.int64)
        parts.append((low - low[0], at - low, low[0]))
    (i, s, i0), (j, t, j0) = parts
    x = _NOISE_SIDE * (i0 + np.arange(int(i[-1]) + 2))
    y = _NOISE_SIDE * (j0 + np.arange(int(j[-1]) + 2))
    points = _noise(key, stream, lengths, *np.meshgrid(x, y, indexing="ij"))
    rows = (1.0 - s[:, None]) * points[i] + s[:, None] * points[i + 1]
    return (1.0 - t[None]) * rows[:, j] + t[None] * rows[:, j + 1]


class _Walls:
    """The walls of the marked ones of a set of banks: how far places lie beyond them."""

    def __init__(self, banks: Banks, which: np.ndarray) -> None:
        self.ids = np.flatnonzero(which)
        self.radius = banks.radius[self.ids]
        places = np.column_stack([banks.x[self.ids], banks.y[self.ids]])
        self.tree = cKDTree(places) if len(places) else None
        self.widest = float(self.radius.max()) if len(places) else 0.0

    def nearest(
        self, x: np.ndarray, y: np.ndarray, within: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """How far places lie beyond the nearest wall (0 inside a lumen, ``within`` where
        no wall lies nearer than that) and the bank that has it (-1 for none).

        The three banks whose axes lie nearest to a place are asked. A place beside a wide
        vessel that has three nodes of finer ones nearer to it than the axis of that vessel
        is so told of the finer ones alone.
        """
        shape = np.shape(x)
        beyond = np.full(shape, within, dtype=np.float64).ravel()
        bank = np.full(shape, _NONE, dtype=np.int64).ravel()
        if self.tree is not None:
            at_x, at_y = np.ravel(x), np.ravel(y)
            for start in range(0, len(beyond), _AT_ONCE):
                some = slice(start, start + _AT_ONCE)
                beyond[some], bank[some] = self._of_places(
                    np.stack([at_x[some], at_y[some]], axis=-1), within
                )
        return beyond.reshape(shape), bank.reshape(shape)

    def _of_places(self, at: np.ndarray, within: float) -> tuple[np.ndarray, np.ndarray]:
        """:meth:`nearest` for places (n, 2)."""
        distance, near = self.tree.query(
            at, k=3, distance_upper_bound=within + self.widest, workers=1
        )
        there = np.isfinite(distance)
        beyond = np.where(there, distance, np.inf) - np.where(
            there, self.radius[np.minimum(near, len(self.radius) - 1)], 0.0
        )
        first = np.argmin(beyond, axis=1)
        row = np.arange(len(at))
        least = beyond[row, first]
        found = least < within
        bank = self.ids[np.minimum(near[row, first], len(self.ids) - 1)]
        return np.where(found, np.maximum(least, 0.0), within), np.where(found, bank, _NONE)


# ----------------------------------------------------------------------------------
# the directions of the lines
# ----------------------------------------------------------------------------------
def _diffusion_steps(sigma: float) -> int:
    """How many steps of the diffusion smooth over ``sigma`` cells."""
    return max(int(round(sigma**2 / (2.0 * _RATE))), 0)


def _diffused(way: np.ndarray, wall: np.ndarray, steps: int) -> np.ndarray:
    """A complex field smoothed by a diffusion in which the cells of ``wall`` take no
    part, and which has 0 there."""
    free = (~wall).astype(np.float64)
    down, right = _RATE * free[1:] * free[:-1], _RATE * free[:, 1:] * free[:, :-1]
    parts = [way.real * free, way.imag * free]
    for _ in range(steps):
        for part in parts:
            over, across = down * np.diff(part, axis=0), right * np.diff(part, axis=1)
            part[:-1] += over
            part[1:] -= over
            part[:, :-1] += across
            part[:, 1:] -= across
    return parts[0] + 1j * parts[1]


def _from_artery_to_vein(
    guides: Banks, x: np.ndarray, y: np.ndarray, sight: float
) -> tuple[np.ndarray, np.ndarray]:
    """The unit vector from the arteries towards the veins at the cells of a lattice: along
    the gradient of dV / (dA + dV), 0 and 0 where that has none."""
    to_artery, _ = _Walls(guides, guides.vtype == ARTERY).nearest(x, y, sight)
    to_vein, _ = _Walls(guides, guides.vtype == VEIN).nearest(x, y, sight)
    level = (to_vein + 1e-6) / (to_artery + to_vein + 2e-6)
    grad_x, grad_y = np.gradient(ndimage.gaussian_filter(level, 0.75, truncate=4.0))
    size = np.hypot(grad_x, grad_y)
    has = size > 1e-9
    size = np.maximum(size, 1e-9)
    return np.where(has, grad_x / size, 0.0), np.where(has, grad_y / size, 0.0)


def _between_the_vessels(
    key: np.uint64, guides: Banks, x: np.ndarray, y: np.ndarray, rule: Rule
) -> tuple[np.ndarray, np.ndarray]:
    """The direction of the lines between the vessels, as exp(2 i angle) in the cells of a
    lattice and 0 where there is none, and which of the cells lie in a vessel.

    Within ``_LEAVES_WITHIN`` of a wall the way away from it goes over to the way between
    an artery and a vein, taken in the sense that leads away from the wall. To it comes the
    part along the vessel, towards its tip, that the slant of the rule gives.
    """
    if not len(guides.x):
        return np.zeros(x.shape, dtype=np.complex128), np.zeros(x.shape, dtype=bool)
    grad_x, grad_y = _from_artery_to_vein(guides, x, y, rule.sight)
    beyond, bank = _Walls(guides, guides.vtype > 0).nearest(x, y, rule.sight)
    near = bank >= 0
    at = np.maximum(bank, 0)
    out_x = np.where(near, x - guides.x[at], 0.0)
    out_y = np.where(near, y - guides.y[at], 0.0)
    tip_x, tip_y = guides.along_x[at], guides.along_y[at]
    # beside a vessel square to it, beyond its tip straight away from the tip
    on = out_x * tip_x + out_y * tip_y
    square_x, square_y = out_x - on * tip_x, out_y - on * tip_y
    beside = np.hypot(square_x, square_y) > np.abs(on)
    away_x, away_y = np.where(beside, square_x, out_x), np.where(beside, square_y, out_y)
    size = np.maximum(np.hypot(away_x, away_y), 1e-9)
    away_x, away_y = away_x / size, away_y / size

    farther = np.where(near, np.clip(beyond / _LEAVES_WITHIN, 0.0, 1.0), 1.0)
    sense = np.where(grad_x * out_x + grad_y * out_y < 0.0, -1.0, 1.0)
    way_x = (1.0 - farther) * away_x + farther * sense * grad_x
    way_y = (1.0 - farther) * away_y + farther * sense * grad_y
    size = np.maximum(np.hypot(way_x, way_y), 1e-9)
    lean = np.where(near, rule.lean * np.exp(-beyond / rule.lean_mm), 0.0)
    lean = np.where(guides.vtype[at] == VEIN, rule.lean_vein * lean, lean)
    if rule.lean_uneven > 0.0:
        wave = _noise(key, "line_lean", rule.lean_lengths, x, y)
        lean = lean * np.exp(rule.lean_uneven * wave)
    way_x, way_y = way_x / size + lean * tip_x, way_y / size + lean * tip_y
    has = np.hypot(way_x, way_y) > 1e-9
    way = np.where(has, np.exp(2j * np.arctan2(way_y, way_x)), 0.0)
    return way, near & (beyond <= 0.0)


def _side_of_the_edge(key: np.uint64, x: np.ndarray, y: np.ndarray, rule: Rule) -> np.ndarray:
    """How much the lines follow the inner edge on the side of it on which places lie, from
    0 to 1. A side is a stretch of directions about the origin of the coordinates."""
    turn = np.arctan2(y, x)
    wave = _noise(
        key, "line_edge", rule.edge_lengths, 0.45 * np.cos(turn), 0.45 * np.sin(turn)
    )
    return np.clip(rule.edge_level + rule.edge_contrast * wave, 0.0, 1.0)


def _drawn_round_the_edge(
    key: np.uint64,
    way: np.ndarray,
    outside: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    rule: Rule,
) -> np.ndarray:
    """The directions ``way`` with those that follow the inner edge of the bed: within
    ``edge_mm`` of it on the sides that have such lines (:func:`_side_of_the_edge`), and
    farther out with the weight ``around``."""
    edge_x, edge_y = np.gradient(outside)
    round_it = np.exp(2j * (np.arctan2(edge_y, edge_x) + math.pi / 2))
    side = _side_of_the_edge(key, x, y, rule)
    share = np.exp(-((np.maximum(outside, 0.0) / rule.edge_mm) ** 2)) * side
    way = (1.0 - share) * way + 2.0 * share * round_it
    if rule.around > 0.0:
        far = np.exp(-((np.maximum(outside, 0.0) / rule.around_mm) ** 2))
        way = way + rule.around * far * round_it
    return way


def _directions(
    key: np.uint64, guides: Banks, grid: _Lattice, outside: Field | None, rule: Rule
) -> np.ndarray:
    """The direction of the lines in the cells of the coarse lattice, as exp(2 i angle)
    smoothed between the vessels, 0 where there is none. ``guides`` are the banks that say
    something of a direction."""
    x, y = grid.centres()
    way, wall = _between_the_vessels(key, guides, x, y, rule)
    if outside is not None:
        beyond_edge = outside(x, y)
        way = _drawn_round_the_edge(key, way, beyond_edge, x, y, rule)
        wall = wall | (beyond_edge < 0.0)
    way = _diffused(way, wall, _diffusion_steps(rule.smooth / grid.side))
    size = np.abs(way)
    return np.where(size > 1e-9, way / np.maximum(size, 1e-9), 0.0)


def _on_the_fine(way: np.ndarray, coarse: _Lattice, fine: _Lattice) -> np.ndarray:
    """The angle of a field of directions at the centres of the lattice of half the side."""
    i = 0.5 * (np.arange(fine.i0, fine.i0 + fine.shape[0]) + 0.5) - 0.5 - coarse.i0
    j = 0.5 * (np.arange(fine.j0, fine.j0 + fine.shape[1]) + 0.5) - 0.5 - coarse.j0
    at = np.meshgrid(i, j, indexing="ij")
    real = ndimage.map_coordinates(way.real, at, order=1, mode="nearest")
    imaginary = ndimage.map_coordinates(way.imag, at, order=1, mode="nearest")
    return 0.5 * np.arctan2(imaginary, real)


def _angles(
    key: np.uint64,
    guides: Banks,
    coarse: _Lattice,
    fine: _Lattice,
    outside: Field | None,
    rule: Rule,
) -> np.ndarray:
    """The angle of the lines in the cells of the fine lattice (radians, from +x towards
    +y), with what they stray over a long way and over a short one."""
    angle = _on_the_fine(_directions(key, guides, coarse, outside, rule), coarse, fine)
    angle = angle + math.radians(rule.wander_deg) * _noise_over(
        key, "line_wander", rule.wander_lengths, fine
    )
    return angle + math.radians(rule.wiggle_deg) * _noise_over(
        key, "line_wiggle", rule.wiggle_lengths, fine
    )


# ----------------------------------------------------------------------------------
# the lines: how far apart, how closely they keep to their directions, and the ridges
# ----------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class _Edge:
    """The inner edge of a bed in the cells of the fine lattice."""

    # mm outside the edge, below 0 inside it
    outside: np.ndarray
    # the share of what holds at the edge, 1 there and fading over edge_between_mm
    share: np.ndarray


def _edge_of(outside: Field | None, grid: _Lattice, rule: Rule) -> _Edge | None:
    """The inner edge in the cells of a lattice, None for a bed that has none there."""
    if outside is None:
        return None
    beyond = outside(*grid.centres())
    share = np.exp(-((np.maximum(beyond, 0.0) / rule.edge_between_mm) ** 2))
    return _Edge(beyond, share)


def _distances(
    key: np.uint64, grid: _Lattice, length: Field, edge: _Edge | None, rule: Rule
) -> np.ndarray:
    """How far the lines lie from each other in the cells of a lattice (mm): ``amount`` over
    the length that is asked for, uneven from place to place, held within ``between``, and
    at the inner edge ``edge_between``, uneven by half as much. On the sides of the edge that
    the lines do not follow they lie closer there, by ``edge_sides`` of 0.35 of that."""
    x, y = grid.centres()
    asked = np.maximum(length(x, y), _LEAST_ASKED)
    patch = _noise_over(key, "line_patch", rule.uneven_lengths, grid)
    between = rule.amount / asked * np.exp(rule.uneven * patch)
    at_the_edge = rule.edge_between * np.exp(0.5 * rule.uneven * patch)
    share = np.zeros(grid.shape)
    if edge is not None:
        share = edge.share
        if rule.edge_sides > 0.0:
            side = _side_of_the_edge(key, x, y, rule)
            at_the_edge = at_the_edge * (1.0 - _CLOSER * rule.edge_sides * (1.0 - side))
    return np.clip(between, *rule.between) ** (1.0 - share) * at_the_edge**share


def _steering(
    key: np.uint64, grid: _Lattice, beyond: np.ndarray, edge: _Edge | None, rule: Rule
) -> np.ndarray:
    """How closely the lines keep to their directions in the cells of a lattice. ``beyond``
    is how far the cells lie beyond the nearest wall."""
    patch = _noise_over(key, "line_steer", rule.steer_lengths, grid)
    steer = rule.steer * np.exp(rule.steer_uneven * patch)
    steer = steer * (1.0 + rule.steer_wall * np.exp(-beyond / rule.steer_wall_mm))
    share = np.zeros(grid.shape) if edge is None else edge.share
    return (1.0 - share) * steer + rule.steer_edge * share


def _filters(rule: Rule, scales: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The filters of a tile in the plane of its frequencies: by the distance of the lines
    (one per entry of ``scales``, mm) and by their direction."""
    n = _TILE + 2 * _PAD
    f_x, f_y = np.meshgrid(np.fft.fftfreq(n), np.fft.rfftfreq(n), indexing="ij")
    per_cell = np.hypot(f_x, f_y)
    per_cell[0, 0] = 1.0
    angle = np.arctan2(f_y, f_x)
    radial = []
    for between in scales:
        one = np.exp(
            -(np.log(per_cell * between / rule.cell) ** 2) / (2 * rule.distance_sd**2)
        )
        one[0, 0] = 0.0
        radial.append(one)
    turned = []
    for k in range(rule.directions):
        across = math.pi * k / rule.directions + math.pi / 2
        off = 0.5 * np.angle(np.exp(2j * (angle - across)))
        turned.append(np.exp(-(off**2) / (2 * math.radians(rule.direction_sd_deg) ** 2)))
    return np.array(radial), np.array(turned)


def _filtered(
    key: np.uint64,
    grid: _Lattice,
    angle: np.ndarray,
    between: np.ndarray,
    steer: np.ndarray,
    rule: Rule,
) -> np.ndarray:
    """The white noise of the tissue filtered to the distance and to the direction of every
    cell of the fine lattice, whose bounds are whole multiples of a tile."""
    low, high = (math.log(v) for v in rule.between)
    steps = np.arange(
        math.floor(low / _SCALE_STEP), math.ceil(high / _SCALE_STEP) + 1, dtype=float
    )
    radial, turned = _filters(rule, np.exp(_SCALE_STEP * steps))
    ways = math.pi * np.arange(rule.directions) / rule.directions
    white = tissue.hash_normal(
        key,
        tissue.STREAMS["line_noise"],
        np.arange(grid.i0 - _PAD, grid.i0 + grid.shape[0] + _PAD)[:, None],
        np.arange(grid.j0 - _PAD, grid.j0 + grid.shape[1] + _PAD)[None],
    )
    height = np.zeros(grid.shape)
    n = _TILE + 2 * _PAD
    core = slice(_PAD, _PAD + _TILE)
    for i in range(0, grid.shape[0], _TILE):
        for j in range(0, grid.shape[1], _TILE):
            here = (slice(i, i + _TILE), slice(j, j + _TILE))
            of_scale = np.exp(
                -((_SCALE_STEP * steps[:, None, None] - np.log(between[here])[None]) ** 2)
                / (2 * _SCALE_WIDTH**2)
            )
            of_scale /= of_scale.sum(axis=0)
            of_way = np.exp(
                steer[here][None]
                * (np.cos(2 * (angle[here][None] - ways[:, None, None])) - 1)
            )
            of_way /= of_way.sum(axis=0)
            spectrum = fft.rfft2(white[i : i + n, j : j + n])
            for s in np.flatnonzero(of_scale.max(axis=(1, 2)) > _LEAST_WEIGHT):
                banded = spectrum * radial[s]
                answer = np.zeros((_TILE, _TILE))
                for k in np.flatnonzero(of_way.max(axis=(1, 2)) > _LEAST_WEIGHT):
                    answer += of_way[k] * fft.irfft2(banded * turned[k], (n, n))[core, core]
                height[here] += of_scale[s] * answer
    return height


def _heights(
    key: np.uint64,
    grid: _Lattice,
    angle: np.ndarray,
    between: np.ndarray,
    steer: np.ndarray,
    rule: Rule,
) -> np.ndarray:
    """The height of the filtered noise in its local spread, in the cells of the fine
    lattice."""
    height = _filtered(key, grid, angle, between, steer, rule)
    return height / np.sqrt(
        ndimage.gaussian_filter(height**2, _LOCAL / rule.cell, truncate=4.0) + 1e-18
    )


def _widest_strip(rule: Rule) -> float:
    """How far beyond a wall a line is cut before a vessel at the most, mm."""
    return max(rule.beyond_artery, rule.beyond_vein) * math.exp(2.0 * rule.beyond_uneven)


def _open(
    key: np.uint64,
    grid: _Lattice,
    banks: Banks,
    beyond: np.ndarray,
    bank: np.ndarray,
    rule: Rule,
) -> np.ndarray:
    """The cells of a lattice in which a line may run on: those that lie farther beyond the
    nearest wall than the strip in which lines are cut before a vessel. ``beyond`` and
    ``bank`` are the answer of :meth:`_Walls.nearest` for the cells."""
    if not len(banks.x):
        return np.ones(grid.shape, dtype=bool)
    at = np.maximum(bank, 0)
    strip = np.where(banks.vtype[at] == ARTERY, rule.beyond_artery, rule.beyond_vein)
    strip = np.minimum(strip, 2.0 * rule.beyond_lumens * banks.radius[at])
    if rule.beyond_uneven > 0.0:
        wave = _noise_over(key, "line_beyond", rule.beyond_lengths, grid)
        strip = np.where(bank >= 0, strip * np.exp(rule.beyond_uneven * wave), strip)
    return (bank < 0) | (beyond > strip)


# ----------------------------------------------------------------------------------
# the lines as a graph
# ----------------------------------------------------------------------------------
@dataclass
class _Lines:
    """The lines while a bed is made of them, as a graph: the places of its nodes, its
    pieces from ``a`` to ``b``, and for every node the bank on which it stands (-1 for
    none)."""

    x: np.ndarray
    y: np.ndarray
    a: np.ndarray
    b: np.ndarray
    foot: np.ndarray

    def pieces_at(self) -> np.ndarray:
        """How many pieces stand on every node."""
        return np.bincount(np.r_[self.a, self.b], minlength=len(self.x))

    def lengths(self) -> np.ndarray:
        """The length of every piece."""
        return np.hypot(self.x[self.a] - self.x[self.b], self.y[self.a] - self.y[self.b])

    def neighbour(self, nodes: np.ndarray) -> np.ndarray:
        """The node at the other end of the one piece of every end among ``nodes``, -1 for a
        node without a piece."""
        other = np.full(len(self.x), _NONE, dtype=np.int64)
        other[self.a] = self.b
        other[self.b] = self.a
        return other[nodes]

    def keep(self, nodes: np.ndarray) -> None:
        """Keep the nodes that are marked and the pieces between them."""
        number = np.cumsum(nodes) - 1
        stay = nodes[self.a] & nodes[self.b]
        self.a, self.b = number[self.a[stay]], number[self.b[stay]]
        self.x, self.y, self.foot = self.x[nodes], self.y[nodes], self.foot[nodes]

    def add(self, a: np.ndarray, b: np.ndarray) -> None:
        """Add pieces between nodes that are there."""
        self.a, self.b = np.r_[self.a, a], np.r_[self.b, b]


def _joined_parts(lines: _Lines) -> tuple[int, np.ndarray]:
    """The parts of the lines that are joined within themselves and to no other: how many,
    and the part of every node."""
    count = len(lines.x)
    if not count:
        return 0, np.zeros(0, dtype=np.int64)
    graph = coo_matrix((np.ones(len(lines.a)), (lines.a, lines.b)), shape=(count, count))
    parts, part = connected_components(graph, directed=False)
    return int(parts), part


def _traced(line: np.ndarray, open_: np.ndarray, bank: np.ndarray, grid: _Lattice) -> _Lines:
    """The lines as a graph of the cells that they run through, cut at what is not open.

    A cell from which a line runs on into a cell that is closed stands on the bank of that
    cell; of two such cells the bank that is the later one in the order of the banks
    counts. Two cells that touch at a corner are joined where no third joins them.
    """
    inside = line & open_
    number = np.full(line.shape, _NONE, dtype=np.int64)
    number[inside] = np.arange(int(inside.sum()))
    foot = np.full(int(inside.sum()), _NONE, dtype=np.int64)
    first, second = [], []
    n, m = line.shape
    for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)):
        one = (slice(0, n - di), slice(max(-dj, 0), m - max(dj, 0)))
        two = (slice(di, n), slice(max(dj, 0), m - max(-dj, 0)))
        touch = line[one] & line[two]
        if di and dj:
            touch = touch & ~line[one[0], two[1]] & ~line[two[0], one[1]]
        a, b = number[one][touch], number[two][touch]
        both = (a >= 0) & (b >= 0)
        first.append(a[both])
        second.append(b[both])
        for mine, other, its_bank in ((a, b, bank[two][touch]), (b, a, bank[one][touch])):
            cut = (mine >= 0) & (other < 0) & (its_bank >= 0)
            np.maximum.at(foot, mine[cut], its_bank[cut])
    i, j = np.nonzero(inside)
    return _Lines(
        x=grid.side * (i + grid.i0 + 0.5),
        y=grid.side * (j + grid.j0 + 0.5),
        a=np.concatenate(first),
        b=np.concatenate(second),
        foot=foot,
    )


def _without_the_short(lines: _Lines, shortest: float) -> None:
    """Take the lines that are joined to each other and shorter together than ``shortest``,
    those that stand on a vessel among them."""
    parts, part = _joined_parts(lines)
    of_part = np.bincount(part[lines.a], weights=lines.lengths(), minlength=parts)
    lines.keep(of_part[part] >= shortest)


def _without_the_left_out(lines: _Lines, key: np.uint64, share: float, longest: float) -> int:
    """Leave out a share of the lines between two junctions or feet, by a hash of the least
    name of their pieces, but none that is longer than ``longest`` mm (0: whatever its
    length); how many went. A junction at which another line ends stays."""
    if share <= 0.0 or not len(lines.a):
        return 0
    strand, strands, _, _, _ = beds.chains(len(lines.x), lines.a, lines.b, lines.foot >= 0)
    middle_x = 0.5 * (lines.x[lines.a] + lines.x[lines.b])
    middle_y = 0.5 * (lines.y[lines.a] + lines.y[lines.b])
    stream = tissue.STREAMS["line_left_out"]
    name = tissue.hash_u64(key, stream, *tissue.cell_names(middle_x, middle_y))
    least = np.full(strands, np.iinfo(np.uint64).max, dtype=np.uint64)
    np.minimum.at(least, strand, name)
    goes = tissue.hash01(least, stream, np.int64(1)) < share
    if longest > 0.0:
        goes &= np.bincount(strand, weights=lines.lengths(), minlength=strands) <= longest
    stay = ~goes[strand]
    lines.a, lines.b = lines.a[stay], lines.b[stay]
    lines.keep(lines.pieces_at() > 0)
    return int(goes.sum())


def _eased(lines: _Lines, rounds: int, share: float) -> None:
    """Draw every node with two pieces or more towards the middle of its neighbours, a few
    times and by a share of the way. Ends stay where they are."""
    count = len(lines.x)
    if not len(lines.a):
        return
    degree = lines.pieces_at()
    beside = coo_matrix(
        (
            np.ones(2 * len(lines.a)),
            (np.r_[lines.a, lines.b], np.r_[lines.b, lines.a]),
        ),
        shape=(count, count),
    ).tocsr()
    middle = diags(1.0 / np.maximum(degree, 1)) @ beside
    pull = np.where(degree > 1, share, 0.0)
    for _ in range(rounds):
        lines.x = lines.x + pull * (middle @ lines.x - lines.x)
        lines.y = lines.y + pull * (middle @ lines.y - lines.y)


def _thinned(lines: _Lines, key: np.uint64, piece: float) -> None:
    """Take nodes between two pieces out of the lines until no two pieces that follow each
    other are together as short as ``piece``.

    In every pass a node goes whose rank, a hash of its 1 um cell, is smaller than those of
    the neighbours that may go as well, so that the same nodes go in every box.
    """
    rank = tissue.hash01(
        key, tissue.STREAMS["line_rank"], *tissue.cell_names(lines.x, lines.y)
    )
    while True:
        count = len(lines.x)
        degree = lines.pieces_at()
        node, other = np.r_[lines.a, lines.b], np.r_[lines.b, lines.a]
        order = np.argsort(node, kind="stable")
        node, other = node[order], other[order]
        through = np.flatnonzero((degree == 2) & (lines.foot < 0))
        first = np.searchsorted(node, through)
        one, two = other[first], other[first + 1]
        long = np.hypot(lines.x[one] - lines.x[through], lines.y[one] - lines.y[through])
        long += np.hypot(lines.x[two] - lines.x[through], lines.y[two] - lines.y[through])
        may = (long <= piece) & (one != two)
        waits = np.full(count, 2.0)
        waits[through[may]] = rank[through[may]]
        goes = may & (rank[through] < waits[one]) & (rank[through] < waits[two])
        if not goes.any():
            return
        stays = np.ones(count, dtype=bool)
        stays[through[goes]] = False
        left = stays[lines.a] & stays[lines.b]
        lines.a, lines.b = lines.a[left], lines.b[left]
        lines.add(one[goes], two[goes])
        rank = rank[stays]
        lines.keep(stays)


def _headings(lines: _Lines, nodes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The unit vector in which a line runs on at every end among ``nodes``, 0 and 0 for a
    node without a piece."""
    before = lines.neighbour(nodes)
    has = before >= 0
    head_x = np.where(has, lines.x[nodes] - lines.x[np.maximum(before, 0)], 0.0)
    head_y = np.where(has, lines.y[nodes] - lines.y[np.maximum(before, 0)], 0.0)
    size = np.maximum(np.hypot(head_x, head_y), 1e-9)
    return head_x / size, head_y / size


def _ends_go_on(lines: _Lines, key: np.uint64, below: np.ndarray, rule: Rule) -> int:
    """Let ends in the open go on to a line that is near and ahead of them; how many did.

    ``below`` says of every node whether a bed lies below it. An end above such a bed goes
    on with the chance ``join_share`` to a line within ``join_mm``. Where no bed lies below
    every end goes on, to a line within ``rung_mm`` where that is farther, and also to one
    that lies a little behind it (not where ``rung_mm`` is 0). Of the nodes of other lines
    the nearest is taken, where a way aside counts as longer: one square to the direction of
    the end by 0.6 of its length, or by ``rung_aside`` where no bed lies below.
    """
    ends = np.flatnonzero((lines.pieces_at() == 1) & (lines.foot < 0))
    if rule.join_mm <= 0.0 or not len(ends):
        return 0
    must = ~below[ends] if rule.rung_mm > 0.0 else np.zeros(len(ends), dtype=bool)
    head_x, head_y = _headings(lines, ends)
    strand, _, _, _, _ = beds.chains(len(lines.x), lines.a, lines.b)
    of_node = np.full(len(lines.x), _NONE, dtype=np.int64)
    of_node[lines.a] = strand
    of_node[lines.b] = strand
    places = np.column_stack([lines.x, lines.y])
    near = cKDTree(places).query_ball_point(
        places[ends], np.where(must, max(rule.rung_mm, rule.join_mm), rule.join_mm)
    )
    chance = tissue.hash01(
        key,
        tissue.STREAMS["line_join"],
        *tissue.cell_names(lines.x[ends], lines.y[ends]),
    )
    from_end, to_node = [], []
    for k, (end, found) in enumerate(zip(ends.tolist(), near)):
        if chance[k] >= rule.join_share and not must[k]:
            continue
        found = np.array(sorted(found), dtype=np.int64)
        found = found[of_node[found] != of_node[end]]
        if not len(found):
            continue
        to_x, to_y = lines.x[found] - lines.x[end], lines.y[found] - lines.y[end]
        far = np.hypot(to_x, to_y)
        ahead = (to_x * head_x[k] + to_y * head_y[k]) / np.maximum(far, 1e-9)
        least = _HARDLY_BEHIND if must[k] else _AHEAD
        aside = rule.rung_aside if must[k] else _ASIDE
        cost = np.where(ahead >= least, far * (1.0 + aside * (1.0 - ahead)), np.inf)
        best = int(np.argmin(cost))
        if np.isfinite(cost[best]):
            from_end.append(end)
            to_node.append(int(found[best]))
    lines.add(np.array(from_end, dtype=np.int64), np.array(to_node, dtype=np.int64))
    # two ends that went on to each other are one piece
    low, high = np.minimum(lines.a, lines.b), np.maximum(lines.a, lines.b)
    _, once = np.unique(low * len(lines.x) + high, return_index=True)
    once = np.sort(once)
    lines.a, lines.b = lines.a[once], lines.b[once]
    return len(from_end)


def _found_lines(
    key: np.uint64,
    coarse: _Lattice,
    fine: _Lattice,
    length: Field,
    stands: Field,
    banks: Banks,
    walls: _Walls,
    guides: Banks,
    outside: Field | None,
    rule: Rule,
) -> _Lines:
    """The lines of a bed as they are found on its lattice, cut before the vessels:
    directions, distances, filtered noise, ridges and their middles."""
    angle = _angles(key, guides, coarse, fine, outside, rule)
    edge = _edge_of(outside, fine, rule)
    between = _distances(key, fine, length, edge, rule)
    near = 4 * rule.steer_wall_mm
    beyond, bank = walls.nearest(*fine.centres(), max(near, _widest_strip(rule)))
    steer = _steering(key, fine, np.minimum(beyond, near), edge, rule)
    height = _heights(key, fine, angle, between, steer, rule)
    allowed = stands(*fine.centres())
    if edge is not None:
        allowed = allowed & (edge.outside > 0.0)
    line = skeletonize((height > rule.level) & allowed)
    open_ = _open(key, fine, banks, beyond, bank, rule)
    return _traced(line, open_, np.where(open_, _NONE, bank), fine)


# ----------------------------------------------------------------------------------
# where the lines stand, and how the blood gets through them
# ----------------------------------------------------------------------------------
def _feet(lines: _Lines, banks: Banks) -> tuple[np.ndarray, np.ndarray]:
    """The nodes that stand on a vessel, and for each the bank on whose axis the line goes
    on in its own direction: of the banks of that kind of vessel that lie about as near as
    the nearest, the one that lies least aside of the line and ahead of it."""
    feet = np.flatnonzero(lines.foot >= 0)
    chosen = lines.foot[feet].copy()
    kinds = banks.vtype[chosen]
    head_x, head_y = _headings(lines, feet)
    for vtype in np.unique(kinds).tolist():
        mine, ids = np.flatnonzero(kinds == vtype), np.flatnonzero(banks.vtype == vtype)
        tree = cKDTree(np.column_stack([banks.x[ids], banks.y[ids]]))
        at = np.column_stack([lines.x[feet[mine]], lines.y[feet[mine]]])
        nearest, _ = tree.query(at)
        for k, found in zip(mine.tolist(), tree.query_ball_point(at, 2.5 * nearest + 0.004)):
            found = ids[np.array(sorted(found), dtype=np.int64)]
            to_x = banks.x[found] - lines.x[feet[k]]
            to_y = banks.y[found] - lines.y[feet[k]]
            on = to_x * head_x[k] + to_y * head_y[k]
            aside = np.abs(to_x * head_y[k] - to_y * head_x[k])
            chosen[k] = found[int(np.argmin(aside + np.where(on > 0.0, 0.0, 1.0)))]
    return feet, chosen


@dataclass(frozen=True, eq=False)
class _FromTips:
    """The capillaries that go on from the ends of branches: those that come to a line, by
    the node of the line and the bank from which each comes, and those that come to a vessel,
    by its bank and the bank from which each comes."""

    node: np.ndarray
    to_node_from: np.ndarray
    bank: np.ndarray
    to_bank_from: np.ndarray


def _from_the_tips(
    lines: _Lines,
    banks: Banks,
    feet: np.ndarray,
    on_bank: np.ndarray,
    links: pd.DataFrame,
    rule: Rule,
) -> _FromTips:
    """Capillaries that go on from the ends of branches to what lies ahead of them.

    From every bank at which a branch ends (``Banks.tip``) one goes to a node of a line, or
    to a bank of another kind of vessel, that lies within ``tip_mm`` and no more than 60
    degrees aside of the branch: to the nearest, where a way square to the branch counts as
    longer by ``tip_aside`` of its length; of a line and a vessel that count alike to the
    line. An end has none that is joined to something already: one at which a vessel of
    ``links`` ends, and one on which a line stands ahead of it. ``feet`` are the nodes of
    lines that stand on the banks ``on_bank``."""
    ends = np.flatnonzero(banks.tip)
    found: list[tuple[int, int, bool]] = []
    if rule.tip_mm > 0.0 and len(ends):
        places = (
            np.column_stack([lines.x, lines.y]),
            np.column_stack([banks.x, banks.y]),
        )
        to = places[0][feet] - places[1][on_bank]
        far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
        ahead = (to[:, 0] * banks.along_x[on_bank] + to[:, 1] * banks.along_y[on_bank]) / far
        joined = np.zeros(len(banks.x), dtype=bool)
        joined[on_bank[ahead >= _MET_AHEAD]] = True
        joined[links[["a", "b"]].to_numpy(np.int64).ravel()] = True
        ends = ends[~joined[ends]]
        near = [cKDTree(at).query_ball_point(places[1][ends], rule.tip_mm) for at in places]
        for number, end in enumerate(ends.tolist()):
            least, to_place, is_bank = np.inf, _NONE, False
            for at, those, of_banks in zip(places, near, (False, True)):
                some = np.array(sorted(those[number]), dtype=np.int64)
                if of_banks:
                    some = some[banks.vtype[some] != banks.vtype[end]]
                if not len(some):
                    continue
                to = at[some] - places[1][end]
                far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
                ahead = (to[:, 0] * banks.along_x[end] + to[:, 1] * banks.along_y[end]) / far
                cost = far * (1.0 + rule.tip_aside * (1.0 - ahead))
                cost = np.where(ahead >= _AHEAD_OF_A_TIP, cost, np.inf)
                best = int(np.argmin(cost))
                if cost[best] < least:
                    least, to_place, is_bank = cost[best], int(some[best]), of_banks
            if to_place >= 0:
                found.append((end, to_place, is_bank))
    end, place = (np.array([one[k] for one in found], dtype=np.int64) for k in (0, 1))
    is_bank = np.array([one[2] for one in found], dtype=bool)
    return _FromTips(place[~is_bank], end[~is_bank], place[is_bank], end[is_bank])


def _ways_of_the_nodes(lines: _Lines) -> tuple[np.ndarray, np.ndarray]:
    """The unit vector along the lines at every node, whose sign does not matter: the mean
    of the directions of its pieces as vectors of the doubled angle."""
    step_x, step_y = lines.x[lines.b] - lines.x[lines.a], lines.y[lines.b] - lines.y[lines.a]
    turned = np.exp(2j * np.arctan2(step_y, step_x))
    doubled = np.zeros(len(lines.x), dtype=np.complex128)
    np.add.at(doubled, lines.a, turned)
    np.add.at(doubled, lines.b, turned)
    angle = 0.5 * np.angle(doubled)
    return np.cos(angle), np.sin(angle)


def _rungs(
    lines: _Lines,
    stands_on: np.ndarray,
    below: np.ndarray,
    banks: Banks,
    within: float,
    aside: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Ties for lines through which no blood can run: those that are joined to each other,
    stand on arteries alone or on veins alone and have no node above a bed below.

    Such lines get one tie, from a node of theirs to a vessel of the other kind, to a vessel
    that is neither or to a line of others that are not in that state, no longer than
    ``within``. Of all such ways the shortest is taken, where one that is square to the line
    on which it begins counts as longer by ``aside`` of its length, and by as much again
    where it comes to a line square to that one: so a tie runs along the lines rather than
    from one to the next. ``stands_on`` is the bank on which every node stands (-1 for none),
    ``below`` whether a bed lies below it. Returned are the nodes that are tied, the bank at
    the other end (-1 where that is a line) and the node of the line there.
    """
    none = np.zeros(0, dtype=np.int64)
    if within <= 0.0 or not len(lines.x) or not len(banks.x):
        return none, none, none
    parts, part = _joined_parts(lines)
    kind = np.where(stands_on >= 0, banks.vtype[np.maximum(stands_on, 0)], _NONE)
    on_ring, on_artery, on_vein = (
        np.bincount(part[kind == one], minlength=parts) > 0 for one in (0, ARTERY, VEIN)
    )
    whole = np.bincount(part[below], minlength=parts) > 0
    whole |= on_ring | (on_artery & on_vein)
    mine = np.flatnonzero((~whole & (on_artery | on_vein))[part])
    if not len(mine):
        return none, none, none
    at = np.column_stack([lines.x, lines.y])
    walls = np.column_stack([banks.x, banks.y])
    way_x, way_y = _ways_of_the_nodes(lines)
    best = np.full(len(at), np.inf)
    to_bank, to_line = (np.full(len(at), _NONE, dtype=np.int64) for _ in range(2))
    for one, on_one in ((ARTERY, on_artery), (VEIN, on_vein)):
        some = mine[on_one[part[mine]]]
        ends = (
            (walls, np.flatnonzero(banks.vtype != one), True),
            (at, np.flatnonzero(whole[part]), False),
        )
        for places, ids, are_banks in ends:
            if not len(some) or not len(ids):
                continue
            near = cKDTree(places[ids]).query_ball_point(at[some], within)
            for node, found in zip(some.tolist(), near):
                if not len(found):
                    continue
                found = ids[np.array(sorted(found), dtype=np.int64)]
                to = places[found] - at[node]
                far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
                to_x, to_y = to[:, 0] / far, to[:, 1] / far
                off = 1.0 - np.abs(to_x * way_x[node] + to_y * way_y[node])
                if not are_banks:
                    off = off + 1.0 - np.abs(to_x * way_x[found] + to_y * way_y[found])
                cost = far * (1.0 + aside * off)
                least = int(np.argmin(cost))
                if cost[least] < best[node]:
                    best[node] = cost[least]
                    to_bank[node] = found[least] if are_banks else _NONE
                    to_line[node] = _NONE if are_banks else found[least]
    order = mine[np.lexsort((best[mine], part[mine]))]
    first = np.r_[True, part[order][1:] != part[order][:-1]]
    tied = order[first]
    tied = tied[np.isfinite(best[tied])]
    return tied, to_bank[tied], to_line[tied]


def _far_apart(
    x: np.ndarray, y: np.ndarray, group: np.ndarray, wanted: np.ndarray, apart: float
) -> np.ndarray:
    """Which of a list of places are taken: in every group, whose places stand together,
    one after the other unless it lies within ``apart`` of one that is taken, until
    ``wanted`` (the same for all of a group) are taken."""
    taken = np.zeros(len(x), dtype=bool)
    # the places that are taken by the cell of a lattice, whose side is a little more than
    # the distance: what lies as near as that lies in a cell beside
    side = 1.000001 * apart
    cell_x, cell_y = (np.floor(v / side).astype(np.int64).tolist() for v in (x, y))
    before, count = None, 0
    cells: dict[tuple[int, int], list[int]] = {}
    for k, (one, i, j) in enumerate(zip(group.tolist(), cell_x, cell_y)):
        if one != before:
            before, count, cells = one, 0, {}
        if count >= wanted[k]:
            continue
        around = ((i + di, j + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1))
        near = (q for cell in around for q in cells.get(cell, ()))
        if all(math.hypot(x[k] - x[q], y[k] - y[q]) > apart for q in near):
            cells.setdefault((i, j), []).append(k)
            taken[k] = True
            count += 1
    return taken


def _leaving_one_kind(
    lines: _Lines,
    kind: np.ndarray,
    from_wall: np.ndarray,
    leaves: np.ndarray,
    below: np.ndarray,
    rank: np.ndarray,
    every: float,
) -> np.ndarray:
    """The nodes at which lines that are joined to each other and stand on arteries alone,
    or on veins alone, leave the plane: once in ``every`` mm of them and once at the least,
    their ends that leave it (``leaves``) counted.

    ``kind`` is the kind of the vessel on which a node stands (0 for none and for a vessel
    that is neither), ``below`` whether a bed lies below it. The nodes that lie farthest
    from the walls are taken first, by a hash (``rank``) among those that lie about as far,
    and none within 0.4 of ``every`` of another.
    """
    parts, part = _joined_parts(lines)
    of_part = np.bincount(part[lines.a], weights=lines.lengths(), minlength=parts)
    has = [np.bincount(part[kind == one], minlength=parts) > 0 for one in (ARTERY, VEIN)]
    wanted = np.where(has[0] ^ has[1], np.maximum(1, np.rint(of_part / every)), 0)
    wanted = wanted - np.bincount(part[leaves], minlength=parts)
    may = np.flatnonzero(below & (wanted[part] > 0) & (lines.pieces_at() >= 2))
    order = np.lexsort((rank[may], -np.round(from_wall[may] / 0.004), part[may]))
    may = may[order]
    taken = _far_apart(lines.x[may], lines.y[may], part[may], wanted[part[may]], 0.4 * every)
    return may[taken]


# ----------------------------------------------------------------------------------
# the bed
# ----------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class _Whole:
    """A bed as one graph. Its nodes are the places, which are the banks, and behind them
    the nodes of the lines; its pieces are the vessels that were laid between places, behind
    them the pieces of the lines, those from the feet to the axes on which they stand, and
    last those from the end of a branch to another vessel."""

    places: beds.Places
    x: np.ndarray
    y: np.ndarray
    a: np.ndarray
    b: np.ndarray

    @classmethod
    def of(
        cls,
        places: beds.Places,
        lines: _Lines,
        feet: np.ndarray,
        on_bank: np.ndarray,
        tips: _FromTips,
    ) -> "_Whole":
        """The graph of the lines that stand with ``feet`` on the banks ``on_bank``, with
        the capillaries that go from the end of a branch to another vessel."""
        count, links = len(places.xy), places.links
        return cls(
            places=places,
            x=np.r_[places.xy[:, 0], lines.x],
            y=np.r_[places.xy[:, 1], lines.y],
            a=np.r_[
                links["a"].to_numpy(np.int64),
                lines.a + count,
                feet + count,
                tips.to_bank_from,
            ],
            b=np.r_[links["b"].to_numpy(np.int64), lines.b + count, on_bank, tips.bank],
        )

    def pieces_at(self) -> np.ndarray:
        """How many pieces stand on every node."""
        return np.bincount(np.r_[self.a, self.b], minlength=len(self.x))


def _directed(
    whole: _Whole,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The way of the blood through a bed by the vessels on which its lines stand: the first
    and the second node of every piece as it runs, and for every node the way to a draining
    place less the way from a feeding one, 0 where either is none, and the way to a draining
    place."""
    a, b, nodes = whole.a, whole.b, len(whole.x)
    what = np.asarray(whole.places.what)
    long = np.hypot(whole.x[a] - whole.x[b], whole.y[a] - whole.y[b])
    out, next_out = beds.ways(nodes, a, b, long, np.flatnonzero(what == 1), _WAY_REACH)
    back, next_back = beds.ways(nodes, a, b, long, np.flatnonzero(what == 2), _WAY_REACH)
    on_out = (next_out[a] == b) | (next_out[b] == a)
    on_back = (next_back[a] == b) | (next_back[b] == a)
    turned = np.where(on_out, next_out[b] == a, np.where(on_back, next_back[a] == b, False))
    lean = np.where(np.isfinite(back) & np.isfinite(out), out - back, 0.0)
    return np.where(turned, b, a), np.where(turned, a, b), lean, out


@dataclass(frozen=True, eq=False)
class _Pieces:
    """What every piece of a bed is: its lumen (a radius, mm), kind, role and pathway, its
    name and that of its strand, and how many strands the bed has."""

    radius: np.ndarray
    kind: np.ndarray
    role: np.ndarray
    pathway: np.ndarray
    name: np.ndarray
    strand: np.ndarray
    strands: int


def _pieces(
    key: np.uint64,
    whole: _Whole,
    walls: _Walls,
    lumen: float,
    outside: Field | None,
    rule: Rule,
) -> _Pieces:
    """What the pieces of a bed are. A vessel that was laid between places stays what it
    was; every other piece is a capillary of the bed, whose lumen is that of a line in the
    open times a number of its strand, wider towards the wall on which the line stands and
    at the inner edge, the wider of the two counting."""
    a, b = whole.a, whole.b
    held = np.zeros(len(whole.x), dtype=bool)
    held[: len(whole.places.xy)] = True
    strand, strands, _, _, _ = beds.chains(len(whole.x), a, b, held)
    x, y = 0.5 * (whole.x[a] + whole.x[b]), 0.5 * (whole.y[a] + whole.y[b])
    name = tissue.hash_u64(key, tissue.STREAMS["lumen"], *tissue.cell_names(x, y))
    least = np.full(strands, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(least, strand, name)
    own = np.exp(rule.lumen_sd * tissue.normal_of(tissue.rehash(least))[strand])
    own = np.clip(own, *rule.lumen_held)
    from_wall, _ = walls.nearest(x, y, 4 * rule.foot_mm)
    wide = 1.0 + rule.foot * np.exp(-from_wall / rule.foot_mm)
    if outside is not None:
        near_edge = np.maximum(outside(x, y), 0.0) / rule.edge_lumen_mm
        wide = np.maximum(wide, 1.0 + rule.edge_lumen * np.exp(-(near_edge**2)))
    found = dict(
        radius=0.5 * lumen * rule.lumen * own * wide,
        kind=np.full(len(a), _CAPILLARY, np.int64),
        role=np.full(len(a), _CAPILLARY_OF_A_BED, np.int64),
        pathway=np.full(len(a), _NONE, np.int64),
    )
    links = whole.places.links
    for column, values in found.items():
        values[: len(links)] = links[column].to_numpy(values.dtype)
    return _Pieces(**found, name=name, strand=least[strand], strands=int(strands))


def _depths(
    whole: _Whole,
    new: np.ndarray,
    banks: Banks,
    walls: _Walls,
    depth: Field,
    warp: Field | None,
    rule: Rule,
) -> tuple[np.ndarray, np.ndarray]:
    """The depth of the marked nodes and their share of the waviness of the tissue, NaN for
    the others. Within ``sink`` beyond a wall a line comes from the depth of the axis of
    that vessel to that of the bed."""
    deep, wavy = (np.full(len(whole.x), np.nan) for _ in range(2))
    x, y = whole.x[new], whole.y[new]
    of_bed = depth(x, y)
    beyond, bank = walls.nearest(x, y, rule.sink)
    at_axis = np.zeros(len(x))
    has = bank >= 0
    at_axis[has] = banks.depth[bank[has]]
    has &= np.isfinite(at_axis)
    share = beyond / rule.sink
    deep[new] = np.where(has, share * of_bed + (1.0 - share) * at_axis, of_bed)
    wavy[new] = rule.waviness if warp is None else rule.waviness * warp(x, y)
    return deep, wavy


@dataclass(frozen=True, eq=False)
class _Leaving:
    """The nodes at which lines leave the plane for the bed below: their numbers among the
    nodes of the lines and the unit vectors in which they leave, first the ends in the open
    and then the nodes inside lines that stand on vessels of one kind alone; how many ends
    in the open there are, and how many nodes inside lines."""

    nodes: np.ndarray
    head_x: np.ndarray
    head_y: np.ndarray
    ends_in_the_open: int
    inside_lines: int


def _leaving(
    key: np.uint64,
    lines: _Lines,
    in_the_open: np.ndarray,
    kind: np.ndarray,
    below: np.ndarray,
    walls: _Walls,
    rule: Rule,
) -> _Leaving:
    """The nodes at which lines leave the plane.

    ``in_the_open`` marks the nodes on which one piece stands and that stand on no vessel,
    ``kind`` is the kind of the vessel on which a node stands (0 for none), ``below``
    whether a bed lies below it. An end above such a bed leaves in the direction of its
    line, a node inside a line to the side.
    """
    ends = np.flatnonzero(in_the_open)
    before = lines.neighbour(ends)
    ends, before = ends[before >= 0], before[before >= 0]
    goes = below[ends]
    out, before_out = ends[goes], before[goes]
    from_wall, _ = walls.nearest(lines.x, lines.y, _FAR_FROM_WALLS)
    rank = tissue.hash01(
        key, tissue.STREAMS["line_rank"], *tissue.cell_names(lines.x, lines.y), np.int64(1)
    )
    inside = _leaving_one_kind(lines, kind, from_wall, out, below, rank, rule.dive_every)
    beside = lines.neighbour(inside)
    head_x = lines.x[out] - lines.x[before_out]
    head_y = lines.y[out] - lines.y[before_out]
    head_x = np.r_[head_x, -(lines.y[inside] - lines.y[beside])]
    head_y = np.r_[head_y, lines.x[inside] - lines.x[beside]]
    size = np.maximum(np.hypot(head_x, head_y), 1e-9)
    return _Leaving(
        nodes=np.r_[out, inside],
        head_x=head_x / size,
        head_y=head_y / size,
        ends_in_the_open=len(ends),
        inside_lines=len(inside),
    )


def _checked_rule(rule: Rule | None) -> Rule:
    """The numbers of the pattern as numbers of Python: one of numpy that has fewer digits
    would leave its few digits in what is computed with it."""
    if rule is None:
        return Rule()
    if not isinstance(rule, Rule):
        raise ValueError(
            f"The numbers of a bed in lines are a lines.Rule; got {type(rule).__name__}."
        )
    held: dict[str, Any] = {}
    for entry in dataclasses.fields(rule):
        value = getattr(rule, entry.name)
        if isinstance(entry.default, tuple):
            held[entry.name] = tuple(float(one) for one in value)
        else:
            held[entry.name] = (int if entry.name in _WHOLE else float)(value)
    return Rule(**held)


def _checked_function(function: Any, name: str, truth: bool, may_lack: bool) -> Any:
    """What a bed in lines is told of the tissue as a function of places, held to give one
    finite number, or one truth value, for every place that it is asked, and refused by its
    name otherwise. None stays None where a bed ``may_lack`` it."""
    if function is None and may_lack:
        return None
    gives = "one truth value" if truth else "one finite number"
    takes = f"What a bed in lines is told as '{name}' is a function of places, {name}(x, y)"
    if not callable(function):
        raise ValueError(f"{takes}, that gives {gives} for every place; got {function!r}.")

    def held(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The answer of the function, of the shape of x."""
        answer = np.asarray(function(x, y))
        fits = answer.shape == np.shape(x)
        if truth:
            fits = fits and answer.dtype == np.bool_
        else:
            fits = fits and answer.dtype.kind in "fiu" and bool(np.isfinite(answer).all())
        if not fits:
            raise ValueError(
                f"{takes}, that gives {gives} for every place; for places of the shape "
                f"{np.shape(x)} it gave an array of the shape {answer.shape} and the type "
                f"{answer.dtype}, or numbers that are not finite."
            )
        return answer

    return held


def _checked_places(places: beds.Places, banks: Banks) -> beds.Places:
    """The places of a bed in lines, or an error for places that are not its banks."""
    if not isinstance(places, beds.Places):
        raise ValueError(
            f"The places of a bed in lines are a beds.Places; got {type(places).__name__}."
        )
    at = np.column_stack([banks.x, banks.y])
    if np.shape(places.xy) != at.shape or not np.array_equal(places.xy, at):
        raise ValueError(
            "The places of a bed in lines are its banks, one for each and in their order: "
            f"{len(at)} banks and {len(places.xy)} places that are not the same places."
        )
    return places


def lay(
    key: np.uint64,
    bed: int,
    box: Box,
    length: Field,
    depth: Field,
    stands: Field,
    banks: Banks,
    places: beds.Places,
    lumen: float,
    rule: Rule | None = None,
    outside: Field | None = None,
    can_dive: Field | None = None,
    warp: Field | None = None,
) -> beds.Bed:
    """Lay the bed ``bed`` of an eye in lines.

    ``key`` is the key of the eye (``tissue.seed_key(seed)``) and ``box`` the box, x0, x1,
    y0, y1, on which the bed is laid; the lines cover the whole tiles of 0.8 mm (160 cells)
    that hold it. ``lumen`` is the capillary lumen of the eye (mm, a diameter) and ``rule``
    the numbers of the pattern, :class:`Rule` with its defaults where None is given.

    The functions of the place take x and y as arrays of one shape and answer in that
    shape: ``length(x, y)`` the mm of vessel per mm^2 that are asked for, ``depth(x, y)``
    the depth of the bed, ``stands(x, y)`` whether a line may stand there, and, where the
    bed has them, ``outside(x, y)`` how far a place lies outside the inner edge of the bed
    (below 0 inside it, where no line stands), ``can_dive(x, y)`` whether a bed lies below
    for which a line may leave the plane (without it one lies below everywhere) and
    ``warp(x, y)`` the share of the waviness of the tissue that a node takes there.

    ``banks`` are the vessels on which the lines stand, and ``places`` the same nodes as the
    places of the bed: one for each bank, in their order. Of the places are read ``what`` a
    place is to the bed (0 passing, 1 draining, 2 feeding), the ``node`` of the field that
    it is, if it is one already, and the ``links``, vessels of the bed that were laid
    between places before it. A bed in lines reads no tips and no arms of a place.

    The bed that is returned holds what a grown bed holds. Its nodes are the banks on
    which a piece stands, in their order, and the nodes of the lines in the order of
    their cells; ``rises`` has no row and ``on_edge`` marks no node, ``factor`` is 1 for
    every piece. Its counts are ``nodes_of_lines``, ``strands`` (those of the banks and
    links among them), ``feet`` (the ties to a vessel and the capillaries from the end
    of a branch to a line among them), ``left_out``, ``joined_ahead``,
    ``ends_in_the_open``, ``left_the_plane`` with ``left_from_one_sided_lines`` among
    them, ``tied_to_others``, ``from_ends_to_lines`` and ``from_ends_to_vessels`` (the
    capillaries that go on from the end of a branch) and ``pieces_kept``. Two pieces can
    join one node of a line to one bank: the foot with which the line stands on the end
    of a branch, not ahead of it, and the capillary that goes on from that end; a field
    lets the first of the two stand. The piece with which an end goes on, a tie and a
    capillary from the end of a branch are straight and laid without regard to what lies
    between: they can cross another vessel of the bed and cut a corner of the inner edge.

    What cannot be used is refused with a ``ValueError`` that names it, and a key that is no
    key with a ``TypeError``; so is a ``cell`` so small that the lattice of the box has more
    than 2^24 cells.
    """
    rule = _checked_rule(rule)
    if not isinstance(banks, Banks):
        raise ValueError(
            f"The banks of a bed in lines are a lines.Banks; got {type(banks).__name__}."
        )
    if not 0.0 < _as_float(lumen) < math.inf:
        raise ValueError(
            "The capillary lumen of an eye is one finite number above 0 mm; got "
            f"{lumen!r}."
        )
    length = _checked_function(length, "length", False, False)
    depth = _checked_function(depth, "depth", False, False)
    stands = _checked_function(stands, "stands", True, False)
    outside = _checked_function(outside, "outside", False, True)
    can_dive = _checked_function(can_dive, "can_dive", True, True)
    warp = _checked_function(warp, "warp", False, True)
    places = _checked_places(places, banks)
    coarse, fine = _lattices(box, float(rule.cell))
    bed_key = tissue.hash_u64(key, tissue.STREAMS["bed"], bed)
    with np.errstate(all="ignore"):
        walls = _Walls(banks, np.ones(len(banks.x), dtype=bool))
        guides = banks.taken(
            (banks.vtype > 0) & (banks.radius >= 0.5 * lumen * rule.way_lumen)
        )
        lines = _found_lines(
            bed_key, coarse, fine, length, stands, banks, walls, guides, outside, rule
        )
        _without_the_short(lines, rule.shortest)
        left_out = _without_the_left_out(lines, bed_key, rule.left_out, rule.left_out_most)
        _eased(lines, rule.ease_rounds, rule.ease)
        _thinned(lines, bed_key, rule.piece)
        below = np.ones(len(lines.x), dtype=bool)
        if can_dive is not None:
            below = can_dive(lines.x, lines.y)
        joined = _ends_go_on(lines, bed_key, below, rule)

        feet, on_bank = _feet(lines, banks)
        tips = _from_the_tips(lines, banks, feet, on_bank, places.links, rule)
        feet, on_bank = np.r_[feet, tips.node], np.r_[on_bank, tips.to_node_from]
        stands_on = np.full(len(lines.x), _NONE, dtype=np.int64)
        stands_on[feet] = on_bank
        tied, to_bank, to_line = _rungs(
            lines, stands_on, below, banks, rule.rung_mm, rule.rung_aside
        )
        by_line = to_line >= 0
        lines.add(tied[by_line], to_line[by_line])
        feet = np.r_[feet, tied[~by_line]]
        on_bank = np.r_[on_bank, to_bank[~by_line]]
        kind = np.zeros(len(lines.x), dtype=np.int64)
        kind[feet] = banks.vtype[on_bank]

        whole = _Whole.of(places, lines, feet, on_bank, tips)
        pieces_at, count = whole.pieces_at(), len(places.xy)
        used = pieces_at > 0
        leaves = _leaving(bed_key, lines, pieces_at[count:] == 1, kind, below, walls, rule)
        first, last, lean, way_out = _directed(whole)
        pieces = _pieces(bed_key, whole, walls, lumen, outside, rule)
        new = used.copy()
        new[:count] &= np.asarray(places.node) < 0
        deep, wavy = _depths(whole, new, banks, walls, depth, warp, rule)

    number = np.cumsum(used) - 1
    return beds.Bed(
        x=whole.x[used],
        y=whole.y[used],
        depth=deep[used],
        warp=wavy[used],
        place_node=np.where(used[:count], number[:count], _NONE),
        of_place=np.flatnonzero(used) < count,
        a=number[first],
        b=number[last],
        radius=pieces.radius,
        kind=pieces.kind,
        role=pieces.role,
        pathway=pieces.pathway,
        factor=np.ones(len(whole.a)),
        name=pieces.name,
        strand=pieces.strand,
        lean=lean[used],
        way_out=way_out[used],
        on_edge=np.zeros(int(used.sum()), dtype=bool),
        dives=pd.DataFrame(
            dict(
                node=number[leaves.nodes + count],
                x=lines.x[leaves.nodes],
                y=lines.y[leaves.nodes],
                hx=leaves.head_x,
                hy=leaves.head_y,
            )
        ),
        rises=pd.DataFrame(
            dict(node=np.zeros(0, dtype=np.int64), x=np.zeros(0), y=np.zeros(0))
        ),
        counts=dict(
            nodes_of_lines=len(lines.x),
            strands=pieces.strands,
            feet=len(feet),
            left_out=left_out,
            joined_ahead=joined,
            ends_in_the_open=leaves.ends_in_the_open,
            left_the_plane=len(leaves.nodes),
            left_from_one_sided_lines=leaves.inside_lines,
            tied_to_others=len(tied),
            from_ends_to_lines=len(tips.node),
            from_ends_to_vessels=len(tips.bank),
            pieces_kept=len(whole.a),
        ),
    )
