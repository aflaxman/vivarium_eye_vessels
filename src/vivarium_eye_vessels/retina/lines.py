"""A capillary bed in lines: fine vessels that run from the arteries to the veins beside
them.

The lines of such a bed keep the direction of the tissue, lie at an even distance from each
other and stand on the vessels beside them like the barbs of a feather. In a bed that drains
at points they can run to these points instead, one joining another on the way. :func:`lay`
makes one bed in a plane and returns it as a ``beds.Bed``, as the growth of a bed does, so
that whatever reads a grown bed reads this one.

    bed = lay(key, 1, box, length, depth, stands, banks, places, lumen, rule)

The module knows nothing of the retina. It is told the vessels on which the lines stand
(:class:`Banks`: drawn vessels, side trees, the chain of a terminal ring; in a deeper bed the
crowns of the collecting venules and the places at which a vessel comes to the bed); by
functions of the place how much vessel is asked for, how deep the bed lies, where a line may
stand, how far outside its inner edge a place lies and where a bed below stands; and the
numbers of the pattern (:class:`Rule`). Of the package it imports ``tissue``, ``beds``,
``downhill`` and ``doors`` alone.

A bed is made in this order:

1. *Directions.* Between an artery and a vein a line goes from the one to the other, along
   the gradient of dV / (dA + dV), the distances to the nearest wall of each kind. Beside a
   vessel it leaves the wall at a slant towards the tip of that vessel. Beside the inner
   edge of the bed it follows the edge, on some sides more than on others. The directions
   are smoothed by a diffusion in which no cell of a vessel takes part, so that the slants
   on the two sides of a vessel do not cancel, and stray a little from place to place, less
   so beside the inner edge.
2. *Lines.* White noise is filtered, at every place, to the distance and to the direction
   that the lines have there. Where what is left lies above a level is a ridge, and the
   middle of a ridge is a line. Where the ways spread, lines split; where they run together,
   lines end. The filter knows nothing of the vessels: the lines run into them and are cut
   a little outside their walls.
   A bed that is given the numbers of its ways (``ways`` of :func:`lay`) has other lines
   wherever a branch of one of its veins lies within their reach. About the feet of these
   veins its directions are those in which it drains to them, whatever step 1 says there;
   farther from every foot than this holds the lines they are those of step 1 again, which
   stray more there, in the sense that leads downhill; the noise is filtered along them by
   the same number (``steer``) beside a wall or the inner edge as anywhere; and a line runs
   where enough of the bed drains through a cell
   (:mod:`~vivarium_eye_vessels.retina.downhill`). Such lines keep to the ridges, but no
   ridge is a line by itself, and they join on their way to a foot and do not split.
3. *Feet.* A line that was cut at a wall stands on that vessel, at the node of its axis at
   whose wall it was cut. A wide artery can keep a zone beside it free of lines
   (``Banks.free``): a line that comes to that zone ends there, in the open.
4. *Ends of lines.* An end in the open goes on to a line that is near and ahead of it, or
   else leaves the plane for the bed below. Where no bed lies below, every end goes on to
   what is near, if the rule has it so (``rung_mm`` above 0); and an end that stays in the
   open there is handed on as one that rises, where the bed is told that one lies above it.
5. *Ends of branches.* Where a branch of a vessel ends, a capillary goes on from it to a
   line, or to a vessel of another kind, that is near and ahead of it, unless a line stands
   on that end already. A place at which a vessel comes to the bed and that has no direction
   in its plane is joined to the nearest line on any side, unless one stands on it.
6. *Ways of the blood.* Lines that are joined to each other and stand on arteries alone, or on
   veins alone, leave the plane for the bed below at some of their nodes (``dive_every``);
   where no bed lies below they are tied once to a vessel of the other kind, to the ring or to
   lines that stand on both kinds, by a capillary that runs along the lines rather than square
   to them. Both ask what a whole net of lines stands on, which the box has to hold: a bed
   whose net runs on beyond it is laid without them. The way on of an end, a capillary from
   the end of a branch and a tie are straight, and none of them crosses a piece that stands:
   the next of its ways is taken, or none.
7. *Gaps.* Where the rule has it so (``gap`` above 0), a fine capillary crosses every
   round gap between the vessels of the bed, the lines and those on which they stand,
   whose radius is above a share of the distance that the lines would have there but for
   the inner edge, near which they lie farther apart. Beside a crowd of branches, which
   bring much of what is asked, the lines lie far apart; so one counts as well whose radius
   is above a length (``gap_most``) and above that share of the distance that the lines
   would have if they brought all that is asked. A gap in the zone that an artery keeps free
   stays open, and so does one where lines are left out because less is asked for than they
   hold at their greatest distance, and one near the inner edge (``gap_outside``), where the
   dark between the lines along it belongs to the look of the place, unless its radius is
   above a length of its own (``gap_edge``). The capillary runs through the middle of the
   gap, from a node beside it to one on the other side, with a bow and a swing of its own,
   and crosses nothing that stands. Its ends are nodes on which something of the bed stood
   before its gaps were crossed, or that a capillary across another gap brought; where a gap
   has no two of them, as one that lies between branches alone, it can end on a bare vessel
   too.
   The gaps that are left, those on the two sides of such a capillary among them, are looked
   at again a few times. A fine capillary has a lumen of its own, and the lumens of the
   lines are what they are without it.
8. *Lumens.* A line is widest where it stands on a vessel and thinner from point to point as
   it goes away from it. Its strands, the stretches between two junctions, are wider and
   narrower by numbers of their own, which those near each other on one line share: at a
   junction a line goes on in the strand that leaves it the straightest. A strand that stands
   on another line at both ends, a *tie*, is thinner than they are, whichever step made it.
   That is a device of the drawing: it was chosen because a thread of a published picture
   keeps its brightness farther than from one junction to the next. Whether a path of
   capillaries in a retina is of one width all along was not measured.

**The same tissue comes out of every box** that holds a place with room to spare. Every
place is a cell of a lattice at absolute coordinates, every random number is a hash of
whole numbers that name such a cell, the noise is filtered on tiles that lie at fixed
places, and the lines stand in the order of the cells. What a place holds follows from
the banks within ``sight``, from the directions about it, which the diffusion smooths
over ``smooth``, from the filtered noise within 0.24 mm, from the lines that are joined
to those about it, as far as they run, and from the gaps about it, each of which can
follow from what crosses the one beside it; and in a bed that drains by ways from the
crowns of veins within ``downhill.Rule.reads``, each as a whole, and from the filtered
noise within ``upstream``, which reads 0.24 mm more, and the directions within it, which read
``sight`` and what they are smoothed over more. How much room that is together is
measured on fields and is not proven. A vessel that says a direction and that the box does
not hold can be told beside the banks (``beyond`` of :func:`lay`).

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

from vivarium_eye_vessels.retina import beds, downhill, tissue
from vivarium_eye_vessels.retina.doors import Door, as_float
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
# mm: places are asked for their nearest walls together that lie in one square of this side;
# and for so many squares at one time the banks about them are looked up.
_SQUARE, _SQUARES_AT_ONCE = 0.08, 1024
# mm: a standing piece is looked up by parts that are no longer than this, and a place that
# lies as near to a line as this lies on it. Ways are held against so many parts at a time.
_PART, _ON_IT, _PARTS_AT_ONCE = 0.02, 1e-9, 2**18

# At a junction a line goes on in the strand that leaves it the straightest, if it turns by
# less than the first of these; the way in which a strand leaves is that to its first node
# which is at least so far (mm) away.
_TURNS_LESS_THAN, _WAY_IS_READ = math.radians(40.0), 0.03
# A strand shares the numbers of the strands of its line that begin within so many times
# ``lumen_along`` of its middle; mm that a strand is long at the least, as a weight.
_SHARED_WITHIN, _LEAST_LONG = 3.0, 1e-6

# The gaps of a bed are looked for so many times at the most. Of two gaps whose middles are
# nearer to each other than the first number times the radius of the wider one, the wider one
# comes first and the other has to wait. A capillary across a gap ends on a node within the
# second number of radii and 0.01 mm of its middle; it begins at the nearest, where one counts
# as farther by up to the third number (mm) by a hash, and ends at the nearest of those that
# lie on the other side, by the fourth number for the cosine between the two ways, or else of
# those that do not lie on the same side.
_ROUNDS_OF_GAPS = 8
_GAPS_APART, _ENDS_WITHIN, _END_AT_RANDOM, _ON_THE_OTHER_SIDE = 2.2, 3.2, 0.006, -0.5
_BESIDE_A_GAP = 0.01
# mm: the pieces of a capillary across a gap are about so long.
_FINE_PIECE = 0.012
# A smaller share, or a smaller radius (mm), would fill the bed without bound.
_LEAST_GAP, _GREATEST_GAP, _LEAST_RADIUS_OF_A_GAP = 0.4, 5.0, 0.01

_MOST_CELLS = 1 << 24  # of the fine lattice of a box
_MOST_DIFFUSION = 10_000  # steps of the diffusion of the directions
_MOST_ROUNDS = 1000  # of easing
_MOST_REACH = 0.5  # mm, of an end, of a tie or along a line
_WIDEST_TIE = 5.0  # lumens of a line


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
    without bound, is refused when the record is made, with a ``ValueError`` that names it and
    whatever kind of number it comes as: what is no finite number, a whole number beyond every
    64-bit number among it; a number below 0 (``level`` alone may be, and ``edge_lumen``, which
    is refused below -0.9: a line keeps a tenth of its lumen) or a length that is not above 0
    where it has to be; a share above 1; a pair that is none or falls; a distance
    between lines of less than two cells or more than 48; one at the inner edge outside the
    two distances of ``between``; a spread of the distance above 1, or one of the closeness or
    of the strip before a vessel above 5; a filter so narrow that it lets next to nothing
    through, or wider than anything it can tell apart (``distance_sd`` from 0.01 to 5,
    ``direction_sd_deg`` from 0.1 to 180); directions that are not from 1 to 64; a line that
    keeps so closely to its direction that none of the filters answers it; gaps that are
    crossed from less than 0.4 of the distance of the lines on, or from a radius of less than
    0.01 mm on; a smoothing of more than 10,000 steps of diffusion; more than 1,000 rounds of
    easing; ends or ties that reach farther than 0.5 mm, and lumens that are shared over more
    than that along a line; ties of more than five times the lumen of a line; and lines that
    leave the plane more than once in a cell of their length.
    """

    cell: float = 0.005  # a cell of the lattice on which lines are found
    # --- how far the lines lie from each other
    amount: float = 0.75  # their distance, times the mm per mm^2 that are asked for
    between: tuple[float, float] = (0.024, 0.2)  # the least and the greatest distance
    uneven: float = 0.0  # spread of the logarithm of the distance from place to place
    uneven_lengths: tuple[float, float] = (0.368, 0.84)  # the wavelengths of that
    edge_between: float = 0.09  # the distance at the inner edge, whatever is asked there
    edge_between_mm: float = 0.174  # outside it, over which it goes over to that of the bed
    edge_sides: float = 1.0  # share of 0.35 of it by which they lie closer on bare sides
    distance_sd: float = 0.1  # width of a filter, relative to its distance
    level: float = 0.22  # a ridge begins at this height, in local spreads of the noise
    # --- how closely they keep to the direction of their place
    direction_sd_deg: float = 31.1  # width of a filter about its direction
    directions: int = 16  # filters over half a turn
    steer: float = 6.4  # how closely a line keeps to its direction
    steer_uneven: float = 0.088  # spread of the logarithm of that from place to place
    steer_lengths: tuple[float, float] = (0.50, 1.20)  # the wavelengths of that
    steer_wall: float = 1.19  # so much more closely at a wall, relative
    steer_wall_mm: float = 0.06  # beyond the wall, over which that fades
    steer_edge: float = 8.0  # how closely at the inner edge, within edge_between_mm
    # --- the direction of a place
    sight: float = 0.622  # a vessel farther away says nothing of a direction
    way_lumen: float = 1.5  # capillary lumens: neither does a thinner one
    lean: float = 1.8  # at a wall, the part along the vessel over the part away from it
    lean_mm: float = 0.12  # beyond the wall, over which that slant fades
    smooth: float = 0.053  # width of the smoothing of the directions between the vessels
    wander_deg: float = 4.1  # spread by which the directions stray over a long way
    wander_lengths: tuple[float, float] = (0.25, 0.60)  # the wavelengths of that
    wiggle_deg: float = 7.3  # and over a short one
    wiggle_lengths: tuple[float, float] = (0.106, 0.234)  # the wavelengths of that
    edge_mm: float = 0.133  # outside the inner edge, within which lines follow it
    edge_level: float = 0.6  # share of the edge that has such lines
    edge_contrast: float = 0.5  # how sharply its sides are parted
    edge_lengths: tuple[float, float] = (0.35, 0.80)  # the wavelengths of the sides
    around: float = 0.9  # weight of the way round the edge farther out, against 1
    around_mm: float = 0.98  # outside the edge, over which that weight fades
    edge_calm: float = 0.6  # share of the two strayings that is missing at the edge
    edge_calm_mm: float = 0.3  # outside the edge, over which it comes back
    # --- where a line is cut before a vessel
    beyond_artery: float = 0.0185  # beyond the wall of an artery
    beyond_vein: float = 0.0116  # beyond that of a vein, or of a vessel that is neither
    beyond_uneven: float = 0.588  # spread of the logarithm of that strip
    beyond_lengths: tuple[float, float] = (0.40, 0.90)  # the wavelengths of that
    beyond_lumens: float = 1.0  # but no farther than so many lumens of that vessel
    # --- which lines stay, and where their ends go
    left_out: float = 0.00348  # share of the lines between two junctions that are left out
    left_out_most: float = 0.12  # but none that is longer than this; 0: whatever its length
    shortest: float = 0.03  # lines that are joined and shorter together than this go
    join_mm: float = 0.045  # an end in the open goes on to a line ahead within this,
    join_share: float = 0.908  # with this chance
    dive_every: float = 0.35  # lines on one kind of vessel leave the plane once in so much;
    # 0: they do not
    rung_mm: float = 0.0545  # and are tied to others within this where no bed lies below
    rung_aside: float = 2.5  # by so much of its length a tie square to its line counts more
    tip_mm: float = 0.09  # the end of a branch goes on to what lies ahead within this
    tip_aside: float = 2.0  # by so much of its length a way square to the branch counts more
    # --- the gaps between them
    gap: float = 1.3  # a round gap whose radius is above this share of their distance is
    # crossed by a fine capillary; 0: none is
    gap_most: float = 0.028  # mm: and one with a greater radius than this and than that share
    # of the distance at which they alone would hold what the whole bed is asked for; 0: none
    gap_outside: float = 0.35  # mm outside the inner edge: nearer to it a gap stays open
    gap_edge: float = 0.055  # unless its radius (mm) is above this; 0: every one does
    gap_bow: float = 0.004  # mm, spread of the bow and of the swing of such a capillary
    gap_lumen: float = 1.0  # capillary lumens: it is so wide,
    gap_lumen_sd: float = 0.25  # and the spread of the logarithm of that
    # --- their course
    ease_rounds: int = 30  # rounds that draw a line towards the middle of its neighbours
    ease: float = 0.2  # share of that way, in a round
    piece: float = 0.0125  # two pieces that are together no longer than this become one
    # --- lumens, depth and waviness
    lumen: float = 0.9  # capillary lumens: a line in the open
    foot: float = 0.425  # so much more where it stands on a vessel, relative
    foot_mm: float = 0.074  # beyond the wall, over which that fades
    edge_lumen: float = 0.5  # so much more at the inner edge, relative; below 0 less
    edge_lumen_mm: float = 0.5  # outside the edge, over which that fades
    lumen_sd: float = 0.22  # spread of the logarithm of the lumen from line to line
    lumen_held: tuple[float, float] = (0.6, 1.7)  # that factor is held between these
    lumen_along: float = 0.14  # mm along a line over which its strands share that factor
    lumen_tie: float = 0.85  # of its lumen has a strand that stands on a line at both ends
    sink: float = 0.05  # beyond a wall, from the axis of the vessel to the depth of the bed
    waviness: float = 0.4  # share of the waviness of the tissue that a node takes

    def __post_init__(self) -> None:
        _check_rule(self)

    @property
    def shared_within(self) -> float:
        """How far (mm) along its line from the middle of a strand another begins at the most
        whose number it shares."""
        return _SHARED_WITHIN * self.lumen_along


