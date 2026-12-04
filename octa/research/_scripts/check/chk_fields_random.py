"""Section 6.3 again: a smooth field at absolute coordinates and points drawn tile by tile
do not depend on the field of view."""
import json, time
import numpy as np
import chk_lib as L
from vivarium_eye_vessels.retina import geometry

state, nodes = L.grow(2001)
key = geometry._eye_key(state)
waves = geometry._waves(key, 7, (0.05, 0.15))
def grid(half, step=0.01):
    n = int(round(2 * half / step)); ax = (np.arange(n) + 0.5) * step - half
    gx, gy = np.meshgrid(ax, ax); return np.column_stack([gx.ravel(), gy.ravel()]), n
g3, n3 = grid(1.5); g6, n6 = grid(3.0)
f3 = geometry._noise(g3, waves).reshape(n3, n3)
f6 = geometry._noise(g6, waves).reshape(n6, n6)
crop = f6[150:450, 150:450]
out = {"max_abs_difference_3mm_vs_crop_of_6mm": float(np.abs(f3 - crop).max()), "bitwise_equal": bool(np.array_equal(f3, crop)), "mean": float(f6.mean()), "sd": float(f6.std())}
t0 = time.perf_counter(); geometry._noise(np.random.default_rng(0).uniform(-3, 3, (450000, 2)), waves); out["seconds_450000_points"] = time.perf_counter() - t0
other_stream = geometry._noise(g6, geometry._waves(key, 8, (0.05, 0.15)))
out["correlation_with_another_stream"] = float(np.corrcoef(f6.ravel(), other_stream)[0, 1])

def tile_points(xmin, xmax, ymin, ymax, stream=9, tile=0.5, density=400.0, offset=1000):
    pts = []
    for ix in range(int(np.floor(xmin / tile)), int(np.floor(xmax / tile)) + 1):
        for iy in range(int(np.floor(ymin / tile)), int(np.floor(ymax / tile)) + 1):
            rng = np.random.default_rng([int(key), stream, ix + offset, iy + offset])
            n = rng.poisson(density * tile * tile)
            p = (np.array([ix, iy]) + rng.random((n, 2))) * tile
            pts.append(p)
    p = np.vstack(pts)
    return p[(p[:, 0] >= xmin) & (p[:, 0] < xmax) & (p[:, 1] >= ymin) & (p[:, 1] < ymax)]
a = tile_points(-1.5, 1.5, -1.5, 1.5)
b = tile_points(-3.0, 3.0, -3.0, 3.0)
b = b[(np.abs(b[:, 0]) < 1.5) & (np.abs(b[:, 1]) < 1.5) & (b[:, 0] >= -1.5) & (b[:, 1] >= -1.5)]
c = tile_points(-0.7, 2.3, -2.1, 0.9)
inter = lambda p: p[(p[:, 0] >= -0.7) & (p[:, 0] < 1.5) & (p[:, 1] >= -1.5) & (p[:, 1] < 0.9)]
srt = lambda p: p[np.lexsort((p[:, 1], p[:, 0]))]
out["tile_points_in_3mm_field"] = int(len(a))
out["same_points_from_the_6mm_field"] = bool(np.array_equal(srt(a), srt(b)))
out["same_points_from_a_shifted_field_in_the_overlap"] = bool(np.array_equal(srt(inter(a)), srt(inter(c))))
print(json.dumps(out, indent=1))
