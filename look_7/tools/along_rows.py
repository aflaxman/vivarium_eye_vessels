"""along_vessels.py NAME=FOLDER ... : how the brightness of a vessel of the deep picture runs along it, in one scan and in the change between two scans of an eye (the five saved pairs first, then pk_EYE_{0,1} of every folder). The courses are those of the mean of the two scans (13 mm a mm2 of the outer field, shape.lines_of);
the brightness of each scan is read on them (Gaussian of 0.7 px) over its mean about the place (100 um). Lines: likeness of the brightness (one scan), of the repeating part (scan 1 x scan 2) and of the change (scan 1 - scan 2) at two places of one vessel so many um apart, over the value at 0; the spreads. SLAB=superficial for the other layer. /opt/vml -B."""
import os, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from repeats import load, registered, warped
from repeats_table import jobs_of
import shape

LAGS = np.array([0, 10, 20, 30, 40, 50, 60, 80, 100, 130, 160, 200])


def paths(sk):
    """The pieces between junctions as ordered lists of pixels."""
    lab, n, ends, knot, nk = shape.segments(sk); out = []
    for i, box in enumerate(nd.find_objects(lab), 1):
        m = lab[box] == i; r, c = np.nonzero(m)
        if len(r) < 6: continue
        at = {(p, q): k for k, (p, q) in enumerate(zip(r, c))}; near = [[at[p + a, q + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p + a, q + b) in at] for p, q in zip(r, c)]; tips = [k for k, v in enumerate(near) if len(v) == 1]
        if not tips: continue
        way, seen = [tips[0]], {tips[0]}
        while True:
            go = [k for k in near[way[-1]] if k not in seen]
            if not go: break
            here = way[-1]; k = min(go, key=lambda z: abs(r[z] - r[here]) + abs(c[z] - c[here])); way.append(k); seen.add(k)
        out.append(np.c_[r[way] + box[0].start, c[way] + box[1].start])
    return out


def laid_rows(u1, d1, u2, d2):
    """The overlay mended row by row (rows_align)."""
    import rows_align as R
    from repeats import prepared, middle
    dy, dx, inside, said = registered(u1, d1, u2, d2); A, B = [prepared(u1), prepared(d1)], [prepared(u2), prepared(d2)]; use = inside & ~middle(d1); s, top = R.shifts(A, B, dy, dx, use.astype(float), 1.0); L, Q, T = s; good = use.mean(1) > .5; g = good & (np.abs(L).max(1) < R.REACH - .1) & (np.abs(Q).max(1) < R.REACH - .1)
    c = [np.cov(L[g, q], Q[g, q]) for q in (0, 1)]; w = np.array([np.clip(c[q][0, 1] / max((c[q][0, 0] + c[q][1, 1] + 2 * c[q][0, 1]) / 4, 1e-6), 0, 1) for q in (0, 1)]); step = np.where(np.abs(T) < R.REACH - .1, T, 0) * w
    return u1, d1, u2, d2, dy + step[:, :1], dx + step[:, 1:], inside


def one(job):
    name, j = job; tail = 1 if os.environ.get("SLAB", "deep") == "deep" else 0; u1, d1, u2, d2 = map(load, j)
    if name != "saved": u2, d2 = (np.clip(np.fft.ifft2(nd.fourier_shift(np.fft.fft2(q), (.5, .5))).real, 0, 255) for q in (u2, d2))
    u1, d1, u2, d2, dy, dx, _ = laid_rows(u1, d1, u2, d2); inside = _; a, b = (d1, warped(d2, dy, dx)) if tail else (u1, warped(u2, dy, dx)); b = np.interp(np.interp(b, np.sort(b[inside]), np.linspace(0, 1, inside.sum())), np.linspace(0, 1, inside.sum()), np.sort(a[inside]))
    m = (a + b) / 2; big = nd.zoom(m, 2, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(big, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * 5; ok = nd.zoom(inside.astype(float), 2, order=0) > .5; ok = nd.binary_erosion(ok, iterations=24); out = ~dark & (away > 150) & ok
    sk, q = shape.lines_of(k, t, out); sk = sk & out; A, B = (nd.gaussian_filter(nd.zoom(z, 2, order=3, mode="nearest"), 1.4) for z in (a, b)); w = nd.gaussian_filter(sk.astype(float), 20); la, lb = (nd.gaussian_filter(np.where(sk, z, 0), 20) / np.maximum(w, 1e-6) for z in (A, B)); A, B = A / np.maximum(la, 1e-6), B / np.maximum(lb, 1e-6)
    sums = np.zeros((3, len(LAGS))); count = np.zeros(len(LAGS)); mean = [], []
    P = paths(sk)
    for p in P: mean[0].append(A[p[:, 0], p[:, 1]]); mean[1].append(B[p[:, 0], p[:, 1]])
    ma, mb = np.concatenate(mean[0]).mean(), np.concatenate(mean[1]).mean()
    for p, va, vb in zip(P, *mean):
        s = np.r_[0, np.cumsum(5 * np.hypot(*np.diff(p, axis=0).T))]; at = np.arange(0, s[-1], 10.0); x, y = np.interp(at, s, va - ma), np.interp(at, s, vb - mb)
        for i, lag in enumerate((LAGS // 10).tolist()):
            if len(at) <= lag: break
            p0, p1, q0, q1 = x[: len(x) - lag], x[lag:], y[: len(y) - lag], y[lag:]; sums[0, i] += ((p0 * p1).sum() + (q0 * q1).sum()) / 2; sums[1, i] += ((p0 * q1).sum() + (q0 * p1).sum()) / 2; sums[2, i] += ((p0 - q0) * (p1 - q1)).sum() / 2; count[i] += len(p0)
    return sums / np.maximum(count, 1), np.mean([len(p) for p in P])


if __name__ == "__main__":
    given = [("saved", None)] + [a.split("=", 1) for a in sys.argv[1:]]; jobs = [(n, j) for n, f in given for j in jobs_of(n, f)]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: got = pool.map(one, jobs, chunksize=1)
    for i, what in enumerate(("one scan", "what repeats", "what changes")):
        print(f"{what:14s}   var at 0 | over it, at " + " ".join(f"{v:5d}" for v in LAGS[1:]) + " um | half the squared step over 20, 40 um")
        for n, _ in given:
            C = np.array([g[0][i] for (m, _), g in zip(jobs, got) if m == n]); c = np.nanmean(C, 0); sd = np.nanstd(C[:, 0], ddof=1); print(f"{n:14s} {c[0]:6.4f} ({sd:.4f}) |" + " " * 9 + " ".join(f"{v:5.2f}" for v in c[1:] / c[0]) + f"    | {c[0] - c[2]:.4f} {c[0] - c[4]:.4f}")
