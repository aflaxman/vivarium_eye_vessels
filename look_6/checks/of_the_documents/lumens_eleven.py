"""lumens_eleven.py FOLDER: what docs/model.md, 12.15, says of the lumens of the beds of the fields of 3 mm at the fovea,
read on FOLDER/net_EYE.pkl (rows_now.py build). In the field proper, by length, by the label of the bed and the role."""
import glob, math, pickle, re, sys
import numpy as np
from vivarium_eye_vessels.retina import interchange as ic

R = ic.ROLES
print({k: v for k, v in R.items()} if hasattr(R, "items") else R)


def share(w, of):
    return float(w[of].sum() / w.sum())


def half(v, w):
    k = np.argsort(v); c = np.cumsum(w[k]); return float(v[k][np.searchsorted(c, 0.5 * c[-1])])


rows = {}
for p in sorted(glob.glob(sys.argv[1] + "/net_*.pkl"), key=lambda p: int(re.findall(r"net_(\d+)", p)[0])):
    e = int(re.findall(r"net_(\d+)", p)[0]); nd, sg, meta, grid = pickle.load(open(p, "rb"))
    cx, cy = meta["field"]["centre"]; h = meta["field"]["side_mm"] / 2 if "side_mm" in meta["field"] else 1.5
    x, y, z = (nd[k].to_numpy() for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]) - cx, 0.5 * (y[a] + y[b]) - cy
    long = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    own = (np.abs(mx) <= h) & (np.abs(my) <= h); wide = 2000 * sg["radius"].to_numpy(); bed, role, kind = (sg[k].to_numpy() for k in ("bed", "role", "kind"))
    out = {}
    for name, n in (("superficial", 1), ("intermediate", 2), ("deep", 3)):
        for what, of in (("capillaries", kind == 3), ("all", role >= 0)):
            k = own & (bed == n) & of
            v, w = wide[k], long[k]
            out[name, what] = (half(v, w), share(w, v < 3.0 + 1e-6), share(w, v > 12.0 - 1e-6), share(w, v < 3.0 - 1e-6), float(v.min()), float(v.max()))
    # the intermediate bed nearer to the fovea than the innermost piece of the deep bed in the same sector of ten degrees
    far, sector = np.hypot(0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])), np.floor(np.degrees(np.arctan2(y[a] + y[b], x[a] + x[b])) / 10).astype(int) + 18
    least = np.full(37, np.inf); d = bed == 3; np.minimum.at(least, sector[d], far[d])
    m = (bed == 2) & (far < least[sector]); out["inside"] = float(long[m].sum())
    rows[e] = out
for key in next(iter(rows.values())):
    v = np.array([np.atleast_1d(rows[e][key]) for e in rows])
    print(str(key).ljust(34), " | ".join(f"{np.median(c):.3f} ({c.min():.3f} to {c.max():.3f})" for c in v.T))
print("columns: half of the length is wider than, share at 3 um or below, share at 12, share below 3, thinnest, widest; eyes", list(rows))
