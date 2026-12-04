"""Tables of the judge's records (stage "both"): rows, builds, what one order holds and the other not, blood. Each number by itself.
    python jb_sum.py [OUT.json]"""
import glob, json, re, sys
from pathlib import Path
import numpy as np

J = Path(__file__).resolve().parent.parent
REC = J / "rec"
FIELDS = ("f3", "m4", "f6", "d45")
STATES = ("D", "A", "F", "G")
out: dict = {}


def load(kind: str, pattern: str):
    rows = {}
    for path in sorted(glob.glob(str(REC / kind / pattern))):
        try:
            rows[Path(path).stem] = json.load(open(path))
        except Exception:
            pass
    return rows


def mm(values, digits=2):
    v = np.asarray(list(values), float)
    if len(v) == 0:
        return "-"
    return f"{v.mean():.{digits}f} ({v.min():.{digits}f} to {v.max():.{digits}f})"


lines = []
# ---------------------------------------------------------------- T1 rows
lines.append("## T1 the second judge's rows (fields with something / all fields; sums over the fields)")
t1 = {}
for fld in FIELDS:
    for st in STATES:
        recs = {k: v for k, v in load("rows", f"{st}_e*_{fld}.json").items()}
        if not recs:
            continue
        row = {"fields": len(recs), "eyes": sorted(int(re.search(r"_e(\d+)_", k).group(1)) for k in recs)}
        for region in ("field proper", "what is saved less a rim of 50 um"):
            q = [v[region] for v in recs.values()]
            row[region] = dict(
                fields_with_vessels_on_no_way=sum(1 for x in q if x["on_no_way"] > 0), vessels_on_no_way=sum(x["on_no_way"] for x in q), on_no_way_mm=round(sum(x["on_no_way_mm"] for x in q), 3),
                on_no_way_by_bed_mm={b: round(sum(x["on_no_way_by_bed_mm"].get(b, 0) for x in q), 3) for b in sorted({b for x in q for b in x["on_no_way_by_bed_mm"]})},
                fields_with_blind_ends=sum(1 for x in q if x["blind_ends"] > 0), blind_ends=sum(x["blind_ends"] for x in q),
                fields_with_bare_tips=sum(1 for x in q if x["bare_tips_of_drawn_vessels"] > 0), bare_tips=sum(x["bare_tips_of_drawn_vessels"] for x in q),
                fields_with_islands=sum(1 for x in q if x["islands_certain"] > 0), islands=sum(x["islands_certain"] for x in q), islands_mm=round(sum(x["islands_certain_mm"] for x in q), 3),
                which=[(k, x["on_no_way"], round(x["on_no_way_mm"], 3), x["islands_certain"], round(x["islands_certain_mm"], 3), x["blind_ends"]) for k, x in zip(recs, q) if x["on_no_way"] or x["islands_certain"] or x["blind_ends"]])
        t1[f"{fld}|{st}"] = row
        fp, rim = row["field proper"], row["what is saved less a rim of 50 um"]
        lines.append(f"{fld} {st}: {row['fields']} fields | FIELD PROPER on no way {fp['vessels_on_no_way']} vessels {fp['on_no_way_mm']} mm in {fp['fields_with_vessels_on_no_way']} fields {fp['on_no_way_by_bed_mm']}; blind {fp['blind_ends']}; "
                     f"bare tips {fp['bare_tips']} in {fp['fields_with_bare_tips']}; islands {fp['islands']} ({fp['islands_mm']} mm) in {fp['fields_with_islands']} | SAVED LESS RIM on no way {rim['vessels_on_no_way']} ({rim['on_no_way_mm']} mm) in {rim['fields_with_vessels_on_no_way']}; "
                     f"islands {rim['islands']} ({rim['islands_mm']} mm) in {rim['fields_with_islands']}; bare tips {rim['bare_tips']}")
        if fp["which"]:
            lines.append("      field proper, which: " + str(fp["which"][:8]))
