"""E5b: correlation tables between chosen superficial and deep tiles; best shift between two tiles."""

import os
import sys

import numpy as np
from PIL import Image

TILES = sys.argv[1]


def load(name: str) -> np.ndarray:
    return np.asarray(Image.open(os.path.join(TILES, f"tile_{name}.png"))).astype(float)


def blur(a: np.ndarray, sigma: float) -> np.ndarray:
    f = np.fft.fftfreq(a.shape[0])
    kernel = np.exp(-2 * (np.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * kernel))


def band(a: np.ndarray, sigma: float) -> np.ndarray:
    b = blur(a, sigma) - blur(a, 6 * sigma)
    return (b - b.mean()) / b.std()


def table(rows: list[str], cols: list[str], sigma: float) -> None:
    print(f"sigma {sigma}")
    print("      " + " ".join(f"{c:>6}" for c in cols))
    col_maps = [band(load(c), sigma) for c in cols]
    for r in rows:
        m = band(load(r), sigma)
        print(f"{r:>5} " + " ".join(f"{(m * cm).mean():6.2f}" for cm in col_maps))


def best_shift(a_name: str, b_name: str, sigma: float = 3.0) -> None:
    a, b = band(load(a_name), sigma), band(load(b_name), sigma)
    cross = np.real(np.fft.ifft2(np.fft.fft2(a) * np.conj(np.fft.fft2(b)))) / a.size
    idx = np.unravel_index(np.argmax(cross), cross.shape)
    dy = idx[0] if idx[0] < a.shape[0] / 2 else idx[0] - a.shape[0]
    dx = idx[1] if idx[1] < a.shape[1] / 2 else idx[1] - a.shape[1]
    print(f"{a_name} vs {b_name}: peak {cross.max():.2f} at dy={dy} dx={dx}; at zero shift {cross[0, 0]:.2f}")


if sys.argv[2] == "table":
    rows = sys.argv[3].split(",")
    cols = sys.argv[4].split(",")
    for s in [float(x) for x in sys.argv[5].split(",")]:
        table(rows, cols, s)
else:
    pairs = sys.argv[3].split(",")
    for p in pairs:
        a_name, b_name = p.split(":")
        best_shift(a_name, b_name)
