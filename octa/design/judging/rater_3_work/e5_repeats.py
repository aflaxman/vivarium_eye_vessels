"""E5: which tiles show the same eye? Correlation of blurred tiles, all pairs."""

import json
import os
import sys

import numpy as np
from PIL import Image

TILES = sys.argv[1]
SIGMA = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
THRESHOLD = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3


def blur(a: np.ndarray, sigma: float) -> np.ndarray:
    n = a.shape[0]
    f = np.fft.fftfreq(n)
    kernel = np.exp(-2 * (np.pi * sigma) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * kernel))


def main() -> None:
    manifest = json.load(open(os.path.join(TILES, "manifest.json")))
    names, slabs, maps = [], [], []
    for entry in manifest:
        a = np.asarray(Image.open(os.path.join(TILES, entry["file"]))).astype(float)
        b = blur(a, SIGMA)
        # remove the slow background so that only vessels at the blur scale count
        b = b - blur(a, 6 * SIGMA)
        b = (b - b.mean()) / b.std()
        names.append(entry["file"][5:8])
        slabs.append(entry["slab"][:3])
        maps.append(b)
    n = len(maps)
    corr = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            corr[i, j] = corr[j, i] = float((maps[i] * maps[j]).mean())
    print(f"sigma {SIGMA}: pairs with correlation above {THRESHOLD}")
    seen = set()
    for i in range(n):
        partners = [(corr[i, j], j) for j in range(n) if j != i and corr[i, j] > THRESHOLD]
        if partners:
            partners.sort(reverse=True)
            text = ", ".join(f"{names[j]}{slabs[j][0]}:{c:.2f}" for c, j in partners)
            print(f"  {names[i]}{slabs[i][0]} -> {text}")
            seen.add(i)
    print("tiles without a partner:", " ".join(names[i] for i in range(n) if i not in seen))
    # most negative (shadow of superficial vessels in a deep slab)
    print("most negative pairs:")
    flat = [(corr[i, j], i, j) for i in range(n) for j in range(i + 1, n)]
    flat.sort()
    for c, i, j in flat[:12]:
        print(f"  {names[i]}{slabs[i][0]} {names[j]}{slabs[j][0]} {c:.2f}")


if __name__ == "__main__":
    main()
