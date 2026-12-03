"""Randomness that is fixed in the tissue of one eye.

Nothing here makes or advances a random generator, that of the growth engine least of
all. Every number is a hash: a function of the eye, of a stream number that stands for
one use, and of whole numbers that name something the tissue has whatever field of view
asks for it: the two indices of a lattice cell at absolute coordinates, a tissue site
with the type of its vessel, the number of a wave. Two fields of one eye that overlap
therefore get the same numbers where they overlap.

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

Lengths are mm and coordinates are those of the growth engine: the fovea at the origin.
What a function cannot use it refuses in a sentence: a stream that ``STREAMS`` does not
have, a box that is inside out, a noise of no waves.
"""

from __future__ import annotations

import math
import operator
from numbers import Real

import numpy as np
from scipy.special import ndtri

# x0, x1, y0, y1 (mm): the places with x0 <= x < x1 and y0 <= y < y1
Box = tuple[float, float, float, float]

_PER_BED = ("cells", "cell_keep", "cell_priority", "cell_thin", "patch", "depth_noise")
_PER_SHEET = ("rpc_cells", "rpc_keep", "rpc_priority")
# One stream per use, never reused, numbered from 0 in this order. The uses of one bed (1
# superficial, 2 intermediate, 3 deep) and of one sheet of the bed of the nerve fibre layer
# (0, 1, 2) follow each other and carry its number in their name. A new use gets a new
# name at the end.
#
# Five streams are read, all by the layer model: traits, ring_noise and depth_noise_1 to
# depth_noise_3. The layers of every eye follow from their numbers, which therefore stay
# as they are. The other 42 are the uses of one design of the capillary beds, of which
# the package holds nothing. They stand until a generator of beds is in the package:
# until a network has been made with one of them, its name and its number may give way
# to those of the uses that the generator has.
STREAMS: dict[str, int] = {
    name: number
    for number, name in enumerate(
        (
            "traits",
            "ring_noise",
            "ring_cells",
            *(f"{use}_{bed}" for bed in (1, 2, 3) for use in _PER_BED),
            "sleeve_ragged",
            *(f"{use}_{sheet}" for sheet in (0, 1, 2) for use in _PER_SHEET),
            "rpc_length",
            "rpc_join",
            "places",
            "place_move",
            "place_pair",
            "venous_kind",
            "collecting_foot",
            "collecting_priority",
            "crossing",
            "swing_side",
            "warp_x",
            "warp_y",
            "lumen",
            "edge",
            "strand",
            "pathway",
        )
    )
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
    last = len(STREAMS) - 1
    if number > last and not any_stream:
        raise ValueError(
            f"The stream of a hash is a number of tissue.STREAMS, 0 to {last}, one for "
            f"every use; got {number}. A new use takes a new name at the end of STREAMS, "
            "so that no two uses share their numbers."
        )
    if number >= 2**64:
        raise ValueError(
            f"The stream of a hash is a whole number of at most 64 bits, got {number}."
        )
    return number


def hash_u64(
    key: np.uint64, stream: int, *keys: np.ndarray, any_stream: bool = False
) -> np.ndarray:
    """One unsigned 64-bit number per entry of the whole-number arrays ``keys``.

    ``key`` is the eye (:func:`seed_key`), ``stream`` the use (a number of ``STREAMS``)
    and ``keys``, which are broadcast together, name what the number belongs to; a key
    may be a single whole number. Where one name needs several numbers, the number of
    the draw is the last key. The result depends on the order of the keys and is the
    same on every machine: h = mix(key xor mix(stream)), then h = mix(h xor mix(k)) for
    every key k, mix being the finaliser of splitmix64.

    A stream that ``STREAMS`` does not have is refused: two uses that took such a number
    each for itself would share every random number without a word. ``any_stream``
    takes any whole number of 64 bits for one, for a hash that is no use of the tissue.
    """
    if not isinstance(key, np.uint64):
        raise TypeError(
            "The key of an eye is the 64-bit number that seed_key makes of its seed, "
            f"got {key!r}."
        )
    stream = _stream(stream, any_stream)
    # the arithmetic is modulo 2^64 by intent, also where numpy is set to raise
    with np.errstate(over="ignore"):
        h = _mix(key ^ _mix(np.uint64(stream)))
        for k in keys:
            h = _mix(h ^ _mix(_unsigned(k)))
    return h


def hash01(
    key: np.uint64, stream: int, *keys: np.ndarray, any_stream: bool = False
) -> np.ndarray:
    """Uniform numbers in [0, 1), one per entry of ``keys``: the upper 53 bits of
    :func:`hash_u64` as multiples of 2^-53."""
    hashes = hash_u64(key, stream, *keys, any_stream=any_stream)
    return (hashes >> np.uint64(11)).astype(np.float64) / 2.0**53


def hash_normal(
    key: np.uint64, stream: int, *keys: np.ndarray, any_stream: bool = False
) -> np.ndarray:
    """Standard normal numbers, one per entry of ``keys``: the normal quantile of one
    hash each, which lies within 8.3 of zero."""
    uniform = hash01(key, stream, *keys, any_stream=any_stream)
    return ndtri(np.clip(uniform, 2.0**-53, 1.0 - 2.0**-53))


def trait(key: np.uint64, index: int) -> float:
    """The standard normal number from which trait ``index`` of an eye is made: the
    normal number of ``index`` in the stream ``traits``, cut off at two standard
    deviations as the growth engine cuts its own.

    A new trait takes a new index, and the index of a trait that is read stays as it is:
    what is made of it would otherwise be another eye.
    """
    return float(np.clip(hash_normal(key, STREAMS["traits"], index), -2.0, 2.0))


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


def waves(
    key: np.uint64, stream: int, lengths: tuple[float, float], count: int = 24
) -> tuple[np.ndarray, np.ndarray]:
    """Plane waves whose sum is a smooth noise of unit variance over the retina: their
    wave vectors (count, 2), in radians per mm, and their phases (count,).

    Every wave has a direction and a phase that are uniform in 0 to 2 pi and a
    wavelength between the two ``lengths`` (mm) that is uniform in its logarithm; the
    three are hashes of the number of the wave. A noise of several components takes one
    stream for each. ``count`` is the number of waves, one or more.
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
    number = np.arange(count, dtype=np.int64)
    direction = (2.0 * np.pi * hash01(key, stream, number, np.int64(1))).tolist()
    phase = 2.0 * np.pi * hash01(key, stream, number, np.int64(2))
    share = hash01(key, stream, number, np.int64(3)).tolist()
    # one wave at a time with the functions of the C library, whose last digit does not
    # depend on the instructions that numpy finds on a processor
    per_mm = [2.0 * math.pi / (shortest * (longest / shortest) ** s) for s in share]
    vectors = [(k * math.cos(a), k * math.sin(a)) for k, a in zip(per_mm, direction)]
    return np.array(vectors, dtype=float).reshape(count, 2), phase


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
