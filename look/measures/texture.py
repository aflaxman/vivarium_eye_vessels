"""What readers say of the ground, as numbers, by one code for real prints and simulated pictures.

    python texture.py [NAME=PICTURE ...]

Every picture is brought to one distribution of greys. Wide vessels (the brightest
tenth of a picture smoothed over 20 um, in pieces of 80 pixels and more) and the dark middle are left out. Of the ground:

  order40, order70, order120   the coherence of the direction of the lines within a Gaussian of 40, 70
                               and 120 um (0: none, 1: all lines run one way)
  across30, across70, across140  mean of coherence x cos 2(angle between line and the way to the
                               nearest wide vessel) at 20 to 50, 50 to 100 and 100 to 200 um from it:
                               above 0 lines run across, below 0 along the vessel
  along30 ... along120         correlation of the greys along a line at that distance
  perp20 ... perp70            across it: the gap beside a line, and the next line
  blob                         at the crests, the lesser curvature over the greater one (0: a ridge,
                               1: a dot)
  knots                        crest points where three lines meet, per mm of crest
  uneven50, uneven100          spread of the mean grey within 50 and 100 um over its mean
  skew                         skewness of the ground's greys after a band of 15 to 60 um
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

REAL = HERE.parent / "controls_19"
PRINTS = HERE.parent / "look10_reader_kit" / "real"
PICTURES = {
    "sacconi": (PRINTS / "real_1.png", None),
    "singer": (PRINTS / "real_2.png", (0, 0, 32, 32)),
    "terheyden": (REAL / "terheyden.png", None),
    "zheng": (REAL / "zheng.png", None),
    "kawai": (REAL / "kawai_234um_scale.png", (0, 0, 25, 37)),
}


def blurred(field: np.ndarray, weight: np.ndarray, sigma: float) -> np.ndarray:
    return ndimage.gaussian_filter(field * weight, sigma) / np.maximum(
        ndimage.gaussian_filter(weight, sigma), 1e-3
    )


def measures(path: str, reference: np.ndarray, barred: tuple[int, int, int, int] | None) -> dict[str, float]:
    picture = at_the_greys(grey(path), reference).astype(float) / 255.0
    high, wide = picture.shape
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
    out = vessel | zone
    if barred is not None:
        x0, y0, x1, y1 = barred
        out[y0:y1, x0:x1] = True
    ground = (~out).astype(float)
    inner = np.zeros_like(out)
    inner[6:-6, 6:-6] = True
    look = inner & (ndimage.binary_erosion(~out, iterations=1))
    soft = ndimage.gaussian_filter(picture, 1.0)
    gy, gx = np.gradient(soft)
    result: dict[str, float] = {}
    keep = None
    for um in (40, 70, 120):
        s = um / 10.0
        xx, yy, xy = (blurred(f, ground, s) for f in (gx * gx, gy * gy, gx * gy))
        order = np.hypot(xx - yy, 2 * xy) / (xx + yy + 1e-9)
        result[f"order{um}"] = float(order[look].mean())
        if um == 40:
            # the direction of the lines: square to the greatest gradient
            theta = 0.5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2
            keep = order
    away = ndimage.distance_transform_edt(~vessel)
    ny, nx = np.gradient(ndimage.gaussian_filter(away, 1.0))
    normal = np.arctan2(ny, nx)
    for name, low, top in (("across30", 2, 5), ("across70", 5, 10), ("across140", 10, 20)):
        ring = look & (away >= low) & (away < top)
        result[name] = float((keep * np.cos(2 * (theta - normal)))[ring].mean())
    rows, cols = np.nonzero(look)
    here = picture[rows, cols]
    ux, uy = np.cos(theta[rows, cols]), np.sin(theta[rows, cols])
    free = ground

    def pairs(far: float, vx: np.ndarray, vy: np.ndarray) -> float:
        there = np.array([rows + far * vy, cols + far * vx])
        ok = ndimage.map_coordinates(free, there, order=1, cval=0.0) > 0.99
        value = ndimage.map_coordinates(picture, there, order=1)
        return float(np.corrcoef(here[ok], value[ok])[0, 1])

    for um in (30, 50, 80, 120):
        result[f"along{um}"] = pairs(um / 10.0, ux, uy)
    for um in (20, 35, 55, 70):
        result[f"perp{um}"] = pairs(um / 10.0, -uy, ux)
    band = ndimage.gaussian_filter(picture, 0.8) - ndimage.gaussian_filter(picture, 2.6)
    hyy, hxx = ndimage.gaussian_filter(picture, 1.2, order=(2, 0)), ndimage.gaussian_filter(picture, 1.2, order=(0, 2))
    hxy = ndimage.gaussian_filter(picture, 1.2, order=(1, 1))
    root = np.sqrt((hxx - hyy) ** 2 / 4 + hxy**2)
    strong, weak = (hxx + hyy) / 2 - root, (hxx + hyy) / 2 + root
    crest = look & (strong < np.quantile(strong[look], 0.2))
    result["blob"] = float(np.clip(weak[crest] / strong[crest], -1, 1).mean())
    lines = skeletonize((band > 0.25 * band[look].std()) & (strong < 0)) & look
    near = ndimage.convolve(lines.astype(int), np.ones((3, 3), dtype=int), mode="constant") - 1
    result["knots"] = float((lines & (near >= 3)).sum() / (0.01 * lines.sum()))
    for um in (50, 100):
        mean = blurred(picture, ground, um / 10.0)
        result[f"uneven{um}"] = float(mean[look].std() / mean[look].mean())
    values = band[look]
    result["skew"] = float((((values - values.mean()) / values.std()) ** 3).mean())
    return result


def main() -> None:
    reference = grey(str(REAL / "terheyden.png"))
    table = {name: measures(str(path), reference, barred) for name, (path, barred) in PICTURES.items()}
    names = list(next(iter(table.values())))
    real = np.array([[table[p][n] for n in names] for p in PICTURES])
    mean, sd = real.mean(axis=0), real.std(axis=0, ddof=1)
    print(f"{'':24s}" + "".join(f"{n[:9]:>10s}" for n in names))
    for p in PICTURES:
        print(f"{p:24s}" + "".join(f"{table[p][n]:10.3f}" for n in names))
    print(f"{'real mean':24s}" + "".join(f"{v:10.3f}" for v in mean))
    print(f"{'real spread':24s}" + "".join(f"{v:10.3f}" for v in sd))
    for given in sys.argv[1:]:
        name, path = given.split("=", 1)
        one = measures(path, reference, None)
        print(f"{name:24s}" + "".join(f"{one[n]:10.3f}" for n in names))
        print(f"{'':24s}" + "".join(f"{(one[n] - m) / max(s, 1e-9):+10.1f}" for n, m, s in zip(names, mean, sd)))


if __name__ == "__main__":
    main()
