"""Which pieces of the bed overlap another piece of the bed in space, beyond 20 um of a junction they share? (a look, to say
where the pairs of jm_through.py come from)   python jw_bedbed.py PREFIX"""
import sys
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree
import jm_bed as B
from jm_through import seg_seg

net = B.load(sys.argv[1]); meta = net["meta"]
x, y, z, a, b, role, radius = (net[k] for k in ("x", "y", "z", "a", "b", "role", "radius"))
cx, cy = meta["field"]["centre"]; half = meta["field"]["side"] / 2
disc = np.asarray(meta["anat"]["disc"], float)
k = np.flatnonzero(role == 9)
pa, pb = np.column_stack([x[a[k]], y[a[k]], z[a[k]]]), np.column_stack([x[b[k]], y[b[k]], z[b[k]]])
mid = 0.5 * (pa + pb)
inside = (np.abs(mid[:, 0] - cx) <= half) & (np.abs(mid[:, 1] - cy) <= half)
pairs = cKDTree(mid).query_pairs(0.03, output_type="ndarray")
i, j = pairs[:, 0], pairs[:, 1]
share = (a[k[i]] == a[k[j]]) | (a[k[i]] == b[k[j]]) | (b[k[i]] == a[k[j]]) | (b[k[i]] == b[k[j]])
i, j = i[~share], j[~share]
d = seg_seg(pa[i], pb[i], pa[j], pb[j])
r = np.maximum(radius[k[i]], radius[k[j]])
over = d < radius[k[i]] + radius[k[j]]
i, j, d, r = i[over], j[over], d[over], r[over]
# graph distance between the two pieces along the bed and its links
nodes, inv = np.unique(np.r_[a[k], b[k]], return_inverse=True)
la, lb = inv[: len(k)], inv[len(k):]
ln = np.linalg.norm(pb - pa, axis=1)
g = sparse.coo_matrix((np.r_[ln, ln], (np.r_[la, lb], np.r_[lb, la])), shape=(len(nodes), len(nodes))).tocsr()
src = np.unique(la[i])
dist = {}
for s0 in range(0, len(src), 500):
    ch = src[s0:s0 + 500]
    dm = csgraph.dijkstra(g, directed=False, indices=ch, limit=0.2)
    pos = np.searchsorted(ch, la[i]); ok = (pos < len(ch)) & (ch[np.minimum(pos, len(ch) - 1)] == la[i])
    for q in np.flatnonzero(ok):
        dist[q] = min(dm[pos[q], la[j[q]]], dm[pos[q], lb[j[q]]])
gd = np.array([dist.get(q, np.inf) for q in range(len(i))])
ux, uy = B.fibre_axis(mid[:, 0], mid[:, 1], disc)
th = np.arctan2(pb[:, 1] - pa[:, 1], pb[:, 0] - pa[:, 0])
ang = np.abs(th - np.arctan2(uy, ux)) % np.pi; ang = np.degrees(np.minimum(ang, np.pi - ang))
kind = np.where(ang < 45, "along", "across")
far = gd > 0.02 + ln[i]            # not within about 20 um of a junction they share
field = inside[i] | inside[j]
through = d < r
print("pairs of pieces of the bed whose lumens overlap (no node shared):", int(field.sum()), "| beyond 20 um along the bed:", int((field & far).sum()), "| of these one axis inside the other lumen:", int((field & far & through).sum()))
sel = np.flatnonzero(field & far)
kinds = {}
for q in sel:
    key = "/".join(sorted([kind[i[q]], kind[j[q]]])) + (" through" if through[q] else "")
    kinds[key] = kinds.get(key, 0) + 1
print("by what the two pieces are (along the fibres / across them):", kinds)
relang = np.abs(th[i] - th[j]) % np.pi; relang = np.degrees(np.minimum(relang, np.pi - relang))
for q in sel[np.argsort(d[sel])][:12]:
    print("  at", np.round(mid[i[q], :2], 4), kind[i[q]], kind[j[q]], "| axes apart um", round(1e3 * d[q], 2), "| radii um", round(1e3 * radius[k[i[q]]], 2), round(1e3 * radius[k[j[q]]], 2),
          "| angle between", round(float(relang[q]), 1), "| along the bed um", "none within 200" if not np.isfinite(gd[q]) else round(1e3 * gd[q], 1), "| depths um", round(1e3 * mid[i[q], 2], 1), round(1e3 * mid[j[q], 2], 1))
