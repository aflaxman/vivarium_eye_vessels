"""The pattern of a planar capillary bed: a random foam with a direction, fixed in the tissue.

A bed is the honeycomb (Voronoi diagram) between cells whose centres are tissue-fixed points.
The centres are thinned from a lattice at absolute coordinates by a hard-core rule whose core
is an ellipse: long along the local axis of the bed, short across it. Pairs of cells that
lie one behind the other along the axis then lose the capillary between them. Every choice
is a hash of whole-number names (the indices of a lattice cell); nothing is drawn from a
generator, and every rule reads only a neighbourhood of fixed size.

The generator knows nothing of the retina: fields in (cells per area, axis, stretch, kind of
place), a planar graph out. Hashing, lattice, hard core and foam follow the prototype "growth"
(its tissue.py and beds.foam / hard_core / keep_apart), with integer keys throughout.
"""

from __future__ import annotations

from typing import Any, Callable

import numpy as np
from scipy.spatial import Delaunay, cKDTree
from scipy.special import ndtri

_GOLDEN = np.uint64(0x9E3779B97F4A7C15)
_M1 = np.uint64(0xBF58476D1CE4E5B9)
_M2 = np.uint64(0x94D049BB133111EB)

# Streams of this module (one per use). A bed adds 100 * its label.
S_LATTICE, S_KEEP, S_PRIORITY, S_THIN, S_MERGE, S_AXIS, S_PATCH, S_SWING, S_WARP, S_LUMEN, S_RING, S_STEM, S_TIE, S_LOSS = range(900, 914)


def _mix(z: np.ndarray) -> np.ndarray:
    z = z + _GOLDEN
    z = (z ^ (z >> np.uint64(30))) * _M1
    z = (z ^ (z >> np.uint64(27))) * _M2
    return z ^ (z >> np.uint64(31))


def hash_u64(seed: int, stream: int, *keys: Any) -> np.ndarray:
    """One 64-bit number per entry of the integer arrays ``keys`` (broadcast together)."""
    with np.errstate(over="ignore"):
        h = _mix(np.uint64(int(seed) % 2**64) ^ _mix(np.uint64(int(stream))))
        for key in keys:
            k = np.asarray(key).astype(np.int64).view(np.uint64)
            h = _mix(h ^ _mix(k))
    return h


def hash01(seed: int, stream: int, *keys: Any) -> np.ndarray:
    return (hash_u64(seed, stream, *keys) >> np.uint64(11)).astype(np.float64) / 2.0**53


def hash_normal(seed: int, stream: int, *keys: Any) -> np.ndarray:
    return ndtri(np.clip(hash01(seed, stream, *keys), 2.0**-53, 1.0 - 2.0**-53))


class Noise:
    """A smooth field of unit variance at absolute places: 24 plane waves whose directions,
    phases and wavelengths are hashes of (seed, stream, component, wave)."""

    def __init__(self, seed: int, stream: int, wavelengths: tuple[float, float], components: int = 1, waves: int = 24):
        comp, wave = np.meshgrid(np.arange(components), np.arange(waves), indexing="ij")
        psi = 2 * np.pi * hash01(seed, stream, comp, wave, 1)
        self.phase = 2 * np.pi * hash01(seed, stream, comp, wave, 2)
        lam = np.exp(np.log(wavelengths[0]) + (np.log(wavelengths[1]) - np.log(wavelengths[0])) * hash01(seed, stream, comp, wave, 3))
        self.kx, self.ky = 2 * np.pi * np.cos(psi) / lam, 2 * np.pi * np.sin(psi) / lam
        self.norm = np.sqrt(2.0 / waves)

    def __call__(self, x: np.ndarray, y: np.ndarray, component: int = 0) -> np.ndarray:
        x, y = np.asarray(x, float), np.asarray(y, float)
        out = np.zeros(x.shape)
        for a, b, c in zip(self.kx[component], self.ky[component], self.phase[component]):
            out += np.cos(a * x + b * y + c)  # wave by wave: a place gives the same number wherever it stands
        return self.norm * out


