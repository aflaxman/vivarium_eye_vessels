"""show2.py M.json : nasal window, loops, deep order, strands, third dimension of a judge's measurement (short)"""
import json, sys
m = json.load(open(sys.argv[1]))
r1 = lambda v: None if v is None else round(v, 1)
r3 = lambda v: None if v is None else round(v, 3)
if "nasal" in m:
    n = m["nasal"]["1mm"]["beds"]; lp = m["nasal"].get("loops_1mm", {})
    print("NASAL 2mm nfl/svp/icp/dcp mm/mm2:", [r1(n[k]["capillaries_by_calibre_mm_per_mm2"]) for k in ("nerve fibre layer", "superficial", "intermediate", "deep")], "(targets 21.0 / 26.9 / 23.6 / 21.7, each +-12 %)")
    if lp:
        print("   loops wall to wall um2 svp(with drawn; own)/icp/dcp:", round(lp["superficial"]["with_drawn_vessels_wall_to_wall"]["mean_um2"]), round(lp["superficial"]["wall_to_wall"]["mean_um2"]),
              round(lp["intermediate"]["wall_to_wall"]["mean_um2"]), round(lp["deep"]["wall_to_wall"]["mean_um2"]), "(targets 3954 / 5424 / 6867 +-25 %)",
              "| closed share (between centrelines) svp with drawn/own/icp/dcp:", [r3(lp["superficial"]["with_drawn_vessels_between_centrelines"]["share_of_window_in_closed_loops"]), r3(lp["superficial"]["between_centrelines"]["share_of_window_in_closed_loops"]),
               r3(lp["intermediate"]["between_centrelines"]["share_of_window_in_closed_loops"]), r3(lp["deep"]["between_centrelines"]["share_of_window_in_closed_loops"])])
if "strands" in m:
    b = m["strands"]["parafoveal_ring_0.5_to_1.4mm"]["beds"]
    def g(d, *keys):
        for k in keys:
            if not isinstance(d, dict): return None
            hit = [kk for kk in d if kk.startswith(k)]
            d = d[hit[0]] if hit else None
        return d
    for bed in ("superficial", "intermediate", "deep"):
        row = b[bed]
        print("STRANDS", bed[:5], {k[:46]: (r3(v) if not isinstance(v, dict) else {kk: r1(vv) for kk, vv in v.items() if kk in ("mean", "median")}) for k, v in row.items() if isinstance(v, (int, float, dict)) and any(s in k for s in ("between_junctions", "length_um", "chord", "through", "random"))})
    j = m["strands"]["parafoveal_ring_0.5_to_1.4mm"]["junctions_off_the_drawn_vessels"]
    print("   junctions:", {k: {kk[:22]: r3(vv) for kk, vv in v.items() if isinstance(vv, (int, float))} for k, v in j.items() if k in ("all",)})
if "deep" in m:
    d = m["deep"]
    dd = d["direction_to_the_nearest_collecting_venule_of_the_deep_bed"]["deep bed"]
    print("DEEP: venules per mm2 ring", r3(d["collecting_venules"]["per_mm2_of_the_ring_0.5_to_1.4mm"]), "lumen", r1(d["collecting_venules"]["lumen_um"]["mean"]), "| segments at foot", r3(d["convergence"]["segments_of_the_deep_bed_at_the_foot"]["mean"]),
          "| order to the foot:", {k: (r3(v.get("cos2")) if isinstance(v, dict) else r3(v)) for k, v in dd.items() if k[0].isdigit()})
    ib = d["intermediate_bed_against_the_deep_bed"]
    print("   inclination svp/icp/dcp:", [r1(ib[k]["inclination_to_the_plane_deg_mean (length-weighted)"]) for k in ("superficial", "intermediate", "deep")], "| icp drains per coll. venule", r3(ib["over_collecting_venules_of_the_deep_bed"]), "| inlets per mm2", r1(d["what_feeds_the_deep_bed"]["inlets_per_mm2_of_the_ring"]))
if "directions" in m:
    a = m["directions"]["all drawn vessels"]["cos2_to_the_way_from_artery_to_vein"]
    lo = m["directions"]["local_order"]
    print("DIRECTIONS: artery to vein cos2 svp/icp/dcp", [r3(a[k] if not isinstance(a[k], dict) else a[k].get("cos2")) for k in ("superficial", "intermediate", "deep")], "| side by side svp/icp/dcp", [r3(lo[k]["neighbours_side_by_side_20_to_60um: mean cos 2 (difference of directions)"]) for k in ("superficial", "intermediate", "deep")])
