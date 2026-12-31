#!/opt/vml/bin/python
"""How far the two nets run in the same direction: share of the ground (more than 50 um from the larger upper vessels, more than 0.1 mm outside the deep dark middle) on which the prevailing direction of the deep lines lies within 30 degrees of that of the upper capillaries. Direction = structure tensor of the raw picture (derivatives of a Gauss of 10 um) averaged over a Gauss of 80 um. Chance is one third.

Call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B n4_nets_run_alike.py NN_deep.png [more ...]   (NN_upper.png is taken from beside it)
      ... n4_nets_run_alike.py --test     runs it on a drawing whose answer is known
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

def direction(a, W, r=8):
    gy, gx = G(a, 1.0, order=(1, 0)), G(a, 1.0, order=(0, 1))
    c, q = G((gy * gy - gx * gx) * W, r), G(-2 * gx * gy * W, r); n = np.hypot(c, q) + 1e-12
    return c / n, q / n                       # cos and sin of twice the angle of the lines from x
def number(d, u):
    g = (away(dark_middle(d)) > 10) & frame(5) & (away(larger_vessels(u)) > 5); W = g.astype(float)
    (a, b), (c, e) = direction(d, W), direction(u, W)
    return ((a * c + b * e)[g] > 0.5).mean()
def test():
    line = lambda t: 40 + 30 * np.sin(2 * np.pi * (xx * np.sin(np.radians(t)) - yy * np.cos(np.radians(t))) / 5)
    hole = np.where(np.hypot(yy - 149.5, xx - 149.5) < 50, 0.1, 1.0)
    v = np.zeros((300, 300), bool); v[:, 30:38] = True; v[:, 262:270] = True; up = lambda t: np.where(v, 235, line(t) * hole)
    print("15 degrees apart, expect 1:", round(number(line(20) * hole, up(35)), 3), " 60 degrees apart, expect 0:", round(number(line(20) * hole, up(80)), 3))
    rng = np.random.default_rng(6); n = lambda: np.clip(50 + 25 * G(rng.normal(size=(300, 300)), 1.4) * 5, 0, 255) * hole
    print("two independent nets, expect about 0.33:", round(np.mean([number(n(), np.where(v, 235, n())) for _ in range(4)]), 3))

def load(p):
    return np.asarray(Image.open(p).convert("L"), dtype=float)
if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        for p in sys.argv[1:]:
            print(p, round(float(number(load(p), load(p.replace("_deep", "_upper")))), 4))
