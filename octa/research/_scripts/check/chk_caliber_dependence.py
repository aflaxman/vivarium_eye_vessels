"""Do positions, lengths and centreline distances depend on the caliber trait of the eye?
The geometry of seeds 2001 and 2002 with the trait as drawn and with the trait taken out
(eye_caliber and eye_vein_to_artery set so that the eye has the calibers of the average eye)."""
import json
import numpy as np
import chk_lib as L
from chk_measure import segment_sets, tissue_grid
from vivarium_eye_vessels.retina import geometry, ARTERY, VEIN

out = {}
for seed in (2001, 2002):
    state, nodes = L.grow(seed)
    eye = state["anat"]["eye"]
    flat = geometry.vessel_nodes(state, {"eye_caliber": 1.0 / eye["caliber"], "eye_vein_to_artery": 1.0 / eye["vein_to_artery"]})
    a, b = L.Net(nodes), L.Net(flat)
    rec = {"caliber": eye["caliber"], "vein_to_artery": eye["vein_to_artery"], "rows": [a.n, b.n], "same_tree": bool(a.n == b.n and np.array_equal(a.parent, b.parent) and np.array_equal(a.site, b.site))}
    if rec["same_tree"]:
        move = np.hypot(*(a.xy - b.xy).T) * 1000
        rec["node_displacement_um"] = {"median": float(np.median(move)), "p90": float(np.percentile(move, 90)), "p99": float(np.percentile(move, 99)), "max": float(move.max()), "share_moved_more_than_1um": float((move > 1).mean())}
    rec["length_mm"] = [float(a.seg_len.sum()), float(b.seg_len.sum())]
    rec["terminals"] = [int(a.terminal.sum()), int(b.terminal.sum())]
    rec["stats_as_drawn"] = {k: nodes.attrs["stats"][k] for k in ("couples", "couples_side_by_side")}
    rec["stats_average_calibers"] = {k: flat.attrs["stats"][k] for k in ("couples", "couples_side_by_side")}
    field = L.fields_of(state)["fovea_3mm"]
    grid = tissue_grid(field)
    tissue = ~L.inside_faz(grid, state["anat"]["faz"])
    res = []
    for net in (a, b):
        sets = segment_sets(net)
        d = np.minimum(sets[ARTERY].distance(grid), sets[VEIN].distance(grid))[tissue] * 1000
        clipped = L.clipped_length(net.p0, net.p1, field)
        res.append({"tissue_median_um": float(np.median(d)), "tissue_p99_um": float(np.percentile(d, 99)), "length_mm_per_mm2": float(clipped.sum() / 9.0)})
    rec["fovea_3mm_as_drawn"], rec["fovea_3mm_average_calibers"] = res
    out[seed] = rec
print(json.dumps(out, indent=1))
json.dump(out, open(L.OUT / "caliber_dependence.json", "w"), indent=1)
