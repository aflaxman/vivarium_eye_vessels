"""The few-label test of protocol section 7 in its DEVELOPMENT FORM. This module loads PyTorch (through the harness).

  few_labels_dev(test, k, draw, init)   what experiments.few_labels() does, with ONE difference: the network is scored
                                        on the real VALIDATION part, not on the test part. The k images are the draw
                                        of the harness (datasets.few_label_draw, from the training part); steps,
                                        window, batch, learning rates and seed are the harness's; the threshold comes
                                        from the k images. init = "scratch" or the tag of a simulated set, whose
                                        network of seed 0 (experiments.weights_path) is trained further.
  zero_shot(test, init)                 the saved network of a tag on the same validation part, not trained further,
                                        with the threshold of its own record (taken from its simulated validation
                                        pictures); it must give that record's scores of the validation images again.
  blind_timing(test, k, init)           what a cell costs, and nothing else: the code path of a cell on a draw that
                                        is in no plan; every score is dropped before the function returns.

HOW IT IS THE HARNESS'S TEST. Training and scoring are not written a second time: the harness's own
train.run_and_score() is called with the validation part where few_labels() passes the test part. That function
ends by writing its record into eval/runs; in this process train.save_record is replaced, for the time of the
call, by a function that keeps the record in memory, so nothing is written into the harness's folders and the
record goes to few_dev/runs/ with every field the harness gives it plus: trained_on, scored_ids, addendum_sha256,
init_weights (file, SHA-256, seed of the pre-training), the SHA-256 of the code that ran, and the clock.

RULES ENFORCED HERE (GuardError; fd_guards.py): no test part can be loaded in this process; the trained images
are of the training part; the scored images are exactly the validation part and share nothing with the trained
ones. In the real folder of the experiment (fd_paths.STRICT) a run must be a cell of the plan block of the
addendum, with the real data, and every number of the plan must be the harness's own constant; a record of another
addendum is refused, not pooled. The networks that are trained further are never written to disk, for any test:
nothing that saw a real label is kept (for ROSE that is a term of its use), so there is nothing to delete.

THREE THINGS ARE ADDED TO A RECORD that the harness does not compute (coordinator's note of 01:33 UTC, 4 December):
  threshold_at_end_of_grid   the threshold from the k images is the lowest or the highest of the harness's grid;
  output_check               the highest output of the network on the scored pictures and the share of pixels that
                             have it: a network whose output has a CEILING marks a fixed share or nothing for every
                             threshold above it (two networks of the grader stage did: grader/verify/out/ceiling.json);
                             and the number of scored pictures on which nothing is marked at the threshold;
  wider_grid                 a second reading with the grid widened at both ends (0.002 to 0.998), the threshold
                             still from the k images. The first reading stays the harness's, which is section 7.
For them the harness's predict() is watched during the call: its outputs for the k images and for the scored images
are kept in memory until the record is written, and the harness computes exactly what it computes without that.

A root of its own (FEW_DEV_ROOT, set by the planted tests only) has an addendum of its own with a plan of its own
(tiny steps, synthetic pictures); records of such a root can never land in the real runs folder.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import fd_paths
import fd_guards as guards

guards.install()  # before the harness can load a real picture in this process

import fd_plan  # noqa: E402
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import torch  # noqa: E402
import train  # noqa: E402

SCRATCH = fd_plan.SCRATCH
BLIND_DRAW = 7  # a draw of no plan (the plans use 0, 1, 2): the timing runs train on it and keep nothing but seconds
ZERO_TOLERANCE = 1e-9  # a zero-shot reading must give the scores of the network's own record again to this
CEILING_SHARE = 0.001  # a network is said to have a ceiling when more than this share of the pixels of a picture have its highest output (to 1e-6)
SATURATED = 0.999999  # at or above this the highest output is the sigmoid's own end, not a ceiling
EXTRA_THRESHOLDS = (0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998)  # the wider grid adds these to the harness's 0.05 ... 0.95


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hashes() -> dict[str, dict[str, str]]:
    return fd_plan.code_hashes()


class RealSource:
    """The real sets, through the guarded loader, and the saved networks of the harness."""

    name = "real"

    def info(self, test: str):  # noqa: ANN201
        guards.require(test in guards.TESTS, f"{test!r} is no test of this experiment")
        return datasets.INFO[test]

    def split(self, test: str) -> dict[str, list[str]]:
        return guards.real_split(test)

    def train_pool(self, test: str) -> list:
        return guards.load_part(test, "train")

    def val_part(self, test: str) -> list:
        return guards.load_part(test, "val")

    def draw(self, test: str, k: int, draw: int) -> list[str]:
        return datasets.few_label_draw(test, k, draw)

    def weights(self, init: str, test: str, net: str, seed: int) -> Path:
        return ex.weights_path(init, test, net, seed)

    def zero_reference(self, init: str, test: str, net: str, seed: int) -> dict:
        """The record of the run that trained the network (development mode of the harness): its threshold, taken from
        the simulated validation pictures, and its scores of the real validation images."""
        name = f"{paths.DEV_PREFIX}sim__{init}__{test}__{net}__s{seed}"
        path = paths.RUNS_DEV / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"no development record {path}: the stage that trained {init} has to score it in the harness's development mode first")
        rec = json.loads(path.read_text())
        keep = ("steps", "n_train", "n_select", "lr", "seed", "crop", "batch", "select_score", "sim_tag", "sim_folder", "sim_name", "sim_role", "sim_policy",
                "sim_fingerprint", "sim_label_fraction", "warnings", "written", "threads")
        return {"record": name, "threshold": rec["threshold"], "rows": {r["sid"]: r for r in rec["per_image"]}, "source": {k: rec.get(k) for k in keep},
                "made_in_the_training_process": rec.get("weights_from_run") is None}


REAL = RealSource()


@contextlib.contextmanager
def harness_call(select: list | None = None, scored: list | None = None):  # noqa: ANN201
    """While this block runs, train.save_record keeps the record in memory instead of writing it into eval/runs or
    eval/runs_dev, and train.predict is watched: its outputs for the list `select` and for the list `scored` are kept
    too (the very lists that are passed to the harness; nothing else about the call changes)."""
    box: dict = {}
    save, predict = train.save_record, train.predict

    def keep(name: str, record: dict) -> None:
        box["record"] = {**record, "name": name}

    def watched(model, samples):  # noqa: ANN001, ANN202
        out = predict(model, samples)
        if scored is not None and samples is scored:
            box["scored_probs"] = out
        elif select is not None and samples is select:
            box["select_probs"] = out
        return out

    train.save_record, train.predict = keep, watched
    try:
        yield box
    finally:
        train.save_record, train.predict = save, predict


def output_check(probs: list, samples: list, threshold: float) -> dict:
    """Has the output of a network a ceiling on these pictures? The highest output over all of them, and per picture
    the share of (valid) pixels that have it, to 1e-6, as the check of the grader stage measured it; beside it the
    share at the picture's own highest output and the number of distinct outputs at or above the threshold."""
    masks = [np.ones(p.shape, bool) if s.valid is None else s.valid for p, s in zip(probs, samples)]
    top = max(float(p[m].max()) for p, m in zip(probs, masks))
    rows = []
    for p, m, s in zip(probs, masks, samples):
        v = p[m]
        rows.append({"sid": s.sid, "highest_output": float(v.max()), "share_at_the_highest_output_of_all": float((v >= top - 1e-6).mean()),
                     "share_at_its_own_highest_output": float((v >= float(v.max()) - 1e-6).mean()),
                     "share_within_0.002_of_the_highest": float((v >= top - 0.002).mean()),
                     "distinct_outputs_at_or_above_the_threshold": int(len(np.unique(v[v >= threshold]))), "share_marked": float((v >= threshold).mean())})
    share_all = float(np.mean([r["share_at_the_highest_output_of_all"] for r in rows]))
    share_own = float(np.mean([r["share_at_its_own_highest_output"] for r in rows]))
    saturated = top >= SATURATED  # float32 outputs of 1: sure pixels of many different logits, not one value that many pixels share below 1
    return {"highest_output": top, "mean_share_of_pixels_at_the_highest_output": share_all, "mean_share_of_pixels_at_each_pictures_own_highest": share_own,
            "saturated_at_one": bool(saturated), "ceiling": bool(max(share_all, share_own) > CEILING_SHARE and not saturated),
            "pictures_with_nothing_marked": int(sum(r["share_marked"] == 0.0 for r in rows)),
            "ceiling_rule": f"more than {CEILING_SHARE} of the pixels of a picture at the highest output (to 1e-6), and that output below {SATURATED}",
            "per_image": rows}


