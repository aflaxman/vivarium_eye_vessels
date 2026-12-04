"""The planted tests of the third few-label experiment that LOAD PyTorch: one process, no training. Sections `refusals` and `weights`.

    python -I -B fe_tests_torch.py          (started by the queue as its first job; it takes the lock of this stage and
                                             waits until no other process on the machine has PyTorch loaded)

refusals   in a root of its own (tests_out/refusals, never the real runs folder) the real function few_labels_equal()
           must refuse, BEFORE any training (train.fit is replaced by a function that raises if it is called): a record
           made under another addendum; cells, variants, draws and starts that the plan does not have; a validation
           image and a test identifier planted as a draw; a saved network that is not the addendum's; a reading that
           is not in the plan; the test part through the harness's own loader.
weights    the saved network of every second training loads into the harness's U-Net (118,305 parameters), is another
           file and another network than the first training (weights and output on one real TRAINING picture; no
           label is read, no score computed), and the function that picks a start's file picks seed 1 for it.

No test file is opened: a "test identifier" is a made-up sample that carries a test number and a training picture.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REAL_ADDENDUM = HERE.parent / "addendum.md"
TEST_ROOT = HERE.parent / "tests_out" / "refusals"
os.environ["FEW_EQUAL_ROOT"] = str(TEST_ROOT)  # before fd_paths is imported: runs/, logs/ and addendum.md of this process are the test root's
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
sys.dont_write_bytecode = True
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
from fe_tests import Section  # noqa: E402


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def write_addendum(plan: dict, extra: str = "") -> None:
    text = REAL_ADDENDUM.read_text()
    head, rest = text.split(fd_plan.BEGIN, 1)
    tail = rest.split(fd_plan.END, 1)[1]
    fd_paths.ADDENDUM.write_text(f"{head}{fd_plan.BEGIN}\n```json\n{json.dumps(plan, indent=1)}\n```\n{fd_plan.END}{tail}{extra}")


def main() -> int:
    assert not fd_paths.STRICT and fd_paths.ROOT == TEST_ROOT.resolve()
    real_plan, real_sha = fd_plan.load(REAL_ADDENDUM)
    for d in (fd_paths.RUNS, fd_paths.LOGS):
        d.mkdir(parents=True, exist_ok=True)
    for p in fd_paths.RUNS.glob("*.json"):
        p.unlink()
    lock = fd_machine.TorchLock("planted tests with PyTorch")
    if not lock.acquire(timeout_s=1800.0, say=say):
        return 75
    try:
        free, _ = fd_machine.wait_until_free("planted tests with PyTorch", say=say, timeout_s=1800.0)
        if not free:
            return 75
        write_addendum(real_plan)
        import fd_guards as g
        import fd_core
        import datasets
        import experiments as ex
        import models
        import torch
        import train

        calls = {"fit": 0}
        fit = train.fit

        def no_fit(*a, **k):  # noqa: ANN002, ANN003, ANN202
            calls["fit"] += 1
            raise AssertionError("A TRAINING WAS STARTED in a planted refusal")

        train.fit = no_fit
        s = Section("refusals")
        # (a) a record under another addendum
        write_addendum(real_plan, extra="\n<!-- another text -->\n")
        other_sha = fd_plan.sha256_of(fd_paths.ADDENDUM)
        name = fd_plan.record_name({"variant": "fast", "test": "octa500_3m", "k": 1, "draw": 0, "init": "scratch"})
        (fd_paths.RUNS / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": real_sha, "summary": {}}))
        s.check("the planted addendum has another SHA-256 than the real one", other_sha != real_sha)
        s.refused("a record made under another addendum is refused, not used", lambda: fd_core.few_labels_equal("fast", "octa500_3m", 1, 0, "scratch"), g.GuardError)
        (fd_paths.RUNS / f"{name}.json").unlink()
        zname = fd_plan.zero_name("octa500_3m", "kreitner_t2")
        (fd_paths.RUNS / f"{zname}.json").write_text(json.dumps({"name": zname, "addendum_sha256": real_sha}))
        s.refused("a reading before any label made under another addendum is refused", lambda: fd_core.zero_shot("octa500_3m", "kreitner_t2"), g.GuardError)
        (fd_paths.RUNS / f"{zname}.json").unlink()
        # (b) what the plan does not have
        write_addendum(real_plan)
        s.refused("a draw that the plan does not have (3) is refused", lambda: fd_core.few_labels_equal("fast", "octa500_3m", 1, 3, "scratch"), (g.GuardError, IndexError, ValueError))
        s.refused("a k that the plan does not have (2) is refused", lambda: fd_core.few_labels_equal("fast", "octa500_3m", 2, 0, "scratch"), g.GuardError)
        s.refused("a cell that the plan does not have (ROSE-1 superficial, k = 20) is refused", lambda: fd_core.few_labels_equal("fast", "rose1_svc", 20, 0, "scratch"), g.GuardError)
        s.refused("a cell that the plan does not have (Giarratano, k = 1, a start at 0.002) is refused", lambda: fd_core.few_labels_equal("fast", "giarratano", 1, 0, "kreitner"), g.GuardError)
        s.refused("a variant of the second experiment ('base') is refused", lambda: fd_core.few_labels_equal("base", "octa500_3m", 1, 0, "scratch"), g.GuardError)
        s.refused("a start of another test (kreitnerstroke on Giarratano) is refused", lambda: fd_core.few_labels_equal("fast", "giarratano", 5, 0, "kreitnerstroke"), g.GuardError)
        s.refused("a test that the plan does not have (ROSE-1 deep) is refused", lambda: fd_core.few_labels_equal("fast", "rose1_dvc", 5, 0, "scratch"), g.GuardError)
        s.refused("a reading before any label of a network from scratch is refused", lambda: fd_core.zero_shot("octa500_3m", "scratch"), g.GuardError)
        s.refused("a reading before any label that the plan does not have is refused", lambda: fd_core.zero_shot("giarratano", "kreitnerstroke"), g.GuardError)
        # (c) a validation image and a test identifier planted as a draw

        class Planted(fd_core.RealSource):
            name = "real with a planted draw"

            def __init__(self, sid: str) -> None:
                self.sid = sid

            def draw(self, test: str, k: int, draw: int) -> list[str]:
                return [self.sid]

            def train_pool(self, test: str) -> list:
                pool = list(g.load_part(test, "train"))
                if self.sid in g.sids(test, "val"):
                    return pool + list(g.load_part(test, "val"))
                fake = copy.copy(pool[0])  # a made-up sample: a test NUMBER on a training picture; no test file is opened
                fake.sid = self.sid
                return pool + [fake]

        for sid, what in (("10441", "a VALIDATION image"), ("10451", "a TEST identifier")):
            plan = copy.deepcopy(real_plan)
            plan["draw_ids"]["octa500_3m"]["1"][1] = [sid]
            write_addendum(plan)
            s.refused(f"{what} planted as the draw of a cell is refused before any training", lambda x=sid: fd_core.few_labels_equal("slow", "octa500_3m", 1, 1, "scratch", source=Planted(x)), g.GuardError)
        write_addendum(real_plan)
        s.refused("images that are not the draw the addendum lists are refused", lambda: fd_core.few_labels_equal("slow", "octa500_3m", 1, 1, "scratch", source=Planted("10302")), g.GuardError)
        # (d) a saved network that is not the addendum's
        plan = copy.deepcopy(real_plan)
        plan["starts"]["octa500_3m"]["kreitner"]["sha256"] = "0" * 64
        write_addendum(plan)
        s.refused("a saved network with another SHA-256 than the addendum's is refused", lambda: fd_core.few_labels_equal("slow", "octa500_3m", 1, 2, "kreitner"), g.GuardError)
        plan = copy.deepcopy(real_plan)
        plan["starts"]["octa500_3m"]["kreitner_t2"]["sha256"] = real_plan["starts"]["octa500_3m"]["kreitner"]["sha256"]
        write_addendum(plan)
        s.refused("a second training that is named by the first training's SHA-256 is refused", lambda: fd_core.few_labels_equal("fast", "octa500_3m", 5, 0, "kreitner_t2"), g.GuardError)
        write_addendum(real_plan)
        # (e) the test part, in the process that has the harness and PyTorch loaded
        for test in ("octa500_3m", "rose1_svc", "giarratano"):
            s.refused(f"the harness's own loader of the test part of {test} is refused", lambda t=test: ex.real(t, "test"), g.GuardError)
        s.check("no training was started by any refusal", calls["fit"] == 0, str(calls["fit"]))
        s.check("no record was written by any refusal", not list(fd_paths.RUNS.glob("*.json")))
        train.fit = fit
        ok = s.save()

        w = Section("weights")
        plan = real_plan
        pic = g.load_part("octa500_3m", "train")[:1]  # one real TRAINING picture; its label is not used
        outs = {}
        for name, st in plan["starts"]["octa500_3m"].items():
            path, note = fd_core._weights(plan, fd_core.REAL, "octa500_3m", name, "unet")
            model = models.build("unet")
            state = torch.load(path, map_location="cpu", weights_only=True)
            missing = model.load_state_dict(state, strict=True)
            outs[name] = (state, train.predict(model, pic)[0], path, note)
            w.check(f"`{name}`: the file of seed {st['seed']} loads into the harness's U-Net with every key ({models.count_parameters(model)} parameters) and has the addendum's SHA-256",
                    models.count_parameters(model) == 118305 and not missing.missing_keys and not missing.unexpected_keys and path.name.endswith(f"__s{st['seed']}.pt")
                    and note["pretraining_seed"] == st["seed"] and note["training"] == st["training"])
        for sname, members in plan["sets"]["octa500_3m"].items():
            if len(members) != 2:
                continue
            (a, oa, pa, _), (b, ob, pb, _) = outs[members[0]], outs[members[1]]
            n_diff = sum(not torch.equal(a[k], b[k]) for k in a)
            biggest = float(abs(oa - ob).max())
            w.check(f"`{sname}`: the second training is another file and another network than the first ({n_diff} of {len(a)} tensors differ; outputs on one real training picture differ by up to {biggest:.3f})",
                    pa != pb and set(a) == set(b) and n_diff > len(a) // 2 and biggest > 0.01)
        a, b = outs["kreitnerstroke"], outs["kreitner"]
        w.check("`kreitnerstroke` is another network than both trainings of `kreitner`", all(not torch.equal(a[0][k], outs[n][0][k]) for n in ("kreitner", "kreitner_t2") for k in list(a[0])[:1]))
        ok = w.save() and ok
        return 0 if ok else 1
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
