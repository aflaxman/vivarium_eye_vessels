"""held_bounds.py NET.pkl ... : what share of the length of the two deeper beds has a lumen at one of the bounds of deep_held_um,
in the field proper, read on saved networks: the pieces whose diameter is the bound itself."""
import pickle, sys
from pathlib import Path
import numpy as np
rows = []
for name in sys.argv[1:]:
    nodes, segments, meta, grid = pickle.loads(Path(name).read_bytes())
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    cx, cy = meta["field"]["centre"]; half = meta["field"]["side"] / 2 if "side" in meta["field"] else 1.5
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (abs(mx - cx) <= half) & (abs(my - cy) <= half)
    long = np.hypot(x[a] - x[b], y[a] - y[b])
    um = 2000.0 * segments["radius"].to_numpy()
    bed = segments["bed"].to_numpy(); kind = segments["kind"].to_numpy()
    said = []
    for which in (3, 2):
        k = inside & (bed == which)
        lo, hi = np.isclose(um, float(__import__("os").environ.get("LEAST", "5.5")), atol=2e-3), np.isclose(um, 12.0, atol=2e-3)
        said += [100 * long[k & lo].sum() / long[k].sum(), 100 * long[k & hi].sum() / long[k].sum(), um[k].min(), um[k].max()]
    rows.append(said)
    print(Path(name).stem, " ".join(f"{v:.2f}" for v in said), flush=True)
rows = np.array(rows)
for n, what in enumerate(("deep at the least", "deep at 12", "deep least", "deep most", "middle at the least", "middle at 12", "middle least", "middle most")):
    print(f"{what}: mean {rows[:, n].mean():.2f}, {rows[:, n].min():.2f} to {rows[:, n].max():.2f}")
