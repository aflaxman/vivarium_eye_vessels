import sys
import numpy as np
from scipy.spatial import cKDTree
import sprout as SP
orig = SP.grow
store = {}
def spy(key, box, fixed, seeds, axis, barrier, params=None, second=None):
    g = orig(key, box, fixed, seeds, axis, barrier, params, second)
    store[len(store)] = (g, seeds, fixed, barrier)
    return g
SP.grow = spy
import assemble as A
res = A.make(6001, (0.0, 0.0), 3.0, 0.4)
for bed in (0, 1, 2):
    g, seeds, fixed, barrier = store[bed]
    ea, eb, es, earm = SP.unique_edges(g["ea"], g["eb"], g["es"], g["earm"])
    x, y = g["x"], g["y"]
    mx, my = 0.5 * (x[ea] + x[eb]), 0.5 * (y[ea] + y[eb])
    pairs = cKDTree(np.column_stack([mx, my])).query_pairs(0.02, output_type="ndarray")
    i, j = pairs[:, 0], pairs[:, 1]
    apart = (ea[i] != ea[j]) & (ea[i] != eb[j]) & (eb[i] != ea[j]) & (eb[i] != eb[j])
    i, j = i[apart], j[apart]
    x1, y1, x2, y2 = x[ea[i]], y[ea[i]], x[eb[i]], y[eb[i]]
    x3, y3, x4, y4 = x[ea[j]], y[ea[j]], x[eb[j]], y[eb[j]]
    den = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
    den = np.where(np.abs(den) < 1e-18, np.nan, den)
    u = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / den
    v = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / den
    hit = (u > 1e-9) & (u < 1 - 1e-9) & (v > 1e-9) & (v < 1 - 1e-9)
    i, j = i[hit], j[hit]
    si, sj = es[i], es[j]
    li, lj = np.hypot(x[ea[i]] - x[eb[i]], y[ea[i]] - y[eb[i]]), np.hypot(x[ea[j]] - x[eb[j]], y[ea[j]] - y[eb[j]])
    par = g["parent"]
    same = si == sj
    kin = (si >= 0) & (sj >= 0) & ((par[np.maximum(si, 0)] == sj) | (par[np.maximum(sj, 0)] == si))
    fixed_edge = (si < 0) | (sj < 0)
    fuse_i = (g["own"][eb[i]] != si)  # a fusion link ends on a node of another sprout
    fuse_j = (g["own"][eb[j]] != sj)
    ns = len(seeds["node"])
    free0 = np.r_[seeds["free"], np.zeros(g["sprouts"] - ns, int)]
    place = (free0[np.maximum(si, 0)] > 0) | (free0[np.maximum(sj, 0)] > 0)
    oi = g["order"][eb[i]]; oj = g["order"][eb[j]]
    print(f"bed {bed}: crossings {len(i)}; same sprout {same.sum()}; parent-child {kin.sum()}; with a fixed vessel {fixed_edge.sum()}; a fusion link involved {(fuse_i | fuse_j).sum()}; both fusion links {(fuse_i & fuse_j).sum()}; a place sprout involved {place.sum()}")
    young = np.minimum(oi, oj)
    print("   youngest step number of the two pieces:", np.bincount(np.clip(young, 0, 8)), " long piece (>12um) involved:", int(((li > 0.012) | (lj > 0.012)).sum()))


    # crossings without a fusion link: were the two pieces made in the same round?
    plain = ~(fuse_i | fuse_j)
    ri, rj = g["made"][eb[i]][plain], g["made"][eb[j]][plain]
    print("   plain crossings", int(plain.sum()), ": same round", int((ri == rj).sum()), "one round apart", int((np.abs(ri - rj) == 1).sum()), "more", int((np.abs(ri - rj) > 1).sum()), "| round of the later piece:", np.bincount(np.maximum(ri, rj), minlength=24)[:24])
    late = plain & (np.abs(g["made"][eb[i]].astype(int) - g["made"][eb[j]].astype(int)) > 1)
    yy = np.where(g["made"][eb[i]] > g["made"][eb[j]], g["order"][eb[i]], g["order"][eb[j]])[late]
    print("   later piece's step number in crossings more than a round apart:", np.bincount(np.clip(yy, 0, 10)))
    if bed == 1:
        mi, mj = g["made"][eb[i]].astype(int), g["made"][eb[j]].astype(int)
        sel = np.flatnonzero(plain & (np.abs(mi - mj) > 1))[:14]
        own, order = g["own"], g["order"]
        for k in sel:
            later, older = (i[k], j[k]) if mi[k] > mj[k] else (j[k], i[k])
            a_, b_ = ea[later], eb[later]          # the tip moved from a_ to b_
            s_ = es[later]
            prev = np.flatnonzero((own == s_) & (order == order[a_] - 1)) if own[a_] == s_ else np.zeros(0, int)
            if len(prev):
                hx, hy = x[a_] - x[prev[0]], y[a_] - y[prev[0]]
            else:
                hx, hy = x[b_] - x[a_], y[b_] - y[a_]
            hn = np.hypot(hx, hy)
            out = []
            for node in (ea[older], eb[older]):
                dx, dy = x[node] - x[a_], y[node] - y[a_]
                d = np.hypot(dx, dy)
                ang = np.degrees(np.arctan2(hx * dy - hy * dx, hx * dx + hy * dy))
                out.append(f"d={1e3*d:.1f}um ang={ang:.0f} own={own[node]} ord={order[node]} made={g['made'][node]}")
            turn = np.degrees(np.arctan2(hx * (y[b_] - y[a_]) - hy * (x[b_] - x[a_]), hx * (x[b_] - x[a_]) + hy * (y[b_] - y[a_])))
            so = es[older]
            print(f"   tip sprout {s_} step {order[b_]} round {g['made'][b_]} turn {turn:.0f} | older sprout {so} (parent {g['parent'][so] if so>=0 else None}, ended {g['ended'][so] if so>=0 else None}) | tip parent {g['parent'][s_]} | " + " ; ".join(out))
