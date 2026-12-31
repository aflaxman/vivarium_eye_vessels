"""gaps.py NAME=PATTERN ... : is the field filled too evenly? In the outer field (more than .75 mm from the middle, .1 mm from the border), for every picture of 3 mm:
(a) the local energy of the line band (difference of bells of 8 and 18 um, squared, over a bell of S um) as a logarithm: its spread, skew and its likeness at lags of 60 to 600 um, for S = 25, 45, 80;
(b) ridges (maxima across the line of the picture under a bell of 8 um) stronger than a share q of the picture's strong ridges: their length per area, and the share of the field farther than 30, 50, 70, 100 um from such a ridge (q = .3, .5, .7);
(c) how the strength of a ridge pixel goes with that of others at 60 to 120 um beside it (not along the same line). env JOBS."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd

AGAIN = ("good062", "good074", "good077", "good053", "good068")
K = 3


def ridges(a, s=0.8):
    """Strength of the ridges of the picture on a grid three times as fine, 0 elsewhere."""
    f = nd.zoom(a, K, order=3, mode="nearest", grid_mode=True); s = s * K; rr, rc, cc = (nd.gaussian_filter(f, s, order=o) for o in ((2, 0), (1, 1), (0, 2)))
    mean, half = (rr + cc) / 2, np.hypot((rr - cc) / 2, rc); strong = np.maximum(half - mean, 0) * s * s; ang = 0.5 * np.arctan2(2 * rc, cc - rr); across = ang + np.pi / 2
    y, x = np.mgrid[: f.shape[0], : f.shape[1]].astype(float); g = nd.gaussian_filter(f, s); look = lambda d: nd.map_coordinates(g, [y + d * np.sin(across), x + d * np.cos(across)], order=1, mode="nearest")
    top = (g >= look(1.0)) & (g > look(-1.0)) & (strong > 0); return np.where(top, strong, 0.0), f


def read(path):
    a = np.asarray(Image.open(path).convert("L"), float); n = a.shape[0]; u = 3000.0 / n; y, x = (np.mgrid[:n, :n] + 0.5) * u / 1000 - 1.5; keep = (np.hypot(x, y) > 0.75) & (np.maximum(abs(x), abs(y)) < 1.4); out = {}
    b = nd.gaussian_filter(a, 8 / u) - nd.gaussian_filter(a, 18 / u)
    for S in (25, 45, 80):
        e = np.log(nd.gaussian_filter(b * b, S / u) + 0.3); v = np.where(keep, e - e[keep].mean(), 0); sd = e[keep].std(); out[f"energy {S} sd"] = sd; out[f"energy {S} skew"] = float((v[keep] ** 3).mean() / sd ** 3); out[f"energy {S} low5"] = float(np.percentile(e[keep], 5) - np.median(e[keep])); out[f"energy {S} top5"] = float(np.percentile(e[keep], 95) - np.median(e[keep]))
        for lag in (60, 100, 150, 200, 300, 450, 600):
            d = int(round(lag / u)); num = [(v[:, d:] * v[:, :-d])[keep[:, d:] & keep[:, :-d]].mean(), (v[d:] * v[:-d])[keep[d:] & keep[:-d]].mean()]; out[f"energy {S} like {lag}"] = float(np.mean(num) / sd ** 2)
    r, f = ridges(a); big = np.kron(keep, np.ones((K, K), bool)); pos = r[(r > 0) & big]; top = np.percentile(pos, 97)
    for q in (0.2, 0.35, 0.5, 0.7):
        at = r > q * top; mm = u / K / 1000; out[f"ridges {q} mm/mm2"] = float((at & big).sum() * mm * 1.12 / (big.sum() * mm * mm)); far = nd.distance_transform_edt(~at) * u / K
        for d in (30, 50, 70, 100): out[f"ridges {q} farther {d}"] = float((far[big] > d).mean())
    return out


if __name__ == "__main__":
    sets = {a.split("=")[0]: [f for f in sorted(glob.glob(a.split("=")[1])) if not any(k in f for k in AGAIN)] for a in sys.argv[1:]}
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: pool.map(read, f, chunksize=2) for n, f in sets.items()}
    first = next(iter(got)); print(f"{'':24s}" + "".join(f"{n[:14]:>18s}" for n in got))
    for k in got[first][0]:
        r = np.array([g[k] for g in got[first]]); line = f"{k:24s}{r.mean():9.3f} ({r.std():.3f})"
        for n in list(got)[1:]: v = np.array([g[k] for g in got[n]]); line += f"{v.mean():11.3f} {(v.mean() - r.mean()) / max(r.std(), 1e-9):+6.1f}"
        print(line)
