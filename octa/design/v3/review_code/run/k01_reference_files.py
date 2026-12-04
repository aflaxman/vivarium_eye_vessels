"""Check K1: what the delivered network of eye 6001 (3 mm) holds, against what 8.1 says of it (R2 to R6). Reads files only."""
import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

net = sys.argv[1]
for eye in sys.argv[2:]:
    nodes = pd.read_parquet(f"{net}/eye{eye}_3mm_fovea_nodes.parquet")
    seg = pd.read_parquet(f"{net}/eye{eye}_3mm_fovea_segments.parquet")
    meta = json.load(open(f"{net}/eye{eye}_3mm_fovea.json"))
    lay = np.load(f"{net}/eye{eye}_3mm_fovea_layers.npz")
    print(f"== eye {eye}: nodes {len(nodes)} columns {list(nodes.columns)}; pieces {len(seg)} columns {list(seg.columns)}")
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    tree = cKDTree(xyz)
    for tol in (1e-9, 1e-6, 1e-4):
        pairs = tree.query_pairs(tol, output_type="ndarray")
        print(f"   pairs of nodes within {tol:g} mm of each other: {len(pairs)}")
    rounded = np.round(xyz * 1e6).astype(np.int64)
    print("   nodes equal when rounded to 1 nm:", len(rounded) - len(np.unique(rounded, axis=0)))
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    length = np.sqrt(((xyz[a] - xyz[b]) ** 2).sum(axis=1))
    print("   pieces without length:", int((length == 0).sum()), " shorter than 1 nm:", int((length < 1e-6).sum()), " shortest (um):", 1e3 * length.min(), " longest (um):", 1e3 * length.max())
    pair = np.minimum(a, b).astype(np.int64) * len(nodes) + np.maximum(a, b)
    print("   two nodes joined twice:", len(pair) - len(np.unique(pair)), " a == b:", int((a == b).sum()))
    table = seg.groupby(["role", "bed", "kind"]).size().rename("pieces").reset_index()
    table["with unit"] = seg.assign(u=seg["unit"] >= 0).groupby(["role", "bed", "kind"])["u"].sum().to_numpy()
    print(table.to_string(index=False))
    mid = 0.5 * (xyz[a] + xyz[b])
    half = 1.5 + 0.4
    edge = np.minimum(half - np.abs(mid[:, 0]), half - np.abs(mid[:, 1]))
    print("   pieces whose middle lies within 1 nm of the border of what is saved:", int((np.abs(edge) < 1e-6).sum()), " nearest (um):", 1e3 * np.abs(edge).min())
    print("   keys of the description:", sorted(meta))
    out = np.array(meta["avascular_zone_outline_mm"])
    inn = np.array(meta["avascular_zone_innermost_mm"])
    ring = seg["role"].to_numpy() == 4
    ring_nodes = np.unique(np.r_[a[ring], b[ring]])
    print(f"   avascular_zone_outline_mm: {len(out)} points, radius {np.hypot(*out.T).min():.4f} to {np.hypot(*out.T).max():.4f} mm; innermost: {len(inn)} points; pieces of role 4 (ring): {int(ring.sum())} on {len(ring_nodes)} nodes")
    d, _ = cKDTree(xyz[ring_nodes, :2]).query(out)
    print(f"   distance from a point of avascular_zone_outline_mm to the nearest node of a ring piece: {1e3 * d.min():.3f} to {1e3 * d.max():.3f} um")
    xs, ys = lay["x"], lay["y"]
    k = np.round(xs / 0.02)
    print(f"   layer grid: {len(xs)} x {len(ys)} from {xs[0]!r} to {xs[-1]!r}; points of x that are exactly 0.02 k: {int((xs == 0.02 * k).sum())} of {len(xs)}; largest |x - 0.02 k|: {np.abs(xs - 0.02 * k).max():.3g}; arrays {[(n, lay[n].dtype.name) for n in lay.files]}")
    print("   field:", meta["field"], " built:", meta["built"], " crossings:", len(meta["crossings"]), " units:", len(meta["units"]))
    w = meta["growth"]["wiring"]
    print("   wiring:", {k_: w[k_] for k_ in w if k_ not in ("by_bed_mm",)})
