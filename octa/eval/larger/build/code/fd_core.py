"""A WIDER NETWORK IN THE FEW-LABEL TEST (E35): the first test's cell for a network of the plan, from a named saved
network, from a network that this experiment pre-trained, from an untrained network handed in as a file, or from
scratch; the pre-training of a network on a simulated set; the readings with no label. This module loads PyTorch.

A copy of eval/draws/build/code/fd_core.py (the fourth few-label experiment's copy of the first test's module), with
the seven declared changes of the design (section 4.11); they are listed in ../log.md and in logs/diff_fd_core.txt:
  1. THE NETWORK is a field of every job and of the plan (`nets`): `unet` is the harness's own; `unet_w32` is the
     harness's class with the widths 32, 64, 128, registered by name in this process (register_networks; the harness's
     file is not touched) and held against the plan's parameter count.
  2. record names hold the network (fd_plan).
  3. the check 'draws 0 to 2' is 'the draws and identifiers of the plan block', each held against the harness's own
     datasets.few_label_draw and against the training part; the guard (fd_guards.py) is unchanged.
  4. the variant `fastlong` (twice the steps, training from scratch only) and its check.
  5. a start of the kind 'untrained': a file with its SHA-256 and the seed it was built under; no set, no record. A
     start file of another size than the job's network is refused by its shape before any training.
  6. THE COUNTS AT EVERY THRESHOLD (lg_counts): for each scored validation eye and each trained image the pixels marked,
     labelled and both at 103 thresholds; they must give the record's own numbers again or nothing is written.
  7. pretrain(): the harness's recipe for a simulated set (train.run_and_score, 2,000 steps at 0.002, windows of 96 px,
     the threshold from the set's own threshold pictures), the ten validation eyes scored through the guard and no
     others, the network saved in THIS experiment's weights folder (it has seen simulated pictures only).
  Also: a cell that an earlier experiment holds (small network, draws 0 to 2) is compared with that record when it is
  written (`made_again`); zero_shot() also takes a threshold from the 140 real training eyes (reading 2, as the tree
  experiment took it) and reads a network that this experiment made against its own pre-training record.

HOW IT IS THE HARNESS'S TEST. Training and scoring are not written a second time: the harness's own
train.run_and_score() is called with the validation part where few_labels() passes the test part. That function
ends by writing its record into eval/runs; in this process train.save_record is replaced, for the time of the
call, by a function that keeps the record in memory, so nothing is written into the harness's folders (and nothing
is read from them) and the record goes to larger/build/runs/ with every field the harness gives it plus: variant,
trained_on, scored_ids, addendum_sha256, init_weights, the counts, the SHA-256 of the code.

RULES ENFORCED HERE (GuardError; fd_guards.py, the first test's file unchanged): no test part can be loaded in this
process; the trained images are of the training part; the scored images are exactly the validation part and share
nothing with the trained ones. In the real folder of the experiment (fd_paths.STRICT) a run must be a job of the
plan block of the addendum, with the real data, every base number of the plan must be the harness's own constant
and every variant must be what its name says; a record of another addendum is refused, not pooled. The networks
that are trained on real labels are never written to disk, for any test: nothing that saw a real label is kept.

A root of its own (LARGER_ROOT, set by the planted tests only) has an addendum of its own with a plan of its own;
records of such a root can never land in the real runs folder.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import math
import os
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

import fd_paths
import fd_guards as guards

guards.install()  # before the harness can load a real picture in this process

import fd_plan  # noqa: E402
import lg_counts  # noqa: E402
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import simset  # noqa: E402
import torch  # noqa: E402
import train  # noqa: E402

SCRATCH = fd_plan.SCRATCH
CEILING_SHARE = 0.001  # a network is said to have a ceiling when more than this share of the pixels of a picture have its highest output (to 1e-6)
SATURATED = 0.999999  # at or above this the highest output is the sigmoid's own end, not a ceiling
ZERO_TOLERANCE = 1e-9  # a zero-shot reading must give the scores of the network's own record again to this
COUNT_TOLERANCE = 1e-12  # the kept counts must give the record's Dice again to this
EXTRA_THRESHOLDS = (0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998)  # the wider grid adds these to the harness's 0.05 ... 0.95
NETS = {"unet": ((16, 32, 64), 118305), "unet_w32": ((32, 64, 128), 471617)}  # the two networks of the real experiment: widths and parameters
MADE_AGAIN_FIELDS = ("test_set", "net", "parameters", "n_train", "n_select", "n_test", "steps", "batch", "crop", "lr", "seed", "threshold", "select_score", "primary", "threads",
                     "loss_first", "loss_last", "losses", "k", "draw", "train_ids", "trained_on", "scored_ids", "threshold_at_end_of_grid", "output_check", "wider_grid",
                     "summary", "per_image")  # what a cell that an earlier experiment holds must give again, number for number


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hashes() -> dict[str, dict[str, str]]:
    return fd_plan.code_hashes()


def register_networks(plan: dict) -> None:
    """Every network of the plan under its name in models.NETWORKS of THIS process, with the plan's parameter count.
    The small network must be the harness's own entry; a wider one is the harness's class with other widths."""
    for name, spec in plan["nets"].items():
        channels = tuple(int(c) for c in spec["channels"])
        if name == fd_plan.NET:
            guards.require(models.NETWORKS.get(name) is models.SmallUNet, "the small network of the plan must be the harness's own `unet`")
        elif getattr(models.NETWORKS.get(name), "larger_channels", None) != channels:
            guards.require(name not in models.NETWORKS, f"the harness has a network {name!r} already: a wider network gets a name of its own")

            def maker(ch: tuple = channels):  # noqa: ANN202
                return models.SmallUNet(ch)

            maker.larger_channels = channels
            models.NETWORKS[name] = maker
        n = models.count_parameters(models.build(name))
        guards.require(n == spec["parameters"], f"the network {name!r} has {n} parameters, the plan says {spec['parameters']}")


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
        """The record of the run that trained the network, in one of four forms (fd_plan.RECORD_KINDS): its threshold,
        taken from the simulated threshold pictures of its set (reading 1 of the tree experiment), its scores of the real
        validation images, and the numbers of its training."""
        path = Path(start["record"])
        guards.require(paths.RUNS.resolve() not in path.resolve().parents, f"refused: {path} lies in eval/runs, whose records hold test-part scores; the development record is the one to read")
        if not path.exists():
            raise FileNotFoundError(f"no record {path} of the training that made the saved network {start['file']}")
        rec = json.loads(path.read_text())
        kind = start["record_kind"]
        guards.require(kind in fd_plan.RECORD_KINDS, f"{kind!r} is no form of a record that this experiment reads")
        if kind == "tree_check":  # verify/code/v_train.py of the tree experiment: direct calls of the harness; reading 1
            thr, rows, folder, select = rec["threshold_1"], rec["per_image_1"], rec.get("set_folder"), rec.get("select_score_1")
        else:  # the tree builder's record (tt_core.py), the harness's development record and this experiment's pre-training record: the harness's own fields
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


def kept_counts(scored_probs: list, scored: list, rec: dict, info, select_probs: list | None = None, select: list | None = None) -> dict:  # noqa: ANN001
    """The pixels marked, labelled and both at every threshold (lg_counts: 103 thresholds), for each scored validation
    eye and, where a run chose its threshold on real images, for each of those. Numbers only. They must give the
    record's own numbers again: the Dice of every scored eye at the chosen threshold, on both grids, and the harness's
    choice of the threshold with its score on the trained images, on both grids. Otherwise nothing is written."""
    guards.require(info.label_kind == "mask", "the counts per threshold are kept for mask labels, whose score is Dice")
    guards.require([float(t) for t in train.THRESHOLDS] == list(lg_counts.HARNESS_GRID) and train.THRESHOLD_TIE == lg_counts.THRESHOLD_TIE
                   and tuple(EXTRA_THRESHOLDS) == lg_counts.EXTRA_THRESHOLDS, "the grids of lg_counts are not the harness's grid and the wider grid of this cell")
    sc = lg_counts.count(scored_probs, scored)
    out = {"what": "per picture: pixels that count, pixels labelled, and at every threshold the pixels marked (output >= threshold) and the pixels both mark; "
                   "thresholds: the harness's grid, the wider grid and 0.01 to 0.99 in steps of 0.01",
           "thresholds": sc["thresholds"], "scored": sc["images"]}
    guards.require([im["sid"] for im in sc["images"]] == [r["sid"] for r in rec["per_image"]], "the counts are not of the scored images in their order")
    worst = max(abs(a - r["dice"]) for a, r in zip(lg_counts.dice_at(sc, rec["threshold"]), rec["per_image"]))
    share = max(max(abs(im["marked"][lg_counts.index_of(sc, rec["threshold"])] / im["pixels"] - r["pred_fraction"]), abs(im["labelled"] / im["pixels"] - r["label_fraction"]))
                for im, r in zip(sc["images"], rec["per_image"]))
    check = {"largest_difference_of_dice_to_the_record_at_its_threshold": worst, "largest_difference_of_the_marked_and_labelled_shares": share}
    guards.require(worst <= COUNT_TOLERANCE and share <= COUNT_TOLERANCE, f"the kept counts do not give the record's Dice or shares of the scored images again ({check})")
    if rec.get("wider_grid"):
        worst_w = max(abs(a - r["dice"]) for a, r in zip(lg_counts.dice_at(sc, rec["wider_grid"]["threshold"]), rec["wider_grid"]["per_image"]))
        check["largest_difference_of_dice_on_the_wider_grid"] = worst_w
        guards.require(worst_w <= COUNT_TOLERANCE, f"the kept counts do not give the record's Dice on the wider grid again ({worst_w})")
    if select_probs is not None:
        tr = lg_counts.count(select_probs, select)
        out["trained"] = tr["images"]
        thr, score = lg_counts.choose(tr, lg_counts.HARNESS_GRID)
        thr_w, score_w = lg_counts.choose(tr, lg_counts.WIDER_GRID)
        check.update(threshold_from_the_counts=thr, score_on_the_trained_images_from_the_counts=score, wider_threshold_from_the_counts=thr_w, wider_score_from_the_counts=score_w)
        guards.require(thr == rec["threshold"] and abs(score - rec["select_score"]) <= COUNT_TOLERANCE,
                       f"the harness's threshold rule on the kept counts of the trained images gives ({thr}, {score}), the record has ({rec['threshold']}, {rec['select_score']})")
        guards.require(thr_w == rec["wider_grid"]["threshold"] and abs(score_w - rec["wider_grid"]["select_score"]) <= COUNT_TOLERANCE,
                       f"the rule on the wider grid gives ({thr_w}, {score_w}) on the kept counts, the record has ({rec['wider_grid']['threshold']}, {rec['wider_grid']['select_score']})")
    out["check"] = check
    return out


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


def _check_numbers(plan: dict, source, variant: str | None, test: str, k: int | None, draw: int | None, init: str | None, net: str, pre: tuple | None = None) -> None:  # noqa: ANN001
    """The job must be one of the plan; in the real folder every base number of the plan must be the harness's own
    and every variant must be what its name says. `pre` = (set, seed, check) for a pre-training."""
    guards.require(net in plan["nets"], f"{net!r} is no network of the plan ({sorted(plan['nets'])})")
    guards.require(test in plan["tests"], f"{test} is no test of the plan ({plan['tests']})")
    if pre is not None:
        guards.require((test, *pre[:2], net, bool(pre[2])) in fd_plan.pretrainings(plan), f"the pre-training of {net} on the set {pre[0]} with seed {pre[1]}"
                       f"{' (the check of the gate)' if pre[2] else ''} is no pre-training of the plan")
    elif k is None:
        guards.require(init in plan["inits"] and (test, init, net) in fd_plan.zero_cells(plan), f"the reading of {init} ({net}) on {test} before any label is no reading of the plan")
    else:
        guards.require(variant in plan["variants"], f"{variant!r} is no variant of the plan ({sorted(plan['variants'])})")
        guards.require((variant, test, k, draw, init, net) in fd_plan.cells(plan), f"the cell ({variant}, {test}, k = {k}, draw {draw}, {init}, {net}) is no cell of the plan: "
                       "this experiment runs the cells that its addendum lists and no other")
        guards.require(draw in plan["draws"] and str(k) in plan["steps"], f"draw {draw} or k = {k} is not in the plan")
        guards.require(plan["draw_ids"][test][str(k)][plan["draws"].index(draw)] == source.draw(test, k, draw),
                       f"the images of draw {draw} (k = {k}, {test}) are not those the addendum lists")
    guards.require(plan["scored_ids"][test] == source.split(test)["val"], f"the scored images of {test} in the addendum are not its validation part")
    guards.require(torch.get_num_threads() == plan["threads"], f"PyTorch runs with {torch.get_num_threads()} threads, the plan says {plan['threads']}: "
                   "set OCTA_EVAL_THREADS and OMP_NUM_THREADS before the start (fd_run_one.py does)")
    if not fd_paths.STRICT:
        return
    guards.require(source is REAL, "in the real folder of the experiment a run uses the real sets; the planted tests have a root of their own (LARGER_ROOT)")
    guards.require(test == "octa500_3m" and test in guards.TESTS and plan["tests"] == ["octa500_3m"], "the real experiment has one test, OCTA-500 3 mm")
    guards.require({n: (tuple(s["channels"]), s["parameters"]) for n, s in plan["nets"].items()} == NETS, f"the networks of the real experiment are {NETS}")
    guards.require(plan["window_px"] == ex.FEW_CROP and plan["batch"] == train.BATCH and plan["lr_scratch"] == ex.LR_SCRATCH
                   and plan["lr_finetune"] == ex.LR_FINETUNE and plan["seed_base"] == 100 and plan["threads"] == 1,
                   "a number of the plan (window, batch, learning rates, seed, threads) is not the harness's")
    train_part = set(guards.sids(test, "train"))  # the draws and identifiers of the plan block: each the harness's own draw, each of the training part
    listed = plan["draw_ids"][test][str(plan["k"])]
    guards.require(plan["k"] == 5 and list(plan["steps"]) == ["5"] and len(plan["draws"]) == len(set(plan["draws"])) == len(listed), "the plan is for five labels, with one list of images per draw")
    for d, ids in zip(plan["draws"], listed):
        guards.require(isinstance(d, int) and d >= 0 and ids == datasets.few_label_draw(test, plan["k"], d), f"the images the plan lists for draw {d} are not the harness's own draw {d}")
        guards.require(len(ids) == plan["k"] and set(ids) <= train_part, f"an image of draw {d} is not of the training part: {sorted(set(ids) - train_part)}")
    for key, steps in plan["steps"].items():
        guards.require(int(key) in ex.KS and steps == ex.steps_few(int(key)), f"the plan's {steps} steps for k = {key} are not the harness's")
    guards.require(plan["primary"][test] == train.primary_key(datasets.INFO[test]), f"the plan's score for {test} is not the harness's primary score")
    want = {"fast": (1, ex.LR_SCRATCH, ex.LR_SCRATCH, "all"),  # every arm at the harness's rate of training from scratch (0.002)
            "slow": (1, ex.LR_FINETUNE, ex.LR_FINETUNE, "all"),  # every arm at the harness's rate of training further (0.0003)
            "fastlong": (2, ex.LR_SCRATCH, ex.LR_SCRATCH, [SCRATCH])}  # training from scratch at 0.002 with twice the steps: the harness's schedule over 1,200 steps
    guards.require(set(plan["variants"]) == set(want), f"the variants of the plan are {sorted(plan['variants'])}, not {sorted(want)}")
    for name, v in plan["variants"].items():
        guards.require((v["steps_factor"], v["lr_scratch"], v["lr_pretrained"], v["inits"]) == want[name], f"the variant {name!r} of the plan is not what its name says: "
                       f"{(v['steps_factor'], v['lr_scratch'], v['lr_pretrained'], v['inits'])}, expected {want[name]} (steps factor, rate from scratch, rate from a saved network, starts)")
    p = plan["pretraining"]
    guards.require(p["steps"] == ex.STEPS_SIM and p["lr"] == ex.LR_SCRATCH and p["batch"] == train.BATCH and p["window_px"] == datasets.INFO[test].crop and p["seeds"] == [0, 1],
                   "a number of the plan's pre-training (steps, rate, batch, window, seeds) is not the harness's recipe for a simulated set")


def _check_shapes(path: Path, net: str) -> None:
    """A start file must be a network of the job's size: the same tensors of the same shapes. Refused before any training."""
    state = torch.load(path, map_location="cpu", weights_only=True)
    want = {key: tuple(v.shape) for key, v in models.build(net).state_dict().items()}
    got = {key: tuple(v.shape) for key, v in state.items()}
    guards.require(got == want, f"the file {path} is no network of the size {net!r}: {sum(got.get(key) != s for key, s in want.items())} of its {len(want)} tensors have another shape or are missing")


