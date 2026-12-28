"""Bright and dim, sharp and hazy patches of a deep picture outside 0.75 mm: the sd of the log of the local mean at 60, 120 and 240 um, the same of the local contrast (local sd over local mean), and how the two go together at 120 um.
python patches.py NAME=PICTURE ..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
yy, xx = np.mgrid[:300, :300]; OK = (np.hypot(yy - 150, xx - 150) > 75) & ~((yy < 45) & (xx < 45))


def patches(p):
    q = np.asarray(p, float); q = q if q.shape == (300, 300) else np.asarray(Image.fromarray(np.asarray(p, np.uint8)).resize((300, 300), Image.BICUBIC), float); q = np.minimum(q, np.percentile(q[OK], 97)); out = []; keep = {}
    for s in (6.0, 12.0, 24.0):
        w = nd.gaussian_filter(OK.astype(float), s); f = lambda a: nd.gaussian_filter(np.where(OK, a, 0.0), s) / np.maximum(w, 1e-6); m = np.maximum(f(q), 1.0); v = np.sqrt(np.maximum(f(q**2) - m**2, 1e-6)); k = OK & (w > 0.6); a, b = np.log(m[k]), np.log(v[k] / m[k]); keep[s] = (a, b); out.append((a.std(), b.std()))
    a, b = keep[12.0]; return [float(o[0]) for o in out] + [float(o[1]) for o in out] + [float(np.corrcoef(a, b)[0, 1])]


if __name__ == "__main__":
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = patches(np.asarray(Image.open(path).convert("L"))); print(f"{n:12s} mean at 60, 120, 240 um {v[0]:.3f} {v[1]:.3f} {v[2]:.3f} | contrast {v[3]:.3f} {v[4]:.3f} {v[5]:.3f} | together {v[6]:+.2f}")
