"""Plain noise through the display of the camera and the size of a printed figure: which noise gives threads, which dots.  python grain_toy.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from skimage.measure import regionprops
from skimage.morphology import skeletonize
from numbers14 import as_print
UM = 10.0


def form_all(p):
    big = nd.zoom(p.astype(float), 4, order=3)[40:-40, 40:-40]; um = UM / 4; area = big.size * um**2 / 1e6; out = []
    for q in (70, 85):
        hot = big > np.percentile(big, q); lab, n = nd.label(hot); props = [r for r in regionprops(lab) if r.area * um**2 > 60]; a = np.array([r.area for r in props], float); asp = np.array([r.axis_major_length / max(r.axis_minor_length, 1) for r in props]); long = np.array([r.axis_major_length * um for r in props]); sk = skeletonize(hot).sum() * um * 1.12; out += [float((asp * a).sum() / a.sum()), sk / 1000 / area, float(hot.sum() * um**2 / sk), float(a[long > 40].sum() / a.sum())]
    g = p.astype(float); g = g[10:-10, 10:-10]; q = g - g.mean(); v = q.var(); cor = [float((q[:, :-k] * q[:, k:]).mean() / v) for k in (1, 2, 3)] + [float((q[:-k] * q[k:]).mean() / v) for k in (1, 2, 3)]; return out, cor, [float(x) for x in np.percentile(g, (50, 65, 80, 90, 97)) / g.mean()], float((g < 1.5).mean()), float(g.mean())


def shown(v, share=0.76, sigma=9.5 / 10.0, white=0.27, most=0.71, smooth=0.0):
    """The display: the held mean over sigma (px of 10 um) taken off, clipped, exported at 1024 and printed."""
    if smooth:
        v = nd.gaussian_filter(v, smooth, mode="wrap")
    low = nd.gaussian_filter(np.minimum(v, most), sigma, mode="wrap"); g = np.clip((v - share * low) / white, 0, 1); big = nd.zoom(g, 1024 / g.shape[0], order=1, mode="grid-wrap", grid_mode=True); return as_print(np.round(255 * np.clip(big, 0, 1)).astype(np.uint8))


def field(rng, fast, slow, n=300, k=1, family="normal"):
    x = np.stack([nd.gaussian_filter(rng.normal(size=(n, n)), (slow, fast), mode="wrap") for _ in range(k)]); x /= x.std(); return x.max(0)


if __name__ == "__main__":
    rng = np.random.default_rng(1); f = lambda v: " ".join(f"{x:6.2f}" for x in v); print("prints            2.21 14.83 20.37 .742 | 2.11 8.35 18.05 .48 || along .56 .04 -.04 across .43 -.05 -.015 || greys .40 .90 1.80 2.89 4.79 | black .40 mean 9")
    for name, kw, off, sc, sm in (("as h6", dict(fast=.75, slow=.57), .0173, .040, .58), ("white", dict(fast=.3, slow=.3), .05, .06, .58), ("white, high offset", dict(fast=.3, slow=.3), .15, .05, .58), ("h6, high offset", dict(fast=.75, slow=.57), .15, .035, .58), ("largest of 8", dict(fast=.75, slow=.57, k=8), .0, .035, .58), ("largest of 8, white", dict(fast=.3, slow=.3, k=8), .0, .05, .58)):
        v = np.maximum(off + sc * field(rng, **kw), 0); a, c, g, b, m = form_all(shown(v, smooth=sm)); print(f"{name:20s}", f(a[:4]), "|", f(a[4:]), "||", f(c), "||", f(g), f"{b:.2f} {m:.1f}")
