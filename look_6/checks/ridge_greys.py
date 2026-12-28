"""ridge_greys.py FILES : how bright the ridges of pictures of the deep layer are: the grey of the pixels that are higher than their neighbours in some direction, by its percentiles over the median, the mean grey over 0.15 mm along a ridge, and both within 0.45 mm of the inner edge and farther out"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
print("file | ridge px | p10 p25 p50 p75 p90 p97 over the median | the same of the ridge smoothed along itself")
for f in sys.argv[1:]:
    im = np.asarray(Image.open(f).convert("L"), dtype=float)
    s = ndimage.gaussian_filter(im, 0.8)
    big = ndimage.gaussian_filter(im, 12)
    outside = big > 0.55 * np.median(big)
    outside &= ndimage.binary_erosion(np.ones(im.shape, bool), iterations=6)
    ridge = np.zeros(im.shape, bool)
    for a, b in (((0, 1), (0, -1)), ((1, 0), (-1, 0)), ((1, 1), (-1, -1)), ((1, -1), (-1, 1))):
        ridge |= (s > np.roll(s, a, (0, 1))) & (s > np.roll(s, b, (0, 1)))
    g = s[ridge & outside]
    # the mean of the ridge within 7 pixels, of the ridge's own piece
    w = ndimage.gaussian_filter((ridge & outside).astype(float), 3.0)
    along = ndimage.gaussian_filter(np.where(ridge & outside, s, 0.0), 3.0) / np.maximum(w, 1e-9)
    h = along[ridge & outside]
    p = lambda v: " ".join(f"{x:.2f}" for x in np.percentile(v, (10, 25, 50, 75, 90, 97)) / np.median(v))
    print("/".join(f.split("/")[-2:]), "|", len(g), f"{np.median(g):.0f}", "|", p(g), "|", p(h), "| sd of local mean", f"{(ndimage.gaussian_filter(im, 15)[outside]).std() / im[outside].mean():.3f}")
