"""How wide the dark middle of a deep picture is: the largest circle without a vessel about the middle (vessel: the picture under a Gaussian of 0.5 px over 0.35 of its plateau, specks of
fewer than 4 px gone; plateau: 99.5th percentile), radius in um for a field of 3 mm; the mean grey over the plateau by distance from that centre.  python deep_middle.py NAME=PICTURE ..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
rows = []
R = np.array([0, .2, .4, .6, .8, 1.0, 1.2, 1.4])
for g in sys.argv[1:]:
    n, path = g.split("=", 1); im = Image.open(path).convert("L"); im = im if im.size[0] <= 300 else im.resize((300, 300), Image.LANCZOS); p = np.asarray(im, float); w = p.shape[0]
    s = nd.gaussian_filter(p, 0.5); top = np.percentile(p, 99.5); m = s > 0.35 * top; lab, k = nd.label(m, np.ones((3, 3))); size = nd.sum(m, lab, np.arange(1, k + 1)); m = np.isin(lab, 1 + np.flatnonzero(size >= 4))
    d = nd.distance_transform_edt(~m); yy, xx = np.mgrid[:w, :w]; near = np.hypot(yy - w / 2, xx - w / 2) < 40; at = np.unravel_index(np.argmax(np.where(near, d, 0)), d.shape)
    r = np.hypot(yy - at[0], xx - at[1]) / 100; grey = [p[(r >= a) & (r < b)].mean() / top for a, b in zip(R[:-1], R[1:])]; dens = [m[(r >= a) & (r < b)].mean() for a, b in zip(R[:-1], R[1:])]
    rows.append([10 * d[at], top, *grey, *dens]); q = rows[-1]
    print(f"{n:12s} radius {q[0]:4.0f} um  plateau {q[1]:3.0f}  grey " + " ".join(f"{v:.2f}" for v in grey) + "  vessel " + " ".join(f"{v:.2f}" for v in dens))
rows = np.array(rows); print(f"median radius {np.median(rows[:, 0]):.0f}")
