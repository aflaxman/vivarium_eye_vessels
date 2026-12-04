"""Writes ../addendum.md: the rules of the experiment on two draws of one simulated set, with the plan block. No PyTorch.

    python -I -B dr_make_addendum.py            writes addendum.md (refuses if a record exists already: the text is fixed before the first training)
    python -I -B dr_make_addendum.py --show     prints the tables that go into the text and writes nothing

Every number of the text is taken here from the records of the eight saved networks, from the first test's records
and from the harness; the sentences are written here by hand.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

import datasets  # noqa: E402  the harness's; no PyTorch

TEST = "octa500_3m"
T = fd_paths.TREES
EYES = {"U": "6501 to 6524", "null": "6501 to 6524 (in the bed generator's cache under the numbers 7501 to 7524)", "earlier": "6301 to 6324"}
WHAT = {"U": "the set U of the tree experiment (`tbt_U_g1lumen_units_inner`): the engine as it is",
        "null": "the null set of the tree experiment's check: the same 24 eyes and trees, the capillary bed and the noise drawn again",
        "earlier": "the earlier set of the same recipe (`g1lumen_units_inner` of the grader stage) on OTHER eyes"}
SOURCES = {
    "U": {"kind": "tree_builder", "seeds": (0, 1, 2), "file": lambda s: T / "build" / "weights" / f"tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s{s}.pt",
          "record": lambda s: T / "build" / "runs" / f"tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s{s}.json"},
    "null": {"kind": "tree_check", "seeds": (0, 1, 2), "file": lambda s: T / "verify" / "work" / "trainings" / f"null2_octa500_3m_s{s}.pt",
             "record": lambda s: T / "verify" / "work" / "trainings" / f"null2_octa500_3m_s{s}.json"},
    "earlier": {"kind": "harness_dev", "seeds": (0, 1), "file": lambda s: fd_paths.EVAL / "weights" / f"g1lumen_units_inner__octa500_3m__unet__s{s}.pt",
                "record": lambda s: fd_paths.EVAL / "runs_dev" / f"dev__sim__g1lumen_units_inner__octa500_3m__unet__s{s}.json"},
}
KS = (5, 1, 20)  # the order of the blocks
PLANNED_SECONDS = {"0": 40, "1": 32, "5": 38, "20": 62}  # today's medians of the third experiment's jobs on this machine (31, 37 and 60 s), a little up; 40 s for a job without training
BUDGET_MINUTES = 150
FLOOR = 0.01


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def third_plan() -> dict:
    return fd_plan_parse_any(fd_paths.THIRD_ADDENDUM)


def fd_plan_parse_any(path: Path) -> dict:
    text = path.read_text()
    block = text.split(fd_plan.BEGIN, 1)[1].split(fd_plan.END, 1)[0].strip()
    return json.loads(block.split("\n", 1)[1].rsplit("```", 1)[0])


def gather() -> dict:
    """The eight saved networks from their records: what the text and the plan say of them."""
    val = [str(i) for i in range(10441, 10451)]
    nets = {}
    for set_name, src in SOURCES.items():
        for s in src["seeds"]:
            f, r = src["file"](s), src["record"](s)
            rec = json.loads(r.read_text())
            thr = rec["threshold_1"] if src["kind"] == "tree_check" else rec["threshold"]
            rows = rec["per_image_1"] if src["kind"] == "tree_check" else rec["per_image"]
            dice = [x["dice"] for x in rows if x["sid"] in val]
            assert len(dice) == 10, (r, len(dice))
            if src["kind"] == "tree_builder":
                thr2, dice2 = rec["reading_2"]["threshold"], rec["reading_2"]["summary"]["dice"]["mean"]
            elif src["kind"] == "tree_check":
                thr2, dice2 = rec["threshold_2"], rec["primary_2"]
            else:  # the tree experiment's reading of the existing set's saved network (its reference rows)
                ref = json.loads((T / "build" / "runs" / f"reference__g1lumen_units_inner__octa500_3m__unet__s{s}.json").read_text())
                assert ref["weights"]["sha256"] == sha(f)
                thr2, dice2 = ref["reading_2"]["threshold"], ref["reading_2"]["summary"]["dice"]["mean"]
            nets[f"{set_name}_s{s}"] = {
                "set": set_name, "seed": s, "training": s + 1, "file": str(f), "sha256": sha(f), "record": str(r), "record_kind": src["kind"], "zero_threshold": thr,
                "zero_dice": statistics.fmean(dice), "zero_dice_per_image": dice, "reading_2_threshold": thr2, "reading_2_dice": dice2,
                "steps": rec["steps"], "lr": rec["lr"], "batch": rec["batch"], "crop": rec["crop"], "n_train": rec["n_train"], "n_select": rec["n_select"], "threads": rec["threads"],
                "fingerprint": rec["sim_fingerprint"], "label_fraction": rec["sim_label_fraction"], "loss_first": rec["loss_first"], "loss_last": rec["loss_last"],
                "torch": rec.get("torch"), "made": rec.get("written") or rec.get("started_utc"), "harness_sha_in_record": (rec.get("code_sha256") or {}).get("harness"),
                "weights_sha_in_record": (rec.get("weights") or {}).get("sha256"), "set_folder": rec.get("sim_folder") or rec.get("set_folder"),
            }
    return nets


def first_test_pairs() -> dict:
    """The first test's OCTA-500 records: what the kinds of starts differ by, every start trained further at 0.0003 (per k: mean and SD over the three draws)."""
    inits = ["scratch", "nullcurves", "kreitner", "g1lumen_units_inner", "g1_units_inner"]
    out = {}
    for k in (1, 5, 20):
        sc = {i: [json.loads((fd_paths.FIRST_RUNS / f"fewdev__octa500_3m__unet__k{k}__d{d}__{i}.json").read_text())["summary"]["dice"]["mean"] for d in (0, 1, 2)] for i in inits}
        pairs = {}
        for a, b in (("g1lumen_units_inner", "scratch"), ("kreitner", "scratch"), ("nullcurves", "scratch"), ("g1_units_inner", "scratch"), ("g1lumen_units_inner", "kreitner"),
                     ("g1lumen_units_inner", "nullcurves"), ("g1lumen_units_inner", "g1_units_inner"), ("kreitner", "nullcurves"), ("g1_units_inner", "kreitner")):
            ds = [x - y for x, y in zip(sc[a], sc[b])]
            pairs[f"{a} minus {b}"] = {"per_draw": ds, "mean": statistics.fmean(ds), "sd": statistics.stdev(ds)}
        out[str(k)] = {"mean_dice": {i: statistics.fmean(v) for i, v in sc.items()}, "pairs": pairs}
    return out


