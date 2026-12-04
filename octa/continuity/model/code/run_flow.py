"""Solve the twelve networks with red cells divided at the branches, under each law, and say how many
vessels carry few or no cells and which they are.

    python run_flow.py [NET ...]        -> work/flow/<net>__<law>.npz, out/flow_summary.json

Per net and law: per piece hd (discharge haematocrit), flow, tube haematocrit, speed of the red-cell
column; and a summary over the capillary vessels (roles capillary, terminal ring, capillary between beds,
radial peripapillary capillary, border arcade) whose middle lies in the 3 mm field.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rbc

HERE = Path(__file__).resolve().parent.parent
NETS = HERE / "work" / "nets"
FLOW = HERE / "work" / "flow"
FLOW.mkdir(parents=True, exist_ok=True)
ALL = [f"{d}_{s}_3" for d in ("lobules", "sprouts", "units") for s in range(6001, 6005)]
LAWS = ("none", "human", "rat_refit", "rat")
CAPILLARY_ROLES = {"capillary", "terminal ring", "capillary between beds", "radial peripapillary capillary", "border arcade"}
V_PUBLISHED = 1.3  # mm/s: red cells in parafoveal capillaries (adaptive optics; depth and flow table, row 33)


def load(net):
    nodes = pd.read_parquet(NETS / f"{net}_nodes.parquet").reset_index(drop=True)
    segments = pd.read_parquet(NETS / f"{net}_segments.parquet")
    meta = json.loads((NETS / f"{net}.json").read_text())
    return nodes, segments, meta


def weighted_quantile(v, w, q):
    order = np.argsort(v)
    c = np.cumsum(w[order])
    return float(np.interp(q * c[-1], c, v[order]))


def summarise(net, nodes, segments, meta, out) -> dict:
    roles = meta["roles"]
    cap_role = np.isin(segments["role"].to_numpy(), [i for i, r in enumerate(roles) if r in CAPILLARY_ROLES])
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    xyz = nodes[["x", "y", "depth"]].to_numpy(float)
    length = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    mid = 0.5 * (xyz[a] + xyz[b])
    in_field = (np.abs(mid[:, 0]) <= 1.5) & (np.abs(mid[:, 1]) <= 1.5)
    bed = segments["bed"].to_numpy()
    use = cap_role & in_field & out["in_system"] & np.isfinite(out["hd"])
    v = out["vessel_of_piece"]
    # per vessel: length in the field, haematocrit, flow, speed, lumen
    nv = int(v.max()) + 1
    vl = np.bincount(v[use], weights=length[use], minlength=nv)
    has = vl > 0
    hd = out["vessel"]["hd"][has]
    q = out["vessel"]["flow"][has]
    d = out["vessel"]["d_um"][has]
    w = vl[has]
    whole = out["vessel"]["length_mm"][has]
    tube = hd * rbc.fahraeus(d, hd)
    line = tube * np.pi * (d / 2000.0) ** 2 / rbc.RBC_VOLUME_MM3  # cells per mm
    red_flux = q * hd / rbc.RBC_VOLUME_MM3  # cells per s
    speed = q / (np.pi * np.maximum(d / 2000.0 - 0.0009, 0.25 * d / 2000.0) ** 2)
    vbed = np.zeros(nv, int)
    np.maximum.at(vbed, v[use], bed[use])
    vbed = vbed[has]
    mean_line = float((line * w).sum() / w.sum())
    mean_flux = float((red_flux * w).sum() / w.sum())
    mean_speed = float((speed * w).sum() / w.sum())
    res = {
        "vessels": int(has.sum()), "capillary_mm_in_field": float(w.sum()),
        "speed_red_mm_s": {"mean": mean_speed, "median": weighted_quantile(speed, w, 0.5), "sd_over_mean": float(np.sqrt((w * (speed - mean_speed) ** 2).sum() / w.sum()) / mean_speed)},
        "blood_flow_pl_s": {"mean": float((q * w).sum() / w.sum() * 1e6), "median": weighted_quantile(q, w, 0.5) * 1e6},
        "hd": {"mean": float((hd * w).sum() / w.sum()), "q10": weighted_quantile(hd, w, 0.1), "q50": weighted_quantile(hd, w, 0.5), "q90": weighted_quantile(hd, w, 0.9)},
        "cells_per_mm_as_solved": mean_line,
        "red_flux_cells_s": {"mean": mean_flux, "sd_over_mean": float(np.sqrt((w * (red_flux - mean_flux) ** 2).sum() / w.sum()) / mean_flux)},
        "share_of_length": {
            "no_cells": float(w[hd <= 0].sum() / w.sum()),
            "line_density_under_0.1_of_mean": float(w[line < 0.1 * mean_line].sum() / w.sum()),
            "line_density_under_0.2_of_mean": float(w[line < 0.2 * mean_line].sum() / w.sum()),
            "line_density_under_0.33_of_mean": float(w[line < 0.33 * mean_line].sum() / w.sum()),
            "line_density_under_0.5_of_mean": float(w[line < 0.5 * mean_line].sum() / w.sum()),
            "red_flux_under_0.1_of_mean": float(w[red_flux < 0.1 * mean_flux].sum() / w.sum()),
            "red_flux_under_0.2_of_mean": float(w[red_flux < 0.2 * mean_flux].sum() / w.sum()),
            "red_flux_under_0.33_of_mean": float(w[red_flux < 0.33 * mean_flux].sum() / w.sum()),
            "speed_under_0.1_of_mean": float(w[speed < 0.1 * mean_speed].sum() / w.sum()),
            "speed_under_0.2_mm_s_when_the_median_is_1.3": float(w[speed < 0.2 / V_PUBLISHED * weighted_quantile(speed, w, 0.5)].sum() / w.sum()),
        },
        "by_bed_share_line_under_0.33": {str(k): float(w[(vbed == k) & (line < 0.33 * mean_line)].sum() / max(w[vbed == k].sum(), 1e-12)) for k in range(5)},
        "by_bed_mm": {str(k): float(w[vbed == k].sum()) for k in range(5)},
    }
    # are the vessels with few cells the short ones (cross-links between neighbours are under 60 um)?
    short = whole < 0.06
    low = line < 0.33 * mean_line
    res["short_vessels_under_60um"] = {"share_of_length": float(w[short].sum() / w.sum()), "share_of_them_with_line_under_0.33": float(w[short & low].sum() / max(w[short].sum(), 1e-12)),
                                       "share_of_the_longer_with_line_under_0.33": float(w[~short & low].sum() / max(w[~short].sum(), 1e-12)), "share_of_the_low_length_that_is_short": float(w[short & low].sum() / max(w[low].sum(), 1e-12))}
    cross_path = NETS / f"{net}_cross.npy"
    if cross_path.exists():
        cross = np.load(cross_path)
        vc = np.bincount(v[use], weights=(length * cross)[use], minlength=nv)[has] / np.maximum(w, 1e-12) > 0.5
        res["cross_links_of_the_design"] = {"share_of_length": float(w[vc].sum() / w.sum()), "share_of_them_with_line_under_0.33": float(w[vc & low].sum() / max(w[vc].sum(), 1e-12)),
                                            "share_of_the_ways_with_line_under_0.33": float(w[~vc & low].sum() / max(w[~vc].sum(), 1e-12)), "share_of_the_low_length_that_is_cross_link": float(w[vc & low].sum() / max(w[low].sum(), 1e-12)),
                                            "median_line_density_over_mean_cross": weighted_quantile(line[vc] / mean_line, w[vc], 0.5), "median_line_density_over_mean_ways": weighted_quantile(line[~vc] / mean_line, w[~vc], 0.5),
                                            "median_red_flux_over_mean_cross": weighted_quantile(red_flux[vc] / mean_flux, w[vc], 0.5), "median_red_flux_over_mean_ways": weighted_quantile(red_flux[~vc] / mean_flux, w[~vc], 0.5)}
    return res


def main():
    nets = sys.argv[1:] or ALL
    path = HERE / "out" / "flow_summary.json"
    summary = json.loads(path.read_text()) if path.exists() else {}
    for net in nets:
        nodes, segments, meta = load(net)
        for law in LAWS:
            key = f"{net}/{law}"
            target = FLOW / f"{net}__{law}.npz"
            if key in summary and target.exists():
                continue
            start = time.time()
            out = rbc.solve_network(nodes, segments, law)
            entry = {"record": out["record"], "seconds": round(time.time() - start, 1), **summarise(net, nodes, segments, meta, out)}
            if law == "none":
                given = segments["flow"].to_numpy(float)
                m = out["in_system"] & (np.abs(given) > 0)
                rel = np.abs(out["flow"][m] - given[m]) / np.maximum(np.abs(given[m]), np.percentile(np.abs(given[m]), 20))
                entry["against_the_table"] = {"pieces": int(m.sum()), "median": float(np.median(rel)), "p99": float(np.percentile(rel, 99)), "largest": float(rel.max())}
            np.savez_compressed(target, hd=out["hd"].astype(np.float32), flow=out["flow"], tube=out["tube"].astype(np.float32), speed_red=out["speed_red"].astype(np.float32), vessel=out["vessel_of_piece"].astype(np.int32))
            summary[key] = entry
            path.write_text(json.dumps(summary, indent=1) + "\n")
            s = entry["share_of_length"]
            print(f"{key}: {entry['seconds']} s, rounds {entry['record']['rounds']}, last {entry['record']['last_step']}, speed median {entry['speed_red_mm_s']['median']:.3f} mm/s (SD/mean {entry['speed_red_mm_s']['sd_over_mean']:.2f}), flow {entry['blood_flow_pl_s']['mean']:.1f} pL/s, hd mean {entry['hd']['mean']:.3f} q10 {entry['hd']['q10']:.3f}, no cells {s['no_cells']:.4f}, line<0.33 {s['line_density_under_0.33_of_mean']:.4f}, flux<0.1 {s['red_flux_under_0.1_of_mean']:.4f}, flux SD/mean {entry['red_flux_cells_s']['sd_over_mean']:.2f}" + (f", vs table {entry['against_the_table']}" if law == "none" else ""), flush=True)


if __name__ == "__main__":
    main()
