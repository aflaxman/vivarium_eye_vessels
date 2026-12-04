"""One training of the experiment "does the sunburst matter for pre-training". This module loads PyTorch (through the harness).

  train_one(root, test, seed)    the harness's own training of a simulated set, unchanged: what experiments.simulated(
                                 folder, tag, test, "unet", seed, part="dev") does, call for call (simset.load of the
                                 training and validation part of the set, train.run_and_score with experiments.STEPS_SIM
                                 and experiments.LR_SCRATCH, the threshold chosen on the simulated validation pictures),
                                 with two differences in what is KEPT: the record goes to this experiment's runs folder
                                 and the network to its weights folder (never eval/runs, eval/runs_dev or eval/weights),
                                 and of the scores only those of the real VALIDATION part are kept.
  reference_row(test, tag, seed) the saved network of an existing set of the same recipe (trained by the grader
                                 stage's queue, eval/weights) read on the same validation part in the same two ways;
                                 no training. It must give its own record's scores of the validation images again.

TWO READINGS of every network, both of the same outputs:
  1  the harness's: the threshold of its grid (0.05 to 0.95) with the best score on the simulated validation pictures;
  2  the threshold with the best score on the real TRAINING part, by the harness's own choose_threshold with the grid
     widened at both ends as the few-label test widened it (fd_core.wider_grid, called unchanged with the real training
     part where that test passes its k images). No validation image has a say in either.
For reading 2 the network's outputs on the real training part are needed, so the harness's function is handed the
development part (training part, then validation part: what its development mode scores); the scores of the training
images at the harness's threshold are dropped before the record is written, and nothing but the choice of a threshold
is made of that part.

RULES ENFORCED (GuardError; the guards of the few-label test, eval/few_dev/code/fd_guards.py, imported unchanged): no
test part can be loaded in this process (a white list of files; a test file is refused whatever asks for it); the
scored images are exactly the validation part; the pictures trained on are those of a simulated set whose fingerprint
(the harness's simset.fingerprint: every picture and label file) is the one the addendum names; in the real folder
every number of a training is the harness's own constant; a record made under another addendum is refused, not pooled.

Beside the harness's numbers a record carries, as in the few-label test: whether a threshold is the end of its grid,
and a check of the network's output for a ceiling on the scored pictures (fd_core.output_check, unchanged).
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402

sys.path.insert(0, str(tt_plan.FEW_DEV_CODE))
import fd_paths  # noqa: E402,F401  (the few-label test's: puts the harness on the import path)

assert Path(fd_paths.__file__).resolve().parent == tt_plan.FEW_DEV_CODE.resolve() and fd_paths.STRICT, "the few-label test's code must be read from its own folder, with no root of a test"
import fd_guards as guards  # noqa: E402

guards.install()  # before the harness can load a real picture in this process
import fd_core  # noqa: E402  (harness_call, output_check, wider_grid: used unchanged; loads PyTorch)
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import simset  # noqa: E402
import torch  # noqa: E402
import train  # noqa: E402

NET = tt_plan.NET
ZERO_TOLERANCE = 1e-9


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def record_path(name: str) -> Path:
    return tt_plan.RUNS / f"{name}.json"


def save_record(name: str, record: dict) -> Path:
    guards.require(tt_plan.RUNS.resolve() not in (paths.RUNS.resolve(), paths.RUNS_DEV.resolve()), "refused: a record of this stage never goes into the harness's runs folders")
    tt_plan.RUNS.mkdir(parents=True, exist_ok=True)
    record = {**record, "name": name, "written_utc": utc()}
    tmp = tt_plan.RUNS / f"{name}.tmp"
    tmp.write_text(json.dumps(record, indent=1))
    tmp.replace(record_path(name))
    return record_path(name)


def existing(name: str, sha: str) -> dict | None:
    if not record_path(name).exists():
        return None
    rec = json.loads(record_path(name).read_text())
    guards.require(rec.get("addendum_sha256") == sha, f"the record {record_path(name)} was made under another addendum ({rec.get('addendum_sha256')}) than the one that lies there now ({sha}): "
                   "records of two sets of rules are not pooled")
    return rec


def check_numbers(plan: dict, test: str, seed: int | None) -> None:
    """The run must be one of the plan; in the real folder every number of the plan must be the harness's own."""
    guards.require(plan["net"] == NET, f"the plan is for the network {plan['net']!r}")
    guards.require(test in plan["tests"] and test in guards.TESTS, f"{test} is no test of the plan ({plan['tests']})")
    info = datasets.INFO[test]
    guards.require(plan["scored_ids"][test] == guards.sids(test, "val"), f"the scored images of {test} in the addendum are not its validation part")
    guards.require(plan["threshold_ids"][test] == guards.sids(test, "train"), f"the images of {test} that give the second threshold are not its training part")
    guards.require(plan["primary"][test] == train.primary_key(info) and plan["policy"][test] == info.policy, f"score or label policy of {test} in the plan are not the harness's")
    guards.require(torch.get_num_threads() == plan["threads"], f"PyTorch runs with {torch.get_num_threads()} threads, the plan says {plan['threads']}")
    guards.require(list(plan["extra_thresholds"]) == list(fd_core.EXTRA_THRESHOLDS), "the thresholds added for the second reading are not the few-label test's")
    if seed is not None:
        guards.require(seed in plan["seeds"], f"seed {seed} is not in the plan ({plan['seeds']})")
    if not tt_plan.STRICT:
        return
    guards.require(plan["steps"] == ex.STEPS_SIM and plan["lr"] == ex.LR_SCRATCH and plan["batch"] == train.BATCH and plan["window_px"][test] == info.crop and plan["threads"] == 1,
                   "a number of the plan (steps, learning rate, batch, window, threads) is not the harness's for a training on a simulated set")
    guards.require(plan["sets_dir"] == "sets" and set(plan["roots"]) == set(tp.ROOTS) and plan["set_of_test"] == tp.SET_OF_TEST, "roots or sets of the plan are not those of the experiment")
    guards.require(train.THRESHOLDS == [round(0.05 * i, 2) for i in range(1, 20)], "the harness's grid of thresholds is not 0.05 to 0.95")


