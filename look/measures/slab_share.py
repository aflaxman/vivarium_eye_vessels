"""Where the vessels of a field lie in the superficial slab of a preset: the share of the way from its
top to its bottom, by bed, weighted by length.   python slab_share.py SETTINGS EYE ..."""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
import chain
from vivarium_eye_vessels.octa import presets, surfaces
s = json.load(open(sys.argv[1]))
for eye in sys.argv[2:]:
    nodes, seg, meta, grid = chain.built(eye, s)
    sf = surfaces.from_layer_grid(grid)
    rule = chain.camera(s).slabs["superficial"]
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mid = 0.5 * (xyz[a] + xyz[b]); long = np.hypot(*(xyz[a, :2] - xyz[b, :2]).T)
    here = (np.abs(mid[:, 0]) < 1.5) & (np.abs(mid[:, 1]) < 1.5)
    top, bottom = surfaces.slab_bounds(sf, rule, mid[:, 0], mid[:, 1])
    t = (1000 * mid[:, 2] - top) / np.maximum(bottom - top, 1.0)
    bed, role = seg["bed"].to_numpy(), seg["role"].to_numpy()
    print(eye, "slab thickness um", np.round(np.quantile((bottom - top)[here], (0.05, 0.5, 0.95))))
    for name, m in (("drawn", role <= 1), ("trees", np.isin(role, (2, 3)) & (bed == 1)), ("lines", (bed == 1) & (role == 7)), ("nerve fibre", bed == 0), ("intermediate", bed == 2), ("deep", bed == 3), ("between", bed == 4)):
        m = m & here
        order = np.argsort(t[m]); w = np.cumsum(long[m][order]); 
        q = [float(t[m][order][np.searchsorted(w, k * w[-1])]) for k in (0.05, 0.25, 0.5, 0.75, 0.95)]
        inside = long[m & (t <= 1)].sum() / long[m].sum()
        print(f"   {name:13s} mm {long[m].sum():6.1f}  in the slab {inside:5.2f}  share of the way q05..q95 " + " ".join(f"{v:5.2f}" for v in q))
