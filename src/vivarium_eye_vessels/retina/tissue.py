"""Randomness that is fixed in the tissue of one eye.

Nothing here makes or advances a random generator, that of the growth engine least of
all. Every number is a hash: a function of the eye, of a stream number that stands for
one use, and of whole numbers that name something the tissue has whatever field of view
asks for it: the two indices of a lattice cell at absolute coordinates, a tissue site
with the type of its vessel, the number of a wave. Two fields of one eye that overlap
therefore get the same numbers where they overlap.

What a hash made can be the key of further hashes: the key of a bed, the name of a
growing tip or of a strand is the key of the numbers that belong to it, one name or a
whole array of them. A place has no number of its own. It is named by the cell of a
lattice at absolute coordinates that holds it (:func:`cell_names`), the cell of 1 um
unless another is asked for.

A hash is whole-number arithmetic and the same on every machine. What is made of it with
a square root, a cosine or a normal quantile (the place of a lattice point, a noise, a
normal number) can differ in its last digit from one numerical library to another. Two
things are therefore never a key of a hash: a floating-point number, whose last digit
would become another random number, and a row number of a table, which another order of
the rows would change.

    key = seed_key(seed)                                   # the eye
    stream = STREAMS["ring_noise"]                         # one use, by its name
    u = hash01(key, stream, cell_i, cell_j)                # one number per cell, in [0, 1)
    points, i, j = lattice(key, stream, 0.05, (-1.0, 1.0, -1.0, 1.0), 0.3)
    field = waves(key, stream, (0.10, 0.40))
    value = noise(points, field)                           # smooth, of unit variance
    third = waves(key, STREAMS["patch"], (0.25, 0.7), component=2)   # one noise of several

    bed = hash_u64(key, STREAMS["bed"], 1)                 # a name that a hash made
    i, j = cell_names(x, y)                                # the 1 um cells of places
    names = hash_u64(bed, STREAMS["lumen"], i, j)          # the key may be such a name
    z = normal_of(rehash(names))                           # a normal number of each name

Lengths are mm and coordinates are those of the growth engine: the fovea at the origin.
What a function cannot use it refuses in a sentence: a stream that ``STREAMS`` does not
have, a box that is inside out, a noise of no waves.
"""

from __future__ import annotations

import math
import operator
from numbers import Integral, Real

import numpy as np
from scipy.special import ndtri

# x0, x1, y0, y1 (mm): the places with x0 <= x < x1 and y0 <= y < y1
Box = tuple[float, float, float, float]

