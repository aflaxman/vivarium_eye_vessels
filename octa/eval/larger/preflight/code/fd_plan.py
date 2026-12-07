"""The plan of the experiment IS a block of the addendum. This module reads it; it loads no PyTorch.

A copy of eval/draws/build/code/fd_plan.py, changed for the experiment with a wider network (E35; the changes are
listed in ../log.md and logs/diff_fd_plan.txt):
  - the NETWORK is a field of every job and of the plan (`nets`: name, widths, parameter count); record names hold it;
  - a start is one of three kinds: a network that an earlier stage SAVED (`origin: saved`: file, SHA-256, record,
    record_kind, zero_threshold, as before), a network that THIS experiment pre-trains (`origin: made`: its file and its
    record lie in this experiment's folders and are named by the plan's rule, pre_name()), or an UNTRAINED network handed
    in as a file (`scratch_b`: per network and draw a file with its seed and SHA-256; `scratch_as_file`: the gate's cell);
  - the variant `fastlong` (twice the steps, training from scratch only);
  - jobs of three more kinds: a pre-training (`pre`), the readings with no label per network (`zero`), the gate's block;
  - a block of trainings names its draws of the labelled images; planned seconds and time limits are per kind of job
    and network.

addendum.md holds, between the two marker lines PLAN-JSON-BEGIN and PLAN-JSON-END, one JSON object. The queue, the
function that runs a cell and the table maker take the jobs, their order and every number from that block and from
nowhere else, so the SHA-256 of the addendum, which every record carries, fixes them.

    load()            -> (plan, sha256 of the addendum); FileNotFoundError without an addendum
    code_hashes()     -> the SHA-256 of every file that decides a number of a run (this stage's and the harness's)
    jobs(plan)        -> every job in the order of the queue, block by block; a block of trainings goes draw by draw, the
                         cells of one draw together, the wider and the small network side by side; a gate cell that a later
                         block names again is ONE job, at its first place, and is counted in the block that names it
    record_name(job)  -> the name of the record of a training
    zero_name(test, net, init) -> the name of the record of a reading before any label
    pre_name(test, net, set, seed, check) -> the name of the record (and of the network file) of a pre-training
    numbers(plan, variant, k, init) -> (steps, learning rate) of a cell
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fd_paths

HARNESS_FILES = ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py", "simset.py")
OWN_FILES = ("fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py", "lg_counts.py")
BEGIN, END = "<!-- PLAN-JSON-BEGIN -->", "<!-- PLAN-JSON-END -->"
SCRATCH = "scratch"
SCRATCH_B = "scratch_b"  # an untrained network built under another seed, handed in as a file; the windows stay those of the draw
SCRATCH_AS_FILE = "scratch_as_file"  # the gate's cell: the native initialisation of the draw, handed in as a file
UNTRAINED = (SCRATCH_B, SCRATCH_AS_FILE)
FROM_SCRATCH = (SCRATCH, SCRATCH_B, SCRATCH_AS_FILE)  # arms that have seen no picture before the labelled ones
NET = "unet"  # the harness's small network
PREFIX = "larger__"
VARIANTS = ("fast", "slow", "fastlong")  # the only names a plan may use; what each is, is fixed by the plan block and checked against the harness in fd_core
RECORD_KINDS = ("tree_builder", "tree_check", "harness_dev", "larger_pre")  # the forms of the record of a pre-training (fd_core.zero_reference)
SET_NAMES = ("U", "N", "C1", "C2")
SET_KINDS = ("project", "curves")
REQUIRED = ("tests", "k", "nets", "net_order", "inits", "sim_sets", "starts", "untrained", "draws", "steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base",
            "threads", "pretraining", "primary", "scored_ids", "draw_ids", "floors", "variants", "blocks", "gate", "made_again", "first_addendum_sha256",
            "second_addendum_sha256", "third_addendum_sha256", "fourth_addendum_sha256", "budget_minutes", "planned_seconds", "time_limit_s", "reading")
SAVED_KEYS = {"origin", "set", "seed", "file", "sha256", "record", "record_kind", "zero_threshold"}
MADE_KEYS = {"origin", "set", "seed"}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hashes() -> dict[str, dict[str, str]]:
    return {"larger": {f: sha256_of(fd_paths.HERE / f) for f in OWN_FILES}, "harness": {f: sha256_of(fd_paths.HARNESS / f) for f in HARNESS_FILES}}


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
    nets = list(plan["nets"])
    if sorted(plan["net_order"]) != sorted(nets) or any(set(v) != {"channels", "parameters", "what"} for v in plan["nets"].values()):
        raise ValueError("every network of the plan must give channels, parameters and what, and net_order must hold each once")
    if plan["inits"][0] != SCRATCH or len(set(plan["inits"])) != len(plan["inits"]):
        raise ValueError(f"the first start must be {SCRATCH!r} (every difference to scratch is taken against it), and no start may stand twice")
    for name, s in plan["sim_sets"].items():
        if name not in SET_NAMES or set(s) != {"kind", "draw_of_its_kind", "folder", "fingerprint", "n_train", "n_select", "what"} or s["kind"] not in SET_KINDS:
            raise ValueError(f"the simulated set {name!r} must be one of {SET_NAMES} and give kind ({SET_KINDS}), draw_of_its_kind, folder, fingerprint, n_train, n_select and what")
    saved_or_made = [i for i in plan["inits"] if i not in FROM_SCRATCH]
    for test in plan["tests"]:
        if sorted(plan["starts"][test]) != sorted(nets):
            raise ValueError(f"the starts of {test} must be given for every network of the plan")
        for net in nets:
            starts = plan["starts"][test][net]
            if sorted(starts) != sorted(saved_or_made):
                raise ValueError(f"the starts of {test} for the network {net} are not the names of the plan's starts")
            for name, s in starts.items():
                ok = (s.get("origin") == "saved" and set(s) == SAVED_KEYS and s["record_kind"] in RECORD_KINDS) or (s.get("origin") == "made" and set(s) == MADE_KEYS)
                if not ok or s["set"] not in plan["sim_sets"] or name != f"{s['set']}_s{s['seed']}" or s["seed"] not in plan["pretraining"]["seeds"]:
                    raise ValueError(f"the start {name!r} of {test} ({net}) must be `saved` ({sorted(SAVED_KEYS)}) or `made` ({sorted(MADE_KEYS)}), "
                                     "of a set of the plan, named <set>_s<seed>, with a seed of the plan's pre-trainings")
    for net, kinds in plan["untrained"].items():
        if net not in nets or set(kinds) - set(UNTRAINED):
            raise ValueError(f"the untrained files are given per network of the plan and per start of {UNTRAINED}")
        for kind, by_draw in kinds.items():
            for draw, u in by_draw.items():
                if set(u) != {"seed", "file", "sha256"} or int(draw) not in plan["draws"]:
                    raise ValueError(f"the untrained file of {kind}, {net}, draw {draw} must give seed, file and sha256, for a draw of the plan")
    for name, v in plan["variants"].items():
        if name not in VARIANTS:
            raise ValueError(f"{name!r} is no variant of this experiment ({VARIANTS})")
        if set(v) != {"what", "steps_factor", "lr_scratch", "lr_pretrained", "inits"} or v["steps_factor"] not in (1, 2):
            raise ValueError(f"the variant {name!r} must give what, steps_factor (1 or 2), lr_scratch, lr_pretrained and inits ('all' or a list)")
    names = [b.get("name") for b in plan["blocks"]]
    if len(set(names)) != len(names) or len({b.get("group") for b in plan["blocks"]}) != len(names):
        raise ValueError("every block of the plan has a name and a group of its own")
    for block_ in plan["blocks"]:
        if block_["test"] not in plan["tests"]:
            raise ValueError(f"the block {block_.get('name')!r} names a test that the plan does not have")
        kind = block_.get("kind", "few")
        if kind == "zero":
            if not block_["inits"] or set(block_["inits"]) - set(saved_or_made) or set(block_["nets"]) - set(nets):
                raise ValueError(f"the block {block_.get('name')!r} of readings names a start or a network that the plan does not have")
        elif kind == "pre":
            for set_, seed, net in block_["jobs"]:
                if set_ not in plan["sim_sets"] or seed not in plan["pretraining"]["seeds"] or net not in nets:
                    raise ValueError(f"the block {block_.get('name')!r} has a pre-training [{set_}, {seed}, {net}] of no set, seed or network of the plan")
        elif kind == "gate":
            for j in block_["jobs"]:
                if j["kind"] not in ("few", "pre") or j["net"] not in nets:
                    raise ValueError(f"the gate {block_.get('name')!r} has a job of no kind or no network of the plan")
        elif kind == "few":
            if block_["k"] != plan["k"] or set(block_["draws"]) - set(plan["draws"]) or set(block_["nets"]) - set(nets):
                raise ValueError(f"the block {block_.get('name')!r} names a k, a draw or a network that the plan does not have")
            for variant, init in block_["cells"]:
                if variant not in plan["variants"] or init not in plan["inits"]:
                    raise ValueError(f"the block {block_.get('name')!r} has a cell [{variant}, {init}] of no variant or no start of the plan")
                if plan["variants"][variant]["inits"] != "all" and init not in plan["variants"][variant]["inits"]:
                    raise ValueError(f"the block {block_.get('name')!r} has a cell [{variant}, {init}]: the variant {variant} is for {plan['variants'][variant]['inits']} only")
        else:
            raise ValueError(f"the block {block_.get('name')!r} is of no kind of this experiment ({kind!r})")
    return plan


def load(path: Path | None = None) -> tuple[dict, str]:
    path = Path(path) if path is not None else fd_paths.ADDENDUM
    if not path.exists():
        raise FileNotFoundError(f"no addendum at {path}: the rules of this experiment are fixed in writing before the first training, "
                                "and nothing is run or tabled without them")
    return parse(path.read_text()), sha256_of(path)


def record_name(job: dict) -> str:
    return f"{PREFIX}{job['variant']}__{job['test']}__{job['net']}__k{job['k']}__d{job['draw']}__{job['init']}"


def zero_name(test: str, net: str, init: str) -> str:
    return f"{PREFIX}zero__{test}__{net}__{init}"


def pre_name(test: str, net: str, set_: str, seed: int, check: bool = False) -> str:
    """The record of a pre-training, and (with .pt) its network. `check`: the gate's pre-training, made to be held against a saved file and used by no cell."""
    return f"{PREFIX}{'precheck' if check else 'pre'}__{set_}__{test}__{net}__s{seed}"


