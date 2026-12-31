"""noise_lines.py NAME=@FOLDER ... : what changes between two scans of an eye (laid on each other row by row) on the clear lines of their mean, by the way of the line against the scan rows: its size, its likeness at 1 to 6 px along the line and at 1 to 3 px across it (both sides), and the law of the brightness of one scan over the mean of the line (skewness, 5 %, 95 %). The saved pairs first. SLAB=superficial for the other layer; env EYES."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from sn2d import laid, R
from repeats import warped
WAYS = (("flat", 0, 25), ("slanted", 25, 65), ("steep", 65, 90.1), ("all", 0, 90.1))


def one(job):
    u1, d1, u2, d2, dy, dx, use = laid(job); a, b = (d1, warped(d2, dy, dx, 3)) if os.environ.get("SLAB", "deep") == "deep" else (u1, warped(u2, dy, dx, 3))
    n = a.shape[0]; ins = use > 0; b = np.interp(np.interp(b, np.sort(b[ins]), np.linspace(0, 1, ins.sum())), np.linspace(0, 1, ins.sum()), np.sort(a[ins])); yy, xx = np.mgrid[:n, :n].astype(float); m = (a + b) / 2
    hxx, hyy, hxy = (nd.gaussian_filter(m, 1.3, order=o) for o in ((0, 2), (2, 0), (1, 1))); root = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); w = root - (hxx + hyy) / 2; along = .5 * np.arctan2(2 * hxy, hxx - hyy); q = nd.gaussian_filter(m, .7); at = lambda z, l, t: nd.map_coordinates(z, [yy + l * np.sin(t), xx + l * np.cos(t)], order=1, mode="nearest"); across = along + np.pi / 2
    crest = (q >= at(q, 1, across)) & (q > at(q, -1, across)) & (root / np.maximum(w, 1e-9) > .45); ok = nd.binary_erosion(ins, iterations=8); cut = np.percentile(w[crest & ok], 60); on = crest & ok & (w > cut)
    level = nd.gaussian_filter(np.where(on, q, 0), 4) / np.maximum(nd.gaussian_filter(on.astype(float), 4), 1e-3); D = (a - b) / np.maximum(level, 5); one_ = a / np.maximum(level, 5); two = b / np.maximum(level, 5); deg = np.degrees(np.abs(np.arctan2(np.sin(along), np.cos(along)))); deg = np.minimum(deg, 180 - deg); out = []
    for _, lo, hi in WAYS:
        s = on & (deg >= lo) & (deg < hi); v = (D[s] ** 2).mean() / 2; g = lambda l, t: np.mean([(D[s] * at(D, k * l, t)[s]).mean() for k in (1, -1)]) / 2 / v; f = lambda l, t: np.mean([((one_[s] - one_[s].mean()) * (at(two, k * l, t)[s] - at(two, k * l, t)[s].mean())).mean() for k in (1, -1)])
        z = np.r_[one_[s], two[s]]; out.append([s.sum(), v, *[g(l, along) for l in (1, 2, 3, 4, 5, 6)], *[g(l, across) for l in (1, 2, 3)], f(0, along), z.var(), ((z - z.mean()) ** 3).mean() / z.std() ** 3, *(np.percentile(z, (5, 50, 95)) / z.mean())])
    return out


def main():
    jobs = {"saved": [[R.S + x + t for x in p for t in ("_superficial.png", "_deep.png")] for p in (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))]}
    for k in sys.argv[1:]: n, f = k.split("=@", 1); eyes = [e for e in sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")}) if e in os.environ.get("EYES", e).split(",")]; jobs[n] = [[f"{f}/pk_{e}_{s}{t}.png" for s in (0, 1) for t in ("", "_deep")] for e in eyes]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: np.array(pool.map(one, j, chunksize=1)) for n, j in jobs.items()}
    print("way of the line | var of what changes | its likeness along the line at 1-6 px | across it at 1-3 px | var that repeats | var of one scan, skewness, 5 50 95 % over the mean")
    for i, (w, _, _) in enumerate(WAYS):
        for n, g in got.items(): m = np.nanmean(g, 0)[i]; s = np.nanstd(g[:, i], 0, ddof=1); print(f"{w:8s} {n:8s} {m[1]:.4f} ({s[1]:.4f}) | " + " ".join(f"{v:5.2f}" for v in m[2:8]) + " | " + " ".join(f"{v:5.2f}" for v in m[8:11]) + f" | {m[11]:.4f} ({s[11]:.4f}) | {m[12]:.4f} {m[13]:5.2f} | " + " ".join(f"{v:4.2f}" for v in m[14:]))


if __name__ == "__main__": main()
