"""wide_grain.py NAME=PATTERN[:KEYS] ... : the grain on the wide vessels of superficial pictures (300 x 300). Their cores are the pixels at least 1.5 pixels inside the places where the picture, smoothed by 1.5 pixels, lies above .62 of its 98th hundredth. Read are the median grey of the cores over that hundredth, the spread of the grey about a mean smoothed by 2 pixels within the cores over the median (in all, and its likeness one and two pixels on along the row and the column), the share of core pixels at 255, and the spread at longer range (mean smoothed by 2 pixels about that smoothed by 8)."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def of(path):
    a = np.asarray(Image.open(path).convert("L"), float); top = np.percentile(nd.gaussian_filter(a, 1.5), 98); wide = nd.gaussian_filter(a, 1.5) > 0.62 * top; core = nd.distance_transform_edt(wide) > 1.9
    def mean(s): w = nd.gaussian_filter(core.astype(float), s); return nd.gaussian_filter(np.where(core, a, 0), s) / np.maximum(w, 1e-9)
    m = np.median(a[core]); x = (a - mean(2.0)) / m; long = (mean(2.0) - mean(8.0)) / m; r = {"core pixels": core.sum(), "grey of cores": m, "over 98th": m / top, "spread": x[core].std(), "p1": np.percentile(x[core], 1), "p99": np.percentile(x[core], 99), "at 255": (a[core] >= 254.5).mean(), "long spread": long[core].std()}
    for n, (dy, dx) in (("x1", (0, 1)), ("y1", (1, 0))): p, q, w = x[: 300 - dy, : 300 - dx], x[dy:, dx:], core[: 300 - dy, : 300 - dx] & core[dy:, dx:]; r["like " + n] = np.corrcoef(p[w], q[w])[0, 1]
    return r


if __name__ == "__main__":
    K = {}
    for arg in sys.argv[1:]:
        n, p = arg.split("=", 1); p, _, keys = p.partition(":"); K[n] = [of(f) for f in ([p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p)))]
    print(f"{'':16s}" + "".join(f"{n:>26s}" for n in K))
    for key in next(iter(K.values()))[0]: print(f"{key:16s}" + "".join("{:9.3f}{:8.3f}{:9.3f}".format(*np.nanpercentile([q[key] for q in v], [10, 50, 90])) for v in K.values()))
