"""K3: three small counts on real node tables.
(a) 3.4, rule 4: how much vein length runs beside an artery (walls nearer than 30 um) without
    crossing it, and how far the rule lowers it there.
(b) "the first node with a site on its main course" (5.2): how many pathways have a fork before
    their first node with a site, so that "main course" decides the name; and how many of
    those forks have two children of exactly equal flow.
(c) rows of the node table per eye and their total length (for the cost of the plan).
"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
import speclib as sl
from speclib import UM
out = {}
for seed in (4242, 3011):
    eye = sl.Eye(seed); nodes = eye.nodes
    par = nodes["parent"].to_numpy(); has = par >= 0; safe = np.maximum(par, 0)
    xy = nodes[["x", "y"]].to_numpy(float); flow = nodes["flow"].to_numpy(float); site = nodes["site"].to_numpy(); vtype = nodes["vtype"].to_numpy()
    length = np.where(has, np.hypot(*(xy - xy[safe]).T), 0.0)
    row = dict(rows=int(len(nodes)), total_mm=float(length.sum()), pieces_of_12_um=int(np.ceil(length[has] / 0.012).sum()))
    # (a)
    res = {}
    for name, box in (("disc field 4.5 mm", (eye.disc[0] - 2.25, eye.disc[0] + 2.25, eye.disc[1] - 2.25, eye.disc[1] + 2.25)), ("6 mm at the fovea", (-3, 3, -3, 3))):
        ves = eye.vessel_samples(box, step=0.004)
        inb = (ves["xy"][:, 0] > box[0]) & (ves["xy"][:, 0] < box[1]) & (ves["xy"][:, 1] > box[2]) & (ves["xy"][:, 1] < box[3])
        art = np.flatnonzero(ves["vtype"] == 1); ven = np.flatnonzero((ves["vtype"] == 2) & inb)
        tree = cKDTree(ves["xy"][art]); d, j = tree.query(ves["xy"][ven])
        clear = d - ves["radius"][ven] - ves["radius"][art[j]]
        beside = (clear < 0.03) & (clear > 0)          # beside, not under or over
        both = ves["radius"][ven] + ves["radius"][art[j]]
        lower = (both + 2 * UM) * sl.smoothstep(1 - np.clip(clear, 0, None) / 0.03)
        need = ves["depth"][art[j]] + lower - ves["depth"][ven]       # how far the vein has to go down from its depth of rule 2
        w = ves["weight"][ven]
        big = beside & (2e3 * ves["radius"][ven] >= 15)
        res[name] = dict(vein_mm=float(w.sum()), share_beside_an_artery_within_30um=float(w[beside].sum() / w.sum()),
                         of_veins_of_15um_or_more=float(w[big].sum() / max(w[2e3 * ves["radius"][ven] >= 15].sum(), 1e-9)),
                         lowered_um_median_p90=[float(1e3 * np.median(np.maximum(need[beside], 0))), float(1e3 * np.percentile(np.maximum(need[beside], 0), 90))] if beside.any() else None,
                         mm_lowered_by_more_than_30um=float(w[beside & (need > 0.03)].sum()))
    row["veins_beside_arteries"] = res
    # (b)
    kept = has & (flow >= 0.205)
    children = [[] for _ in range(len(nodes))]
    for i in np.flatnonzero(has): children[par[i]].append(i)
    starts = np.flatnonzero(has & ~kept & (kept[safe] | ~has[safe]))
    fork_first, equal = 0, 0
    for s in starts:
        i = s
        while site[i] < 0 and len(children[i]) == 1:
            i = children[i][0]
        if site[i] < 0 and len(children[i]) > 1:
            fork_first += 1
            f = sorted(flow[children[i]], reverse=True)
            equal += int(f[0] == f[1])
    row["pathways"] = dict(count=int(len(starts)), fork_before_the_first_node_with_a_site=int(fork_first), of_them_with_two_children_of_equal_flow=int(equal),
                           tips_without_site=int(((np.bincount(par[has], minlength=len(nodes)) == 0) & has & (site < 0)).sum()))
    out[f"eye {seed}"] = row
print(json.dumps(out, indent=1)); json.dump(out, open("k3_misc.json", "w"), indent=1)
