"""sharp_patches.py NAME=PATTERN ... : how much sharpness, contrast and ground differ from place to place within one picture of 3 mm (1024 or 1024/k px),
outside .75 mm of the middle and 50 um from the border. Bands are differences of bells; energies are read about a place with a bell of 90 um. For every picture:
the spread (sd over the field) of log(fine/middle) = sharpness, of log(middle/coarse), of log energy = contrast, of the low grey (20th centile about a place) and the
correlation of these fields at 300 um. env JOBS."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd


def read(f):
    a = np.asarray(Image.open(f).convert("L"), float); u = 3000.0 / a.shape[0]; g = lambda s, x=a: nd.gaussian_filter(x, s / u, mode="reflect")
    b = {n: g(lo) - g(hi) for n, lo, hi in (("fine", 4, 8), ("middle", 9, 18), ("coarse", 20, 40))}; e = {n: np.log(g(90, v * v) + 1e-3) for n, v in b.items()}
    y, x = (np.mgrid[: a.shape[0], : a.shape[1]] + 0.5) * u / 1000 - 1.5; keep = (np.hypot(x, y) > 0.75) & (np.maximum(abs(x), abs(y)) < 1.45); step = max(int(30 / u), 1)
    small = a[:: 2, :: 2]; low = nd.percentile_filter(nd.gaussian_filter(small, 4 / u / 2), 20, size=int(150 / u / 2)); low = np.kron(low, np.ones((2, 2)))[: a.shape[0], : a.shape[1]]
    fields = {"sharp": e["fine"] - e["middle"], "form": e["middle"] - e["coarse"], "contrast": e["middle"], "ground": low, "mean": g(90)}
    out = {}
    for n, f_ in fields.items():
        v = np.where(keep, f_ - f_[keep].mean(), 0.0); out[n + " sd"] = float(np.std(f_[keep])); d = int(300 / u); num = [(v[:, d:] * v[:, :-d])[keep[:, d:] & keep[:, :-d]].mean(), (v[d:] * v[:-d])[keep[d:] & keep[:-d]].mean()]; out[n + " r300"] = float(np.mean(num) / (v[keep] ** 2).mean())
    F = {n: f_[keep][:: 97] for n, f_ in fields.items()}; out["sharp x contrast"] = float(np.corrcoef(F["sharp"], F["contrast"])[0, 1]); out["mean x contrast"] = float(np.corrcoef(F["mean"], F["contrast"])[0, 1]); out["mean x ground"] = float(np.corrcoef(F["mean"], F["ground"])[0, 1]); out["sharp mean"] = float(fields["sharp"][keep].mean()); out["ground mean"] = float(low[keep].mean())
    return out


if __name__ == "__main__":
    sets = {a.split("=")[0]: sorted(glob.glob(a.split("=")[1])) for a in sys.argv[1:]}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: got = {n: pool.map(read, f) for n, f in sets.items()}
    first = next(iter(got)); print(f"{'':18s}" + "".join(f"{n[:12]:>16s}" for n in got))
    for k in got[first][0]:
        r = np.array([g[k] for g in got[first]]); line = f"{k:18s}{r.mean():8.3f} ({r.std():.3f})"
        for n in list(got)[1:]: v = np.array([g[k] for g in got[n]]); line += f"{v.mean():9.3f} {(v.mean() - r.mean()) / r.std():+6.1f}"
        print(line)
