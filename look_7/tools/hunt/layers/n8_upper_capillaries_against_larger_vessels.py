#!/opt/vml/bin/python
"""How the superficial capillaries run to the larger upper vessels beside them: mean of cos(2 x angle between the two) 50 to 160 um from vessels at least 50 um wide. -1 = all across, 0 = no order, +1 = all along. (Of the upper picture alone; the deep one gives the dark middle that is left out.)

Call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B n8_upper_capillaries_against_larger_vessels.py NN_deep.png [more ...]   (NN_upper.png is taken from beside it)
      ... n8_upper_capillaries_against_larger_vessels.py --test     runs it on a drawing whose answer is known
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

def tensor(a, s, W, r):
    gy, gx = G(a, s, order=(1, 0)), G(a, s, order=(0, 1)); c, q = G((gy * gy - gx * gx) * W, r), G(-2 * gx * gy * W, r); n = np.hypot(c, q) + 1e-12
    return c / n, q / n
def number(d, u):
    v = larger_vessels(u); o, i = ndi.distance_transform_edt(~v, return_indices=True)
    c, q = tensor(G(u, 1.5), 1.5, v.astype(float), 4)            # direction of the vessel, from its own pixels
    base = (away(dark_middle(d)) > 8) & frame(5); g = base & (o > 5); a, b = tensor(u, 1.0, g.astype(float), 8); near = g & (o <= 16)
    return (a * c[i[0], i[1]] + b * q[i[0], i[1]])[near].mean()
def test():
    d = np.where(np.hypot(yy - 149.5, xx - 149.5) < 40, 5., 60.); v = np.zeros((300, 300), bool); v[:, 60:68] = True; v[:, 230:238] = True
    a, b = 30 + 25 * np.sin(2 * np.pi * yy / 5), 30 + 25 * np.sin(2 * np.pi * xx / 5)
    print("across, expect -1:", round(number(d, np.where(v, 230, a)), 2), " along, expect 1:", round(number(d, np.where(v, 230, b)), 2))

def load(p):
    return np.asarray(Image.open(p).convert("L"), dtype=float)
if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        for p in sys.argv[1:]:
            print(p, round(float(number(load(p), load(p.replace("_deep", "_upper")))), 4))
