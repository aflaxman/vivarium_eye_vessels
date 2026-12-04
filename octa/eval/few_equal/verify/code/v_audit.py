"""Audit of the 260 records, of the queue's logs and of the budget rule. Loads no PyTorch; opens no picture.

    python -I -B v_audit.py   -> out/audit.json, out/audit.txt

Reads: build/addendum.md, build/runs/, build/logs/queue.log and queue_jobs.jsonl, build/tests_out/results.json, the
first test's records (eval/few_dev/runs) and the development records of the saved networks (eval/runs_dev: scored on
real training and validation parts, never on a test part). It does NOT read eval/runs (records of the harness that hold
test-part scores).
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

out_lines: list[str] = []
doc: dict = {"written_utc": vc.utc(), "checks": []}


def say(s: str = "") -> None:
    out_lines.append(s)
    print(s)


def check(name: str, holds: bool, detail: str = "") -> None:
    doc["checks"].append({"check": name, "holds": bool(holds), "detail": detail})
    say(("HOLDS " if holds else "FAILS ") + name + (f"  [{detail}]" if detail else ""))


def ts(s: str) -> float:
    return time.mktime(time.strptime(s, "%Y-%m-%d %H:%M:%S")) - time.timezone


def stat_times(p: Path) -> dict:
    st = os.stat(p)
    f = lambda t: time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t)) + f".{int((t % 1) * 100):02d}"  # noqa: E731
    return {"mtime": f(st.st_mtime), "ctime": f(st.st_ctime), "mtime_s": st.st_mtime, "ctime_s": st.st_ctime}


def main() -> int:
    add = vc.BUILD / "addendum.md"
    sha = vc.sha256(add)
    at = stat_times(add)
    plan = vc.plan_of(add)
    runs = vc.load_runs()
    say(f"# Audit, {vc.utc()} UTC")
    say(f"addendum: SHA-256 {sha}; modified {at['mtime']}, changed {at['ctime']}")
    check("the addendum's SHA-256 is the one the task text names", sha == vc.ADDENDUM_SHA)
    check("the addendum was written once (modification time = change time)", abs(at["mtime_s"] - at["ctime_s"]) < 0.01, f"{at['mtime']} / {at['ctime']}")
    check("260 records", len(runs) == 260, str(len(runs)))
    check("every record carries the addendum's SHA-256", all(r.get("addendum_sha256") == sha for r in runs.values()), str(Counter(r.get("addendum_sha256", "none")[:12] for r in runs.values())))

    # ---- the plan, typed again, against the plan block
    few = {n: r for n, r in runs.items() if r.get("stage") == "few_labels_equal"}
    zero = {n: r for n, r in runs.items() if r.get("stage") == "zero_shot_equal"}
    check("243 trainings and 17 readings before any label", (len(few), len(zero)) == (243, 17), f"{len(few)} / {len(zero)}")
    mine: list[tuple] = []  # the cells of the addendum's section 3, typed from its table
    octa_first = ["scratch", "nullcurves", "kreitner", "g1lumen_units_inner", "g1_units_inner"]
    octa_second = ["nullcurves_t2", "kreitner_t2", "g1lumen_units_inner_t2", "g1_units_inner_t2"]
    blocks_mine: list[tuple[str, list[tuple]]] = []
    for k in (1, 5, 20):
        blocks_mine.append((f"a{k}", [(v, "octa500_3m", k, d, i) for d in vc.DRAWS for i in octa_first for v in ("fast", "slow")]))
    for k in (1, 5, 20):
        blocks_mine.append((f"b{k}", [(v, "octa500_3m", k, d, i) for d in vc.DRAWS for i in octa_second for v in ("fast", "slow")]))
    for k in (1, 5, 20):
        blocks_mine.append((f"c{k}", [(v, "octa500_3m", k, d, "kreitnerstroke") for d in vc.DRAWS for v in ("fast", "slow")]))
    d_starts = {"rose1_svc": ["nullcurves", "kreitner", "g1s_units_svc", "r2_units_all_svc"], "giarratano": ["nullcurves", "kreitner", "g1_units_svc", "g1_sprouts_svc"]}
    for t in ("rose1_svc", "giarratano"):
        blocks_mine.append((f"d5 {t}", [(v, t, 5, d, i) for d in vc.DRAWS for i in ["scratch"] + d_starts[t] for v in ("fast", "slow")]))
    for t in ("rose1_svc", "giarratano"):
        blocks_mine.append((f"d1s {t}", [("slow", t, 1, d, "scratch") for d in vc.DRAWS]))
    for t in ("rose1_svc", "giarratano"):
        blocks_mine.append((f"d1p {t}", [("slow", t, 1, d, i) for d in vc.DRAWS for i in d_starts[t]]))
    for _, cells in blocks_mine:
        mine += cells
    check("the plan as I typed it from the addendum's section 3 has 270 trainings, each cell once", len(mine) == 270 and len(set(mine)) == 270, str(len(mine)))
    plan_cells = set()
    plan_blocks: list[tuple[str, list[tuple], str]] = []
    for b in plan["blocks"]:
        if b.get("kind") == "zero":
            plan_blocks.append((b["name"], [("zero", b["test"], 0, None, i) for i in b["inits"]], "zero"))
            continue
        cells = [(v, b["test"], b["k"], d, i) for d in plan["draws"] for v, i in b["cells"]]
        plan_blocks.append((b["name"], cells, "few"))
        plan_cells |= set(cells)
    check("the plan block of the addendum holds exactly those 270 cells", plan_cells == set(mine), f"{len(plan_cells)} in the block; {len(plan_cells ^ set(mine))} differ")
    have = {(r["variant"], r["test_set"], r["k"], r["draw"], r["init"]) for r in few.values()}
    check("every training record is a cell of the plan, and no cell has two records", have <= set(mine) and len(have) == len(few), f"{len(have - set(mine))} outside the plan")
    missing = sorted(set(mine) - have)
    say(f"cells of the plan without a record: {len(missing)}: {Counter((c[0], c[1], c[2], 'scratch' if c[4] == 'scratch' else 'a start') for c in missing)}")
    doc["cells_without_a_record"] = [list(c) for c in missing]
    by_block = {}
    for name, cells in blocks_mine:
        n = sum(c in have for c in cells)
        by_block[name] = [n, len(cells)]
    doc["records_by_block"] = by_block
    say("records by block (have, planned): " + json.dumps(by_block))
    check("every block is whole or has no record at all (a cut never leaves a block or a draw half done)", all(n in (0, m) for n, m in by_block.values()))
    check("the blocks without a record are the LAST ones of the order (d1s giarratano, d1p rose1_svc, d1p giarratano)",
          [n for n, (a, b) in by_block.items() if a == 0] == ["d1s giarratano", "d1p rose1_svc", "d1p giarratano"])

    # ---- per record
    val = vc.SPLIT
    probs: Counter = Counter()
    code_versions: Counter = Counter()
    now_code = {"few_equal": {f: vc.sha256(vc.BUILD / "code" / f) for f in ("fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py")},
                "harness": {f: vc.sha256(vc.EVAL / "code" / f) for f in ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py")}}
    add_time = at["mtime_s"]
    first_start = min(ts(r["started_utc"]) for r in runs.values())
    spans = []
    for name, r in sorted(few.items()):
        v, t, k, d, i = r["variant"], r["test_set"], r["k"], r["draw"], r["init"]
        code_versions[json.dumps(r["code_sha256"], sort_keys=True)] += 1

        def bad(what: str) -> None:
            probs[what] += 1

        if name != f"fewequal__{v}__{t}__unet__k{k}__d{d}__{i}":
            bad("name")
        if r["lr"] != vc.RATE[v]:
            bad("rate is not the variant's")
        if r["steps"] != vc.STEPS[k] or r.get("steps_factor") != 1 or len(r["losses"]) != vc.STEPS[k]:
            bad("steps")
        if r["seed"] != 100 + d or r["threads"] != 1 or r["crop"] != 64 or r["batch"] != 4 or r["net"] != "unet" or r["parameters"] != 118305:
            bad("seed, threads, window, batch, network")
        ids = vc.my_draw(t, k, d)
        want_sids = [("train_" + x if t == "rose1_svc" else x) for x in ids]
        if r["train_ids"] != ids or r["trained_on"] != want_sids or r["n_train"] != k or r["n_select"] != k:
            bad("the k images are not my draw")
        if not set(r["trained_on"]) <= set(val[t]["train"]) or set(r["trained_on"]) & (set(val[t]["val"]) | set(val[t]["test"])):
            bad("a trained image is not of the training part")
        if plan["draw_ids"][t][str(k)][d] != ids:
            bad("the plan block's draw is not my draw")
        for rows, what in ((r["per_image"], "rows"), (r["wider_grid"]["per_image"], "wider rows"), (r["output_check"]["per_image"], "output check")):
            if [x["sid"] for x in rows] != val[t]["val"]:
                bad(f"scored images ({what}) are not exactly the validation part in its order")
        if r["scored_ids"] != val[t]["val"] or r["n_test"] != len(val[t]["val"]):
            bad("scored_ids")
        if i == "scratch":
            if r["init_weights"] is not None:
                bad("scratch with a saved network")
        else:
            w = r["init_weights"] or {}
            tag, seed, training = vc.STARTS[t][i]
            if (w.get("file") != str(vc.weights_file(t, i)) or w.get("sha256") != plan["starts"][t][i]["sha256"] or w.get("pretraining_seed") != seed or w.get("tag") != tag
                    or w.get("training") != training):
                bad("the saved network is not the one the plan names")
        if r.get("fine_tuned_weights_kept") is not False or r.get("data_source") != "real" or r.get("strict") is not True:
            bad("weights kept, or not the real strict folder")
        if r["threshold"] not in vc.GRID or r["wider_grid"]["threshold"] not in vc.WIDE:
            bad("threshold not of its grid")
        if r["wider_grid"]["select_score"] < r["select_score"] - vc.TIE - 1e-12:
            bad("the wider grid loses more than the tie on the k images")
        if abs(vc.rows_mean(r["per_image"]) - r["summary"]["dice"]["mean"]) > 1e-12:
            bad("summary is not the mean of the rows")
        if abs(sum(r["losses"][:20]) / 20 - r["loss_first"]) > 1e-6 or abs(sum(r["losses"][-50:]) / 50 - r["loss_last"]) > 1e-6:
            bad("losses")
        if r.get("curve") != [] or r.get("select_on") != "the k training images":
            bad("curve or select_on")
        if ts(r["started_utc"]) < add_time - 1:
            bad("started before the addendum")
        spans.append((ts(r["started_utc"]), ts(r["ended_utc"]), name))
    for name, r in sorted(zero.items()):
        t, i = r["test_set"], r["init"]
        code_versions[json.dumps(r["code_sha256"], sort_keys=True)] += 1
        if [x["sid"] for x in r["per_image"]] != val[t]["val"] or r["scored_ids"] != val[t]["val"]:
            probs["zero: scored images"] += 1
        w = r["init_weights"] or {}
        if w.get("sha256") != plan["starts"][t][i]["sha256"] or w.get("file") != str(vc.weights_file(t, i)):
            probs["zero: saved network"] += 1
        if r["steps"] != 0 or r["trained_on"] != [] or r["threshold"] != plan["starts"][t][i]["zero_threshold"]:
            probs["zero: steps, trained_on or threshold"] += 1
        if r["largest_difference_to_that_record"] != 0.0:
            probs["zero: differs from its development record"] += 1
        if ts(r["started_utc"]) < add_time - 1:
            probs["zero: started before the addendum"] += 1
        spans.append((ts(r["started_utc"]), ts(r["ended_utc"]), name))
    check("per record (243 trainings: name, rate by the variant, steps, seed 100 + draw, one thread, window 64, batch 4, 118,305 parameters, the k images are my draw and of the training "
          "part, the scored images are exactly the validation part in its order on both grids and in the output check, the saved network is the plan's by file and SHA-256, "
          "nothing kept, thresholds of their grids, the wider grid never loses more than the tie on the k images, summary = mean of rows, losses; 17 readings: scored images, "
          "saved network, threshold, zero difference to the development record; all started after the addendum)", not probs, json.dumps(probs))
    check("one version of the code among the records, equal to the files as they are now (six of the stage, six of the harness)",
          len(code_versions) == 1 and json.loads(next(iter(code_versions))) == now_code, f"{len(code_versions)} versions")
    first_rec = json.loads((vc.FIRST / "runs" / "fewdev__octa500_3m__unet__k1__d0__scratch.json").read_text())
    h1 = first_rec["code_sha256"].get("harness") if isinstance(first_rec.get("code_sha256"), dict) else None
    check("the harness files are those the first test's records name", h1 == now_code["harness"], "" if h1 == now_code["harness"] else str(h1)[:200])
    spans.sort()
    overlaps = [(a[2], b[2]) for a, b in zip(spans, spans[1:]) if b[0] < a[1] - 0.5]
    check("no two records overlap in time (started / ended)", not overlaps, str(overlaps[:3]))
    first_name = spans[0][2]
    say(f"first record started {vc.utc('%H:%M:%S') if False else time.strftime('%H:%M:%S', time.gmtime(first_start))} UTC ({first_name}); the addendum was written {at['mtime']}: "
        f"{first_start - add_time:.0f} s before; last record ended {time.strftime('%H:%M:%S', time.gmtime(max(s[1] for s in spans)))} UTC")
    doc["first_record"] = {"name": first_name, "started_s_after_the_addendum": first_start - add_time}
    check("the first record of the experiment started after the addendum was written", first_start > add_time)

    # ---- saved networks: file now against the plan; nothing new in eval/weights
    wsha = {}
    for t in vc.TESTS:
        for i in vc.STARTS[t]:
            p = vc.weights_file(t, i)
            wsha[f"{t}|{i}"] = (vc.sha256(p) == plan["starts"][t][i]["sha256"], stat_times(p)["mtime"])
    check("the 17 saved networks are, now, the files the addendum names (SHA-256)", all(v[0] for v in wsha.values()))
    newest = max(os.stat(p).st_mtime for p in vc.WEIGHTS.iterdir())
    n_weights = sum(1 for _ in vc.WEIGHTS.iterdir())
    doc["weights_folder"] = {"files": n_weights, "newest": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(newest))}
    check("nothing in eval/weights is newer than the addendum (no network was written there by this experiment)", newest < add_time, doc["weights_folder"]["newest"])
    say("saved networks of the second trainings (file time): " + json.dumps({k: v[1] for k, v in wsha.items() if k.endswith("_t2")}))

    # ---- the second trainings: made of simulated pictures alone, with the harness's constants and another seed (development records only)
    prov = {}
    for t in vc.TESTS:
        for i, (tag, seed, training) in vc.STARTS[t].items():
            p = vc.RUNS_DEV / f"dev__sim__{tag}__{t}__unet__s{seed}.json"
            rec = json.loads(p.read_text())
            wt = os.stat(vc.weights_file(t, i)).st_mtime
            written = rec.get("written")
            prov[f"{t}|{i}"] = {"record": p.name, "stage": rec.get("stage"), "train_source": rec.get("train_source"), "steps": rec.get("steps"), "lr": rec.get("lr"), "seed": rec.get("seed"),
                                "n_train": rec.get("n_train"), "n_select": rec.get("n_select"), "select_on": rec.get("select_on"), "weights_from_run": rec.get("weights_from_run"),
                                "sim_tag": rec.get("sim_tag"), "sim_fingerprint": (rec.get("sim_fingerprint") or "")[:16], "sim_folder": rec.get("sim_folder"),
                                "record_written": written, "weights_file_time": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(wt)), "train_time_s": rec.get("train_time_s"),
                                "train_time_of_that_run_s": rec.get("train_time_of_that_run_s"), "crop": rec.get("crop"), "batch": rec.get("batch"), "threads": rec.get("threads"),
                                "trained_with_threads": rec.get("trained_with_threads")}
    doc["provenance_of_the_saved_networks"] = prov
    ok_prov = all(v["steps"] == 2000 and v["lr"] == 0.002 and v["seed"] == vc.STARTS[k.split("|")[0]][k.split("|")[1]][1] and "no real label" in (v["train_source"] or "")
                  and v["select_on"] == "simulated validation part" for k, v in prov.items())
    check("by its development record every one of the 17 saved networks is of a run on a simulated set alone ('no real label'), 2,000 steps at 0.002, threshold on simulated "
          "validation pictures, with the seed the plan names (0 for a first training, 1 for a second)", ok_prov)
    same_set = {}
    for t in ("octa500_3m",):
        for s, members in vc.SETS[t].items():
            if len(members) == 2:
                a, b = prov[f"{t}|{members[0]}"], prov[f"{t}|{members[1]}"]
                same_set[s] = {"same fingerprint of the simulated set": a["sim_fingerprint"] == b["sim_fingerprint"] and bool(a["sim_fingerprint"]), "same folder": a["sim_folder"] == b["sim_folder"],
                               "n_train": [a["n_train"], b["n_train"]], "seeds": [a["seed"], b["seed"]], "fingerprints": [a["sim_fingerprint"], b["sim_fingerprint"]]}
    doc["two_trainings_same_set"] = same_set
    check("the two trainings of each of the four OCTA-500 sets were made from the same simulated set (same folder, same number of pictures; same fingerprint where both records carry one)",
          all(v["same folder"] and v["n_train"][0] == v["n_train"][1] and v["seeds"] == [0, 1] for v in same_set.values()), json.dumps(same_set))
    say("provenance of the second trainings: " + json.dumps({k: {x: v[x] for x in ("stage", "steps", "lr", "seed", "weights_from_run", "record_written", "weights_file_time")} for k, v in prov.items() if k.endswith("_t2")}))

    # ---- the readings before any label against the development records and against the first test's readings
    zprob = []
    for name, r in sorted(zero.items()):
        t, i = r["test_set"], r["init"]
        tag, seed, _ = vc.STARTS[t][i]
        dev = json.loads((vc.RUNS_DEV / f"dev__sim__{tag}__{t}__unet__s{seed}.json").read_text())
        rows = {x["sid"]: x["dice"] for x in dev["per_image"]}
        worst = max(abs(x["dice"] - rows[x["sid"]]) for x in r["per_image"])
        first = vc.FIRST / "runs" / f"fewdev__zero__{t}__unet__{i}.json"
        same_first = None
        if first.exists():
            f = json.loads(first.read_text())
            same_first = [x["dice"] for x in f["per_image"]] == [x["dice"] for x in r["per_image"]] and f["threshold"] == r["threshold"]
        if worst != 0.0 or dev["threshold"] != r["threshold"] or same_first is False:
            zprob.append((name, worst, same_first))
    check("the 17 readings before any label give the validation rows of the networks' own development records again (largest difference 0), and the 12 of first trainings are the "
          "first test's readings", not zprob, str(zprob[:3]))

    # ---- the cells that the first test also holds
    skip = {"name", "written", "written_utc", "started_utc", "ended_utc", "wall_s", "train_time_s", "eval_time_s", "load_average", "addendum", "addendum_sha256", "code_sha256", "stage",
            "variant", "steps_factor", "steps_of_the_first_test", "losses", "loss_by_twentieth", "init_weights", "strict"}
    same, differ, compared_fields = Counter(), [], set()
    for name, r in sorted(few.items()):
        v, t, k, d, i = r["variant"], r["test_set"], r["k"], r["draw"], r["init"]
        is_first = (v == "fast" and i == "scratch") or (v == "slow" and i != "scratch" and vc.STARTS[t][i][2] == 1 and i != "kreitnerstroke")
        if not is_first:
            continue
        p = vc.FIRST / "runs" / f"fewdev__{t}__unet__k{k}__d{d}__{i}.json"
        if not p.exists():
            differ.append((name, "the first test has no such record"))
            continue
        f = json.loads(p.read_text())
        keys = (set(r) | set(f)) - skip
        compared_fields |= keys
        bad = [key for key in sorted(keys) if r.get(key) != f.get(key)]
        w_same = (r["init_weights"] or {}).get("sha256") == (f.get("init_weights") or {}).get("sha256")
        if bad or not w_same:
            differ.append((name, bad[:6]))
        else:
            same[t] += 1
    doc["first_test_cells_again"] = {"identical": dict(same), "differ": differ, "fields_compared": sorted(compared_fields)}
    check("the cells that the first test also holds are its records again, field for field (OCTA-500 45, ROSE-1 superficial 15, Giarratano 15)",
          dict(same) == {"octa500_3m": 45, "rose1_svc": 15, "giarratano": 15} and not differ, f"{dict(same)}; differ: {differ[:3]}; {len(compared_fields)} fields compared")

    # ---- the queue: one job at a time, the budget rule replayed
    rows = [json.loads(line) for line in (vc.BUILD / "logs" / "queue_jobs.jsonl").read_text().splitlines()]
    kinds = Counter(r["kind"] for r in rows)
    jobs = [r for r in rows if r["kind"] not in ("tables", "compare")]
    spent = sum(r["wall_s"] for r in jobs)
    doc["queue"] = {"rows": len(rows), "kinds": dict(kinds), "job_seconds": spent, "job_minutes": spent / 60.0, "failed": sum(1 for r in rows if r.get("ok") is False),
                    "gave_way": kinds.get("gave_way", 0), "busy": kinds.get("busy", 0),
                    "seen_beside": sum(1 for r in rows if r.get("other_pytorch_processes_seen_beside_it"))}
    say(f"queue's job list: {dict(kinds)}; {spent:.1f} s = {spent / 60.0:.2f} min of jobs; failed {doc['queue']['failed']}; gave way {doc['queue']['gave_way']}; "
        f"jobs beside which another PyTorch process was seen: {doc['queue']['seen_beside']}")
    check("no job failed, none gave way, none was busy, and beside none of them another process with PyTorch was seen", doc["queue"]["failed"] == 0 and doc["queue"]["gave_way"] == 0
          and doc["queue"]["busy"] == 0 and doc["queue"]["seen_beside"] == 0)
    few_jobs = [r for r in rows if r["kind"] == "few"]
    check("each of the 243 trainings was run once by the queue", len(few_jobs) == 243 and len({r["id"] for r in few_jobs}) == 243 and all(r.get("ok") for r in few_jobs))
    # the order of the jobs is the order of the plan
    order_plan = []
    for cells_v in plan["planted"]:
        order_plan.append(f"{cells_v[0]}__{cells_v[1]}__unet__k{cells_v[2]}__d{cells_v[3]}__{cells_v[4]}")
    for name, cells, kind in plan_blocks:
        if kind == "few":
            for c in cells:
                jid = f"{c[0]}__{c[1]}__unet__k{c[2]}__d{c[3]}__{c[4]}"
                if jid not in order_plan:
                    order_plan.append(jid)
    order_run = [r["id"] for r in few_jobs]
    check("the trainings ran in the order of the plan block (planted cells first, then block by block, draw by draw)", order_run == order_plan[:len(order_run)])
    # replay of the budget rule: before the first job of a block, spent so far + planned seconds of the block against 180 min
    planned_s = {int(k): v for k, v in plan["planned_seconds"].items()}
    budget = 60.0 * plan["budget_minutes"]
    t_end = {r["id"]: r for r in rows if r["kind"] in ("few", "zero", "tests")}
    replay = []
    cum = 0.0
    seq = [r for r in rows if r["kind"] not in ("tables", "compare")]
    pos = 0
    block_of_job = {}
    for name, cells, kind in plan_blocks:
        for c in cells:
            block_of_job[f"{c[0]}__{c[1]}__unet__k{c[2]}__d{c[3]}__{c[4]}"] = name
    planted_ids = set(order_plan[:3])
    decided = {}
    spent_before = {}
    cum = 0.0
    for r in seq:
        b = r["block"]
        if b not in spent_before and b not in ("planted", "planted tests"):
            spent_before[b] = cum
        cum += r["wall_s"]
    verdicts = []
    for name, cells, kind in plan_blocks:
        cost = sum(planned_s[c[2]] for c in cells) if kind == "few" else planned_s[0]
        if name in spent_before:
            s = spent_before[name]
            verdicts.append({"block": name, "spent_before_min": s / 60.0, "planned_min": cost / 60.0, "sum_min": (s + cost) / 60.0, "ran": True, "fits": s + cost <= budget})
        else:
            verdicts.append({"block": name, "spent_before_min": cum / 60.0, "planned_min": cost / 60.0, "sum_min": (cum + cost) / 60.0, "ran": False, "fits": cum + cost <= budget})
    doc["budget_replay"] = verdicts
    for v in verdicts:
        say(f"  block {v['block'][:58]:58s} spent before {v['spent_before_min']:7.2f} min + planned {v['planned_min']:5.2f} = {v['sum_min']:7.2f}  ran {v['ran']}  fits the budget {v['fits']}")
    first_not = next((n for n, v in enumerate(verdicts) if not v["ran"]), None)
    check("the budget rule, replayed from the queue's job list: every block that ran fitted (spent so far + its planned minutes <= 180) when it began; the first block that did not "
          "run did not fit; no block after it ran", all(v["fits"] for v in verdicts if v["ran"]) and first_not is not None and not verdicts[first_not]["fits"]
          and not any(v["ran"] for v in verdicts[first_not:]), "")
    planned_total = sum(v["planned_min"] for v in verdicts) + 3 * planned_s[1] / 60.0 * 0  # the planted cells are cells of a1 and a5
    doc["planned_minutes_of_the_blocks"] = planned_total
    say(f"planned minutes of all blocks: {planned_total:.1f}; minutes of jobs spent: {spent / 60.0:.2f}")
    walls = {k: [r["wall_s"] for r in few_jobs if r["k"] == k] for k in (1, 5, 20)}
    doc["job_seconds_by_k"] = {str(k): [min(v), sum(v) / len(v), max(v)] for k, v in walls.items()}
    say("wall seconds of a training (min, mean, max) by k: " + json.dumps(doc["job_seconds_by_k"]) + f"; planned {planned_s}")

    # ---- the planted tests
    tests = json.loads((vc.BUILD / "tests_out" / "results.json").read_text())
    secs = tests.get("sections", {})
    doc["planted_tests"] = {s: {"checks": len(v["checks"]), "hold": sum(c["holds"] for c in v["checks"]), "ended_utc": v.get("ended_utc"), "addendum": (v.get("addendum_sha256") or "")[:12],
                                "code_is_the_records": v.get("code_sha256") == now_code} for s, v in secs.items()}
    say("the colleague's planted tests (tests_out/results.json): " + json.dumps(doc["planted_tests"]))

    doc["n_checks"], doc["n_hold"] = len(doc["checks"]), sum(c["holds"] for c in doc["checks"])
    say(f"{doc['n_hold']} of {doc['n_checks']} checks hold")
    (vc.OUT / "audit.json").write_text(json.dumps(doc, indent=1))
    (vc.OUT / "audit.txt").write_text("\n".join(out_lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
