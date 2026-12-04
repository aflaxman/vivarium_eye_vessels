"""E10b (deep bed; the first part is E10): how the layout of feeding and draining places decides the evenness of flow in a mesh.

    python e10_port_layout.py OUT_JSON

A honeycomb of 26 mm/mm2 (Voronoi edges of a jittered lattice) on 4 x 4 mm, lumen 6.5 um,
Poiseuille with in vivo viscosity. Feeding places bring equal flows, draining places are at
pressure 0. Measured on the central 2.4 mm: SD over mean of capillary speed per vessel between
junctions, and the share of capillary length below a part of the mean speed.
Reference without any network: an isotropic mesh in a uniform pressure gradient has speed in
proportion to |cos(angle)|, SD over mean 0.48, 4 % of the length below a tenth of the mean.
"""
import json
import sys

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve
from scipy.spatial import Voronoi, cKDTree

PLASMA, BASE_UM = 1.2e-3, 6.5
HALF, INNER, SPACING = 2.0, 1.2, 0.0773


def relative_viscosity(d_um, h=0.40):
    d = np.maximum(np.asarray(d_um, float), 3.0)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    tail = 1.0 / (1.0 + 1e-11 * d**12)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + tail) + tail
    shape = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * ((1.0 - h) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0) * shape) * shape


rng = np.random.default_rng(1010)
rows = np.arange(-HALF - 0.3, HALF + 0.3, SPACING * np.sqrt(3) / 2)
pts = np.vstack([np.column_stack([np.arange(-HALF - 0.3 + (i % 2) * SPACING / 2, HALF + 0.3, SPACING), np.full(len(np.arange(-HALF - 0.3 + (i % 2) * SPACING / 2, HALF + 0.3, SPACING)), yy)]) for i, yy in enumerate(rows)])
pts = pts + rng.uniform(-0.28, 0.28, pts.shape) * SPACING
vor = Voronoi(pts)
V = vor.vertices
R = np.array([r for r in vor.ridge_vertices if r[0] >= 0 and r[1] >= 0])
ok = (np.abs(V[:, 0]) <= HALF) & (np.abs(V[:, 1]) <= HALF)
R = R[ok[R[:, 0]] & ok[R[:, 1]]]
used = np.unique(R)
remap = np.full(len(V), -1)
remap[used] = np.arange(len(used))
MV, ME = V[used], remap[R]
n = len(MV)
a, b = ME[:, 0], ME[:, 1]
length = np.hypot(*(MV[a] - MV[b]).T)
tree = cKDTree(MV)
adj = sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n))
adj = (adj + adj.T).tocsr()
mid = 0.5 * (MV[a] + MV[b])
inner = (np.abs(mid[:, 0]) <= INNER) & (np.abs(mid[:, 1]) <= INNER)


def hops(sources: np.ndarray, limit: int) -> np.ndarray:
    """Number of vessels between each junction and the nearest of the sources (up to limit)."""
    d = csgraph.dijkstra(adj, unweighted=True, indices=sources, limit=limit, min_only=True)
    return d


def solve(feed: np.ndarray, drain: np.ndarray, radius: np.ndarray) -> dict:
    fixed = np.zeros(n, bool)
    fixed[drain] = True
    inflow = np.zeros(n)
    np.add.at(inflow, feed, 1.0)
    inflow[fixed] = 0.0
    g = np.pi * radius**4 / (8.0 * PLASMA * relative_viscosity(2e3 * radius) * length)
    unknown = ~fixed
    index = np.full(n, -1)
    index[unknown] = np.arange(unknown.sum())
    k = int(unknown.sum())
    diag = np.zeros(k)
    rw, cl, vl = [np.arange(k)], [np.arange(k)], []
    for i, j in ((index[a], index[b]), (index[b], index[a])):
        live = i >= 0
        np.add.at(diag, i[live], g[live])
        both = live & (j >= 0)
        rw.append(i[both]); cl.append(j[both]); vl.append(-g[both])
    mat = sparse.csr_matrix((np.concatenate([diag] + vl), (np.concatenate(rw), np.concatenate(cl))), shape=(k, k))
    p = np.zeros(n)
    p[unknown] = spsolve(mat.tocsc(), inflow[unknown])
    q = np.abs(g * (p[a] - p[b]))
    cap = inner & (2e3 * radius < 8.0)
    v = q[cap] / (np.pi * radius[cap] ** 2)
    L = length[cap]
    m = float(np.average(v, weights=L))
    return {
        "feeding_per_mm2": float(len(feed) / (2 * HALF) ** 2),
        "draining_per_mm2": float(len(drain) / (2 * HALF) ** 2),
        "capillaries": int(cap.sum()),
        "share_of_bed_length_wider_than_capillary": float(length[inner & ~cap].sum() / length[inner].sum()),
        "cv_speed_per_vessel": float(v.std() / v.mean()),
        "cv_speed_by_length": float(np.sqrt(np.average((v - m) ** 2, weights=L)) / m),
        "share_length_below_0.1_of_mean_speed": float(L[v < 0.1 * m].sum() / L.sum()),
        "share_length_below_0.25_of_mean_speed": float(L[v < 0.25 * m].sum() / L.sum()),
        "share_length_above_3_of_mean_speed": float(L[v > 3 * m].sum() / L.sum()),
    }


