"""X10 (fault 22): the superficial bed with the chain of border capillaries beside kept arteries
as specified, and with a share of those border edges taken out by a hash (the cells behind
them open to the zone, the border becomes arcades). Through the instrument prototype as the
attacker's R1: triton_3mm, superficial slab, bed 1 and drawn vessels only, every lumen
saturated, no artifacts. Usage: x10_chains.py SEED SHARE OUT.npz
"""
import pickle, sys, time, resource
from pathlib import Path
import numpy as np, pandas as pd
ATTACK = Path(__file__).resolve().parent.parent / "attack_work"
sys.path.insert(0, str(ATTACK)); sys.path.insert(0, str(ATTACK / "protos" / "physics"))
import octa_instrument as oi
import speclib as sl
from speclib import UM
from tissue import hash01
import rig2

seed, share, target = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
eye = sl.Eye(seed)
m = pickle.load(open(f"b1_{seed}_2.3_arteries.pkl", "rb"))
v, e, border, ring = m["vertex"], m["edges"], m["border"], m["ring"]
gone = border & ~ring & (hash01(seed, 990, np.arange(len(e))) < share)
alive = ~gone
sub = rig2.prune(v, e[alive])
e2 = e[alive][sub]
print("border edges beside arteries", int((border & ~ring).sum()), "taken out", int(gone.sum()), "blind ends removed after that", int((~sub).sum()))
keep = (np.abs(v[e2[:, 0]]) < 1.75).all(axis=1) & (np.abs(v[e2[:, 1]]) < 1.75).all(axis=1)
e2 = e2[keep]
used = np.unique(e2); remap = np.full(len(v), -1); remap[used] = np.arange(len(used)); cv = v[used]; ce = remap[e2]
cap_depth = eye.bed1_sheet_depth(cv[:, 0], cv[:, 1])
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
print("share", share, "segments", len(segments), "picture", pic.shape, "mean grey", round(float(pic.mean()), 1), "seconds", round(time.time() - t, 1), "peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
