"""E4: is there a noise pattern that tiles share at zero shift? And how regular is the noise?"""

import os
import sys

import numpy as np
from PIL import Image

TILES = sys.argv[1]


def load(name: str) -> np.ndarray:
    return np.asarray(Image.open(os.path.join(TILES, f"tile_{name}.png"))).astype(float)


def band(a: np.ndarray, lo: float, hi: float) -> np.ndarray:
    f = np.fft.fftfreq(a.shape[0])
    r2 = f[:, None] ** 2 + f[None, :] ** 2
    kernel = np.exp(-2 * (np.pi * lo) ** 2 * r2) - np.exp(-2 * (np.pi * hi) ** 2 * r2)
    b = np.real(np.fft.ifft2(np.fft.fft2(a) * kernel))
    return (b - b.mean()) / b.std()


def zero_shift_table(names: list[str], lo: float, hi: float) -> None:
    maps = [band(load(n), lo, hi) for n in names]
    print(f"zero-shift correlation, band {lo}-{hi} px")
    print("      " + " ".join(f"{n:>5}" for n in names))
    for i, n in enumerate(names):
        print(f"{n:>5} " + " ".join(f"{(maps[i] * m).mean():5.2f}" for m in maps))


groups = {
    "D-D (dim net)": "005,016,035,040,041,045,050,051".split(","),
    "S-D (beaded tubes)": "001,028,033,046,047,048,056,014".split(","),
    "D-B (dim wormy)": "004,009,010,013,024,030,054,063".split(","),
    "S-B (smooth export)": "007,011,012,017,031,032,055,064".split(","),
    "D-C/D-E": "023,027,029,038,053,057,042,060".split(","),
    "S-C": "003,019,021,022,026,037,044,062".split(","),
    "D-A": "002,006,008,036,043,049,059,061".split(","),
    "S-A": "015,018,020,025,034,039,052,058".split(","),
}
for title, names in groups.items():
    print("==", title)
    zero_shift_table(names, 1.0, 3.0)
