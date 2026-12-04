"""The numbers of the findings over my eyes, from the records (no number is typed by hand)."""
import glob, json, os, re
import numpy as np
M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EYES = [6929, 6802, 6930, 6804, 6931, 6932]
def ml(v, f="{:.2f}"):
    v = [x for x in v if x is not None]
    return "-" if not v else f"{f.format(float(np.mean(v)))} ({f.format(min(v))} to {f.format(max(v))})"
out = {}
for fld in ("f6", "f3"):
    recs = {e: json.load(open(f"{M}/rec/take/e{e}_{fld}.json")) for e in EYES if os.path.exists(f"{M}/rec/take/e{e}_{fld}.json")}
    print(f"\n== take {fld}: eyes {list(recs)}")
    for pair in ("in G and not in A", "in D and not in A", "in A and not in G", "in A and not in D", "in D and not in G", "in G and not in D"):
        rows = [r["pairs"][pair] for r in recs.values()]
        sp = [x["superficial parts"] for x in rows]
        print(pair, "| superficial mm", ml([x["superficial"]["mm"] for x in rows]), "| proper", ml([x["superficial"]["mm_field_proper"] for x in rows]), "| %", ml([x["superficial"]["share_of_the_bed_in_what_is_saved_%"] for x in rows], "{:.3f}"),
              "| parts", ml([s["parts"] for s in sp], "{:.1f}"), "| widest box", ml([s["widest_box_diagonal_mm (the stage's width)"] for s in sp]), "| >0.5:", [s["parts_wider_than_0.5mm (box diagonal)"] for s in sp], ">0.3:", ml([s["parts_wider_than_0.3mm (box diagonal)"] for s in sp], "{:.1f}"),
              "| nearest", [s["nearest_to_the_fovea_mm"] for s in sp], "| within 1 mm", [s["mm_within_1mm_of_the_fovea (middle of the piece)"] for s in sp], "| within 1.5", [s["mm_within_1.5mm"] for s in sp], "| 1.5-3", ml([s["mm_1.5_to_3mm"] for s in sp]), "| beyond 3", ml([s["mm_beyond_3mm"] for s in sp]),
              "| bed0 mm", ml([x["nerve fibre layer"]["mm"] for x in rows]), "| between", ml([x["between beds"]["mm"] for x in rows]), "| intermediate, deep", ml([x["intermediate"]["mm"] for x in rows]), ml([x["deep"]["mm"] for x in rows]), "| drawn without partner", [x["drawn_pieces_without_a_partner"] for x in rows], "| cut otherwise", [x["of_them_the_same_vessel_cut_otherwise"] for x in rows])
        if "nerve fibre layer parts" in rows[0]:
            n = [x["nerve fibre layer parts"] for x in rows]
            print("    bed 0 parts", ml([s["parts"] for s in n], "{:.1f}"), "widest box", ml([s["widest_box_diagonal_mm (the stage's width)"] for s in n]), "nearest", [s["nearest_to_the_fovea_mm"] for s in n], "share of the bed %", ml([x["nerve fibre layer"]["share_of_the_bed_in_what_is_saved_%"] for x in rows], "{:.3f}"), "within 1 mm", [s["mm_within_1mm_of_the_fovea (middle of the piece)"] for s in n])
    print("superficial in what is saved: D", ml([r["length_mm_in_what_is_saved"]["D"]["superficial"] for r in recs.values()], "{:.1f}"), "A", ml([r["length_mm_in_what_is_saved"]["A"]["superficial"] for r in recs.values()], "{:.1f}"), "G", ml([r["length_mm_in_what_is_saved"]["G"]["superficial"] for r in recs.values()], "{:.1f}"))
    print("bed 0 in what is saved: D", ml([r["length_mm_in_what_is_saved"]["D"]["nerve fibre layer"] for r in recs.values()], "{:.1f}"), "A", ml([r["length_mm_in_what_is_saved"]["A"]["nerve fibre layer"] for r in recs.values()], "{:.1f}"), "G", ml([r["length_mm_in_what_is_saved"]["G"]["nerve fibre layer"] for r in recs.values()], "{:.1f}"))
    print("nearest bed 0 to the fovea (A):", [r["length_mm_in_what_is_saved"]["A"].get("nearest piece of bed 0 to the fovea, mm") for r in recs.values()])
