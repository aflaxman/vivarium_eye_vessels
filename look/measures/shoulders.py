"""The mean profile across the wall of vessels, by their width: greys matched on the tissue, from 25 um
inside the wall (half way between the middle of the vessel and black) to 120 um beyond it. Distances
from the wall of the thresholded, smoothed vessel; other vessels as wide are left out of the outside.
    python shoulders.py NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize, remove_small_objects
from uneven import at_the_tissue, belt, grey, reference, PICTURES
Z = 4
AT = (-20, -15, -10, -5, 0, 5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 130)


def shoulders(raw, barred=None, low=30.0, high=90.0, near=60):
    m = at_the_tissue(raw, reference).astype(float)
    big = np.clip(ndimage.zoom(m, Z, order=3, grid_mode=True, mode="nearest"), 0, 255)
    # vessels: half height of a mildly smoothed picture, opened by a disc so that only wide ones stay
    soft = ndimage.gaussian_filter(big, 0.6 * Z)
    on = soft > 125
    r = low / 2 / (10.0 / Z)
    inside = ndimage.distance_transform_edt(on)
    core = inside >= r * 0.80
    wide = (ndimage.distance_transform_edt(~core) <= r * 0.80 + 0.3) & on
    wide = remove_small_objects(wide, int(400 * 30 / (10.0 / Z) ** 2))
    d = ndimage.distance_transform_edt(~belt.zone_of(raw))
    ok = np.repeat(np.repeat(d > 20, Z, 0), Z, 1)
    e = 5 * Z
    ok[:e] = ok[-e:] = False; ok[:, :e] = ok[:, -e:] = False
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0 * Z : y1 * Z, x0 * Z : x1 * Z] = False
    out = ndimage.distance_transform_edt(~wide) * 10.0 / Z
    inn = ndimage.distance_transform_edt(wide) * 10.0 / Z
    signed = np.where(wide, -inn, out)
    v = []
    for a in AT:
        q = ok & (np.abs(signed - a) <= (2.5 if a < 40 else 5.0))
        v.append(big[q].mean() if q.sum() > 50 else np.nan)
    line = skeletonize(wide) & ok
    return v, line.sum() * 2.5 / 1000


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    for low in (24.0, 36.0):
        print(f"vessels of {low:.0f} um and more: grey by the distance from the wall, um; mm of such vessels")
        print(" " * 14 + "".join(f"{a:6d}" for a in AT) + "     mm")
        for n, p, b in rows:
            v, mm = shoulders(p, b, low)
            print(f"{n:14s}" + "".join(f"{x:6.0f}" for x in v) + f"{mm:7.1f}")
