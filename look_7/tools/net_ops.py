"""net_ops.py IN_PATTERN OUT EYES NAME=OP[+OP]... : the deepest bed of finished networks, changed by hand to try what a rule might do (a trial of looks, never a network of the package).
IN_PATTERN has * for the eye; OUT/NAME/pk_EYE.pkl. Ops, in the order given:
 smoothK  the course of every line smoothed over K um (sigma along the line; at a joint the two arms that are straightest go on into each other); feet and ends stay
 tieK     ties (strands from joint to joint) shorter than K um go, the shortest first, as long as both ends keep two arms
 lotK     so do K percent of the ties of any length, by lot
 twigK    strands from a joint to an open end shorter than K um go
 lineK    lumens of whole lines (strands that go straight on into each other) times exp(K/100 z)
 wideK    all lumens of the bed times K/100
 bed2     the ops after it are done to the intermediate bed as well
 nobed2   the capillaries of the intermediate bed go;  farK  its lumens times K/100
 glowM_S  new lumens for the capillaries of the beds taken together: exp(normal) about M um with a spread of S/100, smooth along the network (half of the variance over 30 um, half over 200 um; ends that
          lie within 8 um of each other count as joined); glowM_S_L_W: over L um alone with a share W/100 and the rest over 30 um. The crowns' lumens are multiplied by the same field about 1
 evenM    all lumens of the capillaries of the beds M um
JOBS processes."""
import os, pickle, re, sys
import numpy as np
from multiprocessing import Pool
sys.path[:0] = ["SCRATCH/tools_real"]
from cut_net import strands
UM = 1000.0


def ends_of(S, size, x, y, deg):
    """The strands that begin at every joint: node -> [(strand, end, direction over 25 um)]."""
    at = {}
    for i, ((n, p), s) in enumerate(zip(S, size)):
        for e in (0, 1):
            nn, ss = (n, s) if e == 0 else (n[::-1], s[::-1])
            if deg[nn[0]] < 3: continue
            j = min(int(np.searchsorted(np.cumsum(ss), 25.0)) + 1, len(nn) - 1); d = np.array([x[nn[j]] - x[nn[0]], y[nn[j]] - y[nn[0]]]); at.setdefault(int(nn[0]), []).append((i, e, d / max(np.hypot(*d), 1e-9)))
    return at


def pairs_of(at):
    """At every joint the two arms that go straightest into each other: node -> ((strand, end), (strand, end))."""
    out = {}
    for node, arms in at.items():
        if len(arms) < 2: continue
        q, i, j = min((float(arms[i][2] @ arms[j][2]), i, j) for i in range(len(arms)) for j in range(i))
        if q < -0.5: out[node] = (arms[i][:2], arms[j][:2])
    return out


def network_noise(x, y, a, b, long, rng):
    """White noise smoothed along the network over the distance long (um): one value a node, normal with the variance 1."""
    from scipy import sparse
    from scipy.sparse.linalg import splu
    from scipy.spatial import cKDTree
    from scipy.special import ndtri
    used = np.unique(np.r_[a, b]); at = np.full(len(x), -1); at[used] = np.arange(len(used)); i, j = at[a], at[b]; L = np.maximum(np.hypot(x[a] - x[b], y[a] - y[b]), 0.5); mass = np.bincount(np.r_[i, j], np.r_[L, L] / 2, len(used))
    deg = np.bincount(np.r_[i, j], minlength=len(used)); tips = np.flatnonzero(deg == 1); near = np.array(sorted(cKDTree(np.c_[x[used[tips]], y[used[tips]]]).query_pairs(8.0))).reshape(-1, 2); i, j, w = np.r_[i, tips[near[:, 0]]], np.r_[j, tips[near[:, 1]]], np.r_[1 / L, np.full(len(near), 0.5)]
    K = sparse.coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])), shape=(len(used),) * 2).tocsc(); u = splu((sparse.diags(mass) + long ** 2 * K).tocsc()).solve(np.sqrt(mass) * rng.normal(size=len(used)))
    out = np.zeros(len(x)); out[used] = ndtri((np.argsort(np.argsort(u)) + 0.5) / len(u)); return out


