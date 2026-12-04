"""The planted tests of the development form of the few-label test.

    python -I -B fd_tests.py [SECTION ...]        (no section: all that need no addendum of the experiment)

This process loads no PyTorch. Whatever needs it runs in a child (fd_tests_torch.py, fd_run_one.py), which takes the
lock of the stage and waits for a machine without another PyTorch process, like a training. Every section works in a
root of its own under tests_out/ (FEW_DEV_ROOT) with a TEST addendum; nothing is written into runs/ of the experiment.

  guards       the guards refuse what they must (no PyTorch): the test parts through the harness's loader, test files
               through the function that opens pictures (before the file is touched), the rules on the images of a
               run one by one; `python -O` does not switch them off; what loading the training and validation parts
               really opens
  tables       the table maker on a hand-made set of records: means, spreads, per-draw differences and readings
               against numbers worked out by hand
  queue        the queue with a stand-in child: refuses without an addendum and beside records of another addendum;
               one job at a time; resumes from its records; a line with the clock per start and end; waits while
               another process has PyTorch loaded; a job by itself gives up beside one
  harness      tiny runs on real training and validation pictures: the development form against the harness's own
               call written out again; the fields of a record; nothing written into the harness's folders
  guards_run   the real function refuses, before any training, every broken case planted on a synthetic set
  same_twice   two processes with the same draw and seed give the same record
  planted      a network 'pre-trained' on the very validation labels of a synthetic set shows a gain that the tables
               report; one pre-trained on noise shows none
  rehearsal    the queue with its REAL job script on a small plan of 4-step runs (real training and validation
               pictures, a root of its own): every job a record, the tables built from real records
  --- these three need the addendum of the experiment (they are run after it is fixed) ---
  real_plan    the plan block of addendum.md against the harness's draws, splits and saved networks; the queue's dry run
  zero         the zero-shot reading of every start gives its development record again (a copy of the real plan)
  pilot        four cells with the plan's own sizes give the harness's pilot records again, per image

Results: tests_out/results.json (one entry per check: test, result, holds; per section the SHA-256 of the code it
ran on), and the exit status. The queue of the experiment starts only if every section holds on the code as it is.
"""
from __future__ import annotations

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
NO_ADDENDUM_NEEDED = ("guards", "tables", "queue", "harness", "guards_run", "same_twice", "planted", "rehearsal")
AFTER_ADDENDUM = ("real_plan", "zero", "pilot")


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"section": SECTION["name"], "test": name, "holds": bool(ok), "result": detail})
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def fresh(name: str) -> Path:
    root = OUT / name
    if root.exists():
        shutil.rmtree(root)
    (root / "runs").mkdir(parents=True)
    (root / "logs").mkdir()
    return root


def child(cmd: list[str], root: Path, env: dict | None = None, timeout: float = 7200.0, prefix: list[str] | None = None) -> subprocess.CompletedProcess:
    full = dict(os.environ, FEW_DEV_ROOT=str(root), PYTHONDONTWRITEBYTECODE="1", **(env or {}))
    return subprocess.run([*(NICE if prefix is None else prefix), *PY, *cmd], env=full, capture_output=True, text=True, timeout=timeout)


def at_nice_zero() -> list[str]:
    """The prefix that starts a process at nice 0, where the experiment's queue runs (possible for root only; else the level of this process)."""
    return ["nice", "-n", str(-os.nice(0))] if os.geteuid() == 0 and os.nice(0) > 0 else []


def torch_case(case: str, root: Path) -> None:
    """Run a case of fd_tests_torch.py in its root and take its checks over."""
    out = root / f"{case}.json"
    got = child([str(fd_paths.HERE / "fd_tests_torch.py"), case, str(out)], root)
    (root / f"{case}.out").write_text(got.stdout + "\n--- stderr ---\n" + got.stderr)
    if not out.exists():
        check(f"{case}: the test process ended in order", False, f"exit {got.returncode}; {got.stderr.strip()[-300:]}")
        return
    doc = json.loads(out.read_text())
    for c in doc["checks"]:
        check(c["test"], c["holds"], c["result"])
    check(f"{case}: the test process ended in order", got.returncode == 0, f"exit {got.returncode}; started {doc['started_utc']}, ended {doc['ended_utc']} UTC; waited {doc['waited_s']} s for the machine")


# ---------------------------------------------------------------------------------------------------------------- guards
def section_guards() -> None:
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
    check("the guard is installed on both doors of the harness", guards.installed() and datasets._grey.__wrapped__ is logging_grey
          and datasets.load.__wrapped__.__module__ == "datasets", "datasets.load and datasets._grey are wrapped in this process")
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

    # the rules on the images of one run, one by one, on stand-in samples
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

    # the splits are frozen: a split that moved is seen before a picture is read
    keep = datasets.SPLITS["giarratano"]["val"]
    datasets.SPLITS["giarratano"]["val"] = keep + ["31"]
    try:
        guards.check_splits()
        check("refused: a split of the harness that is not the one this stage was written for", False, "NOT REFUSED")
    except guards.GuardError as exc:
        check("refused: a split of the harness that is not the one this stage was written for", True, str(exc)[:90])
    datasets.SPLITS["giarratano"]["val"] = keep
    guards.check_splits()

    # what loading the training and validation parts REALLY opens (the record of the opener below the guard)
    n = {}
    for test in guards.TESTS:
        for part in guards.PARTS:
            n[f"{test}/{part}"] = [s.sid for s in guards.load_part(test, part)] == guards.sids(test, part)
    test_numbers = {"giarratano": set(guards.frozen_numbers("giarratano", "test")), "octa": set(guards.frozen_numbers("octa500_3m", "test"))}
    in_test = [p for p in opened if "/test/" in p or "_test_" in p
               or (p.startswith(os.path.realpath(paths.GIARRATANO)) and Path(p).stem in test_numbers["giarratano"])
               or (p.startswith(os.path.realpath(paths.OCTA500_3M)) and Path(p).stem in test_numbers["octa"])]
    check("loading the training and validation parts of the four tests gives exactly the images of the splits", all(n.values()), f"{len(n)} parts")
    check("and opens no file of a test part (every file the harness really opened was recorded below the guard)", len(opened) > 0 and not in_test,
          f"{len(opened)} files opened; in a test folder or with a test number: {len(in_test)}")

    got = subprocess.run([*NICE, str(fd_paths.PY), "-I", "-B", "-O", "-c",
                          f"import sys; sys.path.insert(0, {str(fd_paths.HERE)!r}); import fd_guards; fd_guards.install(); import datasets; assert False, 'asserts are on'; "
                          "datasets.load('rose1_svc', 'test'); print('LOADED')"], capture_output=True, text=True)
    check("python -O (which removes assert statements) does not switch the guards off", got.returncode != 0 and "GuardError" in got.stderr and "LOADED" not in got.stdout,
          f"exit {got.returncode}; {got.stderr.strip().splitlines()[-1][:110] if got.stderr.strip() else ''}")


