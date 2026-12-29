"""same_lines.py NETWORK.pkl : the package's rule of the lines (octa/uneven.py in mend) beside that of the trial (alonglines.py) on one network: the same partners, and how the shares are spread."""
import pickle, sys, time
S = "SCRATCH"
sys.path[:0] = [S + "/mend/src", S + "/next/diag"]
import numpy as np
np.seterr(all="raise")
import alonglines
from vivarium_eye_vessels.octa import uneven, presets
nd, sg, meta, grid = pickle.load(open(sys.argv[1], "rb"))
kind, bed, strand, a, b = (sg[k].to_numpy() for k in ("kind", "bed", "strand", "a", "b")); x, y = nd.x.to_numpy(float), nd.y.to_numpy(float)
some = np.flatnonzero(((kind == 3) & np.isin(bed, (2, 3))) | ((kind == 2) & (bed == 3)))
other, touch = alonglines.links_of(x, y, a[some], b[some], strand[some], bed[some])
old = np.where(other < 0, -1, 2 * other + touch).ravel()
t = time.time(); new = uneven.partners(x, y, a[some], b[some], strand[some], bed[some]); print("pieces", len(some), "of", len(sg), "partners in", round(time.time() - t, 3), "s; ends", len(new), "apart", int((old != new).sum()), "without", int((new < 0).sum()))
g = np.random.default_rng(1).normal(size=len(some)); long = 1000 * np.hypot(x[a[some]] - x[b[some]], y[a[some]] - y[b[some]])
one = alonglines.smooth_along(g, long, other, touch, 130.0); two = uneven.along_lines(g, long, new, 130.0); print("largest difference of the numbers along lines", np.abs(one - two).max(), "sd", two.std())
rule = presets.Uneven(capillaries=(0.1, 2.3), venules=(0.3, 1.5), along_um=130.0, patches=(0.55, 300.0))
t = time.time(); w = uneven.shares(nd, sg, meta["seed"], rule); print("shares in", round(time.time() - t, 3), "s; least", w.min(), "most", w.max(), "mean of the fine", w[some][kind[some] == 3].mean(), "of the venules", w[some][kind[some] == 2].mean())
u = 0.1 + 0.9 * np.random.default_rng(2).uniform(size=400000) ** 2.3; print("expected of the fine", u.mean() * (0.55 + 0.45 * 0.5), "of the venules", (0.3 + 0.7 / 2.5) * 0.775)
v = uneven.smooth_number(5, "veil", *np.meshgrid(np.linspace(-1.5, 1.5, 304), np.linspace(-1.5, 1.5, 304)), 350.0); print("smooth number mean", v.mean(), "sd", v.std(), "share below .35", (v < 0.35).mean())