recs = {e: json.load(open(f"{M}/rec/holes/e{e}_f6.json")) for e in EYES if os.path.exists(f"{M}/rec/holes/e{e}_f6.json")}
print(f"\n== holes: eyes {list(recs)}")
for st in ("D", "A", "G"):
    c = [r["largest_circle"][st] for r in recs.values()]
    s = [r["slab"][st] for r in recs.values()]
    print(st, "| square", ml([x["the 6 x 6 mm square"]["um_across"] for x in c], "{:.1f}"), "| ring", ml([x["ring 1.5 to 3 mm"]["um_across"] for x in c], "{:.1f}"), "| inner", ml([x["within 1.5 mm"]["um_across"] for x in c], "{:.1f}"), "| corners", ml([x["corners (beyond 3 mm)"]["um_across"] for x in c], "{:.1f}"),
          "| slab own", ml([x["slab | mask own"]["above_0.03mm2"] for x in s], "{:.1f}"), [x["slab | mask own"]["above_0.03mm2"] for x in s], "within 1 mm", [x["slab | mask own"]["above_0.03mm2_within_1mm"] for x in s], "within 1.5", ml([x["slab | mask own"]["above_0.03mm2_within_1.5mm"] for x in s], "{:.2f}"), "ring", ml([x["slab | mask own"]["above_0.03mm2_ring_1.5_to_3mm"] for x in s], "{:.1f}"), "corners", ml([x["slab | mask own"]["above_0.03mm2_corners"] for x in s], "{:.1f}"),
          "| slab 21um", ml([x["slab | mask 21um"]["above_0.03mm2"] for x in s], "{:.1f}"), [x["slab | mask 21um"]["above_0.03mm2"] for x in s], "| slab10", ml([x["slab10 | mask own"]["above_0.03mm2"] for x in s], "{:.1f}"), [x["slab10 | mask own"]["above_0.03mm2"] for x in s], "| bed1 alone", ml([x["superficial bed alone | mask own"]["above_0.03mm2"] for x in s], "{:.1f}"),
          "| slab largest mm2", ml([x["slab | mask own"]["largest_mm2"] for x in s], "{:.4f}"), "| above 0.05", ml([x["slab | mask own"]["above_0.05mm2"] for x in s], "{:.1f}"))
for e, r in recs.items():
    a = r["largest_circle"]["A"]
    for w in ("the 6 x 6 mm square", "ring 1.5 to 3 mm"):
        print("  eye", e, "A's largest,", w, a[w]["um_across"], (a[w]["x"], a[w]["y"]), "| same centre:", {o: (v["um_across_about_the_same_centre"], v["mm_of_its_superficial_bed_inside_this_circle (about)"]) for o, v in a[w]["the_same_place_in"].items()})
    g = r["largest_circle"]["G"]["the 6 x 6 mm square"]
    print("  eye", e, "G's largest, square", g["um_across"], (g["x"], g["y"]), "| same centre:", {o: (v["um_across_about_the_same_centre"], v["mm_of_its_superficial_bed_inside_this_circle (about)"]) for o, v in g["the_same_place_in"].items()})
    print("  eye", e, "ICP share in slab / slab10 (A):", r["slab"]["A"]["share_of_each_bed_above_the_boundary (length, what is saved)"]["intermediate"], r["slab"]["A"]["share_of_each_bed_above_10um_over_it"]["intermediate"])
recs = {e: json.load(open(f"{M}/rec/blood/e{e}.json")) for e in EYES if os.path.exists(f"{M}/rec/blood/e{e}.json")}
print(f"\n== blood: eyes {list(recs)}")
def pooled(rows, key_len, key_share):
    L = np.array([x[key_len] for x in rows]); S = np.array([x[key_share] for x in rows])
    return round(float((L * S).sum() / L.sum()), 4)
