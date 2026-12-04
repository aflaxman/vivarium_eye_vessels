"""The tables of the stage's answer, as results.json has them (summary_tables), in the shape the answer needs. Numbers only."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
doc = json.loads((root / "results.json").read_text())
tables = []
for t in doc["summary_tables"]:
    rows = [{"init": r["init"], "k": r["k"], "mean": r["mean"], "sd_between_draws": r["sd_between_draws"], "minus_scratch_mean": r["minus_scratch_mean"],
             "minus_scratch_per_draw": r["minus_scratch_per_draw"]} for r in t["rows"]]
    tables.append({"test": t["test"], "score": t["score"], "rows": rows, "zero_shot_on_validation": t["zero_shot_on_validation_text"]})
if len(sys.argv) > 1 and sys.argv[1] == "compact":
    for t in tables:
        print(json.dumps({k: v for k, v in t.items() if k != "rows"}))
        for r in t["rows"]:
            print("  " + json.dumps(r))
else:
    print(json.dumps(tables))
