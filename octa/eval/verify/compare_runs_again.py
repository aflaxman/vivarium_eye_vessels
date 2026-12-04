"""Items 2 and 3: the runs made again in the shadow copy against the colleague's records.

    python -I compare_runs_again.py

A  the null set's Giarratano row trained again (from the set as its script made it again), and two of its few-label runs
B  the development mode run on the earlier simulator's set under the tag kverify, against dev__sim__kreitner__*
D  the test mode for kverify from the saved networks, against sim__kreitner__* (which were trained for the test part)
E  the few-label runs of kverify on Giarratano against those of kreitner
Per image: the largest difference of every score. Also the weights themselves, tensor by tensor.
Writes verify/out/runs_again.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch

EVAL = Path(__file__).resolve().parent.parent
SHADOW = EVAL / "verify" / "shadow" / "eval"
out: dict = {}


def load(root: Path, folder: str, name: str) -> dict | None:
    p = root / folder / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def compare(mine: dict | None, theirs: dict | None, label: str) -> dict | None:
    if mine is None or theirs is None:
        print(f"{label}: missing ({'mine' if mine is None else 'theirs'})")
        return None
    keys = [k for k in theirs["per_image"][0] if k != "sid"]
    same_ids = [r["sid"] for r in mine["per_image"]] == [r["sid"] for r in theirs["per_image"]]
    worst = 0.0
    n_diff = 0
    if same_ids:
        for a, b in zip(mine["per_image"], theirs["per_image"]):
            d = max(abs(a[k] - b[k]) for k in keys)
            worst = max(worst, d)
            n_diff += d > 0
    p = theirs["primary"]
    res = {"same_images": same_ids, "n": len(theirs["per_image"]), "largest_difference_any_score_any_image": worst, "images_with_any_difference": int(n_diff),
           "primary_mine": mine["summary"][p]["mean"], "primary_theirs": theirs["summary"][p]["mean"],
           "threshold": [mine["threshold"], theirs["threshold"]], "select_score": [mine["select_score"], theirs["select_score"]],
           "loss_first_equal": mine.get("loss_first") == theirs.get("loss_first"), "loss_last_equal": mine.get("loss_last") == theirs.get("loss_last"),
           "seed": [mine["seed"], theirs["seed"]], "steps": [mine["steps"], theirs["steps"]], "threads": [mine.get("threads"), theirs.get("threads")],
           "mine_from_saved_weights": mine.get("weights_from_run"), "theirs_from_saved_weights": theirs.get("weights_from_run")}
    out[label] = res
    print(f"{label:62s} {p} {res['primary_mine']:.6f} / theirs {res['primary_theirs']:.6f}; largest difference per image, any score: {worst:.1e} "
          f"({n_diff} of {res['n']} images differ); threshold {mine['threshold']} / {theirs['threshold']}; losses equal: {res['loss_first_equal'] and res['loss_last_equal']}"
          + (f"; mine scored from the weights of {mine['weights_from_run']}" if mine.get("weights_from_run") else "")
          + (f"; theirs scored from the weights of {theirs['weights_from_run']}" if theirs.get("weights_from_run") else ""))
    return res


def weights_equal(a: Path, b: Path, label: str) -> None:
    if not a.exists() or not b.exists():
        print(f"{label}: a weights file is missing")
        return
    x, y = torch.load(a, map_location="cpu", weights_only=True), torch.load(b, map_location="cpu", weights_only=True)
    same = x.keys() == y.keys() and all(torch.equal(x[k], y[k]) for k in x)
    worst = max(float((x[k].double() - y[k].double()).abs().max()) for k in x) if x.keys() == y.keys() else float("inf")
    out[label] = {"tensors_identical": bool(same), "largest_difference": worst}
    print(f"{label:62s} weights identical, tensor by tensor: {same} (largest difference {worst:.1e})")


print("== A: the null set's row on Giarratano trained again, and two of its few-label runs")
compare(load(SHADOW, "runs", "sim__nullcurves__giarratano__unet__s0"), load(EVAL, "runs", "sim__nullcurves__giarratano__unet__s0"), "A sim__nullcurves__giarratano__unet__s0")
weights_equal(SHADOW / "weights" / "nullcurves__giarratano__unet__s0.pt", EVAL / "weights" / "nullcurves__giarratano__unet__s0.pt", "A weights nullcurves__giarratano__unet__s0")
for n in ("few__giarratano__unet__k1__d0__nullcurves", "few__giarratano__unet__k5__d2__nullcurves"):
    compare(load(SHADOW, "runs", n), load(EVAL, "runs", n), "A " + n)
mine = load(SHADOW, "runs", "sim__nullcurves__giarratano__unet__s0")
if mine:
    print("   trained from:", mine["sim_folder"], "->", Path(mine["sim_folder"]).resolve())

print("== B: development mode on the earlier simulator's set (tag kverify) against the colleague's records of the bar")
for test, seeds in (("giarratano", (0, 1)), ("rose1_svc", (0,)), ("octa500_3m", (0,)), ("rose1_dvc", (0,))):
    for seed in seeds:
        compare(load(SHADOW, "runs_dev", f"dev__sim__kverify__{test}__unet__s{seed}"), load(EVAL, "runs_dev", f"dev__sim__kreitner__{test}__unet__s{seed}"),
                f"B dev {test} s{seed}")
        weights_equal(SHADOW / "weights" / f"kverify__{test}__unet__s{seed}.pt", EVAL / "weights" / f"kreitner__{test}__unet__s{seed}.pt", f"B weights {test} s{seed}")

print("== D: test mode for kverify (saved networks scored) against the earlier simulator's test-part records (trained for the test part)")
for test in ("giarratano", "rose1_svc", "octa500_3m", "rose1_dvc"):
    compare(load(SHADOW, "runs", f"sim__kverify__{test}__unet__s0"), load(EVAL, "runs", f"sim__kreitner__{test}__unet__s0"), f"D test {test} s0")

print("== E: few labels after kverify against few labels after kreitner (Giarratano, 15 runs)")
worst, n, missing = 0.0, 0, 0
for k in (1, 2, 5, 10, 20):
    for d in range(3):
        a, b = load(SHADOW, "runs", f"few__giarratano__unet__k{k}__d{d}__kverify"), load(EVAL, "runs", f"few__giarratano__unet__k{k}__d{d}__kreitner")
        if a is None or b is None:
            missing += 1
            continue
        n += 1
        worst = max(worst, max(abs(x["dice"] - y["dice"]) for x, y in zip(a["per_image"], b["per_image"])))
out["E few labels"] = {"runs_compared": n, "missing": missing, "largest_difference_per_image_dice": worst}
print(f"E {n} runs compared ({missing} missing): largest difference of a test image's Dice {worst:.1e}")
(EVAL / "verify" / "out" / "runs_again.json").write_text(json.dumps(out, indent=1))