# ---------------------------------------------------------------------------------------------------------------- tables
def hand_plan() -> dict:
    return {"tests": ["hand"], "inits": {"hand": ["scratch", "A", "B", "C", "D"]}, "ks": {"hand": [5, 1, 20]}, "draws": [0, 1, 2], "net": "unet",
            "steps": {"1": 500, "5": 600, "20": 1000}, "window_px": 64, "batch": 4, "lr_scratch": 0.002, "lr_finetune": 0.0003, "seed_base": 100, "threads": 1,
            "pretraining_seed": 0, "primary": {"hand": "dice"}, "scored_ids": {"hand": ["v1", "v2"]},
            "draw_ids": {"hand": {str(k): [[f"t{k}{d}{i}" for i in range(k)] for d in range(3)] for k in (1, 5, 20)}},
            "weights_sha256": {"hand": {i: f"sha-of-{i}" for i in "ABCD"}}, "zero_shot_threshold": {"hand": {i: 0.5 for i in "ABCD"}},
            "floors": {"hand": 0.01}, "pair_floors": {"hand|C|A": None}, "well_above": {"hand": 0.04}}


def hand_record(plan: dict, sha: str, init: str, k: int, draw: int, score: float, wide: float | None = None, ceiling: bool = False, thr: float = 0.5) -> dict:
    ids = plan["draw_ids"]["hand"][str(k)][draw]
    rows = [{"sid": "v1", "dice": score + 0.01, "cldice": 0.5, "cl_f1_t1": 0.5, "pred_fraction": 0.1, "label_fraction": 0.1},
            {"sid": "v2", "dice": score - 0.01, "cldice": 0.5, "cl_f1_t1": 0.5, "pred_fraction": 0.1, "label_fraction": 0.1}]

    def summary(v: float) -> dict:
        return {"dice": {"mean": v, "sd": 0.014, "n": 2}, "cldice": {"mean": 0.5, "sd": 0.0, "n": 2}, "cl_f1_t1": {"mean": 0.5, "sd": 0.0, "n": 2},
                "pred_fraction": {"mean": 0.1, "sd": 0.0, "n": 2}, "label_fraction": {"mean": 0.1, "sd": 0.0, "n": 2}}

    return {"name": f"fewdev__hand__unet__k{k}__d{draw}__{init}", "test_set": "hand", "stage": "few_labels_dev", "init": init, "k": k, "draw": draw, "net": "unet",
            "train_ids": ids, "trained_on": ids, "scored_ids": ["v1", "v2"], "per_image": rows, "summary": summary(score), "primary": "dice",
            "steps": plan["steps"][str(k)], "crop": 64, "batch": 4, "lr": 0.002 if init == "scratch" else 0.0003, "seed": 100 + draw, "threads": 1,
            "threshold": thr, "threshold_at_end_of_grid": thr in (0.05, 0.95), "train_time_s": 1.0, "addendum_sha256": sha,
            "init_weights": None if init == "scratch" else {"sha256": f"sha-of-{init}"}, "code_sha256": {"x": "y"},
            "output_check": {"ceiling": ceiling, "highest_output": 0.75 if ceiling else 0.99, "mean_share_of_pixels_at_the_highest_output": 0.05 if ceiling else 1e-6, "saturated_at_one": False},
            "wider_grid": {"threshold": thr, "threshold_at_end_of_grid": False, "summary": summary(score if wide is None else wide)}}


