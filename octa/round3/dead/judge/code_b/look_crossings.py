"""Look at the crossings without a junction inside one bed: are they real? python look_crossings.py DESIGN PREFIX"""
import sys
import numpy as np
from scipy.spatial import cKDTree
import netlib as nl
import wiring as wr
import r2graph as rg

design, prefix = sys.argv[1], sys.argv[2]
net = nl.load(design, "x", prefix)
cx, cy = net.centre
half = net.side / 2
piece = 0.012
mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
seg = np.flatnonzero((np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half) & (net.length2 > 1e-7) & ~net.tree & np.isin(net.bed, (1, 2, 3)))
count = np.maximum(1, np.ceil(net.length2[seg] / piece).astype(int))
owner = np.repeat(seg, count)
k = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
t0, t1 = k / np.repeat(count, count), (k + 1) / np.repeat(count, count)
xa, ya, za = net.x[net.a[owner]], net.y[net.a[owner]], net.depth[net.a[owner]]
dx, dy, dz = net.x[net.b[owner]] - xa, net.y[net.b[owner]] - ya, net.depth[net.b[owner]] - za
p0 = np.column_stack([xa + t0 * dx, ya + t0 * dy, za + t0 * dz]); p1 = np.column_stack([xa + t1 * dx, ya + t1 * dy, za + t1 * dz])
pairs = cKDTree((p0[:, :2] + p1[:, :2]) / 2).query_pairs(piece * 1.0001, output_type="ndarray")
i, j = pairs[:, 0], pairs[:, 1]
si, sj = owner[i], owner[j]
share = (net.a[si] == net.a[sj]) | (net.a[si] == net.b[sj]) | (net.b[si] == net.a[sj]) | (net.b[si] == net.b[sj]) | (si == sj)
i, j, si, sj = i[~share], j[~share], si[~share], sj[~share]
rx, ry = p1[i, 0] - p0[i, 0], p1[i, 1] - p0[i, 1]; sx, sy = p1[j, 0] - p0[j, 0], p1[j, 1] - p0[j, 1]
den = rx * sy - ry * sx
qx, qy = p0[j, 0] - p0[i, 0], p0[j, 1] - p0[i, 1]
with np.errstate(divide="ignore", invalid="ignore"):
    t = (qx * sy - qy * sx) / den; u = (qx * ry - qy * rx) / den
hit = (den != 0) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1) & (net.bed[si] == net.bed[sj])
i, j, si, sj, t, u = i[hit], j[hit], si[hit], sj[hit], t[hit], u[hit]
px, py = p0[i, 0] + t * (p1[i, 0] - p0[i, 0]), p0[i, 1] + t * (p1[i, 1] - p0[i, 1])
zi = p0[i, 2] + t * (p1[i, 2] - p0[i, 2]); zj = p0[j, 2] + u * (p1[j, 2] - p0[j, 2])
one = np.abs(zi - zj) < net.radius[si] + net.radius[sj]
print("same-bed crossings without a shared node:", len(si), "at one depth:", int(one.sum()))
ang = np.degrees(np.arccos(np.clip(np.abs((rx[hit] * sx[hit] + ry[hit] * sy[hit]) / np.hypot(rx[hit], ry[hit]) / np.hypot(sx[hit], sy[hit])), 0, 1)))
print("crossing angle deg: quartiles", np.quantile(ang[one], [0.05, 0.25, 0.5, 0.75, 0.95]).round(1))
# distance from the crossing to the nearest junction (node of degree >= 3) along straight line
deg = net.degree()
jn = np.flatnonzero(deg >= 3)
dj, _ = cKDTree(np.column_stack([net.x[jn], net.y[jn]])).query(np.column_stack([px, py]))
print("distance from the crossing to the nearest junction um: quartiles", (1000 * np.quantile(dj[one], [0.05, 0.25, 0.5, 0.75, 0.95])).round(1), "share within 12 um", float((dj[one] < 0.012).mean()))
# distance from the crossing point to the nearest end node of either segment
d_end = np.minimum.reduce([np.hypot(px - net.x[net.a[si]], py - net.y[net.a[si]]), np.hypot(px - net.x[net.b[si]], py - net.y[net.b[si]]), np.hypot(px - net.x[net.a[sj]], py - net.y[net.a[sj]]), np.hypot(px - net.x[net.b[sj]], py - net.y[net.b[sj]])])
print("distance from crossing to nearest end of the two pieces um: quartiles", (1000 * np.quantile(d_end[one], [0.05, 0.25, 0.5, 0.75, 0.95])).round(2))
# are the two vessels neighbours in the graph? graph distance between the segments (hops of strands)
w = wr.read(net)
st = rg.strand_table(net, w)
ri, rj = st.row_of_segment[si], st.row_of_segment[sj]
same_strand = ri == rj
ends_i = np.column_stack([st.end_a[ri], st.end_b[ri]]); ends_j = np.column_stack([st.end_a[rj], st.end_b[rj]])
share_end = (ends_i[:, 0] == ends_j[:, 0]) | (ends_i[:, 0] == ends_j[:, 1]) | (ends_i[:, 1] == ends_j[:, 0]) | (ends_i[:, 1] == ends_j[:, 1])
print("of those at one depth: the same vessel between junctions crossing itself", int((one & same_strand).sum()), "; two vessels that share a junction", int((one & ~same_strand & share_end).sum()), "; two vessels with no junction in common", int((one & ~same_strand & ~share_end).sum()))
print("by bed:", {int(b): int((one & (net.bed[si] == b)).sum()) for b in (1, 2, 3)})
roles = net.meta.get("roles")
from collections import Counter
print("roles of the pairs:", Counter((roles[int(a)], roles[int(b)]) for a, b in zip(np.minimum(net.role[si][one], net.role[sj][one]), np.maximum(net.role[si][one], net.role[sj][one]))).most_common(6))
lens = np.column_stack([st.len3[ri], st.len3[rj]])[one]
print("length of the two vessels um: median of the shorter", round(1000 * float(np.median(lens.min(1))), 1), "of the longer", round(1000 * float(np.median(lens.max(1))), 1))
for q in np.flatnonzero(one & ~same_strand & ~share_end)[:4]:
    print(" example at", round(float(px[q]), 4), round(float(py[q]), 4), "bed", int(net.bed[si[q]]), "angle", round(float(ang[q]), 1), "depths um", round(1000 * float(zi[q]), 2), round(1000 * float(zj[q]), 2), "lumens", round(float(net.diameter_um[si[q]]), 2), round(float(net.diameter_um[sj[q]]), 2), "to junction um", round(1000 * float(dj[q]), 1), "vessel lengths um", (1000 * st.len3[[ri[q], rj[q]]]).round(1))
