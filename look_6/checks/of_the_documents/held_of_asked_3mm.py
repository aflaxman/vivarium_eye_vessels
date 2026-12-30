"""held_of_asked_3mm.py FOLDER : what the three beds of the fields of 3 mm at the fovea in FOLDER/net_EYE.pkl hold over what the layer model asks of them there."""
import glob, os, pickle, re, sys
import numpy as np
from vivarium_eye_vessels.retina import interchange, layers
rows = []
g = np.arange(-1.5, 1.5, 0.01) + 0.005
gx, gy = (v.ravel() for v in np.meshgrid(g, g))
r = np.hypot(gx, gy)
for path in sorted(glob.glob(sys.argv[1] + "/net_*.pkl"), key=lambda p: int(re.findall(r"net_(\d+)", p)[0])):
    seed = int(re.findall(r"net_(\d+)", path)[0])
    nodes, segments, meta, _ = pickle.loads(open(path, "rb").read())
    of = layers.Layers.of_seed(seed, {}, layers.SIDE_TREE_LAYERS)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b, bed, role = (segments[c].to_numpy() for c in ("a", "b", "bed", "role"))
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    here = (np.maximum(np.abs(mx), np.abs(my)) < 1.5) & ~np.isin(role, interchange.TREE_ROLES)
    long = np.hypot(x[a] - x[b], y[a] - y[b])
    out = np.hypot(mx, my)
    said = [seed]
    for k in (1, 2, 3):
        asked = of.bed_length(k, gx, gy)
        said += [asked.mean(), long[here & (bed == k)].sum() / 9.0]
        far = r >= 1.0
        said += [asked[far].sum() * 1e-4, long[here & (bed == k) & (out >= 1.0)].sum()]
    rows.append(said)
rows = np.array(rows)
for i, k in enumerate(("superficial", "intermediate", "deep")):
    asked, held, asked_far, held_far = rows[:, 1 + 4 * i : 5 + 4 * i].T
    q, f = held / asked, held_far / asked_far
    print(f"{k:13} asked {asked.mean():.1f} ({asked.min():.1f}-{asked.max():.1f})  held {held.mean():.1f} ({held.min():.1f}-{held.max():.1f})  held/asked {np.median(q):.2f} ({q.min():.2f}-{q.max():.2f})   farther than 1 mm {np.median(f):.2f} ({f.min():.2f}-{f.max():.2f})   of {len(rows)} eyes")
