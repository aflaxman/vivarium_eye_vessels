"""X9b: the terminal ring with (a) the two rows spaced by arc length on the outline low-passed
along its arc, (b) the ring taken as the border of the empty region of the fovea, with and
without sleeves of kept arteries. Is it one closed chain, and how far does it stray from the outline?
Usage: x9b_ring.py SEED smooth row_jitter [vessels]
"""
import json, sys
import numpy as np
import rig2
from rig2 import sl, P, OPT
from tissue import hash01
seed = int(sys.argv[1]); OPT["ring_smooth"] = float(sys.argv[2]); row_jitter = float(sys.argv[3]); with_vessels = len(sys.argv) > 4
eye = sl.Eye(seed)
box = (-1.5, 1.5, -1.5, 1.5)
ves = eye.vessel_samples((-2.7, 2.7, -2.7, 2.7)) if with_vessels else None
OPT["ring_jitter"] = row_jitter
rig2.install_ring(eye, ves)
n_fn, axis, stretch, kind, edge_distance, target = rig2.bed_fields(eye, 1, ves)
ringc = rig2.ring_centres_arc(eye); count = ringc["count"]; perimeter = ringc["perimeter"]; xy = ringc["xy"]; p = ringc["polygon"]
from scipy.spatial import cKDTree
mesh = sl.plexus_mesh(seed, sl.S_CELL + 10, box, n_fn, axis, stretch, kind, ringc)
v, e = mesh["vertex"], mesh["edges"]
flag = mesh["ring"]; border_ring = rig2.zone_ring(eye, mesh)
def chains(mask):
    er = e[mask]; deg = np.bincount(er.ravel(), minlength=len(v))
    nodes = np.flatnonzero(deg > 0)
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    remap = np.full(len(v), -1); remap[nodes] = np.arange(len(nodes))
    ncomp, lab = connected_components(sparse.coo_matrix((np.ones(len(er)), (remap[er[:, 0]], remap[er[:, 1]])), shape=(len(nodes), len(nodes))), directed=False)
    stray = cKDTree(p).query(v[nodes])[0]
    return dict(edges=int(len(er)), nodes=int(len(nodes)), not_degree_2=int((deg[nodes] != 2).sum()), chains=int(ncomp),
                length_mm=float(np.hypot(*(v[er[:, 0]] - v[er[:, 1]]).T).sum()), stray_um_median_p95_max=[float(1e3 * np.percentile(stray, x)) for x in (50, 95, 100)])
so = np.hypot(*(xy[:count] - np.roll(xy[:count], 1, axis=0)).T); si = np.hypot(*(xy[count:] - np.roll(xy[count:], 1, axis=0)).T)
clear = None
if ves is not None:
    rn = np.unique(e[border_ring]); w = ves["xy"]; near = np.hypot(*w.T) < 1.2
    dd, jj = cKDTree(v[rn]).query(w[near]); clear = float(1e3 * (dd - ves["radius"][near]).min())
    inside_poly = (np.hypot(*w[near].T) - ves["radius"][near]) < eye.edge_radius(np.arctan2(w[near, 1], w[near, 0]))
    print("   guard moved the outline on", round(100 * eye._ring_guard_moved[0], 1), "% of its length, by up to", round(eye._ring_guard_moved[1]), "um; least distance from a drawn wall to a node of the ring", round(clear), "um; vessel samples inside the outline:", int(inside_poly.sum()))
out = dict(seed=seed, smooth=OPT["ring_smooth"], row_jitter=row_jitter, vessels=with_vessels, count=count, perimeter=perimeter,
           row_spacing_um_min_max=[float(1e3 * min(so.min(), si.min())), float(1e3 * max(so.max(), si.max()))], flagged=chains(flag), border=chains(border_ring),
           ring_edges_not_between_two_row_centres=int((border_ring & ~flag).sum()))
print(f"{seed} smooth {OPT['ring_smooth']} jitter {row_jitter} vessels {int(with_vessels)}: rows {count}, spacing {out['row_spacing_um_min_max'][0]:.0f} to {out['row_spacing_um_min_max'][1]:.0f} um | flagged by rows: bad nodes {out['flagged']['not_degree_2']} | border of the empty region: edges {out['border']['edges']}, bad nodes {out['border']['not_degree_2']}, chains {out['border']['chains']}, strays from the outline by {out['border']['stray_um_median_p95_max'][0]:.0f} / {out['border']['stray_um_median_p95_max'][1]:.0f} / {out['border']['stray_um_median_p95_max'][2]:.0f} um (median / 95th / max); edges not between two row centres {out['ring_edges_not_between_two_row_centres']}")
json.dump(out, open(f"x9b_{seed}_{OPT['ring_smooth']}_{row_jitter}_{int(with_vessels)}.json", "w"), indent=1)
