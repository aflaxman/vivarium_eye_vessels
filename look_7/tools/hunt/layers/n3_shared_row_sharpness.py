#!/opt/vml/bin/python
"""Shared sharpness of the rows: for every row of each layer the natural logarithm of the mean squared difference of neighbours along x (more than 0.1 mm outside the deep dark middle), less its slow part (Gauss of 6 rows); correlation over the rows between the two layers. 1 = a row that is crisp in one layer is crisp in the other.

Call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B n3_shared_row_sharpness.py NN_deep.png [more ...]   (NN_upper.png is taken from beside it)
      ... n3_shared_row_sharpness.py --test     runs it on a drawing whose answer is known
Prints one row a picture: path, number. 300 x 300 pixels of 10 um; row 0 on top; x is the fast direction."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import disk, opening
G = ndi.gaussian_filter
yy, xx = np.mgrid[:300, :300]
def dark_middle(a):
    """picture smoothed by 40 um, below the middle between its darkest value within 0.5 mm of the picture's centre
    and its median beyond 0.9 mm; the piece that holds the darkest spot, holes filled"""
    s = G(a, 4.0); r = np.hypot(yy - 149.5, xx - 149.5)
    c = s[r < 50].min(); m = s < c + 0.5 * (np.median(s[r > 90]) - c)
    lab, _ = ndi.label(m); p = np.unravel_index(np.where(r < 50, s, 1e9).argmin(), s.shape)
    return ndi.binary_fill_holes(lab == lab[p])
def larger_vessels(u):
    """vessels of the upper picture at least 50 um wide: grey opening with a disc of 5 pixels of the picture smoothed
    by 7 um, above half of V; V = 99.5th percentile of the picture smoothed by 25 um"""
    return opening(G(u, 0.7), disk(2)) > 0.5 * np.percentile(G(u, 2.5), 99.5)
def away(m):
    """distance in pixels to the region m, 0 inside it"""
    return ndi.distance_transform_edt(~m) if m.any() else np.full(m.shape, 999.0)
def frame(k):
    return (xx >= k) & (xx < 300 - k) & (yy >= k) & (yy < 300 - k)

def rows(a, w):
    W = w[:, 1:] * w[:, :-1]; g = np.log((np.diff(a, axis=1) ** 2 * W).sum(1) / np.maximum(W.sum(1), 1))
    return (g - ndi.gaussian_filter1d(g, 6))[6:-6]
def number(d, u):
    w = (away(dark_middle(d)) > 10).astype(float)
    return np.corrcoef(rows(d, w), rows(u, w))[0, 1]
def test():
    rng = np.random.default_rng(2); r = np.hypot(yy - 149.5, xx - 149.5); lev = np.where(r < 60, 5., 60.)
    f, h = np.exp(rng.normal(0, .15, (2, 300, 1))); a, b = rng.normal(size=(2, 300, 300))
    print("one factor for both, expect near 0.9 or more:", round(number(lev + a * 20 * f, lev + b * 20 * f), 3), " a factor each, expect 0:", round(number(lev + a * 20 * f, lev + b * 20 * h), 3))

def load(p):
    return np.asarray(Image.open(p).convert("L"), dtype=float)
if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        for p in sys.argv[1:]:
            print(p, round(float(number(load(p), load(p.replace("_deep", "_upper")))), 4))
