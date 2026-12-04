import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
for design in sys.argv[1:]:
    print("==========", design)
    for v in ("faz", "dropout", "deep", "veins"):
        p = HERE / design / "logs" / f"3011_fovea3_{v}.reach.json"
        if not p.exists():
            print(v, "missing"); continue
        d = json.loads(p.read_text())
        print(f"--- {v}: zone area {d['zone_area_before_mm2']:.3f} -> {d['zone_area_after_mm2']:.3f}")
        for r in d["rows"]:
            k = r["of_the_kept"]
            print(f"  {r['where']:28s} segs {r['segments_before']:6d}->{r['segments_after']:6d} cap mm {r['capillary_length_before_mm']:7.2f}->{r['capillary_length_after_mm']:7.2f} kept {r['kept_in_place_share']:.4f} new {r['new_segments_after']:5d} | depth same {k['same_depth_share']:.3f} (max {k['largest_depth_shift_um'] if k['largest_depth_shift_um'] is None else round(k['largest_depth_shift_um'],2)} um) lumen same {k['same_lumen_share']:.3f} (1%: {k['lumen_within_1_percent_share']:.3f}) flow 2%: {k['flow_within_2_percent_share']:.3f} 10%: {k['flow_within_10_percent_share']:.3f}")
            if v in ("dropout", "deep") and r["where"].startswith("inside"):
                print("      after by bed:", {b: round(x, 2) for b, x in r["capillary_length_after_by_bed_mm"].items()}, "before by bed:", {b: round(x, 2) for b, x in r["capillary_length_before_by_bed_mm"].items()}, "non-capillary after mm:", round(r["not_capillary_length_after_mm"], 2), "drawn:", round(r["drawn_length_after_mm"], 2))
