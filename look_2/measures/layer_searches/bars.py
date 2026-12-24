"""What makes the short bright bars of a deep picture: the pieces of the network with the widest lumens inside the deep slab."""
import sys
sys.path.insert(0, "/dev/shm/look2/src_b")
import numpy as np
from vivarium_eye_vessels.octa import surfaces
from vivarium_eye_vessels.retina import interchange
for e in (104, 119):
    nd, sg, meta, grid = interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); s = surfaces.from_layer_grid(grid)
    x, y, z = nd["x"].to_numpy(), nd["y"].to_numpy(), 1000 * nd["depth"].to_numpy(); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mz = (0.5 * (v[a] + v[b]) for v in (x, y, z)); d = 2000 * sg["radius"].to_numpy()
    inside = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5); top = np.full(len(mx), np.nan); top[inside] = s.boundary("ZEISS_IPL", mx[inside], my[inside]); w = inside & (mz > top - 14) & (d > 9)
    print("eye", e, "pieces over 9 um in the deep slab:", w.sum(), " roles", dict(zip(*np.unique(sg["role"].to_numpy()[w], return_counts=True))), " beds", dict(zip(*np.unique(sg["bed"].to_numpy()[w], return_counts=True))), "kinds", dict(zip(*np.unique(sg["kind"].to_numpy()[w], return_counts=True))))
    ang = np.degrees(np.arctan2(y[b] - y[a], x[b] - x[a])) % 180; L = np.hypot(x[b] - x[a], y[b] - y[a])
    h = np.histogram(ang[w], np.linspace(0, 180, 13), weights=L[w])[0]; print("  length by direction (15 deg steps from the horizontal), um:", np.round(1000 * h).astype(int))
    for q in np.argsort(-d * w)[:12]:
        print(f"   piece at row {100 * (1.5 - my[q]):.0f} col {100 * (mx[q] + 1.5):.0f}: lumen {d[q]:.0f} depth {mz[q]:.0f} (top {top[q]:.0f}) role {sg['role'].iloc[q]} bed {sg['bed'].iloc[q]} kind {sg['kind'].iloc[q]} angle {ang[q]:.0f} length {1000 * L[q]:.0f}")
