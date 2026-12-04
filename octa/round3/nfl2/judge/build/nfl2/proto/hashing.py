"""Randomness that is a hash of whole-number names of the tissue, and nothing else.

``hash_u64(key, stream, *names)`` mixes the key of the eye, the number of a use (stream) and any
number of integer names (a lattice cell, an arm, a step) with the finaliser of splitmix64, as
section 6.1 of the specification says. No generator of numpy.random is made or used here, and no
floating-point number is ever hashed: a place is named by the lattice cell that holds it.
"""

from __future__ import annotations

import numpy as np
from scipy.special import ndtri

_C1 = np.uint64(0x9E3779B97F4A7C15)
_C2 = np.uint64(0xBF58476D1CE4E5B9)
_C3 = np.uint64(0x94D049BB133111EB)
_S30, _S27, _S31, _S11 = np.uint64(30), np.uint64(27), np.uint64(31), np.uint64(11)

STREAMS = dict(
    seeds_svp=51001, seeds_icp=51002, seeds_dcp=51003, place=51010, wobble=51011, branch=51012, prune=51013,
    lumen=51014, inlet=51015, bridge=51016, axis=51020, swirl=51021, lumen_noise=51022, density_noise=51023, vortex=51024,
    edge=51025, wave2=51026, rim=51027,
    sleeve=51030, ring_lumen=51031, planes=51032, tie=51033,  # round 3
    # round 3, third stage: the bed of the nerve fibre layer by rule 3.6 (each use hashes the sheet as its first name)
    rpc_cells=51040, rpc_keep=51041, rpc_priority=51042, rpc_length=51043, rpc_join=51044, rpc_lumen=51045, nh_places=51046,
    # round 3, fourth stage (nh_places is read by nothing now): the wander of a course, the stop before a wall, the side of a link, the number of a foot of an ear
    rpc_wander=51047, rpc_link=51048, rpc_side=51049, rpc_ear=51050,
)


def mix(z: np.ndarray) -> np.ndarray:
    """The finaliser of splitmix64 on unsigned 64-bit numbers (wrapping arithmetic)."""
    with np.errstate(over="ignore"):
        z = np.asarray(z, np.uint64) + _C1
        z = (z ^ (z >> _S30)) * _C2
        z = (z ^ (z >> _S27)) * _C3
        return z ^ (z >> _S31)


def seed_key(seed: int) -> np.uint64:
    """The first 64-bit word of numpy's SeedSequence of the seed: seeds of any length are different eyes."""
    return np.uint64(np.random.SeedSequence(int(seed)).generate_state(1, np.uint64)[0])


def as_u64(names: np.ndarray | int) -> np.ndarray:
    """Whole numbers (also negative ones) as unsigned 64-bit names."""
    return np.asarray(names).astype(np.int64).astype(np.uint64)


def hash_u64(key: np.ndarray | np.uint64, stream: int, *names: np.ndarray | int) -> np.ndarray:
    h = mix(np.asarray(key, np.uint64) ^ mix(np.uint64(stream)))
    for name in names:
        h = mix(h ^ mix(as_u64(name)))
    return h


def u01(h: np.ndarray) -> np.ndarray:
    """A hash as a number in [0, 1)."""
    return (np.asarray(h, np.uint64) >> _S11).astype(np.float64) * (1.0 / 9007199254740992.0)


def hash01(key, stream: int, *names) -> np.ndarray:
    return u01(hash_u64(key, stream, *names))


def normal(h: np.ndarray) -> np.ndarray:
    return ndtri(np.clip(u01(h), 2.0**-53, 1.0 - 2.0**-53))


def hash_normal(key, stream: int, *names) -> np.ndarray:
    return normal(hash_u64(key, stream, *names))


def cell_names(x: np.ndarray, y: np.ndarray, pitch: float = 0.001) -> tuple[np.ndarray, np.ndarray]:
    """The whole-number name of the lattice cell (default 1 um) that holds each place."""
    return np.floor(np.asarray(x, float) / pitch).astype(np.int64), np.floor(np.asarray(y, float) / pitch).astype(np.int64)


class Noise:
    """A smooth field of unit variance at absolute places (mm): sqrt(2 / waves) times the sum of
    ``waves`` plane waves whose direction, phase and wavelength (log-uniform between the two
    given) are hashes of (key, stream, component, wave number). Evaluated element by element."""

    def __init__(self, key: np.uint64, stream: int, wavelengths: tuple[float, float], waves: int = 24, components: int = 1):
        self.fields = []
        k = np.arange(waves)
        for c in range(components):
            length = np.exp(np.log(wavelengths[0]) + (np.log(wavelengths[1]) - np.log(wavelengths[0])) * hash01(key, stream, c, k, 0))
            angle = 2 * np.pi * hash01(key, stream, c, k, 1)
            phase = 2 * np.pi * hash01(key, stream, c, k, 2)
            self.fields.append((2 * np.pi / length * np.cos(angle), 2 * np.pi / length * np.sin(angle), phase))
        self.norm = np.sqrt(2.0 / waves)

    def __call__(self, x: np.ndarray, y: np.ndarray, component: int = 0) -> np.ndarray:
        kx, ky, phase = self.fields[component]
        x, y = np.asarray(x, float), np.asarray(y, float)
        out = np.zeros(x.shape)
        for a, b, c in zip(kx, ky, phase):
            out += np.cos(a * x + b * y + c)
        return self.norm * out
