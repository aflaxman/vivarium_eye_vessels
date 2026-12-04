"""The tables of the SECOND few-label experiment: results.md and results.json from runs/. No PyTorch.

    python -I -B fr_tables.py

One block per test and k, never a number across tests (no composite score). Records of this experiment (runs/, those
that carry the SHA-256 of the addendum that lies there now) and, BESIDE them, the records of the first test
(eval/few_dev/runs/, those that carry the SHA-256 of the first addendum, which the plan block names). The two are
never pooled: a difference that is READ by the rule is formed between two records of this experiment, or between two
records of the first test. Where a number is formed between a record of this experiment and a record of the first
test (what a variant does to a start: the same draw, the same seed, one thing changed) it is marked with a dagger
and is a description; that the first test's numbers are what this copy of the code gives with the first test's
constants is shown by the `base` cells, which are made again here and compared with the first test's records.

THE READING OF A CELL is the first test's rule, by the first test's own functions: fd_tables.py in this folder is an
unchanged copy of eval/few_dev/code/fd_tables.py (the planted tests compare the SHA-256), and read_cell(), one_grid()
and carried() are imported from it. From the three per-draw differences d of a pair, m their mean, s their standard
deviation (n - 1):
  "up" / "down"   all three d have the sign of m, AND |m| > s, AND |m| >= the floor (0.010 for Dice), AND the same
                  holds, with the same sign, for the wider threshold grid
  "nothing"       otherwise;   "incomplete": not all three draws have a record for both runs
A pair is CARRIED on a test under a variant when it reads the same direction at both k that the variant has there.

Per test and k:
  0. the first test's cells made again (variant base): identical to the first test's records, or the largest difference
  1. the validation score of every run: the first test, RATE, LONG, SLOW
  2. start minus from scratch UNDER THE SAME VARIANT on the same draw, with the reading
  3. what a variant does to a run (variant minus the first test's constants, same draw)
  4. is the handicap gone: the training loss at the end and the score on the trained images, against scratch under the same variant
  5. one pre-trained start minus another, under each variant
  6. beside the score: steps, rate, thresholds, marked fraction, ceilings
  7. the loss over the run (the mean of every twentieth of the steps; this experiment's records only)
  8. the statements that the addendum fixes for each start (section 5 of the addendum), computed here
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
import fd_tables as first_rule  # noqa: E402  the first test's table maker, unchanged: its rule functions are used, nothing else

mean, sd = first_rule.mean, first_rule.sd
SCRATCH = fd_plan.SCRATCH
TITLES = {"giarratano": "Giarratano: every visible vessel (Dice)", "octa500_3m": "OCTA-500 3 mm: large vessels (Dice)",
          "rose1_svc": "ROSE-1 superficial: thick vessels as pixels and thin ones as lines (Dice)",
          "rose1_dvc": "ROSE-1 deep: centre lines around the avascular zone (cl-F1 within 3 px)"}
SCORE_NAMES = {"dice": "Dice", "cl_f1": "cl-F1@3"}
ROLE_WORDS = {"scratch": "from scratch", "nullcurves": "NULL SET `nullcurves`", "kreitner": "earlier simulator `kreitner`"}
NOT_CLEAN = ("giarratano", "rose1_svc", "rose1_dvc")
NOT_CLEAN_TEXT = ("The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted "
                  "on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation "
                  "parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this "
                  "set stands under that.")
VARIANT_WORDS = {"first": "FIRST TEST (scratch 0.002, start 0.0003; its own records)", "base": "base (the first test's constants, made again here)",
                 "rate": "RATE (start at 0.002, same steps)", "long": "LONG (first test's rates, 4 x the steps)", "slow": "SLOW (scratch at 0.0003, same steps)"}
SAME_KEYS = ("threshold", "select_score", "per_image", "summary", "loss_first", "loss_last", "steps", "lr", "seed", "crop", "batch", "n_train", "n_select", "n_test",
             "train_ids", "trained_on", "scored_ids", "threshold_at_end_of_grid", "parameters", "primary")


def value(rec: dict, primary: str, wide: bool = False) -> float:
    return float((rec["wider_grid"]["summary"] if wide else rec["summary"])[primary]["mean"])


def check_record(rec: dict, plan: dict) -> str | None:
    """Why a record of this experiment is not a cell of the plan as the addendum fixes it, or None."""
    variant, test, init, k, draw = rec.get("variant"), rec.get("test_set"), rec.get("init"), rec.get("k"), rec.get("draw")
    if (variant, test, k, draw, init) not in fd_plan.cells(plan):
        return "not a cell of the plan"
    if rec.get("scored_ids") != plan["scored_ids"][test] or [r["sid"] for r in rec["per_image"]] != plan["scored_ids"][test]:
        return "its scored images are not the validation part the addendum names"
    ids = plan["draw_ids"][test][str(k)][plan["draws"].index(draw)]
    if rec.get("train_ids") != ids or [s.split("_")[-1] for s in rec.get("trained_on", [])] != ids:
        return "its training images are not the draw the addendum lists"
    if set(rec["trained_on"]) & set(rec["scored_ids"]):
        return "an image is both trained on and scored"
    steps, lr = fd_plan.numbers(plan, variant, k, init)
    if (rec["steps"], rec["crop"], rec["batch"], rec["lr"], rec["seed"], rec["threads"]) != (steps, plan["window_px"], plan["batch"], lr, plan["seed_base"] + draw, plan["threads"]):
        return "a number of its training is not the plan's"
    if init != SCRATCH and (rec.get("init_weights") or {}).get("sha256") != plan["weights_sha256"][test][init]:
        return "it started from another file than the addendum names"
    if len(rec.get("losses") or []) != steps:
        return "it does not hold the loss of every step"
    return None


def check_first(rec: dict, plan: dict) -> str | None:
    """Why a record of the first test is not the first test's cell of the same draw with the first test's constants, or None."""
    test, init, k, draw = rec.get("test_set"), rec.get("init"), rec.get("k"), rec.get("draw")
    if test not in plan["tests"] or init not in plan["inits"][test] or str(k) not in plan["steps"] or draw not in plan["draws"]:
        return "not a test, start, k or draw of this plan"
    ids = plan["draw_ids"][test][str(k)][plan["draws"].index(draw)]
    if rec.get("train_ids") != ids or rec.get("scored_ids") != plan["scored_ids"][test]:
        return "other images"
    want_lr = plan["lr_scratch"] if init == SCRATCH else plan["lr_finetune"]
    if (rec["steps"], rec["crop"], rec["batch"], rec["lr"], rec["seed"], rec["threads"]) != (plan["steps"][str(k)], plan["window_px"], plan["batch"], want_lr, plan["seed_base"] + draw, plan["threads"]):
        return "other numbers of the training"
    if init != SCRATCH and (rec.get("init_weights") or {}).get("sha256") != plan["weights_sha256"][test][init]:
        return "another saved network"
    return None


def load_records(runs: Path, first_runs: Path, plan: dict, sha: str) -> tuple[dict, dict, list[str], dict]:
    mine, first, others = {}, {}, []
    for p in sorted(Path(runs).glob(fd_plan.PREFIX + "*.json")):
        try:
            rec = json.loads(p.read_text())
        except (OSError, ValueError):
            others.append(f"{p.name}: cannot be read")
            continue
        if rec.get("addendum_sha256") != sha:
            others.append(f"{p.name}: made under another addendum ({str(rec.get('addendum_sha256'))[:12]})")
            continue
        why = check_record(rec, plan)
        if why is not None:
            others.append(f"{p.name}: {why}")
            continue
        mine[(rec["variant"], rec["test_set"], rec["k"], rec["draw"], rec["init"])] = rec
    note = {"first_records_read": 0, "first_records_of_another_addendum": 0, "first_records_not_a_cell_of_this_plan": 0}
    for p in sorted(Path(first_runs).glob("fewdev__*.json")):
        try:
            rec = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        if rec.get("stage") != "few_labels_dev":
            continue
        if rec.get("addendum_sha256") != plan["first_addendum_sha256"]:
            note["first_records_of_another_addendum"] += 1
            continue
        if check_first(rec, plan) is not None:
            note["first_records_not_a_cell_of_this_plan"] += 1
            continue
        first[(rec["test_set"], rec["k"], rec["draw"], rec["init"])] = rec
        note["first_records_read"] += 1
    return mine, first, others, note


def same_record(a: dict, b: dict) -> tuple[bool, float, list[str]]:
    """Is a record of this experiment's `base` variant the first test's record again? (identical, largest difference of a per-image number, the keys that differ)"""
    differ = [key for key in SAME_KEYS if a.get(key) != b.get(key)]
    if a["wider_grid"]["per_image"] != b["wider_grid"]["per_image"] or a["wider_grid"]["threshold"] != b["wider_grid"]["threshold"]:
        differ.append("wider_grid")
    if {k: v for k, v in a["output_check"].items()} != {k: v for k, v in b["output_check"].items()}:
        differ.append("output_check")
    worst = 0.0
    for ra, rb in zip(a["per_image"], b["per_image"]):
        for key, v in ra.items():
            if key != "sid" and isinstance(v, (int, float)) and isinstance(rb.get(key), (int, float)):
                worst = max(worst, abs(v - rb[key]))
    return not differ, worst, differ


def difference(a: dict, b: dict, draws: list[int], primary: str, floor: float | None, n_draws: int) -> dict:
    """a and b: draw -> record. The paired differences of the validation score on the draws both have, and the reading by the first test's rule."""
    both = [d for d in draws if d in a and d in b]
    ds = [value(a[d], primary) - value(b[d], primary) for d in both]
    dw = [value(a[d], primary, wide=True) - value(b[d], primary, wide=True) for d in both]
    if both:
        reading, why = first_rule.read_cell(ds, dw, floor, n_draws)
    else:
        reading, why = "incomplete", f"0 of {n_draws} draws"
    fit = [a[d]["select_score"] - b[d]["select_score"] for d in both]
    loss = [a[d]["loss_last"] - b[d]["loss_last"] for d in both]
    return {"draws": both, "per_draw": ds, "mean": mean(ds) if ds else None, "sd": sd(ds) if ds else None, "per_draw_wide": dw, "wide_mean": mean(dw) if dw else None,
            "wide_sd": sd(dw) if dw else None, "floor": floor, "reading": reading, "why": why,
            "fit_per_draw": fit, "fit_mean": mean(fit) if fit else None, "loss_per_draw": loss, "loss_mean": mean(loss) if loss else None,
            "fit_lower_in_every_draw": len(both) == n_draws and all(x < 0 for x in fit), "fit_higher_in_every_draw": len(both) == n_draws and all(x > 0 for x in fit),
            "loss_higher_in_every_draw": len(both) == n_draws and all(x > 0 for x in loss), "loss_lower_in_every_draw": len(both) == n_draws and all(x < 0 for x in loss),
            "runs_with_a_ceiling": sum(bool(r[d]["output_check"]["ceiling"]) for r in (a, b) for d in both),
            "runs_that_mark_nothing_on_a_picture": sum(bool(r[d]["output_check"].get("pictures_with_nothing_marked", 0)) for r in (a, b) for d in both)}