def section_tables() -> None:
    import fd_make_plan
    import fd_tables

    root = fresh("tables")
    plan = hand_plan()
    sha = fd_make_plan.write_test_addendum(root, plan, "hand-made records for the table maker")
    scores = {  # (start, k): the three draws
        ("scratch", 1): [0.70, 0.72, 0.71], ("A", 1): [0.75, 0.76, 0.77], ("B", 1): [0.71, 0.71, 0.73], ("C", 1): [0.74, 0.75, 0.76], ("D", 1): [0.80, 0.82, 0.81],
        ("scratch", 5): [0.80, 0.80, 0.80], ("A", 5): [0.803, 0.805, 0.804], ("B", 5): [0.78, 0.74, 0.70], ("C", 5): [0.83, 0.84, 0.85], ("D", 5): [0.85, 0.86, 0.87],
        ("scratch", 20): [0.85, 0.86, 0.87], ("A", 20): [0.88, 0.87, 0.94], ("B", 20): [0.86, 0.87], ("C", 20): [0.90, 0.91, 0.92], ("D", 20): [0.90, 0.91, 0.92],
    }
    wide = {("C", 5): [0.83, 0.79, 0.85]}  # with the wider grid draw 1 of C falls under scratch: the cell must read "nothing"
    for (init, k), vals in scores.items():
        for draw, v in enumerate(vals):
            w = wide.get((init, k), vals)[draw]
            rec = hand_record(plan, sha, init, k, draw, v, wide=w, ceiling=(init == "D" and k == 1 and draw == 2), thr=0.95 if (init == "B" and k == 1) else 0.5)
            (root / "runs" / f"{rec['name']}.json").write_text(json.dumps(rec))
    for init in "ABCD":
        z = {"name": f"fewdev__zero__hand__unet__{init}", "test_set": "hand", "stage": "zero_shot_dev", "init": init, "scored_ids": ["v1", "v2"], "primary": "dice",
             "per_image": [{"sid": "v1", "dice": 0.6}, {"sid": "v2", "dice": 0.6}], "threshold": 0.5, "threshold_at_end_of_grid": False, "addendum_sha256": sha,
             "summary": {"dice": {"mean": 0.6, "sd": 0.0, "n": 2}}, "code_sha256": {"x": "y"},
             "output_check": {"ceiling": False, "highest_output": 0.99, "mean_share_of_pixels_at_the_highest_output": 1e-6}}
        (root / "runs" / f"{z['name']}.json").write_text(json.dumps(z))
    # three records that must NOT be used: another addendum; a scored image that is not of the validation part; a draw that is not the addendum's
    other = hand_record(plan, "0" * 64, "A", 1, 0, 0.99)
    other["name"] = "fewdev__hand__unet__k1__d0__A_under_other_rules"
    (root / "runs" / f"{other['name']}.json").write_text(json.dumps(other))
    wrong = hand_record(plan, sha, "B", 20, 2, 0.99)
    wrong["scored_ids"] = ["v1", "t2020"]
    wrong["name"] = "fewdev__hand__unet__k20__d2__B_scored_elsewhere"
    (root / "runs" / f"{wrong['name']}.json").write_text(json.dumps(wrong))
    leak = hand_record(plan, sha, "B", 20, 2, 0.99)
    leak["trained_on"] = leak["train_ids"] = ["v1"] + leak["train_ids"][1:]
    leak["name"] = "fewdev__hand__unet__k20__d2__B_other_draw"
    (root / "runs" / f"{leak['name']}.json").write_text(json.dumps(leak))

    doc = fd_tables.build(runs=root / "runs", addendum=root / "addendum.md")
    block = doc["tests"]["hand"]
    check("records of another addendum, with other scored images or another draw are left out and named", len(doc["records_not_used"]) == 3
          and doc["jobs_with_a_record"] == 44 + 4, f"{doc['jobs_with_a_record']} used; not used: {[x.split(':')[0][-22:] for x in doc['records_not_used']]}")

    def row(kind: str, a: str, b: str, k: int) -> dict:
        return next(r for r in block[kind] if (r["a"], r["b"], r["k"]) == (a, b, k))

    def close(x: float, y: float) -> bool:
        return abs(x - y) < 5e-7

    # worked out by hand: d = a - b per draw; mean; SD with n - 1
    expected = [
        ("to_scratch", "A", "scratch", 1, [0.05, 0.04, 0.06], 0.05, 0.01, "up"),            # one sign, 0.05 > 0.01, over the floor
        ("to_scratch", "B", "scratch", 1, [0.01, -0.01, 0.02], 0.0066667, 0.0152753, "nothing"),  # the draws do not agree in sign
        ("to_scratch", "A", "scratch", 5, [0.003, 0.005, 0.004], 0.004, 0.001, "nothing"),  # one sign and above its spread, but under the floor of 0.01
        ("to_scratch", "B", "scratch", 5, [-0.02, -0.06, -0.10], -0.06, 0.04, "down"),
        ("to_scratch", "C", "scratch", 5, [0.03, 0.04, 0.05], 0.04, 0.01, "nothing"),       # up on the harness's grid, not with the wider one
        ("to_scratch", "A", "scratch", 20, [0.03, 0.01, 0.07], 0.0366667, 0.0305505, "up"),  # 0.0367 > 0.0306, and not above 0.04
        ("to_scratch", "B", "scratch", 20, [0.01, 0.01], 0.01, 0.0, "incomplete"),          # two draws only (the third record is not a cell of the plan)
        ("to_scratch", "D", "scratch", 1, [0.10, 0.10, 0.10], 0.10, 0.0, "up"),             # a run of the cell has a ceiling: marked, and read all the same
        ("pairs", "B", "A", 1, [-0.04, -0.05, -0.04], -0.0433333, 0.0057735, "down"),
        ("pairs", "B", "A", 5, [-0.023, -0.065, -0.104], -0.064, 0.0405093, "down"),
        ("pairs", "C", "A", 1, [-0.01, -0.01, -0.01], -0.01, 0.0, "not read"),              # the addendum takes this pair out
        ("pairs", "C", "B", 1, [0.03, 0.04, 0.03], 0.0333333, 0.0057735, "up"),
    ]
    for kind, a, b, k, ds, m, s, reading in expected:
        r = row(kind, a, b, k)
        ok = all(close(x, y) for x, y in zip(r["per_draw"], ds)) and len(r["per_draw"]) == len(ds) and close(r["mean"], m) and close(r["sd"], s) and r["reading"] == reading
        check(f"table by hand: {a} minus {b}, k = {k}: per-draw differences, mean, SD and reading", ok,
              f"expected {ds}, mean {m}, SD {s}, '{reading}'; table: {[round(x, 4) for x in r['per_draw']]}, {r['mean']:.7f}, {r['sd']:.7f}, '{r['reading']}'"
              + (f" ({r['why']})" if r["why"] else ""))
    cell = next(r for r in block["scores"] if (r["init"], r["k"]) == ("A", 1))
    check("table by hand: mean and SD over the draws of a start (A, k = 1: 0.75, 0.76, 0.77)", close(cell["mean"], 0.76) and close(cell["sd"], 0.01) and cell["n"] == 3,
          f"{cell['mean']:.6f} ± {cell['sd']:.6f}")
    cell = next(r for r in block["scores"] if (r["init"], r["k"]) == ("B", 1))
    check("table by hand: thresholds at an end of the grid are counted (B, k = 1: all three)", cell["at_end_of_grid"] == 3, f"{cell['at_end_of_grid']} of 3")
    over = {(c["a"], c["b"]): c["over_k"] for c in block["to_scratch_carried"] + block["pairs_carried"]}
    check("table by hand: 'carried' needs the same direction at two or more k", over[("A", "scratch")] == "carried, up" and over[("B", "A")] == "carried, down"
          and over[("B", "scratch")] == "at one k only" and over[("C", "scratch")] == "carried, up" and over[("D", "scratch")] == "carried, up",
          f"A-scratch: {over[('A', 'scratch')]}; B-A: {over[('B', 'A')]}; B-scratch: {over[('B', 'scratch')]}; C-scratch: {over[('C', 'scratch')]}")
    use = {u["init"]: u["reading"] for u in block["use_of_labels"]}
    check("table by hand: better use of labels only for a gain that remains at the largest k or is well above a point or two",
          use["A"].startswith("speaks for better use of labels") and "k = 20" in use["A"] and "[1]" in use["A"] and use["B"].startswith("no more than a saving"),
          f"A: {use['A'][:80]}; B: {use['B'][:50]}")
    check("table by hand: a ceiling is named with its run and marked in its cells, and the cells are read all the same", any("CEILING: D, k = 1, draw 2" in f for f in block["flags"])
          and row("to_scratch", "D", "scratch", 1)["runs_with_a_ceiling"] == 1 and row("pairs", "D", "A", 1)["runs_with_a_ceiling"] == 1 and row("pairs", "B", "A", 1)["runs_with_a_ceiling"] == 0
          and "^c1" in fd_tables.markdown(doc, plan), str(block["flags"]))
    text = fd_tables.markdown(doc, plan)
    (root / "results.md").write_text(text)
    (root / "results.json").write_text(json.dumps(doc, indent=1))
    check("the tables are written as text: one block per test and no number across tests", text.count("\n## ") == 1 and "+0.050 ± 0.010 (+0.050 / +0.040 / +0.060) → **up**" in text,
          f"{len(text.splitlines())} lines; {root / 'results.md'}")
    # the rule of one cell, by itself
    cases = [([0.02, 0.03, 0.04], 0.01, "up"), ([-0.02, -0.03, -0.04], 0.01, "down"), ([0.02, 0.03, -0.001], 0.01, "nothing"), ([0.001, 0.002, 0.003], 0.01, "nothing"),
             ([0.01, 0.05, 0.12], 0.01, "up"), ([0.01, 0.01, 0.20], 0.01, "nothing"), ([0.04, 0.05, 0.06], 0.066, "nothing")]
    check("the rule of one cell on seven cases worked out by hand", all(fd_tables.one_grid(ds, f) == want for ds, f, want in cases),
          str([(ds, fd_tables.one_grid(ds, f)) for ds, f, _ in cases]))


