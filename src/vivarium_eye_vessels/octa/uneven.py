"""Numbers of the tissue for the pictures of its small vessels: how much of its signal every
one of them gives, and where a faint grey ground lies between them.

In published pictures of a deep capillary bed some capillaries are bright and others beside
them faint, a line of them fades slowly from its one end to its other, and the ground
between them is grey in patches. A network does not say which: its flow is a diagnostic, and
no picture is made with it. So a preset says how uneven its pictures are (``Preset.uneven``
and ``Preset.veil``, the records :class:`~vivarium_eye_vessels.octa.presets.Uneven` and
:class:`~vivarium_eye_vessels.octa.presets.Veil`), and this module draws for an eye what the
two leave open.

    shares(nodes, segments, seed, preset.uneven)    # how much of its signal every piece gives
    smooth_number(seed, "veil", x_mm, y_mm, 350.0)  # a number from 0 to 1 at every place

**The numbers belong to the tissue.** Each is a hash of the seed of the eye, of a stream of
``randomise.STREAMS`` and of whole numbers that name a place in the frame of the network. So
the same capillaries of an eye are bright in every scan and under every preset that has the
same record, and two fields of an eye agree where they overlap. The order of the tables does
not matter, and no generator is read.

**Which vessels.** The capillaries of the intermediate and of the deep bed, and the small
venules of the deep bed into which these run. Every other vessel gives all of its signal. Of
these a picture gives the share to those alone that reach down into the slab ``deep`` of its
preset (:mod:`~vivarium_eye_vessels.octa.scene`, which knows the surfaces); this module knows
no depth.

**A number that runs along a line** (:func:`partners`, :func:`along_lines`). Every piece of
these vessels has a standard normal number of its own, by its bed and by the cell of 1 um in
which its middle lies. The number of a line is made of them at every piece:

    z = sum of w g / sqrt(sum of w^2),    w = (1 - (d / r)^2)^2

over the pieces of its line that lie within ``along_um`` = r of it, to either side, with g
their numbers and d the distance from middle to middle along the line. z is a standard
normal number again, and u = Phi(z) a number from 0 to 1, each alike likely. A line runs on
from piece to piece of a strand; where strands of a bed meet, two of them are one line if
they run on into each other, with an angle of ``LEAST_ANGLE_DEG`` = 110 degrees or more
between them: the straightest pair first, and each end in one pair at the most. The
direction in which a strand leaves its end is that to the place ``PIECES_OF_A_DIRECTION`` =
3 pieces on. What lies farther along a line than r is not asked, so a line needs no name and
no end.

**A number that changes smoothly with the place** (:func:`smooth_number`). The corners of a
square lattice in the frame of the network have each a number from 0 to 1, each alike likely.
Between them the number is that of the cubic convolution of Keys, which goes through those of
the corners, held between 0 and 1.

A share that is made of either goes from a least share to 1: least + (1 - least) x u to a
power.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.special import ndtr, ndtri

from vivarium_eye_vessels.octa.presets import Uneven
from vivarium_eye_vessels.octa.randomise import STREAMS, checked_seed
from vivarium_eye_vessels.retina import interchange

# Two strands that meet are one line from this angle between them on, degrees; 180 is straight.
LEAST_ANGLE_DEG = 110.0
# The direction in which a strand leaves its end is that to the end of this many pieces.
PIECES_OF_A_DIRECTION = 3
# Where more ends of strands of a bed than this meet at a node, all lines end there: the pairs
# of a node grow with the square of its ends.
_MOST_ENDS = 32
# A piece counts as no shorter than this along a line, um, so that no walk takes more steps
# than the reach has um.
_SHORTEST_STEP_UM = 1.0
_UM_PER_MM = 1000.0


def shares(
    nodes: pd.DataFrame, segments: pd.DataFrame, seed: int, uneven: Uneven
) -> np.ndarray:
    """The share of its signal, from 0 to 1, that every piece of a network gives under the
    ``uneven`` of a preset, in the order of the segment table.

    ``nodes`` and ``segments`` are the tables of the exchange format and ``seed`` is the seed
    of the eye, a whole number from 0 up. The whole network has to be there and not the
    pieces of one field alone: the number of a piece is made with those of its line about it.
    """
    kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy()
    capillary = (kind == interchange.CAPILLARY) & np.isin(
        bed, (interchange.INTERMEDIATE, interchange.DEEP)
    )
    venule = (kind == interchange.VEIN) & (bed == interchange.DEEP)
    given = np.ones(len(segments))
    small = np.flatnonzero(capillary | venule)
    if not len(small):
        return given
    a, b, strand = (segments[name].to_numpy()[small] for name in ("a", "b", "strand"))
    x_mm, y_mm = (nodes[name].to_numpy(dtype=np.float64) for name in ("x", "y"))
    middle = (x_mm[a] + x_mm[b]) / 2.0, (y_mm[a] + y_mm[b]) / 2.0
    cells = (np.floor(_UM_PER_MM * along) for along in middle)
    own = ndtri(_numbers(seed, "lines", *cells, bed[small]))
    long_um = _UM_PER_MM * np.hypot(x_mm[b] - x_mm[a], y_mm[b] - y_mm[a])
    partner = partners(x_mm, y_mm, a, b, strand, bed[small])
    number = ndtr(along_lines(own, long_um, partner, uneven.along_um))
    # a faint vessel can be as good as nothing, also where numpy is set to raise
    with np.errstate(under="ignore"):
        for which, (least, power) in (
            (capillary[small], uneven.capillaries),
            (venule[small], uneven.venules),
        ):
            given[small[which]] = least + (1.0 - least) * number[which] ** power
        least, lattice_um = uneven.patches
        patch = smooth_number(seed, "patches", *middle, lattice_um)
        given[small] *= least + (1.0 - least) * patch
    return given


def partners(
    x: np.ndarray,
    y: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    strand: np.ndarray,
    bed: np.ndarray,
) -> np.ndarray:
    """For every end of every piece the end of the piece with which its line goes on there, or
    -1 where the line ends. The ends of piece n are 2 n, at its node ``a``, and 2 n + 1, at
    its node ``b``; ``x`` and ``y`` are the places of the nodes.

    Within a ``strand`` the piece goes on that shares the node, where there is one other and
    not more. At a node where strands of one ``bed`` end two of them are one line by the rule
    of the module. The partner of the partner of an end is the end itself.
    """
    node, of_strand = np.stack([a, b], axis=1).ravel(), np.repeat(strand, 2)
    of_bed = np.repeat(bed, 2)
    partner = np.full(node.size, -1, dtype=np.int64)
    ends, first, number = _groups(of_strand, node)
    pairs = first[number == 2]
    one, other = ends[pairs], ends[pairs + 1]
    partner[one], partner[other] = other, one

    # the ends at which a strand ends, and in which direction each leaves its node
    free = np.flatnonzero(partner < 0)
    far = free ^ 1
    for _ in range(PIECES_OF_A_DIRECTION - 1):
        onto = partner[far]
        far = np.where(onto < 0, far, onto ^ 1)
    place = x + 1j * y
    way = place[node[far]] - place[node[free]]
    long = np.abs(way)
    way = np.divide(way, long, out=np.zeros_like(way), where=long > 0)

    # all pairs of the ends that meet at a node, but where too many of them do
    ends, first, number = _groups(node[free], of_bed[free])
    group = np.repeat(np.arange(len(first)), number)
    meet = number[group] <= _MOST_ENDS
    ends, group = ends[meet], group[meet]
    pairs = []
    for apart in range(1, min(_MOST_ENDS, len(ends))):
        together = np.flatnonzero(group[apart:] == group[:-apart])
        if not len(together):
            break
        pairs.append(np.stack([ends[together], ends[together + apart]]))
    if not pairs:
        return partner
    one, other = np.concatenate(pairs, axis=1)
    cosine = way[one].real * way[other].real + way[one].imag * way[other].imag
    straight = np.flatnonzero(cosine <= np.cos(np.radians(LEAST_ANGLE_DEG)))
    straight = straight[np.argsort(cosine[straight], kind="stable")]
    for end, onto in zip(free[one[straight]].tolist(), free[other[straight]].tolist()):
        if partner[end] < 0 and partner[onto] < 0:
            partner[end], partner[onto] = onto, end
    return partner


def _groups(*keys: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The entries of arrays of one length in an order in which those that have all their
    ``keys`` alike stand together, where each such group begins in it, and how many it has."""
    order = np.lexsort(keys)
    begins = np.zeros(len(order), dtype=bool)
    begins[:1] = True
    for key in keys:
        begins[1:] |= np.diff(key[order]) != 0
    first = np.flatnonzero(begins)
    return order, first, np.diff(np.append(first, len(order)))


