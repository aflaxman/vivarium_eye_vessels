"""Lines along the fast direction: outside the dark middle, the mean power of waves of 60 to 160 um whose direction lies within 8 degrees of y (that is of lines along x)
over that of the waves of the same length in all other directions. 1 = no direction is preferred.
call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B /dev/shm/d/hunt/work_power/n6_along_x.py DEEP.png [DEEP.png ...]    prints: file, number   (10 um a pixel, row 0 on top, the fast direction is x)"""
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
    n = a.shape[0]; reg = frame(a, 4) & (distance(a) > 12)
    t = ndi.gaussian_filter(reg.astype(float), 4) * reg
    P = np.abs(np.fft.fft2((a - (a * t).sum() / t.sum()) * t)) ** 2
    q = np.fft.fftfreq(n); fy, fx = np.meshgrid(q, q, indexing='ij'); r = np.hypot(fx, fy); an = np.degrees(np.arctan2(np.abs(fx), np.abs(fy)))
    b = (r > 1 / 16) & (r <= 1 / 6)
    return P[b & (an < 8)].mean() / P[b & (an >= 8)].mean()


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, '%.4f' % number(load(p)))
