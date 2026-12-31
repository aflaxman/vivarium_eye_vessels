"""Trace of the upper layer: deep grey on thin bright lines of the upper picture / deep grey 6 to 10 px beside them.
Called with paths of deep pictures; prints one row a picture."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

BLACK = 2  # a grey of 0, 1 or 2 is black; a pixel is 0.01 mm


def load(path):
    a = np.asarray(Image.open(path))
    return (a[..., 0] if a.ndim == 3 else a).astype(float)


def ridge(a, s):
    """Strength of a bright line at each pixel and the angle of its course (0 = along the rows)."""
    xx = ndi.gaussian_filter(a, s, order=(0, 2)); yy = ndi.gaussian_filter(a, s, order=(2, 0))
    xy = ndi.gaussian_filter(a, s, order=(1, 1))
    t = np.sqrt(((xx - yy) / 2) ** 2 + xy ** 2)
    return np.clip(t - (xx + yy) / 2, 0, None) * s * s, 0.5 * np.arctan2(2 * xy, xx - yy)


def middle(a):
    """The dark middle: line strength (1.5 px) blurred by 6 px, below 0.55 of its median beyond 0.9 mm of the centre."""
    e = ndi.gaussian_filter(ridge(a, 1.5)[0], 6, mode="reflect")
    y, x = np.mgrid[:a.shape[0], :a.shape[1]]
    c = np.hypot(y - (a.shape[0] - 1) / 2, x - (a.shape[1] - 1) / 2)
    w = np.exp(-(c / 30) ** 2)
    def best(b):
        lab, n = ndi.label(b)
        return b if n == 0 else lab == 1 + int(np.argmax(ndi.sum(w, lab, range(1, n + 1))))
    m = best(e < 0.55 * np.median(e[c > 90]))
    return best(ndi.binary_opening(ndi.binary_fill_holes(m), iterations=8))


def beyond(m):
    return ndi.distance_transform_edt(~m)


def depth(m):
    """Distance from the outline into the middle, as a share of the greatest one."""
    d = ndi.distance_transform_edt(m)
    return d / max(d.max(), 1e-9)


def number(path, a=None, u=None):
    a = load(path) if a is None else a
    u = load(path.replace("_deep", "_upper")) if u is None else u
    H, W = a.shape; y, x = np.mgrid[:H, :W]
    r, th = ridge(u, 1.2); g = ndi.gaussian_filter(u, 0.84); c, s = np.cos(th), np.sin(th)
    at = lambda im, t: ndi.map_coordinates(im, [y + t * c, x - t * s], order=1)
    ok = beyond(middle(a)) > 18; ok[:14] = ok[-14:] = False; ok[:, :14] = ok[:, -14:] = False
    k = ok & (g >= at(g, 1)) & (g >= at(g, -1)) & (r > np.percentile(r[ok], 90))
    mean = lambda T: np.mean([at(a, t)[k].mean() for t in T])
    return mean((-1, 0, 1)) / mean((-10, -9, -8, -7, -6, 6, 7, 8, 9, 10))


if __name__ == "__main__":
    for path in sys.argv[1:]:
        try:
            print(os.path.basename(path), f"{number(path):.5f}")
        except Exception as error:
            print(os.path.basename(path), "nan", type(error).__name__)
