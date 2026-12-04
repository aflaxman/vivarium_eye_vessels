"""The plan of the experiment IS a block of the addendum. This module reads it; it loads no PyTorch.

addendum.md holds, between the two marker lines PLAN-JSON-BEGIN and PLAN-JSON-END, one JSON object: the tests in the
order of the queue, the starts of each test, k in the order of the queue, the draws, every number of a training, the
identifiers of every draw and of every scored image, the SHA-256 of every saved network a run starts from, and the
numbers of the reading rule. The queue, the function that runs a cell and the table maker take these things from
that block and from nowhere else, so the SHA-256 of the addendum, which every record carries, fixes them.

    load()            -> (plan, sha256 of the addendum); FileNotFoundError without an addendum
    code_hashes()     -> the SHA-256 of every file that decides a number of a run (this stage's and the harness's): it
                         goes into every record, and the queue starts only on the code that the planted tests ran on
    jobs(plan)        -> every job in the order of the queue: per test the zero-shot readings, then k by k, draw by
                         draw, the starts of one draw together (a cut never leaves a draw with half its starts)
    record_name(job)  -> the name of the job's record
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fd_paths

HARNESS_FILES = ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py")
OWN_FILES = ("fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py")
BEGIN, END = "<!-- PLAN-JSON-BEGIN -->", "<!-- PLAN-JSON-END -->"
SCRATCH = "scratch"
NET = "unet"
REQUIRED = ("tests", "inits", "ks", "draws", "net", "steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "pretraining_seed",
            "primary", "scored_ids", "draw_ids", "weights_sha256", "zero_shot_threshold", "floors", "pair_floors", "well_above")


def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hashes() -> dict[str, dict[str, str]]:
    return {"few_dev": {f: sha256_of(fd_paths.HERE / f) for f in OWN_FILES}, "harness": {f: sha256_of(fd_paths.HARNESS / f) for f in HARNESS_FILES}}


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
    for test in plan["tests"]:
        if plan["inits"][test][0] != SCRATCH:
            raise ValueError(f"the first start of {test} must be {SCRATCH!r}: every difference is taken against it")
        if len(set(plan["inits"][test])) != len(plan["inits"][test]):
            raise ValueError(f"a start of {test} stands twice in the plan")
    return plan


def load(path: Path | None = None) -> tuple[dict, str]:
    path = Path(path) if path is not None else fd_paths.ADDENDUM
    if not path.exists():
        raise FileNotFoundError(f"no addendum at {path}: the rules of this experiment are fixed in writing before the first training, "
                                "and nothing is run or tabled without them")
    return parse(path.read_text()), sha256_of(path)


def record_name(job: dict) -> str:
    if job["kind"] == "zero":
        return f"fewdev__zero__{job['test']}__{NET}__{job['init']}"
    return f"fewdev__{job['test']}__{NET}__k{job['k']}__d{job['draw']}__{job['init']}"


def jobs(plan: dict) -> list[dict]:
    out = []
    for test in plan["tests"]:
        for init in plan["inits"][test]:
            if init != SCRATCH:
                out.append({"kind": "zero", "test": test, "init": init})
        for k in plan["ks"][test]:
            for draw in plan["draws"]:
                for init in plan["inits"][test]:
                    out.append({"kind": "few", "test": test, "k": k, "draw": draw, "init": init})
    for job in out:
        job["name"] = record_name(job)
        job["id"] = job["name"].removeprefix("fewdev__")
    names = [j["name"] for j in out]
    if len(names) != len(set(names)):
        raise ValueError("a job stands twice in the plan")
    return out


def pairs_of(plan: dict, test: str) -> list[tuple[str, str]]:
    """Every pair (a, b) of two pre-trained starts of a test, a minus b: the later of the plan's order minus the earlier."""
    pre = [i for i in plan["inits"][test] if i != SCRATCH]
    return [(pre[j], pre[i]) for i in range(len(pre)) for j in range(i + 1, len(pre))]


def floor_of(plan: dict, test: str, a: str, b: str) -> float:
    """Below this size a mean paired difference between the starts a and b on this test is read as nothing."""
    for key in (f"{test}|{a}|{b}", f"{test}|{b}|{a}"):
        if key in plan["pair_floors"]:
            return float(plan["pair_floors"][key])
    return float(plan["floors"][test])
