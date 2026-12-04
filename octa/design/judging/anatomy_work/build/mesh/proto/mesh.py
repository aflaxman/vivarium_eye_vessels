"""A planar capillary mesh from a point pattern that is fixed in the tissue.

    candidates on a lattice of the whole retina (jitter and marks from hashes of the cell)
 -> thinning to a hard-core pattern with elliptical exclusion along a direction field
    (Matern type II: a point dies if a point with a higher mark lies in its ellipse)
 -> Delaunay triangulation; its dual is the mesh (vertices at circumcentres)
 -> clusters of cells (stars along the direction, pairs, the void); only edges between
    two different clusters stay, so no edge ever ends blind
 -> strands between junctions, a smooth course through each junction for the two strands
    that continue each other, resampling, and a tissue-fixed wobble

Every step is a rule of bounded reach on tissue-fixed numbers, so the mesh inside a field does
not depend on the field as long as the field is padded by ``reach`` (see build.HALO).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from scipy.spatial import Delaunay, cKDTree

import hashing

CELL = 0.012  # mm, lattice of candidates
PARENTS = 9.0  # candidates per exclusion ellipse that the thinning sees
STEP = 0.007  # mm, spacing of the nodes along a capillary
VOID = -1


@dataclass
class BedMesh:
    xy: np.ndarray  # (n, 2) nodes
    a: np.ndarray  # segments: first node
    b: np.ndarray  # second node
    strand: np.ndarray  # strand of every segment
    junction: np.ndarray  # bool per node: a junction of the mesh
    key: np.ndarray  # tissue-fixed integer per node (for marks that must not depend on the field)
    strand_key: np.ndarray  # tissue-fixed integer per strand
    ends: np.ndarray = field(default_factory=lambda: np.zeros((0, 2), np.int64))  # the two end nodes of every strand
    strand_length: np.ndarray = field(default_factory=lambda: np.zeros(0))
    node_strand: np.ndarray = field(default_factory=lambda: np.zeros(0, np.int64))  # strand of every node, -1 at a junction
    seeds: np.ndarray = field(default_factory=lambda: np.zeros((0, 2)))
    seed_void: np.ndarray = field(default_factory=lambda: np.zeros(0, bool))
    info: dict = field(default_factory=dict)


def lattice_candidates(seed: int, stream: int, box: tuple[float, float, float, float], cell: float = CELL):
    """Jittered points of the retina-wide lattice inside ``box`` (x0, y0, x1, y1): their
    tissue-fixed key and position."""
    i0, i1 = int(np.floor(box[0] / cell)), int(np.ceil(box[2] / cell))
    j0, j1 = int(np.floor(box[1] / cell)), int(np.ceil(box[3] / cell))
    ii, jj = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    x = (ii + hashing.uniform(seed, stream, ii, jj, 0)) * cell
    y = (jj + hashing.uniform(seed, stream, ii, jj, 1)) * cell
    key = (ii.astype(np.int64) + (1 << 20)) * (1 << 21) + (jj.astype(np.int64) + (1 << 20))
    return key, np.column_stack([x, y])


def thin(xy: np.ndarray, mark: np.ndarray, radius: np.ndarray, kappa: np.ndarray, direction: np.ndarray) -> np.ndarray:
    """Matern type II thinning with an ellipse of area pi radius^2 and axis ratio kappa along
    ``direction`` at every point. Returns the survivors."""
    long_axis = radius * np.sqrt(kappa)
    short_axis = radius / np.sqrt(kappa)
    tree = cKDTree(xy)
    alive = np.ones(len(xy), bool)
    # pairs by classes of reach, so that a few wide ellipses do not make every query wide
    order = np.argsort(long_axis)
    edges = np.unique(np.concatenate([[0], np.searchsorted(long_axis[order], long_axis[order[0]] * 1.6 ** np.arange(1, 40)), [len(xy)]]))
    for lo, hi in zip(edges[:-1], edges[1:]):
        if hi <= lo:
            continue
        idx = order[lo:hi]
        reach = float(long_axis[idx].max())
        found = cKDTree(xy[idx]).sparse_distance_matrix(tree, reach, output_type="ndarray")
        src, dst = idx[found["i"]], found["j"]
        d = xy[dst] - xy[src]
        along = d[:, 0] * direction[src, 0] + d[:, 1] * direction[src, 1]
        across = -d[:, 0] * direction[src, 1] + d[:, 1] * direction[src, 0]
        inside = (along / long_axis[src]) ** 2 + (across / short_axis[src]) ** 2 < 1.0
        beaten = inside & (mark[dst] > mark[src])
        alive[np.unique(src[beaten])] = False
    return alive


def circumcentres(points: np.ndarray, simplices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Circumcentre and circumradius of every triangle, computed from its lowest corner so
    that the same triangle gives the same numbers in every field."""
    corners = points[simplices]
    first = np.lexsort((corners[:, :, 1], corners[:, :, 0]), axis=1)[:, 0]
    rows = np.arange(len(simplices))
    origin = corners[rows, first]
    b = corners[rows, (first + 1) % 3] - origin
    c = corners[rows, (first + 2) % 3] - origin
    d = 2.0 * (b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0])
    d = np.where(np.abs(d) < 1e-18, 1e-18, d)
    bb, cc = (b**2).sum(axis=1), (c**2).sum(axis=1)
    ux = (c[:, 1] * bb - b[:, 1] * cc) / d
    uy = (b[:, 0] * cc - c[:, 0] * bb) / d
    return origin + np.column_stack([ux, uy]), np.hypot(ux, uy)


