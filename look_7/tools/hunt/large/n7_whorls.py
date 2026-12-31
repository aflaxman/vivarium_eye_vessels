"""How strongly lines run AROUND a point: for every point the mean of -cos(2 x (direction of the line - direction to the point)), weighted by line strength and 1/distance, over the places 0.03 to 0.15 mm from it (1 = rings, -1 = a star); the mean of the ten highest separate maxima of a picture (0.12 mm apart, beyond 0.1 mm from the outline).
Call: /opt/vml/bin/python -B n7_whorls.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: file, the number, further columns (separate maxima over 0.33 a mm2, the mean of the ten strongest stars by the same rule)"""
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

def number(a):
    m = middle(a); D = outside(m); R, al = ridge(a); o = ~m; n = 15; y, x = np.mgrid[-n:n+1, -n:n+1]; r = np.hypot(y, x); w = ((r >= 3) & (r <= 15)) / np.maximum(r, 1); k = w * np.exp(-2j * np.arctan2(-y, x))
    from scipy.signal import fftconvolve as fc
    S = fc(R * np.exp(2j * al) * o, k, mode='same').real / np.maximum(fc(R * o, w, mode='same'), 1e-9); ok = (D > .1) & (fc(o * 1.0, w, mode='same') > .85 * w.sum())
    pk = lambda q: np.sort(q[(q == ndi.maximum_filter(q, size=25)) & ok])[::-1]
    v = pk(-S); return v[:10].mean(), (v > .33).sum() / ok.sum() * 1e4, pk(S)[:10].mean()

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, *[f'{v:.4f}' for v in number(load(p))])
