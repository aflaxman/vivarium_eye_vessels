"""Put the report together: report.md and report.json in the judge's folder.

    python build_report.py

Read: work/table.json (collect.py: every row, every design measured), work/rules.json
(rules_summary.py), and the parts the judge wrote by hand in report_parts/:
    head.md, method.md           title and in short; what was measured and how   (before the table)
    table_notes.md               how to read the table
    rules.md, designs_ls.md, designs_fitted.md, claims.md, tail.md
                                 the rules per design, the faults per design, claims not reproduced,
                                 the intermediate bed, limits, files               (after the table)
    rules_cells.json   per design: the cells of the table of rules and the list of faults
    claims.json        the claims that could not be reproduced (a list of sentences)
    verdict.txt        the verdict (no composite score: what each design keeps and misses)
    short_rows.json    which rows go into the short table of the structured answer, with a short
                       name for each (a list of [beginning of the quantity, short name, target if rewritten])
Written: report.md, report.json, work/structured_output.json (the short form that is handed back
to the workflow: the same cells, fewer rows, shorter names).
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
JUDGE = HERE.parent
WORK = JUDGE / "work"
PARTS = JUDGE / "report_parts"
ORDER = ["units", "lobules", "sprouts", "fitted"]
HEADS = {"units": "Round 1 units", "lobules": "lobules", "sprouts": "sprouts", "fitted": "fitted"}
NOT_MEASURED = "not measured"


def table_markdown(table: dict) -> str:
    names = [n for n in ORDER if n in table["designs"]]
    lines: list[str] = []
    section = None
    for r in table["rows"]:
        if r["section"] != section:
            section = r["section"]
            lines += ["", f"### {section}", "", "| Quantity | Target or real value (source) | " + " | ".join(HEADS[n] for n in names) + " | Nearest |", "|---|---|" + "---|" * (len(names) + 1)]
        lines.append("| " + " | ".join([r["quantity"], r["target_or_real"]] + [str(r["cells"].get(n, NOT_MEASURED)) for n in names] + [r["nearest"]]) + " |")
    return "\n".join(lines) + "\n"


def fmt(x, digits: int = 2) -> str:
    if x is None:
        return "n/a"
    if abs(x) >= 1000:
        return f"{x:,.0f}"
    return f"{x:.{digits}f}" if abs(x) < 100 else f"{x:.0f}"


def intermediate_cells(table: dict) -> dict[str, str]:
    """The cells of the small table of section 6, for the designs measured, in the order of ORDER."""
    blocks = table.get("intermediate_bed", {})
    names = [n for n in ORDER]

    def cells(make) -> str:
        return " | ".join(make(blocks[n]) if n in blocks else NOT_MEASURED for n in names)

    return {
        "@@I_LEN@@": cells(lambda b: f"{fmt(b['intermediate_over_superficial_at_2mm_nasal'])} / {fmt(b['intermediate_over_deep_at_2mm_nasal'])} (in the ring {fmt(b['intermediate_over_superficial_in_the_ring'])} / {fmt(b['intermediate_over_deep_in_the_ring'])})"),
        "@@I_DRAIN@@": cells(lambda b: f"{fmt(b['draining_places_over_collecting_venules_of_the_deep_bed'])}; {fmt(b['share_of_deep_collecting_venules_with_a_draining_place_of_the_intermediate_bed_within_60um'])}"),
        "@@I_ORDER@@": cells(lambda b: fmt(b["cos2_of_intermediate_capillaries_to_the_nearest_deep_foot_15_to_150um"])),
        "@@D_ORDER@@": cells(lambda b: f"{fmt(b['cos2_of_deep_capillaries_to_the_nearest_foot_15_to_50um'])} (both beds by their lengths: {fmt(b['cos2_of_the_two_beds_together_by_their_lengths_in_the_ring (arithmetic, not a measured slab)'])})"),
        "@@I_PLANE@@": cells(lambda b: f"{fmt(b['inclination_deg (superficial, intermediate, deep)'][1], 1)} (superficial {fmt(b['inclination_deg (superficial, intermediate, deep)'][0], 0)}, deep {fmt(b['inclination_deg (superficial, intermediate, deep)'][2], 1)})"),
        "@@I_LOOPS@@": cells(lambda b: f"{fmt(b['share_of_the_window_at_2mm_nasal_inside_loops_closed_by_its_own_vessels'])}; {fmt(b['loop_area_wall_to_wall_um2_mean'])}"),
    }


def row_out(r: dict, quantity: str | None = None) -> dict:
    cells = r["cells"]
    return {
        "quantity": quantity or r["quantity"],
        "target_or_real": r["target_or_real"],
        "units_round1": str(cells.get("units", NOT_MEASURED)),
        "lobules": str(cells.get("lobules", NOT_MEASURED)),
        "sprouts": str(cells.get("sprouts", NOT_MEASURED)),
        "fitted": str(cells.get("fitted", NOT_MEASURED)),
        "nearest": r["nearest"],
    }


def main() -> None:
    table = json.loads((WORK / "table.json").read_text())
    rules_measured = json.loads((WORK / "rules.json").read_text()) if (WORK / "rules.json").exists() else {}
    head = (PARTS / "head.md").read_text().rstrip() + "\n\n" + (PARTS / "method.md").read_text()
    after = "\n\n".join((PARTS / name).read_text().rstrip() for name in ("rules.md", "designs_ls.md", "designs_fitted.md", "claims.md", "tail.md"))
    rules_cells = json.loads((PARTS / "rules_cells.json").read_text())
    claims = json.loads((PARTS / "claims.json").read_text())
    verdict = (PARTS / "verdict.txt").read_text().strip()
    short = json.loads((PARTS / "short_rows.json").read_text())

    report_path = JUDGE / "report.md"
    for token, cells in intermediate_cells(table).items():
        after = after.replace(token, cells)
    text = head.rstrip() + "\n\n## 2. The table\n\n" + (PARTS / "table_notes.md").read_text().rstrip() + "\n" + table_markdown(table) + "\n" + after.rstrip() + "\n"
    left = sorted(set(part for part in text.split() if part.startswith("@@")))
    if left:
        print("PLACEHOLDERS LEFT:", left)
    report_path.write_text(text)

    rows_full = [dict(section=r["section"], **row_out(r)) for r in table["rows"]]
    out = {
        "report_path": str(report_path),
        "designs_measured": table["designs"],
        "networks_measured": table.get("networks_measured"),
        "table": rows_full,
        "rules": rules_cells,
        "rules_measured": rules_measured,
        "claims_not_reproduced": claims,
        "verdict": verdict,
        "free_zone_pooled_over_eight_eyes": table.get("free_zone_pooled_over_eight_eyes"),
    }
    (JUDGE / "report.json").write_text(json.dumps(out, indent=1, default=float) + "\n")

    # the short form for the workflow
    short_rows = []
    missing = []
    for start, name, *target in short:
        found = [r for r in table["rows"] if r["quantity"].startswith(start)]
        if len(found) != 1:
            missing.append((start, len(found)))
            continue
        row = row_out(found[0], name)
        if target:  # a target that says "as above" in the long table is written out in the short one
            row["target_or_real"] = target[0]
        short_rows.append(row)
    structured = {"report_path": str(report_path), "table": short_rows, "rules": rules_cells, "claims_not_reproduced": claims,
                  "verdict": verdict + f" The table of this answer holds {len(short_rows)} of the {len(table['rows'])} rows; all rows are in report.md and report.json."}
    (WORK / "structured_output.json").write_text(json.dumps(structured, indent=1, ensure_ascii=False) + "\n")
    words = len(text.split())
    print(f"report.md: {len(text):,} characters, {words:,} words, {len(table['rows'])} rows, designs {table['designs']}")
    print(f"structured answer: {len(short_rows)} rows, {len(json.dumps(structured, ensure_ascii=False)):,} characters")
    for start, count in missing:
        print(f"  SHORT ROW NOT FOUND ONCE ({count}): {start!r}")


if __name__ == "__main__":
    main()