def _weights(plan: dict, source, test: str, init: str, net: str, draw: int | None = None, sha_addendum: str | None = None) -> tuple[Path | None, dict | None]:  # noqa: ANN001
    if init == SCRATCH:
        return None, None
    if init in fd_plan.UNTRAINED:  # an untrained network handed in as a file: it has seen no picture
        by_draw = plan["untrained"].get(net, {}).get(init, {})
        guards.require(str(draw) in by_draw, f"the plan names no untrained file for {init}, {net}, draw {draw}")
        u = by_draw[str(draw)]
        path = Path(u["file"])
        if not path.exists():
            raise FileNotFoundError(f"no untrained network {path}")
        sha = file_sha256(path)
        guards.require(sha == u["sha256"], f"the untrained network {path} is not the file the addendum names for {init}, {net}, draw {draw} (SHA-256 {sha}, addendum {u['sha256']})")
        _check_shapes(path, net)
        return path, {"file": str(path), "sha256": sha, "origin": "untrained", "seed_of_the_initialisation": u["seed"], "pretraining_seed": None, "set": None, "start": init,
                      "what": f"an untrained network of the size {net} built under the seed {u['seed']} and handed in as a file; it has seen no picture"}
    start = plan["starts"][test][net][init]
    if start["origin"] == "saved":
        path = source.weights(start)
        if not Path(path).exists():
            raise FileNotFoundError(f"no saved network {path}: a start whose network is missing is trained by its own stage, not here")
        sha = file_sha256(path)
        guards.require(sha == start["sha256"], f"the saved network {path} is not the file the addendum names for {init} ({net}) on {test} "
                       f"(SHA-256 {sha}, addendum {start['sha256']}): it was trained again or replaced after the rules were fixed")
        note = {"file": str(path), "sha256": sha, "origin": "saved by an earlier stage", "pretraining_seed": start["seed"], "set": start["set"], "start": init,
                "record": start["record"], "record_kind": start["record_kind"]}
    else:  # pre-trained by this experiment (block P1): the file and its record lie in this experiment's folders, the record made under this addendum
        name = fd_plan.pre_name(test, net, start["set"], start["seed"])
        path, rec_path = fd_paths.WEIGHTS / f"{name}.pt", record_path(name)
        if not path.exists() or not rec_path.exists():
            raise FileNotFoundError(f"no pre-trained network {path} with its record {rec_path}: the pre-trainings of block P1 come first")
        rec = json.loads(rec_path.read_text())
        guards.require(rec.get("addendum_sha256") == sha_addendum, f"the pre-training record {rec_path} was made under another addendum ({rec.get('addendum_sha256')})")
        sha = file_sha256(path)
        guards.require(sha == (rec.get("weights") or {}).get("sha256"), f"the network {path} is not the file its pre-training record names (SHA-256 {sha})")
        guards.require(rec.get("sim_fingerprint") == plan["sim_sets"][start["set"]]["fingerprint"] and rec.get("net") == net and rec.get("seed") == start["seed"]
                       and rec.get("steps") == plan["pretraining"]["steps"] and rec.get("lr") == plan["pretraining"]["lr"],
                       f"the pre-training record {rec_path} is not of the plan's set {start['set']}, network {net}, seed {start['seed']} and recipe")
        note = {"file": str(path), "sha256": sha, "origin": "pre-trained by this experiment on simulated pictures alone", "pretraining_seed": start["seed"], "set": start["set"], "start": init,
                "record": str(rec_path), "record_kind": "larger_pre"}
    _check_shapes(Path(path), net)
    return Path(path), note


