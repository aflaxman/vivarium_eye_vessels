"""How the fine threads run beside the wider vessels: the mean of cos and |sin| of twice the angle between a thread and the
nearest wider vessel (-1: square to it, +1: along it), by the distance from its wall; and how alike the directions of
threads are at 60, 120 and 200 um. python barbs.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.morphology import skeletonize, remove_small_objects
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 3
D = [(1, 4), (4, 7), (7, 11), (11, 16)]


def tensor(s, sigma):
    gy, gx = np.gradient(s)
    a, b, c = (nd.gaussian_filter(v, sigma) for v in (gx * gx, gy * gy, gx * gy))
    return np.exp(1j * (np.arctan2(2 * c, a - b) + np.pi)), np.hypot(a - b, 2 * c) / np.maximum(a + b, 1e-9)


def read(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    q = nd.zoom(p, Z, order=3)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=3).astype(float), Z, order=0) > 0.5
    out = out[: q.shape[0], : q.shape[1]]
    s = nd.gaussian_filter(q, 0.7 * Z)
    big = nd.gaussian_filter(q, 1.6 * Z)
    wide = nd.binary_opening(big > 135, iterations=int(0.9 * Z))
    wide = remove_small_objects(wide, int((30 * Z) * (1.8 * Z)))
    way_big, _ = tensor(nd.gaussian_filter(q, 1.8 * Z), 2.5 * Z)
    e = hessian_matrix_eigvals(hessian_matrix(q, sigma=1.0 * Z, order="rc", use_gaussian_derivatives=False))[1]
    ridge = np.maximum(-e, 0) * Z**2
    line = skeletonize(ridge > 0.10 * np.percentile(ridge, 95)) & ~nd.binary_dilation(wide, iterations=Z) & ~out
    way, sure = tensor(s, 1.1 * Z)
    d, at = nd.distance_transform_edt(~wide, return_indices=True)
    near = way_big[at[0], at[1]]
    rel = way * np.conj(near)
    res = []
    for a, b in D:
        r = line & (d > a * Z) & (d <= b * Z)
        res.append((rel[r].real.mean(), np.abs(rel[r].imag).mean(), r.sum()))
    # alike: directions of threads at a distance
    y, x = np.nonzero(line); pick = np.random.default_rng(1).choice(len(y), 9000, replace=False)
    y, x = y[pick], x[pick]; w = way[y, x]
    alike = []
    for lo, hi in ((5, 7), (11, 13), (19, 21), (30, 33)):
        i, j = np.triu_indices(2500, 1)
        far = np.hypot(y[i] - y[j], x[i] - x[j]) / Z
        k = (far > lo) & (far < hi)
        alike.append((w[i[k]] * np.conj(w[j[k]])).real.mean())
    return res, alike, wide.mean()


if __name__ == "__main__":
    print(f"{'':10s} wide%  |  along the vessel, by um from its wall: 10-40 40-70 70-110 110-160 | alike at 60 120 200 315 um")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        r, a, w = read(path)
        print(f"{n:10s} {100 * w:5.1f}  | " + " ".join(f"{v[0]:+6.2f}" for v in r) + " | " + " ".join(f"{v:+6.3f}" for v in a))
