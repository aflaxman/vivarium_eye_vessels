"""rows_align.py NAME=UP1|DEEP1|UP2|DEEP2;... ... ("saved" alone: the five pairs): how much of the overlay of two scans of an eye is still wrong row by row after `repeats.registered`, and what repeats once that is mended.
A row is taken in 12 ms, the eye moves as a whole: the shift of a row is found twice, in the left and in the right half (both layers), and the product of the two is the true error of the overlay, free of the error of the finding.
OUT env: npz with the shares before and after."""
import os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from repeats import load, prepared, registered, warped, middle, coherence
S = "SCRATCH/real/aroma_open/"
STEP, REACH, OVER = .25, 1.75, float(os.environ.get("OVER", 1.0))  # rows are pooled with a bell of OVER rows


def shifts(A, B, dy, dx, use, over):
    """The shift of every row that is left between A and B under (dy, dx): from the left and the right half."""
    at = np.arange(-REACH, REACH + 1e-9, STEP); n = A[0].shape[0]; half = np.arange(n) < n / 2; num = np.zeros((2, len(at), len(at), n)); den = np.zeros_like(num); own = np.zeros((2, n))
    for a, b in zip(A, B):
        for h, side in enumerate((half, ~half)): own[h] += (a * a * use * side).sum(1)
        for i, p in enumerate(at):
            for j, q in enumerate(at):
                w = warped(b, dy + p, dx + q, 3) * use
                for h, side in enumerate((half, ~half)): num[h, i, j] += (a * w * side).sum(1); den[h, i, j] += (w * w * side).sum(1)
    sm = lambda z: nd.gaussian_filter1d(z, over, axis=-1, mode="nearest"); num, den, own = sm(num), sm(den), sm(own); score = num / np.sqrt(den * own[:, None, None] + 1e-9); out = np.zeros((3, n, 2)); top = np.zeros((3, n))
    allofit = num.sum(0) / np.sqrt(den.sum(0) * own.sum(0) + 1e-9)
    for h, s in enumerate((score[0], score[1], allofit)):
        s = s + .002 * -(at[:, None, None] ** 2 + at[None, :, None] ** 2)
        for r in range(n):
            c = s[:, :, r]; i, j = np.unravel_index(np.argmax(c), c.shape); top[h, r] = c[i, j]; sub = lambda m, o, z: .5 * (m - z) / (m - 2 * o + z) if (m - 2 * o + z) < 0 else 0.0
            p = at[i] + (STEP * sub(c[i - 1, j], c[i, j], c[i + 1, j]) if 0 < i < len(at) - 1 else 0); q = at[j] + (STEP * sub(c[i, j - 1], c[i, j], c[i, j + 1]) if 0 < j < len(at) - 1 else 0); out[h, r] = p, q
    return out, top


def one(job):
    u1, d1, u2, d2 = map(load, job); n = d1.shape[0]
    if os.environ.get("STILL"): dy = dx = np.zeros_like(d1); inside = np.ones(d1.shape, bool); inside[:3] = inside[-3:] = False; inside[:, :3] = inside[:, -3:] = False
    else: dy, dx, inside, said = registered(u1, d1, u2, d2)
    A, B = [prepared(u1), prepared(d1)], [prepared(u2), prepared(d2)]; use = (inside & ~middle(d1)); r = {}
    tell = lambda dy, dx: np.array([coherence(p, warped(q, dy, dx, 5), use)[0][:, 0] for p, q in ((u1, u2), (d1, d2))])
    r["before"] = tell(dy, dx); good = use.mean(1) > .5; X = dy, dx
    for k in range(3):
        s, top = shifts(A, B, *X, use.astype(float), OVER); L, R, T = s; g = good & (np.abs(L).max(1) < REACH - .1) & (np.abs(R).max(1) < REACH - .1)
        c = [np.cov(L[g, q], R[g, q]) for q in (0, 1)]; r[f"left {k}"] = [(c[q][0, 1], c[q][0, 0], c[q][1, 1], np.corrcoef(L[g, q], R[g, q])[0, 1], (L[g, q].mean() + R[g, q].mean()) / 2) for q in (0, 1)]
        # how long the error of a row lasts: the product of left at row r and right at row r + lag
        if k == 0: r["lags"] = [[np.mean([(L[i, q] - L[g, q].mean()) * (R[i + l, q] - R[g, q].mean()) for i in range(n - l) if g[i] and g[i + l]]) for l in (0, 1, 2, 3, 4, 6, 8, 12, 16)] for q in (0, 1)]
        weight = np.array([np.clip(c[q][0, 1] / max((c[q][0, 0] + c[q][1, 1] + 2 * c[q][0, 1]) / 4, 1e-6), 0, 1) for q in (0, 1)]); step = np.where(np.abs(T) < REACH - .1, T, 0) * weight; X = X[0] + step[:, :1], X[1] + step[:, 1:]
        r[f"after {k}"] = tell(*X)
    return r


def main():
    jobs = {}
    for k in sys.argv[1:]:
        if k == "saved": jobs[k] = [[S + x + t for x in p for t in ("_superficial.png", "_deep.png")] for p in (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))]
        else: n, f = k.split("=", 1); jobs[n] = [p.split("|") for p in f.split(";") if p]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: pool.map(one, j, chunksize=1) for n, j in jobs.items()}
    edges = np.array([.02, .04, .06, .08, .10, .12, .14, .16, .18, .20, .23, .26, .30, .35, .40, .5]); mid = (edges[1:] + edges[:-1]) / 2; print("wavelength um".ljust(26), *[f"{10 / m:5.0f}" for m in mid])
    for n, g in got.items():
        for q, w in ((0, "upper"), (1, "deep")):
            for key in ("before", "after 0", "after 1", "after 2"): print(f"{n:8s}{w:6s} {key:10s}", *[f"{v:5.2f}" for v in np.nanmean([x[key][q] for x in g], 0)])
        for k in range(3):
            for q, w in ((0, "across rows"), (1, "along rows")): z = np.array([x[f"left {k}"][q] for x in g]); print(f"{n:8s} error left in round {k}, {w:12s} rms px of each pair", *[f"{np.sign(v) * np.sqrt(abs(v)):5.2f}" for v in z[:, 0]], "| of the finding", *[f"{np.sqrt((v[1] + v[2]) / 2):.2f}" for v in z], "| r", *[f"{v[3]:.2f}" for v in z])
        for q, w in ((0, "across rows"), (1, "along rows")): print(f"{n:8s} how long it lasts, {w}, rows 0 1 2 3 4 6 8 12 16:", *[f"{v:6.3f}" for v in np.mean([x["lags"][q] for x in g], 0)])


if __name__ == "__main__": main()
