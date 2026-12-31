"""regions_up.py SAVED_UP=SAVED_DEEP NAME=UP_PATTERN:DEEP_PATTERN ... : does the texture of a window of the deep picture go with the window above it in the superficial picture? Within scans; slopes in spreads."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
sys.path[:0] = ["SCRATCH/tools_real"]
import regions as R
from PIL import Image
from scipy import ndimage


def up(path):
    p = np.asarray(Image.open(path).convert("L"), float) / 255.0; n = p.shape[0]; W = R.WIN; s = ndimage.gaussian_filter(p, 1.0); wide = ndimage.gaussian_filter(p, 3.0); rows = []
    big = wide > 1.45 * np.median(wide)  # large vessels
    for y in range(3, n - W - 2, W // 2):
        for x in range(3, n - W - 2, W // 2):
            if np.hypot(x + W / 2 - n / 2, y + W / 2 - n / 2) < 55 + 0.35 * W: continue
            w = (slice(y, y + W), slice(x, x + W)); q = p[w]; b = big[w]; small = q[~b]
            rows.append([np.log(q.mean()), b.mean(), np.log(small.mean()), np.log(q.std() / q.mean()), np.log((small < 0.1).mean() + 0.02), np.log(((x + W / 2 - n / 2) ** 2 + (y + W / 2 - n / 2) ** 2) ** .5)])
    return np.array(rows)


NAMES = ["mean above", "share of wide vessels", "mean of the small", "contrast above", "black above", "way from the middle"]


def main():
    sets = {}
    for a in sys.argv[1:]:
        k, v = a.split("=", 1); u, d = v.split(":"); fu, fd = R.files(u), R.files(d); fu = [f for f in fu if not f.endswith("_deep.png")]; assert len(fu) == len(fd), (len(fu), len(fd)); sets[k] = (fu, fd)
    show = ["mean", "contrast", "low 25%", "black", "ridges", "valleys", "energy", "energy 28-38", "energy 95-130", "energy 180-260", "finest", "skew", "bright pieces"]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        for k, (fu, fd) in sets.items():
            U, Dn = pool.map(up, fu, chunksize=2), pool.map(R.numbers, fd, chunksize=2); names = Dn[0][0]; c = lambda v: v - v.mean(0)
            X = np.concatenate([c(u) for u in U]); Y = np.concatenate([c(d[2]) for d in Dn]); X = X / X.std(0); Ys = Y / Y.std(0)
            print(k, len(fu), "scans; correlation within scans of the deep window with the window above; last: share of its variance that the six explain"); print(" " * 16 + "".join(f"{n[:13]:>15s}" for n in NAMES))
            for s in show:
                j = names.index(s); y = Ys[:, j]; r = [(X[:, i] * y).mean() for i in range(X.shape[1])]; b, *_ = np.linalg.lstsq(X, y, rcond=None); print(f"{s:16s}" + "".join(f"{v:15.2f}" for v in r) + f"{1 - ((y - X @ b) ** 2).mean():10.2f}")


if __name__ == "__main__": main()