def numbers(plan: dict, variant: str, k: int, init: str) -> tuple[int, float]:
    """(steps, learning rate) of a cell: the harness's steps for k times the variant's factor; the variant's rate for its kind of start."""
    v = plan["variants"][variant]
    lr = v["lr_scratch"] if init in FROM_SCRATCH else v["lr_pretrained"]
    return int(plan["steps"][str(k)]) * int(v["steps_factor"]), float(lr)


def planned_seconds(plan: dict, job: dict) -> float:
    """The planned wall seconds of one job (the addendum's table of minutes is the sum of these)."""
    p = plan["planned_seconds"]
    if job["kind"] == "tests":
        return float(p["tests"])
    if job["kind"] == "few":
        return float(p["cell_fastlong" if plan["variants"][job["variant"]]["steps_factor"] == 2 else "cell"][job["net"]])
    if job["kind"] in ("pre", "zero"):
        return float(p[job["kind"]][job["net"]])
    return 0.0  # the checks without PyTorch and the tables are not counted


def time_limit(plan: dict, job: dict) -> float:
    """The seconds after which the queue ends a job of this kind."""
    t = plan["time_limit_s"]
    if job["kind"] == "few":
        return float(t["cell_fastlong" if plan["variants"][job["variant"]]["steps_factor"] == 2 else "cell"])
    return float(t.get(job["kind"], t["cell"]))


