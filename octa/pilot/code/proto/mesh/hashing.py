"""Random numbers that are fixed in the tissue of one eye.

Every number is a pure function of (seed of the eye, stream, integer keys): the same tissue
gets the same number whatever field of view asks for it, in whatever order. Nothing here
touches the random generator of the growth engine.
"""

from __future__ import annotations

import numpy as np

MASK = np.uint64(0xFFFFFFFFFFFFFFFF)

# streams (one number per rule; never reuse one)
TRAITS = 11
SEED_JITTER, SEED_MARK, STAR, ABSORB, WOBBLE, CALIBRE = 21, 22, 23, 24, 25, 26
PATH_ROLE, SITE_ROLE, PORT_MARK, VORTEX, FEEDER, CROSSING, UNDULATION, LINK = 31, 32, 33, 34, 35, 36, 37, 38
CHANNEL = 41


def _mix(x: np.ndarray) -> np.ndarray:
    """splitmix64 finaliser on uint64 arrays."""
    x = (x + np.uint64(0x9E3779B97F4A7C15)) & MASK
    x = ((x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)) & MASK
    x = ((x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)) & MASK
    return x ^ (x >> np.uint64(31))


def bits(seed: int, stream: int, *keys: np.ndarray | int) -> np.ndarray:
    """64 pseudo-random bits for every combination of integer keys (broadcast together)."""
    with np.errstate(over="ignore"):
        state = _mix(np.uint64(seed % (1 << 63)) ^ _mix(np.uint64(stream)))
        for key in keys:
            key = np.asarray(key).astype(np.int64).astype(np.uint64)
            state = _mix(state ^ _mix(key + np.uint64(0x632BE59BD9B4E019)))
    return np.asarray(state)


def uniform(seed: int, stream: int, *keys: np.ndarray | int) -> np.ndarray:
    """Uniform numbers in [0, 1)."""
    return (bits(seed, stream, *keys) >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def normal(seed: int, stream: int, *keys: np.ndarray | int) -> np.ndarray:
    """Standard normal numbers (Box-Muller on two uniform numbers)."""
    u1 = uniform(seed, stream, *keys, 1)
    u2 = uniform(seed, stream, *keys, 2)
    return np.sqrt(-2.0 * np.log(1.0 - u1)) * np.cos(2.0 * np.pi * u2)


def waves(seed: int, stream: int, lengths: tuple[float, ...], count: int = 24):
    """Plane waves whose sum is a smooth noise of unit variance over the retina (the pattern
    of ``geometry._waves``), keyed by the seed instead of a CRC of the landmarks."""
    rng = np.random.default_rng([int(seed), int(stream)])
    length = np.resize(np.asarray(lengths, dtype=float), count)
    vectors = rng.normal(size=(count, 2)) / length[:, None]
    return vectors, rng.uniform(0.0, 2.0 * np.pi, count)


def noise(xy: np.ndarray, wave: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """The smooth noise of ``wave`` at points (mm)."""
    vectors, phase = wave
    return np.sqrt(2.0 / len(phase)) * np.cos(np.asarray(xy) @ vectors.T + phase).sum(axis=1)
