"""noise_level.py NAME=@FOLDER ... : what changes between two scans of an eye by HOW BRIGHT the place is (the mean of both, smoothed by 1 px, over the regional mean at 150 um), outside the dark middle: share of the field, mean, the variance of what changes over the squared mean, its likeness at 1 px along x and y; and the small bright specks (1-3 px, 4-9 px above 1.0, 1.6, 2.3 times the mean of the field): how many a mm2 and how bright the same place is in the other scan (over the mean), against the same for any place of its own brightness. The saved pairs first. SLAB=superficial for the other layer; env EYES."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from sn2d import laid, R
from repeats import warped
EDGES = [0, .3, .5, .7, .9, 1.15, 1.5, 2.0, 2.7, 9]


def one(job):
    u1, d1, u2, d2, dy, dx, use = laid(job); deep = os.environ.get("SLAB", "deep") == "deep"; a, b = (d1, warped(d2, dy, dx, 3)) if deep else (u1, warped(u2, dy, dx, 3)); ins = use > 0
    b = np.interp(np.interp(b, np.sort(b[ins]), np.linspace(0, 1, ins.sum())), np.linspace(0, 1, ins.sum()), np.sort(a[ins])); ok = nd.binary_erosion(ins, iterations=3); m = (a + b) / 2; w = ok.astype(float); region = nd.gaussian_filter(m * w, 15) / np.maximum(nd.gaussian_filter(w, 15), 1e-3); region = np.maximum(region, 1); level = nd.gaussian_filter(m, 1.0) / region; D = (a - b) / 2 / region; out = []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        s = ok & (level >= lo) & (level < hi); v = (D[s] ** 2).mean() * 2; lx = np.mean([(D[s] * np.roll(D, k, 1)[s]).mean() for k in (1, -1)]) * 2 / v; ly = np.mean([(D[s] * np.roll(D, k, 0)[s]).mean() for k in (1, -1)]) * 2 / v; z = np.r_[(a / region)[s], (b / region)[s]]
        out.append([s.sum() / ok.sum(), z.mean(), v, lx, ly, ((z - z.mean()) ** 3).mean() / z.std() ** 3])
    specks = []; area = ok.sum() * 1e-4
    for t in (1.0, 1.6, 2.3):
        for lo, hi in ((1, 3), (4, 9), (10, 100)):
            n = 0; other = []; own = []
            for p, q in ((a, b), (b, a)):
                lab, k = nd.label(p / p[ok].mean() > t, np.ones((3, 3)))
                if not k: continue
                idx = np.arange(1, k + 1); size = nd.sum(np.ones_like(p), lab, idx); inside = nd.mean(ok, lab, idx) > .99; pick = idx[(size >= lo) & (size <= hi) & inside]; n += len(pick)
                if len(pick): other += list(nd.mean(q / q[ok].mean(), lab, pick)); own += list(nd.mean(p / p[ok].mean(), lab, pick))
            specks.append([n / 2 / area, np.mean(own) if own else np.nan, np.mean(other) if other else np.nan])
    return np.array(out), np.array(specks)


def main():
    jobs = {"saved": [[R.S + x + t for x in p for t in ("_superficial.png", "_deep.png")] for p in (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))]}
    for k in sys.argv[1:]: n, f = k.split("=@", 1); eyes = [e for e in sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")}) if e in os.environ.get("EYES", e).split(",")]; jobs[n] = [[f"{f}/pk_{e}_{s}{t}.png" for s in (0, 1) for t in ("", "_deep")] for e in eyes]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: pool.map(one, j, chunksize=1) for n, j in jobs.items()}
    print("level of the place (mean of both, smoothed)".ljust(26), *[f"{lo:4.2f}-{hi:4.2f}" for lo, hi in zip(EDGES[:-1], EDGES[1:])])
    for i, what in enumerate(("share", "mean", "var that changes", "likeness x", "likeness y", "skewness")):
        for n, g in got.items(): print(f"{what:18s} {n:7s}", *[f"{v:9.3f}" for v in np.nanmean([x[0] for x in g], 0)[:, i]])
    print("specks: a mm2 | own | in the other scan")
    for j, name in enumerate([f"above {t}: {s} px" for t in (1.0, 1.6, 2.3) for s in ("1-3", "4-9", "10-100")]):
        for n, g in got.items(): v = np.nanmean([x[1] for x in g], 0)[j]; print(f"{name:22s} {n:7s} {v[0]:7.1f} | {v[1]:.2f} | {v[2]:.2f}")


if __name__ == "__main__": main()