def _clusters(
    seed: int,
    stream: int,
    key: np.ndarray,
    xy: np.ndarray,
    void: np.ndarray,
    direction: np.ndarray,
    edges: np.ndarray,
    star_sizes: tuple[float, ...],
    pair_share: float,
    absorb: np.ndarray,
    rounds: int = 2,
) -> np.ndarray:
    """Cluster of every seed. Void seeds are one cluster. In each round a free seed whose
    mark beats all its free neighbours gathers up to three of them, those that lie along
    the direction (a star); of what is left, two seeds that prefer each other form a pair.
    ``absorb`` is the chance of a seed beside the void to join it."""
    n = len(xy)
    cluster = np.arange(n)
    cluster[void] = VOID
    src = np.concatenate([edges[:, 0], edges[:, 1]])
    dst = np.concatenate([edges[:, 1], edges[:, 0]])
    # beside the void
    touches = np.zeros(n, bool)
    touches[src[void[dst] & ~void[src]]] = True
    joins = touches & (hashing.uniform(seed, stream, key, 5) < absorb)
    cluster[joins] = VOID
    free = ~void & ~joins
    delta = xy[dst] - xy[src]
    length = np.maximum(np.hypot(delta[:, 0], delta[:, 1]), 1e-12)
    align = np.abs(delta[:, 0] * direction[src, 0] + delta[:, 1] * direction[src, 1]) / length
    align = align + 0.25 * hashing.uniform(seed, stream, key[src], key[dst], 2)
    for turn in range(rounds):
        mark = hashing.uniform(seed, stream, key, 10 + turn)
        live = free[src] & free[dst]
        s, d, al = src[live], dst[live], align[live]
        beaten = np.zeros(n, bool)
        beaten[s[mark[d] > mark[s]]] = True
        centre = free & ~beaten
        want = np.searchsorted(np.cumsum(star_sizes), hashing.uniform(seed, stream, key, 20 + turn))
        from_centre = centre[s]
        cs, cd, ca = s[from_centre], d[from_centre], al[from_centre]
        order = np.lexsort((-ca, cs))
        cs, cd = cs[order], cd[order]
        rank = np.arange(len(cs)) - np.searchsorted(cs, cs, side="left")
        chosen = rank < want[cs]
        cs, cd = cs[chosen], cd[chosen]
        taken = centre & (want > 0)
        if len(cs):
            # a seed wanted by two centres goes to the one with the higher mark
            order = np.lexsort((-mark[cs], cd))
            cs, cd = cs[order], cd[order]
            first = np.concatenate([[True], cd[1:] != cd[:-1]])
            cluster[cd[first]] = cs[first]
            taken[cd[first]] = True
        free = free & ~taken
    # pairs among the rest
    keep = free[src] & free[dst]
    ps, pd, pa = src[keep], dst[keep], align[keep]
    if len(ps):
        order = np.lexsort((-pa, ps))
        ps, pd = ps[order], pd[order]
        first = np.concatenate([[True], ps[1:] != ps[:-1]])
        best = np.full(n, -1)
        best[ps[first]] = pd[first]
        idx = np.flatnonzero(best >= 0)
        mutual = idx[best[best[idx]] == idx]
        lower = mutual[mutual < best[mutual]]
        pick = hashing.uniform(seed, stream, np.minimum(key[lower], key[best[lower]]), 3) < pair_share
        cluster[best[lower[pick]]] = lower[pick]
    return cluster


