"""Where the experiment with A WIDER NETWORK (E35) keeps its things. This module loads no PyTorch.

A copy of eval/draws/build/code/fd_paths.py (the fourth few-label experiment's copy of the first test's module),
changed for another folder and for what this experiment makes itself (the changes are listed in ../log.md and in
logs/diff_fd_paths.txt). The folders of the four few-label experiments (eval/few_dev/, eval/few_rate/, eval/few_equal/,
eval/draws/) and of the tree experiment (macula/transfer_by_trees/) are READ (addenda, code, saved networks and their
records, validation-part records) and never written. eval/runs and eval/results* are never opened.

    eval/larger/build/
      addendum.md        the rules, fixed in writing before the first training; its SHA-256 is in every record
      code/              this folder: fd_*.py are changed copies of the fourth experiment's modules (fd_guards.py and
                         fd_machine.py unchanged from the first test), lg_*.py are this experiment's; they import the
                         harness in eval/code and change no file of it
      sets/              the second draw of the random curves (simulated material)
      untrained/         untrained networks handed in as files (the second initialisation of training from scratch)
      weights/           the networks that THIS experiment pre-trains, on simulated pictures alone
      runs/              one JSON record per training or reading (never eval/runs, eval/runs_dev or an earlier folder)
      logs/              queue.log, queue_jobs.jsonl, one log per job, the two lock files, the diffs of the copies
      results.md, results.json   the tables, written by lg_tables.py from runs/
      log.md             the running log
      tests_out/         what the planted tests write (nothing of a result)

LARGER_ROOT in the environment moves runs/, weights/, logs/, addendum.md and the tables to another folder. Only the
planted tests set it, to folders under tests_out/; the lock that every process of this stage holds while it has PyTorch
loaded stays in the real logs/ whatever the root is, so that a test and a training can never run side by side.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent  # eval/larger/build/code
REAL_ROOT = HERE.parent  # eval/larger/build
EVAL = REAL_ROOT.parent.parent  # eval
HARNESS = EVAL / "code"  # the harness; nothing in it is changed by this stage
OCTA = EVAL.parent
ROOT = Path(os.environ.get("LARGER_ROOT", str(REAL_ROOT))).resolve()
STRICT = ROOT == REAL_ROOT.resolve()  # the real experiment: every rule of the addendum is enforced; a test root is never strict

RUNS = ROOT / "runs"
WEIGHTS = ROOT / "weights"  # networks pre-trained by this experiment on simulated pictures alone; never a network that saw a real label
LOGS = ROOT / "logs"
ADDENDUM = ROOT / "addendum.md"
RESULTS_MD = ROOT / "results.md"
RESULTS_JSON = ROOT / "results.json"
QUEUE_LOCK = LOGS / "queue.lock"  # the pid of the running queue: never two copies
TORCH_LOCK = REAL_ROOT / "logs" / "pytorch.lock"  # flock: held by every process of this stage while it has PyTorch loaded
REAL_RUNS = REAL_ROOT / "runs"
TESTS_OUT = REAL_ROOT / "tests_out"
SETS = REAL_ROOT / "sets"  # the second draw of the random curves
UNTRAINED = REAL_ROOT / "untrained"  # untrained networks as files; made before the addendum is fixed, named there by SHA-256

FIRST = EVAL / "few_dev"  # the first few-label test: read, never written
FIRST_CODE = FIRST / "code"
FIRST_ADDENDUM = FIRST / "addendum.md"
SECOND_ADDENDUM = EVAL / "few_rate" / "build" / "addendum.md"
THIRD = EVAL / "few_equal" / "build"  # the third experiment: its addendum, and the validation-part records of the cells that are made again
THIRD_RUNS = THIRD / "runs"
THIRD_ADDENDUM = THIRD / "addendum.md"
FOURTH = EVAL / "draws" / "build"  # the fourth experiment (two draws of one set): its addendum, its code (the model of this copy), its validation-part records
FOURTH_RUNS = FOURTH / "runs"
FOURTH_ADDENDUM = FOURTH / "addendum.md"
FOURTH_CODE = FOURTH / "code"
TREES = OCTA / "macula" / "transfer_by_trees"  # the tree experiment and its check: the sets, the saved networks and their records are read, never written
DEV_RUNS = EVAL / "runs_dev"  # the harness's DEVELOPMENT records (no test image); the two records of the saved curve networks are read. NEVER eval/runs.

# the four simulated sets (design, section 4.4); the plan block of the addendum repeats them with their fingerprints
SET_FOLDERS = {
    "U": TREES / "build" / "sets" / "U" / "g1lumen_units_inner",
    "N": TREES / "verify" / "work" / "null2" / "sets" / "U" / "g1lumen_units_inner",
    "C1": EVAL / "simsets" / "null_curves",
    "C2": SETS / "null_curves_b",
}

PY = EVAL / "venv" / "bin" / "python"
THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}  # one thread, as every record of the harness

for _p in (str(HARNESS), str(HERE)):  # python -I leaves the script folder out; this folder first, then the harness
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)
