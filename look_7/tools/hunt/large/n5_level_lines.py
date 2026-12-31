"""Lean of all lines to the rows: the mean of cos(2 x angle to the row), weighted by line strength, beyond 0.1 mm from the outline, the mean of the four sides (1 = all level, 0 = as many level as upright, -1 = all upright).
Call: /opt/vml/bin/python -B n5_level_lines.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: file, the number, further columns (beside the dark middle, above and below it, grey steps along the rows / across them)"""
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
    m = middle(a); D = outside(m); R, al = ridge(a); z = D > .1; v = [(R[z & s] * np.cos(2 * al[z & s])).sum() / R[z & s].sum() for s in sides(m)]
    return np.mean(v), (v[0] + v[2]) / 2, (v[1] + v[3]) / 2, np.abs(np.diff(a, axis=1)).mean() / np.abs(np.diff(a, axis=0)).mean()

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, *[f'{v:.4f}' for v in number(load(p))])