# ---------------------------------------------------------------------------------------------------------------- queue
def queue_plan() -> dict:
    plan = hand_plan()
    plan["inits"]["hand"] = ["scratch", "A"]
    plan["ks"]["hand"] = [5, 1]
    plan["draws"] = [0, 1]
    return plan


def run_queue(root: Path, *args: str, env: dict | None = None, timeout: float = 600.0) -> subprocess.CompletedProcess:
    # the queue of the tests runs at nice 0 like the experiment's (its stand-in jobs sleep and use no processor), so its jobs must come out at nice 5
    return child([str(fd_paths.HERE / "fd_queue.py"), "--child", str(fd_paths.HERE / "fd_test_child.py"), "--no-group-weight", *args], root, env=env, timeout=timeout,
                 prefix=at_nice_zero())


def section_queue() -> None:
    import fd_make_plan

    root = fresh("queue")
    got = run_queue(root)
    check("the queue refuses to start without an addendum", got.returncode == 2 and "NOT STARTED" in got.stdout and "no addendum" in got.stdout
          and not list((root / "runs").glob("*.json")), got.stdout.strip()[:120])
    got = subprocess.run([*NICE, *PY, str(fd_paths.HERE / "fd_run_one.py"), "few", "--test", "giarratano", "--k", "5", "--draw", "0", "--init", "scratch", "--wait", "5"],
                         env=dict(os.environ, FEW_DEV_ROOT=str(root)), capture_output=True, text=True)
    check("a job by itself refuses to run without an addendum (nothing is trained, PyTorch is not loaded)", got.returncode == 2 and "NOT RUN" in got.stdout and "no addendum" in got.stdout,
          got.stdout.strip()[:130])
    plan = queue_plan()
    sha = fd_make_plan.write_test_addendum(root, plan, "the queue with a stand-in child")
    n_jobs = len(fd_plan.jobs(plan))
    (root / "runs" / "fewdev__hand__unet__k5__d0__A.json").write_text(json.dumps({"name": "x", "addendum_sha256": "1" * 64}))
    got = run_queue(root)
    check("the queue refuses to start beside a record that another addendum made", got.returncode == 2 and "another addendum" in got.stdout, got.stdout.strip()[:120])
    (root / "runs" / "fewdev__hand__unet__k5__d0__A.json").unlink()

    got = run_queue(root, "--dry-run")
    lines = [x for x in got.stdout.splitlines() if "to run" in x or "done  " in x]
    order = [x.split()[-1] for x in lines]
    want = ["zero__hand__unet__A", "hand__unet__k5__d0__scratch", "hand__unet__k5__d0__A", "hand__unet__k5__d1__scratch", "hand__unet__k5__d1__A",
            "hand__unet__k1__d0__scratch", "hand__unet__k1__d0__A", "hand__unet__k1__d1__scratch", "hand__unet__k1__d1__A"]
    check("the jobs come in the order of the plan: zero-shot readings, then k by k, draw by draw, the starts of a draw together", order == want and n_jobs == 9, f"{len(order)} jobs: {order[:4]} ...")

    got = run_queue(root, "--max-jobs", "3")
    first = sorted(p.name for p in (root / "runs").glob("*.json"))
    check("the queue stops after --max-jobs and leaves the rest", got.returncode == 0 and len(first) == 3 and "--max-jobs 3 reached" in got.stdout, f"{len(first)} records after the first call")
    got = run_queue(root, env={"FD_TEST_CHILD_FAIL": "none"})
    records = sorted(p.name for p in (root / "runs").glob("*.json"))
    times = [json.loads(x) for x in (root / "logs" / "child_times.jsonl").read_text().splitlines()]
    names = [t["name"] for t in times]
    check("started again, the queue runs only the jobs that have no record, each once, and ends with every record", got.returncode == 0 and len(records) == n_jobs
          and len(names) == len(set(names)) == n_jobs and got.stdout.count("skip   ") == 0 and "6 to run" in got.stdout, f"{len(records)} records, {len(names)} runs of the child")
    overlap = [(a["name"], b["name"]) for i, a in enumerate(times) for b in times[i + 1:] if a["start"] < b["end"] and b["start"] < a["end"]]
    check("never two jobs at once", not overlap, f"{len(times)} jobs, {len(overlap)} overlaps")
    queue_nice = 0 if at_nice_zero() or os.nice(0) == 0 else os.nice(0)
    check("every job ran at nice 5 (five above the queue, which runs at 0) and with one thread", all(t["nice"] == min(19, queue_nice + 5) for t in times)
          and all(t["threads"] == "1" for t in times),
          f"the queue of this test ran at nice {queue_nice}, its jobs at {sorted({t['nice'] for t in times})}; OMP_NUM_THREADS {sorted({t['threads'] for t in times})}")
    log = (root / "logs" / "queue.log").read_text().splitlines()
    starts = [x for x in log if " start  " in x]
    dones = [x for x in log if " done   " in x]
    stamped = all(len(x) > 20 and x[4] == "-" and x[13] == ":" for x in log)
    check("the log has a line with the clock for every start and every end", len(starts) == n_jobs and len(dones) == n_jobs and stamped, f"{len(starts)} starts, {len(dones)} ends, {len(log)} lines")
    jl = [json.loads(x) for x in (root / "logs" / "queue_jobs.jsonl").read_text().splitlines()]
    check("the job list of the log carries the SHA-256 of the addendum", all(j.get("addendum_sha256") == sha for j in jl if j["kind"] in ("few", "zero")), f"{sum(j['kind'] in ('few', 'zero') for j in jl)} jobs")
    check("the tables are written after every block and at the end", sum(j["kind"] == "tables" for j in jl) >= 4 and (root / "results.md").exists(), f"{sum(j['kind'] == 'tables' for j in jl)} times")
    got = run_queue(root)
    check("a third start finds nothing to do", got.returncode == 0 and "0 to run" in got.stdout and len((root / "logs" / "child_times.jsonl").read_text().splitlines()) == n_jobs, "")

    # the queue of the experiment starts only on code that the planted tests ran on (the rule itself, on hand-made results)
    import fd_queue

    now = fd_plan.code_hashes()
    good = {"sections": {s: {"ended_utc": "2026-12-04 00:00:00", "code_sha256": now, "checks": [{"test": "x", "holds": True}]} for s in fd_queue.TEST_SECTIONS}}
    cases = {"every section holds on this code": (good, True, "hold on this code")}
    one_fails = json.loads(json.dumps(good))
    one_fails["sections"]["guards"]["checks"].append({"test": "a guard that does not refuse", "holds": False})
    cases["a check that does not hold"] = (one_fails, False, "do not hold")
    one_missing = json.loads(json.dumps(good))
    del one_missing["sections"]["pilot"]
    cases["a section that was not run"] = (one_missing, False, "not run")
    stale = json.loads(json.dumps(good))
    stale["sections"]["harness"]["code_sha256"]["few_dev"]["fd_core.py"] = "0" * 64
    cases["a section that ran on other code"] = (stale, False, "has changed since")
    got = {}
    for what, (doc, want, words) in cases.items():
        (root / "planted_results.json").write_text(json.dumps(doc))
        ok, note = fd_queue.planted_tests(root / "planted_results.json")
        got[what] = ok == want and words in note
    ok, note = fd_queue.planted_tests(root / "no_such_file.json")
    got["no results at all"] = (not ok) and "no results" in note
    check("the queue of the experiment starts only if every section of the planted tests holds on the code as it is (the rule on hand-made results)", all(got.values()), str(got))
    check("the files that count as 'the code' are the six of this stage that decide a number and six of the harness",
          set(fd_plan.OWN_FILES) == {"fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py"}
          and set(fd_plan.HARNESS_FILES) == {"train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py"}
          and all((fd_paths.HERE / f).exists() for f in fd_plan.OWN_FILES) and all((fd_paths.HARNESS / f).exists() for f in fd_plan.HARNESS_FILES), "")

    # three failures in a row end the queue
    root2 = fresh("queue_failing")
    fd_make_plan.write_test_addendum(root2, plan, "the queue with a child that fails")
    got = run_queue(root2, env={"FD_TEST_CHILD_FAIL": "all", "FD_TEST_CHILD_SLEEP": "0.2"})
    check("jobs that fail are logged as FAILED and three in a row end the queue", got.returncode == 1 and got.stdout.count("FAILED") >= 3 and "failed in a row" in got.stdout,
          got.stdout.strip().splitlines()[-1][:140])

    # a second copy is not started
    root3 = fresh("queue_twice")
    fd_make_plan.write_test_addendum(root3, plan, "two copies of the queue")
    env = dict(os.environ, FEW_DEV_ROOT=str(root3), FD_TEST_CHILD_SLEEP="2.0")
    one = subprocess.Popen([*at_nice_zero(), *PY, str(fd_paths.HERE / "fd_queue.py"), "--child", str(fd_paths.HERE / "fd_test_child.py"), "--no-group-weight", "--max-jobs", "2"],
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    time.sleep(1.5)
    two = run_queue(root3)
    one.wait(timeout=120)
    check("a second copy of the queue is not started while one runs", two.returncode == 2 and "another copy of the queue is running" in two.stdout, two.stdout.strip()[:90])

    # the queue waits while another process has PyTorch loaded (a sleeper that does nothing with it)
    root4 = fresh("queue_waits")
    fd_make_plan.write_test_addendum(root4, plan, "the queue beside a process with PyTorch")
    ready = root4 / "sleeper_ready"
    sleeper = subprocess.Popen([*NICE, *PY, str(fd_paths.HERE / "fd_test_sleeper.py"), "25", str(ready), "--no-lock"], env=dict(os.environ, **fd_paths.THREAD_ENV))
    t0 = time.time()
    while not ready.exists() and time.time() - t0 < 1900 and sleeper.poll() is None:
        time.sleep(0.5)
    if not ready.exists():
        check("the queue waits while another process has PyTorch loaded", False, "the sleeper did not get PyTorch loaded (the machine was not free)")
    else:
        pid = int(ready.read_text())
        seen = [p for p, _ in fd_machine.other_torch_processes()]
        check("a process that has PyTorch loaded is seen (libtorch in its memory map)", pid in seen, f"pid {pid}; seen {seen}")
        one_job = subprocess.run([*NICE, *PY, str(fd_paths.HERE / "fd_run_one.py"), "few", "--test", "giarratano", "--k", "5", "--draw", "0", "--init", "scratch", "--wait", "4"],
                                 env=dict(os.environ, FEW_DEV_ROOT=str(root4)), capture_output=True, text=True)
        check("a job by itself does not load PyTorch beside it: it waits and gives up with status 75", one_job.returncode == 75 and "NOT RUN" in one_job.stdout,
              f"exit {one_job.returncode}; {one_job.stdout.strip().splitlines()[-1][:110] if one_job.stdout.strip() else ''}")
        got = run_queue(root4, "--max-jobs", "1")
        sleeper.wait(timeout=120)
        times = [json.loads(x) for x in (root4 / "logs" / "child_times.jsonl").read_text().splitlines()]
        log = (root4 / "logs" / "queue.log").read_text()
        check("the queue waits while another process has PyTorch loaded, says so, and goes on when it is gone", got.returncode == 0 and len(times) == 1
              and "another process has PyTorch loaded" in log and "waited" in log, "; ".join(x[20:130] for x in log.splitlines() if "wait" in x) or "no line about waiting")
        check("and its job started only after that process had ended", len(times) == 1 and times[0]["start"] >= ready.stat().st_mtime + 24.5 and pid not in [p for p, _ in fd_machine.other_torch_processes()],
              f"the sleeper had PyTorch loaded for 25 s; the job started {times[0]['start'] - ready.stat().st_mtime:.1f} s after it had loaded it")
    if sleeper.poll() is None:
        sleeper.kill()


# ---------------------------------------------------------------------------------------------------------------- tiny runs
def section_harness() -> None:
    import fd_make_plan

    root = fresh("harness")
    plan = fd_make_plan.real_plan(["giarratano", "octa500_3m"], {"giarratano": ["kreitner"], "octa500_3m": ["kreitner"]}, {"giarratano": [5], "octa500_3m": [1]}, [0, 1],
                                  steps={1: 3, 5: 3})
    fd_make_plan.write_test_addendum(root, plan, "tiny runs of 3 steps against the harness's own call")
    torch_case("harness", root)


def section_guards_run() -> None:
    torch_case("guards", fresh("guards_run"))


def section_same_twice() -> None:
    import fd_make_plan

    plan = fd_make_plan.real_plan(["giarratano", "rose1_dvc"], {"giarratano": ["kreitner"], "rose1_dvc": ["g1_units_dvc"]}, {"giarratano": [1], "rose1_dvc": [5]}, [1, 2],
                                  steps={1: 4, 5: 4})
    cells = [("giarratano", 1, 2, "scratch"), ("giarratano", 1, 2, "kreitner"), ("rose1_dvc", 5, 1, "scratch"), ("rose1_dvc", 5, 1, "g1_units_dvc")]
    roots = [fresh("same_twice_a"), fresh("same_twice_b")]
    shas = [fd_make_plan.write_test_addendum(r, plan, "the same cell in two processes (4 steps)") for r in roots]
    not_compared = {"written", "written_utc", "started_utc", "ended_utc", "wall_s", "train_time_s", "eval_time_s", "load_average", "addendum"}
    for test, k, draw, init in cells:
        recs = []
        for root in roots:
            got = child([str(fd_paths.HERE / "fd_run_one.py"), "few", "--test", test, "--k", str(k), "--draw", str(draw), "--init", init, "--wait", "3600"], root)
            path = root / "runs" / f"fewdev__{test}__unet__k{k}__d{draw}__{init}.json"
            recs.append(json.loads(path.read_text()) if path.exists() else {"missing": got.stdout[-200:] + got.stderr[-200:]})
        a, b = recs
        differ = sorted(key for key in set(a) | set(b) if key not in not_compared and a.get(key) != b.get(key))
        check(f"two processes, same draw and seed, same record: {test}, k = {k}, draw {draw}, {init}", "missing" not in a and "missing" not in b and not differ and shas[0] == shas[1],
              f"{len(set(a) - not_compared)} fields equal (threshold, every score of every image, losses, output check, wider grid, ids, hashes); only times differ"
              if not differ else f"fields that differ: {differ}; {a.get('missing', '')}")


def section_planted() -> None:
    import fd_tables

    root = fresh("planted")
    torch_case("planted", root)
    if not (root / "addendum.md").exists():
        return
    doc = fd_tables.build(runs=root / "runs", addendum=root / "addendum.md")
    plan, _ = fd_plan.load(root / "addendum.md")
    (root / "results.md").write_text(fd_tables.markdown(doc, plan))
    (root / "results.json").write_text(json.dumps(doc, indent=1))
    block = doc["tests"]["planted"]
    rows = {(r["a"], r["b"], r["k"]): r for r in block["to_scratch"] + block["pairs"]}
    ks = sorted(block["ks"])
    leak = [rows[("leak", "scratch", k)] for k in ks]
    noise = [rows[("noise", "scratch", k)] for k in ks]
    pair = [rows[("leak", "noise", k)] for k in ks]
    words = lambda rs: "; ".join(f"k = {r['k']}: {r['mean']:+.3f} ± {r['sd']:.3f} ({' / '.join(f'{d:+.3f}' for d in r['per_draw'])}) → {r['reading']}" for r in rs)  # noqa: E731
    over = {(c["a"], c["b"]): c["over_k"] for c in block["to_scratch_carried"] + block["pairs_carried"]}
    check("PLANTED LEAK: the network 'pre-trained' on the validation labels shows a gain over scratch, and the tables report it", all(r["reading"] == "up" for r in leak)
          and over[("leak", "scratch")] == "carried, up", words(leak))
    check("PLANTED NOISE: the network pre-trained on noise shows no gain over scratch in the tables", all(r["reading"] != "up" for r in noise) and "up" not in over[("noise", "scratch")], words(noise))
    check("the tables set the two against each other on the same draws: leak minus noise", all(r["reading"] == "up" for r in pair), words(pair))
    z = block["zero_shot"]
    check("the tables start from the zero-shot reading of each pre-trained network", set(z) == {"noise", "leak"} and z["leak"]["score"] > z["noise"]["score"] + 0.2,
          f"before any label: leak {z['leak']['score']:.3f}, noise {z['noise']['score']:.3f}")


def section_rehearsal() -> None:
    import fd_make_plan

    root = fresh("rehearsal")
    plan = fd_make_plan.real_plan(["giarratano", "rose1_dvc"], {"giarratano": ["kreitner"], "rose1_dvc": ["g1_units_dvc"]}, {"giarratano": [1], "rose1_dvc": [5]}, [0, 1, 2],
                                  steps={1: 4, 5: 4})
    sha = fd_make_plan.write_test_addendum(root, plan, "a rehearsal of the queue with its real job script (runs of 4 steps)")
    jobs = fd_plan.jobs(plan)
    got = child([str(fd_paths.HERE / "fd_queue.py"), "--no-group-weight"], root, timeout=3600.0)
    (root / "queue.out").write_text(got.stdout + "\n--- stderr ---\n" + got.stderr)
    records = {p.stem: json.loads(p.read_text()) for p in (root / "runs").glob("fewdev__*.json")}
    log = (root / "logs" / "queue.log").read_text() if (root / "logs" / "queue.log").exists() else ""
    check("rehearsal: the queue with its real job script runs a small plan to its end, one record per job", got.returncode == 0 and set(records) == {j["name"] for j in jobs}
          and log.count(" start  ") == len(jobs) and log.count(" done   ") == len(jobs) and "FAILED" not in log,
          f"{len(records)} records of {len(jobs)} jobs ({sum(j['kind'] == 'zero' for j in jobs)} zero-shot readings, {sum(j['kind'] == 'few' for j in jobs)} runs of 4 steps); exit {got.returncode}")
    check("rehearsal: every record carries the addendum's SHA-256, its images and the three additions", bool(records) and all(
        r["addendum_sha256"] == sha and r["scored_ids"] == plan["scored_ids"][r["test_set"]] and "output_check" in r and "threshold_at_end_of_grid" in r
        and (r["stage"] == "zero_shot_dev" or (r["wider_grid"]["threshold"] is not None and not set(r["trained_on"]) & set(r["scored_ids"]))) for r in records.values()), "")
    if not (root / "results.json").exists():
        check("rehearsal: the tables are built from the real records", False, "no results.json")
        return
    doc = json.loads((root / "results.json").read_text())
    ok = doc["jobs_with_a_record"] == len(jobs) and not doc["records_not_used"] and doc["versions_of_the_code_among_the_records"] == 1
    for test, block in doc["tests"].items():
        start = plan["inits"][test][1]
        row = block["to_scratch"][0] if block["to_scratch"] else {}
        ok = ok and start in block["zero_shot"] and all(s["n"] == 3 and s["complete"] for s in block["scores"]) and len(block["scores"]) == 2 \
            and len(row.get("per_draw", [])) == 3 and row.get("reading") in ("up", "down", "nothing")
    text = (root / "results.md").read_text()
    check("rehearsal: the tables are built from the real records: a zero-shot row, three draws per cell, a paired difference with a reading, the note on the validation parts",
          ok and text.count("\n## ") == 2 and "NOT clean for the PICTURES" in text and "‡" in text, f"{doc['jobs_with_a_record']} of {doc['jobs_planned']} jobs in the tables; {len(text.splitlines())} lines")
    check("rehearsal: no network that saw a real label was written to disk", not list(root.rglob("*.pt")), "")


# ---------------------------------------------------------------------------------------------------------------- after the addendum
def section_real_plan() -> None:
    import fd_guards as guards
    import fd_make_plan
    import datasets

    if not fd_paths.REAL_ROOT.joinpath("addendum.md").exists():
        check("the addendum of the experiment exists", False, "no addendum.md yet")
        return
    plan, sha = fd_plan.load(fd_paths.REAL_ROOT / "addendum.md")
    written = json.loads((fd_paths.EVAL / "splits.json").read_text())
    ok = all(plan["draw_ids"][t][str(k)] == [written["few_label_draws"][t][str(k)][d] for d in plan["draws"]] == [datasets.few_label_draw(t, k, d) for d in plan["draws"]]
             for t in plan["tests"] for k in plan["ks"][t])
    check("the draws of the addendum are those of eval/splits.json and of datasets.few_label_draw", ok, f"{sum(len(plan['ks'][t]) for t in plan['tests'])} (test, k) pairs, draws {plan['draws']}")
    ok = all(plan["scored_ids"][t] == guards.sids(t, "val") and [s.split("_")[-1] for s in plan["scored_ids"][t]] == written["splits"][t]["val"] for t in plan["tests"])
    check("the scored images of the addendum are the validation parts of eval/splits.json", ok, "; ".join(f"{t}: {plan['scored_ids'][t][0]} to {plan['scored_ids'][t][-1]}" for t in plan["tests"]))
    trained = {t: {i for k in plan["ks"][t] for d in plan["draw_ids"][t][str(k)] for i in d} for t in plan["tests"]}
    ok = all(trained[t] <= set(written["splits"][t]["train"]) and not trained[t] & set(written["splits"][t]["val"]) for t in plan["tests"])
    check("no image of any draw is of a validation part, and every one is of the training part", ok, "; ".join(f"{t}: {len(trained[t])} different training images in the draws" for t in plan["tests"]))
    again = fd_make_plan.real_plan(plan["tests"], {t: plan["inits"][t][1:] for t in plan["tests"]}, plan["ks"], plan["draws"])
    same = all(again[key] == plan[key] for key in ("inits", "steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "pretraining_seed", "primary",
                                                    "scored_ids", "draw_ids", "weights_sha256", "zero_shot_threshold"))
    check("the plan block built again from the harness's files is the one in the addendum (saved networks by SHA-256, thresholds of their records)", same,
          f"{sum(len(v) for v in plan['weights_sha256'].values())} saved networks")
    jobs = fd_plan.jobs(plan)
    got = subprocess.run([*NICE, *PY, str(fd_paths.HERE / "fd_queue.py"), "--dry-run"], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k != "FEW_DEV_ROOT"})
    listed = [x for x in got.stdout.splitlines() if " to run " in x or " done   " in x]
    check("the queue's dry run on the real folder lists the jobs of the addendum and starts nothing", got.returncode == 0 and len(listed) == len(jobs) and sha in got.stdout,
          f"{len(jobs)} jobs ({sum(j['kind'] == 'few' for j in jobs)} trainings, {sum(j['kind'] == 'zero' for j in jobs)} zero-shot readings); "
          f"{sum(' done   ' in x for x in listed)} have a record; addendum {sha[:16]}")
    first = [j["id"] for j in jobs if j["kind"] == "few"][:3]
    check("the order is the coordinator's: Giarratano, OCTA-500, ROSE-1 superficial, ROSE-1 deep; within a test k = 5, 1, 20",
          plan["tests"] == ["giarratano", "octa500_3m", "rose1_svc", "rose1_dvc"][:len(plan["tests"])] and all(plan["ks"][t][:2] == [5, 1] for t in plan["tests"]), f"first trainings: {first}")


