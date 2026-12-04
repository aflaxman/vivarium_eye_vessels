"""A look at the two real AngioVue 3 mm sets side by side (cut-outs of 91 x 91 px, same scale).
The sheet shows ROSE-1 pictures: it is written to the restricted folder only."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import realdata as rd
from sheet_tool import read_grey, sheet

RESTRICTED = rd.OCTA / "restricted/_sheets/judging_instrument"
folder = rd.DATA / "giarratano_edinburgh/unpacked/original_images"
tiles = [(f"Giarratano region {n}", read_grey(folder / f"{n}.tif")) for n in (2, 9, 16, 23, 30, 37, 44, 51)]
items = rd.scans("angiovue_3mm")
step = max(1, len(items) // 8)
for i, item in enumerate(items[::step][:8]):
    img = rd.read_grey(item["slabs"]["superficial"])
    c = img.shape[0] // 2
    tiles.append((f"ROSE-1 cut-out {i + 1}, beside the fovea", img[c - 45 : c + 46, c + 45 : c + 136]))
sheet(tiles, 8, RESTRICTED / "look_two_real_sets_angiovue_3mm.png", scale=3, title="AngioVue 3 mm superficial, 91 x 91 px: Giarratano et al. (top), ROSE-1 (bottom)")
rows = {"giarratano": [json.loads(l) for l in open(HERE.parent / "work/measured/real__angiovue_regions.jsonl")], "rose tiles": [r for r in map(json.loads, open(HERE.parent / "work/measured/real__angiovue_3mm.jsonl")) if r["slab"] == "superficial_region"]}
for name, rr in rows.items():
    for key in ("skeleton_mm_per_mm2", "density", "ridge_brightness_rel", "grey_p50", "V"):
        v = np.array([r[key] for r in rr if r.get(key) is not None and np.isfinite(r[key])])
        print(name, key, "n", len(v), "p10 %.3f p25 %.3f p50 %.3f p75 %.3f p90 %.3f" % tuple(np.percentile(v, [10, 25, 50, 75, 90])))
