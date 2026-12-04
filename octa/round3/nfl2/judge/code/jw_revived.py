"""Which pieces of OTHER beds lie on a way only through the bed of the nerve fibre layer? (what the switch revive does)

    python jw_revived.py PREFIX OUT.json

The round's rule (a way from a node of a drawn artery to a node of a drawn vein without a repeated node; a cut end counts as
both) is worked twice on the graph of pieces that are not drawn: on the whole network, and on the network without the bed, its
links and its ties (bed label 0; role 11; pieces of roles 1 and 2 with bed label 4 that hang on a point of the bed). A piece of
another bed that is on a way in the first and on no way in the second is REVIVED: it carries blood only through the bed.
Given: their number and length by bed, and for every group of revived pieces that hang together its length, its extent (the
diagonal of its box) and where it lies."""
import json, sys
from pathlib import Path
import numpy as np, networkx as nx
from scipy import sparse
from scipy.sparse import csgraph
import jm_bed as B

net = B.load(sys.argv[1]); meta = net["meta"]
x, y, z, a, b, role, bed, kind = (net[k] for k in ("x", "y", "z", "a", "b", "role", "bed", "kind"))
n, m = len(x), len(a)
cx, cy = meta["field"]["centre"]; half = meta["field"]["side"] / 2; margin = meta["field"]["margin"]
edge = np.minimum(half + margin - np.abs(x - cx), half + margin - np.abs(y - cy))
drawn = role == 0
deg = np.bincount(np.r_[a, b], minlength=n)
cut = (deg == 1) & (edge <= 0.025)
art = np.zeros(n, bool); vein = np.zeros(n, bool)
for arr in (a, b):
    art[arr[drawn & (kind == 1)]] = True; vein[arr[drawn & (kind == 2)]] = True
bednode = np.zeros(n, bool); own = (bed == 0) & ~drawn; bednode[a[own]] = True; bednode[b[own]] = True
# ties of the bed: chains of roles 1, 2 with label 4 from a drawn node to a point of the bed
t = np.flatnonzero(~drawn & (bed == 4) & np.isin(role, (1, 2)))
dn = art | vein
extra = n + np.arange(2 * len(t))
ua = np.where(dn[a[t]], extra[: len(t)], a[t]); ub = np.where(dn[b[t]], extra[len(t):], b[t])
_, comp = csgraph.connected_components(sparse.coo_matrix((np.ones(len(t)), (ua, ub)), shape=(n + 2 * len(t),) * 2), directed=False)
cp = comp[ua]
touch = np.zeros(comp.max() + 1, bool); touch[cp[bednode[a[t]] | bednode[b[t]]]] = True
tie = np.zeros(m, bool); tie[t[touch[cp]]] = True
mine = own | (role == 11) | tie

def dead(use):
    S, T = n, n + 1
    g = nx.Graph(); g.add_edge(S, T)
    k = np.flatnonzero(use)
    tn = np.zeros(n, bool); tn[a[k]] = True; tn[b[k]] = True
    g.add_edges_from((S, int(v)) for v in np.flatnonzero(art & tn)); g.add_edges_from((T, int(v)) for v in np.flatnonzero(vein & tn))
    g.add_edges_from(zip(a[k].tolist(), b[k].tolist()))
    for c in np.flatnonzero(cut & tn & ~art & ~vein).tolist():
        g.add_edge(c, S); g.add_edge(c, T)
    alive = set()
    for block in nx.biconnected_component_edges(g):
        block = list(block)
        if any({u, v} == {S, T} for u, v in block):
            alive = {(min(u, v), max(u, v)) for u, v in block}; break
    out = np.zeros(m, bool)
    out[k] = [(min(u, v), max(u, v)) not in alive for u, v in zip(a[k].tolist(), b[k].tolist())]
    return out

