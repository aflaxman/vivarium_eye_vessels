"""The experiments, each as a function that writes one run record (and skips it if it exists).

  filter_baseline(test, method)             classical filter, parameters from training images
  supervised(test, net)                     network trained on all real training labels
  simulated(folder, tag, test, net)         network trained on a simulated set only
  few_labels(test, net, k, draw, init)      k real labelled images, from scratch or from the
                                            weights of simulated(tag) ("init" = "scratch" or tag)

Sizes of the runs (fixed after timing pilot runs; see protocol.md):
  STEPS_FULL   steps of batch 4 for training on all real labels of a set
  STEPS_SIM    steps for training on a simulated set
  STEPS_FEW    steps for k real images, the same from scratch and after pre-training
  FEW_CROP     the few-label runs use windows of 64 px (2.25 times cheaper per step)
"""
from __future__ import annotations

import sys
import time
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import filters  # noqa: E402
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


def steps_few(k: int) -> int:
    return STEPS_FEW[k]


@lru_cache(maxsize=None)
def real(test: str, part: str) -> tuple:
    return tuple(datasets.load(test, part))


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


def simulated(folder: Path, tag: str, test: str, net: str, seed: int = SEED, steps: int | None = None, curve_every: int = 0) -> dict:
    name = f"sim__{tag}__{test}__{net}__s{seed}"
    if train.have(name) and weights_path(tag, test, net, seed).exists():
        return train.load_record(name)
    info = datasets.INFO[test]
    train_s, warnings = simset.load(folder, info, "train")
    val_s, _ = simset.load(folder, info, "val")
    rec = train.run_and_score(
        name, info, net, train_s, val_s, list(real(test, "test")), steps or STEPS_SIM, LR_SCRATCH, seed,
        {"stage": "simulated", "train_source": f"simulated set {tag}, no real label", "select_on": "simulated validation part",
         "sim_tag": tag, "sim_folder": str(folder), "sim_policy": info.policy, "warnings": warnings,
         "sim_label_fraction": float(sum(s.target.mean() for s in train_s) / len(train_s))},
        save_weights=weights_path(tag, test, net, seed), curve_every=curve_every,
    )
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