def _same(a: float, b: float) -> bool:
    return a == b or (math.isnan(a) and math.isnan(b))


def _keep_losses(rec: dict, losses: list[float], steps: int, lr: float) -> None:
    """The loss of every step into the record, after it was held against the harness's own two means."""
    guards.require(len(losses) == steps == rec["steps"] and rec["lr"] == lr and _same(float(np.mean(losses[:20])), rec["loss_first"]) and _same(float(np.mean(losses[-50:])), rec["loss_last"]),
                   "the losses that were watched are not the ones the harness trained on (their number, or the means of the first 20 and of the last 50 steps)")
    rec["losses"] = [round(x, 6) for x in losses]
    rec["loss_not_finite"] = bool(not all(math.isfinite(x) for x in losses))
    twentieth = steps // 20
    rec["loss_by_twentieth"] = [float(np.mean(losses[i * twentieth:(i + 1) * twentieth])) for i in range(20)]  # the curve: the mean loss of every twentieth of the steps
    rec["s_per_step"] = rec["train_time_s"] / steps


def made_again(plan: dict, rec: dict, variant: str, test: str, draw: int, init: str, net: str) -> dict | None:
    """For a cell that an earlier experiment holds (small network, draws 0 to 2; the plan's `made_again`): is this
    record that record again, number for number? None for a cell that is new. The earlier record is a validation-part
    record of the third or fourth experiment; never one of eval/runs."""
    m = plan["made_again"]
    if not (net == m["net"] and draw in m["draws"] and variant in m["variants"] and init in m["records"].get(test, {})):
        return None
    spec = m["records"][test][init]
    path = Path(spec["folder"]) / (spec["name"].format(variant=variant, draw=draw) + ".json")
    guards.require(paths.RUNS.resolve() not in path.resolve().parents and paths.RUNS_DEV.resolve() not in path.resolve().parents, f"refused: {path} lies in the harness's runs folders")
    if not path.exists():
        return {"record": str(path), "found": False, "equal": False, "differ": ["the earlier record is missing"], "fields": list(MADE_AGAIN_FIELDS)}
    old = json.loads(path.read_text())
    new = json.loads(json.dumps({f: rec.get(f) for f in MADE_AGAIN_FIELDS}))
    differ = [f for f in MADE_AGAIN_FIELDS if new.get(f) != old.get(f)]
    return {"record": str(path), "found": True, "equal": not differ, "differ": differ, "fields": list(MADE_AGAIN_FIELDS), "addendum_sha256_of_that_record": old.get("addendum_sha256"),
            "start_in_that_record": old.get("init")}


