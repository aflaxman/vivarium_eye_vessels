"""power2d.py SAVED=PATTERN NAME=PATTERN ... : the mean power spectrum in two dimensions of the outer field (four corners of 1 mm, a Hann window), as the ratio mine / saved on a grid of frequencies along x (fast axis) and y (cycles per pixel), in spreads as well."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
AGAIN = ("good062", "good074", "good077", "good053", "good068"); N = 100
E = np.array([0.0, 0.03, 0.07, 0.12, 0.17, 0.22, 0.27, 0.32, 0.37, 0.42, 0.501])


def read(f):
    a = np.asarray(Image.open(f).convert("L"), float); w = np.hanning(N + 2)[1:-1]; W = w[:, None] * w[None]; P = 0
    for y, x in ((0, 200), (200, 0), (200, 200)):
        c = a[y:y + N, x:x + N]; c = (c - (c * W).sum() / W.sum()) * W; P = P + np.abs(np.fft.fft2(c)) ** 2 / (W ** 2).sum()
    P /= 3; fy, fx = np.meshgrid(abs(np.fft.fftfreq(N)), abs(np.fft.fftfreq(N)), indexing="ij"); i, j = np.digitize(fy, E) - 1, np.digitize(fx, E) - 1; k = len(E) - 1; s = np.bincount((i * k + j).ravel(), P.ravel(), minlength=k * k) / np.maximum(np.bincount((i * k + j).ravel(), minlength=k * k), 1); return np.log(s.reshape(k, k) + 1e-6)


if __name__ == "__main__":
    sets = {a.split("=")[0]: [f for f in sorted(glob.glob(a.split("=")[1])) if not any(k in f for k in AGAIN)] for a in sys.argv[1:]}
    with Pool(4, initializer=os.setsid) as pool: got = {n: np.array(pool.map(read, f, chunksize=2)) for n, f in sets.items()}
    first = next(iter(got)); m, s = got[first].mean(0), got[first].std(0, ddof=1); mid = (E[:-1] + E[1:]) / 2; np.set_printoptions(linewidth=170, precision=2, suppress=True)
    for n in list(got)[1:]:
        r = got[n].mean(0) - m; print(f"\n{n}: ratio of power, rows fy {np.round(mid, 2)} (down), columns fx the same"); print(np.exp(r)); print("in spreads"); print(np.round(r / s, 1))
