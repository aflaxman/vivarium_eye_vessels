"""E35, the answer stage, step 1: THE RECORDS, held against the plan block of the addendum. No score is printed.

    /opt/vev/bin/python -I -B an_records.py

It imports nothing of the build's code. It reads the addendum's plan block as plain JSON, forms the names of the records
that the plan asks for by the rule of the addendum's sections 2.1 and 2.3, and then holds every record against the plan:
its name, the addendum's SHA-256, the SHA-256 of the fourteen code files a record carries (against the files as they lie
now and against the list made at the end of the build), the network and its parameter count, the draw's images, the ten
scored eyes, steps, rate, seed, the start file and its SHA-256, the length and finiteness of the losses, the made-again
comparison, the check of the kept counts, and that no cell kept a network. It prints structural facts and writes them to
records_check.json; it prints NO Dice and no threshold.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

EVAL = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval")
BUILD = EVAL / "larger" / "build"
RUNS = BUILD / "runs"
HERE = Path(__file__).resolve().parent
ADDENDUM_SHA = "57f770944a18e30c2d8f92f94cb9c12a718804e15a4ca3db566fe05d07c2c927"
GUARD_SHA = "b35c036aaeb1206f73e45a917bd506f3bcd95fd7710e908c75aaf9af94c8334a"

problems: list[str] = []
facts: dict = {}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bad(text: str) -> None:
    problems.append(text)
    print("  PROBLEM:", text)


def main() -> int:
    text = (BUILD / "addendum.md").read_text()
    facts["addendum_sha256_now"] = hashlib.sha256(text.encode()).hexdigest()
    if facts["addendum_sha256_now"] != ADDENDUM_SHA:
        bad("the addendum as it lies has another SHA-256")
    plan = json.loads(re.search(r"<!-- PLAN-JSON-BEGIN -->\s*```json\s*(.*?)```\s*<!-- PLAN-JSON-END -->", text, re.S).group(1))
    test = "octa500_3m"
    nets = plan["nets"]

    # ---- the records the plan asks for
    expected: dict[str, dict] = {}
    for block in plan["blocks"]:
        g = block["group"]
        if block.get("kind") == "gate":
            for j in block["jobs"]:
                if j["kind"] == "few":
                    name = f"larger__{j['variant']}__{test}__{j['net']}__k5__d{j['draw']}__{j['init']}"
                    expected.setdefault(name, dict(kind="few", net=j["net"], variant=j["variant"], draw=j["draw"], init=j["init"], blocks=[]))["blocks"].append(g)
                else:
                    name = f"larger__precheck__{j['set']}__{test}__{j['net']}__s{j['seed']}"
                    expected[name] = dict(kind="precheck", net=j["net"], set=j["set"], seed=j["seed"], blocks=[g])
        elif block.get("kind") == "pre":
            for s, seed, net in block["jobs"]:
                expected[f"larger__pre__{s}__{test}__{net}__s{seed}"] = dict(kind="pre", net=net, set=s, seed=seed, blocks=[g])
        elif block.get("kind") == "zero":
            for net in block["nets"]:
                for init in block["inits"]:
                    expected[f"larger__zero__{test}__{net}__{init}"] = dict(kind="zero", net=net, init=init, blocks=[g])
        else:
            for d in block["draws"]:
                for net in block["nets"]:
                    for variant, init in block["cells"]:
                        name = f"larger__{variant}__{test}__{net}__k5__d{d}__{init}"
                        expected.setdefault(name, dict(kind="few", net=net, variant=variant, draw=d, init=init, blocks=[]))["blocks"].append(g)
    kinds = {}
    for e in expected.values():
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    facts["records_the_plan_asks_for"] = dict(total=len(expected), by_kind=kinds)
    print(f"the plan asks for {len(expected)} records: {kinds}")
    twice = sorted(n for n, e in expected.items() if len(e["blocks"]) > 1)
    print(f"  cells that stand in two blocks (trained once, in the gate): {twice}")
    facts["cells_in_two_blocks"] = twice

    on_disk = sorted(p.name[:-5] for p in RUNS.iterdir() if p.name.endswith(".json"))
    other = sorted(p.name for p in RUNS.iterdir() if not p.name.endswith(".json"))
    missing = sorted(set(expected) - set(on_disk))
    extra = sorted(set(on_disk) - set(expected))
    facts.update(files_in_runs=len(on_disk) + len(other), json_in_runs=len(on_disk), not_json_in_runs=other, missing=missing, extra=extra)
    print(f"runs/ holds {len(on_disk)} JSON files and {len(other)} other files; missing {missing}; not in the plan {extra}")
    if missing:
        bad(f"records missing: {missing}")
    if extra:
        bad(f"records the plan does not ask for: {extra}")
    if other:
        bad(f"files in runs/ that are no record: {other}")

    # ---- the code files as they lie, and the list at the end of the build
    listed = {}
    for line in (BUILD / "logs" / "code_sha256_at_the_end_of_the_build.txt").read_text().splitlines():
        h, name = line.split()
        listed[name.split("/")[-1]] = h
    code_now = {p.name: sha(p) for p in sorted((BUILD / "code").glob("*.py")) + sorted((BUILD / "code").glob("*.sh"))}
    facts["code_files_as_listed_at_the_end_of_the_build"] = sum(code_now.get(k) == v for k, v in listed.items()), len(listed)
    if code_now != listed:
        bad("a file of build/code differs from the list at the end of the build")
    if code_now["fd_guards.py"] != GUARD_SHA:
        bad("fd_guards.py is not the first test's guard")
    facts["lg_tables_sha256"] = code_now["lg_tables.py"]
    harness_now = {}

    # ---- every record
    recs = {n: json.loads((RUNS / f"{n}.json").read_text()) for n in on_disk}
    code_sets: dict[str, int] = {}
    file_sha: dict[str, str] = {}

    def file_hash(path: str) -> str:
        if path not in file_sha:
            file_sha[path] = sha(Path(path)) if Path(path).exists() else "MISSING"
        return file_sha[path]

    n_addendum = 0
    for name, r in recs.items():
        e = expected.get(name)
        if e is None:
            continue
        if r.get("name") != name.replace("larger__", "", 1) and r.get("name") != name:
            bad(f"{name}: the record's own name is {r.get('name')!r}")
        if r.get("addendum_sha256") == ADDENDUM_SHA:
            n_addendum += 1
        else:
            bad(f"{name}: addendum SHA-256 {r.get('addendum_sha256')}")
        cs = r.get("code_sha256") or {}
        key = json.dumps(cs, sort_keys=True)
        code_sets[key] = code_sets.get(key, 0) + 1
        for fname, h in (cs.get("larger") or {}).items():
            if code_now.get(fname) != h:
                bad(f"{name}: code file {fname} of the build is another now")
        for fname, h in (cs.get("harness") or {}).items():
            if fname not in harness_now:
                harness_now[fname] = sha(EVAL / "code" / fname)
            if harness_now[fname] != h:
                bad(f"{name}: harness file {fname} is another now")
        if sorted(cs.get("larger", {})) != sorted(["fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py", "lg_counts.py"]):
            bad(f"{name}: the build's hashed files are {sorted(cs.get('larger', {}))}")
        if sorted(cs.get("harness", {})) != sorted(["train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py", "simset.py"]):
            bad(f"{name}: the harness's hashed files are {sorted(cs.get('harness', {}))}")
        if r.get("net") != e["net"] or r.get("parameters") != nets[e["net"]]["parameters"] or r.get("net_channels") != nets[e["net"]]["channels"]:
            bad(f"{name}: network {r.get('net')} {r.get('parameters')} {r.get('net_channels')}")
        if r.get("test_set") != test or r.get("primary") != "dice":
            bad(f"{name}: test {r.get('test_set')} {r.get('primary')}")
        if [str(x) for x in r.get("scored_ids", [])] != plan["scored_ids"][test] or [str(x["sid"]) for x in r.get("per_image", [])] != plan["scored_ids"][test] or r.get("n_test") != 10:
            bad(f"{name}: the scored eyes are not the ten validation eyes in their order")
        if r.get("threads") != 1 or r.get("strict") is not True:
            bad(f"{name}: threads {r.get('threads')} strict {r.get('strict')}")
        if (r.get("output_check") or {}).get("ceiling") not in (False, True):
            bad(f"{name}: no output check")

        if e["kind"] == "few":
            v = plan["variants"][e["variant"]]
            steps = plan["steps"]["5"] * v["steps_factor"]
            d = e["draw"]
            want = dict(k=5, draw=d, variant=e["variant"], steps=steps, batch=plan["batch"], crop=plan["window_px"], seed=plan["seed_base"] + d,
                        lr=v["lr_scratch"], n_train=5, steps_factor=v["steps_factor"])
            for k, w in want.items():
                if r.get(k) != w:
                    bad(f"{name}: {k} is {r.get(k)!r}, the plan has {w!r}")
            ids = plan["draw_ids"][test]["5"][d]
            if [str(x) for x in r.get("train_ids", [])] != ids or [str(x) for x in r.get("trained_on", [])] != ids:
                bad(f"{name}: the labelled images are {r.get('train_ids')}")
            if len(r.get("losses", [])) != steps or not all(isinstance(x, float) and math.isfinite(x) for x in r["losses"]) or r.get("loss_not_finite") is not False:
                bad(f"{name}: losses {len(r.get('losses', []))}, not finite {r.get('loss_not_finite')}")
            if r.get("fine_tuned_weights_kept") is not False:
                bad(f"{name}: fine_tuned_weights_kept is {r.get('fine_tuned_weights_kept')!r}")
            if "weights" in r:
                bad(f"{name}: the record of a cell names a kept network")
            init, iw, ini = e["init"], r.get("init_weights"), r.get("initialisation") or {}
            if r.get("init") != init:
                bad(f"{name}: init {r.get('init')!r}")
            if init == "scratch":
                if iw is not None or ini.get("file_sha256") is not None or ini.get("seed") != 100 + d:
                    bad(f"{name}: a from-scratch cell with a start file or another seed: {ini}")
            elif init in ("scratch_b", "scratch_as_file"):
                u = plan["untrained"][e["net"]][init][str(d)]
                if not iw or iw.get("sha256") != u["sha256"] or iw.get("file") != u["file"] or ini.get("file_sha256") != u["sha256"] or ini.get("seed") != u["seed"]:
                    bad(f"{name}: the untrained file is not the plan's: {iw and iw.get('sha256')} {ini}")
                elif file_hash(u["file"]) != u["sha256"]:
                    bad(f"{name}: the untrained file as it lies has another SHA-256")
            else:
                s = plan["starts"][test][e["net"]][init]
                if not iw or iw.get("set") != s["set"] or iw.get("pretraining_seed") != s["seed"] or iw.get("start") != init:
                    bad(f"{name}: start {iw}")
                elif s["origin"] == "saved":
                    if iw.get("sha256") != s["sha256"] or iw.get("file") != s["file"] or iw.get("record") != s["record"] or ini.get("file_sha256") != s["sha256"]:
                        bad(f"{name}: the saved start is not the plan's file")
                    elif file_hash(s["file"]) != s["sha256"]:
                        bad(f"{name}: the saved start as it lies has another SHA-256")
                else:
                    pre_name = f"larger__pre__{s['set']}__{test}__{e['net']}__s{s['seed']}"
                    pre = recs.get(pre_name)
                    if pre is None:
                        bad(f"{name}: its pre-training record {pre_name} is missing")
                    elif iw.get("sha256") != pre["weights"]["sha256"] or iw.get("file") != pre["weights"]["file"] or ini.get("file_sha256") != pre["weights"]["sha256"] or Path(iw.get("record", "")).name != pre_name + ".json":
                        bad(f"{name}: the start is not the network of {pre_name}")
                    elif file_hash(iw["file"]) != iw["sha256"]:
                        bad(f"{name}: the made start as it lies has another SHA-256")
            # the made-again comparison: small network, draws 0 to 2, fast and slow, scratch and the six saved starts
            held = e["net"] == plan["made_again"]["net"] and d in plan["made_again"]["draws"] and e["variant"] in plan["made_again"]["variants"] and init in plan["made_again"]["records"][test]
            ma = r.get("made_again")
            if held:
                m = plan["made_again"]["records"][test][init]
                earlier = f"{m['folder']}/{m['name'].format(variant=e['variant'], draw=d)}.json"
                if not ma or ma.get("found") is not True or ma.get("equal") is not True or ma.get("differ") != [] or len(ma.get("fields", [])) != 28 or ma.get("record") != earlier:
                    bad(f"{name}: made again: {ma and {k: ma[k] for k in ('found', 'equal', 'differ')}}")
                if "/eval/runs/" in (ma or {}).get("record", ""):
                    bad(f"{name}: the earlier record lies in eval/runs")
            elif ma is not None and init != "scratch_as_file":
                bad(f"{name}: a made-again comparison where the plan has none: {ma.get('record')}")
            ck = (r.get("counts") or {}).get("check") or {}
            c = r.get("counts") or {}
            if len(c.get("thresholds", [])) != 103 or len(c.get("scored", [])) != 10 or len(c.get("trained", [])) != 5:
                bad(f"{name}: counts of {len(c.get('thresholds', []))} thresholds, {len(c.get('scored', []))} scored, {len(c.get('trained', []))} trained")
            if not (ck.get("largest_difference_of_dice_to_the_record_at_its_threshold", 1) < 1e-9 and ck.get("largest_difference_of_dice_on_the_wider_grid", 1) < 1e-9):
                bad(f"{name}: the counts do not give the record's Dice again: {ck}")
        elif e["kind"] in ("pre", "precheck"):
            p = plan["pretraining"]
            s = plan["sim_sets"][e["set"]]
            want = dict(steps=p["steps"], lr=p["lr"], batch=p["batch"], crop=p["window_px"], seed=e["seed"], n_train=s["n_train"], n_select=s["n_select"],
                        sim_set=e["set"], sim_fingerprint=s["fingerprint"], sim_folder=s["folder"], sim_policy="large")
            for k, w in want.items():
                if r.get(k) != w:
                    bad(f"{name}: {k} is {r.get(k)!r}, the plan has {w!r}")
            if len(r.get("losses", [])) != p["steps"] or not all(math.isfinite(x) for x in r["losses"]) or r.get("loss_not_finite") is not False:
                bad(f"{name}: losses")
            w = r.get("weights") or {}
            if not w or file_hash(w.get("file", "")) != w.get("sha256") or Path(w["file"]).name != name + ".pt" or Path(w["file"]).parent != BUILD / "weights":
                bad(f"{name}: its network is not the file its record names: {w.get('file')}")
            if r.get("train_ids") != [] or "simulated" not in str(w.get("trained_on", "")):
                bad(f"{name}: train_ids {r.get('train_ids')} trained_on {w.get('trained_on')!r}")
        else:  # zero
            s = plan["starts"][test][e["net"]][e["init"]]
            iw = r.get("init_weights") or {}
            if r.get("init") != e["init"] or iw.get("set") != s["set"] or iw.get("pretraining_seed") != s["seed"] or r.get("steps") != 0 or r.get("train_ids") != []:
                bad(f"{name}: reading with no label of another start, or trained: {r.get('init')} {r.get('steps')}")
            if s["origin"] == "saved":
                if iw.get("sha256") != s["sha256"] or iw.get("record") != s["record"] or file_hash(s["file"]) != s["sha256"]:
                    bad(f"{name}: not the saved network of the plan")
            else:
                pre = recs.get(f"larger__pre__{s['set']}__{test}__{e['net']}__s{s['seed']}")
                if pre is None or iw.get("sha256") != pre["weights"]["sha256"] or file_hash(iw["file"]) != iw["sha256"]:
                    bad(f"{name}: not the network its pre-training record names")
            if len(r.get("threshold_part_ids", [])) != 140 or not all(10301 <= int(x) <= 10440 for x in r["threshold_part_ids"]) or len(set(r["threshold_part_ids"])) != 140:
                bad(f"{name}: the threshold of the second reading is not from the 140 training eyes")
            if r.get("fine_tuned_weights_kept") is not False:
                bad(f"{name}: fine_tuned_weights_kept {r.get('fine_tuned_weights_kept')!r}")
            if "/eval/runs/" in str(iw.get("record", "")) or "/eval/runs/" in str(r.get("weights_from_run", "")):
                bad(f"{name}: a record of eval/runs is named")
    facts["records_with_the_addendum_sha256"] = n_addendum, len(recs)
    facts["distinct_sets_of_code_hashes_in_the_records"] = len(code_sets)
    facts["harness_files_as_in_the_records"] = harness_now
    print(f"{n_addendum} of {len(recs)} records carry the addendum's SHA-256 {ADDENDUM_SHA[:12]}...")
    print(f"the records carry {len(code_sets)} distinct set(s) of code hashes; 7 files of build/code and 7 of the harness; all as the files lie now: {not any('code file' in p or 'harness file' in p for p in problems)}")
    only = json.loads(next(iter(code_sets)))
    for grp in ("larger", "harness"):
        for k, v in sorted(only[grp].items()):
            print(f"    {grp:8s} {k:18s} {v}")
    facts["code_sha256_in_every_record"] = only

    # ---- what the records say apart from scores
    few = {n: r for n, r in recs.items() if expected.get(n, {}).get("kind") == "few"}
    made_again = [n for n, r in few.items() if r.get("made_again")]
    facts["cells"] = len(few)
    facts["cells_made_again_equal"] = sum(1 for n in made_again if few[n]["made_again"].get("equal") is True and few[n]["made_again"].get("found") is True), len(made_again)
    print(f"cells: {len(few)}; with a made-again comparison: {len(made_again)}, of them found and equal: {facts['cells_made_again_equal'][0]}")
    by = {}
    for n in made_again:
        by.setdefault(few[n]["made_again"].get("addendum_sha256_of_that_record", "?")[:12], []).append(n)
    for k, v in sorted(by.items()):
        print(f"    earlier records under the addendum {k}...: {len(v)}")
    ceilings = sorted(n for n, r in recs.items() if (r.get("output_check") or {}).get("ceiling"))
    ends = sorted(n for n, r in recs.items() if r.get("threshold_at_end_of_grid"))
    facts["records_with_a_ceiling"] = ceilings
    facts["records_with_the_threshold_at_an_end_of_the_grid"] = ends
    print(f"records with a ceiling by their own check: {ceilings}")
    print(f"records whose threshold lies at an end of the harness's grid: {ends}")
    kept = sorted(n for n, r in few.items() if r.get("fine_tuned_weights_kept") is not False)
    print(f"cells that say they kept a network trained on real labels: {kept}")
    # times
    t0 = min(r["started_utc"] for r in recs.values())
    t1 = max(r["ended_utc"] for r in recs.values())
    facts["first_start_and_last_end_utc"] = [t0, t1]
    print(f"first start {t0}, last end {t1} (UTC, from the records)")
    for kind in ("few", "pre", "precheck", "zero"):
        sub = [r for n, r in recs.items() if expected.get(n, {}).get("kind") == kind]
        by_net = {}
        for r in sub:
            by_net.setdefault((r["net"], r.get("variant")), []).append(r["wall_s"])
        for (net, variant), w in sorted(by_net.items()):
            print(f"    {kind:8s} {net:9s} {str(variant):9s} n = {len(w):3d}, wall seconds {min(w):6.0f} to {max(w):6.0f}, sum {sum(w) / 60.0:6.1f} min")
    loads = [r.get("load_average_at_start") for r in few.values() if r.get("load_average_at_start") is not None]
    facts["load_average_at_the_start_of_a_cell"] = [min(loads), max(loads)]
    print(f"load average at the start of a cell: {min(loads):.2f} to {max(loads):.2f}")

    # ---- the start files that were used, each by its SHA-256
    facts["start_files_hashed"] = len(file_sha)
    facts["start_files_missing_or_other"] = sorted(k for k, v in file_sha.items() if v == "MISSING")
    print(f"start and network files hashed: {len(file_sha)}; missing: {facts['start_files_missing_or_other']}")

    # ---- the queue's own job log
    rows = [json.loads(x) for x in (BUILD / "logs" / "queue_jobs.jsonl").read_text().splitlines()]
    facts["queue_job_lines"] = len(rows)
    facts["queue_job_lines_not_ok"] = [r.get("id") for r in rows if r.get("ok") is not True]
    keys = sorted({k for r in rows for k in r})
    print(f"logs/queue_jobs.jsonl: {len(rows)} lines, keys {keys}; lines that are not ok: {facts['queue_job_lines_not_ok']}")
    facts["problems"] = problems
    print(f"\nPROBLEMS: {len(problems)}")
    (HERE / "records_check.json").write_text(json.dumps(facts, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
