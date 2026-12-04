"""show.py M.json : the numbers of a judge's measurement that I steer by (short)"""
import json, sys
m = json.load(open(sys.argv[1]))
def get(d, *keys):
    for k in keys:
        d = d.get(k) if isinstance(d, dict) else None
    return d
r3 = lambda v: round(v, 3) if isinstance(v, float) else v
if "basic" in m:
    b = m["basic"]["parafoveal_ring_0.5_to_1.4mm"]["beds"]
    print("RING 0.5-1.4 svp/icp/dcp:", [round(b[k]["capillaries_by_calibre_mm_per_mm2"], 1) for k in ("superficial", "intermediate", "deep")], "between beds (all)", round(b["connecting"]["all_vessels_not_drawn_mm_per_mm2"], 1))
if "wiring" in m:
    w = m["wiring"]; e = w["ends_and_islands"]; bs = w["both_sides"]; c = w["crossings_without_a_junction"]
    print("WIRING: blind", e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], "| tips bare", e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"],
          "| islands", e["islands (parts without a drawn vessel)"]["certain (no cut end)"], "| largest part", {k[:5]: round(v, 3) for k, v in e["share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)"].items()},
          "| no way", bs["on_no_way_from_an_artery_to_a_vein"], r3(bs["their_length_mm"]), "| one-sided parts", [v["parts"] for k, v in bs["parts_of_the_graph_of_vessels_not_drawn"].items() if "certain" in k])
    pr = c["pairs"]
    print("   same-bed crossings at one depth svp/icp/dcp:", [pr.get(f"{n} x {n}", {}).get("at_one_depth") for n in ("superficial bed", "intermediate bed", "deep bed")],
          "| icp x icp en face /mm2", r3(get(pr, "intermediate bed x intermediate bed", "cross_en_face_per_mm2")), "| not drawn x drawn at one depth /mm2", r3(c["not_drawn_against_drawn_at_one_depth_per_mm2"]),
          "| svp x vein", get(pr, "superficial bed x drawn vein", "at_one_depth"), "svp x artery", get(pr, "superficial bed x drawn artery", "at_one_depth"), "| icp x between", get(pr, "intermediate bed x vessel between beds", "at_one_depth"))
if "free" in m:
    for k, row in m["free"]["profiles"].items():
        if "plateau_90_to_150um_mm_per_mm2" not in row: continue
        print("FREE", k.ljust(16), "plateau", round(row["plateau_90_to_150um_mm_per_mm2"], 1), "half at", row.get("zone_width_um (profile first reaches half of the plateau)"),
              "missing", r3(row.get("zone_width_um (missing length below the plateau out to 90 um, per side)")), "within20", r3(row["density_within_20um_of_the_wall_over_plateau"]), "20-40", r3(row["density_20_to_40um_over_plateau"]),
              "| prof 0..90:", [round(v) if v is not None else None for v in row["profile_mm_per_mm2 (rings of 5 um from -10 um)"][2:20]])
if "zone" in m:
    z = m["zone"]; d = z.get("declared_outline", {})
    rg = z.get("ring_of_the_projection_of_all_vessels", {})
    print("ZONE: over declared", r3(d.get("measured_over_declared_area")), "deepest inside um", r3(d.get("deepest_vessel_inside_um")), "more than 3um inside mm", r3(d.get("vessel_length_more_than_3um_inside_mm")),
          "| ring closed", rg.get("closed_by_junctions (the largest connected part alone encloses the centre)"), "parts", rg.get("connected_parts_of_the_ring_segments"))
    print("   ring:", {k[:28]: r3(v) for k, v in rg.items() if isinstance(v, (int, float)) and any(s in k for s in ("spoke", "sides", "free_ends_w", "four"))}, {k: r3(v) if not isinstance(v, dict) else {kk[:18]: r3(vv) for kk, vv in v.items()} for k, v in rg.items() if "side" in k.lower() or "spoke" in k.lower()})
    cb = z.get("superficial_capillaries_cos2_to_the_radius_in_bands_from_the_edge_um", {})
    print("   cos2 bands (mm, cos2):", {k: (round(v["length_mm"], 1), round(v["cos2"], 2)) for k, v in cb.items()})
    b = z.get("bands_from_the_outline", {}); r = z.get("rings_about_the_centre", {})
    print("   band 0-45 svp:", r3(get(b, "0-45um", "capillaries_superficial")), "| first 200/plateau svp+icp:", r3(z.get("first_200um_over_plateau (capillaries_superficial_and_intermediate)")),
          "| 300-400:", [r3(get(r, "300-400um", k)) for k in ("capillaries_superficial_and_intermediate", "capillaries_superficial", "capillaries_intermediate", "capillaries_deep")],
          "| 400-800:", [r3(get(r, "400-800um", k)) for k in ("capillaries_superficial_and_intermediate", "capillaries_superficial", "capillaries_intermediate", "capillaries_deep")])
    print("   largest circle by bed:", [round(v.get("largest_inscribed_circle_um") or 0) for k, v in z.get("zones_by_bed", {}).items()])
