"""Build the branch plan of an eye; print what it holds; check crossings within a kind; draw the field."""
import os, sys, time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import grow
grow.CACHE = Path(os.environ["BRANCHES_EYES"])
import branches as B
from plan import eye_plan

seed = int(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 and "=" not in sys.argv[2] else None
import json as _json
for arg in sys.argv[2:]:
    if "=" in arg:
        k_, v_ = arg.split("=", 1); B.PARAMS[k_] = _json.loads(v_); print("parameter", k_, B.PARAMS[k_])
t0 = time.time(); base = eye_plan(seed); t1 = time.time()
plan = B.branch_plan(seed); t2 = time.time()
print("seconds: plan of the node table", round(t1 - t0, 2), "branch plan", round(t2 - t1, 2))
print(plan["branch_stats"])
X, Y, P, R, K = plan["x"], plan["y"], plan["parent"], plan["radius"], plan["vtype"]
isb = plan["is_branch"]; term = plan["terminals"]
e = plan["state"]["anat"]["eye"]
cal = np.where(K == 2, e["caliber"] * e["vein_to_artery"], e["caliber"])
avg = 2000 * R / cal
has = P >= 0
L = np.zeros(len(X)); L[has] = np.hypot(X[has] - X[P[has]], Y[has] - Y[P[has]])
r = np.hypot(X, Y); ring = (r > 0.5) & (r < 1.4); area = np.pi * (1.4**2 - 0.5**2)
inf = (np.abs(X) < 1.5) & (np.abs(Y) < 1.5)
for kind, name in ((1, "art"), (2, "ven")):
    k = (K == kind)
    print(name, "ring: kept length", round(L[k & ~isb & ring].sum() / area, 2), "branch length", round(L[k & isb & ring].sum() / area, 2),
          "| branch length by average lumen <12 / 12-15 / 15-20 / 20+:", [round(L[k & isb & ring & (avg >= lo) & (avg < hi)].sum() / area, 2) for lo, hi in ((0, 12), (12, 15), (15, 20), (20, 99))],
          "| tips per mm2 in field", round((k[term] & inf[term]).sum() / 9.0, 2), "of them kept tips", int((k[term] & inf[term] & ~isb[term]).sum()))
    tw = [len(plan["twigs"][int(t)]) for t in term[k[term] & inf[term]]]
    twl = [L[plan["twigs"][int(t)]].sum() for t in term[k[term] & inf[term]]]
    print("   twig length mm: median", round(float(np.median(twl)), 3), "p90", round(float(np.percentile(twl, 90)), 3), "max", round(float(np.max(twl)), 3))
    uf = plan["engine_flow"][term[k[term] & inf[term]]]
    print("   flow of a tip (engine units): median", round(float(np.median(uf)), 3), "p10", round(float(np.percentile(uf, 10)), 3), "p90", round(float(np.percentile(uf, 90)), 3), "max", round(float(uf.max()), 3))
# the kept rows: what they carry now against the node table
tf = plan["table_flow"]; kk = np.isfinite(tf) & has
ratio = plan["engine_flow"][kk] / tf[kk]
for name, sel in (("whole eye", np.ones(kk.sum(), bool)), ("3 mm field", inf[kk]), ("3 mm field, kept tips' rows (table flow < 0.8)", inf[kk] & (tf[kk] < 0.8))):
    q = np.quantile(ratio[sel], [0.05, 0.25, 0.5, 0.75, 0.95])
    print("kept rows", name, "n", int(sel.sum()), "flow now / flow of the node table: p5 p25 median p75 p95", np.round(q, 2))
print("roots: now", plan["engine_flow"][~has & (K == 1)].sum(), plan["engine_flow"][~has & (K == 2)].sum(), "node table", np.nansum(np.where(~has & (K == 1), base["engine_flow"].sum() * 0, 0)), base["engine_flow"][(base["parent"] < 0) & (base["vtype"] == 1)].sum())
# no vessel wider than its parent
wider = has & (R > R[np.maximum(P, 0)] * (1 + 1e-12))
print("rows wider than their parent:", int(wider.sum()), "of them branch rows", int((wider & isb).sum()))

# crossings within a kind, in a box about the fovea
def crossings(sel_a, sel_b, same):
    a0 = np.column_stack([X[P[sel_a]], Y[P[sel_a]]]); a1 = np.column_stack([X[sel_a], Y[sel_a]])
    b0 = np.column_stack([X[P[sel_b]], Y[P[sel_b]]]); b1 = np.column_stack([X[sel_b], Y[sel_b]])
    ma, mb = (a0 + a1) / 2, (b0 + b1) / 2
    la, lb = np.hypot(*(a1 - a0).T), np.hypot(*(b1 - b0).T)
    pairs = cKDTree(ma).query_ball_tree(cKDTree(mb), 0.5 * (la.max() + lb.max()) + 1e-6)
    ia = np.repeat(np.arange(len(pairs)), [len(v) for v in pairs]); ib = np.array([j for v in pairs for j in v], int)
    if same:
        keep = sel_a[ia] < sel_b[ib]; ia, ib = ia[keep], ib[keep]
    # shared nodes are no crossing
    na, nb = sel_a[ia], sel_b[ib]
    touch = (na == nb) | (P[na] == nb) | (na == P[nb]) | (P[na] == P[nb])
    ia, ib = ia[~touch], ib[~touch]
    def orient(p, q, r_):
        return (q[:, 0] - p[:, 0]) * (r_[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r_[:, 0] - p[:, 0])
    o1, o2 = orient(a0[ia], a1[ia], b0[ib]), orient(a0[ia], a1[ia], b1[ib])
    o3, o4 = orient(b0[ib], b1[ib], a0[ia]), orient(b0[ib], b1[ib], a1[ia])
    hit = (o1 * o2 < 0) & (o3 * o4 < 0)
    return sel_a[ia[hit]], sel_b[ib[hit]]
box = has & (np.abs(X) < 3.5) & (np.abs(Y) < 3.5)
for kind, name in ((1, "arteries"), (2, "veins")):
    s = np.flatnonzero(box & (K == kind))
    ca, cb = crossings(s, s, True)
    print("crossings among", name, "within 3.5 mm:", len(ca), "| a branch with a branch", int((isb[ca] & isb[cb]).sum()), "a branch with a kept vessel", int((isb[ca] ^ isb[cb]).sum()), "kept with kept", int((~isb[ca] & ~isb[cb]).sum()))
sa, sv = np.flatnonzero(box & (K == 1) & inf), np.flatnonzero(box & (K == 2) & inf)
ca, cb = crossings(sa, sv, False)
print("artery-vein crossings in the 3 mm field: all", len(ca), "| both of 15 um average lumen and more", int(((avg[ca] >= 15) & (avg[cb] >= 15)).sum()), "| both 20+", int(((avg[ca] >= 20) & (avg[cb] >= 20)).sum()))
print("length of 15 um and more in the 3 mm field (mm/mm2):", round(L[inf & (avg >= 15)].sum() / 9, 2), "kept rows only", round(L[inf & ~isb].sum() / 9, 2))
if out:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    fig, axes = plt.subplots(1, 2, figsize=(20, 10), dpi=110)
    bx, by, bp, br, bk = base["x"], base["y"], base["parent"], base["radius"], base["vtype"]
    for ax, (xx, yy, pp, rr, kk_, ttl) in zip(axes, ((bx, by, bp, br, bk, "node table (as specified)"), (X, Y, P, R, K, "branches"))):
        s = np.flatnonzero((pp >= 0) & (np.abs(xx) < 1.7) & (np.abs(yy) < 1.7))
        segs = np.stack([np.column_stack([xx[pp[s]], yy[pp[s]]]), np.column_stack([xx[s], yy[s]])], 1)
        col = np.where(kk_[s] == 1, "#c0392b", "#2c5aa0")
        ax.add_collection(LineCollection(segs, colors=col, linewidths=np.clip(2000 * rr[s] / 6.0, 0.6, 8)))
        ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal"); ax.set_title(f"eye {seed}: {ttl}")
        for rc in (0.6, 0.8, 1.0, 1.2):
            ax.add_patch(plt.Circle((0, 0), rc, fill=False, color="0.8", lw=0.5))
    fig.tight_layout(); fig.savefig(out); print("drawn", out)
