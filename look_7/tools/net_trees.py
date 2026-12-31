"""net_trees.py IN_PATTERN OUT EYES PARAMS.json : finished networks whose deep bed is laid anew as small venule trees, one about the foot of every collecting venule. Points that want a vessel are strewn over the tissue, each belongs to the foot whose territory it lies in, and every tree
grows step by step towards the points that are nearest to it (Runions et al. 2005, open venation): arms that gather at the foot, twigs that join at sharp angles, ends that stop where the ground of a tree ends. Lumens by the law of Murray from the ends down. Capillaries and crowns of the deep bed of the given network go,
and those that come down to it from the bed above. A trial on finished networks (pickles). PARAMS (mm, unless said): see P below; "jobs" by env JOBS."""
import json, os, pickle, sys
import numpy as np
from multiprocessing import Pool
from scipy.interpolate import NearestNDInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

P = dict(pitch=.036, keep=(.35, 1.0), keep_over=.5, strength_sd=.25, warp=(.05, .3), arms=(4, 9), arm=.03, trunk_share=.5, trunk=(.08, .30), trunk_bend=.5, step=.010, reach=.16, kill=.022, outward=.35, onward=.35, stray=.25, rim=(.25, .20), tip_um=4.2, tip_sd=.15, law=3.0, most_um=14.0, trunk_least_um=9.0,
         smooth=6, wriggle=((.006, .085), (.010, .22)), link_share=.12, link_mm=.032, room=.6, fall=0.0, least_twig=.03, more_feet=0.0, more_strength=.7)


def noise(rng, box, over, step=.01):
    """A smooth normal field over a box (x0, x1, y0, y1), features of ``over`` mm (the width of the Gauss is a quarter of it), as a function of places."""
    x0, x1, y0, y1 = box; n = (int((y1 - y0) / step) + 3, int((x1 - x0) / step) + 3); f = gaussian_filter(rng.standard_normal(n), over / 4 / step, mode="wrap"); f = (f - f.mean()) / f.std()
    return lambda x, y: map_coordinates(f, [(np.atleast_1d(y) - y0) / step, (np.atleast_1d(x) - x0) / step], order=1, mode="nearest")


