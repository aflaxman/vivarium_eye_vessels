"""The grain inside the dark centre: level, spread and correlation along x and along y, as exported.

    python zone_rho.py NAME=PICTURE [...]
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import grey  # noqa: E402
from texture import PICTURES  # noqa: E402


def zone_of(raw: np.ndarray) -> np.ndarray:
    picture = raw.astype(float)
    soft = ndimage.gaussian_filter(picture, 6.0)
    h, w = raw.shape
    yy, xx = np.mgrid[:h, :w]
    near = np.hypot(yy - h / 2, xx - w / 2) < 45 if max(h, w) == 300 else np.ones((h, w), bool)
    i, j = np.unravel_index(np.where(near, soft, np.inf).argmin(), soft.shape)
    bright = ndimage.gaussian_filter(picture, 1.2)
    dark = bright < soft[i, j] + 0.35 * (np.median(soft) - soft[i, j])
    label, _ = ndimage.label(dark)
    inside = ndimage.binary_fill_holes(label == label[i, j])
    return ndimage.binary_erosion(inside, iterations=6)


def main() -> None:
    given = [("print " + n, str(p)) for n, (p, _) in PICTURES.items()]
    given += [tuple(g.split("=", 1)) for g in sys.argv[1:]]
    print(f"{'':18s}{'pixels':>7s}{'mean':>7s}{'sd':>7s}{'black':>7s}{'p95':>6s}   along x at 10 20 30 40 um      along y at 10 20 30 40 um")
    for name, path in given:
        raw = grey(path)
        z = zone_of(raw)
        v = raw.astype(float)
        m = v[z].mean()
        row = []
        for ax in (1, 0):
            for d in (1, 2, 3, 4):
                other = np.roll(z, -d, ax) & z
                a, b = v[other] - m, np.roll(v, -d, ax)[other] - m
                row.append((a * b).mean() / v[z].var())
        print(f"{name:18s}{z.sum():7d}{m:7.1f}{v[z].std():7.1f}{(raw[z] <= 2).mean():7.2f}{np.percentile(raw[z], 95):6.0f}   " + " ".join(f"{x:+5.2f}" for x in row[:4]) + "    " + " ".join(f"{x:+5.2f}" for x in row[4:]))


if __name__ == "__main__":
    main()
