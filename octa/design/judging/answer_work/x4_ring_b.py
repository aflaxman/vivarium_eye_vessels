"""X4 (fault 21): is the terminal ring perfused, and what do places of its own do?

Bed 1 at the fovea with the remedied fields (fill-in on cells, no sleeves here, as in the
attacker's A2), places of the lattice where the bed exists and moved out of the band of the
ring, a place joined to the nearest capillary (reach 0.30 mm), equal inflow at feeding places,
pressure 0 at draining places, one lumen of 6.5 um, growth's hemo.py.
Variants: none | ring: one place every `every` mm of the outline, feeding and draining in turn,
on the first junction behind the ring (the outer end of the vessel that leaves the ring there),
each feeding one with `share` of the inflow of a lattice place.
Usage: x4_ring.py SEED none|ring [every] [share] [jitter]
"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree
import rig2
from rig2 import OPT, sl
import hemo
from tissue import hash01

seed = int(sys.argv[1]); variant = sys.argv[2] if len(sys.argv) > 2 else "none"
every = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
share = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
jitter = float(sys.argv[5]) if len(sys.argv) > 5 else 0.2
eye = sl.Eye(seed)
H = float(__import__("os").environ.get("X4_HALF", "1.5")); box = (-H, H, -H, H)
n_fn, axis, stretch, kind, edge_distance, target = rig2.bed_fields(eye, 1, None)
mesh = sl.plexus_mesh(seed, sl.S_CELL + 10, box, n_fn, axis, stretch, kind, sl.ring_centres(eye))
v, e, ring = mesh["vertex"], mesh["edges"], mesh["ring"]
alive = rig2.prune(v, e)
e, ring = e[alive], ring[alive]
used = np.unique(e); remap = np.full(len(v), -1); remap[used] = np.arange(len(used))
v = v[used]; e = remap[e]

q, ci, cj = rig2.lattice(seed, 0.25, jitter, (-H + 0.05, H - 0.05, -H + 0.05, H - 0.05))
feeding = (ci + cj) % 2 == 0
q, ok, moved = rig2.move_to_kind0(seed, q, ci, cj, kind, target, OPT["place_least"])
q, feeding = q[ok], feeding[ok]
nearest_to_ring = float(1e3 * edge_distance(q).min())
SNAP = __import__("os").environ.get("X4_SNAP", "middle")
if SNAP == "middle":          # the specification as written: the middle of the nearest capillary, a junction of three vessels
    dist, near, foot = rig2.to_segments(q, v[e[:, 0]], v[e[:, 1]])
    okd = (dist < 0.30) & ~ring[near]
    feeding, near, foot = feeding[okd], near[okd], foot[okd]
    _, first = np.unique(near, return_index=True); first.sort()
    feeding, near, foot = feeding[first], near[first], foot[first]
    n0 = len(v)
    new = n0 + np.arange(len(near))
    nodes_xy = np.vstack([v, 0.5 * (v[e[near, 0]] + v[e[near, 1]])])
    keep = np.ones(len(e), bool); keep[near] = False
    ea = np.r_[e[keep, 0], e[near, 0], new]; eb = np.r_[e[keep, 1], new, e[near, 1]]
    is_ring = np.r_[ring[keep], ring[near], ring[near]]
else:                          # E10 and A3: the nearest junction of the bed (not one of the ring), which then has four vessels with the tie
    ring_node = np.zeros(len(v), bool); ring_node[np.unique(e[ring])] = True
    cand = np.flatnonzero(~ring_node)
    dist, j = cKDTree(v[cand]).query(q)
    okd = dist < 0.30
    feeding, j = feeding[okd], j[okd]
    _, first = np.unique(j, return_index=True); first.sort()
    feeding, new = feeding[first], cand[j[first]]
    nodes_xy = v; ea, eb = e[:, 0], e[:, 1]; is_ring = ring
n = len(nodes_xy)
per_place = 121e-6
source = np.zeros(n); source[new[feeding]] = per_place
fixed = np.zeros(n, bool); fixed[new[~feeding]] = True
ring_places = 0
if variant == "ring":
    # walk round the ring; at every `every` mm of its length take the ring junction there and go to the outer end of the vessel that leaves the ring
    rn = np.unique(np.r_[ea[is_ring], eb[is_ring]])
    theta = np.arctan2(nodes_xy[rn, 1], nodes_xy[rn, 0]); order = rn[np.argsort(theta)]
    seg = np.hypot(*(nodes_xy[order] - nodes_xy[np.roll(order, 1)]).T); along = np.cumsum(seg)
    count = max(int(round(along[-1] / every)), 4); count += count % 2          # an even number, so that feeding and draining alternate all the way round
    phase = float(hash01(seed, 907, np.int64(0)))
    marks = (np.arange(count) + phase) * along[-1] / count
    picks = order[np.searchsorted(along, marks) % len(order)]
    nbr = {}
    for a_, b_, r_ in zip(ea, eb, is_ring):
        if not r_:
            nbr.setdefault(int(a_), []).append(int(b_)); nbr.setdefault(int(b_), []).append(int(a_))
    for k, node in enumerate(picks):
        outs = [m for m in nbr.get(int(node), []) if np.hypot(*nodes_xy[m]) > np.hypot(*nodes_xy[node])]
        if not outs:
            continue
        target_node = outs[0]
        if fixed[target_node] or source[target_node] > 0:
            continue
        if k % 2 == 0:
            source[target_node] = share * per_place
        else:
            fixed[target_node] = True
        ring_places += 1
length = np.hypot(*(nodes_xy[ea] - nodes_xy[eb]).T) * 1.10
radius = np.full(len(ea), 0.00325)
g = hemo.conductance(radius, length, 0.36)
pressure, solved = hemo.solve(n, ea, eb, g, source, fixed, np.zeros(n))
flow = g * (pressure[ea] - pressure[eb])
okf = np.isfinite(flow)
speed = np.abs(flow) / (np.pi * radius**2)
red = np.abs(flow) / (np.pi * (radius - 0.0009) ** 2)
mid2 = 0.5 * (nodes_xy[ea] + nodes_xy[eb]); d = edge_distance(mid2); inner = (np.abs(mid2) < 1.2).all(axis=1) & okf

def stats(mask):
    w = length[mask]; s = speed[mask]
    return float((w * s).sum() / w.sum()), float((w * red[mask]).sum() / w.sum())
plateau = inner & (d > 0.4) & (d < 1.0)
mean_p, red_p = stats(plateau)
out = dict(seed=seed, variant=variant, every=every, share=share, jitter=jitter, places_feeding=int(feeding.sum()), places_draining=int((~feeding).sum()), ring_places=ring_places,
           nearest_lattice_place_to_ring_um=nearest_to_ring,
           plateau=dict(speed=mean_p, red_cell_speed=red_p, sd_over_mean=float(np.sqrt(np.average((speed[plateau] - mean_p) ** 2, weights=length[plateau])) / mean_p),
                        slow_share=float(length[plateau & (speed < 0.1 * mean_p)].sum() / length[plateau].sum())))
response = lambda v_red, t: 1.0 - np.exp(-2.0 * t * v_red / 1.3)
for name, mask in (("ring", inner & is_ring), ("0 to 50 um outside, not ring", inner & ~is_ring & (d < 0.05)), ("50 to 100 um", inner & ~is_ring & (d >= 0.05) & (d < 0.1)),
                   ("100 to 200 um", inner & (d >= 0.1) & (d < 0.2)), ("200 to 400 um", inner & (d >= 0.2) & (d < 0.4))):
    mean, redm = stats(mask)
    out[name] = dict(speed_over_plateau=mean / mean_p, red_cell_speed=redm, share_below_tenth_of_plateau_mean=float(length[mask & (speed < 0.1 * mean_p)].sum() / length[mask].sum()),
                     share_below_quarter=float(length[mask & (speed < 0.25 * mean_p)].sum() / length[mask].sum()),
                     share_above_3=float(length[mask & (speed > 3 * mean_p)].sum() / length[mask].sum()),
                     signal_over_plateau_PLEX=float((length[mask] * response(red[mask], 3.5)).sum() / length[mask].sum() / ((length[plateau] * response(red[plateau], 3.5)).sum() / length[plateau].sum())))
json.dump(out, open(f"x4_{seed}_{variant}_{every}_{share}_{jitter}_H{H}_{SNAP}.json", "w"), indent=1)
r = out
print(f"{seed} {variant:5s} every {every} share {share}: ring places {ring_places:2d} | nearest lattice place {nearest_to_ring:4.0f} um | ring speed/plateau {r['ring']['speed_over_plateau']:.2f}, below a quarter {100*r['ring']['share_below_quarter']:.0f} %, above 3x {100*r['ring']['share_above_3']:.0f} %, signal {r['ring']['signal_over_plateau_PLEX']:.2f} | "
      f"0-50 um {r['0 to 50 um outside, not ring']['speed_over_plateau']:.2f} | 50-100 {r['50 to 100 um']['speed_over_plateau']:.2f} | 100-200 {r['100 to 200 um']['speed_over_plateau']:.2f} | plateau SD/mean {r['plateau']['sd_over_mean']:.2f} slow {100*r['plateau']['slow_share']:.1f} %")
