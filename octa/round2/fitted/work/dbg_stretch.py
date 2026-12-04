import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import pattern as P
from scipy.spatial import cKDTree
for stretch, cand, gap, passes in ((1.0, 8, 0.70, 2), (1.6, 8, 0.70, 2), (1.6, 8, 0.70, 4), (1.6, 16, 0.70, 4), (2.0, 16, 0.75, 4), (1.6, 8, 0.80, 3)):
    p = dict(P.PATTERN, cell_candidates=cand, cell_gap=gap, cell_passes=passes, cell_yield=1.0)
    m = P.bed_mesh(3, 100, (-1, -1, 1, 1), lambda xy: np.full(len(xy), 208.0), lambda xy: (np.zeros(len(xy)), np.full(len(xy), stretch)), lambda xy: np.zeros(len(xy), int), p, pad=0.2)
    xy = m["cell_xy"]
    inner = (np.abs(xy[:, 0]) < 0.9) & (np.abs(xy[:, 1]) < 0.9)
    d, j = cKDTree(xy).query(xy, k=2)
    v = xy[j[:, 1]] - xy
    ang = np.degrees(np.arctan2(np.abs(v[:, 1]), np.abs(v[:, 0])))[inner]
    # cells: second moments from Voronoi edges (use the neighbours through the foam edges)
    l, r = m["left"], m["right"]
    dv = xy[r] - xy[l]
    w = np.hypot(m["vertex"][m["a"], 0] - m["vertex"][m["b"], 0], m["vertex"][m["a"], 1] - m["vertex"][m["b"], 1])
    ea = np.degrees(np.arctan2(np.abs(m["vertex"][m["a"], 1] - m["vertex"][m["b"], 1]), np.abs(m["vertex"][m["a"], 0] - m["vertex"][m["b"], 0])))
    print(f"stretch {stretch} cand {cand} gap {gap} passes {passes}: cells/mm2 {inner.sum() / 3.24:.0f}  nearest-neighbour distance {1e3 * d[inner, 1].mean():.0f} um, share of nearest neighbours across the axis (>45 deg) {(ang > 45).mean():.2f}; "
          f"edge length along axis (<30 deg) share {(w[ea < 30].sum() / w.sum()):.2f}, across (>60) {(w[ea > 60].sum() / w.sum()):.2f}, mean edge {1e3 * w.mean():.0f} um")