_REACHES = ("join_mm", "rung_mm", "tip_mm", "lumen_along")
_SHARES = (
    "edge_calm",
    "edge_level",
    "edge_sides",
    "left_out",
    "join_share",
    "ease",
    "waviness",
    "uneven",
)
_WIDTHS = {"distance_sd": (0.01, 5.0), "direction_sd_deg": (0.1, 180.0)}
_THINNEST_AT_THE_EDGE = -0.9
# What every number of the pattern may be by itself.
_DOOR = Door(
    of="a bed in lines",
    whole={"directions": (1, 64), "ease_rounds": (0, _MOST_ROUNDS)},
    above_0=(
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
        "edge_calm_mm",
        "piece",
        "lumen",
        "foot_mm",
        "edge_lumen_mm",
        "lumen_tie",
        "gap_lumen",
        "sink",
    ),
    any_sign=("level", "edge_lumen"),
    within={
        **{name: (0.0, 1.0, "from 0 to 1") for name in _SHARES},
        **{name: (0.0, _MOST_REACH, f"at most {_MOST_REACH} mm") for name in _REACHES},
        **{
            name: (least, most, f"from {least} to {most} as the width of a filter")
            for name, (least, most) in _WIDTHS.items()
        },
        "lumen_tie": (0.0, _WIDEST_TIE, f"at most {_WIDEST_TIE:g} times that of a line"),
        "gap": (0.0, _GREATEST_GAP, f"at most {_GREATEST_GAP:g} times their distance"),
        "gap_bow": (0.0, _FINE_PIECE, f"at most {_FINE_PIECE} mm"),
        "gap_lumen_sd": (0.0, 5.0, "at most 5"),
    },
)


