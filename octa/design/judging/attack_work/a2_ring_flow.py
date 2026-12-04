"""A2 (S5): is the terminal ring perfused when places exist only where g_b >= 0.5 (5.1, item 2)?

Bed 1 of the rig of A1, the lattice of places of 5.1 (pitch 0.25 mm, alternate cells, jitter
0.2 pitch, hashed angle), a place moved to the middle of the nearest capillary within 0.12 mm,
equal inflow at feeding places, pressure 0 at draining places (ideal ties), one lumen of
6.5 um, growth's hemo.py. Usage: a2_ring_flow.py SEED [rule]   rule: spec | anywhere
"""
import json, pickle, sys
import numpy as np
from scipy.spatial import cKDTree
import speclib as sl
import hemo
from tissue import hash01

seed = int(sys.argv[1]); rule = sys.argv[2] if len(sys.argv) > 2 else "spec"; i_share = float(sys.argv[3]) if len(sys.argv) > 3 else 0.21
eye = sl.Eye(seed)
m = pickle.load(open(f"a1_{seed}_text.pkl", "rb"))[1]
v, e, ring = m["vertex"], m["edges"], m["ring"]
used = np.unique(e); remap = np.full(len(v), -1); remap[used] = np.arange(len(used))
v = v[used]; e = remap[e]
_, _, _, _, edge_distance = sl.bed_fields(eye, 1, None)

pitch, jitter = 0.25, 0.2
angle = 0.5 * np.pi * float(hash01(seed, 900, np.int64(17)))
i, j = np.meshgrid(np.arange(-12, 12), np.arange(-12, 12)); i, j = i.ravel(), j.ravel()
rad = jitter * pitch * np.sqrt(hash01(seed, 901, i, j, np.int64(1))); ang = 2 * np.pi * hash01(seed, 901, i, j, np.int64(2))
cx, cy = pitch * (i + 0.5), pitch * (j + 0.5)
px = cx * np.cos(angle) - cy * np.sin(angle) + rad * np.cos(ang); py = cx * np.sin(angle) + cy * np.cos(angle) + rad * np.sin(ang)
feeding = (i + j) % 2 == 0
inbox = (np.abs(px) < 1.45) & (np.abs(py) < 1.45)
q = np.column_stack([px, py])
outside = edge_distance(q)
if rule == "spec":      # 5.1, item 2: g_b >= 0.5 and the place of kind 0 or 2
    exists = (eye.fill_in(1, px, py) >= 0.5) & (outside > 0)
else:                   # a place wherever bed 1 is (outside the ring)
    exists = outside > 0.03
direct = hash01(seed, 902, i, j) < i_share     # "I": no feeding place in bed 1
place = inbox & exists & ~(feeding & direct)
q, feeding = q[place], feeding[place]

# move every place to the middle of the nearest capillary within 0.12 mm
mid = 0.5 * (v[e[:, 0]] + v[e[:, 1]])
dist, near = cKDTree(mid).query(q)
ok = dist < 0.12
missed = int((~ok).sum())
q, feeding, near = q[ok], feeding[ok], near[ok]
# one place per capillary: of two on one capillary the first stays (rare)
_, first = np.unique(near, return_index=True); first.sort()
feeding, near = feeding[first], near[first]
n0 = len(v)
new = n0 + np.arange(len(near))
nodes_xy = np.vstack([v, mid[near]])
keep = np.ones(len(e), bool); keep[near] = False
ea = np.r_[e[keep, 0], e[near, 0], new]; eb = np.r_[e[keep, 1], new, e[near, 1]]
is_ring = np.r_[ring[keep], ring[near], ring[near]]
length = np.hypot(*(nodes_xy[ea] - nodes_xy[eb]).T) * 1.10      # courses: length over chord about 1.1
radius = np.full(len(ea), 0.00325)
g = hemo.conductance(radius, length, 0.36)
n = len(nodes_xy)
per_place = 121e-6 / (1.0 - i_share)       # mm3/s: bed 1's share of 330 pL/s per feeding cell, through 79 % of the cells
source = np.zeros(n); source[new[feeding]] = per_place
fixed = np.zeros(n, bool); fixed[new[~feeding]] = True
pressure, solved = hemo.solve(n, ea, eb, g, source, fixed, np.zeros(n))
flow = g * (pressure[ea] - pressure[eb])
okf = np.isfinite(flow)
speed = np.abs(flow) / (np.pi * radius**2)                       # mm/s, mean over the lumen
red = np.abs(flow) / (np.pi * (radius - 0.0009) ** 2)
mid2 = 0.5 * (nodes_xy[ea] + nodes_xy[eb]); d = edge_distance(mid2); inner = (np.abs(mid2) < 1.2).all(axis=1) & okf

def stats(mask):
    w = length[mask]; s = speed[mask]
    mean = float((w * s).sum() / w.sum())
    return mean, float((w * red[mask]).sum() / w.sum())
plateau = inner & (d > 0.4) & (d < 1.0)
mean_p, red_p = stats(plateau)
out = dict(seed=seed, rule=rule, places_feeding=int(feeding.sum()), places_draining=int((~feeding).sum()), places_without_capillary_in_reach=missed,
           nearest_place_to_ring_um=float(1e3 * outside[place].min()) if place.any() else None,
           plateau=dict(speed=mean_p, red_cell_speed=red_p, flow_pl_s=float((length[plateau] * np.abs(flow[plateau])).sum() / length[plateau].sum() * 1e6),
                        sd_over_mean=float(np.sqrt(np.average((speed[plateau] - mean_p) ** 2, weights=length[plateau])) / mean_p),
                        slow_share=float(length[plateau & (speed < 0.1 * mean_p)].sum() / length[plateau].sum())))
tau = {"AngioVue": 5.0, "Triton": 3.7, "PLEX": 3.5}
def response(v_red, t):       # physics/design.md, step 2: g = 1 - exp(-alpha tau v / v_ref), alpha 2 per ms at 1.3 mm/s
    return 1.0 - np.exp(-2.0 * t * v_red / 1.3)
for name, mask in (("ring", inner & is_ring), ("0 to 50 um outside, not ring", inner & ~is_ring & (d < 0.05)), ("50 to 100 um", inner & ~is_ring & (d >= 0.05) & (d < 0.1)),
                   ("100 to 200 um", inner & (d >= 0.1) & (d < 0.2)), ("200 to 400 um", inner & (d >= 0.2) & (d < 0.4))):
    mean, redm = stats(mask)
    out[name] = dict(speed_over_plateau=mean / mean_p, red_cell_speed=redm,
                     share_below_tenth_of_plateau_mean=float(length[mask & (speed < 0.1 * mean_p)].sum() / length[mask].sum()),
                     share_below_quarter=float(length[mask & (speed < 0.25 * mean_p)].sum() / length[mask].sum()),
                     signal_over_plateau={k: float((length[mask] * response(red[mask], t)).sum() / length[mask].sum() / ((length[plateau] * response(red[plateau], t)).sum() / length[plateau].sum())) for k, t in tau.items()})
json.dump(out, open(f"a2_{seed}_{rule}_{i_share}.json", "w"), indent=1)
print(json.dumps(out, indent=1))