def start_check(test: str, init: str, *, net: str = fd_plan.NET, limit: int = 25) -> dict:
    """Has the saved network of a start a ceiling of its output on REAL pictures? Real TRAINING pictures only (the
    first `limit` of the part); no label is used and no score is computed. Needs no addendum: it is made before it."""
    pool = REAL.train_pool(test)[:limit]
    weights = ex.weights_path(init, test, net, ex.SEED)
    if not weights.exists():
        return {"test": test, "init": init, "weights": str(weights), "exists": False}
    ref = REAL.zero_reference(init, test, net, ex.SEED)
    model = models.build(net)
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    probs = train.predict(model, pool)
    check = output_check(probs, pool, ref["threshold"])
    masks = [np.ones(p.shape, bool) if s.valid is None else s.valid for p, s in zip(probs, pool)]
    return {"test": test, "init": init, "weights": str(weights), "exists": True, "sha256": file_sha256(weights), "pretraining_seed": ex.SEED,
            "record": ref["record"], "threshold": ref["threshold"], "threshold_at_end_of_grid": ref["threshold"] in (min(train.THRESHOLDS), max(train.THRESHOLDS)),
            "pictures": f"{len(pool)} real training pictures ({pool[0].sid} to {pool[-1].sid}); no label read, no score",
            "marks_at_its_threshold": float(np.mean([(p[m] >= ref["threshold"]).mean() for p, m in zip(probs, masks)])),
            **{k: v for k, v in check.items() if k != "per_image"}}


