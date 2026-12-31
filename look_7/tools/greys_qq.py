"""greys_qq.py SAVED_PATTERN NAME=PATTERN ... : the histogram of the greys of deep pictures against that of the saved scans: share of exact 0, the density of the greys (per mille a grey) in steps, and the grey that a version has where the saved scans have a given grey (equal shares below; mean over pictures of the shares below). env WHERE=field|middle|all (field: outside the dark middle of shape.py by 100 um and more)."""
import glob, os, sys
import numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from shape import ridges, middle_of, UP, UM
AG = ("good062", "good074", "good077", "good053", "good068"); WHERE = os.environ.get("WHERE", "field"); EDGE = [0, 1, 2, 4, 7, 11, 16, 24, 34, 48, 64, 84, 108, 136, 168, 204, 256]
def one(f):
    b = np.asarray(Image.open(f).convert("L"))
    if WHERE == "all": z = np.ones(b.shape, bool)
    else: k, t = ridges(nd.gaussian_filter(nd.zoom(b.astype(float), UP, order=3, mode="nearest"), 0.6)); m = middle_of(k); q = (nd.distance_transform_edt(~m) - nd.distance_transform_edt(m))[::UP, ::UP] * UM; z = q > 100 if WHERE == "field" else q < -60
    return np.bincount(b[z], minlength=256) / z.sum() if z.sum() > 300 else None
def fam(pool, p): return np.array([h for h in pool.map(one, [f for f in sorted(glob.glob(p)) if not any(k in f for k in AG)], chunksize=2) if h is not None])
if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        R = fam(pool, sys.argv[1]); V = {a.split("=", 1)[0]: fam(pool, a.split("=", 1)[1]) for a in sys.argv[2:]}
    d = lambda H: np.array([1000 * H[:, a:b].sum(1) / (b - a) for a, b in zip(EDGE[:-1], EDGE[1:])]); r = d(R); print("greys".ljust(10) + "".join(f"{a}-{b - 1}".rjust(8) for a, b in zip(EDGE[:-1], EDGE[1:]))); print("saved".ljust(10) + "".join(f"{v:8.2f}" for v in r.mean(1))); print("  spread".ljust(10) + "".join(f"{v:8.2f}" for v in r.std(1)))
    for n, H in V.items(): m = d(H); print(n.ljust(10) + "".join(f"{v:8.2f}" for v in m.mean(1))); print("  off".ljust(10) + "".join(f"{v:+8.1f}" for v in (m.mean(1) - r.mean(1)) / r.std(1)))
    c = np.cumsum(R.mean(0)); at = [1, 3, 6, 10, 15, 22, 30, 40, 52, 66, 82, 100, 120, 145, 175]; print("\nsaved grey".ljust(11) + "".join(f"{g:7d}" for g in at))
    for n, H in V.items(): k = np.cumsum(H.mean(0)); print(n.ljust(10) + "".join(f"{np.interp(c[g], k, np.arange(256)):7.1f}" for g in at))