def change(net, ops, eye):
    nd, sg, meta, grid = net; x, y = nd.x.to_numpy(float) * UM, nd.y.to_numpy(float) * UM; a, b = sg.a.to_numpy(), sg.b.to_numpy(); bed, role = sg.bed.to_numpy(), sg.role.to_numpy(); radius = sg.radius.to_numpy(float).copy(); gone = np.zeros(len(sg), bool); beds = [3]; say = {}; rng = np.random.default_rng([77, eye]); n = len(x)
    held = np.zeros(n, bool); other = ~((np.isin(bed, (2, 3))) & np.isin(role, (3, 7))); held[a[other]] = held[b[other]] = True  # feet, risers and whatever belongs to something else stay where they are
    for op in ops:
        if op == "bed2": beds = [3, 2]; continue
        if op == "nobed2": gone |= (bed == 2) & (role == 7); continue
        if op.startswith("far"): radius[(bed == 2) & (role == 7)] *= float(op[3:]) / 100; continue
        if op.startswith("glow") or op.startswith("even"):
            m = np.isin(bed, beds) & np.isin(role, (3, 7)) & ~gone; fine = m & (role == 7); g = [float(q) for q in op[4:].split("_")]
            if op.startswith("even"): radius[fine] = g[0] / 2000; continue
            long, share = (g[2], g[3] / 100) if len(g) > 2 else (200.0, 0.5); z = np.sqrt(share) * network_noise(x, y, a[m], b[m], long, rng) + np.sqrt(1 - share) * network_noise(x, y, a[m], b[m], 30.0, rng); q = (z[a] + z[b]) / 2; q = q / q[fine].std()
            radius[fine] = g[0] / 2000 * np.exp(g[1] / 100 * q[fine]); crown = m & (role == 3); radius[crown] *= np.exp(g[1] / 100 * q[crown]); say[op] = [round(float(v), 1) for v in np.percentile(2000 * radius[fine], (5, 50, 95))]; continue
        what, k = re.match(r"([a-z]+)([\d.]+)", op).groups(); k = float(k)
        for which in beds:
            mine = (bed == which) & np.isin(role, (3, 7))
            if what == "wide": radius[mine] *= k / 100; continue
            if what in ("tie", "lot", "twig"):
                for turn in range(3 if what != "lot" else 1):
                    use = np.flatnonzero(mine & ~gone); S, deg = strands(x, y, a, b, use); size = np.array([np.hypot(np.diff(x[m]), np.diff(y[m])).sum() for m, _ in S]); alive = deg.copy(); out = 0
                    for i in np.argsort(size):
                        m, p = S[i]; u, v = m[0], m[-1]
                        if what == "twig":
                            if size[i] < k and min(deg[u], deg[v]) == 1 and max(deg[u], deg[v]) >= 3 and not (held[u] and held[v]) and not held[u if deg[u] == 1 else v]: gone[p] = True; out += 1
                            continue
                        if u == v or min(alive[u], alive[v]) < 3: continue
                        if (what == "tie" and size[i] < k) or (what == "lot" and rng.random() < k / 100): gone[p] = True; alive[u] -= 1; alive[v] -= 1; out += 1
                    say[f"{op} bed {which} turn {turn}"] = (len(S), out)
                    if not out: break
                continue
            use = np.flatnonzero(mine & ~gone); S, deg = strands(x, y, a, b, use); size = [np.hypot(np.diff(x[m]), np.diff(y[m])) for m, _ in S]; at = ends_of(S, size, x, y, deg); go = pairs_of(at)
            if what == "line":
                up = list(range(len(S)))
                def top(i):
                    while up[i] != i: up[i] = up[up[i]]; i = up[i]
                    return i
                for (i, _), (j, _) in go.values(): up[top(i)] = top(j)
                z = rng.normal(size=len(S))
                for i, (m, p) in enumerate(S): radius[p] *= np.exp(k / 100 * z[top(i)] - (k / 100) ** 2)
            if what == "smooth":
                one, two = np.full(n, -1), np.full(n, -1)
                for (m, p) in S:
                    m = np.asarray(m)
                    if m[0] == m[-1]: continue
                    one[m[1:-1]], two[m[1:-1]] = m[:-2], m[2:]
                for node, ((i, e), (j, f)) in go.items():
                    p, q = S[i][0], S[j][0]; one[node], two[node] = (p[1] if e == 0 else p[-2]), (q[1] if f == 0 else q[-2])
                free = np.flatnonzero((one >= 0) & (two >= 0) & ~held); step = np.median(np.concatenate(size)); lam = 0.5; times = int(np.ceil((k / step) ** 2 / lam))  # sigma^2 = times x lam x step^2
                for _ in range(times): x[free] += lam * (0.5 * (x[one[free]] + x[two[free]]) - x[free]); y[free] += lam * (0.5 * (y[one[free]] + y[two[free]]) - y[free])
                say[f"{op} bed {which}"] = (len(free), round(float(step), 1), times)
    nd = nd.copy(); nd["x"], nd["y"] = (x / UM).astype(nd.x.dtype), (y / UM).astype(nd.y.dtype); sg = sg.copy(); sg["radius"] = radius.astype(sg.radius.dtype); return (nd, sg[~gone].reset_index(drop=True), meta, grid), say


def one(job):
    e, pattern, out, versions = job; net = pickle.load(open(pattern.replace("*", str(e)), "rb"))
    for v in versions:
        name, ops = v.split("="); os.makedirs(f"{out}/{name}", exist_ok=True); new, say = change(net, [o for o in ops.split("+") if o], e); f = f"{out}/{name}/pk_{e}.pkl"; pickle.dump(new, open(f + ".tmp", "wb")); os.replace(f + ".tmp", f); print(e, name, len(net[1]) - len(new[1]), "pieces out", say, flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, sys.argv[4:]) for e in eyes.split(",")], chunksize=1)
