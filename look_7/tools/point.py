"""point.py PATTERN[:KEYS] ... : how the lines of the deep bed of a network lie to the nearest foot of a collecting venule: mean of cos 2(course - way to the foot), by length, in rings about the feet (um); number of feet in the field; and the share of the ring's sectors (of 12) that hold a line pointing to it within 25 degrees."""
import glob, pickle, sys, numpy as np
sys.path.insert(0, "SCRATCH/wt/src")
from scipy.spatial import cKDTree
from vivarium_eye_vessels.retina import interchange as ix
R = [(30, 70), (70, 120), (120, 180), (180, 250), (250, 330), (330, 420)]


def one(f):
    nd, sg, meta, grid = pickle.load(open(f, "rb")); cx, cy = meta["field"]["centre"]; x, y = nd["x"].to_numpy(), nd["y"].to_numpy(); a, b = (nd.index.get_indexer(sg[c].to_numpy()) for c in ("a", "b")); role, bed, kind = (sg[c].to_numpy() for c in ("role", "bed", "kind"))
    ven = ix.ROLES.index("venule") if "venule" in ix.ROLES else 5; of = np.zeros(len(nd), bool); of[a[role == ven]] = of[b[role == ven]] = True; in3 = np.zeros(len(nd), bool); in3[a[bed == 3]] = in3[b[bed == 3]] = True
    feet = np.flatnonzero(of & in3); feet = feet[(np.abs(x[feet] - cx) < 1.5) & (np.abs(y[feet] - cy) < 1.5)]; m = (bed == 3) & (role == 7); mx, my = (x[a[m]] + x[b[m]]) / 2, (y[a[m]] + y[b[m]]) / 2; dx, dy = x[b[m]] - x[a[m]], y[b[m]] - y[a[m]]; L = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    d, k = cKDTree(np.c_[x[feet], y[feet]]).query(np.c_[mx, my]); phi = np.arctan2(my - y[feet][k], mx - x[feet][k]); c = np.cos(2 * (th - phi)); out = [len(feet)]; sect = ((phi + np.pi) / (2 * np.pi) * 12).astype(int) % 12
    for lo, hi in R: z = (d * 1000 >= lo) & (d * 1000 < hi); out.append(np.average(c[z], weights=L[z]))
    z = (d * 1000 >= 120) & (d * 1000 < 250) & (c > np.cos(np.radians(50))); w = np.zeros((len(feet), 12)); np.add.at(w, (k[z], sect[z]), L[z]); out.append((w > 0.05).mean())
    return out


for a in sys.argv[1:]:
    fs = sorted(glob.glob(a)); v = np.array([one(f) for f in fs]); print(f"{a.split('/')[-2]:12s} {len(fs)} feet {v[:, 0].mean():5.1f} | " + " ".join(f"{lo}-{hi}: {x:5.3f}" for (lo, hi), x in zip(R, v[:, 1:7].mean(0))) + f" | sectors {v[:, 7].mean():.2f}")
