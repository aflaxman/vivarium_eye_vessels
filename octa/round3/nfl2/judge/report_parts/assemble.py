"""Put the report together: the parts in their order, every line "@@include PATH@@" replaced by the file PATH (relative to the
judge's folder), every word of FILL replaced by its text (work/fill.json). A place holder that is left stops the run.
    python assemble.py        ->  ../report.md"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
J = HERE.parent
PARTS = ["00_short.md", "01_how.md", "02_faults.md", "03_ways.md", "04_rules.md", "05_other_beds.md", "06_rows.md", "07_head.md", "text_code.md",
         "09_pictures.md", "10_flow.md", "11_break.md", "12_new_faults.md", "13_claims.md", "14_spec.md", "15_verdict.md", "16_files.md"]
fill = json.loads((J / "work" / "fill.json").read_text()) if (J / "work" / "fill.json").exists() else {}
out = []
for name in PARTS:
    text = (HERE / name).read_text()
    for line in text.splitlines():
        m = re.fullmatch(r"@@include (\S+)@@", line.strip())
        if m:
            body = (J / m.group(1)).read_text().rstrip("\n")
            if m.group(1) in ("work/bed_three.md", "work/rows_three.md"):
                rows, head = [], False
                for row in body.splitlines():
                    if row.startswith("##"):
                        rows += ["", "**" + row.lstrip("# ").strip() + "**", ""]; head = False
                    elif " | " in row:
                        cells = [c.strip() for c in row.split(" | ")]
                        if not head:
                            names = ["row", "round 1's bed", "first rebuild", "mended"][: len(cells)]
                            rows += ["| " + " | ".join(names) + " |", "|" + "---|" * len(names)]; head = True
                        rows.append("| " + " | ".join(cells) + " |")
                    elif row.strip():
                        rows.append(row)
                body = "\n".join(rows)
            body = "\n".join(("**" + row[4:].strip() + "**") if row.startswith("### ") else row for row in body.splitlines())
            out.append(body)
        else:
            out.append(line)
    out.append("")
report = "\n".join(out)
for key, value in fill.items():
    report = report.replace(key, str(value))
left = sorted(set(re.findall(r"\b[A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+\b", report)) - {"NOTE_FROM_THE_COORDINATOR", "PARAMS", "STREAMS"})
left = [w for w in left if w in report and not w.startswith("PYTHON")]
if "@@include" in report or left:
    print("left over:", left, "@@include" in report)
    if "--force" not in sys.argv:
        sys.exit(1)
(J / "report.md").write_text(report)
print("wrote", J / "report.md", len(report.splitlines()), "lines", len(report), "characters")
