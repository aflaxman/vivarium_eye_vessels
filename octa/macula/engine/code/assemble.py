"""Put engine_answer.md together from parts/ and tables/ (every table of numbers is a generated file).

    py.sh code/assemble.py FILL.json    FILL.json: {"PLACE": "text", ...} for the places left in the parts
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
fill = json.loads(Path(sys.argv[1]).read_text())
for name in ("table_2_1", "table_2_2", "table_2_2_costs", "octa_lines", "octa_layout", "octa_network"):
    fill[name.upper()] = (HERE / "tables" / f"{name}.md").read_text().rstrip()
text = "\n\n".join((HERE / "parts" / f).read_text().rstrip() for f in ("00_short.md", "01_what_sets.md", "02_variants.md", "03_fundus_cost.md", "04_octa_gain.md", "05_what_it_takes.md", "06_limits.md", "07_files.md"))
for place, value in sorted(fill.items(), key=lambda kv: -len(kv[0])):
    text = text.replace(place, value)
left = sorted(set(re.findall(r"\b[A-Z][A-Z0-9_]{6,}\b", text)) - {"ENGINE", "STUDY"})
(HERE / "engine_answer.md").write_text(text + "\n")
print("written", HERE / "engine_answer.md", len(text.splitlines()), "lines; words in capitals left (check that none is a place):", left)
