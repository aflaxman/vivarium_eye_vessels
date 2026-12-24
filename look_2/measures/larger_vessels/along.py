"""Brightness of the fine lines along themselves and from line to line: python along.py NAME=PICTURE ...
Ridges of the picture (sigma 6 um) away from the larger vessels (25 um) and 0.3 mm and more from the middle: pieces between junctions of 80 um or more; brightness 0-255 at the ridge."""
import sys
sys.path.insert(0, "/dev/shm/look2")
from larger import *
from skimage.feature import hessian_matrix, hessian_matrix_eigvals


def lines_of(raw, least=80.0, low=0.0):
    p = at_the_tissue(raw, REF).astype(float); up = 4; um = 10.0 / up; big = nd.zoom(p, up, order=3); g = nd.gaussian_filter(big, 6.0 / um); H = hessian_matrix(g, sigma=0.7, order="rc", use_gaussian_derivatives=False); ev = hessian_matrix_eigvals(H); ridge = -ev[1]  # the most negative
    s = skeletonize((ridge > np.percentile(ridge, 62)) & (g > 45)); wide = larger(raw)[4]; away = nd.distance_transform_edt(~nd.zoom(wide.astype(float), big.shape[0] / wide.shape[0], order=1).__gt__(0.5)) * um; m, _, _ = middle_of(p); m = nd.zoom(m.astype(float), big.shape[0] / m.shape[0], order=1) > 0.5; out = nd.distance_transform_edt(~m) * um; s &= (away > 25) & (out > 250)
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; s &= ~nd.binary_dilation(s & (nb >= 3), np.ones((3, 3))); lab, n = nd.label(s, np.ones((3, 3))); size = np.bincount(lab.ravel(), minlength=n + 1) * um * 1.12; vals = []
    idx = nd.find_objects(lab)
    for k in range(1, n + 1):
        if size[k] < least: continue
        sl = idx[k - 1]; q = np.argwhere(lab[sl] == k) + [sl[0].start, sl[1].start]; e = q[np.argmax(((q - q.mean(0)) ** 2).sum(1))]; o = np.argsort(((q - e) ** 2).sum(1)); v = big[q[o, 0], q[o, 1]]; vals.append(v)
    return vals, size[1:]


def numbers(raw):
    v, size = lines_of(raw); m = np.array([q.mean() for q in v]); within = np.array([q.std() for q in v]); n = len(v); l = np.array([len(q) for q in v]) * 2.5 * 1.12
    ac = []
    for lag in (6, 12, 20): a = [np.mean((q[:-lag] - q.mean()) * (q[lag:] - q.mean())) for q in v if len(q) > lag + 8]; ac.append(np.mean(a) / np.mean(within**2))
    return [n / 9.0, float(np.median(l)), float(np.percentile(l, 90)), m.mean(), m.std(), float(np.sqrt(np.mean(within**2))), float(np.mean([(q < 60).mean() for q in v])), *ac]


if __name__ == "__main__":
    kinds = {}; print("pieces a mm2 | length median, 90 % um | mean height | sd between pieces | sd within | share below 60 | correlation along at 15, 30, 50 um")
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); v = numbers(G(f)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:12s} " + " ".join(f"{q:7.2f}" for q in v))
    for k, v in kinds.items(): print(f"MEAN {k:7s} " + " ".join(f"{q:7.2f}" for q in np.mean(v, 0))); print(f"sd   {k:7s} " + " ".join(f"{q:7.2f}" for q in np.std(v, 0, ddof=1)))
