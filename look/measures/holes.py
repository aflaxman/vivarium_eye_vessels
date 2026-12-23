"""The dark places between the threads: how many circles of a given radius fit into them, per mm2, and their shape.
python holes.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.measure import regionprops, label
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 3
R = (10, 14, 18, 22, 27, 33)


def holes(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    c = centre(p)
    d = nd.distance_transform_edt(~c)
    zone = nd.zoom(((d > 12)).astype(float), Z, order=0) > 0.5   # farther than 120 um from the centre
    ring = nd.zoom(((d > 1) & (d <= 12)).astype(float), Z, order=0) > 0.5
    q = nd.gaussian_filter(nd.zoom(p, Z, order=3), 0.5 * Z)
    dark = q < 62
    far = nd.distance_transform_edt(dark) * 10 / Z
    top = (far == nd.maximum_filter(far, size=2 * Z + 1)) & (far > 5)
    out = []
    for m in (zone, ring):
        m = m[: q.shape[0], : q.shape[1]]
        area = m.sum() * (0.01 / Z) ** 2
        v = far[top & m]
        out.append([(v > r).sum() / area for r in R] + [100 * (dark & m).sum() / m.sum()])
    lab = label(dark & zone[: q.shape[0], : q.shape[1]], connectivity=1)
    g = [r for r in regionprops(lab) if r.area > (15 * Z / 10) ** 2]
    a = np.array([r.area for r in g]) * (10 / Z) ** 2
    ecc = np.array([r.minor_axis_length / max(r.major_axis_length, 1e-9) for r in g]); sol = np.array([r.solidity for r in g])
    w = a / a.sum()
    return out, len(g), np.average(ecc, weights=w), np.average(sol, weights=w)


if __name__ == "__main__":
    print(f"{'':10s} beyond 120 um: circles per mm2 of radius over " + " ".join(f"{r:4d}" for r in R) + " um, dark % | within 120 um the same | cells, slim, solid")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        o, k, e, s = holes(path)
        print(f"{n:10s} {'':45s}" + " ".join(f"{v:4.0f}" if v >= 10 else f"{v:4.1f}" for v in o[0]) + " | " + " ".join(f"{v:4.0f}" if v >= 10 else f"{v:4.1f}" for v in o[1]) + f" | {k:4d} {e:.2f} {s:.2f}")
