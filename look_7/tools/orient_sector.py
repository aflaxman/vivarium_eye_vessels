"""orient_sector.py NAME=PATTERN ... : how much of the lines of a picture runs within 22.5 degrees of the horizontal, of the vertical and of the two slants (a quarter each where no direction is preferred), left and right of the fovea and above and below it; and the same by the direction of the finest structure tensor."""
import glob, os, sys, numpy as np
sys.path.insert(0, "SCRATCH/tools_real")
import shape as Z
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
SKIP = {"good062", "good074", "good077", "good053", "good068"}


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); a[:2] = a[2]; a[-2:] = a[-3]; a[:, :2] = a[:, 2:3]; a[:, -2:] = a[:, -3:-2]; b = nd.zoom(a, 2, order=3, mode="nearest"); Z.LENGTH = 15.0
    k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k); edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & edge; sk, q = Z.lines_of(k, t, out); th = Z.direction(sk); r, c = np.nonzero(sk & out); an = th[r, c]; y, x = r - 299.5, c - 299.5; side = np.abs(x) > np.abs(y); o = []
    for m in (np.ones(len(r), bool), side, ~side):
        n = m.sum(); d = np.degrees(an[m]) % 180; o += [np.mean((d < 22.5) | (d > 157.5)), np.mean(np.abs(d - 90) < 22.5), np.mean(np.abs(d - 45) <= 22.5), np.mean(np.abs(d - 135) <= 22.5)]
    return o


if __name__ == "__main__":
    print(f"{'':10s} whole field: flat steep slant slant | left and right of the fovea | above and below")
    for arg in sys.argv[1:]:
        n, p = arg.split("=", 1); F = [f for f in sorted(glob.glob(p)) if not any(s in f for s in SKIP)]
        with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: V = np.array(pool.map(one, F, chunksize=2))
        m, s = V.mean(0), V.std(0); print(f"{n:10s}" + " | ".join(" ".join(f"{a:.3f}" for a in m[i:i + 4]) for i in (0, 4, 8)) + "   spread " + " ".join(f"{a:.3f}" for a in s[:4]), len(F), flush=True)
