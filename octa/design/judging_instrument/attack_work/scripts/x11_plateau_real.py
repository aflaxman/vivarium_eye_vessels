"""X11: does the plateau of a wide vessel rise with its calibre in real pictures, as the chain makes it rise?

The judge's `wide_vessel_measures` gives, per piece of 100 um of a wide vessel, its width at half height and
its plateau. Per picture the plateau is divided by V of the picture; pieces are pooled over the pictures of a
set and read in classes of width. Real sets (open data only): Edmond controls (AngioVue HD 6 mm), AROMA 6 mm
and 3 mm graded Good (PLEX Elite). Chain: the renderings of X4 and X10 of the same presets.
Run with python -I (the real files are downloaded data).

    python -I x11_plateau_real.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import chain as ch  # puts the judge's measure_code on the path

import measures as ms
import realdata as rd

OUT = HERE.parent / "x11_plateau_real.json"
CLASSES = [(35, 50), (50, 65), (65, 80), (80, 100), (100, 140)]


def pieces(img, um, device):
    valid = rd.valid_mask(device, img.shape)
    wide = ms.wide_vessels(img, um, valid)
    if wide is None:
        return []
    detail = ms.wide_vessel_measures(img, um, valid, wide).get("_wide_detail", [])
    return [(m["fwhm_um"], m["plateau"] / wide["V"]) for m in detail if np.isfinite(m.get("fwhm_um", np.nan)) and np.isfinite(m.get("plateau", np.nan))]


def summary(items):
    w = np.array([a for a, _ in items])
    q = np.array([b for _, b in items])
    out = {"pieces": int(len(items))}
    rows = []
    for lo, hi in CLASSES:
        pick = (w >= lo) & (w < hi)
        rows.append({"width_um": [lo, hi], "pieces": int(pick.sum()), "plateau_over_V_median": float(np.median(q[pick])) if pick.sum() >= 8 else None})
    out["classes"] = rows
    if len(items) >= 30:
        slope, intercept = np.polyfit(w, q, 1)
        rng = np.random.default_rng(0)
        boot = [np.polyfit(w[i], q[i], 1)[0] for i in (rng.integers(0, len(w), len(w)) for _ in range(300))]
        out["slope_per_10um"] = float(10 * slope)
        out["slope_per_10um_se"] = float(10 * np.std(boot))
    return out


result = {}
for device, um in (("angiovue_6mm_hd", 15.0), ("plex_6mm", 12.0), ("plex_3mm", 10.0)):
    items = []
    count = 0
    for item in rd.scans(device):
        if item.get("quality", "Good") != "Good" or "superficial" not in item["slabs"]:
            continue
        items += pieces(rd.read_grey(item["slabs"]["superficial"]), um, device)
        count += 1
    result[f"real_{device}"] = {"pictures": count, **summary(items)}
    for folder, pattern in (("x4", f"{device}__mesh_2001_{'6' if '6mm' in device else '3'}__sat__s*__superficial.png"), ("x10", f"{device}__units_2001_{'6' if '6mm' in device else '3'}__*__s*__superficial.png")):
        files = sorted((HERE.parent / folder).glob(pattern))
        files = [f for f in files if "_alt" not in f.name and "_pr" not in f.name]
        if not files:
            continue
        items = []
        for f in files:
            items += pieces(ch.read_grey(f).astype(np.float32), um, device)
        result[f"chain_{device}_{folder}"] = {"pictures": len(files), **summary(items)}
for name, e in result.items():
    line = "; ".join(f"{c['width_um'][0]}-{c['width_um'][1]} um: {c['plateau_over_V_median']:.3f} (n {c['pieces']})" if c["plateau_over_V_median"] is not None else f"{c['width_um'][0]}-{c['width_um'][1]} um: - (n {c['pieces']})" for c in e["classes"])
    slope = f"slope {e['slope_per_10um']:+.4f} +- {e['slope_per_10um_se']:.4f} of V per 10 um" if "slope_per_10um" in e else ""
    print(f"{name:34s} pictures {e['pictures']:3d}, pieces {e['pieces']:5d} | {line} | {slope}")
OUT.write_text(json.dumps(result, indent=1) + "\n")
