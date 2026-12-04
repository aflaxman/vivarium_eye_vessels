"""A SECOND COMPUTATION of the tables of the second few-label experiment, and an audit of its records. No PyTorch.

    python3 -I -B fr_check.py            writes ../check.json and prints what agrees and what does not

It shares no code with fr_tables.py, fd_tables.py or fd_plan.py: it reads the plan block out of addendum.md with a
parser of its own, lists the cells itself, reads the record files of this experiment and of the first test, and
writes the rule of the addendum out again:

    a cell reads up / down when the three per-draw differences have one sign, |mean| > their standard deviation
    (n - 1), |mean| >= the floor (0.010), and the same holds with the same sign on the wider threshold grid;
    otherwise nothing; fewer than three draws: incomplete.

Then it holds every score, paired difference and reading of results.json against its own. It also audits every
record (the addendum's SHA-256, the scored images, the trained images, steps, rate, seed and threads by the variant,
the saved network, the losses, no network kept, the code that ran), compares every `base` record with the first
test's record of the same cell field by field, and reads how the queue ran from its own log.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from pathlib import Path

BUILD = Path(__file__).resolve().parent.parent
FIRST = BUILD.parent.parent / "few_dev"
VAL = {"rose1_svc": [f"train_{i}" for i in range(26, 31)], "giarratano": [str(i) for i in range(22, 31)]}  # typed here a second time
TRAIN = {"rose1_svc": [f"{i:02d}" for i in range(1, 26)], "giarratano": [str(i) for i in range(1, 22)]}
FLOOR = 0.010


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def plan_of(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    text = raw.decode()
    a = text.index("```json", text.index("PLAN-JSON-BEGIN")) + len("```json")
    b = text.index("```", a)
    return json.loads(text[a:b]), hashlib.sha256(raw).hexdigest()


def rule(ds: list[float], dw: list[float], floor: float = FLOOR) -> str:
    if len(ds) < 3 or len(dw) < 3:
        return "incomplete"

    def one(d: list[float]) -> str:
        m = sum(d) / len(d)
        s = math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1))
        if (min(d) > 0 or max(d) < 0) and abs(m) > s and abs(m) >= floor:
            return "up" if m > 0 else "down"
        return "nothing"

    first = one(ds)
    return first if first == "nothing" or one(dw) == first else "nothing"


def main() -> int:
    plan, sha = plan_of(BUILD / "addendum.md")
    first_sha = hashlib.sha256((FIRST / "addendum.md").read_bytes()).hexdigest()
    notes: list[str] = []
    doc: dict = {"written_utc": utc(), "addendum_sha256": sha, "first_addendum_sha256": first_sha, "plan_names_the_first_addendum": plan["first_addendum_sha256"] == first_sha}
    # the cells, listed again
    cells = []
    for v, t, k, d, i in plan["planted"]:
        cells.append((v, t, k, d, i))
    for b in plan["blocks"]:
        for d in plan["draws"]:
            for v, i in b["cells"]:
                if (v, b["test"], b["k"], d, i) not in cells:
                    cells.append((v, b["test"], b["k"], d, i))
    want = {"base": (1, 0.002, 0.0003), "rate": (1, None, 0.002), "long": (4, 0.002, 0.0003), "slow": (1, 0.0003, None)}
    base_steps = {1: 500, 20: 1000}
    mine, audit_bad, codes = {}, [], set()
    files = sorted((BUILD / "runs").glob("fewrate__*.json"))
    for p in files:
        r = json.loads(p.read_text())
        key = (r.get("variant"), r.get("test_set"), r.get("k"), r.get("draw"), r.get("init"))
        why = []
        if key not in cells:
            why.append("not a cell of the plan")
        else:
            v, t, k, d, i = key
            factor, lr_s, lr_p = want[v]
            lr = lr_s if i == "scratch" else lr_p
            ids = plan["draw_ids"][t][str(k)][d]
            if p.name != f"fewrate__{v}__{t}__unet__k{k}__d{d}__{i}.json" or r.get("name") != p.stem:
                why.append("its name is not its cell's")
            if r.get("addendum_sha256") != sha:
                why.append("another addendum")
            if r.get("scored_ids") != VAL[t] or [x["sid"] for x in r["per_image"]] != VAL[t] or r.get("n_test") != len(VAL[t]):
                why.append("the scored images are not exactly the validation part")
            if r.get("train_ids") != ids or [s.split("_")[-1] for s in r.get("trained_on", [])] != ids or not set(ids) <= set(TRAIN[t]) or len(ids) != k:
                why.append("the trained images are not the draw, or not of the training part")
            if set(r.get("trained_on", [])) & set(r.get("scored_ids", [])):
                why.append("an image is both trained on and scored")
            if (r.get("steps"), r.get("lr"), r.get("seed"), r.get("threads"), r.get("crop"), r.get("batch"), r.get("net")) != (base_steps[k] * factor, lr, 100 + d, 1, 64, 4, "unet"):
                why.append(f"steps, rate, seed, threads, window, batch or network are not the variant's: {(r.get('steps'), r.get('lr'), r.get('seed'), r.get('threads'), r.get('crop'), r.get('batch'))}")
            if (i == "scratch") != (r.get("init_weights") is None) or (i != "scratch" and r["init_weights"]["sha256"] != plan["weights_sha256"][t][i]):
                why.append("the saved network is not the addendum's")
            if r.get("fine_tuned_weights_kept") is not False or r.get("strict") is not True or r.get("data_source") != "real":
                why.append("a network was kept, or the run was not strict, or not on the real sets")
            L = r.get("losses") or []
            if len(L) != r.get("steps") or abs(sum(L[-50:]) / 50 - r["loss_last"]) > 1e-6 or abs(sum(L[:20]) / 20 - r["loss_first"]) > 1e-6:
                why.append("the losses are not those of the run")
            if r["threshold"] not in [round(0.05 * n, 2) for n in range(1, 20)]:
                why.append("the threshold is not of the harness's grid")
        codes.add(json.dumps(r.get("code_sha256"), sort_keys=True))
        if why:
            audit_bad.append(f"{p.name}: {'; '.join(why)}")
        else:
            mine[key] = r
    doc["records"] = {"files": len(files), "sound": len(mine), "cells_of_the_plan": len(cells), "missing": [list(c) for c in cells if c not in mine], "not_sound": audit_bad,
                      "versions_of_the_code": len(codes)}
    first = {}
    for p in sorted((FIRST / "runs").glob("fewdev__*.json")):
        r = json.loads(p.read_text())
        if r.get("stage") == "few_labels_dev" and r.get("addendum_sha256") == first_sha and r["test_set"] in VAL and r["k"] in base_steps:
            first[(r["test_set"], r["k"], r["draw"], r["init"])] = r
    # the base cells against the first test's records, field by field
    same_fields = ("threshold", "select_score", "per_image", "summary", "loss_first", "loss_last", "steps", "lr", "seed", "crop", "batch", "train_ids", "trained_on", "scored_ids", "wider_grid", "output_check",
                   "threshold_at_end_of_grid", "n_train", "n_select", "n_test", "parameters", "primary", "init_weights", "net", "threads")
    base = []
    for key, r in sorted(mine.items(), key=lambda kv: str(kv[0])):
        if key[0] == "base":
            f = first.get(key[1:])
            differ = ["no such record in the first test"] if f is None else [x for x in same_fields if r.get(x) != f.get(x)]
            base.append({"cell": list(key), "identical": not differ, "fields_that_differ": differ})
    doc["base_cells"] = {"made": len(base), "identical_to_the_first_tests_record": sum(b["identical"] for b in base), "different": [b for b in base if not b["identical"]]}

    def val(r: dict, wide: bool = False) -> float:
        rows = r["wider_grid"]["per_image"] if wide else r["per_image"]
        return sum(x["dice"] for x in rows) / len(rows)  # the mean over the validation images, from the per-image scores

    # every difference of the tables, computed again
    tables = json.loads((BUILD / "results.json").read_text()) if (BUILD / "results.json").exists() else None
    compared = {"scores": 0, "scores_agree": 0, "differences": 0, "differences_agree": 0, "readings_agree": 0, "disagreements": []}
    mine_rows = []
    if tables is not None:
        for block in tables["blocks"]:
            t, k = block["test"], block["k"]

            def got(who: str, init: str) -> dict:
                if who == "first":
                    return {d: first[(t, k, d, init)] for d in plan["draws"] if (t, k, d, init) in first}  # noqa: B023
                return {d: mine[(who, t, k, d, init)] for d in plan["draws"] if (who, t, k, d, init) in mine}  # noqa: B023

            for row in block["scores"]:
                recs = got(row["who"], row["init"])
                vals = [val(recs[d]) for d in row["draws"]] if all(d in recs for d in row["draws"]) else None
                compared["scores"] += 1
                ok = vals is not None and len(vals) == len(row["per_draw"]) and all(abs(a - b) < 1e-9 for a, b in zip(vals, row["per_draw"])) and abs(sum(vals) / len(vals) - row["mean"]) < 1e-9
                compared["scores_agree"] += ok
                if not ok:
                    compared["disagreements"].append(f"score {t} k{k} {row['who']} {row['init']}")

            def again(kind: str, row: dict, a: dict, b: dict) -> None:
                both = [d for d in plan["draws"] if d in a and d in b]
                ds = [val(a[d]) - val(b[d]) for d in both]
                dw = [val(a[d], True) - val(b[d], True) for d in both]
                reading = rule(ds, dw)
                compared["differences"] += 1
                ok = len(ds) == len(row["per_draw"]) and all(abs(x - y) < 1e-9 for x, y in zip(ds, row["per_draw"])) and all(abs(x - y) < 1e-9 for x, y in zip(dw, row["per_draw_wide"]))
                compared["differences_agree"] += ok
                compared["readings_agree"] += reading == row["reading"]
                if not ok or reading != row["reading"]:
                    compared["disagreements"].append(f"{kind} {t} k{k} {row.get('variant')} {row.get('a', row.get('init'))}: mine {reading} {ds}, tables {row['reading']} {row['per_draw']}")  # noqa: B023
                mine_rows.append({"kind": kind, "test": t, "k": k, "variant": row.get("variant"), "a": row.get("a", row.get("init")), "b": row.get("b"), "per_draw": ds, "reading": reading})  # noqa: B023

            for row in block["to_scratch"]:
                v = row["variant"]
                a = got("first" if v in ("first", "equal_low_rate") else v, row["a"])
                b = got({"first": "first", "rate": "base", "long": "long", "equal_low_rate": "slow"}[v], "scratch")
                again("to_scratch", row, a, b)
            for row in block["effects"]:
                a = got(row["variant"], row["init"])
                b = got("base", "scratch") if row["init"] == "scratch" else got("first", row["init"])
                again("effect", row, a, b)
            for row in block["pairs"]:
                again("pair", row, got(row["variant"], row["a"]), got(row["variant"], row["b"]))
    doc["second_computation"] = {**compared, "tables_written_utc": None if tables is None else tables["written_utc"], "rows": mine_rows}
    # how the queue ran
    jobs = [json.loads(line) for line in (BUILD / "logs" / "queue_jobs.jsonl").read_text().splitlines()] if (BUILD / "logs" / "queue_jobs.jsonl").exists() else []
    runs = [j for j in jobs if j.get("kind") == "few"]
    log = (BUILD / "logs" / "queue.log").read_text().splitlines() if (BUILD / "logs" / "queue.log").exists() else []
    doc["queue"] = {"jobs_run": len(runs), "ok": sum(bool(j.get("ok")) for j in runs), "failed": [j["id"] for j in runs if not j.get("ok")], "gave_way": sum(j.get("kind") == "gave_way" for j in jobs),
                    "busy": sum(j.get("kind") == "busy" for j in jobs), "wall_minutes_of_the_jobs": round(sum(j["wall_s"] for j in runs) / 60.0, 1),
                    "jobs_with_another_pytorch_process_seen_beside": [j["id"] for j in runs if j.get("other_pytorch_processes_seen_beside_it")],
                    "started": [ln for ln in log if "queue started" in ln], "ended": [ln for ln in log if "queue ended" in ln], "waits": [ln for ln in log if " waited " in ln or "waiting before" in ln]}
    pts = [str(p) for ext in ("*.pt", "*.pth", "*.npy", "*.npz", "*.png", "*.tif", "*.bmp") for p in BUILD.rglob(ext)]
    doc["files_that_could_hold_a_network_or_a_picture"] = pts
    (BUILD / "check.json").write_text(json.dumps(doc, indent=1))
    rec, sc, q = doc["records"], doc["second_computation"], doc["queue"]
    print(f"{utc()} records: {rec['sound']} sound of {rec['files']} files; {rec['cells_of_the_plan']} cells in the plan, {len(rec['missing'])} without a record; not sound: {rec['not_sound']}; "
          f"versions of the code: {rec['versions_of_the_code']}")
    print(f"base cells: {doc['base_cells']['identical_to_the_first_tests_record']} of {doc['base_cells']['made']} are the first test's record again, field by field; different: {doc['base_cells']['different']}")
    print(f"second computation against results.json ({sc['tables_written_utc']}): scores {sc['scores_agree']} of {sc['scores']}; differences {sc['differences_agree']} of {sc['differences']}; "
          f"readings {sc['readings_agree']} of {sc['differences']}; disagreements: {sc['disagreements']}")
    print(f"queue: {q['ok']} of {q['jobs_run']} jobs ok, failed {q['failed']}, gave way {q['gave_way']}, busy {q['busy']}; {q['wall_minutes_of_the_jobs']} min of jobs; "
          f"another PyTorch process seen beside: {q['jobs_with_another_pytorch_process_seen_beside']}")
    print(f"files that could hold a network or a picture under {BUILD}: {pts}")
    notes.clear()
    return 0


if __name__ == "__main__":
    sys.exit(main())