# One stream per use, never reused: a new use gets a new name and a new number, and a
# number that has made a tissue is not given to another use. The numbers are not
# consecutive.
#
# The first five are read by the layer model, and the layers of every eye follow from
# their numbers. The next 32 are the uses of the pattern of the capillary beds, under
# the numbers with which that pattern was built and measured, so that the tissue of an
# eye is the tissue that was measured. The last 23 are the uses of a field with side
# trees: 13 of the beds that are laid in lines (``lines``), four of the side trees
# themselves (``side_trees``), two of the crowns of the deep bed (``crowns``), two of the
# strands of the two deeper beds and two of the ways on which the deep one drains. Another
# number for a use is another tissue in every eye.
#
# The numbers 52020 to 52024 were those of an earlier generator of side trees, 52041 that
# of an unevenness which the lines no longer have, and 52057 that of turns which the drawn
# vessels no longer have. Nothing reads them any more, and they are not given out again.
STREAMS: dict[str, int] = {
    # the layer model
    "traits": 0,
    "ring_noise": 1,  # the wobble of the outlines about the fovea
    "depth_noise_1": 8,  # the depth of the superficial bed from place to place,
    "depth_noise_2": 14,  # of the intermediate
    "depth_noise_3": 20,  # and of the deep bed
    # the pattern of the capillary beds
    "bed": 777,  # the key of a bed
    "seeds_1": 51001,  # the seeds of the superficial bed, their tips and the names of those;
    "seeds_2": 51002,  # of the intermediate
    "seeds_3": 51003,  # and of the deep bed
    "place": 51010,  # the places at which a bed meets the trees: ranks, tips, arms
    "wobble": 51011,  # a tip: its gain, its own turn, the side on which a barred tip tries
    "branch": 51012,  # a tip: its life and its branches; the tips of the second wave
    "rank": 51013,  # the rank of a tip, and of a piece where a small mesh loses a side
    "lumen": 51014,  # the name of a piece; the lumen of a capillary between beds
    "bridge": 51016,  # which nodes get a capillary between beds
    "axis": 51020,  # the orientation that is the tissue's own
    "swirl": 51021,  # the swirl of a collecting venule
    "ripple": 51022,  # the ripple of a lumen along its vessel
    "patch": 51023,  # the patchiness of a bed; the lumens of the three beds in lines
    "collecting": 51024,  # the bow of a collecting venule
    "edge": 51025,  # the ragged inner edges of the two deeper beds, and of deep lines
    "second_wave": 51026,  # the places of the second wave of growth
    "rim": 51027,  # where the pull along the avascular zone acts
    "sleeve": 51030,  # the clearance along an artery
    "ring": 51031,  # the terminal ring: its lumen, the vessels that leave it, its gaps
    # the level of a junction and of a strand in the intermediate bed; its depth in lines
    "levels": 51032,
    "pathway_kind": 52001,  # the kind of a pathway
    "collecting_begin": 52002,  # where a collecting venule begins
    "crossing": 52003,  # which vessel is on top where an artery and a vein cross
    "course": 52004,  # the bow and the swing of a course
    "warp_x": 52005,  # the waviness of the tissue in x
    "warp_y": 52006,  # and in y; under side trees also the meander of the drawn vessels
    "strand": 52007,  # the name of a vessel between beds
    "pathway": 52008,  # the name of a pathway
    "nfl_points": 52010,  # nerve fibre layer: the points from which a capillary is traced,
    "nfl_capillary": 52011,  # its length, level and lumen, the names of its pieces and ends,
    "nfl_wave": 52012,  # and its sideways wave
    # a bed that is laid in lines
    "line_noise": 52040,  # the noise of whose ridges the lines are made,
    "line_edge": 52042,  # the sides of the inner edge along which they lie,
    "line_wander": 52043,  # how their directions stray over a long way,
    "line_patch": 52044,  # the unevenness of their distance
    "line_steer": 52045,  # and of how closely they keep to their directions,
    "line_rank": 52046,  # the rank of a node of a line,
    "line_join": 52047,  # whether an end goes on to another line,
    "line_wiggle": 52048,  # how their directions stray over a short way
    "line_beyond": 52049,  # and the unevenness of the free strip beside a vessel
    # the side trees of drawn vessels
    "side_tree_port": 52050,  # where branches leave a drawn vessel,
    "side_tree_way": 52051,  # how a branch is planned and runs,
    "side_tree_child": 52052,  # the names of the branches
    "side_tree_node": 52053,  # and those of their nodes
    # and of a bed in lines once more
    "line_left_out": 52054,  # which lines are left out
    # the crowns of the deep bed
    "crown": 52055,  # their names, what a crown is and what its branches are,
    "crown_way": 52056,  # and how a branch strays from step to step
    # and a bed in lines again: the capillaries that cross the gaps between them,
    "line_gap": 52058,  # their names,
    "line_gap_end": 52059,  # where they end
    "line_gap_way": 52060,  # and how they run
    # the strands of the two deeper beds in lines
    "strand_name": 52061,  # their names,
    "strand_sway": 52062,  # and how their lumens go up and down along their way
    # and the ways on which the deep bed drains:
    "way_hold": 52063,  # how far about a foot the lines keep to them,
    "way_free": 52064,  # and how they stray farther out
    # which of two values the numbers of the deep bed of an eye have
    "deep_of_the_eye": 52065,
}

