"""The planted tests of the experiment on two draws that LOAD PyTorch: one process, no training. Sections `refusals` and `weights`.

    python -I -B dr_tests_torch.py          (started by the queue as its first job; it takes the lock of this stage and
                                             waits until no other process on the machine has PyTorch loaded)

After eval/few_equal/build/code/fe_tests_torch.py.

refusals   in a root of its own (tests_out/refusals, never the real runs folder) the real function few_labels_draws()
           must refuse, BEFORE any training (train.fit is replaced by a function that raises if it is called): a record
           made under another addendum; tests, variants, draws, k and starts that the plan does not have; a validation
           image and a test identifier planted as a draw; a saved network that is not the addendum's; a reading with
           no label of scratch, with another threshold than the record's, and against the record of ANOTHER network;
           the test part through the harness's own loader.
weights    each of the eight saved networks loads into the harness's U-Net (118,305 parameters) with every key and has
           the addendum's SHA-256; no two of the eight are the same network (weights, and output on one real TRAINING
           picture; no label is read, no score computed).

No test file is opened: a "test identifier" is a made-up sample that carries a test number and a training picture.
"""
from __future__ import annotations

import copy
import itertools
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REAL_ADDENDUM = HERE.parent / "addendum.md"
TEST_ROOT = HERE.parent / "tests_out" / "refusals"
os.environ["DRAWS_ROOT"] = str(TEST_ROOT)  # before fd_paths is imported: runs/, logs/ and addendum.md of this process are the test root's
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
from dr_tests import Section  # noqa: E402

