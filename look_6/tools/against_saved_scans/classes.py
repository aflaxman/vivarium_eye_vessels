"""classes.py NAME=PATTERN[:KEYS] ... : how the greys of the lines of an upper picture (its crests, 0.2 mm and more from the dark middle) are spread about their median: the share of the length of lines by grey over the median, and the length of bright runs."""
import glob, sys, warnings
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import shape as S
warnings.filterwarnings("ignore"); B = (0, .5, .7, .85, 1.0, 1.15, 1.3, 1.45, 1.6, 1.8, 9)
def one(p):
    a = nd.zoom(np.asarray(Image.open(p).convert("L"), float), 2, order=3, mode="nearest"); k, t = S.ridges(nd.gaussian_filter(a, 0.6)); dark = S.middle_of(k); away = nd.distance_transform_edt(~dark) * 5; edge = np.zeros_like(dark); edge[12:-12, 12:-12] = True
    out = ~dark & (away > 200) & edge; sk, _ = S.lines_of(k, t, out); g = nd.gaussian_filter(a, .8); w = nd.gaussian_filter(sk.astype(float), 6); s = nd.gaussian_filter(np.where(sk, g, 0), 6) / np.maximum(w, 1e-9); m = np.median(g[sk & out]); v = g[sk & out] / m; u = s[sk & out] / m
    return list(np.histogram(v, B)[0] / len(v) * 100) + list(np.histogram(u, B)[0] / len(u) * 100)
print(" " * 10 + "   n   " + " ".join(f"{b:5.2f}-" for b in B[:-1]) + "  (greys of a line smoothed over 30 um: second block)")
R = {}
for a in sys.argv[1:]:
    name, _, rest = a.partition("="); pat, _, keys = rest.partition(":"); pre, _, post = pat.partition("*"); files = [pre + k + post for k in keys.split(",")] if keys else sorted(glob.glob(pat)); R[name] = v = np.array([one(p) for p in files]); n = len(B) - 1
    for part in (0, 1): print(f"{name:10s}{len(v):4d}   " + " ".join(f"{x:6.1f}" for x in np.median(v, 0)[part * n:(part + 1) * n]))
a, b = list(R.values())[:2]; s = np.maximum((np.percentile(a, 75, 0) - np.percentile(a, 25, 0)) / 1.349, 1e-9); z = (np.median(b, 0) - np.median(a, 0)) / s; print("second less first in robust SD of the first:"); n = len(B) - 1
for part in (0, 1): print(" " * 17 + " ".join(f"{x:+6.1f}" for x in z[part * n:(part + 1) * n]))