def along_lines(
    number: np.ndarray, long_um: np.ndarray, partner: np.ndarray, reach_um: float
) -> np.ndarray:
    """Standard normal numbers of pieces, each a ``number`` of its own, as numbers that
    change slowly along their lines: every one mixed with those within ``reach_um`` of it
    along its line by the weights of the module, and of unit variance again.

    ``long_um`` is the length of every piece and ``partner`` what :func:`partners` gives. With
    a reach of 0 every piece keeps its own. A closed line is not gone round twice.
    """
    step_um = np.maximum(long_um, _SHORTEST_STEP_UM)
    total, square = np.array(number, dtype=np.float64), np.ones(len(number))
    for side in (0, 1):
        # the pieces that are still walked from, the end by which each walk goes on, and how
        # far the middle of its last piece lies
        start = np.arange(len(number))
        end, away_um = 2 * start + side, np.zeros(len(number))
        while len(start):
            onto = partner[end]
            away_um = away_um + 0.5 * (step_um[end >> 1] + step_um[onto >> 1])
            on = (onto >= 0) & (away_um < reach_um) & (onto >> 1 != start)
            start, onto, away_um = start[on], onto[on], away_um[on]
            weight = (1.0 - (away_um / reach_um) ** 2) ** 2
            total[start] += weight * number[onto >> 1]
            square[start] += weight * weight
            end = onto ^ 1
    return total / np.sqrt(square)


