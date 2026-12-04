"""Are the Edinburgh regions (called superficial) more like the superficial slab of ROSE-1 or like its
slab of both complexes? The same cut-outs of 91 x 91 px from each ROSE-1 slab, measured with the
rule for cut-outs, beside the Edinburgh regions. Numbers only; nothing of a picture is stored.

    python -I rose_slab_tiles.py OUT.json
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_run as mr
import measures as ms
import realdata as rd

KEYS = ["grey_p50", "grey_p50_rel", "grey_p05_rel", "grey_p25_rel", "grey_p75_rel", "grey_black_share", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_gap_rel", "ridge_contrast", "ridge_fwhm_um", "ridge_beading_cv",
        "density", "skeleton_mm_per_mm2", "gap_distance_mean_um", "ridge_mm_per_mm2", "acf_x1", "acf_x2", "acf_y1", "spectrum_centroid_cyc_per_mm", "V"]  # fmt: skip
sup_rows = {r["key"]: r for r in map(json.loads, open(HERE.parent / "work/measured/real__angiovue_3mm.jsonl")) if r["slab"] == "superficial"}
collected = {"superficial": [], "deep": [], "all": []}
for item in rd.scans("angiovue_3mm"):
    zone = sup_rows[item["key"]]
    for slab in collected:
        img = rd.read_grey(item["slabs"][slab])
        for name, tile in mr.region_tiles(img, zone["zone_row"], zone["zone_col"]).items():
            collected[slab].append(mr.flat(ms.measure_picture(tile, item["um"], None, region_only=True)))
edinburgh = [json.loads(l) for l in open(HERE.parent / "work/measured/real__angiovue_regions.jsonl")]
out = {}
for name, rows in [("Edinburgh regions", edinburgh)] + [(f"ROSE-1 cut-outs, {slab}", rows) for slab, rows in collected.items()]:
    entry = {"n": len(rows)}
    for k in KEYS:
        v = np.array([r[k] for r in rows if r.get(k) is not None and np.isfinite(r[k])], dtype=float)
        entry[k] = {"median": float(np.median(v)), "q25": float(np.percentile(v, 25)), "q75": float(np.percentile(v, 75))}
    out[name] = entry
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
names = list(out)
print("quantity".ljust(30), " | ".join(n.ljust(26) for n in names))
for k in KEYS:
    print(k.ljust(30), " | ".join(f"{out[n][k]['median']:.3f} ({out[n][k]['q25']:.3f}-{out[n][k]['q75']:.3f})".ljust(26) for n in names))
