"""Builds a plan block (fd_plan.py) for the real sets from the harness's own draws, splits, saved networks and records.
No PyTorch is loaded; nothing is trained or scored. Used once for addendum.md and by the planted tests for their roots.

The numbers of a training are TYPED here (STEPS, window, batch, rates, seed) because the harness's experiments.py
cannot be imported without PyTorch; fd_core.py refuses every run of the real experiment if one of them is not the
harness's own constant, so a slip here cannot become a run.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import fd_paths  # noqa: F401
import fd_guards as guards
import fd_plan

import datasets  # noqa: E402
import paths  # noqa: E402

STEPS = {1: 500, 2: 500, 5: 600, 10: 800, 20: 1000}  # experiments.STEPS_FEW (protocol, section 7)
WINDOW, BATCH, LR_SCRATCH, LR_FINETUNE, SEED_BASE, PRETRAINING_SEED = 64, 4, 2e-3, 3e-4, 100, 0
PRIMARY = {"giarratano": "dice", "octa500_3m": "dice", "rose1_svc": "dice", "rose1_dvc": "cl_f1"}


def weights_file(tag: str, test: str, seed: int = PRETRAINING_SEED) -> Path:
    return paths.WEIGHTS / f"{tag}__{test}__{fd_plan.NET}__s{seed}.pt"  # experiments.weights_path


def dev_record(tag: str, test: str, seed: int = PRETRAINING_SEED) -> Path:
    return paths.RUNS_DEV / f"{paths.DEV_PREFIX}sim__{tag}__{test}__{fd_plan.NET}__s{seed}.json"


def real_plan(tests: list[str], starts: dict[str, list[str]], ks: dict[str, list[int]], draws: list[int], *, steps: dict[int, int] | None = None,
              floors: dict[str, float] | None = None, pair_floors: dict | None = None, well_above: dict | None = None, extra: dict | None = None) -> dict:
    """`starts`: the pre-trained starts of each test, in the order of the tables ("scratch" is put first)."""
    steps = dict(STEPS if steps is None else steps)
    missing = [str(weights_file(tag, t)) for t in tests for tag in starts[t] if not weights_file(tag, t).exists()]
    if missing:
        raise FileNotFoundError(f"saved networks that the plan needs are missing: {missing}")
    plan = {
        "tests": list(tests),
        "inits": {t: [fd_plan.SCRATCH, *starts[t]] for t in tests},
        "ks": {t: list(ks[t]) for t in tests},
        "draws": list(draws),
        "net": fd_plan.NET,
        "steps": {str(k): steps[k] for k in sorted({k for t in tests for k in ks[t]})},
        "window_px": WINDOW, "batch": BATCH, "lr_scratch": LR_SCRATCH, "lr_finetune": LR_FINETUNE, "seed_base": SEED_BASE, "threads": 1,
        "pretraining_seed": PRETRAINING_SEED,
        "primary": {t: PRIMARY[t] for t in tests},
        "scored_ids": {t: guards.sids(t, "val") for t in tests},
        "draw_ids": {t: {str(k): [datasets.few_label_draw(t, k, d) for d in draws] for k in ks[t]} for t in tests},
        "weights_sha256": {t: {tag: hashlib.sha256(weights_file(tag, t).read_bytes()).hexdigest() for tag in starts[t]} for t in tests},
        "zero_shot_threshold": {t: {tag: json.loads(dev_record(tag, t).read_text())["threshold"] for tag in starts[t]} for t in tests},
        "floors": {t: (0.03 if PRIMARY[t] == "cl_f1" else 0.01) for t in tests} if floors is None else floors,
        "pair_floors": {} if pair_floors is None else pair_floors,
        "well_above": {t: (None if PRIMARY[t] == "cl_f1" else 0.04) for t in tests} if well_above is None else well_above,
    }
    plan.update(extra or {})
    return plan


def block(plan: dict) -> str:
    return fd_plan.BEGIN + "\n```json\n" + json.dumps(plan, indent=1) + "\n```\n" + fd_plan.END


def write_test_addendum(root: Path, plan: dict, what: str) -> str:
    """An addendum for a root of the planted tests: marked as such, so it can never be taken for the rules."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    (root / "addendum.md").write_text(f"# TEST ADDENDUM of a planted test ({what})\n\nNOT the rules of the experiment: the plan of a root that the planted tests "
                                      "made for themselves (FEW_DEV_ROOT). Nothing in it is a result.\n\n" + block(plan) + "\n")
    return fd_plan.sha256_of(root / "addendum.md")
