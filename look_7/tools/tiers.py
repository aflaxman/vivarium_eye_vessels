"""tiers.py NAME=FOLDER ... : is there a second, fainter population of vessels that is there in every scan? Two scans of an eye (the five saved pairs first, then pk_EYE_{0,1} of every folder) laid on each other. The crests of the ridges of ONE scan of the outer field are ranked by their strength and cut into tiers of so many mm of
line a mm2; what the OTHER scan shows at the same places says what stands there in every scan, free of the choice: its contrast (brightness on the crest less the mean of the two places 20 um aside, over the mean brightness of the field) and its brightness. Both ways round. Also the same for the scan of the choice. env SLAB, JOBS. /opt/vml -B."""
import os, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from repeats import load, registered, warped
from repeats_table import jobs_of
import shape
CUTS = [0, 3, 6, 9, 12, 15, 18, 22, 26, 30, 35, 40]


def one(job):
    name, j = job; tail = os.environ.get("SLAB", "deep") == "deep"; u1, d1, u2, d2 = map(load, j)
    if name != "saved": u2, d2 = (np.clip(np.fft.ifft2(nd.fourier_shift(np.fft.fft2(q), (.5, .5))).real, 0, 255) for q in (u2, d2))
    dy, dx, inside, said = registered(u1, d1, u2, d2); a, b = (d1, warped(d2, dy, dx)) if tail else (u1, warped(u2, dy, dx)); b = np.interp(np.interp(b, np.sort(b[inside]), np.linspace(0, 1, inside.sum())), np.linspace(0, 1, inside.sum()), np.sort(a[inside]))
    big = nd.zoom((a + b) / 2, 2, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(big, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * 5; ok = nd.binary_erosion(nd.zoom(inside.astype(float), 2, order=0) > .5, iterations=24); out = ~dark & (away > 150) & ok; area = out.sum() * 25e-6
    Z = [nd.gaussian_filter(nd.zoom(z, 2, order=3, mode="nearest"), 1.0) for z in (a, b)]; w = np.maximum(nd.gaussian_filter(out.astype(float), 30), 1e-3); Z = [z / np.maximum(nd.gaussian_filter(np.where(out, z, 0), 30) / w, 1e-6) for z in Z]; rows = []
    for p, q in ((0, 1), (1, 0)):
        k, t = shape.ridges(nd.gaussian_filter(nd.zoom((a, b)[p], 2, order=3, mode="nearest"), 0.6)); crest = shape.thin(k, t) & out; r, c = np.nonzero(crest); s = np.argsort(-k[r, c]); r, c = r[s], c[s]; th = t[r, c]; step = 5e-3 / np.maximum(np.maximum(abs(np.sin(th)), abs(np.cos(th))), 1e-6); mm = np.cumsum(step) / area
        dr, dc = 4 * np.cos(th), -4 * np.sin(th); at = lambda z, i, l: nd.map_coordinates(z, [i, l], order=1, mode="nearest"); con = [at(z, r, c) - (at(z, r + dr, c + dc) + at(z, r - dr, c - dc)) / 2 for z in (Z[p], Z[q])]; lev = [at(z, r, c) for z in (Z[p], Z[q])]; row = []
        for lo, hi in zip(CUTS[:-1], CUTS[1:]):
            m = (mm > lo) & (mm <= hi); row.append([v[m].mean() if m.sum() > 50 else np.nan for v in (*con, *lev)] + [np.std(con[1][m]) if m.sum() > 50 else np.nan])
        rows.append(row)
    return np.nanmean(rows, 0)


if __name__ == "__main__":
    given = [("saved", None)] + [a.split("=", 1) for a in sys.argv[1:]]; jobs = [(n, j) for n, f in given for j in jobs_of(n, f)]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: got = pool.map(one, jobs, chunksize=1)
    print("tiers, mm a mm2: " + " ".join(f"{a:>3d}-{b:<3d}" for a, b in zip(CUTS[:-1], CUTS[1:])))
    for i, what in enumerate(("contrast, scan of the choice", "contrast, the other scan", "brightness, scan of the choice", "brightness, the other scan", "spread of the contrast, other scan")):
        print(what)
        for n, _ in given:
            C = np.array([g[:, i] for (m, _), g in zip(jobs, got) if m == n]); print(f"  {n:12s} " + " ".join(f"{v:7.3f}" for v in np.nanmean(C, 0)) + "   sd " + " ".join(f"{v:5.3f}" for v in np.nanstd(C, 0, ddof=1)))
