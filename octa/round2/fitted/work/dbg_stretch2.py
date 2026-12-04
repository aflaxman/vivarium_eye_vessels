import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import pattern as P
p = dict(P.PATTERN, cell_candidates=8, cell_gap=0.70, cell_passes=2, cell_yield=1.0)
m = P.bed_mesh(3, 100, (-1.6, -1.6, 1.6, 1.6), lambda xy: np.full(len(xy), 208.0), lambda xy: (np.zeros(len(xy)), np.ones(len(xy))), lambda xy: np.zeros(len(xy), int), p, pad=0.2)
for s in (1.0, 1.3, 1.6, 2.0):
    xy = m["cell_xy"] * np.array([s, 1 / s])
    f = P.foam(xy, np.full(len(xy), 0.5))
    v = f["vertex"]
    ok = (np.abs(v[f["a"]]).max(axis=1) < 0.6) & (np.abs(v[f["b"]]).max(axis=1) < 0.6)
    a, b = f["a"][ok], f["b"][ok]
    w = np.hypot(*(v[a] - v[b]).T)
    ea = np.degrees(np.arctan2(np.abs(v[a, 1] - v[b, 1]), np.abs(v[a, 0] - v[b, 0])))
    print(f"affine stretch {s}: edge length along (<30 deg) {w[ea < 30].sum() / w.sum():.2f}, across (>60) {w[ea > 60].sum() / w.sum():.2f}, length per area {w.sum() / 1.44:.1f}")
