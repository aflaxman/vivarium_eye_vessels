"""Shared measures: dark middle, ridges, direction."""
from lib import *
from scipy import ndimage as ndi
from skimage import measure, morphology

def middle(a, s=5.0):
    """mask of the dark middle: smoothed grey under half way between the level of the core and of the surround"""
    g = ndi.gaussian_filter(a, s, mode='reflect')
    yy, xx = np.mgrid[0:300, 0:300]
    core = np.median(a[ndi.distance_transform_edt(np.ones_like(a)) > 0][:0]) if False else None
    # the darkest place of a wide smoothing within 0.5 mm of the centre
    w = ndi.gaussian_filter(a, 12, mode='reflect')
    d = np.hypot(yy - 150, xx - 150)
    ww = np.where(d < 50, w, 1e9)
    cy, cx = np.unravel_index(np.argmin(ww), w.shape)
    lo = g[np.hypot(yy - cy, xx - cx) < 15].mean()
    hi = np.median(g[np.hypot(yy - cy, xx - cx) > 100])
    m = g < (lo + hi) / 2
    lab, n = ndi.label(m)
    m = lab == lab[cy, cx]
    m = ndi.binary_fill_holes(m)
    return m, lo, hi

def hessian_ridge(a, s=1.5):
    """bright line strength (minus the most negative second derivative) and the direction ALONG the line in radians, 0 = along x, positive = row falls (up) with x"""
    gxx = ndi.gaussian_filter(a, s, order=(0, 2), mode='reflect')
    gyy = ndi.gaussian_filter(a, s, order=(2, 0), mode='reflect')
    gxy = ndi.gaussian_filter(a, s, order=(1, 1), mode='reflect')
    tmp = np.sqrt(((gxx - gyy) / 2) ** 2 + gxy ** 2)
    l1 = (gxx + gyy) / 2 - tmp  # most negative
    l2 = (gxx + gyy) / 2 + tmp
    # direction of the eigenvector of l1 (across the line)
    th = 0.5 * np.arctan2(2 * gxy, gxx - gyy)  # direction of the largest eigenvalue l2 in (x, y down)
    # th is the axis of l2 (along the line, where the curvature is the least negative)
    along = -th  # up positive
    return np.maximum(-l1, 0) * s * s, along, l2 * s * s

def lines(a, s=1.5, q=None, t=6.0):
    """one-pixel lines: ridges whose strength is over t, thinned, pieces of 8 px and more"""
    R, along, _ = hessian_ridge(a, s)
    b = R > t
    sk = morphology.skeletonize(b)
    lab, n = ndi.label(sk, np.ones((3, 3)))
    cnt = np.bincount(lab.ravel()); keep = cnt >= 8; keep[0] = False
    return keep[lab], R, along
