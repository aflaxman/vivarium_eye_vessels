"""Places without any vessel, away from the vessel-free middle: python voids.py NAME=PICTURE ...
Outside 0.15 mm from the middle's edge: how many places a mm2 hold a circle of 20, 27, 35, 45 and 60 um radius below height 70 of the smoothed picture, and the share of the area that such circles cover."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from outline import G, REF, at_the_tissue, middle_of
R = (20, 27, 35, 45, 60)


def voids(raw, height=70):
    p = at_the_tissue(raw, REF).astype(float); m, big, um = middle_of(p); away = nd.distance_transform_edt(~m) * um; ok = away > 150; dark = big < height; dark[:, 0] = dark[:, -1] = dark[0] = dark[-1] = True; d = nd.distance_transform_edt(dark) * um; h, w = d.shape; yy, xx = np.mgrid[:h, :w]; border = np.minimum(np.minimum(yy, xx), np.minimum(h - 1 - yy, w - 1 - xx)) * um; area = ok.sum() * um**2 / 1e6; out = []
    for r in R:
        k = (d >= r) & ok & (border >= r); lab, n = nd.label(k); cover = nd.distance_transform_edt(~k) * um <= r; out += [n / area, float((cover & ok).sum() * um**2 / 1e6 / area)]
    return out


if __name__ == "__main__":
    kinds = {}; print("radius um " + " ".join(f"|   {r}: a mm2, share " for r in R))
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = voids(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:14s}" + " | ".join(f"{v[2 * i]:6.2f} {v[2 * i + 1]:.4f}" for i in range(len(R))))
    for k, v in kinds.items():
        a, s = np.mean(v, 0), np.std(v, 0, ddof=1) if len(v) > 1 else np.zeros(len(v[0])); print(f"MEAN {k:9s}" + " | ".join(f"{a[2 * i]:6.2f} {a[2 * i + 1]:.4f}" for i in range(len(R)))); print(f"  sd {k:9s}" + " | ".join(f"{s[2 * i]:6.2f} {s[2 * i + 1]:.4f}" for i in range(len(R))))