def lattice(pitch: float, jitter: float, kind: str):
    """Places on a jittered lattice: 'checker' alternates feeding and draining on a square lattice."""
    g = np.arange(-HALF + pitch / 2, HALF, pitch)
    X, Y = np.meshgrid(g, g)
    I, Jx = np.meshgrid(np.arange(len(g)), np.arange(len(g)))
    P = np.column_stack([X.ravel(), Y.ravel()]) + rng.uniform(-jitter, jitter, (X.size, 2)) * pitch
    par = ((I + Jx) % 2).ravel()
    return P[par == 0], P[par == 1]


def snap(P: np.ndarray) -> np.ndarray:
    return np.unique(tree.query(P)[1])



uniform = np.full(len(a), 0.5e-3 * BASE_UM)
res = {"bed_mm_per_mm2": float(length.sum() / (2 * HALF) ** 2), "runs": {}}
wadj = sparse.coo_matrix((length, (a, b)), shape=(n, n))
wadj = (wadj + wadj.T).tocsr()
edge_of = {}
for e, (i, j) in enumerate(zip(a.tolist(), b.tolist())):
    edge_of[(i, j)] = e
    edge_of[(j, i)] = e


def vortex(pitch_v: float, pitch_a: float, clear: float, reach: float, widen: bool, alt: bool = True) -> dict:
    """Collecting venules on a jittered lattice of pitch_v; feeding places on one of pitch_a, none
    within `clear` of a collecting venule. With widen: the ways to a collecting venule that gather
    several capillaries within `reach` (mm along the vessels) are venules (9.8 and 12.1 um)."""
    g = np.arange(-HALF + pitch_v / 2, HALF, pitch_v)
    X, Y = np.meshgrid(g, g)
    X[1::2] += pitch_v / 2
    S = np.column_stack([X.ravel(), Y.ravel()]) + rng.uniform(-0.15, 0.15, (X.size, 2)) * pitch_v
    sinks = snap(S)
    ga = np.arange(-HALF + pitch_a / 2, HALF, pitch_a)
    XA, YA = np.meshgrid(ga, ga)
    A = np.column_stack([XA.ravel(), YA.ravel()]) + rng.uniform(-0.2, 0.2, (XA.size, 2)) * pitch_a
    if not alt:
        A = rng.uniform(-HALF, HALF, A.shape)
    far = cKDTree(MV[sinks]).query(A)[0] >= clear
    feed = np.setdiff1d(snap(A[far]), sinks)
    radius = uniform.copy()
    if widen:
        dist, pred, _ = csgraph.dijkstra(wadj, indices=sinks, return_predecessors=True, min_only=True)
        within = np.flatnonzero((dist <= reach) & (pred >= 0))
        order = within[np.argsort(-dist[within])]
        gathered = np.ones(n)
        for v in order:  # from the outside in: how many junctions drain through each way
            gathered[pred[v]] += gathered[v]
        for v in within:
            e = edge_of[(int(v), int(pred[v]))]
            if gathered[v] >= 12:
                radius[e] = 0.5e-3 * 12.1
            elif gathered[v] >= 4:
                radius[e] = 0.5e-3 * 9.8
    out = solve(feed, sinks, radius)
    return out


for name, args in (
    ("collecting venules 4 per mm2, feeding places 25 per mm2 alternating, no venules", (0.5, 0.2, 0.14, 0.0, False)),
    ("the same, converging venules within 0.15 mm", (0.5, 0.2, 0.14, 0.15, True)),
    ("the same, converging venules within 0.22 mm", (0.5, 0.2, 0.14, 0.22, True)),
    ("the same, feeding places at random, converging venules within 0.15 mm", (0.5, 0.2, 0.14, 0.15, True, False)),
    ("collecting venules 4 per mm2, feeding places 11 per mm2 alternating, venules within 0.15 mm", (0.5, 0.3, 0.14, 0.15, True)),
    ("collecting venules 8 per mm2, feeding places 25 per mm2 alternating, venules within 0.12 mm", (0.354, 0.2, 0.12, 0.12, True)),
):
    res["runs"][name] = vortex(*args)
json.dump(res, open(sys.argv[1], "w"), indent=1)
for name, r in res["runs"].items():
    print(f"{name:95s}", {k: round(v, 3) for k, v in r.items() if k in ("feeding_per_mm2", "cv_speed_per_vessel", "share_length_below_0.1_of_mean_speed", "share_length_below_0.25_of_mean_speed", "share_length_above_3_of_mean_speed", "share_of_bed_length_wider_than_capillary")})
