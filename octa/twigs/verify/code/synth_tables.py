"""Tables of the single straight lumens (verify/work/synth/*.json): what the renderer of the judging draws
for a lumen of a known size, by the colleague's measure and read directly at the known place.

    run.sh verify/code/synth_tables.py [TAG]   -> printed; verify/work/synth_tables_TAG.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
tag = sys.argv[1] if len(sys.argv) > 1 else "d160"
records = [json.loads(p.read_text()) for p in sorted((HERE / "work" / "synth").glob(f"{tag}_scene*__*.json"))]
out = {}


def med(values, digits=2):
    v = np.array([x for x in values if x is not None and np.isfinite(x)], float)
    return float("nan") if len(v) == 0 else round(float(np.median(v)), digits)


def iqr(values):
    v = np.array([x for x in values if x is not None and np.isfinite(x)], float)
    return (float("nan"), float("nan")) if len(v) == 0 else (float(np.percentile(v, 25)), float(np.percentile(v, 75)))


for device in sorted({r["device"] for r in records}):
    mine = [r for r in records if r["device"] == device]
    per_circle = "/".join("%.0f" % np.mean([r["crossings_per_circle"][c] for r in mine]) for c in ("0.60", "0.80", "1.00", "1.20"))
    stand = "/".join("%.1f" % np.mean([r["stand_out_per_circle"][c] for r in mine]) for c in ("0.60", "0.80", "1.00", "1.20"))
    print("\n=== %s: %d scenes; bed by his measure %.3f +- %.3f V, width %.1f um; capillary length %.1f mm/mm2; crossings per circle 0.6/0.8/1.0/1.2: %s; stand out (14 vessels are there): %s; V %.0f, from wide vessels in %.2f; centre off %.0f um; median grey %.0f" % (
        device, len(mine), np.mean([r["bed_brightness_median"] for r in mine]), np.mean([r["bed_brightness_robust_sd"] for r in mine]), np.mean([r["bed_width_median_um"] for r in mine]), np.mean([r["capillary_length_mm_per_mm2"] for r in mine]),
        per_circle, stand, np.mean([r["V"] for r in mine]), np.mean([r["V_from_wide_vessels"] for r in mine]), np.mean([r["centre_error_um"] for r in mine]), np.mean([r["grey_median"] for r in mine])))
    rows = [dict(v, scene=r["scene"]) for r in mine for v in r["vessels"]]
    print("lumen | n | found | HIS brightness (quartiles) | HIS width um (quartiles) | his width - lumen | stands out at excess 4 | z brightness, z width | straight (<= 1.03) | rms um | spoke | DIRECT top/V | direct FWHM um | linear top V | linear FWHM um | MINE persistence | mine width")
    block = {}
    for lumen in sorted({v["lumen_um"] for v in rows}):
        g = [v for v in rows if v["lumen_um"] == lumen]
        f = [v for v in g if v["found"]]
        b, w = iqr([v["brightness"] for v in f]), iqr([v["width_um"] for v in f])
        loc = np.array([v["length_over_chord"] for v in f if v.get("length_over_chord") is not None and np.isfinite(v["length_over_chord"])])
        entry = {
            "n": len(g), "found": float(np.mean([v["found"] for v in g])), "his_brightness": med([v["brightness"] for v in f]), "his_brightness_iqr": b, "his_width_um": med([v["width_um"] for v in f], 1), "his_width_iqr": w,
            "stands_out": float(np.mean([bool(v.get("stands_out")) for v in g])), "z_brightness": med([v["z_brightness"] for v in f], 1), "z_width": med([v["z_width"] for v in f], 1),
            "share_straight": float(np.mean(loc <= 1.03)) if len(loc) else float("nan"), "length_over_chord": med(loc, 3), "rms_um": med([v["rms_um"] for v in f], 1), "spoke": float(np.mean([bool(v.get("spoke")) for v in g])),
            "direct_top": med([v["direct_top_over_V"] for v in g]), "direct_fwhm_um": med([v["direct_fwhm_um"] for v in g], 1), "linear_top_V": med([v["linear_top_V"] for v in g]), "linear_fwhm_um": med([v["linear_fwhm_um"] for v in g], 1), "direct_edge_width_um": med([v.get("direct_edge_width_um") for v in g], 1), "linear_edge_width_um": med([v.get("linear_edge_width_um") for v in g], 1),
            "mine_persistence": med([v.get("mine_persistence") for v in g]), "mine_width_um": med([v.get("mine_width_um") for v in g], 1), "mine_rms_um": med([v.get("mine_rms_um") for v in g], 1),
        }
        for kind, name in ((1, "artery"), (2, "vein")):
            k = [v for v in f if v["kind"] == kind]
            entry[f"his_brightness_{name}"] = med([v["brightness"] for v in k])
            entry[f"his_width_{name}"] = med([v["width_um"] for v in k], 1)
            entry[f"stands_out_{name}"] = float(np.mean([bool(v.get("stands_out")) for v in g if v["kind"] == kind]))
        block[f"{lumen:.0f}"] = entry
        print(f"{lumen:5.0f} | {entry['n']:3d} | {entry['found']:.2f} | {entry['his_brightness']:.2f} ({b[0]:.2f} to {b[1]:.2f}) | {entry['his_width_um']:.1f} ({w[0]:.1f} to {w[1]:.1f}) | {entry['his_width_um'] - lumen:+.1f} | {entry['stands_out']:.2f} | {entry['z_brightness']:.1f}, {entry['z_width']:.1f} | {entry['share_straight']:.2f} | {entry['rms_um']:.1f} | {entry['spoke']:.2f} | {entry['direct_top']:.2f} | {entry['direct_fwhm_um']:.1f} | {entry['linear_top_V']:.2f} | {entry['linear_fwhm_um']:.1f} | {entry['mine_persistence']:.2f} | {entry['mine_width_um']:.1f} | edge width (Mo's way) displayed {entry['direct_edge_width_um']:.1f}, linear {entry['linear_edge_width_um']:.1f}")
    print("   by kind (artery with a free zone of 25 um / vein without): his brightness, his width, stands out")
    for lumen, entry in block.items():
        print(f"   {lumen:>3s}: {entry['his_brightness_artery']:.2f} / {entry['his_brightness_vein']:.2f}; {entry['his_width_artery']:.1f} / {entry['his_width_vein']:.1f} um; {entry['stands_out_artery']:.2f} / {entry['stands_out_vein']:.2f}")
    out[device] = block
(HERE / "work" / f"synth_tables_{tag}.json").write_text(json.dumps(out, indent=1) + "\n")
