"""collect.py: writes build/measured.json: every row of the second judge's table before (round 1's bed), after the first rebuild
(both as that judge's report.json has them, word for word) and NOW (the delivered networks of this stage, measured with the
same code, unchanged: build/jcode), and the rules of the pattern as measured here. No number is added up into a score.

    python collect.py            (reads work/m/*, networks/*.build.json; writes ../measured.json and prints the rows)"""
import glob
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

B = Path(__file__).resolve().parent.parent
M = B / "work" / "m"
JUDGE = B.parent.parent / "nfl" / "judge"
EYES = (6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008)
DISC = (6001, 6002, 6003, 6004)


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except Exception:  # noqa: BLE001
        return None


def ms(values, digits=2):
    v = [float(x) for x in values if x is not None]
    if not v:
        return None
    return dict(mean=round(float(np.mean(v)), digits + 1), sd=round(float(np.std(v, ddof=1)), digits + 1) if len(v) > 1 else 0.0, least=round(min(v), digits + 1), most=round(max(v), digits + 1), n=len(v),
                by_eye=[round(x, digits + 1) for x in v])


def per_eye(kind, tag="fin", field="3mm_fovea", eyes=EYES):
    return {e: load(M / tag / f"{kind}_eye{e}_{field}.json") for e in eyes}


bed, ends, wiring, through, flow = (per_eye(k) for k in ("bed", "ends", "wiring", "through", "flow"))
nasal = per_eye("nasal", "fin4", "4mm_nasal")
head, wiring_d, through_d = (per_eye(k, field="4p5mm_disc", eyes=DISC) for k in ("head", "wiring", "through"))
expect = load(M / "expect" / "prototype.json") or {}
package = load(M / "expect" / "package.json") or {}


