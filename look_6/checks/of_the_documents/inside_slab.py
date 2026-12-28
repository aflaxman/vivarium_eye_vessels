"""inside_slab.py NET.pkl ... : of the pieces of the intermediate bed that lie nearer to the fovea than the innermost piece of the deep
bed in the same sector of ten degrees, the mm that the deep slab of plex_3mm_matched holds; and the thinnest superficial capillary."""
import pickle, sys
from pathlib import Path
import numpy as np
from vivarium_eye_vessels.octa import presets, surfaces
p = presets.PRESETS["plex_3mm_matched"]
for name in sys.argv[1:]:
    nd, sg, meta, grid = pickle.loads(Path(name).read_bytes())
    x, y, z = (nd[k].to_numpy() for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy()
    mx, my, mz = .5 * (x[a] + x[b]), .5 * (y[a] + y[b]), .5 * (z[a] + z[b])
    far, sector = np.hypot(mx, my), np.floor(np.degrees(np.arctan2(my, mx)) / 10).astype(int) + 18
    bed = sg["bed"].to_numpy(); least = np.full(37, np.inf); d = bed == 3; np.minimum.at(least, sector[d], far[d])
    m = (bed == 2) & (far < least[sector])
    long = np.sqrt((x[a]-x[b])**2+(y[a]-y[b])**2+(z[a]-z[b])**2); r = 1000 * sg["radius"].to_numpy()
    top, end = surfaces.slab_bounds(surfaces.from_layer_grid(grid), p.slabs["deep"], mx[m], my[m])
    reaches = 1000 * mz[m] + r[m] > top
    fine = (bed == 1) & (sg["kind"].to_numpy() == 3) & (abs(mx) <= 1.5) & (abs(my) <= 1.5)
    print(Path(name).stem, int(m.sum()), "pieces", round(float(long[m].sum()), 2), "mm, of it in the deep slab", round(float(long[m][reaches].sum()), 3), "mm; least room um", round(float((top - 1000 * mz[m] - r[m]).min()), 1), "; superficial capillaries below 3 um", round(100 * float(long[fine & (2 * r < 3)].sum() / long[fine].sum()), 3), "% thinnest", round(float(2 * r[fine].min()), 2))
