"""Judge B: the round 2 table (collect.py, unchanged) with a column for the refined combined prototype, read
beside the first version as judge A measured it (anatomy_a/work/table.json). Prints one short line per row.

    python bb_table.py [first_row last_row]
"""
import json
import sys
from pathlib import Path

J = Path(__file__).resolve().parent.parent
A = J.parent / "anatomy_a"
t = json.loads((J / "work" / "table.json").read_text())
v1 = {r["quantity"]: r["cells"].get("combined") for r in json.loads((A / "work" / "table.json").read_text())["rows"]}
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(t["rows"]))
for n, r in enumerate(t["rows"]):
    if not lo <= n < hi:
        continue
    q = r["quantity"]
    print(f"[{n}] {q[:110]}\n     now: {r['cells'].get('combined')}\n     v1 : {v1.get(q)}\n     spr: {r['cells'].get('sprouts')}")
