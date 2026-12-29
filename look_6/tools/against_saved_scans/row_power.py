"""row_power.py NAME=PATTERN ... : power of whole pictures (300 x 300) against the frequency along the scan line, in bins of 1/300 per pixel, for the frequencies from line to line of .05 to .2 and of .2 to .5, over its mean from bin 8 to 20; and the same with the two axes exchanged. Median over the pictures. No window along the scan line but a mean removed (so bin 0 is the mean of a row)."""
import glob, sys
import numpy as np
from PIL import Image


def of(path):
    a = np.asarray(Image.open(path).convert("L"), float); n = a.shape[0]; r = []
    for q in (a, a.T):
        h = np.hanning(n)[:, None]; s = np.abs(np.fft.fft2((q - q.mean()) * h)) ** 2; fy = np.abs(np.fft.fftfreq(n)); f = s[:, : n // 2] + np.concatenate([s[:, :1], s[:, : n // 2 : -1]], 1)
        for lo, hi in ((0.05, 0.2), (0.2, 0.5)): p = f[(fy >= lo) & (fy < hi)].mean(0); r.append(p / p[8:20].mean())
    return np.array(r)


if __name__ == "__main__":
    K = {}
    for arg in sys.argv[1:]:
        n, p = arg.split("=", 1); p, _, keys = p.partition(":"); K[n] = np.median([of(f) for f in ([p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p)))], 0)
    for row, name in enumerate(("rows, .05-.2", "rows, .2-.5", "columns, .05-.2", "columns, .2-.5")):
        print(name); print("   bin      " + " ".join(f"{k:5d}" for k in range(0, 13)))
        for n, v in K.items(): print(f"   {n:9s}" + " ".join(f"{x:5.2f}" for x in v[row][:13]))
