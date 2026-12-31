"""Imprint of the superficial capillaries in the deep picture: beyond 0.4 mm from the outline of the dark middle, the mean grey of the deep picture where the
superficial one (NN_upper.png beside it, smoothed by 1 px) is in its 7th and 8th tenth of brightness, over that where it is in its 1st and 2nd tenth. 1 = no tie.
call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B /dev/shm/d/hunt/work_power/n1_imprint.py DEEP.png [DEEP.png ...]    prints: file, number   (10 um a pixel, row 0 on top, the fast direction is x)"""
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


def number(a, u):
    o = frame(a, 12) & (distance(a) > 40)
    us = ndi.gaussian_filter(u, 1); q = np.percentile(us[o], [20, 60, 80])
    return a[o & (us > q[1]) & (us <= q[2])].mean() / a[o & (us <= q[0])].mean()


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, '%.4f' % number(load(p), load(p.replace('_deep', '_upper'))))