def wider_grid(select_probs: list, select: list, scored_probs: list, scored: list, info) -> dict:  # noqa: ANN001
    """The second reading: the harness's own choice of the threshold on the k images and its own scoring, with the grid
    widened at both ends. Same outputs of the same network; only the list of thresholds differs."""
    grid = train.THRESHOLDS
    train.THRESHOLDS = sorted(set(grid) | set(EXTRA_THRESHOLDS))
    try:
        thr, select_score = train.choose_threshold(select_probs, select, info)
    finally:
        train.THRESHOLDS = grid
    rows = train.evaluate(scored_probs, scored, thr, info)
    return {"thresholds_added": list(EXTRA_THRESHOLDS), "threshold": thr, "select_score": select_score, "threshold_at_end_of_grid": thr in (min(EXTRA_THRESHOLDS), max(EXTRA_THRESHOLDS)),
            "summary": train.summary(rows), "per_image": rows}


def record_path(name: str) -> Path:
    return fd_paths.RUNS / f"{name}.json"


def have(name: str) -> bool:
    return record_path(name).exists()


def load_record(name: str) -> dict:
    return json.loads(record_path(name).read_text())


def save_record(name: str, record: dict) -> Path:
    guards.require(fd_paths.RUNS.resolve() not in (paths.RUNS.resolve(), paths.RUNS_DEV.resolve()), "refused: a record of this stage never goes into the harness's runs folders")
    fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
    record = {**record, "name": name, "written": time.strftime("%Y-%m-%d %H:%M:%S"), "written_utc": utc()}
    tmp = fd_paths.RUNS / f"{name}.tmp"
    tmp.write_text(json.dumps(record, indent=1))
    tmp.replace(record_path(name))
    return record_path(name)


def _existing(name: str, sha: str) -> dict | None:
    """The record of a run that was made already; a record that another addendum made is refused, never used."""
    if not have(name):
        return None
    rec = load_record(name)
    guards.require(rec.get("addendum_sha256") == sha, f"the record {record_path(name)} was made under another addendum ({rec.get('addendum_sha256')}) than the one "
                   f"that lies there now ({sha}): records of two sets of rules are not pooled. Move the old records away, or restore their addendum.")
    return rec


