import json, sys
m = json.load(open(sys.argv[1]))
b = m["basic"]["parafoveal_ring_0.5_to_1.4mm"]["beds"]
print("ring 0.5-1.4 by calibre svp/icp/dcp:", [round(b[k]["capillaries_by_calibre_mm_per_mm2"], 2) for k in ("superficial", "intermediate", "deep")], "nfl", round(b["nerve fibre layer"]["capillaries_by_calibre_mm_per_mm2"], 2), "connecting", round(b["connecting"]["capillaries_by_calibre_mm_per_mm2"], 2), "all not drawn", round(b["connecting"]["all_vessels_not_drawn_mm_per_mm2"], 2))
r = m["basic"]["rings_about_the_centre"]
print("rings:", {k: {kk[:22]: round(vv, 1) for kk, vv in v.items() if "capillaries" in kk and any(s in kk for s in ("superficial", "intermediate", "deep")) and "and" not in kk} for k, v in r.items()} if isinstance(r, dict) else r)
t = m["basic"].get("tiles_of_0.3mm")
print("tiles 0.3:", {k[:40]: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()} if isinstance(t, dict) else t)
