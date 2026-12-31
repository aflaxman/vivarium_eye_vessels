"""noise_along.py NAME=FOLDER ... : what changes from one scan of an eye to the next: does it run along the lines? Ridges and their directions are read in scan B alone, the greys in scan A (and the other way round).
Auto-correlation of A along and across the ridge less the correlation of A with B at the same lags = the part that does not come back. FOLDER has pk_EYE_{0,1}{,_deep}.png; "saved" takes the five pairs."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from scipy import ndimage
sys.path[:0] = ["SCRATCH/tools_real"]
import repeats as P
S = "SCRATCH/real/aroma_open/"
LAGS = np.array([0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15])


def one(files):
    u1, d1, u2, d2 = (P.load(f) for f in files); dy, dx, inside, said = P.registered(u1, d1, u2, d2); b = P.warped(d2, dy, dx, 3); a = d1; n = a.shape[0]; yy, xx = np.mgrid[:n, :n]
    use = inside & (np.hypot(yy - n / 2, xx - n / 2) > 60) & (yy > 18) & (yy < n - 19) & (xx > 18) & (xx < n - 19); out = []
    for p, q in ((a, b), (b, a)):  # greys of p, ridges of q
        mp, mq = ndimage.gaussian_filter(p, 8), ndimage.gaussian_filter(q, 8); p1, q1 = p / mp - 1, q / mq - 1
        s = 1.3; hxx, hyy, hxy = (ndimage.gaussian_filter(q1, s, order=o) for o in ((0, 2), (2, 0), (1, 1))); root = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); r = -((hxx + hyy) / 2 - root); th = 0.5 * np.arctan2(2 * hxy, hxx - hyy)  # th: across the ridge? the direction of the greatest second derivative
        # eigenvector of the most negative second derivative = across; along = +90 degrees
        ax = np.array([np.cos(th), np.sin(th)]); lam1 = (hxx + hyy) / 2 + root; second = np.where(np.abs(lam1) > np.abs((hxx + hyy) / 2 - root), 1, 0)
        e = np.stack([hxx * ax[0] ** 2 + 2 * hxy * ax[0] * ax[1] + hyy * ax[1] ** 2]); across = np.where(e[0] < (hxx + hyy) / 2, th, th + np.pi / 2); along = across + np.pi / 2
        # crest pixels of q: greatest across
        c = lambda z, t, l: ndimage.map_coordinates(z, [yy + l * np.sin(t), xx + l * np.cos(t)], order=1, mode="nearest"); g = ndimage.gaussian_filter(q1, 0.8); crest = (g >= c(g, across, 1)) & (g >= c(g, across, -1)) & (r > np.percentile(r[use], 70)) & use
        valley = (g <= c(g, across, 1)) & (g <= c(g, across, -1)) & use & (g < np.percentile(g[use], 30))
        for sel in (crest, valley):
            iy, ix = np.nonzero(sel); al, ac = along[sel], across[sel]
            def at(z, t, l): return ndimage.map_coordinates(z, [iy + l * np.sin(t), ix + l * np.cos(t)], order=1)
            row = []
            for t in (al, ac):
                for l in LAGS:
                    v = [0.5 * (at(p1, t, l) + at(p1, t, -l)) if False else at(p1, t, s_ * l) for s_ in (1, -1)]; w = [at(q1, t, s_ * l) for s_ in (1, -1)]; p0, q0 = p1[iy, ix], q1[iy, ix]; mu = p0.mean()
                    aa = np.mean([(p0 * x).mean() - mu * x.mean() for x in v]); ab = np.mean([(p0 * x).mean() - mu * x.mean() for x in w]); row.append((aa, ab))
            out.append(np.array(row).reshape(2, len(LAGS), 2)); out[-1][0, 0, 0] = out[-1][0, 0, 0]
    o = np.array(out).reshape(2, 2, 2, len(LAGS), 2).mean(0); return o, said  # crest or valley; along, across; lag; own, other


def main():
    pairs = {}
    for k in sys.argv[1:]:
        n, f = k.split("=", 1) if "=" in k else (k, None)
        if n == "saved": pairs[n] = [[S + x + t for x in p for t in ("_superficial.png", "_deep.png")] for p in (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))]
        else: pairs[n] = [[f"{f}/pk_{e}_{s}{t}.png" for s in (0, 1) for t in ("", "_deep")] for e in sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")})][:int(os.environ.get("MOST", 8))]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: pool.map(one, p, chunksize=1) for n, p in pairs.items()}
    print("lags (10 um):", LAGS)
    for n, g in got.items():
        o = np.array([x[0] for x in g]); print(n, len(g), "pairs")
        for w, name in ((0, "on crests"), (1, "in valleys")):
            for d, dn in ((0, "along"), (1, "across")):
                own, other = o[:, w, d, :, 0], o[:, w, d, :, 1]; N = own - other; v0 = o[:, w, 0, 0, 0] - o[:, w, 0, 0, 1]; sg = lambda z: " ".join(f"{v:6.2f}" for v in z)
                print(f"  {name:10s} {dn:6s} changes: {sg((N / v0[:, None]).mean(0))}   (sd between pairs at lags 1-4: {sg((N / v0[:, None]).std(0, ddof=1)[1:5])})  size {v0.mean():.4f}; comes back: {sg((other / o[:, w, 0, :1, 0]).mean(0)[:7])}")


if __name__ == "__main__": main()
