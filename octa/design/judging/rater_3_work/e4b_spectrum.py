"""E4b: one-dimensional spectra along x and along y, per family: where does the energy stop, are there peaks?"""

import os
import sys

import numpy as np
from PIL import Image

TILES = sys.argv[1]


def load(name: str) -> np.ndarray:
    return np.asarray(Image.open(os.path.join(TILES, f"tile_{name}.png"))).astype(float)


def spectra(a: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a = a - a.mean()
    window = np.hanning(a.shape[0])
    along_x = (np.abs(np.fft.rfft(a * window[None, :], axis=1)) ** 2).mean(axis=0)
    along_y = (np.abs(np.fft.rfft(a * window[:, None], axis=0)) ** 2).mean(axis=1)
    return along_x, along_y


groups = {
    "S-A export grainy": "015,018,020,025,034,039,052,058",
    "D-A export grainy": "002,006,008,036,043,049,059,061",
    "S-B export smooth": "007,011,012,017,031,032,055,064",
    "D-B export smooth": "004,009,010,013,024,030,054,063",
    "S-C tubes+foam": "003,019,021,022,026,037,044,062",
    "D-C/E glow net": "023,027,029,038,053,057,042,060",
    "S-D beaded tubes": "001,028,033,046,047,048,056,014",
    "D-D dim net": "005,016,035,040,041,045,050,051",
}
edges = [0, 8, 16, 32, 48, 64, 96, 128, 160, 200, 240, 280, 305]
print("log10 of mean power in bands of spatial frequency (cycles per 608 px); x then y")
print("family               dir " + " ".join(f"{edges[i]:>3}-{edges[i + 1]:<3}" for i in range(len(edges) - 1)))
for title, names in groups.items():
    sx, sy = [], []
    for n in names.split(","):
        x, y = spectra(load(n))
        sx.append(x)
        sy.append(y)
    sx, sy = np.mean(sx, axis=0), np.mean(sy, axis=0)
    for label, s in (("x", sx), ("y", sy)):
        row = [np.log10(s[edges[i] : edges[i + 1]].mean()) for i in range(len(edges) - 1)]
        print(f"{title:20s} {label}   " + " ".join(f"{v:7.2f}" for v in row))
    # peaks: frequency bins whose power exceeds 3x the median of the surrounding 21 bins
    for label, s in (("x", sx), ("y", sy)):
        peaks = []
        for k in range(12, len(s) - 12):
            around = np.concatenate([s[k - 10 : k - 2], s[k + 3 : k + 11]])
            if s[k] > 3 * np.median(around):
                peaks.append((k, s[k] / np.median(around)))
        if peaks:
            print(f"   peaks along {label}: " + ", ".join(f"{k}({r:.1f}x)" for k, r in peaks[:12]))