def section_zero() -> None:
    root = fresh("zero")
    shutil.copy(fd_paths.REAL_ROOT / "addendum.md", root / "addendum.md")
    torch_case("zero", root)


def section_pilot() -> None:
    import fd_make_plan

    root = fresh("pilot")
    plan = fd_make_plan.real_plan(["giarratano", "octa500_3m"], {"giarratano": ["kreitner"], "octa500_3m": ["kreitner"]}, {"giarratano": [1, 5], "octa500_3m": [1, 5]}, [0])
    fd_make_plan.write_test_addendum(root, plan, "the harness's pilot records again (the plan's own sizes)")
    torch_case("pilot", root)


SECTIONS = {"guards": section_guards, "tables": section_tables, "queue": section_queue, "harness": section_harness, "guards_run": section_guards_run,
            "same_twice": section_same_twice, "planted": section_planted, "rehearsal": section_rehearsal, "real_plan": section_real_plan, "zero": section_zero,
            "pilot": section_pilot}


def main() -> int:
    wanted = sys.argv[1:] or list(NO_ADDENDUM_NEEDED)
    unknown = [w for w in wanted if w not in SECTIONS]
    if unknown:
        print(f"unknown section {unknown}; known: {list(SECTIONS)}")
        return 2
    if "FEW_DEV_ROOT" in os.environ:
        print("FEW_DEV_ROOT is set: the tests choose their own roots")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    store = OUT / "results.json"
    doc = json.loads(store.read_text()) if store.exists() else {"sections": {}}
    for name in wanted:
        SECTION["name"] = name
        before = len(RESULTS)
        started = fd_machine.utc()
        print(f"\n=== {name} ({started} UTC) ===", flush=True)
        code_before = fd_plan.code_hashes()
        try:
            SECTIONS[name]()
        except Exception as exc:  # noqa: BLE001  a section that breaks is a failed check, and the others still run
            import traceback

            traceback.print_exc()
            check(f"{name}: the section ran to its end", False, f"{type(exc).__name__}: {exc}")
        doc["sections"][name] = {"started_utc": started, "ended_utc": fd_machine.utc(), "code_sha256": code_before if code_before == fd_plan.code_hashes() else None,
                                 "checks": RESULTS[before:]}  # the code the section ran on (None if a file changed while it ran)
        store.write_text(json.dumps(doc, indent=1))
    failed = [r["test"] for r in RESULTS if not r["holds"]]
    print(f"\n{len(RESULTS) - len(failed)} of {len(RESULTS)} checks hold" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
