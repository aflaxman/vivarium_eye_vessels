"""(second agent) Where is a bare tip of a drawn vessel in the field proper of a saved network, and what stands near it in another network of the same field?
    python jc_baretip.py PREFIX [OTHER_PREFIX]"""
import json, sys
import numpy as np, pandas as pd
def load(p):
    n, s = pd.read_parquet(p + "_nodes.parquet"), pd.read_parquet(p + "_segments.parquet")
    return n, s, json.load(open(p + ".json"))
n, s, m = load(sys.argv[1])
f = m["field"]; cx, cy = f["centre"]; half = f["side"] / 2
x, y = n["x"].to_numpy(), n["y"].to_numpy()
a, b, role = s["a"].to_numpy(), s["b"].to_numpy(), s["role"].to_numpy()
drawn = role == 0
deg_drawn = np.bincount(np.r_[a[drawn], b[drawn]], minlength=len(n))
deg_other = np.bincount(np.r_[a[~drawn], b[~drawn]], minlength=len(n))
tip = (deg_drawn == 1) & (deg_other == 0) & (np.abs(x - cx) <= half) & (np.abs(y - cy) <= half)
for i in np.flatnonzero(tip):
    k = np.flatnonzero(drawn & ((a == i) | (b == i)))[0]
    print("bare tip at", round(float(x[i]), 4), round(float(y[i]), 4), "depth", round(float(n['depth'].to_numpy()[i]), 4), "kind", int(s["kind"].to_numpy()[k]), "lumen um", round(2000 * float(s["radius"].to_numpy()[k]), 1))
    for name, (nn, ss) in {"this": (n, s)}.items() if len(sys.argv) < 3 else {"this": (n, s), "other": load(sys.argv[2])[:2]}.items():
        xx, yy = nn["x"].to_numpy(), nn["y"].to_numpy()
        aa, bb = ss["a"].to_numpy(), ss["b"].to_numpy()
        mx, my = 0.5 * (xx[aa] + xx[bb]), 0.5 * (yy[aa] + yy[bb])
        d = np.hypot(mx - x[i], my - y[i])
        nd = ss["role"].to_numpy() != 0
        for reach in (0.02, 0.08, 0.18):
            sel = nd & (d <= reach)
            print("   ", name, "within", reach, "mm: pieces not drawn", int(sel.sum()), "by (bed, role):", dict(zip(*[v.tolist() for v in np.unique([f"{b_}/{r_}" for b_, r_ in zip(ss['bed'].to_numpy()[sel], ss['role'].to_numpy()[sel])], return_counts=True)])))
        at = np.flatnonzero((np.abs(xx - x[i]) < 1e-9) & (np.abs(yy - y[i]) < 1e-9))
        for j in at:
            sel = nd & ((aa == j) | (bb == j))
            print("   ", name, "pieces not drawn at the tip node:", [(int(b_), int(r_), int(k_)) for b_, r_, k_ in zip(ss['bed'].to_numpy()[sel], ss['role'].to_numpy()[sel], ss['kind'].to_numpy()[sel])])
print("bare tips in the field proper:", int(tip.sum()))