out["rows"] = t1
# ---------------------------------------------------------------- T2 builds
lines.append("## T2 the build records (mean (least to most) over the fields)")
t2 = {}
for fld in FIELDS:
    for st in STATES:
        recs = load("build", f"{st}_e*_{fld}.json")
        if not recs:
            continue
        w = [v["wiring"] for v in recs.values()]
        row = dict(fields=len(recs), seconds=mm(v["seconds_make"] for v in recs.values()), peak_mb=mm((v["peak_memory_mb"] for v in recs.values()), 0),
                   taken_out_of_what_is_saved_mm=mm(x["taken_out_of_what_is_saved_mm"] for x in w),
                   share_of_the_length_not_drawn_in_what_is_saved_pct=mm((100 * x["share_of_the_length_not_drawn_in_what_is_saved"] for x in w), 3),
                   left_standing_in_what_is_saved=dict(fields=sum(1 for x in w if x["left_standing_on_no_way_in_what_is_saved"]["pieces"] > 0), pieces=sum(x["left_standing_on_no_way_in_what_is_saved"]["pieces"] for x in w),
                                                       mm=round(sum(x["left_standing_on_no_way_in_what_is_saved"]["mm"] for x in w), 3)),
                   left_standing_in_the_built_box_mm=round(sum(x["left_standing_on_no_way_in_the_built_box"]["mm"] for x in w), 3),
                   decided_otherwise_on_the_smaller_box=sum(c["pieces"] for x in w for c in x.get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm", {}).values()),
                   tips_bare_when_the_pattern_ties=mm((x["tips_bare"] for x in w), 1), tips_tied_by_the_pattern=mm((x["tips_tied"] for x in w), 1), tips_left_bare_by_the_pattern=mm((x["tips_left_bare"] for x in w), 1))
        if st in ("A", "F", "G"):
            nt = [v.get("nfl_tips") or {} for v in recs.values()]
            row["bed_tips_given_a_tie"] = mm((x.get("tips_given_a_tie", 0) for x in nt), 1)
            row["tips_left_bare_in_the_built_box_after_the_bed"] = mm((x.get("tips_left_bare_in_the_built_box", 0) for x in nt), 1)
            made = [v.get("nfl_made") or {} for v in recs.values()]
            row["bed_made_mm_capillaries_and_joins"] = mm((x["length_in_what_is_saved_mm"]["capillaries"] + x["length_in_what_is_saved_mm"]["joins"] for x in made), 1)
            row["bed_links_mm"] = mm((x["length_in_what_is_saved_mm"]["links"] for x in made), 1)
            ears = [v.get("nfl_ears") or {} for v in recs.values()]
            row["share_of_the_bed_on_no_ear_pct"] = mm((100 * x.get("share_of_the_bed_on_no_ear_in_what_is_saved", 0) for x in ears), 1)
            chk = [v.get("nfl_check") or {} for v in recs.values()]
            row["bed_own_check_pieces_on_no_way"] = sum(x.get("pieces_of_the_bed_on_no_way", 0) + x.get("pieces_of_links_and_ties_on_no_way", 0) for x in chk)
        if st in ("F", "G"):
            b0 = [x.get("bed0_in_the_graph", {}) for x in w]
            row["bed_on_no_way_after_the_removal_in_what_is_saved"] = dict(fields=sum(1 for x in b0 if x["of_the_bed_on_no_way_after_the_removal"]["in_what_is_saved"]["pieces"] > 0),
                                                                             mm=mm(x["of_the_bed_on_no_way_after_the_removal"]["in_what_is_saved"]["mm"] for x in b0),
                                                                             widest_branch_mm=round(max(x["of_the_bed_on_no_way_after_the_removal"]["widest_branch_mm"] for x in b0), 3))
            row["bed_taken_out_by_the_removal_in_what_is_saved_mm"] = mm(x["of_these_taken_out"]["in_what_is_saved"]["mm"] for x in b0)
            row["other_beds_on_no_way_after_the_removal_mm"] = round(sum(x["of_the_other_beds_on_no_way_after_the_removal"]["mm"] for x in b0), 3)
        t2[f"{fld}|{st}"] = row
        lines.append(f"{fld} {st}: " + "; ".join(f"{k} {v}" for k, v in row.items()))
out["builds"] = t2
# ---------------------------------------------------------------- T3 diffs
lines.append("## T3 what one state holds and the other does not (what is saved; mean (least to most) per field)")
t3 = {}
for pair in ("F_A", "D_A", "F_G"):
    for fld in FIELDS:
        recs = load("diff", f"{pair}_e*_{fld}.json")
        if not recs:
            continue
        a, b = pair.split("_")
        row = {"fields": len(recs)}
        for key, label in (("taken_out (in the field before, not after)", f"in {a} and not in {b}"), ("added (in the field after, not before)", f"in {b} and not in {a}")):
            q = [v[key] for v in recs.values()]
            item = {}
            for bed in ("nerve fibre layer", "superficial", "intermediate", "deep", "between beds"):
                item[bed + " mm"] = mm(x["by_bed"].get(bed, {}).get("mm", 0.0) for x in q)
            item["superficial mm in the field proper"] = mm(x["by_bed"].get("superficial", {}).get("mm_in_the_field_proper", 0.0) for x in q)
            item["superficial, share of the bed in what is saved pct"] = mm((100 * x["by_bed"].get("superficial", {}).get("share_of_the_bed_in_what_is_saved", 0.0) for x in q), 3)
            item["pieces with another lumen"] = mm((x["with_another_lumen"] for x in q), 0)
            item["parts wider than 0.5 mm"] = [(k, d["across_mm"], d["mm"], d["by_bed_mm"]) for k, x in zip(recs, q) for d in x["parts_wider_than_0_5mm"]][:12]
            row[label] = item
        t3[f"{pair}|{fld}"] = row
        for label in list(row)[1:]:
            it = row[label]
            lines.append(f"{pair} {fld} ({row['fields']} fields) {label}: superficial {it['superficial mm']} mm (field proper {it['superficial mm in the field proper']}; {it['superficial, share of the bed in what is saved pct']} % of the bed); bed 0 {it['nerve fibre layer mm']}; between beds {it['between beds mm']}; "
                         f"intermediate {it['intermediate mm']}; deep {it['deep mm']}; other lumen {it['pieces with another lumen']}; wider than 0.5 mm: {it['parts wider than 0.5 mm'][:5]}")
out["diffs"] = t3
# ---------------------------------------------------------------- T4 blood
lines.append("## T4 blood by the second judge's solve (field proper; mean (least to most) over the fields)")
t4 = {}
for fld in FIELDS:
    for st in STATES:
        recs = load("flowstat", f"{st}_e*_{fld}.json")
        if not recs:
            continue
        row = {"fields": len(recs)}
        for bed in ("nerve fibre layer", "superficial", "intermediate", "deep", "links of bed 0"):
            q = [v["beds_field_proper"][bed] for v in recs.values() if bed in v["beds_field_proper"]]
            if q:
                row[bed] = dict(mean_speed=mm(x["mean_speed_mm_s"] for x in q), below_a_tenth_of_the_mean=mm((x["share_of_length_below_a_tenth_of_the_mean"] for x in q), 3), below_01_mm_s=mm((x["share_of_length_below_0.1_mm_s"] for x in q), 3))
        row["no_flow_vessels (below 1e-9 of the median)"] = dict(fields=sum(1 for v in recs.values() if v["below_1e-09_of_the_median_flow"]["vessels"] > 0), vessels=sum(v["below_1e-09_of_the_median_flow"]["vessels"] for v in recs.values()),
                                                                  mm=round(sum(v["below_1e-09_of_the_median_flow"]["mm"] for v in recs.values()), 3),
                                                                  by_bed={b: round(sum(v["below_1e-09_of_the_median_flow"]["by_bed_mm"].get(b, 0) for v in recs.values()), 3) for b in sorted({b for v in recs.values() for b in v["below_1e-09_of_the_median_flow"]["by_bed_mm"]})})
        row["not_solved_mm"] = round(sum(v["not_solved_in_the_field_proper"]["mm"] for v in recs.values()), 3)
        lone = [v["pieces_that_the_other_network_does_not_hold"] for v in recs.values() if "pieces_that_the_other_network_does_not_hold" in v]
        if lone:
            for bed in ("superficial", "nerve fibre layer", "between beds"):
                q = [x[bed] for x in lone if bed in x]
                if q:
                    total = sum(x["mm"] for x in q)
                    row["only here: " + bed] = dict(fields=len(q), mm=mm(x["mm"] for x in q), mean_speed=mm(x["mean_speed_mm_s"] for x in q),
                                                     over_the_bed_mean=mm((x["mean_speed_mm_s"] / x["mean_speed_of_the_bed_mm_s"] for x in q if x.get("mean_speed_of_the_bed_mm_s")), 3),
                                                     below_a_tenth_of_the_bed_mean_by_length=round(sum(x["mm"] * (x["share_of_length_below_a_tenth_of_the_bed_mean"] or 0) for x in q) / max(total, 1e-9), 3),
                                                     below_01_mm_s_by_length=round(sum(x["mm"] * x["share_of_length_below_0.1_mm_s"] for x in q) / max(total, 1e-9), 3),
                                                     no_flow_by_length=round(sum(x["mm"] * x["share_of_length_with_no_flow (below 1e-9 of the median flow)"] for x in q) / max(total, 1e-9), 4))
            sp = [x["superficial_parts"] for x in lone if "superficial_parts" in x]
            if sp:
                parts = [d for x in sp for d in x["largest"]]
                row["only here: superficial parts"] = dict(parts=sum(x["parts"] for x in sp), mm=round(sum(x["mm"] for x in sp), 2), with_a_link_of_bed_0=sum(x["with_a_link_of_bed_0"] for x in sp),
                                                           mm_with_a_link=round(sum(x["mm_with_a_link_of_bed_0"] for x in sp), 2),
                                                           share_of_the_blood_through_links=mm((x["share_of_the_blood_through_links"] for x in sp if x["share_of_the_blood_through_links"] is not None), 3),
                                                           by_width={k: [sum(x["by_width"][k][0] for x in sp), round(sum(x["by_width"][k][1] for x in sp), 2)] for k in sp[0]["by_width"]},
                                                           the_largest_listed=dict(n=len(parts), over_the_bed_mean=mm((d["over_the_bed_mean"] for d in parts if d["over_the_bed_mean"] is not None), 3),
                                                                                   wider_than_03mm=[(d["mm"], d["across_mm"], d["over_the_bed_mean"], d["share_below_a_tenth_of_the_bed_mean"], d["joined_by"]["links_of_bed_0"], d["joined_by"]["pieces_of_its_own_bed_that_both_networks_hold"]) for d in parts if d["across_mm"] > 0.3][:14]))
        t4[f"{fld}|{st}"] = row
        lines.append(f"{fld} {st} ({row['fields']} fields): " + "; ".join(f"{k}: {v}" for k, v in row.items() if k != "fields"))
out["blood"] = t4
# ---------------------------------------------------------------- same tissue
lines.append("## T5 the same tissue (the second judge's same_tissue.py, what the smaller field saves, both ways)")
t5 = {}
for path in sorted(glob.glob(str(REC / "same" / "*.json"))):
    r = json.load(open(path))
    row = {}
    for way in ("a_in_b", "b_in_a"):
        q = r[way]
        row[way] = dict(pieces=q.get("pieces"), without=q.get("without_the_same_piece", 0), another_lumen=q.get("with_another_lumen", 0), another_label=q.get("with_another_kind_bed_or_role", 0),
                        largest_lumen_difference_um=q.get("largest_difference_of_lumen_um"),
                        by_bed={b: (v.get("without"), v.get("another_lumen")) for b, v in q.get("by_bed (pieces that are not drawn)", {}).items() if v.get("without") or v.get("another_lumen")},
                        inside_um=q.get("farthest_inside_what_is_saved_um", q.get("inside_um")))
    t5[Path(path).stem] = row
    bad = any(row[w]["without"] or row[w]["another_lumen"] or row[w]["another_label"] for w in row)
    lines.append(f"{Path(path).stem}: {row['a_in_b']['pieces']} + {row['b_in_a']['pieces']} pieces: " + ("THE SAME" if not bad else "NOT THE SAME " + json.dumps(row)))
out["same"] = t5
Path(sys.argv[1] if len(sys.argv) > 1 else J / "rec" / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
print("\n".join(lines))
