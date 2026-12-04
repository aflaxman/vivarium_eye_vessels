"""A stand-in for fd_run_one.py in the tests of the queue: it trains nothing and loads no PyTorch. It writes when it
ran into <root>/logs/child_times.jsonl, sleeps, and writes a record with the SHA-256 of the root's addendum. With
FD_TEST_CHILD_FAIL=<init> in the environment a job of that start fails without a record."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("kind")
ap.add_argument("--test")
ap.add_argument("--k", type=int)
ap.add_argument("--draw", type=int)
ap.add_argument("--init")
args = ap.parse_args()
assert not fd_paths.STRICT, "the stand-in child never runs in the folder of the experiment"
plan, sha = fd_plan.load()
job = {"kind": args.kind, "test": args.test, "k": args.k, "draw": args.draw, "init": args.init}
name = fd_plan.record_name(job)
t0 = time.time()
time.sleep(float(os.environ.get("FD_TEST_CHILD_SLEEP", "1.2")))
if os.environ.get("FD_TEST_CHILD_FAIL") in (args.init, "all"):
    sys.exit(1)
with open(fd_paths.LOGS / "child_times.jsonl", "a") as f:
    f.write(json.dumps({"name": name, "start": t0, "end": time.time(), "nice": os.nice(0), "threads": os.environ.get("OMP_NUM_THREADS")}) + "\n")
fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
(fd_paths.RUNS / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": sha, "stand_in": True}))
