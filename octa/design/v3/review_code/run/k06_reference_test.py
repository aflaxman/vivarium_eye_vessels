"""Check K6: the comparison of 8.1 (R2 to R6), written as the text says, run on a fresh build of the prototype against the
delivered network of the same eye. What can be compared as written, and what cannot?"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import grow

grow.CACHE = Path(os.environ["REVIEW"]) / "work" / "cache"
import assemble as A

seed = int(sys.argv[1])
ref = f"{sys.argv[2]}/eye{seed}_3mm_fovea"
rn, rs = pd.read_parquet(ref + "_nodes.parquet"), pd.read_parquet(ref + "_segments.parquet")
rmeta = json.load(open(ref + ".json"))
rlay = np.load(ref + "_layers.npz")
res = A.make(seed, (0.0, 0.0), 3.0, 0.4)
n, s, meta, out, geo = res["nodes"], res["segments"], res["meta"], res["out"], res["geometry"]

# R2: every node of one has exactly one node of the other within 1e-9 mm in (x, y, depth), by nearest neighbour
p0, p1 = rn[["x", "y", "depth"]].to_numpy(), n[["x", "y", "depth"]].to_numpy()
d01, j01 = cKDTree(p1).query(p0, k=2)
d10, j10 = cKDTree(p0).query(p1, k=2)
print(f"R2 nodes {len(p0)} / {len(p1)}; nearest partner farther than 1e-9 mm: {int((d01[:, 0] > 1e-9).sum())} / {int((d10[:, 0] > 1e-9).sum())}; "
      f"a second partner within 1e-9 mm: {int((d01[:, 1] <= 1e-9).sum())} / {int((d10[:, 1] <= 1e-9).sum())}; the match is one to one: {len(np.unique(j01[:, 0])) == len(p1)}; "
      f"second nearest node of the reference: nearest {d01[:, 1].min():.3g} mm")
# R3: every piece of one joins the matches of the two ends of a piece of the other, no two pieces one match
match = j01[:, 0]
key_ref = np.sort(np.column_stack([match[rs["a"].to_numpy()], match[rs["b"].to_numpy()]]), axis=1)
key_new = np.sort(np.column_stack([s["a"].to_numpy(), s["b"].to_numpy()]), axis=1)
kr = key_ref[:, 0].astype(np.int64) * len(p1) + key_ref[:, 1]
kn = key_new[:, 0].astype(np.int64) * len(p1) + key_new[:, 1]
order = np.argsort(kn)
pos = np.clip(np.searchsorted(kn[order], kr), 0, len(kn) - 1)
hit = kn[order][pos] == kr
partner = order[pos]
print(f"R3 pieces {len(rs)} / {len(s)}; pieces of the reference without a partner: {int((~hit).sum())}; two pieces with one match: {len(kr) - len(np.unique(kr))} / {len(kn) - len(np.unique(kn))}")
# R4, R5
dr = np.abs(rs["radius"].to_numpy() - s["radius"].to_numpy()[partner])
print(f"R4 largest difference of a radius: {dr.max():.3g} mm (asked: within 1e-12)")
same = {c: int((rs[c].to_numpy() != s[c].to_numpy()[partner]).sum()) for c in ("kind", "bed", "role")}
ua, ub = rs["unit"].to_numpy(), s["unit"].to_numpy()[partner]
groups = len(set(zip(ua[ua >= 0].tolist(), ub[ua >= 0].tolist()))), len(np.unique(ua[ua >= 0])), int(((ua >= 0) != (ub >= 0)).sum())
print(f"R5 pieces with another kind / bed / role: {same}; units: {groups[1]} groups in the reference, {groups[0]} pairs (equal means the same groups), pieces with a unit in one only: {groups[2]}")
# R6: surfaces on the grid points that the two share; the outline; the crossings
half = 1.5 + 0.4
k = np.arange(int(np.floor(-half / 0.02)), int(np.ceil(half / 0.02)) + 1)
xs = 0.02 * k  # the grid of the format (1.3)
exact = np.isin(xs, rlay["x"])
near = np.abs(xs[:, None] - rlay["x"][None, :]).min(axis=1) < 1e-9
print(f"R6 layer grid: {len(xs)} x of the format's grid over what is saved; equal to the last bit to an x of the reference file: {int(exact.sum())}; within 1e-9 mm of one: {int(near.sum())}")
ring_ref = np.array(rmeta["avascular_zone_outline_mm"])
links = out["net"].links
ring_nodes = np.unique(np.r_[geo["a"][links["role"][geo["link"]] == 4], geo["b"][links["role"][geo["link"]] == 4]])
chain = np.column_stack([geo["x"][ring_nodes], geo["y"][ring_nodes]])  # the nodes of ring pieces where the waviness puts them
d, _ = cKDTree(chain).query(ring_ref)
print(f"R6 outline: the reference's avascular_zone_outline_mm has {len(ring_ref)} points; the nodes of the pieces of the ring, each where the waviness puts it"
      f" (outline_mm of 1.3): {len(chain)}; points of the first within 1e-9 mm of one of the second: {int((d < 1e-9).sum())}; nearest {1e3 * d.min():.2f} um, farthest {1e3 * d.max():.2f} um")
print(f"R6 crossings: {len(rmeta['crossings'])} / {len(meta['crossings'])}, equal: {rmeta['crossings'] == meta['crossings']}")
# the allowance: pieces whose middle lies within 1 nm of the border of the saved square, on either side (all pieces of the built box)
x, y = geo["x"], geo["y"]
mx, my = 0.5 * (x[geo["a"]] + x[geo["b"]]), 0.5 * (y[geo["a"]] + y[geo["b"]])
edge = np.maximum(np.abs(mx), np.abs(my)) - half  # > 0 outside
print(f"allowance: pieces of the built box whose middle lies within 1 nm of the border of what is saved: inside {int(((edge <= 0) & (edge > -1e-6)).sum())}, outside {int(((edge > 0) & (edge < 1e-6)).sum())}"
      f" (rounding to 1 nm brings in: {int(((edge > 0) & (np.maximum(np.abs(np.round(mx, 6)), np.abs(np.round(my, 6))) <= half)).sum())})")