_GOLDEN = np.uint64(0x9E3779B97F4A7C15)
_M1 = np.uint64(0xBF58476D1CE4E5B9)
_M2 = np.uint64(0x94D049BB133111EB)


def seed_key(seed: int) -> np.uint64:
    """The 64-bit number that stands for the eye of ``seed`` in every hash.

    It is the first 64-bit word that numpy's seed sequence makes of the seed, so that
    seeds of any length are different eyes: taken modulo 2^64, a seed and the seed 2^64
    above it would share every number. ``seed`` is a whole number from 0 up, as for the
    growth engine.
    """
    seed = operator.index(seed)
    if seed < 0:
        raise ValueError(f"The seed of an eye is a whole number from 0 up, got {seed}.")
    return np.random.SeedSequence(seed).generate_state(1, np.uint64)[0]


def _mix(z: np.ndarray) -> np.ndarray:
    """The finaliser of splitmix64 on unsigned 64-bit numbers."""
    z = z + _GOLDEN
    z = (z ^ (z >> np.uint64(30))) * _M1
    z = (z ^ (z >> np.uint64(27))) * _M2
    return z ^ (z >> np.uint64(31))


def _unsigned(key: np.ndarray) -> np.ndarray:
    """A key of a hash as unsigned 64-bit numbers: a negative number keeps its bits,
    which are those of the number 2^64 above it."""
    whole = np.asarray(key)
    if whole.dtype.kind not in "iu":
        raise TypeError(
            "A hash is taken of whole numbers of at most 64 bits and of nothing else: "
            f"a key of type {whole.dtype} has to be given as the whole number that names "
            "it in the tissue."
        )
    if whole.dtype == np.uint64:
        return whole
    return whole.astype(np.int64, copy=False).view(np.uint64)


def _stream(stream: int, any_stream: bool) -> int:
    """The number of a stream, or an error that says what a stream is."""
    try:
        number = operator.index(stream)
    except TypeError:
        raise TypeError(
            "The stream of a hash is a number of tissue.STREAMS, like "
            f'STREAMS["ring_noise"]; got {stream!r}.'
        ) from None
    if number < 0:
        raise ValueError(f"The stream of a hash is a whole number from 0 up, got {number}.")
    if not any_stream and number not in STREAMS.values():
        raise ValueError(
            "The stream of a hash is a number of tissue.STREAMS, one for every use; got "
            f"{number}. A new use takes a new name and a new number in STREAMS, so that "
            "no two uses share their numbers."
        )
    if number >= 2**64:
        raise ValueError(
            f"The stream of a hash is a whole number of at most 64 bits, got {number}."
        )
    return number


def _given(value: object) -> str:
    """What was given where unsigned 64-bit numbers are taken, in a few words."""
    if isinstance(value, np.ndarray):
        return f"an array of the type {value.dtype}"
    return repr(value)


def _names(names: np.uint64 | np.ndarray, what: str) -> np.uint64 | np.ndarray:
    """Unsigned 64-bit numbers as they are, or an error that says ``what`` they are
    to be."""
    of_64_bits = isinstance(names, np.ndarray) and names.dtype == np.uint64
    if not (isinstance(names, np.uint64) or of_64_bits):
        raise TypeError(
            f"{what}, as one unsigned 64-bit number or as an array of the type uint64; "
            f"got {_given(names)}."
        )
    return names


def _one_key(key: np.uint64) -> np.uint64:
    """The one key of a trait, of a lattice or of a noise, or an error."""
    if not isinstance(key, np.uint64):
        raise TypeError(
            "The key of a trait, of a lattice and of a noise is one unsigned 64-bit "
            "number: what seed_key makes of the seed of an eye, or one name that a hash "
            f"made; got {_given(key)}."
        )
    return key


