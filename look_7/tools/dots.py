"""dots.py NAME=PATTERN ... : white dots and the dark middle of deep pictures (300 x 300, 10 um), the 68 saved scans beside my own. Dots: local maxima of the picture under a Gaussian of 0.7 px whose two curvatures are alike (the weaker at least 0.45 of the stronger, scale 1.0 px),
by how far they stand out: grey over the median grey of the ridges (crests) within 15 px. A mm2 of the net. Off: of these how many have no crest that goes on for 80 um. The middle by the distance inside its rim: mean grey, spread, black share, likeness of neighbours along x and y. /opt/vml -B."""
import glob, os, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from shape import ridges, middle_of, thin, UP, UM
AGAIN = ("good062", "good074", "good077", "good053", "good068")


def one(path):
    a = np.asarray(Image.open(path).convert("L"), float); big = nd.zoom(a, UP, order=3, mode="nearest"); k, t = ridges(nd.gaussian_filter(big, 0.6)); dark = middle_of(k)[::UP, ::UP][:300, :300]; away, inside = nd.distance_transform_edt(~dark) * 10, nd.distance_transform_edt(dark) * 10; o = {}
    edge = np.zeros(a.shape, bool); edge[12:-12, 12:-12] = True; net = ~dark & (away > 100) & edge; km2 = net.sum() * 1e-4
    s = nd.gaussian_filter(a, 0.7); rr, rc, cc = (nd.gaussian_filter(a, 1.0, order=q) for q in ((2, 0), (1, 1), (0, 2))); m, h = (rr + cc) / 2, np.hypot((rr - cc) / 2, rc); strong, weak = h - m, -h - m  # both positive at a dot
    top = (s == nd.maximum_filter(s, size=5)) & (weak > 0) & (weak > 0.45 * strong) & net
    kk, tt = ridges(a); crest = thin(kk, tt) & net & (kk > np.percentile(kk[net], 60)); grey = np.where(crest, s, 0.0); level = nd.gaussian_filter(grey, 10) / np.maximum(nd.gaussian_filter(crest.astype(float), 10), 1e-6)
    out = s / np.maximum(level, 1e-6); lab, n = nd.label(crest & ~nd.binary_dilation(top, np.ones((3, 3))), np.ones((3, 3))); size = np.bincount(lab.ravel()); size[0] = 0; near = nd.maximum_filter(size[lab], size=7)
    for q in (1.4, 1.7, 2.0, 2.5): o[f"dots over {q} a mm2"] = (top & (out > q)).sum() / km2
    z = top & (out > 1.7); o["of these beside no line of 80 um"] = (z & (near < 7)).sum() / max(z.sum(), 1)
    c = out[crest]; o["crest grey 5 %"], o["crest grey 50 %"], o["crest grey 95 %"], o["crest grey 99 %"], o["crest grey 99.8 %"] = np.percentile(c, [5, 50, 95, 99, 99.8])
    g = np.median(s[crest])
    for lo, hi in ((20, 60), (60, 100), (100, 160), (160, 250), (250, 400), (400, 800)):
        z = dark & (inside > lo) & (inside <= hi)
        if z.sum() > 150: v = a[z]; o[f"middle {lo}-{hi}: mean"], o[f"middle {lo}-{hi}: sd"], o[f"middle {lo}-{hi}: black"], o[f"middle {lo}-{hi}: 99 %"] = v.mean() / g, v.std() / g, (v < 3).mean(), np.percentile(v, 99) / g
    z = dark & (inside > 100); d = a - nd.gaussian_filter(np.where(z, a, 0), 8) / np.maximum(nd.gaussian_filter(z.astype(float), 8), 1e-6)
    for name, (dy, dx) in {"x1": (0, 1), "x2": (0, 2), "x3": (0, 3), "x5": (0, 5), "y1": (1, 0), "y2": (2, 0), "y3": (3, 0)}.items():
        p, q = d[: 300 - dy, : 300 - dx], d[dy:, dx:]; w = z[: 300 - dy, : 300 - dx] & z[dy:, dx:]; o["middle likeness " + name] = np.mean(p[w] * q[w]) / np.mean(d[z] ** 2)
    v = d[z]; o["middle skew"], o["middle kurtosis"] = (v**3).mean() / (v**2).mean() ** 1.5, (v**4).mean() / (v**2).mean() ** 2
    row = np.array([a[r][z[r]].mean() for r in range(300) if z[r].sum() > 40]); o["middle rows: spread of means"] = np.std(row - nd.gaussian_filter1d(row, 8)) / g if len(row) > 30 else np.nan
    return o


if __name__ == "__main__":
    given = [("saved", S + "/real/aroma_open/good*_deep.png")] + [a.split("=", 1) for a in sys.argv[1:]]; files = [(n, f) for n, p in given for f in sorted(glob.glob(p)) if not any(k in f for k in AGAIN)]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: R = pool.map(one, [f for _, f in files], chunksize=2)
    names = max((list(r) for r in R), key=len); print(f"{'':34s}" + f"{'saved':>9s}{'spread':>8s}" + "".join(f"{n:>9s}" for n, _ in given[1:]))
    for k in names:
        V = {n: np.array([r.get(k, np.nan) for (m, _), r in zip(files, R) if m == n]) for n, _ in given}; m, sd = np.nanmean(V["saved"]), np.nanstd(V["saved"], ddof=1); print(f"{k:34s}{m:9.3f}{sd:8.3f}" + "".join(f"{np.nanmean(V[n]):9.3f}{'*' if abs(np.nanmean(V[n]) - m) > sd else ' '}"[:10] for n, _ in given[1:]))