def score_row(who: str, init: str, recs: dict, draws: list[int], primary: str) -> dict | None:
    have = [d for d in draws if d in recs]
    if not have:
        return None
    rs = [recs[d] for d in have]
    vals, wide = [value(r, primary) for r in rs], [value(r, primary, wide=True) for r in rs]
    curves = [r["loss_by_twentieth"] for r in rs if r.get("loss_by_twentieth")]
    return {"who": who, "init": init, "draws": have, "n": len(rs), "complete": len(have) == len(draws), "steps": rs[0]["steps"], "lr": rs[0]["lr"],
            "per_draw": vals, "mean": mean(vals), "sd": sd(vals), "per_draw_wide": wide, "wide_mean": mean(wide), "wide_sd": sd(wide),
            "fit": [r["select_score"] for r in rs], "loss_last": [r["loss_last"] for r in rs], "loss_first": [r["loss_first"] for r in rs],
            "thresholds": [r["threshold"] for r in rs], "thresholds_wide": [r["wider_grid"]["threshold"] for r in rs],
            "at_end_of_grid": sum(bool(r["threshold_at_end_of_grid"]) for r in rs), "marked": [r["summary"]["pred_fraction"]["mean"] for r in rs],
            "labelled": mean([r["summary"]["label_fraction"]["mean"] for r in rs]), "ceilings": sum(bool(r["output_check"]["ceiling"]) for r in rs),
            "empty": sum(bool(r["output_check"].get("pictures_with_nothing_marked", 0)) for r in rs),
            "highest_outputs": [r["output_check"]["highest_output"] for r in rs], "train_time_s": mean([r["train_time_s"] for r in rs]),
            "gap_fit_minus_validation": mean([r["select_score"] - value(r, primary) for r in rs]),
            "curve": [mean([c[i] for c in curves]) for i in range(20)] if len(curves) == len(rs) else None}