def jobs(plan: dict) -> list[dict]:
    out = []
    for block in plan["blocks"]:
        kind, test, name = block.get("kind", "few"), block["test"], block["name"]
        if kind == "gate":
            for j in block["jobs"]:
                if j["kind"] == "few":
                    out.append({"kind": "few", "variant": j["variant"], "test": test, "k": plan["k"], "draw": j["draw"], "init": j["init"], "net": j["net"], "block": name})
                else:
                    out.append({"kind": "pre", "variant": "pre", "test": test, "k": 0, "draw": None, "set": j["set"], "seed": j["seed"], "init": f"{j['set']}_s{j['seed']}", "net": j["net"],
                                "check": True, "block": name})
        elif kind == "pre":
            for set_, seed, net in block["jobs"]:
                out.append({"kind": "pre", "variant": "pre", "test": test, "k": 0, "draw": None, "set": set_, "seed": seed, "init": f"{set_}_s{seed}", "net": net, "check": False, "block": name})
        elif kind == "zero":
            for net in block["nets"]:
                out.append({"kind": "zero", "variant": "zero", "test": test, "k": 0, "draw": None, "init": "+".join(block["inits"]), "inits": list(block["inits"]), "net": net, "block": name})
        else:
            for draw in block["draws"]:
                for variant, init in block["cells"]:
                    for net in block["nets"]:
                        out.append({"kind": "few", "variant": variant, "test": test, "k": block["k"], "draw": draw, "init": init, "net": net, "block": name})
    seen: dict[str, dict] = {}
    for job in out:
        if job["kind"] == "zero":
            job["records"] = [zero_name(job["test"], job["net"], i) for i in job["inits"]]
            job["id"] = f"zero__{job['test']}__{job['net']}__{len(job['inits'])}_readings"
            job["name"] = None
        elif job["kind"] == "pre":
            job["name"] = pre_name(job["test"], job["net"], job["set"], job["seed"], job["check"])
            job["records"] = [job["name"]]
            job["id"] = job["name"].removeprefix(PREFIX)
        else:
            job["name"] = record_name(job)
            job["records"] = [job["name"]]
            job["id"] = job["name"].removeprefix(PREFIX)
        job["counted_in"] = job["block"]
        job["planned_s"] = planned_seconds(plan, job)
        job["limit_s"] = time_limit(plan, job)
        if job["id"] not in seen:  # a gate cell that a block names again is one job: the first place in the order holds
            seen[job["id"]] = job
        else:
            seen[job["id"]]["counted_in"] = job["block"]  # ... and its planned minutes stand in the block that names it
    return list(seen.values())


