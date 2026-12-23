"""A capillary bed in lines: fine vessels that keep the direction of the tissue, lie at an
even distance from each other and stand on the vessels beside them like the barbs of a
feather.

:func:`lay` makes one such bed in a plane and returns it as a ``beds.Bed``, as the growth of
a bed does, so that whatever reads a grown bed reads this one. It knows nothing of the
retina: it is told the vessels on which the lines stand (:class:`Banks`: drawn vessels, side
trees, the chain of a terminal ring), by functions of the place how much vessel is asked for,
how deep the bed lies, how far outside its inner edge a place lies and where a line may
stand, and the numbers of the pattern (:class:`Rule`).

How a bed is made, in this order:

1. *Directions.* Between an artery and a vein a line goes from the one to the other, along
   the gradient of dV / (dA + dV), the distances to the nearest wall of each kind. Next to a
   vessel it leaves the wall at a slant towards the tip of that vessel. Next to the inner edge
   of the bed it follows the edge, more on some sides than on others. The directions are
   smoothed by diffusion that no vessel takes part in, so that the slants on the two sides of
   a vessel do not cancel, and stray a little from place to place.
2. *Lines.* White noise is filtered, at every place, to the distance and to the direction
   that the lines have there. Where what is left lies above a level is a ridge, and the
   middle of a ridge is a line. Where the ways spread, lines split; where they run together,
   lines end. The filter knows nothing of the vessels: the lines run into them and are cut at
   their walls.
3. *Feet.* A line that was cut at a wall stands on that vessel, at the node of its axis that
   lies ahead of the line.
4. *Ends.* An end in the open goes on to a line that is near and ahead of it, or else leaves
   the plane for the bed below.
5. *Lumens.* A line is widest where it stands on a vessel and thinner from point to point as
   it goes away from it.

The same tissue comes out of every box. Every place is a cell of a lattice at absolute
coordinates, every random number is a hash of whole numbers that name such a cell, the
filters are laid on tiles that lie at fixed places, and every other step reads its
surroundings to a finite distance (:attr:`Rule.reach`).

Lengths are mm. The module makes no random generator and imports ``tissue`` and ``beds``
alone of the package.
"""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Callable
from dataclasses import dataclass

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

# cells of the fine lattice on a side of a tile, and beside it for its filters
_TILE, _PAD = 160, 48
# the filters lie at these steps of the logarithm of the distance between lines, and are
# so wide on that scale
_SCALE_STEP, _SCALE_WIDTH = 0.2, 0.12
# a filter that no cell of a tile asks for by more than this is not laid on it
_LEAST_WEIGHT = 1e-4
# mm: the noises of a bed are computed at points this far apart
_NOISE_SIDE = 0.02
# mm over which the local spread of the filtered noise is taken
_LOCAL = 0.06

_CAPILLARY, _CAPILLARY_OF_A_BED = 3, 7


@dataclass(frozen=True)
class Rule:
    """The numbers of the pattern. Lengths are mm, angles degrees."""

    # the lattice on which lines are found; directions are found on one of twice the side
    cell: float = 0.005
    # mm of line per mm^2 that lines one mm apart would have: their distance is this over
    # the length that is asked for, and is held within the two distances of ``between``
    amount: float = 1.0
    between: tuple[float, float] = (0.024, 0.130)
    # the logarithm of the distance strays by so much from place to place
    uneven: float = 0.18
    uneven_lengths: tuple[float, float] = (0.35, 0.80)
    # next to the inner edge the lines lie farther apart, by so much more at the edge, over
    # so many mm
    edge_wider: float = 0.75
    edge_wider_mm: float = 0.22
    # or, where this is above 0, they lie so far apart at the edge whatever length is asked
    edge_between: float = 0.0
    # and stand in rows that keep these distances from the edge: the height of the rows in
    # the spread of the filtered noise, and the mm outside the edge over which it fades
    edge_rows: float = 0.0
    edge_rows_mm: float = 0.12
    # how much of that goes by the sides of the edge that lines follow (0: alike all round)
    edge_sides: float = 0.0
    # how sharply the filters hold the distance (relative) and the direction
    distance_sd: float = 0.23
    direction_sd_deg: float = 11.0
    directions: int = 16
    # how closely a line keeps to the direction of its place, the spread of the logarithm of
    # that, and by how much more next to a wall, over so many mm
    steer: float = 7.0
    steer_uneven: float = 0.4
    steer_lengths: tuple[float, float] = (0.50, 1.20)
    steer_wall: float = 2.0
    steer_wall_mm: float = 0.06
    # how closely it keeps to the direction next to the inner edge, within ``edge_wider_mm``
    steer_edge: float = 10.0
    # the height above which the filtered noise is a ridge, in its local spread
    level: float = -0.3
    # a line leaves a wall at a slant towards the tip of its vessel: the part along the
    # vessel over the part away from it, at the wall, and the mm over which that fades; the
    # spread of its logarithm from place to place, and how much of it a vein has
    lean: float = 2.2
    lean_mm: float = 0.15
    lean_uneven: float = 0.0
    lean_lengths: tuple[float, float] = (0.35, 0.80)
    lean_vein: float = 1.0
    # mm over which the directions are smoothed between vessels
    smooth: float = 0.035
    # the directions stray by so much
    wander_deg: float = 9.0
    wander_lengths: tuple[float, float] = (0.50, 1.10)
    # and by so much within a shorter way
    wiggle_deg: float = 18.0
    wiggle_lengths: tuple[float, float] = (0.10, 0.22)
    # vessels farther away than this say nothing of a direction, and neither do vessels
    # thinner than so many capillary lumens
    sight: float = 0.35
    way_lumen: float = 0.0
    # mm outside the inner edge within which lines follow it; how much of the edge has such
    # lines, how sharply its sides are parted, and the lengths of those sides
    edge_mm: float = 0.085
    edge_level: float = 0.55
    edge_contrast: float = 0.7
    edge_lengths: tuple[float, float] = (0.35, 0.80)
    # beyond that the lines are drawn towards the direction round the edge with this weight,
    # against the 1 of the way between the vessels, over so many mm
    around: float = 0.0
    around_mm: float = 0.9
    # a line is cut so far beyond the wall of an artery and of a vein, and no farther than
    # so many of the lumens of that vessel
    beyond_artery: float = 0.016
    beyond_vein: float = 0.008
    beyond_lumens: float = 1.0
    # of the lines that come to a vessel wider than so many capillary lumens this share stands
    # on it; the others end before it as in the open (1: all stand on it)
    wide_share: float = 1.0
    wide_lumens: float = 4.0
    # the spread of the logarithm of that strip from place to place
    beyond_uneven: float = 0.4
    beyond_lengths: tuple[float, float] = (0.40, 0.90)
    # the share of the lines between two junctions that are left out
    left_out: float = 0.03
    # but none that is longer than this (0: whatever their length)
    left_out_most: float = 0.0
    # an end in the open goes on to a line within so many mm ahead of it, with this chance
    join_mm: float = 0.05
    join_share: float = 0.7
    # a line, with all that is joined to it, that is shorter than this goes
    shortest: float = 0.03
    # lines that are joined to each other and stand on arteries alone, or on veins alone,
    # leave the plane for the bed below once in so many mm of them, and once at the least
    dive_every: float = 0.35
    # where no bed lies below, such lines are tied by one capillary to a vessel of the other
    # kind, to the ring or to lines that stand on both, within so many mm
    rung_mm: float = 0.0
    # how much a way aside of its own direction costs such an end
    rung_aside: float = 0.6
    # from the end of a branch a capillary goes on to a line, or to a vessel of another kind,
    # that lies ahead of it within so many mm, and by so much rather straight on (0: none does)
    tip_mm: float = 0.0
    tip_aside: float = 2.0
    # the lines are drawn towards the middle of their neighbours so many times, by this
    # share; their nodes then lie at most so far apart
    ease_rounds: int = 30
    ease: float = 0.2
    piece: float = 0.0125
    # lumens, relative to the capillary lumen of the eye: of a line in the open; by how much
    # more where it stands on a vessel, and the mm over which that fades; by how much more
    # next to the inner edge, over so many mm; the spread of the logarithm from line to
    # line, held within the two factors
    lumen: float = 0.93
    foot: float = 0.42
    foot_mm: float = 0.055
    edge_lumen: float = 0.18
    edge_lumen_mm: float = 0.20
    lumen_sd: float = 0.14
    lumen_held: tuple[float, float] = (0.75, 1.35)
    # mm beyond the wall of a vessel over which a line comes from its axis to the depth of
    # the bed
    sink: float = 0.05
    # the share of the waviness of the tissue that a node of a line takes
    waviness: float = 0.3

    @property
    def reach(self) -> float:
        """How far a place reads its surroundings, mm: what lies farther away changes
        nothing of the bed there."""
        diffusion = 2 * self.cell * _diffusion_steps(self.smooth / (2 * self.cell))
        filters = self.cell * (_TILE + _PAD)
        spread = 4 * _LOCAL
        return self.sight + diffusion + filters + spread + self.piece * self.ease_rounds