def two_readings(probs_train: list, real_train: list, probs_val: list, real_val: list, threshold: float, info) -> dict:  # noqa: ANN001
    """What is added to the harness's numbers: reading 2 (threshold from the real training part, wider grid), the ends
    of the grids, the check for a ceiling."""
    second = fd_core.wider_grid(probs_train, real_train, probs_val, real_val, info)
    grid = sorted(set(train.THRESHOLDS) | set(fd_core.EXTRA_THRESHOLDS))
    second["threshold_at_end_of_grid"] = second["threshold"] in (grid[0], grid[-1])  # of the whole widened grid
    second["threshold_from"] = f"the real training part ({len(real_train)} images), harness's choose_threshold on the grid 0.05 to 0.95 widened by the few-label test's thresholds"
    return {
        "threshold_at_end_of_grid": threshold in (min(train.THRESHOLDS), max(train.THRESHOLDS)),
        "output_check": fd_core.output_check(probs_val, real_val, threshold),
        "reading_2": second,
    }


def train_one(root: str, test: str, seed: int) -> dict:
    plan, sha = tt_plan.load()
    check_numbers(plan, test, seed)
    guards.require(root in plan["roots"], f"{root!r} is no kind of trees of the plan ({plan['roots']})")
    job = {"root": root, "test": test, "seed": seed, "tag": tt_plan.tag_of(plan, root, test)}
    name = tt_plan.record_name(job)
    rec = existing(name, sha)
    if rec is not None:
        return rec
    started, t_start = utc(), time.time()
    info = datasets.INFO[test]
    folder = tt_plan.set_folder(plan, root, test)
    meta = simset.read_meta(folder)
    fingerprint = simset.fingerprint(folder, info.policy)  # before the pictures are read, as experiments.simulated does
    wanted = plan["fingerprints"][root][plan["set_of_test"][test]]
    guards.require(fingerprint == wanted, f"the set in {folder} is not the set the addendum names for {root} and {test} (fingerprint {fingerprint}, addendum {wanted}): "
                   "a picture or a label was changed after the rules were fixed")
    val_s, warnings = simset.load(folder, info, "val")
    guards.require(not warnings or not tt_plan.STRICT, f"the set {folder.name} does not fit the test {test}: {warnings}")
    train_s, _ = simset.load(folder, info, "train")
    real_train, real_val = guards.load_part(test, "train"), guards.load_part(test, "val")
    split = guards.real_split(test)
    scored_ids = guards.check_scored(split, real_val)
    guards.require([s.sid for s in real_train] == split["train"], "the images that give the second threshold are not exactly the training part")
    real_keys = {guards.picture_key(s) for s in real_train + real_val}
    guards.require(not any(guards.picture_key(s) in real_keys for s in train_s + val_s), "refused: a picture of the simulated set is, pixel for pixel, a real picture")
    dev = real_train + real_val  # the harness's development part, in its order
    weights = (tt_plan.WEIGHTS / f"{name}.pt") if plan.get("keep_weights", True) else None
    extra = {"stage": "simulated_dev", "train_source": f"simulated set {job['tag']}, no real label", "select_on": "simulated validation part", "sim_tag": job["tag"],
             "sim_folder": str(folder), "sim_name": meta["name"], "sim_role": meta.get("role", "simulator"), "sim_policy": info.policy, "sim_fingerprint": fingerprint,
             "warnings": warnings, "sim_label_fraction": float(sum(s.target.mean() for s in train_s) / len(train_s))}
    with fd_core.harness_call(select=val_s, scored=dev) as box:
        train.run_and_score(name, info, NET, train_s, val_s, dev, plan["steps"], plan["lr"], seed, extra, save_weights=weights)
    rec = box["record"]
    guards.require(not train.record_path(name).exists(), f"a record {name} lies in the harness's runs folder: nothing of this stage may be written there")
    n_t = len(real_train)
    probs_train, probs_val = box["scored_probs"][:n_t], box["scored_probs"][n_t:]
    rows_val = rec["per_image"][n_t:]
    guards.require([r["sid"] for r in rec["per_image"][:n_t]] == split["train"] and [r["sid"] for r in rows_val] == scored_ids and rec["n_test"] == len(dev),
                   "the harness did not score the training part and then the validation part")
    guards.require(json.dumps(train.evaluate(probs_val, real_val, rec["threshold"], info)) == json.dumps(rows_val), "the outputs that were watched are not the ones the harness scored")
    rec.update(
        per_image=rows_val, summary=train.summary(rows_val), n_test=len(real_val), n_threshold_part=n_t,
        scored_on="validation part alone; no test image. The scores of the real training images at the harness's threshold were dropped; that part only gives the threshold of reading 2",
        scored_ids=scored_ids, threshold_part_ids=split["train"], root=root, variant=tp.VARIANT_OF.get(root, root), set=plan["set_of_test"][test], tag=job["tag"],
        addendum_sha256=sha, addendum=str(tt_plan.ADDENDUM), strict=tt_plan.STRICT, code_sha256=tt_plan.code_hashes(),
        weights=None if weights is None else {"file": str(weights), "sha256": tt_plan.sha256_of(weights), "trained_on": "simulated pictures only"},
        torch=torch.__version__, **two_readings(probs_train, real_train, probs_val, real_val, rec["threshold"], info),
        started_utc=started, ended_utc=utc(), wall_s=round(time.time() - t_start, 2),
    )
    save_record(name, rec)
    return json.loads(record_path(name).read_text())


