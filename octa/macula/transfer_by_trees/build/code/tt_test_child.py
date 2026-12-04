"""A stand-in for tt_run_one.py in the tests of the queue and of the tables: no PyTorch, no picture.

    PY -I -B tt_test_child.py train --test TEST --seed N --root ROOT

Writes, after a short sleep, a record with the fields the table maker reads and scores that are KNOWN: in the plan block
of the test root, "planted_scores" gives for every test and root the three per-seed scores of reading 1 and of
reading 2. With TBT_CHILD_FAIL=<job id> in the environment the job of that id fails once (exit 1, no record).
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tt_plan

ap = argparse.ArgumentParser()
ap.add_argument("kind")
ap.add_argument("--test")
ap.add_argument("--seed", type=int)
ap.add_argument("--root")
ap.add_argument("--tag")
args = ap.parse_args()
assert not tt_plan.STRICT, "the stand-in never runs in the real folder"
plan, sha = tt_plan.load()
job = {"root": args.root, "test": args.test, "seed": args.seed, "tag": tt_plan.tag_of(plan, args.root, args.test)}
name = tt_plan.record_name(job)
marker = tt_plan.ROOT / "failed_once"
if os.environ.get("TBT_CHILD_FAIL") == name.removeprefix("tbt__") and not marker.exists():
    marker.write_text("x")
    sys.exit(1)
time.sleep(0.3)
key = plan["primary"][args.test]
s1, s2 = (plan["planted_scores"][args.test][args.root][r][plan["seeds"].index(args.seed)] for r in ("reading_1", "reading_2"))


def summary(v: float) -> dict:
    return {key: {"mean": v, "sd": 0.0}, "pred_fraction": {"mean": 0.1, "sd": 0.0}, "label_fraction": {"mean": 0.1, "sd": 0.0}}


record = {"name": name, "stage": "simulated_dev", "test_set": args.test, "root": args.root, "seed": args.seed, "primary": key, "threshold": 0.5, "threshold_at_end_of_grid": False,
          "summary": summary(s1), "reading_2": {"threshold": 0.4, "threshold_at_end_of_grid": False, "summary": summary(s2)}, "sim_label_fraction": 0.1,
          "output_check": {"ceiling": False, "highest_output": 1.0, "pictures_with_nothing_marked": 0}, "train_time_s": 0.3, "addendum_sha256": sha,
          "code_sha256": {"stand-in": "tt_test_child.py"}, "written_at": time.time()}
tt_plan.RUNS.mkdir(parents=True, exist_ok=True)
tmp = tt_plan.RUNS / f"{name}.tmp"
tmp.write_text(json.dumps(record))
tmp.replace(tt_plan.RUNS / f"{name}.json")
