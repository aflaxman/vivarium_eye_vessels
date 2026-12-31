"""The deep lines beneath the wider superficial vessels: 95th percentile of the deep greys beneath them (superficial picture smoothed by 2.5 px, its brightest 4 per cent
outside the dark middle, pieces above 150 px) over that at 0.12 to 0.3 mm from them. 1 = the lines run on beneath a vessel as they are beside it.
call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B /dev/shm/d/hunt/work_power/n8_beneath.py DEEP.png [DEEP.png ...]    prints: file, number   (10 um a pixel, row 0 on top, the fast direction is x)"""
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
    f = frame(a, 12); d = distance(a); w = f & (d > 15)
    us = ndi.gaussian_filter(u, 2.5); v = us > np.percentile(us[w], 96)
    lab, k = ndi.label(v); v = np.isin(lab, 1 + np.flatnonzero(ndi.sum(v, lab, np.arange(1, k + 1)) > 150))
    dv = ndi.distance_transform_edt(~v)
    return (np.percentile(a[w & v], 95) + 1) / (np.percentile(a[w & (dv > 12) & (dv <= 30)], 95) + 1)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, '%.4f' % number(load(p), load(p.replace('_deep', '_upper'))))
