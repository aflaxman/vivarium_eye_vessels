"""Does the harness's own development table hold every pilot record? Writes logs/results_dev_state__<label>.json.

    python -I check_tables.py LABEL

Read only: eval/runs_dev/ and eval/results_dev.json as they are at this moment. LABEL says when the look was
taken ("after_queue": after the last job of the queue, before report_dev.py was run by hand; "final").
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
label = sys.argv[1]
records = {}
for p in sorted((OCTA / "eval" / "runs_dev").glob("dev__sim__pilot_*.json")):
    r = json.loads(p.read_text())
    records.setdefault((r["sim_tag"], r["test_set"]), []).append(r["seed"])
state = {"label": label, "looked": time.strftime("%Y-%m-%d %H:%M:%S"), "records": sum(len(v) for v in records.values()), "missing_rows": [], "rows_with_other_seeds": [], "readable": True}
path = OCTA / "eval" / "results_dev.json"
state["table_written"] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(path.stat().st_mtime))
try:
    doc = json.loads(path.read_text())
except ValueError as exc:
    state["readable"] = False
    state["error"] = str(exc)
    doc = {"main": {}, "octa500": {}}
rows = {}
for group in ("main", "octa500"):
    for test, block in doc[group].items():
        for r in block["rows"]:
            if r.get("tag", "") and str(r["tag"]).startswith("pilot_"):
                rows[(r["tag"], test)] = sorted(r["seeds"])
for key, seeds in sorted(records.items()):
    if key not in rows:
        state["missing_rows"].append(list(key))
    elif rows[key] != sorted(seeds):
        state["rows_with_other_seeds"].append([*key, rows[key], sorted(seeds)])
state["rows_in_table"] = len(rows)
state["complete"] = state["readable"] and not state["missing_rows"] and not state["rows_with_other_seeds"]
out = OCTA / "pilot" / "runs_work" / "logs" / f"results_dev_state__{label}.json"
out.write_text(json.dumps(state, indent=1))
print(json.dumps(state, indent=1))
