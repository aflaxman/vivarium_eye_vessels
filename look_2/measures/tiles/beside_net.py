"""What stands beside the larger vessels in the net itself: mm of vessel per mm2 of strip, by group and distance (um) from the wall of vessels of 25 um and more."""
import pickle, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
E = np.array([-60, 0, 5, 10, 15, 20, 25, 30, 40, 60, 90])
tot = {}
for e in sys.argv[1:]:
    nodes, seg, meta, _ = pickle.loads((HERE / "w9" / f"e{e}_net.pkl").read_bytes())
    xy = nodes[["x", "y"]].to_numpy(); a, b = xy[seg["a"]], xy[seg["b"]]; r = seg["radius"].to_numpy(); role = seg["role"].to_numpy(); bed = seg["bed"].to_numpy(); kind = seg["kind"].to_numpy()
    wide = (2000 * r >= 25) & np.isin(kind, [1, 2]); t = np.linspace(0, 1, 5)[:, None, None]
    p = (a[wide] + t * (b[wide] - a[wide])).reshape(-1, 2); rr = np.tile(r[wide], 5); tree = cKDTree(p)
    def off(q):
        d, k = tree.query(q, k=8); return ((d - rr[k]) * 1000).min(1)
    c = np.asarray(meta["field"]["centre"], float); h = 0.5 * meta["field"]["side"]
    inside = lambda q: (np.abs(q - c) < h).all(1) & (np.hypot(*q.T) > 0.5)
    g = np.stack(np.meshgrid(np.arange(c[0] - h, c[0] + h, 0.004), np.arange(c[1] - h, c[1] + h, 0.004)), -1).reshape(-1, 2); g = g[inside(g)]
    area = np.histogram(off(g), E)[0] * 0.004**2
    mid = 0.5 * (a + b); long = np.hypot(*(b - a).T); ok = inside(mid); d = off(mid)
    along = {}
    G = {"branches < 25 um": np.isin(kind, [1, 2]) & ~wide, "bed 0": (kind == 3) & (bed == 0), "bed 1": (kind == 3) & (bed == 1), "bed 2": (kind == 3) & (bed == 2), "bed 3": (kind == 3) & (bed == 3), "between": (kind == 3) & (bed == 4)}
    for n, s in G.items():
        q = s & ok; tot.setdefault(n, []).append(np.histogram(d[q], E, weights=long[q])[0] / np.maximum(area, 1e-9))
        tot.setdefault(n + ", far", []).append(long[q & (d > 90)].sum() / (inside(g).sum() * 0.004**2 - area.sum()))
print(f"{'mm per mm2 at um from the wall':32s}" + " ".join(f"{int(x):4d}-{int(y):<3d}" for x, y in zip(E[:-1], E[1:])) + "  > 90")
for n in list(tot):
    if not n.endswith("far"):
        print(f"{n:32s}" + " ".join(f"{v:8.1f}" for v in np.mean(tot[n], 0)) + f" {np.mean(tot[n + ', far']):6.1f}")
