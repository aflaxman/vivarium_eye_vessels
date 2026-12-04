"""The plan of the experiment IS a block of the addendum. This module reads it; it loads no PyTorch.

A copy of eval/few_rate/build/code/fd_plan.py, changed for the third experiment (the changes are listed in ../log.md
and logs/diff_fd_plan.txt): the variants are the two RATES (`fast`: every arm at 0.002; `slow`: every arm at 0.0003);
a start is a NAMED saved network (`starts`: its tag, the seed of its pre-training, which training of its set it is,
its SHA-256 and the threshold of its own record), so that two trainings of one simulated set are two starts; a block
of the queue may be a block of readings without training (`kind: zero`); the plan carries the budget of the queue.

addendum.md holds, between the two marker lines PLAN-JSON-BEGIN and PLAN-JSON-END, one JSON object. The queue, the
function that runs a cell and the table maker take the jobs, their order and every number from that block and from
nowhere else, so the SHA-256 of the addendum, which every record carries, fixes them.

    load()            -> (plan, sha256 of the addendum); FileNotFoundError without an addendum
    code_hashes()     -> the SHA-256 of every file that decides a number of a run (this stage's and the harness's)
    jobs(plan)        -> every job in the order of the queue: the planted cells, then block by block; a block of
                         trainings goes draw by draw, the cells of one draw together; a block of readings is ONE job
    record_name(job)  -> the name of the record of a training
    zero_name(test, init) -> the name of the record of a reading before any label
    numbers(plan, variant, k, init) -> (steps, learning rate) of a cell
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
PREFIX = "fewequal__"
VARIANTS = ("fast", "slow")  # the only names a plan may use; what each is, is fixed by the plan block and checked against the harness in fd_core
REQUIRED = ("tests", "inits", "starts", "sets", "draws", "net", "steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "pretraining_seed",
            "primary", "scored_ids", "draw_ids", "floors", "pair_floors", "well_above", "variants", "blocks", "planted", "first_addendum_sha256",
            "second_addendum_sha256", "budget_minutes", "planned_seconds")


def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hashes() -> dict[str, dict[str, str]]:
    return {"few_equal": {f: sha256_of(fd_paths.HERE / f) for f in OWN_FILES}, "harness": {f: sha256_of(fd_paths.HARNESS / f) for f in HARNESS_FILES}}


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
        if set(plan["inits"][test]) - {SCRATCH} != set(plan["starts"][test]):
            raise ValueError(f"the starts of {test} and its saved networks are not the same names")
        for name, s in plan["starts"][test].items():
            if set(s) != {"tag", "seed", "training", "sha256", "zero_threshold", "set"} or s["training"] not in (1, 2):
                raise ValueError(f"the start {name!r} of {test} must give tag, seed, training (1 or 2), sha256, zero_threshold and set")
    for name, v in plan["variants"].items():
        if name not in VARIANTS:
            raise ValueError(f"{name!r} is no variant of this experiment ({VARIANTS})")
        if set(v) != {"what", "steps_factor", "lr_scratch", "lr_pretrained"} or v["steps_factor"] != 1:
            raise ValueError(f"the variant {name!r} must give what, steps_factor (1 in this experiment), lr_scratch and lr_pretrained")
    for block_ in plan["blocks"]:
        if block_["test"] not in plan["tests"]:
            raise ValueError(f"the block {block_.get('name')!r} names a test that the plan does not have")
        if block_.get("kind") == "zero":
            if not block_["inits"] or set(block_["inits"]) - set(plan["starts"][block_["test"]]):
                raise ValueError(f"the block {block_.get('name')!r} of readings names a start that its test does not have")
            continue
        if str(block_["k"]) not in plan["steps"]:
            raise ValueError(f"the block {block_.get('name')!r} names a k that the plan does not have")
        for variant, init in block_["cells"]:
            if variant not in plan["variants"] or init not in plan["inits"][block_["test"]]:
                raise ValueError(f"the block {block_.get('name')!r} has a cell [{variant}, {init}] of no variant or no start of its test")
    return plan


def load(path: Path | None = None) -> tuple[dict, str]:
    path = Path(path) if path is not None else fd_paths.ADDENDUM
    if not path.exists():
        raise FileNotFoundError(f"no addendum at {path}: the rules of this experiment are fixed in writing before the first training, "
                                "and nothing is run or tabled without them")
    return parse(path.read_text()), sha256_of(path)


def record_name(job: dict) -> str:
    return f"{PREFIX}{job['variant']}__{job['test']}__{NET}__k{job['k']}__d{job['draw']}__{job['init']}"


def zero_name(test: str, init: str) -> str:
    return f"{PREFIX}zero__{test}__{NET}__{init}"


def numbers(plan: dict, variant: str, k: int, init: str) -> tuple[int, float]:
    """(steps, learning rate) of a cell: the first test's steps for k; the variant's rate for its kind of start."""
    v = plan["variants"][variant]
    lr = v["lr_scratch"] if init == SCRATCH else v["lr_pretrained"]
    return int(plan["steps"][str(k)]) * int(v["steps_factor"]), float(lr)


def jobs(plan: dict) -> list[dict]:
    out = []
    for variant, test, k, draw, init in plan["planted"]:
        out.append({"kind": "few", "variant": variant, "test": test, "k": k, "draw": draw, "init": init, "block": "planted"})
    for block in plan["blocks"]:
        if block.get("kind") == "zero":
            out.append({"kind": "zero", "variant": "zero", "test": block["test"], "k": 0, "draw": None, "init": "+".join(block["inits"]), "inits": list(block["inits"]),
                        "block": block["name"]})
            continue
        for draw in plan["draws"]:
            for variant, init in block["cells"]:
                out.append({"kind": "few", "variant": variant, "test": block["test"], "k": block["k"], "draw": draw, "init": init, "block": block["name"]})
    seen: dict[str, dict] = {}
    for job in out:
        if job["kind"] == "zero":
            job["records"] = [zero_name(job["test"], i) for i in job["inits"]]
            job["id"] = f"zero__{job['test']}__{len(job['inits'])}_readings__{job['block'].split(':')[0].strip().replace(' ', '_')}"
            job["name"] = None
        else:
            job["name"] = record_name(job)
            job["records"] = [job["name"]]
            job["id"] = job["name"].removeprefix(PREFIX)
        if job["id"] not in seen:  # a planted cell that a block names again is one job: the first place in the order holds
            seen[job["id"]] = job
    return list(seen.values())


def cells(plan: dict) -> set[tuple[str, str, int, int, str]]:
    """Every training of the plan as (variant, test, k, draw, start)."""
    return {(j["variant"], j["test"], j["k"], j["draw"], j["init"]) for j in jobs(plan) if j["kind"] == "few"}


def zero_cells(plan: dict) -> set[tuple[str, str]]:
    """Every reading before any label of the plan as (test, start)."""
    return {(j["test"], i) for j in jobs(plan) if j["kind"] == "zero" for i in j["inits"]}


def floor_of(plan: dict, test: str, a: str, b: str) -> float:
    """Below this size a mean paired difference between the starts a and b on this test is read as nothing."""
    for key in (f"{test}|{a}|{b}", f"{test}|{b}|{a}"):
        if key in plan["pair_floors"]:
            return float(plan["pair_floors"][key])
    return float(plan["floors"][test])