def statement(first: dict | None, row: dict, variant: str) -> str:
    """Section 5 of the addendum, for one start under one variant (the reading of start minus scratch under that variant)."""
    r = row["reading"]
    if r == "incomplete":
        return "incomplete: no statement"
    was_down = first is not None and first["reading"] == "down"
    if r == "up":
        return "HELPS: above from scratch under this variant"
    if r == "down":
        if row["fit_lower_in_every_draw"]:
            return "STILL BELOW from scratch, and still lower on its own training images in every draw: this variant has not taken the handicap out"
        return "STILL BELOW from scratch although it is not lower on its own training images in every draw: a worse start, not a slower training"
    return "no difference to from scratch is shown" + ("; the cost that the first test read is not read under this variant" if was_down else "")


def handicap(block: dict, n_draws: int) -> dict | None:
    """Section 5.4 of the addendum: "the handicap was real" on a test at a k that has SLOW and RATE. (a) SLOW reads down against base from scratch;
    (b) under RATE at least three of the four starts are not lower than scratch on their own training images in every draw, or their difference to
    scratch on the validation part has moved up in every draw against the first test's."""
    slow = next((e for e in block["effects"] if e["variant"] == "slow" and e["init"] == SCRATCH), None)
    rows = {(r["variant"], r["a"]): r for r in block["to_scratch"]}
    starts = [i for i in block["inits"] if i != SCRATCH and ("rate", i) in rows]
    if slow is None or not starts:
        return None
    per_start = []
    for init in starts:
        r, f = rows[("rate", init)], rows.get(("first", init))
        complete = len(r["draws"]) == n_draws and f is not None and len(f["draws"]) == n_draws
        moved = [a - b for a, b in zip(r["per_draw"], f["per_draw"])] if complete else []
        per_start.append({"init": init, "complete": complete, "not_lower_on_its_training_images_in_every_draw": complete and not r["fit_lower_in_every_draw"],
                          "difference_to_scratch_moved_up_in_every_draw": complete and all(x > 0 for x in moved), "moved_per_draw": moved,
                          "mended": complete and ((not r["fit_lower_in_every_draw"]) or all(x > 0 for x in moved))})
    if slow["reading"] == "incomplete" or not all(x["complete"] for x in per_start):
        return {"a": None, "b": None, "verdict": "incomplete: not said", "slow": slow["reading"], "starts": per_start}
    a = slow["reading"] == "down"
    n = sum(x["mended"] for x in per_start)
    b = n >= 3
    verdict = ("THE HANDICAP WAS REAL: the rate alone costs training from scratch more than the floor, and at the rate of training from scratch the starts no longer show what the diagnosis found" if a and b else
               "the rate matters from scratch, and raising it did NOT mend the starts" if a else
               "the higher rate mends the starts, but the control does not show what the rate costs by itself" if b else "the suspicion is NOT confirmed")
    return {"a": a, "b": b, "starts_mended": n, "n_starts": len(per_start), "verdict": verdict, "slow": slow["reading"], "slow_mean": slow["mean"], "starts": per_start}


