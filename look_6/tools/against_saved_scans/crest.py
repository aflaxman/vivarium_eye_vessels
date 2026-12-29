"""crest.py NAME=PATTERN[:KEYS] ... : the grain along the crests of vessels by their width (superficial pictures of 300 x 300, enlarged twice: 5 um a pixel). Crests are those of the ridges of 15 and 25 um (sigma) together with the capillary ones of shape.py; the width is that at half height over the lower valley; the grain is the spread of the grey along the crest (smoothed by 4 um) about its mean over 100 um along the line, over that mean. Median over the pictures, with the 10th and 90th hundredth of the real ones."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
import shape
UM = shape.UM; BINS = [(0, 26), (26, 34), (34, 44), (44, 60), (60, 120)]


def of(path):
    a = nd.zoom(np.asarray(Image.open(path).convert("L"), float), shape.UP, order=3, mode="nearest"); best = None
    for s in (2.0, 3.0, 5.0):
        rr, rc, cc = (nd.gaussian_filter(a, s, order=o) * s ** 1.5 for o in ((2, 0), (1, 1), (0, 2))); mean, half = (rr + cc) / 2, np.hypot((rr - cc) / 2, rc); k = np.maximum(half - mean, 0); t = 0.5 * np.arctan2(2 * rc, cc - rr)
        best = (k, t) if best is None else (np.where(k > best[0], k, best[0]), np.where(k > best[0], t, best[1]))
    k, t = best; crest = shape.thin(k, t); edge = np.zeros_like(crest); edge[24:-24, 24:-24] = True; q = np.percentile(k[edge], 80); sk = remove_small_objects(skeletonize(nd.binary_dilation(crest & (k > q), np.ones((3, 3))) & (k > 0.6 * q)), 12, connectivity=2)
    th = shape.direction(sk); lab, n, *_ = shape.segments(sk); r, c = np.nonzero(sk & (lab > 0) & edge); an = th[r, c]; dr, dc = np.cos(an), -np.sin(an); u = np.arange(-16, 16.01, 0.5); P = nd.map_coordinates(nd.gaussian_filter(a, 1.0), [r[:, None] + dr[:, None] * u, c[:, None] + dc[:, None] * u], order=1, mode="nearest"); mid = len(u) // 2; j = np.argmax(P[:, mid - 4:mid + 5], 1) + mid - 4; m = np.arange(len(r)); top = P[m, j]; W = np.zeros(len(r))
    for side in (-1, 1):
        base = np.min(np.where((u[None] - u[j][:, None]) * side > 0, P, np.inf), 1); half = (top + np.maximum(base, 0)) / 2; at = np.full(len(r), np.nan)
        for step in range(1, 30): x = np.clip(j + side * step, 0, len(u) - 1); hit = np.isnan(at) & (P[m, x] <= half); at[hit] = step * 0.5
        W += at * UM
    wide = np.zeros_like(a); wide[r, c] = np.nan_to_num(W); on = np.zeros_like(sk); on[r, c] = np.isfinite(W); s = 50 / UM; w = nd.gaussian_filter(on.astype(float), s); width = nd.gaussian_filter(wide * on, 20 / UM) / np.maximum(nd.gaussian_filter(on.astype(float), 20 / UM), 1e-9); g = nd.gaussian_filter(a, 0.8); v = np.zeros_like(a); v[on] = g[on]
    out = {}
    for lo, hi in BINS:
        z = on & (width >= lo) & (width < hi); x = np.where(z, v, 0); mean = nd.gaussian_filter(x, s) / np.maximum(nd.gaussian_filter(z.astype(float), s), 1e-9); ok = z.sum() > 150; out[f"{lo}-{hi} um grain"] = (v[z] / mean[z]).std() if ok else np.nan; out[f"{lo}-{hi} um grey"] = np.median(v[z]) if ok else np.nan; out[f"{lo}-{hi} um mm"] = z.sum() * UM * 1.12 / 1000
    return out


if __name__ == "__main__":
    K = {}
    with Pool(int(os.environ.get("JOBS", 2))) as pool:
        for arg in sys.argv[1:]:
            n, p = arg.split("=", 1); p, _, keys = p.partition(":"); K[n] = pool.map(of, [p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p)))
    print(f"{'':16s}{'real':>24s}" + "".join(f"{n:>10s}" for n in K if n != "real"))
    for key in K["real"][0]: print(f"{key:16s}" + "{:8.3f}{:8.3f}{:8.3f}".format(*np.nanpercentile([q[key] for q in K["real"]], [10, 50, 90])) + "".join(f"{np.nanmedian([q[key] for q in v]):10.3f}" for n, v in K.items() if n != "real"))
