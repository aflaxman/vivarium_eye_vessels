"""texture.py ZONE NAME=PICTURE[,PICTURE] ... : the texture of deep pictures by oriented filters, in one zone (ring: 0 to 0.45 mm from the rim of the dark middle; outer: farther): how much of the contrast lies at every wavelength, how sparse the filters answer, how far the answer reaches along a line and across it, whether other directions answer at the same place, how the answers of two wavelengths go together. Greys are replaced by their rank, so that contrast and brightness of a print say nothing. How many spreads of the four published pictures every version lies away from their mean; a star where it lies outside of all four. A guide."""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.stats import norm, rankdata
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)
WAVES = (3.0, 4.2, 6.0, 8.5, 12.0, 17.0); K = 8


def bank(n):
    f = np.fft.fftfreq(n); fy, fx = np.meshgrid(f, f, indexing="ij"); r = np.hypot(fy, fx); r[0, 0] = 1e-9; t = np.arctan2(fy, fx); B = {}
    for i, w in enumerate(WAVES):
        lr = np.log2(r * w); radial = np.where(np.abs(lr) < 1, np.cos(np.pi / 2 * lr) ** 2, 0.0)
        for k in range(K):
            d = np.angle(np.exp(1j * (t - np.pi * k / K))); B[i, k] = radial * np.where(np.abs(d) < np.pi / 2, np.cos(d) ** (K - 1), 0.0) * 2  # one half plane: complex answers; normal of the line at angle pi k / K
    return B


def one(job):
    p, zone = job; im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]; m = middle(im); d = nd.distance_transform_edt(~m) * 3.0 / n
    q = (d > 0.45) if zone == "outer" else (d > 0.0) & (d <= 0.45); q[:8] = q[-8:] = False; q[:, :8] = q[:, -8:] = False
    if "singer" in p: q[:60, :60] = False
    z = np.zeros_like(im); out = d > 0; z[out] = norm.ppf((rankdata(im[out] + 1e-6 * np.random.default_rng(3).normal(size=out.sum())) - 0.5) / out.sum())
    F = np.fft.fft2(z); B = bank(n); A = {key: np.fft.ifft2(F * f) for key, f in B.items()}; M = {key: np.abs(a) for key, a in A.items()}; r = {}
    total = sum((M[i, k][q] ** 2).mean() for i in range(len(WAVES)) for k in range(K))
    def corr(a, b, w): a, b = a[w], b[w]; return np.corrcoef(a, b)[0, 1]
    yy, xx = np.mgrid[:n, :n].astype(float)
    def moved(a, dy, dx): return nd.map_coordinates(a, [yy + dy, xx + dx], order=1, mode="nearest")
    inside = nd.binary_erosion(q, iterations=2)
    for i, w in enumerate(WAVES):
        tag = f"{w * 10:3.0f} um"; r[f"energy {tag}"] = sum((M[i, k][q] ** 2).mean() for k in range(K)) / total
        r[f"sparse {tag}"] = np.mean([(M[i, k][q] ** 4).mean() / (M[i, k][q] ** 2).mean() ** 2 for k in range(K)])
        r[f"direction uneven {tag}"] = np.std([(M[i, k][q] ** 2).mean() for k in range(K)]) / np.mean([(M[i, k][q] ** 2).mean() for k in range(K)])
        if i in (1, 2, 3):
            for lag in (4, 8, 14, 22):
                a = [corr(M[i, k], moved(M[i, k], lag * np.cos(np.pi * k / K), -lag * np.sin(np.pi * k / K)), q) for k in range(K)]; r[f"along {lag * 10} um, {tag}"] = np.mean(a)
                a = [corr(M[i, k], moved(M[i, k], lag * np.sin(np.pi * k / K), lag * np.cos(np.pi * k / K)), q) for k in range(K)]; r[f"across {lag * 10} um, {tag}"] = np.mean(a)
            for step in (1, 2, 3, 4): r[f"turned {180 * step // K} deg, {tag}"] = np.mean([corr(M[i, k], M[i, (k + step) % K], q) for k in range(K)])
            for lag in (5, 10): r[f"bent 45 deg after {lag * 10} um, {tag}"] = np.mean([corr(M[i, k], moved(M[i, (k + s) % K], g * lag * np.cos(np.pi * k / K), -g * lag * np.sin(np.pi * k / K)), q) for k in range(K) for s in (2, K - 2) for g in (1, -1)])
        if i + 1 < len(WAVES): r[f"with the next {tag}"] = np.mean([corr(M[i, k], M[i + 1, k], q) for k in range(K)])
    return r


if __name__ == "__main__":
    zone = sys.argv[1]; REAL = [f"{HERE}/../../real/deep/{n}.png" for n in ("sacconi", "singer", "terheyden", "zheng")]
    sets = [("published", REAL)] + [(a.split("=")[0], a.split("=")[1].split(",")) for a in sys.argv[2:]]; flat = [(p, zone) for _, v in sets for p in v]
    with Pool(int(os.environ.get("JOBS", 4))) as pool: got = pool.map(one, flat, chunksize=1)
    at, by = 0, []
    for name, v in sets: by.append((name, {k: np.array([g[k] for g in got[at:at + len(v)]]) for k in got[0]})); at += len(v)
    real = by[0][1]; print(f"{zone:34s}{'published':>10s}{'spread':>8s}" + "".join(f"{n[:9]:>10s}" for n, _ in by[1:])); tot = {n: [] for n, _ in by[1:]}
    for k, v in real.items():
        sd = max(v.std(ddof=1), 0.03 * abs(v.mean()), 0.004); row = f"{k:34s}{v.mean():10.3f}{sd:8.3f}"
        for n, s in by[1:]: x = s[k].mean(); u = (x - v.mean()) / sd; tot[n].append(np.clip(u, -4, 4) ** 2); row += f"{u:9.1f}" + ("*" if x < v.min() or x > v.max() else " ")
        print(row)
    print(f"{'root mean square':52s}" + "".join(f"{np.sqrt(np.mean(tot[n])):9.2f} " for n in tot))