def hash_u64(
    key: np.uint64 | np.ndarray, stream: int, *keys: np.ndarray, any_stream: bool = False
) -> np.ndarray:
    """One unsigned 64-bit number per entry of ``key`` and of the whole-number arrays
    ``keys``, which are broadcast together.

    ``key`` is the eye (:func:`seed_key`) or what a hash made: the key of a bed, the
    name of a tip or of a strand is the key of the numbers that belong to it. It is one
    unsigned 64-bit number or an array of the type uint64. ``stream`` is the use (a
    number of ``STREAMS``), and ``keys`` name what the number belongs to; a key may be
    a single whole number. Where one name needs several numbers, the number of the draw
    is the last key. The result depends on the order of the keys and is the same on
    every machine: h = mix(key xor mix(stream)), then h = mix(h xor mix(k)) for every
    key k, mix being the finaliser of splitmix64.

    A stream that ``STREAMS`` does not have is refused: two uses that took such a number
    each for itself would share every random number without a word. ``any_stream``
    takes any whole number of 64 bits for one, for a hash that is no use of the tissue.
    A ``key`` of another type than uint64 is refused with ``TypeError``: a seed is not
    the key of its eye, and a whole number of another type is no name that a hash made.
    """
    key = _names(
        key,
        "The key of a hash is what seed_key makes of the seed of an eye, or names that "
        "a hash made",
    )
    stream = _stream(stream, any_stream)
    # the arithmetic is modulo 2^64 by intent, also where numpy is set to raise
    with np.errstate(over="ignore"):
        h = _mix(key ^ _mix(np.uint64(stream)))
        for k in keys:
            h = _mix(h ^ _mix(_unsigned(k)))
    return h


def _uniform(hashes: np.ndarray) -> np.ndarray:
    """The upper 53 bits of unsigned 64-bit numbers as multiples of 2^-53 in [0, 1)."""
    return (hashes >> np.uint64(11)).astype(np.float64) / 2.0**53


def _normal(hashes: np.ndarray) -> np.ndarray:
    """The normal quantile of the uniform number of each of unsigned 64-bit numbers."""
    return ndtri(np.clip(_uniform(hashes), 2.0**-53, 1.0 - 2.0**-53))


def hash01(
    key: np.uint64 | np.ndarray, stream: int, *keys: np.ndarray, any_stream: bool = False
) -> np.ndarray:
    """Uniform numbers in [0, 1), one per entry of ``key`` and ``keys``: the upper 53
    bits of :func:`hash_u64` as multiples of 2^-53."""
    return _uniform(hash_u64(key, stream, *keys, any_stream=any_stream))


def hash_normal(
    key: np.uint64 | np.ndarray, stream: int, *keys: np.ndarray, any_stream: bool = False
) -> np.ndarray:
    """Standard normal numbers, one per entry of ``key`` and ``keys``: the normal
    quantile of one hash each, which lies within 8.3 of zero."""
    return _normal(hash_u64(key, stream, *keys, any_stream=any_stream))


def rehash(names: np.ndarray) -> np.ndarray:
    """Other names of the same things: every name mixed once more by the finaliser of
    splitmix64, as unsigned 64-bit numbers.

    Where one name has to give a second number that does not follow from what the name
    itself decides, it is the name mixed again: the strand that is named by the least
    name of its pieces takes its own number from that name mixed once more.
    """
    names = _names(names, "rehash takes names that a hash made")
    with np.errstate(over="ignore"):
        return _mix(names)


def normal_of(names: np.ndarray) -> np.ndarray:
    """Standard normal numbers, one per name: of each unsigned 64-bit name the number
    that :func:`hash_normal` makes of a hash, the normal quantile of its upper 53 bits
    as a multiple of 2^-53, held within 2^-53 of 0 and of 1."""
    return _normal(_names(names, "normal_of takes names that a hash made"))


