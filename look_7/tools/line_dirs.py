"""line_dirs.py NAME=PATTERN ... : single scans. On crests of clear lines, by the direction of the line (along the row, slanted, across the rows): how the brightness carries on ALONG the line (likeness at 1, 2, 3, 4 pixels, about its mean over 9 pixels), how it falls ACROSS, and how rough the second step is. The direction is read from a smoothed copy (1.3 px)."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage
DIRS = ["along the row", "slanted", "across the rows"]


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); n = a.shape[0]; yy, xx = np.mgrid[:n, :n]; m = ndimage.gaussian_filter(a, 8); p = a / np.maximum(m, 1)
    soft = ndimage.gaussian_filter(a, 5); low = soft < .52 * np.median(soft); lab, _ = ndimage.label(low); c = lab[140:160, 140:160]; k = np.bincount(c[c > 0]).argmax() if (c > 0).any() else 0; mid = ndimage.binary_opening(lab == k, iterations=3) if k else np.zeros_like(low); use = (ndimage.distance_transform_edt(~mid) > 6) & (yy > 8) & (yy < n - 9) & (xx > 8) & (xx < n - 9)
    s = 1.6; g = [ndimage.gaussian_filter(p, s, order=o) for o in ((0, 2), (2, 0), (1, 1))]; hxx, hyy, hxy = g; root = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); r = root - (hxx + hyy) / 2; along = 0.5 * np.arctan2(2 * hxy, hxx - hyy)  # eigenvector of the larger (least negative) second derivative = along the line
    q = ndimage.gaussian_filter(p, 1.0); at = lambda z, iy, ix, t, l: ndimage.map_coordinates(z, [iy + l * np.sin(t), ix + l * np.cos(t)], order=1)
    across = along + np.pi / 2; c1 = ndimage.map_coordinates(q, [yy + np.sin(across), xx + np.cos(across)], order=1); c2 = ndimage.map_coordinates(q, [yy - np.sin(across), xx - np.cos(across)], order=1); aniso = root / np.maximum(r, 1e-9); crest = (q >= c1) & (q >= c2) & use & (r > np.percentile(r[use], 78)) & (aniso > .40)
    deg = np.abs(np.degrees(along)); deg = np.minimum(deg, 180 - deg); out = []
    for lo, hi in ((0, 22.5), (22.5, 67.5), (67.5, 91)):
        sel = crest & (deg >= lo) & (deg < hi); iy, ix = np.nonzero(sel); t = along[sel]
        L = np.arange(-4, 5); v = np.stack([at(p, iy, ix, t, l) for l in L]); d = v - v.mean(0); var = (d ** 2).mean(); lik = [np.mean(d[:-k_] * d[k_:]) / var for k_ in (1, 2, 3)]
        w = np.stack([at(p, iy, ix, t + np.pi / 2, l) for l in L]); prof = w.mean(1) / w.mean(1)[4]; step2 = np.mean((v[3:6] * np.array([1, -2, 1])[:, None]).sum(0) ** 2) / np.mean(v[4]) ** 2
        out.append([sel.sum() / max(crest.sum(), 1), np.sqrt(var) / v.mean(), *lik, step2, *(prof[4:8] + prof[4:0:-1]) / 2, v[4].mean()])
    return np.array(out)


def main():
    sets = dict(k.split("=", 1) for k in sys.argv[1:])
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: np.array(pool.map(one, sorted(glob.glob(p)), chunksize=2)) for n, p in sets.items()}
    print("share of crests; roughness along (sd over 9 px / mean); likeness along at 1, 2, 3 px; second step; profile across at 1, 2, 3 px; brightness of crest / field")
    for i, name in enumerate(DIRS):
        print(name)
        for n, g in got.items(): m, s = np.nanmean(g[:, i], 0), np.nanstd(g[:, i], 0); print(f"   {n:8s} {len(g):3d}  share {m[0]:.3f}  rough {m[1]:.3f} ({s[1]:.3f})  like {m[2]:5.2f} {m[3]:5.2f} {m[4]:5.2f} ({s[2]:.2f} {s[3]:.2f})  step2 {m[5]:.3f} ({s[5]:.3f})  across {m[7]:.2f} {m[8]:.2f} {m[9]:.2f}  crest {m[10]:.2f}")


if __name__ == "__main__": main()
