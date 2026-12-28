"""kawai_axis.py : core.py on the cuts of the fifth picture, with how long the axis of either class is (core.py gives no number below 300 um) and how much of it lies in the corner of the letter A"""
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
import kawai_cuts
from core import Z, UM
print("cut".ljust(18), "class: length of the axis um, share of it at 250 and more, share of it in the corner of the letter, mean grey")
for n, c in kawai_cuts.CUTS.items():
    p = kawai_cuts.at_300(c()).astype(float); top = p.max(); p = p * (255. / max(p.max(), 1.)) if p.max() < 200 else p
    q = nd.zoom(p, Z, order=1); soft = nd.gaussian_filter(q, 1. * Z); body = nd.binary_closing(soft > .55 * 255, iterations=Z); half = nd.distance_transform_edt(body) * UM; line = skeletonize(body); k = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1; line &= ~nd.binary_dilation(line & (k >= 3), iterations=2 * Z)
    lab, m = nd.label(line, np.ones((3, 3))); size = np.bincount(lab.ravel()); line &= size[lab] * UM > 80; ys, xs = np.nonzero(line); wide = 2 * half[ys, xs]; g = q[ys, xs]; o = []
    for lo, hi in ((26, 36), (36, 200)):
        s = (wide >= lo) & (wide < hi); o.append(f"{lo}-{hi}: {s.sum() * UM:6.0f} {(g[s] >= 250).mean() if s.any() else np.nan:5.2f} {((ys[s] < 50 * Z) & (xs[s] < 35 * Z)).mean() if s.any() else np.nan:5.2f} {g[s].mean() if s.any() else np.nan:5.0f}")
    print(n.ljust(18), " | ".join(o), "| largest grey", top)
