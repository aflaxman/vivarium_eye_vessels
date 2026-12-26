"""drag_fix.py: how sharply the wide vessels turn, before the ironing and after it, by three rules: as it is; wide vessels keep their places; wide ones ironed first where they turn sharply and then held while the thinner ones are laid"""
import sys, pickle, glob, time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from vivarium_eye_vessels.retina import wiring, layers as L, bed_params
P = bed_params.parameters({"side_trees": 1.0}) if hasattr(bed_params, "parameters") else dict(bed_params.PARAMS, side_trees=1.0)
OLD = wiring._balanced
def parts(from_, parent, radius, widest):
    n, has = len(parent), np.flatnonzero(parent >= 0); length = np.zeros(n); length[has] = np.hypot(*(from_[has] - from_[parent[has]]).T); length = np.maximum(length, wiring._SHORTEST_PIECE)
    held = np.zeros(n); np.add.at(held, has, length[has] / 2.0); np.add.at(held, parent[has], length[has] / 2.0); held = np.where(held > 0.0, held, 1.0)
    along = np.zeros((n, 2)); along[has] = (from_[has] - from_[parent[has]]) / length[has, None]; back = -(along[has] * along[parent[has]]).sum(axis=1)
    order = has[np.lexsort((has, back, -radius[has], parent[has]))]; first = np.r_[True, parent[order][1:] != parent[order][:-1]]; main = np.full(n, -1, np.int64); main[parent[order[first]]] = order[first]
    at = np.flatnonzero((parent >= 0) & (main >= 0)); thin = 2e3 * np.maximum(radius[at], radius[main[at]]) <= widest
    turns, way, on = np.zeros(n), along[at], along[main[at]]; turns[at] = np.degrees(np.abs(np.arctan2(way[:, 0] * on[:, 1] - way[:, 1] * on[:, 0], (way * on).sum(axis=1))))
    three = turns[at] + turns[main[at]] + np.where(main[parent[at]] == at, turns[parent[at]], 0.0); sharp = np.clip((three - 60.) / 50., 0., 1.)
    wide = (2e3 * radius > widest) & (parent >= 0); W = wide.copy(); W[parent[wide]] = True
    return dict(n=n, length=length, held=held, main=main, at=at, thin=thin, sharp=sharp, turns=turns, W=W)
def solve(from_, parent, q, at, share, bend, fixed, now):
    at, share = at[share > 0.], share[share > 0.]; length, main, n = q["length"], q["main"], q["n"]
    if not len(at): return now
    before, beyond = 1. / length[at], 1. / length[main[at]]; of = np.arange(len(at)); T = sparse.coo_matrix((np.r_[before, -before - beyond, beyond], (np.r_[of, of, of], np.r_[parent[at], at, main[at]])), shape=(len(at), n)).tocsr()
    stiff = (bend * share) ** 4 * 2. / (length[at] + length[main[at]]); A = (sparse.diags(q["held"]) + T.T @ sparse.diags(stiff) @ T).tocsr(); bends = np.zeros(n, bool); bends[np.r_[parent[at], at, main[at]]] = True; fixed = fixed | ~bends; free = np.flatnonzero(~fixed); F = A[free]
    place = now.copy()
    if len(free): place[free] = splu(F[:, free].tocsc()).solve(q["held"][free, None] * from_[free] - F[:, fixed] @ now[fixed])
    return place
def keep_wide(from_, parent, radius, stays, bend, widest):
    q = parts(from_, parent, radius, widest); return solve(from_, parent, q, q["at"], np.where(q["thin"], 1., 0.), bend, stays | q["W"], from_)
def two_steps(from_, parent, radius, stays, bend, widest):
    q = parts(from_, parent, radius, widest); first = solve(from_, parent, q, q["at"], np.where(q["thin"], 0., q["sharp"]), bend, stays, from_); start = np.where(q["W"][:, None], first, from_)
    return solve(from_, parent, q, q["at"], np.where(q["thin"], 1., q["sharp"]), bend, stays | q["W"], start)
RULES = {"before": None, "now": OLD, "keep": keep_wide, "two": two_steps}
def turn_rows(x, y, parent, radius, widest=32., within=3.):
    pl = np.column_stack([x, y]); q = parts(pl, parent, radius, widest); at = q["at"]; m = q["main"]; ok = (2e3 * np.minimum(radius[at], radius[m[at]]) > widest) & (np.hypot(x[at], y[at]) < within); t = q["turns"]
    r = at[ok]; two = (t[r] > 60) & (t[m[r]] > 60) & (2e3 * radius[m[r]] > widest); mm = q["length"][(2e3 * radius > widest) & (parent >= 0) & (np.hypot(x, y) < within)].sum()
    ok2 = (2e3 * np.maximum(radius[at], radius[m[at]]) <= widest) & (2e3 * radius[at] > 16.) & (np.hypot(x[at], y[at]) < within); r2 = at[ok2]; mm2 = q["length"][(2e3 * radius <= widest) & (2e3 * radius > 16.) & (parent >= 0) & (np.hypot(x, y) < within)].sum()
    return np.array([(t[r] > 30).sum(), (t[r] > 60).sum(), (t[r] > 90).sum(), two.sum(), mm, (t[r2] > 60).sum(), (t[r2] > 90).sum(), mm2])
if __name__ == "__main__":
    S = {k: np.zeros(8) for k in RULES}; M = {k: [] for k in RULES}
    for f in sorted(glob.glob("/dev/shm/larger_f/keep/eye_*.pkl")):
        state, table, attrs = pickle.load(open(f, "rb")); table.attrs.update(attrs); seed = int(f.split("_")[-1][:-4]); layers = L.Layers(state, seed, dict(L.SIDE_TREE_LAYERS)) if False else L.Layers.of_eye(state, L.SIDE_TREE_LAYERS) if hasattr(L.Layers, "of_eye") else L.Layers(state["anat"], seed, L.SIDE_TREE_LAYERS)
        tree = wiring._node_table(table); mean = wiring._average_lumens(tree, wiring._calibre_factors(table)) if False else None; me = wiring._meander(table, layers, P); x0, y0 = me.moved(tree["x"], tree["y"])
        for k, rule in RULES.items():
            if rule is None: x, y = x0, y0
            else: wiring._balanced = rule; x, y = wiring._laid(me, tree, layers, P)
            S[k] += turn_rows(x, y, tree["parent"], tree["radius"]); d = 1e3 * np.hypot(x - x0, y - y0); w = (2e3 * tree["radius"] > 32) & (np.hypot(x0, y0) < 3); M[k].append((float((d[w] > .5).mean()), float(d[w].max())))
        print(seed, {k: v[1:4].astype(int).tolist() for k, v in S.items()}, flush=True)
    print("rows of wide vessels that turn by more than 30, 60, 90 degrees; two on end above 60; mm of wide vessel; the same above 60 and 90 of those of 16 to 32 um, and their mm")
    for k, v in S.items(): print(k.ljust(8), v.round(1).tolist(), "wide rows moved", round(float(np.mean([a for a, _ in M[k]])), 3), "at the most um", round(max(b for _, b in M[k]), 1))
