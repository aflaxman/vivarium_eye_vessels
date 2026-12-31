"""net_vessels.py IN_PATTERN OUT EYES WAVE_UM LEAST L0_UM L1_UM [ROUNDS=60] : the capillaries of the deep bed as VESSELS that run through their junctions: at a junction the two pieces that run on the straightest are one vessel (net_smooth.through). (1) Smoothed along these vessels (waves shorter than WAVE_UM go; 0 = not at all).
(2) A vessel of bed 3 that is no longer than L0 (um), a tie or a stub, keeps the share LEAST of its lumen's area, one of L1 or more keeps all, between them by its length: a cross-link carries little blood and hardly shows. (3) Its strand number is that of the whole vessel. A trial on finished networks (pickles). Prints lengths and shares."""
import os, pickle, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from net_smooth import through, smoothed
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def vessels(x, y, a, b):
    """The number of the vessel of every piece, and for every vessel its length and how many of its two ends stand on another vessel."""
    n, m = len(x), len(a); P, deg, _ = through(x, y, a, b); at = {}; key = lambda u, v: np.minimum(u, v).astype(np.int64) * n + np.maximum(u, v); K = key(a, b); order = np.argsort(K); Ks = K[order]; piece = lambda u, v: order[np.minimum(np.searchsorted(Ks, key(u, v)), m - 1)]
    i = np.flatnonzero((P[:, 0] >= 0) & (P[:, 0] != P[:, 1])); p, q = piece(i, P[i, 0]), piece(i, P[i, 1]); count, of = connected_components(coo_matrix((np.ones(len(p)), (p, q)), shape=(m, m)), directed=False); L = np.bincount(of, np.hypot(x[a] - x[b], y[a] - y[b]), count)
    ends = np.zeros(count, int)
    for u, v in ((a, b), (b, a)):  # an end of a piece at a node where it is not of the pair that runs through, and other pieces are there
        side = (deg[u] > 2) & (P[u, 0] != v) & (P[u, 1] != v); np.add.at(ends, of[side], 1)
    return of, L, ends


def one(job):
    e, pattern, out, wave, least, l0, l1, rounds = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); said = {}
    if wave > 0: nd, sg, said = smoothed(nd, sg, wave / 1000, rounds)
    pick = np.flatnonzero((sg["bed"].to_numpy() == 3) & (sg["role"].to_numpy() == 7) & (sg["a"].to_numpy() != sg["b"].to_numpy())); a, b = sg["a"].to_numpy()[pick], sg["b"].to_numpy()[pick]; x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); of, L, ends = vessels(x, y, a, b); L = 1000 * L; t = np.clip((L - l0) / max(l1 - l0, 1e-9), 0, 1); f = least + (1 - least) * t * t * (3 - 2 * t); sg = sg.copy()
    r = sg["radius"].to_numpy(float).copy(); r[pick] *= np.sqrt(f[of]); sg["radius"] = r.astype(sg["radius"].dtype); s = sg["strand"].to_numpy().copy(); s[pick] = s.max() + 1 + of; sg["strand"] = s; pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl", "wb")); w = L[of] * 0 + 1000 * np.hypot(x[a] - x[b], y[a] - y[b])
    print(e, {k: round(v, 1) for k, v in said.items()}, "vessels", len(L), "median length", round(float(np.median(L))), "; of all length in vessels below 50, 80, 130, 200, 300 um:", [round(float(w[L[of] < c].sum() / w.sum()), 2) for c in (50, 80, 130, 200, 300)], "mean share of area", round(float((f[of] * w).sum() / w.sum()), 2), flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; wave, least, l0, l1 = map(float, sys.argv[4:8]); rounds = int(sys.argv[8]) if len(sys.argv) > 8 else 60; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, wave, least, l0, l1, rounds) for e in eyes.split(",")], chunksize=1)
