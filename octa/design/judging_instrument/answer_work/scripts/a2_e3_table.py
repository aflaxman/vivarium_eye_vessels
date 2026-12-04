"""A2: the table of E3 (A3, superficial slab, three networks) with the looks by height and the limit of 8 looks.

For each of the judge's bed-coded networks: occupancy with the looks array, then for each variant the
speckled projection of two (or more) seeds, E3's display (white per picture: 99th percentile of the
superficial slab at grey 209), measured with the judge's measure_scan. No static noise (as the first
checkpoint has it). Variants: cells (E3), cells_max8, frac, frac_max8 (see a1_looks_synthetic.py).

    python a2_e3_table.py NET [SEEDS] [flow]
"""
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain2 as c2
from chain2 import ch

import measure_run as mr

net = sys.argv[1]
seeds = range(1, 1 + int(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2].isdigit() else (1, 2)
flow = "flow" in sys.argv[2:]
device = "angiovue_3mm"
dev = ch.DEVICES[device]
CV = 0.45
VARIANTS = {
    "cells": dict(frac=False, looks_max=np.inf),
    "cells_max8": dict(frac=False, looks_max=8.0),
    "frac": dict(frac=True, looks_max=np.inf),
    "frac_max8": dict(frac=True, looks_max=8.0),
}
KEYS = ["V", "grey_p50_rel", "grey_p99", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "wide_grain_r1", "ridge_gap_rel", "density", "skeleton_mm_per_mm2", "wide_fwhm_um", "ridge_fwhm_um", "wide_edge_10_90_um", "zone_area_mm2", "acf_x1"]
t0 = time.time()
nodes, segments, meta = ch.load_cached(net)
cover, moving, looks, info = c2.occupancy_looks(nodes, segments, dev, flow=flow)
t_occ = time.time() - t0
print(net, "segments", len(segments), info, "occupancy", round(t_occ, 1), "s", flush=True)
out = {"net": net, "flow": flow, "segments": int(len(segments)), "occupancy_s": t_occ, "variants": {}}
for name, v in VARIANTS.items():
    t1 = time.time()
    sig3 = c2.signals_looks(cover, moving, looks if v["frac"] else None, dev)
    t_sig = time.time() - t1
    rows = []
    for seed in seeds:
        F, C = c2.project_looks(sig3, dev, CV, seed, looks_max=v["looks_max"])
        pics, white = ch.display_e3(F, dev)
        m = mr.measure_scan({k: p.astype(np.float32) for k, p in pics.items()}, dev.pitch_um, device)
        row = {"white_linear": white, "white_over_g8": white / ch.plateau_gain(CV, 8)}
        for slab in ("superficial", "deep", "all"):
            row[slab] = {k: (float(m[slab][k]) if m[slab].get(k) is not None else None) for k in KEYS if k in m[slab]}
        rows.append(row)
    mean = {slab: {k: float(np.nanmean([r[slab].get(k, np.nan) if r[slab].get(k) is not None else np.nan for r in rows])) for k in KEYS} for slab in ("superficial", "deep", "all")}
    out["variants"][name] = {"signals_s": t_sig, "seeds": rows, "mean": mean, "white_over_g8": float(np.mean([r["white_over_g8"] for r in rows]))}
    s = mean["superficial"]
    print(f"  {name:11s} white/g8 {out['variants'][name]['white_over_g8']:.3f}  V {s['V']:.0f}  ridges {s['ridge_brightness_rel']:.3f}  p10 {s['ridge_brightness_p10_rel']:.3f}  beading {s['ridge_beading_cv']:.3f}  grain {s['wide_grain_cv']:.3f}  median {s['grey_p50_rel']:.3f}  density {s['density']:.3f}  skeleton {s['skeleton_mm_per_mm2']:.1f}  wide {s['wide_fwhm_um']:.1f} um  ridge {s['ridge_fwhm_um']:.1f} um  | deep ridges {mean['deep']['ridge_brightness_rel']:.3f}  all median {mean['all']['grey_p50_rel']:.3f}  (signals {t_sig:.1f} s)", flush=True)
    del sig3
out["peak_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
out["seconds"] = time.time() - t0
(Path(__file__).resolve().parent.parent / "out" / f"a2_e3_table_{net}{'_flow' if flow else ''}.json").write_text(json.dumps(out, indent=1) + "\n")
print("seconds", round(out["seconds"], 1), "peak MB", round(out["peak_mb"]))
