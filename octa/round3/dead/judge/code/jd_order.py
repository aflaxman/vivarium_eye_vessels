"""The two orders beside each other (coordinator's note of 12:09), from the records of phase B.
  A  as frozen: no bed of the nerve fibre layer in the graph of the removal, bound 1.0 mm (variant "after")
  B  round 1's bed laid first and staying in the graph, bound 1.0 mm (variant "bedfirst")
  D  the delivered pattern: round 1's bed in the graph, bound 0.5 mm (variant "asis"; 6 mm fields only)
python jd_order.py  ->  work/order_summary.json, work/order_tables.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[1]
REC = J / "rec"
FIELDS = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea"}


def read(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def med(values, digits=2):
    v = [x for x in values if x is not None]
    if not v:
        return "-"
    return f"{np.median(v):.{digits}f} ({min(v):.{digits}f} to {max(v):.{digits}f}; n {len(v)})"


def main() -> None:
    eyes = sorted(int(p.name.split("_e")[1].split("_")[0]) for p in (REC / "build").glob("bedfirst_e*_f6.json"))
    out: dict = {"eyes": eyes, "fields": {}}
    lines = [f"# Order A against order B, {len(eyes)} eyes {eyes} (code/jd_order.py)\n"]
    for field, label in FIELDS.items():
        rows = []
        for eye in eyes:
            row: dict = {"eye": eye}
            for variant, key in (("after", "A"), ("bedfirst", "B"), ("asis", "D")):
                b = read(REC / "build" / f"{variant}_e{eye}_{field}.json")
                r = read(REC / "rows" / f"{variant}_e{eye}_{field}.json")
                if b is None:
                    continue
                o = b["own"]
                v = {"own_field": [o["field_proper"]["pieces_on_no_way"], round(o["field_proper"]["mm_on_no_way"], 3)], "own_saved": [o["what_is_saved"]["pieces_on_no_way"], round(o["what_is_saved"]["mm_on_no_way"], 3)],
                     "own_saved_by_bed": o["what_is_saved"]["by_bed_mm"], "share_taken_saved": b["wiring"].get("share_of_the_length_not_drawn_in_what_is_saved"), "seconds": b["seconds_make"], "mb": b["peak_memory_mb_after_make"],
                     "tips": [b["wiring"].get("tips_bare"), b["wiring"].get("tips_left_bare")], "record_left_saved": b["wiring"].get("left_standing_on_no_way_in_what_is_saved"), "check": b["wiring"].get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm")}
                if r is not None:
                    q = r["field proper"]
                    v["B_field"] = {"on_no_way": [q["on_no_way"], round(q["on_no_way_mm"], 3)], "by_bed": q["on_no_way_by_bed_mm"], "blind": q["blind_ends"], "islands": [q["islands_certain"], round(q["islands_certain_mm"], 3)], "bare_tips": q["bare_tips_of_drawn_vessels"],
                                    "one_sided": sum(q["one_sided"][k]["parts"] for k in ("arteries only, certain", "veins only, certain", "neither, certain"))}
                row[key] = v
            d = read(REC / "diff" / f"bedfirst_to_after_e{eye}_{field}.json")
            if d is not None:
                t, a = d["taken_out (in the field before, not after)"], d["added (in the field after, not before)"]
                win = t["by_window"].get(label, {})
                sup = win.get("superficial", {"mm": 0.0, "bed_mm": 0.0})
                row["A_takes_that_B_keeps"] = {"superficial_mm_field": sup["mm"], "superficial_bed_mm_field": sup["bed_mm"], "share_%": round(100 * sup["mm"] / max(sup["bed_mm"], 1e-9), 3),
                                               "other_beds_mm_field": {k: x["mm"] for k, x in win.items() if k not in ("superficial", "nerve fibre layer") and x["mm"] > 0},
                                               "parts_wider_than_0.5": None if "superficial_parts" not in t else [[p[0], p[1]] for p in t["superficial_parts"]["wider_than_0_5mm"]],
                                               "parts": None if "superficial_parts" not in t else t["superficial_parts"]["parts"], "by_width": None if "superficial_parts" not in t else t["superficial_parts"]["by_width"],
                                               "A_has_and_B_has_not": {k: [x["pieces"], x["mm"]] for k, x in a["by_bed"].items()}}
            d = read(REC / "diff" / f"asis_to_bedfirst_e{eye}_{field}.json")
            if d is not None:
                t = d["taken_out (in the field before, not after)"]
                win = t["by_window"].get(label, {})
                row["B_takes_that_D_keeps"] = {k: x["mm"] for k, x in win.items() if x["mm"] > 0}
                row["B_takes_that_D_keeps_parts"] = [[p["across_mm"], p["mm"]] for p in t["parts_wider_than_0_5mm"]]
            d = read(REC / "diff" / f"asis_to_after_e{eye}_{field}.json")
            if d is not None:
                t = d["taken_out (in the field before, not after)"]
                row["A_takes_that_D_keeps_by_window"] = {w: {k: [x["mm"], x["bed_mm"]] for k, x in beds.items() if k != "nerve fibre layer"} for w, beds in t["by_window"].items()}
            f = read(REC / "flowstat" / f"bedfirst_e{eye}_{field}.json")
            if f is not None:
                lone = f.get("pieces_that_the_other_network_does_not_hold", {}).get("superficial")
                bed = f["beds_field_proper"].get("superficial", {})
                row["blood_in_what_B_keeps_and_A_takes"] = None if lone is None else {
                    "mm": round(lone["mm"], 3), "mean_speed": round(lone["mean_speed_mm_s"], 4), "bed_mean_speed": round(bed.get("mean_speed_mm_s", float("nan")), 4),
                    "share_below_a_tenth_of_the_bed_mean": lone["share_of_length_below_a_tenth_of_the_bed_mean"], "share_without_flow": lone["share_of_length_with_no_flow (below 1e-9 of the median flow)"],
                    "bed_share_below_a_tenth": round(bed.get("share_of_length_below_a_tenth_of_the_mean", float("nan")), 4)}
                row["B_flow_none"] = [f["below_1e-09_of_the_median_flow"]["vessels"], round(f["below_1e-09_of_the_median_flow"]["mm"], 3)]
            rows.append(row)
        out["fields"][label] = rows
        lines.append(f"\n## {label}\n")
        lines.append("| eye | A: second judge's rows, field proper: on no way; mm / blind ends / islands / bare tips | A: my count, field proper / what is saved | B: second judge's rows | B: my count, field proper / what is saved (by bed) | A takes and B keeps: superficial mm in the field proper (share of the bed there, %) | of it parts wider than 0.5 mm: width (mm) | blood in it in network B: mean speed mm/s (bed) / share below a tenth of the bed's mean (bed) / share without flow | B takes that the delivered pattern keeps (mm by bed) |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            def bq(v):
                q = v.get("B_field") if v else None
                return "-" if q is None else f"{q['on_no_way'][0]}; {q['on_no_way'][1]} / {q['blind']} / {q['islands'][0]} / {q['bare_tips']}"

            A, B = r.get("A", {}), r.get("B", {})
            t = r.get("A_takes_that_B_keeps")
            bl = r.get("blood_in_what_B_keeps_and_A_takes")
            lines.append(f"| {r['eye']} | {bq(A)} | {A.get('own_field', '-')} / {A.get('own_saved', '-')} | {bq(B)} | {B.get('own_field', '-')} / {B.get('own_saved', '-')} {B.get('own_saved_by_bed', '')} | "
                         + ("-" if t is None else f"{t['superficial_mm_field']:.2f} ({t['share_%']:.2f})") + " | " + ("-" if t is None or t["parts_wider_than_0.5"] is None else (f"{t['parts']} parts; " + ("; ".join(f"{p[0]:.2f} ({p[1]:.2f})" for p in t["parts_wider_than_0.5"]) or "none wider"))) + " | "
                         + ("-" if bl is None else f"{bl['mean_speed']:.3f} ({bl['bed_mean_speed']:.3f}) / {bl['share_below_a_tenth_of_the_bed_mean']:.2f} ({bl['bed_share_below_a_tenth']:.2f}) / {bl['share_without_flow']:.2f}") + " | " + str(r.get("B_takes_that_D_keeps", "-")) + " |")
        ts = [r["A_takes_that_B_keeps"] for r in rows if "A_takes_that_B_keeps" in r]
        bl = [r["blood_in_what_B_keeps_and_A_takes"] for r in rows if r.get("blood_in_what_B_keeps_and_A_takes")]
        block = {
            "eyes": len(rows),
            "A: fields with a vessel on no way in the field proper (second judge) / pieces in what is saved (mine)": [sum(1 for r in rows if r.get("A", {}).get("B_field", {}).get("on_no_way", [0])[0] > 0), sum(1 for r in rows if r.get("A", {}).get("own_saved", [0])[0] > 0)],
            "B: the same": [sum(1 for r in rows if r.get("B", {}).get("B_field", {}).get("on_no_way", [0])[0] > 0), sum(1 for r in rows if r.get("B", {}).get("own_saved", [0])[0] > 0)],
            "B: on no way in the field proper, sum: vessels; mm; by bed": [sum(r.get("B", {}).get("B_field", {}).get("on_no_way", [0, 0])[0] for r in rows), round(sum(r.get("B", {}).get("B_field", {}).get("on_no_way", [0, 0])[1] for r in rows), 3),
                                                                         {k: round(sum(r.get("B", {}).get("B_field", {}).get("by_bed", {}).get(k, 0.0) for r in rows), 3) for k in ("nerve fibre layer", "superficial", "intermediate", "deep", "connecting")}],
            "B: my count in what is saved, sum: pieces; mm": [sum(r.get("B", {}).get("own_saved", [0, 0])[0] for r in rows), round(sum(r.get("B", {}).get("own_saved", [0, 0])[1] for r in rows), 3)],
            "D: on no way in the field proper, sum: vessels; mm": [sum(r.get("D", {}).get("B_field", {}).get("on_no_way", [0, 0])[0] for r in rows), round(sum(r.get("D", {}).get("B_field", {}).get("on_no_way", [0, 0])[1] for r in rows), 3)],
            "blind ends A / B (second judge, field proper, sum)": [sum(r.get("A", {}).get("B_field", {}).get("blind", 0) for r in rows), sum(r.get("B", {}).get("B_field", {}).get("blind", 0) for r in rows)],
            "islands A / B (second judge, sum)": [sum(r.get("A", {}).get("B_field", {}).get("islands", [0])[0] for r in rows), sum(r.get("B", {}).get("B_field", {}).get("islands", [0])[0] for r in rows)],
            "bare tips A / B (second judge, field proper, sum)": [sum(r.get("A", {}).get("B_field", {}).get("bare_tips", 0) for r in rows), sum(r.get("B", {}).get("B_field", {}).get("bare_tips", 0) for r in rows)],
            "A takes and B keeps, superficial mm in the field proper: median (least to most)": med([t["superficial_mm_field"] for t in ts]),
            "as a share of the superficial bed of the field, %": med([t["share_%"] for t in ts], 3),
            "share taken out of what is saved by the removal, % of the length not drawn: A": med([100 * r["A"]["share_taken_saved"] for r in rows if "A" in r and r["A"].get("share_taken_saved") is not None], 3),
            "the same: B": med([100 * r["B"]["share_taken_saved"] for r in rows if "B" in r and r["B"].get("share_taken_saved") is not None], 3),
            "the same: D": med([100 * r["D"]["share_taken_saved"] for r in rows if "D" in r and r["D"].get("share_taken_saved") is not None], 3),
            "blood in what B keeps and A takes: mm, all eyes": round(sum(b["mm"] for b in bl), 2),
            "its mean speed over the bed's mean speed, by eye": med([b["mean_speed"] / b["bed_mean_speed"] for b in bl]),
            "share of its length below a tenth of the bed's mean, by eye": med([b["share_below_a_tenth_of_the_bed_mean"] for b in bl]),
            "the same share over all eyes together (by length)": round(sum(b["share_below_a_tenth_of_the_bed_mean"] * b["mm"] for b in bl) / max(sum(b["mm"] for b in bl), 1e-9), 3) if bl else None,
            "the same share for the superficial bed around it, by eye": med([b["bed_share_below_a_tenth"] for b in bl]),
            "share of its length without flow (below 1e-9 of the median flow), by eye": med([b["share_without_flow"] for b in bl]),
            "seconds A / B / D (median)": [float(np.median([r[k]["seconds"] for r in rows if k in r])) if any(k in r for r in rows) else None for k in ("A", "B", "D")],
            "MB A / B / D (median)": [float(np.median([r[k]["mb"] for r in rows if k in r])) if any(k in r for r in rows) else None for k in ("A", "B", "D")],
        }
        out.setdefault("sums", {})[label] = block
        lines.append("")
        for k, v in block.items():
            lines.append(f"- {k}: {v}")
    # the same tissue under B and under A
    same = {"A": [], "B": []}
    for path in sorted((REC / "same").glob("*.json")):
        name = path.stem
        key = "B" if name.startswith("bedfirst_") else ("A" if name.startswith("after_") else None)
        if key is None:
            continue
        r = read(path)
        ways = [r["a_in_b"], r["b_in_a"]]
        beds: dict = {}
        for w in ways:
            for k, x in w.get("by_bed (pieces that are not drawn)", {}).items():
                c = beds.setdefault(k, [0, 0, 0])
                c[0] += x["pieces"]; c[1] += x["without"]; c[2] += x["another_lumen"]
        inside = [w.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)") for w in ways]
        same[key].append({"name": name, "region": r["region"], "pieces": sum(w.get("pieces", 0) for w in ways), "without": sum(w.get("without_the_same_piece", 0) for w in ways), "other_lumen": sum(w.get("with_another_lumen", 0) for w in ways),
                          "other_label": sum(w.get("with_another_kind_bed_or_role", 0) for w in ways), "drawn_without": sum(w.get("drawn_vessels", {}).get("without", 0) for w in ways), "by_bed": beds,
                          "farthest_inside_um": max([i[3] for i in inside if i], default=None)})
    out["same_tissue"] = {}
    lines.append("\n## The same tissue (second judge's same_tissue.py), under A and under B\n")
    for key in ("A", "B"):
        rows_ = same[key]
        beds: dict = {}
        for s in rows_:
            for k, c in s["by_bed"].items():
                t = beds.setdefault(k, [0, 0, 0])
                t[0] += c[0]; t[1] += c[1]; t[2] += c[2]
        bad = [s for s in rows_ if s["without"] or s["other_lumen"] or s["other_label"]]
        block = {"comparisons": len(rows_), "pieces held against each other": sum(s["pieces"] for s in rows_), "without the same piece": sum(s["without"] for s in rows_), "another lumen": sum(s["other_lumen"] for s in rows_),
                 "another label": sum(s["other_label"] for s in rows_), "comparisons with a difference": len(bad), "by bed (pieces, without, another lumen)": beds,
                 "with a difference": [[s["name"], s["region"], s["without"], s["other_lumen"], {k: c[1:] for k, c in s["by_bed"].items() if c[1] or c[2]}, s["farthest_inside_um"]] for s in bad]}
        out["same_tissue"][key] = block
        lines.append(f"- **order {key}**: {block}")
    (J / "work" / "order_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    (J / "work" / "order_tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