def _check_numbers(plan: dict, source, test: str, k: int | None, draw: int | None, init: str, net: str) -> None:  # noqa: ANN001
    """The cell must be one of the plan; in the real folder every number of the plan must be the harness's own."""
    guards.require(net == plan["net"], f"the plan is for the network {plan['net']!r}, not {net!r}")
    guards.require(test in plan["tests"], f"{test} is no test of the plan ({plan['tests']})")
    guards.require(init in plan["inits"][test], f"{init!r} is no start of {test} in the plan ({plan['inits'][test]})")
    if k is not None:
        guards.require(k in plan["ks"][test] and str(k) in plan["steps"], f"k = {k} is not in the plan for {test} ({plan['ks'][test]})")
        guards.require(draw in plan["draws"], f"draw {draw} is not in the plan ({plan['draws']})")
        guards.require(plan["draw_ids"][test][str(k)][plan["draws"].index(draw)] == source.draw(test, k, draw),
                       f"the images of draw {draw} (k = {k}, {test}) are not those the addendum lists")
    guards.require(plan["scored_ids"][test] == source.split(test)["val"], f"the scored images of {test} in the addendum are not its validation part")
    guards.require(torch.get_num_threads() == plan["threads"], f"PyTorch runs with {torch.get_num_threads()} threads, the plan says {plan['threads']}: "
                   "set OCTA_EVAL_THREADS and OMP_NUM_THREADS before the start (fd_run_one.py does)")
    if not fd_paths.STRICT:
        return
    guards.require(source is REAL, "in the real folder of the experiment a run uses the real sets; the planted tests have a root of their own (FEW_DEV_ROOT)")
    guards.require(test in guards.TESTS and net == fd_plan.NET, "the real experiment has four tests and the U-Net")
    guards.require(plan["window_px"] == ex.FEW_CROP and plan["batch"] == train.BATCH and plan["lr_scratch"] == ex.LR_SCRATCH
                   and plan["lr_finetune"] == ex.LR_FINETUNE and plan["seed_base"] == 100 and plan["pretraining_seed"] == ex.SEED and plan["threads"] == 1,
                   "a number of the plan (window, batch, learning rates, seed, threads) is not the harness's")
    guards.require(set(plan["draws"]) <= set(range(ex.DRAWS)), f"the harness has the draws 0 to {ex.DRAWS - 1}")
    for key, steps in plan["steps"].items():
        guards.require(int(key) in ex.KS and steps == ex.steps_few(int(key)), f"the plan's {steps} steps for k = {key} are not the harness's")
    guards.require(plan["primary"][test] == train.primary_key(datasets.INFO[test]), f"the plan's score for {test} is not the harness's primary score")


def _weights(plan: dict, source, test: str, init: str, net: str) -> tuple[Path | None, dict | None]:  # noqa: ANN001
    if init == SCRATCH:
        return None, None
    seed = plan["pretraining_seed"]
    path = source.weights(init, test, net, seed)
    if not Path(path).exists():
        raise FileNotFoundError(f"no saved network {path}: a start whose network is missing is trained by its own stage, not here")
    sha = file_sha256(path)
    guards.require(sha == plan["weights_sha256"][test][init], f"the saved network {path} is not the file the addendum names for {init} on {test} "
                   f"(SHA-256 {sha}, addendum {plan['weights_sha256'][test][init]}): it was trained again or replaced after the rules were fixed")
    return Path(path), {"file": str(path), "sha256": sha, "pretraining_seed": seed, "tag": init}


