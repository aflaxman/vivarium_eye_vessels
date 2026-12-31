"""traced_light.py IN_PATTERN OUT EYES NAME=WHAT ... : the lumens of traced networks (retrace.py) taken apart, the courses as they are. z: the normal score of log lumen of a node.
 lines:L    z smoothed along the network over L um (what changes faster along a line goes)
 nopatch:S  z less its mean within a disc of S um (bell), what differs from place to place goes
 patch:S    that mean kept as it is, the rest made up: noise along the network (30 and 200 um) with the variance of what it replaces
 noise      all made up
 fade:K     all made up (as noise), but the lumen falls towards a free end as it does in the traced ones (the table FADE, times K), and to the ends of short pieces the more
 refill:L   z smoothed along the network over L um, and what that takes away put back as made-up noise (30 um along the network) with the same variance
 refillx:L  the same with the smooth part of whole lines swapped among lines of like length (line_light.py)
Every version gets the same lumens again (exp(normal), spread .30 about 8 um) by rank. Prints the share of the variance that the kept part has."""
import os, pickle, sys
import numpy as np
from multiprocessing import Pool
from scipy.spatial import cKDTree
from scipy.special import ndtri
sys.path[:0] = ["SCRATCH/tools_real"]
from net_ops import network_noise


def smooth_on(x, y, a, b, z, long):
    """z of the nodes smoothed along the network over the distance long (um)."""
    from scipy import sparse
    from scipy.sparse.linalg import splu
    used = np.unique(np.r_[a, b]); at = np.full(len(x), -1); at[used] = np.arange(len(used)); i, j = at[a], at[b]; L = np.maximum(np.hypot(x[a] - x[b], y[a] - y[b]), 0.5); mass = np.bincount(np.r_[i, j], np.r_[L, L] / 2, len(used))
    deg = np.bincount(np.r_[i, j], minlength=len(used)); tips = np.flatnonzero(deg == 1); near = np.array(sorted(cKDTree(np.c_[x[used[tips]], y[used[tips]]]).query_pairs(8.0))).reshape(-1, 2); i, j, w = np.r_[i, tips[near[:, 0]]], np.r_[j, tips[near[:, 1]]], np.r_[1 / L, np.full(len(near), 0.5)]
    K = sparse.coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])), shape=(len(used),) * 2).tocsc(); out = np.zeros(len(x)); out[used] = splu((sparse.diags(mass) + long ** 2 * K).tocsc()).solve(mass * z[used]); return out


def patch(x, y, used, z, s):
    """The mean of z within a bell of sigma s (um), over the nodes."""
    t = cKDTree(np.c_[x[used], y[used]]); out = np.zeros(len(x)); g = np.arange(-1700, 1701, 25.0); n = len(g); i, j = np.clip(np.round((np.c_[x[used], y[used]] + 1700) / 25).astype(int), 0, n - 1).T
    from scipy import ndimage as nd
    top, low = np.zeros((n, n)), np.zeros((n, n)); np.add.at(top, (i, j), z[used]); np.add.at(low, (i, j), 1.0); m = nd.gaussian_filter(top, s / 25) / np.maximum(nd.gaussian_filter(low, s / 25), 1e-6); out[used] = nd.map_coordinates(m, [(x[used] + 1700) / 25, (y[used] + 1700) / 25], order=1, mode="nearest"); return out


FADE = ((0, 5, 15, 25, 40, 62, 87, 125, 200, 400), (-1.0, -0.84, -0.47, -0.05, 0.20, 0.32, 0.37, 0.44, 0.49, 0.53))  # z by the distance (um) along the network from the nearest free end, in twelve traced scans


