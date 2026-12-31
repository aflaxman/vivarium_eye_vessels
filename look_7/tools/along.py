"""along.py NAME=PATTERN[:KEYS] ... : how the brightness of the lines goes on along their course and beside it. Lines as shape.py finds them (outer field); the brightness of a pixel of line is the picture under 4 um over the mean of all of them.
Covariance (x 100) of two pixels of line um apart, the second ONWARD of the first (both courses within 25 degrees of the way between them) or BESIDE it (both more than 65 degrees off); 0 = the variance itself. First family = real."""
import glob, sys, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from shape import ridges, middle_of, lines_of, direction, UP, UM
FAR = (10, 20, 30, 40, 60, 80, 100, 150, 200, 300); BY = (60, 80, 100, 150, 200, 300)


def one(path):
    a = np.asarray(Image.open(path).convert("L"), float); a = nd.zoom(a, UP, order=3, mode="nearest"); h, w = a.shape; k, t = ridges(nd.gaussian_filter(a, 0.6)); dark = middle_of(k); away = nd.distance_transform_edt(~dark) * UM
    edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge; sk, _ = lines_of(k, t, out); th = direction(sk); b = nd.gaussian_filter(a, 0.8); z = sk & out; v = b / b[z].mean() - 1; r, c = np.nonzero(z); o = {"variance x100": 100 * (v[z] ** 2).mean(), "skewness": (v[z] ** 3).mean() / (v[z] ** 2).mean() ** 1.5}
    for um in sorted(set(FAR + BY)):
        R = um / UM; n = max(24, int(2 * np.pi * R / 3)); on = [0.0, 0]; by = [0.0, 0]
        for f in np.arange(n) * np.pi / n:
            i, j = r + int(round(R * np.sin(f))), c + int(round(R * np.cos(f))); ok = (i >= 0) & (i < h) & (j >= 0) & (j < w); ok[ok] = z[i[ok], j[ok]]; p, q = (r[ok], c[ok]), (i[ok], j[ok]); x = v[p] * v[q]; g0, g1 = (np.abs((f - th[s] + np.pi / 2) % np.pi - np.pi / 2) for s in (p, q))
            m = (g0 < np.radians(25)) & (g1 < np.radians(25)); on[0] += x[m].sum(); on[1] += m.sum(); m = (g0 > np.radians(65)) & (g1 > np.radians(65)); by[0] += x[m].sum(); by[1] += m.sum()
        if um in FAR: o[f"onward {um}"] = 100 * on[0] / max(on[1], 1)
        if um in BY: o[f"beside {um}"] = 100 * by[0] / max(by[1], 1)
    return o


if __name__ == "__main__":
    K = {}
    with Pool(2) as pool:
        for arg in sys.argv[1:]:
            n, p = arg.split("=", 1); p, _, keys = p.partition(":"); K[n] = pool.map(one, [p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p)))
    first = list(K)[0]; print(f"{'':18s}{first:>8s}{'sd':>8s}" + "".join(f"{n:>16s}" for n in list(K)[1:]))
    for key in sorted(K[first][0], key=lambda k: (k.split()[0] not in ("variance", "skewness"), k.split()[0], int(k.split()[1]) if k.split()[-1].isdigit() else 0)):
        x = np.array([q[key] for q in K[first]]); m = np.median(x); s = max((np.percentile(x, 75) - np.percentile(x, 25)) / 1.349, 1e-9); print(f"{key:18s}{m:8.2f}{s:8.2f}" + "".join(f"{np.median([q[key] for q in K[n]]):9.2f}{(np.median([q[key] for q in K[n]]) - m) / s:+6.1f} " for n in list(K)[1:]))
