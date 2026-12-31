"""Do both layers go dull at the same places? Correlation, over the places beyond 0.3 mm from the outline, between the crispness (line strength / grey, both averaged with a Gaussian of 0.08 mm) of the deep and of the upper picture of a scan, without the widest vessels of the upper layer and after the mean at each distance from the outline (steps of 0.1 mm) is taken off both. Opens NN_upper.png beside NN_deep.png.
Call: /opt/vml/bin/python -B n8_both_dull.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: file, the number, further columns (spread of the shared part, spread of each layer)"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
YY, XX = np.mgrid[0:300, 0:300]

def load(p):
    return np.asarray(Image.open(p).convert('L'), dtype=float)

def middle(a, s=5.0):
    """mask of the dark middle: grey smoothed with a Gaussian of 0.05 mm, under half way between its core and the picture beyond 1 mm; the piece about its darkest place (within 0.5 mm of the centre), holes filled"""
    g = ndi.gaussian_filter(a, s, mode='reflect'); w = ndi.gaussian_filter(a, 12, mode='reflect')
    w = np.where(np.hypot(YY - 150, XX - 150) < 50, w, 1e9); cy, cx = np.unravel_index(np.argmin(w), w.shape)
    r = np.hypot(YY - cy, XX - cx); lab, _ = ndi.label(g < (g[r < 15].mean() + np.median(g[r > 100])) / 2)
    return ndi.binary_fill_holes(lab == lab[cy, cx])

def ridge(a, s=1.5):
    """strength of a bright line at every place (minus the second derivative across it, Gaussian of 15 um) and its direction in radians (0 along a row, positive = rising to the right)"""
    xx = ndi.gaussian_filter(a, s, order=(0, 2), mode='reflect'); yy = ndi.gaussian_filter(a, s, order=(2, 0), mode='reflect'); xy = ndi.gaussian_filter(a, s, order=(1, 1), mode='reflect')
    return np.maximum(np.hypot((xx - yy) / 2, xy) - (xx + yy) / 2, 0) * s * s, -0.5 * np.arctan2(2 * xy, xx - yy)

def outside(m):
    """distance from the outline of the dark middle in mm, 0 within"""
    return ndi.distance_transform_edt(~m) / 100

def sides(m):
    """masks of the four sides (right, above, left, below), 90 degrees each, about the centroid of the dark middle"""
    cy, cx = ndi.center_of_mass(m); an = np.rad2deg(np.arctan2(-(YY - cy), XX - cx)) % 360
    return [np.abs((an - c + 180) % 360 - 180) <= 45 for c in (0, 90, 180, 270)]

def number(a, u):
    m = middle(a); D = outside(m); Ra, _ = ridge(a); Ru, _ = ridge(u)
    t = ndi.gaussian_filter(u, 3) - ndi.gaussian_filter(u, 12); wide = ndi.binary_dilation(t > np.quantile(t[D > .3], .9), iterations=3); o = (D > .1) & ~wide
    G = lambda q: ndi.gaussian_filter(q * o, 8, mode='constant'); ok = (D > .3) & (G(np.ones_like(a)) > .3); d = np.minimum((D[ok] * 10).astype(int), 13); r = []
    for q, R in ((a, Ra), (u, Ru)):
        C = (G(R) / np.maximum(G(q), 1e-3))[ok]; C = C / C.mean(); n = np.maximum(np.bincount(d, minlength=14), 1); r.append(C - (np.bincount(d, C, minlength=14) / n)[d])
    c = np.mean(r[0] * r[1]); return c / r[0].std() / r[1].std(), np.sign(c) * np.sqrt(abs(c)), r[0].std(), r[1].std()

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, *[f'{v:.4f}' for v in number(load(p), load(p.replace('_deep', '_upper')))])
