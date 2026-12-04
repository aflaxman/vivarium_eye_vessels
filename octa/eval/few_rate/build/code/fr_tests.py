"""The planted tests of the second few-label experiment.

    python -I -B fr_tests.py [SECTION ...]        (no section: the four that need no addendum of the experiment)

This process loads no PyTorch. What needs it runs in a child (fr_tests_torch.py, fd_run_one.py), which takes the lock
of the stage and waits for a machine without another PyTorch process, like a training.

  guards     the guards (the first test's fd_guards.py, unchanged) refuse what they must: the test parts through the
             harness's loader, test files through the function that opens pictures (before the file is touched),
             the rules on the images of a run one by one (a validation image trained on, a test image on either
             side, ...); `python -O` does not switch them off; what loading the training and validation parts opens
  copies     which files of this folder are the first test's files byte for byte (fd_guards.py, fd_tables.py,
             fd_machine.py), the diff of every changed copy (logs/diff_*.txt), and that the harness's files are
             the ones the first test's records were made with
  tables     the table maker on a hand-made set of records (and hand-made records of a 'first test' beside them):
             means, per-draw differences, readings, shares, statements and the verdict against numbers worked out by hand
  refusals   in a root of its own with a TEST addendum, NO training: the real function refuses a record under
             another addendum, a cell, variant, test, start or draw that the plan does not have, a validation image
             and a test image among the trained, a scored picture trained on under another name, a saved network
             that is not the addendum's; the queue refuses to start without an addendum and beside a foreign record
  --- these two need the addendum of the experiment (they are run after it is fixed) ---
  plan       the plan block of addendum.md against the first test's plan, the saved networks and the first test's
             records; the variants; the jobs and their order; the queue's dry run
  reproduce  the three planted cells (variant base: the first test's constants) are made in the real folder by the
             job script the queue uses, and each must be the first test's record again, number for number

Results: tests_out/results.json (one entry per check; per section the SHA-256 of the code it ran on), and the exit
status. The queue of the experiment starts only if every section holds on the code as it is.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
sys.dont_write_bytecode = True

import fd_machine  # noqa: E402
import fd_plan  # noqa: E402

OUT = fd_paths.TESTS_OUT
RESULTS: list[dict] = []
SECTION = {"name": ""}
NICE = ["nice", "-n", "15"]
PY = [str(fd_paths.PY), "-I", "-B"]
NO_ADDENDUM_NEEDED = ("guards", "copies", "tables", "refusals")
AFTER_ADDENDUM = ("plan", "reproduce")
UNCHANGED = ("fd_guards.py", "fd_tables.py", "fd_machine.py")
CHANGED = ("fd_paths.py", "fd_plan.py", "fd_core.py", "fd_run_one.py", "fd_queue.py")


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"section": SECTION["name"], "test": name, "holds": bool(ok), "result": detail})
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fresh(name: str) -> Path:
    root = OUT / name
    if root.exists():
        shutil.rmtree(root)
    (root / "runs").mkdir(parents=True)
    (root / "logs").mkdir()
    return root


def child(cmd: list[str], root: Path, env: dict | None = None, timeout: float = 7200.0, prefix: list[str] | None = None) -> subprocess.CompletedProcess:
    full = dict(os.environ, FEW_RATE_ROOT=str(root), PYTHONDONTWRITEBYTECODE="1", **(env or {}))
    return subprocess.run([*(NICE if prefix is None else prefix), *PY, *cmd], env=full, capture_output=True, text=True, timeout=timeout)


def wrap(plan: dict, note: str) -> str:
    return f"# TEST ADDENDUM ({note}); nothing of the experiment\n\n{fd_plan.BEGIN}\n```json\n{json.dumps(plan, indent=1)}\n```\n{fd_plan.END}\n"


# ---------------------------------------------------------------------------------------------------------------- guards
def section_guards() -> None:
    """The first test's section of the same name (eval/few_dev/code/fd_tests.py, section_guards), run on this folder's copy of fd_guards.py."""
    import fd_guards as guards
    import datasets
    import paths

    opened: list[str] = []
    original = datasets._grey

    def logging_grey(path):  # noqa: ANN001, ANN202
        opened.append(os.path.realpath(os.fspath(path)))
        return original(path)

    logging_grey.__name__, logging_grey.__module__ = original.__name__, original.__module__
    datasets._grey = logging_grey  # below the guard: it records what is REALLY opened
    guards.install()
    check("the guard is the file of this folder and is installed on both doors of the harness", Path(guards.__file__).resolve() == fd_paths.HERE / "fd_guards.py" and guards.installed()
          and datasets._grey.__wrapped__ is logging_grey and datasets.load.__wrapped__.__module__ == "datasets", "datasets.load and datasets._grey are wrapped in this process")
    for test in guards.TESTS:
        for call, what in ((lambda t=test: datasets.load(t, "test"), "datasets.load"), (lambda t=test: guards.load_part(t, "test"), "fd_guards.load_part")):
            try:
                call()
                check(f"refused: the TEST part of {test} through {what}", False, "NOT REFUSED")
            except guards.GuardError as exc:
                check(f"refused: the TEST part of {test} through {what}", "TEST parts are kept" in str(exc) or "only the training and validation parts" in str(exc), str(exc)[:90])
    for other in ("rose2", "octa500_6m", "rose1_svc_dvc", "rose1_svc_thick"):
        try:
            datasets.load(other, "train")
            check(f"refused: the set {other}, which is no part of this experiment", False, "NOT REFUSED")
        except guards.GuardError as exc:
            check(f"refused: the set {other}, which is no part of this experiment", True, str(exc)[:70])
    try:
        datasets.load_rose_o_faz("test")
        check("refused: the loader of ROSE-O", False, "NOT REFUSED")
    except guards.GuardError:
        check("refused: the loader of ROSE-O", True, "")
    check("no file was opened by any of the refused calls", opened == [], f"{len(opened)} files opened")

    link = OUT / "guards_link_to_a_test_folder"
    if link.is_symlink():
        link.unlink()
    OUT.mkdir(parents=True, exist_ok=True)
    os.symlink(paths.ROSE1 / "SVC" / "test", link)  # a link is made; its target is neither listed nor opened
    refused = [
        paths.ROSE1 / "SVC" / "test" / "img" / "01.tif", paths.ROSE1 / "DVC" / "test" / "gt" / "09.tif", paths.ROSE1 / "SVC" / "test" / "thin_gt" / "05.tif",
        paths.ROSE1 / "SVC" / "train" / "img" / "31.tif", paths.ROSE1 / "SVC_DVC" / "train" / "img" / "01.png", paths.ROSE1 / "SVC" / "train" / "01.tif",
        paths.ROSE2 / "train" / "original" / "1.png", paths.ROSE2 / "test" / "gt" / "1.png", paths.ROSE_O / "test" / "img" / "IVC" / "1.png",
        paths.RESTRICTED / "_sheets" / "_test_part_do_not_open" / "rose1_test_01_05_08.png", paths.RESTRICTED / "_sheets" / "eval" / "x.png",
        paths.GIARRATANO / "original_images" / "31.tif", paths.GIARRATANO / "original_images" / "55.tif", paths.GIARRATANO / "segmented_images" / "40.png",
        paths.GIARRATANO / "original_images" / "031.tif", paths.GIARRATANO / "README.txt",
        paths.OCTA500_3M / "test" / "image" / "10451.bmp", paths.OCTA500_3M / "test" / "label" / "10500.bmp", paths.OCTA500_3M / "train" / "image" / "10451.bmp",
        paths.OCTA500_3M / "val" / "label" / "10500.bmp", paths.OCTA500_3M / "val" / "image" / "10301.bmp", paths.OCTA500_3M / "test" / "image" / "10301.bmp",
        paths.OCTA500_6M / "train" / "image" / "10001.bmp", link / "img" / "01.tif",
    ]
    allowed = [
        paths.ROSE1 / "SVC" / "train" / "img" / "01.tif", paths.ROSE1 / "DVC" / "train" / "gt" / "30.tif", paths.ROSE1 / "SVC" / "train" / "thin_gt" / "26.tif",
        paths.GIARRATANO / "original_images" / "1.tif", paths.GIARRATANO / "segmented_images" / "30.png",
        paths.OCTA500_3M / "train" / "image" / "10301.bmp", paths.OCTA500_3M / "val" / "label" / "10450.bmp", OUT / "a_synthetic_picture.png",
    ]
    calls: list = []
    stub = guards.guard_opener(lambda path: calls.append(path))
    bad = []
    for path in refused:
        try:
            stub(path)
            bad.append(str(path))
        except guards.GuardError:
            pass
    check(f"refused before the file is touched: {len(refused)} paths of test parts and of sets outside the experiment (a link into a test folder among them)",
          not bad and calls == [], f"not refused: {bad}; the opener was called {len(calls)} times")
    for path in allowed:
        stub(path)
    check(f"let through: {len(allowed)} paths of training and validation parts and one outside the real sets", calls == allowed, f"the opener was called {len(calls)} times")
    link.unlink()

    import numpy as np

    rng = np.random.default_rng(1)

    def sample(sid: str, group: str | None = None, image=None):  # noqa: ANN001, ANN202
        return SimpleNamespace(sid=sid, group=group or f"unit-{sid}", image=rng.random((8, 8)).astype(np.float32) if image is None else image)

    split = {"train": ["a1", "a2", "a3"], "val": ["b1", "b2"], "test": ["c1"]}
    a1, a2, b1, b2, c1 = sample("a1"), sample("a2"), sample("b1"), sample("b2"), sample("c1")
    got = guards.check_run(split, [a1, a2], [b1, b2])
    check("an honest run passes and names its images", got == {"trained_on": ["a1", "a2"], "scored_ids": ["b1", "b2"]}, str(got))
    cases = [
        ("a TEST image trained on", [a1, c1], [b1, b2], "TEST image would be trained on"),
        ("a VALIDATION image trained on", [a1, b1], [b1, b2], "VALIDATION image would be trained on"),
        ("a trained image that is of no part", [a1, sample("zz")], [b1, b2], "not of the training part"),
        ("a trained image scored", [a1, a2], [b1, b2, a1], "would be scored that was trained on"),
        ("a TEST image scored", [a1], [b1, b2, c1], "TEST image would be scored"),
        ("fewer images scored than the validation part", [a1], [b1], "not exactly the validation part"),
        ("the validation part scored in another order", [a1], [b2, b1], "not exactly the validation part"),
        ("an image of the training part scored beside the validation part", [a1], [b1, b2, a2], "not exactly the validation part"),
        ("a scored image of a unit that was trained on", [a1], [b1, sample("b2", group="unit-a1")], "of a unit"),
        ("a scored picture that is a trained picture under another name", [a1], [b1, sample("b2", image=a1.image.copy())], "pixel for pixel"),
        ("an image drawn twice", [a1, a1], [b1, b2], "drawn twice"),
        ("nothing to train on", [], [b1, b2], "nothing to train on"),
    ]
    for what, trained, scored, expected in cases:
        try:
            guards.check_run(split, trained, scored)
            check(f"refused: {what}", False, "NOT REFUSED")
        except guards.GuardError as exc:
            check(f"refused: {what}", expected in str(exc), str(exc)[:100])

    keep = datasets.SPLITS["giarratano"]["val"]
    datasets.SPLITS["giarratano"]["val"] = keep + ["31"]
    try:
        guards.check_splits()
        check("refused: a split of the harness that is not the one this stage was written for", False, "NOT REFUSED")
    except guards.GuardError as exc:
        check("refused: a split of the harness that is not the one this stage was written for", True, str(exc)[:90])
    datasets.SPLITS["giarratano"]["val"] = keep
    guards.check_splits()

    n = {}
    for test in ("rose1_svc", "giarratano"):  # the two tests of this experiment
        for part in guards.PARTS:
            n[f"{test}/{part}"] = [s.sid for s in guards.load_part(test, part)] == guards.sids(test, part)
    test_numbers = {"giarratano": set(guards.frozen_numbers("giarratano", "test"))}
    in_test = [p for p in opened if "/test/" in p or "_test_" in p or (p.startswith(os.path.realpath(paths.GIARRATANO)) and Path(p).stem in test_numbers["giarratano"])]
    check("loading the training and validation parts of the two tests of this experiment gives exactly the images of the splits", all(n.values()), f"{len(n)} parts")
    check("and opens no file of a test part (every file the harness really opened was recorded below the guard)", len(opened) > 0 and not in_test,
          f"{len(opened)} files opened; in a test folder or with a test number: {len(in_test)}")

    got = subprocess.run([*NICE, str(fd_paths.PY), "-I", "-B", "-O", "-c",
                          f"import sys; sys.path.insert(0, {str(fd_paths.HERE)!r}); import fd_guards; fd_guards.install(); import datasets; assert False, 'asserts are on'; "
                          "datasets.load('rose1_svc', 'test'); print('LOADED')"], capture_output=True, text=True)
    check("python -O (which removes assert statements) does not switch the guards off", got.returncode != 0 and "GuardError" in got.stderr and "LOADED" not in got.stdout,
          f"exit {got.returncode}; {got.stderr.strip().splitlines()[-1][:110] if got.stderr.strip() else ''}")


# ---------------------------------------------------------------------------------------------------------------- copies
def section_copies() -> None:
    kept = fd_paths.HERE / "first_test_originals"
    for f in UNCHANGED + CHANGED:
        check(f"the kept original of {f} is the first test's file as it lies there now", sha(kept / f) == sha(fd_paths.FIRST_CODE / f), sha(kept / f)[:16])
    for f in UNCHANGED:
        check(f"{f} of this folder is the first test's file, byte for byte", sha(fd_paths.HERE / f) == sha(fd_paths.FIRST_CODE / f), sha(fd_paths.HERE / f))
    (fd_paths.REAL_ROOT / "logs").mkdir(exist_ok=True)
    for f in CHANGED:
        a, b = (kept / f).read_text().splitlines(keepends=True), (fd_paths.HERE / f).read_text().splitlines(keepends=True)
        diff = list(difflib.unified_diff(a, b, f"eval/few_dev/code/{f}", f"eval/few_rate/build/code/{f}", n=2))
        (fd_paths.REAL_ROOT / "logs" / f"diff_{f.removesuffix('.py')}.txt").write_text("".join(diff))
        minus = sum(1 for line in diff if line.startswith("-") and not line.startswith("---"))
        plus = sum(1 for line in diff if line.startswith("+") and not line.startswith("+++"))
        check(f"{f} is a changed copy, and its changes are written down line by line", minus + plus > 0, f"{minus} lines of the first test's file removed or changed, {plus} lines added: logs/diff_{f.removesuffix('.py')}.txt")
    first = json.loads(sorted(fd_paths.FIRST_RUNS.glob("fewdev__rose1_svc__unet__k20__d0__scratch.json"))[0].read_text())
    now = fd_plan.code_hashes()["harness"]
    check("the harness's files (train, datasets, metrics, models, experiments, paths) are the ones the first test's records were made with", first["code_sha256"]["harness"] == now,
          "; ".join(f"{k} {v[:10]}" for k, v in now.items()))
    check("the guards that the first test's records were made with are this folder's fd_guards.py", first["code_sha256"]["few_dev"]["fd_guards.py"] == sha(fd_paths.HERE / "fd_guards.py"), "")
    import fd_tables as rule  # noqa: PLC0415  the unchanged copy: its rule functions on the first addendum's own example values

    check("the rule functions of the first test read as its addendum says (one sign, mean above spread, floor, wider grid)",
          rule.read_cell([-0.018, -0.018, -0.018], [-0.018, -0.018, -0.018], 0.01, 3)[0] == "down" and rule.read_cell([-0.006, -0.007, -0.005], [-0.006, -0.007, -0.005], 0.01, 3)[0] == "nothing"
          and rule.read_cell([0.02, 0.03, -0.001], [0.02, 0.03, 0.001], 0.01, 3)[0] == "nothing" and rule.read_cell([0.02, 0.03, 0.025], [0.02, -0.03, 0.025], 0.01, 3)[0] == "nothing"
          and rule.read_cell([0.02, 0.03], [0.02, 0.03], 0.01, 3)[0] == "incomplete" and rule.carried(["up", "up"]) == "carried, up" and rule.carried(["up", "nothing"]) == "at one k only"
          and rule.carried(["up", "down"]).startswith("no"), "six cells and three sequences")


# ---------------------------------------------------------------------------------------------------------------- tables
def hand_plan() -> dict:
    v = {"base": {"what": "b", "steps_factor": 1, "lr_scratch": 0.002, "lr_pretrained": 0.0003}, "rate": {"what": "r", "steps_factor": 1, "lr_scratch": None, "lr_pretrained": 0.002},
         "long": {"what": "l", "steps_factor": 4, "lr_scratch": 0.002, "lr_pretrained": 0.0003}, "slow": {"what": "s", "steps_factor": 1, "lr_scratch": 0.0003, "lr_pretrained": None}}
    pre = ["nullcurves", "kreitner", "g1_units_svc"]
    return {"first_addendum_sha256": "f" * 64, "tests": ["giarratano"], "inits": {"giarratano": ["scratch"] + pre}, "draws": [0, 1, 2], "net": "unet", "steps": {"1": 20, "20": 40},
            "window_px": 64, "batch": 4, "lr_scratch": 0.002, "lr_finetune": 0.0003, "seed_base": 100, "threads": 1, "pretraining_seed": 0, "variants": v,
            "blocks": [{"name": "k20", "test": "giarratano", "k": 20, "cells": [["base", "scratch"]] + [["rate", i] for i in pre] + [["slow", "scratch"]]},
                       {"name": "k20 long", "test": "giarratano", "k": 20, "cells": [["long", "scratch"]] + [["long", i] for i in pre]},
                       {"name": "k1", "test": "giarratano", "k": 1, "cells": [["base", "scratch"]] + [["rate", i] for i in pre]}],
            "planted": [["base", "giarratano", 20, 0, "kreitner"]], "primary": {"giarratano": "dice"}, "scored_ids": {"giarratano": ["22", "23"]},
            "draw_ids": {"giarratano": {"1": [["1"], ["2"], ["3"]], "20": [["1", "2"], ["2", "3"], ["1", "3"]]}},
            "weights_sha256": {"giarratano": {i: i[0] * 64 for i in pre}}, "floors": {"giarratano": 0.01}, "pair_floors": {}, "well_above": {"giarratano": 0.04}, "chance_of_a_cell": 0.211}


def hand_record(plan: dict, sha_: str, variant: str | None, init: str, k: int, draw: int, score: float, wide: float | None = None, fit: float = 0.8, loss: float = 0.5) -> dict:
    """A record as fr_tables reads it; variant None makes a record of the 'first test' (its constants, its stage, its addendum)."""
    def summary(v: float) -> dict:
        return {"dice": {"mean": v, "sd": 0.01}, "pred_fraction": {"mean": 0.2, "sd": 0.0}, "label_fraction": {"mean": 0.21, "sd": 0.0}}

    ids = plan["draw_ids"]["giarratano"][str(k)][draw]
    if variant is None:
        steps, lr = plan["steps"][str(k)], (plan["lr_scratch"] if init == "scratch" else plan["lr_finetune"])
    else:
        steps, lr = fd_plan.numbers(plan, variant, k, init)
    rows = [{"sid": s, "dice": score} for s in plan["scored_ids"]["giarratano"]]
    rec = {"test_set": "giarratano", "init": init, "k": k, "draw": draw, "scored_ids": plan["scored_ids"]["giarratano"], "per_image": rows, "train_ids": ids, "trained_on": ids,
           "steps": steps, "crop": 64, "batch": 4, "lr": lr, "seed": 100 + draw, "threads": 1, "init_weights": None if init == "scratch" else {"sha256": plan["weights_sha256"]["giarratano"][init]},
           "select_score": fit, "loss_first": 1.0, "loss_last": loss, "threshold": 0.5, "threshold_at_end_of_grid": False, "n_train": k, "n_select": k, "n_test": 2, "parameters": 1, "primary": "dice",
           "summary": summary(score), "wider_grid": {"threshold": 0.5, "threshold_at_end_of_grid": False, "summary": summary(score if wide is None else wide), "per_image": rows},
           "output_check": {"ceiling": False, "pictures_with_nothing_marked": 0, "highest_output": 0.99, "mean_share_of_pixels_at_the_highest_output": 1e-6}, "train_time_s": 1.0,
           "code_sha256": {"x": "y"}}
    if variant is None:
        rec.update(stage="few_labels_dev", addendum_sha256=plan["first_addendum_sha256"], name=f"fewdev__giarratano__unet__k{k}__d{draw}__{init}")
    else:
        rec.update(stage="few_labels_rate", variant=variant, addendum_sha256=sha_, losses=[loss] * steps, loss_by_twentieth=[loss] * 20,
                   name=fd_plan.record_name({"variant": variant, "test": "giarratano", "k": k, "draw": draw, "init": init}))
    return rec


def section_tables() -> None:
    root = fresh("tables")
    first_root = root / "first"
    (first_root / "runs").mkdir(parents=True)
    plan = hand_plan()
    (root / "addendum.md").write_text(wrap(plan, "hand-made records for the table maker"))
    sha_ = sha(root / "addendum.md")
    # validation scores per draw, worked out by hand below (k = 20 unless said)
    first = {"scratch": [0.760, 0.762, 0.761], "nullcurves": [0.748, 0.750, 0.750], "kreitner": [0.756, 0.755, 0.756], "g1_units_svc": [0.750, 0.751, 0.749]}
    rate = {"nullcurves": [0.762, 0.765, 0.762], "kreitner": [0.775, 0.778, 0.776], "g1_units_svc": [0.775, 0.778, 0.776]}
    rate_wide = {"g1_units_svc": [0.775, 0.755, 0.776]}
    long_ = {"scratch": [0.770, 0.772, 0.771], "nullcurves": [0.758, 0.759, 0.760], "kreitner": [0.771, 0.770, 0.772], "g1_units_svc": [0.740, 0.742, 0.741]}
    slow = [0.700, 0.705, 0.702]
    first1 = {"scratch": [0.70, 0.72, 0.71], "nullcurves": [0.75, 0.76, 0.755], "kreitner": [0.71, 0.73, 0.72], "g1_units_svc": [0.70, 0.72, 0.71]}
    rate1 = {"nullcurves": [0.69, 0.70, 0.695], "kreitner": [0.72, 0.74, 0.73], "g1_units_svc": [0.705, 0.715, 0.712]}
    fits_first = {"scratch": 0.80, "nullcurves": 0.79, "kreitner": 0.795, "g1_units_svc": 0.78}  # every first-test start lower on its training images than scratch
    recs, firsts = [], []
    for d in range(3):
        for init, vals in first.items():
            firsts.append(hand_record(plan, sha_, None, init, 20, d, vals[d], fit=fits_first[init], loss=0.5 if init == "scratch" else 0.52))
        for init, vals in first1.items():
            firsts.append(hand_record(plan, sha_, None, init, 1, d, vals[d]))
        recs.append(hand_record(plan, sha_, "base", "scratch", 20, d, first["scratch"][d], fit=0.80, loss=0.5 if d < 2 else 0.4999))  # draw 2: NOT the first test's record again
        recs.append(hand_record(plan, sha_, "base", "scratch", 1, d, first1["scratch"][d]))
        for init, vals in rate.items():
            recs.append(hand_record(plan, sha_, "rate", init, 20, d, vals[d], wide=rate_wide.get(init, vals)[d], fit=0.81 if init != "nullcurves" else (0.79 if d < 2 else 0.81), loss=0.49))
        for init, vals in rate1.items():
            recs.append(hand_record(plan, sha_, "rate", init, 1, d, vals[d]))
        for init, vals in long_.items():
            recs.append(hand_record(plan, sha_, "long", init, 20, d, vals[d], fit=0.83 if init in ("scratch", "kreitner") else 0.82, loss=0.45 if init == "scratch" else 0.46))
        recs.append(hand_record(plan, sha_, "slow", "scratch", 20, d, slow[d], fit=0.7, loss=0.6))
    recs.append(hand_record(plan, sha_, "base", "kreitner", 20, 0, first["kreitner"][0], fit=fits_first["kreitner"], loss=0.52))  # the planted cell: identical
    for r in recs:
        (root / "runs" / f"{r['name']}.json").write_text(json.dumps(r))
    for r in firsts:
        (first_root / "runs" / f"{r['name']}.json").write_text(json.dumps(r))
    foreign = hand_record(plan, "e" * 64, "rate", "kreitner", 20, 0, 0.99)
    foreign["name"] += "_x"
    (root / "runs" / "fewrate__foreign.json").write_text(json.dumps(foreign))
    other = hand_record(plan, sha_, None, "kreitner", 20, 0, 0.5)
    other["addendum_sha256"] = "a" * 64
    (first_root / "runs" / "fewdev__other_addendum.json").write_text(json.dumps(other))
    got = child([str(fd_paths.HERE / "fr_tables.py")], root, env={"FEW_RATE_FIRST": str(first_root)})
    check("the table maker runs on the hand-made records and writes both files", got.returncode == 0 and (root / "results.md").exists() and (root / "results.json").exists(), got.stdout.strip()[-160:] + got.stderr.strip()[-300:])
    if not (root / "results.json").exists():
        return
    doc = json.loads((root / "results.json").read_text())
    k20 = next(b for b in doc["blocks"] if b["k"] == 20)
    k1 = next(b for b in doc["blocks"] if b["k"] == 1)
    ts = {(r["variant"], r["a"]): r for r in k20["to_scratch"]}
    ts1 = {(r["variant"], r["a"]): r for r in k1["to_scratch"]}

    def close(x: float, y: float) -> bool:
        return abs(x - y) < 1e-9

    check("records: 40 of this experiment used (40 jobs planned), the one of another addendum listed and not used; 24 of the first test read, the one of another addendum left out",
          doc["jobs_with_a_record"] == 40 == doc["jobs_planned"] and len(doc["records_not_used"]) == 1 and "another addendum" in doc["records_not_used"][0] and doc["first_records_read"] == 24
          and doc["first_records_of_another_addendum"] == 1, f"{doc['jobs_with_a_record']} used; not used: {doc['records_not_used']}; first test: {doc['first_records_read']} read")
    r = ts[("first", "nullcurves")]  # 0.748-0.760, 0.750-0.762, 0.750-0.761 = -0.012, -0.012, -0.011
    check("first test, null set minus scratch at k = 20: -0.012 / -0.012 / -0.011, mean -0.01167, reads down", close(r["mean"], -0.035 / 3) and r["reading"] == "down" and not r["between_experiments"],
          f"{r['mean']:+.5f} {r['reading']}")
    r = ts[("first", "kreitner")]  # -0.004, -0.007, -0.005: mean -0.00533, under the floor
    check("first test, earlier simulator minus scratch: mean -0.00533, nothing (under the floor)", close(r["mean"], -0.016 / 3) and r["reading"] == "nothing" and "floor" in r["why"], f"{r['mean']:+.5f} {r['reading']} ({r['why']})")
    r = ts[("rate", "nullcurves")]  # 0.762-0.760, 0.765-0.762, 0.762-0.761 = +0.002, +0.003, +0.001: mean +0.002, under the floor
    check("RATE, null set minus base scratch: +0.002 / +0.003 / +0.001, nothing (under the floor); formed inside this experiment", close(r["mean"], 0.002) and r["reading"] == "nothing" and "floor" in r["why"], f"{r['mean']:+.5f} {r['reading']}")
    r = ts[("rate", "kreitner")]  # +0.015, +0.016, +0.015: mean 0.01533 > sd 0.00058, above the floor
    check("RATE, earlier simulator minus base scratch: +0.015 / +0.016 / +0.015, reads up", close(r["mean"], 0.046 / 3) and r["reading"] == "up", f"{r['mean']:+.5f} {r['reading']}")
    r = ts[("rate", "g1_units_svc")]  # the same on the harness grid, but +0.015 / -0.007 / +0.015 on the wider grid
    check("RATE, a start whose gain does not hold with the wider grid: nothing", r["reading"] == "nothing" and "wider grid" in r["why"], f"{r['reading']} ({r['why']})")
    r = ts[("long", "nullcurves")]  # 0.758-0.770, 0.759-0.772, 0.760-0.771 = -0.012, -0.013, -0.011
    check("LONG, null set minus LONG scratch: -0.012 / -0.013 / -0.011, reads down; lower on its training images in every draw (0.82 against 0.83)",
          close(r["mean"], -0.012) and r["reading"] == "down" and r["fit_lower_in_every_draw"] and close(r["fit_mean"], -0.01) and r["loss_higher_in_every_draw"], f"{r['mean']:+.5f} {r['reading']} fit {r['fit_mean']:+.3f}")
    r = ts[("long", "kreitner")]  # +0.001, -0.002, +0.001: mixed
    check("LONG, earlier simulator: mixed signs, nothing; not lower on its training images (0.83 against 0.83)", r["reading"] == "nothing" and not r["fit_lower_in_every_draw"], f"{r['reading']} ({r['why']})")
    r = ts[("equal_low_rate", "nullcurves")]  # first 0.748,0.750,0.750 minus slow 0.700,0.705,0.702 = +0.048, +0.045, +0.048
    check("† the first test's start minus SLOW scratch (both 0.0003): +0.048 / +0.045 / +0.048, marked as formed between the experiments", close(r["mean"], 0.141 / 3) and r["between_experiments"] and r["reading"] == "up",
          f"{r['mean']:+.5f} {r['reading']}")
    eff = {(e["variant"], e["init"]): e for e in k20["effects"]}
    r = eff[("slow", "scratch")]  # 0.700-0.760, 0.705-0.762, 0.702-0.761 = -0.060, -0.057, -0.059
    check("SLOW minus base, from scratch: -0.060 / -0.057 / -0.059, reads down, inside this experiment", close(r["mean"], -0.176 / 3) and r["reading"] == "down" and not r["between_experiments"], f"{r['mean']:+.5f} {r['reading']}")
    r = eff[("long", "scratch")]  # +0.010 each
    check("LONG minus base, from scratch: +0.010 in every draw, reads up (the mean is on the floor, not under it)", close(r["mean"], 0.010) and r["reading"] == "up", f"{r['mean']:+.5f} {r['reading']}")
    r = eff[("rate", "nullcurves")]  # 0.762-0.748, 0.765-0.750, 0.762-0.750 = +0.014, +0.015, +0.012
    check("† RATE minus the first test's run of the same start: +0.014 / +0.015 / +0.012, marked", close(r["mean"], 0.041 / 3) and r["between_experiments"] and r["reading"] == "up", f"{r['mean']:+.5f}")
    st = {s["init"]: s for s in k20["statements"]}
    v = st["nullcurves"]["variants"]
    check("statement, null set: RATE 'no difference shown; the cost that the first test read is not read', LONG 'still below and still fits worse'; the variants do NOT agree",
          "no difference" in v["rate"]["statement"] and "not read under this variant" in v["rate"]["statement"] and "has not taken the handicap out" in v["long"]["statement"]
          and st["nullcurves"]["variants_agree"] is False, f"{v['rate']['statement'][:50]} | {v['long']['statement'][:50]}")
    check("share of the first test's deficit that is gone, null set: RATE 1 - 0.002 / -0.01167 = 117 %, LONG 1 - (-0.012 / -0.01167) = -3 %",
          close(v["rate"]["share_of_the_first_tests_deficit_that_is_gone"], 1 + 0.002 / (0.035 / 3)) and close(v["long"]["share_of_the_first_tests_deficit_that_is_gone"], 1 - 0.012 / (0.035 / 3)),
          f"{v['rate']['share_of_the_first_tests_deficit_that_is_gone']:.3f}, {v['long']['share_of_the_first_tests_deficit_that_is_gone']:.3f}")
    v = st["g1_units_svc"]["variants"]  # long: 0.740-0.770 ... = -0.030 each: down; fit 0.82 against 0.83: lower in every draw
    check("statement, a start that reads down under LONG and is lower on its training images: 'has not taken the handicap out'", v["long"]["reading"] == "down" and "has not taken the handicap out" in v["long"]["statement"], v["long"]["statement"][:70])
    v = st["kreitner"]["variants"]
    check("statement, earlier simulator: RATE 'HELPS', LONG 'no difference'; no share where... the first test's differences are all negative, so a share is formed (388 %)",
          v["rate"]["statement"].startswith("HELPS") and "no difference" in v["long"]["statement"] and close(v["rate"]["share_of_the_first_tests_deficit_that_is_gone"], 1 + (0.046 / 3) / (0.016 / 3)),
          f"{v['rate']['share_of_the_first_tests_deficit_that_is_gone']:.3f}")
    h = k20["handicap"]
    check("the verdict: (a) SLOW reads down, (b) three of three starts mended under RATE: THE HANDICAP WAS REAL", h["a"] is True and h["b"] is True and h["starts_mended"] == 3 and h["verdict"].startswith("THE HANDICAP WAS REAL"),
          f"{h['verdict'][:40]}; {h['starts_mended']} of {h['n_starts']}")
    rep = {(r["init"], r["draw"]): r for r in k20["reproduced"]}
    check("base cells: identical to the first test's record in draws 0 and 1, DIFFERENT in draw 2 (a last loss was planted), and the planted start cell identical",
          rep[("scratch", 0)]["identical"] is True and rep[("scratch", 1)]["identical"] is True and rep[("scratch", 2)]["identical"] is False and rep[("scratch", 2)]["fields_that_differ"] == ["loss_last"]
          and rep[("kreitner", 0)]["identical"] is True, str({k: v["identical"] for k, v in rep.items()}))
    r = ts1[("rate", "nullcurves")]  # 0.69-0.70, 0.70-0.72, 0.695-0.71 = -0.010, -0.020, -0.015
    check("k = 1, RATE, null set minus base scratch: -0.010 / -0.020 / -0.015, reads down", close(r["mean"], -0.015) and r["reading"] == "down", f"{r['mean']:+.5f} {r['reading']}")
    e1 = {(e["variant"], e["init"]): e for e in k1["effects"]}
    r = e1[("rate", "nullcurves")]  # 0.69-0.75, 0.70-0.76, 0.695-0.755 = -0.060 each
    check("k = 1, † RATE minus the first test's run of the null set: -0.060 in every draw, reads down (the low rate protected)", close(r["mean"], -0.06) and r["reading"] == "down", f"{r['mean']:+.5f} {r['reading']}")
    over = {(o["kind"], o["variant"], o["a"], o["b"]): o for o in doc["over_k"]}
    check("over k under RATE: earlier simulator minus scratch carried up (k = 1 and 20 both up); null set at one k only; LONG has one k: nothing can be carried",
          over[("to_scratch", "rate", "kreitner", "scratch")]["over_k"] == "carried, up" and over[("to_scratch", "rate", "nullcurves", "scratch")]["over_k"] == "at one k only"
          and "one k only" in over[("to_scratch", "long", "kreitner", "scratch")]["over_k"],
          f"{over[('to_scratch', 'rate', 'kreitner', 'scratch')]['over_k']}; {over[('to_scratch', 'rate', 'nullcurves', 'scratch')]['over_k']}; {over[('to_scratch', 'long', 'kreitner', 'scratch')]['over_k']}")
    pairs = {(p["variant"], p["a"], p["b"]): p for p in k20["pairs"]}
    r = pairs[("rate", "kreitner", "nullcurves")]  # 0.775-0.762, 0.778-0.765, 0.776-0.762 = +0.013, +0.013, +0.014
    check("pairs under RATE: earlier simulator minus null set +0.013 / +0.013 / +0.014, reads up", close(r["mean"], 0.040 / 3) and r["reading"] == "up", f"{r['mean']:+.5f} {r['reading']}")
    use = {(u["variant"], u["init"]): u["reading"] for u in doc["use_of_labels"]}
    check("rule 7: the earlier simulator under RATE reads up at k = 20: 'speaks for better use of labels'; the null set does not", use[("rate", "kreitner")].startswith("speaks for better use of labels")
          and use[("rate", "nullcurves")].startswith("no more than a saving"), use[("rate", "kreitner")][:60])
    md = (root / "results.md").read_text()
    check("the markdown names the first test's column, marks numbers formed between the experiments with a dagger, and says what is identical",
          "FIRST TEST" in md and "†" in md and "IDENTICAL" in md and "DIFFERENT" in md and "THE HANDICAP WAS REAL" in md and "THE TWO VARIANTS DO NOT AGREE" in md, f"{len(md.splitlines())} lines")


# ---------------------------------------------------------------------------------------------------------------- refusals
def section_refusals() -> None:
    import fr_make_addendum  # noqa: PLC0415

    root = fresh("refusals")
    plan = fr_make_addendum.build_plan()
    plan["draw_ids"]["giarratano"]["1"] = [["22"], ["31"], plan["draw_ids"]["giarratano"]["1"][2]]  # planted: a validation region and a test identifier as draws
    plan["weights_sha256"]["rose1_svc"]["nullcurves"] = "0" * 64  # planted: not the saved network's SHA-256
    (root / "addendum.md").write_text(wrap(plan, "the real plan with three plants: two draws of Giarratano k = 1 and one SHA-256"))
    out = root / "refusals.json"
    got = child([str(fd_paths.HERE / "fr_tests_torch.py"), "refusals", str(out)], root)
    (root / "refusals.out").write_text(got.stdout + "\n--- stderr ---\n" + got.stderr)
    if not out.exists():
        check("refusals: the test process ended in order", False, f"exit {got.returncode}; {got.stderr.strip()[-300:]}")
    else:
        doc = json.loads(out.read_text())
        for c in doc["checks"]:
            check(c["test"], c["holds"], c["result"])
        check("refusals: the test process ended in order", got.returncode == 0, f"exit {got.returncode}; started {doc['started_utc']}, ended {doc['ended_utc']} UTC; waited {doc['waited_s']} s for the machine")
    # the queue: no addendum; a record of another addendum
    empty = fresh("queue_no_addendum")
    got = child([str(fd_paths.HERE / "fd_queue.py"), "--dry-run"], empty)
    check("the queue does not start without an addendum", got.returncode == 2 and "NOT STARTED" in got.stdout, got.stdout.strip()[:110])
    got = child([str(fd_paths.HERE / "fd_run_one.py"), "few", "--variant", "base", "--test", "rose1_svc", "--k", "20", "--draw", "0", "--init", "scratch"], empty)
    check("a job does not run without an addendum (and does not load PyTorch)", got.returncode == 2 and "NOT RUN" in got.stdout, got.stdout.strip()[:110])
    beside = fresh("queue_foreign_record")
    (beside / "addendum.md").write_text(wrap(fr_make_addendum.build_plan(), "the real plan, for the queue's refusal"))
    name = fd_plan.record_name({"variant": "base", "test": "rose1_svc", "k": 20, "draw": 0, "init": "scratch"})
    (beside / "runs" / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": "0" * 64}))
    for args in (["--dry-run"], []):
        got = child([str(fd_paths.HERE / "fd_queue.py"), *args], beside)
        check(f"the queue does not start beside a record of another addendum ({' '.join(args) or 'a real start'})", got.returncode == 2 and "another addendum" in got.stdout, got.stdout.strip()[:120])
    (beside / "runs" / f"{name}.json").unlink()
    got = child([str(fd_paths.HERE / "fd_queue.py"), "--dry-run"], beside)
    lines = [ln for ln in got.stdout.splitlines() if "to run" in ln]
    check("the queue's dry run of the plan: 83 jobs, the three planted cells first, then ROSE-1 superficial k = 20", got.returncode == 0 and len(lines) == 83 and "base__rose1_svc__unet__k20__d0__scratch" in lines[0]
          and "base__rose1_svc__unet__k20__d0__g1s_units_svc" in lines[1] and "base__giarratano__unet__k1__d0__kreitner" in lines[2] and "rate__rose1_svc__unet__k20__d0__nullcurves" in lines[3],
          f"{len(lines)} jobs; first: {lines[0].split()[-1] if lines else ''}")


# ---------------------------------------------------------------------------------------------------------------- plan
def section_plan() -> None:
    import fr_make_addendum  # noqa: PLC0415
    import fr_tables  # noqa: PLC0415

    plan, sha_ = fd_plan.load(fd_paths.REAL_ROOT / "addendum.md")
    first, first_sha = fr_make_addendum.first_plan()
    check("the plan block of the addendum is what the generator makes from the first test's plan block", plan == json.loads(json.dumps(fr_make_addendum.build_plan())), f"addendum {sha_[:16]}")
    check("it names the first test's addendum as it lies there", plan["first_addendum_sha256"] == first_sha == sha(fd_paths.FIRST_ADDENDUM), first_sha[:16])
    same = all(plan[key][t] == first[key][t] for key in ("inits", "scored_ids", "weights_sha256", "floors", "well_above", "primary") for t in plan["tests"])
    same = same and all(plan["draw_ids"][t][k] == first["draw_ids"][t][k] for t in plan["tests"] for k in plan["steps"]) and plan["draws"] == first["draws"]
    same = same and all(plan[key] == first[key] for key in ("net", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "pretraining_seed"))
    same = same and all(plan["steps"][k] == first["steps"][k] for k in plan["steps"])
    check("starts, scored images, draws, saved networks, floors and every base number are the first test's", same, f"tests {plan['tests']}, k {sorted(plan['steps'])}")
    v = plan["variants"]
    check("the variants are what the addendum says: base (1, 0.002, 0.0003), RATE (1, -, 0.002), LONG (4, 0.002, 0.0003), SLOW (1, 0.0003, -)",
          [(v[n]["steps_factor"], v[n]["lr_scratch"], v[n]["lr_pretrained"]) for n in ("base", "rate", "long", "slow")] == [(1, 0.002, 0.0003), (1, None, 0.002), (4, 0.002, 0.0003), (1, 0.0003, None)], "")
    check("steps and rates of the cells: RATE k = 20 from a start 1,000 at 0.002; LONG k = 20 4,000 at 0.0003 and 0.002 from scratch; SLOW 1,000 at 0.0003; RATE k = 1 500 at 0.002",
          fd_plan.numbers(plan, "rate", 20, "kreitner") == (1000, 0.002) and fd_plan.numbers(plan, "long", 20, "kreitner") == (4000, 0.0003) and fd_plan.numbers(plan, "long", 20, "scratch") == (4000, 0.002)
          and fd_plan.numbers(plan, "slow", 20, "scratch") == (1000, 0.0003) and fd_plan.numbers(plan, "rate", 1, "kreitner") == (500, 0.002) and fd_plan.numbers(plan, "base", 20, "kreitner") == (1000, 0.0003), "")
    import paths  # noqa: PLC0415  the harness's; no PyTorch

    bad = []
    for t in plan["tests"]:
        for i in plan["inits"][t][1:]:
            f = paths.WEIGHTS / f"{i}__{t}__unet__s0.pt"
            if not f.exists() or sha(f) != plan["weights_sha256"][t][i]:
                bad.append(f.name)
    check("the eight saved networks exist and have the SHA-256 the addendum names", not bad, f"wrong or missing: {bad}")
    jobs = fd_plan.jobs(plan)
    names = [j["name"] for j in jobs]
    by_variant = {n: sum(j["variant"] == n for j in jobs) for n in fd_plan.VARIANTS}
    check("83 jobs, no name twice: base 14, RATE 48, LONG 15, SLOW 6", len(jobs) == 83 == len(set(names)) and by_variant == {"base": 14, "rate": 48, "long": 15, "slow": 6}, str(by_variant))
    order = list(dict.fromkeys(j["block"] for j in jobs))
    check("the order of the blocks: planted, ROSE-1 k = 20, Giarratano k = 20, LONG, ROSE-1 k = 1, Giarratano k = 1", order == ["planted"] + [b["name"] for b in plan["blocks"]]
          and [(b["test"], b["k"]) for b in plan["blocks"]] == [("rose1_svc", 20), ("giarratano", 20), ("rose1_svc", 20), ("rose1_svc", 1), ("giarratano", 1)], str(order))
    mine, firsts, others, note = fr_tables.load_records(fd_paths.REAL_RUNS, fd_paths.FIRST_RUNS, plan, sha_)
    need = {(j["test"], j["k"], j["draw"], i) for j in jobs for i in (j["init"], "scratch")}
    missing = sorted(n for n in need if n not in firsts)
    check("the first test has, with its own constants and these very images, every cell that stands beside a cell of this plan", not missing and note["first_records_read"] == 60,
          f"{note['first_records_read']} records of the first test read (2 tests x 2 k x 3 draws x 5 starts); missing: {missing[:3]}")
    got = subprocess.run([*NICE, *PY, str(fd_paths.HERE / "fd_queue.py"), "--dry-run"], capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    check("the queue's dry run in the real folder lists the 83 jobs under this addendum", got.returncode == 0 and f"83 jobs" in got.stdout and sha_ in got.stdout, got.stdout.strip().splitlines()[-1][:120] if got.stdout.strip() else got.stderr[-200:])


# ---------------------------------------------------------------------------------------------------------------- reproduce
def listing(folder: Path) -> dict[str, tuple[int, int]]:
    return {p.name: (p.stat().st_size, p.stat().st_mtime_ns) for p in sorted(folder.iterdir())} if folder.exists() else {}


def section_reproduce() -> None:
    import fr_tables  # noqa: PLC0415
    import paths  # noqa: PLC0415

    plan, sha_ = fd_plan.load(fd_paths.REAL_ROOT / "addendum.md")
    watched = {"eval/runs": paths.RUNS, "eval/runs_dev": paths.RUNS_DEV, "eval/weights": paths.WEIGHTS, "eval/code": paths.CODE, "eval/few_dev": fd_paths.FIRST, "eval/few_dev/runs": fd_paths.FIRST_RUNS,
               "eval/few_dev/code": fd_paths.FIRST_CODE}
    before = {name: listing(folder) for name, folder in watched.items()}
    env = dict(os.environ, **fd_paths.THREAD_ENV, PYTHONDONTWRITEBYTECODE="1")
    for variant, test, k, draw, init in plan["planted"]:
        name = fd_plan.record_name({"variant": variant, "test": test, "k": k, "draw": draw, "init": init})
        what = f"{test} k = {k}, draw {draw}, {init}"
        if not (fd_paths.REAL_RUNS / f"{name}.json").exists():
            log = fd_paths.REAL_ROOT / "logs" / "jobs" / f"{name.removeprefix(fd_plan.PREFIX)}.log"
            log.parent.mkdir(parents=True, exist_ok=True)
            nice5 = ["nice", "-n", str(5 - os.nice(0))] if os.geteuid() == 0 else ["nice", "-n", "5"]  # at nice 5 like a job of the queue, whatever the level of this process
            cmd = [*nice5, *PY, str(fd_paths.HERE / "fd_run_one.py"), "few", "--variant", variant, "--test", test, "--k", str(k), "--draw", str(draw), "--init", init, "--wait", "3600"]
            with open(log, "a") as f:
                f.write(f"\n==== started by the planted tests {fd_machine.utc()} UTC ====\n")
                f.flush()
                got = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env=env, cwd=str(fd_paths.REAL_ROOT))
            check(f"planted cell {what}: the job script the queue uses ran and wrote its record", got.returncode == 0 and (fd_paths.REAL_RUNS / f"{name}.json").exists(), f"exit {got.returncode}; {log.name}")
            if got.returncode != 0:
                continue
        mine = json.loads((fd_paths.REAL_RUNS / f"{name}.json").read_text())
        theirs = json.loads((fd_paths.FIRST_RUNS / f"fewdev__{test}__unet__k{k}__d{draw}__{init}.json").read_text())
        same, worst, differ = fr_tables.same_record(mine, theirs)
        p = mine["primary"]
        check(f"planted cell {what}: the first test's record again, number for number (threshold, score on the trained images, every score of every validation image on both grids, "
              "first and last loss, the output check)", same and mine["summary"][p]["mean"] == theirs["summary"][p]["mean"],
              f"{p} {mine['summary'][p]['mean']!r} here, {theirs['summary'][p]['mean']!r} in the first test; largest difference of a score {worst}; fields that differ: {differ}")
        steps = plan["steps"][str(k)]
        check(f"planted cell {what}: the record holds the loss of every step, and it is the harness's (the last 50 give loss_last, the first 20 loss_first, to the rounding of the stored list)",
              len(mine["losses"]) == steps == mine["steps"] and abs(sum(mine["losses"][-50:]) / 50 - mine["loss_last"]) < 1e-6 and abs(sum(mine["losses"][:20]) / 20 - mine["loss_first"]) < 1e-6
              and len(mine["loss_by_twentieth"]) == 20, f"{len(mine['losses'])} losses; last 50: {sum(mine['losses'][-50:]) / 50:.6f}, loss_last {mine['loss_last']:.6f}")
        check(f"planted cell {what}: made under this addendum, by the code as it is, in the real folder, with no network kept",
              mine["addendum_sha256"] == sha_ and mine["code_sha256"] == fd_plan.code_hashes() and mine["strict"] is True and mine["fine_tuned_weights_kept"] is False and mine["variant"] == "base"
              and fr_tables.check_record(mine, plan) is None, f"lr {mine['lr']}, steps {mine['steps']}, seed {mine['seed']}")
    after = {name: listing(folder) for name, folder in watched.items()}
    for name in watched:
        if name == "eval/few_dev":  # its verifier may be at work beside or in it: only names that this stage could have made are looked for
            new = sorted(set(after[name]) - set(before[name]))
            check("nothing of this stage appeared in the first test's folder", not [n for n in new if "few_rate" in n or n.startswith("fewrate")], f"new entries there, not of this stage: {new}")
        else:
            check(f"nothing written into {name}", before[name] == after[name], f"{len(after[name])} entries, unchanged in name, size and time")
    pts = sorted(str(p) for p in fd_paths.REAL_ROOT.rglob("*.pt")) + sorted(str(p) for p in fd_paths.REAL_ROOT.rglob("*.npy")) + sorted(str(p) for p in fd_paths.REAL_ROOT.rglob("*.npz"))
    check("no network and no array is on disk in the folder of this experiment", not pts, f"{len(pts)} weight or array files under {fd_paths.REAL_ROOT}")


SECTIONS = {"guards": section_guards, "copies": section_copies, "tables": section_tables, "refusals": section_refusals, "plan": section_plan, "reproduce": section_reproduce}


def main() -> int:
    wanted = sys.argv[1:] or list(NO_ADDENDUM_NEEDED)
    unknown = [s for s in wanted if s not in SECTIONS]
    if unknown:
        print(f"unknown sections {unknown}; known: {list(SECTIONS)}")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "results.json"
    doc = json.loads(path.read_text()) if path.exists() else {"sections": {}}
    for name in wanted:
        SECTION["name"] = name
        print(f"\n=== {name} ({fd_machine.utc()} UTC) ===", flush=True)
        started = fd_machine.utc()
        n0 = len(RESULTS)
        try:
            SECTIONS[name]()
        except Exception as exc:  # noqa: BLE001
            import traceback

            traceback.print_exc()
            check(f"{name}: the section ran to its end", False, f"{type(exc).__name__}: {str(exc)[:300]}")
        doc["sections"][name] = {"started_utc": started, "ended_utc": fd_machine.utc(), "code_sha256": fd_plan.code_hashes(), "checks": RESULTS[n0:],
                                 "other_code_sha256": {f: sha(fd_paths.HERE / f) for f in ("fr_tables.py", "fd_tables.py", "fd_queue.py", "fr_tests.py", "fr_tests_torch.py", "fr_make_addendum.py")}}
        path.write_text(json.dumps(doc, indent=1))
    failed = [c for c in RESULTS if not c["holds"]]
    print(f"\n{fd_machine.utc()} UTC: {len(RESULTS) - len(failed)} of {len(RESULTS)} checks hold in {len(wanted)} sections" + (f"; FAILED: {[c['test'][:70] for c in failed]}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
