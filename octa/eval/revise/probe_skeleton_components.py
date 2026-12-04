"""Probe: is the skeleton of a mask without its small components the skeleton of the mask, restricted to the kept components?"""
import sys, time
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import filters, metrics

rng = np.random.default_rng(0)
EIGHT = np.ones((3, 3), bool)
bad = 0
n = 0
t_skel = t_edt = 0.0
for trial in range(300):
    size = int(rng.choice([64, 91, 128, 304]))
    kind = trial % 3
    if kind == 0:
        m = rng.random((size, size)) < rng.uniform(0.05, 0.6)
    elif kind == 1:
        m = ndi.gaussian_filter(rng.normal(size=(size, size)), rng.uniform(0.5, 2.5)) > rng.uniform(-0.2, 0.6)
    else:
        m = filters.vesselness_map(ndi.gaussian_filter(rng.normal(size=(size, size)).astype(np.float32), 1.0), (1.0, 2.0), 1.0, 0.5) > rng.uniform(0.02, 0.3)
    valid = np.ones_like(m)
    if trial % 2:
        valid[size // 2 : size // 2 + 12, 3:15] = False
    lab, k = ndi.label(m, structure=EIGHT)
    sizes = np.bincount(lab.ravel())
    t0 = time.perf_counter()
    whole = metrics.skeleton(m & valid)
    t_skel += time.perf_counter() - t0
    for ms in (3, 6, 10, 20, 40):
        direct = metrics.skeleton(filters.remove_small(m, ms) & valid)
        keep = sizes >= ms
        keep[0] = False
        via = whole & keep[lab]
        n += 1
        if not np.array_equal(direct, via):
            bad += 1
    t0 = time.perf_counter()
    ndi.distance_transform_edt(~whole)
    t_edt += time.perf_counter() - t0
print("cases", n, "differ", bad, "skeleton s/case", t_skel / 300, "edt s/case", t_edt / 300)
