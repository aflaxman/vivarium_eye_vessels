"""Single bright points in the dark middle: more than 0.1 mm inside its outline, the skewness of a pixel less the mean of its left and right neighbour. 0 = even noise.
call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B /dev/shm/d/hunt/work_power/n4_points.py DEEP.png [DEEP.png ...]    prints: file, number   (10 um a pixel, row 0 on top, the fast direction is x)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi


def load(p):
    return np.asarray(Image.open(p).convert('L')).astype(np.float64)


def distance(a):
    """px to the outline of the dark middle, positive outside. The dark middle: the picture smoothed by 6 px lies below the half way from the
    darkest 400 px within 0.6 mm of the centre to the median beyond 1 mm; the largest piece, filled, opened by 4 px"""
    n = a.shape[0]; y, x = np.mgrid[:n, :n]; r = np.hypot(x - (n - 1) / 2, y - (n - 1) / 2)
    g = ndi.gaussian_filter(a, 6, mode='nearest')
    level = np.median(g[r > 100]); low = np.median(np.sort(g[r < 60])[:400])
    lab, k = ndi.label(g < low + 0.5 * (level - low))
    m = lab == 1 + int(np.argmax(ndi.sum((r < 40) & (lab > 0), lab, np.arange(1, k + 1))))
    m = ndi.binary_opening(ndi.binary_fill_holes(m), iterations=4)
    lab, k = ndi.label(m)
    if k > 1:
        m = lab == 1 + int(np.argmax(ndi.sum(m, lab, np.arange(1, k + 1))))
    return np.where(m, -ndi.distance_transform_edt(m), ndi.distance_transform_edt(~m))


def frame(a, b):
    f = np.zeros(a.shape, bool); f[b:-b, b:-b] = True
    return f


def skew(v):
    v = v - v.mean()
    return (v ** 3).mean() / (v ** 2).mean() ** 1.5


def number(a):
    l = a - ndi.convolve(a, np.array([[.5, 0, .5]]))
    return skew(l[distance(a) < -10])


def count(a):
    """points a square millimetre that stand more than 2.5 times the mean grey of the dark middle above both their neighbours to the left and right"""
    c = distance(a) < -10
    return ((a - np.maximum(np.roll(a, 1, 1), np.roll(a, -1, 1)) > 2.5 * a[c].mean()) & c).sum() / (c.sum() * 1e-4)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, '%.4f' % number(load(p)))
