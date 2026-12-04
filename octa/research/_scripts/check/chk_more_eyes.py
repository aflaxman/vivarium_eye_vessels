"""The headline numbers of the two macular fields on further eyes (not cached): how far are
the six eyes of the report from the average eye of the model?
python chk_more_eyes.py SEED [SEED ...] -> out/more_eyes.json (appended per seed)"""
import json, sys, time
import numpy as np
from scipy.spatial import cKDTree
import chk_lib as L
from chk_measure import segment_sets, tissue_grid
from vivarium_eye_vessels.retina import ARTERY, VEIN, plexus, network

path = L.OUT / "more_eyes.json"
done = json.load(open(path)) if path.exists() else {}
for seed in [int(s) for s in sys.argv[1:]]:
    if str(seed) in done:
        continue
    t0 = time.perf_counter()
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    net = L.Net(nodes)
    anat = state["anat"]
    pts = np.asarray(state["pts"], float)
    sets = segment_sets(net)
    rec = {"eye": {k: float(v) for k, v in anat["eye"].items()}, "nodes": int(net.n), "length_mm": float(net.seg_len.sum()), "thinnest_um": float(net.seg_diam.min()), "sites": int(len(pts)), "steps": int(state["step"]), "shared_edges_left": int(state.get("shared_edges_left", 0))}
    faz_area = L.faz_area(anat["faz"])
    rec["faz_area_mm2"] = faz_area
    origin = np.zeros((1, 2))
    rec["fovea_to_nearest_um"] = float(min(sets[ARTERY].distance(origin, k=32)[0], sets[VEIN].distance(origin, k=32)[0]) * 1000)
    for name, field in L.fields_of(state).items():
        area = (2 * field[2]) ** 2
        inside = L.in_field(net.xy, field)
        grid = tissue_grid(field)
        tissue = ~L.inside_faz(grid, anat["faz"]) & ~(np.hypot(*(grid - np.asarray(anat["disc"], float)).T) < anat["disc_radius"])
        d = np.minimum(sets[ARTERY].distance(grid), sets[VEIN].distance(grid))[tissue] * 1000
        clipped = L.clipped_length(net.p0, net.p1, field)
        ta = np.flatnonzero(inside & net.terminal & (net.vtype == ARTERY))
        tv_all = np.flatnonzero(net.terminal & (net.vtype == VEIN))
        f = {
            "terminals_artery": int(len(ta)),
            "terminals_vein": int((inside & net.terminal & (net.vtype == VEIN)).sum()),
            "terminals_per_mm2": float((inside & net.terminal).sum() / area),
            "artery_terminal_to_vein_terminal_um_median": float(np.median(cKDTree(net.xy[tv_all]).query(net.xy[ta])[0]) * 1000),
            "tissue_median": float(np.median(d)), "tissue_p90": float(np.percentile(d, 90)), "tissue_p99": float(np.percentile(d, 99)), "tissue_max": float(d.max()),
            "share_gt50": float((d > 50).mean()), "share_gt100": float((d > 100).mean()),
            "length_all": float(clipped.sum() / area),
            "length_lt15": float(clipped[net.seg_diam < 15].sum() / area),
            "length_15to30": float(clipped[(net.seg_diam >= 15) & (net.seg_diam < 30)].sum() / area),
            "length_30to60": float(clipped[(net.seg_diam >= 30) & (net.seg_diam < 60)].sum() / area),
            "length_gt60": float(clipped[net.seg_diam >= 60].sum() / area),
            "sites_per_mm2_outside_faz": float(L.in_field(pts, field).sum() / (area - (faz_area if name.startswith("fovea") else 0.0))),
        }
        rec[name] = f
    done[str(seed)] = rec
    json.dump(done, open(path, "w"), indent=1)
    print(f"seed {seed}: {time.perf_counter() - t0:.1f} s", flush=True)
