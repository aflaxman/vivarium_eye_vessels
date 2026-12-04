"""Randomness that is fixed in the tissue of one eye.

Nothing here touches the generator of the growth engine. Every number is a function of
the seed of the eye, of a stream number and of a place or an identity that the tissue
has whatever field of view asks for it: the index of a lattice cell at absolute
coordinates, the id of a tissue site or of a node of the node table. Two fields of one
eye that overlap therefore get the same numbers where they overlap.
"""

from __future__ import annotations

import numpy as np

# Stream numbers. One per use, never reused.
TRAITS = 11
OUTLINE = 12
LATTICE = 20  # + bed, + 10 * sheet
THIN = 30
DEPTH = 40
LUMEN = 50
WOBBLE = 60
SPROUT = 70
DIVE = 80
VORTEX = 90
ICP_VENULE = 100
A1 = 110
CROSSING = 120
LINK = 130
SIDE = 140
FEED = 150
DRAIN = 160

_GOLDEN = np.uint64(0x9E3779B97F4A7C15)
_M1 = np.uint64(0xBF58476D1CE4E5B9)
_M2 = np.uint64(0x94D049BB133111EB)


def _mix(z: np.ndarray) -> np.ndarray:
    """The finaliser of splitmix64 on unsigned 64-bit numbers."""
    z = z + _GOLDEN
    z = (z ^ (z >> np.uint64(30))) * _M1
    z = (z ^ (z >> np.uint64(27))) * _M2
    return z ^ (z >> np.uint64(31))


def hash_u64(seed: int, stream: int, *keys: np.ndarray) -> np.ndarray:
    """One 64-bit number per entry of the integer arrays ``keys`` (broadcast together)."""
    with np.errstate(over="ignore"):
        h = _mix(np.uint64(int(seed) % 2**64) ^ _mix(np.uint64(int(stream))))
        for key in keys:
            k = np.asarray(key).astype(np.int64).view(np.uint64)
            h = _mix(h ^ _mix(k))
    return h


def hash01(seed: int, stream: int, *keys: np.ndarray) -> np.ndarray:
    """Uniform numbers in [0, 1), one per entry of ``keys``."""
    return (hash_u64(seed, stream, *keys) >> np.uint64(11)).astype(np.float64) / 2.0**53


def hash_normal(seed: int, stream: int, *keys: np.ndarray) -> np.ndarray:
    """Standard normal numbers, one per entry of ``keys`` (Box-Muller on two hashes)."""
    u1 = hash01(seed, stream, *keys, np.int64(1))
    u2 = hash01(seed, stream, *keys, np.int64(2))
    return np.sqrt(-2.0 * np.log(np.maximum(u1, 1e-300))) * np.cos(2.0 * np.pi * u2)


def traits(seed: int, count: int = 24) -> np.ndarray:
    """Standard normal variates of the eye, cut off at two standard deviations as the
    growth engine cuts its own."""
    rng = np.random.default_rng([int(seed), TRAITS])
    return np.clip(rng.normal(0.0, 1.0, count), -2.0, 2.0)


def uniforms(seed: int, stream: int, count: int) -> np.ndarray:
    return np.random.default_rng([int(seed), int(stream)]).random(count)


def waves(
    seed: int, stream: int, lengths: tuple[float, ...], count: int = 24
) -> tuple[np.ndarray, np.ndarray]:
    """Plane waves whose sum is a smooth noise of unit variance over the retina, with
    correlation lengths ``lengths`` (mm) in equal shares; as geometry._waves, but keyed
    by the seed, which cannot collide."""
    rng = np.random.default_rng([int(seed), int(stream)])
    length = np.resize(np.asarray(lengths, dtype=float), count)
    vectors = rng.normal(size=(count, 2)) / length[:, None]
    return vectors, rng.uniform(0.0, 2.0 * np.pi, count)


def noise(xy: np.ndarray, field: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    vectors, phase = field
    # (element by element, not by a matrix product: the same place gives the same number
    # to the last digit wherever it stands in the array)
    argument = xy[:, :1] * vectors[None, :, 0] + xy[:, 1:] * vectors[None, :, 1] + phase
    return np.sqrt(2.0 / len(phase)) * np.cos(argument).sum(axis=1)


def lattice(
    seed: int, stream: int, spacing: float, box: tuple[float, float, float, float], jitter: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The points of a jittered triangular lattice at absolute coordinates that fall in
    ``box`` (x0, x1, y0, y1), with the indices of their cells.

    A point belongs to its lattice cell: its jitter is a hash of the cell index, so the
    same points come back for every box that holds them.
    """
    x0, x1, y0, y1 = box
    row = spacing * np.sqrt(3.0) / 2.0
    j = np.arange(int(np.floor(y0 / row)) - 2, int(np.ceil(y1 / row)) + 3)
    i = np.arange(int(np.floor(x0 / spacing)) - 2, int(np.ceil(x1 / spacing)) + 3)
    ii, jj = np.meshgrid(i, j)
    ii, jj = ii.ravel(), jj.ravel()
    radius = jitter * spacing * np.sqrt(hash01(seed, stream, ii, jj, np.int64(1)))
    angle = 2.0 * np.pi * hash01(seed, stream, ii, jj, np.int64(2))
    x = spacing * (ii + 0.5 * (jj & 1)) + radius * np.cos(angle)
    y = row * jj + radius * np.sin(angle)
    keep = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    return np.column_stack([x[keep], y[keep]]), ii[keep], jj[keep]
