"""Slow unevenness of the fine net of the upper picture: away from the larger vessels (20 um from their walls) and from the dark middle (100 um), the local mean grey and the local sd over a Gaussian of 60, 120 and 240 um: sd of their logs.
python slow.py NAME=PICTURE ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from larger import *
from larger import larger as trace
from core import core


def slow(raw):
    p = at_the_tissue(raw, REF).astype(float); m, _, _ = middle_of(p); m = nd.zoom(m.astype(float), 300 / m.shape[0], order=1) > 0.5; m = nd.binary_dilation(m, iterations=10); soft = nd.gaussian_filter(p, 1.0); wide = nd.binary_opening(soft > 165, structure=np.ones((3, 3))); wide = nd.binary_dilation(wide, iterations=3); ok = ~m & ~wide; out = []; keep = {}
    for s in (6.0, 12.0, 24.0):
        w = nd.gaussian_filter(ok.astype(float), s); f = lambda a: nd.gaussian_filter(np.where(ok, a, 0.0), s) / np.maximum(w, 1e-6); a = np.maximum(f(p), 1.0); v = np.sqrt(np.maximum(f(p**2) - a**2, 1e-6)); k = ok & (w > 0.35); keep[s] = (np.log(a[k]), np.log(v[k])); out += [keep[s][0].std(), keep[s][1].std()]
    return [out[0], out[2], out[4], out[1], out[3], out[5], float(p[ok].mean()), float(ok.mean())]


if __name__ == "__main__":
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = slow(G(path)); print(f"{n:14s} mean grey at 60, 120, 240 um {v[0]:.3f} {v[1]:.3f} {v[2]:.3f} | local sd {v[3]:.3f} {v[4]:.3f} {v[5]:.3f} | grey {v[6]:.0f}, share {v[7]:.2f}")
