"""How far the fine vessels run side by side, and how they are joined, away from larger vessels: python combed.py KIND=PIC ...
Coherence of the direction (0 none, 1 all one way) over Gaussian windows of 20, 40, 80 and 120 um; how the direction of two bright places goes together (mean cos of twice the angle between) at 30-50, 50-80, 80-120, 120-200 um ALONG the first one's way and ACROSS it;
of the skeleton of the fine net: joins a mm, ends a mm, length of the pieces between."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from larger import G, REF, at_the_tissue, middle_of
Z, UM = 3, 10 / 3


def ground(raw):
    p = at_the_tissue(raw, REF).astype(float); m, _, _ = middle_of(p); m = nd.zoom(m.astype(float), 300 / m.shape[0], order=1) > 0.5; soft = nd.gaussian_filter(p, 1.0); wide = nd.binary_opening(soft > 150, structure=np.ones((3, 3))); lab, n = nd.label(wide); size = np.bincount(lab.ravel()); wide &= size[lab] > 25; ok = ~nd.binary_dilation(m, iterations=10) & ~nd.binary_dilation(wide, iterations=3); ok[:6] = ok[-6:] = ok[:, :6] = ok[:, -6:] = False; return p, ok


def combed(raw):
    p, ok = ground(raw); q = nd.zoom(p, Z, order=3); o = nd.zoom(ok.astype(float), Z, order=0) > 0.5; s = nd.gaussian_filter(q, 1.2 * Z / 2); gy, gx = np.gradient(s); w = o.astype(float); out = []
    for um in (20, 40, 80, 120):
        f = lambda a: nd.gaussian_filter(a * w, um / UM); a, b, c = f(gx * gx), f(gy * gy), f(gx * gy); coh = np.sqrt((a - b) ** 2 + 4 * c * c) / (a + b + 1e-9); k = o & (nd.gaussian_filter(w, um / UM) > 0.6); out.append(float(coh[k].mean()))
    f = lambda a: nd.gaussian_filter(a, 12 / UM); a, b, c = f(gx * gx), f(gy * gy), f(gx * gy); way = 0.5 * np.arctan2(2 * c, a - b) + np.pi / 2; sk = skeletonize((s > 85) & o); ys, xs = np.nonzero(sk); rng = np.random.default_rng(3); pick = rng.permutation(len(ys))[:6000]; ys, xs = ys[pick], xs[pick]; t = way[ys, xs]; near = {}
    for name, turn in (("along", 0.0), ("across", np.pi / 2)):
        for lo, hi in ((30, 50), (50, 80), (80, 120), (120, 200)):
            v = []
            for d in np.linspace(lo, hi, 4):
                for sign in (1, -1):
                    y2, x2 = np.rint(ys + sign * np.sin(t + turn) * d / UM).astype(int), np.rint(xs + sign * np.cos(t + turn) * d / UM).astype(int); g = (y2 >= 0) & (x2 >= 0) & (y2 < q.shape[0]) & (x2 < q.shape[1]); g[g] &= o[y2[g], x2[g]]; v.append(np.cos(2 * (way[y2[g], x2[g]] - t[g])))
            near[name, lo] = float(np.concatenate(v).mean())
    nb = nd.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") * sk - sk; joints = nd.label(sk & (nb >= 3), np.ones((3, 3)))[1]; ends = int((sk & (nb == 1)).sum()); mm = sk.sum() * UM * 1.12 / 1000
    return out + [near["along", d] for d in (30, 50, 80, 120)] + [near["across", d] for d in (30, 50, 80, 120)] + [joints / mm, ends / mm, mm / (o.sum() * UM**2 / 1e6)]


if __name__ == "__main__":
    kinds = {}; print(f"{'':12s} coherence 20 40 80 120 um      | along 30-50 50-80 80-120 120-200 | across the same                | joins ends a mm, mm a mm2")
    show = lambda v: " ".join(f"{a:.3f}" for a in v[:4]) + "  | " + " ".join(f"{a:6.3f}" for a in v[4:8]) + "  | " + " ".join(f"{a:6.3f}" for a in v[8:12]) + f" | {v[12]:.2f} {v[13]:.2f} {v[14]:.1f}"
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = combed(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:12s} " + show(v), flush=True)
    for k, v in kinds.items():
        if len(v) > 1: print(f"MEAN {k:7s} " + show(np.mean(v, 0))); print(f"  sd {k:7s} " + show(np.std(v, 0, ddof=1)))
