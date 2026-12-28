"""beds_in_slab.py PKL... : of the pieces of the capillary beds of a field, how much length lies in each slab of the preset, by bed."""
import pickle, sys
S = "SCRATCH"
sys.path[:0] = [S + "/next/src"]
import numpy as np
from vivarium_eye_vessels.octa import presets, surfaces, scene
import inspect
p = presets.PRESETS["plex_3mm_matched"]
print([k for k in vars(p)] if hasattr(p, "__dict__") else p)
print({k: getattr(p, k) for k in vars(p) if "slab" in k or "layer" in k})
nd, sg, meta, grid = pickle.load(open(sys.argv[1], "rb"))
print(nd.columns.tolist(), sg.columns.tolist(), list(grid) if hasattr(grid, "keys") else type(grid))
sf = surfaces.from_layer_grid(grid)
x, y, z = (nd[c].to_numpy() for c in ("x", "y", "depth")); a, b = sg.a.to_numpy(), sg.b.to_numpy()
mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
long = np.hypot(x[a] - x[b], y[a] - y[b])
centre = meta["field"]["centre"]
r = np.hypot(mx, my)
here = (np.abs(mx - centre[0]) < 1.5) & (np.abs(my - centre[1]) < 1.5)
bed = sg.bed.to_numpy(); um = 1000.0 * mz if np.nanmax(mz) < 5 else mz
for name in ("superficial", "deep"):
    top, bottom = surfaces.slab_bounds(sf, p.slabs[name], mx, my)
    inside = (um >= top) & (um < bottom) & here
    print(name, "area 9 mm2; mm of vessel in the slab per mm2, by bed (0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep, -1 drawn and others) and distance from the fovea")
    for lo, hi in ((0.0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 1.6)):
        ring = inside & (r >= lo) & (r < hi); area = np.pi * (hi**2 - lo**2)
        print("  %.1f to %.1f mm" % (lo, hi), {int(k): (round(float(long[ring & (bed == k)].sum() / area), 1), round(float(2000 * np.average(sg.radius[ring & (bed == k)], weights=long[ring & (bed == k)])), 1) if (ring & (bed == k)).any() else 0) for k in np.unique(bed)})
    whole = here & (bed == 2)
    print("  of the intermediate bed in this slab:", round(float(long[inside & (bed == 2)].sum() / long[whole].sum()), 3), "of the deep bed", round(float(long[inside & (bed == 3)].sum() / long[here & (bed == 3)].sum()), 3))