def make_plan(nets: dict, first: dict) -> dict:
    third = third_plan()
    starts = {n: {key: v[key] for key in ("set", "seed", "training", "file", "sha256", "record", "record_kind", "zero_threshold")} for n, v in nets.items()}
    a_cells = [[v, i] for i in ("scratch", "U_s0", "U_s1", "null_s0", "null_s1") for v in ("fast", "slow")]
    b_cells = [[v, i] for i in ("earlier_s0", "earlier_s1") for v in ("fast", "slow")]
    c_cells = [[v, i] for i in ("U_s2", "null_s2") for v in ("fast", "slow")]
    blocks = [{"name": "z: the eight saved networks with no label (no training)", "group": "z", "kind": "zero", "test": TEST, "inits": list(nets)}]
    for group, cells, what in (("a", a_cells, "scratch and trainings s0 and s1 of U and of the null set, both rates"), ("b", b_cells, "the two networks of the earlier set, both rates"),
                               ("c", c_cells, "the third trainings (s2) of U and of the null set, both rates")):
        for k in KS:
            blocks.append({"name": f"{group}{k}: k={k}, {what}", "group": group, "test": TEST, "k": k, "cells": cells})
    plan = {
        "first_addendum_sha256": sha(fd_paths.FIRST_ADDENDUM), "second_addendum_sha256": sha(fd_paths.SECOND_ADDENDUM), "third_addendum_sha256": sha(fd_paths.THIRD_ADDENDUM),
        "tests": [TEST], "inits": {TEST: ["scratch"] + list(nets)}, "starts": {TEST: starts},
        "sets": {TEST: {s: [n for n, v in nets.items() if v["set"] == s] for s in ("U", "null", "earlier")}},
        "draws": [0, 1, 2], "net": "unet", "steps": {"1": 500, "5": 600, "20": 1000}, "window_px": 64, "batch": 4, "lr_scratch": 0.002, "lr_finetune": 0.0003, "seed_base": 100,
        "threads": 1, "pretraining_seed": 0,
        "variants": {"fast": {"what": "every arm at 0.002, the harness's rate of training from scratch", "steps_factor": 1, "lr_scratch": 0.002, "lr_pretrained": 0.002},
                     "slow": {"what": "every arm at 0.0003, the harness's rate of training further", "steps_factor": 1, "lr_scratch": 0.0003, "lr_pretrained": 0.0003}},
        "blocks": blocks, "planted": [["fast", TEST, 5, 0, "scratch"]],
        "primary": {TEST: "dice"}, "scored_ids": {TEST: [str(i) for i in range(10441, 10451)]},
        "draw_ids": {TEST: {str(k): [datasets.few_label_draw(TEST, k, d) for d in (0, 1, 2)] for k in (5, 1, 20)}},
        "floors": {TEST: FLOOR}, "budget_minutes": BUDGET_MINUTES, "planned_seconds": PLANNED_SECONDS,
        "pair": ["null", "U"], "described_beside": ["earlier"],
        "known_before": {
            "zero_label": {n: {"threshold": v["zero_threshold"], "dice": v["zero_dice"], "reading_2_threshold": v["reading_2_threshold"], "reading_2_dice": v["reading_2_dice"]} for n, v in nets.items()},
            "first_test_octa500_3m": first,
        },
    }
    assert plan["draw_ids"][TEST] == {k: third["draw_ids"][TEST][k] for k in ("5", "1", "20")} and plan["scored_ids"][TEST] == third["scored_ids"][TEST]
    assert all(plan[k] == third[k] for k in ("steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "draws", "net", "pretraining_seed", "variants"))
    fd_plan.parse(f"{fd_plan.BEGIN}\n```json\n{json.dumps(plan)}\n```\n{fd_plan.END}")
    return plan


def f4(x: float, signed: bool = False) -> str:
    return f"{x:+.4f}" if signed else f"{x:.4f}"


def recipe_table(nets: dict) -> str:
    head = "| start (name in the plan) | simulated set | eyes | seed | steps | rate | batch | window | training pictures | threshold pictures | threads | label fraction of the training pictures | loss, first 20 / last 50 steps | made (UTC) | SHA-256 of the saved network |\n|" + "---|" * 15
    rows = [f"| `{n}` | {v['set']} | {EYES[v['set']].split(' (')[0]} | {v['seed']} | {v['steps']} | {v['lr']} | {v['batch']} | {v['crop']} | {v['n_train']} | {v['n_select']} | {v['threads']} | "
            f"{v['label_fraction']:.4f} | {v['loss_first']:.4f} / {v['loss_last']:.4f} | {v['made']} | `{v['sha256']}` |" for n, v in nets.items()]
    return "\n".join([head] + rows)


def zero_table(nets: dict) -> str:
    head = ("| start | threshold of its record (from the nine simulated threshold pictures of its set) | Dice, validation part, no label (its record; reading 1 of the tree experiment) | "
            "threshold from the 140 real training images (wider grid; reading 2) | Dice at that threshold |\n|---|---|---|---|---|")
    rows = [f"| `{n}` | {v['zero_threshold']} | {v['zero_dice']:.4f} | {v['reading_2_threshold']} | {v['reading_2_dice']:.4f} |" for n, v in nets.items()]
    return "\n".join([head] + rows)


def first_table(first: dict) -> str:
    names = list(first["1"]["pairs"])
    head = "| difference (first test, OCTA-500, every start trained further at 0.0003, scratch at 0.002) | k = 1 | k = 5 | k = 20 |\n|---|---|---|---|"
    rows = [f"| {n.replace('_', chr(95))} | " + " | ".join(f"{first[k]['pairs'][n]['mean']:+.4f} (SD {first[k]['pairs'][n]['sd']:.4f})" for k in ("1", "5", "20")) + " |" for n in names]
    return "\n".join([head] + rows)


def block_table(plan: dict) -> str:
    jobs = fd_plan.jobs(plan)
    rows, total = [], 0.0
    order = [("planted tests with PyTorch (no training)", 0, 1, PLANNED_SECONDS["0"])]
    for b in plan["blocks"]:
        js = [j for j in jobs if j["block"] == b["name"]]
        if b.get("kind") == "zero":
            order.append((b["name"], 0, 8, PLANNED_SECONDS["0"]))
            order.append(("planted: the cell (fast, scratch, k = 5, draw 0), a cell of block a5, and its comparison", 1, 0, PLANNED_SECONDS["5"]))
        else:
            order.append((b["name"], len(js), 0, sum(PLANNED_SECONDS[str(j["k"])] for j in js)))
    for name, n_train, n_read, seconds in order:
        total += seconds / 60.0
        rows.append(f"| {name} | {n_train} | {n_read} | {seconds / 60.0:.1f} | {total:.1f} |")
    return "\n".join(["| block | trainings | readings without training | planned minutes | running sum |", "|---|---|---|---|---|"] + rows)


def text(nets: dict, first: dict, plan: dict, now: str) -> str:
    v = nets
    mU, mN, mE = (statistics.fmean([v[f"{s}_s{i}"]["zero_dice"] for i in seeds]) for s, seeds in (("U", (0, 1, 2)), ("null", (0, 1, 2)), ("earlier", (0, 1))))
    m2U, m2N = (statistics.fmean([v[f"{s}_s{i}"]["reading_2_dice"] for i in (0, 1, 2)]) for s in ("U", "null"))
    w0 = max(max(abs(v[f"{s}_s{i}"]["zero_dice"] - v[f"{s}_s{j}"]["zero_dice"]) for i, j in ((0, 1), (0, 2), (1, 2))) for s in ("U", "null"))
    harness_now = fd_plan.code_hashes()["harness"]
    u_harness = [v[f"U_s{i}"]["harness_sha_in_record"] for i in (0, 1, 2)]
    same_harness = all(all(h[f] == harness_now[f] for f in harness_now) for h in u_harness)
    recipe_keys = ("steps", "lr", "batch", "crop", "n_train", "n_select", "threads")
    one_recipe = all(all(v[n][key] == v["U_s0"][key] for key in recipe_keys) for n in v)
    assert one_recipe and same_harness
    assert all(v[n]["weights_sha_in_record"] in (None, v[n]["sha256"]) for n in v)
    p = first
    g = lambda k, name: p[str(k)]["pairs"][name]["mean"]  # noqa: E731
    return f"""# Fourth addendum to the protocol: two draws of one simulated set as starts for the few-label test

Fixed on {now} UTC, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stand `eval/protocol.md`, the first addendum `eval/few_dev/addendum.md` (SHA-256 `{plan['first_addendum_sha256']}`), the second `eval/few_rate/build/addendum.md` (SHA-256 `{plan['second_addendum_sha256']}`) and the third `eval/few_equal/build/addendum.md` (SHA-256 `{plan['third_addendum_sha256']}`); where this text differs from them it is said here. Code: `eval/draws/build/code/` (`fd_*.py` are copies of the third experiment's copies of the first test's modules, `dr_*.py` are new; they import the harness in `eval/code/` and change no file of it or of any earlier experiment). Records: `eval/draws/build/runs/`. Tables: `eval/draws/build/results.md`. Log: `eval/draws/build/log.md`.

## 1. What is asked, and what had been seen when this was written

The three few-label experiments (`eval/few_dev/`, `eval/few_rate/`, `eval/few_equal/`) and the tree experiment (`macula/transfer_by_trees/`) stand as they are. THIS IS A FURTHER EXPERIMENT with rules of its own. Its records are never pooled with theirs, and its tables stand beside them.

**It was designed after their numbers were seen.** What was seen, by whom and when:

- By the coordinator, before 11:26 UTC on 4 December: the tree experiment and its independent check (`macula/transfer_by_trees/verify/report.md`). The check found that ONE SIMULATED TRAINING SET IS ONE DRAW: with the same 24 eyes and the trees exactly as they were, drawing the capillary bed and the noise again (a 'null set') moved the score of a network trained on simulated pictures alone by 0.003 to 0.004 of Dice on the validation part of OCTA-500 and by 0.076 to 0.082 of cl-F1 on ROSE-1 deep, half to all of the differences between the kinds of trees; the scatter between trainings of one set (0.0014 and 0.024 once the seed is taken out) does not show it. From that the task of this experiment, with its arms, cells, order and reading rule, and the scores of the eight saved networks with no real label (section 2.3).
- By the builder of this experiment, between 11:26 UTC and the time above: the check's report in full and the entries of its log on the null set; `eval/FOR_THE_FINAL_COMPARISON.md`; the three addenda and the code of the third experiment; the records of the eight saved networks (sections 2.3 and 2.4: their recipe, their thresholds, their scores with no label in both readings of the tree experiment); the first test's 45 OCTA-500 records of trainings (the table below); the wall seconds of the third experiment's jobs (`few_equal/build/logs/queue_jobs.jsonl`: 31, 37 and 60 s for k = 1, 5, 20; no score was read from it). NOT seen: the tables, the records and the job logs of the third experiment, whose queue is running and whose check has not begun (one of its records is read later, by the planted test of section 7, for that alone).

What the kinds of starts differ by in the first test, the yardstick that a draw is held against (mean over the three draws of the k labelled images; its SD):

{first_table(first)}

So the question, the arms and the reading rule of this experiment were chosen knowing that with no label the re-draw moved the OCTA-500 score by {mN - mU:+.4f} (reading 1) and {m2N - m2U:+.4f} (reading 2), under the first test's floor of 0.010; that the two trainings of one set that lie farthest apart with no label differ by {w0:.4f}; that the first test read `g1lumen_units_inner` {g(1, 'g1lumen_units_inner minus scratch'):+.3f} / {g(5, 'g1lumen_units_inner minus scratch'):+.3f} / {g(20, 'g1lumen_units_inner minus scratch'):+.3f} above scratch at k = 1 / 5 / 20 (unequal rates), and the project's set {g(1, 'g1lumen_units_inner minus kreitner'):+.4f} / {g(5, 'g1lumen_units_inner minus kreitner'):+.4f} / {g(20, 'g1lumen_units_inner minus kreitner'):+.4f} against the earlier simulator. The validation images, the draws of the labelled images, the steps and the rates are the first test's: what this experiment finds is a further look at the same ten images, not an independent replication.

**The question.** After a network is trained further on one, five and twenty real labelled images of OCTA-500 (3 mm, large vessels), how far do two starts lie apart that were pre-trained on TWO DRAWS OF ONE SET (the same eyes, the same trees, the capillaries and the noise drawn again), beside what two trainings of one draw lie apart, beside the first test's floor, and beside the differences between kinds of starts that the few-label experiments read? If a new draw moves the score after k labels by as much as the kinds of starts differ, no ranking of simulated sets can be read from one draw each; if the labels wash the draw out, it can.

Words. A DRAW OF THE SET is one simulated training set (U, or the null set). A TRAINING of a draw is one network pre-trained on it (seed 0, 1 or 2 of the harness's pre-training); it is called `s0`, `s1`, `s2`. A DRAW OF THE LABELLED IMAGES is one of the first test's three choices of the k real images (draw 0, 1, 2). A point is 0.01 of Dice.

## 2. What is drawn, trained and scored

### 2.1 Unchanged from the first test

One test: OCTA-500 3 mm (`octa500_3m`), Dice against the large-vessel strokes, scored on the 10 validation eyes 10441 to 10450 alone and on all of them. The TEST parts (OCTA-500 eyes 10451 to 10500, Giarratano regions 31 to 55, the ROSE-1 test folders) are not opened, read, listed or scored by anything here; the guards are the first test's file `fd_guards.py`, unchanged (same SHA-256). The k images are the first test's draws 0, 1 and 2 (`datasets.few_label_draw`; the identifiers are in the plan block), from the training part 10301 to 10440; the seed of a training is 100 + draw, so every arm of a draw sees the same windows and the same augmentation. The small U-Net of the harness (118,305 parameters), 500 / 600 / 1,000 steps for k = 1 / 5 / 20, batch 4, windows of 64 px, one thread; augmentation, loss, optimiser (AdamW, weight decay 1e-4), warm-up (5 %) and cosine decay to 1 % as protocol section 4; a fixed number of steps, the last weights, no early stopping, no model selection. The threshold of a run comes from its k training images on the harness's grid (0.05 to 0.95; `train.choose_threshold`); every record also holds the reading with the wider grid (0.002 to 0.998), the check of the network's output for a ceiling, and the loss of every step. The networks that are trained further are never written to disk: no network that saw a real label is kept. No network is pre-trained by this experiment, and nothing is rendered. Nothing about the size of the network belongs to this experiment, and nothing about another test than OCTA-500. OCTA-500 is a provisional copy (protocol, section 11); about a fifth of its eyes are diseased.

### 2.2 The arms: nine starts, each at two rates

Training from scratch and eight saved networks; every one of the nine at 0.002 (`fast`: the harness's rate of training from scratch) and at 0.0003 (`slow`: the harness's rate of training further), as in the third experiment; k = 1, 5, 20; three draws of the labelled images: 9 x 2 x 3 x 3 = 162 trainings. A run from a saved network and a run from scratch differ in their starting weights and in nothing else at one rate.

- **U**: {WHAT['U']}; 24 eyes {EYES['U']}, 96 pictures; three trainings (`U_s0`, `U_s1`, `U_s2`).
- **null**: {WHAT['null']}; three trainings (`null_s0`, `null_s1`, `null_s2`). U and null are THE PAIR OF DRAWS that the rule of section 4 reads.
- **earlier**: {WHAT['earlier']} ({EYES['earlier']}); two trainings (`earlier_s0`, `earlier_s1`). It is a third draw of the recipe, of eyes as well as of capillaries. It is described beside the pair by the same numbers and is NOT part of the rule. Its two networks are the files that the first test started from (`earlier_s0`: the first test's `g1lumen_units_inner`) and that the third experiment calls `g1lumen_units_inner` and `g1lumen_units_inner_t2`.

### 2.3 Are the eight saved networks of one recipe?

From their records (three forms: the tree builder's `tbt__*.json`, the tree check's `null2_*.json`, the harness's development records `dev__sim__*.json`), read before this text was fixed:

{recipe_table(nets)}

**Yes, by every number a record gives**: 2,000 steps at a peak rate of 0.002, batch 4, windows of 96 px, the first 87 pictures of the set to train on and the last 9 (the two last eyes) for the threshold, one thread, the harness's U-Net, seeds 0, 1 (, 2). The eight files are eight different files (eight SHA-256). What differs in HOW they were made, beside the set:

- **Who called the harness.** U: the tree builder's `tt_core.py`, through the harness's `train.run_and_score`. null: the check's `v_train.py`, by direct calls of the same functions in the same order (`train.set_seed`, `models.build`, `train.make_items`, `train.fit`). The check reports that this route gave one of the builder's saved networks again bit for bit (U on ROSE-1 deep, seed 0); that is the check's finding and nobody has checked it. earlier: the harness's own `experiments.simulated` in its development mode, on 3 and 4 December.
- **Code checksums.** The three records of U carry the SHA-256 of the harness's files (`train.py`, `datasets.py`, `metrics.py`, `models.py`, `experiments.py`, `paths.py`, `simset.py`): they are those of the files as they lie now. The records of the null set and of the earlier set carry no checksum of code. The harness's files were last changed between 2 December 20:44 and 3 December 06:27 UTC (file times), before any of the eight trainings (3 December 23:25 to 4 December 11:13), so by the file times all eight were trained by the harness as it lies now. PyTorch 2.15.0+cpu in the six records that name it (U, null).
- **The same seed gives the same first weights and, by the harness's seeding, the same sequence of picture numbers and windows** (`train.set_seed(seed)` before the network is built; the windows from a generator seeded with the same number): the mean loss of the first 20 steps of U and of null agrees by seed to within 0.001 ({v['U_s0']['loss_first']:.4f} / {v['null_s0']['loss_first']:.4f}, {v['U_s1']['loss_first']:.4f} / {v['null_s1']['loss_first']:.4f}, {v['U_s2']['loss_first']:.4f} / {v['null_s2']['loss_first']:.4f}). A training `s`i of U and the training `s`i of null therefore differ in the pictures (and in the caller) and in nothing else of the training.

Their scores with no real label, as their records give them (known before this text was fixed):

{zero_table(nets)}

Means, reading 1: U {mU:.4f}, null {mN:.4f}, earlier {mE:.4f}. The threshold of reading 1 comes from the nine threshold pictures of each set, which are a draw too (U 0.1 to 0.15, null 0.2 to 0.25, earlier 0.5): part of what the draws differ by with no label is the threshold that two simulated eyes give (the check, section 5). After k labels the threshold of every run comes from its k real images, by one rule for every arm.

### 2.4 What the two draws differ in, beside the capillaries and the noise

From the check of the tree experiment (its report, sections 6.6 and 11; its log, entries of 10:14, 10:24 and 10:43), which built the null set; not built again or measured again by me:

- The null set is the 24 eyes of U grown again as whole runs under the same variant file (all 24 have the builder's digests in every leaf) and laid into the bed generator's cache under the numbers 7501 to 7524. The generator keys every draw of the capillary bed by that number, so the bed is another bed on the same trees, landmarks and avascular zone.
- **It re-draws more than the capillaries**: also THE TRAITS THAT THE BED GENERATOR ADDS TO AN EYE (layer thicknesses and the like), which are keyed by the same number, and THE NOISE (noise seed 10 x number + acquisition). A null that kept the traits and moved only the capillaries was not made; this is the nearest null the pipeline allows without changing the generator's code.
- The large-vessel label of the null agrees with U's by a Dice of 0.97 (0.97 and 0.98 in the first two eyes): the trees are the same, and the label also holds what the bed generator hangs on them. So the LABELS of the two draws differ a little too. Label fraction of the training pictures: {v['U_s0']['label_fraction']:.4f} (U), {v['null_s0']['label_fraction']:.4f} (null). The pictures correlate 0.43 (the same eye, U against null), against 0.88 for the same bed under other noise.
- The nine threshold pictures are re-drawn with the rest (eyes 6523 and 6524 under the numbers 7523 and 7524), and with them the threshold of the reading with no label.
- Renderer, device, form, label rule, pictures per eye, layout: the builder's, by copies of its scripts with two marked lines of a paths file changed.
- The two draws were also trained by two callers of the harness (section 2.3), some hours apart on the same machine (U 06:46 to 08:41 UTC, null 10:59 to 11:13).

The earlier set differs from both in its eyes (6301 to 6324, grown by the pinned engine), in the stage that built it (the grader stage, pictures and labels copied from round 2's sets) and in its label fraction ({v['earlier_s0']['label_fraction']:.4f} against {v['U_s0']['label_fraction']:.4f}); its meta file names the same bed generator, renderer, device, form and label rule. Whether the higher label fraction is its eyes or something of its making is not known to me. That is why it is described and not read.

## 3. The blocks, their order, the budget and the cut

The queue (`code/dr_queue.py`) runs, in this order: its planted tests that load PyTorch (one process, no training); block z, the eight saved networks read with no label (one process, no training; each must give the scores of its own record again or the queue ends); the planted cell and its comparison (section 7); then the blocks of trainings. Within a block of trainings draw by draw, the cells of one draw together (a cut never leaves a draw with half its cells). The order is the order of what is kept: (a) scratch and the trainings s0 and s1 of U and of the null set at both rates, k = 5, then k = 1, then k = 20; (b) the two networks of the earlier set in the same cells; (c) the third trainings (s2) of U and of the null set.

{block_table(plan)}

The planned seconds of a job are today's medians of the third experiment's jobs on this machine, a little up ({PLANNED_SECONDS['1']} / {PLANNED_SECONDS['5']} / {PLANNED_SECONDS['20']} s for k = 1 / 5 / 20, whole process; {PLANNED_SECONDS['0']} s for a job without training).

**The budget and the cut, fixed here.** The queue may spend {BUDGET_MINUTES} minutes of jobs (the wall seconds of every process of it that had PyTorch loaded, whatever its end; the turns of other queues do not count). Before the first job of a block the queue adds the planned minutes of that block to the minutes spent so far; if the sum is over the budget the queue ends there, and that block and all blocks after it are NOT RUN. Nothing is run in another order to mend a cut, and no block is added. A cell with fewer than three draws of the labelled images gets no reading. Nothing is said by this experiment about what was not run. The queue starts a job only when no other process on the machine has PyTorch loaded, starts none while the third experiment's queue (a process whose own script is `fd_queue.py`) is alive, and gives another queue the turn after each of its jobs; so the clock runs longer than the budget.

## 4. How a result is read

Fixed here and computed by `code/dr_tables.py`, and a second time by separate code (`code/dr_check.py`); the tables print the word of every cell, nobody chooses it afterwards. No composite score: one table per k, no number is formed across k or across rates.

### 4.1 The numbers

S(a, r, k, d) is the mean Dice over the ten validation images of the run that starts from a (a saved network, or scratch), is trained at the rate r on the k images of draw d, and takes its threshold from those k images on the harness's grid. S_w is the same with the wider grid. For a set X (U, null, earlier), M(X, r, k, d) is the mean of S over the trainings of X that count (4.4).

### 4.2 The difference between the draws, and what the trainings of one draw lie apart

For every k and rate:

- **(i) The difference between the draws**: D_d = M(null, r, k, d) - M(U, r, k, d) for the three draws d of the labelled images; D is their mean, s_D their standard deviation (n - 1). Beside it every single value (each training of null minus each training of U, per draw), and **the range of D when one validation image is left out**: D computed ten times, each time with every score taken over the nine other validation images (the threshold of a run comes from its k training images and does not move).
- **(ii) What the trainings of ONE draw lie apart**: for every pair of trainings i < j of U, and every pair of null, w_d = S(X_i, r, k, d) - S(X_j, r, k, d) per draw of the labelled images, and w its mean over the three. W is the largest |w| over all pairs of both sets (two pairs with two trainings each, six with three).
- **(iii) The word.** The draws **differ** at that k and rate only where (1) the three D_d have one sign, (2) |D| is larger than W, and (3) |D| is not under the first test's floor for OCTA-500, 0.010 of Dice. Otherwise: **no difference that can be read**.
- **After k labels**, over the two rates: the draws **differ after k labels** only where both rates say 'differ', with the same sign; **no difference that can be read after k labels** where neither rate says 'differ'; **it depends on the rate** where one does and the other does not (or the signs differ), with both numbers.

Marks that stand beside a word and decide nothing: **OTHER WORD ON THE WIDER GRID** where the same rule on S_w gives the other word; **THIN** where the word is 'differ' and one of the ten values of D without one validation image fails condition (2) or (3) or has the other sign; **NEAR** where the word is 'no difference that can be read', the three D_d have one sign, and one of the ten values of D without one validation image passes conditions (2) and (3).

### 4.3 With no label

One number per saved network: its Dice on the validation part at the threshold of its own record (block z). D_0 = mean of null minus mean of U, every single difference (each training of null minus each of U), W_0 (the largest difference between two trainings of one set) and the range without one validation image. There are no draws of labelled images with no label, so condition (1) cannot be asked and NO WORD is given: the row is a description, with conditions (2) and (3) stated as numbers. The numbers of reading 2 of the tree experiment (the threshold from the 140 real training images) stand beside it from the records of the tree experiment and its check (section 2.3), not computed again here.

### 4.4 Which trainings count

At a k and rate a training of U or of null counts when its three draws of the labelled images have their records. THE READING is made with every training that counts, the same number for both sets: s0, s1 and s2 where block c was run for that k, s0 and s1 where it was not. Where three count, the same numbers with s0 and s1 alone stand beside the reading as a description.

### 4.5 The earlier set (a description, not part of the rule)

The same numbers for earlier minus U and for earlier minus null (M of the earlier set over its two trainings; U and null as they count in 4.4), with what its two trainings lie apart, per k and rate and with no label. No word is formed from them. They show a third draw of the recipe in which the eyes differ as well.

### 4.6 Each start against scratch at the same rate: the first test's rule

So that the size of a draw can be held against the size of a gain. For each of the eight saved networks, per k and rate: d = S(start) - S(scratch) on the same draw of the labelled images and at the same rate, m the mean of the three d, s their standard deviation; **up** or **down** only if the three d have one sign, |m| > s and |m| is not under the floor of 0.010, and the wider grid gives the same; otherwise **nothing** (rules 1 to 4 of the first addendum, computed by the first test's own functions `read_cell` and `one_grid`, from an unchanged copy of its `fd_tables.py`). The reading of a SET against scratch at a rate and k is up (down) if every training of it that counts reads up (down), nothing if every one reads nothing, 'the trainings differ' otherwise (the third addendum, section 4.3, for two or three trainings). Beside it the mean gain of the set, G(X) = mean over d of M(X, r, k, d) - S(scratch, r, k, d); G(null) - G(U) is D.

**Does the reading against scratch hang on the draw?** Fixed here: at a k and rate it is said to hang on the draw where the reading of the set U against scratch and that of the set null are two different words; not where they are the same word. That sentence is a description of two draws; the word of 4.2 is the reading.

### 4.7 The yardsticks, and the descriptions that will be given

Beside D stand, as numbers known before (section 1): the floor of 0.010, and for the slow rate the first test's differences between kinds of starts at the same k (every start of the first test was trained further at 0.0003). For the fast rate no checked experiment gives a difference between kinds of starts on OCTA-500.

Descriptions that the tables will give for every k and rate, fixed here so that none is chosen after a number is seen; none of them makes or unmakes a word:

- **seed by seed**: null_s i minus U_s i for the trainings that share a pre-training seed (the same first weights and windows; section 2.3), per draw of the labelled images and as means;
- **the share that is left**: D after k labels as a share of D_0;
- **a Welch test** of the per-training means (each the mean over the three draws of the labelled images) of null against U, where three trainings of each count: t, degrees of freedom and two-sided p. It asks whether the two draws differ by more than their trainings scatter, whatever the size; it is no reading;
- **a rough count of draws**, by a formula fixed here: if the scatter between draws of one set were what this ONE pair shows (sigma^2 = D^2 / 2), a comparison of two sets with n draws each has a standard error of the difference of sigma x sqrt(2 / n); for that to be at most half of a difference Delta, n must be at least 4 D^2 / Delta^2. Given for Delta = 0.010 (the floor), rounded up, at least 1. One pair of draws gives the scatter with one degree of freedom: the count can be wrong by a large factor either way.

### 4.8 Rules of the earlier addenda that hold here unchanged

- **Nothing is mended after the fact** (first addendum, rule 10): a run that fails is run again from its start and gives the same record (same draw, same seed); no run is repeated with another seed, no start exchanged, no k, draw, rate, arm or cell added, no threshold rule changed once the first training has been made. A change is a new addendum, and its records are never pooled with these.
- A network with a ceiling, and a run that marks nothing on a validation picture, are named and their scores stand as measured.
- **No rate is chosen by a validation score**; every statement is a statement per rate, and 'after k labels' needs both.
- **The cells of earlier experiments made again.** The nine runs from scratch at 0.002 and the nine runs of `earlier_s0` at 0.0003 are cells of the first test. The tables say for each whether it is the first test's record again (threshold, score on the trained images, the scores of every validation image on both grids, first and last loss). If one is not, the differences are still printed and the answer says that this copy of the code does not give the first test's numbers, where and by how much.
- **The labels are their graders' policy**; the score is agreement with it.

## 5. What is decided by which outcome

Per k (1, 5, 20), by the words of section 4.2:

| outcome | what is said | what follows for the few-label tables (E27, E27b, E27c) and for a later experiment |
|---|---|---|
| **the draws differ after k labels** | With k real labels the score still hangs on which draw of the simulated set the network was pre-trained on: by more than two trainings of one draw lie apart, by at least the floor, at both rates. | At that k simulated starts CANNOT be ranked from one draw each. A difference between two simulated starts in a few-label table at that k is no difference of the sets unless it is held against draws of each set. A later comparison at that k needs several draws of every set (at least three, so that a scatter between draws exists at all) and its floor from that scatter; the rough count of 4.7 is given beside. |
| **no difference that can be read after k labels** | This pair of draws shows, with k labels, no difference above what two trainings of one draw lie apart and above the floor, at either rate. | At that k this pair gives no reason against reading a difference between two simulated starts that passes the first test's rule (one sign, mean above spread, 0.010 or more) from one draw each; such a difference is larger than what this re-draw moved. A difference UNDER the floor stays unread, as before. It does NOT say that draws do not differ after labels: D, its range and the first test's differences between kinds of starts stand beside the word, and where |D| is as large as a difference that a few-label table reads between two kinds of starts, the answer says so in its description. A later comparison keeps at least one null pair beside it, as `FOR_THE_FINAL_COMPARISON.md` (item 10) asks. |
| **it depends on the rate** | Both numbers; the rate at which the draws differ is named. | At that rate no ranking from one draw each; at the other as the row above. |

- **'Start minus training from scratch'** is not a comparison of two sets. Where the reading of U against scratch and that of the null set are two different words at a k and rate (section 4.6), the answer says that the first test's kind of reading hangs on the draw of the start there; where they are the same word at every k and rate, that it did not in this pair.
- **One pair of draws cannot give the scatter between draws.** It says whether a difference of this size is there between these two; a third draw may lie farther off or nearer. The earlier set, a third draw in which the eyes differ too, is described beside the pair for that reason, and nothing is read from it.
- **The null set re-draws more than the capillaries** (section 2.4). A difference that is read is a difference between two draws of bed, added traits, noise and threshold pictures together; this experiment cannot say which of them carries it.

## 6. What this experiment cannot show

- **One pair of draws.** Whether a difference is there at this size between these two; not the scatter between draws, and not that draws never matter.
- **Three draws of the labelled images.** They show a direction, not a size. At k = 20 the draws share a few images (20 of 140 each), and all are scored on the same validation images.
- **Ten validation images**, of a provisional copy of OCTA-500 in which about a fifth of the eyes are diseased. The range without one image is given; what other images would do is not known.
- **One small network** (118,305 parameters); a larger one may keep more of its pre-training, or less.
- **One test.** On ROSE-1 deep the re-draw moved the score with no label by 8 points of cl-F1, twenty times what it moved on OCTA-500; nothing here says what labels do to that.
- **A null set that re-draws more than the capillaries**: the added traits of the eyes, the noise and the threshold pictures too (section 2.4), and it was trained by another caller of the harness.
- **Two rates, the first test's steps.** No rate between them, no other number of steps.
- **Two or three trainings of a draw**: W is the largest of two or six differences, each a mean over three draws of the labelled images.
- **Designed after the tree experiment, its check and the first test were seen**, on the same validation images and draws of the labelled images as the three few-label experiments: a further look, not a replication.
- **Not the test parts.** Whatever this shows is to be confirmed once, on the test parts, with rules fixed first.

## 7. What was known, and what was run, before this text was fixed

- Known: everything in section 1 and the tables of sections 2.3 and 2.4.
- Run by this stage before the text was fixed: nothing that loads PyTorch. NO TRAINING of any kind, no timing run, no pilot, no reading of a network. Scripts without PyTorch: a listing of the records of the eight saved networks and of the first test's OCTA-500 records (the numbers named above), the reading of the wall seconds of the third experiment's jobs, the patch that makes this folder's copies of the code (`code/dr_patch_core.py`), this file's generator (`code/dr_make_addendum.py`), and `dr_tests.py guards` (the guards against planted paths and planted samples; no picture of a test part is opened by it).
- Run after the text was fixed and before the blocks of trainings, the PLANTED TESTS of this copy of the code: `dr_tests.py guards plan` under the fixed text (the guards refuse a test part and a validation image in training; the plan is the first test's in every number; the eight files are there with the SHA-256 above and no two are the same). Then, by the queue: `dr_tests_torch.py` (in a root of its own the real function must refuse, before any training: a record made under another addendum, cells that the plan does not have, a validation image and a test identifier planted as a draw, a saved network that is not the addendum's, the test part through the harness's own loader; each of the eight saved networks loads into the harness's U-Net, and no two are the same network); block z; and ONE PLANTED CELL: training from scratch at 0.002 with k = 5, draw 0, which is a cell of block a5 and, with the third experiment's constants, a cell of the third experiment and of the first test. Its record must be the third experiment's record of that cell again (`fewequal__fast__octa500_3m__unet__k5__d0__scratch.json`, the one record of that experiment that is read here, for this alone) and the first test's (`fewdev__octa500_3m__unet__k5__d0__scratch.json`), number for number. If the planted tests, a reading of block z or the planted cell do not hold, the queue ends and nothing more is run.

## 8. The plan block

The queue (`code/dr_queue.py`), the function that runs a cell (`code/fd_core.py`) and the table maker (`code/dr_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the queue:

    cd {fd_paths.REAL_ROOT}
    setsid nohup {fd_paths.PY} -I -B code/dr_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records.) `known_before` repeats, for the tables, numbers that were known when this text was fixed (sections 1 and 2.3); nothing of it is a result of this experiment.

{fd_plan.BEGIN}
```json
{json.dumps(plan, indent=1)}
```
{fd_plan.END}
"""


def main() -> int:
    nets, first = gather(), first_test_pairs()
    plan = make_plan(nets, first)
    now = time.strftime("%d %B %Y, %H:%M", time.gmtime())
    out = text(nets, first, plan, now)
    if "--show" in sys.argv:
        print(recipe_table(nets), zero_table(nets), first_table(first), block_table(plan), sep="\n\n")
        print(f"\n{len(fd_plan.jobs(plan))} jobs; {len(fd_plan.cells(plan))} trainings; text of {len(out)} characters")
        return 0
    if fd_paths.REAL_RUNS.exists() and any(fd_paths.REAL_RUNS.glob("*.json")):
        print("NOT WRITTEN: records exist already; the addendum is fixed before the first training and not written again")
        return 2
    path = fd_paths.REAL_ROOT / "addendum.md"
    path.write_text(out)
    print(f"wrote {path}: {len(out)} characters; SHA-256 {sha(path)}; fixed {now} UTC")
    return 0


if __name__ == "__main__":
    sys.exit(main())
