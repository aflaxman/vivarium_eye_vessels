"""E5c: peak cross-correlation (over all shifts) between tiles, at a chosen scale."""

import os
import sys

import numpy as np
from PIL import Image

TILES = sys.argv[1]
NAMES = sys.argv[2].split(",")
SIGMA = float(sys.argv[3])
THRESHOLD = float(sys.argv[4])


def load(name: str) -> np.ndarray:
    return np.asarray(Image.open(os.path.join(TILES, f"tile_{name}.png"))).astype(float)


def band_fft(a: np.ndarray, sigma: float) -> np.ndarray:
    f = np.fft.fftfreq(a.shape[0])
    r2 = f[:, None] ** 2 + f[None, :] ** 2
    kernel = np.exp(-2 * (np.pi * sigma) ** 2 * r2) - np.exp(-2 * (np.pi * 6 * sigma) ** 2 * r2)
    spectrum = np.fft.fft2(a) * kernel
    b = np.real(np.fft.ifft2(spectrum))
    return np.fft.fft2((b - b.mean()) / b.std())


ffts = {n: band_fft(load(n), SIGMA) for n in NAMES}
size = 608 * 608
print(f"sigma {SIGMA}: pairs whose peak correlation over shifts is above {THRESHOLD}")
for i, a in enumerate(NAMES):
    for b in NAMES[i + 1 :]:
        cross = np.real(np.fft.ifft2(ffts[a] * np.conj(ffts[b]))) / size
        peak = cross.max()
        if peak > THRESHOLD:
            idx = np.unravel_index(np.argmax(cross), cross.shape)
            dy = idx[0] if idx[0] < 304 else idx[0] - 608
            dx = idx[1] if idx[1] < 304 else idx[1] - 608
            print(f"  {a} {b}: {peak:.2f} at dy={dy} dx={dx} (zero shift {cross[0, 0]:.2f})")
