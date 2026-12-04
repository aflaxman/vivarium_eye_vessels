"""The ties of the bed of the nerve fibre layer in a network: what they hang on.   python jw_ties.py PREFIX OUT.json

A tie is a run of pieces of role 1 or 2 (precapillary arteriole, postcapillary venule) with bed label 4 that is not drawn and
runs from a node of a drawn vessel to a point of the bed (a node with a piece of bed label 0). For every tie: the node of the
drawn vessel it hangs on (its ROOT), the widest lumen of a drawn piece at that node, its length in the plane, artery or vein,
whether the root lies on the nerve head (within one disc radius of its centre). Given: number, length, the lumen of the drawn
vessel at the root (quartiles; share of ties on a drawn vessel wider than 30, 60 and 100 um), ties per root (the largest
star; roots with three ties or more, with five or more), and the bed's length on the head beside the ties' length."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
import jm_bed as B

net = B.load(sys.argv[1]); meta = net["meta"]
x, y, a, b, role, bed, kind, radius = (net[k] for k in ("x", "y", "a", "b", "role", "bed", "kind", "radius"))
n = len(x)
disc = np.asarray(meta["anat"]["disc"], float); disc_r = float(meta["anat"]["disc_radius"])
drawn = role == 0
dnode = np.zeros(n, bool); dnode[a[drawn]] = True; dnode[b[drawn]] = True
droot = np.zeros(n); np.maximum.at(droot, a[drawn], radius[drawn]); np.maximum.at(droot, b[drawn], radius[drawn])
bednode = np.zeros(n, bool); sel0 = (bed == 0) & ~drawn; bednode[a[sel0]] = True; bednode[b[sel0]] = True
t = np.flatnonzero(~drawn & (bed == 4) & np.isin(role, (1, 2)))
# components of tie pieces when the drawn nodes are taken apart: an own copy of the drawn node per piece
ta, tb = a[t].copy(), b[t].copy()
extra = n + np.arange(2 * len(t))
ua = np.where(dnode[ta], extra[: len(t)], ta); ub = np.where(dnode[tb], extra[len(t) :], tb)
g = sparse.coo_matrix((np.ones(len(t)), (ua, ub)), shape=(n + 2 * len(t), n + 2 * len(t)))
_, comp = csgraph.connected_components(g, directed=False)
cp = comp[ua]
flat = np.hypot(x[ta] - x[tb], y[ta] - y[tb])
ties = []
for c in np.unique(cp):
    k = np.flatnonzero(cp == c)
    nodes = np.unique(np.r_[ta[k], tb[k]])
    roots = nodes[dnode[nodes]]; ends = nodes[bednode[nodes] & ~dnode[nodes]]
    if len(roots) != 1 or len(ends) < 1:
        continue
    r = int(roots[0])
    e0 = int(ends[0]); chord = float(np.hypot(x[r] - x[e0], y[r] - y[e0]))
    ties.append(dict(root=r, lumen_um=2e3 * float(droot[r]), mm=float(flat[k].sum()), kind=int(kind[t[k[0]]]), on_head=bool(np.hypot(x[r] - disc[0], y[r] - disc[1]) <= disc_r),
                     own_lumen_um=2e3 * float((radius[t[k]] * flat[k]).sum() / max(flat[k].sum(), 1e-12)), own_lumen_max_um=2e3 * float(radius[t[k]].max()), chord_mm=chord, ends=int(len(ends)),
                     root_from_centre_radii=float(np.hypot(x[r] - disc[0], y[r] - disc[1]) / disc_r)))
res = {"prefix": sys.argv[1], "ties": len(ties)}
if ties:
    lum = np.array([q["lumen_um"] for q in ties]); mm = np.array([q["mm"] for q in ties]); root = np.array([q["root"] for q in ties]); head = np.array([q["on_head"] for q in ties]); kd = np.array([q["kind"] for q in ties])
    _, per_root = np.unique(root, return_counts=True)
    mxs, mys = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]); rr = np.hypot(mxs - disc[0], mys - disc[1]) / disc_r
    bed_head = float(np.hypot(x[a] - x[b], y[a] - y[b])[sel0 & (rr <= 1.0)].sum())
    res.update(length_mm=float(mm.sum()), on_the_head=int(head.sum()), arterial=int((kd == 1).sum()), venous=int((kd == 2).sum()), mean_length_um=float(1e3 * mm.mean()),
               lumen_of_the_drawn_vessel_at_the_root_um=dict(q25=float(np.quantile(lum, 0.25)), median=float(np.median(lum)), q75=float(np.quantile(lum, 0.75)), max=float(lum.max())),
               share_of_ties_on_a_drawn_vessel_wider_than_um={"30": float((lum > 30).mean()), "60": float((lum > 60).mean()), "100": float((lum > 100).mean())},
               roots=int(len(per_root)), ties_per_root=dict(mean=float(per_root.mean()), largest=int(per_root.max()), roots_with_3_or_more=int((per_root >= 3).sum()), roots_with_5_or_more=int((per_root >= 5).sum()),
                                                            share_of_ties_at_roots_with_3_or_more=float(per_root[per_root >= 3].sum() / per_root.sum())),
               bed_on_the_head_mm=bed_head, ties_over_the_bed_on_the_head=float(mm[head].sum() / max(bed_head, 1e-9)))
    own = np.array([q["own_lumen_um"] for q in ties]); ch = np.array([q["chord_mm"] for q in ties]); one = np.array([q["ends"] for q in ties]) == 1
    flat_all = np.hypot(x[a] - x[b], y[a] - y[b])
    cap_lumen = 2e3 * float((radius[sel0] * flat_all[sel0]).sum() / max(flat_all[sel0].sum(), 1e-12))
    res.update(lumen_of_the_ties_um=dict(mean_by_length=float((own * mm).sum() / mm.sum()), q25=float(np.quantile(own, 0.25)), median=float(np.median(own)), q75=float(np.quantile(own, 0.75)),
                                          widest_piece=float(max(q["own_lumen_max_um"] for q in ties))),
               lumen_of_the_bed_mean_by_length_um=cap_lumen,
               share_of_ties_wider_than_the_drawn_vessel_at_their_root=float((own > lum + 1e-9).mean()),
               length_over_chord_of_ties_with_one_end=dict(n=int(one.sum()), mean=float((mm[one] / np.maximum(ch[one], 1e-9)).mean()) if one.any() else None,
                                                            share_straight_to_a_thousandth=float(((mm[one] / np.maximum(ch[one], 1e-9)) < 1.001).mean()) if one.any() else None),
               length_um=dict(q25=float(1e3 * np.quantile(mm, 0.25)), median=float(1e3 * np.median(mm)), q75=float(1e3 * np.quantile(mm, 0.75)), longest=float(1e3 * mm.max())),
               ties_with_more_than_one_end_on_the_bed=int((~one).sum()))
Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items() if k != "prefix"})