def few_labels_larger(variant: str, test: str, k: int, draw: int, init: str = SCRATCH, *, net: str, source=None) -> dict:  # noqa: ANN001
    """One cell: k real training images, the network `net`, from scratch, from an untrained file or from the network of
    `init`, with the steps and the rate of the variant; scored on the validation part."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    register_networks(plan)
    _check_numbers(plan, source, variant, test, k, draw, init, net)
    name = fd_plan.record_name({"kind": "few", "variant": variant, "test": test, "k": k, "draw": draw, "init": init, "net": net})
    rec = _existing(name, sha)
    if rec is not None:
        return rec
    started, t_start, load_start = utc(), time.time(), os.getloadavg()[0]
    info = replace(source.info(test), crop=plan["window_px"])
    pool = source.train_pool(test)
    guards.require(k <= len(pool), f"{test} has {len(pool)} training images, fewer than k = {k}")
    ids = source.draw(test, k, draw)
    chosen = datasets.subset(pool, ids)
    scored = source.val_part(test)
    who = guards.check_run(source.split(test), chosen, scored)
    init_weights, weights_note = _weights(plan, source, test, init, net, draw, sha)
    steps, lr = fd_plan.numbers(plan, variant, k, init)
    seed = plan["seed_base"] + draw
    if init == SCRATCH:
        how = {"kind": "the harness's own initialisation", "seed": seed, "file_sha256": None}
        source_note = ""
    elif init in fd_plan.UNTRAINED:
        how = {"kind": "an untrained network handed in as a file", "seed": weights_note["seed_of_the_initialisation"], "file_sha256": weights_note["sha256"]}
        source_note = f" from an untrained network built under the seed {how['seed']} (start {init}; no picture seen before)"
    else:
        start = plan["starts"][test][net][init]
        how = {"kind": weights_note["origin"], "seed": start["seed"], "file_sha256": weights_note["sha256"]}
        source_note = f" after pre-training on the simulated set {start['set']} (seed {start['seed']}; start {init})"
    extra = {
        "stage": "few_labels_larger", "variant": variant, "steps_factor": plan["variants"][variant]["steps_factor"], "steps_of_the_first_test": int(plan["steps"][str(k)]),
        "k": k, "draw": draw, "init": init, "train_ids": ids, "net_channels": list(plan["nets"][net]["channels"]), "initialisation": how,
        "train_source": f"{k} real labelled images" + source_note,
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
    guards.require(rec["net"] == net and rec["parameters"] == plan["nets"][net]["parameters"] and rec["seed"] == seed, "the record is not of the job's network and seed")
    guards.require(json.dumps(train.evaluate(box["scored_probs"], scored, rec["threshold"], info)) == json.dumps(rec["per_image"]),
                   "the outputs that were watched are not the ones the harness scored")
    _keep_losses(rec, box["losses"], steps, lr)
    rec["threshold_at_end_of_grid"] = rec["threshold"] in (min(train.THRESHOLDS), max(train.THRESHOLDS))
    rec["output_check"] = output_check(box["scored_probs"], scored, rec["threshold"])
    rec["wider_grid"] = wider_grid(box["select_probs"], chosen, box["scored_probs"], scored, info)
    rec["counts"] = kept_counts(box["scored_probs"], scored, rec, info, box["select_probs"], chosen)
    rec["made_again"] = made_again(plan, rec, variant, test, draw, init, net)
    rec.update(started_utc=started, ended_utc=utc(), wall_s=round(time.time() - t_start, 2), load_average_at_start=load_start, load_average_at_end=os.getloadavg()[0])
    save_record(name, rec)
    return load_record(name)


def pretrain(test: str, set_name: str, seed: int, *, net: str, check: bool = False, source=None) -> dict:  # noqa: ANN001
    """One pre-training: the network `net` on the simulated set `set_name` by the harness's recipe (what
    experiments.simulated does, call for call: simset.load of the training and of the threshold part of the set,
    train.run_and_score with the plan's steps and rate, the threshold chosen on the set's own threshold pictures), with
    three differences in what is KEPT or READ: the record goes to this experiment's runs folder and the network to its
    weights folder (never eval/runs, eval/runs_dev or eval/weights); the pictures scored at the end are the ten
    validation eyes, through the guard, and no others; and no record of the harness's folders is looked at
    (experiments.simulated opens the records of its tag in eval/runs; this route does not call it).
    `check`: the gate's pre-training, made to be held against a saved file; no cell starts from it."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    register_networks(plan)
    _check_numbers(plan, source, None, test, None, None, None, net, pre=(set_name, seed, check))
    name = fd_plan.pre_name(test, net, set_name, seed, check)
    rec = _existing(name, sha)
    if rec is not None:
        kept = fd_paths.WEIGHTS / f"{name}.pt"
        guards.require(kept.exists() and file_sha256(kept) == rec["weights"]["sha256"], f"the record {record_path(name)} is there, but {kept} is missing or is not the network it names: "
                       "move the record away to make the pre-training again (it gives the same network)")
        return rec
    started, t_start, load_start = utc(), time.time(), os.getloadavg()[0]
    info = source.info(test)
    s = plan["sim_sets"][set_name]
    folder = Path(s["folder"])
    meta = simset.read_meta(folder)
    fingerprint = simset.fingerprint(folder, info.policy)  # before the pictures are read, as experiments.simulated does
    guards.require(fingerprint == s["fingerprint"], f"the set in {folder} is not the set the addendum names as {set_name} (fingerprint {fingerprint}, addendum {s['fingerprint']}): "
                   "a picture or a label was changed after the rules were fixed")
    val_s, warnings = simset.load(folder, info, "val")
    train_s, _ = simset.load(folder, info, "train")
    guards.require(len(train_s) == s["n_train"] and len(val_s) == s["n_select"], f"the set {set_name} has {len(train_s)} + {len(val_s)} pictures, the plan says {s['n_train']} + {s['n_select']}")
    scored = source.val_part(test)
    split = source.split(test)
    scored_ids = guards.check_scored(split, scored)
    real_ids = set(split["train"]) | set(split["val"]) | set(split.get("test", []))
    guards.require(not ({x.sid for x in train_s + val_s} & real_ids), "refused: a picture of the simulated set carries the identifier of a real image")
    real_keys = {guards.picture_key(x) for x in scored}
    guards.require(not any(guards.picture_key(x) in real_keys for x in train_s + val_s), "refused: a picture of the simulated set is, pixel for pixel, a scored real picture")
    guards.require(fd_paths.WEIGHTS.resolve() != paths.WEIGHTS.resolve(), "refused: a network of this stage never goes into the harness's weights folder")
    weights = fd_paths.WEIGHTS / f"{name}.pt"
    steps, lr = int(plan["pretraining"]["steps"]), float(plan["pretraining"]["lr"])
    extra = {
        "stage": "pretraining_larger", "variant": "pre", "k": 0, "draw": None, "init": f"{set_name}_s{seed}", "net_channels": list(plan["nets"][net]["channels"]), "check_only": bool(check),
        "train_source": f"simulated set {set_name} ({s['kind']}), no real label", "select_on": "the set's own threshold pictures (the last tenth of its sorted pictures)",
        "sim_set": set_name, "sim_kind": s["kind"], "sim_folder": str(folder), "sim_name": meta["name"], "sim_role": meta.get("role", "simulator"), "sim_policy": info.policy,
        "sim_fingerprint": fingerprint, "warnings": warnings, "sim_label_fraction": float(sum(x.target.mean() for x in train_s) / len(train_s)),
        "scored_on": "validation part alone; no test image; no real image was trained on", "trained_on": "simulated pictures only", "train_ids": [], "scored_ids": scored_ids,
        "addendum_sha256": sha, "addendum": str(fd_paths.ADDENDUM), "data_source": source.name, "strict": fd_paths.STRICT, "code_sha256": code_hashes(),
    }
    with harness_call(select=val_s, scored=scored) as box:
        train.run_and_score(name, info, net, train_s, val_s, scored, steps, lr, seed, extra, save_weights=weights)
    rec = box["record"]
    guards.require(not train.record_path(name).exists(), f"a record {name} lies in the harness's runs folder: nothing of this stage may be written there")
    guards.require([r["sid"] for r in rec["per_image"]] == scored_ids and rec["n_test"] == len(scored) and rec["n_train"] == s["n_train"] and rec["n_select"] == s["n_select"],
                   "the record does not hold exactly the validation images, or not the set's training and threshold pictures")
    guards.require(rec["net"] == net and rec["parameters"] == plan["nets"][net]["parameters"] and rec["seed"] == seed and rec["crop"] == plan["pretraining"]["window_px"],
                   "the record is not of the job's network, seed and window")
    guards.require(json.dumps(train.evaluate(box["scored_probs"], scored, rec["threshold"], info)) == json.dumps(rec["per_image"]),
                   "the outputs that were watched are not the ones the harness scored")
    _keep_losses(rec, box["losses"], steps, lr)
    rec["threshold_at_end_of_grid"] = rec["threshold"] in (min(train.THRESHOLDS), max(train.THRESHOLDS))
    rec["output_check"] = output_check(box["scored_probs"], scored, rec["threshold"])
    rec["wider_grid"] = None
    rec["counts"] = kept_counts(box["scored_probs"], scored, rec, info)
    rec["weights"] = {"file": str(weights), "sha256": file_sha256(weights), "trained_on": "simulated pictures only"}
    rec.update(torch=torch.__version__, started_utc=started, ended_utc=utc(), wall_s=round(time.time() - t_start, 2), load_average_at_start=load_start, load_average_at_end=os.getloadavg()[0])
    save_record(name, rec)
    return load_record(name)


