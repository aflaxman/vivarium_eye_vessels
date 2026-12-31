"""net_unlink.py IN_PATTERN OUT EYES SHARE MOST_UM ROUNDS [WAVE_UM] [KEEP_NEAR_UM] : finished networks whose deep bed is a closed net made into threads. At every joint of the capillaries of the deep bed the two ways that run on most nearly straight are one thread, any other is a branch.
A link that is a branch at both its ends is a rung between two threads. A SHARE of the rungs shorter than MOST_UM is taken away (no end is left blind: both joints keep two other pieces), in ROUNDS rounds since threads grow by it; then the threads are smoothed along themselves over WAVE_UM (net_smooth.py; 0: not)."""
import os, pickle, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool


def links_of(A, B, use, stop, x, y):
    """The pieces `use` as links: chains between nodes that are no plain passage (`stop`): lists of (pieces, nodes)."""
    at = {}
    for i in use.tolist(): at.setdefault(A[i], []).append(i); at.setdefault(B[i], []).append(i)
    seen, out = set(), []
    for q in [n for n in at if stop[n]]:
        for i in at[q]:
            if i in seen: continue
            way, nodes, here, k = [], [q], q, i
            while True:
                seen.add(k); way.append(k); here = B[k] if A[k] == here else A[k]; nodes.append(here)
                if stop[here] or len(at[here]) != 2: break
                k = at[here][0] if at[here][1] == k else at[here][1]
                if k in seen: break
            out.append((way, nodes))
    return out


def heading(nodes, x, y, reach=.018):
    """The direction in which a chain leaves its first node, taken over `reach` mm."""
    x0, y0 = x[nodes[0]], y[nodes[0]]; px, py = x0, y0
    for q in nodes[1:]:
        px, py = x[q], y[q]
        if np.hypot(px - x0, py - y0) >= reach: break
    d = np.hypot(px - x0, py - y0) + 1e-12
    return (px - x0) / d, (py - y0) / d


def one(job):
    e, pattern, out, share, most, rounds, wave, near = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); nd, sg = nd.copy(), sg.copy(); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); n = len(x); rng = np.random.default_rng([e, 311]); said = []
    A, B = sg["a"].to_numpy(), sg["b"].to_numpy(); bed, role = sg["bed"].to_numpy(), sg["role"].to_numpy(); keep = np.ones(len(sg), bool); kept_for_good = set()
    for _ in range(rounds):
        deg = np.bincount(np.r_[A[keep], B[keep]], minlength=n); use = np.flatnonzero(keep & (bed == 3) & (role == 7) & (A != B)); got = links_of(A, B, use, deg != 2, x, y); ways = {}
        for k, (way, nodes) in enumerate(got): ways.setdefault(nodes[0], []).append((k, heading(nodes, x, y))); ways.setdefault(nodes[-1], []).append((k, heading(nodes[::-1], x, y)))
        # other pieces at a joint (crowns, vessels between the beds that run in the plane) count as ways as well
        other = {}
        for i in np.flatnonzero(keep & ~((bed == 3) & (role == 7)) & (A != B)).tolist():
            for q, w in ((A[i], B[i]), (B[i], A[i])):
                if q in ways: d = np.hypot(x[w] - x[q], y[w] - y[q]) + 1e-12; other.setdefault(q, []).append((-1 - i, ((x[w] - x[q]) / d, (y[w] - y[q]) / d) if d > .004 else (0.0, 0.0)))
        branch = np.zeros((len(got), 2), bool)
        for q, w in ways.items():
            w = w + other.get(q, [])
            if len(w) < 3: continue
            best, pair = 2.0, None
            for a in range(len(w)):
                for b in range(a):
                    c = w[a][1][0] * w[b][1][0] + w[a][1][1] * w[b][1][1]
                    if c < best: best, pair = c, (w[a][0], w[b][0])
            for k, _d in w:
                if k >= 0 and k not in pair: branch[k, 0 if got[k][1][0] == q else 1] = True
        long = np.array([np.hypot(np.diff(x[nodes]), np.diff(y[nodes])).sum() for _w, nodes in got]); rung = np.flatnonzero(branch.all(1) & (long < most / 1000)); rung = rung[np.argsort(long[rung])]; gone = 0
        for k in rung.tolist():
            way, nodes = got[k]; a, b = nodes[0], nodes[-1]
            if way[0] in kept_for_good or deg[a] < 3 or deg[b] < 3 or a == b: continue
            if near > 0 and min(np.hypot(x[a], y[a]), np.hypot(x[b], y[b])) < near / 1000: continue
            if rng.random() > share: kept_for_good.add(way[0]); continue
            keep[way] = False; deg[a] -= 1; deg[b] -= 1; gone += 1
        said.append((len(got), len(rung), gone))
    sg = sg[keep].reset_index(drop=True); more = {}
    if wave > 0:
        from net_smooth import smoothed
        k = 1 - np.cos(2 * np.pi * .012 / (wave / 1000)); mu = 1 / (2 - k); top = max((1 - .5 * q) * (1 + mu * q) for q in np.linspace(0, k, 50)); nd, sg, more = smoothed(nd, sg, wave / 1000, max(int(np.log(1.3) / np.log(top)), 3))  # no more rounds than let a long wave grow by 1.3
    pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl.tmp", "wb")); os.replace(f"{out}/pk_{e}.pkl.tmp", f"{out}/pk_{e}.pkl"); print(e, "links, rungs, taken by round", said, {k: round(v, 1) for k, v in more.items()}, flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; share, most, rounds = float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]); wave = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0; near = float(sys.argv[8]) if len(sys.argv) > 8 else 0.0; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, share, most, rounds, wave, near) for e in eyes.split(",")], chunksize=1)
