"""How bright the inside of vessels is, by their width: greys matched on the tissue (0 to 255) along
the middle of vessels, read on the raw greys too (over the 99.5th percentile of the picture).
    python cores.py NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize
from uneven import at_the_tissue, belt, grey, reference, PICTURES
Z = 4
BINS = ((0, 18), (18, 24), (24, 32), (32, 42), (42, 55), (55, 90))


def cores(raw, barred=None):
    m = at_the_tissue(raw, reference).astype(float)
    big = np.clip(ndimage.zoom(m, Z, order=3, grid_mode=True, mode="nearest"), 0, 255)
    rawb = ndimage.zoom(raw.astype(float), Z, order=3, grid_mode=True, mode="nearest") / np.percentile(raw, 99.5)
    on = ndimage.gaussian_filter(big, 1.5) > 125
    if barred is not None:
        x0, y0, x1, y1 = barred; on[y0 * Z : y1 * Z, x0 * Z : x1 * Z] = False
    e = ndimage.distance_transform_edt(on)
    line = skeletonize(on)
    w = 2 * e * 10.0 / Z
    # the width of a stretch: the median over the line within 40 um
    width = ndimage.generic_filter  # not used
    ws = ndimage.gaussian_filter(np.where(line, w, 0.0), 8) / np.maximum(ndimage.gaussian_filter(line.astype(float), 8), 1e-9)
    core = ndimage.uniform_filter(big, 3)
    coreraw = ndimage.uniform_filter(rawb, 3)
    out = []
    for lo, hi in BINS:
        q = line & (ws >= lo) & (ws < hi)
        v = core[q]
        r = coreraw[q]
        out.append((q.sum() * 2.5 / 1000, v.mean() if q.any() else np.nan, v.std() if q.any() else np.nan, (v >= 250).mean() if q.any() else np.nan, r.mean() if q.any() else np.nan, r.std() if q.any() else np.nan))
    return out


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    res = {n: cores(p, b) for n, p, b in rows}
    for k, l in enumerate(("mm of line", "grey of the middle", "its spread", "share white", "raw over q99.5", "raw spread")):
        print(l.ljust(20) + "".join(f"{lo}-{hi}".rjust(9) for lo, hi in BINS))
        for n in res:
            print("  " + n.ljust(18) + "".join(f"{b[k]:9.2f}" for b in res[n]))
