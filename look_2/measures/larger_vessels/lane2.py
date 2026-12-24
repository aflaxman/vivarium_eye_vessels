import sys
sys.path.insert(0, "/dev/shm/look2/src_b")
import numpy as np
from vivarium_eye_vessels.octa import surfaces
from vivarium_eye_vessels.retina import interchange
nd, sg, meta, grid = interchange.load("/dev/shm/forty/set/networks/e00119_ffovea_p6"); s = surfaces.from_layer_grid(grid); x, y, z = nd["x"].to_numpy(), nd["y"].to_numpy(), 1000 * nd["depth"].to_numpy()
a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mz = (0.5 * (v[a] + v[b]) for v in (x, y, z)); bed, role, dia = sg["bed"].to_numpy(), sg["role"].to_numpy(), 2000 * sg["radius"].to_numpy(); inside = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5)
wide = inside & (role <= 1) & (dia > 40); from scipy.spatial import cKDTree
t = cKDTree(np.c_[mx[wide], my[wide]]); q = inside & (bed == 3) & (role == 7) & (np.hypot(mx, my) > 0.9); d, i = t.query(np.c_[mx[q], my[q]]); top, bot = (s.boundary(n, mx[q], my[q]) for n in ("ZEISS_IPL", "ZEISS_OPL"))
for lo, hi in ((0, 20), (20, 40), (40, 70), (70, 120), (120, 300)):
    w = (d * 1000 >= lo) & (d * 1000 < hi); print(f"{lo:3d}-{hi:3d} um from the axis of a vessel over 40 um: {w.sum():5d} pieces, depth below the top of the slab {np.median((mz[q] - top)[w]):6.1f}, above its bottom {np.median((bot - mz[q])[w]):6.1f}, share below the bottom {np.mean((mz[q] > bot)[w]):.2f}; the wide vessel: depth {np.median(mz[wide][i[w]]):.0f} lumen {np.median(dia[wide][i[w]]):.0f}")
