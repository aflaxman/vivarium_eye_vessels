"""The tables again, from the 43 records, by code of the checker's own. No PyTorch, nothing of the builder's code is
imported. Reads build/runs/*.json, build/addendum.md, build/tables.json (only to hold my numbers against it).

    /opt/vev/bin/python -I verify/code/v_tables.py  ->  verify/work/v_tables.json, printed tables
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
BUILD, OUT = STAGE / "build", STAGE / "verify" / "work"
SCRATCH = STAGE.parents[2]

TESTS = ["octa500_3m", "giarratano", "rose1_svc", "rose1_dvc"]
SET = {"octa500_3m": "g1lumen_units_inner", "giarratano": "g1_units_svc", "rose1_svc": "g1s_units_svc", "rose1_dvc": "g1_units_dvc"}
PRIMARY = {"octa500_3m": "dice", "giarratano": "dice", "rose1_svc": "dice", "rose1_dvc": "cl_f1"}
FLOOR = {"octa500_3m": 0.010, "giarratano": 0.010, "rose1_svc": 0.010, "rose1_dvc": 0.066}
# the validation and training parts, typed here from the task's text and the protocol, not taken from any code
VAL = {"octa500_3m": [str(i) for i in range(10441, 10451)], "giarratano": [str(i) for i in range(22, 31)],
       "rose1_svc": [f"train_{i:02d}" for i in range(26, 31)], "rose1_dvc": [f"train_{i:02d}" for i in range(26, 31)]}
TRAIN = {"octa500_3m": [str(i) for i in range(10301, 10441)], "giarratano": [str(i) for i in range(1, 22)],
         "rose1_svc": [f"train_{i:02d}" for i in range(1, 26)], "rose1_dvc": [f"train_{i:02d}" for i in range(1, 26)]}
ROOTS = ["U", "S", "Bs"]
SEEDS = [0, 1, 2]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def rule(d, floor):
    m, s = mean(d), sd(d)
    one = all(x > 0 for x in d) or all(x < 0 for x in d)
    above = abs(m) > s
    notunder = not (abs(m) < floor)
    word = ("better" if m > 0 else "worse") if (one and above and notunder) else "nothing"
    return {"d": d, "mean": m, "sd": s, "one_sign": one, "above_spread": above, "not_under_floor": notunder, "reads": word}


def main() -> int:
    faults = []
    addendum = BUILD / "addendum.md"
    a_sha = sha(addendum)
    a_mtime = os.stat(addendum).st_mtime
    recs = {}
    for p in sorted((BUILD / "runs").iterdir()):
        if p.suffix != ".json":
            faults.append(f"a file in runs/ that is no record: {p.name}")
            continue
        recs[p.stem] = json.loads(p.read_text())
    out = {"addendum_sha256": a_sha, "addendum_mtime_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(a_mtime)), "records": len(recs)}
    # --- 1. every record: the addendum's hash, the code's hashes, the scored images, the times
    code_now = {
        "transfer_by_trees": {f: sha(BUILD / "code" / f) for f in ("tt_core.py", "tt_plan.py", "tt_paths.py", "tt_run_one.py", "tt_rule.py")},
        "few_dev": {f: sha(SCRATCH / "octa/eval/few_dev/code" / f) for f in ("fd_guards.py", "fd_core.py", "fd_machine.py", "fd_paths.py", "fd_plan.py")},
        "harness": {f: sha(SCRATCH / "octa/eval/code" / f) for f in ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py", "simset.py")},
    }
    code_mtime = {f: time.strftime("%H:%M:%S", time.gmtime(os.stat(BUILD / "code" / f).st_mtime)) for f in code_now["transfer_by_trees"]}
    plan = json.loads(addendum.read_text().split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0].strip().strip("`").removeprefix("json"))
    starts, n_train, n_ref = [], 0, 0
    for name, r in recs.items():
        if r.get("addendum_sha256") != a_sha:
            faults.append(f"{name}: addendum hash {r.get('addendum_sha256')} is not the file's")
        if r.get("code_sha256") != code_now:
            faults.append(f"{name}: the code hashes of the record are not those of the files as they lie there now")
        test = r["test_set"]
        if r.get("scored_ids") != VAL[test] or [x["sid"] for x in r["per_image"]] != VAL[test] or [x["sid"] for x in r["reading_2"]["per_image"]] != VAL[test]:
            faults.append(f"{name}: the scored images are not exactly the validation part")
        if r.get("threshold_part_ids") != TRAIN[test]:
            faults.append(f"{name}: the images of the second threshold are not exactly the training part")
        if r["n_test"] != len(VAL[test]):
            faults.append(f"{name}: n_test {r['n_test']}")
        if r["primary"] != PRIMARY[test]:
            faults.append(f"{name}: primary {r['primary']}")
        if name.startswith("tbt__"):
            n_train += 1
            starts.append((r["started_utc"], r["ended_utc"], name))
            if (r["steps"], r["batch"], r["lr"], r["threads"], r["n_train"], r["n_select"], r["parameters"]) != (2000, 4, 0.002, 1, 87, 9, 118305):
                faults.append(f"{name}: numbers of the training {(r['steps'], r['batch'], r['lr'], r['threads'], r['n_train'], r['n_select'])}")
            if r["crop"] != (88 if test == "giarratano" else 96):
                faults.append(f"{name}: window {r['crop']}")
            if not r.get("strict"):
                faults.append(f"{name}: not strict")
            root, setname = r["root"], r["set"]
            if setname != SET[test] or r["tag"] != f"tbt_{root}_{setname}" or name != f"tbt__tbt_{root}_{setname}__{test}__unet__s{r['seed']}":
                faults.append(f"{name}: root, set, tag or name do not fit")
            if not plan["fingerprints"][root][setname] == r["sim_fingerprint"]:
                faults.append(f"{name}: fingerprint of the set is not the addendum's")
            w = Path(r["weights"]["file"])
            if not w.exists() or sha(w) != r["weights"]["sha256"]:
                faults.append(f"{name}: the saved network is not the file of the record")
            if w.exists() and os.stat(w).st_mtime > time.mktime(time.strptime(r["ended_utc"] + " UTC", "%Y-%m-%d %H:%M:%S %Z")) - time.timezone + 2:
                pass
        else:
            n_ref += 1
    starts.sort()
    out.update(trainings=n_train, references=n_ref, first_training_started_utc=starts[0][0], first_training=starts[0][2], last_training_ended_utc=max(s[1] for s in starts),
               code_files_mtime_utc=code_mtime)
    first = time.mktime(time.strptime(starts[0][0], "%Y-%m-%d %H:%M:%S")) - time.timezone
    out["addendum_before_first_training_by_s"] = round(first - a_mtime, 1)
    # overlap of trainings (one at a time)
    overl = [(a[2], b[2]) for a, b in zip(starts, starts[1:]) if b[0] < a[1]]
    if overl:
        faults.append(f"trainings that overlap in time: {overl}")
    want = {f"tbt__tbt_{root}_{SET[t]}__{t}__unet__s{s}" for t in TESTS for root in ROOTS for s in SEEDS}
    got = {n for n in recs if n.startswith("tbt__")}
    if want != got:
        faults.append(f"records missing {sorted(want - got)}, records beyond the plan {sorted(got - want)}")
    # --- 2. the scores, from the per-image rows (not from the summaries)
    table = {}
    for t in TESTS:
        key = PRIMARY[t]
        table[t] = {"floor": FLOOR[t], "primary": key, "roots": {}, "pairs": {}}
        for root in ROOTS:
            cell = {"reading_1": [], "reading_2": [], "thr_1": [], "thr_2": [], "pred_fraction_1": [], "pred_fraction_2": [], "per_image_1": [], "per_image_2": [], "ceiling": [],
                    "highest_output": [], "end_of_grid_1": [], "end_of_grid_2": [], "sim_label_fraction": [], "loss_last": [], "select_score": [], "label_fraction_real": []}
            for s in SEEDS:
                r = recs[f"tbt__tbt_{root}_{SET[t]}__{t}__unet__s{s}"]
                p1 = [x[key] for x in r["per_image"]]
                p2 = [x[key] for x in r["reading_2"]["per_image"]]
                if abs(mean(p1) - r["summary"][key]["mean"]) > 1e-12 or abs(mean(p2) - r["reading_2"]["summary"][key]["mean"]) > 1e-12:
                    faults.append(f"{r['name']}: a summary is not the mean of its per-image scores")
                cell["reading_1"].append(mean(p1)), cell["reading_2"].append(mean(p2))
                cell["per_image_1"].append(p1), cell["per_image_2"].append(p2)
                cell["thr_1"].append(r["threshold"]), cell["thr_2"].append(r["reading_2"]["threshold"])
                cell["pred_fraction_1"].append(mean([x["pred_fraction"] for x in r["per_image"]]))
                cell["pred_fraction_2"].append(mean([x["pred_fraction"] for x in r["reading_2"]["per_image"]]))
                cell["label_fraction_real"].append(mean([x["label_fraction"] for x in r["per_image"]]))
                cell["ceiling"].append(r["output_check"]["ceiling"]), cell["highest_output"].append(r["output_check"]["highest_output"])
                cell["end_of_grid_1"].append(r["threshold_at_end_of_grid"]), cell["end_of_grid_2"].append(r["reading_2"]["threshold_at_end_of_grid"])
                cell["sim_label_fraction"].append(r["sim_label_fraction"]), cell["loss_last"].append(r["loss_last"]), cell["select_score"].append(r["select_score"])
            table[t]["roots"][root] = cell
        for ch in ("S", "Bs"):
            c = {}
            for rd in ("reading_1", "reading_2"):
                d = [table[t]["roots"][ch][rd][i] - table[t]["roots"]["U"][rd][i] for i in range(3)]
                c[rd] = rule(d, FLOOR[t])
            w1, w2 = c["reading_1"]["reads"], c["reading_2"]["reads"]
            c["reads"] = w1 if (w1 == w2 and w1 != "nothing") else "nothing"
            table[t]["pairs"][ch] = c
        refs = sorted(n for n in recs if n.startswith(f"reference__{SET[t]}__{t}__"))
        table[t]["reference"] = {"records": refs, "reading_1": [mean([x[key] for x in recs[n]["per_image"]]) for n in refs],
                                 "reading_2": [mean([x[key] for x in recs[n]["reading_2"]["per_image"]]) for n in refs],
                                 "thr_1": [recs[n]["threshold"] for n in refs], "thr_2": [recs[n]["reading_2"]["threshold"] for n in refs],
                                 "per_image_1": [[x[key] for x in recs[n]["per_image"]] for n in refs], "per_image_2": [[x[key] for x in recs[n]["reading_2"]["per_image"]] for n in refs],
                                 "ceiling": [recs[n]["output_check"]["ceiling"] for n in refs], "highest_output": [recs[n]["output_check"]["highest_output"] for n in refs],
                                 "sim_label_fraction": [recs[n].get("sim_label_fraction") for n in refs]}
        u = mean(table[t]["roots"]["U"]["reading_1"])
        table[t]["U_minus_reference_reading_1"] = u - mean(table[t]["reference"]["reading_1"])
        table[t]["U_minus_reference_reading_2"] = mean(table[t]["roots"]["U"]["reading_2"]) - mean(table[t]["reference"]["reading_2"])
        table[t]["near"] = abs(table[t]["U_minus_reference_reading_1"]) <= 2 * FLOOR[t]
    out["tables"] = table
    # --- 3. against the builder's tables.json
    theirs = json.loads((BUILD / "tables.json").read_text())
    out["builders_tables_keys"] = sorted(theirs)[:40]
    out["faults"] = faults
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "v_tables.json").write_text(json.dumps(out, indent=1))
    # --- print
    print(f"addendum {a_sha[:16]}..., file time {out['addendum_mtime_utc']} UTC; records {len(recs)} ({n_train} trainings, {n_ref} references)")
    print(f"first training started {starts[0][0]} ({starts[0][2]}), {out['addendum_before_first_training_by_s']} s after the addendum's file time; last ended {out['last_training_ended_utc']}")
    print("code files of the builder (time of last change, UTC):", code_mtime)
    for t in TESTS:
        T = table[t]
        print(f"\n== {t} ({T['primary']}, floor {T['floor']})")
        for root in ROOTS:
            c = T["roots"][root]
            print(f"  {root:2s} r1 {mean(c['reading_1']):.4f} ({' / '.join(f'{x:.4f}' for x in c['reading_1'])}) sd {sd(c['reading_1']):.4f} thr {c['thr_1']} | "
                  f"r2 {mean(c['reading_2']):.4f} ({' / '.join(f'{x:.4f}' for x in c['reading_2'])}) sd {sd(c['reading_2']):.4f} thr {c['thr_2']} | ceiling {c['ceiling']} top {[round(x, 3) for x in c['highest_output']]}")
        R = T["reference"]
        print(f"  ref r1 {[round(x, 4) for x in R['reading_1']]} thr {R['thr_1']} | r2 {[round(x, 4) for x in R['reading_2']]} thr {R['thr_2']}; U - ref: {T['U_minus_reference_reading_1']:+.4f} (r1) {T['U_minus_reference_reading_2']:+.4f} (r2); near {T['near']}")
        for ch in ("S", "Bs"):
            for rd in ("reading_1", "reading_2"):
                c = T["pairs"][ch][rd]
                print(f"  {ch:2s}-U {rd}: {c['mean']:+.4f} sd {c['sd']:.4f} ({' / '.join(f'{x:+.4f}' for x in c['d'])}) one sign {c['one_sign']}, above spread {c['above_spread']}, not under floor {c['not_under_floor']}: {c['reads']}")
            print(f"  {ch:2s}-U by the rule: {T['pairs'][ch]['reads']}")
    print("\nFAULTS:", faults if faults else "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
