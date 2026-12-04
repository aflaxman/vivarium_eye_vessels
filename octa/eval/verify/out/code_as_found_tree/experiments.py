"""The experiments, each as a function that writes one run record (and skips it if it exists).

  filter_baseline(test, method)             classical filter, parameters from training images
  supervised(test, net)                     network trained on all real training labels
  simulated(folder, tag, test, net, seed)   network trained on a simulated set only
  few_labels(test, net, k, draw, init)      k real labelled images, from scratch or from the
                                            weights of simulated(tag) ("init" = "scratch" or tag)

All of these score the real TEST part. The development mode scores the real training and
validation parts instead (DEV_PARTS), for methods that never saw a real label of them:

  simulated(..., part="dev")                the same network, record dev__sim__... in runs_dev/
  filter_dev(test, method)                  the filter with the parameters of its test-part record
                                            (they were searched on training images, so its score on
                                            the training part is optimistic; the validation part is clean)

A network that a run on simulated images trained and saved is not trained a second time for the
other part: its weights are loaded, shown to be the network of the first record (same threshold,
same score on the simulated validation images) and scored.

Sizes of the runs (fixed after timing pilot runs; see protocol.md):
  STEPS_FULL   steps of batch 4 for training on all real labels of a set
  STEPS_SIM    steps for training on a simulated set
  STEPS_FEW    steps for k real images, the same from scratch and after pre-training
  FEW_CROP     the few-label runs use windows of 64 px (2.25 times cheaper per step)
"""
from __future__ import annotations

import os
import sys
import time
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import filters  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import simset  # noqa: E402
import train  # noqa: E402

TESTS = ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m")
NETS = ("unet", "frnet")
KS = (1, 2, 5, 10, 20)
DRAWS = 3
STEPS_FULL = {"giarratano": 1000, "rose1_svc": 1500, "rose1_dvc": 1500, "rose1_svc_dvc": 1500, "rose1_svc_thick": 1500,
              "octa500_3m": 2000}
STEPS_SIM = 2000
STEPS_FEW = {1: 500, 2: 500, 5: 600, 10: 800, 20: 1000}
FEW_CROP = 64
LR_SCRATCH = 2e-3
LR_FINETUNE = 3e-4  # chosen on validation parts: pilot_finetune.py
SEED = 0
DEV_PARTS = ("train", "val")  # the real parts that the development mode scores on; never "test"
DEV_NOTE = "development part: the real training and validation parts, no test image"


def steps_few(k: int) -> int:
    return STEPS_FEW[k]


@lru_cache(maxsize=None)
def real(test: str, part: str) -> tuple:
    return tuple(datasets.load(test, part))


def dev_part(test: str) -> list:
    """The development part of a test set: its real training and validation parts, in that order."""
    return [s for part in DEV_PARTS for s in real(test, part)]


def dev_ids(test: str) -> dict[str, list[str]]:
    """The identifiers of the samples of the development part, by real part (as the records carry them)."""
    return {part: [s.sid for s in real(test, part)] for part in DEV_PARTS}


def weights_path(tag: str, test: str, net: str, seed: int = SEED) -> Path:
    return paths.WEIGHTS / f"{tag}__{test}__{net}__s{seed}.pt"


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def filter_baseline(test: str, method: str) -> dict:
    name = f"filter__{test}__{method}"
    if train.have(name):
        return train.load_record(name)
    info = datasets.INFO[test]
    rec = filters.run(method, info, list(real(test, "train")), list(real(test, "test")))
    rec.update(stage="filter", test_set=test, table=info.table, primary=train.primary_key(info),
               n_test=len(rec["per_image"]), summary=train.summary(rec["per_image"]))
    train.save_record(name, rec)
    log(f"{name}: {rec['primary']} {rec['summary'][rec['primary']]['mean']:.4f} params {rec['params']} cut {rec['cut']} "
        f"min_size {rec['min_size']} ({rec['search_time_s']:.0f} s)")
    return rec