@dataclass(frozen=True, eq=False)
class Banks:
    """The vessels on which the lines of a bed stand, one entry per node of them."""

    x: np.ndarray
    y: np.ndarray
    # radius of the lumen, mm; the depth of its axis, mm
    radius: np.ndarray
    depth: np.ndarray
    # 1 for an artery, 2 for a vein, 0 for a vessel that is neither (a terminal ring):
    # lines are cut at it and stand on it, and it says nothing of their directions
    vtype: np.ndarray
    # the unit vector along the vessel towards its tip
    along_x: np.ndarray
    along_y: np.ndarray
    # whether a branch ends at the node (None: none does)
    tip: np.ndarray | None = None


@dataclass(frozen=True)
class _Lattice:
    """The cells of a lattice at absolute coordinates that cover a box: cell (i, j) has its
    centre at (i + 0.5, j + 0.5) sides."""

    side: float
    i0: int
    j0: int
    shape: tuple[int, int]

    @classmethod
    def over(cls, box: Box, side: float, whole: int) -> "_Lattice":
        """The cells that cover ``box``, from and to whole multiples of ``whole`` cells."""
        x0, x1, y0, y1 = box
        lo = [math.floor(v / (side * whole)) * whole for v in (x0, y0)]
        hi = [math.ceil(v / (side * whole)) * whole for v in (x1, y1)]
        return cls(side, lo[0], lo[1], (hi[0] - lo[0], hi[1] - lo[1]))

    def centres(self) -> tuple[np.ndarray, np.ndarray]:
        """x and y of the centres of all cells, each of the shape of the lattice."""
        x = self.side * (np.arange(self.i0, self.i0 + self.shape[0]) + 0.5)
        y = self.side * (np.arange(self.j0, self.j0 + self.shape[1]) + 0.5)
        return np.broadcast_to(x[:, None], self.shape), np.broadcast_to(y[None], self.shape)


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
    coarse = _noise(key, stream, lengths, *np.meshgrid(x, y, indexing="ij"))
    rows = (1.0 - s[:, None]) * coarse[i] + s[:, None] * coarse[i + 1]
    return (1.0 - t[None]) * rows[:, j] + t[None] * rows[:, j + 1]


def _diffusion_steps(sigma: float) -> int:
    """Steps of a diffusion of the rate 0.2 that smooth over ``sigma`` cells."""
    return max(int(round(sigma**2 / 0.4)), 0)


def _diffused(way: np.ndarray, wall: np.ndarray, steps: int) -> np.ndarray:
    """A complex field smoothed by diffusion in which the cells of ``wall`` take no part."""
    free = (~wall).astype(np.float64)
    down, right = 0.2 * free[1:] * free[:-1], 0.2 * free[:, 1:] * free[:, :-1]
    parts = [way.real * free, way.imag * free]
    for _ in range(steps):
        for part in parts:
            over, across = down * np.diff(part, axis=0), right * np.diff(part, axis=1)
            part[:-1] += over
            part[1:] -= over
            part[:, :-1] += across
            part[:, 1:] -= across
    return parts[0] + 1j * parts[1]


