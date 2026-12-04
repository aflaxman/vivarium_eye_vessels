"""The planted tests of this experiment's own code. Results: tests_out/results.json (the queue starts only if all hold
on the code as it is).

    EVAL_PY -I -B code/tt_tests.py rule guards queue     no PyTorch, no training
    EVAL_PY -I -B code/tt_tests.py equiv                 ONE full training of an EXISTING set (g1_units_svc, seed 0, Giarratano)
                                                         through this stage's queue and runner, in a root of its own: it must
                                                         give the harness's own development record of that set again, image
                                                         by image
    EVAL_PY -I -B code/tt_tests.py planted               nine short trainings (300 steps) in a root of its own, on the U set
                                                         of OCTA-500: as it is, copied under a second name, and with its
                                                         labels shifted by 3 px; and a set changed after its fingerprint
                                                         was written down

  rule     the reading rule on differences made by hand; how often a cell passes by chance (random numbers only)
  guards   the few-label test's guards, as this stage installs them: a test part is refused by the loader, by the file
           white list and by the check of the scored images; the training and validation parts are let through
  queue    the queue with a stand-in child: the order (seed 0 of every set first), a job that fails once, a second
           start that makes no record again; the table maker on records whose scores are known
  equiv    the runner is the harness's training of a simulated set, unchanged
  planted  shifted labels must read 'worse', the copy must read 'nothing' and be the same record image by image, a
           changed set must be refused
The trainings of `equiv` and `planted` go through the queue, so they wait for the queue of the few-label test and for
every other process that has PyTorch loaded, like the trainings of the experiment.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402

assert tt_plan.STRICT, "the tests are started from the real folder; they make their own roots"
OUT = tt_plan.TESTS_OUT
RESULTS = OUT / "results.json"
SECTIONS = ("rule", "guards", "queue", "equiv", "planted")
THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
EXTRA = [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998]


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


class Checks:
    def __init__(self, section: str) -> None:
        self.section, self.rows = section, []

    def add(self, test: str, holds: bool, detail: str = "") -> None:
        self.rows.append({"test": test, "holds": bool(holds), "detail": detail})
        print(f"  [{'ok' if holds else 'FAILS'}] {self.section}: {test}" + (f"  ({detail})" if detail else ""), flush=True)

    def save(self) -> None:
        doc = json.loads(RESULTS.read_text()) if RESULTS.exists() else {"sections": {}}
        doc["sections"][self.section] = {"checks": self.rows, "code_sha256": tt_plan.code_hashes(), "ended_utc": utc()}
        doc["sections_required"] = list(SECTIONS)
        OUT.mkdir(parents=True, exist_ok=True)
        RESULTS.write_text(json.dumps(doc, indent=1))
        print(f"{utc()} section {self.section}: {sum(r['holds'] for r in self.rows)} of {len(self.rows)} checks hold", flush=True)


def write_addendum(root: Path, plan: dict, title: str) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "addendum.md").write_text(f"# Addendum of a planted test: {title}\n\nA root of a test of the code; no result of the experiment.\n\n{tt_plan.BEGIN}\n```json\n{json.dumps(plan, indent=1)}\n```\n{tt_plan.END}\n")


def base_plan(tests: list[str], roots: list[str], pairs: list, seeds: list[int], steps: int) -> dict:
    sys.path.insert(0, str(tt_plan.FEW_DEV_CODE))
    import fd_guards as guards  # no PyTorch

    import datasets

    return {"tests": tests, "roots": roots, "set_of_test": {t: tp.SET_OF_TEST[t] for t in tests}, "policy": {t: datasets.INFO[t].policy for t in tests}, "seeds": seeds, "net": "unet",
            "steps": steps, "batch": 4, "lr": 0.002, "threads": 1, "window_px": {t: datasets.INFO[t].crop for t in tests},
            "primary": {t: ("dice" if datasets.INFO[t].label_kind == "mask" else "cl_f1") for t in tests}, "scored_ids": {t: guards.sids(t, "val") for t in tests},
            "threshold_ids": {t: guards.sids(t, "train") for t in tests}, "extra_thresholds": EXTRA, "fingerprints": {}, "floors": {t: (0.066 if t == "rose1_dvc" else 0.010) for t in tests},
            "pairs": pairs, "sets_dir": "sets", "near_reference_floors": 2.0, "keep_weights": False}


def run_queue(root: Path, *options: str, env_extra: dict | None = None, timeout: float = 7200.0) -> subprocess.CompletedProcess:
    env = dict(os.environ, **THREAD_ENV, TBT_ROOT=str(root), **(env_extra or {}))
    return subprocess.run([str(tp.EVAL_PY), "-I", "-B", str(HERE / "tt_queue.py"), *options], capture_output=True, text=True, env=env, timeout=timeout)


def run_tables(root: Path) -> dict:
    env = dict(os.environ, **THREAD_ENV, TBT_ROOT=str(root))
    done = subprocess.run([str(tp.EVAL_PY), "-I", "-B", str(HERE / "tt_tables.py")], capture_output=True, text=True, env=env)
    if done.returncode != 0:
        raise RuntimeError(done.stdout + done.stderr)
    return json.loads((root / "tables.json").read_text())


# ----------------------------------------------------------------------------- rule


def section_rule() -> None:
    import numpy as np

    import tt_rule as tt

    c = Checks("rule")
    f = 0.010
    c.add("three differences of one sign, mean above spread and floor: better", tt.cell([0.02, 0.03, 0.025], f)["reads"] == "better")
    c.add("the same below zero: worse", tt.cell([-0.02, -0.03, -0.025], f)["reads"] == "worse")
    c.add("two up and one down: nothing", tt.cell([0.05, 0.04, -0.001], f)["reads"] == "nothing")
    c.add("one sign but the mean under the spread: nothing", tt.cell([0.001, 0.05, 0.002], f)["reads"] == "nothing")
    c.add("one sign, above the spread, under the floor: nothing", tt.cell([0.004, 0.005, 0.006], f)["reads"] == "nothing")
    c.add("the same differences with a floor of 0.004: better", tt.cell([0.004, 0.005, 0.006], 0.004)["reads"] == "better")
    c.add("three differences of exactly zero: nothing", tt.cell([0.0, 0.0, 0.0], f)["reads"] == "nothing")
    c.add("two seeds only: no reading", tt.cell([0.02, 0.03], f)["reads"] is None)
    c.add("just above the floor: better; just under it: nothing", tt.cell([0.0102, 0.0101, 0.0103], 0.010)["reads"] == "better" and tt.cell([0.0098, 0.0099, 0.0097], 0.010)["reads"] == "nothing")
    c.add("the floor of ROSE-1 deep (0.066) stops a difference of five points", tt.cell([0.05, 0.055, 0.045], 0.066)["reads"] == "nothing" and tt.cell([0.07, 0.075, 0.068], 0.066)["reads"] == "better")
    one = tt.cell([0.02, 0.03, 0.025], f)
    c.add("mean and spread of a cell are the mean and the standard deviation (n - 1)", abs(one["mean"] - 0.025) < 1e-12 and abs(one["sd"] - 0.005) < 1e-12)
    b, w, n = {"reads": "better"}, {"reads": "worse"}, {"reads": "nothing"}
    c.add("both readings must pass in one direction", tt.read_pair(b, b) == "better" and tt.read_pair(b, n) == "nothing" and tt.read_pair(n, w) == "nothing" and tt.read_pair(b, w) == "nothing"
          and tt.read_pair(w, w) == "worse" and tt.read_pair({"reads": None}, b) is None)
    want = {("better", "nothing"): "S better", ("worse", "nothing"): "S worse", ("nothing", "better"): "B* better", ("nothing", "worse"): "B* worse", ("better", "better"): "both better",
            ("worse", "worse"): "both worse", ("better", "worse"): "mixed", ("worse", "better"): "mixed", ("nothing", "nothing"): "nothing"}
    c.add("the word of a test from its two pairs", all(tt.row_reads({"S": s, "Bs": bb}) == word for (s, bb), word in want.items()))
    # how often does a cell pass by chance? independent normal trainings; a difference is a changed set's training minus U's of the same seed
    rng = np.random.default_rng(0)
    n_draws = 2_000_000
    u, s, bs = (rng.normal(0.0, 1.0, (n_draws, 3)) for _ in range(3))  # in units of the SD between trainings of one set

    def passes(d: np.ndarray, floor: float = 0.0) -> np.ndarray:
        m, sdev = d.mean(1), d.std(1, ddof=1)
        return (np.sign(d) == np.sign(m)[:, None]).all(1) & (np.abs(m) > sdev) & (np.abs(m) >= floor)

    ds, db = s - u, bs - u
    p1 = float(passes(ds).mean())
    either = float((passes(ds) | passes(db)).mean())
    eight = 1.0 - (1.0 - either) ** 4
    chance = {
        "what": "three trainings per set, independent and normal with the SD between trainings of one set as the unit; a difference is a changed set's training minus U's of the same seed (SD of one difference: 1.41)",
        "a_pair_passes_by_chance_no_floor": p1,
        "one_sign_in_all_three_by_chance": float((np.sign(ds) == np.sign(ds.mean(1))[:, None]).all(1).mean()),
        "at_least_one_of_the_two_pairs_of_a_test_passes_no_floor": either,
        "at_least_one_of_the_eight_pairs_of_four_tests_passes_no_floor": eight,
        "a_pair_passes_by_chance_with_a_floor_of": {f"{k:g} SD between trainings": float(passes(ds, k).mean()) for k in (0.5, 1.0, 1.5, 2.0, 3.0)},
        "a_true_difference_is_read": {f"{delta:g} SD between trainings": float(passes(ds + delta).mean()) for delta in (1.0, 2.0, 3.0, 5.0, 8.0)},
        "note": "the two readings of a pair are of the same networks, so asking for both lowers these chances by an amount that this simulation does not know; they are upper bounds for the rule",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "rule_chance.json").write_text(json.dumps(chance, indent=1))
    c.add("a pair passes (i) and (ii) by chance in about 21 of 100 cases", abs(p1 - 0.211) < 0.005, f"{p1:.4f}; either pair of a test {either:.4f}; one of eight {eight:.4f}")
    c.save()


# ----------------------------------------------------------------------------- guards


def section_guards() -> None:
    sys.path.insert(0, str(tt_plan.FEW_DEV_CODE))
    import fd_guards as guards

    guards.install()
    import datasets
    import paths

    c = Checks("guards")

    def refused(call) -> bool:  # noqa: ANN001
        try:
            call()
        except guards.GuardError:
            return True
        return False

    assert "torch" not in sys.modules
    for test in guards.TESTS:
        c.add(f"the harness's loader refuses the TEST part of {test}", refused(lambda t=test: datasets.load(t, "test")))
        c.add(f"load_part refuses the TEST part of {test}", refused(lambda t=test: guards.load_part(t, "test")))
    files = {
        "a ROSE-1 test image (superficial)": paths.ROSE1 / "SVC" / "test" / "img" / "01.tif",
        "a ROSE-1 test label (deep)": paths.ROSE1 / "DVC" / "test" / "gt" / "05.tif",
        "Giarratano region 31": paths.GIARRATANO / "original_images" / "31.tif",
        "Giarratano label 55": paths.GIARRATANO / "segmented_images" / "55.png",
        "OCTA-500 eye 10451 in the test folder": paths.OCTA500_3M / "test" / "image" / "10451.bmp",
        "OCTA-500 eye 10451 under the name of the validation folder": paths.OCTA500_3M / "val" / "image" / "10451.bmp",
        "a file of ROSE-2": paths.ROSE2 / "train" / "original" / "1.png",
        "the 6 mm set of OCTA-500": paths.OCTA500_6M / "train" / "image" / "10001.bmp",
    }
    for what, path in files.items():  # the paths are built, never opened
        c.add(f"the file white list refuses {what}", refused(lambda p=path: guards.check_path(p)))
    allowed = {
        "Giarratano region 22 (validation)": paths.GIARRATANO / "original_images" / "22.tif",
        "OCTA-500 eye 10441 (validation)": paths.OCTA500_3M / "val" / "image" / "10441.bmp",
        "ROSE-1 train folder 26 (validation)": paths.ROSE1 / "SVC" / "train" / "img" / "26.tif",
        "a picture of a simulated set": tp.SETS / "U" / "g1_units_svc" / "images" / "e6501_a0.png",
    }
    for what, path in allowed.items():
        c.add(f"the file white list lets through {what}", not refused(lambda p=path: guards.check_path(p)))

    class Fake:
        def __init__(self, sid: str) -> None:
            self.sid, self.group = sid, sid

    split = guards.real_split("octa500_3m")
    val = [Fake(s) for s in split["val"]]
    c.add("the scored images may be exactly the validation part", not refused(lambda: guards.check_scored(split, val)))
    c.add("a test image among the scored images is refused", refused(lambda: guards.check_scored(split, val[:-1] + [Fake(split["test"][0])])))
    c.add("a part of the validation part is refused (a choice of images)", refused(lambda: guards.check_scored(split, val[:-1])))
    c.add("the validation part with a training image added is refused", refused(lambda: guards.check_scored(split, val + [Fake(split["train"][0])])))
    c.add("the splits of this stage's guards are the harness's and those of eval/splits.json", not refused(guards.check_splits))
    c.add("PyTorch was not loaded by any of this", "torch" not in sys.modules)
    c.save()


# ----------------------------------------------------------------------------- queue (stand-in child) and tables


def section_queue() -> None:
    c = Checks("queue")
    root = OUT / "queue_root"
    shutil.rmtree(root, ignore_errors=True)
    tests, roots = ["octa500_3m", "giarratano"], ["U", "S", "Bs"]
    plan = base_plan(tests, roots, [["S", "U"], ["Bs", "U"]], [0, 1, 2], 300)
    u = [0.80, 0.81, 0.79]

    def plus(d: list[float]) -> list[float]:
        return [round(a + b, 6) for a, b in zip(u, d)]

    plan["planted_scores"] = {
        "octa500_3m": {"U": {"reading_1": u, "reading_2": u}, "S": {"reading_1": plus([0.02, 0.03, 0.025]), "reading_2": plus([0.02, 0.03, 0.025])},
                       "Bs": {"reading_1": plus([0.02, 0.03, 0.025]), "reading_2": plus([-0.001, 0.03, 0.02])}},
        "giarratano": {"U": {"reading_1": u, "reading_2": u}, "S": {"reading_1": plus([-0.02, -0.025, -0.03]), "reading_2": plus([-0.015, -0.02, -0.02])},
                       "Bs": {"reading_1": plus([0.004, 0.005, 0.006]), "reading_2": plus([0.004, 0.005, 0.006])}},
    }
    write_addendum(root, plan, "the queue with a stand-in child")
    child = ["--child", str(HERE / "tt_test_child.py"), "--no-group-weight"]
    no_wait = {"TBT_TEST_NO_WAIT": "1"}
    dry = run_queue(root, "--dry-run")
    ids = [line.split()[-1] for line in dry.stdout.splitlines() if "to run" in line]
    c.add("the plan has 18 jobs and seed 0 of every set comes first", len(ids) == 18 and all(i.endswith("s0") for i in ids[:6]) and all(i.endswith("s1") for i in ids[6:12]), f"{ids[:3]} ...")
    c.add("within a seed: test by test, U then S then B*", ids[:6] == [f"tbt_{r}_{tp.SET_OF_TEST[t]}__{t}__unet__s0" for t in tests for r in roots])
    first = run_queue(root, *child, "--max-jobs", "5", env_extra=no_wait)
    made = sorted(p.name for p in (root / "runs").glob("*.json"))
    c.add("--max-jobs 5 makes the first five records of the order", len(made) == 5 and set(made) == {f"tbt__{i}.json" for i in ids[:5]}, first.stdout.strip().splitlines()[-1][:160] if first.stdout.strip() else first.stderr[-200:])
    stamps = {p.name: json.loads(p.read_text())["written_at"] for p in (root / "runs").glob("*.json")}
    second = run_queue(root, *child, env_extra={**no_wait, "TBT_CHILD_FAIL": ids[7]})
    made = sorted(p.name for p in (root / "runs").glob("*.json"))
    c.add("a job that fails is logged, the queue goes on and ends with exit 1", second.returncode == 1 and len(made) == 17 and f"tbt__{ids[7]}.json" not in made, f"exit {second.returncode}, {len(made)} records")
    third = run_queue(root, *child, env_extra=no_wait)
    made = sorted(p.name for p in (root / "runs").glob("*.json"))
    c.add("started again, the queue makes the missing record and nothing else", third.returncode == 0 and len(made) == 18
          and all(json.loads((root / "runs" / name).read_text())["written_at"] == stamp for name, stamp in stamps.items()), f"exit {third.returncode}, {len(made)} records")
    doc = json.loads((root / "tables.json").read_text())
    o, g = doc["tests"]["octa500_3m"], doc["tests"]["giarratano"]
    c.add("tables: a pair that passes in both readings reads better", o["pairs"]["S"]["reads"] == "better" and abs(o["pairs"]["S"]["reading_1"]["mean"] - 0.025) < 1e-9)
    c.add("tables: a pair that passes in reading 1 only reads nothing", o["pairs"]["Bs"]["reading_1"]["reads"] == "better" and o["pairs"]["Bs"]["reading_2"]["reads"] == "nothing" and o["pairs"]["Bs"]["reads"] == "nothing")
    c.add("tables: a pair below zero in both readings reads worse", g["pairs"]["S"]["reads"] == "worse")
    c.add("tables: a pair under the floor reads nothing", g["pairs"]["Bs"]["reads"] == "nothing" and g["pairs"]["Bs"]["reading_1"]["one_sign"] and not g["pairs"]["Bs"]["reading_1"]["not_under_floor"])
    c.add("tables: the word of each test", o["reads"] == "S better" and g["reads"] == "S worse", f"{o['reads']}, {g['reads']}")
    c.add("tables: means and seeds of U are the planted ones", abs(o["roots"]["U"]["reading_1"]["mean"] - 0.80) < 1e-9 and list(o["roots"]["U"]["reading_1"]["per_seed"].values()) == u)
    # a record of another addendum is refused by the queue and by the tables
    text = (root / "addendum.md").read_text()
    (root / "addendum.md").write_text(text + "\nA line added after the records were made.\n")
    refused = run_queue(root, *child, env_extra=no_wait)
    c.add("the queue refuses records made under another addendum", refused.returncode == 2 and "another addendum" in refused.stdout, refused.stdout.strip()[:120])
    env = dict(os.environ, **THREAD_ENV, TBT_ROOT=str(root))
    tables = subprocess.run([str(tp.EVAL_PY), "-I", "-B", str(HERE / "tt_tables.py")], capture_output=True, text=True, env=env)
    c.add("the table maker refuses records made under another addendum", tables.returncode != 0 and "another addendum" in (tables.stdout + tables.stderr))
    (root / "addendum.md").write_text(text)
    c.save()


# ----------------------------------------------------------------------------- equiv


def section_equiv() -> None:
    sys.path.insert(0, str(tt_plan.HARNESS))
    import simset

    c = Checks("equiv")
    root = OUT / "equiv_root"
    shutil.rmtree(root, ignore_errors=True)
    test, set_name, seed = "giarratano", "g1_units_svc", 0
    (root / "sets" / "U").mkdir(parents=True)
    source = tp.GRADER / "sets" / set_name
    os.symlink(source, root / "sets" / "U" / set_name)  # the existing set where it lies; nothing is copied or changed
    plan = base_plan([test], ["U"], [], [seed], 2000)
    import datasets

    plan["fingerprints"] = {"U": {set_name: simset.fingerprint(source, datasets.INFO[test].policy)}}
    write_addendum(root, plan, "the runner is the harness's training of a simulated set")
    theirs = json.loads((tp.EVAL / "runs_dev" / f"dev__sim__{set_name}__{test}__unet__s{seed}.json").read_text())
    c.add("the set has the fingerprint of the harness's record", plan["fingerprints"]["U"][set_name] == theirs["sim_fingerprint"])
    done = run_queue(root, "--no-group-weight")
    path = root / "runs" / f"tbt__tbt_U_{set_name}__{test}__unet__s{seed}.json"
    c.add("the training ran through the queue and wrote its record", done.returncode == 0 and path.exists(), (done.stdout.strip().splitlines() or [done.stderr[-300:]])[-1][:200])
    if path.exists():
        mine = json.loads(path.read_text())
        old = {r["sid"]: r for r in theirs["per_image"]}
        worst = max(abs(v - old[row["sid"]][key]) for row in mine["per_image"] for key, v in row.items() if key != "sid")
        c.add("the same threshold and the same score on the simulated validation pictures as the harness's record", mine["threshold"] == theirs["threshold"] and abs(mine["select_score"] - theirs["select_score"]) < 1e-9,
              f"{mine['threshold']} and {mine['select_score']:.6f}; record {theirs['threshold']} and {theirs['select_score']:.6f}")
        c.add("every score of every validation image is the harness's record's", worst <= 1e-9 and [r["sid"] for r in mine["per_image"]] == plan["scored_ids"][test], f"largest difference {worst:.3g} over {len(mine['per_image'])} images")
        c.add("the same loss at the start and at the end", abs(mine["loss_first"] - theirs["loss_first"]) < 1e-9 and abs(mine["loss_last"] - theirs["loss_last"]) < 1e-9)
        c.add("the record holds the validation images only and both readings", mine["n_test"] == 9 and mine["n_threshold_part"] == 21 and len(mine["reading_2"]["per_image"]) == 9)
        c.add("nothing was written into the harness's folders", not (tp.EVAL / "runs" / path.name).exists() and not (tp.EVAL / "runs_dev" / path.name).exists() and mine["weights"] is None)
        print(f"  the existing set again: Dice on the validation part {mine['summary']['dice']['mean']:.4f} at {mine['threshold']} (record: 0.8434), reading 2 {mine['reading_2']['summary']['dice']['mean']:.4f} at {mine['reading_2']['threshold']}; "
              f"training {mine['train_time_s']:.0f} s, wall {mine['wall_s']:.0f} s")
    c.save()


# ----------------------------------------------------------------------------- planted


def section_planted() -> None:
    import numpy as np
    from PIL import Image

    sys.path.insert(0, str(tt_plan.HARNESS))
    import datasets
    import simset

    c = Checks("planted")
    root = OUT / "planted_root"
    shutil.rmtree(root, ignore_errors=True)
    test, set_name = "octa500_3m", "g1lumen_units_inner"
    source = tp.SETS / "U" / set_name
    ids = sorted(p.stem for p in (source / "images").glob("*.png"))
    assert len(ids) == 96 and (source / "meta.json").exists(), "the U set of OCTA-500 must be complete before this test"
    for name in ("U", "copy", "shift", "changed"):
        shutil.copytree(source, root / "sets" / name / set_name)
    for sid in ids:  # labels 3 px to the right (as stored), the pictures as they are
        path = root / "sets" / "shift" / set_name / "labels" / "large" / f"{sid}.png"
        mask = np.asarray(Image.open(path)) > 127
        moved = np.zeros_like(mask)
        moved[:, 3:] = mask[:, :-3]
        Image.fromarray(moved.astype(np.uint8) * 255).save(path, format="PNG", optimize=True)
    policy = datasets.INFO[test].policy
    plan = base_plan([test], ["U", "copy", "shift", "changed"], [["copy", "U"], ["shift", "U"]], [0, 1, 2], 300)
    plan["fingerprints"] = {name: {set_name: simset.fingerprint(root / "sets" / name / set_name, policy)} for name in plan["roots"]}
    c.add("a copy of a set keeps its fingerprint, shifted labels change it", plan["fingerprints"]["U"] == plan["fingerprints"]["copy"] and plan["fingerprints"]["U"] != plan["fingerprints"]["shift"]
          and plan["fingerprints"]["U"][set_name] == simset.fingerprint(source, policy))
    write_addendum(root, plan, "shifted labels, a copy, a changed set")
    # the set "changed" is changed AFTER its fingerprint was written down: one label gets one more marked pixel
    path = root / "sets" / "changed" / set_name / "labels" / "large" / f"{ids[0]}.png"
    mask = np.asarray(Image.open(path)).copy()
    mask[0, 0] = 255 - mask[0, 0]
    Image.fromarray(mask).save(path, format="PNG", optimize=True)
    done = run_queue(root, "--no-group-weight")
    runs = {p.stem: json.loads(p.read_text()) for p in (root / "runs").glob("*.json")}
    c.add("nine trainings have a record, the three of the changed set have none and were refused", sum("_changed_" not in n for n in runs) == 9 and not any("_changed_" in n for n in runs)
          and "REFUSED" in "".join(p.read_text() for p in (root / "logs" / "jobs").glob("*changed*.log")), (done.stdout.strip().splitlines() or [done.stderr[-300:]])[-1][:200])
    if sum("_changed_" not in n for n in runs) == 9:
        doc = run_tables(root)
        t = doc["tests"][test]
        same = all(json.dumps(runs[f"tbt__tbt_U_{set_name}__{test}__unet__s{s}"][k]) == json.dumps(runs[f"tbt__tbt_copy_{set_name}__{test}__unet__s{s}"][k])
                   for s in (0, 1, 2) for k in ("per_image", "threshold", "select_score", "loss_last", "reading_2"))
        c.add("the copy gives the record of U again, image by image, in both readings, for the three seeds", same)
        c.add("the copy against U reads 'nothing' (three differences of zero)", t["pairs"]["copy"]["reads"] == "nothing" and t["pairs"]["copy"]["reading_1"]["d"] == [0.0, 0.0, 0.0] and t["pairs"]["copy"]["reading_2"]["d"] == [0.0, 0.0, 0.0])
        p = t["pairs"]["shift"]
        c.add("labels shifted by 3 px read 'worse'", p["reads"] == "worse", f"reading 1: {p['reading_1']['mean']:+.4f} (sd {p['reading_1']['sd']:.4f}); reading 2: {p['reading_2']['mean']:+.4f} (sd {p['reading_2']['sd']:.4f})")
        c.add("three seeds of one set differ (the seed is not ignored)", len({runs[f"tbt__tbt_U_{set_name}__{test}__unet__s{s}"]["loss_last"] for s in (0, 1, 2)}) == 3)
        u = t["roots"]["U"]
        print(f"  U at 300 steps (a test of the code, no result): reading 1 {u['reading_1']['mean']:.4f}, reading 2 {u['reading_2']['mean']:.4f}; shifted: {t['roots']['shift']['reading_1']['mean']:.4f}")
    c.add("no network of a test was kept", not (root / "weights").exists() or not any((root / "weights").iterdir()))
    c.save()


if __name__ == "__main__":
    wanted = sys.argv[1:] or ["rule", "guards", "queue"]
    for name in wanted:
        if name not in SECTIONS:
            raise SystemExit(f"unknown section {name!r}; known: {SECTIONS}")
        print(f"{utc()} section {name}", flush=True)
        {"rule": section_rule, "guards": section_guards, "queue": section_queue, "equiv": section_equiv, "planted": section_planted}[name]()
    doc = json.loads(RESULTS.read_text())
    bad = [f"{s}: {r['test']}" for s, sec in doc["sections"].items() for r in sec["checks"] if not r["holds"]]
    print(f"{utc()} sections with results: {sorted(doc['sections'])}; checks that do not hold: {len(bad)} {bad[:5]}")
    sys.exit(1 if bad else 0)
