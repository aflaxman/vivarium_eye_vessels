"""bends.py NAME=PATTERN ... : the lines of a deep picture followed below the pixel, outside .75 mm: how they turn and how their brightness runs.
The picture four times finer (cubic), under a Gaussian of SOFT px (env, default .7); crests of the Hessian where the crest is clear; chains of crest points 2.5 um apart, smoothed over 5 um.
Rows: length of a chain (by length), turning per 20 um (mean of |turn|, rms, kurtosis), likeness of the turning at 20, 40, 60, 90 um (arcs +, zigzag -), share of corners (> 40 degrees within 25 um) a mm, side stubs a mm (chains of 12 to 40 um that end at another chain),
brightness along the chain over its mean within 100 um: sd at 20-40, 40-80, 80-160 um, skewness of the short part, bright beads a mm, width of the crest (from the curvature)."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
F = 4; UM = 10.0 / F; SOFT = float(os.environ.get("SOFT", .7)); CLEAR = float(os.environ.get("CLEAR", .25)); LEAVE = ("good062", "good074", "good077", "good053", "good068")


def chains(a):
    b = nd.zoom(a, F, order=3, mode="nearest", grid_mode=True); s = SOFT * F; g = lambda o: nd.gaussian_filter(b, s, order=o, mode="nearest") * s ** sum(o)
    v = g((0, 0)); dx, dy, xx, yy, xy = g((0, 1)), g((1, 0)), g((0, 2)), g((2, 0)), g((1, 1)); root = np.sqrt(((xx - yy) / 2) ** 2 + xy ** 2); low = (xx + yy) / 2 - root; th = 0.5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2   # direction of the eigenvector of low (across the line)
    nx, ny = np.cos(th), np.sin(th); t = -(dx * nx + dy * ny) / np.where(np.abs(low) < 1e-6, -1e-6, low) * s * 1.0
    crest = (low < 0) & (np.abs(t) <= 0.75); level = np.median(a[a > 20]) if (a > 20).any() else 1.0; crest &= -low > CLEAR * level * .5
    return v, crest, nx, ny, t, -low


def follow(crest, nx, ny, strong):
    from skimage.morphology import skeletonize
    sk = skeletonize(crest); n = nd.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1; rows, cols = np.nonzero(sk); index = -np.ones(sk.shape, int); index[rows, cols] = np.arange(len(rows)); deg = n[rows, cols]
    nb = [[] for _ in rows]
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr or dc:
                r, c = rows + dr, cols + dc; ok = (r >= 0) & (r < sk.shape[0]) & (c >= 0) & (c < sk.shape[1]); j = np.where(ok, index[np.clip(r, 0, sk.shape[0] - 1), np.clip(c, 0, sk.shape[1] - 1)], -1)
                for i in np.nonzero(j >= 0)[0]: nb[i].append(j[i])
    seen = np.zeros(len(rows), bool); out = []; special = deg != 2
    def walk(i, k):
        path = [i, k]
        while not special[path[-1]]:
            nx_ = [m for m in nb[path[-1]] if m != path[-2] and m not in path[-4:]]
            if not nx_ or seen[nx_[0]] and not special[nx_[0]]: break
            path.append(nx_[0])
            if len(path) > 4000: break
        for m in path[1:-1]: seen[m] = True
        return path
    for i in np.nonzero(special)[0]:
        for k in nb[i]:
            if special[k]:
                if i < k: out.append([i, k])
            elif not seen[k]: out.append(walk(i, k))
    return rows, cols, deg, out


def joined(rows, cols, deg, paths):
    """chains through junctions: at every junction the two pieces that go on straightest become one"""
    ends = {}
    P = [np.array(p) for p in paths]; L = [len(p) for p in P]; keep = [k for k in range(len(P)) if L[k] >= 2]
    def way(p, at_start):
        q = p if at_start else p[::-1]; m = min(len(q) - 1, 8); return np.array([rows[q[m]] - rows[q[0]], cols[q[m]] - cols[q[0]]], float)
    for k in keep:
        for s in (True, False): ends.setdefault(int(P[k][0] if s else P[k][-1]), []).append((k, s))
    partner = {}
    # junction pixels cluster: merge by position within 1 pixel
    for node, E in ends.items():
        if len(E) < 2: continue
        best = []
        for x in range(len(E)):
            for y in range(x + 1, len(E)):
                u, w = way(P[E[x][0]], E[x][1]), way(P[E[y][0]], E[y][1]); c = -(u @ w) / max(np.hypot(*u) * np.hypot(*w), 1e-9); best.append((c, x, y))
        used = set()
        for c, x, y in sorted(best, reverse=True):
            if c > 0.3 and x not in used and y not in used: used |= {x, y}; partner[E[x]] = E[y]; partner[E[y]] = E[x]
    done, out = set(), []
    for k in keep:
        if k in done: continue
        start = (k, True); seen = {k}
        while start in partner and partner[start][0] not in seen: j = partner[start]; start = (j[0], not j[1]); seen.add(j[0])
        line, cur, got = [], start, set()
        while cur[0] not in got:
            p = P[cur[0]] if cur[1] else P[cur[0]][::-1]; line.extend(p if not line else p[1:]); got.add(cur[0]); far = (cur[0], not cur[1])
            if far not in partner: break
            cur = partner[far]
        done |= got; out.append(np.array(line))
    return out


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); v, crest, nx, ny, t, strong = chains(a); rows, cols, deg, paths = follow(crest, nx, ny, strong); lines = joined(rows, cols, deg, paths)
    mid = (a.shape[0] * F - 1) / 2; o = {}; T, C, B, W, Ls, stubs, total, corner, bead = [], [], [], [], [], 0, 0.0, 0, 0; cor = {l: [[], []] for l in (20, 40, 60, 90)}; bands = {b: [] for b in ("20-40", "40-80", "80-160")}; skew = []
    R, Q = rows + (t * ny)[rows, cols], cols + (t * nx)[rows, cols]
    for p in lines:
        r, c = R[p], Q[p]; far = np.hypot(rows[p] - mid, cols[p] - mid) * UM > 750; edge = (rows[p] > 16) & (rows[p] < a.shape[0] * F - 16) & (cols[p] > 16) & (cols[p] < a.shape[1] * F - 16)
        if (far & edge).mean() < .8: continue
        step = np.hypot(np.diff(r), np.diff(c)) * UM; length = step.sum(); total += length
        ends = (deg[p[0]] >= 3) + (deg[p[-1]] >= 3)
        if 10 <= length <= 40 and ends == 1: stubs += 1
        Ls.append(length)
        if length < 60: continue
        s = np.concatenate([[0], np.cumsum(step)]); g = np.arange(0, length, 2.5); r, c = np.interp(g, s, r) * UM, np.interp(g, s, c) * UM; r, c = (nd.gaussian_filter1d(q, 5 / 2.5, mode="nearest") for q in (r, c)); u = np.unwrap(np.arctan2(np.gradient(r), np.gradient(c))); u = u[3:-3]
        k = u[8:] - u[:-8]   # turning within 20 um
        T.append(k); z = np.degrees(np.abs(u[10:] - u[:-10])); big = z > 40; corner += (np.diff(np.concatenate([[0], big.astype(int)])) == 1).sum()
        for lag in cor:
            n = int(lag / 2.5)
            if len(k) > n + 4: cor[lag][0].append(k[n:] * k[:-n]); cor[lag][1].append(.5 * (k[n:] ** 2 + k[:-n] ** 2))
        b = np.interp(g, s, v[rows[p], cols[p]]); w = np.interp(g, s, strong[rows[p], cols[p]])
        if length >= 120:
            m = nd.gaussian_filter1d(b, 100 / 2.355 / 2.5, mode="reflect"); q = b / np.maximum(m, 1); f1 = q - nd.gaussian_filter1d(q, 40 / 2.5 / 5, mode="reflect"); f2 = nd.gaussian_filter1d(q, 40 / 2.5 / 5, mode="reflect") - nd.gaussian_filter1d(q, 80 / 2.5 / 5, mode="reflect"); f3 = nd.gaussian_filter1d(q, 80 / 2.5 / 5, mode="reflect") - nd.gaussian_filter1d(q, 160 / 2.5 / 5, mode="reflect")
            for n, x in zip(bands, (f1, f2, f3)): bands[n].append(x)
            peak = nd.maximum_filter1d(q, 13) == q; bead += (peak & (q > 1.35)).sum(); B.append(q)
    k = np.concatenate(T); o["length (by length)"] = float((np.square(Ls)).sum() / max(np.sum(Ls), 1)); o["lines mm/mm2"] = total / 1e3 / (9 - np.pi * .75 ** 2); o["mean |turn| 20 um"] = float(np.degrees(np.abs(k)).mean()); o["rms turn 20 um"] = float(np.degrees(np.sqrt((k ** 2).mean()))); o["kurtosis of turn"] = float((k ** 4).mean() / (k ** 2).mean() ** 2)
    for lag, (x, y) in cor.items(): o[f"likeness of turn {lag}"] = float(np.concatenate(x).sum() / np.concatenate(y).sum())
    mm = sum(len(x) for x in T) * 2.5 / 1e3; o["corners a mm"] = corner / mm; o["stubs a mm"] = stubs / (total / 1e3)
    for n in bands: o[f"brightness {n}"] = float(np.concatenate(bands[n]).std())
    q = np.concatenate(bands["20-40"]); o["skew 20-40"] = float((q ** 3).mean() / q.std() ** 3); q = np.concatenate(B); o["skew all"] = float(((q - q.mean()) ** 3).mean() / q.std() ** 3); o["beads a mm"] = bead / (len(q) * 2.5 / 1e3); o["5th centile"] = float(np.percentile(q, 5)); o["95th centile"] = float(np.percentile(q, 95))
    return o


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, _, p = a.partition("="); fam[n] = pool.map(one, [f for f in sorted(glob.glob(p)) if not any(k in f for k in LEAVE)], chunksize=2)
    names = list(fam); print(f"{'':22s}" + "".join(f"{n[:11]:>12s}" for n in names))
    for m in fam[names[0]][0]:
        base = np.array([o[m] for o in fam[names[0]]]); line = f"{m:22s}{base.mean():12.3f}"
        for n in names[1:]: x = np.array([o[m] for o in fam[n]]); line += f"{x.mean():7.3f}({(x.mean() - base.mean()) / base.std(ddof=1):+4.1f})"[:14].rjust(14)
        print(line + f"   sd {base.std(ddof=1):.3f}")
