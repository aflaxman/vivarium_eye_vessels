import sys
import numpy as np
import crossings as cr, netlib as nl
for design in ("mesh", "growth", "units"):
    net = nl.load(design, "fovea3_2001")
    A = np.flatnonzero(net.tree & (net.kind == 1)); V = np.flatnonzero(net.tree & (net.kind == 2))
    i, j, t, u, px, py = cr.cross_points(net.x[net.a[A]], net.y[net.a[A]], net.x[net.b[A]], net.y[net.b[A]], net.x[net.a[V]], net.y[net.a[V]], net.x[net.b[V]], net.y[net.b[V]])
    ok = (np.abs(px) <= 1.5) & (np.abs(py) <= 1.5)
    i, j, t, u, px, py = i[ok], j[ok], t[ok], u[ok], px[ok], py[ok]
    sa, sv = A[i], V[j]
    za = net.depth[net.a[sa]] + t * (net.depth[net.b[sa]] - net.depth[net.a[sa]])
    zv = net.depth[net.a[sv]] + u * (net.depth[net.b[sv]] - net.depth[net.a[sv]])
    gap = np.abs(za - zv) - net.radius[sa] - net.radius[sv]
    order = np.argsort(gap)
    print(design, "pairs", len(gap), "colliding", int((gap < 0).sum()))
    for k in order[:6]:
        print(f"   at ({px[k]:.3f},{py[k]:.3f}) artery {net.diameter_um[sa[k]]:.1f} um depth {1000*za[k]:.1f} (ends {1000*net.depth[net.a[sa[k]]]:.1f},{1000*net.depth[net.b[sa[k]]]:.1f}; seg {1000*net.length2[sa[k]]:.0f} um) vein {net.diameter_um[sv[k]]:.1f} um depth {1000*zv[k]:.1f} (ends {1000*net.depth[net.a[sv[k]]]:.1f},{1000*net.depth[net.b[sv[k]]]:.1f}; seg {1000*net.length2[sv[k]]:.0f} um) gap {1000*gap[k]:.1f}")
    # the same test in space: least distance between the two axes of each crossing pair, less the radii
    def seg_dist(p1, p2, q1, q2):
        d1, d2, r = p2 - p1, q2 - q1, p1 - q1
        a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
        b, c = (d1 * d2).sum(1), (d1 * r).sum(1)
        den = a * e - b * b
        s = np.clip(np.where(den > 1e-18, (b * f - c * e) / np.maximum(den, 1e-18), 0.0), 0, 1)
        tt = np.clip((b * s + f) / np.maximum(e, 1e-18), 0, 1)
        s = np.clip((b * tt - c) / np.maximum(a, 1e-18), 0, 1)
        return np.linalg.norm((p1 + d1 * s[:, None]) - (q1 + d2 * tt[:, None]), axis=1)
    P = lambda idx, end: np.column_stack([net.x[end[idx]], net.y[end[idx]], net.depth[end[idx]]])
    d3 = seg_dist(P(sa, net.a), P(sa, net.b), P(sv, net.a), P(sv, net.b)) - net.radius[sa] - net.radius[sv]
    print("   in space (least distance between the axes less the radii): colliding", int((d3 < 0).sum()), "of", len(d3), "; least", round(1000 * d3.min(), 1), "um")
