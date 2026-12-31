"""Single pixels that stand out: skewness of (grey - mean of the two neighbours), once with the neighbours above and below, once left and right, and the mean of the two; beyond 0.15 mm of the middle.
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


def number(path, a=None, far=None):
    a = load(path) if a is None else a
    k = (beyond(middle(a)) > 15 if far is None else far).copy()
    k[:6] = k[-6:] = False; k[:, :6] = k[:, -6:] = False
    out = []
    for axis in (0, 1):
        v = (a - (np.roll(a, 1, axis) + np.roll(a, -1, axis)) / 2)[k]
        out.append(((v - v.mean()) ** 3).mean() / v.std() ** 3)
    return (out[0] + out[1]) / 2


if __name__ == "__main__":
    for path in sys.argv[1:]:
        try:
            print(os.path.basename(path), f"{number(path):.5f}")
        except Exception as error:
            print(os.path.basename(path), "nan", type(error).__name__)