def trees(hx, hy, box, rim_away, p, rng):
    """Nodes x, y, parent (-1 at a foot), tree. ``rim_away(x, y)``: mm outside the rim of the dark middle."""
    x0, x1, y0, y1 = box; hx, hy = np.asarray(hx, float), np.asarray(hy, float); given = len(hx)
    if p["more_feet"] > 0:  # further feet, weaker ones, wherever none is nearer than more_feet
        g = p["more_feet"] / 2.5; u, v = np.meshgrid(np.arange(x0, x1, g), np.arange(y0, y1, g)); u, v = (w.ravel() + g * rng.random(w.size) for w in (u, v)); hold = rim_away(u, v) > .06; u, v = u[hold], v[hold]
        for i in rng.permutation(len(u)):
            if len(hx) == 0 or np.hypot(hx - u[i], hy - v[i]).min() > p["more_feet"] * rng.uniform(.85, 1.25): hx, hy = np.r_[hx, u[i]], np.r_[hy, v[i]]
    q = p["pitch"]; gx, gy = np.meshgrid(np.arange(x0, x1, q), np.arange(y0, y1, q)); ax, ay = (g.ravel() + q * rng.random(g.size) for g in (gx, gy))
    many = noise(rng, box, p["keep_over"]); from scipy.special import ndtr
    u = ndtr(many(ax, ay)); share = p["keep"][0] + (p["keep"][1] - p["keep"][0]) * u; away = rim_away(ax, ay); share = share * np.clip(p["rim"][0] + (1 - p["rim"][0]) * away / p["rim"][1], 0, 1) * (away > 0)
    ok = rng.random(len(ax)) < share; ax, ay = ax[ok], ay[ok]; s = np.exp(p["strength_sd"] * rng.standard_normal(len(hx))) * np.where(np.arange(len(hx)) < given, 1.0, p["more_strength"]); wx, wy = noise(rng, box, p["warp"][1]), noise(rng, box, p["warp"][1])
    bx, by = ax + p["warp"][0] * wx(ax, ay), ay + p["warp"][0] * wy(ax, ay); k = min(8, len(hx)); d, i = cKDTree(np.c_[hx, hy]).query(np.c_[bx, by], k); of = i[np.arange(len(bx)), np.argmin(d / s[i], 1)]
    X, Y, parent, tree, DX, DY = [], [], [], [], [], []

    def put(x, y, up, t, dx, dy): X.append(x); Y.append(y); parent.append(up); tree.append(t); DX.append(dx); DY.append(dy); return len(X) - 1
    trunk = []
    for t in range(len(hx)):
        root = put(hx[t], hy[t], -1, t, 0.0, 0.0); from_ = [root]
        if rng.random() < p["trunk_share"]:
            mine = of == t; a = rng.uniform(0, 2 * np.pi)
            if mine.sum() > 5: a = np.arctan2((ay[mine] - hy[t]).mean(), (ax[mine] - hx[t]).mean()) + rng.normal(0, .5)
            long = rng.uniform(*p["trunk"]) * min(1.4, s[t]); bend = rng.normal(0, p["trunk_bend"]) / max(long, .05); here, m = root, int(long / p["step"])
            for _ in range(m):
                a += bend * p["step"] + rng.normal(0, .10); nx, ny = X[here] + p["step"] * np.cos(a), Y[here] + p["step"] * np.sin(a)
                if rim_away(nx, ny) < .02: break
                here = put(nx, ny, here, t, np.cos(a), np.sin(a)); trunk.append(here); from_.append(here)
            starts = [here] * 3 + [root] * 2; angles = [a, a + rng.uniform(.4, .9), a - rng.uniform(.4, .9), a + np.pi + rng.normal(0, .5), a + np.pi + rng.choice([-1, 1]) * rng.uniform(.6, 1.2)]
        else:
            n = rng.integers(p["arms"][0], p["arms"][1] + 1); turn = rng.uniform(0, 2 * np.pi); angles = (turn + 2 * np.pi * (np.arange(n) + rng.uniform(-.35, .35, n)) / n).tolist(); starts = [root] * n
        for g, a in zip(starts, angles):
            here = g
            for _ in range(int(p["arm"] / p["step"])): here = put(X[here] + p["step"] * np.cos(a), Y[here] + p["step"] * np.sin(a), here, t, np.cos(a), np.sin(a))
    alive = np.ones(len(ax), bool); children = {}; far = 10.0
    d, _ = cKDTree(np.c_[X, Y, far * np.array(tree)]).query(np.c_[ax, ay, far * of]); alive &= d > p["kill"]
    for turn in range(400):
        if not alive.any(): break
        N = np.c_[X, Y]; T = np.array(tree); live = np.flatnonzero(alive); d, i = cKDTree(np.c_[N, far * T]).query(np.c_[ax[live], ay[live], far * of[live]]); near = d < p["reach"]
        if not near.any(): break
        live, i = live[near], i[near]; vx, vy = ax[live] - N[i, 0], ay[live] - N[i, 1]; l = np.hypot(vx, vy); vx, vy = vx / l, vy / l; who, back = np.unique(i, return_inverse=True); sx, sy = np.bincount(back, vx), np.bincount(back, vy); l = np.maximum(np.hypot(sx, sy), 1e-9); sx, sy = sx / l, sy / l
        ox, oy = N[who, 0] - np.asarray(hx)[T[who]], N[who, 1] - np.asarray(hy)[T[who]]; l = np.maximum(np.hypot(ox, oy), 1e-9); w = p["outward"] * np.minimum(l / .05, 1); D = np.c_[np.array(DX)[who], np.array(DY)[who]]
        fresh = np.array([children.get(int(g), 0) == 0 for g in who]); z = rng.normal(0, p["stray"], len(who)); gx_, gy_ = sx + w * ox / l + p["onward"] * D[:, 0] * fresh, sy + w * oy / l + p["onward"] * D[:, 1] * fresh; a = np.arctan2(gy_, gx_) + z
        nx, ny = N[who, 0] + p["step"] * np.cos(a), N[who, 1] + p["step"] * np.sin(a); clear, _ = cKDTree(np.c_[N, far * T]).query(np.c_[nx, ny, far * T[who]]); good = (clear > p["room"] * p["step"]) & np.array([children.get(int(g), 0) < 2 or parent[int(g)] < 0 for g in who]) & (rim_away(nx, ny) > 0)
        if not good.any(): break
        for g, xx, yy, aa in zip(who[good], nx[good], ny[good], a[good]): put(xx, yy, int(g), int(T[g]), np.cos(aa), np.sin(aa)); children[int(g)] = children.get(int(g), 0) + 1
        d, _ = cKDTree(np.c_[nx[good], ny[good], far * T[who][good]]).query(np.c_[ax, ay, far * of]); alive &= d > p["kill"]
    X, Y, parent, tree = np.array(X), np.array(Y), np.array(parent), np.array(tree); on = np.zeros(len(X), bool); on[np.array(trunk, int)] = True; stay = np.ones(len(X), bool)
    kids = np.bincount(parent[parent >= 0], minlength=len(X))  # an end piece shorter than least_twig goes
    for i in np.flatnonzero(kids == 0).tolist():
        way, j = [], i
        while parent[j] >= 0 and kids[j] <= 1 and not on[j]: way.append(j); j = parent[j]
        if parent[i] >= 0 and len(way) * p["step"] < p["least_twig"]: stay[way] = False; kids[j] -= 1
    new = np.cumsum(stay) - 1; up = np.where(parent[stay] >= 0, new[parent[stay]], -1)
    return X[stay], Y[stay], up, tree[stay], np.flatnonzero(on[stay]), turn, hx, hy


