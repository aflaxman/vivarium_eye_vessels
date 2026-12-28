"""rim_profile.py NAME=GLOB[,GLOB] ... : how the edge of the dark middle fades: by signed distance from it (below 0: inside), of
the greys divided by the mean far outside: the mean, the dark, middle and bright quantiles of the picture under a blur of 15 um, and
the share of places that are nearly black (below 0.25) and bright (above 1.8)."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from shape import zone
B = np.array([-0.4, -0.3, -0.2, -0.15, -0.1, -0.05, 0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.9])


def measure(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); valid = np.ones(im.shape, bool); valid[:36, :36] = False
    z = zone(im); d = (nd.distance_transform_edt(~z) - nd.distance_transform_edt(z)) * 0.01
    s = nd.gaussian_filter(im, 1.5) / im[(d > 0.4) & valid].mean(); out = []
    for a, b in zip(B[:-1], B[1:]):
        v = s[(d > a) & (d <= b) & valid]; out.append([v.mean(), *np.percentile(v, [25, 50, 90]), (v < 0.25).mean(), (v > 1.8).mean()])
    return np.array(out)


sets = []
for a in sys.argv[1:]:
    n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, np.mean([measure(p) for p in files], 0)))
for i, what in enumerate(("mean", "q25", "median", "q90", "black", "bright")):
    print(what); print("      mm     " + "".join(f"{x:7.2f}" for x in B[:-1]))
    for n, m in sets: print(f"  {n[:10]:10s} " + "".join(f"{x:7.2f}" for x in m[:, i]))
