"""E10: how the layout of feeding and draining places decides the evenness of flow in a mesh.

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
# reference: uniform gradient along x in the same mesh (every junction held at pressure -x)
gx = np.abs(MV[a][:, 0] - MV[b][:, 0]) / length
res["runs"]["uniform gradient (no places; speed = |cos|)"] = {
    "cv_speed_per_vessel": float(gx[inner].std() / gx[inner].mean()),
    "share_length_below_0.1_of_mean_speed": float(length[inner][gx[inner] < 0.1 * np.average(gx[inner], weights=length[inner])].sum() / length[inner].sum()),
    "share_length_below_0.25_of_mean_speed": float(length[inner][gx[inner] < 0.25 * np.average(gx[inner], weights=length[inner])].sum() / length[inner].sum()),
}
area = (2 * HALF) ** 2
# 1. places at random, as many as the prototypes have
fa = snap(rng.uniform(-HALF, HALF, (int(16 * area), 2)))
fv = snap(rng.uniform(-HALF, HALF, (int(11 * area), 2)))
fv = np.setdiff1d(fv, fa)
res["runs"]["random places, 16 + 11 per mm2"] = solve(fa, fv, uniform)
for pitch in (0.25, 0.18, 0.125):
    A, Vn = lattice(pitch, 0.2, "checker")
    fa, fv = snap(A), np.setdiff1d(snap(Vn), snap(A))
    name = f"alternating places, pitch {pitch} mm ({0.5 / pitch**2:.0f} + {0.5 / pitch**2:.0f} per mm2)"
    res["runs"][name] = solve(fa, fv, uniform)
    # arms: the vessels within two junctions of a place are distributing vessels (10 and 8.5 um)
    for reach, label in ((2, "arms of two vessels"), (3, "arms of three vessels")):
        da, dv = hops(fa, reach), hops(fv, reach)
        d = np.minimum(da, dv)
        e_d = np.maximum(d[a], d[b])  # an edge is in the arm if both its ends are within reach
        radius = uniform.copy()
        wide = np.array([11.0, 10.0, 9.0, 8.5])
        for h in range(1, reach + 1):
            radius[e_d == h] = 0.5e-3 * wide[h - 1]
        res["runs"][name + ", " + label] = solve(fa, fv, radius)
# 2. lines: feeding and draining vessels as alternating parallel lines (what a ladder is)
for pitch in (0.25, 0.15):
    xs = np.arange(-HALF + pitch / 2, HALF, pitch)
    fa_l, fv_l = [], []
    for i, x0 in enumerate(xs):
        ys = np.arange(-HALF, HALF, 0.03)
        ids = snap(np.column_stack([np.full_like(ys, x0) + 0.02 * np.sin(ys * 9 + i), ys]))
        (fa_l if i % 2 == 0 else fv_l).append(ids)
    fa, fv = np.concatenate(fa_l), np.concatenate(fv_l)
    fv = np.setdiff1d(fv, fa)
    # along a line the pressure is one: hold feeding lines at pressure 1 by a strong inflow is not flow given;
    # instead give every junction of a feeding line the same share of the flow
    res["runs"][f"alternating lines {pitch} mm apart, equal flow per junction of a feeding line"] = solve(fa, fv, uniform)
json.dump(res, open(sys.argv[1], "w"), indent=1)
for name, r in res["runs"].items():
    print(f"{name:95s}", {k: round(v, 3) for k, v in r.items() if k in ("cv_speed_per_vessel", "share_length_below_0.1_of_mean_speed", "share_length_below_0.25_of_mean_speed", "share_length_above_3_of_mean_speed", "share_of_bed_length_wider_than_capillary")})