def cell_names(
    x: np.ndarray, y: np.ndarray, pitch: float = 0.001
) -> tuple[np.ndarray, np.ndarray]:
    """The cell of a square lattice at absolute coordinates that holds each place: its
    two indices, floor(x / pitch) and floor(y / pitch), as 64-bit whole numbers.

    They are the name of a place for a hash, which takes no floating-point number: two
    computations of one place that differ in a last digit name it alike, unless a
    coordinate lies within that digit of a border between two cells. ``pitch`` is the
    side of a cell in mm, 1 um unless another is given. Each index has the shape of its
    coordinate, and a place gets the same cell wherever it stands in an array.
    """
    a_number = isinstance(pitch, Real) and not isinstance(pitch, (bool, np.bool_))
    if not (a_number and 0.0 < pitch < math.inf):
        raise ValueError(
            "The pitch of the cells that name a place is a length above 0 mm, "
            f"got {pitch!r}."
        )
    return _cell_index(x, float(pitch)), _cell_index(y, float(pitch))


def _cell_index(coordinate: np.ndarray, pitch: float) -> np.ndarray:
    """floor(coordinate / pitch) as 64-bit whole numbers, or an error where a
    coordinate has no such cell."""
    with np.errstate(all="ignore"):
        cells = np.floor(np.asarray(coordinate, dtype=float) / pitch)
        numbered = np.abs(cells) < 2.0**63
    if not numbered.all():
        without = np.asarray(coordinate, dtype=float)[~numbered].ravel()[:3].tolist()
        raise ValueError(
            "A place has a cell where its coordinates are finite numbers of mm and the "
            f"cell has a 64-bit number; with cells of {pitch} mm that is not so at "
            f"{without}."
        )
    return cells.astype(np.int64)


def trait(key: np.uint64, index: int) -> float:
    """The standard normal number from which trait ``index`` of an eye is made: the
    normal number of ``index`` in the stream ``traits``, cut off at two standard
    deviations as the growth engine cuts its own.

    A new trait takes a new index, and the index of a trait that is read stays as it is:
    what is made of it would otherwise be another eye.
    """
    normal = hash_normal(_one_key(key), STREAMS["traits"], index)
    return float(np.clip(normal, -2.0, 2.0))


def _box(box: Box) -> Box:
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


def _cells(
    columns: tuple[float, float], rows: tuple[float, float], jitter: float
) -> tuple[np.ndarray, np.ndarray]:
    """The indices (i, j) of every lattice cell whose point can lie in a box that spans
    ``columns`` and ``rows``, both in cells; row after row."""
    if not jitter >= 0.0:
        raise ValueError(
            f"The jitter of a lattice is a share of its spacing from 0 up, got {jitter}."
        )
    margin = 2 + int(np.ceil(1.2 * jitter))
    i = np.arange(
        int(np.floor(columns[0])) - margin,
        int(np.ceil(columns[1])) + margin + 1,
        dtype=np.int64,
    )
    j = np.arange(
        int(np.floor(rows[0])) - margin, int(np.ceil(rows[1])) + margin + 1, dtype=np.int64
    )
    i, j = np.meshgrid(i, j)
    return i.ravel(), j.ravel()


def _displacement(
    key: np.uint64, stream: int, i: np.ndarray, j: np.ndarray, reach: float
) -> tuple[np.ndarray, np.ndarray]:
    """How far the points of the cells (i, j) lie from the places of their cells, in x
    and in y: anywhere in the disc of radius ``reach`` with the same chance."""
    key = _one_key(key)
    radius = reach * np.sqrt(hash01(key, stream, i, j, np.int64(1)))
    direction = 2.0 * np.pi * hash01(key, stream, i, j, np.int64(2))
    return radius * np.cos(direction), radius * np.sin(direction)