TEST = "octa500_3m"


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
        name = fd_plan.record_name({"variant": "fast", "test": TEST, "k": 1, "draw": 0, "init": "scratch"})
        (fd_paths.RUNS / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": real_sha, "summary": {}}))
        s.check("the planted addendum has another SHA-256 than the real one", other_sha != real_sha)
        s.refused("a record made under another addendum is refused, not used", lambda: fd_core.few_labels_draws("fast", TEST, 1, 0, "scratch"), g.GuardError)
        (fd_paths.RUNS / f"{name}.json").unlink()
        zname = fd_plan.zero_name(TEST, "null_s1")
        (fd_paths.RUNS / f"{zname}.json").write_text(json.dumps({"name": zname, "addendum_sha256": real_sha}))
        s.refused("a reading with no label made under another addendum is refused", lambda: fd_core.zero_shot(TEST, "null_s1"), g.GuardError)
        (fd_paths.RUNS / f"{zname}.json").unlink()
        # (b) what the plan does not have
        write_addendum(real_plan)
        s.refused("a draw of the labelled images that the plan does not have (3) is refused", lambda: fd_core.few_labels_draws("fast", TEST, 1, 3, "scratch"), (g.GuardError, IndexError, ValueError))
        s.refused("a k that the plan does not have (2) is refused", lambda: fd_core.few_labels_draws("fast", TEST, 2, 0, "scratch"), g.GuardError)
        s.refused("a test that the plan does not have (ROSE-1 superficial) is refused", lambda: fd_core.few_labels_draws("fast", "rose1_svc", 5, 0, "scratch"), (g.GuardError, KeyError))
        s.refused("a test that the plan does not have (ROSE-1 deep) is refused", lambda: fd_core.few_labels_draws("fast", "rose1_dvc", 5, 0, "scratch"), (g.GuardError, KeyError))
        s.refused("a test that the plan does not have (Giarratano) is refused", lambda: fd_core.few_labels_draws("slow", "giarratano", 1, 0, "scratch"), (g.GuardError, KeyError))
        s.refused("a variant of the second experiment ('base') is refused", lambda: fd_core.few_labels_draws("base", TEST, 1, 0, "scratch"), g.GuardError)
        s.refused("a start that the plan does not have (the earlier simulator's network, `kreitner`) is refused", lambda: fd_core.few_labels_draws("slow", TEST, 5, 0, "kreitner"), g.GuardError)
        s.refused("a reading with no label of a network from scratch is refused", lambda: fd_core.zero_shot(TEST, "scratch"), g.GuardError)
        s.refused("a reading with no label on a test that the plan does not have is refused", lambda: fd_core.zero_shot("giarratano", "U_s0"), (g.GuardError, KeyError))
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
            plan["draw_ids"][TEST]["1"][1] = [sid]
            write_addendum(plan)
            for init in ("scratch", "U_s0"):
                s.refused(f"{what} planted as the draw of a cell is refused before any training ({'from scratch' if init == 'scratch' else 'from a saved network'})",
                          lambda x=sid, i=init: fd_core.few_labels_draws("slow", TEST, 1, 1, i, source=Planted(x)), g.GuardError)
        write_addendum(real_plan)
        s.refused("images that are not the draw the addendum lists are refused", lambda: fd_core.few_labels_draws("slow", TEST, 1, 1, "scratch", source=Planted("10302")), g.GuardError)
        # (d) a saved network that is not the addendum's
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["U_s1"]["sha256"] = "0" * 64
        write_addendum(plan)
        s.refused("a saved network with another SHA-256 than the addendum's is refused", lambda: fd_core.few_labels_draws("slow", TEST, 1, 2, "U_s1"), g.GuardError)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["null_s0"]["sha256"] = real_plan["starts"][TEST]["U_s0"]["sha256"]
        write_addendum(plan)
        s.refused("a network of the null set that is named by the SHA-256 of a network of U is refused", lambda: fd_core.few_labels_draws("fast", TEST, 5, 0, "null_s0"), g.GuardError)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["null_s0"]["file"] = real_plan["starts"][TEST]["U_s0"]["file"]
        write_addendum(plan)
        s.refused("a start of the null set whose FILE is a network of U is refused (the SHA-256 is not the addendum's)", lambda: fd_core.few_labels_draws("fast", TEST, 5, 0, "null_s0"), g.GuardError)
        # (e) a reading with no label that is not its record's
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["U_s2"]["zero_threshold"] = 0.5
        write_addendum(plan)
        s.refused("a reading with no label at another threshold than its record's is refused", lambda: fd_core.zero_shot(TEST, "U_s2"), g.GuardError)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["U_s0"]["record"] = real_plan["starts"][TEST]["U_s1"]["record"]  # both records have the threshold 0.1
        write_addendum(plan)
        s.refused("a reading with no label held against the record of ANOTHER training of the same set is refused (the record names another file)", lambda: fd_core.zero_shot(TEST, "U_s0"), g.GuardError)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["earlier_s0"]["record"] = real_plan["starts"][TEST]["earlier_s1"]["record"]  # both have the threshold 0.5 and name no file
        write_addendum(plan)
        s.refused("a reading with no label that does not give the scores of its record again is refused (the earlier set's first network against its second network's record)",
                  lambda: fd_core.zero_shot(TEST, "earlier_s0"), g.GuardError)
        write_addendum(real_plan)
        # (f) the test part, in the process that has the harness and PyTorch loaded
        for test in ("octa500_3m", "rose1_svc", "giarratano"):
            s.refused(f"the harness's own loader of the test part of {test} is refused", lambda t=test: ex.real(t, "test"), g.GuardError)
        s.check("no training was started by any refusal", calls["fit"] == 0, str(calls["fit"]))
        s.check("no record was written by any refusal", not list(fd_paths.RUNS.glob("*.json")))
        train.fit = fit
        ok = s.save()

        w = Section("weights")
        plan = real_plan
        pic = g.load_part(TEST, "train")[:1]  # one real TRAINING picture; its label is not used
        outs = {}
        for name, st in plan["starts"][TEST].items():
            path, note = fd_core._weights(plan, fd_core.REAL, TEST, name, "unet")
            model = models.build("unet")
            state = torch.load(path, map_location="cpu", weights_only=True)
            missing = model.load_state_dict(state, strict=True)
            outs[name] = (state, train.predict(model, pic)[0], path, note)
            w.check(f"`{name}`: the file loads into the harness's U-Net with every key ({models.count_parameters(model)} parameters) and has the addendum's SHA-256; set {st['set']}, seed {st['seed']}",
                    models.count_parameters(model) == 118305 and not missing.missing_keys and not missing.unexpected_keys and str(path) == st["file"]
                    and note["sha256"] == st["sha256"] and note["pretraining_seed"] == st["seed"] and note["training"] == st["training"] and note["set"] == st["set"])
        closest = None
        for a, b in itertools.combinations(outs, 2):
            (sa, oa, pa, _), (sb, ob, pb, _) = outs[a], outs[b]
            n_diff = sum(not torch.equal(sa[k], sb[k]) for k in sa)
            biggest = float(abs(oa - ob).max())
            closest = min(closest or (biggest, a, b), (biggest, a, b))
            w.check(f"`{a}` and `{b}` are two files and two networks ({n_diff} of {len(sa)} tensors differ; outputs on one real training picture differ by up to {biggest:.3f})",
                    pa != pb and set(sa) == set(sb) and n_diff > len(sa) // 2 and biggest > 0.01)
        w.check(f"28 pairs of the eight networks compared; the two that are nearest on that picture: {closest[1]} and {closest[2]} ({closest[0]:.3f})", len(list(itertools.combinations(outs, 2))) == 28)
        ok = w.save() and ok
        return 0 if ok else 1
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
