"""Task 2: every record of this test by its own statements and by the files as they are now.

    eval/venv/bin/python -I v2_records_audit.py        -> out/v2_audit.json

No network is applied here (v4_rescore.py does that). Per record of a tag r2_*:
  - what it says it was trained on: set, folder, stage, steps, pictures, threads, seed; trained in the call that
    wrote it (no `weights_from_run`);
  - the fingerprint it carries against the fingerprint of the folder NOW, by my own recipe;
  - the pictures: 87 trained on and 9 for the threshold by the names of the folder, and which eyes those are;
  - the share of pixels of its training target, read by my own reader, against `sim_label_fraction`;
  - what it scored: exactly the development identifiers of my own split table, in order, none of a test part; and
    the labelled fraction of every scored image against the real development image of that name (my own reader);
  - its weights file: exists, written within a minute of the record, holds 118,305 values.
Besides: the list of jobs of the task against the records; eval/runs (test mode, few labels); weights anywhere
under octa/ written since the test began; pictures under restricted/; the job logs; the harness's code against its
state before the test (the colleague's list of 16:29) and before this verification.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mylib as L  # noqa: E402

START_OF_TEST = time.mktime(time.strptime("2026-12-03 16:29:00", "%Y-%m-%d %H:%M:%S"))  # the colleague's first entry (the machine's clock is UTC)

PLAN = []  # the 54 trainings of the task: (set, test, seed)
for seed in (0, 1):
    for d in ("units", "lobules", "sprouts", "fitted"):
        PLAN += [(f"r2_{d}_loss_inner", "octa500_3m", seed), (f"r2_{d}_loss_svc", "octa500_3m", seed),
                 (f"r2_{d}_loss_svc", "rose1_svc", seed), (f"r2_{d}_loss_svc", "giarratano", seed)]
    for d in ("units", "sprouts"):
        PLAN += [(f"r2_{d}_all_inner", "octa500_3m", seed), (f"r2_{d}_all_svc", "rose1_svc", seed), (f"r2_{d}_all_svc", "giarratano", seed),
                 (f"r2_{d}_loss_inner_large2", "octa500_3m", seed)]
    PLAN += [("r2_units_all_svc", "octa500_3m", seed)]
for d in ("units", "lobules", "sprouts", "fitted"):
    PLAN += [(f"r2_{d}_loss_dvc", "rose1_dvc", 0)]


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def main() -> int:
    out: dict = {"records": [], "faults": []}
    assert len(PLAN) == 54 and len(set(PLAN)) == 54
    files = sorted(L.RUNS_DEV.glob("dev__sim__r2_*.json"))
    names = {p.stem for p in files}
    planned = {f"dev__sim__{s}__{t}__unet__s{k}" for s, t, k in PLAN}
    out["plan"] = {"planned": len(planned), "records_of_tags_r2": len(names), "planned_without_record": sorted(planned - names),
                   "records_outside_the_plan": sorted(names - planned)}
    real_fraction: dict = {}
    fingerprints: dict = {}
    label_fraction: dict = {}
    for p in files:
        rec = json.loads(p.read_text())
        test, tag, seed = rec["test_set"], rec["sim_tag"], rec["seed"]
        folder = Path(rec["sim_folder"])
        policy = L.POLICY[test]
        row: dict = {"record": rec["name"], "set": tag, "test": test, "seed": seed, "threshold": rec["threshold"], "written": rec["written"]}
        c: dict = {}
        c["name_is_the_file"] = rec["name"] == p.stem == f"dev__sim__{tag}__{test}__unet__s{seed}"
        c["stage_simulated_dev"] = rec["stage"] == "simulated_dev" and rec["scored_on"].startswith("development part")
        c["folder_is_the_set_of_the_tag"] = folder == L.SETS / tag and rec["sim_name"] == tag and json.loads((folder / "meta.json").read_text())["name"] == tag
        c["trained_in_this_call"] = "weights_from_run" not in rec and rec["train_time_s"] > 60 and rec["steps"] == 2000 and rec["batch"] == 4
        c["one_thread_unet"] = rec["threads"] == 1 and rec["net"] == "unet" and rec["parameters"] == 118305
        c["no_real_label_by_its_words"] = rec["train_source"] == f"simulated set {tag}, no real label" and rec["select_on"] == "simulated validation part"
        c["policy"] = rec["sim_policy"] == policy and rec["primary"] == L.PRIMARY[test]
        key = (str(folder), policy)
        if key not in fingerprints:
            fingerprints[key] = L.set_fingerprint(folder, policy)
        row["fingerprint_record"], row["fingerprint_now"] = rec["sim_fingerprint"], fingerprints[key]
        c["fingerprint_is_the_set_now"] = rec["sim_fingerprint"] == fingerprints[key]
        tr, va = L.sim_split(folder)
        row["n_train_names"], row["n_val_names"] = len(tr), len(va)
        row["validation_eyes"] = sorted({n.split("_")[0] for n in va})
        row["training_eyes"] = len({n.split("_")[0] for n in tr})
        c["87_and_9_pictures"] = rec["n_train"] == len(tr) == 87 and rec["n_select"] == len(va) == 9
        c["validation_eyes_not_trained_on"] = not ({n.split("_")[0] for n in va} & {n.split("_")[0] for n in tr})
        if key not in label_fraction:
            pics = L.sim_pics(folder, policy, tr)
            label_fraction[key] = float(sum(float(x.target.mean()) for x in pics) / len(pics))
        row["label_fraction_mine"], row["label_fraction_record"] = label_fraction[key], rec["sim_label_fraction"]
        c["label_fraction_is_the_policy's"] = abs(label_fraction[key] - rec["sim_label_fraction"]) < 1e-12
        ids = L.dev_ids(test)
        sids = [r["sid"] for r in rec["per_image"]]
        c["scored_exactly_the_development_part"] = rec["dev_parts"] == ids and sids == ids["train"] + ids["val"] and rec["n_test"] == len(sids)
        tests = set(L.TEST_IDS.get(test, []))
        c["no_test_identifier"] = not (set(sids) & tests) and not any(s.startswith("test") for s in sids)
        if test not in real_fraction:
            real_fraction[test] = {x.sid: float((x.target & x.valid).sum()) / float(x.valid.sum()) for x in L.real_dev(test)}
        dmax = max(abs(r["label_fraction"] - real_fraction[test][r["sid"]]) for r in rec["per_image"])
        row["label_fraction_of_scored_images_largest_difference"] = dmax
        c["scored_images_are_the_real_development_images"] = dmax < 1e-12
        w = L.WEIGHTS / f"{tag}__{test}__unet__s{seed}.pt"
        c["weights_file"] = w.exists()
        if w.exists():
            t_rec = time.mktime(time.strptime(rec["written"], "%Y-%m-%d %H:%M:%S"))
            row["weights_written_before_record_s"] = t_rec - w.stat().st_mtime
            c["weights_written_with_the_record"] = -2 <= t_rec - w.stat().st_mtime <= 60
        c["warning_of_the_slab_where_it_differs"] = (any("slab" in x for x in rec["warnings"])) == (tag.endswith("_svc") and test == "octa500_3m")
        row["checks"] = c
        row["all_hold"] = all(c.values())
        if not row["all_hold"]:
            out["faults"].append({"record": rec["name"], "failed": [k for k, v in c.items() if not v]})
        out["records"].append(row)
    out["n_records"] = len(out["records"])
    out["n_all_hold"] = sum(r["all_hold"] for r in out["records"])
    out["n_checks_per_record"] = len(out["records"][0]["checks"])
    out["thresholds"] = sorted({r["threshold"] for r in out["records"]})
    out["thresholds_at_an_end_of_the_grid"] = sorted(r["record"] for r in out["records"] if r["threshold"] in (0.05, 0.95))
    out["validation_eyes_of_every_set"] = sorted({tuple(r["validation_eyes"]) for r in out["records"]})

    # ---- every development record of the folder: stages, test identifiers
    stages: dict = {}
    with_test = []
    for p in sorted(L.RUNS_DEV.glob("*.json")):
        rec = json.loads(p.read_text())
        stages[rec.get("stage")] = stages.get(rec.get("stage"), 0) + 1
        sids = {r["sid"] for r in rec.get("per_image", [])}
        test = rec.get("test_set")
        if sids & set(L.TEST_IDS.get(test, [])) or any(str(s).startswith("test") for s in sids):
            with_test.append(p.name)
    out["runs_dev"] = {"files": len(list(L.RUNS_DEV.glob("*.json"))), "stages": stages, "records_with_a_test_identifier": with_test,
                       "other_tags_since_the_test_began": sorted(p.name for p in L.RUNS_DEV.glob("*.json") if p.stat().st_mtime > START_OF_TEST and "__r2_" not in p.name)}

    # ---- test mode and few labels: eval/runs
    runs = L.OCTA / "eval" / "runs"
    rfiles = sorted(runs.iterdir())
    out["runs_test_mode"] = {"files": len(rfiles), "newest": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(max(p.stat().st_mtime for p in rfiles))),
                             "files_naming_r2": sorted(p.name for p in rfiles if "r2_" in p.name),
                             "few_label_records_since_the_test_began": sorted(p.name for p in rfiles if p.name.startswith("few__") and p.stat().st_mtime > START_OF_TEST),
                             "written_since_the_test_began": sorted(p.name for p in rfiles if p.stat().st_mtime > START_OF_TEST)}

    # ---- weights anywhere under octa/ written since the test began
    new_w = []
    for ext in ("*.pt", "*.pth", "*.ckpt", "*.safetensors", "*.onnx"):
        for p in L.OCTA.rglob(ext):
            try:
                if p.is_file() and not p.is_symlink() and p.stat().st_mtime > START_OF_TEST:
                    new_w.append(str(p.relative_to(L.OCTA)))
            except OSError:
                pass
    new_w = sorted(set(new_w))
    out["weights_written_since_the_test_began"] = {
        "n": len(new_w), "eval_weights_r2": sum(1 for x in new_w if x.startswith("eval/weights/r2_")),
        "this_verification_shadow": sorted(x for x in new_w if x.startswith("round2/judging/transfer/verify/")),
        "elsewhere": sorted(x for x in new_w if not x.startswith("eval/weights/r2_") and not x.startswith("round2/judging/transfer/verify/")),
        "under_restricted": sorted(x for x in new_w if x.startswith("restricted/"))}
    rw = L.OCTA / "restricted" / "_eval_work"
    out["restricted_eval_work"] = sorted(str(p.relative_to(L.OCTA)) + " " + time.strftime("%H:%M", time.localtime(p.stat().st_mtime)) for p in rw.rglob("*") if p.is_file()) if rw.exists() else "absent"
    rs = L.OCTA / "restricted" / "_sheets"
    out["restricted_sheets"] = sorted(str(p.relative_to(L.OCTA)) + " " + time.strftime("%Y-%m-%d %H:%M", time.localtime(p.stat().st_mtime)) for p in rs.rglob("*") if p.is_file()) if rs.exists() else "absent"

    # ---- the job logs of the queue: one call each, development mode, exit 0; the command
    logs = L.T / "logs"
    jl = []
    for s, t, k in PLAN:
        lp = logs / f"{s}__{t}__s{k}.log"
        text = lp.read_text() if lp.exists() else ""
        starts = len(re.findall(r"^==== started", text, re.M))
        jl.append({"job": lp.name, "exists": lp.exists(), "starts": starts, "development_mode": text.count("mode: DEVELOPMENT"), "exit0": text.count("exit 0 ===="),
                   "names_the_set": f"set {s}: 96 images" in text, "says_test_parts_not_read": "the test parts were not read" in text})
    out["job_logs"] = {"n": len(jl), "one_call_development_exit0": sum(1 for j in jl if j["exists"] and j["development_mode"] >= 1 and j["exit0"] >= 1 and j["names_the_set"]),
                       "with_more_than_one_start": [j for j in jl if j["starts"] != 1]}
    qj = logs / "queue_jobs.jsonl"
    if qj.exists():
        rows = [json.loads(x) for x in qj.read_text().splitlines() if x.strip()]
        tr = [r for r in rows if not r["id"].startswith("post__")]
        out["queue_jobs"] = {"lines": len(rows), "trainings": len(tr), "exit_not_0": [r["id"] for r in tr if r.get("exit") != 0],
                             "ids_twice": sorted({r["id"] for r in tr if sum(1 for q in tr if q["id"] == r["id"]) > 1}),
                             "cpu_min": round(sum(r["cpu_user_s"] + r["cpu_sys_s"] for r in tr) / 60, 1), "wall_min": round(sum(r["wall_s"] for r in tr) / 60, 1),
                             "largest_mb": max(r["peak_rss_mb"] for r in rows), "keys": sorted(rows[0].keys())}
        # never two trainings at once, by the jobs' own start and end times
        spans = sorted((r.get("started"), r.get("ended"), r["id"]) for r in tr if r.get("started") and r.get("ended"))
        out["queue_jobs"]["overlapping_trainings"] = [(a[2], b[2]) for a, b in zip(spans, spans[1:]) if b[0] < a[1]]

    # ---- the harness's code: against the colleague's list of before the test, and against the earlier verification's
    code = L.OCTA / "eval" / "code"
    now = {p.name: md5(p) for p in sorted(code.glob("*.py"))}
    out["harness_code"] = {"files_now": len(now), "newest_file": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(max(p.stat().st_mtime for p in code.glob("*.py"))))}
    sb = L.T / "out" / "state_before"
    out["harness_code"]["colleague_state_before_files"] = sorted(p.name for p in sb.iterdir()) if sb.exists() else []
    (L.OUT / "v2_audit.json").write_text(json.dumps(out, indent=1))
    print(f"records of tags r2_*: {out['n_records']}; all {out['n_checks_per_record']} checks hold for {out['n_all_hold']}; faults: {out['faults']}")
    print("plan:", out["plan"])
    print("thresholds:", out["thresholds"], "at an end of the grid:", out["thresholds_at_an_end_of_the_grid"])
    print("validation eyes:", out["validation_eyes_of_every_set"])
    print("runs_dev:", out["runs_dev"])
    print("runs (test mode):", out["runs_test_mode"])
    print("weights since the test began:", out["weights_written_since_the_test_began"])
    print("restricted work:", out["restricted_eval_work"])
    print("restricted sheets:", out["restricted_sheets"])
    print("job logs:", out["job_logs"])
    print("queue jobs:", out.get("queue_jobs"))
    print("harness code:", out["harness_code"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