def _check_rule(rule: Rule) -> None:
    """Refuse, by its name, a number with which no bed can be laid or with which one would
    take memory or time without bound."""
    _DOOR.check(rule)
    cell, (least, most) = as_float(rule.cell), (as_float(one) for one in rule.between)
    if least < 2.0 * cell or most > _PAD * cell:
        raise _DOOR.refused(
            "between",
            f"two distances of at least 2 and at most {_PAD} cells ('cell', "
            f"{rule.cell!r} mm)",
            rule.between,
        )
    if not least <= as_float(rule.edge_between) <= most:
        raise _DOOR.refused(
            "edge_between",
            f"not outside the distances of the bed ('between', {rule.between!r}), mm",
            rule.edge_between,
        )
    if as_float(rule.smooth) / (2.0 * cell) > math.sqrt(2.0 * _RATE * _MOST_DIFFUSION):
        raise _DOOR.refused(
            "smooth",
            f"smoothed in at most {_MOST_DIFFUSION} steps of diffusion over the cells of the "
            f"directions, twice as wide as 'cell' ({rule.cell!r} mm)",
            rule.smooth,
        )
    # the filter whose direction is nearest answers a cell by exp(-steer x off), with off
    # this at the most
    off = 1.0 - math.cos(math.pi / rule.directions)
    closest = as_float(rule.steer) * (1.0 + as_float(rule.steer_wall))
    for name in ("steer_uneven", "beyond_uneven"):
        if as_float(getattr(rule, name)) > 5.0:
            raise _DOOR.refused(name, "at most 5", getattr(rule, name))
    if as_float(rule.edge_lumen) < _THINNEST_AT_THE_EDGE:
        raise _DOOR.refused(
            "edge_lumen",
            f"at least {_THINNEST_AT_THE_EDGE:g}: a line keeps a tenth of its lumen",
            rule.edge_lumen,
        )
    if 0.0 < as_float(rule.dive_every) < cell:
        raise _DOOR.refused(
            "dive_every",
            f"0 or at least one cell ('cell', {rule.cell!r} mm)",
            rule.dive_every,
        )
    if 0.0 < as_float(rule.gap) < _LEAST_GAP:
        raise _DOOR.refused(
            "gap", f"0 or at least {_LEAST_GAP:g} of the distance of the lines", rule.gap
        )
    if 0.0 < as_float(rule.gap_most) < _LEAST_RADIUS_OF_A_GAP:
        raise _DOOR.refused(
            "gap_most", f"0 or at least {_LEAST_RADIUS_OF_A_GAP:g} mm", rule.gap_most
        )
    closest = max(closest * math.exp(2.0 * rule.steer_uneven), as_float(rule.steer_edge))
    if closest * off > 600.0:
        raise _DOOR.refused(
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
        Whether a capillary goes on from the node, as from the end of a branch, unless
        something is joined to it there (truth values): to what lies ahead of it, or, from a
        node without a direction, to the nearest line on any side. Without it none does.
    ``parent``
        The bank at the other end of the piece of its vessel that ends at the node, on the
        side of the root, and -1 where the node has none: the pieces of the vessels, which no
        straight way of the bed crosses. Without it none of them is known.
    ``free``
        How far beyond its wall the node keeps the bed free of lines, mm; 0 where it keeps
        them no farther away than the strip in which a line is cut before a vessel. Where it
        is more than that strip a line ends at the border of the free zone, in the open, and
        nothing of the bed stands on the node. Without it no node has such a zone.
    """

    x: np.ndarray
    y: np.ndarray
    radius: np.ndarray
    depth: np.ndarray
    vtype: np.ndarray
    along_x: np.ndarray
    along_y: np.ndarray
    tip: np.ndarray | None = None
    parent: np.ndarray | None = None
    free: np.ndarray | None = None

    def __post_init__(self) -> None:
        without = {"tip": False, "parent": _NONE, "free": 0.0}
        for name, value in without.items():
            if getattr(self, name) is None:
                object.__setattr__(self, name, np.full(np.shape(self.x), value))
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
        parent = columns["parent"]
        if not (
            np.isin(parent, np.arange(_NONE, len(parent)))
            & (parent != np.arange(len(parent)))
        ).all():
            raise ValueError(
                "Entry 'parent' of the banks of a bed in lines names another bank for every "
                f"node, 0 to {len(parent) - 1}, or none (-1); some of those given do not."
            )
        kinds = {"vtype": np.int64, "tip": np.bool_, "parent": np.int64}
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
        if not (self.free >= 0.0).all():
            raise ValueError(
                "Entry 'free' of the banks of a bed in lines is a length of 0 mm or more for "
                f"every node; the least that was given is {self.free.min()}."
            )

    def taken(self, which: np.ndarray) -> "Banks":
        """Some of the banks, those that are marked or those of a list of numbers in its
        order; one whose parent is not among them has none."""
        held = {e.name: getattr(self, e.name)[which] for e in dataclasses.fields(self)}
        number = np.full(len(self.x), _NONE, dtype=np.int64)
        number[which] = np.arange(len(held["parent"]))
        held["parent"] = np.where(held["parent"] >= 0, number[held["parent"]], _NONE)
        return Banks(**held)

    def and_those(self, others: "Banks") -> "Banks":
        """The banks with others behind them."""
        held = {
            e.name: np.r_[getattr(self, e.name), getattr(others, e.name)]
            for e in dataclasses.fields(self)
        }
        hangs = np.flatnonzero(others.parent >= 0)
        held["parent"][len(self.x) + hangs] += len(self.x)
        return Banks(**held)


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
        numbers = tuple(as_float(value) for value in box)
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
        raise _DOOR.refused(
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
    """The walls of the marked ones of a set of banks: how far places lie beyond them.

    The nearest wall of a place is the one that is left when its radius is taken off the
    distance of every axis and the least of these is taken, which need not be the wall of the
    nearest axis: a wide vessel comes before a finer one that runs beside it. Of two walls
    that lie equally near that of the bank with the smaller x counts, then y, then radius, so
    that the order of the banks says nothing.
    """

    def __init__(self, banks: Banks, which: np.ndarray) -> None:
        ids = np.flatnonzero(which)
        self.ids = ids[np.lexsort((banks.radius[ids], banks.y[ids], banks.x[ids]))]
        self.x, self.y = banks.x[self.ids], banks.y[self.ids]
        self.radius = banks.radius[self.ids]
        self.tree = cKDTree(np.column_stack([self.x, self.y])) if len(ids) else None
        self.widest = float(self.radius.max()) if len(ids) else 0.0

    def nearest(
        self, x: np.ndarray, y: np.ndarray, within: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """How far places lie beyond the nearest wall (0 inside a lumen, ``within`` where
        no wall lies nearer than that) and the bank that has it (-1 for none).

        The places are asked square by square of 0.08 mm. The wall of the axis that is the
        nearest to the middle of a square bounds how far any place in it can lie from its
        nearest wall, and so which banks can have that wall; of these every place takes the
        least.
        """
        shape, x, y = np.shape(x), np.ravel(x), np.ravel(y)
        beyond = np.full(len(x), float(within))
        bank = np.full(len(x), _NONE, dtype=np.int64)
        if self.tree is None or not len(x):
            return beyond.reshape(shape), bank.reshape(shape)
        i, j = (np.floor(v / _SQUARE).astype(np.int64) for v in (x, y))
        order = np.lexsort((j, i))
        new = (np.diff(i[order]) != 0) | (np.diff(j[order]) != 0)
        begins = np.r_[0, np.flatnonzero(new) + 1, len(order)]
        first = order[begins[:-1]]
        middle = _SQUARE * (np.column_stack([i[first], j[first]]) + 0.5)
        half = 0.7072 * _SQUARE  # from the middle of a square to its corner, and a little
        away, near = self.tree.query(middle, distance_upper_bound=within + self.widest + half)
        has = np.flatnonzero(np.isfinite(away))
        most = np.minimum(away[has] - self.radius[near[has]] + half, within) + half
        for k in range(0, len(has), _SQUARES_AT_ONCE):
            squares, farthest = has[k : k + _SQUARES_AT_ONCE], most[k : k + _SQUARES_AT_ONCE]
            about = self.tree.query_ball_point(
                middle[squares], farthest + self.widest, return_sorted=True
            )
            for square, far, banks in zip(squares.tolist(), farthest.tolist(), about):
                found = np.array(banks, dtype=np.int64)
                found = found[self._beyond(*middle[square][:, None], found)[0] <= far]
                if len(found):
                    places = order[begins[square] : begins[square + 1]]
                    off = self._beyond(x[places], y[places], found)
                    least = off.argmin(axis=1)
                    beyond[places] = off[np.arange(len(places)), least]
                    bank[places] = self.ids[found[least]]
        none = beyond >= within
        beyond[none], bank[none] = within, _NONE
        return np.maximum(beyond, 0.0).reshape(shape), bank.reshape(shape)

    def _beyond(self, x: np.ndarray, y: np.ndarray, banks: np.ndarray) -> np.ndarray:
        """How far every one of some places lies beyond the wall of every one of some banks,
        below 0 inside its lumen: a table of the places by the banks."""
        to_x, to_y = x[:, None] - self.x[banks], y[:, None] - self.y[banks]
        return np.sqrt(to_x * to_x + to_y * to_y) - self.radius[banks]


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
    to_artery: np.ndarray, to_vein: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The unit vector from the arteries towards the veins at the cells of a lattice, of how
    far these lie beyond the nearest wall of each kind: along the gradient of
    dV / (dA + dV), 0 and 0 where that has none."""
    level = (to_vein + 1e-6) / (to_artery + to_vein + 2e-6)
    grad_x, grad_y = np.gradient(ndimage.gaussian_filter(level, 0.75, truncate=4.0))
    size = np.hypot(grad_x, grad_y)
    has = size > 1e-9
    size = np.maximum(size, 1e-9)
    return np.where(has, grad_x / size, 0.0), np.where(has, grad_y / size, 0.0)


def _between_the_vessels(
    guides: Banks, x: np.ndarray, y: np.ndarray, rule: Rule
) -> tuple[np.ndarray, np.ndarray]:
    """The direction of the lines between the vessels, as exp(2 i angle) in the cells of a
    lattice and 0 where there is none, and which of the cells lie in a vessel.

    Within ``_LEAVES_WITHIN`` of a wall the way away from it goes over to the way between
    an artery and a vein, taken in the sense that leads away from the wall. To it comes the
    part along the vessel, towards its tip, that the slant of the rule gives.
    """
    if not len(guides.x):
        return np.zeros(x.shape, dtype=np.complex128), np.zeros(x.shape, dtype=bool)
    to_artery, artery = _Walls(guides, guides.vtype == ARTERY).nearest(x, y, rule.sight)
    to_vein, vein = _Walls(guides, guides.vtype == VEIN).nearest(x, y, rule.sight)
    grad_x, grad_y = _from_artery_to_vein(to_artery, to_vein)
    beyond = np.minimum(to_artery, to_vein)
    bank = np.where(to_artery <= to_vein, artery, vein)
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
    way, wall = _between_the_vessels(guides, x, y, rule)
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


@dataclass(frozen=True, eq=False)
class _Edge:
    """The inner edge of a bed in the cells of the fine lattice."""

    # mm outside the edge, below 0 inside it
    outside: np.ndarray
    # the share of what holds at the edge, 1 there and fading over edge_between_mm
    share: np.ndarray


def _angles(
    key: np.uint64,
    guides: Banks,
    coarse: _Lattice,
    fine: _Lattice,
    outside: Field | None,
    edge: _Edge | None,
    flow: downhill.Flow | None,
    rule: Rule,
    veins: Banks | None = None,
    ways: downhill.Rule | None = None,
) -> np.ndarray:
    """The angle of the lines in the cells of the fine lattice (radians, from +x towards
    +y): that of the directions, or of the way on which the bed drains where it has one, and
    what they stray from it over a long way and over a short one. Of both strayings the share
    ``edge_calm`` is missing at the inner edge, and less of them outside it, by a bell of
    ``edge_calm_mm``. A bed that is told the ``veins`` to which it drains, and by which numbers,
    keeps to its ways about their feet alone: every foot holds the lines over a way of its own,
    and beyond it they have the directions of a bed without ways, which stray by ``free_deg``
    more, turned downhill (``downhill.let_go``)."""
    own = _on_the_fine(_directions(key, guides, coarse, outside, rule), coarse, fine)
    strays = np.ones(fine.shape)
    if edge is not None and rule.edge_calm > 0.0:
        beyond = np.maximum(edge.outside, 0.0) / rule.edge_calm_mm
        strays = 1.0 - rule.edge_calm * np.exp(-(beyond**2))
    wander = strays * math.radians(rule.wander_deg)
    wander = wander * _noise_over(key, "line_wander", rule.wander_lengths, fine)
    wiggle = strays * math.radians(rule.wiggle_deg)
    wiggle = wiggle * _noise_over(key, "line_wiggle", rule.wiggle_lengths, fine)
    if flow is None:
        return own + wander + wiggle
    angle = np.where(flow.runs, flow.angle, own) + wander + wiggle
    if veins is None or ways is None or ways.free == 0.0:
        return angle
    feet = veins.parent < 0
    x, y = veins.x[feet], veins.y[feet]
    of_foot = tissue.hash01(key, tissue.STREAMS["way_hold"], *tissue.cell_names(x, y))
    more = math.radians(ways.free_deg) * _noise_over(key, "way_free", ways.free_lengths, fine)
    out = downhill.out_of_hold(*fine.centres(), x, y, of_foot, ways)
    return downhill.let_go(flow, angle, own + wander + wiggle + more, out, ways)


# ----------------------------------------------------------------------------------
# the lines: how far apart, how closely they keep to their directions, and the ridges
# ----------------------------------------------------------------------------------
def _edge_of(outside: Field | None, grid: _Lattice, rule: Rule) -> _Edge | None:
    """The inner edge in the cells of a lattice, None for a bed that has none there."""
    if outside is None:
        return None
    beyond = outside(*grid.centres())
    share = np.exp(-((np.maximum(beyond, 0.0) / rule.edge_between_mm) ** 2))
    return _Edge(beyond, share)


def _asked_apart(asked: np.ndarray, patch: np.ndarray, rule: Rule) -> np.ndarray:
    """How far from each other (mm) lines have to lie to hold what is ``asked`` for: ``amount``
    over it, uneven from place to place by a noise ``patch``."""
    return rule.amount / np.maximum(asked, _LEAST_ASKED) * np.exp(rule.uneven * patch)


def _distances(
    key: np.uint64, grid: _Lattice, length: Field, edge: _Edge | None, rule: Rule
) -> np.ndarray:
    """How far the lines lie from each other in the cells of a lattice (mm): ``amount`` over
    the length that is asked for, uneven from place to place, held within ``between``, and
    at the inner edge ``edge_between``, uneven by half as much. On the sides of the edge that
    the lines do not follow they lie closer there, by ``edge_sides`` of 0.35 of that."""
    x, y = grid.centres()
    patch = _noise_over(key, "line_patch", rule.uneven_lengths, grid)
    between = _asked_apart(length(x, y), patch, rule)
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


def _strip(
    key: np.uint64,
    x: np.ndarray,
    y: np.ndarray,
    banks: Banks,
    bank: np.ndarray,
    rule: Rule,
) -> np.ndarray:
    """How far beyond the wall of a ``bank`` lines are cut at places (mm): farther before an
    artery than before a vein or a vessel that is neither, uneven from place to place, and no
    farther than ``beyond_lumens`` lumens of that vessel."""
    strip = np.where(banks.vtype[bank] == ARTERY, rule.beyond_artery, rule.beyond_vein)
    if rule.beyond_uneven > 0.0:
        wave = _noise(key, "line_beyond", rule.beyond_lengths, x, y)
        strip = strip * np.exp(rule.beyond_uneven * wave)
    return np.minimum(strip, 2.0 * rule.beyond_lumens * banks.radius[bank])


def _cut_before_the_vessels(
    key: np.uint64,
    line: np.ndarray,
    grid: _Lattice,
    banks: Banks,
    walls: _Walls,
    rule: Rule,
) -> tuple[np.ndarray, np.ndarray]:
    """The cells of a lattice in which a line may run on, of those that a ``line`` runs
    through, and for the others of them the bank on which a line stands that is cut there (-1
    for none, and in every other cell).

    A cell is closed within the strip before its nearest wall (:func:`_strip`); a line that
    is cut there stands on that bank. It is closed as well where it lies in the free zone of
    any bank (``Banks.free``), whichever wall is the nearest. A line that comes to the free
    zone of a bank before it comes to a strip stands on nothing, and neither does one in the
    strip of a bank whose free zone is the wider."""
    open_, stands_on = line.copy(), np.full(line.shape, _NONE, dtype=np.int64)
    i, j = np.nonzero(line)
    if not len(i) or not len(banks.x):
        return open_, stands_on
    x, y = grid.side * (i + grid.i0 + 0.5), grid.side * (j + grid.j0 + 0.5)
    widest = max(rule.beyond_artery, rule.beyond_vein) * math.exp(2.0 * rule.beyond_uneven)
    beyond, bank = walls.nearest(x, y, widest)
    at = np.maximum(bank, 0)
    strip = _strip(key, x, y, banks, at, rule)
    in_the_strip = (bank >= 0) & (beyond <= strip)
    zones = dataclasses.replace(banks, radius=banks.radius + banks.free)
    _, in_a_zone = _Walls(zones, banks.free > 0.0).nearest(x, y, 0.0)
    open_[i, j] = ~in_the_strip & (in_a_zone < 0)
    stands_on[i, j] = np.where(in_the_strip & (banks.free[at] <= strip), bank, _NONE)
    return open_, stands_on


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


def _traced(
    line: np.ndarray,
    open_: np.ndarray,
    stands_on: np.ndarray,
    banks: Banks,
    grid: _Lattice,
) -> _Lines:
    """The lines as a graph of the cells that they run through, cut at what is not open.

    A cell from which a line runs on into a cell that is closed stands on the bank that
    ``stands_on`` has there, if it has one; of two such cells the bank whose wall is the
    nearer one counts. Two cells that touch at a corner are joined where no third joins them.
    """
    inside = line & open_
    number = np.full(line.shape, _NONE, dtype=np.int64)
    number[inside] = np.arange(int(inside.sum()))
    i, j = np.nonzero(inside)
    x, y = grid.side * (i + grid.i0 + 0.5), grid.side * (j + grid.j0 + 0.5)
    first, second, cut, on = [], [], [], []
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
        for mine, bank in ((a, stands_on[two][touch]), (b, stands_on[one][touch])):
            here = (mine >= 0) & (bank >= 0)
            cut.append(mine[here])
            on.append(bank[here])
    foot = np.full(len(x), _NONE, dtype=np.int64)
    node, bank = np.concatenate(cut), np.concatenate(on)
    off = np.hypot(x[node] - banks.x[bank], y[node] - banks.y[bank]) - banks.radius[bank]
    # the nearest is written last
    by = np.lexsort((-banks.y[bank], -banks.x[bank], -off, node))
    foot[node[by]] = bank[by]
    return _Lines(x=x, y=y, a=np.concatenate(first), b=np.concatenate(second), foot=foot)


def _without_the_short(lines: _Lines, shortest: float) -> None:
    """Take the lines that are joined to each other and shorter together than ``shortest``,
    those that stand on a vessel among them."""
    parts, part = _joined_parts(lines)
    of_part = np.bincount(part[lines.a], weights=lines.lengths(), minlength=parts)
    lines.keep(of_part[part] >= shortest)


def _too_close(
    key: np.uint64, lines: _Lines, length: Field, thins: Field | None, rule: Rule
) -> np.ndarray:
    """The share of the lines at the middle of every piece that stands beyond what is asked
    for (:func:`_beyond_what_is_asked`)."""
    x = 0.5 * (lines.x[lines.a] + lines.x[lines.b])
    y = 0.5 * (lines.y[lines.a] + lines.y[lines.b])
    return _beyond_what_is_asked(key, x, y, length, thins, rule)


def _beyond_what_is_asked(
    key: np.uint64,
    x: np.ndarray,
    y: np.ndarray,
    length: Field,
    thins: Field | None,
    rule: Rule,
) -> np.ndarray:
    """The share of the lines at places that stands beyond what is asked for, because lines
    lie no farther from each other than the greater of ``between``: 1 less that distance over
    the one at which they would hold what is asked; 0 where they lie as far apart as they
    have to, and where the bed does not thin out (``thins``)."""
    share = np.zeros(len(x))
    if thins is None or not len(x):
        return share
    some = np.flatnonzero(thins(x, y))
    x, y = x[some], y[some]
    apart = _asked_apart(
        length(x, y), _noise(key, "line_patch", rule.uneven_lengths, x, y), rule
    )
    share[some] = np.maximum(1.0 - rule.between[1] / apart, 0.0)
    return share


def _without_the_left_out(
    lines: _Lines, key: np.uint64, share: float, longest: float, too_close: np.ndarray
) -> int:
    """Leave out a share of the lines between two junctions or feet, by a hash of the least
    name of their pieces, but none that is longer than ``longest`` mm (0: whatever its
    length); how many went. Whatever its length one goes, by the same hash, with the share
    ``too_close``, the mean over its pieces, which has one entry for each. A junction at which
    another line ends stays."""
    if not len(lines.a) or not (share > 0.0 or too_close.any()):
        return 0
    strand, strands, _, _, _ = beds.chains(len(lines.x), lines.a, lines.b, lines.foot >= 0)
    middle_x = 0.5 * (lines.x[lines.a] + lines.x[lines.b])
    middle_y = 0.5 * (lines.y[lines.a] + lines.y[lines.b])
    stream = tissue.STREAMS["line_left_out"]
    name = tissue.hash_u64(key, stream, *tissue.cell_names(middle_x, middle_y))
    least = np.full(strands, np.iinfo(np.uint64).max, dtype=np.uint64)
    np.minimum.at(least, strand, name)
    chance = tissue.hash01(least, stream, np.int64(1))
    goes = chance < share
    if longest > 0.0:
        goes &= np.bincount(strand, weights=lines.lengths(), minlength=strands) <= longest
    pieces = np.bincount(strand, minlength=strands)
    goes |= chance < np.bincount(strand, weights=too_close, minlength=strands) / pieces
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


def _sides(begin: np.ndarray, end: np.ndarray, at: np.ndarray) -> np.ndarray:
    """On which side of the line through ``begin`` and ``end`` places lie, 1 or -1, and 0 for
    one that lies on it; the last axis is x and y."""
    way_x, way_y = end[..., 0] - begin[..., 0], end[..., 1] - begin[..., 1]
    off = way_x * (at[..., 1] - begin[..., 1]) - way_y * (at[..., 0] - begin[..., 0])
    return np.where(np.abs(off) <= _ON_IT * np.hypot(way_x, way_y), 0.0, np.sign(off))


def _cross(
    begin: np.ndarray, end: np.ndarray, first: np.ndarray, last: np.ndarray
) -> np.ndarray:
    """Whether straight ways from ``begin`` to ``end`` cross pieces from ``first`` to
    ``last``, or touch them: whether the two have a place in common. A way that begins or ends
    at an end of a piece does not cross it. The places of ends that nothing has drawn aside
    are those of cells, and one of them can lie on the way between two others."""
    low = np.maximum(np.minimum(begin, end), np.minimum(first, last))
    high = np.minimum(np.maximum(begin, end), np.maximum(first, last))
    meet = (low <= high + _ON_IT).all(axis=-1)
    meet &= _sides(begin, end, first) * _sides(begin, end, last) <= 0.0
    meet &= _sides(first, last, begin) * _sides(first, last, end) <= 0.0
    for one in (begin, end):
        for other in (first, last):
            meet &= (one != other).any(axis=-1)
    return meet


# What one end, one branch or one part of the lines asks for: the places (n, 2) at which its
# ways begin and end, and what each of them costs, infinite where it is none.
_Ways = tuple[np.ndarray, np.ndarray, np.ndarray]


class _NewWays:
    """The straight ways that are laid one after the other, none longer than ``longest``,
    to be asked whether another crosses one of them. A way is found by the cells of a
    lattice, as wide as the longest is long, that the box about it touches."""

    def __init__(self, longest: float) -> None:
        self._side = longest + 4.0 * _ON_IT
        self._cells: dict[tuple[int, int], list[int]] = {}
        self._begin: list[np.ndarray] = []
        self._end: list[np.ndarray] = []

    def _touched(self, begin: np.ndarray, end: np.ndarray) -> list[tuple[int, int]]:
        """The cells that the box about a way touches, a hair wider than the way."""
        low, high = (
            np.minimum(begin, end) - 2.0 * _ON_IT,
            np.maximum(begin, end) + 2.0 * _ON_IT,
        )
        (i0, j0), (i1, j1) = (np.floor(v / self._side).astype(np.int64) for v in (low, high))
        return [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]

    def crossed_by(self, begin: np.ndarray, end: np.ndarray) -> bool:
        """Whether a way crosses one of those that were laid."""
        near = {k for cell in self._touched(begin, end) for k in self._cells.get(cell, ())}
        if not near:
            return False
        others = [np.array([ends[k] for k in near]) for ends in (self._begin, self._end)]
        return bool(_cross(begin, end, *others).any())

    def add(self, begin: np.ndarray, end: np.ndarray) -> None:
        """Lay one more."""
        for cell in self._touched(begin, end):
            self._cells.setdefault(cell, []).append(len(self._begin))
        self._begin.append(begin)
        self._end.append(end)

    def ends(self) -> tuple[np.ndarray, np.ndarray]:
        """The places (n, 2) at which the ways begin and end, in the order of their laying."""
        begin, end = (np.array(ends).reshape(-1, 2) for ends in (self._begin, self._end))
        return begin, end


class _Standing:
    """The straight pieces that stand in the plane of a bed, across which no way is laid.

    Depth says nothing here: no way passes over or under a vessel. ``kept_from_crossing``
    counts those who asked for a way and did not get the one that costs them least, because
    it crosses a piece.
    """

    def __init__(self, begin: np.ndarray, end: np.ndarray) -> None:
        """``begin`` and ``end`` are the places (n, 2) of the two ends of every piece."""
        self._begin, self._end = np.zeros((0, 2)), np.zeros((0, 2))
        self.kept_from_crossing = 0
        self._add(begin, end)

    @classmethod
    def of(cls, lines: _Lines, banks: Banks, links: pd.DataFrame) -> "_Standing":
        """The pieces of the vessels, the vessels that were laid between places, the pieces
        of the lines and those from their feet to the vessels."""
        bank, node = np.column_stack([banks.x, banks.y]), np.column_stack([lines.x, lines.y])
        vessel, foot = np.flatnonzero(banks.parent >= 0), np.flatnonzero(lines.foot >= 0)
        a, b = (links[column].to_numpy(np.int64) for column in ("a", "b"))
        return cls(
            np.vstack([bank[vessel], bank[a], node[lines.a], node[foot]]),
            np.vstack(
                [bank[banks.parent[vessel]], bank[b], node[lines.b], bank[lines.foot[foot]]]
            ),
        )

    def _add(self, begin: np.ndarray, end: np.ndarray) -> None:
        """Let more pieces stand."""
        self._begin = np.vstack([self._begin, begin])
        self._end = np.vstack([self._end, end])
        # a piece is found by the middles of its parts, which are short
        long = np.hypot(*(self._end - self._begin).T)
        parts = np.maximum(np.ceil(long / _PART), 1.0).astype(np.int64)
        self._piece = np.repeat(np.arange(len(parts)), parts)
        number = np.arange(len(self._piece)) - (np.cumsum(parts) - parts)[self._piece]
        share = ((number + 0.5) / parts[self._piece])[:, None]
        self._tree = cKDTree(
            (1.0 - share) * self._begin[self._piece] + share * self._end[self._piece]
        )

    def _crossed(self, begin: np.ndarray, end: np.ndarray) -> np.ndarray:
        """Which of the ways from ``begin`` to ``end`` (n, 2) cross a piece. No way asks for
        another. They are looked at in lots that have ``_PARTS_AT_ONCE`` parts of pieces near
        them, but for those of the last way of a lot: so the many ways, and the long ones, that
        the gaps of a bed ask for take no more memory than that number of parts."""
        middle = 0.5 * (begin + end)
        reach = 0.5 * (np.hypot(*(end - begin).T) + _PART) + 2.0 * _ON_IT
        first = np.zeros(1, dtype=np.int64)
        if len(begin) > 1:
            many = self._tree.query_ball_point(middle, reach, return_length=True)
            lot = (np.cumsum(many) - many) // _PARTS_AT_ONCE
            first = np.flatnonzero(np.r_[True, lot[1:] != lot[:-1]])
        crosses = np.zeros(len(begin), dtype=bool)
        for at, up_to in zip(first, np.r_[first[1:], len(begin)]):
            found = self._tree.query_ball_point(middle[at:up_to], reach[at:up_to])
            way = at + np.repeat(np.arange(up_to - at), [len(one) for one in found])
            piece = self._piece[
                np.fromiter((k for one in found for k in one), np.int64, len(way))
            ]
            hit = _cross(begin[way], end[way], self._begin[piece], self._end[piece])
            crosses[way[hit]] = True
        return crosses

    def _first_free(self, ways: list[_Ways], order: list[np.ndarray]) -> list[int]:
        """For everyone who asks, the place in the ``order`` of its ways of the first that
        crosses no piece, which is their number where every one crosses one."""
        at, many = [0] * len(ways), 1
        asks = [k for k, those in enumerate(order) if len(those)]
        while asks:
            those = [order[k][at[k] : at[k] + many] for k in asks]
            begin, end = (
                np.vstack([ways[k][which][some] for k, some in zip(asks, those)])
                for which in (0, 1)
            )
            crossed = np.split(
                self._crossed(begin, end), np.cumsum([len(some) for some in those])[:-1]
            )
            goes_on = []
            for k, hit in zip(asks, crossed):
                at[k] += int(np.argmin(hit)) if not hit.all() else len(hit)
                if hit.all() and at[k] < len(order[k]):
                    goes_on.append(k)
            asks, many = goes_on, 4 * many
        return at

    def lay(self, ways: list[_Ways]) -> list[int]:
        """Lay for everyone who asks, one after the other, the way of the least cost that
        crosses no piece, those among them that were laid before it: the number of the way
        among its own, -1 where every one crosses a piece. Of two ways that cost the same
        the first counts."""
        order = [
            np.argsort(cost, kind="stable")[: int(np.isfinite(cost).sum())]
            for _, _, cost in ways
        ]
        first = self._first_free(ways, order)
        long = [
            np.hypot(*(end - begin)[those].T).max(initial=0.0)
            for (begin, end, _), those in zip(ways, order)
        ]
        new, laid = _NewWays(float(max(long, default=0.0))), []
        for (begin, end, _), those, at in zip(ways, order, first):
            way = _NONE
            for place in range(at, len(those)):
                one, other = begin[those[place]], end[those[place]]
                if new.crossed_by(one, other):
                    continue
                if place == at or not self._crossed(one[None], other[None])[0]:
                    way = int(those[place])
                    new.add(one, other)
                    break
            self.kept_from_crossing += len(those) > 0 and way != those[0]
            laid.append(way)
        self._add(*new.ends())
        return laid


def _headings(lines: _Lines, nodes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The unit vector in which a line runs on at every end among ``nodes``, 0 and 0 for a
    node without a piece."""
    before = lines.neighbour(nodes)
    has = before >= 0
    head_x = np.where(has, lines.x[nodes] - lines.x[np.maximum(before, 0)], 0.0)
    head_y = np.where(has, lines.y[nodes] - lines.y[np.maximum(before, 0)], 0.0)
    size = np.maximum(np.hypot(head_x, head_y), 1e-9)
    return head_x / size, head_y / size


def _ends_go_on(
    lines: _Lines, standing: _Standing, key: np.uint64, below: np.ndarray, rule: Rule
) -> int:
    """Let ends in the open go on to a line that is near and ahead of them; how many did.

    ``below`` says of every node whether a bed lies below it. An end above such a bed goes
    on with the chance ``join_share`` to a line within ``join_mm``. Where no bed lies below
    every end goes on, to a line within ``rung_mm`` where that is farther, and also to one
    that lies a little behind it (not where ``rung_mm`` is 0). Of the nodes of other lines
    the nearest is taken to which the way crosses nothing that stands, where a way aside
    counts as longer: one square to the direction of the end by 0.6 of its length, or by
    ``rung_aside`` where no bed lies below. The ends are asked in the order of their cells.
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
    asks, ways = [], []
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
        asks.append((end, found))
        ways.append((np.broadcast_to(places[end], (len(found), 2)), places[found], cost))
    went = [
        (end, found[way]) for (end, found), way in zip(asks, standing.lay(ways)) if way >= 0
    ]
    lines.add(*np.array(went, dtype=np.int64).reshape(-1, 2).T)
    # two ends that went on to each other are one piece
    low, high = np.minimum(lines.a, lines.b), np.maximum(lines.a, lines.b)
    _, once = np.unique(low * len(lines.x) + high, return_index=True)
    once = np.sort(once)
    lines.a, lines.b = lines.a[once], lines.b[once]
    return len(went)


@dataclass(frozen=True, eq=False)
class _Ground:
    """What a bed is told of its lattice: how far the lines are to lie from each other in
    every cell (mm) but for what the inner edge of the bed makes of that, how far they would
    if they brought all that the bed is asked for, its branches nothing (0 where that is not
    told), and how far a cell lies outside that edge (mm, infinite in a bed without one), 0
    where no line may stand."""

    lattice: _Lattice
    between: np.ndarray
    alone: np.ndarray
    outside: np.ndarray


def _everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """True at every place."""
    return np.ones(len(x), dtype=bool)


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
    whole: Field | None,
    rule: Rule,
    veins: Banks | None,
    ways: downhill.Rule | None,
) -> tuple[_Lines, _Ground]:
    """The lines of a bed as they are found on its lattice, cut before the vessels:
    directions, distances, filtered noise, ridges and their middles. Where the bed drains to
    ``veins`` by the numbers ``ways``, a line is a way through which enough of it drains. With
    the lines the ground on which they were found."""
    edge, flow = _edge_of(outside, fine, rule), None
    if veins is not None and ways is not None:
        at = (fine.side, (fine.i0, fine.j0), fine.shape, veins.x, veins.y, veins.parent)
        flow = downhill.towards_the_feet(*at, outside, ways)
    angle = _angles(key, guides, coarse, fine, outside, edge, flow, rule, veins, ways)
    between = _distances(key, fine, length, edge, rule)
    beyond, _ = walls.nearest(*fine.centres(), 4 * rule.steer_wall_mm)
    steer = _steering(key, fine, beyond, edge, rule)
    if flow is not None:
        steer = np.where(flow.runs, rule.steer, steer)
    height = _heights(key, fine, angle, between, steer, rule)
    allowed = stands(*fine.centres())
    if edge is not None:
        allowed = allowed & (edge.outside > 0.0)
    line = (height > rule.level) & allowed
    if flow is not None and ways is not None:
        off = None if edge is None else edge.outside
        way = downhill.streams(flow, angle, height, allowed, fine.side, ways, off)
        line = np.where(flow.drains, way, line)
    line = skeletonize(line)
    open_, stands_on = _cut_before_the_vessels(key, line, fine, banks, walls, rule)
    far_in = np.full(fine.shape, np.inf) if edge is None else edge.outside
    usual = between if edge is None else _distances(key, fine, length, None, rule)
    alone = np.zeros(fine.shape)
    if whole is not None:
        alone = _asked_apart(whole(*fine.centres()), alone, rule)
    ground = _Ground(fine, usual, alone, np.where(allowed, far_in, 0.0))
    return _traced(line, open_, stands_on, banks, fine), ground


# ----------------------------------------------------------------------------------
# where the lines stand, and how the blood gets through them
# ----------------------------------------------------------------------------------
def _bear_lines(key: np.uint64, banks: Banks, rule: Rule) -> np.ndarray:
    """Which of the banks a line can stand on: those whose free zone (``Banks.free``) is no
    wider than the strip in which lines are cut before a vessel at the place of the bank."""
    some = np.arange(len(banks.x))
    return banks.free <= _strip(key, banks.x, banks.y, banks, some, rule)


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
    standing: _Standing,
    banks: Banks,
    bears: np.ndarray,
    feet: np.ndarray,
    on_bank: np.ndarray,
    links: pd.DataFrame,
    rule: Rule,
) -> _FromTips:
    """Capillaries that go on from the ends of branches to what lies ahead of them.

    From every bank at which a branch ends (``Banks.tip``) one goes to a node of a line, or
    to a bank of another kind of vessel on which a line can stand (``bears``), that lies
    within ``tip_mm`` and no more than 60 degrees aside of the branch: to the nearest to which
    the way crosses nothing that stands, where a way square to the branch counts as longer by
    ``tip_aside`` of its length; of a line and a vessel that count alike to the line. From a
    bank without a direction one goes to a line alone, whatever side that lies on, as if it
    lay ahead. An end has none that is joined to something already: one at which a vessel of
    ``links`` ends that is no piece of its branch, and one on which a line stands ahead of
    it. ``feet`` are the nodes of lines that stand on the banks ``on_bank``. The ends are
    asked in the order of the banks' places."""
    ends = np.flatnonzero(banks.tip)
    has_way = (banks.along_x != 0.0) | (banks.along_y != 0.0)
    asks, ways = [], []
    if rule.tip_mm > 0.0 and len(ends):
        places = (
            np.column_stack([lines.x, lines.y]),
            np.column_stack([banks.x, banks.y]),
        )
        to = places[0][feet] - places[1][on_bank]
        far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
        ahead = (to[:, 0] * banks.along_x[on_bank] + to[:, 1] * banks.along_y[on_bank]) / far
        joined = np.zeros(len(banks.x), dtype=bool)
        joined[on_bank[(ahead >= _MET_AHEAD) | ~has_way[on_bank]]] = True
        a, b = (links[end].to_numpy(np.int64) for end in ("a", "b"))
        of_others = (banks.parent[a] != b) & (banks.parent[b] != a)
        joined[a[of_others]] = joined[b[of_others]] = True
        ends = ends[~joined[ends]]
        ends = ends[np.lexsort((banks.y[ends], banks.x[ends]))]
        near = [cKDTree(at).query_ball_point(places[1][ends], rule.tip_mm) for at in places]
        for end, of_lines, of_banks in zip(ends.tolist(), *near):
            nodes = np.array(sorted(of_lines), dtype=np.int64)
            some = np.array(sorted(of_banks) if has_way[end] else (), dtype=np.int64)
            some = some[bears[some] & (banks.vtype[some] != banks.vtype[end])]
            at = np.vstack([places[0][nodes], places[1][some]])
            to = at - places[1][end]
            far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
            ahead = (to[:, 0] * banks.along_x[end] + to[:, 1] * banks.along_y[end]) / far
            ahead = ahead if has_way[end] else np.ones(len(far))
            cost = far * (1.0 + rule.tip_aside * (1.0 - ahead))
            cost = np.where(ahead >= _AHEAD_OF_A_TIP, cost, np.inf)
            asks.append((end, nodes, some))
            ways.append((np.broadcast_to(places[1][end], at.shape), at, cost))
    to_nodes, to_banks = [], []
    for (end, nodes, some), way in zip(asks, standing.lay(ways)):
        if 0 <= way < len(nodes):
            to_nodes.append((nodes[way], end))
        elif way >= 0:
            to_banks.append((some[way - len(nodes)], end))
    node, to_node_from = np.array(to_nodes, dtype=np.int64).reshape(-1, 2).T
    bank, to_bank_from = np.array(to_banks, dtype=np.int64).reshape(-1, 2).T
    return _FromTips(node, to_node_from, bank, to_bank_from)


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
    standing: _Standing,
    stands_on: np.ndarray,
    below: np.ndarray,
    banks: Banks,
    bears: np.ndarray,
    within: float,
    aside: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Ties for lines through which no blood can run: those that are joined to each other,
    stand on arteries alone or on veins alone and have no node above a bed below.

    Such lines get one tie, from a node of theirs to a vessel of the other kind, to a vessel
    that is neither or to a line of others that are not in that state, no longer than
    ``within``; of the vessels those count on which a line can stand (``bears``). Of all such
    ways that cross nothing that stands the shortest is taken, where one that is square to
    the line on which it begins counts as longer by ``aside`` of its length, and by as much
    again where it comes to a line square to that one: so a tie runs along the lines rather
    than from one to the next. The lines are asked in the order of their first cells.
    ``stands_on`` is the bank on which every node stands (-1 for none), ``below`` whether a
    bed lies below it. Returned are the nodes that are tied, the bank at the other end (-1
    where that is a line) and the node of the line there (-1 where it is a bank).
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
    due = np.flatnonzero(~whole & (on_artery | on_vein))
    at, walls = np.column_stack([lines.x, lines.y]), np.column_stack([banks.x, banks.y])
    along = np.column_stack(_ways_of_the_nodes(lines))

    def ends(places: np.ndarray, marked: np.ndarray) -> tuple[np.ndarray, cKDTree]:
        """The marked ones of some places, and a tree to search them."""
        ids = np.flatnonzero(marked)
        return ids, cKDTree(places[ids].reshape(-1, 2))

    # what a line on an artery and one on a vein can be tied to
    of_others = ends(at, whole[part])
    of_banks = {
        one: ends(walls, bears & (banks.vtype != one)) for one in (ARTERY, VEIN) if len(due)
    }
    members = np.split(np.argsort(part, kind="stable"), np.cumsum(np.bincount(part))[:-1])
    asks, ways = [], []
    for number in due.tolist():
        nodes, found_ways = members[number], []
        vessels = of_banks[ARTERY if on_artery[number] else VEIN]
        for places, (ids, tree), are_lines in (
            (walls, vessels, False),
            (at, of_others, True),
        ):
            found = tree.query_ball_point(at[nodes], within, return_sorted=True)
            node = np.repeat(nodes, [len(some) for some in found])
            end = ids[np.fromiter((k for some in found for k in some), np.int64, len(node))]
            step = places[end] - at[node]
            far = np.maximum(np.hypot(step[:, 0], step[:, 1]), 1e-9)
            step = step / far[:, None]
            off = 1.0 - np.abs((step * along[node]).sum(axis=1))
            if are_lines:
                off = off + 1.0 - np.abs((step * along[end]).sum(axis=1))
            found_ways.append((node, end, places[end], far * (1.0 + aside * off)))
        node, end, place, cost = (np.concatenate(column) for column in zip(*found_ways))
        asks.append((node, end, len(found_ways[0][0])))
        ways.append((at[node], place, cost))
    ties = []
    for (node, end, to_vessels), way in zip(asks, standing.lay(ways)):
        if way >= to_vessels:
            ties.append((node[way], _NONE, end[way]))
        elif way >= 0:
            ties.append((node[way], end[way], _NONE))
    tied, to_bank, to_line = np.array(ties, dtype=np.int64).reshape(-1, 3).T
    return tied, to_bank, to_line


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
# the gaps between the vessels of a bed
# ----------------------------------------------------------------------------------
def _marked(stands: np.ndarray, grid: _Lattice, begin: np.ndarray, end: np.ndarray) -> None:
    """Mark the cells of a lattice through which straight pieces run from ``begin`` to ``end``
    (n, 2), read at places no farther apart than half a cell."""
    long = np.hypot(*(end - begin).T)
    parts = np.ceil(2.0 * long / grid.side).astype(np.int64) + 1
    piece = np.repeat(np.arange(len(parts)), parts)
    number = np.arange(len(piece)) - (np.cumsum(parts) - parts)[piece]
    share = (number / np.maximum(parts - 1, 1)[piece])[:, None]
    at = (1.0 - share) * begin[piece] + share * end[piece]
    i, j = np.floor(at / grid.side).astype(np.int64).T - np.array([[grid.i0], [grid.j0]])
    inside = (i >= 0) & (j >= 0) & (i < grid.shape[0]) & (j < grid.shape[1])
    stands[i[inside], j[inside]] = True


