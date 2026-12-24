"""How bright the fine threads are: quantiles of the crest and of all places of the fine net: python ridge_heights.py KIND=PIC ..."""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from larger import *
from skimage.feature import peak_local_max
Q = (5, 10, 25, 50, 75, 90, 95, 99)


def of_picture(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; away = nd.distance_transform_edt(~m) * UM
    soft = nd.gaussian_filter(big, 1.0); field = (nd.distance_transform_edt(~s) * UM > 45) & (away > 60); field[:10] = field[-10:] = field[:, :10] = field[:, -10:] = False
    H = np.stack(np.gradient(np.stack(np.gradient(soft), 0), axis=(1, 2)), 0); a, b, c = H[0, 0], H[1, 1], 0.5 * (H[0, 1] + H[1, 0]); low = 0.5 * (a + b) - np.sqrt(0.25 * (a - b) ** 2 + c**2); t = 0.5 * np.arctan2(2 * c, a - b); n1 = low - (a * np.cos(t) ** 2 + 2 * c * np.sin(t) * np.cos(t) + b * np.sin(t) ** 2); u = np.where(np.abs(n1) < 1e-6, t, t + np.pi / 2)
    yy, xx = np.nonzero(field & (low < -0.002)); dy, dx = np.cos(u[yy, xx]), np.sin(u[yy, xx]); v = soft[yy, xx]; f = lambda k: nd.map_coordinates(soft, [yy + k * dy, xx + k * dx], order=1); crest = (v >= f(1.0)) & (v >= f(-1.0)); h = v[crest]; along = float(crest.sum() / field.sum())
    every = soft[field]; return [along * 100, *np.percentile(h, Q), h.std() / h.mean(), *np.percentile(every, Q), every.std() / every.mean()]


if __name__ == "__main__":
    kinds = {}
    for g in sys.argv[1:]:
        n, f = g.split("=", 1); v = of_picture(G(f)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:9s}" + " ".join(f"{q:5.2f}" for q in v), flush=True)
    print(" " * 9 + "crest%  crest quantiles 5 10 25 50 75 90 95 99 | sd/mean | all places the same | sd/mean")
    for k, v in kinds.items(): print(f"MEAN {k:5s}" + " ".join(f"{q:5.2f}" for q in np.mean(v, 0)))