def reference_row(test: str, tag: str, seed: int) -> dict:
    """The saved network of an existing set of the same recipe, read on the validation part in the two ways. No training."""
    plan, sha = tt_plan.load()
    check_numbers(plan, test, None)
    ref = plan["reference"][test]
    guards.require(tag == ref["tag"] and seed in ref["seeds"], f"{tag} seed {seed} is no reference of {test} in the plan")
    name = f"reference__{tag}__{test}__{NET}__s{seed}"
    rec = existing(name, sha)
    if rec is not None:
        return rec
    started, t_start = utc(), time.time()
    info = datasets.INFO[test]
    source_name = f"{paths.DEV_PREFIX}sim__{tag}__{test}__{NET}__s{seed}"
    source = json.loads((paths.RUNS_DEV / f"{source_name}.json").read_text())  # read only
    weights = ex.weights_path(tag, test, NET, seed)  # read only
    real_train, real_val = guards.load_part(test, "train"), guards.load_part(test, "val")
    split = guards.real_split(test)
    scored_ids = guards.check_scored(split, real_val)
    model = models.build(NET)
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    in_process = source.get("weights_from_run") is None  # the record was made in the process that trained the network: weights in channels_last (fd_core.zero_shot)
    if in_process:
        model = model.to(memory_format=torch.channels_last)
    probs_train, probs_val = train.predict(model, real_train), train.predict(model, real_val)
    thr = source["threshold"]
    rows_val = train.evaluate(probs_val, real_val, thr, info)
    old = {r["sid"]: r for r in source["per_image"]}
    worst = max(abs(v - old[row["sid"]][key]) for row in rows_val for key, v in row.items() if key != "sid")
    guards.require(worst <= ZERO_TOLERANCE, f"{weights} does not give the scores of its record {source_name} again on the validation images (largest difference {worst:.3g}). Nothing is written.")
    record = {
        "name": name, "stage": "reference", "test_set": test, "net": NET, "tag": tag, "seed": seed, "steps": source["steps"], "lr": source["lr"], "batch": source["batch"], "crop": source["crop"],
        "threshold": thr, "select_score": source["select_score"], "primary": train.primary_key(info), "n_test": len(real_val), "n_threshold_part": len(real_train),
        "sim_folder": source.get("sim_folder"), "sim_fingerprint": source.get("sim_fingerprint"), "sim_label_fraction": source.get("sim_label_fraction"),
        "weights_from_run": source_name, "record_of_that_run_written": source.get("written"), "largest_difference_to_that_record": worst,
        "weights": {"file": str(weights), "sha256": tt_plan.sha256_of(weights)}, "scored_on": "validation part alone; no test image", "scored_ids": scored_ids,
        "threshold_part_ids": split["train"], "addendum_sha256": sha, "strict": tt_plan.STRICT, "code_sha256": tt_plan.code_hashes(), "torch": torch.__version__,
        "summary": train.summary(rows_val), "per_image": rows_val, **two_readings(probs_train, real_train, probs_val, real_val, thr, info),
        "started_utc": started, "ended_utc": utc(), "wall_s": round(time.time() - t_start, 2), "load_average": os.getloadavg()[0], "threads": torch.get_num_threads(),
    }
    save_record(name, record)
    return json.loads(record_path(name).read_text())
