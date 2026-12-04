"""X5: the fields of 3.2 with the remedies of faults 2, 6, 9, 10, 11 on real eyes and fields.

Questions: (1) does every place of the plan find a capillary of its bed, and within what
distance, when the plan decides existence from the target length alone and moves a place out
of a sleeve? (2) do beds 2 and 3 exist in the temporal field and on to their ends, and is the
end of a bed a closed border? (3) how many small parts are left, and what do they hold?

Usage: x5_fields.py SEED CX CY SIDE [place_least]
"""
import json
import sys
import time

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

import rig2
from rig2 import OPT, sl

seed, cx, cy, side = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
if len(sys.argv) > 5:
    OPT["place_least"] = float(sys.argv[5])
t0 = time.time()
eye = sl.Eye(seed)
reach = side / 2 + 0.4          # field and margin
built = reach + 0.6             # as the attacker's C1 (the generator pads by 0.75 mm itself)
box = (cx - built, cx + built, cy - built, cy + built)
ves = eye.vessel_samples((box[0] - 1.0, box[1] + 1.0, box[2] - 1.0, box[3] + 1.0))
out = dict(seed=seed, centre=[cx, cy], side=side, options={k: (list(v) if isinstance(v, tuple) else v) for k, v in OPT.items()},
           t_crit=eye.t["t_crit"], disc=[float(eye.disc[0]), float(eye.disc[1])], disc_radius=eye.disc_radius)
near_fovea = np.hypot(cx, cy) < built + 1.0

for bed in (1, 2, 3):
    n_fn, axis, stretch, kind, edge_distance, target = rig2.bed_fields(eye, bed, ves if bed == 1 else None)
    always = sl.ring_centres(eye) if (bed == 1 and near_fovea) else None
    mesh = sl.plexus_mesh(seed, sl.S_CELL + 10 * bed, box, n_fn, axis, stretch, kind, always)
    v, e = mesh["vertex"], mesh["edges"]
    length = np.hypot(*(v[e[:, 0]] - v[e[:, 1]]).T)
    alive = rig2.prune(v, e)
    # parts of the bed; small ones wholly inside go before the places are joined
    ea = e[alive]
    used = np.unique(ea); remap = np.full(len(v), -1); remap[used] = np.arange(len(used)); ee = remap[ea]; vv = v[used]
    ncomp, label = connected_components(sparse.coo_matrix((np.ones(len(ee)), (ee[:, 0], ee[:, 1])), shape=(len(vv), len(vv))), directed=False)
    lo = np.full((ncomp, 2), np.inf); hi = np.full((ncomp, 2), -np.inf)
    np.minimum.at(lo, label, vv); np.maximum.at(hi, label, vv)
    extent = (hi - lo).max(axis=1)
    inside = (lo[:, 0] > box[0] + 0.3) & (hi[:, 0] < box[1] - 0.3) & (lo[:, 1] > box[2] + 0.3) & (hi[:, 1] < box[3] - 0.3)
    small = inside & (extent < 0.5)
    la = length[alive]
    comp_len = np.bincount(label[ee[:, 0]], weights=la, minlength=ncomp)
    keep_edge = ~small[label[ee[:, 0]]]
    mid = 0.5 * (vv[ee[:, 0]] + vv[ee[:, 1]])
    infield = (np.abs(mid[:, 0] - cx) < side / 2) & (np.abs(mid[:, 1] - cy) < side / 2)
    g = np.linspace(-side / 2, side / 2, 200); gx, gy = np.meshgrid(cx + g, cy + g); grid = np.column_stack([gx.ravel(), gy.ravel()])
    tgt = target(grid)
    field_len = np.bincount(label[ee[:, 0]], weights=la * infield, minlength=ncomp)
    deg = np.bincount(ee[keep_edge].ravel(), minlength=len(vv))
    vin = (np.abs(vv[:, 0] - cx) < side / 2) & (np.abs(vv[:, 1] - cy) < side / 2) & (deg > 0)
    row = dict(target_mean_min_max=[float(tgt.mean()), float(tgt.min()), float(tgt.max())], share_of_field_with_bed=float((tgt > 0).mean()),
               made_mm_per_mm2=float(la[infield & keep_edge].sum() / side**2),
               made_over_target=float(la[infield & keep_edge].sum() / side**2 / max(tgt.mean() * sl.P["primitive_excess"][bed - 1], 1e-9)),
               blind_removed_share=float(length[~alive][((np.abs(0.5 * (v[e[~alive, 0]] + v[e[~alive, 1]]) - np.array([cx, cy])) < side / 2).all(axis=1))].sum() / max(la[infield].sum(), 1e-9)),
               parts_in_field=int((field_len > 0).sum()), largest_part_share=float(field_len.max() / max(field_len.sum(), 1e-9)),
               small_parts_removed=int((small & (field_len > 0)).sum()), small_removed_share=float(field_len[small].sum() / max(field_len.sum(), 1e-9)),
               small_removed_sizes_mm=sorted([round(float(x), 2) for x in comp_len[small & (field_len > 0)]], reverse=True)[:10],
               junctions_two_way_share=float((deg[vin] == 2).mean()) if vin.any() else None,
               junctions_four_way_share=float((deg[vin] >= 4).mean()) if vin.any() else None)
    # places of the plan
    pitch, stream = (0.25, 901) if bed < 3 else (0.20, 903)
    pbox = (cx - reach, cx + reach, cy - reach, cy + reach)
    q, ci, cj = rig2.lattice(seed, pitch, 0.2, pbox, stream)
    k0 = kind(q)
    tl0 = target(q)
    q2, ok, moved = rig2.move_to_kind0(seed, q, ci, cj, kind, target, OPT["place_least"])
    row.update(lattice_cells=int(len(q)), cells_where_the_bed_has_enough=int((tl0 >= OPT["place_least"]).sum()),
               of_them_point_not_kind_0=int(((tl0 >= OPT["place_least"]) & (k0 != 0)).sum()),
               places_exist=int(ok.sum()), moved=int((moved > 0).sum()),
               moved_um_median_max=[float(1e3 * np.median(moved[moved > 0])), float(1e3 * moved.max())] if (moved > 0).any() else None,
               cells_with_bed_but_no_place=int(((tl0 >= OPT["place_least"]) & ~ok).sum()))
    a, b = vv[ee[keep_edge, 0]], vv[ee[keep_edge, 1]]
    if ok.any() and len(a):
        d, which, foot = rig2.to_segments(q2[ok], a, b)
        loc = target(q2[ok])
        deg_k = np.bincount(ee[keep_edge].ravel(), minlength=len(vv))
        three = np.flatnonzero(deg_k == 3)
        from scipy.spatial import cKDTree as _T
        dj = _T(vv[three]).query(q2[ok])[0]
        row.update(to_junction_um_median_p95_p99_max=[float(1e3 * np.percentile(dj, x)) for x in (50, 95, 99, 100)], junction_beyond_0_20=int((dj > 0.20).sum()),
                   junction_beyond_0_30=int((dj > 0.30).sum()), junction_beyond_0_40=int((dj > 0.40).sum()),
                   target_where_junction_beyond_0_30=[round(float(x), 1) for x in np.sort(loc[dj > 0.30])[:20]])
        row.update(distance_um_median_p95_p99_max=[float(1e3 * np.percentile(d, x)) for x in (50, 95, 99, 100)],
                   beyond_0_12=int((d > 0.12).sum()), beyond_0_20=int((d > 0.20).sum()), beyond_0_30=int((d > 0.30).sum()),
                   target_where_beyond_0_12=[round(float(x), 1) for x in np.sort(loc[d > 0.12])[:30]],
                   target_where_beyond_0_20=[round(float(x), 1) for x in np.sort(loc[d > 0.20])[:30]])
        # with the places joined: which parts hold a feeding / a draining place (beds 1, 2: alternate cells)
        if bed < 3:
            feeding = ((ci + cj) % 2 == 0)[ok]
            comp_place = label[ee[keep_edge][which, 0]]
            has_f = np.zeros(ncomp, bool); has_f[comp_place[feeding & (d <= 0.30)]] = True
            has_d = np.zeros(ncomp, bool); has_d[comp_place[~feeding & (d <= 0.30)]] = True
            rest = inside & ~small & (field_len > 0)
            row.update(parts_left_wholly_inside=int(rest.sum()), of_them_feeding_only=int((rest & has_f & ~has_d).sum()),
                       of_them_draining_only=int((rest & ~has_f & has_d).sum()), of_them_no_place=int((rest & ~has_f & ~has_d).sum()),
                       their_share_of_bed=float(field_len[rest & ~(has_f & has_d)].sum() / max(field_len.sum(), 1e-9)),
                       their_extents_mm=[round(float(x), 2) for x in extent[rest & ~(has_f & has_d)]][:10])
    out[f"bed{bed}"] = row
