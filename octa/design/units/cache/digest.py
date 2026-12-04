import json, numpy as np
C = "cache/measure_%s.json"
def L(name): return json.load(open(C % name))
r = lambda v, n=1: None if v is None else round(float(v), n)
ch = L("chan"); print("== chan (2 mm nasal, 1 mm field; seeds", list(ch), ")")
for k in ("nfl", "rgcl_sipl", "dipl_sinl", "dinl"):
    rows = [ch[s]["field_1mm"]["by_depth"][k] for s in ch]; rows64 = [ch[s]["field_0.64mm"]["by_depth"][k] for s in ch]
    print(f"  {k:10s} L {[r(x['length_per_area']) for x in rows]} area own {[r(100*x['lumen_area_fraction']) for x in rows]} at8.3 {[r(100*x['area_fraction_at_8p3_um']) for x in rows]} loops n {[x['loops'] for x in rows]} mean {[r(x['loop_area_mean_um2'],0) for x in rows]} median {[r(x['loop_area_median_um2'],0) for x in rows]} | 0.64mm field loops mean {[r(x['loop_area_mean_um2'],0) for x in rows64]} lumen {[r(x['mean_lumen_um'],2) for x in rows]}")
for s in ch: print("  by label", s, {k: (r(v["all"] - v["drawn"]), r(v["under_10_um"])) for k, v in ch[s]["field_1mm"]["by_label"].items()}, "drawn", r(ch[s]["field_1mm"]["by_label"]["superficial"]["drawn"]))
un = L("units"); print("== units")
for s in un:
    u = un[s]["parafovea_0p5_1p4"] if "parafovea_0p5_1p4" in un[s] else un[s]
    print(" ", s, "feed/mm2", r(u["feeding_per_mm2"], 2), "drain/mm2", r(u["draining_per_mm2"], 2), "deep venules/mm2", r(u["deep_collecting_venules_per_mm2"], 2), "S-first", r(u["feeding_superficial_first_share"], 2), "n", u["feeding"], u["draining"])
    print("     feeding realized", u["feeding_realized"], "draining planned", u["draining_planned"], "realized", u["draining_realized"], "tips", {k: r(v, 2) for k, v in u["tip_lumen_um"].items()})
    if "lumen" in un[s]: print("     lumen", {k: (r(v["mean_um"], 2), r(v["sd_um"], 2)) for k, v in un[s]["lumen"].items()})
