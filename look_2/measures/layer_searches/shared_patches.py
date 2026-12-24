"""Are the bright and dim patches of a picture the scan's or the vessels'? The slow part (sd 120 um) of the log local mean of the superficial and of the deep picture of one eye, outside 0.75 mm: its size in each and how alike the two are.
python shared_patches.py NAME=SUPERFICIAL,DEEP ..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
G = lambda p: np.asarray(Image.open(p).convert("L").resize((300, 300), Image.BICUBIC)).astype(float)
yy, xx = np.mgrid[:300, :300]; OK = (np.hypot(yy - 150, xx - 150) > 75) & ~((yy < 45) & (xx < 45))


def slow(p, s=12.0, clip=None):
    q = np.minimum(p, np.percentile(p[OK], 97)) if clip else p; w = nd.gaussian_filter(OK.astype(float), s); m = nd.gaussian_filter(np.where(OK, q, 0.0), s) / np.maximum(w, 1e-6); return np.log(np.maximum(m, 1.0)), w > 0.6


if __name__ == "__main__":
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); u, v = (G(p) for p in f.split(",")); out = []
        for s in (6.0, 12.0, 24.0):
            (p, k), (q, _) = slow(u, s, True), slow(v, s, True); k &= OK; p, q = p[k] - p[k].mean(), q[k] - q[k].mean(); A = np.c_[(xx - 150)[k], (yy - 150)[k], np.hypot(xx - 150, yy - 150)[k]] / 150.0; A = np.c_[A, np.ones(len(A))]; r = lambda z: z - A @ np.linalg.lstsq(A, z, rcond=None)[0]; p2, q2 = r(p), r(q); out.append((p.std(), q.std(), np.corrcoef(p, q)[0, 1], p2.std(), q2.std(), np.corrcoef(p2, q2)[0, 1]))
        print(f"{n:12s}" + " | ".join(f"{o[0]:.3f} {o[1]:.3f} r {o[2]:+.2f}; flat {o[3]:.3f} {o[4]:.3f} r {o[5]:+.2f}" for o in out))
