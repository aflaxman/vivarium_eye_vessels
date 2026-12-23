"""Wider vessels by their distance from the rim of the dark centre: mm of line per mm2 whose width in
the picture is 24, 30, 36 um and more, in rings about the rim; and the wide vessels by quarter.
    python wide_by_ring.py NAME=PICTURE ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize
from uneven import at_the_tissue, belt, grey, reference, PICTURES
from twigs import wide_mask, Z
RINGS = (0, 100, 200, 350, 600, 1000)


def rings(raw, barred=None):
    m = at_the_tissue(raw, reference).astype(float)
    big = np.clip(ndimage.zoom(m, Z, order=3, grid_mode=True, mode="nearest"), 0, 255)
    d = np.repeat(np.repeat(ndimage.distance_transform_edt(~belt.zone_of(raw)) * 10.0, Z, 0), Z, 1)
    ok = np.ones(d.shape, bool)
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0 * Z : y1 * Z, x0 * Z : x1 * Z] = False
    out = []
    for low in (24.0, 30.0, 36.0):
        line = skeletonize(wide_mask(big, low)) & ok
        for lo, hi in zip(RINGS, RINGS[1:]):
            r = ok & (d > lo) & (d <= hi)
            out.append((line & r).sum() * 2.5 * 1.08 / 1000 / max(r.sum() * 6.25e-6, 1e-9))
    return out


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    print(" " * 12 + "".join(f"   {low} um: " + "".join(f"{h:>6d}" for h in RINGS[1:]) for low in (24, 30, 36)))
    for n, p, b in rows:
        v = rings(p, b)
        print(f"{n:12s}" + "".join(" " * 10 + "".join(f"{x:6.2f}" for x in v[5 * k : 5 * k + 5]) for k in range(3)))