def zero_shot(test: str, init: str, *, net: str, source=None) -> dict:  # noqa: ANN001
    """The network of the start `init` on the validation part, not trained further (the row every table starts from):
    at the threshold of its own pre-training record (reading 1; it must give that record's scores again) and at the
    threshold that the harness's rule takes from the 140 real TRAINING eyes on the wider grid (reading 2, as the tree
    experiment took it). No validation image has a say in either threshold; nothing is trained."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    register_networks(plan)
    guards.require(init not in fd_plan.FROM_SCRATCH, "a network that has seen no picture has no zero-shot reading")
    _check_numbers(plan, source, None, test, None, None, init, net)
    name = fd_plan.zero_name(test, net, init)
    rec = _existing(name, sha)
    if rec is not None:
        return rec
    started, t_start = utc(), time.time()
    info = source.info(test)
    scored = source.val_part(test)
    scored_ids = guards.check_scored(source.split(test), scored)
    real_train = source.train_pool(test)
    guards.require([x.sid for x in real_train] == source.split(test)["train"], "the images that give the second threshold are not exactly the training part")
    weights, weights_note = _weights(plan, source, test, init, net, None, sha)
    start = plan["starts"][test][net][init]
    if start["origin"] == "made":
        start = {**start, "file": str(weights), "record": weights_note["record"], "record_kind": "larger_pre", "zero_threshold": None}
    ref = source.zero_reference(start)
    thr = ref["threshold"]
    guards.require(start["zero_threshold"] is None or thr == start["zero_threshold"], f"the threshold of the record {ref['record']} ({thr}) is not the one the addendum names ({start['zero_threshold']})")
    guards.require(ref["weights_sha256_in_the_record"] in (None, weights_note["sha256"]), f"the record {ref['record']} names another file than {weights} by its SHA-256")
    # A record that was made in the process that trained the network scored it with its weights in channels_last, as
    # train.fit() leaves them; a record made from the saved file scored it as loaded. The two are the same network, but
    # their outputs differ in the last digits of float32, which moves a pixel or two that sit on the threshold. The
    # reading is made in the first form and, only if that does not give the record's scores again, as loaded. The form
    # that gives them is recorded.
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
    guards.require(worst <= ZERO_TOLERANCE, f"{weights} does not give the scores of its record {ref['record']} again on the validation images "
                   f"(largest difference by form of the weights {tried}): the file is not that network, or the code or the pictures have changed. Nothing is written.")
    in_process = form == "channels_last"
    second = wider_grid(train.predict(model, real_train), real_train, probs, scored, info)  # the same network in the same form; the 140 training eyes give a threshold and nothing else
    grid = sorted(set(train.THRESHOLDS) | set(EXTRA_THRESHOLDS))
    second["threshold_at_end_of_grid"] = second["threshold"] in (grid[0], grid[-1])
    second["threshold_from"] = f"the real training part ({len(real_train)} images), the harness's choose_threshold on the grid 0.05 to 0.95 widened by this cell's thresholds"
    eval_time = time.perf_counter() - t0
    record = {
        "name": name, "test_set": info.name, "table": info.table, "net": net, "net_channels": list(plan["nets"][net]["channels"]), "parameters": models.count_parameters(model),
        "n_train": 0, "n_select": 0, "n_test": len(scored), "steps": 0, "batch": None, "crop": None, "lr": None, "seed": None,
        "threshold": thr, "select_score": (ref.get("source") or {}).get("select_score"), "primary": train.primary_key(info),
        "eval_time_s": eval_time, "load_average": os.getloadavg()[0], "threads": torch.get_num_threads(), "train_time_s": 0.0,
        "loss_first": None, "loss_last": None, "curve": [],
        "stage": "zero_shot_larger", "variant": "zero", "k": 0, "draw": None, "init": init, "train_ids": [],
        "train_source": f"simulated set {start['set']} (seed {start['seed']}), no real label; not trained further",
        "select_on": "simulated threshold pictures of the network's own set (the threshold of its own record); reading 2: the real training part",
        "scored_on": "validation part alone; no test image", "trained_on": [], "scored_ids": scored_ids, "threshold_part_ids": [x.sid for x in real_train],
        "addendum_sha256": sha, "addendum": str(fd_paths.ADDENDUM),
        "init_weights": weights_note, "fine_tuned_weights_kept": False, "data_source": source.name, "strict": fd_paths.STRICT, "code_sha256": code_hashes(),
        "weights_from_run": ref["record"], "record_kind": ref["record_kind"], "pretraining": ref.get("source"), "largest_difference_to_that_record": worst,
        "largest_difference_by_form_of_the_weights": tried,
        "weights_memory_format": "channels_last, as in the process that trained the network and made its record" if in_process else "as loaded from the file",
        "threshold_at_end_of_grid": thr in (min(train.THRESHOLDS), max(train.THRESHOLDS)), "output_check": output_check(probs, scored, thr), "wider_grid": None,
        "reading_2": second, "summary": train.summary(rows), "per_image": rows,
    }
    record["counts"] = kept_counts(probs, scored, record, info)
    record.update(started_utc=started, ended_utc=utc(), wall_s=round(time.time() - t_start, 2))
    save_record(name, record)
    return load_record(name)