def build(runs: Path | None = None, addendum: Path | None = None, first_runs: Path | None = None) -> dict:
    runs = fd_paths.RUNS if runs is None else Path(runs)
    first_runs = fd_paths.FIRST_RUNS if first_runs is None else Path(first_runs)
    plan, sha = fd_plan.load(addendum)
    mine, first, others, note = load_records(runs, first_runs, plan, sha)
    planned = fd_plan.jobs(plan)
    draws, n_draws = plan["draws"], len(plan["draws"])
    codes = {json.dumps(r.get("code_sha256"), sort_keys=True) for r in mine.values()}
    doc: dict = {"written_utc": fd_machine.utc(), "addendum_sha256": sha, "first_addendum_sha256": plan["first_addendum_sha256"], "runs": str(runs), "first_runs": str(first_runs),
                 "records_not_used": others, "jobs_planned": len(planned), "jobs_with_a_record": len(mine), "versions_of_the_code_among_the_records": len(codes), **note,
                 "note": "validation parts alone; no test image; no composite score; this experiment's records and the first test's are never pooled", "blocks": []}
    order = []
    for test in plan["tests"]:
        ks = sorted({b["k"] for b in plan["blocks"] if b["test"] == test} | {k for v, t, k, d, i in plan["planted"] if t == test}, reverse=True)
        order += [(test, k) for k in ks]
    for test, k in order:
        primary = plan["primary"][test]
        inits = plan["inits"][test]
        pre = [i for i in inits if i != SCRATCH]
        run_variants = sorted({v for (v, t, kk, d, i) in fd_plan.cells(plan) if t == test and kk == k}, key=fd_plan.VARIANTS.index)

        def got(variant: str, init: str) -> dict:
            if variant == "first":
                return {d: first[(test, k, d, init)] for d in draws if (test, k, d, init) in first}  # noqa: B023
            return {d: mine[(variant, test, k, d, init)] for d in draws if (variant, test, k, d, init) in mine}  # noqa: B023

        block: dict = {"test": test, "k": k, "primary": primary, "variants": run_variants, "inits": inits, "n_scored": len(plan["scored_ids"][test]),
                       "scored_ids": plan["scored_ids"][test], "floor": plan["floors"][test], "reproduced": [], "scores": [], "to_scratch": [], "effects": [], "pairs": [],
                       "statements": [], "flags": []}
        # 0. the first test's cells made again
        for (v, t, kk, d, i) in sorted(fd_plan.cells(plan)):
            if v == "base" and t == test and kk == k:
                a, b = mine.get((v, t, kk, d, i)), first.get((t, kk, d, i))
                if a is None or b is None:
                    block["reproduced"].append({"init": i, "draw": d, "made": a is not None, "first_test_has_it": b is not None, "identical": None})
                else:
                    same, worst, differ = same_record(a, b)
                    block["reproduced"].append({"init": i, "draw": d, "made": True, "first_test_has_it": True, "identical": same, "largest_difference_of_a_score": worst, "fields_that_differ": differ,
                                                "score": value(a, primary), "first_test_score": value(b, primary)})
        # 1. scores
        for init in inits:
            for who in ("first", "base", "rate", "long", "slow"):
                row = score_row(who, init, got(who, init), draws, primary)
                if row is not None:
                    block["scores"].append(row)
                    for d, r in got(who, init).items():
                        oc = r["output_check"]
                        if oc["ceiling"]:
                            block["flags"].append(f"CEILING: {who}, {init}, draw {d}: highest output {oc['highest_output']:.6f} on "
                                                  f"{max(oc['mean_share_of_pixels_at_the_highest_output'], oc.get('mean_share_of_pixels_at_each_pictures_own_highest', 0.0)):.3%} of the pixels")
                        if oc.get("pictures_with_nothing_marked", 0):
                            block["flags"].append(f"NOTHING MARKED: {who}, {init}, draw {d}: on {oc['pictures_with_nothing_marked']} of the {len(r['per_image'])} validation pictures (threshold {r['threshold']})")
        # 2. start minus scratch under the same variant
        scratch_of = {"first": ("first", SCRATCH), "rate": ("base", SCRATCH), "long": ("long", SCRATCH)}
        for init in pre:
            floor = fd_plan.floor_of(plan, test, init, SCRATCH)
            for variant in ("first", "rate", "long"):
                if variant != "first" and variant not in run_variants:
                    continue
                a, b = got(variant, init), got(*scratch_of[variant])
                if variant != "first" and not any((variant, test, k, d, init) in fd_plan.cells(plan) for d in draws):
                    continue
                row = difference(a, b, draws, primary, floor, n_draws)
                block["to_scratch"].append({"variant": variant, "a": init, "b": SCRATCH, "between_experiments": False, **row})
            if "slow" in run_variants:  # a description: the first test's start against scratch at the SAME low rate
                row = difference(got("first", init), got("slow", SCRATCH), draws, primary, floor, n_draws)
                block["to_scratch"].append({"variant": "equal_low_rate", "a": init, "b": SCRATCH, "between_experiments": True, **row})
        # 3. what a variant does to a run
        floor0 = plan["floors"][test]
        for init in inits:
            if init != SCRATCH:
                for variant in ("rate", "long"):
                    if any((variant, test, k, d, init) in fd_plan.cells(plan) for d in draws):
                        block["effects"].append({"variant": variant, "init": init, "minus": "the first test's run of the same start", "between_experiments": True,
                                                 **difference(got(variant, init), got("first", init), draws, primary, floor0, n_draws)})
            else:
                for variant in ("long", "slow"):
                    if any((variant, test, k, d, init) in fd_plan.cells(plan) for d in draws):
                        block["effects"].append({"variant": variant, "init": init, "minus": "from scratch with the first test's constants, made again here (base)", "between_experiments": False,
                                                 **difference(got(variant, init), got("base", init), draws, primary, floor0, n_draws)})
        # 5. pairs of pre-trained starts
        for a, b in fd_plan.pairs_of(plan, test):
            key = f"{test}|{a}|{b}"
            not_read = any(x in plan["pair_floors"] and plan["pair_floors"][x] is None for x in (key, f"{test}|{b}|{a}"))
            floor = None if not_read else fd_plan.floor_of(plan, test, a, b)
            for variant in ("first", "rate", "long"):
                if variant != "first" and not (any((variant, test, k, d, a) in fd_plan.cells(plan) for d in draws) and any((variant, test, k, d, b) in fd_plan.cells(plan) for d in draws)):
                    continue
                block["pairs"].append({"variant": variant, "a": a, "b": b, "between_experiments": False, **difference(got(variant, a), got(variant, b), draws, primary, floor, n_draws)})
        # 8. statements
        for init in pre:
            rows = {r["variant"]: r for r in block["to_scratch"] if r["a"] == init}
            f = rows.get("first")
            entry = {"init": init, "first": None if f is None else {"mean": f["mean"], "reading": f["reading"], "one_sign_negative": bool(f["per_draw"]) and all(x < 0 for x in f["per_draw"])}, "variants": {}}
            for variant in ("rate", "long"):
                if variant not in rows:
                    continue
                r = rows[variant]
                share = None
                if f is not None and entry["first"]["one_sign_negative"] and r["mean"] is not None and len(r["draws"]) == n_draws:
                    share = 1.0 - r["mean"] / f["mean"]
                entry["variants"][variant] = {"mean": r["mean"], "sd": r["sd"], "reading": r["reading"], "why": r["why"], "fit_mean": r["fit_mean"], "loss_mean": r["loss_mean"],
                                              "fit_lower_in_every_draw": r["fit_lower_in_every_draw"], "loss_higher_in_every_draw": r["loss_higher_in_every_draw"],
                                              "share_of_the_first_tests_deficit_that_is_gone": share, "statement": statement(f, r, variant)}
            read = [v["reading"] for v in entry["variants"].values() if v["reading"] != "incomplete"]
            entry["variants_agree"] = None if len(read) < 2 else len(set(read)) == 1
            block["statements"].append(entry)
        block["handicap"] = handicap(block, n_draws)
        doc["blocks"].append(block)
    # over k: carried, per test, variant and pair
    doc["over_k"] = []
    for test in plan["tests"]:
        blocks = [b for b in doc["blocks"] if b["test"] == test]
        for kind in ("to_scratch", "pairs"):
            keys = dict.fromkeys((r["variant"], r["a"], r["b"]) for b in blocks for r in b[kind] if not r["between_experiments"])
            for variant, a, b_ in keys:
                per_k = {b["k"]: next((r["reading"] for r in b[kind] if (r["variant"], r["a"], r["b"]) == (variant, a, b_)), None) for b in blocks}
                per_k = {k: v for k, v in per_k.items() if v is not None}
                if variant == "first":  # the first test read three k; its own tables hold its 'carried'. Here: the k of this plan only
                    over = "see the first test's tables"
                elif len(per_k) < 2:
                    over = "one k only: nothing can be carried"
                else:
                    over = first_rule.carried(list(per_k.values()))
                doc["over_k"].append({"test": test, "kind": kind, "variant": variant, "a": a, "b": b_, "readings": per_k, "over_k": over})
    # rule 7 of the first addendum: better use of labels, or a saving of training time
    doc["use_of_labels"] = []
    for test in plan["tests"]:
        blocks = [b for b in doc["blocks"] if b["test"] == test]
        for variant in ("rate", "long"):
            for init in [i for i in plan["inits"][test] if i != SCRATCH]:
                rows = {b["k"]: r for b in blocks for r in b["to_scratch"] if (r["variant"], r["a"]) == (variant, init)}
                if not rows:
                    continue
                at_most = max(int(k) for k in plan["steps"])
                stays = at_most in rows and rows[at_most]["reading"] == "up"
                well = [k for k, r in rows.items() if r["reading"] == "up" and r["mean"] > plan["well_above"][test]]
                doc["use_of_labels"].append({"test": test, "variant": variant, "init": init, "reading": ("speaks for better use of labels: " + (f"the gain remains at k = {at_most}" if stays else "")
                                             + (" and " if stays and well else "") + (f"the gain is above {plan['well_above'][test]:.3f} at k = {well}" if well else "")) if (stays or well) else
                                             "no more than a saving of training time can be read (no gain that remains at the largest k, none above " f"{plan['well_above'][test]:.3f})"})
    return doc


