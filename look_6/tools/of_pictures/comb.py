"""comb.py NAME=GLOB[,GLOB] ... : are neighbouring lines parallel? The orientation of the lines (from the second derivatives of the
picture under a bell of 12 um) weighted by how strong a line is there; the mean of cos 2(a - b) for two places, one so far (um) beside
or along the line of the other: 1 parallel, 0 no relation. For the ring (0.05 to 0.5 mm outside the dark middle) and farther out.
And how the strength of a line goes on along it: correlation of the strength at the place and so far along the line."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from shape import zone
LAGS = (3, 5, 7, 10, 14, 20, 30)


def lines(im, s=1.2):
    xx, yy, xy = (nd.gaussian_filter(im, s, order=o) for o in ((0, 2), (2, 0), (1, 1)))
    root = np.hypot(0.5 * (xx - yy), xy); low = 0.5 * (xx + yy) - root
    angle = 0.5 * np.arctan2(2 * xy, xx - yy)  # direction of the greatest second derivative; the line runs along the other
    # the most negative curvature is across a bright line: its direction
    across = angle + np.pi / 2
    return np.maximum(-low, 0.0), across + np.pi / 2  # strength, direction along the line


def measure(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); valid = np.ones(im.shape, bool); valid[:40, :40] = False
    d = (nd.distance_transform_edt(~zone(im))) * 0.01
    im = im / im[(d > 0.4) & valid].mean(); w, t = lines(im); w = np.sqrt(w)
    c2, s2 = w * np.cos(2 * t), w * np.sin(2 * t); out = []
    i, j = np.indices(im.shape); ridge = w > np.percentile(w[(d > 0.05) & valid], 80)
    for low, high in ((0.05, 0.5), (0.5, 3.0)):
        on = ridge & valid & (d > low) & (d <= high)
        a, b, ang = i[on], j[on], t[on]
        for beside in (True, False):
            dx, dy = (-np.sin(ang), np.cos(ang)) if beside else (np.cos(ang), np.sin(ang))
            for lag in LAGS:
                num = den = 0.0; q = []
                for sign in (1, -1):
                    at = [a + sign * lag * dy, b + sign * lag * dx]
                    ok = (at[0] > 1) & (at[0] < 298) & (at[1] > 1) & (at[1] < 298)
                    C, S = (nd.map_coordinates(v, at, order=1) for v in (c2, s2))
                    num += (w[on] * (np.cos(2 * ang) * C + np.sin(2 * ang) * S))[ok].sum()
                    W = nd.map_coordinates(w, at, order=1); den += (w[on] * W)[ok].sum()
                out.append(num / den)
    return np.array(out)


sets = []
for a in sys.argv[1:]:
    n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, np.array([measure(p) for p in files])))
k = 0
for zone_ in ("ring", "outer"):
    for what in ("beside", "along"):
        print(f"{zone_} {what:7s}" + "".join(f"{10 * l:7d}" for l in LAGS))
        for n, m in sets:
            v = m[:, k:k + len(LAGS)]; print(f"   {n:9s}" + "".join(f"{x:7.3f}" for x in v.mean(0)) + ("   sd " + "".join(f"{x:6.3f}" for x in v.std(0, ddof=1)) if n == sets[0][0] else ""))
        k += len(LAGS)
