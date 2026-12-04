"""Where the development form of the few-label test keeps its things. This module loads no PyTorch.

    eval/few_dev/
      addendum.md        the rules, fixed in writing before the first training; its SHA-256 is in every record
      code/              this folder (modules fd_*.py: they import the harness in eval/code and change no file of it)
      runs/              one JSON record per training and per zero-shot reading (never eval/runs or eval/runs_dev)
      logs/              queue.log, queue_jobs.jsonl, one log per job, the two lock files, the blind timings
      results.md, results.json   the tables, written by fd_tables.py from runs/
      log.md             the running log of the stage
      tests_out/         what the planted tests write (synthetic pictures and tiny runs; nothing of a result)

FEW_DEV_ROOT in the environment moves runs/, logs/, addendum.md and the tables to another folder. Only the planted
tests set it, to folders under tests_out/; the lock that every process of this stage holds while it has PyTorch
loaded stays in the real logs/ whatever the root is, so that a test and a training can never run side by side.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent  # eval/few_dev/code
REAL_ROOT = HERE.parent  # eval/few_dev
EVAL = REAL_ROOT.parent.parent  # eval  (CHANGED by the checker of few_rate: this copy lies in eval/few_rate/verify/code, one level deeper than eval/few_dev/code; the first test has `REAL_ROOT.parent`)
HARNESS = EVAL / "code"  # the harness; nothing in it is changed by this stage
OCTA = EVAL.parent
ROOT = Path(os.environ.get("FEW_DEV_ROOT", str(REAL_ROOT))).resolve()
STRICT = ROOT == REAL_ROOT.resolve()  # the real experiment: every rule of the addendum is enforced; a test root is never strict

RUNS = ROOT / "runs"
LOGS = ROOT / "logs"
ADDENDUM = ROOT / "addendum.md"
RESULTS_MD = ROOT / "results.md"
RESULTS_JSON = ROOT / "results.json"
QUEUE_LOCK = LOGS / "queue.lock"  # the pid of the running queue: never two copies
TORCH_LOCK = REAL_ROOT / "logs" / "pytorch.lock"  # flock: held by every process of this stage while it has PyTorch loaded
REAL_RUNS = REAL_ROOT / "runs"
TESTS_OUT = REAL_ROOT / "tests_out"
RESTRICTED_FEW_DEV = OCTA / "restricted" / "few_dev"  # the only place for anything that shows a ROSE picture or label (nothing is written there so far)

PY = EVAL / "venv" / "bin" / "python"
THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}  # one thread, as every record of the harness

for _p in (str(HARNESS), str(HERE)):  # python -I leaves the script folder out; this folder first, then the harness
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
