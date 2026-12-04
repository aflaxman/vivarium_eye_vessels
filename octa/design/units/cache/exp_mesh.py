import sys, time
import numpy as np, pandas as pd
from PIL import Image
import interchange as ix
import tissue as T

seed = 2001
box = (-1.2, -1.2, 1.2, 1.2)
rng = np.random.default_rng(5)
centres = rng.uniform(-1.1, 1.1, (18, 2))
def build(alpha_max, n_target, p_cross, p_along, warp_um, tag):
    pts, marks = T.candidates(seed, 11, box, 4.0 * n_target)
    from scipy.spatial import cKDTree
    dist, idx = cKDTree(centres).query(pts)
    radial = (pts - centres[idx]) / np.maximum(dist, 1e-9)[:, None]
    alpha = 1.0 + (alpha_max - 1.0) * np.exp(-dist / 0.5)
    ab = 0.98 / (np.pi * n_target)
    across = np.sqrt(ab / alpha); along = alpha * across
    keep = T.thin(pts, marks, along, across, radial) & (dist > 0.02)
    p, m = pts[keep], marks[keep]
    # centre seeds
    allp = np.vstack([p, centres]); allm = np.concatenate([m, np.full(len(centres), 0.5)])
    kind = np.concatenate([np.zeros(len(p), int), np.ones(len(centres), int)])
    g = T.voronoi_graph(allp, 0.2)
    V = g["vertex"].copy(); va, vb, pa, pb = g["va"], g["vb"], g["pa"], g["pb"]
    # star: edges between a centre seed and a tissue seed are replaced by spokes to the centre
    is_c = (kind[pa] == 1) | (kind[pb] == 1)
    cseed = np.where(kind[pa] == 1, pa, pb)
    # new vertex for each centre
    cv = len(V) + np.arange(len(centres)); V = np.vstack([V, centres])
    star_v = np.unique(np.concatenate([np.column_stack([va[is_c], cseed[is_c]]), np.column_stack([vb[is_c], cseed[is_c]])]), axis=0)
    va2, vb2 = va[~is_c], vb[~is_c]; pa2, pb2 = pa[~is_c], pb[~is_c]
    mid = 0.5 * (V[va2] + V[vb2]); dd, ii = cKDTree(centres).query(mid)
    rad = (mid - centres[ii]) / np.maximum(dd, 1e-9)[:, None]
    e = V[vb2] - V[va2]; el = np.hypot(e[:, 0], e[:, 1]); e = e / np.maximum(el, 1e-9)[:, None]
    cos2 = (e[:, 0] * rad[:, 0] + e[:, 1] * rad[:, 1]) ** 2
    um = T.edge_mark(allm[pa2], allm[pb2])
    pdel = p_cross * (1 - cos2) + p_along * cos2
    flagged = um < pdel
    dele = T.matching(va2, vb2, T.edge_mark(allm[pa2], allm[pb2], 0.37), flagged, len(V))
    va3 = np.concatenate([va2[~dele], star_v[:, 0]]); vb3 = np.concatenate([vb2[~dele], cv[star_v[:, 1] - len(p)]])
    # subdivide and warp
    noise = T.Noise(seed, 21, (0.05, 0.16), components=2)
    nodes_x, nodes_y, sa, sb = [], [], [], []
    L = np.hypot(*(V[vb3] - V[va3]).T)
    nseg = np.maximum(1, np.ceil(L / 0.010).astype(int))
    base = len(V)
    X = list(V[:, 0]); Y = list(V[:, 1])
    A, B = [], []
    for a, b, n in zip(va3, vb3, nseg):
        prev = a
        for k in range(1, n):
            t = k / n
            X.append(V[a, 0] * (1 - t) + V[b, 0] * t); Y.append(V[a, 1] * (1 - t) + V[b, 1] * t)
            A.append(prev); B.append(len(X) - 1); prev = len(X) - 1
        A.append(prev); B.append(b)
    X, Y = np.array(X), np.array(Y)
    X2 = X + 1e-3 * warp_um * noise(X, Y, 0); Y2 = Y + 1e-3 * warp_um * noise(X, Y, 1)
    nd = pd.DataFrame({"x": X2, "y": Y2, "depth": 0.15})
    sg = pd.DataFrame({"a": A, "b": B, "radius": 0.0033, "kind": 3, "bed": 3})
    lpa = ix.length_per_area(nd, sg, (0, 0), 2.0)
    img = ix.render(nd, sg, "deep", (0, 0), 2.0, 203, seed=1)
    Image.fromarray(img).resize((609, 609), Image.LANCZOS).save(f"cache/exp_mesh_{tag}.png")
    print(tag, "seeds/mm2", len(p) / 5.76, "L", lpa.mm_per_mm2.sum().round(1), "deleted", dele.mean().round(2))
build(3.0, 150, 0.9, 0.05, 7, "a")
build(2.2, 190, 0.8, 0.1, 6, "b")
build(1.0, 270, 0.0, 0.0, 0, "c")