def _f(x: float | None, signed: bool = False) -> str:
    if x is None:
        return "-"
    return f"{x:+.3f}" if signed else f"{x:.3f}"


def _draws(xs: list[float], signed: bool = False) -> str:
    return " / ".join(_f(x, signed) for x in xs)


def _name(init: str, test: str) -> str:
    if init in ROLE_WORDS:
        return ROLE_WORDS[init]
    return f"`{init}`" + (" ‡" if test in NOT_CLEAN else "")


def _cell(row: dict | None) -> str:
    if row is None:
        return "not run"
    return (f"{_f(row['mean'])} ± {_f(row['sd'])} ({_draws(row['per_draw'])})" + ("" if row["complete"] else f" [{row['n']} draws only]")
            + (f" *{row['at_end_of_grid']}" if row["at_end_of_grid"] else "") + (f" ^c{row['ceilings']}" if row["ceilings"] else "") + (f" ^0{row['empty']}" if row["empty"] else ""))


def _diff(row: dict | None, dagger: bool = False) -> str:
    if row is None:
        return "not run"
    if not row["draws"]:
        return "no record yet"
    text = f"{_f(row['mean'], True)} ± {_f(row['sd'])} ({_draws(row['per_draw'], True)})"
    text += f" → **{row['reading']}**" + (f" ({row['why']})" if row["why"] else "")
    return text + (" †" if dagger else "") + (f" ^c{row['runs_with_a_ceiling']}" if row["runs_with_a_ceiling"] else "") + (f" ^0{row['runs_that_mark_nothing_on_a_picture']}" if row["runs_that_mark_nothing_on_a_picture"] else "")


