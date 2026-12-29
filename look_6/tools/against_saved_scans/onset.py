"""onset.py NAME=DEEP_PATTERN,SUPERFICIAL_PATTERN:KEYS ... : where the deep net begins, by the distance s (um) from the rim of the superficial dark middle (outside it positive): mean, 90th and 99th hundredths of the deep grey over the grey of its lines, the share of the ring that lies outside the deep dark middle, and the length of the deep lines (mm per mm2) with the grey of the lines; medians over the eyes (and the 25th and 75th for the share outside). Also the areas of the two dark middles."""
import glob, os, sys, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np, scipy.ndimage as nd
from multiprocessing import Pool
from PIL import Image
from shape import ridges, middle_of, lines_of, length, UP, UM
E = [-150, -75, 0, 50, 100, 150, 200, 250, 300, 400, 500, 650, 800]


def field(path):
    a = np.asarray(Image.open(path).convert("L"), float); f = nd.zoom(a, UP, order=3, mode="nearest"); g = nd.gaussian_filter(f, 0.6); k, t = ridges(g); dark = middle_of(k); edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True
    sk, q = lines_of(k, t, ~dark & (nd.distance_transform_edt(~dark) * UM > 450) & edge); return f, g, k, t, dark, sk, q, np.median(g[sk])


def one(job):
    name, key, deep, up = job; f, g, k, t, dark, sk, q, line = field(deep); b = field(up)[4]; s = (nd.distance_transform_edt(~b) - nd.distance_transform_edt(b)) * UM; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; o = []
    import shape; crest = shape.skeleton(shape.thin(k, t), k, q) if False else None
    sk2 = sk
    for lo, hi in zip(E, E[1:]):
        m = (s > lo) & (s <= hi) & edge
        if m.sum() < 500: o.append([np.nan] * 5); continue
        v = f[m] / line; L = (sk2 & m).sum() * UM / 1000 / (m.sum() * UM**2 / 1e6); o.append([v.mean(), np.percentile(v, 90), np.percentile(v, 99), (~dark)[m].mean(), L])
    return name, o, dark.sum() * UM**2 / 1e6, b.sum() * UM**2 / 1e6


if __name__ == "__main__":
    jobs = []
    for a in sys.argv[1:]:
        name, rest = a.split("=", 1); pats, keys = rest.rsplit(":", 1); deep, up = pats.split(",")
        keys = [os.path.basename(f)[:7] for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png"))] if keys == "all" else keys.split(","); jobs += [(name, k, deep.replace("*", k), up.replace("*", k)) for k in keys]
    with Pool(int(os.environ.get("JOBS", 3))) as p: R = p.map(one, jobs, chunksize=2)
    names = list(dict.fromkeys(r[0] for r in R)); print(" " * 24 + "".join(f"{lo:>5}-{hi:<4}" for lo, hi in zip(E, E[1:])))
    for i, w in enumerate(("mean", "90th", "99th", "outside deep middle")):
        for n in names: v = np.array([r[1] for r in R if r[0] == n], float)[:, :, i]; print(f"{w[:12]:13s}{n:9s}  " + "".join(f"{x:10.3f}" for x in np.nanmedian(v, 0)))
    for n in names: A = np.array([r[2:] for r in R if r[0] == n]); x = np.sqrt(A[:, 0] / np.pi) - np.sqrt(A[:, 1] / np.pi); print(f"{n:9s} areas deep {np.percentile(A[:, 0], (10, 25, 50, 75, 90)).round(2)}, superficial {np.percentile(A[:, 1], (10, 25, 50, 75, 90)).round(2)} mm2; radius of the deep less that of the superficial {np.percentile(x * 1000, (10, 25, 50, 75, 90)).round(0)} um; n {len(A)}")