def supervised(test: str, net: str, seed: int = SEED, steps: int | None = None, curve_every: int = 0, name: str | None = None) -> dict:
    name = name or f"sup__{test}__{net}__s{seed}"
    if train.have(name):
        return train.load_record(name)
    info = datasets.INFO[test]
    rec = train.run_and_score(
        name, info, net, list(real(test, "train")), list(real(test, "val")), list(real(test, "test")),
        steps or STEPS_FULL[test], LR_SCRATCH, seed,
        {"stage": "supervised", "train_source": "real labels, whole training part", "select_on": "real validation part"},
        curve_every=curve_every,
    )
    _say(rec)
    return rec


def filter_dev(test: str, method: str) -> dict:
    """A classical filter on the development part, with the parameters of its test-part record. No search."""
    name = f"{paths.DEV_PREFIX}filter__{test}__{method}"
    if train.have(name):
        return train.load_record(name)
    source = f"filter__{test}__{method}"
    if not train.have(source):
        raise FileNotFoundError(f"no record {source}: the parameters of the filter are searched by filter_baseline() (run_all.py --only filters)")
    base = train.load_record(source)
    info = datasets.INFO[test]
    t0 = time.perf_counter()
    rows = filters.apply(method, base["params"], base["cut"], base["min_size"], dev_part(test), info)
    ids = dev_ids(test)
    searched = set(base.get("search_ids") or [])
    rec = {"method": method, "search": base.get("search"), "params": base["params"], "cut": base["cut"], "min_size": base["min_size"],
           "train_score": base["train_score"], "n_search_images": base["n_search_images"], "search_ids": base.get("search_ids"),
           "parameters_from": source, "search_time_s": 0.0, "eval_time_s": time.perf_counter() - t0, "per_image": rows,
           "stage": "filter_dev", "scored_on": DEV_NOTE, "dev_parts": ids,
           "n_dev_images_used_by_the_search": sum(sid in searched for part in DEV_PARTS for sid in ids[part]),
           "test_set": test, "table": info.table, "primary": train.primary_key(info), "n_test": len(rows), "summary": train.summary(rows)}
    train.save_record(name, rec)
    log(f"{name}: {rec['primary']} {rec['summary'][rec['primary']]['mean']:.4f} on {len(rows)} development images (parameters of {source})")
    return rec


def _score_saved(name: str, info, net: str, weights: Path, select_samples: list, scored: list, source: dict, extra: dict) -> dict:
    """Score a network that an earlier run trained and saved, on other real images. No training.

    `source` is the record of the run that trained it. The threshold is chosen again on the simulated
    validation images; it and its score there must be the stored ones, which shows that the weights
    file is that network and that the simulated set has not changed since. Otherwise nothing is written.
    """
    import torch

    model = models.build(net)
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    t0 = time.perf_counter()
    thr, select_score = train.choose_threshold(train.predict(model, select_samples), select_samples, info)
    if thr != source["threshold"] or abs(select_score - source["select_score"]) > 1e-4:
        raise RuntimeError(
            f"{weights.name} is not the network of the record {source['name']} on this set: threshold {thr} and score {select_score:.6f} on the "
            f"simulated validation images, the record has {source['threshold']} and {source['select_score']:.6f}. Has the set changed under the same "
            "tag? Use a new --tag, or remove the weights file to train again.")
    rows = train.evaluate(train.predict(model, scored), scored, thr, info)
    record = {
        "name": name, "test_set": info.name, "table": info.table, "net": net, "parameters": models.count_parameters(model),
        "n_train": source["n_train"], "n_select": len(select_samples), "n_test": len(scored), "steps": source["steps"], "batch": source["batch"],
        "crop": source["crop"], "lr": source["lr"], "seed": source["seed"], "threshold": thr, "select_score": select_score,
        "primary": train.primary_key(info), "eval_time_s": time.perf_counter() - t0, "load_average": os.getloadavg()[0],
        "threads": torch.get_num_threads(), "train_time_s": 0.0, "loss_first": source["loss_first"], "loss_last": source["loss_last"], "curve": [],
        "weights_from_run": source["name"], "trained_with_threads": source.get("threads"), "train_time_of_that_run_s": source["train_time_s"],
        **extra,
        "summary": train.summary(rows), "per_image": rows,
    }
    train.save_record(name, record)
    return record


