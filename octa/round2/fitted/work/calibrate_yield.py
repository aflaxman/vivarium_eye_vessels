"""Islands that stay per island asked for, and the length of the foam, on uniform fields: the
numbers of PATTERN["cell_yield"] and of pattern.FOAM_LENGTH. Usage: calibrate_yield.py PROTO"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import pattern as P

p = dict(P.PATTERN, cell_yield=((1.0, 1.0), (4.0, 1.0)))
rows = []
for aspect in (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0):
    got, length = [], []
    for seed in (11, 12, 13):
        for n in (150.0, 260.0):
            ax = P.Noise(seed, 7, (0.4, 1.0), components=2)
            def fields(xy):
                ang = 0.5 * np.arctan2(ax(xy[:, 0], xy[:, 1], 1), ax(xy[:, 0], xy[:, 1], 0))
                return dict(n=np.full(len(xy), n), aspect=np.full(len(xy), aspect), axis=ang, kind=np.zeros(len(xy), int))
            m = P.bed_mesh(seed, 100, (-1.0, -1.0, 1.0, 1.0), fields, p, pad=0.3)
            c = m["cell_xy"]
            inside = (np.abs(c[:, 0]) < 0.9) & (np.abs(c[:, 1]) < 0.9)
            v = m["vertex"]
            mid = 0.5 * (v[m["a"]] + v[m["b"]])
            sel = (np.abs(mid[:, 0]) < 0.9) & (np.abs(mid[:, 1]) < 0.9)
            L = np.hypot(*(v[m["a"]] - v[m["b"]]).T)[sel].sum() / 3.24
            got.append(inside.sum() / 3.24 / n)
            length.append(L / np.sqrt(inside.sum() / 3.24))
    rows.append((aspect, float(np.mean(got)), float(np.mean(length))))
    print(f"aspect {aspect}: yield {np.mean(got):.3f} (sd {np.std(got):.3f}), length over sqrt(islands) {np.mean(length):.3f}")
print("cell_yield=(" + ", ".join(f"({a}, {y:.3f})" for a, y, _ in rows) + "),")
print("foam_length=(" + ", ".join(f"({a}, {s:.3f})" for a, _, s in rows) + "),")
