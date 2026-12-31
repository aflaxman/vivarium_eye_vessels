"""follow.py NAME=PATTERN ... : how far a line can be followed in ONE scan. From crest points drawn at random (outside the dark middle) a walk goes both ways along the line, 1 px a step, in the direction of the line's own axis (structure at 1.3 px), snapping to the crest within 1 px across; it stops where the line's brightness (smoothed by .7 px) falls below FALL (default .4) of the mean of the walk so far, where the axis turns by more than 50 degrees in a step of 2 px, or where no ridge is left. Prints the length (um) at 25, 50, 75, 90 %, by the brightness of the start (upper half, lower half), the share of walks over 100, 200, 300 um, what stopped them, the mean turn a step, and how much the brightness varies along (coefficient of variation) - mean over scans, and spreads from the first."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from PIL import Image
FALL = float(os.environ.get("FALL", .4)); LEAVE = "good062 good074 good077 good053 good068".split()


def load(f): return np.asarray(Image.open(f).convert("L")).astype(float)


def middle(d):
    g = nd.gaussian_filter(d, 6); lab, k = nd.label(g < .55 * np.median(g)); c = lab[130:171, 130:171]; v = np.bincount(c.ravel(), minlength=k + 1); v[0] = 0
    return nd.binary_dilation(lab == v.argmax(), iterations=6) if v.max() > 0 else np.zeros(d.shape, bool)


def one(f):
    d = load(f); n = d.shape[0]; out = middle(d); q = nd.gaussian_filter(d, .7); mean = q[~out].mean()
    hxx, hyy, hxy = (nd.gaussian_filter(d, 1.3, order=o) for o in ((0, 2), (2, 0), (1, 1))); root = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); w = root - (hxx + hyy) / 2; t = .5 * np.arctan2(2 * hxy, hxx - hyy); c2, s2 = np.cos(2 * t), np.sin(2 * t)
    yy, xx = np.mgrid[:n, :n].astype(float); at = lambda z, y, x: nd.map_coordinates(z, [y, x], order=1, mode="nearest"); a = t + np.pi / 2; crest = (q >= at(q, yy + np.sin(a), xx + np.cos(a))) & (q > at(q, yy - np.sin(a), xx - np.cos(a))) & (w > 0) & ~out
    ok = np.zeros_like(crest); ok[6:-6, 6:-6] = True; on = np.argwhere(crest & ok & (q > .9 * mean)); rng = np.random.default_rng(5); pick = on[rng.choice(len(on), min(2500, len(on)), replace=False)]; N = len(pick); length = np.zeros(N); why = np.zeros((2, N), int); turn = np.zeros(N); steps = np.zeros(N); sums = q[pick[:, 0], pick[:, 1]].copy(); sq = sums ** 2; cnt = np.ones(N); start = sums.copy() / mean
    for side in (0, 1):
        y, x = pick[:, 0].astype(float), pick[:, 1].astype(float); th = t[pick[:, 0], pick[:, 1]] + side * np.pi; live = np.ones(N, bool); run = [q[pick[:, 0], pick[:, 1]]]; old = th.copy()
        for k in range(80):
            y1, x1 = y + np.sin(th), x + np.cos(th); ac = th + np.pi / 2; off = np.array([-1, -.5, 0, .5, 1])[:, None]; v = at(q, y1 + off * np.sin(ac), x1 + off * np.cos(ac)) - .02 * mean * np.abs(off); b = v.argmax(0); o = off[b, 0]; y1, x1 = y1 + o * np.sin(ac), x1 + o * np.cos(ac)
            val = at(q, y1, x1); c, s = at(c2, y1, x1), at(s2, y1, x1); new = .5 * np.arctan2(s, c); new = new + np.pi * np.round((th - new) / np.pi); dt = np.abs(new - th); ridge = at(w, y1, x1) > 0; edge = (y1 < 2) | (x1 < 2) | (y1 > n - 3) | (x1 > n - 3) | out[np.clip(y1.round().astype(int), 0, n - 1), np.clip(x1.round().astype(int), 0, n - 1)]
            m = sums / cnt; dim = val < FALL * m; bent = dt > np.radians(50); stop = live & (dim | bent | ~ridge | edge); why[side, stop] = np.where(edge[stop], 4, np.where(dim[stop], 1, np.where(bent[stop], 2, 3))); live &= ~stop
            if not live.any(): break
            length[live] += np.hypot(y1 - y, x1 - x)[live]; turn[live] += dt[live]; steps[live] += 1; sums[live] += val[live]; sq[live] += val[live] ** 2; cnt[live] += 1; y, x = np.where(live, y1, y), np.where(live, x1, x); th = np.where(live, new, th)
        why[side, live] = 5
    L = length * 10; cut = np.median(start); hi = start > cut; var = np.sqrt(np.maximum(sq / cnt - (sums / cnt) ** 2, 0)) / (sums / cnt); lg = L > 60; W = np.bincount(why.ravel(), minlength=6)[1:6] / (2 * N)
    return [*np.percentile(L, (25, 50, 75, 90)), np.median(L[hi]), np.median(L[~hi]), *[(L > c).mean() for c in (100, 200, 300)], *W, np.degrees(turn[lg].sum() / steps[lg].sum()), np.median(var[lg]), len(on) / (~out).sum() * 100]


NAMES = "25 %|50 %|75 %|90 %|50 %, bright starts|50 %, dim starts|over 100 um|over 200 um|over 300 um|stopped: dim|stopped: bend|stopped: no ridge|stopped: edge|stopped: long enough|turn a step, deg|variation along|crest px %".split("|")


def main():
    jobs = {}
    for k in sys.argv[1:]: n, p = k.split("=", 1); jobs[n] = [f for f in sorted(glob.glob(p)) if not any(x in f for x in LEAVE)]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: np.array(pool.map(one, j, chunksize=2)) for n, j in jobs.items()}
    first = list(got)[0]; m0, s0 = got[first].mean(0), got[first].std(0, ddof=1); print(" " * 24, f"{first} {len(got[first])}".rjust(18), *[f"{n} {len(g)}".rjust(17) for n, g in got.items() if n != first])
    for i, name in enumerate(NAMES): print(f"{name:24s} {m0[i]:9.3f} ({s0[i]:6.3f})", *[f"{g.mean(0)[i]:9.3f} ({(g.mean(0)[i] - m0[i]) / s0[i]:+5.1f})" for n, g in got.items() if n != first])


if __name__ == "__main__": main()
