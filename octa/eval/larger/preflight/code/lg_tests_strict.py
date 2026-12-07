"""E35, a planted test in the REAL folder: every job of the plan passes the strict checks of the cell, and the gate's five
trainings run up to their first step. PyTorch is loaded; NOTHING IS TRAINED and nothing is written but the section
`strict` of tests_out/results.json.

    ( ulimit -v 6000000; nice -n 15 PY -I -B code/lg_tests_strict.py )

The planted refusals (lg_tests_torch.py) run in a root of their own, where the checks 'in the real folder' are not made.
Here they are made, on the addendum as it lies, without a training: train.fit is replaced by a function that raises, so
a job that passes every check ends at the harness's first training step, before a single weight has moved, and nothing
of it is kept (a record is written only after a training, a network only after it). A job that a check refuses would
show here, not in the gate. No reading with no label is made (it would write a record): for those the checks, the
network files and the records they are held against are looked at.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
from lg_tests import Section  # noqa: E402

TEST = "octa500_3m"


class Reached(Exception):
    """The harness's training was reached: every check before it has passed."""


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def main() -> int:
    assert fd_paths.STRICT, "this test runs in the real folder (LARGER_ROOT must not be set)"
    plan, sha = fd_plan.load()
    lock = fd_machine.TorchLock("strict checks of every job (no training)")
    if not lock.acquire(timeout_s=1800.0, say=say):
        return 75
    try:
        free, _ = fd_machine.wait_until_free("strict checks", say=say, timeout_s=1800.0)
        if not free:
            return 75
        import fd_core
        import fd_guards as g
        import train

        seen: dict = {}

        def no_fit(model, items, steps, crop, norm_scope, lr, seed, *a, **k):  # noqa: ANN001, ANN002, ANN003, ANN202
            seen.update(steps=steps, crop=crop, lr=lr, seed=seed, n_items=len(items), parameters=sum(p.numel() for p in model.parameters()))
            raise Reached()

        fit, train.fit = train.fit, no_fit
        before = sorted(p.name for folder in (fd_paths.RUNS, fd_paths.WEIGHTS) if folder.exists() for p in folder.iterdir())
        s = Section("strict")
        fd_core.register_networks(plan)
        jobs = fd_plan.jobs(plan)
        bad = []
        for j in jobs:
            try:
                if j["kind"] == "few":
                    fd_core._check_numbers(plan, fd_core.REAL, j["variant"], TEST, j["k"], j["draw"], j["init"], j["net"])
                elif j["kind"] == "pre":
                    fd_core._check_numbers(plan, fd_core.REAL, None, TEST, None, None, None, j["net"], pre=(j["set"], j["seed"], j["check"]))
                else:
                    for init in j["inits"]:
                        fd_core._check_numbers(plan, fd_core.REAL, None, TEST, None, None, init, j["net"])
            except g.GuardError as exc:
                bad.append(f"{j['id']}: {exc}"[:200])
        s.check(f"in the real folder every one of the {len(jobs)} jobs of the plan passes the strict checks of the cell (the harness's numbers, the draws and identifiers of the plan block, the variants, the networks)",
                not bad, str(bad[:3]))
        n_files = 0
        bad = []
        for j in jobs:
            for init in (j["inits"] if j["kind"] == "zero" else [j["init"]] if j["kind"] == "few" else []):
                origin = "untrained" if init in fd_plan.UNTRAINED else None if init == "scratch" else plan["starts"][TEST][j["net"]][init]["origin"]
                if origin in ("untrained", "saved"):
                    try:
                        path, note = fd_core._weights(plan, fd_core.REAL, TEST, init, j["net"], j.get("draw"), sha)
                        n_files += 1
                        if j["kind"] == "zero":
                            ref = fd_core.REAL.zero_reference(plan["starts"][TEST][j["net"]][init])
                            assert ref["threshold"] == plan["starts"][TEST][j["net"]][init]["zero_threshold"] and len(ref["rows"]) >= 10
                    except Exception as exc:  # noqa: BLE001
                        bad.append(f"{j['id']} {init}: {type(exc).__name__}: {exc}"[:200])
        s.check(f"every start file that exists before the pre-trainings is taken by the cell for every job that uses it ({n_files} uses: the saved networks and the untrained files; SHA-256 and shapes), "
                "and the six records for the readings with no label are read with the plan's thresholds", not bad and n_files > 60, str(bad[:3]))
        gate = [j for j in jobs if j["block"] == plan["blocks"][0]["name"]]
        for j in gate:
            seen.clear()
            try:
                if j["kind"] == "few":
                    fd_core.few_labels_larger(j["variant"], TEST, j["k"], j["draw"], j["init"], net=j["net"])
                else:
                    fd_core.pretrain(TEST, j["set"], j["seed"], net=j["net"], check=j["check"])
                got = "it ran through: A TRAINING OR A RECORD?"
            except Reached:
                got = "reached"
            except Exception as exc:  # noqa: BLE001
                got = f"{type(exc).__name__}: {exc}"[:300]
            steps, lr = (plan["pretraining"]["steps"], plan["pretraining"]["lr"]) if j["kind"] == "pre" else fd_plan.numbers(plan, j["variant"], j["k"], j["init"])
            want = {"steps": steps, "lr": lr, "crop": 96 if j["kind"] == "pre" else 64, "seed": j["seed"] if j["kind"] == "pre" else 100 + j["draw"],
                    "n_items": plan["sim_sets"][j["set"]]["n_train"] if j["kind"] == "pre" else 5, "parameters": plan["nets"][j["net"]]["parameters"]}
            s.check(f"gate job {j['id']}: every check passes and the harness's training is reached with {want['parameters']} parameters, {want['steps']} steps at {want['lr']}, "
                    f"windows of {want['crop']} px, seed {want['seed']}, {want['n_items']} pictures to train on; it is stopped before its first step", got == "reached" and seen == want, f"{got}; {seen}")
        train.fit = fit
        after = sorted(p.name for folder in (fd_paths.RUNS, fd_paths.WEIGHTS) if folder.exists() for p in folder.iterdir())
        s.check("nothing was written into runs/ or weights/ of the real folder by this test", before == after, f"{set(after) - set(before)}")
        return 0 if s.save() else 1
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
