"""noise_strength.py NAME=@FOLDER ... : (1) what changes between two scans on the CRESTS of lines, by the strength of the line (mean of both scans along it, over the mean of the field; classes), over the squared strength; its likeness along (1, 2 px) and across (1, 2 px); skewness of a scan over the line's mean. (2) how much of what changes is a small local SHIFT: the part of it that the slopes of the mean explain, in pieces of 1 row x 30 px, 30 rows x 1 px, 10 x 10, 20 x 20 px, less what chance gives (the same with the slopes of a place 40 px away). The saved pairs first. SLAB=superficial for the other layer; env EYES."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from sn2d import laid, R
from repeats import warped
CLASSES = [.5, .8, 1.1, 1.4, 1.8, 2.3, 3.0, 9]
PIECES = ((1, 30), (30, 1), (10, 10), (20, 20), (3, 30))


def explained(D, gx, gy, ok, h, w):
    n = D.shape[0]; tot = got = 0.0
    for y in range(0, n - h + 1, h):
        for x in range(0, n - w + 1, w):
            s = ok[y:y + h, x:x + w]
            if s.mean() < .99: continue
            d = D[y:y + h, x:x + w].ravel(); G = np.c_[gx[y:y + h, x:x + w].ravel(), gy[y:y + h, x:x + w].ravel()]; c, *_ = np.linalg.lstsq(G, d, rcond=None); tot += (d ** 2).sum(); got += (d ** 2).sum() - ((d - G @ c) ** 2).sum()
    return got / max(tot, 1e-9)


def one(job):
    u1, d1, u2, d2, dy, dx, use = laid(job); deep = os.environ.get("SLAB", "deep") == "deep"; a, b = (d1, warped(d2, dy, dx, 3)) if deep else (u1, warped(u2, dy, dx, 3)); n = a.shape[0]; ins = use > 0
    b = np.interp(np.interp(b, np.sort(b[ins]), np.linspace(0, 1, ins.sum())), np.linspace(0, 1, ins.sum()), np.sort(a[ins])); yy, xx = np.mgrid[:n, :n].astype(float); m = (a + b) / 2; mean = m[ins].mean()
    hxx, hyy, hxy = (nd.gaussian_filter(m, 1.3, order=o) for o in ((0, 2), (2, 0), (1, 1))); root = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); w = root - (hxx + hyy) / 2; along = .5 * np.arctan2(2 * hxy, hxx - hyy); q = nd.gaussian_filter(m, .7); at = lambda z, l, t: nd.map_coordinates(z, [yy + l * np.sin(t), xx + l * np.cos(t)], order=1, mode="nearest"); across = along + np.pi / 2
    ok = nd.binary_erosion(ins, iterations=8); on = (q >= at(q, 1, across)) & (q > at(q, -1, across)) & (root / np.maximum(w, 1e-9) > .45) & ok & (w > 0); level = np.mean([at(q, k, along) for k in (-4, -3, -2, 2, 3, 4)], 0) / mean; D = (a - b) / 2 / mean; out = []
    for lo, hi in zip(CLASSES[:-1], CLASSES[1:]):
        s = on & (level >= lo) & (level < hi); L = level[s].mean(); v = 2 * (D[s] ** 2).mean(); g = lambda l, t: np.mean([(D[s] * at(D, k * l, t)[s]).mean() for k in (1, -1)]) * 2 / v; z = np.r_[(a / mean / level)[s], (b / mean / level)[s]]
        out.append([s.sum() / ok.sum() * 100, L, v / L ** 2, g(1, along), g(2, along), g(1, across), g(2, across), ((z - z.mean()) ** 3).mean() / z.std() ** 3, z.mean()])
    sm = nd.gaussian_filter(m, .6); gx, gy = nd.sobel(sm, 1) / 8, nd.sobel(sm, 0) / 8; far = [np.roll(z, (40, 40), (0, 1)) for z in (gx, gy)]; ex = [explained(D * mean, gx, gy, ok, h, w_) - explained(D * mean, *far, ok, h, w_) for h, w_ in PIECES]
    return np.array(out), np.array(ex)


def main():
    jobs = {"saved": [[R.S + x + t for x in p for t in ("_superficial.png", "_deep.png")] for p in (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))]}
    for k in sys.argv[1:]: n, f = k.split("=@", 1); eyes = [e for e in sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")}) if e in os.environ.get("EYES", e).split(",")]; jobs[n] = [[f"{f}/pk_{e}_{s}{t}.png" for s in (0, 1) for t in ("", "_deep")] for e in eyes]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: pool.map(one, j, chunksize=1) for n, j in jobs.items()}
    print("strength of the line over the mean".ljust(34), *[f"{lo:3.1f}-{hi:3.1f}" for lo, hi in zip(CLASSES[:-1], CLASSES[1:])])
    for i, what in enumerate(("crest px, % of the field", "strength", "var of change / strength^2", "likeness along 1 px", "along 2 px", "across 1 px", "across 2 px", "skewness", "mean over strength")):
        for n, g in got.items(): print(f"{what:26s} {n:7s}", *[f"{v:7.3f}" for v in np.nanmean([x[0] for x in g], 0)[:, i]])
    print("share of the change that a local shift explains, beyond chance; pieces (rows x columns):", *[f"{h}x{w}" for h, w in PIECES])
    for n, g in got.items(): print(f"  {n:7s}", *[f"{v:7.3f}" for v in np.mean([x[1] for x in g], 0)])


if __name__ == "__main__": main()