def get(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def over(source, *keys, eyes=None):
    return [get(source[e], *keys) for e in (eyes or source) if source[e] is not None]


LA = "length per area (mm/mm2)"
CO = "courses"
ME = "where the bed meets other vessels"
NF = "nerve fibre layer"


def case_a(f):
    return [v for k, v in f["cases"].items() if k.startswith("A:")][0] if f else None


def flow_get(e, region, bed_name, *keys):
    a = case_a(flow[e])
    return get(a, "capillaries", region, bed_name, *keys) if a else None


def through_sum(d, first, beyond=True, others=None):
    """Pieces of ``first`` whose lumen overlaps another (beyond 20 um of a shared junction), and of these with an axis inside."""
    if d is None:
        return None
    a = d["what"].get(first, {}).get("against", {})
    keys = ("beyond 20 um: lumens overlap, pieces", "beyond 20 um: one runs through the other, pieces") if beyond else ("pieces", "pieces of the first kind")
    return [int(sum(v[keys[0]] for k, v in a.items() if others is None or k in others)), int(sum(v[keys[1]] for k, v in a.items() if others is None or k in others))]


def now_rows():
    r = {}
    ring = over(bed, LA, "bed", "ring 0.5 to 1.4 mm")
    asked = [get(expect, str(e), "A", "ring 0.5 to 1.4 mm") for e in EYES if bed[e] is not None]
    ratio = [a / b for a, b in zip(ring, asked) if a is not None and b]
    r[0] = dict(bed_mm_per_mm2=ms(ring), rule_2_2_by_itself_mean=round(float(np.mean(asked)), 2) if asked and None not in asked else None,
                over_the_rule_by_eye=[round(x, 2) for x in ratio], links_add_mm_per_mm2=ms(over(bed, LA, "links", "ring 0.5 to 1.4 mm")))
    r[1] = {side: dict(bed=round(float(np.mean(over(bed, LA, "bed", f"ring, {side}"))), 2), rule_2_2=round(float(np.mean([get(expect, str(e), "A", f"ring, {side}") for e in EYES])), 2))
            for side in ("nasal", "temporal", "superior", "inferior")}
    r[2] = {band: round(float(np.mean(over(bed, LA, "bed", f"ring {band} mm"))), 2) for band in ("0.50 to 0.75", "0.75 to 1.00", "1.00 to 1.25", "1.25 to 1.50")}
    r[3] = ms(over(nasal, "nasal", "1mm", "beds", NF, "capillaries_by_label_mm_per_mm2"))
    r[4] = dict(share_most=max(over(bed, "depth", "share of length with the centre below the border to the ganglion cell layer")))
    r[5] = dict(largest_step_um_most=round(max(over(bed, "depth", "largest step of depth over two pieces in a row (um)")), 2))
    lum = over(bed, "lumen of the bed (um): mean by length; SD")
    r[6] = dict(mean_um=round(float(np.mean([v[0] for v in lum])), 2), sd_um=round(float(np.mean([v[1] for v in lum])), 2))
    r[7] = {k: round(float(np.mean(over(bed, CO, "capillaries: length between ends (um)", k))), 0) for k in ("mean", "median", "p95") if over(bed, CO, "capillaries: length between ends (um)", k)[0] is not None}
    r[8] = dict(capillary=round(float(np.mean(over(bed, CO, "capillaries: length over chord, mean over capillaries with two ends"))), 3),
                between_junctions_at_2mm_nasal_A7=ms(over(nasal, "strands", "nasal_window_1mm", "beds", NF, "length_over_chord_en_face", "mean"), 2))
    r[9] = dict(angle_deg=round(float(np.mean(over(bed, CO, "capillaries: angle to the fibre axis, mean weighted by length (degrees)"))), 2),
                within_10_deg_of_the_axis=round(float(np.mean(over(bed, CO, "bed's length: share within 10 degrees of the fibre axis"))), 3),
                within_10_deg_of_the_perpendicular=round(float(np.mean(over(bed, CO, "bed's length: share within 10 degrees of the perpendicular"))), 3))
    r[10] = dict(joins_per_mm_of_capillary=round(float(np.mean(over(bed, CO, "joins per mm of capillary"))), 2), length_um=round(float(np.mean(over(bed, CO, "joins: length (um)", "mean"))), 1),
                 angle_deg=round(float(np.mean(over(bed, CO, "joins: angle to the fibre axis, mean weighted by length (degrees)"))), 1))
    r[11] = dict(links_per_mm_of_capillary=round(float(np.mean(over(bed, ME, "links per mm of capillary"))), 2), per_mm2=round(float(np.mean(over(bed, ME, "links per mm2"))), 1),
                 length_in_space_um=round(float(np.mean(over(bed, ME, "link: length in space, mean (um)"))), 1),
                 inclination_deg=round(float(np.mean(over(bed, ME, "link: inclination to the plane, mean weighted by length (degrees)"))), 1),
                 capillaries_without_a_link_by_number=round(float(np.mean(over(bed, ME, "capillaries without a link: share by number"))), 3),
                 by_length=round(float(np.mean(over(bed, ME, "capillaries without a link: share by length"))), 3))
    r[12] = dict(ends_per_mm2=ms(over(ends, "ends", "per mm2"), 1), share_nearer_than_8um_to_a_wall=ms(over(ends, "ends", "to the wall of a drawn vessel in the layer", "nearer than 8 um"), 2),
                 share_3_to_6_um=ms(over(ends, "ends", "to the wall of a drawn vessel in the layer", "between 3 and 6 um"), 2))
    near = over(ends, "distance from the foveal centre (mm)", "nearest piece")
    r[13] = dict(least=round(min(near), 2), most=round(max(near), 2))
    loops = lambda *k: over(nasal, "nasal", "loops_1mm", NF, *k)  # noqa: E731
    r[14] = dict(wall_to_wall=ms(loops("round1_rule_wall_to_wall", "closedness"), 2), between_centrelines=ms(loops("round1_rule_between_centrelines", "closedness"), 2))
    r[15] = dict(wall_to_wall_um2=ms(loops("wall_to_wall", "mean_um2"), 0), between_centrelines_um2=ms(loops("between_centrelines", "mean_um2"), 0))
    r[16] = ms([v for v in over(nasal, "strands", "nasal_window_1mm", "junctions_off_the_drawn_vessels", "all", "share_with_four_or_more_vessels") if v is not None], 2)
    def pairs(w, word):
        c = get(w, "crossings_without_a_junction", "pairs") or {}
        return sum(v.get(word, 0) for k, v in c.items() if "nerve fibre bed" in k)
    r[17] = ms([pairs(wiring[e], "at_one_depth") for e in EYES if wiring[e]], 1)
    r[18] = dict(pieces_and_of_these_with_an_axis_inside_by_eye=[through_sum(through[e], "the nerve fibre bed") for e in EYES if through[e]])
    r[19] = dict(pieces_and_of_these_with_an_axis_inside_by_eye=[through_sum(through[e], "links") for e in EYES if through[e]])
    r[20] = ms(over(wiring, "crossings_without_a_junction", "not_drawn_against_drawn_at_one_depth_per_mm2"), 2)
    r[21] = "not measured in this stage (judge B's part 'wiring' of measure_net.py was not run; the bed-with-itself count of rows 17 and 18 stands for it)"
    r[22] = dict(cross_en_face_per_mm2=ms(over(wiring, "crossings_without_a_junction", "pairs", "nerve fibre bed x superficial bed", "cross_en_face_per_mm2"), 1),
                 at_one_depth=int(sum(over(wiring, "crossings_without_a_junction", "pairs", "nerve fibre bed x superficial bed", "at_one_depth"))))
    def wrow(w):
        parts = get(w, "both_sides", "parts_of_the_graph_of_vessels_not_drawn") or {}
        return [get(w, "ends_and_islands", "blind_ends_of_vessels_not_drawn_in_the_field_proper"), get(w, "ends_and_islands", "islands (parts without a drawn vessel)", "certain (no cut end)"),
                get(w, "both_sides", "on_no_way_from_an_artery_to_a_vein"), sum(parts[k]["parts"] for k in parts if "certain" in k)]
    r[23] = dict(blind_ends_islands_on_no_way_one_sided_parts_by_eye=[wrow(wiring[e]) for e in EYES if wiring[e]])
    r[24] = ms([flow_get(e, "ring 0.5 to 1.4 mm", NF, "red_cell_speed_mm_s (by length)", "mean") for e in EYES if flow[e]], 2)
    r[25] = dict(below_a_tenth_of_its_mean_speed=ms([flow_get(e, "ring 0.5 to 1.4 mm", NF, "share_of_length_below_a_tenth_of_the_mean_speed") for e in EYES if flow[e]], 3),
                 below_0_1_mm_s=ms([flow_get(e, "ring 0.5 to 1.4 mm", NF, "share_of_length_with_red_cells_below_0.1_mm_s") for e in EYES if flow[e]], 3))
    inner = "within 0.75 mm of the fovea"
    r[26] = dict(F3_speed_three_beds_mm_s=ms([flow_get(e, inner, "three beds of the inner retina", "red_cell_speed_mm_s (by length)", "mean") for e in EYES if flow[e]], 3),
                 F6_deep_over_the_two_above=ms([get(case_a(flow[e]), "capillaries", inner, "speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)") for e in EYES if flow[e]], 3))
    r[27] = {name: {region: ms([flow_get(e, region, name, "sd_over_mean_of_speed_per_vessel") for e in EYES if flow[e]], 2) for region in (inner, "ring 0.5 to 1.4 mm")} for name in ("superficial", "intermediate", "deep")}
    r[28] = {name: ms([flow_get(e, "ring 0.5 to 1.4 mm", name, "share_of_length_below_a_tenth_of_the_mean_speed") for e in EYES if flow[e]], 3) for name in ("superficial", "intermediate", "deep")}
    r[29] = dict(pressure_at_the_arterial_roots_mmhg=ms([get(case_a(flow[e]), "arterial_roots", "solved_pressure_mmhg (weighted by inflow)", "mean") for e in EYES if flow[e]], 1),
                 highest_root_mmhg=max(get(case_a(flow[e]), "arterial_roots", "highest_solved_pressure_mmhg") for e in EYES if flow[e]))
    r[30] = ms([get(case_a(flow[e]), "venous_roots", "share_that_give_blood_to_the_bed") for e in EYES if flow[e]], 3)
    band = "on the head, 0.55 to 1.0 disc radii"
    r[31] = dict(bed_mm_per_mm2_by_eye=[round(get(head[e], "bands", band, "bed_mm_per_mm2"), 1) for e in DISC if head[e]], rule_2_2_by_eye=[round(get(head[e], "bands", band, "rule_2_2_mm_per_mm2"), 1) for e in DISC if head[e]])
    r[32] = dict(spacing_um_by_eye={e: [round(v["all round"], 1) for v in head[e]["spacing_um"].values()] for e in DISC if head[e]})
    r[33] = dict(over_the_rule_by_eye={e: [round(v["bed_mm_per_mm2"] / v["rule_2_2_mm_per_mm2"], 2) for k, v in head[e]["bands"].items() if "beyond" in k] for e in DISC if head[e]})
    r[34] = dict(bare_tips_in_the_field_proper_by_eye=[get(wiring_d[e], "ends_and_islands", "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper") for e in DISC if wiring_d[e]],
                 on_the_head_and_in_what_is_saved_by_eye=[head[e]["tips of drawn vessels with nothing at them: on the head; in what is saved"] for e in DISC if head[e]])
    r[35] = dict(pieces_of_the_bed_in_a_drawn_lumen_in_space_by_eye=[through_sum(through_d[e], "the nerve fibre bed", beyond=False, others=("a drawn artery", "a drawn vein"))[0] for e in DISC if through_d[e]],
                 judge_B_at_one_depth_by_eye=[int(sum(v.get("at_one_depth", 0) for k, v in (get(wiring_d[e], "crossings_without_a_junction", "pairs") or {}).items() if "nerve fibre bed x drawn" in k)) for e in DISC if wiring_d[e]])
    lane = {e: load(M / "fin" / f"lane_eye{e}_3mm_fovea.json") for e in (6001, 6002, 6005)}
    r[36] = {e: (v if v is None else "see work/m/fin/lane_eye%d_3mm_fovea.json" % e) for e, v in lane.items()}
    return r


def main():
    judge = load(JUDGE / "report.json")
    now, errors = {}, {}
    try:
        now = now_rows()
    except Exception as error:  # noqa: BLE001
        errors["rows"] = repr(error)
    # the flow rows of the first rebuild by the same reading of the same files of the solve (the second judge's own result files)
    global flow
    mine = flow
    first_flow = {}
    try:
        flow = {e: load(JUDGE / "work" / "flow" / f"nfl_{e}_fovea3.json") for e in EYES}
        everything = now_rows()
        first_flow = {i: everything[i] for i in range(24, 31)}
    except Exception as error:  # noqa: BLE001
        errors["first_flow"] = repr(error)
    flow = mine
    rows = []
    for i, row in enumerate(judge["rows"]):
        entry = dict(number=i, quantity=row["quantity"], target_or_real=row["target_or_real"], before_round_1_bed=row["before"], after_the_first_rebuild=row["now"],
                     now=now.get(i, "not computed"), where_before_and_after_come_from="the second judge's report.json, word for word; not measured again here")
        if i in first_flow:
            entry["after_the_first_rebuild_read_as_now_is_read"] = first_flow[i]
        rows.append(entry)
    code = {name: hashlib.md5((B / "proto" / name).read_bytes()).hexdigest() for name in ("nfl.py", "beds.py", "field.py", "hashing.py")}
    nets = {}
    for path in sorted(glob.glob(str(B / "networks" / "*.build.json"))):
        d = load(path)
        nets[os.path.basename(path)[: -len(".build.json")]] = dict(md5=d["md5"], seconds=d["seconds_make"], seconds_of_the_bed=d["seconds_nfl"], peak_memory_mb=d["peak_memory_mb"], segments=d["segments"])
    out = dict(
        what="Fourth stage of round 3: the mended bed of the nerve fibre layer. Rows of the second judge's table before (round 1's bed), after the first rebuild and now. Each quantity stands by itself beside its target "
             "or its real value; nothing is added up. 'now' is measured on the delivered networks of eyes 6001 to 6008 (the development eyes: rules were shaped and numbers set on them) with the judges' code, unchanged.",
        code_md5=code, networks=nets, rows=rows, errors=errors, extra=load(B / "work" / "m" / "extra.json") or "work/m/extra.json is written by work/collect_extra.py",
    )
    (B / "measured.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    for row in rows:
        print(row["number"], "|", row["quantity"][:70], "| first:", str(row["after_the_first_rebuild"])[:50], "| NOW:", json.dumps(row["now"], default=float)[:230])
    if errors:
        print("ERRORS", errors)


if __name__ == "__main__":
    main()
