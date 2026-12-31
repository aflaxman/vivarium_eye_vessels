"""crest_law.py NAME=FOLDER ... : the law of the brightness on the vessels of the deep picture: the courses are those of the mean of two scans of an eye, the brightness of each scan on them (Gaussian of 0.7 px) over its mean about the place (100 um); its centiles, for the five saved pairs and for my own pairs; and the centiles
of the change (scan 1 - scan 2) and of the brightness half way between vessels (the farthest places from any course). /opt/vml -B."""
import os, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from repeats import load, registered, warped
from repeats_table import jobs_of
import shape
Q = [0.5, 2, 5, 10, 25, 50, 75, 90, 95, 98, 99, 99.5, 99.9]


def one(job):
    name, j = job; u1, d1, u2, d2 = map(load, j)
    if name != "saved": u2, d2 = (np.clip(np.fft.ifft2(nd.fourier_shift(np.fft.fft2(q), (.5, .5))).real, 0, 255) for q in (u2, d2))
    dy, dx, inside, said = registered(u1, d1, u2, d2); a, b = d1, warped(d2, dy, dx); b = np.interp(np.interp(b, np.sort(b[inside]), np.linspace(0, 1, inside.sum())), np.linspace(0, 1, inside.sum()), np.sort(a[inside])); m = (a + b) / 2
    big = nd.zoom(m, 2, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(big, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * 5; ok = nd.binary_erosion(nd.zoom(inside.astype(float), 2, order=0) > .5, iterations=24); out = ~dark & (away > 150) & ok
    sk, q = shape.lines_of(k, t, out); sk = sk & out; A, B = (nd.gaussian_filter(nd.zoom(z, 2, order=3, mode="nearest"), 1.4) for z in (a, b)); w = nd.gaussian_filter(sk.astype(float), 20); la, lb = (np.maximum(nd.gaussian_filter(np.where(sk, z, 0), 20) / np.maximum(w, 1e-6), 1e-6) for z in (A, B)); A, B = A / la, B / lb
    away = nd.distance_transform_edt(~sk) * 5; gap = out & (away == nd.maximum_filter(away, size=5)) & (away >= 15); v = np.r_[A[sk], B[sk]]; d = (A - B)[sk]; g = np.r_[A[gap], B[gap]]
    return np.percentile(v, Q), np.percentile(d, Q), np.percentile(g, Q), [np.corrcoef(A[sk], B[sk])[0, 1], v.std(), d.std() / np.sqrt(2), ((v - v.mean()) ** 3).mean() / v.std() ** 3]


if __name__ == "__main__":
    given = [("saved", None)] + [a.split("=", 1) for a in sys.argv[1:]]; jobs = [(n, j) for n, f in given for j in jobs_of(n, f)]
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: got = pool.map(one, jobs, chunksize=1)
    for i, what in enumerate(("on the vessels", "the change", "between them")):
        print(f"{what:16s}" + "".join(f"{q:7.1f}" for q in Q))
        for n, _ in given: V = np.array([g[i] for (m, _), g in zip(jobs, got) if m == n]); print(f"{n:16s}" + "".join(f"{v:7.2f}" for v in V.mean(0)))
    print("likeness of the two scans on the vessels, spread, spread of the change / sqrt 2, skew")
    for n, _ in given: V = np.array([g[3] for (m, _), g in zip(jobs, got) if m == n]); print(f"{n:16s}" + "".join(f"{v:7.2f}" for v in V.mean(0)), " +-", "".join(f"{v:6.2f}" for v in V.std(0, ddof=1)))