def smooth_number(
    seed: int, stream: str, x_mm: np.ndarray, y_mm: np.ndarray, lattice_um: float
) -> np.ndarray:
    """A number from 0 to 1 at places of the tissue of an eye that changes smoothly with the
    place, over about ``lattice_um``: the distance of the corners of the lattice of the module.

    ``x_mm`` and ``y_mm`` are places in the frame of the network, of one shape, ``seed`` is the
    seed of the eye and ``stream`` a name of ``randomise.STREAMS``.
    """
    corner, weights = [], []
    for along_mm in (x_mm, y_mm):
        place = np.asarray(along_mm, dtype=np.float64) * _UM_PER_MM / lattice_um
        before = np.floor(place)
        corner.append(before)
        weights.append(_cubic_weights(place - before))
    total = np.zeros(np.shape(x_mm))
    for right, of_column in enumerate(weights[0], start=-1):
        for up, of_row in enumerate(weights[1], start=-1):
            there = _numbers(seed, stream, corner[0] + right, corner[1] + up)
            total += of_column * of_row * there
    return np.clip(total, 0.0, 1.0)


def _cubic_weights(beyond: np.ndarray) -> tuple[np.ndarray, ...]:
    """The weights that the two corners before a place and the two behind it have in the
    cubic convolution of Keys, for a place that lies the share ``beyond`` of a step beyond the
    second of them."""
    t = beyond
    return (
        ((2.0 - t) * t - 1.0) * t / 2.0,
        ((3.0 * t - 5.0) * t * t + 2.0) / 2.0,
        ((4.0 - 3.0 * t) * t + 1.0) * t / 2.0,
        (t - 1.0) * t * t / 2.0,
    )


def _numbers(seed: int, stream: str, *names: np.ndarray) -> np.ndarray:
    """A number above 0 and below 1, each alike likely, for every set of whole numbers in the
    arrays ``names``: a hash of the seed, of the stream and of these."""
    words = np.random.SeedSequence([checked_seed(seed), STREAMS[stream]]).generate_state(
        1, np.uint64
    )
    for name in names:
        whole = np.atleast_1d(np.asarray(name)).astype(np.int64)
        words = _mixed(words ^ whole.view(np.uint64))
    return ((words >> np.uint64(11)).astype(np.float64) + 0.5) * 2.0**-53


def _mixed(words: np.ndarray) -> np.ndarray:
    """One step of splitmix64: words of 64 bits of which every bit hangs on every bit of what
    was given."""
    words = words + np.uint64(0x9E3779B97F4A7C15)
    words = (words ^ (words >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    words = (words ^ (words >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return words ^ (words >> np.uint64(31))
