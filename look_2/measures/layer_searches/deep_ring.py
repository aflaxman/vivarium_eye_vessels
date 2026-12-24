"""The grain of the dark middle of a deep picture by the distance from the nearest vessel (um): mean grey and 90th percentile over the plateau.  python deep_ring.py NAME=PICTURE ..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
E = np.array([20, 50, 90, 140, 200, 280, 380, 520])


def ring(p):
    p = np.asarray(p, float); w = p.shape[0]; yy, xx = np.mgrid[:w, :w]; corner = (yy < 45) & (xx < 45); top = np.percentile(p[~corner], 99.5); s = nd.gaussian_filter(p, 1.0); m = (s > 0.30 * top) & ~corner
    lab, k = nd.label(m, np.ones((3, 3))); size = nd.sum(m, lab, np.arange(1, k + 1)); m = np.isin(lab, 1 + np.flatnonzero(size >= 12)); d = 10 * nd.distance_transform_edt(~m); near = np.hypot(yy - w / 2, xx - w / 2) < 75
    return [float(p[near & (d >= a) & (d < b)].mean() / top) for a, b in zip(E[:-1], E[1:])] + [float(np.percentile(p[near & (d >= a) & (d < b)], 90) / top) for a, b in zip(E[:-1], E[1:])]


if __name__ == "__main__":
    print("um from the nearest vessel   " + " ".join(f"{a}-{b}".rjust(8) for a, b in zip(E[:-1], E[1:])))
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = ring(np.asarray(Image.open(path).convert("L"))); print(f"{n:14s} mean        " + " ".join(f"{x:8.3f}" for x in v[:7])); print(f"{'':14s} 90th        " + " ".join(f"{x:8.3f}" for x in v[7:]))