def markdown(doc: dict, plan: dict) -> str:
    out = ["# The second few-label experiment (is 'no help at twenty labels' a slower fine-tuning?): tables", "",
           f"Written {doc['written_utc']} UTC by `code/fr_tables.py` from the records in `runs/` that carry the SHA-256 of this experiment's addendum "
           f"(`{doc['addendum_sha256']}`): {doc['jobs_with_a_record']} of {doc['jobs_planned']} jobs of the plan have a record"
           + (f"; {doc['versions_of_the_code_among_the_records']} VERSIONS OF THE CODE among them" if doc["versions_of_the_code_among_the_records"] > 1 else "")
           + f". Beside them: {doc['first_records_read']} records of the first test (`eval/few_dev/runs/`, addendum `{doc['first_addendum_sha256'][:12]}...`), read and not changed.", "",
           "This experiment was designed AFTER the first test's numbers were seen (addendum, section 1). Its records are never pooled with the first test's: a difference that is "
           "read by the rule is formed between two records of this experiment (RATE, LONG, SLOW, base) or between two records of the first test (column FIRST TEST). "
           "† marks a number formed between a record of this experiment and one of the first test (same draw, same seed, one thing changed): a description, with the reading the "
           "same criteria would give. Validation parts only; no test image was opened. A table per test and k; no number across tests.", "",
           "Variants: **RATE** = a pre-trained start continued at 0.002 (the rate of training from scratch) for the first test's steps; its run from scratch is the first test's own "
           "cell, made again here (`base`). **LONG** = the first test's rates (scratch 0.002, start 0.0003) for four times the steps, both kinds of run. "
           "**SLOW** = from scratch at 0.0003 for the first test's steps (what the rate does by itself). "
           "The reading of a cell is the first test's rule, unchanged: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, "
           "and the same holds with the wider threshold grid; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in five cells "
           "when there is no difference at all, so a single cell is weak. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs have a network with a ceiling; "
           "^0 n = n runs mark nothing on a validation picture.", ""]
    if doc["records_not_used"]:
        out += ["Records in `runs/` that are NOT used:", ""] + [f"- {x}" for x in doc["records_not_used"]] + [""]
    # the overview
    out += ["## Overview: start minus from scratch under the same variant (mean of three draws → reading)", "",
            "| test | k | start | FIRST TEST | RATE | LONG | share of the first test's deficit that is gone: RATE / LONG | the variants agree |", "|---|---|---|---|---|---|---|---|"]
    for block in doc["blocks"]:
        for st in block["statements"]:
            f = st["first"]
            cells = []
            for variant in ("rate", "long"):
                v = st["variants"].get(variant)
                cells.append("not run" if v is None else "no record yet" if v["mean"] is None else f"{_f(v['mean'], True)} → {v['reading']}")
            shares = " / ".join("-" if st["variants"].get(v) is None or st["variants"][v]["share_of_the_first_tests_deficit_that_is_gone"] is None
                                else f"{st['variants'][v]['share_of_the_first_tests_deficit_that_is_gone']:.0%}" for v in ("rate", "long"))
            agree = "-" if st["variants_agree"] is None else "yes" if st["variants_agree"] else "NO"
            out.append(f"| {TITLES[block['test']].split(':')[0]} | {block['k']} | {_name(st['init'], block['test'])} | "
                       + ("-" if f is None or f["mean"] is None else f"{_f(f['mean'], True)} → {f['reading']}") + f" | {cells[0]} | {cells[1]} | {shares} | {agree} |")
    out += ["", "The share is formed only where the first test's three differences to scratch are all negative: 1 minus (the variant's mean difference) / (the first test's). "
            "Above 100 % means the start is ahead of scratch under the variant; it is a description, and where the first test's difference was under the floor it is a share of very little.", ""]
    if doc["over_k"]:
        rows = [o for o in doc["over_k"] if o["variant"] != "first" and len(o["readings"]) >= 2]
        if rows:
            out += ["## Over k (carried = the same direction at both k that the variant has on the test)", "", "| test | variant | a minus b | readings by k | over k |", "|---|---|---|---|---|"]
            for o in rows:
                out.append(f"| {TITLES[o['test']].split(':')[0]} | {o['variant'].upper()} | {_name(o['a'], o['test'])} minus {_name(o['b'], o['test'])} | "
                           + ", ".join(f"k = {k}: {v}" for k, v in sorted(o["readings"].items())) + f" | {o['over_k']} |")
            out.append("")
    if doc["use_of_labels"]:
        out += ["## Better use of labels, or a saving of training time (rule 7 of the first addendum, applied to each variant)", ""]
        out += [f"- {TITLES[u['test']].split(':')[0]}, {u['variant'].upper()}, {_name(u['init'], u['test'])}: {u['reading']}" for u in doc["use_of_labels"]] + [""]
    for block in doc["blocks"]:
        test, k = block["test"], block["k"]
        score = SCORE_NAMES[block["primary"]]
        by = {(r["who"], r["init"]): r for r in block["scores"]}
        variants = [v for v in ("rate", "long", "slow") if v in block["variants"]]
        out += [f"## {TITLES.get(test, test)}, k = {k}", "",
                f"Scored on the {block['n_scored']} validation images ({block['scored_ids'][0]} to {block['scored_ids'][-1]}); {score}, mean over those images; three draws of the k "
                f"training images, the first test's (same images, same seed). Variants run here: {', '.join(v.upper() for v in variants) or 'none'}. Floor {block['floor']:.3f}."]
        if test in NOT_CLEAN:
            out += ["", NOT_CLEAN_TEXT]
        if block["flags"]:
            out += ["", "**Networks whose output has a ceiling, and runs that mark nothing on a validation picture** (scores stand as measured):", ""] + [f"- {x}" for x in block["flags"]]
        if block["reproduced"]:
            n_same = sum(bool(r["identical"]) for r in block["reproduced"])
            made = [r for r in block["reproduced"] if r["made"] and r["first_test_has_it"]]
            out += ["", f"**0. The first test's cells made again here (`base`)**: {len(made)} of {len(block['reproduced'])} made; {n_same} of {len(made)} identical to the first test's record "
                    "(threshold, score on the trained images, every score of every validation image on both grids, first and last loss, the output check).", ""]
            for r in block["reproduced"]:
                what = ("not made yet" if not r["made"] else "the first test has no such record" if not r["first_test_has_it"] else
                        f"IDENTICAL ({score} {r['score']:.6f})" if r["identical"] else
                        f"DIFFERENT: largest difference of a score {r['largest_difference_of_a_score']:.3g}; fields {r['fields_that_differ']}; here {r['score']:.6f}, first test {r['first_test_score']:.6f}")
                out.append(f"- {_name(r['init'], test)}, draw {r['draw']}: {what}")
        cols = ["first"] + variants
        head = {"first": "FIRST TEST (scratch 0.002; start 0.0003)", "rate": "RATE (start 0.002; scratch = base, made again here)", "long": "LONG (4 x steps)", "slow": "SLOW (scratch 0.0003)"}
        out += ["", f"**1. {score} on the validation part** (mean ± SD over the draws; in brackets draw 0 / 1 / 2)", "",
                "| start | " + " | ".join(head[c] for c in cols) + " |", "|---|" + "---|" * len(cols)]
        for init in block["inits"]:
            cells = []
            for c in cols:
                who = c
                if init == SCRATCH and c == "rate":
                    who = "base"
                if init != SCRATCH and c == "slow":
                    cells.append("-")
                    continue
                cells.append(_cell(by.get((who, init))))
            out.append(f"| {_name(init, test)} | " + " | ".join(cells) + " |")
        ts = {(r["variant"], r["a"]): r for r in block["to_scratch"]}
        cols2 = ["first"] + [v for v in ("rate", "long") if v in block["variants"]] + (["equal_low_rate"] if "slow" in block["variants"] else [])
        head2 = {"first": "FIRST TEST: start (0.0003) minus scratch (0.002)", "rate": "RATE: start (0.002) minus scratch (0.002)", "long": "LONG: start minus scratch, both 4 x steps",
                 "equal_low_rate": "† the first test's start (0.0003) minus SLOW scratch (0.0003): the same low rate"}
        out += ["", "**2. Start minus from scratch under the same variant, on the same draw** (mean ± SD (draw 0 / 1 / 2) → reading)", "",
                "| start | " + " | ".join(head2[c] for c in cols2) + " |", "|---|" + "---|" * len(cols2)]
        for init in block["inits"][1:]:
            out.append(f"| {_name(init, test)} | " + " | ".join(_diff(ts.get((c, init)), dagger=(c == "equal_low_rate")) for c in cols2) + " |")
        if block["effects"]:
            out += ["", "**3. What a variant does to a run, on the same draw** (variant minus the same run with the first test's constants)", "",
                    "| run | variant | minus | difference → reading |", "|---|---|---|---|"]
            for e in block["effects"]:
                out.append(f"| {_name(e['init'], test)} | {e['variant'].upper()} | {e['minus']} | {_diff(e, dagger=e['between_experiments'])} |")
        out += ["", "**4. Is the handicap gone?** The training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each against the run from scratch under the same "
                "variant on the same draw (same seed and same number of steps, hence the same windows). In the first test's records of ROSE-1 superficial a pre-trained run ended at a HIGHER loss "
                "and scored LOWER on its own training images in every draw.", "",
                "| start | variant | end loss (draws) | minus scratch (mean; draws) | higher in every draw | score on the trained images (draws) | minus scratch (mean; draws) | lower in every draw | trained minus validation |",
                "|---|---|---|---|---|---|---|---|---|"]
        for init in block["inits"]:
            for c in ["first"] + [v for v in ("base", "rate", "long", "slow") if v in block["variants"]]:
                row = by.get((c, init))
                if row is None:
                    continue
                d = ts.get((c, init)) if init != SCRATCH else None
                out.append(f"| {_name(init, test)} | {c.upper() if c != 'first' else 'FIRST TEST'} | {_draws(row['loss_last'])} | "
                           + ("" if d is None or not d["draws"] else f"{_f(d['loss_mean'], True)} ({_draws(d['loss_per_draw'], True)})") + " | "
                           + ("" if d is None or not d["draws"] else ("YES" if d["loss_higher_in_every_draw"] else "no")) + f" | {_draws(row['fit'])} | "
                           + ("" if d is None or not d["draws"] else f"{_f(d['fit_mean'], True)} ({_draws(d['fit_per_draw'], True)})") + " | "
                           + ("" if d is None or not d["draws"] else ("YES" if d["fit_lower_in_every_draw"] else "no")) + f" | {_f(row['gap_fit_minus_validation'], True)} |")
        if block["pairs"]:
            ps = {(r["variant"], r["a"], r["b"]): r for r in block["pairs"]}
            cols5 = ["first"] + [v for v in ("rate", "long") if any(r["variant"] == v for r in block["pairs"])]
            out += ["", "**5. One pre-trained start minus another, on the same draw, under each variant** (a minus b)", "",
                    "| a minus b | " + " | ".join({"first": "FIRST TEST", "rate": "RATE", "long": "LONG"}[c] for c in cols5) + " |", "|---|" + "---|" * len(cols5)]
            for a, b in dict.fromkeys((r["a"], r["b"]) for r in block["pairs"]):
                out.append(f"| {_name(a, test)} minus {_name(b, test)} | " + " | ".join(_diff(ps.get((c, a, b))) for c in cols5) + " |")
        out += ["", "**6. Beside the score**", "",
                "| start | variant | steps | rate | thresholds (harness grid; wider grid) | marked on validation (draws; labelled) | highest output per draw | same score, wider grid | training time, s |",
                "|---|---|---|---|---|---|---|---|---|"]
        for init in block["inits"]:
            for c in ["first"] + [v for v in ("base", "rate", "long", "slow") if v in block["variants"]]:
                row = by.get((c, init))
                if row is None:
                    continue
                out.append(f"| {_name(init, test)} | {c.upper() if c != 'first' else 'FIRST TEST'} | {row['steps']} | {row['lr']:g} | {' / '.join(str(t) for t in row['thresholds'])}; "
                           f"{' / '.join(str(t) for t in row['thresholds_wide'])} | {_draws(row['marked'])} ({_f(row['labelled'])}) | {' / '.join(f'{h:.4f}' for h in row['highest_outputs'])} | "
                           f"{_f(row['wide_mean'])} ± {_f(row['wide_sd'])} | {row['train_time_s']:.0f} |")
        curves = [(c, init, by[(c, init)]) for init in block["inits"] for c in ("base", "rate", "long", "slow") if (c, init) in by and by[(c, init)]["curve"]]
        if curves:
            out += ["", "**7. The loss over the run** (this experiment's records keep the loss of every step; mean over the draws of the mean loss in a twentieth of the steps; "
                    "the first test's records hold no curve). 'Fall over the last fifth' = the mean of the 17th and 18th twentieth minus the mean of the 19th and 20th: "
                    "by the schedule the rate there is 11 % to 1 % of its peak, so every run is nearly flat at its end whether or not it has converged.", "",
                    "| start | variant | 1st | 5th | 10th | 15th | 17th | 18th | 19th | 20th twentieth | fall over the last fifth | fall from the 10th to the 20th |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
            for c, init, row in curves:
                cv = row["curve"]
                out.append(f"| {_name(init, test)} | {c.upper()} | " + " | ".join(_f(cv[i]) for i in (0, 4, 9, 14, 16, 17, 18, 19)) + f" | {_f((cv[16] + cv[17]) / 2 - (cv[18] + cv[19]) / 2, True)} | {_f(cv[9] - cv[19], True)} |")
        if block["statements"] and any(st["variants"] for st in block["statements"]):
            out += ["", "**8. The statements of the addendum (section 5), computed**", ""]
            for st in block["statements"]:
                if not st["variants"]:
                    continue
                f = st["first"]
                line = f"- {_name(st['init'], test)}: first test " + ("-" if f is None or f["mean"] is None else f"{_f(f['mean'], True)} ({f['reading']})") + ". "
                for variant, v in st["variants"].items():
                    line += f"{variant.upper()}: " + ("no record yet. " if v["mean"] is None else f"{_f(v['mean'], True)} ± {_f(v['sd'])} ({v['reading']}): {v['statement']}"
                                                      + (f"; on its training images {_f(v['fit_mean'], True)} against scratch, end loss {_f(v['loss_mean'], True)}" if v["fit_mean"] is not None else "")
                                                      + ("" if v["share_of_the_first_tests_deficit_that_is_gone"] is None else f"; {v['share_of_the_first_tests_deficit_that_is_gone']:.0%} of the first test's deficit is gone") + ". ")
                if st["variants_agree"] is not None:
                    line += "The two variants agree." if st["variants_agree"] else "THE TWO VARIANTS DO NOT AGREE: the answer depends on how the handicap is taken out."
                elif len(st["variants"]) == 1:
                    line += "(One variant: this statement rests on one way of taking the handicap out.)"
                out.append(line)
        h = block.get("handicap")
        if h is not None:
            out += ["", f"**9. Was the handicap real here?** (addendum 5.4) {h['verdict']}."
                    + ("" if h["a"] is None else f" (a) SLOW minus base, from scratch: {_f(h['slow_mean'], True)}, reads {h['slow']}. (b) under RATE {h['starts_mended']} of {h['n_starts']} starts are mended: "
                       + "; ".join(f"{_name(x['init'], test)}: " + ("not lower on its training images in every draw" if x["not_lower_on_its_training_images_in_every_draw"] else "still lower on its training images in every draw")
                                   + (", difference to scratch moved up in every draw (" + _draws(x["moved_per_draw"], True) + ") †" if x["difference_to_scratch_moved_up_in_every_draw"] else
                                      ", difference to scratch NOT up in every draw (" + _draws(x["moved_per_draw"], True) + ") †") for x in h["starts"]) + ".")]
        out.append("")
    return "\n".join(out)


def write(doc: dict | None = None) -> dict:
    plan, _ = fd_plan.load()
    doc = build() if doc is None else doc
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    fd_paths.RESULTS_MD.write_text(markdown(doc, plan) + "\n")
    return doc


if __name__ == "__main__":
    try:
        d = write()
    except (FileNotFoundError, ValueError) as exc:
        print(f"NO TABLES: {exc}")
        sys.exit(2)
    print(f"{fd_machine.utc()} wrote {fd_paths.RESULTS_MD} and {fd_paths.RESULTS_JSON}: {d['jobs_with_a_record']} of {d['jobs_planned']} jobs have a record; "
          f"{len(d['records_not_used'])} records not used; {d['first_records_read']} records of the first test read beside them")
