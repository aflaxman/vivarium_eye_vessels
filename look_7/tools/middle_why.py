"""middle_why.py NAME=DEEP_PATTERN,SUPERFICIAL_PATTERN:KEYS ... : on what the grain of the deep dark middle hangs. In every eye, over the pixels more than 30 um inside the rim of the deep middle: ordinary least squares of the deep grey (over the median grey of its lines), and of being black, on the superficial picture at the pixel, its Gaussian means of 30 and 100 um, the distance from the rim (mm) and its square, and the distance to the centre of the superficial middle; medians over the eyes of each coefficient alone (one at a time) and together, with the share of the variance that is explained, of pixel values and of values averaged over 60 um."""
import glob, os, sys, warnings; warnings.filterwarnings("ignore")
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np, scipy.ndimage as nd
from multiprocessing import Pool
from shape import UP, UM
from middle_profile import middle


def one(job):
    name, key, deep, up = job; a, dark, line = middle(deep); b, dark_b, line_b = middle(up); size = a.shape[0]; pick = (np.arange(size) * UP + UP // 2).astype(int)
    d = (nd.distance_transform_edt(dark) * UM)[np.ix_(pick, pick)] / 1000; m = d > 0.03; r, c = nd.center_of_mass(dark_b[np.ix_(pick, pick)]); yy, xx = np.mgrid[:size, :size]; C = np.hypot(yy - r, xx - c) / 100
    v = a / line; k = (a < 0.5).astype(float); u = np.minimum(b / line_b, 1.5); u3, u10 = nd.gaussian_filter(u, 3), nd.gaussian_filter(u, 10); s = m.astype(float); w = nd.gaussian_filter(s, 6)
    X = {"upper pixel": u, "upper 30 um": u3, "upper 100 um": u10, "from rim": np.minimum(d, .35), "to centre": C}; out = {}
    for what, y in (("grey", v), ("black", k)):
        ys = nd.gaussian_filter(y * s, 6) / np.maximum(w, 1e-9)
        for scale, t in (("pixel", y), ("60 um", ys)):
            yy_ = t[m] - t[m].mean()
            for sets in (("upper pixel",), ("upper 30 um",), ("upper 100 um",), ("from rim",), ("to centre",), ("upper 100 um", "from rim"), ("upper 100 um", "to centre"), ("from rim", "to centre"), ("upper pixel", "upper 30 um", "upper 100 um", "from rim", "to centre")):
                M = np.column_stack([X[q][m] - X[q][m].mean() for q in sets]); co, *_ = np.linalg.lstsq(M, yy_, rcond=None); res = yy_ - M @ co; out[(what, scale, sets)] = (1 - (res**2).sum() / (yy_**2).sum(), *co)
    return name, out


if __name__ == "__main__":
    jobs = []
    for a in sys.argv[1:]:
        name, rest = a.split("=", 1); pats, keys = rest.rsplit(":", 1); deep, up = pats.split(",")
        keys = [os.path.basename(f)[:7] for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png"))] if keys == "all" else keys.split(",")
        jobs += [(name, k, deep.replace("*", k), up.replace("*", k)) for k in keys]
    with Pool(int(os.environ.get("JOBS", 3))) as p: R = p.map(one, jobs, chunksize=2)
    for name in dict.fromkeys(n for n, _ in R):
        q = [o for n, o in R if n == name]; print(f"\n{name} ({len(q)} eyes): explained share, coefficients")
        for key in q[0]:
            v = np.array([o[key] for o in q]); print(f"{key[0]:6s}{key[1]:7s} {' + '.join(key[2]):70s} {np.median(v[:, 0]):6.3f}  " + "  ".join(f"{x:+.3f} ({(np.sign(y) == np.sign(x)).mean():.2f})" for x, y in zip(np.median(v[:, 1:], 0), v[:, 1:].T)))
