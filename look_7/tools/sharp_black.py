"""sharp_black.py NAME=PATTERN ... : what goes with a place of low sharpness within one deep picture: the share of black pixels, the mean grey, the contrast, the low grey. Places are bells of 90 um on a grid of 120 um outside .75 mm of the middle.
For every picture: the correlation of each with the sharpness, and the slope of each on sharpness (in units per spread of saved sharpness .125) with mean grey and contrast held (least squares). Also the shares of black and the greys at places of the lowest
and the highest fifth of sharpness. env JOBS."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd


def read(f):
    a = np.asarray(Image.open(f).convert("L"), float); a = nd.zoom(a, 300 / a.shape[0], order=1) if a.shape[0] not in (300, 1024) else a; u = 3000.0 / a.shape[0]; g = lambda s, x=a: nd.gaussian_filter(x, s / u, mode="reflect"); far = lambda x: g(90, x)
    b = {n: g(lo) - g(hi) for n, lo, hi in (("fine", 4, 8), ("middle", 9, 18))}; e = {n: np.log(far(v * v) + 1e-3) for n, v in b.items()}
    y, x = (np.mgrid[: a.shape[0], : a.shape[1]] + 0.5) * u / 1000 - 1.5; keep = (np.hypot(x, y) > 0.75) & (np.maximum(abs(x), abs(y)) < 1.4); st = int(120 / u); at = lambda v: v[st // 2:: st, st // 2:: st][keep[st // 2:: st, st // 2:: st]]
    sharp = at(e["fine"] - e["middle"]); black = at(far((a < 3) * 1.0)); mean = at(far(a)); contrast = at(e["middle"]); white = at(far((a > 200) * 1.0)); var = at(np.sqrt(np.maximum(far((a - far(a)) ** 2), 0)))
    out = {}; M = np.column_stack([np.ones(len(sharp)), sharp, mean, contrast])
    for n, v in (("black", black), ("mean", mean), ("contrast", contrast), ("white", white), ("sd", var)):
        out[f"r {n}"] = np.corrcoef(sharp, v)[0, 1]; lo, hi = sharp <= np.quantile(sharp, .2), sharp >= np.quantile(sharp, .8); out[f"{n} low fifth"] = v[lo].mean(); out[f"{n} high fifth"] = v[hi].mean()
    out["black on sharp, held"] = np.linalg.lstsq(M, black, rcond=None)[0][1] * .125; out["sd sharp"] = sharp.std(); return out


if __name__ == "__main__":
    sets = {a.split("=")[0]: sorted(glob.glob(a.split("=")[1])) for a in sys.argv[1:]}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: got = {n: pool.map(read, f) for n, f in sets.items()}
    first = next(iter(got)); print(f"{'':24s}" + "".join(f"{n[:12]:>16s}" for n in got))
    for k in got[first][0]:
        r = np.array([g[k] for g in got[first]]); line = f"{k:24s}{r.mean():8.3f} ({r.std():.3f})"
        for n in list(got)[1:]: v = np.array([g[k] for g in got[n]]); line += f"{v.mean():9.3f} {(v.mean() - r.mean()) / r.std():+6.1f}"
        print(line)
