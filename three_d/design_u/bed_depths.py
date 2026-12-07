"""Scratch check (design_u): where the pieces of each bed lie against the layer surfaces at their own place.
Simulated network only. Usage: bed_depths.py PREFIX OUT_JSON"""
import json, sys
import numpy as np, pandas as pd
from vivarium_eye_vessels.octa import presets, scene, surfaces

prefix, out = sys.argv[1], sys.argv[2]
nodes = pd.read_parquet(prefix + "_nodes.parquet")
segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
layer_grid = dict(np.load(prefix + "_layers.npz"))
try:
    scene.check_network(nodes, segments, meta)
    surf = surfaces.from_layer_grid(layer_grid)
except Exception:
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
x = 0.5 * (nodes["x"].to_numpy()[a] + nodes["x"].to_numpy()[b])
y = 0.5 * (nodes["y"].to_numpy()[a] + nodes["y"].to_numpy()[b])
depth = 500.0 * (nodes["depth"].to_numpy()[a] + nodes["depth"].to_numpy()[b])  # um, middle of the piece
radius = 1000.0 * segments["radius"].to_numpy()
length = np.hypot(nodes["x"].to_numpy()[a] - nodes["x"].to_numpy()[b], nodes["y"].to_numpy()[a] - nodes["y"].to_numpy()[b])
bed = segments["bed"].to_numpy()
ecc = np.hypot(x, y)
keep = (np.abs(x) < 1.5) & (np.abs(y) < 1.5)
bound = {n: np.asarray(surf.boundary(n, x, y), dtype=float) for n in ("IPL_INL", "INL_OPL", "OPL_ONL", "GCL_IPL", "NFL_GCL")}
found = {"prefix": prefix.rsplit("/", 1)[-1], "pieces_in_3mm_square": int(keep.sum())}
def q(v, w):
    order = np.argsort(v); c = np.cumsum(w[order]); c /= c[-1]
    return [round(float(v[order][np.searchsorted(c, p)]), 1) for p in (0.05, 0.25, 0.5, 0.75, 0.95)]
for b_, name in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
    some = keep & (bed == b_) & (radius < 5.0)
    row = {"capillary_pieces": int(some.sum())}
    row["axis_minus_IPL_INL_um_quantiles_5_25_50_75_95"] = q(depth[some] - bound["IPL_INL"][some], length[some])
    row["axis_minus_INL_OPL_um_quantiles_5_25_50_75_95"] = q(depth[some] - bound["INL_OPL"][some], length[some])
    row["axis_minus_OPL_ONL_um_quantiles_5_25_50_75_95"] = q(depth[some] - bound["OPL_ONL"][some], length[some])
    w = length[some]
    d, s = depth[some], {k: v[some] for k, v in bound.items()}
    row["length_share_above_IPL_INL_minus_9"] = round(float(w[d < s["IPL_INL"] - 9].sum() / w.sum()), 4)
    row["length_share_between_that_and_INL_OPL_plus_6"] = round(float(w[(d >= s["IPL_INL"] - 9) & (d < s["INL_OPL"] + 6)].sum() / w.sum()), 4)
    row["length_share_between_that_and_OPL_ONL_plus_9"] = round(float(w[(d >= s["INL_OPL"] + 6) & (d < s["OPL_ONL"] + 9)].sum() / w.sum()), 4)
    for lo, hi in ((0.0, 0.5), (0.5, 1.0), (1.0, 2.2)):
        ring = some & (ecc >= lo) & (ecc < hi)
        if ring.sum() > 50:
            row[f"ring_{lo}_{hi}mm_length_share_above_IPL_INL_minus_9"] = round(float(length[ring][depth[ring] < bound["IPL_INL"][ring] - 9].sum() / length[ring].sum()), 4)
    found[name] = row
some = keep & (radius < 5.0)
found["thickness_um_INL_and_OPL_median"] = [round(float(np.median(bound["INL_OPL"][some] - bound["IPL_INL"][some])), 1), round(float(np.median(bound["OPL_ONL"][some] - bound["INL_OPL"][some])), 1)]
json.dump(found, open(out, "w"), indent=1); print(json.dumps(found, indent=1))
