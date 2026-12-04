"""Every record of this task: was it made from the set it names, as that set is now, and scored on the development part only?

    python -I check_records.py

For each eval/runs_dev/dev__sim__r2_*.json (reads only; no network is loaded, no PyTorch):
  fingerprint   the md5 the record carries is the md5 of the set's files as they are now (the four entries of
                meta.json that enter a run, then name and bytes of every picture and of every label file of the
                test's policy: tlib.fingerprint, the verifier's recipe)
  tag           the tag is the name of the set's folder (one tag, one set), and the folder is under round2/judging/sets
  training      2,000 steps, the U-Net, 87 training pictures and 9 for the threshold, "no real label"
  threshold     one of the harness's grid (0.05 to 0.95); an end of the grid is reported
  scored on     exactly the identifiers of the development part of its test (tlib.DEV), each once; none of a test part
  weights       the weights file of the record exists
Writes out/check_records.json and prints one line per fault; exit 1 if there is one.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tlib  # noqa: E402


def main() -> int:
    faults: list[str] = []
    rows = []
    prints: dict[tuple[str, str], str] = {}
    for p in sorted(tlib.RUNS_DEV.glob("dev__sim__r2_*.json")):
        rec = json.loads(p.read_text())
        name, test, tag = rec["name"], rec["test_set"], rec["sim_tag"]
        folder = Path(rec["sim_folder"])
        policy = tlib.POLICY[test]

        def fault(msg: str) -> None:
            faults.append(f"{name}: {msg}")

        if p.stem != name:
            fault("the file is not named after its record")
        if folder != tlib.SETS / tag or folder.name != rec["sim_name"]:
            fault(f"tag {tag} is not the set's folder {folder}")
        key = (str(folder), policy)
        if key not in prints:
            prints[key] = tlib.fingerprint(folder, policy)
        if prints[key] != rec["sim_fingerprint"]:
            fault("the fingerprint of the record is not that of the set as it is now")
        if rec["steps"] != 2000 or rec["net"] != "unet" or rec["n_train"] != 87 or rec["n_select"] != 9:
            fault(f"steps {rec['steps']}, net {rec['net']}, n_train {rec['n_train']}, n_select {rec['n_select']}")
        if rec.get("stage") != "simulated_dev" or "no real label" not in rec.get("train_source", "") or rec.get("select_on") != "simulated validation part":
            fault(f"stage {rec.get('stage')}, source {rec.get('train_source')}, threshold from {rec.get('select_on')}")
        if rec["sim_policy"] != policy or rec["primary"] != tlib.PRIMARY[test]:
            fault(f"policy {rec['sim_policy']}, primary {rec['primary']}")
        if rec["threshold"] not in tlib.GRID:
            fault(f"threshold {rec['threshold']} is not of the grid")
        ids = [r["sid"] for r in rec["per_image"]]
        dev = tlib.DEV[test]["train"] + tlib.DEV[test]["val"]
        want = [f"train_{i}" for i in dev] if test.startswith("rose1") else dev
        if sorted(ids) != sorted(want):
            fault(f"scored on {len(ids)} images that are not exactly the development part ({len(want)})")
        if set(ids) & set(tlib.TEST_IDS.get(test, [])) or any(i.startswith("test") for i in ids):
            fault("a test image is among the scored ones")
        if sorted(rec["dev_parts"]["val"]) != sorted([f"train_{i}" for i in tlib.DEV[test]["val"]] if test.startswith("rose1") else tlib.DEV[test]["val"]):
            fault("the validation part of the record is not the protocol's")
        weights = tlib.WEIGHTS / f"{tag}__{test}__unet__s{rec['seed']}.pt"
        if not weights.exists():
            fault("no weights file")
        rows.append({"record": name, "tag": tag, "test": test, "seed": rec["seed"], "threshold": rec["threshold"], "at_an_end_of_the_grid": rec["threshold"] in (tlib.GRID[0], tlib.GRID[-1]),
                     "fingerprint_is_the_set's": prints[key] == rec["sim_fingerprint"], "n_scored": len(ids), "warnings": rec.get("warnings", []), "written": rec.get("written")})
    out = {"records": len(rows), "faults": faults, "at_an_end_of_the_grid": [r["record"] for r in rows if r["at_an_end_of_the_grid"]], "rows": rows}
    (tlib.OUT / "check_records.json").write_text(json.dumps(out, indent=1))
    for f in faults:
        print("FAULT", f)
    print(f"{len(rows)} records of this task read: {len(faults)} faults; thresholds at an end of the grid: {len(out['at_an_end_of_the_grid'])} {out['at_an_end_of_the_grid']}")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
