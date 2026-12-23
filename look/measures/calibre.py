"""The widths of the larger vessels of a picture and how they change along them: length of vessel (mm) by its width at half height (25-35, 35-45, 45-55, 55-70,
above 70 um), and of every stretch of 0.25 mm and more the change of its width per mm (um a mm; median and 80th percentile of its size); where the vessels cut the
border of the field: share on the two sides that have most (0.5 if from all sides alike).   python calibre.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from by_rim import centre
from curl import ordered
from uneven import at_the_tissue, grey, reference
Z = 3; UM = 10 / Z
B = (25, 35, 45, 55, 70, 200)


def calibre(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    out = nd.zoom(nd.binary_dilation(centre(p), iterations=2).astype(float), Z, order=0) > 0.5
    q = nd.zoom(p, Z, order=3); soft = nd.gaussian_filter(q, 0.8 * Z)
    wide = nd.binary_opening(soft > 128, structure=np.ones((3, 3)), iterations=int(0.62 * Z))
    lab, k = nd.label(wide); size = nd.sum(wide, lab, np.arange(1, k + 1)); wide = np.isin(lab, 1 + np.flatnonzero(size > 100 * Z))
    far = 2 * nd.distance_transform_edt(nd.binary_closing(soft > 128, iterations=1)) * UM
    line = skeletonize(wide) & ~out
    n = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1
    hist = np.histogram(far[line], B)[0] * UM * 1.12 / 1000
    lab, k = nd.label(line & ~nd.binary_dilation(line & (n >= 3), iterations=4), np.ones((3, 3)))
    slopes = []
    for i, box in enumerate(nd.find_objects(lab), 1):
        pix = np.argwhere(lab[box] == i)
        if len(pix) * UM < 250:
            continue
        c = ordered(pix)
        if c is None or len(c) * UM < 230:
            continue
        w = far[box][c[:, 0].astype(int), c[:, 1].astype(int)]; s = np.arange(len(w)) * UM * 1.12 / 1000
        if np.median(w) >= 25:
            slopes.append((np.polyfit(s, w, 1)[0], np.median(w), s[-1]))
    slopes = np.array(slopes)
    # borders
    e = 6 * Z; m = wide & (far >= 30); h = q.shape[0]
    sides = [np.sum(np.diff(np.r_[0, m[e].astype(int)]) > 0), np.sum(np.diff(np.r_[0, m[h - e].astype(int)]) > 0), np.sum(np.diff(np.r_[0, m[:, e].astype(int)]) > 0), np.sum(np.diff(np.r_[0, m[:, h - e].astype(int)]) > 0)]
    pair = max(sides[0] + sides[1], sides[2] + sides[3]) / max(sum(sides), 1)
    return hist, slopes, sides, pair


if __name__ == "__main__":
    print(f"{'':12s} mm of vessel by width " + " ".join(f"{a}-{b}".rjust(6) for a, b in zip(B[:-1], B[1:])) + " | change um/mm p50  p80 | sides (top bottom left right) | share of two opposite")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); h, s, sides, pair = calibre(path)
        print(f"{n:12s} {'':21s} " + " ".join(f"{v:6.1f}" for v in h) + f" | {np.median(np.abs(s[:, 0])):15.1f} {np.percentile(np.abs(s[:, 0]), 80):5.1f} | {sides} | {pair:.2f}")
