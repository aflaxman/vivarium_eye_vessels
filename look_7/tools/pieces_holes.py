"""pieces_holes.py NAME=PATTERN ... : separate strands or a closed net? The outer field of a deep picture (beyond 0.95 mm from the middle) under a Gaussian of SIGMA px, enlarged twice; its brightest share F is taken as vessel:
pieces F: connected pieces a mm2 (of at least 8 small pixels), holes F: dark holes that such pieces close, a mm2; big F: share of the vessel that lies in the ten largest pieces; hole um F: middle width of the holes (square root of the middle area). First family = saved scans: sd from them."""
import glob, os, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
SIGMA = float(os.environ.get("SIGMA", 0.8)); FOUR = nd.generate_binary_structure(2, 1); EIGHT = np.ones((3, 3), bool)


def one(p):
    a = np.asarray(Image.open(p).convert("L"), float)[4:-4, 4:-4]; b = nd.zoom(nd.gaussian_filter(a, SIGMA), 2, order=1); n = b.shape[0]; r, c = np.mgrid[:n, :n]; m = np.hypot(r - n / 2, c - n / 2) > 190; m[:68, :68] = False; mm2 = m.sum() * 25e-6; o = {}; b = b + 1e-6 * np.random.default_rng(1).random(b.shape)
    for F in (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5):
        v = (b > np.percentile(b[m], 100 * (1 - F))) & m; l, k = nd.label(v, EIGHT); s = np.bincount(l.ravel())[1:]; keep = np.r_[False, s >= 8]; v = keep[l]; o[f"pieces {F}"] = (s >= 8).sum() / mm2; o[f"big {F}"] = np.sort(s)[-10:].sum() / s.sum()
        h, k = nd.label(~v & m, FOUR); s = np.bincount(h.ravel())[1:]; rim = np.unique(h[nd.binary_dilation(~m, EIGHT) & m]); ok = np.ones(k + 1, bool); ok[rim] = False; ok[0] = False; t = s[ok[1:]]; t = t[t >= 8]; o[f"holes {F}"] = len(t) / mm2; o[f"hole um {F}"] = 5 * np.sqrt(np.median(t)) if len(t) else np.nan
    return o


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, p = a.split("=", 1); fam[n] = pool.map(one, [f for f in sorted(glob.glob(p)) if "good062" not in f])
    first = next(iter(fam)); names = sorted(fam[first][0], key=lambda k: (k.rsplit(" ", 1)[0], float(k.rsplit(" ", 1)[1]))); print(f"{'':14s}{'sd':>8s}" + "".join(f"{n + ' (' + str(len(v)) + ')':>17s}" for n, v in fam.items()))
    for k in names:
        x = np.array([q[k] for q in fam[first]]); sd = max((np.nanpercentile(x, 75) - np.nanpercentile(x, 25)) / 1.349, 1e-9); print(f"{k:14s}{sd:8.2f}" + "".join(f"{np.nanmedian([q[k] for q in v]):10.2f}{(np.nanmedian([q[k] for q in v]) - np.nanmedian(x)) / sd:+7.1f}" for v in fam.values()))
