"""Where the experiment on TWO DRAWS OF ONE SIMULATED SET keeps its things. This module loads no PyTorch.

A copy of eval/few_equal/build/code/fd_paths.py (the third few-label experiment's copy of the first test's module),
changed for another folder (the changes are listed in ../log.md and in logs/diff_fd_paths.txt). The folders of the
three few-label experiments (eval/few_dev/, eval/few_rate/, eval/few_equal/) and of the tree experiment
(macula/transfer_by_trees/) are READ (addenda, code, saved networks and their records) and never written.

    eval/draws/build/
      addendum.md        the rules, fixed in writing before the first training; its SHA-256 is in every record
      code/              this folder: fd_*.py are copies of the third experiment's modules (fd_guards.py, fd_machine.py
                         and fd_tables.py unchanged from the first test), dr_*.py are new; they import the harness in
                         eval/code and change no file of it
      runs/              one JSON record per training or reading (never eval/runs, eval/runs_dev or an earlier folder)
      logs/              queue.log, queue_jobs.jsonl, one log per job, the two lock files, the diffs of the copies
      results.md, results.json   the tables, written by dr_tables.py from runs/
      log.md, answer.md  the running log and the answer
      tests_out/         what the planted tests write (nothing of a result)

DRAWS_ROOT in the environment moves runs/, logs/, addendum.md and the tables to another folder. Only the planted
tests set it, to folders under tests_out/; the lock that every process of this stage holds while it has PyTorch
loaded stays in the real logs/ whatever the root is, so that a test and a training can never run side by side.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent  # eval/draws/build/code
REAL_ROOT = HERE.parent  # eval/draws/build
EVAL = REAL_ROOT.parent.parent  # eval
HARNESS = EVAL / "code"  # the harness; nothing in it is changed by this stage
OCTA = EVAL.parent
ROOT = Path(os.environ.get("DRAWS_ROOT", str(REAL_ROOT))).resolve()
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

FIRST = EVAL / "few_dev"  # the first few-label test: read, never written
FIRST_RUNS = FIRST / "runs"
FIRST_ADDENDUM = FIRST / "addendum.md"
FIRST_CODE = FIRST / "code"
SECOND = EVAL / "few_rate" / "build"  # the second experiment: read, never written
SECOND_ADDENDUM = SECOND / "addendum.md"
THIRD = EVAL / "few_equal" / "build"  # the third experiment: its addendum and code are read; of its records ONE (the planted cell), for the planted test alone
THIRD_RUNS = THIRD / "runs"
THIRD_ADDENDUM = THIRD / "addendum.md"
THIRD_CODE = THIRD / "code"
TREES = OCTA / "macula" / "transfer_by_trees"  # the tree experiment and its check: the sets, the saved networks and their records are read, never written

PY = EVAL / "venv" / "bin" / "python"
THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}  # one thread, as every record of the harness

for _p in (str(HARNESS), str(HERE)):  # python -I leaves the script folder out; this folder first, then the harness
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
