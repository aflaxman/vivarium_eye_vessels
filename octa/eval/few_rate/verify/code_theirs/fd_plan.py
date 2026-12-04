"""The plan of the experiment IS a block of the addendum. This module reads it; it loads no PyTorch.

A copy of eval/few_dev/code/fd_plan.py, changed for the second experiment: a cell has a VARIANT beside its test, k,
draw and start, and the jobs come from the plan's blocks (the changes are listed in ../log.md and logs/diff_fd_plan.txt).

addendum.md holds, between the two marker lines PLAN-JSON-BEGIN and PLAN-JSON-END, one JSON object: the variants with
their numbers, the blocks of the queue in their order (test, k, and per draw the cells as [variant, start]), the three
planted cells, every number of a training, the identifiers of every draw and of every scored image, the SHA-256 of
every saved network a run starts from, the SHA-256 of the first test's addendum, and the numbers of the reading rule.
The queue, the function that runs a cell and the table maker take these things from that block and from nowhere
else, so the SHA-256 of the addendum, which every record carries, fixes them.

    load()            -> (plan, sha256 of the addendum); FileNotFoundError without an addendum
    code_hashes()     -> the SHA-256 of every file that decides a number of a run (this stage's and the harness's): it
                         goes into every record, and the queue starts only on the code that the planted tests ran on
    jobs(plan)        -> every job in the order of the queue: the planted cells, then block by block, draw by draw,
                         the cells of one draw together (a cut never leaves a draw with half its cells)
    record_name(job)  -> the name of the job's record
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
PREFIX = "fewrate__"
VARIANTS = ("base", "rate", "long", "slow")  # the only names a plan may use; what each is, is fixed by the plan block and checked against the harness in fd_core
REQUIRED = ("tests", "inits", "draws", "net", "steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "pretraining_seed",
            "primary", "scored_ids", "draw_ids", "weights_sha256", "floors", "pair_floors", "well_above", "variants", "blocks", "planted", "first_addendum_sha256")


def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hashes() -> dict[str, dict[str, str]]:
    return {"few_rate": {f: sha256_of(fd_paths.HERE / f) for f in OWN_FILES}, "harness": {f: sha256_of(fd_paths.HARNESS / f) for f in HARNESS_FILES}}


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
    for name, v in plan["variants"].items():
        if name not in VARIANTS:
            raise ValueError(f"{name!r} is no variant of this experiment ({VARIANTS})")
        if set(v) != {"what", "steps_factor", "lr_scratch", "lr_pretrained"} or not isinstance(v["steps_factor"], int) or v["steps_factor"] < 1:
            raise ValueError(f"the variant {name!r} must give what, steps_factor (a whole number), lr_scratch and lr_pretrained (a rate, or null where it has no such run)")
    for block_ in plan["blocks"]:
        if block_["test"] not in plan["tests"] or str(block_["k"]) not in plan["steps"]:
            raise ValueError(f"the block {block_.get('name')!r} names a test or a k that the plan does not have")
        for variant, init in block_["cells"]:
            if variant not in plan["variants"] or init not in plan["inits"][block_["test"]]:
                raise ValueError(f"the block {block_.get('name')!r} has a cell [{variant}, {init}] of no variant or no start of its test")
            if plan["variants"][variant]["lr_scratch" if init == SCRATCH else "lr_pretrained"] is None:
                raise ValueError(f"the block {block_.get('name')!r} has a cell [{variant}, {init}] for which the variant gives no rate")
    return plan


def load(path: Path | None = None) -> tuple[dict, str]:
    path = Path(path) if path is not None else fd_paths.ADDENDUM
    if not path.exists():
        raise FileNotFoundError(f"no addendum at {path}: the rules of this experiment are fixed in writing before the first training, "
                                "and nothing is run or tabled without them")
    return parse(path.read_text()), sha256_of(path)


def record_name(job: dict) -> str:
    return f"{PREFIX}{job['variant']}__{job['test']}__{NET}__k{job['k']}__d{job['draw']}__{job['init']}"


def numbers(plan: dict, variant: str, k: int, init: str) -> tuple[int, float]:
    """(steps, learning rate) of a cell: the first test's steps for k times the variant's factor; the variant's rate for its kind of start."""
    v = plan["variants"][variant]
    lr = v["lr_scratch"] if init == SCRATCH else v["lr_pretrained"]
    if lr is None:
        raise ValueError(f"the variant {variant!r} has no run {'from scratch' if init == SCRATCH else 'from a saved network'}")
    return int(plan["steps"][str(k)]) * int(v["steps_factor"]), float(lr)


def jobs(plan: dict) -> list[dict]:
    out = []
    for variant, test, k, draw, init in plan["planted"]:
        out.append({"kind": "few", "variant": variant, "test": test, "k": k, "draw": draw, "init": init, "block": "planted"})
    for block in plan["blocks"]:
        for draw in plan["draws"]:
            for variant, init in block["cells"]:
                out.append({"kind": "few", "variant": variant, "test": block["test"], "k": block["k"], "draw": draw, "init": init, "block": block["name"]})
    seen: dict[str, dict] = {}
    for job in out:
        job["name"] = record_name(job)
        job["id"] = job["name"].removeprefix(PREFIX)
        if job["name"] not in seen:  # a planted cell that a block names again is one job: the first place in the order holds
            seen[job["name"]] = job
    return list(seen.values())


def cells(plan: dict) -> set[tuple[str, str, int, int, str]]:
    """Every cell of the plan as (variant, test, k, draw, start)."""
    return {(j["variant"], j["test"], j["k"], j["draw"], j["init"]) for j in jobs(plan)}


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
