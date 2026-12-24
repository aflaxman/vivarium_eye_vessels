"""Which way the larger vessels run, by the side of the fovea: python ways.py NAME=PICTURE ...
For the ring 0.5-1.5 mm: mean cos of twice the angle (1 horizontal, -1 vertical) and mean cos of twice the angle to the radius (1 towards the fovea, -1 round it), left and right of the fovea and above and below it."""
import sys
sys.path.insert(0, "/dev/shm/look2")
from larger import *


def ways(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; cy, cx = nd.center_of_mass(m); ys, xs = np.nonzero(s)
    out, at, t = np.hypot(ys - cy, xs - cx) * UM, np.arctan2(ys - cy, xs - cx), way[ys, xs]; v = []
    side = np.abs(np.cos(at)) > np.sqrt(0.5)
    for lo, hi in ((400, 900), (900, 1500)):
        for w in (side, ~side):
            k = w & (out > lo) & (out < hi); v += [float(np.cos(2 * t[k]).mean()), float(np.cos(2 * (t[k] - at[k])).mean()), int(k.sum()) * UM * 1.12 / 1000]
    return v


if __name__ == "__main__":
    kinds = {}; print(" " * 14, "0.4-0.9 mm: beside (cos 2 way, cos 2 to radius, mm), above and below | 0.9-1.5 mm: the same")
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); v = ways(G(f)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:14s} " + " | ".join(f"{v[3*i]:6.2f} {v[3*i+1]:6.2f} {v[3*i+2]:5.1f}" for i in range(4)))
    for k, v in kinds.items():
        for w, q in ((np.mean(v, 0), "MEAN"), (np.std(v, 0, ddof=1), "sd")): print(f"{q:4s} {k:9s} " + " | ".join(f"{w[3*i]:6.2f} {w[3*i+1]:6.2f} {w[3*i+2]:5.1f}" for i in range(4)))