def few_labels_dev(test: str, k: int, draw: int, init: str = SCRATCH, *, net: str = fd_plan.NET, source=None) -> dict:  # noqa: ANN001
    """One cell: k real training images, from scratch or from the saved network of `init`; scored on the validation part."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    _check_numbers(plan, source, test, k, draw, init, net)
    name = fd_plan.record_name({"kind": "few", "test": test, "k": k, "draw": draw, "init": init})
    rec = _existing(name, sha)
    if rec is not None:
        return rec
    started, t_start = utc(), time.time()
    info = replace(source.info(test), crop=plan["window_px"])
    pool = source.train_pool(test)
    guards.require(k <= len(pool), f"{test} has {len(pool)} training images, fewer than k = {k}")
    ids = source.draw(test, k, draw)
    chosen = datasets.subset(pool, ids)
    scored = source.val_part(test)
    who = guards.check_run(source.split(test), chosen, scored)
    init_weights, weights_note = _weights(plan, source, test, init, net)
    steps = int(plan["steps"][str(k)])
    lr = plan["lr_scratch"] if init == SCRATCH else plan["lr_finetune"]
    seed = plan["seed_base"] + draw
    extra = {
        "stage": "few_labels_dev", "k": k, "draw": draw, "init": init, "train_ids": ids,
        "train_source": f"{k} real labelled images" + ("" if init == SCRATCH else f" after pre-training on {init}"),
        "select_on": "the k training images", "scored_on": "validation part alone; no test image, and no image that was trained on",
        "trained_on": who["trained_on"], "scored_ids": who["scored_ids"], "addendum_sha256": sha, "addendum": str(fd_paths.ADDENDUM),
        "init_weights": weights_note, "fine_tuned_weights_kept": False, "data_source": source.name, "strict": fd_paths.STRICT,
        "code_sha256": code_hashes(),
    }
    with harness_call(select=chosen, scored=scored) as box:
        train.run_and_score(name, info, net, chosen, chosen, scored, steps, lr, seed, extra, init_weights=init_weights)
    rec = box["record"]
    guards.require(not train.record_path(name).exists(), f"a record {name} lies in the harness's runs folder: nothing of this stage may be written there")
    guards.require([r["sid"] for r in rec["per_image"]] == who["scored_ids"] and rec["n_test"] == len(scored) and rec["n_train"] == k == rec["n_select"],
                   "the record does not hold exactly the validation images, or not the k training images")
    guards.require(json.dumps(train.evaluate(box["scored_probs"], scored, rec["threshold"], info)) == json.dumps(rec["per_image"]),
                   "the outputs that were watched are not the ones the harness scored")
    rec["threshold_at_end_of_grid"] = rec["threshold"] in (min(train.THRESHOLDS), max(train.THRESHOLDS))
    rec["output_check"] = output_check(box["scored_probs"], scored, rec["threshold"])
    rec["wider_grid"] = wider_grid(box["select_probs"], chosen, box["scored_probs"], scored, info)
    rec.update(started_utc=started, ended_utc=utc(), wall_s=round(time.time() - t_start, 2))
    save_record(name, rec)
    return load_record(name)


def zero_shot(test: str, init: str, *, net: str = fd_plan.NET, source=None) -> dict:  # noqa: ANN001
    """The saved network of `init` on the validation part, not trained further (the row every table starts from)."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    guards.require(init != SCRATCH, "a network from scratch has no zero-shot reading")
    _check_numbers(plan, source, test, None, None, init, net)
    name = fd_plan.record_name({"kind": "zero", "test": test, "init": init})
    rec = _existing(name, sha)
    if rec is not None:
        return rec
    started, t_start = utc(), time.time()
    info = source.info(test)
    scored = source.val_part(test)
    scored_ids = guards.check_scored(source.split(test), scored)
    weights, weights_note = _weights(plan, source, test, init, net)
    ref = source.zero_reference(init, test, net, plan["pretraining_seed"])
    thr = ref["threshold"]
    guards.require(thr == plan["zero_shot_threshold"][test][init], f"the threshold of the record {ref['record']} ({thr}) is not the one the addendum names "
                   f"({plan['zero_shot_threshold'][test][init]})")
    model = models.build(net)
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    # A record that was made in the process that trained the network scored it with its weights in channels_last, as
    # train.fit() leaves them; a record made from the saved file (experiments._score_saved) scored it as loaded. The two
    # are the same network, but their outputs differ in the last digits of float32 (up to 2e-4 of an output), which moves
    # a pixel or two that sit on the threshold. The reading takes the form of its record, so it is that record's number.
    in_process = bool(ref.get("made_in_the_training_process"))
    if in_process:
        model = model.to(memory_format=torch.channels_last)
    t0 = time.perf_counter()
    probs = train.predict(model, scored)
    rows = train.evaluate(probs, scored, thr, info)
    eval_time = time.perf_counter() - t0
    worst = None
    if ref.get("rows") is not None:  # the weights file must be the network of that record: the same scores of the same images
        worst = 0.0
        for row in rows:
            guards.require(row["sid"] in ref["rows"], f"the record {ref['record']} has no score of the validation image {row['sid']}")
            old = ref["rows"][row["sid"]]
            worst = max([worst] + [abs(v - old[key]) for key, v in row.items() if key != "sid"])
        guards.require(worst <= ZERO_TOLERANCE, f"{weights} does not give the scores of its record {ref['record']} again on the validation images "
                       f"(largest difference {worst:.3g}): the file is not that network, or the code or the pictures have changed. Nothing is written.")
    record = {
        "name": name, "test_set": info.name, "table": info.table, "net": net, "parameters": models.count_parameters(model),
        "n_train": 0, "n_select": 0, "n_test": len(scored), "steps": 0, "batch": None, "crop": None, "lr": None, "seed": None,
        "threshold": thr, "select_score": (ref.get("source") or {}).get("select_score"), "primary": train.primary_key(info),
        "eval_time_s": eval_time, "load_average": os.getloadavg()[0], "threads": torch.get_num_threads(), "train_time_s": 0.0,
        "loss_first": None, "loss_last": None, "curve": [],
        "stage": "zero_shot_dev", "k": 0, "draw": None, "init": init, "train_ids": [],
        "train_source": f"simulated set {init}, no real label; not trained further", "select_on": "simulated validation pictures (the threshold of the network's own record)",
        "scored_on": "validation part alone; no test image", "trained_on": [], "scored_ids": scored_ids, "addendum_sha256": sha, "addendum": str(fd_paths.ADDENDUM),
        "init_weights": weights_note, "fine_tuned_weights_kept": False, "data_source": source.name, "strict": fd_paths.STRICT, "code_sha256": code_hashes(),
        "weights_from_run": ref["record"], "pretraining": ref.get("source"), "largest_difference_to_that_record": worst,
        "weights_memory_format": "channels_last, as in the process that trained the network and made its record" if in_process else "as loaded from the file, as its record was made",
        "threshold_at_end_of_grid": thr in (min(train.THRESHOLDS), max(train.THRESHOLDS)), "output_check": output_check(probs, scored, thr), "wider_grid": None,
        "summary": train.summary(rows), "per_image": rows,
        "started_utc": started, "ended_utc": utc(), "wall_s": round(time.time() - t_start, 2),
    }
    save_record(name, record)
    return load_record(name)


