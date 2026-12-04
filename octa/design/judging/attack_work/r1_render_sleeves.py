"""R1: the superficial bed of B1 through the instrument prototype, with sleeves as specified
(beside kept arteries and veins) and beside arteries only.

Only bed 1 and the drawn vessels are in the network (no beds 0, 2, 3, no ties, no courses: the
capillaries are the straight edges of the honeycomb, lumen 6.5 um, at the depth of the sheet of
2.2; drawn vessels at the depth of 3.4, rule 2). No speeds, so every lumen is saturated. Preset
triton_3mm, no artifacts, the instrument's own layers with a pit, as the tile maker used them.
Usage: r1_render_sleeves.py SEED VARIANT OUT.npz
"""
import pickle, sys, time, resource
import numpy as np, pandas as pd
sys.path.insert(0, "protos/physics")
import octa_instrument as oi
import speclib as sl
from speclib import UM

seed, variant, target = int(sys.argv[1]), sys.argv[2], sys.argv[3]
eye = sl.Eye(seed)
m = pickle.load(open(f"b1_{seed}_2.3_{variant}.pkl", "rb"))
v, e = m["vertex"], m["edges"]
keep = (np.abs(v[e[:, 0]]) < 1.75).all(axis=1) & (np.abs(v[e[:, 1]]) < 1.75).all(axis=1)
e = e[keep]
used = np.unique(e); remap = np.full(len(v), -1); remap[used] = np.arange(len(used)); cv = v[used]; ce = remap[e]
cap_depth = eye.bed1_sheet_depth(cv[:, 0], cv[:, 1])
# drawn vessels: rows of the node table near the field, depth by rule 2 at the nodes
n = eye.nodes
par = n["parent"].to_numpy(); has = par >= 0; safe = np.maximum(par, 0)
xy = n[["x", "y"]].to_numpy(float); rad = n["radius"].to_numpy(float); vt = n["vtype"].to_numpy()
near = (np.abs(xy) < 1.9).all(axis=1)
rows = np.flatnonzero(has & (near | near[safe]))
ids = np.unique(np.r_[rows, par[rows]]); rm = np.full(len(n), -1); rm[ids] = np.arange(len(ids))
lay = eye.layers(xy[ids, 0], xy[ids, 1]); R = rad[ids]
boundary = lay["z_nfl_gcl"] + np.where(vt[ids] == 1, -3.0, 8.0) * UM
riding = R + 6 * UM + 0.3 * np.maximum(lay["nfl"] - 2 * R - 6 * UM, 0)
large = sl.smoothstep((2e3 * R - 20) / 40)
vdepth = np.maximum(R + 6 * UM, (1 - large) * boundary + large * riding)
nodes = pd.DataFrame(dict(x=np.r_[cv[:, 0], xy[ids, 0]], y=np.r_[cv[:, 1], xy[ids, 1]], depth=np.r_[cap_depth, vdepth]))
off = len(cv)
segments = pd.DataFrame(dict(a=np.r_[ce[:, 0], off + rm[par[rows]]], b=np.r_[ce[:, 1], off + rm[rows]],
                             radius=np.r_[np.full(len(ce), 0.00325), rad[rows]],
                             kind=np.r_[np.full(len(ce), 3), vt[rows]].astype(np.int8), bed=np.ones(len(ce) + len(rows), np.int8)))
radius = float(eye.zone_wobble(np.linspace(0, 2 * np.pi, 180)).mean())
layers = oi.LayerModel(pit_radii_mm=(0.75 * radius, 0.98 * radius))
t = time.time()
out = oi.render(nodes, segments, layers, oi.PRESETS["triton_3mm"], centre=(0.0, 0.0), seed=1, strengths=oi.Strengths.clean(), slabs=("superficial",))
pic = out["slabs"]["superficial"]["picture"]
np.savez_compressed(target, picture=pic)
print(variant, "segments", len(segments), "picture", pic.shape, pic.dtype, "mean grey", float(pic.mean()), "seconds", round(time.time() - t, 1),
      "peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
