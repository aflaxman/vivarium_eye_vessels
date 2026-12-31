"""repeats_noise.py NAME=UP1|DEEP1|UP2|DEEP2;... ... : how the part of a deep picture that changes between two scans of an eye is made (after `repeats.registered`): its size by the brightness of the place (mean of both), its grain (autocorrelation along x and y, along and across the vessels), and the powers that repeat and change, by wavelength."""
import os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage
from repeats import load, registered, warped, middle, coherence


def one(job):
    which, u1, d1, u2, d2 = job; u1, d1, u2, d2 = map(load, (u1, d1, u2, d2)); dy, dx, inside, said = registered(u1, d1, u2, d2); use = ndimage.binary_erosion(inside & ~middle(d1), iterations=3)
    p, q = (d1, d2) if which == "deep" else (u1, u2); q = warped(q, dy, dx, 5); sm = lambda z: ndimage.gaussian_filter(z, .6); p, q = sm(p), sm(q); p, q = p / p[use].mean(), q / q[use].mean()
    # greys of the second brought to those of the first by the distribution (camera numbers differ from scan to scan)
    order = np.sort(p[use]); rank = np.interp(q, np.sort(q[use]), np.linspace(0, 1, use.sum())); q = np.interp(rank, np.linspace(0, 1, use.sum()), order)
    m, D = (p + q) / 2, p - q; wide = ndimage.gaussian_filter(m, .8); b = np.digitize(wide[use], np.quantile(wide[use], [.1, .3, .5, .7, .85, .95])); size = [np.sqrt((D[use][b == k] ** 2).mean() / 2) for k in range(7)]; level = [m[use][b == k].mean() for k in range(7)]
    N = np.where(use, D / np.maximum(ndimage.gaussian_filter(m, 1.0), .25), 0); ac = lambda z, v, a, b: (z[:z.shape[0] - a, :z.shape[1] - b] * z[a:, b:])[v[:z.shape[0] - a, :z.shape[1] - b] & v[a:, b:]].mean() / (z[v] ** 2).mean()
    bright = use & (wide > np.quantile(wide[use], .7)); rowx = [ac(N, bright, 0, k) for k in range(1, 9)]; coly = [ac(N, bright, k, 0) for k in range(1, 9)]
    # along the vessels: the way of the ridge of the mean at every bright place
    H = [ndimage.gaussian_filter(m, 1.5, order=o) for o in ((2, 0), (1, 1), (0, 2))]; ang = .5 * np.arctan2(2 * H[1], H[2] - H[0]) + np.pi / 2  # direction of least curvature: angle from x of the ridge line
    y, x = np.mgrid[:m.shape[0], :m.shape[1]]; ridge = bright & (H[0] + H[2] < 0); along, across = [], []
    for k in range(1, 9):
        for into, t in ((along, ang), (across, ang + np.pi / 2)): z = ndimage.map_coordinates(N, [y + k * np.sin(t), x + k * np.cos(t)], order=1); v = ndimage.map_coordinates(use.astype(float), [y + k * np.sin(t), x + k * np.cos(t)], order=0) > .5; into.append((N * z)[ridge & v].mean() / (N[ridge & v] ** 2).mean())
    c, k = coherence(p, q, use); P = (c[:, 1] + c[:, 2]) / 2; return dict(level=level, size=size, rowx=rowx, coly=coly, along=along, across=across, S=c[:, 0] * P, N=(1 - c[:, 0]) * P)


if __name__ == "__main__":
    which = os.environ.get("SLAB", "deep"); f = lambda v, n=2: " ".join(f"{z:6.{n}f}" for z in v)
    for arg in sys.argv[1:]:
        name, files = arg.split("=", 1); jobs = [[which, *p.split("|")] for p in files.split(";") if p]
        with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: r = pool.map(one, jobs, chunksize=1)
        g = lambda key: np.mean([z[key] for z in r], 0); print(f"{name} ({which}, {len(r)} pairs)"); print("  level ", f(g("level"))); print("  change", f(g("size"))); print("  share ", f(g("size") / g("level")))
        for key in ("rowx", "coly", "along", "across"): print(f"  {key:7s}", f(g(key)))
        print("  repeats", f(g("S") * 1, 2)); print("  changes", f(g("N") * 1, 2), flush=True)
