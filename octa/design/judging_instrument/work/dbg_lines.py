import sys
sys.path.insert(0, "measure_code")
import numpy as np
import measures as ms, test_measures as tm
rng = np.random.default_rng(41)
scan = tm.synthetic_scan(rng, noise_cv=0.12)
img = np.clip(scan["img"] + rng.normal(0, 5, scan["img"].shape), 0, 255)
valid = np.ones(img.shape, dtype=bool)
e = ms.line_events(img, valid, 200.0, 0)
print({k: v for k, v in e.items()})
g = img
n = g.shape[0]
corr = np.array([np.corrcoef(g[i], g[i+1])[0,1] for i in range(n-1)])
print("corr median", np.median(corr), "robust sd", ms.robust_sd(corr), "min", corr.min(), np.argmin(corr), "5 lowest", np.sort(corr)[:5])
print("corr 52..62", np.round(corr[52:63], 3))
from scipy import ndimage as ndi
base = ndi.median_filter(corr, size=13, mode="nearest")
rest = corr - base
print("rsd of rest", ms.robust_sd(rest), "largest drops", np.round(np.sort(-rest)[-6:][::-1] if False else np.sort(base - corr)[-6:], 3), np.argsort(base - corr)[-6:])
for shift, row in ((4, 100), (-3, 200), (1, 150), (2, 250)):
    b = tm.plant_break(img, row, shift)
    c2 = np.array([np.corrcoef(b[i], b[i+1])[0,1] for i in range(n-1)])
    print("planted break", shift, "px at", row, ": corr at boundary", np.round(c2[row-3:row+2], 3))