def lattice(seed: int, stream: int, spacing: float, box: tuple[float, float, float, float], jitter: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Points of a jittered triangular lattice at absolute coordinates in ``box`` (x0, y0, x1,
    y1) with the indices of their cells: the same points for every box that holds them."""
    x0, y0, x1, y1 = box
    row = spacing * np.sqrt(3.0) / 2.0
    j = np.arange(int(np.floor(y0 / row)) - 2, int(np.ceil(y1 / row)) + 3)
    i = np.arange(int(np.floor(x0 / spacing)) - 2, int(np.ceil(x1 / spacing)) + 3)
    ii, jj = np.meshgrid(i, j)
    ii, jj = ii.ravel(), jj.ravel()
    radius = jitter * spacing * np.sqrt(hash01(seed, stream, ii, jj, 1))
    angle = 2.0 * np.pi * hash01(seed, stream, ii, jj, 2)
    x = spacing * (ii + 0.5 * (jj & 1)) + radius * np.cos(angle)
    y = row * jj + radius * np.sin(angle)
    keep = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    return np.column_stack([x[keep], y[keep]]), ii[keep], jj[keep]


def keep_apart(n: int, i: np.ndarray, j: np.ndarray, priority: np.ndarray, passes: int, chosen: np.ndarray | None = None) -> np.ndarray:
    """Which of ``n`` things stay when the pairs (i, j) may not both stay: of a pair the one of
    higher priority, and in the next pass those that lost only to losers. ``chosen`` things
    stay whatever happens. Decided by what lies within ``passes`` pairs: the same in every field."""
    i, j = np.r_[i, j], np.r_[j, i]
    chosen = np.zeros(n, bool) if chosen is None else chosen.copy()
    open_ = ~chosen
    blocked = np.zeros(n, bool)
    blocked[i[chosen[j]]] = True
    open_ &= ~blocked
    for _ in range(passes):
        live = open_[i] & open_[j]
        beaten = np.zeros(n, bool)
        beaten[i[live & (priority[j] > priority[i])]] = True
        new = open_ & ~beaten
        chosen |= new
        blocked = np.zeros(n, bool)
        blocked[i[new[j]]] = True
        open_ &= ~new & ~blocked
    return chosen


def hard_core(points: np.ndarray, gap: np.ndarray, priority: np.ndarray, passes: int, always: np.ndarray, axis: np.ndarray, stretch: np.ndarray) -> np.ndarray:
    """Which points stay when none may have another inside its core: an ellipse of half axes
    gap * stretch along its axis and gap / stretch across it."""
    n = len(points)
    if n < 2:
        return np.ones(n, bool)
    places = np.round(points, 6)  # 1 nm: a comparison of distances is the same in every field
    reach = gap * stretch
    tree = cKDTree(places)
    pairs = tree.query_pairs(float(reach.max()), output_type="ndarray")
    i, j = np.r_[pairs[:, 0], pairs[:, 1]], np.r_[pairs[:, 1], pairs[:, 0]]
    d = places[j] - places[i]
    c, s = np.cos(axis[i]), np.sin(axis[i])
    along, across = d[:, 0] * c + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * c
    inside = np.hypot(along / stretch[i], across * stretch[i]) < gap[i]
    # a pair clashes when either lies in the core of the other
    key = np.minimum(i, j) * n + np.maximum(i, j)
    clash = np.unique(key[inside])
    return keep_apart(n, clash // n, clash % n, priority, passes, always)


def foam(points: np.ndarray, radius_most: np.ndarray) -> dict[str, np.ndarray]:
    """The honeycomb between cells with centres ``points``: vertices (circumcentres of the
    Delaunay triangles), edges as pairs of vertices, and the two cells of every edge. A
    triangle whose circumradius is over ``radius_most`` (mean of its corners) is not sound and
    carries no vertex."""
    tri = Delaunay(points)
    simplices, neighbors = tri.simplices, tri.neighbors
    p0, p1, p2 = points[simplices[:, 0]], points[simplices[:, 1]], points[simplices[:, 2]]
    d = 2.0 * (p0[:, 0] * (p1[:, 1] - p2[:, 1]) + p1[:, 0] * (p2[:, 1] - p0[:, 1]) + p2[:, 0] * (p0[:, 1] - p1[:, 1]))
    d = np.where(np.abs(d) < 1e-15, 1e-15, d)
    s0, s1, s2 = (p0**2).sum(1), (p1**2).sum(1), (p2**2).sum(1)
    cx = (s0 * (p1[:, 1] - p2[:, 1]) + s1 * (p2[:, 1] - p0[:, 1]) + s2 * (p0[:, 1] - p1[:, 1])) / d
    cy = (s0 * (p2[:, 0] - p1[:, 0]) + s1 * (p0[:, 0] - p2[:, 0]) + s2 * (p1[:, 0] - p0[:, 0])) / d
    centre = np.column_stack([cx, cy])
    good = np.hypot(*(centre - p0).T) < radius_most[simplices].mean(axis=1)
    t = np.repeat(np.arange(len(simplices)), 3)
    k = np.tile(np.arange(3), len(simplices))
    other = neighbors[t, k]
    use = (other > t) & good[t] & good[np.maximum(other, 0)]
    t, k, other = t[use], k[use], other[use]
    return dict(vertex=centre, a=t, b=other, left=simplices[t, (k + 1) % 3], right=simplices[t, (k + 2) % 3], corners=simplices, sound=good)


PATTERN: dict[str, Any] = dict(
    cell_lattice=0.023,  # mm: pitch of the lattice of candidate centres (growth)
    cell_jitter=0.45,
    cell_candidates=3.0,  # candidate islands per island wanted
    cell_gap=0.50,  # least distance between two islands, in island widths: less is less regular (fitted, design.md 2)
    cell_passes=3,
    cell_length_spread=(0.4, 1.6),  # the centre line of an island is this share of the mean, uniform
    cell_half_most=0.09,  # mm: longest half centre line of an island, and widest gap: they bound the reach of the rule
    cell_gap_most=0.06,
    cell_reach_short=0.045,  # mm: numerical (see bed_mesh)
    cell_pitch=0.4,  # points along the centre line of an island, in island widths (the foam is made between points)
    cell_pitch_range=(0.010, 0.024),  # mm
    # islands that stay per island asked for, by aspect (calibrated on uniform fields: work/calibrate_yield.py)
    cell_yield=((1.0, 1.425), (1.25, 1.207), (1.5, 1.086), (2.0, 0.979), (2.5, 0.914), (3.0, 0.872), (4.0, 0.814)),
    # length of the foam per area over the square root of the islands per area, by aspect (same calibration)
    foam_length=((1.0, 1.972), (1.25, 1.988), (1.5, 2.029), (2.0, 2.111), (2.5, 2.192), (3.0, 2.266), (4.0, 2.387)),
    foam_radius=2.6,  # a triangle is sound when its circumradius is below this many island widths
    foam_radius_most=0.5,  # mm
)


def _point_segment(px, py, ax, ay, bx, by):
    """Distance from points p to segments ab."""
    dx, dy = bx - ax, by - ay
    t = ((px - ax) * dx + (py - ay) * dy) / np.maximum(dx * dx + dy * dy, 1e-18)
    t = np.clip(t, 0.0, 1.0)
    return np.hypot(px - ax - t * dx, py - ay - t * dy)


def segment_distance(a0: np.ndarray, a1: np.ndarray, b0: np.ndarray, b1: np.ndarray) -> np.ndarray:
    """Distance between the segments a0-a1 and b0-b1 (arrays (m, 2)); 0 where they cross."""
    d = np.minimum(
        np.minimum(_point_segment(a0[:, 0], a0[:, 1], b0[:, 0], b0[:, 1], b1[:, 0], b1[:, 1]), _point_segment(a1[:, 0], a1[:, 1], b0[:, 0], b0[:, 1], b1[:, 0], b1[:, 1])),
        np.minimum(_point_segment(b0[:, 0], b0[:, 1], a0[:, 0], a0[:, 1], a1[:, 0], a1[:, 1]), _point_segment(b1[:, 0], b1[:, 1], a0[:, 0], a0[:, 1], a1[:, 0], a1[:, 1])),
    )

    def side(p, q, r):
        return (q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r[:, 0] - p[:, 0])

    cross = (side(a0, a1, b0) * side(a0, a1, b1) < 0) & (side(b0, b1, a0) * side(b0, b1, a1) < 0)
    return np.where(cross, 0.0, d)


def bed_mesh(
    seed: int,
    stream: int,
    box: tuple[float, float, float, float],
    fields: Callable[[np.ndarray], dict[str, np.ndarray]],
    p: dict[str, Any],
    seams: dict[str, np.ndarray] | None = None,
    pad: float = 0.3,
) -> dict[str, np.ndarray]:
    """The mesh of one bed in ``box`` (x0, y0, x1, y1), made on the box and ``pad`` round it.

    The bed is the foam between islands of tissue. An island is a straight line (its centre
    line) with the tissue nearer to it than to any other; where the bed has no direction the
    line is a point and the foam a honeycomb. ``fields(xy)`` gives at every place: ``n`` islands
    per mm^2 (0: no island has its centre here), ``aspect`` (length over width of an island,
    1 or more), ``axis`` (radians) and ``kind`` (0 an island of the bed, 1 an empty island: one
    that holds no bed, 2 no centre here).
    ``seams``: lines that are cells of their own whatever happens: ``xy`` (points (m, 2) along the
    lines, close together), ``cell`` (m: which seam a point belongs to), and per seam ``gap`` (no
    island nearer than this to its points), ``empty`` and ``key`` (a whole number that names it).

    Returns the cells (``cell_empty``, ``cell_seam``: index of the seam or -1, ``cell_key``: two
    whole numbers), the vertices and edges of the foam (``vertex``, ``a``, ``b``), for every edge
    the cells on its two sides (``left``, ``right``) and ``border`` (one side empty). Edges between
    two empty cells are left out.
    """
    x0, y0, x1, y1 = box
    wide = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    xy, ii, jj = lattice(seed, stream + S_LATTICE, p["cell_lattice"], wide, p["cell_jitter"])
    f = fields(xy)
    n, aspect, kind = f["n"], np.maximum(f["aspect"], 1.0), f["kind"]
    ys = np.array(p["cell_yield"], float)
    n_eff = n / np.interp(aspect, ys[:, 0], ys[:, 1])
    per_area = 2.0 / (np.sqrt(3.0) * p["cell_lattice"] ** 2)
    keep = (n > 0) & (kind != 2) & (hash01(seed, stream + S_KEEP, ii, jj) < p["cell_candidates"] * n_eff / per_area)
    xy, ii, jj, n_eff, aspect, kind, axis = xy[keep], ii[keep], jj[keep], n_eff[keep], aspect[keep], kind[keep], f["axis"][keep]
    width = 1.0 / np.sqrt(n_eff * aspect)
    lo, hi = p["cell_length_spread"]
    half = np.minimum(0.5 * (aspect - 1.0) * width * (lo + (hi - lo) * hash01(seed, stream + S_KEEP, ii, jj, 7)), p["cell_half_most"])
    gap = np.minimum(p["cell_gap"] * width, p["cell_gap_most"])
    priority = hash01(seed, stream + S_PRIORITY, ii, jj)
    ex, ey = np.cos(axis), np.sin(axis)
    e0 = np.round(np.column_stack([xy[:, 0] - half * ex, xy[:, 1] - half * ey]), 6)  # 1 nm
    e1 = np.round(np.column_stack([xy[:, 0] + half * ex, xy[:, 1] + half * ey]), 6)
    count = len(xy)
    fixed = np.zeros(count, bool)
    seam_of = np.full(count, -1, np.int64)
    n_seams = 0
    if seams is not None and len(seams["xy"]):
        n_seams = len(seams["gap"])
        s_xy = np.round(np.asarray(seams["xy"], float), 6)
        s_id = np.asarray(seams["cell"], np.int64)
        s_gap = np.asarray(seams["gap"], float)[s_id]
        e0, e1 = np.vstack([e0, s_xy]), np.vstack([e1, s_xy])
        gap = np.r_[gap, s_gap]
        half = np.r_[half, np.zeros(len(s_xy))]
        priority = np.r_[priority, np.full(len(s_xy), 2.0)]
        fixed = np.r_[fixed, np.ones(len(s_xy), bool)]
        seam_of = np.r_[seam_of, s_id]
        kind = np.r_[kind, np.where(np.asarray(seams["empty"], bool)[s_id], 1, 0)]
        width = np.r_[width, np.maximum(s_gap, 0.02)]
    total = len(e0)
    mid = 0.5 * (e0 + e1)
    # Two things can clash only when their middles are nearer than the sum of their reaches (half length plus gap).
    # Most reaches are short: pairs of two short ones are looked for within twice the short reach, pairs with a long
    # one within the long reach, so that the search stays small where the bed is dense.
    own = half + gap
    short = p["cell_reach_short"]
    is_short = own <= short
    tree = cKDTree(mid)
    pairs = tree.query_pairs(2.0 * short, output_type="ndarray")
    i, j = pairs[:, 0], pairs[:, 1]
    both = is_short[i] & is_short[j]
    i, j = i[both], j[both]
    long_ = np.flatnonzero(~is_short)
    if len(long_):
        found = cKDTree(mid[long_]).sparse_distance_matrix(tree, float(own.max() + own[long_].max()), output_type="ndarray")
        li, lj = long_[found["i"]], found["j"]
        ok = (li != lj) & (is_short[lj] | (li < lj))  # a pair of two long ones once
        i, j = np.r_[i, li[ok]], np.r_[j, lj[ok]]
    live = ~(fixed[i] & fixed[j])
    i, j = i[live], j[live]
    # a seam keeps islands at its own gap; two islands keep the mean of their gaps
    need = np.where(fixed[i], gap[i], np.where(fixed[j], gap[j], 0.5 * (gap[i] + gap[j])))
    near = np.hypot(mid[i, 0] - mid[j, 0], mid[i, 1] - mid[j, 1]) < half[i] + half[j] + need
    i, j, need = i[near], j[near], need[near]
    clash = segment_distance(e0[i], e1[i], e0[j], e1[j]) < need
    stay = keep_apart(total, i[clash], j[clash], priority, p["cell_passes"], fixed)
    idx = np.flatnonzero(stay)
    cell_seam = seam_of[idx]
    # one cell per island, one cell per seam
    is_island = cell_seam < 0
    n_island = int(is_island.sum())
    cell_of = np.where(is_island, np.cumsum(is_island) - 1, n_island + np.maximum(cell_seam, 0))
    n_cells = n_island + n_seams
    cell_empty = np.zeros(n_cells, bool)
    cell_empty[cell_of] = kind[idx] == 1
    cell_seam_id = np.full(n_cells, -1, np.int64)
    cell_seam_id[cell_of] = cell_seam
    cell_key = np.zeros((n_cells, 2), np.int64)
    isl = idx[is_island]
    cell_key[: n_island, 0], cell_key[: n_island, 1] = ii[isl], jj[isl]
    if n_seams:
        cell_key[n_island:, 0] = np.asarray(seams["key"], np.int64)
        cell_key[n_island:, 1] = 1 << 40
        cell_empty[n_island:] = np.asarray(seams["empty"], bool)
        cell_seam_id[n_island:] = np.arange(n_seams)
    cell_xy = np.zeros((n_cells, 2))
    cell_xy[cell_of] = mid[idx]
    cell_axis = np.zeros(n_cells)
    cell_axis[: n_island] = axis[isl]
    cell_half = np.zeros(n_cells)
    cell_half[: n_island] = half[isl]
    cell_width = np.zeros(n_cells)
    cell_width[cell_of] = width[idx]
    # the points between which the foam is made: along the centre line of every island, and the points of the seams
    pitch = np.clip(p["cell_pitch"] * width[isl], *p["cell_pitch_range"])
    k = 1 + np.ceil(2.0 * half[isl] / pitch).astype(int)
    k = np.where(half[isl] > 0, np.maximum(k, 2), 1)
    rep = np.repeat(np.arange(n_island), k)
    first = np.cumsum(k) - k
    step = np.arange(len(rep)) - first[rep]
    t = np.where(k[rep] > 1, step / np.maximum(k[rep] - 1, 1), 0.5)
    px = e0[isl][rep, 0] * (1 - t) + e1[isl][rep, 0] * t
    py = e0[isl][rep, 1] * (1 - t) + e1[isl][rep, 1] * t
    # a hashed shift of a tenth of a micrometre keeps points of parallel lines from lying on one circle
    px = px + 1e-4 * (hash01(seed, stream + S_THIN, ii[isl][rep], jj[isl][rep], step, 1) - 0.5)
    py = py + 1e-4 * (hash01(seed, stream + S_THIN, ii[isl][rep], jj[isl][rep], step, 2) - 0.5)
    points = np.column_stack([px, py])
    owner = rep
    if n_seams:
        sp = idx[~is_island]
        points = np.vstack([points, e0[sp]])
        owner = np.r_[owner, cell_of[~is_island]]
    points = np.round(points, 7)
    fm = foam(points, np.minimum(p["foam_radius"] * np.maximum(cell_width[owner], 1e-3), p["foam_radius_most"]))
    left, right = owner[fm["left"]], owner[fm["right"]]
    use = (left != right) & ~(cell_empty[left] & cell_empty[right])
    inside = (cell_xy[:, 0] >= x0) & (cell_xy[:, 0] < x1) & (cell_xy[:, 1] >= y0) & (cell_xy[:, 1] < y1)
    # a whole-number name for every vertex: the three cells it lies between, in any order
    corner = owner[fm["corners"]]
    name = hash_u64(seed, stream + S_TIE, cell_key[corner, 0], cell_key[corner, 1])
    vertex_name = (name[:, 0] ^ name[:, 1] ^ name[:, 2]).view(np.int64) >> 1
    return dict(
        cell_xy=cell_xy, cell_empty=cell_empty, cell_seam=cell_seam_id, cell_key=cell_key, cell_axis=cell_axis, cell_half=cell_half,
        cell_width=cell_width, cell_inside=inside, islands=n_island,
        vertex=fm["vertex"], vertex_cells=corner, vertex_name=vertex_name,
        a=fm["a"][use], b=fm["b"][use], left=left[use], right=right[use], border=(cell_empty[left] != cell_empty[right])[use],
    )


def islands_for_length(length_per_area: np.ndarray, aspect: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    """Islands per area that give a foam of ``length_per_area`` (mm per mm^2) at this aspect."""
    table = np.array(p["foam_length"], float)
    return (np.asarray(length_per_area, float) / np.interp(aspect, table[:, 0], table[:, 1])) ** 2


def wall_key(mesh: dict[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """Two whole numbers that name the wall between the two cells of every edge (the same for all
    edges of one wall, whatever field they are made in)."""
    key = mesh["cell_key"]
    one = key[mesh["left"], 0] * 2097169 + key[mesh["left"], 1]
    two = key[mesh["right"], 0] * 2097169 + key[mesh["right"], 1]
    return np.minimum(one, two), np.maximum(one, two)


# ------------------------------------------------------------------------------------------
# from a mesh to vessels: blind ends, relaxed junctions, which vessel runs on at a junction
# ------------------------------------------------------------------------------------------
def without_blind_ends(n: int, a: np.ndarray, b: np.ndarray, alive: np.ndarray, anchored: np.ndarray) -> np.ndarray:
    """Edges that stay when every edge that ends at a vertex with no other edge is taken out,
    again and again; an ``anchored`` vertex may hold a single edge."""
    alive = alive.copy()
    while True:
        degree = np.bincount(a[alive], minlength=n) + np.bincount(b[alive], minlength=n)
        blind = alive & (((degree[a] == 1) & ~anchored[a]) | ((degree[b] == 1) & ~anchored[b]))
        if not blind.any():
            return alive
        alive &= ~blind


def relax(xy: np.ndarray, a: np.ndarray, b: np.ndarray, free: np.ndarray, rounds: int = 2, pull2: float = 0.4, pull3: float = 0.15) -> np.ndarray:
    """Round the corners of the honeycomb: a vertex between two others moves towards their
    middle, a junction a little towards the middle of its neighbours (growth)."""
    n = len(xy)
    xy = xy.copy()
    degree = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    pull = np.where(degree == 2, pull2, pull3)[:, None]
    for _ in range(rounds):
        total = np.zeros((n, 2))
        np.add.at(total, a, xy[b])
        np.add.at(total, b, xy[a])
        mean = total / np.maximum(degree, 1)[:, None]
        xy = np.where((free & (degree >= 2))[:, None], xy + pull * (mean - xy), xy)
    return xy


def run_on(xy: np.ndarray, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For every edge the vertex before ``a`` and the vertex after ``b`` through which its
    course runs on smoothly (-1: none). At a vertex with two edges each runs on into the
    other. At a vertex with three or more edges the two that make the straightest pair run
    on into each other; the others end there."""
    n, m = len(xy), len(a)
    ends = np.r_[a, b]  # vertex of every half edge
    other = np.r_[b, a]
    edge = np.r_[np.arange(m), np.arange(m)]
    order = np.argsort(ends, kind="stable")
    ends_s, other_s, edge_s = ends[order], other[order], edge[order]
    start = np.searchsorted(ends_s, np.arange(n))
    count = np.bincount(ends, minlength=n)
    partner = np.full(2 * m, -1, np.int64)  # for every half edge, the far vertex of the edge it runs on into
    # two edges: each other's partner
    two = np.flatnonzero(count == 2)
    h0, h1 = order[start[two]], order[start[two] + 1]
    partner[h0], partner[h1] = other[h1], other[h0]
    for k in (3, 4, 5):
        some = np.flatnonzero(count == k)
        if len(some) == 0:
            continue
        idx = start[some][:, None] + np.arange(k)[None, :]
        far = other_s[idx]
        d = xy[far] - xy[some][:, None, :]
        d = d / np.maximum(np.hypot(d[..., 0], d[..., 1]), 1e-12)[..., None]
        dot = (d[:, :, None, :] * d[:, None, :, :]).sum(-1)
        dot[:, np.arange(k), np.arange(k)] = 2.0
        flat = dot.reshape(len(some), -1).argmin(axis=1)
        i, j = flat // k, flat % k
        rows = np.arange(len(some))
        hi, hj = order[idx[rows, i]], order[idx[rows, j]]
        partner[hi], partner[hj] = other[hj], other[hi]
    return partner[:m], partner[m:]


def course_pieces(
    x: np.ndarray, y: np.ndarray, z: np.ndarray, a: np.ndarray, b: np.ndarray, before: np.ndarray, after: np.ndarray,
    straight: np.ndarray, swing: np.ndarray, phase: np.ndarray, turns: np.ndarray, weight: np.ndarray, warp: Noise | None, warp_mm: float, piece: float,
) -> dict[str, np.ndarray]:
    """Cut every link into straight pieces of at most ``piece`` along a smooth course.

    A link runs from a to b as a Catmull-Rom curve whose tangents come from ``before`` and
    ``after`` (-1: the link leaves straight); it swings sideways by ``swing`` (a share of its
    length, signed) times sin(pi t) sin(2 pi (turns t + phase)), and is displaced by the
    tissue-fixed field ``warp`` (two components) of ``warp_mm``, at the nodes too, weighted by
    ``weight`` of its two nodes (0: the node stays). ``straight`` links are one piece.
    Returns points x, y, z (the nodes first, then the new points), pieces a, b, link.
    """
    def displaced(px, py, w):
        if warp is None or warp_mm == 0:
            return px, py
        return px + warp_mm * w * warp(px, py, 0), py + warp_mm * w * warp(px, py, 1)

    node_x, node_y = displaced(x, y, weight)
    xa, ya, xb, yb = x[a], y[a], x[b], y[b]
    flat = np.hypot(xb - xa, yb - ya)
    span = np.hypot(flat, np.abs(z[b] - z[a]))
    pieces = np.where(straight, 1, np.maximum(1, np.ceil(span * (1.0 + 1.5 * np.abs(swing)) / piece).astype(int)))
    rep = np.repeat(np.arange(len(a)), pieces - 1)
    first = np.cumsum(pieces - 1) - (pieces - 1)
    t = (np.arange(len(rep)) - first[rep] + 1) / pieces[rep]
    bf, af = before[rep], after[rep]
    p1x, p1y, p2x, p2y = xa[rep], ya[rep], xb[rep], yb[rep]
    p0x = np.where(bf >= 0, x[np.maximum(bf, 0)], 2 * p1x - p2x)
    p0y = np.where(bf >= 0, y[np.maximum(bf, 0)], 2 * p1y - p2y)
    p3x = np.where(af >= 0, x[np.maximum(af, 0)], 2 * p2x - p1x)
    p3y = np.where(af >= 0, y[np.maximum(af, 0)], 2 * p2y - p1y)
    # tangents no longer than the link itself, so that a short link between two long ones does not loop
    span_r = np.maximum(flat[rep], 1e-9)
    m1x, m1y = 0.5 * (p2x - p0x), 0.5 * (p2y - p0y)
    m2x, m2y = 0.5 * (p3x - p1x), 0.5 * (p3y - p1y)
    s1 = np.minimum(1.0, span_r / np.maximum(np.hypot(m1x, m1y), 1e-12))
    s2 = np.minimum(1.0, span_r / np.maximum(np.hypot(m2x, m2y), 1e-12))
    m1x, m1y, m2x, m2y = m1x * s1, m1y * s1, m2x * s2, m2y * s2
    t2, t3 = t * t, t * t * t
    h00, h10, h01, h11 = 2 * t3 - 3 * t2 + 1, t3 - 2 * t2 + t, -2 * t3 + 3 * t2, t3 - t2
    sx = h00 * p1x + h10 * m1x + h01 * p2x + h11 * m2x
    sy = h00 * p1y + h10 * m1y + h01 * p2y + h11 * m2y
    wave = swing[rep] * np.sin(np.pi * t) * np.sin(2 * np.pi * (turns[rep] * t + phase[rep]))
    sx = sx - wave * (p2y - p1y)
    sy = sy + wave * (p2x - p1x)
    w = weight[a][rep] * (1 - t) + weight[b][rep] * t
    sx, sy = displaced(sx, sy, w)
    sz = z[a][rep] * (1 - t) + z[b][rep] * t
    count = len(x)
    mid = count + np.arange(len(rep))
    rep2 = np.repeat(np.arange(len(a)), pieces)
    i = np.arange(len(rep2)) - (np.cumsum(pieces) - pieces)[rep2]
    mid_or = mid if len(mid) else np.zeros(1, np.int64)
    safe = max(len(mid) - 1, 0)
    pa = np.where(i == 0, a[rep2], mid_or[np.clip(first[rep2] + i - 1, 0, safe)])
    pb = np.where(i == pieces[rep2] - 1, b[rep2], mid_or[np.clip(first[rep2] + i, 0, safe)])
    px, py, pz = np.r_[node_x, sx], np.r_[node_y, sy], np.r_[z, sz]
    length = np.sqrt((px[pa] - px[pb]) ** 2 + (py[pa] - py[pb]) ** 2 + (pz[pa] - pz[pb]) ** 2)
    return dict(x=px, y=py, z=pz, a=pa, b=pb, link=rep2, piece_length=length, link_length=np.bincount(rep2, length, minlength=len(a)))


# ------------------------------------------------------------------------------------------
# a drawing of a bed as a tracer would make it of a picture, for matched measurement
# ------------------------------------------------------------------------------------------
def tracing(xa, ya, xb, yb, width_um, centre: tuple[float, float], side: float, um: float = 9.9, fine: int = 3, level: float = 0.5) -> np.ndarray:
    """Binary drawing of straight pieces (mm) with the given line widths (um) in a square field:
    drawn on a grid ``fine`` times finer, then every pixel of ``um`` is vessel when at least
    ``level`` of it is covered. Row 0 is the top (+y)."""
    from PIL import Image, ImageDraw

    pixels = int(round(1000.0 * side / um))
    big = pixels * fine
    scale = big / side
    left, top = centre[0] - side / 2, centre[1] + side / 2
    canvas = Image.new("L", (big, big), 0)
    draw = ImageDraw.Draw(canvas)
    u0, v0, u1, v1 = (xa - left) * scale, (top - ya) * scale, (xb - left) * scale, (top - yb) * scale
    wide = np.maximum(1, np.round(np.asarray(width_um) / um * fine)).astype(int)
    near = (np.maximum(u0, u1) > -20) & (np.minimum(u0, u1) < big + 20) & (np.maximum(v0, v1) > -20) & (np.minimum(v0, v1) < big + 20)
    for k in np.flatnonzero(near):
        draw.line([(u0[k], v0[k]), (u1[k], v1[k])], fill=255, width=int(wide[k]))
        if wide[k] >= 3:
            r = wide[k] / 2
            draw.ellipse((u1[k] - r, v1[k] - r, u1[k] + r, v1[k] + r), fill=255)
    full = np.asarray(canvas, np.float32) / 255.0
    return full.reshape(pixels, fine, pixels, fine).mean(axis=(1, 3)) >= level
