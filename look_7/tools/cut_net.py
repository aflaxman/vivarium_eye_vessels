"""cut_net.py IN_PATTERN OUT EYES OP[+OP...] ... : networks with parts taken out, to see what closes the net in a deep picture (trials for pictures only: no such network is whole). Ops:
nobed2: no intermediate capillaries; sideK: at every joint of beds 2 and 3 the branch that does not go straight on loses its first K um; tieK: strands between two joints shorter than K um go;
twigK: strands from a joint to an open end shorter than K um go; halfK: of the ties shorter than K um the ones that go are drawn by a coin (hash of the strand). OUT/<ops>/pk_EYE.pkl"""
import os, pickle, re, sys
import numpy as np
from multiprocessing import Pool


def strands(x, y, a, b, use):
    """Paths between joints and ends of the pieces `use` (indices): list of (nodes, pieces)."""
    n = len(x); deg = np.bincount(np.r_[a[use], b[use]], minlength=n); order = np.argsort(np.r_[a[use], b[use]], kind="stable"); at = np.r_[a[use], b[use]][order]; piece = np.r_[use, use][order]; first = np.searchsorted(at, np.arange(n + 1)); done = np.zeros(a.size, bool); out = []
    def walk(s, p):
        nodes, pieces = [s], []
        while True:
            done[p] = True; pieces.append(p); e = b[p] if a[p] == nodes[-1] else a[p]; nodes.append(e)
            if deg[e] != 2 or e == s: return nodes, pieces
            q = [k for k in piece[first[e]:first[e + 1]] if not done[k]]
            if not q: return nodes, pieces
            p = q[0]
    for s in np.flatnonzero((deg != 2) & (deg > 0)):
        for p in piece[first[s]:first[s + 1]]:
            if not done[p]: out.append(walk(s, p))
    for p in use:
        if not done[p]: out.append(walk(a[p], p))
    return out, deg


def cut(net, ops):
    nd, sg, meta, grid = net; x, y = nd.x.to_numpy() * 1000, nd.y.to_numpy() * 1000; a, b = sg.a.to_numpy(), sg.b.to_numpy(); bed, role = sg.bed.to_numpy(), sg.role.to_numpy(); gone = np.zeros(len(sg), bool); say = {}
    for op in ops:
        if op == "nobed2": gone |= (bed == 2) & (role == 7); continue
        what, k = re.match(r"([a-z]+)([\d.]+)", op).groups(); k = float(k)
        for which in (3, 2):
            use = np.flatnonzero((bed == which) & np.isin(role, (3, 7)) & ~gone); S, deg = strands(x, y, a, b, use); size = [np.hypot(np.diff(x[n]), np.diff(y[n])) for n, _ in S]; long = np.array([s.sum() for s in size])
            say[f"{op} bed {which}"] = (len(S), round(float(long.mean()), 1))
            if what in ("tie", "twig", "half"):
                for (n, p), l in zip(S, long):
                    ends = sorted((deg[n[0]], deg[n[-1]])); is_tie = ends[0] >= 3; is_twig = ends[0] == 1 and ends[1] >= 3
                    if l < k and ((what == "tie" and is_tie) or (what == "twig" and is_twig) or (what == "half" and is_tie and (int(min(p)) * 2654435761 % 2 ** 32) < 2 ** 31)): gone[p] = True
            if what == "side":
                at = {}
                for i, ((n, p), s) in enumerate(zip(S, size)):
                    for e in (0, 1):
                        nn, ss = (n, s) if e == 0 else (n[::-1], s[::-1])
                        if deg[nn[0]] < 3: continue
                        j = min(int(np.searchsorted(np.cumsum(ss), 25.0)) + 1, len(nn) - 1); d = np.array([x[nn[j]] - x[nn[0]], y[nn[j]] - y[nn[0]]]); at.setdefault(nn[0], []).append((i, e, d / max(np.hypot(*d), 1e-9)))
                for node, arms in at.items():
                    if len(arms) < 3: continue
                    best = min(((float(arms[i][2] @ arms[j][2]), i, j) for i in range(len(arms)) for j in range(i)), key=lambda t: t[0])
                    for q, (i, e, _) in enumerate(arms):
                        if q in best[1:]: continue
                        n, p = S[i]; p = p if e == 0 else p[::-1]; s = size[i] if e == 0 else size[i][::-1]; far = np.r_[0, np.cumsum(s)[:-1]]
                        for pp, f in zip(p, far):
                            if f < k: gone[pp] = True
    return (nd, sg[~gone].reset_index(drop=True), meta, grid), say


def one(job):
    e, pattern, out, versions = job; net = pickle.load(open(pattern.replace("*", str(e)), "rb"))
    for v in versions:
        os.makedirs(f"{out}/{v}", exist_ok=True); new, say = cut(net, [] if v == "asis" else v.split("+")); pickle.dump(new, open(f"{out}/{v}/pk_{e}.pkl", "wb")); print(e, v, len(net[1]) - len(new[1]), "pieces out", say, flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, sys.argv[4:]) for e in eyes.split(",")], chunksize=1)
