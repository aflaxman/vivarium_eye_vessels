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
NAME = 'ghost_of_the_upper_lines'
def value(a, u, d):
    """grey of the deep picture on the crests of the lines of the UPPER picture over its grey 40 um beside them, more than 0.1 mm outside the dark middle"""
    R, th, st = ridges(u, 1.5); R = R & (d > .1); R[:8] = R[-8:] = False; R[:, :8] = R[:, -8:] = False
    i, j = np.nonzero(R); nx, ny = -np.sin(th[i, j]), np.cos(th[i, j])
    f = lambda q: np.mean([ni.map_coordinates(a, [i + s * q * ny, j + s * q * nx], order=1).mean() for s in (1, -1)])
    return f(0) / f(4)
def number(a, p): return value(a, read(p.replace('_deep', '_upper')), outline(a))
def test():
    r = np.random.default_rng(0); L = lambda: np.maximum(ni.gaussian_filter(r.normal(size=(300, 300)), 1.5) * 300, 0).astype(np.float32); a, u = L(), L(); d = np.full((300, 300), 9.)
    print('nothing in common, expect 1:', round(value(a, u, d), 3), ' a fifth of the upper added, expect > 1.2:', round(value(a + .2 * u, u, d), 3), ' upper turned over, expect 1:', round(value(a + .2 * u, u.T, d), 3))
if __name__ == '__main__':
    if sys.argv[1:] == ['--test']: test()
    for p in sys.argv[1:]:
        if p != '--test': print(p, NAME, f'{number(read(p), p):.5f}', flush=True)
