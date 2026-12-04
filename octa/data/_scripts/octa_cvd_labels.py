"""Summarise the OCTA-CVD label tables.

usage: octa_cvd_labels.py DATASET_DIR
"""
import csv
import glob
import os
import sys


def main() -> None:
    root = sys.argv[1]
    rows: dict[str, dict] = {}
    for path in sorted(glob.glob(os.path.join(root, "Label", "folds_info", "*.csv"))):
        with open(path, newline="", encoding="utf-8-sig") as handle:
            for row in csv.DictReader(handle):
                rows[row["ImageID"]] = row
    images = set(os.listdir(os.path.join(root, "OCTA-Enface", "Superficial")))
    deep = set(os.listdir(os.path.join(root, "OCTA-Enface", "Deep")))
    cc = set(os.listdir(os.path.join(root, "OCTA-Enface", "Choriocapillaris")))
    print("image files per slab:", len(images), len(deep), len(cc), "| same names in all three:", images == deep == cc)
    print("labelled images:", len(rows), "| labelled and present:", len(set(rows) & images), "| present without label:", len(images - set(rows)))
    patients = {r["PatientID"] for r in rows.values()}
    print("patients with labels:", len(patients))
    flags = ["HighRisk", "HighGlucose", "HighTC", "HighTG", "Hypertension", "HcyABN"]
    for flag in flags:
        pos_img = sum(r[flag] == "1" for r in rows.values())
        pos_pat = len({r["PatientID"] for r in rows.values() if r[flag] == "1"})
        print(f"  {flag}: images {pos_img}, patients {pos_pat}")
    core = ["HighRisk", "HighGlucose", "HighTC", "HighTG", "Hypertension"]
    clean = [k for k, r in rows.items() if all(r[f] == "0" for f in core)]
    clean_pat = {rows[k]["PatientID"] for k in clean}
    print("images with none of HighRisk/HighGlucose/HighTC/HighTG/Hypertension:", len(clean), "from patients:", len(clean_pat))
    clean_all = [k for k, r in rows.items() if all(r[f] == "0" for f in flags)]
    print("images with none of the six flags:", len(clean_all), "from patients:", len({rows[k]['PatientID'] for k in clean_all}))
    ages = [float(r["Age"]) for r in rows.values() if r["Age"] not in ("", "nan")]
    print("age min/median/max:", min(ages), sorted(ages)[len(ages) // 2], max(ages))
    eyes = {"L": 0, "R": 0}
    for name in images:
        eyes[name.rsplit("_", 1)[1][0]] += 1
    print("eyes among image files:", eyes)
    per_patient = {}
    for name in images:
        per_patient.setdefault(name.split("-")[0], []).append(name)
    counts = sorted(len(v) for v in per_patient.values())
    print("patient prefixes among image files:", len(per_patient), "| images per patient min/median/max:", counts[0], counts[len(counts) // 2], counts[-1])


if __name__ == "__main__":
    main()
