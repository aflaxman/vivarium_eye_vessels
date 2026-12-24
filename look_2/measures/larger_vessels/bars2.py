import sys
sys.path.insert(0, "/dev/shm/look2/src_b")
import numpy as np
from vivarium_eye_vessels.octa import surfaces
from vivarium_eye_vessels.retina import interchange
print({k: v for k, v in vars(interchange).items() if "ROLE" in k and not callable(v)})
for e, places in ((104, ((45, 65), (18, 140), (88, 32))), (119, ((290, 195), (17, 220), (292, 150)))):
    nd, sg, meta, grid = interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); s = surfaces.from_layer_grid(grid)
    x, y, z = nd["x"].to_numpy(), nd["y"].to_numpy(), 1000 * nd["depth"].to_numpy(); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mz = (0.5 * (v[a] + v[b]) for v in (x, y, z)); d = 2000 * sg["radius"].to_numpy()
    row, col = 100 * (1.5 - my), 100 * (mx + 1.5); inside = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5); top = np.full(len(mx), np.nan); top[inside] = s.boundary("ZEISS_IPL", mx[inside], my[inside])
    ang = np.degrees(np.arctan2(y[b] - y[a], x[b] - x[a])) % 180; L = np.hypot(x[b] - x[a], y[b] - y[a])
    for r, c in places:
        w = inside & (np.abs(row - r) < 5) & (np.abs(col - c) < 12) & (mz > top - 20)
        print("eye", e, "at", (r, c), "pieces", w.sum())
        for (ro, be, ki), n in sorted(((k, 1000 * L[w & (sg["role"] == k[0]).to_numpy() & (sg["bed"] == k[1]).to_numpy() & (sg["kind"] == k[2]).to_numpy()].sum()) for k in {tuple(int(v) for v in t) for t in sg.loc[w, ["role", "bed", "kind"]].to_numpy()}), key=lambda t: -t[1]):
            q = w & (sg["role"] == ro).to_numpy() & (sg["bed"] == be).to_numpy() & (sg["kind"] == ki).to_numpy(); print(f"    role {ro} bed {be} kind {ki}: {n:.0f} um, lumen {np.median(d[q]):.1f} most {d[q].max():.1f}, depth {np.median(mz[q]):.0f} top {np.median(top[q]):.0f}, length within 15 deg of the rows {1000 * L[q & ((ang < 15) | (ang > 165))].sum():.0f}")
