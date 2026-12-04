"""The 83 records of the second few-label experiment: audited, tabled and read again by the checker's own code.

No PyTorch, no picture. Reads the builder's records (few_rate/build/runs), the first test's records (few_dev/runs),
both addenda (as text and for their plan blocks), the code files for their SHA-256, and at the end the builder's
results.json to hold my numbers against. Nothing of the builder's code or of the first test's code is imported
(the rule of a cell is written out again below from section 4 of the first addendum).

Writes out/records_audit.json and out/tables_mine.json.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as vc  # noqa: E402

OUT = vc.VERIFY / "out"
RUNS = vc.BUILD / "runs"
FIRST_RUNS = vc.FIRST / "runs"
FLOOR = 0.010
DRAWS = (0, 1, 2)
TESTS = ("rose1_svc", "giarratano")
STARTS = {"rose1_svc": ["nullcurves", "kreitner", "g1s_units_svc", "r2_units_all_svc"], "giarratano": ["nullcurves", "kreitner", "g1_units_svc", "g1_sprouts_svc"]}
ADDENDUM_TIME = "2026-12-04 04:50:02"


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def mean(v):  # noqa: ANN001, ANN201
    return sum(v) / len(v)


def sd(v):  # noqa: ANN001, ANN201
    return statistics.stdev(v)


def reading_one_grid(d: list[float], floor: float) -> tuple[str, str]:
    """Rule 2 and 3 of the first addendum's section 4 on one grid."""
    m, s = mean(d), sd(d)
    if not (all(x > 0 for x in d) or all(x < 0 for x in d)):
        return "nothing", "the draws do not agree in sign"
    if not abs(m) > s:
        return "nothing", "the mean is not above the spread"
    if abs(m) < floor:
        return "nothing", "the mean is under the floor"
    return ("up" if m > 0 else "down"), ""


def reading(d: list[float], d_wide: list[float], floor: float = FLOOR) -> tuple[str, str]:
    """Rule 4: a cell keeps its reading only if the wider grid gives the same."""
    r, why = reading_one_grid(d, floor)
    rw, _ = reading_one_grid(d_wide, floor)
    if r != "nothing" and rw != r:
        return "nothing", "it does not hold with the wider grid"
    return r, why


def load_all() -> tuple[dict, dict, list]:
    second, first, problems = {}, {}, []
    for p in sorted(RUNS.glob("*.json")):
        r = json.loads(p.read_text())
        key = (r["variant"], r["test_set"], r["k"], r["draw"], r["init"])
        if key in second:
            problems.append(f"two records of one cell: {key}")
        if p.stem != f"fewrate__{r['variant']}__{r['test_set']}__unet__k{r['k']}__d{r['draw']}__{r['init']}":
            problems.append(f"the name of {p.name} is not that of its cell")
        second[key] = r
    for p in sorted(FIRST_RUNS.glob("*.json")):
        r = json.loads(p.read_text())
        if r.get("steps", 0) > 0:
            first[(r["test_set"], r["k"], r["draw"], r["init"])] = r
    return second, first, problems


def val(r: dict, wide: bool = False) -> float:
    rows = r["wider_grid"]["per_image"] if wide else r["per_image"]
    return mean([row[r["primary"]] for row in rows])


def cell(recs: list[dict]) -> dict:
    v = [val(r) for r in recs]
    w = [val(r, True) for r in recs]
    return {"per_draw": v, "mean": mean(v), "sd": sd(v), "per_draw_wide": w, "wide_mean": mean(w), "wide_sd": sd(w),
            "fit": [r["select_score"] for r in recs], "loss_last": [r["loss_last"] for r in recs], "thresholds": [r["threshold"] for r in recs],
            "thresholds_wide": [r["wider_grid"]["threshold"] for r in recs], "marked": [mean([row["pred_fraction"] for row in r["per_image"]]) for r in recs],
            "labelled": mean([row["label_fraction"] for row in recs[0]["per_image"]]), "steps": recs[0]["steps"], "lr": recs[0]["lr"],
            "at_end_of_grid": sum(r["threshold"] in (0.05, 0.95) for r in recs), "ceilings": sum(bool(r["output_check"]["ceiling"]) for r in recs),
            "empty": sum(r["output_check"]["pictures_with_nothing_marked"] > 0 for r in recs)}