def blind_timing(test: str, k: int, init: str = SCRATCH, *, net: str = fd_plan.NET) -> dict:
    """What one cell costs on this machine: the code path of a cell on a draw of no plan; nothing but seconds is returned."""
    source = REAL
    if fd_paths.ADDENDUM.exists():
        guards.require(BLIND_DRAW not in fd_plan.load()[0]["draws"], "the draw of the timing runs must be in no plan")
    t_start = time.time()
    info = replace(source.info(test), crop=ex.FEW_CROP)
    pool = source.train_pool(test)
    ids = source.draw(test, k, BLIND_DRAW)
    chosen = datasets.subset(pool, ids)
    scored = source.val_part(test)
    guards.check_run(source.split(test), chosen, scored)
    init_weights = None if init == SCRATCH else ex.weights_path(init, test, net, ex.SEED)
    t_loaded = time.time()
    with harness_call(select=chosen, scored=scored) as box:
        train.run_and_score("blind_timing", info, net, chosen, chosen, scored, ex.steps_few(k), ex.LR_SCRATCH if init == SCRATCH else ex.LR_FINETUNE,
                            100 + BLIND_DRAW, {"stage": "blind_timing"}, init_weights=init_weights)
    rec = box.pop("record")
    t_after = time.perf_counter()
    output_check(box["scored_probs"], scored, rec["threshold"])  # the work a cell does after the harness's call, for its seconds only
    wider_grid(box["select_probs"], chosen, box["scored_probs"], scored, info)
    out = {key: rec[key] for key in ("test_set", "net", "n_train", "n_test", "steps", "batch", "crop", "lr", "seed", "train_time_s", "eval_time_s", "threads")}
    out["after_call_s"] = round(time.perf_counter() - t_after, 2)
    del rec, box  # threshold, outputs, scores and losses of this run are not kept anywhere
    out.update(k=k, init=init, draw=BLIND_DRAW, load_data_s=round(t_loaded - t_start, 2), in_function_s=round(time.time() - t_start, 2),
               load_average=os.getloadavg()[0], ended_utc=utc())
    return out