def _stays_open(
    key: np.uint64, banks: Banks, length: Field, thins: Field | None, rule: Rule
) -> Callable[[np.ndarray], np.ndarray]:
    """A function that says of places (n, 2) whether a gap about them stays open, however wide
    it is: within the zone that a vessel keeps free of the bed (``Banks.free``), and where
    lines are left out because little is asked of the bed."""
    keeps = np.flatnonzero(banks.free > 0.0)
    clear = (banks.radius + banks.free)[keeps]
    nodes = np.column_stack([banks.x, banks.y])[keeps]
    tree = cKDTree(nodes) if len(keeps) else None

    def stays_open(at: np.ndarray) -> np.ndarray:
        """Whether a gap about each of these places stays open."""
        open_ = _beyond_what_is_asked(key, *at.T, length, thins, rule) > 0.0
        if tree is not None and len(at):
            found = tree.query_ball_point(at, float(clear.max()))
            place = np.repeat(np.arange(len(at)), [len(some) for some in found])
            node = np.fromiter((k for some in found for k in some), np.int64, len(place))
            within = np.hypot(*(at[place] - nodes[node]).T) < clear[node]
            open_[place[within]] = True
        return open_

    return stays_open


def _gaps(
    key: np.uint64,
    stands: np.ndarray,
    tried: np.ndarray,
    ground: _Ground,
    stays_open: Callable[[np.ndarray], np.ndarray],
    rule: Rule,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The round gaps of a bed that are to be crossed now, in the order of their cells: the
    places of their middles (n, 2), their radii (mm) and their names.

    The middle of a gap is a cell as far as any within two cells from every cell that
    ``stands``. It counts where that is farther than ``gap`` times the distance that the lines
    have there or, where that is less, than ``gap_most`` and than ``gap`` times the distance
    that they would have ``alone``; where the whole of it lies outside the inner edge and on
    the lattice; and where it was not ``tried`` before and is none that ``stays_open``. One
    whose middle lies nearer to the inner edge than ``gap_outside`` counts
    only where it is farther than ``gap_edge`` as well, and with a ``gap_edge`` of 0 not at
    all. Of two gaps near each other the wider one comes first, of two as wide the one whose
    name is the smaller."""
    grid = ground.lattice
    none = np.zeros((0, 2)), np.zeros(0), np.zeros(0, dtype=np.uint64)
    if not stands.any():
        return none
    far = grid.side * ndimage.distance_transform_edt(~stands)
    i, j = np.ogrid[: grid.shape[0], : grid.shape[1]]
    n, m = grid.shape
    to_the_end = grid.side * np.minimum(np.minimum(i, n - 1 - i), np.minimum(j, m - 1 - j))
    least = rule.gap * ground.between
    if rule.gap_most > 0.0:
        least = np.minimum(least, np.maximum(rule.gap_most, rule.gap * ground.alone))
    at_the_edge = np.maximum(least, rule.gap_edge) if rule.gap_edge > 0.0 else math.inf
    least = np.where(ground.outside < rule.gap_outside, at_the_edge, least)
    is_one = (far > least) & (far == ndimage.maximum_filter(far, 5))
    is_one &= (far <= ground.outside) & (far < to_the_end) & ~tried
    i, j = np.nonzero(is_one)
    if not len(i):
        return none
    at = grid.side * np.column_stack([i + grid.i0 + 0.5, j + grid.j0 + 0.5])
    asks = ~stays_open(at)
    if not asks.any():
        return none
    i, j, at = i[asks], j[asks], at[asks]
    wide = far[i, j]
    name = tissue.hash_u64(
        key, tissue.STREAMS["line_gap"], *(np.int64(v) for v in (i + grid.i0, j + grid.j0))
    )
    one, other = (
        cKDTree(at).query_pairs(_GAPS_APART * float(wide.max()), output_type="ndarray").T
    )
    first = (wide[one] > wide[other]) | (
        (wide[one] == wide[other]) & (name[one] < name[other])
    )
    one, other = np.where(first, one, other), np.where(first, other, one)
    near = np.hypot(*(at[one] - at[other]).T) < _GAPS_APART * wide[one]
    waits = np.zeros(len(at), dtype=bool)
    waits[other[near]] = True
    return at[~waits], wide[~waits], name[~waits]


def _two_ends(
    standing: _Standing,
    middle: np.ndarray,
    wide: np.ndarray,
    name: np.ndarray,
    nodes: np.ndarray,
    some: np.ndarray,
) -> np.ndarray:
    """The two of ``some`` of the ``nodes`` (n, 2) between which a capillary crosses every gap,
    as their numbers (gaps, 2), -1 where it finds none.

    Asked are those within 3.2 radii and 0.01 mm of the middle of a gap to which the
    straight way from there crosses nothing that stands. The first is the nearest, the second
    the nearest of those on the other side; each counts as farther by up to 0.006 mm, by a
    hash of the gap and the cell of the node."""
    reach = _ENDS_WITHIN * wide + _BESIDE_A_GAP
    found = cKDTree(nodes[some]).query_ball_point(middle, reach, return_sorted=True)
    gap = np.repeat(np.arange(len(middle)), [len(those) for those in found])
    node = some[np.fromiter((k for those in found for k in those), np.int64, len(gap))]
    free = ~standing._crossed(middle[gap], nodes[node])
    gap, node = gap[free], node[free]
    way = nodes[node] - middle[gap]
    long = np.maximum(np.hypot(*way.T), 1e-9)
    way = way / long[:, None]
    cells = tissue.cell_names(*nodes[node].T)
    chance = tissue.hash01(name[gap], tissue.STREAMS["line_gap_end"], *cells)
    cost = long + _END_AT_RANDOM * chance
    ends = np.full((len(middle), 2), _NONE, dtype=np.int64)
    by = np.lexsort((cost, gap))
    first = by[np.r_[True, gap[by][1:] != gap[by][:-1]]] if len(by) else by
    ends[gap[first], 0] = node[first]
    begins = np.zeros((len(middle), 2))
    begins[gap[first]] = way[first]
    turn = (way * begins[gap]).sum(axis=1)
    # those that lie on the other side come before all that lie aside
    by = np.lexsort((cost, turn >= _ON_THE_OTHER_SIDE, gap))
    by = by[turn[by] < 0.0]
    second = by[np.r_[True, gap[by][1:] != gap[by][:-1]]] if len(by) else by
    ends[gap[second], 1] = node[second]
    return ends


def _course(
    name: np.uint64, begin: np.ndarray, middle: np.ndarray, end: np.ndarray, bow: float
) -> np.ndarray:
    """The places (n, 2) between the two ends of a capillary that crosses a gap: those of a
    curve through a place near its ``middle``, with a swing to one side and to the other."""
    pieces = max(int(round(math.dist(begin, end) / _FINE_PIECE)), 3)
    at = np.arange(1, pieces)[:, None] / pieces
    off_x, off_y, swing = bow * tissue.normal_of(
        tissue.hash_u64(name, tissue.STREAMS["line_gap_way"], np.arange(3))
    )
    through = middle + (off_x, off_y)
    curve = (1.0 - at) ** 2 * begin + at**2 * end
    curve = curve + 2.0 * at * (1.0 - at) * (2.0 * through - 0.5 * (begin + end))
    side = np.array([begin[1] - end[1], end[0] - begin[0]]) / max(math.dist(begin, end), 1e-9)
    return curve + swing * np.sin(2.0 * math.pi * at) * side


def _along_two_ways(begin: np.ndarray, middle: np.ndarray, end: np.ndarray) -> np.ndarray:
    """The places between the two ends of a capillary that goes straight to the ``middle`` of
    a gap and straight on from there."""
    places = []
    for one, other in ((begin, middle), (middle, end)):
        pieces = max(int(round(math.dist(one, other) / _FINE_PIECE)), 1)
        share = np.arange(1, pieces + 1)[:, None] / pieces
        places.append((1.0 - share) * one + share * other)
    return np.vstack(places)[:-1]


def _in_strands(
    count: int, a: np.ndarray, b: np.ndarray, held: np.ndarray, name: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The strand of each of some pieces from ``a`` to ``b``, nodes of ``count``, and the least
    ``name`` of the pieces of every strand. A strand ends at a node that is ``held``."""
    strand, strands = beds.chains(count, a, b, held)[:2]
    least = np.full(strands, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(least, strand, name)
    return strand, least


def _names_of_pieces(key: np.uint64, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The names in the tissue of pieces of a bed, by the places of their middles."""
    return tissue.hash_u64(key, tissue.STREAMS["lumen"], *tissue.cell_names(x, y))


def _strays(least: np.ndarray, rule: Rule) -> np.ndarray:
    """By what the lumens of fine capillaries across gaps stray, by the ``least`` of the names
    of the pieces of each."""
    number = np.clip(tissue.normal_of(tissue.rehash(least)), -2.0, 2.0)
    return np.exp(rule.gap_lumen_sd * number)


@dataclass(frozen=True, eq=False)
class _Fine:
    """The fine capillaries across the gaps of a bed: the places of their own nodes, their
    pieces from ``a`` to ``b`` by numbers of the nodes of the bed, behind which their own
    stand, and how many they are."""

    places: np.ndarray
    a: np.ndarray
    b: np.ndarray
    count: int


@dataclass(frozen=True, eq=False)
class Crossings:
    """Fine capillaries that cross gaps of a bed which opened after it was laid
    (:meth:`Gaps.crossed`): the places ``x`` and ``y`` (mm) of their own nodes, whose numbers
    follow those of the nodes that were given, their ``depth`` (mm) and their share of the
    waviness of the tissue (``warp``); for every piece its two nodes ``a`` and ``b``, its lumen
    in capillary lumens and its name in the tissue; and how many capillaries they are."""

    x: np.ndarray
    y: np.ndarray
    depth: np.ndarray
    warp: np.ndarray
    a: np.ndarray
    b: np.ndarray
    lumens: np.ndarray
    name: np.ndarray
    count: int


@dataclass(frozen=True, eq=False)
class Gaps:
    """What the rule of the gaps reads of a bed besides the vessels that stand, as
    :func:`lay` hands it to ``keeps``, and by what its nodes have their depth: the ``banks``
    of the bed, which of them a line can stand on, and the two functions of the place that
    say how deep the bed lies and how much it waves. A line keeps its distance from every
    vessel, so where one is taken out later a gap opens that nothing crosses."""

    key: np.uint64
    rule: Rule
    ground: _Ground
    stays_open: Callable[[np.ndarray], np.ndarray]
    banks: Banks
    bears: np.ndarray
    depth: Field
    warp: Field | None

    def crossed(
        self,
        nodes: np.ndarray,
        a: np.ndarray,
        b: np.ndarray,
        begin: np.ndarray,
        end: np.ndarray,
        stands: np.ndarray,
    ) -> Crossings:
        """The fine capillaries that cross the gaps between what stands now, by the rule by
        which those of the bed were crossed: the pieces of the bed from ``a`` to ``b``, two
        numbers of ``nodes`` (n, 2), and beside them the pieces of vessels from ``begin`` to
        ``end`` (n, 2). ``stands`` marks the banks of the bed that are left.

        Every capillary begins and ends at a node at which a piece of the bed ends, which can
        be the place on a vessel at which a line stands: from there it comes to the depth of the
        bed as a line does (:func:`_depth_beside`). None is wider near a wall or at the inner
        edge."""
        with np.errstate(all="ignore"):
            fine = _across_the_gaps(
                self.key,
                nodes,
                np.column_stack([a, b]),
                (begin, end),
                np.zeros(0, dtype=bool),
                _Standing(np.vstack([nodes[a], begin]), np.vstack([nodes[b], end])),
                self.ground,
                self.stays_open,
                self.rule,
            )
            at = np.vstack([nodes, fine.places])
            name = _names_of_pieces(self.key, *(0.5 * (at[fine.a] + at[fine.b])).T)
            known = np.arange(len(at)) < len(nodes)
            strand, least = _in_strands(len(at), fine.a, fine.b, known, name)
            lumens = self.rule.gap_lumen * _strays(least, self.rule)[strand]
            x, y = fine.places.T
            bears = self.bears & np.asarray(stands, dtype=bool)
            deep, wavy = _depth_beside(
                x, y, self.banks, bears, self.depth, self.warp, self.rule
            )
        return Crossings(x, y, deep, wavy, fine.a, fine.b, lumens, name, fine.count)


def _across_the_gaps(
    key: np.uint64,
    nodes: np.ndarray,
    pieces: np.ndarray,
    beside: tuple[np.ndarray, np.ndarray],
    bears: np.ndarray,
    standing: _Standing,
    ground: _Ground,
    stays_open: Callable[[np.ndarray], np.ndarray],
    rule: Rule,
) -> _Fine:
    """Let a fine capillary cross every round gap between the vessels of a bed, those among
    them on which its lines stand, but for the gaps that stay open (:func:`_stays_open`).
    ``nodes`` (n, 2) and ``pieces`` (n, 2) are those of the bed, and ``beside`` the places
    (n, 2) at which the pieces of the vessels beside its lines begin and end.

    A capillary runs in a curve from the one end of :func:`_two_ends` to the other through a
    place near the middle of its gap. Its ends are nodes at which a piece of the bed ended
    before the gaps were crossed, or nodes of capillaries across others; where a gap has no two
    of these, those of the vessels that ``bears`` marks, on which lines can stand, are asked
    with them. Where the curve crosses a piece that stands the capillary goes
    straight to the middle and straight on. The capillaries of one round are laid in the order
    of their cells; one that would cross another waits for the next round."""
    count, known = len(nodes), len(pieces)
    stands = np.zeros(ground.lattice.shape, dtype=bool)
    _marked(stands, ground.lattice, nodes[pieces[:, 0]], nodes[pieces[:, 1]])
    _marked(stands, ground.lattice, *beside)
    may = np.bincount(pieces.ravel(), minlength=count) > 0
    vessels = np.zeros(count, dtype=bool)
    vessels[: len(bears)] = bears
    tried, made = np.zeros(stands.shape, dtype=bool), 0
    for _ in range(_ROUNDS_OF_GAPS):
        middle, wide, name = _gaps(key, stands, tried, ground, stays_open, rule)
        if not len(middle):
            break
        ends = _two_ends(standing, middle, wide, name, nodes, np.flatnonzero(may))
        none = (ends < 0).any(axis=1)
        if none.any():
            # beside branches alone: from one vessel to another
            both = np.flatnonzero(may | vessels)
            ends[none] = _two_ends(
                standing, middle[none], wide[none], name[none], nodes, both
            )
            none = (ends < 0).any(axis=1)
        i, j = np.floor(middle[none] / ground.lattice.side).astype(np.int64).T
        tried[i - ground.lattice.i0, j - ground.lattice.j0] = True
        middle, name, ends = middle[~none], name[~none], ends[~none]
        curves = [
            _course(of, nodes[one], at, nodes[other], rule.gap_bow)
            for of, at, (one, other) in zip(name, middle, ends)
        ]
        ways = [
            np.vstack([nodes[one], curve, nodes[other]])
            for curve, (one, other) in zip(curves, ends)
        ]
        begins = np.cumsum([0] + [len(way) - 1 for way in ways])
        crossed = np.zeros(begins[-1], dtype=bool)
        if len(crossed):
            crossed = standing._crossed(
                np.vstack([way[:-1] for way in ways]), np.vstack([way[1:] for way in ways])
            )
        new, laid = _NewWays(4.0 * _FINE_PIECE), []
        for k, (one, other) in enumerate(ends.tolist()):
            way = ways[k]
            if crossed[begins[k] : begins[k + 1]].any():
                straight = _along_two_ways(nodes[one], middle[k], nodes[other])
                way = np.vstack([nodes[one], straight, nodes[other]])
            if any(new.crossed_by(*step) for step in zip(way[:-1], way[1:])):
                continue
            for step in zip(way[:-1], way[1:]):
                new.add(*step)
            laid.append((one, other, way[1:-1]))
        if not laid:
            # none of these gaps has two ends; others that waited for them can have
            continue
        first = len(nodes) + np.cumsum([0] + [len(own) for _, _, own in laid])
        for (one, other, own), at in zip(laid, first):
            chain = np.r_[one, np.arange(at, at + len(own)), other]
            pieces = np.vstack([pieces, np.column_stack([chain[:-1], chain[1:]])])
        nodes = np.vstack([nodes, *(own for _, _, own in laid)])
        may = np.r_[may, np.ones(len(nodes) - len(may), dtype=bool)]
        vessels = np.r_[vessels, np.zeros(len(nodes) - len(vessels), dtype=bool)]
        begin, end = new.ends()
        standing._add(begin, end)
        _marked(stands, ground.lattice, begin, end)
        made += len(laid)
    own = pieces[known:]
    return _Fine(places=nodes[count:], a=own[:, 0], b=own[:, 1], count=made)


def _taken_in(
    lines: _Lines,
    fine: _Fine,
    feet: np.ndarray,
    on_bank: np.ndarray,
    banks: int,
    known: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Make the fine capillaries lines like the others: their nodes stand behind those of the
    lines, and where one ends on a bank it stands there with a foot. ``banks`` is how many
    nodes of the bed are banks and ``known`` how many it had before. Returned are the feet and
    the banks on which they stand."""
    lines.x = np.r_[lines.x, fine.places[:, 0]]
    lines.y = np.r_[lines.y, fine.places[:, 1]]
    lines.foot = np.r_[lines.foot, np.full(len(fine.places), _NONE, dtype=np.int64)]
    own = np.where(fine.a >= known, fine.a, fine.b)
    other = np.where(fine.a >= known, fine.b, fine.a)
    stands = other < banks
    lines.add(own[~stands] - banks, other[~stands] - banks)
    return np.r_[feet, own[stands] - banks], np.r_[on_bank, other[stands]]


# ----------------------------------------------------------------------------------
# the bed as one graph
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


@dataclass(frozen=True, eq=False)
class _Strands:
    """The strands of a bed, the stretches of its lines between two junctions, and how the
    lines go on through the junctions. Strand s has the ends 2 s and 2 s + 1.

    ``long`` is the length of every strand (mm). ``on`` is for every end the end of the strand
    in which its line goes on there, and -1 where it goes on in none. ``on_a_line`` says of
    every end whether it stands on another line: whether it goes on in none, and another line
    goes through its junction."""

    long: np.ndarray
    on: np.ndarray
    on_a_line: np.ndarray

    @classmethod
    def of(
        cls, whole: _Whole, held: np.ndarray, strand: np.ndarray, strands: int
    ) -> "_Strands":
        """The strands of a bed, of which every piece has its ``strand``. A line ends at the
        nodes that are ``held``, the places. At any other junction it goes on in the strand
        that leaves it the straightest, if it turns by less than 40 degrees
        (:func:`_straight_on`).
        """
        a, b, x, y, pieces = whole.a, whole.b, whole.x, whole.y, len(whole.a)
        # every piece as two steps, from a to b and, ``pieces`` behind that, from b to a
        tail, head = np.r_[a, b], np.r_[b, a]
        through = (np.bincount(tail, minlength=len(x)) == 2) & ~held
        # the step that follows each inside its strand: of the two that leave a node through
        # which a strand runs each follows the one that comes there by the piece of the other
        leaving = np.argsort(tail, kind="stable")
        one, other = leaving[through[tail[leaving]]].reshape(-1, 2).T
        following = np.full(2 * pieces, _NONE, dtype=np.int64)
        following[(one + pieces) % (2 * pieces)] = other
        following[(other + pieces) % (2 * pieces)] = one
        # the steps that leave a junction, two for every strand but for a ring without one
        first = np.flatnonzero(~through[tail])
        first = first[np.argsort(strand[first % pieces], kind="stable")]
        of, node = strand[first % pieces], tail[first]
        end = 2 * of + np.r_[False, of[1:] == of[:-1]]
        # the way in which a strand leaves: to its first node that is so far away, or its end
        last = first.copy()
        while True:
            away = np.hypot(x[head[last]] - x[node], y[head[last]] - y[node])
            short = (away < _WAY_IS_READ) & (following[last] >= 0)
            if not short.any():
                break
            last[short] = following[last[short]]
        way = np.arctan2(y[head[last]] - y[node], x[head[last]] - x[node])
        long = np.bincount(strand, np.hypot(x[a] - x[b], y[a] - y[b]), strands)
        into = _straight_on(node, way, long[of], ~held[node] & (away > 0.0))
        on, on_a_line = np.full(2 * strands, _NONE, np.int64), np.zeros(2 * strands, bool)
        goes_on, passed = into >= 0, np.zeros(len(x), dtype=bool)
        passed[node[goes_on]] = True
        on[end[goes_on]] = end[into[goes_on]]
        on_a_line[end] = ~goes_on & passed[node]
        return cls(long, on, on_a_line)

    def ties(self) -> np.ndarray:
        """Which strands are ties: those that stand on a line at both ends."""
        return self.on_a_line[0::2] & self.on_a_line[1::2]

    def shared(self, number: np.ndarray, along: float) -> np.ndarray:
        """The standard normal ``number`` of every strand, shared along its line: the sum of
        its own and of those of the strands before and behind it, each times its length and
        exp(-d / ``along``), with d the way along the line from middle to middle (mm). It is
        divided by the root of the sum of the squares of these weights, and is so a standard
        normal number again.

        Counted are the strands that begin within three times ``along`` of the middle of the
        strand, each once: on a line that closes on itself by the nearer way. With 0 every
        strand keeps its own number."""
        if along <= 0.0 or not len(number):
            return number
        strands, long = np.arange(len(number)), np.maximum(self.long, _LEAST_LONG)
        found = [(strands, strands, np.zeros(len(strands)))]
        for side in (0, 1):
            of, end, gone = strands, 2 * strands + side, 0.5 * long
            while len(of):
                goes = (self.on[end] >= 0) & (gone < _SHARED_WITHIN * along)
                of, end, gone = of[goes], self.on[end[goes]], gone[goes]
                round_it = end // 2 == of
                of, end, gone = of[~round_it], end[~round_it], gone[~round_it]
                found.append((of, end // 2, gone + 0.5 * long[end // 2]))
                end, gone = end ^ 1, gone + long[end // 2]
        of, other, away = (np.concatenate(column) for column in zip(*found))
        order = np.lexsort((away, other, of))
        of, other, away = of[order], other[order], away[order]
        once = np.r_[True, (of[1:] != of[:-1]) | (other[1:] != other[:-1])]
        of, other, away = of[once], other[once], away[once]
        weight = long[other] * np.exp(-away / along)
        total = np.bincount(of, weight * number[other], len(number))
        return total / np.sqrt(np.bincount(of, weight * weight, len(number)))


def _straight_on(
    node: np.ndarray, way: np.ndarray, long: np.ndarray, may: np.ndarray
) -> np.ndarray:
    """For every end of a strand the one in which its line goes on, or -1.

    An end leaves its ``node`` in the direction ``way`` (radians); ``long`` is the length of
    its strand. Of all pairs of ends at one node that ``may`` go on the one whose line turns
    the least is taken first, until none is left whose line turns by less than 40 degrees. So
    two lines can cross at a node, and of three strands that meet one stands on the line of
    the two others, or none goes on. The two ends can be those of one strand, a ring that
    closes on itself where another strand leaves it. Of two pairs that turn alike the shorter
    comes first: two strands between the same two junctions leave both of them alike where
    these are near each other, and the line runs through the shorter."""
    on = np.full(len(node), _NONE, dtype=np.int64)
    ends = np.flatnonzero(may)
    ends = ends[np.argsort(node[ends], kind="stable")]
    one, other = [np.zeros(0, np.int64)], [np.zeros(0, np.int64)]
    for apart in range(1, int(np.bincount(node[ends]).max(initial=0))):
        same = node[ends[apart:]] == node[ends[:-apart]]
        one.append(ends[:-apart][same])
        other.append(ends[apart:][same])
    i, j = np.concatenate(one), np.concatenate(other)
    turn = np.abs((way[i] - way[j]) % (2.0 * math.pi) - math.pi)
    pairs = np.flatnonzero(turn < _TURNS_LESS_THAN)
    by = (j[pairs], i[pairs], (long[i] + long[j])[pairs], turn[pairs])
    for k in pairs[np.lexsort(by)].tolist():
        if on[i[k]] < 0 and on[j[k]] < 0:
            on[i[k]], on[j[k]] = j[k], i[k]
    return on


def _pieces(
    key: np.uint64,
    whole: _Whole,
    of_lines: int,
    walls: _Walls,
    lumen: float,
    outside: Field | None,
    rule: Rule,
) -> _Pieces:
    """What the pieces of a bed are. A vessel that was laid between places stays what it
    was; every other piece is a capillary of the bed, whose lumen is that of a line in the
    open times a number of its strand, wider towards the wall on which the line stands and
    at the inner edge, the wider of the two counting. With an ``edge_lumen`` below 0 it is
    narrower at the inner edge, by a factor on all of that.

    The logarithm of the number of a strand is ``lumen_sd`` times a standard normal one, which
    is a hash of its name and which it shares with the strands of its line within
    ``lumen_along`` (:meth:`_Strands.shared`); the number is held within ``lumen_held``. A tie
    (:meth:`_Strands.ties`) has ``lumen_tie`` of the lumen that follows.

    The nodes behind the first ``of_lines`` are those of the fine capillaries across gaps. Such
    a capillary has ``gap_lumen`` times a number of its own, whose logarithm has the spread
    ``gap_lumen_sd`` and is held within two of it, and the lines are read as they lie without
    them. The strands that are named are those of the whole bed."""
    a, b = whole.a, whole.b
    held = np.zeros(len(whole.x), dtype=bool)
    held[: len(whole.places.xy)] = True
    x, y = 0.5 * (whole.x[a] + whole.x[b]), 0.5 * (whole.y[a] + whole.y[b])
    name = _names_of_pieces(key, x, y)

    def in_strands(some: np.ndarray, held: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The strand of each of ``some`` pieces, and the least name of the pieces of every
        strand."""
        return _in_strands(len(whole.x), a[some], b[some], held, name[some])

    is_fine = np.maximum(a, b) >= of_lines
    some = np.flatnonzero(~is_fine)
    strand, least = in_strands(some, held)
    number = tissue.normal_of(tissue.rehash(least))
    ties = np.zeros(len(least), dtype=bool)
    if rule.lumen_along > 0.0 or rule.lumen_tie != 1.0:
        without = dataclasses.replace(whole, a=a[some], b=b[some])
        lines = _Strands.of(without, held, strand, len(least))
        number, ties = lines.shared(number, rule.lumen_along), lines.ties()
    own = np.empty(len(a))
    own[some] = np.clip(np.exp(rule.lumen_sd * number[strand]), *rule.lumen_held)
    own[some] = own[some] * np.where(ties[strand], rule.lumen_tie, 1.0)
    usual = np.where(is_fine, 0.5 * lumen * rule.gap_lumen, 0.5 * lumen * rule.lumen)
    if is_fine.any():
        across = np.flatnonzero(is_fine)
        strand, least = in_strands(across, np.arange(len(whole.x)) < of_lines)
        own[across] = _strays(least, rule)[strand]
        some = np.arange(len(a))
        strand, least = in_strands(some, held)
    from_wall, _ = walls.nearest(x, y, 4 * rule.foot_mm)
    wide = 1.0 + rule.foot * np.exp(-from_wall / rule.foot_mm)
    if outside is not None:
        near_edge = np.maximum(outside(x, y), 0.0) / rule.edge_lumen_mm
        at_the_edge = 1.0 + rule.edge_lumen * np.exp(-(near_edge**2))
        wide = np.maximum(wide, at_the_edge) if rule.edge_lumen >= 0.0 else wide * at_the_edge
    found = dict(
        radius=usual * own * wide,
        kind=np.full(len(a), _CAPILLARY, np.int64),
        role=np.full(len(a), _CAPILLARY_OF_A_BED, np.int64),
        pathway=np.full(len(a), _NONE, np.int64),
    )
    links = whole.places.links
    for column, values in found.items():
        values[: len(links)] = links[column].to_numpy(values.dtype)
    return _Pieces(**found, name=name, strand=least[strand], strands=len(least))


def _depth_beside(
    x: np.ndarray,
    y: np.ndarray,
    banks: Banks,
    bears: np.ndarray,
    depth: Field,
    warp: Field | None,
    rule: Rule,
) -> tuple[np.ndarray, np.ndarray]:
    """The depth of nodes of the bed at places and their share of the waviness of the tissue.
    Within ``sink`` beyond the wall of a vessel on which a line can stand (``bears``) a line
    comes from the depth of the axis of that vessel to that of the bed."""
    of_bed = depth(x, y)
    beyond, bank = _Walls(banks, bears).nearest(x, y, rule.sink)
    at_axis = np.zeros(len(x))
    has = bank >= 0
    at_axis[has] = banks.depth[bank[has]]
    has &= np.isfinite(at_axis)
    share = beyond / rule.sink
    deep = np.where(has, share * of_bed + (1.0 - share) * at_axis, of_bed)
    wavy = np.full(len(x), rule.waviness) if warp is None else rule.waviness * warp(x, y)
    return deep, wavy


def _depths(
    whole: _Whole,
    new: np.ndarray,
    banks: Banks,
    bears: np.ndarray,
    depth: Field,
    warp: Field | None,
    rule: Rule,
) -> tuple[np.ndarray, np.ndarray]:
    """The depth of the marked nodes and their share of the waviness of the tissue
    (:func:`_depth_beside`), NaN for the others."""
    deep, wavy = (np.full(len(whole.x), np.nan) for _ in range(2))
    deep[new], wavy[new] = _depth_beside(
        whole.x[new], whole.y[new], banks, bears, depth, warp, rule
    )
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
    inside = np.zeros(0, dtype=np.int64)
    if rule.dive_every > 0.0:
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
    rise: bool = False,
    thins: Field | None = None,
    beyond: Banks | None = None,
    whole: Field | None = None,
    ways: downhill.Rule | None = None,
    keeps: Callable[[Gaps], None] | None = None,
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
    ``rise`` says that a bed lies above to which lines can rise: every end in the open that
    has no bed below is then a row of ``rises``, and whoever lays the bed ties it to what is
    near above, or it ends blind. ``thins(x, y)`` says where the bed thins out with what is
    asked of it. Lines lie no farther from each other than the greater of the two distances
    ``between``; where they would have to, so many of them are left out there that what is
    left holds what is asked, whatever their length. Without it none are. ``beyond`` are
    vessels that say something of the directions of the lines, as the ``banks`` do, and on
    which none stands: those that lie outside a box that does not hold all from which the
    lines in it take their directions. ``whole(x, y)`` is what the bed is asked for with all
    that its branches bring, of which ``length`` is what they leave to the lines: a gap wider
    than ``gap_most`` stays open where the bed as a whole is asked for so little that it is
    none. Without it every such gap is crossed. ``ways`` are the numbers by which the bed drains
    to the veins among its banks and those ``beyond``, each to the root that its ``parent``
    leads to: with them a line is a way through which enough of the bed drains, wherever a node
    of such a vein lies within their ``reach``. There nothing is read of the ``level`` of the rule
    and of what makes the steering another beside a wall, at the edge or from place to place,
    and with a ``free`` of 0 nothing of what the rule has for the directions (``sight``,
    ``way_lumen``, ``lean``, ``smooth``, ``around``, ``edge_mm`` and their like), which come from
    the ways alone. Elsewhere, and everywhere without them or with a ``from_mm2`` of 0, a line is
    the middle of a ridge. ``keeps`` is called once with the :class:`Gaps` of the bed, for
    whoever takes vessels out of it later, and not at all where the rule crosses no gap.

    ``banks`` are the vessels on which the lines stand, and ``places`` the same nodes as the
    places of the bed: one for each bank, in their order. Of the places are read ``what`` a
    place is to the bed (0 passing, 1 draining, 2 feeding), the ``node`` of the field that
    it is, if it is one already, and the ``links``, vessels of the bed that were laid
    between places before it. What a link is stays what it was, its lumen among it. A bed in
    lines reads no tips and no arms of a place.

    The bed that is returned holds what a grown bed holds. Its nodes are the banks on
    which a piece stands, in their order, the nodes of the lines in the order of their
    cells, and behind them those of the fine capillaries across gaps, in the order in
    which these were laid; ``rises`` has no row without ``rise``, ``on_edge`` marks no
    node, ``factor`` is 1 for every piece. Its counts are ``nodes_of_lines`` (with those
    of the capillaries across gaps), ``strands`` (those of the banks and links among
    them), ``feet`` (the ties to a vessel, the capillaries from the end of a branch to a
    line and the ends on a bank of the capillaries across gaps among them),
    ``left_out``, ``joined_ahead``, ``ends_in_the_open``, ``left_the_plane`` with
    ``left_from_one_sided_lines`` among them, ``rose`` (the rows of ``rises``),
    ``tied_to_others``, ``across_gaps`` (the fine capillaries that cross a gap),
    ``from_ends_to_lines`` and ``from_ends_to_vessels`` (the capillaries that go on from
    the end of a branch), ``kept_from_crossing`` (how many ends of lines, ends of
    branches and lines to be tied did not get the way that costs least, because it
    crosses a piece that stands) and ``pieces_kept``. Two pieces can join one node of a
    line to one bank: the foot with which the line stands on the end of a branch, not
    ahead of it, and the capillary that goes on from that end; a field lets the first of
    the two stand. The piece with which an end goes on, a tie and a capillary from the
    end of a branch are straight. None is laid across a piece that stands, those of the
    vessels among them (``Banks.parent`` and the ``links``), but they can cut a corner
    of the inner edge.

    What cannot be used is refused with a ``ValueError`` that names it, and a key that is no
    key with a ``TypeError``; so is a ``cell`` so small that the lattice of the box has more
    than 2^24 cells.
    """
    rule = _DOOR.taken(rule, Rule)
    if not isinstance(banks, Banks):
        raise ValueError(
            f"The banks of a bed in lines are a lines.Banks; got {type(banks).__name__}."
        )
    if beyond is not None and not isinstance(beyond, Banks):
        raise ValueError(
            "The vessels beyond the box of a bed in lines are a lines.Banks, or None; got "
            f"{type(beyond).__name__}."
        )
    if ways is not None and not isinstance(ways, downhill.Rule):
        raise ValueError(
            "The ways on which a bed in lines drains are a downhill.Rule, or None; got "
            f"{type(ways).__name__}."
        )
    if ways is not None:
        ways.check_cells(float(rule.cell))
    if not 0.0 < as_float(lumen) < math.inf:
        raise ValueError(
            "The capillary lumen of an eye is one finite number above 0 mm; got "
            f"{lumen!r}."
        )
    length = _checked_function(length, "length", False, False)
    depth = _checked_function(depth, "depth", False, False)
    stands = _checked_function(stands, "stands", True, False)
    outside = _checked_function(outside, "outside", False, True)
    lies_below = _checked_function(can_dive, "can_dive", True, True) or _everywhere
    warp = _checked_function(warp, "warp", False, True)
    thins = _checked_function(thins, "thins", True, True)
    whole = _checked_function(whole, "whole", False, True)
    places = _checked_places(places, banks)
    coarse, fine = _lattices(box, float(rule.cell))
    bed_key = tissue.hash_u64(key, tissue.STREAMS["bed"], bed)
    with np.errstate(all="ignore"):
        walls = _Walls(banks, np.ones(len(banks.x), dtype=bool))
        known = banks if beyond is None else banks.and_those(beyond)
        guides = known.taken(
            (known.vtype > 0) & (known.radius >= 0.5 * lumen * rule.way_lumen)
        )
        drains = ways is not None and ways.from_mm2 > 0.0
        lines, ground = _found_lines(
            bed_key,
            coarse,
            fine,
            length,
            stands,
            banks,
            walls,
            guides,
            outside,
            whole,
            rule,
            known.taken(known.vtype == VEIN) if drains else None,
            ways,
        )
        _without_the_short(lines, rule.shortest)
        too_close = _too_close(bed_key, lines, length, thins, rule)
        left_out = _without_the_left_out(
            lines, bed_key, rule.left_out, rule.left_out_most, too_close
        )
        _eased(lines, rule.ease_rounds, rule.ease)
        _thinned(lines, bed_key, rule.piece)
        below = lies_below(lines.x, lines.y)
        standing = _Standing.of(lines, banks, places.links)
        joined = _ends_go_on(lines, standing, bed_key, below, rule)

        bears = _bear_lines(bed_key, banks, rule)
        feet = np.flatnonzero(lines.foot >= 0)
        on_bank = lines.foot[feet]
        tips = _from_the_tips(
            lines, standing, banks, bears, feet, on_bank, places.links, rule
        )
        feet, on_bank = np.r_[feet, tips.node], np.r_[on_bank, tips.to_node_from]
        stands_on = np.full(len(lines.x), _NONE, dtype=np.int64)
        stands_on[feet] = on_bank
        tied, to_bank, to_line = _rungs(
            lines, standing, stands_on, below, banks, bears, rule.rung_mm, rule.rung_aside
        )
        by_line = to_line >= 0
        lines.add(tied[by_line], to_line[by_line])
        feet = np.r_[feet, tied[~by_line]]
        on_bank = np.r_[on_bank, to_bank[~by_line]]
        whole, count = _Whole.of(places, lines, feet, on_bank, tips), len(places.xy)
        across, of_lines = 0, len(whole.x)
        # a rule that leaves out every line makes a bed without one, and not one gap
        if rule.gap > 0.0 and (rule.left_out < 1.0 or rule.left_out_most > 0.0):
            stays_open = _stays_open(bed_key, banks, length, thins, rule)
            if keeps is not None:
                keeps(Gaps(bed_key, rule, ground, stays_open, banks, bears, depth, warp))
            bank = np.column_stack([banks.x, banks.y])
            vessel = np.flatnonzero(banks.parent >= 0)
            fine_ones = _across_the_gaps(
                bed_key,
                np.column_stack([whole.x, whole.y]),
                np.column_stack([whole.a, whole.b]),
                (bank[vessel], bank[banks.parent[vessel]]),
                bears,
                standing,
                ground,
                stays_open,
                rule,
            )
            across = fine_ones.count
            feet, on_bank = _taken_in(lines, fine_ones, feet, on_bank, count, of_lines)
            whole = _Whole.of(places, lines, feet, on_bank, tips)
            below = lies_below(lines.x, lines.y)
        kind = np.zeros(len(lines.x), dtype=np.int64)
        kind[feet] = banks.vtype[on_bank]
        pieces_at = whole.pieces_at()
        used = pieces_at > 0
        in_the_open = pieces_at[count:] == 1
        leaves = _leaving(bed_key, lines, in_the_open, kind, below, walls, rule)
        rising = np.flatnonzero(in_the_open & ~below) if rise else np.zeros(0, np.int64)
        first, last, lean, way_out = _directed(whole)
        pieces = _pieces(bed_key, whole, of_lines, walls, lumen, outside, rule)
        new = used.copy()
        new[:count] &= np.asarray(places.node) < 0
        deep, wavy = _depths(whole, new, banks, bears, depth, warp, rule)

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
            dict(node=number[rising + count], x=lines.x[rising], y=lines.y[rising])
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
            rose=len(rising),
            tied_to_others=len(tied),
            across_gaps=across,
            from_ends_to_lines=len(tips.node),
            from_ends_to_vessels=len(tips.bank),
            kept_from_crossing=int(standing.kept_from_crossing),
            pieces_kept=len(whole.a),
        ),
    )
