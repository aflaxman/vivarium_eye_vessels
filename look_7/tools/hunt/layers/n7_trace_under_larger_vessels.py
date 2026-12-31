#!/opt/vml/bin/python
"""Trace of the larger upper vessels (at least 50 um wide) in the deep picture: mean deep grey right under them (10 um and more inside their edge) over mean deep grey 40 to 80 um beside them, more than 0.12 mm outside the deep dark middle. 1 = no trace.

Call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B n7_trace_under_larger_vessels.py NN_deep.png [more ...]   (NN_upper.png is taken from beside it)
      ... n7_trace_under_larger_vessels.py --test     runs it on a drawing whose answer is known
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
    v = larger_vessels(u); g = (away(dark_middle(d)) > 12) & frame(8); o = away(v)
    a, b = g & (ndi.distance_transform_edt(v) >= 1.5), g & (o >= 4) & (o < 8)
    return d[a].mean() / d[b].mean() if a.sum() > 100 else np.nan
def test():
    d, u = drawing(5, vessels=False); v = np.zeros((300, 300), bool); v[:, 40:47] = True; v[250:257] = True; u = np.where(v, 230, u * 0.6)
    print("no trace, expect 1:", round(number(d, u), 3), " trace a fifth lighter, expect 1.2:", round(number(np.where(v, d * 1.2, d), u), 3))

def load(p):
    return np.asarray(Image.open(p).convert("L"), dtype=float)
if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        for p in sys.argv[1:]:
            print(p, round(float(number(load(p), load(p.replace("_deep", "_upper")))), 4))
