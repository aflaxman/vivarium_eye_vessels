"""The outline and the brightness of the larger vessels along their course.

    python walls.py [NAME=PICTURE ...]

Lines as in trees.py. At every place of a line the width at half of white across it, read from the
picture itself, and the mean brightness of the middle.

  width      median width (um)
  wide90     the 90th percentile of the width (um)
  ragged     spread of the width after what is slower than 60 um is taken off, over the mean width
  side       spread of one wall about the same smooth line (um)
  middle     mean brightness of the middle
  patchy     its spread along the lines after what is slower than 60 um is taken off
  slow       spread of the width of a line over 100 to 300 um over its mean
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import at_the_greys, grey  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402
from trees import graph_of, long, pieces  # noqa: E402


def measures(path: str, reference: np.ndarray, barred) -> dict[str, float]:
    picture = at_the_greys(grey(path), reference).astype(float) / 255.0
    broad = ndimage.gaussian_filter(picture, 2.0)
    vessel = broad > np.quantile(broad, 0.90)
    size = ndimage.label(vessel, structure=np.ones((3, 3)))[0]
    counts = np.bincount(size.ravel())
    vessel = vessel & (counts[size] >= 80)
    if barred is not None:
        x0, y0, x1, y1 = barred
        vessel[y0:y1, x0:x1] = False
    g = graph_of(skeletonize(vessel))
    widths, ragged, sides, middles, patchy, slow = [], [], [], [], [], []
    for p in pieces(g):
        if long(p) < 20:
            continue
        q = np.array(p, dtype=float)
        smooth = np.stack([ndimage.gaussian_filter1d(q[:, k], 2.5, mode="nearest") for k in (0, 1)], axis=1)
        t = np.gradient(smooth, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        nrow, ncol = t[:, 1], -t[:, 0]
        reach = np.arange(0.0, 9.01, 0.2)
        two = []
        for sign in (1, -1):
            profile = np.stack([
                ndimage.map_coordinates(picture, [smooth[:, 0] + sign * r * nrow, smooth[:, 1] + sign * r * ncol], order=1, mode="nearest")
                for r in reach
            ])
            below = profile < 0.5
            first = np.where(below.any(axis=0), below.argmax(axis=0), len(reach) - 1)
            two.append(reach[first])
        a, b = two[0][3:-3], two[1][3:-3]
        w = 10 * (a + b)
        middle = ndimage.map_coordinates(ndimage.uniform_filter(picture, 3), smooth.T, order=1, mode="nearest")[3:-3]
        s = 6.0
        fast = w - ndimage.gaussian_filter1d(w, s, mode="nearest")
        widths += list(w)
        ragged += list(fast / w.mean())
        for one in (a, b):
            sides += list(10 * (one - ndimage.gaussian_filter1d(one, s, mode="nearest")))
        middles += list(middle)
        patchy += list(middle - ndimage.gaussian_filter1d(middle, s, mode="nearest"))
        slow.append(ndimage.gaussian_filter1d(w, s, mode="nearest").std() / w.mean())
    return {
        "width": float(np.median(widths)), "wide90": float(np.quantile(widths, 0.9)), "ragged": float(np.std(ragged)),
        "side": float(np.std(sides)), "middle": float(np.mean(middles)), "patchy": float(np.std(patchy)),
        "slow": float(np.mean(slow)),
    }


def main() -> None:
    reference = grey(str(REAL / "terheyden.png"))
    table = {name: measures(str(path), reference, barred) for name, (path, barred) in PICTURES.items()}
    names = list(next(iter(table.values())))
    real = np.array([[table[p][n] for n in names] for p in PICTURES])
    mean, sd = real.mean(axis=0), real.std(axis=0, ddof=1)
    print(f"{'':16s}" + "".join(f"{n[:9]:>10s}" for n in names))
    for p in PICTURES:
        print(f"{p:16s}" + "".join(f"{table[p][n]:10.3f}" for n in names))
    print(f"{'real mean':16s}" + "".join(f"{v:10.3f}" for v in mean))
    print(f"{'real spread':16s}" + "".join(f"{v:10.3f}" for v in sd))
    for given in sys.argv[1:]:
        name, path = given.split("=", 1)
        one = measures(path, reference, None)
        print(f"{name:16s}" + "".join(f"{one[n]:10.3f}" for n in names))
        print(f"{'':16s}" + "".join(f"{(one[n] - m) / max(s, 1e-9):+10.1f}" for n, m, s in zip(names, mean, sd)))


if __name__ == "__main__":
    main()
