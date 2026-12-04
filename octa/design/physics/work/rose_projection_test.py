"""Is the 'both' slab of ROSE-1 the pixel-wise maximum of the two slabs, their mean, or neither?"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
import realdata

svc = {r["key"]: r for r in realdata.rose1("SVC")}
dvc = {r["key"]: r for r in realdata.rose1("DVC")}
both = {r["key"]: r for r in realdata.rose1("SVC_DVC")}
rows = []
for key in sorted(svc):
    a, va = realdata.picture(svc[key]); b, vb = realdata.picture(dvc[key]); c, vc = realdata.picture(both[key])
    v = va & vb & vc
    mx, mean = np.maximum(a, b), 0.5 * (a + b)
    # regression of c on max: slope, intercept
    slope, intercept = np.polyfit(mx[v], c[v], 1)
    rows.append([np.corrcoef(mx[v], c[v])[0, 1], np.corrcoef(mean[v], c[v])[0, 1], np.corrcoef(a[v], c[v])[0, 1], np.corrcoef(b[v], c[v])[0, 1],
                 np.mean(np.abs(mx[v] - c[v])), np.mean(c[v] - mx[v]), slope, intercept, (c[v] >= mx[v] - 2).mean()])
rows = np.array(rows)
names = ["r(max,both)", "r(mean,both)", "r(svc,both)", "r(dvc,both)", "mean|max-both|", "mean(both-max)", "slope", "intercept", "share both>=max-2"]
for name, col in zip(names, rows.T):
    print(f"{name:20s} median {np.median(col):7.3f}  min {col.min():7.3f}  max {col.max():7.3f}")
