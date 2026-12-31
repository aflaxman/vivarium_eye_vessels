import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as ni
# a deep picture is 300 x 300 px of 0.01 mm; row 0 on top; x along the rows (the fast direction)
def read(p):
    a = np.asarray(Image.open(p)); a = a[..., 0] if a.ndim == 3 else a
    return a.astype(np.float32)
def middle(a):
    """the dark middle: the local spread (grey less its 30 um Gauss mean, squared, Gauss 50 um) is below 45 % of its median beyond 0.9 mm from the centre; the piece at the centre, holes filled, opened"""
    d = a - ni.gaussian_filter(a, 3); s = np.sqrt(ni.gaussian_filter(d * d, 5))
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; ring = np.hypot(yy - 150, xx - 150); L, n = ni.label(s < 0.45 * np.median(s[ring > 90]))
    if n == 0: return np.zeros(a.shape, bool)
    best = max(range(1, n + 1), key=lambda k: (L == k).sum() * np.exp(-np.hypot(*(np.array(ni.center_of_mass(L == k)) - 150)) / 40))
    M = ni.binary_opening(ni.binary_fill_holes(L == best), iterations=4); L, n = ni.label(M)
    return L == 1 + np.argmax(np.bincount(L.ravel())[1:]) if n > 1 else M
def outline(a):
    """distance from the outline of the dark middle in mm, positive outside"""
    M = middle(a)
    return np.where(M, -ni.distance_transform_edt(M), ni.distance_transform_edt(~M)) * 0.01 if M.any() else np.full(a.shape, 9.0)
def ridges(a, s=1.5):
    """pixels on the crest of a bright line, the direction of the line (angle to the x axis), the strength (second derivative across it); the stronger half of the crests"""
    xx = ni.gaussian_filter(a, s, order=(0, 2)); yy = ni.gaussian_filter(a, s, order=(2, 0)); xy = ni.gaussian_filter(a, s, order=(1, 1))
    l1 = (xx + yy) / 2 - np.sqrt(((xx - yy) / 2) ** 2 + xy ** 2); th = 0.5 * np.arctan2(2 * xy, xx - yy); nx, ny = -np.sin(th), np.cos(th)
    g = ni.gaussian_filter(a, s); iy, ix = np.mgrid[:a.shape[0], :a.shape[1]].astype(float)
    f = lambda t: ni.map_coordinates(g, [iy + t * ny, ix + t * nx], order=1, mode='nearest')
    R = (g >= f(1)) & (g >= f(-1)) & (l1 < 0); st = np.where(R, -l1, 0)
    return R & (st >= (np.quantile(st[R], 0.5) if R.any() else 0)), th, st
NAME = 'share_of_hazy_windows'
def value(a, d):
    """share of the windows of 90 um, more than 0.15 mm outside the dark middle, that are not dark (mean above 0.9 of the median of the windows) and yet have little contrast (spread below 0.75 of the median spread)"""
    a = a.astype(np.float64); o = d > .15; m = ni.uniform_filter(a, 9); s = np.sqrt(np.maximum(ni.uniform_filter(a * a, 9) - m * m, 0))
    return ((m > .9 * np.median(m[o])) & (s < .75 * np.median(s[o])) & o).sum() / o.sum()
def number(a, p=None): return value(a, outline(a))
def test():
    r = np.random.default_rng(0); z = r.normal(size=(300, 300)) * 10; z[:75] *= .3; print('a quarter of the picture with a third of the spread, same mean, expect 0.24:', round(value(100 + z, np.full(z.shape, 9.)), 3))
if __name__ == '__main__':
    if sys.argv[1:] == ['--test']: test()
    for p in sys.argv[1:]:
        if p != '--test': print(p, NAME, f'{number(read(p), p):.5f}', flush=True)