def difference(a: list[dict], b: list[dict]) -> dict:
    for ra, rb in zip(a, b):
        assert ra["trained_on"] == rb["trained_on"] and ra["seed"] == rb["seed"] and ra["scored_ids"] == rb["scored_ids"], "a paired difference must be on the same draw"
    d = [val(x) - val(y) for x, y in zip(a, b)]
    w = [val(x, True) - val(y, True) for x, y in zip(a, b)]
    r, why = reading(d, w)
    fit = [x["select_score"] - y["select_score"] for x, y in zip(a, b)]
    loss = [x["loss_last"] - y["loss_last"] for x, y in zip(a, b)]
    return {"per_draw": d, "mean": mean(d), "sd": sd(d), "per_draw_wide": w, "wide_mean": mean(w), "wide_sd": sd(w), "reading": r, "why": why,
            "fit_per_draw": fit, "fit_mean": mean(fit), "loss_per_draw": loss, "loss_mean": mean(loss),
            "fit_lower_in_every_draw": all(x < 0 for x in fit), "loss_higher_in_every_draw": all(x > 0 for x in loss), "loss_lower_in_every_draw": all(x < 0 for x in loss),
            "same_steps": all(x["steps"] == y["steps"] for x, y in zip(a, b))}


def main() -> int:
    second, first, problems = load_all()
    plan = vc.plan_block(vc.BUILD / "addendum.md")
    first_plan = vc.plan_block(vc.FIRST / "addendum.md")
    addendum_sha = sha(vc.BUILD / "addendum.md")
    audit: dict = {"records": len(second), "first_test_training_records": len(first), "problems": problems, "checks": {}}

    def check(name: str, bad: list) -> None:
        audit["checks"][name] = {"holds_in": len(second) - len(bad), "of": len(second), "not": bad[:10]}

    # the cells of the plan, written out again from the addendum's section 4
    expected = set()
    for variant, test, k, draw, init in plan["planted"]:
        expected.add((variant, test, k, draw, init))
    for block in plan["blocks"]:
        for draw in plan["draws"]:
            for variant, init in block["cells"]:
                expected.add((variant, block["test"], block["k"], draw, init))
    mine = set()
    for test in TESTS:
        for d in DRAWS:
            for k in (1, 20):
                mine.add(("base", test, k, d, "scratch"))
                for s in STARTS[test]:
                    mine.add(("rate", test, k, d, s))
            mine.add(("slow", test, 20, d, "scratch"))
        if test == "rose1_svc":
            for d in DRAWS:
                for s in ["scratch"] + STARTS[test]:
                    mine.add(("long", test, 20, d, s))
    mine |= {("base", "rose1_svc", 20, 0, "g1s_units_svc"), ("base", "giarratano", 1, 0, "kreitner")}
    audit["cells"] = {"in_the_plan_block": len(expected), "typed_by_the_checker_from_section_4": len(mine), "the_two_agree": expected == mine,
                      "records_that_are_no_cell": sorted(map(str, set(second) - expected)), "cells_without_a_record": sorted(map(str, expected - set(second))),
                      "by_variant": {v: sum(1 for c in second if c[0] == v) for v in ("base", "rate", "long", "slow")}}

    own_files = ("fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py")
    harness_files = ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py")
    own_now = {f: sha(vc.BUILD / "code" / f) for f in own_files}
    harness_now = {f: sha(vc.EVAL / "code" / f) for f in harness_files}
    first_harness = {json.dumps(r["code_sha256"]["harness"], sort_keys=True) for r in first.values()}
    audit["code"] = {"versions_of_the_experiments_code_among_the_records": len({json.dumps(r["code_sha256"]["few_rate"], sort_keys=True) for r in second.values()}),
                     "versions_of_the_harness_among_the_records": len({json.dumps(r["code_sha256"]["harness"], sort_keys=True) for r in second.values()}),
                     "versions_of_the_harness_among_the_first_tests_records": len(first_harness),
                     "harness_of_the_first_test_is_the_harness_of_the_second": first_harness == {json.dumps(r["code_sha256"]["harness"], sort_keys=True) for r in second.values()},
                     "guards_file_is_the_first_tests": own_now["fd_guards.py"] == sha(vc.FIRST / "code" / "fd_guards.py"),
                     "guards_file_in_the_first_tests_records": len({r["code_sha256"]["few_dev"]["fd_guards.py"] for r in first.values()} | {own_now["fd_guards.py"]}) == 1}
    bad = {n: [] for n in ("addendum", "own_code_now", "harness_now", "numbers", "seed_threads_window_batch", "trained_on", "scored", "weights", "losses", "no_network_kept",
                           "threshold_from_grid", "after_the_addendum", "wider_grid_never_worse_on_the_k_images", "summary_is_mean_of_rows")}
    spans = []
    for key, r in sorted(second.items()):
        variant, test, k, draw, init = key
        steps, lr = vc.numbers(variant, k, init)
        if r["addendum_sha256"] != addendum_sha:
            bad["addendum"].append(key)
        if r["code_sha256"]["few_rate"] != own_now:
            bad["own_code_now"].append(key)
        if r["code_sha256"]["harness"] != harness_now:
            bad["harness_now"].append(key)
        if not (r["steps"] == steps and r["lr"] == lr and r["steps_factor"] == vc.VARIANTS[variant][0] and r["steps_of_the_first_test"] == vc.STEPS_FIRST[k]):
            bad["numbers"].append(key)
        if not (r["seed"] == 100 + draw and r["threads"] == 1 and r["crop"] == 64 and r["batch"] == 4 and r["n_train"] == k == r["n_select"] and r["net"] == "unet"
                and r["parameters"] == 118305 and r["primary"] == "dice" and r["strict"] is True and r["data_source"] == "real"):
            bad["seed_threads_window_batch"].append(key)
        draw_ids = vc.my_draw(test, k, draw)
        want = [vc.sid_of(test, i) for i in draw_ids]
        f = first.get((test, k, draw, "scratch"))
        if not (r["trained_on"] == want and r["train_ids"] == draw_ids and set(want) <= set(vc.SPLITS[test]["train"]) and not set(want) & set(vc.SPLITS[test]["val"] + vc.SPLITS[test]["test"])
                and f is not None and f["trained_on"] == want):
            bad["trained_on"].append(key)
        if not (r["scored_ids"] == vc.SPLITS[test]["val"] == [row["sid"] for row in r["per_image"]] == [row["sid"] for row in r["wider_grid"]["per_image"]]
                and r["n_test"] == len(vc.SPLITS[test]["val"]) and [row["sid"] for row in r["output_check"]["per_image"]] == vc.SPLITS[test]["val"]):
            bad["scored"].append(key)
        if init == "scratch":
            ok = r["init_weights"] is None
        else:
            w = r["init_weights"]
            ok = (w["sha256"] == plan["weights_sha256"][test][init] == first_plan["weights_sha256"][test][init] and w["pretraining_seed"] == 0 and w["tag"] == init
                  and Path(w["file"]).name == f"{init}__{test}__unet__s0.pt" and first[(test, k, draw, init)]["init_weights"]["sha256"] == w["sha256"])
        if not ok:
            bad["weights"].append(key)
        ls = r["losses"]
        if not (len(ls) == steps and abs(mean(ls[:20]) - r["loss_first"]) < 1e-6 and abs(mean(ls[-50:]) - r["loss_last"]) < 1e-6 and len(r["loss_by_twentieth"]) == 20 and r["curve"] == []):
            bad["losses"].append(key)
        if r["fine_tuned_weights_kept"] is not False:
            bad["no_network_kept"].append(key)
        if not (r["threshold"] in vc.GRID and r["wider_grid"]["threshold"] in sorted(set(vc.GRID) | set(vc.EXTRA))):
            bad["threshold_from_grid"].append(key)
        if not (r["started_utc"] > ADDENDUM_TIME and r["ended_utc"] >= r["started_utc"]):
            bad["after_the_addendum"].append(key)
        if not r["wider_grid"]["select_score"] >= r["select_score"] - vc.TIE - 1e-12:  # a choice made on the k images cannot lose more than the tie there when the grid widens
            bad["wider_grid_never_worse_on_the_k_images"].append(key)
        if abs(r["summary"]["dice"]["mean"] - val(r)) > 1e-12 or abs(r["wider_grid"]["summary"]["dice"]["mean"] - val(r, True)) > 1e-12:
            bad["summary_is_mean_of_rows"].append(key)
        spans.append((r["started_utc"], r["ended_utc"], "__".join(map(str, key))))
    for name, b in bad.items():
        check(name, [str(x) for x in b])
    spans.sort()
    overlaps = [(a[2], b[2]) for a, b in zip(spans, spans[1:]) if b[0] < a[1]]
    audit["times"] = {"addendum_fixed": ADDENDUM_TIME, "first_record_started": spans[0][0], "first_record": spans[0][2], "last_record_ended": max(s[1] for s in spans),
                      "records_that_overlap_in_time": overlaps,
                      "records_started_before_the_queue_0453": [s[2] for s in spans if s[0] < "2026-12-04 04:53:11"]}
    thr_all = sorted({r["threshold"] for r in second.values()})
    audit["thresholds_seen"] = thr_all
    audit["records_whose_wider_grid_takes_another_threshold"] = [f"{'__'.join(map(str, k))}: {r['threshold']} -> {r['wider_grid']['threshold']}; validation {val(r):.4f} -> {val(r, True):.4f}"
                                                                for k, r in sorted(second.items()) if r["wider_grid"]["threshold"] != r["threshold"]]
    audit["records_with_a_ceiling_or_an_empty_picture"] = [str(k) for k, r in second.items() if r["output_check"]["ceiling"] or r["output_check"]["pictures_with_nothing_marked"]]

    # the base cells against the first test's records, field by field
    volatile = {"name", "eval_time_s", "load_average", "train_time_s", "started_utc", "ended_utc", "wall_s", "written", "written_utc", "addendum", "addendum_sha256", "code_sha256", "stage",
                "variant", "steps_factor", "steps_of_the_first_test", "losses", "loss_by_twentieth"}
    base = []
    for key, r in sorted(second.items()):
        if key[0] != "base":
            continue
        f = first[key[1:]]
        differ = sorted(k for k in set(r) | set(f) if k not in volatile and r.get(k) != f.get(k))
        base.append({"cell": "__".join(map(str, key)), "identical": not differ, "fields_that_differ": differ, "score": val(r), "first_test_score": val(f),
                     "fields_compared": len([k for k in set(r) | set(f) if k not in volatile])})
    audit["base_cells"] = {"n": len(base), "identical_to_the_first_tests_record": sum(b["identical"] for b in base), "rows": base,
                           "fields_not_compared_because_clock_path_or_new": sorted(volatile)}

    # ---- tables ----
    tables: dict = {"blocks": {}}
    n_cmp = {"scores": [0, 0], "differences": [0, 0], "readings": [0, 0]}
    theirs = json.loads((vc.BUILD / "results.json").read_text())
    their_blocks = {(b["test"], b["k"]): b for b in theirs["blocks"]}
    mismatches = []

    def close(a, b) -> bool:  # noqa: ANN001
        return all(abs(x - y) <= 1e-9 for x, y in zip(a, b)) and len(a) == len(b)

    for test in TESTS:
        for k in (20, 1):
            def recs(who: str, init: str):  # noqa: ANN202
                if who == "first":
                    return [first[(test, k, d, init)] for d in DRAWS]
                return [second[(who, test, k, d, init)] for d in DRAWS] if all((who, test, k, d, init) in second for d in DRAWS) else None

            block: dict = {"scores": {}, "to_scratch": {}, "effects": {}, "pairs": {}}
            variants = ["rate"] + (["long"] if (test, k) == ("rose1_svc", 20) else [])
            has_slow = k == 20
            for who in ["first", "base", "long", "slow"]:
                r = recs(who, "scratch")
                if r:
                    block["scores"][f"{who}|scratch"] = cell(r)
            for s in STARTS[test]:
                for who in ["first"] + variants:
                    block["scores"][f"{who}|{s}"] = cell(recs(who, s))
            scratch_of = {"first": recs("first", "scratch"), "rate": recs("base", "scratch"), "long": recs("long", "scratch")}
            for s in STARTS[test]:
                for who in ["first"] + variants:
                    block["to_scratch"][f"{who}|{s}"] = difference(recs(who, s), scratch_of[who])
                if has_slow:
                    block["to_scratch"][f"equal_low_rate|{s}"] = difference(recs("first", s), recs("slow", "scratch"))
            if recs("long", "scratch"):
                block["effects"]["long|scratch"] = difference(recs("long", "scratch"), recs("base", "scratch"))
            if has_slow:
                block["effects"]["slow|scratch"] = difference(recs("slow", "scratch"), recs("base", "scratch"))
            for s in STARTS[test]:
                for who in variants:
                    block["effects"][f"{who}|{s}"] = difference(recs(who, s), recs("first", s))
            st = STARTS[test]
            for i in range(len(st)):
                for j in range(i + 1, len(st)):
                    for who in ["first"] + variants:
                        block["pairs"][f"{who}|{st[j]}|{st[i]}"] = difference(recs(who, st[j]), recs(who, st[i]))
            # statements of addendum 5.4 (k = 20) and the verdict
            if k == 20:
                block["statements"] = {}
                for s in st:
                    f1 = block["to_scratch"][f"first|{s}"]
                    row = {"first": f1["reading"], "variants": {}}
                    for who in variants:
                        d = block["to_scratch"][f"{who}|{s}"]
                        if d["reading"] == "up":
                            text = "helps at twenty labels"
                        elif d["reading"] == "nothing":
                            text = "no difference shown" + ("; the cost that the first test read is not read" if f1["reading"] == "down" else "")
                        elif d["fit_lower_in_every_draw"]:
                            text = "still below, and the variant has not taken the handicap out"
                        else:
                            text = "still below although it fits as well: a worse start"
                        share = 1.0 - d["mean"] / f1["mean"] if all(x < 0 for x in f1["per_draw"]) else None
                        row["variants"][who] = {"reading": d["reading"], "statement": text, "share_of_the_first_tests_deficit_gone": share}
                    row["variants_agree"] = len({v["reading"] for v in row["variants"].values()}) == 1
                    block["statements"][s] = row
                slow = block["effects"]["slow|scratch"]
                mended = {}
                for s in st:
                    rate, f1 = block["to_scratch"][f"rate|{s}"], block["to_scratch"][f"first|{s}"]
                    not_lower = not rate["fit_lower_in_every_draw"]
                    moved = all(x > y for x, y in zip(rate["per_draw"], f1["per_draw"]))
                    mended[s] = {"not_lower_on_its_training_images_in_every_draw": not_lower, "moved_up_in_every_draw": moved, "mended": not_lower or moved}
                a_holds, b_holds = slow["reading"] == "down", sum(v["mended"] for v in mended.values()) >= 3
                verdict = ("the handicap was real" if a_holds and b_holds else "the rate matters from scratch and raising it did not mend the starts" if a_holds
                           else "the higher rate mends the starts, but the control does not show what the rate costs by itself" if b_holds else "the suspicion is not confirmed")
                block["handicap"] = {"a": a_holds, "b": b_holds, "slow_mean": slow["mean"], "slow_sd": slow["sd"], "slow_reading": slow["reading"], "slow_why": slow["why"],
                                     "starts": mended, "verdict": verdict}
            tables["blocks"][f"{test}|{k}"] = block

            # ---- against the builder's results.json ----
            tb = their_blocks[(test, k)]
            for row in tb["scores"]:
                mine_row = block["scores"].get(f"{row['who']}|{row['init']}")
                n_cmp["scores"][1] += 1
                if mine_row is None and row["n"] < 3:  # a planted cell: one draw of three; no mean over draws is formed of it, the single values are compared
                    one = [second[(row["who"], test, k, d, row["init"])] for d in row["draws"]]
                    ok = close([val(r) for r in one], row["per_draw"]) and close([val(r, True) for r in one], row["per_draw_wide"]) and close([r["select_score"] for r in one], row["fit"]) \
                        and close([r["loss_last"] for r in one], row["loss_last"]) and [r["threshold"] for r in one] == row["thresholds"]
                    block["scores_of_one_draw"] = block.get("scores_of_one_draw", {})
                    block["scores_of_one_draw"][f"{row['who']}|{row['init']}|draws {row['draws']}"] = [val(r) for r in one]
                else:
                    ok = mine_row is not None and close(mine_row["per_draw"], row["per_draw"]) and close(mine_row["per_draw_wide"], row["per_draw_wide"]) \
                        and abs(mine_row["mean"] - row["mean"]) <= 1e-9 and abs(mine_row["sd"] - row["sd"]) <= 1e-9 and close(mine_row["fit"], row["fit"]) \
                        and close(mine_row["loss_last"], row["loss_last"]) and mine_row["thresholds"] == row["thresholds"] and close(mine_row["marked"], row["marked"])
                n_cmp["scores"][0] += ok
                if not ok:
                    mismatches.append(f"score {test} k{k} {row['who']} {row['init']}")
            for group, key_of in (("to_scratch", lambda r: f"{r['variant']}|{r['a']}"), ("effects", lambda r: f"{r['variant']}|{r['init']}"), ("pairs", lambda r: f"{r['variant']}|{r['a']}|{r['b']}")):
                for row in tb[group]:
                    m = block[group].get(key_of(row))
                    n_cmp["differences"][1] += 1
                    n_cmp["readings"][1] += 1
                    okd = m is not None and close(m["per_draw"], row["per_draw"]) and close(m["per_draw_wide"], row["per_draw_wide"]) and abs(m["mean"] - row["mean"]) <= 1e-9 \
                        and abs(m["sd"] - row["sd"]) <= 1e-9 and close(m["fit_per_draw"], row["fit_per_draw"]) and close(m["loss_per_draw"], row["loss_per_draw"])
                    okr = m is not None and m["reading"] == row["reading"]
                    n_cmp["differences"][0] += okd
                    n_cmp["readings"][0] += okr
                    if not (okd and okr):
                        mismatches.append(f"{group} {test} k{k} {key_of(row)}: mine {m and (m['mean'], m['reading'])}, theirs {(row['mean'], row['reading'])}")
                extra = set(block[group]) - {key_of(row) for row in tb[group]}
                if extra:
                    mismatches.append(f"{group} {test} k{k}: rows of mine that the builder's tables do not have: {sorted(extra)}")
            if k == 20:
                th = tb["handicap"]
                if not (th["a"] == block["handicap"]["a"] and th["b"] == block["handicap"]["b"] and th["verdict"] == block["handicap"]["verdict"] and abs(th["slow_mean"] - block["handicap"]["slow_mean"]) < 1e-9):
                    mismatches.append(f"handicap verdict {test}: mine {block['handicap']['verdict']}, theirs {th['verdict']}")
                for srow in tb["statements"]:
                    mine_s = block["statements"][srow["init"]]
                    for who, v in srow["variants"].items():
                        ms = mine_s["variants"][who]
                        sh_t, sh_m = v.get("share_of_the_first_tests_deficit_that_is_gone"), ms["share_of_the_first_tests_deficit_gone"]
                        if v["reading"] != ms["reading"] or (sh_t is None) != (sh_m is None) or (sh_t is not None and abs(sh_t - sh_m) > 1e-9):
                            mismatches.append(f"statement {test} {srow['init']} {who}")
                    if len(srow["variants"]) > 1 and srow["variants_agree"] != mine_s["variants_agree"]:  # with one variant there is nothing to agree
                        mismatches.append(f"variants agree {test} {srow['init']}")

    # over k under RATE (rule 6 with two k)
    over_k = {}
    for test in TESTS:
        b20, b1 = tables["blocks"][f"{test}|20"], tables["blocks"][f"{test}|1"]
        for group in ("to_scratch", "pairs"):
            for key in b20[group]:
                if not key.startswith("rate|"):
                    continue
                r20, r1 = b20[group][key]["reading"], b1[group][key]["reading"]
                over = "carried " + r20 if r20 == r1 != "nothing" else "nothing" if r20 == r1 == "nothing" else "mixed directions" if "nothing" not in (r20, r1) else "at one k only"
                over_k[f"{test}|{key}"] = {"k1": r1, "k20": r20, "over_k": over}
    tables["over_k_under_rate"] = over_k
    their_over = {f"{r['test']}|{r['variant']}|{r['a']}" + ("" if r["b"] == "scratch" else f"|{r['b']}"): r for r in theirs.get("over_k", [])} if isinstance(theirs.get("over_k"), list) else None
    tables["agreement_with_the_builders_results_json"] = {k: f"{v[0]} of {v[1]}" for k, v in n_cmp.items()}
    tables["mismatches"] = mismatches
    audit["agreement_with_the_builders_results_json"] = tables["agreement_with_the_builders_results_json"]
    audit["mismatches"] = mismatches
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "records_audit.json").write_text(json.dumps(audit, indent=1))
    (OUT / "tables_mine.json").write_text(json.dumps(tables, indent=1))

    # ---- print ----
    print(f"records: {len(second)}; cells of the plan block {len(expected)}; typed by me from section 4: {len(mine)}; agree: {expected == mine}; by variant {audit['cells']['by_variant']}")
    print("problems:", problems, "| no cell:", audit["cells"]["records_that_are_no_cell"], "| without a record:", audit["cells"]["cells_without_a_record"])
    for name, c in audit["checks"].items():
        print(f"  {name:45s} {c['holds_in']} of {c['of']}" + (f"   NOT: {c['not']}" if c["not"] else ""))
    print("code:", audit["code"])
    print("times:", {k: v for k, v in audit["times"].items()})
    print("thresholds seen:", thr_all)
    print("wider grid takes another threshold in:", len(audit["records_whose_wider_grid_takes_another_threshold"]))
    for line in audit["records_whose_wider_grid_takes_another_threshold"]:
        print("   ", line)
    print("ceiling or empty picture:", audit["records_with_a_ceiling_or_an_empty_picture"])
    print(f"base cells identical to the first test's records: {audit['base_cells']['identical_to_the_first_tests_record']} of {audit['base_cells']['n']} "
          f"({base[0]['fields_compared']} fields each)")
    print("agreement with the builder's results.json:", tables["agreement_with_the_builders_results_json"], "| mismatches:", len(mismatches))
    for m in mismatches[:20]:
        print("   MISMATCH", m)
    f3 = lambda v: "/".join(f"{x:+.4f}" for x in v)  # noqa: E731
    for bkey, block in tables["blocks"].items():
        print(f"\n=== {bkey} ===")
        for key, c in block["scores"].items():
            print(f"  score {key:28s} {c['mean']:.4f} +- {c['sd']:.4f} ({'/'.join(f'{x:.4f}' for x in c['per_draw'])}) wide {c['wide_mean']:.4f} thr {c['thresholds']} wide {c['thresholds_wide']} "
                  f"fit {mean(c['fit']):.4f} loss {mean(c['loss_last']):.4f} marked {mean(c['marked']):.3f}/{c['labelled']:.3f} steps {c['steps']} lr {c['lr']}")
        for group in ("to_scratch", "effects", "pairs"):
            for key, d in block[group].items():
                print(f"  {group:10s} {key:44s} {d['mean']:+.4f} +- {d['sd']:.4f} ({f3(d['per_draw'])}) wide {d['wide_mean']:+.4f} -> {d['reading']:7s} {('[' + d['why'] + ']') if d['why'] else '':40s} "
                      f"fit {d['fit_mean']:+.4f}{' L' if d['fit_lower_in_every_draw'] else '  '} loss {d['loss_mean']:+.4f}{' H' if d['loss_higher_in_every_draw'] else ' l' if d['loss_lower_in_every_draw'] else '  '}")
        if "handicap" in block:
            print("  statements:", json.dumps(block["statements"]))
            print("  handicap:", json.dumps(block["handicap"]))
    print("\nover k under RATE:")
    for key, v in over_k.items():
        if v["over_k"] != "nothing":
            print("  ", key, v)
    print("   (all other differences under RATE: nothing at both k)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
