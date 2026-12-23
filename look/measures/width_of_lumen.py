"""What width a vessel has in the picture for its lumen. python width_of_lumen.py NET.pkl PICTURE"""
import pickle, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, grey, reference
Z = 4
nodes, seg, meta, grid = pickle.load(open(sys.argv[1], "rb"))
m = at_the_tissue(grey(sys.argv[2]), reference).astype(float)
big = np.clip(ndimage.zoom(m, Z, order=3, grid_mode=True, mode="nearest"), 0, 255)
on = ndimage.gaussian_filter(big, 0.6 * Z) > 125
e = ndimage.maximum_filter(ndimage.distance_transform_edt(on), size=9) * 2 * 10.0 / Z
xy = nodes[["x", "y"]].to_numpy(); s = seg[seg.role.isin((0, 1, 2, 3))]
mid = 0.5 * (xy[s.a.to_numpy()] + xy[s.b.to_numpy()]); um = 2000 * s.radius.to_numpy()
i = ((1.5 - mid[:, 1]) * 100 * Z).astype(int); j = ((mid[:, 0] + 1.5) * 100 * Z).astype(int)
ok = (i > 20) & (i < 1180) & (j > 20) & (j < 1180)
w = np.full(len(s), np.nan); w[ok] = e[i[ok], j[ok]]
for lo, hi in ((8, 10), (10, 12), (12, 14), (14, 16), (16, 18), (18, 20), (20, 23), (23, 26), (26, 30), (30, 35), (35, 42), (42, 60)):
    q = ok & (um >= lo) & (um < hi)
    if q.sum() > 5:
        print(f"lumen {lo:3d}-{hi:3d} um: width in the picture {np.median(w[q]):5.1f} (quartiles {np.percentile(w[q], 25):5.1f} {np.percentile(w[q], 75):5.1f}), {q.sum()} pieces")
