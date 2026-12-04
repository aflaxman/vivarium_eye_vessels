"""The fault before and after the mend as one compact table per field size (second judge), from work/summary.json and,
for the 6 mm fields of eyes 6929 to 6936, from the records of queue sj5.   python sj_fault_table.py > work/sj_fault.md
"""
import json
from pathlib import Path

J = Path(__file__).resolve().parents[1]
s = json.loads((J / "work" / "summary.json").read_text())
FIELDS = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head", "o3": "an odd 3 mm field about (0.137, -0.291)"}
HEAD = ("| eyes | fields | BEFORE: rows, field proper: fields with a vessel on no way; vessels; mm | BEFORE: count on the built graph, what is saved: fields; pieces; mm | BEFORE: islands with length in the field proper; blind ends; vessels without flow (solve) "
        "| AFTER: rows, field proper: vessels; mm; blind ends; islands with length in the field proper | AFTER: count on the built graph: pieces in the field proper / in what is saved / in the built box | AFTER: vessels without flow (solve) |\n|---|---|---|---|---|---|---|---|")
GROUPS = [("6701", [6701]), ("6801", [6801]), ("6803", [6803]), ("6702, 6802, 6804", [6702, 6802, 6804]), ("6921 to 6928", list(range(6921, 6929))), ("6929 to 6936", list(range(6929, 6937)))]


def cell_before(rr):
    b = [r["before"] for r in rr if "before" in r]
    if not b:
        return "-", "-", "-"
    bf = [x["B_field"] for x in b if "B_field" in x]
    c1 = f"{sum(1 for q in bf if q['on_no_way'][0])}; {sum(q['on_no_way'][0] for q in bf)}; {sum(q['on_no_way'][1] for q in bf):.3f}" if bf else "-"
    c2 = f"{sum(1 for x in b if x['own_saved'][0])}; {sum(x['own_saved'][0] for x in b)}; {sum(x['own_saved'][1] for x in b):.3f}"
    fl = [x["flow_none"] for x in b if x.get("flow_none") is not None]
    c3 = (f"{sum(1 for q in bf if q['islands'][2] > 0)}; {sum(q['blind'] for q in bf)}; " if bf else "-; -; ") + (f"{sum(v[0] for v in fl)}" if fl else "-")
    return c1, c2, c3


def cell_after(rr):
    a = [r["after"] for r in rr if "after" in r]
    if not a:
        return "-", "-", "-"
    bf = [x["B_field"] for x in a if "B_field" in x]
    c1 = f"{sum(q['on_no_way'][0] for q in bf)}; {sum(q['on_no_way'][1] for q in bf):.3f}; {sum(q['blind'] for q in bf)}; {sum(1 for q in bf if q['islands'][2] > 0)}" if bf else "-"
    c2 = f"{sum(x['own_field'][0] for x in a)} / {sum(x['own_saved'][0] for x in a)} / {sum(x['own_built'][0] for x in a)}"
    fl = [x["flow_none"] for x in a if x.get("flow_none") is not None]
    c3 = f"{sum(v[0] for v in fl)}" if fl else "-"
    return c1, c2, c3


def sj6(eyes):
    """Rows as the summary has them, made from the records of queue sj5 (6 mm; rows after only)."""
    out = []
    for eye in eyes:
        pa, pb, pr = J / "rec" / "build" / f"sj6_e{eye}_f6.json", J / "rec" / "build" / f"sj6before_e{eye}_f6.json", J / "rec" / "rows" / f"sj6_e{eye}_f6.json"
        if not pa.exists():
            continue
        a = json.load(open(pa))["own"]
        row = {"eye": eye, "field": "f6", "after": {"own_field": [a["field_proper"]["pieces_on_no_way"], a["field_proper"]["mm_on_no_way"]], "own_saved": [a["what_is_saved"]["pieces_on_no_way"], a["what_is_saved"]["mm_on_no_way"]],
                                                    "own_built": [a["built_box"]["pieces_on_no_way"], a["built_box"]["mm_on_no_way"]]}}
        if pr.exists():
            q = json.load(open(pr))["field proper"]
            row["after"]["B_field"] = {"on_no_way": [q["on_no_way"], q["on_no_way_mm"]], "blind": q["blind_ends"], "islands": [q["islands_certain"], q["islands_certain_mm"], q["islands_certain_mm_in_region"]]}
        if pb.exists():
            b = json.load(open(pb))["own"]
            row["before"] = {"own_field": [b["field_proper"]["pieces_on_no_way"], b["field_proper"]["mm_on_no_way"]], "own_saved": [b["what_is_saved"]["pieces_on_no_way"], b["what_is_saved"]["mm_on_no_way"]]}
        out.append(row)
    return out


for f, label in FIELDS.items():
    rows = [r for r in s["rows"] if r["field"] == f and "after" in r]
    extra = sj6(range(6929, 6937)) if f == "f6" else []
    have = {r["eye"] for r in rows}
    rows += [r for r in extra if r["eye"] not in have]
    if not rows:
        continue
    print(f"\n**{label}**\n\n{HEAD}")
    for name, eyes in GROUPS + [("ALL", sorted({r['eye'] for r in rows}))]:
        rr = [r for r in rows if r["eye"] in eyes]
        if not rr:
            continue
        b1, b2, b3 = cell_before(rr)
        a1, a2, a3 = cell_after(rr)
        mark = "**" if name == "ALL" else ""
        print(f"| {mark}{name}{mark} | {len(rr)} | {b1} | {b2} | {b3} | {a1} | {a2} | {a3} |")
