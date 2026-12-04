"""The 17 saved networks of the plan read by the checker on the validation parts, and planted refusals. ONE process.

    python -I -B v_zero.py --out FILE        (the other arguments of the queue are accepted and ignored)

Part 1 (no training): each saved network is loaded by the file name that its tag and seed give, its SHA-256 held
against the addendum, and read on the validation part of its test with the checker's own Dice at the threshold of its
development record (eval/runs_dev: a run on simulated pictures alone). The rows must be that record's rows. For the
four sets with two trainings the two files are compared tensor by tensor.
Part 2 (no training): the colleague's own function few_labels_equal(), from the byte copy of the modules, in a root
of the checker's (out/their_root, with a byte copy of the addendum), is asked for things it must refuse BEFORE any
training: cells, variants, k, draws, tests and starts that the plan does not have; and, in a second root whose
addendum is a copy with one SHA-256 of a saved network changed, a start whose file is then 'not the one the addendum
names'. The harness's training function is replaced, for the time of these calls, by one that raises if it is called.
The checker's watch stands behind everything: an open or a listing of a test part would be refused and counted.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

ROOT = vc.OUT / "their_root"
os.environ["FEW_EQUAL_ROOT"] = str(ROOT)
sys.path.insert(0, str(vc.THEIRS))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
import fd_machine  # noqa: E402


def say(msg: str) -> None:
    print(f"{vc.utc()} {msg}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--wait", type=float, default=1800.0)
    for a in ("--variant", "--test", "--k", "--draw", "--init"):
        ap.add_argument(a, default=None)
    args = ap.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    if not (ROOT / "addendum.md").exists():
        shutil.copyfile(vc.BUILD / "addendum.md", ROOT / "addendum.md")
    assert vc.sha256(ROOT / "addendum.md") == vc.ADDENDUM_SHA
    lock = fd_machine.TorchLock("zero readings and planted refusals")
    if not lock.acquire(timeout_s=args.wait, say=say):
        return 75
    try:
        free, _ = fd_machine.wait_until_free("zero readings and planted refusals", say=say, timeout_s=args.wait)
        if not free:
            return 75
        watch = vc.Watch().install()
        import fd_core  # noqa: PLC0415  (the colleague's module, byte copy; installs the first test's guards; loads PyTorch)
        import fd_guards  # noqa: PLC0415
        import models  # noqa: PLC0415
        import numpy as np  # noqa: PLC0415
        import torch  # noqa: PLC0415
        import train  # noqa: PLC0415

        plan = vc.plan_of(vc.BUILD / "addendum.md")
        out: dict = {"written_utc": vc.utc(), "readings": {}, "two_trainings": {}, "refusals": []}

        # ---- part 1
        for test in vc.TESTS:
            val = fd_guards.load_part(test, "val")
            assert [s.sid for s in val] == vc.SPLIT[test]["val"]
            for start, (tag, seed, training) in vc.STARTS[test].items():
                path = vc.weights_file(test, start)
                sha = vc.sha256(path)
                dev = json.loads((vc.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json").read_text())
                model = models.build("unet")
                state = torch.load(path, map_location="cpu", weights_only=True)
                missing = model.load_state_dict(state)
                n_par = sum(p.numel() for p in model.parameters())
                if dev.get("weights_from_run") is None:  # the record was made in the process that trained the network: its weights were in channels_last
                    model = model.to(memory_format=torch.channels_last)
                probs = train.predict(model, val)
                thr = dev["threshold"]
                rows = []
                for p, s in zip(probs, val):
                    pred, target = p >= thr, s.target.astype(bool)
                    if s.valid is not None:
                        pred, target = pred & s.valid, target & s.valid
                    a, b, both = int(np.count_nonzero(pred)), int(np.count_nonzero(target)), int(np.count_nonzero(pred & target))
                    rows.append(1.0 if a + b == 0 else 2.0 * both / (a + b))
                dev_rows = {r["sid"]: r["dice"] for r in dev["per_image"]}
                worst = max(abs(x - dev_rows[s.sid]) for x, s in zip(rows, val))
                theirs = json.loads((vc.RUNS / f"fewequal__zero__{test}__unet__{start}.json").read_text())
                worst_theirs = max(abs(x - r["dice"]) for x, r in zip(rows, theirs["per_image"]))
                out["readings"][f"{test}|{start}"] = {
                    "file": path.name, "sha256_is_the_addendums": sha == plan["starts"][test][start]["sha256"], "keys": str(missing), "parameters": n_par, "threshold": thr,
                    "dice": float(np.mean(rows)), "largest_difference_to_its_development_record": worst, "largest_difference_to_the_colleagues_reading": worst_theirs,
                    "development_record": {"stage": dev.get("stage"), "train_source": dev.get("train_source"), "steps": dev.get("steps"), "lr": dev.get("lr"), "seed": dev.get("seed"),
                                           "weights_from_run": dev.get("weights_from_run")}}
            for name, members in vc.SETS[test].items():
                if len(members) == 2:
                    a = torch.load(vc.weights_file(test, members[0]), map_location="cpu", weights_only=True)
                    b = torch.load(vc.weights_file(test, members[1]), map_location="cpu", weights_only=True)
                    out["two_trainings"][f"{test}|{name}"] = {"tensors": len(a), "tensors_that_differ": sum(not torch.equal(a[k], b[k]) for k in a), "same_keys": list(a) == list(b),
                                                              "largest_difference_of_a_weight": float(max((a[k].float() - b[k].float()).abs().max() for k in a))}

        # ---- part 2: planted refusals through the colleague's function (no training may start)
        def no_training(*a, **k):  # noqa: ANN002, ANN003, ANN202
            raise RuntimeError("TRAINING WAS STARTED by a call that had to be refused")

        real_run = train.run_and_score
        train.run_and_score = no_training
        n_records_before = len(list((ROOT / "runs").glob("*.json"))) if (ROOT / "runs").exists() else 0

        def attempt(what: str, fn) -> None:  # noqa: ANN001
            try:
                fn()
                got = "ALLOWED"
            except fd_guards.GuardError as exc:
                got = "refused by a guard: " + str(exc)[:110]
            except RuntimeError as exc:
                got = "NOT REFUSED: " + str(exc)[:110]
            except Exception as exc:  # noqa: BLE001
                got = f"{type(exc).__name__}: {str(exc)[:110]}"
            out["refusals"].append({"planted": what, "result": got, "holds": got.startswith("refused by a guard")})

        f = fd_core.few_labels_equal
        attempt("a variant that the plan does not have (base)", lambda: f("base", "octa500_3m", 1, 0, "scratch"))
        attempt("k = 2", lambda: f("fast", "octa500_3m", 2, 0, "scratch"))
        attempt("k = 10", lambda: f("slow", "octa500_3m", 10, 0, "kreitner"))
        attempt("draw 3", lambda: f("fast", "octa500_3m", 1, 3, "scratch"))
        attempt("draw 7", lambda: f("slow", "octa500_3m", 5, 7, "g1lumen_units_inner"))
        attempt("the test rose1_dvc", lambda: f("fast", "rose1_dvc", 5, 0, "scratch"))
        attempt("a test outside the experiment (octa500_6m)", lambda: f("fast", "octa500_6m", 5, 0, "scratch"))
        attempt("a start of another test (g1lumen_units_inner on ROSE-1 superficial)", lambda: f("fast", "rose1_svc", 5, 0, "g1lumen_units_inner"))
        attempt("a start that the plan does not have (r2_units_all_svc on OCTA-500)", lambda: f("fast", "octa500_3m", 5, 0, "r2_units_all_svc"))
        attempt("a third training (kreitner seed 2 named kreitner_t3)", lambda: f("fast", "octa500_3m", 1, 0, "kreitner_t3"))
        attempt("a cell that the plan does not have: ROSE-1 superficial, k = 1, 0.002, scratch", lambda: f("fast", "rose1_svc", 1, 0, "scratch"))
        attempt("a cell that the plan does not have: Giarratano, k = 20, 0.0003, scratch", lambda: f("slow", "giarratano", 20, 0, "scratch"))
        attempt("a second training on Giarratano (kreitner_t2)", lambda: f("slow", "giarratano", 5, 0, "kreitner_t2"))
        attempt("another network (frnet)", lambda: f("fast", "octa500_3m", 1, 0, "scratch", net="frnet"))
        attempt("a reading before any label of a start that the plan does not have", lambda: fd_core.zero_shot("octa500_3m", "g1s_units_svc"))
        attempt("the test part through the guarded loader", lambda: fd_guards.load_part("octa500_3m", "test"))
        # a record of another addendum in the root: refused, not pooled (planted in a root of its own, removed again)
        other = vc.OUT / "their_root_other_addendum"
        (other / "runs").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(vc.BUILD / "addendum.md", other / "addendum.md")
        name = "fewequal__fast__octa500_3m__unet__k1__d2__scratch"
        (other / "runs" / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": "0" * 64, "summary": {}}))
        # a second root whose addendum names another SHA-256 for one saved network
        text = (vc.BUILD / "addendum.md").read_text()
        good = plan["starts"]["octa500_3m"]["kreitner_t2"]["sha256"]
        changed = vc.OUT / "their_root_changed_sha"
        (changed / "runs").mkdir(parents=True, exist_ok=True)
        (changed / "addendum.md").write_text(text.replace(good, good[:-4] + ("0000" if good[-4:] != "0000" else "1111")))
        saved = (fd_paths.ROOT, fd_paths.RUNS, fd_paths.ADDENDUM, fd_paths.LOGS)
        try:
            fd_paths.ROOT, fd_paths.RUNS, fd_paths.ADDENDUM, fd_paths.LOGS = other, other / "runs", other / "addendum.md", other / "logs"
            attempt("a record that another addendum made lies in the runs folder", lambda: f("fast", "octa500_3m", 1, 2, "scratch"))
            fd_paths.ROOT, fd_paths.RUNS, fd_paths.ADDENDUM, fd_paths.LOGS = changed, changed / "runs", changed / "addendum.md", changed / "logs"
            attempt("a saved network whose SHA-256 is not the one the addendum names (kreitner_t2)", lambda: f("slow", "octa500_3m", 1, 0, "kreitner_t2"))
        finally:
            fd_paths.ROOT, fd_paths.RUNS, fd_paths.ADDENDUM, fd_paths.LOGS = saved
            train.run_and_score = real_run
        shutil.rmtree(other, ignore_errors=True)
        shutil.rmtree(changed, ignore_errors=True)
        n_records_after = len(list((ROOT / "runs").glob("*.json"))) if (ROOT / "runs").exists() else 0
        out["refusals_hold"] = [sum(r["holds"] for r in out["refusals"]), len(out["refusals"])]
        out["records_written_by_the_planted_refusals"] = n_records_after - n_records_before
        out["watch"] = watch.counts()
        r = out["readings"]
        out["identical"] = (all(v["largest_difference_to_its_development_record"] == 0.0 and v["sha256_is_the_addendums"] and v["parameters"] == 118305 for v in r.values())
                            and all(v["tensors_that_differ"] == v["tensors"] for v in out["two_trainings"].values())
                            and out["refusals_hold"][0] == out["refusals_hold"][1] and out["records_written_by_the_planted_refusals"] == 0
                            and out["watch"]["test_files"] == 0 and out["watch"]["folders_listed"] == 0)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        tmp = args.out.with_suffix(".tmp")
        tmp.write_text(json.dumps(out, indent=1))
        tmp.replace(args.out)
        say(f"readings: {len(r)} saved networks, largest difference to a development record {max(v['largest_difference_to_its_development_record'] for v in r.values()):.3g}; "
            f"two trainings: {out['two_trainings']}; refusals {out['refusals_hold']}; watch {out['watch']}; all as it must be: {out['identical']}")
        for x in out["refusals"]:
            say(("  HOLDS " if x["holds"] else "  FAILS ") + x["planted"] + " -> " + x["result"])
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
