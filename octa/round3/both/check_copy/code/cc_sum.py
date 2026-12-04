"""check_copy: the rows of my counters as tables (rec/a4_*.json, rec/same_*.json, nets/*.cc.json)."""
import glob, json, os, sys

C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print("A4 (my counters). saved = the files; built = the built box as field.build leaves it. fp = field proper.")
print("| build | eye | field | saved fp: on no way (not on the cut / on the cut) | blind ends fp | islands fp (mm) | bare tips fp / tips | saved, off the cut: on no way, blind | built: on no way (in what is saved; in fp) | built: blind ends, box / fp | flagged left (box / saved) | second method |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for f in sorted(glob.glob(C + "/rec/a4_*.json")):
    try:
        a = json.load(open(f))
    except Exception:
        continue
    s, b = a["saved"], a.get("built")
    isl = s["islands_in_field_proper"]
    row = [a["prefix"], a["seed"], f"{a['side']:g} mm at ({a['centre'][0]:.2f}, {a['centre'][1]:.2f})",
           f"{s['on_no_way_in_field_proper']['pieces']} ({s['on_no_way_in_field_proper']['not_hanging_on_the_cut']['pieces']} / {s['on_no_way_in_field_proper']['hanging_on_the_cut']['pieces']})",
           s["blind_ends_in_field_proper"], f"{len(isl)} ({sum(i['mm'] for i in isl):.4f})", f"{s['bare_tips_in_field_proper']} / {s['drawn_tips_in_field_proper']}",
           f"{s['on_no_way_in_what_is_saved_not_hanging_on_the_cut']['pieces']}, {s['blind_ends_in_what_is_saved_off_the_cut']}"]
    if b:
        sm = b.get("second_method")
        row += [f"{b['on_no_way']['pieces']} ({b['on_no_way_in_what_is_saved']['pieces']}; {b['on_no_way_in_field_proper']['pieces']})",
                f"{b.get('blind_ends_in_the_built_box', '-')} / {b['blind_ends_in_field_proper']}", f"{b['flagged_left_standing']} / {b['flagged_left_standing_in_what_is_saved']}",
                "-" if not sm else f"{sm['pieces_that_the_two_methods_decide_otherwise']} otherwise"]
    else:
        row += ["-", "-", "-", "-"]
    print("| " + " | ".join(str(v) for v in row) + " |")
print()
print("A1 / A3 (my comparison): pieces in the box that both save; only in one / only in two (farthest from the rim, mm); another lumen, label, direction")
for f in sorted(glob.glob(C + "/rec/same_*__*.json")):
    try:
        r = json.load(open(f))
    except Exception:
        continue
    if "in_both" not in r:
        print(os.path.basename(f), r.get("verdict")); continue
    ob = r["of_those_in_both"]
    print(f"{r['one']} vs {r['two']} (halos {r['halos']}): {r['pieces_in_the_common_box']} in both {r['in_both']}; only {r['only_in_one']['pieces']} ({r['only_in_one']['farthest_from_the_rim_of_the_common_box_mm']}) / "
          f"{r['only_in_two']['pieces']} ({r['only_in_two']['farthest_from_the_rim_of_the_common_box_mm']}); lumen {ob['another_lumen']} ({ob['largest_difference_of_lumen_um']:.3g} um), label {ob['another_kind'] + ob['another_bed'] + ob['another_role']}, "
          f"direction {ob['another_direction']}, unit {ob['another_unit']}; field proper {r['in_the_common_field_proper']}; {'THE SAME' if r['same'] else 'NOT THE SAME'}")
print()
print("builds (my drivers): name, eye, halo, hash seed, s, MB, md5 nodes/segments/layers")
for f in sorted(glob.glob(C + "/nets/*.cc.json")):
    r = json.load(open(f))
    print(os.path.basename(f)[:-8], r["seed"], r["halo"], r["pythonhashseed"], r["seconds_make"], r["peak_mb"], r["md5"]["_nodes.parquet"][:8], r["md5"]["_segments.parquet"][:8], r["md5"]["_layers.npz"][:8],
          "| removal left standing flagged:", (r.get("removal") or {}).get("left_standing_flagged"), "| lay ok:", (r.get("lay") or {}).get("ok"))
