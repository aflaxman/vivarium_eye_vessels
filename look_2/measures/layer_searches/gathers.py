"""Points at which the threads of a deep picture run together: python gathers.py NAME=PICTURE ...
At every place: how far the threads 30 to 150 um about it point at it (mean over the threads, weighted by their brightness, of cos 2(direction - way to the place): 1 all of them, 0 none more than others), its highest places 0.2 mm apart and more, outside the dark middle: the 1st, 2nd, 3rd, 5th, 8th, 12th and 16th highest of a field, how many a mm2 lie above 0.30 and 0.40, and the brightness of the centre (30 um) of the first five over that of the tissue."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from deep_signs import G, middle


def gathers(p, lo=3.0, hi=15.0):
    s = nd.gaussian_filter(p, 0.8); gy, gx = np.gradient(s); a, b, c = (nd.gaussian_filter(v, 1.5) for v in (gx * gx, gy * gy, gx * gy)); turn = 0.5 * np.arctan2(2 * c, a - b) + np.pi / 2; aligned = np.hypot(a - b, 2 * c) / np.maximum(a + b, 1e-9); w = aligned * np.minimum(s / np.median(s[~middle(p)]), 4.0)
    r = np.arange(-18, 19); xx, yy = np.meshgrid(r, r); d = np.hypot(xx, yy); g = np.exp(-0.5 * ((d - 8.0) / 4.5) ** 2) * (d >= lo) * (d <= hi); phi = np.arctan2(yy, xx); k = g * np.exp(-2j * phi)
    field = w * np.exp(2j * turn); top = np.real(fftconvolve(field, k[::-1, ::-1], mode="same")); base = fftconvolve(w, g[::-1, ::-1], mode="same"); m = nd.gaussian_filter(top / np.maximum(base, 1e-6), 1.0)
    out = nd.distance_transform_edt(~middle(p)) > 8; edge = np.zeros_like(out); edge[8:-8, 8:-8] = True; edge[:45, :45] = False; ok = out & edge; peak = (m == nd.maximum_filter(m, size=21)) & ok; v = np.sort(m[peak])[::-1]; y, x = np.nonzero(peak); o = np.argsort(-m[y, x])[:5]; bright = nd.gaussian_filter(p, 1.5); area = ok.sum() * 1e-4
    return [float(v[i]) if i < len(v) else np.nan for i in (0, 1, 2, 4, 7, 11, 15)] + [float((v > 0.30).sum() / area), float((v > 0.40).sum() / area), float(np.mean([bright[y[i], x[i]] for i in o]) / p[ok].mean())]


if __name__ == "__main__":
    kinds = {}; print("ranks 1 2 3 5 8 12 16 | a mm2 above .30 .40 | centre brightness")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = gathers(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:16s}", np.array2string(np.array(v), precision=2, suppress_small=True))
    for k, v in kinds.items():
        print("MEAN", f"{k:8s}", np.array2string(np.mean(v, 0), precision=2, suppress_small=True)); print("  sd", f"{k:8s}", np.array2string(np.std(v, 0, ddof=1), precision=2, suppress_small=True))
