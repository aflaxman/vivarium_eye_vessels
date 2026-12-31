import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = '/dev/shm/d/hunt/'
HALF1 = ['real/%02d' % i for i in range(1, 35)] + ['made/%02d' % i for i in range(1, 25)]


def load(p):
    return np.asarray(Image.open(p).convert('L')).astype(np.float64)


def middle(a):
    """the dark middle: smoothed by 6 px, below half of the median of the outer field, the piece nearest the centre, filled"""
    n = a.shape[0]
    y, x = np.mgrid[:n, :n]
    r = np.hypot(x - (n - 1) / 2, y - (n - 1) / 2)
    g = ndi.gaussian_filter(a, 6, mode='nearest')
    level = np.median(g[r > 100])
    low = np.median(np.sort(g[r < 60])[:400])
    m = g < low + 0.5 * (level - low)
    lab, k = ndi.label(m)
    if k == 0:
        return np.zeros_like(m)
    # the largest piece that has points within 40 px of the centre
    sizes = ndi.sum((r < 40) & m, lab, np.arange(1, k + 1))
    m = lab == (1 + int(np.argmax(sizes)))
    m = ndi.binary_opening(ndi.binary_fill_holes(m), iterations=4)
    lab, k = ndi.label(m)
    if k > 1:
        s = ndi.sum(m, lab, np.arange(1, k + 1))
        m = lab == (1 + int(np.argmax(s)))
    return m


def distance(a):
    """distance in px to the outline of the dark middle, positive outside"""
    m = middle(a)
    return np.where(m, -ndi.distance_transform_edt(m), ndi.distance_transform_edt(~m))


def auc(r, m):
    """chance that a made one is larger than a real one"""
    r, m = np.asarray(r, float), np.asarray(m, float)
    d = m[:, None] - r[None, :]
    return ((d > 0).sum() + 0.5 * (d == 0).sum()) / d.size