class _Walls:
    """The nearest wall of a set of banks, for places."""

    def __init__(self, banks: Banks, which: np.ndarray) -> None:
        self.ids = np.flatnonzero(which)
        self.radius = banks.radius[self.ids]
        places = np.column_stack([banks.x[self.ids], banks.y[self.ids]])
        self.tree = cKDTree(places) if len(places) else None
        self.widest = float(self.radius.max()) if len(places) else 0.0

    def nearest(
        self, x: np.ndarray, y: np.ndarray, within: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """How far places lie beyond the nearest of the walls (0 inside a lumen, ``within``
        where no wall lies nearer than that) and the bank that has it (-1 for none). Of the
        banks whose axes lie nearest the three nearest are asked."""
        shape, at = np.shape(x), np.stack([np.ravel(x), np.ravel(y)], axis=-1)
        if self.tree is None:
            return np.full(shape, within), np.full(shape, -1, dtype=np.int64)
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
        bank = np.where(found, self.ids[np.minimum(near[row, first], len(self.ids) - 1)], -1)
        return (
            np.where(found, np.maximum(least, 0.0), within).reshape(shape),
            bank.reshape(shape),
        )


def _side_of_the_edge(key: np.uint64, x: np.ndarray, y: np.ndarray, rule: Rule) -> np.ndarray:
    """How much the lines follow the inner edge on the side of it on which a place lies, 0 to 1."""
    turn = np.arctan2(y, x)
    wave = _noise(key, "line_edge", rule.edge_lengths, 0.45 * np.cos(turn), 0.45 * np.sin(turn))
    return np.clip(rule.edge_level + rule.edge_contrast * wave, 0.0, 1.0)


def _ways(
    key: np.uint64, banks: Banks, grid: _Lattice, outside: Field | None, rule: Rule
) -> np.ndarray:
    """The direction of the lines in the cells of the coarse lattice, as exp(2 i angle) with
    a length from 0 to 1 that says how much the tissue about a cell is of one mind."""
    x, y = grid.centres()
    to_artery, _ = _Walls(banks, banks.vtype == ARTERY).nearest(x, y, rule.sight)
    to_vein, _ = _Walls(banks, banks.vtype == VEIN).nearest(x, y, rule.sight)
    level = (to_vein + 1e-6) / (to_artery + to_vein + 2e-6)
    grad_x, grad_y = np.gradient(ndimage.gaussian_filter(level, 0.75, truncate=4.0))
    size = np.hypot(grad_x, grad_y)
    tissue_ = size > 1e-9
    grad_x = np.where(tissue_, grad_x / np.maximum(size, 1e-9), 0.0)
    grad_y = np.where(tissue_, grad_y / np.maximum(size, 1e-9), 0.0)

    beyond, bank = _Walls(banks, banks.vtype > 0).nearest(x, y, rule.sight)
    near = bank >= 0
    j = np.maximum(bank, 0)
    out_x, out_y = np.where(near, x - banks.x[j], 0.0), np.where(near, y - banks.y[j], 0.0)
    tip_x, tip_y = banks.along_x[j], banks.along_y[j]
    # beside a vessel square to it, beyond its tip straight away from the tip
    on = out_x * tip_x + out_y * tip_y
    square_x, square_y = out_x - on * tip_x, out_y - on * tip_y
    beside = np.hypot(square_x, square_y) > np.abs(on)
    away_x, away_y = np.where(beside, square_x, out_x), np.where(beside, square_y, out_y)
    size = np.maximum(np.hypot(away_x, away_y), 1e-9)
    away_x, away_y = away_x / size, away_y / size
    # at the wall the way away from it, farther out the way from the arteries to the veins
    farther = np.where(near, np.clip(beyond / 0.03, 0.0, 1.0), 1.0)
    sense = np.where(grad_x * out_x + grad_y * out_y < 0.0, -1.0, 1.0)
    way_x = (1.0 - farther) * away_x + farther * sense * grad_x
    way_y = (1.0 - farther) * away_y + farther * sense * grad_y
    size = np.maximum(np.hypot(way_x, way_y), 1e-9)
    lean = np.where(near, rule.lean * np.exp(-beyond / rule.lean_mm), 0.0)
    lean = np.where(banks.vtype[j] == VEIN, rule.lean_vein * lean, lean)
    if rule.lean_uneven > 0.0:
        wave = _noise(key, "line_lean", rule.lean_lengths, x, y)
        lean = lean * np.exp(rule.lean_uneven * wave)
    way_x, way_y = way_x / size + lean * tip_x, way_y / size + lean * tip_y
    way = np.where(np.hypot(way_x, way_y) > 1e-9, np.exp(2j * np.arctan2(way_y, way_x)), 0.0)

    wall = near & (beyond <= 0.0)
    if outside is not None:
        beyond_edge = outside(x, y)
        edge_x, edge_y = np.gradient(beyond_edge)
        round_it = np.exp(2j * (np.arctan2(edge_y, edge_x) + math.pi / 2))
        side = _side_of_the_edge(key, x, y, rule)
        share = np.exp(-((np.maximum(beyond_edge, 0.0) / rule.edge_mm) ** 2)) * side
        way = (1.0 - share) * way + 2.0 * share * round_it
        if rule.around > 0.0:
            far = np.exp(-((np.maximum(beyond_edge, 0.0) / rule.around_mm) ** 2))
            way = way + rule.around * far * round_it
        wall = wall | (beyond_edge < 0.0)
    way = _diffused(way, wall, _diffusion_steps(rule.smooth / grid.side))
    size = np.abs(way)
    return np.where(size > 1e-9, way / np.maximum(size, 1e-9), 0.0)


def _on_the_fine(way: np.ndarray, coarse: _Lattice, fine: _Lattice) -> np.ndarray:
    """The angle of a field of directions at the centres of a lattice of half the side."""
    i = 0.5 * (np.arange(fine.i0, fine.i0 + fine.shape[0]) + 0.5) - 0.5 - coarse.i0
    j = 0.5 * (np.arange(fine.j0, fine.j0 + fine.shape[1]) + 0.5) - 0.5 - coarse.j0
    at = np.meshgrid(i, j, indexing="ij")
    real = ndimage.map_coordinates(way.real, at, order=1, mode="nearest")
    imaginary = ndimage.map_coordinates(way.imag, at, order=1, mode="nearest")
    return 0.5 * np.arctan2(imaginary, real)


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


def _ridges(
    key: np.uint64,
    grid: _Lattice,
    angle: np.ndarray,
    between: np.ndarray,
    steer: np.ndarray,
    rule: Rule,
) -> np.ndarray:
    """The height of the filtered noise over its local spread in the cells of the fine
    lattice, whose bounds are whole multiples of a tile."""
    low, high = (math.log(v) for v in rule.between)
    steps = np.arange(
        math.floor(low / _SCALE_STEP), math.ceil(high / _SCALE_STEP) + 1, dtype=float
    )
    scales = np.exp(_SCALE_STEP * steps)
    radial, turned = _filters(rule, scales)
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
            asked = between[here]
            of_scale = np.exp(
                -((_SCALE_STEP * steps[:, None, None] - np.log(asked)[None]) ** 2)
                / (2 * _SCALE_WIDTH**2)
            )
            of_scale /= of_scale.sum(axis=0)
            ways = math.pi * np.arange(rule.directions) / rule.directions
            of_way = np.exp(
                steer[here][None] * (np.cos(2 * (angle[here][None] - ways[:, None, None])) - 1)
            )
            of_way /= of_way.sum(axis=0)
            spectrum = fft.rfft2(white[i : i + n, j : j + n])
            for s in np.flatnonzero(of_scale.max(axis=(1, 2)) > _LEAST_WEIGHT):
                banded = spectrum * radial[s]
                answer = np.zeros((_TILE, _TILE))
                for k in np.flatnonzero(of_way.max(axis=(1, 2)) > _LEAST_WEIGHT):
                    answer += of_way[k] * fft.irfft2(banded * turned[k], (n, n))[core, core]
                height[here] += of_scale[s] * answer
    local = np.sqrt(
        ndimage.gaussian_filter(height**2, _LOCAL / rule.cell, truncate=4.0) + 1e-18
    )
    return height / local


@dataclass
class _Lines:
    """The lines while a bed is made of them, as a graph: the places of its nodes, its
    pieces, and of every node the bank on which it stands (-1 for none)."""

    x: np.ndarray
    y: np.ndarray
    a: np.ndarray
    b: np.ndarray
    foot: np.ndarray

    def pieces_at(self) -> np.ndarray:
        """How many pieces stand on every node."""
        return np.bincount(np.r_[self.a, self.b], minlength=len(self.x))

    def keep(self, nodes: np.ndarray) -> None:
        """Keep the nodes that are marked and the pieces between them."""
        number = np.cumsum(nodes) - 1
        stay = nodes[self.a] & nodes[self.b]
        self.a, self.b = number[self.a[stay]], number[self.b[stay]]
        self.x, self.y, self.foot = self.x[nodes], self.y[nodes], self.foot[nodes]


def _traced(
    line: np.ndarray, open_: np.ndarray, bank: np.ndarray, grid: _Lattice
) -> _Lines:
    """The lines as a graph of the cells that they run through, cut at what is not open. A
    cell from which a line runs on into a cell that is closed stands on the bank of that
    cell. Two cells that touch at a corner are joined where no third joins them."""
    inside = line & open_
    number = np.full(line.shape, -1, dtype=np.int64)
    number[inside] = np.arange(int(inside.sum()))
    foot = np.full(int(inside.sum()), -1, dtype=np.int64)
    first, second = [], []
    n, m = line.shape
    for di, dj in ((1, 0), (0, 1), (1, 1), (1, -1)):
        one = (slice(0, n - di), slice(max(-dj, 0), m - max(dj, 0)))
        two = (slice(di, n), slice(max(dj, 0), m - max(-dj, 0)))
        touch = line[one] & line[two]
        if di and dj:
            by_a = line[one[0], two[1]]
            by_b = line[two[0], one[1]]
            touch = touch & ~by_a & ~by_b
        a, b = number[one][touch], number[two][touch]
        both = (a >= 0) & (b >= 0)
        first.append(a[both])
        second.append(b[both])
        for mine, other in ((a, bank[two][touch]), (b, bank[one][touch])):
            theirs = b if mine is a else a
            cut = (mine >= 0) & (theirs < 0) & (other >= 0)
            foot[mine[cut]] = np.maximum(foot[mine[cut]], other[cut])
    i, j = np.nonzero(inside)
    return _Lines(
        x=grid.side * (i + grid.i0 + 0.5),
        y=grid.side * (j + grid.j0 + 0.5),
        a=np.concatenate(first),
        b=np.concatenate(second),
        foot=foot,
    )


def _without_the_short(lines: _Lines, rule: Rule) -> None:
    """Take what is shorter than ``shortest`` with all that is joined to it and stands on
    no vessel."""
    count = len(lines.x)
    graph = coo_matrix((np.ones(len(lines.a)), (lines.a, lines.b)), shape=(count, count))
    parts, part = connected_components(graph, directed=False)
    long = np.hypot(lines.x[lines.a] - lines.x[lines.b], lines.y[lines.a] - lines.y[lines.b])
    of_part = np.bincount(part[lines.a], weights=long, minlength=parts)
    lines.keep(of_part[part] >= rule.shortest)


def _left_out(lines: _Lines, key: np.uint64, rule: Rule) -> int:
    """Take some of the lines between two junctions or feet, by a hash of the least name of
    their pieces; how many went. Their ends stay where another line stands on them."""
    if rule.left_out <= 0.0 or len(lines.a) == 0:
        return 0
    held = lines.foot >= 0
    strand, strands, _, _, _ = beds.chains(len(lines.x), lines.a, lines.b, held)
    middle_x = 0.5 * (lines.x[lines.a] + lines.x[lines.b])
    middle_y = 0.5 * (lines.y[lines.a] + lines.y[lines.b])
    stream = tissue.STREAMS["line_left_out"]
    name = tissue.hash_u64(key, stream, *tissue.cell_names(middle_x, middle_y))
    least = np.full(strands, np.iinfo(np.uint64).max, dtype=np.uint64)
    np.minimum.at(least, strand, name)
    goes = tissue.hash01(least, stream, np.int64(1)) < rule.left_out
    if rule.left_out_most > 0.0:
        step = np.hypot(lines.x[lines.a] - lines.x[lines.b], lines.y[lines.a] - lines.y[lines.b])
        goes &= np.bincount(strand, weights=step, minlength=strands) <= rule.left_out_most
    stay = ~goes[strand]
    lines.a, lines.b = lines.a[stay], lines.b[stay]
    lines.keep(lines.pieces_at() > 0)
    return int(goes.sum())


def _eased(lines: _Lines, rule: Rule) -> None:
    """Draw every node between two pieces, and every junction, towards the middle of its
    neighbours, a few times. Ends stay where they are."""
    count = len(lines.x)
    degree = lines.pieces_at()
    ones = np.ones(2 * len(lines.a))
    beside = coo_matrix(
        (ones, (np.r_[lines.a, lines.b], np.r_[lines.b, lines.a])), shape=(count, count)
    ).tocsr()
    middle = diags(1.0 / np.maximum(degree, 1)) @ beside
    pull = np.where(degree > 1, rule.ease, 0.0)
    for _ in range(rule.ease_rounds):
        lines.x = lines.x + pull * (middle @ lines.x - lines.x)
        lines.y = lines.y + pull * (middle @ lines.y - lines.y)


def _thinned(lines: _Lines, key: np.uint64, rule: Rule) -> None:
    """Take nodes between two pieces out of the lines until no two pieces that follow each
    other are together as short as ``piece``. In every pass a node goes that has a smaller
    rank, a hash of its 1 um cell, than its neighbours, so that the same nodes go in every
    box."""
    rank = tissue.hash01(
        key, tissue.STREAMS["line_rank"], *tissue.cell_names(lines.x, lines.y)
    )
    while True:
        count = len(lines.x)
        degree = lines.pieces_at()
        node = np.r_[lines.a, lines.b]
        other = np.r_[lines.b, lines.a]
        order = np.argsort(node, kind="stable")
        node, other = node[order], other[order]
        through = np.flatnonzero((degree == 2) & (lines.foot < 0))
        if len(through) == 0:
            return
        first = np.searchsorted(node, through)
        one, two = other[first], other[first + 1]
        long = np.hypot(lines.x[one] - lines.x[through], lines.y[one] - lines.y[through])
        long += np.hypot(lines.x[two] - lines.x[through], lines.y[two] - lines.y[through])
        may = (long <= rule.piece) & (one != two)
        mine = np.full(count, 2.0)
        mine[through[may]] = rank[through[may]]
        goes = may & (rank[through] < mine[one]) & (rank[through] < mine[two])
        if not goes.any():
            return
        gone = np.zeros(count, dtype=bool)
        gone[through[goes]] = True
        stay = ~gone[lines.a] & ~gone[lines.b]
        lines.a = np.r_[lines.a[stay], one[goes]]
        lines.b = np.r_[lines.b[stay], two[goes]]
        rank = rank[~gone]
        lines.keep(~gone)


def _neighbour(lines: _Lines, nodes: np.ndarray) -> np.ndarray:
    """The node at the other end of the one piece of every end among ``nodes``."""
    other = np.full(len(lines.x), -1, dtype=np.int64)
    other[lines.a] = lines.b
    other[lines.b] = lines.a
    return other[nodes]


def _joined(lines: _Lines, key: np.uint64, rule: Rule, can_dive: Field | None) -> int:
    """Let ends in the open go on to a line that is near and ahead; how many did. Where no
    bed lies below, every end does so, to a line within ``rung_mm``."""
    degree = lines.pieces_at()
    ends = np.flatnonzero((degree == 1) & (lines.foot < 0))
    if rule.join_mm <= 0.0 or len(ends) == 0:
        return 0
    must = np.zeros(len(ends), dtype=bool)
    if can_dive is not None and rule.rung_mm > 0.0:
        must = ~np.asarray(can_dive(lines.x[ends], lines.y[ends]), dtype=bool)
    before = _neighbour(lines, ends)
    head_x, head_y = lines.x[ends] - lines.x[before], lines.y[ends] - lines.y[before]
    size = np.maximum(np.hypot(head_x, head_y), 1e-9)
    head_x, head_y = head_x / size, head_y / size
    strand, _, _, _, _ = beds.chains(len(lines.x), lines.a, lines.b)
    of_node = np.full(len(lines.x), -1, dtype=np.int64)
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
    more_a, more_b = [], []
    for k, (end, found) in enumerate(zip(ends.tolist(), near)):
        if chance[k] >= rule.join_share and not must[k]:
            continue
        found = np.array(sorted(found), dtype=np.int64)
        found = found[of_node[found] != of_node[end]]
        if len(found) == 0:
            continue
        to_x, to_y = lines.x[found] - lines.x[end], lines.y[found] - lines.y[end]
        far = np.hypot(to_x, to_y)
        ahead = (to_x * head_x[k] + to_y * head_y[k]) / np.maximum(far, 1e-9)
        least = -0.2 if must[k] else 0.2
        aside = rule.rung_aside if must[k] else 0.6
        cost = np.where(ahead >= least, far * (1.0 + aside * (1.0 - ahead)), np.inf)
        best = int(np.argmin(cost))
        if np.isfinite(cost[best]):
            more_a.append(end)
            more_b.append(int(found[best]))
    lines.a = np.r_[lines.a, np.array(more_a, dtype=np.int64)]
    lines.b = np.r_[lines.b, np.array(more_b, dtype=np.int64)]
    lo, hi = np.minimum(lines.a, lines.b), np.maximum(lines.a, lines.b)
    _, once = np.unique(lo * len(lines.x) + hi, return_index=True)
    once = np.sort(once)
    lines.a, lines.b = lines.a[once], lines.b[once]
    return len(more_a)


def _feet(lines: _Lines, banks: Banks) -> tuple[np.ndarray, np.ndarray]:
    """The nodes that stand on a vessel, and for each the bank on whose axis the line goes
    on in its own direction: of the banks of its kind of vessel that lie about as near as
    the nearest, the one that lies least aside of the line and ahead of it."""
    feet = np.flatnonzero(lines.foot >= 0)
    if len(feet) == 0:
        return feet, feet
    before = _neighbour(lines, feet)
    has = before >= 0
    head_x = np.where(has, lines.x[feet] - lines.x[np.maximum(before, 0)], 0.0)
    head_y = np.where(has, lines.y[feet] - lines.y[np.maximum(before, 0)], 0.0)
    size = np.maximum(np.hypot(head_x, head_y), 1e-9)
    head_x, head_y = head_x / size, head_y / size
    chosen = lines.foot[feet].copy()
    for vtype in np.unique(banks.vtype[chosen]).tolist():
        mine = np.flatnonzero(banks.vtype[lines.foot[feet]] == vtype)
        ids = np.flatnonzero(banks.vtype == vtype)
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


def _from_the_tips(
    lines: _Lines, banks: Banks, feet: np.ndarray, on_bank: np.ndarray, rule: Rule, skip: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Capillaries that go on from the ends of branches: the nodes of lines that such a one comes to
    with the banks that they come from, and the banks of vessels of another kind that one comes to with
    the banks that they come from. An end on which a line stands already ahead of it has none."""
    none = np.zeros(0, dtype=np.int64)
    if rule.tip_mm <= 0.0 or banks.tip is None or not len(lines.x):
        return none, none, none, none
    walls = np.column_stack([banks.x, banks.y])
    at = np.column_stack([lines.x, lines.y])
    of_lines, of_walls = cKDTree(at), cKDTree(walls)
    met = np.zeros(len(walls), dtype=bool)
    to = at[feet] - walls[on_bank]
    far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
    on = (to[:, 0] * banks.along_x[on_bank] + to[:, 1] * banks.along_y[on_bank]) / far
    met[on_bank[on >= 0.6]] = True
    met[skip] = True
    nodes, tips, others, others_tips = [], [], [], []
    for tip in np.flatnonzero(banks.tip & ~met).tolist():
        head = np.array([banks.along_x[tip], banks.along_y[tip]])
        best, where, is_bank = np.inf, -1, False
        for tree, places, bank in ((of_lines, at, False), (of_walls, walls, True)):
            found = np.array(sorted(tree.query_ball_point(walls[tip], rule.tip_mm)), dtype=np.int64)
            if bank and len(found):
                found = found[(banks.vtype[found] != banks.vtype[tip]) & (found != tip)]
            if not len(found):
                continue
            to = places[found] - walls[tip]
            far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
            ahead = (to @ head) / far
            cost = np.where(ahead >= 0.5, far * (1.0 + rule.tip_aside * (1.0 - ahead)), np.inf)
            k = int(np.argmin(cost))
            if cost[k] < best:
                best, where, is_bank = float(cost[k]), int(found[k]), bank
        if where < 0:
            continue
        (others if is_bank else nodes).append(where)
        (others_tips if is_bank else tips).append(tip)
    return tuple(np.array(v, dtype=np.int64) for v in (nodes, tips, others, others_tips))


def _one_sided(
    lines: _Lines,
    vtype: np.ndarray,
    from_wall: np.ndarray,
    dives: np.ndarray,
    can: np.ndarray,
    rank: np.ndarray,
    every: float,
) -> np.ndarray:
    """The nodes at which lines that are joined to each other and stand on vessels of one
    kind alone leave the plane, where none of their ends does. ``vtype`` is the kind of the
    vessel on which a node stands (0 for none); a node goes that lies far from the walls."""
    count = len(lines.x)
    graph = coo_matrix((np.ones(len(lines.a)), (lines.a, lines.b)), shape=(count, count))
    parts, part = connected_components(graph, directed=False)
    long = np.hypot(lines.x[lines.a] - lines.x[lines.b], lines.y[lines.a] - lines.y[lines.b])
    of_part = np.bincount(part[lines.a], weights=long, minlength=parts)
    has = [np.bincount(part[vtype == kind], minlength=parts) > 0 for kind in (ARTERY, VEIN)]
    leaves = np.bincount(part[dives], minlength=parts)
    needs = np.where(has[0] ^ has[1], np.maximum(1, np.rint(of_part / every)), 0) - leaves
    may = np.flatnonzero(can & (needs[part] > 0) & (lines.pieces_at() >= 2))
    if not len(may):
        return may
    # the farthest from every wall first, a hash between those that lie about as far
    order = np.lexsort((rank[may], -np.round(from_wall[may] / 0.004), part[may]))
    may = may[order]
    taken: list[int] = []
    left = needs[part[may]].copy()
    first = np.r_[True, part[may][1:] != part[may][:-1]]
    start = np.maximum.accumulate(np.where(first, np.arange(len(may)), 0))
    for k, node in enumerate(may.tolist()):
        if start[k] == k:
            mine, wanted = [], int(left[k])
        if len(mine) >= wanted:
            continue
        if all(
            math.hypot(lines.x[node] - lines.x[q], lines.y[node] - lines.y[q]) > 0.4 * every
            for q in mine
        ):
            mine.append(node)
            taken.append(node)
    return np.array(taken, dtype=np.int64)


def _rungs(
    lines: _Lines,
    vtype: np.ndarray,
    stands_on: np.ndarray,
    leaves: np.ndarray,
    banks: Banks,
    within: float,
    aside: float = 0.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Ties for lines that are joined to each other, stand on vessels of one kind alone and
    leave the plane nowhere: from the node of theirs that lies nearest to a vessel of the
    other kind, to the ring or to lines that stand on both kinds. The nodes that are tied,
    the bank at the other end (-1 for a line) and the node of the line at the other end."""
    none = np.zeros(0, dtype=np.int64)
    count = len(lines.x)
    if within <= 0.0 or not count:
        return none, none, none
    graph = coo_matrix((np.ones(len(lines.a)), (lines.a, lines.b)), shape=(count, count))
    parts, part = connected_components(graph, directed=False)
    foot = stands_on >= 0
    of = np.where(foot, vtype, -1)
    has = [np.bincount(part[of == kind], minlength=parts) > 0 for kind in (0, ARTERY, VEIN)]
    down = np.bincount(part[leaves], minlength=parts) > 0
    whole = down | has[0] | (has[1] & has[2])
    alone = ~whole & (has[1] | has[2])
    mine = np.flatnonzero(alone[part])
    if not len(mine):
        return none, none, none
    kind_of_part = np.where(has[1], ARTERY, VEIN)
    at = np.column_stack([lines.x, lines.y])
    if aside > 0.0:
        return _slanted(lines, part, mine, kind_of_part, whole, at, banks, within, aside)
    walls = np.column_stack([banks.x, banks.y])
    best = np.full(count, np.inf)
    to_bank, to_line = np.full(count, -1, np.int64), np.full(count, -1, np.int64)
    for kind in (ARTERY, VEIN):
        some = mine[kind_of_part[part[mine]] == kind]
        ids = np.flatnonzero(banks.vtype != kind)
        if len(some) and len(ids):
            far, near = cKDTree(walls[ids]).query(at[some], distance_upper_bound=within)
            ok = np.isfinite(far)
            best[some[ok]] = far[ok]
            to_bank[some[ok]] = ids[near[ok]]
    others = np.flatnonzero(whole[part])
    if len(others):
        far, near = cKDTree(at[others]).query(at[mine], distance_upper_bound=within)
        ok = np.isfinite(far) & (far < best[mine])
        best[mine[ok]] = far[ok]
        to_line[mine[ok]] = others[near[ok]]
        to_bank[mine[ok]] = -1
    order = mine[np.lexsort((best[mine], part[mine]))]
    first = np.r_[True, part[order][1:] != part[order][:-1]]
    tied = order[first]
    tied = tied[np.isfinite(best[tied])]
    return tied, to_bank[tied], to_line[tied]


def _slanted(
    lines: _Lines,
    part: np.ndarray,
    mine: np.ndarray,
    kind_of_part: np.ndarray,
    whole: np.ndarray,
    at: np.ndarray,
    banks: Banks,
    within: float,
    aside: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One tie for every part of ``mine``, as :func:`_rungs` gives them, chosen so that it runs along
    the lines rather than square to them: of all ways within reach the one with the least length
    times one more ``aside`` for every full turn away from the line at either end."""
    count = len(at)
    way = np.zeros((count, 2))
    step = at[lines.b] - at[lines.a]
    double = np.zeros(count, dtype=complex)
    turned = np.exp(2j * np.arctan2(step[:, 1], step[:, 0]))
    np.add.at(double, lines.a, turned)
    np.add.at(double, lines.b, turned)
    angle = 0.5 * np.angle(double)
    way[:, 0], way[:, 1] = np.cos(angle), np.sin(angle)
    others = np.flatnonzero(whole[part])
    walls = np.column_stack([banks.x, banks.y])
    best = np.full(count, np.inf)
    to_bank, to_line = np.full(count, -1, np.int64), np.full(count, -1, np.int64)
    trees = {kind: np.flatnonzero(banks.vtype != kind) for kind in (ARTERY, VEIN)}
    finder = {kind: cKDTree(walls[ids]) if len(ids) else None for kind, ids in trees.items()}
    of_lines = cKDTree(at[others]) if len(others) else None
    for node in mine.tolist():
        kind = int(kind_of_part[part[node]])
        for tree, ids, is_bank in ((finder[kind], trees[kind], True), (of_lines, others, False)):
            if tree is None:
                continue
            found = ids[np.array(sorted(tree.query_ball_point(at[node], within)), dtype=np.int64)]
            if not len(found):
                continue
            to = (walls if is_bank else at)[found] - at[node]
            far = np.maximum(np.hypot(to[:, 0], to[:, 1]), 1e-9)
            unit = to / far[:, None]
            off = 1.0 - np.abs(unit @ way[node])
            if not is_bank:
                off = off + 1.0 - np.abs((unit * way[found]).sum(axis=1))
            cost = far * (1.0 + aside * off)
            k = int(np.argmin(cost))
            if cost[k] < best[node]:
                best[node] = cost[k]
                to_bank[node], to_line[node] = (int(found[k]), -1) if is_bank else (-1, int(found[k]))
    order = mine[np.lexsort((best[mine], part[mine]))]
    first = np.r_[True, part[order][1:] != part[order][:-1]]
    tied = order[first]
    tied = tied[np.isfinite(best[tied])]
    return tied, to_bank[tied], to_line[tied]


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
    way_reach: float = 0.6,
) -> beds.Bed:
    """Lay the bed ``bed`` of an eye in lines.

    ``key`` is the key of the eye and ``box`` the box, x0, x1, y0, y1, on which the bed is
    laid. ``length(x, y)`` is the mm of vessel per mm^2 that are asked for, ``depth(x, y)``
    the depth of the bed, ``stands(x, y)`` whether a line may stand at a place;
    ``outside(x, y)`` how far places lie outside the inner edge of the bed, where the box
    comes near one; ``can_dive(x, y)`` where an end may leave the plane for the bed below;
    ``warp(x, y)`` the share of the waviness of the tissue. ``places`` are the places of the
    bed: the first of them are the banks, one for each in their order, and its links are
    vessels of the bed that were laid before it. ``lumen`` is the capillary lumen of the
    eye.
    """
    rule = Rule() if rule is None else rule
    count = len(places.xy)
    if len(banks.x) > count:
        raise ValueError("The banks of a bed in lines are the first of its places.")
    bed_key = tissue.hash_u64(key, tissue.STREAMS["bed"], int(bed))
    coarse = _Lattice.over(box, 2 * rule.cell, _TILE // 2)
    fine = _Lattice(rule.cell, 2 * coarse.i0, 2 * coarse.j0, tuple(2 * n for n in coarse.shape))
    x, y = fine.centres()

    wide = (banks.vtype > 0) & (banks.radius >= 0.5 * lumen * rule.way_lumen)
    guides = Banks(
        **{
            entry.name: getattr(banks, entry.name)[wide]
            for entry in dataclasses.fields(Banks)
        }
    )
    angle = _on_the_fine(_ways(bed_key, guides, coarse, outside, rule), coarse, fine)
    angle = angle + math.radians(rule.wander_deg) * _noise_over(
        bed_key, "line_wander", rule.wander_lengths, fine
    )
    angle = angle + math.radians(rule.wiggle_deg) * _noise_over(
        bed_key, "line_wiggle", rule.wiggle_lengths, fine
    )
    at_edge = np.zeros(np.shape(x))
    if outside is not None:
        at_edge = np.exp(-((np.maximum(outside(x, y), 0.0) / rule.edge_wider_mm) ** 2))
    asked = np.maximum(length(x, y), 1e-3)
    between = rule.amount / asked * np.exp(
        rule.uneven * _noise_over(bed_key, "line_patch", rule.uneven_lengths, fine)
    )
    if rule.edge_between > 0.0:
        rows = rule.edge_between * np.exp(
            0.5 * rule.uneven * _noise_over(bed_key, "line_patch", rule.uneven_lengths, fine)
        )
        if outside is not None and rule.edge_sides > 0.0:
            side = _side_of_the_edge(bed_key, x, y, rule)
            rows = rows * (1.0 - 0.35 * rule.edge_sides * (1.0 - side))
        between = np.clip(between, *rule.between) ** (1.0 - at_edge) * rows**at_edge
    else:
        between = np.clip(between * (1.0 + rule.edge_wider * at_edge), *rule.between)
    walls = _Walls(banks, np.ones(len(banks.x), dtype=bool))
    beyond, bank = walls.nearest(x, y, 4 * rule.steer_wall_mm)
    steer = rule.steer * np.exp(
        rule.steer_uneven * _noise_over(bed_key, "line_steer", rule.steer_lengths, fine)
    )
    steer = steer * (1.0 + rule.steer_wall * np.exp(-beyond / rule.steer_wall_mm))
    steer = (1.0 - at_edge) * steer + rule.steer_edge * at_edge
    height = _ridges(bed_key, fine, angle, between, steer, rule)
    if outside is not None and rule.edge_rows > 0.0 and rule.edge_between > 0.0:
        off = np.maximum(outside(x, y), 0.0)
        high = rule.edge_rows * np.exp(-((off / rule.edge_rows_mm) ** 2))
        if rule.edge_sides > 0.0:
            high = high * (1.0 - rule.edge_sides + 2.0 * rule.edge_sides * side)
        height = height + high * np.cos(2.0 * math.pi * off / rows)

    allowed = stands(x, y)
    if outside is not None:
        allowed = allowed & (outside(x, y) > 0.0)
    line = skeletonize((height > rule.level) & allowed)
    of_artery = banks.vtype[np.maximum(bank, 0)] == ARTERY
    sleeve = np.where(of_artery, rule.beyond_artery, rule.beyond_vein)
    sleeve = np.minimum(
        sleeve, 2.0 * rule.beyond_lumens * banks.radius[np.maximum(bank, 0)]
    )
    if rule.beyond_uneven > 0.0:
        wave = _noise_over(bed_key, "line_beyond", rule.beyond_lengths, fine)
        sleeve = np.where(bank >= 0, sleeve * np.exp(rule.beyond_uneven * wave), sleeve)
    open_ = (bank < 0) | (beyond > sleeve)
    lines = _traced(line, open_, np.where(open_, -1, bank), fine)
    if rule.wide_share < 1.0:
        on = np.flatnonzero(lines.foot >= 0)
        wide = 2.0 * banks.radius[lines.foot[on]] > rule.wide_lumens * lumen
        chance = tissue.hash01(
            bed_key, tissue.STREAMS["line_rank"], *tissue.cell_names(lines.x[on], lines.y[on]), np.int64(7)
        )
        lines.foot[on[wide & (chance >= rule.wide_share)]] = -1
    _without_the_short(lines, rule)
    left_out = _left_out(lines, bed_key, rule)
    _eased(lines, rule)
    _thinned(lines, bed_key, rule)
    joined = _joined(lines, bed_key, rule, can_dive)
    feet, on_bank = _feet(lines, banks)
    linked = places.links[["a", "b"]].to_numpy(np.int64).ravel()
    at_line, from_tip, other, other_tip = _from_the_tips(
        lines, banks, feet, on_bank, rule, linked[linked < len(banks.x)]
    )
    feet, on_bank = np.r_[feet, at_line], np.r_[on_bank, from_tip]

    # lines on vessels of one kind alone, where no bed lies below, are tied to others
    whose = np.zeros(len(lines.x), dtype=np.int64)
    whose[feet] = banks.vtype[on_bank]
    stand = np.full(len(lines.x), -1, dtype=np.int64)
    stand[feet] = on_bank
    below = (
        np.ones(len(lines.x), dtype=bool)
        if can_dive is None
        else np.asarray(can_dive(lines.x, lines.y), dtype=bool)
    )
    tied, to_bank, to_line = _rungs(
        lines, whose, stand, np.flatnonzero(below), banks, rule.rung_mm,
        rule.rung_aside if rule.rung_aside > 0.6 else 0.0,
    )
    by_line = to_line >= 0
    lines.a = np.r_[lines.a, tied[by_line]]
    lines.b = np.r_[lines.b, to_line[by_line]]
    feet = np.r_[feet, tied[~by_line]]
    on_bank = np.r_[on_bank, to_bank[~by_line]]

    # one graph with the places first: the feet, and the vessels laid between places
    links = places.links
    n_lines = len(lines.x)
    all_x = np.r_[places.xy[:, 0], lines.x]
    all_y = np.r_[places.xy[:, 1], lines.y]
    a = np.r_[links["a"].to_numpy(np.int64), lines.a + count, feet + count, other_tip]
    b = np.r_[links["b"].to_numpy(np.int64), lines.b + count, on_bank, other]
    n_links = len(links)
    link = np.r_[np.arange(n_links), np.full(len(a) - n_links, -1)]
    nodes = len(all_x)
    pieces_at = np.bincount(np.r_[a, b], minlength=nodes)
    used = pieces_at > 0

    # ends in the open leave the plane where a bed below stands
    ends = np.flatnonzero(pieces_at[count:] == 1)
    before = _neighbour(lines, ends)
    ends, before = ends[before >= 0], before[before >= 0]
    dives = ends
    if can_dive is not None:
        dives = ends[can_dive(lines.x[ends], lines.y[ends])]
        before = before[can_dive(lines.x[ends], lines.y[ends])]
    # and so do some nodes of lines that stand on vessels of one kind alone
    stands_on = np.zeros(n_lines, dtype=np.int64)
    stands_on[feet] = banks.vtype[on_bank]
    more = _one_sided(
        lines,
        stands_on,
        walls.nearest(lines.x, lines.y, 0.2)[0],
        dives,
        np.ones(n_lines, dtype=bool) if can_dive is None else can_dive(lines.x, lines.y),
        tissue.hash01(
            bed_key, tissue.STREAMS["line_rank"], *tissue.cell_names(lines.x, lines.y), np.int64(1)
        ),
        rule.dive_every,
    )
    beside = _neighbour(lines, more)
    dives, before = np.r_[dives, more], np.r_[before, beside]
    head_x, head_y = lines.x[dives] - lines.x[before], lines.y[dives] - lines.y[before]
    # a node inside a line leaves it to the side
    head_x[len(dives) - len(more) :], head_y[len(dives) - len(more) :] = (
        -head_y[len(dives) - len(more) :],
        head_x[len(dives) - len(more) :].copy(),
    )
    size = np.maximum(np.hypot(head_x, head_y), 1e-9)

    # the way of the blood by the vessels on which the lines stand
    what = np.asarray(places.what)
    long = np.hypot(all_x[a] - all_x[b], all_y[a] - all_y[b])
    out, next_out = beds._ways(nodes, a, b, long, np.flatnonzero(what == 1), way_reach)
    back, next_back = beds._ways(nodes, a, b, long, np.flatnonzero(what == 2), way_reach)
    on_out = (next_out[a] == b) | (next_out[b] == a)
    on_back = (next_back[a] == b) | (next_back[b] == a)
    turned = np.where(on_out, next_out[b] == a, np.where(on_back, next_back[a] == b, False))
    first, last = np.where(turned, b, a), np.where(turned, a, b)
    with np.errstate(invalid="ignore"):
        lean = np.where(np.isfinite(back) & np.isfinite(out), out - back, 0.0)

    # lumens
    held = np.zeros(nodes, dtype=bool)
    held[:count] = True
    strand, strands, _, _, _ = beds.chains(nodes, a, b, held)
    middle_x, middle_y = 0.5 * (all_x[a] + all_x[b]), 0.5 * (all_y[a] + all_y[b])
    name = tissue.hash_u64(
        bed_key, tissue.STREAMS["lumen"], *tissue.cell_names(middle_x, middle_y)
    )
    strand_name = np.full(strands, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(strand_name, strand, name)
    own = np.exp(rule.lumen_sd * tissue.normal_of(tissue.rehash(strand_name))[strand])
    own = np.clip(own, *rule.lumen_held)
    from_wall, _ = walls.nearest(middle_x, middle_y, 4 * rule.foot_mm)
    wide = 1.0 + rule.foot * np.exp(-from_wall / rule.foot_mm)
    if outside is not None:
        near_edge = np.maximum(outside(middle_x, middle_y), 0.0) / rule.edge_lumen_mm
        wide = np.maximum(wide, 1.0 + rule.edge_lumen * np.exp(-(near_edge**2)))
    radius = 0.5 * lumen * rule.lumen * own * wide
    kind = np.full(len(a), _CAPILLARY, np.int64)
    role = np.full(len(a), _CAPILLARY_OF_A_BED, np.int64)
    pathway = np.full(len(a), -1, np.int64)
    if n_links:
        radius[:n_links] = links["radius"].to_numpy(float)
        kind[:n_links] = links["kind"].to_numpy(np.int64)
        role[:n_links] = links["role"].to_numpy(np.int64)
        pathway[:n_links] = links["pathway"].to_numpy(np.int64)

    # depth and waviness of the nodes that are no nodes of the field yet
    new = used.copy()
    new[:count] &= np.asarray(places.node) < 0
    deep, wavy = np.full(nodes, np.nan), np.full(nodes, np.nan)
    deep[new] = depth(all_x[new], all_y[new])
    beyond_new, bank_new = walls.nearest(all_x[new], all_y[new], rule.sink)
    at_axis = np.where(bank_new >= 0, banks.depth[np.maximum(bank_new, 0)], 0.0)
    share = beyond_new / rule.sink
    has_depth = (bank_new >= 0) & np.isfinite(at_axis)
    deep[new] = np.where(has_depth, share * deep[new] + (1.0 - share) * at_axis, deep[new])
    wavy[new] = rule.waviness
    if warp is not None:
        wavy[new] *= warp(all_x[new], all_y[new])

    number = np.cumsum(used) - 1
    return beds.Bed(
        x=all_x[used],
        y=all_y[used],
        depth=deep[used],
        warp=wavy[used],
        place_node=np.where(used[:count], number[:count], -1),
        of_place=np.flatnonzero(used) < count,
        a=number[first],
        b=number[last],
        radius=radius,
        kind=kind,
        role=role,
        pathway=pathway,
        factor=np.ones(len(a)),
        name=name,
        strand=strand_name[strand],
        lean=lean[used],
        way_out=out[used],
        on_edge=np.zeros(int(used.sum()), dtype=bool),
        dives=pd.DataFrame(
            dict(
                node=number[dives + count],
                x=lines.x[dives],
                y=lines.y[dives],
                hx=head_x / size,
                hy=head_y / size,
            )
        ),
        rises=pd.DataFrame(
            dict(node=np.zeros(0, np.int64), x=np.zeros(0), y=np.zeros(0))
        ),
        counts=dict(
            nodes_of_lines=int(n_lines),
            strands=int(strands),
            feet=int(len(feet)),
            left_out=int(left_out),
            joined_ahead=int(joined),
            ends_in_the_open=int(len(ends)),
            left_the_plane=int(len(dives)),
            left_from_one_sided_lines=int(len(more)),
            tied_to_others=int(len(tied)),
            from_tips_to_lines=int(len(at_line)),
            from_tips_to_vessels=int(len(other)),
            pieces_kept=int(len(a)),
        ),
    )


def rule_with(**numbers: object) -> Rule:
    """The rule with numbers of its own in the place of the defaults."""
    return dataclasses.replace(Rule(), **numbers)
