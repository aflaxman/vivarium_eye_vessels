"""row_power_fy.py NAME=PATTERN[:KEYS] ... : power at the bins 0, 1, 2, 3 along the scan line over that of the bins 6 to 16, by the frequency from line to line (bins of 1/300 per pixel). Median over the pictures of the ratio of sums."""
import glob, sys
import numpy as np
from PIL import Image
E = [1, 2, 3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 30, 40, 60, 90, 120, 150]


def of(path):
    a = np.asarray(Image.open(path).convert("L"), float); n = a.shape[0]; h = np.hanning(n)[:, None]; s = np.abs(np.fft.fft2((a - a.mean()) * h)) ** 2; f = s[:, : n // 2] + np.concatenate([s[:, :1], s[:, : n // 2 : -1]], 1); f = f[: n // 2 + 1]
    return np.array([[f[lo:hi, k].mean() / f[lo:hi, 6:17].mean() for lo, hi in zip(E[:-1], E[1:])] for k in range(4)])


if __name__ == "__main__":
    K = {}
    for arg in sys.argv[1:]:
        n, p = arg.split("=", 1); p, _, keys = p.partition(":"); fs = [p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p)); Q = np.array([of(f) for f in fs]); K[n] = np.exp(np.mean(np.log(np.maximum(Q, 1e-6)), 0))
    print("from line to line, bins " + " ".join(f"{a:>3d}-{b - 1:<3d}" for a, b in zip(E[:-1], E[1:])))
    for k in range(4):
        for n, v in K.items(): print(f"bin {k} {n:18s} " + " ".join(f"{x:7.2f}" for x in v[k]))
