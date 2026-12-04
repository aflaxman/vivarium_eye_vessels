"""Put the findings together from their sections (work/sf_*.md, in the order of ORDER) and fill the places marked
«NAME» from work/sf_fill.json. Refuses to write while a mark is left.   python sj_assemble.py"""
import json, re, sys
from pathlib import Path

J = Path(__file__).resolve().parents[1]
ORDER = ["sf_00_short", "sf_01_method", "sf_02a_fault", "sf_02b_fault_notes", "sf_03_rules", "sf_04_costs", "sf_05_holes", "sf_06_order", "sf_07_text", "sf_08_break", "sf_09_claims", "sf_10_faults", "sf_11_port",
         "sf_12_notchecked", "sf_13_files"]
fill = json.loads((J / "work" / "sf_fill.json").read_text())
text = "\n\n".join((J / "work" / f"{name}.md").read_text().rstrip() for name in ORDER) + "\n"
for key, value in fill.items():
    text = text.replace(f"«{key}»", value)
left = sorted(set(re.findall(r"«[^»]*»", text)))
if left:
    print("marks left:", left)
    sys.exit(1)
(J / "findings.md").write_text(text)
print("written", J / "findings.md", len(text), "characters,", text.count("\n"), "lines")