def build(
    seed: int,
    stream: int,
    box: tuple[float, float, float, float],
    density: Callable[[np.ndarray], np.ndarray],
    direction: Callable[[np.ndarray], tuple[np.ndarray, np.ndarray]],
    void_radius: Callable[[np.ndarray], np.ndarray],
    length_factor: float,
    star_sizes: tuple[float, ...] = (0.15, 0.40, 0.30, 0.15),
    pair_share: float = 0.5,
    absorb: Callable[[np.ndarray], np.ndarray] | float = 0.0,
    wobble: tuple[float, tuple[float, ...]] = (0.006, (0.035, 0.06, 0.1)),
    relax: float = 0.25,
    min_density: float = 4.0,
    max_radius: float = 0.14,
    cell: float = CELL,
    warp: tuple[Callable, Callable] | None = None,
    rounds: int = 2,
    density_bound: Callable[[np.ndarray], np.ndarray] | None = None,
    void_keep: float = 0.12,
    void_relax: int = 3,
) -> BedMesh:
    """The mesh of one bed in ``box`` (pad it by the reach of the rules; the caller crops).

    ``density(xy)`` is the capillary length per area wanted (mm per mm^2; below
    ``min_density`` the bed does not exist there), ``direction(xy)`` the unit vector and
    the axis ratio of the meshes, ``void_radius(xy)`` is positive where the tissue is kept
    free of this bed for another reason (the avascular zone, the disc, beside an artery)
    and then gives the spacing of the void seeds there. ``length_factor`` is the measured
    constant c in  length per area = c * sqrt(seeds per area).
    """
    key, xy = lattice_candidates(seed, stream, box, cell)
    lot = hashing.uniform(seed, stream, key, 7)
    forced = void_radius(xy)

    def spacing(wanted: np.ndarray, forced: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        void = (forced > 0) | (wanted < min_density)
        seeds_per_area = (np.maximum(wanted, min_density) / length_factor) ** 2
        radius = np.minimum(1.0 / np.sqrt(np.pi * seeds_per_area), max_radius)
        return void, np.where(void, np.where(forced > 0, forced, 0.04), radius)

    if density_bound is not None:
        # candidates that even the largest density would not keep go before anything costly is computed
        _, radius = spacing(density_bound(xy), forced)
        first = lot < PARENTS * cell * cell / (np.pi * np.minimum(radius, 0.04) ** 2)
        key, xy, lot, forced = key[first], xy[first], lot[first], forced[first]
    void, radius = spacing(density(xy), forced)
    # candidates are thinned so that each ellipse sees about PARENTS of them
    keep = lot < PARENTS * cell * cell / (np.pi * radius**2)
    key, xy, void, radius = key[keep], xy[keep], void[keep], radius[keep]
    # void seeds are needed only beside the bed
    if void.any() and (~void).any():
        gap, _ = cKDTree(xy[~void]).query(xy[void], distance_upper_bound=void_keep)
        near = np.ones(len(xy), bool)
        near[np.flatnonzero(void)[~np.isfinite(gap)]] = False
        key, xy, void, radius = key[near], xy[near], void[near], radius[near]
    if (~void).sum() < 4:
        return BedMesh(np.zeros((0, 2)), *(np.zeros(0, np.int64),) * 3, np.zeros(0, bool), np.zeros(0, np.int64), np.zeros(0, np.int64))
    unit, kappa = direction(xy)
    kappa = np.where(void, 1.0, kappa)
    mark = hashing.uniform(seed, stream, key, 8)
    if warp is None:
        alive = thin(xy, mark, radius, kappa, unit)
        key, xy, void, unit = key[alive], xy[alive], void[alive], unit[alive]
        plane = xy
    else:
        # an isotropic pattern in a warped plane is an anisotropic one in the retina
        plane, scale, valid = warp[0](xy)
        key, xy, void, radius, unit, plane, scale, mark = (
            v[valid] for v in (key, xy, void, radius, unit, plane, scale, mark)
        )
        alive = thin(plane, mark, radius * scale, np.ones(len(plane)), unit)
        key, xy, void, unit, plane = key[alive], xy[alive], void[alive], unit[alive], plane[alive]

    tri = Delaunay(plane)
    simplices, neighbours = tri.simplices, tri.neighbors
    centre, circumradius = circumcentres(plane, simplices)
    if warp is not None:
        centre, valid = warp[1](centre)
        corner = xy[simplices]
        circumradius = np.where(valid, np.linalg.norm(corner[:, 0] - centre, axis=1), np.inf)
    inside = (
        (centre[:, 0] > box[0]) & (centre[:, 0] < box[2]) & (centre[:, 1] > box[1]) & (centre[:, 1] < box[3])
        & (circumradius < 3.0 * max_radius)
    )
    # Delaunay edges and the dual edge (two triangles) of each
    t = np.repeat(np.arange(len(simplices)), 3)
    k = np.tile(np.arange(3), len(simplices))
    other = neighbours[t, k]
    good = (other > t) & inside[t] & inside[np.maximum(other, 0)]
    t, k, other = t[good], k[good], other[good]
    p = simplices[t, (k + 1) % 3]
    q = simplices[t, (k + 2) % 3]
    edges = np.column_stack([p, q])

    absorb_chance = absorb(xy) if callable(absorb) else np.full(len(xy), float(absorb))
    cluster = _clusters(seed, stream + 1000, key, xy, void, unit, edges, star_sizes, pair_share, absorb_chance, rounds)
    stays = cluster[p] != cluster[q]
    va, vb = t[stays], other[stays]

    # vertices in use, and one round of relaxation towards the mean of the neighbours
    n_tri = len(simplices)
    degree = np.bincount(np.concatenate([va, vb]), minlength=n_tri)
    pos = centre.copy()
    if relax > 0:
        total = np.zeros((n_tri, 2))
        np.add.at(total, va, centre[vb])
        np.add.at(total, vb, centre[va])
        used = degree > 0
        pos[used] = (1 - relax) * centre[used] + relax * total[used] / degree[used, None]
    # the border of the void (the terminal ring, the edge of a capillary-free zone) is smoothed further
    if void_relax > 0:
        beside_void = (cluster[simplices] == VOID).any(axis=1) & (degree > 0)
        for _ in range(void_relax):
            total = np.zeros((n_tri, 2))
            np.add.at(total, va, pos[vb])
            np.add.at(total, vb, pos[va])
            pos[beside_void] = 0.5 * pos[beside_void] + 0.5 * total[beside_void] / degree[beside_void, None]
    vertex_key = _vertex_keys(key, simplices)

    mesh = _strands(seed, stream + 2000, pos, va, vb, degree, vertex_key, wobble)
    mesh.seeds, mesh.seed_void = xy, cluster == VOID
    mesh.info = {"seeds": int(len(xy)), "void_seeds": int(void.sum())}
    return mesh


def _vertex_keys(seed_key: np.ndarray, simplices: np.ndarray) -> np.ndarray:
    """A tissue-fixed integer for every triangle: a hash of the keys of its corners."""
    corner = np.sort(seed_key[simplices], axis=1)
    return (hashing.bits(0, 1, corner[:, 0], corner[:, 1], corner[:, 2]) >> np.uint64(2)).astype(np.int64)


def _strands(
    seed: int,
    stream: int,
    pos: np.ndarray,
    va: np.ndarray,
    vb: np.ndarray,
    degree: np.ndarray,
    vertex_key: np.ndarray,
    wobble: tuple[float, tuple[float, ...]],
) -> BedMesh:
    """Chains between junctions, smoothed and resampled."""
    n = len(pos)
    # adjacency as a padded table (degree is at most 3 by construction; ends have 1)
    order = np.argsort(np.concatenate([va, vb]), kind="stable")
    src = np.concatenate([va, vb])[order]
    dst = np.concatenate([vb, va])[order]
    start = np.searchsorted(src, np.arange(n))
    slot = np.arange(len(src)) - start[src]
    nbr = np.full((n, 4), -1, dtype=np.int64)
    ok = slot < 4
    nbr[src[ok], slot[ok]] = dst[ok]
    is_junction = degree != 2

    # the two edges of a junction that continue each other: the straightest pair
    tangent = np.zeros((n, 2))
    through = np.full((n, 2), -1, dtype=np.int64)
    j3 = np.flatnonzero(degree == 3)
    if len(j3):
        d = pos[nbr[j3, :3]] - pos[j3][:, None, :]
        d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-12)
        dots = np.stack([(d[:, 0] * d[:, 1]).sum(1), (d[:, 0] * d[:, 2]).sum(1), (d[:, 1] * d[:, 2]).sum(1)], axis=1)
        pair = np.array([[0, 1], [0, 2], [1, 2]])[dots.argmin(axis=1)]
        rows = np.arange(len(j3))
        tng = d[rows, pair[:, 0]] - d[rows, pair[:, 1]]
        tangent[j3] = tng / np.maximum(np.linalg.norm(tng, axis=1, keepdims=True), 1e-12)
        through[j3, 0] = nbr[j3, :3][rows, pair[:, 0]]
        through[j3, 1] = nbr[j3, :3][rows, pair[:, 1]]

    # walk every chain once: from a junction along each of its edges to the next junction
    chains: list[list[int]] = []
    junctions = np.flatnonzero(is_junction & (degree > 0))
    nbr_list = nbr.tolist()
    junction_flag = is_junction.tolist()
    for j in junctions.tolist():
        for first in nbr_list[j]:
            if first < 0:
                break
            chain = [j, first]
            prev, cur = j, first
            while not junction_flag[cur]:
                a, b = nbr_list[cur][0], nbr_list[cur][1]
                nxt = b if a == prev else a
                chain.append(nxt)
                prev, cur = cur, nxt
            last = chain[-1]
            # each chain is found from both ends: keep the one that starts at the lower key
            if (vertex_key[j], vertex_key[chain[1]]) <= (vertex_key[last], vertex_key[chain[-2]]):
                chains.append(chain)
    if not chains:
        return BedMesh(np.zeros((0, 2)), *(np.zeros(0, np.int64),) * 3, np.zeros(0, bool), np.zeros(0, np.int64), np.zeros(0, np.int64))

    lengths = np.fromiter((len(c) for c in chains), dtype=np.int64, count=len(chains))
    flat = np.fromiter((v for c in chains for v in c), dtype=np.int64, count=int(lengths.sum()))
    chain_of = np.repeat(np.arange(len(chains)), lengths)
    first_of = np.concatenate([[0], np.cumsum(lengths)[:-1]])
    last_of = first_of + lengths - 1
    pts = pos[flat]
    # tangents: central differences inside, the course of the junction at the ends
    tan = np.zeros_like(pts)
    inner = np.ones(len(flat), bool)
    inner[first_of] = False
    inner[last_of] = False
    idx = np.flatnonzero(inner)
    tan[idx] = 0.5 * (pts[idx + 1] - pts[idx - 1])
    for end, step in ((first_of, 1), (last_of, -1)):
        v = flat[end]
        towards = pts[end + step] - pts[end]
        span = np.linalg.norm(towards, axis=1, keepdims=True)
        own = towards * step
        is_through = (through[v, 0] == flat[end + step]) | (through[v, 1] == flat[end + step])
        sign = np.sign((tangent[v] * towards).sum(axis=1, keepdims=True))
        smooth = tangent[v] * sign * span * step
        tan[end] = np.where(is_through[:, None], 0.6 * smooth + 0.4 * own, own)
    # Hermite pieces, each cut into a number of steps by its length
    a_idx = np.flatnonzero(np.arange(len(flat)) != last_of[chain_of])
    p0, p1, m0, m1 = pts[a_idx], pts[a_idx + 1], tan[a_idx], tan[a_idx + 1]
    chord = np.linalg.norm(p1 - p0, axis=1)
    sub = 6
    s = (np.arange(sub) / sub)[None, :, None]
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    dense = h00 * p0[:, None] + h10 * m0[:, None] + h01 * p1[:, None] + h11 * m1[:, None]
    dense = dense.reshape(-1, 2)
    dense_chain = np.repeat(chain_of[a_idx], sub)
    # append the last point of every chain
    dense = np.vstack([dense, pts[last_of]])
    dense_chain = np.concatenate([dense_chain, np.arange(len(chains))])
    rank = np.concatenate([np.arange(len(a_idx) * sub), np.full(len(chains), np.iinfo(np.int64).max)])
    order = np.lexsort((rank, dense_chain))
    dense, dense_chain = dense[order], dense_chain[order]
    step = np.linalg.norm(np.diff(dense, axis=0), axis=1)
    step[dense_chain[1:] != dense_chain[:-1]] = 0.0
    arc = np.concatenate([[0.0], np.cumsum(step)])
    chain_start = np.searchsorted(dense_chain, np.arange(len(chains)))
    chain_end = np.searchsorted(dense_chain, np.arange(len(chains)), side="right") - 1
    chain_len = arc[chain_end] - arc[chain_start]
    # arc length within the chain, and a coordinate that rises from chain to chain
    arc = arc - arc[chain_start][dense_chain]
    ladder = arc + 10.0 * dense_chain
    pieces = np.maximum(np.round(chain_len / STEP).astype(np.int64), 1)
    # interior samples of every chain at equal arc length
    count = pieces - 1
    which = np.repeat(np.arange(len(chains)), count)
    local = np.arange(len(which)) - np.repeat(np.concatenate([[0], np.cumsum(count)[:-1]]), count) + 1
    target = chain_len[which] * local / pieces[which] + 10.0 * which
    sx = np.interp(target, ladder, dense[:, 0])
    sy = np.interp(target, ladder, dense[:, 1])

    # nodes: the junctions (and free ends) first, then the samples
    ends = np.unique(np.concatenate([flat[first_of], flat[last_of]]))
    node_of_vertex = np.full(n, -1, dtype=np.int64)
    node_of_vertex[ends] = np.arange(len(ends))
    xy = np.vstack([pos[ends], np.column_stack([sx, sy])])
    sample_node = len(ends) + np.arange(len(which))
    first_sample = len(ends) + np.concatenate([[0], np.cumsum(count)[:-1]])
    seg_a, seg_b, seg_strand = [], [], []
    # segments: start junction -> samples -> end junction
    start_node = node_of_vertex[flat[first_of]]
    end_node = node_of_vertex[flat[last_of]]
    has = count > 0
    seg_a.append(np.where(has, start_node, start_node))
    seg_b.append(np.where(has, first_sample, end_node))
    seg_strand.append(np.arange(len(chains)))
    if len(which):
        nxt = sample_node + 1
        last_local = local == count[which]
        seg_a.append(sample_node)
        seg_b.append(np.where(last_local, end_node[which], nxt))
        seg_strand.append(which)
    a = np.concatenate(seg_a)
    b = np.concatenate(seg_b)
    strand = np.concatenate(seg_strand)

    strand_key = (
        hashing.bits(0, 2, np.minimum(vertex_key[flat[first_of]], vertex_key[flat[last_of]]),
                     np.maximum(vertex_key[flat[first_of]], vertex_key[flat[last_of]]),
                     np.minimum(vertex_key[flat[first_of + 1]], vertex_key[flat[last_of - 1]])) >> np.uint64(2)
    ).astype(np.int64)
    node_key = np.concatenate([vertex_key[ends], (hashing.bits(0, 3, strand_key[which], local) >> np.uint64(2)).astype(np.int64)])
    # the wobble: a displacement field fixed in the tissue
    amplitude, wavelengths = wobble
    if amplitude > 0:
        wx = hashing.waves(seed, stream, wavelengths)
        wy = hashing.waves(seed, stream + 1, wavelengths)
        xy = xy + amplitude * np.column_stack([hashing.noise(xy, wx), hashing.noise(xy, wy)])
    junction = np.zeros(len(xy), bool)
    junction[: len(ends)] = True
    node_strand = np.concatenate([np.full(len(ends), -1, dtype=np.int64), which])
    return BedMesh(xy, a, b, strand, junction, node_key, strand_key, np.column_stack([start_node, end_node]), chain_len, node_strand)


def length_per_area(mesh: BedMesh, box: tuple[float, float, float, float]) -> float:
    mid = 0.5 * (mesh.xy[mesh.a] + mesh.xy[mesh.b])
    length = np.linalg.norm(mesh.xy[mesh.a] - mesh.xy[mesh.b], axis=1)
    inside = (mid[:, 0] > box[0]) & (mid[:, 0] < box[2]) & (mid[:, 1] > box[1]) & (mid[:, 1] < box[3])
    return float(length[inside].sum() / ((box[2] - box[0]) * (box[3] - box[1])))