def simulated(folder: Path, tag: str, test: str, net: str, seed: int = SEED, steps: int | None = None, curve_every: int = 0,
              part: str = "test") -> dict:
    """A network trained on a simulated set only, scored on the real test part or, with part="dev", on the development part.

    Records: sim__<tag>__<test>__<net>__s<seed> in runs/, dev__sim__... in runs_dev/. The weights are saved
    (they come from simulated images alone) and serve both parts and the few-label runs.
    """
    if part not in ("test", "dev"):
        raise ValueError(f"part must be 'test' or 'dev', not {part!r}")
    base = f"sim__{tag}__{test}__{net}__s{seed}"
    name = (paths.DEV_PREFIX if part == "dev" else "") + base
    other = base if part == "dev" else paths.DEV_PREFIX + base
    weights = weights_path(tag, test, net, seed)
    if train.have(name) and (weights.exists() or part == "dev"):  # a test-part record without weights is made again: the few-label runs need them
        return train.load_record(name)
    info = datasets.INFO[test]
    folder = Path(folder)
    meta = simset.read_meta(folder)
    val_s, warnings = simset.load(folder, info, "val")
    scored = dev_part(test) if part == "dev" else list(real(test, "test"))
    extra = {"stage": "simulated_dev" if part == "dev" else "simulated", "train_source": f"simulated set {tag}, no real label",
             "select_on": "simulated validation part", "sim_tag": tag, "sim_folder": str(folder), "sim_name": meta["name"],
             "sim_role": meta.get("role", "simulator"), "sim_policy": info.policy, "warnings": warnings,
             "scored_on": DEV_NOTE if part == "dev" else "test part"}
    if part == "dev":
        extra["dev_parts"] = dev_ids(test)
    if steps is None and curve_every == 0 and not train.have(name) and weights.exists() and train.have(other):
        source = train.load_record(other)
        extra["sim_label_fraction"] = source["sim_label_fraction"]
        rec = _score_saved(name, info, net, weights, val_s, scored, source, extra)
    else:
        train_s, _ = simset.load(folder, info, "train")
        extra["sim_label_fraction"] = float(sum(s.target.mean() for s in train_s) / len(train_s))
        rec = train.run_and_score(name, info, net, train_s, val_s, scored, steps or STEPS_SIM, LR_SCRATCH, seed, extra,
                                  save_weights=weights, curve_every=curve_every)
    _say(rec)
    return rec


def few_labels(test: str, net: str, k: int, draw: int, init: str = "scratch") -> dict | None:
    name = f"few__{test}__{net}__k{k}__d{draw}__{init}"
    if train.have(name):
        return train.load_record(name)
    info = replace(datasets.INFO[test], crop=FEW_CROP)
    pool = list(real(test, "train"))
    if k > len(pool):
        return None
    ids = datasets.few_label_draw(test, k, draw)
    chosen = datasets.subset(pool, ids)
    init_weights = None if init == "scratch" else weights_path(init, test, net)
    if init_weights is not None and not init_weights.exists():
        raise FileNotFoundError(f"no pre-trained weights {init_weights}; run simulated() first")
    rec = train.run_and_score(
        name, info, net, chosen, chosen, list(real(test, "test")), steps_few(k),
        LR_SCRATCH if init == "scratch" else LR_FINETUNE, 100 + draw,
        {"stage": "few_labels", "k": k, "draw": draw, "init": init, "train_ids": ids,
         "train_source": f"{k} real labelled images" + ("" if init == "scratch" else f" after pre-training on {init}"),
         "select_on": "the k training images"},
        init_weights=init_weights,
    )
    _say(rec)
    return rec


def _say(rec: dict) -> None:
    s = rec["summary"]
    p = rec["primary"]
    log(f"{rec['name']}: {p} {s[p]['mean']:.4f} +- {s[p]['sd']:.4f}  dice {s['dice']['mean']:.4f} cldice {s['cldice']['mean']:.4f} "
        f"clF1 {s['cl_f1']['mean']:.4f} pred/label fraction {s['pred_fraction']['mean']:.4f}/{s['label_fraction']['mean']:.4f} "
        f"thr {rec['threshold']} train {rec['train_time_s']:.0f} s eval {rec['eval_time_s']:.0f} s")
