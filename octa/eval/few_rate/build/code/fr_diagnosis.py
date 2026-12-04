"""THE DIAGNOSIS, from the records of the FIRST few-label test alone. No training, no PyTorch, no picture is read.

    python3 -I -B fr_diagnosis.py            writes ../diagnosis.md and ../diagnosis.json

The suspicion (coordinator, 04:22 UTC, 4 December, from ROSE-1 superficial at k = 20; unchecked): the protocol
continues a pre-trained network at a learning rate of 0.0003 and trains from scratch at 0.002, for the same number of
steps; the pre-trained runs END at a higher training loss and score lower on the very images they trained on, in the
order in which they score on the validation part. If so, a part of "pre-training does not help at twenty labels" is a
slower training, not a worse start.

What a record of the first test holds about its training (train.fit of the harness, called unchanged):
  loss_first     the mean loss of the first 20 steps (augmented windows of 64 px, batch 4)
  loss_last      the mean loss of the LAST 50 steps (the same windows for every start of a draw: same seed)
  select_score   the primary score on the k images that were trained on (whole images, no augmentation), at the
                 threshold that is best on them
  threshold      that threshold; summary.pred_fraction: the share of pixels marked on the validation images
  curve          EMPTY in every record: the harness fills it only when asked, and the first test did not ask. The
                 shape of the loss over the last fifth of the steps is therefore NOT in the records; what can be said
                 about it without a training is said from the schedule (the text of the report).

For every test, k and pre-trained start the three paired differences to the run from scratch ON THE SAME DRAW are
formed: loss at the end, score on the trained images, score on the validation part; and whether the three draws have
one sign. The first test's records are read and nothing is written into its folder.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent
FIRST = BUILD.parent.parent / "few_dev"  # eval/few_dev: read, never written
BEGIN, END = "<!-- PLAN-JSON-BEGIN -->", "<!-- PLAN-JSON-END -->"
SCORE = {"dice": "Dice", "cl_f1": "cl-F1@3"}
TITLE = {"giarratano": "Giarratano", "octa500_3m": "OCTA-500 3 mm", "rose1_svc": "ROSE-1 superficial", "rose1_dvc": "ROSE-1 deep"}
NOT_CLEAN = ("giarratano", "rose1_svc", "rose1_dvc")


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def first_plan() -> tuple[dict, str]:
    import hashlib

    text = (FIRST / "addendum.md").read_text()
    block = text.split(BEGIN, 1)[1].split(END, 1)[0].strip()
    block = block.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(block), hashlib.sha256((FIRST / "addendum.md").read_bytes()).hexdigest()


def mean(xs: list[float]) -> float:
    return float(statistics.fmean(xs))


def sd(xs: list[float]) -> float:
    return float(statistics.stdev(xs)) if len(xs) > 1 else 0.0


def sign(xs: list[float]) -> str:
    if all(x > 0 for x in xs):
        return "+"
    if all(x < 0 for x in xs):
        return "-"
    return "mixed"


def schedule(steps: int) -> dict:
    """The relative learning rate of train.fit (5 % linear warm-up, cosine decay to 1 %), summed over parts of a run."""
    warm = max(1, int(0.05 * steps))

    def rate(step: int) -> float:
        if step < warm:
            return (step + 1) / warm
        t = (step - warm) / max(1, steps - warm)
        return 0.01 + 0.99 * 0.5 * (1.0 + math.cos(math.pi * t))

    r = [rate(s) for s in range(steps)]
    fifth = r[int(0.8 * steps):]
    return {"steps": steps, "sum_relative_rate": sum(r), "mean_relative_rate": sum(r) / steps, "rate_at_start_of_last_fifth": fifth[0], "rate_at_end": r[-1],
            "share_of_the_summed_rate_in_the_last_fifth": sum(fifth) / sum(r), "mean_relative_rate_of_last_50_steps": sum(r[-50:]) / 50}


def build() -> dict:
    plan, sha = first_plan()
    records = {}
    unreadable = []
    for p in sorted((FIRST / "runs").glob("fewdev__*.json")):
        try:
            r = json.loads(p.read_text())
        except (OSError, ValueError):
            unreadable.append(p.name)
            continue
        if r.get("addendum_sha256") != sha:
            unreadable.append(p.name + " (another addendum)")
            continue
        if r["stage"] == "few_labels_dev":
            records[(r["test_set"], r["k"], r["draw"], r["init"])] = r
    doc: dict = {"written_utc": utc(), "first_test": str(FIRST), "first_addendum_sha256": sha, "records_read": len(records), "records_not_read": unreadable,
                 "curve_lengths_in_the_records": sorted({len(r.get("curve") or []) for r in records.values()}),
                 "schedule": {str(k): schedule(int(s)) for k, s in plan["steps"].items()}, "lr_scratch": plan["lr_scratch"], "lr_finetune": plan["lr_finetune"],
                 "cells": [], "over": []}
    draws = plan["draws"]
    for test in plan["tests"]:
        primary = plan["primary"][test]
        for k in sorted(plan["ks"][test]):
            have = [d for d in draws if all((test, k, d, i) in records for i in plan["inits"][test])]
            scratch = {d: records[(test, k, d, "scratch")] for d in have}
            block = {"test": test, "k": k, "primary": primary, "draws": have, "complete": len(have) == len(draws), "starts": []}
            order_agrees = []
            for d in have:  # per draw: is the order of the five runs on the trained images their order on the validation part?
                runs = [records[(test, k, d, i)] for i in plan["inits"][test]]
                a = [r["select_score"] for r in runs]
                b = [r["summary"][primary]["mean"] for r in runs]
                c = [-r["loss_last"] for r in runs]
                order_agrees.append({"draw": d, "spearman_trained_vs_validation": spearman(a, b), "spearman_minus_end_loss_vs_validation": spearman(c, b),
                                     "spearman_minus_end_loss_vs_trained": spearman(c, a)})
            block["order"] = order_agrees
            for init in plan["inits"][test]:
                rs = [records[(test, k, d, init)] for d in have]
                if not rs:
                    continue
                row = {
                    "init": init, "lr": rs[0]["lr"], "steps": rs[0]["steps"],
                    "loss_first": [r["loss_first"] for r in rs], "loss_last": [r["loss_last"] for r in rs],
                    "trained_score": [r["select_score"] for r in rs], "validation_score": [r["summary"][primary]["mean"] for r in rs],
                    "threshold": [r["threshold"] for r in rs], "threshold_wider_grid": [r["wider_grid"]["threshold"] for r in rs],
                    "marked_fraction": [r["summary"]["pred_fraction"]["mean"] for r in rs], "labelled_fraction": [r["summary"]["label_fraction"]["mean"] for r in rs],
                    "gap_trained_minus_validation": [r["select_score"] - r["summary"][primary]["mean"] for r in rs],
                }
                if init != "scratch":
                    row["d_loss_last"] = [r["loss_last"] - scratch[d]["loss_last"] for r, d in zip(rs, have)]
                    row["d_trained"] = [r["select_score"] - scratch[d]["select_score"] for r, d in zip(rs, have)]
                    row["d_validation"] = [r["summary"][primary]["mean"] - scratch[d]["summary"][primary]["mean"] for r, d in zip(rs, have)]
                    row["d_marked"] = [r["summary"]["pred_fraction"]["mean"] - scratch[d]["summary"]["pred_fraction"]["mean"] for r, d in zip(rs, have)]
                    row["d_loss_first"] = [r["loss_first"] - scratch[d]["loss_first"] for r, d in zip(rs, have)]
                    row["signs"] = {"loss_last": sign(row["d_loss_last"]), "trained": sign(row["d_trained"]), "validation": sign(row["d_validation"])}
                    # the suspicion in one cell: the run ends at a HIGHER loss, scores LOWER on its own training images and LOWER on the validation part, in every draw
                    row["handicap_pattern"] = bool(have) and row["signs"] == {"loss_last": "+", "trained": "-", "validation": "-"}
                    row["fits_better_and_scores_lower"] = bool(have) and row["signs"]["trained"] == "+" and row["signs"]["validation"] == "-"
                    # how much of the validation deficit goes with the deficit on the trained images (a description, not a model)
                    row["share_of_validation_difference_matched_on_trained_images"] = (mean(row["d_trained"]) / mean(row["d_validation"])) if have and abs(mean(row["d_validation"])) > 1e-9 else None
                block["starts"].append(row)
            doc["cells"].append(block)
    for test in plan["tests"]:
        for k in sorted(plan["ks"][test]):
            block = next(b for b in doc["cells"] if b["test"] == test and b["k"] == k)
            pre = [r for r in block["starts"] if r["init"] != "scratch"]
            doc["over"].append({
                "test": test, "k": k, "complete": block["complete"], "n_starts": len(pre),
                "higher_end_loss_in_every_draw": sum(r["signs"]["loss_last"] == "+" for r in pre),
                "lower_trained_score_in_every_draw": sum(r["signs"]["trained"] == "-" for r in pre),
                "lower_validation_score_in_every_draw": sum(r["signs"]["validation"] == "-" for r in pre),
                "higher_validation_score_in_every_draw": sum(r["signs"]["validation"] == "+" for r in pre),
                "all_three_together": sum(r["handicap_pattern"] for r in pre),
                "mean_spearman_trained_vs_validation": mean([o["spearman_trained_vs_validation"] for o in block["order"]]) if block["order"] else None,
                "mean_spearman_minus_end_loss_vs_validation": mean([o["spearman_minus_end_loss_vs_validation"] for o in block["order"]]) if block["order"] else None,
            })
    return doc


def spearman(a: list[float], b: list[float]) -> float:
    def ranks(x: list[float]) -> list[float]:
        order = sorted(range(len(x)), key=lambda i: x[i])
        r = [0.0] * len(x)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
                j += 1
            for m in range(i, j + 1):
                r[order[m]] = (i + j) / 2.0
            i = j + 1
        return r

    ra, rb = ranks(a), ranks(b)
    ma, mb = mean(ra), mean(rb)
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return float(sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / den) if den > 0 else float("nan")


def f3(x: float, signed: bool = False) -> str:
    return f"{x:+.3f}" if signed else f"{x:.3f}"


def trio(xs: list[float], signed: bool = False) -> str:
    return " / ".join(f3(x, signed) for x in xs)


def markdown(doc: dict) -> str:
    out = ["# The diagnosis: what the records of the first few-label test say about the suspicion", "",
           f"Written {doc['written_utc']} UTC by `code/fr_diagnosis.py` from {doc['records_read']} training records of `eval/few_dev/runs/` (addendum "
           f"`{doc['first_addendum_sha256'][:12]}...`). No training was made for it and no picture was read. Validation parts only; no test image. "
           "‡ = a start that is a set of this project on a test whose validation part is NOT clean for the project's PICTURES (the renderer's AngioVue numbers "
           "were fitted on all 30 scans of the ROSE-1 train folder, the stroke of its `all` label on Giarratano regions 1 to 30; passed on unverified).", "",
           "Per test, k and start, draw 0 / 1 / 2: the training loss at the end (mean of the last 50 steps), the score on the k images that were trained on (at the "
           "threshold that is best on them), the score on the validation part, the threshold and the share of pixels marked on the validation images. For every "
           "pre-trained start the difference to the run FROM SCRATCH ON THE SAME DRAW (same images, same seed, same windows): `d loss`, `d trained`, `d validation`. "
           f"From scratch the rate is {doc['lr_scratch']}, from a saved network {doc['lr_finetune']}; steps are equal.", "",
           f"**The loss curve.** `curve` is empty in every record (lengths found: {doc['curve_lengths_in_the_records']}): the shape of the loss over the last fifth of the "
           "steps is not in the records of the first test. What the schedule says without a training:", "",
           "| k | steps | sum of the relative rate over the run | relative rate at the start of the last fifth | at the last step | share of the summed rate that lies in the last fifth | mean relative rate of the last 50 steps |",
           "|---|---|---|---|---|---|---|"]
    for k, s in sorted(doc["schedule"].items(), key=lambda kv: int(kv[0])):
        out.append(f"| {k} | {s['steps']} | {s['sum_relative_rate']:.1f} | {s['rate_at_start_of_last_fifth']:.3f} | {s['rate_at_end']:.3f} | {s['share_of_the_summed_rate_in_the_last_fifth']:.3f} | "
                   f"{s['mean_relative_rate_of_last_50_steps']:.3f} |")
    out += ["", "## Over all tests and k: in how many of the four pre-trained starts does each part of the suspicion hold in EVERY draw?", "",
            "| test | k | end loss HIGHER than from scratch | score on the trained images LOWER | validation score LOWER | all three together | validation score HIGHER | "
            "rank agreement of the five runs of a draw: trained images against validation (Spearman, mean of the draws) | minus end loss against validation |",
            "|---|---|---|---|---|---|---|---|---|"]
    for o in doc["over"]:
        n = o["n_starts"]
        out.append(f"| {TITLE[o['test']]} | {o['k']}{'' if o['complete'] else ' (INCOMPLETE)'} | {o['higher_end_loss_in_every_draw']} of {n} | {o['lower_trained_score_in_every_draw']} of {n} | "
                   f"{o['lower_validation_score_in_every_draw']} of {n} | {o['all_three_together']} of {n} | {o['higher_validation_score_in_every_draw']} of {n} | "
                   + ("-" if o["mean_spearman_trained_vs_validation"] is None else f"{o['mean_spearman_trained_vs_validation']:+.2f}") + " | "
                   + ("-" if o["mean_spearman_minus_end_loss_vs_validation"] is None else f"{o['mean_spearman_minus_end_loss_vs_validation']:+.2f}") + " |")
    for block in doc["cells"]:
        test, k = block["test"], block["k"]
        score = SCORE[block["primary"]]
        out += ["", f"## {TITLE[test]}, k = {k} ({score}; draws {block['draws']}{'' if block['complete'] else '; INCOMPLETE'})", "",
                "| start | rate | loss, first 20 steps | loss at the end | score on the trained images | validation score | threshold | marked on validation (labelled) | d loss at the end | d trained | d validation | every draw: loss / trained / validation |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in block["starts"]:
            name = "from scratch" if r["init"] == "scratch" else f"`{r['init']}`" + (" ‡" if test in NOT_CLEAN and r["init"] not in ("nullcurves", "kreitner") else "")
            base = (f"| {name} | {r['lr']:g} | {trio(r['loss_first'])} | {trio(r['loss_last'])} | {trio(r['trained_score'])} | {trio(r['validation_score'])} | "
                    f"{' / '.join(str(t) for t in r['threshold'])} | {trio(r['marked_fraction'])} ({mean(r['labelled_fraction']):.3f}) | ")
            if r["init"] == "scratch":
                out.append(base + " | | | |")
            else:
                s = r["signs"]
                out.append(base + f"{f3(mean(r['d_loss_last']), True)} ({trio(r['d_loss_last'], True)}) | {f3(mean(r['d_trained']), True)} ({trio(r['d_trained'], True)}) | "
                           f"{f3(mean(r['d_validation']), True)} ({trio(r['d_validation'], True)}) | {s['loss_last']} / {s['trained']} / {s['validation']}"
                           + (" **the pattern**" if r["handicap_pattern"] else "") + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    d = build()
    (BUILD / "diagnosis.json").write_text(json.dumps(d, indent=1))
    (BUILD / "diagnosis.md").write_text(markdown(d))
    print(f"{utc()} wrote {BUILD / 'diagnosis.md'}: {d['records_read']} training records of the first test; curve lengths {d['curve_lengths_in_the_records']}")
    for o in d["over"]:
        print(o)
    sys.exit(0)
