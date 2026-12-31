"""rim_dots.py NAME=PATTERN ... : bright dots and free ends of deep pictures by the distance from the outline of the dark middle (shape.middle_of; negative = inside). Dots: local maxima under a Gaussian of 0.7 px whose two curvatures are alike (the weaker at least 0.45 of the stronger) and whose grey is at least 1.15 times the median grey of the crests within 15 px;
per mm2. Beside it the mean grey of the ring over that of the field farther than 500 um, the share of the ring that is a crest, and which way the crests run there: mean of cos 2(angle to the outline's normal) (+1 radial, -1 along the rim), weighted by strength. /opt/vml -I, env JOBS."""
import glob, os, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from shape import ridges, middle_of, UP, UM
AGAIN = ("good062", "good074", "good077", "good053", "good068"); B = ((-90, -30), (-30, 20), (20, 70), (70, 130), (130, 200), (200, 300), (300, 500), (500, 1500))
def one(f):
    b = np.asarray(Image.open(f).convert("L"), float); k, t = ridges(nd.gaussian_filter(nd.zoom(b, UP, order=3, mode="nearest"), 0.6)); m = middle_of(k)
    if m.sum() < 4000: return None
    q = (nd.distance_transform_edt(~m) - nd.distance_transform_edt(m))[::UP, ::UP] * UM; g = nd.gaussian_filter(b, .7); H = [nd.gaussian_filter(b, 1.0, order=o) for o in ((0, 2), (2, 0), (1, 1))]; r = np.hypot((H[0] - H[1]) / 2, H[2]); s = (H[0] + H[1]) / 2; hi, lo = -(s - r), -(s + r)  # hi: the stronger curvature downwards
    top = (g == nd.maximum_filter(g, 3)) & (lo > .45 * hi) & (hi > 0); crest = (hi > 0) & (g > 0) & (hi > 1.0) & (np.abs(lo) < .45 * hi); med = np.where(crest, g, np.nan)
    # median crest grey about a place: mean of crest greys within 15 px (fast), good enough as a level
    lev = nd.uniform_filter(np.where(crest, g, 0.0), 31) / np.maximum(nd.uniform_filter(crest.astype(float), 31), 1e-6); dots = top & (g > 1.15 * lev) & (lev > 0)
    th = .5 * np.arctan2(2 * H[2], H[0] - H[1]); along = th + np.pi / 2  # th: direction of the strongest curvature's axis (across the ridge is where curvature is most negative)
    # direction across the ridge = eigenvector of the most negative curvature
    ex = np.where(True, .5 * np.arctan2(2 * H[2], H[0] - H[1]), 0) + np.pi / 2; run = ex + np.pi / 2; dq = nd.gaussian_filter(q, 4); ny, nx = np.gradient(dq); nrm = np.arctan2(ny, nx); c2 = np.cos(2 * (run - nrm)); far = b[q > 500].mean(); out = {}
    for lo_, hi_ in B: z = (q > lo_) & (q <= hi_); a = z.sum() * 1e-4; w = np.where(crest & z, hi, 0); out[f"dots at {lo_} to {hi_}"] = dots[z].sum() / a; out[f"grey at {lo_} to {hi_}"] = b[z].mean() / far; out[f"crest at {lo_} to {hi_}"] = crest[z].mean(); out[f"radial at {lo_} to {hi_}"] = (w * c2).sum() / max(w.sum(), 1e-9)
    return out
if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, p = a.split("=", 1); fam[n] = [r for r in pool.map(one, [f for f in sorted(glob.glob(p)) if not any(g in f for g in AGAIN)], chunksize=2) if r]
    names = list(fam); print("".ljust(26) + "".join(f"{n} {len(fam[n])}".rjust(22) for n in names))
    for k in sorted(fam[names[0]][0], key=lambda k: (k.split()[0], float(k.split()[2]))):
        base = np.array([r[k] for r in fam[names[0]]]); m = np.median(base); sd = 1.4826 * np.median(abs(base - m)) + 1e-9; line = k.ljust(26) + f"{m:.3g} ({sd:.2g})".rjust(22)
        for n in names[1:]: v = np.array([r[k] for r in fam[n]]); c = np.median(v); line += f"{c:.3g} ({(c - m) / sd:+.1f}, {1.4826 * np.median(abs(v - c)) / sd:.1f})".rjust(22)
        print(line)
