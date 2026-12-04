"""A3: E10 of the specification's author repeated on the generator that the specification
uses (3.1), not on a jittered lattice.

E10 (spec_work/e10_port_layout.py) showed SD over mean of capillary speed 0.87 for places that
alternate at 0.25 mm on a honeycomb made as the Voronoi diagram of a jittered triangular
lattice. The specification builds its beds with hard-core cells on a 23 um lattice. Same
solve, same measure (per vessel between junctions, central 2.4 mm of 4 x 4 mm, lumen 6.5 um,
equal inflow per feeding place, pressure 0 at draining places, places snapped to the nearest
junction), for both meshes and several layouts.
"""
import json, sys
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import Voronoi, cKDTree
import speclib as sl

PLASMA, BASE_UM = 1.2e-3, 6.5
HALF, INNER = 2.0, 1.2

def relative_viscosity(d_um, h=0.40):
    d = np.maximum(np.asarray(d_um, float), 3.0)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    tail = 1.0 / (1.0 + 1e-11 * d**12)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + tail) + tail
    shape = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * ((1.0 - h) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0) * shape) * shape

def jittered(rng, spacing=0.0773):
    rows = np.arange(-HALF - 0.3, HALF + 0.3, spacing * np.sqrt(3) / 2)
    pts = np.vstack([np.column_stack([np.arange(-HALF - 0.3 + (i % 2) * spacing / 2, HALF + 0.3, spacing), np.full(len(np.arange(-HALF - 0.3 + (i % 2) * spacing / 2, HALF + 0.3, spacing)), yy)]) for i, yy in enumerate(rows)])
    pts = pts + rng.uniform(-0.28, 0.28, pts.shape) * spacing
    vor = Voronoi(pts); V = vor.vertices
    R = np.array([r for r in vor.ridge_vertices if r[0] >= 0 and r[1] >= 0])
    return V, R

def generator(seed, length_per_area, patch):
    n0 = (length_per_area / sl.P["foam_length"]) ** 2
    def n_fn(xy):
        if not patch:
            return np.full(len(xy), n0)
        m = sl.spec_noise(seed, 77, xy, 0.25, 0.7)
        return n0 * np.exp(0.10 * m - 0.005) ** 2
    mesh = sl.plexus_mesh(seed, 500, (-HALF, HALF, -HALF, HALF), n_fn, lambda xy: np.zeros(len(xy)), lambda xy: np.ones(len(xy)), lambda xy: np.zeros(len(xy), np.int64))
    return mesh["vertex"], mesh["edges"]

def prepare(V, R):
    ok = (np.abs(V[:, 0]) <= HALF) & (np.abs(V[:, 1]) <= HALF)
    R = R[ok[R[:, 0]] & ok[R[:, 1]]]
    used = np.unique(R); remap = np.full(len(V), -1); remap[used] = np.arange(len(used))
    MV, ME = V[used], remap[R]
    a, b = ME[:, 0], ME[:, 1]
    length = np.hypot(*(MV[a] - MV[b]).T)
    mid = 0.5 * (MV[a] + MV[b])
    inner = (np.abs(mid[:, 0]) <= INNER) & (np.abs(mid[:, 1]) <= INNER)
    return MV, a, b, length, inner

def solve(MV, a, b, length, inner, feed, drain):
    n = len(MV)
    radius = np.full(len(a), 0.5e-3 * BASE_UM)
    fixed = np.zeros(n, bool); fixed[drain] = True
    inflow = np.zeros(n); np.add.at(inflow, feed, 1.0); inflow[fixed] = 0.0
    g = np.pi * radius**4 / (8.0 * PLASMA * relative_viscosity(2e3 * radius) * np.maximum(length, 1e-9))
    unknown = ~fixed; index = np.full(n, -1); index[unknown] = np.arange(unknown.sum()); k = int(unknown.sum())
    diag = np.zeros(k); rw, cl, vl = [np.arange(k)], [np.arange(k)], []
    for i, j in ((index[a], index[b]), (index[b], index[a])):
        live = i >= 0
        np.add.at(diag, i[live], g[live])
        both = live & (j >= 0)
        rw.append(i[both]); cl.append(j[both]); vl.append(-g[both])
    mat = sparse.csr_matrix((np.concatenate([diag] + vl), (np.concatenate(rw), np.concatenate(cl))), shape=(k, k))
    p = np.zeros(n); p[unknown] = spsolve(mat.tocsc(), inflow[unknown])
    q = np.abs(g * (p[a] - p[b]))
    v = q[inner] / (np.pi * radius[inner] ** 2); L = length[inner]; m = float(np.average(v, weights=L))
    return dict(feeding_per_mm2=len(feed) / 16.0, draining_per_mm2=len(drain) / 16.0, length_per_area=float(length[inner].sum() / (2 * INNER) ** 2),
                cv_per_vessel=float(v.std() / v.mean()), cv_by_length=float(np.sqrt(np.average((v - m) ** 2, weights=L)) / m),
                below_tenth=float(L[v < 0.1 * m].sum() / L.sum()), below_quarter=float(L[v < 0.25 * m].sum() / L.sum()))

def places(rng, pitch, jitter=0.2):
    g = np.arange(-HALF + pitch / 2, HALF, pitch)
    X, Y = np.meshgrid(g, g); I, J = np.meshgrid(np.arange(len(g)), np.arange(len(g)))
    P = np.column_stack([X.ravel(), Y.ravel()]) + rng.uniform(-jitter, jitter, (X.size, 2)) * pitch
    par = ((I + J) % 2).ravel()
    return P[par == 0], P[par == 1]

out = {}
for trial in range(3):
    rng = np.random.default_rng(1010 + trial)
    meshes = {"jittered lattice (E10)": jittered(rng), "generator of 3.1, uniform density": generator(4000 + trial, 26.0, False),
              "generator of 3.1, with density noise 0.10": generator(4000 + trial, 26.0, True)}
    for pitch in (0.25, 0.18):
        A, Vn = places(rng, pitch)
        drop = rng.random(len(A)) < 0.21
        for name, (V, R) in meshes.items():
            MV, a, b, length, inner = prepare(V, R)
            tree = cKDTree(MV)
            snap = lambda P: np.unique(tree.query(P)[1])
            fa = snap(A); fv = np.setdiff1d(snap(Vn), fa)
            out.setdefault(f"{name} | pitch {pitch} | every feeding cell", []).append(solve(MV, a, b, length, inner, fa, fv))
            fa2 = snap(A[~drop]); fv2 = np.setdiff1d(snap(Vn), fa2)
            out.setdefault(f"{name} | pitch {pitch} | 21 % of feeding cells without a place (kind I)", []).append(solve(MV, a, b, length, inner, fa2, fv2))
summary = {}
for name, runs in out.items():
    summary[name] = {k: [round(float(np.mean([r[k] for r in runs])), 3), round(float(np.std([r[k] for r in runs])), 3)] for k in ("length_per_area", "cv_per_vessel", "cv_by_length", "below_tenth", "below_quarter")}
    print(f"{name:95s}", summary[name])
json.dump(dict(runs=out, mean_and_sd_of_three=summary), open("a3_e10_on_generator.json", "w"), indent=1)
