"""Unevenness of where the lines lie: the crests of the bright lines alone (1 on a crest, 0 beside it) outside the dark middle; the mean power of this map at waves of 170
to 300 um over that at 65 to 90 um, all directions. The more the lines are bunched with gaps between, the larger.
call: OMP_NUM_THREADS=1 /opt/vml/bin/python -B /dev/shm/d/hunt/work_power/n5_uneven.py DEEP.png [DEEP.png ...]    prints: file, number   (10 um a pixel, row 0 on top, the fast direction is x)"""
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


def crest(a, thr=1.2):
    """a in units of its mean: places where the picture smoothed by 1 px is highest across the line, by the second derivatives at 1.5 px"""
    n = a.shape[0]; yy, xx = np.mgrid[:n, :n]
    s = ndi.gaussian_filter(a, 1.0); rr = ndi.gaussian_filter(a, 1.5, order=(2, 0)); cc = ndi.gaussian_filter(a, 1.5, order=(0, 2)); rc = ndi.gaussian_filter(a, 1.5, order=(1, 1))
    th = 0.5 * np.arctan2(2 * rc, rr - cc); e1 = rr * np.cos(th) ** 2 + 2 * rc * np.cos(th) * np.sin(th) + cc * np.sin(th) ** 2; e2 = rr + cc - e1
    th = np.where(e1 < e2, th, th + np.pi / 2); ny, nx = np.cos(th), np.sin(th)
    at = lambda k: ndi.map_coordinates(s, [yy + k * ny, xx + k * nx], order=1, mode='nearest')
    return (s >= at(1)) & (s > at(-1)) & (np.minimum(e1, e2) < 0) & (s > thr)


def number(a):
    n = a.shape[0]; reg = frame(a, 4) & (distance(a) > 12)
    b = crest(a / a[reg].mean()).astype(float)
    t = ndi.gaussian_filter(reg.astype(float), 4) * reg
    P = np.abs(np.fft.fft2((b - (b * t).sum() / t.sum()) * t)) ** 2
    q = np.fft.fftfreq(n); r = np.hypot(q[:, None], q[None, :])
    return P[(r > 1 / 30) & (r <= 1 / 17)].mean() / P[(r > 1 / 9) & (r <= 1 / 6.5)].mean()


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, '%.4f' % number(load(p)))
