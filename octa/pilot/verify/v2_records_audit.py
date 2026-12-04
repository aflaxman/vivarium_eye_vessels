"""Step 2 of the verification: for every record, what was trained on, where the threshold came from, what was scored.

    python -I v2_records_audit.py

By the records' own statements AND by content:
  a. every record of the pilot: its fields against its name; the folder it names; the fingerprint of that folder
     made again from the files as they are now (own recipe: vlib.fingerprint); sizes of the run;
  b. the images it lists: exactly the training and validation identifiers of my own split table (typed from the
     protocol), in order, and no test identifier;
  c. by content: the labelled fraction of every image in the record against the labelled fraction of the real
     development image of that name, read by my own reader (a test image scored under a development name
     would not have it); the scores themselves are made again from the weights by v4_rescore.py;
  d. the sets: every file against the list that the check of the sets left after its mend;
  e. test mode and few labels: records under eval/runs that name a pilot set, files of eval/runs written since
     the pilot began, what the old files named pilot__* are;
  f. weights and pictures written since the pilot began, anywhere under octa/;
  g. the job logs: the mode each call printed; the command lines of the queue;
  h. the harness's code: the same files as when the verification of the harness ended.
Output: out/v2_audit.json and a summary on the screen. Numbers only; ROSE labels are read, nothing of them is written.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

OCTA = vlib.OCTA
PILOT_START = time.mktime(time.strptime("2026-12-03 08:20:00", "%Y-%m-%d %H:%M:%S"))
VERIFY_START = time.mktime(time.strptime("2026-12-03 10:20:00", "%Y-%m-%d %H:%M:%S"))
NAME = re.compile(r"^dev__sim__(?P<tag>.+?)__(?P<test>giarratano|rose1_svc|rose1_dvc|octa500_3m)__(?P<net>unet|frnet)__s(?P<seed>\d+)$")
QUEUE = {  # the coordinator's queue: (set, test, seed)
    **{(s, t, 0): "i" for s in ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
       for t in ("octa500_3m", "rose1_svc")},
    **{(s, "giarratano", 0): "ii" for s in ("units_export_svc", "trees_export_svc")},
    **{(s, "rose1_dvc", 0): "iii" for s in ("units_export_dvc", "units_physics_dvc")},
    **{(s, t, 1): "iv" for s in ("units_export_svc", "trees_export_svc") for t in ("octa500_3m", "rose1_svc")},
}


def mtime(p: Path) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(p.stat().st_mtime))


def main() -> int:
    doc: dict = {"records": [], "problems": []}
    bad = doc["problems"]
    label_fraction = {t: {s.sid: float(np.count_nonzero(s.target & s.valid) / np.count_nonzero(s.valid)) for s in vlib.real_dev(t)} for t in vlib.DEV}
    fingerprints: dict[tuple[str, str], str] = {}
    seen = set()
    for p in sorted(vlib.RUNS_DEV.glob("dev__sim__pilot_*.json")):
        r = json.loads(p.read_text())
        m = NAME.match(p.stem)
        tag, test, net, seed = m["tag"], m["test"], m["net"], int(m["seed"])
        name = tag.removeprefix("pilot_")
        folder = vlib.SETS / name
        policy = vlib.POLICY[test]
        if (name, policy) not in fingerprints:
            fingerprints[(name, policy)] = vlib.fingerprint(folder, policy)
        train_ids, val_ids = vlib.sim_split(folder)
        want_ids = [("train_" if test.startswith("rose1") else "") + i for part in ("train", "val") for i in vlib.DEV[test][part]]
        got_ids = [row["sid"] for row in r["per_image"]]
        lf = max(abs(row["label_fraction"] - label_fraction[test][row["sid"]]) for row in r["per_image"]) if set(got_ids) <= set(label_fraction[test]) else None
        checks = {
            "name_is_its_fields": r["name"] == p.stem and r["sim_tag"] == tag and r["test_set"] == test and r["net"] == net and r["seed"] == seed,
            "in_the_queue": (name, test, seed) in QUEUE,
            "stage_is_simulated_dev": r["stage"] == "simulated_dev",
            "train_source_names_the_set_and_no_real_label": r["train_source"] == f"simulated set {tag}, no real label",
            "threshold_from_the_simulated_validation_part": r["select_on"] == "simulated validation part",
            "scored_on_the_development_part": r["scored_on"] == "development part: the real training and validation parts, no test image",
            "folder_is_the_pilot_set": Path(r["sim_folder"]) == folder and r["sim_name"] == name and r["sim_role"] == "simulator" and r["sim_policy"] == policy,
            "fingerprint_is_that_of_the_files_now": r.get("sim_fingerprint") == fingerprints[(name, policy)],
            "trained_on_116_threshold_on_12": r["n_train"] == len(train_ids) == 116 and r["n_select"] == len(val_ids) == 12,
            "2000_steps_batch_4_lr_0.002_one_thread_unet": (r["steps"], r["batch"], r["lr"], r["threads"], r["net"], r["parameters"]) == (2000, 4, 0.002, 1, "unet", 118305),
            "window": r["crop"] == (88 if test == "giarratano" else 96),
            "trained_in_this_call_not_loaded": r["train_time_s"] > 100 and "weights_from_run" not in r,
            "threshold_on_the_grid": r["threshold"] in vlib.GRID,
            "dev_parts_are_my_split": r["dev_parts"] == {part: [("train_" if test.startswith("rose1") else "") + i for i in vlib.DEV[test][part]] for part in ("train", "val")},
            "images_are_exactly_the_development_part_in_order": got_ids == want_ids and r["n_test"] == len(want_ids),
            "no_test_identifier": not (set(got_ids) & set(vlib.TEST_IDS.get(test, []))) and not any(i.startswith("test") for i in got_ids),
            "labelled_fraction_of_every_image_is_that_of_the_real_development_image": lf is not None and lf < 1e-12,
            "no_few_label_key": not ({"k", "draw", "init", "train_ids"} & set(r)),
            "weights_file_exists_and_is_not_older_than_the_record": (vlib.WEIGHTS / f"{tag}__{test}__{net}__s{seed}.pt").exists()
            and abs((vlib.WEIGHTS / f"{tag}__{test}__{net}__s{seed}.pt").stat().st_mtime - p.stat().st_mtime) < 5,
            "written_while_the_queue_ran": PILOT_START < p.stat().st_mtime < time.mktime(time.strptime("2026-12-03 09:48:00", "%Y-%m-%d %H:%M:%S")),
        }
        seen.add((name, test, seed))
        doc["records"].append({"record": p.stem, "set": name, "test": test, "seed": seed, "stage_of_the_queue": QUEUE.get((name, test, seed)), "written": r["written"],
                               "threshold": r["threshold"], "select_score": r["select_score"], "sim_label_fraction": r["sim_label_fraction"],
                               "warnings": r["warnings"], "largest_difference_of_a_labelled_fraction": lf, "load_average": r["load_average"],
                               "train_time_s": r["train_time_s"], "checks": checks})
        for k, v in checks.items():
            if not v:
                bad.append(f"{p.stem}: {k}")
    doc["queue_jobs_without_a_record"] = sorted(str(k) for k in set(QUEUE) - seen)
    doc["records_outside_the_queue"] = sorted(str(k) for k in seen - set(QUEUE))

    # d. the sets against the check's list of after its mend
    listed = {}
    for line in (OCTA / "pilot" / "check" / "out" / "sha256_sets_after_fix.txt").read_text().splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            listed[name.strip().removeprefix("./")] = h
    now = {}
    for f in sorted(p for p in vlib.SETS.rglob("*") if p.is_file()):
        now[str(f.relative_to(vlib.SETS))] = hashlib.sha256(f.read_bytes()).hexdigest()
    doc["sets"] = {"files_now": len(now), "files_in_the_check's_list": len(listed), "differ": sorted(k for k in now if listed.get(k) != now[k])[:20],
                   "gone": sorted(set(listed) - set(now))[:20], "newer_than_the_check": sorted(k for k in now if (vlib.SETS / k).stat().st_mtime > PILOT_START)[:20]}
    if doc["sets"]["differ"] or doc["sets"]["gone"]:
        bad.append("the sets are not the files of the check's list")

    # e. test mode and few labels
    runs = OCTA / "eval" / "runs"
    named = []
    for p in sorted(runs.glob("*.json")):
        try:
            r = json.loads(p.read_text())
        except Exception:  # noqa: BLE001
            continue
        if isinstance(r, dict) and (str(r.get("sim_tag", "")).startswith("pilot_") or str(r.get("init", "")).startswith("pilot_") or "pilot/sets" in str(r.get("sim_folder", ""))):
            named.append(p.name)
    doc["test_mode"] = {
        "files_in_eval_runs": len(list(runs.iterdir())),
        "records_in_eval_runs_that_name_a_pilot_set": named,
        "files_of_eval_runs_written_since_the_pilot_began": sorted(p.name for p in runs.iterdir() if p.stat().st_mtime > PILOT_START),
        "newest_file_of_eval_runs": max((mtime(p), p.name) for p in runs.iterdir()),
        "files_named_pilot__*": {p.name: {"written": mtime(p), "stage": json.loads(p.read_text()).get("stage"), "train_source": json.loads(p.read_text()).get("train_source")}
                                 for p in sorted(runs.glob("pilot__*.json"))},
        "few_label_records_that_name_a_pilot_set": sorted(p.name for p in runs.glob("few__*") if "pilot_" in p.name),
        "records_of_runs_dev_with_another_stage_than_simulated_dev_or_filter_dev": sorted(
            p.name for p in vlib.RUNS_DEV.glob("*.json") if json.loads(p.read_text()).get("stage") not in ("simulated_dev", "filter_dev")),
        "records_of_runs_dev_that_list_a_test_identifier": sorted(
            p.name for p in vlib.RUNS_DEV.glob("*.json")
            if any(row["sid"].startswith("test") or row["sid"] in vlib.TEST_IDS.get(json.loads(p.read_text())["test_set"], []) for row in json.loads(p.read_text())["per_image"])),
    }
    if named or doc["test_mode"]["files_of_eval_runs_written_since_the_pilot_began"] or doc["test_mode"]["few_label_records_that_name_a_pilot_set"]:
        bad.append("a record of the test mode or of a few-label run names a pilot set, or eval/runs was written during the pilot")

    # f. weights and pictures written since the pilot began (the verification's own are listed apart)
    weights, pictures, arrays = [], [], []
    for root, dirs, files in os.walk(OCTA):
        dirs[:] = [d for d in dirs if d not in ("venv", ".git", "__pycache__")]
        for f in files:
            p = Path(root) / f
            try:
                t = p.lstat().st_mtime
            except OSError:
                continue
            if t < PILOT_START or p.is_symlink():
                continue
            rel = str(p.relative_to(OCTA))
            if rel.startswith("pilot/verify/shadow/data") or rel.startswith("pilot/verify/shadow/research") or rel.startswith("pilot/verify/shadow/restricted"):
                continue
            if p.suffix in (".pt", ".pth", ".ckpt", ".safetensors", ".onnx"):
                weights.append((rel, mtime(p)))
            elif p.suffix.lower() in (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".gif", ".pdf", ".svg"):
                pictures.append((rel, mtime(p)))
            elif p.suffix in (".npy", ".npz"):
                arrays.append((rel, mtime(p)))
    pilot_w = [w for w in weights if w[0].startswith("eval/weights/pilot_")]
    reverse_w = [w for w in weights if w[0].startswith("pilot/runs_work/reverse/weights/")]
    mine_w = [w for w in weights if w[0].startswith("pilot/verify/")]
    other_w = [w for w in weights if w not in pilot_w + reverse_w + mine_w]
    doc["weights_written_since_the_pilot_began"] = {
        "eval/weights/pilot_* (simulated sets only)": len(pilot_w), "pilot/runs_work/reverse/weights (Giarratano, OCTA-500)": [w[0] for w in reverse_w],
        "of the verification (pilot/verify/)": [w[0] for w in mine_w], "elsewhere": other_w,
        "weights_under_restricted": sorted(str(p.relative_to(OCTA)) for p in (OCTA / "restricted").rglob("*") if p.suffix in (".pt", ".pth", ".ckpt"))}
    by_folder: dict[str, int] = {}
    for rel, _ in pictures:
        key = "/".join(rel.split("/")[:3]) if rel.startswith(("pilot/", "restricted/", "eval/")) else rel.split("/")[0]
        by_folder[key] = by_folder.get(key, 0) + 1
    doc["pictures_written_since_the_pilot_began_by_folder"] = by_folder
    doc["pictures_of_the_pilot's_runs"] = sorted(rel for rel, _ in pictures if rel.startswith("pilot/runs_") or rel.startswith("restricted/_sheets/pilot/runs_"))
    doc["arrays_written_since_the_pilot_began"] = sorted(rel for rel, _ in arrays if rel.startswith(("pilot/", "eval/", "restricted/")))

    # g. the job logs and the queue's command lines
    logs = OCTA / "pilot" / "runs_work" / "logs"
    modes = {}
    for p in sorted(logs.glob("i*__s*.log")):
        text = p.read_text()
        modes[p.name] = {"development": text.count("mode: DEVELOPMENT"), "test": text.count("mode: TEST"), "few": text.count("few__"), "started": text.count("==== started"),
                         "exit_0": text.count("exit 0 ===="), "record_line": bool(re.search(r"dev__sim__pilot_\w+: (dice|cl_f1) ", text))}
    doc["job_logs"] = modes
    for name, mo in modes.items():
        if mo != {"development": 1, "test": 0, "few": 0, "started": 1, "exit_0": 1, "record_line": True}:
            bad.append(f"job log {name}: {mo}")
    queue_src = (OCTA / "pilot" / "runs_work" / "run_queue.py").read_text()
    doc["queue_command"] = {"has --dev": '"--dev"' in queue_src, "has --few-labels": "--few-labels" in queue_src, "nets": '"--nets", "unet"' in queue_src}

    # h. the harness's code against the list of the verification of the harness
    listed = {}
    for line in (OCTA / "eval" / "verify" / "out" / "md5_after_my_corrections.txt").read_text().splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            listed[name.strip()] = h
    code = {f"code/{p.name}": hashlib.md5(p.read_bytes()).hexdigest() for p in sorted((OCTA / "eval" / "code").glob("*.py"))}
    doc["harness_code"] = {"files": len(code), "in_the_harness_verification's_list": sum(k in listed for k in code),
                           "differ_from_that_list": sorted(k for k in code if k in listed and listed[k] != code[k]),
                           "newest_code_file": max(mtime(p) for p in (OCTA / "eval" / "code").glob("*.py"))}

    (vlib.OUT / "v2_audit.json").write_text(json.dumps(doc, indent=1))
    n = len(doc["records"])
    names = list(doc["records"][0]["checks"])
    print(f"{n} records of the pilot; every check true for {sum(all(r['checks'].values()) for r in doc['records'])} of them")
    for k in names:
        print(f"   {sum(r['checks'][k] for r in doc['records']):2d} of {n}  {k}")
    print("queue jobs without a record:", doc["queue_jobs_without_a_record"], "| records outside the queue:", doc["records_outside_the_queue"])
    print("largest difference of a labelled fraction (record against my reading of the real development image):",
          max(r["largest_difference_of_a_labelled_fraction"] for r in doc["records"]))
    print("thresholds:", sorted({(r["test"], r["threshold"]) for r in doc["records"]}))
    for key in ("sets", "test_mode", "weights_written_since_the_pilot_began", "pictures_written_since_the_pilot_began_by_folder", "pictures_of_the_pilot's_runs",
                "arrays_written_since_the_pilot_began", "queue_command", "harness_code"):
        print(key + ":", json.dumps(doc[key], indent=1)[:2500])
    print("job logs:", len(modes), "| each one DEVELOPMENT call, no TEST, no few-label, exit 0:", all(mo == {"development": 1, "test": 0, "few": 0, "started": 1, "exit_0": 1, "record_line": True} for mo in modes.values()))
    print("PROBLEMS:", bad if bad else "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
