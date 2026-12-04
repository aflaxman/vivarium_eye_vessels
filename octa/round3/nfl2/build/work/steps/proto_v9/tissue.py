"""Randomness that is fixed in the tissue of an eye, and the mesh maker built on it.

Three sources, all keyed by ``[seed, stream, ...]`` and none of them the generator of growth:

* smooth fields: sums of plane waves at absolute coordinates (``Noise``);
* points: a Poisson process drawn tile by tile, each tile with a generator of its own
  (``candidates``), thinned by a rule that looks only at the neighbours of a point
  (``thin``), so that the same tissue has the same points in every field of view;
* marks carried by those points, from which every later choice (which edge is removed,
  which way a vessel bows) is computed.

"""

from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree

TILE = 0.25  # mm
TILE_OFFSET = 1 << 20  # tiles are numbered from a corner far outside any retina
GOLD = 0.6180339887498949


class Noise:
    """A smooth random field of unit variance at absolute positions (mm)."""

    def __init__(self, seed: int, stream: int, wavelengths: tuple[float, float], waves: int = 24, components: int = 1):
        rng = np.random.default_rng([int(seed), int(stream)])
        self.fields = []
        for _ in range(components):
            length = np.exp(rng.uniform(np.log(wavelengths[0]), np.log(wavelengths[1]), waves))
            angle = rng.uniform(0.0, 2 * np.pi, waves)
            self.fields.append(
                (2 * np.pi / length * np.cos(angle), 2 * np.pi / length * np.sin(angle), rng.uniform(0.0, 2 * np.pi, waves))
            )
        self.norm = np.sqrt(2.0 / waves)

    def __call__(self, x: np.ndarray, y: np.ndarray, component: int = 0) -> np.ndarray:
        kx, ky, phase = self.fields[component]
        x, y = np.asarray(x, float), np.asarray(y, float)
        out = np.zeros(x.shape)
        for a, b, c in zip(kx, ky, phase):
            out += np.cos(a * x + b * y + c)
        return self.norm * out


def candidates(seed: int, stream: int, box: tuple[float, float, float, float], density: float) -> tuple[np.ndarray, np.ndarray]:
    """Points of a Poisson process of ``density`` per mm^2 in ``box`` (x0, y0, x1, y1) and a
    mark in (0, 1) for each: the same points whichever box asks for them."""
    x0, y0, x1, y1 = box
    points, marks = [], []
    for ix in range(int(np.floor(x0 / TILE)), int(np.floor(x1 / TILE)) + 1):
        for iy in range(int(np.floor(y0 / TILE)), int(np.floor(y1 / TILE)) + 1):
            rng = np.random.default_rng([int(seed), int(stream), ix + TILE_OFFSET, iy + TILE_OFFSET])
            count = rng.poisson(density * TILE * TILE)
            xy = rng.random((count, 2))
            mark = rng.random(count)
            points.append(np.column_stack([(ix + xy[:, 0]) * TILE, (iy + xy[:, 1]) * TILE]))
            marks.append(mark)
    points, marks = np.vstack(points), np.concatenate(marks)
    keep = (points[:, 0] >= x0) & (points[:, 0] < x1) & (points[:, 1] >= y0) & (points[:, 1] < y1)
    return points[keep], marks[keep]


def thin(points: np.ndarray, marks: np.ndarray, along: np.ndarray, across: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """Which points stay: a point goes when a point with a lower mark lies inside its ellipse
    (semi-axes ``along`` and ``across`` mm, the long one in ``direction``, a unit vector per
    point). The rule reads nothing beyond ``along`` from a point, so it is the same in every
    field of view that holds the point and its surroundings."""
    reach = float(np.max(along))
    pairs = cKDTree(points).query_pairs(reach, output_type="ndarray")
    if len(pairs) == 0:
        return np.ones(len(points), bool)
    i, j = np.concatenate([pairs[:, 0], pairs[:, 1]]), np.concatenate([pairs[:, 1], pairs[:, 0]])
    delta = points[j] - points[i]
    u = delta[:, 0] * direction[i, 0] + delta[:, 1] * direction[i, 1]
    v = -delta[:, 0] * direction[i, 1] + delta[:, 1] * direction[i, 0]
    inside = (u / along[i]) ** 2 + (v / across[i]) ** 2 < 1.0
    killed = np.zeros(len(points), bool)
    killed[i[inside & (marks[j] < marks[i])]] = True
    return ~killed


def settle(points: np.ndarray, marks: np.ndarray, radius: np.ndarray, rounds: int = 6) -> np.ndarray:
    """Which points stay when no two that stay may be closer than the mean of their radii.

    In each round a point that is still undecided stays if it has the lowest mark among the
    undecided points within its reach, and the undecided points within reach of a point that
    stays go. After ``rounds`` rounds the rest goes. What becomes of a point is therefore
    fixed by the points within ``2 * rounds`` radii of it: the same in every field of view
    that holds them.
    """
    n = len(points)
    stay = np.zeros(n, bool)
    if n == 0:
        return stay
    pairs = cKDTree(points).query_pairs(float(np.max(radius)), output_type="ndarray")
    if len(pairs) == 0:
        return np.ones(n, bool)
    i, j = pairs[:, 0], pairs[:, 1]
    near = np.hypot(*(points[i] - points[j]).T) < 0.5 * (radius[i] + radius[j])
    i, j = i[near], j[near]
    open_ = np.ones(n, bool)
    for _ in range(rounds):
        live = open_[i] & open_[j]
        lowest = np.where(open_, marks, np.inf)
        best = lowest.copy()
        np.minimum.at(best, i[live], lowest[j[live]])
        np.minimum.at(best, j[live], lowest[i[live]])
        winner = open_ & (marks <= best)
        stay |= winner
        open_ &= ~winner
        lost = np.zeros(n, bool)
        lost[j[winner[i]]] = True
        lost[i[winner[j]]] = True
        open_ &= ~lost
        if not open_.any():
            break
    return stay


def edge_mark(mark_a: np.ndarray, mark_b: np.ndarray, salt: float = 0.0) -> np.ndarray:
    """A number in (0, 1) for an edge, from the marks of the two points that it joins."""
    lo, hi = np.minimum(mark_a, mark_b), np.maximum(mark_a, mark_b)
    return np.mod((lo * 7919.0 + hi * 104729.0 + salt) * 1e3 * GOLD, 1.0)
