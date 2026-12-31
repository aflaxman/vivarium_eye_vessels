"""Shift of one row against the next along x: pieces of 0.6 mm of a row and of the row below, outside the dark middle: the share for which they agree best (correlation at
shifts of -3..3 px, a parabola through the best) at more than half a pixel of shift.
call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B /dev/shm/d/hunt/work_power/n7_row_shift.py DEEP.png [DEEP.png ...]    prints: file, number   (10 um a pixel, row 0 on top, the fast direction is x)"""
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
    n = a.shape[0]; w = frame(a, 8) & (distance(a) > 10); L = 60; s = []
    def cc(u, v):
        u = u - u.mean(); v = v - v.mean(); return (u * v).sum() / np.sqrt((u * u).sum() * (v * v).sum() + 1e-9)
    for i in range(8, n - 9):
        for x0 in range(10, n - 10 - L, L):
            u = a[i, x0:x0 + L]
            if w[i, x0:x0 + L].mean() < .95 or u.std() < 5: continue
            r = np.array([cc(u, a[i + 1, x0 + k:x0 + k + L]) for k in range(-3, 4)]); j = int(r.argmax())
            if 0 < j < 6:
                den = r[j - 1] - 2 * r[j] + r[j + 1]; s.append(j - 3 + (0.5 * (r[j - 1] - r[j + 1]) / den if den < 0 else 0))
    return (np.abs(np.array(s)) > .5).mean()


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, '%.4f' % number(load(p)))
