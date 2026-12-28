"""uneven.py NAME=PICTURE ... : where the unevenness of the grey of a deep picture sits. The grey of the tissue 0.15 mm and more
outside the dark middle under Gaussians of 0.1 to 0.6 mm: spread over its mean, whole, without a plane (tilt) and without a
plane and a trend with the distance from the middle; and the trend itself in rings."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

yy, xx = np.mgrid[:300, :300] / 100.0


def dark_middle(q):
    s = nd.gaussian_filter(q, 6)
    low = s < 0.45 * np.median(s)
    lab, n = nd.label(low)
    if n == 0:
        return np.zeros(q.shape, bool)
    # the largest dark place within 0.6 mm of the centre
    near = np.hypot(yy - 1.5, xx - 1.5) < 0.6
    sizes = np.bincount(lab[near].ravel(), minlength=n + 1); sizes[0] = 0
    return nd.binary_fill_holes(lab == sizes.argmax())


def read(q):
    q = np.asarray(q, float)
    mid = dark_middle(q)
    away = nd.distance_transform_edt(~mid) / 100.0
    ok = (away > 0.15) & ~((yy < 0.45) & (xx < 0.45))
    mean = q[ok].mean(); out = {"area": mid.sum() / 1e4}
    for mm in (0.1, 0.2, 0.3, 0.4, 0.6):
        w = nd.gaussian_filter(ok.astype(float), mm * 100)
        g = nd.gaussian_filter(np.where(ok, q, 0.0), mm * 100) / np.maximum(w, 1e-6) / mean
        k = ok & (w > 0.5)
        A = np.c_[np.ones(k.sum()), xx[k] - 1.5, yy[k] - 1.5]
        v = g[k]; r = v - A @ np.linalg.lstsq(A, v, rcond=None)[0]
        d = away[k]; B = np.c_[A, d, d**2]
        s = v - B @ np.linalg.lstsq(B, v, rcond=None)[0]
        out[mm] = (v.std(), r.std(), s.std())
    rings = [(0.15, 0.3), (0.3, 0.5), (0.5, 0.8), (0.8, 1.1), (1.1, 1.5)]
    out["rings"] = [q[ok & (away >= a) & (away < b)].mean() / mean for a, b in rings]
    return out


if __name__ == "__main__":
    for g in sys.argv[1:]:
        name, path = g.split("=", 1)
        o = read(np.asarray(Image.open(path).convert("L")))
        print(f"{name:11s} area {o['area']:.2f} |", " | ".join(f"{mm}: {o[mm][0]:.3f} {o[mm][1]:.3f} {o[mm][2]:.3f}" for mm in (0.1, 0.2, 0.3, 0.4, 0.6)), "| rings", " ".join(f"{v:.2f}" for v in o["rings"]))
