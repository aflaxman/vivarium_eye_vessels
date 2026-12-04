"""Item 3: for every record of the development mode, what was trained on, where the threshold came from, what was scored.

Reads eval/runs_dev/*.json and the split table typed by hand below (protocol, section 2); writes verify/out/dev_records.json
and prints one line per record. Only the records' own statements are read here; whether the images named were the ones
scored is tested by content in verify/rescore_dev_records.py.
"""
import json
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent.parent
DEV = EVAL / "runs_dev"
SPLIT = {
    "giarratano": {"train": [str(i) for i in range(1, 22)], "val": [str(i) for i in range(22, 31)], "test": [str(i) for i in range(31, 56)]},
    "rose1_svc": {"train": [f"train_{i:02d}" for i in range(1, 26)], "val": [f"train_{i:02d}" for i in range(26, 31)], "test": [f"test_{i:02d}" for i in range(1, 10)]},
    "octa500_3m": {"train": [str(i) for i in range(10301, 10441)], "val": [str(i) for i in range(10441, 10451)], "test": [str(i) for i in range(10451, 10501)]},
}
SPLIT["rose1_dvc"] = SPLIT["rose1_svc"]


def main() -> int:
    out, bad = [], []
    files = sorted(DEV.iterdir())
    for p in files:
        if p.suffix != ".json":
            bad.append(f"not a record: {p.name}")
            continue
        r = json.loads(p.read_text())
        test = r["test_set"]
        sids = [x["sid"] for x in r["per_image"]]
        want = SPLIT[test]["train"] + SPLIT[test]["val"]
        row = {"file": p.name, "name": r["name"], "stage": r["stage"], "test_set": test, "n_scored": len(sids),
               "scored_is_exactly_train_plus_val": sids == want, "any_test_id": bool(set(sids) & set(SPLIT[test]["test"])) if test.startswith("rose") else
               bool(set(sids) & set(SPLIT[test]["test"])), "scored_on": r.get("scored_on"),
               "dev_parts_match": r.get("dev_parts") == {"train": SPLIT[test]["train"], "val": SPLIT[test]["val"]}}
        if r["stage"] == "filter_dev":
            src = json.loads((EVAL / "runs" / f"{r['parameters_from']}.json").read_text())
            row.update(trained_on="nothing trained; parameters of " + r["parameters_from"], threshold_from=f"search on {r['n_search_images']} training images",
                       parameters_equal_source=(r["params"], r["cut"], r["min_size"]) == (src["params"], src["cut"], src["min_size"]),
                       search_ids_in_training_part=set(r["search_ids"]) <= set(SPLIT[test]["train"]),
                       n_dev_images_used_by_the_search=r["n_dev_images_used_by_the_search"], n_search_ids=len(r["search_ids"]))
            if not (row["parameters_equal_source"] and row["search_ids_in_training_part"] and r["n_dev_images_used_by_the_search"] == len(r["search_ids"])):
                bad.append(p.name + ": filter parameters or search ids")
        elif r["stage"] == "simulated_dev":
            row.update(trained_on=f"{r['n_train']} images of {r['sim_folder'].split('/eval/')[-1]} ({r['train_source']})", threshold_from=f"{r['select_on']} ({r['n_select']} images): {r['threshold']}",
                       seed=r["seed"], steps=r["steps"], threads=r["threads"], weights_from_run=r.get("weights_from_run"), train_time_s=round(r["train_time_s"]),
                       sim_role=r["sim_role"], sim_tag=r["sim_tag"], net=r["net"], lr=r["lr"])
            if "real" in r["train_source"].replace("no real label", "") or r["select_on"] != "simulated validation part":
                bad.append(p.name + ": trained or selected on something real")
            if any(k in r for k in ("k", "draw", "init", "train_ids")):
                bad.append(p.name + ": carries few-label keys")
            if r.get("weights_from_run"):
                src = json.loads((EVAL / "runs" / f"{r['weights_from_run']}.json").read_text())
                same = all(src[k] == r[k] for k in ("threshold", "seed", "steps", "n_train", "lr", "sim_folder", "sim_tag", "net")) and abs(src["select_score"] - r["select_score"]) < 1e-4
                row["agrees_with_the_record_of_the_run_that_trained_it"] = same
                if not same:
                    bad.append(p.name + ": differs from " + r["weights_from_run"])
            w = EVAL / "weights" / (r["name"].replace("dev__sim__", "") + ".pt")
            row["weights_file_exists"] = w.exists()
        else:
            bad.append(p.name + ": stage " + r["stage"])
        if not (row["scored_is_exactly_train_plus_val"] and not row["any_test_id"] and p.name.startswith("dev__") and r["name"] == p.stem and row["dev_parts_match"]):
            bad.append(p.name + ": scored images or name")
        out.append(row)
        print(f"{r['name']:55s} trained on: {row['trained_on']:75s} threshold: {row['threshold_from']:50s} scored: {len(sids)} images, exactly train+val: {row['scored_is_exactly_train_plus_val']}"
              + (f"  [weights of {row['weights_from_run']}]" if row.get("weights_from_run") else ("  [trained in this mode]" if r["stage"] == "simulated_dev" else "")))
    # the other way round: nothing of the development mode among the test records, and no test record scored on anything but the test part
    runs = sorted((EVAL / "runs").glob("*.json"))
    stray = [p.name for p in runs if p.name.startswith("dev__")]
    wrong = []
    for p in runs:
        if p.name.startswith(("_", "pilot__")):
            continue
        r = json.loads(p.read_text())
        t = r["test_set"] if r["test_set"] in SPLIT else {"rose1_svc_thick": "rose1_svc"}.get(r["test_set"], r["test_set"])
        if [x["sid"] for x in r["per_image"]] != SPLIT[t]["test"] or r.get("stage") in ("simulated_dev", "filter_dev"):
            wrong.append(p.name)
    print(f"{len(out)} records in runs_dev/; problems: {bad or 'none'}")
    print(f"runs/: {len(runs)} files; with the prefix dev__: {stray or 'none'}; table records not scored on exactly the test part: {wrong or 'none'}")
    (EVAL / "verify" / "out" / "dev_records.json").write_text(json.dumps({"records": out, "problems": bad, "dev_prefix_in_runs": stray, "test_records_not_on_test_part": wrong}, indent=1))
    return 1 if bad or stray or wrong else 0


if __name__ == "__main__":
    sys.exit(main())
