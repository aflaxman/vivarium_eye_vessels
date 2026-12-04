"""Gather the records of the judge's queues into tables (work/tables.md) and one file of numbers (work/summary.json).
Every number is read from a record; nothing is typed in.   python jd_sum.py"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[1]
REC = J / "rec"
JUDGED = [6701, 6702, 6801, 6802, 6803, 6804]
FRESH = list(range(6921, 6937))
EYES = JUDGED + FRESH
FIELDS = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head", "o3": "3 mm about (0.137, -0.291)"}


def read(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def one(eye: int, field: str) -> dict | None:
    row: dict = {"eye": eye, "field": field}
    for variant in ("before", "after", "asis"):
        b = read(REC / "build" / f"{variant}_e{eye}_{field}.json")
        r = read(REC / "rows" / f"{variant}_e{eye}_{field}.json")
        f = read(REC / "flowstat" / f"{variant}_e{eye}_{field}.json")
        if b is None:
            continue
        v: dict = {"seconds": b["seconds_make"], "mb": b["peak_memory_mb_after_make"], "rows": b["segments"], "halo": b["halo"]}
        o = b["own"]
        v["own_field"] = [o["field_proper"]["pieces_on_no_way"], round(o["field_proper"]["mm_on_no_way"], 3)]
        v["own_saved"] = [o["what_is_saved"]["pieces_on_no_way"], round(o["what_is_saved"]["mm_on_no_way"], 3)]
        v["own_built"] = [o["built_box"]["pieces_on_no_way"], round(o["built_box"]["mm_on_no_way"], 3)]
        v["own_saved_by_bed"] = o["what_is_saved"]["by_bed_mm"]
        v["own_built_by_bed"] = o["built_box"]["by_bed_mm"]
        v["parts_saved"] = [[p["across_mm"], p["mm_in_what_is_saved"], p["mm_in_the_field_proper"], p["hangs_on"], p["by_bed_mm"], p["box"]] for p in o["dead_parts_with_a_piece_in_what_is_saved"]]
        v["widest_built"] = o["widest_dead_part_in_the_built_box"]
        v["tips_own"] = o["drawn_tips_with_nothing_at_them"]
        v["length_not_drawn_saved_mm"] = o["what_is_saved"]["length_not_drawn_mm"]
        w = b["wiring"]
        v["record_left_saved"] = w.get("left_standing_on_no_way_in_what_is_saved")
        v["record_left_built"] = w.get("left_standing_on_no_way_in_the_built_box")
        v["record_taken_saved_mm"] = w.get("taken_out_of_what_is_saved_mm")
        v["record_share_saved"] = w.get("share_of_the_length_not_drawn_in_what_is_saved")
        v["record_by_bed"] = w.get("by_bed_mm")
        v["record_wide_saved"] = w.get("taken_out_of_what_is_saved_on_a_branch_wider_than_the_reach")
        v["record_check"] = w.get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm")
        v["tips"] = [w.get("tips"), w.get("tips_bare"), w.get("tips_tied"), w.get("tips_left_bare")]
        v["text"] = {k: [t["pieces_decided_otherwise"], round(t["their_length_mm"], 4), t["bound_mm"]] for k, t in b.get("text", {}).items()}
        v["bed0_rows"] = b["rows_of_bed_0_not_drawn"]
        v["mended"] = b.get("mended_column")
        v["md5"] = b.get("md5")
        v["zone"] = b.get("zone_outline_radius_mm")
        v["centre"] = b["centre"]
        if r is not None:
            for key, short in (("field proper", "B_field"), ("what is saved", "B_saved"), ("what is saved less a rim of 50 um", "B_rim")):
                q = r[key]
                certain = {k: [x["parts"], round(x["length_mm_in_the_field_proper"], 3)] for k, x in q["one_sided"].items()}
                v[short] = {"on_no_way": [q["on_no_way"], round(q["on_no_way_mm"], 3)], "by_bed": q["on_no_way_by_bed_mm"], "blind": q["blind_ends"], "bare_tips": q["bare_tips_of_drawn_vessels"],
                            "stub_mm": round(q["drawn_beyond_last_junction_mm"], 3), "longest_stub_um": round(q["longest_stub_um"], 1),
                            "islands": [q["islands_certain"], round(q["islands_certain_mm"], 3), round(q["islands_certain_mm_in_region"], 3)], "one_sided_certain": sum(certain[k][0] for k in ("arteries only, certain", "veins only, certain", "neither, certain")),
                            "one_sided": certain, "largest_part": q["largest_part_share_by_bed"]}
        if f is not None:
            v["flow_none"] = [f["below_1e-09_of_the_median_flow"]["vessels"], round(f["below_1e-09_of_the_median_flow"]["mm"], 3)]
            v["flow_unsolved"] = [f["not_solved_in_the_field_proper"]["vessels"], round(f["not_solved_in_the_field_proper"]["mm"], 3)]
            v["flow_beds"] = {k: [round(x["mean_speed_mm_s"], 4), round(x["share_of_length_below_a_tenth_of_the_mean"], 4), round(x["share_of_length_above_3_times_the_mean"], 4)] for k, x in f["beds_field_proper"].items()}
            v["flow_lonely"] = f.get("pieces_that_the_other_network_does_not_hold")
        row[variant] = v
    d = read(REC / "diff" / f"e{eye}_{field}.json")
    if d is not None:
        t, a = d["taken_out (in the field before, not after)"], d["added (in the field after, not before)"]
        row["diff"] = {"taken": [t["without_the_same_piece"], t["mm"], t["mm_in_the_field_proper"]], "taken_by_bed": {k: [x["mm"], x["mm_in_the_field_proper"], x["share_of_the_bed_in_what_is_saved"]] for k, x in t["by_bed"].items()},
                       "taken_parts": t["parts"], "taken_wide": [[p["across_mm"], p["mm"], p["mm_in_the_field_proper"], p["box"], p["by_bed_mm"]] for p in t["parts_wider_than_0_5mm"]], "taken_by_width": t["parts_by_width"],
                       "added": [a["without_the_same_piece"], a["mm"]], "added_rows": a.get("rows", []), "added_by_bed": {k: [x["pieces"], x["mm"]] for k, x in a["by_bed"].items()},
                       "other_lumen": [t["with_another_lumen"], a["with_another_lumen"]], "other_label": [t["with_another_label"], a["with_another_label"]], "drawn_changed": [t["drawn"], a["drawn"]],
                       "not_drawn_mm_by_bed_before": t["length_not_drawn_mm_by_bed"]}
    return row if any(k in row for k in ("before", "after", "asis")) else None


def same_rows() -> list[dict]:
    out = []
    for path in sorted((REC / "same").glob("*.json")):
        r = read(path)
        ways = [r["a_in_b"], r["b_in_a"]]
        out.append({"name": path.stem, "region": r["region"], "pieces": [w.get("pieces", 0) for w in ways], "without": [w.get("without_the_same_piece", 0) for w in ways], "other_lumen": [w.get("with_another_lumen", 0) for w in ways],
                    "other_label": [w.get("with_another_kind_bed_or_role", 0) for w in ways], "largest_lumen_um": [w.get("largest_difference_of_lumen_um") for w in ways],
                    "inside_um": [w.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)") for w in ways], "lumen_inside_um": [w.get("pieces_with_another_lumen: um inside the edge (least, median, most)") for w in ways],
                    "by_bed": [{k: [x["without"], x["another_lumen"]] for k, x in w.get("by_bed (pieces that are not drawn)", {}).items() if x["without"] or x["another_lumen"]} for w in ways],
                    "examples": [w.get("examples (x, y, bed, role, um inside)") for w in ways], "box": r["box"]})
    return out


def main() -> None:
    rows = [r for eye in EYES for field in FIELDS if (r := one(eye, field)) is not None]
    summary: dict = {"rows": rows, "same": same_rows()}
    lines: list[str] = []

    def cell(v):
        return "-" if v is None else str(v)

    for field, label in FIELDS.items():
        mine = [r for r in rows if r["field"] == field]
        if not mine:
            continue
        lines.append(f"\n### {label}\n")
        lines.append("| eye | BEFORE, second judge's rows, field proper: vessels on no way; mm / blind ends / islands (mm) / one-sided parts / bare tips | BEFORE, my count: pieces; mm in the field proper / in what is saved | BEFORE, by the solve: vessels without flow; mm | dead parts with a piece in what is saved: width mm (mm saved; hangs on) | AFTER, second judge's rows (the same) | AFTER, my count: field proper / what is saved / built box | AFTER, by the solve | AFTER, saved less a rim of 50 um: on no way | taken out: pieces; mm (of it in the field proper) | parts taken wider than 0.5 mm: width (mm) | added: pieces; mm | text 'edge' / 'alone': pieces decided otherwise (after) |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in mine:
            b, a, d = r.get("before", {}), r.get("after", {}), r.get("diff", {})

            def rowsB(v):
                q = v.get("B_field")
                if q is None:
                    return "-"
                return f"{q['on_no_way'][0]}; {q['on_no_way'][1]} / {q['blind']} / {q['islands'][0]} ({q['islands'][1]}) / {q['one_sided_certain']} / {q['bare_tips']}"

            parts = "; ".join(f"{p[0]:.2f} ({p[1]:.2f}; {p[3]})" for p in b.get("parts_saved", [])[:4]) or "none"
            wide = "; ".join(f"{p[0]:.2f} ({p[1]:.2f})" for p in d.get("taken_wide", [])) or "none"
            lines.append(f"| {r['eye']} | {rowsB(b)} | {cell(b.get('own_field'))} / {cell(b.get('own_saved'))} | {cell(b.get('flow_none'))} | {parts} | {rowsB(a)} | {cell(a.get('own_field'))} / {cell(a.get('own_saved'))} / {cell(a.get('own_built'))} | {cell(a.get('flow_none'))} | "
                         f"{cell(a.get('B_rim', {}).get('on_no_way'))} | {cell(d.get('taken'))} | {wide} | {cell(d.get('added'))} | {cell(a.get('text', {}).get('edge'))} / {cell(a.get('text', {}).get('alone'))} |")
        # totals
        n = len(mine)

        def total(variant, key, index):
            return sum((r.get(variant, {}).get(key) or [0, 0])[index] for r in mine)

        def count(variant, key):
            return sum(1 for r in mine if (r.get(variant, {}).get(key) or [0, 0])[0] > 0)

        def totalB(variant, region, index):
            return sum(r.get(variant, {}).get(region, {}).get("on_no_way", [0, 0])[index] for r in mine)

        def countB(variant, region):
            return sum(1 for r in mine if r.get(variant, {}).get(region, {}).get("on_no_way", [0, 0])[0] > 0)

        block = {"fields": n}
        for variant in ("before", "after"):
            block[variant] = {
                "B_field: fields; vessels; mm": [countB(variant, "B_field"), totalB(variant, "B_field", 0), round(totalB(variant, "B_field", 1), 3)],
                "B_rim: fields; vessels; mm": [countB(variant, "B_rim"), totalB(variant, "B_rim", 0), round(totalB(variant, "B_rim", 1), 3)],
                "own field: fields; pieces; mm": [count(variant, "own_field"), total(variant, "own_field", 0), round(total(variant, "own_field", 1), 3)],
                "own saved: fields; pieces; mm": [count(variant, "own_saved"), total(variant, "own_saved", 0), round(total(variant, "own_saved", 1), 3)],
                "own built: fields; pieces; mm": [count(variant, "own_built"), total(variant, "own_built", 0), round(total(variant, "own_built", 1), 3)],
                "no flow: fields; vessels; mm": [count(variant, "flow_none"), total(variant, "flow_none", 0), round(total(variant, "flow_none", 1), 3)],
                "blind ends (B, field)": sum(r.get(variant, {}).get("B_field", {}).get("blind", 0) for r in mine),
                "islands certain (B): fields; islands; mm": [sum(1 for r in mine if r.get(variant, {}).get("B_field", {}).get("islands", [0])[0] > 0), sum(r.get(variant, {}).get("B_field", {}).get("islands", [0])[0] for r in mine),
                                                            round(sum(r.get(variant, {}).get("B_field", {}).get("islands", [0, 0])[1] for r in mine), 3)],
                "one-sided certain (B, field)": sum(r.get(variant, {}).get("B_field", {}).get("one_sided_certain", 0) for r in mine),
                "bare tips (B, field)": sum(r.get(variant, {}).get("B_field", {}).get("bare_tips", 0) for r in mine),
                "eyes with a dead part in what is saved": sorted(r["eye"] for r in mine if (r.get(variant, {}).get("own_saved") or [0])[0] > 0),
                "seconds: median, most": [float(np.median([r[variant]["seconds"] for r in mine if variant in r])), float(np.max([r[variant]["seconds"] for r in mine if variant in r]))] if any(variant in r for r in mine) else None,
                "MB: median, most": [float(np.median([r[variant]["mb"] for r in mine if variant in r])), float(np.max([r[variant]["mb"] for r in mine if variant in r]))] if any(variant in r for r in mine) else None,
                "share taken out of what is saved, %: mean, least, most": [round(100 * float(np.mean(x)), 3), round(100 * float(np.min(x)), 3), round(100 * float(np.max(x)), 3)]
                if (x := [r[variant]["record_share_saved"] for r in mine if variant in r and r[variant].get("record_share_saved") is not None]) else None,
                "check on the smaller box: pieces": sum((r.get(variant, {}).get("record_check") or {}).get("0.3", {}).get("pieces", 0) for r in mine),
                "text edge: pieces decided otherwise": sum((r.get(variant, {}).get("text", {}).get("edge") or [0])[0] for r in mine),
                "text alone: pieces decided otherwise; fields": [sum((r.get(variant, {}).get("text", {}).get("alone") or [0])[0] for r in mine), sum(1 for r in mine if (r.get(variant, {}).get("text", {}).get("alone") or [0])[0] > 0)],
            }
        if any("asis" in r for r in mine):
            block["asis"] = {"seconds: median, most": [float(np.median([r["asis"]["seconds"] for r in mine if "asis" in r])), float(np.max([r["asis"]["seconds"] for r in mine if "asis" in r]))],
                             "MB: median, most": [float(np.median([r["asis"]["mb"] for r in mine if "asis" in r])), float(np.max([r["asis"]["mb"] for r in mine if "asis" in r]))],
                             "B_field: fields; vessels; mm": [countB("asis", "B_field"), totalB("asis", "B_field", 0), round(totalB("asis", "B_field", 1), 3)], "fields": sum(1 for r in mine if "asis" in r),
                             "share taken out of what is saved, %: mean, least, most": [round(100 * float(np.mean(x)), 3), round(100 * float(np.min(x)), 3), round(100 * float(np.max(x)), 3)]
                             if (x := [r["asis"]["record_share_saved"] for r in mine if "asis" in r and r["asis"].get("record_share_saved") is not None]) else None}
        with_diff = [r for r in mine if "diff" in r]
        if with_diff:
            block["taken: fields with something; pieces; mm; mm in the field proper"] = [sum(1 for r in with_diff if r["diff"]["taken"][0] > 0), sum(r["diff"]["taken"][0] for r in with_diff), round(sum(r["diff"]["taken"][1] for r in with_diff), 3),
                                                                                         round(sum(r["diff"]["taken"][2] for r in with_diff), 3)]
            beds: dict = {}
            for r in with_diff:
                for k, x in r["diff"]["taken_by_bed"].items():
                    beds[k] = round(beds.get(k, 0.0) + x[0], 4)
            block["taken by bed mm"] = beds
            block["added: fields; pieces; mm"] = [sum(1 for r in with_diff if r["diff"]["added"][0] > 0), sum(r["diff"]["added"][0] for r in with_diff), round(sum(r["diff"]["added"][1] for r in with_diff), 4)]
            block["other lumen; other label; drawn pieces changed"] = [sum(sum(r["diff"]["other_lumen"]) for r in with_diff), sum(sum(r["diff"]["other_label"]) for r in with_diff), sum(sum(r["diff"]["drawn_changed"]) for r in with_diff)]
            block["widths of the parts taken wider than 0.5 mm"] = sorted(p[0] for r in with_diff for p in r["diff"]["taken_wide"])
        summary.setdefault("by_field", {})[label] = block
    (J / "work" / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    text = ["# Tables of the judge's queues (made by code/jd_sum.py from the records)\n"]
    for label, block in summary.get("by_field", {}).items():
        text.append(f"\n## {label}: sums\n")
        for k, v in block.items():
            if isinstance(v, dict):
                text.append(f"- **{k}**")
                for kk, vv in v.items():
                    text.append(f"  - {kk}: {vv}")
            else:
                text.append(f"- {k}: {v}")
    text += lines
    text.append("\n## The same tissue (second judge's same_tissue.py, unchanged)\n")
    text.append("| pair | region | pieces (each way) | without the same piece | another lumen | another label | how far inside (um) | by bed |")
    text.append("|---|---|---|---|---|---|---|---|")
    for s in summary["same"]:
        text.append(f"| {s['name']} | {s['region']} | {s['pieces']} | {s['without']} | {s['other_lumen']} | {s['other_label']} | {s['inside_um']} {s['lumen_inside_um']} | {s['by_bed']} |")
    (J / "work" / "tables.md").write_text("\n".join(text) + "\n")
    for label, block in summary.get("by_field", {}).items():
        print(label, "fields", block["fields"])
        for variant in ("before", "after"):
            b = block[variant]
            print("  ", variant, "| B field", b["B_field: fields; vessels; mm"], "| own field", b["own field: fields; pieces; mm"], "| own saved", b["own saved: fields; pieces; mm"], "| no flow", b["no flow: fields; vessels; mm"],
                  "| blind", b["blind ends (B, field)"], "| islands", b["islands certain (B): fields; islands; mm"], "| rim", b["B_rim: fields; vessels; mm"], "| eyes", b["eyes with a dead part in what is saved"])
        print("   taken", block.get("taken: fields with something; pieces; mm; mm in the field proper"), block.get("taken by bed mm"), "| added", block.get("added: fields; pieces; mm"), "| wide", block.get("widths of the parts taken wider than 0.5 mm"))
    worst = [s for s in summary["same"] if sum(s["without"]) or sum(s["other_lumen"]) or sum(s["other_label"])]
    print("same tissue: comparisons", len(summary["same"]), "pieces", sum(sum(s["pieces"]) for s in summary["same"]), "| with a difference:", [(s["name"], s["region"], s["without"], s["other_lumen"]) for s in worst])


if __name__ == "__main__":
    main()
