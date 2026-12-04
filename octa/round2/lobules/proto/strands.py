"""A capillary bed laid as strands: long capillaries first, junctions second.

A bed lies between structures that feed it (arteriolar: twigs, the arms of a descending arteriole)
and structures that drain it (venular: twigs, larger veins, the stems of a collecting venule). For
every node of a lattice the model knows how far the nearest feeding and the nearest draining
structure are (d_feed, d_drain), measured round whatever a capillary cannot pass (a wall: the
avascular zone, the free zone of an artery) and at a price through what it avoids; a place further
along a structure can count as further away (``extra``), so that capillaries leave and join a vessel
at an angle, like the barbs of a feather.

Three kinds of bed:

``ridge``    A bed with draining structures only (the deep bed: the stems of collecting venules; its
             blood comes down from the bed above). A strand is a rib: a line of steepest descent of
             d_drain from a seed on a crest between two stems, down both sides, from stem to stem.
             Along a stem the ribs are a comb, round its end a fan: a lobule.
``weave``    (the superficial and the intermediate bed) Strands of limited length along a direction
             without a sense, kept on the lattice as the vector of twice its angle: the way of the
             blood (steepest line of phi = d_feed / (d_feed + d_drain)) where a feeding and a
             draining structure lie close together, the way to the nearest structure elsewhere, a
             direction of the bed's own that turns from place to place, and along a rim the rim.
``between``  Strands from the surface phi = 1/2 to both structures (kept; no bed of the eye uses it:
             between short structures its strands are the circles of a dipole).

Walls, rims and edges. A strand that meets a wall slides along it where ``glide`` is 1 and ends
there where it is 0 (the inner edge of a bed without a ring: such an end "leaves the bed", kind 3,
and the caller joins it to the bed above). Where ``rim`` is 1 the strands of a weave begin at the
wall and run with it (the terminal ring of a zone, the border of a free zone); along a rim a strand
ends only where another really runs, and a stretch of rim without a strand gets one whatever the
spacing of the bed.

Where strands converge the one with the higher mark ends on the other and is tied to it at an acute
angle; where they leave a gap a further strand is laid; cross-links tie neighbours at intervals.

Everything is a function of the tissue:

* distances are chamfer distances (weights 5, 7, 11: whole numbers) on a square lattice of pitch
  ``H`` at absolute coordinates, so a lattice node has the same value in every field that holds
  its surroundings;
* every random number is a hash (splitmix64) of whole-number names: the seed of the eye, a stream,
  the absolute number of a lattice node, the name of a strand (its seed node and kind) and a place
  along it. No generator with state is used;
* which seeds stay, where a strand ends and what it joins are rules that read a neighbourhood of
  bounded size and do not depend on the order in which strands are made (``Bed.absorb``, ``settle``);
* no decision of the tracer uses a transcendental function (the half angle is taken by square roots).

The module knows nothing of the retina and makes no graph nodes.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

H = 0.012  # mm: pitch of the lattice of the fields
UNIT = H / 5.0  # mm per unit of chamfer distance
_MOVES = ((0, 1, 5), (1, 0, 5), (1, 1, 7), (1, -1, 7), (1, 2, 11), (2, 1, 11), (1, -2, 11), (2, -1, 11))

PARAMS: dict[str, Any] = dict(
    step=0.008,  # mm between the points of a strand
    cap=0.60,  # mm: a place further than this from a feeding or a draining structure has no bed
    smooth=1.3,  # lattice pitches: Gaussian that takes the facets off the chamfer distances
    inertia=0.35,  # share of the last heading kept in a step
    capture=0.016,  # mm: a strand has arrived when the structure is this near
    most_steps=110,  # per direction
    seed_gap=0.75,  # seeds are thinned to this many spacings ...
    seed_rounds=4,  # ... in this many rounds
    merge=0.52,  # a strand ends where a strand that goes before it comes closer than this many spacings
    tie_reach=3.2,  # the end of such a strand is tied to a point of another strand within this many merge distances ...
    tie_onward=0.8,  # ... the nearest, counting what lies further on along its way as nearer by this share
    gap=1.05,  # a place this many spacings from every strand gets a strand of its own ...
    gap_rounds=3,  # ... in this many rounds
    # a weave (a bed whose strands run from structure to structure and from strand to strand):
    tries=10.0,  # lattice nodes that are tried as seeds in the area that one seed takes
    weave_first=1.3,  # the first seeds are thinned to this many spacings
    weave_length=(2.0, 5.0),  # a strand runs this many spacings on either side of its seed (uniform), unless it arrives before
    weave_span=0.25,  # mm: where feeding and draining structures are nearer to each other than about this, strands run from the one to the other
    weave_to=0.6,  # weight of the direction towards the nearest structure where they are not
    weave_own=0.3,  # weight of the direction of its own that a bed has from place to place
    weave_wall=3.0,  # weight of the direction along a wall, at the wall
    weave_most=0.30,  # mm: and never further than this on either side
    rim_merge=0.03,  # mm: along a rim (a wall with which strands run) a strand ends only where another strand comes this close ...
    rim_gap=0.07,  # ... and a stretch of rim further than this from every strand gets a strand of its own
    ridge_slope=0.35,  # a crest between two stems: the distance from the stems rises towards it at this rate or more on both sides
    ridge_least=0.45,  # no rib is seeded where the stems are nearer than this many spacings
    link_every=2.4,  # cross-links: one per this many spacings along a strand, before thinning
    link_gap=1.5,  # ... thinned so that no two between the same two strands are closer than this many spacings
    link_apart=0.55,  # ... and no two at all closer than this many
    link_reach=2.4,  # a cross-link is at most this many spacings long
    link_least=0.45,
    link_cone=0.75,  # cosine of the half angle about the normal of a strand in which its neighbour is looked for
)


# ------------------------------------------------------------------------------------------ hashes
_C1, _C2, _C3 = np.uint64(0x9E3779B97F4A7C15), np.uint64(0xBF58476D1CE4E5B9), np.uint64(0x94D049BB133111EB)


def _mix(z: np.ndarray) -> np.ndarray:
    """The finaliser of splitmix64."""
    with np.errstate(over="ignore"):
        z = z + _C1
        z = (z ^ (z >> np.uint64(30))) * _C2
        z = (z ^ (z >> np.uint64(27))) * _C3
        return z ^ (z >> np.uint64(31))


def seed_key(seed: int) -> np.uint64:
    """The first 64-bit word of the seed sequence of an eye (no generator is made)."""
    return np.random.SeedSequence(int(seed)).generate_state(1, np.uint64)[0]


def hash_u64(key: np.uint64, stream: int, *names: np.ndarray | int) -> np.ndarray:
    """A 64-bit hash of whole-number names of the tissue."""
    h = _mix(np.uint64(key) ^ _mix(np.uint64(stream)))
    for name in names:
        h = _mix(h ^ _mix(np.asarray(name).astype(np.int64).astype(np.uint64)))
    return h


def hash01(key: np.uint64, stream: int, *names: np.ndarray | int) -> np.ndarray:
    """A number in [0, 1) from whole-number names."""
    return (hash_u64(key, stream, *names) >> np.uint64(11)).astype(np.float64) / float(1 << 53)


# ------------------------------------------------------------------------------------------ lattice
class Waves:
    """A smooth field of unit variance at absolute positions (mm): a sum of plane waves whose lengths
    (log-uniform between the two given), directions and phases are hashes of the eye, a stream, the
    component and the number of the wave. The same interface as ``tissue.Noise`` of round 1, without a
    generator."""

    def __init__(self, key: np.uint64, stream: int, wavelengths: tuple[float, float], waves: int = 24, components: int = 1):
        number = np.arange(waves)
        low, high = np.log(wavelengths[0]), np.log(wavelengths[1])
        self.fields = []
        for component in range(components):
            length = np.exp(low + (high - low) * hash01(key, stream, component, number, 1))
            angle = 2.0 * np.pi * hash01(key, stream, component, number, 2)
            phase = 2.0 * np.pi * hash01(key, stream, component, number, 3)
            self.fields.append((2.0 * np.pi / length * np.cos(angle), 2.0 * np.pi / length * np.sin(angle), phase))
        self.norm = np.sqrt(2.0 / waves)

    def __call__(self, x: np.ndarray, y: np.ndarray, component: int = 0) -> np.ndarray:
        kx, ky, phase = self.fields[component]
        x, y = np.asarray(x, float), np.asarray(y, float)
        out = np.zeros(x.shape)
        for a, b, c in zip(kx, ky, phase):
            out += np.cos(a * x + b * y + c)
        return self.norm * out


class Lattice:
    """Square lattice at absolute coordinates: node (row, column) stands at ((i0 + column) H, (j0 + row) H)."""

    def __init__(self, box: tuple[float, float, float, float]):
        x0, y0, x1, y1 = box
        self.i0, self.j0 = int(np.floor(x0 / H)), int(np.floor(y0 / H))
        self.nx = int(np.ceil(x1 / H)) - self.i0 + 1
        self.ny = int(np.ceil(y1 / H)) - self.j0 + 1
        self.shape = (self.ny, self.nx)
        self.x = (self.i0 + np.arange(self.nx)) * H
        self.y = (self.j0 + np.arange(self.ny)) * H

    def mesh(self) -> tuple[np.ndarray, np.ndarray]:
        return np.meshgrid(self.x, self.y)

    def node(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Row and column of the nearest node (clipped to the lattice)."""
        col = np.clip(np.rint(np.asarray(x) / H).astype(np.int64) - self.i0, 0, self.nx - 1)
        row = np.clip(np.rint(np.asarray(y) / H).astype(np.int64) - self.j0, 0, self.ny - 1)
        return row, col

    def inside(self, x: np.ndarray, y: np.ndarray, pad: int = 1) -> np.ndarray:
        u, v = np.asarray(x) / H - self.i0, np.asarray(y) / H - self.j0
        return (u >= pad) & (u <= self.nx - 1 - pad) & (v >= pad) & (v <= self.ny - 1 - pad)

    def interp(self, field: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Bilinear value of a field at points."""
        u, v = np.asarray(x) / H - self.i0, np.asarray(y) / H - self.j0
        c0 = np.clip(np.floor(u).astype(np.int64), 0, self.nx - 2)
        r0 = np.clip(np.floor(v).astype(np.int64), 0, self.ny - 2)
        fu, fv = np.clip(u - c0, 0.0, 1.0), np.clip(v - r0, 0.0, 1.0)
        top = field[r0, c0] * (1.0 - fu) + field[r0, c0 + 1] * fu
        bottom = field[r0 + 1, c0] * (1.0 - fu) + field[r0 + 1, c0 + 1] * fu
        return top * (1.0 - fv) + bottom * fv


def lattice_graph(price: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Edges of the lattice for chamfer distances. ``price`` (whole numbers): 0 a wall, 1 free
    tissue, more where a capillary passes at that many times the length."""
    ny, nx = price.shape
    index = np.arange(ny * nx).reshape(ny, nx)
    rows, cols, weights = [], [], []
    for dy, dx, w in _MOVES:
        if dx >= 0:
            a = (slice(0, ny - dy), slice(0, nx - dx))
            b = (slice(dy, ny), slice(dx, nx))
        else:
            a = (slice(0, ny - dy), slice(-dx, nx))
            b = (slice(dy, ny), slice(0, nx + dx))
        pa, pb = price[a], price[b]
        ok = (pa > 0) & (pb > 0)
        rows.append(index[a][ok])
        cols.append(index[b][ok])
        weights.append((w * np.maximum(pa, pb)[ok]).astype(np.float64))
    return np.concatenate(rows), np.concatenate(cols), np.concatenate(weights)


def geodesic(price: np.ndarray, graph: tuple[np.ndarray, np.ndarray, np.ndarray], at: np.ndarray, extra: np.ndarray, cap: float) -> np.ndarray:
    """Distance (mm) of every lattice node from the nearest of the nodes ``at`` (flat indices), each
    of which counts ``extra`` mm further away than it is; infinite beyond ``cap`` and in walls."""
    n = price.size
    if len(at) == 0:
        return np.full(price.shape, np.inf)
    start = np.rint(np.asarray(extra, float) / UNIT) + 1.0  # an edge of weight 0 would be no edge
    order = np.lexsort((start, at))  # of several points at one node the nearest counts
    at, start = at[order], start[order]
    first = np.r_[True, at[1:] != at[:-1]]
    at, start = at[first], start[first]
    k = len(at)
    rows, cols, weights = graph
    matrix = coo_matrix((np.r_[weights, start], (np.r_[rows, n + np.arange(k)], np.r_[cols, at])), shape=(n + k, n + k)).tocsr()
    d = dijkstra(matrix, directed=False, indices=n + np.arange(k), min_only=True, limit=cap / UNIT + 1.0)
    return ((d[:n] - 1.0) * UNIT).reshape(price.shape)


def _smooth(d: np.ndarray, sigma: float) -> np.ndarray:
    """Gaussian mean of a field over the nodes where it is finite."""
    valid = np.isfinite(d)
    top = ndi.gaussian_filter(np.where(valid, d, 0.0), sigma, mode="constant")
    weight = ndi.gaussian_filter(valid.astype(np.float64), sigma, mode="constant")
    return np.where(valid, top / np.maximum(weight, 1e-9), np.inf)


def _gradient(f: np.ndarray, valid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Central differences where both neighbours are valid, one-sided where one is, else 0 (per pitch)."""
    out = []
    for axis in (1, 0):
        ahead = np.zeros_like(f)
        behind = np.zeros_like(f)
        has_a = np.zeros(f.shape, bool)
        has_b = np.zeros(f.shape, bool)
        lead = [slice(None), slice(None)]
        lag = [slice(None), slice(None)]
        lead[axis], lag[axis] = slice(1, None), slice(0, -1)
        lead, lag = tuple(lead), tuple(lag)
        ok = valid[lead] & valid[lag]
        diff = np.where(ok, f[lead] - f[lag], 0.0)
        ahead[lag], has_a[lag] = diff, ok  # f(next) - f(here)
        behind[lead], has_b[lead] = diff, ok  # f(here) - f(previous)
        both = has_a & has_b
        out.append(np.where(both, 0.5 * (ahead + behind), np.where(has_a, ahead, np.where(has_b, behind, 0.0))))
    return out[0], out[1]


def _unit(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    norm = np.sqrt(x * x + y * y)
    safe = np.maximum(norm, 1e-12)
    return x / safe, y / safe, norm


def _within(points: np.ndarray, radius: np.ndarray, others: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """All ordered pairs (i, j), i != j, with point j within radius[i] of point i, and their distances;
    j only among the points ``others`` (indices) if given. The points are searched in classes of
    radius, so that no point looks much further than it has to."""
    if len(points) == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0)
    others = np.arange(len(points)) if others is None else others
    everything = cKDTree(points[others])
    least = float(radius.min())
    group = np.floor(np.log(np.maximum(radius / max(least, 1e-9), 1.0)) / np.log(1.3)).astype(np.int64)
    out_i, out_j, out_d = [], [], []
    for g in np.unique(group):
        members = np.flatnonzero(group == g)
        found = cKDTree(points[members]).sparse_distance_matrix(everything, float(radius[members].max()), output_type="ndarray")
        i, j, d = members[found["i"]], others[found["j"]], found["v"]
        ok = (i != j) & (d <= radius[i])
        out_i.append(i[ok])
        out_j.append(j[ok])
        out_d.append(d[ok])
    return np.concatenate(out_i), np.concatenate(out_j), np.concatenate(out_d)


def settle(points: np.ndarray, marks: np.ndarray, radius: np.ndarray, rounds: int) -> np.ndarray:
    """Which points stay when no two that stay may be closer than the mean of their radii: in each
    round a point that is still undecided stays if it has the lowest mark among the undecided
    points within reach, and the undecided points within reach of a point that stays go; after
    ``rounds`` rounds the rest goes (the rule of ``tissue.settle``). What becomes of a point is
    fixed by the points within 2 x rounds radii of it. A point is compared only with the points
    inside its own radius and those in whose radius it lies."""
    n = len(points)
    stay = np.zeros(n, bool)
    if n == 0:
        return stay
    i, j, d = _within(points, radius)
    near = d < 0.5 * (radius[i] + radius[j])
    i, j = i[near], j[near]
    low, high = np.minimum(i, j), np.maximum(i, j)
    pair = np.unique(low * n + high)
    i, j = pair // n, pair % n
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


# ------------------------------------------------------------------------------------------ the bed
class Bed:
    """The strands of one bed of one field.

    After ``build``: ``xy`` the points of all strands that were laid (feeding end, or one draining
    end, first), ``strand`` and ``within`` the strand of each point and its place in it, ``keep``
    which points are part of the bed; per strand ``first``, ``size``, ``seed`` (the place of its
    seed in it), ``lo`` and ``hi`` (the part that is kept), ``level`` (0 laid from the half-way
    surface or the ridge, 1 and 2 laid into gaps), ``mark``; ``ends``: for the low and the high
    end of each strand what it is tied to (``end_kind`` 1: the point ``end_at`` of a structure,
    2: the point ``end_at`` of another strand, 0: nothing) and ``links``, the cross-links (pairs
    of points).
    """

    def __init__(self, key: np.uint64, stream: int, lat: Lattice, price: np.ndarray, spacing: np.ndarray, params: dict[str, Any] | None = None,
                 swirl: np.ndarray | None = None, wander: tuple[np.ndarray, np.ndarray] | None = None, glide: np.ndarray | None = None,
                 rim: np.ndarray | None = None):
        self.key, self.stream, self.lat = key, stream, lat
        self.rim = rim  # 0 or 1 on the lattice: 1 (or no field) where the strands of a weave run with a wall and begin at it: the ring of a zone
        self.glide = glide  # 0 or 1 on the lattice: 1 (or no field) where a strand that meets a wall runs along it, 0 where it ends there
        self.price, self.spacing = price, spacing
        self.swirl = swirl  # radians on the lattice: the way of the blood is turned by this angle from the steepest line
        self.wander = wander  # two smooth fields on the lattice: a direction of their own for the strands of a weave
        self.p = dict(PARAMS, **(params or {}))
        self.xy = np.zeros((0, 2))
        self.strand = np.zeros(0, np.int64)
        self.within = np.zeros(0, np.int64)
        self.keep = np.zeros(0, bool)
        for name in ("first", "size", "seed", "lo", "hi", "level"):
            setattr(self, name, np.zeros(0, np.int64))
        self.mark = np.zeros(0)
        self.end_kind = np.zeros((0, 2), np.int64)
        self.end_at = np.zeros((0, 2), np.int64)
        self.links = np.zeros((0, 2), np.int64)
        self.name = np.zeros((0, 3), np.int64)  # whole-number name of the seed of each strand: lattice node and kind
        # end_kind of the two ends of a strand: 0 nothing, 1 at a structure, 2 tied to another strand, 3 leaves the bed at an edge

    # -------------------------------------------------------------------------------------- fields
    def structures(self, drain_xy: np.ndarray, drain_extra: np.ndarray | None = None, feed_xy: np.ndarray | None = None, feed_extra: np.ndarray | None = None,
                   mode: str | None = None, also_xy: np.ndarray | None = None) -> None:
        """Distances to the structures, the direction of the strands at every node, the walls.
        ``also_xy``: places at which a strand of a weave that comes by ends as it does at a structure,
        but which do not shape the directions of the bed."""
        lat, price, p = self.lat, self.price, self.p
        self.mode = mode or ("ridge" if feed_xy is None else "between")
        graph = lattice_graph(price)
        self.struct_xy = {"drain": drain_xy, "feed": feed_xy if feed_xy is not None else np.zeros((0, 2))}
        also_xy = np.zeros((0, 2)) if also_xy is None else also_xy
        self.struct_xy["any"] = np.vstack([self.struct_xy["drain"], self.struct_xy["feed"], also_xy])
        self.tree = {name: (cKDTree(xy) if len(xy) else None) for name, xy in self.struct_xy.items()}
        dist, near, raws = {}, {}, {}
        big = 10.0 * p["cap"]
        for name, xy, extra in (("drain", drain_xy, drain_extra), ("feed", self.struct_xy["feed"], feed_extra)):
            if len(xy) == 0:
                dist[name] = np.full(lat.shape, np.inf)
                raws[name] = np.full(lat.shape, np.inf)
                near[name] = np.full(lat.shape, big)
                continue
            extra = np.zeros(len(xy)) if extra is None else np.asarray(extra, float)
            row, col = lat.node(xy[:, 0], xy[:, 1])
            ok = (price[row, col] > 0) & lat.inside(xy[:, 0], xy[:, 1], 0)
            raw = geodesic(price, graph, (row * lat.nx + col)[ok], extra[ok], p["cap"])
            away = np.ones(lat.shape, bool)
            away[row[ok], col[ok]] = False
            near[name] = ndi.distance_transform_edt(away) * H if ok.any() else np.full(lat.shape, big)
            raws[name] = np.where(price > 0, raw, np.inf)
            dist[name] = _smooth(raws[name], p["smooth"])
        self.d_drain, self.d_feed = near["drain"], near["feed"]  # plain distance to the structure: for the test of arrival
        self.d_any = np.minimum(self.d_drain, self.d_feed)
        if len(also_xy):
            row, col = lat.node(also_xy[:, 0], also_xy[:, 1])
            ok = (price[row, col] > 0) & lat.inside(also_xy[:, 0], also_xy[:, 1], 0)
            away = np.ones(lat.shape, bool)
            away[row[ok], col[ok]] = False
            if ok.any():
                self.d_any = np.minimum(self.d_any, ndi.distance_transform_edt(away) * H)
        both = np.isfinite(dist["feed"]) & np.isfinite(dist["drain"]) & (price > 0)
        total = np.where(both, dist["feed"] + dist["drain"], 1.0)
        phi = np.where(both, dist["feed"] / np.maximum(total, 1e-9), 0.5)  # rises along the way of the blood
        self.wall = ndi.distance_transform_edt(price > 0)  # pitches to the nearest wall node
        self.wx, self.wy = _gradient(np.minimum(self.wall, 6.0), np.ones(price.shape, bool))

        def turned(gx: np.ndarray, gy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            if self.swirl is None:  # lines that are turned by less than a right angle from the steepest ones still arrive
                return gx, gy
            c, s_ = np.cos(self.swirl), np.sin(self.swirl)
            return gx * c - gy * s_, gx * s_ + gy * c

        if self.mode == "between":
            self.valid = both
            self.height = phi
            self.gx, self.gy = turned(*_gradient(self.height, self.valid))
        elif self.mode == "ridge":
            self.valid = np.isfinite(dist["drain"]) & (price > 0)
            self.height = np.where(self.valid, -dist["drain"] / H, 0.0)  # rises towards the stems
            self.gx, self.gy = turned(*_gradient(self.height, self.valid))
        else:  # a weave: the direction of the strands is a line without a sense, kept as the vector of twice its angle
            nearest = _smooth(np.minimum(raws["feed"], raws["drain"]), p["smooth"])
            self.valid = np.isfinite(nearest) & (price > 0)
            self.height = phi
            px_, py_ = turned(*_gradient(phi, both))
            ux, uy, steep = _unit(px_, py_)
            w_way = np.clip(steep / H * p["weave_span"], 0.0, 1.0)  # where feeding and draining structures lie close together: along the way of the blood
            ax_, ay_ = turned(*_gradient(np.where(self.valid, -nearest / H, 0.0), self.valid))
            vx, vy, _ = _unit(ax_, ay_)
            w_to = p["weave_to"] * (1.0 - w_way)  # elsewhere: towards the nearest structure
            twice_x = w_way * (ux * ux - uy * uy) + w_to * (vx * vx - vy * vy)
            twice_y = w_way * 2.0 * ux * uy + w_to * 2.0 * vx * vy
            if self.wander is not None:  # and a direction of its own, which turns from place to place
                rx, ry, _ = _unit(self.wander[0], self.wander[1])
                twice_x, twice_y = twice_x + p["weave_own"] * rx, twice_y + p["weave_own"] * ry
            nx_, ny_, wn = _unit(self.wx, self.wy)  # along a wall strands run with it: they make the ring of a zone
            w_wall = p["weave_wall"] * np.clip((5.5 - self.wall) / 2.0, 0.0, 1.0) * (wn > 1e-9)
            if self.rim is not None:
                w_wall = w_wall * (self.rim > 0.5)
            twice_x, twice_y = twice_x + w_wall * (ny_ * ny_ - nx_ * nx_), twice_y - w_wall * 2.0 * nx_ * ny_
            self.twice_x, self.twice_y = twice_x, twice_y
            self.gx, self.gy = _gradient(phi, both)

    # -------------------------------------------------------------------------------------- tracing
    def trace(self, start: np.ndarray, head0: np.ndarray, sense: float | None, target: np.ndarray, limit: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Lines from the start points. The first step goes along ``head0``; every later step along
        the gradient of the height, up it (``sense`` +1) or down it (-1), or (``sense`` None) in
        the sense of the last step, so that a line that climbs to a ridge goes down the other
        side; in a weave along the direction kept on the lattice, in the sense of the last step.
        Lines slide along walls. Returns the points (steps + 1, n, 2), the number of steps of each
        line and whether it arrived (``target`` below the capture distance). A line also ends
        after ``limit`` steps."""
        lat, p = self.lat, self.p
        n = len(start)
        step, most, keep = p["step"], int(p["most_steps"]), p["inertia"]
        through = sense is None
        arrived = np.zeros(n, bool)
        count = np.zeros(n, np.int64)
        path = np.empty((most + 1, n, 2))
        path[0] = start
        live = np.arange(n)  # the lines that are still under way
        pos, head = start.copy(), head0.copy()
        used = 0
        for k in range(1, most + 1):
            if len(live) == 0:
                break
            x, y = pos[:, 0], pos[:, 1]
            if self.mode == "weave":  # the line whose angle is half that of the vector kept on the lattice (no trigonometry)
                cx_, cy_, norm = _unit(lat.interp(self.twice_x, x, y), lat.interp(self.twice_y, x, y))
                gx = np.sqrt(np.maximum(0.5 * (1.0 + cx_), 0.0))
                gy = np.where(cy_ >= 0.0, 1.0, -1.0) * np.sqrt(np.maximum(0.5 * (1.0 - cx_), 0.0))
                gx, gy = np.where(norm > 1e-9, gx, 0.0), np.where(norm > 1e-9, gy, 0.0)
            else:
                gx, gy = lat.interp(self.gx, x, y), lat.interp(self.gy, x, y)
            turn_sense = np.where(gx * head[:, 0] + gy * head[:, 1] >= 0.0, 1.0, -1.0) if through else float(sense)
            ux, uy, norm = _unit(turn_sense * gx, turn_sense * gy)
            flat = norm < 1e-9
            dx, dy = np.where(flat, head[:, 0], ux), np.where(flat, head[:, 1], uy)
            dx, dy = (1.0 - keep) * dx + keep * head[:, 0], (1.0 - keep) * dy + keep * head[:, 1]
            if k == 1:
                dx, dy = head[:, 0], head[:, 1]
            # along a wall the part of the step that points into it is taken out
            w = lat.interp(self.wall, x, y)
            nx_, ny_, wn = _unit(lat.interp(self.wx, x, y), lat.interp(self.wy, x, y))
            into = np.minimum(0.0, dx * nx_ + dy * ny_) * np.clip((3.2 - w) / 1.6, 0.0, 1.0) * (wn > 1e-9)
            if self.glide is not None:
                row, col = lat.node(x, y)
                into = into * (self.glide[row, col] > 0.5)
            dx, dy = dx - into * nx_, dy - into * ny_
            ux, uy, norm = _unit(dx, dy)
            blocked = norm < 0.05  # straight into the wall: turn along it, the way the line was heading
            tx, ty = -ny_, nx_
            turn = np.where(tx * head[:, 0] + ty * head[:, 1] >= 0.0, 1.0, -1.0)
            dx, dy = np.where(blocked, turn * tx, ux), np.where(blocked, turn * ty, uy)
            new = np.column_stack([x + step * dx, y + step * dy])
            row, col = lat.node(new[:, 0], new[:, 1])
            ok = self.valid[row, col] & lat.inside(new[:, 0], new[:, 1], 2)
            live, new, dx, dy = live[ok], new[ok], dx[ok], dy[ok]
            count[live] = k
            path[k:, live] = new[None, :, :]
            used = k
            hit = lat.interp(target, new[:, 0], new[:, 1]) < p["capture"]
            arrived[live[hit]] = True
            go = ~hit
            if limit is not None:
                go &= k < limit[live]
            live, pos, head = live[go], new[go], np.column_stack([dx[go], dy[go]])
        return path[: used + 1], count, arrived

    # -------------------------------------------------------------------------------------- seeds
    def _thin(self, points: np.ndarray, marks: np.ndarray) -> np.ndarray:
        if len(points) == 0:
            return np.zeros(0, bool)
        radius = self.p["seed_gap"] * self.lat.interp(self.spacing, points[:, 0], points[:, 1])
        return settle(points, marks, radius, int(self.p["seed_rounds"]))

    def half_way_seeds(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Where the surface phi = 1/2 cuts an edge of the lattice between two free nodes."""
        lat = self.lat
        height, valid, plain = self.height, self.valid, self.price == 1
        at_wall = self.wall < 2.5
        points, marks, names = [], [], []
        for axis in (1, 0):
            lead = [slice(None), slice(None)]
            lag = [slice(None), slice(None)]
            lead[axis], lag[axis] = slice(1, None), slice(0, -1)
            lead, lag = tuple(lead), tuple(lag)
            a, b = height[lag] - 0.5, height[lead] - 0.5
            cut = valid[lag] & valid[lead] & plain[lag] & plain[lead] & (((a < 0) & (b >= 0)) | ((a >= 0) & (b < 0)))
            row, col = np.nonzero(cut)
            t = a[row, col] / (a[row, col] - b[row, col])
            x = (lat.i0 + col + (t if axis == 1 else 0.0)) * H
            y = (lat.j0 + row + (t if axis == 0 else 0.0)) * H
            mark = hash01(self.key, self.stream, lat.i0 + col, lat.j0 + row, axis)
            wall = at_wall[lag][row, col] | at_wall[lead][row, col]
            points.append(np.column_stack([x, y]))
            marks.append(np.where(wall, 0.25 * mark, 0.25 + 0.75 * mark))  # a seed at a wall goes first: the innermost strand of a zone
            names.append(np.column_stack([lat.i0 + col, lat.j0 + row, np.full(len(row), axis)]))
        return np.vstack(points), np.concatenate(marks), np.vstack(names)

    def ridge_seeds(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Where an edge of the lattice crosses a crest of the distance from the stems: the distance
        rises towards the edge from both sides. Returns the points, their marks, the unit vectors
        down the two sides and the names of the edges."""
        lat, p = self.lat, self.p
        far = np.where(self.valid, -self.height * H, 0.0)  # mm from the stems, as the strands see it
        plain = self.valid & (self.price == 1)
        least = 2.0 * H * p["ridge_slope"]
        points, marks, towards_a, towards_b, names = [], [], [], [], []
        for axis in (1, 0):
            count = lat.shape[axis]

            def at(shift: int, field: np.ndarray = far) -> np.ndarray:
                index = [slice(None), slice(None)]
                index[axis] = slice(2 + shift, count - 3 + shift)
                return field[tuple(index)]

            ok = at(-2, plain) & at(-1, plain) & at(0, plain) & at(1, plain) & at(2, plain) & at(3, plain)
            slope_here, slope_next = at(1) - at(-1), at(2) - at(0)
            crest = ok & (slope_here > 0.0) & (slope_next <= 0.0) & (at(0) - at(-2) > least) & (at(1) - at(3) > least)
            row, col = np.nonzero(crest)
            if axis == 1:
                col = col + 2
            else:
                row = row + 2
            step = (0, 1) if axis == 1 else (1, 0)
            t = slope_here[crest] / (slope_here[crest] - slope_next[crest])
            x = (lat.i0 + col + t * step[1]) * H
            y = (lat.j0 + row + t * step[0]) * H
            ra, ca = row - step[0], col - step[1]
            rb, cb = row + 2 * step[0], col + 2 * step[1]
            ux, uy, na = _unit(self.gx[ra, ca], self.gy[ra, ca])
            vx, vy, nb = _unit(self.gx[rb, cb], self.gy[rb, cb])
            along_a = ux * step[1] + uy * step[0]
            along_b = vx * step[1] + vy * step[0]
            gap = lat.interp(self.spacing, x, y)
            good = (along_a < 0.0) & (along_b > 0.0) & (far[row, col] > p["ridge_least"] * gap) & (na > 0) & (nb > 0)
            points.append(np.column_stack([x, y])[good])
            marks.append(hash01(self.key, self.stream, lat.i0 + col[good], lat.j0 + row[good], axis))
            towards_a.append(np.column_stack([ux, uy])[good])
            towards_b.append(np.column_stack([vx, vy])[good])
            names.append(np.column_stack([lat.i0 + col[good], lat.j0 + row[good], np.full(int(good.sum()), axis)]))
        return np.vstack(points), np.concatenate(marks), np.vstack(towards_a), np.vstack(towards_b), np.vstack(names)

    def gap_seeds(self, round_: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Lattice nodes in a gap: further from every strand and structure than ``gap`` spacings."""
        lat, p = self.lat, self.p
        covered = np.zeros(lat.shape, bool)
        for xy in (self.xy[self.keep], self.struct_xy["any"]):
            if len(xy):
                row, col = lat.node(xy[:, 0], xy[:, 1])
                covered[row, col] = True
        away = ndi.distance_transform_edt(~covered) * H
        mark = hash01(self.key, self.stream + 1, lat.i0 + np.arange(lat.nx)[None, :], lat.j0 + np.arange(lat.ny)[:, None], round_)
        share = self._share(p["seed_gap"])
        least = p["gap"] * self.spacing
        free = self.wall > 2.5
        if self.mode == "weave":  # at a rim a stretch without a strand is a gap whatever the spacing of the bed
            at_rim = (self.wall >= 1.0) & (self.wall <= 2.5) & (True if self.rim is None else (self.rim > 0.5))
            least = np.where(at_rim, np.minimum(least, p["rim_gap"]), least)
            share = np.where(at_rim, 1.0, share)
            free = free | at_rim
        row, col = np.nonzero(self.valid & (self.price == 1) & (away > least) & free & (mark < share))
        names = np.column_stack([lat.i0 + col, lat.j0 + row, np.full(len(row), 4 + round_)])
        return np.column_stack([(lat.i0 + col) * H, (lat.j0 + row) * H]), mark[row, col] / share[row, col], names

    # -------------------------------------------------------------------------------------- laying
    def _whole(self, seeds: np.ndarray, marks: np.ndarray, names: np.ndarray, head_a: np.ndarray, head_b: np.ndarray, senses: tuple[float | None, float | None]):
        """Whole lines through the seeds: side a (to the feeding structure, or to one stem) reversed, the seed, side b.
        In a weave a line also ends when it is as long as a hash of its seed says, on either side."""
        if self.mode == "weave":
            lo, hi = self.p["weave_length"]
            gap = self.lat.interp(self.spacing, seeds[:, 0], seeds[:, 1])
            limit = []
            for side in (0, 1):
                u = hash01(self.key, self.stream + 5, names[:, 0], names[:, 1], names[:, 2], side)
                limit.append(np.maximum(3, np.rint(np.minimum((lo + (hi - lo) * u) * gap, self.p["weave_most"]) / self.p["step"]).astype(np.int64)))
            back, nb, _ = self.trace(seeds, head_a, None, self.d_any, limit[0])
            fwd, nf, _ = self.trace(seeds, head_b, None, self.d_any, limit[1])
            pick = np.flatnonzero(nb + nf >= 4)
        else:
            target_a = self.d_feed if self.mode == "between" else self.d_drain
            back, nb, ok_b = self.trace(seeds, head_a, senses[0], target_a)
            fwd, nf, ok_f = self.trace(seeds, head_b, senses[1], self.d_drain)
            if self.glide is None or len(seeds) == 0:
                pick = np.flatnonzero(ok_b & ok_f)
            else:  # a line may also end at an edge of the bed at which strands end (it leaves the bed there), if its other side arrives
                every = np.arange(len(seeds))
                edge = []
                for path, n_ in ((back, nb), (fwd, nf)):
                    last = path[np.minimum(n_, len(path) - 1), every]
                    row, col = self.lat.node(last[:, 0], last[:, 1])
                    edge.append(self.glide[row, col] < 0.5)
                pick = np.flatnonzero((ok_b | edge[0]) & (ok_f | edge[1]) & (ok_b | ok_f) & (nb + nf >= 4))
        lines = [np.vstack([back[nb[k] : 0 : -1, k], fwd[: nf[k] + 1, k]]) for k in pick]
        return lines, nb[pick], marks[pick], names[pick]

    def _heads(self, seeds: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Unit vectors down and up the height at the seeds (in a weave: the two senses of the direction there)."""
        if self.mode == "weave":
            cx_, cy_, _ = _unit(self.lat.interp(self.twice_x, seeds[:, 0], seeds[:, 1]), self.lat.interp(self.twice_y, seeds[:, 0], seeds[:, 1]))
            ux = np.sqrt(np.maximum(0.5 * (1.0 + cx_), 0.0))
            uy = np.where(cy_ >= 0.0, 1.0, -1.0) * np.sqrt(np.maximum(0.5 * (1.0 - cx_), 0.0))
        else:
            gx, gy = self.lat.interp(self.gx, seeds[:, 0], seeds[:, 1]), self.lat.interp(self.gy, seeds[:, 0], seeds[:, 1])
            ux, uy, _ = _unit(gx, gy)
        up = np.column_stack([ux, uy])
        return -up, up

    def _share(self, gap_in_spacings: float) -> np.ndarray:
        """Share of the lattice nodes that are tried as seeds: about ``tries`` in the area that one seed takes."""
        area = np.pi * (gap_in_spacings * self.spacing) ** 2
        return np.minimum(1.0, self.p["tries"] * H * H / area)

    def weave_seeds(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """A share of the free lattice nodes, by a hash; a node at a wall goes first (the strands along a zone are its ring)."""
        lat = self.lat
        mark = hash01(self.key, self.stream, lat.i0 + np.arange(lat.nx)[None, :], lat.j0 + np.arange(lat.ny)[:, None], 3)
        share = self._share(self.p["weave_first"])
        rim = (self.wall < 2.5) if self.rim is None else ((self.wall < 2.5) & (self.rim > 0.5))
        row, col = np.nonzero(self.valid & (self.price == 1) & ((mark < share) | rim))
        mark = mark[row, col] / share[row, col]
        at_wall = rim[row, col]
        marks = np.where(at_wall, 0.25 * hash01(self.key, self.stream + 6, lat.i0 + col, lat.j0 + row), 0.25 + 0.75 * np.minimum(mark, 1.0))
        names = np.column_stack([lat.i0 + col, lat.j0 + row, np.full(len(row), 3)])
        return np.column_stack([(lat.i0 + col) * H, (lat.j0 + row) * H]), marks, names

    def absorb(self, lines: list[np.ndarray], seed: np.ndarray, marks: np.ndarray, names: np.ndarray, level: int) -> None:
        """Take new strands into the bed.

        A new strand is not laid when its seed lies within the merge distance of a strand already
        in the bed or of the whole line of a new strand with a lower mark. A strand that is laid
        ends, on either side of its seed, at the first point that lies within the merge distance
        of a strand already in the bed or of the whole line of a laid new strand with a lower mark;
        the end is tied to the nearest point that is kept of another strand. An end that reaches
        its structure is tied to the nearest point of the structure. Nothing here depends on the
        order of the strands or on what lies further away than a strand is long.
        """
        if not lines:
            return
        p, lat = self.p, self.lat
        size = np.array([len(line) for line in lines], np.int64)
        pts = np.vstack(lines)
        count = len(lines)
        owner = np.repeat(np.arange(count), size)
        start = np.cumsum(size) - size
        within = np.arange(len(pts)) - start[owner]
        reach = p["merge"] * lat.interp(self.spacing, pts[:, 0], pts[:, 1])
        most = float(reach.max())
        tie = reach
        if self.mode == "weave":  # along a rim a strand ends only where another one really runs: the ring is whole where the bed is thin
            row, col = lat.node(pts[:, 0], pts[:, 1])
            at_rim = (lat.interp(self.wall, pts[:, 0], pts[:, 1]) < 3.5) & (True if self.rim is None else (self.rim[row, col] > 0.5))
            reach = np.where(at_rim, np.minimum(reach, p["rim_merge"]), reach)
        hit_old = np.zeros(len(pts), bool)
        if self.keep.any():
            hit_old = cKDTree(self.xy[self.keep]).query(pts, distance_upper_bound=most)[0] < reach
        # a: the point that may be hit; b: by this point (every second point of a line stands for the line)
        a, b, d = _within(pts, reach, np.flatnonzero((within - seed[owner]) % 2 == 0))
        ok = (owner[a] != owner[b]) & (marks[owner[b]] < marks[owner[a]]) & (d < reach[a])
        a, b = a[ok], b[ok]
        seed_point = start + seed
        hit_any = np.zeros(len(pts), bool)
        hit_any[a] = True
        laid = ~hit_any[seed_point] & ~hit_old[seed_point]
        hit = hit_old.copy()
        hit[a[laid[owner[b]]]] = True
        # the part of each laid strand that is kept: from the last hit below its seed to the first above it
        below = np.where(hit & (within < seed[owner]), within, -1)
        above = np.where(hit & (within > seed[owner]), within, np.iinfo(np.int64).max)
        lo = np.maximum.reduceat(below, start) + 1
        hi = np.minimum(np.minimum.reduceat(above, start), size) - 1
        keep = laid[owner] & (within >= lo[owner]) & (within <= hi[owner])
        # ---- into the arrays of the bed
        base_point, base_strand = len(self.xy), len(self.first)
        self.xy = np.vstack([self.xy, pts])
        self.strand = np.r_[self.strand, base_strand + owner]
        self.within = np.r_[self.within, within]
        self.keep = np.r_[self.keep, keep]
        self.first = np.r_[self.first, base_point + start]
        self.size = np.r_[self.size, size]
        self.seed = np.r_[self.seed, seed]
        self.lo = np.r_[self.lo, np.where(laid, lo, 0)]
        self.hi = np.r_[self.hi, np.where(laid, hi, -1)]
        self.level = np.r_[self.level, np.full(count, level, np.int64)]
        self.mark = np.r_[self.mark, marks]
        self.name = np.vstack([self.name, names])
        kind = np.zeros((count, 2), np.int64)
        at = np.full((count, 2), -1, np.int64)
        # ---- ends that reach their structure
        first_name = {"between": "feed", "ridge": "drain", "weave": "any"}[self.mode]
        for side, name in ((0, first_name), (1, "any" if self.mode == "weave" else "drain")):
            whole = laid & ((lo == 0) if side == 0 else (hi == size - 1))
            ends = pts[start + (0 if side == 0 else size - 1)]
            dist, index = self.tree[name].query(ends)
            good = whole & (dist <= 3.0 * p["capture"])
            kind[good, side], at[good, side] = 1, index[good]
        # ---- ends that leave the bed: the line itself ended (it was not cut) at an edge at which strands end
        if self.glide is not None:
            for side in (0, 1):
                natural = laid & ((lo == 0) if side == 0 else (hi == size - 1)) & (kind[:, side] == 0)
                ends = pts[start + (0 if side == 0 else size - 1)]
                row, col = lat.node(ends[:, 0], ends[:, 1])
                kind[natural & (self.glide[row, col] < 0.5), side] = 3
        # ---- ends that are tied to another strand: the nearest kept point that is not their own
        kept_ids = np.flatnonzero(self.keep)
        if len(kept_ids):
            kept_tree = cKDTree(self.xy[kept_ids])
            for side in (0, 1):
                cut = np.flatnonzero(laid & (kind[:, side] == 0))
                if len(cut) == 0:
                    continue
                end_local = start[cut] + (lo[cut] if side == 0 else hi[cut])
                ends = pts[end_local]
                before = pts[np.clip(end_local + (1 if side == 0 else -1), start[cut], start[cut] + size[cut] - 1)]
                hx, hy, _ = _unit(ends[:, 0] - before[:, 0], ends[:, 1] - before[:, 1])  # the way the strand was going
                dist, index = kept_tree.query(ends, k=min(32, len(kept_ids)), distance_upper_bound=p["tie_reach"] * most)
                dist, index = dist.reshape(len(cut), -1), np.minimum(index.reshape(len(cut), -1), len(kept_ids) - 1)
                hit_strand, hit_within = self.strand[kept_ids[index]], self.within[kept_ids[index]]
                # not its own points, and not the last point of another strand (two ends are not tied tip to tip)
                other = np.isfinite(dist) & (hit_strand != (base_strand + cut)[:, None]) & (dist <= p["tie_reach"] * tie[end_local][:, None])
                inner = other & (hit_within > self.lo[hit_strand]) & (hit_within < self.hi[hit_strand])
                use = np.where(inner.any(axis=1)[:, None], inner, other)
                # the point that lies nearest and furthest on: the two vessels meet at an acute angle
                delta = self.xy[kept_ids[index]] - ends[:, None, :]
                onward = delta[:, :, 0] * hx[:, None] + delta[:, :, 1] * hy[:, None]
                score = np.where(use, np.where(np.isfinite(dist), dist, 0.0) - p["tie_onward"] * onward, np.inf)
                choice = np.argmin(score, axis=1)
                found = use[np.arange(len(cut)), choice]
                target = kept_ids[index[np.arange(len(cut)), choice]]
                kind[cut[found], side], at[cut[found], side] = 2, target[found]
        self.end_kind = np.vstack([self.end_kind, kind])
        self.end_at = np.vstack([self.end_at, at])

    def build(self, drain_xy: np.ndarray, drain_extra: np.ndarray | None = None, feed_xy: np.ndarray | None = None, feed_extra: np.ndarray | None = None,
              mode: str | None = None, also_xy: np.ndarray | None = None) -> "Bed":
        """Lay the bed: strands from the half-way surface, the ridges or (a weave) from everywhere;
        strands into the gaps; cross-links."""
        self.structures(drain_xy, drain_extra, feed_xy, feed_extra, mode, also_xy)
        if self.tree["drain"] is None or (self.mode == "between" and self.tree["feed"] is None):
            return self
        if self.mode == "between":
            cand, marks, names = self.half_way_seeds()
            stay = self._thin(cand, marks)
            seeds, marks, names = cand[stay], marks[stay], names[stay]
            head_a, head_b = self._heads(seeds)
            senses = (-1.0, 1.0)
        elif self.mode == "ridge":
            cand, marks, to_a, to_b, names = self.ridge_seeds()
            stay = self._thin(cand, marks)
            seeds, marks, names = cand[stay], marks[stay], names[stay]
            ux, uy, _ = _unit(to_a[stay][:, 0] - to_b[stay][:, 0], to_a[stay][:, 1] - to_b[stay][:, 1])
            head_a = np.column_stack([ux, uy])  # the rib passes straight through its seed
            head_b = -head_a
            senses = (1.0, 1.0)  # both sides go up the height: down to a stem
        else:
            cand, marks, names = self.weave_seeds()
            radius = self.p["weave_first"] * self.lat.interp(self.spacing, cand[:, 0], cand[:, 1])
            stay = settle(cand, marks, radius, int(self.p["seed_rounds"]))
            seeds, marks, names = cand[stay], marks[stay], names[stay]
            head_a, head_b = self._heads(seeds)
            senses = (None, None)
        self.absorb(*self._whole(seeds, marks, names, head_a, head_b, senses), 0)
        for round_ in range(int(self.p["gap_rounds"])):
            cand, marks, names = self.gap_seeds(round_)
            stay = self._thin(cand, marks)
            seeds, marks, names = cand[stay], marks[stay], names[stay]
            if len(seeds) == 0:
                break
            head_a, head_b = self._heads(seeds)
            senses = (-1.0, 1.0) if self.mode == "between" else (None, None)
            self.absorb(*self._whole(seeds, marks, names, head_a, head_b, senses), 1 + round_)
        self.cross_links()
        return self

    # -------------------------------------------------------------------------------------- cross-links
    def cross_links(self) -> None:
        """Short vessels between neighbouring strands: from a point of a strand to the nearest point
        of another strand in a cone about its normal, on a side fixed by a hash; thinned so that
        no two lie closer than ``link_gap`` spacings."""
        p, lat = self.p, self.lat
        kept = np.flatnonzero(self.keep)
        if len(kept) < 4:
            return
        strand, within = self.strand[kept], self.within[kept]
        lo, hi = self.lo[strand], self.hi[strand]
        gap = lat.interp(self.spacing, self.xy[kept, 0], self.xy[kept, 1])
        every = np.maximum(3, np.rint(p["link_every"] * gap / p["step"]).astype(np.int64))
        name = self.name[strand]
        offset = (hash_u64(self.key, self.stream + 2, name[:, 0], name[:, 1], name[:, 2]) % np.uint64(1 << 20)).astype(np.int64) % every
        along = within - self.seed[strand]
        pick = np.flatnonzero((within >= lo + 3) & (within <= hi - 3) & ((along + offset) % every == 0))
        if len(pick) == 0:
            return
        ids = kept[pick]
        tx, ty, _ = _unit(self.xy[ids + 1, 0] - self.xy[ids - 1, 0], self.xy[ids + 1, 1] - self.xy[ids - 1, 1])
        side = np.where(hash01(self.key, self.stream + 3, name[pick, 0], name[pick, 1], name[pick, 2], along[pick]) < 0.5, 1.0, -1.0)
        nx_, ny_ = -ty * side, tx * side
        tree = cKDTree(self.xy[kept])
        near = tree.query_ball_point(self.xy[ids], p["link_reach"] * gap[pick])
        a_list, b_list = [], []
        for row, found in enumerate(near):
            found = np.asarray(found, np.int64)
            other = found[(strand[found] != strand[pick[row]]) & (within[found] >= lo[found] + 2) & (within[found] <= hi[found] - 2)]
            if len(other) == 0:
                continue
            delta = self.xy[kept[other]] - self.xy[ids[row]]
            dist = np.sqrt((delta**2).sum(axis=1))
            ok = (delta[:, 0] * nx_[row] + delta[:, 1] * ny_[row] > p["link_cone"] * dist) & (dist > p["link_least"] * gap[pick[row]])
            if ok.any():
                best = other[ok][np.lexsort((kept[other][ok], dist[ok]))[0]]
                a_list.append(ids[row])
                b_list.append(kept[best])
        if not a_list:
            return
        a, b = np.array(a_list, np.int64), np.array(b_list, np.int64)
        mid = 0.5 * (self.xy[a] + self.xy[b])
        row, col = lat.node(mid[:, 0], mid[:, 1])
        fine = self.price[row, col] == 1
        a, b, mid = a[fine], b[fine], mid[fine]
        na, nb = self.name[self.strand[a]], self.name[self.strand[b]]
        marks = hash01(self.key, self.stream + 4, na[:, 0], na[:, 1], na[:, 2], self.within[a] - self.seed[self.strand[a]], nb[:, 0], nb[:, 1], nb[:, 2])
        # thinned twice: no two cross-links of any strands closer than ``link_apart`` spacings (no vessel runs straight on across a
        # strand), and no two between the same two strands closer than ``link_gap`` spacings
        gap_mid = lat.interp(self.spacing, mid[:, 0], mid[:, 1])
        stay = np.flatnonzero(settle(mid, marks, p["link_apart"] * gap_mid, 4))
        a, b, mid, marks, gap_mid = a[stay], b[stay], mid[stay], marks[stay], gap_mid[stay]
        pair = np.sort(np.column_stack([self.strand[a], self.strand[b]]), axis=1)
        _, which = np.unique(pair, axis=0, return_inverse=True)
        # the cross-links of every two strands in a place of their own: moved by more than the lattice is wide
        apart = mid + np.column_stack([(lat.nx * H + 1.0) * which.ravel(), np.zeros(len(mid))])
        stay = settle(apart, marks, p["link_gap"] * gap_mid, 4)
        self.links = np.column_stack([a[stay], b[stay]])