for where in ("6 mm", "3 mm own", "3 mm from the large"):
    for t in ("T1", "T2"):
        if where == "6 mm":
            rows = [r["treatments"][t]["pieces"]["superficial"] for r in recs.values()]
            parts = [r["treatments"][t]["superficial_parts"] for r in recs.values()]
        elif where == "3 mm own":
            rows = [r["small_field"]["its own solve"][t]["pieces"]["superficial"] for r in recs.values()]
            parts = [r["small_field"]["its own solve"][t]["superficial_parts"] for r in recs.values()]
        else:
            rows = [r["small_field"]["read from the solve of the large field"][t]["pieces"]["superficial"] for r in recs.values()]
            parts = None
        k = "only order first keeps: share_of_length_below_a_tenth_of_the_bed_mean (piece by piece)"
        print(where, t, "| kept mm", ml([x["only order first keeps: mm (solved)"] for x in rows]), "not solved", [x["only order first keeps: mm not solved"] for x in rows], "| below a tenth by eye", [x[k] for x in rows], "pooled", pooled(rows, "only order first keeps: mm (solved)", k),
              "| bed", ml([x["bed: share_of_length_below_a_tenth_of_its_mean"] for x in rows], "{:.3f}"), "| below a quarter pooled", pooled(rows, "only order first keeps: mm (solved)", "only order first keeps: share_below_a_quarter"), "| below a hundredth pooled", pooled(rows, "only order first keeps: mm (solved)", "only order first keeps: share_below_a_hundredth"),
              "| mean over bed mean", ml([x["only order first keeps: mean_speed_over_the_bed_mean"] for x in rows]),
              "| field proper: mm, share", [x["only order first keeps, in the field proper: mm; share_below_a_tenth"] for x in rows])
        if parts:
            tot = sum(p["mm"] for p in parts)
            print("    parts", sum(p["parts"] for p in parts), "with a link", sum(p["parts_with_a_link"] for p in parts), "| in parts below a tenth: by eye", [p["share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean"] for p in parts], "pooled", round(sum(p["mm"] * p["share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean"] for p in parts) / tot, 4),
                  "| 0.1 to 0.5 pooled", round(sum(p["mm"] * p["share_of_length_in_parts_at_0.1_to_0.5"] for p in parts) / tot, 4), "| above 0.5 pooled", round(sum(p["mm"] * p["share_of_length_in_parts_above_0.5"] for p in parts) / tot, 4),
                  "| links alone, the stage's count: parts", sum(p.get("the stage's count (drawn vessels not looked at): parts_on_links_and_no_other_piece", 0) for p in parts), "share pooled", round(sum(p["mm"] * p.get("the stage's count: share_of_length_in_such_parts", 0) for p in parts) / tot, 4), "by eye", [p.get("the stage's count: share_of_length_in_such_parts") for p in parts],
                  "| links alone with drawn vessels looked at: parts", sum(p["parts_on_links_and_nothing_else"] for p in parts), "share pooled", round(sum(p["mm"] * p["share_of_length_in_parts_on_links_and_nothing_else"] for p in parts) / tot, 4),
                  "| on a drawn vessel: parts", sum(p.get("parts_that_sit_on_a_drawn_vessel", 0) for p in parts), "share pooled", round(sum(p["mm"] * p.get("share_of_length_in_parts_that_sit_on_a_drawn_vessel", 0) for p in parts) / tot, 4), "drawn veins, arteries", [p.get("drawn_veins_and_arteries_at_the_parts (pieces of kind 2, kind 1)") for p in parts],
                  "| blood through links", ml([p["share_of_the_blood_through_links"] for p in parts]))
print("max solved pressure at arterial roots, T1, 6 mm:", [r["solve"]["T1"]["solved_pressure_at_arterial_roots_mmhg (5 %, median, 95 %, max)"] for r in recs.values()])
print("imbalance:", [max(r["solve"][t]["largest_imbalance_over_throughput_at_a_free_node"] for t in ("T1", "T2")) for r in recs.values()])
print("T1 against T2:", [r["T1 against T2, superficial pieces of the field proper"] for r in recs.values()])
for t in ("T1", "T2"):
    print("edge,", t, ": large-field speed over own speed, superficial pieces of the small field proper:", [r["small_field"]["read from the solve of the large field"][t]["superficial pieces of the small field proper: large-field speed over own speed (5 %, 25 %, median, 75 %, 95 %)"] for r in recs.values()])
    print("   the kept pieces:", [r["small_field"]["read from the solve of the large field"][t].get("the kept pieces: the same (5 %, 25 %, median, 75 %, 95 %)") for r in recs.values()])
