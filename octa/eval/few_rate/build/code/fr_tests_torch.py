"""The planted tests of the second experiment that need PyTorch loaded. NO TRAINING is made here: every case must be
refused by a guard before the harness trains anything. The process runs in a root of its own (FEW_RATE_ROOT, under
tests_out/) with a TEST addendum, takes the lock of this stage and waits for a machine without another PyTorch
process before it loads PyTorch, like a training.

    FEW_RATE_ROOT=... python -I -B fr_tests_torch.py refusals OUT.json
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
sys.dont_write_bytecode = True

import fd_machine  # noqa: E402

RESULTS: list[dict] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"test": name, "holds": bool(ok), "result": detail})
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def case_refusals() -> None:
    import numpy as np

    import fd_core
    import fd_plan
    import datasets
    import experiments as ex
    import train

    guards = fd_core.guards
    plan, sha = fd_plan.load()
    trained: list = []
    fit = train.fit

    def no_fit(*args, **kwargs):  # noqa: ANN002, ANN003, ANN202
        trained.append(1)
        raise RuntimeError("A TRAINING WAS STARTED IN A TEST OF REFUSALS")

    train.fit = no_fit  # a case that is not refused would reach this, and the test fails loudly instead of training

    def refused(what: str, call, expected: str) -> None:  # noqa: ANN001
        try:
            call()
            check(f"refused: {what}", False, "NOT REFUSED")
        except guards.GuardError as exc:
            check(f"refused: {what}", expected in str(exc), str(exc)[:140])
        except Exception as exc:  # noqa: BLE001
            check(f"refused: {what}", False, f"{type(exc).__name__}: {str(exc)[:140]}")

    # 1. a record that another addendum made lies where the cell's record would lie
    name = fd_plan.record_name({"variant": "base", "test": "rose1_svc", "k": 20, "draw": 0, "init": "scratch"})
    fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
    (fd_paths.RUNS / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": "0" * 64, "summary": {}}))
    refused("a record under another addendum (it is neither returned nor made again)", lambda: fd_core.few_labels_variant("base", "rose1_svc", 20, 0, "scratch"), "made under another addendum")
    (fd_paths.RUNS / f"{name}.json").unlink()
    # 2. cells, variants, tests and starts that the plan does not have
    refused("a cell that is no cell of the plan (LONG on Giarratano)", lambda: fd_core.few_labels_variant("long", "giarratano", 20, 0, "scratch"), "no cell of the plan")
    refused("a cell that is no cell of the plan (SLOW at k = 1)", lambda: fd_core.few_labels_variant("slow", "rose1_svc", 1, 0, "scratch"), "no cell of the plan")
    refused("a cell that is no cell of the plan (RATE from scratch)", lambda: fd_core.few_labels_variant("rate", "rose1_svc", 20, 0, "scratch"), "no cell of the plan")
    refused("a variant that the plan does not have", lambda: fd_core.few_labels_variant("fast", "rose1_svc", 20, 0, "scratch"), "no variant of the plan")
    refused("a test that the plan does not have", lambda: fd_core.few_labels_variant("rate", "octa500_3m", 20, 0, "kreitner"), "no test of the plan")
    refused("a start that the plan does not have", lambda: fd_core.few_labels_variant("rate", "rose1_svc", 20, 0, "g1_units_svc"), "no start of")
    refused("a draw that the plan does not have", lambda: fd_core.few_labels_variant("rate", "rose1_svc", 20, 3, "kreitner"), "no cell of the plan")

    # 3. the images of a run, through the REAL function, with a source that hands it what it must not train on
    class Planted:
        name = "planted (the real training and validation parts, handed out wrongly)"

        def __init__(self, test: str, ids: list[str], extra: list) -> None:
            self.test, self.ids, self.extra = test, ids, extra

        def info(self, test: str):  # noqa: ANN201
            return datasets.INFO[test]

        def split(self, test: str) -> dict:
            return guards.real_split(test)

        def train_pool(self, test: str) -> list:
            return guards.load_part(test, "train") + self.extra

        def val_part(self, test: str) -> list:
            return guards.load_part(test, "val")

        def draw(self, test: str, k: int, draw: int) -> list[str]:
            return self.ids

        def weights(self, init: str, test: str, net: str, seed: int) -> Path:
            return ex.weights_path(init, test, net, seed)

    val = guards.load_part("giarratano", "val")
    pool = guards.load_part("giarratano", "train")
    listed = plan["draw_ids"]["giarratano"]["1"][0]  # the test addendum of this root lists a VALIDATION region as draw 0 of k = 1 (planted by fr_tests.py)
    check("the test addendum of this root lists a validation region as a draw (the plant)", listed == ["22"], str(listed))
    refused("a VALIDATION image among the trained, through the real function", lambda: fd_core.few_labels_variant("rate", "giarratano", 1, 0, "kreitner", source=Planted("giarratano", ["22"], val)),
            "VALIDATION image would be trained on")
    listed2 = plan["draw_ids"]["giarratano"]["1"][1]
    twin = datasets.Sample("31", "unit-of-a-test-region", pool[0].image.copy(), pool[0].target.copy())  # a stand-in that carries a TEST identifier; no test file is opened
    check("the test addendum of this root lists a test identifier as a draw (the plant)", listed2 == ["31"], str(listed2))
    refused("a TEST image among the trained, through the real function", lambda: fd_core.few_labels_variant("rate", "giarratano", 1, 1, "kreitner", source=Planted("giarratano", ["31"], [twin])),
            "TEST image would be trained on")
    same = datasets.Sample("9", "unit-9", val[0].image.copy(), val[0].target.copy())  # training identifier 9, but pixel for pixel the validation picture 22
    listed3 = plan["draw_ids"]["giarratano"]["1"][2]

    class Swapped(Planted):
        def train_pool(self, test: str) -> list:
            return [s for s in guards.load_part(test, "train") if s.sid != "9"] + self.extra

    refused("a scored picture that is a trained picture under another name, through the real function",
            lambda: fd_core.few_labels_variant("rate", "giarratano", 1, 2, "kreitner", source=Swapped("giarratano", listed3, [same])), "pixel for pixel")
    refused("a draw that is not the one the addendum lists", lambda: fd_core.few_labels_variant("rate", "giarratano", 20, 0, "kreitner", source=Planted("giarratano", ["1", "2"], [])),
            "are not those the addendum lists")
    # 4. the doors to the test parts are shut in this process
    for test in ("rose1_svc", "giarratano", "octa500_3m", "rose1_dvc"):
        refused(f"the TEST part of {test} through the harness's loader", lambda t=test: datasets.load(t, "test"), "TEST parts are kept")
    # the harness's own few-label function scores the TEST part. It is called for a draw that has NO record (draw 7 is in no plan): for a cell that has
    # a record in eval/runs it would hand that record back without opening anything, and a record of test-part scores is not this stage's to read.
    blind = "few__giarratano__unet__k1__d7__scratch"
    if train.have(blind):
        check("refused: the harness's own few-label function, which scores the test part", False, f"NOT TRIED: the harness has a record {blind}")
    else:
        refused("the harness's own few-label function, which scores the test part", lambda: ex.few_labels("giarratano", "unet", 1, 7), "TEST parts are kept")
    # 5. a saved network that is not the file the addendum names (the test addendum of this root names a wrong SHA-256 for one start)
    refused("a saved network that is not the file the addendum names", lambda: fd_core.few_labels_variant("rate", "rose1_svc", 20, 0, "nullcurves"), "is not the file the addendum names")
    train.fit = fit
    check("no training was started by any of these cases", not trained, f"{len(trained)} calls of train.fit")
    left = sorted(p.name for p in fd_paths.RUNS.glob("*.json"))
    check("no record was written by any of these cases", not left, str(left))
    check("the guards are the first test's file, loaded from this folder", Path(guards.__file__).resolve() == fd_paths.HERE / "fd_guards.py" and guards.installed(), str(guards.__file__))
    _ = np  # numpy is loaded with the harness; nothing else is computed here


CASES = {"refusals": case_refusals}


def main() -> int:
    case, out = sys.argv[1], Path(sys.argv[2])
    started = fd_machine.utc()
    lock = fd_machine.TorchLock(f"planted test {case}")
    if not lock.acquire(timeout_s=3600.0):
        print("the lock of this stage was not free in an hour")
        return 75
    try:
        free, waited = fd_machine.wait_until_free(f"planted test {case}", timeout_s=3600.0)
        if not free:
            print("another process had PyTorch loaded for an hour")
            return 75
        t0 = time.time()
        try:
            CASES[case]()
        except Exception as exc:  # noqa: BLE001
            check(f"{case}: ran to its end", False, f"{type(exc).__name__}: {str(exc)[:300]}")
        out.write_text(json.dumps({"case": case, "started_utc": started, "ended_utc": fd_machine.utc(), "waited_s": round(waited, 1), "seconds": round(time.time() - t0, 1),
                                   "checks": RESULTS}, indent=1))
    finally:
        lock.release()
    return 0 if all(c["holds"] for c in RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
