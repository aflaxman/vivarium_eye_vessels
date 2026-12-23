"""How unbroken the vessels are that stand out of the net: the crests of the picture smoothed over
12 um, joined over gaps of 20 um; of the brightest 6 mm and 9 mm a mm2 of them (outside the dark
centre and 0.1 mm about it): connected pieces a mm2, their free ends a mm2, the length in pieces of
0.3, 0.6 and 1.2 mm and more (share), forks a mm, the median length from fork or end to the next.
    python unbroken.py NAME=PICTURE ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize, remove_small_objects
from uneven import at_the_tissue, belt, grey, reference, PICTURES
Z = 3
UM = 10.0 / Z
EIGHT = np.ones((3, 3))


def unbroken(raw, barred=None, targets=(6.0, 9.0)):
    p = at_the_tissue(raw, reference).astype(float) / 255.0
    n = p.shape[0]
    big = np.clip(ndimage.zoom(p, Z, order=3, grid_mode=True, mode="nearest"), 0, 1)
    s = ndimage.gaussian_filter(big, 1.2 * Z)
    d = np.repeat(np.repeat(ndimage.distance_transform_edt(~belt.zone_of(raw)), Z, 0), Z, 1)
    ok = d > 10
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0 * Z : y1 * Z, x0 * Z : x1 * Z] = False
    mm2 = ok.sum() * (UM / 1000) ** 2
    out = []
    for target in targets:
        lo, hi = 0.15, 0.95
        for _ in range(12):
            t = 0.5 * (lo + hi)
            on = (s > t) & ok
            on = ndimage.binary_closing(on, structure=ndimage.generate_binary_structure(2, 1), iterations=Z) & ok
            on = remove_small_objects(on, int(60 * 15 / UM**2))
            line = skeletonize(on)
            length = line.sum() * UM * 1.12 / 1000 / mm2
            if length > target: lo = t
            else: hi = t
        lab, k = ndimage.label(line, EIGHT)
        if k == 0:
            out += [np.nan] * 8; continue
        count = ndimage.convolve(line.astype(int), np.ones((3, 3), int), mode="constant") * line - line
        size = np.bincount(lab[line], minlength=k + 1)[1:] * UM * 1.12 / 1000
        keep = size > 0.06
        ends = (count == 1) & line
        # ends at the border or at the dark centre are none
        e = 6 * Z
        inner = np.zeros_like(line); inner[e:-e, e:-e] = True
        inner &= d > 16
        free = (ends & inner).sum()
        forks = ndimage.label((count >= 3) & line, EIGHT)[1]
        total = size[keep].sum()
        between = line & ~ndimage.binary_dilation((count >= 3) & line, EIGHT)
        bl, bk = ndimage.label(between, EIGHT)
        bs = np.bincount(bl[between], minlength=bk + 1)[1:] * UM * 1.12
        bs = bs[bs > 20]
        out += [t, keep.sum() / mm2, free / mm2, *(size[size >= m].sum() / total for m in (0.3, 0.6, 1.2)), forks / (total), float(np.average(bs, weights=bs))]
    return out


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    head = ("cut", "pieces", "ends", ">0.3", ">0.6", ">1.2", "forks/mm", "run um")
    print(" " * 12 + "".join(f"{h:>9s}" for h in head) + "  |" + "".join(f"{h:>9s}" for h in head))
    for n, p, b in rows:
        v = unbroken(p, b)
        print(f"{n:12s}" + "".join(f"{x:9.2f}" for x in v[:8]) + "  |" + "".join(f"{x:9.2f}" for x in v[8:]))
