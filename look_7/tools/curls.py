"""curls.py SAVED_PATTERN NAME=PATTERN ... : how the clear lines of a deep picture bend. Lines as in shape.py at LENGTH (13) mm a mm2; every piece between two junctions is followed pixel by pixel, its course smoothed over 12 um, and for windows of 60, 120 and 200 um along it: the mean turn from one end to the other, the share above 60, 90 and 120 degrees (hairpins), and
the sum of all turning a mm. By the strength of the piece (its mean ridge strength): the strongest quarter, the middle, the weakest quarter by length. Also pieces longer than 200 um by length, lone pieces (no junction at either end) by length, and the brightness between lines (grey 20-35 um beside a piece over that on it). env LENGTH, JOBS."""
import glob, os, sys
import numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
from shape import EIGHT, UM, UP
AG = ("good062", "good074", "good077", "good053", "good068"); shape.LENGTH = float(os.environ.get("LENGTH", 13)); AT = ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))


def paths(sk):
    """The pieces between junctions as ordered lists of pixels, and whether both ends are free."""
    n8 = nd.convolve(sk.astype(int), EIGHT.astype(int), mode="constant") - 1; knots = nd.binary_dilation(sk & (n8 >= 3), EIGHT) & sk; lab, n = nd.label(sk & ~knots, EIGHT); near = nd.binary_dilation(knots, EIGHT); out = []
    for i, box in enumerate(nd.find_objects(lab), 1):
        r, c = np.nonzero(lab[box] == i)
        if len(r) < 8: continue
        r, c = r + box[0].start, c + box[1].start; P = {p: k for k, p in enumerate(zip(r.tolist(), c.tolist()))}; deg = [sum((a + y, b + x) in P for y, x in AT) for a, b in P]; ends = [p for p, d in zip(P, deg) if d <= 1]
        p = ends[0] if ends else next(iter(P)); seen = [p]; left = set(P) - {p}
        while True:
            q = next(((p[0] + y, p[1] + x) for y, x in AT if (p[0] + y, p[1] + x) in left), None)
            if q is None: break
            seen.append(q); left.discard(q); p = q
        if len(seen) >= 8: out.append((np.array(seen, float), not (near[seen[0]] or near[seen[-1]]), not ends))
    return out


def one(f):
    a = nd.zoom(np.asarray(Image.open(f).convert("L"), float), UP, order=3, mode="nearest"); a = np.maximum(a, 0); k, t = shape.ridges(nd.gaussian_filter(a, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[16:-16, 16:-16] = True; field = ~dark & (away > 40) & edge
    sk, q = shape.lines_of(k, t, ~dark & (away > 450) & edge); rows = []; g = nd.gaussian_filter(a, 0.8); W = {60: [], 120: [], 200: []}; tot = []
    for p, lone, ring in paths(sk):
        m = p.mean(0).astype(int)
        if not field[m[0], m[1]]: continue
        s = nd.gaussian_filter1d(p, 12 / UM / 1.12, axis=0, mode="nearest"); d = np.gradient(s, axis=0); step = np.hypot(*d.T) * UM; th = np.unwrap(np.arctan2(d[:, 0], d[:, 1])); L = np.cumsum(step); long = L[-1]; w = k[p[:, 0].astype(int), p[:, 1].astype(int)].mean(); n = np.c_[d[:, 1], -d[:, 0]] / np.maximum(np.hypot(*d.T), 1e-9)[:, None]
        on = nd.map_coordinates(g, s.T, order=1).mean(); beside = np.mean([nd.map_coordinates(g, (s + side * off / UM * n).T, order=1, mode="nearest").mean() for side in (-1, 1) for off in (20, 27, 34)]); tot.append((w, long, np.abs(np.diff(th)).sum(), lone, ring, on, beside))
        for u in W:
            j = np.searchsorted(L, L + u); ok = j < len(L)
            if ok.any(): turn = np.degrees(np.abs(th[np.minimum(j, len(L) - 1)] - th))[ok]; W[u] += list(zip([w] * ok.sum(), turn))
    T = np.array(tot, float); o = {}; order = np.argsort(T[:, 0]); by = np.cumsum(T[order, 1]) / T[:, 1].sum(); lo, hi = T[order[np.searchsorted(by, 0.25)], 0], T[order[np.searchsorted(by, 0.75)], 0]
    for tag, z in (("all", lambda w: np.ones(len(w), bool)), ("strong", lambda w: w > hi), ("weak", lambda w: w < lo)):
        for u, r in W.items(): r = np.array(r).reshape(-1, 2); r = r[z(r[:, 0])]; o[f"turn {u} {tag}"] = r[:, 1].mean() if len(r) else np.nan; o[f"over {(60, 90, 120)[(60, 120, 200).index(u)]} in {u} {tag}"] = 100 * (r[:, 1] > (60, 90, 120)[(60, 120, 200).index(u)]).mean() if len(r) else np.nan
        x = T[z(T[:, 0])]; o[f"turning a mm {tag}"] = np.degrees(x[:, 2].sum()) / (x[:, 1].sum() / 1000); o[f"beside over on {tag}"] = (x[:, 6] * x[:, 1]).sum() / (x[:, 5] * x[:, 1]).sum(); o[f"in pieces > 200 um % {tag}"] = 100 * x[x[:, 1] > 200, 1].sum() / x[:, 1].sum(); o[f"lone % {tag}"] = 100 * x[x[:, 3] > 0, 1].sum() / x[:, 1].sum(); o[f"piece by length {tag}"] = (x[:, 1] ** 2).sum() / x[:, 1].sum()
    return o


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        R = pool.map(one, [f for f in sorted(glob.glob(sys.argv[1])) if not any(k in f for k in AG)], chunksize=2); V = {a.split("=", 1)[0]: pool.map(one, sorted(glob.glob(a.split("=", 1)[1])), chunksize=2) for a in sys.argv[2:]}
    print("".ljust(30) + "saved".rjust(16) + "".join(n.rjust(16) for n in V))
    for key in R[0]: r = np.array([o[key] for o in R]); m, s = np.nanmean(r), np.nanstd(r, ddof=1); print(key.ljust(30) + f"{m:9.3g} ({s:4.2g})" + "".join(f"{np.nanmean([o[key] for o in v]):9.3g} ({(np.nanmean([o[key] for o in v]) - m) / s:+4.1f})" for v in V.values()))
