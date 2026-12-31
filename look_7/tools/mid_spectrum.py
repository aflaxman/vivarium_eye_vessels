"""mid_spectrum.py NAME=DEEP_PATTERN[:KEYS] ... : the grain of the deep dark middle: a square of 48 pixels at the place deepest inside the middle (at least 28 pixels from its rim, else left out): mean and spread over the lines' grey, black share,
likeness of pixels at lags along x and y, and the power by direction and frequency (cycles a mm) over the whole. First family = real: medians and robust SD; others: median and distance in SDs."""
import glob, sys, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np, scipy.ndimage as nd
from multiprocessing import Pool
from PIL import Image
from shape import ridges, middle_of, lines_of
W = 48


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); got = middle_of(a); m = got[0] if isinstance(got, tuple) else got; d = nd.distance_transform_edt(m); i, j = np.unravel_index(np.argmax(d), d.shape)
    if d[i, j] < 28: return None
    b = a[i - W // 2 : i + W // 2, j - W // 2 : j + W // 2]
    if b.shape != (W, W): return None
    far = a[(nd.distance_transform_edt(~m) > 40)]; g = np.percentile(far, 90); r = {"mean/90th far": b.mean() / g, "spread/90th far": b.std() / g, "black": (b <= 2).mean(), "skew": ((b - b.mean()) ** 3).mean() / b.std() ** 3, "kurt": ((b - b.mean()) ** 4).mean() / b.std() ** 4}
    z = b - b.mean(); v = (z * z).mean()
    for k in (1, 2, 3, 4, 6): r[f"x{k}"] = (z[:, k:] * z[:, :-k]).mean() / v; r[f"y{k}"] = (z[k:] * z[:-k]).mean() / v
    r["d11"] = (z[1:, 1:] * z[:-1, :-1]).mean() / v; h = np.hanning(W); p = np.abs(np.fft.fft2(z * h[:, None] * h)) ** 2; fr = np.abs(np.fft.fftfreq(W, 0.01)); FY, FX = np.meshgrid(fr, fr, indexing="ij"); q = np.hypot(FX, FY); t = p.sum()
    for lo, hi in ((0, 4), (4, 10), (10, 16), (16, 24), (24, 34), (34, 50)): r[f"power {lo}-{hi}"] = p[(q >= lo) & (q < hi)].sum() / t
    s = (q > 8) & (q < 30); r["along x over along y"] = p[s & (FX > 2 * FY)].sum() / p[s & (FY > 2 * FX)].sum(); r["rows"] = p[(FX < 1.5) & (FY > 4)].sum() / t; return r


if __name__ == "__main__":
    K = {}
    with Pool(2) as pool:
        for arg in sys.argv[1:]:
            n, p = arg.split("=", 1); p, _, keys = p.partition(":"); K[n] = [r for r in pool.map(one, [p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p))) if r]
    first = list(K)[0]; print(f"{'':24s}{first:>8s}{'sd':>8s}" + "".join(f"{n:>16s}" for n in list(K)[1:])); print("squares", {n: len(v) for n, v in K.items()})
    for key in K[first][0]:
        x = np.array([q[key] for q in K[first]]); m = np.median(x); s = max((np.percentile(x, 75) - np.percentile(x, 25)) / 1.349, 1e-9)
        print(f"{key:24s}{m:8.3f}{s:8.3f}" + "".join(f"{np.median([q[key] for q in K[n]]):9.3f}{(np.median([q[key] for q in K[n]]) - m) / s:+6.1f} " for n in list(K)[1:]))
