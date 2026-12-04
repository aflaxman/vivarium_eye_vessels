"""The eight saved networks against their records and against the addendum. No PyTorch (the files are read as bytes
and as zip archives; nothing is unpickled).

    python -I -B v_starts.py  ->  verify/work/v_starts.json
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
BUILD = VERIFY.parent / "build"
EVAL = VERIFY.parents[1]


def sha(p) -> str:  # noqa: ANN001
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main() -> int:
    text = (BUILD / "addendum.md").read_text()
    block = text.split("<!-- PLAN-JSON-BEGIN -->", 1)[1].split("<!-- PLAN-JSON-END -->", 1)[0].strip()
    plan = json.loads(block.split("\n", 1)[1].rsplit("```", 1)[0])
    sets = json.loads((VERIFY / "work" / "v_sets.json").read_text())
    out = {}
    harness = {f: sha(EVAL / "code" / f) for f in ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py", "simset.py")}
    harness_times = {f: time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(os.path.getmtime(EVAL / "code" / f))) for f in harness}
    for name, s in plan["starts"]["octa500_3m"].items():
        f, r = Path(s["file"]), Path(s["record"])
        rec = json.loads(r.read_text())
        kind = s["record_kind"]
        thr = rec["threshold_1"] if kind == "tree_check" else rec["threshold"]
        rows = rec["per_image_1"] if kind == "tree_check" else rec["per_image"]
        folder = rec.get("set_folder") or rec.get("sim_folder")
        w = rec.get("weights") or {}
        z = zipfile.ZipFile(f)
        members = [(i.filename, i.file_size, i.date_time) for i in z.infolist()]
        row = {
            "file": str(f), "exists": f.exists(), "size": f.stat().st_size, "file_time_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(f.stat().st_mtime)),
            "sha256": sha(f), "sha256_is_the_addendums": sha(f) == s["sha256"], "sha256_in_its_record": w.get("sha256"), "record_names_this_file": (w.get("file") == str(f)) if w else None,
            "record": str(r), "record_kind": kind, "record_time_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(r.stat().st_mtime)),
            "seed": rec.get("seed"), "steps": rec.get("steps"), "lr": rec.get("lr"), "batch": rec.get("batch"), "crop": rec.get("crop"), "threads": rec.get("threads"),
            "n_train": rec.get("n_train"), "n_select": rec.get("n_select"), "net": rec.get("net"), "parameters": rec.get("parameters"), "torch": rec.get("torch"),
            "threshold": thr, "threshold_is_the_addendums": thr == s["zero_threshold"], "dice_mean_of_its_ten_validation_rows": None, "set_folder": folder,
            "sim_fingerprint": rec.get("sim_fingerprint"), "sim_label_fraction": rec.get("sim_label_fraction"), "loss_first": rec.get("loss_first"), "loss_last": rec.get("loss_last"),
            "started_utc": rec.get("started_utc"), "written": rec.get("written") or rec.get("written_utc"), "stage": rec.get("stage"), "test": rec.get("test_set") or rec.get("test"),
            "code_sha256_harness": (rec.get("code_sha256") or {}).get("harness"), "keys": sorted(rec.keys()),
            "zip_members": len(members), "zip_first_member": members[0][0], "zip_times": sorted({str(m[2]) for m in members}),
            "weight_decay_or_other_constants_in_the_record": {k: rec.get(k) for k in ("weight_decay", "warmup", "curve", "select_on", "train_source", "first_and_last_training_picture", "threshold_pictures") if k in rec},
        }
        val = [str(i) for i in range(10441, 10451)]
        by = {x["sid"]: x["dice"] for x in rows}
        row["dice_mean_of_its_ten_validation_rows"] = sum(by[v] for v in val) / 10.0
        row["rows_in_the_record"] = len(rows)
        row["dice_is_the_addendums"] = abs(row["dice_mean_of_its_ten_validation_rows"] - plan["known_before"]["zero_label"][name]["dice"]) < 1e-12
        if kind == "tree_builder":
            row["reading_2"] = {"threshold": rec["reading_2"]["threshold"], "dice": rec["reading_2"]["summary"]["dice"]["mean"]}
        elif kind == "tree_check":
            row["reading_2"] = {"threshold": rec["threshold_2"], "dice": rec["primary_2"]}
        row["harness_hashes_in_the_record_are_the_files_now"] = None if row["code_sha256_harness"] is None else all(harness.get(k) == v for k, v in row["code_sha256_harness"].items())
        if s["set"] == "U":
            row["fingerprint_is_that_of_the_set_folder_now"] = rec.get("sim_fingerprint") == sets["fingerprint_U"]
        elif s["set"] == "null":
            row["fingerprint_is_that_of_the_set_folder_now"] = rec.get("sim_fingerprint") == sets["fingerprint_null"]
        out[name] = row
    doc = {"starts": out, "harness_files_sha256": harness, "harness_file_times_utc": harness_times}
    (VERIFY / "work" / "v_starts.json").write_text(json.dumps(doc, indent=1))
    cols = ("sha256_is_the_addendums", "sha256_in_its_record", "seed", "steps", "lr", "batch", "crop", "threads", "n_train", "n_select", "net", "parameters", "torch", "threshold", "threshold_is_the_addendums",
            "dice_mean_of_its_ten_validation_rows", "dice_is_the_addendums", "rows_in_the_record", "sim_fingerprint", "fingerprint_is_that_of_the_set_folder_now", "sim_label_fraction", "loss_first", "loss_last",
            "started_utc", "written", "file_time_utc", "record_time_utc", "stage", "test", "harness_hashes_in_the_record_are_the_files_now", "set_folder", "reading_2", "zip_first_member", "zip_times", "size",
            "weight_decay_or_other_constants_in_the_record")
    for name, row in out.items():
        print("==", name)
        for c in cols:
            if c in row:
                print(f"   {c}: {row[c]}")
    print("harness file times:", harness_times)
    print("keys of a record of each kind:")
    for name in ("U_s0", "null_s0", "earlier_s0"):
        print("  ", name, out[name]["keys"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
