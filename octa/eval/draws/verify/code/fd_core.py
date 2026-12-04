"""TWO DRAWS OF ONE SIMULATED SET AS STARTS: the first test's cell, from a named saved network or from scratch, at
one of two rates. This module loads PyTorch.

A copy of eval/few_equal/build/code/fd_core.py (the third few-label experiment's copy of the first test's module),
changed in four places; the changes are listed in ../log.md and in logs/diff_fd_core.txt:
  1. a start is a NAMED saved network that the plan gives BY ITS FILE (fd_plan: `starts`): the eight networks of this
     experiment lie in three folders, not in the harness's weights folder. A run refuses a file whose SHA-256 is not
     the addendum's.
  2. zero_shot() reads the record of the training that made a network in one of three forms (the tree builder's
     record, the tree check's, the harness's development record): its threshold and its scores of the ten validation
     images. The reading must give those scores again or nothing is written; the memory format of the weights
     (channels_last as the training process left them, or as loaded) is the one that gives them, and is recorded.
  3. names: the function is few_labels_draws(); the stage of a record is "few_labels_draws"; the note on the start
     in a record names the simulated set (U, null, earlier) and which training of it the network is.
  4. the variants (`fast`: every arm at 0.002; `slow`: every arm at 0.0003), the steps, the draws of the k images,
     the seed (100 + draw), the windows, the threshold rule, the scored images, the loss of every step: UNCHANGED
     from the third experiment's copy, which has them from the first test. The same call of the harness's
     train.run_and_score().

HOW IT IS THE HARNESS'S TEST. Training and scoring are not written a second time: the harness's own
train.run_and_score() is called with the validation part where few_labels() passes the test part. That function
ends by writing its record into eval/runs; in this process train.save_record is replaced, for the time of the
call, by a function that keeps the record in memory, so nothing is written into the harness's folders and the
record goes to draws/build/runs/ with every field the harness gives it plus: variant, trained_on, scored_ids,
addendum_sha256, init_weights (file, SHA-256, seed of the pre-training, which training), the SHA-256 of the code.

RULES ENFORCED HERE (GuardError; fd_guards.py, the first test's file unchanged): no test part can be loaded in this
process; the trained images are of the training part; the scored images are exactly the validation part and share
nothing with the trained ones. In the real folder of the experiment (fd_paths.STRICT) a run must be a cell of the
plan block of the addendum, with the real data, every base number of the plan must be the harness's own constant
and every variant must be what its name says; a record of another addendum is refused, not pooled. The networks
that are trained further are never written to disk, for any test: nothing that saw a real label is kept (for ROSE
that is a term of its use), so there is nothing to delete.

A root of its own (DRAWS_ROOT, set by the planted tests only) has an addendum of its own with a plan of its own;
records of such a root can never land in the real runs folder.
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
CEILING_SHARE = 0.001  # a network is said to have a ceiling when more than this share of the pixels of a picture have its highest output (to 1e-6)
SATURATED = 0.999999  # at or above this the highest output is the sigmoid's own end, not a ceiling
ZERO_TOLERANCE = 1e-9  # a zero-shot reading must give the scores of the network's own record again to this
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

    def weights(self, start: dict) -> Path:
        return Path(start["file"])

    def zero_reference(self, start: dict) -> dict:
        """The record of the run that trained the network, in one of three forms (fd_plan.RECORD_KINDS): its threshold,
        taken from the simulated threshold pictures of its set (reading 1 of the tree experiment), its scores of the real
        validation images, and the numbers of its training."""
        path = Path(start["record"])
        if not path.exists():
            raise FileNotFoundError(f"no record {path} of the training that made the saved network {start['file']}")
        rec = json.loads(path.read_text())
        kind = start["record_kind"]
        guards.require(kind in fd_plan.RECORD_KINDS, f"{kind!r} is no form of a record that this experiment reads")
        if kind == "tree_check":  # verify/code/v_train.py of the tree experiment: direct calls of the harness; reading 1
            thr, rows, folder, select = rec["threshold_1"], rec["per_image_1"], rec.get("set_folder"), rec.get("select_score_1")
        else:  # the tree builder's record (tt_core.py) and the harness's development record: the harness's own fields
            thr, rows, folder, select = rec["threshold"], rec["per_image"], rec.get("sim_folder"), rec.get("select_score")
        keep = ("steps", "n_train", "n_select", "lr", "seed", "crop", "batch", "threads", "sim_fingerprint", "sim_label_fraction", "loss_first", "loss_last", "torch", "written", "started_utc")
        return {"record": str(path), "record_kind": kind, "threshold": thr, "rows": {r["sid"]: r for r in rows},
                "source": {**{k: rec.get(k) for k in keep}, "set_folder": folder, "select_score": select},
                "weights_sha256_in_the_record": (rec.get("weights") or {}).get("sha256")}


REAL = RealSource()


@contextlib.contextmanager
def harness_call(select: list | None = None, scored: list | None = None):  # noqa: ANN201
    """While this block runs, train.save_record keeps the record in memory instead of writing it into eval/runs or
    eval/runs_dev, and train.predict is watched: its outputs for the list `select` and for the list `scored` are kept
    too (the very lists that are passed to the harness; nothing else about the call changes). train.loss_fn is
    watched as well: the loss of every step is kept as a number, and the harness gets its own tensor back."""
    box: dict = {"losses": []}
    save, predict, loss_fn = train.save_record, train.predict, train.loss_fn

    def keep(name: str, record: dict) -> None:
        box["record"] = {**record, "name": name}

    def watched(model, samples):  # noqa: ANN001, ANN202
        out = predict(model, samples)
        if scored is not None and samples is scored:
            box["scored_probs"] = out
        elif select is not None and samples is select:
            box["select_probs"] = out
        return out

    def watched_loss(logits, y, v):  # noqa: ANN001, ANN202
        out = loss_fn(logits, y, v)
        box["losses"].append(float(out.detach()))
        return out

    train.save_record, train.predict, train.loss_fn = keep, watched, watched_loss
    try:
        yield box
    finally:
        train.save_record, train.predict, train.loss_fn = save, predict, loss_fn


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


def _check_numbers(plan: dict, source, variant: str | None, test: str, k: int | None, draw: int | None, init: str, net: str) -> None:  # noqa: ANN001
    """The cell must be one of the plan; in the real folder every base number of the plan must be the harness's own
    and every variant must be what its name says."""
    guards.require(net == plan["net"], f"the plan is for the network {plan['net']!r}, not {net!r}")
    guards.require(test in plan["tests"], f"{test} is no test of the plan ({plan['tests']})")
    guards.require(init in plan["inits"][test], f"{init!r} is no start of {test} in the plan ({plan['inits'][test]})")
    if k is None:
        guards.require((test, init) in fd_plan.zero_cells(plan), f"the reading of {init} on {test} before any label is no reading of the plan")
    else:
        guards.require(variant in plan["variants"], f"{variant!r} is no variant of the plan ({sorted(plan['variants'])})")
        guards.require((variant, test, k, draw, init) in fd_plan.cells(plan), f"the cell ({variant}, {test}, k = {k}, draw {draw}, {init}) is no cell of the plan: "
                       "this experiment runs the cells that its addendum lists and no other")
        guards.require(draw in plan["draws"] and str(k) in plan["steps"], f"draw {draw} or k = {k} is not in the plan")
        guards.require(plan["draw_ids"][test][str(k)][plan["draws"].index(draw)] == source.draw(test, k, draw),
                       f"the images of draw {draw} (k = {k}, {test}) are not those the addendum lists")
    guards.require(plan["scored_ids"][test] == source.split(test)["val"], f"the scored images of {test} in the addendum are not its validation part")
    guards.require(torch.get_num_threads() == plan["threads"], f"PyTorch runs with {torch.get_num_threads()} threads, the plan says {plan['threads']}: "
                   "set OCTA_EVAL_THREADS and OMP_NUM_THREADS before the start (fd_run_one.py does)")
    if not fd_paths.STRICT:
        return
    guards.require(source is REAL, "in the real folder of the experiment a run uses the real sets; the planted tests have a root of their own (DRAWS_ROOT)")
    guards.require(test in guards.TESTS and net == fd_plan.NET, "the real experiment has four tests and the U-Net")
    guards.require(plan["window_px"] == ex.FEW_CROP and plan["batch"] == train.BATCH and plan["lr_scratch"] == ex.LR_SCRATCH
                   and plan["lr_finetune"] == ex.LR_FINETUNE and plan["seed_base"] == 100 and plan["pretraining_seed"] == ex.SEED and plan["threads"] == 1,
                   "a number of the plan (window, batch, learning rates, seed, threads) is not the harness's")
    guards.require(set(plan["draws"]) <= set(range(ex.DRAWS)), f"the harness has the draws 0 to {ex.DRAWS - 1}")
    for key, steps in plan["steps"].items():
        guards.require(int(key) in ex.KS and steps == ex.steps_few(int(key)), f"the plan's {steps} steps for k = {key} are not the harness's")
    guards.require(plan["primary"][test] == train.primary_key(datasets.INFO[test]), f"the plan's score for {test} is not the harness's primary score")
    want = {"fast": (1, ex.LR_SCRATCH, ex.LR_SCRATCH),  # every arm at the harness's rate of training from scratch (0.002)
            "slow": (1, ex.LR_FINETUNE, ex.LR_FINETUNE)}  # every arm at the harness's rate of training further (0.0003)
    guards.require(set(plan["variants"]) == set(want), f"the variants of the plan are {sorted(plan['variants'])}, not {sorted(want)}")
    for name, v in plan["variants"].items():
        guards.require((v["steps_factor"], v["lr_scratch"], v["lr_pretrained"]) == want[name], f"the variant {name!r} of the plan is not what its name says: "
                       f"{(v['steps_factor'], v['lr_scratch'], v['lr_pretrained'])}, expected {want[name]} (steps factor, rate from scratch, rate from a saved network)")


def _weights(plan: dict, source, test: str, init: str, net: str) -> tuple[Path | None, dict | None]:  # noqa: ANN001
    if init == SCRATCH:
        return None, None
    start = plan["starts"][test][init]
    seed = start["seed"]
    path = source.weights(start)
    if not Path(path).exists():
        raise FileNotFoundError(f"no saved network {path}: a start whose network is missing is trained by its own stage, not here")
    sha = file_sha256(path)
    guards.require(sha == start["sha256"], f"the saved network {path} is not the file the addendum names for {init} on {test} "
                   f"(SHA-256 {sha}, addendum {start['sha256']}): it was trained again or replaced after the rules were fixed")
    return Path(path), {"file": str(path), "sha256": sha, "pretraining_seed": seed, "training": start["training"], "set": start["set"], "start": init}


def few_labels_draws(variant: str, test: str, k: int, draw: int, init: str = SCRATCH, *, net: str = fd_plan.NET, source=None) -> dict:  # noqa: ANN001
    """One cell: k real training images, from scratch or from the saved network of `init`, with the steps and the rate
    of the variant; scored on the validation part."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    _check_numbers(plan, source, variant, test, k, draw, init, net)
    name = fd_plan.record_name({"kind": "few", "variant": variant, "test": test, "k": k, "draw": draw, "init": init})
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
    steps, lr = fd_plan.numbers(plan, variant, k, init)
    seed = plan["seed_base"] + draw
    extra = {
        "stage": "few_labels_draws", "variant": variant, "steps_factor": plan["variants"][variant]["steps_factor"], "steps_of_the_first_test": int(plan["steps"][str(k)]),
        "k": k, "draw": draw, "init": init, "train_ids": ids,
        "train_source": f"{k} real labelled images" + ("" if init == SCRATCH else f" after pre-training on the simulated set {plan['starts'][test][init]['set']} "
                                                       f"(training {plan['starts'][test][init]['training']}, seed {plan['starts'][test][init]['seed']}; start {init})"),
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
    losses = box["losses"]
    guards.require(len(losses) == steps == rec["steps"] and rec["lr"] == lr and float(np.mean(losses[:20])) == rec["loss_first"] and float(np.mean(losses[-50:])) == rec["loss_last"],
                   "the losses that were watched are not the ones the harness trained on (their number, or the means of the first 20 and of the last 50 steps)")
    rec["losses"] = [round(x, 6) for x in losses]
    twentieth = steps // 20
    rec["loss_by_twentieth"] = [float(np.mean(losses[i * twentieth:(i + 1) * twentieth])) for i in range(20)]  # the curve: the mean loss of every twentieth of the steps
    rec["threshold_at_end_of_grid"] = rec["threshold"] in (min(train.THRESHOLDS), max(train.THRESHOLDS))
    rec["output_check"] = output_check(box["scored_probs"], scored, rec["threshold"])
    rec["wider_grid"] = wider_grid(box["select_probs"], chosen, box["scored_probs"], scored, info)
    rec.update(started_utc=started, ended_utc=utc(), wall_s=round(time.time() - t_start, 2))
    save_record(name, rec)
    return load_record(name)


def zero_shot(test: str, init: str, *, net: str = fd_plan.NET, source=None) -> dict:  # noqa: ANN001
    """The saved network of the start `init` on the validation part, not trained further (the row every table starts from)."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    guards.require(init != SCRATCH, "a network from scratch has no zero-shot reading")
    _check_numbers(plan, source, None, test, None, None, init, net)
    name = fd_plan.zero_name(test, init)
    rec = _existing(name, sha)
    if rec is not None:
        return rec
    started, t_start = utc(), time.time()
    info = source.info(test)
    scored = source.val_part(test)
    scored_ids = guards.check_scored(source.split(test), scored)
    weights, weights_note = _weights(plan, source, test, init, net)
    start = plan["starts"][test][init]
    ref = source.zero_reference(start)
    thr = ref["threshold"]
    guards.require(thr == start["zero_threshold"], f"the threshold of the record {ref['record']} ({thr}) is not the one the addendum names ({start['zero_threshold']})")
    guards.require(ref["weights_sha256_in_the_record"] in (None, weights_note["sha256"]), f"the record {ref['record']} names another file than {weights} by its SHA-256")
    # A record that was made in the process that trained the network scored it with its weights in channels_last, as
    # train.fit() leaves them; a record made from the saved file scored it as loaded. The two are the same network, but
    # their outputs differ in the last digits of float32, which moves a pixel or two that sit on the threshold. All
    # eight records of this experiment were made in the training process; the reading is made in that form first and,
    # only if that does not give the record's scores again, as loaded. The form that gives them is recorded.
    t0 = time.perf_counter()
    tried = {}
    for form in ("channels_last", "as_loaded"):
        model = models.build(net)
        model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        if form == "channels_last":
            model = model.to(memory_format=torch.channels_last)
        probs = train.predict(model, scored)
        rows = train.evaluate(probs, scored, thr, info)
        worst = 0.0
        for row in rows:  # the weights file must be the network of that record: the same scores of the same images
            guards.require(row["sid"] in ref["rows"], f"the record {ref['record']} has no score of the validation image {row['sid']}")
            old = ref["rows"][row["sid"]]
            guards.require(set(row) == set(old), f"the record {ref['record']} holds other scores of the image {row['sid']} than the harness gives now ({sorted(set(row) ^ set(old))})")
            worst = max([worst] + [abs(v - old[key]) for key, v in row.items() if key != "sid"])
        tried[form] = worst
        if worst <= ZERO_TOLERANCE:
            break
    eval_time = time.perf_counter() - t0
    guards.require(worst <= ZERO_TOLERANCE, f"{weights} does not give the scores of its record {ref['record']} again on the validation images "
                   f"(largest difference by form of the weights {tried}): the file is not that network, or the code or the pictures have changed. Nothing is written.")
    in_process = form == "channels_last"
    record = {
        "name": name, "test_set": info.name, "table": info.table, "net": net, "parameters": models.count_parameters(model),
        "n_train": 0, "n_select": 0, "n_test": len(scored), "steps": 0, "batch": None, "crop": None, "lr": None, "seed": None,
        "threshold": thr, "select_score": (ref.get("source") or {}).get("select_score"), "primary": train.primary_key(info),
        "eval_time_s": eval_time, "load_average": os.getloadavg()[0], "threads": torch.get_num_threads(), "train_time_s": 0.0,
        "loss_first": None, "loss_last": None, "curve": [],
        "stage": "zero_shot_draws", "variant": "zero", "k": 0, "draw": None, "init": init, "train_ids": [],
        "train_source": f"simulated set {start['set']} (training {start['training']}, seed {start['seed']}), no real label; not trained further",
        "select_on": "simulated validation pictures (the threshold of the network's own record)",
        "scored_on": "validation part alone; no test image", "trained_on": [], "scored_ids": scored_ids, "addendum_sha256": sha, "addendum": str(fd_paths.ADDENDUM),
        "init_weights": weights_note, "fine_tuned_weights_kept": False, "data_source": source.name, "strict": fd_paths.STRICT, "code_sha256": code_hashes(),
        "weights_from_run": ref["record"], "record_kind": ref["record_kind"], "pretraining": ref.get("source"), "largest_difference_to_that_record": worst,
        "largest_difference_by_form_of_the_weights": tried,
        "weights_memory_format": "channels_last, as in the process that trained the network and made its record" if in_process else "as loaded from the file",
        "threshold_at_end_of_grid": thr in (min(train.THRESHOLDS), max(train.THRESHOLDS)), "output_check": output_check(probs, scored, thr), "wider_grid": None,
        "summary": train.summary(rows), "per_image": rows,
        "started_utc": started, "ended_utc": utc(), "wall_s": round(time.time() - t_start, 2),
    }
    save_record(name, record)
    return load_record(name)
