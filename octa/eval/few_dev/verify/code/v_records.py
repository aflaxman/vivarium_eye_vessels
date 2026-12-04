"""Independent check, part 1: the 196 records of eval/few_dev/runs. No PyTorch; nothing of few_dev/code is imported.

A. Leaks that a record can show: a test identifier anywhere; a validation image among the k trained on; scored images
   that are not exactly the validation part; draws that are not the protocol's or differ between the starts of a draw;
   the addendum's hash; the hash of every start's weight file (record, addendum, file on disk now); the numbers of a
   training (steps, rate, seed, window, batch, threads); a threshold that is not from the grid; the consistency of the
   two threshold readings with a choice made on the k images.
B. The tables again: every mean, spread and paired difference from the per-image rows of the records, the reading of
   every cell by the addendum's rule (written here a second time from its text), carried / at one k only, and labels
   or training time. Compared, number by number, with the colleagues' results.json (read as data).
C. What a reading stands on: leave one draw out; on how many validation images a start is ahead.

Writes verify/out/records_audit.json and verify/out/tables_mine.json; prints what it finds.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402

GRID = [round(0.05 * i, 2) for i in range(1, 20)]
EXTRA = [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998]
WIDE = sorted(set(GRID) | set(EXTRA))
TIE = 0.002
LR = {"scratch": 0.002, "other": 0.0003}


def mean(v: list[float]) -> float:
    return sum(v) / len(v)


def sd(v: list[float]) -> float:
    return statistics.stdev(v) if len(v) > 1 else 0.0


def main() -> None:
    out: dict = {"written_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())}
    problems: list[str] = []
    plan = c.plan_block()
    sha_now = c.sha256(c.ADDENDUM)
    recs = c.load_records()
    out["records_found"] = len(recs)

    # ---- the splits, four statements
    written = json.loads((c.EVAL / "splits.json").read_text())
    split_ok = all(written["splits"][t][p] == c.FILE_NUMBERS[t][p] for t in c.TESTS for p in ("train", "val", "test"))
    out["splits_json_equals_protocol_section_2"] = split_ok
    if not split_ok:
        problems.append("eval/splits.json does not hold the splits of protocol section 2")
    # ---- the draws: mine, splits.json, addendum
    draws_ok = {"mine_vs_splits_json": True, "mine_vs_addendum": True}
    for t in c.TESTS:
        for k in c.KS:
            for d in c.DRAWS:
                mine = c.my_draw(t, k, d)
                if written["few_label_draws"][t][str(k)][d] != mine:
                    draws_ok["mine_vs_splits_json"] = False
                    problems.append(f"draw {t} k{k} d{d}: splits.json differs from the protocol's draw")
                if plan["draw_ids"][t][str(k)][d] != mine:
                    draws_ok["mine_vs_addendum"] = False
                    problems.append(f"draw {t} k{k} d{d}: the addendum differs from the protocol's draw")
                if set(mine) & set(c.FILE_NUMBERS[t]["val"]) or not set(mine) <= set(c.FILE_NUMBERS[t]["train"]):
                    problems.append(f"draw {t} k{k} d{d}: holds an image that is not of the training part")
    out["draws"] = draws_ok
    # ---- plan against the task's sets
    out["plan_inits_equal_the_task"] = plan["inits"] == c.INITS
    out["plan_ks"] = plan["ks"]
    out["addendum_sha256_now"] = sha_now

    # ---- every record
    expected = [c.zero_name(t, i) for t in c.TESTS for i in c.INITS[t] if i != "scratch"]
    expected += [c.record_name(t, k, d, i) for t in c.TESTS for k in c.KS for d in c.DRAWS for i in c.INITS[t]]
    out["expected_records"] = len(expected)
    out["missing"] = sorted(set(expected) - set(recs))
    out["unexpected"] = sorted(set(recs) - set(expected))
    weights_now: dict[str, str] = {}
    counts = {"addendum_hash_ok": 0, "scored_exactly_val": 0, "trained_in_train_part": 0, "draw_is_protocols": 0, "numbers_ok": 0, "weights_hash_ok": 0,
              "threshold_in_grid": 0, "summary_is_mean_of_rows": 0, "wide_threshold_in_wide_grid": 0, "fine_tuned_weights_kept_false": 0}
    code_versions = set()
    test_id_hits: list[str] = []
    val_trained: list[str] = []
    select_consistency = {"records": 0, "wide_select_not_below_harness_minus_tie": 0, "violations": []}
    wide_lower_on_val = []  # records whose wider-grid score on the validation part is lower than the harness-grid one by more than the tie
    wide_differs = 0
    written_times = []
    for name in expected:
        if name not in recs:
            continue
        r = recs[name]
        t = r["test_set"]
        zero = r["stage"] == "zero_shot_dev"
        prim = c.PRIMARY[t]
        written_times.append(r["written_utc"])
        code_versions.add(json.dumps(r["code_sha256"], sort_keys=True))
        if r.get("addendum_sha256") == sha_now:
            counts["addendum_hash_ok"] += 1
        else:
            problems.append(f"{name}: addendum hash {r.get('addendum_sha256')}")
        # scored images
        val = c.sids(t, "val")
        rows = [x["sid"] for x in r["per_image"]]
        if rows == val and r["scored_ids"] == val and r["n_test"] == len(val):
            counts["scored_exactly_val"] += 1
        else:
            problems.append(f"{name}: scored images {rows}")
        # any test identifier anywhere in the record's identifiers
        ids_everywhere = list(rows) + list(r.get("scored_ids", [])) + list(r.get("trained_on", [])) + [x["sid"] for x in r["output_check"]["per_image"]]
        if r.get("wider_grid"):
            ids_everywhere += [x["sid"] for x in r["wider_grid"]["per_image"]]
        test_sids = set(c.sids(t, "test"))
        for s in ids_everywhere:
            if s in test_sids:
                test_id_hits.append(f"{name}: {s}")
        if t.startswith("rose1"):  # train_ids are bare numbers there; a test number is only a test image under the name test_NN
            pass
        else:
            for s in r.get("train_ids", []):
                if s in test_sids:
                    test_id_hits.append(f"{name}: train_ids {s}")
        if r.get("fine_tuned_weights_kept") is False:
            counts["fine_tuned_weights_kept_false"] += 1
        # the summary is the mean of the rows
        m = mean([x[prim] for x in r["per_image"]])
        if abs(m - r["summary"][prim]["mean"]) < 1e-12 and r["primary"] == prim:
            counts["summary_is_mean_of_rows"] += 1
        else:
            problems.append(f"{name}: summary {r['summary'][prim]['mean']} is not the mean of its rows {m}")
        init = r["init"]
        if init != "scratch":
            f = Path(r["init_weights"]["file"])
            if str(f) not in weights_now:
                weights_now[str(f)] = c.sha256(f) if f.exists() else "MISSING"
            same = r["init_weights"]["sha256"] == plan["weights_sha256"][t][init] == weights_now[str(f)]
            where = f.parent == c.EVAL / "weights" and f.name == f"{init}__{t}__unet__s0.pt" and r["init_weights"]["pretraining_seed"] == 0
            if same and where:
                counts["weights_hash_ok"] += 1
            else:
                problems.append(f"{name}: start file {f.name}: record {r['init_weights']['sha256'][:12]}, addendum {plan['weights_sha256'][t][init][:12]}, on disk now {weights_now[str(f)][:12]}")
        else:
            if r["init_weights"] is None:
                counts["weights_hash_ok"] += 1
            else:
                problems.append(f"{name}: a from-scratch record names a weight file")
        if zero:
            if r["threshold"] == plan["zero_shot_threshold"][t][init] and r["trained_on"] == [] and r["n_train"] == 0 and r["steps"] == 0:
                counts["numbers_ok"] += 1
                counts["threshold_in_grid"] += 1
            else:
                problems.append(f"{name}: zero-shot record with a training or another threshold")
            continue
        k, d = r["k"], r["draw"]
        tr = r["trained_on"]
        bare = [s.split("_")[-1] for s in tr]
        train_part, val_part = set(c.sids(t, "train")), set(c.sids(t, "val"))
        if set(tr) & val_part:
            val_trained.append(f"{name}: {sorted(set(tr) & val_part)}")
        if set(tr) <= train_part and len(set(tr)) == len(tr) == k == r["n_train"] == r["n_select"] and not set(tr) & set(rows):
            counts["trained_in_train_part"] += 1
        else:
            problems.append(f"{name}: trained on {tr}")
        if bare == c.my_draw(t, k, d) == r["train_ids"]:
            counts["draw_is_protocols"] += 1
        else:
            problems.append(f"{name}: its images are not the protocol's draw: {bare}")
        ok = (r["steps"] == c.STEPS[k] and r["lr"] == (LR["scratch"] if init == "scratch" else LR["other"]) and r["seed"] == 100 + d and r["crop"] == 64
              and r["batch"] == 4 and r["threads"] == 1 and r["net"] == "unet" and r["parameters"] == 118305 and r["select_on"] == "the k training images")
        if ok:
            counts["numbers_ok"] += 1
        else:
            problems.append(f"{name}: steps {r['steps']} lr {r['lr']} seed {r['seed']} crop {r['crop']} batch {r['batch']} threads {r['threads']}")
        if r["threshold"] in GRID:
            counts["threshold_in_grid"] += 1
        else:
            problems.append(f"{name}: threshold {r['threshold']} is not of the harness's grid")
        w = r["wider_grid"]
        if w["threshold"] in WIDE and sorted(w["thresholds_added"]) == EXTRA:
            counts["wide_threshold_in_wide_grid"] += 1
        else:
            problems.append(f"{name}: wider-grid threshold {w['threshold']}")
        # A choice on the k images implies: the wider grid's score ON THE k IMAGES is not below the harness grid's by more than the tie.
        select_consistency["records"] += 1
        if w["select_score"] >= r["select_score"] - TIE - 1e-12:
            select_consistency["wide_select_not_below_harness_minus_tie"] += 1
        else:
            select_consistency["violations"].append(name)
        # A choice on the VALIDATION images would imply the same for the validation score; where that fails the choice was not made there.
        wv = mean([x[prim] for x in w["per_image"]])
        if w["threshold"] != r["threshold"]:
            wide_differs += 1
        if wv < m - TIE - 1e-12:
            wide_lower_on_val.append({"record": name, "harness_grid": [r["threshold"], m], "wider_grid": [w["threshold"], wv]})
    out["counts"] = counts
    out["versions_of_the_code_among_the_records"] = len(code_versions)
    out["test_identifiers_found"] = test_id_hits
    out["validation_images_trained_on"] = val_trained
    out["threshold_choice"] = {
        **select_consistency,
        "records_whose_wider_grid_took_another_threshold": wide_differs,
        "of_them_lower_on_the_validation_part_by_more_than_the_tie": len(wide_lower_on_val),
        "examples": wide_lower_on_val[:6],
        "meaning": "a threshold taken on the validation images could not lose more than the tie (0.002) on them when the grid is widened; "
                   "these records do, so their thresholds were not taken there; and no record loses more than the tie on its k images",
    }
    out["first_and_last_record_written_utc"] = [min(written_times), max(written_times)]

    # ---- same draw for every start of a (test, k, draw)
    same = 0
    for t in c.TESTS:
        for k in c.KS:
            for d in c.DRAWS:
                sets = {json.dumps(recs[c.record_name(t, k, d, i)]["trained_on"]) for i in c.INITS[t]}
                seeds = {recs[c.record_name(t, k, d, i)]["seed"] for i in c.INITS[t]}
                steps = {recs[c.record_name(t, k, d, i)]["steps"] for i in c.INITS[t]}
                if len(sets) == 1 and len(seeds) == 1 and len(steps) == 1:
                    same += 1
                else:
                    problems.append(f"{t} k{k} d{d}: the starts do not share images, seed and steps")
    out["cells_whose_five_starts_share_images_seed_and_steps"] = f"{same} of {len(c.TESTS) * len(c.KS) * len(c.DRAWS)}"

    # ---- text search of everything the experiment wrote for a test identifier or a test path
    hits = []
    pat_rose = re.compile(r"test_\d\d\b")
    pat_path = re.compile(r"/test/|ROSE-1/[A-Z_]+/test|_test_part_do_not_open")
    pat_octa = re.compile(r"\b104(5[1-9]|[6-9]\d)\b|\b10500\b")
    n_files = 0
    for folder in (c.RUNS, c.FEW / "logs" / "jobs"):
        for p in sorted(folder.iterdir()):
            if not p.is_file():
                continue
            n_files += 1
            text = p.read_text(errors="replace")
            for pat, what in ((pat_rose, "ROSE-1 test identifier"), (pat_path, "test path"), (pat_octa, "OCTA-500 test number")):
                for mo in pat.finditer(text):
                    ctx = text[max(0, mo.start() - 40): mo.end() + 20].replace("\n", " ")
                    if what == "OCTA-500 test number" and re.search(r"\d\.\d*$", text[max(0, mo.start() - 3): mo.start()]):
                        continue  # digits inside a decimal number
                    hits.append(f"{p.name}: {what}: ...{ctx}...")
    for p in (c.FEW / "logs" / "queue.log", c.FEW / "logs" / "queue_jobs.jsonl", c.FEW / "logs" / "tables.log"):
        text = p.read_text(errors="replace")
        n_files += 1
        for pat, what in ((pat_rose, "ROSE-1 test identifier"), (pat_path, "test path")):
            for mo in pat.finditer(text):
                hits.append(f"{p.name}: {what}: ...{text[max(0, mo.start() - 40): mo.end() + 20]}...")
    out["text_search"] = {"files": n_files, "hits": hits[:40], "n_hits": len(hits)}

    # ---- B. the tables again
    def score(name: str, wide: bool = False) -> float:
        r = recs[name]
        rows = r["wider_grid"]["per_image"] if wide else r["per_image"]
        return mean([x[c.PRIMARY[r["test_set"]]] for x in rows])

    def floor_of(t: str, a: str, b: str) -> float | None:
        for key in (f"{t}|{a}|{b}", f"{t}|{b}|{a}"):
            if key in plan["pair_floors"]:
                return plan["pair_floors"][key]
        return plan["floors"][t]

    def rule2(dv: list[float], floor: float) -> tuple[str, str]:
        m, s = mean(dv), sd(dv)
        if not (all(x > 0 for x in dv) or all(x < 0 for x in dv)):
            return "nothing", "the draws do not agree in sign"
        if not abs(m) > s:
            return "nothing", "the mean is not above the spread over the draws"
        if abs(m) < floor:
            return "nothing", "the mean is under the floor"
        return ("up" if m > 0 else "down"), ""

    def cell(t: str, a: str, b: str, k: int) -> dict:
        dv = [score(c.record_name(t, k, d, a)) - score(c.record_name(t, k, d, b)) for d in c.DRAWS]
        dw = [score(c.record_name(t, k, d, a), True) - score(c.record_name(t, k, d, b), True) for d in c.DRAWS]
        floor = floor_of(t, a, b)
        res = {"a": a, "b": b, "k": k, "per_draw": dv, "mean": mean(dv), "sd": sd(dv), "per_draw_wide": dw, "wide_mean": mean(dw), "wide_sd": sd(dw), "floor": floor}
        if floor is None:
            res.update(reading="not read", why="the addendum takes this pair out of the reading")
            return res
        r1, why1 = rule2(dv, floor)
        r2, _ = rule2(dw, floor)
        if r1 != "nothing" and r2 != r1:
            res.update(reading="nothing", why="it does not hold with the wider grid", harness_grid_alone=r1)
        else:
            res.update(reading=r1, why=why1)
        # what the cell stands on
        loo = [mean([x for j, x in enumerate(dv) if j != i]) for i in range(3)]
        res["leave_one_draw_out_means"] = loo
        res["smallest_abs_draw"] = min(dv, key=abs)
        return res

    def over_k(readings: list[str]) -> str:
        if "not read" in readings:
            return "not read"
        up, down = readings.count("up"), readings.count("down")
        if up >= 2 and down == 0:
            return "carried, up"
        if down >= 2 and up == 0:
            return "carried, down"
        if up and down:
            return "both directions"
        if up + down == 1:
            return "at one k only"
        return "nothing"

    theirs = json.loads((c.FEW / "results.json").read_text())
    tables: dict = {}
    compare = {"scores": 0, "scores_agree": 0, "zero": 0, "zero_agree": 0, "cells": 0, "cells_numbers_agree": 0, "cells_reading_agree": 0, "over_k": 0, "over_k_agree": 0,
               "use_of_labels": 0, "use_of_labels_agree": 0, "disagreements": []}
    TOL = 1e-9
    for t in c.TESTS:
        T = theirs["tests"][t]
        tab: dict = {"zero_shot": {}, "scores": [], "to_scratch": [], "pairs": [], "over_k": {}, "use_of_labels": {}}
        for i in c.INITS[t][1:]:
            z = score(c.zero_name(t, i))
            tab["zero_shot"][i] = {"score": z, "threshold": recs[c.zero_name(t, i)]["threshold"]}
            compare["zero"] += 1
            if abs(T["zero_shot"][i]["score"] - z) < TOL and T["zero_shot"][i]["threshold"] == recs[c.zero_name(t, i)]["threshold"]:
                compare["zero_agree"] += 1
            else:
                compare["disagreements"].append(f"zero {t} {i}")
        theirs_scores = {(x["init"], x["k"]): x for x in T["scores"]}
        for i in c.INITS[t]:
            for k in c.KS:
                per = [score(c.record_name(t, k, d, i)) for d in c.DRAWS]
                perw = [score(c.record_name(t, k, d, i), True) for d in c.DRAWS]
                row = {"init": i, "k": k, "per_draw": per, "mean": mean(per), "sd": sd(per), "per_draw_wide": perw, "wide_mean": mean(perw), "wide_sd": sd(perw),
                       "thresholds": [recs[c.record_name(t, k, d, i)]["threshold"] for d in c.DRAWS],
                       "thresholds_wide": [recs[c.record_name(t, k, d, i)]["wider_grid"]["threshold"] for d in c.DRAWS],
                       "highest_outputs": [recs[c.record_name(t, k, d, i)]["output_check"]["highest_output"] for d in c.DRAWS],
                       "ceiling": [recs[c.record_name(t, k, d, i)]["output_check"]["ceiling"] for d in c.DRAWS],
                       "pred_fraction": [recs[c.record_name(t, k, d, i)]["summary"]["pred_fraction"]["mean"] for d in c.DRAWS]}
                tab["scores"].append(row)
                x = theirs_scores[(i, k)]
                compare["scores"] += 1
                if (max(abs(p - q) for p, q in zip(per, x["per_draw"])) < TOL and abs(row["mean"] - x["mean"]) < TOL and abs(row["sd"] - x["sd"]) < TOL
                        and max(abs(p - q) for p, q in zip(perw, x["per_draw_wide"])) < TOL and abs(row["wide_mean"] - x["wide_mean"]) < TOL and abs(row["wide_sd"] - x["wide_sd"]) < TOL
                        and row["thresholds"] == x["thresholds"] and row["thresholds_wide"] == x["thresholds_wide"]):
                    compare["scores_agree"] += 1
                else:
                    compare["disagreements"].append(f"score {t} {i} k{k}")
        pre = c.INITS[t][1:]
        pair_list = [(a, "scratch") for a in pre] + [(pre[j], pre[i]) for i in range(len(pre)) for j in range(i + 1, len(pre))]
        theirs_cells = {(x["a"], x["b"], x["k"]): x for x in T["to_scratch"] + T["pairs"]}
        theirs_over = {(x["a"], x["b"]): x for x in T["to_scratch_carried"] + T["pairs_carried"]}
        for a, b in pair_list:
            cs = [cell(t, a, b, k) for k in c.KS]
            (tab["to_scratch"] if b == "scratch" else tab["pairs"]).extend(cs)
            for cc in cs:
                x = theirs_cells[(a, b, cc["k"])]
                compare["cells"] += 1
                num = (max(abs(p - q) for p, q in zip(cc["per_draw"], x["per_draw"])) < TOL and abs(cc["mean"] - x["mean"]) < TOL and abs(cc["sd"] - x["sd"]) < TOL
                       and max(abs(p - q) for p, q in zip(cc["per_draw_wide"], x["per_draw_wide"])) < TOL and abs(cc["wide_mean"] - x["wide_mean"]) < TOL
                       and abs(cc["wide_sd"] - x["wide_sd"]) < TOL and cc["floor"] == x["floor"])
                compare["cells_numbers_agree"] += int(num)
                compare["cells_reading_agree"] += int(cc["reading"] == x["reading"])
                if not num or cc["reading"] != x["reading"]:
                    compare["disagreements"].append(f"cell {t} {a} minus {b} k{cc['k']}: mine {cc['reading']} {cc['mean']:.6f}, theirs {x['reading']} {x['mean']:.6f}")
            ok_ = over_k([cc["reading"] for cc in cs])
            tab["over_k"][f"{a}|{b}"] = ok_
            compare["over_k"] += 1
            theirs_ok = theirs_over[(a, b)]["over_k"]
            if ok_ == theirs_ok:
                compare["over_k_agree"] += 1
            else:
                compare["disagreements"].append(f"over k {t} {a} minus {b}: mine {ok_}, theirs {theirs_ok}")
            if b == "scratch":
                wa = plan["well_above"][t]
                if wa is None:
                    u = "not read on this test"
                else:
                    by_k = {cc["k"]: cc for cc in cs}
                    if by_k[20]["reading"] == "up" or any(cc["reading"] == "up" and cc["mean"] > wa for cc in cs):
                        u = "speaks for better use of labels"
                    else:
                        u = "no more than a saving of training time can be read"
                tab["use_of_labels"][a] = u
                theirs_u = {x["init"]: x["reading"] for x in T["use_of_labels"]}[a]
                compare["use_of_labels"] += 1
                if theirs_u.startswith(u):
                    compare["use_of_labels_agree"] += 1
                else:
                    compare["disagreements"].append(f"use of labels {t} {a}: mine {u}; theirs {theirs_u}")
        tables[t] = tab
    out["comparison_with_results_json"] = compare
    # the 15 rows per test of the orchestrator's summary (rounded to 4 digits there) against mine
    summ = {"rows": 0, "agree": 0, "worst": 0.0}
    for T in theirs["summary_tables"]:
        t = T["test"]
        mine_rows = {(x["init"], x["k"]): x for x in tables[t]["scores"]}
        sc = {x["k"]: x for x in tables[t]["scores"] if x["init"] == "scratch"}
        for row in T["rows"]:
            x = mine_rows[(row["init"], row["k"])]
            dv = [p - q for p, q in zip(x["per_draw"], sc[row["k"]]["per_draw"])]
            diffs = [abs(row["mean"] - x["mean"]), abs(row["sd_between_draws"] - x["sd"]), abs(row["minus_scratch_mean"] - mean(dv))]
            diffs += [abs(p - q) for p, q in zip(row["minus_scratch_per_draw"], dv)]
            summ["rows"] += 1
            summ["worst"] = max(summ["worst"], max(diffs))
            summ["agree"] += int(max(diffs) < 5.1e-5)  # that table is rounded to four digits
    out["summary_tables_of_results_json"] = summ

    # ---- C. per validation image: on how many is a ahead of b (all draws pooled, and per draw)
    def ahead(t: str, a: str, b: str, k: int) -> dict:
        prim = c.PRIMARY[t]
        per_draw = []
        for d in c.DRAWS:
            ra = {x["sid"]: x[prim] for x in recs[c.record_name(t, k, d, a)]["per_image"]}
            rb = {x["sid"]: x[prim] for x in recs[c.record_name(t, k, d, b)]["per_image"]}
            diffs = [ra[s] - rb[s] for s in ra]
            per_draw.append({"a_ahead": sum(x > 0 for x in diffs), "of": len(diffs), "largest": max(diffs), "smallest": min(diffs)})
        return {"per_draw": per_draw}

    for t in c.TESTS:
        for cc in tables[t]["to_scratch"] + tables[t]["pairs"]:
            cc["validation_images_on_which_a_is_ahead"] = [f"{x['a_ahead']}/{x['of']}" for x in ahead(t, cc["a"], cc["b"], cc["k"])["per_draw"]]
    (c.OUT / "tables_mine.json").write_text(json.dumps(tables, indent=1))
    out["problems"] = problems
    (c.OUT / "records_audit.json").write_text(json.dumps(out, indent=1))

    # ---- print
    print(json.dumps({k: v for k, v in out.items() if k not in ("comparison_with_results_json",)}, indent=1)[:6000])
    print("COMPARISON with results.json:", json.dumps(compare, indent=1)[:3000])
    for t in c.TESTS:
        print(f"\n== {t} ({c.PRIMARY[t]})  zero-shot:", {i: round(v['score'], 4) for i, v in tables[t]['zero_shot'].items()})
        for row in tables[t]["scores"]:
            print(f"  {row['init']:22s} k{row['k']:<2d} {row['mean']:.4f} +- {row['sd']:.4f}  ({' / '.join(f'{x:.4f}' for x in row['per_draw'])})  thr {row['thresholds']} wide {row['thresholds_wide']}"
                  f"  wide mean {row['wide_mean']:.4f}  top {[round(x, 3) for x in row['highest_outputs']]}")
        for cc in tables[t]["to_scratch"] + tables[t]["pairs"]:
            print(f"  {cc['a']:>20s} - {cc['b']:<20s} k{cc['k']:<2d} {cc['mean']:+.4f} +- {cc['sd']:.4f} ({' / '.join(f'{x:+.4f}' for x in cc['per_draw'])}) wide {cc['wide_mean']:+.4f} +- {cc['wide_sd']:.4f} "
                  f"floor {cc['floor']} -> {cc['reading']} {('[' + cc['why'] + ']') if cc['why'] else ''}  LOO {[round(x, 4) for x in cc.get('leave_one_draw_out_means', [])]} ahead {cc['validation_images_on_which_a_is_ahead']}")
        print("  over k:", tables[t]["over_k"])
        print("  use of labels:", tables[t]["use_of_labels"])


if __name__ == "__main__":
    main()