def from_free_ends(x, y, a, b):
    """The distance (um) of every node along the network from the nearest end that lies more than 8 um from any other end."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    used = np.unique(np.r_[a, b]); at = np.full(len(x), -1); at[used] = np.arange(len(used)); i, j = at[a], at[b]; L = np.maximum(np.hypot(x[a] - x[b], y[a] - y[b]), 0.1); deg = np.bincount(np.r_[i, j], minlength=len(used)); tips = np.flatnonzero(deg == 1); t = cKDTree(np.c_[x[used[tips]], y[used[tips]]]); near = np.array(sorted(t.query_pairs(8.0))).reshape(-1, 2)
    i, j, w = np.r_[i, tips[near[:, 0]]], np.r_[j, tips[near[:, 1]]], np.r_[L, np.full(len(near), 0.1)]; free = tips[np.setdiff1d(np.arange(len(tips)), near.ravel())]; G = coo_matrix((np.r_[w, w], (np.r_[i, j], np.r_[j, i])), shape=(len(used),) * 2).tocsr(); out = np.full(len(x), 1e9); out[used] = np.minimum(dijkstra(G, indices=free, min_only=True, limit=600.0), 1e9); return out


def one(job):
    e, pattern, out, versions = job; nd_, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); c = meta["field"]["centre"]; x, y = (nd_.x.to_numpy(float) - c[0]) * 1000, (nd_.y.to_numpy(float) - c[1]) * 1000; m = np.flatnonzero((sg.bed.to_numpy() == 3) & (sg.role.to_numpy() == 7)); a, b = sg.a.to_numpy()[m], sg.b.to_numpy()[m]; r = sg.radius.to_numpy(float)
    l = np.log(2000 * r[m]); n = np.bincount(np.r_[a, b], minlength=len(x)); node = np.bincount(np.r_[a, b], np.r_[l, l], len(x)) / np.maximum(n, 1); used = np.flatnonzero(n > 0); z = np.zeros(len(x)); z[used] = ndtri((np.argsort(np.argsort(node[used])) + 0.5) / len(used)); rng = np.random.default_rng([91, int(e)])
    for v in versions:
        name, what = v.split("="); how, _, k = what.partition(":"); k = float(k or 0)
        if how == "lines": q = smooth_on(x, y, a, b, z, k)
        if how == "nopatch": q = z - patch(x, y, used, z, k)
        if how in ("patch", "noise"):
            made = np.sqrt(0.5) * network_noise(x, y, a, b, 200.0, rng) + np.sqrt(0.5) * network_noise(x, y, a, b, 30.0, rng); keep = patch(x, y, used, z, k) if how == "patch" else np.zeros(len(x)); q = keep + made * np.sqrt(max((z - keep)[used].var() / made[used].var(), 0)) if how == "patch" else made
        if how == "fade":
            mean = k * np.interp(from_free_ends(x, y, a, b), *FADE); made = np.sqrt(0.5) * network_noise(x, y, a, b, 200.0, rng) + np.sqrt(0.5) * network_noise(x, y, a, b, 30.0, rng); q = mean + made / made[used].std() * np.sqrt(max(1 - mean[used].var(), 0.1))
        if how in ("refill", "refillx"):
            s = smooth_on(x, y, a, b, z, k); rest = (z - s)[used].std(); made = network_noise(x, y, a, b, 30.0, rng)
            if how == "refillx":
                from whole_lines import paths_of, whole
                P = paths_of((nd_, sg, meta, grid)); lab, _, _ = whole(P); L = np.array([w["step"].sum() for w in P]); n_ = lab.max() + 1; ll = np.bincount(lab, L, n_); lz = np.bincount(lab, [float((w["z"] * w["step"]).sum()) for w in P], n_) / np.maximum(ll, 1e-9); cl = np.digitize(ll, (50, 100, 200, 300, 500)); q2 = lz.copy()
                for c_ in range(6): i_ = np.flatnonzero(cl == c_); q2[i_] = lz[rng.permutation(i_)]
                s = np.zeros(len(x))
                for i_, w in enumerate(P): s[w["nodes"]] = q2[lab[i_]]
            q = s + made * rest / made[used].std()
            if v == versions[0] or how == "refillx": print(e, name, "sd of the smooth part %.2f, of the rest %.2f" % (s[used].std(), rest))
        share = np.corrcoef(q[used], z[used])[0, 1] ** 2; p = (q[a] + q[b]) / 2; new = r.copy(); new[m] = 4e-3 * np.exp(0.30 * ndtri((np.argsort(np.argsort(p)) + 0.5) / len(p))); s2 = sg.copy(); s2["radius"] = new.astype(sg.radius.dtype); os.makedirs(f"{out}/{name}", exist_ok=True); f = f"{out}/{name}/pk_{e}.pkl"; pickle.dump((nd_, s2, meta, grid), open(f + ".tmp", "wb")); os.replace(f + ".tmp", f); print(e, name, "agrees with the traced one by R2 %.2f" % share, flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(e, pattern, out, sys.argv[4:]) for e in eyes.split(",")], chunksize=1)
