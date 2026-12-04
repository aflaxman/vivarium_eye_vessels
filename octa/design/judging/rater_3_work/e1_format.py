"""E1: format of each tile, from pixel content only (size, grey levels, spectrum)."""

import json
import os
import sys

import numpy as np
from PIL import Image

TILES = sys.argv[1]


def radial_profile(power: np.ndarray, bins: int = 16) -> np.ndarray:
    n = power.shape[0]
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.fftfreq(n)[None, :]
    radius = np.sqrt(fx**2 + fy**2)
    edges = np.linspace(0, 0.5, bins + 1)
    out = np.zeros(bins)
    for i in range(bins):
        ring = (radius >= edges[i]) & (radius < edges[i + 1])
        out[i] = power[ring].mean()
    return out


def main() -> None:
    manifest = json.load(open(os.path.join(TILES, "manifest.json")))
    print(
        "tile slab  size  uniq  min max  mean   p50  p99  sat%  zero%  hf(>.25)  hf(>.375)  "
        "rowhf/colhf"
    )
    for entry in manifest:
        image = Image.open(os.path.join(TILES, entry["file"]))
        a = np.asarray(image).astype(float)
        if a.ndim == 3:
            a = a[..., 0]
        uniq = len(np.unique(a))
        window = np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])[None, :]
        spectrum = np.abs(np.fft.fft2((a - a.mean()) * window)) ** 2
        profile = radial_profile(spectrum)
        total = profile.sum()
        hf_quarter = profile[8:].sum() / total
        hf_high = profile[12:].sum() / total
        # energy of differences along x (within rows) and along y (between rows)
        dx = np.diff(a, axis=1)
        dy = np.diff(a, axis=0)
        ratio = (dy**2).mean() / (dx**2).mean()
        print(
            f"{entry['file'][5:8]} {entry['slab'][:3]} {a.shape[1]}x{a.shape[0]} {uniq:4d} "
            f"{int(a.min()):3d} {int(a.max()):3d} {a.mean():6.1f} {np.percentile(a, 50):5.0f} "
            f"{np.percentile(a, 99):4.0f} {100 * (a >= 255).mean():5.2f} {100 * (a <= 0).mean():6.2f} "
            f"{hf_quarter:8.5f} {hf_high:9.6f}   {ratio:6.3f}"
        )


if __name__ == "__main__":
    main()
