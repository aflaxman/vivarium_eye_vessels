import sys, time
import numpy as np, pandas as pd
from PIL import Image
from scipy.spatial import Delaunay, cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import interchange as ix
import tissue as T

seed = 2001
box = (-1.2, -1.2, 1.2, 1.2)
rng = np.random.default_rng(5)
centres = rng.uniform(-1.1, 1.1, (18, 2))
def build(n_target, noise_sd, p_extra, warp_um, tag, straight=1.0):
    pts, marks = T.candidates(seed, 11, box, 4.0 * n_target)
    r = np.sqrt(0.98 / (np.pi * n_target))
    rr = np.full(len(pts), r)
    keep = T.thin(pts, marks, rr, rr, np.tile([1.0, 0.0], (len(pts), 1)))
    dc, _ = cKDTree(centres).query(pts)
    keep &= dc > 0.6 * r
    p = np.vstack([pts[keep], centres]); m = np.concatenate([marks[keep], np.full(len(centres), 0.5)])
    n = len(p); src = np.arange(n - len(centres), n)
    tri = Delaunay(p)
    e = np.vstack([tri.simplices[:, [0, 1]], tri.simplices[:, [1, 2]], tri.simplices[:, [2, 0]]])
    e = np.unique(np.sort(e, axis=1), axis=0)
    L = np.hypot(*(p[e[:, 0]] - p[e[:, 1]]).T)
    ok = L < 3.2 * r
    e, L = e[ok], L[ok]
    em = T.edge_mark(m[e[:, 0]], m[e[:, 1]])
    # weight: length^straight * lognormal noise
    from scipy.special import ndtri
    w = L * np.exp(noise_sd * ndtri(np.clip(em, 1e-6, 1 - 1e-6)))
    g = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
    dist, pred, srcs = dijkstra(g, indices=src, min_only=True, return_predecessors=True)
    par = pred.copy(); par[src] = -1
    has = par >= 0
    tree_a = np.flatnonzero(has); tree_b = par[has]
    nchild = np.zeros(n, int); np.add.at(nchild, tree_b, 1)
    leaf = (nchild == 0) & has
    # extra links: for every leaf the non-tree Delaunay edge with the smallest mark; plus random others
    in_tree = (par[e[:, 0]] == e[:, 1]) | (par[e[:, 1]] == e[:, 0])
    cand = ~in_tree & (L < 2.0 * r)
    em2 = T.edge_mark(m[e[:, 0]], m[e[:, 1]], 0.71)
    score = np.where(cand, L / r + 0.6 * em2, np.inf)
    best = np.full(n, np.inf); np.minimum.at(best, e[:, 0], score); np.minimum.at(best, e[:, 1], score)
    leaf_link = cand & (((score <= best[e[:, 0]]) & leaf[e[:, 0]]) | ((score <= best[e[:, 1]]) & leaf[e[:, 1]]))
    extra = cand & ~leaf_link & (em2 < p_extra)
    A = np.r_[tree_a, e[leaf_link | extra, 0]]; B = np.r_[tree_b, e[leaf_link | extra, 1]]
    deg = np.bincount(np.r_[A, B], minlength=n)
    print(tag, "nodes/mm2", n / 5.76, "edges/node", len(A) / n, "leaf share", leaf.mean().round(2), "deg hist", np.bincount(deg)[:8])
    noise = T.Noise(seed, 21, (0.05, 0.16), components=2)
    Ls = np.hypot(*(p[A] - p[B]).T); nseg = np.maximum(1, np.ceil(Ls / 0.010).astype(int))
    X = list(p[:, 0]); Y = list(p[:, 1]); SA, SB = [], []
    for a, b, k in zip(A, B, nseg):
        prev = a
        for j in range(1, k):
            t = j / k
            X.append(p[a, 0] * (1 - t) + p[b, 0] * t); Y.append(p[a, 1] * (1 - t) + p[b, 1] * t)
            SA.append(prev); SB.append(len(X) - 1); prev = len(X) - 1
        SA.append(prev); SB.append(b)
    X, Y = np.array(X), np.array(Y)
    X2 = X + 1e-3 * warp_um * noise(X, Y, 0); Y2 = Y + 1e-3 * warp_um * noise(X, Y, 1)
    nd = pd.DataFrame({"x": X2, "y": Y2, "depth": 0.15}); sg = pd.DataFrame({"a": SA, "b": SB, "radius": 0.0033, "kind": 3, "bed": 3})
    lpa = ix.length_per_area(nd, sg, (0, 0), 2.0)
    img = ix.render(nd, sg, "deep", (0, 0), 2.0, 203, seed=1)
    Image.fromarray(img).resize((609, 609), Image.LANCZOS).save(f"cache/exp_forest_{tag}.png")
    print("   L", lpa.mm_per_mm2.sum().round(1))
build(330, 0.25, 0.03, 6, "a")
build(330, 0.5, 0.10, 6, "b")
build(420, 0.15, 0.0, 5, "c")
from PIL import Image
a=[Image.open(f'cache/exp_forest_{t}.png') for t in 'abc']
w=Image.new('L',(609*3+20,609),0)
for i,im in enumerate(a): w.paste(im,(i*619,0))
w.save('cache/exp_forest_abc.png')
