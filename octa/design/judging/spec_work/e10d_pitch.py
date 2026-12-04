"""E10d (pitch of the places; the first part is E10c): (cross vessels removed by a rule without flow; the first part is E10): how the layout of feeding and draining places decides the evenness of flow in a mesh.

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



res = {"bed_mm_per_mm2": float(length.sum() / (2 * HALF) ** 2), "runs": {}}
a0, b0, length0 = a.copy(), b.copy(), length.copy()


def measure_graph(keep: np.ndarray, feed: np.ndarray, drain: np.ndarray) -> dict:
    """Solve on the kept vessels; capillaries are joined through junctions left with two vessels."""
    global a, b, length, inner
    # only what still hangs on a draining place is a bed
    _, lab = csgraph.connected_components(sparse.coo_matrix((np.ones(int(keep.sum())), (a0[keep], b0[keep])), shape=(n, n)), directed=False)
    good = np.zeros(lab.max() + 1, bool)
    good[lab[drain]] = True
    stranded = float(length0[keep & ~good[lab[a0]]].sum() / length0[keep].sum())
    keep = keep & good[lab[a0]]
    feed = feed[good[lab[feed]]]
    a, b, length = a0[keep], b0[keep], length0[keep]
    mid = 0.5 * (MV[a] + MV[b])
    inner = (np.abs(mid[:, 0]) <= INNER) & (np.abs(mid[:, 1]) <= INNER)
    fixed = np.zeros(n, bool); fixed[drain] = True
    inflow = np.zeros(n); np.add.at(inflow, feed, 1.0); inflow[fixed] = 0.0
    radius = np.full(len(a), 0.5e-3 * BASE_UM)
    g = np.pi * radius**4 / (8.0 * PLASMA * relative_viscosity(2e3 * radius) * length)
    deg = np.bincount(np.concatenate([a, b]), minlength=n)
    live_node = deg > 0
    unknown = live_node & ~fixed
    index = np.full(n, -1); index[unknown] = np.arange(unknown.sum())
    k = int(unknown.sum())
    diag = np.zeros(k); rw, cl, vl = [np.arange(k)], [np.arange(k)], []
    for i, j in ((index[a], index[b]), (index[b], index[a])):
        live = i >= 0
        np.add.at(diag, i[live], g[live])
        both = live & (j >= 0)
        rw.append(i[both]); cl.append(j[both]); vl.append(-g[both])
    mat = sparse.csr_matrix((np.concatenate([diag] + vl), (np.concatenate(rw), np.concatenate(cl))), shape=(k, k))
    p = np.zeros(n); p[unknown] = spsolve(mat.tocsc(), inflow[unknown])
    q = np.abs(g * (p[a] - p[b]))
    m = len(a)
    port = fixed | (inflow > 0)
    ends = np.concatenate([a, b]); which = np.concatenate([np.arange(m), np.arange(m)])
    through = (deg[ends] == 2) & ~port[ends]
    e2, w2 = ends[through], which[through]
    o = np.argsort(e2, kind="stable"); e2, w2 = e2[o], w2[o]
    same = e2[:-1] == e2[1:]
    _, strand = csgraph.connected_components(sparse.coo_matrix((np.ones(same.sum()), (w2[:-1][same], w2[1:][same])), shape=(m, m)), directed=False)
    ns = strand.max() + 1
    s_len = np.bincount(strand, length, ns)
    s_q = np.bincount(strand, q * length, ns) / s_len
    s_in = np.bincount(strand, inner * length, ns) / s_len > 0.5
    v, L = s_q[s_in], s_len[s_in]
    mean = float(np.average(v, weights=L))
    jn = (deg >= 3) & (np.abs(MV[:, 0]) <= INNER) & (np.abs(MV[:, 1]) <= INNER)
    return {
        "bed_mm_per_mm2": float(length[inner].sum() / (2 * INNER) ** 2),
        "stranded_share": stranded,
        "capillary_between_junctions_um": float(1e3 * L.mean()),
        "junctions_per_mm2": float(jn.sum() / (2 * INNER) ** 2),
        "cv_speed_per_vessel": float(v.std() / v.mean()),
        "cv_speed_by_length": float(np.sqrt(np.average((v - mean) ** 2, weights=L)) / mean),
        "share_length_below_0.1_of_mean_speed": float(L[v < 0.1 * mean].sum() / L.sum()),
        "share_length_below_0.25_of_mean_speed": float(L[v < 0.25 * mean].sum() / L.sum()),
        "share_length_above_3_of_mean_speed": float(L[v > 3 * mean].sum() / L.sum()),
    }


def remove_cross(feed: np.ndarray, drain: np.ndarray, share: float) -> np.ndarray:
    """Take out the vessels that run most across the way from the feeding to the draining places,
    judged without any flow: phi = d_feed / (d_feed + d_drain) at each junction (distances in the
    plane); a vessel along which phi changes least for its length goes first; a junction never
    keeps fewer than two vessels and never loses two."""
    dA = cKDTree(MV[feed]).query(MV)[0]
    dV = cKDTree(MV[drain]).query(MV)[0]
    phi = dA / np.maximum(dA + dV, 1e-9)
    scale = 0.5 * ((dA + dV)[a0] + (dA + dV)[b0])
    score = np.abs(phi[a0] - phi[b0]) * scale / length0  # 1 for a vessel straight along the way, 0 across it
    order = np.argsort(score, kind="stable")
    deg = np.bincount(np.concatenate([a0, b0]), minlength=n)
    lost = np.zeros(n, bool)
    port = np.zeros(n, bool); port[feed] = True; port[drain] = True
    keep = np.ones(len(a0), bool)
    budget = share * length0.sum()
    gone = 0.0
    for e in order:
        i, j = a0[e], b0[e]
        if gone >= budget:
            break
        if deg[i] <= 2 or deg[j] <= 2 or lost[i] or lost[j] or port[i] or port[j]:
            continue
        keep[e] = False
        deg[i] -= 1; deg[j] -= 1
        lost[i] = lost[j] = True
        gone += length0[e]
    return keep



all_edges = np.ones(len(a0), bool)
# how far the blood runs in capillaries from a feeding to a draining place: sum of flow x length
# over the capillaries of the centre, over the flow that enters the centre
def path_length(keep, feed, drain, base):
    return base


for pitch in (0.18, 0.25, 0.30, 0.36):
    rows = []
    for rep in range(3):
        A, Vn = lattice(pitch, 0.2, "checker")
        fa, fv = snap(A), np.setdiff1d(snap(Vn), snap(A))
        for share in (0.0, 0.10):
            keep = remove_cross(fa, fv, share) if share else all_edges
            r = measure_graph(keep, fa, fv)
            # mean path of the blood in capillaries (mm): bed length per area x mean flow per vessel, by length, over inflow per area
            r["places_per_mm2_each_kind"] = 0.5 / pitch**2
            rows.append((share, r))
    for share in (0.0, 0.10):
        sel = [r for s_, r in rows if s_ == share]
        name = f"alternating places, pitch {pitch} mm ({0.5 / pitch**2:.1f} + {0.5 / pitch**2:.1f} per mm2), {int(100 * share)} % removed (3 layouts)"
        res["runs"][name] = {k: float(np.mean([r[k] for r in sel])) for k in sel[0]}
json.dump(res, open(sys.argv[1], "w"), indent=1)
for name, r in res["runs"].items():
    print(f"{name:98s}", {k: round(v, 3) for k, v in r.items() if k in ("cv_speed_per_vessel", "share_length_below_0.1_of_mean_speed", "share_length_below_0.25_of_mean_speed", "capillary_between_junctions_um")})
