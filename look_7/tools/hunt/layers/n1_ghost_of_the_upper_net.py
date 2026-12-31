#!/opt/vml/bin/python
"""Ghost of the superficial capillaries in the deep picture: mean deep grey where the upper picture is in its brightest quarter over mean deep grey where it is in its darkest quarter, on the ground between the larger upper vessels (more than 40 um from them, more than 0.12 mm outside the deep dark middle). 1 = the deep picture knows nothing of the upper net; above 1 = the net shines through; below 1 = the deep picture is darker under it.

Call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B n1_ghost_of_the_upper_net.py NN_deep.png [more ...]   (NN_upper.png is taken from beside it)
      ... n1_ghost_of_the_upper_net.py --test     runs it on a drawing whose answer is known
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

def drawing(seed=0, k=0.0, vessels=True):
    """noise nets for both layers, a dark middle in both (radii 0.62 and 0.35 mm); k = copy of the upper net in the deep one"""
    rng = np.random.default_rng(seed); f = lambda: G(rng.normal(size=(300, 300)), 1.4)
    a, b = f(), f(); r = np.hypot(yy - 149.5, xx - 149.5)
    u = np.where(r < 35, 20, 55) + np.where(r < 35, 1, 6) * 25 * b / b.std() / 6
    if vessels:
        u[:, 30:38] = 235; u[:, 262:270] = 235; u[262:270] = 235      # larger vessels: they set the scale V
    d = np.where(r < 62, 12, 45) + np.where(r < 62, 1, 6) * 18 * (a / a.std() + k * b / b.std()) / 6
    return np.clip(d, 0, 255), np.clip(u, 0, 255)

def number(d, u):
    g = (away(dark_middle(d)) > 12) & frame(6) & (away(larger_vessels(u)) > 4)
    w = g.astype(float); r = d / np.maximum(G(d * w, 12) / np.maximum(G(w, 12), 0.05), 1)   # deep grey over its local mean (0.12 mm)
    s = G(u, 0.7); lo, hi = np.percentile(s[g], [25, 75])
    return r[g & (s > hi)].mean() / r[g & (s < lo)].mean()
def test():
    print("no copy, expect about 1:", round(number(*drawing(0, 0)), 3), " copy, expect above 1:", round(number(*drawing(0, .5)), 3), " negative copy, expect below 1:", round(number(*drawing(0, -.5)), 3))

def load(p):
    return np.asarray(Image.open(p).convert("L"), dtype=float)
if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        for p in sys.argv[1:]:
            print(p, round(float(number(load(p), load(p.replace("_deep", "_upper")))), 4))
