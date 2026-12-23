"""How far the tissue of a picture lies from its larger vessels and branches.

The picture (greys matched on the tissue) is held at 0.8 of white and softened over 15 um; what is
brighter there than all but so many per cent of the tissue, in pieces of 0.25 mm and more, is a branch.
Of the tissue outside the dark centre: the quantiles of the distance to the nearest branch (um), and
the length of the thinned branches per mm2.

    python supply.py NAME=PICTURE ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize
from uneven import at_the_tissue, belt, grey, reference, PICTURES


def supply(raw, barred=None):
    p = np.minimum(at_the_tissue(raw, reference).astype(float), 204.0)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    ok = d > 8
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0:y1, x0:x1] = False
    soft = ndimage.gaussian_filter(p, 1.5)
    out = []
    for share in (0.14, 0.22):
        mask = (soft > np.quantile(soft[ok], 1 - share)) & (d > 4)
        sk = skeletonize(mask)
        lab, n = ndimage.label(sk, np.ones((3, 3)))
        size = np.bincount(lab.ravel()); size[0] = 0
        sk = size[lab] >= 25
        e = ndimage.distance_transform_edt(~sk)[ok] * 10.0
        out += [float(v) for v in np.quantile(e, (0.5, 0.75, 0.9, 0.97))] + [float(sk.sum() * 1.1 * 0.01 / (ok.sum() * 1e-4))]
    return out


NAMES = [f"{s} {q}" for s in ("14%", "22%") for q in ("q50", "q75", "q90", "q97", "mm/mm2")]
if __name__ == "__main__":
    print(f"{'':12s}" + "".join(f"{n:>11s}" for n in NAMES))
    rows = [(n, grey(str(p)), b) for n, (p, b) in PICTURES.items()] + [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    for n, raw, b in rows:
        print(f"{n:12s}" + "".join(f"{v:11.1f}" for v in supply(raw, b)))
