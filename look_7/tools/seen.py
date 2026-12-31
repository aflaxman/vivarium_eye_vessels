"""seen.py : what readers named and measuring confirmed, as numbers: of one deep picture (dots.one: white dots, the dark middle) and of two scans of one eye (the law of the brightness on the vessels, how it runs along them, what of it repeats). `single(path)` and `pair(job)` give (names, values); `saved()` those of the 68 saved scans and of the five pairs, kept in /dev/shm/d/fit/seen_saved.npz."""
import glob, os, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from scipy import ndimage as nd
import dots, shape
from along_vessels import paths, LAGS
from repeats import load, registered, warped
from repeats_table import jobs_of
Q = [0.5, 2, 5, 10, 25, 50, 75, 90, 95, 98, 99, 99.5, 99.9]
DOTS = ["dots over 1.4 a mm2", "dots over 1.7 a mm2", "dots over 2.0 a mm2", "dots over 2.5 a mm2", "crest grey 5 %", "crest grey 95 %", "crest grey 99 %", "crest grey 99.8 %"]


def single(path):
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); o = dots.one(path)
    names = DOTS + [f"middle {r}: {w}" for r in ("60-100", "100-160", "160-250", "250-400", "400-800") for w in ("mean", "sd", "black", "99 %")] + ["middle likeness " + k for k in ("x1", "x2", "x3", "y1", "y2")] + ["middle skew"]
    return names, np.array([o.get(k, np.nan) for k in names], float)


def pair(job):
    name, j = job; u1, d1, u2, d2 = map(load, j)
    if name != "saved": u2, d2 = (np.clip(np.fft.ifft2(nd.fourier_shift(np.fft.fft2(q), (.5, .5))).real, 0, 255) for q in (u2, d2))
    dy, dx, inside, said = registered(u1, d1, u2, d2); a, b = d1, warped(d2, dy, dx); b = np.interp(np.interp(b, np.sort(b[inside]), np.linspace(0, 1, inside.sum())), np.linspace(0, 1, inside.sum()), np.sort(a[inside])); m = (a + b) / 2
    big = nd.zoom(m, 2, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(big, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * 5; ok = nd.binary_erosion(nd.zoom(inside.astype(float), 2, order=0) > .5, iterations=24); out = ~dark & (away > 150) & ok
    sk, q = shape.lines_of(k, t, out); sk = sk & out; A, B = (nd.gaussian_filter(nd.zoom(z, 2, order=3, mode="nearest"), 1.4) for z in (a, b)); w = nd.gaussian_filter(sk.astype(float), 20); la, lb = (np.maximum(nd.gaussian_filter(np.where(sk, z, 0), 20) / np.maximum(w, 1e-6), 1e-6) for z in (A, B)); A, B = A / la, B / lb
    v = np.r_[A[sk], B[sk]]; names = [f"law {c}" for c in Q] + ["law spread", "law skew", "law likeness"]; o = list(np.percentile(v, Q)) + [v.std(), ((v - v.mean()) ** 3).mean() / v.std() ** 3, np.corrcoef(A[sk], B[sk])[0, 1]]
    P = paths(sk); ma, mb = (np.concatenate([Z[p[:, 0], p[:, 1]] for p in P]).mean() for Z in (A, B)); lags = [0, 1, 2, 3, 4]; sums, count = np.zeros((3, 5)), np.zeros(5)
    for p in P:
        s = np.r_[0, np.cumsum(5 * np.hypot(*np.diff(p, axis=0).T))]; at = np.arange(0, s[-1], 10.0); x, y = np.interp(at, s, A[p[:, 0], p[:, 1]] - ma), np.interp(at, s, B[p[:, 0], p[:, 1]] - mb)
        for i in lags:
            if len(at) <= i: break
            p0, p1, q0, q1 = x[: len(x) - i], x[i:], y[: len(y) - i], y[i:]; sums[0, i] += ((p0 * p1).sum() + (q0 * q1).sum()) / 2; sums[1, i] += ((p0 * q1).sum() + (q0 * p1).sum()) / 2; sums[2, i] += ((p0 - q0) * (p1 - q1)).sum() / 2; count[i] += len(p0)
    c = sums / np.maximum(count, 1); names += ["along one", "along repeats", "along changes", "along like 10", "along like 20", "along like 30", "along like 40"]; o += [c[0, 0], c[1, 0], c[2, 0], *(c[2, 1:] / c[2, 0])]; return names, np.array(o, float)


def over(path):
    """What the upper picture does to the deep one of the same scan (upper_on_deep.one)."""
    import upper_on_deep
    return list(upper_on_deep.names), np.array(upper_on_deep.one(path), float)


KEPT = "/dev/shm/d/fit/seen_saved.npz"


def saved():
    z = np.load(KEPT); return z


if __name__ == "__main__":
    from multiprocessing import Pool
    files = [f for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png")) if not any(k in f for k in dots.AGAIN)]
    with Pool(3, initializer=os.setsid) as pool: one = pool.map(single, files, chunksize=2); two = pool.map(pair, [("saved", j) for j in jobs_of("saved", None)], chunksize=1); three = pool.map(over, files, chunksize=2)
    np.savez(KEPT, names1=np.array(one[0][0]), v1=np.array([v for _, v in one]), names2=np.array(two[0][0]), v2=np.array([v for _, v in two]), names3=np.array(three[0][0]), v3=np.array([v for _, v in three])); print(len(files), len(one[0][0]), len(two[0][0]))
    m, s = np.array([v for _, v in two]).mean(0), np.array([v for _, v in two]).std(0, ddof=1)
    for n, a, b in zip(two[0][0], m, s): print(f"{n:18s} {a:7.3f} {b:6.3f}")