out["seconds"] = round(time.time() - t0, 1)
name = f"x5_{seed}_{cx}_{cy}_{side}_pl{OPT['place_least']}.json"
json.dump(out, open(name, "w"), indent=1)
for bed in (1, 2, 3):
    r = out[f"bed{bed}"]
    print(f"bed {bed}: target {r['target_mean_min_max'][0]:.1f} ({r['target_mean_min_max'][1]:.1f}..{r['target_mean_min_max'][2]:.1f}), bed on {100*r['share_of_field_with_bed']:.0f} % of field, made {r['made_mm_per_mm2']:.1f} "
          f"({r['made_over_target']:.2f} of target x excess) | blind {100*r['blind_removed_share']:.2f} % | parts {r['parts_in_field']} largest {r['largest_part_share']:.3f} small removed {r['small_parts_removed']} "
          f"({100*r['small_removed_share']:.2f} %) | 2-way {100*(r['junctions_two_way_share'] or 0):.1f} % 4-way {100*(r['junctions_four_way_share'] or 0):.1f} %")
    print(f"     places: cells {r['lattice_cells']} enough bed {r['cells_where_the_bed_has_enough']} (not kind 0: {r['of_them_point_not_kind_0']}) exist {r['places_exist']} moved {r['moved']} {r.get('moved_um_median_max')} lost {r['cells_with_bed_but_no_place']}"
          f" | to capillary um p50/p95/p99/max {[round(x) for x in r.get('distance_um_median_p95_p99_max', [])]} | beyond 0.12: {r.get('beyond_0_12')} 0.20: {r.get('beyond_0_20')} 0.30: {r.get('beyond_0_30')} targets there {r.get('target_where_beyond_0_20')}")
    print(f"     to the nearest junction of three vessels um p50/p95/p99/max {[round(x) for x in r.get('to_junction_um_median_p95_p99_max', [])]} | beyond 0.20: {r.get('junction_beyond_0_20')} 0.30: {r.get('junction_beyond_0_30')} 0.40: {r.get('junction_beyond_0_40')} targets there {r.get('target_where_junction_beyond_0_30')}")
    if bed < 3 and "parts_left_wholly_inside" in r:
        print(f"     parts left wholly inside {r['parts_left_wholly_inside']}: feeding only {r['of_them_feeding_only']}, draining only {r['of_them_draining_only']}, no place {r['of_them_no_place']}; share of bed {100*r['their_share_of_bed']:.2f} % extents {r['their_extents_mm']}")
print("seconds", out["seconds"])
