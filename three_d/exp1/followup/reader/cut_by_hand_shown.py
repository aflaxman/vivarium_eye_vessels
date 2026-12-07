"""Finding 1, shown without a queue: the harness's own function that decides the cuts,
asked in an empty folder of runs of the reader's (nothing is started, nothing is written
by the function: write=False). First with no budget file and a cut asked by hand; then
with a budget file that appears after that first asking."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
runs = HERE / "cut_shown"
os.environ["EXP3D_RUNS"] = str(runs)
sys.path.insert(0, str(HERE.parents[1] / "harness"))
import run_queue  # noqa: E402

run_queue.BUDGET = runs / "budget_of_the_reader.txt"
found = {"script": "followup/reader/cut_by_hand_shown.py", "runs_folder": str(runs)}
run_queue.BUDGET.unlink(missing_ok=True)
found["no budget file, nothing asked: cuts in force"] = run_queue.decided_cut(0, write=False)
found["no budget file, --cut 3 asked by hand: cuts in force"] = run_queue.decided_cut(3, write=False)
run_queue.BUDGET.write_text("0.01\n")
found["a budget of 0.01 hours that appears afterwards, nothing asked: cuts in force"] = (
    run_queue.decided_cut(0, write=False)
)
run_queue.BUDGET.unlink()
(HERE / "cut_by_hand_shown.json").write_text(json.dumps(found, indent=1))
print(json.dumps(found, indent=1))