dp = L("depthpop"); print("== depth over 300 eyes"); 
for e, v in dp.items(): print("  ", e, "mm:", r(v["superficial"]["mean"]), "+-", r(v["superficial"]["sd"]), "|", r(v["intermediate"]["mean"]), "+-", r(v["intermediate"]["sd"]), "|", r(v["deep"]["mean"]), "+-", r(v["deep"]["sd"]), "| gaps s-i", r(v["superficial_to_intermediate"]), "i-d", r(v["intermediate_to_deep"]), "s-d", r(v["superficial_to_deep"]))
de = L("depth"); print("== depth on the graph")
for s in de:
    for e in ("1", "2", "4", "6", "7", "8"):
        row = de[s][e]; print("  ", s, e, "mm:", [row[k] and r(row[k]["mean_um"]) for k in ("superficial", "intermediate", "deep")], "modes", [row[k] and row[k]["mode_um"] for k in ("superficial", "intermediate", "deep")], "bounds gcl|ipl|inl|opl", [r(row["boundaries_um"][k]) for k in ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl")])
fa = L("fall"); print("== fall")
for s in fa:
    for m, rows in fa[s].items():
        ref = {k: np.mean([x[k] for x in rows if x["ecc"] <= 2.0]) for k in ("superficial", "intermediate", "deep")}
        print("  ", s, m, "ref(1-2mm)", {k: r(v) for k, v in ref.items()}, "| ecc: sup, int, deep relative:", [(x["ecc"], r(x["superficial"] / ref["superficial"], 2), r(x["intermediate"] / ref["intermediate"], 2), r(x["deep"] / ref["deep"], 2)) for x in rows if x["ecc"] > 2.0])
rp = L("rpc"); print("== rpc"); print("  by nfl", [(r(x["mean_nfl_um"], 0), r(x["rpc_mm_per_mm2"]), r(x["jia_device_density"], 2)) for x in rp["length_per_area_by_nfl_thickness"]]); print("  spacing", {k: r(v) for k, v in rp["spacing_within_1mm_of_disc_edge_um"].items()}, "mean L", r(rp["mean_within_1mm_of_disc_edge_mm_per_mm2"]), "ridge", [(x["from_disc_centre_mm"], r(x["nfl_um"]), r(x["rpc_mm_per_mm2"])) for x in rp["along_superior_ridge"]], "nearest fovea", rp["nearest_to_fovea_mm"], "segment mm", rp["rpc_segment_length_mm"])
fo = L("fovea"); print("== fovea")
for s in fo:
    for k in ("all_beds", "superficial_label", "superficial_and_intermediate"): print("  ", s, k, {a: r(b) for a, b in fo[s][k].items()})
    print("  ", s, "rings 200um", [r(v) for v in fo[s]["superficial_and_intermediate_rings_of_200um_from_zone_edge"]], "inner at ring", {k: r(v) for k, v in fo[s]["inner_retina_at_ring_um"].items()}, "zone", r(fo[s]["zone_area_mm2"], 3))
fl = L("flow"); print("== flow")
for s in fl:
    f = fl[s]
    for w in ("within_0p75mm", "within_1p5mm"):
        x = f[w]; print("  ", s, w, "speed", r(x["red_cell_speed_mean"], 2), "cv", r(x["red_cell_speed_cv"], 2), "median", r(x["red_cell_speed_median"], 2), "<0.1", r(x["share_slower_than_0p1"], 3), "<0.05", r(x["share_slower_than_0p05"], 3), ">3.7", r(x["share_faster_than_3p7"], 3), "flow", r(x["flow_pl_s_mean"]), "med", r(x["flow_pl_s_median"]), "lumen", r(x["lumen_um"]["mean"], 2), r(x["lumen_um"]["sd"], 2), (r(x["lumen_um"]["p2p5"], 1), r(x["lumen_um"]["p97p5"], 1)), "by bed", {k: r(v, 2) for k, v in x["red_cell_speed_by_bed"].items()}, "deep/(s+i)", r(x.get("deep_over_superficial_and_intermediate"), 2), "tissue", r(x["tissue_flow_ul_min_per_mm2"], 3), "path", r(x["flow_weighted_path_mm"], 2), "transit", r(x["transit_time_s"], 2))
    print("  ", s, "segments", f["capillary_segments_within_0p75mm"], "\n      diverging", f["diverging_junctions_within_0p75mm"], "\n      path", f["path_from_arteriole_wider_than_8um_within_0p6mm"], "\n      dP", f["pressure_feeding_twig_above_venules_mmhg"], "blind", f["blind_ends_of_capillaries"], "imbalance", f["largest_imbalance_at_a_capillary_node_pl_s"], "deep inflow", f["deep_bed_inflow"], f["descending_arterioles_that_skip_the_intermediate_bed"], "drawn in", f["drawn_vessels_centre_in"], f["drawn_vessels_crossing_circle_1p2mm"], "eye flow", r(f["eye_blood_flow_ul_min"]))
fr = L("free"); print("== free"); 
for k, v in fr.items(): print("  ", k, v if not isinstance(v, dict) else {a: r(b) for a, b in v.items()})
zo = L("zone"); print("== zone"); print("  population", json.dumps(zo["population"])[:1700])
for s, g in zo["grown"].items(): print("  ", s, "ring polygon area", r(g["ring_polygon"]["area"], 3), "acirc", r(g["ring_polygon"]["acircularity"], 3), "axis", r(g["ring_polygon"]["axis_ratio"], 3), "| graph area", r(g["graph_superficial"]["area"], 3), "acirc", r(g["graph_superficial"]["acircularity"], 3), "axis", r(g["graph_superficial"]["axis_ratio"], 3), "all beds area", r(g["graph_all_beds"]["area"], 3), "| diam SVP", r(2e3 * (g["graph_superficial"]["area"] / np.pi) ** 0.5, 0), "ICP", g["intermediate_alone"] and r(g["intermediate_alone"]["effective_diameter_um"], 0), "DCP", g["deep_alone"] and r(g["deep_alone"]["effective_diameter_um"], 0))
cr = L("cross"); print("== cross", cr)
