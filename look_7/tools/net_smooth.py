"""net_smooth.py IN_PATTERN OUT EYES [WAVE_UM=110] [ROUNDS=40] : the capillaries of the deep bed drawn smoothly THROUGH their junctions. At every junction of bed 3 the two pieces that run on the straightest (their headings over 30 um) are one vessel; the graph is smoothed along these through-going vessels alone
(steps to and fro after Taubin, so that loops do not shrink), a side piece follows the vessel it stands on. Waves shorter than about WAVE_UM go, longer ones stay. Nodes that belong to another bed, to a crown (role 3) or end blind stay where they are. Long pieces are divided first (12 um). A trial on finished networks (pickles)."""
import os, pickle, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial"); sys.path[:0] = [TREE + "/src"]
import numpy as np
import pandas as pd
from multiprocessing import Pool
from scipy.sparse import coo_matrix


def divided(nodes, segments, pick, most=0.012):
    """Pieces of ``pick`` longer than 1.5 x most in equal parts; every other column of a new node lies between those of the ends."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy(); x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy(); L = np.hypot(x[a] - x[b], y[a] - y[b]); parts = np.where(pick & (L > 1.5 * most), np.ceil(L / most).astype(int), 1); long = np.flatnonzero(parts > 1); n0 = len(nodes); new, first = [], n0
    seg = np.repeat(np.arange(len(segments)), parts); k = np.concatenate([np.arange(p) for p in parts]); of = parts[seg]; start = np.zeros(len(segments), int); extra = parts - 1; start[1:] = np.cumsum(extra)[:-1]; A = np.where(k == 0, a[seg], n0 + start[seg] + k - 1); B = np.where(k == of - 1, b[seg], n0 + start[seg] + k); inner = k < of - 1; t = ((k + 1) / of)[inner]; ia, ib = a[seg[inner]], b[seg[inner]]
    add = {}
    for c in nodes.columns:
        v = nodes[c].to_numpy(); add[c] = (v[ia] * (1 - t) + v[ib] * t).astype(v.dtype) if v.dtype.kind == "f" else np.full(inner.sum(), -1 if c in ("tree_node",) else v[ia], dtype=v.dtype) if c == "tree_node" else v[ia]
    N = pd.concat([nodes, pd.DataFrame(add)], ignore_index=True); G = segments.iloc[seg].reset_index(drop=True); G["a"], G["b"] = A.astype(a.dtype), B.astype(b.dtype); return N, G


def through(x, y, a, b, reach=0.03):
    """For every node of the graph a, b: the two neighbours by which a vessel runs through it (-1, -1 at an end), by headings taken ``reach`` along the pieces."""
    n = len(x); src, dst = np.r_[a, b], np.r_[b, a]; order = np.argsort(src, kind="stable"); src, dst = src[order], dst[order]; deg = np.bincount(src, minlength=n); first = np.r_[0, np.cumsum(deg)][:-1]
    prev, cur = src.copy(), dst.copy(); gone = np.hypot(x[cur] - x[prev], y[cur] - y[prev])
    for _ in range(6):
        go = (deg[cur] == 2) & (gone < reach); c = cur[go]; one, two = dst[first[c]], dst[first[c] + 1]; nxt = np.where(one == prev[go], two, one); gone[go] += np.hypot(x[nxt] - x[c], y[nxt] - y[c]); prev[go] = c; cur[go] = nxt
    hx, hy = x[cur] - x[src], y[cur] - y[src]; h = np.maximum(np.hypot(hx, hy), 1e-9); hx, hy = hx / h, hy / h; P = np.full((n, 2), -1); two = np.flatnonzero(deg == 2); P[two, 0], P[two, 1] = dst[first[two]], dst[first[two] + 1]; bend = np.zeros(n)
    for v in np.flatnonzero(deg > 2):
        s = slice(first[v], first[v] + deg[v]); c = np.outer(hx[s], hx[s]) + np.outer(hy[s], hy[s]); c[np.diag_indices(len(c))] = 2; i, j = np.unravel_index(c.argmin(), c.shape); P[v] = dst[s][i], dst[s][j]; bend[v] = np.degrees(np.pi - np.arccos(np.clip(c[i, j], -1, 1)))
    return P, deg, bend


def smoothed(nodes, segments, wave=0.11, rounds=40, crowns=False):
    bed, role = segments["bed"].to_numpy(), segments["role"].to_numpy(); pick = (bed == 3) & (role == 7 if not crowns else np.isin(role, (3, 7))); nodes, segments = divided(nodes, segments, pick); bed, role = segments["bed"].to_numpy(), segments["role"].to_numpy(); pick = (bed == 3) & (role == 7 if not crowns else np.isin(role, (3, 7)))
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy(); x, y = nodes["x"].to_numpy(float).copy(), nodes["y"].to_numpy(float).copy(); held = np.zeros(len(x), bool); held[a[~pick]] = held[b[~pick]] = True; A, B = a[pick], b[pick]; keep = A != B; A, B = A[keep], B[keep]
    P, deg, bend = through(x, y, A, B); free = (P[:, 0] >= 0) & ~held & (P[:, 0] != P[:, 1]); i = np.flatnonzero(free); p, q = P[i, 0], P[i, 1]; h = 0.012; k = 1 - np.cos(2 * np.pi * h / wave); lam = 0.5; mu = -1 / (1 / lam - k); x0, y0 = x.copy(), y.copy()
    for r in range(2 * rounds):
        s = lam if r % 2 == 0 else mu; l1, l2 = np.maximum(np.hypot(x[p] - x[i], y[p] - y[i]), 1e-4), np.maximum(np.hypot(x[q] - x[i], y[q] - y[i]), 1e-4); mx, my = (x[p] / l1 + x[q] / l2) / (1 / l1 + 1 / l2), (y[p] / l1 + y[q] / l2) / (1 / l1 + 1 / l2); nx, ny = x[i] + s * (mx - x[i]), y[i] + s * (my - y[i]); x[i], y[i] = nx, ny
    nodes = nodes.copy(); nodes["x"], nodes["y"] = x.astype(nodes["x"].dtype), y.astype(nodes["y"].dtype); P2, _, bend2 = through(x, y, A, B); j = deg > 2; far = np.hypot(x - x0, y - y0)[i]
    return nodes, segments, dict(junctions=int(j.sum()), bend_before=float(np.median(bend[j])), bend_after=float(np.median(bend2[j])), moved_um=float(1000 * np.sqrt((far ** 2).mean())), moved_p99=float(1000 * np.quantile(far, .99)))


def one(job):
    e, pattern, out, wave, rounds = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); nd, sg, said = smoothed(nd, sg, wave / 1000, rounds); pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl", "wb")); print(e, {k: round(v, 1) for k, v in said.items()}, flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; wave = float(sys.argv[4]) if len(sys.argv) > 4 else 110.0; rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 40; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, wave, rounds) for e in eyes.split(",")], chunksize=1)