def one(job):
    e, pattern, out, p = job; p = {**P, **p}; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); import pandas as pd
    x, y, z = (nd[c].to_numpy(float) for c in ("x", "y", "depth")); a, b, role, bed = (sg[c].to_numpy() for c in ("a", "b", "role", "bed")); cx, cy = meta["field"]["centre"]; up, deep = np.zeros(len(nd), bool), np.zeros(len(nd), bool); m = np.isin(role, (5, 6)); up[a[m]] = up[b[m]] = True; m = bed == 3; deep[a[m]] = deep[b[m]] = True
    feet = np.flatnonzero(up & deep); used = np.flatnonzero(deep); half = meta["field"]["side"] / 2 + meta["field"]["margin"] - .005; box = (cx - half, cx + half, cy - half, cy + half); feet = feet[(x[feet] > box[0]) & (x[feet] < box[1]) & (y[feet] > box[2]) & (y[feet] < box[3])]; rng = np.random.default_rng([int(e), 4101, int(p.get("seed", 0))])
    r, t = np.hypot(x[used], y[used]), np.arctan2(y[used], x[used]); n = 72; near = r < 1.4; k = ((t + np.pi) / (2 * np.pi) * n).astype(int) % n  # the rim of the deep bed by direction about the fovea (the origin)
    edge = np.array([np.quantile(r[near & ((k - j) % n <= 1)], .02) if (near & ((k - j) % n <= 1)).sum() > 20 else np.nan for j in range(n)]); edge = np.where(np.isfinite(edge), edge, np.nanmedian(edge))
    for _ in range(3): edge = (np.roll(edge, 1) + 2 * edge + np.roll(edge, -1)) / 4
    rough = noise(rng, box, .12); rim_away = lambda u, v: np.hypot(u, v) - np.interp((np.arctan2(v, u) + np.pi) / (2 * np.pi) * n, np.arange(-1, n + 1) + .5, np.r_[edge[-1], edge, edge[0]]) - .03 * rough(u, v)
    keep_foot = rim_away(x[feet], y[feet]) > -.02; feet = feet[keep_foot]; X, Y, up_, tree, trunk, turns, hx, hy = trees(x[feet], y[feet], box, rim_away, p, rng); N = len(X); main = np.full(N, -1)
    # what hangs on every node: children stand after their parents
    tips = np.ones(N, bool); tips[up_[up_ >= 0]] = False; own = np.where(tips, (p["tip_um"] * np.exp(p["tip_sd"] * rng.standard_normal(N))) ** p["law"], 0.0); total = own.copy(); count = tips.astype(float)
    for i in range(N - 1, -1, -1):
        if up_[i] >= 0: total[up_[i]] += total[i]; count[up_[i]] += count[i]
    best = np.zeros(N)
    for i in range(N):
        j = up_[i]
        if j >= 0 and total[i] > best[j]: best[j] = total[i]; main[j] = i
    lumen = total ** (1 / p["law"]); on = np.zeros(N, bool); on[trunk] = True; lumen[on] = np.maximum(lumen[on], p["trunk_least_um"]); lumen = np.minimum(lumen, p["most_um"])
    for _ in range(int(p["smooth"])):  # along the vessel that goes on
        m = (up_ >= 0) & (main >= 0); X2, Y2 = X.copy(), Y.copy(); X2[m] = .5 * X[m] + .25 * (X[up_[m]] + X[main[m]]); Y2[m] = .5 * Y[m] + .25 * (Y[up_[m]] + Y[main[m]]); X, Y = X2, Y2
    dx, dy = np.zeros(N), np.zeros(N)
    for amp, over in p["wriggle"]: f, g = noise(rng, box, over), noise(rng, box, over); dx += amp * f(X, Y); dy += amp * g(X, Y)
    roots = up_ < 0; X = np.where(roots, X, X + dx); Y = np.where(roots, Y, Y + dy)
    # a few ends reach a neighbour
    link = []; T = cKDTree(np.c_[X, Y]); ends = np.flatnonzero(tips & (up_ >= 0)); chosen = ends[rng.random(len(ends)) < p["link_share"]]
    for i in chosen:
        near = [j for j in T.query_ball_point((X[i], Y[i]), p["link_mm"]) if tree[j] != tree[i] or abs(j - i) > 30]
        if near: j = min(near, key=lambda j: np.hypot(X[j] - X[i], Y[j] - Y[i])); link.append((i, j))
    depth = NearestNDInterpolator(np.c_[x[used], y[used]], z[used])(X, Y); ours = tree[roots] < len(feet); depth[np.flatnonzero(roots)[ours]] = z[feet[tree[roots][ours]]]
    for _ in range(12): m = up_ >= 0; depth2 = depth.copy(); np.add.at(depth2, up_[m], 0.0); depth[m] = .5 * depth[m] + .5 * depth[up_[m]]
    mid = np.median(z[np.unique(np.r_[a[bed == 2], b[bed == 2]])]) if (bed == 2).any() else 0; below = (z[a] + z[b]) / 2 > mid + .008; gone = (bed == 3) | ((role == 11) & (below | deep[a] | deep[b])); rest = sg[~gone]; n0 = len(nd); at = np.where(roots & (tree < len(feet)), feet[np.minimum(tree, len(feet) - 1)], n0 + np.arange(N))
    more = pd.DataFrame({"x": X, "y": Y, "depth": depth, "pressure": np.nan, "tree_node": -1}, index=np.arange(n0, n0 + N)); more.index.name = nd.index.name; c = np.flatnonzero(up_ >= 0); A, B, R = at[up_[c]], at[c], lumen[c] / 2000
    if link: q = np.array(link); A, B, R = np.r_[A, at[q[:, 0]]], np.r_[B, at[q[:, 1]]], np.r_[R, np.full(len(q), p["tip_um"] / 2000)]
    first = main[up_[c]] == c; strand = np.arange(N); 
    for i in range(N):
        j = up_[i]
        if j >= 0 and main[j] == i: strand[i] = strand[j]
    new = pd.DataFrame({"a": A, "b": B, "radius": R}); new["kind"], new["bed"], new["role"] = 3, 3, 7; new["flow"], new["speed"] = np.nan, np.nan; new["strand"] = np.r_[strand[c], np.arange(len(link)) + N] + 10**12; new["pathway"], new["tree_segment"] = -1, -1; new = new[sg.columns].astype(sg.dtypes.to_dict())
    sg2 = pd.concat([rest, new], ignore_index=True); nd2 = pd.concat([nd, more]).astype(nd.dtypes.to_dict()); pickle.dump((nd2, sg2, meta, grid), open(f"{out}/pk_{e}.pkl.tmp", "wb")); os.replace(f"{out}/pk_{e}.pkl.tmp", f"{out}/pk_{e}.pkl")
    inside = (abs(X - cx) < 1.5) & (abs(Y - cy) < 1.5); L = np.hypot(X[c] - X[up_[c]], Y[c] - Y[up_[c]]); area = 9 - np.pi * np.median(edge) ** 2; kids = np.bincount(up_[c], minlength=N); f = inside & ~roots
    print(e, "feet", len(feet), "and", len(hx) - len(feet), "turns", turns, "mm/mm2 %.1f" % (L[inside[c]].sum() / area), "joints %.0f ends %.0f a mm2" % ((kids[f] > 1).sum() / area, tips[f].sum() / area), "arms at a foot", np.percentile(kids[roots], [10, 50, 90]).tolist(), "lumen 5 50 95:", np.round(np.percentile(lumen[inside], [5, 50, 95]), 1).tolist(), "links", len(link), flush=True)


if __name__ == "__main__":
    pattern, out, eyes, params = sys.argv[1:5]; os.makedirs(out, exist_ok=True); p = json.loads(params) if params.startswith("{") else json.load(open(params)); jobs = [(int(e), pattern, out, p) for e in eyes.split(",")]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, jobs, chunksize=1)
