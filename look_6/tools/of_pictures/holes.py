"""holes.py NAME=GLOB ... : how wide the dark gaps between the vessels of a deep picture are, by distance from the rim of the dark middle: the share of the ground that lies farther than 40, 50, 60, 80 um from a line that is bright (1.6 times the mean of the picture outside), and how much of such lines there is (mm in a mm^2)."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from skimage.measure import label
RINGS = ((0.0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.45), (0.45, 0.6), (0.6, 0.8), (0.8, 1.1))


def zone(im):
    s = nd.gaussian_filter(im, 6); yy, xx = np.mgrid[:300, :300]; mid = np.hypot(yy - 149.5, xx - 149.5) < 60
    lo, hi = np.percentile(s[mid], 5), np.median(s[np.hypot(yy - 149.5, xx - 149.5) > 90])
    dark = s < (lo + hi) / 2; lab = label(dark); ids = lab[mid]; ids = ids[ids > 0]
    dark = nd.binary_fill_holes(lab == np.bincount(ids).argmax()); dark = nd.binary_opening(dark, iterations=5); lab = label(dark)
    return lab == np.bincount(lab[lab > 0]).argmax()


def measure(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float)
    valid = np.ones(im.shape, bool); valid[:36, :36] = False
    d = nd.distance_transform_edt(~zone(im)) * 0.01; body = (d > 0.1) & valid; m0 = im[body].mean()
    big = np.asarray(Image.fromarray(im.astype(np.float32)).resize((900, 900), Image.BICUBIC)); D = nd.zoom(d, 3, order=1); V = np.kron(valid, np.ones((3, 3), bool))
    b = nd.gaussian_filter(big, 2.0)
    H = [nd.gaussian_filter(big, 3.0, order=o) for o in ((2, 0), (0, 2), (1, 1))]
    t = np.sqrt(((H[0] - H[1]) / 2) ** 2 + H[2] ** 2); l2 = (H[0] + H[1]) / 2 - t
    r = {}
    for name, level, least in (("bright", 1.6, 24), ("very", 2.4, 24)):
        ridge = (l2 < 0) & (b > level * m0); sk = skeletonize(ridge); sk = remove_small_objects(sk, least, connectivity=2)
        away = nd.distance_transform_edt(~sk) / 300
        for lo, hi in RINGS:
            q = (D > lo) & (D <= hi) & V; r[f"{name} mm/mm2 {lo}"] = sk[q].sum() / 300 / (q.sum() / 9e4)
        for far in (0.05, 0.08):
            for lo, hi in RINGS:
                q = (D > lo) & (D <= hi) & V; r[f"{name} >{far} {lo}"] = (away[q] > far).mean()
    return r


sets = []
for a in sys.argv[1:]:
    n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, [measure(p) for p in files]))
print(f"{'':22s}" + "".join(f"{n[:9]:>10s}" for n, _ in sets))
for k in sets[0][1][0]: print(f"{k:22s}" + "".join(f"{np.median([q[k] for q in v]):10.3f}" for _, v in sets))
