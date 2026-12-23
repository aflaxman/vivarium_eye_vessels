import sys
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port/src")
from vivarium_eye_vessels.octa import presets, surfaces
from vivarium_eye_vessels.retina import interchange
nodes, seg, meta, grid = interchange.load(sys.argv[1])
s = surfaces.from_layer_grid(grid)
rule = presets.preset("plex_3mm").slabs["superficial"]
print("rule", rule)
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
x = 0.5 * (nodes["x"].to_numpy()[a] + nodes["x"].to_numpy()[b]); y = 0.5 * (nodes["y"].to_numpy()[a] + nodes["y"].to_numpy()[b])
z = 500.0 * (nodes["depth"].to_numpy()[a] + nodes["depth"].to_numpy()[b])
long = np.hypot(nodes["x"].to_numpy()[a] - nodes["x"].to_numpy()[b], nodes["y"].to_numpy()[a] - nodes["y"].to_numpy()[b])
keep = (np.abs(x) < 1.5) & (np.abs(y) < 1.5)
top, bottom = surfaces.slab_bounds(s, rule, x[keep], y[keep])
ipl = s.boundary("IPL_INL", x[keep], y[keep])
bed, role = seg["bed"].to_numpy()[keep], seg["role"].to_numpy()[keep]
z, long, r = z[keep], long[keep], np.hypot(x[keep], y[keep])
print("bed  ring(mm)    length  in the slab   depth  slab bottom  IPL/INL border")
for of in (1, 2, 3, 4):
    for low, high in ((0.2, 0.5), (0.5, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.1)):
        m = (bed == of) & (r >= low) & (r < high)
        if m.any():
            w = long[m]
            print(of, f"{low:.1f}-{high:.1f}", f"{w.sum():9.1f} {np.average(z[m] < bottom[m], weights=w):9.2f} {np.average(z[m], weights=w):9.1f} {np.average(bottom[m], weights=w):9.1f} {np.average(ipl[m], weights=w):9.1f}")
