"""How far the small patches of a picture lie from those of the real prints: sliced Wasserstein.

    python swd.py NAME=PICTURE [...]

Every picture at one distribution of greys. At four sizes (10, 14, 20, 28 um a pixel: the picture
smoothed and resampled) patches of 7 x 7 pixels are taken where no dark middle is, each turned and
mirrored at random as the squares of the test are; mean and spread of a patch are kept as they are.
For 256 random directions the sorted projections of 6,000 patches are held against those of the
prints; the number is the mean distance, times 1000. "floor": each print against the other four.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from greys2 import at_the_tissue, outside  # noqa: E402
from make_tiles import grey  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402

ZOOMS = (1.0, 1.4, 2.0, 2.8)
SIDE, MANY, WAYS = 7, 6000, 256


def usable(picture: np.ndarray, barred) -> np.ndarray:
    out = ~outside(picture)
    if barred is not None:
        x0, y0, x1, y1 = barred
        out[y0:y1, x0:x1] = True
    return ~out


def patches(path: str | np.ndarray, reference: np.ndarray, barred, rng: np.random.Generator, vessels: bool = True) -> list[np.ndarray]:
    raw = grey(path) if isinstance(path, str) else path
    picture = at_the_tissue(raw, reference).astype(float) / 255.0
    look = usable(raw, barred)
    result = []
    for z in ZOOMS:
        soft = picture if z == 1.0 else ndimage.gaussian_filter(picture, 0.45 * np.sqrt(z**2 - 1.0))
        half = z * (SIDE - 1) / 2 * 1.42
        ok = ndimage.minimum_filter(look, size=int(2 * np.ceil(half) + 1))
        b = int(np.ceil(half)) + 1
        ok[:b], ok[-b:], ok[:, :b], ok[:, -b:] = False, False, False, False
        rows, cols = np.nonzero(ok)
        take = rng.integers(len(rows), size=MANY)
        r, c = rows[take] + rng.random(MANY) - 0.5, cols[take] + rng.random(MANY) - 0.5
        turn = rng.random(MANY) * 2 * np.pi
        flip = rng.integers(2, size=MANY) * 2 - 1
        g = (np.arange(SIDE) - (SIDE - 1) / 2) * z
        gy, gx = np.meshgrid(g, g, indexing="ij")
        gy, gx = gy.ravel()[None], gx.ravel()[None] * flip[:, None]
        rr = r[:, None] + np.cos(turn)[:, None] * gy + np.sin(turn)[:, None] * gx
        cc = c[:, None] - np.sin(turn)[:, None] * gy + np.cos(turn)[:, None] * gx
        result.append(ndimage.map_coordinates(soft, [rr, cc], order=1))
    return result


def distance(a: np.ndarray, b: np.ndarray, ways: np.ndarray) -> float:
    pa, pb = np.sort(a @ ways, axis=0), np.sort(b @ ways, axis=0)
    if len(pa) != len(pb):
        q = (np.arange(len(pa)) + 0.5) / len(pa)
        k = np.clip((q * len(pb)).astype(int), 0, len(pb) - 1)
        pb = pb[k]
    return 1000.0 * float(np.abs(pa - pb).mean())


def directions(rng: np.random.Generator) -> np.ndarray:
    w = rng.standard_normal((SIDE * SIDE, WAYS))
    return w / np.linalg.norm(w, axis=0)


class Prints:
    def __init__(self) -> None:
        self.reference = grey(str(REAL / "terheyden.png"))
        self.rng = np.random.default_rng(11)
        self.ways = directions(np.random.default_rng(12))
        self.of = {n: patches(str(p), self.reference, b, self.rng) for n, (p, b) in PICTURES.items()}
        self.all = [np.concatenate([self.of[n][z] for n in self.of]) for z in range(len(ZOOMS))]

    def floor(self) -> np.ndarray:
        out = []
        for n in self.of:
            rest = [np.concatenate([self.of[m][z] for m in self.of if m != n]) for z in range(len(ZOOMS))]
            out.append([distance(self.of[n][z], rest[z], self.ways) for z in range(len(ZOOMS))])
        return np.array(out)

    def of_picture(self, path: str | np.ndarray) -> np.ndarray:
        one = patches(path, self.reference, None, np.random.default_rng(21))
        return np.array([distance(one[z], self.all[z], self.ways) for z in range(len(ZOOMS))])


def main() -> None:
    prints = Prints()
    floor = prints.floor()
    print(f"{'':22s}" + "".join(f"{10 * z:7.0f}um" for z in ZOOMS))
    for n, row in zip(prints.of, floor):
        print(f"{'print ' + n:22s}" + "".join(f"{v:9.2f}" for v in row))
    for given in sys.argv[1:]:
        name, path = given.split("=", 1)
        print(f"{name:22s}" + "".join(f"{v:9.2f}" for v in prints.of_picture(path)))


if __name__ == "__main__":
    main()
