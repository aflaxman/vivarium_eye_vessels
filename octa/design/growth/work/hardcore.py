"""Calibrate the hard-core choice of cell centres: density reached and foam length against
the hard-core distance, for 1 to 4 passes, on a tissue-fixed parent lattice."""
import sys, time
import numpy as np
from scipy.spatial import cKDTree, Voronoi
import tissue
from beds import foam

def choose(points, d, priority, passes):
    tree = cKDTree(points)
    near = tree.query_ball_point(points, d)
    count = np.array([len(c) for c in near])
    i = np.repeat(np.arange(len(points)), count)
    j = np.concatenate([np.asarray(c, dtype=np.int64) for c in near])
    m = i != j
    i, j = i[m], j[m]
    # symmetric: in conflict if within the larger of the two distances
    i, j = np.r_[i, j], np.r_[j, i]
    chosen = np.zeros(len(points), bool)
    open_ = np.ones(len(points), bool)
    for _ in range(passes):
        live = open_[i] & open_[j]
        beaten = np.zeros(len(points), bool)
        beaten[i[live & (priority[j] > priority[i])]] = True
        new = open_ & ~beaten
        chosen |= new
        blocked = np.zeros(len(points), bool)
        blocked[i[new[j]]] = True
        open_ &= ~new & ~blocked
    return chosen

seed, side = 5, 3.0
for parent in (0.023, 0.02):
    pts, ci, cj = tissue.lattice(seed, 999, parent, (0, side, 0, side), 0.45)
    lam = len(pts) / side**2
    pri = tissue.hash01(seed, 998, ci, cj)
    for rho in (120.0, 265.0, 380.0):
        for passes in (1, 2, 3, 4):
            for c in (0.60, 0.70, 0.78, 0.84):
                K = 8.0
                pre = tissue.hash01(seed, 997, ci, cj) < K * rho / lam
                P, pr = pts[pre], pri[pre]
                d = np.full(len(P), c / np.sqrt(rho))
                t0 = time.time()
                ch = choose(P, d, pr, passes)
                dt = time.time() - t0
                C = P[ch]
                inner = (C[:, 0] > 0.3) & (C[:, 0] < side - 0.3) & (C[:, 1] > 0.3) & (C[:, 1] < side - 0.3)
                rho_out = inner.sum() / (side - 0.6) ** 2
                vert, edges, left, right = foam(C, np.full(len(C), 1 / np.sqrt(rho_out)))
                mid = 0.5 * (vert[edges[:, 0]] + vert[edges[:, 1]])
                ok = (mid[:, 0] > 0.3) & (mid[:, 0] < side - 0.3) & (mid[:, 1] > 0.3) & (mid[:, 1] < side - 0.3)
                L = np.hypot(*(vert[edges[ok, 0]] - vert[edges[ok, 1]]).T).sum() / (side - 0.6) ** 2
                # areas of the cells
                vor = Voronoi(C)
                areas = []
                for k in np.flatnonzero(inner):
                    reg = vor.regions[vor.point_region[k]]
                    if -1 in reg or len(reg) < 3:
                        continue
                    poly = vor.vertices[reg]
                    x, y = poly[:, 0], poly[:, 1]
                    areas.append(0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))))
                areas = np.array(areas)
                if passes in (1, 3) or c == 0.78:
                    print(f"parent {parent} K {K:.0f} rho {rho:.0f} passes {passes} c {c:.2f}: out/rho {rho_out / rho:.3f}  L/sqrt(rho_out) {L / np.sqrt(rho_out):.3f}  area CV {areas.std() / areas.mean():.3f}  A*L^2 {areas.mean() * L**2:.2f}  {dt:.2f} s for {len(P)} candidates")
    break
