"""The results of the stage that RAN the queue: results.md and results.json = the table maker's tables, unchanged,
plus the reading in plain words, how the queue ran, and a second computation of every difference. No PyTorch.

    python -I -B fd_reading.py            (after the queue's last block; fd_tables.py alone writes the tables only)

Added by the stage that ran the queue. It changes no file that decides a number of a run (none of fd_plan.OWN_FILES)
and it does not change the table maker: it calls fd_tables.build() and fd_tables.markdown() as they are.

What it adds to results.json (and, as text, to results.md):
  summary_tables        per test: the score of every start at every k (mean, SD between draws), its paired
                        difference to scratch (mean, per draw), the reading of the cell, and the row before any label;
                        rounded to four decimals: these are the numbers of the stage's answer
  reading               per test, in plain words and by the rule of the addendum only (sections 4.6 to 4.9): what is
                        CARRIED, what reads at one k only, what remains at k = 20, and the owner's four questions
  second_computation    every mean, every paired difference and every reading computed a second time, from the record
                        files, by code that shares nothing with fd_tables.py; the number of cells that agree
  run                   how the queue ran: start, end, waits, jobs, failures, seconds per training, other processes
                        with PyTorch seen beside a training, and that no weight file was written
  notes                 what the stage wrote by hand (surprises, proposals, not done): logs/run_stage/notes.json

The sentences of `reading` are built from the cells' readings; no sentence is typed with a number in it.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
import fd_tables  # noqa: E402

NOTES = fd_paths.LOGS / "run_stage" / "notes.json"
SHEETS = fd_paths.ROOT / "sheets"
SNAPSHOTS = fd_paths.LOGS / "run_stage"
WORDS = {"scratch": "from scratch", "nullcurves": "the null set", "kreitner": "the earlier simulator"}
SCORE = {"dice": "Dice", "cl_f1": "cl-F1@3"}


def name(init: str) -> str:
    return WORDS.get(init, f"`{init}`")


def r4(x: float) -> float:
    return round(float(x), 4)


# ---------------------------------------------------------------------------------------------------------------
# a second computation, from the record files, with code of its own
# ---------------------------------------------------------------------------------------------------------------
def _rule(ds: list[float], floor: float) -> str:
    """Addendum 4.2 on one grid: one sign, |mean| above the SD (n - 1), |mean| not under the floor."""
    m = sum(ds) / len(ds)
    s = (sum((d - m) ** 2 for d in ds) / (len(ds) - 1)) ** 0.5
    signs = {d > 0 for d in ds} if all(d != 0 for d in ds) else {True, False}
    if len(signs) == 1 and abs(m) > s and not abs(m) < floor:
        return "up" if m > 0 else "down"
    return "nothing"


def second_computation(doc: dict, plan: dict, sha: str) -> dict:
    """Every cell of the tables again, straight from the files in runs/. Returns counts and every disagreement."""
    records = {}
    for path in sorted(fd_paths.RUNS.glob("fewdev__*.json")):
        rec = json.loads(path.read_text())
        if rec.get("addendum_sha256") == sha:
            records[path.stem] = rec
    cells = agree = 0
    wrong: list[str] = []
    # The images of every record, held against the parts as the task of this stage states them (typed here once more:
    # Giarratano 1-21 / 22-30, OCTA-500 10301-10440 / 10441-10450, ROSE-1 train folder 01-25 / 26-30).
    val = {"giarratano": [str(i) for i in range(22, 31)], "octa500_3m": [str(i) for i in range(10441, 10451)],
           "rose1_svc": [f"train_{i:02d}" for i in range(26, 31)], "rose1_dvc": [f"train_{i:02d}" for i in range(26, 31)]}
    train = {"giarratano": {str(i) for i in range(1, 22)}, "octa500_3m": {str(i) for i in range(10301, 10441)},
             "rose1_svc": {f"train_{i:02d}" for i in range(1, 26)}, "rose1_dvc": {f"train_{i:02d}" for i in range(1, 26)}}
    images_ok = 0
    images_wrong: list[str] = []
    kept = 0
    for stem, rec in records.items():
        test = rec["test_set"]
        t = rec.get("trained_on", [])
        ok = (rec.get("scored_ids") == val[test] and [row["sid"] for row in rec["per_image"]] == val[test] and set(t) <= train[test]
              and len(t) == len(set(t)) == (rec["k"] or 0) and not set(t) & set(val[test]) and rec["n_test"] == len(val[test]))
        images_ok += ok
        kept += bool(rec.get("fine_tuned_weights_kept"))
        if not ok:
            images_wrong.append(stem)

    over_cells = over_agree = 0
    for test in plan["tests"]:
        block = doc["tests"][test]
        primary = plan["primary"][test]
        scores = {(r["init"], r["k"]): r for r in block["scores"]}
        diffs = {(r["a"], r["b"], r["k"]): r for r in block["to_scratch"] + block["pairs"]}
        my_readings: dict[tuple[str, str], dict[int, tuple[str, float]]] = {}
        for init in plan["inits"][test]:
            if init == fd_plan.SCRATCH:
                continue
            rec = records.get(f"fewdev__zero__{test}__{plan['net']}__{init}")
            z = block["zero_shot"].get(init)
            if rec is None and z is None:
                continue
            cells += 1
            mine = None if rec is None else sum(row[primary] for row in rec["per_image"]) / len(rec["per_image"])
            if rec is not None and z is not None and abs(mine - z["score"]) <= 1e-9:
                agree += 1
            else:
                wrong.append(f"{test} zero-shot {init}: {mine} against {None if z is None else z['score']}")
        for k in plan["ks"][test]:
            per: dict[str, dict[int, tuple[float, float]]] = {}
            for init in plan["inits"][test]:
                for draw in plan["draws"]:
                    rec = records.get(f"fewdev__{test}__{plan['net']}__k{k}__d{draw}__{init}")
                    if rec is None:
                        continue
                    first = sum(row[primary] for row in rec["per_image"]) / len(rec["per_image"])  # the mean over the validation images, from the rows
                    wide = sum(row[primary] for row in rec["wider_grid"]["per_image"]) / len(rec["wider_grid"]["per_image"])
                    per.setdefault(init, {})[draw] = (first, wide)
            for init, by_draw in per.items():
                cells += 1
                vals = [by_draw[d][0] for d in plan["draws"] if d in by_draw]
                row = scores.get((init, k))
                ok = row is not None and len(vals) == row["n"] and abs(sum(vals) / len(vals) - row["mean"]) <= 1e-9 and (
                    len(vals) < 2 or abs(statistics.stdev(vals) - row["sd"]) <= 1e-9)
                agree += ok
                if not ok:
                    wrong.append(f"{test} k{k} {init}: mean of the records {sum(vals) / len(vals)} against {None if row is None else row['mean']}")
            pairs = [(i, fd_plan.SCRATCH) for i in plan["inits"][test][1:]] + fd_plan.pairs_of(plan, test)
            for a, b in pairs:
                if a not in per or b not in per:
                    continue
                both = [d for d in plan["draws"] if d in per[a] and d in per[b]]
                if not both:
                    continue
                cells += 1
                ds = [per[a][d][0] - per[b][d][0] for d in both]
                dw = [per[a][d][1] - per[b][d][1] for d in both]
                key, back = f"{test}|{a}|{b}", f"{test}|{b}|{a}"
                not_read = any(x in plan["pair_floors"] and plan["pair_floors"][x] is None for x in (key, back))
                floor = next((plan["pair_floors"][x] for x in (key, back) if x in plan["pair_floors"]), plan["floors"][test])
                if len(both) < len(plan["draws"]):
                    reading = "incomplete"
                elif not_read:
                    reading = "not read"
                else:
                    first = _rule(ds, floor)
                    reading = first if first != "nothing" and _rule(dw, floor) == first else "nothing"
                row = diffs.get((a, b, k))
                ok = (row is not None and len(row["per_draw"]) == len(ds) and all(abs(x - y) <= 1e-9 for x, y in zip(row["per_draw"], ds))
                      and all(abs(x - y) <= 1e-9 for x, y in zip(row["per_draw_wide"], dw)) and row["reading"] == reading)
                agree += ok
                my_readings.setdefault((a, b), {})[k] = (reading, sum(ds) / len(ds))
                if not ok:
                    wrong.append(f"{test} k{k} {a} minus {b}: {ds} -> {reading}, the tables have {None if row is None else (row['per_draw'], row['reading'])}")
        # over k (addendum 4.6) and labels or training time (4.7), from my own readings of the cells
        theirs = {(c["a"], c["b"]): c["over_k"] for kind in ("to_scratch_carried", "pairs_carried") for c in block[kind]}
        for (a, b), by_k in my_readings.items():
            got = [r for r, _ in by_k.values()]
            ups, downs = got.count("up"), got.count("down")
            word = ("not read" if all(r == "not read" for r in got) else "carried, up" if ups >= 2 and not downs else "carried, down" if downs >= 2 and not ups
                    else "no: the direction changes with k" if ups and downs else "at one k only" if ups or downs else "nothing")
            over_cells += 1
            over_agree += theirs.get((a, b)) == word
            if theirs.get((a, b)) != word:
                wrong.append(f"{test} {a} minus {b} over k: {word}, the tables have {theirs.get((a, b))}")
        use = {u["init"]: u["reading"] for u in block["use_of_labels"]}
        for init in plan["inits"][test][1:]:
            by_k = my_readings.get((init, fd_plan.SCRATCH))
            if by_k is None or init not in use:
                continue
            over_cells += 1
            if not plan["well_above"].get(test):
                ok = use[init].startswith("not read")
            else:
                top = max(plan["ks"][test])
                better = (top in by_k and by_k[top][0] == "up") or any(r == "up" and m > plan["well_above"][test] for r, m in by_k.values())
                ok = use[init].startswith("speaks for better use of labels") == better
            over_agree += ok
            if not ok:
                wrong.append(f"{test} {init}: labels or training time: mine differs from the tables ({use[init]})")
    return {"what": "every score, every paired difference (both grids) and every reading of results.json computed again from the record files by code that shares nothing "
                    "with fd_tables.py (means from the per-image rows of the records, not from their summaries)",
            "cells": cells, "agree": agree, "disagree": wrong, "readings_over_k_and_of_use_of_labels": over_cells, "of_them_agree": over_agree,
            "images_of_every_record": {"what": "every record scores exactly the validation part (Giarratano 22-30, OCTA-500 10441-10450, ROSE-1 train_26-30), in its order, "
                                               "and was trained on k distinct images of the training part and on none of the validation part",
                                       "records": len(records), "ok": images_ok, "not_ok": images_wrong, "records_that_say_their_fine_tuned_weights_were_kept": kept}}


# ---------------------------------------------------------------------------------------------------------------
# the numbers of the answer, and the reading in plain words
# ---------------------------------------------------------------------------------------------------------------
def summary_tables(doc: dict, plan: dict) -> list[dict]:
    out = []
    for test in plan["tests"]:
        block = doc["tests"][test]
        diffs = {(r["a"], r["k"]): r for r in block["to_scratch"]}
        rows = []
        for init in block["inits"]:
            for k in sorted(block["ks"]):
                r = next((x for x in block["scores"] if x["init"] == init and x["k"] == k), None)
                if r is None:
                    continue
                d = diffs.get((init, k))
                row = {"init": init, "k": k, "n_draws": r["n"], "mean": r4(r["mean"]), "sd_between_draws": r4(r["sd"]), "per_draw": [r4(x) for x in r["per_draw"]]}
                if init == fd_plan.SCRATCH:
                    row.update(minus_scratch_mean=0.0, minus_scratch_per_draw=[0.0] * r["n"], minus_scratch_sd=0.0, reading_against_scratch="the reference")
                elif d is not None:
                    row.update(minus_scratch_mean=r4(d["mean"]), minus_scratch_per_draw=[r4(x) for x in d["per_draw"]], minus_scratch_sd=r4(d["sd"]),
                               reading_against_scratch=d["reading"], floor=d["floor"])
                rows.append(row)
        zero = {i: {"score": r4(z["score"]), "threshold": z["threshold"], "threshold_at_end_of_grid": z["threshold_at_end_of_grid"]} for i, z in block["zero_shot"].items()}
        text = "; ".join(f"{i} {z['score']:.4f} (its threshold {z['threshold']}{', END OF GRID' if z['threshold_at_end_of_grid'] else ''})" for i, z in zero.items())
        out.append({"test": test, "score": SCORE[block["primary"]] + f", mean over the {block['n_scored']} validation images", "rows": rows,
                    "zero_shot_on_validation": zero, "zero_shot_on_validation_text": text or "not read"})
    return out


def _cell(r: dict) -> str:
    return f"k = {r['k']}: {r['mean']:+.3f} ± {r['sd']:.3f} ({' / '.join(f'{x:+.3f}' for x in r['per_draw'])}) → {r['reading']}" + (f" [{r['why']}]" if r["why"] else "")


def _answer(found: tuple[str, bool, list[tuple[int, str]]] | None, yes_no: bool = True) -> str:
    """One answer of addendum 4.9 from what a pair reads over k. `found` = (over k, incomplete, [(k, up | down), ...])."""
    if found is None:
        return "not run"
    over, incomplete, where = found
    if incomplete:
        return f"NOT COMPLETE (not every k of this pair has its three draws); so far: {_answer((over, False, where), yes_no)}"
    ks_up = ", ".join(str(k) for k, r in where if r == "up")
    ks_down = ", ".join(str(k) for k, r in where if r == "down")
    if over == "carried, up":
        return ("YES" if yes_no else "carried UP") + f" (carried: up at k = {ks_up}, down at none)"
    if over == "carried, down":
        return ("NO, THE OTHER WAY ROUND" if yes_no else "carried DOWN") + f" (carried: down at k = {ks_down}, up at none)"
    if over == "at one k only":
        return f"at one k only: {where[0][1]} at k = {where[0][0]} (a single cell: reported, not built on)"
    if over == "not read":
        return "not read (the addendum takes this pair out of the reading)"
    if over.startswith("no: the direction"):
        return f"no: the direction changes with k (up at k = {ks_up}, down at k = {ks_down})"
    return "this test shows no difference"


def reading(doc: dict, plan: dict) -> dict:
    out = {}
    for test in plan["tests"]:
        block = doc["tests"][test]
        score = SCORE[block["primary"]]
        ks = sorted(block["ks"])
        over = {(c["a"], c["b"]): c for kind in ("to_scratch", "pairs") for c in block[kind + "_carried"]}
        rows = {(r["a"], r["b"], r["k"]): r for kind in ("to_scratch", "pairs") for r in block[kind]}
        own = [i for i in block["inits"] if i not in WORDS]
        complete = all(len(rows.get((a, b, k), {}).get("per_draw", [])) == len(plan["draws"]) for (a, b) in over for k in ks)
        lines: list[str] = []
        sentences: list[str] = []

        def pair(a: str, b: str) -> tuple[str, bool, list[tuple[int, str]]] | None:
            cells = [rows[(a, b, k)] for k in ks if (a, b, k) in rows]  # noqa: B023
            if not cells:
                return None
            incomplete = len(cells) < len(ks) or any(r["reading"] == "incomplete" for r in cells)  # noqa: B023
            c = over[(a, b)]  # noqa: B023
            where = [f"k = {r['k']}" for r in cells if r["reading"] in ("up", "down")]
            lines.append(f"{name(a)} minus {name(b)}: " + "; ".join(_cell(r) for r in cells) + f". Over k: {c['over_k']}"  # noqa: B023
                         + (f" (reads at {', '.join(where)})" if where else "") + ".")
            return c["over_k"], incomplete, [(r["k"], r["reading"]) for r in cells if r["reading"] in ("up", "down")]

        answers = {}
        for init in block["inits"][1:]:
            answers[(init, "scratch")] = pair(init, fd_plan.SCRATCH)
        for a, b in fd_plan.pairs_of(plan, test):
            answers[(a, b)] = pair(a, b)
        use = {u["init"]: u["reading"] for u in block["use_of_labels"]}
        top = max(ks)
        at_top = [r for (a, b, k), r in rows.items() if k == top and r["reading"] in ("up", "down")]
        if not rows:
            out[test] = {"complete": False, "cells": [], "questions": [], "at_the_largest_k": f"not run yet (k = {top})", "use_of_labels": use}
            continue
        for s in own:
            other = [o for o in own if o != s]
            gains = any(r == "up" for _, r in (answers.get((s, "scratch")) or ("", False, []))[2])
            sentences.append(f"Does starting from {name(s)} beat starting from nothing ({score})? {_answer(answers.get((s, 'scratch')))}."
                             + (f" Labels or training time: {use[s]}." if s in use and gains else ""))
            sentences.append(f"Does {name(s)} teach more than the null set (random curves) does? {_answer(answers.get((s, 'nullcurves')))}.")
            sentences.append(f"Is {name(s)} a better start than the earlier simulator? {_answer(answers.get((s, 'kreitner')))}.")
            for o in other:
                if (s, o) in answers:
                    sentences.append(f"{name(s)} minus {name(o)} (the project's two sets): {_answer(answers.get((s, o)), yes_no=False)}.")
        sentences.append(f"Yardsticks: the null set minus scratch: {_answer(answers.get(('nullcurves', 'scratch')), yes_no=False)}; the earlier simulator minus scratch: "
                         f"{_answer(answers.get(('kreitner', 'scratch')), yes_no=False)}; the earlier simulator minus the null set: "
                         f"{_answer(answers.get(('kreitner', 'nullcurves')), yes_no=False)}.")
        top_text = (f"At k = {top} these cells read up or down: " + "; ".join(f"{name(r['a'])} minus {name(r['b'])} {r['mean']:+.3f} ± {r['sd']:.3f} ({r['reading']})" for r in at_top) + "."
                    if at_top else f"At k = {top} no cell reads up or down: nothing remains with {top} labelled images.") if any(k == top for (_, _, k) in rows) else f"k = {top} was not run."
        out[test] = {"complete": bool(complete), "cells": lines, "questions": sentences, "at_the_largest_k": top_text, "use_of_labels": use}
    return out


# ---------------------------------------------------------------------------------------------------------------
# how the queue ran
# ---------------------------------------------------------------------------------------------------------------
def run_facts(plan: dict) -> dict:
    log = (fd_paths.LOGS / "queue.log").read_text().splitlines() if (fd_paths.LOGS / "queue.log").exists() else []
    jobs = []
    path = fd_paths.LOGS / "queue_jobs.jsonl"
    if path.exists():
        jobs = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    few = [j for j in jobs if j.get("kind") == "few" and j.get("ok")]
    zero = [j for j in jobs if j.get("kind") == "zero" and j.get("ok")]
    failed = [j["id"] for j in jobs if j.get("kind") in ("few", "zero") and not j.get("ok")]
    beside = sorted({f"{j['id']}: {x}" for j in jobs for x in j.get("other_pytorch_processes_seen_beside_it", [])})
    per = {}
    for test in plan["tests"]:
        for k in plan["ks"][test]:
            walls = [j["wall_s"] for j in few if j["test"] == test and j["k"] == k]
            if walls:
                per[f"{test}|k={k}"] = {"n": len(walls), "median_wall_s": statistics.median(walls), "max_wall_s": max(walls)}
    waits = [x for x in log if " waiting before " in x or (" waited " in x and " s before " in x)]
    weights = sorted(str(p.relative_to(fd_paths.ROOT)) for p in fd_paths.ROOT.rglob("*.pt") if "tests_out" not in p.parts) + sorted(
        str(p.relative_to(fd_paths.ROOT)) for p in fd_paths.ROOT.rglob("*.pth") if "tests_out" not in p.parts)
    started = None
    first = next((x[:19] for x in log if " queue started " in x), None)
    if first is not None:
        import calendar
        import time

        started = calendar.timegm(time.strptime(first, "%Y-%m-%d %H:%M:%S"))
    suspicious = []
    kinds: dict[str, int] = {}
    if started is not None:
        places = [fd_paths.ROOT] + ([fd_paths.RESTRICTED_FEW_DEV] if fd_paths.RESTRICTED_FEW_DEV.exists() else [])
        for place in places:
            for q in place.rglob("*"):
                if not q.is_file() or "tests_out" in q.parts:
                    continue
                st = q.stat()
                if st.st_mtime < started:
                    continue
                kinds[q.suffix or "(none)"] = kinds.get(q.suffix or "(none)", 0) + 1
                chart = q.parent == SHEETS and q.suffix == ".png"
                if q.suffix in (".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".tif", ".tiff", ".bmp", ".jpg") or (q.suffix == ".png" and not chart):
                    suspicious.append(str(q))
    harness = {}
    for folder in ("runs", "runs_dev", "weights", "code"):
        snap = SNAPSHOTS / f"snapshot_before__{folder}.tsv"
        if not snap.exists():
            continue
        before = {x.split("\t")[0]: x.split("\t")[1:] for x in snap.read_text().splitlines() if x and not x.startswith(".\t")}
        now = {}
        for p in (fd_paths.EVAL / folder).iterdir():
            st = p.stat()
            now[p.name] = [str(st.st_size), f"{st.st_mtime:.10f}"]
        new = sorted(set(now) - set(before))
        gone = sorted(set(before) - set(now))
        changed = sorted(n for n in set(now) & set(before) if now[n][0] != before[n][0] or abs(float(now[n][1]) - float(before[n][1])) > 1e-6)
        harness[folder] = {"entries_before": len(before), "entries_now": len(now), "new": new, "gone": gone, "changed_in_size_or_time": changed}
    return {
        "queue_started_utc": [x[:19] for x in log if " queue started " in x], "queue_ended_utc": [x[:19] + ": " + x.split("queue ended ", 1)[1] for x in log if " queue ended " in x],
        "jobs_ok": {"trainings": len(few), "zero_shot_readings": len(zero)}, "jobs_failed": failed,
        "gave_way": sum(j.get("kind") == "gave_way" for j in jobs), "busy": sum(j.get("kind") == "busy" for j in jobs),
        "lines_about_waiting": waits, "other_pytorch_processes_seen_beside_a_job": beside,
        "seconds_per_training": per, "cpu_minutes_of_trainings": round(sum(j["cpu_user_s"] + j["cpu_sys_s"] for j in few) / 60.0, 1),
        "wall_minutes_of_trainings": round(sum(j["wall_s"] for j in few) / 60.0, 1), "peak_rss_mb": max([j["peak_rss_mb"] for j in few] or [0.0]),
        "load_at_start_of_a_training": {"min": min([j["load_at_start"] for j in few] or [0.0]), "max": max([j["load_at_start"] for j in few] or [0.0])},
        "weight_files_of_this_experiment": weights, "harness_folders_against_the_snapshot_before_the_queue": harness,
        "files_written_since_the_queue_started_by_suffix": kinds, "restricted_few_dev_exists": fd_paths.RESTRICTED_FEW_DEV.exists(),
        "weights_arrays_or_pictures_written_since_the_queue_started": suspicious,
    }


def write() -> dict:
    plan, sha = fd_plan.load()
    doc = fd_tables.build()
    doc["written_by"] = "code/fd_reading.py: the table maker's tables (code/fd_tables.py, unchanged) with the reading of the stage that ran the queue"
    doc["summary_tables"] = summary_tables(doc, plan)
    doc["reading"] = reading(doc, plan)
    doc["second_computation"] = second_computation(doc, plan, sha)
    doc["run"] = run_facts(plan)
    doc["charts"] = sorted(str(p) for p in SHEETS.glob("fewdev_*.png")) if SHEETS.exists() else []
    doc["notes"] = json.loads(NOTES.read_text()) if NOTES.exists() else {}
    md = [fd_tables.markdown(doc, plan).rstrip(), ""]
    md += ["# The reading in plain words, by the rule of the addendum", "",
           f"Added {fd_machine.utc()} UTC by `code/fd_reading.py` (the stage that ran the queue) to the tables above, which `code/fd_tables.py` made. "
           "Every sentence below is built from the cells' readings; none is chosen. A point is 0.01 of a score. "
           "\"YES\" stands only where a difference is CARRIED (the same direction at two or more of the three k and the other at none); "
           "a single cell passes \"one sign and mean above spread\" by chance about once in five when nothing differs, so \"at one k only\" is reported and not built on; "
           "\"shows no difference\" means not shown, not absent (a true difference as large as its spread is read in 55 of 100 cells). "
           "Validation parts only (9 regions, 10 eyes, 5 images, 5 images); one training per start; three draws; nothing here was confirmed on a test part.", ""]
    notes = doc["notes"]
    if notes.get("in_short"):
        md += ["## In short", ""] + [f"- {x}" for x in notes["in_short"]] + [""]
    for test in plan["tests"]:
        r = doc["reading"][test]
        md += [f"## {fd_tables.TITLES.get(test, test)}", ""]
        if not r["cells"]:
            md += ["Not run yet.", ""]
            continue
        if not r["complete"]:
            md += ["NOT ALL DRAWS OF THIS TEST HAVE A RECORD: cells with fewer than three draws read \"incomplete\".", ""]
        md += ["The owner's questions (addendum 4.9):", ""] + [f"- {x}" for x in r["questions"]] + ["", f"The largest k: {r['at_the_largest_k']}", "", "The cells behind these answers "
               "(mean ± SD of the three paired differences, in brackets draw 0 / 1 / 2):", ""] + [f"- {x}" for x in r["cells"]] + [""]
        for x in notes.get("per_test", {}).get(test, []):
            md.append(f"- NOTE: {x}")
        if notes.get("per_test", {}).get(test):
            md.append("")
    sc = doc["second_computation"]
    io = sc["images_of_every_record"]
    md += ["## A second computation of the tables", "",
           f"{sc['what']}: {sc['agree']} of {sc['cells']} cells agree; and of the {sc['readings_over_k_and_of_use_of_labels']} readings over k (carried, at one k only, nothing: addendum 4.6) "
           f"and of labels or training time (4.7), {sc['of_them_agree']} agree" + ("." if not sc["disagree"] else "; THESE DO NOT: " + "; ".join(sc["disagree"])), "",
           f"The images of every record: {io['what']}: {io['ok']} of {io['records']} records" + ("." if not io["not_ok"] else "; THESE DO NOT: " + ", ".join(io["not_ok"]))
           + f" Records that say their fine-tuned weights were kept: {io['records_that_say_their_fine_tuned_weights_were_kept']}.", ""]
    run = doc["run"]
    md += ["## How the queue ran", "",
           f"- Started {', '.join(run['queue_started_utc']) or '-'} UTC; ended: {'; '.join(run['queue_ended_utc']) or 'not yet'}.",
           f"- Jobs with a record: {run['jobs_ok']['trainings']} trainings and {run['jobs_ok']['zero_shot_readings']} zero-shot readings; failed: {run['jobs_failed'] or 'none'}; "
           f"gave way to another process with PyTorch: {run['gave_way']}; not run because the machine was busy: {run['busy']}.",
           f"- Trainings: {run['wall_minutes_of_trainings']} minutes of wall time, {run['cpu_minutes_of_trainings']} of CPU; largest process {run['peak_rss_mb']:.0f} MB; "
           f"load average at the start of a training {run['load_at_start_of_a_training']['min']:.2f} to {run['load_at_start_of_a_training']['max']:.2f}.",
           "- Seconds per training, whole process (median; largest): " + "; ".join(f"{k.replace('|', ' ')}: {v['median_wall_s']:.0f}; {v['max_wall_s']:.0f}" for k, v in run["seconds_per_training"].items()) + ".",
           "- Waiting: " + ("; ".join(x[11:] for x in run["lines_about_waiting"]) if run["lines_about_waiting"] else "the queue never waited for another process with PyTorch") + ".",
           "- Other processes with PyTorch seen beside a running job: " + ("; ".join(run["other_pytorch_processes_seen_beside_a_job"]) or "none") + ".",
           "- Weight files: " + ("NONE was written by this experiment: a network that was trained further on real images lives in the memory of its process and ends with it "
                                 "(`fine_tuned_weights_kept: false` in every record), so there was nothing to delete, for ROSE-1 or for the others."
                                 if not run["weight_files_of_this_experiment"] else f"FOUND, TO BE DELETED: {run['weight_files_of_this_experiment']}"),
           "- Files written under few_dev/ (and restricted/few_dev/, which " + ("exists" if run["restricted_few_dev_exists"] else "does not exist: nothing image-like of ROSE was written anywhere")
           + ") since the queue started, by suffix: " + ", ".join(f"{k}: {v}" for k, v in sorted(run["files_written_since_the_queue_started_by_suffix"].items()))
           + "; weight files, arrays or pictures among them other than the charts of numbers in sheets/: " + (", ".join(run["weights_arrays_or_pictures_written_since_the_queue_started"]) or "none") + ".",
           "- The harness's folders against the snapshot taken before the queue (name, size, time of every entry): " + "; ".join(
               f"eval/{f}: {v['entries_before']} entries before, {v['entries_now']} now, new {v['new'] or 'none'}, gone {v['gone'] or 'none'}, changed {v['changed_in_size_or_time'] or 'none'}"
               for f, v in run["harness_folders_against_the_snapshot_before_the_queue"].items()) + ".", ""]
    for title, key in (("Surprises, with the hypothesis and the check that would test it", "surprises"), ("Proposals (not run: the addendum has no such run)", "proposals"),
                       ("Not done", "not_done"), ("What stands beside every number", "caveats")):
        if notes.get(key):
            md += [f"## {title}", ""] + [f"- {x}" for x in notes[key]] + [""]
    if doc["charts"]:
        md += ["## Charts", "", "One chart per test (numbers only; no picture of any data set), three panels: the saved network of every start before any real label (a scale of its own); "
               "the score of every start with k real labels (dots: the three draws; line: their mean); the paired difference to scratch, which is the number that is read "
               "(filled mean: the cell reads up or down by the rule; hollow: nothing; grey band: the floor).", ""]
        md += [f"- `{p}`" for p in doc["charts"]] + [""]
    fd_paths.RESULTS_JSON.write_text(json.dumps(doc, indent=1))
    fd_paths.RESULTS_MD.write_text("\n".join(md) + "\n")
    return doc


if __name__ == "__main__":
    d = write()
    print(f"{fd_machine.utc()} wrote {fd_paths.RESULTS_MD} and {fd_paths.RESULTS_JSON}: {d['jobs_with_a_record']} of {d['jobs_planned']} jobs have a record; "
          f"second computation {d['second_computation']['agree']} of {d['second_computation']['cells']} cells agree; charts {len(d['charts'])}")