full = dead(~drawn)
without = dead(~drawn & ~mine)
revived = without & ~full & ~mine
length = np.hypot(x[a] - x[b], y[a] - y[b])
names = {0: "nerve fibre bed", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}
res = dict(prefix=sys.argv[1], pieces_of_the_bed_its_links_and_ties=int(mine.sum()), dead_without_the_bed_pieces=int((without & ~mine).sum()), dead_with_the_bed_pieces_of_other_beds=int((full & ~mine).sum()),
           revived_pieces=int(revived.sum()), revived_mm=float(length[revived].sum()), revived_by_bed_mm={names[int(k)]: float(length[revived & (bed == k)].sum()) for k in np.unique(bed[revived])}, groups=[])
mxs, mys = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
proper = (np.abs(mxs - cx) <= half) & (np.abs(mys - cy) <= half)
res["revived_mm_in_the_field_proper"] = float(length[revived & proper].sum())
res["revived_pieces_in_the_field_proper"] = int((revived & proper).sum())
res["dead_without_the_bed_mm_in_the_field_proper"] = float(length[without & ~mine & proper].sum())
res["dead_with_the_bed_mm_of_other_beds_in_the_field_proper"] = float(length[full & ~mine & proper].sum())
if "--flow" in sys.argv:
    f = np.load(sys.argv[sys.argv.index("--flow") + 1])
    q = np.full(m, np.nan); q[f["segment"]] = f["flow"]
    speed = np.abs(q) / (np.pi * net["radius"] ** 2)
    sup = (bed == 1) & ~drawn & proper & np.isfinite(speed)
    mean_sup = float((speed[sup] * length[sup]).sum() / length[sup].sum())
    rv = revived & np.isfinite(speed)
    res["flow"] = dict(mean_speed_of_the_superficial_bed_in_the_field_proper_mm_s=mean_sup, revived_pieces_with_a_flow=int(rv.sum()), revived_pieces_without_a_solved_flow=int((revived & ~np.isfinite(speed)).sum()))
    if rv.any():
        res["flow"].update(mean_speed_of_the_revived_pieces_mm_s=float((speed[rv] * length[rv]).sum() / length[rv].sum()),
                           share_of_their_length_below_a_tenth_of_the_superficial_mean=float(length[rv & (speed < 0.1 * mean_sup)].sum() / length[rv].sum()),
                           share_of_their_length_below_a_hundredth=float(length[rv & (speed < 0.01 * mean_sup)].sum() / length[rv].sum()),
                           share_of_the_superficial_bed_below_a_tenth_of_its_mean=float(length[sup & (speed < 0.1 * mean_sup)].sum() / length[sup].sum()))
if revived.any():
    _, c = csgraph.connected_components(sparse.coo_matrix((np.ones(int(revived.sum())), (a[revived], b[revived])), shape=(n, n)), directed=False)
    cc = c[a[revived]]; idx = np.flatnonzero(revived)
    for g_ in np.unique(cc):
        k = idx[cc == g_]; nn = np.unique(np.r_[a[k], b[k]])
        res["groups"].append(dict(pieces=int(len(k)), mm=float(length[k].sum()), extent_mm=float(np.hypot(x[nn].max() - x[nn].min(), y[nn].max() - y[nn].min())),
                                  x=[float(x[nn].min()), float(x[nn].max())], y=[float(y[nn].min()), float(y[nn].max())], nearest_to_the_saved_edge_mm=float(edge[nn].min()),
                                  in_the_field_proper=bool(((np.abs(x[nn] - cx) <= half) & (np.abs(y[nn] - cy) <= half)).any())))
    res["groups"].sort(key=lambda g_: -g_["mm"])
    res["widest_group_extent_mm"] = max(g_["extent_mm"] for g_ in res["groups"])
Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, "| revived pieces", res["revived_pieces"], "mm", round(res["revived_mm"], 3), res["revived_by_bed_mm"], "| groups", len(res["groups"]), "| widest extent mm", round(res.get("widest_group_extent_mm", 0.0), 3),
      "|", [(g_["pieces"], round(g_["mm"], 3), round(g_["extent_mm"], 3), [round(v, 2) for v in g_["x"]], [round(v, 2) for v in g_["y"]]) for g_ in res["groups"][:5]])
