"""The single thread of the fine net, at a finer pixel (picture enlarged four times, cubic).

    python threads.py NAME=PICTURE ...

Greys matched on the tissue; away from wide vessels and from the dark centre. The crests of the
enlarged picture between 10 and 45 um are followed as lines. Printed, for the lines of 60 um and more
that are the brightest 12 mm per mm2: the width of a thread at half its height above its two flanks
(um), its height, how its brightness holds along it (the correlation along the line at 10, 20, 30, 40
um and the spread over the mean), the share of its length below 0.6 of its own mean, the dips per mm,
and how it bends: the spread of the direction change within 20, 40 and 80 um (degrees).
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize
from uneven import at_the_tissue, belt, grey, reference, PICTURES
from wriggle import paths

Z = 4
UM = 10.0 / Z


def threads(raw, barred=None):
    p = at_the_tissue(raw, reference).astype(float) / 255.0
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    wide = ndimage.binary_opening(ndimage.gaussian_filter(p, 2.0) > 0.52, iterations=1)
    ok = (d > 25) & ~ndimage.binary_dilation(wide, iterations=4)
    ok[:5] = ok[-5:] = False; ok[:, :5] = ok[:, -5:] = False
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0:y1, x0:x1] = False
    big = np.clip(ndimage.zoom(p, Z, order=3, grid_mode=True, mode="nearest"), 0, None)
    may = np.repeat(np.repeat(ok, Z, 0), Z, 1)
    s = 0.7 * Z  # 7 um
    soft = ndimage.gaussian_filter(big, s)
    hxx = ndimage.gaussian_filter(big, s, order=(0, 2)); hyy = ndimage.gaussian_filter(big, s, order=(2, 0)); hxy = ndimage.gaussian_filter(big, s, order=(1, 1))
    root = np.hypot(0.5 * (hxx - hyy), hxy)
    curve = -(0.5 * (hxx + hyy) - root)  # how sharply it falls across
    along = np.arctan2(hxy, 0.5 * (hxx - hyy)) * 0.5  # of the larger second derivative: along the line
    ux, uy = np.cos(along), np.sin(along)
    nx, ny = -uy, ux
    yy, xx = np.mgrid[: big.shape[0], : big.shape[1]].astype(float)
    one = ndimage.map_coordinates(soft, [yy + 1.0 * ny, xx + 1.0 * nx], order=1, mode="nearest")
    two = ndimage.map_coordinates(soft, [yy - 1.0 * ny, xx - 1.0 * nx], order=1, mode="nearest")
    ridge = (soft >= one) & (soft >= two) & (curve > 0) & may
    ridge = skeletonize(ndimage.binary_closing(ridge, np.ones((3, 3))) & may)
    lines = [w for w in paths(ridge) if len(w) * 1.1 * UM >= 60.0]
    bright = np.array([soft[w[:, 0].astype(int), w[:, 1].astype(int)].mean() for w in lines])
    long = np.array([np.hypot(*np.diff(w, axis=0).T).sum() * UM / 1000 for w in lines])
    order = np.argsort(-bright)
    mm2 = may.sum() * (UM / 1000) ** 2
    take = order[np.cumsum(long[order]) <= 12.0 * mm2]
    t = np.arange(-6 * Z, 6 * Z + 1) * 0.5  # +- 30 um in half fine pixels
    widths, heights, spread, low, dips, corr = [], [], [], [], [], {10: [], 20: [], 30: [], 40: []}
    turns = {20: [], 40: [], 80: []}
    total = 0.0
    mild = ndimage.gaussian_filter(big, 0.3 * Z)
    for i in take:
        w = lines[i].astype(float)
        # an even course
        w = np.column_stack([ndimage.gaussian_filter1d(w[:, k], 2.5, mode="nearest") for k in (0, 1)])
        step = np.r_[0, np.cumsum(np.hypot(*np.diff(w, axis=0).T))] * UM
        at = np.arange(0, step[-1], 2.5)
        w = np.column_stack([np.interp(at, step, w[:, k]) for k in (0, 1)])
        if len(w) < 20:
            continue
        g = np.gradient(w, axis=0); g /= np.maximum(np.hypot(g[:, 0], g[:, 1]), 1e-9)[:, None]
        across = np.column_stack([-g[:, 1], g[:, 0]])
        prof = ndimage.map_coordinates(big, [w[:, 0, None] + t[None] * across[:, 0, None], w[:, 1, None] + t[None] * across[:, 1, None]], order=1, mode="nearest")
        v = ndimage.map_coordinates(mild, w.T, order=1, mode="nearest")
        # width: where the profile falls half way to the lowest point of its flank within 25 um
        mid = len(t) // 2
        for q in prof[::4]:
            top = q[mid - 2 : mid + 3].max()
            left, right = q[: mid + 1][::-1], q[mid:]
            total_w = 0.0
            for side in (left, right):
                lowest = int(np.argmin(side[: 5 * Z * 2]))
                half = 0.5 * (top + side[lowest])
                under = np.flatnonzero(side[: lowest + 1] < half)
                total_w += (under[0] if len(under) else lowest) * 0.5 * UM
            widths.append(total_w); heights.append(top - 0.5 * (left[: 10 * Z].min() + right[: 10 * Z].min()))
        m = v.mean(); spread.append(v.std() / m); low.append((v < 0.6 * m).mean())
        lo = np.flatnonzero((v[1:-1] < v[:-2]) & (v[1:-1] <= v[2:]) & (v[1:-1] < 0.75 * m)) + 1
        dips.append(len(lo)); total += at[-1] / 1000
        a = v - m
        for lag in corr:
            k = int(lag / 2.5)
            if len(a) > 2 * k:
                corr[lag].append((float((a[k:] * a[:-k]).sum()), float((a * a).sum() * (len(a) - k) / len(a))))
        way = np.unwrap(2 * np.arctan2(g[:, 0], g[:, 1])) / 2
        for lag in turns:
            k = int(lag / 2.5)
            if len(way) > k:
                turns[lag].extend(np.degrees(way[k:] - way[:-k])[::2])
    out = {"width um q25": np.quantile(widths, .25), "width um q50": np.median(widths), "width um q75": np.quantile(widths, .75), "height": np.mean(heights),
           "along cv": np.mean(spread), "low share": np.mean(low), "dips/mm": np.sum(dips) / total}
    for lag, v in corr.items():
        v = np.array(v); out[f"along r{lag}"] = v[:, 0].sum() / v[:, 1].sum()
    for lag, v in turns.items():
        out[f"turn {lag}"] = np.std(v)
    n = np.array([len(lines[i]) for i in take]) * 1.1 * UM
    out["length um"] = float((n * n).sum() / n.sum())
    out["lines/mm2"] = len(take) / mm2
    return {k: float(v) for k, v in out.items()}


if __name__ == "__main__":
    rows = {n: threads(grey(str(q)), b) for n, (q, b) in PICTURES.items() if n != "kawai"}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); rows[n] = threads(grey(path))
    names = list(next(iter(rows.values())))
    print(f"{'':14s}" + "".join(f"{n[:9]:>10s}" for n in rows) + "     real mean   ours")
    for name in names:
        v = np.array([rows[n][name] for n in rows])
        print(f"{name:14s}" + "".join(f"{x:10.3f}" for x in v) + f"   {v[:4].mean():8.3f} {v[4:].mean():8.3f}  {(v[4:].mean() - v[:4].mean()) / max(v[:4].std(ddof=1), 1e-9):+6.1f}")