def cells(plan: dict) -> set[tuple[str, str, int, int, str, str]]:
    """Every training on real labels of the plan as (variant, test, k, draw, start, network)."""
    return {(j["variant"], j["test"], j["k"], j["draw"], j["init"], j["net"]) for j in jobs(plan) if j["kind"] == "few"}


def pretrainings(plan: dict) -> set[tuple[str, str, int, str, bool]]:
    """Every pre-training of the plan as (test, set, seed, network, is it the gate's check)."""
    return {(j["test"], j["set"], j["seed"], j["net"], j["check"]) for j in jobs(plan) if j["kind"] == "pre"}


def zero_cells(plan: dict) -> set[tuple[str, str, str]]:
    """Every reading before any label of the plan as (test, start, network)."""
    return {(j["test"], i, j["net"]) for j in jobs(plan) if j["kind"] == "zero" for i in j["inits"]}


def block_table(plan: dict) -> list[dict]:
    """Per block, in order: the trainings counted in it and its planned minutes (a gate cell counts where a later block names it)."""
    all_jobs = jobs(plan)
    rows = []
    for block in plan["blocks"]:
        mine = [j for j in all_jobs if j["counted_in"] == block["name"]]
        extra = float(plan["planned_seconds"]["tests"]) if block.get("kind") == "gate" else 0.0  # the planted tests with PyTorch are the gate's first job
        rows.append({"name": block["name"], "group": block["group"], "pretrainings": sum(j["kind"] == "pre" for j in mine), "cells": sum(j["kind"] == "few" for j in mine),
                     "readings": sum(len(j["inits"]) for j in mine if j["kind"] == "zero"), "planned_s": sum(j["planned_s"] for j in mine) + extra,
                     "run_here_counted_later": sum(1 for j in all_jobs if j["block"] == block["name"] and j["counted_in"] != block["name"])})
    return rows