def lattice(
    key: np.uint64, stream: int, spacing: float, box: Box, jitter: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The points (n, 2) of a jittered triangular lattice at absolute coordinates that
    fall in ``box``, and the two indices of the cell of each.

    The place of cell (i, j) is ``spacing`` times (i + (j mod 2) / 2, j sqrt(3) / 2), and
    its point lies up to ``jitter`` spacings from it. A point belongs to its cell: where
    it lies is a hash of the two indices. So the same points come back, to the last
    digit and in the same order, from every box that holds them. A box without width or
    height holds none; one that is inside out, or has a bound that is no number, is
    refused.
    """
    if not spacing > 0.0:
        raise ValueError(f"The spacing of a lattice is a length above 0 mm, got {spacing}.")
    x0, x1, y0, y1 = _box(box)
    row = spacing * np.sqrt(3.0) / 2.0
    i, j = _cells((x0 / spacing, x1 / spacing), (y0 / row, y1 / row), jitter)
    dx, dy = _displacement(key, stream, i, j, jitter * spacing)
    x = spacing * (i + 0.5 * (j & 1)) + dx
    y = row * j + dy
    keep = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    return np.column_stack([x[keep], y[keep]]), i[keep], j[keep]


def square_lattice(
    key: np.uint64, stream: int, pitch: float, angle: float, box: Box, jitter: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The points (n, 2) of a jittered square lattice, turned by ``angle`` (radians)
    about the origin, that fall in ``box``, and the two indices of the cell of each.

    The place of cell (i, j) is ``pitch`` times (i + 0.5, j + 0.5), turned, and its point
    lies up to ``jitter`` pitches from it. As in :func:`lattice`, the same points come
    back from every box that holds them.
    """
    if not pitch > 0.0:
        raise ValueError(f"The pitch of a lattice is a length above 0 mm, got {pitch}.")
    if not math.isfinite(angle):
        raise ValueError(f"The angle of a lattice is a number of radians, got {angle}.")
    x0, x1, y0, y1 = _box(box)
    cosine, sine = math.cos(angle), math.sin(angle)
    corner_x, corner_y = np.array([x0, x0, x1, x1]), np.array([y0, y1, y0, y1])
    along = (corner_x * cosine + corner_y * sine) / pitch
    across = (corner_y * cosine - corner_x * sine) / pitch
    i, j = _cells((along.min(), along.max()), (across.min(), across.max()), jitter)
    dx, dy = _displacement(key, stream, i, j, jitter * pitch)
    u, v = pitch * (i + 0.5), pitch * (j + 0.5)
    x = u * cosine - v * sine + dx
    y = u * sine + v * cosine + dy
    keep = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    return np.column_stack([x[keep], y[keep]]), i[keep], j[keep]


def _component(component: int) -> np.int64:
    """The number of a component of a noise, or an error that says what one is."""
    said = (
        "The component of a noise is a whole number from 0 up, or None for a noise that "
        f"is made without components; got {component!r}."
    )
    if not isinstance(component, Integral) or isinstance(component, (bool, np.bool_)):
        raise TypeError(said)
    if not 0 <= component < 2**63:
        raise ValueError(said)
    return np.int64(component)


def waves(
    key: np.uint64,
    stream: int,
    lengths: tuple[float, float],
    count: int = 24,
    component: int | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Plane waves whose sum is a smooth noise of unit variance over the retina: their
    wave vectors (count, 2), in radians per mm, and their phases (count,).

    Every wave has a direction and a phase that are uniform in 0 to 2 pi and a
    wavelength between the two ``lengths`` (mm) that is uniform in its logarithm; the
    three are hashes of the number of the wave. ``count`` is the number of waves, one
    or more.

    One stream holds one noise, or several that belong together: its components, each
    a noise of its own under a whole number from 0 up. The three numbers of wave n of
    component c are the hashes of (c, n, 0) for the wavelength, (c, n, 1) for the
    direction and (c, n, 2) for the phase. Without a component they are those of
    (n, 3), (n, 1) and (n, 2): another noise than component 0 of the same stream. The
    noises of the layer model and the two of the waviness of the tissue (``warp_x``,
    ``warp_y``) are made without a component, each in a stream of its own, and every
    other noise of the pattern of the capillary beds with one, 0 where it has no other.
    The two streams of the waviness hold one noise more each, their component 7, by which
    the drawn vessels of a field with side trees wind.

    The two are also computed in two ways, each as the tissue that reads it was made.
    With a wavelength between a and b at the share s of the way, in the logarithm, a
    wave vector without a component is 2 pi / (a (b / a)^s), one wave at a time with
    the functions of the C library. With a component it is 2 pi / exp(ln a + (ln b -
    ln a) s) and the direction is taken with numpy's functions over all waves at once,
    which is the arithmetic that those noises of the pattern were built and measured
    with.
    The two differ in their last digits only, which is enough to matter: grown from a
    noise that differs in its sixteenth digit, a capillary bed comes out as another
    bed. Neither way of computing may therefore be exchanged for the other.
    """
    try:
        shortest, longest = (float(length) for length in lengths)
    except (TypeError, ValueError):
        shortest = longest = math.nan
    if not (0.0 < shortest < math.inf and 0.0 < longest < math.inf):
        raise ValueError(
            "The wavelengths of a noise are two lengths above 0 mm, between which its "
            f"waves lie; got {lengths!r}."
        )
    count = operator.index(count)
    if count < 1:
        raise ValueError(f"A noise is the sum of one wave or more, got {count} waves.")
    key = _one_key(key)
    number = np.arange(count, dtype=np.int64)
    of_noise = () if component is None else (_component(component),)

    def draw(which: int) -> np.ndarray:
        """One uniform number per wave, by the number of the draw."""
        return hash01(key, stream, *of_noise, number, np.int64(which))

    if component is None:
        direction = (2.0 * np.pi * draw(1)).tolist()
        phase = 2.0 * np.pi * draw(2)
        share = draw(3).tolist()
        # one wave at a time with the functions of the C library, whose last digit does
        # not depend on the instructions that numpy finds on a processor
        per_mm = [2.0 * math.pi / (shortest * (longest / shortest) ** s) for s in share]
        vectors = [(k * math.cos(a), k * math.sin(a)) for k, a in zip(per_mm, direction)]
        return np.array(vectors, dtype=float).reshape(count, 2), phase
    # the arithmetic of the pattern of the beds, operation for operation: another order,
    # or another function for one of these, is another last digit and another bed
    wavelength = np.exp(np.log(shortest) + (np.log(longest) - np.log(shortest)) * draw(0))
    turned = 2.0 * np.pi * draw(1)
    phase = 2.0 * np.pi * draw(2)
    along = 2.0 * np.pi / wavelength
    return np.column_stack([along * np.cos(turned), along * np.sin(turned)]), phase


def noise(xy: np.ndarray, field: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """The noise of the waves ``field`` (:func:`waves`) at the places ``xy`` ((n, 2), mm,
    absolute coordinates): one number of zero mean and unit variance for each.

    It is summed wave after wave and element by element, not by a matrix product, so
    that a place gets the same number wherever it stands in the array.
    """
    vectors, phase = field
    xy = np.asarray(xy, dtype=float)
    if xy.ndim == 0 or xy.shape[-1] != 2:
        raise ValueError(
            "The places of a noise are x and y along the last axis of an array, as in "
            f"the shape (n, 2); got the shape {xy.shape}."
        )
    if len(phase) == 0:
        raise ValueError("A noise is the sum of one wave or more; this field has none.")
    x, y = xy[..., 0], xy[..., 1]
    total = np.zeros(x.shape)
    for (per_x, per_y), shift in zip(vectors, phase):
        total += np.cos(x * per_x + y * per_y + shift)
    return np.sqrt(2.0 / len(phase)) * total
