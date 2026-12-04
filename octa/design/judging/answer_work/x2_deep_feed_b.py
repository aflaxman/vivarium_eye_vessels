"""X2 (fault 19): how to feed the deep bed without 25 straight terminal arterioles per mm2.

The setting of the author's E10b (spec_work/e10b_deep_layout.py: honeycomb of 26 mm/mm2 on
4 x 4 mm, lumen 6.5 um, equal flow per feeding place, pressure 0 at the collecting venules,
converging venules along the mesh within 0.15 mm of each foot), three trials each. Layouts:

  spec      feeding places on a lattice of 0.20 mm, every cell (25 per mm2), none within 0.14 mm
            of a collecting venule: what the specification has (E10b reproduced)
  below     one feeding place per feeding cell of the lattice of 5.1 (pitch 0.25 mm, alternate
            cells: 8 per mm2), where the diving arteriole ends; none within 0.14 mm of a venule
  below+w   the same, and the ways of the mesh out of each such place are arterioles (8.4 um)
            where they feed at least `count` junctions within `reach` along the mesh
  all       one feeding place under every cell of the lattice of 5.1 (16 per mm2)
Measured on capillaries (lumen under 8 um) of the central 2.4 mm, per vessel between
junctions: SD over mean of speed, share of length below a tenth and a quarter of the mean.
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


def build(rng):
    rows = np.arange(-HALF - 0.3, HALF + 0.3, SPACING * np.sqrt(3) / 2)
    pts = np.vstack([np.column_stack([np.arange(-HALF - 0.3 + (i % 2) * SPACING / 2, HALF + 0.3, SPACING),
                                      np.full(len(np.arange(-HALF - 0.3 + (i % 2) * SPACING / 2, HALF + 0.3, SPACING)), yy)]) for i, yy in enumerate(rows)])
    pts = pts + rng.uniform(-0.28, 0.28, pts.shape) * SPACING
    vor = Voronoi(pts)
    V = vor.vertices
    R = np.array([r for r in vor.ridge_vertices if r[0] >= 0 and r[1] >= 0])
    ok = (np.abs(V[:, 0]) <= HALF) & (np.abs(V[:, 1]) <= HALF)
    R = R[ok[R[:, 0]] & ok[R[:, 1]]]
    used = np.unique(R)
    remap = np.full(len(V), -1)
    remap[used] = np.arange(len(used))
    return V[used], remap[R]


def run(trial: int) -> dict:
    rng = np.random.default_rng(1010 + trial)
    MV, ME = build(rng)
    n = len(MV)
    a, b = ME[:, 0], ME[:, 1]
    length = np.hypot(*(MV[a] - MV[b]).T)
    tree = cKDTree(MV)
    mid = 0.5 * (MV[a] + MV[b])
    inner = (np.abs(mid[:, 0]) <= INNER) & (np.abs(mid[:, 1]) <= INNER)
    wadj = sparse.coo_matrix((length, (a, b)), shape=(n, n))
    wadj = (wadj + wadj.T).tocsr()
    edge_of = {}
    for e, (i, j) in enumerate(zip(a.tolist(), b.tolist())):
        edge_of[(i, j)] = e
        edge_of[(j, i)] = e
    snap = lambda P: np.unique(tree.query(P)[1])

    def solve(feed, drain, radius, weight=None):
        fixed = np.zeros(n, bool)
        fixed[drain] = True
        inflow = np.zeros(n)
        np.add.at(inflow, feed, 1.0 if weight is None else weight)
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
        art = inner & (np.abs(2e3 * radius - 8.4) < 0.01)
        ven = inner & (2e3 * radius > 9.0)
        return dict(feeding_per_mm2=float(len(feed) / (2 * HALF) ** 2), draining_per_mm2=float(len(drain) / (2 * HALF) ** 2),
                    cv_per_vessel=float(v.std() / v.mean()), cv_by_length=float(np.sqrt(np.average((v - m) ** 2, weights=L)) / m),
                    below_tenth=float(L[v < 0.1 * m].sum() / L.sum()), below_quarter=float(L[v < 0.25 * m].sum() / L.sum()),
                    above_3=float(L[v > 3 * m].sum() / L.sum()),
                    arteriole_mm_per_mm2=float(length[art].sum() / (2 * INNER) ** 2), venule_mm_per_mm2=float(length[ven].sum() / (2 * INNER) ** 2),
                    capillary_mm_per_mm2=float(L.sum() / (2 * INNER) ** 2))

    # collecting venules as E10b: 4 per mm2
    pitch_v = 0.5
    g = np.arange(-HALF + pitch_v / 2, HALF, pitch_v)
    X, Y = np.meshgrid(g, g)
    X[1::2] += pitch_v / 2
    S = np.column_stack([X.ravel(), Y.ravel()]) + rng.uniform(-0.15, 0.15, (X.size, 2)) * pitch_v
    sinks = snap(S)

    def lattice(pitch, jitter, alternate):
        ga = np.arange(-HALF + pitch / 2, HALF, pitch)
        XA, YA = np.meshgrid(ga, ga)
        I, J = np.meshgrid(np.arange(len(ga)), np.arange(len(ga)))
        A = np.column_stack([XA.ravel(), YA.ravel()]) + rng.uniform(-jitter, jitter, (XA.size, 2)) * pitch
        return A[((I + J) % 2 == 0).ravel()] if alternate else A

    def widen(radius, roots, reach, counts, lumens, other_roots):
        """The ways of the mesh to the nearest of `roots`, within `reach` along the mesh and nearer to
        it than to any of `other_roots`, are widened where at least counts[k] junctions hang on them."""
        dist, pred, _ = csgraph.dijkstra(wadj, indices=roots, return_predecessors=True, min_only=True)
        d_other = csgraph.dijkstra(wadj, indices=other_roots, min_only=True) if len(other_roots) else np.full(n, np.inf)
        within = np.flatnonzero((dist <= reach) & (pred >= 0) & (dist < d_other))
        order = within[np.argsort(-dist[within])]
        ok = np.zeros(n, bool); ok[within] = True
        gathered = np.ones(n)
        for v_ in order:
            if ok[pred[v_]] or pred[v_] in set_roots[id(roots)]:
                gathered[pred[v_]] += gathered[v_]
        for v_ in within:
            e = edge_of[(int(v_), int(pred[v_]))]
            for count, lumen in zip(counts, lumens):
                if gathered[v_] >= count:
                    radius[e] = 0.5e-3 * lumen
        return radius

    set_roots = {}
    out = {}
    uniform = np.full(len(a), 0.5e-3 * BASE_UM)

    def case(name, A, venule_reach=0.15, art_reach=0.0, art_counts=(4,), art_lumens=(8.4,), clear=0.14):
        far = cKDTree(MV[sinks]).query(A)[0] >= clear
        feed = np.setdiff1d(snap(A[far]), sinks)
        radius = uniform.copy()
        set_roots[id(sinks)] = set(sinks.tolist()); set_roots[id(feed)] = set(feed.tolist())
        if venule_reach > 0:
            radius = widen(radius, sinks, venule_reach, (4, 12), (9.8, 12.1), feed)
        if art_reach > 0:
            radius = widen(radius, feed, art_reach, art_counts, art_lumens, sinks)
        out[name] = solve(feed, sinks, radius)

    spec_places = lattice(0.20, 0.2, False)
    cell_places = lattice(0.25, 0.2, True)
    all_places = lattice(0.25, 0.2, False)
    case("spec: 25 per mm2, converging venules 0.15", spec_places)
    case("below: 8 per mm2 (feeding cells), converging venules 0.15", cell_places)
    case("below: 8 per mm2, converging venules 0.18", cell_places, venule_reach=0.18)
    case("below + arterioles of the mesh within 0.10 (4 junctions)", cell_places, art_reach=0.10)
    case("below + arterioles of the mesh within 0.15 (4 junctions)", cell_places, art_reach=0.15)
    case("below + arterioles within 0.15 (3 junctions)", cell_places, art_reach=0.15, art_counts=(3,))
    case("below + arterioles within 0.20 (4 junctions)", cell_places, art_reach=0.20)
    case("below, no keep-away from venules, arterioles 0.15", cell_places, art_reach=0.15, clear=0.0)
    case("below + arterioles within 0.15, converging venules 0.18 (as specified now)", cell_places, venule_reach=0.18, art_reach=0.15)
    case("below + arterioles within 0.15, two calibres (4: 8.4 um, 12: 10.9 um)", cell_places, art_reach=0.15, art_counts=(4, 12), art_lumens=(8.4, 10.9))
    case("all cells: 16 per mm2, converging venules 0.15", all_places)
    case("all cells: 16 per mm2 + arterioles within 0.10", all_places, art_reach=0.10)
    return out


runs = [run(t) for t in range(3)]
summary = {}
for name in runs[0]:
    summary[name] = {k: [round(float(np.mean([r[name][k] for r in runs])), 3), round(float(np.std([r[name][k] for r in runs])), 3)] for k in runs[0][name]}
    s = summary[name]
    print(f"{name:62s} feed {s['feeding_per_mm2'][0]:5.1f}/mm2 | SD/mean {s['cv_per_vessel'][0]:.2f} (by length {s['cv_by_length'][0]:.2f}) | below a tenth {100*s['below_tenth'][0]:.1f} % a quarter {100*s['below_quarter'][0]:.1f} % | above 3x {100*s['above_3'][0]:.1f} % | arteriole {s['arteriole_mm_per_mm2'][0]:.2f} venule {s['venule_mm_per_mm2'][0]:.2f} capillary {s['capillary_mm_per_mm2'][0]:.1f} mm/mm2")
json.dump(dict(runs=runs, mean_and_sd_of_three=summary), open("x2_deep_feed_b.json", "w"), indent=1)
