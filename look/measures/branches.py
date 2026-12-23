"""How far bright lines run on from the larger vessels, and how the fine lines differ among themselves.

    python branches.py [NAME=PICTURE ...]

Every picture is brought to one distribution of greys. The larger vessels are those of texture.py.
At a level of brightness the picture is cut; what hangs together with a larger vessel is kept and
thinned. Of it:

  hang60_a, hang60_b, hang60_c   mm of line per mm2 at 20 to 50, 50 to 100 and 100 to 200 um from the
                                 nearest larger vessel, cut at 0.60 of white; hang75_a ... at 0.75
  all60, all75                   mm of line per mm2 of the whole ground at these cuts, hanging or not
  crest_mean, crest_spread       brightness along the thinned lines of the ground, and its spread
  slow60, slow120                spread of that brightness after a mean along the ground's lines over
                                 60 and 120 um (Gaussian, lines alone): whole lines that are brighter
  wide_mean, wide_spread         width at half height of the lines of the ground (um) and its spread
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


def measures(path: str, reference: np.ndarray, barred) -> dict[str, float]:
    picture = at_the_greys(grey(path), reference).astype(float) / 255.0
    broad = ndimage.gaussian_filter(picture, 2.0)
    vessel = broad > np.quantile(broad, 0.90)
    size = ndimage.label(vessel)[0]
    counts = np.bincount(size.ravel())
    vessel = vessel & (counts[size] >= 80)
    vessel = ndimage.binary_dilation(vessel, iterations=1)
    dark = ndimage.gaussian_filter(picture, 5.0) < 0.085
    label, many = ndimage.label(dark)
    zone = np.zeros_like(dark)
    if many:
        area = np.bincount(label.ravel())
        area[0] = 0
        if area.max() > 350:
            zone = ndimage.binary_dilation(label == area.argmax(), iterations=14)
    barrier = np.zeros_like(vessel)
    if barred is not None:
        x0, y0, x1, y1 = barred
        barrier[y0:y1, x0:x1] = True
        vessel[y0:y1, x0:x1] = False
    look = ~(vessel | zone | barrier)
    look[:5], look[-5:], look[:, :5], look[:, -5:] = False, False, False, False
    away = ndimage.distance_transform_edt(~vessel)
    soft = ndimage.gaussian_filter(picture, 0.7)
    result: dict[str, float] = {}
    for level in (60, 75):
        cut = (soft >= level / 100.0) & ~barrier
        piece = ndimage.label(cut | vessel, structure=np.ones((3, 3)))[0]
        joined = np.isin(piece, np.unique(piece[vessel])) & (cut | vessel)
        for name, what in (("hang", joined), ("all", cut)):
            thin = skeletonize(what) & look
            if name == "all":
                result[f"all{level}"] = float(thin.sum() * 0.011 / (look.sum() * 1e-4))
                continue
            for band, low, top in (("a", 2, 5), ("b", 5, 10), ("c", 10, 20)):
                ring = look & (away >= low) & (away < top)
                result[f"hang{level}_{band}"] = float((thin & ring).sum() * 0.011 / (ring.sum() * 1e-4))
    band = ndimage.gaussian_filter(picture, 0.8) - ndimage.gaussian_filter(picture, 2.6)
    hyy, hxx = ndimage.gaussian_filter(picture, 1.2, order=(2, 0)), ndimage.gaussian_filter(picture, 1.2, order=(0, 2))
    hxy = ndimage.gaussian_filter(picture, 1.2, order=(1, 1))
    root = np.sqrt((hxx - hyy) ** 2 / 4 + hxy**2)
    strong = (hxx + hyy) / 2 - root
    lines = skeletonize((band > 0.25 * band[look].std()) & (strong < 0)) & look
    bright = picture[lines]
    result["crest_mean"], result["crest_spread"] = float(bright.mean()), float(bright.std())
    weight = lines.astype(float)
    for um in (60, 120):
        mean = ndimage.gaussian_filter(picture * weight, um / 20.0) / np.maximum(ndimage.gaussian_filter(weight, um / 20.0), 1e-6)
        result[f"slow{um}"] = float(mean[lines].std())
    # width at half height across the line, from the picture itself
    theta = 0.5 * np.arctan2(2 * hxy, hxx - hyy)
    rows, cols = np.nonzero(lines)
    t = theta[rows, cols]
    # the direction across is that of the stronger curvature
    a = hxx[rows, cols] * np.cos(t) ** 2 + 2 * hxy[rows, cols] * np.sin(t) * np.cos(t) + hyy[rows, cols] * np.sin(t) ** 2
    b = hxx[rows, cols] + hyy[rows, cols] - a
    t = np.where(a < b, t, t + np.pi / 2)
    steps = np.arange(-4, 4.01, 0.25)
    profile = np.stack([
        ndimage.map_coordinates(picture, [rows + s * np.sin(t), cols + s * np.cos(t)], order=1, mode="nearest")
        for s in steps
    ])
    middle = len(steps) // 2
    peak = profile[middle - 3 : middle + 4].max(axis=0)
    width = np.zeros(len(rows))
    for side in (1, -1):
        lowest = peak.copy()
        reached = np.zeros(len(rows), dtype=bool)
        for k in range(1, middle + 1):
            value = profile[middle + side * k]
            now = ~reached & (value < 0.5 * peak)
            width[now] += k * 0.25
            reached |= now
        width[~reached] += 4.0
    ok = peak > 0.25
    result["wide_mean"], result["wide_spread"] = float(10 * width[ok].mean()), float(10 * width[ok].std())
    return result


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
