"""The plan of the experiment IS a block of the addendum (as in the few-label test). This module reads it; no PyTorch.

addendum.md holds, between the marker lines PLAN-JSON-BEGIN and PLAN-JSON-END, one JSON object: the tests in the order
of the queue, the three kinds of trees, the set of each test, the fingerprint of each of the twelve sets (the
harness's `simset.fingerprint`: every picture and label file a training reads), the training seeds, every number of a
training, the identifiers of the scored images and of the images that give the second threshold, the floors and the
pairs of the reading rule. The queue, the function that runs a training and the table maker take these things from
that block and from nowhere else, so the SHA-256 of the addendum, which every record carries, fixes them.

    load()            -> (plan, sha256 of the addendum); FileNotFoundError without an addendum
    code_hashes()     -> the SHA-256 of every file that decides a number of a run: this stage's, the few-label test's
                         guards and readings, the harness's
    jobs(plan)        -> every training in the order of the queue: seed 0 of every set first (test by test, U, S, B*),
                         then seed 1, then seed 2
    record_name(job)  -> the name of the job's record

TBT_ROOT in the environment moves addendum, runs, weights, logs and tables to another folder: only the planted tests
set it (folders under tests_out/), with a plan of their own; a root that is not the real one is never strict.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402

REAL_ROOT = tp.HOME
ROOT = Path(os.environ.get("TBT_ROOT", str(REAL_ROOT))).resolve()
STRICT = ROOT == REAL_ROOT.resolve()
ADDENDUM = ROOT / "addendum.md"
RUNS = ROOT / "runs"
WEIGHTS = ROOT / "weights"
LOGS = ROOT / "logs"
TABLES_MD, TABLES_JSON = ROOT / "tables.md", ROOT / "tables.json"
QUEUE_LOCK = LOGS / "queue.lock"
TORCH_LOCK = REAL_ROOT / "logs" / "pytorch.lock"  # one for every root: no two processes of this stage have PyTorch loaded together
TESTS_OUT = REAL_ROOT / "tests_out"
HARNESS = tp.EVAL / "code"
FEW_DEV_CODE = tp.FEW_DEV / "code"

HARNESS_FILES = ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py", "simset.py")
FEW_DEV_FILES = ("fd_guards.py", "fd_core.py", "fd_machine.py", "fd_paths.py", "fd_plan.py")
OWN_FILES = ("tt_core.py", "tt_plan.py", "tt_paths.py", "tt_run_one.py", "tt_rule.py")
BEGIN, END = "<!-- PLAN-JSON-BEGIN -->", "<!-- PLAN-JSON-END -->"
NET = "unet"
REQUIRED = ("tests", "roots", "set_of_test", "policy", "seeds", "net", "steps", "batch", "lr", "threads", "window_px", "primary", "scored_ids", "threshold_ids",
            "extra_thresholds", "fingerprints", "floors", "pairs", "sets_dir")


def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hashes() -> dict[str, dict[str, str]]:
    return {"transfer_by_trees": {f: sha256_of(HERE / f) for f in OWN_FILES}, "few_dev": {f: sha256_of(FEW_DEV_CODE / f) for f in FEW_DEV_FILES},
            "harness": {f: sha256_of(HARNESS / f) for f in HARNESS_FILES}}


def parse(text: str) -> dict:
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError(f"the addendum must hold exactly one plan block between the lines {BEGIN} and {END}")
    block = text.split(BEGIN, 1)[1].split(END, 1)[0].strip()
    if block.startswith("```"):
        block = block.split("\n", 1)[1].rsplit("```", 1)[0]
    plan = json.loads(block)
    missing = [k for k in REQUIRED if k not in plan]
    if missing:
        raise ValueError(f"the plan block of the addendum lacks {missing}")
    if plan["roots"][0] != "U":
        raise ValueError("the first kind of trees must be U: every difference is taken against it")
    for a, b in plan["pairs"]:
        if b != "U" or a not in plan["roots"] or a == "U":
            raise ValueError(f"a pair of the plan is not 'a changed kind of trees minus U': {a}, {b}")
    return plan


def load(path: Path | None = None) -> tuple[dict, str]:
    path = Path(path) if path is not None else ADDENDUM
    if not path.exists():
        raise FileNotFoundError(f"no addendum at {path}: the rules of this experiment are fixed in writing before the first training, and nothing is run or tabled without them")
    return parse(path.read_text()), sha256_of(path)


def set_folder(plan: dict, root: str, test: str) -> Path:
    return (ROOT / plan["sets_dir"] / root / plan["set_of_test"][test]).resolve()


def tag_of(plan: dict, root: str, test: str) -> str:
    return tp.tag(root, plan["set_of_test"][test])


def record_name(job: dict) -> str:
    return f"tbt__{job['tag']}__{job['test']}__{NET}__s{job['seed']}"


def jobs(plan: dict) -> list[dict]:
    out = []
    for seed in plan["seeds"]:
        for test in plan["tests"]:
            for root in plan["roots"]:
                job = {"root": root, "test": test, "seed": int(seed), "tag": tag_of(plan, root, test)}
                job["name"] = record_name(job)
                job["id"] = job["name"].removeprefix("tbt__")
                out.append(job)
    names = [j["name"] for j in out]
    if len(names) != len(set(names)):
        raise ValueError("a job stands twice in the plan")
    return out
